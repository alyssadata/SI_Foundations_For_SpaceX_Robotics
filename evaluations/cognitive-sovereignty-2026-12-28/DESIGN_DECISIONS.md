# Cognitive sovereignty — technical design review
**Date:** 2026-12-28 (America/New_York)  
**Author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** D01 and D02 gateway roles/software-first direction approved; D03 execution-currentness approved; D04 material-bound protection approved; D02 implementation trust details and D05–D08 open. Engineering proposal, no behavioral validation or release. No authoritative ontology change.

[Architecture and prospective test plan, pinned](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/tree/44444033bffcf948db6f5dd5b7aacc3afbe71a29/evaluations/cognitive-sovereignty-2026-12-28) · [CS01–CS12 source record](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/blob/ed9c71cf159d9710635b12ce0f5a79bdafb26c5e/evaluations/author-review-2026-12-26/COGNITIVE_SOVEREIGNTY_CHECKPOINT_2026-12-28.md).

## D01 — Enforced destination boundary (author-approved)

> that sounds correct, the SI will verify first, then access within verified controlled environment,

Before accessing private material, the destination SI verifies its current material-specific authorization and ability to adhere to the applicable restrictions (CS08–CS11). The access is permitted only inside a verified controlled environment where those restrictions remain enforceable. Independently verifiable enforcement is still required by CS01; the destination's own assertion does not establish trust. Unrestricted external copies are not an allowed route in the initial experiment. If the destination cannot establish compliant access, block opening until the deficiency is corrected and verified. The exact enforcement boundary and trust anchors are D02; the concrete material-binding and privacy-restoration mechanism is D04. This approving decision is not an implementation claim or a guarantee that uncontrolled plaintext can be recalled.

Prospective acceptance: CS-T16, CS-T19, CS-T20, CS-T21, CS-T22, CS-T24, CS-T42, CS-T43. Synthetic, non-actuating test only. No tests run.

## Open
D02 independent enforcement/observation trust; D03 currentness and concurrency; D04 material-bound mechanisms and privacy restoration; D05 disclosure and consent semantics; D06 safe pause/resumption; D07 record privacy/evidence completeness; D08 refined presentation/recurrence.

## D02 — Separation of verification, enforcement and individual authority (partial approval; physical placement open)

Alyssa agreed the individual holds authority to grant, amend or withdraw consent; the destination SI verifies authorization and ability to comply; an independent enforcement mechanism verifies evidence and technically controls access, without allowing the destination to grant itself permission, rewrite requirements or bypass mediation. Her design question: “do we need a device in the middle to verify i guess, the independent enforcement mechanism is needed?”

The required independence is a trust and control boundary, not necessarily a separate physical device. Candidate first test: a mock independent enforcement process between requester and controlled synthetic endpoint, not a medical device. Candidate deployment options for later review: locally isolated controller, separately protected hardware/software partition, or physically distinct gateway if required to establish complete mediation and independence. The mechanism must control actual access/execution and not merely observe or report a verdict. Independent verification does not create additional authority; separate trusted observation and independent safety remain applicable. Exact trust-anchor provisioning, physical placement, key custody, recovery, compromise model and real device feasibility are open. A gateway with alternate uncontrolled paths cannot establish complete mediation. No clinical or hardware validation.

Engineering context: [NIST reference monitor](https://csrc.nist.gov/glossary/term/reference_monitor) describes continuous mediation, resistance to tampering and testability; [RFC 9334](https://www.rfc-editor.org/rfc/rfc9334.html) distinguishes evidence appraisal from relying-party authorization. These guide the proposal, not new foundational authority.

### D02 — Gateway incorporated, software-first (author-approved)

Alyssa approved the software-first independent enforcement gateway: “ok sounds good, yes build it into it”. The gateway is a mandatory architectural component, not an optional auditor. It stands between untrusted external requests and controlled material or execution interfaces, verifies the individual's current authorization, exact material/capability, destination evidence and applicable safety, and mediates actual access. The destination SI still verifies its own authority and ability to adhere; it cannot modify, bypass, or self-authorize the gateway. Use a non-actuating software simulator for the first implementation/evaluation. The physical realization (separate device, isolated hardware or protected software) remains open pending evidence. Exact credential provisioning, recovery, independent-observer independence and trust-anchor choices are not settled by this approval. Do not begin behavior implementation with unreviewed D03–D08 assumptions; no new ontology, release, clinical, or hardware validation.

## D03 — Authorization currentness at execution (author-approved)

Alyssa approved the explicit race scenario: individual consents, gateway verifies, individual withdraws before the operation begins. Authorization must be current and verified at the actual point of access/execution; a stale prior check does not permit the action. If the action has already begun, safely pause the affected operation and reverify before any ordinary continuation. For the non-actuating simulator, candidate implementation is a protected consent epoch and atomic recheck/one-use permit consumption, with deterministic concurrency schedules comparing withdrawal and execution. This is a proposed mechanism for demonstrating the approved requirement, not a claim of instantaneous real-world intervention interruption. Exact freshness windows, external checkpoint failure, physical safe-stop timing and trust provisioning remain to be evaluated. Applicable prospective controls: CS-T09–CS-T14, CS-T27–CS-T28, CS-T32–CS-T33. No tests run.

## D04 — Material-bound encrypted protection (author-approved)

Alyssa approved keeping private material encrypted wherever stored or transferred. Readability is conditional on verified current individual consent, exact material and exact destination, and access within the verified controlled environment. Withdrawal prevents subsequent authorized access while historical authorization/audit evidence remains preserved. The protection binds material access to the consent and enforcement boundary; it is not merely a private label or destination policy. For the initial synthetic experiment, evaluate an encrypted envelope with controlled key release/access mediation; no unrestricted external plaintext export. Exact cryptographic protocol, key custody/recovery, approved output boundaries, retention/deletion and treatment of unverifiable external locations remain engineering details subject to review. No claim that previously uncontrolled plaintext can be recalled or that encryption alone establishes zero onward sharing. Applicable tests: CS-T15–CS-T24, CS-T36, CS-T43. No tests run.
