<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 3 Architecture · fetched 2026-11-13 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/kilo-gateway/package.json](packages/kilo-gateway/package.json)
- [packages/kilo-i18n/package.json](packages/kilo-i18n/package.json)
- [packages/kilo-telemetry/package.json](packages/kilo-telemetry/package.json)
- [packages/kilo-ui/package.json](packages/kilo-ui/package.json)
- [packages/kilo-vscode/package.json](packages/kilo-vscode/package.json)
- [packages/opencode/package.json](packages/opencode/package.json)
- [packages/opencode/src/config/config.ts](packages/opencode/src/config/config.ts)
- [packages/opencode/src/kilocode/server/httpapi/groups/kilocode.ts](packages/opencode/src/kilocode/server/httpapi/groups/kilocode.ts)
- [packages/opencode/src/kilocode/server/httpapi/handlers/kilocode.ts](packages/opencode/src/kilocode/server/httpapi/handlers/kilocode.ts)
- [packages/opencode/src/provider/provider.ts](packages/opencode/src/provider/provider.ts)
- [packages/opencode/src/provider/transform.ts](packages/opencode/src/provider/transform.ts)
- [packages/opencode/src/server/server.ts](packages/opencode/src/server/server.ts)
- [packages/opencode/src/session/llm.ts](packages/opencode/src/session/llm.ts)
- [packages/opencode/test/config/config.test.ts](packages/opencode/test/config/config.test.ts)
- [packages/opencode/test/kilocode/server/httpapi-exercise-scenarios.ts](packages/opencode/test/kilocode/server/httpapi-exercise-scenarios.ts)
- [packages/opencode/test/kilocode/server/httpapi-public.test.ts](packages/opencode/test/kilocode/server/httpapi-public.test.ts)
- [packages/opencode/test/provider/amazon-bedrock.test.ts](packages/opencode/test/provider/amazon-bedrock.test.ts)
- [packages/opencode/test/provider/gitlab-duo.test.ts](packages/opencode/test/provider/gitlab-duo.test.ts)
- [packages/opencode/test/provider/provider.test.ts](packages/opencode/test/provider/provider.test.ts)
- [packages/opencode/test/provider/transform.test.ts](packages/opencode/test/provider/transform.test.ts)
- [packages/opencode/test/session/llm.test.ts](packages/opencode/test/session/llm.test.ts)
- [packages/plugin/package.json](packages/plugin/package.json)
- [packages/script/package.json](packages/script/package.json)
- [packages/sdk/js/package.json](packages/sdk/js/package.json)
- [packages/sdk/js/src/gen/sdk.gen.ts](packages/sdk/js/src/gen/sdk.gen.ts)
- [packages/sdk/js/src/gen/types.gen.ts](packages/sdk/js/src/gen/types.gen.ts)
- [packages/sdk/js/src/v2/gen/sdk.gen.ts](packages/sdk/js/src/v2/gen/sdk.gen.ts)
- [packages/sdk/js/src/v2/gen/types.gen.ts](packages/sdk/js/src/v2/gen/types.gen.ts)
- [packages/sdk/openapi.json](packages/sdk/openapi.json)
- [packages/ui/package.json](packages/ui/package.json)
- [perf/test-suite.md](perf/test-suite.md)
- [script/upstream/package.json](script/upstream/package.json)

</details>



## Purpose and Scope

This document provides a high-level overview of the Kilo Code system architecture. Kilo Code is built on a client-server model where a central backend, the `opencode` CLI, manages all AI logic, tool execution, and project state. All user interfaces connect to this backend via a standardized HTTP REST API and Server-Sent Events (SSE) for streaming updates.

