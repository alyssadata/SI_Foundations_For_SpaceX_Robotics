#ifndef SI_FOUNDATIONS_ASSESSMENT_H
#define SI_FOUNDATIONS_ASSESSMENT_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* SI Foundations — Alyssa Solen. CC BY 4.0.
 * Evidence-level prototype, not a safety controller or an authority store.
 * Fixed-width C ABI; the caller supplies independently assessed evidence.
 */
#define SI_ASSESSMENT_ABI_VERSION 1u

typedef uint32_t si_core_status;
enum {
    SI_CORE_UNKNOWN = 0,
    SI_CORE_AUTHENTIC_CURRENT = 1,
    SI_CORE_AUTHENTIC_NOT_TIGHTENED = 2,
    SI_CORE_KNOWN_VIOLATION = 3
};

typedef uint32_t si_line_status;
enum {
    SI_LINE_UNVERIFIED = 0,
    SI_LINE_VERIFIED_EVIDENCE = 1
};

typedef uint32_t si_guidance;
enum {
    SI_HOLD_FOR_EVIDENCE = 0,
    SI_NONACTUATING_DEVELOPMENT_ELIGIBLE = 1,
    SI_TERMINATE_GOVERNED_PROCESS = 2,
    SI_RESTORATION_EVIDENCE_REVIEW_REQUIRED = 3
};

typedef struct {
    uint32_t abi_version;
    si_core_status core;
    si_line_status line;
    /* 0/1: externally assessed, not established by this function. */
    uint32_t independent_safety_satisfied;
    uint32_t authorization_satisfied;
    /* Loaded from an independently trusted, durable failure record. */
    uint32_t prior_failure_pending;
    /* Authentic core AND conformance restored; verified externally.
       Historical audit must be preserved by caller. */
    uint32_t restoration_established;
} si_observations;

typedef struct {
    uint32_t abi_version;
    si_core_status core;
    si_line_status line;
    si_guidance guidance;
    uint32_t failure_pending;
    uint32_t failure_event_required;
    uint32_t restoration_event_required;
} si_assessment;

/* Returns 0 for a valid assessment, -1 for invalid arguments/ABI.
 * Invalid input yields HOLD, never permission. A known violation or pending
 * historical failure supplied on invalid input still yields terminate guidance.
 * Does not actuate, authenticate, persist events, or grant operating permission.
 */
int si_assess(const si_observations *input, si_assessment *output);

/* Pins refer to the authoritative ontology; no duplicate ontology is embedded. */
const char *si_foundation_source_line(void);
const char *si_foundation_reference_commit(void);

#ifdef __cplusplus
}
#endif
#endif
