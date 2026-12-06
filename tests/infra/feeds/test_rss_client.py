import unittest
from unittest import mock

from infra.feeds.rss_client import RssClient

XML = b"""<?xml version="1.0"?>
<rss version="2.0"><channel><title>Blog</title>
  <item><title>Livelo &amp; LATAM Pass: 100% de b\xc3\xb4nus</title>
        <link>https://blog/1</link><pubDate>Sat, 05 Dec 2026</pubDate></item>
  <item><title>Insecure link</title><link>http://blog/2</link></item>
  <item><title></title><link>https://blog/3</link></item>
</channel></rss>"""


class TestRssClient(unittest.TestCase):
    def test_parses_valid_items_only(self):
        promotions = RssClient.parse(XML, "https://feed")

        self.assertEqual(len(promotions), 1)
        self.assertEqual(promotions[0].title, "Livelo & LATAM Pass: 100% de bônus")
        self.assertEqual(promotions[0].link, "https://blog/1")

    def test_rejects_non_https_feed(self):
        with self.assertRaises(ValueError):
            RssClient().fetch("http://feed")

    @mock.patch("infra.feeds.rss_client.urllib.request.urlopen")
    def test_fetch_uses_timeout_and_user_agent(self, urlopen):
        urlopen.return_value.__enter__.return_value.read.return_value = XML

        RssClient(timeout=5).fetch("https://feed")

        req = urlopen.call_args.args[0]
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 5)
        self.assertIn("radar-milhas", req.get_header("User-agent"))


if __name__ == "__main__":
    unittest.main()
