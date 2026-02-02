#!/bin/bash
# Quick Setup Script for Podcast Creator

set -e

echo "🎙️  Podcast Creator with RAG - Quick Setup"
echo "=========================================="

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Please install Docker."
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3."
    exit 1
fi

echo "✅ Prerequisites OK"

# Setup environment
echo ""
echo "⚙️  Setting up environment..."

if [ ! -f .env ]; then
    echo "Creating .env from template..."
    cp .env.example .env
    echo "⚠️  IMPORTANT: Edit .env and add your HUGGINGFACE_TOKEN"
    echo "   nano .env  (or use your preferred editor)"
    exit 0
else
    echo "✅ .env file exists"
fi

# Build Docker image
echo ""
echo "🐳 Building Docker image..."
docker build -t podcast-creator:latest .

# Start with docker-compose
echo ""
echo "🚀 Starting application with docker-compose..."
docker-compose up --build

echo ""
echo "✅ Setup complete!"
echo "📡 API available at: http://localhost:8000"
echo "📖 Docs at: http://localhost:8000/docs"
