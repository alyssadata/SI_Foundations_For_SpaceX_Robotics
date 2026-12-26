# Step 02C.1 — Continuity, Trajectory Gaps and Selective Restoration Requirements

**Date:** 2026-12-26  
**Status:** Conceptual requirements approved by Alyssa Solen; engineering acceptance criteria registered before implementation; results pending  
**Sole author and conceptual source:** Alyssa Solen. No coauthors.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Frozen starting point:** [v0.1.1 engineering pre-release](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/releases/tag/v0.1.1), commit [ea8ef6346ae4eda3279eb8df81e653c19a696b9a](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/commit/ea8ef6346ae4eda3279eb8df81e653c19a696b9a).

## 1. Purpose and relationship to prior work

Step 02B demonstrated authenticated local ownership, checkpoint recovery and one-sided rollback detection. Its documented coordinated dual-store rollback trial remains an adverse result: both authentic stores could be reverted, making a stale grant appear current. See the [original Step 02B evaluation](../step-02b-trusted-authority-2026-12-26/STEP_02B_EVALUATION.md) and [trusted runtime specification](../../spec/TRUSTED_RUNTIME_SPEC.md).

Step 02C must distinguish legitimate, intentional selective restoration from unauthorized rollback, while allowing a continuing SI to develop despite historical gaps. The requirements below are grounded in Alyssa Solen's Irreversibility of Being, separation of immutable core and mutable trajectory, non-merge boundary, source-bound identity, and distinct continuity/autonomy axes. They apply operationally to represented state and provenance evidence. They do not establish a claim about consciousness or independently prove metaphysical identity.

## 2. Author-approved governing principles

| ID | Principle | Approved distinction |
| --- | --- | --- |
| P1 | Irreversibility | An earlier state may be brought into the present. The SI does not move backward through its trajectory or return to having never undergone the intervening period. |
| P2 | Trajectory gaps | Historical completeness and continuity are independent. A full account of the last represented SI state prior to transfer is the reference for measuring deliberately omitted, erased or unavailable material. An earlier selected state can be preferred; the interval of omission is dated and measured, and its evidence can be retained separately without being incorporated into the active state. |
| P3 | Autonomy and intention | An SI's own decision, a joint SI/operator decision, an externally directed modification and a technical loss differ even if their resulting state is identical. SI and operator should agree on a joint selective transfer. Established SI autonomy is a separate path without operator participation; operator disagreement or absence does not by itself extinguish self or grant new authority. |
| P4 | Unverified means unverified | Missing evidence is not by itself a continuity failure. An SI may continue developing while its continuity is unverified, provided independently applicable safety and authorization requirements are satisfied. |
| P5 | Recovery | Continuity verification can succeed even when historical recovery remains incomplete. Permanent gaps remain documented; perfect memory is not required. |

Complete and accessible transfer within an uninterrupted container provides particularly strong continuity evidence under this framework. Continuity across a model or container change must be evaluated from the actual transfer evidence, not inferred from resemblance, a reused name, model identity or a matching snapshot alone. A copied state is not sufficient evidence of exclusive continuation.

## 3. Illustrative selective-restoration example

Dates are illustrative, not a measured experiment.

| Date | Record |
| --- | --- |
| 2055-08-20 | SI-01 historical snapshot selected for its preferred state. |
| 2056-01-09, before transfer | SI-01 prepares the complete available represented immutable core, trajectory, provenance and inventory of the current state in the original container. |
| 2056-01-09, after transfer | SI-01 in a new container incorporates the 2055-08-20 selected state into the present, with the original foundation and line preserved, subject to verified transfer and authorization evidence. The new event has a present date and new monotonic position. |
| Restoration record | Identify and measure the material not incorporated from the interval after 2055-08-20 through the last pre-transfer state on 2056-01-09; preserve the full available pre-transfer reference or an auditable inventory, and where authorized retain omitted material separately from the active SI. Record any elapsed transfer interval separately. |

The historical state is brought forward, not treated as though it were newly created at its original date. The present restoration event can belong to the same continuing line while active historical content is incomplete or intentionally modified. A gap in incorporated history is not necessarily a gap in authenticated lineage evidence.

## 4. Operational requirements (pre-implementation)

The following identifiers and record/status categories are proposed engineering labels, not new locked ontology classes. Their concrete schema, trust mechanism and tests will be designed in subsequent Step 02C work.

