
import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).parent / "hr_assistant.db"

employees = [
    ("EMP101", "Alex", "Engineering", "Software Engineer",
     "alex@example.com", 8, 5),
    ("EMP102", "Sarah", "Human Resources", "HR Executive",
     "sarah@example.com", 6, 4),
    ("EMP103", "John", "Finance", "Financial Analyst",
     "john@example.com", 10, 7),
]


def seed_employees():
    with sqlite3.connect(DB_PATH) as connection:
        connection.executemany(
            """
            INSERT OR IGNORE INTO employees
            (employee_id, name, department, designation, email)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (emp_id, name, department, designation, email)
                for emp_id, name, department, designation, email,
                casual, sick in employees
            ]
        )

        connection.executemany(
            """
            INSERT OR IGNORE INTO leave_balances
            (employee_id, casual_leaves, sick_leaves)
            VALUES (?, ?, ?)
            """,
            [
                (emp_id, casual, sick)
                for emp_id, name, department, designation, email,
                casual, sick in employees
            ]
        )

    print("Employee data inserted successfully!")


def seed_policies():
    policies_path = Path(__file__).parent / "hr_policies.json"

    with open(policies_path, "r") as file:
        policies = json.load(file)

    with sqlite3.connect(DB_PATH) as connection:
        for policy_type, policy in policies.items():
            connection.execute(
                """
                INSERT OR IGNORE INTO hr_policies
                (policy_type, title, description, rules)
                VALUES (?, ?, ?, ?)
                """,
                (
                    policy_type,
                    policy["title"],
                    policy["description"],
                    json.dumps(policy["rules"])
                )
            )

    print("HR policies inserted successfully!")


if __name__ == "__main__":
    seed_employees()
    seed_policies()
