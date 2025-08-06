#!/bin/bash

echo "🚀 Setting up Snapzy - Instagram Clone"
echo "======================================"

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ and try again."
    exit 1
fi

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo "❌ npm is not installed. Please install npm and try again."
    exit 1
fi

echo "✅ Node.js and npm found"

# Create environment files
echo "📝 Creating environment files..."

# Frontend .env
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Frontend .env created"
else
    echo "⚠️  Frontend .env already exists"
fi

# Backend .env
if [ ! -f backend/.env ]; then
    cp backend/.env.example backend/.env
    echo "✅ Backend .env created"
else
    echo "⚠️  Backend .env already exists"
fi

# Install frontend dependencies
echo "📦 Installing frontend dependencies..."
npm install

# Install backend dependencies
echo "📦 Installing backend dependencies..."
cd backend
npm install
cd ..

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "Next steps:"
echo "1. Configure your environment variables:"
echo "   - Edit .env for frontend settings"
echo "   - Edit backend/.env for backend settings"
echo "   - Set up MongoDB database"
echo "   - Set up Cloudinary account for image uploads"
echo ""
echo "2. Start the development servers:"
echo "   Terminal 1: cd backend && npm run dev"
echo "   Terminal 2: npm run dev"
echo ""
echo "3. Open http://localhost:5173 in your browser"
echo ""
echo "📚 Check README.md for detailed configuration instructions"
echo ""
echo "Happy coding! 🚀"