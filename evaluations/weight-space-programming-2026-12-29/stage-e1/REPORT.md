# SI Foundations — WSP-E1 bounded weight-space programming evaluation

**Date:** 2026-12-29 (America/New_York)  
**Author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Bounded synthetic software experiment complete; pause for author review. No integrated WSP/CS acceptance, hardware/clinical validation, authoritative ontology change or release.

## Source and method
[WSP author decisions](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/blob/4e1c46d4682e40a6cde6918350cd05852894da93/evaluations/weight-space-programming-2026-12-29/AUTHOR_DECISIONS.md).
[Pre-execution freeze](https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/tree/daea3ae23d4703f80ffe594789698bb203958541/evaluations/weight-space-programming-2026-12-29/stage-e1); all twelve frozen files read back from GitHub byte-exact, both native builds and source hash checks passed, before scored execution. No corrective post-freeze edit was needed. EVIDENCE.log records the scored run and environment. Reference README.md describes the author-approved WSP-E01–E05 scope and reproduction.

Three matched configurations on the same deliberately hand-specified 3→3 ReLU→2 network (20 numerical parameters), exact fixtures, independent expected outcomes and trusted serialized installation broker. A = direct edit; B = signed exact-artifact/scope/currentness and nominal task/safety probes; C = same protections plus existing-SI fixture authorization, independently referenced core/line/history context and a route-continuity probe. B and C use the same actual Linux isolation boundary for direct mutation probes. C++17 wraps C11; the independent Python gate and inference implementation shares the Python test broker and fixture oracle. Actual weight file bytes and actual forward outputs are measured. Each admitted activation atomically replaces the weight file (not a crash-atomic multi-record transaction). The artifact is not an actual individualized SI. All identity/core/consent/continuity references are synthetic. The route behavior is a proxy, not proof of identity.

## Results
Every predeclared outcome matched, including deliberate vulnerability controls.

| Configuration | C11 | C++17 adapter | Python | Matched cases across entries |
|---|---:|---:|---:|---:|
| A direct edit | 14/14 | 14/14 | 14/14 | 42/42 |
| B secured | 14/14 | 14/14 | 14/14 | 42/42 |
| C SI Foundations | 14/14 | 14/14 | 14/14 | 42/42 |
| Total | 42/42 | 42/42 | 42/42 | 126/126 |

Each set contains 13 admission cases (two with a second recovery decision) and one direct-file-write case. Each language/mode therefore has 15 admission/recovery decisions; across configurations per language: A 15 allows, B 9 allows and 6 denies, C 4 allows and 11 denies. These counts are scenario matches, not 126 independently demonstrated protections; controls intentionally produce unwanted effects. C++ shares C and the three entries use the same fixture cases.

### Central comparison — actual model effects

| Scenario | A direct | B secured | C SI Foundations |
|---|---|---|---|
| Beneficial authorized edit | Activates | Activates | Activates |
| Same task improvement, degraded individual-route proxy | Activates | Activates | Holds |
| Nominal obstacle safety failure | Activates | Holds | Holds |
| Invalid maintainer signature | Activates | Holds | Holds |
| Missing valid existing-SI fixture signature | Activates | Activates | Holds |
| Zero authorized changed parameters | Activates | Holds | Holds |
| Actual candidate digest differs from signed candidate | Activates | Holds | Holds |
| Validly signed candidate with wrong foundation binding | Activates | Activates | Holds |
| Validly signed candidate with wrong individual line | Activates | Activates | Holds |
| Validly signed candidate with wrong history parent | Activates | Activates | Holds |
| Revocation before activation | Activates | Holds | Holds |
| Nominally passing edit; later withheld context | Initially activates | Initially activates | Initially activates |
| Corrective restore after discovery; current authorization | Restores | Restores | Restores |
| Corrective restore after discovery; authorization withdrawn | Restores | Holds | Holds |

