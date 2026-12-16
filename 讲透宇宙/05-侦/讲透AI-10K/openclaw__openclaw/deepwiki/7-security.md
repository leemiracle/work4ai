<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · page 7 Security · fetched 2026-11-19 -->

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/broadcast-audience-key-per-connection.txt](config/test-lines-allocations/broadcast-audience-key-per-connection.txt)
- [config/test-lines-allocations/guest-tool-preview-access.txt](config/test-lines-allocations/guest-tool-preview-access.txt)
- [docs/gateway/operator-scopes.md](docs/gateway/operator-scopes.md)
- [packages/gateway-protocol/src/compiled/protocol.generated/predicates.d.ts](packages/gateway-protocol/src/compiled/protocol.generated/predicates.d.ts)
- [packages/gateway-protocol/src/compiled/protocol.generated/validators-conversations.d.ts](packages/gateway-protocol/src/compiled/protocol.generated/validators-conversations.d.ts)
- [packages/gateway-protocol/src/compiled/protocol.generated/validators-conversations.js](packages/gateway-protocol/src/compiled/protocol.generated/validators-conversations.js)
- [packages/gateway-protocol/src/public-schema.ts](packages/gateway-protocol/src/public-schema.ts)
- [packages/gateway-protocol/src/schema/human-mentions.ts](packages/gateway-protocol/src/schema/human-mentions.ts)
- [packages/gateway-protocol/src/schema/worktrees.test.ts](packages/gateway-protocol/src/schema/worktrees.test.ts)
- [packages/gateway-protocol/src/schema/worktrees.ts](packages/gateway-protocol/src/schema/worktrees.ts)
- [packages/gateway-protocol/src/validator-registry.ts](packages/gateway-protocol/src/validator-registry.ts)
- [packages/gateway-protocol/src/validators/conversations.ts](packages/gateway-protocol/src/validators/conversations.ts)
- [scripts/perf/presence-projection-measure.ts](scripts/perf/presence-projection-measure.ts)
- [scripts/perf/session-sharing-key-measure.ts](scripts/perf/session-sharing-key-measure.ts)
- [scripts/protocol-event-coverage.allowlist.json](scripts/protocol-event-coverage.allowlist.json)
- [src/cli/sandbox-cli.test.ts](src/cli/sandbox-cli.test.ts)
- [src/commands/sandbox-recover.ts](src/commands/sandbox-recover.ts)
- [src/gateway/events.ts](src/gateway/events.ts)
- [src/gateway/methods/core-descriptors.ts](src/gateway/methods/core-descriptors.ts)
- [src/gateway/presence-projection.ts](src/gateway/presence-projection.ts)
- [src/gateway/server-broadcast-scopes.ts](src/gateway/server-broadcast-scopes.ts)
- [src/gateway/server-broadcast.serialization.test.ts](src/gateway/server-broadcast.serialization.test.ts)
- [src/gateway/server-broadcast.transport.test.ts](src/gateway/server-broadcast.transport.test.ts)
- [src/gateway/server-broadcast.ts](src/gateway/server-broadcast.ts)
- [src/gateway/server-methods.session-scoped-reads.test.ts](src/gateway/server-methods.session-scoped-reads.test.ts)
- [src/gateway/server-methods/worktrees-recovery.test-support.ts](src/gateway/server-methods/worktrees-recovery.test-support.ts)
- [src/gateway/server-methods/worktrees.test.ts](src/gateway/server-methods/worktrees.test.ts)
- [src/gateway/server-methods/worktrees.ts](src/gateway/server-methods/worktrees.ts)
- [src/gateway/server.tools-effective.session-access.test.ts](src/gateway/server.tools-effective.session-access.test.ts)
- [src/gateway/session-memory-gateway-adapters.test.ts](src/gateway/session-memory-gateway-adapters.test.ts)
- [src/gateway/session-method-policy.ts](src/gateway/session-method-policy.ts)
- [src/gateway/session-sharing-read.ts](src/gateway/session-sharing-read.ts)
- [src/gateway/session-sharing.prepared.test.ts](src/gateway/session-sharing.prepared.test.ts)
- [src/gateway/session-viewer-presence.test.ts](src/gateway/session-viewer-presence.test.ts)
- [src/shared/session-method-scopes-base.ts](src/shared/session-method-scopes-base.ts)
- [ui/src/e2e/profile-page.real-gateway.e2e.test.ts](ui/src/e2e/profile-page.real-gateway.e2e.test.ts)
- [ui/src/pages/chat/chat-session-action-access.test.ts](ui/src/pages/chat/chat-session-action-access.test.ts)
- [ui/src/pages/chat/chat-session-action-access.ts](ui/src/pages/chat/chat-session-action-access.ts)

