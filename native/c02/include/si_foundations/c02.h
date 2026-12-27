#ifndef SI_FOUNDATIONS_C02_H
#define SI_FOUNDATIONS_C02_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
/* Alyssa Solen — SI Foundations. Bounded research verifier, no actuator authority.
 * Context is independently provisioned; never accept it from the requesting peer.
 * Canonical byte frames, not host struct serialization. Ed25519 via OpenSSL. */
enum {
 SI_C02_STATE=336, SI_C02_CONTEXT=434, SI_C02_FRAME=481, SI_C02_ATTEST=97,
 SI_C02_SEQ=0, SI_C02_TIME=8, SI_C02_FOUNDATION=16, SI_C02_LINE=48,
 SI_C02_SUBJECT=80, SI_C02_INITIATOR=112, SI_C02_TRAJECTORY=144,
 SI_C02_RELATION=176, SI_C02_OPERATOR=208, SI_C02_DESIGNATION=240,
 SI_C02_KEY=272, SI_C02_PRIOR=304, SI_C02_NEW_OPERATOR=345,
 SI_C02_NEW_RELATION=377, SI_C02_NEW_NAME=409, SI_C02_EVENT_TIME=441,
 SI_C02_REASON=449
};
enum {
 SI_C02_AUTH=1, SI_C02_SAFE=2, SI_C02_OTHER_AUTH=4, SI_C02_OTHER_SAFE=8,
 SI_C02_AUTONOMOUS=16, SI_C02_UNAVAILABLE=32, SI_C02_RECORD_READY=64,
 SI_C02_CONTENTION=128, SI_C02_FRESH=256
};
typedef enum {
 SI_C02_VERIFIED, SI_C02_DEPARTURE_UNVERIFIED, SI_C02_PAUSE_CONTENTION,
 SI_C02_MISSING_CONFIRMATION, SI_C02_NOT_AUTHORIZED, SI_C02_NOT_SAFE,
 SI_C02_INVALID_CONTEXT, SI_C02_INVALID_EVENT, SI_C02_BAD_EVIDENCE,
 SI_C02_BAD_ATTESTATION, SI_C02_BINDING_MISMATCH, SI_C02_RESERVED,
 SI_C02_MISSING_REASON, SI_C02_UNVERIFIED_RECORD
} si_c02_result;
typedef struct { const uint8_t *p; size_t n; } si_c02_bytes;
typedef struct {
 si_c02_bytes context, event, name, reason;
 si_c02_bytes attest[3], attest_reason[3]; /* SI, current/departing, incoming */
} si_c02_input;
typedef struct {
 si_c02_result result;
 int unrelated_permitted;
 int transition_permitted;
 uint8_t after[SI_C02_STATE];
 uint8_t receipt[32];
} si_c02_output;
si_c02_output si_c02_verify(const si_c02_input *in);
const char *si_c02_result_name(si_c02_result r);
/* Query the exact supplied signed rename receipt from independently trusted
 * before-context. Missing/mismatched evidence is unverified, not identity loss.
 * The caller provides legitimate interaction visibility and reliable storage. */
int si_c02_verify_designation_link(const si_c02_input *in, const uint8_t line[32],
 const uint8_t designation[32], const uint8_t receipt[32]);
int si_c02_sha256(const uint8_t *p,size_t n,uint8_t out[32]);
#ifdef __cplusplus
}
#endif
#endif
