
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
