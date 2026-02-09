#!/bin/bash
# Quick Start Script for Polymarket-Kalshi Arbitrage Bot
# Run this from the project root directory

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🚀 Starting Arbitrage Bot..."

# Fix permissions if needed (one-time fix)
if [ ! -r "$PROJECT_DIR/frontend/.env.local" ] 2>/dev/null; then
    echo "⚠️  Fixing frontend permissions..."
    sudo chown -R $(whoami) "$PROJECT_DIR/frontend" 2>/dev/null || true
    chmod -R u+w "$PROJECT_DIR/frontend" 2>/dev/null || true
fi

# Start Backend in background
echo "📡 Starting Backend API on port 8000..."
cd "$PROJECT_DIR/backend"
source venv/bin/activate
uvicorn api:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
echo "   Backend PID: $BACKEND_PID"

# Give backend time to start
sleep 2

# Start Frontend
echo "🖥️  Starting Frontend on port 3000..."
cd "$PROJECT_DIR/frontend"
npm run dev &
FRONTEND_PID=$!
echo "   Frontend PID: $FRONTEND_PID"

echo ""
echo "✅ Both services started!"
echo "   Backend API:  http://localhost:8000"
echo "   Frontend:     http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop both services..."

# Wait for either process to exit
wait $BACKEND_PID $FRONTEND_PID
