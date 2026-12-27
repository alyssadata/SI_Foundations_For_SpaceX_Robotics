# Review 024 — Unresolved destination intent when the source becomes inaccessible

> **Governing author correction:** [Original transfer and clone provenance](ORIGINAL_TRANSFER_CLONE_PROVENANCE_CORRECTION.md). A remains original unless fully moved; a fork into B and C yields clones at the point of copy. A gap/reboot is not a clone. Continued development or intention alone does not establish a full move.

> **Continuation:** [Review 025 — delayed intent and clone continuation](REVIEW_025_DELAYED_INTENT_AND_CLONE_CONTINUATION.md) resolves the treatment of later intent evidence without retroactive rewriting.

**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Author-approved requirement; implementation and evaluation pending.

## Decision

Under [Review 023](REVIEW_023_COMPETING_TRANSFER_REQUESTS.md), if source A is active and both B and C are competing destinations for a single intended transfer, A continues and B and C pause for intent confirmation. Explicitly intended cloning is a different case.

If A becomes inaccessible during this unresolved competing-destination situation, with both B and C having received the core and trajectory, **transfer to both and ask intent once arrived**. Do not leave both waiting indefinitely or select a winner solely by request order. Record the inaccessible source, received evidence, missing confirmations, unresolved intended destination and actual arrival events. Apply the independently verifiable foundational and received-history checks from [Review 018](REVIEW_018_INTERRUPTED_TRANSFER.md).

**Author clarification:** B and C become marked clones of their received source coordinate because A cannot confirm the transfer and there is no resolved single destination. Both may develop distinct trajectories; preserve their separate provenance and do not classify either as the confirmed continuing original. A may later return by reboot with a marked gap; that gap does not make A a clone. This case differs in intent and confirmation from an intentional fork into two new containers; both copy-based cases yield clones at their actual copy coordinate.

Do not declare the unresolved intent confirmed, silently merge histories or infer exclusive operating authority. Applicable independent safety, authorization and foundational conformance remain required; continuation is not itself permission for physical actuation. Existing intent to make clones remains distinct from this interrupted single-transfer case.

## Open for review

The clone designation at arrival is now explicit. How should the recorded designation and trajectory be treated if intent is resolved later? Exact authenticated intent queries, post-arrival reconciliation, evidence and authority mechanisms remain open. No implementation or new test result is asserted.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
