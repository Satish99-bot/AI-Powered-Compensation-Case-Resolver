from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from datetime import datetime
from pathlib import Path
from typing import Literal

from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    Request
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from fastapi.exceptions import RequestValidationError

from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    JSONResponse,
    RedirectResponse
)

from fastapi.staticfiles import StaticFiles

from pydantic import BaseModel, Field, field_validator

from app.database import (
    get_commission_record,
    test_connection,
    create_review_case,
    get_review_cases,
    update_review_case,
    get_user_by_username,
    get_employee_review_cases
)

from app.policy_engine import load_policy_config
from app.graph.workflow import run_compensation_workflow

from app.security import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token
)

# ---------------- FILE PATHS ----------------

# ---------------- FILE PATHS ----------------

BASE_DIR = Path(__file__).resolve().parent.parent

DASHBOARD_FILE = BASE_DIR / "dashboard.html"

STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="AI-Powered Compensation Case Resolver",
    description=(
        "An AI-powered commission resolution and human-review system. "
        "It validates commissions, retrieves policies, generates AI "
        "explanations and supports human approval of discrepancies."
    ),
    version="2.0.0",
    docs_url=None
)

bearer_scheme = HTTPBearer(auto_error=False)

STATIC_DIR.mkdir(parents=True, exist_ok=True)

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)

# ---------------- REQUEST MODELS ----------------

