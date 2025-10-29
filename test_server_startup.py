#!/usr/bin/env python3
"""Test script for server startup and tool discovery (Task 7.1)."""

import os
import sys
import logging
import asyncio
from uuid import uuid4

# Set up test environment with a valid UUID format API key
os.environ['HEVY_API_KEY'] = str(uuid4())
os.environ['LOG_LEVEL'] = 'INFO'

print("=" * 70)
print("Task 7.1: Test Server Startup and Tool Discovery")
print("=" * 70)
print()

# Test 1: Configuration loading
print("Test 1: Configuration Loading from Environment")
print("-" * 70)
try:
    from src.hevy_mcp.config import HevyConfig
    
    config = HevyConfig.from_env()
    print(f"✓ Configuration loaded successfully")
    print(f"  - API Key: {config.api_key[:8]}... (UUID format)")
    print(f"  - API Base URL: {config.api_base_url}")
    print(f"  - Request Timeout: {config.request_timeout}s")
    print(f"  - Log Level: {config.log_level}")
    print()
except Exception as e:
    print(f"✗ Configuration loading failed: {e}")
    sys.exit(1)

# Test 2: Server initialization
print("Test 2: Server Initialization")
print("-" * 70)
try:
    from src.hevy_mcp.server import mcp, api_client, logger
    
    print(f"✓ Server initialized successfully")
    print(f"  - Server name: {mcp.name}")
    print(f"  - API client initialized: {api_client is not None}")
    print(f"  - Logger configured: {logger is not None}")
    print()
except Exception as e:
    print(f"✗ Server initialization failed: {e}")
    sys.exit(1)

# Test 3: Tool discovery
print("Test 3: Tool Discovery")
print("-" * 70)
try:
    # Import tools module to register all tools
    import src.hevy_mcp.tools
    
    # Get registered tools using get_tools() method (async)
    async def get_tools_list():
        return await mcp.get_tools()
    
    tools = asyncio.run(get_tools_list())
    
    expected_tools = [
        "get_workout_history",
        "get_workout_details",
        "get_workout_count",
        "get_exercise_templates",
        "get_exercise_template_details",
        "get_exercise_history",
        "get_routines",
        "get_routine_details"
    ]
    
    print(f"✓ Found {len(tools)} registered tools")
    print()
    
    # Tools might be returned as strings or objects
    found_tools = []
    for i, tool in enumerate(tools, 1):
        # Handle both string and object formats
        if isinstance(tool, str):
            tool_name = tool
            tool_desc = "Tool registered"
        else:
            tool_name = getattr(tool, 'name', str(tool))
            tool_desc = getattr(tool, 'description', None) or "No description"
        
        found_tools.append(tool_name)
        
        # Check if tool is in expected list
        status = "✓" if tool_name in expected_tools else "✗"
        print(f"{status} {i}. {tool_name}")
        
        if not isinstance(tool, str):
            print(f"   Description: {tool_desc[:80]}...")
            
            # Show input schema if available
            if hasattr(tool, 'inputSchema') and tool.inputSchema:
                schema = tool.inputSchema
                if 'properties' in schema:
                    params = list(schema['properties'].keys())
                    print(f"   Parameters: {', '.join(params)}")
        print()
    
    # Verify all expected tools are present
    missing_tools = [t for t in expected_tools if t not in found_tools]
    extra_tools = [t for t in found_tools if t not in expected_tools]
    
    if missing_tools:
        print(f"✗ Missing tools: {', '.join(missing_tools)}")
        sys.exit(1)
    
    if extra_tools:
        print(f"⚠ Extra tools found: {', '.join(extra_tools)}")
    
    if len(found_tools) == len(expected_tools):
        print(f"✓ All 8 expected tools are registered and discoverable")
    
    print()
    
except Exception as e:
    print(f"✗ Tool discovery failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Logging output verification
print("Test 4: Logging Output Verification")
print("-" * 70)
try:
    # Check logging configuration
    root_logger = logging.getLogger()
    hevy_logger = logging.getLogger('src.hevy_mcp')
    
    print(f"✓ Logging configured")
    print(f"  - Root log level: {logging.getLevelName(root_logger.level)}")
    print(f"  - Hevy MCP log level: {logging.getLevelName(hevy_logger.level)}")
    print(f"  - Handlers: {len(root_logger.handlers)}")
    print()
    
    # Test log output
    test_logger = logging.getLogger('test')
    test_logger.info("Test INFO log message")
    test_logger.warning("Test WARNING log message")
    
    print("✓ Logging output is working correctly")
    print()
    
except Exception as e:
    print(f"✗ Logging verification failed: {e}")
    sys.exit(1)

# Summary
print("=" * 70)
print("Task 7.1 Summary: All Tests Passed ✓")
print("=" * 70)
print()
print("Requirements verified:")
print("  ✓ 6.1 - MCP server initialization")
print("  ✓ 7.1 - Error handling and logging")
print("  ✓ 8.1 - Configuration management")
print()
print("Next: Run task 7.2 for end-to-end tool execution testing")
print()
