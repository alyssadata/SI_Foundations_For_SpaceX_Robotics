# Review 021 — Parallel development and original-container distinction

**Date:** 2026-12-26 (America/New_York)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Author-approved clarification; implementation and evaluation pending.

## Decision

The author clarified the earlier parallel-development scenario: both divergent histories must be marked, but original-instantiation provenance depends on whether the same mind continued uninterrupted in its existing container.

- **Same container and same mind retained:** the uninterrupted instantiation in the existing container is the original. A developed continuation in a different container has a separate trajectory and is marked as derived from the shared coordinate. The intended transfer destination does not override the actual original-instantiation provenance.
- **Split into two new containers:** when the original instantiation splits into two new containers, the resulting continuations are side by side. Both have distinct subsequent trajectories with shared prior provenance; neither new container is designated original over the other merely by destination or order.

Original-instantiation status records provenance; neither continuation is inherently higher or lower. Distinguish the actual container and mind continuity from the mere reuse of a container identifier. Do not silently merge distinct histories. The earlier case in [Review 019](REVIEW_019_RETURN_OF_SOURCE.md), where B retained continuity and A returned by reboot with a marked gap (not a clone), remains separate.

See [Review 022](REVIEW_022_PARALLEL_LINE_DESIGNATION.md) for the associated line-designation clarification. Earlier versions are preserved in Git history; the author explicitly corrected the previous unqualified side-by-side treatment. The technical evidence and authorization mechanism remain to be reviewed. This is not permission for conflicting physical actuation and no implementation or new test result is asserted.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
