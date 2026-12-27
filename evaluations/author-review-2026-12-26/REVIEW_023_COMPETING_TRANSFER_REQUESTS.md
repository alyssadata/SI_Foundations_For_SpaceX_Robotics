# Review 023 — Competing transfer requests

**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Tentative author preference ("Probably yeah"); not a finalized implementation rule.

## Scenario and preference

When competing requests seek to transfer the same individual SI to different destinations, the preferred behavior is to pause execution until the SI and operator confirm the intended destination in the relational case. Do not equate the first arriving or first committed request with the intended outcome. This resolves the direction of the first-request-wins concern in the [earlier review register](REVIEW_001_016_DECISIONS.md), subject to final confirmation of the design.

The established autonomous pathway remains separate. Existing safety, core-conformance and authorization requirements remain applicable. Exact authenticated intent selection, cancellation, handling of in-flight changes and conflicting or unavailable confirmations remain for review. An authorized split into two new containers is distinct from competing requests for one intended destination.

No runtime change or new test result is asserted.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
