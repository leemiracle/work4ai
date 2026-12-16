<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 8 Security Systems · fetched 2026-11-16 -->

# Security Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/architecture.md](.claude/rules/architecture.md)
- [.claude/rules/database.md](.claude/rules/database.md)
- [.claude/rules/error-handling.md](.claude/rules/error-handling.md)
- [.claude/rules/lifecycle.md](.claude/rules/lifecycle.md)
- [.claude/rules/review-discipline.md](.claude/rules/review-discipline.md)
- [.claude/rules/safety-and-sandbox.md](.claude/rules/safety-and-sandbox.md)
- [.claude/rules/skills.md](.claude/rules/skills.md)
- [.claude/rules/testing.md](.claude/rules/testing.md)
- [.claude/rules/tool-evidence.md](.claude/rules/tool-evidence.md)
- [.claude/rules/type-placement.md](.claude/rules/type-placement.md)
- [.claude/rules/types.md](.claude/rules/types.md)
- [scripts/pre-commit-safety.sh](scripts/pre-commit-safety.sh)
- [scripts/test-pre-commit-safety.sh](scripts/test-pre-commit-safety.sh)

</details>



This page documents IronClaw's defense-in-depth security architecture, which protects against prompt injection, secret leakage, code execution exploits, and unauthorized access [.claude/rules/safety-and-sandbox.md:14-20](). The system combines input sanitization, sandbox isolation, network controls, output scanning, approval workflows, and encrypted storage into coordinated layers. 

The Reborn architecture enforces these rules through a mechanically checked layer matrix, ensuring that authority decisions are isolated in the kernel family and never bypassed by product or loop logic [scripts/pre-commit-safety.sh:11-18]().

---

## Defense-in-Depth Architecture

IronClaw's security model implements multiple layers of protection, each addressing different attack vectors. This architecture bridges the gap between high-level security requirements and the specific code entities that enforce them.

**Security System Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["User Input"]
        Isolation["Execution Isolation"]
        Net["Network Controls"]
        Data["Data Protection"]
        Authority["Authority & Approval"]
    end

    subgraph "Code Entity Space"
        SafetyLayer["SafetyLayer Struct<br/>(crates/substrates/ironclaw_safety)"]
        Lanes["Runtime Lanes<br/>(crates/lanes/*)"]
        Secrets["SecretsStore Trait<br/>(crates/substrates/ironclaw_secrets)"]
        Approvals["RuntimeApprovalGate<br/>(crates/kernel/ironclaw_approvals)"]
    end

    Input -.-> SafetyLayer
    Isolation -.-> Lanes
    Data -.-> Secrets
    Authority -.-> Approvals
```
**Sources:** [.claude/rules/safety-and-sandbox.md:1-20](), [scripts/pre-commit-safety.sh:11-18]()

---

## 8.1. Safety Layer and Input Sanitization

The safety layer validates and sanitizes all user input before it reaches the LLM or tool execution engine [.claude/rules/safety-and-sandbox.md:37-43](). Implemented primarily in `ironclaw_safety`, it provides validators, injection scanners, leak detectors, and strict policy rules.

Untrusted text and files are normalized and wrapped in prompt envelopes to isolate instructions from external data [crates/contracts/ironclaw_prompt_envelope/src/lib.rs:1-10](). 

For details, see [Safety Layer and Input Sanitization](#8.1).

**Sources:** [.claude/rules/safety-and-sandbox.md:37-43](), [crates/contracts/ironclaw_prompt_envelope/src/lib.rs:1-10]()

---

## 8.2. WASM Sandbox Security

WASM tools run within an isolated Wasmtime component runtime [.claude/rules/safety-and-sandbox.md:82-94](). The system enforces memory isolation, capability-based security grants, HTTP allowlists, credential scrubbing, and fuel/resource limits. 

Guest code cannot access ambient host resources or leak raw credentials back to the LLM context [.claude/rules/safety-and-sandbox.md:22-35]().

For details, see [WASM Sandbox Security](#8.2).

**Sources:** [.claude/rules/safety-and-sandbox.md:22-35](), [.claude/rules/safety-and-sandbox.md:82-94]()

---

## 8.3. Shell Command Security

Subprocesses and shell tools operate inside isolated process sandboxes (`ironclaw_sandbox`) [.claude/rules/safety-and-sandbox.md:102-120](). Outbound requests are filtered via managed egress proxy allowlists, credential injection occurs only at the final transit boundary, and SSRF protections prevent unauthorized internal network access. Multi-tenant deployments enforce real OS container resource limits [.claude/rules/safety-and-sandbox.md:102-130]().

For details, see [Shell Command Security](#8.3).

**Sources:** [.claude/rules/safety-and-sandbox.md:102-130]()

---

## 8.4. Approval Workflows

High-impact tool executions and sensitive operations require explicit user confirmation through the approval subsystem [.claude/rules/safety-and-sandbox.md:16-25](). When a capability invocation requires consent, turns transition into a `PendingApproval` state via `RuntimeApprovalGate` [crates/kernel/ironclaw_approvals:1-10](). Execution is deferred until user approval surfaces return a cryptographic or cryptographically-backed grant.

For details, see [Approval Workflows](#8.4).

**Sources:** [.claude/rules/safety-and-sandbox.md:16-25]()

---

## 8.5. DM Pairing and Sender Allowlists

Messaging channels enforce strict sender authorization using a persistent pairing store, direct message (DM) policies, group mention requirements, and linked device login flows. This prevents uninvited users from issuing agent commands across external transport layers [.claude/rules/safety-and-sandbox.md:60-68]().

For details, see [DM Pairing and Sender Allowlists](#8.5).

**Sources:** [.claude/rules/safety-and-sandbox.md:60-68]()

---

## Data Protection and Static Analysis

### Secrets Management
IronClaw manages credentials via `ironclaw_secrets`, providing AES-GCM encryption with HKDF key derivation [.claude/rules/safety-and-sandbox.md:22-32](). Secrets are bound to tenant scopes and distributed through one-shot runtime leases, ensuring raw keys never persist in conversation logs or long-term thread transcripts.

### Static Analysis and Pre-commit Controls
To prevent regressions during development, the codebase uses `scripts/pre-commit-safety.sh` to statically check for vulnerabilities such as unredacted tool parameter logging, unsafe UTF-8 slice panics, and unauthorized composition growth [scripts/pre-commit-safety.sh:7-18]().

**Sources:** [.claude/rules/safety-and-sandbox.md:22-32](), [scripts/pre-commit-safety.sh:7-18]()

---

