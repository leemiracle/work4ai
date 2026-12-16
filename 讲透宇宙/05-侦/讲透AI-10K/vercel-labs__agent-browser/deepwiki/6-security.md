<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-browser · page 6 Security · fetched 2026-11-19 -->

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/src/output.rs](cli/src/output.rs)
- [skill-data/core/references/trust-boundaries.md](skill-data/core/references/trust-boundaries.md)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



## Purpose and Scope

This document provides an overview of agent-browser's security architecture, designed to protect both the host system and AI agents from malicious content, indirect prompt injection, and unintended destructive actions. The security model implements a defense-in-depth approach across multiple layers.

As a parent overview page, this section introduces the core security subsystems. For comprehensive technical details, implementation specifics, and threat scenarios, refer to the child pages:
- [Security Overview (#6.1)]() — Detailed threat scenarios, overall security model, and defense-in-depth architecture.
- [Domain Allowlists (#6.2)]() — Navigation and resource filtering via `AGENT_BROWSER_ALLOWED_DOMAINS`, wildcard matching, `DomainFilter`, WebRTC teardown, and `FetchHandler`.
- [Action Policies (#6.3)]() — Action policy system (`policy.json`), `PolicyResult` (`Allow`/`Deny`/`RequiresConfirmation`), destructive action gating, and confirmation workflows.
- [Content Boundaries and Output Limits (#6.4)]() — CSPRNG nonces via `AGENT_BROWSER_CONTENT_BOUNDARIES`, output truncation (`truncate_if_needed`), and protecting LLMs from untrusted page content.

For authentication vault and credential management, see [Authentication (#5.5)]().

**Sources:** [docs/src/app/security/page.mdx:1-27](), [skill-data/core/references/trust-boundaries.md:8-27]()

---

## Security Architecture Overview

agent-browser is engineered for AI agent environments where untrusted web content can attempt indirect prompt injection, and autonomous models may invoke destructive browser interactions. By default, security mechanisms are opt-in [docs/src/app/security/page.mdx:5-5](), allowing developers to configure strict boundaries depending on their deployment trust level.

The following diagrams illustrate how commands flow through validation and output sanitization layers, connecting natural language concepts to their underlying Rust code entities.

### Command Execution Security Flow
```mermaid
graph TB
    subgraph "CLI_Entry_Point" ["CLI Entry Point (Rust)"]
        CMD_INPUT["Command Input<br/>(cli/src/main.rs)"]
        VAL_OPTS["OutputOptions::from_flags<br/>(cli/src/output.rs)"]
    end
    
    subgraph "Daemon_Validation_Layer" ["Daemon Validation Layer"]
        DOMAIN_CHECK["DomainFilter Check<br/>(docs/src/app/security/page.mdx)"]
        POLICY_CHECK["ActionPolicy::check<br/>(cli/src/native/policy.rs)"]
        CONFIRM_REQ["ConfirmActions::requires_confirmation<br/>(cli/src/native/policy.rs)"]
    end
    
    subgraph "Execution_Layer" ["Execution Layer"]
        EXECUTE["execute_command<br/>(cli/src/native/actions.rs)"]
        DISPATCH["Interaction Dispatch<br/>(interaction.rs)"]
        BROWSER_OPS["CDP / Playwright Ops"]
    end
    
    subgraph "Output_Sanitization" ["Output Sanitization"]
        BOUNDARY["format_with_boundaries<br/>(cli/src/output.rs)"]
        TRUNCATE["truncate_if_needed<br/>(cli/src/output.rs)"]
        SAFE_OUTPUT["Final Response JSON"]
    end
    
    CMD_INPUT --> VAL_OPTS
    VAL_OPTS --> DOMAIN_CHECK
    DOMAIN_CHECK --> POLICY_CHECK
    
    DOMAIN_CHECK -->|"allowed"| EXECUTE
    DOMAIN_CHECK -->|"blocked"| SAFE_OUTPUT
    
    POLICY_CHECK -->|"PolicyResult::Allow"| EXECUTE
    POLICY_CHECK -->|"PolicyResult::Deny"| SAFE_OUTPUT
    POLICY_CHECK -->|"PolicyResult::RequiresConfirmation"| CONFIRM_REQ
    
    CONFIRM_REQ -->|"Approved"| EXECUTE
    CONFIRM_REQ -->|"Denied"| SAFE_OUTPUT
    
    EXECUTE --> DISPATCH
    DISPATCH --> BROWSER_OPS
    BROWSER_OPS --> BOUNDARY
    BOUNDARY --> TRUNCATE
    TRUNCATE --> SAFE_OUTPUT
```

### Content Boundary Generation
```mermaid
graph LR
    subgraph "CSPRNG_Nonce_Generation" ["CSPRNG Nonce Generation"]
        GET_NONCE["get_boundary_nonce<br/>(cli/src/output.rs)"]
        GETRANDOM["getrandom::getrandom<br/>(cli/src/output.rs)"]
    end

    subgraph "Output_Formatting" ["Output Formatting"]
        FMT_BOUND["format_with_boundaries<br/>(cli/src/output.rs)"]
        TRUNC["truncate_if_needed<br/>(cli/src/output.rs)"]
    end

    GETRANDOM --> GET_NONCE
    GET_NONCE --> FMT_BOUND
    TRUNC --> FMT_BOUND
    FMT_BOUND -->|"Wrapped Output"| STDOUT["Agent Context"]
```

**Sources:** [cli/src/output.rs:6-17](), [cli/src/output.rs:36-76](), [cli/src/native/policy.rs:8-16](), [docs/src/app/security/page.mdx:7-17]()

---

## Security Sub-Topics

### 1. Security Overview
The overarching security model addresses threats like indirect prompt injection from untrusted websites, credential leakage, and context window flooding. For a complete summary of threat scenarios and defense-in-depth design principles, see [Security Overview (#6.1)]().

### 2. Domain Allowlists
Domain filtering restricts navigation and resource fetching (XHR, Fetch, WebSockets) to approved hostnames via `AGENT_BROWSER_ALLOWED_DOMAINS` and the `DomainFilter` struct. It also handles WebRTC teardown and malicious navigation interception via `FetchHandler`. For details, see [Domain Allowlists (#6.2)]().

### 3. Action Policies
The action policy framework uses `policy.json` configurations to evaluate commands against `PolicyResult` (`Allow`, `Deny`, or `RequiresConfirmation`). This gates destructive actions and implements confirmation workflows. For details, see [Action Policies (#6.3)]().

### 4. Content Boundaries and Output Limits
To prevent LLMs from executing instructions embedded in untrusted web pages, agent-browser utilizes CSPRNG nonces (`get_boundary_nonce`) via `AGENT_BROWSER_CONTENT_BOUNDARIES` and output truncation (`truncate_if_needed`). For details, see [Content Boundaries and Output Limits (#6.4)]().

**Sources:** [cli/src/output.rs:6-76](), [cli/src/native/policy.rs:8-79](), [docs/src/app/security/page.mdx:1-30]()

---

## Code Entity Mapping

The following table summarizes key security components and their corresponding code entities.

| Security Feature | Code Entity / Struct | File Path |
| :--- | :--- | :--- |
| **Action Policy Logic** | `ActionPolicy` | [cli/src/native/policy.rs:20-31]() |
| **Policy Check Results** | `PolicyResult` | [cli/src/native/policy.rs:8-16]() |
| **Confirmation Gating** | `ConfirmActions` | [cli/src/native/policy.rs:35-37]() |
| **Content Boundaries** | `format_with_boundaries` | [cli/src/output.rs:61-76]() |
| **Nonce Generation** | `get_boundary_nonce` | [cli/src/output.rs:11-17]() |
| **Output Truncation** | `truncate_if_needed` | [cli/src/output.rs:36-59]() |

**Sources:** [cli/src/output.rs:11-76](), [cli/src/native/policy.rs:8-37]()

---

