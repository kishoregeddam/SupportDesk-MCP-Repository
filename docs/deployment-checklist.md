# Production deployment checklist

This is a readiness gate, not an assertion that infrastructure has been provisioned.

## Account and Region
- [ ] Separate AWS accounts for development, staging and production; Organizations SCPs and centralized audit account.
- [ ] Confirm AgentCore Runtime, Gateway, Identity, Policy, Memory and Observability support in ap-south-1 for required APIs/features.
- [ ] Confirm exact Bedrock model ID, inference API, model access, quota and pricing in ap-south-1.
- [ ] Approve India-only processing or document the approved India-geographic inference profile and destinations.

## Security and data
- [ ] IAM roles use least privilege; no long-lived keys; CI uses OIDC federation.
- [ ] KMS CMKs, rotation, S3 bucket policies, encryption and backup lifecycle configured.
- [ ] Private subnets, VPC endpoints/PrivateLink, controlled egress, WAF/rate limits and Flow Logs configured.
- [ ] Tenant isolation enforced in application, retrieval, vector store and tool APIs.
- [ ] Cedar schema/policies compiled and positive/negative tests pass.
- [ ] Human approvals cryptographically bound to action/resource/tenant and single-use.
- [ ] Secrets and PII excluded from prompts, memory, logs and traces unless explicitly approved.
- [ ] Data retention, deletion, residency and backup/DR controls approved by Legal/Privacy.

## Operations
- [ ] OTEL traces, CloudWatch dashboards, CloudTrail audit and alerts enabled.
- [ ] Budget alarms, token limits, concurrency/session limits and emergency kill switch tested.
- [ ] Incident runbook and rollback drill completed; on-call rota named.
- [ ] Evaluation thresholds ratified and release report signed.
- [ ] Threat model, privacy review and architecture review approved.
- [ ] Service SLOs, RTO/RPO, owners and support escalation documented.

## Deployment sequence
1. Deploy network, KMS, logging and account guardrails via reviewed IaC.
2. Deploy runtime/gateway/policy resources and scoped roles.
3. Deploy private data and retrieval services with synthetic fixtures.
4. Run security, tenant-isolation, quality and cost tests in staging.
5. Canary read-only release; enable write tools only after separate business approval.
6. Verify alarms and rollback, then promote gradually.
