
import re
from datetime import datetime

from mcp_client import call_hr_tool
from conversation_manager import start_flow, end_flow


# --------------------------------------------------
# Intent Recognition
# --------------------------------------------------

def identify_intent(user_message):
    message = user_message.lower().strip()

    if any(phrase in message for phrase in [
        "apply for leave",
        "apply for a leave",
        "request leave",
        "take leave",
        "submit leave"
    ]):
        return "apply_leave"

    if any(phrase in message for phrase in [
        "profile",
        "employee information",
        "employee details",
        "my details"
    ]):
        return "employee_info"

    if any(phrase in message for phrase in [
        "leave balance",
        "leaves left",
        "how many leaves",
        "casual leaves",
        "sick leaves"
    ]):
        return "leave_balance"

    if any(phrase in message for phrase in [
        "policy",
        "maternity",
        "casual leave rules",
        "sick leave rules"
    ]):
        return "hr_policy"

    if any(phrase in message for phrase in [
        "cancel leave",
        "cancel my leave",
        "cancel leave request",
        "cancel my leave request"
    ]):
        return "cancel_leave"

    if any(phrase in message for phrase in [
        "show my leave request",
        "show my leave requests",
        "my leave request",
        "my leave requests",
        "leave history",
        "view leave request",
        "view leave requests",
        "list my leaves"
    ]):
        return "list_leave_requests"

    return "unknown"


# --------------------------------------------------
# Leave Application Flow
# --------------------------------------------------

async def collect_leave_details(
    user_message,
    employee_id,
    conversation_state
):
    session = conversation_state["collected_data"]

    if "leave_type" not in session:
        leave_type = user_message.lower().strip().rstrip(".,!?")

        if leave_type not in ["casual", "sick"]:
            return {
                "success": False,
                "message": "Please enter either casual or sick leave."
            }

        session["leave_type"] = leave_type

        return {
            "success": True,
            "message": "What is your start date? Use YYYY-MM-DD."
        }

    if "start_date" not in session:
        date_input = user_message.strip().rstrip(".,!?")

        try:
            datetime.strptime(date_input, "%Y-%m-%d")
        except ValueError:
            return {
                "success": False,
                "message": "Invalid date. Please use YYYY-MM-DD."
            }

        session["start_date"] = date_input

        return {
            "success": True,
            "message": "What is your end date? Use YYYY-MM-DD."
        }

    if "end_date" not in session:
        date_input = user_message.strip().rstrip(".,!?")

        try:
            end_date = datetime.strptime(date_input, "%Y-%m-%d")
            start_date = datetime.strptime(
                session["start_date"], "%Y-%m-%d"
            )
        except ValueError:
            return {
                "success": False,
                "message": "Invalid date. Please use YYYY-MM-DD."
            }

        if end_date < start_date:
            return {
                "success": False,
                "message": "End date cannot be before start date."
            }

        session["end_date"] = date_input

        return {
            "success": True,
            "message": "What is the reason for your leave?"
        }

    if "reason" not in session:
        reason = user_message.strip()

        if not reason:
            return {
                "success": False,
                "message": "Please provide a reason for your leave."
            }

        session["reason"] = reason

        result = await call_hr_tool(
            "apply_for_leave",
            {
                "employee_id": employee_id,
                "leave_type": session["leave_type"],
                "start_date": session["start_date"],
                "end_date": session["end_date"],
                "reason": session["reason"]
            }
        )

        end_flow(conversation_state)
        return result


# --------------------------------------------------
# Generic Conversation Flow Handler
# --------------------------------------------------

async def continue_active_flow(
    user_message,
    employee_id,
    conversation_state
):
    active_flow = conversation_state["active_flow"]

    if active_flow == "apply_leave":
        return await collect_leave_details(
            user_message,
            employee_id,
            conversation_state
        )

    if active_flow == "cancel_leave":
        match = re.search(r"\b[a-fA-F0-9]{8}\b", user_message)

        if not match:
            return {
                "success": False,
                "message": "Please enter a valid 8-character leave request ID."
            }

        result = await call_hr_tool(
            "cancel_leave",
            {
                "employee_id": employee_id,
                "request_id": match.group()
            }
        )

        end_flow(conversation_state)
        return result

    if active_flow == "leave_balance":
        leave_type = user_message.lower().strip().rstrip(".,!?")

        if leave_type not in ["casual", "sick"]:
            return {
                "success": False,
                "message": "Please specify casual or sick leave."
            }

        result = await call_hr_tool(
            "leave_balance",
            {"employee_id": employee_id}
        )

        end_flow(conversation_state)

        if not result.get("success"):
            return result

        balance_key = f"{leave_type}_leaves"

        return {
            "success": True,
            "data": {
                balance_key: result["data"][balance_key]
            }
        }

    if active_flow == "hr_policy":
        policy_type = user_message.lower().strip().rstrip(".,!?")

        if policy_type not in ["casual", "sick", "maternity"]:
            return {
                "success": False,
                "message": "Please specify casual, sick or maternity leave policy."
            }

        result = await call_hr_tool(
            "hr_policy",
            {"policy_type": f"{policy_type}_leave"}
        )

        end_flow(conversation_state)
        return result

    return {
        "success": False,
        "message": "I couldn't continue that conversation. Please try again."
    }


