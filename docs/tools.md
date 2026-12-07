# MCP tool catalogue

All tools are exposed by the Python MCP server in `server/server.py`. Each call must include an HMAC-signed `access_token` with the correct audience and scope.

| Tool | Purpose | Required input | Authorization |
|---|---|---|---|
| `search_tickets` | Search ticket title and description | `keyword`, `access_token` | `tickets:read` |
| `get_ticket_details` | Fetch one ticket by ID | `ticket_id`, `access_token` | `tickets:read` |
| `analyze_ticket_trends` | Count tickets by category and status | `access_token` | `tickets:read` |
| `close_ticket` | Change an open ticket to closed | `ticket_id`, `access_token`, `approval_token` | Caller auth + `ticket:close:{ticket_id}` approval scope |

## Input / output controls
- Query text is normalized, bounded and checked for common injection phrases.
- Ticket fields are normalized and bounded before return.
- Tool output labels ticket content as untrusted.
- Server independently checks token signature, expiry, audience and scope.
- Ticket closure requires a short-lived approval token scoped to the exact ticket ID and matching caller subject.