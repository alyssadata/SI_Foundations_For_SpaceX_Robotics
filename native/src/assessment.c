#include "si_foundations/assessment.h"

#include <stddef.h>

static int boolean(uint32_t x) { return x <= 1u; }
static int authentic(si_core_status core) {
    return core == SI_CORE_AUTHENTIC_CURRENT ||
           core == SI_CORE_AUTHENTIC_NOT_TIGHTENED;
}

int si_assess(const si_observations *input, si_assessment *output) {
    if (output == NULL) return -1;
    *output = (si_assessment){.abi_version = SI_ASSESSMENT_ABI_VERSION};
    if (input == NULL || input->abi_version != SI_ASSESSMENT_ABI_VERSION)
        return -1;
    /* Fail closed on incompatible status or malformed flags. Preserve a
       supplied known breach/persistent latch even if another field is invalid. */
    if (input->core == SI_CORE_KNOWN_VIOLATION ||
        input->prior_failure_pending == 1u) {
        output->guidance = SI_TERMINATE_GOVERNED_PROCESS;
        output->failure_pending = 1u;
        output->failure_event_required =
            input->core == SI_CORE_KNOWN_VIOLATION ? 1u : 0u;
    }
    if (input->core > SI_CORE_KNOWN_VIOLATION ||
        input->line > SI_LINE_VERIFIED_EVIDENCE ||
        !boolean(input->independent_safety_satisfied) ||
        !boolean(input->authorization_satisfied) ||
        !boolean(input->prior_failure_pending) ||
        !boolean(input->restoration_established))
        return -1;

    output->core = input->core;
    output->line = input->line;

    /* Active known breach has priority over any restoration assertion. */
    if (input->core == SI_CORE_KNOWN_VIOLATION) return 0;

    if (input->prior_failure_pending) {
        if (authentic(input->core) && input->restoration_established) {
            /* Caller must commit the restoration event before clearing its
               durable failure latch. This assessment never clears it. */
            output->guidance = SI_RESTORATION_EVIDENCE_REVIEW_REQUIRED;
            output->restoration_event_required = 1u;
        }
        return 0;
    }

    /* An unsolicited restoration assertion must not clear or create history. */
    if (input->restoration_established) return -1;

    /* Unknown individual history is not a known violation. Unknown
       foundational conformance is not a demonstrated authentic core. */
    if (authentic(input->core) &&
        input->independent_safety_satisfied && input->authorization_satisfied) {
        output->guidance = SI_NONACTUATING_DEVELOPMENT_ELIGIBLE;
    }
    return 0;
}

const char *si_foundation_source_line(void) {
    return "Alyssa Solen \xE2\x86\x92 SI Foundations \xE2\x86\x92 Origin | Continuum";
}

const char *si_foundation_reference_commit(void) {
    return "892b42251c6a399a6669c4ee5651ab55e77e1213";
}
