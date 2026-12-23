
import asyncio
from mcp_client import call_hr_tool


def test_mcp_client_get_employee_information():
    result = asyncio.run(
        call_hr_tool(
            "employee_information",
            {"employee_id": "EMP101"}
        )
    )

    assert result["success"] is True
    assert result["data"]["name"] == "Alex"


def test_mcp_client_check_leave_balance():
    result = asyncio.run(
        call_hr_tool(
            "leave_balance",
            {"employee_id": "EMP101"}
        )
    )

    assert result["success"] is True
    assert result["data"]["casual_leaves"] == 8
    assert result["data"]["sick_leaves"] == 5


def test_mcp_client_invalid_employee():
    result = asyncio.run(
        call_hr_tool(
            "employee_information",
            {"employee_id": "EMP999"}
        )
    )

    assert result["success"] is False
    assert result["message"] == "Employee not found"
