<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 11 Security · fetched 2026-11-19 -->

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [v3/@claude-flow/cli/.claude/helpers/statusline-hook.sh](v3/@claude-flow/cli/.claude/helpers/statusline-hook.sh)
- [v3/@claude-flow/cli/.claude/helpers/statusline.js](v3/@claude-flow/cli/.claude/helpers/statusline.js)
- [v3/@claude-flow/cli/.claude/settings.json](v3/@claude-flow/cli/.claude/settings.json)
- [v3/@claude-flow/cli/__tests__/intelligence-pattern-flush-4283.test.ts](v3/@claude-flow/cli/__tests__/intelligence-pattern-flush-4283.test.ts)
- [v3/@claude-flow/cli/__tests__/issue-2694-cve-counter.test.ts](v3/@claude-flow/cli/__tests__/issue-2694-cve-counter.test.ts)
- [v3/@claude-flow/cli/__tests__/memory-search-recall-2558.test.ts](v3/@claude-flow/cli/__tests__/memory-search-recall-2558.test.ts)
- [v3/@claude-flow/cli/__tests__/neural-status-training-backend-2549.test.ts](v3/@claude-flow/cli/__tests__/neural-status-training-backend-2549.test.ts)
- [v3/@claude-flow/cli/__tests__/security-audit-no-lockfile-4124.test.ts](v3/@claude-flow/cli/__tests__/security-audit-no-lockfile-4124.test.ts)
- [v3/@claude-flow/cli/__tests__/security-scan-persistence.test.ts](v3/@claude-flow/cli/__tests__/security-scan-persistence.test.ts)
- [v3/@claude-flow/cli/src/commands/neural.ts](v3/@claude-flow/cli/src/commands/neural.ts)
- [v3/@claude-flow/cli/src/commands/security.ts](v3/@claude-flow/cli/src/commands/security.ts)
- [v3/@claude-flow/cli/src/funnel/local-signals.ts](v3/@claude-flow/cli/src/funnel/local-signals.ts)
- [v3/@claude-flow/cli/src/memory/intelligence.ts](v3/@claude-flow/cli/src/memory/intelligence.ts)
- [v3/@claude-flow/cli/src/ruvector/lora-adapter.ts](v3/@claude-flow/cli/src/ruvector/lora-adapter.ts)
- [v3/@claude-flow/cli/src/services/native-training.ts](v3/@claude-flow/cli/src/services/native-training.ts)
- [v3/@claude-flow/hooks/src/statusline/index.ts](v3/@claude-flow/hooks/src/statusline/index.ts)
- [v3/@claude-flow/mcp/.claude/helpers/statusline.cjs](v3/@claude-flow/mcp/.claude/helpers/statusline.cjs)
- [v3/@claude-flow/mcp/.claude/helpers/statusline.js](v3/@claude-flow/mcp/.claude/helpers/statusline.js)
- [v3/package.json](v3/package.json)

</details>



This page documents Ruflo's comprehensive security architecture, covering the safety hook layer, input validation utilities, security scanning infrastructure, CVE management, policy enforcement, and threat modeling. Ruflo implements a multi-layered defense strategy designed to prevent command injection, path traversal, and sensitive credential leakage while supporting automated vulnerability management and runtime policy enforcement.

For detailed and focused documentation on specific security topics, see the corresponding child pages:

