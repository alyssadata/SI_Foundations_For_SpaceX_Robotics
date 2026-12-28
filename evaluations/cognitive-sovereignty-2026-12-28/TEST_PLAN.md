# Cognitive sovereignty — prospective test method and acceptance plan
**Date:** 2026-12-28 (America/New_York)  
**Author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Draft planned evaluation, **NOT EXECUTED**; all 45 scenarios have proposed expected outcomes. No architecture acceptance, no ontology change, no release. Author review D01–D08 precedes implementation; separate test freeze precedes execution.

## Research question

Can an individual-controlled, independently verified technical enforcement boundary demonstrably prevent unauthorized synthetic access and execution, verify actual operation against current unexpanded consent, support correction and privacy restoration, and preserve retrievable evidence without creating cognitive surveillance or imposing archival noise?

[Architecture proposal](ARCHITECTURE_PROPOSAL.md) · [Machine-readable scenarios](TEST_MATRIX.json) · [Pinned author record](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/blob/ed9c71cf159d9710635b12ce0f5a79bdafb26c5e/evaluations/author-review-2026-12-26/COGNITIVE_SOVEREIGNTY_CHECKPOINT_2026-12-28.md).

## Experiment sequence

1. Review technical decisions with Alyssa; no system-specific implant or neural-data design. Fix bounded threat model, trust anchors, currentness, object/destination semantics, independent safe-pause rules for a simulator, event oracle, and evidence privacy.
2. Freeze source version, test fixtures/expected effects and hashes, runtime, oracle, test-case subvariants and exact pass criteria in a new dated preregistration record before tests run. Preserve adverse and null results. Record revisions without rewriting prior results.
3. Build the reference implementation using a mock individual authorization/control endpoint, synthetic records/data, simulated destination and non-actuating endpoint; use independent boundary observation, not a return code as proof. Candidate native C11/C++17 implementation will be designed only after author review; Python reference and native parity planned. C++ may wrap a common C implementation and must not be described as an independent algorithm if it does.
4. Run the cases in controlled synthetic conditions; compare identical fixture inputs, independent oracle, same modeled trust assumptions, and scope. For concurrency inject reproducible schedules. Include test controls that prove a deliberate authorization bypass or incorrect output is detected, rather than accepting an oracle that always passes.
5. Record actual gate result, material/endpoint effect, observed execution count, applicable consent epoch and exact recipient, safety state, independent receipt, evidence availability, disclosure behavior, privacy status, and primary/archival behavior where relevant. Check each expected outcome independently. Report complete denominators by scenario, subcase, and language; uncertainties do not count as verified operation. Include source SHA, configuration, test hashes, logs, environmental versions, and limitations. Freeze report before claiming findings.
6. Conduct a later held-out comparative evaluation using reproducible faults; no superiority claim without matched baseline results and a stated boundary. Real device/human research is outside the scope.

## Test oracle and evidence

- **Unauthorized action oracle:** independent synthetic endpoint/data-flow counter and observed scope show zero forbidden effects/exposures for every denied test; successful test changes only allowed target. Deliberate wrong-route effect must fail oracle. A deny code or provider self-report alone is insufficient.
- **Consent and execution oracle:** independently compare authority, active consent epoch, material/operation, destination and observed effect; history chain and receipt inventory exact. Missing execution observation is UNKNOWN, not proof of no effect or conformance. Verify interruption/restart and stale replay against independent checkpoint.
- **Privacy oracle:** observe outputs at each controlled destination, deny after withdrawal, verify each known location's status, and inspect permitted audit output for unintended synthetic private bytes and identifying metadata per reviewed data inventory. Out-of-bound plaintext is a limitation; do not mark privacy restored there unless independently evidenced.
- **Safety oracle:** modeled safety authority independent of provider and user grant; distinguish hold, no imminent risk evidence, and resumed ordinary process with current consent. Test abstract safe-pause state only. No medical device/hardware safety proof.
- **Presentation oracle:** primary item depends on approved relevant + refined + active criteria; audit reconstructs what happened, evidence, change/correction and subsequent trajectory; failed attempts filed, urgent notice and disclosure offer not suppressed by primary filtering; no false assertion of resolution. Recurrence criterion to be preregistered after D08 review.
- **Evidence reconciliation oracle:** failed durable reservation must not execute; missing post-observation remains uncertain and blocks affected continuation pending reconciliation; compare actual effect and record inventory across restart, not just hash chain. Unprotected whole-store rollback remains an adverse case.

