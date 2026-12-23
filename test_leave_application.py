
from tools.leave_tools import submit_leave_request


result = submit_leave_request(
    employee_id="EMP101",
    leave_type="annual",
    start_date="2026-12-15",
    end_date="2026-12-17",
    reason="Personal work"
)

print(result)
