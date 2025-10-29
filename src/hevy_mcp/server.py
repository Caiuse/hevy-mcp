"""Main MCP server setup and entry point."""

import logging
import argparse
from fastmcp import FastMCP

from .config import HevyConfig
from .api_client import HevyAPIClient

# Create MCP server instance
mcp = FastMCP("hevy-workout-data")

# Load configuration from environment
config = HevyConfig.from_env()

# Set up logging with configured log level
logging.basicConfig(
    level=getattr(logging, config.log_level.upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize API client
api_client = HevyAPIClient(config)

logger.info("Hevy MCP server initialized successfully")


def main():
    """Run the MCP server with command-line options."""
    parser = argparse.ArgumentParser(
        description="Hevy MCP Server - Access Hevy workout data via MCP"
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default="stdio",
        help="Transport mode: stdio (default) or sse (HTTP Server-Sent Events)"
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host to bind to for SSE mode (default: 127.0.0.1)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind to for SSE mode (default: 8000)"
    )
    
    args = parser.parse_args()
    
    if args.transport == "sse":
        logger.info(f"Starting Hevy MCP server in SSE mode on {args.host}:{args.port}")
        logger.info(f"SSE endpoint: http://{args.host}:{args.port}/sse")
        logger.info(f"Health check: http://{args.host}:{args.port}/health")
        mcp.run(transport="sse", host=args.host, port=args.port)
    else:
        logger.info("Starting Hevy MCP server in stdio mode")
        mcp.run()


if __name__ == "__main__":
    main()
