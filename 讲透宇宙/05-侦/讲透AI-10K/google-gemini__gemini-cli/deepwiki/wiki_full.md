# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/settings.md](docs/cli/settings.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [packages/cli/src/config/config.test.ts](packages/cli/src/config/config.test.ts)
- [packages/cli/src/config/config.ts](packages/cli/src/config/config.ts)
- [packages/cli/src/config/settings.test.ts](packages/cli/src/config/settings.test.ts)
- [packages/cli/src/config/settings.ts](packages/cli/src/config/settings.ts)
- [packages/cli/src/config/settingsSchema.test.ts](packages/cli/src/config/settingsSchema.test.ts)
- [packages/cli/src/config/settingsSchema.ts](packages/cli/src/config/settingsSchema.ts)
- [packages/cli/src/gemini.test.tsx](packages/cli/src/gemini.test.tsx)
- [packages/cli/src/gemini.tsx](packages/cli/src/gemini.tsx)
- [packages/cli/src/ui/App.test.tsx](packages/cli/src/ui/App.test.tsx)
- [packages/cli/src/ui/App.tsx](packages/cli/src/ui/App.tsx)
- [packages/cli/src/ui/hooks/useGeminiStream.test.tsx](packages/cli/src/ui/hooks/useGeminiStream.test.tsx)
- [packages/cli/src/ui/hooks/useGeminiStream.ts](packages/cli/src/ui/hooks/useGeminiStream.ts)
- [packages/cli/src/ui/hooks/useToolScheduler.test.ts](packages/cli/src/ui/hooks/useToolScheduler.test.ts)
- [packages/cli/src/ui/hooks/useToolScheduler.ts](packages/cli/src/ui/hooks/useToolScheduler.ts)
- [packages/core/src/config/config.test.ts](packages/core/src/config/config.test.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/core/client.test.ts](packages/core/src/core/client.test.ts)
- [packages/core/src/core/client.ts](packages/core/src/core/client.ts)
- [packages/core/src/core/geminiChat.test.ts](packages/core/src/core/geminiChat.test.ts)
- [packages/core/src/core/geminiChat.ts](packages/core/src/core/geminiChat.ts)
- [packages/core/src/core/turn.test.ts](packages/core/src/core/turn.test.ts)
- [packages/core/src/core/turn.ts](packages/core/src/core/turn.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [schemas/settings.schema.json](schemas/settings.schema.json)

</details>



## Purpose and Scope

This document provides a comprehensive architectural overview of the Gemini CLI repository, mapping high-level system concepts to concrete code entities. It explains how the major subsystems interact—from initialization through user interaction to API streaming and tool execution.

The architecture is organized around several key patterns:
- **Service Locator**: The `Config` class acts as a central factory and dependency injector for all major services [packages/core/src/config/config.ts:183-195]().
- **Event-Driven**: Components communicate via `coreEvents` [packages/core/src/utils/events.ts:82]() and `appEvents` [packages/cli/src/gemini.tsx:88]().
- **Layered**: The UI layer (`packages/cli`) sits atop the orchestration and business logic layer (`packages/core`).
- **Extensible**: A robust plugin system via Extensions [packages/cli/src/config/extension-manager.ts:74]() and MCP (Model Context Protocol) servers [packages/core/src/tools/mcp-client-manager.ts:137]().

Sources: [packages/core/src/config/config.ts:183-195](), [packages/core/src/utils/events.ts:82](), [packages/cli/src/gemini.tsx:88](), [packages/cli/src/config/extension-manager.ts:74](), [packages/core/src/tools/mcp-client-manager.ts:137]()

## System Architecture Overview

### High-Level Component Organization

Gemini CLI is organized into interconnected subsystems that handle configuration, user interaction, API streaming, tool execution, and extensibility. The following diagram bridges natural language functional concepts to concrete code entities (`main`, `App`, `Config`, `GeminiClient`, etc.).

**Title: Major System Components and Their Relationships (Code Entity Bridge)**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace[Functional Subsystems]"
        CLI["Interactive UI & Terminal Entry"]
        Orchestration["API Orchestration & Chat State"]
        Security["Policy & Authorization"]
        Ext["Extensions & MCP Tools"]
    end

    subgraph "CodeEntitySpace[Concrete Code Classes and Files]"
        main["main() entry<br/>packages/cli/src/gemini.tsx"]
        App["App component<br/>packages/cli/src/ui/App.tsx"]
        useGeminiStream["useGeminiStream()<br/>packages/cli/src/ui/hooks/useGeminiStream.ts"]
        Config["Config service locator<br/>packages/core/src/config/config.ts"]
        GeminiClient["GeminiClient orchestrator<br/>packages/core/src/core/client.ts"]
        GeminiChat["GeminiChat history<br/>packages/core/src/core/geminiChat.ts"]
        ToolRegistry["ToolRegistry discovery<br/>packages/core/src/config/config.ts"]
        PolicyEngine["PolicyEngine security<br/>packages/core/src/config/config.ts"]
        ExtensionManager["ExtensionManager<br/>packages/cli/src/config/extension-manager.ts"]
        McpClientManager["McpClientManager<br/>packages/core/src/tools/mcp-client-manager.ts"]
    end

    CLI --> main
    main --> App
    App --> useGeminiStream
    useGeminiStream --> GeminiClient

    Orchestration --> Config
    Config --> GeminiClient
    GeminiClient --> GeminiChat

    Security --> PolicyEngine
    Config --> PolicyEngine

    Ext --> ExtensionManager
    Ext --> McpClientManager
    Config --> ToolRegistry
```

Sources: [packages/cli/src/gemini.tsx:43-83](), [packages/core/src/config/config.ts:31-160](), [packages/core/src/core/client.ts:99-120](), [packages/cli/src/ui/App.tsx:16-38](), [packages/cli/src/ui/hooks/useGeminiStream.ts:8-54](), [packages/cli/src/config/extension-manager.ts:74](), [packages/core/src/tools/mcp-client-manager.ts:137-143]()

| Component | Package | Key Responsibilities |
|-----------|---------|---------------------|
| **`Config`** | `@google/gemini-cli-core` | Service locator; initializes and provides access to all major subsystems including `ToolRegistry`, `PolicyEngine`, and hooks [packages/core/src/config/config.ts:31-181](). |
| **`GeminiClient`** | `@google/gemini-cli-core` | Orchestrates streaming API calls, manages conversation state, coordinates tool execution, and handles loop detection [packages/core/src/core/client.ts:99-135](). |
| **`GeminiChat`** | `@google/gemini-cli-core` | Manages history, token counts, and interaction with the `@google/genai` SDK [packages/core/src/core/geminiChat.ts:10-23](). |
| **`ToolRegistry`** | `@google/gemini-cli-core` | Discovers and registers tools from built-in, MCP, and extension sources [packages/core/src/config/config.ts:31](). |
| **`PolicyEngine`** | `@google/gemini-cli-core` | Enforces security policies, approval modes, and tool allowlists [packages/core/src/config/config.ts:160](). |
| **`App`** | `@google/gemini-cli` | Root UI component; handles layout selection based on screen reader status and alternate buffer state [packages/cli/src/ui/App.tsx:16-38](). |
| **`ExtensionManager`** | `@google/gemini-cli` | Loads extensions from multiple locations and manages their lifecycle [packages/cli/src/config/extension-manager.ts:74](). |

Sources: [packages/core/src/config/config.ts:31-181](), [packages/core/src/core/client.ts:99-135](), [packages/core/src/core/geminiChat.ts:10-23](), [packages/cli/src/ui/App.tsx:16-38](), [packages/cli/src/config/extension-manager.ts:74]()

## Configuration and Initialization System

### Startup Sequence and Config Creation

The application initialization follows a precise sequence to ensure all dependencies are available before user interaction begins. This second bridge diagram maps the high-level startup phases to their exact execution functions.

**Title: Initialization Flow from main() to Running Application (Code Entity Bridge)**

```mermaid
graph TB
    subgraph "StartupPhase[Execution Flow Functions]"
        Start["Startup Entry Point<br/>packages/cli/src/gemini.tsx"]
        SettingsLoad["Load Hierarchical Settings<br/>packages/cli/src/config/settings.ts"]
        ArgParse["Parse CLI Arguments<br/>packages/cli/src/config/config.ts"]
        CoreConfig["Instantiate Config Service Locator<br/>packages/core/src/config/config.ts"]
        InitApp["Initialize Application Runtime<br/>packages/cli/src/core/initializer.ts"]
        ModeDecision["Select Execution Mode<br/>packages/cli/src/gemini.tsx"]
    end

    Start --> SettingsLoad
    SettingsLoad --> ArgParse
    ArgParse --> CoreConfig
    CoreConfig --> InitApp
    InitApp --> ModeDecision
    ModeDecision -->|Interactive| RenderUI["Ink render AppContainer<br/>packages/cli/src/ui/App.tsx"]
    ModeDecision -->|Headless| RunNonInt["runNonInteractive()<br/>packages/cli/src/nonInteractiveCli.ts"]
```

Sources: [packages/cli/src/gemini.tsx:43-83](), [packages/cli/src/config/config.ts:166](), [packages/core/src/config/config.ts:183](), [packages/cli/src/config/settings.ts:54](), [packages/cli/src/core/initializer.ts:80]()

### Config Class: Service Locator Pattern

The `Config` class acts as a service locator, providing access to all major subsystems. It is constructed once during startup and passed throughout the application [packages/core/src/config/config.ts:183]().

**Title: Config Class Service Initialization**

```mermaid
graph TB
    ConfigConstructor["Config constructor<br/>packages/core/src/config/config.ts:183"] --> InitPolicyEngine["new PolicyEngine()"]
    ConfigConstructor --> InitToolReg["new ToolRegistry()"]
    ConfigConstructor --> InitMcp["McpClientManager initialization"]

    InitToolReg --> RegisterCoreTools["Register Core Tools"]
    RegisterCoreTools --> ShellTool["ShellTool"]
    RegisterCoreTools --> ReadFileTool["ReadFileTool"]
    RegisterCoreTools --> WriteFileTool["WriteFileTool"]
    RegisterCoreTools --> EditTool["EditTool"]
```

Sources: [packages/core/src/config/config.ts:31-59](), [packages/core/src/config/config.ts:183-250]()

### Settings Hierarchy

Settings are loaded from multiple sources with a clear precedence order defined in `SETTINGS_SCHEMA` [packages/cli/src/config/settingsSchema.ts:159]().

**Title: Settings Merge Hierarchy**

```mermaid
graph LR
    SchemaDefaults["Schema Defaults<br/>packages/cli/src/config/settingsSchema.ts"] --> Merge1["Merge"]
    UserSettings["User Settings<br/>~/.gemini/settings.json"] --> Merge1
    Merge1 --> Merge2["Merge"]
    WorkspaceSettings["Workspace Settings<br/>./.gemini/settings.json"] --> Merge2
    Merge2 --> FinalSettings["MergedSettings"]
```

Sources: [packages/cli/src/config/settings.ts:54](), [packages/cli/src/config/settingsSchema.ts:159-251]()

Settings are merged using `MergeStrategy` (`REPLACE`, `CONCAT`, `UNION`, `SHALLOW_MERGE`) to allow for fine-grained control over how configuration values combine [packages/cli/src/config/settingsSchema.ts:90-99]().

Sources: [packages/cli/src/config/settingsSchema.ts:90-99]()

## API Client and Streaming Architecture

### GeminiClient: API Orchestration

The `GeminiClient` class orchestrates all interactions with the Gemini API, including streaming responses and tool execution coordination [packages/core/src/core/client.ts:99]().

**Title: GeminiClient Request Flow**

```mermaid
graph TB
    Start["sendMessageStream()<br/>packages/core/src/core/client.ts"] --> BuildRequest["Build API request"]
    BuildRequest --> BeforeAgentHook["fireBeforeAgentHookSafe()"]
    BeforeAgentHook --> GeminiChat["GeminiChat.generateContentStream()"]

    GeminiChat --> GenAISDK["@google/genai SDK"]

    GenAISDK --> ContentChunk{Event type}
    ContentChunk -->|"Content"| YieldContent["Yield Content Event"]
    ContentChunk -->|"ToolCall"| ToolExecution["Coordinate tool execution"]
```

Sources: [packages/core/src/core/client.ts:99-130](), [packages/core/src/core/client.ts:171-200]()

### GeminiChat: Session and History Management

The `GeminiChat` class wraps the Google GenAI SDK and manages conversation state. It handles history, token counts, and provides the low-level interface for content generation [packages/core/src/core/geminiChat.ts:10-23]().

Sources: [packages/core/src/core/geminiChat.ts:10-23]()

## Tool Execution Pipeline

### useGeminiStream: Coordination

In the CLI UI, the `useGeminiStream` hook manages the tool call lifecycle, including tracking statuses and handling background tasks [packages/cli/src/ui/hooks/useGeminiStream.ts:185-224]().

**Title: Tool Call Execution Flow**

```mermaid
sequenceDiagram
    participant Client as GeminiClient
    participant Stream as useGeminiStream
    participant Policy as PolicyEngine
    participant Tool as Tool Implementation

    Client->>Stream: ToolCall Request
    Stream->>Policy: Validate Tool Call
    alt Approval Required
        Stream->>Stream: Await User Confirmation
    end
    Stream->>Tool: execute()
    Tool-->>Stream: Tool Result
    Stream-->>Client: Submit Result to LLM
```

Sources: [packages/core/src/core/client.ts:99](), [packages/core/src/config/config.ts:160](), [packages/cli/src/ui/hooks/useGeminiStream.ts:185-224]()

## UI Architecture and State Management

### React Component Hierarchy

The UI is built using React with the Ink rendering framework for terminal output.

**Title: UI Component Tree and Context Providers**

```mermaid
graph TB
    AppContainer["App<br/>packages/cli/src/ui/App.tsx"] --> UIStateContext["UIStateContext.Provider"]
    AppContainer --> StreamingContext["StreamingContext.Provider"]
    AppContainer --> LayoutSelection{Screen Reader?}
    LayoutSelection -->|Yes| ScreenReaderLayout["ScreenReaderAppLayout"]
    LayoutSelection -->|No| DefaultLayout["DefaultAppLayout"]
```

Sources: [packages/cli/src/ui/App.tsx:16-38]()

### Custom Hooks

Complex logic is encapsulated in custom hooks:
- **`useUIState`**: Provides access to the global UI state, including conversation history and active streaming state [packages/cli/src/ui/App.tsx:17]().
- **`useAlternateBuffer`**: Detects if the terminal is currently using the alternate screen buffer [packages/cli/src/ui/App.tsx:18]().
- **`useGeminiStream`**: Manages the core interaction loop between the UI and the `GeminiClient` [packages/cli/src/ui/hooks/useGeminiStream.ts:185-224]().

Sources: [packages/cli/src/ui/App.tsx:17-18](), [packages/cli/src/ui/hooks/useGeminiStream.ts:185-224]()

## Extension and MCP Integration System

### Extension Discovery and Loading

Extensions are managed by the `ExtensionManager`, which handles discovery and loading from multiple sources, including local directories and global storage [packages/cli/src/config/extension-manager.ts:74]().

Sources: [packages/cli/src/config/extension-manager.ts:74]()

### MCP Server Connections

MCP servers provide dynamic tools and resources. The CLI manages these connections via `McpClientManager` (initialized in `Config`), allowing the Gemini model to invoke external functionality through a standardized protocol [packages/core/src/tools/mcp-client-manager.ts:137-143]().

Sources: [packages/core/src/config/config.ts:183-250](), [packages/core/src/tools/mcp-client-manager.ts:137-143]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/a2a-server/package.json](packages/a2a-server/package.json)
- [packages/a2a-server/src/http/server.ts](packages/a2a-server/src/http/server.ts)
- [packages/cli/index.ts](packages/cli/index.ts)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/utils/commentJson.test.ts](packages/cli/src/utils/commentJson.test.ts)
- [packages/cli/src/utils/commentJson.ts](packages/cli/src/utils/commentJson.ts)
- [packages/cli/src/utils/processUtils.test.ts](packages/cli/src/utils/processUtils.test.ts)
- [packages/cli/src/utils/processUtils.ts](packages/cli/src/utils/processUtils.ts)
- [packages/cli/src/utils/relaunch.test.ts](packages/cli/src/utils/relaunch.test.ts)
- [packages/cli/src/utils/relaunch.ts](packages/cli/src/utils/relaunch.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/devtools/package.json](packages/devtools/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/test-utils/package.json](packages/test-utils/package.json)
- [packages/vscode-ide-companion/package.json](packages/vscode-ide-companion/package.json)
- [scripts/start.js](scripts/start.js)

</details>



This page documents the monorepo layout of the `gemini-cli` repository, covering each workspace package's npm name, responsibilities, and inter-package dependencies. For details on how these packages are compiled and bundled into the final distributable artifact, see [6.2. Build System and Bundling](). For the architectural relationships between the major subsystems, see [1.1. Architecture Overview]().

---

## Monorepo Layout

The repository is an npm workspace monorepo. The root `package.json` declares `"workspaces": ["packages/*"]`, making every subdirectory under `packages/` a workspace member.

[package.json:8-10]()

```
gemini-cli/
├── package.json              ← workspace root and published npm artifact
├── esbuild.config.js         ← bundle configuration for the CLI and A2A server
├── bundle/                   ← generated: contains gemini.js (the published binary)
├── packages/
│   ├── cli/                  ← @google/gemini-cli (Terminal UI)
│   ├── core/                 ← @google/gemini-cli-core (Business Logic)
│   ├── a2a-server/           ← @google/gemini-cli-a2a-server (Agent Protocol)
│   ├── vscode-ide-companion/ ← gemini-cli-vscode-ide-companion (VS Code Extension)
│   ├── devtools/             ← @google/gemini-cli-devtools (Debugger)
│   ├── sdk/                  ← @google/gemini-cli-sdk (Programmatic API)
│   └── test-utils/           ← @google/gemini-cli-test-utils (Private)
├── integration-tests/        ← End-to-end test suite
├── perf-tests/               ← Performance regression suite
├── memory-tests/             ← Memory leak/growth suite
└── scripts/                  ← Build and maintenance scripts
```

Sources: [package.json:8-10](), [package-lock.json:10-12]()

---

## Package Summary

| Directory | npm Name | Purpose | Entry Point |
|---|---|---|---|
| `packages/cli` | `@google/gemini-cli` | Terminal UI, REPL, and CLI entry | `dist/index.js` |
| `packages/core` | `@google/gemini-cli-core` | API orchestration, tools, and config | `dist/index.js` |
| `packages/a2a-server` | `@google/gemini-cli-a2a-server` | Agent-to-Agent protocol server | `dist/index.js` |
| `packages/vscode-ide-companion` | `gemini-cli-vscode-ide-companion` | VS Code integration and diff editor | `dist/extension.cjs` |
| `packages/devtools` | `@google/gemini-cli-devtools` | Network/Console inspector | `dist/src/index.js` |
| `packages/sdk` | `@google/gemini-cli-sdk` | Programmatic agent embedding | `dist/index.js` |
| `packages/test-utils` | `@google/gemini-cli-test-utils` | Shared test rig and mocks | `src/index.ts` |

Sources: [packages/cli/package.json:2-13](), [packages/core/package.json:2-11](), [packages/a2a-server/package.json:2-14](), [packages/vscode-ide-companion/package.json:2-106](), [packages/devtools/package.json:2-11](), [packages/sdk/package.json:2-12](), [packages/test-utils/package.json:2-5]()

---

## Inter-Package Dependency Graph

The following diagram illustrates the internal dependency flow. `core` serves as the foundational package for the entire ecosystem, providing the base logic for model interaction, tool execution, and configuration.

### Package Dependency Relationships
```mermaid
graph TD
  cli["@google/gemini-cli"]
  core["@google/gemini-cli-core"]
  a2a["@google/gemini-cli-a2a-server"]
  vscode["gemini-cli-vscode-ide-companion"]
  devtools["@google/gemini-cli-devtools"]
  sdk["@google/gemini-cli-sdk"]
  testutils["@google/gemini-cli-test-utils"]

  cli -->|"runtime: file:../core"| core
  a2a -->|"runtime: file:../core"| core
  sdk -->|"runtime: file:../core"| core
  testutils -->|"runtime: file:../core"| core

  cli -.->|"devDependency: file:../test-utils"| testutils
  core -.->|"devDependency: file:../test-utils"| testutils
  
  cli -.->|"external bundle dependency"| devtools
```
Sources: [packages/cli/package.json:34](), [packages/a2a-server/package.json:30](), [packages/sdk/package.json:25](), [packages/test-utils/package.json:13](), [esbuild.config.js:112-115]()

---

## Build and Execution Flow

This diagram maps source entry points to their bundled outputs, highlighting how the main `gemini` binary is constructed using `esbuild`.

### Source to Bundle Mapping
```mermaid
flowchart LR
  clisrc["packages/cli/index.ts"]
  coresrc["packages/core/src/index.ts"]
  a2asrc["packages/a2a-server/src/http/server.ts"]
  vscodesrc["packages/vscode-ide-companion/src/extension.ts"]

  esbuild_cli["esbuild.config.js cliConfig"]
  esbuild_a2a["esbuild.config.js a2aServerConfig"]
  esbuild_vscode["packages/vscode-ide-companion/esbuild.js"]

  bundle_cli["bundle/gemini.js Main Binary"]
  bundle_a2a["packages/a2a-server/dist/a2a-server.mjs"]
  bundle_vscode["packages/vscode-ide-companion/dist/extension.cjs"]

  clisrc --> esbuild_cli
  coresrc --> esbuild_cli
  esbuild_cli --> bundle_cli

  a2asrc --> esbuild_a2a
  coresrc --> esbuild_a2a
  esbuild_a2a --> bundle_a2a

  vscodesrc --> esbuild_vscode
  esbuild_vscode --> bundle_vscode
```
Sources: [esbuild.config.js:81-119](), [esbuild.config.js:144-162](), [packages/vscode-ide-companion/package.json:106-112](), [package.json:42](), [package.json:86-88]()

---

## Package Responsibilities

### @google/gemini-cli (packages/cli)
The user-facing terminal interface. It implements the entry logic, handles command-line arguments via `yargs`, and manages the interactive React/Ink UI. It also contains the logic for "relaunching" the process with optimized memory settings.
*   **Key Logic:** `main()` entry point, `AppContainer` UI state, slash command dispatch.
*   **Relaunch Mechanism:** `packages/cli/index.ts` spawns a child process with `--max-old-space-size` based on system memory to prevent OOMs during large context operations. [packages/cli/index.ts:22-54](), [packages/cli/index.ts:56-110]()

Sources: [packages/cli/package.json:2-13]()

### @google/gemini-cli-core (packages/core)
The engine of the CLI. It abstracts the Gemini API, manages the `ToolRegistry`, handles `Config` and `Settings` resolution, and provides the `ContextManager` for history compression.
*   **Key Logic:** `GeminiClient`, `ToolScheduler`, `ConfigParameters`, `McpClientManager`.
*   **Dependencies:** Uses `@google/genai` for model interaction and `@modelcontextprotocol/sdk` for MCP support. [packages/core/package.json:25-34]()

Sources: [packages/core/package.json:2-11]()

### @google/gemini-cli-a2a-server (packages/a2a-server)
An implementation of the Agent-to-Agent (A2A) protocol. It allows the Gemini CLI to act as a remote agent that can be called by other agents, facilitating multi-agent workflows.
*   **Key Logic:** Express-based HTTP server, A2A session management via `@a2a-js/sdk`. [packages/a2a-server/package.json:27-31]()

Sources: [packages/a2a-server/package.json:2-14]()

### gemini-cli-vscode-ide-companion (packages/vscode-ide-companion)
A VS Code extension that provides an IDE context for the CLI. It exposes the workspace as an MCP server and includes a custom diff editor for accepting AI-generated changes.
*   **Key Logic:** `IDEServer` (MCP over HTTP), `gemini.diff.accept` command. [packages/vscode-ide-companion/package.json:33-63](), [packages/vscode-ide-companion/package.json:141-146]()

Sources: [packages/vscode-ide-companion/package.json:2-106]()

### @google/gemini-cli-devtools (packages/devtools)
A developer-focused package that provides a Chrome DevTools-like experience for the CLI. It uses a WebSocket server to allow developers to inspect network requests and tool invocations in real-time via a web browser. [packages/devtools/package.json:29-31]()

Sources: [packages/devtools/package.json:2-11]()

### @google/gemini-cli-sdk (packages/sdk)
Provides a programmatic API for embedding Gemini CLI capabilities into other TypeScript/JavaScript applications. It wraps the core logic into a usable SDK format. [packages/sdk/package.json:24-28]()

Sources: [packages/sdk/package.json:2-12]()

### @google/gemini-cli-test-utils (packages/test-utils)
A private package containing shared utilities for the testing infrastructure, including terminal simulators and the performance/memory harnesses used in CI. [packages/test-utils/package.json:12-18]()

Sources: [packages/test-utils/package.json:2-5]()

---

## Data Flow: CLI Initialization

The following diagram bridges the natural language concept of "starting the CLI" to the specific code entities involved across packages, showing the transition from the parent "daemon" process to the heavy application process.

### CLI Startup Sequence
```mermaid
sequenceDiagram
  participant OS as "Terminal / OS"
  participant CLI_IDX as "packages/cli/index.ts"
  participant CLI_MAIN as "packages/cli/src/gemini.js"
  participant CORE_CFG as "@google/gemini-cli-core/Config"

  OS->>CLI_IDX: Execute 'gemini'
  CLI_IDX->>CLI_IDX: getMemoryNodeArgs()
  CLI_IDX->>CLI_IDX: spawn(child_process)
  Note over CLI_IDX: Relaunches with optimized V8 flags
  CLI_IDX->>CLI_MAIN: import { main }
  CLI_MAIN->>CORE_CFG: Config.load()
  CORE_CFG-->>CLI_MAIN: LoadedSettings
  CLI_MAIN->>CLI_MAIN: AppContainer.render()
```
Sources: [packages/cli/index.ts:22-172](), [packages/cli/package.json:11-14]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-sandbox.yml](.github/workflows/release-sandbox.yml)
- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/cli/sandbox.md](docs/cli/sandbox.md)
- [docs/ide-integration/index.md](docs/ide-integration/index.md)
- [packages/cli/src/config/sandboxConfig.test.ts](packages/cli/src/config/sandboxConfig.test.ts)
- [packages/cli/src/config/sandboxConfig.ts](packages/cli/src/config/sandboxConfig.ts)
- [packages/cli/src/utils/ideBridge.test.ts](packages/cli/src/utils/ideBridge.test.ts)
- [packages/cli/src/utils/ideBridge.ts](packages/cli/src/utils/ideBridge.ts)
- [packages/cli/src/utils/ideBridgeHelper.ts](packages/cli/src/utils/ideBridgeHelper.ts)
- [packages/cli/src/utils/sandbox.test.ts](packages/cli/src/utils/sandbox.test.ts)
- [packages/cli/src/utils/sandbox.ts](packages/cli/src/utils/sandbox.ts)
- [packages/cli/src/utils/sandboxUtils.test.ts](packages/cli/src/utils/sandboxUtils.test.ts)
- [packages/cli/src/utils/sandboxUtils.ts](packages/cli/src/utils/sandboxUtils.ts)
- [packages/core/src/ide/ide-client.sandbox.test.ts](packages/core/src/ide/ide-client.sandbox.test.ts)
- [packages/core/src/ide/ide-connection-utils.test.ts](packages/core/src/ide/ide-connection-utils.test.ts)
- [packages/core/src/ide/ide-connection-utils.ts](packages/core/src/ide/ide-connection-utils.ts)
- [scripts/build_sandbox.js](scripts/build_sandbox.js)

</details>



This page guides new users through installation, authentication, and basic configuration to get the Gemini CLI running. By the end of this guide, you will understand the initial bootstrap process and be ready to dive into interactive development sessions.

For detailed information about specific topics:
- Installation methods, system specifications, and release channels: See [Installation and Setup](#2.1)
- Authentication configuration and credential management: See [Authentication](#2.2)  
- Advanced configuration options, `.gemini/` directory structure, and settings precedence: See [Basic Configuration](#2.3)

---

## 2.1. Installation and Setup

Gemini CLI can be installed through multiple package managers depending on your environment, with `npm` serving as the primary distribution channel [README.md:30-72](). To balance stability and cutting-edge features, the project maintains three distinct release channels: `@latest` (stable weekly release), `@preview` (experimental weekly features), and `@nightly` (daily builds from `main`) [README.md:74-106](). Configuration parameters and sandbox image defaults are resolved during bootstrap via package configuration routines [packages/cli/src/config/sandboxConfig.ts:126-168]().

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        InstallCmd["User Installation Command"]
        ReleaseSelection["Release Channel Choice"]
    end

    subgraph "Code Entity Space"
        PkgJson["package.json [README.md:30-72]()"]
        SandboxConfigLoader["loadSandboxConfig [packages/cli/src/config/sandboxConfig.ts:126-168]()"]
    end

    InstallCmd --> PkgJson
    ReleaseSelection --> SandboxConfigLoader
```
Sources: [README.md:30-106](), [packages/cli/src/config/sandboxConfig.ts:126-168]()

For detailed installation methods, system requirements, and release channel setup, see [Installation and Setup](#2.1).

---

## 2.2. Authentication

Gemini CLI supports three primary authentication mechanisms defined via `AuthType`: Sign in with Google (OAuth), Gemini API Key (`GEMINI_API_KEY`), and Vertex AI [README.md:124-165](), [packages/core/src/config/config.ts:21-27](). When you launch the CLI for the first time, `Config.initialize()` checks for existing credentials and prompts for configuration if none are found [packages/core/src/config/config.ts:132-200]().

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        GoogleLogin["Google Account Login"]
        ApiKeyLogin["API Key Setup"]
        VertexLogin["Enterprise Vertex AI"]
    end

    subgraph "Code Entity Space"
        AuthEnum["AuthType [packages/core/src/config/config.ts:21-27]()"]
        ClientInit["GeminiClient [packages/core/src/core/geminiClient.ts:1-50]()"]
    end

    GoogleLogin --> AuthEnum
    ApiKeyLogin --> AuthEnum
    VertexLogin --> AuthEnum
    AuthEnum --> ClientInit
```
Sources: [README.md:124-165](), [packages/core/src/config/config.ts:21-27]()

For a detailed breakdown of authentication options, enterprise project configuration, and credential storage, see [Authentication](#2.2).

---

## 2.3. Basic Configuration

Gemini CLI uses a hierarchical configuration system where system defaults, user-level settings (`~/.gemini/settings.json`), and project-level settings (`.gemini/settings.json`) are merged [packages/cli/src/config/settings.ts:80-156](). Custom project context is managed using `GEMINI.md` files discovered hierarchically by the context management pipeline [packages/core/src/config/config.ts:132-200]().

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserWorkspace["User Workspace Settings"]
    end

    subgraph "Code Entity Space"
        SettingsLoader["Settings [packages/cli/src/config/settings.ts:80-156]()"]
        ConfigInstance["Config [packages/core/src/config/config.ts:132-200]()"]
    end

    UserWorkspace --> SettingsLoader
    SettingsLoader --> ConfigInstance
```
Sources: [packages/cli/src/config/settings.ts:80-156](), [packages/core/src/config/config.ts:132-200]()

For comprehensive configuration details, directory structures, and merging precedence rules, see [Basic Configuration](#2.3).

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-sandbox.yml](.github/workflows/release-sandbox.yml)
- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/cli/sandbox.md](docs/cli/sandbox.md)
- [docs/ide-integration/index.md](docs/ide-integration/index.md)
- [packages/cli/src/config/sandboxConfig.test.ts](packages/cli/src/config/sandboxConfig.test.ts)
- [packages/cli/src/config/sandboxConfig.ts](packages/cli/src/config/sandboxConfig.ts)
- [packages/cli/src/ui/utils/updateCheck.test.ts](packages/cli/src/ui/utils/updateCheck.test.ts)
- [packages/cli/src/ui/utils/updateCheck.ts](packages/cli/src/ui/utils/updateCheck.ts)
- [packages/cli/src/utils/handleAutoUpdate.test.ts](packages/cli/src/utils/handleAutoUpdate.test.ts)
- [packages/cli/src/utils/handleAutoUpdate.ts](packages/cli/src/utils/handleAutoUpdate.ts)
- [packages/cli/src/utils/ideBridge.test.ts](packages/cli/src/utils/ideBridge.test.ts)
- [packages/cli/src/utils/ideBridge.ts](packages/cli/src/utils/ideBridge.ts)
- [packages/cli/src/utils/ideBridgeHelper.ts](packages/cli/src/utils/ideBridgeHelper.ts)
- [packages/cli/src/utils/installationInfo.test.ts](packages/cli/src/utils/installationInfo.test.ts)
- [packages/cli/src/utils/installationInfo.ts](packages/cli/src/utils/installationInfo.ts)
- [packages/cli/src/utils/sandbox.test.ts](packages/cli/src/utils/sandbox.test.ts)
- [packages/cli/src/utils/sandbox.ts](packages/cli/src/utils/sandbox.ts)
- [packages/cli/src/utils/sandboxUtils.test.ts](packages/cli/src/utils/sandboxUtils.test.ts)
- [packages/cli/src/utils/sandboxUtils.ts](packages/cli/src/utils/sandboxUtils.ts)
- [packages/cli/src/utils/updateEventEmitter.ts](packages/cli/src/utils/updateEventEmitter.ts)
- [packages/core/src/ide/ide-client.sandbox.test.ts](packages/core/src/ide/ide-client.sandbox.test.ts)
- [packages/core/src/ide/ide-connection-utils.test.ts](packages/core/src/ide/ide-connection-utils.test.ts)
- [packages/core/src/ide/ide-connection-utils.ts](packages/core/src/ide/ide-connection-utils.ts)
- [scripts/build_sandbox.js](scripts/build_sandbox.js)

</details>



This page covers the installation methods for `gemini-cli`, system prerequisites, available release channels, update checking and auto-update mechanics, and the underlying build architecture for the monorepo [README.md:30-106](), [packages/cli/src/utils/installationInfo.ts:36-211]().

For authentication details (Google OAuth, API keys, Vertex AI), see [Authentication (2.2)](). For configuration via `settings.json` and environment variables, see [Basic Configuration (2.3)]().

---

## Prerequisites

The Gemini CLI requires a modern Node.js environment and specific system tools for full functionality.

| Requirement | Version | Notes |
|---|---|---|
| Node.js | `>= 20.0.0` | Required for runtime and build processes [package.json:4-6](), [packages/cli/package.json:88-90](). |
| npm | Bundled with Node.js | Required for all npm-based install methods [README.md:45-49](). |
| Git | Any | Required for metadata generation and repository-aware tools [package.json:157](), [package-lock.json:19](). |

### Optional Native Dependencies

These packages provide enhanced functionality when a compatible native build environment is available and degrade gracefully if missing.

| Package | Purpose | Fallback Behavior |
|---|---|---|
| `@lydell/node-pty` | PTY-based interactive shell execution | Falls back to standard `child_process` [package.json:81-90](), [packages/core/package.json:96-104](). |
| `@github/keytar` | OS keychain credential storage | Falls back to file-based storage in `~/.gemini/` [package.json:81-90](), [packages/core/package.json:96-104](). |

**Sources:** [package.json:4-6](), [package.json:81-90](), [package.json:157](), [packages/cli/package.json:88-90](), [packages/core/package.json:96-104](), [README.md:45-49](), [package-lock.json:19]()

---

## Installation Methods

### Quick Execution (npx)

```bash
npx @google/gemini-cli
```
Fetches and runs the current `latest` release from the npm registry without a permanent global installation [README.md:41-43]().

### Global npm Install

```bash
npm install -g @google/gemini-cli
```
Installs the `gemini` binary into the global npm prefix [README.md:45-49](). The binary mapping is defined in the package manifest [package.json:89-91]().

### Homebrew (macOS and Linux)

```bash
brew install gemini-cli
```
Installs via the Homebrew package manager [README.md:51-55]().

### MacPorts (macOS)

```bash
sudo port install gemini-cli
```
Installs via the MacPorts package manager [README.md:57-61]().

### Anaconda (Restricted Environments)

```bash
conda create -y -n gemini_env -c conda-forge nodejs
conda activate gemini_env
npm install -g @google/gemini-cli
```
Useful in environments where system-level Node.js access is restricted [README.md:63-72]().

**Sources:** [package.json:89-91](), [README.md:41-72]()

---

## Release Channels and Stability

The CLI is published under three distribution tags (`dist-tags`). Users can select a channel based on their stability requirements [README.md:74-106](). Stability levels are codified in `RELEASE_CHANNEL_STABILITY` within `@google/gemini-cli-core` [packages/cli/src/ui/utils/updateCheck.ts:9-14]().

| Tag | Cadence | Install Command | Stability Index | Notes |
|---|---|---|---|---|
| `nightly` | Daily | `npm install -g @google/gemini-cli@nightly` | `0` | Snapshot of the `main` branch as of UTC 00:00 [README.md:98-106](), [packages/cli/src/ui/utils/updateCheck.ts:33](). |
| `preview` | Weekly (Tue) | `npm install -g @google/gemini-cli@preview` | `1` | Weekly preview of new features; not fully vetted [README.md:78-86](), [packages/cli/src/ui/utils/updateCheck.ts:34](). |
| `latest` | Weekly (Tue) | `npm install -g @google/gemini-cli@latest` | `2` | Fully validated stable release [README.md:88-96](), [packages/cli/src/ui/utils/updateCheck.ts:35](). |

**Sources:** [README.md:74-106](), [packages/cli/src/ui/utils/updateCheck.ts:9-36]()

---

## Update Check and Auto-Update Pipeline

The CLI features automated update detection and installation mechanisms managed via `checkForUpdates()` [packages/cli/src/ui/utils/updateCheck.ts:56-133]() and `handleAutoUpdate()` [packages/cli/src/utils/handleAutoUpdate.ts:67-187]().

### Technical Implementation

1. **Detection (`checkForUpdates`)**: 
   - Reads the current package version using `getPackageJson()` [packages/cli/src/ui/utils/updateCheck.ts:67]().
   - Queries `latestVersion()` from the npm registry for the current channel or evaluates nightly vs stable versions [packages/cli/src/ui/utils/updateCheck.ts:76-80]().
   - Enforces stability rules via `RELEASE_CHANNEL_STABILITY` so users on stable builds are never accidentally downgraded or prompted for unstable preview/nightly releases [packages/cli/src/ui/utils/updateCheck.ts:106-111]().

2. **Environment & Package Manager Identification (`getInstallationInfo`)**:
   - Inspects `process.argv[1]` realpath using `getInstallationInfo()` to identify whether the CLI was invoked via `npx`, `pnpm`, `Homebrew`, `Volta`, or a standalone binary [packages/cli/src/utils/installationInfo.ts:36-211]().
   - Suppresses automatic update subprocess spawning if running in managed wrapper environments like `npx` or `bunx` [packages/cli/src/utils/handleAutoUpdate.ts:94-103]().

3. **Background Execution (`handleAutoUpdate`)**:
   - If auto-update is enabled and supported by the installation type, spawns a detached background update process using `spawnWrapper` [packages/cli/src/utils/handleAutoUpdate.ts:155-165]().
   - Emits events through `updateEventEmitter` to notify the UI state manager [packages/cli/src/utils/handleAutoUpdate.ts:121-125](), [packages/cli/src/utils/updateEventEmitter.ts]().

Title: "Update and Installation Code Entities"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Concepts"]
        A["Update Detection"] --> B["Environment Inspection"]
        B --> C["Background Execution"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        cfu["checkForUpdates\n(packages/cli/src/ui/utils/updateCheck.ts)"]
        pkg["getPackageJson\n(@google/gemini-cli-core)"]
        lv["latestVersion\n(npm registry)"]
        gii["getInstallationInfo\n(packages/cli/src/utils/installationInfo.ts)"]
        hau["handleAutoUpdate\n(packages/cli/src/utils/handleAutoUpdate.ts)"]
        spawnProc["spawnWrapper\n(packages/cli/src/utils/spawnWrapper.ts)"]
        emitter["updateEventEmitter\n(packages/cli/src/utils/updateEventEmitter.ts)"]
    end

    A --> cfu
    cfu --> pkg
    cfu --> lv
    B --> gii
    C --> hau
    hau --> spawnProc
    spawnProc --> emitter
```

**Sources:** [packages/cli/src/ui/utils/updateCheck.ts:56-133](), [packages/cli/src/utils/installationInfo.ts:36-211](), [packages/cli/src/utils/handleAutoUpdate.ts:67-187]()

---

## Build Architecture and Artifacts

The monorepo uses a set of scripts to bundle components, generate versioning metadata, and build specialized artifacts like the VS Code companion and sandbox images [package.json:16-45]().

### Metadata and Bundling
The build process is orchestrated via `package.json` scripts:
1.  **Metadata**: `npm run generate` invokes `scripts/generate-git-commit-info.js` to extract Git state [package.json:30]().
2.  **Bundling**: `npm run bundle` uses `esbuild.config.js` to create the final CLI bundle in `bundle/gemini.js` [package.json:45]().
3.  **Packages**: Individual packages like `@google/gemini-cli-core` and `@google/gemini-cli-a2a-server` are built via `scripts/build_package.js` [packages/core/package.json:14](), [packages/a2a-server/package.json:16]().

### Specialized Artifacts
- **VS Code Companion**: Built via `scripts/build_vscode_companion.js` [package.json:40]().
- **Sandbox Environment**: Built via `scripts/build_sandbox.js`, creating a Docker image specified in the config [package.json:43](), [package.json:17-18]().
- **A2A Server**: A standalone agent-to-agent server built from `packages/a2a-server` [packages/a2a-server/package.json:12-17]().

Title: "Monorepo Build and Artifact Code Entities"
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Build Concepts"]
        NL1["Source Packages"] --> NL2["Build Scripts"]
        NL2 --> NL3["Output Artifacts"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        cli_src["packages/cli"]
        core_src["packages/core"]
        a2a_src["packages/a2a-server"]
        vscode_src["packages/vscode-ide-companion"]

        bundle_js["esbuild.config.js"]
        pkg_build["scripts/build_package.js"]
        vs_build["scripts/build_vscode_companion.js"]

        cli_bundle["bundle/gemini.js"]
        core_dist["packages/core/dist/index.js"]
        a2a_dist["packages/a2a-server/dist/a2a-server.mjs"]
        vs_ext["packages/vscode-ide-companion/dist/extension.cjs"]
    end

    NL1 --> cli_src
    NL1 --> core_src
    NL1 --> a2a_src
    NL1 --> vscode_src

    cli_src --> bundle_js
    bundle_js --> cli_bundle
    
    core_src --> pkg_build
    pkg_build --> core_dist
    
    a2a_src --> pkg_build
    pkg_build --> a2a_dist
    
    vscode_src --> vs_build
    vs_build --> vs_ext
```

**Sources:** [package.json:16-45](), [packages/cli/package.json:11-16](), [packages/core/package.json:10-14](), [packages/a2a-server/package.json:10-17](), [packages/vscode-ide-companion/package.json:106-112]()

---

## First Launch and Initialization

After installation, start the CLI with the `gemini` command [README.md:167-168]().

### Initialization Sequence
1.  **Authentication**: If no credentials exist, the CLI prompts for a method (Sign in with Google, API Key, or Vertex AI) [README.md:146-210]().
2.  **Configuration**: The CLI creates a `.gemini/` directory in the user's home folder for session persistence and settings [README.md:129-130]().
3.  **Update Check**: On launch, the CLI queries the registry via `checkForUpdates()` to verify if a newer version is available on the current release channel [README.md:74-76](), [packages/cli/src/ui/utils/updateCheck.ts:56-133]().

### Verification
Confirm the installation using built-in commands:
- `gemini --version`: Displays the version string [package.json:3]().
- `/help`: Displays available slash commands and usage information.

**Sources:** [package.json:3](), [README.md:146-210](), [README.md:129-130](), [packages/cli/src/ui/utils/updateCheck.ts:56-133]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/system-prompt.md](docs/cli/system-prompt.md)
- [docs/get-started/authentication.mdx](docs/get-started/authentication.mdx)
- [docs/get-started/installation.mdx](docs/get-started/installation.mdx)
- [packages/cli/src/config/auth.test.ts](packages/cli/src/config/auth.test.ts)
- [packages/cli/src/config/auth.ts](packages/cli/src/config/auth.ts)
- [packages/cli/src/core/auth.test.ts](packages/cli/src/core/auth.test.ts)
- [packages/cli/src/core/auth.ts](packages/cli/src/core/auth.ts)
- [packages/cli/src/core/initializer.test.ts](packages/cli/src/core/initializer.test.ts)
- [packages/cli/src/core/initializer.ts](packages/cli/src/core/initializer.ts)
- [packages/cli/src/ui/auth/AuthDialog.test.tsx](packages/cli/src/ui/auth/AuthDialog.test.tsx)
- [packages/cli/src/ui/auth/AuthDialog.tsx](packages/cli/src/ui/auth/AuthDialog.tsx)
- [packages/cli/src/ui/auth/BannedAccountDialog.test.tsx](packages/cli/src/ui/auth/BannedAccountDialog.test.tsx)
- [packages/cli/src/ui/auth/BannedAccountDialog.tsx](packages/cli/src/ui/auth/BannedAccountDialog.tsx)
- [packages/cli/src/ui/auth/__snapshots__/BannedAccountDialog.test.tsx.snap](packages/cli/src/ui/auth/__snapshots__/BannedAccountDialog.test.tsx.snap)
- [packages/cli/src/ui/auth/useAuth.test.tsx](packages/cli/src/ui/auth/useAuth.test.tsx)
- [packages/cli/src/ui/auth/useAuth.ts](packages/cli/src/ui/auth/useAuth.ts)
- [packages/cli/src/ui/components/ValidationDialog.test.tsx](packages/cli/src/ui/components/ValidationDialog.test.tsx)
- [packages/cli/src/ui/components/ValidationDialog.tsx](packages/cli/src/ui/components/ValidationDialog.tsx)
- [packages/core/src/agents/auth-provider/oauth2-provider.test.ts](packages/core/src/agents/auth-provider/oauth2-provider.test.ts)
- [packages/core/src/agents/auth-provider/oauth2-provider.ts](packages/core/src/agents/auth-provider/oauth2-provider.ts)
- [packages/core/src/agents/generalist-agent.test.ts](packages/core/src/agents/generalist-agent.test.ts)
- [packages/core/src/agents/generalist-agent.ts](packages/core/src/agents/generalist-agent.ts)
- [packages/core/src/code_assist/oauth-credential-storage.test.ts](packages/core/src/code_assist/oauth-credential-storage.test.ts)
- [packages/core/src/code_assist/oauth-credential-storage.ts](packages/core/src/code_assist/oauth-credential-storage.ts)
- [packages/core/src/code_assist/oauth2.test.ts](packages/core/src/code_assist/oauth2.test.ts)
- [packages/core/src/code_assist/oauth2.ts](packages/core/src/code_assist/oauth2.ts)
- [packages/core/src/core/prompts-substitution.test.ts](packages/core/src/core/prompts-substitution.test.ts)
- [packages/core/src/mcp/oauth-token-storage.test.ts](packages/core/src/mcp/oauth-token-storage.test.ts)
- [packages/core/src/mcp/oauth-token-storage.ts](packages/core/src/mcp/oauth-token-storage.ts)
- [packages/core/src/mcp/token-storage/hybrid-token-storage.test.ts](packages/core/src/mcp/token-storage/hybrid-token-storage.test.ts)
- [packages/core/src/mcp/token-storage/hybrid-token-storage.ts](packages/core/src/mcp/token-storage/hybrid-token-storage.ts)
- [packages/core/src/mcp/token-storage/index.ts](packages/core/src/mcp/token-storage/index.ts)
- [packages/core/src/mcp/token-storage/keychain-token-storage.test.ts](packages/core/src/mcp/token-storage/keychain-token-storage.test.ts)
- [packages/core/src/mcp/token-storage/keychain-token-storage.ts](packages/core/src/mcp/token-storage/keychain-token-storage.ts)
- [packages/core/src/mcp/token-storage/types.ts](packages/core/src/mcp/token-storage/types.ts)
- [packages/core/src/services/fileKeychain.ts](packages/core/src/services/fileKeychain.ts)
- [packages/core/src/services/gcmTruncationReproduction.test.ts](packages/core/src/services/gcmTruncationReproduction.test.ts)

</details>



## Purpose and Scope

This document describes the authentication system in Gemini CLI, covering how the application authenticates with Google services to access Gemini models, how it manages user credentials via local and keychain storage, how the terminal UI handles authentication selection (`AuthDialog`, `useAuthCommand`), and how it manages external service authentication via the Model Context Protocol (MCP). It explains the primary authentication methods, the internal logic for detecting and configuring them, and the data flow between user credentials and the content generation pipeline.

For information about policy enforcement and security controls, see [Security and Approval System (5.5)](). For general configuration, see [Basic Configuration (2.3)]().

Sources:
- [packages/core/src/core/contentGenerator.ts:39-61]()
- [packages/cli/src/ui/auth/AuthDialog.tsx:37-79]()

## Authentication Methods Overview

Gemini CLI supports several authentication methods defined by the `AuthType` enum [packages/core/src/core/contentGenerator.ts:63-70]().

| Method | `AuthType` | Primary Use Case | Credential Source |
| :--- | :--- | :--- | :--- |
| **Login with Google** | `oauth-personal` | Individual developers, Code Assist licenses | Interactive OAuth 2.0 browser flow / `OAuthCredentialStorage` |
| **Gemini API Key** | `gemini-api-key` | Developers using AI Studio keys | `GEMINI_API_KEY` env or `loadApiKey()` |
| **Vertex AI** | `vertex-ai` | Enterprise workloads on Google Cloud | ADC or `GOOGLE_API_KEY` |
| **Compute ADC** | `compute-default-credentials` | Cloud Shell, GCE, or local ADC | Metadata server / `gcloud auth application-default login` |
| **Gateway** | `gateway` | Proxied or managed access | Placeholder key or custom headers |

Sources:
- [packages/core/src/core/contentGenerator.ts:63-70]()
- [packages/core/src/core/contentGenerator.ts:141-208]()
- [packages/cli/src/ui/auth/AuthDialog.tsx:47-78]()

## Authentication Flow and Detection

The CLI automatically detects the best authentication type based on environment variables using `getAuthTypeFromEnv()` [packages/core/src/core/contentGenerator.ts:80-100](). During initialization, the `validateAuthMethod` function ensures that the selected method is properly configured before the session begins [packages/cli/src/config/auth.ts:10-49]().

### Natural Language to Code Entity Space: Authentication Logic

The following diagram maps high-level authentication concepts to the specific code entities that implement them.

Title: "Authentication Logic Mapping"
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        UserAuth["User Authentication"]
        EnvDetect["Environment Detection"]
        OAuthFlow["Interactive Login"]
        CredentialPersist["Secure Credential Storage"]
        UISelection["Interactive Auth Dialog"]
    end

    subgraph "Code-Entity-Space"
        AuthType["AuthType"]
        GetAuthEnv["getAuthTypeFromEnv"]
        InitOauth["initOauthClient"]
        OAuthCredStorage["OAuthCredentialStorage"]
        AuthDialog["AuthDialog"]
        UseAuthCmd["useAuthCommand"]
        ValidateAuth["validateAuthMethod"]
    end

    UserAuth --- AuthType
    EnvDetect --- GetAuthEnv
    OAuthFlow --- InitOauth
    CredentialPersist --- OAuthCredStorage
    UISelection --- AuthDialog
    UISelection --- UseAuthCmd
    UserAuth --- ValidateAuth

    [packages/core/src/core/contentGenerator.ts:63-70] --- AuthType
    [packages/core/src/core/contentGenerator.ts:80-100] --- GetAuthEnv
    [packages/core/src/code_assist/oauth2.ts:129-231] --- InitOauth
    [packages/core/src/code_assist/oauth-credential-storage.ts:19-92] --- OAuthCredStorage
    [packages/cli/src/ui/auth/AuthDialog.tsx:37-79] --- AuthDialog
    [packages/cli/src/ui/auth/useAuth.ts:43-190] --- UseAuthCmd
    [packages/cli/src/config/auth.ts:10-49] --- ValidateAuth
```

Sources:
- [packages/core/src/core/contentGenerator.ts:63-100]()
- [packages/core/src/code_assist/oauth2.ts:129-231]()
- [packages/core/src/code_assist/oauth-credential-storage.ts:19-92]()
- [packages/cli/src/ui/auth/AuthDialog.tsx:37-79]()
- [packages/cli/src/ui/auth/useAuth.ts:43-190]()
- [packages/cli/src/config/auth.ts:10-49]()

## Authentication Implementation Details

### OAuth 2.0 Flow and Credential Storage

The OAuth flow is managed in `packages/core/src/code_assist/oauth2.ts`. It uses a specific Client ID and Secret for the "installed application" flow [packages/core/src/code_assist/oauth2.ts:76-85]().

1. **Client Initialization**: `initOauthClient` checks for cached credentials or encrypted storage via `OAuthCredentialStorage` [packages/core/src/code_assist/oauth2.ts:129-171]().
2. **Interactive Login**: If no valid credentials exist, the CLI initiates authentication via browser flow [packages/core/src/code_assist/oauth2.ts:129-200]().
3. **Credential Storage**: `OAuthCredentialStorage` uses `HybridTokenStorage` to securely persist credentials in the system keychain (`KEYCHAIN_SERVICE_NAME = 'gemini-cli-oauth'`) with automatic fallback and migration from legacy file storage (`.gemini/oauth.json`) [packages/core/src/code_assist/oauth-credential-storage.ts:16-156]().
4. **Token Management**: Upon receiving tokens, the client triggers `triggerPostAuthCallbacks` to notify the system of the new `JWTInput` [packages/core/src/code_assist/oauth2.ts:54-71]().

Sources:
- [packages/core/src/code_assist/oauth2.ts:54-92]()
- [packages/core/src/code_assist/oauth2.ts:129-200]()
- [packages/core/src/code_assist/oauth-credential-storage.ts:16-156]()

### Terminal UI and Validation Logic

When running in interactive mode, authentication state and dialog choices are managed via React components and hooks in the CLI package.

- **`AuthDialog`**: Renders the selection menu for authentication methods (`Sign in with Google`, `Use Gemini API Key`, `Vertex AI`, and conditional `Compute ADC` options when running in Cloud Shell or when `GEMINI_CLI_USE_COMPUTE_ADC` is enabled) [packages/cli/src/ui/auth/AuthDialog.tsx:47-79](). It respects enforced settings via `settings.merged.security.auth.enforcedType` [packages/cli/src/ui/auth/AuthDialog.tsx:81-85]().
- **`useAuthCommand`**: A React hook managing `AuthState` transitions (`Unauthenticated`, `Authenticated`, `AwaitingApiKeyInput`, `Updating`), loading API keys, validating auth methods, and invoking `config.refreshAuth(authType)` [packages/cli/src/ui/auth/useAuth.ts:43-190]().
- **`validateAuthMethod`**: Validates whether required environment variables or keys are present for `USE_GEMINI` (`GEMINI_API_KEY`) and `USE_VERTEX_AI` (`GOOGLE_CLOUD_PROJECT` & `GOOGLE_CLOUD_LOCATION`, or `GOOGLE_API_KEY`) [packages/cli/src/config/auth.ts:10-49]().

Sources:
- [packages/cli/src/ui/auth/AuthDialog.tsx:37-179]()
- [packages/cli/src/ui/auth/useAuth.ts:43-190]()
- [packages/cli/src/config/auth.ts:10-49]()

### Code Assist and User Setup

For `LOGIN_WITH_GOOGLE` and `COMPUTE_ADC`, the CLI performs an additional setup step via `setupUser()` [packages/core/src/code_assist/setup.ts:124-148]().

- **Tier Detection**: It calls `loadCodeAssist` on the `CodeAssistServer` to determine if the user is on a `FREE`, `STANDARD`, or other tier [packages/core/src/code_assist/setup.ts:177-183]().
- **Project Validation**: If the account requires a Google Cloud Project but none is found in environment variables (`GOOGLE_CLOUD_PROJECT`), it throws a `ProjectIdRequiredError` [packages/core/src/code_assist/setup.ts:30-37](). It also validates that project IDs are not purely numeric [packages/core/src/code_assist/setup.ts:134-136]().
- **Caching**: User setup results are cached in a `weakmap` keyed by the `AuthClient` to avoid redundant network calls [packages/core/src/code_assist/setup.ts:81-86]().

Sources:
- [packages/core/src/code_assist/setup.ts:30-46]()
- [packages/core/src/code_assist/setup.ts:81-148]()
- [packages/core/src/code_assist/setup.ts:177-183]()

### Data Flow: Credential Retrieval and Storage

This diagram shows how credentials flow from various sources into the content generator and storage systems.

Title: "Credential Retrieval Data Flow"
```mermaid
graph LR
    subgraph "Sources"
        Env["EnvVars"]
        Cache["OAuthCredentialStorage"]
        ADC["MetadataServer"]
    end

    subgraph "Processing"
        ConfigGen["createContentGeneratorConfig"]
        CreateGen["createContentGenerator"]
    end

    subgraph "Implementation"
        CAServer["CodeAssistServer"]
        GenAI["GoogleGenAI"]
    end

    Env --> ConfigGen
    Cache --> ConfigGen
    ADC --> ConfigGen
    ConfigGen --> CreateGen
    CreateGen --> CAServer
    CreateGen --> GenAI

    [packages/core/src/core/contentGenerator.ts:141-208] --- ConfigGen
    [packages/core/src/core/contentGenerator.ts:210-260] --- CreateGen
    [packages/core/src/code_assist/oauth-credential-storage.ts:27-59] --- Cache
```

Sources:
- [packages/core/src/core/contentGenerator.ts:141-260]()
- [packages/core/src/code_assist/oauth2.ts:169-231]()
- [packages/core/src/code_assist/oauth-credential-storage.ts:27-59]()

## Environment Variables Reference

The authentication system prioritizes variables in the following order during the detection phase [packages/core/src/core/contentGenerator.ts:80-100](). Additionally, the UI and validation layers rely on specific configuration environment variables:

| Variable | Purpose | Method |
| :--- | :--- | :--- |
| `GOOGLE_GENAI_USE_GCA` | Forces use of Google Code Assist (OAuth) | `oauth-personal` |
| `GOOGLE_GENAI_USE_VERTEXAI` | Forces use of Vertex AI | `vertex-ai` |
| `GEMINI_API_KEY` | API Key for Google AI Studio | `gemini-api-key` |
| `GOOGLE_CLOUD_PROJECT` | Project ID for Vertex AI or Code Assist | Vertex / OAuth |
| `GOOGLE_CLOUD_LOCATION` | Regional endpoint for Vertex AI | Vertex AI |
| `GOOGLE_API_KEY` | Alternative key for Vertex AI Express mode | Vertex AI |
| `CLOUD_SHELL` | Detects Cloud Shell environment | `compute-default-credentials` |
| `GEMINI_CLI_USE_COMPUTE_ADC` | Force use of Application Default Credentials | `compute-default-credentials` |
| `GEMINI_DEFAULT_AUTH_TYPE` | Sets the default selected auth type in UI | UI Dialog |
| `FORCE_ENCRYPTED_FILE_ENV_VAR` | Forces file-based encryption for credential stores | Storage |

Sources:
- [packages/core/src/core/contentGenerator.ts:80-100]()
- [packages/core/src/core/contentGenerator.ts:174-182]()
- [packages/cli/src/ui/auth/AuthDialog.tsx:52-88]()

## Billing and Credits

When using `CodeAssistServer` (Google Login), the system tracks AI credit consumption [packages/core/src/code_assist/server.ts:93-116]().

- **Credit Types**: Currently supports `GOOGLE_ONE_AI` credits (`G1_CREDIT_TYPE`) [packages/core/src/code_assist/server.ts:45]().
- **Overage Handling**: The system checks `shouldAutoUseCredits` based on user settings before enabling credit-based requests [packages/core/src/code_assist/server.ts:99-106]().
- **Telemetry**: Consumed and remaining credits are reported in the `generateContentStream` response and logged via `logBillingEvent` [packages/core/src/code_assist/server.ts:163-194]().

Sources:
- [packages/core/src/code_assist/server.ts:45-49]()
- [packages/core/src/code_assist/server.ts:93-196]()
- [packages/core/src/code_assist/types.ts:46-56]()

## MCP Authentication and Token Storage

Authentication for Model Context Protocol (MCP) servers and auxiliary protocols (such as A2A) is managed via `MCPOAuthTokenStorage` [packages/core/src/mcp/oauth-token-storage.ts:28-40]().

1. **Storage Selection**: `MCPOAuthTokenStorage` delegates to `HybridTokenStorage` when encryption is enforced via `FORCE_ENCRYPTED_FILE_ENV_VAR`, or falls back to JSON file storage with restricted file permissions (`0o600`) at the path returned by `Storage.getMcpOAuthTokensPath()` [packages/core/src/mcp/oauth-token-storage.ts:30-49]() [packages/core/src/mcp/oauth-token-storage.ts:103-118]().
2. **Credential Lifecycle**: Provides robust methods (`saveToken`, `getCredentials`, `deleteCredentials`, `getAllCredentials`) to manage tokens per MCP server instance [packages/core/src/mcp/oauth-token-storage.ts:64-217]().

Sources:
- [packages/core/src/mcp/oauth-token-storage.ts:28-118]()
- [packages/core/src/mcp/oauth-token-storage.ts:138-217]()

---

# Page: Basic Configuration

# Basic Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/settings.md](docs/cli/settings.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [packages/cli/src/config/config.test.ts](packages/cli/src/config/config.test.ts)
- [packages/cli/src/config/config.ts](packages/cli/src/config/config.ts)
- [packages/cli/src/config/settings.test.ts](packages/cli/src/config/settings.test.ts)
- [packages/cli/src/config/settings.ts](packages/cli/src/config/settings.ts)
- [packages/cli/src/config/settingsSchema.test.ts](packages/cli/src/config/settingsSchema.test.ts)
- [packages/cli/src/config/settingsSchema.ts](packages/cli/src/config/settingsSchema.ts)
- [packages/cli/src/gemini.test.tsx](packages/cli/src/gemini.test.tsx)
- [packages/cli/src/gemini.tsx](packages/cli/src/gemini.tsx)
- [packages/cli/src/ui/App.test.tsx](packages/cli/src/ui/App.test.tsx)
- [packages/cli/src/ui/App.tsx](packages/cli/src/ui/App.tsx)
- [packages/cli/src/ui/commands/directoryCommand.test.tsx](packages/cli/src/ui/commands/directoryCommand.test.tsx)
- [packages/cli/src/ui/commands/directoryCommand.tsx](packages/cli/src/ui/commands/directoryCommand.tsx)
- [packages/cli/src/ui/commands/memoryCommand.test.ts](packages/cli/src/ui/commands/memoryCommand.test.ts)
- [packages/cli/src/ui/commands/memoryCommand.ts](packages/cli/src/ui/commands/memoryCommand.ts)
- [packages/cli/src/ui/components/MultiFolderTrustDialog.test.tsx](packages/cli/src/ui/components/MultiFolderTrustDialog.test.tsx)
- [packages/cli/src/ui/components/MultiFolderTrustDialog.tsx](packages/cli/src/ui/components/MultiFolderTrustDialog.tsx)
- [packages/cli/src/ui/components/PermissionsModifyTrustDialog.test.tsx](packages/cli/src/ui/components/PermissionsModifyTrustDialog.test.tsx)
- [packages/cli/src/ui/components/PermissionsModifyTrustDialog.tsx](packages/cli/src/ui/components/PermissionsModifyTrustDialog.tsx)
- [packages/cli/src/ui/hooks/useIncludeDirsTrust.test.tsx](packages/cli/src/ui/hooks/useIncludeDirsTrust.test.tsx)
- [packages/cli/src/ui/hooks/useIncludeDirsTrust.tsx](packages/cli/src/ui/hooks/useIncludeDirsTrust.tsx)
- [packages/cli/src/ui/hooks/usePermissionsModifyTrust.test.ts](packages/cli/src/ui/hooks/usePermissionsModifyTrust.test.ts)
- [packages/cli/src/ui/hooks/usePermissionsModifyTrust.ts](packages/cli/src/ui/hooks/usePermissionsModifyTrust.ts)
- [packages/cli/src/ui/utils/directoryUtils.ts](packages/cli/src/ui/utils/directoryUtils.ts)
- [packages/core/src/config/config.test.ts](packages/core/src/config/config.test.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/utils/memoryDiscovery.test.ts](packages/core/src/utils/memoryDiscovery.test.ts)
- [packages/core/src/utils/memoryDiscovery.ts](packages/core/src/utils/memoryDiscovery.ts)
- [schemas/settings.schema.json](schemas/settings.schema.json)

</details>



This page covers the fundamental configuration architecture of the Gemini CLI, detailing directory layouts, `settings.json` schemas, hierarchical merging strategies, `GEMINI.md` context files, and the `Config` class implementation [packages/core/src/config/config.ts:1-50](), [packages/cli/src/config/settings.ts:54-58](). For authentication setup, see [2.2 Authentication](). For advanced settings and policy controls, see [5.5 Security and Approval System]().

Sources: [packages/core/src/config/config.ts:1-50](), [packages/cli/src/config/settings.ts:54-58]()

## Directory Structure

### Project-Level `.gemini/` Directory

Each project workspace can contain a `.gemini/` directory at its root, housing project-scoped configuration, states, and custom definitions.

```
your-project/
├── .gemini/
│   ├── settings.json          # Workspace settings (LoadedSettings)
│   ├── GEMINI.md              # Workspace context / memory
│   ├── commands/              # Custom slash commands
│   ├── extensions/            # Project-specific extensions
│   ├── policies/              # Workspace security policies
│   └── storage/               # Local session data & checkpoints
└── src/
```

Sources: [packages/cli/src/config/settings.ts:15-15](), [packages/core/src/config/config.ts:139-139](), [packages/cli/src/config/config.test.ts:98-102]()

### Global and System Configuration Paths

Global user-level configurations are resolved via `Storage.getGlobalSettingsPath()` [packages/cli/src/config/settings.ts:82-83](). System-wide administrator overrides are located using platform-specific paths resolved through `getSystemSettingsPath()` and `getSystemDefaultsPath()` [packages/cli/src/config/settings.ts:106-127]().

| Scope | Path Resolution Function / Location | Purpose |
|-------||---------|
| **User Settings** | `USER_SETTINGS_PATH` (`~/.gemini/settings.json`) [packages/cli/src/config/settings.ts:82-83]() | Global user preferences across all sessions. |
| **System Settings** | `getSystemSettingsPath()` [packages/cli/src/config/settings.ts:106-117]() | System-wide administrator overrides enforcing mandatory constraints. |
| **System Defaults** | `getSystemDefaultsPath()` [packages/cli/src/config/settings.ts:119-127]() | Base fallback defaults installed with the application package. |

Sources: [packages/cli/src/config/settings.ts:82-83](), [packages/cli/src/config/settings.ts:106-127]()

## Settings Files and Precedence

### Settings Precedence and Loading Flow

Configuration layers are evaluated and merged in strict precedence order, where higher layers override lower layers [docs/reference/configuration.md:7-22](). The orchestration function `loadSettings()` loads each file, applies environment variable expansion via `resolveEnvVarsInObject()` [packages/cli/src/config/settings.ts:51-51](), validates schemas via `validateSettings()` [packages/cli/src/config/settings.ts:55-55](), and merges layers using `customDeepMerge()` [packages/cli/src/config/settings.ts:52-52]().

Title: "Settings Loading and Code Entity Flow"
```mermaid
graph TB
    subgraph "Natural Language Space"
        SchemaLayer["Schema Defaults"]
        SystemDefaultLayer["System Defaults File"]
        UserLayer["User Settings File ~/.gemini/settings.json"]
        WorkspaceLayer["Workspace Settings File .gemini/settings.json"]
        SystemOverrideLayer["System Settings File /etc/gemini-cli/"]
        RemoteAdminLayer["Remote Admin Controls"]
    end

    subgraph "Code Entity Space"
        DefaultGen["getDefaultsFromSchema() [settingsSchema.ts]"]
        LoadSysDef["loadSettingsFile(getSystemDefaultsPath) [settings.ts]"]
        LoadUser["loadSettingsFile(USER_SETTINGS_PATH) [settings.ts]"]
        LoadWorkspace["loadSettingsFile(workspacePath) [settings.ts]"]
        LoadSysSet["loadSettingsFile(getSystemSettingsPath) [settings.ts]"]
        TrustCheck["isWorkspaceTrusted() [trustedFolders.ts]"]
        Validator["validateSettings() [settings-validation.ts]"]
        Merger["customDeepMerge() [deepMerge.ts]"]
        Result["LoadedSettings / MergedSettings [settings.ts]"]
    end

    SchemaLayer --> DefaultGen
    SystemDefaultLayer --> LoadSysDef
    UserLayer --> LoadUser
    WorkspaceLayer --> TrustCheck
    SystemOverrideLayer --> LoadSysSet

    TrustCheck -->|Trusted| LoadWorkspace
    TrustCheck -->|Untrusted| SkipWorkspace["Ignore Workspace Settings"]

    DefaultGen --> Merger
    LoadSysDef --> Merger
    LoadUser --> Merger
    LoadWorkspace --> Merger
    LoadSysSet --> Merger

    Merger --> Validator
    Validator --> Result
    RemoteAdminLayer -.->|"Overrides admin.* fields"| Result
```

Sources: [packages/cli/src/config/settings.ts:51-58](), [packages/cli/src/config/settings.ts:82-83](), [packages/cli/src/config/settings.ts:106-127](), [docs/reference/configuration.md:7-22]()

### Merge Strategies

When custom properties are combined across layers, `getMergeStrategyForPath()` looks up the configured `MergeStrategy` defined in `settingsSchema.ts` [packages/cli/src/config/settings.ts:59-80](), [packages/cli/src/config/settingsSchema.ts:90-99]().

| Merge Strategy | Implementation Behavior | Applicable Schema Settings |
|----------------|-------------------------|----------------------------|
| `REPLACE` | Overwrites the previous value entirely [packages/cli/src/config/settingsSchema.ts:91-92](). | `general.vimMode`, primitives [packages/cli/src/config/settingsSchema.ts:91-92]() |
| `CONCAT` | Appends arrays sequentially [packages/cli/src/config/settingsSchema.ts:93-94](). | Legacy list definitions [packages/cli/src/config/settingsSchema.ts:93-94]() |
| `UNION` | Merges arrays while filtering for unique items [packages/cli/src/config/settingsSchema.ts:95-96](). | `policyPaths`, `adminPolicyPaths` [packages/cli/src/config/settingsSchema.ts:95-96]() |
| `SHALLOW_MERGE` | Performs a shallow object merge at the top level [packages/cli/src/config/settingsSchema.ts:97-98](). | `mcpServers` [packages/cli/src/config/settingsSchema.ts:97-98]() |

Sources: [packages/cli/src/config/settings.ts:59-80](), [packages/cli/src/config/settingsSchema.ts:90-99]()

## Config Class Architecture

### Core Components and Registries

The `Config` class [packages/core/src/config/config.ts:1-50]() acts as the core service locator and container for runtime services, policy engines, and execution registries.

Title: "Runtime Configuration Mapping to Code Entities"
```mermaid
graph TB
    subgraph "Natural Language Space"
        ClientRuntime["Gemini CLI Runtime Environment"]
        ToolManagement["Tool Registration & Discovery"]
        PromptSystem["System Prompt Management"]
        SecurityPolicy["Policy & Approval Enforcement"]
    end

    subgraph "Code Entity Space"
        ConfigContainer["Config Class [config.ts]"]
        ToolReg["ToolRegistry [tool-registry.ts]"]
        PromptReg["PromptRegistry [prompt-registry.ts]"]
        ResReg["ResourceRegistry [resource-registry.ts]"]
        PolicyEng["PolicyEngine [policy-engine.ts]"]
        StorageSvc["Storage [storage.ts]"]
        ClientGen["GeminiClient [client.ts]"]
    end

    ClientRuntime --> ConfigContainer
    ToolManagement --> ToolReg
    PromptSystem --> PromptReg
    SecurityPolicy --> PolicyEng

    ConfigContainer --> ToolReg
    ConfigContainer --> PromptReg
    ConfigContainer --> ResReg
    ConfigContainer --> PolicyEng
    ConfigContainer --> StorageSvc
    ToolReg --> ClientGen
```

Sources: [packages/core/src/config/config.ts:1-50](), [packages/core/src/config/config.ts:29-31](), [packages/core/src/config/config.ts:155-160]()

## Context Files (`GEMINI.md`)

`GEMINI.md` files establish persistent user and project-level guidelines injected into system prompts. They are discovered dynamically across parent directory trees and compiled into hierarchical memory structures.

| Location | Discovery Mechanism | Scope |
|----------|---------------------|-------|
| `~/.gemini/GEMINI.md` | `memoryDiscovery.ts` [packages/core/src/utils/memoryDiscovery.ts:1-50]() | Global User Context |
| `project/.gemini/GEMINI.md` | `MemoryContextManager` [packages/core/src/config/config.ts:142-142]() | Workspace-specific Context |

Sources: [packages/core/src/config/config.ts:44-51](), [packages/core/src/config/config.ts:142-142](), [packages/core/src/utils/memoryDiscovery.ts:1-50]()

## Environment Variables

Environment variables supply overrides and expansion values for configuration settings:
- `GEMINI_MODEL`: Overrides the default selected model [packages/cli/src/config/config.test.ts:174-174]().
- `GEMINI_API_KEY`: Supplies direct API authentication credentials [packages/cli/src/config/settings.ts:92-92]().
- `GEMINI_CLI_SYSTEM_SETTINGS_PATH`: Custom path override for system-wide configuration files [packages/cli/src/config/settings.ts:107-109]().

String values within `settings.json` support template interpolation (e.g., `$VAR_NAME`, `${VAR_NAME}`, or `${VAR_NAME:-DEFAULT_VALUE}`) resolved via `resolveEnvVarsInObject()` [packages/cli/src/config/settings.ts:51-51](), while untrusted environment inputs are sanitized using `sanitizeEnvVar()` [packages/cli/src/config/settings.ts:102-104]().

Sources: [packages/cli/src/config/settings.ts:51-51](), [packages/cli/src/config/settings.ts:92-92](), [packages/cli/src/config/settings.ts:102-109](), [packages/cli/src/config/config.test.ts:174-174]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/commands.md](docs/reference/commands.md)
- [packages/cli/src/ui/commands/statsCommand.test.ts](packages/cli/src/ui/commands/statsCommand.test.ts)
- [packages/cli/src/ui/commands/statsCommand.ts](packages/cli/src/ui/commands/statsCommand.ts)
- [packages/cli/src/ui/components/HeatmapComponent.test.tsx](packages/cli/src/ui/components/HeatmapComponent.test.tsx)
- [packages/cli/src/ui/components/HeatmapComponent.tsx](packages/cli/src/ui/components/HeatmapComponent.tsx)
- [packages/cli/src/ui/components/__snapshots__/HeatmapComponent--HeatmapComponent-renders-28-week-grid-weekday-labels-month-headers-legend-and-streak-summary.snap.svg](packages/cli/src/ui/components/__snapshots__/HeatmapComponent--HeatmapComponent-renders-28-week-grid-weekday-labels-month-headers-legend-and-streak-summary.snap.svg)
- [packages/cli/src/ui/components/__snapshots__/HeatmapComponent--HeatmapComponent-renders-detailed-day-breakdown-with-token-split-activity-and-per-model-usage.snap.svg](packages/cli/src/ui/components/__snapshots__/HeatmapComponent--HeatmapComponent-renders-detailed-day-breakdown-with-token-split-activity-and-per-model-usage.snap.svg)
- [packages/cli/src/ui/components/__snapshots__/HeatmapComponent.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/HeatmapComponent.test.tsx.snap)

</details>



This section provides a comprehensive, high-level guide to using the Gemini CLI for daily software engineering tasks. As a parent page, it summarizes core user-facing interaction modes and subsystems, linking directly to child pages for deep technical dives into specific features.

| Section | Topic |
|---|---|
| 3.1 | [Interactive Mode and Basic Usage](#3.1) |
| 3.2 | [Slash Commands](#3.2) |
| 3.3 | [At Commands and File References](#3.3) |
| 3.4 | [Built-in Tools](#3.4) |
| 3.5 | [Shell Mode and Command Execution](#3.5) |
| 3.6 | [Sandbox Environments](#3.6) |
| 3.7 | [MCP Server Integration](#3.7) |
| 3.8 | [Non-Interactive Mode](#3.8) |
| 3.9 | [Session Management](#3.9) |
| 3.10 | [IDE Integration](#3.10) |
| 3.11 | [Agent Skills and Sub-agents](#3.11) |

For installation and setup, see [Getting Started](#2). For internal architecture, see [Core Systems](#4).

---

## Interaction Modes and Input Routing Overview

The CLI entry point initializes the application environment via `AppContainer.tsx` and routes inputs based on prefixes (`/`, `@`, `!`) or raw natural language through the `Composer` component.

Diagram: "Input Routing from Natural Language and Special Prefixes to Core Code Entities"
```mermaid
graph TB
    Binary["gemini binary"] --> AppCont["AppContainer.tsx"]
    Binary --> NonInteractive["nonInteractiveCli.ts"]

    subgraph "Interactive Input Handlers"
    AppCont --> NLPrompt["Natural Language Prompt"]
    AppCont --> SlashCmd["Slash Command /"]
    AppCont --> AtCmd["At Command @"]
    AppCont --> ShellExec["Shell Execution !"]
    end

    NLPrompt --> AgentStream["useAgentStream"]
    SlashCmd --> SlashProcessor["useSlashCommandProcessor"]
    AtCmd --> AtProcessor["atCommandProcessor"]
    ShellExec --> ShellService["ShellExecutionService"]

    NonInteractive --> NonIntExec["executeNonInteractive"]
    NonIntExec --> OutputFormat["Text/JSON/Stream-JSON Output"]
```
Sources: [packages/cli/src/ui/AppContainer.tsx:121-124](), [packages/cli/src/ui/components/Composer.tsx:144-176]()

---

Diagram: "Runtime Feature and Analytics Mapping from User Requests to Code Entities"
```mermaid
graph TB
    UserReq["User Request Space"] --> StatsSlash["/stats Command"]
    UserReq --> HeatmapFeature["/stats heatmap"]
    UserReq --> CheckpointFeature["/chat or /resume"]

    subgraph "Code Entity Space"
    StatsSlash --> StatsAction["statsCommand.ts action()"]
    HeatmapFeature --> HeatmapComp["HeatmapComponent.tsx"]
    HeatmapFeature --> UsageAgg["aggregateUsageFromRecordings()"]
    CheckpointFeature --> SessionMgr["storage.getProjectTempDir()"]
    end

    StatsAction --> UIState["HistoryItemStats"]
    HeatmapComp --> RenderEngine["renderWithProviders()"]
    UsageAgg --> JsonlReader["Local .jsonl Chat Recordings"]
```
Sources: [packages/cli/src/ui/commands/statsCommand.ts:133-148](), [packages/cli/src/ui/components/HeatmapComponent.tsx:242-253]()

---

## 3.1. Interactive Mode and Basic Usage

The interactive REPL interface is built using `ink` and managed primarily by `AppContainer.tsx` and `Composer.tsx`. It provides real-time streaming of model thoughts, tool calls, and text responses alongside rich terminal keyboard shortcuts (`Ctrl+C`, `Ctrl+L`, etc.).

For details on the interactive REPL interface, basic prompting, keyboard shortcuts, and the streaming response experience, see [Interactive Mode and Basic Usage](#3.1).

Sources: [packages/cli/src/ui/AppContainer.tsx:97-131](), [packages/cli/src/ui/components/Composer.tsx:94-181]()

---

## 3.2. Slash Commands

Slash commands provide meta-level control over the CLI runtime, session state, and configuration. Built-in commands like `/chat`, `/clear`, `/stats`, and `/bug` are handled by `useSlashCommandProcessor` and specialized command modules like `statsCommand.ts`, while custom commands are loaded dynamically from `.toml` configuration files.

For details on built-in slash commands (`/help`, `/chat`, `/bug`, `/stats`, etc.), custom command creation, and the command loading system, see [Slash Commands](#3.2).

Sources: [docs/reference/commands.md:7-127](), [packages/cli/src/ui/commands/statsCommand.ts:133-148]()

---

## 3.3. At Commands and File References

At commands (`@file`) allow users to seamlessly inject file context, directory listings, or resources directly into prompts using `atCommandProcessor`. Additionally, specialized subagents can be forced using `@agent_name` prefixes.

For details on `@file` syntax for including files in prompts, `@{}` placeholders in custom commands, and resource references, see [At Commands and File References](#3.3).

Sources: [packages/cli/src/ui/AppContainer.tsx:44-44](), [docs/core/subagents.md:38-50]()

---

## 3.4. Built-in Tools

The core engine equips the agent with a standard library of tools, including file system operations, web search grounding, web fetch utilities, memory storage, and task tracking (todos). The model is steered to execute surgical edits and file manipulations reliably.

For details on core tools (file system operations, web search, web fetch, memory, todos, topic tracking) and how the model uses them, see [Built-in Tools](#3.4).

Sources: [docs/core/index.md:22-42](), [docs/index.md:27-47]()

---

## 3.5. Shell Mode and Command Execution

Users can execute system commands directly within the CLI via one-shot prefix (`!command`) or by entering an interactive shell mode backed by `ShellExecutionService`, complete with background processes and PTY support.

For details on shell mode activation, shell command execution (`run_shell_command` tool), background processes, and PTY support, see [Shell Mode and Command Execution](#3.5).

Sources: [packages/cli/src/ui/AppContainer.tsx:67-67](), [docs/core/index.md:49-52]()

---

## 3.6. Sandbox Environments

To secure tool execution against untrusted project code, Gemini CLI supports isolated sandbox environments including Docker, Podman, macOS Seatbelt profiles, and platform-specific sandbox managers.

For details on sandbox execution modes (Docker, Podman, macOS sandbox profiles, Windows/Linux sandbox managers) for secure tool execution and their configuration, see [Sandbox Environments](#3.6).

Sources: [docs/changelogs/preview.md:19-20](), [docs/changelogs/index.md:41-44]()

---

## 3.7. MCP Server Integration

Gemini CLI integrates with Model Context Protocol (MCP) servers to extend CLI capabilities with custom tools, external resources, and remote agents, governed by SSRF mitigations and restricted-mode filtering.

For details on configuring and using MCP servers to extend CLI capabilities with custom tools and resources, see [MCP Server Integration](#3.7).

Sources: [docs/changelogs/latest.md:14-21](), [docs/sidebar.json:153-159]()

---

## 3.8. Non-Interactive Mode

Headless execution via the `-p` (prompt) flag allows scripting and CI/CD integration. `nonInteractiveCli.ts` processes inputs and outputs structured formats including text, JSON, and stream-JSON.

For details on headless/scripting mode with `-p` flag, output formats (text, json, stream-json), and CI/CD integration, see [Non-Interactive Mode](#3.8).

Sources: [packages/cli/src/ui/AppContainer.tsx:121-124](), [docs/sidebar.json:127-127]()

---

## 3.9. Session Management

Gemini CLI automatically tracks conversation state, providing session persistence, automatic checkpointing before modifications, manual tagged saves via `/resume` (`/chat`), conversation rewinding, token usage heatmaps via `HeatmapComponent`, and AI-generated session summaries.

For details on session persistence, checkpointing, resumption, the rewind feature, and AI-generated session summaries, see [Session Management](#3.9).

Sources: [docs/reference/commands.md:52-101](), [packages/cli/src/ui/commands/statsCommand.ts:90-131]()

---

## 3.10. IDE Integration

The CLI connects directly with development environments through the VS Code extension, Agent Client Protocol (ACP) mode, context injection, and built-in diff editor functionality.

For details on the VS Code extension, ACP (Agent Client Protocol) mode, IDE context injection, diff editor functionality, and JetBrains/Zed integration, see [IDE Integration](#3.10).

Sources: [docs/sidebar.json:142-151](), [docs/index.md:60-61]()

---

## 3.11. Agent Skills and Sub-agents

Complex engineering workflows can be delegated to specialized subagents (`codebase_investigator`, `generalist`, `browser_agent`, `cli_help`) or extended via reusable agent skills that package domain-specific instructions and tool configurations.

For details on specialized agent skills, sub-agent delegation, the generalist agent, and remote agent connections, see [Agent Skills and Sub-agents](#3.11).

Sources: [docs/core/subagents.md:3-172](), [docs/sidebar.json:99-120]()

---

# Page: Interactive Mode and Basic Usage

# Interactive Mode and Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/keyboard-shortcuts.md](docs/reference/keyboard-shortcuts.md)
- [packages/cli/src/ui/components/InputPrompt.test.tsx](packages/cli/src/ui/components/InputPrompt.test.tsx)
- [packages/cli/src/ui/components/InputPrompt.tsx](packages/cli/src/ui/components/InputPrompt.tsx)
- [packages/cli/src/ui/components/__snapshots__/InputPrompt.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/InputPrompt.test.tsx.snap)
- [packages/cli/src/ui/components/shared/text-buffer.test.ts](packages/cli/src/ui/components/shared/text-buffer.test.ts)
- [packages/cli/src/ui/components/shared/text-buffer.ts](packages/cli/src/ui/components/shared/text-buffer.ts)
- [packages/cli/src/ui/components/shared/vim-buffer-actions.test.ts](packages/cli/src/ui/components/shared/vim-buffer-actions.test.ts)
- [packages/cli/src/ui/components/shared/vim-buffer-actions.ts](packages/cli/src/ui/components/shared/vim-buffer-actions.ts)
- [packages/cli/src/ui/hooks/useKeyMatchers.tsx](packages/cli/src/ui/hooks/useKeyMatchers.tsx)
- [packages/cli/src/ui/hooks/vim-passthrough.test.tsx](packages/cli/src/ui/hooks/vim-passthrough.test.tsx)
- [packages/cli/src/ui/hooks/vim.test.tsx](packages/cli/src/ui/hooks/vim.test.tsx)
- [packages/cli/src/ui/hooks/vim.ts](packages/cli/src/ui/hooks/vim.ts)
- [packages/cli/src/ui/key/keyBindings.test.ts](packages/cli/src/ui/key/keyBindings.test.ts)
- [packages/cli/src/ui/key/keyBindings.ts](packages/cli/src/ui/key/keyBindings.ts)
- [packages/cli/src/ui/key/keyMatchers.test.ts](packages/cli/src/ui/key/keyMatchers.test.ts)
- [packages/cli/src/ui/key/keyMatchers.ts](packages/cli/src/ui/key/keyMatchers.ts)
- [packages/cli/src/ui/key/keybindingUtils.ts](packages/cli/src/ui/key/keybindingUtils.ts)
- [scripts/generate-keybindings-doc.ts](scripts/generate-keybindings-doc.ts)
- [scripts/tests/generate-keybindings-doc.test.ts](scripts/tests/generate-keybindings-doc.test.ts)

</details>



This page documents the technical implementation of the Gemini CLI interactive REPL (Read-Eval-Print Loop). It covers the React-based terminal UI architecture, the input processing pipeline, keyboard interaction mapping, Vim mode emulation, and the streaming response experience.

## Overview

Interactive mode is the primary interface for Gemini CLI, providing a terminal-based environment for multi-turn conversations, tool execution, and shell integration. The UI is built using **Ink**, a React-based renderer for the terminal, which manages the layout and state of the REPL [packages/cli/src/ui/components/InputPrompt.tsx:17-17](). The system supports complex interactions including Vim emulation, multi-line editing, large paste handling, and streaming model responses.

Sources: [packages/cli/src/ui/components/InputPrompt.tsx:17-35]()

## UI Architecture and Data Flow

The interactive interface is managed by a hierarchical provider system centered around container components and context providers. 

### Component Hierarchy

Title: "UI Component Hierarchy and Context Providers"
```mermaid
graph TD
    subgraph "Core UI Layer"
        AC["AppContainer"]
        Header["Header (Header.tsx)"]
        Composer["Composer"]
    end

    subgraph "Visual Layout"
        Prompt["InputPrompt (InputPrompt.tsx)"]
        Tips["Tips (Tips.tsx)"]
    end

    subgraph "State Management"
        TB["TextBuffer (text-buffer.ts)"]
        Vim["useVim (vim.ts)"]
    end

    AC --> Header
    AC --> Composer
    Composer --> Prompt
    Composer --> Tips
    Prompt --> TB
    Prompt --> Vim
```
Sources: [packages/cli/src/ui/components/InputPrompt.tsx:117-139](), [packages/cli/src/ui/components/Header.tsx:21-59](), [packages/cli/src/ui/components/Tips.tsx:16-41]()

## The Input Processing Pipeline

The `InputPrompt` component located in `packages/cli/src/ui/components/InputPrompt.tsx` manages the REPL's text entry pipeline. It coordinates closely with `TextBuffer` (`packages/cli/src/ui/components/shared/text-buffer.ts`) to maintain cursor positions, handle multi-line text, and manage editing history.

### Natural Language to Code Entity Mapping: Input Pipeline

Title: "Natural Language to Code Entity Mapping for Input Processing"
```mermaid
graph LR
    User["UserTerminalInput"] -->|"Raw Keypress / Paste"| IP["InputPrompt (InputPrompt.tsx)"]
    
    subgraph "Buffer_Management"
        IP -->|"State Mutation"| TB["TextBuffer (text-buffer.ts)"]
        TB -->|"Transformations"| LL["logicalToVisualMap"]
    end

    subgraph "Editing_Modes"
        IP -->|"Modal Editing"| Vim["useVim (vim.ts)"]
    end

    subgraph "Keybindings"
        IP -->|"Command Matchers"| KB["KeyBinding (keyBindings.ts)"]
    end
```
Sources: [packages/cli/src/ui/components/InputPrompt.tsx:117-192](), [packages/cli/src/ui/components/shared/text-buffer.ts:45-82](), [packages/cli/src/ui/key/keyBindings.ts:124-165]()

Key technical features of the input pipeline include:
- **Text Management**: `TextBuffer` manages lines, cursor rows/cols, undo/redo stacks, and selections [packages/cli/src/ui/components/shared/text-buffer.ts:60-82]().
- **Large Paste Detection & Expansion**: `isLargePaste` detects high-volume text inputs and collapses them into placeholders (e.g., `[Pasted Text: 6 lines]`) using `expandPastePlaceholders` to prevent UI lag [packages/cli/src/ui/components/InputPrompt.tsx:160-166](), [packages/cli/src/ui/components/shared/text-buffer.ts:45-53](). Users can toggle expansion using `tryTogglePasteExpansion` [packages/cli/src/ui/components/InputPrompt.tsx:173-192]().
- **Command Routing**: Input evaluation distinguishes between natural language prompts, slash commands, and background shell inputs.

Sources: [packages/cli/src/ui/components/InputPrompt.tsx:117-192](), [packages/cli/src/ui/components/shared/text-buffer.ts:45-82](), [packages/cli/src/ui/key/keyBindings.ts:124-165]()

## Keyboard Interaction and Shortcuts

Input handling relies on a robust keybinding definition class (`KeyBinding`) and enumeration (`Command`) defined in `packages/cli/src/ui/key/keyBindings.ts`. This system maps raw `stdin` sequences to logical commands across categories like cursor movement, text editing, scrolling, and history navigation.

### Summary of Default Keybindings

| Logical Command | Identifier (`Command` Enum) | Default Keybindings |
| :--- | :--- | :--- |
| Confirm Selection | `basic.confirm` | `Enter` [docs/reference/keyboard-shortcuts.md:13-13]() |
| Cancel / Dismiss | `basic.cancel` | `Esc`, `Ctrl+[` [docs/reference/keyboard-shortcuts.md:14-14]() |
| Cursor Start of Line | `cursor.home` | `Ctrl+A`, `Home` [docs/reference/keyboard-shortcuts.md:22-22]() |
| Cursor End of Line | `cursor.end` | `Ctrl+E`, `End` [docs/reference/keyboard-shortcuts.md:23-23]() |
| Delete Previous Word | `edit.deleteWordLeft` | `Ctrl+Backspace`, `Alt+Backspace`, `Ctrl+W` [docs/reference/keyboard-shortcuts.md:38-38]() |
| Undo Edit | `edit.undo` | `Ctrl+Z`, `Alt+Z`, `Cmd/Win+Z` [docs/reference/keyboard-shortcuts.md:42-42]() |

Sources: [packages/cli/src/ui/key/keyBindings.ts:17-119](), [docs/reference/keyboard-shortcuts.md:9-92]()

## Vim Emulation Mode

For users who prefer modal editing, the CLI features a comprehensive Vim emulation layer implemented via `useVim` (`packages/cli/src/ui/hooks/vim.ts`). 

### Natural Language Space to Code Entity Space: Vim Mode State Flow

Title: "Natural Language Space to Code Entity Space: Vim Mode State Flow"
```mermaid
graph TD
    subgraph "Vim_UI_Integration"
        IP["InputPrompt (InputPrompt.tsx)"] -->|"Delegates Key"| UV["useVim (vim.ts)"]
    end

    subgraph "Reducer_Core"
        UV -->|"Dispatches Action"| VR["vimReducer (vim.ts)"]
        VR -->|"State Transition"| VS["VimState (NORMAL / INSERT)"]
    end

    subgraph "Buffer_Actions"
        VS -->|"Executes Movement/Edit"| VBA["handleVimAction (vim-buffer-actions.ts)"]
        VBA -->|"Modifies"| TB["TextBuffer (text-buffer.ts)"]
    end
```
Sources: [packages/cli/src/ui/hooks/vim.ts:1-227](), [packages/cli/src/ui/components/shared/vim-buffer-actions.ts:1-50]()

- **Modes**: Supports `INSERT` and `NORMAL` modes, synchronizing state changes through `VimModeContext` [packages/cli/src/ui/hooks/vim.ts:187-198]().
- **Motions & Operators**: Implements character-level (`h`, `j`, `k`, `l`), word-level (`w`, `b`, `e`), and line-level navigation with numerical count prefixes (`getCurrentCount`) [packages/cli/src/ui/hooks/vim.ts:177-214]().
- **Operators**: Supports deletion (`d`), change (`c`), yank (`y`), and command repetition (`.`) [packages/cli/src/ui/hooks/vim.ts:25-74]().

Sources: [packages/cli/src/ui/hooks/vim.ts:1-227](), [packages/cli/src/ui/components/shared/vim-buffer-actions.ts:1-50]()

## Streaming Response Experience

The CLI provides a real-time streaming feedback loop where model output, thoughts, and tool execution requests are rendered immediately upon receipt. 

- **Header and Branding**: The `Header` component dynamically selects ASCII art (`longAsciiLogo`, `shortAsciiLogo`, or `tinyAsciiLogo`) based on terminal width provided by `useTerminalSize` [packages/cli/src/ui/components/Header.tsx:26-39]().
- **Getting Started Tips**: The `Tips` component (`packages/cli/src/ui/components/Tips.tsx`) inspects the workspace configuration using `config.getGeminiMdFileCount()` to provide relevant onboarding hints (such as creating `GEMINI.md` files) [packages/cli/src/ui/components/Tips.tsx:16-27]().

Sources: [packages/cli/src/ui/components/Header.tsx:21-43](), [packages/cli/src/ui/components/Tips.tsx:16-41]()

---

# Page: Slash Commands

# Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/services/BuiltinCommandLoader.test.ts](packages/cli/src/services/BuiltinCommandLoader.test.ts)
- [packages/cli/src/services/BuiltinCommandLoader.ts](packages/cli/src/services/BuiltinCommandLoader.ts)
- [packages/cli/src/services/CommandService.test.ts](packages/cli/src/services/CommandService.test.ts)
- [packages/cli/src/services/CommandService.ts](packages/cli/src/services/CommandService.ts)
- [packages/cli/src/services/SkillCommandLoader.test.ts](packages/cli/src/services/SkillCommandLoader.test.ts)
- [packages/cli/src/services/SkillCommandLoader.ts](packages/cli/src/services/SkillCommandLoader.ts)
- [packages/cli/src/services/SlashCommandConflictHandler.test.ts](packages/cli/src/services/SlashCommandConflictHandler.test.ts)
- [packages/cli/src/services/SlashCommandConflictHandler.ts](packages/cli/src/services/SlashCommandConflictHandler.ts)
- [packages/cli/src/services/SlashCommandResolver.test.ts](packages/cli/src/services/SlashCommandResolver.test.ts)
- [packages/cli/src/services/SlashCommandResolver.ts](packages/cli/src/services/SlashCommandResolver.ts)
- [packages/cli/src/ui/commands/aboutCommand.test.ts](packages/cli/src/ui/commands/aboutCommand.test.ts)
- [packages/cli/src/ui/commands/aboutCommand.ts](packages/cli/src/ui/commands/aboutCommand.ts)
- [packages/cli/src/ui/commands/bugCommand.test.ts](packages/cli/src/ui/commands/bugCommand.test.ts)
- [packages/cli/src/ui/commands/bugCommand.ts](packages/cli/src/ui/commands/bugCommand.ts)
- [packages/cli/src/ui/commands/bugMemoryCommand.test.ts](packages/cli/src/ui/commands/bugMemoryCommand.test.ts)
- [packages/cli/src/ui/commands/bugMemoryCommand.ts](packages/cli/src/ui/commands/bugMemoryCommand.ts)
- [packages/cli/src/ui/commands/corgiCommand.test.ts](packages/cli/src/ui/commands/corgiCommand.test.ts)
- [packages/cli/src/ui/commands/corgiCommand.ts](packages/cli/src/ui/commands/corgiCommand.ts)
- [packages/cli/src/ui/commands/types.ts](packages/cli/src/ui/commands/types.ts)
- [packages/cli/src/ui/components/AboutBox.tsx](packages/cli/src/ui/components/AboutBox.tsx)
- [packages/cli/src/ui/components/AnsiOutput.test.tsx](packages/cli/src/ui/components/AnsiOutput.test.tsx)
- [packages/cli/src/ui/components/AnsiOutput.tsx](packages/cli/src/ui/components/AnsiOutput.tsx)
- [packages/cli/src/ui/hooks/slashCommandProcessor.test.tsx](packages/cli/src/ui/hooks/slashCommandProcessor.test.tsx)
- [packages/cli/src/ui/hooks/slashCommandProcessor.ts](packages/cli/src/ui/hooks/slashCommandProcessor.ts)
- [packages/cli/src/ui/noninteractive/nonInteractiveUi.ts](packages/cli/src/ui/noninteractive/nonInteractiveUi.ts)
- [packages/cli/src/ui/utils/memorySnapshot.test.ts](packages/cli/src/ui/utils/memorySnapshot.test.ts)
- [packages/cli/src/ui/utils/memorySnapshot.ts](packages/cli/src/ui/utils/memorySnapshot.ts)
- [packages/core/src/utils/terminalSerializer.test.ts](packages/core/src/utils/terminalSerializer.test.ts)
- [packages/core/src/utils/terminalSerializer.ts](packages/core/src/utils/terminalSerializer.ts)

</details>



Slash commands provide meta-level control over the Gemini CLI, allowing you to manage sessions, configure settings, inspect tools, and interact with the CLI's features without sending prompts to the model. Commands are prefixed with `/` (e.g., `/help`, `/model`, `/settings`) and execute immediately in the CLI.

This page covers how to use slash commands, create custom commands, and understand the internal loading system that aggregates commands from built-in code, local files, extensions, and MCP servers.

Sources: [packages/cli/src/ui/hooks/slashCommandProcessor.ts:97-111](), [packages/cli/src/services/CommandService.ts:13-22]()

## Basic Usage

Slash commands are entered at the prompt by typing `/` followed by the command name. The CLI uses a React-based UI layer, specifically the `useSlashCommandProcessor` hook, to intercept these inputs before they reach the generative AI model [packages/cli/src/ui/hooks/slashCommandProcessor.ts:97-111]().

### Executing vs Autocompleting

The behavior of a command when pressing Enter is determined by its `autoExecute` property defined in the `SlashCommand` interface [packages/cli/src/ui/commands/types.ts:207-212]():
- **Auto-execute commands** (`autoExecute: true`): Execute immediately upon selection from the suggestion list (e.g., `/help`, `/clear`, `/quit`) [packages/cli/src/ui/commands/types.ts:207-212]().
- **Autocomplete commands** (`autoExecute: false`): Complete the command name into the input buffer, allowing you to add arguments before execution (e.g., `/chat save`, `/model`) [packages/cli/src/ui/commands/types.ts:207-212]().

### Command Suggestions and Completion
As you type, the CLI filters available commands using fuzzy matching. Suggestions are displayed in the UI and grouped by their source `CommandKind` (e.g., `BUILT_IN`, `USER_FILE`, `MCP_PROMPT`, `SKILL`) [packages/cli/src/ui/commands/types.ts:182-190](). Commands can also define a `suggestionGroup` to further organize related sub-commands in the UI [packages/cli/src/ui/commands/types.ts:202-202]().

Sources: [packages/cli/src/ui/hooks/slashCommandProcessor.ts:97-115](), [packages/cli/src/ui/commands/types.ts:182-212]()

## Built-in Commands

The CLI includes a robust set of hard-coded commands managed by the `BuiltinCommandLoader` [packages/cli/src/services/BuiltinCommandLoader.ts:73-74]().

| Category | Key Commands | Implementation Source |
| :--- | :--- | :--- |
| **Information** | `/help`, `/about`, `/stats`, `/docs` | [packages/cli/src/services/BuiltinCommandLoader.ts:124-163]() |
| **Session** | `/chat`, `/rewind`, `/clear`, `/resume` | [packages/cli/src/services/BuiltinCommandLoader.ts:129-167]() |
| **Config** | `/model`, `/settings`, `/auth`, `/theme` | [packages/cli/src/services/BuiltinCommandLoader.ts:126-191]() |
| **Tools** | `/tools`, `/mcp`, `/skills`, `/extensions` | [packages/cli/src/services/BuiltinCommandLoader.ts:142-183]() |
| **Environment**| `/directory`, `/ide`, `/tasks`, `/vim` | [packages/cli/src/services/BuiltinCommandLoader.ts:140-192]() |
| **Experimental**| `/plan`, `/memory`, `/hooks` | [packages/cli/src/services/BuiltinCommandLoader.ts:145-184]() |

The availability of certain commands depends on the current configuration; for example, `/extensions` or `/mcp` may return error messages if disabled by an administrator [packages/cli/src/services/BuiltinCommandLoader.ts:142-162](), [packages/cli/src/services/BuiltinCommandLoader.ts:171-182](). Specific commands like `aboutCommand` (`/about`) and `bugCommand` (`/bug`) collect system status, memory usage, and IDE client info via `CommandContext` [packages/cli/src/ui/commands/aboutCommand.ts:21-68](), [packages/cli/src/ui/commands/bugCommand.ts:32-123]().

Sources: [packages/cli/src/services/BuiltinCommandLoader.ts:73-195](), [packages/cli/src/ui/commands/types.ts:182-190](), [packages/cli/src/ui/commands/aboutCommand.ts:21-68](), [packages/cli/src/ui/commands/bugCommand.ts:32-123]()

## Custom Commands (File-based)

Users can extend the CLI by placing `.toml` files in specific directories. These are discovered and parsed by the `FileCommandLoader` [packages/cli/src/services/FileCommandLoader.ts:73-82]().

### Command Directories
The loader scans directories in priority order:
1.  **User Global**: `~/.gemini/commands/` (`CommandKind.USER_FILE`) [packages/cli/src/ui/commands/types.ts:184-184]()
2.  **Project Local**: `.gemini/commands/` (`CommandKind.WORKSPACE_FILE`) [packages/cli/src/ui/commands/types.ts:185-185]()
3.  **Extensions**: `<extension-path>/commands/` (`CommandKind.EXTENSION_FILE`) [packages/cli/src/ui/commands/types.ts:186-186]()

### TOML Schema and Features
A command file must define a `prompt` and can optionally include a `description`.

```toml
# Example: .gemini/commands/review.toml
description = "Review the current file"
prompt = "Please review this code for security vulnerabilities: {{args}}"
```

Sources: [packages/cli/src/ui/commands/types.ts:182-190]()

## Command Architecture and Loading

The `CommandService` acts as the central orchestrator, using a provider-based pattern to aggregate commands from various `ICommandLoader` implementations [packages/cli/src/services/CommandService.ts:13-22]().

### Data Flow: Discovery to Execution

Title: "Discovery and Execution Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserTyped["User types '/'"]
        Selection["User selects command"]
    end

    subgraph "Code_Entity_Space_Loading"
        CS["CommandService::create"]
        BCL["BuiltinCommandLoader"]
        FCL["FileCommandLoader"]
        SKL["SkillCommandLoader"]
        MPL["McpPromptLoader"]
    end

    subgraph "Code_Entity_Space_Execution"
        SCP["useSlashCommandProcessor"]
        Action["SlashCommand.action"]
        Ctx["CommandContext"]
    end

    BCL -- "loadCommands" --> CS
    FCL -- "loadCommands" --> CS
    SKL -- "loadCommands" --> CS
    MPL -- "loadCommands" --> CS
    
    UserTyped --> Selection
    Selection --> SCP
    SCP -- "invokes" --> Action
    Action -- "accesses" --> Ctx
```
Sources: [packages/cli/src/services/CommandService.ts:35-47](), [packages/cli/src/ui/hooks/slashCommandProcessor.ts:97-115](), [packages/cli/src/ui/commands/types.ts:227-232]()

### Conflict Resolution
When multiple sources provide a command with the same name, the `CommandService` reconciles them using `SlashCommandResolver` [packages/cli/src/services/CommandService.ts:49-51]().

1.  **Built-in commands** (`CommandKind.BUILT_IN`) typically retain their primary names [packages/cli/src/ui/commands/types.ts:183-183]().
2.  **User/Project commands** follow precedence rules [packages/cli/src/services/FileCommandLoader.ts:209-232]().
3.  **Extension/MCP commands** are automatically namespaced if conflicts exist to ensure every command remains addressable [packages/cli/src/services/CommandService.ts:87-102]().

Sources: [packages/cli/src/services/CommandService.ts:44-103](), [packages/cli/src/services/FileCommandLoader.ts:209-232](), [packages/cli/src/ui/commands/types.ts:182-190]()

## MCP and Skill Integration

The CLI dynamically loads commands from external sources like Model Context Protocol (MCP) servers and specialized Agent Skills.

Title: "External Command Integration and Resolution"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserInteraction["User invokes external command"]
    end

    subgraph "Code_Entity_Space"
        MPL["McpPromptLoader"]
        SKL["SkillCommandLoader"]
        CS["CommandService"]
        SR["SlashCommandResolver"]
        SCP["useSlashCommandProcessor"]
    end

    UserInteraction --> SCP
    SCP --> CS
    MPL -- "loadCommands" --> CS
    SKL -- "loadCommands" --> CS
    CS -- "resolve" --> SR
    SR -- "namespace conflicts" --> CS
```
Sources: [packages/cli/src/services/BuiltinCommandLoader.ts:171-182](), [packages/cli/src/ui/commands/types.ts:182-190](), [packages/cli/src/services/CommandService.ts:44-60]()

**MCP Commands**: The `/mcp` command allows for server management and authentication. Built-in loaders handle these dynamically based on the configuration state [packages/cli/src/services/BuiltinCommandLoader.ts:171-182](). Authenticating with an OAuth-enabled MCP server is handled via `/mcp auth <server-name>` [packages/cli/src/ui/commands/mcpCommand.ts:36-154]().

Sources: [packages/cli/src/services/BuiltinCommandLoader.ts:171-182](), [packages/cli/src/ui/commands/types.ts:182-190]()

## Technical Implementation Details

### Command Context
All command actions receive a `CommandContext` object, providing access to system services and UI controls [packages/cli/src/ui/commands/types.ts:29-46]():
-   **Services**: `agentContext` (AgentLoopContext), `settings`, `git` (`GitService`), `logger` (`Logger`) [packages/cli/src/ui/commands/types.ts:40-46]().
-   **UI**: `addItem` (history management), `clear`, `setPendingItem` (for indicating long-running operations), `setConfirmationRequest`, `reloadCommands` [packages/cli/src/ui/commands/types.ts:48-95]().
-   **Session**: `stats` and `sessionShellAllowlist` for transient shell command permissions [packages/cli/src/ui/commands/types.ts:98-102]().

Sources: [packages/cli/src/ui/commands/types.ts:29-105]()

### Return Types
Commands return a `SlashCommandActionReturn` to trigger specific application behaviors [packages/cli/src/ui/commands/types.ts:173-180]():
-   `quit`: Triggers the exit sequence and saves history [packages/cli/src/ui/commands/types.ts:108-113]().
-   `dialog`: Opens a React-based UI dialog (e.g., `auth`, `settings`, `permissions`, `model`) [packages/cli/src/ui/commands/types.ts:118-134]().
-   `confirm_shell_commands`: Pauses to request user permission for shell execution [packages/cli/src/ui/commands/types.ts:140-148]().
-   `logout`: Transitions the application to an unauthenticated state [packages/cli/src/ui/commands/types.ts:169-171]().

Sources: [packages/cli/src/ui/commands/types.ts:107-181]()

### Conversation Checkpoints
The `/chat` command suite manages manual conversation checkpoints [packages/cli/src/ui/commands/chatCommand.ts:15-16]().
- **Save**: `/chat save <tag>` uses `Logger.saveCheckpoint` to persist the current `GeminiChat` history to the project's temporary directory.
- **Resume**: `/chat resume <tag>` loads history from disk and replaces the current session's state via `CommandContext.ui.loadHistory` [packages/cli/src/ui/commands/types.ts:72-72]().
- **List**: `/chat list` scans the storage directory for checkpoint files to display available tags.

Sources: [packages/cli/src/ui/commands/types.ts:29-230](), [packages/cli/src/ui/hooks/slashCommandProcessor.ts:158-210]()

---

# Page: At Commands and File References

# At Commands and File References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/acp-mode.md](docs/cli/acp-mode.md)
- [packages/cli/src/acp/acpSession.test.ts](packages/cli/src/acp/acpSession.test.ts)
- [packages/cli/src/acp/acpSession.ts](packages/cli/src/acp/acpSession.ts)
- [packages/cli/src/acp/acpUtils.test.ts](packages/cli/src/acp/acpUtils.test.ts)
- [packages/cli/src/acp/acpUtils.ts](packages/cli/src/acp/acpUtils.ts)
- [packages/cli/src/output-redirection.test.ts](packages/cli/src/output-redirection.test.ts)
- [packages/cli/src/ui/commands/copyCommand.test.ts](packages/cli/src/ui/commands/copyCommand.test.ts)
- [packages/cli/src/ui/commands/copyCommand.ts](packages/cli/src/ui/commands/copyCommand.ts)
- [packages/cli/src/ui/hooks/atCommandProcessor.test.ts](packages/cli/src/ui/hooks/atCommandProcessor.test.ts)
- [packages/cli/src/ui/hooks/atCommandProcessor.ts](packages/cli/src/ui/hooks/atCommandProcessor.ts)
- [packages/cli/src/ui/hooks/useAtCompletion.test.ts](packages/cli/src/ui/hooks/useAtCompletion.test.ts)
- [packages/cli/src/ui/hooks/useAtCompletion.ts](packages/cli/src/ui/hooks/useAtCompletion.ts)
- [packages/cli/src/ui/hooks/useCompletion.ts](packages/cli/src/ui/hooks/useCompletion.ts)
- [packages/cli/src/ui/utils/commandUtils.test.ts](packages/cli/src/ui/utils/commandUtils.test.ts)
- [packages/cli/src/ui/utils/commandUtils.ts](packages/cli/src/ui/utils/commandUtils.ts)
- [packages/core/src/config/constants.ts](packages/core/src/config/constants.ts)
- [packages/core/src/utils/events.test.ts](packages/core/src/utils/events.test.ts)
- [packages/core/src/utils/events.ts](packages/core/src/utils/events.ts)
- [packages/core/src/utils/filesearch/crawler.test.ts](packages/core/src/utils/filesearch/crawler.test.ts)
- [packages/core/src/utils/filesearch/crawler.ts](packages/core/src/utils/filesearch/crawler.ts)
- [packages/core/src/utils/filesearch/fileSearch.test.ts](packages/core/src/utils/filesearch/fileSearch.test.ts)
- [packages/core/src/utils/filesearch/fileSearch.ts](packages/core/src/utils/filesearch/fileSearch.ts)
- [packages/core/src/utils/filesearch/ignore.test.ts](packages/core/src/utils/filesearch/ignore.test.ts)
- [packages/core/src/utils/filesearch/ignore.ts](packages/core/src/utils/filesearch/ignore.ts)

</details>



## Purpose and Scope

This document details the architecture and implementation of the `@` command system in the Gemini CLI. The `@` syntax serves dual purposes within the terminal client:
1. **File and Resource References in Prompts** (`@path/to/file`): Injects file contents, directory tree snapshots, MCP resources, or agent routing notes directly into the conversational payload.
2. **Template Placeholders in Custom Commands** (`@{args}`): Parameterizes custom slash commands defined in configuration files prior to prompt expansion.

This page covers the client-side parsing pipeline, regular expression matching rules, permission validation, ignore patterns (`.gitignore` and `.geminiignore`), and interactive autocomplete integration using `AsyncFzf` and workspace file crawlers.

---

## File Reference Syntax and Parsing

User prompts containing `@` references are intercepted client-side before dispatching payloads to the model API. The detection mechanism relies on pre-compiled regular expressions designed to handle complex path formats, including quoted paths and paths following punctuation marks from external editors.

### Pattern Detection and Regex Source

Prompt detection is executed via `isAtCommand()` in `[packages/cli/src/ui/utils/commandUtils.ts:34-35]()`, which utilizes `AT_COMMAND_DETECT_REGEX` built from `AT_COMMAND_PATH_REGEX_SOURCE` defined in `[packages/cli/src/ui/hooks/atCommandProcessor.ts:65-66]()`.

```
@<path> [optional prompt text]
```

The regex engine accounts for:
* **Quoted Paths**: Double-quoted strings (`"(?:[^"\n\r]*)"`) to support paths with spaces (common on Windows platforms).
* **Unescaped Characters**: Standard path tokens excluding whitespace and shell delimiters.
* **Period Handling**: Strict trailing period checks (`\.(?!$|[ \t\n\r])`) to avoid matching code constructs like scope specifiers or object member lookups.

Sources: `[packages/cli/src/ui/hooks/atCommandProcessor.ts:65-66]`, `[packages/cli/src/ui/utils/commandUtils.ts:18-35]()`

---

## Processing Pipeline and Categorization

Once an input string is flagged as containing an `@` command, `handleAtCommand()` (`[packages/cli/src/ui/hooks/atCommandProcessor.ts:68-81]()`) coordinates parsing, categorization, and content resolution.

### Diagram: Natural Language Space to Code Entity Space (`atCommandProcessor`)

The following diagram bridges user input space with internal TypeScript modules, mapping functional stages to concrete class and function names.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["User Prompt with '@src/main.ts'"]
    end

    subgraph "Code Entity Space"
        IsCmd["commandUtils.isAtCommand()"]
        HandleCmd["atCommandProcessor.handleAtCommand()"]
        Parse["atCommandProcessor.parseAllAtCommands()"]
        Categorize["atCommandProcessor.categorizeAtCommands()"]
        FileResolver["atCommandProcessor.resolveFilePaths()"]
        FileReader["ReadManyFilesTool.execute()"]
        ApiDispatch["GeminiClient.sendMessageStream()"]
    end

    UserPrompt -->|"Input String"| IsCmd
    IsCmd -->|"Boolean True"| HandleCmd
    HandleCmd -->|"Raw Query"| Parse
    Parse -->|"AtCommandPart[]"| Categorize
    Categorize -->|"File / Resource / Agent Parts"| FileResolver
    FileResolver -->|"Resolved File Paths"| FileReader
    FileReader -->|"Prompt PartListUnion"| ApiDispatch

    style UserPrompt fill:#f9f,stroke:#333,stroke-width:2px
    style ApiDispatch fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: `[packages/cli/src/ui/utils/commandUtils.ts:34-35]`, `[packages/cli/src/ui/hooks/atCommandProcessor.ts:68-176]()`

### Reference Categorization

`categorizeAtCommands()` (`[packages/cli/src/ui/hooks/atCommandProcessor.ts:144-176]()`) splits parsed path segments into three distinct categories:
1. **Agent References**: Matches entries in `AgentRegistry`, appending system routing instructions.
2. **MCP Resource URIs**: Matches entries in `ResourceRegistry`, fetching content via MCP client transports.
3. **File Paths**: Evaluated against local workspace files and directories.

Sources: `[packages/cli/src/ui/hooks/atCommandProcessor.ts:144-176]()`

---

## File Filtering, Ignore Rules, and Permissions

Before reading files, paths undergo security validation and ignore checks via `checkPermissions()` (`[packages/cli/src/ui/hooks/atCommandProcessor.ts:182-221]()`) and workspace file crawlers.

### Diagram: Permission and Ignore Pipeline

```mermaid
graph TB
    subgraph "Code Entity Space"
        Input["atCommandProcessor.checkPermissions()"]
        PathValid["Config.validatePathAccess()"]
        FileDisc["FileDiscoveryService.shouldIgnoreFile()"]
        IgnoreRule["loadIgnoreRules() (.gitignore / .geminiignore)"]
        Stat["node:fs/promises.stat()"]
        Reader["ReadManyFilesTool"]
    end

    Input -->|"Target Path"| PathValid
    PathValid -->|"Allowed"| FileDisc
    FileDisc -->|"Check Rules"| IgnoreRule
    IgnoreRule -->|"Not Ignored"| Stat
    Stat -->|"Path Exists & Valid"| Reader

    style Input fill:#f9f,stroke:#333,stroke-width:2px
    style Reader fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: `[packages/cli/src/ui/hooks/atCommandProcessor.ts:182-221]`, `[packages/core/src/utils/filesearch/fileSearch.ts:150-194]()`

---

## UI Autocomplete Integration

Interactive completion for `@` inputs is managed by `useAtCompletion` (`[packages/cli/src/ui/hooks/useAtCompletion.ts:206-214]()`), which indexes project files and Model Context Protocol (MCP) resources.

### Autocomplete Architecture

The hook instantiates a `RecursiveFileSearch` instance (`[packages/core/src/utils/filesearch/fileSearch.ts:150-194]()`) to crawl the workspace, applying ignore filters and ranking fuzzy matches with `AsyncFzf` (`[packages/core/src/utils/filesearch/fileSearch.ts:154]()`).

```mermaid
graph LR
    subgraph "UI Space"
        Input["InputPrompt Component"]
        Hook["useAtCompletion.ts"]
        Display["SuggestionsDisplay.tsx"]
    end

    subgraph "Core Search Space"
        Crawler["RecursiveFileSearch (fileSearch.ts)"]
        FzfEngine["AsyncFzf (fileSearch.ts)"]
        ResourceReg["ResourceRegistry (MCP)"]
    end

    Input -->|"Query Pattern"| Hook
    Hook --> Crawler
    Crawler --> FzfEngine
    Hook --> ResourceReg
    FzfEngine --> Hook
    ResourceReg --> Hook
    Hook --> Display

    style Input fill:#f9f,stroke:#333,stroke-width:2px
    style Display fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: `[packages/cli/src/ui/hooks/useAtCompletion.ts:206-214]`, `[packages/core/src/utils/filesearch/fileSearch.ts:150-194]()`

---

# Page: Built-in Tools

# Built-in Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/tools.md](docs/reference/tools.md)
- [docs/tools/file-system.md](docs/tools/file-system.md)
- [docs/tools/memory.md](docs/tools/memory.md)
- [docs/tools/shell.md](docs/tools/shell.md)
- [docs/tools/todos.md](docs/tools/todos.md)
- [docs/tools/tracker.md](docs/tools/tracker.md)
- [docs/tools/web-fetch.md](docs/tools/web-fetch.md)
- [docs/tools/web-search.md](docs/tools/web-search.md)
- [packages/cli/src/config/extensionRegistryClient.test.ts](packages/cli/src/config/extensionRegistryClient.test.ts)
- [packages/cli/src/config/extensionRegistryClient.ts](packages/cli/src/config/extensionRegistryClient.ts)
- [packages/cli/src/ui/components/Checklist.test.tsx](packages/cli/src/ui/components/Checklist.test.tsx)
- [packages/cli/src/ui/components/Checklist.tsx](packages/cli/src/ui/components/Checklist.tsx)
- [packages/cli/src/ui/components/ChecklistItem.test.tsx](packages/cli/src/ui/components/ChecklistItem.test.tsx)
- [packages/cli/src/ui/components/ChecklistItem.tsx](packages/cli/src/ui/components/ChecklistItem.tsx)
- [packages/cli/src/ui/components/__snapshots__/Checklist.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/Checklist.test.tsx.snap)
- [packages/cli/src/ui/components/__snapshots__/ChecklistItem.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/ChecklistItem.test.tsx.snap)
- [packages/cli/src/ui/components/messages/Todo.test.tsx](packages/cli/src/ui/components/messages/Todo.test.tsx)
- [packages/cli/src/ui/components/messages/Todo.tsx](packages/cli/src/ui/components/messages/Todo.tsx)
- [packages/cli/src/ui/components/messages/__snapshots__/Todo.test.tsx.snap](packages/cli/src/ui/components/messages/__snapshots__/Todo.test.tsx.snap)
- [packages/cli/src/ui/hooks/useExtensionRegistry.ts](packages/cli/src/ui/hooks/useExtensionRegistry.ts)
- [packages/core/src/services/trackerTypes.ts](packages/core/src/services/trackerTypes.ts)
- [packages/core/src/tools/confirmation-policy.test.ts](packages/core/src/tools/confirmation-policy.test.ts)
- [packages/core/src/tools/edit.test.ts](packages/core/src/tools/edit.test.ts)
- [packages/core/src/tools/edit.ts](packages/core/src/tools/edit.ts)
- [packages/core/src/tools/glob.test.ts](packages/core/src/tools/glob.test.ts)
- [packages/core/src/tools/glob.ts](packages/core/src/tools/glob.ts)
- [packages/core/src/tools/ls.test.ts](packages/core/src/tools/ls.test.ts)
- [packages/core/src/tools/ls.ts](packages/core/src/tools/ls.ts)
- [packages/core/src/tools/memoryTool.test.ts](packages/core/src/tools/memoryTool.test.ts)
- [packages/core/src/tools/memoryTool.ts](packages/core/src/tools/memoryTool.ts)
- [packages/core/src/tools/read-file.test.ts](packages/core/src/tools/read-file.test.ts)
- [packages/core/src/tools/read-file.ts](packages/core/src/tools/read-file.ts)
- [packages/core/src/tools/read-many-files.test.ts](packages/core/src/tools/read-many-files.test.ts)
- [packages/core/src/tools/read-many-files.ts](packages/core/src/tools/read-many-files.ts)
- [packages/core/src/tools/trackerTools.test.ts](packages/core/src/tools/trackerTools.test.ts)
- [packages/core/src/tools/trackerTools.ts](packages/core/src/tools/trackerTools.ts)
- [packages/core/src/tools/web-fetch.test.ts](packages/core/src/tools/web-fetch.test.ts)
- [packages/core/src/tools/web-fetch.ts](packages/core/src/tools/web-fetch.ts)
- [packages/core/src/tools/web-search.test.ts](packages/core/src/tools/web-search.test.ts)
- [packages/core/src/tools/web-search.ts](packages/core/src/tools/web-search.ts)
- [packages/core/src/tools/write-file.test.ts](packages/core/src/tools/write-file.test.ts)
- [packages/core/src/tools/write-file.ts](packages/core/src/tools/write-file.ts)
- [packages/core/src/utils/editCorrector.test.ts](packages/core/src/utils/editCorrector.test.ts)
- [packages/core/src/utils/editCorrector.ts](packages/core/src/utils/editCorrector.ts)
- [packages/core/src/utils/fetch.spec.ts](packages/core/src/utils/fetch.spec.ts)
- [packages/core/src/utils/fetch.test.ts](packages/core/src/utils/fetch.test.ts)
- [packages/core/src/utils/fetch.ts](packages/core/src/utils/fetch.ts)

</details>



Built-in tools are core capabilities utilized by the Gemini model to interact with the local environment, fetch external resources, manage task lists, and update persistent memory. When a user prompts the agent to perform tasks such as reading files, executing searches, or updating code, the model automatically selects and invokes the appropriate declarative tool.

This page documents the technical implementation of core tools, their execution lifecycle, security validation mechanisms, and data flow between the model and the local runtime.

## Overview

The tool system acts as a bridge between "Natural Language Space" and "Code Entity Space." When the model issues a tool call, the `CoreToolScheduler` manages its lifecycle, enforcing security policies, validating paths, and coordinating user approvals via the `MessageBus`. [packages/core/src/scheduler/types.ts:33-34]()

### Tool Execution Architecture

The following diagram illustrates how high-level model prompts and tool calls map to underlying code entities within the system architecture.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Model]"
        Prompt["\"Update the landing page\""]
        Call["ToolCall: { name: 'edit', args: { ... } }"]
    end

    subgraph "CodeEntitySpace[System]"
        Registry["ToolRegistry"]
        Scheduler["CoreToolScheduler"]
        Invocation["BaseToolInvocation"]
        FS["StandardFileSystemService"]
    end

    Prompt --> Call
    Call -- "lookup" --> Registry
    Registry -- "instance" --> Scheduler
    Scheduler -- "instantiate" --> Invocation
    Invocation -- "io" --> FS
```
Sources: [packages/core/src/tools/tools.ts:12-26](), [packages/core/src/scheduler/types.ts:33-34](), [packages/core/src/services/fileSystemService.ts:41]()

---

## File System Tools

File system operations are implemented as classes extending `BaseDeclarativeTool` [packages/core/src/tools/tools.ts:13-14](). 

### Core File Tools

| Tool Name | Class | Primary Responsibility |
|-----------|-------|------------------------|
| `read_file` | `ReadFileTool` | Reads single file content with optional line ranges. [packages/core/src/tools/read-file.ts:50-68]() |
| `write_file` | `WriteFileTool` | Overwrites or creates a file with full content and correction support. [packages/core/src/tools/write-file.ts:70-93]() |
| `edit` | `EditTool` | Performs targeted search-and-replace using fuzzy, flexible, and exact strategies. [packages/core/src/tools/edit.ts:89-109]() |
| `read_many_files` | `ReadManyFilesTool` | Glob-based batch reading of multiple files using `glob`. [packages/core/src/tools/read-many-files.ts:60-94]() |
| `grep_search` | `RipGrepTool` | Regex-based content searching using a bundled `ripgrep` binary. [packages/core/src/tools/ripGrep.ts:53-70]() |
| `ls` | `LsTool` | Lists directory contents with metadata. |
| `glob` | `GlobTool` | Finds files matching a pattern, respecting `.gitignore` and `.geminiignore`. [packages/core/src/tools/glob.ts:76-101]() |

### Optimized Search (`grep_search`)
The `RipGrepTool` invokes a bundled `ripgrep` binary matching the host platform and architecture. [packages/core/src/tools/ripGrep.ts:53-59]()

1. **Binary Resolution**: `resolveRipgrepPath()` checks Single Executable Application (SEA) layouts, development vendor directories, and system paths. [packages/core/src/tools/ripGrep.ts:53-70]()
2. **Security**: System-level `rg` binaries are validated against trusted paths via `isTrustedSystemPath` to prevent binary hijacking. [packages/core/src/tools/ripGrep.ts:78-84]()
3. **Execution**: Uses `execStreaming` to process search outputs asynchronously while supporting context lines (`context`, `before`, `after`). [packages/core/src/tools/ripGrep.ts:137-150]()

**Search Execution Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Model]"
        SearchIntent["\"Find all occurrences of config\""]
        GrepCall["RipGrepToolParams: { pattern: 'config' }"]
    end

    subgraph "CodeEntitySpace[System]"
        Tool["RipGrepTool"]
        PathResolver["resolveRipgrepPath()"]
        Executor["execStreaming()"]
    end

    SearchIntent --> GrepCall
    GrepCall --> Tool
    Tool --> PathResolver
    PathResolver --> Executor
```
Sources: [packages/core/src/tools/ripGrep.ts:53-150]()

### The Edit Tool Logic (`edit`)
The `EditTool` handles targeted text modifications via multi-tier matching strategies implemented in [packages/core/src/tools/edit.ts:142-200]():
1. **Exact Match**: `calculateExactReplacement` evaluates direct literal string occurrences [packages/core/src/tools/edit.ts:142-179]().
2. **Flexible Match**: `calculateFlexibleReplacement` ignores line-level leading and trailing whitespace discrepancies [packages/core/src/tools/edit.ts:181-200]().
3. **Fuzzy Match**: Evaluates Levenshtein distance within a weighted threshold (`FUZZY_MATCH_THRESHOLD = 0.1`) to tolerate minor prompt hallucinations [packages/core/src/tools/edit.ts:68-73]().
4. **LLM Correction**: Invokes `FixLLMEditWithInstruction` or `ensureCorrectFileContent` if standard strategies fail, correcting over-escaping or escaping bugs [packages/core/src/utils/editCorrector.ts:32-67]().

Sources: [packages/core/src/tools/edit.ts:68-200](), [packages/core/src/utils/editCorrector.ts:32-67](), [packages/core/src/tools/ripGrep.ts:53-150]()

---

## Web Access Tools

Web tools enable the agent to pull documentation or fetch external content dynamically.

### `web_fetch`
Managed by `WebFetchTool`, this tool parses and retrieves target URLs [packages/core/src/tools/web-fetch.ts:207-216](). Key subsystems include:
- **HTML Conversion**: Transforms retrieved HTML into plain text via `html-to-text` [packages/core/src/tools/web-fetch.ts:24-24]().
- **SSRF Prevention**: Validates target IPs against internal/private ranges using `isPrivateIp` [packages/core/src/tools/web-fetch.ts:22-22]().
- **Rate Limiting**: Enforces hostname-based rate limits (default 10 requests per window) backed by an `LRUCache` [packages/core/src/tools/web-fetch.ts:48-52]().
- **GitHub Normalization**: Automatically converts GitHub blob URLs to `raw.githubusercontent.com` endpoints [packages/core/src/tools/web-fetch.ts:149-161]().

### `google_web_search`
Performs external web queries returning indexed snippets and URIs for selective downstream retrieval [packages/core/src/tools/web-search.ts:1-20]().

Sources: [packages/core/src/tools/web-fetch.ts:22-161](), [packages/core/src/tools/web-search.ts:1-20]()

---

## Memory and Context Tools

### `save_memory`
The memory tool persists factual information regarding the user or workspace environment [packages/core/src/tools/memoryTool.ts:1-15]().
- **Persistence**: Appends structured facts to local markdown configuration files.
- **Hierarchy**: Integrates global user memory (`~/.gemini/GEMINI.md`) with project-specific memory indexes (`MEMORY.md`) [packages/core/src/tools/memoryTool.ts:90-99]().

### Just-In-Time (JIT) Context
File read tools (`read_file`, `write_file`, `read_many_files`) automatically trigger `discoverJitContext` to inject relevant project metadata from local `GEMINI.md` files into the context stream before output reaches the model [packages/core/src/tools/jit-context.ts:1-50](), [packages/core/src/tools/read-file.ts:215-223](), [packages/core/src/tools/write-file.ts:65-65]().

Sources: [packages/core/src/tools/memoryTool.ts:1-99](), [packages/core/src/tools/jit-context.ts:1-50](), [packages/core/src/tools/write-file.ts:65-65]()

---

## Todo and Topic Tracking

Internal state and session tracking tools manage agent objectives and context categorization:
- **`write_todos`**: Persists structured task arrays rendered interactively in the terminal UI via the `Todo` component [packages/core/src/tools/trackerTools.ts:1-10](), [packages/cli/src/ui/components/messages/Todo.tsx:1-20]().
- **Topic Tracking**: Utilities like `set_topic` tag active session streams to improve summarization quality and history pruning [packages/core/src/services/trackerTypes.ts:1-15]().

Sources: [packages/core/src/tools/trackerTools.ts:1-15](), [packages/cli/src/ui/components/messages/Todo.tsx:1-20]()

---

## Technical Data Flow: Tool Result Processing

Upon completing execution, a tool returns a `ToolResult` containing fields split between internal model context and user-facing UI render buffers.

**Tool Result Internal Flow**
```mermaid
graph TD
    subgraph "ToolInvocation[execute]"
        Raw["Raw Data / File Buffer"]
    end

    subgraph "ToolResult[tools/tools.ts]"
        LLM["llmContent: PartListUnion"]
        UI["returnDisplay: ToolResultDisplay"]
    end

    subgraph "OutputHandlers"
        History["GeminiChat History"]
        Terminal["AppContainer / Terminal UI"]
    end

    Raw --> LLM
    Raw --> UI
    
    LLM -- "Context for next turn" --> History
    UI -- "Rendered for user" --> Terminal

    style LLM stroke-dasharray: 5 5
    style UI stroke-width: 2px
```

### Key Functions and Classes
- **`processSingleFileContent`**: Shared processor handling BOM detection, line indexing, and truncation limits for `read_file` and `read_many_files` [packages/core/src/utils/fileUtils.ts:27-32](), [packages/core/src/tools/read-file.ts:158-164]().
- **`ensureCorrectFileContent`**: Validates and corrects escaping anomalies or string malformations in file edits via `BaseLlmClient` [packages/core/src/utils/editCorrector.ts:32-67]().
- **`BaseToolInvocation`**: Abstract base class managing `MessageBus` channels for interactive user confirmations [packages/core/src/tools/tools.ts:13-14]().

Sources: [packages/core/src/tools/tools.ts:12-26](), [packages/core/src/utils/fileUtils.ts:27-194](), [packages/core/src/utils/editCorrector.ts:32-67]()

---

## Security and Confirmation Policies

Tools are categorized by execution risk using the `Kind` enum (e.g., `Kind.Read`, `Kind.Write`, `Kind.Execute`) [packages/core/src/tools/tools.ts:15-15]().
- **Read Operations**: Typically auto-approved (`ApprovalMode.AUTO`).
- **Write/Execute Operations**: Require explicit confirmation details dispatched via `ToolCallConfirmationDetails` over the `MessageBus` [packages/core/src/tools/write-file.ts:20-28]().
- **Path Isolation**: File-modifying tools execute `config.validatePathAccess()` to ensure target paths remain strictly confined within workspace boundaries or temporary directories [packages/core/src/tools/read-file.ts:143-146](), [packages/core/src/tools/read-many-files.ts:130-138]().

Sources: [packages/core/src/tools/tools.ts:12-28](), [packages/core/src/tools/read-file.ts:143-156]()

---

# Page: Shell Mode and Command Execution

# Shell Mode and Command Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration-tests/file-system.test.ts](integration-tests/file-system.test.ts)
- [integration-tests/google_web_search.test.ts](integration-tests/google_web_search.test.ts)
- [integration-tests/list_directory.test.ts](integration-tests/list_directory.test.ts)
- [integration-tests/read_many_files.test.ts](integration-tests/read_many_files.test.ts)
- [integration-tests/replace.test.ts](integration-tests/replace.test.ts)
- [integration-tests/run_shell_command.test.ts](integration-tests/run_shell_command.test.ts)
- [integration-tests/simple-mcp-server.test.ts](integration-tests/simple-mcp-server.test.ts)
- [integration-tests/stdin-context.test.ts](integration-tests/stdin-context.test.ts)
- [integration-tests/write_file.test.ts](integration-tests/write_file.test.ts)
- [packages/cli/src/ui/hooks/useFocus.ts](packages/cli/src/ui/hooks/useFocus.ts)
- [packages/cli/src/ui/utils/terminalCapabilityManager.stdin-flow.test.ts](packages/cli/src/ui/utils/terminalCapabilityManager.stdin-flow.test.ts)
- [packages/core/src/services/shellExecutionService.test.ts](packages/core/src/services/shellExecutionService.test.ts)
- [packages/core/src/services/shellExecutionService.ts](packages/core/src/services/shellExecutionService.ts)
- [packages/core/src/tools/shell.test.ts](packages/core/src/tools/shell.test.ts)
- [packages/core/src/tools/shell.ts](packages/core/src/tools/shell.ts)
- [packages/core/src/tools/tools.ts](packages/core/src/tools/tools.ts)
- [packages/core/src/utils/gitUtils.test.ts](packages/core/src/utils/gitUtils.test.ts)
- [packages/core/src/utils/gitUtils.ts](packages/core/src/utils/gitUtils.ts)
- [packages/core/src/utils/shell-utils.test.ts](packages/core/src/utils/shell-utils.test.ts)
- [packages/core/src/utils/shell-utils.ts](packages/core/src/utils/shell-utils.ts)

</details>



This page explains how Gemini CLI executes shell commands, both when users directly invoke commands through shell mode and interactive prompt processors, and when the AI model uses the `run_shell_command` tool. It covers the execution architecture, background process management, command parsing via Tree-sitter, and interactive terminal (PTY) support.

For information about configuring command restrictions and approval policies, see [Security and Approval System](5.5).

## Shell Mode Overview

Shell mode allows users to execute commands directly in the CLI by prefixing them with `!` or using shell injection blocks like `!{...}` inside custom prompts. This is handled by prompt processor services.

### Key Characteristics
- **Stateless Execution**: Each command runs in a fresh shell session managed by `ShellExecutionService.execute()` [packages/core/src/services/shellExecutionService.ts:1-49]().
- **Working Directory**: Commands execute in the target directory configured via `config.getTargetDir()`.
- **Argument Interpolation**: Supports variable substitution, where arguments are automatically shell-escaped using `escapeShellArg()` depending on the target OS shell type (`bash`, `powershell`, or `cmd`) [packages/core/src/utils/shell-utils.ts:1-25]().
- **Policy Enforcement**: Commands pass through policy validation checks before running [packages/core/src/tools/shell.ts:1-52]().

Sources: [packages/core/src/services/shellExecutionService.ts:1-49](), [packages/core/src/utils/shell-utils.ts:1-25]()

## Shell Command Processing Flow

The execution lifecycle of a shell command involves prompt parsing, argument resolution, policy validation, command wrapping for process tracking, and output capture.

### Execution Sequence Diagram

Title: "Shell Command Execution Lifecycle"
```mermaid
sequenceDiagram
    participant User
    participant Policy as "PolicyEngine"
    participant Service as "ShellExecutionService"
    participant PTY as "node-pty / child_process"
    
    User->>Service: Request execution of "{git status}"
    Service->>Policy: check({ name: "run_shell_command", args: { command } })
    Policy-->>Service: PolicyDecision.ALLOW / ASK_USER
    
    Service->>PTY: spawn shell process
    PTY-->>Service: pid (12345)
    
    loop Output streaming
        PTY-->>Service: Output chunks
        Service-->>Service: Output update callback
    end
    
    PTY-->>Service: Exit (code: 0)
    Service-->>User: ShellExecutionResult
```

**Execution Steps:**
1. **Validation**: Input strings and arguments are resolved [packages/core/src/utils/shell-utils.ts:1-40]().
2. **Policy Validation**: The policy engine validates the generated `run_shell_command` payload [packages/core/src/tools/shell.ts:40-55]().
3. **Execution**: `ShellExecutionService.execute()` spawns the command via PTY or child process [packages/core/src/services/shellExecutionService.ts:1-50]().
4. **Result Handling**: Output, truncation limits, and exit status are captured and returned [packages/core/src/services/shellExecutionService.ts:140-173]().

Sources: [packages/core/src/tools/shell.ts:40-65](), [packages/core/src/services/shellExecutionService.ts:1-50]()

## The `run_shell_command` Tool

The AI model uses the `run_shell_command` tool to execute commands autonomously. This tool is implemented by `ShellTool` and its invocation class `ShellToolInvocation` [packages/core/src/tools/shell.ts:100-116]().

### Tool Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `command` | string | Yes | The exact shell command to execute [packages/core/src/tools/shell.ts:101](). |
| `description` | string | No | Optional description shown to the user [packages/core/src/tools/shell.ts:103](). |
| `dir_path` | string | No | The directory to run the command in [packages/core/src/tools/shell.ts:104](). |
| `is_background` | boolean | No | Whether to move the process to the background [packages/core/src/tools/shell.ts:105](). |

### Natural Language to Code Mapping

Title: "Natural Language to Shell Tool Code Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL["'Run git status and show untracked files'"]
    end

    subgraph "CodeEntitySpace"
        Invocation["ShellToolInvocation (packages/core/src/tools/shell.ts)"]
        Service["ShellExecutionService (packages/core/src/services/shellExecutionService.ts)"]
        Lifecycle["ExecutionLifecycleService (packages/core/src/services/executionLifecycleService.ts)"]
    end

    NL -- "Interpreted by Model" --> Invocation
    Invocation -- "invokes" --> Service
    Service -- "tracked by" --> Lifecycle
    Service -- "spawns" --> Process["OS Process via @lydell/node-pty"]
```

Sources: [packages/core/src/tools/shell.ts:110-125](), [packages/core/src/services/shellExecutionService.ts:8-49]()

## Shell Execution Service Architecture

The `ShellExecutionService` class coordinates terminal emulation, environment sanitization, and execution tracking [packages/core/src/services/shellExecutionService.ts:1-49]().

Title: "Shell Execution Service Architecture"
```mermaid
graph TB
    subgraph "ServiceInterface"
        Exec["ShellExecutionService.execute()"]
    end
    
    subgraph "ExecutionEngines"
        PtySpawn["@lydell/node-pty (IPty)"]
        CpSpawn["node:child_process (spawn)"]
    end

    subgraph "TerminalSupport"
        Headless["@xterm/headless (Terminal)"]
        Serializer["terminalSerializer.ts"]
    end
    
    Exec --> CheckPty{"Is PTY available & enabled?"}
    CheckPty -->|Yes| PtySpawn
    CheckPty -->|No| CpSpawn
    
    PtySpawn --> Headless
    Headless --> Serializer
    Serializer --> Out["AnsiOutput"]
```

**Execution Engines:**
- **PTY Execution**: Uses `@lydell/node-pty` to spawn a pseudoterminal, supporting interactive prompts and full ANSI rendering [packages/core/src/services/shellExecutionService.ts:8-17]().
- **Child Process Fallback**: Uses `node:child_process.spawn()` when pseudoterminals are disabled or unavailable [packages/core/src/services/shellExecutionService.ts:9-11]().
- **Environment Identification**: Injects `GEMINI_CLI=1` into the execution environment so subprocesses can identify they were invoked by the CLI [packages/core/src/services/shellExecutionService.ts:79-85]().

Sources: [packages/core/src/services/shellExecutionService.ts:8-85]()

## Interactive Shell and Terminal Emulation

When PTY support is enabled, the CLI maintains a virtual terminal buffer [packages/core/src/services/shellExecutionService.ts:25-51]().

- **Terminal Emulation**: Uses `@xterm/headless` to parse escape sequences and track state [packages/core/src/services/shellExecutionService.ts:25-51]().
- **Scrollback Management**: Maintains a scrollback limit of up to `SCROLLBACK_LIMIT` (50,000 lines) [packages/core/src/services/shellExecutionService.ts:89]().
- **Bash Shopt Guard**: Automatically prepends `shopt -u promptvars nullglob extglob nocaseglob dotglob;` to Bash commands to prevent unexpected prompt expansion behavior [packages/core/src/services/shellExecutionService.ts:91-105]().
- **Windows Codepage Injection**: Prefixes Windows PowerShell or CMD commands with `chcp 65001` to ensure UTF-8 output consistency [packages/core/src/services/shellExecutionService.ts:123-139]().

Sources: [packages/core/src/services/shellExecutionService.ts:25-139]()

## Background Process Management

Shell commands can run in the background using asynchronous execution parameters or standard shell syntax [packages/core/src/tools/shell.ts:101-155]().

1. **Subshell Wrapping**: `ShellToolInvocation.wrapCommandForBackgroundPIDs()` wraps non-Windows commands in a subshell using an `EXIT` trap to capture background process IDs [packages/core/src/tools/shell.ts:137-154]().
2. **Process Group Tracking**: Processes lead their own process groups, allowing cleanup via `killProcessGroup()` [packages/core/src/services/shellExecutionService.ts:42]().
3. **Lifecycle Management**: `ExecutionLifecycleService` registers execution handles for monitoring [packages/core/src/services/executionLifecycleService.ts:1-50]().

Sources: [packages/core/src/tools/shell.ts:137-154](), [packages/core/src/services/shellExecutionService.ts:42-49]()

## Command Parsing and Security

The codebase analyzes shell command strings using Tree-sitter and custom parsers to extract roots and check permissions [packages/core/src/utils/shell-utils.ts:25-54]().

- **Tree-sitter Bash Parser**: Uses `web-tree-sitter` with a WASM Bash grammar to parse command syntax trees via `initializeShellParsers()` [packages/core/src/utils/shell-utils.ts:119-187]().
- **Root Extraction**: `getCommandRoots()` extracts root executable names (e.g., `git`, `npm`) for permission evaluation [packages/core/src/utils/shell-utils.ts:25-39]().

Sources: [packages/core/src/utils/shell-utils.ts:25-54](), [packages/core/src/utils/shell-utils.ts:119-187]()

## Output Processing and Binary Detection

The `ShellExecutionService` inspects data streams to handle large outputs and binary payloads safely.

- **Binary Detection**: `isBinary()` evaluates chunks to identify non-text payloads [packages/core/src/services/shellExecutionService.ts:24]().
- **Buffer Management**: Live output buffers are trimmed using `trimLiveOutputBuffer()` to prevent excessive memory usage (`LIVE_OUTPUT_MAX_BUFFER_CHARS = 100,000`) [packages/core/src/tools/shell.ts:76-99]().

Sources: [packages/core/src/tools/shell.ts:76-99](), [packages/core/src/services/shellExecutionService.ts:24]()

---

# Page: Sandbox Environments

# Sandbox Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-sandbox.yml](.github/workflows/release-sandbox.yml)
- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/cli/sandbox.md](docs/cli/sandbox.md)
- [docs/ide-integration/index.md](docs/ide-integration/index.md)
- [packages/cli/src/config/sandboxConfig.test.ts](packages/cli/src/config/sandboxConfig.test.ts)
- [packages/cli/src/config/sandboxConfig.ts](packages/cli/src/config/sandboxConfig.ts)
- [packages/cli/src/ui/hooks/useGitBranchName.test.tsx](packages/cli/src/ui/hooks/useGitBranchName.test.tsx)
- [packages/cli/src/ui/hooks/useGitBranchName.ts](packages/cli/src/ui/hooks/useGitBranchName.ts)
- [packages/cli/src/utils/ideBridge.test.ts](packages/cli/src/utils/ideBridge.test.ts)
- [packages/cli/src/utils/ideBridge.ts](packages/cli/src/utils/ideBridge.ts)
- [packages/cli/src/utils/ideBridgeHelper.ts](packages/cli/src/utils/ideBridgeHelper.ts)
- [packages/cli/src/utils/sandbox-macos-permissive-open.sb](packages/cli/src/utils/sandbox-macos-permissive-open.sb)
- [packages/cli/src/utils/sandbox-macos-permissive-proxied.sb](packages/cli/src/utils/sandbox-macos-permissive-proxied.sb)
- [packages/cli/src/utils/sandbox-macos-profiles.test.ts](packages/cli/src/utils/sandbox-macos-profiles.test.ts)
- [packages/cli/src/utils/sandbox-macos-restrictive-open.sb](packages/cli/src/utils/sandbox-macos-restrictive-open.sb)
- [packages/cli/src/utils/sandbox-macos-restrictive-proxied.sb](packages/cli/src/utils/sandbox-macos-restrictive-proxied.sb)
- [packages/cli/src/utils/sandbox-macos-strict-open.sb](packages/cli/src/utils/sandbox-macos-strict-open.sb)
- [packages/cli/src/utils/sandbox-macos-strict-proxied.sb](packages/cli/src/utils/sandbox-macos-strict-proxied.sb)
- [packages/cli/src/utils/sandbox.test.ts](packages/cli/src/utils/sandbox.test.ts)
- [packages/cli/src/utils/sandbox.ts](packages/cli/src/utils/sandbox.ts)
- [packages/cli/src/utils/sandboxBuiltinProfiles.ts](packages/cli/src/utils/sandboxBuiltinProfiles.ts)
- [packages/cli/src/utils/sandboxUtils.test.ts](packages/cli/src/utils/sandboxUtils.test.ts)
- [packages/cli/src/utils/sandboxUtils.ts](packages/cli/src/utils/sandboxUtils.ts)
- [packages/core/src/ide/ide-client.sandbox.test.ts](packages/core/src/ide/ide-client.sandbox.test.ts)
- [packages/core/src/ide/ide-connection-utils.test.ts](packages/core/src/ide/ide-connection-utils.test.ts)
- [packages/core/src/ide/ide-connection-utils.ts](packages/core/src/ide/ide-connection-utils.ts)
- [packages/core/src/sandbox/linux/LinuxSandboxManager.test.ts](packages/core/src/sandbox/linux/LinuxSandboxManager.test.ts)
- [packages/core/src/sandbox/linux/LinuxSandboxManager.ts](packages/core/src/sandbox/linux/LinuxSandboxManager.ts)
- [packages/core/src/sandbox/linux/bwrapArgsBuilder.test.ts](packages/core/src/sandbox/linux/bwrapArgsBuilder.test.ts)
- [packages/core/src/sandbox/linux/bwrapArgsBuilder.ts](packages/core/src/sandbox/linux/bwrapArgsBuilder.ts)
- [packages/core/src/sandbox/macos/MacOsSandboxManager.test.ts](packages/core/src/sandbox/macos/MacOsSandboxManager.test.ts)
- [packages/core/src/sandbox/macos/MacOsSandboxManager.ts](packages/core/src/sandbox/macos/MacOsSandboxManager.ts)
- [packages/core/src/sandbox/macos/baseProfile.ts](packages/core/src/sandbox/macos/baseProfile.ts)
- [packages/core/src/sandbox/macos/seatbeltArgsBuilder.test.ts](packages/core/src/sandbox/macos/seatbeltArgsBuilder.test.ts)
- [packages/core/src/sandbox/macos/seatbeltArgsBuilder.ts](packages/core/src/sandbox/macos/seatbeltArgsBuilder.ts)
- [packages/core/src/sandbox/windows/GeminiSandbox.cs](packages/core/src/sandbox/windows/GeminiSandbox.cs)
- [packages/core/src/sandbox/windows/WindowsSandboxManager.test.ts](packages/core/src/sandbox/windows/WindowsSandboxManager.test.ts)
- [packages/core/src/sandbox/windows/WindowsSandboxManager.ts](packages/core/src/sandbox/windows/WindowsSandboxManager.ts)
- [packages/core/src/services/sandboxManager.integration.test.ts](packages/core/src/services/sandboxManager.integration.test.ts)
- [packages/core/src/services/sandboxManager.test.ts](packages/core/src/services/sandboxManager.test.ts)
- [packages/core/src/services/sandboxManager.ts](packages/core/src/services/sandboxManager.ts)
- [scripts/build_sandbox.js](scripts/build_sandbox.js)

</details>



Sandbox environments isolate Gemini CLI tool execution to minimize risk to your host system. When enabled, file operations, shell commands, and network requests run inside a restricted environment with limited access to your filesystem and network.

Gemini CLI supports several sandbox implementations:
- **macOS Seatbelt**: Uses macOS's built-in `sandbox-exec` mechanism with customizable profiles [packages/cli/src/utils/sandbox.ts:196-224]().
- **Linux Bubblewrap (`bwrap`)**: Provides unprivileged container-like isolation using namespaces and seccomp [packages/core/src/sandbox/linux/LinuxSandboxManager.ts:144-149]().
- **Windows Native**: Uses Restricted Tokens, Job Objects, and Low Integrity levels via a C# helper `GeminiSandbox.exe` [packages/core/src/sandbox/windows/WindowsSandboxManager.ts:61-65]().
- **Container-based (Docker/Podman)**: Runs the entire CLI session inside a Docker or Podman container [packages/cli/src/utils/sandbox.ts:55-125]().
- **gVisor (`runsc`)**: Provides strong isolation on Linux by running containers inside a user-space kernel [packages/cli/src/config/sandboxConfig.ts:73-78]().
- **LXC/LXD**: Full-system container sandboxing for tools requiring a complete Linux system [packages/cli/src/config/sandboxConfig.ts:121-124]().

Sources: [packages/cli/src/config/sandboxConfig.ts:61-124](), [packages/cli/src/utils/sandbox.ts:196-224](), [packages/core/src/sandbox/linux/LinuxSandboxManager.ts:144-149](), [packages/core/src/sandbox/windows/WindowsSandboxManager.ts:61-65]()

## When to Use Sandboxing

| Scenario | Recommended Mode |
|----------|------------------|
| Untrusted code generation or analysis | Container-based (`docker`/`podman`/`runsc`) [packages/cli/src/config/sandboxConfig.ts:73-78]() |
| Working with sensitive host files | OS-Native (`sandbox-exec`/`bwrap`/`windows-native`) [packages/cli/src/config/sandboxConfig.ts:160-163]() |
| CI/CD automation | Container-based (reproducible) [Dockerfile:42-98]() |
| Testing tool behavior | Container-based (isolated) [packages/cli/src/utils/sandbox.ts:55-125]() |
| Building system packages | `lxc` [packages/cli/src/config/sandboxConfig.ts:121-124]() |

Sources: [packages/cli/src/config/sandboxConfig.ts:61-124](), [packages/cli/src/utils/sandbox.ts:55-125](), [Dockerfile:42-98]()

## Quick Start

### Container-based (Docker/Podman)

Set the `GEMINI_SANDBOX` environment variable or use the `--sandbox` flag:

```bash
# Using Docker
export GEMINI_SANDBOX=docker
gemini -p "run the test suite"

# Using the command flag
gemini --sandbox -p "analyze the code structure"
```
Sources: [packages/cli/src/config/sandboxConfig.ts:126-151](), [packages/cli/src/utils/sandbox.ts:55-125]()

### OS-Native Sandboxing

```bash
# macOS (Seatbelt)
export GEMINI_SANDBOX=sandbox-exec
gemini

# Linux (Bubblewrap - automatically selected if bwrap is installed)
export GEMINI_SANDBOX=true
gemini

# Windows (Native Helper)
export GEMINI_SANDBOX=windows-native
gemini
```
Sources: [packages/cli/src/config/sandboxConfig.ts:52-110](), [packages/core/src/sandbox/windows/WindowsSandboxManager.ts:61-72]()

---

## How Sandboxing Works

When sandboxing is enabled, the initial Gemini CLI process acts as a launcher via `start_sandbox` [packages/cli/src/utils/sandbox.ts:120-125](). It spawns a new child process running the same CLI binary inside the isolated environment, then exits. The sandboxed child inherits standard I/O streams.

### Sandbox Configuration Loading
The `loadSandboxConfig` function [packages/cli/src/config/sandboxConfig.ts:126-168]() resolves the configuration by checking:
1. Command line arguments (`argv.sandbox`).
2. `settings.json` (`settings.tools.sandbox`).
3. Environment variables (`GEMINI_SANDBOX`).

The `getSandboxCommand` helper [packages/cli/src/config/sandboxConfig.ts:43-124]() handles auto-detection:
- On macOS, it prefers `sandbox-exec` if available [packages/cli/src/config/sandboxConfig.ts:104-105]().
- On other platforms, it checks for `docker` or `podman` if `sandbox: true` is set [packages/cli/src/config/sandboxConfig.ts:106-110]().
- `runsc`, `lxc`, and `windows-native` must be explicitly specified [packages/cli/src/config/sandboxConfig.ts:72-85]().

### Execution Flow and Entity Mapping
The system maps high-level sandbox requests to platform-specific managers and execution parameters.

Title: Sandbox Entity Mapping
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserReq[""Run tool with security policy""]
        Policy[""Read-only workspace policy""]
    end

    subgraph "CodeEntitySpace"
        S_Req["SandboxRequest"]
        S_Pol["ExecutionPolicy"]
        S_Mgr["SandboxManager"]
        
        Mac_M["MacOsSandboxManager"]
        Lin_M["LinuxSandboxManager"]
        Win_M["WindowsSandboxManager"]
        
        S_Cmd["SandboxedCommand"]
    end

    UserReq --> S_Req
    Policy --> S_Pol
    S_Req --> S_Mgr
    
    S_Mgr -- "implements" --> Mac_M
    S_Mgr -- "implements" --> Lin_M
    S_Mgr -- "implements" --> Win_M
    
    Mac_M -- "prepareCommand()" --> S_Cmd
    Lin_M -- "prepareCommand()" --> S_Cmd
    Win_M -- "prepareCommand()" --> S_Cmd
```
Sources: [packages/core/src/services/sandboxManager.ts:120-148](), [packages/core/src/sandbox/macos/MacOsSandboxManager.ts:46-49](), [packages/core/src/sandbox/linux/LinuxSandboxManager.ts:144-149](), [packages/core/src/sandbox/windows/WindowsSandboxManager.ts:61-72]()

---

## Native Sandbox Managers

### Linux (Bubblewrap)
The `LinuxSandboxManager` [packages/core/src/sandbox/linux/LinuxSandboxManager.ts:144-149]() uses `bwrap` to create a new namespace.
- **Seccomp**: Generates a BPF filter via `getSeccompBpfPath` to block dangerous syscalls like `ptrace` [packages/core/src/sandbox/linux/LinuxSandboxManager.ts:50-115]().
- **Mounts**: The `buildBwrapArgs` utility selectively binds the `workspace` and additional paths [packages/core/src/sandbox/linux/LinuxSandboxManager.ts:41]().
- **Environment**: Sanitizes variables via `sanitizeEnvironment` [packages/core/src/services/environmentSanitization.ts:19-22]().

### macOS (Seatbelt)
The `MacOsSandboxManager` [packages/core/src/sandbox/macos/MacOsSandboxManager.ts:46-49]() uses `/usr/bin/sandbox-exec`.
- **Profiles**: Resolves `.sb` files via `buildSeatbeltProfile` [packages/core/src/sandbox/macos/MacOsSandboxManager.ts:24]().
- **Parameterization**: Passes host paths (`TARGET_DIR`, `HOME_DIR`) as definitions to the scheme-based profile when using the CLI launcher [packages/cli/src/utils/sandbox.ts:196-224]().

### Windows (Native)
The `WindowsSandboxManager` [packages/core/src/sandbox/windows/WindowsSandboxManager.ts:61-72]() utilizes a native helper `GeminiSandbox.exe` [packages/core/src/sandbox/windows/WindowsSandboxManager.ts:62]().
- **Isolation**: Uses Restricted Tokens and Job Objects to limit process privileges [packages/core/src/sandbox/windows/WindowsSandboxManager.ts:57-60]().
- **Integrity**: Runs tools at "Low Integrity" level to prevent modification of system files [packages/core/src/sandbox/windows/WindowsSandboxManager.ts:58]().
- **Compilation**: If the binary is missing, it attempts to compile `GeminiSandbox.cs` using `csc.exe` [packages/core/src/sandbox/windows/WindowsSandboxManager.ts:108-194]().

Sources: [packages/core/src/sandbox/linux/LinuxSandboxManager.ts:41-115](), [packages/core/src/sandbox/macos/MacOsSandboxManager.ts:24-49](), [packages/core/src/sandbox/windows/WindowsSandboxManager.ts:57-194](), [packages/cli/src/utils/sandbox.ts:196-224]()

---

## Container-Based Sandboxing (Docker/Podman/runsc)

Container sandboxing wraps the CLI in a fresh, disposable container instance.

Title: Container Sandbox Execution Flow
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserStart[""User initiates sandbox session""]
    end

    subgraph "CodeEntitySpace"
        StartFn["start_sandbox()"]
        LoadCfg["loadSandboxConfig()"]
        GetContainerPath["getContainerPath()"]
        SpawnProc["spawn()"]
        
        M1["WorkspaceMount"]
        M2["GeminiDirMount"]
    end

    UserStart --> StartFn
    StartFn --> LoadCfg
    LoadCfg --> GetContainerPath
    GetContainerPath --> SpawnProc
    SpawnProc --> M1
    SpawnProc --> M2
```
Sources: [packages/cli/src/utils/sandbox.ts:120-125](), [packages/cli/src/config/sandboxConfig.ts:126-168](), [packages/cli/src/utils/sandboxUtils.ts:34-45]()

### Image Management
The CLI uses a default image URI defined in the package configuration [packages/cli/src/config/sandboxConfig.ts:153-158]().
- **Custom Images**: Specified via `GEMINI_SANDBOX_IMAGE` or settings [packages/cli/src/config/sandboxConfig.ts:155]().
- **Dockerfile**: The project provides a `Dockerfile` based on `node:20-slim` containing essential development tools (`git`, `gh`, `ripgrep`, etc.) [Dockerfile:42-71]().

Sources: [packages/cli/src/config/sandboxConfig.ts:126-168](), [Dockerfile:42-71]()

---

## Security Policies

### File Protection
The system identifies sensitive files that must be protected or hidden:
- **Governance Files**: `.gitignore`, `.git`, and `.geminiignore` are write-protected via `GOVERNANCE_FILES` [packages/core/src/services/sandboxManager.ts:198-202]().
- **Secret Files**: `.env` and `.env.*` patterns are identified via `SECRET_FILES` [packages/core/src/services/sandboxManager.ts:208-223]() and can be hidden using `findSecretFiles` [packages/core/src/services/sandboxManager.ts:16-16]().

### Environment Sanitization
The `sanitizeEnvironment` function [packages/core/src/services/environmentSanitization.ts:19-22]() scrubs sensitive tokens before passing the environment to the sandboxed process [packages/core/src/sandbox/linux/LinuxSandboxManager.ts:21-24]().

### Network Isolation
If `networkAccess` is false, the sandbox is created without network access [packages/core/src/services/sandboxManager.ts:83](). On Linux, this is handled by namespace unsharing [packages/core/src/sandbox/linux/LinuxSandboxManager.ts:144-149]().

Sources: [packages/core/src/services/sandboxManager.ts:16-223](), [packages/core/src/sandbox/linux/LinuxSandboxManager.ts:21-149]()

---

## Configuration Reference

| Environment Variable | Description |
|----------------------|-------------|
| `GEMINI_SANDBOX` | Enable sandbox (`true`, `docker`, `podman`, `sandbox-exec`, `runsc`, `lxc`, `windows-native`) [packages/cli/src/config/sandboxConfig.ts:51-52](). |
| `GEMINI_SANDBOX_IMAGE`| Custom container image URI [packages/cli/src/config/sandboxConfig.ts:155](). |
| `SEATBELT_PROFILE` | macOS Seatbelt profile name (default: `permissive-open`) [packages/cli/src/utils/sandbox.ts:204-204](). |
| `GEMINI_SANDBOX_PROXY_COMMAND` | Command to start a proxy for the sandbox [packages/cli/src/utils/sandbox.ts:41-42](). |

Sources: [packages/cli/src/config/sandboxConfig.ts:43-168](), [packages/cli/src/utils/sandbox.ts:41-204]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tools/mcp-server.md](docs/tools/mcp-server.md)
- [packages/a2a-server/src/commands/init.ts](packages/a2a-server/src/commands/init.ts)
- [packages/cli/src/ui/commands/chatCommand.test.ts](packages/cli/src/ui/commands/chatCommand.test.ts)
- [packages/cli/src/ui/commands/chatCommand.ts](packages/cli/src/ui/commands/chatCommand.ts)
- [packages/cli/src/ui/commands/initCommand.test.ts](packages/cli/src/ui/commands/initCommand.test.ts)
- [packages/cli/src/ui/commands/initCommand.ts](packages/cli/src/ui/commands/initCommand.ts)
- [packages/cli/src/ui/commands/mcpCommand.test.ts](packages/cli/src/ui/commands/mcpCommand.test.ts)
- [packages/cli/src/ui/commands/mcpCommand.ts](packages/cli/src/ui/commands/mcpCommand.ts)
- [packages/cli/src/ui/commands/restoreCommand.test.ts](packages/cli/src/ui/commands/restoreCommand.test.ts)
- [packages/cli/src/ui/commands/restoreCommand.ts](packages/cli/src/ui/commands/restoreCommand.ts)
- [packages/core/src/core/logger.test.ts](packages/core/src/core/logger.test.ts)
- [packages/core/src/core/logger.ts](packages/core/src/core/logger.ts)
- [packages/core/src/mcp/oauth-callback-iss-handling.test.ts](packages/core/src/mcp/oauth-callback-iss-handling.test.ts)
- [packages/core/src/mcp/oauth-provider.test.ts](packages/core/src/mcp/oauth-provider.test.ts)
- [packages/core/src/mcp/oauth-provider.ts](packages/core/src/mcp/oauth-provider.ts)
- [packages/core/src/mcp/oauth-utils.test.ts](packages/core/src/mcp/oauth-utils.test.ts)
- [packages/core/src/mcp/oauth-utils.ts](packages/core/src/mcp/oauth-utils.ts)
- [packages/core/src/tools/mcp-client-manager.test.ts](packages/core/src/tools/mcp-client-manager.test.ts)
- [packages/core/src/tools/mcp-client-manager.ts](packages/core/src/tools/mcp-client-manager.ts)
- [packages/core/src/tools/mcp-client.test.ts](packages/core/src/tools/mcp-client.test.ts)
- [packages/core/src/tools/mcp-client.ts](packages/core/src/tools/mcp-client.ts)
- [packages/core/src/tools/mcp-tool.test.ts](packages/core/src/tools/mcp-tool.test.ts)
- [packages/core/src/tools/mcp-tool.ts](packages/core/src/tools/mcp-tool.ts)
- [packages/core/src/tools/tool-registry.test.ts](packages/core/src/tools/tool-registry.test.ts)
- [packages/core/src/tools/tool-registry.ts](packages/core/src/tools/tool-registry.ts)
- [packages/core/src/utils/oauth-flow.test.ts](packages/core/src/utils/oauth-flow.test.ts)
- [packages/core/src/utils/oauth-flow.ts](packages/core/src/utils/oauth-flow.ts)

</details>



This page guides users through configuring and using Model Context Protocol (MCP) servers to extend Gemini CLI with custom tools, resources, and prompts. MCP servers enable integration with external systems, APIs, databases, and specialized workflows beyond the built-in capabilities.

For internal architecture details, see [MCP Server Management](#5.3). For information about built-in tools, see [Built-in Tools](#3.4).

## What is MCP Server Integration

MCP (Model Context Protocol) is a standardized protocol that allows Gemini CLI to discover and use tools, resources, and prompts from external server processes. When you configure an MCP server, Gemini CLI:

1.  Establishes a connection using one of three transport mechanisms (Stdio, SSE, or Streamable HTTP) [packages/core/src/tools/mcp-client.ts:15-23]().
2.  Discovers available tools, prompts, and resources from the server [packages/core/src/tools/mcp-client.ts:188-210]().
3.  Makes them available to the Gemini model during conversations [packages/core/src/tools/mcp-client-manager.ts:37-87]().
4.  Routes tool calls and resource requests to the appropriate server [packages/core/src/tools/mcp-tool.ts:156-190]().

Each MCP server runs as a separate process or remote service and communicates with Gemini CLI through a standardized protocol.

Sources: [docs/tools/mcp-server.md:1-25](), [packages/core/src/tools/mcp-client.ts:15-23]()

## Core Architecture

### MCP Integration Architecture

```mermaid
graph TB
    subgraph "User Configuration"
        SettingsJSON["settings.json<br/>mcpServers config"]
        ExtensionMCP["Extension MCP<br/>Contributed servers"]
    end
    
    subgraph "Discovery & Management (packages/core/src/tools)"
        Manager["McpClientManager<br/>packages/core/src/tools/mcp-client-manager.ts"]
        Client["McpClient<br/>packages/core/src/tools/mcp-client.ts"]
    end
    
    subgraph "Transport Layer"
        StdioT["StdioClientTransport<br/>Local subprocess"]
        SSET["SSEClientTransport<br/>Server-sent events"]
        HTTPT["StreamableHTTPClientTransport<br/>HTTP streaming"]
    end
    
    subgraph "Discovered Capabilities"
        ToolReg["ToolRegistry<br/>packages/core/src/tools/tool-registry.ts"]
        PromptReg["PromptRegistry<br/>Prompt Registry"]
        ResourceReg["ResourceRegistry<br/>Resource Registry"]
        
        MCPTool["DiscoveredMCPTool<br/>packages/core/src/tools/mcp-tool.ts"]
        MCPPrompt["DiscoveredMCPPrompt<br/>Prompt Definition"]
        MCPResource["MCPResource<br/>Resource Definition"]
    end
    
    subgraph "Runtime Usage"
        Model["Gemini Model"]
        ToolCall["Tool Execution<br/>callTool()"]
        ResourceRead["Resource Access<br/>resources/read"]
    end
    
    SettingsJSON --> Manager
    ExtensionMCP --> Manager
    Manager --> Client
    Client --> StdioT
    Client --> SSET
    Client --> HTTPT
    
    Client --> ToolReg
    Client --> PromptReg
    Client --> ResourceReg
    
    ToolReg --> MCPTool
    PromptReg --> MCPPrompt
    ResourceReg --> MCPResource
    
    Model --> ToolCall
    ToolCall --> MCPTool
    Model --> ResourceRead
    ResourceRead --> MCPResource
```

This diagram bridges natural language concepts to concrete code entities, mapping management routines to `McpClientManager` [packages/core/src/tools/mcp-client-manager.ts:37-87]() and client connections to `McpClient` [packages/core/src/tools/mcp-client.ts:153-180]().

Sources: [packages/core/src/tools/mcp-client-manager.ts:37-100](), [packages/core/src/tools/mcp-client.ts:147-345](), [packages/core/src/tools/mcp-tool.ts:154-215]()

## Configuration in settings.json

MCP servers are configured in the `mcpServers` object of your `settings.json` file. Each server is identified by a unique name (the key) and a configuration object (the value).

### Basic Configuration Structure

```json
{
  "mcpServers": {
    "server-name": {
      "command": "path/to/server",
      "args": ["--option", "value"],
      "env": {
        "API_KEY": "$MY_TOKEN"
      },
      "trust": false,
      "timeout": 600000
    }
  }
}
```

The configuration is represented by the `MCPServerConfig` interface [packages/core/src/config/config.ts:46-48]() with these properties:

| Property | Type | Description |
|----------|------|-------------|
| `command` | string | Path to executable for Stdio transport |
| `url` | string | SSE endpoint URL (e.g., `http://localhost:8080/sse`) |
| `httpUrl` | string | HTTP streaming endpoint URL |
| `args` | string[] | Command-line arguments for Stdio transport |
| `env` | object | Environment variables for the server process |
| `headers` | object | Custom HTTP headers for network transports |
| `cwd` | string | Working directory for Stdio transport |
| `timeout` | number | Request timeout in milliseconds (default: 600000) |
| `trust` | boolean | When true, bypasses tool call confirmations |
| `includeTools` | string[] | Allowlist of tool names to enable |
| `excludeTools` | string[] | Blocklist of tool names to exclude |

Sources: [docs/tools/mcp-server.md:130-190]()

### Transport Mechanisms

The `createTransport()` function selects the appropriate transport based on configuration properties [packages/core/src/tools/mcp-client.ts:15-25]():

*   **Stdio**: Used when `command` is specified, spawns a local subprocess via `StdioClientTransport` [packages/core/src/tools/mcp-client.ts:19-19]().
*   **SSE**: Used when `url` is specified, connects to Server-Sent Events endpoint via `SSEClientTransport` [packages/core/src/tools/mcp-client.ts:16-18]().
*   **HTTP**: Used when `httpUrl` is specified, uses `StreamableHTTPClientTransport` [packages/core/src/tools/mcp-client.ts:21-23]().

Sources: [packages/core/src/tools/mcp-client.ts:15-25]()

### Environment Variable Expansion

Environment variables in the `env` block are automatically expanded using `expandEnvVars()` [packages/core/src/tools/mcp-client.ts:92-92]():

```json
{
  "env": {
    "API_KEY": "$MY_EXTERNAL_TOKEN",
    "LOG_LEVEL": "${LOG_LEVEL}",
    "TEMP_DIR": "%TEMP%"
  }
}
```

Supported syntax:
*   POSIX/Bash: `$VARIABLE_NAME` or `${VARIABLE_NAME}` (all platforms)
*   Windows: `%VARIABLE_NAME%` (Windows only)

The `sanitizeEnvironment()` function [packages/core/src/tools/mcp-client.ts:88-91]() redacts sensitive variables from the base environment to prevent credential leakage. Only explicitly configured variables in the `env` block are passed to the MCP server.

Sources: [packages/core/src/tools/mcp-client.ts:88-92](), [docs/tools/mcp-server.md:189-244]()

## Discovery Process

### MCP Discovery Flow

```mermaid
sequenceDiagram
    participant Config as settings.json
    participant Manager as McpClientManager
    participant Client as McpClient
    participant Transport as Transport
    participant Server as ServerProcess
    participant Registry as ToolRegistry
    
    Config->>Manager: startConfiguredMcpServers()
    Manager->>Manager: canLoadServer()
    Manager->>Client: new McpClient()
    Client->>Transport: createTransport()
    Client->>Server: connect()
    Server-->>Client: ConnectionEstablished
    
    Client->>Server: listTools()
    Server-->>Client: ToolSchemas
    Client->>Server: listPrompts()
    Server-->>Client: PromptDefinitions
    Client->>Server: resources/list
    Server-->>Client: ResourceList
    
    Client->>Registry: registerTool(DiscoveredMCPTool)
    Client->>Registry: registerPrompt(DiscoveredMCPPrompt)
    Client->>Registry: setResourcesForServer()
    
    Registry-->>Manager: DiscoveryCompleted
    Manager->>Config: refreshMcpContext()
```

When `McpClientManager.startConfiguredMcpServers()` is called [packages/core/src/tools/mcp-client-manager.ts:37-87](), it:

1.  Iterates through each entry in `mcpServers` configuration.
2.  Checks if the server is allowed via `canLoadServer()` [packages/cli/src/config/mcp/mcpServerEnablement.ts:100-179]().
3.  Creates a `McpClient` instance for each allowed server [packages/core/src/tools/mcp-client.ts:153-180]().
4.  Calls `client.connect()` to establish the transport connection [packages/core/src/tools/mcp-client.ts:189-198]().
5.  Fetches tools, prompts, and resources during discovery phases.
6.  Registers discovered capabilities in their respective registries [packages/core/src/tools/mcp-client.ts:141-145]().
7.  Triggers context refresh functions to update the content generator.

The `MCPDiscoveryState` enum tracks the overall state [packages/core/src/tools/mcp-client.ts:127-134]():
*   `NOT_STARTED`: Initial state.
*   `IN_PROGRESS`: During discovery.
*   `COMPLETED`: All servers processed.

Sources: [packages/core/src/tools/mcp-client-manager.ts:37-100](), [packages/core/src/tools/mcp-client.ts:127-198](), [packages/cli/src/config/mcp/mcpServerEnablement.ts:100-179]()

### Tool Name Qualification

The `formatMcpToolName()` function combines server and tool names with the `mcp_` prefix [packages/core/src/tools/mcp-tool.ts:82-95](). The `generateValidName()` function ensures compliance with Gemini API requirements by formatting identifiers correctly [packages/core/src/tools/mcp-tool.test.ts:54-85]().

Sources: [packages/core/src/tools/mcp-tool.ts:82-95](), [packages/core/src/tools/mcp-tool.test.ts:54-85]()

## Using MCP Tools

Once discovered, MCP tools appear in the Gemini model's available function declarations. The model can call them during conversations.

### Tool Execution Pipeline

```mermaid
sequenceDiagram
    participant Model as GeminiModel
    participant Scheduler as CoreToolScheduler
    participant Policy as PolicyEngine
    participant Tool as DiscoveredMCPTool
    participant Invocation as DiscoveredMCPToolInvocation
    participant Server as McpClient
    
    Model->>Scheduler: FunctionCallRequest
    Scheduler->>Tool: build(params)
    Tool->>Invocation: new DiscoveredMCPToolInvocation()
    
    Scheduler->>Policy: check(invocation)
    alt Requires confirmation
        Policy->>Invocation: getConfirmationDetails()
        Invocation-->>Policy: ToolMcpConfirmationDetails
        Policy-->>Scheduler: ASK_USER
    else Auto-approved or trusted
        Policy-->>Scheduler: ALLOW
    end
    
    Scheduler->>Invocation: execute(signal)
    Invocation->>Server: callTool(FunctionCall)
    Server-->>Invocation: PartResponse[]
    Invocation-->>Scheduler: ToolResult
    Scheduler-->>Model: FunctionResponse
```

When the model requests an MCP tool:

1.  `CoreToolScheduler` receives the function call [packages/core/src/tools/tool-registry.ts:43-166]().
2.  Retrieves `DiscoveredMCPTool` from `ToolRegistry` [packages/core/src/tools/tool-registry.ts:168-213]().
3.  Creates a `DiscoveredMCPToolInvocation` via `tool.build(params)` [packages/core/src/tools/mcp-tool.ts:156-190]().
4.  `PolicyEngine` checks approval requirements via `shouldConfirmExecute()` [packages/core/src/tools/mcp-tool.ts:199-231]().
5.  If confirmation needed, displays `ToolMcpConfirmationDetails` dialog [packages/core/src/tools/mcp-tool.ts:218-225]().
6.  On approval, calls `invocation.execute()` [packages/core/src/tools/mcp-tool.ts:156-190]().
7.  Invocation executes against the target server and transforms responses into standard `ToolResult` structures [packages/core/src/tools/tool-registry.ts:143-165]().

Sources: [packages/core/src/tools/tool-registry.ts:43-166](), [packages/core/src/tools/mcp-tool.ts:156-231]()

### Tool Confirmation

The `DiscoveredMCPToolInvocation.getConfirmationDetails()` method implements confirmation logic [packages/core/src/tools/mcp-tool.ts:201-224]():

```typescript
// Confirmation skipped if:
// 1. Server is trusted (config.trust = true) AND in trusted folder [mcp-tool.ts:207]
// 2. Server or tool already allowlisted in session [mcp-tool.ts:211-216]

interface ToolMcpConfirmationDetails {
  type: 'mcp',
  serverName: string,
  toolName: string,
  toolDisplayName: string,
  toolArgs: Record<string, unknown>,
  onConfirm: (outcome: ToolConfirmationOutcome) => Promise<void>
}
```

Confirmation outcomes:
*   `ProceedOnce`: Execute this time only.
*   `ProceedAlwaysServer`: Allow all tools from this server (session-only).
*   `ProceedAlwaysTool`: Allow this specific tool (session-only).
*   `Cancel`: Block execution.

Sources: [packages/core/src/tools/mcp-tool.ts:192-231]()

## Using MCP Resources

MCP resources provide contextual data that can be referenced in conversations using `@` syntax.

### Resource Registry System

Resources are discovered via `client.listResources()` and stored in `ResourceRegistry`:

*   Each `MCPResource` includes `serverName`, `uri`, `name`, `description`, `mimeType` [packages/core/src/tools/mcp-client-manager.ts:27-30]().
*   Resources are registered via `setResourcesForServer(serverName, resources)` [packages/core/src/tools/mcp-client-manager.test.ts:51-53]().
*   The `@` completion menu displays resources alongside local files.
*   Format: `@servername:resource-uri`.
*   Selection triggers `McpClient.readResource(uri)` which calls `resources/read` on the server [packages/core/src/tools/mcp-client.ts:27-41]().

Sources: [packages/core/src/tools/mcp-client-manager.ts:27-30](), [packages/core/src/tools/mcp-client.ts:27-41](), [packages/core/src/tools/mcp-client-manager.test.ts:51-53]()

## Using MCP Prompts

MCP prompts are template-based queries that can be invoked with parameters. `DiscoveredMCPPrompt` objects wrap server prompts, providing an `invoke` method to fetch prompt results dynamically [packages/core/src/tools/mcp-client.ts:101-104]().

Sources: [packages/core/src/tools/mcp-client.ts:101-104]()

## Management Commands

### `/mcp list`

Displays all configured MCP servers with their status [packages/cli/src/ui/commands/mcpCommand.ts:177-213]():

```
Configured MCP servers:
  - github: npx @modelcontextprotocol/server-github (stdio) - Connected
  - database: postgres://localhost:5432 (sse) - Connected
```

Status is tracked by the `MCPServerStatus` enum [packages/core/src/tools/mcp-client.ts:109-122]():
*   `DISCONNECTED`: Not connected or error occurred.
*   `DISCONNECTING`: Actively disconnecting.
*   `CONNECTING`: Connection in progress.
*   `CONNECTED`: Ready to use.
*   `BLOCKED`: Blocked by admin configuration.
*   `DISABLED`: Disabled due to untrusted folder or user setting.

Sources: [packages/core/src/tools/mcp-client.ts:109-122](), [packages/cli/src/ui/commands/mcpCommand.ts:177-213]()

### Authentication Management

The CLI supports several commands for managing server connectivity and authentication:
*   `gemini mcp add`: Adds a new server to `settings.json`.
*   `gemini mcp remove`: Removes a server.
*   `gemini mcp enable`/`disable`: Toggles server status.

For servers requiring OAuth:
1.  Initiates `MCPOAuthProvider` flow [packages/core/src/mcp/oauth-provider.ts:90-95]().
2.  Stores tokens in `MCPOAuthTokenStorage` [packages/core/src/mcp/oauth-token-storage.ts:11-11]().
3.  Uses stored credentials to inject tokens into requests [packages/core/src/mcp/oauth-provider.ts:91-95]().

Sources: [packages/core/src/mcp/oauth-provider.ts:90-95](), [packages/core/src/mcp/oauth-token-storage.ts:11-11]()

## Authentication Providers

All providers implement authentication logic for network transports [packages/core/src/tools/mcp-client.ts:49-50]():

*   **GoogleCredentialProvider**: Uses Application Default Credentials (ADC) via `google-auth-library` [packages/core/src/tools/mcp-client.ts:49-49]().
*   **ServiceAccountImpersonationProvider**: Generates ID tokens by impersonating a service account for a specific target audience [packages/core/src/tools/mcp-client.ts:50-50]().
*   **MCPOAuthProvider**: Handles standard OAuth2 flows with browser-based authorization [packages/core/src/mcp/oauth-provider.ts:90-95]().

Sources: [packages/core/src/tools/mcp-client.ts:49-50](), [packages/core/src/mcp/oauth-provider.ts:90-95]()

## Troubleshooting

### Connection Issues

If MCP server fails to connect:
1.  Check `McpClientManager.getLastError(serverName)` for error details [packages/core/src/tools/mcp-client-manager.ts:103-105]().
2.  Verify transport configuration (command path, URL, ports).
3.  Diagnostic information is emitted via `emitDiagnostic()` [packages/core/src/tools/mcp-client-manager.ts:111-120]().

Sources: [packages/core/src/tools/mcp-client-manager.ts:103-120]()

### Discovery Failures

If tools/resources are not appearing:
1.  Check `getDiscoveryState()` returns `COMPLETED` [packages/core/src/tools/mcp-client-manager.ts:44-46]().
2.  Ensure folder is trusted (discovery is blocked in untrusted folders for stdio servers).
3.  Check if server is blocked via `getBlockedMcpServers()` [packages/core/src/tools/mcp-client-manager.ts:162-164]().

Sources: [packages/core/src/tools/mcp-client-manager.ts:44-46](), [packages/core/src/tools/mcp-client-manager.ts:162-164]()

---

# Page: Non-Interactive Mode

# Non-Interactive Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/checkpointing.md](docs/cli/checkpointing.md)
- [docs/cli/enterprise.md](docs/cli/enterprise.md)
- [docs/ide-integration/ide-companion-spec.md](docs/ide-integration/ide-companion-spec.md)
- [integration-tests/json-output.france.responses](integration-tests/json-output.france.responses)
- [integration-tests/json-output.session-id.responses](integration-tests/json-output.session-id.responses)
- [integration-tests/json-output.test.ts](integration-tests/json-output.test.ts)
- [packages/cli/src/nonInteractiveCli.test.ts](packages/cli/src/nonInteractiveCli.test.ts)
- [packages/cli/src/nonInteractiveCli.ts](packages/cli/src/nonInteractiveCli.ts)
- [packages/cli/src/nonInteractiveCliAgentSession.test.ts](packages/cli/src/nonInteractiveCliAgentSession.test.ts)
- [packages/cli/src/nonInteractiveCliAgentSession.ts](packages/cli/src/nonInteractiveCliAgentSession.ts)
- [packages/cli/src/utils/cleanup.test.ts](packages/cli/src/utils/cleanup.test.ts)
- [packages/cli/src/utils/cleanup.ts](packages/cli/src/utils/cleanup.ts)
- [packages/cli/src/utils/errors.ts](packages/cli/src/utils/errors.ts)
- [packages/cli/src/utils/formatError.test.ts](packages/cli/src/utils/formatError.test.ts)
- [packages/cli/src/utils/formatError.ts](packages/cli/src/utils/formatError.ts)
- [packages/cli/src/validateNonInterActiveAuth.test.ts](packages/cli/src/validateNonInterActiveAuth.test.ts)
- [packages/cli/src/validateNonInterActiveAuth.ts](packages/cli/src/validateNonInterActiveAuth.ts)
- [packages/core/src/agent/content-utils.test.ts](packages/core/src/agent/content-utils.test.ts)
- [packages/core/src/agent/content-utils.ts](packages/core/src/agent/content-utils.ts)
- [packages/core/src/agent/legacy-agent-session.test.ts](packages/core/src/agent/legacy-agent-session.test.ts)
- [packages/core/src/agent/legacy-agent-session.ts](packages/core/src/agent/legacy-agent-session.ts)
- [packages/core/src/agent/tool-display-utils.test.ts](packages/core/src/agent/tool-display-utils.test.ts)
- [packages/core/src/agent/tool-display-utils.ts](packages/core/src/agent/tool-display-utils.ts)

</details>



**Purpose**: Non-interactive mode provides a headless, scripting-friendly interface to the Gemini CLI. It accepts a single prompt via command-line arguments (using the `-p` or `--prompt` flag), processes it through the same core systems as interactive mode, and outputs results to `stdout` in various formats (text, JSON, or streaming JSON). This mode is designed for automation, CI/CD pipelines, and programmatic integration. [packages/cli/src/nonInteractiveCli.ts:72-74]()

**Scope**: This document covers the architecture, event processing, output formats, and integration points specific to non-interactive execution. For the interactive REPL interface, see [3.1 Interactive Mode and Basic Usage]().

---

## Architecture Overview

Non-interactive mode executes a single turn of the agent loop, processes all tool calls, and outputs the final result. Depending on configuration, it uses either the standard core loop or the modern agent session abstraction. [packages/cli/src/nonInteractiveCli.ts:75-81]()

### High-Level Execution Flow

```mermaid
graph TB
    CLI["CLIEntry(main.ts)"]
    Check{"isInteractive()"}
    NonInt["runNonInteractive(nonInteractiveCli.ts)"]
    SessionType{"AgentSessionEnabled"}
    Standard["StandardCoreLoop(GeminiClient)"]
    AgentSess["runNonInteractiveAgentSession(nonInteractiveCliAgentSession.ts)"]
    Format["OutputFormatting(JsonFormatter)"]
    Output["stdout / stderr"]
    
    CLI --> Check
    Check -->|false| NonInt
    NonInt --> SessionType
    SessionType -->|No| Standard
    SessionType -->|Yes| AgentSess
    Standard --> Format
    AgentSess --> Format
    Format --> Output
```

Sources: [packages/cli/src/nonInteractiveCli.ts:72-81](), [packages/cli/src/nonInteractiveCliAgentSession.ts:82-88]()

---

## Entry Point and Initialization

The `runNonInteractive()` function in `packages/cli/src/nonInteractiveCli.ts` is the primary entry point. It initializes core services, validates non-interactive authentication via `validateNonInteractiveAuth()`, sets up console patching, and configures `stdin` cancellation handling for TTY environments. [packages/cli/src/nonInteractiveCli.ts:77-105](), [packages/cli/src/validateNonInterActiveAuth.ts:20-25]()

### RunNonInteractiveParams Structure

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | `Config` | Core configuration object with all services [packages/cli/src/nonInteractiveCli.ts:63]() |
| `settings` | `LoadedSettings` | Merged settings from all scopes [packages/cli/src/nonInteractiveCli.ts:64]() |
| `input` | `string` | User's prompt text from `-p` flag [packages/cli/src/nonInteractiveCli.ts:65]() |
| `prompt_id` | `string` | Unique identifier for this execution [packages/cli/src/nonInteractiveCli.ts:66]() |
| `resumedSessionData?` | `ResumedSessionData` | Optional checkpoint data for resumption [packages/cli/src/nonInteractiveCli.ts:67]() |

Sources: [packages/cli/src/nonInteractiveCli.ts:62-68]()

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Entry as runNonInteractive()
    participant Auth as validateNonInteractiveAuth()
    participant Patcher as ConsolePatcher
    participant Events as coreEvents
    participant Scheduler as Scheduler
    participant Client as GeminiClient
    
    Entry->>Auth: validateNonInteractiveAuth()
    Auth-->>Entry: Effective AuthType
    Entry->>Patcher: new ConsolePatcher()
    Entry->>Patcher: patch()
    Note over Patcher: Redirects console.log/error to events
    
    Entry->>Events: on(CoreEvent.UserFeedback)
    Entry->>Scheduler: new Scheduler()
    Entry->>Client: getGeminiClient()
```

Sources: [packages/cli/src/nonInteractiveCli.ts:77-108](), [packages/cli/src/validateNonInterActiveAuth.ts:20-51]()

**Console Patching**: The `ConsolePatcher` intercepts standard `console` calls, converting them into `coreEvents.emitConsoleLog` calls to ensure that logs generated by tools or internal logic are captured in structured output formats [packages/cli/src/nonInteractiveCli.ts:91-98]().

Sources: [packages/cli/src/nonInteractiveCli.ts:77-108](), [packages/cli/src/validateNonInterActiveAuth.ts:20-65]()

---

## Command Processing

Before sending input to the model, non-interactive mode preprocesses slash commands and `@` file references using command handlers.

- **Slash Commands**: Handled via custom command execution paths [packages/cli/src/nonInteractiveCli.ts:48-48]().
- **At Commands**: `@file` references are resolved by reading file contents and injecting them as content parts [packages/cli/src/nonInteractiveCli.ts:50-50]().

Sources: [packages/cli/src/nonInteractiveCli.ts:48-50]()

---

## Agent Session and Event Processing

Non-interactive mode coordinates execution between the natural language space (user prompts and stream events) and the underlying code entities.

### Natural Language Space to Code Entity Mapping (Agent Execution)

```mermaid
graph TB
    subgraph "Code Entity Space"
        LAS["runNonInteractiveAgentSession(nonInteractiveCliAgentSession.ts)"]
        GC["GeminiClient(client.ts)"]
        S["Scheduler(scheduler.ts)"]
    end

    subgraph "Natural Language Space"
        Input["UserPrompt(-p flag)"]
        AE["AgentEvent"]
    end

    Input --> LAS
    LAS -- "orchestrates" --> GC
    LAS -- "executes tools via" --> S
    LAS -- "emits" --> AE
```

Sources: [packages/cli/src/nonInteractiveCliAgentSession.ts:82-88](), [packages/core/src/agent/legacy-agent-session.ts:59-95]()

---

## Output Formats and Formatting Pipeline

Non-interactive mode supports three primary output formats configured via the `--output-format` flag [packages/cli/src/nonInteractiveCli.ts:123-126]().

### Natural Language Space to Code Entity Mapping (Output Formatting)

```mermaid
graph TB
    subgraph "Code Entity Space"
        HE["handleError(errors.ts)"]
        JF["JsonFormatter(json-formatter.ts)"]
        SJF["StreamJsonFormatter(stream-json-formatter.ts)"]
        TO["TextOutput(text-output.ts)"]
    end

    subgraph "Natural Language Space"
        FormatOpt["--output-format Flag(TEXT | JSON | STREAM_JSON)"]
        FormattedStream["Structured JSON / NDJSON / Plain Text"]
    end

    FormatOpt --> HE
    FormatOpt --> JF
    FormatOpt --> SJF
    FormatOpt --> TO
    JF --> FormattedStream
    SJF --> FormattedStream
    TO --> FormattedStream
```

Sources: [packages/cli/src/utils/errors.ts:66-110](), [packages/core/src/output/json-formatter.ts:1-30](), [packages/core/src/output/stream-json-formatter.ts:1-30]()

### 1. Text Format (`TEXT`)
The default human-readable format written via `TextOutput` to `stdout` [packages/cli/src/nonInteractiveCli.ts:107-108]().

### 2. JSON Format (`JSON`)
Outputs a single structured JSON object upon completion using `JsonFormatter`, containing the `response`, `stats`, `session_id`, and potential `error` payloads [integration-tests/json-output.test.ts:33-41]().

### 3. Streaming JSON (`STREAM_JSON`)
Uses `StreamJsonFormatter` to emit newline-delimited JSON (NDJSON) events (`init`, `message`, `tool_use`, `tool_result`, `error`, `result`) [packages/cli/src/nonInteractiveCli.ts:123-126]().

Sources: [packages/cli/src/nonInteractiveCli.ts:107-126](), [integration-tests/json-output.test.ts:33-41]()

---

## Error Handling and CI/CD Integration

Headless execution relies on strict exit codes and robust error serialization for automated test suites and CI/CD environments [packages/cli/src/utils/errors.ts:66-110]().

- **Exit Codes**: Returns `0` on success, with specific numeric exit codes mapped from `ExitCodes` enum (e.g., `FATAL_AUTHENTICATION_ERROR`, `FATAL_TOOL_EXECUTION_ERROR`) [packages/cli/src/utils/errors.ts:93-106]().
- **Tool Error Recovery**: `handleToolError()` determines if a tool failure is fatal or recoverable. Recoverable errors are logged via `debugLogger.warn()` and fed back to the model for self-correction without terminating the process [packages/cli/src/utils/errors.ts:122-165]().
- **Authentication Validation**: `validateNonInteractiveAuth()` ensures that an effective auth type (`GEMINI_API_KEY`, Vertex AI, or Google Cloud Auth) is present before executing requests, throwing `ExitCodes.FATAL_AUTHENTICATION_ERROR` if authentication fails [packages/cli/src/validateNonInterActiveAuth.ts:27-40]().

Sources: [packages/cli/src/utils/errors.ts:66-165](), [packages/cli/src/validateNonInterActiveAuth.ts:20-65]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/acp/acpResume.test.ts](packages/cli/src/acp/acpResume.test.ts)
- [packages/cli/src/acp/acpRpcDispatcher.test.ts](packages/cli/src/acp/acpRpcDispatcher.test.ts)
- [packages/cli/src/acp/acpRpcDispatcher.ts](packages/cli/src/acp/acpRpcDispatcher.ts)
- [packages/cli/src/acp/acpSessionManager.test.ts](packages/cli/src/acp/acpSessionManager.test.ts)
- [packages/cli/src/acp/acpSessionManager.ts](packages/cli/src/acp/acpSessionManager.ts)
- [packages/cli/src/ui/commands/rewindCommand.test.tsx](packages/cli/src/ui/commands/rewindCommand.test.tsx)
- [packages/cli/src/ui/commands/rewindCommand.tsx](packages/cli/src/ui/commands/rewindCommand.tsx)
- [packages/cli/src/ui/hooks/useSessionBrowser.test.ts](packages/cli/src/ui/hooks/useSessionBrowser.test.ts)
- [packages/cli/src/ui/hooks/useSessionBrowser.ts](packages/cli/src/ui/hooks/useSessionBrowser.ts)
- [packages/cli/src/ui/hooks/useSessionResume.test.ts](packages/cli/src/ui/hooks/useSessionResume.test.ts)
- [packages/cli/src/ui/hooks/useSessionResume.ts](packages/cli/src/ui/hooks/useSessionResume.ts)
- [packages/cli/src/utils/sessionUtils.test.ts](packages/cli/src/utils/sessionUtils.test.ts)
- [packages/cli/src/utils/sessionUtils.ts](packages/cli/src/utils/sessionUtils.ts)
- [packages/core/src/context/contextManager.test.ts](packages/core/src/context/contextManager.test.ts)
- [packages/core/src/context/contextManager.ts](packages/core/src/context/contextManager.ts)
- [packages/core/src/services/chatRecordingService.test.ts](packages/core/src/services/chatRecordingService.test.ts)
- [packages/core/src/services/chatRecordingService.ts](packages/core/src/services/chatRecordingService.ts)
- [packages/core/src/services/chatRecordingTypes.ts](packages/core/src/services/chatRecordingTypes.ts)
- [packages/core/src/utils/historyHardening.test.ts](packages/core/src/utils/historyHardening.test.ts)
- [packages/core/src/utils/historyHardening.ts](packages/core/src/utils/historyHardening.ts)
- [packages/core/src/utils/sessionUtils.test.ts](packages/core/src/utils/sessionUtils.test.ts)
- [packages/core/src/utils/sessionUtils.ts](packages/core/src/utils/sessionUtils.ts)

</details>



This page explains session management in the Gemini CLI, covering session persistence, checkpointing, resumption, the rewind feature, and AI-generated session summaries.

## Overview

Session management handles the persistence, restoration, and mutation of conversation state across CLI invocations and agent protocols. Each session is identified by a unique `sessionId` and recorded to disk to allow crash recovery, history browsing, and resumption.

**Key Responsibilities:**
- **Session Persistence:** Automatic recording of messages, tool calls, and token usage to `.jsonl` or `.json` files via `ChatRecordingService` [packages/core/src/services/chatRecordingService.ts:1-214]().
- **Resumption:** Resolving and loading previous sessions using UUID, numeric index, or the `RESUME_LATEST` alias via `SessionSelector` [packages/cli/src/utils/sessionUtils.ts:23-140]().
- **Rewind Feature:** Appending `$rewindTo` records to truncate conversation history to a specific message ID [packages/core/src/services/chatRecordingService.ts:79-81]().
- **History Conversion:** Transforming recorded conversation records into normalized client history turns via `convertSessionToClientHistory` [packages/core/src/utils/sessionUtils.ts:121-130]().

Sources: [packages/core/src/services/chatRecordingService.ts:1-214](), [packages/cli/src/utils/sessionUtils.ts:23-140]()

---

## Session Lifecycle

The following state diagram illustrates the lifecycle of a session from creation through resumption or teardown:

Title: "Session State Transition"
```mermaid
stateDiagram-v2
    [*] --> SessionCreation: "New CLI invocation or ACP newSession"
    SessionCreation --> ActiveSession: "ChatRecordingService.initialize()"
    
    ActiveSession --> Rewind: "User triggers rewind"
    Rewind --> ActiveSession: "Append $rewindTo record"
    
    ActiveSession --> SessionEnd: "User exits or disconnects"
    SessionEnd --> StoragePersisted: "ConversationRecord finalized on disk"
    
    StoragePersisted --> SessionResumption: "--resume or loadSession"
    SessionResumption --> ActiveSession: "SessionSelector.resolveSession()"
    
    StoragePersisted --> SessionCleanup: "Retention policy check"
    SessionCleanup --> [*]: "Artifacts and files deleted"
```

Sources: [packages/core/src/services/chatRecordingService.ts:1-214](), [packages/cli/src/utils/sessionUtils.ts:136-141]()

---

## Recording and Persistence

The `ChatRecordingService` captures the full conversation context, serializing turns, tool calls, and metadata.

Title: "Session Data Flow and Persistence"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt"]
        ModelResponse["Model Response"]
        ToolOutput["Tool Execution Output"]
    end

    subgraph "CodeEntitySpace"
        GeminiChat["GeminiChat<br/>(packages/core/src/core/geminiChat.ts)"]
        ChatRecordingService["ChatRecordingService<br/>(packages/core/src/services/chatRecordingService.ts)"]
        FileSystem["Node.js fs<br/>(appendFileSync / writeFileSync)"]
    end

    UserPrompt --> GeminiChat
    ModelResponse --> GeminiChat
    ToolOutput --> GeminiChat
    
    GeminiChat -->|recordMessage| ChatRecordingService
    GeminiChat -->|recordToolCall| ChatRecordingService
    
    ChatRecordingService -->|serialize record| FileSystem
    FileSystem -->|persist| JSONFile[".json / .jsonl Session File"]
```

**Persistence Structures:**
- **`ConversationRecord`**: Contains `sessionId`, `projectHash`, `startTime`, `lastUpdated`, and an array of `MessageRecord` objects [packages/core/src/services/chatRecordingService.ts:33-43]().
- **Resumability Filtering**: `isResumableMessageRecord` determines whether stored messages contain meaningful conversation content worth surfacing in resume menus [packages/core/src/services/chatRecordingService.ts:235-236](). Command-only messages and internal context blocks are filtered out [packages/core/src/services/chatRecordingService.test.ts:147-184]().

Sources: [packages/core/src/services/chatRecordingService.ts:33-236](), [packages/core/src/services/chatRecordingService.test.ts:147-184]()

---

## Session Resumption and Browsing

Users can resume past sessions via command-line arguments or interactive UI menus.

### Session Resolution Mechanics
The `SessionSelector` class queries the project temporary storage directory to locate session files [packages/cli/src/utils/sessionUtils.test.ts:35-88](). It supports three resolution strategies:
1. **Latest (`RESUME_LATEST`)**: Selects the most recently modified session file [packages/cli/src/utils/sessionUtils.ts:23-26]().
2. **Numeric Index**: Resolves sessions by 1-based index from the sorted list of available project sessions [packages/cli/src/utils/sessionUtils.test.ts:212-218]().
3. **UUID / Identifier Prefix**: Direct matching against session identifiers or filenames [packages/cli/src/utils/sessionUtils.test.ts:50-65]().

### UI Integration and History Translation
When a session is selected via `useSessionBrowser`, `loadConversationRecord` reads the conversation data, and `convertSessionToClientHistory` transforms the recorded `MessageRecord` array back into normalized `HistoryTurn` structures required by the Gemini client [packages/cli/src/ui/hooks/useSessionBrowser.ts:69-93]().

Sources: [packages/cli/src/utils/sessionUtils.ts:23-140](), [packages/cli/src/utils/sessionUtils.test.ts:35-218](), [packages/cli/src/ui/hooks/useSessionBrowser.ts:69-93]()

---

## The Rewind Feature

The rewind feature enables reverting a conversation state to an earlier message boundary.

- **Record Appending**: When a rewind is executed, a special record containing the property `$rewindTo` and the target message ID is appended to the session log [packages/core/src/services/chatRecordingService.ts:79-81]().
- **History Truncation**: During session loading (`loadConversationRecord`), encountering a rewind record causes the message buffer to truncate all entries following the targeted identifier [packages/core/src/services/chatRecordingService.ts:172-202]().

Sources: [packages/core/src/services/chatRecordingService.ts:79-202]()

---

## Session Summaries and Telemetry

Title: "Session Summary and History Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserInteraction["Active Conversation Turns & Tool Calls"]
        SessionTermination["Session Shutdown / Exit Event"]
    end

    subgraph "CodeEntitySpace"
        ChatRecordingService["ChatRecordingService<br/>(packages/core/src/services/chatRecordingService.ts)"]
        ConvertHistory["convertSessionToClientHistory<br/>(packages/core/src/utils/sessionUtils.ts)"]
        SessionSelector["SessionSelector<br/>(packages/cli/src/utils/sessionUtils.ts)"]
    end

    UserInteraction --> ChatRecordingService
    ChatRecordingService -->|store summary & metadata| SessionSelector
    SessionTermination --> ConvertHistory
    ConvertHistory -->|hydrate client history| SessionSelector
```

- **AI-Generated Summaries**: The `ChatRecordingService` stores summary strings within session metadata structures to facilitate identification during session browsing [packages/core/src/services/chatRecordingTypes.ts:103-125]().
- **History Hardening**: Before passing resumed or recorded histories to the LLM client, utility functions like `convertSessionToClientHistory` and `hardenHistory` ensure structural invariants (such as role alternation and tool response pairing) are strictly maintained [packages/core/src/utils/sessionUtils.ts:121-130](), [packages/core/src/utils/historyHardening.ts:39-77]().

Sources: [packages/core/src/services/chatRecordingTypes.ts:103-125](), [packages/core/src/utils/sessionUtils.ts:121-130](), [packages/core/src/utils/historyHardening.ts:39-77]()

---

# Page: IDE Integration

# IDE Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [eslint.config.js](eslint.config.js)
- [packages/cli/src/ui/IdeIntegrationNudge.tsx](packages/cli/src/ui/IdeIntegrationNudge.tsx)
- [packages/cli/src/ui/commands/ideCommand.test.ts](packages/cli/src/ui/commands/ideCommand.test.ts)
- [packages/cli/src/ui/commands/ideCommand.ts](packages/cli/src/ui/commands/ideCommand.ts)
- [packages/cli/src/ui/components/AlternateBufferQuittingDisplay.test.tsx](packages/cli/src/ui/components/AlternateBufferQuittingDisplay.test.tsx)
- [packages/cli/src/ui/components/messages/RedirectionConfirmation.test.tsx](packages/cli/src/ui/components/messages/RedirectionConfirmation.test.tsx)
- [packages/cli/src/ui/contexts/ToolActionsContext.test.tsx](packages/cli/src/ui/contexts/ToolActionsContext.test.tsx)
- [packages/cli/src/ui/contexts/ToolActionsContext.tsx](packages/cli/src/ui/contexts/ToolActionsContext.tsx)
- [packages/core/index.ts](packages/core/index.ts)
- [packages/core/src/ide/constants.ts](packages/core/src/ide/constants.ts)
- [packages/core/src/ide/detect-ide.test.ts](packages/core/src/ide/detect-ide.test.ts)
- [packages/core/src/ide/detect-ide.ts](packages/core/src/ide/detect-ide.ts)
- [packages/core/src/ide/ide-client.test.ts](packages/core/src/ide/ide-client.test.ts)
- [packages/core/src/ide/ide-client.ts](packages/core/src/ide/ide-client.ts)
- [packages/core/src/ide/ide-installer.test.ts](packages/core/src/ide/ide-installer.test.ts)
- [packages/core/src/ide/ide-installer.ts](packages/core/src/ide/ide-installer.ts)
- [packages/core/src/ide/ideContext.test.ts](packages/core/src/ide/ideContext.test.ts)
- [packages/core/src/ide/ideContext.ts](packages/core/src/ide/ideContext.ts)
- [packages/core/src/ide/types.ts](packages/core/src/ide/types.ts)
- [packages/vscode-ide-companion/esbuild.js](packages/vscode-ide-companion/esbuild.js)
- [packages/vscode-ide-companion/scripts/run-integration-tests.js](packages/vscode-ide-companion/scripts/run-integration-tests.js)
- [packages/vscode-ide-companion/src/diff-manager.test.ts](packages/vscode-ide-companion/src/diff-manager.test.ts)
- [packages/vscode-ide-companion/src/diff-manager.ts](packages/vscode-ide-companion/src/diff-manager.ts)
- [packages/vscode-ide-companion/src/extension.test.ts](packages/vscode-ide-companion/src/extension.test.ts)
- [packages/vscode-ide-companion/src/extension.ts](packages/vscode-ide-companion/src/extension.ts)
- [packages/vscode-ide-companion/src/ide-server.test.ts](packages/vscode-ide-companion/src/ide-server.test.ts)
- [packages/vscode-ide-companion/src/ide-server.ts](packages/vscode-ide-companion/src/ide-server.ts)
- [packages/vscode-ide-companion/src/open-files-manager.test.ts](packages/vscode-ide-companion/src/open-files-manager.test.ts)
- [packages/vscode-ide-companion/src/open-files-manager.ts](packages/vscode-ide-companion/src/open-files-manager.ts)
- [packages/vscode-ide-companion/src/utils/vscode-mock.ts](packages/vscode-ide-companion/src/utils/vscode-mock.ts)
- [packages/vscode-ide-companion/tsconfig.json](packages/vscode-ide-companion/tsconfig.json)

</details>



This document describes the IDE integration system, which consists of the Gemini CLI `IdeClient` and the VS Code Companion extension. This system enables Gemini CLI to access real-time workspace context, track open files, and perform interactive file edits via a dedicated diff editor. It also details the Agent Client Protocol (ACP) mode used for deeper IDE integrations like JetBrains and Zed.

## Overview

The IDE integration provides a bridge between the terminal-based Gemini CLI and the developer's editor. It primarily uses the **Model Context Protocol (MCP)** as the communication layer for VS Code, where the IDE acts as an MCP server and the CLI acts as an MCP client. For other IDEs, the CLI can run in **ACP Mode**, acting as a backend agent.

**Key Components:**
- **`IdeClient`**: A singleton class in `@google/gemini-cli-core` that manages the connection lifecycle and tool invocations to the IDE companion [packages/core/src/ide/ide-client.ts:67-89]().
- **`IDEServer`**: An MCP-compliant server running inside the VS Code extension that exposes IDE APIs (files, tabs, diffs) as MCP tools and resources [packages/vscode-ide-companion/src/ide-server.ts:120-136]().
- **`DiffManager`**: Handles the lifecycle of side-by-side diff views, allowing users to review, edit, and accept/reject AI-proposed changes [packages/vscode-ide-companion/src/diff-manager.ts:52-71]().
- **`detectIde`**: Logic to identify the host environment, supporting VS Code, JetBrains, Zed, and various forks [packages/core/src/ide/detect-ide.ts:144-174]().

Sources: [packages/core/src/ide/ide-client.ts:67-89](), [packages/vscode-ide-companion/src/ide-server.ts:120-136](), [packages/vscode-ide-companion/src/diff-manager.ts:52-71](), [packages/core/src/ide/detect-ide.ts:144-174]()

## Architecture and Data Flow

The CLI and IDE communicate over either a local HTTP stream (using `StreamableHTTPServerTransport`) or standard I/O (using `StdioClientTransport`).

### System Overview Diagram
The following diagram illustrates the relationship between the VS Code extension components and the CLI core, mapping natural language concepts to their concrete code entities.

```mermaid
graph TB
    subgraph "VS Code Process (MCP Server)"
        Extension["extension.ts<br/>activate()"]
        Server["IDEServer<br/>Express + MCP SDK"]
        OFM["OpenFilesManager<br/>vscode.workspace.textDocuments"]
        DM["DiffManager<br/>vscode.diff"]
        
        Extension --> Server
        Server --> OFM
        Server --> DM
    end
    
    subgraph "Gemini CLI Process (MCP Client)"
        Client["IdeClient<br/>getInstance()"]
        Context["ideContextStore<br/>External State"]
        
        Client --> Context
    end
    
    subgraph "Connection Layer"
        HTTP["HTTP /mcp<br/>Auth: Bearer Token"]
        Stdio["Stdio<br/>stdin/stdout"]
    end
    
    Server <==> HTTP <==> Client
    Server <==> Stdio <==> Client
    
    OFM -- "ide/contextUpdate" --> Client
    DM -- "ide/diffAccepted" --> Client
```
Sources: [packages/vscode-ide-companion/src/extension.ts:113-164](), [packages/vscode-ide-companion/src/ide-server.ts:120-213](), [packages/core/src/ide/ide-client.ts:67-111]()

### Connection Discovery
The CLI discovers the IDE server through a "port file" mechanism. When the VS Code extension starts, it writes a JSON file to the system temp directory containing the port, workspace path, and a unique `authToken` [packages/vscode-ide-companion/src/ide-server.ts:51-96]().
- **Port File Discovery**: `IdeClient` uses `getIdeProcessInfo()` to find the parent PID and `getConnectionConfigFromFile(pid)` to locate the config [packages/core/src/ide/ide-client.ts:95-107]().
- **Auth**: The CLI must provide the `authToken` in the `Authorization: Bearer <token>` header for HTTP connections [packages/core/src/ide/ide-client.ts:145-147]().

Sources: [packages/vscode-ide-companion/src/ide-server.ts:51-96](), [packages/core/src/ide/ide-client.ts:95-107](), [packages/core/src/ide/ide-client.ts:145-147]()

## IDE Context Injection

The extension monitors the state of the workspace and pushes updates to the CLI. This allows the model to "see" what files the user is currently looking at.

### Data Flow: Code Entity Space
This diagram shows how VS Code API entities are mapped to internal CLI notification schemas and state stores.

```mermaid
graph LR
    subgraph "VS Code Entities"
        VSDoc["vscode.TextDocument"]
        VSTab["vscode.Tab"]
        VSEnv["vscode.workspace.isTrusted"]
    end

    subgraph "Extension Logic"
        OFM["OpenFilesManager.state"]
    end

    subgraph "CLI Core Space"
        ICS["ideContextStore"]
        ICNS["IdeContextNotificationSchema"]
    end

    VSDoc --> OFM
    VSTab --> OFM
    VSEnv --> OFM
    OFM -- "JSON-RPC Notification" --> ICNS
    ICNS -- "Update" --> ICS
```
Sources: [packages/vscode-ide-companion/src/open-files-manager.ts:1-50](), [packages/core/src/ide/ideContext.ts:1-25](), [packages/core/src/ide/types.ts:1-30]()

- **`OpenFilesManager`**: Tracks `vscode.workspace.textDocuments` and active editors, triggering a broadcast whenever open files change [packages/vscode-ide-companion/src/open-files-manager.ts:29-30]().
- **`ideContextStore`**: A global store in the CLI core that holds the latest `IdeContext`, including `openFiles` and workspace trust status [packages/core/src/ide/ideContext.ts:8-14]().

Sources: [packages/vscode-ide-companion/src/open-files-manager.ts:29-30](), [packages/core/src/ide/ideContext.ts:8-14](), [packages/vscode-ide-companion/src/ide-server.ts:98-113]()

## Diff Editor Functionality

One of the primary integrations is the ability to perform safe file edits via a side-by-side diff view.

### The Diff Lifecycle
1. **Request**: The CLI calls the `show_diff` tool via MCP [packages/core/src/ide/ide-client.ts:205-240]().
2. **Display**: `DiffManager` in the extension uses `vscode.commands.executeCommand('vscode.diff', ...)` to open a side-by-side view [packages/vscode-ide-companion/src/diff-manager.ts:117-130]().
3. **Custom Scheme**: The modified version uses a custom URI scheme `gemini-diff`, serviced by `DiffContentProvider` [packages/vscode-ide-companion/src/extension.ts:20-21](), [packages/vscode-ide-companion/src/diff-manager.ts:16-40]().
4. **Resolution**:
    - **Accept**: Triggered via `gemini.diff.accept`, sending an `ide/diffAccepted` notification [packages/vscode-ide-companion/src/extension.ts:150-159](), [packages/vscode-ide-companion/src/diff-manager.ts:156-176]().
    - **Reject**: Triggered via `gemini.diff.cancel`, sending `ide/diffRejected` [packages/vscode-ide-companion/src/extension.ts:160-169](), [packages/vscode-ide-companion/src/diff-manager.ts:181-202]().

```mermaid
sequenceDiagram
    participant C as IdeClient (CLI)
    participant S as IDEServer (Ext)
    participant D as DiffManager
    participant P as DiffContentProvider

    C->>S: callTool("show_diff", {filePath, newContent})
    S->>D: showDiff(filePath, newContent)
    D->>P: setContent(uri, newContent)
    D->>S: Open vscode.diff window
    Note over S: User reviews/edits in IDE
    alt User Accepts
        S->>D: acceptDiff(uri)
        D->>C: Notification: ide/diffAccepted {content}
    else User Rejects
        S->>D: cancelDiff(uri)
        D->>C: Notification: ide/diffRejected
    end
```
Sources: [packages/core/src/ide/ide-client.ts:205-240](), [packages/vscode-ide-companion/src/diff-manager.ts:82-202](), [packages/vscode-ide-companion/src/extension.ts:150-169]()

## ACP Mode and Agent Registry

For IDEs like JetBrains or Zed, the Gemini CLI operates in **Agent Client Protocol (ACP)** mode. In this mode, the CLI acts as a server (Agent) that the IDE (Client) connects to, providing chat and tool capabilities directly to the host editor.

### Data Flow: ACP Interaction
This diagram maps IDE client connections to the internal CLI agent session and tool systems.

```mermaid
graph LR
    subgraph "IDE Client Space"
        Zed["Zed / JetBrains IDE"]
    end

    subgraph "Gemini CLI Agent Space"
        Connection["AgentSideConnection"]
        Agent["ACPAgent"]
        Session["ACPSession"]
    end

    subgraph "CLI Core Space"
        Chat["GeminiChat"]
        Tools["ToolRegistry"]
    end

    Zed -- "ndJsonStream" --> Connection
    Connection --> Agent
    Agent --> Session
    Session --> Chat
    Session --> Tools
```
Sources: [packages/core/src/ide/detect-ide.ts:144-174](), [packages/core/src/ide/ide-client.ts:67-111]()

## CLI Commands for IDE Management

The CLI provides the `/ide` slash command to manage this lifecycle:

| Sub-command | Function |
| :--- | :--- |
| `/ide status` | Displays connection status and open files in the IDE [packages/cli/src/ui/commands/ideCommand.ts:162-176](). |
| `/ide enable` | Persists `ide.enabled: true` in settings and connects [packages/cli/src/ui/commands/ideCommand.ts:121-134](). |
| `/ide disable` | Disconnects from the IDE and updates settings [packages/cli/src/ui/commands/ideCommand.ts:132-133](). |
| `/ide install` | Detects the current IDE and runs the appropriate installer [packages/cli/src/ui/commands/ideCommand.ts:178-212](), [packages/core/src/ide/ide-installer.ts:148-196](). |

Sources: [packages/cli/src/ui/commands/ideCommand.ts:121-212](), [packages/core/src/ide/ide-installer.ts:148-196]()

## Implementation Details

### `IdeClient` Singleton
The `IdeClient` uses `getIdeProcessInfo()` to locate the parent IDE process and `detectIde()` to determine the specific IDE flavor [packages/core/src/ide/ide-client.ts:95-107](), [packages/core/src/ide/detect-ide.ts:144-174](). It manages a `diffMutex` to ensure sequential diff view processing [packages/core/src/ide/ide-client.ts:87-91]().

### Security and Validation
- **Workspace Validation**: `IdeClient` verifies workspace paths via `validateWorkspacePath` before connecting [packages/core/src/ide/ide-client.ts:152-160]().
- **Auth Tokens**: HTTP communication uses a UUID `authToken` passed via authorization headers [packages/vscode-ide-companion/src/ide-server.ts:151](), [packages/vscode-ide-companion/src/ide-server.ts:185-204]().
- **CORS**: Restricted to non-browser requests lacking origin headers [packages/vscode-ide-companion/src/ide-server.ts:157-170]().

Sources: [packages/core/src/ide/ide-client.ts:87-160](), [packages/core/src/ide/detect-ide.ts:144-174](), [packages/vscode-ide-companion/src/ide-server.ts:151-204]()

---

# Page: Agent Skills and Sub-agents

# Agent Skills and Sub-agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/skills.md](docs/cli/skills.md)
- [docs/cli/tutorials/skills-getting-started.md](docs/cli/tutorials/skills-getting-started.md)
- [docs/extensions/best-practices.md](docs/extensions/best-practices.md)
- [docs/extensions/reference.md](docs/extensions/reference.md)
- [docs/extensions/releasing.md](docs/extensions/releasing.md)
- [docs/extensions/writing-extensions.md](docs/extensions/writing-extensions.md)
- [packages/cli/src/commands/extensions.tsx](packages/cli/src/commands/extensions.tsx)
- [packages/cli/src/commands/extensions/validate.test.ts](packages/cli/src/commands/extensions/validate.test.ts)
- [packages/cli/src/commands/extensions/validate.ts](packages/cli/src/commands/extensions/validate.ts)
- [packages/cli/src/config/extension-manager-skills.test.ts](packages/cli/src/config/extension-manager-skills.test.ts)
- [packages/cli/src/test-utils/createExtension.ts](packages/cli/src/test-utils/createExtension.ts)
- [packages/cli/src/ui/commands/skillsCommand.test.ts](packages/cli/src/ui/commands/skillsCommand.test.ts)
- [packages/cli/src/ui/commands/skillsCommand.ts](packages/cli/src/ui/commands/skillsCommand.ts)
- [packages/cli/src/ui/components/views/SkillsList.test.tsx](packages/cli/src/ui/components/views/SkillsList.test.tsx)
- [packages/cli/src/ui/components/views/SkillsList.tsx](packages/cli/src/ui/components/views/SkillsList.tsx)
- [packages/core/src/agents/a2a-client-manager.test.ts](packages/core/src/agents/a2a-client-manager.test.ts)
- [packages/core/src/agents/a2a-client-manager.ts](packages/core/src/agents/a2a-client-manager.ts)
- [packages/core/src/agents/a2aUtils.test.ts](packages/core/src/agents/a2aUtils.test.ts)
- [packages/core/src/agents/a2aUtils.ts](packages/core/src/agents/a2aUtils.ts)
- [packages/core/src/agents/agentLoader.test.ts](packages/core/src/agents/agentLoader.test.ts)
- [packages/core/src/agents/agentLoader.ts](packages/core/src/agents/agentLoader.ts)
- [packages/core/src/agents/auth-provider/types.ts](packages/core/src/agents/auth-provider/types.ts)
- [packages/core/src/agents/codebase-investigator.test.ts](packages/core/src/agents/codebase-investigator.test.ts)
- [packages/core/src/agents/codebase-investigator.ts](packages/core/src/agents/codebase-investigator.ts)
- [packages/core/src/agents/local-executor.test.ts](packages/core/src/agents/local-executor.test.ts)
- [packages/core/src/agents/local-executor.ts](packages/core/src/agents/local-executor.ts)
- [packages/core/src/agents/registry.test.ts](packages/core/src/agents/registry.test.ts)
- [packages/core/src/agents/registry.ts](packages/core/src/agents/registry.ts)
- [packages/core/src/agents/remote-invocation.test.ts](packages/core/src/agents/remote-invocation.test.ts)
- [packages/core/src/agents/remote-invocation.ts](packages/core/src/agents/remote-invocation.ts)
- [packages/core/src/agents/types.ts](packages/core/src/agents/types.ts)
- [packages/core/src/config/config-agents-reload.test.ts](packages/core/src/config/config-agents-reload.test.ts)
- [packages/core/src/skills/skillLoader.test.ts](packages/core/src/skills/skillLoader.test.ts)
- [packages/core/src/skills/skillLoader.ts](packages/core/src/skills/skillLoader.ts)
- [packages/core/src/skills/skillManager.test.ts](packages/core/src/skills/skillManager.test.ts)
- [packages/core/src/skills/skillManager.ts](packages/core/src/skills/skillManager.ts)
- [packages/core/src/skills/skillManagerAlias.test.ts](packages/core/src/skills/skillManagerAlias.test.ts)
- [scripts/copy_files.js](scripts/copy_files.js)

</details>



## Purpose and Scope

This page documents the specialized task delegation mechanisms in Gemini CLI: **Agent Skills** and **Sub-agents**. Agent Skills are on-demand specializations that augment the main agent's instructions via progressive disclosure, while Sub-agents are independent agent instances (local or remote) that execute tasks in isolation and return consolidated summaries. Both systems are designed to manage the model's context window efficiently by providing on-demand expertise and compression of complex multi-turn workflows.

Sources: [docs/cli/skills.md:3-14](), [packages/core/src/agents/types.ts:198-212](), [packages/core/src/tools/definitions/base-declarations.ts:89-89]()

---

## System Architecture

### Agent Skills vs. Sub-agents Comparison

| Aspect | Agent Skills | Sub-agents |
| :--- | :--- | :--- |
| **Execution Context** | Same agent, augmented instructions | Separate agent instance (Isolated) |
| **History Impact** | All turns appear in main history | Consolidated into single summary |
| **Standard** | [Agent Skills](https://agentskills.io) open standard | Agent-to-Agent (ACP/A2A) protocol / Local Registry |
| **Activation** | `activate_skill` tool | Direct tool call matching agent name |
| **State** | Instructions added to system prompt | Isolated execution environment (`LocalAgentExecutor`) |
| **Storage** | `SKILL.md` files in directories | `AgentDefinition` in code or Markdown |

Sources: [docs/cli/skills.md:3-14](), [packages/core/src/agents/types.ts:198-212](), [packages/core/src/agents/local-executor.ts:133-140]()

### Sub-agent Architecture and Registry

The `AgentRegistry` manages the discovery, loading, and registration of all available sub-agents [packages/core/src/agents/registry.ts:50-58](). It handles agent acknowledgment for security and refreshes the registry when configuration or models change [packages/core/src/agents/registry.ts:139-151](), [packages/core/src/agents/registry.ts:75-82]().

Title: Agent Discovery and Loading Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserFolder["UserSkillDirectory(.gemini/agents/)"]
        MarkdownFile["AgentDefinitionFile(YAMLFrontmatter)"]
    end

    subgraph "Code Entity Space"
        Loader["loadAgentsFromDirectory<br/>(packages/core/src/agents/agentLoader.ts:45-48)"]
        Registry["AgentRegistry<br/>(packages/core/src/agents/registry.ts:50-58)"]
        AckService["AcknowledgedAgentsService<br/>(packages/core/src/agents/acknowledgedAgents.ts)"]
        LocalDef["LocalAgentDefinition<br/>(packages/core/src/agents/types.ts:214-223)"]
    end

    UserFolder --> Loader
    MarkdownFile --> Loader
    Loader -->|"Returns parsed definitions"| Registry
    Registry -->|"Check hash & trust"| AckService
    AckService -->|"Register valid definitions"| LocalDef
```
Sources: [packages/core/src/agents/registry.ts:50-151](), [packages/core/src/agents/agentLoader.ts:45-48](), [packages/core/src/agents/types.ts:214-223]()

---

## Agent Skills

### Concept and Discovery

Agent Skills represent **on-demand expertise**. Unlike general context files (`GEMINI.md`), only skill metadata (name and description) is loaded initially to save tokens. Detailed instructions are only disclosed when the model explicitly calls the `activate_skill` tool [docs/cli/skills.md:15-34](), [packages/core/src/tools/definitions/base-declarations.ts:89-89]().

**Discovery Tiers:**
1.  **Workspace Skills**: `.gemini/skills/` or `.agents/skills/` [docs/cli/skills.md:46-47]().
2.  **User Skills**: `~/.gemini/skills/` or `~/.agents/skills/` [docs/cli/skills.md:44-45]().
3.  **Extension Skills**: Bundled within installed extensions [docs/cli/skills.md:42-43]().
4.  **Built-in Skills**: Foundational capabilities included with the CLI [docs/cli/skills.md:40-41]().

The `loadSkillsFromDir` and `loadSkillFromFile` functions parse frontmatter and body instructions from `SKILL.md` files [packages/core/src/skills/skillLoader.ts:142-215]().

Sources: [docs/cli/skills.md:15-47](), [packages/core/src/skills/skillLoader.ts:142-215]()

### Skill Management via CLI
Users can manage skills using the `/skills` command and corresponding terminal utilities:
- **List**: `/skills list` shows discovered skills. The `all` flag includes built-in skills [docs/cli/skills.md:90-91]().
- **Enable/Disable**: Prevents or re-enables specific skills [docs/cli/skills.md:94-95]().
- **Link**: `/skills link <path>` imports external skills via symlink [docs/cli/skills.md:92-93]().
- **Reload**: `/skills reload` rescans all tiers to pick up modified files [docs/cli/skills.md:96-97]().

Sources: [docs/cli/skills.md:83-98](), [packages/core/src/skills/skillLoader.ts:142-186]()

---

## Sub-agents

### Local Sub-agents

Local sub-agents run within the CLI process but in an isolated context managed by `LocalAgentExecutor` [packages/core/src/agents/local-executor.ts:133-140](). 

#### Built-in Sub-agents
- **Codebase Investigator**: A specialized agent defined by `CodebaseInvestigatorAgent` for analyzing codebase structure, dependencies, and architectural mapping using tools like `ls`, `read_file`, `glob`, and `grep` [packages/core/src/agents/codebase-investigator.ts:51-125]().
- **CLI Help Agent**: Expert knowledge about Gemini CLI commands and configuration [packages/core/src/agents/registry.ts:19]().
- **Generalist Agent**: A multi-purpose agent (`GeneralistAgent`) for generic task execution and action-oriented research [packages/core/src/agents/registry.ts:20]().
- **Browser Agent**: Automates web browser tasks using Chrome and the `chrome-devtools-mcp` wrapper [packages/core/src/agents/registry.ts:21]().

Sources: [packages/core/src/agents/local-executor.ts:133-140](), [packages/core/src/agents/registry.ts:18-22](), [packages/core/src/agents/codebase-investigator.ts:51-125]()

### Remote Sub-agents (A2A)

Remote agents are accessed via the Agent-to-Agent (A2A) protocol. They are orchestrated by `A2AClientManager`, which handles protocol negotiation and authentication [packages/core/src/agents/registry.ts:91-92]().

**Remote Result Reassembly**
Because remote agents stream incremental updates, the `A2AResultReassembler` class collects messages, status updates, and artifacts into a coherent result for the main session [packages/core/src/agents/a2aUtils.ts:27-112]().

Title: Sub-agent Execution and Tool Routing
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["UserPrompt('Investigate bug in authentication service')"]
        SubagentGoal["SubagentObjective&Prompt"]
    end

    subgraph "Code Entity Space"
        Exec["LocalAgentExecutor<br/>(packages/core/src/agents/local-executor.ts:133-140)"]
        Chat["GeminiChat<br/>(packages/core/src/core/geminiChat.ts)"]
        Scheduler["scheduleAgentTools<br/>(packages/core/src/agents/agent-scheduler.ts)"]
        Registry["ToolRegistry<br/>(packages/core/src/tools/tool-registry.ts)"]
    end

    UserPrompt --> SubagentGoal
    SubagentGoal --> Exec
    Exec -->|"sendMessageStream"| Chat
    Chat -->|"FunctionCall"| Scheduler
    Scheduler -->|"Execute permitted tools"| Registry
    Registry -->|"ToolResult"| Scheduler
    Scheduler -->|"Results feed back"| Exec
```
Sources: [packages/core/src/agents/local-executor.ts:133-140](), [packages/core/src/agents/a2aUtils.ts:27-112](), [packages/core/src/tools/tool-registry.ts:50-60]()

---

## Remote Agent Authentication

Remote agents often require authentication, validated via `A2AAuthProviderFactory` and configured in agent manifests [packages/core/src/agents/registry.ts:23](), [packages/core/src/agents/agentLoader.ts:125-161]().

| Auth Type | Description |
| :--- | :--- |
| `apiKey` | Key sent in headers or query params [packages/core/src/agents/agentLoader.ts:125-130]() |
| `http` | Basic or Bearer token schemes [packages/core/src/agents/agentLoader.ts:132-140]() |
| `google-credentials` | Uses Google Cloud credentials/scopes [packages/core/src/agents/agentLoader.ts:142-146]() |
| `oauth` | Full OAuth2 flow (`client_id`, `client_secret`, etc.) [packages/core/src/agents/agentLoader.ts:148-161]() |

Sources: [packages/core/src/agents/agentLoader.ts:125-161](), [packages/core/src/agents/registry.ts:23-33]()

---

## Technical Implementation Details

### Local Execution Loop

The `LocalAgentExecutor` runs the agent in a loop until a termination condition is met (e.g., calling `complete_task`, timing out, or reaching max turns) [packages/core/src/agents/local-executor.ts:127-135]().

- **Isolated Registries**: Each executor creates isolated `ToolRegistry`, `PromptRegistry`, and `ResourceRegistry` instances to prevent cross-agent interference [packages/core/src/agents/local-executor.ts:182-188]().
- **Tool Authorization**: The executor validates that the agent is authorized to call specific tools before execution [packages/core/src/agents/local-executor.ts:123-125]().
- **Termination Reasons**: Agents report why they stopped using `AgentTerminateMode` (`GOAL`, `TIMEOUT`, `MAX_TURNS`, `ERROR`) [packages/core/src/agents/types.ts:24-31]().

### Remote Session Persistence
Remote agent definitions can be loaded from URLs or JSON-based cards (`AgentCardLoadOptions`), allowing the CLI to connect to external services using the `RemoteAgentDefinition` structure [packages/core/src/agents/types.ts:142-169]().

Sources: [packages/core/src/agents/local-executor.ts:123-188](), [packages/core/src/agents/types.ts:24-31](), [packages/core/src/agents/a2aUtils.ts:54-100]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/settings.md](docs/cli/settings.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [packages/cli/src/config/config.test.ts](packages/cli/src/config/config.test.ts)
- [packages/cli/src/config/config.ts](packages/cli/src/config/config.ts)
- [packages/cli/src/config/settings.test.ts](packages/cli/src/config/settings.test.ts)
- [packages/cli/src/config/settings.ts](packages/cli/src/config/settings.ts)
- [packages/cli/src/config/settingsSchema.test.ts](packages/cli/src/config/settingsSchema.test.ts)
- [packages/cli/src/config/settingsSchema.ts](packages/cli/src/config/settingsSchema.ts)
- [packages/cli/src/gemini.test.tsx](packages/cli/src/gemini.test.tsx)
- [packages/cli/src/gemini.tsx](packages/cli/src/gemini.tsx)
- [packages/cli/src/ui/App.test.tsx](packages/cli/src/ui/App.test.tsx)
- [packages/cli/src/ui/App.tsx](packages/cli/src/ui/App.tsx)
- [packages/core/src/config/config.test.ts](packages/core/src/config/config.test.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [schemas/settings.schema.json](schemas/settings.schema.json)

</details>



This document provides a high-level technical overview of the fundamental systems that power the Gemini CLI application. These core systems form the architectural foundation for startup, configuration, API communication, streaming, tool orchestration, state management, and context processing.

**Scope**: This page introduces the central architectural subsystems. For deep technical details, see the child pages listed below. For the broader architecture context, see [Architecture Overview](#1.1).

**Child Pages**:
- [Application Lifecycle and Initialization](#4.1) — Document the `main()` entry point, startup sequence, `Config` initialization, service bootstrap, and mode selection.
- [Configuration System](#4.2) — Explain the `Config` class architecture, `ConfigParameters`, service locator pattern, and dependency injection.
- [Settings Management](#4.3) — Document `LoadedSettings`, hierarchical merging strategy, merge types (`REPLACE`, `CONCAT`, `UNION`), and remote admin settings.
- [Gemini API Client Architecture](#4.4) — Explain `GeminiClient` class, `ContentGenerator`, authentication flows, model initialization, API interaction patterns, and the local `LiteRT-LM` client.
- [Streaming and Turn Processing](#4.5) — Document `GeminiChat`, Turn processing, event stream parsing, retry logic, loop detection, and the AgentSession protocol wrapper.
- [Tool System Architecture](#4.6) — Explain `Tool` interface, `DeclarativeTool`, `ToolInvocation`, `ToolRegistry`, tool declaration sets, and tool discovery from multiple sources.
- [Tool Execution Pipeline](#4.7) — Document `CoreToolScheduler`, tool call lifecycle, state machine, queueing, execution, confirmation bus, and result handling.
- [UI State Management](#4.8) — Explain `AppContainer`, React context providers (`UIState`, `UIActions`), hook ecosystem, layouts, themes, and state update flow.
- [Input Handling and Text Buffer](#4.9) — Document `InputPrompt` component, `TextBuffer`, Vim mode, paste placeholders, completions, mouse interaction, and visual layout.
- [Command Processing System](#4.10) — Explain slash command processing, `CommandService`, conflict resolution, file-based commands, and prompt processors.
- [History and Message Display](#4.11) — Document `HistoryItem` types, `HistoryItemDisplay`, `ToolGroupMessage`, `ToolMessage`, markdown rendering, and conversation rendering.
- [Chat Compression and Context Management](#4.12) — Explain chat history compression, graph-based `ContextManager` pipeline, token counting, `GEMINI.md` context files, JIT context discovery, and the memory system.
- [System Prompt Generation](#4.13) — Document `PromptProvider`, `SystemPromptOptions`, prompt snippets, hierarchical memory, and modern vs legacy prompts.

---

## 4.1 Application Lifecycle and Initialization

The application lifecycle begins at the main CLI entry point [packages/cli/src/gemini.tsx:1-83](), where command-line arguments are parsed [packages/cli/src/config/config.ts:161-220](), settings are loaded hierarchically [packages/cli/src/config/settings.ts:210-250](), and the runtime environment is set up. This stage establishes signal handlers, checks workspace trust, and instantiates core services before routing execution into either interactive UI mode [packages/cli/src/ui/App.tsx:16-38]() or non-interactive headless mode.

For details, see [Application Lifecycle and Initialization](#4.1).

Sources: [packages/cli/src/gemini.tsx:1-83](), [packages/cli/src/config/config.ts:161-220](), [packages/cli/src/config/settings.ts:210-250](), [packages/cli/src/ui/App.tsx:16-38]()

---

## 4.2 Configuration System

The configuration system centers around the `Config` class [packages/core/src/config/config.ts:184-214](), which functions as a service locator and dependency injection container for the application. It aggregates initialization parameters (`ConfigParameters`) [packages/core/src/config/config.ts:17-18], sets up foundational components like the `MessageBus` [packages/core/src/config/config.ts:150]() and `PolicyEngine` [packages/core/src/config/config.ts:152](), and boots registries for tools, prompts, resources, and hooks.

Title: "Core System Initialization and Service Locator"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIArgs["CLIArguments"]
        SettingsFiles["SettingsFiles"]
    end

    subgraph "CodeEntitySpace"
        ParseArgs["parseArguments() packages/cli/src/config/config.ts"]
        LoadSettings["loadSettings() packages/cli/src/config/settings.ts"]
        ConfigCtor["Config packages/core/src/config/config.ts"]
        ConfigInit["Config.initialize() packages/core/src/config/config.ts"]
        ToolRegistry["ToolRegistry packages/core/src/tools/tool-registry.ts"]
        GeminiClient["GeminiClient packages/core/src/core/client.ts"]
    end

    CLIArgs --> ParseArgs
    SettingsFiles --> LoadSettings
    ParseArgs --> ConfigCtor
    LoadSettings --> ConfigCtor
    ConfigCtor --> ConfigInit
    ConfigInit --> ToolRegistry
    ConfigInit --> GeminiClient
```

For details, see [Configuration System](#4.2).

Sources: [packages/core/src/config/config.ts:17-214](), [packages/cli/src/config/config.ts:161-220](), [packages/cli/src/config/settings.ts:210-250]()

---

## 4.3 Settings Management

Settings management handles loading, validating, and merging persistent configurations across multiple hierarchical scopes: System Defaults, User Settings, Project Settings, and System-Wide Overrides [docs/reference/configuration.md:7-22](). The settings loader resolves environment variables (`$VAR`, `${VAR:-default}`) [docs/reference/configuration.md:63-72]() and applies specific merge strategies (`REPLACE`, `CONCAT`, `UNION`, `SHALLOW_MERGE`) [packages/cli/src/config/settingsSchema.ts:90-99]() defined in the canonical settings schema [packages/cli/src/config/settingsSchema.ts:159-231]().

For details, see [Settings Management](#4.3).

Sources: [docs/reference/configuration.md:7-72](), [packages/cli/src/config/settingsSchema.ts:90-231](), [packages/cli/src/config/settings.ts:210-250]()

---

## 4.4 Gemini API Client Architecture

Communication with Gemini models is governed by the `GeminiClient` class [packages/core/src/core/client.ts:93-129]() and the underlying `ContentGenerator` abstraction [packages/core/src/core/contentGenerator.ts:22-27](). This subsystem manages authentication flows (Google login, API key, Vertex AI), model initialization, fallback routing, and integration with the local on-device `LocalLiteRtLmClient` [packages/core/src/config/config.ts:61]().

For details, see [Gemini API Client Architecture](#4.4).

Sources: [packages/core/src/core/client.ts:93-129](), [packages/core/src/core/contentGenerator.ts:22-27](), [packages/core/src/config/config.ts:61]()

---

## 4.5 Streaming and Turn Processing

The streaming and turn processing pipeline manages live responses from the model via `GeminiChat` and individual `Turn` instances [packages/core/src/index.ts:41-45](). It parses incremental event streams, handles retry logic and loop detection, and exposes an `AgentSession` protocol wrapper to coordinate model reasoning cycles with asynchronous event delivery.

For details, see [Streaming and Turn Processing](#4.5).

Sources: [packages/core/src/index.ts:41-45]()

---

## 4.6 Tool System Architecture

The tool system provides a extensible framework via the `Tool` and `DeclarativeTool` interfaces, managed centrally through the `ToolRegistry` [packages/core/src/config/config.ts:31](). It supports tool discovery from built-in modules, workspace scripts, and Model Context Protocol (MCP) servers, constructing dynamic tool declaration sets for model requests.

Title: "Tool Discovery and Registry Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        BuiltInTools["BuiltInToolDefinitions"]
        McpServers["MCPServerPlugins"]
    end

    subgraph "CodeEntitySpace"
        ToolRegistry["ToolRegistry packages/core/src/tools/tool-registry.ts"]
        DeclarativeTool["DeclarativeTool packages/core/src/tools/tools.ts"]
        McpClientManager["McpClientManager packages/core/src/tools/mcp-client-manager.ts"]
        Config["Config packages/core/src/config/config.ts"]
    end

    BuiltInTools --> ToolRegistry
    McpServers --> McpClientManager
    McpClientManager --> ToolRegistry
    ToolRegistry --> DeclarativeTool
    Config --> ToolRegistry
```

For details, see [Tool System Architecture](#4.6).

Sources: [packages/core/src/config/config.ts:31](), [packages/core/src/tools/tools.ts:1-182]()

---

## 4.7 Tool Execution Pipeline

Tool execution is orchestrated by the `CoreToolScheduler`, which manages the state machine and queueing of tool calls [packages/core/src/index.ts:47-50](). It coordinates with the `MessageBus` [packages/core/src/confirmation-bus/message-bus.ts:1-26]() for user confirmations under configured approval policies before invoking tool implementations and processing their results.

For details, see [Tool Execution Pipeline](#4.7).

Sources: [packages/core/src/index.ts:47-50](), [packages/core/src/confirmation-bus/message-bus.ts:1-26]()

---

## 4.8 UI State Management

The interactive terminal user interface is built on Ink and React, anchored by `AppContainer` and managed via context providers such as `UIStateContext` and `UIActionsContext` [packages/cli/src/ui/App.tsx:7-38](). The hook ecosystem coordinates layout rendering, theme switching, and state updates driven by core events.

For details, see [UI State Management](#4.8).

Sources: [packages/cli/src/ui/App.tsx:7-38]()

---

## 4.9 Input Handling and Text Buffer

The input subsystem manages user keystrokes through the `InputPrompt` component and internal `TextBuffer` utilities. It supports Vim keybinding modes, paste placeholder management, tab completions, mouse interaction, and visual layout rendering for multi-line terminal entry.

For details, see [Input Handling and Text Buffer](#4.9).

Sources: [packages/cli/src/ui/App.tsx:1-38]()

---

## 4.10 Command Processing System

Slash commands (such as `/help`, `/chat`, `/bug`) are parsed and processed via the `CommandService`. This subsystem handles command conflict resolution, file-based custom commands, and prompt preprocessing before dispatching actions to the core engine.

For details, see [Command Processing System](#4.10).

Sources: [packages/cli/src/gemini.tsx:102-102]()

---

## 4.11 History and Message Display

Conversation history is structured around `HistoryItem` types and rendered via `HistoryItemDisplay`, `ToolGroupMessage`, and `ToolMessage` components. This system handles markdown formatting, thought collapse views, and rich terminal output rendering for both user prompts and assistant turns.

For details, see [History and Message Display](#4.11).

Sources: [packages/cli/src/ui/App.tsx:1-38]()

---

## 4.12 Chat Compression and Context Management

Context management is handled by the graph-based `ContextManager` pipeline [packages/core/src/config/config.ts:132](), which performs chat history compression, token counting, JIT context discovery, and automated processing of `GEMINI.md` context files and hierarchical memory.

For details, see [Chat Compression and Context Management](#4.12).

Sources: [packages/core/src/config/config.ts:132]()

---

## 4.13 System Prompt Generation

System instructions and prompt templates are generated via `PromptProvider` and `SystemPromptOptions`. This system combines base prompt snippets, project memory, and runtime state to construct modern system instructions tailored to current tool availability and mode requirements.

For details, see [System Prompt Generation](#4.13).

Sources: [packages/core/src/config/config.ts:29]()

---

# Page: Application Lifecycle and Initialization

# Application Lifecycle and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/settings.md](docs/cli/settings.md)
- [docs/cli/trusted-folders.md](docs/cli/trusted-folders.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [packages/cli/index.ts](packages/cli/index.ts)
- [packages/cli/src/config/config.test.ts](packages/cli/src/config/config.test.ts)
- [packages/cli/src/config/config.ts](packages/cli/src/config/config.ts)
- [packages/cli/src/config/settings.test.ts](packages/cli/src/config/settings.test.ts)
- [packages/cli/src/config/settings.ts](packages/cli/src/config/settings.ts)
- [packages/cli/src/config/settingsSchema.test.ts](packages/cli/src/config/settingsSchema.test.ts)
- [packages/cli/src/config/settingsSchema.ts](packages/cli/src/config/settingsSchema.ts)
- [packages/cli/src/gemini.test.tsx](packages/cli/src/gemini.test.tsx)
- [packages/cli/src/gemini.tsx](packages/cli/src/gemini.tsx)
- [packages/cli/src/test-utils/persistentStateFake.ts](packages/cli/src/test-utils/persistentStateFake.ts)
- [packages/cli/src/ui/App.test.tsx](packages/cli/src/ui/App.test.tsx)
- [packages/cli/src/ui/App.tsx](packages/cli/src/ui/App.tsx)
- [packages/cli/src/ui/components/Notifications.test.tsx](packages/cli/src/ui/components/Notifications.test.tsx)
- [packages/cli/src/ui/components/Notifications.tsx](packages/cli/src/ui/components/Notifications.tsx)
- [packages/cli/src/ui/components/__snapshots__/Notifications.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/Notifications.test.tsx.snap)
- [packages/cli/src/ui/contexts/AppContext.tsx](packages/cli/src/ui/contexts/AppContext.tsx)
- [packages/cli/src/ui/hooks/useTips.test.ts](packages/cli/src/ui/hooks/useTips.test.ts)
- [packages/cli/src/ui/hooks/useTips.ts](packages/cli/src/ui/hooks/useTips.ts)
- [packages/cli/src/utils/commentJson.test.ts](packages/cli/src/utils/commentJson.test.ts)
- [packages/cli/src/utils/commentJson.ts](packages/cli/src/utils/commentJson.ts)
- [packages/cli/src/utils/processUtils.test.ts](packages/cli/src/utils/processUtils.test.ts)
- [packages/cli/src/utils/processUtils.ts](packages/cli/src/utils/processUtils.ts)
- [packages/cli/src/utils/relaunch.test.ts](packages/cli/src/utils/relaunch.test.ts)
- [packages/cli/src/utils/relaunch.ts](packages/cli/src/utils/relaunch.ts)
- [packages/cli/src/utils/sandboxFolderTrust.test.ts](packages/cli/src/utils/sandboxFolderTrust.test.ts)
- [packages/cli/src/utils/sandboxFolderTrust.ts](packages/cli/src/utils/sandboxFolderTrust.ts)
- [packages/cli/src/utils/userStartupWarnings.test.ts](packages/cli/src/utils/userStartupWarnings.test.ts)
- [packages/cli/src/utils/userStartupWarnings.ts](packages/cli/src/utils/userStartupWarnings.ts)
- [packages/core/src/config/config.test.ts](packages/core/src/config/config.test.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/utils/compatibility.test.ts](packages/core/src/utils/compatibility.test.ts)
- [packages/core/src/utils/compatibility.ts](packages/core/src/utils/compatibility.ts)
- [schemas/settings.schema.json](schemas/settings.schema.json)

</details>



This document covers the complete startup lifecycle of Gemini CLI, from the initial `main()` entry point through configuration loading, service initialization, and mode selection. It explains how the application bootstraps itself and prepares for user interaction.

For information about the ongoing operation of the application after initialization, see Core Systems. For details about configuration management and settings hierarchy, see `packages/cli/src/config/settings.ts` and `docs/reference/configuration.md`.

---

## Entry Point and Main Flow

The application begins execution in the `main()` function located in `packages/cli/src/gemini.tsx`. This function orchestrates the entire initialization sequence, including settings loading, argument parsing, authentication, and mode selection.

### Main Execution Flow

The following diagram illustrates the high-level startup sequence, bridging natural language descriptions to code entities such as `main()`, `loadSettings()`, `parseArguments()`, and `initializeApp()`.

Title: Gemini CLI Startup Sequence
```mermaid
flowchart TD
    Start["main()"] --> Profiler["startupProfiler.start()"]
    Profiler --> AdminListener["setupAdminControlsListener()"]
    AdminListener --> PatchStdio["patchStdio()"]
    PatchStdio --> UnhandledRejection["setupUnhandledRejectionHandler()"]
    UnhandledRejection --> SignalHandlers["setupSignalHandlers()"]
    SignalHandlers --> LoadSettings["loadSettings()"]
    LoadSettings --> ParseArgs["parseArguments()"]
    ParseArgs --> LoadCliConfig["loadCliConfig()"]
    LoadCliConfig --> AuthValidation["validateAuthMethod()"]
    AuthValidation --> SandboxCheck{"sandbox configured?"}
    SandboxCheck -->|Yes| Relaunch["start_sandbox()"]
    SandboxCheck -->|No| InitApp["initializeApp()"]
    InitApp --> ModeCheck{"interactive?"}
    ModeCheck -->|Yes| StartUI["startInteractiveUI()"]
    ModeCheck -->|No| RunNonInteractive["runNonInteractive()"]
    StartUI --> End["Application Running"]
    RunNonInteractive --> End
```

Sources: [packages/cli/src/gemini.tsx:228-340](), [packages/cli/src/gemini.tsx:173-201]()

The `main()` function follows this sequence:

1. **Startup Profiling**: Initializes performance tracking via `startupProfiler` [packages/cli/src/gemini.tsx:232-232]().
2. **I/O Setup**: Patches stdio streams [packages/cli/src/gemini.tsx:241-241]() and sets up signal handlers [packages/cli/src/gemini.tsx:73-74]().
3. **Settings Loading**: Loads hierarchical settings from multiple sources [packages/cli/src/config/settings.ts:266-352]().
4. **Argument Parsing**: Parses and validates command-line arguments using `yargs` [packages/cli/src/config/config.ts:160-403]().
5. **Config Creation**: Constructs the `Config` object with all services via `loadCliConfig` [packages/cli/src/config/config.ts:415-831]().
6. **Authentication**: Validates the selected auth method [packages/cli/src/gemini.tsx:281-281]().
7. **Sandbox Check**: Optionally relaunches inside a sandbox container if configured [packages/cli/src/gemini.tsx:273-276]().
8. **App Initialization**: Initializes core services and clients via `initializeApp` [packages/cli/src/core/initializer.ts:40-80]().
9. **Mode Selection**: Launches either interactive UI or non-interactive execution [packages/cli/src/gemini.tsx:313-334]().

---

## Settings Loading and Precedence

Settings are loaded from multiple sources with a clear precedence hierarchy. The `loadSettings()` function in `packages/cli/src/config/settings.ts` creates a `LoadedSettings` object that merges settings from different scopes.

### Settings Sources and Precedence

| Priority | Scope | Location | Purpose |
| :--- | :--- | :--- | :--- |
| 1 (Lowest) | Schema Defaults | Built-in | Provides fallback values for all settings [packages/cli/src/config/settings.ts:238-251]() |
| 2 | System Defaults | `/etc/gemini-cli/system-defaults.json` | Organization-wide defaults [packages/cli/src/config/settings.ts:119-127]() |
| 3 | User Settings | `~/.gemini/settings.json` | User preferences [packages/cli/src/config/settings.ts:82-82]() |
| 4 | Workspace Settings | `./.gemini/settings.json` | Project-specific settings [packages/cli/src/config/settings.ts:133-134]() |
| 5 (Highest) | System Settings | `/etc/gemini-cli/settings.json` | Admin overrides [packages/cli/src/config/settings.ts:106-117]() |

Title: Settings Precedence and Merging
```mermaid
flowchart LR
    subgraph "Settings Loading Process"
        Start["loadSettings()"] --> LoadSchema["LoadSchemaDefaults"]
        LoadSchema --> LoadSystemDefaults["LoadSystemDefaults"]
        LoadSystemDefaults --> LoadUser["LoadUserSettings"]
        LoadUser --> LoadWorkspace["LoadWorkspaceSettings"]
        LoadWorkspace --> LoadSystem["LoadSystemSettings"]
        LoadSystem --> TrustCheck{"WorkspaceTrusted"}
        TrustCheck -->|No| DisableWorkspace["ExcludeWorkspaceSettings"]
        TrustCheck -->|Yes| Merge["customDeepMerge()"]
        DisableWorkspace --> Merge
        Merge --> Validate["validateSettings()"]
        Validate --> Result["LoadedSettingsObject"]
    end
```

Sources: [packages/cli/src/config/settings.ts:266-352](), [packages/cli/src/gemini.tsx:257-258]()

Settings are merged using `customDeepMerge()` [packages/cli/src/config/settings.ts:52-52]() which respects merge strategies defined in the schema (`REPLACE`, `CONCAT`, `UNION`, `SHALLOW_MERGE`) [packages/cli/src/config/settingsSchema.ts:90-99]().

---

## Command-Line Argument Parsing

The `parseArguments()` function in `packages/cli/src/config/config.ts` uses `yargs` to parse and validate command-line arguments after settings are loaded.

### Key Arguments and Validation

Title: CLI Argument Parsing and Validation
```mermaid
flowchart TD
    ParseArgs["parseArguments()"] --> YargsSetup["ConfigureYargs"]
    YargsSetup --> Parse["yargsInstance.parse()"]
    Parse --> Validate{"ValidationChecks"}
    Validate -->|Conflict| Error["ThrowError"]
    Validate -->|Valid| NormalizeQuery["NormalizeQuery"]
    NormalizeQuery --> ModeDetection{"HeadlessMode"}
    ModeDetection -->|Yes| SetPrompt["SetPrompt"]
    ModeDetection -->|No| SetInteractive["SetInteractive"]
    SetPrompt --> Return["ReturnCliArgs"]
    SetInteractive --> Return
    Error --> ShowHelp["ShowHelpAndExit"]
```

Sources: [packages/cli/src/config/config.ts:160-403]()

The parser validates constraints such as prompt conflicts [packages/cli/src/config/config.ts:337-341](), approval mode conflicts [packages/cli/src/config/config.ts:352-356](), and outputs a `CliArgs` object [packages/cli/src/config/config.ts:78-114]().

---

## Config Object Creation

The `loadCliConfig()` function creates the central `Config` instance that acts as the primary dependency container for core services [packages/cli/src/config/config.ts:415-831]().

### Config Creation Sequence

Title: Dependency Injection and Config Construction
```mermaid
sequenceDiagram
    participant Main as main()
    participant LCC as loadCliConfig()
    participant EM as ExtensionManager
    participant Config as Config
    participant Services as CoreServices

    Main->>LCC: loadCliConfig(settings, sessionId, argv)
    LCC->>LCC: Determine approval mode & sandbox config
    LCC->>EM: new ExtensionManager()
    EM->>EM: loadExtensions()
    LCC->>Config: new Config(params)
    Config->>Services: Initialize ToolRegistry
    Config->>Services: Initialize McpClientManager
    Config->>Services: Initialize PolicyEngine
    Config->>Services: Initialize GeminiClient
    Config-->>LCC: config instance
    LCC-->>Main: config
```

Sources: [packages/cli/src/config/config.ts:415-831](), [packages/core/src/config/config.ts:809-1176]()

---

## Service Initialization in Config Constructor

The `Config` constructor initializes all internal subsystems in a deterministic order to satisfy dependency requirements [packages/core/src/config/config.ts:809-1176]().

### Service Initialization Order

Title: Service Bootstrap Hierarchy
```mermaid
flowchart TD
    ConfigConstructor["Config"] --> Storage["Storage"]
    Storage --> FileExclusions["FileExclusions"]
    FileExclusions --> PolicyEngine["PolicyEngine"]
    PolicyEngine --> MessageBus["MessageBus"]
    MessageBus --> ToolRegistry["ToolRegistry"]
    ToolRegistry --> RegisterCoreTools["RegisterCoreTools"]
    RegisterCoreTools --> PromptRegistry["PromptRegistry"]
    PromptRegistry --> McpClientManager["McpClientManager"]
    McpClientManager --> HookSystem["HookSystem"]
    HookSystem --> ContentGenerator["ContentGenerator"]
    ContentGenerator --> GeminiClient["GeminiClient"]
    GeminiClient --> ModelServices["ModelRouterService"]
    ModelServices --> GitService["GitService"]
```

Sources: [packages/core/src/config/config.ts:809-1176]()

---

## Extension and MCP Loading

Extensions and MCP servers are discovered and initialized during the `loadCliConfig()` phase prior to full application bootstrap [packages/cli/src/config/config.ts:473-483]().

### MCP Server Configuration

Admin allowlists and user configuration are merged to establish the final MCP server tool definitions [packages/cli/src/config/config.ts:676-694]().

Title: MCP Configuration Pipeline
```mermaid
flowchart LR
    UserMcp["settings.mcpServers"] --> Merge["MergeConfigurations"]
    ExtMcp["ExtensionMcpServers"] --> Merge
    Merge --> AdminCheck{"AdminAllowlistExists"}
    AdminCheck -->|Yes| ApplyAllowlist["applyAdminAllowlist()"]
    AdminCheck -->|No| ValidatedMcp["ValidatedMcpConfig"]
    ApplyAllowlist --> ValidatedMcp
    ValidatedMcp --> PassToConfig["PassToConfig"]
```

Sources: [packages/cli/src/config/config.ts:676-694]()

---

## Application Initialization

After `Config` is instantiated, `initializeApp()` performs final service readiness checks and tool discovery [packages/cli/src/core/initializer.ts:40-80]().

### Initialization Sequence

Title: Service Bootstrap and Model Readiness
```mermaid
sequenceDiagram
    participant Main as main()
    participant InitApp as initializeApp()
    participant Config as Config
    participant GC as GeminiClient
    participant MCM as McpClientManager
    participant TR as ToolRegistry

    Main->>InitApp: initializeApp(config, settings)
    InitApp->>Config: Initialize Config services
    InitApp->>GC: initialize() or resumeChat()
    InitApp->>MCM: startConfiguredMcpServers()
    MCM-->>TR: Register MCP tools
    InitApp->>TR: discoverAllTools()
    InitApp-->>Main: InitializationResult
```

Sources: [packages/cli/src/core/initializer.ts:40-80](), [packages/cli/src/gemini.tsx:288-288]()

---

## Mode Selection and Execution

Mode selection determines whether to run the Ink-based interactive UI or non-interactive headless script execution [packages/cli/src/gemini.tsx:296-334]().

Title: CLI Mode Selection Logic
```mermaid
flowchart TD
    ModeCheck{"ModeSelection"} --> CheckPrompt{"argv.prompt"}
    CheckPrompt -->|Yes| NonInteractive["NonInteractiveMode"]
    CheckPrompt -->|No| CheckTTY{"isTTY"}
    CheckTTY -->|Yes| Interactive["InteractiveMode"]
    CheckTTY -->|No| NonInteractive
    Interactive --> StartUI["startInteractiveUI()"]
    NonInteractive --> RunNI["runNonInteractive()"]
```

Sources: [packages/cli/src/gemini.tsx:296-334]()

---

## Error Handling and Cleanup

Cleanup handlers ensure state preservation and stdio restoration on exit [packages/cli/src/utils/cleanup.ts:16-56](). Unhandled rejections are intercepted and sent to the debug console [packages/cli/src/gemini.tsx:173-201]().

Sources: [packages/cli/src/gemini.tsx:68-74](), [packages/cli/src/gemini.tsx:173-201]()

---

## Initialization Performance Profiling

Startup duration is measured across stages using `startupProfiler` [packages/cli/src/gemini.tsx:232-232]() to monitor regressions in boot times.

Sources: [packages/cli/src/gemini.tsx:232-256]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/settings.md](docs/cli/settings.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [packages/cli/src/config/config.test.ts](packages/cli/src/config/config.test.ts)
- [packages/cli/src/config/config.ts](packages/cli/src/config/config.ts)
- [packages/cli/src/config/settings.test.ts](packages/cli/src/config/settings.test.ts)
- [packages/cli/src/config/settings.ts](packages/cli/src/config/settings.ts)
- [packages/cli/src/config/settingsSchema.test.ts](packages/cli/src/config/settingsSchema.test.ts)
- [packages/cli/src/config/settingsSchema.ts](packages/cli/src/config/settingsSchema.ts)
- [packages/cli/src/gemini.test.tsx](packages/cli/src/gemini.test.tsx)
- [packages/cli/src/gemini.tsx](packages/cli/src/gemini.tsx)
- [packages/cli/src/services/FileCommandLoader.test.ts](packages/cli/src/services/FileCommandLoader.test.ts)
- [packages/cli/src/services/FileCommandLoader.ts](packages/cli/src/services/FileCommandLoader.ts)
- [packages/cli/src/services/prompt-processors/argumentProcessor.test.ts](packages/cli/src/services/prompt-processors/argumentProcessor.test.ts)
- [packages/cli/src/services/prompt-processors/argumentProcessor.ts](packages/cli/src/services/prompt-processors/argumentProcessor.ts)
- [packages/cli/src/services/prompt-processors/types.ts](packages/cli/src/services/prompt-processors/types.ts)
- [packages/cli/src/ui/App.test.tsx](packages/cli/src/ui/App.test.tsx)
- [packages/cli/src/ui/App.tsx](packages/cli/src/ui/App.tsx)
- [packages/core/src/config/config.test.ts](packages/core/src/config/config.test.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/config/storage.test.ts](packages/core/src/config/storage.test.ts)
- [packages/core/src/config/storage.ts](packages/core/src/config/storage.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [schemas/settings.schema.json](schemas/settings.schema.json)

</details>



This page explains the architecture of the `Config` class defined in `packages/core/src/config/config.ts`, its input parameters via `ConfigParameters`, the service locator pattern it implements, and how dependency injection flows throughout the core and CLI packages.

For details on the hierarchical settings schema and merging strategy, see [Settings Management](4.3). For the application startup lifecycle that triggers configuration parsing, see [Application Lifecycle and Initialization](4.1).

---

## Overview

The `Config` class is the central runtime configuration object in Gemini CLI. It acts as both a **configuration repository** and a **service locator**. Created once per session, it holds all resolved settings, owns major long-lived subsystems (such as the API client, tool registry, policy engine, and MCP manager), and is passed down by reference to dependent modules. This enables a clean **dependency injection** pattern where services are queried or injected rather than instantiated globally.

- **Config class location:** `[packages/core/src/config/config.ts]()`
- **CLI factory function (`loadCliConfig()`):** `[packages/cli/src/config/config.ts]()`

Key architectural principles:
1. **Service Locator**: `Config` encapsulates access to core services via getter methods (e.g., `getGeminiClient()`, `getToolRegistry()`, `getPolicyEngine()`).
2. **Dependency Injection**: Subsystems receive `Config` or specific services via constructor parameters or React context, eliminating tight global coupling.
3. **Two-Phase Initialization**: The constructor performs synchronous assignment of primitive values and lightweight objects, while `initialize()` handles asynchronous service bootstrap.

Title: "Config Initialization Flow"
```mermaid
---
title: "Config Initialization Flow"
---
graph TD
    ConfigParameters["ConfigParameters"] --> NewConfig["new Config(params)"]
    NewConfig --> SyncInit["Sync: sets fields, creates lightweight services"]
    SyncConfig["SyncInit"] --> AsyncInit["config.initialize()"]
    AsyncInit --> Services["Async: creates GeminiClient, ToolRegistry, McpClientManager, HookSystem"]
    Services --> Consumer["AppContainer / runNonInteractive / GeminiCliAgent"]
```
Sources: `[packages/core/src/config/config.ts]()`, `[packages/cli/src/gemini.tsx]()`

---

## Service Locator Pattern and Dependency Injection

`Config` manages the lifecycle of core application services, separating configuration state from execution logic.

Title: "Config Service Locator and Lifecycle"
```mermaid
---
title: "Config Service Locator and Lifecycle"
---
graph TD
    ConfigClass["Config"]

    subgraph SyncServices ["Synchronous Services (Constructor)"]
        StorageSvc["Storage"]
        WorkspaceContextSvc["WorkspaceContext"]
        PolicyEngineSvc["PolicyEngine"]
        MessageBusSvc["MessageBus"]
        FileExclusionsSvc["FileExclusions"]
        ModelRouterServiceSvc["ModelRouterService"]
    end

    subgraph AsyncServices ["Async Services (initialize method)"]
        ContentGeneratorSvc["ContentGenerator"]
        GeminiClientSvc["GeminiClient"]
        ToolRegistrySvc["ToolRegistry"]
        McpClientManagerSvc["McpClientManager"]
        HookSystemSvc["HookSystem"]
        AgentRegistrySvc["AgentRegistry"]
    end

    ConfigClass -->|"constructor"| StorageSvc
    ConfigClass -->|"constructor"| WorkspaceContextSvc
    ConfigClass -->|"constructor"| PolicyEngineSvc
    ConfigClass -->|"constructor"| MessageBusSvc
    ConfigClass -->|"constructor"| FileExclusionsSvc
    ConfigClass -->|"constructor"| ModelRouterServiceSvc

    ConfigClass -->|"initialize()"| ContentGeneratorSvc
    ConfigClass -->|"initialize()"| GeminiClientSvc
    ConfigClass -->|"initialize()"| ToolRegistrySvc
    ConfigClass -->|"initialize()"| McpClientManagerSvc
    ConfigClass -->|"initialize()"| HookSystemSvc
    ConfigClass -->|"initialize()"| AgentRegistrySvc

    ContentGeneratorSvc --> GeminiClientSvc
    ToolRegistrySvc --> GeminiClientSvc
    McpClientManagerSvc --> ToolRegistrySvc
```
Sources: `[packages/core/src/config/config.ts]()`

Dependency injection allows UI and scheduler layers to interact with core engines via well-defined references:

Title: "Dependency Injection Flow"
```mermaid
---
title: "Dependency Injection Flow"
---
flowchart LR
    ConfigInstance["Config"]

    subgraph UI["UI Layer"]
        AppContainerComp["AppContainer"]
        UseGeminiStreamHook["useGeminiStream hook"]
        CoreToolSchedulerComp["CoreToolScheduler"]
    end

    subgraph Core["Core Layer"]
        GeminiClientClass["GeminiClient"]
        ToolRegistryClass["ToolRegistry"]
        PolicyEngineClass["PolicyEngine"]
        MessageBusClass["MessageBus"]
    end

    AppContainerComp -->|"receives via context/props"| ConfigInstance
    UseGeminiStreamHook -->|"receives via props"| ConfigInstance
    CoreToolSchedulerComp -->|"receives via constructor"| ConfigInstance

    UseGeminiStreamHook -->|"calls"| GeminiClientClass
    CoreToolSchedulerComp -->|"calls"| ToolRegistryClass
    CoreToolSchedulerComp -->|"calls"| PolicyEngineClass
    PolicyEngineClass -->|"uses"| MessageBusClass

    ConfigInstance -.->|"getGeminiClient()"| GeminiClientClass
    ConfigInstance -.->|"getToolRegistry()"| ToolRegistryClass
    ConfigInstance -.->|"getPolicyEngine()"| PolicyEngineClass
    ConfigInstance -.->|"getMessageBus()"| MessageBusClass
```
Sources: `[packages/cli/src/ui/App.tsx]()`, `[packages/core/src/config/config.ts]()`

Sources: `[packages/core/src/config/config.ts]()`

---

## `ConfigParameters` Interface

The `ConfigParameters` type defines the payload supplied to the `Config` constructor. Key fields include:

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `sessionId` | `string` | Unique identifier for the active execution session `[packages/core/src/config/config.ts]()` |
| `model` | `string` | Primary Gemini model identifier `[packages/core/src/config/config.ts]()` |
| `targetDir` | `string` | Absolute path representing the project root directory `[packages/core/src/config/config.ts]()` |
| `approvalMode` | `ApprovalMode` | Security tier governing tool execution permissions `[packages/core/src/config/config.ts]()` |
| `sandbox` | `SandboxConfig` | Options container for isolated tool execution sandboxes `[packages/core/src/config/config.ts]()` |
| `settings` | `MergedSettings` | Fully resolved and merged user, project, and system settings `[packages/core/src/config/config.ts]()` |

Sources: `[packages/core/src/config/config.ts]()`

---

## The `Config` Class Implementation

### Synchronous Constructor
The `Config` constructor sets up property bindings and instantiates services that do not require asynchronous I/O or network connections.

| Service / Component | Field Name | Purpose |
| :--- | :--- | :--- |
| `WorkspaceContext` | `workspaceContext` | Manages root directories and active paths `[packages/core/src/config/config.ts]()` |
| `Storage` | `storage` | Manages state persistence, logs, and checkpoints `[packages/core/src/config/config.ts]()` |
| `PolicyEngine` | `policyEngine` | Evaluates permission rules for tool execution `[packages/core/src/config/config.ts]()` |
| `ModelRouterService` | `modelRouterService` | Determines model routing rules and fallbacks `[packages/core/src/config/config.ts]()` |
| `MessageBus` | `messageBus` | Coordinates inter-component confirmation messaging `[packages/core/src/config/config.ts]()` |

Sources: `[packages/core/src/config/config.ts]()`

### Async `initialize()` Method
The `initialize()` method performs asynchronous setup, such as initializing telemetry, establishing API content generators, and loading built-in tools and MCP servers.

Title: "Config Async Initialization Sequence"
```mermaid
---
title: "Config Async Initialization Sequence"
---
flowchart TD
    Start["config.initialize()"] --> CheckInit{"this.initialized"}
    CheckInit -->|"true"| Done["return"]
    CheckInit -->|"false"| Telemetry["initializeTelemetry()"]
    Telemetry --> ContentGen["createContentGenerator()"]
    ContentGen --> GeminiClientInst["new GeminiClient()"]
    GeminiClientInst --> ToolRegInst["new ToolRegistry()"]
    ToolRegInst --> RegisterTools["registerBuiltinTools()"]
    RegisterTools --> McpMgr["new McpClientManager()"]
    McpMgr --> HookSys["new HookSystem()"]
    HookSys --> SetFlag["this.initialized = true"]
```
Sources: `[packages/core/src/config/config.ts]()`

**Built-in tools registered during initialization:**
- **Filesystem Tools:** `LSTool`, `ReadFileTool`, `GlobTool`, `EditTool`, `WriteFileTool` `[packages/core/src/config/config.ts]()`
- **Search Tools:** `GrepTool`, `RipGrepTool` `[packages/core/src/config/config.ts]()`
- **Interactive Prompts:** `AskUserTool` `[packages/core/src/config/config.ts]()`
- **Memory & Tasks:** `UpdateTopicTool`, `WriteTodosTool` `[packages/core/src/config/config.ts]()`
- **Planning Mode:** `EnterPlanModeTool`, `ExitPlanModeTool` `[packages/core/src/config/config.ts]()`

Sources: `[packages/core/src/config/config.ts]()`

---

## `loadCliConfig` Factory Function

Located in the CLI package, `loadCliConfig` acts as the bridge between raw command-line flags, environment variables, settings files, and the core `Config` instance.

Key responsibilities include:
1. **Approval Resolution:** Evaluates flags like `--yolo` or `--approval-mode` alongside project settings `[packages/cli/src/config/config.ts]()`.
2. **Model Resolution:** Resolves model aliases and environment overrides into concrete model names `[packages/cli/src/config/config.ts]()`.
3. **Sandbox Configuration:** Loads container profiles or security restrictions `[packages/cli/src/config/config.ts]()`.

Sources: `[packages/cli/src/config/config.ts]()`, `[packages/cli/src/gemini.tsx]()`

---

# Page: Settings Management

# Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/settings.md](docs/cli/settings.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [packages/cli/src/config/config.test.ts](packages/cli/src/config/config.test.ts)
- [packages/cli/src/config/config.ts](packages/cli/src/config/config.ts)
- [packages/cli/src/config/settings.test.ts](packages/cli/src/config/settings.test.ts)
- [packages/cli/src/config/settings.ts](packages/cli/src/config/settings.ts)
- [packages/cli/src/config/settingsSchema.test.ts](packages/cli/src/config/settingsSchema.test.ts)
- [packages/cli/src/config/settingsSchema.ts](packages/cli/src/config/settingsSchema.ts)
- [packages/cli/src/gemini.test.tsx](packages/cli/src/gemini.test.tsx)
- [packages/cli/src/gemini.tsx](packages/cli/src/gemini.tsx)
- [packages/cli/src/ui/App.test.tsx](packages/cli/src/ui/App.test.tsx)
- [packages/cli/src/ui/App.tsx](packages/cli/src/ui/App.tsx)
- [packages/cli/src/ui/components/AgentConfigDialog.test.tsx](packages/cli/src/ui/components/AgentConfigDialog.test.tsx)
- [packages/cli/src/ui/components/AgentConfigDialog.tsx](packages/cli/src/ui/components/AgentConfigDialog.tsx)
- [packages/cli/src/ui/components/SettingsDialog.test.tsx](packages/cli/src/ui/components/SettingsDialog.test.tsx)
- [packages/cli/src/ui/components/SettingsDialog.tsx](packages/cli/src/ui/components/SettingsDialog.tsx)
- [packages/cli/src/ui/components/__snapshots__/SettingsDialog-SettingsDialog-Initial-Rendering-should-render-the-bottom-border-correctly-when-height-is-constrained.snap.svg](packages/cli/src/ui/components/__snapshots__/SettingsDialog-SettingsDialog-Initial-Rendering-should-render-the-bottom-border-correctly-when-height-is-constrained.snap.svg)
- [packages/cli/src/ui/components/__snapshots__/SettingsDialog.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/SettingsDialog.test.tsx.snap)
- [packages/cli/src/ui/components/shared/BaseSettingsDialog.test.tsx](packages/cli/src/ui/components/shared/BaseSettingsDialog.test.tsx)
- [packages/cli/src/ui/components/shared/BaseSettingsDialog.tsx](packages/cli/src/ui/components/shared/BaseSettingsDialog.tsx)
- [packages/cli/src/ui/contexts/KeypressContext.test.tsx](packages/cli/src/ui/contexts/KeypressContext.test.tsx)
- [packages/cli/src/ui/contexts/KeypressContext.tsx](packages/cli/src/ui/contexts/KeypressContext.tsx)
- [packages/cli/src/ui/hooks/useInlineEditBuffer.test.ts](packages/cli/src/ui/hooks/useInlineEditBuffer.test.ts)
- [packages/cli/src/ui/hooks/useInlineEditBuffer.ts](packages/cli/src/ui/hooks/useInlineEditBuffer.ts)
- [packages/cli/src/ui/hooks/useKeypress.test.tsx](packages/cli/src/ui/hooks/useKeypress.test.tsx)
- [packages/cli/src/ui/hooks/useSettingsNavigation.test.ts](packages/cli/src/ui/hooks/useSettingsNavigation.test.ts)
- [packages/cli/src/ui/hooks/useSettingsNavigation.ts](packages/cli/src/ui/hooks/useSettingsNavigation.ts)
- [packages/cli/src/utils/dialogScopeUtils.test.ts](packages/cli/src/utils/dialogScopeUtils.test.ts)
- [packages/cli/src/utils/dialogScopeUtils.ts](packages/cli/src/utils/dialogScopeUtils.ts)
- [packages/cli/src/utils/settingsUtils.test.ts](packages/cli/src/utils/settingsUtils.test.ts)
- [packages/cli/src/utils/settingsUtils.ts](packages/cli/src/utils/settingsUtils.ts)
- [packages/core/src/config/config.test.ts](packages/core/src/config/config.test.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [schemas/settings.schema.json](schemas/settings.schema.json)

</details>



This page documents the internal architecture of the Settings Management system in Gemini CLI. It details how settings are loaded from multiple configuration sources, merged hierarchically using configurable merge strategies (`REPLACE`, `CONCAT`, `UNION`, `SHALLOW_MERGE`), validated against a canonical schema, persisted, and reactively updated throughout the application lifecycle.

For user-facing configuration guides, see [Basic Configuration](2.3). For the `Config` class architecture that consumes these merged settings, see [Configuration System](4.2).

---

## Settings Architecture Overview

The Settings Management system provides a hierarchical, schema-driven configuration framework managed primarily through `LoadedSettings` [packages/cli/src/config/settings.ts:131-348]() and `SETTINGS_SCHEMA` [packages/cli/src/config/settingsSchema.ts:159-160]().

### High-Level Settings Flow

Title: Settings Data Flow and Resolution
```mermaid
graph TB
    subgraph "Settings_Sources"
        SchemaDefaults["SchemaDefaults<br/>(Built-in)"]
        SystemDefaults["SystemDefaults<br/>system-defaults.json"]
        SystemSettings["SystemSettings<br/>settings.json (Global)"]
        UserSettings["UserSettings<br/>~/.gemini/settings.json"]
        WorkspaceSettings["WorkspaceSettings<br/>.gemini/settings.json"]
        RemoteAdminSettings["RemoteAdminSettings<br/>(fetchAdminControls)"]
    end
    
    subgraph "Loading_and_Validation"
        LoadSettings["loadSettings()"]
        ValidateSettings["validateSettings()"]
        IsWorkspaceTrusted["isWorkspaceTrusted()"]
        ResolveEnvVars["resolveEnvVarsInObject()"]
    end
    
    subgraph "LoadedSettings_Class"
        SettingsFiles["SettingsFile_objects<br/>(system, systemDefaults, user, workspace)"]
        CustomDeepMerge["customDeepMerge()<br/>with getMergeStrategyForPath()"]
        MergedResult["merged: MergedSettings"]
        Snapshot["LoadedSettingsSnapshot<br/>(immutable)"]
    end
    
    subgraph "Consumers"
        ConfigClass["Config_class"]
        ReactComponents["React_Components<br/>(via useSyncExternalStore)"]
        CliArgs["CLI_argument_parsing"]
    end
    
    SchemaDefaults --> LoadSettings
    SystemDefaults --> LoadSettings
    SystemSettings --> LoadSettings
    UserSettings --> LoadSettings
    WorkspaceSettings --> LoadSettings
    
    LoadSettings --> ValidateSettings
    LoadSettings --> ResolveEnvVars
    LoadSettings --> IsWorkspaceTrusted
    
    ValidateSettings --> SettingsFiles
    IsWorkspaceTrusted --> SettingsFiles
    ResolveEnvVars --> SettingsFiles
    
    SettingsFiles --> CustomDeepMerge
    CustomDeepMerge --> MergedResult
    MergedResult --> Snapshot
    
    RemoteAdminSettings -.->|setRemoteAdminSettings()| MergedResult
    
    Snapshot --> ConfigClass
    Snapshot --> ReactComponents
    MergedResult --> CliArgs
```

**Key Components:**
- **Settings Sources**: Multiple configuration scopes defined by `SettingScope` [packages/cli/src/config/settings.ts:131-139]().
- **LoadedSettings**: Central class managing raw scope files, trust state, and merging logic [packages/cli/src/config/settings.ts:347-348]().
- **Schema**: Drives validation, fallback defaults, and merge strategies via `SETTINGS_SCHEMA` [packages/cli/src/config/settingsSchema.ts:159-160]().
- **Trust Model**: Workspace settings are ignored unless the workspace is marked as trusted via `isWorkspaceTrusted()` [packages/cli/src/config/settings.ts:358-366]().

Sources:
- `[packages/cli/src/config/settings.ts:131-348]()`
- `[packages/cli/src/config/settingsSchema.ts:159-160]()`

---

## Settings Hierarchy and Precedence

Settings are loaded from multiple sources and combined using strict precedence rules [packages/cli/src/config/settings.ts:253-277]():

| Level | Source | Path | Precedence | Can Override | Notes |
|-------|--------|------|------------|--------------|-------|
| 1 | **Schema Defaults** | Built-in | Lowest | - | Hard-coded defaults from `SETTINGS_SCHEMA` [packages/cli/src/config/settingsSchema.ts:159-160]() |
| 2 | **System Defaults** | `/etc/gemini-cli/system-defaults.json` | Low | Schema Defaults | System-wide base defaults [packages/cli/src/config/settings.ts:119-128]() |
| 3 | **User Settings** | `~/.gemini/settings.json` | Medium | System Defaults | Per-user global configuration [packages/cli/src/config/settings.ts:82-83]() |
| 4 | **Workspace Settings** | `.gemini/settings.json` | High | User Settings | Project-specific (requires workspace trust) [packages/cli/src/config/settings.ts:131-137]() |
| 5 | **System Settings** | `/etc/gemini-cli/settings.json` | Higher | Workspace Settings | System-wide overrides and policies [packages/cli/src/config/settings.ts:106-117]() |
| 6 | **Remote Admin Settings** | Admin Controls API | Highest | All file-based settings | Remote administration via `fetchAdminControls` [packages/core/src/code_assist/admin/admin_controls.ts:1-50]() |

Sources:
- `[packages/cli/src/config/settings.ts:82-128]()`
- `[packages/cli/src/config/settingsSchema.ts:159-160]()`

---

## Merge Strategies

The settings system supports four merge strategies defined in `MergeStrategy` [packages/cli/src/config/settingsSchema.ts:90-99]():

| Strategy | Enum Value | Behavior | Use Cases |
|----------|------------|----------|-----------|
| **Replace** | `REPLACE` | Later value completely overwrites earlier value | Primitives (strings, numbers, booleans) |
| **Concat** | `CONCAT` | Arrays are concatenated in order | Ordered lists where repetition is valid |
| **Union** | `UNION` | Arrays are merged, retaining only unique entries | Policy paths, tool configurations |
| **Shallow Merge** | `SHALLOW_MERGE` | Objects are merged at the first level only | Map-like objects such as `mcpServers` [packages/cli/src/config/settingsSchema.ts:169-174]() |

### Schema-Driven Merge Strategy Resolution

Title: Merge Strategy Lookup Logic
```mermaid
graph TB
    PathInput["SettingPath<br/>(e.g., 'mcpServers')"] --> GetMergeStrategy["getMergeStrategyForPath()"]
    
    GetMergeStrategy --> GetSchema["getSettingsSchema()"]
    
    GetSchema --> Traverse["Traverse path through schema"]
    
    Traverse --> CheckDef{"Has explicit<br/>mergeStrategy?"}
    
    CheckDef -->|Yes| ReturnStrategy["Return merge strategy"]
    CheckDef -->|No| CheckParent{"Parent has<br/>additionalProperties<br/>with strategy?"}
    
    CheckParent -->|Yes| ReturnStrategy
    CheckParent -->|No| ReturnReplace["Return REPLACE (default)"]
```

Sources:
- `[packages/cli/src/config/settings.ts:59-80]()`
- `[packages/cli/src/config/settingsSchema.ts:90-99]()`

---

## The LoadedSettings Class

### Class Structure

Title: LoadedSettings Class Entity Relationship
```mermaid
classDiagram
    class LoadedSettings {
        +SettingsFile system
        +SettingsFile systemDefaults
        +SettingsFile user
        +SettingsFile workspace
        +boolean isTrusted
        +SettingsError[] errors
        -MergedSettings _merged
        -LoadedSettingsSnapshot _snapshot
        -Partial~Settings~ _remoteAdminSettings
        
        +MergedSettings merged
        +setTrusted(isTrusted: boolean) void
        +setValue(scope: LoadableSettingScope, key: string, value: unknown) void
        +setRemoteAdminSettings(remoteSettings: AdminControlsSettings) void
        +forScope(scope: LoadableSettingScope) SettingsFile
        +subscribe(listener: Function) Function
        +getSnapshot() LoadedSettingsSnapshot
        -computeMergedSettings() MergedSettings
        -computeSnapshot() LoadedSettingsSnapshot
    }
    
    class SettingsFile {
        +Settings settings
        +Settings originalSettings
        +string path
        +string rawJson
        +boolean readOnly
    }
    
    class LoadedSettingsSnapshot {
        +SettingsFile system
        +SettingsFile systemDefaults
        +SettingsFile user
        +SettingsFile workspace
        +boolean isTrusted
        +SettingsError[] errors
        +MergedSettings merged
    }
    
    LoadedSettings --> SettingsFile : "manages scopes"
    LoadedSettings --> LoadedSettingsSnapshot : "produces immutable snapshot"
```

Sources:
- `[packages/cli/src/config/settings.ts:347-533]()`

### State Management and Reactivity

The `LoadedSettings` class exposes an external store pattern compatible with React's `useSyncExternalStore` [packages/cli/src/config/settings.ts:433-461]():

```mermaid
sequenceDiagram
    participant User
    participant UI as ReactComponent<br/>useSyncExternalStore
    participant LS as LoadedSettings
    participant CE as coreEvents
    
    User->>UI: Interacts with Settings Dialog
    UI->>LS: setValue(scope, key, value)
    
    LS->>LS: Update settings.settings
    LS->>LS: saveSettings(settingsFile)
    LS->>LS: computeMergedSettings()
    LS->>LS: computeSnapshot()
    
    LS->>CE: emitSettingsChanged()
    
    CE->>UI: Notify subscribers
    UI->>LS: getSnapshot()
    LS-->>UI: Return new immutable snapshot
    
    UI->>UI: React re-renders component tree
```

**Key Methods:**

| Method | Purpose | Triggers Re-render |
|--------|---------|-------------------|
| `setValue()` | Updates setting value and persists to disk [packages/cli/src/config/settings.ts:482-506]() | Yes |
| `setTrusted()` | Updates workspace trust state and recomputes [packages/cli/src/config/settings.ts:463-480]() | Yes |
| `setRemoteAdminSettings()` | Applies enterprise admin policy overrides [packages/cli/src/config/settings.ts:508-533]() | Yes |
| `subscribe()` | Registers change listeners [packages/cli/src/config/settings.ts:454-461]() | N/A |
| `getSnapshot()` | Returns immutable state snapshot [packages/cli/src/config/settings.ts:433-449]() | N/A |

Sources:
- `[packages/cli/src/config/settings.ts:433-533]()`

---

## Settings Schema System

The `SETTINGS_SCHEMA` in `settingsSchema.ts` acts as the single source of truth for configuration structures, data types, categories, and UI metadata.

Title: Schema Structure and Metadata
```mermaid
graph TB
    subgraph "Schema_Definition"
        SchemaObject["SETTINGS_SCHEMA<br/>(settingsSchema.ts)"]
        TopLevel["Top-Level_Sections<br/>(general, ui, tools, mcpServers)"]
        Metadata["Metadata<br/>(type, default, label, requiresRestart)"]
        MergeStrat["mergeStrategy"]
    end
    
    subgraph "Schema_Consumers"
        GetDefaults["getDefaultsFromSchema()"]
        GetMerge["getMergeStrategyForPath()"]
        ValidateSettings["validateSettings()"]
        TsType["TypeScript_Settings_type"]
    end
    
    SchemaObject --> TopLevel
    TopLevel --> Metadata
    TopLevel --> MergeStrat
    
    SchemaObject --> GetDefaults
    SchemaObject --> GetMerge
    SchemaObject --> ValidateSettings
    SchemaObject --> TsType
```

Sources:
- `[packages/cli/src/config/settingsSchema.ts:159-160]()`
- `[packages/cli/src/config/settings.ts:57-80]()`

---

## Workspace Trust Model

Workspace settings are ignored unless the workspace directory is verified as trusted via `isWorkspaceTrusted()` [packages/cli/src/config/trustedFolders.ts:33-38](), preventing malicious local project configurations from altering sensitive security parameters.

Title: Workspace Trust Resolution
```mermaid
graph TB
    LoadWorkspace["Load workspace settings<br/>(.gemini/settings.json)"] --> CheckTrust["isWorkspaceTrusted()"]
    CheckTrust -->|Yes| ApplyWorkspace["Apply workspace settings to merged stack"]
    CheckTrust -->|No| DiscardWorkspace["Drop workspace settings & log warning"]
```

Sources:
- `[packages/cli/src/config/settings.ts:358-366]()`
- `[packages/cli/src/config/trustedFolders.ts:33-38]()`

---

## Remote Admin Settings

Remote admin controls provide top-level enterprise policy overrides fetched during startup and injected into the active settings stack.

Title: Remote Admin Precedence Flow
```mermaid
sequenceDiagram
    participant CLI as CLI Startup
    participant AdminClient as AdminControls API
    participant LS as LoadedSettings
    
    CLI->>AdminClient: fetchAdminControls()
    AdminClient-->>CLI: AdminControlsSettings payload
    
    CLI->>LS: setRemoteAdminSettings(remoteSettings)
    LS->>LS: computeMergedSettings()
    Note over LS: Overrides all file-based and user settings
```

Sources:
- `[packages/cli/src/config/settings.ts:508-533]()`

---

## Settings Persistence and Updates

Settings files are stored as JSON with comment support.

| Function | Purpose | File |
|----------|---------|------|
| `saveSettings()` | Persists a `SettingsFile` object to disk [packages/cli/src/config/settings.ts:698-729]() | `packages/cli/src/config/settings.ts` |
| `updateSettingsFilePreservingFormat()` | Updates JSON values while retaining user comments | `packages/cli/src/utils/commentJson.ts` |
| `setNestedProperty()` | Helper to assign nested object paths safely [packages/cli/src/config/settings.ts:214-238]() | `packages/cli/src/config/settings.ts` |

Sources:
- `[packages/cli/src/config/settings.ts:214-238,698-729]()`

---

## Settings Validation and Migration

### Validation Pipeline

Title: Validation and Migration Flow
```mermaid
graph TB
    ParseFile["Load settings file"] --> StripComments["strip-json-comments"]
    StripComments --> JsonParse["JSON.parse()"]
    JsonParse --> Validate["validateSettings()"]
    Validate --> RecordErrors["Record SettingsError[]"]
    Validate --> Migrate["migrateDeprecatedSettings()"]
    Migrate --> ReturnFile["Return validated SettingsFile"]
```

**Migration Example:**
Deprecated options (such as `accessibility.enableLoadingPhrases`) are automatically migrated to new paths (`ui.loadingPhrases`) during loading to ensure backward compatibility [packages/cli/src/config/settings.ts:812-889]().

Sources:
- `[packages/cli/src/config/settings-validation.ts:1-50]()`
- `[packages/cli/src/config/settings.ts:812-889]()`

---

# Page: Gemini API Client Architecture

# Gemini API Client Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/ui/hooks/useGeminiStream.test.tsx](packages/cli/src/ui/hooks/useGeminiStream.test.tsx)
- [packages/cli/src/ui/hooks/useGeminiStream.ts](packages/cli/src/ui/hooks/useGeminiStream.ts)
- [packages/cli/src/ui/hooks/useToolScheduler.test.ts](packages/cli/src/ui/hooks/useToolScheduler.test.ts)
- [packages/cli/src/ui/hooks/useToolScheduler.ts](packages/cli/src/ui/hooks/useToolScheduler.ts)
- [packages/core/src/code_assist/codeAssist.test.ts](packages/core/src/code_assist/codeAssist.test.ts)
- [packages/core/src/code_assist/codeAssist.ts](packages/core/src/code_assist/codeAssist.ts)
- [packages/core/src/code_assist/converter.test.ts](packages/core/src/code_assist/converter.test.ts)
- [packages/core/src/code_assist/converter.ts](packages/core/src/code_assist/converter.ts)
- [packages/core/src/code_assist/server.test.ts](packages/core/src/code_assist/server.test.ts)
- [packages/core/src/code_assist/server.ts](packages/core/src/code_assist/server.ts)
- [packages/core/src/code_assist/setup.test.ts](packages/core/src/code_assist/setup.test.ts)
- [packages/core/src/code_assist/setup.ts](packages/core/src/code_assist/setup.ts)
- [packages/core/src/code_assist/telemetry.test.ts](packages/core/src/code_assist/telemetry.test.ts)
- [packages/core/src/code_assist/telemetry.ts](packages/core/src/code_assist/telemetry.ts)
- [packages/core/src/code_assist/types.ts](packages/core/src/code_assist/types.ts)
- [packages/core/src/core/client.test.ts](packages/core/src/core/client.test.ts)
- [packages/core/src/core/client.ts](packages/core/src/core/client.ts)
- [packages/core/src/core/contentGenerator.test.ts](packages/core/src/core/contentGenerator.test.ts)
- [packages/core/src/core/contentGenerator.ts](packages/core/src/core/contentGenerator.ts)
- [packages/core/src/core/geminiChat.test.ts](packages/core/src/core/geminiChat.test.ts)
- [packages/core/src/core/geminiChat.ts](packages/core/src/core/geminiChat.ts)
- [packages/core/src/core/loggingContentGenerator.test.ts](packages/core/src/core/loggingContentGenerator.test.ts)
- [packages/core/src/core/loggingContentGenerator.ts](packages/core/src/core/loggingContentGenerator.ts)
- [packages/core/src/core/turn.test.ts](packages/core/src/core/turn.test.ts)
- [packages/core/src/core/turn.ts](packages/core/src/core/turn.ts)
- [packages/core/src/telemetry/telemetry-utils.test.ts](packages/core/src/telemetry/telemetry-utils.test.ts)
- [packages/core/src/utils/errors.test.ts](packages/core/src/utils/errors.test.ts)
- [packages/core/src/utils/errors.ts](packages/core/src/utils/errors.ts)
- [packages/core/src/utils/language-detection.test.ts](packages/core/src/utils/language-detection.test.ts)
- [packages/core/src/utils/language-detection.ts](packages/core/src/utils/language-detection.ts)

</details>



## Purpose and Scope

This document details the architecture of the Gemini API client layer, providing the core abstraction for communicating with Google's Gemini API, Vertex AI, and Code Assist services. This includes the `GeminiClient` class (`[packages/core/src/core/client.ts:99-135]()`), `GeminiChat` (`[packages/core/src/core/geminiChat.ts]()`), authentication flows (`[packages/core/src/core/contentGenerator.ts:63-100]()`), the `ContentGenerator` interface (`[packages/core/src/core/contentGenerator.ts:39-61]()`), model initialization and routing, and local client integrations.

For information about streaming UI integration, see [UI State Management](4.8). For tool execution coordination, see [Tool Execution Pipeline](4.7). For configuration and initialization, see [Application Lifecycle and Initialization](4.1).

---

## Core Components Overview

The Gemini API client layer is structured into distinct tiers, separating session orchestration, conversation state management, low-level API abstraction, and credential handling:

| Component | File | Primary Responsibility |
|-----------|------|------------------------|
| `GeminiClient` | `[packages/core/src/core/client.ts:99]()` | Session-level orchestration, model state, and turn coordination (`[packages/core/src/core/client.ts:99-154]()`) |
| `GeminiChat` | `[packages/core/src/core/geminiChat.ts]()` | Conversation history, content validation, and mid-stream retry logic (`[packages/core/src/core/geminiChat.ts:108-121]()`) |
| `ContentGenerator` | `[packages/core/src/core/contentGenerator.ts:39]()` | Abstract interface for generating content and counting tokens (`[packages/core/src/core/contentGenerator.ts:39-61]()`) |
| `CodeAssistServer` | `[packages/code_assist/server.ts:77]()` | `ContentGenerator` implementation for Google Cloud Code Assist (`[packages/code_assist/server.ts:77-87]()`) |

### System Architecture Diagram: Natural Language Space to Code Entity Space

Title: Client Architecture Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace["Natural Language & User Request"]"
        UserPrompt["User Prompt & Tools"] --> ClientAPI
    end

    subgraph "CodeEntitySpace["Code Entity Space"]"
        ClientAPI["GeminiClient<br/>[packages/core/src/core/client.ts:99]()"] --> Chat["GeminiChat<br/>[packages/core/src/core/geminiChat.ts]()"]
        Chat --> Gen["ContentGenerator<br/>[packages/core/src/core/contentGenerator.ts:39]()"]
        Gen -->|OAuth| CAS["CodeAssistServer<br/>[packages/core/src/code_assist/server.ts:77]()"]
        Gen -->|API Key| GGen["GoogleGenAI<br/>SDK Client"]
    end

    Sources: ["[packages/core/src/core/client.ts:99-135](), [packages/core/src/core/contentGenerator.ts:39-61](), [packages/core/src/code_assist/server.ts:77-87]()"]
```

Sources: `[packages/core/src/core/client.ts:99-135]`, `[packages/core/src/core/contentGenerator.ts:39-61]`, `[packages/core/src/code_assist/server.ts:77-87]`

---

## GeminiClient: Session Orchestrator

The `GeminiClient` class (`[packages/core/src/core/client.ts:99]()`) is the primary entry point for all API interactions within a session, managing loop detection, chat compression, agent history, and system instruction updates.

### Key Responsibilities
- **Initialization**: Sets up `LoopDetectionService`, `ChatCompressionService`, `AgentHistoryProvider`, and `ToolOutputMaskingService` (`[packages/core/src/core/client.ts:119-126]()`).
- **Event Handling**: Listens for `ModelChanged`, `MemoryChanged`, and `ApprovalModeChanged` core events to reset active sequence models or update system instructions (`[packages/core/src/core/client.ts:129-153]()`).
- **Hook Integration**: Executes `fireBeforeAgentEvent` safety checks and session lifecycle triggers (`[packages/core/src/core/client.ts:174-200]()`).

Sources: `[packages/core/src/core/client.ts:99-200]`

---

## GeminiChat: Conversation Manager and Streaming

The `GeminiChat` class coordinates conversation turns and streaming responses against a `ContentGenerator`.

### Responsibilities
- **Mid-Stream Retries**: Implements retry logic (`MidStreamRetryOptions`) with exponential backoff for transient network errors or malformed stream chunks (`[packages/core/src/core/geminiChat.ts:117-122]()`).
- **Content Validation**: Validates model responses to ensure non-empty parts and correct alternation of user and model roles (`[packages/core/src/core/geminiChat.ts:153-170]()`).
- **Synthetic Thoughts**: Handles `SYNTHETIC_THOUGHT_SIGNATURE` for models requiring reasoning tokens (`[packages/core/src/core/geminiChat.ts:123-124]()`).

Title: Content Validation Flow
```mermaid
flowchart TD
    Start["GenerateContentResponse received"] --> HasCandidates{"candidates present?"}
    HasCandidates -->|No| Invalid["Invalid: return false"]
    HasCandidates -->|Yes| HasContent{"content defined?"}
    HasContent -->|No| Invalid
    HasContent -->|Yes| HasParts{"parts array non-empty?"}
    HasParts -->|No| Invalid
    HasParts -->|Yes| CheckParts["Iterate through parts"]
    CheckParts --> Valid["Valid: return true"]

    Sources: ["[packages/core/src/core/geminiChat.ts:153-188]()"]
```

Sources: `[packages/core/src/core/geminiChat.ts:108-188]`

---

## ContentGenerator and Authentication Flows

The `ContentGenerator` interface (`[packages/core/src/core/contentGenerator.ts:39-61]`) defines methods for generating content, streaming, counting tokens, and embedding contents. Authentication types are determined via `AuthType` (`[packages/core/src/core/contentGenerator.ts:63-70]`).

### Authentication Matrix

| `AuthType` | Description | Implementation Class |
|------------|-------------|----------------------|
| `LOGIN_WITH_GOOGLE` | OAuth via Google Account / Code Assist | `CodeAssistServer` (`[packages/core/src/code_assist/server.ts:77]()`) |
| `USE_GEMINI` | Direct Gemini API Key | `GoogleGenAI` wrapper (`[packages/core/src/core/contentGenerator.ts:183]()`) |
| `USE_VERTEX_AI` | Vertex AI on Google Cloud | `GoogleGenAI` with `vertexai: true` (`[packages/core/src/core/contentGenerator.ts:195]()`) |
| `COMPUTE_ADC` | Application Default Credentials | Metadata server auth (`[packages/core/src/core/contentGenerator.ts:167]()`) |
| `GATEWAY` | Custom HTTP Gateway | Custom Base URL configuration (`[packages/core/src/core/contentGenerator.ts:200]()`) |

### System Architecture Diagram: Authentication Mapping to Code Entities

Title: Authentication Flow and ContentGenerator Selection
```mermaid
graph TD
    subgraph "NaturalLanguageSpace["User Authentication Selection"]"
        UserAuthChoice["User Env Vars / Settings"] --> DetectAuth
    end

    subgraph "CodeEntitySpace["Code Entity Space"]"
        DetectAuth["getAuthTypeFromEnv()<br/>[packages/core/src/core/contentGenerator.ts:80]()"] -->|GOOGLE_GENAI_USE_GCA| OAuthConfig["AuthType.LOGIN_WITH_GOOGLE"]
        DetectAuth -->|GEMINI_API_KEY| GeminiConfig["AuthType.USE_GEMINI"]
        DetectAuth -->|GOOGLE_GENAI_USE_VERTEXAI| VertexConfig["AuthType.USE_VERTEX_AI"]
        
        OAuthConfig --> ServerInstance["CodeAssistServer<br/>[packages/core/src/code_assist/server.ts:77]()"]
        GeminiConfig --> GenAIInstance["GoogleGenAI SDK Client"]
    end

    Sources: ["[packages/core/src/core/contentGenerator.ts:73-100](), [packages/core/src/code_assist/server.ts:77]()"]
```

Sources: `[packages/core/src/core/contentGenerator.ts:39-208]`, `[packages/core/src/code_assist/server.ts:77-87]`

---

## Model Initialization, Routing, and Local LiteRT-LM Support

The client layer integrates with model routers and availability checkers to select appropriate models, handle rate limits (429s), and route requests. For local workflows or resource-constrained environments, the client supports fallback handlers and local LiteRT-LM endpoints via custom base URLs or gateway configurations managed in `[packages/core/src/core/contentGenerator.ts:151-154]()`.

Sources: `[packages/core/src/core/client.ts:65-68]`, `[packages/core/src/core/contentGenerator.ts:151-154]`

---

# Page: Streaming and Turn Processing

# Streaming and Turn Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/ui/components/LoadingIndicator.test.tsx](packages/cli/src/ui/components/LoadingIndicator.test.tsx)
- [packages/cli/src/ui/components/LoadingIndicator.tsx](packages/cli/src/ui/components/LoadingIndicator.tsx)
- [packages/cli/src/ui/hooks/useGeminiStream.test.tsx](packages/cli/src/ui/hooks/useGeminiStream.test.tsx)
- [packages/cli/src/ui/hooks/useGeminiStream.ts](packages/cli/src/ui/hooks/useGeminiStream.ts)
- [packages/cli/src/ui/hooks/useLoadingIndicator.test.tsx](packages/cli/src/ui/hooks/useLoadingIndicator.test.tsx)
- [packages/cli/src/ui/hooks/useLoadingIndicator.ts](packages/cli/src/ui/hooks/useLoadingIndicator.ts)
- [packages/cli/src/ui/hooks/usePhraseCycler.test.tsx](packages/cli/src/ui/hooks/usePhraseCycler.test.tsx)
- [packages/cli/src/ui/hooks/usePhraseCycler.ts](packages/cli/src/ui/hooks/usePhraseCycler.ts)
- [packages/cli/src/ui/hooks/useToolScheduler.test.ts](packages/cli/src/ui/hooks/useToolScheduler.test.ts)
- [packages/cli/src/ui/hooks/useToolScheduler.ts](packages/cli/src/ui/hooks/useToolScheduler.ts)
- [packages/core/src/core/baseLlmClient.test.ts](packages/core/src/core/baseLlmClient.test.ts)
- [packages/core/src/core/baseLlmClient.ts](packages/core/src/core/baseLlmClient.ts)
- [packages/core/src/core/client.test.ts](packages/core/src/core/client.test.ts)
- [packages/core/src/core/client.ts](packages/core/src/core/client.ts)
- [packages/core/src/core/geminiChat.test.ts](packages/core/src/core/geminiChat.test.ts)
- [packages/core/src/core/geminiChat.ts](packages/core/src/core/geminiChat.ts)
- [packages/core/src/core/geminiChat_network_retry.test.ts](packages/core/src/core/geminiChat_network_retry.test.ts)
- [packages/core/src/core/turn.test.ts](packages/core/src/core/turn.test.ts)
- [packages/core/src/core/turn.ts](packages/core/src/core/turn.ts)
- [packages/core/src/services/loopDetectionService.test.ts](packages/core/src/services/loopDetectionService.test.ts)
- [packages/core/src/services/loopDetectionService.ts](packages/core/src/services/loopDetectionService.ts)
- [packages/core/src/utils/retry.test.ts](packages/core/src/utils/retry.test.ts)
- [packages/core/src/utils/retry.ts](packages/core/src/utils/retry.ts)

</details>



This page describes how streaming API responses are processed from the raw network layer up to the UI, covering the `Turn` class, the `ServerGeminiStreamEvent` type system, the `useGeminiStream` React hook, and how events drive the tool execution loop.

For the tool execution pipeline that consumes `ToolCallRequest` events, see [4.7](). For the `GeminiClient`/`GeminiChat` architecture and history management, see [4.4](). For UI state management and how `HistoryItem` objects are rendered, see [4.11]().

---

## Streaming Architecture Overview

The streaming system is composed of four layered components. Each layer transforms or enriches data from the layer below it.

Title: Streaming Layer Stack
```mermaid
graph LR
    A["useGeminiStream\n(packages/cli/src/ui/hooks/useGeminiStream.ts)"]
    B["GeminiClient\n(packages/core/src/core/client.ts)"]
    C["Turn\n(packages/core/src/core/turn.ts)"]
    D["GeminiChat\n(packages/core/src/core/geminiChat.ts)"]
    E["ContentGenerator\n(packages/core/src/core/contentGenerator.ts)"]
    F["GeminiAPI\n(@google/genai)"]

    A -- "sendMessageStream()" --> B
    B -- "processTurn()" --> C
    C -- "sendMessageStream()" --> D
    D -- "generateContentStream()" --> E
    E <--> F
    D -- "StreamEvent" --> C
    C -- "ServerGeminiStreamEvent" --> B
    B -- "ServerGeminiStreamEvent" --> A
```
Sources: [packages/core/src/core/client.ts:550-787](), [packages/core/src/core/turn.ts:253-404](), [packages/core/src/core/geminiChat.ts:288-463](), [packages/cli/src/ui/hooks/useGeminiStream.ts:213-231]()

---

## Event Type Reference

All events produced by the streaming pipeline are variants of the `ServerGeminiStreamEvent` union type, discriminated by the `GeminiEventType` enum. Both are defined in `packages/core/src/core/turn.ts`.

| `GeminiEventType` | Event Type | Payload | Description |
|---|---|---|---|
| `content` | `ServerGeminiContentEvent` | `string` | A text chunk from the model [packages/core/src/core/turn.ts:147-151]() |
| `thought` | `ServerGeminiThoughtEvent` | `ThoughtSummary` | Model thinking output (when thinking mode enabled) [packages/core/src/core/turn.ts:153-157]() |
| `tool_call_request` | `ServerGeminiToolCallRequestEvent` | `ToolCallRequestInfo` | Model requests tool execution [packages/core/src/core/turn.ts:159-162]() |
| `tool_call_response` | `ServerGeminiToolCallResponseEvent` | `ToolCallResponseInfo` | Result of a tool call [packages/core/src/core/turn.ts:164-167]() |
| `finished` | `ServerGeminiFinishedEvent` | `GeminiFinishedEventValue` | Stream ended; includes `FinishReason` and usage metadata [packages/core/src/core/turn.ts:218-221]() |
| `error` | `ServerGeminiErrorEvent` | `GeminiErrorEventValue` | API or processing error [packages/core/src/core/turn.ts:178-181]() |
| `user_cancelled` | `ServerGeminiUserCancelledEvent` | — | `AbortSignal` was fired [packages/core/src/core/turn.ts:174-176]() |
| `chat_compressed` | `ServerGeminiChatCompressedEvent` | `ChatCompressionInfo` | History was compressed to reduce token count [packages/core/src/core/turn.ts:209-212]() |
| `loop_detected` | `ServerGeminiLoopDetectedEvent` | — | `LoopDetectionService` detected repetitive behavior [packages/core/src/core/turn.ts:223-225]() |
| `retry` | `ServerGeminiRetryEvent` | — | A network retry is occurring; discard partial content [packages/core/src/core/turn.ts:76-78]() |
| `context_window_will_overflow` | `ServerGeminiContextWindowWillOverflowEvent` | token counts | Request would exceed context window [packages/core/src/core/turn.ts:98-104]() |
| `invalid_stream` | `ServerGeminiInvalidStreamEvent` | — | Malformed API response (no finish reason, empty content) [packages/core/src/core/turn.ts:106-121]() |
| `model_info` | `ServerGeminiModelInfoEvent` | `string` | The model selected for this turn [packages/core/src/core/turn.ts:123-126]() |
| `max_session_turns` | `ServerGeminiMaxSessionTurnsEvent` | — | `config.getMaxSessionTurns()` exceeded [packages/core/src/core/turn.ts:214-216]() |
| `agent_execution_stopped` | `ServerGeminiAgentExecutionStoppedEvent` | reason, message | A hook stopped the agent [packages/core/src/core/turn.ts:80-87]() |
| `agent_execution_blocked` | `ServerGeminiAgentExecutionBlockedEvent` | reason, message | A hook blocked a model call [packages/core/src/core/turn.ts:89-96]() |
| `citation` | `ServerGeminiCitationEvent` | `string` | Source citations from model response [packages/core/src/core/turn.ts:227-230]() |

Sources: [packages/core/src/core/turn.ts:55-251]()

---

## The `Turn` Class

`Turn` in [packages/core/src/core/turn.ts:254-265]() represents a single agentic loop turn within the server context. It is instantiated fresh inside `GeminiClient.processTurn()` for each call to `sendMessageStream`.

Its `run()` method is an `AsyncGenerator<ServerGeminiStreamEvent>` that:
1. Calls `GeminiChat.sendMessageStream()` to get a stream of low-level `StreamEvent` objects [packages/core/src/core/turn.ts:268-270]().
2. Translates each `StreamEvent.CHUNK` into one or more `ServerGeminiStreamEvent` items [packages/core/src/core/turn.ts:277-355]():
   - Thought parts → `GeminiEventType.Thought` [packages/core/src/core/turn.ts:290-300]()
   - Text parts → `GeminiEventType.Content` [packages/core/src/core/turn.ts:306-315]()
   - Function calls → `GeminiEventType.ToolCallRequest` (accumulated into `pendingToolCalls`) [packages/core/src/core/turn.ts:318-331]()
   - Citations → `GeminiEventType.Citation` [packages/core/src/core/turn.ts:339-347]()
   - Finish reason → `GeminiEventType.Finished` [packages/core/src/core/turn.ts:359-368]()
3. Translates `StreamEvent.RETRY` → `GeminiEventType.Retry` [packages/core/src/core/turn.ts:373-375]().
4. Handles abort signals: if `signal.aborted` is true mid-stream, yields `GeminiEventType.UserCancelled` and returns [packages/core/src/core/turn.ts:273-276]().
5. Catches `InvalidStreamError` and yields `GeminiEventType.InvalidStream` instead of re-throwing [packages/core/src/core/turn.ts:406-409]().
6. For other errors, calls `reportError()` and yields `GeminiEventType.Error` [packages/core/src/core/turn.ts:410-417]().

`Turn.pendingToolCalls` is a `ToolCallRequestInfo[]` that accumulates all function calls seen during the turn [packages/core/src/core/turn.ts:257-257](). `GeminiClient` reads this after the stream ends to decide whether to continue the agentic loop.

Sources: [packages/core/src/core/turn.ts:254-445]()

---

## `GeminiChat` — Low-Level Streaming and Retry

`GeminiChat` in [packages/core/src/core/geminiChat.ts:107-113]() manages the actual HTTP streaming call, session history, and retry logic. It produces `StreamEvent` objects (not the higher-level `ServerGeminiStreamEvent`).

### Internal `StreamEvent` types

```typescript
export enum StreamEventType {
  CHUNK = 'chunk',
  RETRY = 'retry',
  AGENT_EXECUTION_STOPPED = 'agent_execution_stopped',
  AGENT_EXECUTION_BLOCKED = 'agent_execution_blocked',
}
```
Sources: [packages/core/src/core/geminiChat.ts:73-83]()

### `sendMessageStream()` flow

[packages/core/src/core/geminiChat.ts:288-463]()

1. Waits for `sendPromise` to serialize requests [packages/core/src/core/geminiChat.ts:296-298]().
2. Records the user message in `ChatRecordingService` [packages/core/src/core/geminiChat.ts:314-316]().
3. Appends user content to `history` [packages/core/src/core/geminiChat.ts:317-318]().
4. Enters a retry loop using `retryWithBackoff()` [packages/core/src/core/geminiChat.ts:336-339]():
   - Calls `makeApiCallAndProcessStream()` → `ContentGenerator.generateContentStream()`.
   - Yields each `GenerateContentResponse` as `StreamEventType.CHUNK` [packages/core/src/core/geminiChat.ts:413-415]().
   - On `InvalidStreamError` (malformed response from models): yields `StreamEventType.RETRY` and retries [packages/core/src/core/geminiChat.ts:446-451]().
   - On retryable network errors (`isRetryableError()`): same retry path [packages/core/src/core/geminiChat.ts:452-457]().

Sources: [packages/core/src/core/geminiChat.ts:16-463](), [packages/core/src/utils/retry.ts:170-209]()

---

## `GeminiClient` — Agentic Loop Orchestration

`GeminiClient` in [packages/core/src/core/client.ts:93-129]() sits above `Turn` and `GeminiChat`. It manages the multi-turn agentic loop.

### `processTurn()` and Loop Detection

[packages/core/src/core/client.ts:550-787]()

The core of the loop handles session limits, compression, and loop detection. The `LoopDetectionService` monitors for unproductive repetitive states [packages/core/src/services/loopDetectionService.ts:133-136]().

**Loop Detection Logic**
- **Tool Call Repetition:** Threshold of 5 consecutive identical tool calls [packages/core/src/services/loopDetectionService.ts:29-29]().
- **Content Repetition:** Threshold of 10 identical content chunks [packages/core/src/services/loopDetectionService.ts:30-30]().
- **LLM Check:** After 30 turns, the system uses a diagnostic agent to analyze if the assistant is stuck [packages/core/src/services/loopDetectionService.ts:42-42]().

Sources: [packages/core/src/core/client.ts:93-925](), [packages/core/src/services/loopDetectionService.ts:29-101]()

---

## `useGeminiStream` — React Integration

`useGeminiStream` in [packages/cli/src/ui/hooks/useGeminiStream.ts:224-239]() bridges the streaming engine to the UI.

### Event Routing in `processGeminiStreamEvents`

`processGeminiStreamEvents` [packages/cli/src/ui/hooks/useGeminiStream.ts:793-1141]() iterates the `AsyncIterable<ServerGeminiStreamEvent>` from `GeminiClient.sendMessageStream()`.

| `GeminiEventType` | Handler | UI Effect |
|---|---|---|
| `content` | `handleContentEvent()` | Appends to `pendingHistoryItem` of type `gemini` [packages/cli/src/ui/hooks/useGeminiStream.ts:795-857]() |
| `thought` | `handleThoughtEvent()` | Updates `thought` ref; adds `thinking` history item [packages/cli/src/ui/hooks/useGeminiStream.ts:859-901]() |
| `tool_call_request` | (inline) | Calls `scheduleToolCalls()` on `useToolScheduler` [packages/cli/src/ui/hooks/useGeminiStream.ts:903-923]() |

Sources: [packages/cli/src/ui/hooks/useGeminiStream.ts:793-1141]()

---

## `StreamingState` Machine

`StreamingState` is computed by `calculateStreamingState()` [packages/cli/src/ui/hooks/useGeminiStream.ts:179-218]().

Title: Streaming State Machine
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Responding : "submitQuery_called"
    Responding --> WaitingForConfirmation : "tool_has_CoreToolCallStatus_AwaitingApproval"
    WaitingForConfirmation --> Responding : "user_approves_or_rejects_tool"
    Responding --> Idle : "stream_complete_all_tools_submitted_to_Gemini"
```
Sources: [packages/cli/src/ui/hooks/useGeminiStream.ts:179-218]()

---

## Retry and Backoff Logic

The system uses `retryWithBackoff` [packages/core/src/utils/retry.ts:218-221]() for handling transient failures.

| Feature | Implementation |
|---|---|
| Max Attempts | Default 10 [packages/core/src/utils/retry.ts:20-20]() |
| Backoff Strategy | Exponential with jitter [packages/core/src/utils/retry.ts:212-217]() |
| Retryable Errors | 429, 499, 5xx, and specific network codes (ECONNRESET, etc.) [packages/core/src/utils/retry.ts:170-209]() |

Sources: [packages/core/src/utils/retry.ts:1-221]()

---

## AgentSession Protocol Wrapper

For non-interactive or remote agent scenarios, the CLI supports an `AgentSession` protocol wrapper. This is used in programmatic contexts like the SDK or A2A server.

The `AgentSession` manages the agentic loop, providing a standardized protocol for tool interactions and state transitions. In the CLI, this is utilized by `nonInteractiveCli.ts` when session-based non-interactive mode is enabled.

Sources: [packages/cli/src/nonInteractiveCli.ts:72-81](), [packages/core/src/agent/agent-session.ts:28-28]()

---

## Agentic Loop with Tool Calls

Title: Agentic Loop Sequence
```mermaid
sequenceDiagram
    participant User
    participant Hook as "useGeminiStream"
    participant Client as "GeminiClient"
    participant Turn as "Turn"
    participant Chat as "GeminiChat"
    participant API as "GeminiAPI"
    participant Scheduler as "useToolScheduler"

    User->>Hook: "submitQuery_text"
    Hook->>Client: "sendMessageStream_query_signal_prompt_id"
    Client->>Turn: "new_Turn_chat_prompt_id"
    Turn->>Chat: "sendMessageStream_modelConfigKey_req"
    Chat->>API: "generateContentStream"
    API-->>Chat: "GenerateContentResponse chunks"
    Chat-->>Turn: "StreamEvent_CHUNK"
    Turn-->>Client: "ServerGeminiStreamEvent_Content"
    Client-->>Hook: "ServerGeminiStreamEvent_Content"
    Hook->>Hook: "handleContentEvent"
    API-->>Chat: "GenerateContentResponse with functionCall"
    Chat-->>Turn: "StreamEvent_CHUNK"
    Turn-->>Client: "ServerGeminiStreamEvent_ToolCallRequest"
    Client-->>Hook: "ServerGeminiStreamEvent_ToolCallRequest"
    Hook->>Scheduler: "scheduleToolCalls"
    Scheduler-->>Hook: "onComplete_completedToolCalls"
    Hook->>Client: "sendMessageStream_functionResponse_parts"
```
Sources: [packages/core/src/core/client.ts:789-925](), [packages/core/src/core/turn.ts:255-404](), [packages/cli/src/ui/hooks/useGeminiStream.ts:216-231]()

---

# Page: Tool System Architecture

# Tool System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tools/mcp-server.md](docs/tools/mcp-server.md)
- [packages/core/src/mcp/oauth-callback-iss-handling.test.ts](packages/core/src/mcp/oauth-callback-iss-handling.test.ts)
- [packages/core/src/mcp/oauth-provider.test.ts](packages/core/src/mcp/oauth-provider.test.ts)
- [packages/core/src/mcp/oauth-provider.ts](packages/core/src/mcp/oauth-provider.ts)
- [packages/core/src/mcp/oauth-utils.test.ts](packages/core/src/mcp/oauth-utils.test.ts)
- [packages/core/src/mcp/oauth-utils.ts](packages/core/src/mcp/oauth-utils.ts)
- [packages/core/src/tools/definitions/__snapshots__/coreToolsModelSnapshots.test.ts.snap](packages/core/src/tools/definitions/__snapshots__/coreToolsModelSnapshots.test.ts.snap)
- [packages/core/src/tools/definitions/base-declarations.ts](packages/core/src/tools/definitions/base-declarations.ts)
- [packages/core/src/tools/definitions/coreTools.ts](packages/core/src/tools/definitions/coreTools.ts)
- [packages/core/src/tools/definitions/coreToolsModelSnapshots.test.ts](packages/core/src/tools/definitions/coreToolsModelSnapshots.test.ts)
- [packages/core/src/tools/definitions/dynamic-declaration-helpers.ts](packages/core/src/tools/definitions/dynamic-declaration-helpers.ts)
- [packages/core/src/tools/definitions/model-family-sets/default-legacy.ts](packages/core/src/tools/definitions/model-family-sets/default-legacy.ts)
- [packages/core/src/tools/definitions/model-family-sets/gemini-3.ts](packages/core/src/tools/definitions/model-family-sets/gemini-3.ts)
- [packages/core/src/tools/definitions/resolver.test.ts](packages/core/src/tools/definitions/resolver.test.ts)
- [packages/core/src/tools/definitions/resolver.ts](packages/core/src/tools/definitions/resolver.ts)
- [packages/core/src/tools/definitions/types.ts](packages/core/src/tools/definitions/types.ts)
- [packages/core/src/tools/mcp-client-manager.test.ts](packages/core/src/tools/mcp-client-manager.test.ts)
- [packages/core/src/tools/mcp-client-manager.ts](packages/core/src/tools/mcp-client-manager.ts)
- [packages/core/src/tools/mcp-client.test.ts](packages/core/src/tools/mcp-client.test.ts)
- [packages/core/src/tools/mcp-client.ts](packages/core/src/tools/mcp-client.ts)
- [packages/core/src/tools/mcp-tool.test.ts](packages/core/src/tools/mcp-tool.test.ts)
- [packages/core/src/tools/mcp-tool.ts](packages/core/src/tools/mcp-tool.ts)
- [packages/core/src/tools/tool-registry.test.ts](packages/core/src/tools/tool-registry.test.ts)
- [packages/core/src/tools/tool-registry.ts](packages/core/src/tools/tool-registry.ts)
- [packages/core/src/utils/oauth-flow.test.ts](packages/core/src/utils/oauth-flow.test.ts)
- [packages/core/src/utils/oauth-flow.ts](packages/core/src/utils/oauth-flow.ts)

</details>



## Purpose and Scope

This page covers how tools are **defined**, **registered**, **discovered**, and **made available** to the Gemini model in the `packages/core` package. It explains the `DeclarativeTool` class hierarchy, the `ToolRegistry` as the central tool store, MCP-discovered tool wrappers (`DiscoveredMCPTool`), project command-discovered tools (`DiscoveredTool`), tool declaration sets (`CoreToolSet`), the `FunctionDeclaration` schema format sent to the API, and the `MessageBus` used for policy coordination between tool invocations and the scheduler.

For how tools are executed step-by-step — including confirmation flow, policy checks, and result reporting — see [Tool Execution Pipeline](4.7). For the policy engine and `ApprovalMode` variants, see [Security and Approval System](5.5). For MCP server lifecycle management details, see [MCP Server Management](5.3).

Sources: [packages/core/src/tools/tools.ts:38-597](), [packages/core/src/tools/tool-registry.ts:1-500](), [packages/core/src/tools/mcp-client.ts:147-174]()

---

## Core Abstractions

All tool-related types are defined in `packages/core/src/tools/tools.ts`.

### The Builder / Invocation Split

The tool system separates two concerns:

- **Tool definition** (implements `ToolBuilder`) — long-lived; holds name, schema, validation logic, and can produce invocations [packages/core/src/tools/tools.ts:355-395]().
- **Tool invocation** (implements `ToolInvocation`) — short-lived; represents one specific validated call with its arguments, and executes it [packages/core/src/tools/tools.ts:47-111]().

The registry holds definitions. The scheduler creates invocations on demand for each model-requested tool call via the `build()` method [packages/core/src/tools/tools.ts:503-507]().

### Key Types

| Type / Class | Role |
|---|---|
| `ToolBuilder<TParams, TResult>` | Interface: schema, `build(params)` [packages/core/src/tools/tools.ts:355-395]() |
| `DeclarativeTool<TParams, TResult>` | Abstract base implementing `ToolBuilder`; adds `buildAndExecute` [packages/core/src/tools/tools.ts:401-491]() |
| `BaseDeclarativeTool<TParams, TResult>` | Extends `DeclarativeTool`; implements `build()` with JSON schema + custom validation [packages/core/src/tools/tools.ts:497-537]() |
| `ToolInvocation<TParams, TResult>` | Interface: `params`, `execute()`, `shouldConfirmExecute()`, `getDescription()` [packages/core/src/tools/tools.ts:45-111]() |
| `BaseToolInvocation<TParams, TResult>` | Abstract base for invocations; handles `MessageBus` policy requests [packages/core/src/tools/tools.ts:161-253]() |
| `ToolResult` | Execution return value: `llmContent`, `returnDisplay`, optional `error` [packages/core/src/tools/tools.ts:560-597]() |
| `AnyDeclarativeTool` | `DeclarativeTool<object, ToolResult>` — type-erased tool reference [packages/core/src/tools/tools.ts:493-495]() |
| `AnyToolInvocation` | `ToolInvocation<object, ToolResult>` — type-erased invocation reference [packages/core/src/tools/tools.ts:348-350]() |
| `Kind` | Enum categorizing tools (Edit, ReadFile, RunCommand, etc.) [packages/core/src/tools/tools.ts:372-386]() |

Sources: [packages/core/src/tools/tools.ts:38-597]()

---

### Class Hierarchy and Code Entity Mapping

The following diagram bridges natural language tool concepts to their exact code entities within `packages/core/src/tools/`.

Title: "Tool System Class Hierarchy and Code Entity Map"
```mermaid
classDiagram
    direction TD

    class ToolBuilder["ToolBuilder (tools.ts)"] {
        <<interface>>
        +string name
        +string displayName
        +Kind kind
        +FunctionDeclaration schema
        +boolean isReadOnly
        +getSchema(modelId) FunctionDeclaration
        +build(params) ToolInvocation
    }

    class ToolInvocation["ToolInvocation (tools.ts)"] {
        <<interface>>
        +TParams params
        +execute(options) Promise
        +shouldConfirmExecute(signal, forcedDecision) Promise
        +getDescription() string
    }

    class DeclarativeTool["DeclarativeTool (tools.ts)"] {
        <<abstract>>
        +MessageBus messageBus
        +unknown parameterSchema
        +buildAndExecute(params, options) Promise
    }

    class BaseDeclarativeTool["BaseDeclarativeTool (tools.ts)"] {
        <<abstract>>
        +build(params) ToolInvocation
        +validateToolParams(params) string|null
        #createInvocation(params, messageBus) ToolInvocation
    }

    class BaseToolInvocation["BaseToolInvocation (tools.ts)"] {
        <<abstract>>
        #MessageBus messageBus
        +shouldConfirmExecute(signal, forcedDecision) Promise
        #getConfirmationDetails(signal) Promise
    }

    class DiscoveredTool["DiscoveredTool (tool-registry.ts)"] {
        +string originalName
        #createInvocation() ToolInvocation
    }

    class DiscoveredMCPTool["DiscoveredMCPTool (mcp-tool.ts)"] {
        +string serverName
        +string serverToolName
        +boolean trust
    }

    ToolBuilder <|.. DeclarativeTool
    DeclarativeTool <|-- BaseDeclarativeTool
    BaseDeclarativeTool <|-- DiscoveredTool
    BaseDeclarativeTool <|-- DiscoveredMCPTool
    ToolInvocation <|.. BaseToolInvocation
```

Sources: [packages/core/src/tools/tools.ts:355-537](), [packages/core/src/tools/tool-registry.ts:168-227](), [packages/core/src/tools/mcp-tool.ts:154-340]()

---

### The `Kind` Enum

Each tool is assigned a `Kind` at construction. The abstract `DeclarativeTool.isReadOnly` getter checks the kind against an internal `READ_ONLY_KINDS` array [packages/core/src/tools/tools.ts:430-435]().

| `Kind` Value | Typical Tool | Read-Only |
|---|---|---|
| `Kind.ReadFile` | `ReadFileTool` | Yes |
| `Kind.WebFetch` | `WebFetchTool` | Yes |
| `Kind.Edit` | `EditTool` | No |
| `Kind.WriteFile` | `WriteFileTool` | No |
| `Kind.RunCommand` | `ShellTool` | No |
| `Kind.Other` | `DiscoveredTool`, `DiscoveredMCPTool` | Varies |

Sources: [packages/core/src/tools/tools.ts:372-386](), [packages/core/src/tools/tools.ts:430-435]()

---

## Tool Declaration Sets and Schemas

Tools are organized into model-specific sets (`CoreToolSet`) to optimize schemas and descriptions for different model families (e.g., legacy models vs. modern Gemini 3 models).

- **Default Legacy Set**: Defined in `packages/core/src/tools/definitions/model-family-sets/default-legacy.ts` [packages/core/src/tools/definitions/model-family-sets/default-legacy.ts:83-190]().
- **Gemini 3 Set**: Defined in `packages/core/src/tools/definitions/model-family-sets/gemini-3.ts`, providing tailored descriptions and constraints for newer reasoning models [packages/core/src/tools/definitions/model-family-sets/gemini-3.ts:92-185]().

Every tool exposes a `FunctionDeclaration` (from `@google/genai`) via `getSchema()` [packages/core/src/tools/tools.ts:381-392](). `DeclarativeTool.getSchema()` returns:
- `name`: The LLM-facing tool name.
- `description`: Detailed operational instructions.
- `parameters`: JSON schema for argument validation [packages/core/src/tools/tools.ts:441-451]().

Sources: [packages/core/src/tools/tools.ts:381-451](), [packages/core/src/tools/definitions/model-family-sets/default-legacy.ts:1-190](), [packages/core/src/tools/definitions/model-family-sets/gemini-3.ts:1-185]()

---

## ToolRegistry

`ToolRegistry` in `packages/core/src/tools/tool-registry.ts` is the central store for all active tools in a session.

### Structure

```
ToolRegistry
├── allKnownTools: Map<string, AnyDeclarativeTool>   ← keyed by LLM-facing tool name
├── config: Config
└── messageBus: MessageBus
```
[packages/core/src/tools/tool-registry.ts:231-237]()

### Key Methods

| Method | Description |
|---|---|
| `registerTool(tool)` | Adds a tool; handles name qualification and alias mappings [packages/core/src/tools/tool-registry.ts:258-283]() |
| `unregisterTool(name)` | Removes a tool by its unique name [packages/core/src/tools/tool-registry.ts:285-288]() |
| `getTool(name)` | Looks up a tool, resolving legacy name aliases [packages/core/src/tools/tool-registry.ts:316-335]() |
| `getFunctionDeclarations()` | Returns all active tool schemas as `FunctionDeclaration[]` [packages/core/src/tools/tool-registry.ts:413-437]() |
| `discoverAllTools()` | Re-runs command-based discovery (`toolDiscoveryCommand`) [packages/core/src/tools/tool-registry.ts:456-498]() |

Sources: [packages/core/src/tools/tool-registry.ts:231-500]()

---

## Tool Discovery from Multiple Sources

Tools are dynamically loaded and discovered from multiple decoupled sources during application bootstrap and runtime execution.

### Multi-Source Discovery Pipeline

Title: "Multi-Source Tool Discovery Architecture"
```mermaid
flowchart TD
    Config["Config (settings.json)"] --> CoreSet["Core Tool Sets\n(default-legacy.ts / gemini-3.ts)"]
    Config --> DiscoveryCmd["Project Discovery Command\n(toolDiscoveryCommand)"]
    Config --> McpServers["MCP Server Config\n(mcpServers)"]

    CoreSet --> ToolRegistry["ToolRegistry\n(tool-registry.ts)"]
    
    DiscoveryCmd --> DiscoveredTool["DiscoveredTool\n(DiscoveredToolInvocation)"]
    DiscoveredTool --> ToolRegistry

    McpServers --> McpClientManager["McpClientManager\n(mcp-client-manager.ts)"]
    McpClientManager --> McpClient["McpClient\n(mcp-client.ts)"]
    McpClient --> DiscoveredMCPTool["DiscoveredMCPTool\n(DiscoveredMCPToolInvocation)"]
    DiscoveredMCPTool --> ToolRegistry
```

Sources: [packages/core/src/tools/tool-registry.ts:168-227](), [packages/core/src/tools/mcp-client.ts:147-174](), [packages/core/src/tools/mcp-client-manager.ts:37-97]()

### Source Categories

1. **Built-in Core Tools**: Hardcoded core sets loaded via model family definitions (`CoreToolSet`) [packages/core/src/tools/definitions/model-family-sets/gemini-3.ts:92-185]()
2. **Project-Local Discovered Tools**: Discovered via shell commands (`toolDiscoveryCommand`), parsed as JSON, and wrapped in `DiscoveredTool` classes [packages/core/src/tools/tool-registry.ts:168-227]()
3. **MCP Server Tools**: Discovered via MCP connections managed by `McpClientManager` and `McpClient`, yielding `DiscoveredMCPTool` instances prefixed with `mcp_` [packages/core/src/tools/mcp-client.ts:147-174](), [packages/core/src/tools/mcp-tool.ts:37-45]()

Sources: [packages/core/src/tools/tool-registry.ts:168-227](), [packages/core/src/tools/mcp-client.ts:147-174](), [packages/core/src/tools/mcp-tool.ts:37-45]()

---

## MessageBus and Policy Coordination

The `MessageBus` (located in `packages/core/src/confirmation-bus/message-bus.ts`) provides a typed publish-subscribe mechanism for tool execution coordination [packages/core/src/confirmation-bus/message-bus.ts:1-50]().

### Confirmation Handshake

Title: "Tool Policy Confirmation Sequence"
```mermaid
sequenceDiagram
    participant Scheduler as "CoreToolScheduler"
    participant Invocation as "BaseToolInvocation"
    participant Bus as "MessageBus"
    participant UI as "AppContainer"

    Scheduler->>Invocation: "shouldConfirmExecute(signal, forcedDecision)"
    Invocation->>Bus: "publish(TOOL_CONFIRMATION_REQUEST)"
    Bus->>Scheduler: "notify shared handler"
    Scheduler->>Bus: "publish(TOOL_CONFIRMATION_RESPONSE, outcome=Proceed)"
    Bus->>Invocation: "notify response handler"
    Invocation-->>Scheduler: "ToolCallConfirmationDetails | false"
    Scheduler->>UI: "broadcast state update"
```

Sources: [packages/core/src/tools/tools.ts:187-253]()

---

# Page: Tool Execution Pipeline

# Tool Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/ui/components/EditorSettingsDialog.tsx](packages/cli/src/ui/components/EditorSettingsDialog.tsx)
- [packages/cli/src/ui/components/ToolConfirmationQueue.test.tsx](packages/cli/src/ui/components/ToolConfirmationQueue.test.tsx)
- [packages/cli/src/ui/components/ToolConfirmationQueue.tsx](packages/cli/src/ui/components/ToolConfirmationQueue.tsx)
- [packages/cli/src/ui/components/__snapshots__/ToolConfirmationQueue.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/ToolConfirmationQueue.test.tsx.snap)
- [packages/cli/src/ui/components/messages/ToolConfirmationMessage.test.tsx](packages/cli/src/ui/components/messages/ToolConfirmationMessage.test.tsx)
- [packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx](packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx)
- [packages/cli/src/ui/components/messages/__snapshots__/ToolConfirmationMessage.test.tsx.snap](packages/cli/src/ui/components/messages/__snapshots__/ToolConfirmationMessage.test.tsx.snap)
- [packages/cli/src/ui/hooks/useAgentStream.test.tsx](packages/cli/src/ui/hooks/useAgentStream.test.tsx)
- [packages/cli/src/ui/hooks/useAgentStream.ts](packages/cli/src/ui/hooks/useAgentStream.ts)
- [packages/cli/src/ui/hooks/useKeypress.ts](packages/cli/src/ui/hooks/useKeypress.ts)
- [packages/cli/src/ui/hooks/useShellInactivityStatus.ts](packages/cli/src/ui/hooks/useShellInactivityStatus.ts)
- [packages/cli/src/ui/hooks/useTurnActivityMonitor.test.ts](packages/cli/src/ui/hooks/useTurnActivityMonitor.test.ts)
- [packages/cli/src/ui/hooks/useTurnActivityMonitor.ts](packages/cli/src/ui/hooks/useTurnActivityMonitor.ts)
- [packages/core/src/agents/memory-leak-regression.test.ts](packages/core/src/agents/memory-leak-regression.test.ts)
- [packages/core/src/context/chatCompressionService.test.ts](packages/core/src/context/chatCompressionService.test.ts)
- [packages/core/src/context/chatCompressionService.ts](packages/core/src/context/chatCompressionService.ts)
- [packages/core/src/context/toolOutputMaskingService.test.ts](packages/core/src/context/toolOutputMaskingService.test.ts)
- [packages/core/src/context/toolOutputMaskingService.ts](packages/core/src/context/toolOutputMaskingService.ts)
- [packages/core/src/scheduler/confirmation.test.ts](packages/core/src/scheduler/confirmation.test.ts)
- [packages/core/src/scheduler/confirmation.ts](packages/core/src/scheduler/confirmation.ts)
- [packages/core/src/scheduler/policy.test.ts](packages/core/src/scheduler/policy.test.ts)
- [packages/core/src/scheduler/policy.ts](packages/core/src/scheduler/policy.ts)
- [packages/core/src/scheduler/scheduler.test.ts](packages/core/src/scheduler/scheduler.test.ts)
- [packages/core/src/scheduler/scheduler.ts](packages/core/src/scheduler/scheduler.ts)
- [packages/core/src/scheduler/scheduler_parallel.test.ts](packages/core/src/scheduler/scheduler_parallel.test.ts)
- [packages/core/src/scheduler/state-manager.test.ts](packages/core/src/scheduler/state-manager.test.ts)
- [packages/core/src/scheduler/state-manager.ts](packages/core/src/scheduler/state-manager.ts)
- [packages/core/src/scheduler/tool-executor.test.ts](packages/core/src/scheduler/tool-executor.test.ts)
- [packages/core/src/scheduler/tool-executor.ts](packages/core/src/scheduler/tool-executor.ts)
- [packages/core/src/scheduler/types.ts](packages/core/src/scheduler/types.ts)
- [packages/core/src/utils/constants.ts](packages/core/src/utils/constants.ts)
- [packages/core/src/utils/untrustedContextTracker.test.ts](packages/core/src/utils/untrustedContextTracker.test.ts)
- [packages/core/src/utils/untrustedContextTracker.ts](packages/core/src/utils/untrustedContextTracker.ts)

</details>



## Purpose and Scope

This document describes the **Tool Execution Pipeline**, which manages the complete lifecycle of tool calls from scheduling through execution to completion reporting. The pipeline is implemented primarily by the `Scheduler` class (`[packages/core/src/scheduler/scheduler.ts:139-180]()`) and orchestrates validation, policy checking, user confirmation, execution, and result handling.

The pipeline ensures that tool calls requested by the Gemini model (or initiated by the client) are executed safely, respecting security policies and providing live feedback to the user via the `MessageBus`.

Sources: [packages/core/src/scheduler/scheduler.ts:99-112](), [packages/core/src/scheduler/types.ts:1-27]()

---

## Tool Call Lifecycle

Tool calls progress through a well-defined state machine. Each state represents a distinct phase in the execution pipeline, from initial receipt to final result.

### Tool Call State Machine

```mermaid
stateDiagram-v2
    [*] --> Validating: "schedule() called"
    
    Validating --> Error: "Validation fails"
    Validating --> PolicyCheck: "Validation succeeds"
    
    PolicyCheck --> Error: "Policy DENY"
    PolicyCheck --> Scheduled: "Policy ALLOW"
    PolicyCheck --> AwaitingApproval: "Policy ASK_USER"
    
    AwaitingApproval --> Scheduled: "User confirms"
    AwaitingApproval --> Cancelled: "User cancels"
    AwaitingApproval --> AwaitingApproval: "User modifies"
    
    Scheduled --> Executing: "Ready to execute"
    
    Executing --> Success: "Execution succeeds"
    Executing --> Error: "Execution fails"
    Executing --> Cancelled: "User cancels"
    
    Success --> [*]: "Result reported"
    Error --> [*]: "Error reported"
    Cancelled --> [*]: "Cancellation reported"
```

Sources: [packages/core/src/scheduler/types.ts:25-27](), [packages/core/src/scheduler/state-manager.ts:145-153]()

### CoreToolCallStatus Enum

The state machine is implemented using the `CoreToolCallStatus` enum. The scheduler maintains tool calls in one of these states:

| Status | Description | Terminal |
|--------|-------------|----------|
| `Validating` | Initial state - validating parameters and checking policy | No |
| `Scheduled` | Policy approved - ready for execution | No |
| `AwaitingApproval` | Policy requires user confirmation (`ASK_USER`) | No |
| `Executing` | Tool is actively running | No |
| `Success` | Tool completed successfully | Yes |
| `Error` | Tool failed with error | Yes |
| `Cancelled` | User cancelled the operation | Yes |

Sources: [packages/core/src/scheduler/types.ts:25-27](), [packages/core/src/scheduler/state-manager.ts:145-153]()

---

## Scheduler Architecture

The `Scheduler` (`[packages/core/src/scheduler/scheduler.ts:139-180]`) is the central orchestrator. It delegates specific responsibilities to specialized sub-components and tracks state using a dedicated manager.

### System Entity Map

This diagram bridges the conceptual pipeline to the specific classes and files implementing the logic.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Schedule["Schedule Request"]
        Policy["Security Policy"]
        Execute["Tool Execution"]
        State["State Tracking"]
        UI["UI Feedback Loop"]
    end

    subgraph "Code_Entity_Space"
        SchedulerClass["Scheduler<br/>(packages/core/src/scheduler/scheduler.ts)"]
        ExecutorClass["ToolExecutor<br/>(packages/core/src/scheduler/tool-executor.ts)"]
        PolicyModule["policy.ts<br/>(checkPolicy/updatePolicy)"]
        StateManager["SchedulerStateManager<br/>(packages/core/src/scheduler/state-manager.ts)"]
        Modifier["ToolModificationHandler<br/>(packages/core/src/scheduler/tool-modifier.ts)"]
        ConfirmationUI["ToolConfirmationMessage<br/>(packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx)"]
    end

    Schedule --> SchedulerClass
    Policy --> PolicyModule
    Execute --> ExecutorClass
    State --> StateManager
    UI --> ConfirmationUI

    SchedulerClass --> StateManager
    SchedulerClass --> ExecutorClass
    SchedulerClass --> Modifier
    SchedulerClass -.-> PolicyModule
    StateManager -- "TOOL_CALLS_UPDATE" --> ConfirmationUI
```

Sources: [packages/core/src/scheduler/scheduler.ts:99-138](), [packages/core/src/scheduler/state-manager.ts:47-56](), [packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx:63-74]()

### Key Components

- **`Scheduler`**: The main entry point that manages the `requestQueue` and coordinates the batch lifecycle (`[packages/core/src/scheduler/scheduler.ts:139-180]()`).
- **`SchedulerStateManager`**: Manages the internal `activeCalls` map and the `queue`. It publishes state changes to the `MessageBus` via `TOOL_CALLS_UPDATE` events (`[packages/core/src/scheduler/state-manager.ts:47-56]()`).
- **`ToolExecutor`**: Handles the actual invocation of the tool's execution logic, including telemetry, output distillation, and hook triggering (`[packages/core/src/scheduler/tool-executor.ts:59-60]()`).
- **`ToolModificationHandler`**: Manages user-initiated modifications to tool arguments during the `AwaitingApproval` phase (`[packages/core/src/scheduler/scheduler.ts:175-175]()`).
- **`ToolConfirmationMessage`**: A React component that renders the confirmation UI, including diffs and security warnings for deceptive URLs (`[packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx:63-74]()`).

Sources: [packages/core/src/scheduler/scheduler.ts:139-180](), [packages/core/src/scheduler/state-manager.ts:47-56](), [packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx:157-177]()

---

## Sequential Execution Model

The pipeline enforces **sequential execution** within a batch. While the model may request multiple tools at once, the scheduler processes them one by one to allow for user intervention and predictable side effects.

### Sequential Flow Logic

```mermaid
sequenceDiagram
    participant S as "Scheduler"
    participant SM as "SchedulerStateManager"
    participant E as "ToolExecutor"
    participant UI as "ToolConfirmationMessage"

    S->>SM: enqueue(requests)
    loop "While Queue Not Empty"
        S->>SM: dequeue() -> activeCall
        SM-->>UI: "MessageBus: TOOL_CALLS_UPDATE"
        S->>S: "_processCall(activeCall)"
        Note over S: "Validation & Policy Check"
        S->>E: execute(activeCall)
        E-->>S: "completedCall"
        S->>SM: finalizeCall(callId)
        SM-->>UI: "MessageBus: TOOL_CALLS_UPDATE"
    end
    S->>S: "finalizeBatch()"
```

Sources: [packages/core/src/scheduler/scheduler.ts:139-180](), [packages/core/src/scheduler/tool-executor.ts:66-192]()

1. **Queueing**: Requests are added to the queue via the state manager (`[packages/core/src/scheduler/state-manager.ts:70-73]()`).
2. **Processing**: The scheduler pulls the next call. It validates the tool exists and checks the `PolicyEngine` (`[packages/core/src/scheduler/scheduler.ts:139-180]()`).
3. **Execution**: If approved, the `ToolExecutor` runs the tool. It supports MCP progress updates which are handled via `CoreEvent.McpProgress` (`[packages/core/src/scheduler/scheduler.ts:187-201]()`).
4. **Finalization**: Once a tool reaches a terminal state (`Success`, `Error`, `Cancelled`), it is moved to the completed batch and reported via terminal handlers (`[packages/core/src/scheduler/state-manager.ts:155-166]()`).

Sources: [packages/core/src/scheduler/scheduler.ts:139-180](), [packages/core/src/scheduler/tool-executor.ts:66-192]()

---

## Policy and Confirmation

Before a tool runs, it must pass through the `checkPolicy` utility, which interacts with the `PolicyEngine`.

### Decision Handling

- **`ALLOW`**: The tool transitions to `Scheduled` and proceeds to execution (`[packages/core/src/scheduler/policy.ts:46-72]()`).
- **`DENY`**: The tool transitions to `Error` with a denial error (`[packages/core/src/scheduler/policy.ts:156-176]()`).
- **`ASK_USER`**: The scheduler transitions the call to `AwaitingApproval` and publishes a confirmation request (`[packages/core/src/scheduler/scheduler.ts:139-180]()`).

Sources: [packages/core/src/scheduler/policy.ts:46-176](), [packages/core/src/scheduler/scheduler.ts:139-180]()

### Confirmation UI and Security
The `ToolConfirmationMessage` component provides the interface for user approval:
1. **Security Warnings**: Detects deceptive URLs (e.g., Punycode/homograph attacks) in tool arguments or descriptions using `getDeceptiveUrlDetails` (`[packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx:102-121]()`).
2. **Policy Updates**: If the user selects permanent approval, policy update utilities are invoked to persist the decision (`[packages/core/src/scheduler/policy.ts:16-16]()`).
3. **Argument Modification**: Users can modify tool arguments via an external editor or direct input before proceeding, managed by `ToolModificationHandler` (`[packages/core/src/scheduler/scheduler.ts:14-15]`).

Sources: [packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx:102-160](), [packages/core/src/scheduler/policy.ts:16-16]()

### Ask User Tool
The `AskUserTool` is a specialized declarative tool that allows the AI to explicitly request information or choices from the user through a structured dialog. It uses confirmation request payloads with `type: 'ask_user'` to render interactive UI elements like choice lists or text inputs (`[packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx:162-165]()`).

Sources: [packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx:162-165](), [packages/core/src/scheduler/types.ts:25-27]()

---

## Execution and Hooks

Actual execution is managed by the `ToolExecutor`, which wraps the call in hook execution handlers (`[packages/core/src/scheduler/tool-executor.ts:119-134]()`).

1. **`BeforeTool` Hook**: Evaluated before the tool runs to modify tool input parameters or block execution (`[packages/core/src/scheduler/scheduler.ts:13-13]()`).
2. **Invocation**: Executes the tool invocation with hooks enabled and sets up PID tracking for shell commands (`[packages/core/src/scheduler/tool-executor.ts:107-134]()`).
3. **`AfterTool` Hook**: Executed to allow for post-processing of results (`[packages/core/src/scheduler/tool-executor.ts:119-134]()`).

Sources: [packages/core/src/scheduler/tool-executor.ts:107-134](), [packages/core/src/scheduler/scheduler.ts:13-13]()

### Output Distillation and Correction
For tools that produce large outputs, the `ToolExecutor` uses distillation services to summarize or truncate output to fit within context window constraints (`[packages/core/src/scheduler/tool-executor.ts:23-28]()`).

Sources: [packages/core/src/scheduler/tool-executor.ts:23-28]()

---

## Multi-Scheduler and Sub-agents

The system supports nested execution through multiple `Scheduler` instances.

- **`ROOT_SCHEDULER_ID`**: The primary scheduler for the main conversation (`[packages/core/src/scheduler/types.ts:81-81]()`).
- **Sub-agents**: When a sub-agent is spawned, it gets its own `Scheduler` instance, tracking execution hierarchy via `parentCallId` (`[packages/core/src/scheduler/scheduler.ts:67-68]()`).
- **Tail Calls**: A tool can return tail requests, causing the scheduler to replace the active call with a new one in the queue (`[packages/core/src/scheduler/state-manager.ts:204-210]()`).

Sources: [packages/core/src/scheduler/scheduler.ts:67-68](), [packages/core/src/scheduler/state-manager.ts:204-210]()

---

# Page: UI State Management

# UI State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/themes.md](docs/cli/themes.md)
- [packages/cli/src/config/footerItems.test.ts](packages/cli/src/config/footerItems.test.ts)
- [packages/cli/src/config/footerItems.ts](packages/cli/src/config/footerItems.ts)
- [packages/cli/src/test-utils/render.tsx](packages/cli/src/test-utils/render.tsx)
- [packages/cli/src/ui/AppContainer.test.tsx](packages/cli/src/ui/AppContainer.test.tsx)
- [packages/cli/src/ui/AppContainer.tsx](packages/cli/src/ui/AppContainer.tsx)
- [packages/cli/src/ui/colors.ts](packages/cli/src/ui/colors.ts)
- [packages/cli/src/ui/components/AsciiArt.ts](packages/cli/src/ui/components/AsciiArt.ts)
- [packages/cli/src/ui/components/Composer.test.tsx](packages/cli/src/ui/components/Composer.test.tsx)
- [packages/cli/src/ui/components/Composer.tsx](packages/cli/src/ui/components/Composer.tsx)
- [packages/cli/src/ui/components/ContextUsageDisplay.tsx](packages/cli/src/ui/components/ContextUsageDisplay.tsx)
- [packages/cli/src/ui/components/DialogManager.tsx](packages/cli/src/ui/components/DialogManager.tsx)
- [packages/cli/src/ui/components/Footer.test.tsx](packages/cli/src/ui/components/Footer.test.tsx)
- [packages/cli/src/ui/components/Footer.tsx](packages/cli/src/ui/components/Footer.tsx)
- [packages/cli/src/ui/components/FooterConfigDialog.test.tsx](packages/cli/src/ui/components/FooterConfigDialog.test.tsx)
- [packages/cli/src/ui/components/FooterConfigDialog.tsx](packages/cli/src/ui/components/FooterConfigDialog.tsx)
- [packages/cli/src/ui/components/Header.test.tsx](packages/cli/src/ui/components/Header.test.tsx)
- [packages/cli/src/ui/components/Header.tsx](packages/cli/src/ui/components/Header.tsx)
- [packages/cli/src/ui/components/MainContent.test.tsx](packages/cli/src/ui/components/MainContent.test.tsx)
- [packages/cli/src/ui/components/MainContent.tsx](packages/cli/src/ui/components/MainContent.tsx)
- [packages/cli/src/ui/components/ProQuotaDialog.test.tsx](packages/cli/src/ui/components/ProQuotaDialog.test.tsx)
- [packages/cli/src/ui/components/ProQuotaDialog.tsx](packages/cli/src/ui/components/ProQuotaDialog.tsx)
- [packages/cli/src/ui/components/ThemeDialog.test.tsx](packages/cli/src/ui/components/ThemeDialog.test.tsx)
- [packages/cli/src/ui/components/ThemeDialog.tsx](packages/cli/src/ui/components/ThemeDialog.tsx)
- [packages/cli/src/ui/components/ThemedGradient.tsx](packages/cli/src/ui/components/ThemedGradient.tsx)
- [packages/cli/src/ui/components/Tips.tsx](packages/cli/src/ui/components/Tips.tsx)
- [packages/cli/src/ui/components/__snapshots__/Footer.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/Footer.test.tsx.snap)
- [packages/cli/src/ui/components/__snapshots__/FooterConfigDialog--FooterConfigDialog-highlights-the-active-item-in-the-preview.snap.svg](packages/cli/src/ui/components/__snapshots__/FooterConfigDialog--FooterConfigDialog-highlights-the-active-item-in-the-preview.snap.svg)
- [packages/cli/src/ui/components/__snapshots__/FooterConfigDialog--FooterConfigDialog-renders-correctly-with-default-settings.snap.svg](packages/cli/src/ui/components/__snapshots__/FooterConfigDialog--FooterConfigDialog-renders-correctly-with-default-settings.snap.svg)
- [packages/cli/src/ui/components/__snapshots__/FooterConfigDialog--FooterConfigDialog-updates-the-preview-when-Show-footer-labels-is-toggled-off.snap.svg](packages/cli/src/ui/components/__snapshots__/FooterConfigDialog--FooterConfigDialog-updates-the-preview-when-Show-footer-labels-is-toggled-off.snap.svg)
- [packages/cli/src/ui/components/__snapshots__/FooterConfigDialog.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/FooterConfigDialog.test.tsx.snap)
- [packages/cli/src/ui/components/__snapshots__/MainContent.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/MainContent.test.tsx.snap)
- [packages/cli/src/ui/components/__snapshots__/ThemeDialog.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/ThemeDialog.test.tsx.snap)
- [packages/cli/src/ui/components/messages/ErrorMessage.tsx](packages/cli/src/ui/components/messages/ErrorMessage.tsx)
- [packages/cli/src/ui/components/shared/RadioButtonSelect.test.tsx](packages/cli/src/ui/components/shared/RadioButtonSelect.test.tsx)
- [packages/cli/src/ui/components/shared/RadioButtonSelect.tsx](packages/cli/src/ui/components/shared/RadioButtonSelect.tsx)
- [packages/cli/src/ui/components/shared/ScopeSelector.tsx](packages/cli/src/ui/components/shared/ScopeSelector.tsx)
- [packages/cli/src/ui/contexts/UIActionsContext.tsx](packages/cli/src/ui/contexts/UIActionsContext.tsx)
- [packages/cli/src/ui/contexts/UIStateContext.tsx](packages/cli/src/ui/contexts/UIStateContext.tsx)
- [packages/cli/src/ui/hooks/useAnimatedScrollbar.test.tsx](packages/cli/src/ui/hooks/useAnimatedScrollbar.test.tsx)
- [packages/cli/src/ui/hooks/useAnimatedScrollbar.ts](packages/cli/src/ui/hooks/useAnimatedScrollbar.ts)
- [packages/cli/src/ui/hooks/useStaticHistoryStartIndex.test.ts](packages/cli/src/ui/hooks/useStaticHistoryStartIndex.test.ts)
- [packages/cli/src/ui/hooks/useStaticHistoryStartIndex.ts](packages/cli/src/ui/hooks/useStaticHistoryStartIndex.ts)
- [packages/cli/src/ui/hooks/useThemeCommand.ts](packages/cli/src/ui/hooks/useThemeCommand.ts)
- [packages/cli/src/ui/layouts/DefaultAppLayout.test.tsx](packages/cli/src/ui/layouts/DefaultAppLayout.test.tsx)
- [packages/cli/src/ui/layouts/DefaultAppLayout.tsx](packages/cli/src/ui/layouts/DefaultAppLayout.tsx)
- [packages/cli/src/ui/layouts/ScreenReaderAppLayout.tsx](packages/cli/src/ui/layouts/ScreenReaderAppLayout.tsx)
- [packages/cli/src/ui/themes/builtin/dark/github-dark-colorblind.ts](packages/cli/src/ui/themes/builtin/dark/github-dark-colorblind.ts)
- [packages/cli/src/ui/themes/builtin/light/github-light-colorblind.ts](packages/cli/src/ui/themes/builtin/light/github-light-colorblind.ts)
- [packages/cli/src/ui/themes/semantic-tokens.ts](packages/cli/src/ui/themes/semantic-tokens.ts)
- [packages/cli/src/ui/themes/theme-manager.test.ts](packages/cli/src/ui/themes/theme-manager.test.ts)
- [packages/cli/src/ui/themes/theme-manager.ts](packages/cli/src/ui/themes/theme-manager.ts)
- [packages/cli/src/ui/themes/theme.test.ts](packages/cli/src/ui/themes/theme.test.ts)
- [packages/cli/src/ui/themes/theme.ts](packages/cli/src/ui/themes/theme.ts)
- [packages/cli/src/ui/utils/__snapshots__/terminalSetup.test.ts.snap](packages/cli/src/ui/utils/__snapshots__/terminalSetup.test.ts.snap)
- [packages/cli/src/ui/utils/terminalSetup.test.ts](packages/cli/src/ui/utils/terminalSetup.test.ts)
- [packages/cli/src/ui/utils/terminalSetup.ts](packages/cli/src/ui/utils/terminalSetup.ts)
- [packages/cli/src/utils/math.ts](packages/cli/src/utils/math.ts)
- [packages/cli/src/utils/persistentState.test.ts](packages/cli/src/utils/persistentState.test.ts)
- [packages/cli/src/utils/persistentState.ts](packages/cli/src/utils/persistentState.ts)
- [packages/cli/src/utils/persistentStateRecovery.test.ts](packages/cli/src/utils/persistentStateRecovery.test.ts)

</details>



## Purpose and Scope

This page documents the React-based state management architecture used in the Gemini CLI's interactive terminal user interface. It details the context provider hierarchy, state object structure (`UIState`), action dispatchers (`UIActions`), hook ecosystems, layouts, themes, and how the `AppContainer` component orchestrates state updates across Ink-rendered components.

For related subsystems, see [Configuration System](4.2) and [Settings Management](4.3) for configuration loading, [Tool Execution Pipeline](4.7) for tool management, and [History and Message Display](4.11) for conversation rendering.

Sources: `[packages/cli/src/ui/AppContainer.tsx:1-176]()`, `[packages/cli/src/ui/contexts/UIStateContext.tsx:1-206]()`

## State Architecture

### React Context System

The Gemini CLI uses React's Context API to decouple state readers from state writers, minimizing re-renders across the component tree. State is split into distinct providers for UI data, mutations, configuration, and environment contexts.

| Context | Purpose | Code Symbol / Type |
| :--- | :--- | :--- |
| `UIStateContext` | Primary read-only application state (~200 properties) | `UIState` `[packages/cli/src/ui/contexts/UIStateContext.tsx:94-206]()` |
| `UIActionsContext` | Mutation methods and event handlers | `UIActions` `[packages/cli/src/ui/contexts/UIActionsContext.tsx:28]()` |
| `ConfigContext` | Service locator for core configuration and execution | `Config` `[packages/cli/src/ui/AppContainer.tsx:33]()` |
| `SettingsContext` | Hierarchical user and project settings state | `LoadedSettings` `[packages/cli/src/test-utils/render.tsx:23]()` |
| `AppContext` | Global terminal application lifecycle metadata | `AppState` `[packages/cli/src/test-utils/render.tsx:50]()` |
| `VimModeContext` | Vim keybinding state and input mode tracking | `VimModeState` `[packages/cli/src/test-utils/render.tsx:27]()` |
| `OverflowContext` | Scrollback, height constraints, and overflow UI | `OverflowState` `[packages/cli/src/test-utils/render.tsx:40-45]()` |
| `KeypressContext` | Terminal input parsing and Kitty protocol events | `KeypressContext` `[packages/cli/src/test-utils/render.tsx:22]()` |
| `QuotaContext` | API quota statistics and fallback request handling | `QuotaState` `[packages/cli/src/test-utils/render.tsx:132]()` |

Sources: `[packages/cli/src/ui/AppContainer.tsx:26-47]()`, `[packages/cli/src/ui/contexts/UIStateContext.tsx:94-206]()`, `[packages/cli/src/test-utils/render.tsx:22-52]()`

### State Object Structure

The `UIState` interface organizes runtime state into logical operational domains:

*   **Conversation History**: `history`, `pendingHistoryItems`, `messageQueue` `[packages/cli/src/ui/contexts/UIStateContext.tsx:95-161]()`.
*   **Streaming & LLM**: `streamingState`, `thought`, `currentModel` `[packages/cli/src/ui/contexts/UIStateContext.tsx:134-165]()`.
*   **Dialogs & Modals**: `isThemeDialogOpen`, `isAuthDialogOpen`, `isSettingsDialogOpen`, `isModelDialogOpen` `[packages/cli/src/ui/contexts/UIStateContext.tsx:97-118]()`.
*   **Permissions & Trust**: `isTrustedFolder`, `folderDiscoveryResults`, `permissionConfirmationRequest` `[packages/cli/src/ui/contexts/UIStateContext.tsx:132-146]()`.
*   **Background Tasks**: `backgroundTasks`, `activeBackgroundTaskPid`, `backgroundTaskCount` `[packages/cli/src/ui/contexts/UIStateContext.tsx:189-204]()`.

Sources: `[packages/cli/src/ui/contexts/UIStateContext.tsx:94-206]()`

## AppContainer: The State Orchestrator

`AppContainer` (`[packages/cli/src/ui/AppContainer.tsx:7]()`) functions as the root container orchestrating state initialization, subscriptions to `coreEvents`, and context provider nesting.

### Natural Language to Code Entity Mapping: Core UI

Title: "UI Concepts to AppContainer & Composer Entities"

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserInput[""User Prompt Input""]
        AIStream[""AI Streaming Response""]
        ThemeSelect[""Theme & Settings Configuration""]
    end

    subgraph CodeEntitySpace
        UserInput --- InputPrompt[""InputPrompt.tsx""]
        AIStream --- useGeminiStream[""useGeminiStream.ts""]
        ThemeSelect --- ThemeDialog[""ThemeDialog.tsx""]
    end

    InputPrompt --- Composer[""Composer.tsx""]
    useGeminiStream --- AppContainer[""AppContainer.tsx""]
    ThemeDialog --- DialogManager[""DialogManager.tsx""]
```

Sources: `[packages/cli/src/ui/AppContainer.tsx:121-122]()`, `[packages/cli/src/ui/components/Composer.tsx:144-176]()`, `[packages/cli/src/ui/components/DialogManager.tsx:50-68]()`, `[packages/cli/src/ui/components/ThemeDialog.tsx:90-97]()`

### Natural Language to Code Entity Mapping: Quotas and Dialogs

Title: "Quota and Dialog State Flow"

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        QuotaExceeded[""Quota Exceeded / Capacity Error""]
        ConsentFlow[""Folder & Permission Consent""]
    end

    subgraph CodeEntitySpace
        QuotaExceeded --- useQuotaAndFallback[""useQuotaAndFallback.ts""]
        ConsentFlow --- ConsentPrompt[""ConsentPrompt.tsx""]
    end

    useQuotaAndFallback --- ProQuotaDialog[""ProQuotaDialog.tsx""]
    ConsentPrompt --- DialogManager[""DialogManager.tsx""]
    ProQuotaDialog --- DialogManager
```

Sources: `[packages/cli/src/ui/components/DialogManager.tsx:81-95]()`, `[packages/cli/src/ui/components/DialogManager.tsx:164-176]()`

Sources: `[packages/cli/src/ui/AppContainer.tsx:1-176]()`, `[packages/cli/src/ui/components/Composer.tsx:32-183]()`

## State Update Flow

### Event-Driven Synchronization

`AppContainer` subscribes to system events via `coreEvents` (`[packages/cli/src/ui/AppContainer.tsx:71-72]()`) to handle asynchronous updates such as authentication state changes, API key updates (`ApiKeyUpdatedEvent` `[packages/cli/src/ui/AppContainer.tsx:92]()`), and memory modifications (`MemoryChangedPayload` `[packages/cli/src/ui/AppContainer.tsx:74]()`).

Sources: `[packages/cli/src/ui/AppContainer.tsx:71-94]()`

### Quota and Fallback Handling

The quota handling system registers a fallback model handler on the `Config` instance. When a quota error or model error occurs during inference, it dispatches dialog requests (`ProQuotaDialogRequest`, `OverageMenuDialogRequest`) which update `UIState` and cause `DialogManager` to render the appropriate modal dialog.

Sources: `[packages/cli/src/ui/components/DialogManager.tsx:81-128]()`

## Component-Specific State Handling

### Composer Component

The `Composer` component (`[packages/cli/src/ui/components/Composer.tsx:32]()`) manages the visibility of assistant status rows, toast notifications, input buffers, and error overlays by consuming `UIState` and `InputContext`.

*   **Conditional Rendering**: Collapses or hides elements during approval flows via `useComposerStatus()` (`[packages/cli/src/ui/components/Composer.tsx:51-84]()`).
*   **Input Prompt Integration**: Wires `InputPrompt` to `uiActions.handleFinalSubmit`, shell mode toggles, and Vim mode handlers (`[packages/cli/src/ui/components/Composer.tsx:144-176]()`).

Sources: `[packages/cli/src/ui/components/Composer.tsx:32-183]()`

### Theme Management and Dialogs

`ThemeDialog` (`[packages/cli/src/ui/components/ThemeDialog.tsx:90]()`) interacts with `ThemeManager` (`[packages/cli/src/ui/themes/theme-manager.ts:96]()`) to preview and persist theme changes across scopes (`LoadableSettingScope` `[packages/cli/src/ui/components/ThemeDialog.tsx:33]()`). `DialogManager` (`[packages/cli/src/ui/components/DialogManager.tsx:50]()`) renders modal dialogs based on priority checks against `UIState` flags (`adminSettingsChanged`, `isFolderTrustDialogOpen`, `proQuotaRequest`).

Sources: `[packages/cli/src/ui/components/ThemeDialog.tsx:90-170]()`, `[packages/cli/src/ui/components/DialogManager.tsx:50-155]()`, `[packages/cli/src/ui/themes/theme-manager.ts:96-141]()`

## Performance and Optimization

### Memoized State Construction

To prevent cascading re-renders in deep component hierarchies, `AppContainer` memoizes the main `UIState` object using `useMemo()` across its dependency list.

### Terminal Capability Detection

`TerminalCapabilityManager` (`[packages/cli/src/ui/AppContainer.tsx:165]()`) queries terminal features (such as OSC 11 background color detection and Kitty keyboard protocols) at startup to configure theme compatibility and input parsing layers safely.

Sources: `[packages/cli/src/ui/AppContainer.tsx:165]()`

---

# Page: Input Handling and Text Buffer

# Input Handling and Text Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/ui/components/Help.tsx](packages/cli/src/ui/components/Help.tsx)
- [packages/cli/src/ui/components/InputPrompt.test.tsx](packages/cli/src/ui/components/InputPrompt.test.tsx)
- [packages/cli/src/ui/components/InputPrompt.tsx](packages/cli/src/ui/components/InputPrompt.tsx)
- [packages/cli/src/ui/components/SuggestionsDisplay.tsx](packages/cli/src/ui/components/SuggestionsDisplay.tsx)
- [packages/cli/src/ui/components/__snapshots__/InputPrompt.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/InputPrompt.test.tsx.snap)
- [packages/cli/src/ui/components/shared/text-buffer.test.ts](packages/cli/src/ui/components/shared/text-buffer.test.ts)
- [packages/cli/src/ui/components/shared/text-buffer.ts](packages/cli/src/ui/components/shared/text-buffer.ts)
- [packages/cli/src/ui/components/shared/vim-buffer-actions.test.ts](packages/cli/src/ui/components/shared/vim-buffer-actions.test.ts)
- [packages/cli/src/ui/components/shared/vim-buffer-actions.ts](packages/cli/src/ui/components/shared/vim-buffer-actions.ts)
- [packages/cli/src/ui/hooks/shell-completions/gitProvider.test.ts](packages/cli/src/ui/hooks/shell-completions/gitProvider.test.ts)
- [packages/cli/src/ui/hooks/shell-completions/gitProvider.ts](packages/cli/src/ui/hooks/shell-completions/gitProvider.ts)
- [packages/cli/src/ui/hooks/shell-completions/index.ts](packages/cli/src/ui/hooks/shell-completions/index.ts)
- [packages/cli/src/ui/hooks/shell-completions/npmProvider.test.ts](packages/cli/src/ui/hooks/shell-completions/npmProvider.test.ts)
- [packages/cli/src/ui/hooks/shell-completions/npmProvider.ts](packages/cli/src/ui/hooks/shell-completions/npmProvider.ts)
- [packages/cli/src/ui/hooks/shell-completions/types.ts](packages/cli/src/ui/hooks/shell-completions/types.ts)
- [packages/cli/src/ui/hooks/useCommandCompletion.test.tsx](packages/cli/src/ui/hooks/useCommandCompletion.test.tsx)
- [packages/cli/src/ui/hooks/useCommandCompletion.tsx](packages/cli/src/ui/hooks/useCommandCompletion.tsx)
- [packages/cli/src/ui/hooks/usePromptCompletion.ts](packages/cli/src/ui/hooks/usePromptCompletion.ts)
- [packages/cli/src/ui/hooks/useShellCompletion.test.ts](packages/cli/src/ui/hooks/useShellCompletion.test.ts)
- [packages/cli/src/ui/hooks/useShellCompletion.ts](packages/cli/src/ui/hooks/useShellCompletion.ts)
- [packages/cli/src/ui/hooks/useSlashCompletion.test.ts](packages/cli/src/ui/hooks/useSlashCompletion.test.ts)
- [packages/cli/src/ui/hooks/useSlashCompletion.ts](packages/cli/src/ui/hooks/useSlashCompletion.ts)
- [packages/cli/src/ui/hooks/useSuspend.test.ts](packages/cli/src/ui/hooks/useSuspend.test.ts)
- [packages/cli/src/ui/hooks/useSuspend.ts](packages/cli/src/ui/hooks/useSuspend.ts)
- [packages/cli/src/ui/hooks/vim-passthrough.test.tsx](packages/cli/src/ui/hooks/vim-passthrough.test.tsx)
- [packages/cli/src/ui/hooks/vim.test.tsx](packages/cli/src/ui/hooks/vim.test.tsx)
- [packages/cli/src/ui/hooks/vim.ts](packages/cli/src/ui/hooks/vim.ts)
- [packages/cli/src/ui/utils/ambiguousWidthRendering.test.tsx](packages/cli/src/ui/utils/ambiguousWidthRendering.test.tsx)
- [packages/cli/src/ui/utils/terminalCapabilityManager.test.ts](packages/cli/src/ui/utils/terminalCapabilityManager.test.ts)
- [packages/cli/src/ui/utils/terminalCapabilityManager.ts](packages/cli/src/ui/utils/terminalCapabilityManager.ts)
- [packages/cli/src/utils/terminalTheme.test.ts](packages/cli/src/utils/terminalTheme.test.ts)
- [packages/cli/src/utils/terminalTheme.ts](packages/cli/src/utils/terminalTheme.ts)
- [packages/core/src/utils/terminal.ts](packages/core/src/utils/terminal.ts)

</details>



This page documents the input handling system and text buffer architecture that powers the Gemini CLI's interactive prompt. It covers the `InputPrompt` component, `TextBuffer` state management, Vim mode integration, paste placeholders, completion hooks, mouse interaction, and visual layout rendering.

---

## Overview

The input handling system consists of two primary layers:

1. **`InputPrompt` Component** — A React component that orchestrates user interaction, keyboard shortcuts, completion display, clipboard operations, and delegates text manipulation to `TextBuffer` [packages/cli/src/ui/components/InputPrompt.tsx:117-139]().
2. **`TextBuffer`** — Pure state management for multi-line editable text with support for transformations, undo/redo, visual line mapping, and editing operations [packages/cli/src/ui/components/shared/text-buffer.ts:28-35]().

The `InputPrompt` component receives keyboard and mouse events, manages UI-level states (completions, history navigation, shell mode), and delegates actual text mutation to `TextBuffer`. State transitions in `TextBuffer` are driven by `textBufferReducer` [packages/cli/src/ui/components/shared/text-buffer.test.ts:31]().

Sources: [packages/cli/src/ui/components/InputPrompt.tsx:117-139](), [packages/cli/src/ui/components/shared/text-buffer.ts:28-35](), [packages/cli/src/ui/components/shared/text-buffer.test.ts:31]()

---

## InputPrompt Component Architecture

### Component Structure and Code Entities

The following diagram bridges natural language concepts of input orchestration with their exact code entities across components and hooks:

Title: "Input Handling System Code Entity Bridge"
```mermaid
graph TB
    subgraph "UI Layer [packages/cli/src/ui/components/InputPrompt.tsx]"
        InputPrompt["InputPrompt(props)"]
        calculatePromptWidths["calculatePromptWidths()"]
        tryTogglePasteExpansion["tryTogglePasteExpansion()"]
    end

    subgraph "State & Completion Hooks [packages/cli/src/ui/hooks/]"
        useCommandCompletion["useCommandCompletion() [packages/cli/src/ui/hooks/useCommandCompletion.tsx]"]
        useSlashCompletion["useSlashCompletion() [packages/cli/src/ui/hooks/useSlashCompletion.ts]"]
        useInputHistory["useInputHistory()"]
        useShellHistory["useShellHistory()"]
    end

    subgraph "Text Buffer Core [packages/cli/src/ui/components/shared/text-buffer.ts]"
        textBufferReducer["textBufferReducer()"]
        expandPastePlaceholders["expandPastePlaceholders()"]
        getTransformUnderCursor["getTransformUnderCursor()"]
    end

    InputPrompt --> useCommandCompletion
    InputPrompt --> useSlashCompletion
    InputPrompt --> useInputHistory
    InputPrompt --> useShellHistory
    InputPrompt --> calculatePromptWidths
    InputPrompt --> tryTogglePasteExpansion
    tryTogglePasteExpansion --> getTransformUnderCursor
    textBufferReducer --> expandPastePlaceholders
```

Sources: [packages/cli/src/ui/components/InputPrompt.tsx:117-205](), [packages/cli/src/ui/components/shared/text-buffer.ts:28-53](), [packages/cli/src/ui/hooks/useCommandCompletion.tsx:77-86](), [packages/cli/src/ui/hooks/useSlashCompletion.ts:60-128]()

### Input Processing Flow

The `InputPrompt` component uses `useKeypress` to subscribe to terminal input [packages/cli/src/ui/components/InputPrompt.tsx:50](). It implements a priority dispatch pattern:

1. **Vim Mode** — If `vimEnabled` and a custom handler `vimHandleInput` are active, key events are evaluated against modal editing rules [packages/cli/src/ui/components/InputPrompt.tsx:129]().
2. **Default Input Handling** — Key events route to `buffer.handleInput(key)` or direct text insertion methods [packages/cli/src/ui/components/shared/text-buffer.ts:28-31]().

Title: "Input Processing Sequence and Dispatch"
```mermaid
sequenceDiagram
    participant User as "User"
    participant Keypress as "useKeypress [packages/cli/src/ui/hooks/useKeypress.ts]"
    participant Prompt as "InputPrompt [packages/cli/src/ui/components/InputPrompt.tsx]"
    participant Vim as "vimHandleInput [packages/cli/src/ui/hooks/vim.ts]"
    participant Buffer as "TextBuffer [packages/cli/src/ui/components/shared/text-buffer.ts]"

    User->>Keypress: "Press Key"
    Keypress->>Prompt: "Key Event"
    alt "Vim Mode Enabled & Active"
        Prompt->>Vim: "vimHandleInput(key)"
        Vim->>Buffer: "Dispatch Vim Action"
        Vim-->>Prompt: "Handled (true)"
    else "Standard Edit Mode"
        Prompt->>Buffer: "buffer.handleInput(key)"
    end
```

Sources: [packages/cli/src/ui/components/InputPrompt.tsx:50-129](), [packages/cli/src/ui/components/shared/text-buffer.ts:28-31]()

---

## TextBuffer State Management

### State Structure

The `TextBuffer` state shape tracks logical text lines, cursor coordinates, undo/redo stacks, clipboard registers, and visual layout mappings [packages/cli/src/ui/components/shared/text-buffer.test.ts:66-82]():

```typescript
interface TextBufferState {
  lines: string[];                          // Logical lines
  cursorRow: number;                        // Cursor row index
  cursorCol: number;                        // Cursor column in code points
  preferredCol: number | null;              // Preferred column for vertical movement
  undoStack: UndoHistoryEntry[];            // Undo history
  redoStack: UndoHistoryEntry[];            // Redo history
  clipboard: string | null;                 // Internal text register
  selectionAnchor: [number, number] | null; // Visual selection anchor
  viewportWidth: number;                    // Terminal viewport width
  viewportHeight: number;                   // Terminal viewport height
  transformationsByLine: Transformation[][];// Inline transformations
  visualLayout: VisualLayout;               // Computed wrapped layout
  pastedContent: Record<string, string>;    // Map of paste placeholders to raw content
  expandedPaste: string | null;             // Currently expanded paste identifier
  yankRegister: YankRegister | null;        // Vim yank register
}
```

Sources: [packages/cli/src/ui/components/shared/text-buffer.test.ts:66-82](), [packages/cli/src/ui/components/shared/text-buffer.ts:11-31]()

---

## Paste Placeholders and Transformations

Large paste blocks are intercepted and converted into concise placeholders to prevent prompt clutter [packages/cli/src/ui/components/shared/text-buffer.ts:40-42]().

* **Thresholds** — Pastes exceeding `LARGE_PASTE_LINE_THRESHOLD` (5 lines) or `LARGE_PASTE_CHAR_THRESHOLD` (500 characters) are designated as large pastes [packages/cli/src/ui/components/shared/text-buffer.ts:37-38]().
* **Placeholders** — Formatted via `PASTED_TEXT_PLACEHOLDER_REGEX` as tokens like `[Pasted Text: N lines]` [packages/cli/src/ui/components/shared/text-buffer.ts:41-42]().
* **Toggle Expansion** — Users can expand or collapse placeholders by placing the cursor on them and invoking `tryTogglePasteExpansion` [packages/cli/src/ui/components/InputPrompt.tsx:173-205]().
* **Placeholder Expansion on Submit** — Before submission, placeholders are expanded back to their raw text via `expandPastePlaceholders` [packages/cli/src/ui/components/shared/text-buffer.ts:45-53]().

Sources: [packages/cli/src/ui/components/shared/text-buffer.ts:37-53](), [packages/cli/src/ui/components/InputPrompt.tsx:173-205]()

---

## Completion Systems

Completion is managed by `useCommandCompletion`, which multiplexes between multiple completion domains based on cursor context and completion modes (`CompletionMode`) [packages/cli/src/ui/hooks/useCommandCompletion.tsx:26-64]().

* **`CompletionMode.SLASH`** — Triggered when input begins with `/`. Powered by `useSlashCompletion` and fuzzy-matched via `AsyncFzf` [packages/cli/src/ui/hooks/useSlashCompletion.ts:8-128](). Supports hierarchical sub-commands and argument completion callbacks (`leafCommand.completion`) [packages/cli/src/ui/hooks/useSlashCompletion.ts:194-204]().
* **`CompletionMode.AT`** — Triggered when `@` is encountered. Powered by `useAtCompletion` to provide file and resource paths relative to `cwd` [packages/cli/src/ui/hooks/useCommandCompletion.tsx:140-175]().
* **`CompletionMode.SHELL`** — Active in shell mode (`!`) for command completion [packages/cli/src/ui/hooks/useCommandCompletion.tsx:125-135]() via specialized providers (`gitProvider`, `npmProvider`) [packages/cli/src/ui/hooks/shell-completions/gitProvider.ts:1](), [packages/cli/src/ui/hooks/shell-completions/npmProvider.ts:1]().
* **Suggestions Display** — Rendered through `SuggestionsDisplay` with scroll offset pagination (`MAX_SUGGESTIONS_TO_SHOW = 8`) and expandable long descriptions [packages/cli/src/ui/components/SuggestionsDisplay.tsx:35-163]().

Sources: [packages/cli/src/ui/hooks/useCommandCompletion.tsx:26-210](), [packages/cli/src/ui/hooks/useSlashCompletion.ts:8-204](), [packages/cli/src/ui/components/SuggestionsDisplay.tsx:35-163]()

---

## Vim Mode Integration

When enabled, Vim mode provides modal editing (`INSERT` vs `NORMAL`) through `useVim` and `handleVimAction` [packages/cli/src/ui/components/shared/vim-buffer-actions.ts:164]().

* **Word Navigation** — Supports small words (`isWordCharStrict`, script-boundary aware via `findNextWordStartInLine`) and big words (whitespace-delimited via `findNextBigWordStartInLine`) [packages/cli/src/ui/components/shared/text-buffer.ts:66-137]().
* **Unicode Support** — Incorporates `isCombiningMark` checks to ensure diacritics remain attached to base characters [packages/cli/src/ui/components/shared/text-buffer.ts:72]().

Sources: [packages/cli/src/ui/components/shared/text-buffer.ts:66-137](), [packages/cli/src/ui/components/shared/vim-buffer-actions.ts:164]()

---

## Mouse Interaction

Mouse interaction is integrated via `useMouse` and `useMouseClick` hooks, allowing users to click within the input prompt and suggestion lists to position the cursor or select completion candidates [packages/cli/src/ui/components/InputPrompt.tsx:88-90](). Terminal capability detection (`TerminalCapabilityManager`) ensures mouse event reporting (`\x1b[?1000l`, `\x1b[?1006l`) is properly configured and cleaned up upon exit [packages/cli/src/ui/utils/terminalCapabilityManager.ts:31-46]().

Sources: [packages/cli/src/ui/components/InputPrompt.tsx:88-90](), [packages/cli/src/ui/utils/terminalCapabilityManager.ts:31-46]()

---

## Visual Layout and Rendering

The visual layout engine calculates prompt sizing and line-wrapping metrics based on terminal dimensions [packages/cli/src/ui/components/InputPrompt.tsx:142-155]():

| Parameter | Calculation / Definition |
| :--- | :--- |
| `FRAME_OVERHEAD` | Border (2) + Padding (2) + Prefix (`> ` or `! `, width 2) = 6 [packages/cli/src/ui/components/InputPrompt.tsx:143-146]() |
| `inputWidth` | `Math.max(mainContentWidth - FRAME_OVERHEAD, 1)` [packages/cli/src/ui/components/InputPrompt.tsx:150]() |
| `suggestionsWidth` | `Math.max(20, mainContentWidth)` [packages/cli/src/ui/components/InputPrompt.tsx:147]() |

The `TextBuffer` constructs a `VisualLayout` structure that maps logical rows and columns to visual wrapped lines, preserving cursor accuracy across multi-byte Unicode characters (e.g., emojis) and wide characters [packages/cli/src/ui/components/shared/text-buffer.test.ts:58-64]().

Sources: [packages/cli/src/ui/components/InputPrompt.tsx:142-155](), [packages/cli/src/ui/components/shared/text-buffer.test.ts:58-64]()

---

# Page: Command Processing System

# Command Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/services/BuiltinCommandLoader.test.ts](packages/cli/src/services/BuiltinCommandLoader.test.ts)
- [packages/cli/src/services/BuiltinCommandLoader.ts](packages/cli/src/services/BuiltinCommandLoader.ts)
- [packages/cli/src/services/CommandService.test.ts](packages/cli/src/services/CommandService.test.ts)
- [packages/cli/src/services/CommandService.ts](packages/cli/src/services/CommandService.ts)
- [packages/cli/src/services/FileCommandLoader.test.ts](packages/cli/src/services/FileCommandLoader.test.ts)
- [packages/cli/src/services/FileCommandLoader.ts](packages/cli/src/services/FileCommandLoader.ts)
- [packages/cli/src/services/SkillCommandLoader.test.ts](packages/cli/src/services/SkillCommandLoader.test.ts)
- [packages/cli/src/services/SkillCommandLoader.ts](packages/cli/src/services/SkillCommandLoader.ts)
- [packages/cli/src/services/SlashCommandConflictHandler.test.ts](packages/cli/src/services/SlashCommandConflictHandler.test.ts)
- [packages/cli/src/services/SlashCommandConflictHandler.ts](packages/cli/src/services/SlashCommandConflictHandler.ts)
- [packages/cli/src/services/SlashCommandResolver.test.ts](packages/cli/src/services/SlashCommandResolver.test.ts)
- [packages/cli/src/services/SlashCommandResolver.ts](packages/cli/src/services/SlashCommandResolver.ts)
- [packages/cli/src/services/prompt-processors/argumentProcessor.test.ts](packages/cli/src/services/prompt-processors/argumentProcessor.test.ts)
- [packages/cli/src/services/prompt-processors/argumentProcessor.ts](packages/cli/src/services/prompt-processors/argumentProcessor.ts)
- [packages/cli/src/services/prompt-processors/types.ts](packages/cli/src/services/prompt-processors/types.ts)
- [packages/cli/src/ui/commands/corgiCommand.test.ts](packages/cli/src/ui/commands/corgiCommand.test.ts)
- [packages/cli/src/ui/commands/corgiCommand.ts](packages/cli/src/ui/commands/corgiCommand.ts)
- [packages/cli/src/ui/commands/types.ts](packages/cli/src/ui/commands/types.ts)
- [packages/cli/src/ui/hooks/slashCommandProcessor.test.tsx](packages/cli/src/ui/hooks/slashCommandProcessor.test.tsx)
- [packages/cli/src/ui/hooks/slashCommandProcessor.ts](packages/cli/src/ui/hooks/slashCommandProcessor.ts)
- [packages/cli/src/ui/noninteractive/nonInteractiveUi.ts](packages/cli/src/ui/noninteractive/nonInteractiveUi.ts)
- [packages/core/src/config/storage.test.ts](packages/core/src/config/storage.test.ts)
- [packages/core/src/config/storage.ts](packages/core/src/config/storage.ts)

</details>



## Purpose and Scope

The Command Processing System handles the discovery, loading, parsing, and execution of slash commands in the Gemini CLI. It provides an extensible architecture where commands can originate from built-in code, user-defined files, extension directories, or external Model Context Protocol (MCP) servers. This document covers the `CommandService` orchestrator, the loader pattern, command execution lifecycle, the `CommandContext` API, and the prompt processing pipeline for file-based commands.

For information about tool execution (which may be triggered by commands), see [Tool Execution Pipeline](4.7). For slash command implementations, see [Slash Commands](3.2).

---

## System Architecture

The command processing system follows a provider-based loader pattern where multiple command sources are aggregated and managed by a central service.

### Command Discovery and Aggregation

Title: "Command Discovery and Aggregation Architecture"
```mermaid
graph TB
    subgraph "Command Sources (ICommandLoader)"
        BuiltIn["BuiltinCommandLoader<br/>(packages/cli/src/services/BuiltinCommandLoader.ts)"]
        FileLoader["FileCommandLoader<br/>(packages/cli/src/services/FileCommandLoader.ts)"]
        McpPrompts["McpPromptLoader<br/>(packages/cli/src/services/McpPromptLoader.ts)"]
        SkillLoader["SkillCommandLoader<br/>(packages/cli/src/services/SkillCommandLoader.ts)"]
    end
    
    subgraph "Aggregation Layer"
        CommandService["CommandService<br/>static create() factory"]
        ConflictResolution["SlashCommandResolver<br/>(packages/cli/src/services/SlashCommandResolver.ts)"]
    end
    
    subgraph "Execution Layer"
        SlashCmdProcessor["useSlashCommandProcessor<br/>(packages/cli/src/ui/hooks/slashCommandProcessor.ts)"]
        ParseSlashCmd["parseSlashCommand()<br/>(packages/cli/src/utils/commands.js)"]
        CommandContext["CommandContext<br/>(packages/cli/src/ui/commands/types.ts)"]
    end
    
    subgraph "SlashCommandActionReturn Types"
        DirectReturn["void / message<br/>(HistoryItemWithoutId[])"]
        DialogReturn["OpenDialogActionReturn<br/>(auth, settings, etc)"]
        ToolReturn["CommandActionReturn<br/>(schedule_tool)"]
        PromptReturn["CommandActionReturn<br/>(submit_prompt)"]
        ConfirmReturn["ConfirmShellCommandsActionReturn<br/>(confirm_shell_commands)"]
    end
    
    BuiltIn -->|"loadCommands"| CommandService
    FileLoader -->|"loadCommands"| CommandService
    McpPrompts -->|"loadCommands"| CommandService
    SkillLoader -->|"loadCommands"| CommandService
    
    CommandService --> ConflictResolution
    ConflictResolution -->|"readonly SlashCommand[]"| SlashCmdProcessor
    
    SlashCmdProcessor --> ParseSlashCmd
    ParseSlashCmd --> CommandContext
    CommandContext -->|"action(context, args)"| DirectReturn
    CommandContext -->|"action(context, args)"| DialogReturn
    CommandContext -->|"action(context, args)"| ToolReturn
    CommandContext -->|"action(context, args)"| PromptReturn
    CommandContext -->|"action(context, args)"| ConfirmReturn
```

Sources: 
- [packages/cli/src/services/CommandService.ts:23-60]()
- [packages/cli/src/ui/hooks/slashCommandProcessor.ts:97-111]()
- [packages/cli/src/ui/commands/types.ts:173-180]()
- [packages/cli/src/ui/commands/types.ts:29-105]()

---

## CommandService: Discovery and Loading

The `CommandService` [packages/cli/src/services/CommandService.ts:23-124]() is the central orchestrator for command discovery. It implements an async factory pattern that invokes multiple loaders in parallel and delegates conflict resolution.

### Loading Process

Title: "CommandService Initialization Sequence"
```mermaid
sequenceDiagram
    participant Hook as "useSlashCommandProcessor"
    participant CS as "CommandService.create()"
    participant Loaders as "ICommandLoader[]"
    participant Resolver as "SlashCommandResolver"
    
    Hook->>CS: "create(loaders, signal)"
    CS->>Loaders: "Promise.allSettled(loader.loadCommands(signal))"
    
    loop Each Loader
        Loaders-->>CS: "SlashCommand[]"
    end
    
    CS->>Resolver: "resolve(allCommands)"
    Resolver-->>CS: "{ finalCommands, conflicts }"
    
    alt Conflicts Exist
        CS->>CS: "emitConflictEvents(conflicts)"
    end
    
    CS-->>Hook: "CommandService instance (frozen)"
```

Sources:
- [packages/cli/src/services/CommandService.ts:44-60]()
- [packages/cli/src/services/CommandService.ts:65-82]()
- [packages/cli/src/services/CommandService.ts:87-101]()

### Conflict Resolution

Conflict resolution is handled by `SlashCommandResolver`. It ensures all commands are uniquely addressable. Built-in commands typically retain primary names, while extension or MCP commands may be renamed with prefixes (e.g., `extensionName.commandName`) if a name collision occurs [packages/cli/src/services/CommandService.ts:19-21](). The `CommandService` emits telemetry for these conflicts via `coreEvents.emitSlashCommandConflicts` [packages/cli/src/services/CommandService.ts:87-101]().

Sources:
- [packages/cli/src/services/CommandService.ts:49-54]()
- [packages/cli/src/services/CommandService.ts:87-101]()
- [packages/cli/src/services/CommandService.test.ts:89-103]()

---

## Command Loaders

The system uses multiple loader implementations conforming to the `ICommandLoader` interface.

### Loader Types

| Loader Class | Source | Description |
|--------------|--------|-------------|
| `McpPromptLoader` | MCP Server Prompts | Discovers prompts exposed by connected MCP servers [packages/cli/src/ui/hooks/slashCommandProcessor.ts:55](). |
| `BuiltinCommandLoader` | Hardcoded CLI commands | Core functionality like `/help`, `/chat`, and `/auth` [packages/cli/src/services/BuiltinCommandLoader.ts:73-74](). |
| `FileCommandLoader` | `.toml` files | Custom commands defined in user, project, or extension directories [packages/cli/src/services/FileCommandLoader.ts:73-82](). |
| `SkillCommandLoader` | Agent skills | Specialized commands derived from agent skill definitions [packages/cli/src/ui/hooks/slashCommandProcessor.ts:56](). |

Sources:
- [packages/cli/src/ui/hooks/slashCommandProcessor.ts:51-56]()
- [packages/cli/src/services/BuiltinCommandLoader.ts:73-74]()
- [packages/cli/src/services/FileCommandLoader.ts:73-82]()

### BuiltinCommandLoader

Loads core hard-coded slash commands via `BuiltinCommandLoader` [packages/cli/src/services/BuiltinCommandLoader.ts:73-244](). It injects dependencies like `Config` and filters commands based on the current environment, such as whether it is a nightly build or if specific features like Agents or MCP are enabled [packages/cli/src/services/BuiltinCommandLoader.ts:83-120]().

**Key Built-in Commands:**
- `/about`, `/auth`, `/chat`, `/clear`, `/help`, `/quit`, `/settings`, `/mcp`, `/skills`, `/tools`.

Sources:
- [packages/cli/src/services/BuiltinCommandLoader.ts:73-244]()
- [packages/cli/src/services/BuiltinCommandLoader.ts:83-120]()

### FileCommandLoader

Discovers custom commands from `.toml` files in `.gemini/commands` directories via `FileCommandLoader` [packages/cli/src/services/FileCommandLoader.ts:73-413](). It scans directories in a specific order: User → Project → Extensions. This order allows for "last wins" strategy for local commands while ensuring extensions can detect conflicts [packages/cli/src/services/FileCommandLoader.ts:205-231]().

Sources:
- [packages/cli/src/services/FileCommandLoader.ts:73-413]()
- [packages/cli/src/services/FileCommandLoader.ts:205-231]()

---

## TOML Command Format and Prompt Processing

Custom commands defined in `.toml` files support a template-based `prompt` field parsed against `TomlCommandDefSchema` [packages/cli/src/services/FileCommandLoader.ts:55-61](). When a file-based command is executed, its prompt template passes through a chain of `IPromptProcessor` implementations.

### Prompt Processing Pipeline

Title: "Prompt Pipeline Entity Mapping"
```mermaid
flowchart TD
    Template["TOML String (prompt field)"]
    AtFile["AtFileProcessor<br/>(packages/cli/src/services/prompt-processors/atFileProcessor.ts)"]
    Shell["ShellProcessor<br/>(packages/cli/src/services/prompt-processors/shellProcessor.ts)"]
    ArgProc["DefaultArgumentProcessor<br/>(packages/cli/src/services/prompt-processors/argumentProcessor.ts)"]
    Result["PromptPipelineContent<br/>(packages/cli/src/services/prompt-processors/types.ts)"]

    Template -->|"AT_FILE_INJECTION_TRIGGER '@{'"| AtFile
    AtFile -->|"SHELL_INJECTION_TRIGGER '!{'"| Shell
    Shell -->|"SHORTHAND_ARGS_PLACEHOLDER '{{args}}'"| ArgProc
    ArgProc --> Result
```

**Processors:**
- **`AtFileProcessor`**: Replaces `@{path}` with file contents.
- **`ShellProcessor`**: Executes `!{command}` via `ShellProcessor` [packages/cli/src/services/prompt-processors/shellProcessor.ts:32-33](). It handles command execution and substitutions of `{{args}}`.
- **`DefaultArgumentProcessor`**: Appends the user's full raw input to the end of the prompt if `{{args}}` is not explicitly used via `DefaultArgumentProcessor` [packages/cli/src/services/prompt-processors/argumentProcessor.ts:20]().

Sources:
- [packages/cli/src/services/FileCommandLoader.ts:55-61]()
- [packages/cli/src/services/prompt-processors/types.ts:26-29]()
- [packages/cli/src/services/prompt-processors/shellProcessor.ts:32-33]()
- [packages/cli/src/services/prompt-processors/argumentProcessor.ts:20]()

---

## Command Execution Lifecycle

The `useSlashCommandProcessor` hook [packages/cli/src/ui/hooks/slashCommandProcessor.ts:98-112]() manages the lifecycle of command execution in the UI.

### Invocation Flow

1. **Parse**: `parseSlashCommand` [packages/cli/src/utils/commands.ts] via `useSlashCommandProcessor` [packages/cli/src/ui/hooks/slashCommandProcessor.ts:57]() splits the input into command name and arguments.
2. **Context**: A `CommandContext` [packages/cli/src/ui/commands/types.ts:29-105]() is built, providing the action access to `services` (agentContext, settings, git, logger) and `ui` methods.
3. **Execute**: The `action` function of the `SlashCommand` is called [packages/cli/src/ui/commands/types.ts:193-214]().
4. **Handle Result**: The `SlashCommandActionReturn` [packages/cli/src/ui/commands/types.ts:173-180]() determines the next UI state.

### Return Types

| Type | Action Taken |
|------|--------------|
| `void` | Execution ends. |
| `message` | Adds a message (info, error, success) to history [packages/cli/src/ui/hooks/slashCommandProcessor.ts:159-210](). |
| `submit_prompt` | The processed prompt is sent to the Gemini model. |
| `dialog` | Opens a built-in dialog (auth, theme, editor, settings, etc.) [packages/cli/src/ui/commands/types.ts:118-134](). |
| `custom_dialog` | Renders a specific React component as a dialog [packages/cli/src/ui/commands/types.ts:160-163](). |
| `confirm_shell_commands` | Pauses execution to ask user for shell permission [packages/cli/src/ui/commands/types.ts:140-148](). |
| `quit` | Triggers application cleanup and exit [packages/cli/src/ui/commands/types.ts:108-113](). |
| `logout` | Clears credentials and shows logout confirmation [packages/cli/src/ui/hooks/slashCommandProcessor.ts:63-65](). |

Sources:
- [packages/cli/src/ui/hooks/slashCommandProcessor.ts:57-65]()
- [packages/cli/src/ui/hooks/slashCommandProcessor.ts:159-210]()
- [packages/cli/src/ui/commands/types.ts:29-180]()

---

## At-Command Processing

Separate from slash commands, "At-Commands" (e.g., `@path/to/file`) allow users to inject file content or resources into the prompt.

### At-Command Lifecycle

Title: "At-Command Processing Flow"
```mermaid
graph TD
    Input["User Input Text"]
    Parse["parseAllAtCommands"]
    Resolve["resolveFilePaths"]
    CheckPerms["checkPermissions"]
    Tools["ReadManyFilesTool"]
    Final["Processed PartListUnion"]

    Input --> Parse
    Parse --> CheckPerms
    CheckPerms --> Resolve
    Resolve --> Tools
    Tools --> Final
```

**Key Behaviors:**
- **Regex**: Uses `AT_COMMAND_PATH_REGEX_SOURCE` to find patterns like `@file` or `@folder/*`.
- **Escaping**: Supports `escapeAtSymbols` to escape literal at-symbols.
- **Permission Validation**: Invokes `config.validatePathAccess` to ensure files are within allowed workspace directories before reading.

Sources:
- [packages/cli/src/ui/hooks/slashCommandProcessor.ts:7-14]()

---

## Completion System

The CLI provides intelligent autocomplete for slash commands, their subcommands, and arguments using fuzzy matching via `useCompletion`.

### Completion State Management

The `useCompletion` hook manages the shared state for suggestions, including the active index and scroll position.

- **Navigation**: Provides `navigateUp` and `navigateDown` callbacks that handle index wrapping and visible window adjustments.
- **Detection**: `isSlashCommand` and `isAtCommand` utilities in `commandUtils.ts` are used to trigger the completion UI when appropriate characters are typed.

Sources:
- [packages/cli/src/ui/utils/commandUtils.ts:1-60]()

---

## Key Interfaces and Constants

### SlashCommand Interface
Defines the structure for all commands, including metadata like `kind` (`BUILT_IN`, `USER_FILE`, `WORKSPACE_FILE`, `EXTENSION_FILE`, `MCP_PROMPT`, `AGENT`, `SKILL`) and execution behavior like `autoExecute` [packages/cli/src/ui/commands/types.ts:182-214]().

### CommandContext Interface
The bridge between command logic and system services. It provides access to `AgentLoopContext`, `LoadedSettings`, `GitService`, and `Logger`, as well as UI manipulation methods like `addItem` and `setPendingItem` [packages/cli/src/ui/commands/types.ts:29-105]().

### Constants
- `SHORTHAND_ARGS_PLACEHOLDER`: `{{args}}` [packages/cli/src/services/prompt-processors/types.ts:26]()
- `SHELL_INJECTION_TRIGGER`: `!{` [packages/cli/src/services/prompt-processors/types.ts:27]()
- `AT_FILE_INJECTION_TRIGGER`: `@{` [packages/cli/src/services/prompt-processors/types.ts:28]()

Sources:
- [packages/cli/src/ui/commands/types.ts:29-105]()
- [packages/cli/src/ui/commands/types.ts:182-214]()
- [packages/cli/src/services/prompt-processors/types.ts:26-29]()

---

# Page: History and Message Display

# History and Message Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/ui/components/HistoryItemDisplay.test.tsx](packages/cli/src/ui/components/HistoryItemDisplay.test.tsx)
- [packages/cli/src/ui/components/HistoryItemDisplay.tsx](packages/cli/src/ui/components/HistoryItemDisplay.tsx)
- [packages/cli/src/ui/components/MemoryUsageDisplay.tsx](packages/cli/src/ui/components/MemoryUsageDisplay.tsx)
- [packages/cli/src/ui/components/__snapshots__/BackgroundTaskDisplay.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/BackgroundTaskDisplay.test.tsx.snap)
- [packages/cli/src/ui/components/__snapshots__/HistoryItemDisplay.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/HistoryItemDisplay.test.tsx.snap)
- [packages/cli/src/ui/components/messages/DenseToolMessage.test.tsx](packages/cli/src/ui/components/messages/DenseToolMessage.test.tsx)
- [packages/cli/src/ui/components/messages/DenseToolMessage.tsx](packages/cli/src/ui/components/messages/DenseToolMessage.tsx)
- [packages/cli/src/ui/components/messages/InfoMessage.tsx](packages/cli/src/ui/components/messages/InfoMessage.tsx)
- [packages/cli/src/ui/components/messages/ToolGroupMessage.compact.test.tsx](packages/cli/src/ui/components/messages/ToolGroupMessage.compact.test.tsx)
- [packages/cli/src/ui/components/messages/ToolGroupMessage.test.tsx](packages/cli/src/ui/components/messages/ToolGroupMessage.test.tsx)
- [packages/cli/src/ui/components/messages/ToolGroupMessage.tsx](packages/cli/src/ui/components/messages/ToolGroupMessage.tsx)
- [packages/cli/src/ui/components/messages/ToolMessage.test.tsx](packages/cli/src/ui/components/messages/ToolMessage.test.tsx)
- [packages/cli/src/ui/components/messages/ToolMessage.tsx](packages/cli/src/ui/components/messages/ToolMessage.tsx)
- [packages/cli/src/ui/components/messages/ToolResultDisplay.test.tsx](packages/cli/src/ui/components/messages/ToolResultDisplay.test.tsx)
- [packages/cli/src/ui/components/messages/ToolResultDisplay.tsx](packages/cli/src/ui/components/messages/ToolResultDisplay.tsx)
- [packages/cli/src/ui/components/messages/ToolResultDisplayOverflow.test.tsx](packages/cli/src/ui/components/messages/ToolResultDisplayOverflow.test.tsx)
- [packages/cli/src/ui/components/messages/TopicMessage.test.tsx](packages/cli/src/ui/components/messages/TopicMessage.test.tsx)
- [packages/cli/src/ui/components/messages/TopicMessage.tsx](packages/cli/src/ui/components/messages/TopicMessage.tsx)
- [packages/cli/src/ui/components/messages/__snapshots__/DenseToolMessage.test.tsx.snap](packages/cli/src/ui/components/messages/__snapshots__/DenseToolMessage.test.tsx.snap)
- [packages/cli/src/ui/components/messages/__snapshots__/DiffRenderer.test.tsx.snap](packages/cli/src/ui/components/messages/__snapshots__/DiffRenderer.test.tsx.snap)
- [packages/cli/src/ui/components/messages/__snapshots__/ToolGroupMessage.test.tsx.snap](packages/cli/src/ui/components/messages/__snapshots__/ToolGroupMessage.test.tsx.snap)
- [packages/cli/src/ui/components/messages/__snapshots__/ToolResultDisplay.test.tsx.snap](packages/cli/src/ui/components/messages/__snapshots__/ToolResultDisplay.test.tsx.snap)
- [packages/cli/src/ui/components/shared/MaxSizedBox.test.tsx](packages/cli/src/ui/components/shared/MaxSizedBox.test.tsx)
- [packages/cli/src/ui/components/shared/MaxSizedBox.tsx](packages/cli/src/ui/components/shared/MaxSizedBox.tsx)
- [packages/cli/src/ui/components/shared/__snapshots__/MaxSizedBox.test.tsx.snap](packages/cli/src/ui/components/shared/__snapshots__/MaxSizedBox.test.tsx.snap)
- [packages/cli/src/ui/components/views/AgentsStatus.tsx](packages/cli/src/ui/components/views/AgentsStatus.tsx)
- [packages/cli/src/ui/contexts/OverflowContext.tsx](packages/cli/src/ui/contexts/OverflowContext.tsx)
- [packages/cli/src/ui/hooks/toolMapping.test.ts](packages/cli/src/ui/hooks/toolMapping.test.ts)
- [packages/cli/src/ui/hooks/toolMapping.ts](packages/cli/src/ui/hooks/toolMapping.ts)
- [packages/cli/src/ui/types.ts](packages/cli/src/ui/types.ts)
- [packages/cli/src/ui/utils/InlineMarkdownRenderer.tsx](packages/cli/src/ui/utils/InlineMarkdownRenderer.tsx)
- [packages/cli/src/ui/utils/MarkdownDisplay.test.tsx](packages/cli/src/ui/utils/MarkdownDisplay.test.tsx)
- [packages/cli/src/ui/utils/MarkdownDisplay.tsx](packages/cli/src/ui/utils/MarkdownDisplay.tsx)
- [packages/cli/src/ui/utils/TableRenderer.test.tsx](packages/cli/src/ui/utils/TableRenderer.test.tsx)
- [packages/cli/src/ui/utils/TableRenderer.tsx](packages/cli/src/ui/utils/TableRenderer.tsx)
- [packages/cli/src/ui/utils/__snapshots__/TableRenderer.test.tsx.snap](packages/cli/src/ui/utils/__snapshots__/TableRenderer.test.tsx.snap)
- [packages/cli/src/ui/utils/latexToUnicode.test.ts](packages/cli/src/ui/utils/latexToUnicode.test.ts)
- [packages/cli/src/ui/utils/latexToUnicode.ts](packages/cli/src/ui/utils/latexToUnicode.ts)
- [packages/cli/src/ui/utils/markdownParsingUtils.test.ts](packages/cli/src/ui/utils/markdownParsingUtils.test.ts)
- [packages/cli/src/ui/utils/markdownParsingUtils.ts](packages/cli/src/ui/utils/markdownParsingUtils.ts)
- [packages/core/scripts/bundle-browser-mcp.mjs](packages/core/scripts/bundle-browser-mcp.mjs)
- [packages/core/src/agents/browser/browser-tools-manifest.json](packages/core/src/agents/browser/browser-tools-manifest.json)
- [packages/core/src/utils/cruxKeyLeak.test.ts](packages/core/src/utils/cruxKeyLeak.test.ts)

</details>



This document details the internal architecture and implementation of the conversation history and message rendering subsystem in the Gemini CLI. It governs how stateful records of user prompts, model responses, tool executions, and system notices are structured, filtered, and rendered using React and the Ink terminal layout engine.

---

## Overview

The history and message display pipeline is responsible for maintaining a synchronous chronological view of user-agent interactions. It bridges raw API events and core tool outcomes into interactive, styled terminal blocks. Key components include:

- **Data Model**: Discriminated unions representing diverse historical entities via `HistoryItem` and individual tool representations via `IndividualToolCallDisplay`. [packages/cli/src/ui/types.ts:109-144](), [packages/cli/src/ui/types.ts:163-252]()
- **Routing Engine**: `HistoryItemDisplay` maps historical items to specialized rendering components based on their type and runtime context. [packages/cli/src/ui/components/HistoryItemDisplay.tsx:59-238]()
- **Tool Grouping & Layout**: `ToolGroupMessage` and `ToolMessage` organize concurrent or sequential tool invocations with status borders and sticky headers. [packages/cli/src/ui/components/messages/ToolGroupMessage.tsx:89-140](), [packages/cli/src/ui/components/messages/ToolMessage.tsx:45-167]()
- **Sanitization & Rendering**: Unicode-aware text utilities (`textUtils.ts`), a dedicated `MarkdownDisplay` pipeline, and `TableRenderer` handle complex multi-line visual outputs. [packages/cli/src/ui/utils/MarkdownDisplay.tsx:31-60](), [packages/cli/src/ui/utils/TableRenderer.tsx:65-217](), [packages/cli/src/ui/utils/textUtils.ts:9-10]()

Sources: [packages/cli/src/ui/types.ts:109-252](), [packages/cli/src/ui/components/HistoryItemDisplay.tsx:59-238](), [packages/cli/src/ui/components/messages/ToolGroupMessage.tsx:89-140](), [packages/cli/src/ui/components/messages/ToolMessage.tsx:45-167]()

---

## System Architecture

The following diagram bridges the natural language and stateful concepts of a conversation session to the specific React and Ink components responsible for their terminal rendering.

### Conversation Rendering Flow
Title: "From Turn Processing to Terminal Output"
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["User's Question"]
        ModelThought["Model's Reasoning"]
        ToolAction["Tool Execution"]
        ModelResponse["Final Answer"]
    end
    
    subgraph "Code Entity Space (Logic & State)"
        UIState["UIStateContext<br/>history: HistoryItem[]"]
        MainContent["MainContent.tsx<br/>augmentedHistory"]
        HistoryItemDisplay["HistoryItemDisplay.tsx<br/>(Type Router)"]
    end

    subgraph "Code Entity Space (Display Components)"
        UM["UserMessage"]
        TM["ThinkingMessage"]
        TGM["ToolGroupMessage"]
        GM["GeminiMessage"]
    end
    
    UserPrompt --> UIState
    UIState --> MainContent
    MainContent --> HistoryItemDisplay
    
    HistoryItemDisplay -- "type: 'user'" --> UM
    HistoryItemDisplay -- "type: 'thinking'" --> TM
    HistoryItemDisplay -- "type: 'tool_group'" --> TGM
    HistoryItemDisplay -- "type: 'gemini'" --> GM

    UM -- "renders" --> UserPrompt
    TM -- "renders" --> ModelThought
    TGM -- "renders" --> ToolAction
    GM -- "renders" --> ModelResponse
```
Sources: [packages/cli/src/ui/components/HistoryItemDisplay.tsx:59-138](), [packages/cli/src/ui/types.ts:163-252]()

---

## History Item Types

The runtime maintains history items as a typed union where each entry contains a `type` discriminant property [packages/cli/src/ui/types.ts:163-252]().

| Type | Purpose | Key Fields |
|------|---------|------------|
| `user` | User's standard text prompt | `text: string` [packages/cli/src/ui/types.ts:167-170]() |
| `user_shell` | Direct shell execution prompt | `text: string` [packages/cli/src/ui/types.ts:106-107]() |
| `gemini` | AI text response | `text: string` [packages/cli/src/ui/types.ts:172-175]() |
| `tool_group` | Container for tool invocations | `tools: IndividualToolCallDisplay[]` [packages/cli/src/ui/types.ts:120-144]() |
| `thinking` | AI internal reasoning block | `thought: ThoughtSummary` [packages/cli/src/ui/types.ts:11]() |
| `info` | Informational status notices | `text: string, icon?: string, color?: string` [packages/cli/src/ui/types.ts:182-190]() |
| `error` | Fatal or operational error | `text: string` [packages/cli/src/ui/types.ts:192-195]() |
| `warning` | Non-fatal warning notice | `text: string` [packages/cli/src/ui/types.ts:197-200]() |
| `compression` | Context compression notification | `compression: CompressionProps` [packages/cli/src/ui/types.ts:146-151]() |
| `stats` | Session metrics and performance | `duration: string, quotas?: RetrieveUserQuotaResponse` [packages/cli/src/ui/types.ts:236-241]() |

Sources: [packages/cli/src/ui/types.ts:163-252]()

---

## Message Display Components

The entry point for rendering individual history elements is `HistoryItemDisplay`, which inspects the item type and routes it to dedicated component files [packages/cli/src/ui/components/HistoryItemDisplay.tsx:59-238]().

### Routing and Sanitization Logic
1. **ANSI Safety**: Input objects are run through `escapeAnsiCtrlCodes` to prevent uncontrolled escape sequences from corrupting the terminal layout [packages/cli/src/ui/components/HistoryItemDisplay.tsx:73-73]().
2. **Thinking States**: When active, reasoning chunks are dispatched to `ThinkingMessage` unless `inlineThinkingMode` is disabled [packages/cli/src/ui/components/HistoryItemDisplay.tsx:93-99]().
3. **Prompt Distinctions**: Standard inputs use `UserMessage`, while direct shell commands leverage `UserShellMessage` [packages/cli/src/ui/components/HistoryItemDisplay.tsx:103-108]().
4. **Model Content**: AI output streams are processed via `GeminiMessage` and `GeminiMessageContent`, embedding the `MarkdownDisplay` subsystem [packages/cli/src/ui/components/HistoryItemDisplay.tsx:109-128]().

Sources: [packages/cli/src/ui/components/HistoryItemDisplay.tsx:59-238](), [packages/cli/src/ui/utils/MarkdownDisplay.tsx:31-60]()

---

## Tool Display System

Tool outputs are structured hierarchically: `ToolGroupMessage` manages group-level container borders and filtering, while `ToolMessage` renders individual tool operations [packages/cli/src/ui/components/messages/ToolGroupMessage.tsx:89-140](), [packages/cli/src/ui/components/messages/ToolMessage.tsx:45-167]().

### Tool Status Mapping
Core tool execution statuses map directly to visual indicators via `mapCoreStatusToDisplayStatus`:
- **Success**: `✓` [packages/cli/src/ui/types.ts:86-87]()
- **Pending/Scheduled**: `o` [packages/cli/src/ui/types.ts:80-81, 92-93]()
- **Executing**: `⠋` (accompanied by `McpProgressIndicator`) [packages/cli/src/ui/components/messages/ToolMessage.tsx:136-143]()
- **Confirming**: Handled externally by `ToolConfirmationQueue` [packages/cli/src/ui/types.ts:82-83]()
- **Canceled**: `-` [packages/cli/src/ui/types.ts:88-89]()
- **Error**: `x` [packages/cli/src/ui/types.ts:90-91]()

Sources: [packages/cli/src/ui/types.ts:76-97](), [packages/cli/src/ui/components/messages/ToolMessage.tsx:136-143]()

### Component Structure
Title: "ToolMessage Component Layout"
```mermaid
graph TD
    subgraph "ToolMessage [ToolMessage.tsx]"
        SH["StickyHeader"]
        BoxContainer["Box (Bordered Container)"]
    end
    
    subgraph "StickyHeader Components"
        TSI["ToolStatusIndicator (e.g. ✓, x)"]
        TI["ToolInfo (Name & Description)"]
        FH["FocusHint (Keyboard shortcut hint)"]
    end
    
    subgraph "BoxContainer Components"
        MPI["McpProgressIndicator (If Executing)"]
        TRD["ToolResultDisplay (Output)"]
        SIP["ShellInputPrompt (If Focused Shell)"]
    end
    
    SH --> TSI
    SH --> TI
    SH --> FH
    
    BoxContainer --> MPI
    BoxContainer --> TRD
    BoxContainer --> SIP
```
Sources: [packages/cli/src/ui/components/messages/ToolMessage.tsx:95-165]()

---

## Filtering and Visibility Logic

`ToolGroupMessage` enforces visibility rules to maintain log clarity:

1. **Internal Filtering**: In-progress operational calls (such as internal user prompts or plan mode transitions) are filtered via `isVisibleInToolGroup` [packages/cli/src/ui/components/messages/ToolGroupMessage.tsx:103-113]().
2. **Error Verbosity**: If `ui.errorVerbosity` is set to `'low'`, non-fatal or intermediate tool errors are suppressed [packages/cli/src/ui/components/messages/ToolGroupMessage.tsx:98-113]().
3. **Confirmation Queuing**: Tools awaiting user approval are hidden from the primary history stream to prevent visual duplication with the `ToolConfirmationQueue` [packages/cli/src/ui/components/messages/ToolGroupMessage.tsx:103-113]().
4. **Subagent Hierarchies**: Grouped multi-agent tool sub-routines are consolidated through `SubagentGroupDisplay` [packages/cli/src/ui/components/messages/ToolGroupMessage.tsx:19]()
5. **Compact Formatting**: High-frequency tools (`read_file`, `grep`, `ls`) utilize truncated or single-line layouts when compact mode is active [packages/cli/src/ui/components/messages/ToolGroupMessage.tsx:49-73]().

Sources: [packages/cli/src/ui/components/messages/ToolGroupMessage.tsx:49-140](), [packages/cli/src/ui/types.ts:76-97]()

---

## Markdown and Table Rendering

The `MarkdownDisplay` engine transforms raw markdown streams into structured Ink layout blocks [packages/cli/src/ui/utils/MarkdownDisplay.tsx:31-60]().

### Key Rendering Features
- **Code Highlighting**: Code blocks are processed through `colorizeCode` for syntax coloring [packages/cli/src/ui/utils/MarkdownDisplay.tsx:47-54]().
- **Table Layouts**: Markdown tables are parsed and redirected to `TableRenderer`, which calculates constraints relative to the `terminalWidth` [packages/cli/src/ui/utils/MarkdownDisplay.tsx:168-174]().
- **Unicode Utilities**: `textUtils.ts` manages safe control characters via `escapeAnsiCtrlCodes` and `stripUnsafeCharacters` [packages/cli/src/ui/utils/textUtils.ts:9-10](), [packages/cli/src/ui/utils/TableRenderer.tsx:21-21]().
- **Allocation Algorithms**: `TableRenderer` dynamically allocates column widths, handling word-break measurement and scaling when total minimum widths exceed available boundaries [packages/cli/src/ui/utils/TableRenderer.tsx:95-175]().

Sources: [packages/cli/src/ui/utils/MarkdownDisplay.tsx:31-210](), [packages/cli/src/ui/utils/TableRenderer.tsx:65-213](), [packages/cli/src/ui/utils/textUtils.ts:9-10]()

---

# Page: Chat Compression and Context Management

# Chat Compression and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/ui/commands/directoryCommand.test.tsx](packages/cli/src/ui/commands/directoryCommand.test.tsx)
- [packages/cli/src/ui/commands/directoryCommand.tsx](packages/cli/src/ui/commands/directoryCommand.tsx)
- [packages/cli/src/ui/commands/memoryCommand.test.ts](packages/cli/src/ui/commands/memoryCommand.test.ts)
- [packages/cli/src/ui/commands/memoryCommand.ts](packages/cli/src/ui/commands/memoryCommand.ts)
- [packages/cli/src/ui/commands/rewindCommand.test.tsx](packages/cli/src/ui/commands/rewindCommand.test.tsx)
- [packages/cli/src/ui/commands/rewindCommand.tsx](packages/cli/src/ui/commands/rewindCommand.tsx)
- [packages/cli/src/ui/components/ConsoleSummaryDisplay.tsx](packages/cli/src/ui/components/ConsoleSummaryDisplay.tsx)
- [packages/cli/src/ui/components/ContextSummaryDisplay.test.tsx](packages/cli/src/ui/components/ContextSummaryDisplay.test.tsx)
- [packages/cli/src/ui/components/ContextSummaryDisplay.tsx](packages/cli/src/ui/components/ContextSummaryDisplay.tsx)
- [packages/cli/src/ui/components/DetailedMessagesDisplay.test.tsx](packages/cli/src/ui/components/DetailedMessagesDisplay.test.tsx)
- [packages/cli/src/ui/components/DetailedMessagesDisplay.tsx](packages/cli/src/ui/components/DetailedMessagesDisplay.tsx)
- [packages/cli/src/ui/components/MultiFolderTrustDialog.test.tsx](packages/cli/src/ui/components/MultiFolderTrustDialog.test.tsx)
- [packages/cli/src/ui/components/MultiFolderTrustDialog.tsx](packages/cli/src/ui/components/MultiFolderTrustDialog.tsx)
- [packages/cli/src/ui/components/PermissionsModifyTrustDialog.test.tsx](packages/cli/src/ui/components/PermissionsModifyTrustDialog.test.tsx)
- [packages/cli/src/ui/components/PermissionsModifyTrustDialog.tsx](packages/cli/src/ui/components/PermissionsModifyTrustDialog.tsx)
- [packages/cli/src/ui/components/__snapshots__/DetailedMessagesDisplay.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/DetailedMessagesDisplay.test.tsx.snap)
- [packages/cli/src/ui/hooks/useIncludeDirsTrust.test.tsx](packages/cli/src/ui/hooks/useIncludeDirsTrust.test.tsx)
- [packages/cli/src/ui/hooks/useIncludeDirsTrust.tsx](packages/cli/src/ui/hooks/useIncludeDirsTrust.tsx)
- [packages/cli/src/ui/hooks/usePermissionsModifyTrust.test.ts](packages/cli/src/ui/hooks/usePermissionsModifyTrust.test.ts)
- [packages/cli/src/ui/hooks/usePermissionsModifyTrust.ts](packages/cli/src/ui/hooks/usePermissionsModifyTrust.ts)
- [packages/cli/src/ui/utils/directoryUtils.ts](packages/cli/src/ui/utils/directoryUtils.ts)
- [packages/core/src/context/contextManager.test.ts](packages/core/src/context/contextManager.test.ts)
- [packages/core/src/context/contextManager.ts](packages/core/src/context/contextManager.ts)
- [packages/core/src/services/chatRecordingService.test.ts](packages/core/src/services/chatRecordingService.test.ts)
- [packages/core/src/services/chatRecordingService.ts](packages/core/src/services/chatRecordingService.ts)
- [packages/core/src/services/chatRecordingTypes.ts](packages/core/src/services/chatRecordingTypes.ts)
- [packages/core/src/utils/historyHardening.test.ts](packages/core/src/utils/historyHardening.test.ts)
- [packages/core/src/utils/historyHardening.ts](packages/core/src/utils/historyHardening.ts)
- [packages/core/src/utils/memoryDiscovery.test.ts](packages/core/src/utils/memoryDiscovery.test.ts)
- [packages/core/src/utils/memoryDiscovery.ts](packages/core/src/utils/memoryDiscovery.ts)
- [packages/core/src/utils/sessionUtils.test.ts](packages/core/src/utils/sessionUtils.test.ts)
- [packages/core/src/utils/sessionUtils.ts](packages/core/src/utils/sessionUtils.ts)

</details>



## Purpose and Scope

This page covers how Gemini CLI manages chat history size and project context to stay within model token limits and provide relevant background information. It details:

- Automatic and forced chat history compression via `ChatCompressionService` [packages/core/src/services/chatRecordingService.ts:1-44]().
- Session recording, serialization, and client history conversion via `ChatRecordingService` and `convertSessionToClientHistory` [packages/core/src/utils/sessionUtils.ts:121-187]().
- The graph-based `ContextManager` pipeline for JIT context discovery, event-driven node updates, and rendering [packages/core/src/context/contextManager.ts:30-92]().
- Hierarchical memory loading from `GEMINI.md` and `MEMORY.md` files with physical file deduplication (`deduplicatePathsByFileIdentity`) [packages/core/src/utils/memoryDiscovery.ts:54-148]().
- Memory management commands and the UI status display (`ContextSummaryDisplay`) [packages/cli/src/ui/components/ContextSummaryDisplay.tsx:24-124]().

---

## Chat History Compression & Session Recording

As conversations expand, maintaining the full conversation history in memory risks exceeding model token limits and degrading performance. Gemini CLI combines a robust chat recording service with automatic history compression.

### `ChatRecordingService` and Session History

`ChatRecordingService` records conversation turns, tool calls, and workspace state into local session files [packages/core/src/services/chatRecordingService.ts:13-43](). When resuming sessions or passing history to the Gemini API, `convertSessionToClientHistory` converts stored messages into normalized `HistoryTurn` structures while stripping out ignored elements like slash commands, internal hook contexts, and session markers [packages/core/src/utils/sessionUtils.ts:121-187]().

| Compression Status / Artifact | Description |
| :--- | :--- |
| `COMPRESSED` | History reduction completed successfully. |
| `COMPRESSION_FAILED_INFLATED_TOKEN_COUNT` | Compression aborted because the summary plus tail exceeded original token counts. |
| `NOOP` | Token count remained below threshold; no compression needed. |
| `isResumableMessageRecord` | Filters out empty or command-only messages (`/resume`, `/clear`) to determine if a stored session contains valuable dialogue [packages/core/src/services/chatRecordingService.ts:235-236](). |

### Compression Data Flow

**Title: History Compression and Session Lifecycle**
```mermaid
sequenceDiagram
    participant GeminiClient as "GeminiClient"
    participant ChatCompressionService as "ChatCompressionService"
    participant ChatRecordingService as "ChatRecordingService"
    participant ContentGenerator as "ContentGenerator"

    GeminiClient->>ChatCompressionService: "compress(chat, promptId, force, ...)"
    ChatCompressionService->>ChatRecordingService: "recordMessage(messageRecord)"
    ChatCompressionService->>ChatCompressionService: "findCompressSplitPoint()"
    
    alt "Token Count > Threshold OR force == true"
        ChatCompressionService->>ContentGenerator: "generateContent(compressionPrompt + oldHistory)"
        ContentGenerator-->>ChatCompressionService: "summaryText"
        ChatCompressionService->>ChatCompressionService: "Assemble newHistory: summary + preservedTail"
        ChatCompressionService-->>GeminiClient: "{ newHistory, info: COMPRESSED }"
    else "Below Threshold"
        ChatCompressionService-->>GeminiClient: "{ newHistory: null, info: NOOP }"
    end
```
Sources: [packages/core/src/services/chatRecordingService.ts:1-44](), [packages/core/src/utils/sessionUtils.ts:121-187]()

---

## Hierarchical Memory and Context Discovery

Gemini CLI uses a hierarchical discovery mechanism to locate and ingest context files (`GEMINI.md` or `MEMORY.md`) across global, project, and local subdirectories [packages/core/src/utils/memoryDiscovery.ts:10-21]().

### Context Discovery & Deduplication Logic

1.  **Global Memory**: Loaded from `~/.gemini/GEMINI.md` [packages/core/src/utils/memoryDiscovery.test.ts:115-126]().
2.  **Project Memory**: Discovered by traversing upward from the working directory using `findProjectRoot` looking for boundary markers like `.git` [packages/core/src/utils/memoryDiscovery.ts:150-170](). It prioritizes `MEMORY.md` over legacy `GEMINI.md` [packages/core/src/utils/memoryDiscovery.test.ts:169-180]().
3.  **Physical Deduplication**: `deduplicatePathsByFileIdentity` inspects device (`dev`) and inode (`ino`) numbers via `fs.stat` to prevent duplicate loading on case-insensitive filesystems or when symlinks are present [packages/core/src/utils/memoryDiscovery.ts:54-148]().

**Title: Hierarchical Context Resolution Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        memoryDiscovery["memoryDiscovery.ts"]
        deduplicatePathsByFileIdentity["deduplicatePathsByFileIdentity"]
        findProjectRoot["findProjectRoot"]
        getUserProjectMemoryPaths["getUserProjectMemoryPaths"]
    end

    subgraph "FileSystem Entities"
        GlobalMemory["~/.gemini/GEMINI.md"]
        ProjectMemory["project/MEMORY.md"]
        LegacyMemory["project/GEMINI.md"]
        StatsCall["fs.stat(filePath)"]
    end

    memoryDiscovery -- "invokes" --> findProjectRoot
    memoryDiscovery -- "invokes" --> getUserProjectMemoryPaths
    getUserProjectMemoryPaths -- "checks" --> ProjectMemory
    getUserProjectMemoryPaths -- "falls back to" --> LegacyMemory
    memoryDiscovery -- "calls" --> deduplicatePathsByFileIdentity
    deduplicatePathsByFileIdentity -- "executes" --> StatsCall
    StatsCall -- "inspects" --> GlobalMemory

    style memoryDiscovery stroke-width:2px
    style deduplicatePathsByFileIdentity stroke-width:2px
```
Sources: [packages/core/src/utils/memoryDiscovery.ts:54-199](), [packages/core/src/utils/memoryDiscovery.test.ts:115-180]()

---

## The Graph-Based `ContextManager` Pipeline

The `ContextManager` acts as the orchestrator for context synchronization, JIT discovery, graph buffer management, and event subscriptions [packages/core/src/context/contextManager.ts:30-92]().

### Pipeline Architecture

*   **Master Buffer**: Manages a pristine graph state via `ContextWorkingBufferImpl` [packages/core/src/context/contextManager.ts:32-33]().
*   **Event Bus**: `ContextEventBus` processes asynchronous node modifications and updates the working buffer on processor results [packages/core/src/context/contextManager.ts:35-91]().
*   **Hot Start Calibration**: Evaluates initial nodes on startup and ensures proper synchronization before invoking `render()` [packages/core/src/context/contextManager.ts:140-150]().
*   **Render Caching**: Avoids redundant renders by hashing active node IDs and headers [packages/core/src/context/contextManager.ts:175-184]().

**Title: ContextManager Internal Architecture**
```mermaid
graph TD
    subgraph "Code Entity Space"
        ContextManager["ContextManager"]
        ContextWorkingBufferImpl["ContextWorkingBufferImpl"]
        PipelineOrchestrator["PipelineOrchestrator"]
        ContextEventBus["ContextEventBus"]
        render["render()"]
    end

    ContextManager -- "initializes" --> ContextWorkingBufferImpl
    ContextManager -- "delegates to" --> PipelineOrchestrator
    ContextManager -- "listens via" --> ContextEventBus
    ContextEventBus -- "applies results" --> ContextWorkingBufferImpl
    ContextManager -- "invokes" --> render

    style ContextManager stroke-width:2px
    style PipelineOrchestrator stroke-width:2px
```
Sources: [packages/core/src/context/contextManager.ts:30-197]()

---

## Token Counting and Budget Management

Token tracking ensures requests remain within model limits. `ContextManager` works alongside token calculators to evaluate deficits, trigger garbage collection or normalization steps, and protect high-priority nodes during rendering [packages/core/src/context/contextManager.ts:41-56]().

*   **Hysteresis Tracking**: Prevents utility call churn by monitoring deficit thresholds (`lastTriggeredDeficit`, `lastTriggeredNormalizeDeficit`) [packages/core/src/context/contextManager.ts:41-44]().
*   **Protection Reasons**: Evaluates protected node IDs against active task lists to prevent accidental pruning of critical runtime state [packages/core/src/context/contextManager.ts:185-196]().

Sources: [packages/core/src/context/contextManager.ts:30-197]()

---

## Memory Management Commands and UI Display

Users inspect and reload memory configurations via interactive slash commands and UI widgets.

| Command / Component | Associated File | Description |
| :--- | :--- | :--- |
| `/memory show` | `memoryCommand.ts` | Displays currently loaded memory contents [packages/cli/src/ui/commands/memoryCommand.ts:23-41](). |
| `/memory reload` | `memoryCommand.ts` | Refreshes memory from source files [packages/cli/src/ui/commands/memoryCommand.ts:43-82](). |
| `/memory list` | `memoryCommand.ts` | Lists active `GEMINI.md` file paths [packages/cli/src/ui/commands/memoryCommand.ts:84-102](). |
| `/memory inbox` | `memoryCommand.ts` | Opens the `InboxDialog` to review extracted skills [packages/cli/src/ui/commands/memoryCommand.ts:104-146](). |
| `ContextSummaryDisplay` | `ContextSummaryDisplay.tsx` | UI component showing active `GEMINI.md` file counts, MCP servers, IDE open files, and skills [packages/cli/src/ui/components/ContextSummaryDisplay.tsx:24-124](). |
| `/directory add` | `directoryCommand.tsx` | Adds workspace directories and refreshes context memory [packages/cli/src/ui/commands/directoryCommand.tsx:27-80](). |

Sources: [packages/cli/src/ui/commands/memoryCommand.ts:23-146](), [packages/cli/src/ui/components/ContextSummaryDisplay.tsx:24-124](), [packages/cli/src/ui/commands/directoryCommand.tsx:27-80]()

---

## Ignore System and File Filtering

File discovery services combine ignore rules to prevent irrelevant files from inflating the context window.

*   **GitIgnore Parser**: Filters files using standard `.gitignore` rules [packages/core/src/utils/memoryDiscovery.ts:150-199]().
*   **Directory Trust**: Validates folder trust and permissions before loading subdirectory memory files [packages/cli/src/ui/commands/directoryCommand.tsx:8-10]().

Sources: [packages/core/src/utils/memoryDiscovery.ts:150-199](), [packages/cli/src/ui/commands/directoryCommand.tsx:8-10]()

---

# Page: System Prompt Generation

# System Prompt Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/update_topic.eval.ts](evals/update_topic.eval.ts)
- [packages/core/src/core/__snapshots__/prompts.test.ts.snap](packages/core/src/core/__snapshots__/prompts.test.ts.snap)
- [packages/core/src/core/prompts.test.ts](packages/core/src/core/prompts.test.ts)
- [packages/core/src/core/prompts.ts](packages/core/src/core/prompts.ts)
- [packages/core/src/prompts/promptProvider.test.ts](packages/core/src/prompts/promptProvider.test.ts)
- [packages/core/src/prompts/promptProvider.ts](packages/core/src/prompts/promptProvider.ts)
- [packages/core/src/prompts/snippets.legacy.ts](packages/core/src/prompts/snippets.legacy.ts)
- [packages/core/src/prompts/snippets.ts](packages/core/src/prompts/snippets.ts)
- [packages/core/src/tools/tool-names.ts](packages/core/src/tools/tool-names.ts)

</details>



This page documents the internal architecture and runtime assembly of system prompts within the Gemini CLI core package. It covers the `PromptProvider` class [packages/core/src/prompts/promptProvider.ts:43](), `SystemPromptOptions` structures [packages/core/src/prompts/snippets.ts:43](), modular prompt snippets (`snippets.ts` [packages/core/src/prompts/snippets.ts:1]() and `snippets.legacy.ts` [packages/core/src/prompts/snippets.legacy.ts:1]()), hierarchical memory integration, approval mode adaptations, and environment variable overrides.

For details on policy enforcement, see [Security and Approval System (5.5)](). For memory file discovery (`GEMINI.md`), see [Built-in Tools (3.4)]().

---

## Code Entity Map

The following diagram bridges natural language concepts with code entities, illustrating how classes, functions, and files collaborate to construct prompts.

```mermaid
graph TD
    EP["packages/core/src/core/prompts.ts\ngetCoreSystemPrompt()"]
    PP["packages/core/src/prompts/promptProvider.ts\nPromptProvider"]
    SN["packages/core/src/prompts/snippets.ts\ngetCoreSystemPrompt()"]
    SL["packages/core/src/prompts/snippets.legacy.ts\ngetCoreSystemPrompt()"]
    UT["packages/core/src/prompts/utils.ts\nresolvePathFromEnv()"]
    CFG["packages/core/src/config/config.ts\nConfig"]
    AM["packages/core/src/policy/types.ts\nApprovalMode"]
    MDLS["packages/core/src/config/models.ts\nsupportsModernFeatures()"]
    MEM["packages/core/src/tools/memoryTool.ts\ngetAllGeminiMdFilenames()"]
    MCPT["packages/core/src/tools/mcp-tool.ts\nDiscoveredMCPTool"]
    TN["packages/core/src/tools/tool-names.ts\nUPDATE_TOPIC_TOOL_NAME"]

    EP -->|"delegates to"| PP
    PP -->|"reads context from"| CFG
    PP -->|"selects modern"| SN
    PP -->|"selects legacy"| SL
    PP -->|"uses"| UT
    PP -->|"checks"| AM
    PP -->|"calls"| MDLS
    PP -->|"calls"| MEM
    PP -->|"instanceof check"| MCPT
    SN -->|"references constants"| TN
```

Sources: [packages/core/src/core/prompts.ts:1-42](), [packages/core/src/prompts/promptProvider.ts:43-261](), [packages/core/src/prompts/snippets.ts:1-130](), [packages/core/src/tools/tool-names.ts:1-165]()

---

## Generation Flow

The prompt assembly execution path maps natural intent (constructing agent instructions) directly to concrete method invocations across core modules.

```mermaid
flowchart TD
    START["PromptProvider.getCoreSystemPrompt()"]
    ENV["resolvePathFromEnv()\nGEMINI_SYSTEM_MD"]
    MODELCHECK["supportsModernFeatures()\nselects snippets.ts or snippets.legacy.ts"]
    FILEOVERRIDE{"GEMINI_SYSTEM_MD\nset and not disabled?"}
    READFILE["fs.readFileSync()\n+ applySubstitutions()"]
    GATHER["Gather context:\n- getApprovalMode()\n- getSkillManager()\n- toolRegistry"]
    BUILDOPTS["Build SystemPromptOptions\nvia withSection()"]
    COMPOSE["activeSnippets.getCoreSystemPrompt()"]
    SHELL["activeSnippets.renderFinalShell()"]
    SANITIZE["sanitizedPrompt = finalPrompt.replace()"]
    WRITEBACK["maybeWriteSystemMd()\nGEMINI_WRITE_SYSTEM_MD"]
    RETURN["return sanitizedPrompt"]

    START --> ENV
    ENV --> MODELCHECK
    MODELCHECK --> FILEOVERRIDE
    FILEOVERRIDE -->|"yes"| READFILE
    FILEOVERRIDE -->|"no"| GATHER
    READFILE --> SHELL
    GATHER --> BUILDOPTS
    BUILDOPTS --> COMPOSE
    COMPOSE --> SHELL
    SHELL --> SANITIZE
    SANITIZE --> WRITEBACK
    WRITEBACK --> RETURN
```

Sources: [packages/core/src/prompts/promptProvider.ts:47-231]()

---

## Entry Point

The public API for prompt generation resides in [packages/core/src/core/prompts.ts:1-42](). It exposes functions that forward calls to `PromptProvider`:

| Function | Purpose |
|---|---|
| `getCoreSystemPrompt(config, userMemory?, interactiveOverride?, topicUpdateNarrationOverride?)` | Constructs the primary system prompt [packages/core/src/core/prompts.ts:23-35]() |
| `getCompressionPrompt(config)` | Constructs the system prompt used during history compression [packages/core/src/core/prompts.ts:40-42]() |

Sources: [packages/core/src/core/prompts.ts:23-42]()

---

## PromptProvider

`PromptProvider` in [packages/core/src/prompts/promptProvider.ts:43-261]() handles context aggregation and template dispatch through three main phases:

### Phase 1: Context Gathering

It reads execution parameters from `Config`:
- `context.config.getApprovalMode()` [packages/core/src/prompts/promptProvider.ts:59-60]()
- `context.config.getSkillManager().getSkills()` [packages/core/src/prompts/promptProvider.ts:63]()
- `context.toolRegistry.getAllToolNames()` [packages/core/src/prompts/promptProvider.ts:64]()
- `context.config.getActiveModel()` [packages/core/src/prompts/promptProvider.ts:73-80]()
- `context.config.storage.getProjectTempTrackerDir()` [packages/core/src/prompts/promptProvider.ts:85-87]()

Sources: [packages/core/src/prompts/promptProvider.ts:47-94]()

### Phase 2: Template File Override

If `GEMINI_SYSTEM_MD` is set in the environment, `PromptProvider` bypasses standard snippet assembly and reads the designated markdown file directly, running `applySubstitutions()` on its contents [packages/core/src/prompts/promptProvider.ts:111-132]().

Sources: [packages/core/src/prompts/promptProvider.ts:111-132]()

### Phase 3: Standard Composition

When no file override is active, `SystemPromptOptions` is populated and sent to `activeSnippets.getCoreSystemPrompt(options)` [packages/core/src/prompts/promptProvider.ts:142-211](). Sections are conditionally guarded by `withSection()` [packages/core/src/prompts/promptProvider.ts:248-254]().

Sources: [packages/core/src/prompts/promptProvider.ts:142-211]()

---

## Snippet Modules: Modern vs. Legacy

Prompt rendering behavior branches based on `supportsModernFeatures()` evaluation [packages/core/src/prompts/promptProvider.ts:81-82]().

| Feature | Modern (`snippets.ts`) | Legacy (`snippets.legacy.ts`) |
|---|---|---|
| Preamble | Explicit role and mode definition [packages/core/src/prompts/snippets.ts:183-196]() | Compact legacy preamble [packages/core/src/prompts/snippets.legacy.ts:168-173]() |
| Core Mandates | Security, Context Efficiency, Engineering Standards [packages/core/src/prompts/snippets.ts:198-239]() | Basic bullet points [packages/core/src/prompts/snippets.legacy.ts:175-189]() |
| Sub-agents | XML `<available_subagents>` block [packages/core/src/prompts/snippets.ts:241-255]() | Markdown list format [packages/core/src/prompts/snippets.legacy.ts:223-233]() |
| Plan Mode | Adaptive workflow [packages/core/src/prompts/snippets.ts:371-420]() | Phased workflow [packages/core/src/prompts/snippets.legacy.ts:333-379]() |

Sources: [packages/core/src/prompts/promptProvider.ts:73-82](), [packages/core/src/prompts/snippets.ts:136-164](), [packages/core/src/prompts/snippets.legacy.ts:121-150]()

---

## SystemPromptOptions and Sections

`SystemPromptOptions` [packages/core/src/prompts/snippets.ts:43-56]() maps directly to subsection renderer functions.

```mermaid
graph LR
    OPTS["SystemPromptOptions"]
    OPTS --> P["preamble → renderPreamble()"]
    OPTS --> CM["coreMandates → renderCoreMandates()"]
    OPTS --> SA["subAgents → renderSubAgents()"]
    OPTS --> AS["agentSkills → renderAgentSkills()"]
    OPTS --> HC["hookContext → renderHookContext()"]
    OPTS --> PW["primaryWorkflows → renderPrimaryWorkflows()"]
    OPTS --> PLN["planningWorkflow → renderPlanningWorkflow()"]
    OPTS --> TT["taskTracker → renderTaskTracker()"]
    OPTS --> OG["operationalGuidelines → renderOperationalGuidelines()"]
    OPTS --> IY["interactiveYoloMode → renderInteractiveYoloMode()"]
    OPTS --> SB["sandbox → renderSandbox()"]
    OPTS --> GR["gitRepo → renderGitRepo()"]
    FINAL["renderFinalShell()"]
    OPTS -.-> FINAL
```

Sources: [packages/core/src/prompts/snippets.ts:136-164]()

---

## Topic Update Narration

The `update_topic` tool (`UPDATE_TOPIC_TOOL_NAME`) allows the agent to report activity updates [evals/update_topic.eval.ts:17-22](). When `topicUpdateNarration` is enabled [packages/core/src/prompts/promptProvider.ts:65-67](), narration instructions are injected into Core Mandates and Operational Guidelines.

Sources: [evals/update_topic.eval.ts:12-118](), [packages/core/src/prompts/snippets.ts:13-15](), [packages/core/src/prompts/promptProvider.ts:65-67]()

---

## ApprovalMode Effects on the Prompt

`ApprovalMode` modifies prompt sections:

```mermaid
flowchart TD
    AM["ApprovalMode"]
    DEF["DEFAULT\nPrimary Workflows"]
    PLAN["PLAN\nPlanning Workflow + XML Tool List"]
    YOLO["YOLO\nAutonomous Mode YOLO Section"]

    AM --> DEF
    AM --> PLAN
    AM --> YOLO
```

Sources: [packages/core/src/prompts/promptProvider.ts:59-106]()

---

## User Memory and Hierarchical Memory

`renderFinalShell()` appends flat string memory or hierarchical memory structures (`global`, `extension`, `project`) wrapped in XML tags [packages/core/src/prompts/snippets.ts:169-179](). When `hasHierarchicalMemory = true`, conflict resolution mandates are injected [packages/core/src/prompts/snippets.ts:233-238]().

Sources: [packages/core/src/prompts/snippets.ts:532-579](), [packages/core/src/prompts/promptProvider.ts:135-140]()

---

## Environment Variable Overrides

| Variable | Values | Effect |
|---|---|---|
| `GEMINI_SYSTEM_MD` | `true`, `1`, or path | Overrides standard composition with file read [packages/core/src/prompts/promptProvider.ts:111-115]() |
| `GEMINI_WRITE_SYSTEM_MD` | `true` or `1` | Writes generated prompt to default path [packages/core/src/prompts/promptProvider.ts:220]() |
| `SANDBOX` | `'macos-seatbelt'`, `'generic'` | Injects sandbox restrictions [packages/core/src/prompts/snippets.ts:498-512]() |

Sources: [packages/core/src/prompts/promptProvider.ts:111-132](), [packages/core/src/prompts/snippets.ts:498-512]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extensions/index.md](docs/extensions/index.md)
- [packages/cli/src/commands/extensions/configure.test.ts](packages/cli/src/commands/extensions/configure.test.ts)
- [packages/cli/src/commands/extensions/configure.ts](packages/cli/src/commands/extensions/configure.ts)
- [packages/cli/src/commands/extensions/utils.ts](packages/cli/src/commands/extensions/utils.ts)
- [packages/cli/src/config/extension-manager-agents.test.ts](packages/cli/src/config/extension-manager-agents.test.ts)
- [packages/cli/src/config/extension-manager-hydration.test.ts](packages/cli/src/config/extension-manager-hydration.test.ts)
- [packages/cli/src/config/extension-manager-scope.test.ts](packages/cli/src/config/extension-manager-scope.test.ts)
- [packages/cli/src/config/extensions/extensionSettings.test.ts](packages/cli/src/config/extensions/extensionSettings.test.ts)
- [packages/cli/src/config/extensions/extensionSettings.ts](packages/cli/src/config/extensions/extensionSettings.ts)
- [packages/cli/src/ui/components/views/ExtensionsList.test.tsx](packages/cli/src/ui/components/views/ExtensionsList.test.tsx)
- [packages/cli/src/ui/components/views/ExtensionsList.tsx](packages/cli/src/ui/components/views/ExtensionsList.tsx)
- [packages/core/src/utils/filesearch/crawlCache.test.ts](packages/core/src/utils/filesearch/crawlCache.test.ts)
- [packages/core/src/utils/filesearch/crawlCache.ts](packages/core/src/utils/filesearch/crawlCache.ts)
- [packages/test-utils/src/file-system-test-helpers.ts](packages/test-utils/src/file-system-test-helpers.ts)

</details>



This section covers advanced features and extensibility mechanisms designed for power users and developers. These topics enable deep customization of Gemini CLI behavior through extensions, MCP servers, hooks, and programmatic integration patterns. For basic configuration and usage, see [Getting Started](#2) and [User Guide](#3). For internal system architecture details, see [Core Systems](#4).

## Architecture Overview

The advanced systems are orchestrated primarily through the `Config` class, which acts as a dependency injection container. The extension and MCP systems enable external capabilities by registering tools, prompts, and resources into core registries.

### Settings Precedence and Merging

The final configuration is a result of a hierarchical merge of multiple sources. The system gathers configurations from system, user, and workspace levels, resolving environment variables and secret tokens within the objects.

### Settings Merge Hierarchical Resolution
```mermaid
graph TB
    subgraph "Layer 1 (lowest priority)"
        Schema["SchemaDefaults"]
    end
    subgraph "Layer 2"
        SysDef["SystemDefaults"]
    end
    subgraph "Layer 3"
        UserSettings["UserSettings"]
    end
    subgraph "Layer 4"
        WorkspaceSettings["WorkspaceSettings"]
    end
    subgraph "Post-merge overlays"
        EnvVars["EnvironmentVariableExpansion"]
        CLIArgs["CLIArgsOverrides"]
    end
    subgraph "Output"
        MergedSettings["MergedSettings"]
        ConfigClass["Config"]
    end

    Schema --> Merger["customDeepMerge"]
    SysDef --> Merger
    UserSettings --> EnvVars
    WorkspaceSettings --> EnvVars
    EnvVars --> Merger
    Merger --> MergedSettings
    CLIArgs -.->|"runtime override"| MergedSettings
    MergedSettings --> ConfigClass
```
Sources: [packages/core/src/tools/mcp-client.ts:88-88](), [packages/cli/src/config/extension.test.ts:32-36](), [packages/cli/src/config/extension.test.ts:218-220]()

---

## 5.1. Extension System

Extensions package prompts, MCP servers, custom commands, themes, hooks, sub-agents, and agent skills into a shareable format. The `ExtensionManager` [packages/cli/src/config/extension-manager.ts:49-49]() orchestrates the discovery, installation, integrity verification, and lifecycle management of extensions across user and workspace scopes.

For detailed documentation on architecture, discovery, loading, lifecycle, installation, updates, and contribution points, see [Extension System](#5.1).

### Extension Management Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ExtMgr["ExtensionManager"]
        Installer["ExtensionInstaller"]
        Storage["ExtensionStorage"]
    end
    subgraph "CodeEntitySpace"
        ExtensionManagerClass["ExtensionManager_packages/cli/src/config/extension-manager.ts"]
        ExtensionStorageClass["ExtensionStorage_packages/cli/src/config/extensions/storage.ts"]
        GitHubFetcher["fetchReleaseFromGithub_packages/cli/src/config/extensions/github.ts"]
    end

    ExtMgr --> ExtensionManagerClass
    Installer --> GitHubFetcher
    Storage --> ExtensionStorageClass
```
Sources: [packages/cli/src/config/extension-manager.ts:49-49](), [packages/cli/src/config/extensions/storage.ts:1-25]()

---

## 5.2. Extension Configuration and Variables

Extensions define required configuration in manifests via `ExtensionConfig` [packages/cli/src/config/extension.ts:24-49](). Settings can be scoped to user or workspace levels, storing sensitive tokens securely using `KeychainTokenStorage` [packages/cli/src/config/extensions/extensionSettings.ts:16-16]() and non-sensitive variables in `.env` files managed by `maybePromptForSettings` [packages/cli/src/config/extensions/extensionSettings.ts:62-68]().

For detailed documentation on manifests, `.env` files, variable resolution, hydration, consent, and settings management, see [Extension Configuration and Variables](#5.2).

Sources: [packages/cli/src/config/extensions/extensionSettings.ts:1-213](), [packages/cli/src/config/extension.ts:24-49]()

---

## 5.3. MCP Server Management

The Model Context Protocol (MCP) integration allows the CLI to connect to external tool and resource providers. The `McpClientManager` [packages/core/src/tools/mcp-client-manager.ts:37-37]() coordinates multiple `McpClient` [packages/core/src/tools/mcp-client.ts:152-152]() instances across Stdio, Server-Sent Events (SSE), and Streamable HTTP transports [packages/core/src/tools/mcp-client.ts:16-23]().

### MCP Client and Tool Registry Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Manager["McpClientManager"]
        Client["McpClient"]
        Registry["ToolRegistry"]
    end
    subgraph "CodeEntitySpace"
        McpMgrClass["McpClientManager_packages/core/src/tools/mcp-client-manager.ts"]
        McpClientClass["McpClient_packages/core/src/tools/mcp-client.ts"]
        ToolRegClass["ToolRegistry_packages/core/src/tools/tool-registry.ts"]
    end

    Manager --> McpMgrClass
    Client --> McpClientClass
    Registry --> ToolRegClass
```
Sources: [packages/core/src/tools/mcp-client-manager.ts:37-37](), [packages/core/src/tools/mcp-client.ts:152-152](), [packages/core/src/tools/tool-registry.ts:231-231]()

For detailed documentation on `McpClientManager`, `McpClient`, transport types, OAuth authentication providers, token storage, dynamic updates, and the resource system, see [MCP Server Management](#5.3).

Sources: [packages/core/src/tools/mcp-client-manager.ts:37-97](), [packages/core/src/tools/mcp-client.ts:16-152]()

---

## 5.4. Telemetry and Observability

To monitor performance, usage patterns, and errors, the CLI integrates observability mechanisms including `ClearcutLogger` for event logging and OpenTelemetry connectors. These systems respect strict user privacy settings and anonymize telemetry payloads.

For detailed documentation on `ClearcutLogger`, OpenTelemetry integration, metrics, event logging, telemetry configuration, and performance/memory monitoring, see [Telemetry and Observability](#5.4).

Sources: [packages/core/src/utils/debugLogger.ts:1-50]()

---

## 5.5. Security and Approval System

The security architecture prevents unauthorized tool execution and safeguards local file integrity. The `PolicyEngine` evaluates rule-based policies and approval modes (DEFAULT, AUTO_EDIT, YOLO) [packages/core/src/tools/tools.ts:170-170](), while folder trust and gitignore safety mechanisms guard workspace operations.

For detailed documentation on `PolicyEngine`, policy rules, approval modes, confirmation flows, checker systems, trust management, folder trust, and gitignore safety, see [Security and Approval System](#5.5).

Sources: [packages/core/src/tools/tools.ts:170-219]()

---

## 5.6. Model Configuration and Routing

Model selection and routing are governed by services that evaluate availability, quotas, and capability requirements. The `ModelRouterService` and `ModelAvailabilityService` handle fallback strategies and route requests between cloud models and local LiteRT-LM instances.

For detailed documentation on model selection, `ModelRouterService`, `ModelAvailabilityService`, quota handling, fallback strategies, and local LiteRT-LM routing, see [Model Configuration and Routing](#5.6).

Sources: [packages/core/src/services/modelRouterService.ts:1-50]()

---

## 5.7. Hooks System

The hooks system provides event-driven extension points throughout the agent lifecycle, such as before/after tool execution or session initialization. Hooks can be registered statically via extension configurations or dynamically at runtime.

For detailed documentation on hook lifecycle events, hook registration, execution, and integration with extensions, see [Hooks System](#5.7).

Sources: [packages/core/src/hooks/index.ts:1-22]()

---

## 5.8. A2A Server and Agent Protocol

The Agent-to-Agent (A2A) server enables multi-agent coordination and communication. It implements the Agent Client Protocol (ACP) to allow remote agents, IDE plugins, and peer instances to exchange messages and delegate tasks.

For detailed documentation on the Agent-to-Agent server, ACP integration, protocol implementation, and agent communication patterns, see [A2A Server and Agent Protocol](#5.8).

Sources: [packages/core/src/a2a/index.ts:1-30]()

---

## 5.9. SDK and Programmatic API

The `@google/gemini-cli-sdk` package exposes the internal capabilities of the Gemini CLI as a programmatic library. Using classes like `GeminiCliAgent` and `GeminiCliSession`, developers can embed CLI features, custom tools, and agent loops into external applications.

For detailed documentation on `@google/gemini-cli-sdk`, `GeminiCliAgent`, `GeminiCliSession`, programmatic tool use, and embedding CLI capabilities, see [SDK and Programmatic API](#5.9).

Sources: [packages/sdk/src/index.ts:1-11]()

---

## 5.10. Browser Agent

The browser automation agent enables the CLI to interact with web applications through visual tools and Chrome DevTools Protocol integration. Managed by `BrowserManager` and `chrome-devtools-mcp`, it provides screenshot capabilities, DOM inspection, and automated browser interaction under strict user consent controls.

For detailed documentation on the browser automation agent, `BrowserManager`, `chrome-devtools-mcp` integration, visual tools, and the browser consent flow, see [Browser Agent](#5.10).

Sources: [packages/core/src/browser/browserManager.ts:1-50]()

---

## 5.11. DevTools and Debugging

The `@google/gemini-cli-devtools` package provides inspection utilities for network traffic, console logs, and internal state. It features a WebSocket server architecture that connects debugging clients to running CLI sessions.

For detailed documentation on `@google/gemini-cli-devtools`, the network/console inspector, WebSocket server architecture, and how to enable devtools for debugging, see [DevTools and Debugging](#5.11).

Sources: [packages/devtools/src/index.ts:1-30]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/extensions/install.test.ts](packages/cli/src/commands/extensions/install.test.ts)
- [packages/cli/src/commands/extensions/install.ts](packages/cli/src/commands/extensions/install.ts)
- [packages/cli/src/commands/extensions/link.ts](packages/cli/src/commands/extensions/link.ts)
- [packages/cli/src/commands/extensions/new.test.ts](packages/cli/src/commands/extensions/new.test.ts)
- [packages/cli/src/commands/extensions/new.ts](packages/cli/src/commands/extensions/new.ts)
- [packages/cli/src/commands/extensions/update.ts](packages/cli/src/commands/extensions/update.ts)
- [packages/cli/src/config/extension-manager-permissions.test.ts](packages/cli/src/config/extension-manager-permissions.test.ts)
- [packages/cli/src/config/extension-manager.test.ts](packages/cli/src/config/extension-manager.test.ts)
- [packages/cli/src/config/extension-manager.ts](packages/cli/src/config/extension-manager.ts)
- [packages/cli/src/config/extension.test.ts](packages/cli/src/config/extension.test.ts)
- [packages/cli/src/config/extension.ts](packages/cli/src/config/extension.ts)
- [packages/cli/src/config/extensions/extensionUpdates.test.ts](packages/cli/src/config/extensions/extensionUpdates.test.ts)
- [packages/cli/src/config/extensions/github.test.ts](packages/cli/src/config/extensions/github.test.ts)
- [packages/cli/src/config/extensions/github.ts](packages/cli/src/config/extensions/github.ts)
- [packages/cli/src/config/extensions/github_fetch.test.ts](packages/cli/src/config/extensions/github_fetch.test.ts)
- [packages/cli/src/config/extensions/github_fetch.ts](packages/cli/src/config/extensions/github_fetch.ts)
- [packages/cli/src/config/extensions/update.test.ts](packages/cli/src/config/extensions/update.test.ts)
- [packages/cli/src/config/extensions/update.ts](packages/cli/src/config/extensions/update.ts)
- [packages/cli/src/ui/commands/extensionsCommand.test.ts](packages/cli/src/ui/commands/extensionsCommand.test.ts)
- [packages/cli/src/ui/commands/extensionsCommand.ts](packages/cli/src/ui/commands/extensionsCommand.ts)
- [packages/cli/src/ui/components/shared/SearchableList.test.tsx](packages/cli/src/ui/components/shared/SearchableList.test.tsx)
- [packages/cli/src/ui/components/shared/SearchableList.tsx](packages/cli/src/ui/components/shared/SearchableList.tsx)
- [packages/cli/src/ui/components/views/ExtensionDetails.test.tsx](packages/cli/src/ui/components/views/ExtensionDetails.test.tsx)
- [packages/cli/src/ui/components/views/ExtensionDetails.tsx](packages/cli/src/ui/components/views/ExtensionDetails.tsx)
- [packages/cli/src/ui/components/views/ExtensionRegistryView.test.tsx](packages/cli/src/ui/components/views/ExtensionRegistryView.test.tsx)
- [packages/cli/src/ui/components/views/ExtensionRegistryView.tsx](packages/cli/src/ui/components/views/ExtensionRegistryView.tsx)
- [packages/cli/src/ui/hooks/useExtensionUpdates.ts](packages/cli/src/ui/hooks/useExtensionUpdates.ts)
- [packages/cli/src/ui/state/extensions.ts](packages/cli/src/ui/state/extensions.ts)
- [packages/cli/src/utils/retry.test.ts](packages/cli/src/utils/retry.test.ts)
- [packages/cli/src/utils/retry.ts](packages/cli/src/utils/retry.ts)

</details>



## Purpose and Scope

The Extension System provides a modular architecture for extending Gemini CLI functionality through third-party packages. Extensions package prompts, MCP servers, custom commands, themes, hooks, sub-agents, and agent skills into a familiar and user-friendly format [packages/cli/src/config/extension.ts:24-49](). This document covers the extension architecture, discovery, loading, lifecycle, installation, updates, and contribution points.

For MCP server management details beyond extension-provided servers, see [MCP Server Management](5.3). For extension configuration and variable resolution specifics, see [Extension Configuration and Variables](5.2).

---

## Extension Architecture

The Extension System is built around the `ExtensionManager` class, which implements the `ExtensionLoader` interface defined in the core package [packages/cli/src/config/extension-manager.ts:105-139](). Extensions are discovered from the user's extensions directory and loaded during CLI initialization.

### Core Components

The following diagram illustrates how physical files in the filesystem space map to runtime code objects in the code entity space.

**Diagram: Entity Mapping: Files to Code Objects**
```mermaid
graph TB
    subgraph "Filesystem Space"
        JSONFile["gemini-extension.json<br/>(ExtensionConfig)"]
        MetaFile[".gemini-extension-install.json<br/>(ExtensionInstallMetadata)"]
        EnvFile[".env / .env.workspace<br/>(Extension Settings)"]
    end

    subgraph "Code Entity Space (@google/gemini-cli)"
        Mgr["ExtensionManager<br/>(extension-manager.ts)"]
        Loader["ExtensionLoader<br/>(core base class)"]
        Enablement["ExtensionEnablementManager<br/>(extensionEnablement.ts)"]
        RuntimeObj["GeminiCLIExtension<br/>(Runtime Instance)"]
        Storage["ExtensionStorage<br/>(storage.ts)"]
    end

    subgraph "System Capabilities"
        MCP["MCPServerConfig"]
        Skills["Agent Skills"]
        Themes["CustomTheme"]
    end

    Mgr -->|"inherits"| Loader
    Mgr -->|"uses"| Enablement
    Mgr -->|"uses"| Storage
    
    JSONFile -->|"parsed into"| RuntimeObj
    MetaFile -->|"parsed into"| RuntimeObj
    EnvFile -->|"hydrates"| RuntimeObj
    
    Mgr -->|"manages"| RuntimeObj
    
    RuntimeObj -->|"registers"| MCP
    RuntimeObj -->|"provides"| Skills
    RuntimeObj -->|"activates"| Themes
```
Sources: [packages/cli/src/config/extension-manager.ts:105-139](), [packages/cli/src/config/extension.ts:24-49](), [packages/cli/src/config/extension-manager.ts:121-123](), [packages/cli/src/config/extension-manager.ts:66]()

### Extension Manager Responsibilities

The `ExtensionManager` class handles:
- **Discovery**: Scanning the extensions directory for installed extensions [packages/cli/src/config/extension-manager.ts:517-537]().
- **Loading**: Reading and parsing `gemini-extension.json` configuration files [packages/cli/src/config/extension-manager.ts:824-876]().
- **Validation**: Checking extension names, configuration validity, and security constraints [packages/cli/src/config/extension-manager.ts:183-210]().
- **Hydration**: Resolving variables like `${extensionPath}` and environment variables in configuration [packages/cli/src/config/extension-manager.ts:706-712]().
- **Lifecycle**: Starting, stopping, and restarting extensions [packages/cli/src/config/extension-manager.ts:803-809]().
- **Installation**: Cloning from git, downloading from GitHub releases, or linking local paths [packages/cli/src/config/extension-manager.ts:212-300]().
- **Security**: Enforcing allowlists, blocklists, and trust boundaries [packages/cli/src/config/extension-manager.ts:183-210]().

Sources: [packages/cli/src/config/extension-manager.ts:105-139](), [packages/cli/src/config/extension-manager.ts:183-210](), [packages/cli/src/config/extension-manager.ts:517-537](), [packages/cli/src/config/extension-manager.ts:706-712](), [packages/cli/src/config/extension-manager.ts:803-876]()

---

## Extension Configuration Format

Extensions are defined by a `gemini-extension.json` file at their root directory. This file specifies metadata and capabilities.

### Configuration Schema

```typescript
// ExtensionConfig interface defined in extension.ts
export interface ExtensionConfig {
  name: string;                          // Extension identifier (kebab-case)
  version: string;                       // Semantic version
  mcpServers?: Record<string, MCPServerConfig>;  // MCP server definitions
  contextFileName?: string | string[];   // Context files to include
  excludeTools?: string[];               // Tools to exclude from AI access
  settings?: ExtensionSetting[];         // User-configurable settings
  themes?: CustomTheme[];                // Custom UI themes contributed by this extension
  plan?: {                               // Planning features configuration
    directory?: string;                  // Directory where planning artifacts are stored
  };
  migratedTo?: string;                   // Used to migrate an extension to a new repository source
}
```
Sources: [packages/cli/src/config/extension.ts:24-49]()

---

## Installation Methods

Extensions can be installed from multiple sources, each with different metadata and update capabilities. The `inferInstallMetadata` function determines the type based on the source string [packages/cli/src/config/extension-manager.ts:1016-1050]().

### Installation Type Mapping

| Type | Source Description | Update Mechanism |
|------|--------------------|------------------|
| `git` | Git repository URL | `git fetch` / `git checkout` [packages/cli/src/config/extensions/github.ts:31-80]() |
| `github-release` | GitHub repo shorthand | Download and extract assets [packages/cli/src/config/extensions/github.ts:301-315]() |
| `local` | Local filesystem path | Manual or version check [packages/cli/src/config/extensions/github.ts:175-198]() |
| `link` | Symlinked local path | Immediate updates to source |

Sources: [packages/cli/src/config/extension-manager.ts:212-300](), [packages/cli/src/config/extensions/github.ts:31-80]()

### Installation Process Flow

The installation pipeline bridges user commands in Natural Language Space to internal code functions and verification services.

**Diagram: Installation and Trust Pipeline**
```mermaid
graph TB
    subgraph "Natural Language & Command Space"
        UserCmd["gemini extensions install source<br/>(CLI Command / Slash Command)"]
    end

    subgraph "Code Entity Space (@google/gemini-cli)"
        Handler["handleInstall()<br/>(packages/cli/src/commands/extensions/install.ts)"]
        Infer["inferInstallMetadata()<br/>(extension-manager.ts)"]
        Trust["isWorkspaceTrusted()<br/>(trustedFolders.ts)"]
        Discovery["FolderTrustDiscoveryService.discover()<br/>(FolderTrustDiscoveryService)"]
        Mgr["ExtensionManager<br/>(extension-manager.ts)"]
        Inst["installOrUpdateExtension()<br/>(extension-manager.ts)"]
    end

    UserCmd --> Handler
    Handler --> Infer
    Infer --> Trust
    Trust -->|"Untrusted Path"| Discovery
    Trust -->|"Trusted Path"| Mgr
    Discovery -->|"User Consents"| Mgr
    Mgr --> Inst
```
Sources: [packages/cli/src/commands/extensions/install.ts:43-169](), [packages/cli/src/config/extension-manager.ts:1016-1050]()

1. **Inference**: System infers installation type and metadata from the source string via `inferInstallMetadata` [packages/cli/src/commands/extensions/install.ts:46-50]().
2. **Workspace Trust**: For local/linked extensions, checks if the path is trusted via `isWorkspaceTrusted`. If not, prompts the user with a discovery summary from `FolderTrustDiscoveryService` [packages/cli/src/commands/extensions/install.ts:59-143]().
3. **Source Acquisition**:
   - **Git**: Clones using `simple-git`, injecting GitHub tokens via `getGitHubToken()` if available [packages/cli/src/config/extensions/github.ts:31-80]().
   - **GitHub Release**: Fetches latest or specific release data via `fetchReleaseFromGithub` and downloads assets [packages/cli/src/config/extensions/github.ts:135-168]().
4. **Consent**: Displays `INSTALL_WARNING_MESSAGE` regarding security risks via `maybeRequestConsentOrFail` [packages/cli/src/config/extension-manager.ts:64]().
5. **Settings Setup**: Prompts for required extension settings using `maybePromptForSettings` [packages/cli/src/config/extensions/extensionSettings.ts:62-137]().
6. **Persistence**: Writes `INSTALL_METADATA_FILENAME` to the extension directory using `loadInstallMetadata` to verify [packages/cli/src/config/extension.ts:57-69]().

Sources: [packages/cli/src/commands/extensions/install.ts:43-169](), [packages/cli/src/config/extension-manager.ts:178-455](), [packages/cli/src/config/extensions/github.ts:31-168](), [packages/cli/src/config/extensions/extensionSettings.ts:62-137](), [packages/cli/src/config/extension.ts:57-69]()

---

## Extension Lifecycle

Extensions follow a managed lifecycle controlled by the `ExtensionManager`.

### Activation and Reloading

Extensions are loaded during `loadExtensions()` [packages/cli/src/config/extension-manager.ts:517-537](). If experimental extension reloading is enabled, the CLI can hot-reload extensions without a full restart [packages/cli/src/ui/commands/extensionsCommand.ts:155-240]().

The `/extensions reload` slash command triggers `restartExtension()`, which unloads and re-loads the extension from disk [packages/cli/src/ui/commands/extensionsCommand.ts:222](). This process involves calling `reloadSkills()` and reloading the agent registry to ensure all contributed capabilities are refreshed [packages/cli/src/ui/commands/extensionsCommand.ts:239-240]().

Sources: [packages/cli/src/config/extension-manager.ts:517-537](), [packages/cli/src/config/extension-manager.ts:803-809](), [packages/cli/src/ui/commands/extensionsCommand.ts:155-240]()

---

## Extension Settings and Variables

Extensions use a tiered settings system with support for sensitive data.

### Settings Management

- **Scopes**: `USER` (stored in `~/.gemini/extensions/<name>/.env`) and `WORKSPACE` (stored in `.gemini-extension-settings.json` in the current project) [packages/cli/src/config/extensions/extensionSettings.ts:19-22]() [packages/cli/src/config/extensions/extensionSettings.ts:48-60]().
- **Sensitivity**: Settings marked `sensitive: true` are stored in the system keychain using `KeychainTokenStorage` [packages/cli/src/config/extensions/extensionSettings.ts:118-120]().
- **Merging**: `getEnvContents` merges user and workspace settings, with workspace taking precedence [packages/cli/src/config/extensions/extensionSettings.ts:205-227]().

### Variable Hydration

Config strings are hydrated using `recursivelyHydrateStrings` with a context including `extensionPath`, `workspacePath`, and environment variables [packages/cli/src/config/extension-manager.ts:706-712]() [packages/cli/src/config/extensions/variables.ts:70-73]().

Sources: [packages/cli/src/config/extensions/extensionSettings.ts:19-227](), [packages/cli/src/config/extensions/variables.ts:50-79](), [packages/cli/src/config/extension-manager.ts:706-712]()

---

## Security and Trust Model

1. **Allowlists**: `security.allowedExtensions` regex patterns restrict installation sources [packages/cli/src/config/extension-manager.ts:183-201]().
2. **Git Restriction**: `security.blockGitExtensions` can disable remote git installations [packages/cli/src/config/extension-manager.ts:202-210]().
3. **Integrity**: `ExtensionIntegrityManager` stores and verifies hashes of installed extensions via `verifyExtensionIntegrity` to detect tampering [packages/cli/src/config/extension-manager.ts:143-155]().
4. **Folder Trust**: The `FolderTrustDiscoveryService` scans local extension paths for potential risks (commands, hooks, MCPs) before prompting the user for trust [packages/cli/src/commands/extensions/install.ts:61-124]().

Sources: [packages/cli/src/config/extension-manager.ts:143-210](), [packages/cli/src/commands/extensions/install.ts:59-143]()

---

## Extension Updates

The update system checks for version mismatches between the installed extension and its remote source.

**Diagram: Update Verification Data Flow**
```mermaid
sequenceDiagram
    participant CLI as update.ts (handleUpdate)
    participant Mgr as ExtensionManager
    participant Git as github.ts (checkForExtensionUpdate)
    participant GH as GitHub API

    CLI->>Mgr: loadExtensions()
    CLI->>Git: checkForExtensionUpdate(extension, Mgr)
    alt is github-release
        Git->>GH: fetchReleaseFromGithub()
        GH-->>Git: Latest Release Data
    else is git
        Git->>Git: simpleGit.listRemote()
    else is local
        Git->>Mgr: loadExtensionConfig(sourcePath)
    end
    Git-->>CLI: ExtensionUpdateState (e.g. UPDATE_AVAILABLE)
    CLI->>Mgr: installOrUpdateExtension(metadata, oldConfig)
```
Sources: [packages/cli/src/config/extensions/github.ts:170-280](), [packages/cli/src/commands/extensions/update.ts:35-136]()

---

## Contribution Points

Extensions can contribute various capabilities to the CLI environment:

| Capability | Definition Location |
|------------|---------------------|
| **MCP Servers** | `mcpServers` object in `gemini-extension.json` [packages/cli/src/config/extension.ts:27]() |
| **Agent Skills** | Files in the extension's `skills/` directory, loaded via `loadSkillsFromDir` [packages/cli/src/config/extension-manager.ts:748-753]() |
| **Sub-agents** | Files in the extension's `agents/` directory, loaded via `loadAgentsFromDirectory` [packages/cli/src/config/extension-manager.ts:755-767]() |
| **Themes** | `themes` array in `gemini-extension.json`, registered via `themeManager` [packages/cli/src/config/extension.ts:35]() [packages/cli/src/config/extension-manager.ts:84]() |
| **Context** | `contextFileName` (string or array) specifying files to include in prompts [packages/cli/src/config/extension.ts:28]() |
| **Hooks** | Registered via `HookDefinition` and `HookEventName` types [packages/cli/src/config/extension-manager.ts:51-54]() |

Sources: [packages/cli/src/config/extension.ts:24-49](), [packages/cli/src/config/extension-manager.ts:51-54](), [packages/cli/src/config/extension-manager.ts:84](), [packages/cli/src/config/extension-manager.ts:748-767]()

---

# Page: Extension Configuration and Variables

# Extension Configuration and Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extensions/index.md](docs/extensions/index.md)
- [packages/a2a-server/src/config/workspace_trust.test.ts](packages/a2a-server/src/config/workspace_trust.test.ts)
- [packages/cli/src/commands/extensions/configure.test.ts](packages/cli/src/commands/extensions/configure.test.ts)
- [packages/cli/src/commands/extensions/configure.ts](packages/cli/src/commands/extensions/configure.ts)
- [packages/cli/src/commands/extensions/utils.ts](packages/cli/src/commands/extensions/utils.ts)
- [packages/cli/src/config/extension-manager-agents.test.ts](packages/cli/src/config/extension-manager-agents.test.ts)
- [packages/cli/src/config/extension-manager-hydration.test.ts](packages/cli/src/config/extension-manager-hydration.test.ts)
- [packages/cli/src/config/extension-manager-scope.test.ts](packages/cli/src/config/extension-manager-scope.test.ts)
- [packages/cli/src/config/extensions/__snapshots__/consent-consent-maybeRequestConsentOrFail-consent-string-generation-should-generate-a-consent-string-with-all-fields.snap.svg](packages/cli/src/config/extensions/__snapshots__/consent-consent-maybeRequestConsentOrFail-consent-string-generation-should-generate-a-consent-string-with-all-fields.snap.svg)
- [packages/cli/src/config/extensions/__snapshots__/consent-consent-maybeRequestConsentOrFail-consent-string-generation-should-request-consent-if-skills-change.snap.svg](packages/cli/src/config/extensions/__snapshots__/consent-consent-maybeRequestConsentOrFail-consent-string-generation-should-request-consent-if-skills-change.snap.svg)
- [packages/cli/src/config/extensions/__snapshots__/consent.test.ts.snap](packages/cli/src/config/extensions/__snapshots__/consent.test.ts.snap)
- [packages/cli/src/config/extensions/consent.test.ts](packages/cli/src/config/extensions/consent.test.ts)
- [packages/cli/src/config/extensions/consent.ts](packages/cli/src/config/extensions/consent.ts)
- [packages/cli/src/config/extensions/extensionSettings.test.ts](packages/cli/src/config/extensions/extensionSettings.test.ts)
- [packages/cli/src/config/extensions/extensionSettings.ts](packages/cli/src/config/extensions/extensionSettings.ts)
- [packages/cli/src/ui/components/HooksDialog.test.tsx](packages/cli/src/ui/components/HooksDialog.test.tsx)
- [packages/cli/src/ui/components/HooksDialog.tsx](packages/cli/src/ui/components/HooksDialog.tsx)
- [packages/cli/src/ui/components/__snapshots__/HooksDialog.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/HooksDialog.test.tsx.snap)
- [packages/cli/src/ui/components/views/ExtensionsList.test.tsx](packages/cli/src/ui/components/views/ExtensionsList.test.tsx)
- [packages/cli/src/ui/components/views/ExtensionsList.tsx](packages/cli/src/ui/components/views/ExtensionsList.tsx)
- [packages/cli/src/ui/utils/__snapshots__/MarkdownDisplay.test.tsx.snap](packages/cli/src/ui/utils/__snapshots__/MarkdownDisplay.test.tsx.snap)
- [packages/core/src/services/environmentSanitization.test.ts](packages/core/src/services/environmentSanitization.test.ts)
- [packages/core/src/services/environmentSanitization.ts](packages/core/src/services/environmentSanitization.ts)
- [packages/core/src/utils/filesearch/crawlCache.test.ts](packages/core/src/utils/filesearch/crawlCache.test.ts)
- [packages/core/src/utils/filesearch/crawlCache.ts](packages/core/src/utils/filesearch/crawlCache.ts)
- [packages/test-utils/src/file-system-test-helpers.ts](packages/test-utils/src/file-system-test-helpers.ts)

</details>



## Purpose and Scope

This document explains how extensions configure themselves through manifests, manage settings via `.env` files, and utilize variable resolution and hydration mechanisms. It covers the implementation of settings management, including sensitive data handling via keychains and the recursive hydration process used to resolve dynamic paths and environment variables.

**Key Topics Covered:**
- Extension manifest structure (`gemini-extension.json`)
- Extension settings and `.env` file management across scopes
- Variable resolution system (`${extensionPath}`, `${/}`, etc.)
- Hydration of skills, agents, and hooks with extension settings
- Configuration management via CLI commands

---

## Extension Manifest Structure

### ExtensionConfig Interface

Every extension must provide a `gemini-extension.json` file that conforms to the `ExtensionConfig` interface. This manifest declares the extension's identity, contributions, and configuration requirements.

**Core Manifest Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `string` | Yes | Extension identifier (kebab-case) [packages/cli/src/config/extension.ts:25]() |
| `version` | `string` | Yes | Semantic version [packages/cli/src/config/extension.ts:26]() |
| `mcpServers` | `Record<string, MCPServerConfig>` | No | MCP server configurations [packages/cli/src/config/extension.ts:27]() |
| `contextFileName` | `string \| string[]` | No | Context files to include [packages/cli/src/config/extension.ts:28]() |
| `excludeTools` | `string[]` | No | Tools to exclude from registration [packages/cli/src/config/extension.ts:29]() |
| `settings` | `ExtensionSetting[]` | No | Configurable settings [packages/cli/src/config/extension.ts:30]() |
| `themes` | `CustomTheme[]` | No | Custom UI themes [packages/cli/src/config/extension.ts:35]() |
| `plan` | `{ directory?: string }` | No | Planning features configuration [packages/cli/src/config/extension.ts:39-44]() |
| `migratedTo` | `string` | No | Used to migrate an extension to a new repository source [packages/cli/src/config/extension.ts:48]() |

**Sources:** [packages/cli/src/config/extension.ts:24-49](), [packages/cli/src/config/extensions/extensionSettings.ts:24-30]()

### Manifest Location and Loading

The manifest file must be named `gemini-extension.json` and placed at the extension's root directory [docs/extensions/index.md:1](). The `ExtensionManager` loads this file during extension discovery using the `EXTENSIONS_CONFIG_FILENAME` constant [packages/cli/src/config/extensions/variables.ts:24]().

**Standard Extension Directory Layout:**
```
~/.gemini/extensions/my-extension/
├── gemini-extension.json          # Required manifest
├── .env                            # Optional settings (user scope)
├── install-metadata.json           # Metadata about installation source
├── GEMINI.md                       # Optional context file
├── hooks/                          # Optional hooks directory
├── skills/                         # Optional skills directory
└── agents/                         # Optional agents directory
```

**Sources:** [packages/cli/src/config/extensions/variables.ts:45-48](), [packages/cli/src/config/extension.ts:57-69](), [docs/extensions/index.md:1]()

---

## Extension Settings

### ExtensionSetting Interface

Extensions can declare configurable settings that users provide values for. These settings are defined in the manifest and stored separately to keep the manifest portable.

**ExtensionSetting Structure:**
[packages/cli/src/config/extensions/extensionSettings.ts:24-30]()
```typescript
export interface ExtensionSetting {
  name: string;           // Display name (e.g., "API Key")
  description: string;    // User-facing description
  envVar: string;         // Environment variable name (e.g., "MY_API_KEY")
  sensitive?: boolean;    // Store in keychain vs .env file
}
```

### Settings Storage and Scopes

Settings are managed via `ExtensionSettingScope` and stored based on sensitivity. The system uses `KeychainTokenStorage` for secure data and `.env` files for non-sensitive data.

**Storage Matrix:**
[packages/cli/src/config/extensions/extensionSettings.ts:19-22](), [packages/cli/src/config/extensions/extensionSettings.ts:32-46]()

| Scope | Sensitive | Storage Location |
|-------|-----------|------------------|
| `USER` | No | `~/.gemini/extensions/<ext-name>/.env` [packages/cli/src/config/extensions/extensionSettings.ts:59]() |
| `USER` | Yes | System keychain (Service: `Gemini CLI Extensions <name> <id>`) [packages/cli/src/config/extensions/extensionSettings.ts:38]() |
| `WORKSPACE` | No | `<project-root>/.gemini-extension-settings.env` [packages/cli/src/config/extensions/extensionSettings.ts:57]() |
| `WORKSPACE` | Yes | System keychain (Service: `... <workspaceDir>`) [packages/cli/src/config/extensions/extensionSettings.ts:43]() |

**Sources:** [packages/cli/src/config/extensions/extensionSettings.ts:19-60](), [packages/cli/src/config/extensions/variables.ts:17]()

### Resolution Priority

When resolving settings, the system prioritizes `WORKSPACE` scope over `USER` scope [packages/cli/src/config/extension-manager-scope.test.ts:97-136]().

1. **Workspace Settings**: Defined in the local project directory.
2. **User Settings**: Defined globally in the extension's installation directory.
3. **Environment Variables**: System-level `process.env`.

**Sources:** [packages/cli/src/config/extensions/extensionSettings.ts:206-228](), [packages/cli/src/config/extension-manager-scope.test.ts:97-136]()

---

## Variable Resolution and Hydration

### Built-in Variables

The system provides built-in variables accessible via `${variableName}` syntax within the extension manifest and bundled assets.

| Variable | Description |
|----------|-------------|
| `extensionPath` | Absolute path to the extension's directory. |
| `workspacePath` | Absolute path of the current working directory. |
| `/` | Platform-specific path separator (`/` or `\`). |
| `pathSeparator` | Alias for `${/}`. |

**Sources:** [packages/cli/src/config/extensions/variables.ts:70-73]()

### The Hydration Process

Hydration is the recursive process of replacing placeholders in extension components with resolved values from settings and built-in variables. This occurs during extension loading in the `ExtensionManager`.

**Components Subject to Hydration:**
- **MCP Servers**: Resolving paths to executable scripts using `${extensionPath}` [docs/extensions/index.md:1]().
- **Skills**: Replacing placeholders in `SKILL.md` body (e.g., `Use key: ${MY_API_KEY}`) [packages/cli/src/config/extension-manager-hydration.test.ts:82-131]().
- **Agents**: Injecting settings into system prompts [packages/cli/src/config/extension-manager-hydration.test.ts:133-188]().
- **Hooks**: Resolving variables in shell commands [packages/cli/src/config/extension-manager-hydration.test.ts:190-230]().

### Hydration Data Flow

Diagram: Hydration Data Flow and Variable Resolution Pipeline

```mermaid
graph TD
    "ExtensionManager" -->|"loadExtensions"| "VariableContext"
    "VariableContext" -->|"Add Built-ins"| "extensionPath"
    "VariableContext" -->|"Add Built-ins"| "workspacePath"
    
    "getEnvContents()" -->|"Load .env & Keychain"| "CustomEnv"
    "CustomEnv" -->|"Merge (Workspace > User)"| "VariableContext"
    
    "VariableContext" -->|"Process"| "recursivelyHydrateStrings"
    "recursivelyHydrateStrings" -->|"Apply to"| "ExtensionConfig"
    "recursivelyHydrateStrings" -->|"Apply to"| "Skills"
    "recursivelyHydrateStrings" -->|"Apply to"| "Agents"
```

**Sources:** [packages/cli/src/config/extensions/variables.ts:70-73](), [packages/cli/src/config/extension-manager-hydration.test.ts:82-230]()

---

## Agent Skills Configuration

Agent Skills represent on-demand expertise packaged into directories. They follow a specific discovery and activation lifecycle.

### Skill Definition and Precedence
Skills are defined in `SKILL.md` files with YAML frontmatter containing a `name` and `description`.

**Discovery Tiers (Precedence: Lowest to Highest):**
1. **Built-in Skills**: Shipped with the CLI.
2. **Extension Skills**: Provided by installed extensions.
3. **User Skills**: Located in `~/.gemini/skills/` or `~/.agents/skills/`.
4. **Workspace Skills**: Located in `.gemini/skills/` or `.agents/skills/` (requires workspace trust).

**Sources:** [packages/core/src/skills/skillManager.ts:54-99](), [packages/core/src/skills/skillLoader.ts:17-32]()

### Skill Management Data Flow

Diagram: Skill Loading and Management Pipeline

```mermaid
graph LR
    subgraph Storage_Locations
        "BuiltinDir"["Built-in Directory"]
        "UserDir"["User Directory (~/.gemini/skills)"]
        "WorkspaceDir"["Workspace Directory (.gemini/skills)"]
    end

    subgraph Processing_Logic
        "SkillLoader"["loadSkillsFromDir()"]
        "SkillManager"["SkillManager"]
        "SkillSettings"["enableSkill/disableSkill"]
    end

    "BuiltinDir" --> "SkillLoader"
    "UserDir" --> "SkillLoader"
    "WorkspaceDir" --> "SkillLoader"
    
    "SkillLoader" -->|"SkillDefinition[]"| "SkillManager"
    "SkillManager" -->|"discoverSkills"| "Active_Session"
    "SkillSettings" -->|"Update Settings"| "SkillManager"
```

**Sources:** [packages/core/src/skills/skillManager.ts:54-99](), [packages/core/src/skills/skillLoader.ts:115-159]()

---

## Management and Configuration Commands

### CLI Configuration Flow

Users can configure extensions using the `gemini extensions config` command or via interactive prompts during installation.

**Key Operations:**
- **`maybePromptForSettings`**: Compares new manifest settings against existing ones during installation/update. It prompts for missing values and cleans up removed ones [packages/cli/src/config/extensions/extensionSettings.ts:62-137]().
- **`updateSetting`**: Updates a specific environment variable or secret in the specified scope [packages/cli/src/config/extensions/extensionSettings.ts:230]().
- **`configureCommand`**: Handles the `gemini extensions config <name> [var]` CLI command. It supports configuring all settings for an extension or a specific one, with overwrite confirmation for existing values [packages/cli/src/commands/extensions/configure.ts:14](), [packages/cli/src/commands/extensions/configure.test.ts:128-211]().

### UI Presentation

The CLI UI uses masking to protect sensitive information when listing extension configurations.

- **`getFormattedSettingValue`**: Masks sensitive settings (e.g., `********`) while showing the first/last few characters of non-sensitive ones [packages/cli/src/commands/extensions/utils.ts:85]().
- **`ExtensionsList` component**: Displays the resolved settings, their values, and their source scope (User vs Workspace) [packages/cli/src/ui/components/views/ExtensionsList.tsx:69-87]().

**Sources:** [packages/cli/src/commands/extensions/configure.ts:14](), [packages/cli/src/commands/extensions/utils.ts:85](), [packages/cli/src/ui/components/views/ExtensionsList.tsx:69-87]()

---

## Mapping Configuration to Code

This diagram bridges the conceptual "Natural Language" requirements to the specific "Code Entities" responsible for configuration and variable handling.

Diagram: Extension Configuration Entity Mapping

```mermaid
graph LR
    subgraph Natural_Language_Space
        "Extension_Manifest"["Extension Manifest"]
        "User_Settings"["User Settings"]
        "Secure_Keys"["Secure Keys"]
        "Dynamic_Paths"["Dynamic Paths"]
        "Scoped_Config"["Scoped Config"]
        "Skill_Expertise"["Skill Expertise"]
    end

    subgraph Code_Entity_Space
        "ExtensionConfig"["ExtensionConfig (extension.ts)"]
        "extensionSettings"["extensionSettings.ts"]
        "KeychainStorage"["KeychainTokenStorage (@google/gemini-cli-core)"]
        "Hydrator"["recursivelyHydrateStrings (variables.ts)"]
        "ScopeLogic"["getScopedEnvContents (extensionSettings.ts)"]
        "SkillManager"["SkillManager (skillManager.ts)"]
    end

    "Extension_Manifest" --> "ExtensionConfig"
    "User_Settings" --> "extensionSettings"
    "Secure_Keys" --> "KeychainStorage"
    "Dynamic_Paths" --> "Hydrator"
    "Scoped_Config" --> "ScopeLogic"
    "Skill_Expertise" --> "SkillManager"
```

**Sources:** [packages/cli/src/config/extension.ts:24](), [packages/cli/src/config/extensions/extensionSettings.ts:12](), [packages/cli/src/config/extensions/variables.ts:70](), [packages/cli/src/config/extensions/extensionSettings.ts:173](), [packages/core/src/skills/skillManager.ts:17]()

---

# Page: MCP Server Management

# MCP Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tools/mcp-server.md](docs/tools/mcp-server.md)
- [packages/core/src/code_assist/oauth-credential-storage.test.ts](packages/core/src/code_assist/oauth-credential-storage.test.ts)
- [packages/core/src/code_assist/oauth-credential-storage.ts](packages/core/src/code_assist/oauth-credential-storage.ts)
- [packages/core/src/code_assist/oauth2.test.ts](packages/core/src/code_assist/oauth2.test.ts)
- [packages/core/src/code_assist/oauth2.ts](packages/core/src/code_assist/oauth2.ts)
- [packages/core/src/mcp/oauth-callback-iss-handling.test.ts](packages/core/src/mcp/oauth-callback-iss-handling.test.ts)
- [packages/core/src/mcp/oauth-provider.test.ts](packages/core/src/mcp/oauth-provider.test.ts)
- [packages/core/src/mcp/oauth-provider.ts](packages/core/src/mcp/oauth-provider.ts)
- [packages/core/src/mcp/oauth-token-storage.test.ts](packages/core/src/mcp/oauth-token-storage.test.ts)
- [packages/core/src/mcp/oauth-token-storage.ts](packages/core/src/mcp/oauth-token-storage.ts)
- [packages/core/src/mcp/oauth-utils.test.ts](packages/core/src/mcp/oauth-utils.test.ts)
- [packages/core/src/mcp/oauth-utils.ts](packages/core/src/mcp/oauth-utils.ts)
- [packages/core/src/mcp/token-storage/hybrid-token-storage.test.ts](packages/core/src/mcp/token-storage/hybrid-token-storage.test.ts)
- [packages/core/src/mcp/token-storage/hybrid-token-storage.ts](packages/core/src/mcp/token-storage/hybrid-token-storage.ts)
- [packages/core/src/mcp/token-storage/index.ts](packages/core/src/mcp/token-storage/index.ts)
- [packages/core/src/mcp/token-storage/keychain-token-storage.test.ts](packages/core/src/mcp/token-storage/keychain-token-storage.test.ts)
- [packages/core/src/mcp/token-storage/keychain-token-storage.ts](packages/core/src/mcp/token-storage/keychain-token-storage.ts)
- [packages/core/src/mcp/token-storage/types.ts](packages/core/src/mcp/token-storage/types.ts)
- [packages/core/src/services/fileKeychain.ts](packages/core/src/services/fileKeychain.ts)
- [packages/core/src/services/gcmTruncationReproduction.test.ts](packages/core/src/services/gcmTruncationReproduction.test.ts)
- [packages/core/src/tools/mcp-client-manager.test.ts](packages/core/src/tools/mcp-client-manager.test.ts)
- [packages/core/src/tools/mcp-client-manager.ts](packages/core/src/tools/mcp-client-manager.ts)
- [packages/core/src/tools/mcp-client.test.ts](packages/core/src/tools/mcp-client.test.ts)
- [packages/core/src/tools/mcp-client.ts](packages/core/src/tools/mcp-client.ts)
- [packages/core/src/tools/mcp-tool.test.ts](packages/core/src/tools/mcp-tool.test.ts)
- [packages/core/src/tools/mcp-tool.ts](packages/core/src/tools/mcp-tool.ts)
- [packages/core/src/tools/tool-registry.test.ts](packages/core/src/tools/tool-registry.test.ts)
- [packages/core/src/tools/tool-registry.ts](packages/core/src/tools/tool-registry.ts)
- [packages/core/src/utils/oauth-flow.test.ts](packages/core/src/utils/oauth-flow.test.ts)
- [packages/core/src/utils/oauth-flow.ts](packages/core/src/utils/oauth-flow.ts)

</details>



This document covers the internal architecture and implementation of Model Context Protocol (MCP) server management in the Gemini CLI. It details how the system discovers, connects to, authenticates, and manages multiple MCP servers throughout their lifecycle.

For user-facing configuration and usage of MCP servers, see [MCP Server Integration](3.7). For how discovered MCP tools integrate with the execution pipeline, see [Tool Execution Pipeline](4.7). For extension-provided MCP servers, see [Extension System](5.1).

## Architecture Overview

The MCP management system is organized into several key subsystems coordinated by `McpClientManager` [packages/core/src/tools/mcp-client-manager.ts:37-37]() and individual `McpClient` [packages/core/src/tools/mcp-client.ts:156-183]() instances.

Title: MCP Server Management Code Entity Architecture
```mermaid
graph TB
    subgraph "ManagementLayer"
        Config["Config"]
        MCM["McpClientManager\npackages/core/src/tools/mcp-client-manager.ts"]
    end
    
    subgraph "ClientLayer"
        MC["McpClient\npackages/core/src/tools/mcp-client.ts"]
    end
    
    subgraph "TransportLayer"
        Stdio["StdioClientTransport"]
        SSE["SSEClientTransport"]
        HTTP["StreamableHTTPClientTransport"]
        Comp["McpComplianceTransport"]
    end
    
    subgraph "AuthenticationLayer"
        GoogleAuth["GoogleCredentialProvider"]
        SAImp["ServiceAccountImpersonationProvider"]
        OAuth["MCPOAuthProvider\npackages/core/src/mcp/oauth-provider.ts"]
    end
    
    subgraph "RegistryLayer"
        TR["ToolRegistry"]
        PR["PromptRegistry"]
        RR["ResourceRegistry"]
    end
    
    Config --> MCM
    MCM --> MC
    MC --> Stdio
    MC --> HTTP
    MC --> SSE
    MC --> Comp
    
    HTTP --> GoogleAuth
    HTTP --> SAImp
    SSE --> OAuth
    
    MC --> TR
    MC --> PR
    MC --> RR
```
Sources: [packages/core/src/tools/mcp-client-manager.ts:37-52](), [packages/core/src/tools/mcp-client.ts:156-183]()

---

## McpClientManager

The `McpClientManager` class [packages/core/src/tools/mcp-client-manager.ts:37-37]() acts as the central coordinator for all MCP server connections, managing initialization, discovery, and lifecycle operations across multiple servers.

### Responsibilities

| Responsibility | Description |
|---------------|-------------|
| Server Discovery | Initiates connections and discovers capabilities from configured MCP servers [packages/core/src/tools/mcp-client-manager.ts:398-429]() |
| Lifecycle Management | Handles starting, stopping, and restarting individual servers [packages/core/src/tools/mcp-client-manager.ts:184-245]() |
| Extension Integration | Loads and unloads MCP servers provided by extensions [packages/core/src/tools/mcp-client-manager.ts:212-245]() |
| State Tracking | Maintains discovery state and individual server connection status [packages/core/src/tools/mcp-client.ts:109-134]() |
| Diagnostics | Manages error reporting, user feedback emission, and deduplication [packages/core/src/tools/mcp-client-manager.ts:111-160]() |
| Batching | Coalesces context refresh operations to prevent race conditions [packages/core/src/tools/mcp-client-manager.ts:430-446]() |

Sources: [packages/core/src/tools/mcp-client-manager.ts:37-75]()

### Discovery Lifecycle

Title: MCP Discovery Sequence
```mermaid
sequenceDiagram
    participant Config as "Config"
    participant MCM as "McpClientManager"
    participant MC as "McpClient"
    participant Server as "MCPServer"
    participant TR as "ToolRegistry"
    participant PR as "PromptRegistry"
    participant RR as "ResourceRegistry"
    
    Config->>MCM: startConfiguredMcpServers()
    MCM->>MCM: Check trust & settings
    
    loop For each server config
        MCM->>MC: new McpClient()
        MCM->>MC: connect()
        MC->>Server: Initialize transport
        MC->>Server: SDK client.connect()
        MC->>MC: registerNotificationHandlers()
        
        MCM->>MC: discoverInto()
        MC->>Server: listTools()
        MC->>Server: listPrompts()
        MC->>Server: listResources()
        
        MC->>TR: registerTool() x N
        MC->>PR: registerPrompt() x N
        MC->>RR: setResourcesForServer()
    end
    
    MCM->>MCM: Set COMPLETED state
    MCM->>Config: refreshMcpContext()
```
Sources: [packages/core/src/tools/mcp-client-manager.ts:398-429](), [packages/core/src/tools/mcp-client.ts:188-289]()

### Server Filtering and Diagnostic System

Before connecting, `startConfiguredMcpServers()` applies filtering based on workspace trust, allowlists, and blocklists [packages/core/src/tools/mcp-client-manager.ts:398-429](). Diagnostics are managed through `emitDiagnostic()` [packages/core/src/tools/mcp-client-manager.ts:111-160](), supporting silent deduplication until explicit user interaction switches behavior to verbose feedback mode.

Sources: [packages/core/src/tools/mcp-client-manager.ts:111-160](), [packages/core/src/tools/mcp-client-manager.ts:398-429]()

---

## McpClient State and Lifecycle

Each `McpClient` instance [packages/core/src/tools/mcp-client.ts:156-183]() manages the connection state and protocol interaction for a single MCP server.

### State Machine

Title: McpClient State Transitions
```mermaid
stateDiagram-v2
    [*] --> DISCONNECTED
    DISCONNECTED --> CONNECTING: connect()
    CONNECTING --> CONNECTED: Success
    CONNECTING --> DISCONNECTED: Error
    CONNECTED --> DISCONNECTING: disconnect()
    DISCONNECTING --> DISCONNECTED: Complete
    CONNECTED --> DISCONNECTED: client.onerror
```
Sources: [packages/core/src/tools/mcp-client.ts:109-122](), [packages/core/src/tools/mcp-client.ts:188-247]()

### Connection Process

The connection process is established via underlying helper methods [packages/core/src/tools/mcp-client.ts:1282-1355](), handling transport creation and authentication providers before invoking the Model Context Protocol SDK client connect routine.

Sources: [packages/core/src/tools/mcp-client.ts:188-247](), [packages/core/src/tools/mcp-client.ts:1282-1355]()

---

## Transport Types

The system supports several transport mechanisms configured via factory functions [packages/core/src/tools/mcp-client.ts:1239-1277]():

- **Stdio Transport**: Spawns local subprocesses via `command` and `args`, communicating over stdin/stdout [packages/core/src/tools/mcp-client.ts:1423-1466](). Environment variables are sanitized via `sanitizeEnvironment()` [packages/core/src/services/environmentSanitization.ts]() and expanded using `expandEnvVars()` [packages/core/src/utils/envExpansion.ts]().
- **SSE Transport**: Connects to Server-Sent Events endpoints with custom HTTP headers [packages/core/src/tools/mcp-client.ts:1376-1413]().
- **Streamable HTTP Transport**: Uses `StreamableHTTPClientTransport` for HTTP streaming [packages/core/src/tools/mcp-client.ts:1356-1374]().
- **McpComplianceTransport**: Wraps underlying transports to enforce protocol compliance and resolve server-specific messaging anomalies [packages/core/src/tools/mcp-compliance-transport.ts]().

Sources: [packages/core/src/tools/mcp-client.ts:1239-1277](), [packages/core/src/tools/mcp-client.ts:1356-1466]()

---

## OAuth Authentication Providers and Token Storage

The MCP client supports multiple authentication mechanisms for securing communication with remote servers [packages/core/src/tools/mcp-client.ts:960-975]().

Title: OAuth and Authentication Code Entity Architecture
```mermaid
graph TB
    subgraph "AuthenticationProviders"
        GC["GoogleCredentialProvider\npackages/core/src/mcp/google-auth-provider.ts"]
        SAI["ServiceAccountImpersonationProvider\npackages/core/src/mcp/sa-impersonation-provider.ts"]
        OAuth["MCPOAuthProvider\npackages/core/src/mcp/oauth-provider.ts"]
    end
    
    subgraph "TokenManagement"
        Storage["MCPOAuthTokenStorage\npackages/core/src/mcp/oauth-token-storage.ts"]
        Utils["OAuthUtils\npackages/core/src/mcp/oauth-utils.ts"]
    end
    
    OAuth --> Storage
    OAuth --> Utils
    GC --> Storage
    SAI --> Storage
```
Sources: [packages/core/src/mcp/google-auth-provider.ts](), [packages/core/src/mcp/sa-impersonation-provider.ts](), [packages/core/src/mcp/oauth-provider.ts:90-95](), [packages/core/src/mcp/oauth-token-storage.ts]()

### GoogleCredentialProvider and ServiceAccountImpersonationProvider
`GoogleCredentialProvider` handles Google Application Default Credentials (ADC) [packages/core/src/mcp/google-auth-provider.ts](). `ServiceAccountImpersonationProvider` generates OIDC ID tokens through IAM service account impersonation [packages/core/src/mcp/sa-impersonation-provider.ts]().

### MCPOAuthProvider and Token Storage
`MCPOAuthProvider` handles browser-based OAuth authorization code flows, dynamic client registration (RFC 7591), and PKCE parameter generation [packages/core/src/mcp/oauth-provider.ts:90-150](). Tokens are persistently stored using `MCPOAuthTokenStorage` [packages/core/src/mcp/oauth-token-storage.ts](). URL validation routines and Server-Side Request Forgery (SSRF) protections are implemented in `OAuthUtils` [packages/core/src/mcp/oauth-utils.ts]().

Sources: [packages/core/src/mcp/google-auth-provider.ts](), [packages/core/src/mcp/sa-impersonation-provider.ts](), [packages/core/src/mcp/oauth-provider.ts:90-150](), [packages/core/src/mcp/oauth-utils.ts]()

---

## Dynamic Updates and Coalescing

`McpClient` registers notification handlers during setup [packages/core/src/tools/mcp-client.ts:351-446]() to process runtime changes from the server:
- `ToolListChangedNotificationSchema` triggers tool synchronization [packages/core/src/tools/mcp-client.ts:360-366]().
- `ResourceListChangedNotificationSchema` triggers resource updates [packages/core/src/tools/mcp-client.ts:373-379]().
- `PromptListChangedNotificationSchema` triggers prompt refresh [packages/core/src/tools/mcp-client.ts:386-392]().
- `ProgressNotificationSchema` routes progress tokens to active tool calls [packages/core/src/tools/mcp-client.ts:429-446]().

Refresh logic employs coalescing flags (`isRefreshingTools`, `pendingToolRefresh`, etc.) to prevent race conditions during rapid notification bursts [packages/core/src/tools/mcp-client.ts:456-529]().

Sources: [packages/core/src/tools/mcp-client.ts:351-529]()

---

## Resource System

The `ResourceRegistry` tracks contextual resources exposed by connected MCP servers.
- **Discovery**: Resources are retrieved via the `resources/list` protocol method during `discoverResources()` [packages/core/src/tools/mcp-client.ts:323-330]().
- **Updates**: Dynamic changes are handled via `ResourceListChangedNotificationSchema` [packages/core/src/tools/mcp-client.ts:531-604]().
- **Consumption**: Resources can be referenced directly in conversation prompts using `@` URI syntax, executing `resources/read` [docs/tools/mcp-server.md:63-88]().

Sources: [packages/core/src/tools/mcp-client.ts:323-330](), [packages/core/src/tools/mcp-client.ts:531-604](), [docs/tools/mcp-server.md:63-88]()

---

# Page: Telemetry and Observability

# Telemetry and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/telemetry.md](docs/cli/telemetry.md)
- [packages/cli/src/ui/components/ModelStatsDisplay.test.tsx](packages/cli/src/ui/components/ModelStatsDisplay.test.tsx)
- [packages/cli/src/ui/components/ModelStatsDisplay.tsx](packages/cli/src/ui/components/ModelStatsDisplay.tsx)
- [packages/cli/src/ui/components/SessionSummaryDisplay.test.tsx](packages/cli/src/ui/components/SessionSummaryDisplay.test.tsx)
- [packages/cli/src/ui/components/SessionSummaryDisplay.tsx](packages/cli/src/ui/components/SessionSummaryDisplay.tsx)
- [packages/cli/src/ui/components/StatsDisplay.test.tsx](packages/cli/src/ui/components/StatsDisplay.test.tsx)
- [packages/cli/src/ui/components/StatsDisplay.tsx](packages/cli/src/ui/components/StatsDisplay.tsx)
- [packages/cli/src/ui/components/ToolStatsDisplay.test.tsx](packages/cli/src/ui/components/ToolStatsDisplay.test.tsx)
- [packages/cli/src/ui/components/__snapshots__/ModelStatsDisplay.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/ModelStatsDisplay.test.tsx.snap)
- [packages/cli/src/ui/components/__snapshots__/SessionSummaryDisplay.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/SessionSummaryDisplay.test.tsx.snap)
- [packages/cli/src/ui/components/__snapshots__/StatsDisplay.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/StatsDisplay.test.tsx.snap)
- [packages/cli/src/ui/contexts/SessionContext.test.tsx](packages/cli/src/ui/contexts/SessionContext.test.tsx)
- [packages/cli/src/ui/contexts/SessionContext.tsx](packages/cli/src/ui/contexts/SessionContext.tsx)
- [packages/cli/src/ui/utils/computeStats.test.ts](packages/cli/src/ui/utils/computeStats.test.ts)
- [packages/cli/src/ui/utils/computeStats.ts](packages/cli/src/ui/utils/computeStats.ts)
- [packages/core/src/telemetry/clearcut-logger/clearcut-logger.test.ts](packages/core/src/telemetry/clearcut-logger/clearcut-logger.test.ts)
- [packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts](packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts)
- [packages/core/src/telemetry/clearcut-logger/event-metadata-key.ts](packages/core/src/telemetry/clearcut-logger/event-metadata-key.ts)
- [packages/core/src/telemetry/config.test.ts](packages/core/src/telemetry/config.test.ts)
- [packages/core/src/telemetry/config.ts](packages/core/src/telemetry/config.ts)
- [packages/core/src/telemetry/constants.ts](packages/core/src/telemetry/constants.ts)
- [packages/core/src/telemetry/index.ts](packages/core/src/telemetry/index.ts)
- [packages/core/src/telemetry/loggers.test.ts](packages/core/src/telemetry/loggers.test.ts)
- [packages/core/src/telemetry/loggers.ts](packages/core/src/telemetry/loggers.ts)
- [packages/core/src/telemetry/metrics.test.ts](packages/core/src/telemetry/metrics.test.ts)
- [packages/core/src/telemetry/metrics.ts](packages/core/src/telemetry/metrics.ts)
- [packages/core/src/telemetry/sdk.test.ts](packages/core/src/telemetry/sdk.test.ts)
- [packages/core/src/telemetry/sdk.ts](packages/core/src/telemetry/sdk.ts)
- [packages/core/src/telemetry/types.ts](packages/core/src/telemetry/types.ts)

</details>



This page provides full technical documentation for the telemetry and observability infrastructure in Gemini CLI, which instruments agent interactions, system performance, and tool execution. The application implements a dual-telemetry architecture combining Google’s proprietary `ClearcutLogger` analytics service with industry-standard OpenTelemetry (OTel) for logs, metrics, and traces.

For user-facing configuration guides, see `docs/cli/telemetry.md` [docs/cli/telemetry.md:1-179](). For core configuration architecture, see `packages/core/src/config/config.ts` [packages/core/src/config/config.ts]().

---

## 1. Architecture Overview

The telemetry system acts as a cross-cutting concern across `GeminiClient`, `CoreToolScheduler`, UI telemetry services, and extensions. Events are defined in `packages/core/src/telemetry/types.ts` [packages/core/src/telemetry/types.ts:48-52](), coordinated via logger functions in `packages/core/src/telemetry/loggers.ts` [packages/core/src/telemetry/loggers.ts:10-90](), and managed by `packages/core/src/telemetry/sdk.ts` [packages/core/src/telemetry/sdk.ts:165-215]().

Title: "Telemetry System Architecture"
```mermaid
graph TB
    subgraph "Event_Sources"
        GeminiClient["GeminiClient"]
        CoreToolScheduler["CoreToolScheduler"]
        uiTelemetryService["uiTelemetryService<br/>packages/core/src/telemetry/uiTelemetry.ts"]
        Extensions["ExtensionSystem"]
    end
    
    subgraph "Telemetry_Core"
        types["BaseTelemetryEvent<br/>packages/core/src/telemetry/types.ts"]
        loggers["Loggers<br/>packages/core/src/telemetry/loggers.ts"]
        metrics["MetricsRecording<br/>packages/core/src/telemetry/metrics.ts"]
        sdk["SDKInitialization<br/>packages/core/src/telemetry/sdk.ts"]
    end
    
    subgraph "Export_Layer"
        ClearcutLogger["ClearcutLogger<br/>packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts"]
        OTelLogs["OpenTelemetryLogs<br/>@opentelemetry/api-logs"]
        OTelMetrics["OpenTelemetryMetrics<br/>@opentelemetry/api"]
        OTelTraces["OpenTelemetryTraces<br/>@opentelemetry/api"]
    end
    
    subgraph "Backend_Targets"
        ClearcutAPI["GoogleClearcutAPI<br/>https://play.googleapis.com/log"]
        GCP["GoogleCloudExporters<br/>packages/core/src/telemetry/gcp-exporters.ts"]
        OTLP["OTLPExporters<br/>packages/core/src/telemetry/sdk.ts"]
    end
    
    GeminiClient --> loggers
    CoreToolScheduler --> loggers
    uiTelemetryService --> loggers
    Extensions --> loggers
    
    loggers --> types
    loggers --> ClearcutLogger
    loggers --> OTelLogs
    
    metrics --> OTelMetrics
    
    types --> ClearcutLogger
    
    sdk --> OTelLogs
    sdk --> OTelMetrics
    sdk --> OTelTraces
    
    ClearcutLogger --> ClearcutAPI
    OTelLogs --> GCP
    OTelLogs --> OTLP
    OTelMetrics --> GCP
    OTelMetrics --> OTLP
    OTelTraces --> GCP
    OTelTraces --> OTLP
```

Sources: [packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts:82-142](), [packages/core/src/telemetry/loggers.ts:10-90](), [packages/core/src/telemetry/types.ts:48-52]()

---

## 2. Dual Telemetry Systems

### Clearcut Logger

`ClearcutLogger` is a singleton class implemented in `packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts` [packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts:244-275](). It batches events into a `FixedDeque` ring buffer and periodically flushes them via HTTPS POST to `https://play.googleapis.com/log`. It detects hardware configurations, environment variables, and distribution surfaces via `determineSurface()` [packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts:185-197]().

Title: "ClearcutLogger Data Flow and Code Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        EventEmission["Event Emission"] --> RingBuffer["Ring Buffer Queue"]
        RingBuffer --> HTTPFlush["HTTPS Batch Flush"]
    end

    subgraph "Code Entity Space"
        LogMethods["ClearcutLogger.logStartSessionEvent()<br/>packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts"] --> Deque["FixedDeque<LogEventEntry[]>"]
        Deque --> FlushFn["ClearcutLogger.flushToClearcut()<br/>packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts"]
        FlushFn --> Endpoint["https://play.googleapis.com/log"]
    end

    EventEmission -.-> LogMethods
    RingBuffer -.-> Deque
    HTTPFlush -.-> FlushFn
```

| Component | Purpose & Implementation |
|-----------|-------------------------|
| `ClearcutLogger.getInstance(config)` | Returns the singleton instance or `undefined` when telemetry is disabled [packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts:277-299](). |
| `events: FixedDeque<LogEventEntry[]>` | Bounded queue storing structured batch entries to prevent unbounded memory growth [packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts:245-245](). |
| `determineSurface()` | Identifies the execution host (e.g., Cloud Shell, VS Code, GitHub Actions) [packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts:185-197](). |
| `flushToClearcut()` | Transmits payloads formatted as `LogRequest` [packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts:1016-1050](). |

Sources: [packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts:185-334](), [packages/core/src/telemetry/clearcut-logger/clearcut-logger.ts:1016-1050]()

### OpenTelemetry Integration

OpenTelemetry initialization is handled by `initializeTelemetry` in `packages/core/src/telemetry/sdk.ts` [packages/core/src/telemetry/sdk.ts:165-175](). It provisions `NodeSDK`, logs, metrics, and trace providers, selecting between GCP-specific exporters (`packages/core/src/telemetry/gcp-exporters.ts`) and standard OTLP exporters [packages/core/src/telemetry/sdk.ts:15-52]().

Title: "OpenTelemetry SDK Initialization Pipeline"
```mermaid
graph TB
    subgraph "Initialization"
        Init["initializeTelemetry(config)<br/>packages/core/src/telemetry/sdk.ts"]
    end
    
    subgraph "Exporters and Providers"
        GcpExporters["GcpTraceExporter<br/>packages/core/src/telemetry/gcp-exporters.ts"]
        OtlpExporters["OTLPTraceExporter<br/>packages/core/src/telemetry/sdk.ts"]
    end
    
    subgraph "API Layers"
        LoggerProvider["LoggerProvider<br/>@opentelemetry/api-logs"]
        MeterProvider["MeterProvider<br/>@opentelemetry/api"]
    end
    
    Init --> GcpExporters
    Init --> OtlpExporters
    GcpExporters --> LoggerProvider
    OtlpExporters --> MeterProvider
```

| Target Enum | Exporter Implementation |
|-------------|-------------------------|
| `TelemetryTarget.GCP` | Uses `GcpTraceExporter`, `GcpMetricExporter`, `GcpLogExporter` [packages/core/src/telemetry/sdk.ts:49-52](). |
| `TelemetryTarget.LOCAL` | Uses gRPC/HTTP `OTLPTraceExporter`, `OTLPMetricExporter`, `OTLPLogExporter` [packages/core/src/telemetry/sdk.ts:15-20](). |

Sources: [packages/core/src/telemetry/sdk.ts:15-52](), [packages/core/src/telemetry/sdk.ts:165-215]()

---

## 3. Event Types and Lifecycle

Telemetry events extend `BaseTelemetryEvent`, requiring an event name and timestamp (`packages/core/src/telemetry/types.ts`) [packages/core/src/telemetry/types.ts:48-52]().

### Core Event Types

| Event Class | Definition File & Line Range | Purpose |
|-------------|-----------------------------|---------|
| `StartSessionEvent` | [packages/core/src/telemetry/types.ts:57-159]() | Records startup configuration, tools, models, and extensions. |
| `UserPromptEvent` | [packages/core/src/telemetry/types.ts:187-210]() | Tracks prompt lengths and sanitized text payloads. |
| `ToolCallEvent` | [packages/core/src/telemetry/types.ts:246-302]() | Captures function execution time, decisions, and success status. |
| `ApiRequestEvent` / `ApiResponseEvent` | [packages/core/src/telemetry/types.ts:369-464]() | Logs request models, duration, and token usage breakdown. |
| `ChatCompressionEvent` | [packages/core/src/telemetry/types.ts:635-660]() | Records token metrics prior to and after context reduction. |

Sources: [packages/core/src/telemetry/types.ts:48-660]()

### Event Logging Flow

Logger functions in `packages/core/src/telemetry/loggers.ts` dispatch events to `ClearcutLogger`, OpenTelemetry `logs.getLogger()`, and metric recorders simultaneously [packages/core/src/telemetry/loggers.ts:103-180]().

Title: "Event Dispatch Sequence"
```mermaid
sequenceDiagram
    participant Caller as ApplicationComponent
    participant Logger as loggers.ts
    participant CC as ClearcutLogger
    participant OTel as @opentelemetry/api-logs
    participant Metrics as metrics.ts
    
    Caller->>Logger: logToolCall(config, event)
    Logger->>CC: logToolCallEvent(event)
    Logger->>OTel: logger.emit(logRecord)
    Logger->>Metrics: recordToolCallMetrics(...)
```

Sources: [packages/core/src/telemetry/loggers.ts:139-180]()

---

## 4. Metrics and Performance Monitoring

Metrics are recorded via OpenTelemetry Meter APIs (`packages/core/src/telemetry/metrics.ts`) [packages/core/src/telemetry/metrics.ts:110-172]().

### Key Metric Constants

| Metric Name | Type | Description |
|-------------|------|-------------|
| `gemini_cli.tool.call.count` | Counter | Tracks tool invocations by function name and outcome [packages/core/src/telemetry/metrics.ts:31-31](). |
| `gemini_cli.token.usage` | Counter | Counts token consumption across input, output, thought, and cache tiers [packages/core/src/telemetry/metrics.ts:35-35](). |
| `gemini_cli.memory.usage` | Histogram | Monitors RSS and heap metrics [packages/core/src/telemetry/metrics.ts:89-89](). |
| `gemini_cli.event_loop.delay` | Histogram | Measures Node.js event loop lag [packages/core/src/telemetry/metrics.ts:91-91](). |

Sources: [packages/core/src/telemetry/metrics.ts:30-104]()

---

## 5. Event Buffering

To prevent loss of telemetry emitted before OpenTelemetry initializes, events are buffered in `packages/core/src/telemetry/sdk.ts` [packages/core/src/telemetry/sdk.ts:110-124]() and flushed once initialization completes [packages/core/src/telemetry/sdk.ts:126-138]().

```typescript
const telemetryBuffer: Array<() => void | Promise<void>> = [];

export function bufferTelemetryEvent(fn: () => void | Promise<void>): void {
  if (telemetryInitialized) {
    void fn();
  } else {
    telemetryBuffer.push(fn);
  }
}
```

Sources: [packages/core/src/telemetry/sdk.ts:110-138]()

---

## 6. Clearcut Event Metadata

Clearcut uses numeric `EventMetadataKey` enum bindings defined in `packages/core/src/telemetry/clearcut-logger/event-metadata-key.ts` [packages/core/src/telemetry/clearcut-logger/event-metadata-key.ts:8-193]().

| Enum Key | Purpose |
|----------|---------|
| `GEMINI_CLI_START_SESSION_MODEL` | Maps model identifier for start session events [packages/core/src/telemetry/clearcut-logger/event-metadata-key.ts:19-19](). |
| `GEMINI_CLI_TOOL_CALL_NAME` | Logs tool function names [packages/core/src/telemetry/clearcut-logger/event-metadata-key.ts:85-85](). |
| `GEMINI_CLI_API_RESPONSE_INPUT_TOKEN_COUNT` | Tracks input token counts in responses [packages/core/src/telemetry/clearcut-logger/event-metadata-key.ts:142-142](). |

Sources: [packages/core/src/telemetry/clearcut-logger/event-metadata-key.ts:8-193]()

---

## 7. Shutdown and Cleanup

`shutdownTelemetry` ensures all buffered telemetry items are flushed and OpenTelemetry processors terminate cleanly before application exit (`packages/core/src/telemetry/sdk.ts`) [packages/core/src/telemetry/sdk.ts:241-260]().

Sources: [packages/core/src/telemetry/sdk.ts:241-260]()

---

# Page: Security and Approval System

# Security and Approval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/plan-mode.md](docs/cli/plan-mode.md)
- [docs/reference/policy-engine.md](docs/reference/policy-engine.md)
- [docs/tools/planning.md](docs/tools/planning.md)
- [packages/cli/src/acp/README.md](packages/cli/src/acp/README.md)
- [packages/cli/src/acp/acpCommandHandler.ts](packages/cli/src/acp/acpCommandHandler.ts)
- [packages/cli/src/acp/acpFileSystemService.test.ts](packages/cli/src/acp/acpFileSystemService.test.ts)
- [packages/cli/src/config/policy-engine.integration.test.ts](packages/cli/src/config/policy-engine.integration.test.ts)
- [packages/cli/src/config/trustedFolders.test.ts](packages/cli/src/config/trustedFolders.test.ts)
- [packages/cli/src/config/trustedFolders.ts](packages/cli/src/config/trustedFolders.ts)
- [packages/cli/src/ui/components/FolderTrustDialog.test.tsx](packages/cli/src/ui/components/FolderTrustDialog.test.tsx)
- [packages/cli/src/ui/components/FolderTrustDialog.tsx](packages/cli/src/ui/components/FolderTrustDialog.tsx)
- [packages/cli/src/ui/hooks/useFolderTrust.test.ts](packages/cli/src/ui/hooks/useFolderTrust.test.ts)
- [packages/cli/src/ui/hooks/useFolderTrust.ts](packages/cli/src/ui/hooks/useFolderTrust.ts)
- [packages/core/src/confirmation-bus/types.ts](packages/core/src/confirmation-bus/types.ts)
- [packages/core/src/policy/config.test.ts](packages/core/src/policy/config.test.ts)
- [packages/core/src/policy/config.ts](packages/core/src/policy/config.ts)
- [packages/core/src/policy/persistence.test.ts](packages/core/src/policy/persistence.test.ts)
- [packages/core/src/policy/policies/plan.toml](packages/core/src/policy/policies/plan.toml)
- [packages/core/src/policy/policies/read-only.toml](packages/core/src/policy/policies/read-only.toml)
- [packages/core/src/policy/policies/yolo.toml](packages/core/src/policy/policies/yolo.toml)
- [packages/core/src/policy/policy-engine.test.ts](packages/core/src/policy/policy-engine.test.ts)
- [packages/core/src/policy/policy-engine.ts](packages/core/src/policy/policy-engine.ts)
- [packages/core/src/policy/policy-updater.test.ts](packages/core/src/policy/policy-updater.test.ts)
- [packages/core/src/policy/shell-safety-regression.test.ts](packages/core/src/policy/shell-safety-regression.test.ts)
- [packages/core/src/policy/shell-safety.test.ts](packages/core/src/policy/shell-safety.test.ts)
- [packages/core/src/policy/toml-loader.test.ts](packages/core/src/policy/toml-loader.test.ts)
- [packages/core/src/policy/toml-loader.ts](packages/core/src/policy/toml-loader.ts)
- [packages/core/src/policy/types.ts](packages/core/src/policy/types.ts)
- [packages/core/src/policy/utils.test.ts](packages/core/src/policy/utils.test.ts)
- [packages/core/src/policy/utils.ts](packages/core/src/policy/utils.ts)
- [packages/core/src/services/fileDiscoveryService.test.ts](packages/core/src/services/fileDiscoveryService.test.ts)
- [packages/core/src/services/fileDiscoveryService.ts](packages/core/src/services/fileDiscoveryService.ts)
- [packages/core/src/utils/gitIgnoreParser.test.ts](packages/core/src/utils/gitIgnoreParser.test.ts)
- [packages/core/src/utils/gitIgnoreParser.ts](packages/core/src/utils/gitIgnoreParser.ts)
- [packages/core/src/utils/ignoreFileParser.test.ts](packages/core/src/utils/ignoreFileParser.test.ts)
- [packages/core/src/utils/ignoreFileParser.ts](packages/core/src/utils/ignoreFileParser.ts)
- [packages/core/src/utils/ignorePathUtils.test.ts](packages/core/src/utils/ignorePathUtils.test.ts)
- [packages/core/src/utils/ignorePathUtils.ts](packages/core/src/utils/ignorePathUtils.ts)

</details>



The Security and Approval System provides multi-layered protection for tool execution in the Gemini CLI. It controls whether tools can execute automatically, require user confirmation, or are blocked entirely based on configurable policies, approval modes, trust context, file discovery safety filters, and optional safety checkers.

## Architecture Overview

The security system consists of four primary components that work together to validate and gate tool execution: the policy layer (`PolicyEngine`), the safety checker layer (`CheckerRunner`), the confirmation and message bus layer (`MessageBus`), and the execution layer (`ToolExecutor`).

Title: Security and Approval Data Flow (Code Entity Space)
```mermaid
graph TB
    subgraph "ExecutionRequest"
        "ToolCall[FunctionCall]"["FunctionCall<br/>@google/genai"]
    end
    
    subgraph "PolicyLayer"
        "PolicyEngine[PolicyEngine]"["PolicyEngine<br/>packages/core/src/policy/policy-engine.ts"]
        "Rules[PolicyRule]"["PolicyRule (TOML/JSON)<br/>packages/core/src/policy/types.ts"]
        "ApprovalMode[ApprovalMode]"["ApprovalMode<br/>(DEFAULT/AUTO_EDIT/YOLO/PLAN)<br/>packages/core/src/policy/types.ts"]
    end
    
    subgraph "SafetyLayer"
        "CheckerRunner[CheckerRunner]"["CheckerRunner<br/>packages/core/src/safety/checker-runner.ts"]
        "InProcess[InProcessCheckerType]"["InProcessCheckerType<br/>(ALLOWED_PATH/CONSECA)<br/>packages/core/src/policy/types.ts"]
    end
    
    subgraph "ConfirmationLayer"
        "MessageBus[MessageBus]"["MessageBus<br/>packages/core/src/confirmation-bus/message-bus.ts"]
        "UIDialog[ToolConfirmationMessage]"["ToolConfirmationMessage<br/>packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx"]
    end
    
    subgraph "Execution"
        "ToolExecutor[ToolExecutor]"["ToolExecutor<br/>packages/core/src/scheduler/tool-executor.ts"]
        "Result[ToolResult]"["Tool Result"]
    end
    
    "ToolCall[FunctionCall]" --> "PolicyEngine[PolicyEngine]"
    "Rules[PolicyRule]" --> "PolicyEngine[PolicyEngine]"
    "ApprovalMode[ApprovalMode]" --> "PolicyEngine[PolicyEngine]"
    
    "PolicyEngine[PolicyEngine]" -->|ALLOW| "ToolExecutor[ToolExecutor]"
    "PolicyEngine[PolicyEngine]" -->|DENY| "Result[ToolResult]"
    "PolicyEngine[PolicyEngine]" -->|ASK_USER| "MessageBus[MessageBus]"
    
    "MessageBus[MessageBus]" -->|interactive| "UIDialog[ToolConfirmationMessage]"
    "UIDialog[ToolConfirmationMessage]" -->|"confirm()"| "ToolExecutor[ToolExecutor]"
    "UIDialog[ToolConfirmationMessage]" -->|"cancel()"| "Result[ToolResult]"
    "MessageBus[MessageBus]" -->|headless| "Result[ToolResult]"
    
    "ToolExecutor[ToolExecutor]" --> "Result[ToolResult]"
```
Sources: [packages/core/src/policy/policy-engine.ts:1-50](), [packages/core/src/policy/types.ts:10-53](), [packages/core/src/confirmation-bus/types.ts:18-35]()

## Policy Engine Implementation

The `PolicyEngine` class (`packages/core/src/policy/policy-engine.ts`) is the central decision-making component. It evaluates `FunctionCall` objects against a prioritized list of `PolicyRule` objects [packages/core/src/policy/policy-engine.ts:8-35]().

### Core Decision Logic

Title: PolicyEngine Evaluation Flow (Code Entity Space)
```mermaid
graph TD
    "Start[check]"["check(toolCall: FunctionCall, serverName?: string)"] --> "MatchRule[IterateRules]"["Iterate Sorted Rules (Highest Priority First)"]
    "MatchRule[IterateRules]" --> "RuleMatch[ruleMatches]"["ruleMatches()"]
    
    "RuleMatch[ruleMatches]" -->|MatchFound| "ModeCheck[ModeMatches]"{"Mode matches rule.modes?"}
    "ModeCheck[ModeMatches]" -->|Yes| "ArgCheck[ArgsMatch]"{"argsPattern matches?"}
    
    "ArgCheck[ArgsMatch]" -->|Yes| "ApplyDecision[ReturnDecision]"["Return rule.decision (PolicyDecision)"]
    "ArgCheck[ArgsMatch]" -->|No| "MatchRule[IterateRules]"
    "ModeCheck[ModeMatches]" -->|No| "MatchRule[IterateRules]"
    "RuleMatch[ruleMatches]" -->|NoMatch| "MatchRule[IterateRules]"
    
    "MatchRule[IterateRules]" -->|No Rules Left| "Default[DefaultDecision]"["Return defaultDecision<br/>(Default: ASK_USER)"]
    
    "ApplyDecision[ReturnDecision]" --> "ShellCheck[IsShellTool]"{"Is Shell Tool?"}
    "ShellCheck[IsShellTool]" --> "RedirCheck[hasRedirection]"["hasRedirection()"]
    "RedirCheck[hasRedirection]" -->|Yes| "Downgrade[DowngradeDecision]"["Downgrade ALLOW to ASK_USER"]
    "RedirCheck[hasRedirection]" -->|No| "Final[FinalDecision]"["Final CheckResult"]
    "ShellCheck[IsShellTool]" -->|No| "Final[FinalDecision]"
```
Sources: [packages/core/src/policy/policy-engine.ts:85-196](), [packages/core/src/policy/types.ts:10-30]()

### Policy Decision Types

The `PolicyDecision` enum defines three possible outcomes:

| Decision | Description |
| :--- | :--- |
| `allow` | The tool call is executed automatically without user interaction. |
| `deny` | The tool call is blocked. Denied tools can be excluded from model visibility. |
| `ask_user` | The user is prompted to approve or deny. Treated as `deny` in non-interactive mode. |

Sources: [packages/core/src/policy/types.ts:10-14](), [docs/reference/policy-engine.md:109-118]()

Sources: [packages/core/src/policy/policy-engine.ts:1-50]()

## Approval Modes

Approval modes provide global behavior overrides for the policy engine. The system recognizes an order of permissiveness defined in `MODES_BY_PERMISSIVENESS`: `PLAN` < `DEFAULT` < `AUTO_EDIT` < `YOLO` [packages/core/src/policy/types.ts:60-65]().

| Mode | Behavior |
| :--- | :--- |
| `default` | Standard interactive mode; most write tools require confirmation. |
| `autoEdit` | Optimized for automated editing; some write tools may be auto-approved. |
| `plan` | Strict, read-only mode for research and design. Blocks source code modification. |
| `yolo` | All tools are auto-approved (use with caution). |

Sources: [packages/core/src/policy/types.ts:48-53](), [docs/reference/policy-engine.md:168-183](), [packages/core/src/policy/policies/plan.toml:76-81]()

### Plan Mode Enforcement
Plan Mode enforces strict safety via `packages/core/src/policy/policies/plan.toml`. It defaults to a catch-all `deny` for all tools at priority 40 [packages/core/src/policy/policies/plan.toml:76-81](), then explicitly allows read-only tools or subagents like `codebase_investigator` at priority 50 [packages/core/src/policy/policies/plan.toml:97-104](). Modification tools like `write_file` are restricted to the session's `plans/` directory using `argsPattern` matching at priority 70 [packages/core/src/policy/policies/plan.toml:115-128]().

Sources: [packages/core/src/policy/policies/plan.toml:1-196]()

## Policy Rules and Tiers

Rules are organized into tiers to ensure a clear hierarchy of authority. Final priority is calculated as: `final_priority = tier_base + (toml_priority / 1000)` [docs/reference/policy-engine.md:149-151]().

| Tier | Base | Source |
| :--- | :--- | :--- |
| **Admin** | 5 | System-level policies in the system policies directory [packages/core/src/policy/config.ts:71](). |
| **User** | 4 | User-defined policies in `~/.gemini/policies/` [packages/core/src/policy/config.ts:70](). |
| **Workspace** | 3 | Policies in the project's `.gemini/policies/` [packages/core/src/policy/config.ts:69](). |
| **Extension** | 2 | Policies bundled with installed extensions [packages/core/src/policy/config.ts:68](). |
| **Default** | 1 | Core policies shipped with the CLI [packages/core/src/policy/config.ts:67](). |

Sources: [packages/core/src/policy/config.ts:67-71](), [docs/reference/policy-engine.md:140-147]()

### Priority Offsets for Dynamic Rules
The system injects dynamic rules based on settings or flags with specific priorities:
*   **MCP Excluded List**: `4.9` [packages/core/src/policy/config.ts:75]()
*   **--exclude-tools flag**: `4.4` [packages/core/src/policy/config.ts:76]()
*   **--allowed-tools flag**: `4.3` [packages/core/src/policy/config.ts:78]()
*   **Trusted MCP Servers**: `4.2` [packages/core/src/policy/config.ts:80]()
*   **Always Allow (UI Selection)**: `3.95` (Workspace Tier + 0.95 offset) [packages/core/src/policy/config.ts:85-86]()

Sources: [packages/core/src/policy/config.ts:66-93]()

## Checker System

The policy engine supports `SafetyCheckerRule` objects that trigger additional validation logic via `CheckerRunner` [packages/core/src/policy/policy-engine.ts:205-215]().

### In-Process Checkers
The system includes built-in checkers that run within the CLI process:
*   **ALLOWED_PATH**: Validates that file system operations are restricted to specific directories [packages/core/src/policy/types.ts:93]().
*   **CONSECA**: An AI-based safety checker that evaluates the intent and safety of tool calls [packages/core/src/policy/types.ts:94]().

### Checker Configuration
Checkers are defined in policy files with a `checker` block:
```toml
[[checker]]
toolName = "run_shell_command"
priority = 100
checker = { type = "in-process", name = "conseca" }
```
Sources: [packages/core/src/policy/types.ts:92-105](), [packages/core/src/policy/types.ts:195-242]()

## Trust Management and Folder Trust

### Folder Trust
The CLI uses a trust-on-first-use model for project directories to prevent automatic execution of hooks or MCP servers in untrusted codebases.

*   **Trust Levels**: Folders can be marked as `TRUST_FOLDER`, `TRUST_PARENT`, or `DO_NOT_TRUST` [packages/cli/src/config/trustedFolders.ts:17-21]().
*   **Enforcement**: `isWorkspaceTrusted` determines if security-sensitive features (project settings, hooks, MCPs) are enabled for the current directory [packages/cli/src/config/trustedFolders.ts:44-57]().
*   **Storage**: Trusted folders are persisted in a JSON file retrieved via `Storage.getTrustedFoldersPath()` [packages/core/src/config/storage.ts:90-95]().

Sources: [packages/cli/src/config/trustedFolders.ts:1-57](), [packages/cli/src/ui/hooks/useFolderTrust.ts:26-88]()

## Gitignore and File Discovery Safety

To prevent accidental exposure or indexing of sensitive files during tool execution, file discovery mechanisms integrate the `GitIgnoreParser` class (`packages/core/src/utils/gitIgnoreParser.ts`).

*   **Pattern Resolution**: Combines standard `.gitignore` files hierarchically from the project root down to nested directories, global exclude patterns (`.git/info/exclude`), and custom extra patterns (such as `.geminiignore`) [packages/core/src/utils/gitIgnoreParser.ts:139-194]().
*   **Ignored Path Checking**: The `isIgnored(filePath, isDirectory)` method normalizes relative paths and caches ignore rules to efficiently determine if files or directories are excluded from agent discovery pipelines [packages/core/src/utils/gitIgnoreParser.ts:122-198]().

Sources: [packages/core/src/utils/gitIgnoreParser.ts:1-199]()

## Confirmation Flows

When the `PolicyEngine` returns `ASK_USER`, the execution is suspended until user input is received via the `MessageBus` [packages/core/src/policy/config.ts:28-29]().

*   **Interactive UI**: In REPL mode, `ToolConfirmationMessage` displays details of the tool call, including security warnings for deceptive URLs [packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx:120-128]().
*   **Headless Mode**: In non-interactive mode, `ASK_USER` is automatically downgraded to `DENY` to ensure safety in automated pipelines [packages/core/src/policy/policy-engine.ts:187-193]().
*   **URL Security**: The UI includes a checker for deceptive URLs (e.g., Punycode attacks) and displays warnings if detected [packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx:99-118]().

Sources: [packages/cli/src/config/trustedFolders.ts:44-57](), [packages/core/src/config/storage.ts:90-95](), [packages/core/src/policy/policy-engine.ts:186-195](), [packages/cli/src/ui/components/messages/ToolConfirmationMessage.tsx:61-129]()

---

# Page: Model Configuration and Routing

# Model Configuration and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/ui/components/ModelDialog.test.tsx](packages/cli/src/ui/components/ModelDialog.test.tsx)
- [packages/cli/src/ui/components/ModelDialog.tsx](packages/cli/src/ui/components/ModelDialog.tsx)
- [packages/cli/src/ui/hooks/useQuotaAndFallback.test.ts](packages/cli/src/ui/hooks/useQuotaAndFallback.test.ts)
- [packages/cli/src/ui/hooks/useQuotaAndFallback.ts](packages/cli/src/ui/hooks/useQuotaAndFallback.ts)
- [packages/core/src/availability/autoRoutingFallback.integration.test.ts](packages/core/src/availability/autoRoutingFallback.integration.test.ts)
- [packages/core/src/availability/fallbackIntegration.test.ts](packages/core/src/availability/fallbackIntegration.test.ts)
- [packages/core/src/availability/modelAvailabilityService.test.ts](packages/core/src/availability/modelAvailabilityService.test.ts)
- [packages/core/src/availability/modelAvailabilityService.ts](packages/core/src/availability/modelAvailabilityService.ts)
- [packages/core/src/availability/modelPolicy.ts](packages/core/src/availability/modelPolicy.ts)
- [packages/core/src/availability/policyCatalog.test.ts](packages/core/src/availability/policyCatalog.test.ts)
- [packages/core/src/availability/policyCatalog.ts](packages/core/src/availability/policyCatalog.ts)
- [packages/core/src/availability/policyHelpers.test.ts](packages/core/src/availability/policyHelpers.test.ts)
- [packages/core/src/availability/policyHelpers.ts](packages/core/src/availability/policyHelpers.ts)
- [packages/core/src/config/defaultModelConfigs.ts](packages/core/src/config/defaultModelConfigs.ts)
- [packages/core/src/config/models.test.ts](packages/core/src/config/models.test.ts)
- [packages/core/src/config/models.ts](packages/core/src/config/models.ts)
- [packages/core/src/fallback/handler.test.ts](packages/core/src/fallback/handler.test.ts)
- [packages/core/src/fallback/handler.ts](packages/core/src/fallback/handler.ts)
- [packages/core/src/routing/strategies/classifierStrategy.test.ts](packages/core/src/routing/strategies/classifierStrategy.test.ts)
- [packages/core/src/routing/strategies/classifierStrategy.ts](packages/core/src/routing/strategies/classifierStrategy.ts)
- [packages/core/src/routing/strategies/numericalClassifierStrategy.test.ts](packages/core/src/routing/strategies/numericalClassifierStrategy.test.ts)
- [packages/core/src/routing/strategies/numericalClassifierStrategy.ts](packages/core/src/routing/strategies/numericalClassifierStrategy.ts)
- [packages/core/src/services/modelConfig.integration.test.ts](packages/core/src/services/modelConfig.integration.test.ts)
- [packages/core/src/services/modelConfigService.test.ts](packages/core/src/services/modelConfigService.test.ts)
- [packages/core/src/services/modelConfigService.ts](packages/core/src/services/modelConfigService.ts)
- [packages/core/src/services/test-data/resolved-aliases-retry.golden.json](packages/core/src/services/test-data/resolved-aliases-retry.golden.json)
- [packages/core/src/services/test-data/resolved-aliases.golden.json](packages/core/src/services/test-data/resolved-aliases.golden.json)
- [packages/core/src/utils/errorParsing.test.ts](packages/core/src/utils/errorParsing.test.ts)
- [packages/core/src/utils/errorParsing.ts](packages/core/src/utils/errorParsing.ts)
- [packages/core/src/utils/flashFallback.test.ts](packages/core/src/utils/flashFallback.test.ts)
- [packages/core/src/utils/googleErrors.test.ts](packages/core/src/utils/googleErrors.test.ts)
- [packages/core/src/utils/googleErrors.ts](packages/core/src/utils/googleErrors.ts)
- [packages/core/src/utils/googleQuotaErrors.test.ts](packages/core/src/utils/googleQuotaErrors.test.ts)
- [packages/core/src/utils/googleQuotaErrors.ts](packages/core/src/utils/googleQuotaErrors.ts)
- [packages/core/src/utils/modelUtils.test.ts](packages/core/src/utils/modelUtils.test.ts)
- [packages/core/src/utils/modelUtils.ts](packages/core/src/utils/modelUtils.ts)
- [packages/core/src/utils/quotaErrorDetection.ts](packages/core/src/utils/quotaErrorDetection.ts)

</details>



## Purpose and Scope

This page provides full technical documentation on how the Gemini CLI selects, configures, and routes model requests. It covers model identifier constants, alias resolution, the `ModelConfigService` preset and override system, error classification (`TerminalQuotaError`, `RetryableQuotaError`, `ValidationRequiredError`), policy-driven fallback strategies via `handleFallback`, UI integration through `useQuotaAndFallback` and `ModelDialog`, and local LiteRT-LM or offline routing integrations.

Sources: [packages/core/src/config/models.ts:1-45](), [packages/core/src/services/modelConfigService.ts:1-10](), [packages/core/src/utils/googleQuotaErrors.ts:28-96]()

---

## Model Identifiers and Aliases

Canonical model names, configuration aliases, and mapping logic are centralized in [packages/core/src/config/models.ts]().

### Concrete Model Names

| Constant | String Value | Description |
|---|---|---|
| `DEFAULT_GEMINI_MODEL` | `gemini-2.5-pro` | Default stable Pro tier model [packages/core/src/config/models.ts:66]() |
| `DEFAULT_GEMINI_FLASH_MODEL` | `gemini-3.5-flash` (mutated via `BASE_GEMINI_FLASH_MODEL`) | Default stable Flash tier model [packages/core/src/config/models.ts:69]() |
| `DEFAULT_GEMINI_FLASH_LITE_MODEL` | `gemini-3.1-flash-lite` (mutated via `BASE_GEMINI_FLASH_LITE_MODEL`) | Default Flash Lite tier model [packages/core/src/config/models.ts:78]() |
| `PREVIEW_GEMINI_MODEL` | `gemini-3-pro-preview` | Preview Gemini 3 Pro model [packages/core/src/config/models.ts:59]() |
| `PREVIEW_GEMINI_FLASH_MODEL` | `gemini-3-flash-preview` | Preview Gemini 3 Flash model [packages/core/src/config/models.ts:65]() |
| `PREVIEW_GEMINI_3_1_MODEL` | `gemini-3.1-pro-preview` | Preview Gemini 3.1 Pro model [packages/core/src/config/models.ts:60]() |
| `PREVIEW_GEMINI_3_1_CUSTOM_TOOLS_MODEL` | `gemini-3.1-pro-preview-customtools` | Gemini 3.1 Pro custom tools model [packages/core/src/config/models.ts:61-62]() |
| `GEMMA_4_31B_IT_MODEL` | `gemma-4-31b-it` | Gemma 4 31B IT model [packages/core/src/config/models.ts:107]() |
| `GEMMA_4_26B_A4B_IT_MODEL` | `gemma-4-26b-a4b-it` | Gemma 4 26B A4B IT model [packages/core/src/config/models.ts:108]() |

The `VALID_GEMINI_MODELS` set aggregates all recognized concrete strings accepted by the routing layer [packages/core/src/config/models.ts:110-129]().

### User-Facing and Internal Aliases

- **User Aliases**: `GEMINI_MODEL_ALIAS_AUTO` (`auto`), `GEMINI_MODEL_ALIAS_PRO` (`pro`), `GEMINI_MODEL_ALIAS_FLASH` (`flash`), and `GEMINI_MODEL_ALIAS_FLASH_LITE` (`flash-lite`) [packages/core/src/config/models.ts:172-175]().
- **Backend Mappings**: [packages/core/src/config/models.ts:144-164]() defines `getBackendModelMappings()` which dynamically maps base flash and lite identifiers to newer GA versions (e.g., `gemini-3.5-flash` -> `gemini-3.8-flash`) based on capability flags and backend contexts.

Sources: [packages/core/src/config/models.ts:59-175]()

---

## Model Resolution and `ModelConfigService` Architecture

The `ModelConfigService` manages model configurations, overrides, and capabilities using a hierarchical preset system defined in [packages/core/src/config/defaultModelConfigs.ts]() and [packages/core/src/services/modelConfigService.ts]().

### Presets and Inheritance

Configurations extend parent templates via the `extends` property:
- `base`: Root configuration specifying `temperature: 0`, `topP: 1` [packages/core/src/config/defaultModelConfigs.ts:21-30]().
- `chat-base`: Interactive chat defaults adding `includeThoughts: true`, `temperature: 1`, `topP: 0.95`, `topK: 64` [packages/core/src/config/defaultModelConfigs.ts:31-43]().
- `classifier`: Task classification preset with restricted output and thinking budget (`maxOutputTokens: 1024`, `thinkingBudget: 512`) [packages/core/src/config/defaultModelConfigs.ts:173-184]().

### Resolution Flow Diagram

Title: "ModelAliasResolutionPipeline"
```mermaid
graph TD
    UserRequestedModel["ModelResolutionContext.requestedModel"] --> Normalize["normalizeModelId()"]
    Normalize --> CheckDynamic{"Config.getExperimentalDynamicModelConfiguration()"}
    CheckDynamic -- True --> ModelConfigSvc["IModelConfigService.resolveModelId()"]
    CheckDynamic -- False --> LegacySwitch["Legacy Switch Statement"]
    ModelConfigSvc --> Resolved["Concrete Model ID"]
    LegacySwitch --> Resolved
    Resolved --> ValidatePreview{"ModelCapabilityContext.hasAccessToPreviewModel?"}
    ValidatePreview -- False --> Fallback["Stable Model Fallback"]
    ValidatePreview -- True --> ReturnModel["Final Model ID"]
    Fallback --> ReturnModel
```
Sources: [packages/core/src/config/models.ts:7-45](), [packages/core/src/config/defaultModelConfigs.ts:21-43](), [packages/core/src/services/modelConfigService.ts:1-50]()

---

## Error Classification and Quota Handling

Errors received from the Gemini API or network layer are classified into distinct domain error classes by [packages/core/src/utils/googleQuotaErrors.ts]() and [packages/core/src/utils/googleErrors.ts]().

### Quota and Validation Error Classes

- `TerminalQuotaError`: A non-retryable error indicating hard quota limits or capacity exhaustion (e.g., `MODEL_CAPACITY_EXHAUSTED` or spending caps) [packages/core/src/utils/googleQuotaErrors.ts:28-51](). Exposes `retryDelayMs`, `reason`, and `isInsufficientCredits`.
- `RetryableQuotaError`: A retryable error indicating transient rate limits (e.g., per-minute thresholds) with an associated `retryDelayMs` [packages/core/src/utils/googleQuotaErrors.ts:56-72]().
- `ValidationRequiredError`: Indicates user validation or authentication confirmation is required (`VALIDATION_REQUIRED`) from Cloud Code endpoints [packages/core/src/utils/googleQuotaErrors.ts:77-96]().

Sources: [packages/core/src/utils/googleQuotaErrors.ts:28-96]()

---

## Fallback Strategies and Policy Chains

Fallback behavior is governed by `ModelPolicyChain` definitions and policy helpers [packages/core/src/availability/policyHelpers.ts]() and execution handlers [packages/core/src/fallback/handler.ts]().

### Policy Chain Resolution and Fallback Execution

The `resolvePolicyChain()` function inspects configuration flags, preview access, and user selections to build a prioritized fallback chain [packages/core/src/availability/policyHelpers.ts:41-178](). When a model failure occurs, `handleFallback()` classifies the failure, evaluates candidate policies via `buildFallbackPolicyContext()`, and prompts the user or invokes automated retries [packages/core/src/fallback/handler.ts:26-145]().

If `ApprovalMode.PLAN` is active, all policy actions are forced to `SILENT_ACTIONS` to avoid blocking plan execution [packages/core/src/availability/policyHelpers.ts:170-175]().

Title: "FallbackExecutionPipeline"
```mermaid
graph TD
    ErrorCaught["Error Encountered in Turn"] --> ClassifyFailure["classifyFailureKind(error)"]
    ClassifyFailure --> ResolveChain["resolvePolicyChain(config)"]
    ResolveChain --> BuildContext["buildFallbackPolicyContext(chain, failedModel)"]
    BuildContext --> SelectAvailable["ModelAvailabilityService.selectFirstAvailable()"]
    SelectAvailable --> InvokeHandler["FallbackModelHandler(failedModel, fallbackModel, error)"]
    InvokeHandler --> ProcessIntent["processIntent(config, intent, fallbackModel, failedModel)"]
    ProcessIntent -- "retry_always" --> ActivateFallback["config.activateFallbackMode()"]
    ProcessIntent -- "retry_once" --> StickyRetry["Mark model sticky_retry for turn"]
```
Sources: [packages/core/src/availability/policyHelpers.ts:41-178](), [packages/core/src/fallback/handler.ts:26-203]()

---

## UI Integration: Model Dialog and Quota Hooks

User-facing model management is handled through React components and hooks in `@google/gemini-cli`.

- `ModelDialog`: Ink component (`[packages/cli/src/ui/components/ModelDialog.tsx]()`) that renders model selection lists (Auto vs Manual), dynamically populated via `ModelConfigService.getAvailableModelOptions()` [packages/cli/src/ui/components/ModelDialog.tsx:130-193]() or legacy fallbacks.
- `useQuotaAndFallback`: React hook (`[packages/cli/src/ui/hooks/useQuotaAndFallback.ts]()`) that registers a `FallbackModelHandler` on `Config`, managing error dialogues (`ProQuotaDialogRequest`, `ValidationDialogRequest`, `OverageMenuDialogRequest`) and G1 AI credit integration flows [packages/cli/src/ui/hooks/useQuotaAndFallback.ts:75-147]().

Sources: [packages/cli/src/ui/components/ModelDialog.tsx:37-217](), [packages/cli/src/ui/hooks/useQuotaAndFallback.ts:38-187]()

---

## Local LiteRT-LM Routing and Offline Support

The CLI supports routing to local models (such as Gemma variants `gemma-4-31b-it` and `gemma-4-26b-a4b-it`) or embedded engines when offline execution is desired [packages/core/src/config/models.ts:107-108](). Local models bypass remote API quota buckets and utilize specialized local generation parameters configured inside `ModelConfigService` presets [packages/core/src/config/defaultModelConfigs.ts:141-152]().

Sources: [packages/core/src/config/models.ts:107-108](), [packages/core/src/config/defaultModelConfigs.ts:141-152]()

---

# Page: Hooks System

# Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/hooks/best-practices.md](docs/hooks/best-practices.md)
- [docs/hooks/index.md](docs/hooks/index.md)
- [docs/hooks/reference.md](docs/hooks/reference.md)
- [docs/hooks/writing-hooks.md](docs/hooks/writing-hooks.md)
- [evals/background_processes.eval.ts](evals/background_processes.eval.ts)
- [evals/subtask_delegation.eval.ts](evals/subtask_delegation.eval.ts)
- [evals/test-helper.test.ts](evals/test-helper.test.ts)
- [evals/tracker.eval.ts](evals/tracker.eval.ts)
- [evals/tsconfig.json](evals/tsconfig.json)
- [evals/unsafe-cloning.eval.ts](evals/unsafe-cloning.eval.ts)
- [integration-tests/concurrency-limit.test.ts](integration-tests/concurrency-limit.test.ts)
- [integration-tests/hooks-agent-flow.test.ts](integration-tests/hooks-agent-flow.test.ts)
- [integration-tests/hooks-system.after-agent.responses](integration-tests/hooks-system.after-agent.responses)
- [integration-tests/hooks-system.before-tool-stop.responses](integration-tests/hooks-system.before-tool-stop.responses)
- [integration-tests/hooks-system.input-modification.responses](integration-tests/hooks-system.input-modification.responses)
- [integration-tests/hooks-system.test.ts](integration-tests/hooks-system.test.ts)
- [packages/cli/src/commands/hooks/migrate.test.ts](packages/cli/src/commands/hooks/migrate.test.ts)
- [packages/cli/src/commands/hooks/migrate.ts](packages/cli/src/commands/hooks/migrate.ts)
- [packages/cli/src/ui/commands/hooksCommand.test.ts](packages/cli/src/ui/commands/hooksCommand.test.ts)
- [packages/cli/src/ui/commands/hooksCommand.ts](packages/cli/src/ui/commands/hooksCommand.ts)
- [packages/core/src/core/coreToolHookTriggers.test.ts](packages/core/src/core/coreToolHookTriggers.test.ts)
- [packages/core/src/core/coreToolHookTriggers.ts](packages/core/src/core/coreToolHookTriggers.ts)
- [packages/core/src/hooks/hookEventHandler.test.ts](packages/core/src/hooks/hookEventHandler.test.ts)
- [packages/core/src/hooks/hookEventHandler.ts](packages/core/src/hooks/hookEventHandler.ts)
- [packages/core/src/hooks/hookPlanner.test.ts](packages/core/src/hooks/hookPlanner.test.ts)
- [packages/core/src/hooks/hookPlanner.ts](packages/core/src/hooks/hookPlanner.ts)
- [packages/core/src/hooks/hookRegistry.test.ts](packages/core/src/hooks/hookRegistry.test.ts)
- [packages/core/src/hooks/hookRegistry.ts](packages/core/src/hooks/hookRegistry.ts)
- [packages/core/src/hooks/hookRunner.test.ts](packages/core/src/hooks/hookRunner.test.ts)
- [packages/core/src/hooks/hookRunner.ts](packages/core/src/hooks/hookRunner.ts)
- [packages/core/src/hooks/hookSystem.test.ts](packages/core/src/hooks/hookSystem.test.ts)
- [packages/core/src/hooks/hookSystem.ts](packages/core/src/hooks/hookSystem.ts)
- [packages/core/src/hooks/trustedHooks.test.ts](packages/core/src/hooks/trustedHooks.test.ts)
- [packages/core/src/hooks/trustedHooks.ts](packages/core/src/hooks/trustedHooks.ts)
- [packages/core/src/hooks/types.test.ts](packages/core/src/hooks/types.test.ts)
- [packages/core/src/hooks/types.ts](packages/core/src/hooks/types.ts)
- [packages/core/src/test-utils/mock-message-bus.ts](packages/core/src/test-utils/mock-message-bus.ts)
- [scripts/tests/tool-log-formatter.test.ts](scripts/tests/tool-log-formatter.test.ts)
- [scripts/utils/tool-log-formatter.ts](scripts/utils/tool-log-formatter.ts)

</details>



## Purpose and Scope

The Hooks System provides a mechanism for intercepting and modifying agent behavior at key points in the agentic loop. Hooks are scripts or programs that run synchronously, allowing users and extensions to customize the CLI's behavior without modifying its source code. They can be used to inject context, validate actions, enforce security policies, and redact model responses.

Sources: [docs/hooks/index.md:1-21](), [packages/core/src/hooks/hookSystem.ts:38-40]()

---

## Hook System Architecture

The hook system is composed of several specialized components coordinated by the `HookSystem` class [packages/core/src/hooks/hookSystem.ts:151-170](). It manages the entire lifecycle from discovery in configuration to execution and result aggregation.

### Core Components

| Component | Class / File | Responsibility |
|-----------|--------------|----------------|
| **Registry** | `HookRegistry` [packages/core/src/hooks/hookRegistry.ts]() | Loads, validates, and stores hook definitions from project, user, system, and extension configs. |
| **Planner** | `HookPlanner` [packages/core/src/hooks/hookPlanner.ts]() | Determines which hooks to run for a specific event based on `matcher` rules and execution order. |
| **Runner** | `HookRunner` [packages/core/src/hooks/hookRunner.ts:47-52]() | Handles the low-level execution of shell commands, including environment sanitization and timeouts. |
| **Aggregator** | `HookAggregator` [packages/core/src/hooks/hookSystem.ts:10]() | Combines outputs from multiple hooks into a single actionable result for the CLI. |
| **Event Handler** | `HookEventHandler` [packages/core/src/hooks/hookEventHandler.ts:47-70]() | The central bus that translates internal CLI events into hook inputs and fires them. |

Sources: [packages/core/src/hooks/hookSystem.ts:10](), [packages/core/src/hooks/hookSystem.ts:151-170](), [packages/core/src/hooks/hookRunner.ts:47-52](), [packages/core/src/hooks/hookEventHandler.ts:47-70]()

### Hook Entity Relationship

This diagram maps the natural language concepts of the "Hooks System" to the specific TypeScript entities in the codebase.

Title: "Hook System Entity Relationship"
```mermaid
classDiagram
    class HookSystem {
        +initialize()
        +getEventHandler() HookEventHandler
        +getRegistry() HookRegistry
        +registerHook(HookConfig, HookEventName)
    }
    class HookRegistry {
        -entries: HookRegistryEntry[]
        +getHooksForEvent(HookEventName)
        +processHooksFromConfig()
    }
    class HookEventHandler {
        +fireBeforeToolEvent()
        +fireAfterModelEvent()
        +fireBeforeAgentEvent()
        +fireSessionStartEvent()
    }
    class HookRunner {
        +executeHook(HookConfig, HookEventName, HookInput)
        +executeHooksParallel()
        +executeHooksSequential()
    }
    class HookConfig {
        <<interface>>
        +type: HookType
        +command: string
        +timeout: number
    }

    HookSystem *-- HookRegistry
    HookSystem *-- HookEventHandler
    HookSystem *-- HookRunner
    HookEventHandler ..> HookRunner : "triggers execution via"
    HookEventHandler ..> HookRegistry : "queries for hooks via HookPlanner"
    HookRegistry "1" -- "*" HookConfig : "stores"
```
Sources: [packages/core/src/hooks/hookSystem.ts:151-170](), [packages/core/src/hooks/types.ts:81-107]()

---

## Hook Lifecycle Events

Hooks are triggered at specific stages of the CLI and model interaction loop.

| Event Name | When It Fires | Primary Impact |
|------------|---------------|----------------|
| `SessionStart` | When a session begins (startup/resume) | Inject initial context [packages/core/src/hooks/hookSystem.ts:222-227]() |
| `SessionEnd` | When a session ends (exit/clear) | Cleanup or save state [packages/core/src/hooks/hookSystem.ts:229-233]() |
| `BeforeAgent` | After user prompt, before planning | Block turn or add context [packages/core/src/hooks/hookSystem.ts:241-245]() |
| `AfterAgent` | When the agent loop ends | Review final output or force retry [packages/core/src/hooks/hookEventHandler.ts:157-170]() |
| `BeforeModel` | Before sending request to LLM | Modify prompt or swap models [packages/core/src/hooks/hookSystem.ts:275-279]() |
| `AfterModel` | After receiving LLM response | Redact response or log interactions [packages/core/src/hooks/hookSystem.ts:303-308]() |
| `BeforeToolSelection` | Before LLM selects tools | Filter available tools [packages/core/src/hooks/hookSystem.ts:326-331]() |
| `BeforeTool` | Before a tool executes | Validate arguments or block dangerous ops [packages/core/src/hooks/hookEventHandler.ts:76-94]() |
| `AfterTool` | After a tool executes | Process results or run tests [packages/core/src/hooks/hookEventHandler.ts:100-120]() |
| `PreCompress` | Before context compression | Advisory (save state, notify) [packages/core/src/hooks/hookSystem.ts:235-239]() |
| `Notification` | System notification occurs | Advisory (desktop alerts, logging) [packages/core/src/hooks/hookEventHandler.ts:138-151]() |

Sources: [docs/hooks/index.md:38-51](), [packages/core/src/hooks/types.ts:43-55](), [packages/core/src/hooks/hookEventHandler.ts:76-235]()

---

## Hook Execution Pipeline

When an event fires, the system follows a strict execution flow to ensure data integrity and security.

Title: "Hook Execution Flow"
```mermaid
sequenceDiagram
    participant CLI as "CLI Core"
    participant HEH as "HookEventHandler"
    participant HP as "HookPlanner"
    participant HR as "HookRunner"
    participant Hook as "External Script"

    CLI->>HEH: fireBeforeToolEvent(toolName, toolInput)
    HEH->>HP: createExecutionPlan(BeforeTool, context)
    HP-->>HEH: HookConfigs[] (Sequential/Parallel)
    
    loop for each HookConfig
        HEH->>HR: executeHook(config, input)
        HR->>HR: sanitizeEnvironment()
        HR->>Hook: spawn(command) via stdin
        Hook-->>HR: JSON via stdout
        HR-->>HEH: HookExecutionResult
    end
    
    HEH->>CLI: AggregatedHookResult
```
Sources: [packages/core/src/hooks/hookEventHandler.ts:76-235](), [packages/core/src/hooks/hookRunner.ts:57-114](), [packages/core/src/hooks/hookSystem.ts:222-260]()

### Sequential vs. Parallel Execution
By default, hooks for an event run in parallel via `executeHooksParallel` [packages/core/src/hooks/hookRunner.ts:119-134](). If `sequential: true` is defined in the `HookDefinition`, hooks run one after another via `executeHooksSequential` [packages/core/src/hooks/hookRunner.ts:139-167](). In sequential mode, the output of one hook can modify the input of the next [packages/core/src/hooks/hookRunner.ts:183-197]().

Sources: [packages/core/src/hooks/hookRunner.ts:119-167](), [docs/hooks/reference.md:28-32](), [packages/core/src/hooks/types.ts:112-116]()

---

## Hook Communication Protocol

Hooks communicate using standard I/O streams and a strict JSON-only "Golden Rule."

### The Protocol
1.  **Input (stdin)**: The CLI sends a JSON object containing the `session_id`, `cwd`, `hook_event_name`, and event-specific data [packages/core/src/hooks/hookRunner.ts:244-247]().
2.  **Output (stdout)**: The hook **must** return a valid JSON object. Any non-JSON text in `stdout` causes a parsing failure [docs/hooks/index.md:56-68]().
3.  **Logs (stderr)**: All debugging and logging must be redirected to `stderr` [docs/hooks/reference.md:8-17]().

Sources: [docs/hooks/index.md:56-68](), [docs/hooks/reference.md:8-17](), [packages/core/src/hooks/hookRunner.ts:206-244]()

### Exit Codes and Decisions
The CLI uses exit codes to determine high-level outcomes:
- **0 (Success)**: Parse `stdout` for the `decision` field (`allow`, `deny`, `block`) [docs/hooks/index.md:70-80]().
- **2 (System Block)**: Immediate critical block. The target action is aborted, and `stderr` is used as the rejection reason [packages/core/src/hooks/hookRunner.ts:39-43]().
- **Other**: Treated as a warning; execution proceeds with original parameters [docs/hooks/index.md:79]().

Sources: [docs/hooks/index.md:70-80](), [packages/core/src/hooks/hookRunner.ts:39-43]()

---

## Configuration, Security, and Extension Integration

Hooks are configured in `settings.json`. The CLI merges configurations from multiple layers defined in `ConfigSource`:
1.  **Runtime**: Registered via API (Highest precedence) [packages/core/src/hooks/types.ts:24]()
2.  **Project**: `.gemini/settings.json` [docs/hooks/index.md:97]()
3.  **User**: `~/.gemini/settings.json` [docs/hooks/index.md:98]()
4.  **System**: `/etc/gemini-cli/settings.json` [docs/hooks/index.md:99]()
5.  **Extensions**: Hooks defined by installed extensions [docs/hooks/index.md:100] via `ConfigSource.Extensions` [packages/core/src/hooks/types.ts:28]().

Sources: [docs/hooks/index.md:91-100](), [packages/core/src/hooks/types.ts:23-29]()

### Trust and Sandboxing
- **Untrusted Folders**: If a project folder is not trusted, the CLI blocks the execution of project-level hooks for security via `isTrustedFolder()` [packages/core/src/hooks/hookRunner.ts:64-79]().
- **Sanitized Environment**: Hooks run with a restricted environment managed by `sanitizeEnvironment` [packages/core/src/hooks/hookRunner.ts:26]().

Sources: [packages/core/src/hooks/hookRunner.ts:64-79](), [docs/hooks/index.md:135-140]()

---

## Hook Management via CLI

Users can manage hooks interactively using the `/hooks` slash command defined in `hooksCommand.ts` [packages/cli/src/ui/commands/hooksCommand.ts]().

- `/hooks panel`: Opens a React-based `HooksDialog` showing all registered hooks and their status [packages/cli/src/ui/commands/hooksCommand.ts:27-49]().
- `/hooks enable <name>`: Enables a specific hook and updates settings via `HookSystem.setHookEnabled` [packages/cli/src/ui/commands/hooksCommand.ts:55-104]().
- `/hooks disable <name>`: Disables a hook and persists this to `settings.json` [packages/cli/src/ui/commands/hooksCommand.ts:109-160]().
- `/hooks enable-all`: Batch operation to enable all hooks [packages/cli/src/ui/commands/hooksCommand.ts:214-274]().

Sources: [packages/cli/src/ui/commands/hooksCommand.ts:27-274](), [packages/core/src/hooks/hookSystem.ts:197-199]()

---

# Page: A2A Server and Agent Protocol

# A2A Server and Agent Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/acp-mode.md](docs/cli/acp-mode.md)
- [packages/a2a-server/src/agent/executor.test.ts](packages/a2a-server/src/agent/executor.test.ts)
- [packages/a2a-server/src/agent/executor.ts](packages/a2a-server/src/agent/executor.ts)
- [packages/a2a-server/src/agent/task-event-driven.test.ts](packages/a2a-server/src/agent/task-event-driven.test.ts)
- [packages/a2a-server/src/agent/task.test.ts](packages/a2a-server/src/agent/task.test.ts)
- [packages/a2a-server/src/agent/task.ts](packages/a2a-server/src/agent/task.ts)
- [packages/a2a-server/src/commands/init.test.ts](packages/a2a-server/src/commands/init.test.ts)
- [packages/a2a-server/src/config/config.test.ts](packages/a2a-server/src/config/config.test.ts)
- [packages/a2a-server/src/config/config.ts](packages/a2a-server/src/config/config.ts)
- [packages/a2a-server/src/config/settings.test.ts](packages/a2a-server/src/config/settings.test.ts)
- [packages/a2a-server/src/config/settings.ts](packages/a2a-server/src/config/settings.ts)
- [packages/a2a-server/src/http/app.test.ts](packages/a2a-server/src/http/app.test.ts)
- [packages/a2a-server/src/http/app.ts](packages/a2a-server/src/http/app.ts)
- [packages/a2a-server/src/http/endpoints.test.ts](packages/a2a-server/src/http/endpoints.test.ts)
- [packages/a2a-server/src/types.ts](packages/a2a-server/src/types.ts)
- [packages/a2a-server/src/utils/executor_utils.ts](packages/a2a-server/src/utils/executor_utils.ts)
- [packages/a2a-server/src/utils/path_utils.ts](packages/a2a-server/src/utils/path_utils.ts)
- [packages/a2a-server/src/utils/testing_utils.ts](packages/a2a-server/src/utils/testing_utils.ts)
- [packages/cli/src/acp/acpSession.test.ts](packages/cli/src/acp/acpSession.test.ts)
- [packages/cli/src/acp/acpSession.ts](packages/cli/src/acp/acpSession.ts)
- [packages/cli/src/acp/acpUtils.test.ts](packages/cli/src/acp/acpUtils.test.ts)
- [packages/cli/src/acp/acpUtils.ts](packages/cli/src/acp/acpUtils.ts)
- [packages/cli/src/output-redirection.test.ts](packages/cli/src/output-redirection.test.ts)
- [packages/cli/src/ui/commands/copyCommand.test.ts](packages/cli/src/ui/commands/copyCommand.test.ts)
- [packages/cli/src/ui/commands/copyCommand.ts](packages/cli/src/ui/commands/copyCommand.ts)
- [packages/cli/src/ui/hooks/atCommandProcessor.test.ts](packages/cli/src/ui/hooks/atCommandProcessor.test.ts)
- [packages/cli/src/ui/hooks/atCommandProcessor.ts](packages/cli/src/ui/hooks/atCommandProcessor.ts)
- [packages/cli/src/ui/hooks/useCompletion.ts](packages/cli/src/ui/hooks/useCompletion.ts)
- [packages/cli/src/ui/utils/commandUtils.test.ts](packages/cli/src/ui/utils/commandUtils.test.ts)
- [packages/cli/src/ui/utils/commandUtils.ts](packages/cli/src/ui/utils/commandUtils.ts)
- [packages/core/src/utils/envExpansion.test.ts](packages/core/src/utils/envExpansion.test.ts)
- [packages/core/src/utils/envExpansion.ts](packages/core/src/utils/envExpansion.ts)
- [packages/core/src/utils/events.test.ts](packages/core/src/utils/events.test.ts)
- [packages/core/src/utils/events.ts](packages/core/src/utils/events.ts)

</details>



## Purpose and Scope

The Gemini CLI exposes its agent capabilities through two primary external protocols, enabling integration with IDEs and external agent orchestration systems.

| Protocol | Package | SDK | Primary Consumer |
|----------|---------|-----|-----------------|
| **ACP** (Agent Client Protocol) | `packages/cli/src/acp/` | `@agentclientprotocol/sdk` | Zed, VS Code, JetBrains |
| **A2A** (Agent-to-Agent) | `packages/a2a-server/` | `@a2a-js/sdk` | External agent orchestration |

The ACP integration runs within the CLI process, communicating via NDJSON over standard I/O. The A2A server is a standalone service designed for remote task execution and multi-agent coordination.

Sources: [packages/a2a-server/src/agent/task.ts:7-45](), [packages/cli/src/acp/acpSession.ts:7-45]()

---

## A2A Server Architecture and Task Management

The A2A server (`packages/a2a-server`) wraps the core Gemini CLI logic into a task-based execution model defined by the A2A protocol.

### Task Lifecycle and Execution Flow

The `Task` class is the central entity in the A2A server (`packages/a2a-server/src/agent/task.ts`), managing the lifecycle of an agent request from submission to completion. It bridges the A2A protocol's state machine with the internal CLI scheduler.

Title: A2A Task Execution Data Flow
```mermaid
graph TD
    subgraph "A2A Server Layer"
        Task["Task"]
        SchedulerEntity["Scheduler"]
        GeminiClientEntity["GeminiClient"]
        Task -->|"setupEventDrivenScheduler()"| SchedulerEntity
        Task -->|"geminiClient"| GeminiClientEntity
    end

    subgraph "Execution Loop"
        SchedulerEntity -->|"TOOL_CALL_START"| ToolExec["Tool Execution Pipeline"]
        ToolExec -->|"policyEngine.check()"| Confirm{"Confirmation Required?"}
        Confirm -->|"Yes"| Bus["MessageBus"]
        Confirm -->|"No"| Result["Tool Result"]
        Result -->|"process"| Task
    end

    subgraph "External Communication"
        Bus -->|"ExecutionEventBus"| Client["External A2A Client"]
        Client -->|"TOOL_CONFIRMATION_RESPONSE"| Response["MessageBus"]
        Response -->|"resume"| SchedulerEntity
    end
```

**Key Implementation Details:**
*   **Task Initialization**: Created via `Task.create()`, which initializes a `Scheduler` and extracts the `GeminiClient` from the config context [packages/a2a-server/src/agent/task.ts:116-162]().
*   **Event-Driven Scheduling**: Uses `setupEventDrivenScheduler` to handle tool calls asynchronously, mapping internal core events to A2A status updates [packages/a2a-server/src/agent/task.ts:127]().
*   **Tool Confirmation**: Pending tool calls are tracked in `pendingToolConfirmationDetails` [packages/a2a-server/src/agent/task.ts:81](). The server blocks the agent loop until the external orchestrator provides a response [packages/a2a-server/src/agent/task.ts:109-114]().
*   **Metadata**: The `getMetadata()` method exposes available tools and MCP server statuses (e.g., `DISCONNECTED`, `CONNECTED`) to the A2A orchestrator [packages/a2a-server/src/agent/task.ts:167-197]().
*   **Checkpointing**: The server supports restorable tool calls (like file edits) by creating git checkpoints before execution if enabled in settings, using `processRestorableToolCalls` [packages/a2a-server/src/agent/task.ts:39]().

Sources: [packages/a2a-server/src/agent/task.ts:75-197](), [packages/a2a-server/src/agent/task.test.ts:118-213]()

---

## Agent Client Protocol (ACP) Integration

The ACP integration (`packages/cli/src/acp/acpSession.ts`) allows IDE clients (like VS Code or Zed) to interact directly with the Gemini CLI chat session using the Agent Client Protocol SDK (`@agentclientprotocol/sdk`).

### ACP Session Protocol

Title: ACP Session Event and Permission Loop
```mermaid
graph TD
    subgraph "ACP Integration Layer"
        SessionCls["Session"]
        Connection["acp.AgentSideConnection"]
        CommandHandler["CommandHandler"]
        SessionCls -->|"connection"| Connection
        SessionCls -->|"commandHandler"| CommandHandler
    end

    subgraph "Event Handling"
        CoreEvents["coreEvents"] -->|"ApprovalModeChanged"| SessionCls
        CoreEvents -->|"RetryAttempt"| SessionCls
        MessageBus["MessageBus"] -->|"TOOL_CONFIRMATION_REQUEST"| SessionCls
    end

    subgraph "Execution Flow"
        SessionCls -->|"prompt()"| GeminiChat["GeminiChat"]
        GeminiChat -->|"sendMessageStream()"| Stream["AsyncGenerator<ServerGeminiStreamEvent>"]
        Stream -->|"sessionUpdate"| Connection
        SessionCls -->|"requestPermission()"| Connection
    end
```

**Implementation Details:**
*   **Session Management**: The `Session` class (`packages/cli/src/acp/acpSession.ts`) manages active prompt streaming, cancellation via `AbortController`, and command handling [packages/cli/src/acp/acpSession.ts:67-83]().
*   **Policy Enforcement**: Subscribes to `MessageBusType.TOOL_CONFIRMATION_REQUEST` to evaluate tool permissions against the `PolicyEngine` before notifying the IDE client [packages/cli/src/acp/acpSession.ts:90-179]().
*   **Event Forwarding**: Intercepts `ApprovalModeChanged` and `RetryAttempt` core events and pushes localized `sessionUpdate` messages across the ACP connection [packages/cli/src/acp/acpSession.ts:181-206]().

Sources: [packages/cli/src/acp/acpSession.ts:67-206](), [packages/cli/src/acp/acpSession.test.ts:84-192]()

---

## Configuration and Environment Isolation

The A2A server utilizes a specialized configuration loader and environment isolation layer to support multi-tenant or concurrent task execution within a single Node.js process.

### Task-Level Isolation via AsyncLocalStorage

*   **Environment Proxy**: The `envProxy` intercepts `process.env` reads and writes, using `envStorage` (`AsyncLocalStorage`) to scope environment variables per task execution [packages/a2a-server/src/config/config.ts:40-187]().
*   **Working Directory Isolation**: Monkey-patches `process.cwd()` and `process.chdir()` to enforce task-specific working directory boundaries [packages/a2a-server/src/config/config.ts:203-225]().
*   **Administrative Controls**: Applies organization-level policies and feature flags fetched via `fetchAdminControlsOnce` [packages/a2a-server/src/config/config.test.ts:156-181]().

Sources: [packages/a2a-server/src/config/config.ts:40-225](), [packages/a2a-server/src/config/config.test.ts:103-210]()

---

# Page: SDK and Programmatic API

# SDK and Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/a2a-server/package.json](packages/a2a-server/package.json)
- [packages/a2a-server/src/http/server.ts](packages/a2a-server/src/http/server.ts)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/nonInteractiveCli.test.ts](packages/cli/src/nonInteractiveCli.test.ts)
- [packages/cli/src/nonInteractiveCli.ts](packages/cli/src/nonInteractiveCli.ts)
- [packages/cli/src/nonInteractiveCliAgentSession.test.ts](packages/cli/src/nonInteractiveCliAgentSession.test.ts)
- [packages/cli/src/nonInteractiveCliAgentSession.ts](packages/cli/src/nonInteractiveCliAgentSession.ts)
- [packages/cli/src/utils/cleanup.test.ts](packages/cli/src/utils/cleanup.test.ts)
- [packages/cli/src/utils/cleanup.ts](packages/cli/src/utils/cleanup.ts)
- [packages/cli/src/utils/errors.ts](packages/cli/src/utils/errors.ts)
- [packages/cli/src/utils/formatError.test.ts](packages/cli/src/utils/formatError.test.ts)
- [packages/cli/src/utils/formatError.ts](packages/cli/src/utils/formatError.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/agent/content-utils.test.ts](packages/core/src/agent/content-utils.test.ts)
- [packages/core/src/agent/content-utils.ts](packages/core/src/agent/content-utils.ts)
- [packages/core/src/agent/legacy-agent-session.test.ts](packages/core/src/agent/legacy-agent-session.test.ts)
- [packages/core/src/agent/legacy-agent-session.ts](packages/core/src/agent/legacy-agent-session.ts)
- [packages/core/src/agent/tool-display-utils.test.ts](packages/core/src/agent/tool-display-utils.test.ts)
- [packages/core/src/agent/tool-display-utils.ts](packages/core/src/agent/tool-display-utils.ts)
- [packages/devtools/package.json](packages/devtools/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/test-utils/package.json](packages/test-utils/package.json)
- [packages/vscode-ide-companion/package.json](packages/vscode-ide-companion/package.json)
- [scripts/start.js](scripts/start.js)

</details>



The Gemini CLI provides a structured SDK via the `@google/gemini-cli-sdk` package, allowing developers to embed Gemini's agentic capabilities directly into other Node.js applications. This SDK abstracts the complexity of the core execution loop, tool registries, and session management, providing a high-level API for programmatic interaction.

## Package Architecture

The repository is structured as a monorepo where the SDK acts as a consumer-facing layer over the core logic found in `@google/gemini-cli-core`.

| Package | Responsibility |
| :--- | :--- |
| `@google/gemini-cli-sdk` | Public API for external integration and programmatic wrappers. [packages/sdk/package.json:2-4]() |
| `@google/gemini-cli-core` | Core logic: `LocalAgentExecutor`, `LegacyAgentProtocol`, `GeminiChat`, and Tool systems. [packages/core/package.json:2-4]() |
| `@google/gemini-cli` | The terminal-based reference implementation. [packages/cli/package.json:2-4]() |
| `@google/gemini-cli-a2a-server` | Agent-to-Agent protocol server for remote programmatic access. [packages/a2a-server/package.json:2-4]() |
| `@google/gemini-cli-devtools` | Chrome DevTools-compatible inspector for SDK sessions. [packages/devtools/package.json:2-3]() |

Sources: [package.json:8-10](), [packages/cli/package.json:32-34](), [packages/core/package.json:1-11](), [packages/a2a-server/package.json:1-14](), [packages/sdk/package.json:1-12](), [packages/devtools/package.json:1-13]()

## Key SDK Entities and Session Management

### GeminiCliAgent and GeminiCliSession
Programmatic interaction through the SDK relies on agent abstractions that manage conversation history, model execution, and tool dispatching. Under the hood, protocol wrappers manage session states, message streaming, and abort signaling [packages/core/src/agent/legacy-agent-session.ts:59-72]().

*   **Session Lifecycle**: Manages stream creation (`send`, `stream`), tool call dispatching, and asynchronous turn loops [packages/core/src/agent/legacy-agent-session.ts:108-139](), [packages/core/src/agent/legacy-agent-session.ts:156-172]().
*   **Event Trajectory**: Emits typed agent events corresponding to user inputs, model thoughts, tool invocations, and completion states [packages/core/src/agent/legacy-agent-session.ts:97-106](), [packages/core/src/agent/legacy-agent-session.ts:127-134]().

### LocalAgentExecutor
The SDK's programmatic execution is primarily handled by core execution schedulers and protocol handlers. This subsystem manages the lifecycle of an autonomous agent run, from initialization to task completion.

*   **Agent Loop**: Implements the core turn loop, calling tools iteratively until completion criteria are met.
*   **Isolation**: Creates isolated `ToolRegistry`, `PromptRegistry`, and resource scopes for each agent instance to ensure strict boundary enforcement.

Sources: [packages/core/src/agent/legacy-agent-session.ts:59-95]()

### Data Flow: SDK to Core
The following diagram illustrates how an SDK call translates into an autonomous agent loop within the core system using the agent session and scheduler infrastructure.

**Agent Execution Flow**
```mermaid
sequenceDiagram
    participant App as "ExternalApplication"
    participant SDK as "GeminiCliSession"
    participant Protocol as "LegacyAgentProtocol"
    participant Client as "GeminiClient"
    participant Sched as "Scheduler"

    App->>SDK: "send(payload)"
    SDK->>Protocol: "send(message)"
    Protocol->>Client: "sendMessageStream(initialParts)"
    
    loop "Turn Loop"
        Client-->>Protocol: "GeminiEventType.Content / Finished"
        Protocol->>Sched: "schedule(toolCalls)"
        Sched-->>Protocol: "CompletedToolCall results"
        Protocol->>Client: "sendMessageStream(results)"
    end

    Protocol-->>SDK: "StreamEvents"
    SDK-->>App: "Typed Result Stream"
```
Sources: [packages/core/src/agent/legacy-agent-session.ts:108-139](), [packages/core/src/agent/legacy-agent-session.ts:174-213]()

## Programmatic Tool Use

Tools are the primary mechanism by which the SDK interacts with the host environment. Programmatic tool execution in the agent context is managed via the `Scheduler` and tool registry bindings.

### Tool Authorization and Safety
When an agent is executed programmatically, the underlying execution environment ensures that only authorized tools are accessible, routing confirmations through event channels or policy engines.

**System Name Mapping**
| System Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| Agent Protocol Wrapper | `LegacyAgentProtocol` | [packages/core/src/agent/legacy-agent-session.ts:59-59]() |
| Session Dependencies | `LegacyAgentSessionDeps` | [packages/core/src/agent/legacy-agent-session.ts:48-55]() |
| API Interaction Client | `GeminiClient` | [packages/core/src/agent/legacy-agent-session.ts:68-68]() |
| Tool Execution Scheduler | `Scheduler` | [packages/core/src/agent/legacy-agent-session.ts:69-69]() |

Sources: [packages/core/src/agent/legacy-agent-session.ts:48-95]()

### Bridging Natural Language to Code Entities (Session Layer)
The SDK bridges the gap between natural language prompts and structured tool execution across client-server boundaries.

**NL to Code Entity Mapping (Session Layer)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMessage["'Analyze test coverage and fix failures'"]
        ModelResponse["'I will run the test suite using tool execution'"]
    end

    subgraph "Code Entity Space"
        Protocol["LegacyAgentProtocol"]
        Client["GeminiClient"]
        Scheduler["Scheduler"]
        EventStream["ServerGeminiStreamEvent"]
    end

    UserMessage --> Protocol
    Protocol -- "sendMessageStream" --> Client
    Client -- "AsyncGenerator" --> EventStream
    EventStream -- "GeminiEventType.ToolCall" --> Scheduler
    Scheduler -- "CompletedToolCall" --> Protocol
```
Sources: [packages/core/src/agent/legacy-agent-session.ts:108-139](), [packages/core/src/agent/legacy-agent-session.ts:199-208]()

### Bridging Natural Language to Code Entities (Execution Pipeline)
The mapping between high-level programmatic requests and concrete code execution entities within the core package.

**NL to Code Entity Mapping (Execution Pipeline)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PromptText["'Find configuration anomalies'"]
        ToolIntent["'Execute grep and read file tools'"]
    end

    subgraph "Code Entity Space"
        Config["Config"]
        Registry["ToolRegistry"]
        ToolCallReq["ToolCallRequestInfo"]
        ToolRes["CompletedToolCall"]
    end

    PromptText --> Config
    Config --> Registry
    Registry -- "getFunctionDeclarations" --> ToolCallReq
    ToolCallReq --> ToolRes
```
Sources: [packages/cli/src/nonInteractiveCliAgentSession.test.ts:160-186]()

## Configuration and Initialization

Programmatic use requires initializing the `Config` system, setting up the required client credentials, and providing appropriate context to the session runner.

*   **Context Management**: Configuration instances supply project root paths, session identifiers, and model parameters [packages/cli/src/nonInteractiveCliAgentSession.test.ts:178-205]().
*   **Client Initialization**: The `GeminiClient` handles message streaming, chat resumption, and sequence models [packages/cli/src/nonInteractiveCliAgentSession.test.ts:165-176]().

Sources: [packages/cli/src/nonInteractiveCliAgentSession.test.ts:160-206]()

## Remote SDK: A2A Server
For applications that cannot run the full CLI environment locally, the `@google/gemini-cli-a2a-server` package provides a remote programmatic API implementing the Agent-to-Agent protocol using `@a2a-js/sdk` [packages/a2a-server/package.json:28-28]().

**A2A Integration Mapping**
```mermaid
graph LR
    subgraph "Client Application"
        A2ASDK["@a2a-js/sdk"]
    end

    subgraph "A2A Server (@google/gemini-cli-a2a-server)"
        Express["Express App"]
        ServerRoute["HTTP/JSON-RPC Endpoints"]
    end

    subgraph "Core Package"
        Config["Config"]
        Client["GeminiClient"]
    end

    A2ASDK -- "A2A Protocol Requests" --> Express
    Express --> ServerRoute
    ServerRoute --> Config
    ServerRoute --> Client
```
Sources: [packages/a2a-server/package.json:1-37](), [packages/core/package.json:1-35]()

---

# Page: Browser Agent

# Browser Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration-tests/browser-agent.confirmation.responses](integration-tests/browser-agent.confirmation.responses)
- [integration-tests/browser-agent.persistent-session.responses](integration-tests/browser-agent.persistent-session.responses)
- [integration-tests/browser-agent.test.ts](integration-tests/browser-agent.test.ts)
- [packages/core/src/agents/browser/automationOverlay.ts](packages/core/src/agents/browser/automationOverlay.ts)
- [packages/core/src/agents/browser/browserAgentDefinition.ts](packages/core/src/agents/browser/browserAgentDefinition.ts)
- [packages/core/src/agents/browser/browserAgentFactory.test.ts](packages/core/src/agents/browser/browserAgentFactory.test.ts)
- [packages/core/src/agents/browser/browserAgentFactory.ts](packages/core/src/agents/browser/browserAgentFactory.ts)
- [packages/core/src/agents/browser/browserAgentInvocation.test.ts](packages/core/src/agents/browser/browserAgentInvocation.test.ts)
- [packages/core/src/agents/browser/browserAgentInvocation.ts](packages/core/src/agents/browser/browserAgentInvocation.ts)
- [packages/core/src/agents/browser/browserManager.test.ts](packages/core/src/agents/browser/browserManager.test.ts)
- [packages/core/src/agents/browser/browserManager.ts](packages/core/src/agents/browser/browserManager.ts)
- [packages/core/src/agents/browser/inputBlocker.test.ts](packages/core/src/agents/browser/inputBlocker.test.ts)
- [packages/core/src/agents/browser/inputBlocker.ts](packages/core/src/agents/browser/inputBlocker.ts)
- [packages/core/src/agents/browser/mcpToolWrapper.test.ts](packages/core/src/agents/browser/mcpToolWrapper.test.ts)
- [packages/core/src/agents/browser/mcpToolWrapper.ts](packages/core/src/agents/browser/mcpToolWrapper.ts)

</details>



The Browser Agent subsystem provides web automation, data extraction, and browser-based research capabilities for the Gemini CLI. It orchestrates a Chromium browser instance via the Model Context Protocol (MCP) using `chrome-devtools-mcp`, keeping browser tools isolated from the main agent registry [packages/core/src/agents/browser/browserManager.ts:11-18]().

## 1. Overview and Core Components

The browser agent operates as a specialized local sub-agent (`browser_agent`) that is invoked through delegation [packages/core/src/agents/browser/browserAgentDefinition.ts:27-28](). It manages browser lifecycles, handles user consent flows, injects safety overlays, enforces domain restrictions, and supports visual interaction tools [packages/core/src/agents/browser/browserManager.ts:11-33]().

### Key Architectural Classes
*   **`BrowserManager`**: Manages the Chromium lifecycle, profile directories, process connections via `StdioClientTransport`, and tool execution [packages/core/src/agents/browser/browserManager.ts:113-145]().
*   **`BrowserAgentInvocation`**: A specialized `BaseToolInvocation` implementing asynchronous setup, execution via `LocalAgentExecutor`, and resource teardown [packages/core/src/agents/browser/browserAgentInvocation.ts:58-61]().
*   **`McpToolInvocation` & `McpDeclarativeTool`**: Dynamic wrappers that convert MCP tool definitions into `DeclarativeTool` instances for the isolated browser execution context [packages/core/src/agents/browser/mcpToolWrapper.ts:61-64](), [packages/core/src/agents/browser/mcpToolWrapper.ts:209-212]().
*   **`BrowserAgentDefinition`**: Defines the system prompts, safety guardrails, structured output schema (`BrowserTaskResultSchema`), and operational rules [packages/core/src/agents/browser/browserAgentDefinition.ts:32-41](), [packages/core/src/agents/browser/browserAgentDefinition.ts:67-80]().

Sources: [packages/core/src/agents/browser/browserManager.ts:11-33](), [packages/core/src/agents/browser/browserAgentInvocation.ts:58-61](), [packages/core/src/agents/browser/mcpToolWrapper.ts:61-64](), [packages/core/src/agents/browser/browserAgentDefinition.ts:27-41]()

## 2. Architecture and Data Flow

The subsystem bridges high-level user goals into low-level Chrome DevTools Protocol (CDP) commands while maintaining strict isolation between the main agent tool registry and the browser's MCP client [packages/core/src/agents/browser/browserManager.ts:15-18]().

### System Entity Mapping

The following diagram associates natural language concepts with their concrete code implementations.

**Browser Agent Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Browser Agent"]
        B["Browser Tools"]
        C["Automation Overlay"]
        D["Input Blocker"]
        E["Task Executor"]
    end

    subgraph "CodeEntitySpace"
        A1["BrowserAgentInvocation"]
        A2["BrowserManager"]
        B1["McpDeclarativeTool"]
        B2["chrome-devtools-mcp.mjs"]
        C1["automationOverlay.ts"]
        D1["inputBlocker.ts"]
        E1["LocalAgentExecutor"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    D --- D1
    E --- E1
```
Sources: [packages/core/src/agents/browser/browserAgentInvocation.ts:58-61](), [packages/core/src/agents/browser/browserManager.ts:113-145](), [packages/core/src/agents/browser/mcpToolWrapper.ts:209-212](), [packages/core/src/agents/browser/automationOverlay.ts:1-18](), [packages/core/src/agents/browser/inputBlocker.ts:7-25](), [packages/core/src/agents/local-executor.ts:21-25]()

### Execution Flow

When an agent task is executed, `BrowserAgentInvocation` initializes the browser environment, executes the ReAct loop via `LocalAgentExecutor`, and performs final cleanup [packages/core/src/agents/browser/browserAgentInvocation.ts:103-110]().

**Browser Agent Execution Data Flow**
```mermaid
sequenceDiagram
    participant BAI as "BrowserAgentInvocation"
    participant BAF as "createBrowserAgentDefinition"
    participant BM as "BrowserManager"
    participant MCP as "chrome-devtools-mcp"
    participant Chrome as "ChromiumProcess"

    BAI->>BAF: "createBrowserAgentDefinition(config, messageBus)"
    BAF->>BM: "BrowserManager.getInstance(config)"
    BM->>BM: "ensureConnection()"
    BM->>MCP: "Spawn StdioClientTransport"
    MCP->>Chrome: "Launch/Connect with --isolated"
    BAF->>BM: "injectAutomationOverlay(browserManager)"
    BM->>Chrome: "evaluate_script(injectionScript)"
    BAF->>BM: "createMcpDeclarativeTools(...)"
    BM-->>BAF: "Return LocalAgentDefinition + Tools"
    BAF-->>BAI: "Definition & Manager"
    BAI->>BAI: "LocalAgentExecutor.create() & run()"
    loop "ReAct Loop"
        BAI->>BM: "callTool(toolName, params, signal)"
        BM->>MCP: "client.callTool()"
        MCP->>Chrome: "CDP Command (Input.dispatchMouseEvent)"
        Chrome-->>BAI: "Result (AXTree/Screenshot)"
    end
    BAI->>BM: "release() / cleanup"
```
Sources: [packages/core/src/agents/browser/browserAgentInvocation.ts:111-161](), [packages/core/src/agents/browser/browserAgentFactory.ts:83-111](), [packages/core/src/agents/browser/browserManager.ts:240-260](), [packages/core/src/agents/browser/mcpToolWrapper.ts:140-144]()

## 3. Browser Consent Flow

Before launching or connecting to a browser instance, `BrowserManager` checks and requests explicit user consent via `getBrowserConsentIfNeeded` [packages/core/src/agents/browser/browserManager.ts:27]() to ensure users are aware that an automated browser session is being initialized.

### Consent Verification Mechanics
*   **Prompting**: If consent has not been previously granted in the configuration or session, a prompt presents the security implications of browser automation.
*   **Rejection Handling**: If the user denies consent, the connection flow aborts, throwing an error that prevents `BrowserManager` from spawning `chrome-devtools-mcp` [packages/core/src/agents/browser/browserManager.ts:27]().

Sources: [packages/core/src/agents/browser/browserManager.ts:27]()

## 4. Lifecycle Management and Concurrency

`BrowserManager` maintains singleton instances keyed by session mode and profile path (`sessionMode:profilePath`) [packages/core/src/agents/browser/browserManager.ts:127-132]().

### Concurrency and Session Modes
*   **Persistent / Existing Mode**: Only one browser instance is permitted at a time. Concurrent tasks throw an error requiring sequential execution or switching to isolated mode [packages/core/src/agents/browser/browserManager.ts:138-164]().
*   **Isolated Mode**: Parallel instances are permitted up to `MAX_PARALLEL_INSTANCES` (5), with each instance receiving an isolated temporary profile directory [packages/core/src/agents/browser/browserManager.ts:121-121](), [packages/core/src/agents/browser/browserManager.ts:166-172]().
*   **Navigation & Overlay Re-injection**: Because `chrome-devtools-mcp` is stateless and does not emit protocol notifications on full-page reloads, `BrowserManager` intercepts tools in `POTENTIALLY_NAVIGATING_TOOLS` (e.g., `click`, `navigate_page`, `press_key`) and automatically re-injects the automation overlay upon success [packages/core/src/agents/browser/browserManager.ts:67-81]().

Sources: [packages/core/src/agents/browser/browserManager.ts:113-172](), [packages/core/src/agents/browser/browserManager.ts:67-81]()

## 5. Tool Discovery and MCP Wrapper

Browser tools are discovered dynamically from `chrome-devtools-mcp` via `client.listTools()` at runtime [packages/core/src/agents/browser/browserManager.ts:310-330]().

### Tool Isolation
Unlike standard MCP integrations that register tools in the global `ToolRegistry`, browser tools are wrapped via `createMcpDeclarativeTools` and supplied solely to the browser agent's internal executor [packages/core/src/agents/browser/browserAgentFactory.ts:104-111](). This prevents the generalist orchestrator model from invoking low-level browser primitives (like coordinate or UID clicks) without proper accessibility tree context.

Sources: [packages/core/src/agents/browser/browserManager.ts:11-18](), [packages/core/src/agents/browser/browserAgentFactory.ts:104-111]()

## 6. System Prompts and Security Policies

The browser agent enforces strict security guardrails through its system prompt and policy engine rules [packages/core/src/agents/browser/browserAgentDefinition.ts:52-78](), [packages/core/src/agents/browser/browserAgentFactory.ts:114-150]().

### Domain Restrictions
When `allowedDomains` is configured, navigation tools validate target URLs. If a navigation targets a blocked domain, a `DomainNotAllowedError` is raised, terminating the agent immediately to prevent security bypasses via proxy services [packages/core/src/agents/browser/browserManager.ts:46-51](), [packages/core/src/agents/browser/browserAgentDefinition.ts:67-78]().

### Policy Engine Integration
`browserAgentFactory` registers high-priority policy rules:
*   **Sensitive Actions**: Tools like `fill`, `fill_form`, `upload_file`, and `evaluate_script` trigger user confirmation prompts (`PolicyDecision.ASK_USER`) when configured [packages/core/src/agents/browser/browserAgentFactory.ts:121-135]().
*   **Read-Only Optimization**: Read-only tools (e.g., `take_snapshot`, `take_screenshot`) are automatically allowlisted (`PolicyDecision.ALLOW`) to reduce interaction noise [packages/core/src/agents/browser/browserAgentFactory.ts:137-149]().

Sources: [packages/core/src/agents/browser/browserManager.ts:46-51](), [packages/core/src/agents/browser/browserAgentDefinition.ts:67-78](), [packages/core/src/agents/browser/browserAgentFactory.ts:114-150]()

## 7. Visual Tools and Safety Overlays

The browser agent incorporates visual indicators and input security mechanisms during active automation sessions.

### Automation Overlay (`automationOverlay.ts`)
Injects a pulsating blue border (`__gemini_automation_overlay`) around the viewport using the Web Animations API to remain compatible with strict Content Security Policies (CSP) [packages/core/src/agents/browser/automationOverlay.ts:10-18]().

### Input Blocker (`inputBlocker.ts`)
When enabled, a transparent overlay (`__gemini_input_blocker`) intercepts user input events (`click`, `keydown`, `wheel`, etc.) and displays an informational pill at the bottom center of the screen [packages/core/src/agents/browser/inputBlocker.ts:7-128]().
*   **Suspension Mechanism**: For interactive tools in `INTERACTIVE_TOOLS` (`click`, `click_at`, `fill`, `hover`, etc.), the overlay's CSS `pointer-events` property is temporarily toggled to `none` via `suspendInputBlocker` so CDP interactability checks pass without DOM mutations or visual flickering, then restored to `auto` via `resumeInputBlocker` [packages/core/src/agents/browser/mcpToolWrapper.ts:48-56](), [packages/core/src/agents/browser/mcpToolWrapper.ts:136-164](), [packages/core/src/agents/browser/inputBlocker.ts:175-191]().

Sources: [packages/core/src/agents/browser/automationOverlay.ts:10-18](), [packages/core/src/agents/browser/inputBlocker.ts:7-191](), [packages/core/src/agents/browser/mcpToolWrapper.ts:48-56](), [packages/core/src/agents/browser/mcpToolWrapper.ts:136-164]()

---

# Page: DevTools and Debugging

# DevTools and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/a2a-server/package.json](packages/a2a-server/package.json)
- [packages/a2a-server/src/http/server.ts](packages/a2a-server/src/http/server.ts)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/ui/components/RawMarkdownIndicator.tsx](packages/cli/src/ui/components/RawMarkdownIndicator.tsx)
- [packages/cli/src/ui/components/messages/DiffRenderer.test.tsx](packages/cli/src/ui/components/messages/DiffRenderer.test.tsx)
- [packages/cli/src/ui/components/messages/DiffRenderer.tsx](packages/cli/src/ui/components/messages/DiffRenderer.tsx)
- [packages/cli/src/ui/components/messages/GeminiMessage.test.tsx](packages/cli/src/ui/components/messages/GeminiMessage.test.tsx)
- [packages/cli/src/ui/components/messages/GeminiMessage.tsx](packages/cli/src/ui/components/messages/GeminiMessage.tsx)
- [packages/cli/src/ui/components/messages/GeminiMessageContent.tsx](packages/cli/src/ui/components/messages/GeminiMessageContent.tsx)
- [packages/cli/src/ui/components/messages/UserMessage.tsx](packages/cli/src/ui/components/messages/UserMessage.tsx)
- [packages/cli/src/ui/components/messages/UserShellMessage.tsx](packages/cli/src/ui/components/messages/UserShellMessage.tsx)
- [packages/cli/src/ui/components/messages/__snapshots__/GeminiMessage.test.tsx.snap](packages/cli/src/ui/components/messages/__snapshots__/GeminiMessage.test.tsx.snap)
- [packages/cli/src/ui/constants.ts](packages/cli/src/ui/constants.ts)
- [packages/cli/src/ui/utils/CodeColorizer.tsx](packages/cli/src/ui/utils/CodeColorizer.tsx)
- [packages/cli/src/ui/utils/fileUtils.ts](packages/cli/src/ui/utils/fileUtils.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/devtools/package.json](packages/devtools/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/test-utils/package.json](packages/test-utils/package.json)
- [packages/vscode-ide-companion/package.json](packages/vscode-ide-companion/package.json)
- [scripts/start.js](scripts/start.js)

</details>



The Gemini CLI provides a comprehensive debugging suite via the `@google/gemini-cli-devtools` package and an integrated telemetry and logging system (`[packages/devtools/package.json:1-32]()`). This enables developers to inspect internal CLI sessions, network traffic to LLM providers, tool execution lifecycles, and internal console metrics through dedicated inspection tools and observability backends.

## Overview of @google/gemini-cli-devtools

The `@google/gemini-cli-devtools` package houses the client-side UI assets and the WebSocket server implementation responsible for real-time state streaming (`[packages/devtools/package.json:1-32]()`).

### Key Capabilities
*   **Network and API Inspection**: Inspects raw requests and responses interacting with Gemini and Vertex AI APIs via structured logging (`[packages/core/package.json:1-120]()`).
*   **Console and Log Aggregation**: Filters system logs by category, including model routing decisions and session lifecycle stats.
*   **Telemetry Monitoring**: Tracks real-time context breakdowns, system instructions, tool definitions, and token utilization.

Sources: `[packages/devtools/package.json:1-32]()`, `[packages/core/package.json:1-120]()`.

## Architecture and Data Flow

The DevTools system operates on a producer-consumer model where the CLI core acts as the event producer, dispatching telemetry events to registered sinks, while the DevTools UI and external exporters act as consumers (`[packages/core/package.json:1-120]()`).

### WebSocket Server Architecture
The DevTools package uses a WebSocket server (`[packages/devtools/package.json:29-31]()`) to push live updates to the inspector client. Concurrently, the core application runs an IDE server (`[packages/vscode-ide-companion/package.json:1-147]()`) using Model Context Protocol (MCP) over HTTP to synchronize workspace states with IDE companions like VS Code.

### Data Flow Diagram: CLI to DevTools and IDE

Title: "CLI Session Telemetry and IDE Synchronization Flow"
```mermaid
graph TD
    subgraph "CLI_Core_Process"
        [Loggers] -- "Captures" --> [TelemetryEvents]
        [TelemetryEvents] -- "Buffers_in" --> [CoreSDK]
        [CoreSDK] -- "Dispatches_to" --> [ClearcutLogger]
        [CoreSDK] -- "Dispatches_to" --> [OTELExporters]
    end

    subgraph "Observability_Consumers"
        [ClearcutLogger] -- "Sends_to" --> [GoogleClearcutAPI]
        [OTELExporters] -- "Sends_to" --> [OTLPEndpoint]
    end

    subgraph "IDE_Companion"
        [IDEServer] -- "MCP_over_HTTP" --> [VSCodeExtension]
        [VSCodeExtension] -- "Updates" --> [DiffManager]
    end
```
Sources: `[packages/devtools/package.json:1-32]()`, `[packages/vscode-ide-companion/package.json:1-147]()`.

## Enabling DevTools and Debugging

DevTools and debugging flags are configured via environment variables and settings parameters (`[package.json:20-23](), [packages/vscode-ide-companion/package.json:37-41]()`).

### 1. Debug Mode and Tracing
To enable internal debug tracing, initialize the CLI with `GEMINI_TELEMETRY_ENABLED=true` and `GEMINI_TELEMETRY_TRACES_ENABLED=true` (`[package.json:20-23]()`).

### 2. IDE Debugging Integration
For debugging interactions between the CLI and VS Code, `IDEServer` provides an MCP-compliant endpoint secured by a startup-generated authentication token (`[packages/vscode-ide-companion/package.json:37-41]()`).

### 3. Telemetry Target Configuration
The `GEMINI_TELEMETRY_TARGET` variable controls log routing:
*   `local`: Routes telemetry to a local OTLP collector.
*   `gcp`: Routes telemetry directly to Google Cloud monitoring and logging services (`[packages/core/package.json:28-30]()`).

Sources: `[package.json:20-23]`, `[packages/vscode-ide-companion/package.json:37-41]`, `[packages/core/package.json:28-30]()`.

## Telemetry and Event Inspection

The metrics and event tracking subsystems record critical performance and behavioral data:

| System Component | Entity | Purpose |
| :--- | :--- | :--- |
| **Tool Calls** | `logToolCall` | Records tool execution duration, success status, and decision outcomes (`[packages/core/package.json:1-120]()`). |
| **API Traffic** | `logApiResponse` | Records input, output, and thinking token counts alongside latency (`[packages/core/package.json:1-120]()`). |
| **Session State** | `StartSessionEvent` | Captures CLI configuration parameters, active tools, and MCP server counts (`[packages/core/package.json:1-120]()`). |
| **Performance** | `recordStartupPerformance` | Monitors CLI startup duration and resource utilization (`[packages/core/package.json:1-120]()`). |

### Debugging Logic Mapping (Part 1)

Title: "Runtime Observability Concept to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        [MonitorToolLatency]
        [InspectTokenCounts]
        [TraceIDEContext]
    end

    subgraph "Code_Entity_Space"
        [recordToolCallMetrics]
        [recordTokenUsageMetrics]
        [IdeContextNotificationSchema]
    end

    [MonitorToolLatency] --> [recordToolCallMetrics]
    [InspectTokenCounts] --> [recordTokenUsageMetrics]
    [TraceIDEContext] --> [IdeContextNotificationSchema]

    [recordToolCallMetrics] -- "Defined_In" --> [package.json_1]
    [recordTokenUsageMetrics] -- "Defined_In" --> [package.json_2]
    [IdeContextNotificationSchema] -- "Defined_In" --> [package.json_3]
```
Sources: `[packages/core/package.json:1-120]()`, `[packages/vscode-ide-companion/package.json:1-147]()`.

### Debugging Logic Mapping (Part 2)

Title: "Event Logging and Telemetry Pipeline Mapping"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        [LogAPIRequestTraffic]
        [CaptureSessionStartMetrics]
        [RecordStartupPerformance]
    end

    subgraph "Code_Entity_Space"
        [logApiRequest]
        [ClearcutLogger]
        [recordStartupPerformance]
    end

    [LogAPIRequestTraffic] --> [logApiRequest]
    [CaptureSessionStartMetrics] --> [ClearcutLogger]
    [RecordStartupPerformance] --> [recordStartupPerformance]

    [logApiRequest] -- "Defined_In" --> [package.json_1]
    [ClearcutLogger] -- "Defined_In" --> [package.json_2]
    [recordStartupPerformance] -- "Defined_In" --> [package.json_3]
```
Sources: `[packages/core/package.json:1-120]()`, `[packages/devtools/package.json:1-32]()`.

## Implementation Details

### Clearcut Logging Implementation
The `ClearcutLogger` maps internal events to structured telemetry keys (`[packages/core/package.json:28-30]()`). It protects sensitive payloads via serialization utilities and injects client installation identifiers.

### IDE Context Synchronization
The `OpenFilesManager` tracks active workspace files and broadcasts modifications through `IDEServer` (`[packages/vscode-ide-companion/package.json:1-147]()`), providing the agent with workspace awareness during debugging sessions.

### Metrics Recording
Metrics are emitted via the OpenTelemetry `Meter` API, tracking indicators ranging from tool call latency to chat error frequencies (`[packages/core/package.json:35-52]()`).

Sources: `[packages/core/package.json:28-52]()`, `[packages/vscode-ide-companion/package.json:1-147]()`.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/skills/pr-creator/SKILL.md](.gemini/skills/pr-creator/SKILL.md)
- [GEMINI.md](GEMINI.md)
- [docs/integration-tests.md](docs/integration-tests.md)
- [evals/subagents.eval.ts](evals/subagents.eval.ts)
- [integration-tests/globalSetup.ts](integration-tests/globalSetup.ts)
- [integration-tests/tsconfig.json](integration-tests/tsconfig.json)
- [packages/core/src/test-utils/index.ts](packages/core/src/test-utils/index.ts)
- [packages/core/src/test-utils/mock-tool.ts](packages/core/src/test-utils/mock-tool.ts)
- [packages/test-utils/index.ts](packages/test-utils/index.ts)
- [packages/test-utils/src/fixtures/agents.ts](packages/test-utils/src/fixtures/agents.ts)
- [packages/test-utils/src/index.ts](packages/test-utils/src/index.ts)
- [scripts/deflake.js](scripts/deflake.js)

</details>



## Purpose and Scope

This page provides an overview of the development environment, repository structure, and common workflows for contributors working on the Gemini CLI codebase. It covers monorepo organization, package dependencies, build systems, testing infrastructures, CI/CD pipelines, and repository automation tools.

For detailed information about specific development topics, see the following child pages:
- **Development Setup**: Explain how to set up a development environment, run the CLI from source, and development workflows. See [Development Setup](#6.1).
- **Build System and Bundling**: Document `esbuild` configuration, bundling process, WASM/ripgrep handling, environment variable injection, and artifacts. See [Build System and Bundling](#6.2).
- **Testing Infrastructure**: Explain test utilities, `vitest` configuration, unit tests, integration tests, sandbox tests, mock systems, and the `TestRig` harness. See [Testing Infrastructure](#6.3).
- **Behavioral Evaluations (Evals)**: Document the evals framework for testing model behavior, `evalTest` helper, `ALWAYS_PASSES` vs `USUALLY_PASSES` policies, promotion process, and nightly reporting. See [Behavioral Evaluations (Evals)](#6.4).
- **Performance and Memory Testing**: Document regression test harnesses (`PerfTestHarness`, `MemoryTestHarness`), baseline management, IQR filtering, and nightly CI integration. See [Performance and Memory Testing](#6.5).
- **CI/CD and Release Process**: Document continuous integration, release channels (`@preview`, `@latest`, `@nightly`), patch release workflow, and deployment pipeline. See [CI/CD and Release Process](#6.6).
- **Repository Automation and Caretaker Agent**: Document repo automation tooling: GitHub Actions for issue/PR triage, `.github/scripts` helpers, Cloud Run services, and `.gemini/` maintenance skills. See [Repository Automation and Caretaker Agent](#6.7).

Sources: [GEMINI.md:1-96]()

---

## Repository Structure

The Gemini CLI is organized as a monorepo using npm workspaces [GEMINI.md:20](). The repository contains multiple packages that work together to provide the complete CLI experience, shared utilities, and integration components.

### Monorepo Architecture

```mermaid
graph TB
    subgraph "Root_Package"
        Root["@google/gemini-cli<br/>(root package.json)"]
    end
    
    subgraph "Core_Packages"
        CLI["@google/gemini-cli<br/>packages/cli/"]
        Core["@google/gemini-cli-core<br/>packages/core/"]
        SDK["@google/gemini-cli-sdk<br/>packages/sdk/"]
    end
    
    subgraph "Server_Packages"
        A2A["@google/gemini-cli-a2a-server<br/>packages/a2a-server/"]
    end
    
    subgraph "Integration_Packages"
        VSCode["gemini-cli-vscode-ide-companion<br/>packages/vscode-ide-companion/"]
    end
    
    subgraph "Development_Packages"
        TestUtils["@google/gemini-cli-test-utils<br/>packages/test-utils/"]
        Devtools["@google/gemini-cli-devtools<br/>packages/devtools/"]
    end
    
    Root --> CLI
    Root --> Core
    Root --> SDK
    Root --> A2A
    Root --> VSCode
    Root --> TestUtils
    Root --> Devtools
    
    CLI --> Core
    A2A --> Core
    SDK --> Core
    TestUtils --> Core
    Devtools --> CLI
```

Sources: [GEMINI.md:20-30]()

### Package Descriptions

| Package | Purpose |
|---------|---------|
| `@google/gemini-cli` | Main CLI application with terminal UI (`Ink`/`React`), input processing, and display rendering [GEMINI.md:21-22](). |
| `@google/gemini-cli-core` | Backend logic, API orchestration (`GeminiClient`), prompt construction, and tool execution [GEMINI.md:23-24](). |
| `@google/gemini-cli-sdk` | Programmatic SDK for embedding Gemini CLI capabilities [GEMINI.md:26](). |
| `@google/gemini-cli-a2a-server` | Experimental Agent-to-Agent server protocol implementation [GEMINI.md:25](). |
| `gemini-cli-vscode-ide-companion` | VS Code extension pairing with the CLI [GEMINI.md:29](). |
| `@google/gemini-cli-test-utils` | Shared test utilities, test rig, and regression test harnesses [GEMINI.md:28](). |
| `@google/gemini-cli-devtools` | Integrated developer tools including network and console inspectors [GEMINI.md:27](). |

Sources: [GEMINI.md:20-30]()

---

## Development Workflow

### Contributing Code

The project follows a standard contribution process. Contributors are required to sign the Google CLA [GEMINI.md:69-70]() and follow [Conventional Commits](https://www.conventionalcommits.org/) standards [GEMINI.md:74-75]().

1.  **Environment Setup**: Use Node.js >=20.0.0 (recommended ~20.19.0) [GEMINI.md:13]().
2.  **Dependencies**: Run `npm install` to set up workspace links [GEMINI.md:33]().
3.  **Development**: Make changes and run `npm run start` or `npm run debug` (which enables the Node.js inspector) [GEMINI.md:37-38]().
4.  **Pull Requests**: Use the `pr-creator` skill [.gemini/skills/pr-creator/SKILL.md:1-6]() which enforces branch management, preflight checks, and template adherence [.gemini/skills/pr-creator/SKILL.md:13-62]().
5.  **Verification**: Run `npm run preflight` to execute clean, install, build, lint, type check, and unit tests [GEMINI.md:57-64]().

Sources: [GEMINI.md:13-81](), [.gemini/skills/pr-creator/SKILL.md:1-93]()

### Common Development Commands

| Command | Purpose |
|---------|---------|
| `npm run build:all` | Builds packages, sandbox containers, and VS Code companion [GEMINI.md:34-35](). |
| `npm run bundle` | Creates the release bundle via `esbuild` [GEMINI.md:39](). |
| `npm run test` | Runs unit tests across all packages using `vitest` [GEMINI.md:45](). |
| `npm run test:e2e` | Runs end-to-end integration tests [GEMINI.md:46](), [docs/integration-tests.md:32-36](). |
| `npm run test:perf` | Runs performance regression tests against baselines [GEMINI.md:52](), [docs/integration-tests.md:173-176](). |
| `npm run test:memory` | Runs memory regression tests against baselines [GEMINI.md:50](), [docs/integration-tests.md:132-135](). |
| `npm run clean` | Removes build artifacts and distribution directories [GEMINI.md:40](). |

Sources: [GEMINI.md:33-66](), [docs/integration-tests.md:32-176]()

---

## Build System and Bundling

The build process transforms TypeScript source files into optimized distribution artifacts using `esbuild` [GEMINI.md:18](). For details on esbuild configuration, bundling workflows, WASM/ripgrep binary packaging, environment variable injection, and output artifacts, see [Build System and Bundling](#6.2).

### Build and Asset Aggregation

```mermaid
graph TD
    subgraph "Source_Space"
        TS["TypeScript (.ts/.tsx)"]
        Assets["Assets (.sb/.toml/.md)"]
    end

    subgraph "Process_Space"
        Build["npm run build"]
        Bundle["npm run bundle"]
    end

    subgraph "Artifact_Space"
        Dist["packages/*/dist/"]
        Standalone["/bundle/gemini.js"]
    end

    TS --> Build
    Build --> Dist
    Dist --> Bundle
    Assets --> Bundle
    Bundle --> Standalone
```

Sources: [GEMINI.md:34-39](), [docs/integration-tests.md:17-22]()

---

## Testing Infrastructure and Quality Assurance

The project employs a multi-tiered testing strategy spanning unit tests, integration test suites, and behavior evaluations. For details on test utilities, `vitest` configuration, sandbox execution modes, and the `TestRig` harness, see [Testing Infrastructure](#6.3).

### Behavioral Evaluations (Evals)

Evals test model behavior against defined policies using the `evalTest` helper [evals/subagents.eval.ts:83]():
- **ALWAYS_PASSES**: Core deterministic checks that must pass 100% of the time.
- **USUALLY_PASSES**: Behavioral assertions involving model reasoning and tool use under non-deterministic conditions [evals/subagents.eval.ts:83]().

For details on the evals framework, policies, and nightly reporting, see [Behavioral Evaluations (Evals)](#6.4).

### Performance and Memory Testing

Specialized regression test harnesses monitor resource consumption:
- **Memory Testing**: `MemoryTestHarness` in `@google/gemini-cli-test-utils` tracks heap growth, enforces median snapshots, and compares against `memory-tests/baselines.json` [docs/integration-tests.md:120-159]().
- **Performance Testing**: `PerfTestHarness` measures wall-clock time (`performance.now()`), CPU usage, and event loop delay with IQR outlier filtering against `perf-tests/baselines.json` [docs/integration-tests.md:160-201]().

For details on baseline management and CI integration, see [Performance and Memory Testing](#6.5).

Sources: [docs/integration-tests.md:120-201](), [evals/subagents.eval.ts:83-230](), [packages/test-utils/src/index.ts:1-15]()

---

## CI/CD and Release Process

Continuous integration workflows validate pull requests and commit hashes across multiple OS and sandbox matrices. The release pipeline publishes packages across multiple release channels:
- **@preview**: Published weekly on Tuesdays for early testing.
- **@latest**: Stable channel promoted from preview releases.
- **@nightly**: Daily builds from the `main` branch.

For details on deployment pipelines and patch workflows, see [CI/CD and Release Process](#6.6).

Sources: [GEMINI.md:50-53]()

---

## Repository Automation and Caretaker Agent

The repository utilizes automated tooling to streamline maintenance and community contributions:
- **GitHub Actions**: Automated workflows for issue and pull request triage, labeling, and duplication checks.
- **Helper Scripts**: Automation utilities located in `.github/scripts/` and `scripts/`.
- **Caretaker Agent**: Cloud Run services handling ingestion, triage worker queues, and egress operations alongside `gemini-cli-bot` metrics.
- **Maintenance Skills**: Dedicated `.gemini/` skill folders (like `pr-creator`) used by agents and developers for documentation maintenance [.gemini/skills/pr-creator/SKILL.md:1-6]().

For details on configuring and running repository automation services, see [Repository Automation and Caretaker Agent](#6.7).

Sources: [.gemini/skills/pr-creator/SKILL.md:1-93]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/skills/pr-creator/SKILL.md](.gemini/skills/pr-creator/SKILL.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [GEMINI.md](GEMINI.md)
- [docs/integration-tests.md](docs/integration-tests.md)
- [evals/subagents.eval.ts](evals/subagents.eval.ts)
- [integration-tests/globalSetup.ts](integration-tests/globalSetup.ts)
- [integration-tests/tsconfig.json](integration-tests/tsconfig.json)
- [packages/core/src/routing/strategies/defaultStrategy.test.ts](packages/core/src/routing/strategies/defaultStrategy.test.ts)
- [packages/core/src/routing/strategies/defaultStrategy.ts](packages/core/src/routing/strategies/defaultStrategy.ts)
- [packages/core/src/routing/strategies/fallbackStrategy.test.ts](packages/core/src/routing/strategies/fallbackStrategy.test.ts)
- [packages/core/src/routing/strategies/fallbackStrategy.ts](packages/core/src/routing/strategies/fallbackStrategy.ts)
- [packages/core/src/routing/strategies/overrideStrategy.test.ts](packages/core/src/routing/strategies/overrideStrategy.test.ts)
- [packages/core/src/routing/strategies/overrideStrategy.ts](packages/core/src/routing/strategies/overrideStrategy.ts)
- [packages/core/src/test-utils/index.ts](packages/core/src/test-utils/index.ts)
- [packages/core/src/test-utils/mock-tool.ts](packages/core/src/test-utils/mock-tool.ts)
- [packages/test-utils/index.ts](packages/test-utils/index.ts)
- [packages/test-utils/src/fixtures/agents.ts](packages/test-utils/src/fixtures/agents.ts)
- [packages/test-utils/src/index.ts](packages/test-utils/src/index.ts)
- [packages/vscode-ide-companion/NOTICES.txt](packages/vscode-ide-companion/NOTICES.txt)
- [packages/vscode-ide-companion/scripts/generate-notices.js](packages/vscode-ide-companion/scripts/generate-notices.js)
- [scripts/check-lockfile.js](scripts/check-lockfile.js)
- [scripts/deflake.js](scripts/deflake.js)
- [scripts/get-release-version.js](scripts/get-release-version.js)
- [scripts/lint.js](scripts/lint.js)
- [scripts/prepare-package.js](scripts/prepare-package.js)
- [scripts/tests/get-release-version.test.js](scripts/tests/get-release-version.test.js)
- [scripts/version.js](scripts/version.js)

</details>



This page explains how to set up a development environment for contributing to the Gemini CLI codebase. It covers cloning the repository, installing workspace dependencies, building from source, executing the CLI in development mode, and navigating the testing and development workflows.

For information about the build system and bundling process, see [6.2 Build System and Bundling](). For testing infrastructure, see [6.3 Testing Infrastructure](). For end-user installation, see [2.1 Installation and Setup]().

Sources: [GEMINI.md:1-41](), [CONTRIBUTING.md:10-15]()

---

## Prerequisites and Toolchains

Development requires specific toolchains and runtime versions configured across the monorepo workspace.

| Requirement | Version | Purpose | Code Pointer |
|------------|---------|---------|--------------|
| Node.js | `>= 20.0.0` (Recommended `~20.19.0`) | Runtime environment | [GEMINI.md:13-13]() |
| npm | Included with Node.js | Package manager for workspaces | [GEMINI.md:20-20]() |
| Python | `3.x` | Required for linting tools (`yamllint`) | [scripts/lint.js:105-113]() |
| Git | Any recent version | Version control and branch management | [CONTRIBUTING.md:17-56]() |

Sources: [GEMINI.md:13-20](), [scripts/lint.js:105-113]()

---

## Repository Structure and Monorepo Architecture

The Gemini CLI codebase is organized as a monorepo managed via npm workspaces.

### Monorepo Architecture

The following diagram bridges architectural system concepts to their concrete file and workspace package entities within the monorepo.

```mermaid
graph TB
    subgraph "Workspace Configuration"
        RootPkg["package.json"]
        GMD["GEMINI.md"]
        TSConfig["tsconfig.json"]
    end
    
    subgraph "Core Packages"
        CLI["packages/cli"]
        Core["packages/core"]
        Devtools["packages/devtools"]
        SDK["packages/sdk"]
    end
    
    subgraph "Execution and Test Harnesses"
        StartScript["scripts/start.js"]
        TestUtils["packages/test-utils"]
    end
    
    RootPkg --> CLI
    RootPkg --> Core
    CLI --> Core
    SDK --> Core
    StartScript --> CLI
    TestUtils --> Core
```

### Workspace Packages Overview

*   `packages/cli/`: User-facing terminal UI, input processing, and Ink-based display rendering [GEMINI.md:21-22]().
*   `packages/core/`: Backend logic, Gemini API orchestration, prompt construction, and tool execution [GEMINI.md:23-24]().
*   `packages/devtools/`: Integrated developer tools including a Network and Console inspector [GEMINI.md:27-27]().
*   `packages/sdk/`: Programmatic SDK for embedding Gemini CLI capabilities into external applications [GEMINI.md:26-26]().
*   `packages/test-utils/`: Shared testing infrastructure, including `TestRig`, `MemoryTestHarness`, and `PerfTestHarness` [packages/test-utils/src/index.ts:1-15]().

Sources: [GEMINI.md:20-29](), [packages/test-utils/src/index.ts:1-15]()

---

## Initial Setup and Installation

### Clone and Install

Execute the following commands to clone the repository and install workspace dependencies:

```bash
# Clone the repository
git clone https://github.com/google-gemini/gemini-cli.git
cd gemini-cli

# Install dependencies for all workspace packages
npm install

# Build all packages, sandbox, and VS Code companion
npm run build:all
```

### Development Environment Configuration

*   **API Keys**: Configure your environment with `GEMINI_API_KEY` or `GOOGLE_API_KEY`.
*   **Sandboxing**: For testing tool execution in isolation, ensure Docker or Podman is installed [docs/integration-tests.md:103-118]().
*   **Linters Setup**: Use `scripts/lint.js` to automatically set up required linters like `actionlint`, `shellcheck`, and `yamllint` [scripts/lint.js:185-203]().
*   **Cleaning**: Use `npm run clean` to remove `node_modules`, `dist` directories across all workspaces, and generated build artifacts [GEMINI.md:40-40]().

Sources: [GEMINI.md:33-40](), [docs/integration-tests.md:103-118](), [scripts/lint.js:185-203]()

---

## Development Workflow and Execution Flow

### Local Execution Pipeline

The development workflow relies on `scripts/start.js` to strip CI environment variables, configure development flags, and spawn the CLI entry point from source.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Launcher as "scripts/start.js"
    participant CLIEntry as "packages/cli/index.ts"
    participant CoreEngine as "packages/core"

    Dev->>Launcher: "npm run start"
    Launcher->>CLIEntry: spawn node with CLI_VERSION & DEV=true
    CLIEntry->>CLIEntry: run() / getMemoryNodeArgs()
    CLIEntry->>CoreEngine: import { main } from './src/gemini.js'
    CoreEngine-->>CLIEntry: Initialize AppContainer & ToolRegistry
    CLIEntry-->>Dev: Interactive Ink UI Rendered
```

### Useful Development Commands

| Command | Action | Code Reference / Purpose |
|---------|--------|--------------------------|
| `npm run start` | Runs CLI in development mode | [GEMINI.md:37-37]() |
| `npm run debug` | Runs CLI with Node.js inspector | [GEMINI.md:38-38]() |
| `npm run build` | Builds workspace packages | [GEMINI.md:36-36]() |
| `npm run lint` | Lints codebase and workflow scripts | [scripts/lint.js:185-203]() |
| `npm run typecheck` | Executes TypeScript type verification | [GEMINI.md:65-65]() |
| `npm run preflight` | Runs full validation suite (clean, install, build, lint, test) | [GEMINI.md:57-64]() |

Sources: [GEMINI.md:33-66](), [scripts/lint.js:185-203]()

---

## Coding, Testing, and Pull Request Standards

### Commit and Pull Request Guidelines
*   **Conventional Commits**: Commit messages must follow the Conventional Commits standard [GEMINI.md:74-75]().
*   **License Headers**: All new source files (`.ts`, `.tsx`, `.js`) must include the Apache-2.0 license header with the current year [GEMINI.md:78-80]().
*   **Environment Variables in Tests**: Use `vi.stubEnv()` in `beforeEach` and `vi.unstubAllEnvs()` in `afterEach` rather than modifying `process.env` directly [GEMINI.md:84-88]().
*   **PR Creation Skill**: Always activate the `pr-creator` skill via `.gemini/skills/pr-creator/SKILL.md` when generating pull requests [.gemini/skills/pr-creator/SKILL.md:1-12]().

### Behavioral Evaluations and Regression Testing
For changes affecting orchestration or model behavior, run the behavioral evaluation suite utilizing `evalTest` and `TestRig` [evals/subagents.eval.ts:13-32]().

*   **USUALLY_PASSES**: Policy for tests that expect high success rates despite model variance [evals/subagents.eval.ts:83-83]().
*   **Tool Assertion**: Use `rig.expectToolCallSuccess()` to verify correct tool invocation [evals/subagents.eval.ts:20-32]().
*   **Performance and Memory**: Run `npm run test:perf` or `npm run test:memory` to check regressions against baselines [docs/integration-tests.md:120-200]().

Sources: [GEMINI.md:67-96](), [.gemini/skills/pr-creator/SKILL.md:1-88](), [evals/subagents.eval.ts:13-103](), [docs/integration-tests.md:120-200]()

---

# Page: Build System and Bundling

# Build System and Bundling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/actions/download-mac-binaries/action.yml](.github/actions/download-mac-binaries/action.yml)
- [.github/workflows/build-unsigned-mac-binaries.yml](.github/workflows/build-unsigned-mac-binaries.yml)
- [.gitignore](.gitignore)
- [esbuild.config.js](esbuild.config.js)
- [packages/cli/src/patches/http-proxy-agent.ts](packages/cli/src/patches/http-proxy-agent.ts)
- [packages/cli/src/patches/https-proxy-agent.ts](packages/cli/src/patches/https-proxy-agent.ts)
- [scripts/build.js](scripts/build.js)
- [scripts/build_binary.js](scripts/build_binary.js)
- [scripts/build_package.js](scripts/build_package.js)
- [scripts/build_vscode_companion.js](scripts/build_vscode_companion.js)
- [scripts/clean.js](scripts/clean.js)
- [scripts/copy_bundle_assets.js](scripts/copy_bundle_assets.js)
- [scripts/generate-git-commit-info.js](scripts/generate-git-commit-info.js)
- [scripts/tests/proxy-agent-bundle.test.ts](scripts/tests/proxy-agent-bundle.test.ts)
- [third_party/get-ripgrep/LICENSE](third_party/get-ripgrep/LICENSE)
- [third_party/get-ripgrep/package.json](third_party/get-ripgrep/package.json)
- [third_party/get-ripgrep/src/downloadRipGrep.js](third_party/get-ripgrep/src/downloadRipGrep.js)
- [third_party/get-ripgrep/src/index.js](third_party/get-ripgrep/src/index.js)

</details>



This page covers how the `gemini-cli` monorepo compiles TypeScript sources, bundles them into deployable artifacts via `esbuild`, handles WebAssembly and proxy patches, and manages asset staging and binary packaging. It is scoped to the tooling and configuration files that drive these processes.

For information about the development environment setup before running builds, see [6.1 Development Setup](). For sandbox runtime behavior once built, see [3.6 Sandbox Environments](). For the CI/CD pipeline that invokes these scripts, see [6.6 CI/CD and Release Process]().

---

## Overview

The build process has two distinct phases:

1. **TypeScript compilation** — each workspace package compiles its source to `dist/` via build scripts.
2. **esbuild bundling** — `esbuild.config.js` at the repo root produces the final deployable artifacts under `bundle/` [esbuild.config.js:87]().

The npm package published to the registry ships the `bundle/` directory, `README.md`, and `LICENSE`. End users execute `bundle/gemini.js` directly, while per-package `dist/` trees support internal workspace resolution and local development.

Title: Build Execution Pipeline
```mermaid
flowchart TD
  A["\"npm run bundle\""] --> B["\"scripts/generate-git-commit-info.js\""]
  A --> C["\"esbuild.config.js\""]
  A --> D["\"scripts/copy_bundle_assets.js\""]

  B --> E["\"packages/cli/src/generated/git-commit.ts\""]
  B --> F["\"packages/core/src/generated/git-commit.ts\""]

  E --> C
  F --> C

  C --> G["\"bundle/gemini.js\""]
  C --> H["\"bundle/worker/worker-entry.js\""]
  C --> I["\"packages/a2a-server/dist/a2a-server.mjs\""]

  J["\"npm run build\""] --> K["\"scripts/build.js\""]
  K --> L["\"scripts/build_package.js\""]
  L --> M["\"packages/cli/dist/\""]
  L --> N["\"packages/core/dist/\""]
```
Sources: [esbuild.config.js:164-172](), [scripts/generate-git-commit-info.js:29-32](), [scripts/copy_bundle_assets.js:27]()

---

## esbuild Configuration and Architecture

The root `esbuild.config.js` defines three parallel build targets (`cliConfig`, `workerConfig`, and `a2aServerConfig`) executed via `Promise.allSettled` [esbuild.config.js:164-172]().

### Shared Base Configuration

```javascript
const baseConfig = {
  bundle: true,
  platform: 'node',
  format: 'esm',
  external,
  loader: { '.node': 'file' },
  write: true,
};
```
Sources: [esbuild.config.js:68-75]()

| Option | Value | Reason |
|---|---|---|
| `bundle` | `true` | Inlines all non-external workspace dependencies |
| `platform` | `node` | Targets Node.js built-ins and runtime environment |
| `format` | `esm` | Produces ES module output |
| `loader['.node']` | `file` | Copies native binary addons as standalone files |

### External Dependencies

Native binaries and platform-specific modules are excluded from bundles:

| External Package | Reason |
|---|---|
| `@lydell/node-pty`, `node-pty`, `@lydell/node-pty-*` | Native terminal emulation bindings |
| `@github/keytar` | Native credential store integration |

Sources: [esbuild.config.js:57-66]()

### ESM Compatibility Banner

Build targets inject a banner providing CommonJS-like globals (`require`, `__filename`, `__dirname`) inside the ESM execution context [esbuild.config.js:83-85](), [esbuild.config.js:123-125](), [esbuild.config.js:146-148]().

Sources: [esbuild.config.js:68-163]()

---

## WebAssembly and Plugin Pipeline

The CLI embeds WebAssembly binaries required for syntax analysis and searching using a custom `wasmBinaryPlugin` paired with `wasmLoader` from `esbuild-plugin-wasm` [esbuild.config.js:26-55]().

Title: WASM Plugin Pipeline
```mermaid
flowchart LR
  source["\"*.wasm?binary import\""] --> wasmBinaryPlugin["\"wasmBinaryPlugin.setup()\""]
  wasmBinaryPlugin --> resolved["\"resolvedPath (namespace: wasm-embedded)\""]
  resolved --> wasmLoader["\"wasmLoader({ mode: 'embedded' })\""]
  wasmLoader --> bundle["\"Embedded Base64 in bundle/gemini.js\""]
```
Sources: [esbuild.config.js:26-55]()

---

## Proxy Agent Patches and ESM Interop

To ensure robust handling of HTTP/HTTPS proxy agents in bundled ESM environments, the build pipeline applies aliases for `https-proxy-agent` and `http-proxy-agent` pointing to custom interop patches located at `packages/cli/src/patches/https-proxy-agent.ts` and `packages/cli/src/patches/http-proxy-agent.ts` [esbuild.config.js:77-87]().

These patches resolve constructors across various export formats (`default`, named exports, or direct CommonJS function exports) and wrap them with a `Proxy` that guarantees compatibility with both static and dynamic imports.

Title: Proxy Agent Interop Resolution
```mermaid
flowchart TD
  raw["\"rawProxyAgent\""] --> checkMod["\"Inspect module exports\""]
  checkMod -->|Named HttpsProxyAgent| ctor1["\"resolvedCtor = mod.HttpsProxyAgent\""]
  checkMod -->|Default export| ctor2["\"resolvedCtor = mod.default\""]
  checkMod -->|Default named ctor| ctor3["\"resolvedCtor = defaultMod.HttpsProxyAgent\""]
  checkMod -->|Direct function| ctor4["\"resolvedCtor = rawProxyAgent\""]
  ctor1 --> proxy["\"new Proxy(baseCtor, { get(...) })\""]
  ctor2 --> proxy
  ctor3 --> proxy
  ctor4 --> proxy
```
Sources: [packages/cli/src/patches/https-proxy-agent.ts:12-53](), [packages/cli/src/patches/http-proxy-agent.ts:12-53](), [esbuild.config.js:77-87]()

---

## Asset Staging and Bundling Pipeline

`scripts/copy_bundle_assets.js` copies non-JS assets into the `bundle/` directory after bundling completes:

1. **Sandbox Profiles**: Copies `.sb` definitions into the bundle root [scripts/copy_bundle_assets.js:34-38]().
2. **Policy Definitions**: Copies `.toml` files to `bundle/policies/` and `packages/a2a-server/dist/policies/` [scripts/copy_bundle_assets.js:40-67]().
3. **Documentation**: Recursively copies `docs/` to `bundle/docs/` [scripts/copy_bundle_assets.js:69-75]().
4. **Built-in Skills**: Copies `packages/core/src/skills/builtin` to `bundle/builtin/` [scripts/copy_bundle_assets.js:77-86]().
5. **Bundled DevTools MCP**: Stages the bundled `chrome-devtools-mcp` from `packages/core/dist/bundled` to `bundle/bundled/` [scripts/copy_bundle_assets.js:88-100]().
6. **Extension Examples**: Stages sample extensions excluding `node_modules` and `dist` [scripts/copy_bundle_assets.js:101-117]().

Sources: [scripts/copy_bundle_assets.js:20-118]()

---

## Environment Variable Injection and Commit Metadata

The build process generates git commit metadata and CLI version identifiers using `scripts/generate-git-commit-info.js`, writing them into `packages/cli/src/generated/git-commit.ts` and `packages/core/src/generated/git-commit.ts` [scripts/generate-git-commit-info.js:29-77]().

Additionally, the esbuild `define` configuration injects compile-time constants into the bundle [esbuild.config.js:89-100](), [esbuild.config.js:133-139](), [esbuild.config.js:151-159]():

| Variable | Source |
|---|---|
| `process.env.CLI_VERSION` | `package.json` version string |
| `process.env.GEMINI_SANDBOX_IMAGE_DEFAULT` | `package.json` configuration `sandboxImageUri` |
| `process.env.NODE_ENV` | Fallback to `'production'` |
| `process.env.DEV` | Fallback to `'false'` |

Sources: [scripts/generate-git-commit-info.js:44-77](), [esbuild.config.js:89-100]()

---

## Native Binary Packaging and SEA

The script `scripts/build_binary.js` orchestrates building bundles, staging host-platform `ripgrep` binaries into `bundle/vendor/ripgrep/`, staging native modules such as `@lydell/node-pty` and `@github/keytar`, and applying platform-specific digital signatures (`codesign` on macOS, `signtool` on Windows) [scripts/build_binary.js:101-207]().

Title: Binary Packaging and Staging
```mermaid
flowchart TD
  clean["\"npm run clean\""] --> install["\"npm install\""]
  install --> bundle["\"npm run bundle\""]
  bundle --> rg["\"Copy host ripgrep to bundle/vendor/ripgrep/\""]
  rg --> native["\"Stage native modules (@lydell/node-pty, @github/keytar)\""]
  native --> sign["\"Sign binaries (codesign / signtool)\""]
```
Sources: [scripts/build_binary.js:178-210]()

---

## Relaunch and Memory Management

The CLI employs a lightweight parent process wrapper at `packages/cli/index.ts` to manage process lifecycles and heap allocations.

### Memory Auto-Configuration
The parent process inspects `settings.json` for `advanced.autoConfigureMemory`. When enabled, it calculates a target max old space size equal to 50% of system memory, relaunching the child process with `--max-old-space-size` if limits are exceeded.

Title: CLI Relaunch Data Flow
```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Parent as "packages/cli/index.ts (Parent)"
    participant Child as "bundle/gemini.js (Child)"
    
    Parent->>Parent: "getMemoryNodeArgs()"
    Parent->>OS: "os.totalmem()"
    Parent->>Child: "spawn(process.execPath, spawnArgs)"
    Note over Parent,Child: "IPC channel established"
    Child->>Parent: "message: admin-settings-update"
    Parent->>Parent: "Update latestAdminSettings"
    Child->>Child: "process.exit(RELAUNCH_EXIT_CODE)"
    Parent->>Child: "Restart loop with updated arguments"
```
Sources: [packages/cli/index.ts:50-146]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration-tests/context-compress-interactive.test.ts](integration-tests/context-compress-interactive.test.ts)
- [integration-tests/ctrl-c-exit.test.ts](integration-tests/ctrl-c-exit.test.ts)
- [integration-tests/extensions-install.test.ts](integration-tests/extensions-install.test.ts)
- [integration-tests/extensions-reload.test.ts](integration-tests/extensions-reload.test.ts)
- [integration-tests/file-system-interactive.test.ts](integration-tests/file-system-interactive.test.ts)
- [integration-tests/file-system.test.ts](integration-tests/file-system.test.ts)
- [integration-tests/google_web_search.test.ts](integration-tests/google_web_search.test.ts)
- [integration-tests/list_directory.test.ts](integration-tests/list_directory.test.ts)
- [integration-tests/mcp_server_cyclic_schema.test.ts](integration-tests/mcp_server_cyclic_schema.test.ts)
- [integration-tests/mixed-input-crash.test.ts](integration-tests/mixed-input-crash.test.ts)
- [integration-tests/read_many_files.test.ts](integration-tests/read_many_files.test.ts)
- [integration-tests/replace.test.ts](integration-tests/replace.test.ts)
- [integration-tests/run_shell_command.test.ts](integration-tests/run_shell_command.test.ts)
- [integration-tests/simple-mcp-server.test.ts](integration-tests/simple-mcp-server.test.ts)
- [integration-tests/stdin-context.test.ts](integration-tests/stdin-context.test.ts)
- [integration-tests/test-helper.ts](integration-tests/test-helper.ts)
- [integration-tests/write_file.test.ts](integration-tests/write_file.test.ts)
- [packages/cli/src/ui/components/CliSpinner.test.tsx](packages/cli/src/ui/components/CliSpinner.test.tsx)
- [packages/cli/src/ui/components/CliSpinner.tsx](packages/cli/src/ui/components/CliSpinner.tsx)
- [packages/cli/src/ui/components/GeminiRespondingSpinner.tsx](packages/cli/src/ui/components/GeminiRespondingSpinner.tsx)
- [packages/cli/src/ui/components/GeminiSpinner.tsx](packages/cli/src/ui/components/GeminiSpinner.tsx)
- [packages/cli/src/ui/components/StatusRow.test.tsx](packages/cli/src/ui/components/StatusRow.test.tsx)
- [packages/cli/src/ui/components/StatusRow.tsx](packages/cli/src/ui/components/StatusRow.tsx)
- [packages/cli/src/ui/utils/ConsolePatcher.test.ts](packages/cli/src/ui/utils/ConsolePatcher.test.ts)
- [packages/cli/src/ui/utils/ConsolePatcher.ts](packages/cli/src/ui/utils/ConsolePatcher.ts)
- [packages/cli/test-setup.ts](packages/cli/test-setup.ts)
- [packages/cli/vitest.config.ts](packages/cli/vitest.config.ts)
- [packages/core/src/utils/stdio.test.ts](packages/core/src/utils/stdio.test.ts)
- [packages/core/src/utils/stdio.ts](packages/core/src/utils/stdio.ts)
- [packages/core/test-setup.ts](packages/core/test-setup.ts)
- [packages/core/vitest.config.ts](packages/core/vitest.config.ts)

</details>



This page documents the test types, tooling, and execution environment for the `gemini-cli` repository. It covers unit tests, integration/E2E tests, pseudo-terminal (PTY) simulation, mock systems (including MCP server testing), sandbox execution, and the `TestRig` harness.

---

## 1. Overview and Vitest Configuration

The repository uses **vitest** as its primary test framework across all packages [packages/cli/vitest.config.ts:1-61](), [packages/core/vitest.config.ts:1-10](). Tests are categorized by scope and execution requirements:

| Category | Location | Runner | Purpose |
|:---|:---|:---|:---|
| **Unit Tests** | `packages/*/src/**/*.test.ts(x)` | `vitest` | Isolated logic and UI component verification. |
| **Integration Tests** | `integration-tests/*.test.ts` | `vitest` | E2E CLI flows using a PTY and test helpers. |
| **Behavioral Evals** | `evals/*.eval.ts` | `vitest` | LLM-in-the-loop testing of agent reasoning and tool use. |
| **Perf/Memory Tests** | `perf-tests/*.test.ts` | `vitest` | Regression testing for latency and resource consumption. |

### Global Test Setup
The CLI package utilizes a global test setup file (`packages/cli/test-setup.ts`) to ensure deterministic React/Ink rendering and suppress non-deterministic warnings:
- **Ink Spinner Mocking**: `mockInkSpinner()` prevents snapshot and act flakes from active spinners [packages/cli/test-setup.ts:11-14]().
- **Environment Normalization**: Unsets `CI` and `NO_COLOR` to mimic local terminal color depths (`FORCE_COLOR = '3'`, `COLORTERM = 'truecolor'`) and enforces generic keybinding hints (`FORCE_GENERIC_KEYBINDING_HINTS = 'true'`) for stable cross-platform snapshots [packages/cli/test-setup.ts:16-41]().
- **React Act Enforcement**: Global `IS_REACT_ACT_ENVIRONMENT = true` is set, and unhandled `act(...)` warnings are intercepted and treated as test failures unless explicitly ignored for known timing hooks [packages/cli/test-setup.ts:21-22](), [packages/cli/test-setup.ts:73-127]().

Sources: [packages/cli/vitest.config.ts:1-61](), [packages/core/vitest.config.ts:1-10](), [packages/cli/test-setup.ts:1-127]()

---

## 2. Unit Tests and UI Hook Testing

Unit tests live alongside source files, verifying isolated internal logic, state management, and custom React hooks.
- **History Hooks**: `useInputHistory` and `useShellHistory` are verified for correct command persistence and retrieval.
- **Output Interception**: The `ConsolePatcher` utility is tested to ensure it intercepts `console.log` streams properly, preventing corruption of the Ink layout [packages/cli/src/ui/utils/ConsolePatcher.test.ts:1-15]().

Sources: [packages/cli/src/ui/utils/ConsolePatcher.test.ts:1-15]()

---

## 3. Integration and E2E Tests (`TestRig` Harness)

Integration tests validate end-to-end CLI functionality by executing the bundled binary (`bundle/gemini.js`) inside a controlled temporary workspace.

### The `TestRig` Class
The `TestRig` class manages subprocess lifecycles, temporary directories, settings injection, and tool observation [integration-tests/run_shell_command.test.ts:98-105]().

**Key `TestRig` Methods:**
- `setup(testName, options)`: Initializes an isolated test directory with custom configuration settings and optional fake responses [integration-tests/run_shell_command.test.ts:107-109]().
- `createFile(name, content)` / `readFile(name)`: Seeds and inspects files in the test workspace [integration-tests/replace.test.ts:27-36]().
- `run({ args, stdin, timeout })`: Executes the CLI non-interactively with arguments and optional standard input [integration-tests/file-system.test.ts:32-34]().
- `runInteractive(options)`: Spawns a pseudo-terminal (`pty`) via `@lydell/node-pty`, returning an interactive runner handle to type keystrokes (`run.type()`) and assert terminal output (`run.expectText()`) [integration-tests/file-system-interactive.test.ts:35-50]().
- `waitForToolCall(toolName)` / `waitForAnyToolCall(names)` / `readToolLogs()`: Parses audit/activity logs to verify which tools were invoked by the agent [integration-tests/file-system.test.ts:36-73]().

### Integration Test Execution Flow

Title: Integration Test Execution Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        TestRig["TestRig"]
        InteractiveRun["InteractiveRun"]
    end

    subgraph "System Entity Space"
        Bundle["bundle/gemini.js"]
        PTY["node-pty"]
        Tmp["TemporaryTestWorkspace"]
        Settings["settings.json"]
        Logs["activity.jsonl"]
    end

    TestRig -->|"setup()"| Settings
    TestRig -->|"runInteractive()"| Bundle
    Bundle --- PTY
    InteractiveRun -->|"type() / sendKeys()"| PTY
    Bundle -->|"logs events"| Logs
    TestRig -->|"readToolLogs()"| Logs
```

Sources: [integration-tests/run_shell_command.test.ts:98-135](), [integration-tests/file-system-interactive.test.ts:21-59](), [integration-tests/replace.test.ts:10-37](), [integration-tests/file-system.test.ts:17-56]()

---

## 4. Mock Systems and Protocol Testing

Integration tests frequently require mocking external dependencies, Model Context Protocol (MCP) servers, or LLM responses.

### Test MCP Server (`TestMcpServer`)
The test suite includes lightweight MCP server implementations (e.g., `TestMcpServer` and custom JSON-RPC harness scripts) to verify MCP tool discovery, resource listing, and execution over stdio or HTTP without external network dependencies [integration-tests/extensions-reload.test.ts:28-40](), [integration-tests/simple-mcp-server.test.ts:25-170]().
- **JSON-RPC Simulation**: The `SimpleJSONRPC` implementation reads from `process.stdin` and writes JSON-RPC payloads to `process.stdout` [integration-tests/simple-mcp-server.test.ts:46-71]().
- **Dynamic Tool Resolution**: Tests register custom tools (such as an `add` calculator or remote `hello`/`goodbye` endpoints) and verify that the CLI correctly exposes them via MCP integration [integration-tests/extensions-reload.test.ts:30-38](), [integration-tests/simple-mcp-server.test.ts:131-163]().

### Fake Response Paths
For tests requiring deterministic LLM outputs or testing specific error conditions (such as chat compression failure handling), tests supply pre-recorded or mock response files via `fakeResponsesPath` [integration-tests/context-compress-interactive.test.ts:32-37]().

Sources: [integration-tests/extensions-reload.test.ts:28-151](), [integration-tests/simple-mcp-server.test.ts:25-170](), [integration-tests/context-compress-interactive.test.ts:31-72]()

---

## 5. Sandbox and Multi-Platform Testing

The testing framework guarantees safe tool isolation and cross-platform compatibility across multiple environments:
- **Shell Compatibility**: Shell command tests dynamically adjust expected command syntax (`wc -l` vs `Measure-Object` vs `find`) depending on whether the host shell is `bash`, `powershell`, or `cmd` [integration-tests/run_shell_command.test.ts:18-28]().
- **Platform Handling**: Specific interactive or termination behaviors (such as Ctrl+C handling on Windows vs POSIX) incorporate platform-specific adjustments or skip clauses (`skipOnDarwin`, `win32` checks) [integration-tests/context-compress-interactive.test.ts:18-20](), [integration-tests/ctrl-c-exit.test.ts:32-49]().

Sources: [integration-tests/run_shell_command.test.ts:14-40](), [integration-tests/context-compress-interactive.test.ts:18-20](), [integration-tests/ctrl-c-exit.test.ts:32-49]()

---

## 6. Code-to-System Mapping

The following diagram bridges test utility classes with the underlying system components they exercise.

Title: Code-to-System Mapping Architecture
```mermaid
flowchart LR
    subgraph "Code Entity Space"
        TestRig["TestRig"]
        InteractiveRun["InteractiveRun"]
        TestMcpServer["TestMcpServer"]
        ConsolePatcher["ConsolePatcher"]
    end

    subgraph "System Entity Space"
        PTY["node-pty"]
        Bin["bundle/gemini.js"]
        FS["TemporaryFileSystemWorkspace"]
        SimpleJSONRPC["SimpleJSONRPC"]
    end

    TestRig -->|"spawns"| Bin
    Bin -->|"intercepts output"| ConsolePatcher
    InteractiveRun -->|"drives"| PTY
    PTY -->|"stdin/stdout"| Bin
    TestRig -->|"manages"| FS
    TestMcpServer -->|"stdio/HTTP json-rpc"| SimpleJSONRPC
    SimpleJSONRPC -->|"exposes tools to"| Bin
```

Sources: [packages/cli/src/ui/utils/ConsolePatcher.ts:1-15](), [integration-tests/extensions-reload.test.ts:28-40](), [integration-tests/simple-mcp-server.test.ts:46-71]()

---

# Page: Behavioral Evaluations (Evals)

# Behavioral Evaluations (Evals)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/settings.json](.gemini/settings.json)
- [.github/workflows/chained_e2e.yml](.github/workflows/chained_e2e.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deflake.yml](.github/workflows/deflake.yml)
- [.github/workflows/evals-nightly.yml](.github/workflows/evals-nightly.yml)
- [.github/workflows/trigger_e2e.yml](.github/workflows/trigger_e2e.yml)
- [evals/component-test-helper.ts](evals/component-test-helper.ts)
- [evals/skill_extraction.eval.ts](evals/skill_extraction.eval.ts)
- [evals/statistics-helper.ts](evals/statistics-helper.ts)
- [evals/test-helper.ts](evals/test-helper.ts)
- [evals/vitest.config.ts](evals/vitest.config.ts)
- [integration-tests/plan-mode.test.ts](integration-tests/plan-mode.test.ts)
- [packages/cli/src/acp/commands/memory.ts](packages/cli/src/acp/commands/memory.ts)
- [packages/core/src/agents/skill-extraction-agent.test.ts](packages/core/src/agents/skill-extraction-agent.test.ts)
- [packages/core/src/agents/skill-extraction-agent.ts](packages/core/src/agents/skill-extraction-agent.ts)
- [packages/core/src/commands/memory.test.ts](packages/core/src/commands/memory.test.ts)
- [packages/core/src/commands/memory.ts](packages/core/src/commands/memory.ts)
- [packages/core/src/services/memoryPatchUtils.ts](packages/core/src/services/memoryPatchUtils.ts)
- [packages/core/src/services/memoryService.test.ts](packages/core/src/services/memoryService.test.ts)
- [packages/core/src/services/memoryService.ts](packages/core/src/services/memoryService.ts)
- [packages/test-utils/src/test-rig.ts](packages/test-utils/src/test-rig.ts)
- [scripts/aggregate_evals.js](scripts/aggregate_evals.js)

</details>



Behavioral evaluations (evals) are a specialized testing framework within the Gemini CLI repository designed to validate model decision-making, prompt compliance, and tool orchestration. Unlike traditional integration tests that verify if a tool technically executes correctly, evals verify that the large language model *chooses* to invoke the correct tools and exhibit desired behaviors in response to realistic user prompts [evals/test-helper.ts:32-37]().

Sources: [evals/test-helper.ts:32-37]()

---

## Framework Architecture and Data Flow

The eval framework provides a controlled testbed to assess how changes to system prompts, tool schemas, and model-steering configurations impact agent performance. It prevents behavioral regressions that cannot be caught by standard unit tests.

The execution pipeline is managed by `internalEvalTest` and `withEvalRetries`:
1.  **Environment Setup**: A `TestRig` (from `@google/gemini-cli-test-utils`) initializes an isolated temporary directory workspace, seeding it with necessary project files [evals/test-helper.ts:12-12](), [evals/test-helper.ts:94-108]().
2.  **Session Injection**: If historical `messages` are provided in an `EvalCase`, a conversation record is serialized using the `Storage` class so the CLI can bootstrap state via `--resume` [evals/test-helper.ts:122-165]().
3.  **CLI Execution**: The Gemini CLI bundle is invoked in non-interactive mode using `approvalMode: 'yolo'` to permit unprompted tool execution [evals/test-helper.ts:171-171]().
4.  **Logging and Resilience**: Activity logs are directed to `GEMINI_CLI_ACTIVITY_LOG_TARGET` (`.jsonl`), and execution is wrapped in `withEvalRetries` to handle transient upstream API errors [evals/test-helper.ts:55-91](), [evals/test-helper.ts:173-175]().
5.  **Assertion Phase**: Test assertions inspect tool execution logs and workspace states via `evalCase.assert` callbacks [evals/test-helper.ts:187-187]().

### Eval Execution Architecture
```mermaid
graph TD
    subgraph "EvalRunner[Vitest]"
        A["evalTest(policy, evalCase)" / evals/test-helper.ts:51] --> B["internalEvalTest(evalCase)" / evals/test-helper.ts:93]
        B --> C["TestRig / @google/gemini-cli-test-utils"]
    end

    subgraph "ExecutionSpace"
        C --> D["rig.setup()" / packages/test-utils/src/test-rig.ts]
        D --> E["TemporaryDirectory[rig.testDir]"]
        C --> F["rig.run()" / packages/test-utils/src/test-rig.ts]
        F --> G["gemini.js[CLI_Bundle]" / packages/test-utils/src/test-rig.ts]
    end

    subgraph "Observability"
        G --> H["ActivityLogger"]
        H --> I["activity-log.jsonl" / evals/test-helper.ts:175]
        C --> J["rig.readToolLogs()" / packages/test-utils/src/test-rig.ts]
    end

    B -- "invokes" --> F
    B -- "calls" --> K["evalCase.assert(rig, result)" / evals/test-helper.ts:187]
    K -- "inspects" --> J
```
Sources: [evals/test-helper.ts:50-52](), [evals/test-helper.ts:93-187](), [evals/test-helper.ts:12-12](), [packages/test-utils/src/test-rig.ts:25-178]()

---

## The `evalTest` Helper and Retry Logic

The `evalTest` function serves as the primary entry point for authoring behavioral test cases [evals/test-helper.ts:50-53](). It relies on `internalEvalTest` to configure the workspace and delegates fault tolerance to `withEvalRetries` [evals/test-helper.ts:55-94]().

### Key Parameters of `EvalCase`
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `policy` | `EvalPolicy` | Determines test severity (`ALWAYS_PASSES` or `USUALLY_PASSES`) [evals/test-helper.ts:49](). |
| `evalCase.prompt` | `string` | The natural language prompt dispatched to the model [evals/test-helper.ts:169-170](). |
| `evalCase.files` | `Record<string, string>` | File path mappings used to seed the test environment workspace [evals/test-helper.ts:114-116](). |
| `evalCase.params` | `ConfigParameters` | Optional configuration overrides and experimental flags [evals/test-helper.ts:101-107](). |
| `evalCase.assert` | `Function` | Async validation callback receiving `TestRig` and output string [evals/test-helper.ts:187](). |

The `withEvalRetries` utility executes up to 3 retry attempts when encountering recognized API error codes, logging reliability events and skipping failures gracefully to prevent blocking PR merges [evals/test-helper.ts:55-91]().

Sources: [evals/test-helper.ts:49-91](), [evals/test-helper.ts:101-187]()

---

## Consistency Policies (`ALWAYS_PASSES` vs `USUALLY_PASSES`)

The framework classifies evaluations using the `EvalPolicy` type to balance strict regression enforcement against LLM response non-determinism [evals/test-helper.ts:33-49]().

### `ALWAYS_PASSES`
*   **Purpose**: Validates fundamental, deterministic model behaviors and unambiguous tool dispatching [evals/test-helper.ts:33-37]().
*   **CI Integration**: Runs as part of standard pull request validation pipelines. Executed locally via `npm run test:always_passing_evals` [evals/test-helper.ts:36-38]().

### `USUALLY_PASSES`
*   **Purpose**: Evaluates complex workflows, open-ended reasoning, or multi-turn dialogues prone to minor prompt sensitivity [evals/test-helper.ts:39-45]().
*   **CI Integration**: Tracks longitudinal model quality trends. Executed primarily in nightly runs (`npm run test:all_evals`) [evals/test-helper.ts:45-48]().

Sources: [evals/test-helper.ts:33-49]()

---

## Natural Language Space to Code Entity Mapping: Setup and Session Bootstrapping

Behavioral evals connect high-level natural language prompt definitions directly to underlying storage mechanisms, session loaders, and configuration parameters.

### Natural Language to Storage/Session Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["\"Resume conversation session with prior context\"" / evals/test-helper.ts:123]
        NL2["\"Configure model parameters and experimental flags\"" / evals/test-helper.ts:101]
    end

    subgraph "CodeEntitySpace"
        CE1["Storage / packages/core/src/config/storage.ts"]
        CE2["getProjectHash() / @google/gemini-cli-core"]
        CE3["ConfigParameters / evals/test-helper.ts:103"]
        CE4["SESSION_FILE_PREFIX / evals/test-helper.ts:19"]
    end

    NL1 -.-> CE1
    NL1 -.-> CE2
    NL1 -.-> CE4
    NL2 -.-> CE3

    CE1 --> CE2
```
Sources: [evals/test-helper.ts:12-22](), [evals/test-helper.ts:101-165]()

---

## Natural Language Space to Code Entity Mapping: Tool Execution and Assertion

Evals also map expected agent tool calls and textual outcomes to specific verification routines and telemetry checks within the test harness.

### Natural Language to Tool Verification Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL3["\"Verify file writing & patch application\"" / packages/core/src/services/memoryPatchUtils.ts]
        NL4["\"Ensure unauthorized tools are blocked\"" / evals/test-helper.ts:180]
    end

    subgraph "CodeEntitySpace"
        CE5["TestRig.readToolLogs() / packages/test-utils/src/test-rig.ts"]
        CE6["createUnauthorizedToolError() / @google/gemini-cli-core"]
        CE7["evalCase.assert() / evals/test-helper.ts:187"]
        CE8["GEMINI_CLI_ACTIVITY_LOG_TARGET / evals/test-helper.ts:175"]
    end

    NL3 -.-> CE5
    NL3 -.-> CE7
    NL4 -.-> CE6
    NL4 -.-> CE8

    CE5 --> CE7
```
Sources: [evals/test-helper.ts:175-187](), [packages/test-utils/src/test-rig.ts:103-107]()

---

## Nightly Reporting and CI/CD Integration

Comprehensive evaluation suites execute via GitHub Actions workflows on a scheduled cron cadence [.github/workflows/evals-nightly.yml:1-6]().

### Nightly Execution Flow
The `.github/workflows/evals-nightly.yml` workflow tests multiple model variants (e.g., `gemini-3-pro-preview`, `gemini-3-flash-preview`, `gemini-2.5-pro`) across triple-run retry matrices [.github/workflows/evals-nightly.yml:31-45]().

### CI/CD Reporting Architecture
```mermaid
graph LR
    subgraph "EvalSource[evals/*.eval.ts]"
        S1["tracker.eval.ts"]
        S2["skill_extraction.eval.ts" / evals/skill_extraction.eval.ts]
    end

    subgraph "NightlyWorkflow[.github/workflows/evals-nightly.yml]"
        Matrix["ModelMatrix[Pro, Flash, CustomTools]" / .github/workflows/evals-nightly.yml:35]
        Runner["npm run test:all_evals" / .github/workflows/evals-nightly.yml:81]
        Aggregator["scripts/aggregate_evals.js" / .github/workflows/evals-nightly.yml:121]
    end

    subgraph "OutputReports"
        Summary["GitHubStepSummary" / .github/workflows/evals-nightly.yml:121]
        Logs["eval-logs-{model}-{attempt}[Artifacts]" / .github/workflows/evals-nightly.yml:98]
    end

    S1 & S2 --> Runner
    Matrix --> Runner
    Runner --> Logs
    Logs --> Aggregator
    Aggregator --> Summary
```
Sources: [.github/workflows/evals-nightly.yml:31-121](), [evals/skill_extraction.eval.ts:1-1]()

### Promotion Process
When prompt refinements or model updates produce stable, consistent pass rates during nightly executions, tests are promoted from `USUALLY_PASSES` to `ALWAYS_PASSES` [evals/test-helper.ts:33-49](). Unstable or failing executions generate structured activity logs stored under `evals/logs/` for offline inspection and regression analysis [.github/workflows/evals-nightly.yml:94-101]().

Sources: [evals/test-helper.ts:33-49](), [.github/workflows/evals-nightly.yml:94-121]()

---

# Page: Performance and Memory Testing

# Performance and Memory Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/chained_e2e.yml](.github/workflows/chained_e2e.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deflake.yml](.github/workflows/deflake.yml)
- [.github/workflows/evals-nightly.yml](.github/workflows/evals-nightly.yml)
- [.github/workflows/trigger_e2e.yml](.github/workflows/trigger_e2e.yml)
- [evals/grep_search_functionality.eval.ts](evals/grep_search_functionality.eval.ts)
- [evals/test-helper.ts](evals/test-helper.ts)
- [evals/vitest.config.ts](evals/vitest.config.ts)
- [integration-tests/plan-mode.test.ts](integration-tests/plan-mode.test.ts)
- [integration-tests/ripgrep-real.test.ts](integration-tests/ripgrep-real.test.ts)
- [memory-tests/globalSetup.ts](memory-tests/globalSetup.ts)
- [packages/core/src/tools/grep-utils.ts](packages/core/src/tools/grep-utils.ts)
- [packages/core/src/tools/grep.test.ts](packages/core/src/tools/grep.test.ts)
- [packages/core/src/tools/grep.ts](packages/core/src/tools/grep.ts)
- [packages/core/src/tools/ripGrep.test.ts](packages/core/src/tools/ripGrep.test.ts)
- [packages/core/src/tools/ripGrep.ts](packages/core/src/tools/ripGrep.ts)
- [packages/core/src/utils/paths.test.ts](packages/core/src/utils/paths.test.ts)
- [packages/core/src/utils/paths.ts](packages/core/src/utils/paths.ts)
- [packages/test-utils/src/test-rig.ts](packages/test-utils/src/test-rig.ts)
- [scripts/aggregate_evals.js](scripts/aggregate_evals.js)

</details>



The Gemini CLI includes specialized infrastructure for monitoring and asserting the performance and resource characteristics of the application. This system ensures that new features do not introduce regressions in startup time, CPU efficiency, or memory consumption.

## Overview of Testing Harnesses

The repository utilizes specialized harnesses to manage performance and memory evaluations, primarily leveraging the `TestRig` utility [packages/test-utils/src/test-rig.ts:245-312]() and internal telemetry instrumentation. These tests are distinct from standard unit or integration tests as they measure physical resource usage against committed baselines [docs/integration-tests.md:120-127]().

### Performance Regression Testing (`PerfTestHarness`)

Performance testing is designed to detect regressions in wall-clock time, CPU usage, and event loop delay [docs/integration-tests.md:160-164]().

*   **Metric Collection**: The harness measures wall-clock time using `performance.now()`, CPU usage via `process.cpuUsage()`, and event loop delay via `perf_hooks.monitorEventLoopDelay()` [docs/integration-tests.md:194-198]().
*   **Warmup and Sampling**: To account for JIT optimization and OS-level caching, the harness performs multiple runs including warmup phases [docs/integration-tests.md:188-189]().
*   **IQR Filtering**: Interquartile Range (IQR) filtering is applied to collected samples to remove outliers caused by transient system noise, ensuring a stable mean for comparison [docs/integration-tests.md:199-200]().
*   **Tolerance**: Performance regressions are identified if metrics exceed baselines by a 15% tolerance threshold [docs/integration-tests.md:201]().

Sources: [docs/integration-tests.md:120-201](), [packages/test-utils/src/test-rig.ts:245-312]()

### Memory Usage Testing (`MemoryTestHarness`)

The memory harness focuses on detecting heap growth and leaks across key CLI scenarios [docs/integration-tests.md:122-123]().

*   **Metric Collection**: It tracks memory usage across different stages of a session.
*   **V8 Optimization**: The harness forces garbage collection multiple times before taking measurements to reduce noise [docs/integration-tests.md:155]().
*   **Analysis**: It takes median snapshots to filter spikes and can analyze sustained leaks across multiple snapshots using `analyzeSnapshots()` [docs/integration-tests.md:156-158]().
*   **Tolerance**: Memory usage is compared against baselines with a 10% tolerance [docs/integration-tests.md:157]().

Sources: [docs/integration-tests.md:122-158](), [packages/test-utils/src/test-rig.ts:245-312]()

## Baseline Management

Performance and memory benchmarks are compared against versioned baseline configurations stored in the repository.

### Updating Baselines
When intentional architectural changes alter the performance or memory profile, baselines must be updated manually via environment variables.
*   **Memory Baselines**: Setting `UPDATE_MEMORY_BASELINES=true` overwrites `memory-tests/baselines.json` [docs/integration-tests.md:137-148]().
*   **Performance Baselines**: Setting `UPDATE_PERF_BASELINES=true` overwrites `perf-tests/baselines.json` [docs/integration-tests.md:178-190]().

### Evaluation Policies
Behavioral and performance tests are categorized by `EvalPolicy` [evals/test-helper.ts:49]():
*   **ALWAYS_PASSES**: Trivial tests for basic functionality that must pass 100% of the time in every CI run [evals/test-helper.ts:34-38]().
*   **USUALLY_PASSES**: Complex tasks that may have non-deterministic results; these are used to measure general product quality trendlines [evals/test-helper.ts:40-47]().

Sources: [docs/integration-tests.md:137-190](), [evals/test-helper.ts:25-52]()

## System Architecture

The following diagrams illustrate how the testing infrastructure interacts with the CLI's internal systems and the execution environment, bridging natural language spaces to code entity spaces.

### Performance and Memory Testing Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace:TestHarness"
        PTH["PerfTestHarness"]
        MTH["MemoryTestHarness"]
        TR["TestRig"]
        ETH["evalTest"]
    end

    subgraph "CodeEntitySpace:ExecutionAndTelemetry"
        CLI["GeminiCliSubprocess"]
        AL["ActivityLogJsonl"]
        BL["BaselinesJson"]
    end

    TR -- "1. spawn subprocess" --> CLI
    CLI -- "2. write telemetry" --> AL
    
    AL -- "3. parse logs" --> ETH
    ETH -- "4. run assertions" --> TR
    
    TR -- "5. wall-clock/CPU/Heap" --> PTH
    TR -- "6. wall-clock/CPU/Heap" --> MTH
    
    PTH -- "7. compare" --> BL
    MTH -- "7. compare" --> BL
```
Sources: [packages/test-utils/src/test-rig.ts:245-312](), [evals/test-helper.ts:167-178](), [docs/integration-tests.md:153-201]()

### Code-to-System Mapping: Resource Monitoring
```mermaid
graph LR
    subgraph "NaturalLanguageSpace:Metrics"
        PERF["performance.now()"]
        CPU["process.cpuUsage()"]
        MEM["process.memoryUsage()"]
        EL["monitorEventLoopDelay()"]
    end

    subgraph "CodeEntitySpace:HarnessLogic"
        PTH_L["PerfTestHarnessLogic"]
        MTH_L["MemoryTestHarnessLogic"]
        IQR["IQR Outlier Filter"]
        GC["Global.gc() Caller"]
    end

    subgraph "CodeEntities:Framework"
        TR_C["TestRig"]
        TH_H["EvalTestHelper"]
    end

    PERF -- "captured by" --> PTH_L
    CPU -- "captured by" --> PTH_L
    EL -- "captured by" --> PTH_L
    MEM -- "captured by" --> MTH_L
    
    PTH_L -- "uses" --> IQR
    MTH_L -- "uses" --> GC
    
    PTH_L -- "invoked via" --> TR_C
    MTH_L -- "invoked via" --> TR_C
```
Sources: [docs/integration-tests.md:153-201](), [packages/test-utils/src/test-rig.ts:245-312](), [evals/test-helper.ts:93-110]()

## Implementation Details

### Scenario Execution
Scenarios are executed using the `TestRig`. The rig manages the lifecycle of the CLI subprocess, including environment variable injection and log capturing. Performance evaluations often use the `evalTest` helper which configures the `GEMINI_CLI_ACTIVITY_LOG_TARGET` to capture telemetry [evals/test-helper.ts:167-178]().

Sources: [evals/test-helper.ts:93-110](), [evals/test-helper.ts:167-178]()

### Reliability and Retries
To ensure performance tests are not skewed by transient API errors, the `withEvalRetries` function handles up to 3 retries for specific API error codes before skipping a test to avoid blocking CI [evals/test-helper.ts:55-91]().

Sources: [evals/test-helper.ts:55-91]()

## Nightly CI Integration

Performance and memory tests are excluded from standard `preflight` checks due to their duration and are instead integrated into the nightly CI pipeline.

### CI Configuration
*   **Nightly Workflows**: The `evals-nightly.yml` workflow runs `USUALLY_PASSING` evaluations across multiple models (e.g., `gemini-2.5-pro`, `gemini-2.5-flash`) to track consistency and performance [.github/workflows/evals-nightly.yml:31-45]().
*   **Aggregation**: Results from nightly runs are aggregated using `scripts/aggregate_evals.js` to generate a summary of performance and pass rates [.github/workflows/evals-nightly.yml:102-121]().
*   **Sharding**: CI tests are sharded into `cli` and `others` (core, sdk, etc.) to optimize execution time [.github/workflows/ci.yml:142-160]().
*   **E2E Testing**: Chained E2E tests run in both standard and sandbox environments (Docker) to ensure performance parity across execution modes [.github/workflows/chained_e2e.yml:128-142]().

Sources: [.github/workflows/ci.yml:142-160](), [.github/workflows/evals-nightly.yml:31-121](), [.github/workflows/chained_e2e.yml:128-142]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/skills/docs-changelog/SKILL.md](.gemini/skills/docs-changelog/SKILL.md)
- [.gemini/skills/docs-changelog/references/highlights_examples.md](.gemini/skills/docs-changelog/references/highlights_examples.md)
- [.gemini/skills/docs-changelog/references/index_template.md](.gemini/skills/docs-changelog/references/index_template.md)
- [.gemini/skills/docs-changelog/references/latest_template.md](.gemini/skills/docs-changelog/references/latest_template.md)
- [.gemini/skills/docs-changelog/references/preview_template.md](.gemini/skills/docs-changelog/references/preview_template.md)
- [.gemini/skills/docs-writer/SKILL.md](.gemini/skills/docs-writer/SKILL.md)
- [.gemini/skills/docs-writer/quota-limit-style-guide.md](.gemini/skills/docs-writer/quota-limit-style-guide.md)
- [.gemini/skills/docs-writer/references/docs-auditing.md](.gemini/skills/docs-writer/references/docs-auditing.md)
- [.github/actions/create-pull-request/action.yml](.github/actions/create-pull-request/action.yml)
- [.github/actions/post-coverage-comment/action.yml](.github/actions/post-coverage-comment/action.yml)
- [.github/actions/publish-release/action.yml](.github/actions/publish-release/action.yml)
- [.github/actions/push-docker/action.yml](.github/actions/push-docker/action.yml)
- [.github/actions/push-sandbox/action.yml](.github/actions/push-sandbox/action.yml)
- [.github/actions/run-tests/action.yml](.github/actions/run-tests/action.yml)
- [.github/actions/tag-npm-release/action.yml](.github/actions/tag-npm-release/action.yml)
- [.github/actions/verify-release/action.yml](.github/actions/verify-release/action.yml)
- [.github/workflows/docs-audit.yml](.github/workflows/docs-audit.yml)
- [.github/workflows/release-change-tags.yml](.github/workflows/release-change-tags.yml)
- [.github/workflows/release-manual.yml](.github/workflows/release-manual.yml)
- [.github/workflows/release-nightly.yml](.github/workflows/release-nightly.yml)
- [.github/workflows/release-notes.yml](.github/workflows/release-notes.yml)
- [.github/workflows/release-patch-0-from-comment.yml](.github/workflows/release-patch-0-from-comment.yml)
- [.github/workflows/release-patch-1-create-pr.yml](.github/workflows/release-patch-1-create-pr.yml)
- [.github/workflows/release-patch-2-trigger.yml](.github/workflows/release-patch-2-trigger.yml)
- [.github/workflows/release-patch-3-release.yml](.github/workflows/release-patch-3-release.yml)
- [.github/workflows/release-promote.yml](.github/workflows/release-promote.yml)
- [.github/workflows/release-rollback.yml](.github/workflows/release-rollback.yml)
- [.github/workflows/verify-release.yml](.github/workflows/verify-release.yml)
- [docs/npm.md](docs/npm.md)
- [docs/release-confidence.md](docs/release-confidence.md)
- [docs/releases.md](docs/releases.md)
- [packages/a2a-server/development-extension-rfc.md](packages/a2a-server/development-extension-rfc.md)
- [scripts/releasing/create-patch-pr.js](scripts/releasing/create-patch-pr.js)
- [scripts/releasing/patch-comment.js](scripts/releasing/patch-comment.js)
- [scripts/releasing/patch-create-comment.js](scripts/releasing/patch-create-comment.js)
- [scripts/releasing/patch-trigger.js](scripts/releasing/patch-trigger.js)
- [scripts/tests/patch-create-comment.test.js](scripts/tests/patch-create-comment.test.js)

</details>



This page documents the continuous integration (CI), continuous deployment (CD), release channels (`@preview`, `@latest`, `@nightly`), patch release workflows, and publishing pipelines for the Gemini CLI repository.

---

## Release Channels and Environments

The Gemini CLI distributes packages through three primary distribution channels using npm tags [docs/releases.md:29-72](). The NPM registry serves as the single source of truth for version state across channels [docs/releases.md:92-94]().

### Channel Definitions

| Channel | npm Tag | Cadence | Purpose | Sources |
|---------|---------|---------|---------|---------|
| Nightly | `@nightly` | Daily (UTC 00:00) | Latest commits from `main` branch | [docs/releases.md:63-67](), [.github/workflows/release-nightly.yml:1-5]() |
| Preview | `@preview` | Weekly (Tuesday) | Pre-release candidates promoted from nightly | [docs/releases.md:45-52](), [docs/releases.md:78-82]() |
| Stable | `@latest` | Weekly (Tuesday) | Production-ready validated releases | [docs/releases.md:54-61](), [docs/releases.md:78-80]() |

### Deployment Environments

Releases target two distinct environments based on scope and registry destination [docs/releases.md:7-9]():
* **`prod` Environment**: Publishes to the public global npm registry using Google's **Wombat Dressing Room** under the `@google/**` scope [docs/releases.md:14-16]().
* **`dev` Environment**: Publishes to a private GitHub-hosted npm repository under the `@google-gemini/**` scope [docs/releases.md:11-12]().

Sources: [docs/releases.md:7-72](), [.github/workflows/release-nightly.yml:1-5]()

---

## Version Calculation and Management

Version selection relies on centralized scripts that query npm `dist-tags` and cross-check git tags and GitHub releases [docs/releases.md:92-104](). The core logic executes inside `scripts/get-release-version.js` [.github/workflows/release-nightly.yml:110-111]().

Title: Version Calculation Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        ReleasePlanning["Release Version Planning"]
        NightlyTrigger["Nightly Build Schedule"]
        WeeklyPromotion["Weekly Promotion Flow"]
    end

    subgraph "Code Entity Space"
        GetVersionScript["scripts/get-release-version.js"]
        NightlyWorkflow[".github/workflows/release-nightly.yml"]
        PromoteWorkflow[".github/workflows/release-promote.yml"]
        PatchWorkflow[".github/workflows/release-patch-3-release.yml"]
        NpmRegistry["NPM dist-tags"]
    end

    ReleasePlanning --> GetVersionScript
    NightlyTrigger --> NightlyWorkflow
    NightlyWorkflow --> GetVersionScript
    WeeklyPromotion --> PromoteWorkflow
    PromoteWorkflow --> GetVersionScript
    PatchWorkflow --> GetVersionScript
    GetVersionScript --> NpmRegistry
```
Sources: [docs/releases.md:92-114](), [.github/workflows/release-nightly.yml:104-129](), [.github/workflows/release-promote.yml:77-130]()

---

## Patch Release Workflow

Patching allows cherry-picking critical bug fixes into existing `stable` or `preview` channels without executing a full weekly cycle [docs/releases.md:31-34](). The workflow spans three distinct GitHub Actions phases.

1. **Stage 1 (Create PR)**: The `.github/workflows/release-patch-1-create-pr.yml` workflow invokes `scripts/releasing/create-patch-pr.js` to create a hotfix branch from the target release tag and open a pull request [.github/workflows/release-patch-1-create-pr.yml:1-102](), [scripts/releasing/create-patch-pr.js:13-63]().
2. **Stage 2 (Trigger)**: Upon merging the hotfix pull request, `.github/workflows/release-patch-2-trigger.yml` detects the merge event [.github/workflows/release-patch-2-trigger.yml:8-13]().
3. **Stage 3 (Release)**: The `.github/workflows/release-patch-3-release.yml` workflow validates version consistency and executes the release payload [.github/workflows/release-patch-3-release.yml:44-161]().

Title: Patch Release Orchestration Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        HotfixPR["Merged Hotfix PR"]
        PatchExecution["Patch Release Execution"]
    end

    subgraph "Code Entity Space"
        TriggerWorkflow[".github/workflows/release-patch-2-trigger.yml"]
        PatchScript["scripts/releasing/create-patch-pr.js"]
        ReleaseWorkflow[".github/workflows/release-patch-3-release.yml"]
        PublishAction[".github/actions/publish-release/action.yml"]
    end

    HotfixPR --> TriggerWorkflow
    TriggerWorkflow --> ReleaseWorkflow
    PatchExecution --> PatchScript
    ReleaseWorkflow --> PublishAction
```
Sources: [.github/workflows/release-patch-1-create-pr.yml:1-108](), [scripts/releasing/create-patch-pr.js:13-201](), [.github/workflows/release-patch-2-trigger.yml:1-95](), [.github/workflows/release-patch-3-release.yml:44-161]()

---

## Deployment Pipeline

The publishing pipeline is encapsulated by the composite action `.github/actions/publish-release/action.yml` [.github/actions/publish-release/action.yml:1-75]().

### Build and Publish Steps
1. **Branch Configuration**: Sets up git user credentials and creates a `release/${INPUTS_RELEASE_TAG}` branch [.github/actions/publish-release/action.yml:78-94]().
2. **Version Update**: Executes `npm run release:version` [.github/actions/publish-release/action.yml:96-102]().
3. **Build & Bundle**: Compiles packages via `npm run build:packages`, `npm run prepare:package`, and `npm run bundle` [.github/actions/publish-release/action.yml:123-135]().
4. **Sequential Registry Publishing**: Publishes `@google/gemini-cli-core` first, links it as a dependency in workspace packages, and then publishes `@google/gemini-cli` and `@google/gemini-cli-a2a-server` [.github/actions/publish-release/action.yml:161-192]().

### Release Verification
Post-publish validation is handled by `.github/actions/verify-release/action.yml`, which downloads the newly published package from npm, executes global installation smoke tests (`gemini --version`), and runs integration test suites [.github/actions/verify-release/action.yml:1-103]().

Sources: [.github/actions/publish-release/action.yml:1-192](), [.github/actions/verify-release/action.yml:1-103]()

---

## Summary of Release Operations

| Operation | Workflow File | Trigger Condition | Sources |
|---|---|---|---|
| **Nightly Release** | `.github/workflows/release-nightly.yml` | Schedule (`0 0 * * *`) | [.github/workflows/release-nightly.yml:1-5]() |
| **Weekly Promotion** | `.github/workflows/release-promote.yml` | Workflow Dispatch | [.github/workflows/release-promote.yml:4-5]() |
| **Patch Release** | `.github/workflows/release-patch-3-release.yml` | Hotfix PR Merge | [.github/workflows/release-patch-2-trigger.yml:8-13]() |
| **Manual Release** | `.github/workflows/release-manual.yml` | Workflow Dispatch | [.github/workflows/release-manual.yml:4-5]() |

Sources: [docs/releases.md:73-165](), [.github/workflows/release-nightly.yml:1-10](), [.github/workflows/release-promote.yml:1-10](), [.github/workflows/release-manual.yml:1-10]()

---

# Page: Repository Automation and Caretaker Agent

# Repository Automation and Caretaker Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/settings.json](.gemini/settings.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/backfill-need-triage.cjs](.github/scripts/backfill-need-triage.cjs)
- [.github/scripts/pr-triage.sh](.github/scripts/pr-triage.sh)
- [.github/scripts/sync-maintainer-labels.cjs](.github/scripts/sync-maintainer-labels.cjs)
- [.github/workflows/community-report.yml](.github/workflows/community-report.yml)
- [.github/workflows/gemini-automated-issue-dedup.yml](.github/workflows/gemini-automated-issue-dedup.yml)
- [.github/workflows/gemini-automated-issue-triage.yml](.github/workflows/gemini-automated-issue-triage.yml)
- [.github/workflows/gemini-scheduled-issue-dedup.yml](.github/workflows/gemini-scheduled-issue-dedup.yml)
- [.github/workflows/gemini-scheduled-issue-triage.yml](.github/workflows/gemini-scheduled-issue-triage.yml)
- [.github/workflows/gemini-scheduled-pr-triage.yml](.github/workflows/gemini-scheduled-pr-triage.yml)
- [.github/workflows/issue-opened-labeler.yml](.github/workflows/issue-opened-labeler.yml)
- [.github/workflows/label-backlog-child-issues.yml](.github/workflows/label-backlog-child-issues.yml)
- [.github/workflows/label-workstream-rollup.yml](.github/workflows/label-workstream-rollup.yml)
- [.github/workflows/pr-rate-limiter.yaml](.github/workflows/pr-rate-limiter.yaml)
- [.github/workflows/test-build-binary.yml](.github/workflows/test-build-binary.yml)
- [evals/component-test-helper.ts](evals/component-test-helper.ts)
- [evals/skill_extraction.eval.ts](evals/skill_extraction.eval.ts)
- [evals/statistics-helper.ts](evals/statistics-helper.ts)
- [packages/cli/src/acp/commands/memory.ts](packages/cli/src/acp/commands/memory.ts)
- [packages/core/src/agents/skill-extraction-agent.test.ts](packages/core/src/agents/skill-extraction-agent.test.ts)
- [packages/core/src/agents/skill-extraction-agent.ts](packages/core/src/agents/skill-extraction-agent.ts)
- [packages/core/src/commands/memory.test.ts](packages/core/src/commands/memory.test.ts)
- [packages/core/src/commands/memory.ts](packages/core/src/commands/memory.ts)
- [packages/core/src/services/memoryPatchUtils.ts](packages/core/src/services/memoryPatchUtils.ts)
- [packages/core/src/services/memoryService.test.ts](packages/core/src/services/memoryService.test.ts)
- [packages/core/src/services/memoryService.ts](packages/core/src/services/memoryService.ts)
- [scripts/batch_triage.sh](scripts/batch_triage.sh)
- [scripts/relabel_issues.sh](scripts/relabel_issues.sh)
- [scripts/send_gemini_request.sh](scripts/send_gemini_request.sh)

</details>



## Purpose and Scope
This document covers the repository automation and maintenance infrastructure of the Gemini CLI project. It details the GitHub Actions workflows responsible for automated issue and pull request triage, issue deduplication, label synchronization, release note generation, helper scripts in `.github/scripts/`, the `tools/caretaker-agent` Cloud Run microservices (ingestion, triage worker, and egress services), and the `.gemini/` skills and maintenance commands including `skillExtractionAgent` [.github/workflows/gemini-automated-issue-triage.yml:1-53](), [.github/workflows/gemini-scheduled-issue-triage.yml:1-7](), [.github/scripts/pr-triage.sh:1-48](), [.github/scripts/sync-maintainer-labels.cjs:1-75](), [packages/core/src/agents/skill-extraction-agent.ts:1-50]().

---

## 1. GitHub Actions Workflows and Triage Infrastructure

The repository employs several automated GitHub Actions workflows to manage the lifecycle of issues, pull requests, and releases. These workflows combine native GitHub script actions with the `google-github-actions/run-gemini-cli` action to leverage the Gemini CLI agent for intelligent classification and analysis.

### Scheduled and Event-Driven Issue Triage
- **Scheduled Triage (`gemini-scheduled-issue-triage.yml`)**: Runs hourly via a cron schedule or manual dispatch [.github/workflows/gemini-scheduled-issue-triage.yml:1-7](). It syncs issue types [.github/workflows/gemini-scheduled-issue-triage.yml:64-73](), detects conflicting labels [.github/workflows/gemini-scheduled-issue-triage.yml:74-91](), and queries for untriaged issues missing `area/`, `kind/`, `priority/`, or `effort/` labels [.github/workflows/gemini-scheduled-issue-triage.yml:92-137]().
- **Automated Issue Triage (`gemini-automated-issue-triage.yml`)**: Triggered when an issue is opened/reopened or when a maintainer comments `@gemini-cli /triage` [.github/workflows/gemini-automated-issue-triage.yml:1-53](). It inspects repository labels, prepares issue context, and invokes the Gemini CLI action with limited tools to classify the issue [.github/workflows/gemini-automated-issue-triage.yml:108-177]().
- **Workstream Rollup (`label-workstream-rollup.yml`)**: Automatically scans open issues for parent workstream links using GraphQL and applies the `workstream-rollup` label [.github/workflows/label-workstream-rollup.yml:1-30]().

### Issue Deduplication
- **Automated Deduplication (`gemini-automated-issue-dedup.yml`)**: Triggered on new issues or via `@gemini-cli /deduplicate` comments [.github/workflows/gemini-automated-issue-dedup.yml:1-37](). It spins up an issue-triage container via an MCP server (`issue_deduplication`) to query potential duplicate issues from a Firestore database and evaluate semantic overlap before updating GitHub labels or comments [.github/workflows/gemini-automated-issue-dedup.yml:61-145]().

```mermaid
graph TD
    A["GitHubEventIssue"] --> B{WorkflowType}
    B -->|ScheduledCron| C[gemini-scheduled-issue-triage.yml]
    B -->|IssueOpened| D[gemini-automated-issue-triage.yml]
    B -->|IssueDeduplication| E[gemini-automated-issue-dedup.yml]
    B -->|WorkstreamRollup| F[label-workstream-rollup.yml]

    C --> G["syncIssueTypes()"]
    D --> H["google-github-actions/run-gemini-cli"]
    E --> I["McpClientManager / issue_deduplication"]
    F --> J["github.graphql()"]

    subgraph "GitHub Actions Space"
        C
        D
        E
        F
    end

    subgraph "Code Entity Space"
        G --> [.github/scripts/sync-issue-types.cjs]()
        H --> [packages/core/src/agents/skill-extraction-agent.ts]()
        I --> [.github/workflows/gemini-automated-issue-dedup.yml]()
        J --> [.github/workflows/label-workstream-rollup.yml]()
    end
```
*Sources: [.github/workflows/gemini-scheduled-issue-triage.yml:1-137](), [.github/workflows/gemini-automated-issue-triage.yml:1-177](), [.github/workflows/gemini-automated-issue-dedup.yml:1-145](), [.github/workflows/label-workstream-rollup.yml:1-30]()`

---

## 2. Helper Scripts and CLI Setup

Repository management scripts inside `.github/scripts/` and CLI utility commands automate repetitive maintenance tasks.

### PR Triage Script (`pr-triage.sh`)
The `.github/scripts/pr-triage.sh` script scans open pull requests, checks for linked issues using regex patterns or GitHub closing references, caches issue labels, and synchronizes `area/` and `status/need-issue` labels between the PR and its parent issue [.github/scripts/pr-triage.sh:1-184]().
- **Caching (`get_issue_labels`)**: Avoids rate limiting by maintaining an in-memory flat cache (`ISSUE_LABELS_CACHE_FLAT`) of issue labels during execution [.github/scripts/pr-triage.sh:11-48]().
- **Draft & Issue Detection**: Automatically manages `status/need-issue` labels depending on whether a PR is a draft or linked to a tracking issue [.github/scripts/pr-triage.sh:51-111]().

### Maintainer Label Synchronization (`sync-maintainer-labels.cjs`)
The `.github/scripts/sync-maintainer-labels.cjs` script recursively traverses sub-issues and markdown task lists to apply the `🔒 maintainer only` label across public and private tracking repositories [.github/scripts/sync-maintainer-labels.cjs:1-75](). It leverages `@octokit/rest` to query GraphQL endpoints for issue hierarchies [.github/scripts/sync-maintainer-labels.cjs:78-166]().

```mermaid
graph TD
    A["TriggerEvent"] --> B[pr-triage.sh]
    A --> C[sync-maintainer-labels.cjs]
    
    B --> D["get_issue_labels()"]
    B --> E["process_pr_optimized()"]
    
    C --> F["extractTaskListLinks()"]
    C --> G["fetchIssueData()"]
    C --> H["paginateConnection()"]

    subgraph "Script Execution Space"
        D --> [.github/scripts/pr-triage.sh:16-48]()
        E --> [.github/scripts/pr-triage.sh:51-126]()
        F --> [.github/scripts/sync-maintainer-labels.cjs:42-75]()
        G --> [.github/scripts/sync-maintainer-labels.cjs:80-166]()
        H --> [.github/scripts/sync-maintainer-labels.cjs:171-209]()
    end
```
*Sources: [.github/scripts/pr-triage.sh:1-184](), [.github/scripts/sync-maintainer-labels.cjs:1-209]()`

---

## 3. Caretaker Agent Cloud Run Services

The `tools/caretaker-agent` directory houses a serverless microservice architecture running on Google Cloud Run to ingest, process, triage, and egress GitHub issues asynchronously.

### Microservice Architecture
1. **Ingestion Service**: Receives GitHub webhook events, validates payload signatures, and queues ingestion tasks.
2. **Triage Worker**: Executes the core triage loop [.github/workflows/gemini-automated-issue-triage.yml:149-160]().
3. **Egress Service**: Dispatches comments, labels, and status events back to GitHub or internal topics.

### Triage Worker Execution Loop
The triage worker controls the execution state machine:
- **Payload Decoding**: Parses and decodes base64-encoded `ISSUE_DETAILS` environment payloads.
- **Distributed Locking (`IssuesStore`)**: Acquires a Firestore-backed execution lock using `lock_holder` IDs to prevent concurrent worker duplication.
- **Quality Routing**: Inspects evaluation results and executes corresponding closure or labeling actions.

```mermaid
graph TD
    A["CloudRunJobExecution"] --> B["DecodePayloadEnv"]
    B --> C["InitializeFirestoreStore"]
    C --> D{AcquireLock}
    D -->|Skip| E[ExitSuccessfully]
    D -->|Proceed| F[RunTriageWorker]
    
    F --> G{TriageSuccess}
    G -->|No| H[ReleaseLockFailure]
    G -->|Yes| I[ValidateTriageSchema]
    
    I --> J{QualityClassification}
    J -->|Spam| K[SendClosureComment]
    J -->|NeedsInfo| L[SendRequestForInfo]
    J -->|Ok| M[AssignEffortLabel]

    subgraph "Python Microservice Space"
        B --> C
        C --> D
        F --> G
        I --> J
    end
```
*Sources: [.github/workflows/gemini-automated-issue-triage.yml:149-160]()`

---

## 4. Maintenance Skills and Commands (`.gemini/`)

Repository maintenance workflows leverage specialized agent skills and prompt files stored under `.gemini/` and invoked via CI or manual sessions:
- **Skill Extraction Agent (`packages/core/src/agents/skill-extraction-agent.ts`)**: Analyzes past conversation sessions to extract durable memory candidates and reusable skills [packages/core/src/agents/skill-extraction-agent.ts:30-42](). It adheres to strict safety guidelines regarding session transcript isolation, secret redaction, and unified diff patch generation [packages/core/src/agents/skill-extraction-agent.ts:44-90]().
- **Experimental Settings (`.gemini/settings.json`)**: Configures runtime settings such as `extensionReloading`, `modelSteering`, `autoMemory`, and developer tooling features [.gemini/settings.json:1-15]().

```mermaid
graph TD
    A["ConversationSessionTranscript"] --> B["buildSystemPrompt()"]
    B --> C["SkillExtractionAgent"]
    C --> D["ExtractDurableMemories"]
    C --> E["ExtractReusableSkills"]
    D --> F["GenerateUnifiedDiffPatch"]
    E --> F

    subgraph "Core Agent Space"
        B --> [packages/core/src/agents/skill-extraction-agent.ts:29-41]()
        C --> [packages/core/src/agents/skill-extraction-agent.ts:31-35]()
        F --> [packages/core/src/agents/skill-extraction-agent.ts:60-76]()
    end
```
*Sources: [packages/core/src/agents/skill-extraction-agent.ts:1-90](), [.gemini/settings.json:1-15]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelogs/index.md](docs/changelogs/index.md)
- [docs/changelogs/latest.md](docs/changelogs/latest.md)
- [docs/changelogs/preview.md](docs/changelogs/preview.md)
- [docs/cli/model-routing.md](docs/cli/model-routing.md)
- [docs/cli/model.md](docs/cli/model.md)
- [docs/cli/settings.md](docs/cli/settings.md)
- [docs/core/gemma-setup.md](docs/core/gemma-setup.md)
- [docs/core/index.md](docs/core/index.md)
- [docs/core/local-model-routing.md](docs/core/local-model-routing.md)
- [docs/core/remote-agents.md](docs/core/remote-agents.md)
- [docs/core/subagents.md](docs/core/subagents.md)
- [docs/get-started/gemini-3.md](docs/get-started/gemini-3.md)
- [docs/get-started/index.md](docs/get-started/index.md)
- [docs/index.md](docs/index.md)
- [docs/local-development.md](docs/local-development.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [docs/resources/faq.md](docs/resources/faq.md)
- [docs/resources/quota-and-pricing.md](docs/resources/quota-and-pricing.md)
- [docs/resources/tos-privacy.md](docs/resources/tos-privacy.md)
- [docs/sidebar.json](docs/sidebar.json)
- [packages/cli/src/config/config.test.ts](packages/cli/src/config/config.test.ts)
- [packages/cli/src/config/config.ts](packages/cli/src/config/config.ts)
- [packages/cli/src/config/settings.test.ts](packages/cli/src/config/settings.test.ts)
- [packages/cli/src/config/settings.ts](packages/cli/src/config/settings.ts)
- [packages/cli/src/config/settingsSchema.test.ts](packages/cli/src/config/settingsSchema.test.ts)
- [packages/cli/src/config/settingsSchema.ts](packages/cli/src/config/settingsSchema.ts)
- [packages/cli/src/gemini.test.tsx](packages/cli/src/gemini.test.tsx)
- [packages/cli/src/gemini.tsx](packages/cli/src/gemini.tsx)
- [packages/cli/src/ui/App.test.tsx](packages/cli/src/ui/App.test.tsx)
- [packages/cli/src/ui/App.tsx](packages/cli/src/ui/App.tsx)
- [packages/core/src/agents/cli-help-agent.test.ts](packages/core/src/agents/cli-help-agent.test.ts)
- [packages/core/src/agents/cli-help-agent.ts](packages/core/src/agents/cli-help-agent.ts)
- [packages/core/src/config/config.test.ts](packages/core/src/config/config.test.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [schemas/settings.schema.json](schemas/settings.schema.json)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the Gemini CLI repository. It serves as a technical reference for onboarding engineers to understand the internal language and implementation mappings of the system.

## Core Concepts

### Agent Loop Context
The `AgentLoopContext` is a foundational interface that encapsulates the state and services required for a single execution loop of the AI agent. It acts as a dependency container passed to the `GeminiClient`.

*   **Implementation:** `AgentLoopContext` [packages/core/src/config/agent-loop-context.ts:1-20]()
*   **Key Properties:** Includes references to the `Config` instance, `GeminiClient`, and current session state.
*   **Sources:** [packages/core/src/config/config.ts:114-127](), [packages/core/src/core/client.ts:113-113]()

### Approval Mode
A security setting that determines the level of user intervention required before a tool is executed. It is evaluated by the `PolicyEngine` to decide if a tool call should be blocked, allowed, or if the user should be prompted.

*   **Implementation:** `ApprovalMode` enum in [packages/core/src/policy/types.ts:151-155]()
*   **Modes:**
    *   `default`: Prompts the user for every tool execution.
    *   `auto_edit`: Automatically approves file editing tools (e.g., `edit`, `write_file`) but prompts for others.
    *   **Plan Mode**: Read-only mode where no state-changing tools are allowed. Activated via `EnterPlanModeTool` [packages/core/src/config/config.ts:54-58]().
    *   **YOLO Mode**: Automatically approves all tool executions (enabled via `--yolo` or `--approval-mode=yolo`).
*   **Sources:** [packages/cli/src/config/config.ts:86-92](), [packages/cli/src/config/settingsSchema.ts:228-240](), [packages/core/src/config/config.ts:151-166]()

### Checkpointing
A persistence mechanism that saves the state of a session at specific intervals to allow for recovery or "rewinding" the conversation.

*   **Implementation:** Managed via settings in `general.checkpointing` [packages/cli/src/config/settingsSchema.ts:134-142]().
*   **Logic:** Enables session recovery and state preservation across restarts via `cleanupCheckpoints` [packages/cli/src/gemini.tsx:68-71]().
*   **Sources:** [packages/cli/src/config/settingsSchema.ts:134-142](), [schemas/settings.schema.json:134-142]()

### GEMINI.md
A project-specific context file that provides the model with persistent memory, instructions, or project-specific rules. It is often used by the model to track progress or store long-term facts.

*   **Implementation:** `MemoryTool` and `setGeminiMdFilename`.
*   **Code Pointers:** [packages/core/src/tools/memoryTool.ts:45-51](), [packages/core/src/config/config.ts:48-51]()
*   **Sources:** [packages/cli/src/config/config.ts:18-21](), [packages/core/src/config/config.test.ts:145-167]()

### LiteRT-LM
A local, on-device routing and execution client used for lighter-weight tasks or routing decisions before hitting the full Gemini API.

*   **Implementation:** `LocalLiteRtLmClient` [packages/core/src/core/localLiteRtLmClient.ts:61-61]()
*   **Usage:** Integrated into the `Config` for local model routing and availability checks.
*   **Sources:** [packages/core/src/config/config.ts:65-65](), [packages/core/src/config/config.ts:123-134]()

### Session Management (A2A & ACP)
*   **A2A (Agent-to-Agent)**: The protocol and server architecture allowing different AI agents to communicate.
*   **ACP (Agent Client Protocol)**: A standardized protocol for IDEs and other clients to communicate with the Gemini CLI agent.
*   **Sources:** [packages/cli/src/config/config.ts:92-98](), [packages/cli/src/gemini.tsx:85-87]()

### Generalist Agent & Sub-agents
The system employs a `GeneralistAgent` as the primary entry point, which can delegate tasks to specialized `Sub-agents` or `Skills`.
*   **Implementation:** `AgentRegistry` [packages/core/src/agents/registry.ts:206-213]() and `SkillManager` [packages/core/src/skills/skillManager.ts:176-176]().
*   **Sources:** [packages/core/src/config/config.ts:170-181](), [packages/core/src/agents/types.ts:1-50]()

---

## Technical Components

### GeminiClient
The primary orchestrator for interacting with the Gemini API. It manages conversation history, triggers tool execution, and handles model switching.

*   **Class:** `GeminiClient` [packages/core/src/core/client.ts:93-95]()
*   **Responsibilities:**
    *   Maintaining `GeminiChat` sessions [packages/core/src/core/client.ts:94-96]().
    *   Firing `BeforeAgent` and `AfterAgent` hooks [packages/core/src/core/client.ts:165-240]().
    *   Interfacing with `LoopDetectionService` and `ChatCompressionService` [packages/core/src/core/client.ts:97-99]().

### GeminiChat
A low-level wrapper around the Gemini API that handles streaming, retries, and history management. It is a customized version of the standard SDK chat to handle tool response edge cases and synthetic thought signatures.

*   **Class:** `GeminiChat` [packages/core/src/core/geminiChat.ts:32-35]()
*   **Logic:** Implements `sendMessageStream` with `MID_STREAM_RETRY_OPTIONS` [packages/core/src/core/geminiChat.ts:88-103]().
*   **Sources:** [packages/core/src/core/client.ts:32-35](), [packages/core/src/core/geminiChat.ts:7-21]()

### Tool Registry
A central service for discovering, registering, and retrieving tools available to the model.

*   **Class:** `ToolRegistry` [packages/core/src/tools/tool-registry.ts:31-35]()
*   **Key Function:** `getFunctionDeclarations()` converts registered TypeScript tools into JSON schema formats compatible with the Gemini API.
*   **Sources:** [packages/core/src/config/config.ts:31-35](), [packages/core/src/config/config.test.ts:110-135]()

### MCP (Model Context Protocol)
An open standard that allows the CLI to connect to external servers (MCP Servers) to fetch data or execute tools not built directly into the core.

*   **Implementation:** `McpClientManager` [packages/core/src/tools/mcp-client-manager.ts:1-100]()
*   **Configuration:** Defined in `settings.json` under the `mcpServers` key [packages/cli/src/config/settingsSchema.ts:161-178]().
*   **Sources:** [packages/cli/src/config/settingsSchema.ts:161-178](), [packages/core/src/config/config.test.ts:123-143]()

### Context Manager
Orchestrates the lifecycle of project context, including JIT (Just-In-Time) discovery of relevant files and managing hierarchical memory.

*   **Class:** `ContextManager` [packages/core/src/context/contextManager.ts:48-52]()
*   **Implementation:** Initialized via `initializeContextManager` [packages/core/src/core/client.ts:77-80]().
*   **Sources:** [packages/core/src/core/client.ts:101-105](), [packages/core/src/config/config.ts:132-138]()

### Conseca
A specialized AI-based safety checker used to validate tool calls against safety and policy rules.
*   **Implementation:** `ConsecaSafetyChecker` [packages/core/src/policy/types.ts:155-166]()
*   **Role:** Integrated into the `PolicyEngine` to provide automated safety evaluations of proposed model actions.
*   **Sources:** [packages/core/src/config/config.ts:150-166]()

---

## Data Flow & Architecture Diagrams

### From Natural Language to Code Entity
This diagram illustrates how a user's text input is transformed into internal code entities and eventually API calls, bridging Natural Language Space to Code Entity Space.

User Prompt Processing Flow
```mermaid
graph TD
    User["User Input (Terminal)"] --> InputPrompt["InputPrompt Component (InputPrompt.tsx)"]
    InputPrompt --> useGeminiStream["useGeminiStream.ts Hook"]
    
    subgraph "Core Logic"
        useGeminiStream --> GeminiClient["GeminiClient.sendMessageStream() (client.ts)"]
        GeminiClient --> GeminiChat["GeminiChat.ts (API Wrapper)"]
        GeminiChat --> ContentGenerator["ContentGenerator.ts (SDK Wrapper)"]
    end
    
    subgraph "Context Enrichment"
        Config["Config.ts Service"] -.->|Provides System Prompt| GeminiClient
        MemoryContextManager["MemoryContextManager.ts"] -.->|Provides GEMINI.md Context| GeminiClient
        PromptProvider["PromptProvider.ts"] -.->|Generates SystemPromptOptions| GeminiClient
    end
    
    ContentGenerator --> API["Gemini API (Google GenAI SDK)"]
```
Sources: [packages/cli/src/ui/hooks/useGeminiStream.ts:216-231](), [packages/core/src/core/client.ts:93-115](), [packages/core/src/core/geminiChat.ts:10-21](), [packages/core/src/config/config.ts:130-135](), [packages/core/src/config/config.ts:142-145]()

### Tool Execution Lifecycle
This diagram maps the conceptual "Tool Call" to the specific classes and methods responsible for its lifecycle, mapping system names to code entities.

Tool Execution Mapping
```mermaid
graph LR
    subgraph "Model Response"
        API_Resp["API JSON Response"] -->|FunctionCall| Turn["Turn Class (turn.ts)"]
    end

    subgraph "Execution Pipeline"
        Turn -->|Enqueues| Scheduler["useToolScheduler.ts / CoreToolScheduler"]
        Scheduler -->|Lookup| Registry["ToolRegistry (tool-registry.ts)"]
        Registry -->|Instance| Tool["Tool Implementation (e.g., ShellTool.ts)"]
        Tool -->|Execute| OS["System/Sandbox (sandboxManager.ts)"]
    end

    subgraph "Policy & Security"
        Scheduler -->|Check| PolicyEngine["PolicyEngine (policy-engine.ts)"]
        PolicyEngine -->|Decision| Approval["ApprovalMode (policy/types.ts)"]
    end
```
Sources: [packages/core/src/core/turn.ts:22-26](), [packages/core/src/tools/tool-registry.ts:31-35](), [packages/core/src/config/config.ts:41-43](), [packages/core/src/policy/policy-engine.ts:150-160](), [packages/core/src/services/sandboxManager.ts:67-73]()

---

## Configuration & Settings Glossary

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Settings Schema** | The canonical definition of all valid settings, types, and defaults. | [packages/cli/src/config/settingsSchema.ts:159-163]() |
| **Merge Strategy** | Logic for combining settings from different scopes (REPLACE, CONCAT, UNION, SHALLOW_MERGE). | [packages/cli/src/config/settingsSchema.ts:90-99]() |
| **Model Config** | Configuration for specific LLM models, including temperature and topP. | [packages/core/src/services/modelConfigService.ts:127-140]() |
| **Workspace Trust** | A security state determining if a folder is allowed to run sensitive tools. | [packages/cli/src/config/trustedFolders.ts:57]() |
| **Telemetry Target** | The destination for logs and metrics (e.g., Clearcut or OTLP). | [packages/core/src/telemetry/index.ts:72-81]() |
| **MergedSettings** | The final resolved settings object after applying hierarchy and scope. | [packages/cli/src/config/settings.ts:31-35]() |
| **YOLO Mode** | Command-line flag `--yolo` that forces `ApprovalMode.YOLO`. | [packages/cli/src/config/config.ts:91-93]() |
| **CliArgs** | Interface representing parsed command-line arguments. | [packages/cli/src/config/config.ts:82-119]() |
| **HistoryItem** | Data structure representing a single message or tool event in UI history. | [packages/cli/src/ui/types.ts:65-73]() |
| **Clearcut** | Internal Google telemetry service used for logging events. | [packages/core/src/telemetry/index.ts:72-81]() |
| **PTY** | Pseudo-terminal used for executing shell commands with full terminal support. | [packages/cli/src/config/config.ts:29-32]() |
| **TextBuffer** | Internal representation of the terminal input line used for markdown splitting. | [packages/cli/src/ui/hooks/useGeminiStream.ts:83-85]() |
| **Worktree** | Isolated directory for agent tasks to prevent interference with local dev. | [packages/cli/src/config/config.ts:89-91]() |
| **PipelineOrchestrator** | Internal logic for orchestrating multi-turn agent interactions. | [packages/core/src/core/client.ts:114-120]() |
| **DiscoveredMCPTool** | A tool dynamically loaded from an external MCP server. | [packages/core/src/tools/mcp-tool.ts:1-30]() |
| **JIT Context** | Just-In-Time context discovery triggered by model needs. | [packages/core/src/context/contextManager.ts:48-55]() |
| **Hierarchical Memory** | Multi-layered memory system (Project, User, Session). | [packages/core/src/config/config.ts:174-178]() |
| **SlashCommand** | CLI commands starting with `/` (e.g., `/help`, `/chat`). | [packages/cli/src/ui/hooks/useGeminiStream.ts:80-83]() |
| **AtCommand** | Context references starting with `@` (e.g., `@file.txt`). | [packages/cli/src/ui/hooks/useGeminiStream.ts:80-83]() |
| **TopicTool** | Tool used to update the conversation topic for session organization. | [packages/core/src/tools/topicTool.ts:50-55]() |
| **WriteTodosTool** | Specialized tool for maintaining a `TODO.md` file in the workspace. | [packages/core/src/tools/write-todos.ts:94-98]() |
| **AgentSession** | A protocol wrapper managing the state of a single interactive session. | [packages/core/src/core/client.ts:93-120]() |
| **CompleteTaskTool** | A tool signaled to indicate the agent has finished its objective. | [packages/cli/src/ui/hooks/useGeminiStream.ts:41-45]() |
| **LiteRtServerManager** | Service managing the lifecycle of local LiteRT inference servers. | [packages/core/src/config/config.ts:65-68]() |

Sources: [packages/cli/src/config/settingsSchema.ts:1-163](), [packages/core/src/config/config.ts:1-181](), [packages/core/src/telemetry/index.ts:72-81](), [packages/cli/src/config/settings.ts:1-50](), [packages/cli/src/config/config.ts:77-119](), [packages/core/src/core/client.ts:93-120]()