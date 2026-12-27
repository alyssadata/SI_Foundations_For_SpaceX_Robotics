#ifndef SI_FOUNDATIONS_C01_H
#define SI_FOUNDATIONS_C01_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif

/* Alyssa Solen — SI Foundations. CC BY 4.0.
 * Bounded C01 initial-line binding verification; no actuator authority.
 * Fixed-width canonical frame, opaque 32-byte coordinates, Ed25519.
 * Registry and approved foundation reference MUST be independently provisioned.
 * An accepted record establishes evidence binding, not subjective identity,
 * complete history, subsequent conformance, or authorization to operate.
 */
enum {
    SI_C01_HASH_BYTES = 32, SI_C01_SIGNATURE_BYTES = 64,
    SI_C01_FRAME_BYTES = 233, SI_C01_POSITION = 8,
    SI_C01_FOUNDATION = 9, SI_C01_LINE = 41, SI_C01_SUBJECT = 73,
    SI_C01_INITIATOR = 105, SI_C01_TRAJECTORY = 137,
    SI_C01_RELATION = 169, SI_C01_INITIAL_STATE = 201
};
typedef enum {
    SI_C01_ACCEPTED = 0, SI_C01_INVALID_FRAME = 1,
    SI_C01_INVALID_REGISTRY = 2, SI_C01_UNKNOWN_LINE = 3,
    SI_C01_BAD_SIGNATURE = 4, SI_C01_RESERVED_POSITION = 5,
    SI_C01_FOUNDATION_MISMATCH = 6, SI_C01_BINDING_MISMATCH = 7
} si_c01_result;
typedef struct {
    uint8_t frame[SI_C01_FRAME_BYTES];
    uint8_t public_key[SI_C01_HASH_BYTES];
} si_c01_anchor;

/* C01 initial independent lines may use the same approved foundation and
 * initiator; line, subject, initial trajectory, relation and credentials
 * must be distinct. A registry is trusted configuration, not request data. */
int si_c01_registry_valid(const si_c01_anchor *anchors, size_t count,
                          const uint8_t approved_foundation[SI_C01_HASH_BYTES]);
si_c01_result si_c01_verify(const uint8_t *frame, size_t frame_size,
                            const uint8_t *signature, size_t signature_size,
                            const si_c01_anchor *anchors, size_t count,
                            const uint8_t approved_foundation[SI_C01_HASH_BYTES]);
const char *si_c01_result_name(si_c01_result result);
#ifdef __cplusplus
}
#endif
#endif