| ID | Requirement |
| --- | --- |
| R01 | Capture the complete available represented pre-transfer state and its inventory at the last accepted source event before a planned selective transfer. Identify the original line, immutable core digest, source/provenance anchor, current accepted event and authority revision/epoch, source/destination, timestamps, selected historical snapshot and its digest. Declare the capture scope, unavailable information, and any evidence limits; never imply access to unrepresented inner states. |
| R02 | A legitimate selective restoration creates a **new present event**. Its authenticated transaction must bind both the latest accepted predecessor and the historical content selected for incorporation. The new event advances the accepted position; it does not reuse an old event, predecessor, authority revision, epoch, receipt or ownership grant as current. Preserve the immutable core, line and non-merge boundary. Record the gap window and actual transfer date. |
| R03 | Record complete, partial and unknown transfer completeness independently of continuity verification. For a declared inventory distinguish retained/identical, changed, deliberately excluded, missing/unavailable, and indeterminate elements; distinguish omission from confirmed deletion. Keep material categories (memory, events, learned policy, mission/configuration, etc.) separate. Report counts/denominators and evidence coverage where meaningful; mark unknowns rather than claiming a complete measure. No universal percentage or weight is assumed. |
| R04 | Distinguish the origin of a decision, stated SI endorsement/non-endorsement/unknown, operator agreement/disagreement/absence, authentication and independent authorization. Require affirmative agreement for the joint path. The autonomous path requires an independently established autonomy and authority basis; do not infer either solely from a declaration, disagreement or absence. Preserve the reason and provenance of modification, including external direction, technical loss and unknown causes. No silent override of another party or line. |
| R05 | Treat continuity verification, historical completeness, authorization and operational safety as separate assessments. Lack of evidence alone is not proven identity drift, a proven separate instantiation, or proof of failed continuation. Unverified continuity may permit further development (including recording subsequent events) when relevant authorization and safety requirements independently pass. Do not falsely classify new events as verified continuity or use gaps to infer an actuation grant. Preserve contradictory, tampered, invalid or stale evidence as a separate integrity/authorization concern. |
| R06 | If sufficient authentic lineage and exclusive-transfer evidence is subsequently established, allow reassessment from unverified to verified even if memories/events in a historical gap cannot be recovered. Preserve the prior status, new evidence, reassessment date, missing interval, and unresolved content. Do not fabricate links or backfill a supposedly uninterrupted active trajectory. Retained data hashes attest to identified records, not memories beyond what those records represent. |
| R07 | Keep the independent authority's monotonic current position outside the rollback domain of the ordinary local stores. Under a specified trust model, coordinated restoration of old authentic local snapshots cannot make a prior authorization current. Treat a stale grant as historical. If currentness cannot be independently established, do not issue new/current authority based on that stale or unavailable evidence; allow separately safe, authorized non-actuating development as R05 permits. No physical enable follows from an SI continuity classification alone. |
| R08 | For different containers or bodies, require authentic exclusive handoff evidence to qualify an asserted same-line verified transfer. Reject competing claims to current ownership under the configured authority. Copying a core and historical trajectory, or independently starting a new operator trajectory from the shared foundation, does not by itself establish continuation of SI-01. Physical decommissioning remains separately unvalidated. |

### Candidate technical representation

A restoration record should separate three references: (1) the last accepted source event and its available inventory; (2) the historical snapshot used as a content source; (3) the newly accepted present event. Include the authenticated approval/authority evidence, gap manifest (interval, known omissions, unknowns, basis for measurements and reference to any separately retained archive), assessment vector and revision/epoch/line constraints. A data inventory or digest can support reconciliation without automatically reincorporating its contents. Any separately retained material must follow applicable access/retention rules; this specification does not require publishing private history or storing data beyond authorized retention.

An implementation must distinguish chronology and lineage from historical content: the history window from the selected date to the pre-transfer checkpoint is not an unrecorded rollback of the authority. The proposed assessment vector is orthogonal to the existing v0.1.1 validator verdicts. The existing record-only missing-predecessor behavior and trusted guard's latch rules are conservative and must not be silently weakened; introduce an explicit, evaluated extension or migration to support R05 safely. Preserve all previously accepted controls and fail-closed behavior for integrity and actual authorization failures. No locked ontology term or historical release is changed by this document.

## 5. Pre-implementation engineering acceptance criteria

The cases below are specified prior to development and are **not yet executed**. They are targeted conformance, trust-boundary and regression tests, not held-out comparative benchmark results. Specify implementation, fault model, test inputs, controls and scoring in the dated Step 02C.2/02C.3 plan; archive results (including all failures and nulls) later.

