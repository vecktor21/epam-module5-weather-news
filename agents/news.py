from mcp_config.client import call, connect, run_async


async def retrieve(topic: str) -> dict:
    async with connect("news") as (session, tools):
        return await call(session, tools, "search_news" if topic else "headlines", {"topic": topic} if topic else {})


def news(request: dict) -> dict:
    """Fetch Google News RSS through its MCP server."""
    try:
        return run_async(retrieve(request["topic"]))
    except Exception as error:
        return {"error": f"News is temporarily unavailable ({type(error).__name__}). Please check your connection and try again."}
