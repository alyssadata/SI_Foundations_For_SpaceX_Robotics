#include "si_foundations/assessment.hpp"
#include <iostream>
int main() {
    using namespace si_foundations;
    Observations observations;
    // Demonstration input only. A real adapter must independently establish
    // these evidence statuses, and never treat this as actuator permission.
    observations.core = Core::authentic_current;
    observations.safety_satisfied = true;
    observations.authorization_satisfied = true;
    const auto result = assess(observations);
    std::cout << "Evidence assessment: " << static_cast<unsigned>(result.guidance)
              << " (line remains unverified; no actuator permission)\n";
    return result.valid ? 0 : 1;
}