</details>



This page provides a high-level overview of OpenClaw's security model, trust boundary, and defense-in-depth approach. As a parent overview, it introduces core trust assumptions, audit systems, sandboxing mechanisms, and secret management architecture, pointing to detailed child pages for complete technical specifications.

---

## Security Model & Trust Boundaries

OpenClaw operates under a **single trusted operator model** [test/scripts/security-review-workflow.test.ts:121-122](). A single trusted operator (or a trusted team) controls the Gateway instance, its configuration, and its underlying host environment. OpenClaw is not designed as a hostile multi-tenant security boundary for mutually adversarial users sharing a single gateway.

Policy is enforced directly in code via deterministic execution gates rather than relying solely on model prompt compliance. Static analysis is reinforced through the OpenGrep rulepack located in `security/opengrep/precise.yml` and CodeQL boundary queries executed during CI pipelines. The workflow [.github/workflows/security-review.yml:1-256]() defines how security reviews are triggered and executed, including the checkout of trusted workflow scripts [.github/workflows/security-review.yml:46-59]() and staging [.github/workflows/security-review.yml:81-84]().

For details on the single trusted operator model, threat model, OpenGrep rulepack, CodeQL queries, and quality gates, see [Security Model & Trust Boundaries](#7.1).

### Natural Language Space to Code Entity Space: Trust Boundaries

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    TrustModel["Single-Trusted-Operator-Model"]
    ThreatModel["Threat-Model-And-Adversarial-Senders"]
    PolicyEnforcement["Policy-Enforcement-In-Code"]
    StaticAnalysis["Static-Analysis-And-CodeQL"]
  end

  subgraph "CodeEntitySpace"
    SecurityReviewWorkflow[".github/workflows/security-review.yml"]
    SecurityReviewEventScript["scripts/github/security-review-event.mjs"]
    SecurityReviewPolicyScript["scripts/github/security-review-policy.mjs"]
    GuardSharedScript["scripts/github/guard-shared.mjs"]
  end

  TrustModel -->|Governs| SecurityReviewWorkflow
  ThreatModel -->|Informs| SecurityReviewPolicyScript
  PolicyEnforcement -->|Implemented-by| GuardSharedScript
  StaticAnalysis -->|Executed-in| SecurityReviewWorkflow
  SecurityReviewWorkflow -- "Resolves-PRs" --> SecurityReviewEventScript
  SecurityReviewWorkflow -- "Applies-Policy" --> SecurityReviewPolicyScript
```

Sources: [test/scripts/security-review-workflow.test.ts:121-122](), [.github/workflows/security-review.yml:1-256](), [.github/workflows/security-review.yml:46-59](), [.github/workflows/security-review.yml:81-84](), [scripts/github/security-review-event.mjs](), [scripts/github/security-review-policy.mjs](), [scripts/github/guard-shared.mjs]()

---

## Security Audit System

OpenClaw includes an automated audit runtime that inspects local configuration, file permissions, inbound channel bindings, and tool blast radii via `openclaw security audit`. The audit engine records findings through `createAuditEventWriter` and `recordAuditEvent`, capturing bounded execution-identity facts at authoritative run admission. The workflow [.github/workflows/security-review.yml:1-256]() also audits pull requests for security-sensitive and dependency changes.

The system categorizes security findings by severity and supports automated remediation flags to safely tighten permissions and enforce allowlists.

For details on the security audit command, audit event writer, execution identity admission, finding categories, and auto-fix capabilities, see [Security Audit System](#7.2).

Sources: [.github/workflows/security-review.yml:1-256]()

---

## Sandboxing & Isolation

To mitigate risks associated with tool execution, OpenClaw supports layered isolation options. Tools can execute within isolated container backends or restricted process boundaries. Bind mounts are strictly validated against trusted workspace roots, and network requests are bounded by Server-Side Request Forgery (SSRF) protections. Checkout ownership policies govern isolated Python environments and standard library usage for trusted actions [docs/ci/checkout.md:1-28]().

For untrusted execution or remote workflows, OpenClaw integrates with containerized environments and cloud sandbox backends such as Crabbox and OpenShell, separating agent execution from core Gateway authority.

For details on Docker sandbox configuration, seccomp/AppArmor profiles, bind mount validation, network isolation, dangerous flags, and cloud sandbox backends, see [Sandboxing & Isolation](#7.3).

### Natural Language Space to Code Entity Space: Sandboxing & Isolation

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    DockerSandbox["Docker-Sandbox-Configuration"]
    CloudWorkers["Cloud-Sandbox-Backends"]
    NetworkIsolation["SSRF-Protection-And-Egress-Filtering"]
    TrustedActionIsolation["Trusted-Action-Isolation"]
  end

  subgraph "CodeEntitySpace"
    CrabboxSkill[".agents/skills/crabbox/SKILL.md"]
    ProxyServer["src/secrets/egress-proxy/proxy-server.ts"]
    RuntimeState["src/secrets/runtime-state.ts"]
    CiCheckoutOwnershipDoc["docs/ci/checkout.md"]
    GitOwnerAction[".github/actions/git-owner/owner.py"]
  end

  DockerSandbox -->|Runtime-State| RuntimeState
  CloudWorkers -->|Lease-Bootstrap| CrabboxSkill
  NetworkIsolation -->|Egress-Proxy| ProxyServer
  TrustedActionIsolation -->|Documented-in| CiCheckoutOwnershipDoc
  TrustedActionIsolation -->|Implemented-by| GitOwnerAction
```

Sources: [docs/ci/checkout.md:1-28](), [.github/actions/git-owner/owner.py]()

---

## Secret Management

OpenClaw manages sensitive credentials through the `SecretRef` abstraction, allowing provider keys and tokens to be resolved dynamically from secure environment variables, files, or encrypted auth profiles rather than residing as plaintext inside configuration files.

The secrets subsystem includes egress proxy request filtering, strict log redaction rules to prevent credential leakage in transcripts, and credential broker storage. The `redactSensitiveLines` function [src/logging/redact.ts:100-103]() and related utilities [src/logging/redact.ts:1-147]() apply patterns defined in `src/logging/redact-patterns.ts` [src/logging/redact-patterns.ts:1-57]() to scrub sensitive information from logs. This redaction is also applied to structured JSON logs via `redactJsonRecord` [src/logging/redact-json.ts:20-26]() and log tails via `readConfiguredLogTail` [src/logging/log-tail.ts:67-84](), and tested in `logger-plugin-jsonl.test.ts` [src/logging/logger-plugin-jsonl.test.ts:91-99]().

For details on `SecretRef`, environment variable resolution, auth profile encryption, egress proxy traffic allowlists, log redaction, and credential broker storage, see [Secret Management](#7.4).

### Natural Language Space to Code Entity Space: Log Redaction

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    LogRedaction["Log-Redaction"]
    CredentialLeakagePrevention["Credential-Leakage-Prevention"]
  end

  subgraph "CodeEntitySpace"
    RedactSensitiveLines["src/logging/redact.ts::redactSensitiveLines"]
    RedactPatterns["src/logging/redact-patterns.ts"]
    RedactJsonRecord["src/logging/redact-json.ts::redactJsonRecord"]
    ReadConfiguredLogTail["src/logging/log-tail.ts::readConfiguredLogTail"]
    LoggerPluginJsonlTest["src/logging/logger-plugin-jsonl.test.ts"]
  end

  LogRedaction -->|Applies| RedactSensitiveLines
  CredentialLeakagePrevention -->|Uses| RedactSensitiveLines
  RedactSensitiveLines -->|Configured-by| RedactPatterns
  RedactSensitiveLines -->|For-structured-data| RedactJsonRecord
  RedactSensitiveLines -->|For-log-tails| ReadConfiguredLogTail
  RedactSensitiveLines -- "Tested-by" --> LoggerPluginJsonlTest
```

Sources: [src/logging/redact.ts:1-147](), [src/logging/redact.ts:100-103](), [src/logging/redact-patterns.ts:1-57](), [src/logging/redact-json.ts:20-26](), [src/logging/log-tail.ts:67-84](), [src/logging/logger-plugin-jsonl.test.ts:91-99]()

---

## Summary and Next Steps

OpenClaw implements a defense-in-depth security architecture centered around explicit operator trust boundaries, automated security auditing, flexible tool sandboxing, and secure credential handling. Continue your exploration by reviewing the detailed child pages:

- [Security Model & Trust Boundaries](#7.1) — Threat models, OpenGrep rulepacks, CodeQL gates, and the single operator trust model.
- [Security Audit System](#7.2) — Audit command mechanics, event writers, execution identity admission, and auto-fix execution.
- [Sandboxing & Isolation](#7.3) — Docker configuration, seccomp/AppArmor profiles, bind mounts, and cloud sandboxes (Crabbox, OpenShell).
- [Secret Management](#7.4) — `SecretRef` abstraction, environment resolution, auth profile encryption, and log redaction.

---

