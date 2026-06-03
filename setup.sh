#!/bin/bash
# Meta Scanner - Quick Start Script

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}============================================${NC}"
echo -e "${BLUE}    Meta Scanner - Quick Start Setup${NC}"
echo -e "${BLUE}============================================${NC}\n"

# Check Python
echo -e "${YELLOW}Checking Python installation...${NC}"
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi
python_version=$(python3 --version | awk '{print $2}')
echo -e "${GREEN}✓ Python $python_version found${NC}\n"

# Check Node
echo -e "${YELLOW}Checking Node.js installation...${NC}"
if ! command -v node &> /dev/null; then
    echo "Node.js is not installed. Please install Node.js 14 or higher."
    exit 1
fi
node_version=$(node --version)
echo -e "${GREEN}✓ Node.js $node_version found${NC}\n"

# Backend setup
echo -e "${YELLOW}Setting up Backend...${NC}"
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install -q -r requirements.txt
echo -e "${GREEN}✓ Backend dependencies installed${NC}\n"

cd ..

# Frontend setup
echo -e "${YELLOW}Setting up Frontend...${NC}"
cd frontend

if [ ! -d "node_modules" ]; then
    echo "Installing Node dependencies..."
    npm install -q
fi
echo -e "${GREEN}✓ Frontend dependencies installed${NC}\n"

cd ..

# Create .env if it doesn't exist
if [ ! -f "backend/.env" ]; then
    echo "Creating .env file..."
    cp backend/.env.example backend/.env
    echo -e "${GREEN}✓ .env file created${NC}\n"
fi

echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}  Setup Complete!${NC}"
echo -e "${GREEN}============================================${NC}\n"

echo -e "${BLUE}To start the application:${NC}\n"
echo "Terminal 1 (Backend):"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python app.py\n"

echo "Terminal 2 (Frontend):"
echo "  cd frontend"
echo "  npm start\n"

echo -e "${BLUE}Then open: http://localhost:3000${NC}\n"
