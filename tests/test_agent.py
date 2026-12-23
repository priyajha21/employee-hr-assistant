
import pytest
from agent import identify_intent


@pytest.mark.parametrize(
    "user_message, expected_intent",
    [
        ("Show my profile", "employee_info"),
        ("Show employee details", "employee_info"),
        ("How many casual leaves do I have?", "leave_balance"),
        ("How many sick leaves are left?", "leave_balance"),
        ("Show me the maternity policy", "hr_policy"),
        ("Show sick leave rules", "hr_policy"),
        ("I want to apply for leave", "apply_leave"),
        ("I want to apply for a leave", "apply_leave"),
        ("I want to request leave", "apply_leave"),
        ("Show my leave requests", "list_leave_requests"),
        ("Show my leave history", "list_leave_requests"),
        ("Cancel my leave request", "cancel_leave"),
        ("Cancel leave", "cancel_leave"),
        ("What is the weather today?", "unknown"),
    ]
)
def test_identify_intent(user_message, expected_intent):
    result = identify_intent(user_message)

    assert result == expected_intent
