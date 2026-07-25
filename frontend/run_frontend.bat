@echo off
echo ========================================
echo  Enterprise RAG AI Assistant - Frontend
echo ========================================
echo.

cd /d "%~dp0"

if not exist "node_modules" (
    echo Installing dependencies...
    npm install
)

echo.
echo Starting React dev server on http://localhost:3000
echo Press Ctrl+C to stop.
echo.
npm start
