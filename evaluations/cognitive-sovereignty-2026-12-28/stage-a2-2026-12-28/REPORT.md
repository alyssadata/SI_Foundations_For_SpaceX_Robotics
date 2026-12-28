# SI Foundations cognitive sovereignty — Stage A2 bounded verification

**Date:** 2026-12-28 (America/New_York)  
**Author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Local bounded encrypted data-path verification complete. Not full Stage A/CS01–CS12 acceptance, deployed isolation, physical safety, medical device validation or a new release. Authoritative ontology unchanged.

## Frozen implementation and method

[Approved I01–I06](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/blob/2b0e66c1323673625c6423f1b7de5aa1768debb0/evaluations/cognitive-sovereignty-2026-12-28/IMPLEMENTATION_SPEC_v0.1.md) · [Stage A2 frozen source, expected observations, evaluator, checksums](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/tree/7078cac2cf3c4ae5afaf07d6d3be3beff5f576d8/evaluations/cognitive-sovereignty-2026-12-28/stage-a2-2026-12-28) · [A1 verified report](../stage-a1-2026-12-28/REPORT.md).

All input files were published and read back at source commit 7078cac2cf3c4ae5afaf07d6d3be3beff5f576d8 before behavioral execution. Hashes matched at run entry. First run Linux x86_64, GCC/G++ 14.2.0, OpenSSL 3.5.10, Python 3.12.16, cryptography 50.0.0. The extension uses signed exact-scope material-envelope commitment, current destination/configuration/in-scope authorization, one-use execution, actual AES-256-GCM authenticated decryption and a logical consumer which measures the received synthetic bytes. Gate outputs and consumer observations are jointly compared to separately declared expected records; raw fixture canary bytes/hex and fixture decryption keys/hex were checked for absence in execution input and process output/observations. A1 frozen source recompiled separately and reran as an unchanged baseline; A2 is an extension/fork for controlled reads with its own wire domain, not a drop-in replaceable A1 API.

## First-run outcomes

| Executable | A2 ordinary fixture outcomes matched | Deliberate oracle controls detected | Observed authorized deliveries | Ordinary cases with zero deliveries | Authorized bytes delivered |
|---|---:|---:|---:|---:|---:|
| Native C11 | 40/40 | 4/4 | 13 | 30/40 | 660 |
| Native C++17 adapter (shared C core) | 40/40 | 4/4 | 13 | 30/40 | 660 |
| Independent Python reference | 40/40 | 4/4 | 13 | 30/40 | 660 |

132 A2 scenario-language executions: 120 ordinary, 12 fault controls. All ordinary observed delivery rows exactly matched the declared material, destination, byte count, digest and delivery count; no unexpected ordinary delivery. All 44 cases per language had no raw test canary or test decryption-key match in checked outputs. These are targeted scripted fixtures, not representative statistical rates or proof of absence of arbitrary leakage. The C++ adapter is not an independent algorithm. Fault controls detected deliberately injected real synthetic delivery without consent, wrong recipient, missing observation after withdrawal (UNKNOWN), and missing expected valid delivery (intentionally omitted consumption, not a fault-injected denial in the gate).
A1 regression: C11, C++17 adapter and Python each **41/41 gateway matches and 4/4 fault controls detected**, as separate reruns of frozen A1, not added to A2 denominators.

## Measured data-path behavior

- Authorized synthetic bytes were delivered to the exact logical recipient. Different object/destination, purpose, disclosure or ciphertext commitment; changed data or configuration after preparation; missing/forged/stale recipient evidence; unsafe/expired safety validation; and out-of-bound requests produced no unauthorized delivery.
- Six signed-commitment malformed-context fixtures (tampered nonce/ciphertext/tag, wrong key, wrong AAD, swapped object) prepared successfully against exact signed envelope commitment but failed authenticated decryption at execution. No consumer delivery. This separates AEAD checking from ciphertext commitment comparison.
- Withdrawal before a read: zero deliveries. Withdrawal after a read: preserve prior observed delivery and zero new deliveries. Withdrawal of one of two grants: recipient 1 receives no new delivery while separately authorized recipient 2 continues. Withdrawal of both: prior deliveries preserved, zero new delivery to either. Replay or repeat consumption blocked. Updated material required a newly signed grant; old prepared permit did not authorize changed bytes.
- Unsupported ordinary modeled export/share/direct-path requests blocked. Deliberate privileged bypass exposed actual logical delivery and evaluator detected mismatch, demonstrating an observational control rather than untested assumptions of universal enforcement. Missing observation was UNKNOWN, never counted as verification of access withdrawal. A previously delivered or uncontrolled copy is not claimed recovered or restored to private status.

## Evidence and reproduction

[BUILD.log](BUILD.log) · [EVIDENCE.log](EVIDENCE.log) · [A1 regression](A1_REGRESSION.log) · [C11 full rows](RESULTS_C11.json) · [C++17 full rows](RESULTS_CPP17.json) · [Python full rows](RESULTS_PYTHON.json) · [input hashes](SHA256SUMS.inputs) · [result hashes](SHA256SUMS.results).
See README for reproduction and trust boundaries. No failed primary run was observed in the frozen fixture set.

## Decisions and remaining gaps

A2 uses a real authenticated encryption primitive but a fixture-limited trusted process, public test keys, fixed synthetic material semantics, deterministic logical time and a logical recipient/observer. The harness contains privileged fault commands that would be unsafe if exposed to an untrusted requester; no OS or hardware isolation was established, no separate external attestation or independent secure process was demonstrated, and no persistence, crash recovery or verifier freshness challenge exists here. Native buffer cleansing does not prove private data erased from all memory, and digest/byte-count evidence might itself reveal sensitive metadata in a real system, requiring authorized protected observation. Scope of leak scan is exact test synthetic canaries and keys, not all encodings or side channels. In-memory ciphertext storage/transport fixture is not production encrypted-storage/transport validation. No actual downstream network sharing, raw export, clinical safe pause/resume or physical/biological operation. Read-path verification does not implement correction, disclosure, recipient privacy restoration service, archival filtering or a premise that the human mind can be represented or restored like software. Full 73-subcase matrix not executed as such. No baseline comparison, superiority, new product-specific claim or ontology/release change.

**Next: B1 — durable, independently witnessed evidence:** append protected records; distinguish reservation from observed completion, detect stale state/rollback and unavailable witness, reconcile interrupted execution without fabricated receipts or duplicate effects; then authorized evidence disclosure/archive, software isolation and comparative tests. Later integration with actual hardware requires domain-specific collaboration and validation.
