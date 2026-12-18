# Weather & News

A local Streamlit chat that combines current Open-Meteo weather and Google News RSS. It needs an internet connection, Python 3.10+ and **no API keys or paid model**.

## Windows setup and run

Open this project folder in VS Code (not its parent). Install the recommended Python and Python Debugger extensions. In a PowerShell terminal in this folder:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Select **Run and Debug → Run Weather & News (Streamlit)** and press **F5**. The launch configuration uses this project's `.venv` and starts Streamlit; open the local URL printed in the terminal. The app starts and closes its MCP subprocesses automatically. Alternatively:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

No activation, Node.js, separate server startup, or secrets are necessary. For macOS/Linux create the virtual environment in the same way and use `.venv/bin/python`; the included F5 configuration is Windows-specific.

## Using it

Try “weather in New York City”, “will it rain tomorrow in Paris?”, “latest headlines”, “news about climate”, or “weather in London and news about space”. Follow a weather question with “and tomorrow?” or “what about Paris?”, or follow a news question with “what about sports?”. The conversation is held in the current browser session; **Clear chat** resets it. Missing or ambiguous intent/location triggers a clarification. Add a country or region to disambiguate a city, for example `Springfield, US`.

## How it works

The deterministic, context-aware parser identifies weather, news, or both. A LangChain `RunnableLambda` routes the request into a `RunnableBranch`; `RunnableParallel` runs both branches when needed. LangChain `StructuredTool` wrappers call the specialized weather and news agents. This is rule-based orchestration, **not an LLM or reasoning model**; use explicit wording when phrasing is not recognized.

Each agent launches its fixed local MCP server as a subprocess and uses the official MCP Python SDK over stdio to initialize, discover tools, validate inputs, and call them. The weather server is a small project-local MCP implementation backed by Open-Meteo geocoding and forecast APIs, **not** an upstream Open-Meteo MCP server. The news server is a project-local MCP implementation backed by Google News public RSS. HTTP is used inside these MCP servers only; the app accesses both services through the MCP protocol. Each subprocess is closed after the request, with bounded MCP and HTTP timeouts. Each service reports failures separately, so the other can still return results.

**Approved assignment departure:** Google News RSS is not GNews.io and is not one of the three named news APIs (TheNewsAPI, GNews.io, NewsAPI). The user explicitly chose it because all three named APIs require an API token/key, even on their free tiers. Sources: [TheNewsAPI documentation](https://www.thenewsapi.com/documentation), [GNews authentication](https://docs.gnews.io/authentication), [NewsAPI authentication](https://newsapi.org/docs/authentication). [Google News RSS](https://news.google.com/rss) has no key requirement for these public feeds.

## Assumptions and limitations

- The RSS feed defaults to US English; results and availability depend on Google and publishers. Publication times are displayed, but neither current availability nor instant freshness is guaranteed. Only provider descriptions are displayed; no summary is invented. Titles/descriptions are rendered as text, markup is stripped, and only HTTP(S) story links are accepted.
- Open-Meteo's free API is for non-commercial use, subject to its [terms](https://open-meteo.com/en/terms). Current values are model-based. Tomorrow uses the location's timezone. The maximum hourly **precipitation** probability may include rain, showers, and snow; it is not a probability specifically of rain or a guarantee. Rain plus showers is a forecast amount in mm.
- The simple parser is English-oriented and may not understand complicated or implicit phrasing. Geocoding ranks matches; close-name matches may require a country or region. A supplied region/country must match the provider's returned name or code. If the input is unclear, clarify or rephrase; no external model is used.
- Weather and news can fail because of networking, provider outages, rate limits, or changed feeds. Check the internet connection and try again. No cached or fabricated results are substituted. History is session-only.

## Checks and packaging

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p 'test_*.py' -v
.\.venv\Scripts\python.exe tests\live_mcp.py weather
.\.venv\Scripts\python.exe tests\live_mcp.py news
.\.venv\Scripts\python.exe package_project.py
```

The live tests contact both providers. The packaging script writes `dist/epam-module5-weather-news.zip`, excluding Git metadata, the virtual environment, caches, and secrets.

## Screencast checklist

1. Show the VS Code project and F5 launch, then a current weather request and a tomorrow follow-up.
2. Show headlines, a topic query, a combined request, and the clear-chat button.
3. Briefly show the two local MCP servers, LangChain routing, and the keyless setup.
4. Upload the recording publicly and replace the placeholder in `video_link.txt` with its actual URL. Re-run the packaging script. No recording URL has been supplied yet.
