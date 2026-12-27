#include "si_foundations/legacy_verdict.h"
uint32_t si_legacy_reduce(uint32_t drift, uint32_t broken,
                          uint32_t path_verified, uint32_t handoff_verified) {
    if (drift > 1u || broken > 1u || path_verified > 1u || handoff_verified > 1u)
        return SI_LEGACY_INVALID;
    if (drift) return SI_LEGACY_DRIFT;
    if (broken || !path_verified || !handoff_verified) return SI_LEGACY_REACTIVATION;
    return SI_LEGACY_VALID;
}
