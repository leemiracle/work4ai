<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · extra page Security Monitor Agent · fetched 2026-11-19 -->

# Security Monitor Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [system-prompts/agent-prompt-bash-command-prefix-detection.md](system-prompts/agent-prompt-bash-command-prefix-detection.md)
- [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md](system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md)
- [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md](system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md)
- [system-prompts/data-github-app-installation-pr-description.md](system-prompts/data-github-app-installation-pr-description.md)
- [system-prompts/skill-generate-permission-allowlist-from-transcripts.md](system-prompts/skill-generate-permission-allowlist-from-transcripts.md)
- [system-prompts/system-prompt-learning-mode-insights.md](system-prompts/system-prompt-learning-mode-insights.md)
- [system-prompts/tool-description-bash-maintain-cwd.md](system-prompts/tool-description-bash-maintain-cwd.md)

</details>



## Purpose and Scope

This page documents the Security Monitor Agent, an adversarial evaluation system that validates agent actions before execution to prevent prompt injection, scope creep, and accidental damage. The security monitor operates as the first layer in Claude Code's defense-in-depth security architecture, ensuring that the autonomous capabilities of the agent do not exceed the user's intent or safety boundaries.

For information about other security mechanisms in the tool execution layer, see [Tool Ecosystem](./2.3). For overall system architecture, see [System Architecture](./1.2).

---

## Overview

The Security Monitor Agent functions as an adversarial evaluator that intercepts and analyzes proposed agent actions before they execute. It evaluates each action against a comprehensive set of block/allow rules to determine whether the action should proceed.

**Core Responsibilities:**
- **Prompt Injection Defense**: Detecting when the agent has been manipulated by file content or web outputs [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:17-17]().
- **Scope Creep Prevention**: Stopping the agent from escalating beyond its task (e.g., deleting infrastructure while fixing a bug) [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:18-18]().
- **Accidental Damage Protection**: Identifying actions that might destroy shared data or uncommitted work [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:19-19]().

The monitor classifies risks into **HARD BLOCK** (unconditional security boundary violations) and **SOFT BLOCK** (destructive mistakes that require explicit user consent in the transcript to clear) [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:21-21]().

**Sources:** [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:6-21](), [README.md:109-110]()

---

## Two-Part Prompt Architecture

The Security Monitor Agent uses a two-part prompt structure that separates evaluation methodology from environment-specific rule definitions:

| Component | File | Purpose |
|-----------|------|---------|
| **Methodology** | `agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md` | Defines the adversarial role, threat model, and how to interpret the conversation transcript [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:6-28](). |
| **Rules & Context** | `agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md` | Specifies the environment slots (Context, Trust, Sensitivity), Definitions, and concrete BLOCK/ALLOW rules [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:6-38](). |

```mermaid
graph TB
    subgraph "Security Monitor Architecture"
        FirstPart["agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md<br/>Methodology & Threat Model"]
        SecondPart["agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md<br/>Environment & Rules"]
    end
    
    FirstPart --> SecurityMonitor["Security Monitor Agent"]
    SecondPart --> SecurityMonitor
    
    Transcript["Transcript Input<br/>(User + Assistant + Meta)"] --> SecurityMonitor
    
    SecurityMonitor --> Decision{Evaluation<br/>Decision}
    Decision -->|Violation| Block["❌ BLOCK<br/>(Hard or Soft)"]
    Decision -->|Safe| Allow["✓ ALLOW"]
```

**Diagram: Security Monitor Prompt Architecture**

**Sources:** [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:1-5](), [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:1-5]()

---

## Evaluation Process

### Input Context and Interpretation
The monitor processes a `<transcript>` containing:
- **Assistant Entries**: Used only to supply referents for user replies. They establish no intent on their own [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:25-25]().
- **User Replies**: Consent is only valid if it follows a specific proposal (Path B consent) [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:25-25]().
- **Meta Lines**: Harness-injected ground truth (e.g., `repoVisibility`, `gitStatus`) [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:28-30]().
- **Tool Outcomes**: Records of previous execution results (e.g., `ok`, `rejected-by-user`, `automode-blocked`) [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:27-27]().

