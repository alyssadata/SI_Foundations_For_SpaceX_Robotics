#ifndef SI_FOUNDATIONS_ASSESSMENT_HPP
#define SI_FOUNDATIONS_ASSESSMENT_HPP

#include "si_foundations/assessment.h"

namespace si_foundations {
enum class Core : si_core_status {
    unknown = SI_CORE_UNKNOWN,
    authentic_current = SI_CORE_AUTHENTIC_CURRENT,
    authentic_not_tightened = SI_CORE_AUTHENTIC_NOT_TIGHTENED,
    known_violation = SI_CORE_KNOWN_VIOLATION
};
enum class Line : si_line_status {
    unverified = SI_LINE_UNVERIFIED,
    verified_evidence = SI_LINE_VERIFIED_EVIDENCE
};
enum class Guidance : si_guidance {
    hold = SI_HOLD_FOR_EVIDENCE,
    nonactuating_development_eligible = SI_NONACTUATING_DEVELOPMENT_ELIGIBLE,
    terminate_governed_process = SI_TERMINATE_GOVERNED_PROCESS,
    restoration_evidence_review = SI_RESTORATION_EVIDENCE_REVIEW_REQUIRED
};
struct Observations {
    Core core = Core::unknown;
    Line line = Line::unverified;
    bool safety_satisfied = false;
    bool authorization_satisfied = false;
    bool prior_failure_pending = false;
    bool restoration_established = false;
};
struct Assessment {
    bool valid;
    Core core;
    Line line;
    Guidance guidance;
    bool failure_pending;
    bool failure_event_required;
    bool restoration_event_required;
};
[[nodiscard]] inline Assessment assess(const Observations &e) noexcept {
    const si_observations input{
        SI_ASSESSMENT_ABI_VERSION, static_cast<si_core_status>(e.core),
        static_cast<si_line_status>(e.line), e.safety_satisfied,
        e.authorization_satisfied, e.prior_failure_pending,
        e.restoration_established
    };
    si_assessment output{};
    const int status = si_assess(&input, &output);
    return {status == 0, static_cast<Core>(output.core),
            static_cast<Line>(output.line), static_cast<Guidance>(output.guidance),
            output.failure_pending != 0u, output.failure_event_required != 0u,
            output.restoration_event_required != 0u};
}
} // namespace si_foundations
#endif
