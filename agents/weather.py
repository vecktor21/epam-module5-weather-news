from mcp_config.client import call, connect, run_async


async def retrieve(city: str, tomorrow: bool) -> dict:
    async with connect("weather") as (session, tools):
        parts = [part.strip() for part in city.split(",", 1)]
        result = await call(session, tools, "search_locations", {"name": parts[0]})
        locations = result.get("results", [])
        if len(parts) > 1:
            qualifier = parts[1].casefold()
            locations = [item for item in locations if qualifier in {str(item.get(key, "")).casefold() for key in ("country", "country_code", "admin1")}]
        if not locations:
            return {"error": f"No matching city found for {city}. Try a city and country."}
        first = locations[0]
        if len(locations) > 1:
            second = locations[1]
            if first.get("name", "").casefold() == second.get("name", "").casefold() and (second.get("population") or 0) > max(10000, (first.get("population") or 0) * 0.5):
                choices = [", ".join(filter(None, [item.get("name"), item.get("admin1"), item.get("country")])) for item in locations[:4]]
                return {"error": "That city is ambiguous. Please specify a country or region: " + "; ".join(choices)}
        coords = {"latitude": first["latitude"], "longitude": first["longitude"]}
        tool = "tomorrow_forecast" if tomorrow else "current_weather"
        data = await call(session, tools, tool, coords)
        return {"location": ", ".join(dict.fromkeys(filter(None, [first.get("name"), first.get("admin1"), first.get("country")]))), "data": data, "tomorrow": tomorrow}


def weather(request: dict) -> dict:
    """Fetch requested Open-Meteo conditions through its MCP server."""
    try:
        return run_async(retrieve(request["city"], request["tomorrow"]))
    except Exception as error:
        return {"error": f"Weather is temporarily unavailable ({type(error).__name__}). Please check your connection and try again."}
