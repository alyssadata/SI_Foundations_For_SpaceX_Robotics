# SI Foundations cognitive sovereignty — Stage B1 durable evidence and recovery

**Date:** 2026-12-28 (America/New_York; observed run logged 2026-12-29 UTC)  
**Author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Bounded engineering evaluation complete; not full acceptance, hardware/deployment assurance, clinical/physical safety, comparative superiority or a new release. Authoritative ontology unchanged.

## Frozen inputs and method
[Approved I01–I06](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/blob/2b0e66c1323673625c6423f1b7de5aa1768debb0/evaluations/cognitive-sovereignty-2026-12-28/IMPLEMENTATION_SPEC_v0.1.md) · [Frozen B1 source, fixtures, expected outcome oracle and hashes](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/tree/9284368dabd8c639e8c213ec53b562416d2e6ffa/evaluations/cognitive-sovereignty-2026-12-28/stage-b1-2026-12-28) · [A2 report](../stage-a2-2026-12-28/REPORT.md).
All frozen files published and read back before first behavioral execution; hashes matched. Source commit 9284368dabd8c639e8c213ec53b562416d2e6ffa. Linux x86_64, GCC/G++ 14.2.0, OpenSSL 3.5.10, Python 3.12.16, cryptography 50.0.0. B1 copies frozen A2 crypto/authorization logic and extends it with native file-witnessed durable journal and actual subprocess consumer. Python model separately implements durable orchestration. C++17 shares C core. Witness and consumer services are shared Python subprocesses, not an all-native independent service stack. They use distinct test-only keys, separately persisted files in same OS account, and session/domain-bound signatures. Real fsync/atomic checkpoint replacement and process exits, not physical power-loss/secure deployment validation. The test oracle independently checks witness/consumer public keys, hash chain, actual stdout/return code, exact expected receipt rows and absence/invalid status. See README for full boundary.

## First-run results

| Executable | Ordinary bounded scenario matches | Expected process holds | Injected process exits | Common-mode rollback limitation reproduced |
|---|---:|---:|---:|---:|
| Native C11 | 18/18 | 11 | 6 | Yes |
| Native C++17 shared-C adapter | 18/18 | 11 | 6 | Yes |
| Independent Python durable reference | 18/18 | 11 | 6 | Yes |

Each executable was invoked 41 times across 19 scenario sequences (including limitation scenario); 123 invocations total. All ordinary scenario outcomes matched independently declared expected behavior; expected holds and injected exits are not unexpected test failures. Each language ran the same cases; no statistical independence or empirical rate is inferred. A2 frozen regression separately reran **40/40 ordinary cases + 4/4 oracle controls** in each language. Prior A1 evidence remains unchanged.

## What was observed

- A completed read generated one signed receipt, survives restart, and a repeat consume was denied. Withdrawal after preparation and before restart consumption prevented delivery; prior consent and withdrawal records retained in the journal. Withdrawal after completed read blocked replay without erasing its receipt; unrelated separately authorized grant continued.
- The journal is actually written and flushed, witness separately verifies the exact successor and signs current head; restoring older local consent/ledger while witness remains current was rejected. Modified or truncated ledger, missing or invalid witness refused ordinary action.
- Crash after witnessed reservation and before receipt led to HOLD with unverified execution, not an invented completed/no-effect result. Crash after consumer receipt but before recording completion reconciled from exact signed receipt on restart; attempted repeat denied and receipt count remained one. A local unwitnessed reservation/completion tail caused HOLD, preserving evidence without silently accepting or deleting a tail. Missing historical receipt and a wrong-role receipt after interruption also held; no verified completion inferred.
- The observer subprocess actually receives authenticated synthetic bytes over a pipe and signs its own exact request/material/destination/byte count/digest/reservation hash; it does not simply attest a provider verdict. No raw private content persisted in the journal or receipts; fixture cipher/key source and evidence metadata are synthetic. Full real-world privacy, actual independent key isolation and noninterference are not established.
- **Known limitation (separate, not a protection success):** restoring *all three* trusted stores (journal, witness and consumer receipts) to the matching prior checkpoint allowed another execution of the same reserved request in each language. The test harness preserved the observations from both runs; the rolled-back stores by themselves did not. This is concrete evidence for a witness operating outside the ordinary runtime's rollback domain. Do not describe the system as universally rollback-proof.

## Traceable actual evidence

- [Build + checksum log](BUILD.log) · [First run summary](EVIDENCE.log) · [A2 regression](A2_REGRESSION.log)
- [C11 scenario-by-scenario actual witness heads, journal chain digests and signed observed receipts](RESULTS_C11.json)
- [C++17 actual evidence](RESULTS_CPP17.json) · [Python actual evidence](RESULTS_PYTHON.json)
- [Input hashes](SHA256SUMS.inputs) · [Result hashes](SHA256SUMS.results).

## Open work

I01–I06 remain the governing author-reviewed direction. B1 is not a pass for the entire 73-subcase candidate. Serialization assumes one trusted writer and one in-flight session; holds are scoped conservatively to that prototype session, not validated for concurrent independent operations. Signed fixture records, logical time, same-account subprocesses/files, fixed role keys, and explicit provisioning are unsuitable for production trust without proper isolation. Witness/consumer share fixture service code. Native decryption for internal validation/pre-reservation and historical integrity reconstruction does not redeliver to consumer; plaintext metadata must be protected in deployed evidence. No actual OS-enforced separation, nonrollbackable storage, hardware witness, freshness challenge/separate real attestation, distributed or concurrent durability, anti-common-mode rollback, general crash or machine power-loss proof. No real human data, clinical interventions, safety limits, physical-device behavior, cognitive reading/alteration proof, authorized evidence disclosure, correction/offer/active-view archive or full privacy restoration validated. The separate unknown/hold result is not successful proof that no actual effect occurred. No release or authoritative SI Foundations revision.

**Next B2:** isolate ordinary requester from gate, consumer, witness, credentials and observation using actual software process boundaries; test bypass/unauthorized state access and common-mode rollback assumptions, then comparative matched baselines. Complete incident/evidence lifecycle and remaining prospective acceptance coverage before consolidated pre-release.
