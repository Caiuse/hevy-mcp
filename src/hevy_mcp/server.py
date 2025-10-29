"""Main MCP server setup and entry point."""

import logging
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
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
