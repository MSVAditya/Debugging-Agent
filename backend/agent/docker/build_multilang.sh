#!/bin/bash
# Multi-Language Docker Image Build Script
# Builds secure sandbox images for Java and C/C++

set -e

echo "🏗️  Building Multi-Language Docker Sandbox Images"
echo "================================================"

# Check if Docker is available
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed or not in PATH"
    exit 1
fi

# Check if running in docker group context
if ! docker ps &> /dev/null; then
    echo "⚠️  Docker permission issue. Run with: sg docker -c './build_multilang.sh'"
    exit 1
fi

# Build Java sandbox image
echo ""
echo "📦 Building Java Sandbox Image..."
echo "================================="
cd "$(dirname "$0")/java"
docker build -t agentic-debugger-java-sandbox:latest . || {
    echo "❌ Failed to build Java sandbox image"
    exit 1
}
echo "✅ Java sandbox image built successfully"

# Build C/C++ sandbox image  
echo ""
echo "🔧 Building C/C++ Sandbox Image..."
echo "=================================="
cd "../cpp"
docker build -t agentic-debugger-cpp-sandbox:latest . || {
    echo "❌ Failed to build C/C++ sandbox image"
    exit 1
}
echo "✅ C/C++ sandbox image built successfully"

# Display image information
echo ""
echo "📊 Docker Images Summary"
echo "========================"
docker images | grep "agentic-debugger.*sandbox" | while read -r line; do
    echo "✅ $line"
done

echo ""
echo "🎉 All multi-language sandbox images built successfully!"
echo ""
echo "Available Languages:"
echo "  🐍 Python  - agentic-debugger-python-sandbox:latest"  
echo "  ☕ Java    - agentic-debugger-java-sandbox:latest"
echo "  🔧 C/C++   - agentic-debugger-cpp-sandbox:latest"
echo ""
echo "Next steps:"
echo "1. Test the images: ./test_multilang.sh"
echo "2. Update the sandbox service for multi-language support"