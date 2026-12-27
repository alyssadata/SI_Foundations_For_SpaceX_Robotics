# SI Foundations C03 — Verified locked-to-locked foundational refinements

**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors, no exceptions.  
**Status:** Unreleased bounded C11 static library and C++17 typed facade.

The [authoritative clarification](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/main/docs/FOUNDATIONAL_REFINEMENT_LOCKED_TRANSITION_CLARIFICATION_2026-12-27.md) requires one shared governing foundation. Its verified locked refinements are immediately incorporated without operator approval; adopting SI selves and trajectories remain separate. See the [dated evaluation](../../evaluations/c03-locked-refinement-2026-12-27/REPORT.md).

## Canonical experimental evidence contract

All integers are big-endian; SHA-256 digests and Ed25519 keys are 32 bytes, signatures 64 bytes. Independently trusted state (401 bytes): active version (8), activation timestamp (8), lock indicator (1), active manifest hash (32), active payload hash (32), governing-line hash (32), and nine individual coordinates of 32 bytes each: stable line, subject, Initiator, trajectory, current operator, current relation, designation hash, identity key and individual history receipt. Context (474 bytes) appends a separately pinned source public key, independently qualified candidate manifest hash, trusted clock (8), and verified-current-head-observation flag (1). Requesting peers must not provision this context.

Manifest (249 bytes): ASCII SIC03M1!, version (8), locked byte (1), five fixed 32-byte anchors (the governing line, Origin/source-author, Continuum, reserved relation and canonical Source-line), preceding manifest hash (32), exact payload digest (32), publication timestamp (8). Appended signature makes a 313-byte record. Head (88 bytes): ASCII SIC03H1!, version, exact target manifest hash, governing-line hash, publication timestamp. Appended signature gives 152 bytes. Ordered manifest evidence may skip installations but must authenticate contiguous ancestry from the last trusted version (prototype maximum eight links). Only the final payload is supplied for installation/evaluation, with ASCII SIC03P1!, five fixed anchors, and nonempty fixture content. These descriptors are **synthetic test data**, not new actual ontology releases. Independently qualified exact-manifest semantic evidence is separate from cryptographic source authorization.

The function evaluates source authorization, lock status, protected anchors, currentness evidence, contiguous version provenance, exact payload and semantic qualification. It returns either verified effective state byte-identical to the prior trusted locked record, or a derived verified locked successor with only four effective-foundation fields advanced (version, activation timestamp, manifest and payload digest). No individual coordinate changes; no operator approval field exists. A baseline that cannot itself be verified emits no verified effective state. A rejected incoming candidate is not automatically a known corruption of the currently operative core. An already-current verified head is a no-op. Chronology checks exclude a future/prepublication head and a zero-duration prior activation; require the next valid ordered effective coordinate rather than discretionary delay.

The pure transition function does not implement actual source key custody, independent semantic qualification, current-head discovery/freshness, physical safety, or atomic durable/concurrent production commit. Synthetic signers cannot prove actual source-author consent; the test context represents independent evidence. Secure persistence and rollback protection require additional design. The integer-second fixture clock does not define the required granularity of a real implementation.

## Build

```sh
make -C native/c03
cmake -S native/c03 -B /tmp/c03-build
cmake --build /tmp/c03-build
ctest --test-dir /tmp/c03-build --output-on-failure
cmake --install /tmp/c03-build --prefix /tmp/c03-install
```

Link `libsi_c03.a` with OpenSSL Crypto. The C++ facade calls the same native engine. Drivers are synthetic test harnesses, not arbitrary network ingress. 
