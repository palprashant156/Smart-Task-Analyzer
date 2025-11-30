#!/usr/bin/env bash
# Quick Start Script for Smart Task Analyzer

echo "🚀 Starting Smart Task Analyzer..."
echo "=================================="

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Start backend server
echo "📦 Starting Django backend on port 8000..."
cd "$SCRIPT_DIR/backend"
nohup python manage.py runserver >/tmp/django.log 2>&1 &
BACKEND_PID=$!
echo "Backend PID: $BACKEND_PID"

# Start frontend server
echo "🎨 Starting frontend on port 5500..."
cd "$SCRIPT_DIR/frontend"
nohup python -m http.server 5500 >/tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "Frontend PID: $FRONTEND_PID"

# Wait for servers to start
echo "⏳ Waiting for servers to start..."
sleep 3

# Check if servers are running
if ps -p $BACKEND_PID > /dev/null && ps -p $FRONTEND_PID > /dev/null; then
    echo "✅ Servers started successfully!"
    echo ""
    echo "📍 Access the application:"
    echo "   Frontend: http://localhost:5500"
    echo "   Backend API: http://localhost:8000"
    echo "   Health Check: http://localhost:8000/api/tasks/health/"
    echo ""
    echo "🛑 To stop the servers, run:"
    echo "   kill $BACKEND_PID $FRONTEND_PID"
else
    echo "❌ Failed to start servers. Check logs:"
    echo "   Backend: tail -f /tmp/django.log"
    echo "   Frontend: tail -f /tmp/frontend.log"
    exit 1
fi
