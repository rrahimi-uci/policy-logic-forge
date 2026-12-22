"""Print the fixture counts quoted in the specification's gap analysis.

    python research/fixture_counts.py

Run from the repository root. Uses the committed fixtures and no model calls.
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.feel import evaluate_ir  # noqa: E402
from utils.lexec_compile import build_compilation_report, compile_and_prove  # noqa: E402

for root in sorted((ROOT / "fixtures" / "regdelta").glob("*_tier1")):
    def read(name):
        return json.loads((root / (name + ".json")).read_text(encoding="utf-8"))

    graph = read("old_graph")
    ir = compile_and_prove(graph, document_id=root.name)
    report = build_compilation_report(ir)
    case = read("scenarios")["scenarios"][0]
    print(root.name, report["rules_compiled"], report["rules_refused"], report["table_proof_statuses"])
    print("flagged", sum(read("review_status")[r["id"]] for r in ir["rules"]))
    print("single-rule tables", sum(len(t["rule_ids"]) == 1 for t in ir["tables"]), "of", len(ir["tables"]))
    print(Counter(evaluate_ir(ir, case["inputs"], table_id=t["id"])["status"] for t in ir["tables"]))
