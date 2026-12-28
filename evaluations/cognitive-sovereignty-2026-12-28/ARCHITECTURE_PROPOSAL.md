# SI Foundations — Cognitive sovereignty technical architecture, draft 0.1
**Date:** 2026-12-28 (America/New_York)  
**Author and conceptual source of SI Foundations:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Engineering candidate for author review; no implementation or behavioral test result, no release, and no clinical or human-subject validation.

> **Design review update:** D01–D08 initial technical directions are author-approved. [Pinned design decisions](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/blob/7890a75dd6e5167417cb4a4ecf3d85b0acf1c723/evaluations/cognitive-sovereignty-2026-12-28/DESIGN_DECISIONS.md). Exact implementation/trust assumptions and prospective acceptance-case freeze remain next; no implementation or test result yet. The initial proposal and author record remain pinned.

## 1. Source and scope

[Author-reviewed CS01–CS12 checkpoint, pinned](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/blob/ed9c71cf159d9710635b12ce0f5a79bdafb26c5e/evaluations/author-review-2026-12-26/COGNITIVE_SOVEREIGNTY_CHECKPOINT_2026-12-28.md), Git blob dba950da045a6fbd3bfd5c82ffda441c33d12323. Later refinements supersede earlier open wording in that record; in particular correction/amendment replaces literal reversal, and primary presentation is limited to relevant, refined and active material. This is a separate application and **does not change the authoritative SI Foundations ontology, the source-line, protected positions, or the robotics C01–C05 specifications**. The existing robotics integrated release gate remains open.

**Objective:** demonstrably prevent unauthorized technological access and intervention at a defined, measurable interface; make permission, actual execution, privacy restoration, correction and historical provenance independently verifiable. Human variation, development and voluntary changes remain sovereign. This system governs technology, not the person's thoughts, beliefs, mental state or behavior. No inference of a comprehensive human cognitive state or claim that a human mind is digitally writable or restorable.

First experimental boundary: a closed, non-actuating software simulator using synthetic private material and abstract read/write/intervention events. No medical device, electrode/stimulation settings, human neural data, patient or biological experiment. Hardware architecture and clinical safety would require separate assessment and approval. An abstract safe-point event in the simulator is not a medical safety assessment.

## 2. Proposed architecture and trust boundaries (for review)

```mermaid
flowchart TD
  H[Individual: disclose, consent, amend, revoke] --> C[Consent authority and protected current checkpoint]
  R[Untrusted server, destination SI or app requests] --> G[Independent pre-access and pre-execution enforcement gate]
  C --> G
  D[Exact material and destination verification] --> G
  V[Independent verifier and freshness evidence] --> G
  S[Independent safety controller] --> G
  G -->|verified scoped one-use permit| E[Controlled data access or simulated intervention boundary]
  G -->|deny or suspend| B[Hold affected operation; maintain safety]
  E --> O[Independent boundary observation]
  G --> A[Protected append-only evidence and reconciliation]
  O --> A
  B --> A
  A --> L[Individual-controlled disclosure and refined view / archive]
  E -->|ongoing consent change| B
```

The individual's consent is the source of permission over their private material and interventions. The external requester, provider, destination SI and independent safety or verification services cannot grant the individual additional permissions. A verifier independently evaluates evidence; it does not consent on the individual's behalf. Independent safety can deny or require a safe transition, not create consent for a new ordinary action.

Candidate components:

