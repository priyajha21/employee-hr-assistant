
import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(__file__).parent / "hr_assistant.db"


@contextmanager
def get_connection():
    """Create, manage and close a SQLite database connection."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_employee(employee_id):
    """Retrieve an employee by ID."""
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT employee_id, name, department, designation, email
            FROM employees
            WHERE employee_id = ?
            """,
            (employee_id,)
        ).fetchone()

        return dict(row) if row else None


def get_leave_balance(employee_id):
    """Retrieve an employee's leave balance."""
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT casual_leaves, sick_leaves
            FROM leave_balances
            WHERE employee_id = ?
            """,
            (employee_id,)
        ).fetchone()

        return dict(row) if row else None


def insert_leave_request(request):
    """Insert a new leave request."""
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO leave_requests (
                request_id, employee_id, leave_type,
                start_date, end_date, total_days,
                reason, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                request["request_id"],
                request["employee_id"],
                request["leave_type"],
                request["start_date"],
                request["end_date"],
                request["total_days"],
                request["reason"],
                request["status"]
            )
        )


def get_employee_leave_requests(employee_id):
    """Retrieve all leave requests belonging to an employee."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM leave_requests
            WHERE employee_id = ?
            ORDER BY start_date DESC
            """,
            (employee_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def get_leave_request(request_id, employee_id):
    """Retrieve a specific request belonging to an employee."""
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM leave_requests
            WHERE request_id = ? AND employee_id = ?
            """,
            (request_id, employee_id)
        ).fetchone()

        return dict(row) if row else None


def update_leave_request_status(request_id, employee_id, status):
    """Update the status of an employee's leave request."""
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE leave_requests
            SET status = ?
            WHERE request_id = ? AND employee_id = ?
            """,
            (status, request_id, employee_id)
        )

        return cursor.rowcount > 0


def get_policy(policy_type):
    """Retrieve an HR policy by its type."""
    import json

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT policy_type, title, description, rules
            FROM hr_policies
            WHERE policy_type = ?
            """,
            (policy_type,)
        ).fetchone()

        if not row:
            return None

        policy = dict(row)
        policy["rules"] = json.loads(policy["rules"])
        return policy
