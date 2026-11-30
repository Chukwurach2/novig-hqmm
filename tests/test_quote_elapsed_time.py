import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from zoneinfo import ZoneInfo
from hqmm.schemas import Quote
from hqmm.quoting import quote_binary
from hqmm.edge import Costs
from hqmm.paper import PaperBroker


class QuoteElapsedTime(unittest.TestCase):
    def setUp(self):
        self.zone = ZoneInfo('America/New_York')

    def test_absolute_future_expiry_is_valid_despite_backward_wall_clock(self):
        created = datetime(2026, 11, 1, 1, 45, tzinfo=self.zone, fold=0)
        expires = datetime(2026, 11, 1, 1, 15, tzinfo=self.zone, fold=1)
        Quote('m', 'A', D('.4'), 2, created, expires)

    def test_absolute_past_expiry_rejected_despite_forward_wall_clock(self):
        created = datetime(2026, 11, 1, 1, 15, tzinfo=self.zone, fold=1)
        expires = datetime(2026, 11, 1, 1, 45, tzinfo=self.zone, fold=0)
        with self.assertRaisesRegex(ValueError, 'expiry'):
            Quote('m', 'A', D('.4'), 2, created, expires)

    def test_equal_absolute_instant_rejected_across_zones(self):
        created = datetime(2026, 11, 1, 1, 15, tzinfo=self.zone, fold=1)
        with self.assertRaisesRegex(ValueError, 'expiry'):
            Quote('m', 'A', D('.4'), 2, created, created.astimezone(timezone.utc))

    def test_quote_ttl_is_elapsed_seconds_at_each_clock_boundary(self):
        cases = [datetime(2026, 11, 1, 1, 59, 55, tzinfo=self.zone, fold=0),
                 datetime(2026, 11, 1, 1, 15, tzinfo=self.zone, fold=1),
                 datetime(2026, 3, 8, 1, 59, 55, tzinfo=self.zone),
                 datetime(2026, 7, 1, 12, tzinfo=self.zone)]
        for now in cases:
            with self.subTest(now=now.isoformat(), fold=now.fold):
                quotes = quote_binary('m', {'A': D('.6'), 'B': D('.4')}, {}, now, Costs(), ttl=10)
                self.assertEqual(len(quotes), 2)
                for q in quotes:
                    self.assertEqual(q.created_at, now)
                    self.assertEqual(q.expires_at.timestamp() - q.created_at.timestamp(), 10)

    def test_no_fill_at_or_after_elapsed_expiry_across_fallback(self):
        now = datetime(2026, 11, 1, 1, 59, 55, tzinfo=self.zone, fold=0)
        quote = quote_binary('m', {'A': D('.6'), 'B': D('.4')}, {}, now, Costs(), size=3, ttl=10)[0]
        broker = PaperBroker(D(1))
        broker.replace([quote], queue_ahead=0, latency_seconds=0)
        instant = now.astimezone(timezone.utc)
        self.assertEqual(broker.sell_flow('m', quote.outcome_id, D('.001'), 1, instant+timedelta(seconds=9))[0]['contracts'], 1)
        before = broker.cash
        self.assertEqual(broker.sell_flow('m', quote.outcome_id, D('.001'), 1, instant+timedelta(seconds=10)), [])
        self.assertEqual(broker.sell_flow('m', quote.outcome_id, D('.001'), 1, instant+timedelta(seconds=11)), [])
        self.assertEqual(broker.cash, before)


if __name__ == '__main__':
    unittest.main()
