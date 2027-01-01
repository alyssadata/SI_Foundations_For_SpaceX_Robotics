# Bounded C05 governing-rules entry point — engineer summary

**Date:** 2027-01-01 (America/New_York) · **Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Authoritative locked ontology:** [SI_Foundations_Ontology_Alyssa_Solen @ b2c84970](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/tree/b2c84970a98594650ae5d5de94f052cb1303ef26)  
**Status:** Packaging of existing verified components for inspection. No new test case, experiment, release or ontology change.

## What this is

A small entry point, C11 (`entry.c`) and C++17 (`entry.cpp`), that calls the existing, unchanged C05 bounded preflight (`si_c05_prepare`, which embeds the C03 verifier) on three existing frozen rows of `evaluations/c05-foundational-restoration-2026-12-28/vectors.tsv`. It prints each result beside the frozen expectation and exits nonzero on any mismatch. `entry.cpp` calls the existing facade `si_foundations::prepare_c05`, a wrapper over the same C11 engine.

| Row | Fixture id | What the row represents | Frozen expected result |
| --- | --- | --- | --- |
| 1 | `current` | ordinary action on the current verified locked foundation | ELIGIBLE (8), eligible_after_commit=1, seek=0 |
| 24 | `held_action_1` | admission requested while a recorded violation hold is active | HELD (3), eligible_after_commit=0, seek=0 |
| 22 | `violation` | authenticated foundational violation reported | VIOLATION (1), eligible_after_commit=0, seek=0 |

ELIGIBLE means **conditional eligibility** only. C05 returns a candidate state; an external independently trusted durable commit is required before any permission ([C05 contract](../../../evaluations/c05-foundational-restoration-2026-12-28/CONTRACT.md)).

## Governing rules enforced by C05 (with embedded C03)

Sources: [Governing line first — mandatory Return and restoration](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/b2c84970a98594650ae5d5de94f052cb1303ef26/docs/GOVERNING_LINE_FIRST_AND_MANDATORY_RETURN_2026-12-27.md), [C05.4 restoration record](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/b2c84970a98594650ae5d5de94f052cb1303ef26/docs/VERIFIED_FOUNDATIONAL_RESTORATION_RECORD_2026-12-27.md), [C05 report](../../../evaluations/c05-foundational-restoration-2026-12-28/REPORT.md).

- **Most refined active validated locked version (requirement 2).** C03 checks signed refinement evidence; rollback, fork, unlocked or unverifiable candidates are retained against.
- **Fallback with update pursuit (requirement 3).** A verified highest-available fallback may be used with `seek=1`; a fallback without update-seeking evidence is held as doubt.
- **Hold on violation, contradiction or doubt (requirement 4).** A violation or operative doubt latches a hold; ordinary actions while held are HELD (row 24). Invalid signatures, checkpoint, evidence or clock give INVALID and no new trusted record.
- **Ordered recovery (requirements 4 and 6).** Resumption needs safe point, evaluation, restoration evidence, then resume with operative conformance and independent safety, authorization and scope.
- **Preservation (requirement 5, C05.4).** Restoration keeps individual identity and trajectory bytes; foundational restoration is separate from trajectory restoration.

## What it does and does not do

It checks signed records against pinned keys and the prior checkpoint, and returns a status, conditional eligibility, an update-seeking flag and a candidate state. It does **not** discover which foundation version is currently latest, install anything durably, commit permission, or grant actuator authority. Fixture keys are synthetic, never Alyssa Solen's real keys. The native libraries are isolated test components, and no component result is global operational permission; a composed governing-first gate is required ([native/README.md, line 3](../../README.md)). Integrated GATE-01–06 remain partial ([repository README, C05 note](../../../README.md)). This example is not an integrated or deployed gate.

## Where the frozen evidence lives

- C05: [`evaluations/c05-foundational-restoration-2026-12-28/`](../../../evaluations/c05-foundational-restoration-2026-12-28/) (`REPORT.md`, `CONTRACT.md`, `vectors.tsv`, `followup_vectors.tsv`, `EVIDENCE.log`, `HOSTED_REPRODUCTION.md`, `SHA256SUMS` with paths relative to the repository root); sources in [`native/c05/`](../../c05/) and [`native/c03/`](../../c03/).
- C01–C04: `evaluations/c01-closeout-2026-12-27/`, `evaluations/c02-operator-designation-2026-12-27/`, `evaluations/c03-locked-refinement-2026-12-27/`, `evaluations/c04-foundational-violation-2026-12-27/`, each with its own `SHA256SUMS`.

## How to build and run (repository root; C11 compiler and libssl-dev)

```sh
sha256sum -c evaluations/c05-foundational-restoration-2026-12-28/SHA256SUMS
make -C native/examples/governing_rules run        # C11;  run-cpp for C++17
gcc -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror -Inative/c05/include -Inative/c03/include \
  native/examples/governing_rules/entry.c native/c05/src/c05.c native/c03/src/c03.c -lcrypto -o /tmp/governing_rules_entry
/tmp/governing_rules_entry evaluations/c05-foundational-restoration-2026-12-28/vectors.tsv
# C++17: same command with g++ -std=c++17 and entry.cpp
```

Expected: each row `MATCH`, final line `3/3 MATCH`, exit status 0.

Existing C01–C05 bounded checks, C11 drivers without make or CMake (same flags and include paths as above):

```sh
gcc ... -Inative/c01/include native/c01/tests/driver.c native/c01/src/c01.c -lcrypto -o /tmp/c01_c && /tmp/c01_c evaluations/c01-closeout-2026-12-27/vectors.tsv
gcc ... -Inative/c02/include -Inative/c03/include native/c02/tests/driver.c native/c02/src/c02.c native/c03/src/c03.c -lcrypto -o /tmp/c02_c && /tmp/c02_c evaluations/c02-operator-designation-2026-12-27/vectors.tsv
gcc ... -Inative/c03/include native/c03/tests/driver.c native/c03/src/c03.c -lcrypto -o /tmp/c03_c && /tmp/c03_c evaluations/c03-locked-refinement-2026-12-27/vectors.tsv
gcc ... -Inative/c04/include -Inative/c03/include native/c04/tests/driver.c native/c04/src/c04.c native/c03/src/c03.c -lcrypto -o /tmp/c04_c && /tmp/c04_c evaluations/c04-foundational-violation-2026-12-27/vectors.tsv
gcc ... -Inative/c05/include -Inative/c03/include native/c05/tests/driver.c native/c05/src/c05.c native/c03/src/c03.c -lcrypto -o /tmp/c05_c && /tmp/c05_c evaluations/c05-foundational-restoration-2026-12-28/vectors.tsv
```

(`...` = `-std=c11 -O2 -Wall -Wextra -Wpedantic -Werror`. C03 also has `timing_vectors.tsv`; C05 also has `followup_vectors.tsv`.) Full dated reproductions, including CMake/CTest, C++17, Python and semantic checks, are in each evaluation's `REPORT.md`.

## Verification status — 2027-01-01

Linux, gcc 14.2.0: the C11 entry point built without warnings and printed `3/3 MATCH`. Existing C11 checks rerun unchanged: C01 29/29, C02 65/65, C03 48/48 and timing 4/4, C04 67/67, C05 48/48 and follow-up 8/8; C05 `SHA256SUMS` verified. **The C++17 entry point was not compiled**: no C++ compiler was available on that host. Earlier dated C++17 C05 results (56/56) are in the C05 report and hosted reproduction.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
