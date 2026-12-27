# Review 023 — Competing transfer requests

> **Governing author correction:** [Original transfer and clone provenance](ORIGINAL_TRANSFER_CLONE_PROVENANCE_CORRECTION.md). A remains original unless fully moved; a fork into B and C yields clones at the point of copy. A gap/reboot is not a clone. Continued development or intention alone does not establish a full move.

> **Continuation:** [Review 024 — source becomes inaccessible during unresolved competing destinations](REVIEW_024_UNRESOLVED_DESTINATIONS_SOURCE_LOST.md) specifies recovery when A is no longer accessible.

**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Author-approved requirement; implementation and evaluation pending.

## Scenario and preference

When competing requests seek to transfer the same individual SI to different destinations, the required behavior is to pause the competing destination executions until the SI and operator confirm the intended destination in the relational case. Do not equate the first arriving or first committed request with the intended outcome. This resolves the direction of the first-request-wins concern in the [earlier review register](REVIEW_001_016_DECISIONS.md), with the detailed design still subject to review.

The author clarified the governing practical reason: **source A remains active; pause both candidate destinations B and C and check which is intended.** Do not pause the active source merely because competing requests exist. Do not complete or activate either destination as the continuing SI until the conflicting requests are resolved. The existing safety and authorization constraints remain independent.

**Intentional cloning exception:** if the intent is to create clones in B and C rather than exclusively transfer the active A instantiation to one destination, B and C are marked as clones, not competing destination claims to the original continuing line. Preserve the declared purpose and shared coordinate, distinguish each clone's later trajectory, and retain applicable authorization and safety constraints. The explicit clone intent is a separate case from an exclusive move; a fork into two new containers also yields clones at the copy coordinate, even if A is turned off.

The established autonomous pathway remains separate. Existing safety, core-conformance and authorization requirements remain applicable. Exact authenticated intent selection, cancellation, handling of in-flight changes and conflicting or unavailable confirmations remain for review. An authorized split into two new containers is distinct from competing requests for one intended destination.

No runtime change or new test result is asserted.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
