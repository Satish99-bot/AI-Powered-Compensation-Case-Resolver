
import unittest
from decimal import Decimal

from app.policy_engine import (
    load_policy_config,
    calculate_commission,
    validate_commission
)


class TestPolicyEngine(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.policy = load_policy_config()

    def test_below_minimum_sales(self):
        result = calculate_commission(
            Decimal("80000"),
            self.policy
        )

        self.assertEqual(
            result["expected_commission"],
            Decimal("0.00")
        )

        self.assertEqual(
            result["eligibility"],
            "Not Eligible"
        )

    def test_standard_commission(self):
        result = calculate_commission(
            Decimal("120000"),
            self.policy
        )

        self.assertEqual(
            result["expected_commission"],
            Decimal("12000.00")
        )

    def test_high_commission(self):
        result = calculate_commission(
            Decimal("200000"),
            self.policy
        )

        self.assertEqual(
            result["expected_commission"],
            Decimal("24000.00")
        )

    def test_standard_rate_upper_boundary(self):
        result = calculate_commission(
            Decimal("150000"),
            self.policy
        )

        self.assertEqual(
            result["expected_commission"],
            Decimal("15000.00")
        )

    def test_commission_matches(self):
        result = validate_commission(
            Decimal("12000.00"),
            Decimal("12000.00")
        )

        self.assertEqual(
            result["validation"],
            "COMMISSION MATCHES"
        )

    def test_discrepancy_found(self):
        result = validate_commission(
            Decimal("12000.00"),
            Decimal("10000.00")
        )

        self.assertEqual(
            result["difference"],
            Decimal("-2000.00")
        )

        self.assertEqual(
            result["validation"],
            "DISCREPANCY FOUND"
        )


if __name__ == "__main__":
    unittest.main()