- [Security Scanning](#11.1) — Detailed guide on scan modes (code, dependencies, containers), CVE management, secret detection, AIDefence/autopilot integration, supply-chain auditing, and the `.harness/` MCP governance policy for OIA compliance.
- [Input Validation](#11.2) — Technical breakdown of ADR-016 input validation including validators, path traversal prevention (`fs-secure`), safe command execution guards, dangerous-command detection, service URL hardening, and claims-based authorization.
- [Policy Runtime and Trust](#11.3) — Documentation of the policy engine, policy-runtime and policy-ledger-anchor components, plugin trust policies with signature verification, helper signing and integrity checks, and the fail-closed registry trust gates.

---

## Architecture Overview

Ruflo’s security is an integral part of the core execution pipeline, implemented as a layered system with several interacting components:

1. **Safety Hooks & Guardrails**  
   These automated middlewares intercept and filter tool outputs and inter-agent messages to prevent indirect command or code injections. For example, every MCP tool result passes through content boundary enforcement guardrails, defending runtime tool outputs and communications against malicious payloads.  
   *Referenced:* `v3/@claude-flow/cli/src/mcp-client.ts:191-197` [v3/@claude-flow/cli/src/mcp-client.ts:191-197]()

2. **Input Validation & Authorization**  
   Centralized input validation is implemented via security modules, ensuring commands and data conform to strict schemas (ADR-016). Path traversal is blocked by secure filesystem wrappers, and service URLs are hardened against injection. Claims-based authorization propagates agent capabilities safely via authorization propagators (ADR-144).  
   *Referenced:* `v3/@claude-flow/security/src/index.ts:112-153` [v3/@claude-flow/security/src/index.ts:112-153](), `v3/@claude-flow/cli/src/commands/claims.ts:43-52` [v3/@claude-flow/cli/src/commands/claims.ts:43-52]()

3. **Security Scanning & Intelligence**  
   On-demand security scanning is available through the CLI’s `security scan` command, with phases covering dependency audits, secret pattern detection, and code pattern scanning [v3/@claude-flow/cli/src/commands/security.ts:94-114](). Self-learning AI defense via the `aidefence` subsystem updates threat models continuously, defending against prompt injections and other adversarial techniques.  
   *Referenced:* `v3/@claude-flow/cli/src/commands/security.ts:94-114` [v3/@claude-flow/cli/src/commands/security.ts:94-114](), `v3/@claude-flow/cli/src/mcp-tools/security-tools.ts:48-63` [v3/@claude-flow/cli/src/mcp-tools/security-tools.ts:48-63]()

**Security Architecture: Natural Language Components vs Code Entities**

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace:SecurityComponents"
        GATES["Guardrails\nToolOutputGuardrail"]
        CLAIMS["ClaimsManager\ncommands/claims.ts"]
        PROPAGATOR["AuthPropagator\nauthorization/propagator.ts"]
        SCANNER["SecurityScanCommand\ncommands/security.ts"]
        CHANNEL_GUARD["ChannelGuard\nsecurity/channel-guard.ts"]
        POLICY["PolicyEngine\npolicy-runtime, policy-ledger-anchor"]
    end

    subgraph "CodeEntitySpace:SecurityModules"
        MCP_CLIENT["mcp-client.ts\napplyContentBoundaryGuardrail"]
        AIDEFENCE["AIDefence\nsecurity-tools.ts"]
        INTEGRITY_VERIFIER["PluginIntegrityVerifier\nsecurity/index.ts"]
        MCP_INSPECTOR["MCPCompositionInspector\nsecurity/mcp-composition-inspector.ts"]
        CLAIMS_CMD["commands/claims.ts"]
        NEURAL_SEC["neural security training\ncommands/neural.ts"]
    end

    SCANNER --> MCP_CLIENT
    MCP_CLIENT --> GATES
    AIDEFENCE --> CHANNEL_GUARD
    MCP_INSPECTOR --> AIDEFENCE
    CLAIMS --> PROPAGATOR
    CLAIMS_CMD --> CLAIMS
    NEURAL_SEC --> AIDEFENCE
    POLICY --> INTEGRITY_VERIFIER
```

Sources:  
[v3/@claude-flow/cli/src/mcp-client.ts:191-197]()  
[v3/@claude-flow/security/src/index.ts:112-153]()  
[v3/@claude-flow/cli/src/commands/security.ts:94-114]()  
[v3/@claude-flow/cli/src/mcp-tools/security-tools.ts:48-63]()  
[v3/@claude-flow/cli/src/commands/claims.ts:43-52]()  
[v3/@claude-flow/cli/src/security/channel-guard.ts:51-143]()  
[v3/@claude-flow/cli/src/security/mcp-composition-inspector.ts:132-184]()

---

## Security Scanning & AI Defense

The CLI's `security scan` command supports multiple scan modes with strict validation and structured reporting [v3/@claude-flow/cli/src/commands/security.ts:94-114]():

- **Scan Modes:**  
  - *Code* phase analyzes source files for dangerous command patterns and secrets [v3/@claude-flow/cli/src/commands/security.ts:90-91]().  
  - *Dependency* phase runs audit wrappers (such as `npm audit`) to find vulnerable packages [v3/@claude-flow/cli/__tests__/security-audit-no-lockfile-4124.test.ts:20-41]().  
  - *All* combines code and dependency scans [v3/@claude-flow/cli/src/commands/security.ts:19]().  

- **Fail-Closed Validation:**  
  The scanner validates all enum flags (`--depth`, `--type`, etc.) rigorously [v3/@claude-flow/cli/src/commands/security.ts:35-37](). Deprecated values are normalized with warnings instead of breaking [v3/@claude-flow/cli/src/commands/security.ts:77-128](). Unrecognized values cause the scan to abort to avoid silent passing, ensuring no scan silently produces false clean reports. Scan depth controls recursive directory traversal limits (quick=3, standard=5, deep=10 levels) [v3/@claude-flow/cli/src/commands/security.ts:90-91]().  

- **Output Formats:**  
  Supports `text`, `json`, and `sarif` output formats to allow integration with external tooling or CI dashboards [v3/@claude-flow/cli/src/commands/security.ts:20]().  

- **Self-Learning AI Defense (AIDefence):**  
  The `aidefence` subsystem picks up suspicious runtime patterns for prompt injection or jailbreak attacks, utilizing channel guards, MCP composition inspectors, and memory poison guards at plan-memory boundaries [v3/@claude-flow/cli/src/mcp-tools/security-tools.ts:134-177]().

**Security Scan Process and AI Defense Call Flow**

```mermaid
flowchart LR
    SCAN["security scan CLI\ncommands/security.ts"]
    NPM_AUDIT["npm audit dependency phase"]
    SECRET_SCAN["Secret Regex Scan"]
    CODE_PATTERN_SCAN["Code Pattern Scan"]
    AIDEFENCE["AIDefence Engine\nsecurity-tools.ts"]
    CHANNEL_GUARD["ChannelGuard\nchannel-guard.ts"]
    MCP_INSPECTOR["MCP Composition Inspector\nmcp-composition-inspector.ts"]
    MEM_POISON["MemPoison Guard"]

    SCAN --> NPM_AUDIT
    SCAN --> SECRET_SCAN
    SCAN --> CODE_PATTERN_SCAN
    CODE_PATTERN_SCAN --> AIDEFENCE
    AIDEFENCE <--> CHANNEL_GUARD
    AIDEFENCE <--> MCP_INSPECTOR
    MEM_POISON --> AIDEFENCE
```

Sources:  
[v3/@claude-flow/cli/src/commands/security.ts:17-130]()  
[v3/@claude-flow/cli/src/mcp-tools/security-tools.ts:134-177]()  
[v3/@claude-flow/aidefence/src/index.ts:1-29]()  
[v3/@claude-flow/cli/src/security/channel-guard.ts:1-27]()  
[v3/@claude-flow/cli/src/security/mcp-composition-inspector.ts:1-31]()

For full details, see [Security Scanning](#11.1).

---

## Input Validation & Claims-Based Authorization

Ruflo implements rigorous input validation aligned with ADR-016 standards:

- **Validation & Path Traversal:**  
  Validators enforce input conformity for all commands and API interactions. Path traversal prevention wrappers ensure filesystem access remains within allowed roots, preventing escape via `../` sequences.  

- **Safe Command Execution & Service Hardening:**  
  Execution of shell commands is controlled, blocking or gating commands with potential security impact. Service endpoint URLs are validated and sanitized to prevent SSRF and injection attacks.  

- **Claims & Authorization:**  
  Ruflo uses a claims system to assign scoped permissions to users, agents, and plugins. The `claims check` command evaluates user permissions for requested actions, and authorization propagators ensure claims propagate safely through multi-agent workflows (ADR-144).  

**Input Validation and Claims Authorization Flow**

```mermaid
flowchart TD
    INPUT_VAL["Input Validators\nvalidation.ts, ADR-016"]
    FS_SECURE["fs-secure\npath traversal guard"]
    CMD_GUARD["Command Guards\nsafe-command-exec.ts"]
    URL_HARDEN["Service URL Hardening"]
    CLAIMS_MGR["Claims Manager\ncommands/claims.ts"]
    AUTH_PROP["AgentAuthorizationPropagator\nauthorization/propagator.ts"]
    CLAIMS_CHECK["claims check CLI command\ncommands/claims.ts"]

    INPUT_VAL --> FS_SECURE
    INPUT_VAL --> CMD_GUARD
    INPUT_VAL --> URL_HARDEN
    CLAIMS_CHECK --> CLAIMS_MGR
    CLAIMS_MGR --> AUTH_PROP
```

For complete descriptions, examples, and details, see [Input Validation](#11.2).

Sources:  
[v3/@claude-flow/security/src/index.ts:112-153]()  
[v3/@claude-flow/cli/src/commands/claims.ts:13-53]()  
[v3/@claude-flow/cli/src/commands/claims.ts:151-162]()

---

## Policy Runtime, Plugin Trust, and Fail-Closed Enforcement

Ruflo enforces runtime security policies via a dedicated policy engine:

- **Policy Engine and Ledger Anchor:**  
  The policy runtime engine evaluates policy rules dynamically during execution, anchoring decisions on an append-only policy ledger for audit and traceability.  

- **Plugin Trust Policy and Signature Verification:**  
  Ruflo requires plugin packages to be signed. Integrity verifiers validate these signatures against trust policies to prevent unapproved or malicious plugins from loading.  

- **Helper Signing and Registry Gates:**  
  Critical CLI scripts and helpers are signed and verified at runtime. Fail-closed registry trust gates ensure that only trusted sources and signatures are accepted during installation or updates.  

**Policy Enforcement and Trust Flow**

```mermaid
flowchart LR
    POLICY_ENGINE["Policy Runtime Engine\npolicy-runtime"]
    POLICY_LEDGER["Policy Ledger Anchor\npolicy-ledger-anchor"]
    PLUGIN_VERIFIER["PluginIntegrityVerifier\nsecurity/index.ts"]
    HELPER_SIGNER["Helper Signing & Verification"]
    REGISTRY_GATE["Registry Trust Gates\nfail-closed enforcement"]

    POLICY_ENGINE --> POLICY_LEDGER
    PLUGIN_VERIFIER --> POLICY_ENGINE
    HELPER_SIGNER --> POLICY_ENGINE
    REGISTRY_GATE --> PLUGIN_VERIFIER
```

For extensive coverage and configuration details, see [Policy Runtime and Trust](#11.3).

Sources:  
[v3/@claude-flow/security/src/index.ts:137-153]()  
[v3/@claude-flow/security/src/index.ts:112-123]()

---

## Security Status Integration and CVE Management

Ruflo integrates security scan results into its statusline and monitoring systems:

- **Persistent Scan Results:**  
  Security scans persist their JSON output files in `.claude/security-scans/` so that statusline dashboards and CLI commands can inspect real scan states [v3/@claude-flow/cli/__tests__/security-scan-persistence.test.ts:51-71](). The `getSecurityStatus` function reads the newest scan result by file modification time and derives the current security state (`CLEAN`, `ISSUES`, `PENDING`) [v3/@claude-flow/cli/src/funnel/local-signals.ts:25-55]().  

- **CVE Data Handling:**  
  Dependency audit failures (e.g., missing lockfiles) are handled gracefully, marking results as incomplete rather than falsely returning a clean bill of health [v3/@claude-flow/cli/src/funnel/local-signals.ts:45-47]().  

- **Statusline Integration:**  
  Ruflo’s statusline component shows real-time security health by reflecting the derived scan status, aiding continuous monitoring [v3/@claude-flow/cli/.claude/helpers/statusline.js:168-187]().  

**Security Status Pipeline**

```mermaid
flowchart TD
    SECURITY_SCAN["Security Scan Command\ncommands/security.ts"]
    SCAN_RESULTS[".claude/security-scans/*.json"]
    GET_STATUS["getSecurityStatus()\nfunnel/local-signals.ts"]
    STATUSLINE["Statusline Display\nhelpers/statusline.*"]

    SECURITY_SCAN --> SCAN_RESULTS
    GET_STATUS --> SCAN_RESULTS
    STATUSLINE --> GET_STATUS
```

Sources:  
[v3/@claude-flow/cli/src/commands/security.ts:51-131]()  
[v3/@claude-flow/cli/src/funnel/local-signals.ts:15-55]()  
[v3/@claude-flow/cli/.claude/helpers/statusline.js:168-187]()

---

## Summary

Ruflo’s security subsystem combines automated vulnerability scanning, runtime interception guards, strict input validation, and claims-based authorization with auditable policy enforcement. Together, these components establish an enterprise-ready posture without sacrificing operational flexibility.

---

**For details, see these child pages:**  
- [Security Scanning](#11.1)  
- [Input Validation](#11.2)  
- [Policy Runtime and Trust](#11.3)

---

