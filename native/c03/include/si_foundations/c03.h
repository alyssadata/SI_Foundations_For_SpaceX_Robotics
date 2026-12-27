#ifndef SI_FOUNDATIONS_C03_H
#define SI_FOUNDATIONS_C03_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
/* Alyssa Solen — SI Foundations. Bounded experimental locked core transition.
 * The source key, prior state, head freshness, semantic qualification and clock
 * MUST be independently trusted, not supplied by a requesting peer. */
enum {
 SI_C03_STATE_BYTES=401, SI_C03_CONTEXT_BYTES=474, SI_C03_MANIFEST_BYTES=249,
 SI_C03_RECORD_BYTES=313, SI_C03_HEAD_BYTES=88, SI_C03_SIGNED_HEAD_BYTES=152,
 SI_C03_VERSION=0, SI_C03_ACTIVATED=8, SI_C03_LOCK=16,
 SI_C03_ACTIVE_MANIFEST=17, SI_C03_ACTIVE_PAYLOAD=49, SI_C03_FOUNDATION=81,
 SI_C03_INDIVIDUAL=113,
 SI_C03_MANIFEST_VERSION=8, SI_C03_MANIFEST_LOCK=16, SI_C03_MANIFEST_ANCHORS=17,
 SI_C03_PREDECESSOR=177, SI_C03_PAYLOAD=209, SI_C03_PUBLISHED=241,
 SI_C03_MAX_CHAIN=8
};
typedef struct {const uint8_t *p;size_t n;} si_c03_bytes;
typedef struct {si_c03_bytes context,active_proof,head,chain,latest_payload;} si_c03_input;
typedef enum {
 SI_C03_UPDATED, SI_C03_CURRENT, SI_C03_RETAIN_NO_HEAD, SI_C03_RETAIN_HEAD,
 SI_C03_RETAIN_ROLLBACK, SI_C03_RETAIN_FORK, SI_C03_RETAIN_HISTORY,
 SI_C03_RETAIN_MANIFEST, SI_C03_RETAIN_UNLOCKED, SI_C03_RETAIN_PROTECTION,
 SI_C03_RETAIN_WRONG_HEAD, SI_C03_RETAIN_PAYLOAD, SI_C03_RETAIN_SEMANTIC,
 SI_C03_RETAIN_TIME, SI_C03_BASELINE_UNVERIFIED
} si_c03_result;
typedef struct {
 si_c03_result result;
 int effective_verified; /* false: no verified effective state emitted */
 int updated;
 uint8_t effective[SI_C03_STATE_BYTES];
} si_c03_output;
/* Pure transition. Output is exact prior state on candidate verification failure.
 * No intermediate operative state, physical action or durable commit is performed. */
si_c03_output si_c03_evaluate(const si_c03_input *in);
const char *si_c03_result_name(si_c03_result r);
int si_c03_sha256(const uint8_t *p,size_t n,uint8_t out[32]);
#ifdef __cplusplus
}
#endif
#endif
