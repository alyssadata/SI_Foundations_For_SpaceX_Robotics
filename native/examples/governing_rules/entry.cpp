// SI Foundations — bounded C05 governing-rules entry-point example (C++17).
// Author: Alyssa Solen. Source-line and authorship: see README.md in this directory.
//
// Same example as entry.c, calling the existing C++17 facade
// si_foundations::prepare_c05, which wraps the same unchanged C05 C11 engine.
// Not compiled on the preparation host (no C++ compiler was available there).
#include "si_foundations/c05.hpp"
#define ENTRY_LABEL "C++17 entry.cpp calling si_foundations::prepare_c05"
#define RUN(i) si_foundations::prepare_c05(i)
#include "entry.c"
