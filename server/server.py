from __future__ import annotations
import json
from collections import Counter
from pathlib import Path
from typing import Any
from mcp.server.fastmcp import FastMCP
from security import authenticate, sanitize_query, sanitize_record, validate_ticket_id, SecurityError

mcp = FastMCP('SupportDeskMCP')
DATA_FILE = Path(__file__).parent / 'tickets.json'

def load_tickets() -> list[dict[str, Any]]:
    with DATA_FILE.open(encoding='utf-8') as handle:
        return json.load(handle)

def save_tickets(tickets: list[dict[str, Any]]) -> None:
    temporary = DATA_FILE.with_suffix('.tmp')
    temporary.write_text(json.dumps(tickets, indent=2) + '\n', encoding='utf-8')
    temporary.replace(DATA_FILE)

def require(token: str, scope: str) -> dict[str, Any]:
    return authenticate(token, scope)

@mcp.tool()
def search_tickets(keyword: str, access_token: str) -> dict[str, Any]:
    require(access_token, 'tickets:read')
    safe = sanitize_query(keyword)
    results = [sanitize_record(t) for t in load_tickets()
               if safe.casefold() in (str(t.get('title', '')) + ' ' + str(t.get('description', ''))).casefold()]
    return {'query': safe, 'count': len(results), 'tickets': results}

@mcp.tool()
def get_ticket_details(ticket_id: int, access_token: str) -> dict[str, Any]:
    require(access_token, 'tickets:read')
    ticket_id = validate_ticket_id(ticket_id)
    for ticket in load_tickets():
        if ticket.get('id') == ticket_id:
            return sanitize_record(ticket)
    raise ValueError('Ticket not found')

@mcp.tool()
def analyze_ticket_trends(access_token: str) -> dict[str, Any]:
    require(access_token, 'tickets:read')
    tickets = load_tickets()
    return {'total': len(tickets), 'by_category': dict(Counter(t.get('category', 'Unknown') for t in tickets)),
            'by_status': dict(Counter(t.get('status', 'Unknown') for t in tickets))}

@mcp.tool()
def close_ticket(ticket_id: int, access_token: str, approval_token: str) -> dict[str, Any]:
    ticket_id = validate_ticket_id(ticket_id)
    caller = require(access_token, 'tickets:read')
    approver = require(approval_token, f'ticket:close:{ticket_id}')
    if caller['sub'] != approver['sub']:
        raise PermissionError('Approval subject does not match authenticated caller')
    tickets = load_tickets()
    for ticket in tickets:
        if ticket.get('id') == ticket_id:
            if ticket.get('status') == 'Closed':
                return {'ticket_id': ticket_id, 'status': 'Closed', 'message': 'Ticket already closed'}
            ticket['status'] = 'Closed'
            save_tickets(tickets)
            return {'ticket_id': ticket_id, 'status': 'Closed', 'approved_by': approver['sub']}
    raise ValueError('Ticket not found')

if __name__ == '__main__':
    mcp.run(transport='stdio')