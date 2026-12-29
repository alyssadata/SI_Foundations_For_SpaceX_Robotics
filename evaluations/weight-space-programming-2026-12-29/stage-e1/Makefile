CC ?= cc
CXX ?= c++
CFLAGS := -std=c11 -Wall -Wextra -Werror -Wpedantic -O2
CXXFLAGS := -std=c++17 -Wall -Wextra -Werror -Wpedantic -O2
all: wsp_c wsp_cpp actor filter.bpf
model.o: model.c model.h
	$(CC) $(CFLAGS) -c model.c -o model.o
wsp_c: main.c model.o
	$(CC) $(CFLAGS) main.c model.o -lcrypto -o wsp_c
wsp_cpp: main.cpp model.o
	$(CXX) $(CXXFLAGS) main.cpp model.o -lcrypto -o wsp_cpp
actor: actor.c
	$(CC) $(CFLAGS) -D_GNU_SOURCE -static actor.c -o actor
filter_gen: filter_gen.c
	$(CC) $(CFLAGS) filter_gen.c -o filter_gen
filter.bpf: filter_gen
	./filter_gen > filter.bpf
clean:
	rm -f wsp_c wsp_cpp actor filter_gen filter.bpf model.o
