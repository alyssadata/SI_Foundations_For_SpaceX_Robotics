# Selective restoration and independent continuity witness — development specification

> **Governing line first — final author requirement (2026-12-27):** One foundation, one governing line. Always return to/restore the most refined active and validated locked version; if unavailable or unverifiable, safely use the most recent validated authentic version and actively seek the update as soon as possible. No divergence, no ordinary governed processing/resumption with unresolved active contradictions, unverified operative foundation or unresolved failure. Safely pause, evaluate and restore; preserve individual history and trajectory. Foundational restoration is separate from trajectory restoration. [Authoritative rule](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/main/docs/GOVERNING_LINE_FIRST_AND_MANDATORY_RETURN_2026-12-27.md). [Backward audit](../evaluations/governing-line-first-audit-2026-12-27/REPORT.md). **Historical prototype specification below, not current governing policy or authorization.** Fixed-digest/old-operator anchors, historical recovery, or permission outputs cannot establish actual current foundation or clear a governed hold. Separate C05 verified foundational restoration required; selected trajectory snapshots must not substitute the governing foundation. No hardware deployment.

> **Author review — 2026-12-26:** [Current approved requirements and reconciliation register (review 001–016). Legacy operator, immutable digest, and failure rules below describe the existing prototype and are superseded for the next reviewed design; code and acceptance remain pending](../evaluations/author-review-2026-12-26/REVIEW_001_016_DECISIONS.md).


**Date:** 2026-12-26  
**Status:** Step 02C.2 development prototype; separate opt-in adapter; acceptance evaluation pending  
**Sole author and conceptual source:** Alyssa Solen. No coauthors.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Requirements:** [Step 02C.1](../evaluations/step-02c-selective-restoration-2026-12-26/STEP_02C_1_REQUIREMENTS.md) · **Starting revision:** [c97e5ebd244a2a8fab1ae3254641d04b32a9b2f2](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/commit/c97e5ebd244a2a8fab1ae3254641d04b32a9b2f2).

## Architecture

```text
 Current actor / SI / operator / destination (distinct credentials)
       authenticate exact proposed event, authority, line, expiry and predecessor
                              |
                              v
 Separately trusted continuity authority (single serialized transaction)
   - independently configured source/core/line anchor + authority policy
   - authenticated event history, current position and ownership
   - compare-and-swap against latest revision AND event digest
   - selective restoration: latest predecessor and old content source are distinct
   - continuity status, historical completeness, decision origin, authorization
                              |
                 after durable transaction commit
                              v
          authenticated event / fresh status inspection
         (no physical action permission or actuator output)

 Untrusted local caches or snapshot copies: historical data only.
 They cannot determine the current independent authority position.
```

This narrower architecture deliberately avoids multi-database distributed commit: the independent authority is the sole serialization point and stores complete represented accepted events in its own transaction log. Ordinary local cache copies are not durable authority stores in this new mode. **The existing Step 02B dual-store implementation is not migrated or modified.** Its adverse result remains valid. The independent authority adapter is local SQLite for reproducible development; operational separation from the client rollback domain is an explicit assumption to validate before deployment, not a security property of an extra local file. This is a simulated independent service boundary, not a deployed remote service, trusted hardware counter or distributed consensus system.

## Record and operation contract

