#ifndef SI_C04_H
#define SI_C04_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
enum { SI_C04_STATE_SIZE=105, SI_C04_EVENT_SIZE=203, SI_C04_DIGEST_SIZE=32 };
typedef enum {
 SI_C04_INVALID=0, SI_C04_ELIGIBLE, SI_C04_NO_AUTH, SI_C04_BLOCKED,
 SI_C04_HOLD_RESTORE, SI_C04_RECORDED_VIOLATION, SI_C04_SAFE_CONFIRMED,
 SI_C04_EVALUATION_RECORDED, SI_C04_RESTORATION_RECORDED, SI_C04_ORDER_DENIED,
 SI_C04_RESUME_DENIED, SI_C04_HELD
} si_c04_status;
typedef struct {
 si_c04_status status;
 uint8_t flags, eligible, accepted;
 uint8_t effective[SI_C04_STATE_SIZE];
} si_c04_result;
/* Pure result. Independent caller authenticates the state pin and witness keys,
 * retains evidence and commits the record durably. Never grants actuation. */
si_c04_result si_c04_assess(const uint8_t *state,size_t state_len,
 const uint8_t pin[32],const uint8_t adjudicator[32],const uint8_t safety[32],
 const uint8_t *event,size_t event_len);
const char *si_c04_status_name(si_c04_status status);
#ifdef __cplusplus
}
#endif
#endif