This page introduces the main architectural components, their relationships, and communication patterns. For detailed technical information, see the following child pages:
- [Monorepo Structure](#3.1) — Layout of Bun-managed workspaces and package roles.
- [Multi-Interface Design](#3.2) — The HTTP server-as-backend pattern, SDK, and SSE event streaming.
- [Plugin System](#3.3) — Plugin architecture, hook systems, and plugin loading.
- [State Management and Events](#3.4) — The event Bus system and state synchronization across instances.
- [Shared Core Package (@opencode-ai/core)](#3.5) — The shared library and its key namespaces.

---

## System Overview

Kilo Code cleanly separates the AI-powered backend from the UI layers. The core backend server runs in the `opencode` CLI process, handling session management, AI prompting, plugin execution, and project state. All user interfaces interact with this backend over HTTP APIs plus SSE event streams for real-time UI updates.

### Top-Level Component Relationship Diagram

```mermaid
graph TB
    subgraph "Frontends (Clients)"
        VSCODE["kilo-vscode<br/>[packages/kilo-vscode]<br/>(VS Code Extension)"]
        TUI["opencode tui<br/>[packages/opencode/src/index.ts]<br/>(CLI Terminal)"]
        JETBRAINS["kilo-jetbrains<br/>[packages/kilo-jetbrains]<br/>(JetBrains Plugin)"]
        ZED["Zed Extension<br/>(via ACP Protocol)"]
        SDK["@kilocode/sdk<br/>[packages/sdk/js]"]
        WEB_CONSOLE["kilo-console<br/>[packages/kilo-console]<br/>(Web UI)"]
    end

    subgraph "Backend (Server)"
        CLI["opencode CLI<br/>[packages/opencode/src/index.ts]"]
        HTTP_SERVER["HTTP Server<br/>[packages/opencode/src/server/server.ts]"]
        APP_RUNTIME["AppNodeBuilder<br/>[packages/opencode/src/session/prompt.ts:2-2]"]
        INSTANCE_STATE["InstanceState<br/>[packages/opencode/src/effect/instance-state.ts]"]
        AGENT_LOOP["SessionProcessor<br/>[packages/opencode/src/session/processor.ts]"]

        subgraph "Core Services"
            LSP["LSP<br/>[packages/opencode/src/lsp/lsp.ts]"]
            MCP["MCP<br/>[packages/opencode/src/mcp.ts]"]
            TOOL_REGISTRY["ToolRegistry<br/>[packages/opencode/src/session/prompt.ts:46-46]"]
            PLUGIN_SERVICE["Plugin<br/>[packages/opencode/src/session/prompt.ts:44-44]"]
            VCS_SERVICE["Git<br/>[packages/opencode/src/config/config.ts:50-50]"]
            MEMORY_SERVICE["KiloMemory<br/>[packages/kilo-memory]"]
        end
    end

    subgraph "External"
        LLM_PROVIDERS["AI Providers<br/>(OpenAI, Anthropic, etc.)"]
        KILO_GATEWAY["Kilo Gateway<br/>[packages/kilo-gateway]"]
    end

    VSCODE <-->|"HTTP / SSE"| HTTP_SERVER
    TUI <-->|"In-process HTTP / SSE"| HTTP_SERVER
    JETBRAINS <-->|"HTTP / SSE"| HTTP_SERVER
    WEB_CONSOLE <-->|"HTTP / SSE"| HTTP_SERVER
    ZED <-->|"ACP Protocol"| CLI

    VSCODE -.-> SDK
    JETBRAINS -.-> SDK
    WEB_CONSOLE -.-> SDK

    CLI --> HTTP_SERVER
    HTTP_SERVER --> APP_RUNTIME
    APP_RUNTIME --> INSTANCE_STATE
    INSTANCE_STATE --> AGENT_LOOP
    AGENT_LOOP --> TOOL_REGISTRY
    AGENT_LOOP --> LLM_PROVIDERS
    LLM_PROVIDERS <--> KILO_GATEWAY

    APP_RUNTIME --> LSP
    APP_RUNTIME --> MCP
    APP_RUNTIME --> PLUGIN_SERVICE
    APP_RUNTIME --> VCS_SERVICE
    APP_RUNTIME --> MEMORY_SERVICE
```

This diagram highlights:
- `opencode CLI` as the central backend server and AI engine [packages/opencode/package.json:19-22]().
- Multiple client frontends connecting over HTTP + SSE or ACP for Zed [packages/sdk/js/src/v2/gen/types.gen.ts:7-216]().
- The shared SDK library used by frontend clients for API integration [packages/sdk/js/package.json:12-21]().
- The `AppNodeBuilder` [packages/opencode/src/session/prompt.ts:2-2]() which orchestrates core services like `SessionProcessor` [packages/opencode/src/session/processor.ts]() and `ToolRegistry` [packages/opencode/src/session/prompt.ts:46-46]() to interact with AI providers.

For details on how frontends connect, see [Multi-Interface Design](#3.2).

**Sources:**
[packages/opencode/package.json:19-22](), [packages/sdk/js/package.json:12-21](), [packages/sdk/js/src/v2/gen/types.gen.ts:7-216](), [packages/opencode/src/session/prompt.ts:2-2](), [packages/opencode/src/session/processor.ts](), [packages/opencode/src/session/prompt.ts:46-46](), [packages/kilo-memory](), [packages/opencode/src/config/config.ts:50-50](), [packages/opencode/src/session/prompt.ts:44-44](), [packages/kilo-jetbrains](), [packages/kilo-vscode]()

---

## Core Architecture Patterns

### Client-Server Model

The `opencode` CLI runs a persistent HTTP server implemented with the Effect platform [packages/opencode/package.json:153-153](). This server exposes a REST API for client commands and a streaming SSE endpoint for push-based event notifications.

- **REST API:** Clients send requests to create sessions, prompt the AI, manage configuration, and respond to permission requests. The OpenAPI schema defines the full HTTP API contract [packages/sdk/openapi.json:1-123](). The server routes are defined in [packages/opencode/src/server/server.ts]().
- **Event Streaming:** The server pushes real-time session and project updates to clients using SSE. Events include message partial updates (`EventSessionNextTextDelta`), session status changes, and tool execution results [packages/sdk/js/src/v2/gen/types.gen.ts:7-216]().

For more information on the HTTP server and SSE, see [Multi-Interface Design](#3.2).

**Sources:**
[packages/opencode/package.json:153-153](), [packages/sdk/openapi.json:1-123](), [packages/opencode/src/server/server.ts](), [packages/sdk/js/src/v2/gen/types.gen.ts:7-216]()

### Instance and Session Management

An `InstanceContext` scopes resources and session state to a working directory/project [packages/opencode/src/config/config.ts:29-29](). The `SessionProcessor` logic manages the LLM interaction loop, session state transitions, and tool interactions [packages/opencode/src/session/processor.ts](). The `AppNodeBuilder` [packages/opencode/src/session/prompt.ts:2-2]() provides the Effect-based environment for these services.

For details on state management and events, see [State Management and Events](#3.4).

**Sources:**
[packages/opencode/src/config/config.ts:29-29](), [packages/opencode/src/session/processor.ts](), [packages/opencode/src/session/prompt.ts:2-2]()

### Configuration System

The layered configuration system merges defaults, user, and project configs. It supports migration from legacy configs by normalizing keys like `theme` or `keybinds` via `normalizeLoadedConfig` [packages/opencode/src/config/config.ts:85-95]().

**Sources:**
[packages/opencode/src/config/config.ts:85-95]()

### Mapping Natural Language Concepts to Code Entities

```mermaid
graph LR
    subgraph "Natural Language Space"
        USER_PROMPT["User Prompt<br/>'Refactor this function'"]
        LLM_REASONING["LLM Reasoning<br/>'Reading file contents first'"]
        TOOL_ACTION["Tool Action<br/>'Read file: src/main.ts'"]
    end

    subgraph "Code Entity Space"
        SESSION_PROMPT["KiloSessionPrompt<br/>[packages/opencode/src/session/prompt.ts:8-8]"]
        LLM_STREAM["LLM.Service.stream<br/>[packages/opencode/src/session/llm.ts:41-41]"]
        MESSAGE_PART_DELTA["EventV2.EventSessionNextTextDelta<br/>[packages/sdk/js/src/v2/gen/types.gen.ts:31-31]"]
        TOOL_CALL_EVENT["EventV2.EventSessionNextToolCalled<br/>[packages/sdk/js/src/v2/gen/types.gen.ts:41-41]"]
        PERMISSION_ASK_EVENT["EventV2.EventPermissionV2Asked<br/>[packages/sdk/js/src/v2/gen/types.gen.ts:58-58]"]
        TOOL_REGISTRY["ToolRegistry<br/>[packages/opencode/src/session/prompt.ts:46-46]"]
        VCS_SERVICE["Git<br/>[packages/opencode/src/config/config.ts:50-50]"]
    end

    USER_PROMPT --> SESSION_PROMPT
    SESSION_PROMPT --> LLM_STREAM
    LLM_STREAM --> MESSAGE_PART_DELTA
    MESSAGE_PART_DELTA --> TOOL_CALL_EVENT
    TOOL_CALL_EVENT --> PERMISSION_ASK_EVENT
    TOOL_CALL_EVENT --> TOOL_REGISTRY
    TOOL_REGISTRY --> VCS_SERVICE
    VCS_SERVICE --> LLM_REASONING
    TOOL_ACTION --> TOOL_REGISTRY
```

This diagram illustrates the flow from a user's natural language prompt to the internal code entities responsible for processing it. The `KiloSessionPrompt` [packages/opencode/src/session/prompt.ts:8-8]() initiates the AI interaction, leading to `LLM.Service.stream` [packages/opencode/src/session/llm.ts:41-41]() for generating responses. These responses are streamed back as `EventV2.EventSessionNextTextDelta` [packages/sdk/js/src/v2/gen/types.gen.ts:31-31]() or `EventV2.EventSessionNextToolCalled` [packages/sdk/js/src/v2/gen/types.gen.ts:41-41](). Tool calls are handled by `ToolRegistry` [packages/opencode/src/session/prompt.ts:46-46](), which might interact with services like `Git` [packages/opencode/src/config/config.ts:50-50]() and potentially trigger `EventV2.EventPermissionV2Asked` [packages/sdk/js/src/v2/gen/types.gen.ts:58-58]() if permissions are required.

**Sources:**
[packages/opencode/src/session/prompt.ts:8-8](), [packages/opencode/src/session/llm.ts:41-41](), [packages/sdk/js/src/v2/gen/types.gen.ts:31-31](), [packages/sdk/js/src/v2/gen/types.gen.ts:41-41](), [packages/sdk/js/src/v2/gen/types.gen.ts:58-58](), [packages/opencode/src/session/prompt.ts:46-46](), [packages/opencode/src/config/config.ts:50-50]()

---

## Monorepo and Package Roles

The Kilocode repository is organized as a Bun monorepo workspace [bun.lock:4-14](). For a comprehensive list and description of all packages, see [Monorepo Structure](#3.1).

| Package | Role |
|---------|------|
| `packages/opencode` | Core CLI backend implementing the HTTP server, agent system, and TUI [packages/opencode/package.json:4-24](). |
| `packages/core` | Shared library containing fundamental types, utilities, and Effect services used across the monorepo [bun.lock:71-146](). |
| `packages/schema` | Defines shared Zod schemas for API contracts and data structures [bun.lock:44-44](). |
| `packages/protocol` | Defines shared communication protocols, e.g., for events [bun.lock:43-43](). |
| `packages/server` | Provides HTTP server utilities and middleware for `opencode` [bun.lock:50-50](). |
| `packages/client` | Effect-based client for interacting with the `opencode` HTTP API [bun.lock:39-45](). |
| `packages/sdk` | Shared JavaScript SDK with OpenAPI client and V2 API types [packages/sdk/js/package.json:3-21](). |
| `packages/plugin` | Plugin system framework including tool abstractions and hooks [packages/plugin/package.json:1-19](). |
| `packages/ui` | Shared SolidJS UI components for building frontend interfaces [packages/ui/package.json:1-61](). |
| `packages/tui` | Terminal User Interface for `opencode` [bun.lock:599-605](). |
| `packages/codemode` | Sandboxed interpreter for executing code transformations [bun.lock:63-70](). |
| `packages/llm` | The LLM client library supporting multiple providers and request transformations [bun.lock:118-118](). |
| `packages/kilo-gateway` | OpenAI-compatible proxy server routing requests to providers [bun.lock:109-109](). |
| `packages/kilo-indexing` | Codebase indexing and vector search engine [bun.lock:110-110](). |
| `packages/kilo-memory` | Agent memory management and storage [bun.lock:414-420](). |
| `packages/kilo-sandbox` | Sandboxing utilities for secure execution [bun.lock:112-112](). |
| `packages/kilo-telemetry` | Telemetry collection and reporting [bun.lock:421-427](). |
| `packages/kilo-i18n` | Kilo-specific internationalization overrides [bun.lock:400-406](). |
| `packages/kilo-docs` | Documentation site [bun.lock:393-399](). |
| `packages/kilo-vscode` | VS Code extension [bun.lock:613-619](). |
| `packages/kilo-jetbrains` | JetBrains IDE plugin [bun.lock:407-413](). |
| `packages/plugin-atomic-chat` | Example plugin for local AI providers [bun.lock:428-434](). |
| `packages/http-recorder` | Utility for recording and replaying HTTP requests for testing [bun.lock:154-154](). |
| `packages/effect-drizzle-sqlite` | Effect-based Drizzle ORM integration for SQLite [bun.lock:176-182](). |
| `packages/effect-sqlite-node` | Effect-based SQLite client for Node.js [bun.lock:190-196](). |

**Sources:**
[bun.lock:4-14](), [packages/opencode/package.json:4-24](), [packages/sdk/js/package.json:3-21](), [packages/plugin/package.json:1-19](), [packages/ui/package.json:1-61](), [bun.lock:71-146](), [bun.lock:44-44](), [bun.lock:43-43](), [bun.lock:50-50](), [bun.lock:39-45](), [bun.lock:599-605](), [bun.lock:63-70](), [bun.lock:118-118](), [bun.lock:109-109](), [bun.lock:110-110](), [bun.lock:414-420](), [bun.lock:112-112](), [bun.lock:421-427](), [bun.lock:400-406](), [bun.lock:393-399](), [bun.lock:613-619](), [bun.lock:407-413](), [bun.lock:428-434](), [bun.lock:154-154](), [bun.lock:176-182](), [bun.lock:190-196]()

---

## Extension and Integration Points

### Tooling and Permission System

The backend's agent uses a permission ruleset to govern tool access. Tools are defined via the plugin framework [packages/plugin/package.json:13-13](). The `ToolRegistry` [packages/opencode/src/session/prompt.ts:46-46]() manages available tools, and the `Permission` service [packages/opencode/src/session/prompt.ts:61-61]() handles user prompts for tool execution.

**Sources:**
[packages/plugin/package.json:13-13](), [packages/opencode/src/session/prompt.ts:46-46](), [packages/opencode/src/session/prompt.ts:61-61]()

### AI Provider Abstraction

Kilo Code integrates numerous AI providers (OpenAI, Anthropic, etc.) via the `@ai-sdk` ecosystem and `ProviderTransform` logic [packages/opencode/package.json:73-92](), [packages/opencode/src/provider/transform.ts:45-101](). The `LLM` service [packages/opencode/src/session/llm.ts:41-41]() provides a unified interface for interacting with these providers.

**Sources:**
[packages/opencode/package.json:73-92](), [packages/opencode/src/provider/transform.ts:45-101](), [packages/opencode/src/session/llm.ts:41-41]()

### API Data Flow: Tool Execution Example

```mermaid
sequenceDiagram
    participant UI as Frontend (VS Code, TUI)
    participant HTTP_SERVER as opencode HTTP Server
    participant AGENT_LOOP as SessionProcessor
    participant PERMISSION_SERVICE as Permission
    participant TOOL_REGISTRY as ToolRegistry
    participant VCS_SERVICE as Git

    UI->>HTTP_SERVER: POST /session/:id/prompt (User prompt)
    HTTP_SERVER->>AGENT_LOOP: Effect.run(SessionProcessor.process)
    AGENT_LOOP->>TOOL_REGISTRY: Request tool execution (e.g., ReadTool)
    TOOL_REGISTRY->>PERMISSION_SERVICE: Check permissions (e.g., for file access)
    PERMISSION_SERVICE-->>HTTP_SERVER: EventV2.EventPermissionV2Asked
    HTTP_SERVER->>UI: SSE: EventV2.EventPermissionV2Asked (Prompt user for approval)
    UI->>HTTP_SERVER: POST /permission/reply (User grants permission)
    HTTP_SERVER->>PERMISSION_SERVICE: Permission.Service.reply
    PERMISSION_SERVICE-->>TOOL_REGISTRY: Permission granted
    TOOL_REGISTRY->>VCS_SERVICE: Execute tool (e.g., Git.Service.diff)
    VCS_SERVICE-->>AGENT_LOOP: Tool output (e.g., file diff)
    AGENT_LOOP->>HTTP_SERVER: EventV2.EventSessionNextTextDelta / EventV2.EventSessionNextToolResult
    HTTP_SERVER->>UI: SSE: Stream updates to UI
```

This sequence diagram illustrates a common interaction flow where a user prompt leads to tool execution, potentially requiring user permission, and then streaming the results back to the UI. The `opencode` CLI's `HTTP_SERVER` [packages/opencode/src/server/server.ts]() acts as the central hub, routing requests and streaming events. The `SessionProcessor` [packages/opencode/src/session/processor.ts]() orchestrates the AI logic, interacting with `ToolRegistry` [packages/opencode/src/session/prompt.ts:46-46]() and `Permission` [packages/opencode/src/session/prompt.ts:61-61]().

**Sources:**
[packages/opencode/src/server/server.ts](), [packages/opencode/src/session/processor.ts]() [packages/opencode/src/session/prompt.ts:46-46](), [packages/opencode/src/session/prompt.ts:61-61]()

---

This top-level architecture page establishes foundational understanding of how Kilo Code's components are organized and interoperate.

For further technical details and subsystem breakdowns, please visit the linked child pages:
- [Monorepo Structure](#3.1)
- [Multi-Interface Design](#3.2)
- [Plugin System](#3.3)
- [State Management and Events](#3.4)
- [Shared Core Package (@opencode-ai/core)](#3.5)

---

