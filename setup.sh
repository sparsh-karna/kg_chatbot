#!/bin/bash

# Personal Assistant Setup Script

echo "🚀 Setting up Personal Assistant with Knowledge Graph..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create environment file for backend
echo "📝 Creating backend environment file..."
if [ ! -f backend/.env ]; then
    cp backend/.env.example backend/.env
    echo "✅ Backend .env file created"
else
    echo "ℹ️  Backend .env file already exists"
fi

# Start all services
echo "🐳 Starting all services with Docker Compose..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check environment variables
echo "🔑 Checking Google API Key configuration..."
if [ ! -f "backend/.env" ] || ! grep -q "GOOGLE_API_KEY=" backend/.env || grep -q "GOOGLE_API_KEY=$" backend/.env; then
    echo "⚠️  Google API Key not found or empty!"
    echo "   Please edit backend/.env and add your GOOGLE_API_KEY"
    echo "   Get your free API key from: https://makersuite.google.com/app/apikey"
    read -p "Press enter when you've added your API key..."
fi

# Also create root .env for docker-compose
if [ ! -f ".env" ]; then
    echo "GOOGLE_API_KEY=" > .env
    echo "⚠️  Please edit .env in the root directory and add your GOOGLE_API_KEY"
    read -p "Press enter when you've added your API key to .env..."
fi

# Check if Neo4j is ready
echo "🗄️  Checking Neo4j service..."
NEO4J_READY=false
for i in {1..30}; do
    if curl -s http://localhost:7474 > /dev/null 2>&1; then
        NEO4J_READY=true
        break
    fi
    echo "   Waiting for Neo4j... ($i/30)"
    sleep 2
done

if [ "$NEO4J_READY" = true ]; then
    echo "✅ Neo4j is ready"
else
    echo "❌ Neo4j service failed to start"
fi

# Check if Backend is ready
echo "🔧 Checking Backend service..."
BACKEND_READY=false
for i in {1..30}; do
    if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
        BACKEND_READY=true
        break
    fi
    echo "   Waiting for Backend... ($i/30)"
    sleep 2
done

if [ "$BACKEND_READY" = true ]; then
    echo "✅ Backend is ready"
    
    # Initialize knowledge graph schema
    echo "🧠 Initializing knowledge graph schema..."
    curl -X POST http://localhost:8000/api/v1/knowledge/initialize
    echo ""
    echo "✅ Knowledge graph schema initialized"
else
    echo "❌ Backend service failed to start"
fi

# Check if Frontend is ready
echo "🎨 Checking Frontend service..."
FRONTEND_READY=false
for i in {1..30}; do
    if curl -s http://localhost:3000 > /dev/null 2>&1; then
        FRONTEND_READY=true
        break
    fi
    echo "   Waiting for Frontend... ($i/30)"
    sleep 2
done

if [ "$FRONTEND_READY" = true ]; then
    echo "✅ Frontend is ready"
else
    echo "❌ Frontend service failed to start"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📋 Service URLs:"
echo "   Frontend:    http://localhost:3000"
echo "   Backend API: http://localhost:8000"
echo "   API Docs:    http://localhost:8000/docs"
echo "   Neo4j:       http://localhost:7474 (user: neo4j, pass: password)"
echo ""
echo "💡 Try asking the assistant: 'Hi, I'm [Your Name]. I work at [Company] and love [hobby].'"
echo ""
echo "🛠️  To stop all services: docker-compose down"
echo "📊 To view logs: docker-compose logs -f"