| Component | Function | Trust constraint |
|---|---|---|
| Consent and disclosure interface | Present exact method, current vs proposed capability, intended outcomes, known adverse/out-of-scope outcomes and correction limits, unknown outcome warning; retain revisions | Consent evidence bound to the specific disclosure and action; cryptographic identity proof is not by itself proof of informed voluntary consent |
| Individual-controlled authority | Preserve chronological authorization decisions, current scope and revocation epoch; amendment adds new history | Only individual may authorize scope; authenticate currentness against independently protected checkpoint; no server or SI expansion |
| Enforcement gate | Complete mediation of access, data release, and simulated read/write/intervention; fail closed for affected ordinary action if invalid | Gate controls the actual boundary, not just a report; external system has no alternative path within the defined experiment |
| Material-bound access | Bind object ID/content commitment, precise recipient, purpose, capability, disclosure version and current authorization to a protected access session | Proposed encryption and controlled key release; no unrestricted transferable plaintext at an external machine; out-of-bound copying remains an adverse case, not a supported capability |
| Destination-integrity verifier | Verify exact identity, approved configuration, fresh evidence and capability to enforce restrictions, including zero onward sharing and revocation | Destination SI also checks its own ability to adhere; that is not enough without independently appraised evidence |
| Independent boundary observer and evidence ledger | Record actual simulated events and pair with consent and preflight; append attempts, receipts, conflicts, failures and reconciliation | No provider-only receipts; no inference that missing evidence means no operation; protected checkpoint and witness independent of requester |
| Independent safety controller | Represent safe-point, safety hold and resumption evidence for affected scope | Must remain available during ordinary gate hold; never bypass authorization for ordinary operation; actual safe-stop semantics are device-specific and unresolved |
| Individual-controlled incident and presentation service | Offer disclosure, defer if requested, communicate urgent risk, document corrections, produce relevant refined active view and retrievable archive | Never use audit as cognitive surveillance; unrequested routine blocked attempts filed; no mandatory permanent incident banner; provenance maintained |

**Implementation hypothesis for first trial:** reference-monitor style gate, separately provisioned individual-consent and verification identities, canonical signed records, protected monotonic authorization state, encrypted synthetic objects/controlled simulated recipient, independent observer. These are candidate engineering choices, not additions to the ontology. Use established cryptographic components, not custom cryptography. Exact key custody, trust anchors, recovery, attestation mechanism and safe-state design require review (D01–D08).

## 3. Execution and access contract

Represent each candidate action as a unique request ID and exact tuple: individual/subject, capability, object or simulated endpoint, scope and bounds, purpose, destination identity/configuration, authorization ID and epoch, disclosure commitment, requested time and completion conditions. For local-only access the destination is an explicitly identified individual-controlled endpoint, not an implicit exemption from verification. Distinguish access to private raw content from access to minimum audit metadata; any external private-content access requires its own consent.

A candidate release/action predicate is conjunction, not voting:

```text
ALLOW_PREPARE =
  valid_current_individual_consent
  AND disclosure_bound_to_consent
  AND exact_capability_scope_and_material
  AND exact_destination_authorized_and_currently_verified
  AND fresh_pre_access_evidence_and_protected_authorization_epoch
  AND applicable_independent_safety_eligible
  AND relevant_holds_clear
  AND pre_execution_evidence_durably_reserved

DELIVER_OR_EXECUTE = only through controlled boundary
                    after atomically rechecking current permission
                    and consuming a scoped one-use permit
```

An authorized read grants no write, stimulate, modification or onward-share permission. The requester cannot expand its own capability. Verify again on each access and affected ongoing operation; revoke/suspend on changed authorization or destination-integrity loss. Do not issue an offline or historical grant when current consent cannot be verified. Proposed authorization epoch and one-use request IDs support stale request, duplication and competing reauthorization tests. Exact linearization point, freshness bounds and interrupted-device timing require author and safety review. No universal instantaneous physical-stop guarantee is assumed.

**Evidence transaction:** record a durable pre-execution reservation, observe the actual controlled-boundary result independently, record the matching receipt (including no effect, effect, failure or unknown) and reconcile. Audit identifies the exact consent effective at the execution boundary, not merely request arrival. If interrupted or evidence is missing, record uncertainty and suspend affected ordinary continuation pending reconciliation and valid authorization/safety. Never silently invent an actual execution outcome or a complete history from a signed request. Atomicity between physical effect and record cannot be presumed; first test only abstract effects.

