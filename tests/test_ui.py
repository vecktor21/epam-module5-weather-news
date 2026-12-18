import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


class ChatUITests(unittest.TestCase):
    def test_chat_history_and_clear(self):
        app = AppTest.from_file("app.py", default_timeout=20).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.chat_input), 1)
        with patch("agents.orchestrator.respond", return_value={"clarification": "Which city?"}):
            app.chat_input[0].set_value("weather").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.chat_message), 2)
        self.assertIn("Which city?", [item.value for item in app.markdown])
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.chat_message), 0)

    def test_results_and_follow_up(self):
        app = AppTest.from_file("app.py", default_timeout=20).run()
        current = {"location": "London, UK", "tomorrow": False, "data": {"timezone": "Europe/London", "current": {"time": "2026-12-17T12:00", "weather_code": 2, "temperature_2m": 8, "apparent_temperature": 6, "relative_humidity_2m": 80, "wind_speed_10m": 10}}}
        forecast = {"location": "London, UK", "tomorrow": True, "data": {"timezone": "Europe/London", "daily_units": {"temperature_2m_max": "°C"}, "daily": {"time": ["2026-12-17", "2026-12-18"], "weather_code": [2, 3], "temperature_2m_max": [10, 9], "temperature_2m_min": [4, 3], "precipitation_probability_max": [30, 60], "rain_sum": [0, 2], "showers_sum": [0, 1]}}}
        stories = {"articles": [{"title": "Sample headline", "source": "Example", "published": "Today", "description": "Provider text", "url": "https://example.com"}]}
        with patch("agents.orchestrator.weather_tool") as weather_tool, patch("agents.orchestrator.news_tool") as news_tool:
            weather_tool.invoke.side_effect = [current, forecast]
            news_tool.invoke.return_value = stories
            app.chat_input[0].set_value("weather in London and news about space").run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.metric), 3)
            self.assertIn("Sample headline", [item.value for item in app.text])
            app.chat_input[0].set_value("and tomorrow?").run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.chat_message), 4)
            self.assertIn("60%", [item.value for item in app.metric])
