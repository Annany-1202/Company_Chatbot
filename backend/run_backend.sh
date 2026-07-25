#!/bin/bash
echo "========================================"
echo " Enterprise RAG AI Assistant - Backend"
echo "========================================"
echo

cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

echo
echo "Starting FastAPI server on http://localhost:8000"
echo "Press Ctrl+C to stop."
echo
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
