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
python3 --version; gcc --version | head -1; g++ --version | head -1; openssl version
python3 "$here/generate_vectors.py" "$tmp/vectors.tsv"
cmp "$here/vectors.tsv" "$tmp/vectors.tsv"
make -C "$root/native/c02" clean all
python3 "$here/verify_reference.py" "$here/vectors.tsv" | tee "$out/python.log"
"$root/native/c02/build/c02_c" "$here/vectors.tsv" | tee "$out/c.log"
"$root/native/c02/build/c02_cpp" "$here/vectors.tsv" | tee "$out/cpp.log"
diff <(head -n -1 "$out/python.log") <(head -n -1 "$out/c.log")
diff <(head -n -1 "$out/python.log") <(head -n -1 "$out/cpp.log")
echo "Cross-language verdicts and permitted after-state/receipt digests are identical."
python3 "$here/validate_semantics.py" --ontology-dir "$ontology" --out "$out/semantic_results.json" | tee "$out/semantic.log"
python3 "$ontology/tests/validate_si_source_line.py" | tee "$out/source_line.log"
python3 "$ontology/tests/validate_succession_gate.py" | tee "$out/authoritative_gate.log"
cmake -S "$root/native/c02" -B "$tmp/cmake-build"
cmake --build "$tmp/cmake-build"
ctest --test-dir "$tmp/cmake-build" --output-on-failure
cmake --install "$tmp/cmake-build" --prefix "$tmp/install"
