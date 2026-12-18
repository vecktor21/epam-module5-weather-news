import httpx
from mcp.server.fastmcp import FastMCP
from pydantic import Field
from typing import Annotated

server = FastMCP("Open-Meteo local weather")


def fetch(url: str, params: dict) -> dict:
    with httpx.Client(timeout=10.0, follow_redirects=False) as client:
        response = client.get(url, params=params)
        response.raise_for_status()
        return response.json()


@server.tool()
def search_locations(name: Annotated[str, Field(min_length=2, max_length=100)]) -> dict:
    """Search Open-Meteo geocoding for a city."""
    return fetch("https://geocoding-api.open-meteo.com/v1/search", {"name": name, "count": 10, "language": "en", "format": "json"})


@server.tool()
def current_weather(latitude: Annotated[float, Field(ge=-90, le=90)], longitude: Annotated[float, Field(ge=-180, le=180)]) -> dict:
    """Get current model-based conditions for coordinates."""
    return fetch("https://api.open-meteo.com/v1/forecast", {"latitude": latitude, "longitude": longitude, "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m", "timezone": "auto"})


@server.tool()
def tomorrow_forecast(latitude: Annotated[float, Field(ge=-90, le=90)], longitude: Annotated[float, Field(ge=-180, le=180)]) -> dict:
    """Get today and tomorrow in the location's timezone, including rain and precipitation probability."""
    return fetch("https://api.open-meteo.com/v1/forecast", {"latitude": latitude, "longitude": longitude, "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,rain_sum,showers_sum,snowfall_sum", "forecast_days": 2, "timezone": "auto"})


if __name__ == "__main__":
    server.run(transport="stdio")
