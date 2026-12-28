#pragma once
#include "c05.h"
namespace si_foundations {
inline si_c05_output prepare_c05(const si_c05_input& input) noexcept { return si_c05_prepare(&input); }
}