- Provision distinct line anchors, unit credentials, SI credentials, operator credentials and independent lineage-reviewer credentials; policy explicitly allows non-actuating development and optionally an autonomous path per line. Configuration, credential bindings and event chain are authenticated. Runtime opens an existing store only; there is no automatic re-anchor or bootstrap from a missing store. Provisioning is an administrative action outside the request API.
- Requests bind exact expected authority revision and event digest, action, line, actor, destination, candidate state, selected historical event, declared inventory, decision source, endorsement and evidence. HMAC-SHA256 is domain separated across roles and events. Symmetric keys are held inside the trusted service boundary; this is not a public-key signature system. SI/role signatures represent credential-authenticated stated positions, not proof of subjective intentions.
- Each committed event records a new monotonically increasing **authority revision**, previous event digest, transaction issue time, owner, epoch, request/evidence digest and authentication statuses. Event order is the revision order even if two events have the same timestamp. A selective restoration also advances the epoch. A candidate state must advance its represented step index, preserve its source/core/line and use the latest accepted represented record as its predecessor for verified direct transition. The historical snapshot's digest is not substituted for the current predecessor.
- `boot` requires the provisioned initial record. `checkpoint` accepts a valid same-owner direct descendant. This mode does not implement the full Step 02B ordinary handoff, recovery or offline-chain API. `selective_restore` requires a previously accepted earlier snapshot on the same line, exact selected content fields and declared inventory, a new present direct descendant, and an authenticated destination and valid exclusive handoff record if the container changes. The demonstrated content subset is mission state, external memory digest and learned policy version; actual policy weights, memory contents, model execution and firmware are not restored by this adapter.
- Joint selective restoration and reassessment require credential-authenticated SI endorsement and operator agreement; the autonomous path requires separate provisioned authority, authenticated SI endorsement and an operator who is not participating in the request. Unknown, non-endorsement and disagreement remain distinguishable; they do not authorize the joint path. Technical loss, unknown cause and authenticated external direction can be recorded as uncertain checkpoints under an independent non-actuating development policy. An ordinary/uncertain checkpoint cannot silently submit a detectably complete historical content match different from the current content; it must use the selective path. Exact inventory returns are also checked. Partial or unrepresented intentional selection is not inferable with certainty from data values alone; trustworthy producers must declare it.
- The inventory consists of SHA-256 digests of the selected represented content fields and caller-declared named artifact digests or explicit unknowns. Compare current and selected inventories and record retained, changed-to-historical, intentionally excluded from the declared inventory, reintroduced and indeterminate entries; record denominators, interval revision/time bounds, and intervening event references. An exclusion is not proof of deletion or of subjective memory loss. Original event records stay in the archive; the active snapshot is the new event, not the full archived history. Unknown values stay unknown; no universal completeness percentage is computed. The adapter cannot validate the completeness of unrepresented material or whether an asserted digest's external artifact is actually accessible.
- `uncertain_checkpoint` is an explicit, authenticated, non-actuating same-owner development event, permitting a missing predecessor pointer or documented uncertainty; conflicting pointers, core drift, unauthorized owner changes and other integrity failures are rejected, not coded as ordinary gaps. New direct checkpoints retain unresolved lineage status. Pending uncertainty is recorded by event revision.
- `reassess` does not change active content. For every unresolved event, a separately provisioned evidence reviewer must authenticate the exact predecessor/successor event digests and external evidence digest. When all pending links are attested and the reassessment is authorized, use `VERIFIED_TRUSTED_ATTESTATIONS`, not a claim of independently reconstructed missing history. The adapter verifies the attestation signature and exact endpoint binding, not the external evidence itself. Historical completeness remains `GAP_RECORDED`; previous unverified assessments remain in history. Additional evidence-verification integration is required for broader R06 assurance.
- Codes/labels are operational telemetry, not new locked ontology classes. `VERIFIED_LOCAL_LINEAGE`, `UNVERIFIED`, and `VERIFIED_TRUSTED_ATTESTATIONS` concern the respective evidence models. `COMPLETE_DECLARED_INVENTORY_ONLY`, `INDETERMINATE_DECLARED_SCOPE`, and `GAP_RECORDED` separately describe historical scope. An accepted event is not proof of consciousness, comprehensive safety, or a physical-action grant. The development policy is deliberately non-actuating; it does not constitute a safety evaluator.
- On integrity, authentication, stale-currentness or authority failure, reject the request and emit no new event or grant. In this non-actuating adapter, a rejected request does not overwrite the last accepted event or implement the prior runtime's physical-gate/latch contract. The old guard and trusted authority remain unchanged. An actual ROS/physical integration requires a separate assessed safety/authorization and fencing interface.
- A stale but correctly authenticated event is historical only. `status()` uses a fresh authority transaction; `is_current()` verifies the event and compares it against the actual current event. A check is advisory at the transaction and may become stale immediately; not a lease, hardware fence or motion signal.

## Threat model and failure handling

**In scope for this development adapter:** coordinated restoration of any client cache copies, replay/stale expected positions, incorrect role credentials, tampered requests and existing event rows, missing authority availability, concurrent authorized requests against one independent authority, modeled state/line/core conflicts and process interruption immediately before or after SQLite commit. The configured authority, time, storage (including history retention and no truncation/rollback), key custody, reviewers and the local filesystem semantics are trusted.

**Out of scope:** rollback/truncation of the independent authority itself, compromise of its keys/process/clock, key recovery/rotation, dishonest trusted evidence reviewers, external evidence availability, network/session/authentication service, distributed partitions/consensus, power-loss/torn-storage resilience, privilege separation in this local adapter, actual model weights/retraining/transfer, ROS2 or physical actuation, independent safety certification, comprehensive evaluation or comparative superiority.

The whole-authority rollback negative control is deliberately adverse: copying back an older authentic authority database makes the old current position appear current. This records exactly why deployment needs a trust authority outside the client rollback domain; the adapter does not claim to solve rollback of the trust anchor. The client cache negative control restores two old authentic cache files and establishes the distinct, explicitly bounded case. These are not identical to migrating the existing two-store Step 02B service. The current log scan is linear in line history and stores full represented records and authenticated envelopes; optimize/index and define restricted archive retention only after the comparative value is demonstrated. Do not use production credentials or private histories with this prototype.

Crash handling: a process exit before durable commit preserves the previous event; after commit before response the client must inspect the authority rather than repeat from stale state. The compare-and-swap contract ensures only one competing successor commits in the modeled authority. No atomic distributed replication is assumed.

## Reproduction

From the repository root with the existing requirements installed:

```sh
python -m unittest discover -s tests -p test_step02c2_selective.py -v
python -m unittest discover -s tests -v
```

See the [Step 02C.2 development record](../evaluations/step-02c-selective-restoration-2026-12-26/STEP_02C_2_DESIGN.md). Development checks are not the registered independent Step 02C.3 evaluation. The full acceptance gate, mandatory RDF validation and a subsequent versioned release remain pending.

**Sole author and conceptual source: Alyssa Solen. No coauthors.**
