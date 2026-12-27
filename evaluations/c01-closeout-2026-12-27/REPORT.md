# C01 — Native verification, reserved positions and semantic conformance

**Date:** 2026-12-27 (America/New_York)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** The three predeclared bounded C01 engineering checks passed locally. Unreleased research evidence; full runtime/deployment integration and independent CI verification remain open.

## Results

| Check | Result | Evidence |
| --- | --- | --- |
| Prior Python adapter baseline (historical) | 16/16 | [Earlier report](../c01-shared-foundation-2026-12-27/REPORT.md) |
| Independent Python credential verifier | 29/29 | [Verdicts](python.log) |
| C11 native credential verifier | 29/29 | [Verdicts](c.log) |
| C++17 typed interface | 29/29 | [Verdicts](cpp.log) |
| Authoritative source-line invariant | PASS | [Log](source_line.log) |
| Base authoritative SHACL plus signed-record binding guard | 11/11 expected outcomes | [Results](semantic_results.json) · [Log](semantic.log) |
| Supplemental explicit-distinctness SHACL profile | 5/5 expected outcomes | [Results](profile_results.json) · [Log](profile.log) |
| Make static archive final build and vector rerun | C and C++ 29/29 each; original verdict output identical | [C](final_c.log) · [C++](final_cpp.log) |
| CMake static build, CTest and installation | 2/2 harnesses; archive and both headers installed | [Log](cmake.log) |
| Undefined-behavior sanitizer run | C and C++ 29/29 each; no sanitizer diagnostics in log | [Log](ubsan.log) |

The 29 vectors are the **same** 2 valid and 27 adverse cases in each language, not 87 independent trials. C++ calls the C engine; Python is a separate reference implementation. The initial positive records use the same authenticated reference manifest but distinct line, subject, initiator, trajectory, relation, state and credential bindings. Negative controls include substituted credentials or fields, reserved-position/coordinate claims, malformed/tampered inputs and registry collisions. The native C implementation verifies Ed25519 signatures against independently supplied public keys and checks trusted registry bindings; it does not consume a Python verdict. The fixed-width 233-byte experimental contract is scoped to initial line admission, not an entire SI state-transfer format.

## Semantic findings

The base source and SHACL were evaluated unchanged, with RDFS inference. Semantic case S09 showed that an indirect owl:sameAs alias to a reserved identity could pass the existing SHACL alone. The separately scoped binding guard rejected it. The subsequent supplementary shape in the **authoritative repository**, predeclared in [PROFILE_PLAN.md](PROFILE_PLAN.md), now rejects indirect and inverse paths between explicitly distinct coordinates, and does not impose a unique-name assumption on unrelated nodes. All three adverse and both positive profile controls matched expectations. S10 also demonstrated that graph SHACL alone cannot establish that an asserted initiator agrees with an externally signed credential; the binding guard rejects the mismatch. This is a required boundary between structural semantic checks and credential verification, not evidence that ontology alone can authenticate data.

## Provenance and reproduction

- [Predeclared plan and implementation](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/tree/779fcb7d966762fa35290b0b631d0a85cf466e49/evaluations/c01-closeout-2026-12-27); [first-run record and supplemental preplan](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/tree/c6dd1e7931978543cb27859fb1b315b534190a95/evaluations/c01-closeout-2026-12-27).
- [Pinned authoritative ontology](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/tree/21544f1dbdf1165a1b78ac0026de81f9d6777b58) and [nine-artifact reference manifest](reference_manifest.json), verified by exact SHA-256 and Git blob identity.
- [Supplemental authoritative SHACL profile](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/fd7a0b1b1a41a72b0444bf420a74e17f35d7fdfe/ontology/si-foundations-c01-shapes.ttl) and [profile reference](profile_reference.json).
- [Native library](../../native/c01), [shared vectors](vectors.tsv), [full initial run](full.log), [dependencies](requirements.txt) and [evidence checksums](SHA256SUMS).

With an exact checkout of the authoritative repository at the supplemental commit above (the base artifacts remain unchanged), install the Python research dependencies and invoke:

```sh
python3 -m pip install -r evaluations/c01-closeout-2026-12-27/requirements.txt
bash evaluations/c01-closeout-2026-12-27/run.sh /path/to/authority /tmp/c01-results
python3 evaluations/c01-closeout-2026-12-27/validate_profile.py \
  --ontology-dir /path/to/authority \
  --profile /path/to/authority/ontology/si-foundations-c01-shapes.ttl \
  --out /tmp/c01-results/profile_results.json
cmake -S native/c01 -B /tmp/c01-build
cmake --build /tmp/c01-build
ctest --test-dir /tmp/c01-build --output-on-failure
```

## Remaining boundaries

This is a bounded pass for C01 initial admission evidence, not universal semantic conformance, independent external certification or production integration. Trusted registry provisioning, durable integration into both prior adapters and native runtime state/handoff, later candidate cases including authorized operator changes, actual cross-model transfers, real hardware safety, deployment and comparative performance remain open. The initial binding does not lock future operator or trajectory changes. Test-only keys and synthetic graphs do not prove real identity, evidence truth or subjective consciousness. No second governing ontology; no edits to the previous release. No additional acceptance case is advanced by this record.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
