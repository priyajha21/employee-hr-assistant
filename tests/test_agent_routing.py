
import asyncio

import agent


def create_state():
    return {
        "active_flow": None,
        "collected_data": {},
        "messages": []
    }


def test_agent_calls_employee_information(monkeypatch):
    calls = []

    async def fake_call_hr_tool(tool_name, arguments):
        calls.append((tool_name, arguments))
        return {
            "success": True,
            "data": {"name": "Alex"}
        }

    monkeypatch.setattr(agent, "call_hr_tool", fake_call_hr_tool)

    result = asyncio.run(
        agent.run_agent("Show my profile", "EMP101", create_state())
    )

    assert result["success"] is True
    assert calls[0][0] == "employee_information"
    assert calls[0][1] == {"employee_id": "EMP101"}


def test_agent_calls_leave_balance(monkeypatch):
    calls = []

    async def fake_call_hr_tool(tool_name, arguments):
        calls.append((tool_name, arguments))
        return {
            "success": True,
            "data": {
                "casual_leaves": 8,
                "sick_leaves": 5
            }
        }

    monkeypatch.setattr(agent, "call_hr_tool", fake_call_hr_tool)

    result = asyncio.run(
        agent.run_agent(
            "How many casual leaves do I have?",
            "EMP101",
            create_state()
        )
    )

    assert calls[0][0] == "leave_balance"
    assert calls[0][1] == {"employee_id": "EMP101"}
    assert result["data"] == {"casual_leaves": 8}


def test_agent_calls_hr_policy(monkeypatch):
    calls = []

    async def fake_call_hr_tool(tool_name, arguments):
        calls.append((tool_name, arguments))
        return {
            "success": True,
            "data": {"title": "Sick Leave Policy", "rules": []}
        }

    monkeypatch.setattr(agent, "call_hr_tool", fake_call_hr_tool)

    result = asyncio.run(
        agent.run_agent(
            "Show sick leave policy",
            "EMP101",
            create_state()
        )
    )

    assert calls[0][0] == "hr_policy"
    assert calls[0][1] == {"policy_type": "sick_leave"}
    assert result["success"] is True


def test_agent_calls_list_leave_requests(monkeypatch):
    calls = []

    async def fake_call_hr_tool(tool_name, arguments):
        calls.append((tool_name, arguments))
        return {"success": True, "data": []}

    monkeypatch.setattr(agent, "call_hr_tool", fake_call_hr_tool)

    result = asyncio.run(
        agent.run_agent(
            "Show my leave requests",
            "EMP101",
            create_state()
        )
    )

    assert calls[0][0] == "list_leave_requests"
    assert calls[0][1] == {"employee_id": "EMP101"}
    assert result["success"] is True


def test_agent_calls_cancel_leave(monkeypatch):
    calls = []

    async def fake_call_hr_tool(tool_name, arguments):
        calls.append((tool_name, arguments))
        return {
            "success": True,
            "message": "Leave cancelled"
        }

    monkeypatch.setattr(agent, "call_hr_tool", fake_call_hr_tool)

    result = asyncio.run(
        agent.run_agent(
            "Cancel leave request a1b2c3d4",
            "EMP101",
            create_state()
        )
    )

    assert calls[0][0] == "cancel_leave"
    assert calls[0][1] == {
        "employee_id": "EMP101",
        "request_id": "a1b2c3d4"
    }
    assert result["success"] is True


def test_agent_starts_leave_application(monkeypatch):
    calls = []

    async def fake_call_hr_tool(tool_name, arguments):
        calls.append((tool_name, arguments))
        return {
            "success": True,
            "data": {"name": "Alex"}
        }

    monkeypatch.setattr(agent, "call_hr_tool", fake_call_hr_tool)

    state = create_state()

    result = asyncio.run(
        agent.run_agent(
            "I want to apply for leave",
            "EMP101",
            state
        )
    )

    assert calls[0][0] == "employee_information"
    assert state["active_flow"] == "apply_leave"
    assert state["collected_data"] == {}
    assert "Casual or sick" in result["message"]


