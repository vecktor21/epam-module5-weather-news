import unittest

from agents.router import route


class RouterTests(unittest.TestCase):
    def test_weather_multiword(self):
        request = route("What's the weather in New York City?", {})
        self.assertTrue(request.weather)
        self.assertEqual(request.city, "New York City")

    def test_news(self):
        request = route("Latest news about artificial intelligence", {})
        self.assertTrue(request.news)
        self.assertEqual(request.topic, "artificial intelligence")
        self.assertEqual(route("Top headlines", {}).topic, "")

    def test_weather_terms_in_news_topics(self):
        for text, topic in (("news about weather", "weather"), ("news about rain", "rain"), ("headlines about snow", "snow"), ("headline about rain", "rain"), ("news about the weather in London", "the weather in London"), ("on rain news", "rain")):
            with self.subTest(text=text):
                request = route(text, {})
                self.assertTrue(request.news)
                self.assertFalse(request.weather)
                self.assertFalse(request.clarification)
                self.assertEqual(request.topic, topic)

    def test_both(self):
        for text, city, topic in (
            ("Weather in London and news about space", "London", "space"),
            ("news about London and weather in Paris", "Paris", "London"),
            ("news about rain in London and weather in Paris", "Paris", "rain in London"),
            ("weather in London and news about rain", "London", "rain"),
        ):
            with self.subTest(text=text):
                request = route(text, {})
                self.assertTrue(request.weather and request.news)
                self.assertEqual((request.city, request.topic), (city, topic))
                self.assertFalse(request.clarification)

    def test_context(self):
        context = {"last_intent": "weather", "city": "New York"}
        self.assertTrue(route("and tomorrow?", context).tomorrow)
        self.assertEqual(route("and tomorrow?", context).city, "New York")
        self.assertEqual(route("what about Paris?", context).city, "Paris")
        self.assertEqual(route("what about sports?", {"last_intent": "news"}).topic, "sports")
        self.assertEqual(route("more news", {"last_intent": "news", "topic": "climate"}).topic, "climate")

    def test_missing_and_ambiguous(self):
        self.assertTrue(route("weather", {}).clarification)
        self.assertTrue(route("Paris", {}).clarification)
        self.assertEqual(route("Paris", {"pending": "city"}).city, "Paris")


if __name__ == "__main__":
    unittest.main()
