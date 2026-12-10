
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.database import (
    get_commission_record,
    test_connection
)
from app.policy_engine import load_policy_config
from app.graph.workflow import run_compensation_workflow


app = FastAPI(
    title="AI-Powered Compensation Case Resolver",
    description=(
        "An AI-powered API for resolving "
        "sales commission questions."
    ),
    version="1.0.0"
)


class CompensationRequest(BaseModel):
    question: str = Field(
        min_length=5,
        description="Employee commission question"
    )


@app.get("/")
def home():
    return {
        "message": "Compensation Case Resolver API is running",
        "status": "success"
    }


@app.get("/health")
def health_check():
    try:
        database_connected = test_connection()

        if not database_connected:
            raise HTTPException(
                status_code=503,
                detail="Database connection failed"
            )

        return {
            "status": "healthy",
            "database": "connected"
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Health check failed: {str(error)}"
        )


@app.post("/resolve")
def resolve_compensation(request: CompensationRequest):

    question = request.question.strip()

    try:
        from app.main import (
            identify_employee,
            identify_month,
            identify_year
        )

        employee = identify_employee(question)
        month = identify_month(question)
        year = identify_year(question)

        if employee is None:
            raise HTTPException(
                status_code=404,
                detail="Employee not found."
            )

        if month is None:
            raise HTTPException(
                status_code=400,
                detail="Please mention a valid commission month."
            )

        record = get_commission_record(
            employee,
            month,
            year
        )

        if record is None:
            raise HTTPException(
                status_code=404,
                detail="Commission record not found."
            )

        policy = load_policy_config()

        workflow_result = run_compensation_workflow(
            record,
            policy
        )

        case_result = workflow_result["case_result"]
        explanation = workflow_result["explanation"]

        return {
            "status": "success",
            "employee": case_result["employee_name"],
            "month": case_result["commission_month"],
            "year": case_result["commission_year"],
            "sales_amount": str(case_result["sales_amount"]),
            "recorded_commission": str(
                case_result["recorded_commission"]
            ),
            "expected_commission": str(
                case_result["expected_commission"]
            ),
            "commission_rate": str(
                case_result["commission_rate"]
            ),
            "eligibility": case_result["eligibility"],
            "validation": case_result["validation"],
            "difference": str(case_result["difference"]),
            "action": case_result["action"],
            "policy_version": case_result["policy_version"],
            "ai_explanation": explanation
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not resolve commission case: {str(error)}"
        )
