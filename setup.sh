#!/bin/bash

echo "🎙️ Setting up Fible.ai (Llama Edition)"
echo "======================================"

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama is not installed. Please install Ollama first:"
    echo "   Visit: https://ollama.ai/"
    exit 1
fi

echo "✅ Ollama found"

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags &> /dev/null; then
    echo "❌ Ollama is not running. Please start Ollama:"
    echo "   Run: ollama serve"
    exit 1
fi

echo "✅ Ollama is running"

# Pull default model if not exists
echo "📥 Checking for Llama model..."
if ! ollama list | grep -q "llama3.2:3b"; then
    echo "📥 Downloading llama3.2:3b model..."
    ollama pull llama3.2:3b
else
    echo "✅ Llama model already available"
fi

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Copy environment file
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 To start Fible.ai:"
echo "   1. Start the backend: python -m fible_ai.main"
echo "   2. Start the UI: streamlit run fible_ai/ui/streamlit_app.py --server.port 8501"
echo ""
echo "🌐 Access URLs:"
echo "   - UI: http://localhost:8501"
echo "   - API: http://localhost:8000/docs"
