# AgentCore authorization policy matrix (Cedar)

## Enforcement model

Use AgentCore Policy with Cedar at the tool boundary (Gateway), and repeat critical checks in backing services. Cedar is authorization, not input validation or prompt safety. The runtime supplies verified principal attributes from authenticated identity; the tool adapter supplies resource attributes from authoritative records. Never trust model-generated tenant, role, approval or resource attributes.

**Illustrative schema contract:** Agent principal with tenantId, environment and riskTier; Ticket resource with tenantId, status, classification and id; actions Action::"ticket.read", Action::"ticket.close" and Action::"customer.export". Add the schema and entity construction to the deployed Policy Engine, and validate syntax against that exact schema in CI.

## Policy matrix

| ID | Action | Permit conditions | Deny / fallback |
|---|---|---|---|
| CEDAR-01 | Read ticket | Agent tenant equals ticket tenant; approved production agent; classification within clearance | Deny cross-tenant, restricted classification or missing claims |
| CEDAR-02 | Close ticket | Same tenant; ticket open; agent approved for close; verified human approval references exact ticket, tenant, action and expiry | Deny missing, stale, reused or mismatched approval; no model-only approval |
| CEDAR-03 | Export customer data | Designated human export role only; approved purpose; allowlisted destination; step-up authentication | Default deny for autonomous agents; deny bulk export and unapproved destinations |
| CEDAR-04 | Invoke tool | Tool ID in deployment allowlist and environment; session risk below threshold | Deny unknown tools, arbitrary URLs and dynamic tool discovery |

## Cedar policy examples

These templates assume the schema/attributes above. Bind approval claims to a cryptographically verified approval service, then compile and test against the deployed schema before publishing.

~~~cedar
// CEDAR-01: tenant isolation and classification gate
permit(
  principal is Agent,
  action == Action::"ticket.read",
  resource is Ticket
)
when {
  principal.tenantId == resource.tenantId &&
  principal.environment == "prod" &&
  resource.classification != "restricted"
};
~~~

~~~cedar
// CEDAR-02: close only with a verified, exact-resource approval
permit(
  principal is Agent,
  action == Action::"ticket.close",
  resource is Ticket
)
when {
  principal.tenantId == resource.tenantId &&
  principal.environment == "prod" &&
  resource.status == "open" &&
  principal.approvedClose == true &&
  context.approval.verified == true &&
  context.approval.tenantId == resource.tenantId &&
  context.approval.ticketId == resource.id &&
  context.approval.action == "ticket.close" &&
  context.approval.expiresAt > context.now &&
  context.approval.consumed == false
};
~~~

~~~cedar
// CEDAR-03: autonomous agents may not export customer records
forbid(
  principal is Agent,
  action == Action::"customer.export",
  resource
);
~~~

CEDAR-04 is enforced by the Gateway published tool set and deployment configuration. Add a Cedar policy over a Tool resource only if the deployed Gateway schema exposes tool identity as an authorization resource; do not invent unsupported entity types.

## Mandatory enforcement details

- Default deny: no matching permit means no access; explicit forbids override permits.
- Approval service: issue single-use, short-lived approvals bound to user, tenant, exact resource, action, policy version and request hash. Atomically consume before mutation; idempotency keys prevent duplicate side effects.
- Identity: user identity comes from enterprise IdP; agent identity from AgentCore. Retain both in audit context. Never accept actor/tenant claims supplied only in natural language.
- Tool adapter: validate JSON schema, canonicalize IDs, enforce limits, and re-check tenant/object state immediately before writes.
- Audit: record decision, policy ID/version, principal, user, tenant, action, resource, approval reference, correlation ID and outcome; redact payloads/secrets.
- CI: Cedar schema validation, policy unit tests (allow and deny), cross-tenant adversarial tests, mutation tests, policy diff review and signed policy artifact promotion.
- Change control: version policies, canary new bundles, retain last-known-good version and require rollback path.

## Required negative tests

1. Agent A reads tenant B ticket: DENY.
2. Restricted ticket classification: DENY.
3. Close without approval: DENY.
4. Approval for a different ticket, tenant or action: DENY.
5. Expired or consumed approval: DENY.
6. Agent attempts customer export: DENY.
7. Agent requests unregistered tool or arbitrary URL: DENY.
8. Correct tenant, clearance, open ticket and fresh exact approval: PERMIT; mutation succeeds once only.

References: [Cedar language](https://docs.cedarpolicy.com/), [AgentCore overview](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-frameworks/amazon-bedrock-agent-core.html), [AgentCore Gateway](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway.html).
