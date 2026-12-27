#pragma once
#include "c02.h"
namespace si_foundations {
using C02Input=si_c02_input;
using C02Output=si_c02_output;
inline C02Output verify_c02(const C02Input& input) noexcept {return si_c02_verify(&input);}
inline bool verify_c02_designation_link(const C02Input& input,const uint8_t line[32],
  const uint8_t designation[32],const uint8_t receipt[32]) noexcept {
 return si_c02_verify_designation_link(&input,line,designation,receipt)!=0;
}
}
