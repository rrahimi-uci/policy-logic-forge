"""Can PostgreSQL hold the policy model and answer its graph questions?

A probe for the workbench execution plan. It loads the two committed
RegDelta fixtures into a small relational schema, asks the graph and
set-operation questions in SQL, and compares each answer with one computed
here in plain Python. It also checks versioned publication, an append-only
event log, traversal at a larger size, and Apache AGE on the same question.

    python research/pg_graph_probe/probe.py sql OUT_DIR
    research/pg_graph_probe/run.sh OUT_DIR
    python research/pg_graph_probe/probe.py check OUT_DIR

Standard library only. The database runs in containers started by run.sh.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
FIXTURES = ("mortgage_tier1", "mobile_tier1")
LADDERS = (12, 16, 20, 24)

SCHEMA = """
CREATE EXTENSION IF NOT EXISTS btree_gist;
CREATE TABLE record (                 -- one immutable version of one record, addressed by content
  digest text PRIMARY KEY, kind text NOT NULL, logical_id text NOT NULL, body jsonb NOT NULL);
CREATE TABLE membership (             -- a revision is a set of record versions
  revision text NOT NULL, logical_id text NOT NULL, digest text NOT NULL REFERENCES record,
  PRIMARY KEY (revision, logical_id));
CREATE TABLE relation (               -- typed edges, derived per revision
  revision text NOT NULL, kind text NOT NULL, src text NOT NULL, dst text NOT NULL,
  PRIMARY KEY (revision, kind, src, dst));
CREATE INDEX ON relation (revision, src);
CREATE INDEX ON relation (revision, dst);
"""


# ------------------------------------------------------------------- model
def digest(body):
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def load(fixture, side):
    path = ROOT / "fixtures" / "regdelta" / fixture / (side + "_graph.json")
    return json.loads(path.read_text(encoding="utf-8"))["business_rules"]


def edges_of(fixture, rules):
    """reads: fact -> rule. writes: rule -> fact. declared: the fixture's own dependency edges."""
    out = set()
    for r in rules:
        rule = "rule:" + r["rule_id"]
        for p in r.get("condition_predicates") or []:
            if p.get("variable"):
                out.add(("reads", "fact:" + p["variable"], rule))
            if p.get("value_type") == "variable_reference" and isinstance(p.get("value"), str):
                out.add(("reads", "fact:" + p["value"], rule))
        for o in r.get("outcomes") or []:
            if o.get("variable"):
                out.add(("writes", rule, "fact:" + o["variable"]))
    declared = json.loads((ROOT / "fixtures" / "regdelta" / fixture / "dag_edges.json").read_text())["edges"]
    for a, b in declared:
        out.add(("declared", "rule:" + a, "rule:" + b))
    return out


def reference(fixture):
    """Every figure the SQL is asked for, computed without a database."""
    old, new = load(fixture, "old"), load(fixture, "new")
    edges = edges_of(fixture, old)
    reads = {(s, d) for k, s, d in edges if k == "reads"}
    writes = {(s, d) for k, s, d in edges if k == "writes"}
    facts = {s for s, _ in reads} | {d for _, d in writes}
    writers = {}
    for rule, fact in writes:
        writers.setdefault(fact, set()).add(rule)
    read_facts = {s for s, _ in reads}
    dataflow = {(a, b) for a, f in writes for f2, b in reads if f == f2 and a != b}
    succ = {}
    for _, s, d in edges:
        succ.setdefault(s, set()).add(d)
    pairs = 0
    for start in succ:
        seen, todo = set(), list(succ[start])
        while todo:
            n = todo.pop()
            if n not in seen:
                seen.add(n)
                todo.extend(succ.get(n, ()))
        pairs += len(seen)
    o = {r["rule_id"]: digest(r) for r in old}
    n = {r["rule_id"]: digest(r) for r in new}
    manifest = json.loads((ROOT / "fixtures" / "regdelta" / fixture / "edit_manifest.json").read_text())["edits"]
    return {
        "rules": len(old), "facts": len(facts), "reads": len(reads), "writes": len(writes),
        "competing_writers": sum(len(v) > 1 for v in writers.values()),
        "facts_read_never_written": len(read_facts - set(writers)),
        "dataflow_dependencies": len(dataflow),
        "closure_pairs": pairs,
        "difference": ",".join(sorted(k for k in o if o[k] != n.get(k))),
        "intersection": sum(o[k] == n.get(k) for k in o),
        "union": len({(k, v) for k, v in o.items()} | {(k, v) for k, v in n.items()}),
        "union_needing_a_choice": sum(o[k] != n[k] for k in o if k in n),
        "edit_manifest": ",".join(sorted(e["rule_id"] for e in manifest)),
    }


