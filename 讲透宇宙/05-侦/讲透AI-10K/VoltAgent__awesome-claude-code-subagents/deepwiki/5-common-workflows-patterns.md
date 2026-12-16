<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · page 5 Common Workflows & Patterns · fetched 2026-11-19 -->

# Common Workflows & Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [categories/01-core-development/.claude-plugin/plugin.json](categories/01-core-development/.claude-plugin/plugin.json)
- [categories/01-core-development/README.md](categories/01-core-development/README.md)
- [categories/01-core-development/design-bridge.md](categories/01-core-development/design-bridge.md)
- [categories/01-core-development/ui-designer.md](categories/01-core-development/ui-designer.md)
- [categories/06-developer-experience/.claude-plugin/plugin.json](categories/06-developer-experience/.claude-plugin/plugin.json)
- [categories/06-developer-experience/README.md](categories/06-developer-experience/README.md)
- [categories/06-developer-experience/readme-generator.md](categories/06-developer-experience/readme-generator.md)
- [categories/06-developer-experience/slack-expert.md](categories/06-developer-experience/slack-expert.md)

</details>



This document provides a high-level overview of practical multi-agent workflow patterns for typical development scenarios and enterprise use cases. These patterns demonstrate how specialized agents from the [Awesome Claude Code Subagents](https://github.com/VoltAgent/awesome-claude-code-subagents) repository collaborate to solve complex technical challenges.

## Pattern Overview

The repository organizes agents into specialized categories that naturally form functional pipelines. By combining agents like `api-designer`, `backend-developer`, and `frontend-developer`, users can move from conceptual design to production-ready code with consistent context.

| Pattern | Primary Goal | Key Agents |
| :--- | :--- | :--- |
| **Full-Stack Web** | End-to-end feature delivery | `api-designer`, `backend-developer`, `frontend-developer` |
| **Enterprise Infra** | Cloud & On-prem automation | `azure-infra-engineer`, `windows-infra-admin`, `powershell-7-expert` |
| **Developer Tooling** | Reusable module creation | `powershell-module-architect`, `mcp-developer`, `cli-developer` |

**Sources:** [README.md:105-123](), [categories/01-core-development/README.md:78-94]()

## Core Workflow Patterns

### 5.1 Full-Stack Web Application
This pattern follows a sequential execution flow where architectural contracts are established before implementation begins. It often starts with the `api-designer` creating a schema, followed by the `backend-developer` building the logic, and finally the `frontend-developer` creating the UI.

For details, see [Full-Stack Web Application](#5.1).

**Sources:** [categories/01-core-development/README.md:95-104](), [categories/01-core-development/frontend-developer.md:112-143]()

### 5.2 Enterprise Infrastructure Automation
This pattern bridges "Natural Language Space" (administrative requirements) to "Code Entity Space" (PowerShell scripts and Bicep templates). It coordinates domain-specific experts like `azure-infra-engineer` and `m365-admin` with implementation specialists like `powershell-7-expert`.

#### Infrastructure Entity Mapping
The following diagram illustrates how high-level administrative tasks map to specific code-level tools and agents.

```mermaid
graph TD
    subgraph "Natural Language Space (Requirements)"
        Req["'Automate User Onboarding'"]
    end

    subgraph "Agent Orchestration"
        M365["m365-admin"]
        Azure["azure-infra-engineer"]
        Win["windows-infra-admin"]
    end

    subgraph "Code Entity Space (Implementation)"
        PS7["powershell-7-expert"]
        Graph["Microsoft.Graph Module"]
        AzMod["Az.Resources / Bicep"]
        AD["ActiveDirectory Module"]
    end

    Req --> M365
    Req --> Azure
    Req --> Win

    M365 --> PS7
    Azure --> PS7
    Win --> PS7

    PS7 -->|"Invokes"| Graph
    PS7 -->|"Deploys"| AzMod
    PS7 -->|"Configures"| AD
```

For details, see [Enterprise Infrastructure Automation](#5.2).

**Sources:** [README.md:60-62](), [categories/06-developer-experience/README.md:64-68]()

### 5.3 Developer Tooling & Module Development
This pattern focuses on creating reusable assets. The `powershell-module-architect` defines the structure (public/private boundaries), while the `mcp-developer` builds Model Context Protocol servers to expose that functionality to AI tools.

#### Tooling Development Flow
This diagram shows the transition from architectural design to protocol-compliant code entities.

```mermaid
sequenceDiagram
    participant Arch as "powershell-module-architect"
    participant MCP as "mcp-developer"
    participant Code as "Codebase Entities"

    Note over Arch, Code: Transitioning from Design to Protocol
    Arch->>Code: Define ".psd1" Manifest & "Public/" folder
    Arch->>Code: Establish "Private/" helper logic
    MCP->>Code: Implement "server.ts" (JSON-RPC 2.0)
    MCP->>Code: Map PS Functions to "tools" array
    Code-->>MCP: Export "StdioServerTransport"
```

For details, see [Developer Tooling & Module Development](#5.3).

**Sources:** [categories/06-developer-experience/README.md:53-58](), [categories/06-developer-experience/README.md:64-68]()

## Context-First Pattern
A universal pattern across all subagents is the **Mandatory Context Query**. Before any agent performs a `Write` or `Edit` operation, it must query the `context-manager` (or the project environment) to understand existing patterns.

*   **Example**: The `ui-designer` must send a `get_design_context` request before creating components [categories/01-core-development/ui-designer.md:12-25]().
*   **Example**: The `slack-expert` must query for `get_slack_context` to identify existing OAuth setups [categories/06-developer-experience/slack-expert.md:101-110]().
*   **Example**: The `readme-generator` uses `get_doc_context` to identify primary entry points before scanning [categories/06-developer-experience/readme-generator.md:104-113]().

**Sources:** [categories/01-core-development/ui-designer.md:12-25](), [categories/06-developer-experience/slack-expert.md:101-110](), [categories/06-developer-experience/readme-generator.md:104-113]()

---

