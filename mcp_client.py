
import sys
import json
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


SERVER_PATH = Path(__file__).parent / "mcp_server.py"

server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(SERVER_PATH)]
)


async def call_hr_tool(tool_name, arguments):

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments=arguments
            )

            if result.isError:
                return {
                    "success": False,
                    "message": "MCP tool execution failed"
                }

            for content in result.content:

                if content.type == "text":

                    try:
                        return json.loads(content.text)

                    except json.JSONDecodeError:
                        return {
                            "success": True,
                            "message": content.text
                        }

            return {
                "success": False,
                "message": "No response received from MCP tool"
            }
