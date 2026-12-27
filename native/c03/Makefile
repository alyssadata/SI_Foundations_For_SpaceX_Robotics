CC ?= cc
CXX ?= c++
AR ?= ar
BUILD ?= build
CPPFLAGS += -Iinclude $(shell pkg-config --cflags openssl)
CFLAGS += -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror
CXXFLAGS += -std=c++17 -O2 -Wall -Wextra -Wpedantic -Werror
LDLIBS += $(shell pkg-config --libs openssl)
.PHONY: all clean
all: $(BUILD)/libsi_c03.a $(BUILD)/c03_c $(BUILD)/c03_cpp
$(BUILD):
	mkdir -p $@
$(BUILD)/c03.o: src/c03.c include/si_foundations/c03.h | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@
$(BUILD)/libsi_c03.a: $(BUILD)/c03.o
	$(AR) rcs $@ $^
$(BUILD)/c03_c: tests/driver.c tests/driver_common.h $(BUILD)/libsi_c03.a
	$(CC) $(CPPFLAGS) $(CFLAGS) tests/driver.c $(BUILD)/libsi_c03.a $(LDFLAGS) $(LDLIBS) -o $@
$(BUILD)/c03_cpp: tests/driver.cpp tests/driver_common.h $(BUILD)/libsi_c03.a include/si_foundations/c03.hpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) tests/driver.cpp $(BUILD)/libsi_c03.a $(LDFLAGS) $(LDLIBS) -o $@
clean:
	rm -rf $(BUILD)
