from html import unescape
from html.parser import HTMLParser
from urllib.parse import urlparse

import feedparser
import httpx
from mcp.server.fastmcp import FastMCP
from pydantic import Field
from typing import Annotated

server = FastMCP("Google News RSS local news")


class TextOnly(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def clean(value: str) -> str:
    parser = TextOnly()
    parser.feed(unescape(value or ""))
    return " ".join(" ".join(parser.parts).split())[:1200]


def safe_url(value: str) -> str:
    try:
        parsed = urlparse(value or "")
        return value if parsed.scheme in {"http", "https"} and parsed.hostname and not parsed.username and not parsed.password else ""
    except ValueError:
        return ""


def read_feed(topic: str = "") -> dict:
    url = "https://news.google.com/rss/search" if topic else "https://news.google.com/rss"
    params = {"hl": "en-US", "gl": "US", "ceid": "US:en"}
    if topic:
        params["q"] = topic
    with httpx.Client(timeout=10.0, follow_redirects=False, headers={"User-Agent": "WeatherNewsMCP/1.0"}) as client:
        response = client.get(url, params=params)
        response.raise_for_status()
        feed = feedparser.parse(response.content)
    if feed.bozo and not feed.entries:
        raise ValueError("The news feed could not be read.")
    articles = []
    for entry in feed.entries[:8]:
        source = entry.get("source", {})
        articles.append({"title": clean(entry.get("title", "Untitled")), "url": safe_url(entry.get("link", "")), "source": clean(source.get("title", "Unknown source")), "published": clean(entry.get("published", "Time not provided")), "description": clean(entry.get("summary", ""))})
    return {"provider": "Google News RSS", "topic": topic, "articles": articles}


@server.tool()
def headlines() -> dict:
    """Get available Google News RSS top headlines."""
    return read_feed()


@server.tool()
def search_news(topic: Annotated[str, Field(min_length=2, max_length=150)]) -> dict:
    """Search Google News RSS for a topic."""
    return read_feed(topic)


if __name__ == "__main__":
    server.run(transport="stdio")
