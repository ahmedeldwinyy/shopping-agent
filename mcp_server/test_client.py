import asyncio
import json
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import tools


async def main():
    params = StdioServerParameters(command=sys.executable, args=[os.path.join(HERE, "server.py")])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            listed = await s.list_tools()
            print("tools over MCP:", [t.name for t in listed.tools])
            res = await s.call_tool("search_offers", {"query": "iphone 17"})
            via_mcp = json.loads(res.content[0].text)
            direct = tools.search_offers("iphone 17").model_dump()
            same = json.dumps(via_mcp["offers"], sort_keys=True) == json.dumps(direct["offers"], sort_keys=True)
            print("parity (MCP offers == direct offers):", same)
            bad = await s.call_tool("fetch_offer", {})
            print("missing argument rejected:", bad.isError)
            print("error text:", bad.content[0].text[:160])


asyncio.run(main())
