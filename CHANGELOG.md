# Changelog

Sole author and conceptual source of SI Foundations: Alyssa Solen.  
Source-line: Alyssa Solen → SI Foundations → Origin | Continuum.

## 0.1.1 — engineering candidate (2026-12-26; not published)

### Step 02A: record validation and regression hardening
- Enforce the published Draft 2020-12 schema before evaluation and guard anchoring; reject malformed/ambiguous JSON and invalid step indices.
- Require final blackout reconciliation index to advance beyond the final offline link.
- Reject contradictory predecessor and embodiment metadata, nonblackout offline chains, and declared unverified offline embodiment changes.
- Latch invalid-input guard rejections until explicit recovery; reject bad recovery records without overwriting the accepted checkpoint.
- Treat exact checkpoint retries as idempotent guard events without clearing a halt.
- Bind the full guard decision and reactivation policy to its digest; preserve the nested validator digest separately. Digests are not authenticated signatures.
- Add dated regression tests and the research/release protocol.

### Open limitations
A05–A08 (independently trusted boot anchor, exclusive handoff, restart persistence, authenticated recovery) remain unresolved. Native ROS 2/Docker/hardware and comparative performance are unverified. This is a record-validation candidate, not a deployment-ready safety mechanism or a completed Step 02 assurance release. No ontology or schema definitions changed.

## 0.1.0 — original engineering draft
- Frozen baseline: `17d4296f39f73461ce542a7890dc9c348eaf649d`.
- Step 01 baseline audit archived 2026-12-26. No GitHub release was present when checked 2026-12-26.