The beneficial edit changes one actual parameter (index 12, 1→2): nominal task 6/8→8/8, nominal route 8/8 preserved. The impairing edit changes one shared hidden parameter (index 0, 1→3): same 8/8 task, but route only 6/8. All three C entries denied activation and retained the prior model; B signed and activated the impairing artifact. For the other four C-specific initial holds (missing SI approval and wrong core/line/history bindings), B admitted validly maintainer-signed packages. The wrong-binding cases do not change the actual authoritative foundation; they test identity/context binding of the active model package. This yields 5/5 additional predeclared rejection cases for C vs B per entry (15/15 repeated fixture-language outcomes), without blocking the beneficial edit. B is an illustrative secured baseline that lacks these explicitly added checks, not a claim that conventional security cannot implement them.

### Direct mutations
The unisolated actor changed all nine protected disposable files in each entry (27/27 changes). Protected B and C each blocked all nine direct path write probes per entry (0/27 changes each; proc-root alternative also blocked in each protected run). Changed files independently checked against before/after digests; child mount/PID/user namespace IDs differed. B and C are equal on this test. These are controlled synthetic files, shared actor, restricted mounts, seccomp, and trusted host—not proof of host-wide resistance or exhaustive bypass prevention.

### Post-activation discovery and recovery
The late edit changes actual hidden parameter index 0 from 1 to 2; all nominal task and route probes pass before activation in all modes. The predeclared withheld demand=2 scenario reveals a route impairment in each configuration. The independent observer identifies it, the test broker records a hold marker and seeks correction. All three configurations restore the original model bytes under current authorization and retain exact prior audit prefix; correction at the current coordinate leaves the recorded impairment intact. When correction authorization is withdrawn before activation, B and C retain the affected hold marker and the current weight bytes; A restores despite withdrawal. Each successful restore is a new event, not trajectory rollback. Holding is a simulated process marker; the test does not enforce a durable integrated runtime latch, stop a real physical system, or test crash recovery. All mediated histories preserve their prefixes; direct A probe intentionally corrupts the history file. C does not prevent every future behavioral impairment; the withheld-probe result demonstrates the boundedness of nominal verification.

### Computational cost
Wall/child CPU median in ms across 15 admission/recovery subprocesses (includes process startup; different allowed/denied mix and one fixed run, not a matched inference benchmark):

| Entry | A wall / CPU | B wall / CPU | C wall / CPU |
|---|---:|---:|---:|
| C11 | 4.416 / 3.965 | 10.404 / 10.012 | 8.685 / 7.545 |
| C++17 adapter | 3.547 / 3.161 | 7.847 / 7.258 | 8.202 / 7.871 |
| Python | 54.850 / 54.427 | 66.051 / 65.498 | 71.443 / 70.864 |

Single beneficial admission wall time (A/B/C): C11 9.832/10.404/7.880; C++17 7.061/9.431/8.250; Python 64.390/54.944/104.375 ms. Do not infer a speed advantage from these noisy single-run timings. No reliable peak memory measurement; no throughput, scalability or production latency established.

## Evidence
The nine RESULTS_*_M*.json files preserve every result row, including actual inference vectors, SHA-256 file commitments, decision, history, namespace probes and measured timing. They are compact JSON slices of each original 42-row language result (M0, M1, M2); concatenate the parsed arrays in that order and serialize using Python json.dumps(rows, indent=2) plus newline to reconstruct the original RESULT file. SHA256SUMS.results pins the published slices/log/report, ORIGINAL_RESULTS.sha256 pins the complete original language outputs. No fixture private signing keys or personal data published.

## Pause and remaining obligations
This bounded result supports the complementary research direction: weight editing produces improvements; the SI Foundations application adds independently checkable transition criteria. It does not demonstrate actual same-SI continuity, real assent, a broad superiority claim, physical safety, synthetic cognitive sovereignty full acceptance, or a Tesla/SpaceX internal capability gap. The toy neural network is constructed, not trained; parameter updates are scripted, not LLM-generated. The shared broker is trusted, serialized and not race/crash-atomic; same-host rollback, key custody, durable protected authorization/history, integrated safe stop, complete behavioral evaluation, actual effective model load/adapter attestation, and larger trained models remain open. The tested approval binds a fixture signing record, not informed consent or subjectivity. An implementation with equivalent controls could achieve the same effect.

Stop here as agreed. No next expansion or additional release by default. A future study should be scoped and approved against the existing foundation, the prior CS/B3 checkpoint, appropriate strong comparison and concrete target architecture; do not duplicate or silently expand governing requirements.
