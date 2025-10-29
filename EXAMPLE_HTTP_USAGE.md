# Example: Using the HTTP/SSE Server

This guide shows practical examples of using the Hevy MCP Server in HTTP/SSE mode.

## Example 1: Basic Local Development

### Step 1: Start the Server

```bash
# Terminal 1: Start the server with TEST_KEY
python start_http_server.py
```

You should see:
```
⚠️  No HEVY_API_KEY found in environment
   Using TEST_KEY for mock data mode

2025-10-29 10:00:00,000 - hevy_mcp.api_client - INFO - Running in TEST MODE with mock data
2025-10-29 10:00:00,001 - hevy_mcp.server - INFO - Hevy MCP server initialized successfully
2025-10-29 10:00:00,002 - hevy_mcp.server - INFO - Starting Hevy MCP server in SSE mode on 127.0.0.1:8000
2025-10-29 10:00:00,003 - hevy_mcp.server - INFO - SSE endpoint: http://127.0.0.1:8000/sse
2025-10-29 10:00:00,004 - hevy_mcp.server - INFO - Health check: http://127.0.0.1:8000/health
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

### Step 2: Test the Server

```bash
# Terminal 2: Test health endpoint
curl http://127.0.0.1:8000/health
```

Expected response:
```json
{"status": "healthy"}
```

### Step 3: Configure Your MCP Client

Edit `.kiro/settings/mcp.json`:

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

### Step 4: Use the Tools

Now you can use the Hevy tools through your MCP client:

- "Show me my recent workouts"
- "How many workouts have I logged?"
- "What exercises are available?"
- "Show me my bench press history"

## Example 2: Production with Real API Key

### Step 1: Set Your API Key

```bash
# Get your API key from https://hevyapp.com/api-key
export HEVY_API_KEY="your_real_api_key_here"
```

### Step 2: Start the Server

```bash
python start_http_server.py --port 8080
```

You should see:
```
2025-10-29 10:00:00,000 - hevy_mcp.server - INFO - Hevy MCP server initialized successfully
2025-10-29 10:00:00,001 - hevy_mcp.server - INFO - Starting Hevy MCP server in SSE mode on 127.0.0.1:8080
2025-10-29 10:00:00,002 - hevy_mcp.server - INFO - SSE endpoint: http://127.0.0.1:8080/sse
INFO:     Uvicorn running on http://127.0.0.1:8080 (Press CTRL+C to quit)
```

### Step 3: Configure Client

```json
{
  "mcpServers": {
    "hevy-http": {
      "url": "http://127.0.0.1:8080/sse",
      "transport": "sse"
    }
  }
}
```

### Step 4: Access Real Data

Now your queries will return real workout data from your Hevy account!

## Example 3: Multiple Clients

One advantage of HTTP mode is multiple clients can connect to the same server.

### Start One Server

```bash
# Terminal 1: Start server
python start_http_server.py
```

### Connect Multiple Clients

**Client 1 (Kiro):**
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

**Client 2 (Claude Desktop):**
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

Both clients can now use the same server instance!

## Example 4: Network Access

To access the server from other machines on your network:

### Step 1: Start Server on All Interfaces

```bash
# WARNING: Only do this on trusted networks!
python start_http_server.py --host 0.0.0.0 --port 8000
```

### Step 2: Find Your IP Address

```bash
# On macOS/Linux
ifconfig | grep "inet "

# On Windows
ipconfig
```

Let's say your IP is `192.168.1.100`

### Step 3: Configure Remote Client

```json
{
  "mcpServers": {
    "hevy-remote": {
      "url": "http://192.168.1.100:8000/sse",
      "transport": "sse"
    }
  }
}
```

Now you can access the server from any device on your network!

## Example 5: Testing with curl

You can test the server directly with curl:

### Test Health

```bash
curl http://127.0.0.1:8000/health
```

### Test SSE Connection

```bash
# This will show SSE events
curl -N http://127.0.0.1:8000/sse
```

### Send a Message (Advanced)

```bash
# Send a JSON-RPC message
curl -X POST http://127.0.0.1:8000/messages \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "tools/list",
    "id": 1
  }'
