# Architecture and data flow

```mermaid
flowchart LR
    U[Support operator] --> C[SupportDesk agent / MCP client]
    C -->|HMAC signed short-lived token| S[MCP server over stdio]
    C -->|search / details / trends / close| S
    S --> A[Authentication + scope validation]
    A --> G[Input validation + injection guardrails]
    G --> T[Tool router]
    T --> R[Read-only ticket search / details / trends]
    T -->|sensitive close operation| H[Human approval token validation]
    H --> W[Ticket fixture write]
    R --> D[(Synthetic tickets.json)]
    W --> D
    S -->|structured tool result| C
    C --> U
```

## Trust boundaries
1. Operator to client: command-line arguments and confirmation input are untrusted.
2. Client to MCP server: stdio is process-isolated but not a substitute for application authentication; every tool call includes a signed, expiring credential.
3. Server to ticket data: tool output is untrusted; fields are sanitized, bounded and tagged.
4. Sensitive write path: ticket closure requires a separate `ticket:close:{ticket_id}` scoped token created only after explicit interactive confirmation.

## Request flow
1. Client routes a support request to one fixed MCP tool.
2. It mints a short-lived HMAC token with minimum read scope.
3. MCP SDK client opens a stdio session and invokes the named tool.
4. Server verifies signature, expiration, audience and scope before processing.
5. Server validates inputs and returns sanitized ticket data.
6. For closure, client displays the exact ticket and requests explicit approval.
7. Server validates the action-specific approval scope and caller identity before writing.

The local token issuer is colocated with the CLI only to make the lab self-contained. For remote deployments, move issuance to a trusted identity provider and protect signing keys with a KMS/HSM.