#ifndef SI_FOUNDATIONS_LEGACY_VERDICT_H
#define SI_FOUNDATIONS_LEGACY_VERDICT_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif

/* Historical v0.1.1 verdict reduction only. NOT current conformance policy.
 * Flags are outcomes of legacy evidence checks, not trusted by themselves.
 */
enum {
    SI_LEGACY_VALID = 0,
    SI_LEGACY_REACTIVATION = 1,
    SI_LEGACY_DRIFT = 2,
    SI_LEGACY_INVALID = 3
};
uint32_t si_legacy_reduce(uint32_t drift, uint32_t broken,
                          uint32_t path_verified, uint32_t handoff_verified);
#ifdef __cplusplus
}
#endif
#endif
