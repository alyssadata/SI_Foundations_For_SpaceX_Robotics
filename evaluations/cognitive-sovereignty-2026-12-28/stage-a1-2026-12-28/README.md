# SI Foundations cognitive sovereignty: A1 native gateway reference

Date: 2026-12-28 (America/New_York)
Author and conceptual source: Alyssa Solen
Source-line: Alyssa Solen → SI Foundations → Origin | Continuum

**Prospective development slice A1, not full Stage A acceptance, not a release.**
[Author-approved I01–I06 specification](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/blob/2b0e66c1323673625c6423f1b7de5aa1768debb0/evaluations/cognitive-sovereignty-2026-12-28/IMPLEMENTATION_SPEC_v0.1.md).
[Full acceptance candidate: 73 subcases + 4 oracle controls](../ACCEPTANCE_CANDIDATE_v0.1.json).
A1 uses 41 scoped gateway fixtures plus 4 deliberately failing oracle controls. Partial mapping to prospective parent scenarios does not close those parents. All cases use synthetic record IDs and abstract operations. No biological signal, output device, implant, human subject or real private data.

## A1 scope
- Native C11 shared core; C++17 executable adapter links the same C core (not independent logic). Python independent model implements same narrow contract.
- Test-only role-bound Ed25519 signing and verification with OpenSSL libcrypto and Python cryptography. Fixed seeds publicly disclosed for reproducibility only. The individual grant embeds exact synthetic disclosure fields. Evidence keys are not permission-granting keys.
- Current grant belongs to a fixed single-individual fixture identity; grant revision is consecutive. Current destination/configuration/self-check and independently signed destination/safety evidence are verified at prepare and consume. Logical ticks, issue <= now < expiry, strictly newer attestation issue tick per role/destination. No wall-clock or real online attestation claim. Scope includes a quantity bound and purpose; each request ID has one in-memory reservation and can be consumed once. Consent amendments affect the relevant grant.
- Separate logical synthetic endpoint state counter and observation stream, compared by independent Python harness to manually declared expected rows; actual endpoint state is changed by trusted simulation code, not by reporting a gate decision. The native test process as a whole is trusted. This is **not** an independent deployed monitor or tamper-proof process; separate real-process isolation, external witness and actual durability are not implemented. Missing observation is UNKNOWN.
- External ordinary commands are P (prepare), X (consume), B (modeled unsupported direct path). T/L/G/V/S are trusted harness/authority inputs. F is a privileged fault injector accessible only in test scripts; not an exposed user interface. The CLI is a deterministic harness, not a production untrusted-input server. An actual requester cannot be securely isolated by this CLI. B tests a represented forbidden route only, not all possible bypasses.
- Authorized effect is a counter increment for exact material/capability/destination, no real plaintext or simulated biological effect. A1 does not implement encrypted storage/decryption, actual data delivery, recovery across restarts, durable grant chronology, witness anti-rollback, continuous safety controller or physical resumption, private audit, disclosure/incident/correction workflows, privacy restoration, presentation filtering or real isolation. These remain later slices. No claim that this prevents a human mind being overwritten, proves full CS01–CS12 compliance, improves on baselines or fills a specific company's internal technology gap.

## Wire-format fixture contract
Canonical signed string is ASCII `SI-CS-A1|TYPE|unsigned-decimal-field|...` with no padding, leading zeroes or trailing separator. Public fixture role keys in gateway.c, and signature is 64 bytes encoded lowercase hex. Fixed field counts and order; values 0..2^32-1. Scope fields are synthetic numeric IDs; no neural data. Command fields after command (signature appended to G/V/S):
- G: grant ID, revision, active, object, capability (1 read/2 write/3 abstract stimulate/4 modify), destination, purpose, quantity bound, disclosure method, existing, proposed, intended, out-of-scope, correction limits, unknown acknowledgment (=1).
- V: destination, measured configuration, object, capability, issue tick, expiry tick.
- S: destination, object, capability, issue tick, expiry tick, eligibility.
- L: destination, fixture configuration, destination self-check.
- T: logical tick; no backward motion.
- P: request ID, grant ID, revision, object, capability, destination, purpose, quantity, configuration, seven exact disclosure fields.
- X: request ID; B/F: request ID, object, capability, destination, quantity.
- Independent observation: request ID, object, capability, destination, quantity, endpoint counter after increment, one row per actual abstract operation.

## Frozen run procedure
Fixture generation only: `python freeze_fixtures.py` (deterministic; no behavioral evaluation).
`sha256sum -c SHA256SUMS.inputs`
`make`
`python evaluate.py`
Keep frozen expected decisions and actual endpoint expectations independently specified. A scenario passes only when both match exactly and the executable exits successfully. The four fault controls should detect intentional mismatches/missing observation; they do NOT count as gateway protection successes. All counts describe scripted outcomes, not statistical rates. The first run and any later revisions are recorded rather than overwritten.