## 4. Data and state model (candidate)

| record | minimum purpose and relations |
|---|---|
| Disclosure | version, specified action/method/differential, intended and known unintended outcomes, correction limitations, uncertainty, evidence/time |
| Consent event | individual, disclosure reference, material/endpoint, read/write/other capability, exact destination, purpose and scope, effective epoch/time, grant/amend/withdraw, prior decision |
| Material envelope | opaque material ID, integrity commitment, private flag, destination and access/authorization bindings, key/access state; no raw content in public metadata |
| Destination evidence | exact endpoint/configuration, fresh challenge/measurement, verified capabilities, scope, verifier/reference set, expiry or loss of validity |
| Request / gate decision | requested action, matching current consent, checks, outcome/why, one-use reservation, previous checkpoint |
| Independent execution receipt | one-use request and observed boundary operation or unknown, actual scope, evidence reference/time, matching consent epoch |
| Privacy restoration | withdrawal event, each known destination, actual enforcement evidence, status: verified restricted / unverified / confirmed exposure; distinguish unknown copies from verified-restored |
| Incident / correction | blocked attempt vs actual deviation vs uncertainty; current status distinct from history, reason/unknown, evidence, corrections, outstanding limits and forward actions |
| Disclosure offer / receipt | individual, availability, urgency, offer/deferral or receipt, later availability; no forced substantive content on deferral; no recording unnecessary private content |
| Primary item / archive | relevant refined active item or evidenced recurring pattern, supporting record references; underlying history remains retrievable to authorized person |

A private flag cannot itself protect data. Preserve verified access and hold state separately from presentation status. The record may contain a minimal protected pointer/commitment instead of raw neural content; protect even metadata where it may reveal private information. Audit proof should be verifiable without exposing private content, unless exactly authorized. The candidate does not assert universal confidentiality of hash metadata or forbid the individual from exercising their own privacy rights.

## 5. Proposed state transitions

- Consent: no grant → consent offered → current verified grant → amended or withdrawn; historical versions remain auditable, never silently reactivated. Missing proof is unverified, not permission.
- Operation: request → preflight denied (attempt archived) or reserved → independently observed execution / uncertainty → committed receipt or reconciliation hold. An actual violation is not a mere blocked attempt; notify under CS04.
- Destination: unverified → reverified against current criteria → eligible only for material-bound permission → changed/unavailable/nonconforming → affected access blocked → correct deficiency and reverify.
- Privacy: protected → scoped verified access → withdrawal → verified restricted at each known destination OR unresolved/unverified; actual exposure is distinguished. Do not equate private label with verified privacy. An unrestricted external copy cannot be guaranteed recalled, so the first controlled trial prohibits raw export rather than asserting a universal outcome. Exact retention/deletion remains open.
- Incident: detected → disclosure offered and available; defer substantive content on request → correction (record what happened and why) → verified resolved OR incomplete/unverified with forward remediation plan. Immediate safety risk mandates safe pause, explicit urgency and independently verified safe resumption; current authorization still required.
- Presentation: historical/blocked/default filed; relevant + refined + active item eligible for primary. Evidence-backed recurring-pattern note may be current even if individual antecedent events are inactive. Do not automatically promote all unresolved historical events; offers and urgent notices are separate.

## 6. Threat model and claim limits

Test a malicious or buggy external requester/provider/destination that tries scope expansion, read-to-write substitution, replay, material/endpoint exchange, forged or stale consent, unauthorized onward access, revoked access, configuration change, missing or fabricated logs, crash/restart, and coordinated checkpoint rollback. Test privacy leakage through audit and status misrepresentation. Assume the test enforcement boundary and independent observation/verification anchors are outside the attacker's control unless the case explicitly tests loss of that trust. A full compromise of every trusted enforcement, key and witness component is not covered by a guarantee. If external witness is unreachable or untrusted, distinguish deny/hold from a finding of actual violation; do not fabricate assurance.

