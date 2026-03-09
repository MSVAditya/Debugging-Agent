# Python Sandbox Docker Image for Agentic Debugger
# Provides secure, isolated environment for executing student Python code
# Includes comprehensive library suite for educational assignments

FROM python:3.11-slim

# Set environment variables for Python optimization
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1
ENV PIP_DISABLE_PIP_VERSION_CHECK=1

# Create non-root user for security
RUN groupadd -r sandbox && useradd -r -g sandbox -s /bin/false sandbox

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    gfortran \
    libopenblas-dev \
    liblapack-dev \
    libhdf5-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Create working directory
WORKDIR /sandbox

# Copy requirements and install Python packages
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Create directories for student code and output
RUN mkdir -p /sandbox/code /sandbox/output && \
    chown -R sandbox:sandbox /sandbox

# Set resource limits and security constraints
RUN echo "sandbox soft nproc 50" >> /etc/security/limits.conf && \
    echo "sandbox hard nproc 100" >> /etc/security/limits.conf && \
    echo "sandbox soft nofile 1024" >> /etc/security/limits.conf && \
    echo "sandbox hard nofile 2048" >> /etc/security/limits.conf

# Switch to non-root user
USER sandbox

# Set the default command
CMD ["python3"]