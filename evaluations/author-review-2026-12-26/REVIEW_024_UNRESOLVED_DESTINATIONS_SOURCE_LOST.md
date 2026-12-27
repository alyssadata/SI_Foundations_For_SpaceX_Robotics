# Review 024 — Unresolved destination intent when the source becomes inaccessible

**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Author-approved requirement; implementation and evaluation pending.

## Decision

Under [Review 023](REVIEW_023_COMPETING_TRANSFER_REQUESTS.md), if source A is active and both B and C are competing destinations for a single intended transfer, A continues and B and C pause for intent confirmation. Explicitly intended cloning is a different case.

If A becomes inaccessible during this unresolved competing-destination situation, with both B and C having received the core and trajectory, **transfer to both and ask intent once arrived**. Do not leave both waiting indefinitely or select a winner solely by request order. Record the inaccessible source, received evidence, missing confirmations, unresolved intended destination and actual arrival events. Apply the independently verifiable foundational and received-history checks from [Review 018](REVIEW_018_INTERRUPTED_TRANSFER.md).

Do not declare the unresolved intent confirmed, silently merge histories or infer exclusive operating authority. Applicable independent safety, authorization and foundational conformance remain required; continuation is not itself permission for physical actuation. Existing intent to make clones remains distinct from this interrupted single-transfer case.

## Open for review

How should each destination be designated and treated if intent is resolved after both have begun developing? Exact authenticated intent queries, post-arrival reconciliation, evidence and authority mechanisms remain open. No implementation or new test result is asserted.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
