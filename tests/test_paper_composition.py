import copy
import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from zoneinfo import ZoneInfo

from hqmm.paper import PaperBroker
from hqmm.schemas import Quote


class PaperComposition(unittest.TestCase):
    def test_reservation_partial_fills_push_and_reuse_preserve_fee_cost(self):
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        def quote(price, count):
            return Quote('m', 'A', D(price), count, now, now + timedelta(seconds=20))
        broker = PaperBroker(D('1.01'), reserve_fee=D('.01'))
        broker.replace([quote('.5', 100)], queue_ahead=0, latency_seconds=0)
        broker.sell_flow('m', 'A', D('.5'), 50, now, D('.01'))
        broker.replace([quote('.6', 100)], queue_ahead=0, latency_seconds=0)
        broker.sell_flow('m', 'A', D('.6'), 100, now + timedelta(seconds=1), D('.01'))
        self.assertEqual(broker.cash, D('.145'))
        self.assertEqual(broker._fill_basis[('m', 'A')], (150, D('.85')))
        before = copy.deepcopy(broker.__dict__)
        with self.assertRaisesRegex(ValueError, 'chronological'):
            broker.sell_flow('m', 'A', D('.5'), 100, now, D('.01'))
        self.assertEqual(broker.__dict__, before)
        broker.settle_push('m')
        self.assertEqual(broker.cash, D('.995'))
        self.assertEqual(broker.fees_usd, D('.015'))
        self.assertEqual(broker._fill_basis, {})
        self.assertEqual(broker.inventory, {})
        self.assertEqual(broker.orders, [])
        other = Quote('other', 'B', D('.5'), 100, now, now + timedelta(seconds=20))
        broker.replace([other], queue_ahead=0, latency_seconds=0)
        self.assertEqual(broker.sell_flow('other', 'B', D('.5'), 100,
                                         now + timedelta(seconds=2), D('.01'))[0]['contracts'], 100)
        broker.settle('other', {'B': D(1)})
        self.assertEqual(broker.cash, D('1.485'))
        self.assertEqual(broker._fill_basis, {})

    def test_repeated_wall_clock_hour_uses_absolute_time(self):
        zone = ZoneInfo('America/New_York')
        first = datetime(2026, 11, 1, 1, 45, tzinfo=zone, fold=0)
        later = datetime(2026, 11, 1, 1, 15, tzinfo=zone, fold=1)
        broker = PaperBroker(D(1))
        broker.sell_flow('m', 'A', D('.5'), 0, first)
        # The wall clock went backward; absolute time advanced by 30 minutes.
        broker.sell_flow('m', 'A', D('.5'), 0, later)
        before = copy.deepcopy(broker.__dict__)
        with self.assertRaisesRegex(ValueError, 'chronological'):
            broker.sell_flow('m', 'A', D('.5'), 0, first)
        self.assertEqual(broker.__dict__, before)


if __name__ == '__main__':
    unittest.main()
