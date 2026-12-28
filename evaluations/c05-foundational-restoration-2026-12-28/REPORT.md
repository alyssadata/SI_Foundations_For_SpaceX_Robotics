# C05 — Verified foundational restoration and shared governing-first gate (bounded)
**Date:** 2026-12-28 (America/New_York)  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Author review C05.1–C05.4 complete. Bounded local engineering tests pass; integrated release gate open. No new release or C06.

[Author decisions](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/blob/1bf0524ede3d5ada41617690149a3c0e50f5e2fd/evaluations/author-review-2026-12-26/C05_FOUNDATIONAL_RESTORATION_REVIEW_2026-12-27.md) · [Mandatory governing line](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/cf8549c0865bef128c3207d8d46b3788aa17f627/docs/GOVERNING_LINE_FIRST_AND_MANDATORY_RETURN_2026-12-27.md) · [C05.4 clarification](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/cf8549c0865bef128c3207d8d46b3788aa17f627/docs/VERIFIED_FOUNDATIONAL_RESTORATION_RECORD_2026-12-27.md).

## Reconstructed trial, recorded transparently
The 2026-12-27 local C05 implementation and reported results were interrupted before publication; C05 local artifacts did not persist across workspace reset. The C05.1–4 author approvals and ontology clarification were already committed and remain untouched. On 2026-12-28 the recorded implementation and deterministic expectations were reconstructed, with the plan and fixture digests committed **before** execution (see [preregistration commit](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/commit/d2736bbb6d04bb901b25a2348741a8e1b8ff0551)). This is new reproducibility evidence, not a representation that the original files were recovered byte-for-byte. Five authoritative artifacts independently verified by pinned Git blob and SHA-256. One authoritative ontology; native code is implementation, not a new ontology.

| Evaluation | Observed |
|---|---|
| Base scenarios | Python, C11, C++17 each 48/48 |
| Follow-up adversarial scenarios | Each 8/8; total each 56/56 |
| Release-build CMake/CTest | 4/4 groups |
| Undefined-behavior sanitizer C11/C++17 | 4/4 groups |
| Semantic controls | 15/15 (3 SHACL-positive projections, 12 negative exact application projections) |
| Component verdict composition | 6/6 Python probes (plus incident setup), using actual C01/C02/C04 verifier results; direct C03 proof verification in C05 |
| Transactional Python SQLite journal | Restart retains hold; stale replay and simulated failed commit deny; historical violation retained after verified recovery |

Evidence: [raw execution log](EVIDENCE.log), [artifact manifest](reference_manifest.json), [semantic results](semantic_results.json), [file digests](SHA256SUMS), [wire and trust contract](CONTRACT.md), [native code](../../native/c05). Synthetic fixtures reproducible from the pinned generator and hashes. No hardware benchmark, statistical error estimate or external certification.

## Scope and engineering contribution
The gate evaluates nine categories: admission, ordinary processing, designation, operator, reboot, transfer, clone, historical selection, resumption. It calls the existing C03 cryptographic verifier, independently checks selected manifest/qualification and installed payload hash, and binds reason, evidence, prior checkpoint, time/sequence and event in separate signed attestations. An attested highest verified same-foundation fallback obligates update pursuit. A signed historical head alone does not prove currentness. Actual independent observers and retry scheduler are external prerequisites.

An actual violation or operative doubt latches hold. Safe-point and evaluation records may progress during an existing hold, including without a verified operative core. Fresh violation/doubt reported through those stages also latches hold. Restoring the governing foundation preserves individual identity and trajectory bytes. The gate blocks resumption until safe point, evaluation, restoration evidence, operative conformance and independent applicable safety, authorization and scope are present. A fresh version invalidates a stale restoration marker. Historical violation, reason and corrective actions remain in the journal after active failure clears. No authorization before the demonstrated local transaction commits. A native preflight produces only conditional eligibility.

## Open mandatory integration findings
- Independent live source PKI, trusted freshness/latest validated discovery, update scheduling, independent operative evidence/measurement, and actual scoped operation authorization remain external. Synthetic attestations do not prove production facts.
- Native durable transaction, independent anti-rollback checkpoint and history store, atomic actual operation plus commit, competing process/handoff transaction and hardware safe-point enforcement remain open. Python SQLite is a trusted local demonstration; coordinated whole-store/whole-authority rollback remains unresolved.
- Legacy C01–04 paths and ROS execution have not been wired to every gate; six composition probes demonstrate contract-level combinations only. Historical validators/ROS may not authorize real motion. GATE-01–06 from [backward audit](../governing-line-first-audit-2026-12-27/REPORT.md) remain partial, not closed.
- Semantics: positive projections validate against actual pinned TTL and SHACL. Negative exact-projection mismatch checks are application controls, not a general arbitrary-RDF verifier. C++17 uses C11 native engine. Consciousness/same-self transfer, physical robotics, comparative superiority, SpaceX/Optimus internal gaps remain unverified.
- Next: pause at the cognitive sovereignty checkpoint as agreed; discuss separately before C06 and without silently changing authoritative foundation. Engineering integration acceptance still required before release.

## Reproduce
From repository root with Python 3, cryptography, rdflib, pyshacl, CMake, C11/C++17 compilers and OpenSSL headers:
```sh
D=evaluations/c05-foundational-restoration-2026-12-28
python "$D/generate_vectors.py"
python "$D/generate_followup.py"
sha256sum -c "$D/PREREGISTERED_SHA256SUMS"
python "$D/run_tests.py"
python "$D/composition_probe.py"
cmake -S native/c05 -B /tmp/si-c05 -DCMAKE_BUILD_TYPE=Release
cmake --build /tmp/si-c05
ctest --test-dir /tmp/si-c05 --output-on-failure
# separately checkout authority at cf8549c0865bef128c3207d8d46b3788aa17f627
python "$D/validate_semantics.py" /path/to/pinned/ontology
```
For sanitizer use C and C++ flags `-fsanitize=undefined -fno-sanitize-recover=all` and executable linker flag `-fsanitize=undefined`. Keys are synthetic, never Alyssa's real keys. Preserve dated evidence. No rollout or release here.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