# --------------------------------------------------
# Main Agent
# --------------------------------------------------

async def run_agent(
    user_message,
    employee_id,
    conversation_state
):
    message = user_message.lower().strip().rstrip(".,!?")

    # Ensure the generic conversation state exists.
    conversation_state.setdefault("active_flow", None)
    conversation_state.setdefault("collected_data", {})
    conversation_state.setdefault("messages", [])

    # Restart the current leave application from the beginning.
    if message in [
        "restart leave application",
        "restart my leave application",
        "start leave application again"
    ]:
        start_flow(conversation_state, "apply_leave")

        return {
            "success": True,
            "message": "Let's start again. What type of leave do you need? Casual or sick?"
        }

    # Restart the current conversation.
    if message in ["start over", "restart"]:
        end_flow(conversation_state)

        return {
            "success": True,
            "message": "Conversation restarted. How can I help you?"
        }

    # Cancel the current operation.
    if message in ["cancel", "stop", "cancel application"]:
        end_flow(conversation_state)

        return {
            "success": True,
            "message": "The current operation has been cancelled."
        }

    # Continue an existing flow before identifying a new intent.
    if conversation_state["active_flow"] is not None:
        return await continue_active_flow(
            user_message,
            employee_id,
            conversation_state
        )

    intent = identify_intent(user_message)

    # Employee information.
    if intent == "employee_info":
        return await call_hr_tool(
            "employee_information",
            {"employee_id": employee_id}
        )

    # Leave balance.
    if intent == "leave_balance":
        result = await call_hr_tool(
            "leave_balance",
            {"employee_id": employee_id}
        )

        if not result.get("success"):
            return result

        if "casual" in message:
            return {
                "success": True,
                "data": {
                    "casual_leaves": result["data"]["casual_leaves"]
                }
            }

        if "sick" in message:
            return {
                "success": True,
                "data": {
                    "sick_leaves": result["data"]["sick_leaves"]
                }
            }

        start_flow(conversation_state, "leave_balance")

        return {
            "success": True,
            "message": "Would you like to check casual or sick leave balance?"
        }

    # HR policy.
    if intent == "hr_policy":
        if "maternity" in message:
            policy_type = "maternity_leave"
        elif "sick" in message:
            policy_type = "sick_leave"
        elif "casual" in message:
            policy_type = "casual_leave"
        else:
            start_flow(conversation_state, "hr_policy")

            return {
                "success": True,
                "message": "Which policy would you like: casual, sick or maternity?"
            }

        return await call_hr_tool(
            "hr_policy",
            {"policy_type": policy_type}
        )

    # Apply for leave.
    if intent == "apply_leave":
        employee_result = await call_hr_tool(
            "employee_information",
            {"employee_id": employee_id}
        )

        if not employee_result.get("success"):
            return employee_result

        start_flow(conversation_state, "apply_leave")

        return {
            "success": True,
            "message": "Sure! What type of leave do you need? Casual or sick?"
        }

    # List leave requests.
    if intent == "list_leave_requests":
        return await call_hr_tool(
            "list_leave_requests",
            {"employee_id": employee_id}
        )

    # Cancel a leave request.
    if intent == "cancel_leave":
        match = re.search(r"\b[a-fA-F0-9]{8}\b", user_message)

        if match:
            return await call_hr_tool(
                "cancel_leave",
                {
                    "employee_id": employee_id,
                    "request_id": match.group()
                }
            )

        start_flow(conversation_state, "cancel_leave")

        return {
            "success": True,
            "message": "Please provide your leave request ID."
        }

    return {
        "success": False,
        "message": "Sorry, I could not understand your request."
    }
