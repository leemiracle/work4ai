<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 16 Security and Sandboxing · fetched 2026-11-19 -->

# Security and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/opencode/src/kilocode/permission/drain.ts](packages/opencode/src/kilocode/permission/drain.ts)
- [packages/opencode/src/kilocode/permission/external-directory.ts](packages/opencode/src/kilocode/permission/external-directory.ts)
- [packages/opencode/src/kilocode/question/index.ts](packages/opencode/src/kilocode/question/index.ts)
- [packages/opencode/src/permission/index.ts](packages/opencode/src/permission/index.ts)
- [packages/opencode/src/question/index.ts](packages/opencode/src/question/index.ts)
- [packages/opencode/src/tool/question.ts](packages/opencode/src/tool/question.ts)
- [packages/opencode/test/kilocode/permission/next.always-rules.test.ts](packages/opencode/test/kilocode/permission/next.always-rules.test.ts)
- [packages/opencode/test/kilocode/permission/next.reply-http.test.ts](packages/opencode/test/kilocode/permission/next.reply-http.test.ts)
- [packages/opencode/test/kilocode/permission/next.reply-routing.test.ts](packages/opencode/test/kilocode/permission/next.reply-routing.test.ts)
- [packages/opencode/test/kilocode/question-normalize.test.ts](packages/opencode/test/kilocode/question-normalize.test.ts)
- [packages/opencode/test/permission/next.test.ts](packages/opencode/test/permission/next.test.ts)
- [packages/opencode/test/question/question.test.ts](packages/opencode/test/question/question.test.ts)

</details>



This page provides an overview of the security model implemented in the Kilo codebase (`https://github.com/Kilo-Org/kilocode`). It outlines the architecture for process sandboxing, the permission UX governance layer, trust boundaries between subsystems, and data handling practices. As a parent page, it summarizes high-level principles and links to detailed child pages for implementation specifics.

Sources: [packages/opencode/src/permission/index.ts:75-84](), [packages/opencode/src/question/index.ts:49-63]()

---

## Security Model Overview

Kilo combines multiple protective layers to safeguard user environments during AI-assisted coding sessions:

- **Permission UX Layer**: Managed via `Permission.Service` and `Question.Service`, this layer gates tool execution and agent actions by presenting queries and recording user consent [packages/opencode/src/permission/index.ts:75-84](), [packages/opencode/src/question/index.ts:49-63]().
- **Sandboxing Layer**: OS-level isolation using `bubblewrap` on Linux and `seatbelt` on macOS restricts tool subprocesses from unauthorized filesystem and network access.
- **Trust Boundaries**: The system delineates trust between the **Local Trusted Core** (CLI backend, local storage), the **Agent Execution Environment** (sandboxed tool runner), and **External Services** (LLM APIs, MCP servers).

> **Note:** The permission system is a usability tool and does not provide robust isolation against malicious code. Users requiring strong security guarantees should execute Kilo within hardened virtual machines or containers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["\"Refactor this repository\""]
        LLMProvider["LLM Provider"]
    end

    subgraph "CodeEntitySpace"
        AgentService["Agent.Service"]
        PermissionAsk["Permission.Service.ask()"]
        QuestionAsk["Question.Service.ask()"]
        SandboxPolicy["SandboxPolicy.executeTool()"]
    end

    UserPrompt --> LLMProvider
    LLMProvider -->|"Tool Call"| AgentService
    AgentService --> PermissionAsk
    PermissionAsk -- "Manual Prompt" --> QuestionAsk
    PermissionAsk -- "Auto-Allowed" --> SandboxPolicy
    QuestionAsk -->|"User Reply"| SandboxPolicy
