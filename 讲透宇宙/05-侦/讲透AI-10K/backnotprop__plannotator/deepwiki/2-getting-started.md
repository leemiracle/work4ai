<!-- source: DeepWiki mcp.deepwiki.com · repo backnotprop/plannotator · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/hook/README.md](apps/hook/README.md)
- [apps/marketing/src/content/docs/getting-started/configuration.md](apps/marketing/src/content/docs/getting-started/configuration.md)
- [apps/marketing/src/content/docs/getting-started/installation.md](apps/marketing/src/content/docs/getting-started/installation.md)
- [apps/marketing/src/content/docs/reference/environment-variables.md](apps/marketing/src/content/docs/reference/environment-variables.md)
- [apps/opencode-plugin/README.md](apps/opencode-plugin/README.md)
- [apps/opencode-plugin/index.ts](apps/opencode-plugin/index.ts)
- [packages/server/config.ts](packages/server/config.ts)
- [packages/shared/config.test.ts](packages/shared/config.test.ts)
- [packages/shared/config.ts](packages/shared/config.ts)
- [scripts/install.cmd](scripts/install.cmd)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)

</details>



This section serves as the landing page for getting up and running with Plannotator. Plannotator functions as a local-first review, annotation, and agent-messaging surface that plugs directly into your coding agents through hooks, plugins, and commands [README.md:38-45]. 

This page provides a high-level summary of the installation paths and agent integrations. For comprehensive step-by-step instructions, please consult the child pages linked throughout this section.

Sources: [README.md:38-45]()

---

## Installation Overview

Plannotator provides cross-platform installation scripts that handle binary downloads, checksum verification, SLSA build-provenance checks, `PATH` configuration, and sparse-checkout of skills [scripts/install.sh:1-18], [scripts/install.ps1:1-40], [scripts/install.cmd:1-15]. You can choose a full feature installation or a minimal binary-only mode [scripts/install.sh:75-78].

For complete details on installer flags, version pinning, verification, and minimal mode, see [Installation](#2.1).

Sources: [scripts/install.sh:1-78], [scripts/install.ps1:1-40], [scripts/install.cmd:1-15]

---

## Agent Integration Architecture

The following diagram maps high-level agent hosts (Natural Language Space) to the specific Plannotator entry points and code entities that handle the integration (Code Entity Space).

```mermaid
graph TB
    User["User"]
    
    subgraph "Agent Integration Space"
        CC["Claude Code Agent"]
        OC["OpenCode Agent"]
        PI["Pi Agent"]
        CX["Codex Agent"]
        KI["Kiro CLI"]
    end

    subgraph "Plannotator Entry Points (Code Entity Space)"
        CCBinary["plannotator binary<br/>(scripts/install.sh)"]
        OCPackage["@plannotator/opencode<br/>(npm package)"]
        PIExt["@plannotator/pi-extension<br/>(npm package)"]
        KiroSkills["kiro-cli skills<br/>(apps/kiro-cli/skills)"]
    end
    
    subgraph "Shared Infrastructure"
        Server["DecisionServer<br/>(packages/server)"]
        UI["React SPA<br/>(packages/editor)"]
        Browser["Local Browser"]
    end
    
    User -->|"invokes"| CC
    User -->|"invokes"| OC
    User -->|"invokes"| PI
    User -->|"invokes"| CX
    User -->|"invokes"| KI
    
    CC -->|"ExitPlanMode hook"| CCBinary
    CX -->|"Stop hook"| CCBinary
    OC -->|"submit_plan tool"| OCPackage
    PI -->|"exit_plan_mode tool"| PIExt
    KI -->|"invokes skills"| KiroSkills
    
    CCBinary -->|"spawns"| Server
    OCPackage -->|"spawns"| Server
    PIExt -->|"spawns"| Server
    KiroSkills -->|"executes"| CCBinary
    
    Server -->|"serves"| UI
    Server -->|"opens"| Browser
    Browser -->|"interacts with"| UI
    
    UI -->|"POST /api/approve"| Server
    UI -->|"POST /api/deny"| Server
    Server -->|"returns Decision"| CCBinary
```

Sources: [scripts/install.sh:156-160](), [apps/opencode-plugin/README.md:62-73](), [apps/marketing/src/content/docs/getting-started/installation.md:144-166](), [apps/hook/README.md:66-74]()

---

## Per-Agent Setup Pages

Plannotator integrates natively with a wide variety of AI coding assistants and harness environments. 

### Claude Code
Claude Code integrates via marketplace installation or manual `PermissionRequest` hooks targeting `ExitPlanMode`, featuring the non-blocking Plannotator Mod [apps/hook/README.md:32-91]. 
For details, see [Using with Claude Code](#2.2).

### OpenCode
OpenCode uses the `@plannotator/opencode` package and the `submit_plan` tool, supporting multiple workflow modes and automated agent switching upon plan approval [apps/opencode-plugin/README.md:20-50]. 
For details, see [Using with OpenCode](#2.3).

### Pi
The Pi coding agent integrates via an extension that manages planning phase states, tool gating, and `[DONE:n]` checklist progress [apps/marketing/src/content/docs/getting-started/installation.md:181-193]. 
For details, see [Using with Pi](#2.4).

### Codex, Gemini, Copilot and Other CLIs
Consolidated configuration covers hosts such as Codex (`Stop` hook), Gemini CLI (`BeforeTool` hook and policy files), Copilot CLI (`preToolUse` hook), Droid, Amp, Kiro CLI skills, Qwen Code, and DeepSeek Harness [apps/marketing/src/content/docs/getting-started/installation.md:54-175]. 
For details, see [Using with Codex, Gemini, Copilot and Other CLIs](#2.5).

### Setting Up the Inbox
The Plannotator Inbox provides a local-first, single-instance asynchronous messaging surface between multiple background agents and humans, supporting foreground/background commands and per-agent MCP registration [README.md:100-107]. 
For details, see [Setting Up the Inbox](#2.6).

Sources: [apps/hook/README.md:32-91](), [apps/opencode-plugin/README.md:20-50](), [apps/marketing/src/content/docs/getting-started/installation.md:54-193](), [README.md:100-107]()

---

## Workflow Lifecycle

The following sequence diagram illustrates how control flows from an AI agent host through the `plannotator` binary, ephemeral server, and React application.

```mermaid
sequenceDiagram
    participant Agent as AI Agent Host
    participant CLI as plannotator binary
    participant Srv as DecisionServer (Bun)
    participant UI as React App (packages/editor)
    
    Agent->>CLI: Trigger Hook (e.g. ExitPlanMode)
    CLI->>Srv: Start ephemeral server
    Srv->>Srv: Bind port (Random or PLANNOTATOR_PORT)
    CLI->>Srv: openBrowser() (packages/ui/utils/browser.ts)
    Srv-->>UI: Serve SPA & /api/plan
    UI->>User: Display Plan/Diff
    User->>UI: Approve or Request Changes
    UI->>Srv: POST /api/approve (with annotations)
    Srv->>CLI: Resolve waitForDecision
    CLI->>Agent: Return Feedback/Result
    Srv->>Srv: Shutdown
```

Sources: [scripts/install.test.ts:27-44](), [apps/hook/README.md:66-75](), [apps/opencode-plugin/README.md:133-139]()

---

