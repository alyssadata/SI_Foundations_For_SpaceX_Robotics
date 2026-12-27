CC ?= cc
CXX ?= c++
AR ?= ar
BUILD ?= build
CPPFLAGS += -Iinclude
CFLAGS ?= -O2 -g
CXXFLAGS ?= -O2 -g
CFLAGS += -std=c11 -Wall -Wextra -Wpedantic -Werror -fPIC
CXXFLAGS += -std=c++17 -Wall -Wextra -Wpedantic -Werror
OBJS = $(BUILD)/assessment.o
LEGACY_OBJ = $(BUILD)/legacy_verdict.o
LEGACY_SHARED = $(BUILD)/libsi_legacy_test.so
LIB = $(BUILD)/libsi_foundations.a
SHARED = $(BUILD)/libsi_foundations.so

.PHONY: all test parity clean
all: $(LIB) $(SHARED) $(BUILD)/example
$(BUILD):
	mkdir -p $@
$(BUILD)/%.o: src/%.c | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@
$(BUILD)/assessment.o: include/si_foundations/assessment.h
$(BUILD)/legacy_verdict.o: include/si_foundations/legacy_verdict.h
$(LIB): $(OBJS)
	$(AR) rcs $@ $^
$(SHARED): $(OBJS)
	$(CC) $(LDFLAGS) -shared -o $@ $^ $(LDLIBS)
$(LEGACY_SHARED): $(LEGACY_OBJ)
	$(CC) $(LDFLAGS) -shared -o $@ $^ $(LDLIBS)
$(BUILD)/test_c: tests/test_assessment.c $(LIB) $(LEGACY_OBJ)
	$(CC) $(CPPFLAGS) $(CFLAGS) $< $(LIB) $(LEGACY_OBJ) $(LDFLAGS) $(LDLIBS) -o $@
$(BUILD)/test_cpp: tests/test_assessment_cpp.cpp $(LIB) include/si_foundations/assessment.hpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) $< $(LIB) $(LDFLAGS) $(LDLIBS) -o $@
$(BUILD)/example: examples/assessment.cpp $(LIB) include/si_foundations/assessment.hpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) $< $(LIB) $(LDFLAGS) $(LDLIBS) -o $@
test: all $(BUILD)/test_c $(BUILD)/test_cpp
	$(BUILD)/test_c
	$(BUILD)/test_cpp
	$(BUILD)/example
parity: $(LEGACY_SHARED)
	python3 tests/test_legacy_parity.py $(LEGACY_SHARED)
clean:
	rm -rf $(BUILD)
