from __future__ import annotations
import argparse, asyncio, json, os, sys
from pathlib import Path
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'server'))
from security import mint_token
load_dotenv(ROOT/'.env')
SECRET=os.getenv('SUPPORTDESK_MCP_SECRET','')
USER=os.getenv('SUPPORTDESK_USER','support-operator')
if len(SECRET)<32:
    raise SystemExit('Set SUPPORTDESK_MCP_SECRET (at least 32 characters) in .env')
SERVER=ROOT/'server'/'server.py'
async def invoke(tool: str, arguments: dict):
    # Pass only the one server credential; do not inherit unrelated parent secrets.
    env={'SUPPORTDESK_MCP_SECRET':SECRET}
    params=StdioServerParameters(command=sys.executable,args=[str(SERVER)],env=env,cwd=str(ROOT))
    async with stdio_client(params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            result=await session.call_tool(tool,arguments=arguments)
            if result.isError:
                detail='; '.join(getattr(item,'text','') for item in result.content)
                raise RuntimeError(detail or 'MCP tool call failed')
            values=[]
            for item in result.content:
                if getattr(item,'text',None):
                    try: values.append(json.loads(item.text))
                    except json.JSONDecodeError: values.append(item.text)
            return values[0] if len(values)==1 else values
async def run(args):
    read_token=mint_token(USER,['tickets:read'])
    if args.command=='search':
        result=await invoke('search_tickets',{'keyword':args.keyword,'access_token':read_token})
    elif args.command=='details':
        result=await invoke('get_ticket_details',{'ticket_id':args.ticket_id,'access_token':read_token})
    elif args.command=='trends':
        result=await invoke('analyze_ticket_trends',{'access_token':read_token})
    else:
        ticket=await invoke('get_ticket_details',{'ticket_id':args.ticket_id,'access_token':read_token})
        print(json.dumps({'approval_required':True,'ticket':ticket},indent=2))
        if input(f"Close ticket {args.ticket_id}? Type 'yes' to approve: ").strip().lower()!='yes':
            print('Cancelled; no change was made.'); return
        approval=mint_token(USER,[f'ticket:close:{args.ticket_id}'],ttl=60)
        result=await invoke('close_ticket',{'ticket_id':args.ticket_id,'access_token':read_token,'approval_token':approval})
    print(json.dumps(result,indent=2,ensure_ascii=False))
def main():
    parser=argparse.ArgumentParser(description='Secure SupportDesk MCP agent client')
    sub=parser.add_subparsers(dest='command',required=True)
    search=sub.add_parser('search'); search.add_argument('keyword')
    details=sub.add_parser('details'); details.add_argument('ticket_id',type=int)
    close=sub.add_parser('close'); close.add_argument('ticket_id',type=int)
    sub.add_parser('trends')
    args=parser.parse_args()
    try: asyncio.run(run(args))
    except Exception as exc: raise SystemExit(f'SupportDesk request failed: {type(exc).__name__}: {exc}')
if __name__=='__main__': main()