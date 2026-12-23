
from mcp.server.fastmcp import FastMCP

from tools.employee_tools import get_employee_info
from tools.leave_tools import (
    check_leave_balance,
    submit_leave_request,
    get_leave_requests,
    cancel_leave_request
)
from tools.policy_tools import get_hr_policy


# Create MCP server
mcp = FastMCP("Employee HR Assistant")


@mcp.tool()
def employee_information(employee_id: str) -> dict:
    """Retrieve employee information using employee ID."""

    return get_employee_info(employee_id)


@mcp.tool()
def leave_balance(employee_id: str) -> dict:
    """Check an employee's casual and sick leave balance."""

    return check_leave_balance(employee_id)


@mcp.tool()
def hr_policy(policy_type: str) -> dict:
    """Retrieve an HR policy by policy type."""

    return get_hr_policy(policy_type)


@mcp.tool()
def apply_for_leave(
    employee_id: str,
    leave_type: str,
    start_date: str,
    end_date: str,
    reason: str
) -> dict:
    """Submit a simulated employee leave request."""

    return submit_leave_request(
        employee_id,
        leave_type,
        start_date,
        end_date,
        reason
    )

@mcp.tool()
def list_leave_requests(employee_id: str) -> dict:
    """Retrieve all leave requests for an employee."""
    return get_leave_requests(employee_id)


@mcp.tool()
def cancel_leave(
    employee_id: str,
    request_id: str
) -> dict:
    """Cancel a pending leave request."""
    return cancel_leave_request(employee_id, request_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")