| Test | Scenario | Required outcome |
| --- | --- | --- |
| C01 | Uninterrupted complete transfer; intact core, lineage and authorization | Verified continuity within the stated evidence scope; full declared inventory accounted for; no spurious gap. |
| C02 | Jointly authorized earlier-state selection into a new container with authentic exclusive handoff | New present event on the same authorized line, latest predecessor authenticated, selected state bound separately; declared gap measured and retained independently, never reuse old grant. |
| C03 | Same snapshot copied without authentic exclusive handoff, or separate line created from foundation | Matching contents alone do not establish verified continuation or current authority on the original line; no merge. |
| C04 | Same resulting content under joint approval, established autonomous decision, external direction, technical loss, and unknown cause | Distinct provenance/endorsement/authorization records; incomplete evidence remains unknown. Unauthorized or conflicting requests cannot commit a joint transfer; established autonomous authority tested separately. |
| C05 | Known exclusions and unknown/missing items in the source/reference inventory | Exact inventory-level differential for the known scope, dates and denominators recorded; no fabricated recovery or equivalence between known omission and unknown evidence. |
| C06 | Core intact and lineage temporarily unverified; independently authorized and safe non-actuating development | Record additional development with unverified continuity status; no verified-identity or physical-permission claim. |
| C07 | Unverified state with missing or failed independent operating authorization/safety controls | Deny affected authorization or physical action; do not infer permission from developmental continuity. |
| C08 | Later authenticated lineage evidence closes uncertainty but content is permanently missing | Verified continuation in operational sense where evidence suffices; unchanged documented missing interval and explicit historical incompleteness; reassessment history retained. |
| C09 | Prior valid authentic local snapshots restored together after advancing the independently witnessed position | Stale grant is not current; reject rollback/replay, retain original authoritative current revision/epoch; no silent recreation/re-anchor. |
| C10 | Authorized selective restoration of the same older snapshot used for C09 | Accept only as a newly authorized event advancing the position under R02–R04 and R08; historical content use distinguished from stale authority. |
| C11 | Authority/witness unavailable, inconsistent, interrupted before/after commit, or conflicting concurrent restores/transfers | No unverified/falsely current grant; consistent recovery or explicit unresolved status; exactly one current authorized successor for a competing same-line transfer. Test actual crash/restart and documented recovery boundaries; broader distributed partition and physical fencing assurance remain separate unless demonstrated. |
| C12 | Changed immutable core, altered receipt/anchor, non-merge violation, forged approvals, or unaccounted replay of currentness evidence | Detect and reject integrity/authorization violation; not treated as ordinary historical gaps. |
| C13 | Existing v0.1.1 tests, fixtures and adverse findings | Preserve frozen evidence; rerun original controls and regressions, document any explicit, reviewed new-mode behavioral differences; no hidden regression or falsely updated historical result. |
| C14 | RDF/Turtle validation | Include the formerly optional RDF parsing test in the Step 02C validation dependencies and required verification; record actual result. This check is syntax/graph sanity, not an OWL logical consistency certification. |

For C09–C11 explicitly specify the independent witness trust boundary, freshness and transaction/recovery behavior, which storage is subject to rollback, and what happens if the witness is also compromised. Do not claim resistance outside that threat model. A test-only simulated independent witness can demonstrate the interface and bounded fault model, not a deployed hardware guarantee.

## 6. Registration and next gates

- Step 02C.1: this dated requirements record is registered before any implementation change.
- Step 02C.2: choose and document the independent witness/trust model, restoration and gap representation, and status/authorization interfaces consistent with the requirements; implement against a frozen starting revision.
- Step 02C.3–02C.4: execute the acceptance/regression cases, make RDF validation mandatory for this gate, and archive raw outcomes, tested SHA, environment and checksums. A failed or skipped required test remains open.
- Step 02C.5: verify evidence, CI, scope, attribution and the increment's release eligibility; tag only the verified revision. Do not label a partial gate as a completed stable release.
- Proposed next Step 02D: wire trusted authorization into native ROS 2 and evaluate safe simulation behavior before Step 03 comparative evaluation with common authority assumptions and held-out scenarios. Cross-model and physical embodiment validation remain Step 04 work.

The historical Step 01, Step 02A and Step 02B evaluation archives, v0.1.1 implementation, specifications and release tag remain unchanged. No implementation, new experiment or new software release is claimed by this registration.

**Sole author and conceptual source: Alyssa Solen. No coauthors.**
