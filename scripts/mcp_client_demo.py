import asyncio, json, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
async def main():
    params=StdioServerParameters(command=sys.executable,args=['-m','ops_context.server'],env={'OPS_CONTEXT_DATA_PATH':'data/documents.json'})
    async with stdio_client(params) as (r,w):
        async with ClientSession(r,w) as s:
            init=await s.initialize()
            print('server:',init.serverInfo.name,'| protocol',init.protocolVersion)
            tools=await s.list_tools()
            for t in tools.tools: print('tool:',t.name)
            res=await s.call_tool('search',{'query':'readiness evidence','limit':2})
            print(json.dumps(json.loads(res.content[0].text),indent=2)[:1400])
asyncio.run(main())
