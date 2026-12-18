import re
from dataclasses import dataclass


@dataclass
class Request:
    weather: bool = False
    news: bool = False
    city: str = ""
    topic: str = ""
    tomorrow: bool = False
    clarification: str = ""


WEATHER = re.compile(r"\b(weather|temperature|forecast|rain|raining|sunny|snow|wind|humidity)\b", re.I)
NEWS = re.compile(r"\b(news|headlines|headline|articles|stories)\b", re.I)
TOMORROW = re.compile(r"\b(tomorrow|next day)\b", re.I)


def clean_part(value: str) -> str:
    value = re.split(r"\s+(?:and|also|plus)\s+(?=(?:the\s+)?(?:weather|news|headlines|forecast|rain)\b)", value, flags=re.I)[0]
    value = re.sub(r"\s+(?:today|tomorrow|right now|please|currently)\b.*$", "", value, flags=re.I)
    return value.strip(" \t?.!,;:")


def route(text: str, context: dict) -> Request:
    text = " ".join(text.strip().split())
    if not text:
        return Request(clarification="Please ask about weather, news, or both.")
    news_topic = re.search(r"\b(?:news|articles|stories|headlines|headline)\s+(?:about|on|for|regarding)\s+(.+)", text, re.I)
    if not news_topic:
        news_topic = re.search(r"\b(?:about|on)\s+(.+?)\s+(?:news|headlines|headline|stories)\b", text, re.I)
    weather_text = text
    if news_topic:
        topic_text = news_topic.group(1)
        separator = re.search(r"\s+(?:and|also|plus)\s+(?=(?:the\s+)?(?:weather|news|headlines|forecast|rain)\b)", topic_text, re.I)
        topic_end = news_topic.start(1) + separator.start() if separator else news_topic.end(1)
        weather_text = text[:news_topic.start(1)] + text[topic_end:]
    weather = bool(WEATHER.search(weather_text))
    news = bool(NEWS.search(text))
    tomorrow = bool(TOMORROW.search(weather_text))
    follow = re.match(r"^(?:and\s+)?(?:what|how)\s+about\s+(.+?)\??$", text, re.I)
    pending = context.get("pending", "")
    previous = context.get("last_intent", "")
    if not weather and not news:
        if pending == "city":
            weather = True
        elif tomorrow and previous in {"weather", "both"}:
            weather = True
        elif follow and previous in {"weather", "news"}:
            weather, news = previous == "weather", previous == "news"
        else:
            return Request(clarification="Would you like weather, news, or both? For example: weather in New York.")
    city = ""
    topic = ""
    if weather:
        match = re.search(r"\b(?:in|for|at)\s+(.+)", weather_text, re.I)
        if match:
            city = clean_part(match.group(1))
            if NEWS.search(city):
                city = ""
        elif follow and not NEWS.search(follow.group(1)):
            city = clean_part(follow.group(1))
        elif pending == "city" and not WEATHER.search(text):
            city = clean_part(text)
        if city.lower() in {"today", "tomorrow", "me", "the world", "there", "here"}:
            city = ""
        city = city or context.get("city", "")
    if news:
        if news_topic:
            topic = clean_part(news_topic.group(1))
        elif follow and not weather:
            topic = clean_part(follow.group(1))
        elif re.search(r"\b(?:more|latest|updates?)\b", text, re.I) and not re.search(r"\b(?:top|headlines)\b", text, re.I):
            topic = context.get("topic", "")
    if weather and not city:
        return Request(weather=weather, news=news, topic=topic, tomorrow=tomorrow, clarification="Which city should I use for the weather? You can include a country, for example Springfield, US.")
    return Request(weather=weather, news=news, city=city, topic=topic, tomorrow=tomorrow)
