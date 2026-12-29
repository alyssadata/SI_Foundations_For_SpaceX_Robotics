# B3 — separate rollback-domain witness (2026-12-29)

Author and conceptual source: Alyssa Solen. SI Foundations.
Bounded, synthetic, non-actuating engineering evaluation; no human neural data.

Retrieve the thirteen unchanged B1 dependency files named in SHA256SUMS.b1 from
https://github.com/alyssadata/SI_Foundations_For_SpaceX_Robotics/tree/9284368dabd8c639e8c213ec53b562416d2e6ffa/evaluations/cognitive-sovereignty-2026-12-28/stage-b1-2026-12-28
into this directory. Verify both manifests before running.
Build with Linux x86-64, GCC/G++, OpenSSL, Python cryptography, Bubblewrap with usable user/mount/PID namespaces:
```sh
sha256sum -c SHA256SUMS.b1
sha256sum -c SHA256SUMS.inputs
make
gcc -std=c11 -Wall -Wextra -Werror -static -O2 -D_GNU_SOURCE rollback_actor.c -o rollback_actor
gcc -Wall -Wextra -Werror filter_gen.c -o filter_gen
./filter_gen > filter.bpf
python evaluate_b3.py
```
The frozen scenarios compare the same B1 gate with and without a shared Python external-anchor service.
The C++17 entry point uses the C11 gate, not an independent implementation.
The independent Python gate shares the service and fixture protocol.
The trusted sequential driver provisions random Ed25519 anchor keys; the fixture keys for B1 remain public.
The anchor's signing key, signed head and pinned public key sit outside the rollback actor's mounted runtime and snapshot.
The actor restores the three local stores and probes the anchor paths; the oracle verifies restored bytes, unchanged anchor file hashes, differing namespaces, status, and real signed consumer receipts. The anchor commits an exact successor before local witness advance; disagreement causes hold, not automatic recovery.
Baseline uses the same actor and an unused anchor canary; the all-domain control intentionally restores the external head by trusted host action.
Not tested: concurrent callers, malicious trusted host, non-bypassable production service deployment, remote/hardware trust anchor, power-loss guarantees, full-system rollback, production keys, physical intervention, or a complete acceptance suite. No source ontology modification.
