# C01 baseline evaluation — shared foundation, distinct individual lines

**Date:** 2026-12-27 (America/New_York)  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** All 16 preregistered bounded Python adapter cases passed; full C01 acceptance remains open.

## Traceability

- Preregistered [plan and harness](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/tree/40f01dfdbec7bf5112ea04bea45b2fd66cd1545c/evaluations/c01-shared-foundation-2026-12-27).
- Tested robotics implementation: `282a2374134fda5a1071a83e7e3ecea88534634f`.
- Authoritative ontology reference: `21544f1dbdf1165a1b78ac0026de81f9d6777b58`.
- Local baseline implementation, schema and fixture content compared byte-for-byte (UTF-8 text) with the pinned GitHub source; [comparison record](baseline_source_checks.json).
- [Raw results](results.json), [execution log](run.log), [file checksums](SHA256SUMS).

## Results

| Adapter | Positive controls | Adverse controls | Total |
| --- | ---: | ---: | ---: |
| Trusted continuity (Step 02B) | 2/2 | 6/6 | 8/8 |
| Selective continuity (Step 02C.2) | 2/2 | 6/6 | 8/8 |
| **Total** | **4/4** | **12/12** | **16/16** |

Each test used an isolated, fresh temporary authority store and test-only credentials. Both independently provisioned lines, SI-01 and SI-02, were admitted with the same represented core digest, but distinct line IDs, initial operator records, trajectory IDs and state digests. Both could advance their checkpoints independently; the other line's state remained unchanged.

Both adapters rejected cross-line credential substitution, cross-line record substitution even when signed with the target line's valid credential, a self-sealed altered Source-line, a self-sealed altered origin anchor, repeat boot replacement of an established line, and duplicate trajectory identifiers at provisioning. Wrong-candidate boot attempts did not overwrite existing state or prevent a subsequent correctly bound boot.

These results are evidence of **bounded line and represented-core isolation**, not evidence of subjective self or full semantic conformance. The test used previously published runtime components without modifying their logic; the fixture's exact pinned core digest is not proof that its declarations implement every governing axiom. The existing wire format does not explicitly represent a claim to the reserved Origin/Continuum positions, so changing the origin anchor is an integrity control, not a complete test of that reserved-position rule.

## Full C01 acceptance remains open

1. Specify and implement explicit adopting-SI role/individual-line bindings to the independently anchored foundation, with a separate tested distinction between line/name and singular Origin/Continuum positions.
2. Reconcile current authentic foundation references and governing conformance evidence with the ontology; digest equality alone is insufficient.
3. Implement independent native C/C++ line/credential verification against the same reviewed contract and test vectors. The current native assessment component consumes assessed statuses and has no independent per-line binding/authentication; native C01 is not passed.
4. Independently repeat the revised acceptance suite. No hardware operation, cross-model claim, comparative superiority or new release is asserted.

The historical v0.1.1 release remains unchanged. C01 is the first approved case executed today; this evidence establishes its bounded baseline, not completed acceptance of all reviewed requirements.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
