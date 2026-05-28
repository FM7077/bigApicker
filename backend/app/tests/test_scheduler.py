import unittest
from datetime import datetime

from app.jobs.scheduler import is_trading_time


class SchedulerTest(unittest.TestCase):
    def test_trading_time(self) -> None:
        self.assertTrue(is_trading_time(datetime(2026, 5, 28, 10, 0)))
        self.assertTrue(is_trading_time(datetime(2026, 5, 28, 14, 30)))
        self.assertFalse(is_trading_time(datetime(2026, 5, 28, 20, 0)))


if __name__ == "__main__":
    unittest.main()
