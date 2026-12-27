#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 2 ]]; then echo "usage: bash run.sh PINNED_ONTOLOGY_DIRECTORY OUTPUT_DIRECTORY" >&2; exit 2; fi
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd "$here/../.." && pwd)"
ontology="$(cd "$1" && pwd)"
mkdir -p "$2"
out="$(cd "$2" && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
printf 'C01 closeout\n'
python3 --version
gcc --version | head -n1
g++ --version | head -n1
openssl version
python3 "$here/generate_vectors.py" --ontology-dir "$ontology" --out "$tmp"
for name in reference_manifest.json individual_records.json vectors.tsv; do
  cmp "$here/$name" "$tmp/$name"
done
make -C "$root/native/c01" clean all
python3 "$here/verify_reference.py" "$here/vectors.tsv" | tee "$out/python.log"
"$root/native/c01/build/c01_c" "$here/vectors.tsv" | tee "$out/c.log"
"$root/native/c01/build/c01_cpp" "$here/vectors.tsv" | tee "$out/cpp.log"
python3 "$ontology/tests/validate_si_source_line.py" | tee "$out/source_line.log"
python3 "$here/validate_semantics.py" --ontology-dir "$ontology" --fixture-dir "$here" --out "$out/semantic_results.json" | tee "$out/semantic.log"
# Compare actual individual verdict rows, not just aggregate test counts.
diff <(head -n -1 "$out/python.log") <(head -n -1 "$out/c.log")
diff <(head -n -1 "$out/python.log") <(head -n -1 "$out/cpp.log")
echo "Cross-language verdict rows are identical."
