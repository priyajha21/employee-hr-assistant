
import sqlite3
from pathlib import Path

import pytest

import database
from tools.leave_tools import (
    check_leave_balance,
    submit_leave_request,
    get_leave_requests,
    cancel_leave_request
)


@pytest.fixture(autouse=True)
def setup_test_database(tmp_path, monkeypatch):
    # Create a separate temporary database for each test
    test_db_path = tmp_path / "test_hr_assistant.db"
    monkeypatch.setattr(database, "DB_PATH", test_db_path)

    # Create tables using the actual project schema
    schema_path = Path(__file__).resolve().parents[1] / "schema.sql"

    with sqlite3.connect(test_db_path) as connection:
        connection.executescript(schema_path.read_text())

        # Insert sample employee
        connection.execute(
            """
            INSERT INTO employees
            (employee_id, name, department, designation, email)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                "EMP101",
                "Alex",
                "Engineering",
                "Software Engineer",
                "alex@example.com"
            )
        )

        # Insert sample leave balance
        connection.execute(
            """
            INSERT INTO leave_balances
            (employee_id, casual_leaves, sick_leaves)
            VALUES (?, ?, ?)
            """,
            ("EMP101", 8, 5)
        )


def test_check_leave_balance_for_valid_employee():
    result = check_leave_balance("EMP101")

    assert result["success"] is True
    assert result["data"]["casual_leaves"] == 8
    assert result["data"]["sick_leaves"] == 5


def test_check_leave_balance_for_invalid_employee():
    result = check_leave_balance("EMP999")

    assert result["success"] is False
    assert result["message"] == "Employee not found"


def test_submit_valid_leave_request():
    result = submit_leave_request(
        "EMP101",
        "casual",
        "2026-12-20",
        "2026-12-21",
        "Personal work"
    )

    assert result["success"] is True
    assert result["data"]["total_days"] == 2
    assert result["data"]["status"] == "Pending"

    # Verify the request was actually saved in SQLite
    requests = get_leave_requests("EMP101")

    assert len(requests["data"]) == 1


def test_submit_leave_for_invalid_employee():
    result = submit_leave_request(
        "EMP999",
        "casual",
        "2026-12-20",
        "2026-12-21",
        "Personal work"
    )

    assert result["success"] is False
    assert result["message"] == "Employee not found"


def test_submit_leave_with_invalid_leave_type():
    result = submit_leave_request(
        "EMP101",
        "annual",
        "2026-12-20",
        "2026-12-21",
        "Personal work"
    )

    assert result["success"] is False
    assert result["message"] == "Invalid leave type"


def test_submit_leave_with_missing_reason():
    result = submit_leave_request(
        "EMP101",
        "casual",
        "2026-12-20",
        "2026-12-21",
        ""
    )

    assert result["success"] is False
    assert result["message"] == "Missing required information"


def test_submit_leave_with_invalid_date():
    result = submit_leave_request(
        "EMP101",
        "casual",
        "20-12-2026",
        "21-12-2026",
        "Personal work"
    )

    assert result["success"] is False
    assert result["message"] == "Invalid date format. Use YYYY-MM-DD"


def test_submit_leave_with_end_date_before_start_date():
    result = submit_leave_request(
        "EMP101",
        "casual",
        "2026-12-22",
        "2026-12-20",
        "Personal work"
    )

    assert result["success"] is False
    assert result["message"] == "End date cannot be before start date"


def test_submit_leave_with_insufficient_balance():
    result = submit_leave_request(
        "EMP101",
        "casual",
        "2026-12-20",
        "2026-12-30",
        "Personal work"
    )

    assert result["success"] is False
    assert result["message"] == "Insufficient leave balance"


def test_submit_leave_with_missing_start_date():
    result = submit_leave_request(
        "EMP101",
        "casual",
        "",
        "2026-12-21",
        "Personal work"
    )

    assert result["success"] is False
    assert result["message"] == "Missing required information"


def test_submit_leave_for_exact_available_balance():
    result = submit_leave_request(
        "EMP101",
        "casual",
        "2026-12-20",
        "2026-12-27",
        "Personal work"
    )

    assert result["success"] is True
    assert result["data"]["total_days"] == 8


def test_submit_leave_exceeding_balance_by_one_day():
    result = submit_leave_request(
        "EMP101",
        "casual",
        "2026-12-20",
        "2026-12-28",
        "Personal work"
    )

    assert result["success"] is False
    assert result["message"] == "Insufficient leave balance"
