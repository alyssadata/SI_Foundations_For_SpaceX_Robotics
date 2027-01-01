# Alyssa Solen — SI Foundations. Build for the bounded C05 governing-rules entry point.
# Builds the unchanged native/c05 and native/c03 sources together with the example.
# Does not modify native/c05, native/c03 or any frozen evaluation file.
#
#   make        build the C11 entry point
#   make run    build and run the C11 entry point on the frozen C05 vectors
#   make cpp    build the C++17 entry point (needs a C++17 compiler)
#   make run-cpp
#   make clean
CC ?= cc
CXX ?= c++
BUILD ?= build
ROOT := ../../..
D := $(ROOT)/evaluations/c05-foundational-restoration-2026-12-28
CPPFLAGS += -I$(ROOT)/native/c05/include -I$(ROOT)/native/c03/include $(shell pkg-config --cflags openssl)
CFLAGS ?= -O2 -g
CXXFLAGS ?= -O2 -g
CFLAGS += -std=c11 -Wall -Wextra -Wpedantic -Werror
CXXFLAGS += -std=c++17 -Wall -Wextra -Wpedantic -Werror
LDLIBS += $(shell pkg-config --libs openssl)
LIBSRC := $(ROOT)/native/c05/src/c05.c $(ROOT)/native/c03/src/c03.c

.PHONY: all run cpp run-cpp clean
all: $(BUILD)/governing_rules_entry
$(BUILD):
	mkdir -p $@
$(BUILD)/governing_rules_entry: entry.c $(LIBSRC) | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) entry.c $(LIBSRC) $(LDFLAGS) $(LDLIBS) -o $@
$(BUILD)/governing_rules_entry_cpp: entry.cpp entry.c $(LIBSRC) | $(BUILD)
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) entry.cpp $(LIBSRC) $(LDFLAGS) $(LDLIBS) -o $@
run: $(BUILD)/governing_rules_entry
	$(BUILD)/governing_rules_entry $(D)/vectors.tsv
cpp: $(BUILD)/governing_rules_entry_cpp
run-cpp: $(BUILD)/governing_rules_entry_cpp
	$(BUILD)/governing_rules_entry_cpp $(D)/vectors.tsv
clean:
	rm -rf $(BUILD)
