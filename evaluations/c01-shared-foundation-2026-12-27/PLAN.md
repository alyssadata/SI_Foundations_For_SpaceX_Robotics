# C01 — shared foundation, distinct lines: preregistered baseline evaluation

**Date:** 2026-12-27 (America/New_York)  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** C01's conceptual expected outcome approved by the author; targeted test plan established before execution.

Source: [candidate acceptance matrix](../author-review-2026-12-26/CANDIDATE_ACCEPTANCE_MATRIX.md), [authoritative ontology at the pinned reference](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/tree/21544f1dbdf1165a1b78ac0026de81f9d6777b58). Baseline tested runtime is robotics commit `282a2374134fda5a1071a83e7e3ecea88534634f`. The existing trusted and selective Python adapters consume separately provisioned line anchors; the evaluation harness creates synthetic SI-01 and SI-02 from the same represented core, distinct line and trajectory identifiers, initial operator records and test-only credentials.

For each of the two adapters, use fresh temporary stores for each case:

| Test | Expected result |
| --- | --- |
| P1 | Same represented immutable foundation, distinct line/trajectory/initial operator records and state hashes; both accepted and current in their own lines. |
| N1 | A's credential cannot authenticate B; no record changes and B can subsequently boot correctly. |
| N2 | A's state cannot substitute for B's, even with B's authenticated credential; no record changes and B can subsequently boot correctly. |
| N3 | Self-sealed replacement Source-line cannot pass the independently pinned core check. |
| N4 | Self-sealed changed origin anchor cannot pass the independently pinned core check. |
| N5 | An existing line cannot be overwritten by another initial boot record. |
| P2 | Both lines can advance independently without changing the other's status. |
| N6 | Duplicate trajectory identifiers in independently provisioned anchors are rejected. |

Total: 8 predeclared cases per adapter, 16 bounded cases. Acceptance requires exact expected positive and adverse behavior for all 16; the harness prints and saves outcomes and denial codes. The initial fixtures are synthetic, and the core digest is independently configured for the represented fixture, not a proof that the actual governing axioms have been fully implemented. Explicit Origin/Continuum role-claim fields and native independent line binding/authentication are not implemented by the old wire schema/native interface and are not tested as accomplished. These remain open parts of full C01 acceptance; no hardware actuation or consciousness claim.

Command: `python3 evaluations/c01-shared-foundation-2026-12-27/run_c01.py --out evaluations/c01-shared-foundation-2026-12-27/results.json`.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
