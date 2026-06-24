# Multi-Language Docker Sandbox - Java Support
# Secure Java execution environment with OpenJDK and security controls
# Based on Ubuntu with same security standards as Python sandbox

FROM ubuntu:22.04

# Prevent interactive prompts during installation
ENV DEBIAN_FRONTEND=noninteractive

# Update system and install Java development kit
RUN apt-get update && apt-get install -y \
    openjdk-17-jdk \
    openjdk-17-jre \
    maven \
    gradle \
    curl \
    wget \
    unzip \
    git \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set JAVA_HOME
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="$JAVA_HOME/bin:$PATH"

# Create non-root sandbox user for security
RUN groupadd -r sandbox && useradd -r -g sandbox -u 999 sandbox

# Create secure working directories
RUN mkdir -p /sandbox/code /sandbox/output /sandbox/tmp && \
    chown -R sandbox:sandbox /sandbox && \
    chmod 755 /sandbox

# Install popular Java libraries for educational use
RUN mkdir -p /sandbox/libs

# Create placeholder for libraries (can be added later via Maven/Gradle)
WORKDIR /sandbox/libs
RUN echo "# Java libraries will be installed here" > README.txt

# Set proper permissions for libraries directory
RUN chown -R sandbox:sandbox /sandbox/libs

# Configure Java security policy for sandboxing
RUN mkdir -p /etc/java-security

# Create Java security policy file
RUN cat > /etc/java-security/sandbox.policy << 'EOF'
// Restricted Java Security Policy for Educational Sandbox
grant {
    // Allow basic Java operations
    permission java.lang.RuntimePermission "accessDeclaredMembers";
    permission java.lang.RuntimePermission "createClassLoader";
    permission java.lang.RuntimePermission "getClassLoader";
    
    // File permissions - restricted to sandbox directory
    permission java.io.FilePermission "/sandbox/code/*", "read,write,delete";
    permission java.io.FilePermission "/sandbox/output/*", "read,write,delete";
    permission java.io.FilePermission "/sandbox/tmp/*", "read,write,delete";
    
    // System properties - limited access
    permission java.util.PropertyPermission "java.version", "read";
    permission java.util.PropertyPermission "java.vendor", "read";
    permission java.util.PropertyPermission "os.name", "read";
    permission java.util.PropertyPermission "user.name", "read";
    
    // Reflection permissions for libraries
    permission java.lang.reflect.ReflectPermission "suppressAccessChecks";
};
EOF

# Switch to sandbox user
USER sandbox
WORKDIR /sandbox

# Set environment variables for sandbox
ENV CLASSPATH="/sandbox/libs/*:."
ENV JAVA_OPTS="-Xmx256m -Xms64m -XX:MaxMetaspaceSize=128m"
ENV JAVA_SECURITY_POLICY="/etc/java-security/sandbox.policy"

# Default command
CMD ["/bin/bash"]

# Security labels
LABEL security.sandbox="java" \
      security.user="sandbox" \
      security.network="none" \
      security.filesystem="restricted"