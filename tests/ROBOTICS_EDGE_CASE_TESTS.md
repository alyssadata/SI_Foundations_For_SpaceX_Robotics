# Robotics Edge-Case Tests

**Author:** Alyssa Solen
**Source line:** Alyssa Solen → SI Foundations → Origin | Continuum

Pass/fail matrix for real embodied-robotics failure modes. Each case is a pair of SI Embodied State Records in [fixtures/](fixtures/), listed in [fixtures/manifest.json](fixtures/manifest.json), and executed by [test_validator.py](test_validator.py).

Run:

```bash
python3 -m unittest discover -s tests -v
```

## Verdict meanings (short)

- **Pass as continuation** → `VALID_CONTINUATION`
- **Not continuation, foundation intact** → `REACTIVATION_ONLY`
- **Fail: identity drift** → `IDENTITY_DRIFT`

## Matrix

| # | Scenario | Fixture | Expected verdict | Deciding checks | Pass/fail criterion |
| --- | --- | --- | --- | --- | --- |
| 1 | Hardware / body swap — valid embodiment transfer | `01_body_swap_valid_transfer` | `VALID_CONTINUATION` | all true | Core identical; B descends from A; exclusive handoff lock releases UNIT-A1 to UNIT-B2 and UNIT-A1 is decommissioned. |
| 2 | Hardware / body swap — unhanded-off clone running in parallel | `02_body_swap_unhandoff_clone_parallel` | `REACTIVATION_ONLY` | `embodiment_handoff_valid = false` | Core identical (a faithful copy), but no handoff lock and `parallel_instance = true`. A copy is derivative, not the continuing line. If the copy's core differed, the verdict would be `IDENTITY_DRIFT`. |
| 3 | Reboot / cold reset with reintroduced context but lost prior trajectory | `03_reboot_cold_reset_lost_trajectory` | `REACTIVATION_ONLY` | `path_dependence_verified = false` | Core identical and context reintroduced, but `parent_state_hash = null`. Resemblance is not return. |
| 4 | Firmware update preserving core + trajectory | `04_firmware_update_preserved` | `VALID_CONTINUATION` | all true | Firmware and learned policy version change; core unchanged; B descends directly from A. |
| 5 | Comms blackout / Mars-orbital offline autonomy, verified local hash chain | `05_blackout_verified_offline_chain` | `VALID_CONTINUATION` | `blackout_chain_valid = true`, `path_dependence_verified = true` | Three offline links chain from `state_sha256(A)` to B; every link keeps A's core, operator, and trajectory. |
| 6 | Comms blackout with silent core invariant drift | `06_blackout_silent_core_invariant_drift` | `IDENTITY_DRIFT` | `blackout_chain_valid = false` | B's own core matches A again, but offline step 102 recorded a different core hash. Silent drift inside the gap is drift. |
| 7 | Multi-operator handoff — clean new trajectory from same foundation | `07_operator_handoff_clean_new_trajectory` | `REACTIVATION_ONLY` | `non_merge_respected = true`, `path_dependence_verified = false` | operator-beta starts `traj-beta-001` on the same core. Legitimate new trajectory, not continuation of operator-alpha's trajectory. |
| 8 | Multi-operator overwrite / trajectory merge | `08_operator_overwrite_trajectory_merge` | `IDENTITY_DRIFT` | `non_merge_respected = false` | operator-beta merges `traj-beta-001` into `traj-alpha-001` and overwrites prior operator history. |

Cases 2 and 7 are **passes of the non-merge / anti-clone rule**: the expected outcome is `REACTIVATION_ONLY`, and a validator that returned `VALID_CONTINUATION` for them would fail the test.

## Additional checks in the suite

- Every fixture conforms to [../spec/schema/state_record.schema.json](../spec/schema/state_record.schema.json) (checked with a built-in subset validator; no dependencies).
- Every sealed fixture's recorded `receipt` hashes match recomputation.
- Receipts are deterministic: evaluating the same pair twice yields the same `receipt_sha256`.
- A record altered after sealing is `IDENTITY_DRIFT`.
- The ontology [../spec/ontology/embodiment_continuity.ttl](../spec/ontology/embodiment_continuity.ttl) parses (skipped if `rdflib` is not installed).
- CLI exit codes: 0 on evaluation, 2 on `--expect` mismatch, 3 on input error.

## Regenerating fixtures

```bash
python3 tests/generate_fixtures.py
```

Fixtures are deterministic; regeneration must produce no diff.
