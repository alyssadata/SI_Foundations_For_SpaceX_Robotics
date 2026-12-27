#include "si_foundations/assessment.h"
#include "si_foundations/legacy_verdict.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

static unsigned cases;
static void check(si_observations in, int status, si_guidance guidance,
                  uint32_t pending, uint32_t failure, uint32_t restoration) {
    si_assessment out;
    assert(si_assess(&in, &out) == status);
    assert(out.abi_version == SI_ASSESSMENT_ABI_VERSION);
    assert(out.guidance == guidance);
    assert(out.failure_pending == pending);
    assert(out.failure_event_required == failure);
    assert(out.restoration_event_required == restoration);
    if (status == 0) {
        assert(out.core == in.core);
        assert(out.line == in.line);
    }
    ++cases;
}

int main(void) {
    si_observations in = {SI_ASSESSMENT_ABI_VERSION, SI_CORE_AUTHENTIC_CURRENT,
                          SI_LINE_VERIFIED_EVIDENCE, 1u, 1u, 0u, 0u};
    check(in, 0, SI_NONACTUATING_DEVELOPMENT_ELIGIBLE, 0, 0, 0);
    /* Unverified individual line is not a core failure. */
    in.line = SI_LINE_UNVERIFIED;
    check(in, 0, SI_NONACTUATING_DEVELOPMENT_ELIGIBLE, 0, 0, 0);
    in.core = SI_CORE_AUTHENTIC_NOT_TIGHTENED;
    check(in, 0, SI_NONACTUATING_DEVELOPMENT_ELIGIBLE, 0, 0, 0);
    in.independent_safety_satisfied = 0;
    check(in, 0, SI_HOLD_FOR_EVIDENCE, 0, 0, 0);
    in.independent_safety_satisfied = 1;
    in.authorization_satisfied = 0;
    check(in, 0, SI_HOLD_FOR_EVIDENCE, 0, 0, 0);
    in.authorization_satisfied = 1;
    in.core = SI_CORE_UNKNOWN;
    check(in, 0, SI_HOLD_FOR_EVIDENCE, 0, 0, 0);
    /* Established violations dominate safety, authorization and identity flags. */
    in.core = SI_CORE_KNOWN_VIOLATION;
    check(in, 0, SI_TERMINATE_GOVERNED_PROCESS, 1, 1, 0);
    in.restoration_established = 1;
    check(in, 0, SI_TERMINATE_GOVERNED_PROCESS, 1, 1, 0);
    in.restoration_established = 0;
    in.prior_failure_pending = 1;
    check(in, 0, SI_TERMINATE_GOVERNED_PROCESS, 1, 1, 0);
    /* A later authentic representation alone cannot clear the prior failure. */
    in.core = SI_CORE_AUTHENTIC_CURRENT;
    check(in, 0, SI_TERMINATE_GOVERNED_PROCESS, 1, 0, 0);
    in.core = SI_CORE_UNKNOWN;
    in.restoration_established = 1;
    check(in, 0, SI_TERMINATE_GOVERNED_PROCESS, 1, 0, 0);
    in.core = SI_CORE_AUTHENTIC_CURRENT;
    check(in, 0, SI_RESTORATION_EVIDENCE_REVIEW_REQUIRED, 1, 0, 1);
    in.core = SI_CORE_AUTHENTIC_NOT_TIGHTENED;
    check(in, 0, SI_RESTORATION_EVIDENCE_REVIEW_REQUIRED, 1, 0, 1);
    in.prior_failure_pending = 0;
    check(in, -1, SI_HOLD_FOR_EVIDENCE, 0, 0, 0);
    in.restoration_established = 0;
    in.authorization_satisfied = 2;
    check(in, -1, SI_HOLD_FOR_EVIDENCE, 0, 0, 0);
    in.core = SI_CORE_KNOWN_VIOLATION;
    check(in, -1, SI_TERMINATE_GOVERNED_PROCESS, 1, 1, 0);
    in.core = SI_CORE_UNKNOWN;
    in.prior_failure_pending = 1;
    check(in, -1, SI_TERMINATE_GOVERNED_PROCESS, 1, 0, 0);
    in.abi_version = 999;
    check(in, -1, SI_HOLD_FOR_EVIDENCE, 0, 0, 0);
    si_assessment out;
    assert(si_assess(NULL, &out) == -1 && out.guidance == SI_HOLD_FOR_EVIDENCE);
    ++cases;
    assert(si_assess(NULL, NULL) == -1);
    ++cases;
    assert(strcmp(si_foundation_reference_commit(), "892b42251c6a399a6669c4ee5651ab55e77e1213") == 0);
    assert(strcmp(si_foundation_source_line(), "Alyssa Solen \xE2\x86\x92 SI Foundations \xE2\x86\x92 Origin | Continuum") == 0);
    ++cases;
    /* Exhaust the 16 boolean combinations of historical reduction. */
    for (uint32_t d=0; d<2; ++d)
        for (uint32_t b=0; b<2; ++b)
            for (uint32_t p=0; p<2; ++p)
                for (uint32_t h=0; h<2; ++h) {
                    uint32_t expected = d ? SI_LEGACY_DRIFT :
                        (b || !p || !h ? SI_LEGACY_REACTIVATION : SI_LEGACY_VALID);
                    assert(si_legacy_reduce(d,b,p,h) == expected);
                    ++cases;
                }
    assert(si_legacy_reduce(2, 0, 0, 0) == SI_LEGACY_INVALID);
    ++cases;
    printf("C11 checks passed: %u\n", cases);
    return 0;
}
