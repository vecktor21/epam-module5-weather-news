import streamlit as st

from agents.orchestrator import respond

st.set_page_config(page_title="Weather & News", page_icon="◉", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
.stApp { background: #f5f7f4; color: #152d29; font-family: 'DM Sans', sans-serif; }
.block-container { max-width: 890px; padding-top: 3.3rem; padding-bottom: 8rem; }
h1, h2, h3 { font-family: 'Manrope', sans-serif; letter-spacing: -.035em; }
.eyebrow { color: #427d6c; font-size: .7rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; }
.hero { font-family: 'Manrope', sans-serif; font-size: 3.1rem; line-height: 1.1; font-weight: 800; letter-spacing: -.06em; color: #173a32; margin: .6rem 0 .8rem; }
.intro { color: #657a73; font-size: 1.03rem; max-width: 600px; line-height: 1.6; }
.hint { border: 1px solid #dce8e0; background: #edf4ee; border-radius: 14px; padding: 1rem 1.2rem; color: #58736a; font-size: .87rem; line-height: 1.8; margin: 1.8rem 0; }
[data-testid="stChatMessage"] { border: 1px solid #e3ebe5; background: #fff; border-radius: 16px; margin-bottom: .8rem; }
[data-testid="stMetric"] { background: #f3f8f3; border-radius: 12px; padding: .8rem; }
[data-testid="stChatInput"] { border-radius: 18px; }
[data-testid="stLinkButton"] a { border-radius: 99px; border-color: #b9d3c2; color: #245e4c; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="eyebrow">Your daily briefing · No API key needed</div><div class="hero">A little more<br>in the know.</div><div class="intro">Weather where you are. Stories from around the world. Just ask, and we’ll bring them together.</div>', unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.context = {}

header, action = st.columns([4, 1])
with header:
    st.markdown("#### Your conversation")
with action:
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.context = {}
        st.rerun()

if not st.session_state.messages:
    st.markdown('<div class="hint"><strong>Try asking</strong><br>“Weather in New York City” &nbsp; · &nbsp; “Will it rain tomorrow in Paris?”<br>“Latest headlines” &nbsp; · &nbsp; “Weather in London and news about space”</div>', unsafe_allow_html=True)
    st.caption("Follow up with “and tomorrow?” or “what about Paris?”")

CODES = {0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast", 45: "Fog", 48: "Rime fog", 51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle", 56: "Freezing drizzle", 57: "Heavy freezing drizzle", 61: "Light rain", 63: "Rain", 65: "Heavy rain", 66: "Freezing rain", 67: "Heavy freezing rain", 71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains", 80: "Light showers", 81: "Showers", 82: "Heavy showers", 85: "Snow showers", 86: "Heavy snow showers", 95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with heavy hail"}


def show_weather(result):
    st.markdown("#### Weather")
    if "error" in result:
        st.warning(result["error"])
        return
    data = result["data"]
    st.text(result["location"])
    if result["tomorrow"]:
        daily = data["daily"]
        units = data.get("daily_units", {})
        index = 1
        st.text(f"Tomorrow · {daily['time'][index]} · {data.get('timezone', 'local time')}")
        st.text(CODES.get(daily["weather_code"][index], "Conditions unavailable"))
        columns = st.columns(3)
        columns[0].metric("High / low", f"{daily['temperature_2m_max'][index]} / {daily['temperature_2m_min'][index]} {units.get('temperature_2m_max', '°C')}")
        probability = daily['precipitation_probability_max'][index]
        rain = daily['rain_sum'][index]
        showers = daily['showers_sum'][index]
        columns[1].metric("Max precipitation chance", f"{probability}%" if probability is not None else "Unavailable")
        columns[2].metric("Rain + showers", f"{rain + showers:g} mm" if rain is not None and showers is not None else "Unavailable")
        st.caption("Precipitation probability includes rain, showers and snow; it is the maximum hourly chance, not a guaranteed outcome.")
    else:
        current = data["current"]
        st.text(f"{CODES.get(current.get('weather_code'), 'Conditions unavailable')} · {current.get('time', '')} · {data.get('timezone', 'local time')}")
        columns = st.columns(3)
        columns[0].metric("Temperature", f"{current.get('temperature_2m', '—')} °C")
        columns[1].metric("Feels like", f"{current.get('apparent_temperature', '—')} °C")
        columns[2].metric("Humidity", f"{current.get('relative_humidity_2m', '—')}%")
        st.caption(f"Wind: {current.get('wind_speed_10m', '—')} km/h · Open-Meteo model-based current conditions")


def show_news(result):
    st.markdown("#### News")
    if "error" in result:
        st.warning(result["error"])
        return
    st.caption("Google News RSS · US / English feed · publication times shown; feed availability may be delayed")
    if not result.get("articles"):
        st.info("No matching articles were returned. Try another topic.")
    for article in result.get("articles", []):
        with st.container(border=True):
            st.text(article.get("title", "Untitled"))
            st.text(f"{article.get('source', 'Unknown source')} · {article.get('published', 'Time not provided')}")
            if article.get("description") and article["description"] != article.get("title"):
                st.text(article["description"])
            if article.get("url"):
                st.link_button("Read story ↗", article["url"])


def show_reply(result):
    if "clarification" in result:
        st.write(result["clarification"])
    if "weather" in result:
        show_weather(result["weather"])
    if "news" in result:
        show_news(result["news"])


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            st.text(message["content"])
        else:
            show_reply(message["content"])

if prompt := st.chat_input("Ask about weather, news, or both…"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.text(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Putting your briefing together…"):
            answer = respond(prompt, st.session_state.context)
        show_reply(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
