import requests

from app.database import get_connection
from app.rag.vector_store import search_policy

OLLAMA_API_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen3:8b"


def ask_llm(prompt):
    payload = {
        "model": MODEL_NAME,
        "think": False,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a professional sales commission "
                    "support assistant. Explain results in "
                    "simple, clear English. Never invent "
                    "financial figures."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False,
        "options": {
            "num_predict": 300
        }
    }

    try:
        print("Sending request to Ollama...")

        response = requests.post(
            OLLAMA_API_URL,
            json=payload,
            timeout=(10, 300)
        )

        response.raise_for_status()

        result = response.json()

        answer = result.get("message", {}).get("content", "").strip()

        if not answer:
            return "Error: AI returned an empty response."

        return answer

    except requests.exceptions.Timeout:
        return "Error: Ollama request timed out."

    except requests.exceptions.ConnectionError:
        return "Error: Could not connect to Ollama."

    except requests.exceptions.HTTPError as error:
        return f"Error: Ollama API returned: {error}"

    except (KeyError, ValueError) as error:
        return f"Error: Invalid AI response: {error}"



from app.rag.vector_store import search_policy



def explain_commission_case(case_result, policy_context=None):
    """
    Generate an explanation using Python results,
    retrieved policy evidence and Qwen.
    """

    # Retrieve policy only if LangGraph did not supply it.
    if policy_context is None:
        question = (
            f"Explain the commission policy for "
            f"{case_result.get('employee_name')} "
            f"with sales amount "
            f"{case_result.get('sales_amount')}."
        )

        retrieved_results = search_policy(question)

        policy_documents = retrieved_results["documents"][0]

        policy_context = "\n\n".join(policy_documents)

    case_details = f"""
    Employee: {case_result.get('employee_name')}
    Month: {case_result.get('commission_month')}
    Year: {case_result.get('commission_year')}

    Sales Amount: {case_result.get('sales_amount')}
    Recorded Commission: {case_result.get('recorded_commission')}
    Expected Commission: {case_result.get('expected_commission')}

    Commission Rate: {case_result.get('commission_rate')}
    Eligibility: {case_result.get('eligibility')}
    Validation: {case_result.get('validation')}
    Difference: {case_result.get('difference')}

    Reason: {case_result.get('reason')}
    Required Action: {case_result.get('action')}
    Policy Version: {case_result.get('policy_version')}
    """

    prompt = f"""
    You are a professional sales compensation assistant.

    Explain this employee's commission case in simple,
    professional English.

    FINANCIAL RULES:
    - All financial amounts are in Indian Rupees (INR).
    - Always use Rs. or ₹.
    - Never use the dollar symbol ($).
    - Never calculate or modify financial amounts.
    - Python calculation results are authoritative.

    IMPORTANT:
    - Use only the supplied policy evidence and case results.
    - Do not invent financial figures or policy rules.
    - Any discrepancy requires human analyst review.

    Explain:
    1. Recorded commission.
    2. Expected commission.
    3. Whether a discrepancy exists.
    4. Why the result occurred.
    5. Required next action.

    RETRIEVED POLICY EVIDENCE:
    {policy_context}

    PYTHON CALCULATION RESULTS:
    {case_details}
    """

    return ask_llm(prompt)


def get_user_by_username(username):
    """Retrieve an application user by username."""

    query = """
        SELECT
            id,
            username,
            full_name,
            password_hash,
            role,
            employee_name,
            is_active
        FROM app_users
        WHERE LOWER(username) = LOWER(%s);
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, (username,))
            record = cursor.fetchone()

    if record is None:
        return None

    return {
        "id": record[0],
        "username": record[1],
        "full_name": record[2],
        "password_hash": record[3],
        "role": record[4],
        "employee_name": record[5],
        "is_active": record[6]
    }


def create_app_user(
    username,
    full_name,
    password_hash,
    role,
    employee_name=None
):
    """Create an employee or reviewer account."""

    role = role.upper()

    if role not in ("EMPLOYEE", "REVIEWER"):
        raise ValueError("Invalid user role.")

    if role == "EMPLOYEE" and not employee_name:
        raise ValueError("Employee name is required.")

    if role == "REVIEWER":
        employee_name = None

    query = """
        INSERT INTO app_users (
            username,
            full_name,
            password_hash,
            role,
            employee_name
        )
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id;
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                query,
                (
                    username,
                    full_name,
                    password_hash,
                    role,
                    employee_name
                )
            )
            result = cursor.fetchone()

    return result[0]


def get_employee_review_cases(employee_name):
    """Retrieve review cases belonging to one employee."""

    query = """
        SELECT
            rc.id,
            rc.commission_record_id,
            cr.employee_name,
            cr.commission_month,
            cr.commission_year,
            rc.policy_version,
            rc.expected_commission,
            rc.recorded_commission,
            rc.difference,
            rc.status,
            rc.reviewer_name,
            rc.reviewer_comment,
            rc.created_at,
            rc.reviewed_at
        FROM review_cases rc
        JOIN commission_records cr
            ON cr.id = rc.commission_record_id
        WHERE LOWER(cr.employee_name) = LOWER(%s)
        ORDER BY rc.created_at DESC;
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, (employee_name,))
            rows = cursor.fetchall()

    columns = [
        "id",
        "commission_record_id",
        "employee_name",
        "commission_month",
        "commission_year",
        "policy_version",
        "expected_commission",
        "recorded_commission",
        "difference",
        "status",
        "reviewer_name",
        "reviewer_comment",
        "created_at",
        "reviewed_at"
    ]

    return [
        dict(zip(columns, row))
        for row in rows
    ]
