import asyncio
import json
import sys
from contextlib import asynccontextmanager
from datetime import timedelta
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import anyio
import jsonschema
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]
SERVERS = {"weather": ROOT / "mcp_config" / "weather_server.py", "news": ROOT / "mcp_config" / "news_server.py"}


@asynccontextmanager
async def connect(service: str):
    if service not in SERVERS:
        raise ValueError("Unknown MCP service")
    parameters = StdioServerParameters(command=sys.executable, args=[str(SERVERS[service])], cwd=str(ROOT))
    async with stdio_client(parameters) as (read, write):
        async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=18)) as session:
            with anyio.fail_after(18):
                await session.initialize()
                tools = await session.list_tools()
            yield session, {tool.name: tool for tool in tools.tools}


async def call(session, tools, name: str, arguments: dict) -> dict:
    if name not in tools:
        raise RuntimeError(f"MCP tool unavailable: {name}")
    jsonschema.validate(arguments, tools[name].inputSchema)
    with anyio.fail_after(18):
        result = await session.call_tool(name, arguments)
    if result.isError:
        raise RuntimeError("MCP tool failed: " + "; ".join(getattr(item, "text", "") for item in result.content))
    if result.structuredContent is not None:
        return result.structuredContent
    for item in result.content:
        if getattr(item, "type", "") == "text":
            data = json.loads(item.text)
            if isinstance(data, dict):
                return data
    raise RuntimeError("MCP tool returned no usable data")


def run_async(coroutine):
    def worker():
        if sys.platform == "win32":
            loop = asyncio.ProactorEventLoop()
        else:
            loop = asyncio.new_event_loop()
        try:
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(coroutine)
        finally:
            loop.run_until_complete(loop.shutdown_asyncgens())
            loop.close()
            asyncio.set_event_loop(None)

    with ThreadPoolExecutor(max_workers=1) as executor:
        return executor.submit(worker).result()
