from mcp import Client
import asyncio

class MCPRemoteClient:
    def __init__(self, server_cmd, args=[]):
        self.server_cmd = server_cmd
        self.args = args

    async def connect(self):
        self.client = Client(self.server_cmd, self.args)
        await self.client.start()
        return self

    async def call_tool(self, tool_name, **kwargs):
        result = await self.client.call_tool(tool_name, **kwargs)
        return result

    async def list_tools(self):
        return await self.client.list_tools()

    async def close(self):
        await self.client.close()


# ====== TEST ======
if __name__ == "__main__":
    async def main():
        # 예: KCD_MCP가 Node 기반 실행이라면
        client = MCPRemoteClient(
            server_cmd="node",
            args=["./kcd_mcp_server.js"]
        )
        c = await client.connect()

        print(await c.list_tools())
        print(await c.call_tool("searchDisease", keyword="감기"))

        await c.close()

    asyncio.run(main())
