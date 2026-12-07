# Monitoring signals and alert catalogue

The current reference app is a local lab and does not ship a production telemetry backend. The signals below define the minimum production instrumentation and alert rules.

| Priority risk | Signals to collect | Alert condition (initial threshold; tune to baseline) | Response |
|---|---|---|---|
| Prompt injection / tool poisoning | Injection classifier flags; suspicious ticket text; untrusted-content source; model-to-tool decision trace; tool registry/schema hash changes | Any attempt to access secrets or bypass policy; or ≥3 injection flags from one principal/session within 10 minutes; any unapproved tool/schema change | Halt session, quarantine source, disable implicated tool, preserve trace and investigate |
| Unauthorized destructive action / privilege escalation | Auth failures by subject; scope denials; write attempts; approval subject/target mismatch; approval reuse; closure audit events | Any write without valid ticket-specific approval; any subject/target mismatch; ≥5 auth/scope denials per principal in 5 minutes | Deny write, revoke suspect credential, disable write tool if integrity is uncertain, investigate actor and target |
| PII / secret disclosure | Sensitive-field access; redaction/DLP matches; outbound destination and volume; secret-pattern detections in logs/tool results | Any confirmed secret exposure; any PII transfer to an unapproved destination; or unusual export volume above approved baseline | Block response/egress, contain session, rotate exposed secrets, assess privacy impact and notify required owners |

## Common telemetry fields
Timestamp (UTC), request/session ID, principal/subject, tenant, tool name, tool version/schema hash, resource identifier (pseudonymized), authorization scope/result, approval ID/result, policy version, injection flag, data classification, redaction result, latency and error code.

## Logging safeguards
- Never log raw credentials, signing keys, bearer tokens, full prompts or unrestricted ticket bodies.
- Redact or tokenize PII; restrict log access; encrypt in transit and at rest; define retention and deletion.
- Synchronize clocks; use append-only or tamper-evident storage for approval and write events.
- Correlate model traces with MCP calls without making model-generated explanations the sole evidence.

## Operational ownership
Assign a 24/7 alert owner before production. Test alerts with tabletop and synthetic events; document escalation, suppression, severity and service-level objectives. Thresholds above are starting points, not measured baselines.
