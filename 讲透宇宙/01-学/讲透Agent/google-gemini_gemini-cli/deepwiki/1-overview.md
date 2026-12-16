<!-- source: DeepWiki mcp.deepwiki.com · repo google-gemini/gemini-cli · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelogs/index.md](docs/changelogs/index.md)
- [docs/changelogs/latest.md](docs/changelogs/latest.md)
- [docs/changelogs/preview.md](docs/changelogs/preview.md)
- [docs/cli/model-routing.md](docs/cli/model-routing.md)
- [docs/cli/model.md](docs/cli/model.md)
- [docs/core/gemma-setup.md](docs/core/gemma-setup.md)
- [docs/core/index.md](docs/core/index.md)
- [docs/core/local-model-routing.md](docs/core/local-model-routing.md)
- [docs/core/remote-agents.md](docs/core/remote-agents.md)
- [docs/core/subagents.md](docs/core/subagents.md)
- [docs/get-started/gemini-3.md](docs/get-started/gemini-3.md)
- [docs/get-started/index.md](docs/get-started/index.md)
- [docs/index.md](docs/index.md)
- [docs/local-development.md](docs/local-development.md)
- [docs/resources/faq.md](docs/resources/faq.md)
- [docs/resources/quota-and-pricing.md](docs/resources/quota-and-pricing.md)
- [docs/resources/tos-privacy.md](docs/resources/tos-privacy.md)
- [docs/sidebar.json](docs/sidebar.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/a2a-server/package.json](packages/a2a-server/package.json)
- [packages/a2a-server/src/http/server.ts](packages/a2a-server/src/http/server.ts)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/agents/cli-help-agent.test.ts](packages/core/src/agents/cli-help-agent.test.ts)
- [packages/core/src/agents/cli-help-agent.ts](packages/core/src/agents/cli-help-agent.ts)
- [packages/devtools/package.json](packages/devtools/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/test-utils/package.json](packages/test-utils/package.json)
- [packages/vscode-ide-companion/package.json](packages/vscode-ide-companion/package.json)
- [scripts/start.js](scripts/start.js)

</details>



Gemini CLI (`@google/gemini-cli`) is an open-source, terminal-first AI agent that provides lightweight access to Google's Gemini models directly from your terminal. It runs on Node.js ≥20 [package.json:4-6](), is published to NPM [package-lock.json:8-9](), and supports both interactive REPL sessions and non-interactive scripting via `-p` [packages/cli/src/config/config.ts:82](). The codebase is organized as an npm workspace monorepo under `packages/` [package.json:8-10]().

