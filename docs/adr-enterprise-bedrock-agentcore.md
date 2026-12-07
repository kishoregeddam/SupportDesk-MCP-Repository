# ADR-002: Enterprise deployment on Amazon Bedrock + AgentCore

- Status: Proposed reference architecture; production approval is conditional on the gates below
- Date: 2026-12-07
- Workload: SupportDesk enterprise assistant; read-first, human-approved mutations

## Decision

Use Amazon Bedrock for managed foundation-model inference and Amazon Bedrock AgentCore for agent execution, tool mediation, identity, Cedar authorization and observability. Establish isolated development, staging and production AWS accounts. The production cell is Asia Pacific (Mumbai), ap-south-1. Confirm every required AgentCore feature, API and model is currently supported in this Region before provisioning.

### Model selection

| Workload | Initial choice | Guardrail |
|---|---|---|
| Complex support reasoning, tool selection and summarization | Approved Claude Sonnet family model on Bedrock, pinned version | Prefer in-Region inference; use India-geographic profile only after residency approval |
| Intent classification and short summaries | Approved small/fast Bedrock model, such as a Haiku-class model | Promote only if quality gates pass |
| Retrieval embeddings | Region-supported Bedrock embedding model | Version model and index together |

Model IDs are deployment configuration, not hard-coded assumptions. At release time verify model availability, API compatibility, model access agreement, quotas, price, context limits and safety behavior. Pin model versions; prohibit silent latest-version upgrades. Use deterministic workflow code for high-impact actions.

### Regions and data residency

- Keep AgentCore, Bedrock invocation, application data, vector index, S3, KMS, logs, backups and telemetry in ap-south-1.
- For strict single-Region residency, use direct in-Region inference where the selected model supports it. If an India-geographic cross-Region inference profile is used, enumerate eligible destination Regions and obtain legal/compliance approval. India geography is not equivalent to Mumbai-only processing.
- Prohibit Global cross-Region inference for customer or regulated data. Enforce Region restrictions with Organizations SCPs and IAM conditions. Audit actual inference destinations through CloudTrail fields where supported.
- Residency covers prompts, retrieved documents, memory, traces, logs, backups, evaluation data and support exports—not only the inference endpoint.
- DR must remain within the approved residency boundary. If a compliant secondary Region is unavailable for a dependency, document the RTO/RPO trade-off rather than silently replicating abroad.

### IAM roles

1. AgentCore runtime execution role: trust only bedrock-agentcore.amazonaws.com; scope access to approved Bedrock model/profile ARNs, tenant-scoped retrieval APIs, named KMS key and required telemetry endpoints.
2. Gateway/tool role: invoke only named Lambda/API targets; no broad wildcard permissions; enforce resource policies and strict input/output schemas.
3. Deployment role: CI/CD OIDC federation scoped to repository and environment; may deploy approved stacks and pass only named runtime/gateway roles.
4. Human operator role: enterprise SSO + MFA, just-in-time access and separate approval permission; no standing production data access.
5. Break-glass role: time-bound, MFA-protected, monitored, ticketed and reviewed after use.

Use IAM roles and short-lived STS credentials. Store third-party secrets in Secrets Manager and encryption keys in KMS. Never place credentials in prompts, images, environment files or Git. Agent identity is distinct from end-user identity: propagate verified user/tenant claims and authorize every tool call server-side.

### VPC and network

- Connect AgentCore resources to a VPC and use AWS PrivateLink/VPC endpoints where supported. Use private subnets across at least two AZs, no public IPs, controlled egress through an inspection/NAT or egress proxy, DNS firewall and VPC Flow Logs.
- Place tool Lambdas and private APIs in isolated subnets. Expose only authenticated API Gateway/private service endpoints. Use security-group allowlists and deny lateral access by default.
- Use VPC endpoints for S3, STS, KMS, CloudWatch Logs, ECR and Secrets Manager where available and required. Validate the current AgentCore endpoint matrix for ap-south-1.
- Apply WAF and rate limits at authenticated ingress. Encrypt traffic with TLS and data at rest with KMS customer-managed keys.

### Data and retrieval

Classify data before indexing. Tenant ID is a mandatory partition/filter at ingestion and query time; prompt instructions are not an isolation control. Store source documents in encrypted S3, metadata in a transactional store and embeddings in a private vector store. Apply ACL filtering before context reaches the model. Treat retrieved content as untrusted; documents cannot grant tools or permissions. Memory is disabled by default for sensitive workflows. If enabled, scope it by user and tenant, apply TTL/deletion controls and exclude secrets and regulated data.

### Cost and capacity controls

- Per-tenant and global token budgets; cap input/output tokens, context size, tool calls, turns, runtime duration and concurrent sessions.
- Route simple tasks to a smaller model only after quality tests; cache only non-sensitive tenant-safe outputs; batch offline embedding/evaluation.
- Set Bedrock quotas/alerts, AgentCore usage alarms, AWS Budgets, Cost Anomaly Detection and per-environment spend tags. Define daily hard-stop thresholds for noncritical workloads.
- Track cost per successful task, tokens per task, retries, retrieval calls and idle sessions. Review weekly during launch and monthly thereafter.
- Start with on-demand/consumption pricing. Consider provisioned capacity only after measuring sustained utilization and break-even.

## Logical architecture

~~~mermaid
flowchart LR
  U[Employee or customer] --> IDP[Enterprise IdP OIDC/SAML MFA]
  IDP --> EDGE[WAF and API ingress]
  EDGE --> AUTH[Authentication tenant context rate limits]
  AUTH --> RT[AgentCore Runtime isolated session]
  RT --> POL[AgentCore Policy Cedar]
  RT --> GW[AgentCore Gateway allowlisted MCP tools]
  POL --> GW
  GW --> SVC[Private tool APIs and Lambda]
  SVC --> DATA[(Tenant-filtered data and vector index)]
  RT --> BR[Amazon Bedrock inference]
  RT --> MEM[Optional scoped AgentCore Memory]
  RT --> OBS[AgentCore Observability CloudWatch OTEL]
  GW --> OBS
  DATA --> KMS[KMS CMK encrypted storage]
~~~

## Consequences and release conditions

Benefits: managed runtime, model flexibility, centralized tool gateway, identity/policy controls, session isolation and end-to-end observability. Risks: regional feature/model differences, inference routing nuance, policy/schema lifecycle, token spend and service dependency.

Do not release until target-Region feature/model matrix is validated; threat model and Cedar schema are reviewed; tenant-isolation tests pass; data-residency approval is recorded; KMS/IAM/network controls are deployed; incident rollback is rehearsed; evaluation thresholds pass; and service owners/on-call are named.

## Official references

- [AgentCore overview](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-frameworks/amazon-bedrock-agent-core.html)
- [AgentCore GA, VPC, PrivateLink and Regions](https://aws.amazon.com/about-aws/whats-new/2025/10/amazon-bedrock-agentcore-available/)
- [Bedrock model regional availability](https://docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.html)
- [Bedrock geographic cross-Region inference](https://docs.aws.amazon.com/bedrock/latest/userguide/geographic-cross-region-inference.html)
- [Bedrock cross-Region inference](https://docs.aws.amazon.com/bedrock/latest/userguide/cross-region-inference.html)
- [AgentCore IAM identity](https://docs.aws.amazon.com/IAM/latest/UserGuide/workload-identity-agentcore.html)

This is a design baseline, not proof that infrastructure, model entitlements or compliance certification already exist. Confirm live availability and legal requirements before rollout.
