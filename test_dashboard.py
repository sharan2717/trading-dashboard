import sys
import unittest
from unittest.mock import MagicMock

mt5 = MagicMock()
sys.modules["MetaTrader5"] = mt5
try:
    from app import create_app
    from config import SYMBOLS
finally:
    del sys.modules["MetaTrader5"]


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app(SYMBOLS[:2]).test_client()
        mt5.terminal_info.return_value.connected = True
        mt5.symbol_info.return_value.digits = 5

    def test_page(self):
        page = self.client.get("/dashboard/").get_data(as_text=True)
        self.assertEqual(page.count('class="chart"'), 2)
        self.assertIn("US500.std unavailable", page)
        self.assertEqual(page.count("<img"), 2)
        for path in [
            "/static/dashboard.css",
            "/static/dashboard.js",
            "/dashboard/plotly.js",
        ]:
            with self.client.get(path) as response:
                self.assertEqual(response.status_code, 200)

    def test_refresh(self):
        mt5.copy_rates_from_pos.side_effect = [
            [dict(time=100, open=2, high=4, low=1, close=3)],
            None,
        ]
        figures = self.client.get("/dashboard/data").get_json()["figures"]
        self.assertEqual(figures[0]["data"][0]["type"], "candlestick")
        self.assertIn("3.00000", figures[0]["layout"]["title"]["text"])
        self.assertIn("No data", figures[1]["layout"]["title"]["text"])

    def test_disconnected(self):
        mt5.terminal_info.return_value.connected = False
        with self.assertLogs("app", level="ERROR"):
            self.assertEqual(self.client.get("/dashboard/data").status_code, 503)
