"""The five shopping tools over MCP (stdio). Same functions as tools.py, nothing re-implemented."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp.server.fastmcp import FastMCP

import tools

server = FastMCP("shopping-agent")

for fn in tools.TOOLS:
    server.tool()(fn)

if __name__ == "__main__":
    server.run(transport="stdio")
