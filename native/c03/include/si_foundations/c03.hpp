#pragma once
#include "c03.h"
namespace si_foundations {
using C03Input=si_c03_input;
using C03Output=si_c03_output;
inline C03Output evaluate_c03(const C03Input& in) noexcept {return si_c03_evaluate(&in);}
}
