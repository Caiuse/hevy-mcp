# Quick Start Guide

Get started with the Hevy MCP Server in minutes!

## 1. Installation

```bash
pip install -e .
```

## 2. Choose Your Mode

### Option A: Test Mode (Recommended for First Time)

Use mock data without a real API key:

```bash
export HEVY_API_KEY="TEST_KEY"
```

### Option B: Production Mode

Get a real API key from https://hevyapp.com/api-key and set it:

```bash
export HEVY_API_KEY="your_real_api_key_here"
```

## 3. Choose Your Transport Mode

### Option A: stdio Mode (Direct Connection)

Add to your `.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "hevy": {
      "command": "python",
      "args": ["-m", "hevy_mcp.server"],
      "env": {
        "HEVY_API_KEY": "TEST_KEY"
      }
    }
  }
}
```

### Option B: HTTP/SSE Mode (Server)

Start the HTTP server:

```bash
python start_http_server.py
```

Then add to your `.kiro/settings/mcp.json`:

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

## 4. Test the Server

Run the test scripts to verify everything works:

```bash
# Test server startup
python test_server_startup.py

# Test tool execution
python test_e2e_tools.py

# Test error handling
python test_error_handling.py
```

## 5. Try It Out!

Once configured in your MCP client, try these example queries:

### Get Workout History
```
Show me my recent workouts
```

### Get Workout Count
```
How many workouts have I logged?
```

### Get Exercise Templates
```
What exercises are available?
```

### Get Exercise History
```
Show me my bench press history from the last month
```

### Get Routines
```
What workout routines do I have?
```

## What's Next?

- **Test Mode**: See [README_TEST_MODE.md](README_TEST_MODE.md) for mock data details
- **Full Documentation**: See [README.md](README.md) for complete documentation
- **Testing**: See [TESTING_SUMMARY.md](TESTING_SUMMARY.md) for testing information

## Troubleshooting

### Server won't start
- Check that `HEVY_API_KEY` is set
- Verify Python dependencies are installed: `pip install -e .`

### No data returned
- If using TEST_KEY: This is expected, mock data should be returned
- If using real API key: Verify the key is correct and you have workouts in Hevy

### Tools not showing up
- Restart your MCP client
- Check the MCP server logs for errors
- Verify the configuration in `.kiro/settings/mcp.json`

## Support

For issues or questions:
1. Check the documentation files
2. Review the test scripts for examples
3. Check the logs for error messages
