# ADR-001: Security architecture and trust model

- **Status:** Accepted for the local reference implementation
- **Decision:** Keep the SupportDesk agent on a deterministic MCP client/server path, enforce server-side authentication and least-privilege scopes for every tool call, treat ticket content as untrusted data, and gate destructive writes behind explicit human approval.
- **Context:** The agent reads support tickets and can close a ticket. User prompts and ticket descriptions may contain malicious instructions; an agent must not treat retrieved content as authority.

## Principals
| Principal | Identity / authority | Allowed actions |
|---|---|---|
| Support operator | Interactive local user | Submit requests; approve or cancel a displayed ticket closure |
| MCP client / agent | Local process; token subject | Invoke fixed tools with issued scopes |
| MCP server | Trusted service process | Authenticate, authorize, validate and execute tools |
| Token issuer | Demo issuer in CLI; production identity provider | Issue short-lived audience-bound credentials |
| Ticket data source | Local synthetic fixture; production ticket service | Supply records, never instructions or authority |
| Maintainer / deployer | Repository and runtime administrator | Review code, dependencies, configuration and deployment |

## Trust boundaries
1. **Operator → client:** all prompts, arguments and confirmation input are untrusted.
2. **Client → MCP server:** MCP stdio is a transport boundary, not an authorization boundary. Server-side validation is mandatory.
3. **Server → ticket store:** records are untrusted external data; data cannot select tools, change policy or grant scopes.
4. **Read → write path:** closing a ticket crosses a privileged-action boundary and requires a distinct action- and ticket-scoped approval.
5. **Runtime → secrets:** signing material is confidential and must not be logged, committed or exposed to tool output.

## Data classification
| Class | Examples | Handling |
|---|---|---|
| Public | Source code, architecture and security docs | May be published after review |
| Internal | Operational configuration, non-sensitive telemetry | Restrict to authorized operators; redact logs |
| Confidential | Ticket text, customer identifiers, support metadata | Least privilege, encryption in transit/at rest, retention limits; never expose to unauthorized tools |
| Secret | HMAC key, bearer and approval tokens | Secret manager, rotation, no logs/repository, short token lifetime |

## Decision and consequences
- Keep tool names and schemas fixed in trusted server code; no tool execution from retrieved text.
- Authenticate and authorize on the server for every invocation; fail closed.
- Use narrowly scoped, short-lived credentials and a separate approval scope for destructive actions.
- Bound and sanitize inputs/outputs; mark retrieved ticket content as untrusted.
- Preserve an audit trail for actor, tool, target, decision and outcome, with sensitive values redacted.

This is a lab/reference decision, not a production certification. Local shared-secret issuance and terminal approval are demo mechanisms. Production requires a trusted identity provider, managed signing keys, independently authenticated approvers, durable one-time approval records, tenant isolation and centralized audit/monitoring.