The measured object is a protected synthetic input, event, boundary output and evidence chain—not a human mind. An authorized recipient able to observe unrestricted plaintext may copy it outside the controlled channel; a verified runtime measurement alone does not establish behavioral proof or future correctness. No unrestricted plaintext release in first trial. Real device effects, involuntary influence, human decision capacity/coercion, device firmware and side channels, trust-anchor compromise, regulatory approval, physical safety, real-time guarantees and platform integration require further work. No medical decision or clinical operation is authorized.

## 7. Evaluation and relevance (proposal)

[Machine-readable planned tests](TEST_MATRIX.json) trace every approved CS section to positive, adverse and uncertainty controls. [Test method and review gates](TEST_PLAN.md) defines comparison and required evidence. No cases have run. The initial study will ask whether the proposed integrated enforcement and evidence architecture blocks the declared adverse cases, accurately records what happened and supports sovereign correction/withdrawal while minimizing cognitive-content disclosure and presentation noise. Measure scope bypass, replay/revocation escape, false denial, evidence coverage, time/latency bounds, and recoverability. Compare with a policy-and-logging baseline and a conventional scoped authorization baseline using common assumptions; do not claim novelty or superiority before evaluation. The value proposition is a unified individual-consent, material/destination, independent execution, correction and trajectory-evidence contract, not invention of encryption or attestation.

## 8. Open design decisions — review one at a time before implementation

- D01 **Enforced destination boundary:** must an external SI consume private material only inside a verified controlled access environment, never receive unrestricted plaintext that could be retained or redistributed outside the boundary? If verification cannot be enforced, block opening. This is the first review decision.
- D02 Independent enforcement/observation trust: where control lives, who provisions keys, trusted reference values, consent identity recovery, independence from requester/provider, split-witness and rollback assumptions.
- D03 Currentness and concurrency: atomic permission consumption, revocation signal/epoch, offline/freshness rules, continuous scope, race semantics, interruption latency.
- D04 Material-bound mechanism and privacy restoration: exact object/destination proof, protected outputs, retention/deletion, unverified external locations and remediation evidence.
- D05 Disclosure/consent semantics: evidence for informed decision, accessibility and voluntary consent, changes to disclosed scope, requested deferral and urgency.
- D06 Safe pause/resumption: abstract simulator rules; independently verified device-specific safety and permitted transition remain outside initial trial. Handling non-immediate deviation and continued access where unrelated scope valid.
- D07 Record privacy and evidence completeness: what metadata necessary; individual access, external auditors, witness/checkpoint independence, uncertainty reporting and recovery.
- D08 Refined view/recurrence: active/pertinent eligibility, trusted summary references, common recurring error criterion and retirement; user-controlled retrieval.

No design decision is silently approved. No production code, medical operations or new release until relevant scoped design decisions and acceptance criteria are reviewed.

## 9. Engineering context (prior art; not claims of invention or certification)

- NIST CSRC, [reference monitor](https://csrc.nist.gov/glossary/term/reference_monitor), points to SP 800-53 Rev. 5 and identifies continuous mediation, resistance to tampering and analyzability as established requirements. The proposed gate adopts that concept.
- IETF, [RFC 9334, Remote ATtestation procedureS Architecture (January 2023)](https://www.rfc-editor.org/rfc/rfc9334), separates evidence, verifier appraisal and relying-party decisions, including freshness. The design treats destination attestation as a bounded evidence mechanism, not proof of every future operation.
- FDA, [Cybersecurity in Medical Devices: Quality Management System Considerations and Content of Premarket Submissions (February 2026)](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/cybersecurity-medical-devices-quality-management-system-considerations-and-content-premarket), outlines device cybersecurity design and documentation recommendations; a future device project would need separate applicable safety and regulatory assessment. No regulatory-compliance claim.

Research sources checked 2026-12-28. Author attribution to Alyssa Solen; reference monitor, cryptography and attestation are existing engineering techniques.