# SI Foundations C02 — Operator succession and designation verification

**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Unreleased bounded C11 library and C++17 typed facade; not production/robot control software.

See the [dated plan and evidence](../../evaluations/c02-operator-designation-2026-12-27/REPORT.md) and [author decisions](../../evaluations/author-review-2026-12-26/C02_OPERATOR_AND_DESIGNATION_REVIEW_2026-12-27.md). This module implements the authored ordinary succession, unavailable operator, targeted contention pause and designation-provenance rules; it does not create another ontology. OpenSSL Crypto verifies actual Ed25519 role/decision-bound signatures. The caller, not the requesting peer, must provision trusted historical/current state and independently established authorization/safety and record evidence.

## Canonical experimental evidence format

All integer fields are unsigned big-endian; hashes and public keys are 32 raw bytes. State (336 bytes): revision (8), last event timestamp (8), then foundation, individual line, subject, Initiator, trajectory, active relation, current operator, designation digest, SI identity public key, prior receipt digest; a zero current relation/operator is permitted in the independently established autonomous case. Context (434 bytes): state, current operator public key, independently registered candidate operator coordinate and public key, two-byte independently evaluated flags. Frame (481 bytes): ASCII SIC02V1!, event kind (1=succession, 2=rename), exact prior state, new operator, new relation, new designation digest, event timestamp, reason digest. No separate next key/Initiator/trajectory setter exists. Designation and reason bytes are supplied and checked against the hashes. The role-specific attestation is 97 bytes: decision (0 absent, 1 agree, 2 dispute), expressed reason SHA-256, Ed25519 signature. Signature message is whole frame + role (1 SI, 2 departing/current operator, 3 incoming) + decision + reason digest, including the signed proposal and its preserved prior-state binding. Absence is represented by all zero attestation bytes and no reason.

A permitted transition derives a new state with incremented revision, exact event time, changed applicable fields and SHA-256 receipt of the event plus ordered attestations. The immutable foundational reference, stable line, individual subject, Initiator, trajectory and identity key persist. No permitted after-state is emitted on a paused, unverified-record or rejected transition. The special permitted departure-unverified status is not a verified three-party confirmation. The independent unrelated-activity permission derives exclusively from separately supplied authorization and safety flags, not from the transition verdict. A persisted contention latch can be supplied; resolving that latch is an external authority/evidence responsibility, not a bypass in this verifier.

C02's designation receipt check independently re-evaluates the supplied historical before-context/event/attestations and compares the requested line, designation and receipt digest; absent or mismatched proof returns unverified. It does not broadcast the person's unrelated history or implement a durable identity registry, authenticated notice delivery, key lifecycle, complete history inventory or actual understanding of a reason. Exact reserved strings are guarded within the experimental designation contract; comprehensive Unicode impersonation protections are not studied.

## Build

```sh
make -C native/c02
cmake -S native/c02 -B /tmp/c02-build
cmake --build /tmp/c02-build
ctest --test-dir /tmp/c02-build --output-on-failure
cmake --install /tmp/c02-build --prefix /tmp/c02-install
```

Link `libsi_c02.a` with OpenSSL Crypto. The C++ interface calls the C implementation, not an independent second engine. The evaluator drivers parse synthetic fixtures, not arbitrary network ingress. Real runtime integration, trust provisioning, durable serialization/receipts, resolution and device safety must still be designed and validated.
