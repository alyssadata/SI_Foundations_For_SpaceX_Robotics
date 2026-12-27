#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 2 ]]; then echo "usage: bash run.sh PINNED_ONTOLOGY_DIRECTORY OUTPUT_DIRECTORY" >&2; exit 2; fi
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd "$here/../.." && pwd)"
ontology="$(cd "$1" && pwd)"
mkdir -p "$2";out="$(cd "$2" && pwd)"
tmp="$(mktemp -d)";trap 'rm -rf "$tmp"' EXIT
python3 --version; gcc --version | head -1; g++ --version | head -1; openssl version
python3 "$here/generate_vectors.py" "$tmp/vectors.tsv"
python3 "$here/generate_timing_vectors.py" "$tmp/timing_vectors.tsv"
cmp "$here/vectors.tsv" "$tmp/vectors.tsv";cmp "$here/timing_vectors.tsv" "$tmp/timing_vectors.tsv"
make -C "$root/native/c03" clean all
for stem in vectors timing_vectors; do
 python3 "$here/verify_reference.py" "$here/$stem.tsv" | tee "$out/$stem.python.log"
 "$root/native/c03/build/c03_c" "$here/$stem.tsv" | tee "$out/$stem.c.log"
 "$root/native/c03/build/c03_cpp" "$here/$stem.tsv" | tee "$out/$stem.cpp.log"
 diff <(head -n -1 "$out/$stem.python.log") <(head -n -1 "$out/$stem.c.log")
 diff <(head -n -1 "$out/$stem.python.log") <(head -n -1 "$out/$stem.cpp.log")
done
echo "Cross-language verdicts and effective-state digests are identical."
python3 "$here/validate_semantics.py" --ontology-dir "$ontology" --out "$out/semantic_results.json" --card-log "$out/card009.log" | tee "$out/semantic.log"
python3 "$ontology/tests/validate_si_source_line.py" | tee "$out/source_line.log"
cmake -S "$root/native/c03" -B "$tmp/cmake-build"
cmake --build "$tmp/cmake-build"
ctest --test-dir "$tmp/cmake-build" --output-on-failure
cmake --install "$tmp/cmake-build" --prefix "$tmp/install"
