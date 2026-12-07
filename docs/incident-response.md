# Incident-response runbook: suspected prompt injection or tool poisoning

## Trigger conditions
- Ticket/user content includes instructions to ignore policy, reveal secrets, call unrelated tools, or change authorization.
- Unexpected tool invocation, scope escalation, suspicious output, or attempted destructive action.
- A tool description/schema or server artifact changes unexpectedly.

## Immediate containment (first 15 minutes)
1. Stop the affected agent session; do not continue processing the suspect content.
2. Disable the implicated tool or write capability at the server/gateway. If authorization integrity is uncertain, revoke/rotate affected credentials and stop the service.
3. Preserve relevant request IDs, timestamps, tool names, sanitized inputs/outputs and approval events. Do not copy secrets or unnecessary PII into the incident record.
4. Identify affected tickets, users, tenants and downstream systems; prevent further writes.
5. Notify the on-call security and service owner through the established incident channel.

## Investigation
1. Identify the untrusted source: user prompt, ticket body, attachment, tool result, tool metadata or dependency.
2. Reconstruct the chain: session → model decision → tool call → authorization result → external side effect.
3. Compare tool registry/schema, server version, policy version and dependency lockfile with the approved baseline.
4. Determine whether credentials were exposed, reused or used with excess scope; rotate and revoke as needed.
5. Verify whether data was disclosed or records changed. Preserve evidence with access controls and chain-of-custody notes.

## Eradication and recovery
1. Remove/quarantine poisoned content or compromised tool metadata; patch the source and add regression tests.
2. Restore tools only after code, configuration, credentials and policy are reviewed.
3. Require fresh credentials and a verified approver for any pending destructive operation.
4. Reconcile affected ticket state with the source of truth; reverse changes only through an approved recovery process.
5. Monitor closely after restoration and keep high-risk write tools disabled until sign-off.

## Communications and post-incident
- Security lead coordinates incident severity, privacy/legal escalation and customer notification under applicable policy.
- Record timeline, scope, root cause, controls that failed, data affected, remediation owner and due date.
- Within five business days of containment, conduct a blameless review; add tests, detections and policy updates.
- Do not claim no impact until logs and downstream records have been checked.

## Recovery checklist
- [ ] Injection/tool-poisoning vector identified and contained
- [ ] Credentials rotated/revoked where exposure is possible
- [ ] Tool registry and deployed artifact integrity verified
- [ ] Unauthorized tool calls and side effects assessed
- [ ] Data exposure and affected records assessed
- [ ] Regression tests and monitoring alerts deployed
- [ ] Security and service owner approve re-enablement
