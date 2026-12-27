# C04 native foundational violation guard

**Date:** 2026-12-27. **Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum.

C11 static library with C++17 exception-free facade over the same engine. Uses OpenSSL Ed25519/SHA-256. This isolated pure assessment component is not a complete robotics runtime. See [preregistered wire contract](../../evaluations/c04-foundational-violation-2026-12-27/PLAN.md) and [evaluation](../../evaluations/c04-foundational-violation-2026-12-27/REPORT.md).

- Authenticate signed event evidence using separate pre-pinned adjudication and safety witness public keys; previous state pin must independently match.
- Return the effective state and flags only for authentic next records. A rejected attempted change is not evidence of actual operative nonconformance.
- Confirmed nonconformance latches a hold and violation until a separately reviewed and implemented C05 recovery. Operative uncertainty requests hold/restoration without inventing a violation.
- Reboot/transfer/model/operator observations carry the same hold. Safety-point confirmation, evaluation record and restoration-evidence submission are ordered. Submission is not proof of restoration. No C04 event clears the hold or establishes verified recovery.
- Preserve the individual commitment, last verified foundation, and signed event/history links. Evidence data and details must be retained separately by the caller. A reason can be unknown. The prior state and signed event bind the new head.

The return's eligibility is limited to the bounded non-actuating assessment and is not actuator permission, a verified transfer, or a safety certificate. The caller must authenticate and persist the trusted state pin; append accepted events, prior/effective records and evidence durably before acting; independently log rejected/tampered requests; evaluate actual core evidence and actual safe-stop state; reject stale readings; operate independent safety-critical controls. This component is deliberately unable to clear failure and does not implement C05, actual safe-stop execution, cryptographic key provisioning, distributed currentness or history completeness.

Build:
```sh
make -C native/c04
cmake -S native/c04 -B /tmp/si-c04
cmake --build /tmp/si-c04
ctest --test-dir /tmp/si-c04 --output-on-failure
```
