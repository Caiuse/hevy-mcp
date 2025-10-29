#!/usr/bin/env python3
"""Start the Hevy MCP server in HTTP/SSE mode."""

import os
import sys

# Ensure we have an API key
if not os.environ.get('HEVY_API_KEY'):
    print("⚠️  No HEVY_API_KEY found in environment")
    print("   Using TEST_KEY for mock data mode")
    print()
    os.environ['HEVY_API_KEY'] = 'TEST_KEY'

# Import and run the server
from src.hevy_mcp.server import main

if __name__ == "__main__":
    # Add --transport sse if not already specified
    if "--transport" not in sys.argv:
        sys.argv.extend(["--transport", "sse"])
    
    main()
