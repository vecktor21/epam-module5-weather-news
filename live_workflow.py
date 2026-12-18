from agents.orchestrator import respond


def main():
    context = {}
    combined = respond("weather in London and news about space", context)
    for service in ("weather", "news"):
        if "error" in combined.get(service, {}):
            raise RuntimeError(f"{service}: {combined[service]['error']}")
    print("Combined LangChain dispatch: weather", combined["weather"]["location"], "; news articles", len(combined["news"]["articles"]))
    forecast = respond("and tomorrow?", context)
    if "error" in forecast.get("weather", {}):
        raise RuntimeError(forecast["weather"]["error"])
    print("Follow-up forecast local date:", forecast["weather"]["data"]["daily"]["time"][1])


if __name__ == "__main__":
    main()
