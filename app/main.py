
from pathlib import Path
from decimal import Decimal

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

POLICY_FILE = PROJECT_DIR / "policies" / "commission_policy.md"


# ==========================================
# 2. SAMPLE EMPLOYEE DATABASE
# ==========================================

employees = {
    "Kiran": {
        "December": {
            "sales": Decimal("80000"),
            "recorded_commission": Decimal("0")
        }
    },

    "Rahul": {
        "December": {
            "sales": Decimal("120000"),
            "recorded_commission": Decimal("12000")
        }
    },

    "Priya": {
        "December": {
            "sales": Decimal("200000"),
            "recorded_commission": Decimal("24000")
        }
    }
}


# ==========================================
# 3. READ COMMISSION POLICY
# ==========================================

def read_policy():

    if not POLICY_FILE.exists():
        raise FileNotFoundError(
            f"Policy file not found: {POLICY_FILE}"
        )

    with open(POLICY_FILE, "r", encoding="utf-8") as file:
        policy = file.read()

    return policy


# ==========================================
# 4. UNDERSTAND USER QUESTION
# ==========================================

def understand_question(question):

    employee_name = None
    month_name = None

    # Find employee name
    for name in employees:

        if name.lower() in question.lower():
            employee_name = name
            break

    # Find month
    months = [
        "January", "February", "March",
        "April", "May", "June",
        "July", "August", "September",
        "October", "November", "December"
    ]

    for month in months:

        if month.lower() in question.lower():
            month_name = month
            break

    return employee_name, month_name


# ==========================================
# 5. RETRIEVE EMPLOYEE RECORD
# ==========================================

def get_employee_record(employee_name, month_name):

    if employee_name not in employees:
        raise ValueError("Employee not found.")

    employee_data = employees[employee_name]

    if month_name not in employee_data:
        raise ValueError("No sales record found for this month.")

    return employee_data[month_name]


# ==========================================
# 6. CALCULATE COMMISSION
# ==========================================

def calculate_commission(sales):

    minimum_sales = Decimal("100000")
    middle_limit = Decimal("150000")

    if sales < minimum_sales:
        return Decimal("0")

    elif sales <= middle_limit:
        return sales * Decimal("0.10")

    else:
        return sales * Decimal("0.12")


# ==========================================
# 7. GENERATE CASE EXPLANATION
# ==========================================

def generate_explanation(
    employee_name,
    month_name,
    record,
    expected_commission,
    policy
):

    sales = record["sales"]
    recorded = record["recorded_commission"]

    minimum_sales = Decimal("100000")

    print("\n" + "=" * 55)
    print("       COMPENSATION CASE RESOLVER")
    print("=" * 55)

    print(f"\nEmployee: {employee_name}")
    print(f"Month: {month_name}")

    print(f"\nSales Amount: Rs. {sales:,.2f}")
    print(f"Recorded Commission: Rs. {recorded:,.2f}")
    print(f"Expected Commission: Rs. {expected_commission:,.2f}")

    if sales < minimum_sales:

        shortfall = minimum_sales - sales

        print("\nCASE RESULT: NOT ELIGIBLE")

        print(
            f"\nReason: Sales are below the minimum "
            f"requirement of Rs. {minimum_sales:,.2f}."
        )

        print(f"Sales Shortfall: Rs. {shortfall:,.2f}")

    else:

        print("\nCASE RESULT: ELIGIBLE")

        print(
            "\nReason: Employee achieved the "
            "minimum monthly sales requirement."
        )

    if recorded != expected_commission:

        print("\nWARNING: COMMISSION DISCREPANCY DETECTED")

        print(
            "The recorded commission does not match "
            "the calculated commission."
        )

        print("Human compensation analyst review required.")

    else:

        print("\nVALIDATION: COMMISSION MATCHES")

    print("\nPOLICY EVIDENCE")
    print("-" * 55)

    print(policy)

    print("=" * 55)


# ==========================================
# 8. MAIN APPLICATION
# ==========================================

def main():

    print("\nWelcome to Compensation Case Resolver")

    print("\nExample question:")
    print("Why did Kiran get 0 commission in December?")

    question = input("\nEnter your question: ").strip()

    if not question:
        print("Please enter a valid question.")
        return

    try:

        # Step 1: Read policy
        policy = read_policy()

        # Step 2: Understand question
        employee_name, month_name = understand_question(question)

        if not employee_name:
            raise ValueError("Could not identify the employee.")

        if not month_name:
            raise ValueError("Could not identify the month.")

        # Step 3: Retrieve employee record
        record = get_employee_record(
            employee_name,
            month_name
        )

        # Step 4: Calculate commission
        expected_commission = calculate_commission(
            record["sales"]
        )

        # Step 5: Generate explanation
        generate_explanation(
            employee_name,
            month_name,
            record,
            expected_commission,
            policy
        )

    except (ValueError, FileNotFoundError) as error:

        print(f"\nUnable to resolve case: {error}")


if __name__ == "__main__":
    main()
