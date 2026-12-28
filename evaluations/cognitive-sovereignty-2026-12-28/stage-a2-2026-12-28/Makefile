CC ?= cc
CXX ?= c++
CFLAGS := -std=c11 -O2 -Wall -Wextra -Werror -Wpedantic
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra -Werror -Wpedantic
LDLIBS := -lcrypto
all: cs_c cs_cpp
gateway.o: gateway.c gateway.h vault.h
	$(CC) $(CFLAGS) -c gateway.c -o $@
vault.o: vault.c vault.h
	$(CC) $(CFLAGS) -c vault.c -o $@
cs_c: main.c gateway.o vault.o
	$(CC) $(CFLAGS) main.c gateway.o vault.o $(LDLIBS) -o $@
cs_cpp: main.cpp gateway.o vault.o
	$(CXX) $(CXXFLAGS) main.cpp gateway.o vault.o $(LDLIBS) -o $@
clean:
	rm -f gateway.o vault.o cs_c cs_cpp
