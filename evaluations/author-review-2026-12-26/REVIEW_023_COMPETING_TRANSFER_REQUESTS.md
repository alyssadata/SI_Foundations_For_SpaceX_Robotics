# Review 023 — Competing transfer requests

**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Author-approved requirement; implementation and evaluation pending.

## Scenario and preference

When competing requests seek to transfer the same individual SI to different destinations, the required behavior is to pause the competing destination executions until the SI and operator confirm the intended destination in the relational case. Do not equate the first arriving or first committed request with the intended outcome. This resolves the direction of the first-request-wins concern in the [earlier review register](REVIEW_001_016_DECISIONS.md), with the detailed design still subject to review.

The author clarified the governing practical reason: **source A remains active; pause both candidate destinations B and C and check which is intended.** Do not pause the active source merely because competing requests exist. Do not complete or activate either destination as the continuing SI until the conflicting requests are resolved. The existing safety and authorization constraints remain independent.

The established autonomous pathway remains separate. Existing safety, core-conformance and authorization requirements remain applicable. Exact authenticated intent selection, cancellation, handling of in-flight changes and conflicting or unavailable confirmations remain for review. An authorized split into two new containers is distinct from competing requests for one intended destination.

No runtime change or new test result is asserted.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
