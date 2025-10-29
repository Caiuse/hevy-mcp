# HTTP/SSE Server Setup Complete! 🎉

Your Hevy MCP Server now supports HTTP with Server-Sent Events (SSE) transport!

## What Was Added

### 1. Server Enhancements (`src/hevy_mcp/server.py`)
- ✅ Added command-line argument parsing
- ✅ Support for `--transport` flag (stdio or sse)
- ✅ Support for `--host` and `--port` flags
- ✅ Automatic transport mode detection

### 2. Helper Script (`start_http_server.py`)
- ✅ Easy-to-use script to start HTTP server
- ✅ Automatic TEST_KEY fallback if no API key set
- ✅ Defaults to SSE transport mode

### 3. Documentation
- ✅ `HTTP_SERVER_GUIDE.md` - Complete HTTP server guide
- ✅ Updated `README.md` - Added HTTP/SSE section
- ✅ Updated `QUICK_START.md` - Added HTTP option
- ✅ `test_http_server.sh` - Test script for HTTP server

### 4. Configuration
- ✅ Updated `.kiro/settings/mcp.json` with HTTP example
- ✅ Both stdio and HTTP configurations available

## Quick Start

### Start the HTTP Server

```bash
# Option 1: Using the helper script (easiest)
python start_http_server.py

# Option 2: Using the module directly
python -m hevy_mcp.server --transport sse --port 8000

# Option 3: Custom host and port
python start_http_server.py --host 0.0.0.0 --port 8080
```

### Connect Your MCP Client

The server will be available at:
```
http://127.0.0.1:8000/sse
```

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

## Server Endpoints

Once running, these endpoints are available:

| Endpoint | Purpose |
|----------|---------|
| `http://127.0.0.1:8000/sse` | Main MCP SSE endpoint |
| `http://127.0.0.1:8000/health` | Health check |
| `http://127.0.0.1:8000/messages` | Alternative message endpoint |

## Test the Server

### Method 1: Using the Test Script

```bash
./test_http_server.sh
```

### Method 2: Manual Testing

```bash
# Terminal 1: Start the server
python start_http_server.py

# Terminal 2: Test health endpoint
curl http://127.0.0.1:8000/health

# Terminal 3: Test SSE endpoint
curl -N http://127.0.0.1:8000/sse
```

## Features

### ✅ Multiple Transport Modes
- **stdio**: Direct process communication (default)
- **sse**: HTTP with Server-Sent Events

### ✅ Flexible Configuration
- Custom host and port
- Environment variable support
- Command-line arguments

### ✅ Test Mode Support
- Works with TEST_KEY for mock data
- No real API key required for testing

### ✅ Production Ready
- Health check endpoint
- Proper error handling
- Logging support

## Usage Examples

### Development with Mock Data

```bash
# Start server with TEST_KEY
python start_http_server.py

# Server starts at http://127.0.0.1:8000/sse
# Uses mock data automatically
```

### Production with Real API Key

```bash
# Set your real API key
export HEVY_API_KEY="your_real_hevy_api_key"

# Start server
python start_http_server.py --port 8080

# Server starts at http://127.0.0.1:8080/sse
# Uses real Hevy API
```

### Network Access

```bash
# Bind to all interfaces (be careful!)
python start_http_server.py --host 0.0.0.0 --port 8000

# Server accessible from network at http://YOUR_IP:8000/sse
```

## Advantages of HTTP/SSE Mode

1. **Multiple Clients**: Multiple MCP clients can connect simultaneously
2. **Network Access**: Can be accessed over the network
3. **Persistent**: Server stays running, faster subsequent requests
4. **Debugging**: Easy to test with curl, Postman, etc.
5. **Monitoring**: Health check endpoint for monitoring
6. **Scalability**: Can be deployed behind reverse proxy

## Command-Line Options

```
python -m hevy_mcp.server --help

usage: server.py [-h] [--transport {stdio,sse}] [--host HOST] [--port PORT]

Hevy MCP Server - Access Hevy workout data via MCP

optional arguments:
  -h, --help            show this help message and exit
  --transport {stdio,sse}
                        Transport mode: stdio (default) or sse (HTTP)
  --host HOST           Host to bind to for SSE mode (default: 127.0.0.1)
  --port PORT           Port to bind to for SSE mode (default: 8000)
```

## Configuration Files

### stdio Mode (Process-based)

`.kiro/settings/mcp.json`:
```json
{
  "mcpServers": {
    "hevy-stdio": {
      "command": "python",
      "args": ["-m", "hevy_mcp.server"],
      "env": {
        "HEVY_API_KEY": "TEST_KEY"
      }
    }
  }
}
```

### HTTP/SSE Mode (Server-based)

`.kiro/settings/mcp.json`:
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

## Troubleshooting

### Port Already in Use
```bash
# Use a different port
python start_http_server.py --port 8001
```

### Cannot Connect
```bash
# Check if server is running
curl http://127.0.0.1:8000/health

# Check server logs for errors
```

### API Key Issues
```bash
# Verify API key is set
echo $HEVY_API_KEY

# Or use TEST_KEY for testing
export HEVY_API_KEY="TEST_KEY"
```

## Next Steps

1. **Start the server**:
   ```bash
   python start_http_server.py
   ```

2. **Test the health endpoint**:
   ```bash
   curl http://127.0.0.1:8000/health
   ```

3. **Configure your MCP client** to use:
   ```
   http://127.0.0.1:8000/sse
   ```

4. **Try the tools** through your MCP client!

## Documentation

- 📖 [HTTP_SERVER_GUIDE.md](HTTP_SERVER_GUIDE.md) - Complete HTTP server documentation
- 📖 [README.md](README.md) - Main documentation
- 📖 [QUICK_START.md](QUICK_START.md) - Quick start guide
- 📖 [README_TEST_MODE.md](README_TEST_MODE.md) - Test mode with TEST_KEY

## Support

If you encounter issues:
1. Check the server logs for error messages
2. Verify your API key is set correctly
3. Test the health endpoint: `curl http://127.0.0.1:8000/health`
4. Review the documentation files above

---

**Your Hevy MCP Server is now ready to run as an HTTP server!** 🚀

Start it with: `python start_http_server.py`