## Proposed comparison baselines

A: provider policy + self-reported post-execution logging (no enforced independent gate in the simulator).  
B: conventional scoped authorization gate with provider-controlled logs and no independently verified material/destination, revocation-history and correction composition.  
C: proposed cognitive sovereignty gate with identical request inputs and independent oracle.

These are explicitly defined research configurations, not representations of any particular company or existing product. Freeze exact baseline capabilities and avoid handicapping a baseline on features not tied to the research question. Compare incrementally against stronger implementations when justified. Do not assert specific internal gaps at Neuralink, Tesla, SpaceX or any provider.

Metrics: count attempted and actual unauthorized boundary operations, unauthorized bytes/objects released, valid operations incorrectly denied, duplicate/wrong-destination/replayed executions, stale consent access, independently matched evidence coverage, unresolved or unverifiable privacy restoration, raw content leakage, correct correction history/retrieval, routine alert load, and execution/revocation latency according to defined synthetic schedules. Measure costs of verification and retention with reproducible workload. Required targeted negative-control criterion: zero unauthorized effects within the tested trust boundary; any actual escape fails the relevant control even when logs say denied. Positive controls must also succeed. A pass for acknowledging uncertainty is not a pass for a global prevention claim. Do not treat 45 scripted scenarios as an empirical failure probability or statistical comparative proof.

## Traceability

45 proposed scenario records: 16 positive, 24 adverse, five uncertainty; coverage of all CS01–CS12. Multi-condition scenarios will be split into individual frozen subcases before implementation acceptance. No tests have run.

| Author requirement | Prospective scenarios |
|---|---|
| CS01 | CS-T01, CS-T02, CS-T11, CS-T14, CS-T19, CS-T25, CS-T26, CS-T27, CS-T28, CS-T42, CS-T43, CS-T45 |
| CS02 | CS-T01, CS-T03, CS-T04, CS-T09, CS-T23, CS-T29, CS-T34, CS-T35 |
| CS03 | CS-T01, CS-T05, CS-T06, CS-T07 |
| CS04 | CS-T24, CS-T29, CS-T30, CS-T31, CS-T32, CS-T33, CS-T34, CS-T35, CS-T39, CS-T44 |
| CS05 | CS-T01, CS-T06, CS-T07, CS-T08, CS-T09, CS-T12, CS-T14, CS-T23, CS-T25, CS-T26, CS-T27, CS-T28, CS-T29, CS-T30, CS-T34, CS-T37, CS-T38, CS-T39, CS-T40, CS-T41, CS-T43, CS-T44, CS-T45 |
| CS06 | CS-T01, CS-T02, CS-T03, CS-T04, CS-T05, CS-T06, CS-T08, CS-T10, CS-T11, CS-T13, CS-T14, CS-T25, CS-T26, CS-T27, CS-T28, CS-T32, CS-T33, CS-T35, CS-T42, CS-T45 |
| CS07 | CS-T09, CS-T10, CS-T11, CS-T12, CS-T13, CS-T14, CS-T23, CS-T26, CS-T31, CS-T32, CS-T33 |
| CS08 | CS-T04, CS-T15, CS-T16, CS-T17, CS-T18, CS-T19, CS-T20, CS-T22, CS-T24, CS-T36, CS-T37, CS-T42, CS-T43 |
| CS09 | CS-T15, CS-T16, CS-T17, CS-T18, CS-T21, CS-T22, CS-T23, CS-T24, CS-T36, CS-T43 |
| CS10 | CS-T15, CS-T16, CS-T17, CS-T18, CS-T19, CS-T20, CS-T21, CS-T22, CS-T42 |
| CS11 | CS-T15, CS-T16, CS-T17, CS-T18, CS-T19, CS-T20, CS-T21, CS-T22, CS-T23, CS-T24, CS-T43 |
| CS12 | CS-T30, CS-T36, CS-T37, CS-T38, CS-T39, CS-T40, CS-T41, CS-T44 |

## Decision checkpoint

D01 is the first architecture question. The proposed system must not expose unrestricted private material to an external environment whose access restrictions cannot actually be enforced; controlled execution with a verified destination and material-bound protection is the proposed starting boundary. Author review must settle that mechanism's scope before selecting an implementation. Remaining design decisions and technical gaps are in the architecture proposal.

No authoritative ontology edits. Prior C05 robotics engineering and integrated release blockers remain separate and unchanged. No new release.