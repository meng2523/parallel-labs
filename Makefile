# Makefile -- сборка всех программ проекта (Linux / MinGW / WSL).
CXX      ?= g++
CXXFLAGS ?= -std=c++17 -O3 -Wall -Wextra
PTHREAD  := -pthread
OPENMP   := -fopenmp

BIN := bin

all: $(BIN)/lab1_pthread $(BIN)/lab1_stdthread $(BIN)/lab1_omp \
     $(BIN)/lab2_pthread $(BIN)/lab2_omp

$(BIN):
	mkdir -p $(BIN)

$(BIN)/lab1_pthread: lab1/src/lab1_pthread.cpp | $(BIN)
	$(CXX) $(CXXFLAGS) $(PTHREAD) $< -o $@

$(BIN)/lab1_stdthread: lab1/src/lab1_stdthread.cpp | $(BIN)
	$(CXX) $(CXXFLAGS) $(PTHREAD) $< -o $@

$(BIN)/lab1_omp: lab1/src/lab1_omp.cpp | $(BIN)
	$(CXX) $(CXXFLAGS) $(OPENMP) $< -o $@

$(BIN)/lab2_pthread: lab2/src/lab2_pthread.cpp | $(BIN)
	$(CXX) $(CXXFLAGS) $(PTHREAD) $< -o $@

$(BIN)/lab2_omp: lab2/src/lab2_omp.cpp | $(BIN)
	$(CXX) $(CXXFLAGS) $(OPENMP) $< -o $@

clean:
	rm -rf $(BIN)

.PHONY: all clean
