# SI Foundations Cognitive Sovereignty — B3 separate rollback-domain witness

**Date:** 2026-12-29 (America/New_York)  
**Author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Bounded engineering verification checkpoint; not full acceptance or release. Authoritative ontology unchanged.

## Frozen source and approach

[Pre-run freeze](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/tree/5774ad811070fc84b800e04e41606256596492fa/evaluations/cognitive-sovereignty-2026-12-28/stage-b3-2026-12-29) contains expected outcomes and SHA-256 manifests. The unchanged gate, vault and service inputs are pinned to B1 (9284368dabd8c639e8c213ec53b562416d2e6ffa). The B2 seccomp filter is reused with fsync allowed for restoration. See README.md for build and run instructions.

The B1 vulnerability is coordinated restoration of journal, local signed witness and observed receipts. B3 adds a separate Ed25519-signed session-bound exact-successor head, using a newly generated fixture key and pinned public key outside the tested runtime mount. The trusted adapter checks the external head before local service checks and actual delivery. On advance it commits the external head before advancing local witness; mismatch, missing or invalid evidence results in hold. A deliberate interruption after external advance verifies fail-closed behavior. The isolated rollback actor really rewrites three local files from an older snapshot; hashes verify byte-identical restoration. Its namespace and read/write-open probes confirm the external files are outside its tested access boundary. The baseline uses the same isolated rollback actor and same unchanged B1 gate without consult of the anchor. Its unused anchor is a canary. Each scenario starts from a fresh fixture. The oracle checks actual signed byte-delivery receipts, terminal verdict, unchanged local state on hold, and (for restore cases) external hashes and distinct mount/PID/user namespaces. No private key material is published.

## Results — scored run completed (exit 0)

| Configuration | Bounded scenarios | Deliberate limitation controls | Total expected matches |
|---|---:|---:|---:|
| C11 | 6/6 | 3/3 | 9/9 |
| C++17 (C core adapter) | 6/6 | 3/3 | 9/9 |
| Python | 6/6 | 3/3 | 9/9 |

Across the three configurations:
- Authorized synthetic delivery: 3/3 observed.
- Replay after local coordinated rollback: baseline 3/3 permitted; anchored 0/3 permitted (3/3 held).
- Restoration of pre-withdrawal local state: baseline 3/3 permitted; anchored 0/3 permitted (3/3 held).
- Missing anchor, tampered anchor, interrupted external-first commit: 9/9 held, no delivery.
- Privileged coordinated rollback including external anchor: 3/3 limitation reproduced, permitted repeat delivery.
- All 15 sandboxed local restore operations verified exact restored contents; all four anchor path read/write-open probes blocked per actor invocation; external anchor files unchanged during those operations.
- The held operations did not mutate the local records during the final attempted access.

These are deterministic matched fixtures, not independent population estimates. 18 bounded matches plus 9 known-limitation control matches; never report 27 protections.

## Interpretation and limits

The measured protection is against **restoration inside the isolated local runtime's tested rollback domain**, not protection against privileged rollback of all trusted systems. Baseline successful delivery following restored prior consent or restored consumed authorization is a vulnerability control, not a success claim for baseline protection. The all-domain rollback control deliberately restores the external head using the trusted host and shows that same-host common-mode rollback can still permit repeated delivery. No automatic recovery is granted on a mismatch. No authorization is created by the witness.

The external service and its cryptographic checks are Python in all three configurations; C++17 is a shared C-core adapter, not an independent C++ engine. The native C11 and separately implemented Python gates use the shared witness service. The test assumes trusted serialized invocation and immutable service selection and environment; no hostile host, concurrent callers, production key custody, authenticated remote service or physical counter is tested. This is not a non-bypassable production enforcement mechanism, a BCI safety claim, or evidence about internal capabilities at any company. No human or neural data. No full 73-subcase + 4-control acceptance run. The actor probes open-for-access, not an exhaustive bypass campaign; lack of access is evidenced by its restricted mounts, distinct namespaces, unsuccessful probes and unchanged external hashes. Raw fixture payload is not exposed in the result files; only synthetic fixture code and hashes/receipts.

## Evidence

Results and environment log are saved beside this report; the result manifest pins their bytes. A successful match to a deliberately reproduced limitation is counted separately from bounded protection. Further engineering requires a physically or administratively independent rollback domain with authenticated key custody, a production-grade enforcement boundary and a recovery protocol; then full acceptance, independent review and non-actuating test integration before any hardware safety evaluation.
