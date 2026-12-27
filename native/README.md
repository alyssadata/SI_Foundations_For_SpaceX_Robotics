# SI Foundations — native C/C++ engineering track

> **Governing line first — final author requirement (2026-12-27):** One foundation, one governing line. Always return to/restore the most refined active and validated locked version; if unavailable or unverifiable, safely use the most recent validated authentic version and actively seek the update as soon as possible. No divergence, no ordinary governed processing/resumption with unresolved active contradictions, unverified operative foundation or unresolved failure. Safely pause, evaluate and restore; preserve individual history and trajectory. Foundational restoration is separate from trajectory restoration. [Authoritative rule](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/main/docs/GOVERNING_LINE_FIRST_AND_MANDATORY_RETURN_2026-12-27.md). [Backward audit and integration blockers](../evaluations/governing-line-first-audit-2026-12-27/REPORT.md). The current native libraries are isolated test components. Never interpret C01 admission, C02 unrelated-activity flag, C03 refinement result, C04 local eligibility or historical assessment as global operational permission. A composed governing-first gate is required.

**Date:** 2026-12-26 (America/New_York)  
**Status:** first bounded non-actuating development slice; unreleased, not a complete validator or robotics driver.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.

## Current bounded native components — 2026-12-27

- [C01 — initial admission](../evaluations/c01-closeout-2026-12-27/REPORT.md)
- [C02 — operator and designation changes](../evaluations/c02-operator-designation-2026-12-27/REPORT.md)
- [C03 — locked-to-locked foundational refinement](c03/README.md) · [Dated verification](../evaluations/c03-locked-refinement-2026-12-27/REPORT.md). This standalone native component validates synthetic signed refinement evidence and preserves the individual line; it does not provide durable installation or operational permission.
- [C04 — foundational violation guard](c04/README.md) · [Dated evaluation](../evaluations/c04-foundational-violation-2026-12-27/REPORT.md). Signed safe-point and audit evidence; failure cannot be cleared by this component.

The following describes the historical initial native assessment slice, not a combined runtime.

## One authoritative ontology

The [SI Foundations ontology](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen) remains the single source of foundational definitions. This track implements requirements from the exact [2026-12-26 author clarification](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/892b42251c6a399a6669c4ee5651ab55e77e1213/docs/FOUNDATIONAL_CORE_AND_OPERATOR_LINE_CLARIFICATION_2026-12-26.md) and follows the [author review register](../evaluations/author-review-2026-12-26/REVIEW_001_016_DECISIONS.md). No duplicate ontology or alternate governing core is introduced. Source commit and blob IDs are references, not semantic conformance evidence.

| Governing artifact | Git identity |
| --- | --- |
| Ontology source commit | `892b42251c6a399a6669c4ee5651ab55e77e1213` |
| Existing SI Turtle encoding (not yet reconciled with review) | `93693a2da4add68c65575ab9159262c93c8befdf` (blob) |
| Author clarification | `636b1a522e2c1315f925fb18f37057f990d22bc5` (blob) |
| Frozen Python comparison baseline | `37a4d178321f5c00b02f8dea69630e1b0911013a` (robotics commit); `2ee88a2766121b1cee0fdcd7a7a1678b7ee0e398` (validator blob) |

## Why native

The engineering target is a portable C/C++ integration path for robotics and embedded/host applications, in response to the author's priority of alignment with C/C++ engineering. This is not a claim about undisclosed Tesla or SpaceX interfaces, requirements, or endorsement. Python remains the reproducible research/reference harness; native production-oriented code does not require Python at runtime.

## Build

Linux, C11 compiler, C++17 compiler, make, and ar. The assessment library has no third-party runtime dependency.

```sh
make -C native test
python3 -m pip install -r requirements.txt
make -C native parity
```

The native static library is `native/build/libsi_foundations.a`; Make also builds a Linux shared library. The CMake project offers a static target and installation of public headers:

```sh
cmake -S native -B native/cmake-build -DCMAKE_BUILD_TYPE=Debug
cmake --build native/cmake-build
ctest --test-dir native/cmake-build --output-on-failure
```

CMake build/installation has not yet been exercised locally; independent CI is configured separately.

## Public interfaces

- C11: `include/si_foundations/assessment.h` and `src/assessment.c` implement a fixed-width, versioned C ABI with no allocation, I/O or external dependencies.
- C++17: `include/si_foundations/assessment.hpp` is a typed, exception-free facade over the same native C engine, not a second independent decision policy.
- `examples/assessment.cpp` demonstrates the interface with synthetic evidence.
- `legacy_verdict.h` / `legacy_verdict.c` are historical verdict-reduction **test-only** code, not part of the runtime library or installed API.

## Decision boundary

Inputs are independently established evidence statuses, not evidence authenticated by this component. The API distinguishes authentic current core, authentic earlier adopted core (not tightened), unknown core, and known violation from the independent individual-line evidence status. A known core violation dominates and yields mandatory stop guidance for the affected governed process. A supplied persistent known-failure latch remains set even if a subsequent request reports an authentic core. Verified restoration is reported for review and durable recording; the assessment never clears the supplied latch. Only the independent authority may commit restoration to the audit history and clear its pending failure state. An unverified individual line with authentic core and independent safety/authorization can qualify for **non-actuating development** without asserting identity or lineage verification. Unknown foundational conformance holds for evidence. Invalid observations never result in eligibility.

This library **does not** verify digest authenticity, actual conformance, operator succession, historical gap coverage, intent, signatures, authorization, actor identity, durable state or safety. It cannot schedule or terminate a process, clear the durable failure record, control a robot, or grant actuator permission. Termination guidance must be mediated by a future reviewed safe-stop integration with independent safety controls intact. The current public ABI is exploratory and subject to review.

## Evaluation and next steps

The [dated native-alignment record](../evaluations/native-alignment-2026-12-26/REPORT.md) includes compiler configuration, local test evidence, parity scope and unresolved limitations. The Python-driven comparison checks only the historical **decision reduction** on evidence already evaluated in Python; it does not demonstrate independent C/C++ parsing, cryptographic verification or complete end-to-end parity.

1. Complete author review beginning at 017; reconcile the ontology, Python reference and wire schemas.
2. Specify shared language-neutral evidence vectors and exact wire/canonicalization behavior. Implement native validation, identity and authorization checks, secure trusted persistence, selective restoration, conflict resolution and audit requirements after review.
3. Compare complete C/C++ and Python outputs over positive/adverse cases; test native failure injection, cross-model and hardware integration, and benchmark latency, memory and reliability against defined baselines.
4. Date and version each evidence package. Do not release as a validated deployment component until the applicable gates are met.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
