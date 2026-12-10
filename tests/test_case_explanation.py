
from app.llm import explain_commission_case


def main():

    # Sample case result produced by the Python policy engine.
    # Rahul's recorded commission is intentionally incorrect
    # to demonstrate discrepancy explanation.

    case_result = {
        "employee_name": "Rahul",
        "commission_month": "December",
        "commission_year": 2026,
        "sales_amount": 120000,
        "recorded_commission": 10000,
        "expected_commission": 12000,
        "commission_rate": "10%",
        "eligibility": "Eligible",
        "validation": "DISCREPANCY FOUND",
        "difference": -2000,
        "reason": "Sales qualify for a 10% commission rate.",
        "action": "Human compensation analyst review required.",
        "policy_version": "2.0"
    }

    print("\nGenerating AI commission explanation...\n")

    explanation = explain_commission_case(case_result)

    print("=" * 60)
    print("AI COMMISSION CASE EXPLANATION")
    print("=" * 60)
    print(explanation)


if __name__ == "__main__":
    main()
