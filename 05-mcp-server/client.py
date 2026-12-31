"""Look at the wardrobe server from the other side, as an app such as Claude Desktop does.

There is no AI here. It shows what an app sees when it connects. It costs nothing.

Run: uv run python 05-mcp-server/client.py
Or search for something else: uv run python 05-mcp-server/client.py navy
"""

import asyncio
import os
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

SERVER = Path(__file__).with_name("server.py")
word = sys.argv[1] if len(sys.argv) > 1 else "black"

# MCP starts the server without your settings, so secrets don't leak into it. Pass on ours only.
settings = {name: value for name, value in os.environ.items() if name.startswith("OUTFITIQ_")}


async def main() -> None:
    # The client starts the server as a second program, and stops it at the end.
    server = StdioServerParameters(command=sys.executable, args=[str(SERVER)], env=settings)
    async with Client(server) as client:
        print("Tools, for the model to call:")
        for tool in (await client.list_tools()).tools:
            print(f"- {tool.name}({', '.join(tool.input_schema.get('properties', {}))})")

        print("\nResources, for the app or person to load:")
        for resource in (await client.list_resources()).resources:
            print(f"- {resource.uri}")
        for template in (await client.list_resource_templates()).resource_templates:
            print(f"- {template.uri_template}")

        print("\nPrompts, for the person to pick:")
        for prompt in (await client.list_prompts()).prompts:
            print(f"- {prompt.name}({', '.join(a.name for a in prompt.arguments or [])})")

        print("\nReading wardrobe://summary:")
        print((await client.read_resource("wardrobe://summary")).contents[0].text)

        print(f"\nCalling search_wardrobe with {word!r}:")
        print((await client.call_tool("search_wardrobe", {"word": word})).content[0].text)


asyncio.run(main())
