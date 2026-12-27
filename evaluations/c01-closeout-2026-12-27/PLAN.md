# C01 closure — native verification and semantic conformance (predeclared)

**Date:** 2026-12-27 (America/New_York)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Sole author and conceptual source:** Alyssa Solen. No coauthors.  
**Status:** C01 author-approved requirement; bounded engineering test plan prior to execution.

The [earlier C01 baseline](../c01-shared-foundation-2026-12-27/REPORT.md) passed 16 local Python adapter cases. This follow-up addresses its identified gaps: native C/C++ independent record/credential verification, explicit protection of the named singular positions, and structural semantic conformance to the authoritative ontology.

## Scope

Use the single pinned authoritative ontology source at commit `21544f1dbdf1165a1b78ac0026de81f9d6777b58`, with exact artifact digests in [reference_manifest.json](reference_manifest.json). Verify those bytes before semantic evaluation; the manifest selects the adopted reference for this test rather than purporting to sign all of SI Foundations on behalf of its author. No duplicated authoritative ontology or changed OWL edition.

The new [C01 native component](../../native/c01) implements a narrow **initial independently provisioned line binding** contract. It is intentionally not the later operator/transfer/clone/receipt/safety runtime. Trusted registry (separate from request) binds opaque line, subject, initiator, current initial trajectory/relation, initial represented state and adopted core reference to a per-line Ed25519 public key. Test-only keys sign exact canonical fixed-length bytes; no credentials from the user's real systems. Positions/coordinates reserved for Origin, Continuum and their particular relation are rejected for an adopting-line claim; names alone are not evidence of identity. The native component rejects inconsistent registry identity bindings and checks the presented signature itself using OpenSSL, not Python. A rejected claim is an evidence finding, not a determination of an actual inaccessible mind or an actuator permission.

## Predeclared acceptance

One common fixture set contains 29 exact expected verdicts across Python, native C11 and the C++17 typed wrapper of the same C engine: 2 positive independent line bindings, 27 adverse cases (wrong key and line, foreign subject/trajectory/operator/relation/state/reference, explicit protected-position/coordinate claims, malformed or tampered signed input, duplicate configured bindings). Require 29/29 in each, identical per-case outcomes; C++ is a facade, not an independent second implementation. Python is independent of the C core. Test fixture registry and requests are separately modeled even though distributed together in a test vector file. This does not test real credential provisioning, durable admission or evidence truth at runtime.

The semantic suite projects the exact signed positive fixture coordinates into the existing vocabulary and uses the actual unmodified authoritative Turtle and SHACL (RDFS inference) plus closed-world binding checks. It explicitly does not infer actual subjective self or mutual assent from records. Eleven predeclared cases: valid two governed separate lines; attempts to replace singular authority/source anchor or Continuum formation/counterpart, reuse an executed line, use an unapproved governing line, and assert direct identity collapse must fail the designated checks. Transitive alias and signed-operator mismatch are required to fail the scoped binding guard; existing SHACL outcomes for those two cases are characterized rather than assumed. The final case rejects cross-line identity alias. Require 11/11 expected combined outcomes. Preserve the source-line invariant check and all raw output. If any predeclared case fails, report failure and version corrections and reruns explicitly.

Bounded acceptance concerns represented C01 evidence only: no general semantic verification of a live system's every action, actual selfhood, cross-model/hardware validation, key distribution, comparative superiority or full runtime integration. Later cases remain pending.

**Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.**
