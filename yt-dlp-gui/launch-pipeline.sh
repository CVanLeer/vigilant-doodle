#!/bin/bash

# Smart launcher that ensures browser opens when server is ready

echo "🚀 Starting Media Pipeline..."

# Function to check if port is open
wait_for_port() {
    local port=$1
    local max_attempts=30
    local attempt=1

    while [ $attempt -le $max_attempts ]; do
        if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
            return 0
        fi
        echo -n "."
        sleep 1
        attempt=$((attempt + 1))
    done
    return 1
}

# Function to find available port
find_available_port() {
    local start_port=7861
    local max_port=7880

    for port in $(seq $start_port $max_port); do
        if ! lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
            echo $port
            return 0
        fi
    done
    return 1
}

# Find available port
PORT=$(find_available_port)
if [ -z "$PORT" ]; then
    echo "❌ Error: No available ports between 7861-7880"
    echo "Please close some applications and try again."
    exit 1
fi

echo "Using port: $PORT"

# Kill any existing process on our port
lsof -ti:$PORT | xargs kill -9 2>/dev/null

# Start the pipeline with the chosen port
export GRADIO_SERVER_PORT=$PORT
poetry run python pipeline.py 2>/dev/null || python3 pipeline.py &
PIPELINE_PID=$!

echo "Waiting for server to start..."

# Wait for the server to be ready
if wait_for_port $PORT; then
    echo ""
    echo "✅ Server is ready!"
    echo "📱 Opening browser..."

    # Open browser
    open "http://localhost:$PORT"

    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "    Media Pipeline is running at http://localhost:$PORT"
    echo "    Press Ctrl+C to stop the server"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

    # Wait for the pipeline process
    wait $PIPELINE_PID
else
    echo ""
    echo "❌ Error: Server failed to start on port $PORT"
    echo "Check if another process is using the port:"
    echo "  lsof -i :$PORT"
    kill $PIPELINE_PID 2>/dev/null
    exit 1
fi