```

Sources: [packages/opencode/src/permission/index.ts:75-84](), [packages/opencode/src/question/index.ts:49-63]()

---

## Sandbox Architecture

The sandboxing subsystem isolates agent tool executions to prevent accidental or unauthorized system modifications. 

- **Profiles and Policies**: Filesystem write permissions, network access modes, and environment variable restrictions are computed dynamically based on session context and project configuration.
- **Platform Backends**: Linux leverages namespace isolation via `bubblewrap`, while macOS uses `sandbox-exec` (seatbelt) policies.
- **Mutation Control**: Controlled file mutations occur through a dedicated worker process inside the sandbox environment.

For detailed architecture, profiles, and bootstrap workflows, see the child page [Sandbox Architecture](#16.1).

Sources: [packages/opencode/src/tool/question.ts:16-53]()

---

## Permission System

The permission system governs agent and tool capabilities through structured rulesets and interactive prompts.

- **Rules and Evaluation**: Permissions are evaluated via `Permission.evaluate()` and `Permission.resolve()`, checking patterns against configured rules (`allow`, `deny`, `ask`) [packages/opencode/src/permission/index.ts:102-135]().
- **Question Integration**: When a request requires user intervention, `Question.Service` and `QuestionTool` prompt the user through UI docks [packages/opencode/src/question/index.ts:49-63](), [packages/opencode/src/tool/question.ts:16-53]().
- **Automatic Draining**: Approved or denied rules automatically resolve sibling pending permission requests via `drainCovered` [packages/opencode/src/kilocode/permission/drain.ts:24-63]().

For detailed documentation on permission types, always-rules, and UI docks, see the child page [Permission System](#16.2).

Sources: [packages/opencode/src/permission/index.ts:102-155](), [packages/opencode/src/question/index.ts:49-63](), [packages/opencode/src/tool/question.ts:16-53](), [packages/opencode/src/kilocode/permission/drain.ts:24-63]()

---

## Data Handling and Privacy

- **Authentication**: When operating as an HTTP server, Kilo relies on `KILO_SERVER_PASSWORD` for HTTP Basic Authentication to protect backend endpoints.
- **Environment Isolation**: Sandbox environments strip sensitive environment variables from agent tool subprocesses.
- **External Flows**: Transmissions to third-party LLM providers and MCP servers adhere to external privacy policies and are outside local control boundaries.

Sources: [packages/opencode/src/permission/index.ts:75-84]()

---

## Security Reporting Process

Kilo maintains a responsible disclosure channel:
1. **Reporting**: Send vulnerability disclosures to `security@kilo.ai`. Public issue creation for security bugs is discouraged.
2. **AI Reports**: Automatically reject and ban submissions generated by AI tools without manual verification.
3. **Remediation**: The security team triages reports and provides timely fixes.

Sources: [packages/opencode/src/permission/index.ts:75-84]()

---

## Child Pages

- [Sandbox Architecture](#16.1) — Detailed description of the `kilo-sandbox` package, sandbox profiles, Linux bubblewrap and macOS seatbelt backends, mutation protocols, and session context policies.
- [Permission System](#16.2) — Documentation of permission types, ask/respond flows, persistent rules (`once`, `always`, `reject`), always-rules, config path protections, external-directory approval, and the Question system.

---

# Diagrams Connecting Natural Language Space to Code Entities

### Diagram 1: From User Prompt Through Agent to Permission Resolution

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        UserPrompt["UserPrompt"]
        LLMProvider["LLMProvider"]
    end

    subgraph "CodeEntitySpace"
        AgentService["Agent.Service"]
        PermissionService["Permission.Service"]
        QuestionService["Question.Service"]
        AskOutcome["AskOutcome"]
    end

    UserPrompt --> LLMProvider
    LLMProvider -->|ToolCall| AgentService
    AgentService -->|ask| PermissionService
    PermissionService -->|manual=true| QuestionService
    PermissionService -->|manual=false| AskOutcome
    QuestionService -->|reply| PermissionService
```

Sources: [packages/opencode/src/permission/index.ts:67-76](), [packages/opencode/src/question/index.ts:49-60]()

### Diagram 2: Permission State and Evaluation Logic

```mermaid
flowchart TD
    Ruleset["PermissionV1.Ruleset"]
    Evaluate["Permission.evaluate"]
    Resolve["Permission.resolve"]
    State["Permission.State"]
    PendingEntry["PendingEntry"]

    Ruleset --> Evaluate
    Evaluate --> Resolve
    Resolve --> State
    State -->|pending| PendingEntry
    PendingEntry -->|deferred| DeferredFiber["Deferred.await"]
```

Sources: [packages/opencode/src/permission/index.ts:86-112]()

---

