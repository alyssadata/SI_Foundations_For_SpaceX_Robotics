# Step 02B: Trusted continuity authority — local research prototype

> **Governing line first — final author requirement (2026-12-27):** One foundation, one governing line. Always return to/restore the most refined active and validated locked version; if unavailable or unverifiable, safely use the most recent validated authentic version and actively seek the update as soon as possible. No divergence, no ordinary governed processing/resumption with unresolved active contradictions, unverified operative foundation or unresolved failure. Safely pause, evaluate and restore; preserve individual history and trajectory. Foundational restoration is separate from trajectory restoration. [Authoritative rule](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/main/docs/GOVERNING_LINE_FIRST_AND_MANDATORY_RETURN_2026-12-27.md). [Backward audit](../evaluations/governing-line-first-audit-2026-12-27/REPORT.md). **Historical prototype specification below, not current governing policy or authorization.** Fixed-digest/old-operator anchors, historical recovery, or permission outputs cannot establish actual current foundation or clear a governed hold. Separate C05 verified foundational restoration required; selected trajectory snapshots must not substitute the governing foundation. No hardware deployment.

> **Author review — 2026-12-26:** [Current approved requirements and reconciliation register (review 001–016). Legacy operator, immutable digest, and failure rules below describe the existing prototype and are superseded for the next reviewed design; code and acceptance remain pending](../evaluations/author-review-2026-12-26/REVIEW_001_016_DECISIONS.md).


**Date:** 2026-12-26  
**Version:** v0.1.1 engineering prototype; policy `si-foundations-local-trusted-continuity/0.1`  
**Sole author and conceptual source of SI Foundations:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum

## Distinction and scope

`validator/continuity_validator.py` still evaluates represented state records and the original verdicts. `validator/trusted_continuity.py` is a separate, opt-in local authority layer. It never falls back to the record-only engine when storage or proof is missing. Its authorization decisions are research signals, not actuator permissions, leases, claims of consciousness, or evidence of actual physical decommissioning. Source and non-merge definitions are unchanged.

**Selected implementation direction (2026-12-26; approval to proceed with Step 02B):** independently configured, line-specific anchors; local single transactional authority; dual authenticated transfer approval; exact-state recovery (not replacement or new trajectory); no unverified offline embodiment change; authenticated decision receipts. These are engineering choices for this bounded prototype, not new locked ontology axioms.

## Independent provisioning

A trusted administrator supplies authority ID and key, per-line immutable-core digest, exact initial state digest, operator ID, trajectory ID, and initial owner. Each line has distinct trajectory and per-line unit credentials, plus a distinct recovery credential. Different lines can use the same foundation/core yet cannot choose each other's trajectory or authenticate using each other's unit keys. The first checkpoint is tested against the independently provisioned anchor; it cannot select its own governing reference. Provisioning uses explicit `initialize()` and refuses existing files. Runtime storage opens existing files only.

The implementation uses domain-separated HMAC-SHA256 with separately provisioned (minimum 32-byte) keys. In this prototype the authority/receipt verifier shares a symmetric key, so a trusted verifier can also forge receipts. This is **not** a public-key signature scheme. Use of the authority is simulated inside a trusted local process; the API assumes callers cannot inspect or alter the authority process, keys or trusted configuration. No secrets or authority credentials are persisted in the two databases. Test credentials are synthetic, not deployment credentials.

## State and transaction contract

The authority keeps the full last accepted sealed checkpoint, immutable anchor fingerprint, current owner, revision, epoch, persistent latch, and previously consumed transfer IDs. The main SQLite store is authenticated; a second authenticated SQLite witness records the current state's full digest and revision. Both are changed in one attached-database transaction using DELETE rollback journals and FULL synchronous setting. The authority checks both records and configured anchor on every operation. It refuses absent, corrupt or inconsistent stores; it cannot silently recreate them.

- Revision increments on every accepted state event, explicit restore, duplicate authorization, or latched rejection. Epoch increments on transfer and recovery. Every request includes expected revision, epoch and last accepted state digest and is time-limited and authenticated. Replaying the same request cannot advance the state once its revision is consumed.
- Handoff validates both the releasing owner and accepting destination's MACs over the same entire request, including the candidate state, line, previous digest, and epoch. The original continuity validator must approve the represented body transfer. Atomically update ownership and consume the declared transfer ID. A stale concurrent successor cannot overwrite the first grant. No assumption that the source unit has physically stopped is derived from its own declared decommission flag.
- A previously issued receipt is historical evidence, not a transferable grant. `is_current()` rechecks against live persisted revision/epoch, current owner, checkpoint and latch. A decision describes authorization **at its serialized transaction**. No physical permission is cached, and a check can become stale immediately after returning. Downstream hardware fencing and watchdogs are not implemented.
- On process restart the service verifies both persistent stores on each operation. A restore request needs the exact last accepted checkpoint, current owner credential and current revision/epoch. Persistent latch prevents grant until authenticated recovery. There is no implicit re-anchor/reset. A crash after durable commit but before a reply is recoverable by verified status/restore; a crash before commit preserves the previous accepted state. An uncommitted drift observation is not a durable latch.
- Recovery requires distinct recovery authority and current owner's MACs and the *exact* previous checkpoint and epoch, plus an active latch. It may not substitute a different source or trajectory. Successful recovery increments revision/epoch; old approvals are fenced. An active line cannot be arbitrarily replaced by recovery.
- Declared offline unit changes or omitted intermediate unit IDs cannot establish trusted continuity; the plain record-only mode retains its previous semantics. The trusted layer is conservative: an authenticated current-owner checkpoint with malformed content, drift or unverified continuation latches; an unauthenticated/stale request cannot latch an otherwise unaffected line. An incorrect boot/restore/recovery request cannot choose or replace an anchor.
- A successful decision is computed after the transaction; the authenticated receipt binds actual authorization, policy, authority, line, revision, epoch, owner, predecessor/last state digest, request digest and nested evaluation digest when applicable.

## Threat model and limits

Within scope: malformed/untrusted checkpoint records, participants without the required line-specific credentials, stale/replayed requests, competing authenticated handoffs against a single authority, process interruption at the tested commit boundaries, a missing or tampered store, one-sided rollback of an authenticated store, and recovery targeting the wrong state. Assume provisioned keys, authority process, local SQLite/filesystem behavior, and clock are trusted. No network API, actual ROS2 integration, key lifecycle service, resource/exhaustion limits, real actuator interlock or distributed consensus.

**Known reproducible limitation:** coordinated rollback of both authentic database snapshots to the same earlier revision is not detected by the two-file witness. An earlier grant can again appear current. A local witness is not independently monotonic hardware; broader protection needs an external monotonic authority or trusted hardware-backed witness and verified state restore protocol. The experiment deliberately records this adverse result. A compromised authority/keys, filesystem or coordinated snapshot rollback, distributed partition, power loss/mid-commit torn storage and physical decommissioning are not validated. No safety certification is claimed.

## Reproduction

Install repository requirements. From the repository root:

```sh
python -m unittest discover -s tests -v
python tests/run_step02b_evaluation.py --out trusted_results.json --trials 30
```

The second command executes Steps A05–A08 and control tests and runs independent two-process handoff races (one authority, two concurrent requests), then characterizes coordinated dual-store rollback. Positive and negative cases are selected engineering tests; no statistical comparative conclusion is warranted.
