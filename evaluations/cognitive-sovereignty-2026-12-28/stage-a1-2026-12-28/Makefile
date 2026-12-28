CC ?= cc
CXX ?= c++
CFLAGS := -std=c11 -O2 -Wall -Wextra -Werror -Wpedantic
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra -Werror -Wpedantic
LDLIBS := -lcrypto
all: cs_c cs_cpp
gateway.o: gateway.c gateway.h
	$(CC) $(CFLAGS) -c gateway.c -o $@
cs_c: main.c gateway.o
	$(CC) $(CFLAGS) main.c gateway.o $(LDLIBS) -o $@
cs_cpp: main.cpp gateway.o
	$(CXX) $(CXXFLAGS) main.cpp gateway.o $(LDLIBS) -o $@
clean:
	rm -f gateway.o cs_c cs_cpp