def test_complete_leave_application_flow(monkeypatch):
    calls = []

    async def fake_call_hr_tool(tool_name, arguments):
        calls.append({
            "tool_name": tool_name,
            "arguments": arguments
        })

        if tool_name == "employee_information":
            return {
                "success": True,
                "data": {"name": "Alex"}
            }

        if tool_name == "apply_for_leave":
            return {
                "success": True,
                "message": "Leave request submitted successfully"
            }

    monkeypatch.setattr(agent, "call_hr_tool", fake_call_hr_tool)

    state = create_state()

    async def run_conversation():
        response1 = await agent.run_agent(
            "I want to apply for leave", "EMP101", state
        )
        assert "Casual or sick" in response1["message"]

        response2 = await agent.run_agent(
            "sick", "EMP101", state
        )
        assert "start date" in response2["message"].lower()

        response3 = await agent.run_agent(
            "2026-12-20", "EMP101", state
        )
        assert "end date" in response3["message"].lower()

        response4 = await agent.run_agent(
            "2026-12-22", "EMP101", state
        )
        assert "reason" in response4["message"].lower()

        response5 = await agent.run_agent(
            "Not feeling well", "EMP101", state
        )
        assert response5["success"] is True

    asyncio.run(run_conversation())

    apply_call = [
        call for call in calls
        if call["tool_name"] == "apply_for_leave"
    ]

    assert len(apply_call) == 1
    assert apply_call[0]["arguments"] == {
        "employee_id": "EMP101",
        "leave_type": "sick",
        "start_date": "2026-12-20",
        "end_date": "2026-12-22",
        "reason": "Not feeling well"
    }

    assert state["active_flow"] is None
    assert state["collected_data"] == {}


def test_agent_rejects_invalid_start_date(monkeypatch):
    async def fake_call_hr_tool(tool_name, arguments):
        return {
            "success": True,
            "data": {"name": "Alex"}
        }

    monkeypatch.setattr(agent, "call_hr_tool", fake_call_hr_tool)

    state = {
        "active_flow": "apply_leave",
        "collected_data": {"leave_type": "sick"},
        "messages": []
    }

    result = asyncio.run(
        agent.run_agent("20-12-2026", "EMP101", state)
    )

    assert result["success"] is False
    assert "Invalid date" in result["message"]
    assert "start_date" not in state["collected_data"]
    assert state["active_flow"] == "apply_leave"


def test_agent_rejects_end_date_before_start_date(monkeypatch):
    async def fake_call_hr_tool(tool_name, arguments):
        return {
            "success": True,
            "data": {"name": "Alex"}
        }

    monkeypatch.setattr(agent, "call_hr_tool", fake_call_hr_tool)

    state = {
        "active_flow": "apply_leave",
        "collected_data": {
            "leave_type": "sick",
            "start_date": "2026-12-22"
        },
        "messages": []
    }

    result = asyncio.run(
        agent.run_agent("2026-12-20", "EMP101", state)
    )

    assert result["success"] is False
    assert "End date cannot be before start date" in result["message"]
    assert "end_date" not in state["collected_data"]
    assert state["active_flow"] == "apply_leave"


def test_agent_cancels_unfinished_application():
    state = {
        "active_flow": "apply_leave",
        "collected_data": {
            "leave_type": "sick",
            "start_date": "2026-12-20"
        },
        "messages": []
    }

    result = asyncio.run(
        agent.run_agent("cancel", "EMP101", state)
    )

    assert result["success"] is True
    assert state["active_flow"] is None
    assert state["collected_data"] == {}
    assert "cancelled" in result["message"].lower()


def test_agent_restarts_application():
    state = {
        "active_flow": "apply_leave",
        "collected_data": {
            "leave_type": "sick",
            "start_date": "2026-12-20"
        },
        "messages": []
    }

    result = asyncio.run(
        agent.run_agent("restart leave application", "EMP101", state)
    )

    assert result["success"] is True
    assert state["active_flow"] == "apply_leave"
    assert state["collected_data"] == {}
    assert "Casual or sick" in result["message"]


def test_agent_handles_insufficient_leave_balance(monkeypatch):
    calls = []

    async def fake_call_hr_tool(tool_name, arguments):
        calls.append((tool_name, arguments))

        if tool_name == "employee_information":
            return {
                "success": True,
                "data": {"name": "Alex"}
            }

        if tool_name == "apply_for_leave":
            return {
                "success": False,
                "message": "Insufficient leave balance"
            }

    monkeypatch.setattr(agent, "call_hr_tool", fake_call_hr_tool)

    state = create_state()

    async def run_conversation():
        await agent.run_agent(
            "I want to apply for leave", "EMP101", state
        )
        await agent.run_agent("casual", "EMP101", state)
        await agent.run_agent("2026-12-20", "EMP101", state)
        await agent.run_agent("2026-12-28", "EMP101", state)

        return await agent.run_agent(
            "Personal work", "EMP101", state
        )

    result = asyncio.run(run_conversation())

    assert result["success"] is False
    assert result["message"] == "Insufficient leave balance"
    assert calls[-1][0] == "apply_for_leave"
    assert state["active_flow"] is None
    assert state["collected_data"] == {}