class CompensationRequest(BaseModel):
    question: str = Field(
        min_length=5,
        max_length=500,
        description="Employee commission question"
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Question cannot be empty.")

        return value


class ReviewDecisionRequest(BaseModel):
    decision: Literal["APPROVED", "REJECTED"] = Field(
        description="Human review decision"
    )

    reviewer_name: str = Field(
        min_length=1,
        max_length=100,
        description="Name of the reviewer"
    )

    reviewer_comment: str | None = Field(
        default=None,
        max_length=1000,
        description="Reviewer's explanation or comments"
    )

    @field_validator("reviewer_name")
    @classmethod
    def validate_reviewer_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Reviewer name cannot be empty.")

        return value

    @field_validator("reviewer_comment")
    @classmethod
    def clean_reviewer_comment(cls, value):
        return value.strip() if value else None


# ---------------- RESPONSE MODELS ----------------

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
    review_case_id: int | None = None


class ErrorResponse(BaseModel):
    status: str
    message: str


class ReviewCaseResponse(BaseModel):
    id: int
    commission_record_id: int
    employee_name: str
    commission_month: str
    commission_year: int
    policy_version: str
    expected_commission: str
    recorded_commission: str
    difference: str
    status: Literal["PENDING", "APPROVED", "REJECTED"]
    reviewer_name: str | None
    reviewer_comment: str | None
    created_at: datetime
    reviewed_at: datetime | None


class ReviewDecisionResponse(BaseModel):
    status: str
    review_case_id: int
    decision: str
    reviewer_name: str

class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=256)

    @field_validator("username")
    @classmethod
    def clean_username(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Username cannot be empty.")

        return value


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    username: str
    full_name: str
    role: str
    employee_name: str | None = None


# ---------------- ERROR HANDLERS ----------------

@app.exception_handler(HTTPException)
async def http_error_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "message": str(exc.detail)
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={
            "status": "error",
            "message": "Request validation failed.",
            "details": [
                {
                    "field": ".".join(
                        str(item) for item in error["loc"]
                    ),
                    "message": error["msg"]
                }
                for error in exc.errors()
            ]
        }
    )

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Please log in to access this resource.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        payload = verify_access_token(credentials.credentials)
    except (ValueError, RuntimeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = get_user_by_username(payload["username"])

    if (
        user is None
        or not user["is_active"]
        or str(user["id"]) != payload["sub"]
    ):
        raise HTTPException(
            status_code=401,
            detail="User account is inactive or unavailable.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user


def require_reviewer(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "REVIEWER":
        raise HTTPException(
            status_code=403,
            detail="Reviewer permission required."
        )

    return current_user


def require_employee(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "EMPLOYEE":
        raise HTTPException(
            status_code=403,
            detail="Employee permission required."
        )

    return current_user
# ---------------- GENERAL ENDPOINTS ----------------

@app.get("/", tags=["General"])
def home(request: Request):
    if "text/html" in request.headers.get("accept", ""):
        return RedirectResponse("/docs", status_code=307)

    return {
        "message": "Compensation Case Resolver API is running",
        "status": "success"
    }

@app.get("/dashboard", include_in_schema=False)
def reviewer_dashboard():
    if not DASHBOARD_FILE.is_file():
        raise HTTPException(
            status_code=404,
            detail="Dashboard file not found."
        )

    return FileResponse(
        path=str(DASHBOARD_FILE),
        media_type="text/html"
    )


@app.get("/health", tags=["General"])
def health_check():
    try:
        if not test_connection():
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


# ---------------- COMMISSION RESOLUTION ----------------

@app.post(
    "/resolve",
    response_model=CompensationResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        422: {"description": "Invalid request"},
        500: {"model": ErrorResponse}
    },
    tags=["Commission Resolution"],
    summary="Resolve an employee commission question"
)
def resolve_compensation(
    request: CompensationRequest,
    current_user: dict = Depends(get_current_user)
):

    question = request.question

    try:
        from app.main import (
            identify_employee,
            identify_month,
            identify_year
        )

        if current_user["role"] == "EMPLOYEE":
            employee = current_user["employee_name"]
        else:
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

        # Automatically create a review case for discrepancies.
        review_case_id = None

        if case_result["difference"] != 0:
            review_case_id = create_review_case(
                commission_record_id=record["id"],
                policy_version=case_result["policy_version"],
                expected_commission=case_result["expected_commission"],
                recorded_commission=case_result["recorded_commission"],
                difference=case_result["difference"]
            )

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
            "ai_explanation": explanation,
            "review_case_id": review_case_id
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not resolve commission case. Please try again."
        )


# ---------------- REVIEW CASE ENDPOINTS ----------------

def format_review_case(case):
    """Convert database numeric values into API-friendly strings."""

    result = dict(case)

    for field in (
        "expected_commission",
        "recorded_commission",
        "difference"
    ):
        result[field] = str(result[field])

    return result


@app.get(
    "/reviews",
    response_model=list[ReviewCaseResponse],
    tags=["Human Review"],
    summary="List commission review cases"
)
def list_review_cases(
    status: Literal["PENDING", "APPROVED", "REJECTED"] | None = None,
    current_user: dict = Depends(require_reviewer)
):
    try:
        cases = get_review_cases(status)

        return [
            format_review_case(case)
            for case in cases
        ]

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve review cases."
        )


@app.post(
    "/reviews/{review_id}/decision",
    response_model=ReviewDecisionResponse,
    responses={
        404: {"model": ErrorResponse},
        422: {"description": "Invalid review decision request"}
    },
    tags=["Human Review"],
    summary="Approve or reject a commission review case"
)
def decide_review_case(
    review_id: int,
    request: ReviewDecisionRequest,
    current_user: dict = Depends(require_reviewer)
):
    try:
        updated_id = update_review_case(
            review_id=review_id,
            decision=request.decision,
            reviewer_name=request.reviewer_name,
            reviewer_comment=request.reviewer_comment
        )

        if updated_id is None:
            raise HTTPException(
                status_code=404,
                detail=(
                    "Review case not found or it has already been reviewed."
                )
            )

        return {
            "status": "success",
            "review_case_id": updated_id,
            "decision": request.decision,
            "reviewer_name": request.reviewer_name
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not update the review case."
        )

@app.post(
    "/auth/login",
    response_model=LoginResponse,
    tags=["Authentication"]
)
def login(request: LoginRequest):

    user = get_user_by_username(request.username)

    if (
        user is None
        or not user["is_active"]
        or not verify_password(
            request.password,
            user["password_hash"]
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password."
        )

    token = create_access_token(user)

    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": 3600,
        "username": user["username"],
        "full_name": user["full_name"],
        "role": user["role"],
        "employee_name": user["employee_name"]
    }


@app.get("/auth/me", tags=["Authentication"])
def current_account(
    current_user: dict = Depends(get_current_user)
):
    return {
        "id": current_user["id"],
        "username": current_user["username"],
        "full_name": current_user["full_name"],
        "role": current_user["role"],
        "employee_name": current_user["employee_name"]
    }

@app.get(
    "/my-reviews",
    response_model=list[ReviewCaseResponse],
    tags=["Employee"],
    summary="View my own commission review cases"
)
def my_review_cases(
    current_user: dict = Depends(require_employee)
):
    try:
        cases = get_employee_review_cases(
            current_user["employee_name"]
        )

        return [
            format_review_case(case)
            for case in cases
        ]

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve your review cases."
        )

@app.get("/docs", include_in_schema=False)
def custom_swagger_docs():

    swagger_response = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} - Developer Portal",
        swagger_ui_parameters={
            "deepLinking": True,
            "displayRequestDuration": True,
            "filter": True,
            "docExpansion": "none",
            "defaultModelsExpandDepth": 1,
            "persistAuthorization": True,
            "tryItOutEnabled": True
        }
    )

    html = swagger_response.body.decode("utf-8")

    custom_css = '<link rel="stylesheet" href="/static/docs.css">'

    html = html.replace(
        "</head>",
        f"{custom_css}</head>"
    )

    return HTMLResponse(content=html)