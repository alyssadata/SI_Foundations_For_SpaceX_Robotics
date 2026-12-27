CC ?= cc
CXX ?= c++
CPPFLAGS += -Iinclude
CFLAGS += -std=c11 -Wall -Wextra -Werror -O2
CXXFLAGS += -std=c++17 -Wall -Wextra -Werror -O2
LDLIBS += -lcrypto
BUILD ?= build
all: $(BUILD)/c04_c $(BUILD)/c04_cpp
$(BUILD):
	mkdir -p $@
$(BUILD)/c04.o: src/c04.c include/si_foundations/c04.h | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@
$(BUILD)/libsi_c04.a: $(BUILD)/c04.o
	ar rcs $@ $<
$(BUILD)/c04_c: tests/driver.c tests/driver_common.h $(BUILD)/libsi_c04.a
	$(CC) $(CPPFLAGS) $(CFLAGS) $< $(BUILD)/libsi_c04.a $(LDLIBS) -o $@
$(BUILD)/c04_cpp: tests/driver.cpp tests/driver_common.h $(BUILD)/libsi_c04.a
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) $< $(BUILD)/libsi_c04.a $(LDLIBS) -o $@
clean:
	rm -rf $(BUILD)
.PHONY: all clean
