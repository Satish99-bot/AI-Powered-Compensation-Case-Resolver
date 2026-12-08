import unittest
from decimal import Decimal

from app.policy_engine import load_policy_config
from app.case_resolver import resolve_commission_case


class TestCaseResolver(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.policy = load_policy_config()

    def create_record(self, name, sales, commission):
        return {
            "employee_name": name,
            "commission_month": "December",
            "commission_year": 2026,
            "sales_amount": Decimal(str(sales)),
            "recorded_commission": Decimal(str(commission))
        }

    def test_kiran_case(self):
        record = self.create_record("Kiran", 80000, 0)

        result = resolve_commission_case(record, self.policy)

        self.assertEqual(
            result["expected_commission"],
            Decimal("0.00")
        )
        self.assertEqual(result["eligibility"], "Not Eligible")
        self.assertEqual(result["validation"], "COMMISSION MATCHES")

    def test_rahul_case(self):
        record = self.create_record("Rahul", 120000, 12000)

        result = resolve_commission_case(record, self.policy)

        self.assertEqual(
            result["expected_commission"],
            Decimal("12000.00")
        )
        self.assertEqual(result["validation"], "COMMISSION MATCHES")

    def test_discrepancy_case(self):
        record = self.create_record("Rahul", 120000, 10000)

        result = resolve_commission_case(record, self.policy)

        self.assertEqual(
            result["difference"],
            Decimal("-2000.00")
        )
        self.assertEqual(result["validation"], "DISCREPANCY FOUND")
        self.assertIn("Human", result["action"])


if __name__ == "__main__":
    unittest.main()