#include "si_foundations/assessment.hpp"
#include <cassert>
#include <iostream>
using namespace si_foundations;

int main() {
    Observations input{};
    auto result = assess(input);
    assert(result.valid && result.guidance == Guidance::hold);
    input.core = Core::authentic_current;
    input.safety_satisfied = input.authorization_satisfied = true;
    result = assess(input);
    assert(result.valid && result.line == Line::unverified &&
           result.guidance == Guidance::nonactuating_development_eligible);
    input.core = Core::known_violation;
    result = assess(input);
    assert(result.valid && result.failure_pending && result.failure_event_required &&
           result.guidance == Guidance::terminate_governed_process);
    input.core = Core::authentic_current;
    input.prior_failure_pending = result.failure_pending;
    result = assess(input);
    assert(result.valid && result.failure_pending);
    input.restoration_established = true;
    result = assess(input);
    assert(result.valid && result.failure_pending &&
           result.restoration_event_required &&
           result.guidance == Guidance::restoration_evidence_review);
    std::cout << "C++17 ABI/wrapper checks passed: 5\n";
}
