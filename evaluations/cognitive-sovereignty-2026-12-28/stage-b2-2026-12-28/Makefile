CC ?= cc
CXX ?= c++
CFLAGS := -std=c11 -O2 -Wall -Wextra -Werror -Wpedantic
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra -Werror -Wpedantic
LDLIBS := -lcrypto
all: cs_c cs_cpp
b1.o: b1.c b1.h gateway.c gateway.h vault.h
	$(CC) $(CFLAGS) -c b1.c -o $@
vault.o: vault.c vault.h
	$(CC) $(CFLAGS) -c vault.c -o $@
cs_c: main.c b1.o vault.o
	$(CC) $(CFLAGS) main.c b1.o vault.o $(LDLIBS) -o $@
cs_cpp: main.cpp b1.o vault.o
	$(CXX) $(CXXFLAGS) main.cpp b1.o vault.o $(LDLIBS) -o $@
clean:
	rm -f *.o cs_c cs_cpp
requester: requester.c
	$(CC) $(CFLAGS) -static requester.c -o requester
filter_gen: filter_gen.c
	$(CC) $(CFLAGS) filter_gen.c -o filter_gen
filter.bpf: filter_gen
	./filter_gen > filter.bpf
sandbox: requester filter.bpf
