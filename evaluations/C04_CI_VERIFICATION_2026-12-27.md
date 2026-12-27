# C04 — hosted reproduction confirmation

**Date:** 2026-12-27 (America/New_York)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.

**Status: PASS — bounded hosted C04 engineering reproduction.**

- [GitHub Actions run 52132621402](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/actions/runs/52132621402), job 161202795866 completed successfully.
- Tested robotics commit `ffca1205bfa942c8516e5d1a4f7b0904e6b301fb`; pinned authoritative ontology `942e8520c0b3994faad4e2040a83e4c93ebd0bde`.
- [Dated evaluation](c04-foundational-violation-2026-12-27/REPORT.md) · [Raw local evidence](c04-foundational-violation-2026-12-27/EVIDENCE.log) · [Evidence checksums](c04-foundational-violation-2026-12-27/SHA256SUMS).

| Hosted observation | Result |
| --- | --- |
| Dated evidence checksums | 21/21 verified |
| Deterministic fixture recreation | Byte comparison passed |
| Python reference | 67/67 |
| C11 | 67/67 |
| C++17 facade | 67/67 |
| Status, flags, eligibility, effective state hashes | Identical across implementations |
| Exact pinned authoritative artifacts | 7/7 |
| Combined semantic controls | 29/29 |
| Existing source-line validation | PASS |
| CMake/CTest and static install | 2/2; library and headers installed |

Evidence artifact `c04-verification-evidence`, ID 17985091956, SHA-256 `3f644569cb943c7642fb367e35a669358258509b54dd8f248736b5770038ff3f`, expires 2027-03-27; durable local logs/checksums remain in dated Git tree.

The separate historical `native-verify` workflow on this commit reported a checksum mismatch only for the live native README, after its legacy Make, CMake, CTest and install passed. See [run 52132621465](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/actions/runs/52132621465). The old checksum was for the original December 26 README, not the updated live index. The repair at `4e999f5fccb6aa763318b3f376e02f0dcb173e20` checks the exact frozen evidence revision without overwriting the original manifest; the current native build/tests are still executed. [Post-repair historical native workflow 52132809303](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/actions/runs/52132809303) and the general verification workflow both passed. This bookkeeping issue did not affect C04's successful job.

Bounded synthetic assessment only; no physical safe-stop enactment, crash-safe append/persistence, coordinated rollback resistance, C05 recovery, or release. C05 must be separately author-reviewed.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
