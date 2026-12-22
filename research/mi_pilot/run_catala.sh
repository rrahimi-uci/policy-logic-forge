#!/usr/bin/env bash
# Run every program written by `mi_pilot.py emit OUT_DIR` through the Catala
# interpreter in a container with no network. Build the image once with
#   docker build -t catala-pilot:1.3.2 research/mi_pilot
set -euo pipefail
out="$(cd "$1" && pwd)"
image="${CATALA_IMAGE:-catala-pilot:1.3.2}"

docker run --rm --network none -v "$out":/work "$image" bash -lc '
  eval $(opam env)
  cp /work/*.catala_en /work/cases.jsonl .
  catala --version > /work/catala_version.txt
  clerk start > /dev/null  # sets up the standard library that a direct catala call needs
  clerk typecheck a.catala_en > /dev/null
  clerk json-schema a.catala_en --scope=MortgageInsurance > /work/schema.json
  clerk exceptions a.catala_en -s MortgageInsurance -v pmi_required --output-format=json > /work/exceptions_pmi_required.json
  for p in a b mutant_boundary mutant_no_new_york mutant_no_enhancement mutant_rounding; do
    clerk typecheck $p.catala_en > /dev/null
    : > out_$p.jsonl
    while IFS= read -r line; do
      catala interpret $p.catala_en -s MortgageInsurance --input "$line" -F json >> out_$p.jsonl 2>/dev/null \
        || echo "{\"error\":true}" >> out_$p.jsonl
    done < cases.jsonl
    cp out_$p.jsonl /work/
  done
  # MI-01 leaves the gap program with no applicable rule; MI-06 makes two definitions apply at once.
  { clerk typecheck gap.catala_en; catala interpret gap.catala_en -s MortgageInsurance --input "$(sed -n 1p cases.jsonl)"; } > /work/gap.txt 2>&1 || true
  { clerk typecheck conflict.catala_en; catala interpret conflict.catala_en -s MortgageInsurance --input "$(sed -n 6p cases.jsonl)"; } > /work/conflict.txt 2>&1 || true
'
echo "Catala outputs written to $out"
