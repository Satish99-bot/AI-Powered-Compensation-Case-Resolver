
from pathlib import Path

from app.database import (
    get_employee_names,
    get_commission_record,
    test_connection
)

from app.policy_engine import load_policy_config
from app.graph.workflow import run_compensation_workflow


BASE_DIR = Path(__file__).resolve().parent.parent

POLICY_FILE = BASE_DIR / "policies" / "commission_policy.md"


def load_policy_evidence():
    """Load the readable commission policy document."""

    if not POLICY_FILE.exists():
        raise FileNotFoundError(
            f"Policy evidence not found: {POLICY_FILE}"
        )

    return POLICY_FILE.read_text(encoding="utf-8")


def identify_employee(question):
    """Find an employee name from the database."""

    employee_names = get_employee_names()

    for employee in employee_names:
        if employee.lower() in question.lower():
            return employee

    return None


def identify_month(question):
    """Identify the month mentioned in the question."""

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
    """Identify the year. Defaults to 2026."""

    for year in range(2020, 2031):
        if str(year) in question:
            return year

    return 2026


def display_case_result(result):
    """Display the resolved commission case."""

    print("\n" + "=" * 60)
    print("          COMPENSATION CASE RESOLVER")
    print("=" * 60)

    print(f"\nEmployee: {result['employee_name']}")
    print(
        f"Month: {result['commission_month']} "
        f"{result['commission_year']}"
    )

    print("\nFINANCIAL DETAILS")
    print("-" * 60)

    print(f"Sales Amount: Rs. {result['sales_amount']:,.2f}")
    print(
        f"Recorded Commission: "
        f"Rs. {result['recorded_commission']:,.2f}"
    )
    print(
        f"Expected Commission: "
        f"Rs. {result['expected_commission']:,.2f}"
    )
    print(
        f"Applied Commission Rate: "
        f"{result['commission_rate'] * 100}%"
    )

    print("\nPOLICY VALIDATION")
    print("-" * 60)

    print(f"Policy Version: {result['policy_version']}")
    print(
        f"Minimum Sales Requirement: "
        f"Rs. {int(result['minimum_sales']):,}"
    )
    print(f"Eligibility: {result['eligibility']}")
    print(f"Reason: {result['reason']}")

    print("\nCOMMISSION VALIDATION")
    print("-" * 60)

    print(f"Result: {result['validation']}")
    print(f"Difference: Rs. {result['difference']:,.2f}")
    print(f"Action: {result['action']}")

    print("\nPOLICY EVIDENCE")
    print("-" * 60)
    print(load_policy_evidence())

    print("\n" + "=" * 60)


def display_ai_explanation(explanation):
    print("\nAI-GENERATED CASE EXPLANATION")
    print("-" * 60)

    if explanation:
        print(explanation)
    else:
        print("AI explanation could not be generated.")

    print("\n" + "=" * 60)


def process_question(question):
    employee = identify_employee(question)
    month = identify_month(question)
    year = identify_year(question)

    if employee is None:
        print("\nEmployee not found in the database.")
        return

    if month is None:
        print("\nPlease mention a valid commission month.")
        return

    record = get_commission_record(employee, month, year)

    if record is None:
        print(
            f"\nNo commission record found for "
            f"{employee} in {month} {year}."
        )
        return

    policy = load_policy_config()

    print("\nStarting LangGraph compensation workflow...")

    workflow_result = run_compensation_workflow(
        record,
        policy
    )

    result = workflow_result["case_result"]
    explanation = workflow_result["explanation"]

    display_case_result(result)
    display_ai_explanation(explanation)


def main():
    print("\nWelcome to Compensation Case Resolver")

    try:
        test_connection()
        print("\nPostgreSQL connection successful.")

        policy = load_policy_config()
        print(f"Active policy: {policy['policy_version']}")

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
