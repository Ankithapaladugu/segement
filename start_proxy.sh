#!/bin/bash

echo "🚢 Starting Cruise Ship Proxy System"
echo "=================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Build and start services
echo "🔨 Building and starting services..."
docker-compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if services are running
if docker-compose ps | grep -q "Up"; then
    echo "✅ Services are running!"
    echo ""
    echo "🌐 Ship Proxy is available at: http://localhost:8080"
    echo "🌐 Offshore Proxy is available at: localhost:9999"
    echo ""
    echo "🧪 Test the proxy with:"
    echo "   curl -x http://localhost:8080 http://httpforever.com/"
    echo ""
    echo "📊 Run the test suite with:"
    echo "   python test_proxy.py"
    echo ""
    echo "📋 View logs with:"
    echo "   docker-compose logs -f"
    echo ""
    echo "🛑 Stop services with:"
    echo "   docker-compose down"
else
    echo "❌ Failed to start services. Check logs with: docker-compose logs"
    exit 1
fi