```

## Example 6: Environment File Setup

Create a `.env` file for easy configuration:

```bash
# .env
HEVY_API_KEY=your_api_key_here
HEVY_API_BASE_URL=https://api.hevyapp.com
HEVY_REQUEST_TIMEOUT=30
LOG_LEVEL=INFO
```

Load and start:

```bash
# Load environment variables
export $(cat .env | xargs)

# Start server
python start_http_server.py
```

## Example 7: Systemd Service (Linux)

For production deployment on Linux:

### Create Service File

```bash
sudo nano /etc/systemd/system/hevy-mcp.service
```

```ini
[Unit]
Description=Hevy MCP Server
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/hevy-mcp-server
Environment="HEVY_API_KEY=your_api_key"
Environment="LOG_LEVEL=INFO"
ExecStart=/usr/bin/python3 start_http_server.py --host 127.0.0.1 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Enable and Start

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service to start on boot
sudo systemctl enable hevy-mcp

# Start service
sudo systemctl start hevy-mcp

# Check status
sudo systemctl status hevy-mcp

# View logs
sudo journalctl -u hevy-mcp -f
```

## Example 8: Docker Container

Create a Dockerfile:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Copy requirements
COPY pyproject.toml .
COPY src/ src/

# Install dependencies
RUN pip install -e .

# Expose port
EXPOSE 8000

# Set environment variable
ENV HEVY_API_KEY=TEST_KEY

# Start server
CMD ["python", "-m", "hevy_mcp.server", "--transport", "sse", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:

```bash
# Build image
docker build -t hevy-mcp-server .

# Run with TEST_KEY
docker run -p 8000:8000 hevy-mcp-server

# Run with real API key
docker run -p 8000:8000 -e HEVY_API_KEY=your_key hevy-mcp-server
```

## Example 9: Nginx Reverse Proxy

For HTTPS and domain access:

```nginx
server {
    listen 80;
    server_name hevy-mcp.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 86400;
    }
}
```

Then configure SSL with Let's Encrypt:

```bash
sudo certbot --nginx -d hevy-mcp.yourdomain.com
```

## Example 10: Monitoring and Logging

### Health Check Script

```bash
#!/bin/bash
# health_check.sh

HEALTH_URL="http://127.0.0.1:8000/health"

if curl -f -s $HEALTH_URL > /dev/null; then
    echo "✓ Server is healthy"
    exit 0
else
    echo "✗ Server is down"
    exit 1
fi
```

### Cron Job for Monitoring

```bash
# Add to crontab (crontab -e)
*/5 * * * * /path/to/health_check.sh || systemctl restart hevy-mcp
```

### Log Rotation

```bash
# /etc/logrotate.d/hevy-mcp
/var/log/hevy-mcp/*.log {
    daily
    rotate 7
    compress
    delaycompress
    notifempty
    create 0640 your_user your_group
    sharedscripts
    postrotate
        systemctl reload hevy-mcp > /dev/null 2>&1 || true
    endscript
}
```

## Troubleshooting Examples

### Problem: Port Already in Use

```bash
# Find what's using the port
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use a different port
python start_http_server.py --port 8001
```

### Problem: Cannot Connect from Network

```bash
# Check firewall
sudo ufw status

# Allow port
sudo ufw allow 8000

# Verify server is listening on correct interface
netstat -tuln | grep 8000
```

### Problem: Server Crashes

```bash
# Check logs
tail -f /var/log/hevy-mcp/error.log

# Run in foreground to see errors
python start_http_server.py

# Check API key
echo $HEVY_API_KEY
```

## Best Practices

1. **Development**: Use TEST_KEY and localhost (127.0.0.1)
2. **Production**: Use real API key and proper process management
3. **Security**: Never expose API keys in public configs
4. **Monitoring**: Set up health checks and alerting
5. **Logging**: Configure proper log levels and rotation
6. **Updates**: Keep dependencies updated
7. **Backups**: Back up configuration files

## Next Steps

- Start with Example 1 for local development
- Move to Example 2 when ready for real data
- Consider Example 7 or 8 for production deployment
- Add Example 9 if you need HTTPS/domain access

For more information, see:
- [HTTP_SERVER_GUIDE.md](HTTP_SERVER_GUIDE.md)
- [README.md](README.md)
- [QUICK_START.md](QUICK_START.md)
