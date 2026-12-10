import requests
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
