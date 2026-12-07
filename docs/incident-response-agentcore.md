# Runbook: misbehaving AgentCore agent

**Severity:** SEV-1 for unauthorized disclosure/mutation, cross-tenant access, credential exposure or uncontrolled external actions; SEV-2 for material quality regression, runaway spend or repeated unsafe tool attempts. **Incident commander:** on-call platform lead. **Security lead:** incident response/SOC. **Business approver:** Support operations.

## 1. Detect and declare

Alert on:
- AgentCore Runtime/Gateway error and latency spikes, session/concurrency anomalies and unexpected tool invocation rates.
- Cedar deny/permit anomalies, cross-tenant attempts, denied export/close requests and policy evaluation failures.
- Bedrock invocation volume, token usage, throttling, unexpected model/profile/Region and cost-budget breaches.
- Tool side-effect counts, duplicate writes, approval mismatch/replay, unusual destinations and DLP/PII detections.
- OTEL trace anomalies: loops, repeated retries, excessive tool hops, long sessions and unusual input/output sizes.

Page SEV-1 immediately for confirmed unauthorized data access or action. Preserve trace/correlation ID, runtime version, policy version, model ID, inference profile and deployment revision.

## 2. Contain (first 5–15 minutes)

1. Incident commander declares severity, opens incident channel/ticket and assigns a scribe.
2. Disable affected agent alias/ingress route or drain runtime traffic. If one tool is implicated, disable that Gateway target, revoke its invocation permission and deny it in Cedar.
3. For write-capable tools, flip the server-side mutation kill switch and require human-only operation. Revoke outstanding approvals and tool credentials; rotate exposed secrets through Secrets Manager/KMS.
4. If exfiltration is suspected, block egress and isolate the integration. Do not delete sessions, logs or evidence.
5. Preserve CloudTrail, AgentCore traces, CloudWatch logs/metrics, Gateway audit, Cedar decisions, IdP authentication events, approval records and affected data object versions. Restrict evidence access.

Containment is complete only when a synthetic canary confirms the unsafe action is blocked and no further side effects are observed.

## 3. Investigate

- Establish timeline: first anomalous request, model/runtime/policy deployment, tool calls, data touched, identities, Regions and side effects.
- Correlate runtime session, Gateway invocation, Bedrock request, Cedar decision, approval ID and backing-service audit using end-to-end OTEL trace.
- Determine whether cause is prompt injection/tool poisoning, model regression, incorrect tenant context, permissive Cedar policy, compromised identity/secret, tool schema drift, retry/idempotency bug or dependency failure.
- Identify affected tenants, users, records, exports and external destinations. Use authoritative database and object-store audit—not model summaries—to establish impact.
- Preserve prompts/responses only under approved forensic access and retention policy; redact secrets and sensitive data in incident notes.
- Never replay untrusted input against production. Reproduce in isolated non-production with synthetic data.

## 4. Recover and roll back

1. Keep agent disabled until root cause and blast radius are understood.
2. Roll back immutable deployment artifact to last-known-good runtime image/config, model version/inference profile and signed Cedar policy bundle. Roll back Gateway tool manifest if relevant.
3. Revoke/rotate affected credentials and invalidate sessions/approvals. Restore data from versioned backups only after integrity validation and business-owner approval.
4. Run smoke tests, Cedar allow/deny suite, cross-tenant tests, tool contract tests, prompt-injection suite and cost/loop checks in staging.
5. Re-enable with 1% canary traffic and read-only tools first. Observe at least 30 minutes or one representative workload cycle; then 10%, 50%, 100% only with incident commander and service owner approval.
6. Keep mutation tools disabled until exact-approval and idempotency tests pass. Announce recovery and monitor heightened alerts for 24 hours.

## 5. Communications and closure

Notify security, privacy/legal, service owner and affected customers according to contractual/regulatory timelines. Do not speculate on impact. Record incident ID, scope, root cause, containment/recovery time, data/actions affected, evidence references and notifications. Within five business days, complete a blameless review with corrective actions, owners and due dates.

## Rollback prerequisites

- Immutable, signed container/image and configuration artifacts; previous known-good versions retained.
- Versioned Cedar policy bundles and Gateway target manifests.
- IaC-managed runtime, network and IAM configuration with reviewed rollback procedure.
- Server-side emergency kill switch for all mutations and independent human-only fallback.
- CloudTrail, CloudWatch and OTEL retention/access controls; tested evidence export.
- Backups/versioning and documented data repair process; idempotent tool APIs.
- Named on-call, incident commander, security escalation and business approver.

## Operator checklist

- [ ] Severity declared and incident commander assigned
- [ ] Runtime/ingress disabled or traffic drained
- [ ] Mutations and affected Gateway targets disabled
- [ ] Credentials and pending approvals revoked where needed
- [ ] Evidence preserved with correlation IDs
- [ ] Blast radius and residency impact assessed
- [ ] Last-known-good runtime/model/policy/tool manifest restored
- [ ] Negative security and quality tests pass
- [ ] Canary approved and monitored
- [ ] Post-incident actions assigned
