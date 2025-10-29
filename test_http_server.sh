#!/bin/bash
# Test script for HTTP/SSE server

echo "=========================================="
echo "Hevy MCP HTTP Server Test"
echo "=========================================="
echo ""

# Set TEST_KEY
export HEVY_API_KEY="TEST_KEY"

# Start server in background
echo "Starting HTTP server on port 8000..."
python start_http_server.py --port 8000 &
SERVER_PID=$!

# Wait for server to start
echo "Waiting for server to start..."
sleep 3

# Test health endpoint
echo ""
echo "Testing health endpoint..."
HEALTH_RESPONSE=$(curl -s http://127.0.0.1:8000/health)
echo "Response: $HEALTH_RESPONSE"

if [[ $HEALTH_RESPONSE == *"healthy"* ]] || [[ $HEALTH_RESPONSE == *"ok"* ]]; then
    echo "✓ Health check passed"
else
    echo "✗ Health check failed"
fi

# Test SSE endpoint (just check if it responds)
echo ""
echo "Testing SSE endpoint..."
SSE_RESPONSE=$(timeout 2 curl -s -N http://127.0.0.1:8000/sse | head -n 1)
if [ -n "$SSE_RESPONSE" ]; then
    echo "✓ SSE endpoint responding"
    echo "Response: $SSE_RESPONSE"
else
    echo "⚠ SSE endpoint may not be responding (this is normal for SSE)"
fi

# Clean up
echo ""
echo "Stopping server..."
kill $SERVER_PID 2>/dev/null
wait $SERVER_PID 2>/dev/null

echo ""
echo "=========================================="
echo "Test complete!"
echo "=========================================="
echo ""
echo "To start the server manually:"
echo "  python start_http_server.py"
echo ""
echo "Then connect your MCP client to:"
echo "  http://127.0.0.1:8000/sse"
