"""One more check of the shared core, for a number between zero and one."""

import unittest
from decimal import Decimal

from helpers import money


class PositiveTest(unittest.TestCase):
    def test_a_number_between_zero_and_one_is_positive(self):
        self.assertEqual(money.positive("0.5"), Decimal("0.5"))
        self.assertEqual(money.positive(1), Decimal(1))


if __name__ == "__main__":
    unittest.main()
