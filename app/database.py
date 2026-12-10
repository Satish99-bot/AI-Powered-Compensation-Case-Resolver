
import os

import psycopg
from dotenv import load_dotenv


# Load database settings from the project's .env file
load_dotenv()


def get_connection():
    """
    Create and return a connection to PostgreSQL.
    """

    connection = psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "compensation_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD")
    )

    return connection


def get_employee_names():
    """
    Retrieve all employee names from the database.
    """

    query = """
        SELECT DISTINCT employee_name
        FROM commission_records
        ORDER BY employee_name;
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            rows = cursor.fetchall()

    return [row[0] for row in rows]


def get_commission_record(employee_name, month, year):
    """
    Retrieve one employee's commission record.
    """

    query = """
        SELECT
            id,
            employee_name,
            commission_month,
            commission_year,
            sales_amount,
            recorded_commission
        FROM commission_records
        WHERE LOWER(employee_name) = LOWER(%s)
          AND LOWER(commission_month) = LOWER(%s)
          AND commission_year = %s;
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                query,
                (employee_name, month, year)
            )

            record = cursor.fetchone()

    if record is None:
        return None

    return {
        "id": record[0],
        "employee_name": record[1],
        "commission_month": record[2],
        "commission_year": record[3],
        "sales_amount": record[4],
        "recorded_commission": record[5]
    }


def test_connection():
    """
    Check whether PostgreSQL is reachable.
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version();")
            result = cursor.fetchone()

    return result[0]


def create_review_case(
    commission_record_id,
    policy_version,
    expected_commission,
    recorded_commission,
    difference
):
    """
    Create a pending human-review case.
    Avoid duplicate cases for the same record and policy.
    """

    query = """
        INSERT INTO review_cases (
            commission_record_id,
            policy_version,
            expected_commission,
            recorded_commission,
            difference
        )
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (commission_record_id, policy_version)
        DO NOTHING
        RETURNING id;
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                query,
                (
                    commission_record_id,
                    policy_version,
                    expected_commission,
                    recorded_commission,
                    difference
                )
            )

            result = cursor.fetchone()

            if result:
                return result[0]

            cursor.execute(
                """
                SELECT id
                FROM review_cases
                WHERE commission_record_id = %s
                  AND policy_version = %s;
                """,
                (commission_record_id, policy_version)
            )

            existing = cursor.fetchone()

            return existing[0] if existing else None



def get_review_cases(status=None):
    """
    Retrieve review cases with employee and commission details.
    Optionally filter by review status.
    """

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
    """

    parameters = ()

    if status:
        query += " WHERE rc.status = %s"
        parameters = (status.upper(),)

    query += " ORDER BY rc.created_at DESC"

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, parameters)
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


def update_review_case(
    review_id,
    decision,
    reviewer_name,
    reviewer_comment
):
    """
    Approve or reject a pending review case.
    """

    decision = decision.upper()

    if decision not in ("APPROVED", "REJECTED"):
        raise ValueError("Decision must be APPROVED or REJECTED.")

    query = """
        UPDATE review_cases
        SET
            status = %s,
            reviewer_name = %s,
            reviewer_comment = %s,
            reviewed_at = CURRENT_TIMESTAMP
        WHERE id = %s
          AND status = 'PENDING'
        RETURNING id;
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                query,
                (
                    decision,
                    reviewer_name,
                    reviewer_comment,
                    review_id
                )
            )

            result = cursor.fetchone()

    return result[0] if result else None


def create_app_user(
    username,
    full_name,
    password_hash,
    role,
    employee_name=None
):
    """Create an employee or reviewer account."""

    role = role.upper()
    username = username.strip()
    full_name = full_name.strip()

    if role not in ("EMPLOYEE", "REVIEWER"):
        raise ValueError("Invalid user role.")

    if not username or not full_name:
        raise ValueError("Username and full name are required.")

    if role == "EMPLOYEE":
        if not employee_name or not employee_name.strip():
            raise ValueError("Employee name is required.")
        employee_name = employee_name.strip()
    else:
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
