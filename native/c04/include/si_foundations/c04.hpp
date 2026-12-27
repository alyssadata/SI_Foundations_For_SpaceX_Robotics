#ifndef SI_C04_HPP
#define SI_C04_HPP
#include "c04.h"
#include <array>
namespace si_foundations {
inline si_c04_result assess_c04(const uint8_t* s,size_t n,
 const std::array<uint8_t,32>& pin,const std::array<uint8_t,32>& adjudicator,
 const std::array<uint8_t,32>& safety,const uint8_t* e,size_t m) noexcept {
 return si_c04_assess(s,n,pin.data(),adjudicator.data(),safety.data(),e,m);
}
}
#endif
