
from database import (
    get_employee,
    get_leave_balance,
    insert_leave_request,
    get_employee_leave_requests,
    get_leave_request,
    update_leave_request_status
)
from datetime import datetime
import uuid


def check_leave_balance(employee_id):
    employee = get_employee(employee_id)

    if employee is None:
        return {
            "success": False,
            "message": "Employee not found"
        }

    balance = get_leave_balance(employee_id)

    return {
        "success": True,
        "data": balance
    }


def submit_leave_request(
    employee_id,
    leave_type,
    start_date,
    end_date,
    reason
):
    # Step 1: Check whether employee exists
    employee = get_employee(employee_id)

    if employee is None:
        return {
            "success": False,
            "message": "Employee not found"
        }

    # Step 2: Validate leave type
    if leave_type not in ["casual", "sick"]:
        return {
            "success": False,
            "message": "Invalid leave type"
        }

    # Step 3: Validate required fields
    if not all([start_date, end_date, reason]):
        return {
            "success": False,
            "message": "Missing required information"
        }

    # Step 4: Validate dates
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")

    except ValueError:
        return {
            "success": False,
            "message": "Invalid date format. Use YYYY-MM-DD"
        }

    if end < start:
        return {
            "success": False,
            "message": "End date cannot be before start date"
        }

    # Step 5: Calculate leave days
    total_days = (end - start).days + 1

    # Step 6: Check leave balance
    balance = get_leave_balance(employee_id)
    balance_key = f"{leave_type}_leaves"
    available_leaves = balance[balance_key]

    if total_days > available_leaves:
        return {
            "success": False,
            "message": "Insufficient leave balance"
        }

    # Step 7: Create leave request
    request = {
        "request_id": str(uuid.uuid4())[:8],
        "employee_id": employee_id,
        "leave_type": leave_type,
        "start_date": start_date,
        "end_date": end_date,
        "total_days": total_days,
        "reason": reason,
        "status": "Pending"
    }

    # Step 8: Save request in SQLite
    insert_leave_request(request)

    return {
        "success": True,
        "message": "Leave request submitted successfully",
        "data": request
    }


def get_leave_requests(employee_id):
    employee = get_employee(employee_id)

    if employee is None:
        return {
            "success": False,
            "message": "Employee not found"
        }

    employee_requests = get_employee_leave_requests(employee_id)

    return {
        "success": True,
        "data": employee_requests
    }


def cancel_leave_request(employee_id, request_id):
    request = get_leave_request(request_id, employee_id)

    if request is None:
        return {
            "success": False,
            "message": "Leave request not found."
        }

    if request["status"] != "Pending":
        return {
            "success": False,
            "message": "Only pending requests can be cancelled."
        }

    update_leave_request_status(
        request_id,
        employee_id,
        "Cancelled"
    )

    updated_request = get_leave_request(request_id, employee_id)

    return {
        "success": True,
        "message": "Leave request cancelled successfully.",
        "data": updated_request
    }
