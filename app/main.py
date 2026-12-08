
from pathlib import Path

from app.database import (
    get_employee_names,
    get_commission_record,
    test_connection
)

from app.policy_engine import (
    load_policy_config,
    calculate_commission,
    validate_commission
)


BASE_DIR = Path(__file__).resolve().parent.parent

POLICY_FILE = (
    BASE_DIR / "policies" / "commission_policy.md"
)


def load_policy_evidence():
    """
    Load the readable commission policy document.
    """

    if not POLICY_FILE.exists():
        raise FileNotFoundError(
            f"Policy evidence not found: {POLICY_FILE}"
        )

    return POLICY_FILE.read_text(encoding="utf-8")


def identify_employee(question):
    """
    Find employee name from the database.
    """

    employee_names = get_employee_names()

    for employee in employee_names:
        if employee.lower() in question.lower():
            return employee

    return None


def identify_month(question):
    """
    Identify the month mentioned by the user.
    """

    months = [
        "January", "February", "March",
        "April", "May", "June",
        "July", "August", "September",
        "October", "November", "December"
    ]

    for month in months:
        if month.lower() in question.lower():
            return month

    return None


def identify_year(question):
    """
    Identify year from question.
    Defaults to 2026.
    """

    for year in range(2020, 2031):
        if str(year) in question:
            return year

    return 2026


def process_question(question):
    """
    Retrieve employee record and resolve commission case.
    """

    employee = identify_employee(question)
    month = identify_month(question)
    year = identify_year(question)

    if employee is None:
        print("\nEmployee not found in the database.")
        return

    if month is None:
        print("\nPlease mention a valid commission month.")
        return

    record = get_commission_record(
        employee,
        month,
        year
    )

    if record is None:
        print(
            f"\nNo commission record found for "
            f"{employee} in {month} {year}."
        )
        return

    # Load policy configuration
    policy = load_policy_config()

    # Retrieve employee financial information
    sales_amount = record["sales_amount"]
    recorded_commission = record["recorded_commission"]

    # Calculate expected commission
    calculation = calculate_commission(
        sales_amount,
        policy
    )

    expected_commission = calculation[
        "expected_commission"
    ]

    # Validate commission
    validation_result = validate_commission(
        expected_commission,
        recorded_commission
    )

    # Display case result
    print("\n" + "=" * 60)
    print("          COMPENSATION CASE RESOLVER")
    print("=" * 60)

    print(f"\nEmployee: {record['employee_name']}")

    print(
        f"Month: {record['commission_month']} "
        f"{record['commission_year']}"
    )

    print("\nFINANCIAL DETAILS")
    print("-" * 60)

    print(f"Sales Amount: Rs. {sales_amount:,.2f}")

    print(
        f"Recorded Commission: "
        f"Rs. {recorded_commission:,.2f}"
    )

    print(
        f"Expected Commission: "
        f"Rs. {expected_commission:,.2f}"
    )

    print(
        f"Applied Commission Rate: "
        f"{calculation['commission_rate'] * 100}%"
    )

    print("\nPOLICY VALIDATION")
    print("-" * 60)

    print(f"Policy Version: {policy['policy_version']}")

    print(
        f"Minimum Sales Requirement: Rs. "
        f"{int(DecimalValue(policy['eligibility']['minimum_monthly_sales'])):,.2f}"
    )

    print(f"Eligibility: {calculation['eligibility']}")

    print(f"Reason: {calculation['reason']}")

    print("\nCOMMISSION VALIDATION")
    print("-" * 60)

    print(f"Result: {validation_result['validation']}")

    if validation_result["difference"] != 0:
        print(
            f"Difference: Rs. "
            f"{validation_result['difference']:,.2f}"
        )

    print(f"Action: {validation_result['action']}")

    print("\nPOLICY EVIDENCE")
    print("-" * 60)

    print(load_policy_evidence())

    print("\n" + "=" * 60)


def DecimalValue(value):
    """
    Convert policy values to a number for display.
    """

    from decimal import Decimal

    return Decimal(str(value))


def main():
    print("\nWelcome to Compensation Case Resolver")

    try:
        test_connection()

        print("\nPostgreSQL connection successful.")

        print(
            f"\nActive policy: "
            f"{load_policy_config()['policy_version']}"
        )

        print(
            "\nExample question:\n"
            "Why did Kiran get 0 commission in December?"
        )

        question = input(
            "\nEnter your question: "
        ).strip()

        if not question:
            print("\nPlease enter a question.")
            return

        process_question(question)

    except Exception as error:
        print("\nAPPLICATION ERROR")
        print("-" * 40)
        print(error)


if __name__ == "__main__":
    main()
