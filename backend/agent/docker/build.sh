#!/bin/bash
# Build script for Python sandbox Docker image
# Used by Agentic Debugger for secure code execution

set -e

# Configuration
IMAGE_NAME="agentic-debugger-python-sandbox"
IMAGE_TAG="latest"
BUILD_CONTEXT="./docker/python"

echo "🔨 Building Python Sandbox Docker Image..."
echo "Image: ${IMAGE_NAME}:${IMAGE_TAG}"
echo "Context: ${BUILD_CONTEXT}"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker and try again."
    exit 1
fi

# Navigate to the correct directory
cd "$(dirname "$0")"

# Build the Docker image
echo "📦 Building Docker image..."
docker build \
    --tag "${IMAGE_NAME}:${IMAGE_TAG}" \
    --file "${BUILD_CONTEXT}/Dockerfile" \
    "${BUILD_CONTEXT}"

# Verify the image was built successfully
if docker images "${IMAGE_NAME}:${IMAGE_TAG}" --format "table {{.Repository}}:{{.Tag}}\t{{.Size}}\t{{.CreatedAt}}" | grep -q "${IMAGE_NAME}"; then
    echo "✅ Successfully built ${IMAGE_NAME}:${IMAGE_TAG}"
    
    # Display image information
    echo ""
    echo "📊 Image Information:"
    docker images "${IMAGE_NAME}:${IMAGE_TAG}" --format "table {{.Repository}}:{{.Tag}}\t{{.Size}}\t{{.CreatedAt}}"
    
    # Test basic functionality
    echo ""
    echo "🧪 Testing basic Python functionality..."
    if docker run --rm "${IMAGE_NAME}:${IMAGE_TAG}" python3 -c "import sys; print(f'Python {sys.version}')"; then
        echo "✅ Python test passed"
    else
        echo "❌ Python test failed"
        exit 1
    fi
    
    # Test key libraries
    echo ""
    echo "🔍 Testing key library imports..."
    LIBRARIES=("numpy" "pandas" "matplotlib" "requests" "scipy" "sklearn" "networkx")
    
    for lib in "${LIBRARIES[@]}"; do
        if docker run --rm "${IMAGE_NAME}:${IMAGE_TAG}" python3 -c "import ${lib}; print(f'✅ ${lib} imported successfully')"; then
            echo "✅ ${lib} - OK"
        else
            echo "❌ ${lib} - FAILED"
        fi
    done
    
    echo ""
    echo "🎉 Build completed successfully!"
    echo "Image ready for use: ${IMAGE_NAME}:${IMAGE_TAG}"
    
else
    echo "❌ Failed to build Docker image"
    exit 1
fi