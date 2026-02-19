#!/bin/bash

# Jarvis Assistant - Run Script

echo "=================================="
echo "Jarvis Assistant - Starting..."
echo "=================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found"
    echo "Please run ./scripts/setup_env.sh first"
    exit 1
fi

# Activate conda environment
echo "Activating conda environment..."
eval "$(conda shell.bash hook)"
conda activate jarvis

if [ $? -ne 0 ]; then
    echo "❌ Failed to activate conda environment 'jarvis'"
    echo "Please run ./scripts/setup_env.sh first"
    exit 1
fi

echo "✓ Environment activated"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Shutting down Jarvis..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "✓ Goodbye!"
}

trap cleanup EXIT INT TERM

# Start backend
echo ""
echo "Starting backend server..."
export PYTHONPATH="${PYTHONPATH:+${PYTHONPATH}:}$(pwd)"
cd backend
python main.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

if ps -p $BACKEND_PID > /dev/null; then
    echo "✓ Backend running on http://localhost:8000"
else
    echo "❌ Failed to start backend"
    exit 1
fi

# Start frontend
echo ""
echo "Starting frontend..."
cd ../frontend
npm run dev &
FRONTEND_PID=$!

# Wait for frontend to start
sleep 2

if ps -p $FRONTEND_PID > /dev/null; then
    echo "✓ Frontend running on http://localhost:3000"
else
    echo "❌ Failed to start frontend"
    kill $BACKEND_PID
    exit 1
fi

echo ""
echo "=================================="
echo "✓ Jarvis is ready!"
echo "=================================="
echo ""
echo "Open your browser to: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Wait for processes
wait
