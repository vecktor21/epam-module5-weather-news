from dataclasses import asdict

from langchain_core.runnables import RunnableBranch, RunnableLambda, RunnableParallel
from langchain_core.tools import StructuredTool

from agents.news import news
from agents.router import route
from agents.weather import weather

weather_tool = StructuredTool.from_function(weather)
news_tool = StructuredTool.from_function(news)


def _weather(request):
    return weather_tool.invoke({"request": request})


def _news(request):
    return news_tool.invoke({"request": request})


weather_chain = RunnableLambda(_weather)
news_chain = RunnableLambda(_news)
dispatch = RunnableBranch(
    (lambda request: request["weather"] and request["news"], RunnableParallel(weather=weather_chain, news=news_chain)),
    (lambda request: request["weather"], RunnableLambda(lambda request: {"weather": weather_chain.invoke(request)})),
    RunnableLambda(lambda request: {"news": news_chain.invoke(request)}),
)
parse = RunnableLambda(lambda payload: asdict(route(payload["text"], payload["context"])))


def respond(text: str, context: dict) -> dict:
    request = parse.invoke({"text": text, "context": context})
    if request["clarification"]:
        if request["weather"] and not request["city"]:
            context["pending"] = "city"
            context["pending_news"] = request["news"]
            context["pending_topic"] = request["topic"]
            context["pending_tomorrow"] = request["tomorrow"]
        return {"clarification": request["clarification"]}
    if context.get("pending") == "city" and request["weather"]:
        request["news"] = request["news"] or context.pop("pending_news", False)
        request["topic"] = request["topic"] or context.pop("pending_topic", "")
        request["tomorrow"] = request["tomorrow"] or context.pop("pending_tomorrow", False)
    context["pending"] = ""
    if request["weather"]:
        context["city"] = request["city"]
    if request["news"]:
        context["topic"] = request["topic"]
    context["last_intent"] = "both" if request["weather"] and request["news"] else "weather" if request["weather"] else "news"
    result = dispatch.invoke(request)
    weather_error = result.get("weather", {}).get("error", "")
    if weather_error.startswith(("That city is ambiguous", "No matching city")):
        context["pending"] = "city"
        context["city"] = ""
    return result
