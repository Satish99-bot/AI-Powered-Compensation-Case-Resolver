
from fastapi import (
    FastAPI,
    HTTPException,
    Request
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from app.database import (
    get_commission_record,
    test_connection
)
from app.policy_engine import load_policy_config
from app.graph.workflow import run_compensation_workflow


app = FastAPI(
    title="AI-Powered Compensation Case Resolver",
    description="""
    An AI-powered sales commission resolution system.

    Features:
    - PostgreSQL commission record retrieval
    - Policy-based commission calculation
    - RAG-based policy retrieval
    - Local Ollama LLM explanations
    - LangGraph workflow orchestration
    - Automated commission discrepancy detection
    """,
    version="1.0.0"
)


# Request model
class CompensationRequest(BaseModel):
    question: str = Field(
        min_length=5,
        max_length=500,
        description="Employee commission question",
        examples=["Why did Kiran get 0 commission in December?"]
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Question cannot be empty.")

        return value


# Success response model
class CompensationResponse(BaseModel):
    status: str
    employee: str
    month: str
    year: int
    sales_amount: str
    recorded_commission: str
    expected_commission: str
    commission_rate: str
    eligibility: str
    validation: str
    difference: str
    action: str
    policy_version: str
    ai_explanation: str


# Standard error response model
class ErrorResponse(BaseModel):
    status: str
    message: str


# Handle HTTP errors consistently
@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "message": str(exc.detail)
        }
    )


# Handle invalid request data consistently
@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=422,
        content={
            "status": "error",
            "message": "Request validation failed.",
            "details": [
                {
                    "field": ".".join(str(item) for item in error["loc"]),
                    "message": error["msg"]
                }
                for error in exc.errors()
            ]
        }
    )


@app.get(
    "/",
    tags=["General"],
    summary="API welcome endpoint"
)
def home():
    return {
        "message": "Compensation Case Resolver API is running",
        "status": "success"
    }


@app.get(
    "/health",
    tags=["General"],
    summary="Check application and database health"
)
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

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Health check failed"
        )


@app.post(
    "/resolve",
    response_model=CompensationResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        422: {"description": "Invalid request data"},
        500: {"model": ErrorResponse}
    },
    tags=["Commission Resolution"],
    summary="Resolve an employee commission question",
    description=(
        "Retrieves commission records, validates the policy, "
        "runs the LangGraph workflow and generates an AI explanation."
    )
)
def resolve_compensation(request: CompensationRequest):

    question = request.question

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

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not resolve commission case. Please try again."
        )
