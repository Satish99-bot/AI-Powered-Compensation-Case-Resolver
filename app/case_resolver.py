from app.policy_engine import (
    calculate_commission,
    validate_commission
)


def resolve_commission_case(record, policy):
    """
    Resolve one employee's commission case using
    database information and the active policy.
    """

    sales_amount = record["sales_amount"]
    recorded_commission = record["recorded_commission"]

    calculation = calculate_commission(
        sales_amount,
        policy
    )

    expected_commission = calculation["expected_commission"]

    validation = validate_commission(
        expected_commission,
        recorded_commission
    )

    return {
        "employee_name": record["employee_name"],
        "commission_month": record["commission_month"],
        "commission_year": record["commission_year"],
        "sales_amount": sales_amount,
        "recorded_commission": recorded_commission,
        "expected_commission": expected_commission,
        "commission_rate": calculation["commission_rate"],
        "eligibility": calculation["eligibility"],
        "reason": calculation["reason"],
        "difference": validation["difference"],
        "validation": validation["validation"],
        "action": validation["action"],
        "policy_version": policy["policy_version"],
        "minimum_sales": policy["eligibility"]["minimum_monthly_sales"]
    }