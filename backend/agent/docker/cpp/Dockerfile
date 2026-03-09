# Multi-Language Docker Sandbox - C/C++ Support
# Secure C/C++ compilation and execution environment
# Based on Ubuntu with GCC, Make, and development tools

FROM ubuntu:22.04

# Prevent interactive prompts during installation
ENV DEBIAN_FRONTEND=noninteractive

# Update system and install C/C++ development tools
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    clang \
    make \
    cmake \
    gdb \
    valgrind \
    build-essential \
    libc6-dev \
    linux-libc-dev \
    manpages-dev \
    curl \
    wget \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install common C/C++ libraries for educational use
RUN apt-get update && apt-get install -y \
    libcunit1-dev \
    libgtest-dev \
    libboost-all-dev \
    libeigen3-dev \
    pkg-config \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Build and install Google Test
RUN cd /usr/src/gtest && \
    cmake . && \
    make && \
    cp lib/libgtest*.a /usr/lib/ && \
    mkdir -p /usr/local/include/gtest && \
    cp -r include/gtest /usr/local/include/

# Create non-root sandbox user for security
RUN groupadd -r sandbox && useradd -r -g sandbox -u 999 sandbox

# Create secure working directories
RUN mkdir -p /sandbox/code /sandbox/output /sandbox/tmp /sandbox/bin && \
    chown -R sandbox:sandbox /sandbox && \
    chmod 755 /sandbox

# Set up secure compilation environment
RUN mkdir -p /sandbox/include /sandbox/lib && \
    chown -R sandbox:sandbox /sandbox/include /sandbox/lib

# Configure compiler security settings
ENV CC="gcc"
ENV CXX="g++"
ENV CFLAGS="-Wall -Wextra -O2 -fstack-protector-strong -D_FORTIFY_SOURCE=2"
ENV CXXFLAGS="-Wall -Wextra -O2 -fstack-protector-strong -D_FORTIFY_SOURCE=2 -std=c++17"
ENV LDFLAGS="-Wl,-z,relro,-z,now"

# Limit resource usage for compilation
ENV MAKEFLAGS="-j2"

# Switch to sandbox user
USER sandbox
WORKDIR /sandbox

# Create common header template for students
RUN mkdir -p /sandbox/templates

# Create C template
RUN cat > /sandbox/templates/template.c << 'EOF'
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main() {
    printf("Hello, C World!\n");
    return 0;
}
EOF

# Create C++ template
RUN cat > /sandbox/templates/template.cpp << 'EOF'
#include <iostream>
#include <vector>
#include <string>

int main() {
    std::cout << "Hello, C++ World!" << std::endl;
    return 0;
}
EOF

# Create Makefile template
RUN cat > /sandbox/templates/Makefile << 'EOF'
CC=gcc
CXX=g++
CFLAGS=-Wall -Wextra -O2 -std=c11
CXXFLAGS=-Wall -Wextra -O2 -std=c++17

# Default target
all: program

# C compilation
%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

# C++ compilation  
%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

# Linking
program: main.o
	$(CC) $^ -o $@

clean:
	rm -f *.o program

.PHONY: all clean
EOF

# Default command
CMD ["/bin/bash"]

# Security labels
LABEL security.sandbox="cpp" \
      security.user="sandbox" \
      security.network="none" \
      security.filesystem="restricted" \
      security.compiler="gcc"