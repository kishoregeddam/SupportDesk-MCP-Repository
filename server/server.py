from fastmcp import FastMCP
from collections import Counter
import json
from pathlib import Path

mcp=FastMCP("SupportDeskMCP")
DATA_FILE=Path(__file__).parent/"tickets.json"

def load_tickets():
    with open(DATA_FILE) as f: return json.load(f)

@mcp.tool()
def search_tickets(keyword:str):
    return [t for t in load_tickets() if keyword.lower() in t["title"].lower()]

@mcp.tool()
def get_ticket_details(ticket_id:int):
    for t in load_tickets():
      if t['id']==ticket_id:return t
    raise ValueError('Ticket not found')

@mcp.tool()
def analyze_ticket_trends():
    return dict(Counter([t['category'] for t in load_tickets()]))

@mcp.resource('support://kb/password-reset')
def a(): return 'Password Reset Procedure'

@mcp.resource('support://kb/vpn-troubleshooting')
def b(): return 'VPN Troubleshooting Guide'

@mcp.prompt()
def incident_summary_prompt(ticket_title:str):
    return f'Summarize incident: {ticket_title}'

if __name__=='__main__': mcp.run()