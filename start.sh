#!/usr/bin/env bash
set -e

echo "Starting backend..."
uvicorn backend.main:app --host 127.0.0.1 --port 8000 &
BACK_PID=$!

echo "Starting frontend..."
cd frontend
npm run dev &
FRONT_PID=$!

echo ""
echo "Awatcher running:"
echo "  Backend:  http://127.0.0.1:8000"
echo "  Frontend: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop"

trap "kill $BACK_PID $FRONT_PID 2>/dev/null" EXIT
wait
