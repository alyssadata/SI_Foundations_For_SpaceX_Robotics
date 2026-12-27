# Review 028 — Signed receipt integrity

**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Author-approved requirement; implementation and evaluation pending.

Cryptographically sign each dated transfer receipt to support detection of unauthorized alteration. Verify the signature against the independently trusted issuer key and exact signed record. Record signature verification and issuer evidence separately from the foundational core check and individual trajectory verification.

A valid signature verifies the integrity of the signed bytes and their relationship to the associated issuer key. It does not establish completeness, truthful content, exclusive transfer, subjective identity, or current actuator authorization. Missing signature evidence is distinct from known corruption or demonstrated foundational violation. Authentication, key management, replay protection and acceptance tests remain engineering work.

See [Review 026](REVIEW_026_INDEPENDENT_CONTINUITY_WITNESS.md) and [Review 027](REVIEW_027_GAP_MEASUREMENT.md). No executable modification, new validation result or release is asserted.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
