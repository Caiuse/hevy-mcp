# HTTP/SSE Server Guide

The Hevy MCP Server now supports HTTP with Server-Sent Events (SSE) transport, allowing you to run it as a local HTTP server that can be accessed by multiple clients.

## Quick Start

### Option 1: Using the Helper Script (Recommended)

```bash
# Start with TEST_KEY (mock data)
python start_http_server.py

# Start with custom port
python start_http_server.py --port 8080

# Start with custom host
python start_http_server.py --host 0.0.0.0 --port 8000

# Start with real API key
export HEVY_API_KEY="your_real_api_key"
python start_http_server.py
```

### Option 2: Using the Module Directly

```bash
# Start in SSE mode
python -m hevy_mcp.server --transport sse

# Customize host and port
python -m hevy_mcp.server --transport sse --host 127.0.0.1 --port 8000

# Start in stdio mode (default)
python -m hevy_mcp.server --transport stdio
```

## Server Endpoints

Once the server is running, it exposes these endpoints:

### SSE Endpoint
```
http://127.0.0.1:8000/sse
```
This is the main MCP endpoint that clients connect to using Server-Sent Events.

### Health Check
```
http://127.0.0.1:8000/health
```
Returns server health status.

### Messages Endpoint
```
http://127.0.0.1:8000/messages
```
Alternative endpoint for message-based communication.

## Connecting Clients

### Using Kiro IDE

Update your `.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "hevy-http": {
      "url": "http://127.0.0.1:8000/sse",
      "transport": "sse"
    }
  }
}
```

### Using Claude Desktop

Update your Claude Desktop config:

```json
{
  "mcpServers": {
    "hevy": {
      "url": "http://127.0.0.1:8000/sse",
      "transport": "sse"
    }
  }
}
```

### Using cURL (Testing)

```bash
# Test the SSE endpoint
curl -N http://127.0.0.1:8000/sse

# Test health check
curl http://127.0.0.1:8000/health
```

## Command-Line Options

```
usage: server.py [-h] [--transport {stdio,sse}] [--host HOST] [--port PORT]

Hevy MCP Server - Access Hevy workout data via MCP

optional arguments:
  -h, --help            show this help message and exit
  --transport {stdio,sse}
                        Transport mode: stdio (default) or sse (HTTP Server-Sent Events)
  --host HOST           Host to bind to for SSE mode (default: 127.0.0.1)
  --port PORT           Port to bind to for SSE mode (default: 8000)
```

## Environment Variables

```bash
# Required: API key (use TEST_KEY for mock data)
export HEVY_API_KEY="TEST_KEY"

# Optional: API base URL
export HEVY_API_BASE_URL="https://api.hevyapp.com"

# Optional: Request timeout in seconds
export HEVY_REQUEST_TIMEOUT="30"

# Optional: Logging level
export LOG_LEVEL="INFO"
```

## Examples

### Example 1: Development Server with Mock Data

```bash
# Terminal 1: Start the server
export HEVY_API_KEY="TEST_KEY"
python start_http_server.py

# Terminal 2: Test with curl
curl http://127.0.0.1:8000/health
```

### Example 2: Production Server with Real API Key

```bash
# Set your real API key
export HEVY_API_KEY="your_real_hevy_api_key"

# Start on a specific port
python start_http_server.py --port 8080

# Server will be available at http://127.0.0.1:8080/sse
```

### Example 3: Accessible from Network

```bash
# Bind to all interfaces (be careful with security!)
python start_http_server.py --host 0.0.0.0 --port 8000

# Server will be accessible from other machines on your network
# at http://YOUR_IP:8000/sse
```

## Server Output

When you start the server, you'll see:

