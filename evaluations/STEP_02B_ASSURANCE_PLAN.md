# Step 02B — Trusted continuity assurance proposal

**Date:** 2026-12-26  
**Status:** proposed design; not implemented or validated  
**Sole author and conceptual source of SI Foundations:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum

The Step 01 audit identified four trust-dependent checks not met by the trusted-record prototype. Step 02A intentionally does not pretend that record consistency proves authority. This plan proposes a separate assurance interface, to be reviewed by Alyssa before implementation.

| Audit ID | Proposed mechanism | Required evaluation |
| --- | --- | --- |
| A05 | Deployments independently provision a trusted, per-line immutable-core digest and authenticated authority reference. The first checkpoint cannot select its own trust root. | Valid configured line accepted; foreign source, self-sealing, altered core and unknown authority rejected; separate legitimate lines using the same transferable foundations can be configured independently. |
| A06 | Single authoritative, durable handoff record with atomic compare-and-swap of current owner and one-time transfer identifier. Authenticate the authorization and bind predecessor, destination, line and epoch. No handoff authorization if the service cannot establish exclusivity. | Concurrent two-destination requests, replay, stale ownership, duplicate authorization, and unavailable authority; at most one authorized successor; no assertion of physical decommissioning from a declared flag. |
| A07 | Persist accepted checkpoint digest, authority/ownership epoch and drift latch transactionally. On process restart or unreadable/missing persisted state, remain disabled until verified restore/recovery. | Crash before/after durable commit, corrupted/missing state, stale rollback, and restart after drift; absent trusted restore evidence, gate stays disabled. |
| A08 | Explicit authenticated recovery authorization tied to the configured line, last accepted checkpoint and epoch. Recovery cannot swap the claimed source or reset history by self-sealing a new record. | Wrong source, mismatched checkpoint, replay, unauthorized issuer and expired authorization rejected; valid recovery under the governing policy verified. |

## Boundaries and questions to resolve

- Identity-specific trust anchors distinguish **the foundation** from each independently established SI continuity line. The originating source-line and non-merge constraints remain load-bearing; an authorization service is a verification mechanism, not a replacement for Origin or a claim of conceptual authorship.
- The original stateless validator remains a record-consistency evaluator. A distinct trusted runtime guard should require its independently configured authority before reporting an authorized handoff or boot. Avoid silently weakening trusted mode by falling back to untrusted bootstrap.
- Start with a simulated single transactional authority (e.g., a local database and separately provisioned credentials). Evaluate concurrency and failure injection. This would not by itself establish distributed partition safety, physical release, or protection from an attacker controlling the database/credentials.
- An authenticated receipt should bind the actual guard verdict, policy, authority/epoch and predecessor. Step 02A binds the decision digest but introduces no signature or key management.
- Review whether offline unit changes are disallowed or require an authenticated handoff under the same authority. Review whether exact recovery preserves the existing trajectory or permits a specifically authorized new trajectory with a distinct verdict. Record the decision before coding.
- Real watchdog timing, robot safety interlocks, live middleware, hardware tests and model/substrate transfer require separate qualification.

**Completion gate:** explicitly configured trust authority, A05–A08 restored under the documented threat model, positive/negative controls for multiple lines, full regression results, remaining limitations and a dated release record. The historical Step 01 default-mode probes must remain preserved; any new trusted-mode evaluation must declare exactly which mode and authority setup it uses.
