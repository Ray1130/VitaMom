#!/usr/bin/env bash

# MOMCARE Development Setup Script
# Initializes the project with all necessary components

set -e

echo "🚀 MOMCARE Project Setup"
echo "========================"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "\n${YELLOW}📋 Checking prerequisites...${NC}"

if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker not found. Please install Docker.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker found${NC}"

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose not found. Please install Docker Compose.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker Compose found${NC}"

# Create necessary directories
echo -e "\n${YELLOW}📁 Creating directories...${NC}"
mkdir -p data logs ai/models backend/logs frontend/public

# Set up environment files
echo -e "\n${YELLOW}⚙️ Setting up environment...${NC}"

if [ ! -f .env ]; then
    cat > .env << EOF
# Database
DATABASE_URL=postgresql://momcare:momcare123@postgres:5432/momcare
POSTGRES_USER=momcare
POSTGRES_PASSWORD=momcare123
POSTGRES_DB=momcare

# API
API_HOST=0.0.0.0
API_PORT=8000

# Frontend
REACT_APP_API_URL=http://localhost:8000

# Environment
ENVIRONMENT=development
DEBUG=true
EOF
    echo -e "${GREEN}✓ .env file created${NC}"
else
    echo -e "${YELLOW}⚠ .env file already exists${NC}"
fi

# Start services
echo -e "\n${YELLOW}🐳 Starting Docker services...${NC}"
docker-compose down -v 2>/dev/null || true
docker-compose up -d

echo -e "\n${YELLOW}⏳ Waiting for services to be ready...${NC}"
sleep 10

# Check if services are running
echo -e "\n${YELLOW}🔍 Verifying services...${NC}"

if docker ps | grep -q "momcare-postgres"; then
    echo -e "${GREEN}✓ PostgreSQL is running${NC}"
else
    echo -e "${RED}❌ PostgreSQL failed to start${NC}"
fi

if docker ps | grep -q "momcare-backend"; then
    echo -e "${GREEN}✓ Backend API is running${NC}"
else
    echo -e "${RED}❌ Backend API failed to start${NC}"
fi

if docker ps | grep -q "momcare-frontend"; then
    echo -e "${GREEN}✓ React Frontend is running${NC}"
else
    echo -e "${RED}❌ React Frontend failed to start${NC}"
fi

# Print URLs
echo -e "\n${GREEN}✨ Setup complete!${NC}"
echo -e "\n${YELLOW}📍 Service URLs:${NC}"
echo -e "  ${GREEN}Frontend:${NC}    http://localhost:3000"
echo -e "  ${GREEN}Backend API:${NC}  http://localhost:8000"
echo -e "  ${GREEN}API Docs:${NC}     http://localhost:8000/docs"
echo -e "  ${GREEN}Database:${NC}     localhost:5432"

echo -e "\n${YELLOW}📚 Next steps:${NC}"
echo -e "  1. Open http://localhost:3000 in your browser"
echo -e "  2. Register a pregnant mother"
echo -e "  3. View the CHW dashboard"

echo -e "\n${YELLOW}📖 Documentation:${NC}"
echo -e "  Backend API Docs: http://localhost:8000/docs"
echo -e "  README: ./README.md"

echo -e "\n${YELLOW}🛑 To stop services:${NC}"
echo -e "  docker-compose down"
