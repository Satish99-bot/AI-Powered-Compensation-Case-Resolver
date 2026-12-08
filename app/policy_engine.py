
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

POLICY_CONFIG_FILE = (
    BASE_DIR / "policies" / "commission_policy.json"
)


def load_policy_config():
    """
    Load commission rules from the JSON policy file.
    """

    if not POLICY_CONFIG_FILE.exists():
        raise FileNotFoundError(
            f"Policy configuration not found: {POLICY_CONFIG_FILE}"
        )

    with open(POLICY_CONFIG_FILE, "r", encoding="utf-8") as file:
        policy = json.load(file)

    required_sections = [
        "eligibility",
        "commission_rates",
        "approval_rules"
    ]

    for section in required_sections:
        if section not in policy:
            raise ValueError(
                f"Missing policy section: {section}"
            )

    return policy


def calculate_commission(sales_amount, policy):
    """
    Calculate commission using the loaded policy rules.
    """

    sales_amount = Decimal(str(sales_amount))

    minimum_sales = Decimal(
        policy["eligibility"]["minimum_monthly_sales"]
    )

    standard_limit = Decimal(
        policy["commission_rates"]["standard"][
            "maximum_sales_inclusive"
        ]
    )

    standard_rate = Decimal(
        policy["commission_rates"]["standard"]["rate"]
    )

    high_rate = Decimal(
        policy["commission_rates"]["high"]["rate"]
    )

    if sales_amount < minimum_sales:
        expected_commission = Decimal("0.00")
        commission_rate = Decimal("0.00")
        eligibility = "Not Eligible"

        reason = (
            f"Sales are below the minimum requirement "
            f"of Rs. {minimum_sales:,.2f}."
        )

    elif sales_amount <= standard_limit:
        commission_rate = standard_rate

        expected_commission = (
            sales_amount * commission_rate
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        eligibility = "Eligible"

        reason = (
            f"Sales qualify for the standard commission "
            f"rate of {standard_rate * 100}%."
        )

    else:
        commission_rate = high_rate

        expected_commission = (
            sales_amount * commission_rate
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        eligibility = "Eligible"

        reason = (
            f"Sales qualify for the high commission "
            f"rate of {high_rate * 100}%."
        )

    return {
        "expected_commission": expected_commission,
        "commission_rate": commission_rate,
        "eligibility": eligibility,
        "reason": reason
    }


def validate_commission(
    expected_commission,
    recorded_commission
):
    """
    Compare expected commission with recorded commission.
    """

    expected_commission = Decimal(
        str(expected_commission)
    )

    recorded_commission = Decimal(
        str(recorded_commission)
    )

    difference = (
        recorded_commission - expected_commission
    ).quantize(Decimal("0.01"))

    if difference == Decimal("0.00"):
        validation = "COMMISSION MATCHES"

        action = "No further action required."

    else:
        validation = "DISCREPANCY FOUND"

        action = (
            "Human compensation analyst review required."
        )

    return {
        "difference": difference,
        "validation": validation,
        "action": action
    }
