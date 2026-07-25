#!/bin/bash
echo "========================================"
echo " Enterprise RAG AI Assistant - Frontend"
echo "========================================"
echo

cd "$(dirname "$0")"

if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
fi

echo
echo "Starting React dev server on http://localhost:3000"
echo "Press Ctrl+C to stop."
echo
npm start
