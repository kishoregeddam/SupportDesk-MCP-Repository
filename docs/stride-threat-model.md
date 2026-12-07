# STRIDE threat model — SupportDesk MCP

## Scope and assumptions
In scope: operator, agent/MCP client, MCP server, HMAC token issuance/validation, fixed ticket tools, local ticket fixture and destructive ticket closure. Ticket descriptions and user-supplied text are attacker-controlled. The current implementation is a local stdio lab with synthetic data; production ticket integrations, identity provider and deployment platform are not implemented.

## System flow
`Operator → MCP client → stdio MCP server → authentication/authorization → input guardrails → fixed tool → ticket store`. Tool results return through the client to the operator. Ticket closure additionally requires an interactive confirmation and a ticket-specific approval scope.

## STRIDE analysis
| Category | Threat scenario | Impact | Existing controls | Residual risk / recommended action |
|---|---|---|---|---|
| **Spoofing** | Attacker forges a caller identity or presents a stolen token to invoke ticket tools. | Unauthorized access or changes. | HMAC-SHA256 signature; subject, audience and expiry validation; server validates every call. | Shared secret and local issuer are lab-only. Use OAuth 2.1/mTLS, managed keys, rotation/revocation and per-user identity in production. |
| **Tampering** | Malicious user changes arguments, ticket identifiers or returned ticket text to influence processing. | Incorrect records or unauthorized state change. | Input validation/sanitization; fixed tool schemas; server-side scope checks; ticket-specific write scope; bounded untrusted outputs. | Add integrity/version checks on production records, transactional writes and immutable audit events. |
| **Repudiation** | Operator denies approving a closure or service denies executing it. | Disputes cannot be resolved. | Current CLI confirmation and application flow provide a limited local interaction boundary. | No durable, tamper-evident audit trail or verified approver identity is implemented. Record actor, approval ID, target, timestamp, decision and result in append-only storage. |
| **Information Disclosure** | Agent exposes customer PII or secrets from ticket content, logs, or tool results. | Privacy breach and credential compromise. | Read scopes, bounded/sanitized outputs, untrusted-data marking; secrets excluded from repository via environment configuration. | Add field-level redaction, tenant/record authorization, encryption, retention controls, secret scanning and DLP alerts. |
| **Denial of Service** | Attacker floods requests, supplies oversized content, or repeatedly invokes expensive tools. | Service exhaustion or loss of availability. | Input length bounds and fixed, simple tools. | Rate limits, quotas, concurrency/time limits, pagination, circuit breakers and resource monitoring are not implemented. |
| **Elevation of Privilege** | Read-only caller invokes closure, or prompt injection convinces agent to perform a privileged action. | Unauthorized destructive operation. | Separate read/write scopes; exact-ticket approval scope; explicit confirmation; server-side authorization; deterministic tool routing. | Terminal confirmation is not strong identity proof. Use an independent approval service, policy engine, one-time approval IDs and replay protection. |

## Priority risks
1. **Prompt injection / tool poisoning:** untrusted user or ticket text attempts to override agent policy or trigger tools. Enforce data/instruction separation, fixed tool routing, policy checks at the server and red-team tests.
2. **Unauthorized destructive action:** stolen credentials or a compromised client attempts closure. Enforce least privilege, exact-target approvals, independent approver authentication and replay-safe authorization.
3. **Sensitive data disclosure:** PII or secrets appear in tool results or logs. Apply field-level authorization/redaction, data minimization, retention limits and DLP monitoring.

## Security acceptance criteria
- Missing, invalid, expired, wrong-audience or insufficient-scope credentials are rejected.
- Read credentials cannot close tickets; approval is bound to the exact ticket and authenticated subject.
- Ticket text cannot add tools, change scopes or override system policy.
- Untrusted content is bounded, tagged and not interpreted as executable instructions.
- Sensitive fields are not emitted to unauthorized principals or routine logs.
- Denied and approved actions produce attributable audit events in production.
