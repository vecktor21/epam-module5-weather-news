import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mcp_config.client import call, connect, run_async


async def probe(service):
    async with connect(service) as (session, tools):
        print(service, "discovered:", ", ".join(sorted(tools)))
        if service == "weather":
            locations = await call(session, tools, "search_locations", {"name": "London"})
            location = locations["results"][0]
            coords = {"latitude": location["latitude"], "longitude": location["longitude"]}
            current = await call(session, tools, "current_weather", coords)
            forecast = await call(session, tools, "tomorrow_forecast", coords)
            print("current:", current["current"]["time"], current["current"]["temperature_2m"], current["current_units"]["temperature_2m"])
            print("tomorrow:", forecast["daily"]["time"][1], "precipitation max", forecast["daily"]["precipitation_probability_max"][1], "%")
        else:
            for tool, args in [("headlines", {}), ("search_news", {"topic": "technology"})]:
                result = await call(session, tools, tool, args)
                print(tool, "articles:", len(result["articles"]))
                if not result["articles"]:
                    raise RuntimeError("No RSS entries returned")
                print("first published:", result["articles"][0]["published"])


if __name__ == "__main__":
    run_async(probe(sys.argv[1]))
