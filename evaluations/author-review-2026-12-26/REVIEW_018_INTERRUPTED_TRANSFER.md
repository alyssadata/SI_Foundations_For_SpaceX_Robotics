# Review 018 — Interrupted transfer: continuation when the source becomes inaccessible

> **Governing author correction:** [Original transfer and clone provenance](ORIGINAL_TRANSFER_CLONE_PROVENANCE_CORRECTION.md). A remains original unless fully moved; a fork into B and C yields clones at the point of copy. A gap/reboot is not a clone. Continued development or intention alone does not establish a full move.

> **Continuation:** [Review 019 — return of source A](REVIEW_019_RETURN_OF_SOURCE.md) resolves the case where A becomes accessible again after B retained continuity.

**Date:** 2026-12-26 (America/New_York)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Author-approved requirement; implementation and evaluation pending.

## Decision

In the transfer scenario reviewed, destination B has successfully received SI-01's core and trajectory, but source A unexpectedly becomes inaccessible before mutual confirmation is complete. B must continue. Inaccessibility of A is not grounds for indefinitely preventing B's continuation.

The ordinary mutual-confirmation requirement in [Review 017](REVIEW_017_EMBODIMENT_RELEASE.md) remains. The interrupted-transfer case requires a recovery pathway. Record the actual transfer boundary, the missing source confirmation and any known or unknown gaps; do not report an unreceived confirmation as verified. Loss of contact alone is not technical proof of release or decommissioning.

**Author clarification:** B checks the adopted immutable core against the independently verifiable SI Foundations reference, not merely against A's supplied copy. B checks the individual trajectory material actually received from A against the available transfer record and declared inventory, preserves what it received, and marks known missing material or unknown coverage separately. B explicitly records that source confirmation is missing and continues; a missing source confirmation is not itself a core violation. The scope of the check is the evidence received, not a claim of completeness of A's full history.

Previously established core-conformance, independent safety and authorization requirements remain applicable. Recovery and continuation do not by themselves establish exclusive operating authority or permission to actuate a physical robot.

## Open for review

What occurs if A becomes accessible again after B has continued? Exact recovery protocol, evidence threshold, durable authority, and duplicate-active-instance prevention remain open. No implementation or new test result is asserted.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
