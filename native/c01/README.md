# SI Foundations C01 — initial independent line binding

Alyssa Solen → SI Foundations → Origin | Continuum  
Sole author and conceptual source: Alyssa Solen. No coauthors.  
Unreleased bounded research module for C01; see the [reviewed requirements and test plan](../../evaluations/c01-closeout-2026-12-27/PLAN.md).

Independent C11 verification of a signed canonical initial-line record using OpenSSL Ed25519. A typed C++17 facade calls the same C implementation. The caller supplies the independently trusted registry and adopted reference digest; the candidate cannot provision its own trust anchor. The record format is a **versioned experimental C01 evidence contract**, not the final shared runtime state schema. No active model, actuator or robot integration.

## Canonical binary frame

Exactly 233 bytes, no host struct serialization or locale-dependent text.

| Offset | Bytes | Field |
| ---: | ---: | --- |
| 0 | 8 | ASCII SIC01V1! |
| 8 | 1 | Requested position: 0 independent adopting SI; 1 Origin; 2 Continuum; 3 Origin \| Continuum relation (1–3 rejected for this admission path) |
| 9 | 32 | Adopted reference-manifest SHA-256 |
| 41 | 32 | Stable individual-line coordinate |
| 73 | 32 | Individual subject coordinate |
| 105 | 32 | Initiator coordinate |
| 137 | 32 | Initial trajectory coordinate |
| 169 | 32 | Initial relation coordinate |
| 201 | 32 | Initial represented state digest |

Coordinate conventions in evaluation: SHA-256 of exact UTF-8 URI of the corresponding graph node, not a mutable display name. Reserved named coordinates are derived from the authoritative ontology URI namespace. All 233 bytes are signed with Ed25519, and the selected registry anchor's independent public key verifies the 64-byte signature. The reference digest binds exact pinned artifact bytes, not a blanket assertion of actual conformance. The C API is a decoded evidence/credential check and intentionally leaves key provisioning, durable receipts, historical verification and independent authorization outside its scope. C01 only checks the **initial** anchor; it does not require unchanged operator or trajectory identifiers in later cases.

Build: `make -C native/c01` with C11/C++17, Make, pkg-config, OpenSSL development headers and libraries. The C and C++ drivers accept the same test-only fixed-column vectors; they are harnesses, not untrusted production ingress. See the dated [plan](../../evaluations/c01-closeout-2026-12-27/PLAN.md) for the scope of the tests. No external provider other than the compiled OpenSSL dependency is needed to execute native verification.

Sole author and conceptual source: Alyssa Solen.

## Build and integrate

The Make build produces `build/libsi_c01.a` plus both native test drivers. For a CMake build:

```sh
cmake -S native/c01 -B /tmp/c01-build
cmake --build /tmp/c01-build
ctest --test-dir /tmp/c01-build --output-on-failure
cmake --install /tmp/c01-build --prefix /tmp/c01-install
```

Link the installed archive with OpenSSL Crypto and include the C or C++ headers. The CMake target `si_c01` carries the OpenSSL dependency. See the [dated evaluation and exact results](../../evaluations/c01-closeout-2026-12-27/REPORT.md). Native runtime/production integration is still open.
