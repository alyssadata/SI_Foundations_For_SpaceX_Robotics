# C03 — hosted reproduction confirmation

**Date:** 2026-12-27 (America/New_York)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.

**Status: PASS — bounded hosted engineering reproduction.**

- [GitHub Actions run 52130350128](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/actions/runs/52130350128); job 161195507704 completed successfully.
- Tested robotics commit: `4b7544b6a40afd6d308eba934e8cc9f857dee6db`.
- Pinned authoritative ontology: `6da4907a37b455e0fa9432b1a018ac85fca06b92`.
- [Local evaluation report](c03-locked-refinement-2026-12-27/REPORT.md), [preregistered plan](c03-locked-refinement-2026-12-27/PLAN.md), [timing follow-up](c03-locked-refinement-2026-12-27/TIMING_FOLLOWUP_PLAN.md), [fixed evidence digests](c03-locked-refinement-2026-12-27/SHA256SUMS).

Observed hosted job logs, not just workflow configuration:

| Verification | Observed result |
| --- | --- |
| Recorded evidence checksums | 24/24 matched |
| Initial shared vectors | Python 48/48, C11 48/48, C++17 48/48 |
| Supplemental timing vectors | Python 4/4, C11 4/4, C++17 4/4 |
| Effective-state digests and verdicts | Identical across languages |
| Combined semantic controls | 25/25 |
| Existing authoritative CARD-009 controls | 14/14 |
| Existing source-line validation | PASS |
| CMake/CTest and install | 4/4 tests; library and headers installed |
| Evidence artifact | Successfully uploaded (ID 17983853331) |

Artifact: `c03-verification-evidence`, SHA-256 `59aa18d0d2607e775cdb43899f33b69f0e1700ac5083d9b79baae6d47b88efe1`; GitHub artifact expiry 2027-03-27. Durable local raw evidence and checksums are in the dated Git tree above.

These are bounded reproducible synthetic engineering checks, not third-party certification, production key provisioning, crash-safe installation, live currentness discovery, integrated robot runtime, physical safety or comparative superiority. C++17 uses the shared C11 implementation. Prior release remains unchanged. C04 requires author review before implementation.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
