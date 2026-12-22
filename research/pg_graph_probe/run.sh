#!/usr/bin/env bash
# Run core.sql on PostgreSQL 19 and age.sql on the Apache AGE image, each in a
# throwaway container with no network. Writes core.out and age.out to OUT_DIR.
set -euo pipefail
OUT="${1:?usage: run.sh OUT_DIR}"

run() {  # image, name, sql file, output file
  docker rm -f "$2" > /dev/null 2>&1 || true
  docker run -d --name "$2" --network none -e POSTGRES_PASSWORD=probe "$1" > /dev/null
  for _ in $(seq 1 60); do
    # the image starts a temporary server first, so wait for the one that listens on TCP
    if docker exec "$2" pg_isready -q -h 127.0.0.1 -U postgres; then break; fi
    sleep 1
  done
  docker exec -i "$2" psql -q -U postgres -h 127.0.0.1 -f - < "$3" > "$4" 2>&1 || true
  docker rm -f "$2" > /dev/null
}

run postgres:19 pg-graph-probe-core "$OUT/core.sql" "$OUT/core.out"
run apache/age:latest pg-graph-probe-age "$OUT/age.sql" "$OUT/age.out"
echo "wrote $OUT/core.out and $OUT/age.out"
