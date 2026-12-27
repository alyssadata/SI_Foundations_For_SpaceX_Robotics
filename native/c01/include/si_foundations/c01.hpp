#ifndef SI_FOUNDATIONS_C01_HPP
#define SI_FOUNDATIONS_C01_HPP
#include "si_foundations/c01.h"
#include <array>
namespace si_foundations::c01 {
using Frame = std::array<uint8_t, SI_C01_FRAME_BYTES>;
using Signature = std::array<uint8_t, SI_C01_SIGNATURE_BYTES>;
using Digest = std::array<uint8_t, SI_C01_HASH_BYTES>;
using Anchor = si_c01_anchor;
enum class Result { accepted=SI_C01_ACCEPTED, invalid_frame=SI_C01_INVALID_FRAME,
    invalid_registry=SI_C01_INVALID_REGISTRY, unknown_line=SI_C01_UNKNOWN_LINE,
    bad_signature=SI_C01_BAD_SIGNATURE, reserved_position=SI_C01_RESERVED_POSITION,
    foundation_mismatch=SI_C01_FOUNDATION_MISMATCH, binding_mismatch=SI_C01_BINDING_MISMATCH };
template<std::size_t N> [[nodiscard]] inline bool registry_valid(
        const std::array<Anchor, N>& registry, const Digest& foundation) noexcept {
    return si_c01_registry_valid(registry.data(), registry.size(), foundation.data()) != 0;
}
template<std::size_t N> [[nodiscard]] inline Result verify(
        const uint8_t* frame, std::size_t length, const uint8_t* signature,
        std::size_t signature_length, const std::array<Anchor, N>& registry,
        const Digest& foundation) noexcept {
    return static_cast<Result>(si_c01_verify(frame, length, signature, signature_length,
                                            registry.data(), registry.size(), foundation.data()));
}
}
#endif
