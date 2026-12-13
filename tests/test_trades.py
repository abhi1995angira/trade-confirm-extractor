import unittest
from decimal import Decimal

from trade_confirm_extractor.trades import net_by_currency, read_trades


class TestTrade(unittest.TestCase):
    def test_get_trades(self):
        all_items = list(read_trades('trades.csv'))
        self.assertEqual(len(all_items), 7)
        self.assertEqual(all_items[0].trade_id, 1)

    def test_net_trades_by_currency(self):
        all_items = list(read_trades("trades.csv"))
        net_trades = net_by_currency(all_items)
        self.assertEqual(net_trades['CAD'], Decimal(-240))