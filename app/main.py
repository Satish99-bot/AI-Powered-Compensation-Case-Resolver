
from decimal import Decimal
from pathlib import Path

from app.database import (
    get_employee_names,
    get_commission_record,
    test_connection
)


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Commission policy file
POLICY_FILE = BASE_DIR / "policies" / "commission_policy.md"

# Commission rules
MINIMUM_SALES = Decimal("100000")
STANDARD_LIMIT = Decimal("150000")
STANDARD_RATE = Decimal("0.10")
HIGH_RATE = Decimal("0.12")


def load_policy():
    """
    Read the commission policy document.
    """

    if not POLICY_FILE.exists():
        raise FileNotFoundError(
            f"Policy file not found: {POLICY_FILE}"
        )

    return POLICY_FILE.read_text(encoding="utf-8")


def identify_employee(question):
    """
    Find the employee name mentioned in the question.
    """

    employee_names = get_employee_names()

    for employee in employee_names:
        if employee.lower() in question.lower():
            return employee

    return None


def identify_month(question):
    """
    Find the commission month mentioned in the question.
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
    Find a four-digit year in the question.
    Defaults to 2026 for this demo.
    """

    for year in range(2020, 2031):
        if str(year) in question:
            return year

    return 2026


def calculate_commission(sales_amount):
    """
    Calculate commission using the configured rules.
    """

    if sales_amount < MINIMUM_SALES:
        return Decimal("0.00"), "Not eligible"

    if sales_amount <= STANDARD_LIMIT:
        commission = sales_amount * STANDARD_RATE
    else:
        commission = sales_amount * HIGH_RATE

    return commission.quantize(Decimal("0.01")), "Eligible"


def process_question(question):
    """
    Retrieve, calculate and validate a commission case.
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

    sales_amount = record["sales_amount"]
    recorded_commission = record["recorded_commission"]

    expected_commission, eligibility = calculate_commission(
        sales_amount
    )

    difference = recorded_commission - expected_commission

    if difference == 0:
        validation = "COMMISSION MATCHES"
    else:
        validation = "DISCREPANCY FOUND"

    if eligibility == "Not eligible":
        reason = (
            "Employee did not achieve the minimum "
            "monthly sales requirement."
        )
    else:
        reason = (
            "Employee achieved the minimum monthly "
            "sales requirement."
        )

    print("\n" + "=" * 55)
    print("       COMPENSATION CASE RESOLVER")
    print("=" * 55)

    print(f"\nEmployee: {record['employee_name']}")
    print(
        f"Month: {record['commission_month']} "
        f"{record['commission_year']}"
    )

    print(f"\nSales Amount: Rs. {sales_amount:,.2f}")
    print(
        f"Recorded Commission: "
        f"Rs. {recorded_commission:,.2f}"
    )
    print(
        f"Expected Commission: "
        f"Rs. {expected_commission:,.2f}"
    )

    print(f"\nCASE RESULT: {eligibility}")
    print(f"\nReason: {reason}")

    print(f"\nVALIDATION: {validation}")

    if difference != 0:
        print(
            f"Difference: Rs. {difference:,.2f}"
        )
        print(
            "ACTION: Human compensation analyst "
            "review required."
        )

    print("\nPOLICY EVIDENCE")
    print("-" * 55)

    print(load_policy())

    print("\n" + "=" * 55)


def main():
    print("\nWelcome to Compensation Case Resolver")

    try:
        # Check database connection
        version = test_connection()

        print("\nPostgreSQL connection successful.")

        # Display example question
        print(
            "\nExample question:\n"
            "Why did Kiran get 0 commission in December?"
        )

        question = input("\nEnter your question: ").strip()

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
