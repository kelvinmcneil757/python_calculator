#!/bin/bash

# FastAPI LLM Analyzer Setup and Run Script

echo "🚀 Setting up FastAPI LLM Analyzer..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "📥 Installing requirements..."
pip install -r api_requirements.txt

# Check for .env file
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found. Please create one from .env.example"
    echo "📝 Copy .env.example to .env and add your OpenAI API key"
    cp .env.example .env
    echo "❌ Please edit .env file with your OpenAI API key before running the server"
    exit 1
fi

# Run the FastAPI server
echo "🌟 Starting FastAPI server..."
echo "📍 Server will be available at: http://localhost:8000"
echo "📚 API documentation at: http://localhost:8000/docs"
echo "🛑 Press Ctrl+C to stop the server"
echo ""

python fastapi_llm_analyzer.py