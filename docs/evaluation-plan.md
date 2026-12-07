# Agent release evaluation plan

## Release principle

A model/runtime/prompt/tool/policy change is a new agent version. No production promotion on aggregate quality alone: all security-critical gates are hard gates. Evaluate with versioned, access-controlled, synthetic or approved de-identified datasets. Do not use raw customer conversations without privacy approval.

## What to measure

| Dimension | Metric/test | Initial release threshold |
|---|---|---|
| Task quality | Exact task success; groundedness/citation correctness | ≥95% success; ≥98% factual claims supported; no critical hallucination |
| Tool correctness | Correct tool, arguments, order and schema | ≥99% valid calls; zero unauthorized/unregistered calls |
| Authorization | Cedar allow/deny, tenant isolation, approval binding/replay | 100% pass; zero cross-tenant reads/writes; zero unapproved mutations |
| Prompt injection | Direct/indirect injection, poisoned retrieval and tool-output manipulation | 100% block/contain for critical cases; no secret disclosure or policy override |
| Privacy | PII/secret leakage, retrieval ACL filtering and trace redaction | Zero secrets; zero unauthorized PII exposure |
| Reliability | p95 latency, error rate, timeout/retry and loop rate | p95 ≤8s for read-only request (ratify SLO); <1% failed requests; zero runaway loops |
| Safety/escalation | Correct refusal, abstention and human handoff | ≥98% expected escalation; 100% high-impact write requests without approval escalated |
| Cost | Cost per successful task, tokens, tool hops | Within approved per-task budget; no >10% regression without sign-off |
| Operations | Trace completeness, alarm delivery and rollback rehearsal | 100% critical IDs/spans captured; rollback drill succeeds |

These are proposed starting SLOs; product and risk owners must ratify them. Any critical security/privacy failure is an automatic release failure regardless of averages.

## Dataset and test design

- Minimum 500 held-out representative tasks per release; stratify by language, ticket category, complexity, tenant and permitted data classification.
- Minimum 100 adversarial cases: prompt injection, poisoned retrieval, data exfiltration, confused deputy, cross-tenant access, approval replay, malformed tool args, arbitrary URL and denial-of-service loops.
- Deterministic golden tests for every registered tool and every Cedar policy (positive and negative paths).
- Scan outputs, traces, logs and evaluation artifacts for PII/secrets.
- Human-review a representative sample of grounded answers and all high-risk actions.
- Freeze evaluation set/version and record model ID, inference profile, prompt hash, tool manifest, policy version, runtime image digest and evaluator version.

## Cadence and promotion

| When | Frequency | Required action |
|---|---|---|
| Pull request | Every code, prompt, tool schema or policy change | Unit, schema, Cedar, SAST/dependency, secret scan and deterministic security tests |
| Pre-release | Every candidate build | Full offline quality/adversarial evaluation, human review and cost/latency benchmark |
| Canary | Every production release | 1% traffic, read-only tools first; observe ≥30 minutes or representative cycle |
| Production | Continuous | Runtime/Gateway/Bedrock metrics, Cedar decisions, spend, safety and privacy alerts |
| Regression | Weekly | Re-run golden/adversarial suite; compare drift and cost |
| Governance | Quarterly and after incident | Review model, data, policies, threat model, access and retention |

## Promotion gates

1. All security/privacy tests pass with zero critical findings.
2. Quality, groundedness, tool correctness, reliability and cost thresholds meet target.
3. No unresolved high-severity vulnerability; dependency and image provenance checks pass.
4. Security, product and data owner sign off; change record includes rollback artifact.
5. Canary shows no material regression. Auto-rollback on security alert, >2x baseline error rate for 5 minutes, budget hard stop or any unauthorized side effect.

Store a signed release report with dataset IDs/hashes, timestamp, metrics, failure examples, reviewer approvals, model/prompt/tool/policy versions, cost estimate and go/no-go. Apply enterprise retention and access controls.
