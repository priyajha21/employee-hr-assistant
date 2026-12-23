
from database import get_employee


def get_employee_info(employee_id):
    employee = get_employee(employee_id)

    if employee is None:
        return {
            "success": False,
            "message": "Employee not found"
        }

    return {
        "success": True,
        "data": employee
    }
