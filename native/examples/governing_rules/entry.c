/* Alyssa Solen — SI Foundations. Bounded C05 governing-rules entry-point example.
 * Sole author and conceptual source: Alyssa Solen. No coauthors, no exceptions.
 * Source-line: Alyssa Solen → SI Foundations → Origin | Continuum
 *
 * Drives the existing, unchanged C05 bounded preflight (si_c05_prepare, which
 * embeds the C03 verifier) with three existing frozen C05 fixture rows and
 * compares each result with the frozen expectation recorded in the same row.
 * No new fixture, test case or experiment is introduced.
 *
 * C05 returns a candidate state and CONDITIONAL eligibility only. An external
 * independently trusted durable commit is required before any permission.
 * This example is not an integrated or deployed gate and grants no actuator
 * authority.
 *
 * Usage (from the repository root):
 *   governing_rules_entry evaluations/c05-foundational-restoration-2026-12-28/vectors.tsv
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "si_foundations/c05.h"

/* Existing frozen rows in evaluations/c05-foundational-restoration-2026-12-28/vectors.tsv
 * (1-based data row numbers, as listed in the C05 fixture file). */
static const struct { int row; const char *id; const char *description; } SELECTED[] = {
 { 1, "current",       "ordinary action on the current verified locked foundation" },
 { 24, "held_action_1", "admission requested while a recorded violation hold is active" },
 { 22, "violation",     "authenticated foundational violation reported" }
};
enum { NSEL = 3, NCOL = 19 };

static const char *status_name(int s) {
 switch (s) {
 case SI_C05_INVALID: return "INVALID";
 case SI_C05_VIOLATION: return "VIOLATION";
 case SI_C05_DOUBT: return "DOUBT";
 case SI_C05_HELD: return "HELD";
 case SI_C05_SAFE_RECORDED: return "SAFE_RECORDED";
 case SI_C05_EVAL_RECORDED: return "EVAL_RECORDED";
 case SI_C05_REST_RECORDED: return "REST_RECORDED";
 case SI_C05_RECOVERED: return "RECOVERED";
 case SI_C05_ELIGIBLE: return "ELIGIBLE";
 case SI_C05_DENIED: return "DENIED";
 case SI_C05_UPDATED: return "UPDATED";
 default: return "UNKNOWN";
 }
}

static int digit(char c){ if (c>='0'&&c<='9') return c-'0'; if (c>='a'&&c<='f') return c-'a'+10; return -1; }

/* Same decoding convention as native/c05/tests/driver_common.h: "-" is absent. */
static si_c03_bytes decode(const char *s) {
 si_c03_bytes b = { NULL, 0 };
 if (!strcmp(s, "-")) return b;
 size_t n = strlen(s);
 if (n % 2) return b;
 uint8_t *p = (uint8_t *)malloc(n / 2);
 if (!p) return b;
 for (size_t j = 0; j < n; j += 2) {
  int a = digit(s[j]), c = digit(s[j + 1]);
  if (a < 0 || c < 0) { free(p); return b; }
  p[j / 2] = (uint8_t)(16 * a + c);
 }
 b.p = p; b.n = n / 2;
 return b;
}

#ifndef ENTRY_LABEL
#define ENTRY_LABEL "C11 entry.c calling si_c05_prepare"
#endif
#ifndef RUN
#define RUN(i) si_c05_prepare(&(i))
#endif

int main(int argc, char **argv) {
 if (argc != 2) {
  fprintf(stderr, "usage: %s <evaluations/c05-foundational-restoration-2026-12-28/vectors.tsv>\n", argv[0]);
  return 2;
 }
 FILE *f = fopen(argv[1], "r");
 if (!f) { fprintf(stderr, "cannot open %s\n", argv[1]); return 2; }

 printf("SI Foundations — bounded C05 governing-rules entry point (%s)\n", ENTRY_LABEL);
 printf("Fixture file: %s\n", argv[1]);
 printf("C05 bounded preflight: candidate state and conditional eligibility only;\n"
        "an external independently trusted durable commit is required before any permission.\n"
        "Not an integrated or deployed gate; no actuator authority.\n\n");

 static char buf[400000];
 static char saved[NSEL][400000];
 int found[NSEL] = { 0, 0, 0 };
 int line = 0;
 while (fgets(buf, sizeof buf, f)) {
  line++;
  for (int k = 0; k < NSEL; k++)
   if (line == SELECTED[k].row) { memcpy(saved[k], buf, sizeof buf); found[k] = 1; }
 }
 fclose(f);

 unsigned matched = 0;
 for (int k = 0; k < NSEL; k++) {
  if (!found[k]) { printf("row %d (%s): MISSING FROM FIXTURE FILE\n", SELECTED[k].row, SELECTED[k].id); continue; }
  char *col[NCOL], *p = strtok(saved[k], "\t\r\n");
  int n = 0;
  while (p && n < NCOL) { col[n++] = p; p = strtok(NULL, "\t\r\n"); }
  if (n != NCOL || p || strcmp(col[0], SELECTED[k].id)) {
   printf("row %d (%s): FIXTURE ROW FORMAT OR ID MISMATCH\n", SELECTED[k].row, SELECTED[k].id);
   continue;
  }
  si_c03_bytes b[14];
  for (int j = 0; j < 14; j++) b[j] = decode(col[j + 5]);
  si_c05_input in = { b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7], b[8], { b[9], b[10], b[11], b[12], b[13] } };
  si_c05_output o = RUN(in);
  char hex[65] = "-";
  uint8_t d[32];
  if (o.status && si_c03_sha256(o.state, sizeof o.state, d))
   for (int j = 0; j < 32; j++) sprintf(hex + j * 2, "%02x", d[j]);
  int exp_status = atoi(col[1]), exp_elig = atoi(col[2]), exp_seek = atoi(col[3]);
  int ok = o.status == exp_status && o.eligible_after_commit == exp_elig && o.seek == exp_seek && !strcmp(hex, col[4]);
  matched += (unsigned)ok;

  printf("row %d | fixture id: %s\n", SELECTED[k].row, col[0]);
  printf("  action: %s\n", SELECTED[k].description);
  printf("  library result: status=%s (%d) eligible_after_commit=%d seek=%d\n",
         status_name(o.status), o.status, o.eligible_after_commit, o.seek);
  printf("  frozen expected: status=%s (%d) eligible_after_commit=%d seek=%d\n",
         status_name(exp_status), exp_status, exp_elig, exp_seek);
  printf("  candidate state sha256: %s (frozen expected %s)\n", hex, col[4]);
  printf("  %s\n\n", ok ? "MATCH" : "MISMATCH");
  for (int j = 0; j < 14; j++) free((void *)b[j].p);
 }
 printf("%u/%d MATCH\n", matched, NSEL);
 return matched == NSEL ? 0 : 1;
}
