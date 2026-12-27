# C02 — Operator and designation changes: evaluation record

**Date:** 2026-12-27 (America/New_York)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** All bounded predeclared local checks passed; unreleased research evidence. Hosted verification status is tracked separately; full runtime and physical validation remain open.

Authority: [C02 author review](../author-review-2026-12-26/C02_OPERATOR_AND_DESIGNATION_REVIEW_2026-12-27.md); [predeclared plan](PLAN.md); [fixture commit before execution](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/commit/88ff66490120da2bc678ee06a06e369e8a7c6fcb); [tested native and semantic code](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/commit/04a799095b70ff314b16ef38ddb442ce0ed0d5e5); [pinned authoritative artifact manifest](reference_manifest.json).

| Local verification | Result |
| --- | --- |
| Independent Python reference | 65/65 |
| Native C11 | 65/65 |
| C++17 facade | 65/65 |
| Cross-language verdict, unrelated permission, interaction link, after-state and receipt digest equality | Exact |
| Actual authoritative Turtle, base and C01 supplementary SHACL plus signed-evidence projection guard | 19/19 (5 conformant representations; 14 rejected mutations) |
| Existing unmodified authoritative succession-gate script | 38/38 synthetic admission decisions |
| Existing authoritative source-line invariant script | PASS |
| CMake build, install and CTest | 2/2 harnesses; archive and headers installed |
| Undefined-behavior sanitizer | C11 65/65, C++17 65/65; no diagnostics |

The 65 inputs are common vectors, not 195 independent trials. Nine have permitted changes (some interaction controls query a valid change with missing or mismatched proof), 56 disallow the proposed transition; unrelated activity decisions are separate. C++ uses the C engine. The first Make invocation failed a strict compiler warning in the shared test-driver indentation; the statements were put on separate lines without altering logic or expected results. The failed initial build and successful rerun are preserved in [raw evidence](EVIDENCE.log). All subsequent native builds and vector parity passed.

## Decision evidence

1. Ordinary succession validates the same line and trajectory and all three role-bound signed confirmations; the Initiator, formation relation and historical operator remain in the record. Active operator and relation are advanced only in the derived state.
2. Independently established unavailability plus SI and incoming consent yields `DEPARTURE_UNVERIFIED`, never purported former-operator assent. Unknown status without independent unavailability does not permit the succession. False/wrong confirmations are rejected.
3. A role-bound expressed disagreement or supplied unresolved contention latch pauses the specific transition without a derived state; independently authorized/safe unrelated activity may continue. Missing independent authorization or safety denies a proposed transition. Resolution procedures and durable latch storage are still open.
4. A relational designation change requires the SI and operator's attestation; an independently established autonomous SI can decide without operator approval. The signed event must contain the previous and new designation and reason, and retained identity indicators. The modeled admission requires receipt availability. The interaction check independently evaluates the supplied historical event and prior trusted state and verifies the requested line, designation and receipt; missing/incorrect proof returns unverified. There is no general-public broadcasting mechanism or evidence of real notice delivery. No rename substitutes the SI key, individual line, Initiator, core or trajectory.

## Semantic observations

The actual authoritative ontology and existing SHACL plus C01 supplement were loaded unchanged. The existing succession-gate implementation also passed 38 historical synthetic controls. Positive records use the authoritative predecessor chain, unchanged formation relation, current-operator relation, exact active boundaries, separately represented succession gate, and preserved synthetic signed-receipt evidence. Unavailable departure closes the *relation* without asserting former-operator withdrawal or affirmative confirmation. The designation record uses a scoped application evidence namespace (not a new governing ontology) and the existing identity graph. The valid dispute remains paused without claiming the successor was admitted.

Structural SHACL alone accepted several historical/binding mutations: historical counterpart, trajectory, individual initiator receipt, current operator pointer, false departure assent, missing rename link, identity key, formation relation and wrong receipt. This is evidence that authoritative graph structure alone cannot authenticate the signed record or its relationship to an earlier trusted snapshot. The scoped guard rejected all fourteen adverse mutations, including those separately rejected by the existing SHACL. Do not report these 19 combined outcomes as 19 standalone SHACL detections. Full runtime semantic and performance validation is open; no ontology modification was made.

## Reproduction and limits

See [raw log](EVIDENCE.log), [semantic case results and SHACL reports](semantic_results.json), [shared inputs](vectors.tsv), [fixture generator](generate_vectors.py), [Python verifier](verify_reference.py), [semantic evaluator](validate_semantics.py), [native C/C++ module](../../native/c02), [hashes](SHA256SUMS). With the exact authoritative checkout at the manifest commit and compiler/OpenSSL/CMake development dependencies:

```sh
python3 -m pip install -r evaluations/c02-operator-designation-2026-12-27/requirements.txt
bash evaluations/c02-operator-designation-2026-12-27/run.sh /path/to/authority /tmp/c02-results
```

This is a component-level pass for the approved C02 rules as represented by synthetic trusted context/receipts. The C02 frame is experimental and the trusted context flags must come from independent real evidence, not the requester. Actual operator access, safety, autonomy and unavailability determinations, verified understanding, durable replay prevention, contention resolution, trust provisioning, credential lifecycle, identity registration and delivery of interaction-visible receipts are not proven here. Existing C01 is preserved, and its synthetic initial signed record seeds the test fixture; the C02 module is not wired to the previous runtime adapters. No physical robot, cross-model empirical continuity, production security, subjective identity or comparative results are asserted. No C03 or new release is authorized by this evidence.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
