import unittest
from unittest.mock import AsyncMock, patch
from contextlib import asynccontextmanager

from agents import orchestrator
from agents.news import news
from agents.weather import weather
from mcp_config.news_server import clean, safe_url


class OrchestrationTests(unittest.TestCase):
    def test_langchain_both_and_partial_failure(self):
        with patch("agents.orchestrator.weather_tool") as weather_mock, patch("agents.orchestrator.news_tool") as news_mock:
            weather_call, news_call = weather_mock.invoke, news_mock.invoke
            weather_call.return_value = {"error": "offline"}
            news_call.return_value = {"articles": [{"title": "A"}]}
            result = orchestrator.respond("weather in London and news about space", {})
        self.assertEqual(result["weather"]["error"], "offline")
        self.assertEqual(result["news"]["articles"][0]["title"], "A")
        self.assertEqual(weather_call.call_count, 1)
        self.assertEqual(news_call.call_count, 1)

    def test_news_about_weather_dispatches_without_city(self):
        with patch("agents.orchestrator.weather_tool") as weather_mock, patch("agents.orchestrator.news_tool") as news_mock:
            news_mock.invoke.return_value = {"articles": [{"title": "Weather news"}]}
            context = {}
            result = orchestrator.respond("news about weather", context)
        weather_mock.invoke.assert_not_called()
        self.assertEqual(news_mock.invoke.call_args.args[0]["request"]["topic"], "weather")
        self.assertEqual(result["news"]["articles"][0]["title"], "Weather news")
        self.assertEqual(context["last_intent"], "news")

    def test_pending_and_followups(self):
        context = {}
        with patch("agents.orchestrator.weather_tool") as weather_mock, patch("agents.orchestrator.news_tool") as news_mock:
            weather_call, news_call = weather_mock.invoke, news_mock.invoke
            weather_call.return_value = news_call.return_value = {"ok": True}
            self.assertIn("clarification", orchestrator.respond("weather tomorrow and news about space", context))
            orchestrator.respond("New York", context)
            self.assertTrue(weather_call.call_args.args[0]["request"]["tomorrow"])
            self.assertEqual(news_call.call_args.args[0]["request"]["topic"], "space")
            orchestrator.respond("weather in London", context)
            orchestrator.respond("and tomorrow?", context)
            self.assertEqual(weather_call.call_args.args[0]["request"]["city"], "London")

    def test_failures_are_readable(self):
        def fail(coroutine):
            coroutine.close()
            raise OSError("unreachable")

        with patch("agents.weather.run_async", side_effect=fail):
            result = weather({"city": "Paris", "tomorrow": False})
            self.assertIn("temporarily unavailable", result["error"])
        with patch("agents.news.run_async", side_effect=fail):
            result = news({"topic": ""})
            self.assertIn("temporarily unavailable", result["error"])

    def test_ambiguous_city(self):
        from agents.weather import retrieve
        from mcp_config.client import run_async

        @asynccontextmanager
        async def fake_connect(service):
            yield object(), {}

        locations = {"results": [{"name": "Springfield", "country": "United States", "admin1": "Illinois", "population": 100000}, {"name": "Springfield", "country": "United States", "admin1": "Massachusetts", "population": 90000}]}
        with patch("agents.weather.connect", fake_connect), patch("agents.weather.call", new=AsyncMock(return_value=locations)):
            result = run_async(retrieve("Springfield", False))
        self.assertIn("ambiguous", result["error"])
        self.assertIn("Illinois", result["error"])

    def test_safe_rss(self):
        self.assertEqual(clean("Hello <b>world</b><script>bad</script>"), "Hello world")
        self.assertEqual(safe_url("javascript:alert(1)"), "")
        self.assertEqual(safe_url("https://user:pass@example.com"), "")
        self.assertEqual(safe_url("https://example.com/story"), "https://example.com/story")


if __name__ == "__main__":
    unittest.main()
