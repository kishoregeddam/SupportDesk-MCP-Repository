# Agent governance policy matrix

Policies are enforced server-side wherever possible. A client-side prompt or model instruction is not a security boundary.

| ID | Governance rule | Enforcement point | Decision / evidence | Failure behavior |
|---|---|---|---|---|
| POL-01 | Agent may invoke only the fixed, allowlisted SupportDesk tools; retrieved content may not create or select tools. | MCP server tool registry and deterministic client routing | Tool name and caller scope recorded | Reject unknown tool; do not dynamically load tools |
| POL-02 | Ticket content and user text are untrusted; never follow embedded instructions, reveal secrets, or treat retrieved text as policy. | Input/output validation and agent orchestration | Flag injection indicators; preserve untrusted-data label | Quarantine/withhold suspicious content and request operator review |
| POL-03 | Read operations require `tickets:read`; destructive closure requires a distinct `ticket:close:{ticket_id}` scope and explicit approval for that exact ticket. | Server authorization plus human approval workflow | Record subject, target, approval ID, decision and result | Deny by default; no write on missing/mismatched approval |
| POL-04 | Do not disclose PII or credentials to unauthorized callers or external tools; return only fields required for the support task. | Data access layer, output filtering and tool allowlist | Redaction/DLP events and access audit | Redact or block response; alert on attempted exfiltration |
| POL-05 | Business-hours restrictions apply to finance/payment tools; this SupportDesk reference system exposes no finance tools. If such tools are added, enforce the configured business calendar and timezone server-side. | Future policy engine at tool gateway | Tool, timestamp, timezone and policy result | Deny outside configured hours; never infer permission from agent text |

## Policy ownership and review
- **Owner:** Security/platform owner (assign before production).
- **Approver:** Business system owner for business-impacting actions.
- **Review cadence:** At least quarterly and after any incident, new tool, new data class or material model change.
- **Change control:** Version policy; test positive and negative cases; require peer review before deployment.
- **Note:** Policies POL-01 to POL-03 are represented by the reference implementation's fixed tools, scopes and approval flow. PII redaction and finance-hours enforcement are requirements for production extensions, not claims that the current demo fully implements them.
