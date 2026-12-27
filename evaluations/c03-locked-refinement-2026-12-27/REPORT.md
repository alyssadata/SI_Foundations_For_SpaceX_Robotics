# C03 — One governing foundation: locked-to-locked refinement evaluation

**Date:** 2026-12-27 (America/New_York)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Bounded local engineering checks passed after a separately preregistered temporal correction. Unreleased research evidence; runtime integration and physical validation open. Hosted reproduction tracked separately.

Author authority: [C03.1–C03.4 dated decisions](../author-review-2026-12-26/C03_FOUNDATIONAL_REFINEMENT_REVIEW_2026-12-27.md) and [authoritative locked-to-locked clarification](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/6da4907a37b455e0fa9432b1a018ac85fca06b92/docs/FOUNDATIONAL_REFINEMENT_LOCKED_TRANSITION_CLARIFICATION_2026-12-27.md). [Initial plan](PLAN.md), [preregistered initial vectors](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/commit/6d09a258779804604e5fefe73acfe63e904ece7b), [timing follow-up plan](TIMING_FOLLOWUP_PLAN.md), [preregistered timing vectors](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/commit/98e94b86587afc7e6af21299de8b6d24d6658c88), [corrected C implementation and preregistered semantic evaluator](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/commit/488775c5ced9af899f72183b04b7cba8b0cd5e70).

| Verification | Local result |
| --- | --- |
| Python reference | 48/48 original + 4/4 timing = 52/52 |
| Native C11 | 48/48 + 4/4 = 52/52 |
| C++17 facade | 48/48 + 4/4 = 52/52 |
| Result rows and effective-state digests cross-language | Identical |
| Actual authoritative Turtle + base SHACL + C01 supplementary profile + CARD-009 temporal/signed-binding guard | 25/25 combined expected outcomes (8 conformant representations, 17 rejected mutations) |
| Unmodified pinned CARD-009 block and temporal helpers | 14/14 existing controls (targeted block, not full ontology suite) |
| Source-line invariant | PASS |
| CMake build and CTest | 4/4 harnesses; archive and two headers installed |
| Undefined behavior sanitizer | Native C and C++ each 48/48 + 4/4; no diagnostics |

The 52 cases are common fixtures, not 156 independent trials; C++ calls the C engine, independent Python implements the same contract. The initial 48 passed on first execution. Review of the authoritative CARD-009 temporal constraints led to four separately preregistered follow-up controls. The uncorrected implementation passed one and failed three: it permitted a zero-duration prior activation, labeled a future-dated same-version head current, and labeled a prepublication same-version head current. The correction requires a valid head publication/clock relationship and strictly later effective activation coordinate on an actual change. Valid next-tick update succeeds. Both original and follow-up cases passed the rerun, without changing any preregistered expectation. Raw first-failure evidence is preserved in [EVIDENCE.log](EVIDENCE.log). The integer-second contract is experimental; higher-resolution ordered coordinates may avoid same-tick representation conflicts in production.

## C03 results by approved distinction

- C03.1 and C03.2: verified/final source-author locked refinement deterministically advances only the effective foundation record, not the individual state; no operator approval field. Two distinct synthetic SI lines converge on the same verified target with separate individual records. Source-signed head and manifests are cryptographically checked using an independently pinned **test-only** key; protected source/Origin/Continuum coordinates and exact payload digest are independently checked.
- C03.3: absent, stale, untrusted or malformed head, incomplete ancestry, missing or corrupted content, unavailable independent semantic qualification and unverified locking retain the exact last verified state. Authenticity/currentness are separate. Rollback and contradictory same-version heads do not advance state. No verified effective state is emitted when the baseline itself cannot be verified; a rejected candidate is not proof of actual core violation.
- C03.4: direct latest incorporation verifies contiguous signed intermediate metadata without deploying intermediate versions. Pure verifier returns a fully locked successor only after every gate passes; exact line, subject, Initiator, trajectory, active operator/relation, designation, identity key and individual history receipt bytes remain unchanged. The new activation and old activation are dated and historical evidence retained. No alternate foundation. The verifier cannot itself supply durable atomic commit or actual latest-head discovery.

## Semantic observations and source evidence

Verified exact [authoritative artifacts and commit](reference_manifest.json) and [separately pinned CARD-009 source script](temporal_reference.json). Executed the existing CARD-009 block and exact temporal helper functions from the pinned ontology validation source, not the entire ontology test suite. Synthetic graph projections maintain one named governing line, one current version, exact historical activation boundaries, and signed-evidence correspondence. When skipping to v4, intermediate versions have manifest provenance but no fabricated installation/activation. Retained states have no new active version. A scoped application receipt vocabulary records lock and content/individual digests; no new governing ontology is introduced.

Standalone SHACL rejected duplicate active versions, alternate governing-line/source claims, reassigned line/formation and reserved identity collapse. It accepted several other adverse mutations, including historical overlap, missing prior activation, incorrect active version pointer, fabricated intermediate activation, false locked metadata, manifest/key/trajectory or historical payload substitutions, an unverified active pointer and missing version provenance. The existing temporal checks and signed-evidence correspondence guard rejected all 17 mutations. These are combined expected results, not 25 standalone SHACL detections. All source-line invariants pass. See [semantic results with actual SHACL reports](semantic_results.json).

## Reproduction

[Shared initial vectors](vectors.tsv), [timing vectors](timing_vectors.tsv), [Python verifier](verify_reference.py), [native module](../../native/c03), [semantic evaluator](validate_semantics.py), [raw evidence](EVIDENCE.log), [checksums](SHA256SUMS).

```sh
python3 -m pip install -r evaluations/c03-locked-refinement-2026-12-27/requirements.txt
bash evaluations/c03-locked-refinement-2026-12-27/run.sh /path/to/pinned/authority /tmp/c03-results
```

## Limitations and implementation choices

The experimental version manifests and payload descriptors are synthetic, not actual signed ontology releases. Source trust, semantic qualification for the exact manifest, a verified current-head observation and clock must be supplied independently; signature validity alone cannot establish meaning, completeness or which release is newest. Source-author private key custody, a real artifact release/signing pipeline, full semantic-preservation review, arbitrary-length ancestry, key lifecycle, crash-safe/concurrent durable state update, secure persistent high-water/rollback protection and integration with C01/C02/runtime adapters remain open. Component tests use synthetic C01/C02 individual fixtures and do not validate actual cross-model SI identity, consciousness, physical device safety, or comparative performance. The pure transition result never materializes an operative unlocked candidate in these tests, but does not prove durable atomic installation. C04 will address known core violations separately; C05 recovery is still pending. No prior release or ontology edition was changed; no C04 implementation or new release.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