# --------------------------------------------------------------------- sql
def quote(text):
    return "'" + text.replace("'", "''") + "'"


def core_sql():
    out = ["\\pset tuples_only on", "\\pset format unaligned", SCHEMA,
           "SELECT 'server|' || current_setting('server_version');"]
    seen = set()
    for fixture in FIXTURES:
        for side in ("old", "new"):
            rev = fixture + ":" + side
            rules = load(fixture, side)
            for r in rules:
                d = digest(r)
                if d not in seen:
                    seen.add(d)
                    body = json.dumps(r, sort_keys=True)
                    assert "$j$" not in body
                    out.append("INSERT INTO record VALUES (%s, 'rule', %s, $j$%s$j$::jsonb);"
                               % (quote(d), quote(r["rule_id"]), body))
                out.append("INSERT INTO membership VALUES (%s, %s, %s);" % (quote(rev), quote(r["rule_id"]), quote(d)))
            if side == "old":
                for kind, s, d in sorted(edges_of(fixture, rules)):
                    out.append("INSERT INTO relation VALUES (%s, %s, %s, %s);" % (quote(rev), quote(kind), quote(s), quote(d)))
        rev, new = quote(fixture + ":old"), quote(fixture + ":new")
        f = fixture
        pair = "(SELECT logical_id, digest FROM membership WHERE revision = %s)"
        a, b = pair % rev, pair % new
        out += [
            "SELECT '%s.rules|' || count(*) FROM membership WHERE revision = %s;" % (f, rev),
            "SELECT '%s.facts|' || count(*) FROM (SELECT src FROM relation WHERE revision = %s AND kind = 'reads' "
            "UNION SELECT dst FROM relation WHERE revision = %s AND kind = 'writes') t;" % (f, rev, rev),
            "SELECT '%s.reads|' || count(*) FROM relation WHERE revision = %s AND kind = 'reads';" % (f, rev),
            "SELECT '%s.writes|' || count(*) FROM relation WHERE revision = %s AND kind = 'writes';" % (f, rev),
            "SELECT '%s.competing_writers|' || count(*) FROM (SELECT dst FROM relation WHERE revision = %s AND "
            "kind = 'writes' GROUP BY dst HAVING count(*) > 1) t;" % (f, rev),
            "SELECT '%s.facts_read_never_written|' || count(*) FROM (SELECT src FROM relation WHERE revision = %s AND "
            "kind = 'reads' EXCEPT SELECT dst FROM relation WHERE revision = %s AND kind = 'writes') t;" % (f, rev, rev),
            "SELECT '%s.dataflow_dependencies|' || count(*) FROM (SELECT DISTINCT w.src, r.dst FROM relation w JOIN "
            "relation r ON r.revision = w.revision AND r.kind = 'reads' AND r.src = w.dst WHERE w.revision = %s AND "
            "w.kind = 'writes' AND w.src <> r.dst) t;" % (f, rev),
            "WITH RECURSIVE reach(start, node) AS (SELECT src, dst FROM relation WHERE revision = %s UNION "
            "SELECT r.start, e.dst FROM reach r JOIN relation e ON e.revision = %s AND e.src = r.node) "
            "SELECT '%s.closure_pairs|' || count(*) FROM reach;" % (rev, rev, f),
            "SELECT '%s.difference|' || coalesce(string_agg(logical_id, ',' ORDER BY logical_id COLLATE \"C\"), '') FROM "
            "(%s EXCEPT %s) t;" % (f, a, b),
            "SELECT '%s.intersection|' || count(*) FROM (%s INTERSECT %s) t;" % (f, a, b),
            "SELECT '%s.union|' || count(*) FROM (%s UNION %s) t;" % (f, a, b),
            "SELECT '%s.union_needing_a_choice|' || count(*) FROM (SELECT logical_id FROM (%s UNION %s) t "
            "GROUP BY logical_id HAVING count(*) > 1) u;" % (f, a, b),
        ]
    out.append(r"""
-- a cycle must be found, and the query must still end
INSERT INTO relation VALUES ('cycle','declared','d','a'), ('cycle','declared','a','b'),
  ('cycle','declared','b','c'), ('cycle','declared','c','a');
WITH RECURSIVE walk(node) AS (SELECT 'd' UNION ALL
  SELECT e.dst FROM walk w JOIN relation e ON e.revision = 'cycle' AND e.src = w.node)
  CYCLE node SET is_cycle USING path
SELECT 'cycle.found|' || bool_or(is_cycle) FROM walk;

-- one bundle in force per policy at any instant
CREATE TABLE publication (policy text, valid tstzrange, bundle text,
  PRIMARY KEY (policy, valid WITHOUT OVERLAPS));
INSERT INTO publication VALUES ('mi', '[2026-01-01,2026-07-01)', 'bundle-a'), ('mi', '[2026-07-01,)', 'bundle-b');
\echo @publication.overlap
INSERT INTO publication VALUES ('mi', '[2026-06-01,2026-08-01)', 'bundle-c');
\echo @end
SELECT 'publication.as_of_boundary|' || bundle FROM publication WHERE policy = 'mi' AND valid @> '2026-07-01'::timestamptz;
SELECT 'publication.as_of_before|' || count(*) FROM publication WHERE policy = 'mi' AND valid @> '2025-12-31'::timestamptz;

-- an append-only log in which each entry carries the hash of the one before
CREATE TABLE event (seq bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, actor text NOT NULL,
  command jsonb NOT NULL, prev text, hash text);
CREATE FUNCTION event_chain() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP <> 'INSERT' THEN RAISE EXCEPTION 'the event log is append-only'; END IF;
  SELECT hash INTO NEW.prev FROM event ORDER BY seq DESC LIMIT 1;
  NEW.hash := encode(sha256(convert_to(coalesce(NEW.prev, '') || NEW.actor || NEW.command::text, 'UTF8')), 'hex');
  RETURN NEW;
END $$;
CREATE TRIGGER event_chain BEFORE INSERT OR UPDATE OR DELETE ON event FOR EACH ROW EXECUTE FUNCTION event_chain();
INSERT INTO event (actor, command) SELECT 'author', jsonb_build_object('op', 'set_literal', 'n', n) FROM generate_series(1, 1000) n;
\echo @event.update
UPDATE event SET actor = 'someone else' WHERE seq = 500;
\echo @end
CREATE VIEW event_breaks AS SELECT count(*) AS breaks FROM (SELECT hash, prev, lag(hash) OVER (ORDER BY seq) AS before,
  encode(sha256(convert_to(coalesce(prev, '') || actor || command::text, 'UTF8')), 'hex') AS again FROM event) t
  WHERE hash <> again OR prev IS DISTINCT FROM before;
SELECT 'event.breaks_before_tampering|' || breaks FROM event_breaks;
ALTER TABLE event DISABLE TRIGGER event_chain;
UPDATE event SET command = '{"op":"set_literal","n":-1}' WHERE seq = 500;
ALTER TABLE event ENABLE TRIGGER event_chain;
SELECT 'event.breaks_after_tampering|' || breaks FROM event_breaks;

-- the SQL standard's property graph syntax
\echo @property_graph
CREATE PROPERTY GRAPH policy_map VERTEX TABLES (record KEY (digest));
\echo @end

-- a graph far larger than any policy: 200,000 nodes in 200 layers, 597,000 edges
CREATE TABLE big_edge (src int, dst int);
SELECT setseed(0.42);
INSERT INTO big_edge SELECT n, ((n / 1000) + 1) * 1000 + floor(random() * 1000)::int
  FROM generate_series(0, 198999) n, generate_series(1, 3);
CREATE INDEX ON big_edge (src);
CREATE INDEX ON big_edge (dst);
ANALYZE big_edge;
SELECT 'scale.edges|' || count(*) FROM big_edge;
\timing on
\echo @scale.downstream_of_one_node
WITH RECURSIVE r(n) AS (SELECT 0 UNION SELECT e.dst FROM r JOIN big_edge e ON e.src = r.n) SELECT count(*) FROM r;
\echo @scale.upstream_of_one_node
WITH RECURSIVE r(n) AS (SELECT 199999 UNION SELECT e.src FROM r JOIN big_edge e ON e.dst = r.n) SELECT count(*) FROM r;
\echo @scale.within_three_steps
WITH RECURSIVE r(n, depth) AS (SELECT 0, 0 UNION SELECT e.dst, r.depth + 1 FROM r JOIN big_edge e ON e.src = r.n
  WHERE r.depth < 3) SELECT count(DISTINCT n) FROM r;
\timing off
""")
    return "\n".join(out) + "\n"


