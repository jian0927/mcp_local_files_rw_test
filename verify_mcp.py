import asyncio

from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main() -> None:
    #url = "http://127.0.0.1:8000/mcp"
    url = "http://192.168.1.7:8000/mcp"

    async with streamablehttp_client(url) as (read, write, _get_session_id):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            tool_names = [t.name for t in tools.tools]
            print("tools:", tool_names)

            await session.call_tool(
                "write_file",
                {
                    "path": "verify_ping.txt",
                    "content": "hello from verify_mcp.py",
                    "overwrite": True,
                    "mkdirs": True,
                    "encoding": "utf-8",
                },
            )

            result = await session.call_tool(
                "read_file",
                {
                    "path": "verify_ping.txt",
                    "encoding": "utf-8",
                },
            )

            print("read_file result:")
            print(result)


if __name__ == "__main__":
    asyncio.run(main())
