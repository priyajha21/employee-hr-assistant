
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def get_registered_tools():

    server_path = Path(__file__).parent.parent / "mcp_server.py"

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_path)]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.list_tools()

            return {tool.name for tool in result.tools}


def test_mcp_server_exposes_all_six_tools():

    tool_names = asyncio.run(get_registered_tools())

    expected_tools = {
        "employee_information",
        "leave_balance",
        "hr_policy",
        "apply_for_leave",
        "list_leave_requests",
        "cancel_leave"
    }

    assert tool_names == expected_tools
