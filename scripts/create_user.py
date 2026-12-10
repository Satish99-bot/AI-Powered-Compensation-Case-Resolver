
from getpass import getpass

from app.database import create_app_user
from app.security import hash_password


def main():
    print("\nAPPLICATION USER CREATION")
    print("-------------------------")

    username = input("Username: ").strip()
    full_name = input("Full name: ").strip()

    role = input(
        "Role (EMPLOYEE / REVIEWER): "
    ).strip().upper()

    if not username or not full_name:
        print("Username and full name are required.")
        return

    if role not in ("EMPLOYEE", "REVIEWER"):
        print("Invalid role.")
        return

    employee_name = None

    if role == "EMPLOYEE":
        employee_name = input(
            "Employee name in commission database: "
        ).strip()

        if not employee_name:
            print("Employee name is required.")
            return

    password = getpass("Create password (minimum 12 characters): ")
    confirmation = getpass("Confirm password: ")

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if password != confirmation:
        print("Passwords do not match.")
        return

    try:
        password_hash = hash_password(password)

        user_id = create_app_user(
            username=username,
            full_name=full_name,
            password_hash=password_hash,
            role=role,
            employee_name=employee_name
        )

        print("\nUser created successfully.")
        print(f"User ID: {user_id}")
        print(f"Username: {username}")
        print(f"Role: {role}")

    except Exception:
        print(
            "Could not create user. "
            "Check whether the username already exists "
            "and whether PostgreSQL is running."
        )


if __name__ == "__main__":
    main()