def ladder(layers):
    """Two nodes per layer, each joined to both nodes of the next: few nodes, very many paths."""
    return [{"id": 2 * layer + i, "layer": layer} for layer in range(layers) for i in range(2)]


def age_sql():
    out = ["\\pset tuples_only on", "\\pset format unaligned", "CREATE EXTENSION IF NOT EXISTS age;", "LOAD 'age';",
           'SET search_path = ag_catalog, "$user", public;', "SET statement_timeout = '120s';",
           "SELECT 'server|' || current_setting('server_version');",
           "SELECT 'age|' || extversion FROM pg_extension WHERE extname = 'age';",
           "CREATE TABLE public.ladder_edge (layers int, src int, dst int);",
           "CREATE INDEX ON public.ladder_edge (layers, src);"]
    for n in LADDERS:
        g = "ladder%d" % n
        nodes = ", ".join("{id: %d, layer: %d}" % (p["id"], p["layer"]) for p in ladder(n))
        out += [
            "SELECT create_graph('%s');" % g,
            "SELECT * FROM cypher('%s', $$ UNWIND [%s] AS p CREATE (:N {id: p.id, layer: p.layer}) $$) AS (v agtype);" % (g, nodes),
            "SELECT * FROM cypher('%s', $$ MATCH (a:N), (b:N) WHERE b.layer = a.layer + 1 CREATE (a)-[:E]->(b) $$) AS (v agtype);" % g,
            "INSERT INTO public.ladder_edge SELECT %d, a, b FROM generate_series(0, %d) a, generate_series(0, %d) b "
            "WHERE b / 2 = a / 2 + 1;" % (n, 2 * n - 1, 2 * n - 1),
            "SELECT '%s.age_tables|' || count(*) FROM pg_tables WHERE schemaname = '%s';" % (g, g),
            "\\timing on",
            "\\echo @%s.sql_reachable" % g,
            "WITH RECURSIVE r(n) AS (SELECT dst FROM public.ladder_edge WHERE layers = %d AND src = 0 UNION "
            "SELECT e.dst FROM r JOIN public.ladder_edge e ON e.layers = %d AND e.src = r.n) SELECT count(*) FROM r;" % (n, n),
            "\\echo @%s.cypher_reachable" % g,
            "SELECT c FROM cypher('%s', $$ MATCH (a:N {id: 0})-[:E*]->(b:N) RETURN count(DISTINCT b.id) $$) AS (c agtype);" % g,
            "\\echo @%s.cypher_paths" % g,
            "SELECT c FROM cypher('%s', $$ MATCH (a:N {id: 0})-[:E*]->(b:N) RETURN count(*) $$) AS (c agtype);" % g,
            "\\timing off",
        ]
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------- check
def parse(text):
    """key|value lines, the value and time after each @marker, and every error message.

    Errors arrive on a second stream and can land a line late, so they are matched by text, not position.
    """
    plain, marked, errors, marker = {}, {}, [], None
    for line in text.splitlines():
        line = line.strip()
        if "ERROR:" in line:
            errors.append(line.split("ERROR:", 1)[1].strip())
        elif line.startswith("@"):
            marker = None if line == "@end" else line[1:]
            if marker:
                marked[marker] = {}
        elif marker and line.startswith("Time:"):
            marked[marker]["ms"] = float(line.split()[1])
            marker = None
        elif marker and re.fullmatch(r"-?\d+", line):
            marked[marker].setdefault("value", int(line))
        elif "|" in line and not line.startswith(("psql", "LINE", "DETAIL", "CONTEXT")):
            key, value = line.split("|", 1)
            plain[key] = value
    return plain, marked, errors


