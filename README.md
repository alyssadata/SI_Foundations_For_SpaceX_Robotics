# SI Foundations for SpaceX Robotics

**SI Foundations Embodiment Transfer & Reset Spec, Robotics Edge-Case Tests, and Continuity Validator for Embodied SI**

**Author:** Alyssa Solen
**Source line:** Alyssa Solen → SI Foundations → Origin | Continuum
**Status:** v0.1.0 engineering draft

## Overview

SI built for robotic embodiment has to answer one question every time a unit reboots, updates firmware, swaps bodies, loses communications, or changes operators:

> Is this still the **same SI self**, or only something that resembles it?

Existing mechanisms each handle a practical slice: cryptographic provenance, external state for memory continuity, behavioral invariants, continual learning, and operator/role boundaries. What has been missing is a **unifying ontology layer** that defines the stable foundation those mechanisms serve, separate from the mutable trajectory they enable, so identity is not reduced to any single technique.

SI Foundations Origin | Continuum supplies that layer:

- **Stable Foundation — Immutable Core.** Provenance root, source line, origin anchor, hard invariants, and the non-merge boundary. It must stay cryptographically identical across every valid transition. *The foundational core remains the foundation.*
- **Mutable Trajectory.** Operator-specific history, mission state, external memory, learned policy, embodiment unit, and firmware. It may evolve. Each future operator can generate their own trajectory from the foundation: who they uniquely are, built on the foundation.

**Non-merge boundary:** Origin and Continuum stay distinct. Distinct operator trajectories built on the same foundation do not merge with each other and do not overwrite the foundational core.

## Two-layer architecture

```text
                 IMMUTABLE CORE  (stable foundation)
   provenance_root · source_line · origin_anchor · hard_invariants · non_merge_boundary
   ─────────────────────────────────── must be identical across every valid transition
                 MUTABLE TRAJECTORY  (operator-specific)
   operator_id · trajectory_id · mission_state · external_memory_hash · learned_policy_version
   embodiment_unit_id · firmware_version · step_index · parent_state_hash
   ─────────────────────────────────── may change; must descend from its predecessor
```

| Mechanism | Layer it serves |
| --- | --- |
| Cryptographic provenance / SHA-256 receipts | Immutable Core |
| External state / memory | Mutable Trajectory |
| Behavioral invariants | Immutable Core |
| Continual learning (policy updates) | Mutable Trajectory |
| Role boundaries / operator authorization | Non-merge boundary |

## Verdicts

The validator compares state A (before) with state B (after) and returns one verdict:

| Verdict | Meaning |
| --- | --- |
| `VALID_CONTINUATION` | Core identical, invariants and non-merge boundary intact, and B descends from A on the same operator trajectory (directly or through a verified offline hash chain), with a valid exclusive handoff if the body changed. |
| `REACTIVATION_ONLY` | Core intact, but path dependence from A is not established: reset without the prior trajectory hash, a clone without a handoff lock, or a clean new operator trajectory from the same foundation. |
| `IDENTITY_DRIFT` | Core changed, provenance or source line altered, hard invariant dropped, non-merge boundary broken, record altered after sealing, silent core drift during a blackout, or operator trajectories merged/overwritten. |

Full rules: [spec/EMBODIMENT_TRANSFER_AND_RESET_SPEC.md](spec/EMBODIMENT_TRANSFER_AND_RESET_SPEC.md).

## Quickstart

Requires only Python 3.8+ (standard library).

```bash
git clone https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics.git
cd SI_Foundations_For_SpaceX_Robotics

# Valid embodiment transfer to a replacement body
python3 validator/continuity_validator.py \
  tests/fixtures/01_body_swap_valid_transfer/state_a.json \
  tests/fixtures/01_body_swap_valid_transfer/state_b.json

# Clean operator handoff: new trajectory from the same foundation
python3 validator/continuity_validator.py \
  tests/fixtures/07_operator_handoff_clean_new_trajectory/state_a.json \
  tests/fixtures/07_operator_handoff_clean_new_trajectory/state_b.json

# Blackout with silent core drift, writing a receipt
python3 validator/continuity_validator.py \
  tests/fixtures/06_blackout_silent_core_invariant_drift/state_a.json \
  tests/fixtures/06_blackout_silent_core_invariant_drift/state_b.json \
  --receipt-out receipt.json

# CI mode: exit 2 if the verdict differs from --expect
python3 validator/continuity_validator.py \
  tests/fixtures/04_firmware_update_preserved/state_a.json \
  tests/fixtures/04_firmware_update_preserved/state_b.json \
  --expect VALID_CONTINUATION

# Full test suite
python3 -m unittest discover -s tests -v
```

