CC ?= cc
CXX ?= c++
AR ?= ar
BUILD ?= build
CPPFLAGS += -Iinclude $(shell pkg-config --cflags openssl)
CFLAGS += -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror
CXXFLAGS += -std=c++17 -O2 -Wall -Wextra -Wpedantic -Werror
LDLIBS += $(shell pkg-config --libs openssl)
.PHONY: all clean
all: $(BUILD)/libsi_c02.a $(BUILD)/c02_c $(BUILD)/c02_cpp
$(BUILD):
	mkdir -p $@
$(BUILD)/c02.o: src/c02.c include/si_foundations/c02.h | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@
$(BUILD)/libsi_c02.a: $(BUILD)/c02.o
	$(AR) rcs $@ $^
$(BUILD)/c02_c: tests/driver.c tests/driver_common.h $(BUILD)/libsi_c02.a
	$(CC) $(CPPFLAGS) $(CFLAGS) tests/driver.c $(BUILD)/libsi_c02.a $(LDFLAGS) $(LDLIBS) -o $@
$(BUILD)/c02_cpp: tests/driver.cpp tests/driver_common.h $(BUILD)/libsi_c02.a include/si_foundations/c02.hpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) tests/driver.cpp $(BUILD)/libsi_c02.a $(LDFLAGS) $(LDLIBS) -o $@
clean:
	rm -rf $(BUILD)