def one(errors, needle):
    found = [e for e in errors if needle in e]
    assert len(found) == 1, (needle, errors)
    return found[0]


def check(out):
    core, core_marked, core_errors = parse((out / "core.out").read_text(encoding="utf-8"))
    age, age_marked, age_errors = parse((out / "age.out").read_text(encoding="utf-8"))
    assert len(core_errors) == 3, core_errors
    summary = {"postgres": core["server"], "fixtures": {}}
    for fixture in FIXTURES:
        ref = reference(fixture)
        rows = {}
        for key, expected in ref.items():
            if key == "edit_manifest":
                continue
            got = core[fixture + "." + key]
            got = got if key == "difference" else int(got)
            assert got == expected, (fixture, key, got, expected)
            rows[key] = got
        assert ref["difference"] == ref["edit_manifest"], fixture
        rows["difference_equals_edit_manifest"] = True
        summary["fixtures"][fixture] = rows
    assert core["cycle.found"] == "true"
    assert core["publication.as_of_boundary"] == "bundle-b" and core["publication.as_of_before"] == "0"
    assert core["event.breaks_before_tampering"] == "0" and int(core["event.breaks_after_tampering"]) >= 1
    summary["cycle_found_and_query_ended"] = True
    summary["overlapping_publication"] = one(core_errors, "conflicting key value")
    summary["event_log"] = {"update_refused": one(core_errors, "append-only"),
                            "breaks_before_tampering": 0,
                            "breaks_after_tampering": int(core["event.breaks_after_tampering"])}
    summary["sql_property_graph_syntax"] = one(core_errors, '"PROPERTY"')
    summary["scale"] = {"nodes": 200000, "edges": int(core["scale.edges"]),
                        **{k.split(".", 1)[1]: v for k, v in core_marked.items() if k.startswith("scale.")}}
    summary["age"] = {"postgres": age["server"], "age": age["age"], "errors": age_errors, "ladders": {}}
    for n in LADDERS:
        g = "ladder%d" % n
        row = {"nodes": 2 * n, "edges": 4 * (n - 1), "paths_expected": 2 ** n - 2,
               "tables_in_its_own_schema": int(age[g + ".age_tables"])}
        for what, expected in (("sql_reachable", 2 * (n - 1)), ("cypher_reachable", 2 * (n - 1)),
                               ("cypher_paths", 2 ** n - 2)):
            row[what] = age_marked[g + "." + what]
            if "value" in row[what]:
                assert row[what]["value"] == expected, row
            else:
                row[what]["stopped_at_seconds"] = 120
        assert "value" in row["sql_reachable"], row
        summary["age"]["ladders"][g] = row
    return summary


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "sql":
        target = Path(sys.argv[2])
        target.mkdir(parents=True, exist_ok=True)
        (target / "core.sql").write_text(core_sql(), encoding="utf-8")
        (target / "age.sql").write_text(age_sql(), encoding="utf-8")
        print("wrote core.sql and age.sql to", target)
    elif command == "check":
        result = check(Path(sys.argv[2]))
        print(json.dumps(result, indent=1))
        (HERE / "results").mkdir(exist_ok=True)
        (HERE / "results" / "summary.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    else:
        sys.exit(__doc__)
