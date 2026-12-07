# Threat model — SupportDesk MCP

## Assets
- Ticket records and support metadata.
- Integrity of ticket status and sensitive actions.
- MCP server availability and tool execution authority.
- HMAC signing secret and short-lived bearer / approval tokens.

## Trust boundaries and data flows
See [architecture.md](architecture.md). Operator input crosses into the client; tool arguments and credentials cross the MCP stdio boundary; the server accesses local ticket data. Ticket descriptions are untrusted external content. The sensitive close operation crosses an additional human-approval boundary.

## Risks and mitigations

| Risk | Attack path / impact | Mitigations |
|---|---|---|
| Prompt injection in user input or ticket text | Attacker submits instructions to manipulate an agent or induce unauthorized tool use. | Reject instruction-like directives in search terms; strip control characters and cap length; label returned ticket text untrusted and flag suspicious content. Tool routing is deterministic, not driven by ticket text. |
| Unauthorized MCP tool invocation | Caller invokes tools without permission or reuses credentials outside their intended purpose. | HMAC-SHA256 signature, expiry, audience, subject and scope claims; read and write scopes separated; server validates each call. |
| Tool poisoning / malicious ticket content | Poisoned ticket contains fake instructions or tool directives and appears in search results. | Fixed server-defined tools; sanitized bounded records marked `untrusted_data`; suspicious text flagged; no dynamic tool discovery from ticket content. |
| Destructive action without consent | Compromised or mistaken client closes the wrong ticket. | Client displays exact target and requires `yes`; closure requires separate short-lived `ticket:close:{ticket_id}` approval token; server validates scope and matching subject. |
| Secret disclosure | Shared signing secret is committed or logged. | Environment-only secret, `.gitignore`, placeholder `.env.example`; tokens and secret are not returned by tools. |
| Local data tampering | Local actor edits fixture or replaces server process. | Dedicated OS account, restrictive file permissions, pinned dependencies and trusted server artifact. Fixture is non-production. |

## Implemented guardrails
1. Input sanitization: remove control characters, enforce length limits and reject common prompt-injection directives in user-provided search text.
2. Untrusted data handling: ticket fields are normalized, bounded and returned with `content_trust=untrusted_data`; instruction-like content is flagged.
3. Authentication and authorization: expiring HMAC token, audience, subject and least-privilege scopes are validated on every server tool call.
4. Human-in-the-loop: a separate action-scoped approval token is required for ticket closure, in addition to interactive confirmation.

## Residual risks and production requirements
- Shared HMAC secret copied into client and server is for this local lab only. Prefer OAuth 2.1 Authorization Code + PKCE for user clients or mTLS for service identity; use KMS/HSM-backed issuance, rotation and revocation.
- Demo approval token is issued by the CLI after terminal confirmation. Production must verify a separate authenticated approver, ticket-specific approval record, reason and one-time approval ID; enforce replay prevention transactionally.
- Stdio does not defend against a compromised local host or malicious executable. Pin dependencies and sandbox the service account.
- Ticket JSON is a fixture. Production storage requires access controls, audit trails, backups and privacy retention controls.