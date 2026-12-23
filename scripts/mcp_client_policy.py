import asyncio, json, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
async def call(s, name, args):
    res = await s.call_tool(name, args)
    text = res.content[0].text
    label = 'ERROR' if res.isError else 'OK'
    print(f'{name}({json.dumps(args)}) -> {label}')
    print('  ' + text[:200].replace(chr(10), ' '))
async def main():
    params = StdioServerParameters(command=sys.executable, args=['-m', 'ops_context.server'], env={'OPS_CONTEXT_DATA_PATH': 'data/documents.json'})
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            snap = json.loads((await s.call_tool('context_snapshot', {})).content[0].text)
            print('counts:', json.dumps(snap['counts']))
            await call(s, 'search', {'query': 'secret'})
            await call(s, 'fetch_document', {'source_id': 'src_secret_001'})
            await call(s, 'fetch_document', {'source_id': 'src_restricted_001', 'require_strict_acl': True})
            await call(s, 'fetch_document', {'source_id': 'src_ops_003', 'require_strict_acl': True})
            await call(s, 'fetch_document', {'source_id': 'src_ops_001', 'source_revision': 'rev-3', 'max_chars': 120})
asyncio.run(main())