```
2025-10-29 10:00:00,000 - hevy_mcp.server - INFO - Hevy MCP server initialized successfully
2025-10-29 10:00:00,001 - hevy_mcp.server - INFO - Starting Hevy MCP server in SSE mode on 127.0.0.1:8000
2025-10-29 10:00:00,002 - hevy_mcp.server - INFO - SSE endpoint: http://127.0.0.1:8000/sse
2025-10-29 10:00:00,003 - hevy_mcp.server - INFO - Health check: http://127.0.0.1:8000/health
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

## Testing the Server

### 1. Start the Server

```bash
python start_http_server.py
```

### 2. Test Health Endpoint

```bash
curl http://127.0.0.1:8000/health
```

Expected response:
```json
{"status": "healthy"}
```

### 3. Test SSE Connection

```bash
curl -N http://127.0.0.1:8000/sse
```

You should see SSE events streaming.

### 4. Connect with MCP Client

Configure your MCP client to use `http://127.0.0.1:8000/sse` and test the tools.

## Advantages of HTTP/SSE Mode

1. **Multiple Clients**: Multiple clients can connect to the same server instance
2. **Network Access**: Can be accessed over the network (not just local)
3. **Persistent Connection**: Server stays running, faster subsequent requests
4. **Debugging**: Easier to debug with HTTP tools like curl, Postman, etc.
5. **Monitoring**: Can monitor server health and status
6. **Scalability**: Can be deployed behind a reverse proxy or load balancer

## Security Considerations

When running in HTTP mode:

1. **Local Development**: Use `127.0.0.1` (localhost) for development
2. **Network Access**: Only use `0.0.0.0` if you need network access and understand the risks
3. **API Keys**: Never expose your real Hevy API key in public configurations
4. **Firewall**: Consider firewall rules if exposing to network
5. **HTTPS**: For production, consider using HTTPS with a reverse proxy (nginx, caddy)

## Troubleshooting

### Port Already in Use

```bash
# Error: Address already in use
# Solution: Use a different port
python start_http_server.py --port 8001
```

### Cannot Connect from Other Machines

```bash
# Make sure you're binding to 0.0.0.0, not 127.0.0.1
python start_http_server.py --host 0.0.0.0 --port 8000
```

### Server Not Responding

```bash
# Check if server is running
curl http://127.0.0.1:8000/health

# Check server logs for errors
# Look for ERROR or WARNING messages in the output
```

### API Key Issues

```bash
# If using TEST_KEY, you should see:
# "Running in TEST MODE with mock data"

# If using real API key, make sure it's set:
echo $HEVY_API_KEY
```

## Production Deployment

For production deployment, consider:

1. **Process Manager**: Use systemd, supervisor, or pm2 to keep server running
2. **Reverse Proxy**: Use nginx or caddy for HTTPS and load balancing
3. **Monitoring**: Set up health check monitoring
4. **Logging**: Configure proper log rotation
5. **Environment**: Use environment files for configuration

### Example systemd Service

```ini
[Unit]
Description=Hevy MCP Server
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/hevy-mcp-server
Environment="HEVY_API_KEY=your_api_key"
ExecStart=/usr/bin/python3 start_http_server.py --host 127.0.0.1 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

### Example nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name hevy-mcp.example.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

## Comparison: stdio vs SSE

| Feature | stdio | SSE (HTTP) |
|---------|-------|------------|
| Multiple Clients | No | Yes |
| Network Access | No | Yes |
| Debugging | Harder | Easier |
| Setup | Simpler | Requires port |
| Performance | Faster | Slightly slower |
| Use Case | Single client, local | Multiple clients, network |

## Next Steps

1. Start the server: `python start_http_server.py`
2. Test the health endpoint: `curl http://127.0.0.1:8000/health`
3. Configure your MCP client to use `http://127.0.0.1:8000/sse`
4. Try the tools through your MCP client

For more information, see:
- [README.md](README.md) - Main documentation
- [QUICK_START.md](QUICK_START.md) - Quick start guide
- [README_TEST_MODE.md](README_TEST_MODE.md) - Test mode documentation
