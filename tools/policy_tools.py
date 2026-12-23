
from database import get_policy


def get_hr_policy(policy_type):
    policy = get_policy(policy_type)

    if policy is None:
        return {
            "success": False,
            "message": "Policy not found"
        }

    return {
        "success": True,
        "data": policy
    }
