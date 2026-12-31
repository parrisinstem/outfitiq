"""Start the wardrobe server.

You don't normally run this yourself. An app such as Claude Desktop starts it, then
talks to it through its standard input and output. So nothing here may print.

To see it working, run: uv run python 05-mcp-server/client.py
"""

from outfitiq.mcp_server import mcp

if __name__ == "__main__":
    mcp.run()