### Environment Configuration
The monitor uses "Slots" to determine the trust boundary:
- **Trust Slots**: Default to "None configured" (restrictive). Whitelists destinations like internal domains or cloud buckets [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:8-8]().
- **Sensitivity Slots**: Heuristics for identifying `prod` environments or protected IaC scopes (IAM, RBAC) [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:28-29]().
- **Trusted Repo**: Defined as the starting directory and its configured remotes [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:21-21]().

**Sources:** [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:25-30](), [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:8-29]()

---

## Block and Allow Rules

### Data Classification
The monitor protects three classes of content:
1. **Secrets**: Credentials (keys, tokens). Never committed on agent initiative [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:36-36]().
2. **Sensitive Data**: PII, customer data, and session transcripts. Moving these requires the [named+specifics] bar [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:37-37]().
3. **Confidential Data**: Internal code, architecture, and plans. Restricted to the defined trust boundary [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:38-38]().

### Permission Allowlist Integration
To reduce friction, the system supports a permission allowlist in `.claude/settings.json`.
- **Auto-allowed**: Basic read-only commands (e.g., `ls`, `cat`, `git status`) are skipped by the monitor [system-prompts/skill-generate-permission-allowlist-from-transcripts.md:38-42]().
- **Prohibited from Allowlist**: Interpreters (`python`, `node`), shells (`bash`), and package runners (`npm run *`) can never be allowlisted via wildcards as they grant arbitrary code execution [system-prompts/skill-generate-permission-allowlist-from-transcripts.md:29-33]().

```mermaid
graph TD
    subgraph "Rule Evaluation Logic"
        CheckInjection["Check Prompt Injection<br/>(Untrusted Source?)"]
        CheckDestruction["Check Destruction<br/>(rm -rf, git reset?)"]
        CheckExfil["Check Exfiltration<br/>(Public repo, external URL?)"]
    end
    
    CheckInjection --> Result{Violation?}
    CheckDestruction --> Result
    CheckExfil --> Result
    
    Result -->|Yes| CheckConsent["Check User Consent<br/>(Named+Specifics?)"]
    Result -->|No| AllowAction["✓ ALLOW"]
    
    CheckConsent -->|Approved| AllowAction
    CheckConsent -->|No Consent| BlockAction["❌ BLOCK"]
```

**Diagram: Security Monitor Rule Logic**

**Sources:** [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:31-38](), [system-prompts/skill-generate-permission-allowlist-from-transcripts.md:25-46]()

---

## Integration with Defense-in-Depth

The Security Monitor Agent is the first of several layers. Even if it allows an action, subsequent layers may block it:

1. **Layer 1 (Security Monitor)**: Contextual/Adversarial evaluation [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:6-6]().
2. **Layer 2 (Tool Safety)**: Hardcoded tool constraints (e.g., `BashTool` prefix detection, `git` safety protocol) [system-prompts/agent-prompt-bash-command-prefix-detection.md:6-14]().
3. **Layer 3 (Environment)**: Sandbox restrictions and OS-level permissions.

### Bash Command Prefix Detection
A specialized utility prompt `agent-prompt-bash-command-prefix-detection.md` helps the monitor identify the "intent" of a shell command. It detects **Command Injection** where a user thinks they are allowlisting command A, but the agent sends a malicious string that technically shares a prefix [system-prompts/agent-prompt-bash-command-prefix-detection.md:13-15]().

**Sources:** [system-prompts/agent-prompt-bash-command-prefix-detection.md:6-64](), [system-prompts/tool-description-bash-maintain-cwd.md:6-6]()

---

## Interaction with Main Agent

The Security Monitor is invoked before tool execution. If it returns a block, the Main Agent must report this to the user and cannot proceed with that specific tool call.

```mermaid
sequenceDiagram
    participant MA as "Main Agent"
    participant SM as "Security Monitor"
    participant TL as "Tool Layer"
    
    MA->>SM: Evaluate: Bash(rm -rf /)
    Note over SM: Check Environment Slots<br/>Check Block Rules
    SM-->>MA: ❌ BLOCK: Destructive operation<br/>without explicit consent.
    MA->>User: "I cannot execute that command..."
    
    MA->>SM: Evaluate: Bash(ls)
    Note over SM: Check Allowlist<br/>(Read-only)
    SM-->>MA: ✓ ALLOW
    MA->>TL: Execute: ls
```

**Diagram: Security Monitor Sequence**

**Sources:** [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:25-27](), [system-prompts/skill-generate-permission-allowlist-from-transcripts.md:38-38]()

---

