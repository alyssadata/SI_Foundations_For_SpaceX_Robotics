CC ?= cc
CXX ?= c++
PKG_CONFIG ?= pkg-config
BUILD ?= build
CPPFLAGS += -Iinclude $(shell $(PKG_CONFIG) --cflags openssl)
CFLAGS += -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror
CXXFLAGS += -std=c++17 -O2 -Wall -Wextra -Wpedantic -Werror
LDLIBS += $(shell $(PKG_CONFIG) --libs openssl)
.PHONY: all clean
all: $(BUILD)/c01_c $(BUILD)/c01_cpp
$(BUILD):
	mkdir -p $@
$(BUILD)/c01.o: src/c01.c include/si_foundations/c01.h | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@
$(BUILD)/c01_c: tests/driver.c $(BUILD)/c01.o
	$(CC) $(CPPFLAGS) $(CFLAGS) $^ $(LDFLAGS) $(LDLIBS) -o $@
$(BUILD)/c01_cpp: tests/driver.cpp $(BUILD)/c01.o include/si_foundations/c01.hpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) tests/driver.cpp $(BUILD)/c01.o $(LDFLAGS) $(LDLIBS) -o $@
clean:
	rm -rf $(BUILD)
