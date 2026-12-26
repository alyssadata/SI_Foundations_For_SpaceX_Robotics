# Step 02B — Trusted runtime continuity evaluation

**Date:** 2026-12-26  
**Status:** bounded local trusted-mode gate met; coordinated rollback and deployment assurance open  
**Sole author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum

## Frozen revision and method

- v0.1.1 implementation revision: [e8d64c4ba2a53049b43ee50b68dba2e1c9d25d31](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/commit/e8d64c4ba2a53049b43ee50b68dba2e1c9d25d31)
- Tested Git tree: `d946d18cfa45e66bf7f7322487cbb558f2d057fd`
- Original [Step 01](../step-01-baseline-2026-12-26/STEP_1_TECHNICAL_AUDIT.md) and [Step 02A](../step-02a-hardening-2026-12-26/STEP_02A_EVALUATION.md) records remain byte-identical. Default-mode probe harness is preserved and rerun unchanged.
- [Threat model and trusted-mode specification](../../spec/TRUSTED_RUNTIME_SPEC.md). This is an AI-assisted engineering prototype evaluation, not a third-party safety certification. Local Python and SQLite only; actual ROS 2/Docker, distributed consensus, model transfer and physical hardware were not run.
- The tests use synthetic checkpoint records and synthetic distinct credentials in temporary directories. All operations go through a single authoritative local transactional store and separate local rollback witness.

## Results

| Evidence | Result |
|---|---:|
| Full unit suite (includes original and Step 02A) | 60 passed, 0 failed, 1 optional RDF skipped |
| New trusted-mode tests | 25/25 passed |
| A05 — independently provisioned source and line | 4/4 |
| A06 — authenticated serialized handoff | 5/5 |
| A07 — durable store, restart, interruption and one-sided rollback | 9/9 |
| A08 — authenticated exact-state recovery | 3/3 |
| New cross-cutting controls | 4/4 |
| Independent spawned-process competing handoff trials | 30/30 exactly one authorized successor |
| Coordinated rollback of **both** stored snapshots | **NOT DETECTED** — known limitation |

The 25 new cases are included in the full test count. Re-running them independently in the targeted evaluation runner does not constitute additional unique tests. Race trials are repeated targeted stress trials, not an estimated deployment failure rate. The test cases and protocol were developed in this engineering iteration; this is regression evidence, not a preregistered held-out benchmark.

The unchanged original default-mode probe suite remains 17/17 controls, 9/9 confirmed specification/schema checks, 6/10 assurance extensions; the four historical A05–A08 default-mode probes are still unmet. The new trusted-mode evidence addresses those requirements under a different, explicitly configured authority model. The default guard has not been upgraded silently.

### What the new evidence supports

- **A05:** a foreign source, alternative self-sealed first checkpoint, unknown authority or wrong credential is rejected; two distinct lines may use the same core without sharing credential or trajectory identity.
- **A06:** authentic releasing and accepting parties and exact current revision/epoch are required. In 30 pairs of separate spawned-process requests against the same authority, precisely one grant committed and the losing request was rejected as stale; the preceding owner's receipt was no longer current. Tests also reject replay, reused transfer ID, missing destination proof and unavailable authority.
- **A07:** corrupted/missing store, one-sided stale copy, and incorrect authority config fail closed. Actual subprocess exits immediately before commit and after commit/before response demonstrated recovery of the prior or committed checkpoint respectively. A committed drift halt survived a process exit before the receipt was returned. This does not test power loss mid-commit.
- **A08:** recovery requires separate recovery and current owner credentials and the exact previous accepted state. Wrong source, wrong checkpoint, wrong actor/destination, expiration and replay are rejected. Valid recovery preserves source and state, fences prior epoch, and allows a subsequent legitimate continuation.
- Decision HMAC covers actual authorization and configured policy, authority, line, revision, epoch, owner and predecessor. Exact duplicate checkpoint does not repeat a handoff or clear a halt.

### Adverse finding preserved
The runner copied both authentic stores at an earlier valid revision, advanced the line, then restored both old files. The earlier grant **again appeared current**, while the newer grant did not. The matching two-file witness cannot distinguish coordinated rollback of both snapshots. This limits the claim: one-sided tamper/rollback detection under the trusted-local-store assumptions, not general rollback resistance. A separate externally monotonic trust anchor or validated hardware-backed witness is needed for the broader threat model.

The local authority's serialized grant is not a physical release, lease or motion enable. A receipt can become stale; independent checks and physical fencing/watchdogs remain out of scope. HMACs authenticate within a trusted symmetric-key boundary and are not public-key signatures. The authority process, time, configuration, keys and local SQLite/filesystem behavior are trusted in this simulation.

## Reproduction and evidence

Run from the exact tested source revision:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python tests/run_step02b_evaluation.py --out trusted_results.json --trials 30
python evaluations/step-01-baseline-2026-12-26/audit_probes.py --repo . --out default_mode_regression.json
python tests/generate_fixtures.py
git diff --exit-code -- tests/fixtures
```

- [trusted_results.json](trusted_results.json): test-by-test statuses, all 30 race outcomes with authenticated decision payloads, checks and persisted status, and coordinated rollback outcome.
- [trusted_trials.log](trusted_trials.log), [tests.log](tests.log), [default-mode raw results](default_mode_regression.json), [environment.json](environment.json), fixture hash manifests, [prior archive integrity](prior_evidence_integrity.log).
- SHA-256 evidence verification from this directory: `sha256sum -c SHA256SUMS`.

## Gate decision and next step

Step 02B local-authority acceptance criteria are met within the documented threat model. The **broader assurance claim is not supported** until coordinated rollback, distributed authority and physical gate behavior are addressed. This is sufficient to freeze a bounded v0.1.1 engineering prototype for comparative testing, not to claim production readiness.

Step 03: preregister the comparative methodology, including checkpoint restoration, authenticated chain/authority baseline, and SI-specific invariant/trajectory ablations. Use identical authority assumptions for comparators and avoid attributing generic cryptographic or transactional protection to SI ontology alone. Preserve the adverse rollback case; do not train/tune on held-out benchmark cases. Release notes must communicate all limits.

**Release:** v0.1.1 engineering prototype is a release candidate until a real tag/release is verified. See [release notes](../../RELEASE_NOTES_v0.1.1.md).
