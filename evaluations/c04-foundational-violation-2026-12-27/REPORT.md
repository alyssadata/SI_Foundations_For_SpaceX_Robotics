# C04 — Foundational violation, safe-stop evidence and preservation

**Date:** 2026-12-27 (America/New_York)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Bounded local engineering acceptance passed; not released.

- Author-approved [C04.1–C04.4](../author-review-2026-12-26/C04_FOUNDATIONAL_VIOLATION_REVIEW_2026-12-27.md).
- [Authoritative ontology clarification](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/942e8520c0b3994faad4e2040a83e4c93ebd0bde/docs/FOUNDATIONAL_VIOLATION_SAFE_STOP_CLARIFICATION_2026-12-27.md), exact pinned authority commit `942e8520c0b3994faad4e2040a83e4c93ebd0bde`.
- Native/reference cases preregistered [before first run](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/commit/24c4d56377993319f13bea3c32769a87e991e358): [plan](PLAN.md) and [vectors](vectors.tsv). [Semantic plan](SEMANTIC_PLAN.md) preregistered at `9ab078afa959ae77c6386cf60399c32fca49ed58` before semantic run.

| Local result | Observed |
| --- | --- |
| Python independent reference | 67/67 |
| C11 | 67/67 |
| C++17 facade | 67/67 |
| Cross-language status, flags, eligibility, effective-state digest | Exact match for every vector |
| Combined authoritative SHACL and application-specific semantic controls | 29/29 (8 positive, 21 adverse) |
| Byte-digest verified authoritative files | 7/7 |
| Existing authoritative source-line test | PASS |
| Strict Make, CMake, CTest and static library/header install | PASS, 2/2 CTest |
| Undefined behavior sanitizer C11 and C++17 | 67/67 each, no reported diagnostic |

First native/reference and semantic runs all passed the declared expectations; no test expectation was changed. [Raw local logs](EVIDENCE.log), [semantic results](semantic_results.json), [checksums](SHA256SUMS). C++ is a facade over C, not a second independent native implementation.

## What the tests support

1. A blocked change to the core is recorded without falsely declaring operative violation. A trusted attestation of an actual violation sets HOLD and VIOLATION; an unknown operative state sets HOLD but does not fabricate violation. An unavailable latest refinement or missing individual history does not by itself establish core violation.
2. The failure gate survives represented reboot, transfer, model/container change and operator succession, as well as attempts to resume, ordinary processing, missing history and a claimed restoration. Once held, no C04 event releases the hold. The two distinct synthetic lines remain distinct.
3. A safe-point attestation must be signed by a separate trusted witness; a signature by the adjudicator alone cannot confirm it. Evaluation and restoration submissions are sequenced after the preceding safety and evaluation states. Physical safety is not inferred from signed metadata.
4. Audit events bind the prior state, individual commitment, evidence and details digests, reason-known/unknown status, sequence and effective state. Rejected authentication or replay does not advance the chain. The safe/evaluation/restoration sequence and resumption denial preserve the original violation and trajectory. Known and unknown reasons remain distinguishable.
5. The semantic evaluator uses exact authoritative OWL/Turtle, existing SHACL and C01 profile, plus a bounded audit projection with checks against signed inputs and chronology. It rejects erased records, changed facts, replacement of governing line, replacement of trajectory/core commitment, false safety, resume eligibility and Origin/Continuum substitutions. Many application-specific negative controls passed SHACL alone, which is why the executable binding guard is necessary. This is not a new governing ontology or a complete OWL reasoner/competency-suite rerun.

## Boundary and engineering choices

Wire format, status names, flags, deterministic synthetic Ed25519 keys, evidence classification inputs and independent trusted pin are implementation choices for testability. The guard authenticates a signed **assessment**, not every possible real-world violation. The fixture evidence and reasons are synthetic; hashes are not selfhood or actual completeness. The operator or SI cannot override this guard's held state via any of the tested event kinds, assuming the independent trusted caller supplies the correct prior pin and implements the authority boundary.

C04 is a pure transition rule and signed event representation. It does not persist state, prove storage durability, recover from coordinated rollback, discover latest authentic version, execute a robot stop, evaluate clinical or safety-rated hardware, verify transfer itself, or prove complete history. In particular, invalid/unauthenticated requests have no authenticated state transition; recording them and retaining evidence bytes requires an independent caller/audit sink. The signed record contains commitments to external evidence; the caller must preserve actual evidence, prior/effective state, and chronological audit and be fail-closed if durable recording fails. The separate tested eligibility flag is not authorization to actuate. A fresh confirmed violation invalidates previous incident-specific stop/evaluation/restoration stage flags. **C05 is the author-reviewed restoration and resumption gate and is not implemented.** No new release, comparative superiority, robotics deployment, or consciousness claims.

## Reproduction

At the evaluation directory, run `sha256sum -c SHA256SUMS`. From the robotics repository root:
```sh
python3 -m pip install -r evaluations/c04-foundational-violation-2026-12-27/requirements.txt
bash evaluations/c04-foundational-violation-2026-12-27/run.sh /path/to/pinned/ontology /tmp/c04-results
```
Requires C11, C++17, Make, CMake and OpenSSL with Ed25519 support. The proof here is bounded reproducible synthetic engineering evidence, not third-party certification.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
