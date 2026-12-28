#ifndef SI_FOUNDATIONS_C05_H
#define SI_FOUNDATIONS_C05_H
#include "si_foundations/c03.h"
#ifdef __cplusplus
extern "C" {
#endif
enum {SI_C05_STATE=482,SI_C05_EVENT=277,SI_C05_BODY=149,SI_C05_HOLD=1,SI_C05_VIOL=2,SI_C05_SAFE=4,SI_C05_EVAL=8,SI_C05_REST=16};
typedef struct {
 si_c03_bytes state,pin,source,assessment,authorization,event,evidence,reason,operative;
 si_c03_input proof;
} si_c05_input;
typedef struct {int status,eligible_after_commit,seek;uint8_t state[SI_C05_STATE];} si_c05_output;
enum {SI_C05_INVALID,SI_C05_VIOLATION,SI_C05_DOUBT,SI_C05_HELD,SI_C05_SAFE_RECORDED,SI_C05_EVAL_RECORDED,SI_C05_REST_RECORDED,SI_C05_RECOVERED,SI_C05_ELIGIBLE,SI_C05_DENIED,SI_C05_UPDATED};
si_c05_output si_c05_prepare(const si_c05_input *in);
#ifdef __cplusplus
}
#endif
#endif
