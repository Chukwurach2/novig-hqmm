import copy
import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D

from hqmm.paper import PaperBroker
from hqmm.schemas import Quote


NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


def quote(outcome='A'):
    return Quote('m', outcome, D('.5'), 100, NOW, NOW + timedelta(seconds=20))


class PaperChronology(unittest.TestCase):
    def test_backward_flow_is_atomic_after_partial_queue_and_fill(self):
        broker = PaperBroker(D(1))
        broker.replace([quote()], queue_ahead=5, latency_seconds=0)
        broker.sell_flow('m', 'A', D('.5'), 15, NOW + timedelta(seconds=5), D(0))
        before = copy.deepcopy(broker.__dict__)
        with self.assertRaisesRegex(ValueError, 'chronological'):
            broker.sell_flow('m', 'A', D('.5'), 100, NOW + timedelta(seconds=4), D(0))
        self.assertEqual(broker.__dict__, before)

    def test_equal_time_records_can_fill_distinct_outcomes(self):
        broker = PaperBroker(D(1))
        broker.replace([quote('A'), quote('B')], queue_ahead=0, latency_seconds=0)
        for outcome in ('A', 'B'):
            self.assertEqual(broker.sell_flow('m', outcome, D('.5'), 100, NOW, D(0))[0]['contracts'], 100)
        self.assertEqual(broker.cash, D(0))

    def test_nonmatching_and_nonfilling_events_advance_global_clock(self):
        for market, outcome, limit in [('other', 'A', D('.5')), ('m', 'A', D('.6'))]:
            with self.subTest(market=market, limit=limit):
                broker = PaperBroker(D(1))
                broker.replace([quote()], queue_ahead=0, latency_seconds=0)
                self.assertEqual(broker.sell_flow(market, outcome, limit, 100, NOW + timedelta(seconds=5)), [])
                with self.assertRaisesRegex(ValueError, 'chronological'):
                    broker.sell_flow('m', 'A', D('.5'), 100, NOW + timedelta(seconds=4))
                self.assertEqual(broker.inventory, {})

    def test_replacement_does_not_reset_replay_clock(self):
        broker = PaperBroker(D(1))
        broker.sell_flow('other', 'A', D('.5'), 10, NOW + timedelta(seconds=5))
        broker.replace([quote()], queue_ahead=0, latency_seconds=0)
        with self.assertRaisesRegex(ValueError, 'chronological'):
            broker.sell_flow('m', 'A', D('.5'), 100, NOW + timedelta(seconds=4))
        self.assertEqual(broker.cash, D(1))

    def test_invalid_future_flow_does_not_advance_clock(self):
        broker = PaperBroker(D(1), reserve_fee=D(0))
        broker.replace([quote()], queue_ahead=0, latency_seconds=0)
        with self.assertRaises(ValueError):
            broker.sell_flow('m', 'A', D('.5'), 100, NOW + timedelta(seconds=10), D('.01'))
        self.assertEqual(broker.sell_flow('m', 'A', D('.5'), 100, NOW, D(0))[0]['contracts'], 100)


if __name__ == '__main__':
    unittest.main()