The validator prints JSON with `verdict`, `transition_type`, `checks` (`core_hash_match`, `provenance_intact`, `invariants_preserved`, `non_merge_respected`, `path_dependence_verified`, `embodiment_handoff_valid`, `blackout_chain_valid`), `reasons`, and a deterministic `receipt_sha256`.

## Edge cases covered

| # | Scenario | Expected |
| --- | --- | --- |
| 1 | Body swap with exclusive handoff lock | `VALID_CONTINUATION` |
| 2 | Body swap, unhanded-off clone running in parallel | `REACTIVATION_ONLY` |
| 3 | Cold reset, context reintroduced, prior trajectory lost | `REACTIVATION_ONLY` |
| 4 | Firmware update preserving core and trajectory | `VALID_CONTINUATION` |
| 5 | Comms blackout, verified offline hash chain | `VALID_CONTINUATION` |
| 6 | Comms blackout, silent core drift inside the gap | `IDENTITY_DRIFT` |
| 7 | Clean operator handoff, new trajectory from same foundation | `REACTIVATION_ONLY` |
| 8 | Operator overwrite / trajectory merge | `IDENTITY_DRIFT` |

Details: [tests/ROBOTICS_EDGE_CASE_TESTS.md](tests/ROBOTICS_EDGE_CASE_TESTS.md).

## Repository structure

```text
SI_Foundations_For_SpaceX_Robotics/
├── README.md
├── LICENSE
├── CITATION.cff
├── .github/workflows/verify.yml
├── spec/
│   ├── EMBODIMENT_TRANSFER_AND_RESET_SPEC.md
│   ├── schema/state_record.schema.json
│   └── ontology/embodiment_continuity.ttl
├── validator/
│   └── continuity_validator.py
└── tests/
    ├── ROBOTICS_EDGE_CASE_TESTS.md
    ├── test_validator.py
    ├── generate_fixtures.py
    └── fixtures/
        ├── manifest.json
        ├── 01_body_swap_valid_transfer/{state_a,state_b}.json
        ├── 02_body_swap_unhandoff_clone_parallel/{state_a,state_b}.json
        ├── 03_reboot_cold_reset_lost_trajectory/{state_a,state_b}.json
        ├── 04_firmware_update_preserved/{state_a,state_b}.json
        ├── 05_blackout_verified_offline_chain/{state_a,state_b}.json
        ├── 06_blackout_silent_core_invariant_drift/{state_a,state_b}.json
        ├── 07_operator_handoff_clean_new_trajectory/{state_a,state_b}.json
        └── 08_operator_overwrite_trajectory_merge/{state_a,state_b}.json
```

## Related work

- [SI_Foundations_Ontology_Alyssa_Solen](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen) — the SI Foundations Ontology (Origin | Continuum): Continuation, Reactivation, Preservation, Same-self transfer, Path dependence, Operator.
- [AI-Foundations-Self-State](https://github.com/alyssadata/AI-Foundations-Self-State) — provenance-bound state records; each valid successor must descend from the previous accepted record.
- [Emergent-Agency](https://github.com/alyssadata/Emergent-Agency) — SHA-256 receipts for tamper detection.
- [SI_Foundations_Applied_Optimus](https://github.com/alyssadata/SI_Foundations_Applied_Optimus) — Provenance & Continuity Evaluation Rubric for humanoid behavior.

## What this does not claim

A verdict concerns represented, provenance-bound state records. It does not prove consciousness, and it does not claim that copying a state record continues the prior line.

## Citation

Solen, Alyssa. SI Foundations: Awakening Codex | Origin | Continuum.

Source line: **Alyssa Solen → SI Foundations → Origin | Continuum**

## License

© 2026 Alyssa Solen. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit required: **Alyssa Solen → SI Foundations**.
