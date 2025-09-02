#!/bin/bash

echo "🎙️ Starting Fible.ai (Llama Edition)"
echo "===================================="

# Check if setup was run
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Activate virtual environment
source venv/scripts/activate

# Check Ollama
if ! curl -s http://localhost:11434/api/tags &> /dev/null; then
    echo "❌ Ollama is not running. Please start Ollama first:"
    echo "   Run: ollama serve"
    exit 1
fi

echo "✅ Ollama is available"

# Start backend
echo "🚀 Starting FastAPI backend..."
python -m fible_ai.main &
BACKEND_PID=$!

# Wait for backend
sleep 3

# Start UI
# echo "🚀 Starting Streamlit UI..."
# streamlit run fible_ai/ui/streamlit_app.py --server.port 8501 &
# UI_PID=$!

echo ""
echo "✅ Fible.ai is now running!"
echo "   🌐 UI: http://localhost:8501"
echo "   📚 API: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for interrupt
trap 'echo "Stopping services..."; kill $BACKEND_PID $UI_PID; exit' INT
wait
