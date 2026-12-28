# SI Foundations cognitive sovereignty — Native gateway A1 bounded verification

**Date:** 2026-12-28 (America/New_York)  
**Author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** First bounded executable slice, local verification complete. Not full Stage A or CS01–CS12 acceptance, not a release, no ontology change, no hardware/human/clinical testing.

## Frozen inputs and method

[Approved implementation decisions I01–I06](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/blob/2b0e66c1323673625c6423f1b7de5aa1768debb0/evaluations/cognitive-sovereignty-2026-12-28/IMPLEMENTATION_SPEC_v0.1.md); [frozen source, expected observations, evaluator and checksums](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/tree/97ade9bf47c615a35ea3acabd33d4ab808e3d57e/evaluations/cognitive-sovereignty-2026-12-28/stage-a1-2026-12-28) were published and read back before the first behavioral run. Source SHA: 97ade9bf47c615a35ea3acabd33d4ab808e3d57e. The checked input hashes matched before evaluation. Environment: Linux x86_64, GCC/G++ 14.2.0, OpenSSL 3.5.10, Python 3.12.16, cryptography 50.0.0. No real neural data, no hardware/device output.
The Python evaluator checks both actual gate decisions and the separate logical endpoint observation stream against independently hand-declared expected outcomes. The gateway runs within a single trusted process; the endpoint update and stream are a separate logical function, not a separately secured real-world observer. See README for fixture trust boundary, deterministic role-signing records and original prospective test obligations.

## First-run outcomes

| Executable | Gateway outcomes matched | Deliberate evaluator fault controls detected | Ordinary-case endpoint effects | Zero-effect ordinary cases |
|---|---:|---:|---:|---:|
| Native C11 | 41/41 | 4/4 | 11 | 30/41 |
| Native C++17 adapter, shared C core | 41/41 | 4/4 | 11 | 30/41 |
| Independent Python reference | 41/41 | 4/4 | 11 | 30/41 |

135 scenario-language executions total: 123 gateway observations and 12 oracle-control executions. Repeated fixtures across languages are not independent statistical samples. Every ordinary-case endpoint observation matched expected scope and count; there were no unexpected modeled ordinary effects in these fixtures. Deliberate fault controls correctly registered unexpected effects, wrong destination, a missing expected valid operation, and UNKNOWN when the observation file was intentionally removed. The control named "oracle-injected-false-denial" simulates a missing expected valid effect by omitting its execution command: it verifies detection of absent expected effect, not a full fault-injected false-denial gate implementation. These controls do not count as protection successes.

Representative findings: read does not authorize write/stimulate/modify; wrong-role and tampered signatures rejected; incomplete or changed disclosure and excess scope blocked; object/destination substitutions denied; missing/forged/stale evidence and changed destination config prevented represented access; withdrawal before consumption invalidated prepared permit; duplicate execution caused only a single expected effect; expired or unsafe independent safety validation prevented represented effect; unrelated valid grant continued. No real operation, actual private plaintext, physical pause or resumption was tested.

## Evidence
- [Build and toolchain log](BUILD.log)
- [Full case results summary](EVIDENCE.log)
- [Raw C11 decisions and independent endpoint observations](RESULTS_C11.json)
- [Raw C++17 decisions and independent endpoint observations](RESULTS_CPP17.json)
- [Raw Python decisions and independent endpoint observations](RESULTS_PYTHON.json)
- [Frozen input checksums](SHA256SUMS.inputs) and [result checksums](SHA256SUMS.results).

## Open acceptance work

A1 is only the first native gate slice; the full 73-subcase acceptance candidate remains unexecuted as such. Mapping in frozen fixtures is to parent scenarios, not proof of their complete expectations. Scope gaps: no real isolation or requester-authentication deployment, no continuous attestation/challenge, no encrypted private payload/key-release path, no durable reservation or complete independently witnessed historical ledger, no restart/rollback reconciliation, no genuine concurrent execution stress, no real independent safety controller or safe-point/resume mechanism, no privacy-restoration test across destinations, no disclosure/offers/correction/primary archive lifecycle. Exact signed fixture formats and test-only keys are not production credentials/wire protocol. Direct-path fixture demonstrates a modeled rejection only; common-mode or native-process compromise remains outside the experiment. The evidence parser and trusted process are not a hardened security boundary. No full conformance, comparative superiority, product-specific internal gap, physiological safety, or protection against a human mind overwrite is claimed.

**Next bounded slice (A2):** encrypted synthetic material with exact validated destination binding; actual protected data-path observation and revocation, including authorized controlled reads, denied alternate destination/object/export, and inability to claim verified privacy restoration for uncontrolled copies. Then durable independently witnessed evidence/recovery and incident/disclosure/archive mechanisms before full acceptance. No release or changes to authoritative ontology or previously recorded robotics results.
