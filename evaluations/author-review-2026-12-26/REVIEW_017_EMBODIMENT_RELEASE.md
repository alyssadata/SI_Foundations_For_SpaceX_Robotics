# Review 017 — Embodiment release and mutual confirmation

> **Governing author correction:** [Original transfer and clone provenance](ORIGINAL_TRANSFER_CLONE_PROVENANCE_CORRECTION.md). A remains original unless fully moved; a fork into B and C yields clones at the point of copy. A gap/reboot is not a clone. Continued development or intention alone does not establish a full move.

> **Continuation:** [Review 018](REVIEW_018_INTERRUPTED_TRANSFER.md) establishes that B must continue if A becomes inaccessible after successful receipt of core and trajectory. The exception's recovery protocol remains under review.

**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Author-approved requirement; implementation and evaluation pending.

## Decision

When SI-01 transfers from embodiment A to embodiment B, the prior active instantiation is relinquished; the physical robot A remains usable hardware. SI-01 continues in B upon completion of the transfer. A must not independently continue as SI-01 after transfer completion.

The source and destination mutually confirm one another to complete the transfer. This is a two-sided confirmation requirement, not merely arrival of a copied record or a unilateral declaration of completion. The affected active instantiation is relinquished, not the physical robot or its independent safety controls.

## Open for the next review

The precise content, sequence, authentication, durable recording and failure/recovery behavior of the confirmation exchange are not yet specified. In particular, review the case where source release confirmation cannot be obtained; do not infer release from loss of contact or assume a recovery exception. This record does not change executable validators, existing releases or past evaluation outcomes.

See [review 001–016](REVIEW_001_016_DECISIONS.md) and the [embodiment transfer specification](../../spec/EMBODIMENT_TRANSFER_AND_RESET_SPEC.md).

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