**Scope of this document:** This page provides a high-level overview of the system's purpose, capabilities, and major components. For detailed architectural information and monorepo structure, see the child pages:
- **Architecture Overview:** For a comprehensive architectural overview showing how major systems interact and the flow of data through the application, see [Architecture Overview](#1.1).
- **Package Structure:** For documentation on the monorepo structure and package responsibilities, see [Package Structure](#1.2).

Sources: [package.json:4-10](), [package-lock.json:8-9](), [packages/cli/src/config/config.ts:82]()

---

## System Purpose

Gemini CLI bridges natural language prompts with local development environments by combining three core capabilities:

1. **AI Model Access**: Direct connection to Gemini API or Vertex AI endpoints using the `@google/genai` SDK [packages/cli/package.json:35]().
2. **Local Tool Execution**: File operations, shell commands, and web access via a security-gated tool system [packages/core/src/config/config.ts:31-58]().
3. **Extensible Agent Logic**: Support for MCP (Model Context Protocol) servers, custom extensions, and specialized "Agent Skills" [packages/cli/package.json:37](), [packages/core/src/config/config.ts:39, 176]().

Sources: [packages/cli/package.json:35-37](), [packages/core/src/config/config.ts:31-176]()

---

## Key Capabilities

| Capability | Description |
|---|---|
| **Interactive REPL** | Full terminal UI (via `ink`/React) with streaming responses and Vim mode support [packages/cli/src/ui/App.tsx:16-38](), [packages/cli/src/config/settingsSchema.ts:219-227]() |
| **Non-interactive mode** | `gemini -p "..."` for scripting and CI/CD integration [packages/cli/src/config/config.ts:82, 169]() |
| **Surgical Code Edits** | Specialized `EditTool` for precise modifications to codebases [packages/core/src/config/config.ts:40]() |
| **Shell execution** | `ShellTool` with PTY support and background process management [packages/core/src/config/config.ts:41, 55-58](), [package.json:98-104]() |
| **Web access** | Grounding with `WebSearchTool` and direct `WebFetchTool` [packages/core/src/config/config.ts:43, 48]() |
| **MCP integration** | Connect to Model Context Protocol servers to extend capabilities via `McpClientManager` [packages/core/src/config/config.ts:137, 64-65]() |
| **Session management** | Conversation checkpointing, persistence, and session resumption [packages/cli/src/gemini.tsx:203-213](), [packages/cli/src/config/settingsSchema.ts:134-146]() |
| **Context management** | Context window optimization managed by `MemoryContextManager` [packages/core/src/config/config.ts:132]() |
| **Sandboxing** | Isolation via Docker, Podman, or macOS sandbox profiles via `SandboxManager` [packages/core/src/config/config.ts:66-69](), [packages/cli/src/config/sandboxConfig.ts:59]() |
| **IDE integration** | VS Code companion extension and Agent Client Protocol (ACP) support [packages/vscode-ide-companion/package.json:2-4](), [packages/cli/src/gemini.tsx:85]() |

Sources: [packages/cli/src/ui/App.tsx:16-38](), [packages/cli/src/config/settingsSchema.ts:134-227](), [packages/cli/src/config/config.ts:82-169](), [packages/core/src/config/config.ts:31-137](), [packages/cli/src/gemini.tsx:85-213](), [packages/vscode-ide-companion/package.json:2-4]()

---

## Layered Architecture

```mermaid
graph TB
    subgraph "UI Layer (@google/gemini-cli)"
        gemini_bin["gemini (bin)"]
        App["App (packages/cli/src/ui/App.tsx)"]
        UIStateContext["UIStateContext"]
    end
    
    subgraph "Orchestration Layer (@google/gemini-cli-core)"
        Config["Config (packages/core/src/config/config.ts)"]
        GeminiClient["GeminiClient (packages/core/src/core/client.ts)"]
        GeminiChat["GeminiChat"]
        ToolRegistry["ToolRegistry (packages/core/src/tools/tool-registry.ts)"]
        PolicyEngine["PolicyEngine (packages/core/src/policy/policy-engine.ts)"]
    end
    
    subgraph "Execution Layer"
        CoreToolScheduler["CoreToolScheduler"]
        ShellTool["ShellTool"]
        SandboxManager["SandboxManager (packages/core/src/services/sandboxManager.ts)"]
    end
    
    subgraph "Extension Systems"
        McpClientManager["McpClientManager"]
        SkillManager["SkillManager (packages/core/src/skills/skillManager.ts)"]
    end
    
    gemini_bin --> Config
    gemini_bin --> App
    
    Config --> GeminiClient
    Config --> McpClientManager
    Config --> SkillManager
    
    GeminiClient --> GeminiChat
    GeminiChat --> ToolRegistry
    GeminiChat --> PolicyEngine
    
    ToolRegistry --> CoreToolScheduler
    CoreToolScheduler --> ShellTool
    ShellTool --> SandboxManager
```

**Layered architecture of Gemini CLI**

The system follows a three-layer design:

1. **UI Layer** (`packages/cli`): Handles terminal rendering and user interactions using React via the Ink framework [packages/cli/src/ui/App.tsx:16-38]().
2. **Orchestration Layer** (`packages/core`): Manages API communication via `GeminiClient`, conversation turns, and configuration via the `Config` class [packages/core/src/config/config.ts:59-182]().
3. **Execution Layer**: Runs tools with security policies enforced by a `PolicyEngine` and optional isolation via a `SandboxManager` [packages/core/src/config/config.ts:150-156, 66-69]().

For deep architectural details, see [Architecture Overview](#1.1).

Sources: [packages/cli/src/ui/App.tsx:16-38](), [packages/core/src/config/config.ts:59-182](), [packages/core/src/services/sandboxManager.ts:66-69]()

---

## Core Packages

The repository is a monorepo containing several specialized packages [package.json:8-10]().

| Package | Purpose |
|---------|---------|
| `@google/gemini-cli` | The main CLI entry point and terminal UI implementation [packages/cli/package.json:2-13]() |
| `@google/gemini-cli-core` | Core logic: API clients, tool registry, policy engine, and services [packages/core/package.json:2-4]() |
| `@google/gemini-cli-a2a-server` | Agent-to-Agent server for protocol-based communication [packages/a2a-server/package.json:2-4]() |
| `vscode-ide-companion` | VS Code extension providing IDE context and diff tools [packages/vscode-ide-companion/package.json:2-4]() |
| `@google/gemini-cli-test-utils` | Shared testing infrastructure for integration and unit tests [packages/test-utils/package.json:2-5]() |
| `@google/gemini-cli-devtools` | Debugging tools for inspecting CLI network and state [packages/devtools/package.json:2-4]() |
| `@google/gemini-cli-sdk` | Programmatic SDK for building on top of the agent [packages/sdk/package.json:2-4]() |

For a comprehensive breakdown of monorepo packages, see [Package Structure](#1.2).

Sources: [package.json:8-10](), [packages/cli/package.json:2-13](), [packages/core/package.json:2-4](), [packages/a2a-server/package.json:2-4](), [packages/vscode-ide-companion/package.json:2-4](), [packages/devtools/package.json:2-4](), [packages/sdk/package.json:2-4]()

---

## Key Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "packages/cli/src/gemini.tsx"
    participant Config as "Config (packages/core/src/config/config.ts)"
    participant ModelRouter as "ModelRouterService"
    participant ToolReg as "ToolRegistry"
    participant McpManager as "McpClientManager"
    
    User->>CLI: "Run gemini"
    CLI->>Config: "Initialize Config"
    Config->>ModelRouter: "Initialize Model Routing"
    Config->>ToolReg: "Register Built-in Tools"
    CLI->>McpManager: "Load Configured MCP Servers"
    CLI->>CLI: "Start REPL or Execute Prompt"
```

**Startup sequence from entry point to ready state**

**Key steps:**
1. **Entry Point**: The `gemini` command executes the bundled entry point at `bundle/gemini.js` [package.json:90]().
2. **Config Initialization**: Bootstraps the `Config` class, which manages dependency injection and service lookup [packages/core/src/config/config.ts:59-182]().
3. **Model Routing**: Determines the appropriate Gemini model based on settings via `ModelRouterService` [packages/core/src/config/config.ts:124]().
4. **Tool Discovery**: Aggregates core tools and dynamically discovers tools from extensions and MCP servers via `ToolRegistry` [packages/core/src/config/config.ts:31, 137]().

Sources: [package.json:90](), [packages/core/src/config/config.ts:31-182](), [packages/cli/src/gemini.tsx:43]()

---

## Tool System and Security

Gemini CLI uses a sophisticated tool system that allows the model to interact with the local environment safely.

```mermaid
graph LR
    GeminiChat["GeminiChat"]
    ToolRegistry["ToolRegistry (packages/core/src/tools/tool-registry.ts)"]
    PolicyEngine["PolicyEngine (packages/core/src/policy/policy-engine.ts)"]
    CoreToolScheduler["CoreToolScheduler"]
    SandboxManager["SandboxManager (packages/core/src/services/sandboxManager.ts)"]
    
    GeminiChat -- "ToolInvocation" --> ToolRegistry
    ToolRegistry -- "Check Policy" --> PolicyEngine
    PolicyEngine -- "Approved" --> CoreToolScheduler
    CoreToolScheduler -- "Execute" --> SandboxManager
    SandboxManager -- "Spawn" --> Shell["Local Shell/FS"]
```

**Tool execution and policy flow**

- **Tools**: Includes file system access (`ReadFileTool`, `WriteFileTool`), shell commands (`ShellTool`), and task tracking [packages/core/src/config/config.ts:33-58]().
- **Policy Engine**: Enforces security policies (e.g., `ApprovalMode.DEFAULT` prompts for approval) and validates tool calls [packages/core/src/config/config.ts:150-156](), [packages/cli/src/config/settingsSchema.ts:228-239]().
- **Sandboxing**: Supports running tools in isolated environments via `SandboxManager` using Docker, Podman, or macOS profiles [packages/core/src/config/config.ts:66-69](), [packages/cli/src/config/sandboxConfig.ts:59]().

Sources: [packages/core/src/config/config.ts:33-156](), [packages/cli/src/config/settingsSchema.ts:228-239](), [packages/cli/src/config/sandboxConfig.ts:59]()

---

## Authentication Options

Users can choose between several authentication methods [packages/core/src/config/config.ts:21-27]():

| Method | Description |
|--------|----------|
| **Google OAuth** | Sign in with a Google Account (`AuthType.OAUTH`) [packages/core/src/config/config.ts:21](). |
| **API Key** | Direct access via `GEMINI_API_KEY` (`AuthType.API_KEY`) [packages/core/src/config/config.ts:21](). |
| **Vertex AI** | Enterprise access via Google Cloud Vertex AI (`AuthType.VERTEX_AI`) [packages/core/src/config/config.ts:21](). |

Sources: [packages/core/src/config/config.ts:21-27]()

---

