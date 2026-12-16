# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/src/content/docs/en/configuration/overview.md](docs/src/content/docs/en/configuration/overview.md)
- [docs/src/content/docs/en/index.md](docs/src/content/docs/en/index.md)
- [docs/src/content/docs/zh/configuration/overview.md](docs/src/content/docs/zh/configuration/overview.md)
- [docs/src/content/docs/zh/index.md](docs/src/content/docs/zh/index.md)
- [docs/src/pages/configuration.astro](docs/src/pages/configuration.astro)
- [docs/src/pages/en/configuration.astro](docs/src/pages/en/configuration.astro)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Claude Code Router (CCR) is a local model gateway and control plane designed to route AI agent requests from coding tools like **Claude Code**, **Codex**, **Grok CLI**, **Kimi CLI**, **Kilo Code**, **OpenCode**, **Pi**, **ZCode**, and **WorkBuddy** to a variety of upstream LLM providers [README.md:39-40](). It acts as a unified bridge, allowing users to leverage diverse models (OpenAI, Anthropic, Gemini, OpenRouter, DeepSeek, Moonshot, etc.) through a single local endpoint while providing advanced features such as routing rules, cost tracking, token accounting, and model fusion [README.md:39-72]().

The project is structured as a monorepo containing core services, a CLI runner, an Electron desktop shell, and a React web management UI [package.json:23-25](), offering both a headless daemon capability via `ccr` and a full desktop application experience with SQLite persistence [README.md:44-44](), [package.json:81-81]().

For detailed information about specific subsystems, see [System Architecture](#1.1) for the high-level design, [Key Features](#1.2) for a breakdown of capabilities, and [Monorepo Structure](#1.3) for the repository layout.

Sources: [README.md:39-72](), [package.json:23-25]()

## Purpose and Key Shift

The primary purpose of CCR is to decouple AI agents from specific provider backends. Instead of configuring every client separately, users point their coding tools to a local CCR endpoint, establishing a stable target while managing provider credentials, routing policies, and fallback chains centrally [README.md:60-68](). 

The architecture encompasses several key design principles:
- **Unified Local Gateway**: Exposes standard OpenAI, Anthropic, and Gemini compatible APIs locally, translating protocols dynamically for upstream providers [README.md:72-72]().
- **Multi-Client Support**: Seamlessly coordinates traffic from diverse agent tools [README.md:39-40]() into organized request logs and performance metrics [README.md:70-70]().
- **Desktop & Headless Modes**: Operates either as an Electron desktop shell (`packages/electron`) [package.json:22-22]() or a headless service via `@claude-code-router/core` and `@musistudio/claude-code-router` [packages/core/package.json:6-8](), [packages/cli/package.json:21-24]().

Sources: [README.md:39-72](), [package.json:22-25](), [packages/core/package.json:6-8]()

## System Context

The following diagram illustrates how CCR bridges the "Natural Language Space" (agent tool clients) to the "Code Entity Space" (internal gateway services, IPC channels, and SQLite persistence stores).

**Diagram: System Context and Data Flow**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        [ClaudeCodeCLI]
        [CodexCLI]
        [OpenCodeApp]
    end
    
    subgraph "CodeEntitySpace"
        subgraph "DesktopApp"
            Renderer["React UI packages/ui/"]
            MainProcess["Electron Main packages/electron/dist/main/main.js"]
            
            subgraph "GatewayServices"
                GatewayService["GatewayService packages/core/dist/main/server.js"]
                ProxyService["ProxyService"]
                ToolHub["ToolHub"]
            end
            
            subgraph "PersistenceStores"
                ConfigStore["AppConfig Store"]
                RequestLogStore["RequestLogStore"]
                ApiKeyStore["ApiKeyStore"]
            end
        end
    end
    
    subgraph "ExternalProviders"
        Anthropic["Anthropic API"]
        OpenAI["OpenAI API"]
        DeepSeek["DeepSeek API"]
    end
    
    [ClaudeCodeCLI] -->|"localhost:8080"| GatewayService
    [CodexCLI] -->|"localhost:8080"| GatewayService
    [OpenCodeApp] -->|"localhost:8080"| GatewayService
    
    GatewayService -->|"reads/writes"| ConfigStore
    GatewayService -->|"logs to"| RequestLogStore
    GatewayService -->|"authorizes"| ApiKeyStore
    
    GatewayService -->|"dispatches"| Anthropic
    GatewayService -->|"dispatches"| OpenAI
    GatewayService -->|"dispatches"| DeepSeek
    
    Renderer -->|"IPC_CHANNELS"| MainProcess
    MainProcess -->|"orchestrates"| GatewayService
    MainProcess -->|"controls"| ProxyService
```

Sources: [README.md:62-66](), [package.json:22-25](), [packages/core/package.json:6-8]()

## High-Level Architecture

CCR is organized into modular packages within a monorepo workspace [package.json:23-25](). The core gateway package handles HTTP routing, protocol normalization, and upstream dispatch, while the Electron and CLI packages manage user interfaces and process supervision.

**Diagram: Monorepo Package and Runtime Supervision**

```mermaid
graph LR
    subgraph "RuntimeShell"
        CLI["@musistudio/claude-code-router packages/cli/"]
        Electron["@claude-code-router/electron packages/electron/"]
    end

    subgraph "CoreAndUI"
        Core["@claude-code-router/core packages/core/"]
        UI["@claude-code-router/ui packages/ui/"]
    end

    CLI -->|"spawns"| Core
    Electron -->|"orchestrates"| Core
    Electron -->|"renders"| UI
    UI -->|"RPC/IPC"| Electron
```

| Package / Module | Role | Key Code Entities |
| :--- | :--- | :--- |
| **`@claude-code-router/core`** | Gateway server, protocol translation, routing rules, and storage. | `packages/core/` [packages/core/package.json:2-6]() |
| **`@musistudio/claude-code-router`** | CLI runner, background daemon, and management utilities. | `packages/cli/` [packages/cli/package.json:2-5]() |
| **`@claude-code-router/electron`** | Desktop window management, tray controller, and IPC bridge. | `packages/electron/` [packages/electron/package.json:2-6]() |
| **`@claude-code-router/ui`** | React management dashboard, widgets, logs, and settings panels. | `packages/ui/` [packages/ui/package.json:2-5]() |

Sources: [package.json:23-25](), [packages/core/package.json:2-6](), [packages/cli/package.json:2-5](), [packages/electron/package.json:2-6](), [packages/ui/package.json:2-5]()

## Reading Guide

To navigate the technical documentation and explore specific subsystems in depth, refer to the following child pages:

- **[System Architecture](#1.1)** — Covers the high-level architecture, including `@claude-code-router/core` gateway services, CLI runner, Electron shell, React UI, SQLite persistence, and how agent tools connect to the local gateway endpoint.
- **[Key Features](#1.2)** — Details multi-provider support, routing rules, agent profiles, Fusion models, ToolHub, proxy mode, bot/IM relay, tray integration, observability, and credential pools.
- **[Monorepo Structure](#1.3)** — Outlines the repository layout across `packages/core`, `packages/cli`, `packages/electron`, and `packages/ui`, along with build scripts, docs site, and test suites.

Sources: [README.md:57-72](), [package.json:23-25]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/contracts/ipc-channels.ts](packages/core/src/contracts/ipc-channels.ts)
- [packages/core/src/gateway/application/gateway-service.ts](packages/core/src/gateway/application/gateway-service.ts)
- [packages/core/src/gateway/core-runtime/supervisor.ts](packages/core/src/gateway/core-runtime/supervisor.ts)
- [packages/core/src/gateway/internal/shared.ts](packages/core/src/gateway/internal/shared.ts)
- [packages/core/src/gateway/request/pipeline.ts](packages/core/src/gateway/request/pipeline.ts)
- [packages/core/src/proxy/undici-proxy-agent.ts](packages/core/src/proxy/undici-proxy-agent.ts)
- [packages/core/src/web/management-server.ts](packages/core/src/web/management-server.ts)
- [packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs](packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs)
- [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs](packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/electron/src/main/ipc.ts](packages/electron/src/main/ipc.ts)
- [packages/electron/src/main/main-app.ts](packages/electron/src/main/main-app.ts)
- [packages/electron/src/main/preload.ts](packages/electron/src/main/preload.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/types/electron.d.ts](packages/ui/src/types/electron.d.ts)
- [packages/ui/src/web-client-bridge.ts](packages/ui/src/web-client-bridge.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document describes the high-level architecture of Claude Code Router (CCR), covering `@claude-code-router/core` gateway services, CLI runner, Electron shell, React UI, SQLite persistence, and how agent tools connect to the local gateway endpoint.

Sources: [README.md:35-45](), [package.json:22-28]()

## Overview and Monorepo Packaging

Claude Code Router (CCR) is structured as a TypeScript monorepo containing distinct packages that handle core gateway logic, CLI execution, Electron desktop desktop packaging, and the React management UI.

- `@claude-code-router/core`: Houses the HTTP gateway server, provider protocol adapters, routing rules engine, SQLite storage stores, and MCP integrations [packages/core/package.json:2-6]().
- `@musistudio/claude-code-router`: The CLI runner (`ccr` executable) used for headless deployments, background service lifecycles, and scripting [packages/cli/package.json:21-24]().
- `@claude-code-router/electron`: The Electron desktop shell managing system windows, tray menus, and IPC bridges [packages/electron/package.json:5-7]().
- `@claude-code-router/ui`: The React-based renderer and web management interface [packages/ui/package.json:5-6]().

Sources: [package.json:22-25](), [packages/core/package.json:1-12](), [packages/cli/package.json:21-24](), [packages/electron/package.json:5-7](), [packages/ui/package.json:1-6]()

## Process Model, CLI Runner, and Electron Shell

CCR operates via a multi-process architecture where the Electron Main Process (or CLI daemon) spawns and supervises backend gateway services while communicating asynchronously with the React Renderer.

Title: Process Model and Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace:ElectronShell"
        MainApp["MainApp[packages/electron/src/main/main-app.ts]"]
        Tray["TrayController[packages/electron/src/main/tray-controller.ts]"]
    end

    subgraph "NaturalLanguageSpace:BackendServices"
        GatewaySvc["GatewayService[packages/core/src/gateway/service.ts]"]
        Supervisor["Supervisor[packages/core/src/gateway/core-runtime/supervisor.ts]"]
    end

    subgraph "NaturalLanguageSpace:RendererUI"
        UI["ReactApp[packages/ui/src/App.tsx]"]
        Preload["PreloadBridge[packages/electron/src/main/preload.ts]"]
    end

    UI <-->|"IPC Bridge"| Preload
    Preload <-->|"ipcMain.handle"| MainApp
    MainApp -->|"Spawns"| Supervisor
    Supervisor -->|"Spawns Child Process"| GatewaySvc
    MainApp -->|"Controls"| Tray
```

The Electron shell initializes window containers through `windowsManager` and exposes native operations via `ipcMain.handle` bindings [packages/electron/src/main/ipc.ts:56-69](). 

Sources: [packages/electron/src/main/ipc.ts:1-69](), [packages/core/src/gateway/core-runtime/supervisor.ts:52-60]()

## SQLite Persistence Layer

CCR utilizes multiple isolated SQLite database files managed through native bindings (`better-sqlite3`) to handle configurations, request audit trails, and token telemetry.

Title: Persistence Layer and Code Entities
```mermaid
graph LR
    subgraph "NaturalLanguageSpace:StorageFiles"
        ConfigDB["config.sqlite[APP_CONFIG_DB_FILE]"]
        LogDB["request-logs.sqlite[REQUEST_LOGS_DB_FILE]"]
        UsageDB["usage.sqlite[USAGE_DB_FILE]"]
    end

    subgraph "CodeEntitySpace:PersistenceHandlers"
        LoadConfig["loadAppConfig()[packages/core/src/config/config.ts]"]
        RecordLog["recordGatewayRequestLog()[packages/core/src/observability/request-log-store.ts]"]
        RecordUsage["recordGatewayUsageCapture()[packages/core/src/usage/store.ts]"]
    end

    LoadConfig -.-> ConfigDB
    RecordLog -.-> LogDB
    RecordUsage -.-> UsageDB
```

- **`config.sqlite`**: Stores active application configuration (`AppConfig`), provider definitions, and rule sets, loaded via `loadAppConfig()` [packages/electron/src/main/ipc.ts:13-28]().
- **`request-logs.sqlite`**: Records structured HTTP payloads, route transitions, and upstream latencies via `recordGatewayRequestLog()` [packages/core/src/gateway/request/pipeline.ts:7-9]().
- **`usage.sqlite`**: Tracks model consumption and token attribution via `recordGatewayUsageCapture()` [packages/core/src/gateway/request/pipeline.ts:11]().

Sources: [packages/electron/src/main/ipc.ts:13-28](), [packages/core/src/gateway/request/pipeline.ts:7-11]()

## Core Runtime Supervisor and Gateway Services

The core gateway runs as a managed child process spawned by the `spawnGatewayProcess` supervisor utility. Configuration is transmitted securely over an advanced IPC channel.

- **`spawnGatewayProcess`**: Validates node runtimes, initializes environment variables, and launches the gateway bootstrap entry [packages/core/src/gateway/core-runtime/supervisor.ts:52-70]().
- **Config Handshake**: Transmits serialized runtime options with a managed timeout budget enforced by `monitorGatewayConfigAcceptance` [packages/core/src/gateway/core-runtime/supervisor.ts:75-115]().

Sources: [packages/core/src/gateway/core-runtime/supervisor.ts:52-115]()

## Request Routing Pipeline (`GatewayRequestPipeline`)

Incoming HTTP requests from coding agents hit the local gateway endpoint and are processed by the `GatewayRequestPipeline` class.

- **Phase Execution**: Handles header normalization, capability discovery, plugin routing hooks (`ClaudeCodeRouterPlugin`), and upstream protocol translation [packages/core/src/gateway/request/pipeline.ts:114-118]().
- **Execution & Failover**: Dispatches requests through `fetchUpstreamWithFallback` to handle provider retries, credential rotations, and error formatting [packages/core/src/gateway/request/pipeline.ts:48]().

Sources: [packages/core/src/gateway/request/pipeline.ts:1-118]()

## Agent Tool Connectivity

Coding agents connect to CCR by pointing their base URL configurations to the local gateway endpoint (defaulting to `http://localhost:8080`).

| Agent Tool | Integration Mechanism | Key Code Symbol / Handler |
| :--- | :--- | :--- |
| **Claude Code** | `ANTHROPIC_BASE_URL` environment override | `applyProfileConfig` [packages/electron/src/main/ipc.ts:43]() |
| **Codex** | CLI Middleware Runtime configuration | `findProfileForOpen` [packages/electron/src/main/ipc.ts:45]() |
| **Claude Desktop App** | Gateway Model Routes / CDP Injection | `syncClaudeAppGatewayConfig` [packages/electron/src/main/ipc.ts:11]() |

Sources: [packages/electron/src/main/ipc.ts:11-45]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/issue-reviews/2026-09-09.md](docs/issue-reviews/2026-09-09.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/gateway/features/hosted-web-search/discovery.ts](packages/core/src/gateway/features/hosted-web-search/discovery.ts)
- [packages/core/src/gateway/features/hosted-web-search/index.ts](packages/core/src/gateway/features/hosted-web-search/index.ts)
- [packages/core/src/gateway/features/hosted-web-search/request-transform.ts](packages/core/src/gateway/features/hosted-web-search/request-transform.ts)
- [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs](packages/core/test/integration/gateway/gateway-virtual-models.test.mjs)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page details the core functional features of Claude Code Router (CCR), outlining its multi-provider architecture, request routing pipeline, agent profiling, Fusion models, proxy mode, ToolHub MCP integration, bot/IM relay, observability subsystems, and credential pools.

---

## Multi-Provider Support

CCR provides a unified interface for connecting to diverse LLM providers. It abstracts the underlying API protocols, allowing agents to communicate with any supported model using a consistent local endpoint.

### Provider Configuration and Probing
The `GatewayProviderConfig` schema `[packages/core/src/contracts/app.ts:119-142]()` defines how providers are stored. The system supports both built-in presets (e.g., OpenAI, Anthropic, DeepSeek) and custom endpoints.

*   **Protocol Support**: CCR handles `anthropic_messages`, `openai_chat_completions`, `openai_responses`, and `gemini_generate_content` `[packages/core/src/contracts/app.ts:112-117]()`.
*   **Protocol Probing**: The UI utilizes `GatewayProviderProbeCandidate` `[packages/ui/src/pages/home/shared/types.ts:163]()` and `GatewayProviderProbeResult` `[packages/ui/src/pages/home/shared/types.ts:165]()` to automatically detect the supported protocol and model list for a given endpoint.
*   **Credential Management**: Supports multiple API keys per provider via `ProviderCredentialConfig`, which includes priority and weight-based rotation logic `[packages/core/src/contracts/app.ts:158-170]()`.

### Account Monitoring
CCR can monitor account balances and quotas via `ProviderAccountMeter` `[packages/ui/src/pages/home/shared/types.ts:183]()`.
*   **Connectors**: Data can be fetched via `standard` provider APIs, custom `http-json` mappings, `plugin` connectors, or `local-estimate` `[packages/core/src/contracts/app.ts:173]()`.
*   **Meters**: Tracks `balance`, `subscription`, `quota`, and time-windowed limits `[packages/core/src/contracts/app.ts:175]()`.

**Sources:** `[packages/core/src/contracts/app.ts:112-256]()`, `[packages/ui/src/pages/home/shared/types.ts:158-191]()`

---

## Routing Rules and Pipeline

The routing engine determines how an incoming request is handled based on its content, metadata, or origin.

### Router Rules
Rules are evaluated sequentially and are defined by `RouterRule` `[packages/core/src/config/config.ts:46]()`.
*   **Conditions**: Match requests using `RouterRuleCondition` `[packages/core/src/config/config.ts:47]()` with operators like `starts-with`, `contains-deep`, or `equals` `[packages/core/src/config/config.ts:48]`.
*   **Rewrites**: Modify the request body on the fly using `RouterRuleRewriteOperation` (e.g., `set`, `delete`, `array-append`) `[packages/core/src/config/config.ts:50]()`.

### Subagent and Workflow Routing
CCR uses a specialized tagging mechanism (`CCR-SUBAGENT-MODEL`) to enable fine-grained routing for nested agent calls.
*   **Injection**: CCR injects model lists into tool descriptions for agents.
*   **Extraction**: When a subagent is spawned, CCR extracts the tag from the system message to route the request to the specific requested model, a process reflected in the `RouterBuiltInAgentRuleId` `[packages/ui/src/pages/home/shared/types.ts:208]()`.

**Sources:** `[packages/core/src/config/config.ts:43-51]()`, `[packages/ui/src/pages/home/shared/types.ts:208-217]()`

---

## Agent Configuration (Profiles)

The `ProfileConfig` `[packages/core/src/contracts/app.ts:522-540]()` system allows CCR to manage the environment and launch parameters for specific AI agents like Claude Code, Codex, and ZCode.

| Feature | Implementation |
| :--- | :--- |
| **Isolation** | Uses unique `CLAUDE_CONFIG_DIR` `[packages/core/src/contracts/app.ts:566]()` or `.codex/config.toml` managed blocks `[packages/core/src/contracts/app.ts:597]()`. |
| **Launch Modes** | Supports both CLI (wrapper scripts) and App entry modes `[packages/ui/src/pages/home/shared/types.ts:193-196]()`. |
| **Effect Scopes** | Can be restricted to instances opened via CCR or set as the system default via `ProfileScope` `[packages/ui/src/pages/home/shared/types.ts:195]()`. |

**Sources:** `[packages/core/src/contracts/app.ts:522-600]()`, `[packages/ui/src/pages/home/shared/types.ts:192-196]()`

---

## Fusion Models and ToolHub

Fusion models are virtual models that combine a base LLM with additional capabilities like Vision, Web Search, or custom MCP tools.

*   **Vision**: Injects a `vision_understand` tool using the `BUILTIN_FUSION_VISION_TOOL_NAME` constant `[packages/core/src/contracts/app.ts:109]()`.
*   **Web Search**: Adds a `web_search` tool (`BUILTIN_FUSION_WEB_SEARCH_TOOL_NAME`) `[packages/core/src/contracts/app.ts:110]()` supported by various search providers `[packages/ui/src/pages/home/shared/types.ts:235]()`. As seen in `[packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-43]()`, `createHostedWebSearchProtocolContext` normalizes tool requests and query hints across model payloads.
*   **MCP Integration**: Allows attaching custom Model Context Protocol tools via `VirtualModelFusionCustomToolConfig` `[packages/ui/src/pages/home/shared/types.ts:232]()`.

**Sources:** `[packages/core/src/contracts/app.ts:108-110]()`, `[packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-43]()`, `[packages/ui/src/pages/home/shared/types.ts:230-237]()`

---

## Proxy Mode and Observability

CCR can act as a transparent proxy to capture and analyze traffic from agents that do not support custom base URLs.

### Network Capture
*   **MITM Interception**: Uses a local CA certificate to decrypt and log HTTPS traffic, tracked via `ProxyCertificateStatus` `[packages/ui/src/pages/home/shared/types.ts:198]()`.
*   **System Integration**: Automatically configures system proxy settings to route traffic through CCR.

### Observability Dashboard
*   **Request Logs**: Stores detailed request/response metadata (`RequestLogEntry`) in `request-logs.sqlite` `[packages/ui/src/pages/home/shared/types.ts:204]()`.
*   **Agent Analysis**: Provides execution traces, tool call timing, and session grouping via `AgentAnalysisSnapshot` `[packages/ui/src/pages/home/shared/types.ts:141]()`.
*   **Usage Stats**: Aggregates token usage and cost estimations in `usage.sqlite`, visualized through `UsageStatsSnapshot` `[packages/ui/src/pages/home/shared/types.ts:228]()`.

**Sources:** `[packages/core/src/contracts/app.ts:1-13]()`, `[packages/ui/src/pages/home/shared/types.ts:197-207]()`, `[packages/ui/src/pages/home/shared/types.ts:224-229]()`

---

## Bot and IM Relay

The Bot Gateway allows agent interactions to be relayed to Instant Messaging platforms.

*   **Supported Platforms**: Slack, Discord, Telegram, LINE, Feishu, DingTalk, and Weixin/iLink `[packages/core/src/config/config.ts:122-139]()`.
*   **Relay Modes**: Supports simple message forwarding and "Handoff" mode (relay after desktop idle) `[packages/core/src/config/config.ts:113-115]()`.
*   **Authentication**: Handles platform-specific auth including `bot_token`, `app_secret`, and `qr_login` `[packages/core/src/config/config.ts:142-162]()`.

**Sources:** `[packages/core/src/config/config.ts:106-193]()`, `[packages/ui/src/pages/home/shared/types.ts:155-157]()`

---

## System Tray and Share Cards

### System Tray
The tray interface provides real-time status widgets without opening the main window.
*   **Widgets**: Token flow, model share, account balance, and activity metrics `[packages/core/src/config/config.ts:56-57]()`.
*   **Customization**: Users can edit the tray layout via `TrayWidgetConfig` `[packages/core/src/contracts/app.ts:639]()`.

### Share Cards
CCR can generate visual summaries of AI usage for sharing.
*   **Implementation**: Uses `AppRenderHtmlPngRequest` `[packages/core/src/contracts/app.ts:53]()` to convert HTML/React components into shareable images via a background renderer.

**Sources:** `[packages/core/src/config/config.ts:52-59]()`, `[packages/core/src/contracts/app.ts:22-71]()`

---

## Architecture and Data Flow

The following sequence diagram bridges Natural Language Space to Code Entity Space, illustrating how an external request flows through `GatewayService` `[packages/core/src/gateway/service.ts]()` and core routing modules.

Title: "CCR Request Pipeline and Feature Execution Flow"
```mermaid
sequenceDiagram
    participant Agent as "AgentClient[Claude Code/Codex]"
    participant Gateway as "GatewayService[/v1/chat/completions]"
    participant SearchMod as "HostedWebSearchContext[createHostedWebSearchProtocolContext]"
    participant Router as "RouterPipeline[evaluateRouterRules]"
    participant Upstream as "UpstreamExecutor[dispatchUpstream]"

    Agent->>Gateway: "POST /v1/chat/completions"
    Gateway->>SearchMod: "createHostedWebSearchProtocolContext()"
    SearchMod-->>Gateway: "WebSearchProtocolContext"
    Gateway->>Router: "evaluateRouterRules(request)"
    Router-->>Gateway: "ResolvedRouteConfig"
    Gateway->>Upstream: "dispatchUpstream(mappedPayload)"
    Upstream-->>Gateway: "StreamResponse / JSON"
    Gateway-->>Agent: "Unified Response"
```

**Sources:** `[packages/core/src/gateway/service.ts]()`, `[packages/core/src/gateway/features/hosted-web-search/request-transform.ts]()`

---

Data Flow Overview:

Title: "CCR Feature Integration Data Flow"
```mermaid
graph TD
    subgraph "Agent Space"
        Agent["Claude Code / Codex"]
    end

    subgraph "CCR Main Process (src/main)"
        Gateway["GatewayService"]
        Router["Router Pipeline"]
        Store["SQLite Stores"]
    end

    subgraph "CCR Renderer (src/renderer)"
        UI["React Dashboard"]
        Tray["System Tray"]
    end

    subgraph "External"
        LLM["LLM Provider (OpenAI/Anthropic)"]
        Bot["IM Platform (Slack/Discord)"]
    end

    Agent -- "HTTP Request" --> Gateway
    Gateway -- "Check Rules" --> Router
    Router -- "Log Metadata" --> Store
    Router -- "Transform & Send" --> LLM
    LLM -- "Response" --> Router
    Router -- "Relay (Optional)" --> Bot
    Router -- "Final Response" --> Agent

    Store -- "Sync State" --> UI
    Store -- "Update Widgets" --> Tray
```

**Sources:** `[packages/core/src/config/config.ts:98-104]()`, `[packages/core/src/contracts/app.ts:1-13]()`, `[packages/ui/src/pages/home/shared/types.ts:59-62]()`

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [cdn/package.json](cdn/package.json)
- [docs/.gitignore](docs/.gitignore)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/public/favicon.svg](docs/public/favicon.svg)
- [docs/public/logo.png](docs/public/logo.png)
- [docs/tsconfig.json](docs/tsconfig.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [tsconfig.json](tsconfig.json)
- [tsconfig.node.json](tsconfig.node.json)

</details>



## Purpose and Scope

This document specifies the repository layout and directory organization of the Claude Code Router (CCR) monorepo. CCR is structured using npm workspaces [package.json:23-25]() to partition the codebase into distinct packages for headless gateway services, desktop shell integration, React UI management dashboards, command-line execution, documentation, and testing frameworks.

## Repository Layout Overview

The monorepo organizes its packages, infrastructure, and auxiliary directories according to the following layout:

| Directory | Role | Implementation Detail |
|-----------|------|-----------------------|
| `packages/core` | **Core Services** | Gateway logic, routing, provider management, and SQLite storage [packages/core/package.json:5](). |
| `packages/ui` | **React UI** | Management interface built with React, Tailwind CSS, and BaseUI [packages/ui/package.json:5](). |
| `packages/electron` | **Desktop Shell** | Electron main process, window management, and tray controller [packages/electron/package.json:5](). |
| `packages/cli` | **CLI Shell** | Node.js entry point for running the gateway without a GUI [packages/cli/package.json:21-23](). |
| `docs/` | **Documentation Site** | Astro-based static documentation site supporting multi-language content [docs/package.json:1-12](). |
| `cdn/` | **CDN Assets** | Distribution assets and scripts for provider deep-link integration buttons [package.json:23-25](). |
| `docker/` | **Containerization** | Dockerfiles, composition configs, and release automation scripts [package.json:39](), [package.json:55-60](). |
| `tests/` | **Test Suite** | End-to-end Playwright specs and system/docker verification smoke tests [package.json:67-70](). |

**Sources:** [package.json:23-25](), [packages/core/package.json:5](), [packages/ui/package.json:5](), [packages/electron/package.json:5](), [packages/cli/package.json:21-23](), [docs/package.json:1-12]()

## Code Entity Space Mapping

The following diagram associates the monorepo structural directories with their primary code entities and entry points.

```mermaid
graph TD
    subgraph "Execution Shells"
        cli["packages/cli/dist/main/cli.js"]
        electron["packages/electron/dist/main/main.js"]
    end

    subgraph "Core Packages"
        core["packages/core/dist/main/server.js"]
        ui["packages/ui"]
    end

    subgraph "Auxiliary Systems"
        docs["docs/ (Astro)"]
        docker["docker/"]
        tests["tests/e2e/"]
    end

    cli -->|"spawns"| core
    electron -->|"orchestrates"| core
    electron -->|"embeds"| ui
```

**Sources:** [package.json:23-25](), [packages/core/package.json:6-8](), [packages/cli/package.json:21-23](), [packages/electron/package.json:7](), [docs/package.json:1-12]()

## Core Packages Detail

### `packages/core`
The headless backbone containing gateway servers, upstream provider abstraction, route policy evaluation, and database persistence [packages/core/package.json:5](). It depends on libraries such as `better-sqlite3` for local transactional storage and `undici` for HTTP dispatch [packages/core/package.json:18-25]().

### `packages/ui`
The React management console providing the user interface views, such as the overview dashboard, network logs, and settings [packages/ui/package.json:5](). It is styled using Tailwind CSS and constructed with BaseUI components [packages/ui/package.json:12-27]().

### `packages/electron`
The Electron shell wrapper providing desktop integration [packages/electron/package.json:5](). It manages native window lifecycles, tray controllers, and IPC bridges connecting the Electron main process to core services and renderer windows.

### `packages/cli`
The command-line interface entry point [packages/cli/package.json:21-23](). It exposes the `ccr` binary to start background gateway instances, handle service lifecycles, and configure agent profiles directly from a terminal shell.

**Sources:** [packages/core/package.json:5-25](), [packages/ui/package.json:5-27](), [packages/electron/package.json:5-18](), [packages/cli/package.json:21-50]()

## Supporting Directories and Infrastructure

### Documentation and CDN (`docs/` & `cdn/`)
- **`docs/`**: Configured as an Astro application [docs/package.json:8-12]() that compiles multilingual markdown documentation and React components into a static site.
- **`cdn/`**: Houses standalone client scripts and badge assets intended for external web distribution and one-click provider import flows.

### Containerization (`docker/`)
- Provides container build assets, local gateway preparations, and multi-service composition setups [package.json:39](), [package.json:55-60](). The Docker integration allows running CCR in headless server environments.

### Testing Framework (`tests/`)
- Contains integration harnesses, system smoke tests, and Playwright end-to-end specifications [package.json:67-70](). It validates correct routing behavior, UI workflows, and containerized gateway responses.

**Sources:** [package.json:39](), [package.json:55-70](), [docs/package.json:1-12]()

## Build Pipeline Flow

The project leverages a custom build script workflow combined with `electron-builder` to compile and package artifacts across target operating systems.

```mermaid
graph LR
    subgraph "Workspaces"
        coreSrc["packages/core/src"]
        uiSrc["packages/ui/src"]
        electronSrc["packages/electron/src"]
    end

    subgraph "Compiler"
        buildScript["node build/build.mjs"]
    end

    subgraph "Output Distribution"
        distDir["dist/ and packages/*/dist"]
        eb["electron-builder"]
    end

    coreSrc --> buildScript
    uiSrc --> buildScript
    electronSrc --> buildScript
    buildScript --> distDir
    distDir --> eb
```

**Sources:** [package.json:32-45](), [packages/core/package.json:6-8](), [packages/electron/package.json:7]()

## Development Constraints and Tooling

To ensure runtime stability across Electron and Node.js environments, several constraints are enforced:
- **Node Engines**: The repository requires Node.js version `>=22` for all core workspace packages [package.json:26-28]().
- **Native Modules**: Native dependencies like `better-sqlite3` require specific compilation passes via `electron-rebuild` when targeting the Electron runtime [package.json:76]().
- **TypeScript References**: Project references are strictly maintained across package boundaries via composite configurations and workspace path mappings [tsconfig.json:1-33]().

**Sources:** [package.json:26-28](), [package.json:76](), [tsconfig.json:1-33]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/cli.ts](packages/cli/src/cli.ts)
- [packages/cli/test/integration/cli-help.test.mjs](packages/cli/test/integration/cli-help.test.mjs)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/profiles/launch-service.ts](packages/core/src/profiles/launch-service.ts)
- [packages/core/test/architecture/gateway-service-architecture.test.mjs](packages/core/test/architecture/gateway-service-architecture.test.mjs)
- [packages/core/test/unit/profiles/profile-gateway-probe.test.mjs](packages/core/test/unit/profiles/profile-gateway-probe.test.mjs)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Claude Code Router (CCR) is a local model gateway and control plane designed to route requests from AI coding agents—such as Claude Code, Codex, and ZCode—to your preferred LLM providers [README.md:35-40](). This page provides a high-level quick-start overview of installing CCR, configuring providers, launching the gateway, and connecting agents, while linking to detailed child pages for deeper configuration.

## Quick Start Workflow

To get up and running, follow these core steps:

1. **Installation**: Download the desktop application for macOS, Windows, or Linux, or install the npm CLI package [README.md:164-180]().
2. **Add a Provider**: Configure your first LLM provider using built-in presets or custom endpoints [README.md:72]().
3. **Start the Gateway**: Activate the local HTTP server to begin intercepting traffic [package.json:33-36]().
4. **Connect an Agent**: Configure an agent profile to route your coding tools through the CCR gateway endpoint [packages/cli/src/cli.ts:122-150]().

Title: CCR Desktop Initialization and Logic Mapping
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["User wants to route Claude Code"]
        Launch["First Launch of Desktop App"]
    end

    subgraph "Code Entity Space (Electron Main)"
        Main["main.ts / main-app.ts"]
        InitDB["loadAppConfig()"]
        Sqlite["config.sqlite"]
    end

    subgraph "Code Entity Space (Services)"
        Gateway["GatewayService"]
        ProviderStore["GatewayProviderConfig"]
        AgentStore["ProfileConfig"]
    end

    User --> Launch
    Launch --> Main
    Main --> InitDB
    InitDB -->|creates/reads| Sqlite
    Main --> Gateway
    Gateway -->|loads| ProviderStore
    Gateway -->|loads| AgentStore
```

Sources: [README.md:44-55](), [README.md:80-84]()

---

## 2.1. Installation

CCR is distributed as a standalone desktop application for macOS, Windows, and Linux, as well as an npm CLI package (`@musistudio/claude-code-router`) [package.json:2-3](). On first launch, it initializes a local configuration directory and SQLite database (`config.sqlite`) to store credentials, routing rules, and logs.

For detailed instructions on platform-specific installation, config directory paths, and legacy migration, see [Installation](#2.1).

Sources: [package.json:2-3](), [README.md:164-180]()

---

## 2.2. Adding Your First Provider

Before routing requests, you must add at least one upstream LLM provider. CCR includes presets for popular services like OpenAI, Anthropic, Gemini, and DeepSeek, as well as support for custom OpenAI-compatible endpoints [README.md:72]().

Title: Provider Configuration and Probing Bridge
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserIntent["User adds Anthropic provider preset"]
        TestConn["Verify model connectivity"]
    end

    subgraph "Code Entity Space"
        UI["Packages/ui ProvidersView"]
        IPC["Electron IPC main handlers"]
        Probe["probeProtocolSupport()"]
        Store["config.sqlite / api-keys.sqlite"]
    end

    UserIntent --> UI
    UI -->|invoke addProvider| IPC
    IPC --> Probe
    Probe -->|save valid schema| Store
    Store --> TestConn
```

For a walkthrough on using presets, running protocol probing, and saving configurations, see [Adding Your First Provider](#2.2).

Sources: [README.md:72](), [packages/cli/src/cli.ts:122-126]()

---

## 2.3. Starting the Gateway and Connecting an Agent

The **Gateway** is the core HTTP server component that listens for incoming agent requests [packages/core/package.json:5-9](). Once running, agent profiles can be configured via environment variables or settings injections to direct traffic through CCR [packages/cli/src/cli.ts:122-189]().

| Agent Tool | Configuration Method | Primary Override / Target |
| :--- | :--- | :--- |
| **Claude Code** | CLI Wrapper / Env Vars | `ANTHROPIC_BASE_URL` [README.md:80-85]() |
| **Codex** | `.codex/config.toml` | `endpoint` [README.md:89-94]() |
| **ZCode** | App Settings Injection | Local Gateway Port [README.md:133-138]() |

For details on starting the gateway, creating client API keys, and verifying traffic via request logs, see [Starting the Gateway and Connecting an Agent](#2.3).

Sources: [packages/core/package.json:5-9](), [packages/cli/src/cli.ts:122-189]()

---

## 2.4. CLI and Web Management UI

For headless or CLI-first environments, CCR provides the `ccr` command-line interface supporting commands like `ccr start`, `ccr ui`, `ccr stop`, `ccr serve`, and profile launches [packages/cli/src/cli.ts:74-115](). It manages background services, management token authentication, and the headless web management server.

For comprehensive CLI usage and management server options, see [CLI and Web Management UI](#2.4).

Sources: [packages/cli/src/cli.ts:74-115](), [packages/cli/test/integration/cli-help.test.mjs:25-35]()

---

## 2.5. Docker Deployment

CCR can be run headlessly inside Docker containers using the provided Dockerfiles, docker-compose configurations, and build scripts [package.json:39-60](). This enables containerized gateway setups and continuous integration workflows.

For details on container setup, volumes, and release workflows, see [Docker Deployment](#2.5).

Sources: [package.json:39-60]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/README_zh.md](packages/cli/README_zh.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/contracts/app.ts](packages/core/src/contracts/app.ts)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/pages/home/App.tsx](packages/ui/src/pages/home/App.tsx)
- [packages/ui/src/pages/home/components/providers.tsx](packages/ui/src/pages/home/components/providers.tsx)
- [packages/ui/src/pages/home/shared/i18n.tsx](packages/ui/src/pages/home/shared/i18n.tsx)
- [packages/ui/src/pages/home/shared/providers.ts](packages/ui/src/pages/home/shared/providers.ts)
- [packages/ui/src/pages/home/shared/types.ts](packages/ui/src/pages/home/shared/types.ts)
- [packages/ui/test/integration/providers.test.ts](packages/ui/test/integration/providers.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page documents how to download, install, and initialize Claude Code Router (CCR) Desktop on macOS, Windows, and Linux, or set up the npm CLI package and headless Docker deployments. It covers first-launch database initialization, configuration directories, and the migration path from legacy JSON configurations to modern SQLite-backed persistence.

## Purpose and Scope

CCR operates as a local model gateway and control plane, packaged either as an Electron desktop application (`@claude-code-router/electron`), a CLI utility (`@musistudio/claude-code-router`), or a core gateway module (`@claude-code-router/core`). The installation process provisions isolated persistence layers via `better-sqlite3`, bootstraps config directories, and handles runtime dependencies [package.json:23-28](), [packages/core/src/contracts/app.ts:1-15]().

Sources: [package.json:23-28](), [packages/core/src/contracts/app.ts:1-15]()

## Downloading CCR Desktop and CLI Packages

Official binaries are compiled and packaged using `electron-builder` workflows defined in the monorepo root [package.json:37-45](). 

| Platform | Target / Package | Distribution Notes |
| :--- | :--- | :--- |
| **macOS** | DMG / ZIP | Notarized for macOS via preflight checks [package.json:41-42]() |
| **Windows** | NSIS Installer (`.exe`) | x64 architecture with preflight validation [package.json:44-45]() |
| **Linux** | AppImage | Portable binary execution |
| **CLI / Node** | npm package (`@musistudio/claude-code-router`) | Requires Node.js `>=22` [package.json:27](), [packages/cli/package.json:2-3]() |

Sources: [package.json:27-45](), [packages/cli/package.json:2-3]()

## First-Launch Initialization and Directory Structure

Upon first launch, CCR establishes a designated configuration and data directory. The `AppInfo` contract exposes these file descriptors to the Electron main process and renderer [packages/core/src/contracts/app.ts:1-15]().

| File / Directory Property | Target File | Purpose |
| :--- | :--- | :--- |
| `configDbFile` | `config.sqlite` | Main configuration store (Providers, Rules, Profiles) [packages/core/src/contracts/app.ts:3]() |
| `configDir` | Directory Path | Root folder containing application configuration |
| `dataDir` | Directory Path | Root folder for persistent runtime assets |
| `requestLogsDbFile` | `request-logs.sqlite` | Historical request/response payload storage [packages/core/src/contracts/app.ts:8]() |
| `usageDbFile` | `usage.sqlite` | Aggregated token usage and cost tracking [packages/core/src/contracts/app.ts:12]() |

Sources: [packages/core/src/contracts/app.ts:1-15]()

## Data Migration from Legacy CLI Configurations

CCR includes built-in migration routines to transition users from legacy JSON files to the SQLite persistence layer [packages/core/src/config/config.ts:5-11]().

### Configuration Migration and Archival
The backend checks for legacy configuration files (`config.json`, `config.active.json`, or platform-specific variants) [packages/core/src/config/config.ts:5-12](). If detected, `archiveLegacyJsonConfigFiles` reads the legacy payload, normalizes schema structures, and imports them into `config.sqlite` via `replacePersistedAppConfig` before archiving the legacy files [packages/core/src/config/config.ts:5-11]().

### Environment Variable Interpolation
During legacy JSON parsing, environment variable substitutions (e.g., `${API_KEY}`) are evaluated. Modern SQLite-backed configuration loads raw persisted values to maintain deterministic state representation without runtime process-env leakage.

Sources: [packages/core/src/config/config.ts:1-11]()

## Implementation Detail: Startup Sequence and Persistence

The persistence layer relies on `better-sqlite3` [package.json:81](). During the Electron main process bootstrap, configuration stores are initialized synchronously to ensure IPC handlers have immediate access to providers and rules.

### Startup Sequence Diagram

```mermaid
sequenceDiagram
    participant OS as "OperatingSystem"
    participant Main as "main-app.ts"
    participant ConfigRepo as "config-repository.ts"
    participant SQLite as "better-sqlite3"
    participant UI as "App.tsx"

    OS->>Main: "Launch Application"
    Main->>ConfigRepo: "loadPersistedAppConfig()"
    ConfigRepo->>SQLite: "Open config.sqlite"
    alt "config.sqlite missing"
        ConfigRepo->>ConfigRepo: "archiveLegacyJsonConfigFiles()"
        ConfigRepo->>SQLite: "replacePersistedAppConfig()"
    else "config.sqlite exists"
        SQLite-->>ConfigRepo: "Return Raw Configuration"
    end
    ConfigRepo-->>Main: "Resolved AppConfig"
    Main->>UI: "Launch Renderer Window"
    UI->>Main: "IPC Request: Get Config"
    Main-->>UI: "Hydrate Renderer State"
```

Sources: [package.json:81](), [packages/core/src/config/config.ts:1-11](), [packages/core/src/config/config-repository.ts]()

### Data Flow: Code Entity Space to Persistence Layer

This diagram maps the core configuration TypeScript interfaces to their physical SQLite storage files.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        AC["AppConfig"]
        AKC["ApiKeyConfig"]
        RLE["RequestLogEntry"]
        US["UsageStatsSnapshot"]
    end

    subgraph "Persistence Layer"
        CSQ[("config.sqlite")]
        KSQ[("api-keys.sqlite")]
        RSQ[("request-logs.sqlite")]
        USQ[("usage.sqlite")]
    end

    AC -->|"loadPersistedAppConfig()"| CSQ
    AKC -->|"loadPersistedApiKeys()"| KSQ
    RLE -->|"RequestLogStore"| RSQ
    US -->|"UsageStore"| USQ

    subgraph "Legacy Fallback"
        LJSON["config.json"]
        LJSON -.->|"archiveLegacyJsonConfigFiles()"| CSQ
    end
```

Sources: [packages/core/src/contracts/app.ts:1-15](), [packages/core/src/config/config.ts:1-11]()

## Headless Docker Deployment

For containerized or server environments, CCR can be built and executed headlessly via Docker scripts defined in `package.json` [package.json:39-60]().

1. **Image Build**: Execute `npm run docker:build` to invoke `build/docker-image.mjs`.
2. **Compose Execution**: Use `npm run docker:compose:up` to provision container bindings, mounting the `ccr-data` volume to `/data` [package.json:58-60]().
3. **Gateway Exposure**: The container exposes port `3458` mapped to internal gateway/UI services [package.json:60]().

Sources: [package.json:39-60]()

## Troubleshooting

* **Native Module Mismatch**: If `better-sqlite3` fails to load with ABI version mismatches, execute `npm run rebuild:sqlite3` to recompile native bindings for the current Electron or Node runtime version [package.json:76]().
* **Database Lock Conflicts**: `better-sqlite3` requires exclusive write locks. Ensure no background `ccr` CLI or orphan Electron processes are running against the target data directory.
* **Migration Failure**: If legacy migration fails due to corrupted JSON syntax, manually inspect the legacy config file or move it out of the config directory to allow clean initialization of `config.sqlite`.

Sources: [package.json:76](), [packages/core/src/config/config.ts:1-11]()

---

# Page: Adding Your First Provider

# Adding Your First Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/contracts/app.ts](packages/core/src/contracts/app.ts)
- [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts](packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts)
- [packages/core/src/providers/account-service.ts](packages/core/src/providers/account-service.ts)
- [packages/core/src/providers/presets/index.ts](packages/core/src/providers/presets/index.ts)
- [packages/core/src/providers/presets/infistar-ai/index.ts](packages/core/src/providers/presets/infistar-ai/index.ts)
- [packages/core/src/providers/presets/opencode-go/index.ts](packages/core/src/providers/presets/opencode-go/index.ts)
- [packages/core/src/providers/probe.ts](packages/core/src/providers/probe.ts)
- [packages/core/test/unit/providers/opencode-go-usage.test.mjs](packages/core/test/unit/providers/opencode-go-usage.test.mjs)
- [packages/core/test/unit/providers/opencode-session.test.mjs](packages/core/test/unit/providers/opencode-session.test.mjs)
- [packages/core/test/unit/providers/provider-account-service.test.mjs](packages/core/test/unit/providers/provider-account-service.test.mjs)
- [packages/core/test/unit/providers/provider-preset-utils.test.mjs](packages/core/test/unit/providers/provider-preset-utils.test.mjs)
- [packages/core/test/unit/providers/provider-probe.test.mjs](packages/core/test/unit/providers/provider-probe.test.mjs)
- [packages/ui/src/pages/home/App.tsx](packages/ui/src/pages/home/App.tsx)
- [packages/ui/src/pages/home/components/providers.tsx](packages/ui/src/pages/home/components/providers.tsx)
- [packages/ui/src/pages/home/shared/i18n.tsx](packages/ui/src/pages/home/shared/i18n.tsx)
- [packages/ui/src/pages/home/shared/options.ts](packages/ui/src/pages/home/shared/options.ts)
- [packages/ui/src/pages/home/shared/providers.ts](packages/ui/src/pages/home/shared/providers.ts)
- [packages/ui/src/pages/home/shared/types.ts](packages/ui/src/pages/home/shared/types.ts)
- [packages/ui/test/integration/providers.test.ts](packages/ui/test/integration/providers.test.ts)

</details>



This page details the technical implementation of the provider configuration, protocol probing, and connectivity verification workflow in Claude Code Router (CCR). It covers how users add upstream providers via built-in presets or custom endpoints, how CCR probes endpoints to discover supported capabilities, and how configurations are persisted into the local store.

---

## Provider Configuration Workflow

The addition of an upstream provider is driven by the `ProvidersView` component (`[packages/ui/src/pages/home/components/providers.tsx:31-39]()`) and its corresponding dialogs. Users may select from a curated list of provider presets or specify a custom base URL and API key.

### Technical Data Flow

```mermaid
sequenceDiagram
    participant U as "User (React UI)"
    participant P as "ProvidersView [packages/ui/src/pages/home/components/providers.tsx]"
    participant M as "Prober [packages/core/src/providers/probe.ts]"
    participant S as "System Proxy [packages/core/src/proxy/system-proxy-fetch.ts]"

    U->>P: "Click Add Provider"
    P->>P: "Initialize AddProviderDraft"
    U->>P: "Select Preset or Enter URL/API Key"
    P->>M: "probeGatewayProvider(request)"
    M->>S: "fetchWithSystemProxy(endpoint)"
    S-->>M: "HTTP Response / Models"
    M-->>P: "GatewayProviderProbeResult"
    P->>P: "Update Selected Protocols & Models"
    U->>P: "Save Configuration"
    P->>P: "Persist via AppConfig State"
```

Sources: [packages/ui/src/pages/home/components/providers.tsx:31-39](), [packages/core/src/providers/probe.ts:116-150](), [packages/core/src/contracts/app.ts:160-187]()

---

## 1. Using Built-in Presets and Custom Endpoints

CCR maintains a registry of provider presets under the provider modules (`[packages/core/src/providers/presets/index.ts]()`), which define default endpoints, supported capabilities, and safety metadata.

### Preset Selection and Draft State
When a preset is chosen, the UI initializes a `AddProviderDraft` (`[packages/ui/src/pages/home/shared/types.ts:90-137]()`). This draft tracks:
- **`baseUrl`**: The upstream API entrypoint (`[packages/core/src/contracts/app.ts:162]()`).
- **`protocol`**: The active protocol transport type (`[packages/core/src/contracts/app.ts:186]()`).
- **`selectedProtocols`**: The list of protocols verified or enabled for the provider (`[packages/ui/src/pages/home/shared/types.ts:117]()`).

| Component / Entity | File & Reference Role |
|--------------------|----------------------|
| `GatewayProviderConfig` | Defines schema for persisted providers (`[packages/core/src/contracts/app.ts:160-187]()`) |
| `AddProviderDraft` | Temporary UI state during configuration (`[packages/ui/src/pages/home/shared/types.ts:90-137]()`) |
| `customProviderPresetId` | Identifier assigned when configuring arbitrary custom endpoints (`[packages/ui/src/pages/home/shared/providers.ts]()`) |

Sources: [packages/core/src/contracts/app.ts:160-187](), [packages/ui/src/pages/home/shared/types.ts:90-137](), [packages/ui/src/pages/home/shared/providers.ts:1-64]()

---

## 2. Protocol Probing and Capability Discovery

Before finalizing a provider configuration, CCR executes protocol probing to automatically discover supported endpoints, models, and capabilities. This is coordinated by `probeGatewayProvider` and `probeGatewayProviderCandidates` (`[packages/core/src/providers/probe.ts:116-183]`).

### Probing Execution Pipeline
The prober evaluates candidate protocols (`openai_responses`, `openai_chat_completions`, `anthropic_messages`, `gemini_generate_content`, `gemini_interactions`, etc.) against the target base URL.

```mermaid
graph TD
    A["probeGatewayProviderCandidates()"] --> B["Check probeCache"]
    B -- "Cache Miss" --> C["resolveGatewayProviderProbe()"]
    C --> D["Probe Model List Endpoint"]
    D --> E["Probe Protocol Support via fetchWithSystemProxy()"]
    E --> F["Parse Capabilities & Metadata"]
    F --> G["Return GatewayProviderProbeResult"]
```

- **System Proxy Integration**: Requests route through `fetchWithSystemProxy` to honor corporate or local proxy environments (`[packages/core/src/providers/probe.ts:20]`).
- **Caching**: Results are cached with specific TTLs to prevent redundant upstream checks during rapid UI edits (`[packages/core/src/providers/probe.ts:95-98]`).

Sources: [packages/core/src/providers/probe.ts:116-183](), [packages/core/src/providers/probe.ts:20-21]()

---

## 3. Model Connectivity Verification

Once protocols and models are loaded, operators can verify end-to-end model connectivity via `checkGatewayProviderConnectivity` (`[packages/core/src/providers/probe.ts:185-212]()`).

- **Connectivity Report**: Returns a `ProviderConnectivityCheckReport` detailing success state, latency, and error diagnostics per model (`[packages/core/src/contracts/app.ts]` types).
- **Credential Validation**: Validates that provided API keys or credential pools successfully authenticate against the target endpoints without throwing 401/403 errors.

Sources: [packages/core/src/providers/probe.ts:185-212](), [packages/core/src/contracts/app.ts:1-25]()

---

## 4. Provider Deep Link Import

CCR supports the `ccr://` deep link protocol for one-click provider imports (`[packages/ui/src/pages/home/shared/providers.ts]` and related modules). 

- **Payload Parsing**: Deep links transmit base64-encoded or query-parameterized `ProviderDeepLinkRequest` objects (`[packages/ui/src/pages/home/shared/types.ts:160]()`).
- **Security Check**: Incoming deep links are inspected for safe API key patterns using `providerApiKeySafetyIssue` before being populated into the `AddProviderDialog` (`[packages/core/src/config/config.ts:19]()`).

Sources: [packages/core/src/config/config.ts:19](), [packages/ui/src/pages/home/shared/types.ts:160]()

---

## 5. Saving Configuration

Upon successful verification, the configuration is committed to the application state and persisted to the SQLite configuration store (`[packages/core/src/config/config.ts]` and `[packages/core/src/config/config-repository.ts]`).

- **Persistence Action**: The provider list is updated within `AppConfig` and saved via `replacePersistedAppConfig` (`[packages/core/src/config/config.ts:9-11]()`).
- **Runtime Reloading**: The running core gateway instance detects configuration changes, updating its internal routing tables and upstream provider mappings without requiring a full application restart.

Sources: [packages/core/src/config/config.ts:1-11]()

---

# Page: Starting the Gateway and Connecting an Agent

# Starting the Gateway and Connecting an Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/profiles.md](docs/src/content/docs/en/configuration/profiles.md)
- [packages/core/src/gateway/auth/api-key-authorizer.ts](packages/core/src/gateway/auth/api-key-authorizer.ts)
- [packages/core/src/gateway/service.ts](packages/core/src/gateway/service.ts)
- [packages/core/src/profiles/launch-core.ts](packages/core/src/profiles/launch-core.ts)
- [packages/core/test/unit/gateway/api-key-authorizer.test.mjs](packages/core/test/unit/gateway/api-key-authorizer.test.mjs)
- [packages/core/test/unit/profiles/profile-launch-core.test.mjs](packages/core/test/unit/profiles/profile-launch-core.test.mjs)
- [packages/ui/src/pages/home/components/profiles.tsx](packages/ui/src/pages/home/components/profiles.tsx)
- [packages/ui/src/pages/home/shared/profiles.ts](packages/ui/src/pages/home/shared/profiles.ts)
- [packages/ui/test/component/profiles.test.tsx](packages/ui/test/component/profiles.test.tsx)

</details>



This page details the technical process of starting the Claude Code Router (CCR) gateway service, creating and authorizing client API keys, configuring agent profiles via the control plane UI, and verifying traffic flow through request logs and telemetry stores.

---

## Purpose and Scope

The gateway setup procedure bridges local development tools to upstream LLM providers through a unified HTTP proxy. This section covers:
- Initializing the local HTTP server and core supervisor via `gatewayService` [packages/core/src/gateway/service.ts:7]().
- Client API key creation, caching, and token validation via `authorize` [packages/core/src/gateway/auth/api-key-authorizer.ts:20-51]().
- Defining and launching agent profiles using `buildProfileLaunchPlan` [packages/core/src/profiles/launch-core.ts:104-133]() and `ProfileView` [packages/ui/src/pages/home/components/profiles.tsx:53]().
- Tracking request metadata and payloads through the logging subsystem.

Sources: [packages/core/src/gateway/service.ts:3-7](), [packages/core/src/gateway/auth/api-key-authorizer.ts:20-51](), [packages/core/src/profiles/launch-core.ts:104-133](), [packages/ui/src/pages/home/components/profiles.tsx:53-79]()

---

## 1. Starting the Gateway Service

The gateway operates as a persistent HTTP/HTTPS server managed by the core supervisor. It loads configuration, binds to the configured host and port, and registers routing middleware.

### Gateway Startup Architecture

```mermaid
flowchart TD
    UI["User Action / CLI Start"] -->|IPC / HTTP| GatewayFacade["gatewayService (@ccr/core/gateway/application/gateway-service)"]
    GatewayFacade -->|Load Config| ConfigRepo["loadAppConfig()"]
    ConfigRepo -->|Compile Rules| Compiler["config-compiler.ts"]
    Compiler -->|Spawn Process / Listen| HttpServer["http.Server (node:http)"]
    HttpServer -->|Authorize| Authorizer["authorize() [api-key-authorizer.ts]"]
    Authorizer -->|Route Pipeline| Pipeline["GatewayRequestPipeline"]
```

*Diagram: Bridging the gateway initialization flow from control plane commands down to `gatewayService` and `authorize`.*

Sources: [packages/core/src/gateway/service.ts:3-7](), [packages/core/src/gateway/auth/api-key-authorizer.ts:20-51]()

---

## 2. Client API Key Generation and Authorization

Every request entering the gateway must present a valid client API key. The gateway uses `authorize()` to inspect incoming headers and query parameters [packages/core/src/gateway/auth/api-key-authorizer.ts:20-51]().

### Token Resolution and Verification
The authorizer extracts keys from multiple carrier headers (such as `Authorization: Bearer`, `x-api-key`, `x-goog-api-key`, and `x-codex-access-token`) or fallback query parameters [packages/core/src/gateway/auth/api-key-authorizer.ts:35](). 

```typescript
// Conceptual authorization flow in api-key-authorizer.ts
let apiKeys = await configuredApiKeys(config);
const token = readAuthToken(request.headers) || readRemoteControlQueryAuthToken(request);
let apiKey = token ? findApiKeyByToken(apiKeys, token) : undefined;
```

If the token is valid and active, authorization returns an `ApiKeyAuthorizationResult` with `ok: true` [packages/core/src/gateway/auth/api-key-authorizer.ts:46](). Otherwise, it responds with HTTP `401` or `403` [packages/core/src/gateway/auth/api-key-authorizer.ts:27-49](). Constant-time comparison via `timingSafeEqual` prevents side-channel attacks during key matching [packages/core/src/gateway/auth/api-key-authorizer.ts:1]() [packages/core/test/unit/gateway/api-key-authorizer.test.mjs:151-157]().

Sources: [packages/core/src/gateway/auth/api-key-authorizer.ts:20-51](), [packages/core/src/gateway/auth/api-key-authorizer.ts:164-182](), [packages/core/test/unit/gateway/api-key-authorizer.test.mjs:151-157]()

---

## 3. Configuring an Agent Profile

Agent profiles define how external coding agents (Claude Code, Codex, OpenCode, etc.) discover models and interact with the gateway. Profiles are managed in the UI via `ProfileView` [packages/ui/src/pages/home/components/profiles.tsx:53]() and resolved programmatically via `findProfileForOpen` [packages/core/src/profiles/launch-core.ts:23-49]().

### Profile Launch Planning

```mermaid
flowchart TD
    ProfileUI["ProfileView [profiles.tsx]"] -->|Select Profile| FindProfile["findProfileForOpen() [launch-core.ts]"]
    FindProfile -->|Build Plan| LaunchPlan["buildProfileLaunchPlan() [launch-core.ts]"]
    LaunchPlan -->|Environment Injection| EnvSetup["ANTHROPIC_BASE_URL / CCR_PROFILE_SURFACE"]
    EnvSetup -->|Spawn Subprocess| AgentCLI["Coding Agent CLI / App Process"]
```

*Diagram: Mapping UI profile selection in `ProfileView` to the core launcher functions `findProfileForOpen` and `buildProfileLaunchPlan`.*

When a profile is launched, `buildProfileLaunchPlan` configures execution parameters, environment variables (such as base URL overrides), and wrapper paths for the target agent [packages/core/src/profiles/launch-core.ts:104-133]().

Sources: [packages/core/src/profiles/launch-core.ts:23-133](), [packages/ui/src/pages/home/components/profiles.tsx:53-79]()

---

## 4. Verifying Traffic via Request Logs

Once the gateway is active and an agent profile sends requests, traffic can be monitored and validated through the telemetry layer.

### Request Tracking
Each proxied interaction is captured, recording metrics such as:
- **Request Model**: The model requested by the agent client.
- **Resolved Model**: The upstream model selected by routing rules.
- **Provider**: The downstream provider handling the execution.
- **Status & Tokens**: HTTP response code and token consumption counts.

Raw transmission bodies can be spooled for inspection, providing deep visibility into prompt structures and protocol translations.

Sources: [packages/core/src/gateway/service.ts:18]()

---

# Page: CLI and Web Management UI

# CLI and Web Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/cli.ts](packages/cli/src/cli.ts)
- [packages/cli/test/integration/cli-help.test.mjs](packages/cli/test/integration/cli-help.test.mjs)
- [packages/core/src/contracts/ipc-channels.ts](packages/core/src/contracts/ipc-channels.ts)
- [packages/core/src/gateway/existing-gateway-probe.ts](packages/core/src/gateway/existing-gateway-probe.ts)
- [packages/core/src/profiles/launch-service.ts](packages/core/src/profiles/launch-service.ts)
- [packages/core/src/web/management-server.ts](packages/core/src/web/management-server.ts)
- [packages/core/test/architecture/gateway-service-architecture.test.mjs](packages/core/test/architecture/gateway-service-architecture.test.mjs)
- [packages/core/test/unit/profiles/profile-gateway-probe.test.mjs](packages/core/test/unit/profiles/profile-gateway-probe.test.mjs)
- [packages/core/test/unit/web/web-management-server.test.mjs](packages/core/test/unit/web/web-management-server.test.mjs)
- [packages/electron/src/main/ipc.ts](packages/electron/src/main/ipc.ts)
- [packages/electron/src/main/main-app.ts](packages/electron/src/main/main-app.ts)
- [packages/electron/src/main/preload.ts](packages/electron/src/main/preload.ts)
- [packages/ui/src/types/electron.d.ts](packages/ui/src/types/electron.d.ts)
- [packages/ui/src/web-client-bridge.ts](packages/ui/src/web-client-bridge.ts)

</details>



## Purpose and Scope
This section details the implementation of the `ccr` command-line interface (`packages/cli/src/cli.ts`) and the headless web management server (`packages/core/src/web/management-server.ts`). It covers how the CLI handles command routing (`start`, `ui`, `stop`, `serve`/`web`, and direct profile execution), manages background service lifecycles via lock files and state serialization (`service.json`), enforces security through management tokens (`x-ccr-web-auth`), and bridges web UI clients using `packages/ui/src/web-client-bridge.ts`.

---

## 1. The `ccr` CLI Runner and Command Architecture

The CLI executable (`packages/cli/src/cli.ts`) serves as both an interactive profile launcher and a headless daemon controller. When invoked, `main()` parses arguments using a custom CLI parser to dispatch commands into distinct operational paths.

```mermaid
graph TD
  A["Process EntryPoint cli.ts"] --> B["parseArgs()"]
  B --> C{"Command Type"}
  C -->| "start" | D["startService()"]
  C -->| "ui" | E["openManagementUi()"]
  C -->| "stop" | F["stopService()"]
  C -->| "web / serve" | G["runWebServer()"]
  C -->| "<profile-ref>" | H["Load AppConfig & Launch Profile"]
```
*Figure 2.4.1: CLI Command Routing Flow*

Sources: `packages/cli/src/cli.ts:74-120`

The CLI supports the following primary command classes:
*   `ccr start`: Initializes or connects to the background service daemon.
*   `ccr ui`: Starts the web management server and opens the default system browser to the management console.
*   `ccr stop`: Terminates a running background service instance by reading state pointers.
*   `ccr serve` / `ccr web`: Launches the headless web management server with configurable host, port, and gateway integration options.
*   `ccr <profile-name-or-id>`: Resolves a configured coding agent profile, verifies model availability via `assertAvailableGatewayModels`, and spawns the agent process with injected environment variables.

Sources: `packages/cli/src/cli.ts:30-48`, `packages/cli/src/cli.ts:76-152`

---

## 2. Background Service Lifecycle and Service State

When running in daemon or background mode, the CLI maintains a state file (`service.json`) inside the configuration directory (`CONFIGDIR`). This file tracks the background process ID, active service token, listener URL, and runtime flags.

```mermaid
classDiagram
  class ServiceState {
    +string host
    +number pid
    +boolean profileManaged
    +string serviceToken
    +string startedAt
    +boolean startGateway
    +string url
  }
  class CliOptions {
    +string command
    +boolean daemon
    +boolean startGateway
    +number port
    +string host
  }
  CliOptions --> ServiceState : "Spawns and writes"
```
*Figure 2.4.2: Service State Architecture*

Sources: `packages/cli/src/cli.ts:50-60`

The lifecycle operations adhere to strict timeouts:
*   `serviceRpcTimeoutMs` (2,000ms): Maximum wait time for synchronous RPC health probes.
*   `serviceStartTimeoutMs` (30,000ms): Timeout allocated for binding ports and verifying gateway readiness.
*   `serviceStopTimeoutMs` (10,000ms): Grace period for clean background process shutdown.

Sources: `packages/cli/src/cli.ts:63-66`

---

## 3. Headless Web Management Server and Authentication

The core management server is implemented in `packages/core/src/web/management-server.ts`. It exports `startWebManagementServer()`, which initializes an HTTP server capable of rendering the static UI assets (`packages/ui`) and processing internal JSON-RPC calls.

```mermaid
sequenceDiagram
  participant Browser as Browser Client
  participant Server as WebManagementServer (management-server.ts)
  participant RPC as JSON-RPC Dispatcher (/api/ccr/rpc)
  
  Browser->>Server: HTTP POST /api/ccr/rpc (x-ccr-web-auth token)
  Server->>Server: Verify timingSafeEqual(authToken)
  alt Token Invalid / Missing
    Server-->>Browser: HTTP 401 Unauthorized
  else Token Valid
    Server->>RPC: Execute method (e.g. getAppInfo, saveConfig)
    RPC-->>Server: Return Result Payload
    Server-->>Browser: HTTP 200 OK (JSON response)
  end
```
*Figure 2.4.3: Web Management Server Request Flow*

Sources: `packages/core/src/web/management-server.ts:134-153`

### Security and Token Authentication
Access to the web management server is restricted via an authentication token generated randomly via `randomBytes(32).toString("base64url")` if not provided explicitly in `WebManagementServerOptions` or via the `CCR_WEB_AUTH_TOKEN` environment variable. Clients must supply this token using either:
1.  The HTTP header `x-ccr-web-auth`
2.  The query parameter `ccr_web_token` on initial load (which is automatically stripped and saved to session storage).

Sources: `packages/core/src/web/management-server.ts:95-137`, `packages/core/src/web/management-server.ts:126-127`

---

## 4. Web Client Bridge (`web-client-bridge.ts`)

In desktop application builds, renderer windows communicate with the Electron main process via `window.ccr` exposed through the preload script (`packages/electron/src/main/preload.ts`). For headless web deployments, `packages/ui/src/web-client-bridge.ts` registers an equivalent `window.ccr` API interface that translates local invocations into HTTP POST requests targeting `/api/ccr/rpc`.

```typescript
// Conceptual bridge pattern translating IPC-like calls to JSON-RPC over HTTP
async function rpc(method: string, args: unknown[] = []): Promise<unknown> {
  const response = await fetch(rpcEndpoint, {
    body: JSON.stringify({ args: trimTrailingUndefined(args), method }),
    headers: {
      "content-type": "application/json",
      ...(webAuthToken ? { [webAuthHeader]: webAuthToken } : {})
    },
    method: "POST"
  });
  // ...
}
```

The bridge extracts authentication tokens from the URL query string (`ccr_web_token`), stores them in `window.sessionStorage`, and automatically appends the `x-ccr-web-auth` header to all outgoing RPC payloads. If the service is unreachable, it surfaces structured error messages guiding the user to ensure the daemon or `ccr ui` runner is active.

Sources: `packages/ui/src/web-client-bridge.ts:1-45`

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [Dockerfile](Dockerfile)
- [build/docker-build.mjs](build/docker-build.mjs)
- [docker-compose.yml](docker-compose.yml)
- [docker/README.md](docker/README.md)
- [docs/src/content/docs/en/guides/docker.md](docs/src/content/docs/en/guides/docker.md)
- [docs/src/content/docs/zh/guides/docker.md](docs/src/content/docs/zh/guides/docker.md)

</details>



## Purpose and Scope
This section details the headless Docker deployment architecture for Claude Code Router (CCR). The Docker image packages CCR Core, the built management UI, PM2 process supervision, and Nginx into a single container designed for persistent server environments [docker/README.md:5](). 

The Docker deployment is strictly scoped for headless operation. It intentionally excludes desktop-specific integrations such as the Electron shell, system tray controls, desktop app launching (e.g., Claude Desktop, Codex), automatic updates, and native window bindings [docs/src/content/docs/en/guides/docker.md:10-15]().

Sources: `docker/README.md:1-8`, `docs/src/content/docs/en/guides/docker.md:8-17`

---

## Container Architecture and Port Topology
Nginx acts as the sole public container entrypoint on port `8080` (mapped to host port `3458` by default) [docker-compose.yml:7-9](). It multiplexes static assets for the management UI, authenticated management RPC calls, health probes, and upstream model/MCP proxy requests [docker/README.md:12-28]().

```mermaid
graph TD
    subgraph Host["Host Machine"]
        HostPort["Host Port :3458"]
    end

    subgraph Container["Docker Container"]
        Nginx["Nginx Server [Dockerfile:43]"]
        StaticUI["Static Management UI [Dockerfile:64]"]
        RPC["Management RPC :3459 [Dockerfile:33]"]
        Gateway["Core Gateway :3456 [Dockerfile:36]"]

        HostPort -->|"HTTP/HTTPS"| Nginx
        Nginx -->|"/"| StaticUI
        Nginx -->|"/api/ccr/rpc"| RPC
        Nginx -->|"/v1/*, /messages, /mcp/*"| Gateway
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Docker Container Traffic Flow bridging host ports to internal Nginx routing boundaries and PM2-managed services.*

Sources: `docker-compose.yml:1-12`, `Dockerfile:30-38`, `docker/README.md:12-28`

---

## Dockerfile and Multi-Stage Build Pipeline
The `Dockerfile` employs a multi-stage build strategy using Debian-slim Node.js images to minimize the final container footprint and strip out unused build tools and runtimes [Dockerfile:1-77]().

```mermaid
graph TD
    subgraph BuildStages["Dockerfile Build Pipeline"]
        BaseNode["node:22-bookworm-slim [Dockerfile:1]"] --> BuildStage["build Stage [Dockerfile:4]"]
        BaseNode --> ProdDeps["production-deps Stage [Dockerfile:20]"]
        
        BuildStage -->|"npm run build:docker [Dockerfile:18]"| CoreDist["packages/core/dist [Dockerfile:63]"]
        BuildStage -->|"packages/ui build"| UiDist["packages/ui/dist/renderer [Dockerfile:64]"]
        
        ProdDeps -->|"npm ci --omit=dev [Dockerfile:26]"| NodeModules["Optimized node_modules [Dockerfile:61]"]
        
        RuntimeBase["RUNTIME_NODE_IMAGE [Dockerfile:2]"] --> FinalRuntime["runtime Stage [Dockerfile:29]"]
        CoreDist --> FinalRuntime
        UiDist --> FinalRuntime
        NodeModules --> FinalRuntime
        
        Entry["ccr-docker-entrypoint [Dockerfile:65]"] --> FinalRuntime
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Multi-stage build process separating compiler tools from the production runtime image.*

The build process executes `build/docker-build.mjs` to bundle the core server, renderer apps, and web client bridges via esbuild [build/docker-build.mjs:1-37](). The runtime stage installs `nginx`, `ca-certificates`, and `libstdc++6`, while purging unneeded binaries (`npm`, `npx`, `corepack`, `yarn`) to harden the security posture [Dockerfile:42-57].

Sources: `Dockerfile:1-78`, `build/docker-build.mjs:1-37`

---

## Docker Compose and Runtime Configuration
The default `docker-compose.yml` mounts a persistent named volume `ccr-data` to `/data` inside the container [docker-compose.yml:10-15](). This directory preserves the SQLite configuration store, client API keys, request logs, usage metrics, and SSL certificates [docker/README.md:139-152]().

| Environment Variable | Default Value | Description |
| :--- | :--- | :--- |
| `CCR_WEB_AUTH_TOKEN` | *Random per boot* | Protects the management RPC interface. Should be pinned for persistent deployments [docs/src/content/docs/en/guides/docker.md:211](). |
| `CCR_PUBLIC_BASE_URL` | `http://127.0.0.1:3458` | Full external URL used by the router endpoint [docs/src/content/docs/en/guides/docker.md:212](). |
| `CCR_DATA_DIR` | `/data` | Persistent storage root and process `HOME` directory [docs/src/content/docs/en/guides/docker.md:215](). |
| `CCR_NGINX_PORT` | `8080` | Internal Nginx listening port inside the container [docs/src/content/docs/en/guides/docker.md:216](). |

Sources: `docker-compose.yml:1-16`, `docker/README.md:83-108`, `docs/src/content/docs/en/guides/docker.md:205-224`

---

## Docker Release Workflow
Automated container publications are managed via the GitHub Actions workflow `.github/workflows/docker-release.yml` [ .github/workflows/docker-release.yml:1-85](). It validates the input version against `package.json`, provisions QEMU and Docker Buildx, and publishes multi-architecture images (`linux/amd64`, `linux/arm64`) to Docker Hub [ .github/workflows/docker-release.yml:36-81]().

Sources: `.github/workflows/docker-release.yml:1-85`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/contracts/app.ts](packages/core/src/contracts/app.ts)
- [packages/core/src/contracts/ipc-channels.ts](packages/core/src/contracts/ipc-channels.ts)
- [packages/core/src/web/management-server.ts](packages/core/src/web/management-server.ts)
- [packages/electron/src/main/ipc.ts](packages/electron/src/main/ipc.ts)
- [packages/electron/src/main/main-app.ts](packages/electron/src/main/main-app.ts)
- [packages/electron/src/main/preload.ts](packages/electron/src/main/preload.ts)
- [packages/ui/src/pages/home/App.tsx](packages/ui/src/pages/home/App.tsx)
- [packages/ui/src/pages/home/components/providers.tsx](packages/ui/src/pages/home/components/providers.tsx)
- [packages/ui/src/pages/home/shared/i18n.tsx](packages/ui/src/pages/home/shared/i18n.tsx)
- [packages/ui/src/pages/home/shared/providers.ts](packages/ui/src/pages/home/shared/providers.ts)
- [packages/ui/src/pages/home/shared/types.ts](packages/ui/src/pages/home/shared/types.ts)
- [packages/ui/src/types/electron.d.ts](packages/ui/src/types/electron.d.ts)
- [packages/ui/src/web-client-bridge.ts](packages/ui/src/web-client-bridge.ts)
- [packages/ui/test/integration/providers.test.ts](packages/ui/test/integration/providers.test.ts)

</details>



This document provides a high-level overview of the internal architecture of Claude Code Router (CCR). It outlines the Electron process model, IPC/RPC control plane, SQLite configuration stores, and the React renderer, serving as a parent guide to the detailed child pages.

## System Process Model

CCR Desktop is built on Electron, utilizing a multi-process architecture to isolate the user interface from the heavy lifting of the gateway service, proxy routing, and data persistence.

```mermaid
graph TB
    subgraph "Electron Main Process"
        Main["main-app.ts"]
        Config["config.ts<br/>(AppConfig)"]
        IPC["ipc.ts<br/>(Handlers)"]
        Tray["tray-controller.ts<br/>(System Tray)"]
    end

    subgraph "Renderer Process (UI)"
        React["App.tsx<br/>(React UI)"]
        Preload["preload.ts<br/>(contextBridge)"]
    end

    subgraph "Gateway Service Process"
        Gateway["service.ts<br/>(HTTP Server)"]
    end

    subgraph "Storage Layer (SQLite)"
        ConfigDB["config.sqlite"]
        LogDB["request-logs.sqlite"]
        UsageDB["usage.sqlite"]
        KeyDB["api-keys.sqlite"]
    end

    Main --> IPC
    Main --> Gateway
    IPC <--> Preload
    Preload <--> React
    Main --> Config
    Config --> ConfigDB
    Main --> KeyDB
    Gateway --> LogDB
    Gateway --> UsageDB
```

**Sources:** [packages/electron/src/main/main-app.ts:23-120](), [packages/core/src/contracts/app.ts:1-15](), [packages/core/src/config/config.ts:6-11]()

## Subsystem Overviews

### Electron Main Process
The Main process acts as the application's orchestrator, managing the lifecycle of the Electron app, window management through `windowsManager`, tray controller integration, deep links, native theme handling, and backend services coordination [packages/electron/src/main/main-app.ts:37-84](). 
For details, see [Electron Main Process](#3.1).

**Sources:** [packages/electron/src/main/main-app.ts:37-84]()

### IPC Bridge, Preload, and Web RPC
The IPC layer coordinates secure communication between the privileged Main process and the unprivileged Renderer process via `ipcMain` handlers and `window.ccr` exposed through `contextBridge`. Headless and browser-based deployments rely on equivalent JSON-RPC handlers in the web management server and client bridge [packages/electron/src/main/ipc.ts:69-96](), [packages/core/src/web/management-server.ts:134-153]().
For details, see [IPC Bridge, Preload and Web RPC](#3.2).

**Sources:** [packages/electron/src/main/ipc.ts:69-96](), [packages/core/src/web/management-server.ts:134-153]()

### Configuration and Data Persistence
CCR manages application state via `AppConfig` contracts and persisted SQLite stores. Configuration workflows use `loadAppConfig` and `saveAppConfig` lifecycles, environment variable interpolation, and disk sanitation [packages/core/src/config/config.ts:6-11](), [packages/core/src/contracts/app.ts:160-187]().

| Store | File | Responsibility |
|-------|------|----------------|
| `AppConfigStore` | `config.sqlite` | Main application settings and routing rules |
| `ApiKeyStore` | `api-keys.sqlite` | Local client access keys with usage limits |
| `RequestLogStore` | `request-logs.sqlite` | Full history of request/response metadata |
| `UsageStore` | `usage.sqlite` | Aggregated token usage and cost statistics |

For details, see [Configuration and Data Persistence](#3.3).

**Sources:** [packages/core/src/config/config.ts:6-11](), [packages/core/src/contracts/app.ts:1-15]()

### React Renderer and UI Framework
The Renderer process hosts the React UI (`App.tsx`), managing dashboard views, tray and browser entry points, state handling, internationalization, and design components [packages/ui/src/pages/home/App.tsx:1-42](), [packages/ui/src/pages/home/shared/i18n.tsx:1-124]().
For details, see [React Renderer and UI Framework](#3.4).

**Sources:** [packages/ui/src/pages/home/App.tsx:1-42](), [packages/ui/src/pages/home/shared/i18n.tsx:1-124]()

## System Integration Mapping

This diagram bridges natural language concepts with concrete code entities across the CCR architecture.

```mermaid
graph LR
    subgraph "Code Entity Space"
        GWS["gatewayService"]
        AC["AppConfig"]
        AKS["loadPersistedApiKeys"]
        PC["ProfileConfig"]
        TTC["trayController"]
    end

    subgraph "Natural Language Space"
        Gateway["Local HTTP Gateway"]
        Settings["System Settings"]
        Security["API Key Management"]
        Profiles["Agent Config"]
        Tray["System Tray UI"]
    end

    GWS --- Gateway
    AC --- Settings
    AKS --- Security
    PC --- Profiles
    TTC --- Tray
```

**Sources:** [packages/core/src/config/config.ts:6-11](), [packages/core/src/contracts/app.ts:160-187]()

## Gateway Process Lifecycle

The gateway service handles request proxying, protocol translation, and rule evaluation. It is managed as a lifecycle-aware component during application startup and shutdown.

```mermaid
graph TD
    subgraph "Gateway Lifecycle"
        Start["gatewayService.start()"]
        Auth["ApiKey Validation"]
        Route["RouterRule Evaluation"]
        Protocol["Protocol Translation"]
        Stop["gatewayService.stop()"]
    end

    Start --> Auth
    Auth --> Route
    Route --> Protocol
    Protocol --> Stop
```

**Sources:** [packages/electron/src/main/main-app.ts:182-184](), [packages/core/src/contracts/app.ts:160-187]()

## Child Pages

- [Electron Main Process](#3.1) — main-app.ts lifecycle, window management, tray controller, deep links, native theme, update service, and orchestration of backend services.
- [IPC Bridge, Preload and Web RPC](#3.2) — IPC_CHANNELS contracts, ipcMain handlers, preload contextBridge window.ccr API, and the equivalent JSON-RPC handlers in the web management server plus web-client-bridge.
- [Configuration and Data Persistence](#3.3) — AppConfig contracts, loadAppConfig/saveAppConfig lifecycle, env interpolation, sanitizeConfigForDisk, SQLite stores and migrations.
- [React Renderer and UI Framework](#3.4) — packages/ui structure: home App.tsx views, tray and browser entrypoints, shared utilities, controls, i18n, component library and styling.

---

# Page: Electron Main Process

# Electron Main Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/contracts/ipc-channels.ts](packages/core/src/contracts/ipc-channels.ts)
- [packages/core/src/web/management-server.ts](packages/core/src/web/management-server.ts)
- [packages/core/test/unit/config/plugin-config-migration.test.mjs](packages/core/test/unit/config/plugin-config-migration.test.mjs)
- [packages/electron/bundled-plugins/claude-design/README.md](packages/electron/bundled-plugins/claude-design/README.md)
- [packages/electron/src/main/claude-design-window.ts](packages/electron/src/main/claude-design-window.ts)
- [packages/electron/src/main/deep-link.ts](packages/electron/src/main/deep-link.ts)
- [packages/electron/src/main/ipc.ts](packages/electron/src/main/ipc.ts)
- [packages/electron/src/main/main-app.ts](packages/electron/src/main/main-app.ts)
- [packages/electron/src/main/native-theme.ts](packages/electron/src/main/native-theme.ts)
- [packages/electron/src/main/plugin-app-url.ts](packages/electron/src/main/plugin-app-url.ts)
- [packages/electron/src/main/preload.ts](packages/electron/src/main/preload.ts)
- [packages/electron/src/main/windows.ts](packages/electron/src/main/windows.ts)
- [packages/electron/test/unit/claude-design-window.test.ts](packages/electron/test/unit/claude-design-window.test.ts)
- [packages/electron/test/unit/plugin-app-url.test.ts](packages/electron/test/unit/plugin-app-url.test.ts)
- [packages/ui/src/pages/tray/TrayDetailApp.tsx](packages/ui/src/pages/tray/TrayDetailApp.tsx)
- [packages/ui/src/pages/tray/components/source-grid.tsx](packages/ui/src/pages/tray/components/source-grid.tsx)
- [packages/ui/src/types/electron.d.ts](packages/ui/src/types/electron.d.ts)
- [packages/ui/src/web-client-bridge.ts](packages/ui/src/web-client-bridge.ts)

</details>



The Electron main process serves as the central orchestrator for Claude Code Router (CCR). It manages the application lifecycle, coordinates backend services (Gateway, Proxy, and MCP), handles window and tray states, deep links, native theme preferences, auto-updates, and persistent SQLite storage.

## Application Entry Point

The application starts in `packages/electron/src/main/main-app.ts` (entry point for the bundled Electron app), which performs initial environment configuration and bootstraps the primary application logic.

### Initialization Sequence

1.  **Single Instance Lock**: The app requests a single instance lock via `app.requestSingleInstanceLock()`. If it fails, the process exits [packages/electron/src/main/main-app.ts:23-35]().
2.  **MCP Integration**: It initializes the `gatewayService` by injecting Electron-specific MCP integrations for browser automation and web search [packages/electron/src/main/main-app.ts:37-41]().
3.  **Deep Link Registration**: Registers the `ccr://` protocol handler via `deepLinkService.register()` to support provider imports and handles startup arguments [packages/electron/src/main/main-app.ts:40-41]().
4.  **Service Bootstrap**: Once the app is ready (`app.whenReady()`), it loads app config, sets native themes, initializes UI components (`windowsManager`, `trayController`), and starts background services (`appUpdateService`, `gatewayService`) [packages/electron/src/main/main-app.ts:49-77]().

```mermaid
graph TD
    subgraph "Main Process Startup (main-app.ts)"
        MA["main-app.ts"] -->|requestSingleInstanceLock| EL["Electron App"]
        MA -->|setBrowserAutomationMcpIntegration| GS["gatewayService"]
        MA -->|register| DL["deepLinkService"]
        MA -->|whenReady| WR["app.whenReady()"]
    end

    subgraph "Service Orchestration"
        WR --> GS_S["gatewayService.start()"]
        WR --> TC["trayController.start()"]
        WR --> WM["windowsManager.createMainWindow()"]
        WR --> US["appUpdateService.start()"]
    end

    subgraph "Code Entities"
        GS_S --- f1["packages/core/src/gateway/service.ts"]
        TC --- f2["packages/electron/src/main/tray-controller.ts"]
        WM --- f3["packages/electron/src/main/windows.ts"]
        DL --- f4["packages/electron/src/main/deep-link.ts"]
    end
```
Sources: [packages/electron/src/main/main-app.ts:23-77]()

## Application Lifecycle and Orchestration

The main process coordinates the lifecycle of several long-running services, ensuring configuration consistency across subsystems during startup and graceful teardown during termination.

### Key Lifecycle Events
*   **Startup**: Loads `AppConfig` via `loadAppConfig()`, applies native theme preferences, initializes the `ccr` CLI launcher runtime via `prepareCcrCliLauncherRuntime()`, and boots services [packages/electron/src/main/main-app.ts:49-77]().
*   **Termination**: Listens for `before-quit`, `will-quit`, and termination signals (`SIGINT`, `SIGTERM`). It executes `stopServicesForQuit()`, which stops the `gatewayService` and uninstalls model auto-refresh workers [packages/electron/src/main/main-app.ts:96-120](), [packages/electron/src/main/main-app.ts:179-196]().
*   **Second Instance**: If a secondary instance is launched (e.g., via deep link), the primary instance focuses the main window via `windowsManager.showMainWindow()` and processes incoming arguments [packages/electron/src/main/main-app.ts:43-47]().

Sources: [packages/electron/src/main/main-app.ts:49-120](), [packages/electron/src/main/main-app.ts:179-196]()

## Window Management

Windowing is handled by the `WindowsManager` class in `packages/electron/src/main/windows.ts`, which tracks active `BrowserWindow` instances, handles default positioning, platform-specific title bar configurations (such as hidden inset on macOS), and secure web preferences.

### Main Window and Plugin Apps
*   **Main Window**: Created with context isolation enabled, `nodeIntegration: false`, and a secure `preload.js` script [packages/electron/src/main/windows.ts:61-80](). It loads the UI renderer via `loadURL()` [packages/electron/src/main/windows.ts:101]() and hides to the tray on close rather than exiting on macOS [packages/electron/src/main/windows.ts:89-95]().
*   **Plugin App Windows**: `WindowsManager.openPluginAppWindow()` manages isolated partitions (`pluginAppSessionPartition`) for plugin web views, supporting CDP injection for tools like Claude Design (`claudeDesignCdp`) [packages/electron/src/main/windows.ts:120-162]().

```mermaid
graph TD
    subgraph "Window Orchestration (windows.ts)"
        WM_CLS["WindowsManager"] -->|createMainWindow| MW["Main BrowserWindow"]
        WM_CLS -->|openPluginAppWindow| PW["Plugin BrowserWindow"]
        MW -->|webPreferences| WP1["contextIsolation: true<br/>nodeIntegration: false<br/>preload: preload.js"]
        PW -->|webPreferences| WP2["contextIsolation: true<br/>partition: pluginAppSessionPartition"]
    end

    subgraph "Code Entities"
        MW --- f1["packages/electron/src/main/windows.ts"]
        PW --- f2["packages/electron/src/main/claude-design-window.ts"]
        WP1 --- f3["packages/electron/src/main/preload.ts"]
    end
```
Sources: [packages/electron/src/main/windows.ts:44-162]()

## Tray Controller, Deep Links, and Native Theme

The main process manages supporting platform integrations through dedicated controllers and service modules.

### Tray Controller and Native Theme
*   **Tray Controller**: `trayController.start()` initializes system tray bindings, live token rate polling, and popover management [packages/electron/src/main/main-app.ts:73]().
*   **Native Theme**: `applyNativeThemePreference(config.theme)` synchronizes Electron's native theme module with user preferences [packages/electron/src/main/native-theme.ts]() and updates tray icon assets [packages/electron/src/main/ipc.ts:64-67]().

### Deep Link Service
*   `DeepLinkService` registers the `ccr://` protocol client (`app.setAsDefaultProtocolClient`) [packages/electron/src/main/deep-link.ts:173-180]() and processes incoming URLs (`open-url` event or argv parsing) [packages/electron/src/main/deep-link.ts:33-53]() to handle one-click provider imports [packages/electron/src/main/deep-link.ts:80-92]() and plugin app openings [packages/electron/src/main/deep-link.ts:120-171]().

Sources: [packages/electron/src/main/main-app.ts:51-73](), [packages/electron/src/main/deep-link.ts:25-92](), [packages/electron/src/main/native-theme.ts]()

## Update Service

The `appUpdateService` manages application updates:
1.  **Lifecycle Start**: Initialized on app startup via `appUpdateService.start()` [packages/electron/src/main/main-app.ts:74]().
2.  **Update Preparation**: Registers a hook via `appUpdateService.setInstallPreparation(prepareForUpdateInstall)` to ensure active gateway and proxy services are cleanly stopped prior to applying an update package [packages/electron/src/main/main-app.ts:75](), [packages/electron/src/main/main-app.ts:159-165]().
3.  **Status Reporting**: Exposes update states to the IPC bridge and UI renderers [packages/electron/src/main/preload.ts:128]().

Sources: [packages/electron/src/main/main-app.ts:74-75](), [packages/electron/src/main/main-app.ts:159-165](), [packages/electron/src/main/preload.ts:128]()

---

# Page: IPC Bridge, Preload and Web RPC

# IPC Bridge, Preload and Web RPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/contracts/ipc-channels.ts](packages/core/src/contracts/ipc-channels.ts)
- [packages/core/src/gateway/existing-gateway-probe.ts](packages/core/src/gateway/existing-gateway-probe.ts)
- [packages/core/src/web/management-server.ts](packages/core/src/web/management-server.ts)
- [packages/core/test/unit/web/web-management-server.test.mjs](packages/core/test/unit/web/web-management-server.test.mjs)
- [packages/electron/src/main/ipc.ts](packages/electron/src/main/ipc.ts)
- [packages/electron/src/main/main-app.ts](packages/electron/src/main/main-app.ts)
- [packages/electron/src/main/preload.ts](packages/electron/src/main/preload.ts)
- [packages/ui/src/types/electron.d.ts](packages/ui/src/types/electron.d.ts)
- [packages/ui/src/web-client-bridge.ts](packages/ui/src/web-client-bridge.ts)

</details>



## Purpose and Scope

This document details the Inter-Process Communication (IPC) and remote procedure call layers of Claude Code Router (CCR). It covers the strongly-typed `IPC_CHANNELS` contracts, the Electron `ipcMain` handlers, the `contextBridge` exposing `window.ccr` in the desktop preload script, and the equivalent JSON-RPC implementation in the headless web management server paired with the `web-client-bridge`.

---

## IPC and Web RPC Architecture Overview

CCR supports two execution modes for its management interface:
1. **Desktop App (Electron)**: The React renderer process communicates securely with the Node.js main process via Electron's `ipcRenderer.invoke` and `ipcMain.handle`.
2. **Web Management Server (Headless/CLI)**: The React UI runs in a standard browser and communicates with the backend via HTTP JSON-RPC (`/api/ccr/rpc`) backed by `web-client-bridge.ts`.

### Architecture Data Flow Diagram

```mermaid
graph TD
    subgraph "Renderer / Browser Client"
        UI["React Components"]
        WindowCCR["window.ccr API"]
    end

    subgraph "Desktop Mode"
        Preload["preload.ts (contextBridge)"]
        IPCMain["ipcMain.handle() in ipc.ts"]
    end

    subgraph "Web / CLI Mode"
        WebBridge["web-client-bridge.ts"]
        RpcServer["management-server.ts (/api/ccr/rpc)"]
    end

    subgraph "Core Gateway & Services"
        Services["GatewayService / RequestLogStore / ProfileService"]
    end

    UI -->|"calls method"| WindowCCR
    WindowCCR -->|"Desktop: ipcRenderer.invoke"| Preload
    Preload -->|"IPC Channel"| IPCMain
    IPCMain -->|"calls"| Services

    WindowCCR -->|"Web: POST /api/ccr/rpc"| WebBridge
    WebBridge -->|"JSON-RPC Request"| RpcServer
    RpcServer -->|"calls"| Services

    Services -->>|"returns data"| IPCMain
    IPCMain -->>|"serialized result"| Preload
    Preload -->>|"resolves"| WindowCCR

    Services -->>|"returns data"| RpcServer
    RpcServer -->>|"JSON-RPC Response"| WebBridge
    WebBridge -->>|"resolves"| WindowCCR
```

Sources: [packages/electron/src/main/ipc.ts:1-96](), [packages/electron/src/main/preload.ts:1-135](), [packages/core/src/web/management-server.ts:109-125](), [packages/ui/src/web-client-bridge.ts:13-37]()

---

## Strongly Typed Channels (`IPC_CHANNELS`)

To prevent magic strings and ensure consistency across the IPC bridge and web RPC contracts, all channel and method names are defined in a shared constant object `IPC_CHANNELS` [packages/core/src/contracts/ipc-channels.ts:1-96]().

- **Namespace Pattern**: Channels follow a `ccr:[domain]:[action]` convention, such as `ccr:app:get-config` [packages/core/src/contracts/ipc-channels.ts:7]().
- **Shared Usage**: Both the Electron main process, preload bridge, and web management router reference these symbols or method names [packages/electron/src/main/ipc.ts:19](), [packages/core/src/web/management-server.ts:109-122]().

### Channel Categories

| Prefix | Domain | Examples |
| :--- | :--- | :--- |
| `ccr:app:*` | Core Application | `appGetConfig`, `appSaveConfig`, `appQuit` [packages/core/src/contracts/ipc-channels.ts:7-69]() |
| `ccr:browser:*` | Built-in Browser | `browserNavigate`, `browserReload` [packages/core/src/contracts/ipc-channels.ts:84-95]() |
| `ccr:bot:*` | IM Relays & QR Login | `appBotGatewayQrLoginStart`, `appBotHandoffWifiTargetsScan` [packages/core/src/contracts/ipc-channels.ts:42-48]() |

Sources: [packages/core/src/contracts/ipc-channels.ts:1-96]()

---

## Desktop Electron IPC Bridge (`preload.ts` & `ipc.ts`)

The desktop app uses a secure Electron context bridge to expose a strict subset of functions via `window.ccr`.

### The `invoke` Wrapper and Error Handling

All IPC calls in `packages/electron/src/main/preload.ts` pass through an `invoke` helper that catches errors and localizes them via `localizedIpcError` [packages/electron/src/main/preload.ts:92-104]().

- **`invoke(channel, ...args)`**: Wraps `ipcRenderer.invoke` [packages/electron/src/main/preload.ts:92-96]().
- **`localizedIpcError(error)`**: Formats localized error messages based on the current browser/UI language settings [packages/electron/src/main/preload.ts:98-104]().

### Main Process Handlers (`ipc.ts`)

The `packages/electron/src/main/ipc.ts` file registers `ipcMain.handle` listeners mapping channel contracts to core backend services [packages/electron/src/main/ipc.ts:69-96]().

```mermaid
graph LR
    subgraph "IPC Contracts"
        C_CONFIG["appGetConfig"]
        C_LOGS["appGetRequestLogs"]
        C_PROBE["appProbeProvider"]
        C_AGENT["appOpenProfile"]
    end

    subgraph "Main Handlers (ipc.ts)"
        H_CONFIG["ipcMain.handle(appGetConfig)"]
        H_LOGS["ipcMain.handle(appGetRequestLogs)"]
        H_PROBE["ipcMain.handle(appProbeProvider)"]
        H_AGENT["ipcMain.handle(appOpenProfile)"]
    end

    subgraph "Core Services"
        S_CONFIG["loadAppConfig()"]
        S_LOGS["getRequestLogs()"]
        S_PROBE["probeGatewayProvider()"]
        S_AGENT["openProfileFromCcr()"]
    end

    C_CONFIG --> H_CONFIG --> S_CONFIG
    C_LOGS --> H_LOGS --> S_LOGS
    C_PROBE --> H_PROBE --> S_PROBE
    C_AGENT --> H_AGENT --> S_AGENT
```

Sources: [packages/electron/src/main/ipc.ts:69-96](), [packages/electron/src/main/preload.ts:92-104]()

---

## Web Management Server JSON-RPC and Web Client Bridge

When CCR runs in headless mode via `ccr ui` or `ccr serve`, the web management server (`packages/core/src/web/management-server.ts`) hosts a JSON-RPC endpoint at `/api/ccr/rpc` [packages/core/src/web/management-server.ts:134-153]().

### Security and Authentication

- **Authentication Token**: The server requires a secure token passed via the `x-ccr-web-auth` header or `ccr_web_token` query parameter [packages/core/src/web/management-server.ts:126-127]().
- **Payload Limits**: Requests are bounded by `maxRpcBodyBytes` (8MB) to prevent memory exhaustion [packages/core/src/web/management-server.ts:125]().

### Web Client Bridge (`web-client-bridge.ts`)

In web environments, `packages/ui/src/web-client-bridge.ts` implements the exact same `window.ccr` API contract by serializing calls into POST requests to `/api/ccr/rpc` [packages/ui/src/web-client-bridge.ts:13-37]().

```mermaid
graph TD
    subgraph "Web Client UI"
        UI["React Component"]
        CCR["window.ccr API"]
    end

    subgraph "Web Client Bridge (web-client-bridge.ts)"
        RPC["rpc(method, args)"]
        Fetch["fetch('/api/ccr/rpc')"]
    end

    subgraph "Management Server (management-server.ts)"
        Server["HTTP Server"]
        Handler["handleRequest()"]
        HandlersMap["RPC Method Dispatcher"]
    end

    UI -->|"calls"| CCR
    CCR -->|"invokes"| RPC
    RPC -->|"HTTP POST"| Fetch
    Fetch -->|"JSON-RPC Request"| Server
    Server --> Handler
    Handler --> HandlersMap
    HandlersMap -->>|"JSON Response"| Fetch
    Fetch -->>|"Resolves"| RPC
    RPC -->>|"Resolves"| CCR
    CCR -->>|"Updates UI"| UI
```

Sources: [packages/core/src/web/management-server.ts:109-153](), [packages/ui/src/web-client-bridge.ts:13-37]()

---

## Summary of Exposed API Methods (`window.ccr`)

The unified `window.ccr` interface provides methods across several domains for both desktop preload and web bridge implementations:

| Category | Key Methods |
| :--- | :--- |
| **Gateway Control** | `startGateway`, `stopGateway`, `restartGateway`, `getGatewayStatus` [packages/ui/src/types/electron.d.ts:111-123]() |
| **Configuration** | `getConfig`, `saveConfig`, `saveApiKeys`, `getAppInfo` [packages/ui/src/types/electron.d.ts:107-121]() |
| **Provider Tools** | `probeProvider`, `checkProviderConnectivity`, `getProviderPresets`, `importLocalAgentProvider` [packages/ui/src/types/electron.d.ts:98-141]() |
| **Observability** | `getRequestLogs`, `getRequestLogDetail`, `getUsageStats`, `getAgentAnalysis` [packages/ui/src/types/electron.d.ts:105-129]() |
| **Agent Profiles** | `applyProfile`, `openProfile`, `stopProfile`, `getProfileRuntimeStatus` [packages/ui/src/types/electron.d.ts:94-137]() |

Sources: [packages/ui/src/types/electron.d.ts:91-144](), [packages/electron/src/main/preload.ts:106-150](), [packages/ui/src/web-client-bridge.ts:107-142]()

Sources: [packages/electron/src/main/ipc.ts:1-96](), [packages/core/src/web/management-server.ts:1-153](), [packages/electron/src/main/preload.ts:1-135](), [packages/core/src/contracts/ipc-channels.ts:1-96](), [packages/ui/src/web-client-bridge.ts:1-142](), [packages/ui/src/types/electron.d.ts:1-144]()

---

# Page: Configuration and Data Persistence

# Configuration and Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/verify-packaged-app.cjs](build/verify-packaged-app.cjs)
- [electron-builder.json](electron-builder.json)
- [packages/core/src/agents/bot-gateway/env.ts](packages/core/src/agents/bot-gateway/env.ts)
- [packages/core/src/agents/bot-gateway/qr-login-service.ts](packages/core/src/agents/bot-gateway/qr-login-service.ts)
- [packages/core/src/agents/bot-gateway/sdk-import.ts](packages/core/src/agents/bot-gateway/sdk-import.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/contracts/app.ts](packages/core/src/contracts/app.ts)
- [packages/core/src/gateway/runtime-change.ts](packages/core/src/gateway/runtime-change.ts)
- [packages/core/src/models/pricing-service.ts](packages/core/src/models/pricing-service.ts)
- [packages/core/src/usage/model-attribution.ts](packages/core/src/usage/model-attribution.ts)
- [packages/core/src/usage/store.ts](packages/core/src/usage/store.ts)
- [packages/core/test/integration/usage/usage-store.test.mjs](packages/core/test/integration/usage/usage-store.test.mjs)
- [packages/core/test/unit/agents/bot-gateway-env.test.mjs](packages/core/test/unit/agents/bot-gateway-env.test.mjs)
- [packages/core/test/unit/models/pricing-service.test.mjs](packages/core/test/unit/models/pricing-service.test.mjs)
- [packages/ui/src/pages/home/App.tsx](packages/ui/src/pages/home/App.tsx)
- [packages/ui/src/pages/home/components/providers.tsx](packages/ui/src/pages/home/components/providers.tsx)
- [packages/ui/src/pages/home/components/settings.tsx](packages/ui/src/pages/home/components/settings.tsx)
- [packages/ui/src/pages/home/shared/config.ts](packages/ui/src/pages/home/shared/config.ts)
- [packages/ui/src/pages/home/shared/i18n.tsx](packages/ui/src/pages/home/shared/i18n.tsx)
- [packages/ui/src/pages/home/shared/providers.ts](packages/ui/src/pages/home/shared/providers.ts)
- [packages/ui/src/pages/home/shared/types.ts](packages/ui/src/pages/home/shared/types.ts)
- [packages/ui/test/integration/providers.test.ts](packages/ui/test/integration/providers.test.ts)

</details>



This section details the configuration contracts, lifecycle management, environment interpolation, sanitization routines, and SQLite-backed storage layers that power Claude Code Router (CCR).

## Data Persistence Overview

CCR Desktop manages its state and persistent data through dedicated SQLite databases and a structured configuration lifecycle. This architecture ensures high-performance logging, secure credential storage, and reliable application state management across restarts.

| Database File | Purpose | Key Entities |
| :--- | :--- | :--- |
| `config.sqlite` | Core application settings | `AppConfig`, UI preferences, theme, routing rules. |
| `api-keys.sqlite` | Secure client access keys | `ApiKeyConfig`, usage limits, expiration. |
| `request-logs.sqlite` | Detailed request history | `RequestLogEntry`, headers, status, duration. |
| `usage.sqlite` | Aggregated usage metrics | `UsageStatsSnapshot`, token counts, cost estimations. |

### Storage Locations and Paths

The storage locations are defined in the `AppInfo` contract and resolved by the main process [packages/core/src/contracts/app.ts:1-15]().

- **`configDir`**: The root directory for configuration files like `config.sqlite` [packages/core/src/contracts/app.ts:4]().
- **`dataDir`**: The directory for operational data like `request-logs.sqlite` and `usage.sqlite` [packages/core/src/contracts/app.ts:5]().
- **Docker Environment**: In containerized deployments, the data root is mapped via environment configurations [Dockerfile:28](), [docker-compose.yml:11]().

Sources: [packages/core/src/contracts/app.ts:1-15](), [Dockerfile:26-36](), [docker-compose.yml:1-15]()

## AppConfig Data Model and Lifecycle

The `AppConfig` type is the central configuration object for CCR, encompassing gateway settings, provider configurations, routing rules, and agent profiles.

### Configuration Lifecycle

The configuration follows a "Load-Modify-Save" lifecycle orchestrated between the Electron main process, preload bridge, and storage backends.

```mermaid
sequenceDiagram
    participant R as "React Renderer (App.tsx)"
    participant IPC as "IPC Bridge (preload.ts)"
    participant S as "AppConfigStore (config-repository.ts)"
    participant DB as "config.sqlite"

    Note over S, DB: "Startup Lifecycle"
    S->>DB: "SELECT value_json FROM app_config WHERE id = 'default'"
    DB-->>S: "JSON string"
    S-->>S: "loadPersistedAppConfig()"

    Note over R, DB: "Save Lifecycle"
    R->>IPC: "window.ccr.saveConfig(newConfig)"
    IPC->>S: "replacePersistedAppConfig(value)"
    S-->>S: "sanitizeConfigForDisk(value)"
    S->>DB: "INSERT OR REPLACE INTO app_config"
    DB-->>S: "Success"
    S-->>IPC: "OK"
```

Sources: [packages/core/src/config/config.ts:1-15](), [packages/core/src/config/default-config.ts:25-236](), [packages/core/src/contracts/app.ts:1-16]()

### Key Functions

- **`loadPersistedAppConfig()`**: Loads the application configuration from the SQLite store [packages/core/src/config/config.ts:7]().
- **`replacePersistedAppConfig(value)`**: Updates the persistent configuration in the SQLite store [packages/core/src/config/config.ts:9]().
- **`createDefaultAppConfig()`**: Generates a baseline configuration with default ports, hosts, and built-in agent profiles for Claude Code and Codex [packages/core/src/config/default-config.ts:25-236]().

Sources: [packages/core/src/config/config.ts:1-11](), [packages/core/src/config/default-config.ts:25-236]()

## SQLite Store Implementations

### ApiKeyStore (`api-keys.sqlite`)
Manages client access keys defined in `ApiKeyConfig`. These keys allow external tools to authenticate with the CCR gateway.
- **Limits**: Supports `ApiKeyLimitConfig` for enforcing rate limits and token quotas per key [packages/core/src/config/config.ts:24]().
- **Persistence**: Managed via `loadPersistedApiKeys` and `replacePersistedApiKeys` [packages/core/src/config/config.ts:6]().

### RequestLogStore (`request-logs.sqlite`)
Records every request flowing through the gateway.
- **Data Structure**: Stores request/response models, resolved providers, status codes, and timing.
- **Raw Tracing**: The store can be patched with full request/response bodies from trace spool directories.

### UsageStore (`usage.sqlite`)
Tracks aggregated metrics for the dashboard and tray widgets [packages/core/src/usage/store.ts:129-140]().
- **Snapshots**: Stores `UsageStatsSnapshot` objects for different time ranges (`today`, `24h`, `7d`, `30d`) [packages/core/src/usage/store.ts:114]().
- **Pricing**: Works in tandem with model pricing data (`estimateUsageCostUsd`) to estimate operational costs [packages/core/src/usage/store.ts:8-10]() [packages/core/src/usage/store.ts:137]().

Sources: [packages/core/src/config/config.ts:1-12](), [packages/core/src/usage/store.ts:129-216](), [packages/core/src/contracts/app.ts:1-16]()

## Environment Variable Interpolation

CCR supports dynamic configuration through environment variables via `interpolateRawAppConfigEnvVars`.

- **Legacy Migration Support**: Environment variable interpolation is enabled for configurations migrating from legacy JSON files, allowing secret injection during the transition to SQLite [packages/core/src/config/config.ts:5-11]().
- **Agent Profiles**: The `ProfileConfig` for agents includes an `env` map (e.g., `CLAUDE_CONFIG_DIR`) used when launching agent processes [packages/core/src/config/default-config.ts:159]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_VAR["Env Var String (${CCR_SECRET})"]
        NL_RES["Resolved Secret Value"]
    end

    subgraph "Code Entity Space"
        ENV["process.env"]
        FUNC["interpolateRawAppConfigEnvVars"]
        LEGACY["legacy-json source"]
        SQLITE["sqlite source"]
    end

    ENV --> FUNC
    NL_VAR --> FUNC
    LEGACY --> FUNC
    FUNC --> NL_RES
    SQLITE --> FUNC
```

Sources: [packages/core/src/config/config.ts:4-11](), [packages/core/src/config/default-config.ts:150-175]()

## Configuration Sanitization

The `sanitizeConfigForDisk` pattern ensures that configuration objects are normalized and cleaned before being written to SQLite stores.

- **Bot Gateway Sanitization**: Internal implementation details are sanitized before saving bot configurations [packages/core/src/config/config.ts:134-148]().
- **Provider Normalization**: Provider configurations are normalized to ensure consistent field naming across variations (`api_key`, `apiKey`, `apikey`) [packages/core/src/contracts/app.ts:160-167]().
- **Profile Enforcement**: Enforces a single enabled global profile per agent type during the save lifecycle using `enforceSingleEnabledGlobalProfilePerAgent` [packages/core/src/config/config.ts:16]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW_CFG["Raw User Configuration Input"]
        CLEAN_CFG["Sanitized Disk Configuration"]
    end

    subgraph "Code Entity Space"
        SANITIZE["sanitizeConfigForDisk"]
        BOT_SANITIZE["completeBotGatewayConfig"]
        NORM_PROV["normalizeProviderBaseUrl"]
        ENFORCE_PROFILE["enforceSingleEnabledGlobalProfilePerAgent"]
    end

    RAW_CFG --> SANITIZE
    SANITIZE --> BOT_SANITIZE
    SANITIZE --> NORM_PROV
    SANITIZE --> ENFORCE_PROFILE
    ENFORCE_PROFILE --> CLEAN_CFG
```

Sources: [packages/core/src/config/config.ts:1-175](), [packages/core/src/contracts/app.ts:160-191]()

---

# Page: React Renderer and UI Framework

# React Renderer and UI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/platform/windows-system.ts](packages/core/src/platform/windows-system.ts)
- [packages/core/test/unit/config/theme-preference.test.mjs](packages/core/test/unit/config/theme-preference.test.mjs)
- [packages/electron/src/main/update-service.ts](packages/electron/src/main/update-service.ts)
- [packages/electron/test/unit/native-theme.test.ts](packages/electron/test/unit/native-theme.test.ts)
- [packages/ui/src/components/ui/card.tsx](packages/ui/src/components/ui/card.tsx)
- [packages/ui/src/components/ui/select.tsx](packages/ui/src/components/ui/select.tsx)
- [packages/ui/src/lib/usage-activity.ts](packages/ui/src/lib/usage-activity.ts)
- [packages/ui/src/pages/home/components/index.ts](packages/ui/src/pages/home/components/index.ts)
- [packages/ui/src/pages/home/components/layout.tsx](packages/ui/src/pages/home/components/layout.tsx)
- [packages/ui/src/pages/home/components/update.tsx](packages/ui/src/pages/home/components/update.tsx)
- [packages/ui/src/pages/home/shared/common.ts](packages/ui/src/pages/home/shared/common.ts)
- [packages/ui/src/pages/home/shared/index.tsx](packages/ui/src/pages/home/shared/index.tsx)
- [packages/ui/src/pages/home/shared/provider-accounts.ts](packages/ui/src/pages/home/shared/provider-accounts.ts)
- [packages/ui/src/pages/tray/components/overview-panel.tsx](packages/ui/src/pages/tray/components/overview-panel.tsx)
- [packages/ui/test/component/layout.test.tsx](packages/ui/test/component/layout.test.tsx)
- [packages/ui/test/unit/tray-shared.test.ts](packages/ui/test/unit/tray-shared.test.ts)
- [packages/ui/test/unit/usage-activity.test.mjs](packages/ui/test/unit/usage-activity.test.mjs)

</details>



The React renderer in `packages/ui` serves as the primary user interface and control plane for Claude Code Router (CCR). It is built as an Electron-based Single Page Application (SPA) supporting both desktop window shells and web management contexts. It coordinates state across local LLM gateways, provider configurations, routing rules, agent profiles, and observability dashboards.

Sources: [packages/ui/src/pages/home/components/layout.tsx:1-54](), [packages/ui/src/pages/home/shared/common.ts:35-40]()

## Technology Stack and Package Structure

The UI package is organized around React 19, Tailwind CSS v4, Framer Motion, and Lucide iconography, sharing contracts and types from `@ccr/core`.

| Layer / Technology | Role & Code Entity |
| :--- | :--- |
| **Component Shell** | `MainLayout` and `OnboardingLayout` in `packages/ui/src/pages/home/components/layout.tsx` |
| **State Utilities** | `cloneConfig`, `normalizeTrayWidgets`, and helpers in `packages/ui/src/pages/home/shared/common.ts` |
| **Data Visualization** | `buildTokenActivity` and token activity summaries in `packages/ui/src/lib/usage-activity.ts` |
| **Dialog Management** | `UpdateDialog` and update state hooks in `packages/ui/src/pages/home/components/update.tsx` |
| **Design System Controls** | Theme-aware inputs and selectors in `packages/ui/src/components/ui/select.tsx` |

Sources: [packages/ui/src/pages/home/components/layout.tsx:21-143](), [packages/ui/src/lib/usage-activity.ts:41-115](), [packages/ui/src/components/ui/select.tsx:10-38]()

## Core View Routing and Layout Architecture

The user interface switches between views using `NavigationId` and `ViewId` values. The sidebar navigation is grouped into logical workspace categories via `groupSidebarNavigation()`, which filters and categorizes items into Workspace, Setup, Monitor, and Advanced groups [packages/ui/src/pages/home/components/layout.tsx:32-54]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Sidebar["Sidebar Navigation"]
    Workspace["Workspace Group"]
    Setup["Setup Group"]
    Monitor["Monitor Group"]
  end

  subgraph "CodeEntitySpace"
    GroupFn["groupSidebarNavigation()"]
    LayoutComp["MainLayout()"]
    OnboardingComp["OnboardingLayout()"]
    NavItems["MainNavigationItem[]"]
  end

  Sidebar --> NavItems
  NavItems --> GroupFn
  GroupFn --> Workspace
  GroupFn --> Setup
  GroupFn --> Monitor
  Workspace --> LayoutComp
  Setup --> LayoutComp
  Monitor --> LayoutComp
  LayoutComp --> OnboardingComp
```
**Diagram: Navigation Grouping and Layout Architecture**

Sources: [packages/ui/src/pages/home/components/layout.tsx:21-54]()

## Component Library, Views, and Widgets

The renderer houses modular views for configuration and monitoring. These components interact with shared state providers and render customized UI blocks like statistics grids, usage charts, and update prompts.

- **Overview Dashboard**: Renders bento tiles, token activity heatmaps, and metric cards.
- **Provider & Model View**: Manages upstream API endpoints, capability probing, and model catalogs.
- **Routing View**: Configures router rule conditions, rewrites, and upstream execution chains.
- **Tray Widgets**: Dynamic widgets (`account`, `token-flow`, `stats`, `model-share`) managed through `normalizeTrayWidgets()` and rendered in tray panels [packages/ui/src/pages/tray/components/overview-panel.tsx:38-76]().

Sources: [packages/ui/src/pages/tray/components/overview-panel.tsx:1-77](), [packages/ui/src/components/ui/select.tsx:10-42]()

## Data Persistence, Updates, and Communication Bridge

The UI communicates with the backend via IPC bridge functions (or web RPC endpoints) and manages application lifecycles such as software updates through `AppUpdateService` [packages/electron/src/main/update-service.ts:15-44]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    UserUpdate["User Requests Update"]
    CheckStatus["Check Update Status"]
    DownloadProgress["Download Progress Bar"]
  end

  subgraph "CodeEntitySpace"
    UpdateService["AppUpdateService.checkForUpdates()"]
    AutoUpdater["autoUpdater (electron-updater)"]
    UpdateDialogComp["UpdateDialog()"]
    ProgressCalc["clampPercent()"]
  end

  UserUpdate --> UpdateDialogComp
  UpdateDialogComp --> UpdateService
  UpdateService --> AutoUpdater
  AutoUpdater --> ProgressCalc
  ProgressCalc --> DownloadProgress
  CheckStatus --> UpdateService
```
**Diagram: Update Service and Dialog Control Flow**

Sources: [packages/ui/src/pages/home/components/update.tsx:12-56](), [packages/electron/src/main/update-service.ts:15-44]()

---

# Page: Gateway Service

# Gateway Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/gateway/application/gateway-service.ts](packages/core/src/gateway/application/gateway-service.ts)
- [packages/core/src/gateway/core-runtime/supervisor.ts](packages/core/src/gateway/core-runtime/supervisor.ts)
- [packages/core/src/gateway/internal/shared.ts](packages/core/src/gateway/internal/shared.ts)
- [packages/core/src/gateway/request/pipeline.ts](packages/core/src/gateway/request/pipeline.ts)
- [packages/core/src/gateway/service.ts](packages/core/src/gateway/service.ts)
- [packages/core/src/proxy/undici-proxy-agent.ts](packages/core/src/proxy/undici-proxy-agent.ts)
- [packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs](packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs)
- [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs](packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs)

</details>



The Gateway Service is the central request processing engine of Claude Code Router (CCR). It operates as a local HTTP server that intercepts requests from AI agents (like Claude Code, Codex, or ZCode), applies routing logic, manages provider authentication, and translates between various LLM protocols.

For details on specific subsystems, see the following child pages:
- [Gateway Service Architecture](#4.1) — GatewayService start/stop/ensureStarted/updateConfig, HTTP server and route handlers, API key authorization, unified vs isolated runtime modes, existing-gateway probing.
- [Request Routing Pipeline](#4.2) — GatewayRequestPipeline phases: header normalization, compatibility layers, model discovery, plugin routing, upstream dispatch, streaming and telemetry.
- [Provider Protocols and Capability Routing](#4.3) — Protocol translation (`anthropic_messages`, `openai_chat_completions`, `openai_responses`, `gemini_*`), upstream header sanitization, session affinity, tool strictness, fallback/retry and credential pools.
- [Proxy Mode and Network Capture](#4.4) — Proxy service: MITM interception, system proxy integration via `undici` `ProxyAgent`, CA certificate management, network capture MCP and the Networking view.
- [MCP Integration and ToolHub](#4.5) — MCP subsystem: ToolHub MCP aggregator, tool discovery, fusion-vision/fusion-tool-fallback/media-tools-proxy/browser-web-search-proxy/network-capture MCP servers, and the Chrome extension bridge.
- [Context Archive](#4.6) — Context archive subsystem: protocol, continuation handling, compaction/replay of context windows and the Context Archive MCP server injected into agent profiles.

## System Overview

The gateway serves as a bridge between "Agent Space" (tools requesting models) and "Provider Space" (API endpoints). It is managed by the Electron main process or CLI launcher, supervising child runtime environments or running as a unified daemon process.

### Gateway Lifecycle and Entity Mapping

```mermaid
graph TD
    subgraph "Electron Main Process / CLI"
        GatewayService["GatewayService class [packages/core/src/gateway/application/gateway-service.ts]"]
        SpawnSupervisor["spawnGatewayProcess [packages/core/src/gateway/core-runtime/supervisor.ts]"]
    end

    subgraph "Gateway Service Runtime"
        HttpServer["Node.js Server [createServer]"]
        RequestPipeline["GatewayRequestPipeline [packages/core/src/gateway/request/pipeline.ts]"]
        RouterPlugin["ClaudeCodeRouterPlugin [packages/core/src/gateway/claude-code-router-plugin.ts]"]
    end

    subgraph "External Agents"
        ClaudeCode["Claude Code CLI"]
        Codex["Codex App/CLI"]
    end

    SpawnSupervisor -->|"spawns/configures"| HttpServer
    ClaudeCode -->|"sends requests to"| HttpServer
    HttpServer -->|"delegates to"| RequestPipeline
    RequestPipeline -->|"evaluates rules via"| RouterPlugin
```
**Sources:** [packages/core/src/gateway/application/gateway-service.ts:79-130](), [packages/core/src/gateway/core-runtime/supervisor.ts:52-102](), [packages/core/src/gateway/request/pipeline.ts:114-118]()

## Core Responsibilities

### Request Interception and Routing
The gateway listens for standard LLM API requests across multiple protocol shapes. It utilizes `GatewayRequestPipeline` to process request headers, normalize route targets, and dispatch calls upstream with support for fallback chains and dynamic credential pools [packages/core/src/gateway/request/pipeline.ts:1-1322]().

### Protocol Translation and Capabilities
CCR allows agents designed for one provider (e.g., Claude Code expecting Anthropic's `/v1/messages`) to communicate with diverse upstream backends (`openai_chat_completions`, `gemini_*`, etc.). The subsystem manages protocol adapters, request body rewrites, and streaming translation.

### Agent Profile Integration and MCP Subsystems
The gateway integrates closely with toolhub aggregators, web-search MCP integrations, and context archiving features, injecting appropriate server configurations and environment variables into agent runtimes.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Gateway Facade** | `GatewayService` [packages/core/src/gateway/application/gateway-service.ts:79]() | Main orchestration facade for HTTP services and sync workers |
| **Request Pipeline** | `GatewayRequestPipeline` [packages/core/src/gateway/request/pipeline.ts:114]() | Executes header normalization, model discovery, and upstream fetch |
| **Runtime Supervisor** | `spawnGatewayProcess` [packages/core/src/gateway/core-runtime/supervisor.ts:52]() | Manages isolated process spawns and IPC config handshakes |
| **Authentication** | `ApiKeyConfig` [packages/core/src/gateway/internal/shared.ts:45]() | Validates client-side access keys and rate windows |
| **Tracing** | `RawTraceSynchronizer` [packages/core/src/observability/raw-trace-sync.ts]() | Spools raw wire logs and manages usage accounting |

**Sources:** [packages/core/src/gateway/application/gateway-service.ts:79-130](), [packages/core/src/gateway/core-runtime/supervisor.ts:52-102](), [packages/core/src/gateway/request/pipeline.ts:114-118](), [packages/core/src/gateway/internal/shared.ts:45-53]()

## Request Lifecycle

The following diagram illustrates how a request flows through the request pipeline from arrival to upstream dispatch.

```mermaid
sequenceDiagram
    participant Agent as AI Agent (e.g. Claude Code)
    participant Srv as GatewayService [gateway-service.ts]
    participant Pipeline as GatewayRequestPipeline [pipeline.ts]
    participant Upstream as Upstream Provider

    Agent->>Srv: POST /v1/messages
    Srv->>Pipeline: handleRequest()
    Pipeline->>Pipeline: stripUntrustedCcrRouteHeaders()
    Pipeline->>Pipeline: reserveApiKeyLimits()
    Pipeline->>Pipeline: fetchUpstreamWithFallback()
    Pipeline->>Upstream: fetchWithSystemProxy()
    Upstream-->>Pipeline: Response Stream
    Pipeline-->>Agent: Translated Response / SSE Stream
```
**Sources:** [packages/core/src/gateway/application/gateway-service.ts:80-101](), [packages/core/src/gateway/request/pipeline.ts:114-1322](), [packages/core/src/gateway/upstream/executor.ts:1-100]()

## Key Features

*   **Unified or Isolated Runtimes:** Supports running requests within the main process daemon or spawning isolated child processes governed by IPC heartbeats and configuration timeouts [packages/core/src/gateway/core-runtime/supervisor.ts:26-30]().
*   **Multi-Provider Fallback & Credential Pools:** Automatically retries failed requests across model chains and rotates API credentials using resilient error classifiers [packages/core/src/gateway/upstream/executor.ts:1-100]().
*   **Comprehensive Observability:** Spools request logs, tracks token usage metrics, and synchronizes billing activity through dedicated background workers [packages/core/src/gateway/application/gateway-service.ts:113-128]().
*   **Built-In Proxy and MCP Tool Hub:** Intercepts system traffic via `undici` `ProxyAgent` wrappers and hosts local MCP servers for web search, browser automation, and context archives [packages/core/src/proxy/undici-proxy-agent.ts:1](), [packages/core/src/gateway/internal/shared.ts:120-132]().

**Sources:** [packages/core/src/gateway/core-runtime/supervisor.ts:26-30](), [packages/core/src/gateway/application/gateway-service.ts:113-128](), [packages/core/src/proxy/undici-proxy-agent.ts:1](), [packages/core/src/gateway/internal/shared.ts:120-132]()

---

# Page: Gateway Service Architecture

# Gateway Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/gateway/application/gateway-service.ts](packages/core/src/gateway/application/gateway-service.ts)
- [packages/core/src/gateway/auth/api-key-authorizer.ts](packages/core/src/gateway/auth/api-key-authorizer.ts)
- [packages/core/src/gateway/core-runtime/supervisor.ts](packages/core/src/gateway/core-runtime/supervisor.ts)
- [packages/core/src/gateway/http/request-handler.ts](packages/core/src/gateway/http/request-handler.ts)
- [packages/core/src/gateway/internal/shared.ts](packages/core/src/gateway/internal/shared.ts)
- [packages/core/src/gateway/request/pipeline.ts](packages/core/src/gateway/request/pipeline.ts)
- [packages/core/src/gateway/service.ts](packages/core/src/gateway/service.ts)
- [packages/core/src/proxy/undici-proxy-agent.ts](packages/core/src/proxy/undici-proxy-agent.ts)
- [packages/core/test/integration/gateway/profile-model-allowlist-http.test.mjs](packages/core/test/integration/gateway/profile-model-allowlist-http.test.mjs)
- [packages/core/test/unit/gateway/api-key-authorizer.test.mjs](packages/core/test/unit/gateway/api-key-authorizer.test.mjs)
- [packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs](packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs)
- [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs](packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs)

</details>



The Gateway Service is the core HTTP engine of Claude Code Router (CCR). It operates as a managed service that handles LLM request routing, protocol translation, authentication, and observability. It provides an OpenAI/Anthropic compatible interface for agent tools while managing complex upstream provider logic.

This is a parent page. For deep technical details on child subsystems, see:
- [Core Runtime Supervisor](#4.1.1) — covers `spawnGatewayProcess`, node runtime selection, IPC config handshake, auth token, config acceptance timeouts, health checks, and config compilation.
- [HTTP Layer and Error Handling](#4.1.2) — covers `http/io.ts`, body parsing, request-handler boundaries, window limiters, error-detail formatting, and upstream error surfacing.

## 1. Overview and Process Architecture

The `GatewayService` class manages the end-to-end lifecycle of the gateway facade [packages/core/src/gateway/application/gateway-service.ts:79-130](). CCR supports both unified (in-process) and isolated (child process) runtime modes depending on the execution environment and user configuration. When running in isolated mode, the core gateway runtime is spawned as a separate child process via `spawnGatewayProcess` to protect the main application from heavy LLM traffic spikes or runtime instability [packages/core/src/gateway/core-runtime/supervisor.ts:52-102]().

The service also includes probing for existing CCR gateway instances to prevent port conflicts, supporting graceful reload of runtime configuration through `gatewayRuntimeConfigRevision` [packages/core/src/gateway/application/gateway-service.ts:86]().

**Diagram: Gateway Service and Runtime Control Plane**

```mermaid
graph TB
    subgraph "Control Plane"
        GatewayService["GatewayService (gateway-service.ts)"]
        Handler["GatewayHttpRequestHandler (request-handler.ts)"]
    end

    subgraph "Runtime Supervisor"
        SpawnProc["spawnGatewayProcess (supervisor.ts)"]
        ChildProc["Node.js Gateway Process"]
    end

    subgraph "Request Processing"
        Pipeline["GatewayRequestPipeline (pipeline.ts)"]
    end

    GatewayService -->|"delegates HTTP"| Handler
    GatewayService -->|"spawns isolated"| SpawnProc
    SpawnProc -->|"creates IPC"| ChildProc
    Handler -->|"executes pipeline"| Pipeline
```

Sources: [packages/core/src/gateway/application/gateway-service.ts:79-130](), [packages/core/src/gateway/core-runtime/supervisor.ts:52-102](), [packages/core/src/gateway/http/request-handler.ts:40-53](), [packages/core/src/gateway/request/pipeline.ts:114-118]()

## 2. HTTP Server and Route Handlers

Incoming HTTP requests are intercepted by `GatewayHttpRequestHandler`, which provides routing boundaries for administrative endpoints, remote control operations, MCP integrations, and core LLM proxy paths [packages/core/src/gateway/http/request-handler.ts:40-53](). 

The `GatewayRequestPipeline` orchestrates the request lifecycle, handling header normalization, protocol adaptation, model discovery, plugin evaluations, and streaming upstream dispatches [packages/core/src/gateway/request/pipeline.ts:114-118]().

For detailed implementations of request boundary parsing, body serialization, and window limiting, see [HTTP Layer and Error Handling](#4.1.2).

**Diagram: HTTP Request Lifecycle**

```mermaid
sequenceDiagram
    participant Client as "Agent Client"
    participant RequestHandler as "GatewayHttpRequestHandler"
    participant Pipeline as "GatewayRequestPipeline"
    participant Upstream as "Upstream Provider"

    Client->>RequestHandler: "handleRequest(req, res)"
    RequestHandler->>RequestHandler: "authorize() & applyCors()"
    RequestHandler->>Pipeline: "proxyRequest()"
    Pipeline->>Upstream: "fetchUpstreamWithFallback()"
    Upstream-->>Pipeline: "SSE / JSON Stream"
    Pipeline-->>Client: "Surfaced Response"
```

Sources: [packages/core/src/gateway/http/request-handler.ts:54-127](), [packages/core/src/gateway/request/pipeline.ts:114-118]()

## 3. API Key Authorization and Limits

Security and rate enforcement across gateway endpoints are managed by `authorize` and `reserveApiKeyLimits` in the API key authorizer module [packages/core/src/gateway/auth/api-key-authorizer.ts:20-51, 117-162](). 

- **Authorization**: Validates tokens against persisted and configured API keys using constant-time comparisons (`timingSafeEqual`) to prevent timing attacks [packages/core/src/gateway/auth/api-key-authorizer.ts:35-41]().
- **WIF Token Exchange**: Provides a local OpenID/JWT bearer grant exchange path for clients like Claude Code via `exchangeClaudeCodeWifToken` [packages/core/src/gateway/auth/api-key-authorizer.ts:81-115]().
- **Limit Enforcement**: Tracks requests, token quotas, and image counts across configured time windows via window counters [packages/core/src/gateway/auth/api-key-authorizer.ts:117-162]().

Sources: [packages/core/src/gateway/auth/api-key-authorizer.ts:20-51](), [packages/core/src/gateway/auth/api-key-authorizer.ts:81-115](), [packages/core/src/gateway/auth/api-key-authorizer.ts:117-162]()

## 4. Child Pages

- **[Core Runtime Supervisor](#4.1.1)**: Deep-dive into process spawning, IPC handshakes, acceptance timeouts, and configuration compilation.
- **[HTTP Layer and Error Handling](#4.1.2)**: Detailed analysis of `http/io.ts`, body parsing, window limiters, and upstream error formatting.

---

# Page: Core Runtime Supervisor

# Core Runtime Supervisor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/gateway/application/gateway-service.ts](packages/core/src/gateway/application/gateway-service.ts)
- [packages/core/src/gateway/core-runtime/config-compiler.ts](packages/core/src/gateway/core-runtime/config-compiler.ts)
- [packages/core/src/gateway/core-runtime/supervisor.ts](packages/core/src/gateway/core-runtime/supervisor.ts)
- [packages/core/src/gateway/internal/shared.ts](packages/core/src/gateway/internal/shared.ts)
- [packages/core/src/gateway/request/pipeline.ts](packages/core/src/gateway/request/pipeline.ts)
- [packages/core/src/mcp/fusion-config.ts](packages/core/src/mcp/fusion-config.ts)
- [packages/core/src/proxy/undici-proxy-agent.ts](packages/core/src/proxy/undici-proxy-agent.ts)
- [packages/core/test/unit/agents/provider-plugin-runtime-identity.test.mjs](packages/core/test/unit/agents/provider-plugin-runtime-identity.test.mjs)
- [packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs](packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs)
- [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs](packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs)

</details>



The Core Runtime Supervisor manages the lifecycle, execution environment, IPC communication channels, and configuration translation for isolated core gateway processes. It is responsible for spawning child runtime instances, establishing secure token-based authentication via IPC handshakes, enforcing strict startup timeouts, and compiling user-facing application configuration into low-level gateway formats.

Sources: `[packages/core/src/gateway/core-runtime/supervisor.ts:1-182](), [packages/core/src/gateway/core-runtime/config-compiler.ts:1-51]()`

---

## 1. Node Runtime Selection and Process Spawning

When the gateway service boots under an isolated runtime mode, `spawnGatewayProcess()` resolves the appropriate Node.js executable path or Electron binary configured to run in Node execution mode (`ELECTRON_RUN_AS_NODE`). It provisions a child process using `node:child_process` with advanced IPC serialization enabled.

```mermaid
graph TD
    A["GatewayService"] -->|"calls"| B["spawnGatewayProcess()"]
    B -->|"resolves"| C["resolveGatewayNodeRuntime()"]
    B -->|"resolves"| D["resolveGatewayEntry()"]
    B -->|"builds env"| E["createGatewayProcessEnv()"]
    B -->|"spawns process"| F["child (ChildProcess)"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Core Runtime Process Spawning Pipeline*

Sources: `[packages/core/src/gateway/core-runtime/supervisor.ts:52-70]()`

---

## 2. IPC Configuration Handshake and Auth Token

Once the child process is active, the supervisor transmits the compiled runtime configuration alongside a unique authentication token (`coreAuthToken`) via IPC message passing (`gateway:start`). The child acknowledges this payload by emitting a `gateway:config-accepted` message, resolving the `configAccepted` promise.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        S["spawnGatewayProcess()"]
        M["monitorGatewayConfigAcceptance()"]
        C["child.send({type: 'gateway:start'})"]
        R["gateway:config-accepted"]
    end

    S -->|"invokes"| C
    C -->|"sends IPC payload"| F["Child Gateway Process"]
    F -->|"returns message"| R
    R -->|"triggers"| M
    M -->|"resolves"| P["configAccepted Promise"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: IPC Configuration Handshake Protocol*

Sources: `[packages/core/src/gateway/core-runtime/supervisor.ts:77-101](), [packages/core/src/gateway/core-runtime/supervisor.ts:117-166]()`

---

## 3. Configuration Acceptance Timeouts

To guard against hanging module loads or blocked event loops during bootstrap, the supervisor enforces an acceptance timeout window. This budget defaults to 30 seconds (`defaultGatewayConfigAcceptanceTimeoutMs`) and can be customized via the `CCR_GATEWAY_CONFIG_TIMEOUT_MS` environment variable.

Sources: `[packages/core/src/gateway/core-runtime/supervisor.ts:26-29](), [packages/core/src/gateway/core-runtime/supervisor.ts:104-115]()`

---

## 4. Health Checks and Process Lifecycle Monitoring

The supervisor tracks child exit codes, standard error streams, and stderr/stdout output limits (`gatewayChildOutputLimit`). Unhandled process terminations or failure signals during the startup phase trigger an error format utility (`formatCoreGatewayChildExit`) which aggregates stdout/stderr output for telemetry and logging.

Sources: `[packages/core/src/gateway/core-runtime/supervisor.ts:30-41](), [packages/core/src/gateway/core-runtime/supervisor.ts:144-177]()`

---

## 5. Config-Compiler Translation of AppConfig

The `compileCoreGatewayConfig()` function bridges user-facing application state (`AppConfig`) with the lower-level core gateway configuration schema. It normalizes provider credentials, filters disabled provider plugins, injects MCP tool artifacts, resolves virtual model profiles, and attaches sync headers for tracing and billing.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        AC["AppConfig"]
        CC["compileCoreGatewayConfig()"]
        PC["normalizeProviderProtocol()"]
        BT["fusionBuiltinToolArtifacts()"]
        RC["Record<string, unknown> (Core Config)"]
    end

    AC -->|"passed into"| CC
    CC -->|"normalizes protocols"| PC
    CC -->|"generates artifacts"| BT
    PC -->|"produces"| RC
    BT -->|"produces"| RC

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Configuration Compiler Translation Flow*

Sources: `[packages/core/src/gateway/core-runtime/config-compiler.ts:43-112]()`

---

# Page: HTTP Layer and Error Handling

# HTTP Layer and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/benchmark/request-body-routing.bench.mjs](packages/core/benchmark/request-body-routing.bench.mjs)
- [packages/core/src/gateway/features/cursor-compat.ts](packages/core/src/gateway/features/cursor-compat.ts)
- [packages/core/src/gateway/http/body.ts](packages/core/src/gateway/http/body.ts)
- [packages/core/src/gateway/http/error-detail.ts](packages/core/src/gateway/http/error-detail.ts)
- [packages/core/src/gateway/http/io.ts](packages/core/src/gateway/http/io.ts)
- [packages/core/src/gateway/limits/window-limiter.ts](packages/core/src/gateway/limits/window-limiter.ts)
- [packages/core/test/unit/gateway/error-detail.test.mjs](packages/core/test/unit/gateway/error-detail.test.mjs)
- [packages/core/test/unit/gateway/http-boundary.test.mjs](packages/core/test/unit/gateway/http-boundary.test.mjs)
- [packages/core/test/unit/gateway/routing-architecture.test.mjs](packages/core/test/unit/gateway/routing-architecture.test.mjs)

</details>



This page covers the core HTTP I/O utilities, request body parsing optimizations, request-handler boundaries, window limiters (rate limiting and token quotas), error-detail formatting, and upstream error surfacing implemented in the Claude Code Router (CCR) core gateway.

---

## 1. Request-Handler Boundaries and HTTP Utilities

The core gateway HTTP layer governs entry boundaries for incoming agent requests, stripping local authentication headers, handling security boundaries, and mapping incoming transport headers to internal context properties.

Client identity is resolved via `inferGatewayClient()`, which inspects explicit request headers (`x-ccr-client`, `x-client-name`), API key configurations, and user-agent strings (`inferClientFromUserAgent()`) to identify agents like Claude Code, Codex, or custom clients [packages/core/src/gateway/http/io.ts:10-60]().

Authentication tokens are extracted across multiple protocol-compatible headers via `readAuthToken()` [packages/core/src/gateway/http/io.ts:63-71](). Remote control operations support secure query-parameter token extraction via `readRemoteControlQueryAuthToken()` restricted exclusively to remote control routing paths [packages/core/src/gateway/http/io.ts:74-80]().

Incoming headers are sanitized via `forwardHeaders()` which consults a deny-list to strip hop-by-hop headers [packages/core/src/gateway/http/io.ts:83-93](). Local gateway auth headers and local observability headers are managed through `stripLocalGatewayAuthHeaders()` and `omitLocalObservabilityHeaders()` [packages/core/src/gateway/http/io.ts:96-109](). Upstream response headers are filtered through `filteredResponseHeaders()` to remove prohibited response controls [packages/core/src/gateway/http/io.ts:123-131]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IncomingAgentRequest"] --> B["ClientIdentityInference"]
        B --> C["TokenExtraction"]
        C --> D["HeaderSanitization"]
    end

    subgraph "CodeEntitySpace"
        E["IncomingMessage"] --> F["inferGatewayClient()"]
        F --> G["readAuthToken()"]
        G --> H["forwardHeaders()"]
        H --> I["filteredResponseHeaders()"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    Sources: packages/core/src/gateway/http/io.ts:10-131
```

Sources: `packages/core/src/gateway/http/io.ts`

---

## 2. High-Performance Request Body Parsing and Caching

To prevent redundant JSON serialization overhead during gateway routing and transformation passes, CCR implements an immutable request body parse cache backed by a `WeakMap` in `packages/core/src/gateway/http/body.ts` [packages/core/src/gateway/http/body.ts:7-30]().

- `parseJsonObjectCached(buffer)` parses an immutable request `Buffer` once and caches the resulting JavaScript object against the buffer reference. Subsequent reads return the cached object directly [packages/core/src/gateway/http/body.ts:13-30]().
- `takeJsonObject(buffer)` transfers ownership of the cached object to callers that need to mutate the request payload (such as router rewrites or protocol adapters), invalidating the cache entry so subsequent raw reads remain consistent [packages/core/src/gateway/http/body.ts:36-40]().
- `serializeJsonBody(body)` serializes objects into UTF-8 JSON buffers and pre-seeds the parse cache [packages/core/src/gateway/http/body.ts:60-65]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IncomingRawBuffer"] --> B["ImmutableParseCache"]
        B --> C["MutatingRewritePass"]
        C --> D["SerializedOutputBuffer"]
    end

    subgraph "CodeEntitySpace"
        E["Buffer"] --> F["parseJsonObjectCached()"]
        F --> G["takeJsonObject()"]
        G --> H["serializeJsonBody()"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    Sources: packages/core/src/gateway/http/body.ts:7-65
```

Sources: `packages/core/src/gateway/http/body.ts`

---

## 3. Window Limiters and Usage Tracking

The window limiter subsystem (`packages/core/src/gateway/limits/window-limiter.ts`) enforces rate limits, token quotas, and concurrency windows for client API keys [packages/core/src/gateway/limits/window-limiter.ts:1-30]().

- `limitRules()` evaluates request metrics against configured sliding windows, including requests-per-minute (`rpm`), requests-per-hour (`rph`), requests-per-day (`rpd`), tokens-per-minute (`tpm`), image counts (`ipm`), and token quotas (`quota`) [packages/core/src/gateway/limits/window-limiter.ts:13-30]().
- `readWindowCounter()` maintains sliding window execution counts with automatic expired counter pruning (`pruneExpiredCounters`) [packages/core/src/gateway/limits/window-limiter.ts:32-50]() [packages/core/src/gateway/limits/window-limiter.ts:98-104]().
- `estimateLimitUsage()` inspects POST bodies to approximate input character lengths, estimate input token counts (`Math.ceil(inputCharacters / 4)`), resolve output completion tokens, and count image attachments prior to upstream dispatch [packages/core/src/gateway/limits/window-limiter.ts:52-82]().

Sources: `packages/core/src/gateway/limits/window-limiter.ts`

---

## 4. Upstream Error Surfacing and Aggregate-Error Enrichment

When all provider fallback attempts fail, the core gateway responds with an aggregate error (`error.attempts`) detailing per-provider failures [packages/core/src/gateway/http/error-detail.ts:1-18](). Because many coding agents (such as Claude Code) only render `error.message`, specific root causes like `429 Throttling` or `403 Model access denied` would otherwise be swallowed behind generic wrapper messages [packages/core/src/gateway/http/error-detail.ts:4-10]().

- `appendAggregateErrorAttemptSummary(text)` intercepts serialized JSON payloads, parses per-attempt error structures, and appends a compact summary string (capped at `attemptCountLimit = 8` and `attemptMessageLimit = 200` characters per attempt) to `error.message` [packages/core/src/gateway/http/error-detail.ts:20-74]().
- `extractAttemptDetailMessage()` inspects inner attempt details, decoding structured JSON attributes (`code`, `type`, `message`) or parsing SSE error frames (`details.raw`) when upstream providers return streaming errors [packages/core/src/gateway/http/error-detail.ts:122-172]().
- `shouldBufferAggregateErrorBody(responseHeaders)` determines whether an upstream error response is eligible for buffering and enrichment based on content-type and bounded body size (`maxAggregateErrorDetailBodyBytes = 262_144`) [packages/core/src/gateway/http/error-detail.ts:40-41]() [packages/core/src/gateway/http/error-detail.ts:189-196]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AggregateProviderFailure"] --> B["ExtractAttemptDetails"]
        B --> C["FormatAttemptSummary"]
        C --> D["EnrichErrorMessage"]
    end

    subgraph "CodeEntitySpace"
        E["AggregateErrorPayload"] --> F["extractAttemptDetailMessage()"]
        F --> G["formatAttemptSummaries()"]
        G --> H["appendAggregateErrorAttemptSummary()"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    Sources: packages/core/src/gateway/http/error-detail.ts:20-172
```

Sources: `packages/core/src/gateway/http/error-detail.ts`

---

## 5. Logging and Diagnostic Formatting

Upstream request failures and underlying networking exceptions are formatted for administrative inspection via `formatUpstreamErrorForLog()` [packages/core/src/gateway/http/io.ts:149-179]().

- `collectErrorChain()` traverses nested error causes up to a maximum depth of 6 while preventing circular references [packages/core/src/gateway/http/io.ts:189-196]().
- Diagnostic attributes such as `code`, `errno`, `syscall`, error phase (`inferUpstreamErrorPhase`), attempt counts, fallback failures, retry delays, and elapsed execution times are extracted and formatted into structured log lines [packages/core/src/gateway/http/io.ts:153-178]().
- Credential values within error messages are redacted via `redactUpstreamCredentialValues()` before being emitted to stdout or log persistence stores [packages/core/src/gateway/http/io.ts:156-157]().

Sources: `packages/core/src/gateway/http/io.ts`

---

# Page: Request Routing Pipeline

# Request Routing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/gateway/application/gateway-service.ts](packages/core/src/gateway/application/gateway-service.ts)
- [packages/core/src/gateway/claude-code-router-plugin.ts](packages/core/src/gateway/claude-code-router-plugin.ts)
- [packages/core/src/gateway/core-runtime/supervisor.ts](packages/core/src/gateway/core-runtime/supervisor.ts)
- [packages/core/src/gateway/features/anthropic-response-model.ts](packages/core/src/gateway/features/anthropic-response-model.ts)
- [packages/core/src/gateway/internal/clock.ts](packages/core/src/gateway/internal/clock.ts)
- [packages/core/src/gateway/internal/shared.ts](packages/core/src/gateway/internal/shared.ts)
- [packages/core/src/gateway/request/pipeline.ts](packages/core/src/gateway/request/pipeline.ts)
- [packages/core/src/gateway/upstream/executor.ts](packages/core/src/gateway/upstream/executor.ts)
- [packages/core/src/proxy/undici-proxy-agent.ts](packages/core/src/proxy/undici-proxy-agent.ts)
- [packages/core/test/unit/gateway/anthropic-response-model.test.mjs](packages/core/test/unit/gateway/anthropic-response-model.test.mjs)
- [packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs](packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs)
- [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs](packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs)
- [packages/core/test/unit/gateway/router-builtins.test.mjs](packages/core/test/unit/gateway/router-builtins.test.mjs)
- [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs](packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs)
- [packages/core/test/unit/gateway/upstream-executor.test.mjs](packages/core/test/unit/gateway/upstream-executor.test.mjs)

</details>



This page details the implementation of the `GatewayRequestPipeline` (`packages/core/src/gateway/request/pipeline.ts`), which acts as the core gateway interceptor handling incoming HTTP requests across all protocol endpoints. The pipeline manages header normalization, compatibility adaptations, model discovery, plugin routing, upstream dispatch, streaming responses, and telemetry.

---

## Purpose and Scope

The `GatewayRequestPipeline` orchestrates the complete lifecycle of a client request arriving at the local gateway. It coordinates between protocol validation, agent profile enforcement, plugin rule evaluations via `ClaudeCodeRouterPlugin`, upstream proxying via `fetchUpstreamWithFallback`, and observability logging.

The pipeline ensures that:
- Untrusted internal routing headers are stripped before processing [packages/core/src/gateway/request/pipeline.ts:96-112]().
- Compatibility layers adapt requests for distinct vendor expectations (such as Cursor or Codex adapters) [packages/core/src/gateway/request/pipeline.ts:29-35]().
- Model discovery and catalog requests are intercepted and served locally [packages/core/src/gateway/request/pipeline.ts:39-40]().
- Routing decisions are processed through `ClaudeCodeRouterPlugin` [packages/core/src/gateway/request/pipeline.ts:12-62]().
- Upstream attempts apply credential pools, fallbacks, and retry policies [packages/core/src/gateway/upstream/executor.ts:48-50]().
- Stream metrics and request logs capture telemetry asynchronously [packages/core/src/gateway/request/pipeline.ts:7-11]().

Sources: [packages/core/src/gateway/request/pipeline.ts:1-114](), [packages/core/src/gateway/claude-code-router-plugin.ts:62-69]()

---

## Pipeline Architecture & Execution Flow

The request pipeline processes incoming connections through a strict sequence of validation, transformation, routing, dispatch, and telemetry phases.

Title: Gateway Request Pipeline Flow
```mermaid
graph TB
    Incoming["Incoming HTTP Request<br/>(IncomingMessage, ServerResponse)"]
    Normalize["Header Normalization<br/>stripUntrustedCcrRouteHeaders()"]
    Compat["Compatibility Layer<br/>adaptRouteRequestBody()"]
    Discovery{"Model Discovery Path?"}
    ServeModels["Serve Gateway Models<br/>createGatewayModelsResponse()"]
    PluginRouting["Plugin Routing Engine<br/>ClaudeCodeRouterPlugin.routeRequest()"]
    UpstreamDispatch["Upstream Dispatcher<br/>fetchUpstreamWithFallback()"]
    StreamingTelemetry["Streaming & Telemetry<br/>recordGatewayRequestLog()"]

    Incoming --> Normalize
    Normalize --> Compat
    Compat --> Discovery
    Discovery -->|Yes| ServeModels
    Discovery -->|No| PluginRouting
    ServeModels --> StreamingTelemetry
    PluginRouting --> UpstreamDispatch
    UpstreamDispatch --> StreamingTelemetry
```

Sources: [packages/core/src/gateway/request/pipeline.ts:96-112](), [packages/core/src/gateway/request/pipeline.ts:29-40](), [packages/core/src/gateway/claude-code-router-plugin.ts:62-69](), [packages/core/src/gateway/upstream/executor.ts:48-50]()

---

## Phase 1: Header Normalization and Security

When an HTTP request enters the gateway, the pipeline inspects and normalizes headers to secure internal routing paths and filter untrusted inputs.

### Untrusted Header Stripping
The function `stripUntrustedCcrRouteHeaders` iterates over reserved CCR route header identifiers (such as `x-ccr-route-*` and diagnostics headers) and removes them from incoming headers if they originate from untrusted client callers [packages/core/src/gateway/request/pipeline.ts:96-112](). This prevents client injection of mock routing decisions or forced upstream provider bypasses.

Sources: [packages/core/src/gateway/request/pipeline.ts:96-112](), [packages/core/src/gateway/core-runtime/router-plugin-contract.ts:56-62]()

---

## Phase 2: Compatibility Layers and Protocol Adapters

Different coding clients (Claude Code, Cursor, Codex, OpenCode) format chat messages, tool choices, and system instructions differently. The compatibility layer standardizes these variations before routing.

- **Protocol Adapters**: `adaptRouteRequestBody` transforms incoming wire payloads into a canonical representation expected by the router and downstream providers [packages/core/src/gateway/request/pipeline.ts:29]().
- **Cursor Compatibility**: `prepareCursorOpenAICompatChatBody` adjusts OpenAI-compatible requests coming from Cursor clients [packages/core/src/gateway/request/pipeline.ts:35]().
- **Context Archive**: Features like `prepareContextArchiveToolContinuationRequest` inject continuation state when context window compaction is active [packages/core/src/gateway/request/pipeline.ts:25-27]().

Sources: [packages/core/src/gateway/request/pipeline.ts:25-35](), [packages/core/src/routing/protocol-adapter.ts:1-30]()

---

## Phase 3: Model Discovery Interception

Before executing full route resolution or dispatching to external providers, the pipeline checks whether the request targets model discovery endpoints (such as `/v1/models` or Claude CLI bootstrap routes) [packages/core/src/gateway/request/pipeline.ts:39-40]().

If `shouldServeGatewayModelsResponse` evaluates to true, the pipeline short-circuits upstream dispatch and returns a generated JSON catalog via `createGatewayModelsResponse`, incorporating active provider models, 1M context variants, and enabled MCP capabilities [packages/core/src/gateway/request/pipeline.ts:39]().

Sources: [packages/core/src/gateway/request/pipeline.ts:39-40](), [packages/core/src/gateway/features/model-discovery.ts:1-50]()

---

## Phase 4: Plugin Routing Engine

Requests that are not intercepted by discovery are passed to the `ClaudeCodeRouterPlugin` instance via `routeRequest` [packages/core/src/gateway/claude-code-router-plugin.ts:62-69]().

Title: Plugin Routing Code Entity Mapping
```mermaid
graph LR
    Pipeline["GatewayRequestPipeline<br/>request/pipeline.ts"] --> Plugin["ClaudeCodeRouterPlugin<br/>claude-code-router-plugin.ts"]
    Plugin --> Enrich["applyAgentRequestEnrichers()<br/>request-enricher.ts"]
    Plugin --> Custom["resolveCustomRoute()<br/>Custom Router Script"]
    Plugin --> Compiled["resolveConfiguredRouteDecision()<br/>config-compiler.ts"]
    Compiled --> Engine["RoutePolicyEngine<br/>policy-engine.ts"]
```

### Routing Sub-steps within the Plugin:
1. **Agent Enrichment**: Injects tool descriptions and extracts subagent model tags (`CCR-SUBAGENT-MODEL`) [packages/core/src/gateway/claude-code-router-plugin.ts:78-88]().
2. **Custom Router Execution**: If `CUSTOM_ROUTER_PATH` is configured, executes external JavaScript code to override routing [packages/core/src/gateway/claude-code-router-plugin.ts:94-105]().
3. **Compiled Rule Resolution**: Evaluates `resolveConfiguredRouteDecision` against user-defined `RouterRule` objects and policy engines [packages/core/src/gateway/claude-code-router-plugin.ts:117-121]().

Sources: [packages/core/src/gateway/request/pipeline.ts:12-62](), [packages/core/src/gateway/claude-code-router-plugin.ts:62-125]()

---

## Phase 5: Upstream Dispatch and Credential Pools

Once a target model and provider are decided, the pipeline delegates upstream transmission to `fetchUpstreamWithFallback` [packages/core/src/gateway/upstream/executor.ts:48]().

Title: Upstream Dispatch & Fallback Execution
```mermaid
graph TB
    Plan["createExecutionPlan()<br/>execution-plan.ts"] --> Attempt["prepareUpstreamCredentialAttempt()<br/>credential-pool.ts"]
    Attempt --> Fetch["fetchWithSystemProxy()<br/>system-proxy-fetch.ts"]
    Fetch --> StatusCheck{"HTTP Status & Retry Policy"}
    StatusCheck -->|Success| Complete["Stream / Return Response"]
    StatusCheck -->|Retryable Error| Record["recordProviderCredentialOutcome()<br/>credential-pool.ts"]
    Record --> FallbackCheck{"Fallback Available?"}
    FallbackCheck -->|Yes| Attempt
    FallbackCheck -->|No| Fail["UpstreamRequestError"]
```

### Upstream Execution Features:
- **Capability Routing**: `applyProviderCapabilityRouting` translates protocol-specific headers and model selectors before hitting the network [packages/core/src/gateway/upstream/executor.ts:32-64]().
- **Credential Rotation**: Manages active provider keys, tracks rate limits, and triggers cooldown state via `recordProviderCredentialOutcome` [packages/core/src/gateway/request/pipeline.ts:31]().
- **Fallback Chains**: Evaluates fallback modes (`retry`, `model-chain`) upon encountering retryable HTTP statuses (e.g. 429, 503) or network timeouts [packages/core/src/gateway/upstream/executor.ts:21-23]().

Sources: [packages/core/src/gateway/upstream/executor.ts:32-64](), [packages/core/src/gateway/upstream/executor.ts:48-50](), [packages/core/src/providers/credential-pool.ts:1-30]()

---

## Phase 6: Streaming and Telemetry

After receiving an upstream response, the pipeline handles streaming transformations and captures request telemetry.

- **Stream Metering**: `createStreamExperienceMeter` tracks time-to-first-token (TTFT), token generation speed, and stream completion metrics [packages/core/src/gateway/request/pipeline.ts:64]().
- **Request Logging**: `recordGatewayRequestLog` persists request/response metadata, routed model attributes, and cost estimations into the SQLite request log store [packages/core/src/gateway/request/pipeline.ts:7-9]().
- **Usage Capture**: `recordGatewayUsageCapture` attributes consumed tokens and costs back to specific user API keys and provider accounts [packages/core/src/gateway/request/pipeline.ts:11]().

Sources: [packages/core/src/gateway/request/pipeline.ts:7-11](), [packages/core/src/observability/request-log-store.ts:1-30](), [packages/core/src/usage/store.ts:1-30]()

---

# Page: Provider Protocols and Capability Routing

# Provider Protocols and Capability Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/agents/local-providers/shared.ts](packages/core/src/agents/local-providers/shared.ts)
- [packages/core/src/agents/request-enricher.ts](packages/core/src/agents/request-enricher.ts)
- [packages/core/src/gateway/core-runtime/responses-session-affinity.ts](packages/core/src/gateway/core-runtime/responses-session-affinity.ts)
- [packages/core/src/gateway/core-runtime/responses-tool-strictness.ts](packages/core/src/gateway/core-runtime/responses-tool-strictness.ts)
- [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts](packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts)
- [packages/core/src/providers/probe.ts](packages/core/src/providers/probe.ts)
- [packages/core/src/routing/config-compiler.ts](packages/core/src/routing/config-compiler.ts)
- [packages/core/src/routing/contracts.ts](packages/core/src/routing/contracts.ts)
- [packages/core/src/routing/execution-plan.ts](packages/core/src/routing/execution-plan.ts)
- [packages/core/src/routing/failure-classifier.ts](packages/core/src/routing/failure-classifier.ts)
- [packages/core/src/routing/policy-engine.ts](packages/core/src/routing/policy-engine.ts)
- [packages/core/src/routing/protocol-adapter.ts](packages/core/src/routing/protocol-adapter.ts)
- [packages/core/test/integration/gateway/opencode-go-local-provider.test.mjs](packages/core/test/integration/gateway/opencode-go-local-provider.test.mjs)
- [packages/core/test/unit/gateway/gateway-billing-sync.test.mjs](packages/core/test/unit/gateway/gateway-billing-sync.test.mjs)
- [packages/core/test/unit/gateway/responses-session-affinity.test.mjs](packages/core/test/unit/gateway/responses-session-affinity.test.mjs)
- [packages/core/test/unit/gateway/responses-tool-strictness.test.mjs](packages/core/test/unit/gateway/responses-tool-strictness.test.mjs)
- [packages/core/test/unit/providers/opencode-session.test.mjs](packages/core/test/unit/providers/opencode-session.test.mjs)
- [packages/core/test/unit/providers/provider-probe.test.mjs](packages/core/test/unit/providers/provider-probe.test.mjs)

</details>



The Gateway Service acts as a protocol-agnostic translation layer. It bridges the gap between client-side requests (primarily from AI agents like Claude Code, Codex, and ZCode) and upstream LLM providers that may use varying API specifications. This page details how CCR translates between protocols, sanitizes headers, enforces session affinity and tool strictness, applies capability-based routing, and manages upstream request lifecycles with fallback, retry logic, and credential pools.

## Protocol Translation and Gateway Boundary Hooks

The Gateway system normalizes incoming requests into a format suitable for the target provider. CCR supports several key protocols: `openai_responses`, `openai_chat_completions`, `anthropic_messages`, `gemini_generate_content`, and `gemini_interactions` [packages/core/src/contracts/app.ts:112-117](). 

As requests cross the gateway boundary, dedicated runtime plugins handle transformation, session state injection, and tool schema adjustments before the request reaches the upstream fetch layer.

```mermaid
graph TD
    Incoming["IncomingAgentRequest"] --> Sanitizer["sanitizeUpstreamProviderHeaders()"]
    Sanitizer --> ProtocolAdapter["protocolAdapter.transformRequest()"]
    ProtocolAdapter --> Affinity["applyResponsesSessionAffinity()"]
    Affinity --> Strictness["applyResponsesToolStrictness()"]
    Strictness --> UpstreamFetch["fetchWithSystemProxy()"]

    subgraph "Code Entities"
        Sanitizer
        ProtocolAdapter
        Affinity
        Strictness
        UpstreamFetch
    end
```

Sources: [packages/core/src/contracts/app.ts:112-117](), [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:117-170](), [packages/core/src/gateway/core-runtime/responses-session-affinity.ts:39-71](), [packages/core/src/gateway/core-runtime/responses-tool-strictness.ts:27-54]()

## Upstream Header Sanitization and Session Affinity

When forwarding requests to upstream providers, CCR strips internal gateway routing, authentication, and telemetry metadata while preserving necessary provider credentials and custom headers [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:117-125]().

### Header Sanitization and Merging
- **CCR Routing Removal**: Headers matching `x-ccr-*`, `x-auth-api-key-id`, and `x-auth-sub` are stripped from outgoing requests [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:34-45]().
- **Client Header Restoration**: `mergeUpstreamProviderHeaders` combines client-supplied headers with upstream requirements while ensuring transport and proxy metadata do not leak across boundaries [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:133-170]().
- **OpenCode Session Normalization**: OpenCode Go requests sanitize session identifiers via `sanitizeOpenCodeSessionHeaderValue` to ensure values are header-safe and within length limits `[packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:79-91]()`.

### Responses Session Affinity
For providers using the OpenAI Responses protocol (excluding Codex endpoints), `applyResponsesSessionAffinity` copies the Claude Code session identity (`x-claude-code-session-id`, `x-claude-session-id`, or `metadata.user_id`) onto outbound `prompt_cache_key` and `metadata.user_id` fields [packages/core/src/gateway/core-runtime/responses-session-affinity.ts:39-71](). This ensures multi-channel upstreams hash session turns consistently without breaking encrypted content continuations.

Sources: [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:34-170](), [packages/core/src/gateway/core-runtime/responses-session-affinity.ts:39-104]()

## Tool Strictness and Capability Adaptation

OpenAI Responses treats an omitted `strict` parameter as an instruction to enforce strict tool schemas. Because Claude Code tools leave `strict` unset, optional fields can cause upstream validation errors.

### Tool Strictness Stamping
The `applyResponsesToolStrictness` function inspects converted Anthropic requests targeting `openai_responses` and forces omitted `strict` parameters to `false` for function tools [packages/core/src/gateway/core-runtime/responses-tool-strictness.ts:27-54]().

```mermaid
graph TD
    A["IncomingToolDefinition"] --> B{"Is OpenAI Responses & Converted from Anthropic?"}
    B -- "Yes" --> C["Inspect Tool List / Namespaces"]
    C --> D{"Is 'strict' undefined?"}
    D -- "Yes" --> E["Set strict: false"]
    D -- "No" --> F["Preserve Explicit Strictness"]
    B -- "No" --> G["Pass Through Unchanged"]

    subgraph "Code Entities"
        C -->|Executed by| H["stampTools()"]
        D -->|Executed by| I["stampTool()"]
    end
```

Sources: [packages/core/src/gateway/core-runtime/responses-tool-strictness.ts:27-89]()

## Capability Routing and Model Catalog

CCR uses a model catalog to understand technical limits and features. This metadata allows the router to make decisions regarding context window management and feature availability (e.g., vision or tool use).

### Model Discovery for Claude Code
CCR implements a discovery mechanism that allows Claude Code to "see" available models through the gateway via `CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY_ENV` [packages/core/src/config/config.ts:7-7]().

### Fusion and Virtual Models
Virtual models combine base models with capabilities like vision or web search. The `normalizeCoreGatewayVirtualModelProfiles` function resolves these virtual models to specific provider selectors [tests/main/gateway-virtual-models.test.mjs:23-24]().

| Feature | Code Entity / Implementation |
| :--- | :--- |
| **Fusion Vision** | `BUILTIN_FUSION_VISION_TOOL_NAME` [packages/core/src/contracts/app.ts:109-109]() |
| **Web Search** | `BUILTIN_FUSION_WEB_SEARCH_TOOL_NAME` [packages/core/src/contracts/app.ts:110-110]() |
| **Fusion Server** | `BUILTIN_FUSION_TOOL_SERVER_NAME` [packages/core/src/contracts/app.ts:108-108]() |
| **Tool Loop** | `VirtualModelExecutionMode` ("tool_loop") [packages/ui/src/pages/home/shared/types.ts:231-231]() |

Sources: [packages/core/src/contracts/app.ts:108-110](), [tests/main/gateway-virtual-models.test.mjs:26-82]()

## Upstream Fetch, Credential Pools, and Retry Logic

Request execution handles actual HTTP communication with upstream providers, credential rotation, and error handling.

### Upstream Configuration and Credential Pools
Upstream attempts use `GatewayProviderConfig`, which contains `api_base_url`, credentials, and protocol type [packages/core/src/contracts/app.ts:119-142](). Credential pools allow automatic rotation across multiple API keys or tokens upon encountering rate limits (HTTP 429) or authentication failures.

| Feature | Implementation Detail |
| :--- | :--- |
| **Credential Chain** | Managed via `ProviderCredentialConfig` [packages/core/src/contracts/app.ts:158-170]() |
| **System Proxy** | Integrated via `fetchWithSystemProxy` [packages/core/src/providers/account-service.ts:8-8]() |
| **Retry Logic** | Configured via `RouterFallbackConfig` [packages/core/src/config/config.ts:44-45]() |
| **Max Retries** | Governed by `ROUTER_FALLBACK_MAX_RETRY_COUNT` [packages/core/src/config/config.ts:7-7]() |

### Fallback Execution Flow

```mermaid
sequenceDiagram
    participant G as "GatewayService"
    participant R as "RouterConfig"
    participant U as "Upstream Provider"

    G->>R: Evaluate RouterRule
    R-->>G: Primary Model + RouterFallbackConfig
    G->>U: Attempt 1 (Primary Credential/Model)
    U-->>G: 429 Too Many Requests / 500 Error
    G->>G: Check RouterFallbackMode & Rotate Credential Pool
    G->>U: Attempt 2 (Fallback Model or Rotated Credential)
    U-->>G: 200 OK (Stream)
    G-->>G: recordGatewayRequestLog
```

Sources: [packages/core/src/config/config.ts:43-51](), [packages/core/src/contracts/app.ts:119-142]()

## Protocol Probing

Before a provider is fully active, CCR uses protocol probing to verify connectivity and compatibility. The function `isProviderProtocolEndpointSupportedForProbe` [packages/core/src/providers/probe.ts:9-9]() determines if an endpoint supports a specific protocol based on HTTP status codes and response messages.

- **Status Handling**: Treat HTTP 400 validation errors as protocol support [tests/main/provider-probe.test.mjs:46-57]().
- **Auth Discrimination**: Rejects generic auth errors for specific protocols (e.g., Gemini 403 vs Anthropic 401) [tests/main/provider-probe.test.mjs:11-35]().
- **URL Normalization**: Uses `parseProviderBaseUrl` [packages/core/src/providers/url.ts:14-14]() to generate probe candidates for OpenAI (`/v1`) and Anthropic prefixes [packages/core/src/providers/url.ts:31-37]().

Sources: [packages/core/src/providers/probe.ts:9-9](), [tests/main/provider-probe.test.mjs:11-80](), [packages/core/src/providers/url.ts:14-49]()

## Account Monitoring and Meters

CCR tracks provider account status through a system of connectors and meters.

- **Connectors**: Support `standard`, `http-json`, and `plugin` types [packages/core/src/contracts/app.ts:173-173]().
- **Meters**: Track `balance`, `subscription`, `quota`, `tokens`, and `requests` [packages/core/src/contracts/app.ts:175-175]().
- **New API Support**: Automatically detects "New API" providers via headers like `x-new-api-version` [packages/core/src/providers/new-api.ts:6-10]() and configures a `quota` meter [packages/core/src/providers/new-api.ts:17-44]().

```mermaid
graph LR
    subgraph "ProviderAccountConnector (http-json)"
        A["fetchJson(endpoint)"] --> B["Parser (new-api-key-usage)"]
        B --> C["Mapping (JSONPath)"]
        C --> D["ProviderAccountMeter (quota)"]
    end
    D --> E["ProviderAccountSnapshot"]
```

Sources: [packages/core/src/contracts/app.ts:172-214](), [packages/core/src/providers/new-api.ts:8-44](), [packages/core/src/providers/account-service.ts:125-179]()

---

# Page: Proxy Mode and Network Capture

# Proxy Mode and Network Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/contracts/ipc-channels.ts](packages/core/src/contracts/ipc-channels.ts)
- [packages/core/src/gateway/application/gateway-service.ts](packages/core/src/gateway/application/gateway-service.ts)
- [packages/core/src/gateway/core-runtime/supervisor.ts](packages/core/src/gateway/core-runtime/supervisor.ts)
- [packages/core/src/gateway/internal/shared.ts](packages/core/src/gateway/internal/shared.ts)
- [packages/core/src/gateway/request/pipeline.ts](packages/core/src/gateway/request/pipeline.ts)
- [packages/core/src/media/contracts.ts](packages/core/src/media/contracts.ts)
- [packages/core/src/media/executors.ts](packages/core/src/media/executors.ts)
- [packages/core/src/proxy/undici-proxy-agent.ts](packages/core/src/proxy/undici-proxy-agent.ts)
- [packages/core/src/web/management-server.ts](packages/core/src/web/management-server.ts)
- [packages/core/test/integration/gateway/gateway-client-disconnect.test.mjs](packages/core/test/integration/gateway/gateway-client-disconnect.test.mjs)
- [packages/core/test/integration/mcp/grok-media-service.test.mjs](packages/core/test/integration/mcp/grok-media-service.test.mjs)
- [packages/core/test/support/loopback-listener.mjs](packages/core/test/support/loopback-listener.mjs)
- [packages/core/test/unit/agents/codex-media-preview-bridge.test.mjs](packages/core/test/unit/agents/codex-media-preview-bridge.test.mjs)
- [packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs](packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs)
- [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs](packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs)
- [packages/core/test/unit/media/media-executor-download.test.mjs](packages/core/test/unit/media/media-executor-download.test.mjs)
- [packages/electron/src/main/ipc.ts](packages/electron/src/main/ipc.ts)
- [packages/electron/src/main/main-app.ts](packages/electron/src/main/main-app.ts)
- [packages/electron/src/main/preload.ts](packages/electron/src/main/preload.ts)
- [packages/ui/src/types/electron.d.ts](packages/ui/src/types/electron.d.ts)
- [packages/ui/src/web-client-bridge.ts](packages/ui/src/web-client-bridge.ts)

</details>



This page details the proxy service architecture in Claude Code Router (CCR), covering Man-in-the-Middle (MITM) traffic interception, system-wide proxy integration via `undici` `ProxyAgent`, Certificate Authority (CA) lifecycle management, network capture mechanisms, and the Networking UI view.

## Proxy Service Architecture and Undici Integration

The proxy service (`proxyService`) provides the infrastructure required to intercept, inspect, and route network traffic from AI agents or external applications that do not support explicit base URL configuration. Under the hood, CCR integrates with `undici`'s `ProxyAgent` and utility helpers like `fetchWithSystemProxy` to direct traffic securely through local or upstream proxies.

**Diagram: Proxy Service Code Entity Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS_App["AI Agent Client"]
        NS_Proxy["Proxy Interceptor"]
        NS_Fetch["System Fetch Utility"]
    end

    subgraph "CodeEntitySpace"
        CE_ProxySvc["proxyService<br/>packages/electron/src/main/ipc.ts"]
        CE_FetchSys["fetchWithSystemProxy<br/>packages/core/src/gateway/core-runtime/supervisor.ts"]
        CE_ProxyAgent["ProxyAgent<br/>packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs"]
    end

    NS_App --> CE_ProxySvc
    NS_Proxy --> CE_FetchSys
    NS_Fetch --> CE_ProxyAgent
```

Sources: [packages/electron/src/main/ipc.ts:48-48](), [packages/core/src/gateway/core-runtime/supervisor.ts:17-17](), [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs:56-58]()

## CA Certificate Management and Security

To decrypt and inspect HTTPS traffic, CCR operates as a local Certificate Authority. The application generates and maintains a private root CA stored securely in the configuration directory (`PROXY_CA_CERT_FILE`).

- **Certificate Initialization**: `ensureProxyCertificateAuthority` handles the generation and verification of the local CA certificate on startup [packages/electron/src/main/ipc.ts:47-47]().
- **macOS Trust Integration**: On macOS, desktop integration prompts the user for administrator privileges via `requestMacosCertificateInstallPermission` to install the certificate into the system keychain [packages/electron/src/main/main-app.ts:131-145]().
- **Status Tracking**: IPC channels expose status methods (`appGetProxyCertificateStatus`, `appInstallProxyCertificate`, `appRevealProxyCertificate`) to allow the React renderer to query and update trust state [packages/core/src/contracts/ipc-channels.ts:21-57]().

Sources: [packages/electron/src/main/ipc.ts:25-47](), [packages/electron/src/main/main-app.ts:131-145](), [packages/core/src/contracts/ipc-channels.ts:21-57]()

## System Proxy Integration via Undici ProxyAgent

When proxy mode is active, CCR configures network dispatches using `undici` transport primitives. The preload script configures custom `Agent` and `ProxyAgent` instances to handle timeouts (`headersTimeout`, `bodyTimeout`) and bypass configurations (`NO_PROXY`) [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs:50-60]().

| Parameter / Option | Description |
| :--- | :--- |
| `CCR_UPSTREAM_PROXY_URL` | Specifies the proxy endpoint targeted by `ProxyAgent` [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs:51-51](). |
| `NO_PROXY` | Comma-separated list of domains or IP literals bypassed by the proxy agent [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs:53-53](). |
| `CCR_UPSTREAM_TIMEOUT_MS` | Configures `headersTimeout` and `bodyTimeout` across both direct and proxied dispatches [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs:37-38]() |

Sources: [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs:30-73]()

## Network Capture and the Networking View

The Networking view in the React UI relies on in-memory buffers exposed through dedicated IPC channels. Intercepted exchanges are cataloged into snapshots containing request/response metadata and payloads.

**Diagram: Network Capture IPC Data Flow**
```mermaid
sequenceDiagram
    participant UI as "React Renderer UI"
    participant IPC as "ipcMain (packages/electron/src/main/ipc.ts)"
    participant Proxy as "proxyService"
    participant Snapshot as "ProxyNetworkSnapshot"

    UI->>IPC: "invoke(IPC_CHANNELS.appGetProxyNetworkCaptures)"
    IPC->>Proxy: "getProxyNetworkCaptures()"
    Proxy-->>Snapshot: "Fetch internal capture ring buffer"
    Snapshot-->>UI: "Return ProxyNetworkSnapshot"
```

Sources: [packages/electron/src/main/ipc.ts:48-48](), [packages/core/src/contracts/ipc-channels.ts:22-64](), [packages/ui/src/types/electron.d.ts:72-73]()

### Data Contracts
- `ProxyNetworkSnapshot`: Contains the collection of recent network exchanges and buffer states [packages/ui/src/types/electron.d.ts:72-73]().
- `appClearProxyNetworkCaptures`: IPC handler used to flush the capture buffer [packages/core/src/contracts/ipc-channels.ts:64-64]().

Sources: [packages/core/src/contracts/ipc-channels.ts:22-64](), [packages/ui/src/types/electron.d.ts:72-73]()

---

# Page: MCP Integration and ToolHub

# MCP Integration and ToolHub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/run-tests.mjs](build/run-tests.mjs)
- [build/test.mjs](build/test.mjs)
- [docs/src/content/docs/en/configuration/toolhub.md](docs/src/content/docs/en/configuration/toolhub.md)
- [docs/src/content/docs/zh/configuration/toolhub.md](docs/src/content/docs/zh/configuration/toolhub.md)
- [extension/chrome/README.md](extension/chrome/README.md)
- [packages/core/src/agents/claude-code/environment.ts](packages/core/src/agents/claude-code/environment.ts)
- [packages/core/src/mcp/fusion-vision-mcp.ts](packages/core/src/mcp/fusion-vision-mcp.ts)
- [packages/core/src/mcp/toolhub-mcp.ts](packages/core/src/mcp/toolhub-mcp.ts)
- [packages/core/test/integration/mcp/fusion-vision-mcp.test.mjs](packages/core/test/integration/mcp/fusion-vision-mcp.test.mjs)
- [packages/ui/src/pages/browser/main.tsx](packages/ui/src/pages/browser/main.tsx)

</details>



This page documents the **Model Context Protocol (MCP)** subsystem within Claude Code Router (CCR). CCR acts as an MCP host and aggregator, enabling AI agents to interact with local and remote tools through a unified interface. The integration includes the **ToolHub** meta-server aggregator, dynamic tool discovery, specialized sidecar servers for vision and web search, media proxies, network capture, and the Chrome extension browser bridge.

## Purpose and Scope

The MCP subsystem bridges AI coding agents (such as Claude Code and Codex) with external capabilities, enterprise services, and multimodal sensors. The scope covers:
*   **ToolHub (`ccr-toolhub`)**: A meta-server implementation that collapses multiple backend MCP servers into two discovery/invocation tools (`tool_hub.resolve` and `tool_hub.invoke`) to preserve agent context windows [docs/src/content/docs/en/configuration/toolhub.md:10-15]().
*   **Fusion Sidecar Servers**: Isolated Node runtime entry points (`fusion-vision-mcp.ts`, `toolhub-mcp.ts`) providing vision analysis, web search, and tool fallback handling [build/test.mjs:28-36]().
*   **Proxy and Media MCP Servers**: Specialized servers such as the network-capture MCP, media-tools proxy, and browser web search proxy.
*   **Browser Automation and Extension Bridge**: Desktop browser integration supporting Chrome login state importing via `extension/chrome` and `packages/ui/src/pages/browser/main.tsx` [docs/src/content/docs/en/configuration/toolhub.md:27-70]().

Sources: [docs/src/content/docs/en/configuration/toolhub.md:10-70](), [build/test.mjs:28-36]()

## ToolHub Architecture and Implementation

As an agent's MCP setup grows, exposing every tool directly to the agent eager-loads large tool definitions into the context window. ToolHub solves this by exposing a single meta-server (`ccr-toolhub`) containing two core meta-tools [docs/src/content/docs/en/configuration/toolhub.md:10-15]().

### Meta-Tools and Catalog Resolution
*   **`tool_hub.resolve`**: Evaluates the user task against the cached backend MCP server catalog using a lightweight resolver model (e.g., `deepseek-v4-flash`), returning a subset of relevant tool definitions [docs/src/content/docs/en/configuration/toolhub.md:12-20]().
*   **`tool_hub.invoke`**: Executes the selected tool against the target backend transport (`stdio`, `streamable-http`, or `sse`) [docs/src/content/docs/en/configuration/toolhub.md:13-21]().

The backend runtime logic is implemented in `packages/core/src/mcp/toolhub-mcp.ts`, which handles stdin/stdout JSON-RPC messaging, session state management, and request timeout propagation [packages/core/src/mcp/toolhub-mcp.ts:1-140]().

Sources: [docs/src/content/docs/en/configuration/toolhub.md:10-25](), [packages/core/src/mcp/toolhub-mcp.ts:1-140]()

## Built-In Fusion Sidecars and Proxy MCP Servers

CCR bundles specialized MCP sidecars compiled as standalone entry points [build/test.mjs:28-36]().

### Fusion Vision MCP (`fusion-vision-mcp.ts`)
Provides image analysis capabilities to non-multimodal models or specialized vision routes [packages/core/src/mcp/fusion-vision-mcp.ts:75-103](). It accepts base64 payloads, local paths, or HTTP URLs, translates them into OpenAI-compatible chat completion messages with image parts, and syncs lightweight billing telemetry to the gateway via `CCR_FUSION_USAGE_SYNC_ENDPOINT` [packages/core/src/mcp/fusion-vision-mcp.ts:80-138]().

### Fusion Tool Fallback MCP
When a dynamic tool discovery phase fails or encounters an offline backend server, CCR registers fallback definitions (`ccr-fusion-tool-fallback`) to prevent agent crashes, returning controlled error messages to the calling model [packages/core/src/gateway/service.ts:18]().

### Network Capture and Media Proxies
*   **Network Capture MCP**: Exposes endpoints for agents to inspect or clear HTTP proxy traffic captured by the gateway [packages/core/src/gateway/service.ts:18]().
*   **Media Tools Proxy MCP**: Routes media-generation and preview operations through upstream provider adapters [build/test.mjs:31-31]().

Sources: [packages/core/src/mcp/fusion-vision-mcp.ts:75-138](), [packages/core/src/gateway/service.ts:18](), [build/test.mjs:28-36]()

## Desktop Browser Automation and Chrome Extension Bridge

When running in CCR Desktop with **Built-in browser automation** enabled, agents can control an in-app browser instance to navigate pages, read DOM elements, click, type, and scroll [docs/src/content/docs/en/configuration/toolhub.md:27-46]().

### Chrome Login State Import
To reuse existing browser authentication states, CCR supports importing cookies and `localStorage` from system Chrome via the unpacked extension located at `extension/chrome` [docs/src/content/docs/en/configuration/toolhub.md:49-68]().

1.  The agent or user triggers an import request in `packages/ui/src/pages/browser/main.tsx` via `window.ccrBrowser.startChromeLoginImport` [packages/ui/src/pages/browser/main.tsx:19-106]().
2.  CCR generates a one-time confirmation URL [extension/chrome/README.md:15-20]().
3.  The Chrome extension reads cookies and local storage for the specified domains, submitting them securely back to the CCR gateway [extension/chrome/README.md:21-24]().

Sources: [docs/src/content/docs/en/configuration/toolhub.md:27-70](), [packages/ui/src/pages/browser/main.tsx:1-118](), [extension/chrome/README.md:1-24]()

## Implementation Mapping

The following diagram bridges natural language configuration concepts to the underlying code entities in `packages/core/src/mcp/`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_TH["ToolHub Meta-Aggregator"]
        NL_VIS["Fusion Vision Sidecar"]
        NL_NET["Network Capture Proxy"]
    end

    subgraph "CodeEntitySpace"
        CE_TH["toolhub-mcp.ts (packages/core/src/mcp/toolhub-mcp.ts)"]
        CE_VIS["fusion-vision-mcp.ts (packages/core/src/mcp/fusion-vision-mcp.ts)"]
        CE_NET["handleNetworkCaptureMcpRequest (packages/core/src/gateway/service.ts)"]
    end

    NL_TH -->|MaterializedBy| CE_TH
    NL_VIS -->|MaterializedBy| CE_VIS
    NL_NET -->|MaterializedBy| CE_NET
```

Sources: [packages/core/src/mcp/toolhub-mcp.ts:1-100](), [packages/core/src/mcp/fusion-vision-mcp.ts:1-100](), [packages/core/src/gateway/service.ts:18]()

## Data Flow: ToolHub Resolution and Invocation

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant TH as "toolhub-mcp.ts"
    participant RM as "Resolver Model"
    participant BE as "Backend MCP Server"

    Agent->>TH: "tools/call" (tool_hub.resolve)
    TH->>RM: "Analyze catalog and select tools"
    RM-->>TH: "Selected CatalogEntry list"
    TH-->>Agent: "Tool definitions & execution plan"
    Agent->>TH: "tools/call" (tool_hub.invoke)
    TH->>BE: "Execute tool via stdio/sse/http"
    BE-->>TH: "Tool execution result"
    TH-->>Agent: "Result content"
```

Sources: [docs/src/content/docs/en/configuration/toolhub.md:10-25](), [packages/core/src/mcp/toolhub-mcp.ts:1-200]()

Sources: [docs/src/content/docs/en/configuration/toolhub.md:10-25](), [packages/core/src/mcp/toolhub-mcp.ts:1-200]()

---

# Page: Context Archive

# Context Archive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/gateway/context-archive.ts](packages/core/src/gateway/context-archive.ts)
- [packages/core/src/gateway/context-archive/protocol.ts](packages/core/src/gateway/context-archive/protocol.ts)
- [packages/core/src/gateway/features/context-archive-continuation.ts](packages/core/src/gateway/features/context-archive-continuation.ts)
- [packages/core/test/unit/agents/context-archive.test.mjs](packages/core/test/unit/agents/context-archive.test.mjs)

</details>



## Purpose and Scope
The Context Archive subsystem provides automated context window compaction, history handoff generation, multi-generation lineage tracking, and on-demand historical retrieval for AI coding agents routed through Claude Code Router (CCR). This subsystem prevents context degradation during long coding sessions by capturing snapshots of large conversation windows, appending structured handoff summaries, and exposing a dedicated Model Context Protocol (MCP) server (`ccr-context-archive`) so successor agents can query past historical states.

Sources: `[packages/core/src/gateway/context-archive.ts:1-112]`, `[packages/core/src/gateway/features/context-archive-continuation.ts:1-36]()`

---

## Context Archive Service and Storage Architecture
The `ContextArchiveService` class acts as the primary coordinator for storing, finalizing, retrieving, and replaying archived conversation windows. It manages multiple `ContextArchiveStore` database instances keyed by configuration configurations.

Key methods implemented on `ContextArchiveService` (`[packages/core/src/gateway/context-archive.ts:110-214]()`):
- `clear(config?: ContextArchiveConfig): void`: Clears records from specific or all active stores.
- `close(): void`: Closes active database store handles.
- `createSnapshot(...)`: Validates snapshot size against limits (`maxSnapshotBytes`), generates a cryptographically secure `archiveId` and `sessionToken`, persists the snapshot state into SQLite, and computes the handoff footer.
- `finalize(...)`: Updates an archive record with routing and outcome metadata once an upstream request completes.
- `fail(...)`: Marks an archive record as failed if upstream dispatch errors out.
- `getSnapshot(...)`: Retrieves an `ArchiveSnapshot` by its archive ID.
- `ask(...)`: Executes historical query replays across generation lineages.

Sources: `[packages/core/src/gateway/context-archive.ts:110-214]()`

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ClientAgentWindowCompactionRequest"] --> B["ContextArchiveServiceCreateSnapshot"]
    end
    subgraph "CodeEntitySpace"
        B --> C["ContextArchiveService"]
        C --> D["ContextArchiveStore"]
        D --> E["SQLitePersistenceDatabase"]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[packages/core/src/gateway/context-archive.ts:110-187]()`

---

## Protocol and Continuation Handling
The protocol layer (`[packages/core/src/gateway/context-archive/protocol.ts]`) defines how archive payloads are parsed, how tasks are appended, and how compact handoffs are structured across different upstream provider protocols (`anthropic_messages`, `openai_chat_completions`, `openai_responses`).

Important protocol functions:
- `parseArchiveBody(...)`: Safely extracts and validates incoming JSON request buffers (`[packages/core/src/gateway/context-archive/protocol.ts:25-35]()`).
- `appendCompactHandoffTask(...)`: Injects compaction prompts and sanitizes request bodies for handoff generations (`[packages/core/src/gateway/context-archive/protocol.ts:45-52]()`).
- `compactHandoffTask(...)`: Constructs the structured text prompt instructing the model to generate an action-oriented handoff for successor agents under strict length and scope bounds (`[packages/core/src/gateway/context-archive/protocol.ts:103-133]()`).
- `archiveHandoffFooter(...)`: Formats the metadata block containing the `archiveId`, `sessionId`, `generation`, and `sessionToken` alongside exact MCP tool invocation syntax (`[packages/core/src/gateway/context-archive/protocol.ts:135-162]()`).

Sources: `[packages/core/src/gateway/context-archive/protocol.ts:1-162]()`

---

## Tool Continuation and Replay Engine
When an agent invokes historical retrieval tools (such as `ccr_history_ask`), the gateway intercepts the tool call, dispatches a replay request against the appropriate historical generation snapshot using `ContextArchiveReplayExecutor`, and feeds the answer back into the model conversation loop.

The continuation engine is orchestrated by `prepareContextArchiveToolContinuationRequest` and `resolveContextArchiveToolContinuation` (`[packages/core/src/gateway/features/context-archive-continuation.ts:88-146]()`):
1. Detects whether an incoming request targets an archive-enabled protocol and contains tool calls matching the archive namespace.
2. Extracts target parameters (`archiveId`, `sessionToken`, `task`) from the tool call arguments.
3. Replays the prompt against the historical snapshot up to `maxLineageReplayDepth`.
4. Injects the retrieved historical evidence back into the active upstream request stream.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        F["AgentToolCallHistoryQuery"] --> G["PrepareContextArchiveToolContinuationRequest"]
    end
    subgraph "CodeEntitySpace"
        G --> H["ResolveContextArchiveToolContinuation"]
        H --> I["ContextArchiveReplayExecutor"]
        I --> J["ArchiveSnapshotLookup"]
    end

    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[packages/core/src/gateway/features/context-archive-continuation.ts:88-146]()`

---

## Context Archive MCP Server
CCR injects the built-in Context Archive MCP server (`ccr-context-archive`) into agent profiles so agents can access historical snapshots via standard MCP tool declarations.

Key constants and integration points:
- `CONTEXT_ARCHIVE_MCP_SERVER_NAME`: `"ccr-context-archive"` (`[packages/core/src/gateway/context-archive.ts:107]()`).
- `CONTEXT_ARCHIVE_MCP_PATH`: `"/__ccr/context-archive/mcp"` (`[packages/core/src/gateway/context-archive.ts:108]()`).
- The MCP server exposes tools like `ccr_history_ask`, enabling recursive ancestor traversal across lineage trees without violating token limits or context window bounds.

Sources: `[packages/core/src/gateway/context-archive.ts:107-109]()`

---

# Page: Provider Management

# Provider Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/contracts/app.ts](packages/core/src/contracts/app.ts)
- [packages/core/src/providers/account-service.ts](packages/core/src/providers/account-service.ts)
- [packages/core/src/providers/presets/index.ts](packages/core/src/providers/presets/index.ts)
- [packages/core/src/providers/presets/infistar-ai/index.ts](packages/core/src/providers/presets/infistar-ai/index.ts)
- [packages/core/src/providers/presets/opencode-go/index.ts](packages/core/src/providers/presets/opencode-go/index.ts)
- [packages/core/test/unit/providers/opencode-go-usage.test.mjs](packages/core/test/unit/providers/opencode-go-usage.test.mjs)
- [packages/core/test/unit/providers/provider-account-service.test.mjs](packages/core/test/unit/providers/provider-account-service.test.mjs)
- [packages/core/test/unit/providers/provider-preset-utils.test.mjs](packages/core/test/unit/providers/provider-preset-utils.test.mjs)
- [packages/ui/src/pages/home/App.tsx](packages/ui/src/pages/home/App.tsx)
- [packages/ui/src/pages/home/components/providers.tsx](packages/ui/src/pages/home/components/providers.tsx)
- [packages/ui/src/pages/home/shared/i18n.tsx](packages/ui/src/pages/home/shared/i18n.tsx)
- [packages/ui/src/pages/home/shared/options.ts](packages/ui/src/pages/home/shared/options.ts)
- [packages/ui/src/pages/home/shared/providers.ts](packages/ui/src/pages/home/shared/providers.ts)
- [packages/ui/src/pages/home/shared/types.ts](packages/ui/src/pages/home/shared/types.ts)
- [packages/ui/test/integration/providers.test.ts](packages/ui/test/integration/providers.test.ts)

</details>



This document provides a high-level guide to managing LLM providers within Claude Code Router (CCR). The provider management system handles everything from credential storage and protocol translation to real-time account monitoring, local agent account detection, and one-click configuration imports via deep links.

The system is designed to abstract away the differences between various upstream LLM APIs (Anthropic, OpenAI, Gemini, OpenRouter, etc.), allowing the CCR gateway to present a unified interface to coding agents like Claude Code, Codex, and OpenCode.

## Provider Configuration Architecture

Providers are stored as `GatewayProviderConfig` objects within the application's configuration [packages/core/src/contracts/app.ts:160-187](). Each provider defines a base URL, authentication credentials, and a set of supported models. The UI handles these through an `AddProviderDraft` state during the creation process [packages/ui/src/pages/home/shared/types.ts:90-137]().

The following diagram bridges the user-facing "Add Provider" workflow in the renderer UI to the internal core entities that handle probing and SQLite persistence.

**Provider Setup Workflow**
```mermaid
graph TD
    subgraph "UI Layer (Renderer)"
        A["ProvidersView"] --> B["AddProviderDraft"]
        B --> C["Protocol Probing UI"]
    end

    subgraph "Logic Layer (Core & Main)"
        C -- "IPC: probeGatewayProvider" --> D["probeGatewayProvider()<br/>probe.ts"]
        D -- "HTTP Probe" --> E["Upstream LLM API"]
        D -- "Returns ProbeResult" --> B
    end

    subgraph "Persistence"
        B -- "IPC: saveAppConfig" --> F["SQLite (config.sqlite)<br/>config-repository.ts"]
    end
```
**Sources:** [packages/ui/src/pages/home/components/providers.tsx:31-40](), [packages/ui/src/pages/home/shared/types.ts:90-137](), [packages/core/src/contracts/app.ts:160-187]()

For details on the configuration schema, model catalogs, auto-refresh mechanisms, and the manual setup workflow, see [Provider Configuration](#5.1).

## Protocol Probing and Detection

CCR features an automated probing system that detects supported protocols and model lists from a given endpoint [packages/core/src/contracts/app.ts:184-187]().

*   **Supported Protocols**: CCR translates between `anthropic_messages`, `openai_chat_completions`, `openai_responses`, `gemini_generate_content`, and `gemini_interactions` [packages/core/src/contracts/app.ts:146-151]().
*   **Automatic Discovery**: The probing workflow fetches available models and detects provider structures from standard headers to populate configuration automatically [packages/core/src/contracts/app.ts:176-177]().
*   **URL Normalization**: The system handles base URL cleaning and automatically appends correct version paths for specific protocols [packages/core/src/providers/url.ts:4-47]().

**Sources:** [packages/core/src/contracts/app.ts:146-187](), [packages/core/src/providers/url.ts:4-47]()

## Built-in Provider Presets

To simplify setup, CCR includes a comprehensive collection of `ProviderPreset` definitions under the preset registry [packages/core/src/providers/presets/index.ts:43-75](). These presets contain pre-configured base URLs, default model lists, website links, and icon assets.

| Preset Category | Included Providers |
| :--- | :--- |
| **Global** | OpenAI, Anthropic, Gemini, OpenRouter, Mistral, DeepSeek |
| **Regional (CN)** | SiliconFlow, Moonshot (Kimi), Zhipu, Bailian, RunAPI, MiniMax, Qiniu AI |
| **Specialized & Sponsors** | Kimi Coding, Zhipu Coding, Z.ai Global, Code0, ClaudeAPI, Fenno, InfiStar, Unity2 |

**Sources:** [packages/core/src/providers/presets/index.ts:43-75](), [packages/ui/src/pages/home/shared/options.ts:46-70]()

For a full list of built-in presets and their default values, see [Built-in Provider Presets](#5.2).

## API Key and Credential Management

Security and authentication are managed through `ProviderCredentialConfig` objects and local API key authorization stores [packages/core/src/contracts/app.ts:170](). 
*   **Provider Credentials**: API keys and credential pools used by the gateway to authenticate with upstream LLMs.
*   **Client Access Keys**: CCR allows creating local `ApiKeyConfig` entries to control access to the CCR gateway itself. These keys can enforce expiration dates, token/image/request limits, and window limiters via the `api-key-authorizer` [packages/core/src/config/config.ts:23-24]().

For details on managing access keys, rate limits, and security models, see [API Key Management](#5.3).

## Provider Deep Link Import

CCR supports a `ccr://` deep link protocol for one-click configuration import [packages/ui/src/pages/home/shared/types.ts:12-14](). This allows providers or community members to share pre-configured setup links via web badges, documentation, or CDN import buttons.

**Deep Link Import Flow**
```mermaid
graph LR
    subgraph "External Trigger"
        DL["ccr://provider?payload=..."] -- "Protocol Handler" --> UI["App Window"]
    end

    subgraph "Parsing & Validation"
        UI --> PL["ProviderDeepLinkPayload"]
        PL -- "createProviderConfigFromDeepLink" --> CF["GatewayProviderConfig"]
    end

    subgraph "Registration"
        CF --> SF["AddProviderDialog / SaveConfig"]
    end
```
**Sources:** [packages/ui/src/pages/home/shared/providers.ts:18-20](), [packages/ui/src/pages/home/shared/types.ts:12-14]()

For the complete payload format, encoding rules, manifest links, dialog UI, and security validation, see [Provider Deep Link Import](#5.4).

## Account Monitoring and Meters

The monitoring system provides real-time status of provider accounts, tracking balance, subscriptions, and usage quotas [packages/core/src/providers/account-service.ts:122-149]().

*   **Connectors**: CCR uses `ProviderAccountConnectorConfig` to define how usage data is fetched, supporting standard endpoints, custom HTTP JSON path mappings, or webcontent scraping connectors [packages/core/src/providers/account-service.ts:173-183]().
*   **Meters**: Data is materialized into `ProviderAccountSnapshot` and `ProviderAccountMeter` structures, which feed the overview dashboard and system tray display [packages/core/src/providers/account-service.ts:46-57]().

For details on configuring usage tracking, custom JSON path expressions, and billing synchronization, see [Account Monitoring and Meters](#5.5).

## Local Agent Provider Import

CCR can automatically detect locally logged-in agent accounts (such as Claude Code, Codex, OpenCode, Grok, and Kimi) from standard filesystem configuration directories and import them as gateway providers [packages/core/src/providers/account-service.ts:4-17]().

*   **OAuth Refresh & Hooks**: Handles local authentication tokens, credential injection, and auth provider hooks to maintain seamless connectivity with underlying agent tooling [packages/core/src/providers/account-service.ts:95-103]().

For details on detecting local sessions and importing agent credentials into the gateway topology, see [Local Agent Provider Import](#5.6).

---

# Page: Provider Configuration

# Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/models.json](packages/core/models.json)
- [packages/core/src/agents/claude-code/auth-mode.ts](packages/core/src/agents/claude-code/auth-mode.ts)
- [packages/core/src/agents/opencode/profile-config.ts](packages/core/src/agents/opencode/profile-config.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/contracts/app.ts](packages/core/src/contracts/app.ts)
- [packages/core/src/gateway/model-catalog.ts](packages/core/src/gateway/model-catalog.ts)
- [packages/core/src/profiles/service.ts](packages/core/src/profiles/service.ts)
- [packages/core/src/providers/model-auto-refresh.ts](packages/core/src/providers/model-auto-refresh.ts)
- [packages/core/src/providers/model-catalog.ts](packages/core/src/providers/model-catalog.ts)
- [packages/core/src/providers/runtime-topology.ts](packages/core/src/providers/runtime-topology.ts)
- [packages/core/test/integration/profiles/profile-service.test.mjs](packages/core/test/integration/profiles/profile-service.test.mjs)
- [packages/core/test/unit/agents/claude-code-auth-mode.test.mjs](packages/core/test/unit/agents/claude-code-auth-mode.test.mjs)
- [packages/core/test/unit/agents/opencode-profile-config.test.mjs](packages/core/test/unit/agents/opencode-profile-config.test.mjs)
- [packages/core/test/unit/config/provider-protocol-capability.test.mjs](packages/core/test/unit/config/provider-protocol-capability.test.mjs)
- [packages/core/test/unit/providers/openrouter-compatibility.test.mjs](packages/core/test/unit/providers/openrouter-compatibility.test.mjs)
- [packages/core/test/unit/providers/provider-catalog-cache.test.mjs](packages/core/test/unit/providers/provider-catalog-cache.test.mjs)
- [packages/core/test/unit/providers/provider-model-auto-refresh.test.mjs](packages/core/test/unit/providers/provider-model-auto-refresh.test.mjs)
- [packages/ui/src/generated/claude-code-config-options.json](packages/ui/src/generated/claude-code-config-options.json)
- [packages/ui/src/pages/home/App.tsx](packages/ui/src/pages/home/App.tsx)
- [packages/ui/src/pages/home/components/model-selector.tsx](packages/ui/src/pages/home/components/model-selector.tsx)
- [packages/ui/src/pages/home/components/providers.tsx](packages/ui/src/pages/home/components/providers.tsx)
- [packages/ui/src/pages/home/shared/i18n.tsx](packages/ui/src/pages/home/shared/i18n.tsx)
- [packages/ui/src/pages/home/shared/providers.ts](packages/ui/src/pages/home/shared/providers.ts)
- [packages/ui/src/pages/home/shared/types.ts](packages/ui/src/pages/home/shared/types.ts)
- [packages/ui/test/integration/providers.test.ts](packages/ui/test/integration/providers.test.ts)
- [scripts/generate-models-json.mjs](scripts/generate-models-json.mjs)

</details>



This page documents the `GatewayProviderConfig` schema, the Add Provider workflow, model catalogs, auto-refresh mechanisms, and runtime topology mapping within Claude Code Router (CCR). Upstream provider definitions govern protocol translations, credential pools, account telemetry, and endpoint connectivity for local AI coding agents.

---

## GatewayProviderConfig Schema

The `GatewayProviderConfig` contract defines the configuration shape for an upstream LLM provider service. It supports multi-protocol dispatch, fallback credentials, usage monitoring connectors, and metadata overrides.

```mermaid
classDiagram
    direction TB
    class GatewayProviderConfig {
        +string id "packages/core/src/contracts/app.ts"
        +string name "packages/core/src/contracts/app.ts"
        +string api_base_url "packages/core/src/contracts/app.ts"
        +string api_key "packages/core/src/contracts/app.ts"
        +GatewayProviderProtocol type "packages/core/src/contracts/app.ts"
        +string[] models "packages/core/src/contracts/app.ts"
        +ProviderCredentialConfig[] credentials "packages/core/src/contracts/app.ts"
        +ProviderAccountConfig account "packages/core/src/contracts/app.ts"
        +Record modelDescriptions "packages/core/src/contracts/app.ts"
    }
    class ProviderCredentialConfig {
        +string id "packages/core/src/contracts/app.ts"
        +string apiKey "packages/core/src/contracts/app.ts"
        +boolean enabled "packages/core/src/contracts/app.ts"
        +number priority "packages/core/src/contracts/app.ts"
        +number weight "packages/core/src/contracts/app.ts"
    }
    class ProviderAccountConfig {
        +boolean enabled "packages/core/src/contracts/app.ts"
        +number refreshIntervalMs "packages/core/src/contracts/app.ts"
        +ProviderAccountConnectorConfig[] connectors "packages/core/src/contracts/app.ts"
    }
    GatewayProviderConfig "1" *-- "many" ProviderCredentialConfig : "credentials"
    GatewayProviderConfig "1" *-- "1" ProviderAccountConfig : "account"
```

**Key Data Entities and Code Entities**
- `GatewayProviderConfig`: The primary record type for an upstream provider entity [packages/core/src/contracts/app.ts:160-187]().
- `ProviderCredentialConfig`: Encapsulates fallback API keys with priority and weight parameters for credential pooling [packages/core/src/contracts/app.ts:170]().
- `ProviderAccountConfig`: Manages account balance polling intervals and telemetry connectors [packages/core/src/contracts/app.ts:161]().
- `GatewayProviderProtocol`: Wire protocols such as `anthropic_messages`, `openai_chat_completions`, `openai_responses`, `gemini_generate_content`, and `gemini_interactions` [packages/core/src/contracts/app.ts:146-151]().

Sources: [packages/core/src/contracts/app.ts:146-187]()

---

## Add Provider Workflow

The Add Provider workflow allows users to configure and validate upstream providers through a multi-step draft interaction model in the React frontend and core validation logic.

```mermaid
sequenceDiagram
    participant UI as "ProvidersView"
    participant D as "AddProviderDraft"
    participant P as "probeGatewayProvider"
    participant MC as "getProviderCatalogModels"
    participant DB as "AppConfigStore"

    UI->>D: "createProviderDraft(existing)"
    D->>UI: "Render Draft Form"
    UI->>P: "probeGatewayProviderCandidates(draft)"
    P-->>UI: "GatewayProviderProbeResult"
    UI->>MC: "getProviderCatalogModels(request)"
    MC-->>UI: "Catalog Models & Metadata"
    UI->>DB: "replacePersistedAppConfig / save"
```

### 1. Preset Selection & Draft Initialization
Users select built-in presets (e.g., OpenAI, Anthropic, Gemini, DeepSeek, OpenRouter) or enter custom base URLs. The `createProviderDraft` function initializes the UI form state with default protocol and endpoint attributes [packages/ui/src/pages/home/shared/providers.ts:63]().

### 2. Protocol Probing and Connectivity
CCR probes candidate endpoints to discover supported capabilities and wire protocols:
- **Candidate Probing**: `probeGatewayProviderCandidates` evaluates declared endpoints against protocol permutations [packages/ui/test/integration/providers.test.ts:38]().
- **Protocol Options**: `providerProtocolOptions` provides selectable wire formats for manual or automatic detection modes [packages/ui/src/pages/home/shared/providers.ts:50]().

### 3. Account Mapping and Connectors
Providers can configure telemetry connectors (`ProviderAccountConnectorConfig`) to monitor quotas and balances via standard endpoints, HTTP JSON paths, or web content scraping.

Sources: [packages/core/src/contracts/app.ts:160-187](), [packages/ui/src/pages/home/shared/providers.ts:63](), [packages/ui/test/integration/providers.test.ts:38-41]()

---

## Model Catalogs and Auto-Refresh

CCR aggregates global model definitions, pricing metrics, and capabilities from embedded catalogs and online APIs via `packages/core/models.json`.

```mermaid
flowchart TD
    A["models.json"] -->|loadModelCatalogPayload| B["getProviderCatalogModels"]
    B -->|resolveProviderCatalogModels| C["Model Catalog Index"]
    C -->|createModelCatalogItems| D["UI Model Selector"]
    C -->|Provider Sync| E["Auto-Refresh Worker"]
    E -->|Fetch Models API| F["Upstream Provider Endpoint"]
```

### Model Catalog Resolution
- **Catalog Indexing**: `getProviderCatalogModels` queries the model catalog index using preset IDs and base URLs to retrieve model display names, context limits, and pricing metadata [packages/core/src/providers/model-catalog.ts:77-90]().
- **Catalog Item Generation**: `createModelCatalogItems` maps active provider models and virtual Fusion models into searchable catalog rows for the React UI [packages/ui/src/pages/home/shared/providers.ts:76-107]().
- **Auto-Refresh**: Background workers evaluate `autoFetchModels` and query upstream model endpoints to keep local model lists synchronized [packages/core/src/contracts/app.ts:176-177]().

Sources: [packages/core/models.json:1-25](), [packages/core/src/providers/model-catalog.ts:77-120](), [packages/ui/src/pages/home/shared/providers.ts:76-107]()

---

## Runtime Topology Mapping

Runtime topology mapping associates provider configurations with active gateway processes, routing rules, and subagent scopes.

```mermaid
flowchart LR
    subgraph "Control Plane"
        AC["AppConfig providers"]
        TC["Runtime Topology Mapper"]
    end
    subgraph "Core Gateway"
        GS["GatewayService"]
        RP["GatewayRequestPipeline"]
    end
    subgraph "Upstream"
        UP["Upstream Provider Endpoint"]
    end

    AC --> TC
    TC -->|Translate & Compile| GS
    GS --> RP
    RP -->|Dispatch Protocol| UP
```

- **Config Compilation**: The topology mapper translates high-level `GatewayProviderConfig` entries into runtime routing nodes [packages/core/src/config/config.ts:130-132]().
- **Plugin Integration**: Provider-specific authentication plugins and custom headers are materialized via `materializeProviderPluginTemplates` before requests enter the execution pipeline [packages/ui/src/pages/home/App.tsx:89-102]().

Sources: [packages/core/src/config/config.ts:130-132](), [packages/ui/src/pages/home/App.tsx:89-102]()

---

## Data Persistence and Safety Validation

Provider modifications are validated against safety policies prior to database persistence.

- **URL Normalization**: `providerUrlWithDefaultScheme` formats and standardizes user-supplied base URLs [packages/ui/src/pages/home/components/providers.tsx:24]().
- **Safety Issues**: `providerApiKeySafetyIssue` detects potential key leakage risks when transmitting credentials to non-HTTPS or untrusted endpoints [packages/core/src/config/config.ts:19]().
- **Persistence Layer**: Validated configurations are committed to SQLite storage via repository functions [packages/core/config/config-repository]().

Sources: [packages/core/src/config/config.ts:19](), [packages/ui/src/pages/home/components/providers.tsx:24]()

---

# Page: Built-in Provider Presets

# Built-in Provider Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/provider-icons/claudeapi.png](docs/public/provider-icons/claudeapi.png)
- [docs/public/provider-icons/code0.png](docs/public/provider-icons/code0.png)
- [docs/public/provider-icons/teamorouter.png](docs/public/provider-icons/teamorouter.png)
- [docs/src/content/docs/en/configuration/provider-deeplink.md](docs/src/content/docs/en/configuration/provider-deeplink.md)
- [docs/src/content/docs/zh/configuration/provider-deeplink.md](docs/src/content/docs/zh/configuration/provider-deeplink.md)
- [docs/src/styles/global.css](docs/src/styles/global.css)
- [packages/core/src/providers/account-service.ts](packages/core/src/providers/account-service.ts)
- [packages/core/src/providers/presets/claudeapi/index.ts](packages/core/src/providers/presets/claudeapi/index.ts)
- [packages/core/src/providers/presets/code0/index.ts](packages/core/src/providers/presets/code0/index.ts)
- [packages/core/src/providers/presets/index.ts](packages/core/src/providers/presets/index.ts)
- [packages/core/src/providers/presets/infistar-ai/index.ts](packages/core/src/providers/presets/infistar-ai/index.ts)
- [packages/core/src/providers/presets/opencode-go/index.ts](packages/core/src/providers/presets/opencode-go/index.ts)
- [packages/core/test/unit/providers/opencode-go-usage.test.mjs](packages/core/test/unit/providers/opencode-go-usage.test.mjs)
- [packages/core/test/unit/providers/provider-account-service.test.mjs](packages/core/test/unit/providers/provider-account-service.test.mjs)
- [packages/core/test/unit/providers/provider-preset-utils.test.mjs](packages/core/test/unit/providers/provider-preset-utils.test.mjs)
- [packages/ui/src/assets/provider-icons/claudeapi.png](packages/ui/src/assets/provider-icons/claudeapi.png)
- [packages/ui/src/assets/provider-icons/teamorouter.png](packages/ui/src/assets/provider-icons/teamorouter.png)
- [packages/ui/src/pages/home/shared/options.ts](packages/ui/src/pages/home/shared/options.ts)

</details>



Claude Code Router (CCR) Desktop provides a robust library of built-in provider presets under `packages/core/src/providers/presets/` to simplify the onboarding of LLM services. These presets encapsulate API endpoints, supported protocols, official API key patterns, and account monitoring configurations for providers like OpenAI, Anthropic, Gemini, OpenRouter, DeepSeek, Moonshot/Kimi, OpenCode Go, InfiStar, Code0, ClaudeAPI, and others, plus associated icon assets.

## Overview of Presets System

A `ProviderPreset` is a static configuration template used by the UI to populate the `GatewayProviderConfig` during the "Add Provider" workflow. Presets eliminate the need for users to manually look up base URLs or configure complex JSON path mappings for balance monitoring.

### Data Flow: From Preset to Config

When a user selects a preset in the React renderer, the application uses the `ProviderPreset` to initialize a new provider entry.

Title: Provider Preset Data Flow
```mermaid
graph TD
    subgraph "Preset Definition Space [packages/core/src/providers/presets]"
        OP["openai/index.ts"]
        MS["moonshot/index.ts"]
        DS["deepseek/index.ts"]
        OC["opencode-go/index.ts"]
        IF["infistar-ai/index.ts"]
    end

    subgraph "Code Entity Space [Data Models]"
        Preset["type ProviderPreset"]
        GPC["type GatewayProviderConfig"]
        PAC["type ProviderAccountConfig"]
    end

    OP & MS & DS & OC & IF -- "Implements" --> Preset
    Preset -- "Populates UI Fields" --> GPC
    Preset -- "Includes" --> PAC
    
    subgraph "Application Logic"
        UI["packages/ui/src/pages/home/shared/options.ts"]
        Store["ConfigStore (SQLite)"]
    end

    GPC -- "Saved to" --> Store
    UI -- "Loads via getProviderPresets()" --> Preset
```

Sources: [packages/core/src/providers/presets/types.ts:1-47](), [packages/core/src/providers/presets/index.ts:33-75](), [packages/core/src/providers/presets/opencode-go/index.ts:58-76]()

## Built-in Presets Reference

The application maintains an array of `providerPresets` exported from the central presets index [packages/core/src/providers/presets/index.ts:43-75]().

| Provider | Preset ID | Default Base URL | Supported Protocols |
| :--- | :--- | :--- | :--- |
| **OpenAI** | `openai` | `https://api.openai.com/v1` | `openai_responses`, `openai_chat_completions` |
| **Anthropic** | `anthropic` | `https://api.anthropic.com` | `anthropic_messages` |
| **Google Gemini** | `gemini` | `https://generativelanguage.googleapis.com` | `gemini_generate_content` |
| **OpenRouter** | `openrouter` | `https://openrouter.ai/api/v1` | `openai_chat_completions` |
| **DeepSeek** | `deepseek` | `https://api.deepseek.com` | `openai_chat_completions` |
| **OpenCode Go** | `opencode-go` | `https://opencode.ai/zen/go/v1` | `openai_responses`, `anthropic_messages`, `openai_chat_completions`, `gemini_generate_content` |
| **Kimi API (China)** | `moonshot` | `https://api.moonshot.cn/v1` | `openai_chat_completions` |
| **Kimi API (Global)** | `moonshot-global` | `https://api.moonshot.ai/v1` | `openai_chat_completions` |
| **无限星河 (InfiStar)** | `infistar-ai` | `https://infistar.ai/v1` | `openai_chat_completions` |
| **Code0** | `code0` | `https://api.code0.ai/v1` | `openai_chat_completions` |
| **ClaudeAPI** | `claudeapi` | `https://api.claudeapi.ai/v1` | `anthropic_messages` |

Sources: [packages/core/src/providers/presets/index.ts:43-75](), [packages/core/src/providers/presets/opencode-go/index.ts:58-76](), [packages/core/src/providers/presets/infistar-ai/index.ts:3-16]()

## Account Monitoring and Meters

One of the most powerful features of built-in presets is the pre-configured `ProviderAccountConfig`. This defines how CCR should fetch and parse account balances or usage quotas using the `http-json` connector.

### OpenCode Go Usage Mapping
The OpenCode Go preset defines usage mapping meters to track rolling 5-hour, weekly, and monthly quotas [packages/core/src/providers/presets/opencode-go/index.ts:6-42]().

```typescript
// Example usage from OpenCode Go preset mapping
const openCodeGoUsageMapping: ProviderAccountMappingConfig = {
  meters: [
    {
      id: "opencode_go_5h",
      kind: "quota",
      label: "5h limit",
      limit: 100,
      remaining: "100 - $.usage.rolling.percent",
      resetAt: "$.usage.rolling.resetsAt",
      unit: "%",
      used: "$.usage.rolling.percent",
      window: "5h"
    }
  ]
};
```
Sources: [packages/core/src/providers/presets/opencode-go/index.ts:6-42]()

### DeepSeek Balance Mapping
The DeepSeek preset maps the JSON response from their balance API to distinct meters, tracking paid and granted balances.

```typescript
// Example logic from deepseek preset
const deepSeekProviderAccountConfig: ProviderAccountConfig = {
  connectors: [
    {
      auth: "provider-api-key",
      endpoint: "https://api.deepseek.com/user/balance",
      mapping: {
        meters: [
          { id: "balance", kind: "balance", label: "Balance", remaining: "$.balance_infos[0].total_balance", unit: "$.balance_infos[0].currency" },
          { id: "granted_balance", kind: "balance", label: "Granted balance", remaining: "$.balance_infos[0].granted_balance", unit: "$.balance_infos[0].currency" }
        ]
      },
      type: "http-json"
    }
  ],
  enabled: true
};
```
Sources: [packages/core/src/providers/presets/deepseek/index.ts:4-38]()

## Deep Link Import System

CCR supports a `ccr://provider` deep link protocol to allow one-click imports from documentation or websites. This system uses the `ProviderDeepLinkPayload` format to populate the provider setup UI automatically.

Title: Deep Link to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space [User Interface]"
        Link["ccr://provider?name=OpenAI&base_url=..."]
        Button["Import Button in Docs"]
    end

    subgraph "Code Entity Space [System Logic]"
        Parser["parseProviderDeepLink()"]
        Payload["type ProviderDeepLinkPayload"]
        Handler["handleProviderDeepLink() in main.ts"]
        Dialog["ProviderDeepLinkDialog.tsx"]
    end

    Button -- "Trigger" --> Link
    Link -- "IPC" --> Handler
    Handler -- "Parse" --> Parser
    Parser -- "Produces" --> Payload
    Payload -- "Hydrates" --> Dialog
```

Sources: [docs/src/content/docs/en/configuration/provider-deeplink.md:8-13](), [packages/core/src/providers/presets/types.ts:40-47]()

## Implementation Details

### ProviderPreset Type Definition
The core structure of a preset is defined in `packages/core/src/providers/presets/types.ts`. It includes `aliases` for searchability and `defaultModels` to suggest common models.

```typescript
export type ProviderPreset = {
  account?: ProviderAccountConfig;
  aliases: string[];
  defaultModels?: string[];
  endpoints: ProviderPresetEndpoint[];
  id: string;
  name: string;
  officialApiKeyPatterns?: ProviderOfficialKeyPattern[];
  websiteUrl?: string;
};
```
Sources: [packages/core/src/providers/presets/types.ts:15-25]()

### URL Normalization
Presets rely on base URL validation helpers and matcher functions to ensure endpoints align properly [packages/core/src/providers/presets/utils.ts:1-13]().

Sources: [packages/core/src/providers/presets/utils.ts:1-13](), [packages/core/src/providers/url.ts:4-23]()

### Default Account Configurations
*   `standardProviderAccountConfig`: A simple configuration for providers that require an API key but use standard usage endpoints [packages/core/src/providers/presets/types.ts:39-47]().
*   `defaultProviderAccountConfig`: A disabled account config used as a fallback [packages/core/src/providers/presets/types.ts:34-37]().

Sources:
- [packages/core/src/providers/presets/index.ts:1-75]()
- [packages/core/src/providers/presets/types.ts:1-47]()
- [packages/core/src/providers/presets/opencode-go/index.ts:1-76]()
- [packages/core/src/providers/presets/infistar-ai/index.ts:1-16]()
- [docs/src/content/docs/en/configuration/provider-deeplink.md:1-56]()

---

# Page: API Key Management

# API Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/gateway/auth/api-key-authorizer.ts](packages/core/src/gateway/auth/api-key-authorizer.ts)
- [packages/core/test/unit/gateway/api-key-authorizer.test.mjs](packages/core/test/unit/gateway/api-key-authorizer.test.mjs)
- [packages/ui/src/pages/home/components/api-keys.tsx](packages/ui/src/pages/home/components/api-keys.tsx)
- [packages/ui/src/pages/home/components/extensions.tsx](packages/ui/src/pages/home/components/extensions.tsx)
- [packages/ui/src/pages/home/components/routing.tsx](packages/ui/src/pages/home/components/routing.tsx)
- [packages/ui/src/pages/home/components/virtual-models.tsx](packages/ui/src/pages/home/components/virtual-models.tsx)
- [packages/ui/src/pages/home/shared/extensions.ts](packages/ui/src/pages/home/shared/extensions.ts)

</details>



This page documents the API Key management system in Claude Code Router (CCR), detailing client access key creation, expiration, limit enforcement via window limiters, security models in `ApiKeyStore`, and the `api-key-authorizer` gateway runtime module.

## Overview

CCR manages two distinct types of credentials:
1. **Client Access Keys**: Gateway access tokens used by coding agents and local clients to authenticate against the CCR local gateway. They support expiration dates and local rate, token, and image limits [packages/core/src/contracts/app.ts:146-147](), [packages/core/src/gateway/auth/api-key-authorizer.ts:117-162]().
2. **Upstream Provider Credentials**: API keys or OAuth tokens used by CCR to authenticate against external LLM providers (e.g., Anthropic, OpenAI, Gemini) [packages/core/src/contracts/app.ts:158-170]().

Sources: [packages/core/src/contracts/app.ts:119-170](), [packages/core/src/gateway/auth/api-key-authorizer.ts:1-182]()

---

## Client Access Key Authorization (`api-key-authorizer`)

Incoming requests to the CCR gateway are authorized by `authorize` in `packages/core/src/gateway/auth/api-key-authorizer.ts` [packages/core/src/gateway/auth/api-key-authorizer.ts:20-51](). 

### Carrier Support and Token Extraction
The authorizer extracts tokens from multiple standard and provider-specific headers as well as query parameters:
* `Authorization: Bearer <token>`
* `x-api-key`
* `api-key`
* `x-goog-api-key`
* `x-mcp-key`
* `x-codex-access-token`
* `api_key` query parameter for remote control endpoints [packages/core/src/gateway/auth/api-key-authorizer.ts:35-36](), [packages/core/test/unit/gateway/api-key-authorizer.test.mjs:45-65]()

### Security Model and Constant-Time Comparison
To protect against timing attacks during key validation, the codebase enforces constant-time comparisons using Node.js `node:crypto` primitives like `timingSafeEqual` [packages/core/src/gateway/auth/api-key-authorizer.ts:1-1](), [packages/core/test/unit/gateway/api-key-authorizer.test.mjs:151-157](). Persisted API keys are loaded via `loadPersistedApiKeys` with a local caching layer (`persistedApiKeyCacheTtlMs = 1000`) [packages/core/src/gateway/auth/api-key-authorizer.ts:12-14](), [packages/core/src/gateway/auth/api-key-authorizer.ts:164-182]().

Title: Client Access Key Authorization Data Flow
```mermaid
graph TD
    subgraph "Client Request"
        REQ["IncomingMessage HTTP Request"]
        HDR["Headers / Query Parameters"]
    end

    subgraph "packages/core/src/gateway/auth/api-key-authorizer.ts"
        AUTH_FN["authorize(request, response, config)"]
        FIND_KEY["findApiKeyByToken(apiKeys, token)"]
        EXP_CHECK["isApiKeyExpired(apiKey)"]
    end

    subgraph "Persistence and Config"
        CFG_KEYS["configuredApiKeys(config)"]
        PERSIST_KEYS["loadPersistedApiKeys()"]
        SQL_DB[("api-keys.sqlite")]
    end

    REQ --> HDR
    HDR --> AUTH_FN
    AUTH_FN --> CFG_KEYS
    CFG_KEYS --> PERSIST_KEYS
    PERSIST_KEYS --> SQL_DB
    AUTH_FN --> FIND_KEY
    FIND_KEY --> EXP_CHECK
    EXP_CHECK -->|"Valid"| RES_OK["Return {ok: true, apiKey}"]
    EXP_CHECK -->|"Expired / Missing"| RES_ERR["Send 401/403 JSON Response"]
```

Sources: [packages/core/src/gateway/auth/api-key-authorizer.ts:20-51](), [packages/core/test/unit/gateway/api-key-authorizer.test.mjs:45-65]()

---

## Claude Code WIF (Workload Identity Federation) Token Exchange

CCR includes built-in support for Claude Code WIF token exchanges, allowing agents using JWT-bearer assertions to exchange them for gateway session tokens at `claudeCodeWifTokenPath` (`/v1/oauth/token`) [packages/core/src/gateway/auth/api-key-authorizer.ts:9-11](), [packages/core/src/gateway/auth/api-key-authorizer.ts:72-115]().

* **Grant Type**: Requires `urn:ietf:params:oauth:grant-type:jwt-bearer` [packages/core/src/gateway/auth/api-key-authorizer.ts:10](), [packages/core/src/gateway/auth/api-key-authorizer.ts:87-90]().
* **Assertion Validation**: Validates the assertion against configured client access keys [packages/core/src/gateway/auth/api-key-authorizer.ts:92-105]().
* **Response**: Returns a Bearer token payload with a 3600-second expiration [packages/core/src/gateway/auth/api-key-authorizer.ts:107-114]().

Sources: [packages/core/src/gateway/auth/api-key-authorizer.ts:9-11](), [packages/core/src/gateway/auth/api-key-authorizer.ts:72-115]()

---

## Window Limiter and Limit Enforcement (`reserveApiKeyLimits`)

Client Access Keys can enforce local rate, token, and image quotas across sliding time windows using `reserveApiKeyLimits` [packages/core/src/gateway/auth/api-key-authorizer.ts:117-162]().

### Limit Rules and Metrics
| Metric Category | Configuration Fields | Description |
| :--- | :--- | :--- |
| **Requests** | `rpm`, `rph`, `rpd` | Request count limits per minute, hour, day. |
| **Tokens** | `tpm`, `tph`, `tpd` | Estimated token volume limits per minute, hour, day. |
| **Images** | `ipm`, `iph`, `ipd` | Image generation count limits per minute, hour, day. |

### Enforcement Mechanics
When a request is received, `reserveApiKeyLimits` estimates usage via `estimateLimitUsage` [packages/core/src/gateway/auth/api-key-authorizer.ts:125](), queries window counters via `readWindowCounter` [packages/core/src/gateway/auth/api-key-authorizer.ts:138](), and responds with HTTP `429 Too Many Requests` (`rate_limit_exceeded`) if the threshold is exceeded [packages/core/src/gateway/auth/api-key-authorizer.ts:140-155](). Otherwise, counters are atomically incremented [packages/core/src/gateway/auth/api-key-authorizer.ts:158-160]().

Sources: [packages/core/src/gateway/auth/api-key-authorizer.ts:117-162](), [packages/core/src/gateway/limits/window-limiter.ts:1-10]()

---

## Code Entity Mapping — Authorization & Limiting

Title: Code Entity Mapping - Authorization & Limiting
```mermaid
graph LR
    subgraph "packages/core/src/gateway/auth"
        AUTH["authorize()"]
        WIF["exchangeClaudeCodeWifToken()"]
        RESERVE["reserveApiKeyLimits()"]
    end

    subgraph "packages/core/src/gateway/limits"
        EST["estimateLimitUsage()"]
        WIN["readWindowCounter()"]
    end

    subgraph "packages/core/src/contracts"
        AKC["ApiKeyConfig"]
        ALC["ApiKeyLimitConfig"]
    end

    AUTH --> AKC
    WIF --> AKC
    RESERVE --> ALC
    RESERVE --> EST
    RESERVE --> WIN
```

Sources: [packages/core/src/gateway/auth/api-key-authorizer.ts:20-162](), [packages/core/src/contracts/app.ts:140-170]()

---

# Page: Provider Deep Link Import

# Provider Deep Link Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/provider-icons/claudeapi.png](docs/public/provider-icons/claudeapi.png)
- [docs/public/provider-icons/code0.png](docs/public/provider-icons/code0.png)
- [docs/src/content/docs/en/configuration/provider-deeplink.md](docs/src/content/docs/en/configuration/provider-deeplink.md)
- [docs/src/content/docs/zh/configuration/provider-deeplink.md](docs/src/content/docs/zh/configuration/provider-deeplink.md)
- [docs/src/styles/global.css](docs/src/styles/global.css)
- [packages/core/src/agents/codex/model-catalog.ts](packages/core/src/agents/codex/model-catalog.ts)
- [packages/core/src/agents/local-providers/codex.ts](packages/core/src/agents/local-providers/codex.ts)
- [packages/core/src/contracts/deep-link.ts](packages/core/src/contracts/deep-link.ts)
- [packages/core/src/providers/presets/claudeapi/index.ts](packages/core/src/providers/presets/claudeapi/index.ts)
- [packages/core/src/providers/presets/code0/index.ts](packages/core/src/providers/presets/code0/index.ts)
- [packages/core/test/unit/agents/codex-model-catalog.test.mjs](packages/core/test/unit/agents/codex-model-catalog.test.mjs)
- [packages/core/test/unit/agents/local-agent-provider-codex.test.mjs](packages/core/test/unit/agents/local-agent-provider-codex.test.mjs)
- [packages/core/test/unit/agents/provider-model-metadata.test.mjs](packages/core/test/unit/agents/provider-model-metadata.test.mjs)
- [packages/core/test/unit/contracts/deep-link.test.mjs](packages/core/test/unit/contracts/deep-link.test.mjs)
- [packages/core/test/unit/providers/provider-model-catalog.test.mjs](packages/core/test/unit/providers/provider-model-catalog.test.mjs)
- [packages/ui/src/assets/provider-icons/claudeapi.png](packages/ui/src/assets/provider-icons/claudeapi.png)

</details>



The Provider Deep Link Import subsystem enables one-click onboarding of LLM providers into Claude Code Router (CCR). By utilizing the custom `ccr://` deep link protocol (`[packages/core/src/contracts/deep-link.ts:15-16]()`), external web pages, documentation sites, and partner badge buttons can invoke the CCR desktop application or management server to pre-fill provider parameters, model catalogs, and account monitoring hooks.

---

## Deep Link Protocol Structure

CCR registers as the system handler for the `ccr://` scheme (`[packages/core/src/contracts/deep-link.ts:37-39]()`). The protocol supports direct query parameter encoding as well as external manifest-based payload fetching (`[packages/core/src/contracts/deep-link.ts:44-59]()`).

### URL Formats and Limits
- **Protocol & Host**: `ccr://provider?...` where the protocol is `ccr` and the host/segment is `provider` (`[packages/core/src/contracts/deep-link.ts:15-16]`, `[packages/core/src/contracts/deep-link.ts:81-85]()`).
- **Length Restrictions**: To prevent memory exhaustion or buffer abuse, `maxDeepLinkLength` is strictly bounded to `32,000` characters (`[packages/core/src/contracts/deep-link.ts:18]()`). Individual fields such as `name` (`120` chars), `base_url` (`2,048` chars), `api_key` (`8,192` chars), and model lists (`300` models max) enforce strict upper bounds (`[packages/core/src/contracts/deep-link.ts:19-27]()`).

**Title: Deep Link Data Flow**
```mermaid
flowchart TD
    ExternalBrowser["BrowserOrDocumentation"] -->|"ccr://provider?..."| ProtocolHandler["isAppDeepLinkUrl"]
    ProtocolHandler -->|"rawUrl"| RequestCreator["createProviderDeepLinkRequest"]
    RequestCreator -->|"check manifest"| ManifestParser["parseProviderManifestDeepLinkPayload"]
    RequestCreator -->|"parse fields"| PayloadParser["parseProviderDeepLinkPayload"]
    ManifestParser -->|Result| UiDispatcher["ProviderDeepLinkDialog"]
    PayloadParser -->|Result| UiDispatcher
```
Sources: `[packages/core/src/contracts/deep-link.ts:37-68]`, `[packages/core/src/contracts/deep-link.ts:70-101]`, `[packages/core/src/contracts/deep-link.ts:103-178]()`

---

## Implementation Details and Parsing Functions

The core parsing logic resides in `[packages/core/src/contracts/deep-link.ts]`, handling both direct URL search parameters and base64-encoded `payload` JSON blocks (`[packages/core/src/contracts/deep-link.ts:120-124]()`).

### Key Functions
- `isAppDeepLinkUrl(value: string)`: Validates that an incoming URI string starts with `ccr://` case-insensitively (`[packages/core/src/contracts/deep-link.ts:37-39]()`).
- `createProviderDeepLinkRequest(rawUrl: string, receivedAt)`: Factory function that wraps parsing in a try-catch block, generating a unique request ID and timestamp while capturing any format errors (`[packages/core/src/contracts/deep-link.ts:41-68]()`).
- `parseProviderDeepLinkPayload(rawUrl: string)`: Extracts and validates provider fields (`name`, `baseUrl`, `apiKey`, `protocol`, `models`, `modelDescriptions`, `modelDisplayNames`, `modelMetadata`, and `account`) (`[packages/core/src/contracts/deep-link.ts:103-178]()`).
- `normalizeProviderProtocol(...)`: Coerces protocol inputs into supported gateway types (`anthropic_messages`, `openai_chat_completions`, `openai_responses`, `gemini_generate_content`, `gemini_interactions`) (`[packages/core/src/contracts/deep-link.ts:29-35]`, `[packages/core/src/contracts/deep-link.ts:151-153]()`).

### Manifest Links
When a provider publishes configuration via a sidecar manifest rather than a crowded query string, the link supplies a `manifest` parameter (`[packages/core/src/contracts/deep-link.ts:87-100]()`).
- `parseProviderManifestDeepLinkPayload`: Requires an HTTPS URL (`[packages/core/src/contracts/deep-link.ts:97]`, `[packages/core/test/unit/contracts/deep-link.test.mjs:153-163]()`).
- `parseProviderManifestPayload`: Fetches or parses the remote JSON object, unwrapping optional `provider` or `ccrProvider` root keys before validating fields (`[packages/core/src/contracts/deep-link.ts:180-190]()`).

Sources: `[packages/core/src/contracts/deep-link.ts:37-190]`, `[packages/core/test/unit/contracts/deep-link.test.mjs:19-123]()`

---

## ProviderDeepLinkDialog UI and Entity Mapping

When the application processes a valid deep link request, it surfaces the configuration in the UI management panel (`ProviderDeepLinkDialog`). This allows users to inspect endpoint definitions, verify safety warnings, and confirm before writing to `AppConfig`.

**Title: Import Dialog Code Entity Mapping**
```mermaid
classDiagram
    class ProviderDeepLinkDialog {
        +ProviderDeepLinkPayload payload
        +ProviderPreset preset
        +onConfirm()
    }
    class ProviderDeepLinkPayload {
        +string name
        +string baseUrl
        +string apiKey
        +string[] models
        +ProviderAccountConfig account
    }
    class deep_link_contract {
        <<module>>
        +isAppDeepLinkUrl()
        +createProviderDeepLinkRequest()
        +parseProviderDeepLinkPayload()
        +parseProviderManifestDeepLinkPayload()
    }
    ProviderDeepLinkDialog --> ProviderDeepLinkPayload : "renders draft"
    deep_link_contract ..> ProviderDeepLinkPayload : "instantiates"
```
Sources: `[packages/core/src/contracts/deep-link.ts:103-178]`, `[packages/core/test/unit/contracts/deep-link.test.mjs:19-123]()`

### Account Monitoring Integration
Deep link payloads may configure usage meters and balance tracking automatically (`[packages/core/test/unit/contracts/deep-link.test.mjs:19-30]`, `[packages/core/test/unit/contracts/deep-link.test.mjs:125-151]()`). Query parameters such as `fetch_usage`, `usage_url`, `usage_method`, `usage_headers`, and specific meter selectors (`balance`, `subscription`) construct an `http-json` connector configuration inside `ProviderAccountConfig` (`[packages/core/test/unit/contracts/deep-link.test.mjs:125-151]()`).

Sources: `[packages/core/test/unit/contracts/deep-link.test.mjs:19-151]()`

---

## Security Validation and Preset Matching

Because deep links can be triggered externally via web browsers, rigorous validation safeguards the system:
1. **HTTPS Enforcement for Manifests**: Remote manifests must use the `https://` protocol to prevent plaintext tampering or man-in-the-middle injection (`[packages/core/src/contracts/deep-link.ts:97]`, `[packages/core/test/unit/contracts/deep-link.test.mjs:153-163]()`).
2. **Preset Branding**: The UI matches imported base URLs against built-in preset registries (e.g., OpenAI, Anthropic, Gemini, OpenRouter, DeepSeek, Code0) to display official brand metadata and icons (`[docs/src/content/docs/en/configuration/provider-deeplink.md:12-60]()`).
3. **Parameter Sanitization**: All incoming strings are bounded, stripped of illegal control characters, and verified against protocol expectations prior to state persistence (`[packages/core/src/contracts/deep-link.ts:19-28]`, `[packages/core/src/contracts/deep-link.ts:134-137]()`).

Sources: `[packages/core/src/contracts/deep-link.ts:18-137]`, `[packages/core/test/unit/contracts/deep-link.test.mjs:153-163]`, `[docs/src/content/docs/en/configuration/provider-deeplink.md:1-60]()`

---

# Page: Account Monitoring and Meters

# Account Monitoring and Meters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/providers/account-service.ts](packages/core/src/providers/account-service.ts)
- [packages/core/src/providers/account-webcontent.ts](packages/core/src/providers/account-webcontent.ts)
- [packages/core/src/providers/presets/index.ts](packages/core/src/providers/presets/index.ts)
- [packages/core/src/providers/presets/infistar-ai/index.ts](packages/core/src/providers/presets/infistar-ai/index.ts)
- [packages/core/src/providers/presets/opencode-go/index.ts](packages/core/src/providers/presets/opencode-go/index.ts)
- [packages/core/src/usage/billing-sync.ts](packages/core/src/usage/billing-sync.ts)
- [packages/core/src/usage/normalization.ts](packages/core/src/usage/normalization.ts)
- [packages/core/test/unit/providers/opencode-go-usage.test.mjs](packages/core/test/unit/providers/opencode-go-usage.test.mjs)
- [packages/core/test/unit/providers/provider-account-service.test.mjs](packages/core/test/unit/providers/provider-account-service.test.mjs)
- [packages/core/test/unit/providers/provider-preset-utils.test.mjs](packages/core/test/unit/providers/provider-preset-utils.test.mjs)
- [packages/core/test/unit/usage/usage-normalization.test.mjs](packages/core/test/unit/usage/usage-normalization.test.mjs)
- [packages/electron/bundled-plugins/new-api-account/README.md](packages/electron/bundled-plugins/new-api-account/README.md)
- [packages/electron/bundled-plugins/new-api-account/index.cjs](packages/electron/bundled-plugins/new-api-account/index.cjs)
- [packages/electron/bundled-plugins/new-api-account/plugin.json](packages/electron/bundled-plugins/new-api-account/plugin.json)
- [packages/electron/src/main/provider-account-webcontent.ts](packages/electron/src/main/provider-account-webcontent.ts)
- [packages/electron/test/unit/new-api-account-plugin.test.mjs](packages/electron/test/unit/new-api-account-plugin.test.mjs)
- [packages/ui/src/pages/home/shared/options.ts](packages/ui/src/pages/home/shared/options.ts)

</details>



This page documents the provider account monitoring system in Claude Code Router (CCR). This system allows users to track their remaining balance, subscription status, and usage quotas for various AI providers directly within the CCR dashboard and system tray, utilizing connector types, HTTP JSON path mappings, webcontent scraping, and billing synchronization.

## Overview and Purpose

CCR implements account monitoring by fetching usage data from provider-specific endpoints, local agents, or web-scraped sessions. This data is parsed into a standardized set of `ProviderAccountMeter` types and encapsulated within `ProviderAccountSnapshot` objects [packages/core/src/providers/account-service.ts:122-149](). Monitoring is configured under the `account` property of `GatewayProviderConfig` [packages/core/src/providers/account-service.ts:26-57]().

### Data Flow and Code Entities

The following diagram maps natural language configuration concepts to the underlying code entities in `packages/core/src/providers/account-service.ts` and related files.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserConfig["Provider Account Settings & Connectors"]
        MetersUI["Tray & Dashboard Widgets"]
    end

    subgraph "Code Entity Space"
        GatewayProviderConfig["interface GatewayProviderConfig"]
        ProviderAccountConfig["interface ProviderAccountConfig"]
        ProviderAccountConnectorConfig["type ProviderAccountConnectorConfig"]
        ProviderAccountSnapshot["interface ProviderAccountSnapshot"]
        ProviderAccountMeter["interface ProviderAccountMeter"]
        GetProviderAccountSnapshots["function getProviderAccountSnapshots()"]

        UserConfig -->|"defines"| GatewayProviderConfig
        GatewayProviderConfig -->|"has account"| ProviderAccountConfig
        ProviderAccountConfig -->|"contains"| ProviderAccountConnectorConfig
        ProviderAccountConnectorConfig -->|"invoked by"| GetProviderAccountSnapshots
        GetProviderAccountSnapshots -->|"returns"| ProviderAccountSnapshot
        ProviderAccountSnapshot -->|"contains"| ProviderAccountMeter
        ProviderAccountMeter -->|"renders in"| MetersUI
    end

    [packages/core/src/providers/account-service.ts:26-57]() --> GatewayProviderConfig
    [packages/core/src/providers/account-service.ts:28-30]() --> ProviderAccountConfig
    [packages/core/src/providers/account-service.ts:122-149]() --> GetProviderAccountSnapshots
    [packages/core/src/providers/account-service.ts:41-43]() --> ProviderAccountMeter
    [packages/core/src/providers/account-service.ts:46-46]() --> ProviderAccountSnapshot
```
**Sources:** [packages/core/src/providers/account-service.ts:26-57](), [packages/core/src/providers/account-service.ts:122-149]()

## Connector Types

CCR supports multiple connector architectures to retrieve account balances and quotas from upstream providers:

| Connector Type | Description | Key Code / Handler |
| :--- | :--- | :--- |
| `standard` | Uses built-in endpoint paths (`/.well-known/ccr/account`, `/v1/account/limits`) or preset defaults. | `getProviderAccountSnapshots()` [packages/core/src/providers/account-service.ts:122-149]() |
| `http-json` | Queries a custom JSON endpoint using provider API keys or auth headers with custom expression mappings. | `testProviderAccountConnector()` [packages/core/src/providers/account-service.ts:173-183]() |
| `webcontent-json` | Uses Electron partition isolation (`persist:ccr-built-in-browser`) and hidden windows to scrape JSON payload data from web applications. | `createProviderAccountWebContentFetchHandler()` [packages/electron/src/main/provider-account-webcontent.ts:62-114]() |
| `plugin` | Loaded via bundled or user-installed extensions (e.g., `new-api-account`) registering custom resolver functions. | `resolveSubscriptionSelf()` [packages/electron/bundled-plugins/new-api-account/index.cjs:22-70]() |

**Sources:** [packages/core/src/providers/account-service.ts:26-57](), [packages/core/src/providers/account-service.ts:173-183](), [packages/electron/src/main/provider-account-webcontent.ts:62-114](), [packages/electron/bundled-plugins/new-api-account/index.cjs:22-70]()

## HTTP JSON Path Mappings and Expressions

For `http-json` connectors, CCR utilizes `ProviderAccountMappingConfig` to extract metrics from nested JSON responses. Presets like OpenCode Go define specific JSON paths to calculate rolling, weekly, and monthly quotas [packages/core/src/providers/presets/opencode-go/index.ts:6-42]().

```typescript
const openCodeGoUsageMapping: ProviderAccountMappingConfig = {
  meters: [
    {
      id: "opencode_go_5h",
      kind: "quota",
      label: "5h limit",
      limit: 100,
      remaining: "100 - $.usage.rolling.percent",
      resetAt: "$.usage.rolling.resetsAt",
      unit: "%",
      used: "$.usage.rolling.percent",
      window: "5h"
    }
  ]
};
```
*Sources:* [packages/core/src/providers/presets/opencode-go/index.ts:6-18]()

## Webcontent Scraping Connectors

When providers do not expose standard API billing keys, CCR Desktop utilizes web-content session scraping via Electron. The handler spawns a hidden `BrowserWindow` and `WebContentsView` running within a dedicated persistent session partition (`persist:ccr-built-in-browser`) [packages/electron/src/main/provider-account-webcontent.ts:46-114]().

```mermaid
sequenceDiagram
    participant Service as Account Service (account-service.ts)
    participant ElectronHandler as WebContent Fetcher (provider-account-webcontent.ts)
    participant HiddenWindow as Hidden BrowserWindow & WebContentsView
    participant TargetAPI as Provider Web App / API

    Service->>ElectronHandler: fetchProviderAccountWebContentJson(request)
    ElectronHandler->>HiddenWindow: loadURL(request.requestOrigin)
    HiddenWindow->>TargetAPI: HTTP Request with Session Cookies / LocalStorage
    TargetAPI-->>HiddenWindow: HTML / JSON Response
    HiddenWindow->>ElectronHandler: executeJavaScript(fetchScript)
    ElectronHandler-->>Service: { payload: parsedJson }
```
*Sources:* [packages/electron/src/main/provider-account-webcontent.ts:62-114]()

## ProviderAccountMeter Types

Meters categorize metrics into distinct kinds to populate dashboard Bento tiles and system tray progress indicators [packages/core/src/providers/account-service.ts:41-44]().

| Meter Kind | Description | Example / Preset Reference |
| :--- | :--- | :--- |
| `balance` | Monetary funds or remaining token credit values. | Grok prepaid balance [packages/core/test/unit/providers/provider-account-service.test.mjs:67-67]() |
| `quota` | Utilization limits within specific time windows (e.g., 5-hour rolling, weekly, monthly). | OpenCode Go 5h quota [packages/core/src/providers/presets/opencode-go/index.ts:9-18]() |
| `subscription` | Plan tier indicators and active subscription states. | Grok SuperGrok Heavy tier [packages/core/test/unit/providers/provider-account-service.test.mjs:82-82]() |

**Sources:** [packages/core/src/providers/account-service.ts:41-44](), [packages/core/test/unit/providers/provider-account-service.test.mjs:67-82](), [packages/core/src/providers/presets/opencode-go/index.ts:9-18]()

## Billing Synchronization and Telemetry

The gateway includes `GatewayBillingSynchronizer` to ingest real-time billing and usage events (`ccr.fusion-usage.v1`) pushed from internal workers or proxied model clients [packages/core/src/usage/billing-sync.ts:18-30](). 

```mermaid
graph TB
    subgraph "Billing Sync Flow"
        Client[("Model Client / Fusion Worker")] -->|"POST /internal/billing/sync"| Synchronizer["GatewayBillingSynchronizer.handle()"]
        Synchronizer -->|"validate schema & auth token"| Ingest["GatewayBillingSynchronizer.ingest()"]
        Ingest -->|"recordInternalUsageEvent()"| Store["UsageStore"]
    end

    [packages/core/src/usage/billing-sync.ts:44-63]() --> Synchronizer
    [packages/core/src/usage/billing-sync.ts:65-119]() --> Ingest
    [packages/core/src/usage/billing-sync.ts:145-187]() --> Store
```
*Sources:* [packages/core/src/usage/billing-sync.ts:30-187]()

## Tray and Dashboard Display

Account snapshots (`ProviderAccountSnapshot`) retrieved by `getProviderAccountSnapshots()` are consumed by the React UI and tray modules [packages/core/src/providers/account-service.ts:122-149](). 
- **Dashboard Overview View**: Displays balance Bento tiles, usage breakdown charts, and warnings when quota ratios drop below critical thresholds (`<= 0.05` or `<= 0.2` warning) [packages/electron/bundled-plugins/new-api-account/index.cjs:146-155]().
- **System Tray**: Polls live token rates and renders balance progress indicators based on the primary provider account meter.

*Sources:* [packages/core/src/providers/account-service.ts:122-149](), [packages/electron/bundled-plugins/new-api-account/index.cjs:140-156]()

---

# Page: Local Agent Provider Import

# Local Agent Provider Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/providers.md](docs/src/content/docs/en/configuration/providers.md)
- [docs/src/content/docs/zh/configuration/providers.md](docs/src/content/docs/zh/configuration/providers.md)
- [packages/core/src/agents/local-providers/claude-code.ts](packages/core/src/agents/local-providers/claude-code.ts)
- [packages/core/src/agents/local-providers/grok.ts](packages/core/src/agents/local-providers/grok.ts)
- [packages/core/src/agents/local-providers/kimi.ts](packages/core/src/agents/local-providers/kimi.ts)
- [packages/core/src/agents/local-providers/opencode.ts](packages/core/src/agents/local-providers/opencode.ts)
- [packages/core/src/agents/local-providers/service.ts](packages/core/src/agents/local-providers/service.ts)
- [packages/core/src/gateway/core-runtime/local-agent-auth-provider-hook.ts](packages/core/src/gateway/core-runtime/local-agent-auth-provider-hook.ts)
- [packages/core/test/unit/agents/local-agent-provider-claude-code.test.mjs](packages/core/test/unit/agents/local-agent-provider-claude-code.test.mjs)
- [packages/core/test/unit/agents/local-agent-provider-grok.test.mjs](packages/core/test/unit/agents/local-agent-provider-grok.test.mjs)
- [packages/core/test/unit/agents/local-agent-provider-kimi.test.mjs](packages/core/test/unit/agents/local-agent-provider-kimi.test.mjs)
- [packages/core/test/unit/agents/local-agent-provider-opencode.test.mjs](packages/core/test/unit/agents/local-agent-provider-opencode.test.mjs)
- [packages/core/test/unit/gateway/local-agent-auth-provider-hook.test.mjs](packages/core/test/unit/gateway/local-agent-auth-provider-hook.test.mjs)

</details>



The local agent provider detection and import subsystem detects locally logged-in accounts and configuration states across supported AI coding agents—including **Claude Code**, **Codex**, **OpenCode (Zen & Go)**, **Grok CLI**, **Kimi CLI**, and **ZCode**—and imports them as gateway providers within Claude Code Router (CCR). This allows agents to route their requests through CCR's unified infrastructure with full support for OAuth token refresh, provider plugins, and live credential re-reading.

---

## Purpose and Scope

When users add upstream providers, CCR scans standard filesystem paths, credential files, and OS keychains to find existing authentications. By importing these agents, CCR reuses native CLI login states without requiring manual API key copying, while automatically setting up protocol translators, model catalogs, account usage meters, and runtime authentication hooks.

Sources: [packages/core/src/agents/local-providers/service.ts:22-58](), [docs/src/content/docs/en/configuration/providers.md:8-11]()

---

## Detection Mechanism and Code Architecture

The detection system aggregates candidates via `getLocalAgentProviderCandidates()` and provisions gateway configurations through `importLocalAgentProvider()`.

### Core Functions

| Function | File | Purpose |
|----------|------|---------|
| `getLocalAgentProviderCandidates()` | [packages/core/src/agents/local-providers/service.ts:22-31]() | Scans all supported local agents and returns active candidates. |
| `importLocalAgentProvider()` | [packages/core/src/agents/local-providers/service.ts:33-58]() | Converts a selected candidate into a gateway provider and plugin set. |
| `claudeCodeCandidate()` / `importClaudeCodeProvider()` | [packages/core/src/agents/local-providers/claude-code.ts:84-166]() | Scans macOS Keychain or files for Claude Code OAuth tokens. |
| `grokCandidate()` / `importGrokProvider()` | [packages/core/src/agents/local-providers/grok.ts:211-230]() | Detects Grok CLI auth, refreshes expired tokens, and maps media endpoints. |
| `kimiCandidates()` / `importKimiProvider()` | [packages/core/src/agents/local-providers/kimi.ts:83-168]() | Scans Kimi TOML configuration and credential files for OAuth/API keys. |
| `opencodeCandidates()` / `importOpenCodeProvider()` | [packages/core/src/agents/local-providers/opencode.ts:82-186]() | Resolves OpenCode Zen and Go credentials, API keys, and model catalogs. |

### Detection to Gateway Pipeline

The following diagram bridges natural language/filesystem spaces to the corresponding code entities in the CCR core runtime.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FS_CC["~/.claude/credentials.json"]
        KC_CC["macOS Keychain: Claude Code-credentials"]
        FS_GK["~/.grok/auth.json"]
        FS_KM["~/.kimi-code/config.toml"]
        FS_OC["~/.config/opencode/auth.json"]
    end

    subgraph "CodeEntitySpaceScan"
        CC_Scan["claudeCodeCandidate()"]
        GK_Scan["grokCandidate()"]
        KM_Scan["kimiCandidates()"]
        OC_Scan["opencodeCandidates()"]
        Service["getLocalAgentProviderCandidates()"]
    end

    subgraph "CodeEntitySpaceImport"
        Import["importLocalAgentProvider()"]
        Plugins["providerPlugins (OAuth / Auth Hooks)"]
    end

    FS_CC --> CC_Scan
    KC_CC --> CC_Scan
    FS_GK --> GK_Scan
    FS_KM --> KM_Scan
    FS_OC --> OC_Scan

    CC_Scan --> Service
    GK_Scan --> Service
    KM_Scan --> Service
    OC_Scan --> Service

    Service -->|"Candidate List"| Import
    Import --> Plugins
```
Sources: [packages/core/src/agents/local-providers/service.ts:22-58](), [packages/core/src/agents/local-providers/claude-code.ts:84-188](), [packages/core/src/agents/local-providers/grok.ts:211-225](), [packages/core/src/agents/local-providers/kimi.ts:83-113](), [packages/core/src/agents/local-providers/opencode.ts:82-159]()

---

## Supported Agent Scanners

### Claude Code
- **Path and Keychain**: Scans standard credential files [packages/core/src/agents/local-providers/claude-code.ts:198-203]() and the macOS Keychain service `Claude Code-credentials` [packages/core/src/agents/local-providers/claude-code.ts:25-27]().
- **Protocol**: Uses `anthropic_messages` with the `anthropic-beta: oauth-2025-04-20` header [packages/core/src/agents/local-providers/claude-code.ts:95-156]().
- **Quota Meters**: Maps 5-hour, 7-day, Opus/Sonnet, and extra-usage quota utilization metrics [packages/core/src/agents/local-providers/claude-code.ts:55-81]().

### Codex
- **Authentication**: Reads local Codex auth files and model caches [docs/src/content/docs/en/configuration/providers.md:27-32]().
- **Protocol**: Registers under `openai_responses` with model `gpt-5-codex` and local cache extensions [docs/src/content/docs/en/configuration/providers.md:31-33]().

### OpenCode (Zen and Go)
- **Catalog Separation**: Treats `opencode` (Zen) and `opencode-go` (Go subscription) as separate services to prevent model collisions [docs/src/content/docs/en/configuration/providers.md:64-67]().
- **Session Header Forwarding**: For Go requests, forwards `x-claude-code-session-id` or `x-claude-session-id` as `x-opencode-session`, falling back to `metadata.user_id` or a generated `ccr-<uuid>` [docs/src/content/docs/en/configuration/providers.md:74-74]().
- **Usage Meters**: Fetches `GET https://opencode.ai/zen/go/v1/usage` for Go account quotas [docs/src/content/docs/en/configuration/providers.md:75-75]().

### Grok CLI
- **Endpoint**: Defaults to `https://cli-chat-proxy.grok.com/v1` [packages/core/src/agents/local-providers/grok.ts:39-39]().
- **Capabilities**: Automatically provisions OpenAI Responses, Image Generations (`grok-imagine-image-quality`), and xAI Video Generations (`grok-imagine-video`) [packages/core/test/unit/agents/local-agent-provider-grok.test.mjs:44-48]().
- **Billing Connectors**: Configures billing and subscription HTTP-JSON connectors with extensive JSONPath matchers [packages/core/src/agents/local-providers/grok.ts:40-184]().

### Kimi CLI
- **Config**: Reads managed TOML configurations under `~/.kimi-code/config.toml` or `~/.kimi/` [docs/src/content/docs/en/configuration/providers.md:53-53]().
- **Protocol**: Configures `openai_chat_completions` with model metadata supporting custom reasoning levels and context sizes [packages/core/test/unit/agents/local-agent-provider-kimi.test.mjs:22-51]().

---

## OAuth Refresh and Auth Provider Hooks

Imported local agent credentials that rely on OAuth (such as Claude Code, Grok, and Kimi) do not rely solely on static token snapshots taken at import time. Instead, CCR implements runtime auth provider hooks that re-read or refresh credentials on-the-fly.

### Dynamic Token Re-reading Flow

```mermaid
graph TD
    subgraph "RequestPipeline"
        Req["Incoming Gateway Request"] --> Hook["providerHooks.authenticate()"]
    end

    subgraph "AuthHookRuntime"
        Hook --> Check{"Agent Type?"}
        Check -->|Claude Code| ReadDisk["readClaudeCodeOauth() / readKeychain()"]
        Check -->|Grok / Kimi| CheckExp{"Token Expired?"}
        CheckExp -->|Yes| Refresh["Perform OIDC Token Refresh"]
        CheckExp -->|No| UseCached["Use Active Access Token"]
        Refresh --> Persist["Atomically Persist to Disk"]
    end

    subgraph "Upstream Dispatch"
        ReadDisk --> Upstream["Inject Authorization Header"]
        UseCached --> Upstream
        Persist --> Upstream
    end
```
Sources: [packages/core/src/agents/local-providers/grok.ts:187-202](), [packages/core/src/agents/local-providers/kimi.ts:57-76](), [packages/core/test/unit/gateway/local-agent-auth-provider-hook.test.mjs:108-149]()

- **Claude Code Live Re-read**: To support token rotation performed by the interactive Claude Code CLI without gateway restarts, the Claude Code auth hook re-reads on-disk or keychain access tokens on every incoming request [packages/core/test/unit/gateway/local-agent-auth-provider-hook.test.mjs:108-112]().
- **OIDC Token Refresh**: For Grok and Kimi, if the access token is expired or expiring, the hook executes an OIDC token refresh request, updates the local auth record atomically, and attaches the newly minted token to the upstream request [packages/core/test/unit/gateway/local-agent-auth-provider-hook.test.mjs:14-35](), [packages/core/test/unit/agents/local-agent-provider-kimi.test.mjs:99-139]().

Sources: [packages/core/src/agents/local-providers/service.ts:22-58](), [packages/core/src/agents/local-providers/claude-code.ts:84-188](), [packages/core/src/agents/local-providers/grok.ts:211-230](), [packages/core/src/agents/local-providers/kimi.ts:83-145](), [packages/core/src/agents/local-providers/opencode.ts:82-186](), [packages/core/test/unit/gateway/local-agent-auth-provider-hook.test.mjs:14-149]()

---

# Page: Routing Configuration

# Routing Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/routing.md](docs/src/content/docs/en/configuration/routing.md)
- [docs/src/content/docs/zh/configuration/routing.md](docs/src/content/docs/zh/configuration/routing.md)
- [packages/core/src/gateway/claude-code-router-plugin.ts](packages/core/src/gateway/claude-code-router-plugin.ts)
- [packages/core/test/unit/gateway/codex-patch-bridge.test.mjs](packages/core/test/unit/gateway/codex-patch-bridge.test.mjs)
- [packages/core/test/unit/gateway/router-builtins.test.mjs](packages/core/test/unit/gateway/router-builtins.test.mjs)
- [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs](packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs)
- [packages/core/test/unit/routing/route-script-runtime.test.mjs](packages/core/test/unit/routing/route-script-runtime.test.mjs)

</details>



The routing system in Claude Code Router (CCR) acts as a local orchestration and decision-making layer that determines which upstream provider, credential pool, and model serves an incoming request `[packages/core/src/gateway/claude-code-router-plugin.ts:52-70]()`. Unlike static API gateways, CCR evaluates request content, built-in agent headers, subagent tags, and user-defined rules to dynamically select or rewrite target models and route configurations `[docs/src/content/docs/en/configuration/routing.md:12-32]()`.

This page provides a high-level overview of the routing subsystem. For detailed technical specifications, refer to the child pages linked below.

## Routing Rules and Policy Engine

Custom routing in CCR is driven by sequential `RouterRule` definitions evaluated by the policy engine `[docs/src/content/docs/en/configuration/routing.md:66-68]()`. Each rule defines match conditions against `request.header` or `request.body`, and a set of rewrite operations that transform parameters before they reach upstream providers `[docs/src/content/docs/en/configuration/routing.md:74-80]`. When standard condition operators are insufficient, Node.js route scripts executed via a secure worker runtime provide programmatic control over model selection and request transformation `[docs/src/content/docs/en/configuration/routing.md:84-113]()`.

For condition operators, rewrite actions, rule evaluation order, and script testing utilities, see [Routing Rules](#6.1).

### Gateway Routing Logic

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        Req["ClientRequestPayload"]
    end

    subgraph "CodeEntitySpace"
        Plugin["ClaudeCodeRouterPlugin"]
        Compiler["compileRouterConfig()"]
        RuleEngine["resolveConfiguredRouteDecision()"]
        ScriptRuntime["RouteScriptRuntime"]
    end

    Req --> Plugin
    Plugin --> Compiler
    Compiler --> RuleEngine
    RuleEngine -->|"Script Evaluation"| ScriptRuntime
```

Sources: [packages/core/src/gateway/claude-code-router-plugin.ts:52-121](), [docs/src/content/docs/en/configuration/routing.md:66-85]()

## Subagent and Workflow Routing

For coding agents that spawn child tasks (such as Claude Code subagents, tasks, and workflows), CCR injects model descriptions into tool definitions and extracts `<CCR-SUBAGENT-MODEL>` tags from prompt streams `[docs/src/content/docs/en/configuration/routing.md:16-32]()`. This allows parent agents to dynamically direct subagents to cost-effective, specialized, or long-context models without manual configuration changes in the underlying CLI tool `[docs/src/content/docs/en/configuration/routing.md:46-54]()`.

For details on tag mechanics, tool description injection, and virtual suffix handling, see [Subagent and Workflow Routing](#6.2).

## Fallback, Credential Pools and Model Chains

To ensure high availability and resilience against upstream rate limits (`429`) or provider outages (`5xx`), CCR supports multi-tier failover mechanisms `[docs/src/content/docs/en/configuration/routing.md:5-5]()`. When a model request fails, the upstream executor classifies the failure, rotates credentials across pools, applies exponential backoff, and sequences through fallback targets defined in the router configuration `[docs/src/content/docs/en/configuration/routing.md:144-165]()`.

For failure classification, retry behavior, and credential rotation strategies, see [Fallback, Credential Pools and Model Chains](#6.3).

## Model Discovery and Catalog

The model registry and catalog handle dynamic model enumeration, synchronization with upstream endpoints (`/v1/models`), Claude CLI bootstrapping, context window resolution, and capability overrides `[packages/core/src/gateway/claude-code-router-plugin.ts:12-12]()`. Descriptions assigned to models in the catalog serve as the enablement switch for subagent auto-routing prompts `[docs/src/content/docs/en/configuration/routing.md:35-37]()`.

For details on registry caching, catalog generation, and context window mapping, see [Model Discovery and Catalog](#6.4).

### Configuration Entity Mapping

```mermaid
classDiagram
    class AppConfig {
        +RouterConfig Router
        +GatewayProviderConfig[] Providers
    }
    class RouterConfig {
        +RouterRule[] rules
        +RouterFallbackConfig fallback
        +RouterBuiltInRulesConfig builtInRules
    }
    class RouterRule {
        +string name
        +RouterRuleCondition condition
        +RouterRuleRewrite[] rewrites
        +boolean enabled
    }
    class CompiledRouterConfig {
        +ModelRegistry modelRegistry
        +CompiledRouterRule[] rules
    }

    AppConfig *-- RouterConfig
    RouterConfig *-- RouterRule
    CompiledRouterConfig --> RouterConfig : "compiles via compileRouterConfig"
```

Sources: [packages/core/src/gateway/claude-code-router-plugin.ts:52-60](), [docs/src/content/docs/en/configuration/routing.md:66-80]()

---

# Page: Routing Rules

# Routing Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/routing.md](docs/src/content/docs/en/configuration/routing.md)
- [docs/src/content/docs/zh/configuration/routing.md](docs/src/content/docs/zh/configuration/routing.md)
- [packages/core/src/agents/request-enricher.ts](packages/core/src/agents/request-enricher.ts)
- [packages/core/src/routing/config-compiler.ts](packages/core/src/routing/config-compiler.ts)
- [packages/core/src/routing/contracts.ts](packages/core/src/routing/contracts.ts)
- [packages/core/src/routing/execution-plan.ts](packages/core/src/routing/execution-plan.ts)
- [packages/core/src/routing/failure-classifier.ts](packages/core/src/routing/failure-classifier.ts)
- [packages/core/src/routing/policy-engine.ts](packages/core/src/routing/policy-engine.ts)
- [packages/core/src/routing/protocol-adapter.ts](packages/core/src/routing/protocol-adapter.ts)
- [packages/core/test/unit/gateway/codex-patch-bridge.test.mjs](packages/core/test/unit/gateway/codex-patch-bridge.test.mjs)
- [packages/core/test/unit/gateway/gateway-billing-sync.test.mjs](packages/core/test/unit/gateway/gateway-billing-sync.test.mjs)
- [packages/core/test/unit/routing/route-script-runtime.test.mjs](packages/core/test/unit/routing/route-script-runtime.test.mjs)
- [packages/ui/src/pages/home/shared/routing.ts](packages/ui/src/pages/home/shared/routing.ts)
- [packages/ui/src/pages/home/shared/virtual-models.ts](packages/ui/src/pages/home/shared/virtual-models.ts)

</details>



The routing system in Claude Code Router (CCR) is responsible for intercepting incoming LLM requests and determining the optimal provider, model, and request parameters. It supports built-in agent detection, complex conditional rules, Node.js route scripts via `RouteScriptRuntime`, and dynamic request rewrites through a structured policy engine.

---

## Purpose and Scope

The routing engine operates as a pipeline managed by the gateway plugin layer. It evaluates requests against multiple logic tiers:
1.  **Built-in Agent Logic**: Specialized handling for Claude Code and Codex, including subagent tag extraction and tool protocol bridging [docs/src/content/docs/en/configuration/routing.md:10-63]().
2.  **Configured Router Rules**: A prioritized list of user-defined rules (`RouterRule`) compiled via `compileRouterConfig` (`packages/core/src/routing/config-compiler.ts:46-70`) that match request headers or body content to apply rewrites.
3.  **Node.js Route Scripts**: Programmatic routing executed in isolated workers through `RouteScriptRuntime` (`packages/core/test/unit/routing/route-script-runtime.test.mjs:11-194]`).
4.  **Policy Engine**: Evaluates ordered policies using `RoutePolicyEngine` (`packages/core/src/routing/policy-engine.ts:11-23`) to resolve the final `RouteDecision` (`packages/core/src/routing/contracts.ts:45-52`).

Sources: [docs/src/content/docs/en/configuration/routing.md:8-70](), [packages/core/src/routing/config-compiler.ts:46-70](), [packages/core/src/routing/contracts.ts:45-52](), [packages/core/src/routing/policy-engine.ts:11-23]()

---

## Routing Pipeline Architecture

The routing architecture bridges high-level user configuration with underlying TypeScript code entities.

Title: "CCR Routing Pipeline Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      Req["IncomingLLMRequest"]
      BuiltInUI["Built-in Agent Config"]
      CustomUI["Custom Rules UI"]
    end

    subgraph "CodeEntitySpace"
      Plugin["ClaudeCodeRouterPlugin"]
      Compiler["compileRouterConfig()<br/>packages/core/src/routing/config-compiler.ts"]
      Engine["RoutePolicyEngine<TContext, TDecision><br/>packages/core/src/routing/policy-engine.ts"]
      Runtime["RouteScriptRuntime<br/>packages/core/routing/route-script-runtime.ts"]
      Adapter["protocol-adapter.ts<br/>adaptRouteRequestBody()"]
    end

    Req --> Plugin
    BuiltInUI --> Compiler
    CustomUI --> Compiler
    Compiler --> Engine
    Plugin --> Engine
    Engine --> Runtime
    Engine --> Adapter
```

**Key Pipeline Steps:**
1.  **Compilation**: `compileRouterConfig` validates app configuration, building a `ModelRegistry` and compiling rule sets into `CompiledRouterRule` objects [packages/core/src/routing/config-compiler.ts:46-70]().
2.  **Policy Evaluation**: `RoutePolicyEngine.evaluate()` iterates through configured policies and returns the first matching decision [packages/core/src/routing/policy-engine.ts:11-23]().
3.  **Protocol Adaptation**: Incoming requests undergo body/path normalization via `protocol-adapter.ts` before reaching upstream executors [packages/core/src/routing/protocol-adapter.ts:8-16]().

Sources: [packages/core/src/routing/config-compiler.ts:46-70](), [packages/core/src/routing/policy-engine.ts:11-23](), [packages/core/src/routing/protocol-adapter.ts:8-16]()

---

## Router Rule Types, Conditions, and Compilation

A `RouterRule` consists of a condition or script, along with a set of rewrite actions and fallback specifications [docs/src/content/docs/en/configuration/routing.md:74-81]().

### Condition Operators and Target Resolution

CCR supports exact matching, numeric comparisons, string prefixes, and deep content inspection:
- **Headers**: Evaluated case-insensitively against incoming request headers [docs/src/content/docs/en/configuration/routing.md:139-142]().
- **Body**: Supports dot-notation paths (e.g., `messages.0.role`) to navigate JSON payloads [docs/src/content/docs/en/configuration/routing.md:118-125]().
- **Compilation Diagnostics**: During compilation, `compileRouterRule` checks for configuration errors such as `rule-model-not-configured`, `rule-provider-model-conflict`, and `rule-rewrite-invalid` [packages/core/src/routing/config-compiler.ts:120-180]().

Sources: [docs/src/content/docs/en/configuration/routing.md:74-84](), [packages/core/src/routing/config-compiler.ts:120-180]()

---

## Rewrite Operations

When a rule matches, the gateway executes rewrite operations to modify the request payload or headers prior to upstream dispatch [docs/src/content/docs/en/configuration/routing.md:78-79]().

| Operation | Action |
| :--- | :--- |
| **Set** | Sets a value at the target path, typically used for target model remapping [docs/src/content/docs/en/configuration/routing.md:78-79](). |
| **Delete** | Removes a field or header from the request object. |
| **Append to array** | Appends items to target arrays. |
| **Insert at start** | Prepends items to target arrays. |
| **Remove from array** | Filters out matching elements from an array. |
| **Replace in array** | Replaces matching elements within an array. |

Sources: [docs/src/content/docs/en/configuration/routing.md:78-79](), [packages/ui/src/pages/home/shared/routing.ts:128-146]()

---

## Built-in Agent Routing & Protocol Adaptation

### Claude Code Subagent Mechanism and Codex Patch Bridge
- **Subagent Auto-Routing**: Extracts `<CCR-SUBAGENT-MODEL>provider/model</CCR-SUBAGENT-MODEL>` tags from prompt messages and reroutes the execution plan accordingly [docs/src/content/docs/en/configuration/routing.md:18-32]().
- **Codex Patch Bridge**: Adapts Codex's custom `apply_patch` tool into standard `virtual_apply_patch` function calls for third-party non-GPT models using `protocol-adapter.ts` and request transformation utilities [docs/src/content/docs/en/configuration/routing.md:58-62]().

Sources: [docs/src/content/docs/en/configuration/routing.md:18-62](), [packages/core/src/routing/protocol-adapter.ts:1-53]()

---

## Node.js Route Scripts and `RouteScriptRuntime`

When static condition rules are insufficient, rule types can be set to `script` to execute asynchronous Node.js JavaScript functions [docs/src/content/docs/en/configuration/routing.md:84-101]().

Title: "Route Script Runtime Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      ScriptFile["UserJavaScriptFile<br/>(.js/.mjs/.cjs)"]
      TestUI["Test Request JSON UI"]
    end

    subgraph "CodeEntitySpace"
      Runtime["RouteScriptRuntime<br/>packages/core/routing/route-script-runtime.ts"]
      Worker["route-script-worker.js<br/>Async Worker Process"]
      ContextBuilder["buildRouteScriptInput()<br/>route-script-context.ts"]
    end

    TestUI --> ContextBuilder
    ScriptFile --> Runtime
    Runtime --> Worker
    ContextBuilder --> Worker
    Worker -->|"Returns Decision/Rewrites"| Runtime
```

**Implementation Details:**
- **Isolation**: Scripts execute within isolated worker threads (`RouteScriptRuntime`) with strict source size limits (`ROUTER_SCRIPT_MAX_SOURCE_BYTES`) and execution timeouts [packages/core/test/unit/routing/route-script-runtime.test.mjs:154-194]().
- **Input Context**: `buildRouteScriptInput` constructs a frozen request context (`input`) exposing headers, method, URL, and pre-parsed summaries (`summary.lastUserText`, `summary.toolNames`, `summary.hasImage`) [packages/core/test/unit/routing/route-script-runtime.test.mjs:60-136]().
- **API Helpers**: Provides controlled utility functions such as `api.hash()` and `api.fetch()` within script executions [packages/core/test/unit/routing/route-script-runtime.test.mjs:153-190]().

Sources: [docs/src/content/docs/en/configuration/routing.md:84-184](), [packages/core/test/unit/routing/route-script-runtime.test.mjs:11-194]()

---

## Policy Engine and Evaluation Order

The evaluation order follows a strict precedence:
1.  **Built-in Agent Rules**: Claude Code and Codex routes [docs/src/content/docs/en/configuration/routing.md:8-63]().
2.  **Custom Router Rules**: Evaluated sequentially in list order via `RoutePolicyEngine` [docs/src/content/docs/en/configuration/routing.md:67-68](), [packages/core/src/routing/policy-engine.ts:11-23]().
3.  **Default Routing Fallbacks**: Fallback target chains when primary models fail [docs/src/content/docs/en/configuration/routing.md:150-163]().

Sources: [docs/src/content/docs/en/configuration/routing.md:8-68](), [packages/core/src/routing/policy-engine.ts:11-23]()

---

## Fallback and Failure Classification

When an upstream request fails, `classifyRouteFailure` classifies the HTTP status code into categories (`client`, `rate-limit`, `retryable`, `server`) to determine whether fallback or retry logic should be invoked [packages/core/src/routing/failure-classifier.ts:10-31]().

Sources: [packages/core/src/routing/failure-classifier.ts:10-31]()

---

# Page: Subagent and Workflow Routing

# Subagent and Workflow Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/gateway/claude-code-router-plugin.ts](packages/core/src/gateway/claude-code-router-plugin.ts)
- [packages/core/src/gateway/core-runtime/router-plugin.ts](packages/core/src/gateway/core-runtime/router-plugin.ts)
- [packages/core/test/unit/gateway/router-builtins.test.mjs](packages/core/test/unit/gateway/router-builtins.test.mjs)
- [packages/core/test/unit/gateway/router-plugin.test.mjs](packages/core/test/unit/gateway/router-plugin.test.mjs)
- [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs](packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs)

</details>



This page details the **CCR-SUBAGENT-MODEL** mechanism, which allows Claude Code subagents, tasks, and workflows to specify their target provider and model via special tags embedded in message prompts. This page also covers tool description injection, tag extraction and routing, and virtual suffix handling for extended context variants.

---

## Overview and Scope

Claude Code frequently spawns sub-processes to handle specialized tasks using built-in tools like `Agent`, `Task`, or `Workflow`. Each spawned entity receives its own prompt context. The subagent routing subsystem allows CCR to inject available model catalogs and descriptions into these tool descriptions, empowering the main agent to choose a specialized model for sub-tasks and embed a `<CCR-SUBAGENT-MODEL>` tag. CCR then extracts this tag during `ClaudeCodeRouterPlugin.routeRequest()` to route the subagent's request independently.

**Sources:** [packages/core/src/gateway/claude-code-router-plugin.ts:78-88](), [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs:7-46]()

---

## The CCR-SUBAGENT-MODEL Tag Mechanism

Subagent model specifications rely on XML-style tags embedded at the head of the system prompt or message sequence.

### Tag Format
```text
<CCR-SUBAGENT-MODEL>provider/model</CCR-SUBAGENT-MODEL>
```

| Component | Description | Example |
|-----------|-------------|---------|
| **Provider/Model** | The fully qualified CCR model selector string | `Provider/claude-fable-5` |

### Injection and Extraction Pipeline
1. **Tool Description Injection**: When a request from Claude Code is processed by `ClaudeCodeRouterPlugin.routeRequest()`, the gateway checks for built-in agent route matches (`builtInAgentRouteMatches`) [packages/core/src/gateway/claude-code-router-plugin.ts:87]().
2. **Instruction Injection**: CCR modifies the `Agent`, `Task`, and `Workflow` tool descriptions using `injectClaudeCodeAgentToolDescription` and `injectClaudeCodeToolHubInstructions` [packages/core/src/gateway/claude-code-router-plugin.ts:81-82]().
3. **Billing System Stripping**: CCR removes the `x-anthropic-billing-header` system message injected by Claude Code via `removeClaudeCodeBillingSystemHeader` [packages/core/src/gateway/claude-code-router-plugin.ts:83]().
4. **Tag Extraction**: The subagent model is extracted and removed from the body via `extractAndRemoveClaudeCodeSubagentModelTag` [packages/core/src/gateway/claude-code-router-plugin.ts:84]().

**Sources:** [packages/core/src/gateway/claude-code-router-plugin.ts:78-88]()

---

## Implementation Data Flow

The following diagram illustrates how incoming subagent requests flow through `ClaudeCodeRouterPlugin` and invoke extraction routines.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""ClaudeCodeClientPrompt""] --> B[""AgentOrTaskToolDescription""]
    end

    subgraph "CodeEntitySpace"
        C[""ClaudeCodeRouterPlugin.routeRequest""] --> D[""builtInAgentRouteMatches""]
        D --> E[""injectClaudeCodeAgentToolDescription""]
        E --> F[""removeClaudeCodeBillingSystemHeader""]
        F --> G[""extractAndRemoveClaudeCodeSubagentModelTag""]
        G --> H[""resolveConfiguredRouteDecision""]
    end

    A --> C
    B --> D

    style C fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [packages/core/src/gateway/claude-code-router-plugin.ts:62-92]()

---

## Virtual Suffix Handling

When dealing with extended context variants (such as the `[1m]` virtual suffix for 1-million context windows), profile models or environment variables like `CLAUDE_CODE_SUBAGENT_MODEL` can occasionally carry suffixed strings into subagent remapping paths. 

According to test scenarios (such as Issue #1693 fixes), CCR normalizes and strips these virtual suffixes during subagent remapping before upstream forwarding to prevent 404 upstream errors [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs:7-12]().

```mermaid
graph TD
    subgraph "VirtualSuffixProcessing"
        M[""SubagentModelInput<br/>Provider/claude-fable-5[1m]""] --> S[""NormalizeVirtualSuffix<br/>stripClaudeAppGatewayOneMillionContextSuffix""]
        S --> U[""UpstreamDispatcher<br/>Provider/claude-fable-5""]
    end

    style M fill:#fff,stroke:#333,stroke-width:2px
    style S fill:#fff,stroke:#333,stroke-width:2px
    style U fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [packages/core/src/gateway/claude-code-router-plugin.ts:8-8](), [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs:7-121]()

---

## Routing Decision Hierarchy

Subagent routing rules are prioritized early to ensure delegated sub-tasks adhere to model choices specified by the main agent.

```mermaid
flowchart TD
    Start[""IncomingRequest""] --> Detect[""builtInAgentRouteMatches""]
    Detect -- "Match" --> ExtractTag[""extractAndRemoveClaudeCodeSubagentModelTag""]
    ExtractTag -- "Tag Found" --> SubagentDecision[""builtin:claude-code-subagent""]
    ExtractTag -- "No Tag" --> ProfileCheck[""Check Agent Profile Model""]
    ProfileCheck --> CustomRouter[""CUSTOM_ROUTER_PATH / Rules""]

    style Start fill:#fff,stroke:#333,stroke-width:2px
    style SubagentDecision fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [packages/core/src/gateway/claude-code-router-plugin.ts:78-95]()

---

## Configuration and Usage

### Environment Overrides
Subagents can also be directed using environment variables configured within profile definitions, such as `CLAUDE_CODE_SUBAGENT_MODEL`, which undergo identical virtual suffix normalization [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs:123-138]().

### Verification
When a subagent request matches via the tag mechanism, the resulting route entry records `builtin:claude-code-subagent` or `builtin:claude-code-subagent-env` as its resolution reason [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs:85-137]().

**Sources:** [packages/core/src/gateway/claude-code-router-plugin.ts:78-95](), [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs:123-138]()

---

# Page: Fallback, Credential Pools and Model Chains

# Fallback, Credential Pools and Model Chains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/agents/request-enricher.ts](packages/core/src/agents/request-enricher.ts)
- [packages/core/src/gateway/features/anthropic-response-model.ts](packages/core/src/gateway/features/anthropic-response-model.ts)
- [packages/core/src/gateway/internal/clock.ts](packages/core/src/gateway/internal/clock.ts)
- [packages/core/src/gateway/upstream/executor.ts](packages/core/src/gateway/upstream/executor.ts)
- [packages/core/src/routing/config-compiler.ts](packages/core/src/routing/config-compiler.ts)
- [packages/core/src/routing/contracts.ts](packages/core/src/routing/contracts.ts)
- [packages/core/src/routing/execution-plan.ts](packages/core/src/routing/execution-plan.ts)
- [packages/core/src/routing/failure-classifier.ts](packages/core/src/routing/failure-classifier.ts)
- [packages/core/src/routing/policy-engine.ts](packages/core/src/routing/policy-engine.ts)
- [packages/core/src/routing/protocol-adapter.ts](packages/core/src/routing/protocol-adapter.ts)
- [packages/core/test/unit/gateway/anthropic-response-model.test.mjs](packages/core/test/unit/gateway/anthropic-response-model.test.mjs)
- [packages/core/test/unit/gateway/gateway-billing-sync.test.mjs](packages/core/test/unit/gateway/gateway-billing-sync.test.mjs)
- [packages/core/test/unit/gateway/upstream-executor.test.mjs](packages/core/test/unit/gateway/upstream-executor.test.mjs)

</details>



This page details the implementation of fallback targets, model chains, failure classification, credential rotation, and retry mechanics within the upstream executor and routing subsystem of Claude Code Router (CCR).

## Purpose and Scope

The upstream executor (`packages/core/src/gateway/upstream/executor.ts`) [packages/core/src/gateway/upstream/executor.ts:1-3]() handles dispatching requests to upstream LLM providers. When primary targets fail due to rate limits (`429`), network partitions, or server errors (`5xx`), CCR applies resilient strategies including status-based retries, credential pool rotation, and multi-model chain fallbacks.

**Key capabilities:**
- **Failure Classification**: Distinguishing between client errors, rate limits, retryable conditions, and server faults (`packages/core/src/routing/failure-classifier.ts`) [packages/core/src/routing/failure-classifier.ts:1-18]().
- **Credential Rotation**: Cycling through provider credentials and handling cooldowns (`packages/core/src/providers/credential-pool.ts`) [packages/core/src/gateway/upstream/executor.ts:13]().
- **Model Chains**: Executing fallback model sequences when model-chain fallback mode is active (`packages/core/src/routing/failure-classifier.ts:10-18`) [packages/core/src/routing/failure-classifier.ts:10-18]().
- **Protocol Adaptation & Capability Routing**: Rewriting model selectors and headers across provider boundaries during fallback attempts (`packages/core/src/gateway/upstream/executor.ts:32-64`) [packages/core/src/gateway/upstream/executor.ts:32-64]().

---

## Failure Classification and Execution Modes

CCR classifies HTTP status codes returned by upstream providers to determine whether an attempt should trigger a retry or a fallback transition.

The classification logic is implemented in `classifyRouteFailure` (`packages/core/src/routing/failure-classifier.ts`) [packages/core/src/routing/failure-classifier.ts:10-18]():

```typescript
export function classifyRouteFailure(statusCode: number, mode: RouterFallbackMode): RouteFailureDecision {
  const failureClass = classifyStatus(statusCode);
  return {
    failureClass,
    shouldFallback: mode === "model-chain"
      ? statusCode >= 400
      : failureClass === "retryable" || failureClass === "rate-limit" || failureClass === "server"
  };
}
```[packages/core/src/routing/failure-classifier.ts:10-18]()

Status categorization via `classifyStatus` (`packages/core/src/routing/failure-classifier.ts`) [packages/core/src/routing/failure-classifier.ts:20-31]() assigns statuses into `rate-limit` (`429`), `retryable` (`408`, `409`), `server` (`>= 500`), and `client` (`< 400` or others). Under `model-chain` mode, any HTTP status `>= 400` initiates a fallback to the next model in the chain [packages/core/src/routing/failure-classifier.ts:10-18]().

**Diagram: Failure Classification to Execution Mapping**
This diagram maps natural language routing failure concepts to the code functions `classifyRouteFailure` and `classifyStatus`.

```mermaid
graph TD
    Response["Upstream HTTP Response"] --> CheckStatus["classifyStatus(statusCode)"]
    CheckStatus --> Status429["Status 429 -> rate-limit"]
    CheckStatus --> Status408["Status 408/409 -> retryable"]
    CheckStatus --> Status5xx["Status >= 500 -> server"]
    CheckStatus --> StatusOther["Other -> client"]
    
    Status429 --> Classify["classifyRouteFailure(statusCode, mode)"]
    Status408 --> Classify
    Status5xx --> Classify
    StatusOther --> Classify
    
    Classify --> ModeCheck{"RouterFallbackMode"}
    ModeCheck -- "model-chain" --> ModelChainTrigger["shouldFallback = statusCode >= 400"]
    ModeCheck -- "retry/default" --> RetryTrigger["shouldFallback = retryable || rate-limit || server"]
```

Sources: [packages/core/src/routing/failure-classifier.ts:1-31]()

---

## Upstream Request Pipeline and Attempt Preparation

When an incoming request arrives at the gateway, `applyProviderCapabilityRouting` (`packages/core/src/gateway/upstream/executor.ts`) [packages/core/src/gateway/upstream/executor.ts:32-64]() prepares headers, target providers, and model selectors for the active protocol.

```typescript
export function applyProviderCapabilityRouting(input: {
  body?: Buffer;
  config: AppConfig;
  fallback: RouterFallbackConfig;
  headers: Record<string, string>;
  path: string;
  routedModel?: string;
}): { body?: Buffer; fallback: RouterFallbackConfig; routedModel?: string }
```[packages/core/src/gateway/upstream/executor.ts:32-39]()

The executor builds an attempt plan via `prepareGatewayUpstreamAttemptForTest` (`packages/core/src/gateway/upstream/executor.ts`) [packages/core/src/gateway/upstream/executor.ts:67-117](), mapping credentials and route selectors into a normalized format before executing the fetch operation.

**Diagram: Upstream Attempt Preparation Space**
This diagram bridges configuration and execution state to code functions in `executor.ts`.

```mermaid
graph TD
    Req["Incoming HTTP Request"] --> CapRouting["applyProviderCapabilityRouting()"]
    CapRouting --> RewriteHeaders["rewriteProviderHeader()"]
    CapRouting --> RewriteModel["rewriteModelSelectorForProtocol()"]
    RewriteModel --> PrepAttempt["prepareUpstreamCredentialAttempt()"]
    PrepAttempt --> AttemptPlan["UpstreamAttempt Struct"]
    AttemptPlan --> FetchExec["fetchUpstreamWithFallback()"]
```

Sources: [packages/core/src/gateway/upstream/executor.ts:32-117]()

---

## Credential Pools and Rotation

Providers often manage multiple credentials (API keys or tokens). CCR maintains credential limit states and health metrics through the credential pool module (`packages/core/src/providers/credential-pool.ts`) [packages/core/src/gateway/upstream/executor.ts:13]().

- **Spillover Threshold**: Defined by `providerCredentialSpilloverThreshold = 0.8` (`packages/core/src/gateway/upstream/executor.ts`) [packages/core/src/gateway/upstream/executor.ts:27](), triggering pool rotation or spillover when an API key approaches 80% of its rate/token limits.
- **Cooldown & Outcomes**: The executor checks credential cooldowns via `readProviderCredentialCooldown` and records failures or successes using `recordProviderCredentialOutcome` (`packages/core/src/gateway/upstream/executor.ts`) [packages/core/src/gateway/upstream/executor.ts:13]().

Sources: [packages/core/src/gateway/upstream/executor.ts:13-27]()

---

## Retry Delays and Abort Handling

When a retryable error or rate limit is encountered, `fetchUpstreamWithFallback` computes backoff delays using `retryDelayAfterNetworkError` and `retryDelayAfterStatus` (`packages/core/src/gateway/upstream/executor.ts`) [packages/core/src/gateway/upstream/executor.ts:21]().

The utility function `delay` (`packages/core/src/gateway/internal/clock.ts`) [packages/core/src/gateway/internal/clock.ts:3-21]() handles asynchronous backoff while respecting an `AbortSignal`:

```typescript
export function delay(ms: number, signal?: AbortSignal): Promise<void> {
  if (signal?.aborted) {
    return Promise.resolve();
  }

  return new Promise((resolve) => {
    let timer: ReturnType<typeof setTimeout> | undefined;
    const complete = () => {
      if (timer !== undefined) {
        clearTimeout(timer);
      }
      signal?.removeEventListener("abort", complete);
      resolve();
    };

    signal?.addEventListener("abort", complete, { once: true });
    timer = setTimeout(complete, ms);
  });
}
```[packages/core/src/gateway/internal/clock.ts:3-21]()

If a client aborts during backoff or retry polling, retry loops terminate immediately [packages/core/test/unit/gateway/upstream-executor.test.mjs:15-60](). Furthermore, unfinished error bodies are safely cancelled during fallback transitions without waiting for stream drains [packages/core/test/unit/gateway/upstream-executor.test.mjs:71-115]().

Sources: [packages/core/src/gateway/internal/clock.ts:3-21](), [packages/core/src/gateway/upstream/executor.ts:21](), [packages/core/test/unit/gateway/upstream-executor.test.mjs:15-115]()

---

## Model Chains and OpenRouter Constraints

When executing model chains (`model-chain` fallback mode), if a primary model fails, CCR switches to subsequent models defined in `RouterFallbackConfig.models` [packages/core/src/config/config.ts](). 

Provider-specific constraints—such as OpenRouter discount provider headers (`x-ccr-openrouter-discount-model` and `x-ccr-openrouter-discount-provider-id`)—are cleaned up or adjusted across fallback attempts to ensure fallback models are not incorrectly restricted by primary discount parameters [packages/core/src/gateway/upstream/executor.ts:28-29](), [packages/core/test/unit/gateway/upstream-executor.test.mjs:117-177]().

Sources: [packages/core/src/gateway/upstream/executor.ts:28-29](), [packages/core/test/unit/gateway/upstream-executor.test.mjs:117-177]()

---

# Page: Model Discovery and Catalog

# Model Discovery and Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/models.json](packages/core/models.json)
- [packages/core/src/agents/claude-app/gateway-routes.ts](packages/core/src/agents/claude-app/gateway-routes.ts)
- [packages/core/src/agents/opencode/profile-config.ts](packages/core/src/agents/opencode/profile-config.ts)
- [packages/core/src/agents/pi/profile-config.ts](packages/core/src/agents/pi/profile-config.ts)
- [packages/core/src/gateway/features/model-discovery.ts](packages/core/src/gateway/features/model-discovery.ts)
- [packages/core/src/gateway/model-catalog.ts](packages/core/src/gateway/model-catalog.ts)
- [packages/core/src/routing/model-registry.ts](packages/core/src/routing/model-registry.ts)
- [packages/core/test/unit/agents/claude-app-gateway-models.test.mjs](packages/core/test/unit/agents/claude-app-gateway-models.test.mjs)
- [packages/core/test/unit/agents/opencode-profile-config.test.mjs](packages/core/test/unit/agents/opencode-profile-config.test.mjs)
- [packages/core/test/unit/agents/pi-profile-config.test.mjs](packages/core/test/unit/agents/pi-profile-config.test.mjs)
- [packages/core/test/unit/providers/openrouter-compatibility.test.mjs](packages/core/test/unit/providers/openrouter-compatibility.test.mjs)
- [packages/core/test/unit/routing/model-registry-cache.test.mjs](packages/core/test/unit/routing/model-registry-cache.test.mjs)
- [packages/ui/src/generated/claude-code-config-options.json](packages/ui/src/generated/claude-code-config-options.json)
- [packages/ui/src/pages/home/components/model-selector.tsx](packages/ui/src/pages/home/components/model-selector.tsx)
- [scripts/generate-models-json.mjs](scripts/generate-models-json.mjs)

</details>



## Purpose and Scope

This page details how Claude Code Router (CCR) manages, discovers, and resolves models across upstream providers, virtual model profiles, and first-party coding agents. It covers the gateway model discovery endpoints (`/v1/models`, `/models`), Claude CLI/App client bootstrapping (`/api/claude_cli/bootstrap`), the compiled static model registry database (`models.json`), `ModelRegistry` caching [packages/core/src/routing/model-registry.ts:122-135](), and context window/capability resolution logic (`packages/core/src/gateway/model-catalog.ts`).

---

## 1. Model Discovery Endpoints and Client Bootstrapping

The CCR core gateway intercepts client requests for model metadata and agent configuration bootstrap through dedicated inspection functions defined in `packages/core/src/gateway/features/model-discovery.ts` [packages/core/src/gateway/features/model-discovery.ts:23-32]().

### Endpoints and Request Routers
*   **Model List Discovery**: `shouldServeGatewayModelsResponse` matches incoming `GET` requests to `/models` or `/v1/models` [packages/core/src/gateway/features/model-discovery.ts:23-26](). The handler executes `createGatewayModelsResponse` to construct an OpenAI- or Anthropic-compatible model catalog payload filtered by the client's API key and User-Agent [packages/core/src/gateway/features/model-discovery.ts:104-115]().
*   **Claude CLI Bootstrap**: `shouldServeClaudeCliBootstrapResponse` matches `GET` requests to `/api/claude_cli/bootstrap`, serving configuration parameters like auto-compact windows and additional model options to the Claude CLI [packages/core/src/gateway/features/model-discovery.ts:29-32]().
*   **Request Rewriting**: When the gateway detects payloads from `claude-code` or `claude-app`, `prepareClaudeCodeDiscoveredModelRequest` and `prepareClaudeAppDiscoveredModelRequest` translate discovered virtual model selectors into valid upstream provider routes before dispatching requests to `/v1/messages` [packages/core/src/gateway/features/model-discovery.ts:35-101]().

### Diagram: Client Discovery & Request Flow

```mermaid
graph TD
    subgraph "Client Space (Natural Language & Agent Runtime)"
        Client["Claude Code / App Client"]
        GetModels["GET /v1/models"]
        Bootstrap["GET /api/claude_cli/bootstrap"]
        PostMsg["POST /v1/messages"]
    end

    subgraph "Code Entity Space (packages/core/src/gateway/features/model-discovery.ts)"
        CheckModels["shouldServeGatewayModelsResponse()"]
        CheckBoot["shouldServeClaudeCliBootstrapResponse()"]
        PrepReq["prepareClaudeAppDiscoveredModelRequest()"]
        BuildResp["createGatewayModelsResponse()"]
        BootResp["createClaudeCliBootstrapResponse()"]
    end

    Client -->|GET /v1/models| CheckModels
    Client -->|GET /bootstrap| CheckBoot
    Client -->|POST /v1/messages| PrepReq

    CheckModels -->|True| BuildResp
    CheckBoot -->|True| BootResp
```

Sources: [packages/core/src/gateway/features/model-discovery.ts:23-120](), [packages/core/test/unit/agents/claude-app-gateway-models.test.mjs:63-73]()

---

## 2. The Global Model Catalog (`models.json`)

CCR bundles a comprehensive model catalog database at `packages/core/models.json`, containing thousands of models aggregated from public registries and price feeds [packages/core/models.json:1-42]().

### Catalog Generation Pipeline
The catalog is automatically compiled and updated via `scripts/generate-models-json.mjs`, which pulls data from three primary upstream feeds [scripts/generate-models-json.mjs:13-35]():
1.  **models.dev API**: Provides model metadata, release dates, open weights flags, and capabilities [scripts/generate-models-json.mjs:20-23]().
2.  **LiteLLM**: Supplies pricing and context window data (`model_prices_and_context_window.json`) [scripts/generate-models-json.mjs:14-18]().
3.  **OpenRouter**: Provides availability and model router data (`https://openrouter.ai/api/v1/models`) [scripts/generate-models-json.mjs:24-28]().

### Catalog Indexing and Lookup
The gateway loads and indexes `models.json` into memory (`ModelCatalogIndex`), providing fast O(1) lookups via `findModelCatalogEntry` and `findProviderModelCatalogEntry` [packages/core/src/gateway/model-catalog.ts:49-77](). These functions match model selectors against aliases, family prefixes, and last-segment keys to retrieve capability records, input/output limits, and modality support [packages/core/src/gateway/model-catalog.ts:35-47]().

Sources: [packages/core/models.json:1-42](), [packages/core/src/gateway/model-catalog.ts:49-105](), [scripts/generate-models-json.mjs:13-35]()

---

## 3. Model Registry and Caching

The `ModelRegistry` class (`packages/core/src/routing/model-registry.ts`) manages active routing state for the gateway, translating user-facing selectors into physical provider endpoints [packages/core/src/routing/model-registry.ts:14-21]().

### Registry Caching
To avoid redundant allocations during high-frequency request routing, CCR implements a weak-map cache (`registryCache`) via `modelRegistryForConfig`, ensuring that an `AppConfig` instance maps to a single memoized `ModelRegistry` [packages/core/src/routing/model-registry.ts:122-135]().

### Resolution Mechanics
When `ModelRegistry.resolve()` is invoked with a model selector:
1.  **Scoped Provider Lookup**: If an explicit provider name is supplied in the options or selector, it matches against enabled gateway providers (`findProvider`) [packages/core/src/routing/model-registry.ts:29-35]() [packages/core/src/routing/model-registry.ts:74-83]().
2.  **Gateway Alias Resolution**: Checks against the set of available virtual/gateway model IDs (`availableGatewayModelIds`) [packages/core/src/routing/model-registry.ts:46-55]().
3.  **Exact & Case-Insensitive Matching**: Scans provider model arrays for exact or case-insensitive matches, returning a `RouteModelRef` object containing the canonical selector, target model, and provider reference [packages/core/src/routing/model-registry.ts:56-68]() [packages/core/src/routing/model-registry.ts:184-192]().

### Diagram: Model Registry Resolution Flow

```mermaid
graph TD
    subgraph "Query Space (Route Selection)"
        InputSelector["Input Model Selector (e.g., 'Provider/gpt-4.1')"]
    end

    subgraph "Code Entity Space (packages/core/src/routing/model-registry.ts)"
        MemoCache["modelRegistryForConfig()"]
        ClassRef["ModelRegistry.resolve()"]
        FindProv["findProvider()"]
        MatchExact["providerModelMatches()"]
        ReturnRef["RouteModelRef object"]
    end

    InputSelector --> MemoCache
    MemoCache --> ClassRef
    ClassRef --> FindProv
    FindProv -->|Configured| MatchExact
    MatchExact --> ReturnRef
```

Sources: [packages/core/src/routing/model-registry.ts:14-135](), [packages/core/src/routing/model-registry.ts:184-192]()

---

## 4. Context Window Resolution and Capability Overrides

CCR computes context limits and capability overrides dynamically by merging provider-level overrides (`provider.modelMetadata`) with catalog entries from `models.json` [packages/core/src/gateway/model-catalog.ts:155-169]() [packages/core/src/agents/pi/profile-config.ts:113-126]().

### Context Window Calculation
*   **Input Tokens**: `modelCatalogMaxInputTokens()` extracts the maximum input tokens from `contextTokens` or `inputTokens` fields [packages/core/src/gateway/model-catalog.ts:155-161]().
*   **Claude Code Context Truncation**: `claudeCodeEffectiveMaxInputTokens()` enforces a default ceiling (e.g., 200,000 tokens) for standard clients unless a 1M context suffix is explicitly requested [packages/core/src/gateway/model-catalog.ts:163-169]().
*   **1M Context Suffix**: Claude App and CLI routes support the `[1m]` suffix (`CLAUDE_APP_ONE_MILLION_CONTEXT_SUFFIX`), which instructs the router to unlock the full context capacity of models capable of 1M+ tokens [packages/core/src/agents/claude-app/gateway-routes.ts:7-17]() [packages/core/src/agents/claude-app/gateway-routes.ts:168-172]().

### Capability Overrides
Model metadata entries can override default capabilities such as tool calling, image input (vision), reasoning effort configurations, and structured output support [packages/core/src/gateway/model-catalog.ts:114-130](). These overrides are serialized into profile configurations for downstream agents (like Codex, Pi, and OpenCode) to guarantee protocol compliance [packages/core/test/unit/agents/pi-profile-config.test.mjs:100-105]() [packages/core/test/unit/agents/opencode-profile-config.test.mjs:86-89]().

Sources: [packages/core/src/gateway/model-catalog.ts:155-181](), [packages/core/src/agents/claude-app/gateway-routes.ts:7-17](), [packages/core/test/unit/agents/pi-profile-config.test.mjs:111-148]()

---

# Page: Agent Configuration

# Agent Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/profiles.md](docs/src/content/docs/en/configuration/profiles.md)
- [docs/src/content/docs/en/guides.md](docs/src/content/docs/en/guides.md)
- [docs/src/content/docs/en/guides/agent-profile.md](docs/src/content/docs/en/guides/agent-profile.md)
- [docs/src/content/docs/en/guides/provider.md](docs/src/content/docs/en/guides/provider.md)
- [docs/src/content/docs/zh/guides.md](docs/src/content/docs/zh/guides.md)
- [docs/src/content/docs/zh/guides/agent-profile.md](docs/src/content/docs/zh/guides/agent-profile.md)
- [docs/src/content/docs/zh/guides/provider.md](docs/src/content/docs/zh/guides/provider.md)
- [packages/core/src/profiles/launch-core.ts](packages/core/src/profiles/launch-core.ts)
- [packages/core/test/unit/profiles/profile-launch-core.test.mjs](packages/core/test/unit/profiles/profile-launch-core.test.mjs)
- [packages/ui/src/pages/home/components/profiles.tsx](packages/ui/src/pages/home/components/profiles.tsx)
- [packages/ui/src/pages/home/shared/profiles.ts](packages/ui/src/pages/home/shared/profiles.ts)
- [packages/ui/test/component/profiles.test.tsx](packages/ui/test/component/profiles.test.tsx)

</details>



Agent Configuration in Claude Code Router (CCR) provides a unified system for managing AI agent profiles. It allows users to define how tools like **Claude Code**, **Codex**, **OpenCode**, **Grok CLI**, **Kimi CLI**, **ZCode**, and **WorkBuddy** connect to LLM providers through the CCR gateway, managing environment variables, configuration files, and launch parameters [packages/core/src/contracts/app.ts:38-60]().

> For deep technical details, check the child pages:
> - [Agent Profiles and Launch Service](#7.1) — ProfileConfig schema, applyProfileConfig, effect scopes, entry modes, and launch-core/launch-service.
> - [Claude Code Integration](#7.2) — CLAUDE_CONFIG_DIR isolation, settings.json managed blocks, and ToolHub MCP injection.
> - [Codex and ZCode Integration](#7.3) — Codex/ZCode profiles, .codex/config.toml managed blocks, and multi-agent bridges.
> - [Claude App Gateway](#7.4) — Claude Desktop App integration, gateway model routes, and CDP injection.
> - [Other Agents: OpenCode, Grok, Kimi, Pi, Kilo](#7.5) — Profile configuration for remaining supported agents.

## Profile Architecture and Scopes

The system centers around the `ProfileConfig` entity, which defines the agent type, target model, entry mode (`cli`, `app`, or `auto`), and effect scope (`ccr` vs `system`) [packages/core/src/contracts/app.ts:38-60](). Profiles are managed via UI components like `ProfileView` [packages/ui/src/pages/home/components/profiles.tsx:53-79]() and validated using helper utilities in `packages/ui/src/pages/home/shared/profiles.ts` [packages/ui/src/pages/home/shared/profiles.ts:75-117]().

### Natural Language to Code Entity Mapping
```mermaid
flowchart TD
    subgraph "Natural Language Space (User Intent)"
        INTENT_CLAUDE[""Use Claude Code with DeepSeek""]
        INTENT_APP[""Open Claude Desktop via CCR""]
        INTENT_ZCODE[""Launch ZCode Profile""]
    end

    subgraph "Code Entity Space (CCR Internals)"
        PC[""ProfileConfig (contracts/app.ts)""]
        EPS[""enforceSingleEnabledGlobalProfilePerAgent (contracts/app.ts)""]
        CCDE[""CLAUDE_CODE_DEFAULT_ENV (contracts/app.ts)""]
        CM[""CodexProfileConfigFormat (contracts/app.ts)""]
    end

    INTENT_CLAUDE --> PC
    INTENT_APP --> CCDE
    INTENT_ZCODE --> CM

    PC --> EPS
    EPS -- "agent: 'claude-code'" --> CCDE
    EPS -- "agent: 'codex'" --> CM
```
Sources: [packages/core/src/contracts/app.ts:7-17](), [packages/core/src/contracts/app.ts:38-60](), [packages/ui/src/pages/home/shared/profiles.ts:13-16]()

For details on profile schemas, validation rules, effect scopes, and single-enabled-global-profile enforcement, see [Agent Profiles and Launch Service](#7.1).

## Multi-Instance and Launch Mechanics

CCR supports running multiple isolated instances of agents through directory isolation and dedicated wrapper scripts [packages/core/src/profiles/launch-core.ts:104-133](). Every `ProfileConfig` has a unique `id` used to separate configuration paths. The `buildProfileLaunchPlan` function constructs the execution plan, environment variables, and CLI arguments for each agent surface [packages/core/src/profiles/launch-core.ts:104-133]().

### Agent Launch Flow
```mermaid
flowchart LR
    subgraph "CCR Desktop / CLI"
        UI[""ProfileView (profiles.tsx)""]
        CLI[""ccr launch command""]
    end

    subgraph "Configuration Management"
        PLAN[""buildProfileLaunchPlan (launch-core.ts)""]
        ISOLATION[""ccrManagedProfileDir (launch-core.ts)""]
    end

    subgraph "Operating System"
        WRAPPER[""Launch Wrapper Script""]
        AGENT_PROC[""Agent Process (Claude/Codex/ZCode)""]
    end

    UI -- "Play Button (App)" --> PLAN
    CLI -- "Terminal Icon (CLI)" --> PLAN
    PLAN --> ISOLATION
    ISOLATION --> WRAPPER
    WRAPPER --> AGENT_PROC
```
Sources: [packages/core/src/profiles/launch-core.ts:104-133](), [packages/ui/src/pages/home/components/profiles.tsx:53-79]()

For details on launch services, process detection, and surface routing, see [Agent Profiles and Launch Service](#7.1).

## Supported Agent Integrations

CCR organizes integrations across major coding agents into distinct modules under core and UI packages:

- **Claude Code**: Configures `CLAUDE_CONFIG_DIR`, settings blocks, model overrides (`ANTHROPIC_MODEL`), and ToolHub MCP injection. For details, see [Claude Code Integration](#7.2).
- **Codex & ZCode**: Manages `.codex/config.toml` managed blocks, model catalogs, cli-middleware-runtime, and ZCode desktop integration. For details, see [Codex and ZCode Integration](#7.3).
- **Claude App Gateway**: Handles `syncClaudeAppGatewayConfig`, gateway model routes, encoded route IDs, 1M context variants, and CDP injection. For details, see [Claude App Gateway](#7.4).
- **Other Agents (OpenCode, Grok, Kimi, Pi, Kilo)**: Provides session affinity, opencode-go configurations, CLI wrappers, and models.json generation. For details, see [Other Agents: OpenCode, Grok, Kimi, Pi, Kilo](#7.5).

Sources: [packages/core/src/profiles/launch-core.ts:111-132](), [packages/ui/src/pages/home/shared/profiles.ts:1-8]()

---

# Page: Agent Profiles and Launch Service

# Agent Profiles and Launch Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/profiles.md](docs/src/content/docs/en/configuration/profiles.md)
- [packages/cli/src/cli.ts](packages/cli/src/cli.ts)
- [packages/cli/test/integration/cli-help.test.mjs](packages/cli/test/integration/cli-help.test.mjs)
- [packages/core/src/agents/claude-code/auth-mode.ts](packages/core/src/agents/claude-code/auth-mode.ts)
- [packages/core/src/profiles/launch-core.ts](packages/core/src/profiles/launch-core.ts)
- [packages/core/src/profiles/launch-service.ts](packages/core/src/profiles/launch-service.ts)
- [packages/core/src/profiles/service.ts](packages/core/src/profiles/service.ts)
- [packages/core/src/providers/model-catalog.ts](packages/core/src/providers/model-catalog.ts)
- [packages/core/src/providers/runtime-topology.ts](packages/core/src/providers/runtime-topology.ts)
- [packages/core/test/architecture/gateway-service-architecture.test.mjs](packages/core/test/architecture/gateway-service-architecture.test.mjs)
- [packages/core/test/integration/profiles/profile-service.test.mjs](packages/core/test/integration/profiles/profile-service.test.mjs)
- [packages/core/test/unit/agents/claude-code-auth-mode.test.mjs](packages/core/test/unit/agents/claude-code-auth-mode.test.mjs)
- [packages/core/test/unit/profiles/profile-app-process-detection.test.mjs](packages/core/test/unit/profiles/profile-app-process-detection.test.mjs)
- [packages/core/test/unit/profiles/profile-gateway-probe.test.mjs](packages/core/test/unit/profiles/profile-gateway-probe.test.mjs)
- [packages/core/test/unit/profiles/profile-launch-core.test.mjs](packages/core/test/unit/profiles/profile-launch-core.test.mjs)
- [packages/core/test/unit/providers/provider-catalog-cache.test.mjs](packages/core/test/unit/providers/provider-catalog-cache.test.mjs)
- [packages/ui/src/pages/home/components/profiles.tsx](packages/ui/src/pages/home/components/profiles.tsx)
- [packages/ui/src/pages/home/shared/polling.ts](packages/ui/src/pages/home/shared/polling.ts)
- [packages/ui/src/pages/home/shared/profiles.ts](packages/ui/src/pages/home/shared/profiles.ts)
- [packages/ui/test/component/profiles.test.tsx](packages/ui/test/component/profiles.test.tsx)
- [packages/ui/test/unit/polling.test.ts](packages/ui/test/unit/polling.test.ts)

</details>



Agent Config Profiles manage the execution environment, authentication, and routing configuration for AI coding agents such as Claude Code, Codex, OpenCode, Grok CLI, Kimi CLI, ZCode, and WorkBuddy. These profiles allow users to define specific model preferences, environment variables, execution scopes (`ProfileScope`), and entry modes (`ProfileSurface`) for targeted projects or workflows [docs/src/content/docs/en/configuration/profiles.md:5-15]().

---

## 1. ProfileConfig Schema and Contract Definition

The `ProfileConfig` object defines the data structure for an agent profile. It encapsulates agent identity, enablement status, scoping rules, entry surfaces, model bindings, and custom environment hooks.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier for the profile. |
| `name` | `string` | Display name shown in the UI and used by CLI arguments. |
| `agent` | `ProfileClientKind` | The target agent kind: `claude-code`, `codex`, `opencode`, `grok`, `kimi`, `zcode`, `workbuddy`, `claude-design`, etc. |
| `enabled` | `boolean` | Whether the profile is currently active and exposed for launch. |
| `scope` | `ProfileScope` | Effect scope: `ccr` (Only opened from CCR) vs `global` (System default). |
| `surface` | `ProfileSurface` | Entry mode: `cli` (Command Line) or `app` (Desktop App). |
| `model` | `string` | Default model ID used by this profile (format: `Provider/model` or Fusion model). |
| `env` | `Record<string, string>` | Custom environment variables injected during agent execution. |
| `settingsFile` | `string` | Path to agent-specific settings (e.g., `~/.claude/settings.json`). |

**Sources:** [packages/core/src/contracts/app.ts:503-519](), [packages/core/src/profiles/service.ts:106-108]()

---

## 2. Effect Scopes and Single-Enabled Enforcement

CCR enforces specific boundaries on how profiles interact with local agent configuration directories and global binaries to avoid configuration drift and conflicts.

### Effect Scopes (`ProfileScope`)
1. **Only opened from CCR (`ccr`)**: The configuration is completely isolated. For Claude Code, this provisions a dedicated `CLAUDE_CONFIG_DIR` located inside `CONFIGDIR/profiles/{id}/claude` [packages/core/src/profiles/launch-core.ts:104-106]().
2. **System default (`global`)**: CCR modifies the agent's global configuration files (`~/.claude/settings.json`, `.codex/config.toml`, etc.) so that standard system CLI invocations route through CCR [packages/core/src/profiles/service.ts:95-96]().

### Single-Enabled-Global-Profile Enforcement
To maintain system consistency, the validation function `enforceSingleEnabledGlobalProfilePerAgent` ensures that for any given `AgentKind`, at most one profile with `scope: 'global'` can be enabled at any time [packages/core/src/contracts/app.ts:2652]().

```mermaid
title "Global Profile Takeover and Enforcement Pipeline"
graph TD
    A["AppConfigLoaded"] --> B["enforceSingleEnabledGlobalProfilePerAgent()"]
    B --> C{"Multiple global enabled?"}
    C -->|Yes| D["Disable conflicting global profiles"]
    C -->|No| E["Proceed with applyProfileConfig()"]
    D --> E
    E --> F["Write global backup .ccr-original"]
    F --> G["Inject CCR Gateway endpoints into global settings"]
```

**Sources:** [packages/core/src/contracts/app.ts:515-516](), [packages/core/src/profiles/launch-core.ts:94-112](), [packages/core/src/profiles/service.ts:95-96]()

---

## 3. Entry Modes and Launch Core (`launch-core.ts`)

Profiles support distinct execution surfaces managed by functions in `launch-core.ts`. The helper `profileOpenSurfaces` determines valid launch surfaces for each agent kind [packages/core/src/profiles/launch-core.ts:56-59]().

| Mode | Identifier | Behavior |
|------|------------|----------|
| **CLI** | `cli` | Generates a shell wrapper script (`ccr-claude-code-wrapper-{id}`) configured with appropriate environment exports [packages/core/src/profiles/launch-core.ts:83-83](). |
| **App** | `app` | Launches the agent UI application via managed runtime integrations, such as `codex-cli-middleware-runtime` or direct Electron/desktop process spawning [packages/core/src/profiles/service.ts:15-15](). |

### Launch Plan Construction
`buildProfileLaunchPlan` assembles the exact spawn parameters, working directories, environment variable overlays, and wrapper commands required to execute the profile [packages/core/src/profiles/launch-core.ts:71-92]().

```mermaid
title "Code Entity Mapping: Launch Plan Resolution"
graph TD
    A["User Open Request"] --> B["findProfileForOpen()"]
    B --> C["resolveProfileOpenSurface()"]
    C --> D["buildProfileLaunchPlan()"]
    D --> E["profileLaunchSpawnCommand()"]
    E --> F["ChildProcess spawn()"]
```

**Sources:** [packages/core/src/profiles/launch-core.ts:56-92](), [packages/core/src/profiles/launch-service.ts:102-148]()

---

## 4. Profile Configuration Application (`applyProfileConfig`)

The `applyProfileConfig` function located in `service.ts` acts as the primary orchestrator for syncing profile declarations to disk. It handles wrapper script cleanup, API key provisioning (`syncProfileApiKeys`), and MCP server injection (such as ToolHub and Context Archive MCP) [packages/core/src/profiles/service.ts:43-154]().

```mermaid
title "Code Entity Mapping: Apply Profile Config Data Flow"
sequenceDiagram
    participant UI as React Renderer
    participant IPC as IPC Bridge (preload.ts)
    participant PS as applyProfileConfig (service.ts)
    participant API as syncProfileApiKeys (api-key.ts)
    participant FS as File System (CONFIGDIR)
    participant Agent as Agent CLI / App

    UI->>IPC: ccr.openProfile(request)
    IPC->>PS: applyProfileConfig(config)
    PS->>API: pruneInactiveProfileApiKeys() & syncProfileApiKeys()
    PS->>FS: write wrapper scripts & generated configs
    PS->>Agent: spawn(plan.command, { env: plan.env })
    Agent-->>UI: Stdio / Status Updates
```

**Sources:** [packages/core/src/profiles/service.ts:43-154](), [packages/electron/src/main/preload.ts:97-97]()

---

## 5. Launch Service and Process Execution (`launch-service.ts`)

The launch service module (`launch-service.ts`) manages active agent processes, ensures background gateway availability via `ensureProfileGateway`, and handles runtime teardown hooks [packages/core/src/profiles/launch-service.ts:102-2140]().

### Gateway Availability and Fallbacks
When a profile is launched, `ensureProfileGateway` validates that the CCR gateway service is reachable. If the gateway is down and auto-starting is enabled, the service spawns a background gateway instance before handing off execution [packages/cli/src/cli.ts:154-182](). If unavailable, it throws `ProfileGatewayUnavailableError` [packages/core/src/profiles/launch-service.ts:59-64]().

**Sources:** [packages/core/src/profiles/launch-service.ts:59-162](), [packages/cli/src/cli.ts:154-182]()

---

## 6. App Process Detection and Single-Instance Enforcement

For desktop applications (such as Codex, ZCode, and OpenCode App), CCR prevents duplicate process spawning by querying active process signatures and window metadata.

- **Process Detection**: `findRunningOpenCodeAppPid` and runtime registries scan for active companion workers and application PIDs [packages/core/src/agents/opencode/app-launch.ts:1-1]().
- **Single Window Activation**: Re-opening an already active profile focuses its existing window rather than spawning a duplicate instance [docs/src/content/docs/en/configuration/profiles.md:21-24]().

**Sources:** [packages/core/src/agents/opencode/app-launch.ts:1](), [docs/src/content/docs/en/configuration/profiles.md:21-24]()

---

# Page: Claude Code Integration

# Claude Code Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/run-tests.mjs](build/run-tests.mjs)
- [build/test.mjs](build/test.mjs)
- [packages/core/src/agents/claude-code/auth-mode.ts](packages/core/src/agents/claude-code/auth-mode.ts)
- [packages/core/src/agents/claude-code/environment.ts](packages/core/src/agents/claude-code/environment.ts)
- [packages/core/src/agents/local-providers/claude-code.ts](packages/core/src/agents/local-providers/claude-code.ts)
- [packages/core/src/mcp/toolhub-mcp.ts](packages/core/src/mcp/toolhub-mcp.ts)
- [packages/core/src/profiles/service.ts](packages/core/src/profiles/service.ts)
- [packages/core/src/providers/model-catalog.ts](packages/core/src/providers/model-catalog.ts)
- [packages/core/src/providers/runtime-topology.ts](packages/core/src/providers/runtime-topology.ts)
- [packages/core/test/integration/profiles/profile-service.test.mjs](packages/core/test/integration/profiles/profile-service.test.mjs)
- [packages/core/test/unit/agents/claude-code-auth-mode.test.mjs](packages/core/test/unit/agents/claude-code-auth-mode.test.mjs)
- [packages/core/test/unit/agents/local-agent-provider-claude-code.test.mjs](packages/core/test/unit/agents/local-agent-provider-claude-code.test.mjs)
- [packages/core/test/unit/providers/provider-catalog-cache.test.mjs](packages/core/test/unit/providers/provider-catalog-cache.test.mjs)

</details>



## Purpose and Scope

Claude Code Integration in CCR Desktop provides a managed environment for running Anthropic's Claude Code CLI. It isolates configurations using `CLAUDE_CONFIG_DIR`, generates optimized wrapper scripts, and manages the `settings.json` lifecycle to ensure requests are routed through the local CCR gateway `[packages/core/src/profiles/service.ts:84-97]()`.

The integration supports two primary execution modes:
1. **CLI Mode & Auth Modes**: Launching Claude Code via generated shell wrappers with environment overrides, supporting both `api-key-helper` and Workload Identity Federation (`wif`) authentication modes `[packages/core/src/profiles/service.ts:43-97]`, `[packages/core/src/agents/claude-code/auth-mode.ts:1-18]()`.
2. **ToolHub MCP Integration**: Injecting a managed MCP runtime into Claude Code to provide enhanced capabilities like vision, search, and business API access `[packages/core/src/profiles/service.ts:24-27]`, `[packages/core/src/mcp/toolhub-config.ts:50-59]()`.

Sources: `[packages/core/src/profiles/service.ts:43-97]()`, `[packages/core/src/agents/claude-code/environment.ts:1-22]()`, `[packages/core/src/agents/claude-code/auth-mode.ts:1-18]()`

---

## Profile Configuration and Isolation

When a Claude Code profile is enabled, CCR applies a multi-step configuration to the target `settings.json` file. This process includes environment variable injection, base URL remapping, and settings block management `[packages/core/src/profiles/service.ts:84-97]()`.

### Configuration Isolation
CCR enforces isolation by setting the `CLAUDE_CONFIG_DIR` environment variable. For managed profiles, this points to a unique directory under the CCR configuration root, typically located under `~/.ccr/profiles/` `[packages/core/src/profiles/service.ts:149-172]()`.

### Settings Management Flow
The `applyProfileConfig` function orchestrates the update of the Claude Code settings file and manages managed blocks `[packages/core/src/profiles/service.ts:84-154]()`.

**Natural Language to Code Entity Space: Profile Application**

```mermaid
sequenceDiagram
    participant AppConfig as "contracts/app.ts:AppConfig"
    participant Service as "profiles/service.ts:applyProfileConfig"
    participant MCP as "mcp/toolhub-config.ts:toolHubClaudeCodeMcpConfig"
    participant Env as "claude-code/environment.ts:claudeCodeMcpConfigEnv"
    participant Settings as "~/.claude/settings.json"

    AppConfig->>Service: applyProfileConfig(config)
    Service->>Service: resolveClaudeCodeSettingsFile(profile)
    
    Service->>MCP: toolHubClaudeCodeMcpConfig(config, runtime)
    MCP-->>Service: toolhub-mcp.json
    
    Service->>Env: claudeCodeMcpConfigEnv(mcpConfigFile)
    Env-->>Service: CCR_CLAUDE_CODE_MCP_CONFIG
    
    Service->>Service: Construct nextSettings (env + model)
    Service->>Settings: Update managed block in settings.json
```

**Key Implementation Details:**
- **Base URL Override**: `ANTHROPIC_BASE_URL` (along with `ANTHROPIC_API_BASE_URL` and `CLAUDE_AGENT_API_BASE_URL`) is set to the local CCR gateway endpoint `[packages/core/src/profiles/service.ts:83-87]()`.
- **Model Injection**: If a model is specified in the profile, it is injected via `ANTHROPIC_MODEL` and associated aliases `[packages/core/src/agents/claude-code/environment.ts:51-64]()`.
- **Timezone Handling**: CCR automatically overrides the `TZ` environment variable to `UTC` for users in China-based timezones to ensure Claude Code compatibility `[packages/core/src/agents/claude-code/environment.ts:91-93]()`.

Sources: `[packages/core/src/profiles/service.ts:84-97]`, `[packages/core/src/agents/claude-code/environment.ts:51-93]()`

---

## Authentication Modes: `api-key-helper` vs `WIF`

CCR supports distinct authentication flows for Claude Code depending on the selected auth mode preference resolved by `resolveClaudeCodeGatewayAuthMode` `[packages/core/src/agents/claude-code/auth-mode.ts:10-18]()`:

1. **`api-key-helper` Mode**:
   - Manages an external executable or script helper (`apiKeyHelper` in `settings.json`) that provisions temporary API keys or tokens for Claude Code requests.
   - Falls back as the default mode when explicit Workload Identity Federation is not active `[packages/core/src/agents/claude-code/auth-mode.ts:16-17]()`.
2. **`wif` (Workload Identity Federation) Mode**:
   - Enabled via the `CCR_CLAUDE_CODE_AUTH_MODE` environment variable or profile settings set to `wif`, `workload-identity`, or `workload-identity-federation` `[packages/core/src/agents/claude-code/auth-mode.ts:27-31]()`.
   - Bypasses traditional helper scripts and relies on environment-based federation rule IDs (`ANTHROPIC_FEDERATION_RULE_ID`) and organization IDs (`ANTHROPIC_ORGANIZATION_ID`) `[packages/core/src/profiles/service.ts:80-118]()`.

**Natural Language to Code Entity Space: Auth Mode Resolution**

```mermaid
graph TD
    subgraph Auth_Module ["agents/claude-code/auth-mode.ts"]
        Preference["claudeCodeGatewayAuthModePreference"]
        Normalize["normalizeClaudeCodeGatewayAuthMode"]
        Resolve["resolveClaudeCodeGatewayAuthMode"]
    end

    subgraph Service ["profiles/service.ts"]
        Apply["applyProfileConfig"]
    end

    Apply --> Resolve
    Resolve --> Preference
    Preference --> Normalize
    Normalize -->| "wif / workload-identity" | WIF["WIF Mode Auth"]
    Normalize -->| "api-key-helper / legacy" | Helper["API Key Helper Mode"]
```

Sources: `[packages/core/src/agents/claude-code/auth-mode.ts:1-36]`, `[packages/core/src/profiles/service.ts:80-118]()`

---

## ToolHub MCP Integration

CCR extends Claude Code's capabilities by injecting a `toolhub` MCP server configuration governed by `CCR_CLAUDE_CODE_MCP_CONFIG` `[packages/core/src/agents/claude-code/environment.ts:1-2]`, `[packages/core/src/profiles/service.ts:52-59]()`.

### Runtime Generation
The `toolHubClaudeCodeMcpConfig` function generates a specialized MCP configuration pointing to the CCR binary runtime `[packages/core/src/mcp/toolhub-config.ts:50-59]()`.

**Natural Language to Code Entity Space: ToolHub Runtime Execution**

```mermaid
graph TD
    subgraph CCR_Core ["packages/core/src/mcp"]
        ConfigGen["toolhub-config.ts:toolHubMcpRuntimeConfig"]
        Runtime["toolhub-mcp.ts:ToolHubMcpRuntime"]
    end

    subgraph Claude_Code_CLI ["Claude Code CLI Client"]
        Env["CCR_CLAUDE_CODE_MCP_CONFIG"]
        Stdio["Stdio Transport"]
    end

    ConfigGen -->|Writes config JSON| Env
    Env --> Stdio
    Stdio --> Runtime
```

**Implementation Specifics:**
- **Resolver Readiness**: The ToolHub MCP runtime waits for the local CCR gateway to be healthy before accepting tool registrations and dispatches.
- **Transport Modes**: Supports standard stdio transport communicating JSON-RPC payloads between Claude Code and the local gateway.

Sources: `[packages/core/src/mcp/toolhub-config.ts:50-59]`, `[packages/core/src/profiles/service.ts:52-59]()`

---

## Local Provider Detection & Import

CCR automatically scans local environments for existing Claude Code login states to simplify onboarding and provider creation `[packages/core/src/agents/local-providers/claude-code.ts:84-99]()`.

### Detection Logic
The `claudeCodeCandidate` function inspects credential stores:
1. **macOS Keychain**: Queries the `Claude Code-credentials` keychain service for active OAuth tokens `[packages/core/src/agents/local-providers/claude-code.ts:25-32]()`.
2. **Filesystem Credential Files**: Falls back to scanning standard credential paths like `~/.claude/.credentials.json` `[packages/core/src/agents/local-providers/claude-code.ts:198-203]()`.

If an access token is located, `importClaudeCodeProvider` builds a fully configured `anthropic_messages` provider with quota meters (such as 5-hour and 7-day usage limits) ready for gateway routing `[packages/core/src/agents/local-providers/claude-code.ts:55-82]`, `[packages/core/src/agents/local-providers/claude-code.ts:143-166]()`.

Sources: `[packages/core/src/agents/local-providers/claude-code.ts:25-184]()`

---

# Page: Codex and ZCode Integration

# Codex and ZCode Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/issue-reviews/2026-09-14.md](docs/issue-reviews/2026-09-14.md)
- [docs/src/content/docs/en/configuration/agents/codex.md](docs/src/content/docs/en/configuration/agents/codex.md)
- [docs/src/content/docs/zh/configuration/agents/codex.md](docs/src/content/docs/zh/configuration/agents/codex.md)
- [packages/core/src/agents/codex/cli-middleware-runtime.ts](packages/core/src/agents/codex/cli-middleware-runtime.ts)
- [packages/core/src/agents/codex/model-catalog.ts](packages/core/src/agents/codex/model-catalog.ts)
- [packages/core/src/agents/local-providers/codex.ts](packages/core/src/agents/local-providers/codex.ts)
- [packages/core/src/agents/zcode/model-catalog.ts](packages/core/src/agents/zcode/model-catalog.ts)
- [packages/core/src/agents/zcode/profile-config.ts](packages/core/src/agents/zcode/profile-config.ts)
- [packages/core/src/contracts/deep-link.ts](packages/core/src/contracts/deep-link.ts)
- [packages/core/src/gateway/features/codex-multi-agent-bridge.ts](packages/core/src/gateway/features/codex-multi-agent-bridge.ts)
- [packages/core/src/gateway/features/codex-patch-bridge.ts](packages/core/src/gateway/features/codex-patch-bridge.ts)
- [packages/core/src/gateway/features/hosted-web-search/response-transform.ts](packages/core/src/gateway/features/hosted-web-search/response-transform.ts)
- [packages/core/test/integration/agents/codex-cli-middleware-runtime.test.mjs](packages/core/test/integration/agents/codex-cli-middleware-runtime.test.mjs)
- [packages/core/test/unit/agents/codex-app-model-catalog.test.mjs](packages/core/test/unit/agents/codex-app-model-catalog.test.mjs)
- [packages/core/test/unit/agents/codex-model-catalog.test.mjs](packages/core/test/unit/agents/codex-model-catalog.test.mjs)
- [packages/core/test/unit/agents/local-agent-provider-codex.test.mjs](packages/core/test/unit/agents/local-agent-provider-codex.test.mjs)
- [packages/core/test/unit/agents/provider-model-metadata.test.mjs](packages/core/test/unit/agents/provider-model-metadata.test.mjs)
- [packages/core/test/unit/agents/zcode-profile-config.test.mjs](packages/core/test/unit/agents/zcode-profile-config.test.mjs)
- [packages/core/test/unit/contracts/deep-link.test.mjs](packages/core/test/unit/contracts/deep-link.test.mjs)
- [packages/core/test/unit/gateway/codex-multi-agent-bridge.test.mjs](packages/core/test/unit/gateway/codex-multi-agent-bridge.test.mjs)
- [packages/core/test/unit/gateway/sse-utf8-chunk-boundary.test.mjs](packages/core/test/unit/gateway/sse-utf8-chunk-boundary.test.mjs)
- [packages/core/test/unit/providers/provider-model-catalog.test.mjs](packages/core/test/unit/providers/provider-model-catalog.test.mjs)

</details>



## Purpose and Scope
The Codex and ZCode integration provides a mechanism for Claude Code Router (CCR) to manage, launch, and route requests for the OpenAI Codex (ChatGPT Desktop) and Z.AI ZCode agent ecosystems. This integration involves managing local configuration files (TOML/JSON), providing a CLI middleware runtime for model injection and observability, and constructing complex launch plans that bridge the gap between CCR's gateway and standalone desktop applications.

Sources: `[packages/core/src/agents/codex/model-catalog.ts:68-150]()`, `[packages/core/src/agents/codex/cli-middleware-runtime.ts:3-119]()`

---

## System Architecture

The integration operates by wrapping the agent's execution environment. CCR acts as a gateway proxy for both configuration and network traffic, ensuring that agent requests are routed through the local CCR gateway.

```mermaid
graph TD
    subgraph "CCR Main Process"
        PService["profile-service.ts"]
        LCore["launch-core.ts"]
        AppLaunch["app-launch.ts"]
    end

    subgraph "Managed Filesystem"
        ConfigToml[".codex/config.toml"]
        ZConfigJson[".zcode/cli/config.json"]
        Middleware["codexCliMiddlewareRuntimeScript()"]
        ModelCatalog["writeCodexCompatibleAppModelCatalog()"]
    end

    subgraph "Agent Runtime"
        CodexCLI["Codex CLI"]
        CodexApp["ChatGPT/ZCode App"]
    end

    PService -->|"writes"| ConfigToml
    PService -->|"writes"| ZConfigJson
    LCore -->|"generates"| Middleware
    AppLaunch -->|"writes"| ModelCatalog
    AppLaunch -->|"spawns"| CodexApp
    Middleware -->|"intercepts args"| CodexCLI
    CodexCLI -->|"requests"| CCRGateway["GatewayService"]
    CodexApp -->|"requests"| CCRGateway
```

Sources: `[packages/core/src/agents/codex/cli-middleware-runtime.ts:96-119]()`, `[packages/core/src/agents/codex/model-catalog.ts:68-76]()`

---

## Configuration Management & Model Catalogs

CCR manages the configuration of Codex and ZCode by writing configuration files to the agent's home directories and supplying custom model catalogs.

### Model Catalog Generation
The `buildCodexModelCatalog` function constructs model metadata schemas `[packages/core/src/agents/codex/model-catalog.ts:68-76]()` incorporating allowed model lists `[packages/core/src/agents/codex/model-catalog.ts:78-82]()` and custom provider endpoints. For Codex applications, `writeCodexCompatibleAppModelCatalog` creates a local JSON catalog detailing context windows, supported reasoning levels, and base instructions (`codexBaseInstructions`) `[packages/core/src/agents/codex/cli-middleware-runtime.ts:1]()`.

Sources: `[packages/core/src/agents/codex/model-catalog.ts:68-168]()`, `[packages/core/test/unit/agents/codex-model-catalog.test.mjs:15-32]()`

---

## Codex CLI Middleware Runtime

To support dynamic model switching, remote sync, and observability, CCR generates the `codexCliMiddlewareRuntimeScript` `[packages/core/src/agents/codex/cli-middleware-runtime.ts:3-119]()`.

### Key Runtime Responsibilities
- **Direct Profile Dispatch**: Evaluates command line flags and handles worker modes (`CCR_OPENCODE_BOT_WORKER`, `CCR_CLAUDE_CODE_BOT_WORKER`, `CCR_CODEX_BOT_WORKER`) `[packages/core/src/agents/codex/cli-middleware-runtime.ts:96-119]()`.
- **Signed Supervisor**: Uses bundled or platform-specific node processes as a signed supervisor for launching desktop binaries (`probe/supervisor`) `[packages/core/test/integration/agents/codex-cli-middleware-runtime.test.mjs:63-105]()`.
- **Timezone Correction**: Automatically overrides timezone settings (`TZ: "UTC"`) if the system runs under a China timezone to prevent locale-related formatting bugs `[packages/core/src/agents/codex/cli-middleware-runtime.ts:58-73]()`.

Sources: `[packages/core/src/agents/codex/cli-middleware-runtime.ts:3-119]()`, `[packages/core/test/integration/agents/codex-cli-middleware-runtime.test.mjs:11-105]()`

---

## Codex Bridges: Patch Bridge and Multi-Agent Bridge

CCR implements request transformation bridges within the gateway layer to ensure compatibility between Codex agent clients and non-OpenAI upstream providers.

```mermaid
graph TD
    subgraph "Codex Client Request"
        Req["Incoming /v1/responses Post"]
    end

    subgraph "Gateway GatewayRequestPipeline"
        CheckPatch["prepareCodexApplyPatchBridgeRequest()"]
        CheckMulti["prepareCodexMultiAgentBridgeRequest()"]
        TransformPatch["transformCodexApplyPatchBridgeRequestBody()"]
        TransformMulti["transformCodexMultiAgentBridgeRequestBody()"]
    end

    subgraph "Upstream Dispatch"
        Upstream["Upstream Executor / LLM Provider"]
    end

    Req --> CheckPatch
    CheckPatch -->|Enabled| TransformPatch
    CheckPatch -->|Skipped| CheckMulti
    TransformPatch --> CheckMulti
    CheckMulti -->|Enabled| TransformMulti
    CheckMulti -->|Skipped| Upstream
    TransformMulti --> Upstream
```

### Codex Patch Bridge
Implemented in `prepareCodexApplyPatchBridgeRequest`, this feature maps native Codex file-patching calls to formats consumable by standard LLM providers `[packages/core/src/gateway/features/codex-patch-bridge.ts:18-48]()`:
- **Tool Substitution**: Replaces the standard `apply_patch` tool specification with a virtualized tool format (`virtualApplyPatchToolSpec`) `[packages/core/src/gateway/features/codex-patch-bridge.ts:81-103]()`.
- **Instruction Injection**: Appends `codexPatchBridgeInstructionText` to guide the model away from shell-based edits toward structured patches `[packages/core/src/gateway/features/codex-patch-bridge.ts:106-120]()`.

### Codex Multi-Agent Bridge
Implemented in `prepareCodexMultiAgentBridgeRequest`, this feature flattens namespaced multi-agent tool specifications (`multi_agent_v1`) into standard function calls so that upstream providers correctly register tools like `spawn_agent`, `resume_agent`, and `close_agent` `[packages/core/src/gateway/features/codex-multi-agent-bridge.ts:16-43]()`.

Sources: `[packages/core/src/gateway/features/codex-patch-bridge.ts:18-120]()`, `[packages/core/src/gateway/features/codex-multi-agent-bridge.ts:16-98]()`

---

## ZCode Specifics and Account Monitoring

ZCode and Codex configurations integrate with CCR's account monitoring meters `[packages/core/src/agents/local-providers/codex.ts:48-196]()` and deep link import handlers `[packages/core/src/contracts/deep-link.ts:103-178]().`

### Account Meters
The Codex provider account config defines meters such as `codex_primary_quota`, `codex_manual_resets`, and `codex_secondary_quota` using JSON path mappings over upstream usage endpoints (`/wham/usage`) `[packages/core/src/agents/local-providers/codex.ts:48-196]()`.

Sources: `[packages/core/src/agents/local-providers/codex.ts:48-196]()`, `[packages/core/src/contracts/deep-link.ts:103-178]()`

---

# Page: Claude App Gateway

# Claude App Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/agents/app-info-paths.ts](packages/core/src/agents/app-info-paths.ts)
- [packages/core/src/agents/claude-app/gateway-routes.ts](packages/core/src/agents/claude-app/gateway-routes.ts)
- [packages/core/src/agents/claude-app/gateway-service.ts](packages/core/src/agents/claude-app/gateway-service.ts)
- [packages/core/src/agents/claude-app/launch.ts](packages/core/src/agents/claude-app/launch.ts)
- [packages/core/src/agents/claude-app/vm-storage.ts](packages/core/src/agents/claude-app/vm-storage.ts)
- [packages/core/src/agents/codex/app-launch.ts](packages/core/src/agents/codex/app-launch.ts)
- [packages/core/src/agents/opencode/app-launch.ts](packages/core/src/agents/opencode/app-launch.ts)
- [packages/core/src/agents/pi/profile-config.ts](packages/core/src/agents/pi/profile-config.ts)
- [packages/core/src/gateway/features/model-discovery.ts](packages/core/src/gateway/features/model-discovery.ts)
- [packages/core/src/platform/windows-app-discovery.ts](packages/core/src/platform/windows-app-discovery.ts)
- [packages/core/test/unit/agents/app-info-paths.test.mjs](packages/core/test/unit/agents/app-info-paths.test.mjs)
- [packages/core/test/unit/agents/claude-app-gateway-models.test.mjs](packages/core/test/unit/agents/claude-app-gateway-models.test.mjs)
- [packages/core/test/unit/agents/claude-app-gateway-service.test.mjs](packages/core/test/unit/agents/claude-app-gateway-service.test.mjs)
- [packages/core/test/unit/agents/claude-app-gateway-sync.test.mjs](packages/core/test/unit/agents/claude-app-gateway-sync.test.mjs)
- [packages/core/test/unit/agents/claude-app-vm-storage.test.mjs](packages/core/test/unit/agents/claude-app-vm-storage.test.mjs)
- [packages/core/test/unit/agents/pi-profile-config.test.mjs](packages/core/test/unit/agents/pi-profile-config.test.mjs)
- [packages/core/test/unit/gateway/gateway-status.test.mjs](packages/core/test/unit/gateway/gateway-status.test.mjs)

</details>



## Purpose and Scope

The Claude App Gateway provides deep integration between the Claude Code Router (CCR) and the Claude Desktop Application. This subsystem enables CCR to manage the Claude Desktop environment, inject custom model routes, handle 1M context window variants, isolate profile VM storage, and control application behavior via the Chrome DevTools Protocol (CDP).

Key functional components include:
- Automated configuration synchronization via `syncClaudeAppGatewayConfig` [packages/core/src/agents/claude-app/gateway-service.ts:86-124]().
- 3rd-party (`3p`) deployment mode configuration in Claude Desktop [packages/core/src/agents/claude-app/gateway-service.ts:143-192]().
- Dynamic model route generation and encoded route ID resolution via `buildClaudeAppGatewayModelRoutes` and `resolveClaudeAppGatewayRouteModel` [packages/core/src/agents/claude-app/gateway-routes.ts:46-111]().
- 1M context variant suffix handling (`[1m]`) [packages/core/src/agents/claude-app/gateway-routes.ts:7-131]().
- VM storage cloning and user data isolation via `prepareClaudeAppVmStorage` [packages/core/src/agents/claude-app/launch.ts:56-56]().
- CDP port reservation and UI injection via `reserveClaudeAppCdpPort` and `scheduleClaudeAppDesignCdp` [packages/core/src/agents/claude-app/launch.ts:60-95]().

**Sources:** [packages/core/src/agents/claude-app/gateway-service.ts:86-192](), [packages/core/src/agents/claude-app/gateway-routes.ts:7-131](), [packages/core/src/agents/claude-app/launch.ts:43-104]()

## System Integration Architecture

The following diagram maps the logical subsystem interactions to their respective code entities during configuration and launch operations.

```mermaid
graph TD
    subgraph Natural_Language_Space["Configuration & Launch Flow"]
        Sync["Configuration Sync"]
        Launch["Profile Launch"]
        Route["Model Routing"]
    end

    subgraph Code_Entity_Space["Core Implementation Modules"]
        SyncFn["syncClaudeAppGatewayConfig()"]
        ApplyFn["applyClaudeAppGatewayConfig()"]
        LaunchFn["launchClaudeAppProfile()"]
        VmFn["prepareClaudeAppVmStorage()"]
        RouteFn["buildClaudeAppGatewayModelRoutes()"]
        ResolveFn["resolveClaudeAppGatewayRouteModel()"]
    end

    Sync --> SyncFn
    SyncFn --> ApplyFn
    Launch --> LaunchFn
    LaunchFn --> VmFn
    Route --> RouteFn
    Route --> ResolveFn
```

**Sources:** [packages/core/src/agents/claude-app/gateway-service.ts:86-192](), [packages/core/src/agents/claude-app/gateway-routes.ts:46-111](), [packages/core/src/agents/claude-app/launch.ts:43-104]()

## Configuration Injection and Sync

CCR synchronizes its internal state with the Claude Desktop App config files to ensure inference requests flow through the local gateway.

### The Sync Pipeline
`syncClaudeAppGatewayConfig` evaluates whether an active Claude Code entry profile exists using `hasClaudeAppEntryProfile` and checks for available gateway models via `hasAvailableGatewayModels` [packages/core/src/agents/claude-app/gateway-service.ts:86-101](). If valid, it invokes `applyClaudeAppGatewayConfig` and persists generated API keys through `updatePersistedApiKeys` and `saveAppConfig` [packages/core/src/agents/claude-app/gateway-service.ts:103-123]().

### Deployment Mode '3p'
The gateway configuration writes a `deploymentMode: "3p"` property to root configuration files and populates the `configLibrary` directory with an inference gateway spec using a static credential kind (`inferenceCredentialKind: "static"`) [packages/core/src/agents/claude-app/gateway-service.ts:31-40](), [packages/core/src/agents/claude-app/gateway-service.ts:157-175]().

**Sources:** [packages/core/src/agents/claude-app/gateway-service.ts:1-192]()

## Gateway Model Routes, Encoded Route IDs, and 1M Context Variants

CCR translates internal provider models into routes compatible with the Claude Desktop App.

### Model Route Generation
`buildClaudeAppGatewayModelRoutes` maps target models to unique route identifiers [packages/core/src/agents/claude-app/gateway-routes.ts:46-85](). Encoded route IDs follow the `anthropic/claude-ccr-h` prefix convention to ensure compatibility with Claude App discovery expectations [packages/core/src/agents/claude-app/gateway-routes.ts:8-8]().

### 1M Context Variants
Models supporting extended context are suffixed with `[1m]` (`CLAUDE_APP_ONE_MILLION_CONTEXT_SUFFIX`) [packages/core/src/agents/claude-app/gateway-routes.ts:7-7](). `resolveClaudeAppGatewayRouteModel` strips or parses this suffix to route requests to the underlying physical provider model with appropriate context window parameters [packages/core/src/agents/claude-app/gateway-routes.ts:87-111]().

```mermaid
graph TD
    subgraph Routing_Pipeline["Model Discovery & Route Resolution"]
        Req["Claude App /v1/messages"] --> Prep["prepareClaudeAppDiscoveredModelRequest()"]
        Prep --> Resolve["resolveClaudeAppGatewayRouteModel()"]
        Resolve --> Registry["ModelRegistry"]
        Registry --> Upstream["Upstream Provider"]
    end
```

**Sources:** [packages/core/src/agents/claude-app/gateway-routes.ts:1-124](), [packages/core/src/gateway/features/model-discovery.ts:64-101]()

## Profile Launch Flow and VM Storage Isolation

When launching a Claude App profile, CCR provisions isolated storage and runtime environments.

### Launch Mechanics
`launchClaudeAppProfile` discovers the installed executable, creates a profile-specific user data directory, clones VM storage seeds, reserves a CDP port, and spawns the application process with updated environment variables [packages/core/src/agents/claude-app/launch.ts:43-104]().

### VM Storage Isolation
`prepareClaudeAppVmStorage` sets up isolated LevelDB/IndexedDB storage directories for the Claude App instance under the profile path, preventing state collisions between multiple configured profiles [packages/core/src/agents/claude-app/launch.ts:56-56]().

**Sources:** [packages/core/src/agents/claude-app/launch.ts:43-104](), [packages/core/src/agents/claude-app/vm-storage.ts:1-50]()

## CDP-based UI Injection and Claude Design

CCR leverages the Chrome DevTools Protocol to monitor and inject controls into the Claude Desktop UI.

### CDP Lifecycle and Port Allocation
1. **Port Reservation:** `reserveClaudeAppCdpPort` locates an available loopback port for debugging [packages/core/src/agents/claude-app/launch.ts:62-62]().
2. **Electron Flags:** Spawns the app with `--remote-debugging-port` and `--remote-debugging-address=127.0.0.1` [packages/core/src/agents/claude-app/launch.ts:131-135]().
3. **UI Schedule:** `scheduleClaudeAppDesignCdp` attaches to the debugging session when the "Claude Design" plugin is active [packages/core/src/agents/claude-app/launch.ts:89-94]().

**Sources:** [packages/core/src/agents/claude-app/launch.ts:60-95](), [packages/core/src/agents/claude-app/cdp.ts:1-50]()

## Key Implementation Entities

| Class / Function | File | Role |
| :--- | :--- | :--- |
| `syncClaudeAppGatewayConfig` | `packages/core/src/agents/claude-app/gateway-service.ts` | Synchronizes app configuration when gateway models change. |
| `applyClaudeAppGatewayConfig` | `packages/core/src/agents/claude-app/gateway-service.ts` | Writes 3p provider settings and config library entries. |
| `buildClaudeAppGatewayModelRoutes` | `packages/core/src/agents/claude-app/gateway-routes.ts` | Generates route identifiers and display names for models. |
| `resolveClaudeAppGatewayRouteModel` | `packages/core/src/agents/claude-app/gateway-routes.ts` | Resolves encoded route IDs and 1M context suffixes to physical models. |
| `launchClaudeAppProfile` | `packages/core/src/agents/claude-app/launch.ts` | Orchestrates executable discovery, VM isolation, and process spawn. |
| `prepareClaudeAppVmStorage` | `packages/core/src/agents/claude-app/vm-storage.ts` | Seeds and isolates VM state storage for the profile. |
| `reserveClaudeAppCdpPort` | `packages/core/src/agents/claude-app/cdp.ts` | Allocates loopback debugging ports for CDP injection. |

**Sources:** [packages/core/src/agents/claude-app/gateway-service.ts:86-143](), [packages/core/src/agents/claude-app/gateway-routes.ts:46-111](), [packages/core/src/agents/claude-app/launch.ts:43-104]()

---

# Page: Other Agents: OpenCode, Grok, Kimi, Pi, Kilo

# Other Agents: OpenCode, Grok, Kimi, Pi, Kilo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/providers.md](docs/src/content/docs/en/configuration/providers.md)
- [docs/src/content/docs/zh/configuration/providers.md](docs/src/content/docs/zh/configuration/providers.md)
- [packages/core/src/agents/claude-app/gateway-routes.ts](packages/core/src/agents/claude-app/gateway-routes.ts)
- [packages/core/src/agents/local-providers/opencode.ts](packages/core/src/agents/local-providers/opencode.ts)
- [packages/core/src/agents/local-providers/shared.ts](packages/core/src/agents/local-providers/shared.ts)
- [packages/core/src/agents/pi/profile-config.ts](packages/core/src/agents/pi/profile-config.ts)
- [packages/core/src/gateway/core-runtime/responses-session-affinity.ts](packages/core/src/gateway/core-runtime/responses-session-affinity.ts)
- [packages/core/src/gateway/features/model-discovery.ts](packages/core/src/gateway/features/model-discovery.ts)
- [packages/core/test/integration/gateway/opencode-go-local-provider.test.mjs](packages/core/test/integration/gateway/opencode-go-local-provider.test.mjs)
- [packages/core/test/unit/agents/claude-app-gateway-models.test.mjs](packages/core/test/unit/agents/claude-app-gateway-models.test.mjs)
- [packages/core/test/unit/agents/local-agent-provider-opencode.test.mjs](packages/core/test/unit/agents/local-agent-provider-opencode.test.mjs)
- [packages/core/test/unit/agents/pi-profile-config.test.mjs](packages/core/test/unit/agents/pi-profile-config.test.mjs)
- [packages/core/test/unit/gateway/responses-session-affinity.test.mjs](packages/core/test/unit/gateway/responses-session-affinity.test.mjs)

</details>



## Purpose and Scope
This page details the profile configuration, local credential detection, session management, and routing mechanics for the remaining supported coding agents in Claude Code Router (CCR): **OpenCode** (including Zen and OpenCode Go services with session affinity handling), **Grok CLI**, **Kimi CLI**, the **Pi** agent models configuration writer, and **Kilo**.

---

## 1. OpenCode and OpenCode Go Integration

OpenCode integration handles credential discovery, catalog reading, model routing across multiple AI SDK protocols (`openai_responses`, `anthropic_messages`, `openai_chat_completions`, `gemini_generate_content`), and session affinity translation for OpenCode Go upstreams.

### Local Discovery and Credential Resolution
CCR scans local OpenCode authentication stores and configuration files to separate Zen and Go services. The candidate discovery logic is implemented in `opencodeCandidates()` and `importOpenCodeProvider()` [packages/core/src/agents/local-providers/opencode.ts:82-186]().

```mermaid
graph TD
  A["opencodeCandidates()"] --> B["Read OpenCode Auth File"]
  B --> C{"Provider ID Check"}
  C -->|opencode| D["OpenCode Zen Zen/v1 Endpoint"]
  C -->|opencode-go| E["OpenCode Go /zen/go/v1 Endpoint"]
  D --> F["Extract Catalog Models & Protocols"]
  E --> F
  F --> G["importOpenCodeProvider()"]
  G --> H["Create Gateway Provider & Provider Plugins"]

  subgraph "Code Entities"
    A
    G
  end

  subgraph "Natural Language Concept"
    B
    C
    D
    E
    F
    H
  end
```
*Sources: [packages/core/src/agents/local-providers/opencode.ts:82-186](), [docs/src/content/docs/en/configuration/providers.md:63-78]() *

### Session Affinity for OpenAI Responses
When routing through OpenCode Go or multi-channel OpenAI Responses upstreams, prompt caching and channel stability require session continuity. The core runtime module `applyResponsesSessionAffinity()` ensures that inbound Claude Code session identifiers (`x-claude-code-session-id` or `x-claude-session-id`) are translated into outbound `prompt_cache_key` fields on JSON request bodies [packages/core/src/gateway/core-runtime/responses-session-affinity.ts:39-71]().

```mermaid
graph TD
  A["gatewayRequestPipeline()"] --> B["applyResponsesSessionAffinity()"]
  B --> C{"Check Provider Type"}
  C -->|openai_responses| D{"Is Codex Upstream?"}
  D -->|Yes| E["Pass Through Unmodified"]
  D -->|No| F["Extract Session Header or metadata.user_id"]
  F --> G["Inject prompt_cache_key & metadata"]
  G --> H["Dispatch to Upstream Target"]

  subgraph "Code Entities"
    B
    F
    G
  end

  subgraph "Natural Language Concept"
    A
    C
    D
    E
    H
  end
```
*Sources: [packages/core/src/gateway/core-runtime/responses-session-affinity.ts:39-71](), [packages/core/test/unit/gateway/responses-session-affinity.test.mjs:39-47]() *

* **Header Forwarding**: For OpenCode Go requests, CCR forwards `x-claude-code-session-id` as `x-opencode-session` [docs/src/content/docs/en/configuration/providers.md:63-78]().
* **Account Usage**: OpenCode Go usage is polled via `GET https://opencode.ai/zen/go/v1/usage` using the imported `opencode-go` credential [docs/src/content/docs/en/configuration/providers.md:63-78]().

---

## 2. Grok CLI Profile Configuration

Grok CLI integration maps local authentication state and model catalogues into CCR's OpenAI-compatible chat completions or responses protocol layers. 

* **Configuration Target**: Grok profiles point to custom or built-in Grok endpoints via CCR's preset registry [docs/src/content/docs/en/configuration/providers.md:83-87]().
* **Auth Management**: Credentials discovered from local Grok CLI configuration blocks are injected through API key provider plugins.

*Sources: [docs/src/content/docs/en/configuration/providers.md:83-87]() *

---

## 3. Kimi CLI Integration and Import

Kimi CLI manages OAuth logins and API keys stored in local config paths (defaulting to `~/.kimi-code/config.toml`) [docs/src/content/docs/en/configuration/providers.md:51-61]().

* **Protocol Mapping**: Imported Kimi CLI providers use the `openai_chat_completions` protocol [docs/src/content/docs/en/configuration/providers.md:51-61]().
* **Model Fallback**: Models are extracted from the local Kimi config, falling back to `kimi-for-coding` when unconfigured [docs/src/content/docs/en/configuration/providers.md:51-61]().
* **Plugin Generation**: CCR generates an OAuth or API-key provider plugin based on the detected Kimi credential type [docs/src/content/docs/en/configuration/providers.md:51-61]().

*Sources: [docs/src/content/docs/en/configuration/providers.md:51-61]() *

---

## 4. Pi Agent Models.json Writer

The Pi agent integration relies on generating a structured `models.json` configuration file inside the Pi agent profile home directory. This is handled by `writePiGatewayConfig()` in `packages/core/src/agents/pi/profile-config.ts` [packages/core/src/agents/pi/profile-config.ts:57-83]().

```mermaid
graph TD
  A["writePiGatewayConfig()"] --> B["resolvePiAgentDir()"]
  B --> C["piModelsJson()"]
  C --> D["gatewayEndpoint(config)"]
  C --> E["piProfileModels()"]
  E --> F["piModelConfig() & piResolvedModelMetadata()"]
  F --> G["Write models.json with openai-responses"]
  G --> H["Chmod Private File Permissions (0o600)"]

  subgraph "Code Entities"
    A
    B
    C
    F
  end

  subgraph "Natural Language Concept"
    D
    E
    G
    H
  end
```
*Sources: [packages/core/src/agents/pi/profile-config.ts:57-83](), [packages/core/test/unit/agents/pi-profile-config.test.mjs:13-65]() *

### Key Data Structures in Pi `models.json`
The generated `models.json` configures Pi to interact with CCR's local gateway endpoint:
* **API Protocol**: `openai-responses` [packages/core/src/agents/pi/profile-config.ts:99]()
* **Authentication Header**: `authHeader: true` with profile tokens [packages/core/src/agents/pi/profile-config.ts:100-101]()
* **Custom Routing Headers**: 
  ```json
  "headers": {
    "x-ccr-client": "pi",
    "x-ccr-profile": "pi-main"
  }
  ```
  [packages/core/src/agents/pi/profile-config.ts:103-106]()

---

## 5. Kilo Profile Configuration

Kilo integration provides wrapper and direct profile support for Kilo-based coding agents.

* **Profile Scopes**: Supports `global`, `ccr`, and `custom` profile effect scopes.
* **Gateway Binding**: Routes Kilo outbound inference calls through CCR's unified HTTP server, enforcing authentication tokens, rate limits, and request logging.

*Sources: [docs/src/content/docs/en/configuration/providers.md:83-87]() *

---

# Page: Fusion Models and Media

# Fusion Models and Media

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/issue-reviews/2026-09-09.md](docs/issue-reviews/2026-09-09.md)
- [packages/core/src/gateway/features/hosted-web-search/discovery.ts](packages/core/src/gateway/features/hosted-web-search/discovery.ts)
- [packages/core/src/gateway/features/hosted-web-search/index.ts](packages/core/src/gateway/features/hosted-web-search/index.ts)
- [packages/core/src/gateway/features/hosted-web-search/request-transform.ts](packages/core/src/gateway/features/hosted-web-search/request-transform.ts)
- [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs](packages/core/test/integration/gateway/gateway-virtual-models.test.mjs)
- [packages/ui/src/pages/home/components/api-keys.tsx](packages/ui/src/pages/home/components/api-keys.tsx)
- [packages/ui/src/pages/home/components/extensions.tsx](packages/ui/src/pages/home/components/extensions.tsx)
- [packages/ui/src/pages/home/components/routing.tsx](packages/ui/src/pages/home/components/routing.tsx)
- [packages/ui/src/pages/home/components/virtual-models.tsx](packages/ui/src/pages/home/components/virtual-models.tsx)
- [packages/ui/src/pages/home/shared/extensions.ts](packages/ui/src/pages/home/shared/extensions.ts)

</details>



## Purpose and Scope

Virtual models in Claude Code Router (CCR) combine a base LLM with supplemental capabilities such as visual perception, live web search, custom Model Context Protocol (MCP) tool execution, or media generation. This page provides a high-level overview of the fusion subsystem, explaining how virtual profiles are configured, materialized, and routed, and links to child pages for implementation details.

For detailed documentation on specific capabilities, see the following child pages:
- [Fusion Model Overview](#8.1) — VirtualModelProfileConfig, normalization via `normalizeCoreGatewayVirtualModelProfiles`, materialization into gateway model IDs, and integration into routing and agent configuration.
- [Built-In Vision](#8.2) — Fusion vision capability via the `fusion-vision-mcp` sidecar, tool naming conventions, and adding image understanding to non-multimodal base models.
- [Built-In Web Search](#8.3) — Hosted web search subsystems, request/response transforms, discovery, query hints, and evidence injection.
- [Custom MCP Tools](#8.4) — Attaching custom local scripts or remote services via `fusion-tool-fallback-mcp` and custom fusion configuration.
- [Media Generation](#8.5) — Media models, contracts, execution and download handling, `grok-media` MCP, media-tools proxies, and Codex media preview integration.

---

## High-Level Architecture

When a request targets a fusion model, the gateway acts as an orchestrator. It intercepts tool definitions, dispatches sidecar requests or external tool executions (such as web search or vision), and injects resulting evidence or artifacts back into the conversation context.

### Fusion Request and Tool Orchestration

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (e.g., 'Search for...')"]
        ModelResponse["LLM Tool Call (web_search / vision)"]
    end

    subgraph "Code Entity Space (@ccr/core)"
        GatewayService["GatewayService"]
        ConfigCompiler["normalizeCoreGatewayVirtualModelProfiles"]
        SearchContext["createHostedWebSearchProtocolContext"]
        SearchTransform["prepareHostedWebSearchProtocolRequestBody"]
    end

    UserPrompt --> GatewayService
    GatewayService -- "normalizes config" --> ConfigCompiler
    GatewayService -- "checks search/vision" --> SearchContext
    SearchContext --> SearchTransform
    GatewayService -- "dispatches upstream" --> ModelResponse
    ModelResponse -- "executes tool" --> GatewayService
```
**Sources:** [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:25-26](), [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-43]()

---

## Core Subsystems

### 8.1 Fusion Model Overview
Fusion models are declared through configuration profiles that define a base model selector alongside capability extensions. During startup, `normalizeCoreGatewayVirtualModelProfiles` processes these profiles and resolves base model selectors and fallback rules against available provider credentials [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:28-95](). When enabled for gateway exposure, they appear as standard physical models to downstream coding agents.
For details, see [Fusion Model Overview](#8.1).

### 8.2 Built-In Vision
The vision subsystem allows text-only base models to process image inputs by routing visual inspection tasks through a sidecar MCP server (`fusion-vision-mcp`). The gateway maps custom tool invocations (such as image comprehension requests) to vision-capable upstream models while managing fallback options and retry loops [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:64-70]().
For details, see [Built-In Vision](#8.2).

### 8.3 Built-In Web Search
Hosted web search integrates real-time web retrieval into model prompts. The request transformation layer intercepts tool declarations (like `WebSearch`), extracts query hints using `createHostedWebSearchProtocolContext` and `extractHostedWebSearchQueryHint`, queries search providers, and formats the retrieved evidence into system prompts or continuation payloads [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-43](), [packages/core/src/gateway/features/hosted-web-search/discovery.ts:134-148]().
For details, see [Built-In Web Search](#8.3).

### 8.4 Custom MCP Tools
Users can augment fusion models with custom Model Context Protocol (MCP) servers. The gateway aggregates local stdio scripts or remote HTTP/SSE services, routing unhandled tool requests through the `fusion-tool-fallback-mcp` layer and exposing custom tools to the executing model loop.
For details, see [Custom MCP Tools](#8.4).

### 8.5 Media Generation
The media subsystem provides contracts, executors, and download handlers for text-to-image and text-to-video capabilities. It incorporates options generators like `createGrokMediaModelOptions` [packages/ui/src/pages/home/components/virtual-models.tsx:17-19](), media-tools proxies, and media preview bridges for agents like Codex.
For details, see [Media Generation](#8.5).

### Fusion Component Hierarchy

```mermaid
classDiagram
    class VirtualModelProfileConfig {
        +string key
        +VirtualModelBaseModelConfig baseModel
        +VirtualModelExecutionMode execution
        +VirtualModelFusionVisionConfig vision
        +VirtualModelFusionWebSearchConfig webSearch
        +VirtualModelFusionCustomToolConfig customTools
    }
    class VirtualModelExecutionMode {
        +string mode
        +number maxTurns
        +number maxToolCalls
    }
    class VirtualModelFusionVisionConfig {
        +string modelSelector
        +string toolName
    }
    class VirtualModelFusionWebSearchConfig {
        +string provider
        +string toolName
    }

    VirtualModelProfileConfig "1" *-- "1" VirtualModelExecutionMode
    VirtualModelProfileConfig "1" *-- "0..1" VirtualModelFusionVisionConfig
    VirtualModelProfileConfig "1" *-- "0..1" VirtualModelFusionWebSearchConfig
```
**Sources:** [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:47-72](), [packages/ui/src/pages/home/components/virtual-models.tsx:17-19]()

---

# Page: Fusion Model Overview

# Fusion Model Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/issue-reviews/2026-09-09.md](docs/issue-reviews/2026-09-09.md)
- [packages/core/src/gateway/core-runtime/config-compiler.ts](packages/core/src/gateway/core-runtime/config-compiler.ts)
- [packages/core/src/gateway/features/hosted-web-search/discovery.ts](packages/core/src/gateway/features/hosted-web-search/discovery.ts)
- [packages/core/src/gateway/features/hosted-web-search/index.ts](packages/core/src/gateway/features/hosted-web-search/index.ts)
- [packages/core/src/gateway/features/hosted-web-search/request-transform.ts](packages/core/src/gateway/features/hosted-web-search/request-transform.ts)
- [packages/core/src/mcp/fusion-config.ts](packages/core/src/mcp/fusion-config.ts)
- [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs](packages/core/test/integration/gateway/gateway-virtual-models.test.mjs)
- [packages/core/test/unit/agents/provider-plugin-runtime-identity.test.mjs](packages/core/test/unit/agents/provider-plugin-runtime-identity.test.mjs)
- [packages/ui/src/pages/home/shared/routing.ts](packages/ui/src/pages/home/shared/routing.ts)
- [packages/ui/src/pages/home/shared/virtual-models.ts](packages/ui/src/pages/home/shared/virtual-models.ts)

</details>



## Purpose and Scope

The Fusion Model system in Claude Code Router (CCR) allows users to create enhanced "Virtual Models" by combining a base LLM with additional capabilities like multimodal vision, hosted web search, or Model Context Protocol (MCP) tools [packages/core/src/gateway/core-runtime/config-compiler.ts:77](). Fusion models are materialized as first-class entities that appear in routing rules and Agent Config profiles just like native models from providers [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:47-73]().

The core of this system is the `VirtualModelProfileConfig` contract, which defines how a base model is transformed into a capability-rich virtual model through tool injection, execution loops, and prompt composition [packages/core/src/gateway/core-runtime/config-compiler.ts:77](), [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:47-73]().

Sources: [packages/core/src/gateway/core-runtime/config-compiler.ts:77](), [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:47-73]()

---

## Fusion Architecture & Code Mapping

Fusion models operate by wrapping a standard LLM request with a tool-calling loop and sidecar MCP servers managed by the CCR gateway service. 

Diagram 1 bridges the natural language conceptual space of Fusion models to the concrete code entities that implement them during compilation and execution.

Title: "Fusion Architecture Code Entity Mapping"
```mermaid
graph TD
    AgentSpace["AI Agent Client (Claude Code / Codex)"] -->|"Request /v1/messages"| GatewayService["GatewayService (gateway/service.ts)"]
    
    subgraph "Code Entity Space"
        GatewayService --> CompileCore["compileCoreGatewayConfig() (core-runtime/config-compiler.ts)"]
        CompileCore --> NormProfiles["normalizeCoreGatewayVirtualModelProfiles() (gateway/service.ts)"]
        CompileCore --> BuildArtifacts["fusionBuiltinToolArtifacts() (mcp/fusion-config.ts)"]
        
        BuildArtifacts --> VisionServer["fusionBuiltinToolArtifacts() - Vision Sidecar"]
        BuildArtifacts --> WebSearchServer["fusionBuiltinToolArtifacts() - Web Search Sidecar"]
        
        NormProfiles --> Materialize["Gateway Model ID Materialization"]
    end

    Materialize --> UpstreamDispatch["Upstream Model Dispatch (upstream/executor.ts)"]
    VisionServer --> VisionProtocol["Vision Protocol Bridge (features/hosted-web-search)"]
    WebSearchServer --> SearchProtocol["Web Search Protocol Bridge (features/hosted-web-search)"]
```

Sources: [packages/core/src/gateway/core-runtime/config-compiler.ts:43-103](), [packages/core/src/mcp/fusion-config.ts:19-112](), [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:25-75]()

---

## Virtual Model Profile Configuration

The `VirtualModelProfileConfig` schema drives the materialization of Fusion models. It manages base model selection, tool binding, execution parameters, and optional fallback configurations [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:47-73]().

### Key Configuration Fields

| Field | Type | Description |
| :--- | :--- | :--- |
| `baseModel` | `object` | Defines the underlying LLM via `fixedModel` or discovery selectors [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:49]() |
| `execution` | `object` | Configures `clientToolsPolicy`, `maxToolCalls`, `maxTurns`, and `streamMode` [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:53-57]() |
| `match` | `object` | Specifies routing match criteria via `exactAliases`, `prefixes`, or `suffixes` [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:61]() |
| `metadata` | `object` | Houses feature-specific settings such as `fusionVision` and `fusionWebSearch` [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:63-70]() |
| `materialization` | `object` | Controls exposure in the `/v1/models` discovery catalog via `includeInGatewayModels` [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:62]() |

Sources: [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:47-73]()

---

## Normalization and Materialization into Gateway Model IDs

During gateway startup and configuration compilation, `normalizeCoreGatewayVirtualModelProfiles` processes user-defined virtual profiles [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:25](). It resolves friendly names and provider aliases into deterministic internal gateway model IDs (e.g., `provider-zhipu-ai...::anthropic_messages::cred:test-1/glm-5.2`) [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:77-88]().

Diagram 2 illustrates the transformation pipeline from user configuration through normalization to compiled runtime structures.

Title: "Profile Normalization and Materialization Pipeline"
```mermaid
graph LR
    UserConfig["VirtualModelProfileConfig (User Input)"] --> Normalize["normalizeCoreGatewayVirtualModelProfiles()"]
    
    subgraph "Normalization Steps"
        Normalize --> ResolveBase["Resolve Base Model Selector"]
        Normalize --> ResolveVision["Resolve Vision Model & Fallbacks"]
        Normalize --> NormalizeTools["Normalize Tool Names & Aliases"]
    end

    ResolveBase --> Compiled["Compiled Core Gateway Config"]
    ResolveVision --> Compiled
    NormalizeTools --> Compiled

    Compiled --> GatewayModels["Exposed via /v1/models"]
```

Sources: [packages/core/src/gateway/core-runtime/config-compiler.ts:77](), [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:25-95]()

---

## Integration in Routing and Agent Config

Fusion models integrate seamlessly into the CCR routing and agent ecosystem:

1. **Routing Rules:** Because virtual models are materialized with distinct identifiers or aliases (defined in `match.exactAliases`), custom routing rules in `Router` configuration can target them explicitly or rewrite requests into them [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:61]().
2. **Agent Config Profiles:** Agent profiles (such as Claude Code or Codex integrations) reference these virtual models by name. When an agent initializes, the gateway injects the appropriate sidecar MCP servers (like `fusion-vision` or `fusion-web-search`) so the agent can invoke capability tools transparently [packages/core/src/mcp/fusion-config.ts:42-108]().
3. **Execution Control:** The `execution` block sets limits on recursive tool calling (`maxToolCalls`) and execution steps (`maxTurns`), ensuring runaway loops are contained before upstream dispatch [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:53-56]().

Sources: [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:47-73](), [packages/core/src/mcp/fusion-config.ts:42-108]()

---

# Page: Built-In Vision

# Built-In Vision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/agents/claude-app/gateway-routes.ts](packages/core/src/agents/claude-app/gateway-routes.ts)
- [packages/core/src/agents/pi/profile-config.ts](packages/core/src/agents/pi/profile-config.ts)
- [packages/core/src/gateway/features/model-discovery.ts](packages/core/src/gateway/features/model-discovery.ts)
- [packages/core/src/mcp/fusion-vision-mcp.ts](packages/core/src/mcp/fusion-vision-mcp.ts)
- [packages/core/test/integration/mcp/fusion-vision-mcp.test.mjs](packages/core/test/integration/mcp/fusion-vision-mcp.test.mjs)
- [packages/core/test/unit/agents/claude-app-gateway-models.test.mjs](packages/core/test/unit/agents/claude-app-gateway-models.test.mjs)
- [packages/core/test/unit/agents/pi-profile-config.test.mjs](packages/core/test/unit/agents/pi-profile-config.test.mjs)

</details>



## Purpose and Scope

The Built-In Vision capability, part of the Fusion Models system in Claude Code Router (CCR), enables non-multimodal (text-only) models to process and understand visual information by wrapping an OpenAI-compatible vision model into a Model Context Protocol (MCP) tool. This page details the implementation of `packages/core/src/mcp/fusion-vision-mcp.ts` [packages/core/src/mcp/fusion-vision-mcp.ts:1](), tool naming conventions, configuration parameters, and the data flow that bridges text-only LLMs to vision capabilities.

Sources: [packages/core/src/mcp/fusion-vision-mcp.ts:1-1]()

## Fusion Vision Architecture

Fusion Vision operates as a standalone Node.js sidecar process communicating via JSON-RPC over standard input/output. When a Fusion profile configures vision, the gateway spawns the sidecar with specific environment bindings to intercept and fulfill image analysis requests.

```mermaid
graph TB
    subgraph "Natural Language Space (LLM Interaction)"
        BaseModel["BaseModel<br/>(Text-Only LLM)"]
        VisionToolDef["visionTool<br/>(Tool Definition)"]
        ToolCall["ToolCall<br/>(vision_understand)"]
    end
    
    subgraph "Code Entity Space (Gateway & MCP)"
        Plugin["ClaudeCodeRouterPlugin<br/>packages/core/src/gateway/claude-code-router-plugin.ts"]
        VisionSidecar["fusionVisionMCP<br/>packages/core/src/mcp/fusion-vision-mcp.ts"]
        UpstreamVision["OpenAI-Compatible Vision Provider<br/>(GPT-4o, GLM-5V)"]
    end

    BaseModel --> VisionToolDef
    BaseModel -- "Invokes" --> ToolCall
    ToolCall --> Plugin
    Plugin -- "Spawns" --> VisionSidecar
    VisionSidecar -- "HTTP Fetch /v1/chat/completions" --> UpstreamVision
    UpstreamVision -- "Analysis Result" --> VisionSidecar
    VisionSidecar -- "JSON-RPC Tool Result" --> Plugin
    Plugin -- "Context Injection" --> BaseModel
```

Sources: [packages/core/src/mcp/fusion-vision-mcp.ts:76-103](), [packages/core/test/integration/mcp/fusion-vision-mcp.test.mjs:75-87]()

## Implementation Details

### Tool Definition and Naming
The sidecar reads environment variables to dynamically resolve the tool name, title, and operational mode. By default, `FUSION_BUILTIN_TOOL_KIND` defaults to `vision`, and the tool name resolves to `vision_understand` or a custom configured identifier [packages/core/src/mcp/fusion-vision-mcp.ts:76-79]().

The `visionTool` object defines the input schema expected by the base model, accepting single or multiple images via base64, file paths, or URLs, alongside a mandatory `prompt` [packages/core/src/mcp/fusion-vision-mcp.ts:80-103]():

```typescript
const visionTool = {
  description: "Analyze one or more images with this Fusion profile's configured OpenAI-compatible vision model.",
  inputSchema: objectSchema({
    detail: { enum: ["auto", "low", "high"], type: "string" },
    imageBase64: { description: "Single raw base64 image payload or data URL.", type: "string" },
    imagePath: { description: "Single local image path.", type: "string" },
    imageUrl: { description: "Single HTTP(S) image URL, data URL, or bare base64 payload.", type: "string" },
    images: { ... },
    prompt: { description: "Task instruction for image analysis.", type: "string" },
    systemPrompt: { type: "string" },
    timeoutMs: { minimum: 100, type: "number" }
  }, ["prompt"]),
  name: toolName,
  title: toolTitle
};
```

Sources: [packages/core/src/mcp/fusion-vision-mcp.ts:76-103]()

### Sidecar Communication and Usage Syncing
The `fusion-vision-mcp.ts` module runs as an isolated process managed via `process.stdin` and `process.stdout` data framing [packages/core/src/mcp/fusion-vision-mcp.ts:131-183](). It parses incoming JSON-RPC 2.0 requests (`tools/call`), executes the upstream vision API call using `VISION_GATEWAY_BASE_URL` and `VISION_GATEWAY_API_KEY`, and asynchronously synchronizes billing and token usage metrics back to CCR via `CCR_FUSION_USAGE_SYNC_ENDPOINT` [packages/core/src/mcp/fusion-vision-mcp.ts:81-87](), [packages/core/test/integration/mcp/fusion-vision-mcp.test.mjs:75-87]().

Sources: [packages/core/src/mcp/fusion-vision-mcp.ts:131-183](), [packages/core/test/integration/mcp/fusion-vision-mcp.test.mjs:75-87]()

## Configuration and Environment Variables

The gateway injects environment variables into the spawned MCP process to establish authentication and endpoint routing:

| Environment Variable | Description |
| :--- | :--- |
| `FUSION_BUILTIN_TOOL_KIND` | Sets the tool operation mode (`vision` or `web_search`). |
| `FUSION_TOOL_NAME` / `FUSION_VISION_TOOL_NAME` | Overrides the MCP tool identifier exposed to the model. |
| `VISION_GATEWAY_API_KEY` | Upstream API key for authentication. |
| `VISION_GATEWAY_BASE_URL` | Base URL for the OpenAI-compatible vision endpoint. |
| `VISION_MODEL` | Target model selector string used for upstream dispatch. |
| `CCR_FUSION_USAGE_SYNC_ENDPOINT` | Endpoint for reporting batched token usage and costs. |

Sources: [packages/core/src/mcp/fusion-vision-mcp.ts:76-79](), [packages/core/test/integration/mcp/fusion-vision-mcp.test.mjs:75-87]()

## Giving Non-Multimodal Models Image Understanding

The primary architectural benefit of this subsystem is granting vision capabilities to text-only code models (e.g., DeepSeek-V3 or standard LLMs) without native image processing loops:

```mermaid
sequenceDiagram
    participant User as User
    participant LLM as BaseModel (Text-Only)
    participant Gateway as ClaudeCodeRouterPlugin
    participant Sidecar as fusion-vision-mcp
    participant Upstream as VisionProvider

    User->>LLM: Prompt with Image Reference
    LLM->>Gateway: Tool Call (vision_understand, { imageBase64, prompt })
    Gateway->>Sidecar: JSON-RPC tools/call
    Sidecar->>Upstream: POST /v1/chat/completions (Image Payload)
    Upstream-->>Sidecar: Text Analysis Result
    Sidecar-->>Gateway: Tool Result Content
    Gateway-->>LLM: Injected Tool Result
    LLM-->>User: Final Natural Language Response
```

Sources: [packages/core/src/mcp/fusion-vision-mcp.ts:178-182](), [packages/core/test/integration/mcp/fusion-vision-mcp.test.mjs:96-112]()

---

# Page: Built-In Web Search

# Built-In Web Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/issue-reviews/2026-09-09.md](docs/issue-reviews/2026-09-09.md)
- [docs/src/content/docs/en/configuration/fusion-web-search.md](docs/src/content/docs/en/configuration/fusion-web-search.md)
- [docs/src/content/docs/zh/configuration/fusion-web-search.md](docs/src/content/docs/zh/configuration/fusion-web-search.md)
- [packages/core/src/gateway/features/codex-multi-agent-bridge.ts](packages/core/src/gateway/features/codex-multi-agent-bridge.ts)
- [packages/core/src/gateway/features/codex-patch-bridge.ts](packages/core/src/gateway/features/codex-patch-bridge.ts)
- [packages/core/src/gateway/features/hosted-web-search/discovery.ts](packages/core/src/gateway/features/hosted-web-search/discovery.ts)
- [packages/core/src/gateway/features/hosted-web-search/index.ts](packages/core/src/gateway/features/hosted-web-search/index.ts)
- [packages/core/src/gateway/features/hosted-web-search/request-transform.ts](packages/core/src/gateway/features/hosted-web-search/request-transform.ts)
- [packages/core/src/gateway/features/hosted-web-search/response-transform.ts](packages/core/src/gateway/features/hosted-web-search/response-transform.ts)
- [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs](packages/core/test/integration/gateway/gateway-virtual-models.test.mjs)
- [packages/core/test/unit/gateway/codex-multi-agent-bridge.test.mjs](packages/core/test/unit/gateway/codex-multi-agent-bridge.test.mjs)
- [packages/core/test/unit/gateway/sse-utf8-chunk-boundary.test.mjs](packages/core/test/unit/gateway/sse-utf8-chunk-boundary.test.mjs)

</details>



## Purpose and Scope

The Fusion Web Search capability allows any model—even those without native search abilities—to perform real-time web lookups. This is achieved by wrapping the base model in a **Fusion Model** profile that attaches a built-in search tool (`ccr-fusion-builtins / web_search`). The system supports multiple search providers including Brave, Bing, Google CSE, Serper, SerpAPI, Tavily, and Exa.

A unique feature of CCR is the **In-app Browser** mode, which performs searches through a hidden built-in browser window in CCR Desktop, extracting visible content without requiring an external search API key. When a model invokes the search tool, CCR executes the search via the configured provider (`selectHostedWebSearchProtocolRecords`) and injects the results back into the model's context as synthesized evidence (`prepareHostedWebSearchProtocolRequestBody`).

Sources: [docs/src/content/docs/en/configuration/fusion-web-search.md:1-18](), [packages/core/src/gateway/features/hosted-web-search/index.ts:1-4]()

---

## Architecture and Data Flow

The Web Search system is integrated into the gateway pipeline via request/response transforms (`createHostedWebSearchProtocolContext`, `hostedWebSearchProtocolResponseStream`) and sidecar MCP or browser service integrations.

```mermaid
sequenceDiagram
    participant Agent as "Agent / Client"
    participant Gateway as "GatewayService"
    participant Transform as "createHostedWebSearchProtocolContext"
    participant Discovery as "selectHostedWebSearchProtocolRecords"
    participant Stream as "hostedWebSearchProtocolResponseStream"

    Agent->>Gateway: "POST /v1/messages (Fusion Model)"
    Gateway->>Transform: "Inspects body for WebSearch declaration"
    Transform-->>Gateway: "HostedWebSearchProtocolContext"
    Gateway->>Discovery: "Resolve tool query hint & fetch results"
    Discovery-->>Gateway: "BrowserWebSearchProtocolRecord[]"
    Gateway->>Stream: "Transform stream with injected evidence"
    Stream-->>Agent: "Synthesized response with web search evidence"
```

Sources: [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-43](), [packages/core/src/gateway/features/hosted-web-search/response-transform.ts:12-28]()

### Code Entity Mapping

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Request Context Factory** | `createHostedWebSearchProtocolContext` | [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-43]() |
| **Continuation Context** | `createClaudeCodeWebSearchContinuationContext` | [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:45-72]() |
| **Protocol Response Stream** | `hostedWebSearchProtocolResponseStream` | [packages/core/src/gateway/features/hosted-web-search/response-transform.ts:12-59]() |
| **Declaration Discovery** | `hasHostedWebSearchDeclaration` | [packages/core/src/gateway/features/hosted-web-search/discovery.ts:39-50]() |
| **Query Hint Extractor** | `extractHostedWebSearchQueryHint` | [packages/core/src/gateway/features/hosted-web-search/discovery.ts:134-148]() |

Sources: [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-72](), [packages/core/src/gateway/features/hosted-web-search/response-transform.ts:12-59](), [packages/core/src/gateway/features/hosted-web-search/discovery.ts:39-148]()

---

## Supported Search Providers

CCR supports a wide array of search providers configured via Fusion Model profiles or environment variables.

| Provider | Type | Description |
| :--- | :--- | :--- |
| **In-app Browser** | Electron | Uses a hidden `WebContentsView` to scrape results from Bing, Google, or DuckDuckGo. No API key required. |
| **Brave** | API | High-quality search results with privacy focus. |
| **Bing** | API | Microsoft Bing Search API integration. |
| **Google CSE** | API | Google Custom Search Engine. |
| **Serper / SerpAPI** | API | Aggregators for Google search results. |
| **Tavily / Exa** | AI Search | Search engines specifically optimized for LLM agents. |

Sources: [docs/src/content/docs/en/configuration/fusion-web-search.md:12-25]()

---

## Request/Response Transforms and Discovery

The gateway handles web search declarations across multiple upstream protocols (`anthropic_messages`, `openai_chat_completions`, `openai_responses`, `gemini_generate_content`).

### Request Transformation
When an inbound request declares a hosted web search tool (such as Anthropic's `WebSearch` or OpenAI's `web_search`), `createHostedWebSearchProtocolContext` detects the declaration and extracts a query hint (`extractHostedWebSearchQueryHint`) [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-43](), [packages/core/src/gateway/features/hosted-web-search/discovery.ts:134-148]().

For Cowork / Claude Code plain `WebSearch` tool declarations, the gateway recognizes reserved untyped tool names, strips the intercepted tool and its forced choice, and injects evidence into system prompts while preserving unrelated custom functions [docs/issue-reviews/2026-09-09.md:106-121]().

### Response Streaming and Synthesis
The function `hostedWebSearchProtocolResponseStream` intercepts the upstream SSE or JSON stream, collects or retrieves search records via `selectHostedWebSearchProtocolRecords`, and injects formatted search answers or context blocks into the model output [packages/core/src/gateway/features/hosted-web-search/response-transform.ts:12-59]().

Sources: [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-124](), [packages/core/src/gateway/features/hosted-web-search/response-transform.ts:12-59](), [docs/issue-reviews/2026-09-09.md:106-121]()

---

## Browser Search Proxy and Evidence Injection

```mermaid
sequenceDiagram
    participant Client as "Client Request"
    participant Gateway as "GatewayService"
    participant RequestTransform as "prepareHostedWebSearchProtocolRequestBody"
    participant SearchMCP as "BrowserWebSearchMcpService"
    participant ResponseTransform as "hostedWebSearchProtocolResponseStream"

    Client->>Gateway: "Inbound POST request with tool declaration"
    Gateway->>RequestTransform: "Strip hosted tool & append evidence to system text"
    RequestTransform-->>Gateway: "Modified request body"
    Gateway->>SearchMCP: "Execute search (In-app Browser / API)"
    SearchMCP-->>Gateway: "BrowserWebSearchProtocolRecord[]"
    Gateway->>ResponseTransform: "Stream response & inject search records"
    ResponseTransform-->>Client: "Synthesized output with evidence"
```

Sources: [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:79-104](), [packages/core/src/gateway/features/hosted-web-search/response-transform.ts:12-59]()

---

## Configuration Variables

Search behavior is governed by parameters configurable in Fusion profiles or environment variables:

| Variable | Description | Default |
| :--- | :--- | :--- |
| `BROWSER_SEARCH_ENGINE` | The engine to use (`bing`, `google`, `duckduckgo`). | `bing` |
| `BROWSER_SEARCH_RESULT_COUNT` | Number of results to return. | `5` |
| `BROWSER_SEARCH_LANGUAGE` | Language for search results (e.g., `en`, `zh-CN`). | `undefined` |
| `BROWSER_SEARCH_COUNTRY` | Region for search results (e.g., `US`, `CN`). | `undefined` |
| `BROWSER_SEARCH_SAFE_SEARCH` | Filtering level (`moderate`, `off`, `strict`). | `moderate` |
| `BROWSER_SEARCH_TIMEOUT_MS` | Max time to wait for search completion. | `30000` |

Sources: [docs/src/content/docs/en/configuration/fusion-web-search.md:20-25]()

---

## Troubleshooting

When web search execution fails, check the following:
1. **Search Provider Key:** Ensure API keys for external search services are valid and not rate-limited [docs/src/content/docs/en/configuration/fusion-web-search.md:29-31]().
2. **Request Logs:** Inspect Fusion tool errors and diagnostics in the gateway logs [docs/src/content/docs/en/configuration/fusion-web-search.md:29-31]().
3. **Environment Limitations:** `In-app Browser` mode requires CCR Desktop (Electron). Headless CLI or server deployments must rely on API-backed search providers [docs/src/content/docs/en/configuration/fusion-web-search.md:27-28]().

Sources: [docs/src/content/docs/en/configuration/fusion-web-search.md:27-31]()

---

# Page: Custom MCP Tools

# Custom MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/fusion-mcp-tool.md](docs/src/content/docs/en/configuration/fusion-mcp-tool.md)
- [docs/src/content/docs/zh/configuration/fusion-mcp-tool.md](docs/src/content/docs/zh/configuration/fusion-mcp-tool.md)
- [packages/core/src/gateway/core-runtime/config-compiler.ts](packages/core/src/gateway/core-runtime/config-compiler.ts)
- [packages/core/src/mcp/fusion-config.ts](packages/core/src/mcp/fusion-config.ts)
- [packages/core/src/mcp/grok-media-mcp.ts](packages/core/src/mcp/grok-media-mcp.ts)
- [packages/core/src/media/models.ts](packages/core/src/media/models.ts)
- [packages/core/src/media/service.ts](packages/core/src/media/service.ts)
- [packages/core/src/media/tools.ts](packages/core/src/media/tools.ts)
- [packages/core/test/unit/agents/provider-plugin-runtime-identity.test.mjs](packages/core/test/unit/agents/provider-plugin-runtime-identity.test.mjs)

</details>



Custom MCP (Model Context Protocol) tools allow you to extend the capabilities of a Fusion model by attaching local scripts, internal systems, or remote services as model-callable tools. This mechanism enables a base LLM to interact with local runtimes, external APIs, or specialized capabilities through a standardized protocol.

## Overview and Scope

In Claude Code Router (CCR), custom MCP tools are integrated directly through the **Fusion Model** subsystem and compiled during runtime configuration generation. When a user defines a `VirtualModelProfileConfig`, they can attach both generic MCP servers (using `stdio`, `streamable-http`, or `sse` transports) and specialized built-in tool artifacts (such as vision, web search, or media tools). 

Key architectural components include:
- **Configuration Compilation**: Translating user Fusion profiles into core gateway MCP server definitions via `compileCoreGatewayConfig()` [packages/core/src/gateway/core-runtime/config-compiler.ts:43-51]() and `fusionBuiltinToolArtifacts()` [packages/core/src/mcp/fusion-config.ts:19-27]().
- **Transport Flexibility**: Supporting local command-line processes (`stdio`) and remote services (`streamable-http` / `sse`) [docs/src/content/docs/en/configuration/fusion-mcp-tool.md:14-15]().
- **Fallback Resilience**: Providing deterministic error handling and fallbacks when discovered tools are missing or unavailable.

Sources: [packages/core/src/gateway/core-runtime/config-compiler.ts:43-51](), [packages/core/src/mcp/fusion-config.ts:19-27](), [docs/src/content/docs/en/configuration/fusion-mcp-tool.md:10-17]()

---

## Fusion Tool Configuration and Compilation

When the gateway compiles its runtime configuration, user-defined Fusion profiles and their associated tool bindings are translated into executable core gateway MCP instances. This phase resolves endpoints, security tokens, and environment parameters.

### Code Entity Space: Fusion Configuration Compilation

The following diagram illustrates how the core runtime supervisor and configuration compiler translate high-level `AppConfig` virtual model profiles into gateway-level MCP server artifacts using functions defined in code entities:

```mermaid
graph TD
    AppConfig["AppConfig<br/>(config.ts)"] -->|passed to| Compile["compileCoreGatewayConfig()<br/>(config-compiler.ts)"]
    Compile -->|extracts| Profiles["virtualModelProfiles<br/>(AppConfig)"]
    Profiles -->|processed by| Artifacts["fusionBuiltinToolArtifacts()<br/>(fusion-config.ts)"]
    
    subgraph "Artifact Generation"
        Artifacts -->|spawns| Vision["fusionBuiltinMcpServer()<br/>(kind: vision)"]
        Artifacts -->|spawns| Search["fusionBuiltinMcpServer()<br/>(kind: web_search)"]
        Artifacts -->|registers| Browser["registerBrowserWebSearchMcpServer()<br/>(browser-web-search-proxy)"]
    end

    Vision --> GatewayProviders["Core Gateway Providers & MCP Servers"]
    Search --> GatewayProviders
    Browser --> GatewayProviders
```

Sources: [packages/core/src/gateway/core-runtime/config-compiler.ts:43-97](), [packages/core/src/mcp/fusion-config.ts:19-112]()

---

## Tool Discovery and Transports

Tool discovery enables the CCR UI and gateway to fetch tool definitions from an MCP server prior to binding them to a Fusion model [docs/src/content/docs/en/configuration/fusion-mcp-tool.md:16-17]().

### Transport Implementations

| Transport | Implementation Detail | Source |
|-----------|-----------------------|--------|
| **stdio** | Local command-line tools. Uses `spawn` for local processes executing via Node, Python, or shell binaries. | [docs/src/content/docs/en/configuration/fusion-mcp-tool.md:14-14]() |
| **streamable-http** | Remote MCP services communicating over standard HTTP POST requests carrying JSON-RPC payloads. | [docs/src/content/docs/en/configuration/fusion-mcp-tool.md:15-15]() |
| **sse** | Server-Sent Events establishing persistent remote tool channels. | [docs/src/content/docs/en/configuration/fusion-mcp-tool.md:15-15]() |

Sources: [docs/src/content/docs/en/configuration/fusion-mcp-tool.md:12-17]()

---

## Fallback Handling and Resilience

When a real MCP server fails to respond during tool execution or if a registered tool is missing from discovery, CCR utilizes fallback mechanisms to prevent agent loops from crashing. 

The fallback architecture ensures that if a model attempts to invoke a tool that exists in a declared profile schema but is unreachable on the active transport layer, a structured error or fallback response is returned rather than an unhandled gateway exception.

Sources: [packages/core/src/gateway/core-runtime/config-compiler.ts:85-112](), [packages/core/src/mcp/fusion-config.ts:33-72]()

---

## Media Tools Integration as Fusion Tools

Media capabilities (such as image generation, image editing, and video generation) are exposed as specialized built-in Fusion tools rather than traditional ToolHub components [docs/src/content/docs/en/configuration/fusion-mcp-tool.md:18-21]().

### Code Entity Space: Media Tool Execution Flow

The sequence below details the code entities responsible for processing media tool requests coming from a Fusion model through the MCP server interface into the underlying media service:

```mermaid
graph LR
    Agent["AI Agent<br/>(Model Context)"] -->|calls tool| HttpHandler["handleMediaToolsMcpRequest()<br/>(grok-media-mcp.ts)"]
    HttpHandler -->|parses RPC| JsonRpc["handleJsonRpcRequest()<br/>(grok-media-mcp.ts)"]
    JsonRpc -->|invokes| CallTool["callTool()<br/>(grok-media-mcp.ts)"]
    
    subgraph "Media Service Layer"
        CallTool -->|delegates to| MediaServ["MediaService<br/>(service.ts)"]
        MediaServ -->|validates binding| Bindings["mediaToolBindingsForConfig()<br/>(tools.ts)"]
        MediaServ -->|executes operation| Exec["GatewayMediaExecutor<br/>(executors.ts)"]
    end

    Exec --> Upstream["Upstream AI Provider / Gateway"]
    Upstream --> MediaServ
    MediaServ --> HttpHandler
    HttpHandler --> Agent
```

Sources: [packages/core/src/media/tools.ts:30-81](), [packages/core/src/media/service.ts:50-154](), [packages/core/src/mcp/grok-media-mcp.ts:29-64]()

---

# Page: Media Generation

# Media Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/fusion-mcp-tool.md](docs/src/content/docs/en/configuration/fusion-mcp-tool.md)
- [docs/src/content/docs/zh/configuration/fusion-mcp-tool.md](docs/src/content/docs/zh/configuration/fusion-mcp-tool.md)
- [packages/core/src/mcp/grok-media-mcp.ts](packages/core/src/mcp/grok-media-mcp.ts)
- [packages/core/src/media/contracts.ts](packages/core/src/media/contracts.ts)
- [packages/core/src/media/executors.ts](packages/core/src/media/executors.ts)
- [packages/core/src/media/models.ts](packages/core/src/media/models.ts)
- [packages/core/src/media/service.ts](packages/core/src/media/service.ts)
- [packages/core/src/media/tools.ts](packages/core/src/media/tools.ts)
- [packages/core/test/integration/gateway/gateway-client-disconnect.test.mjs](packages/core/test/integration/gateway/gateway-client-disconnect.test.mjs)
- [packages/core/test/integration/mcp/grok-media-service.test.mjs](packages/core/test/integration/mcp/grok-media-service.test.mjs)
- [packages/core/test/support/loopback-listener.mjs](packages/core/test/support/loopback-listener.mjs)
- [packages/core/test/unit/agents/codex-media-preview-bridge.test.mjs](packages/core/test/unit/agents/codex-media-preview-bridge.test.mjs)
- [packages/core/test/unit/media/media-executor-download.test.mjs](packages/core/test/unit/media/media-executor-download.test.mjs)

</details>



## Purpose and Scope
The Media Generation subsystem within Claude Code Router (CCR) provides native multi-provider image generation, image editing, and asynchronous video generation capabilities to Fusion models. It exposes media operations via standard Model Context Protocol (MCP) servers (`/__ccr/media/mcp`), manages secure artifact downloading and storage with strict size limits, supports fallback/retry configurations, and provides a preview bridge for Codex applications via Chrome DevTools Protocol (CDP) injection.

Sources: `[docs/src/content/docs/en/configuration/fusion-mcp-tool.md:1-88]`, `[packages/core/src/media/service.ts:50-124]()`

---

## 1. Media Subsystem Contracts and Core Models

Media capabilities are classified into image and video kinds using model selector heuristics and capability declarations (`[packages/core/src/media/models.ts:29-34]()`, `[packages/core/src/media/models.ts:61-68]()`). 

The configuration binds model selectors to runtime tool names via `mediaToolBindingsForConfig` (`[packages/core/src/media/tools.ts:30-81]()`). Imported Grok agent credentials (`isImportedGrokAgentProvider`) automatically contribute default fallback models (`[packages/core/src/media/models.ts:36-41]`, `[packages/core/src/media/models.ts:54-58]()`).

```mermaid
graph TD
    subgraph Natural Language Space
        A["Fusion Model Profile"] --> B["Image Generation Tool"]
        A --> C["Video Generation Tool"]
    end
    subgraph Code Entity Space
        B -->|calls| D["mediaToolBindingsForConfig(config)"]
        C -->|calls| D
        D -->|uses| E["grokMediaModelKind(model)"]
        D -->|checks| F["providerSupportsMediaKind(provider, kind)"]
        E -->|returns| G["image / video"]
        F -->|evaluates| H["GatewayProviderConfig"]
    end
```
Sources: `[packages/core/src/media/models.ts:29-68]`, `[packages/core/src/media/tools.ts:30-81]()`

---

## 2. Media Executors and Artifact Download Handling

The `GatewayMediaExecutor` class manages direct interactions with upstream media providers (`[packages/core/src/media/executors.ts:31-35]()`). It supports:
- `imageGenerate`: Requests image generations via JSON payload `[packages/core/src/media/executors.ts:37-45]()`.
- `imageEdit`: Submits 1 to 3 images with editing prompts `[packages/core/src/media/executors.ts:47-57]()`.
- `videoGenerate` & `resumeVideo`: Polls asynchronous video generation jobs until completion (`status === "done"`) `[packages/core/src/media/executors.ts:59-97]()`.
- `download`: Fetches generated artifacts, enforces a 250 MB size limit (`maxApiArtifactBytes`), writes securely to temporary files (`0o600`), and cancels upstream stream readers upon size violations or errors `[packages/core/src/media/executors.ts:99-150]()`.

```mermaid
graph TD
    subgraph Natural Language Space
        A["Image / Video Generation Request"] --> B["Upstream Provider API"]
    end
    subgraph Code Entity Space
        B -->|returns remoteUrl| C["GatewayMediaExecutor.download(result, signal)"]
        C -->|fetches| D["fetchMediaArtifact(remoteUrl, base, signal)"]
        D -->|streams chunks| E["openSync(temporary, wx, 0o600)"]
        E -->|validates size <= 250MB| F["MediaArtifactStore"]
    end
```
Sources: `[packages/core/src/media/executors.ts:14-150]`, `[packages/core/test/unit/media/media-executor-download.test.mjs:50-76]()`

---

## 3. Media Service and Asynchronous Job Management

`MediaService` coordinates job execution queues, persistence, and cleanup (`[packages/core/src/media/service.ts:50-124]()`). 
- **Storage**: Uses `MediaJobStore` and `MediaArtifactStore` rooted at `CONFIGDIR/grok-media` `[packages/core/src/media/service.ts:44-71]()`.
- **Concurrency & Timeouts**: Enforces execution limits and purges expired artifacts according to `mediaTools` configuration (`[docs/src/content/docs/en/configuration/fusion-mcp-tool.md:70-81]()`).
- **Lifecycle**: `start()` recovers interrupted jobs and initializes retention cleanup timers, while `stop()` aborts active controllers and flushes queues (`[packages/core/src/media/service.ts:73-124]()`).

Sources: `[packages/core/src/media/service.ts:44-124]`, `[docs/src/content/docs/en/configuration/fusion-mcp-tool.md:70-81]()`

---

## 4. Grok-Media MCP and Media-Tools Proxy

The media subsystem exposes an integrated MCP server and static artifact serving router:
- `handleMediaToolsMcpRequest`: Implements a JSON-RPC 2.0 server supporting `initialize`, `ping`, `tools/list`, and `tools/call` over `streamable-http` at `/__ccr/media/mcp` (`[packages/core/src/mcp/grok-media-mcp.ts:29-64]()`, `[packages/core/src/mcp/grok-media-mcp.ts:127-157]()`).
- `handleMediaArtifactRequest`: Serves media artifacts with HTTP Range request support, strict Content Security Policy headers (`default-src 'none'`), and SHA-256 ETags (`[packages/core/src/mcp/grok-media-mcp.ts:66-125]()`).

```mermaid
graph TD
    subgraph Natural Language Space
        A["MCP Client Request"] --> B["HTTP POST /__ccr/media/mcp"]
        C["Artifact Preview Request"] --> D["HTTP GET /__ccr/media/artifacts/:id"]
    end
    subgraph Code Entity Space
        B --> E["handleMediaToolsMcpRequest(request, response, service)"]
        E --> F["handleJsonRpcRequest(payload, service)"]
        F --> G["callTool(params, service)"]
        D --> H["handleMediaArtifactRequest(request, response, url, service)"]
        H --> I["MediaService.resolveArtifact(id, token)"]
    end
```
Sources: `[packages/core/src/mcp/grok-media-mcp.ts:29-125]`, `[docs/src/content/docs/en/configuration/fusion-mcp-tool.md:58-66]()`

---

## 5. Codex Media Preview Bridge

The Codex media preview bridge integrates generated media previews directly into Codex application views (`[packages/core/test/unit/agents/codex-media-preview-bridge.test.mjs:27-137]()`).
- **Kill Switch**: Controlled by `shouldEnableCodexMediaPreviewBridge()` checking `CCR_CODEX_INLINE_VIDEO_PREVIEW` (`[packages/core/test/unit/agents/codex-media-preview-bridge.test.mjs:27-41]()`).
- **CDP User Data Prep**: `prepareCodexAppCdpUserDataDir()` assigns random loopback DevTools ports (`--remote-debugging-port=0`) and removes stale sockets (`[packages/core/test/unit/agents/codex-media-preview-bridge.test.mjs:43-58]()`).
- **URL Security Validation**: Validates artifact URLs against strict CCR origin requirements, current path prefixes (`/__ccr/media/artifacts/`), UUID formats, and access tokens (`[packages/core/test/unit/agents/codex-media-preview-bridge.test.mjs:60-72]()`).
- **Blob Injection Script**: Injects mutation observers into the target page to transform media links into safe local `Blob` URLs without bypassing CSP policies (`[packages/core/test/unit/agents/codex-media-preview-bridge.test.mjs:74-86]()`).

Sources: `[packages/core/test/unit/agents/codex-media-preview-bridge.test.mjs:27-137]()`

---

# Page: Bot and IM Relay

# Bot and IM Relay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/verify-packaged-app.cjs](build/verify-packaged-app.cjs)
- [electron-builder.json](electron-builder.json)
- [packages/core/src/agents/bot-gateway/env.ts](packages/core/src/agents/bot-gateway/env.ts)
- [packages/core/src/agents/bot-gateway/qr-login-service.ts](packages/core/src/agents/bot-gateway/qr-login-service.ts)
- [packages/core/src/agents/bot-gateway/sdk-import.ts](packages/core/src/agents/bot-gateway/sdk-import.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/gateway/runtime-change.ts](packages/core/src/gateway/runtime-change.ts)
- [packages/core/test/unit/agents/bot-gateway-env.test.mjs](packages/core/test/unit/agents/bot-gateway-env.test.mjs)
- [packages/ui/src/pages/home/components/settings.tsx](packages/ui/src/pages/home/components/settings.tsx)
- [packages/ui/src/pages/home/shared/config.ts](packages/ui/src/pages/home/shared/config.ts)

</details>



The Bot and IM Relay subsystem enables Claude Code Router (CCR) to bridge local AI agent sessions with various Instant Messaging (IM) platforms, providing real-time mobile notifications and session handoffs when the desktop becomes idle [packages/core/src/agents/bot-gateway/env.ts:10-77]().

This is a parent page. For deep technical details, see the child pages:
- [Bot Gateway Overview](#9.1) — BotGatewaySavedConfig, forward/handoff modes, bot-gateway env system, SDK import, QR login service, and binding bots to agent profiles.
- [Platform Setup Guides](#9.2) — Per-platform setup: Slack, Discord, Telegram, LINE, Weixin/iLink, WeCom, Feishu, and DingTalk — tokens, scopes, callback URLs, and CCR field mappings.

---

## System Overview

The Bot Gateway operates as an orchestration layer that translates CCR configuration into environment variables and runtime supervision parameters for agent processes [packages/core/src/agents/bot-gateway/env.ts:10-84](). It integrates with `@the-next-ai/bot-gateway-sdk` to connect to external chat services [packages/core/src/agents/bot-gateway/sdk-import.ts:4-21]().

**Diagram: Bot Gateway Process Bridge**

```mermaid
graph TD
    subgraph "CCR Core Config"
        AppConfig["AppConfig"] --> BotCfg["botGateway (default-config.ts)"]
        BotCfg --> SavedCfg["BotGatewaySavedConfig"]
    end

    subgraph "Environment Injection [env.ts]"
        SavedCfg --> ProfileEnv["botGatewayProfileEnv()"]
        ProfileEnv --> SDKImport["botGatewaySdkImportSpecifier()"]
    end

    subgraph "Runtime & IM Platforms"
        SDKImport --> AgentRuntime["Agent Process (Claude Code / Codex)"]
        AgentRuntime --> IM["IM Platforms (Slack, Discord, Weixin)"]
    end
```

**Sources:**
- [packages/core/src/agents/bot-gateway/env.ts:10-84]()
- [packages/core/src/config/default-config.ts:56-92]()
- [packages/core/src/agents/bot-gateway/sdk-import.ts:4-21]()

---

## Bot Gateway Overview

The Bot Gateway allows users to mirror agent output or switch interaction modes dynamically. Key capabilities include:

*   **Forwarding Modes**: `forwardAllAgentMessages` dictates whether all agent logs and turns are mirrored to the IM platform [packages/core/src/agents/bot-gateway/env.ts:38-38]().
*   **Handoff Configuration**: The `handoff` subsystem tracks user inactivity, screen locking, and wireless targets (`phoneBluetoothTargets`, `phoneWifiTargets`) to trigger session handoff [packages/core/src/agents/bot-gateway/env.ts:16-23]() [packages/core/src/agents/bot-gateway/env.ts:56-61]().
*   **QR Login Services**: For platforms like Weixin (`weixin-ilink`), `startBotGatewayQrLogin` and `waitBotGatewayQrLogin` manage headless QR session generation and polling [packages/core/src/agents/bot-gateway/qr-login-service.ts:49-165]().

For details, see [Bot Gateway Overview](#9.1).

**Diagram: QR Login and SDK Lifecycle**

```mermaid
graph TD
    subgraph "QR Login Service [qr-login-service.ts]"
        Start["startBotGatewayQrLogin()"] --> Client["createQrClient()"]
        Client --> Health["client.health()"]
        Health --> QRStart["auth.qr.start"]
        QRStart --> Wait["waitBotGatewayQrLogin()"]
    end

    subgraph "SDK Runtime"
        Client --> SDKMod["loadBotGatewaySdk()"]
        SDKMod --> Stdio["materializeBotGatewayStdioRunnerPath()"]
    end
```

**Sources:**
- [packages/core/src/agents/bot-gateway/env.ts:16-61]()
- [packages/core/src/agents/bot-gateway/qr-login-service.ts:49-198]()

---

## Platform Setup Guides

CCR supports multiple IM platforms, mapping each to specific authentication types (such as `token`, `app_secret`, or `qr_login`) and default transports (`websocket`, `socket`, or `stdio`) [packages/core/src/agents/bot-gateway/env.ts:28-55]() [packages/core/src/agents/bot-gateway/qr-login-service.ts:131-145](). 

Platform integrations are configured via `botConfigs` in the application state and matched against agent profiles [packages/core/src/config/default-config.ts:55-55]() [packages/core/src/agents/bot-gateway/env.ts:93-109]().

For detailed configuration instructions and credential mapping per platform, see [Platform Setup Guides](#9.2).

**Sources:**
- [packages/core/src/agents/bot-gateway/env.ts:93-109]()
- [packages/core/src/config/default-config.ts:55-92]()

---

## Child Pages

- [Bot Gateway Overview](#9.1) — Detailed architecture of the relay system, including idle detection and the `bot-gateway-env` logic.
- [Platform Setup Guides](#9.2) — Step-by-step instructions for Slack, Discord, Telegram, LINE, Weixin/iLink, WeCom, Feishu, and DingTalk.

---

# Page: Bot Gateway Overview

# Bot Gateway Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/verify-packaged-app.cjs](build/verify-packaged-app.cjs)
- [electron-builder.json](electron-builder.json)
- [packages/core/src/agents/bot-gateway/env.ts](packages/core/src/agents/bot-gateway/env.ts)
- [packages/core/src/agents/bot-gateway/qr-login-service.ts](packages/core/src/agents/bot-gateway/qr-login-service.ts)
- [packages/core/src/agents/bot-gateway/sdk-import.ts](packages/core/src/agents/bot-gateway/sdk-import.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/gateway/runtime-change.ts](packages/core/src/gateway/runtime-change.ts)
- [packages/core/test/unit/agents/bot-gateway-env.test.mjs](packages/core/test/unit/agents/bot-gateway-env.test.mjs)
- [packages/ui/src/pages/home/components/settings.tsx](packages/ui/src/pages/home/components/settings.tsx)
- [packages/ui/src/pages/home/shared/config.ts](packages/ui/src/pages/home/shared/config.ts)

</details>



## Purpose and Scope

The Bot Gateway is a specialized subsystem in Claude Code Router (CCR) designed to bridge AI agents (Claude Code, Codex, ZCode) with instant messaging (IM) platforms. It enables real-time interaction relay, allowing users to monitor agent progress or take over conversations from mobile or desktop IM clients.

The gateway supports two primary operational modes:
1. **Forward Agent Messages**: Mirrors all agent thoughts and outputs to the configured IM platform in real-time. [packages/core/src/agents/bot-gateway/env.ts:38]()
2. **Handoff Mode**: Automatically relays the interaction to IM only after the desktop environment becomes idle, ensuring continuity when the user leaves their workstation. [packages/core/src/agents/bot-gateway/env.ts:56-61]()

Sources: [packages/core/src/agents/bot-gateway/env.ts:1-84](), [packages/core/src/agents/bot-gateway/qr-login-service.ts:49-120]()

## Bot Gateway Architecture

The architecture revolves around `BotGatewaySavedConfig` entities which define the connection parameters for various IM platforms. These configurations are bound to specific `ProfileConfig` (Agent Config) profiles to enable relaying for that specific agent instance.

### Data Flow and Entity Mapping

The following diagram illustrates how configurations map to internal code entities and how environment variables are generated to drive the gateway.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserConfig["Bot Settings UI"]
        AgentProfile["Agent Config Profile"]
    end

    subgraph "Code Entity Space"
        BotSavedConfig["BotGatewaySavedConfig"]
        Profile["ProfileConfig"]
        RuntimeConfig["BotGatewayRuntimeConfig"]
        EnvGen["botGatewayProfileEnv()"]
    end

    subgraph "System Process"
        EnvVars["OS Environment Variables"]
        AgentProcess["Agent Process (Claude Code/Codex)"]
    end

    UserConfig -->|"defines"| BotSavedConfig
    AgentProfile -->|"references botConfigId"| Profile
    Profile -->|"botConfigId"| BotSavedConfig
    
    BotSavedConfig -->|"normalized into"| RuntimeConfig
    RuntimeConfig -->|"input to"| EnvGen
    Profile -->|"input to"| EnvGen
    
    EnvGen -->|"produces"| EnvVars
    EnvVars -->|"injected into"| AgentProcess
```

Sources: [packages/core/src/agents/bot-gateway/env.ts:10-84](), [packages/core/src/agents/bot-gateway/env.ts:93-134](), [packages/core/src/agents/bot-gateway/env.ts:151-170]()

## Implementation Details

### Configuration Normalization
The system uses configuration merging and normalization functions like `resolveBotGatewayConfig` to transform saved user preferences into a validated `BotGatewayRuntimeConfig`. This includes normalizing platform names and determining the appropriate authentication type. [packages/core/src/agents/bot-gateway/env.ts:93-109]()

| Platform | Code Identifier | Auth Type Mapping |
| :--- | :--- | :--- |
| Weixin / iLink | `weixin-ilink` | `qr_login` |
| Feishu / Lark | `feishu` | `app_secret` |
| DingTalk | `dingtalk` | `app_secret` |
| WeCom | `wecom` | `app_secret` |

Sources: [packages/core/src/agents/bot-gateway/env.ts:93-134](), [packages/core/src/agents/bot-gateway/env.ts:145-170]()

### The bot-gateway-env System
When an agent is launched, the `botGatewayProfileEnv` function generates a comprehensive set of environment variables. These variables instruct the agent's internal SDK on how to connect to the gateway.

Key variables include:
* `CCR_BOT_GATEWAY_PLATFORM`: The target IM platform. [packages/core/src/agents/bot-gateway/env.ts:45]()
* `CCR_BOT_GATEWAY_CONFIG_JSON`: Serialized integration settings. [packages/core/src/agents/bot-gateway/env.ts:33]()
* `CCR_BOT_HANDOFF_ENABLED`: Boolean flag for handoff logic. [packages/core/src/agents/bot-gateway/env.ts:56]()
* `BOT_GATEWAY_STATE_DIR`: Local path for session persistence. [packages/core/src/agents/bot-gateway/env.ts:27]()

Sources: [packages/core/src/agents/bot-gateway/env.ts:10-84](), [packages/core/src/agents/bot-gateway/env.ts:140-170]()

## SDK Import and Bundling

The gateway dynamic SDK loading mechanism relies on `botGatewaySdkImportSpecifier` to resolve paths robustly across different operating systems, handling Windows absolute paths and file URL schemes correctly. [packages/core/src/agents/bot-gateway/sdk-import.ts:6-21]()

Additionally, `materializeBotGatewayStdioRunnerPath` copies bundled runner scripts out of `app.asar` container paths into local configuration directories when necessary for subprocess execution. [packages/core/src/agents/bot-gateway/qr-login-service.ts:179-210]()

Sources: [packages/core/src/agents/bot-gateway/sdk-import.ts:1-21](), [packages/core/src/agents/bot-gateway/qr-login-service.ts:179-210]()

## QR Login Flow (Weixin/iLink)

For platforms like Weixin/iLink that require interactive authentication, `startBotGatewayQrLogin` and `waitBotGatewayQrLogin` implement a stateful polling flow in `qr-login-service.ts`. This service communicates with a bundled `bot-gateway-sdk` module via a `stdio` transport to manage the authentication lifecycle. [packages/core/src/agents/bot-gateway/qr-login-service.ts:49-165]()

**QR Authentication Sequence**

```mermaid
sequenceDiagram
    participant UI as BotSettings (Renderer)
    participant Svc as qr-login-service.ts (Main)
    participant SDK as BotGatewayClient (Subprocess)
    participant API as Platform API (Weixin)

    UI->>Svc: startBotGatewayQrLogin(request)
    Svc->>SDK: auth.qr.start
    SDK->>API: Fetch QR Code
    API-->>SDK: QR Image URL / SessionID
    SDK-->>Svc: QrStartResult
    Svc-->>UI: Return qrCodeUrl & sessionId
    
    loop Polling
        UI->>Svc: waitBotGatewayQrLogin(request)
        Svc->>SDK: auth.qr.wait
        SDK->>API: Check Login Status
        API-->>SDK: status (pending/confirmed)
        SDK-->>Svc: QrWaitResult
        Svc-->>UI: status update
    end

    Note over UI,API: Login Confirmed
    Svc->>Svc: closeQrClient()
```

Sources: [packages/core/src/agents/bot-gateway/qr-login-service.ts:49-120](), [packages/core/src/agents/bot-gateway/qr-login-service.ts:122-165](), [packages/core/src/agents/bot-gateway/qr-login-service.ts:179-198]()

## Binding Bots to Agent Profiles

Bots are bound to an **Agent Config Profile** via the `botConfigId` property. This allows for granular control over which agents report to which IM channels.

1. **Resolution**: The `resolveBotGatewayConfig` function merges global gateway settings with specific profile overrides. [packages/core/src/agents/bot-gateway/env.ts:93-109]()
2. **Surface Enforcement**: Bot features are typically only enabled for the `app` surface (desktop UI launched agents). If the surface is `cli`, the gateway is disabled to prevent background process conflicts. [packages/core/src/agents/bot-gateway/env.ts:93-101]()
3. **State Isolation**: Each profile-bot pair is assigned a unique `stateDir`, ensuring that login sessions for different accounts do not collide. [packages/core/src/agents/bot-gateway/qr-login-service.ts:58-60]()

Sources: [packages/core/src/agents/bot-gateway/env.ts:93-109](), [packages/core/src/agents/bot-gateway/env.ts:111-134](), [packages/core/src/agents/bot-gateway/qr-login-service.ts:58-60]()

---

# Page: Platform Setup Guides

# Platform Setup Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/verify-packaged-app.cjs](build/verify-packaged-app.cjs)
- [docs/src/content/docs/en/configuration/agents/grok.md](docs/src/content/docs/en/configuration/agents/grok.md)
- [docs/src/content/docs/en/configuration/observability.md](docs/src/content/docs/en/configuration/observability.md)
- [docs/src/content/docs/en/guides/cli.md](docs/src/content/docs/en/guides/cli.md)
- [docs/src/content/docs/zh/configuration/agents/grok.md](docs/src/content/docs/zh/configuration/agents/grok.md)
- [docs/src/content/docs/zh/configuration/observability.md](docs/src/content/docs/zh/configuration/observability.md)
- [docs/src/content/docs/zh/guides/cli.md](docs/src/content/docs/zh/guides/cli.md)
- [electron-builder.json](electron-builder.json)
- [packages/core/src/agents/bot-gateway/env.ts](packages/core/src/agents/bot-gateway/env.ts)
- [packages/core/src/agents/bot-gateway/qr-login-service.ts](packages/core/src/agents/bot-gateway/qr-login-service.ts)
- [packages/core/src/agents/bot-gateway/sdk-import.ts](packages/core/src/agents/bot-gateway/sdk-import.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/gateway/runtime-change.ts](packages/core/src/gateway/runtime-change.ts)
- [packages/core/test/unit/agents/bot-gateway-env.test.mjs](packages/core/test/unit/agents/bot-gateway-env.test.mjs)
- [packages/ui/src/pages/home/components/settings.tsx](packages/ui/src/pages/home/components/settings.tsx)
- [packages/ui/src/pages/home/shared/config.ts](packages/ui/src/pages/home/shared/config.ts)

</details>



This page provides comprehensive technical setup instructions for integrating the Claude Code Router (CCR) Bot Gateway with Instant Messaging (IM) platforms: Slack, Discord, Telegram, LINE, Weixin/iLink, WeCom, Feishu, and DingTalk. It covers required credentials, OAuth scopes, callback URLs, environment variable mappings, and runtime execution models.

---

## 9.2.1 Bot Gateway Architecture and Environment Mapping

The Bot Gateway operates as a background supervisor that translates agent sessions into IM channel events. When an agent profile is launched with bot integration enabled, `botGatewayProfileEnv` in `packages/core/src/agents/bot-gateway/env.ts` constructs platform-specific environment variables (`CCR_BOT_GATEWAY_*` and `CODEXL_BOT_GATEWAY_*`) passed to the runner subprocess [packages/core/src/agents/bot-gateway/env.ts:10-84]().

Title: Bot Gateway Architecture to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Messaging IM Client"]
        IMPlatform["IM Platform API Endpoint"]
    end

    subgraph "CodeEntitySpace"
        ProfileConfig["ProfileConfig (AppConfig)"] -->|"botGatewayProfileEnv"| EnvBuilder["packages/core/src/agents/bot-gateway/env.ts"]
        EnvBuilder -->|"CCR_BOT_GATEWAY_PLATFORM"| RuntimeProc["Bot Gateway Process"]
        RuntimeProc -->|"startBotGatewayQrLogin"| QrService["packages/core/src/agents/bot-gateway/qr-login-service.ts"]
        RuntimeProc -->|"client.request"| GatewayClient["BotGatewayClientWithRequest"]
    end

    User -->|"Message"| IMPlatform
    IMPlatform -->|"Webhook/WebSocket"| RuntimeProc
    RuntimeProc -->|"Inject Turn"| AgentSession["Agent Process"]
```
Sources: [packages/core/src/agents/bot-gateway/env.ts:10-84](), [packages/core/src/agents/bot-gateway/qr-login-service.ts:49-120]()

---

## 9.2.2 Slack Setup

Slack integration uses **Socket Mode**, allowing CCR to receive events via WebSocket connections without exposing a public HTTPS endpoint.

### Required Credentials & Mappings
| CCR Field | Slack Dashboard Name | Format / Type |
|-----------|----------------------|---------------|
| **Bot Token** | Bot User OAuth Token | `xoxb-...` |
| **App Token** | App-Level Token | `xapp-...` |

### Configuration and Scopes
1. **Create App**: Create a new application at [Slack API Apps](https://api.slack.com/apps).
2. **Socket Mode**: Enable Socket Mode and generate an App-Level Token containing the `connections:write` scope.
3. **Bot Token Scopes**: Under **OAuth & Permissions**, assign:
   - `app_mentions:read`, `chat:write`, `im:history`, `im:read`, `im:write`
   - `channels:history`, `channels:read` (for public channel relay)
   - `files:read`, `files:write` (for image and attachment forwarding)

Sources: [packages/core/test/unit/agents/bot-gateway-env.test.mjs:11-42]()

---

## 9.2.3 Discord Setup

Discord integration relies on a standard Bot Token and requires explicit **Privileged Gateway Intents** to read message payloads.

### Required Credentials & Mappings
| CCR Field | Discord Dashboard Name | Notes |
|-----------|------------------------|-------|
| **Bot Token** | Token | Located under the **Bot** tab |
| **Application ID** | Application ID | Located under **General Information** |

### Configuration Steps
1. **Application Registration**: Create an app in the [Discord Developer Portal](https://discord.com/developers/applications).
2. **Gateway Intents**: Enable **Message Content Intent** under the Bot settings tab. Without this intent, the bot receives empty message bodies.
3. **Permissions**: Generate an OAuth2 invite URL with `bot` and `applications.commands` scopes, granting `Send Messages`, `Read Message History`, and `Attach Files` permissions.

Sources: [packages/core/test/unit/agents/bot-gateway-env.test.mjs:11-42]()

---

## 9.2.4 Telegram Setup

Telegram provides a straightforward single-token authentication model via the official BotFather interface.

### Required Credentials & Mappings
| CCR Field | Source | Format |
|-----------|--------|--------|
| **Bot Token** | BotFather HTTP API Token | `123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ` |

### Configuration Steps
1. **Bot Registration**: Message `@BotFather` on Telegram and invoke `/newbot`.
2. **Group Privacy**: For group usage, invoke `/setprivacy` with `@BotFather` and set it to **Disabled** to let the bot process all group messages without explicit mentions.

Sources: [packages/core/test/unit/agents/bot-gateway-env.test.mjs:11-42]()

---

## 9.2.5 Weixin / iLink & QR Login Service

CCR supports WeChat (Weixin) integration through an integrated QR code authentication flow managed by `startBotGatewayQrLogin` and `waitBotGatewayQrLogin` in `packages/core/src/agents/bot-gateway/qr-login-service.ts` [packages/core/src/agents/bot-gateway/qr-login-service.ts:49-165]().

Title: Weixin QR Login State Machine
```mermaid
graph TD
    subgraph "UI_Renderer"
        StartQR["AppSettingsDialog / Settings"] -->|"ipcRenderer.invoke('bot-gateway:qr-start')"| StartAPI["startBotGatewayQrLogin()"]
    end

    subgraph "Core_QR_Login_Service"
        StartAPI -->|"Spawn Stdio Client"| Client["BotGatewayClientWithRequest"]
        Client -->|"auth.qr.start"| FetchQR["Retrieve sessionId & qrCodeUrl"]
        FetchQR --> WaitLoop["waitBotGatewayQrLogin()"]
        WaitLoop -->|"auth.qr.wait"| CheckStatus{"Status Confirmed?"}
        CheckStatus -- No --> WaitLoop
        CheckStatus -- Yes --> Complete["Session Active & Bound"]
    end
```
Sources: [packages/core/src/agents/bot-gateway/qr-login-service.ts:49-165](), [packages/ui/src/pages/home/components/settings.tsx:1-15]()

---

## 9.2.6 Enterprise Platforms (Feishu, WeCom, DingTalk)

Enterprise messaging systems require self-built application containers configured with specific event transport mechanisms.

### Platform Field Mappings
| Platform | CCR Platform ID | Required Fields | Transport Mode |
|----------|-----------------|-----------------|----------------|
| **Feishu** | `feishu` (or `lark`) | `App ID`, `App Secret` | WebSocket (Long-connection) [packages/core/test/unit/agents/bot-gateway-env.test.mjs:70-78]() |
| **WeCom** | `wecom` | `Corp ID`, `Agent ID`, `Secret` | HTTP / Webhook |
| **DingTalk** | `dingtalk` | `App Key`, `App Secret` | Stream Mode |

### Event Subscription
For Feishu and Lark integrations, developers must subscribe to the `im.message.receive_v1` event under the **Events & Callbacks** section in the Open Platform developer console to receive incoming messages.

Sources: [packages/core/test/unit/agents/bot-gateway-env.test.mjs:11-78]()

---

## 9.2.7 LINE Setup

LINE messaging utilizes the LINE Messaging API channel credentials.

### Required Credentials & Mappings
| CCR Field | LINE Developers Console Name |
|-----------|------------------------------|
| **Bot Token** (Channel Access Token) | Channel access token (long-lived) |
| **Channel Secret** | Channel secret |

### Configuration Steps
1. **Provider Console**: Create a Provider and a Messaging API channel in the [LINE Developers Console](https://developers.line.biz/console/).
2. **Token Generation**: Issue a long-lived Channel Access Token under the **Messaging API** settings tab.
3. **Group Settings**: Enable "Allow bot to join group chats" if group conversation mirroring is desired.

Sources: [packages/core/test/unit/agents/bot-gateway-env.test.mjs:11-42]()

---

# Page: Desktop UI

# Desktop UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/platform/windows-system.ts](packages/core/src/platform/windows-system.ts)
- [packages/electron/src/main/tray-controller.ts](packages/electron/src/main/tray-controller.ts)
- [packages/electron/src/main/update-service.ts](packages/electron/src/main/update-service.ts)
- [packages/ui/src/pages/home/components/dashboard.tsx](packages/ui/src/pages/home/components/dashboard.tsx)
- [packages/ui/src/pages/home/components/index.ts](packages/ui/src/pages/home/components/index.ts)
- [packages/ui/src/pages/home/components/layout.tsx](packages/ui/src/pages/home/components/layout.tsx)
- [packages/ui/src/pages/home/components/update.tsx](packages/ui/src/pages/home/components/update.tsx)
- [packages/ui/src/pages/home/shared/controls.tsx](packages/ui/src/pages/home/shared/controls.tsx)
- [packages/ui/src/pages/home/shared/provider-accounts.ts](packages/ui/src/pages/home/shared/provider-accounts.ts)
- [packages/ui/src/styles/globals.css](packages/ui/src/styles/globals.css)
- [packages/ui/test/component/layout.test.tsx](packages/ui/test/component/layout.test.tsx)
- [packages/ui/test/component/observability.test.tsx](packages/ui/test/component/observability.test.tsx)
- [packages/ui/test/component/overview-components.test.tsx](packages/ui/test/component/overview-components.test.tsx)

</details>



Claude Code Router (CCR) Desktop is a local gateway and control plane designed to orchestrate AI agent requests. Moving beyond a simple CLI, the Desktop UI provides a comprehensive observability and management suite, including a high-performance system tray, an overview dashboard with usage analytics, request logs, settings management, onboarding workflows, and extension browsing.

The UI is built using **Electron** with a **React** renderer (`packages/ui/src/pages/home/App.tsx`). It persists data via typed IPC channels to local SQLite databases for configuration, API keys, request logs, and usage statistics.

## Main Window Architecture and Layout

The Desktop UI follows a single-page application (SPA) architecture managed by the root layout components (`MainLayout`, `OnboardingLayout`) in `packages/ui/src/pages/home/components/layout.tsx`. It coordinates state between the local gateway service and the visual interface using a central sidebar navigation grouped into workspace, setup, monitor, and advanced modules [packages/ui/src/pages/home/components/layout.tsx:32-41]().

**UI View and Layout Architecture**

```mermaid
graph TB
    subgraph "Renderer Process (React)"
        MainLayout["MainLayout (layout.tsx)"]
        OnboardingLayout["OnboardingLayout (layout.tsx)"]
        
        subgraph "Views"
            DashboardView["OverviewView (dashboard.tsx)"]
            LogsView["LogsView & NetworkingView (network-logs.tsx)"]
            SettingsDialog["AppSettingsDialog (settings.tsx)"]
            UpdateDialog["UpdateDialog (update.tsx)"]
        end
        
        subgraph "Controls & Shared"
            ServiceButton["ServiceControlButton"]
            SidebarToggle["sidebarOpen state"]
        end
    end

    subgraph "Main Process (Electron)"
        MainEntry["main.ts"]
        IPCBridge["ipc.ts (IPC_CHANNELS)"]
        WindowsManager["windows.ts"]
    end

    MainLayout --> DashboardView
    MainLayout --> LogsView
    MainLayout --> SettingsDialog
    MainLayout -- "window.ccr.toggleGateway()" --> IPCBridge
    IPCBridge --> WindowsManager
```
Sources: [packages/ui/src/pages/home/components/layout.tsx:32-143](), [packages/ui/src/pages/home/components/index.ts:1-14]()

## Overview Dashboard

The Overview dashboard (`OverviewView`) is the primary landing page of the application [packages/ui/src/pages/home/components/dashboard.tsx:48-72](). It features a customizable widget grid supporting drag-and-drop rearrangement, resizable bento tiles, status strips, token activity heatmaps, usage charts, and shareable wrap/receipt cards [packages/ui/test/component/overview-components.test.tsx:14-33]().

For detailed widget configurations, metric definitions, and share card layouts, see [Overview Dashboard](#10.1).

Sources: [packages/ui/src/pages/home/components/dashboard.tsx:48-72](), [packages/ui/test/component/overview-components.test.tsx:14-33]()

## Network Logs and Networking View

The request logs and networking pages (`LogsView`, `NetworkingView`) provide deep visibility into proxy traffic, request parameters, response bodies, route hops, and latency breakdowns [packages/ui/test/component/observability.test.tsx:58-76](). Users can filter by status codes, models, and providers, or inspect detailed payload attributes.

For details on request log schemas, body worker protocols, trace graphs, and log retention, see [Network Logs View](#10.2).

Sources: [packages/ui/src/pages/home/components/network-logs.tsx](), [packages/ui/test/component/observability.test.tsx:58-76]()

## System Tray Integration

The system tray (`TrayController`) provides at-a-glance status and quick-launch capabilities without requiring the main application window to be open [packages/electron/src/main/tray-controller.ts:36-95](). It supports live token rate polling, mascot tray icon preferences (cyan, orange, violet), balance progress indicators, and popover detail panels [packages/electron/src/main/tray-controller.ts:26-95]().

**Tray Controller & IPC Synchronization**

```mermaid
graph TB
    subgraph "Electron Main Process"
        TrayCtrl["TrayController (tray-controller.ts)"]
        AppUpdate["AppUpdateService (update-service.ts)"]
        Store["SQLite Persistence"]
    end

    subgraph "Core Observability & Usage"
        TokenRate["getLiveTokenRateSnapshot()"]
        UsageStore["getTodayUsageTotals()"]
    end

    subgraph "Tray Renderer / Popover"
        TrayApp["TrayDetailApp (popover window)"]
    end

    TrayCtrl -- "Polls every 250ms" --> TokenRate
    TrayCtrl -- "Polls every 15s" --> UsageStore
    TrayCtrl -- "Renders popover" --> TrayApp
    TrayApp -- "IPC requests" --> TrayCtrl
```
Sources: [packages/electron/src/main/tray-controller.ts:36-95](), [packages/electron/src/main/update-service.ts:15-44]()

For details on tray widgets, popover architecture, and live polling, see [System Tray](#10.3).

Sources: [packages/electron/src/main/tray-controller.ts:36-95](), [packages/electron/src/main/update-service.ts:15-44]()

## Settings and Preferences

The settings subsystem manages global application behavior, appearance themes, internationalization, database paths, and update management (`AppSettingsDialog`, `UpdateDialog`) [packages/ui/src/pages/home/components/update.tsx:12-30](). Users can configure observability toggles, export backup data, manage bot gateway integrations, and customize tray layouts [packages/ui/src/styles/globals.css:100-152]().

For details on configuration options, storage locations, and preferences, see [Settings and Preferences](#10.4).

Sources: [packages/ui/src/pages/home/components/update.tsx:12-30](), [packages/ui/src/styles/globals.css:100-152]()

## Onboarding and Built-in Browser

The onboarding flow (`OnboardingView`) guides new users through initial provider configuration, gateway startup, and client verification. Additionally, the extensions page and built-in browser window handle plugin marketplaces, bundled plugin apps (such as `claude-design`), and OAuth authentication callbacks [packages/ui/src/pages/home/components/index.ts:1-14]().

For details on the new user setup wizard, update notifications, and the plugin browser, see [Onboarding and Built-in Browser](#10.5).

Sources: [packages/ui/src/pages/home/components/index.ts:1-14]()

## Child Pages

For detailed documentation on specific Desktop UI subsystems, refer to the following sub-pages:

*   [Overview Dashboard](#10.1) — OverviewView widget grid, bento tiles, heatmap, and share cards.
*   [Network Logs View](#10.2) — Log fields, filters, detail inspector, and route trace graph.
*   [System Tray](#10.3) — TrayApp/TrayDetailApp, mascots, progress icon, and live token rate polling.
*   [Settings and Preferences](#10.4) — Theme, language, observability toggles, and data export.
*   [Onboarding and Built-in Browser](#10.5) — Onboarding flow, update center, and plugin marketplace browser.

---

# Page: Overview Dashboard

# Overview Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/electron/src/main/tray-controller.ts](packages/electron/src/main/tray-controller.ts)
- [packages/ui/src/lib/usage-activity.ts](packages/ui/src/lib/usage-activity.ts)
- [packages/ui/src/pages/home/components/dashboard.tsx](packages/ui/src/pages/home/components/dashboard.tsx)
- [packages/ui/src/pages/home/shared/common.ts](packages/ui/src/pages/home/shared/common.ts)
- [packages/ui/src/pages/home/shared/controls.tsx](packages/ui/src/pages/home/shared/controls.tsx)
- [packages/ui/src/pages/tray/components/overview-panel.tsx](packages/ui/src/pages/tray/components/overview-panel.tsx)
- [packages/ui/src/styles/globals.css](packages/ui/src/styles/globals.css)
- [packages/ui/test/component/observability.test.tsx](packages/ui/test/component/observability.test.tsx)
- [packages/ui/test/component/overview-components.test.tsx](packages/ui/test/component/overview-components.test.tsx)
- [packages/ui/test/unit/tray-shared.test.ts](packages/ui/test/unit/tray-shared.test.ts)
- [packages/ui/test/unit/usage-activity.test.mjs](packages/ui/test/unit/usage-activity.test.mjs)

</details>



## Purpose and Scope

The Overview Dashboard serves as the central command center for Claude Code Router (CCR) Desktop, implemented via the `OverviewView` React component (`[packages/ui/src/pages/home/components/dashboard.tsx:48-72]()`). It provides real-time visibility into gateway health, provider account balances, token activity heatmaps, and granular usage metrics. The dashboard is built around a flexible, drag-and-drop widget grid managed through `@dnd-kit`, allowing users to customize their observability layout. Additionally, the dashboard integrates "Share Cards" (`[packages/ui/src/pages/home/components/dashboard.tsx:27]()`) to export visually styled summaries of AI usage and routing topology.

Sources: `[packages/ui/src/pages/home/components/dashboard.tsx:27-72]()`, `[packages/ui/test/component/overview-components.test.tsx:14-33]()`

---

## Dashboard Architecture and Widget Grid

The dashboard layout is driven by a normalized array of `OverviewWidgetConfig` objects (`[packages/ui/src/pages/home/components/dashboard.tsx:93]()`). State management supports editing mode, drag-and-drop reordering via `DndContext` and `SortableContext` (`[packages/ui/src/pages/home/components/dashboard.tsx:83-92]()`), and individual widget visibility toggles.

```mermaid
graph TD
  OverviewView[""OverviewView (dashboard.tsx)""]
  DndContext[""DndContext & SortableContext (dashboard.tsx)""]
  normalizeOverviewWidgets[""normalizeOverviewWidgets() (common.ts)""]
  OverviewWidgetConfig[""OverviewWidgetConfig (app.ts)""]

  OverviewView --> DndContext
  OverviewView --> normalizeOverviewWidgets
  normalizeOverviewWidgets --> OverviewWidgetConfig
  DndContext --> OverviewWidgetConfig
```
*Figure 1: Widget Grid Control Mapping bridging UI components to configuration contracts.*

Sources: `[packages/ui/src/pages/home/components/dashboard.tsx:73-133]`, `[packages/ui/src/pages/home/shared/common.ts:167-174]()`

---

## System Status Strip and Bento Tiles

The status strip and account balance widgets offer immediate system health indicators and credit metrics. The `SystemStatusWidget` inspects backend connectivity, route responsiveness, and proxy service availability.

- **System Status Strip**: Evaluates gateway liveness and reports runtime status.
- **Account Balance Bento Tiles**: Renders provider account snapshots (`ProviderAccountSnapshot`) as nested rings or progress meters (`[packages/ui/src/pages/home/components/dashboard.tsx:1145-1200]()`).
- **Unconfigured Account Handling**: When no provider accounts are configured, `OverviewView` conditionally displays a streamlined setup banner (`[packages/ui/src/pages/home/components/dashboard.tsx:96-98]()`).

Sources: `[packages/ui/src/pages/home/components/dashboard.tsx:96-100]`, `[packages/ui/test/component/overview-components.test.tsx:35-77]()`

---

## Token Activity Heatmap and Usage Charts

Token consumption is analyzed over selectable time windows (`UsageStatsRange` including `today`, `24h`, `7d`, `30d`). The activity heatmap is driven by `buildTokenActivity` (`[packages/ui/src/lib/usage-activity.ts:41-115]()`), which converts raw usage series points into a GitHub-style intensity grid (`TokenActivityCell`).

```mermaid
graph TD
  UsageStore[""UsageStore (usage-store.ts)""]
  UsageStatsSnapshot[""UsageStatsSnapshot (app.ts)""]
  buildTokenActivity[""buildTokenActivity() (usage-activity.ts)""]
  TokenActivitySummary[""TokenActivitySummary (usage-activity.ts)""]
  OverviewView[""OverviewView (dashboard.tsx)""]

  UsageStore --> UsageStatsSnapshot
  UsageStatsSnapshot --> buildTokenActivity
  buildTokenActivity --> TokenActivitySummary
  TokenActivitySummary --> OverviewView
```
*Figure 2: Token Activity Pipeline mapping aggregation logic to UI heatmap rendering.*

- **Intensity Calculation**: `tokenActivityIntensity` evaluates usage against maximum observed daily tokens to assign intensity levels `0` through `4` (`[packages/ui/src/lib/usage-activity.ts:194-203]()`).
- **Metrics and Distribution**: Composed charts render trends for `inputTokens`, `outputTokens`, and `costUsd`, supplemented by donut charts for model and provider distribution (`[packages/ui/src/pages/home/components/dashboard.tsx:18-24]()`).

Sources: `[packages/ui/src/lib/usage-activity.ts:41-115]`, `[packages/ui/src/pages/home/components/dashboard.tsx:18-24]()`

---

## Share Cards Feature

Share cards (`ShareCardWidget`, `[packages/ui/src/pages/home/components/dashboard.tsx:27]()`) allow users to export stylized summaries of their local AI gateway usage. Available card variants include:
- `share-usage-wrapped`: General AI Usage Wrapped summary (`[packages/ui/test/component/overview-components.test.tsx:27]()`).
- `share-route-map`: CCR Route Map visualizing multi-provider traffic (`[packages/ui/test/component/overview-components.test.tsx:28]()`).
- `share-model-leaderboard`: Model Leaderboard (`[packages/ui/test/component/overview-components.test.tsx:29]()`).
- `share-fuel-cockpit`: AI Fuel Cockpit highlighting quota levels (`[packages/ui/test/component/overview-components.test.tsx:30]()`).
- `share-token-calendar`: Token Calendar Poster (`[packages/ui/test/component/overview-components.test.tsx:31]()`).
- `share-spend-receipt`: Detailed Spend Receipt (`[packages/ui/test/component/overview-components.test.tsx:32]()`).

These cards render in high-resolution containers optimized for image capture via Electron IPC (`ccr.captureElementPng`).

Sources: `[packages/ui/src/pages/home/components/dashboard.tsx:27]`, `[packages/ui/test/component/overview-components.test.tsx:27-32]()`

---

## Account Monitoring and Quotas

Provider account meters (`ProviderAccountMeter`) track subscription limits, remaining balances, and reset intervals.
- **Snapshot Comparison**: `compareProviderAccountSnapshots` detects balance deltas across synchronization cycles (`[packages/ui/src/pages/home/components/dashboard.tsx:7]()`).
- **Validity and Progress**: `providerAccountMeterProgress` and `providerAccountMeterDetailValidityProgress` calculate expiration ratios for quota-based providers (`[packages/ui/src/pages/home/components/dashboard.tsx:16]()`).
- **Manual Resets**: Special support is included for manual reset meters such as Codex quota limits (`[packages/ui/src/pages/home/components/dashboard.tsx:16]()`).

Sources: `[packages/ui/src/pages/home/components/dashboard.tsx:1-24]`, `[packages/ui/test/component/overview-components.test.tsx:5-10]()`

---

# Page: Network Logs View

# Network Logs View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/observability/request-log-model.ts](packages/core/src/observability/request-log-model.ts)
- [packages/core/src/observability/request-log-store.ts](packages/core/src/observability/request-log-store.ts)
- [packages/core/test/integration/observability/request-log-store.test.mjs](packages/core/test/integration/observability/request-log-store.test.mjs)
- [packages/ui/src/pages/home/components/network-logs.tsx](packages/ui/src/pages/home/components/network-logs.tsx)
- [packages/ui/src/pages/home/shared/log-body-worker-protocol.ts](packages/ui/src/pages/home/shared/log-body-worker-protocol.ts)
- [packages/ui/src/pages/home/shared/log-body.worker.ts](packages/ui/src/pages/home/shared/log-body.worker.ts)
- [packages/ui/src/pages/home/shared/logs.ts](packages/ui/src/pages/home/shared/logs.ts)
- [packages/ui/src/pages/home/shared/usage.ts](packages/ui/src/pages/home/shared/usage.ts)
- [packages/ui/test/unit/network-format.test.ts](packages/ui/test/unit/network-format.test.ts)
- [packages/ui/test/unit/usage-format.test.ts](packages/ui/test/unit/usage-format.test.ts)

</details>



The Network Logs View provides a comprehensive observability interface for monitoring, filtering, and analyzing all traffic flowing through the Claude Code Router (CCR). It is divided into two primary sections: **Request Logs** (for LLM API traffic managed by `RequestLogStore`) and **Networking** (for proxy-captured traffic managed via `NetworkingView`).

## Request Logs Architecture and Data Persistence

The backend storage for request logs is implemented in `RequestLogStore` (`[packages/core/src/observability/request-log-store.ts]()`), utilizing a native SQLite database (`request-logs.sqlite`) along with sidecar file storage for large request and response bodies (`[packages/core/src/config/constants.ts]()`).

### Schema and Migration Management
`RequestLogStore` initializes database connections via `createBetterSqliteDatabase` (`[packages/core/src/observability/request-log-store.ts:12]()`). It manages schema upgrades through paged migrations (e.g., `gateway-final-attempt-v1`, `gateway-outcome-v1`) to handle large volumes of existing log records safely without blocking the event loop (`[packages/core/test/integration/observability/request-log-store.test.mjs:81-177]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AI Coding Agent"]
        AdminUI["Management UI Request Logs Page"]
    end

    subgraph "CodeEntitySpace"
        Gateway["GatewayService Pipeline"]
        Store["RequestLogStore [packages/core/src/observability/request-log-store.ts]"]
        Worker["RequestLogRuntime [packages/core/src/observability/request-log-runtime.ts]"]
        DB[("request-logs.sqlite [packages/core/src/config/constants.ts]")]
    end

    Agent -->|"POST /v1/messages"| Gateway
    Gateway -->|"enqueueWrite()"| Worker
    Worker -->|"record()"| Store
    Store -->|"BetterSqliteDatabase"| DB
    AdminUI -->|"list(filter)"| Store
    Store -->|"RequestLogPage"| AdminUI
```

**Sources**: [`packages/core/src/observability/request-log-store.ts:1-20`](), [`packages/core/test/integration/observability/request-log-store.test.mjs:81-177`](), [`packages/core/src/config/constants.ts:1-10`]().

### Model Resolution and Summaries
Incoming request bodies and streamed response payloads are inspected to extract active models dynamically using `requestLogRequestedModel` and `requestLogResponseModel` (`[packages/core/src/observability/request-log-model.ts:5-34]()`). For streamed SSE responses, line-by-line parsing extracts events (`message_start`, `response.created`) to populate `responseModel`, `requestedModel`, and `resolvedModel` fields (`[packages/core/test/integration/observability/request-log-store.test.mjs:18-37]()`).

**Sources**: [`packages/core/src/observability/request-log-model.ts:1-69`](), [`packages/core/test/integration/observability/request-log-store.test.mjs:18-37`]().

## Log Fields, Filtering, and Detail Inspector

Each log entry exposes structured metadata through the `RequestLogEntry` contract (`[packages/core/src/contracts/app.ts]()`).

### Key Log Fields
*   **Request & Response Models**: Extracted via `logRequestModel` and `logResponseModel` (`[packages/ui/src/pages/home/shared/logs.ts:59-69]()`).
*   **Tokens**: Detailed token usage is summarized by `formatLogTokenSummary`, tracking `inputTokens`, `outputTokens`, `cacheReadTokens`, `cacheWriteTokens`, and `reasoningTokens` (`[packages/ui/src/pages/home/shared/logs.ts:30-57]()`).
*   **Cost**: Estimated using `estimateUsageCostUsd` based on active pricing catalogs (`[packages/core/src/observability/request-log-store.ts:8-11]()`).
*   **Credentials & Retry Chain**: Tracks `credentialChain`, saturation flags, and upstream retry attempts (`[packages/ui/test/unit/usage-format.test.ts:27-52]()`).

### Filtering and Pagination
Logs are queried via `RequestLogListFilter` and returned in a paginated wrapper `RequestLogPage` (`[packages/ui/src/pages/home/shared/usage.ts:64-79]()`), supporting filtering by status (`RequestLogStatusFilter`), model name, provider, and credential ID.

**Sources**: [`packages/ui/src/pages/home/shared/logs.ts:30-74`](), [`packages/ui/src/pages/home/shared/usage.ts:64-79`](), [`packages/ui/test/unit/usage-format.test.ts:27-52`]().

## Body Worker Protocol and Performance Scaling

To prevent UI freezes when inspecting large HTTP request/response payloads exceeding hundreds of kilobytes, CCR offloads text formatting and filtering to a dedicated web worker (`[packages/ui/src/pages/home/shared/log-body.worker.ts]()`).

### Worker Communication and Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Inspects Large Log Payload"]
    end

    subgraph "CodeEntitySpace"
        UIComp["NetworkingView / Logs View [packages/ui/src/pages/home/components/network-logs.tsx]"]
        Protocol["LogBodyWorkerProtocol [packages/ui/src/pages/home/shared/log-body-worker-protocol.ts]"]
        Worker["LogBodyWorker [packages/ui/src/pages/home/shared/log-body.worker.ts]"]
        Formatter["formatLogBodyForWorker()"]
    end

    User -->|"Selects Log Entry"| UIComp
    UIComp -->|"LogBodyFormatRequest"| Protocol
    Protocol -->|"postMessage()"| Worker
    Worker -->|"formatBody()"| Formatter
    Formatter -->|"LogBodyFormatResult"| Worker
    Worker -->|"postMessage()"| UIComp
```

**Sources**: [`packages/ui/src/pages/home/shared/log-body.worker.ts:1-100`](), [`packages/ui/src/pages/home/shared/log-body-worker-protocol.ts:1-136`]().

### Large Body Handling and Memory Protection
The worker protocol defines threshold limits (`logBodyLargeTextThreshold = 256 * 1024`, `logBodyPreviewTextLimit = 160 * 1024`) (`[packages/ui/src/pages/home/shared/log-body-worker-protocol.ts:4-5]()`). When `isLargeLogBody` evaluates to true and the mode is set to `"preview"`, the worker bypasses full JSON parsing and pretty-printing on over-length text objects. Instead, it extracts head and tail snippets via `createLogBodyPreviewText`, preventing out-of-memory errors in the React renderer (`[packages/ui/src/pages/home/shared/log-body-worker-protocol.ts:65-136]`, `[packages/ui/test/unit/network-format.test.ts:54-81]()`).

**Sources**: [`packages/ui/src/pages/home/shared/log-body-worker-protocol.ts:1-136`](), [`packages/ui/test/unit/network-format.test.ts:54-81`]().

## Route Trace Graph and Tracing

CCR maintains deep execution traces through `RequestRouteTrace` and `RequestRouteTraceHop` structures (`[packages/core/src/observability/route-trace.ts]()`). 

### Route Trace Paths
Trace paths map router rule evaluations using dotted notation selectors (e.g., `request.body.model`, `request.header.content-type`, `response.body.output.0.text`, `request.routing.model`) (`[packages/ui/test/unit/network-format.test.ts:7-32]()`).

### Raw Tracing Integration
For active connections, `updateFromRawTrace` enables incremental patching of request/response bodies, stream metrics, and final status outcomes once execution concludes (`[packages/core/src/observability/request-log-store.ts:152-184]()`).

**Sources**: [`packages/ui/test/unit/network-format.test.ts:7-32`](), [`packages/core/src/observability/request-log-store.ts:152-184`]().

## Networking View and Proxy Capture

The `NetworkingView` component (`[packages/ui/src/pages/home/components/network-logs.tsx]()`) displays MITM-decrypted HTTPS traffic captured by the CCR Proxy Service.

### Interactive Components
*   **Panes & Resizing**: Features customizable list and detail pane sizing via pointer event handlers (`startListResize`, `startDetailResize`) (`[packages/ui/src/pages/home/components/network-logs.tsx:86-144]()`).
*   **Tabs**: Supports split navigation across request and response details (`NetworkRequestTab`: `body`, `header`, `query`, `raw`, `summary`; `NetworkResponseTab`: `body`, `header`, `raw`) (`[packages/ui/src/pages/home/components/network-logs.tsx:21-22]()`).
*   **Live Snapshots**: Synchronizes with `ProxyNetworkSnapshot` updates to render live exchange records matching user search queries (`[packages/ui/src/pages/home/components/network-logs.tsx:50-77]()`).

**Sources**: [`packages/ui/src/pages/home/components/network-logs.tsx:1-144`]().

---

# Page: System Tray

# System Tray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/electron/src/main/native-theme.ts](packages/electron/src/main/native-theme.ts)
- [packages/electron/src/main/tray-controller.ts](packages/electron/src/main/tray-controller.ts)
- [packages/ui/src/pages/home/components/dashboard.tsx](packages/ui/src/pages/home/components/dashboard.tsx)
- [packages/ui/src/pages/home/shared/controls.tsx](packages/ui/src/pages/home/shared/controls.tsx)
- [packages/ui/src/pages/tray/TrayApp.tsx](packages/ui/src/pages/tray/TrayApp.tsx)
- [packages/ui/src/pages/tray/TrayDetailApp.tsx](packages/ui/src/pages/tray/TrayDetailApp.tsx)
- [packages/ui/src/pages/tray/components/account-panel.tsx](packages/ui/src/pages/tray/components/account-panel.tsx)
- [packages/ui/src/pages/tray/components/source-grid.tsx](packages/ui/src/pages/tray/components/source-grid.tsx)
- [packages/ui/src/pages/tray/components/usage-detail.tsx](packages/ui/src/pages/tray/components/usage-detail.tsx)
- [packages/ui/src/pages/tray/components/widgets.tsx](packages/ui/src/pages/tray/components/widgets.tsx)
- [packages/ui/src/pages/tray/shared.tsx](packages/ui/src/pages/tray/shared.tsx)
- [packages/ui/src/styles/globals.css](packages/ui/src/styles/globals.css)
- [packages/ui/test/component/observability.test.tsx](packages/ui/test/component/observability.test.tsx)
- [packages/ui/test/component/overview-components.test.tsx](packages/ui/test/component/overview-components.test.tsx)
- [packages/ui/test/component/tray-components.test.tsx](packages/ui/test/component/tray-components.test.tsx)

</details>



The System Tray subsystem provides a persistent control plane interface inside the operating system taskbar or menu bar. Built around Electron's native `Tray` API and dedicated renderer windows (`TrayApp` and `TrayDetailApp`), it enables low-overhead monitoring of token consumption, provider account quotas, live request rates, and downstream agent activities without requiring users to open the main desktop application window.

## Tray Architecture and Data Flow

The tray architecture divides responsibilities between the Electron main process—which owns the OS tray registration, polling loops, and window lifecycle management—and the renderer process, which renders the reactive widget tree.

### Core Controller and IPC Integration
The main process coordinates tray events inside `packages/electron/src/main/tray-controller.ts`. It registers click, double-click, and right-click handlers to toggle the popover window, bring up the main application shell, or show native context menus [packages/electron/src/main/tray-controller.ts:63-74](). Usage statistics and live token rates are fetched periodically and pushed via background timers and event listeners [packages/electron/src/main/tray-controller.ts:77-94]().

### Data Flow Diagram
The following diagram illustrates how state updates flow from core data stores through the main process controller into the tray renderer windows.

```mermaid
graph TD
    subgraph "Main Process Space"
        TC["TrayController.start()"]
        US["getTodayUsageTotals()"]
        AS["getProviderAccountSnapshots()"]
        LR["getLiveTokenRateSnapshot()"]
    end

    subgraph "Renderer Process Space"
        TA["TrayApp.tsx"]
        TDA["TrayDetailApp.tsx"]
        UP["UsageOverviewPanel.tsx"]
        UDP["UsageDetailPanel.tsx"]
    end

    US -->|refreshUsageTitle| TC
    AS -->|refreshBalanceProgressTrayIcon| TC
    LR -->|onLiveTokenRateChanged| TC
    TC -->|IPC window.ccr.getUsageStats| TA
    TC -->|IPC window.ccr.getProviderAccountSnapshots| TA
    TA -->|renders widget tree| UP
    TDA -->|renders detail widgets| UDP
```
Sources: [packages/electron/src/main/tray-controller.ts:55-95](), [packages/ui/src/pages/tray/TrayApp.tsx:21-65](), [packages/ui/src/pages/tray/TrayDetailApp.tsx:22-50]()

## Widget System and Layout

The tray interface is composed of modular widgets configured via `TrayWidgetConfig` structures and rendered through specialized components [packages/ui/src/pages/tray/TrayApp.tsx:139-157](). 

### Supported Widget Types and Components
| Widget Type | Description | Renderer Component |
| :--- | :--- | :--- |
| `token-flow` | Visualizes token usage trends (Area, Bar, Sparkline variants). | `AnimatedUsageChart` [packages/ui/src/pages/tray/components/widgets.tsx:90-145]() |
| `token-mix` | Compares Input, Output, and Cache token ratios. | `TokenMixPanel` [packages/ui/src/pages/tray/components/index.ts:6]() |
| `model-share` | Displays distribution of requests across different upstream models. | `ModelShareChart` [packages/ui/src/pages/tray/components/index.ts:6]() |
| `account` | Displays provider balances, subscription quotas, and reset meters. | `AccountSummaryPanel` [packages/ui/src/pages/tray/components/account-panel.tsx:8-70]() |
| `activity` | GitHub-style contribution heatmap tracking daily token activity. | `TokenActivityPanel` [packages/ui/src/pages/tray/components/widgets.tsx:147-168]() |
| `stats` | High-level summary chips (Requests, Tokens, Latency, Success Rate). | `StatsGrid` [packages/ui/src/pages/tray/components/widgets.tsx:40-79]() |
| `rings` | Circular gauges visualizing cache ratio and success rate. | `RingMetrics` [packages/ui/src/pages/tray/components/index.ts:6]() |

### Widget Dispatch Mapping
The code entity mapping below describes how `TrayRuntimeWidget` and `UsageDetailPanel` dispatch configurations to individual React component modules.

```mermaid
graph LR
    subgraph "Tray Dispatch Layer"
        TRW["TrayRuntimeWidget"]
        UDP["UsageDetailPanel.tsx"]
    end

    subgraph "Widget Components"
        TRW -->|"type: account"| ASP["AccountSummaryPanel.tsx"]
        TRW -->|"type: token-flow"| AUC["AnimatedUsageChart.tsx"]
        TRW -->|"type: activity"| TAP["TokenActivityPanel.tsx"]
        TRW -->|"type: stats"| SG["StatsGrid.tsx"]
        TRW -->|"type: token-mix"| TMP["TokenMixPanel.tsx"]
        UDP -->|"type: header"| RS["RangeSwitch.tsx"]
    end
```
Sources: [packages/ui/src/pages/tray/TrayApp.tsx:139-157](), [packages/ui/src/pages/tray/components/usage-detail.tsx:34-84](), [packages/ui/src/pages/tray/components/widgets.tsx:1-168]()

Sources: [packages/ui/src/pages/tray/TrayApp.tsx:139-157](), [packages/ui/src/pages/tray/components/usage-detail.tsx:34-84](), [packages/ui/src/pages/tray/components/widgets.tsx:1-168]()

## Account Monitoring, Balance Progress, and Mascots

The tray integrates deeply with provider account metrics to surface real-time financial balances and quota states.

### Account Monitoring and Meters
Account meters (`ProviderAccountMeter`) track balance types such as cash, credits, vouchers, and subscriptions [packages/ui/src/pages/tray/shared.tsx:69-119](). For agents like Codex, the system handles manual reset credits, rendering expiration timelines and warning indicators when quotas approach exhaustion.

### Balance Progress Icon & Mascots
Users can customize the visual identifier of the system tray via `TrayIconPreference` [packages/electron/src/main/tray-controller.ts:49-49](). When set to `progress`, `TrayController` computes a balance progress percentage and renders a dynamic status icon [packages/electron/src/main/tray-controller.ts:160-165](). Alternatively, users can select mascot themes defined in `trayMascotIconUrls`:
- **Cyan**: `trayCyanIconUrl` [packages/ui/src/pages/tray/shared.tsx:186-186]()
- **Orange**: `trayOrangeIconUrl` [packages/ui/src/pages/tray/shared.tsx:187-187]()
- **Violet**: `trayVioletIconUrl` [packages/ui/src/pages/tray/shared.tsx:188-188]()

Sources: [packages/electron/src/main/tray-controller.ts:147-168](), [packages/ui/src/pages/tray/shared.tsx:185-189](), [packages/ui/src/pages/tray/components/account-panel.tsx:8-70]()

## Popover Layout and Live Token Rate Polling

The tray popover window is managed dynamically by `TrayController` to ensure snappy display and robust blur/focus behavior across operating systems.

### Popover Layout Mechanics
The popover window is initialized with fixed dimensions (`popoverMenuWidth = 420`, `popoverPreferredHeight = 740`) and uses platform-specific window materials [packages/electron/src/main/tray-controller.ts:13-22](). When clicked, `TrayController` calculates cursor position relative to the tray bounds, repositions the popover window, and handles focus loss suppression to prevent unintended closure.

### Live Token Rate Polling
To provide real-time feedback during active AI generation streams, `TrayController` implements a high-frequency polling loop:
- Subscribes to token rate changes via `onLiveTokenRateChanged` [packages/electron/src/main/tray-controller.ts:80-84]()
- Sets up an unreferenced interval (`liveRateRefreshTimer`) executing every `250ms` [packages/electron/src/main/tray-controller.ts:89-94]()
- Fetches the latest token rate snapshot via `getLiveTokenRateSnapshot()` and updates the OS tray title (e.g., `142 tok/s`) if `trayShowTokenRate` is enabled [packages/electron/src/main/tray-controller.ts:89-94]()

Sources: [packages/electron/src/main/tray-controller.ts:36-95](), [packages/electron/src/main/tray-controller.ts:147-168]()

---

# Page: Settings and Preferences

# Settings and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/verify-packaged-app.cjs](build/verify-packaged-app.cjs)
- [electron-builder.json](electron-builder.json)
- [packages/core/src/agents/bot-gateway/env.ts](packages/core/src/agents/bot-gateway/env.ts)
- [packages/core/src/agents/bot-gateway/qr-login-service.ts](packages/core/src/agents/bot-gateway/qr-login-service.ts)
- [packages/core/src/agents/bot-gateway/sdk-import.ts](packages/core/src/agents/bot-gateway/sdk-import.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/gateway/runtime-change.ts](packages/core/src/gateway/runtime-change.ts)
- [packages/core/test/unit/agents/bot-gateway-env.test.mjs](packages/core/test/unit/agents/bot-gateway-env.test.mjs)
- [packages/core/test/unit/config/theme-preference.test.mjs](packages/core/test/unit/config/theme-preference.test.mjs)
- [packages/electron/test/unit/native-theme.test.ts](packages/electron/test/unit/native-theme.test.ts)
- [packages/ui/src/components/ui/card.tsx](packages/ui/src/components/ui/card.tsx)
- [packages/ui/src/components/ui/select.tsx](packages/ui/src/components/ui/select.tsx)
- [packages/ui/src/pages/home/components/settings.tsx](packages/ui/src/pages/home/components/settings.tsx)
- [packages/ui/src/pages/home/shared/config.ts](packages/ui/src/pages/home/shared/config.ts)

</details>



The **Settings and Preferences** module provides a centralized interface for configuring the Claude Code Router (CCR) desktop application and headless services. It manages user interface appearance, internationalization, system-level observability toggles, ToolHub integration, bot and IM relay options, and customizable system tray layouts. All configurations are backed by the `AppConfig` contract and stored persistently via SQLite stores.

## Settings Dialog Architecture

The configuration UI is built around the `AppSettingsDialog` component [packages/ui/src/pages/home/components/settings.tsx:20-94](), which delegates functional categories to specialized page renderers (`GeneralSettingsPage`, `AppearanceSettingsPage`, `TraySettingsPage`, `ObservabilitySettingsPage`, `ToolHubSettingsPage`, and `BotSettingsPage`). 

Default values for all options are defined by `createDefaultAppConfig` [packages/core/src/config/default-config.ts:25-237](), while configuration normalization is handled by `normalizeConfig` [packages/ui/src/pages/home/shared/config.ts:14-79](). When runtime parameters change, `shouldRestartGatewayForRuntimeConfigChange` determines whether the background gateway process needs to be re-spawned [packages/core/src/gateway/runtime-change.ts:3-5]().

### Data Flow: Settings Update and Persistence

The following diagram bridges natural language configuration adjustments to the underlying code entities involved in IPC transmission and SQLite persistence.

**Settings Persistence Flow**
```mermaid
sequenceDiagram
    participant UI as "AppSettingsDialog"
    participant Bridge as "window.ccr"
    participant Main as "main-app.ts"
    participant Store as "SQLite AppConfig"

    UI->>Bridge: "saveAppConfig(nextConfig)"
    Note over Bridge: "Invokes IPC channel ccr:app:save-config"
    Bridge->>Main: "ipcMain.handle(saveConfig)"
    Main->>Main: "loadAppConfig()"
    Main->>Main: "sanitizeConfigForDisk(config)"
    Main->>Store: "saveAppConfig(config)"
    Store-->>Main: "Resolved"
    Main-->>UI: "Updated AppConfig"
```
Sources: `[packages/ui/src/pages/home/components/settings.tsx:20-94]()`, `[packages/core/src/config/default-config.ts:25-237]()`

---

## Appearance, Localization, and Theme Preferences

CCR supports dynamic runtime theme switching and multi-language preferences:
- **Theme:** Governed by `themePreference` (`light`, `dark`, or `system`), mapped natively via `nativeThemeSource` in the Electron main process [packages/electron/test/unit/native-theme.test.ts:6-11]().
- **Language:** Configured via `AppLanguagePreference` and stored both in configuration and synchronized with `localStorage` to avoid full reloads.
- **Select Controls:** Theme-aware dropdowns are implemented using the `Select` component [packages/ui/src/components/ui/select.tsx:15-38]().

Sources: `[packages/core/src/config/default-config.ts:216]`, `[packages/electron/test/unit/native-theme.test.ts:6-11]()`, `[packages/ui/src/components/ui/select.tsx:15-38]()`

---

## System Tray Layout and Widgets

The System Tray is a high-density observability panel configurable via `trayWidgets` and `trayWindowModules` in `AppConfig` [packages/core/src/config/default-config.ts:221-222]().

### Tray Entity Relationship

**Tray Widget Architecture**
```mermaid
classDiagram
    class AppConfig {
        +TrayWidgetConfig[] trayWidgets
        +string trayIcon
        +boolean trayShowTokenRate
    }
    class TrayWidgetConfig {
        +string id
        +TrayWidgetType type
        +TrayWidgetVariant variant
    }
    class TrayWidgetType {
        <<enumeration>>
        header
        stats
        account
        token-flow
        activity
        rings
    }
    AppConfig "1" *-- "n" TrayWidgetConfig : contains
    TrayWidgetConfig ..> TrayWidgetType : defines
```
Sources: `[packages/core/src/config/default-config.ts:217-222]()`, `[packages/ui/src/pages/home/components/settings.tsx:1-15]()`

---

## Observability and ToolHub Settings

Observability and MCP tooling are configured within `AppConfig.observability` and `AppConfig.toolHub` [packages/core/src/config/default-config.ts:120-126,223-234]().

- **Observability Toggles:** Controls `requestLogs` capture, body size limits (`requestLogMaxBodyBytes`), sampling rates (`requestLogSuccessSampleRate`), and `agentAnalysis` snapshots [packages/core/src/config/default-config.ts:120-126]().
- **ToolHub Configuration:** Manages `toolHub.enabled`, `toolHub.maxTools`, `toolHub.requestTimeoutMs`, and custom `mcpServers` arrays [packages/core/src/config/default-config.ts:223-234]().

Sources: `[packages/core/src/config/default-config.ts:120-126,223-234]()`

---

## Bot Gateway and IM Relay Configuration

The Bot Gateway subsystem forwards agent messages to external IM platforms (such as Slack, Discord, Feishu/Lark, and Weixin/iLink) [packages/core/src/config/default-config.ts:56-92]().

### Bot Gateway Profile Environment Mapping

The mapping of configuration drafts and saved bot configs into environment variables injected into agent runtimes is handled by `botGatewayProfileEnv` [packages/core/src/agents/bot-gateway/env.ts:10-84]() and `startBotGatewayQrLogin` [packages/core/src/agents/bot-gateway/qr-login-service.ts:49-120]().

**Bot Gateway Environment Injection**
```mermaid
sequenceDiagram
    participant Core as "botGatewayProfileEnv()"
    participant QrSvc as "startBotGatewayQrLogin()"
    participant SDK as "bot-gateway-sdk"
    participant Runner as "bot-gateway-stdio.mjs"

    Core->>SDK: "botGatewaySdkImportSpecifier()"
    QrSvc->>SDK: "createBotGatewayClient()"
    SDK->>Runner: "Spawn Stdio Process"
    Note over Runner: "Injects CCR_BOT_GATEWAY_* variables"
```
Sources: `[packages/core/src/agents/bot-gateway/env.ts:10-84]`, `[packages/core/src/agents/bot-gateway/qr-login-service.ts:49-120]`, `[packages/core/test/unit/agents/bot-gateway-env.test.mjs:6-8]`

---

## Data Management, Export, and Persistence Paths

The desktop packaging and SQLite storage engines isolate configuration data in standard user directories:
- **Electron Builder Packaging:** Configured via `electron-builder.json`, ensuring native modules like `better-sqlite3` are correctly unpacked from `app.asar` and verified by `verifyPackagedApp` [electron-builder.json:4-8](), [build/verify-packaged-app.cjs:26-56]().
- **Database Paths:** Stores general configuration, request logs, usage stats, and API keys under the local configuration directory (`CONFIGDIR`).

Sources: `[electron-builder.json:4-8]`, `[build/verify-packaged-app.cjs:26-56]`

---

# Page: Onboarding and Built-in Browser

# Onboarding and Built-in Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/toolhub.md](docs/src/content/docs/en/configuration/toolhub.md)
- [docs/src/content/docs/zh/configuration/toolhub.md](docs/src/content/docs/zh/configuration/toolhub.md)
- [extension/chrome/README.md](extension/chrome/README.md)
- [packages/core/src/platform/windows-system.ts](packages/core/src/platform/windows-system.ts)
- [packages/electron/src/main/update-service.ts](packages/electron/src/main/update-service.ts)
- [packages/ui/src/pages/browser/main.tsx](packages/ui/src/pages/browser/main.tsx)
- [packages/ui/src/pages/home/components/index.ts](packages/ui/src/pages/home/components/index.ts)
- [packages/ui/src/pages/home/components/layout.tsx](packages/ui/src/pages/home/components/layout.tsx)
- [packages/ui/src/pages/home/components/onboarding.tsx](packages/ui/src/pages/home/components/onboarding.tsx)
- [packages/ui/src/pages/home/components/update.tsx](packages/ui/src/pages/home/components/update.tsx)
- [packages/ui/src/pages/home/shared/provider-accounts.ts](packages/ui/src/pages/home/shared/provider-accounts.ts)
- [packages/ui/test/component/layout.test.tsx](packages/ui/test/component/layout.test.tsx)
- [packages/ui/test/component/onboarding.test.tsx](packages/ui/test/component/onboarding.test.tsx)

</details>



This page covers the onboarding flow for new users, online update notifications, the Extensions and plugin marketplace management page, and the built-in browser window for plugin-driven apps and agent browser automation.

---

## 1. Onboarding Flow

The onboarding process is a step-by-step wizard implemented in `OnboardingView` [packages/ui/src/pages/home/components/onboarding.tsx:40]() that transitions the application from an unconfigured state to a functional routing gateway.

### Steps and Readiness
The wizard follows a sequence determined by `onboardingStepOrder` and the `OnboardingStepId` type:
1. **Provider Configuration (`provider`)**: Configures and validates an LLM provider preset or custom endpoint. The identity, credentials, models, and real-time connectivity are checked via `isOnboardingProviderReady` [packages/ui/src/pages/home/components/onboarding.tsx:94]().
2. **Agent Profile Connection (`profile`)**: Configures an agent profile (Claude Code, Codex, etc.). Readiness is checked via `isOnboardingProfileReady` [packages/ui/src/pages/home/components/onboarding.tsx:95]().
3. **Gateway Enter (`enter`)**: Finalizes setup, verifying that the gateway service is running and routes are valid (`routeReady`) [packages/ui/src/pages/home/components/onboarding.tsx:96-97]().

```mermaid
graph TD
    Start["Launch CCR App"] --> CheckConfig["OnboardingView"]
    CheckConfig -- "Provider Incomplete" --> ProviderStep["OnboardingStepId: 'provider'"]
    ProviderStep --> AddProv["AddProviderDraft & Probing"]
    AddProv -- "Validation Passes" --> ProfileStep["OnboardingStepId: 'profile'"]
    ProfileStep --> AddProf["AddProfileDraft"]
    AddProf -- "Profile Ready" --> EnterStep["OnboardingStepId: 'enter'"]
    EnterStep -- "onComplete()" --> Dashboard["Main Workspace Overview"]
```
Sources: [packages/ui/src/pages/home/components/onboarding.tsx:1-125]()

---

## 2. Online Updates and Notifications

Online updates in packaged desktop builds are managed by `AppUpdateService` in the Electron main process [packages/electron/src/main/update-service.ts:15](), exposing status to the React UI via IPC through `UpdateDialog` [packages/ui/src/pages/home/components/update.tsx:12]() and `UpdateEntryButton` [packages/ui/src/pages/home/components/layout.tsx:183]().

### Update Lifecycle
`AppUpdateService` wraps `electron-updater` with the following lifecycle phases:
- **Startup Check**: Automatically checks for updates 12 seconds after launch when supported.
- **Checking (`checking`)**: Queries the update feed URL (defaulting to GitHub Releases or `CCR_UPDATE_FEED_URL`) [packages/electron/src/main/update-service.ts:13,180]().
- **Available (`available`)**: Emits version info, changelogs, and release notes.
- **Downloading (`downloading`)**: Tracks percentage-based progress via `ProgressInfo` events [packages/electron/src/main/update-service.ts:2,84]().
- **Downloaded (`downloaded`) / Installing (`installing`)**: Prepares installation and calls `autoUpdater.quitAndInstall()` [packages/electron/src/main/update-service.ts:168]().

```mermaid
graph TD
    Start["AppStartup / User Check"] --> Check["AppUpdateService.checkForUpdates()"]
    Check -- "Update Available" --> Available["State: available"]
    Available --> Download["AppUpdateService.downloadUpdate()"]
    Download --> Downloaded["State: downloaded"]
    Downloaded --> Install["AppUpdateService.installUpdate()"]
    Install --> QuitAndInstall["autoUpdater.quitAndInstall()"]
```
Sources: [packages/electron/src/main/update-service.ts:15-177](), [packages/ui/src/pages/home/components/update.tsx:12-50]()

---

## 3. Extensions and Plugin Marketplace

The Extensions page displays installed extensions, built-in marketplace plugins, and custom packages.

### Bundled and Marketplace Plugins
- **Claude Design (`claude-design`)**: Injects a Chrome DevTools Protocol (CDP) bridge into the Claude Desktop App to support specialized design inspection views.
- **Provider Connectors**: Custom account connectors that scrape billing meters or handle specialized authentication flows.

Sources: [packages/ui/src/pages/home/components/extensions.ts:1-20]()

---

## 4. Built-in Browser and Browser Automation

CCR features a built-in browser subsystem used for plugin applications and agent web automation via ToolHub.

### Technical Architecture
- **Process Isolation**: Built around a dedicated Electron `BrowserWindow` hosting a `WebContentsView` with a persistent session partition (`persist:ccr-built-in-browser`).
- **ToolHub Integration**: When **Built-in browser automation** is enabled in ToolHub settings, agents can open tabs, navigate URLs, read page elements, click, scroll, and type without requiring an external browser driver [docs/src/content/docs/en/configuration/toolhub.md:27-48]().
- **Automation Handoff**: If an agent encounters a login prompt, CAPTCHA, or human confirmation, CCR surfaces the built-in browser window with a toolbar notice, waiting up to 10 minutes for user intervention [docs/src/content/docs/en/configuration/toolhub.md:44-48]().

### Chrome Login Import Extension
To allow agents to reuse authenticated sessions from system Chrome, CCR provides a companion unpacked Chrome extension located at `extension/chrome` [docs/src/content/docs/en/configuration/toolhub.md:49-68]().
- **Import Flow**: 
  1. The agent requests a Chrome login import job.
  2. CCR opens a one-time confirmation page.
  3. The Chrome extension (`extension/chrome`) reads cookies and `localStorage` for explicitly targeted domains and uploads them to CCR [extension/chrome/README.md:1-24]().

```mermaid
graph TD
    Agent["Agent Tool Request"] --> CCR["CCR Gateway / BuiltInBrowserService"]
    CCR --> ConfirmPage["One-Time Confirmation Page URL"]
    ConfirmPage --> ChromeExt["extension/chrome Manifest & Popup"]
    ChromeExt -- "Read Cookies & localStorage" --> CCRSecureStore["CCR In-App Browser Partition"]
    CCRSecureStore --> ResumedTask["Agent Resumes Web Automation"]
```
Sources: [docs/src/content/docs/en/configuration/toolhub.md:27-70](), [extension/chrome/README.md:1-24]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/extensions.md](docs/src/content/docs/en/configuration/extensions.md)
- [docs/src/content/docs/zh/configuration/extensions.md](docs/src/content/docs/zh/configuration/extensions.md)
- [packages/core/src/plugins/marketplace.ts](packages/core/src/plugins/marketplace.ts)
- [packages/core/src/plugins/service.ts](packages/core/src/plugins/service.ts)

</details>



The purpose of this page is to provide a high-level overview of the Claude Code Router (CCR) Extension System. CCR supports modular extensions that customize the runtime environment, inject local HTTP routes, handle proxy capture, and extend the core gateway protocol [docs/src/content/docs/en/configuration/extensions.md:8-16](). 

As a parent page, this document outlines the core concepts of wrapper vs. core gateway plugins, the extension loading lifecycle, the bundled marketplace, and references detailed child pages for deeper technical implementation [docs/src/content/docs/en/configuration/extensions.md:8-66]().

---

## Extension Types and Architecture

CCR divides extensions into two primary execution layers based on where they run and what capabilities they access: **Wrapper Plugins** (operating in the desktop/Electron environment to provide local routing, UI apps, and proxy interception) and **Core Gateway Plugins** (injecting directly into the core gateway runtime for upstream provider management and custom routing rules) [docs/src/content/docs/en/configuration/extensions.md:8-16]().

An extension package (`plugins[]`) can expose three independent runtime surfaces (`apps`, `gateway`, and `provider`) [docs/src/content/docs/en/configuration/extensions.md:19-28](). The `GatewayPluginService` manages their lifecycle, including manifest parsing, module resolution, `setup(ctx)` invocation, and teardown cleanup [packages/core/src/plugins/service.ts:141-156]().

Title: "CCR Extension Loading and Surface Routing Architecture"
```mermaid
graph TB
    subgraph "Configuration Space"
        AppConfig["AppConfig.plugins[]"]
    end

    subgraph "Core Service Space"
        PluginService["GatewayPluginService<br/>packages/core/src/plugins/service.ts"]
        Marketplace["getPluginMarketplace<br/>packages/core/src/plugins/marketplace.ts"]
    end

    subgraph "Execution Surfaces"
        AppSurf["App Surface<br/>surfaces.apps"]
        GatewaySurf["Gateway Surface<br/>gatewayRoutes & proxyRoutes"]
        ProviderSurf["Provider Surface<br/>coreGateway.providerPlugins"]
    end

    subgraph "Runtime Plugin Module"
        SetupFn["setup(ctx) / activate(ctx)<br/>GatewayPluginContext API"]
    end

    AppConfig --> PluginService
    Marketplace --> PluginService
    PluginService --> AppSurf
    PluginService --> GatewaySurf
    PluginService --> ProviderSurf
    PluginService --> SetupFn
```

For comprehensive details on manifest discovery, module resolution, permissions (`trusted-code`), and the `setup(ctx)` context API, see [Extension Architecture](#11.1).

**Sources:**
- [docs/src/content/docs/en/configuration/extensions.md:8-28]()
- [packages/core/src/plugins/service.ts:141-156]()

---

## Bundled Plugins and Marketplace

CCR maintains a bundled marketplace and repository of official plugins. The marketplace client (`getPluginMarketplace`) fetches manifests from remote registries (or falls back to local cache) to populate the desktop UI extension picker [packages/core/src/plugins/marketplace.ts:27-51]().

Bundled plugins—located under `packages/electron/bundled-plugins`—include specialized integrations such as `claude-design` (which injects CDP routines and asset stores for Claude Desktop) and provider account connectors for balance and quota metering [docs/src/content/docs/en/configuration/extensions.md:14-15]().

Title: "Plugin Marketplace and Bundled Module Resolution"
```mermaid
graph LR
    subgraph "Marketplace and Storage"
        FetchMarket["getPluginMarketplace()<br/>packages/core/src/plugins/marketplace.ts"]
        CacheFile["marketplaceManifestCacheFile<br/>plugins.json"]
    end

    subgraph "Bundled Packages"
        BundledDir["packages/electron/bundled-plugins"]
        ClaudeDesign["claude-design"]
        AccountConnector["new-api-account"]
    end

    subgraph "Runtime Application"
        DesktopUI["Desktop UI / Settings"]
    end

    FetchMarket --> CacheFile
    CacheFile --> DesktopUI
    BundledDir --> ClaudeDesign
    BundledDir --> AccountConnector
    ClaudeDesign --> DesktopUI
    AccountConnector --> DesktopUI
```

For detailed specifications on bundled plugins, `plugin.json` formats, plugin app URLs, and account metering, see [Bundled Plugins](#11.2).

**Sources:**
- [packages/core/src/plugins/marketplace.ts:27-51]()
- [docs/src/content/docs/en/configuration/extensions.md:14-16]()

---

## Creating Custom Extensions

Developers can author custom extensions by defining a `plugin.json` manifest and an entry point module (typically `index.cjs`) [docs/src/content/docs/en/configuration/extensions.md:101-128](). The module exports a `setup(ctx)` or `activate(ctx)` function receiving the `GatewayPluginContext` [docs/src/content/docs/en/configuration/extensions.md:37-65]().

Through `ctx`, extensions can register custom gateway routes (`registerGatewayRoute`), start isolated HTTP backends (`registerHttpBackend`), configure proxy forwarding (`registerProxyRoute`), mount browser application views (`registerApp`), open SQLite stores (`openSqliteStore`), and hook into provider account meters [docs/src/content/docs/en/configuration/extensions.md:67-88]().

For a step-by-step guide on writing, registering, and debugging custom extensions, see [Creating Custom Extensions](#11.3).

**Sources:**
- [packages/core/src/plugins/service.ts:141-179]()
- [docs/src/content/docs/en/configuration/extensions.md:37-88]()

---

## Child Pages

- [Extension Architecture](#11.1) — Detailed specifications for the plugin service, manifest discovery, module resolution, `setup(ctx)` API, and config lifecycles.
- [Bundled Plugins](#11.2) — Documentation for bundled plugins in `packages/electron/bundled-plugins`, including `claude-design`, account connectors, and plugin URL routing.
- [Creating Custom Extensions](#11.3) — Developer guide covering the module shape, registration APIs (`apps`, `gatewayRoutes`, `proxyRoutes`, `coreGateway`), and troubleshooting.

---

# Page: Extension Architecture

# Extension Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/extensions.md](docs/src/content/docs/en/configuration/extensions.md)
- [docs/src/content/docs/zh/configuration/extensions.md](docs/src/content/docs/zh/configuration/extensions.md)
- [packages/core/src/plugins/marketplace.ts](packages/core/src/plugins/marketplace.ts)
- [packages/core/src/plugins/service.ts](packages/core/src/plugins/service.ts)
- [packages/core/test/unit/config/plugin-config-migration.test.mjs](packages/core/test/unit/config/plugin-config-migration.test.mjs)
- [packages/electron/bundled-plugins/claude-design/README.md](packages/electron/bundled-plugins/claude-design/README.md)
- [packages/electron/src/main/claude-design-window.ts](packages/electron/src/main/claude-design-window.ts)
- [packages/electron/src/main/deep-link.ts](packages/electron/src/main/deep-link.ts)
- [packages/electron/src/main/plugin-app-url.ts](packages/electron/src/main/plugin-app-url.ts)
- [packages/electron/src/main/windows.ts](packages/electron/src/main/windows.ts)
- [packages/electron/test/unit/claude-design-window.test.ts](packages/electron/test/unit/claude-design-window.test.ts)
- [packages/electron/test/unit/plugin-app-url.test.ts](packages/electron/test/unit/plugin-app-url.test.ts)

</details>



## Purpose and Scope

The Claude Code Router (CCR) extension system provides a modular framework for extending the desktop application's capabilities, core gateway routing, and plugin marketplace discovery. It allows for the integration of custom browser-based applications, specialized gateway routing logic, request transforms, and provider account monitoring. The system bridges the Electron main process, the local gateway server, and the React-based UI.

Sources: [packages/core/src/plugins/service.ts:158-179](), [docs/src/content/docs/en/configuration/extensions.md:1-16]()

## Extension Layers and Surfaces

CCR utilizes two distinct extension layers and three configurable runtime surfaces to manage capabilities:

1.  **Wrapper Plugins (App Layer)**: These plugins focus on the UI and integration within the Electron container or local gateway. They can register `apps` (browser-based tools), local HTTP routes, backends, and `proxyRoutes` for intercepting specific network traffic.
2.  **Core Gateway Plugins**: These integrate directly with the request routing engine via `providerPlugins`, `virtualModelProfiles`, and request transforms.

An extension package can expose three independent runtime surfaces through `surfaces`:
- `apps`: Built-in browser entries via `surfaces.apps` or `ctx.registerApp`.
- `gateway`: Gateway routes, proxy routes, HTTP backends, core gateway config, and virtual model config via `surfaces.gateway`.
- `provider`: Core provider plugins and provider account connectors via `surfaces.provider`.

Sources: [docs/src/content/docs/en/configuration/extensions.md:10-28]()

### System Entity Mapping

The following diagram maps high-level extension concepts to their corresponding code entities within the extension service and marketplace.

**Extension Entity Mapping**

```mermaid
graph TD
    subgraph "Extension Registry & Service"
        Service["GatewayPluginService<br/>packages/core/src/plugins/service.ts"]
        Marketplace["getPluginMarketplace<br/>packages/core/src/plugins/marketplace.ts"]
        Apps["apps: GatewayPluginAppConfig[]"]
        GRoutes["gatewayRoutes: GatewayPluginRouteRegistration[]"]
        PRoutes["proxyRoutes: GatewayPluginProxyRouteRegistration[]"]
        Connectors["providerAccountConnectors: GatewayPluginProviderAccountConnector[]"]
    end

    subgraph "Code Entities"
        Context["GatewayPluginContext<br/>(The ctx API)"]
        Handler["GatewayPluginRouteHandler<br/>(HTTP logic)"]
        Registration["GatewayPluginRegistration<br/>(Returned by setup)"]
    end

    Service --> Apps
    Service --> GRoutes
    Service --> PRoutes
    Service --> Connectors
    Marketplace --> Service
    
    Context -->|"registers via"| Service
    Registration -->|"defines"| Apps
    Registration -->|"defines"| GRoutes
    Handler -->|"implements"| GRoutes
```

Sources: [packages/core/src/plugins/service.ts:40-83](), [packages/core/src/plugins/service.ts:141-156](), [packages/core/src/plugins/marketplace.ts:27-51]()

## Plugin Loading and Module Resolution

Plugins are loaded during gateway startup by reading the `plugins` array in `AppConfig` and processing each enabled extension:

1.  **Surface Application**: Config is applied per enabled surface (`apps`, `proxy.routes`, `coreGateway.virtualModelProfiles`, `coreGateway.config`, and `coreGateway.providerPlugins`).
2.  **Module Resolution**: When JavaScript registration is required, `module` resolves to a local JavaScript file path (absolute, `~/`, or relative to the CCR config directory).
3.  **Permissions**: Any extension loading JavaScript via `module` must explicitly declare the `trusted-code` permission to establish the trust boundary.
4.  **Export Shapes**: A module can export a function or an object containing `setup(ctx)` or `activate(ctx)`, optionally returning cleanup handlers (`stop` or `onStop`).

Sources: [docs/src/content/docs/en/configuration/extensions.md:29-66]()

## The `ctx` API Reference

When a plugin's `setup(ctx)` function is called, it receives a `GatewayPluginContext` object providing the primary interface to CCR:

| Field or Method | Description |
| :--- | :--- |
| `ctx.pluginId` | Current plugin ID. |
| `ctx.pluginConfig` | Custom value from `plugins[].config`. |
| `ctx.config` | Current CCR `AppConfig` snapshot. |
| `ctx.logger` | Namespaced logger (`debug`, `info`, `warn`, `error`) prefixed with `[plugin:<id>]`. |
| `ctx.paths.configDir` | CCR config directory. |
| `ctx.paths.dataDir` | CCR data directory. |
| `ctx.paths.pluginDataDir` | Private data directory for this plugin. |
| `ctx.registerGatewayRoute(route)` | Register a local HTTP route on the CCR gateway. |
| `ctx.registerHttpBackend(backend)` | Start a local HTTP backend and return `{ url, host, port }`. |
| `ctx.registerProxyRoute(route)` | Route proxy-captured traffic to a plugin backend or upstream. |
| `ctx.registerApp(app)` | Add an entry to the built-in browser app list. |
| `ctx.openSqliteStore(options)` | Open a SQLite store under the plugin data directory. |
| `ctx.registerProviderAccountConnector(connector)` | Register a provider balance or quota connector. |
| `ctx.registerCoreGatewayProviderPlugin(plugin)` | Inject a provider plugin into the core gateway. |
| `ctx.registerCoreGatewayVirtualModelProfile(profile)` | Inject a virtual model profile into the core gateway. |

Sources: [packages/core/src/plugins/service.ts:158-179](), [docs/src/content/docs/en/configuration/extensions.md:67-88]()

## Lifecycle Management and Cleanup

Plugins follow a strict lifecycle managed by `GatewayPluginService`.

**Plugin Lifecycle Flow**

```mermaid
sequenceDiagram
    participant Main as GatewayPluginService
    participant Plugin as Plugin Module
    participant Backend as BackendService

    Main->>Plugin: setup(ctx)
    activate Plugin
    Plugin->>Main: registerGatewayRoute()
    Plugin->>Main: registerHttpBackend()
    Main->>Backend: registerHttpBackend(ownerId)
    Plugin-->>Main: return { stop, onStop }
    deactivate Plugin

    Note over Main, Plugin: Plugin Running & Handling Requests...

    Main->>Plugin: stop() / onStop() (Reverse Order)
    Main->>Backend: stopOwner(pluginId)
```

Sources: [docs/src/content/docs/en/configuration/extensions.md:37-38](), [packages/core/src/plugins/service.ts:133-156]()

### Stop and `onStop`
When shutting down or reloading, CCR runs `stop` and `onStop` hooks in reverse order of registration. It then automatically closes any HTTP backends and SQLite stores associated with that extension via `backendService.stopOwner`.

Sources: [docs/src/content/docs/en/configuration/extensions.md:37-38]()

## Marketplace and Manifest Discovery

The bundled marketplace system (`getPluginMarketplace` in `packages/core/src/plugins/marketplace.ts`) fetches and caches remote manifests from `CCR_PLUGIN_MARKETPLACE_URL` or a default GitHub raw endpoint [packages/core/src/plugins/marketplace.ts:14-27]().

**Marketplace Discovery Flow**

```mermaid
sequenceDiagram
    participant UI as Desktop UI / Client
    participant MP as getPluginMarketplace()
    participant Cache as marketplaceCache
    participant Remote as Remote Manifest URL

    UI->>MP: Request marketplace entries
    MP->>Cache: Check TTL & URL validity
    alt Cache valid
        Cache-->>MP: Return cloned entries
    else Cache expired or empty
        MP->>Remote: fetchText(url) via system proxy
        Remote-->>MP: Raw JSON manifest
        MP->>MP: normalizeMarketplaceManifest() & cache locally
        MP-->>UI: Return normalized entries
    end
```

Sources: [packages/core/src/plugins/marketplace.ts:27-67]()

## Data Flow: Proxy, Gateway Routes, and Transforms

Extensions interact with runtime traffic through three primary mechanisms:

1.  **Gateway Routes**: Registered via `ctx.registerGatewayRoute`. Handlers default to `auth: "gateway"` requiring `Authorization: Bearer <key>` or `x-api-key: <key>`, or `auth: "none"` for public status pages. They receive a context with `readBody`, `readJson`, and `sendJson` helpers [docs/src/content/docs/en/configuration/extensions.md:91-100]().
2.  **Proxy Routes**: Used with CCR's MITM proxy to capture specific `host` and `paths` and forward them to a plugin's `upstream` backend [docs/src/content/docs/en/configuration/extensions.md:166-173]().
3.  **Gateway Request Transforms**: Handlers registered to intercept and modify request bodies, headers, and routed models dynamically in the pipeline.

Sources: [docs/src/content/docs/en/configuration/extensions.md:130-176](), [packages/core/src/plugins/service.ts:40-123]()

---

# Page: Bundled Plugins

# Bundled Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/providers/account-webcontent.ts](packages/core/src/providers/account-webcontent.ts)
- [packages/electron/bundled-plugins/claude-design/index.cjs](packages/electron/bundled-plugins/claude-design/index.cjs)
- [packages/electron/bundled-plugins/new-api-account/README.md](packages/electron/bundled-plugins/new-api-account/README.md)
- [packages/electron/bundled-plugins/new-api-account/index.cjs](packages/electron/bundled-plugins/new-api-account/index.cjs)
- [packages/electron/bundled-plugins/new-api-account/plugin.json](packages/electron/bundled-plugins/new-api-account/plugin.json)
- [packages/electron/src/main/provider-account-webcontent.ts](packages/electron/src/main/provider-account-webcontent.ts)
- [packages/electron/test/unit/claude-design-chat.test.ts](packages/electron/test/unit/claude-design-chat.test.ts)
- [packages/electron/test/unit/claude-design-plugin-assets.test.ts](packages/electron/test/unit/claude-design-plugin-assets.test.ts)
- [packages/electron/test/unit/new-api-account-plugin.test.mjs](packages/electron/test/unit/new-api-account-plugin.test.mjs)

</details>



This page covers the bundled plugins packaged in `packages/electron/bundled-plugins` for Claude Code Router (CCR). Specifically, it details the `claude-design` plugin (which handles CDP injection, asset stores, and the local Omelette RPC service) and the `new-api-account` connector plugin (which handles subscription quota fetching via the CCR built-in browser session). It also documents the `plugin.json` format, plugin permissions, and plugin app URLs.

---

## 1. Purpose and Scope

CCR bundles pre-compiled and pre-configured plugins to extend the Electron shell and core gateway without requiring manual marketplace downloads. These bundled plugins reside in `packages/electron/bundled-plugins/` and are automatically registered by the main process or extension loader.

- **`claude-design`**: Integrates Claude Desktop App "Design" and "Ship" features locally, routing requests, injecting preview scripts, and providing an asset store/RPC mock server [packages/electron/bundled-plugins/claude-design/index.cjs:1-125]().
- **`new-api-account`**: Registers a provider account connector (`subscription-self`) that executes authenticated refresh and subscription quota calls through CCR's isolated built-in browser session [packages/electron/bundled-plugins/new-api-account/index.cjs:1-20]().

Sources: [packages/electron/bundled-plugins/claude-design/index.cjs:1-125](), [packages/electron/bundled-plugins/new-api-account/index.cjs:1-20]()

---

## 2. Claude Design Plugin (`claude-design`)

The `claude-design` plugin routes Claude Desktop App design and ship features through local HTTP routes and RPC mock handlers. It intercepts requests targeting `/design`, `/v1/design`, and Omelette RPC paths, serving local assets and emulating project presence, billing, and chat sessions.

### Key Capabilities & Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Claude Desktop App Design UI"]
        B["Local Asset Cache"]
        C["Omelette RPC Service"]
    end

    subgraph "Code Entity Space"
        D["CLAUDE_APP_DESIGN_SHELL_PATH"]
        E["discoverLocalDesignIndexAssets()"]
        F["OMELETTE_RPC_PATH_PREFIX"]
        G["routeMockRequest()"]
    end

    A --- D
    B --- E
    C --- F
    F --- G
    
    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
```

**Claude Design Architecture Bridge**  
Sources: [packages/electron/bundled-plugins/claude-design/index.cjs:44-96]()

### Implementation Details

- **Asset Discovery**: The plugin scans public, design, and asset roots (`discoverLocalDesignIndexAssets`) to locate bundled `ion-dist` or local frontend static route paths (`CLAUDE_SHIP_FRONTEND_STATIC_ROUTE_PATHS`) [packages/electron/bundled-plugins/claude-design/index.cjs:72-93]().
- **Omelette Service Routing**: RPC endpoints under `OMELETTE_RPC_PATH_PREFIX` (e.g., `GetProjectPresence`, `GetPrepaidBalance`, `GoogleGetStatus`, `GetParkedMessage`) are mocked via `routeMockRequest()` to return JSON or Connect protocol buffers [packages/electron/bundled-plugins/claude-design/index.cjs:94-96]().
- **Chat & Tool Formatting**: Integrates with CCR's gateway to handle prompt instructions, tool definitions (such as `questions_v2`), and stream processing for design-related interactions [packages/electron/test/unit/claude-design-chat.test.ts:15-107]().

Sources: [packages/electron/bundled-plugins/claude-design/index.cjs:44-96](), [packages/electron/test/unit/claude-design-chat.test.ts:15-107]()

---

## 3. New API Account Connector (`new-api-account`)

The `new-api-account` plugin registers a provider account connector for New API user subscription quota, leveraging CCR's built-in browser session to preserve authentication cookies [packages/electron/bundled-plugins/new-api-account/README.md:1-10]().

### Plugin Manifest (`plugin.json`)

The plugin configuration declares its capabilities, surface availability, and permissions:

```json
{
  "id": "new-api-account",
  "name": "New API Account",
  "description": "Reads New API subscription quota through the CCR built-in browser session.",
  "module": "index.cjs",
  "surfaces": {
    "apps": false,
    "gateway": false,
    "provider": true
  },
  "permissions": [
    "trusted-code",
    "provider-account-connectors"
  ]
}
```

Sources: [packages/electron/bundled-plugins/new-api-account/plugin.json:1-15]()

### Account Resolution Flow

```mermaid
sequenceDiagram
    participant CCRUI as "CCR Desktop UI"
    participant Connector as "new-api-account (subscription-self)"
    participant BrowserWorker as "Built-in Browser Session"
    participant NewAPI as "New API Upstream Server"

    CCRUI->>Connector: resolve(request)
    Connector->>BrowserWorker: fetchProviderAccountJson(refreshEndpoint, credentials: include)
    BrowserWorker->>NewAPI: POST /api/user/auth/refresh (with cookies)
    NewAPI-->>BrowserWorker: 200 OK (access_token)
    BrowserWorker-->>Connector: Return refresh payload
    Connector->>BrowserWorker: fetchProviderAccountJson(subscriptionEndpoint, Bearer token)
    BrowserWorker->>NewAPI: GET /api/subscription/self
    NewAPI-->>BrowserWorker: 200 OK (quota, plan_name, expired_at)
    BrowserWorker-->>Connector: Return subscription payload
    Connector-->>CCRUI: Return formatted meters & status
```

**New API Account Connector Execution**  
Sources: [packages/electron/bundled-plugins/new-api-account/index.cjs:22-70]()

---

## 4. Browser Session WebContent Integration

To enable connectors like `new-api-account` to execute authenticated requests against upstream provider dashboards using cookies, CCR uses an Electron `BrowserWindow` and `WebContentsView` backed by a persistent partition (`persist:ccr-built-in-browser`) [packages/electron/src/main/provider-account-webcontent.ts:46-89]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Account Meter Resolution"]
        B["Persistent Browser Partition"]
        C["Isolated Fetch Script"]
    end

    subgraph "Code Entity Space"
        D["fetchProviderAccountWebContentJson()"]
        E["registerProviderAccountWebContentFetchHandler()"]
        F["browserPartition = persist:ccr-built-in-browser"]
        G["webContents.executeJavaScript()"]
    end

    A --- D
    D --- E
    E --- F
    G --- C
    
    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
```

**Browser WebContent Execution Bridge**  
Sources: [packages/electron/src/main/provider-account-webcontent.ts:46-89](), [packages/core/src/providers/account-webcontent.ts:33-47]()

- **`fetchProviderAccountWebContentJson`**: Core validation wrapper that ensures browser session account requests are executed safely within CCR Desktop [packages/core/src/providers/account-webcontent.ts:33-47]().
- **`registerProviderAccountWebContentFetchHandler`**: Registers the Electron-specific fetch implementation using hidden `BrowserWindow` and `WebContentsView` instances to run `fetch` inside the target origin with stored session cookies [packages/electron/src/main/provider-account-webcontent.ts:58-114]().

Sources: [packages/electron/src/main/provider-account-webcontent.ts:46-114](), [packages/core/src/providers/account-webcontent.ts:33-47]()

---

# Page: Creating Custom Extensions

# Creating Custom Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/extensions.md](docs/src/content/docs/en/configuration/extensions.md)
- [docs/src/content/docs/zh/configuration/extensions.md](docs/src/content/docs/zh/configuration/extensions.md)
- [packages/core/src/plugins/marketplace.ts](packages/core/src/plugins/marketplace.ts)
- [packages/core/src/plugins/service.ts](packages/core/src/plugins/service.ts)
- [packages/ui/src/pages/home/components/api-keys.tsx](packages/ui/src/pages/home/components/api-keys.tsx)
- [packages/ui/src/pages/home/components/extensions.tsx](packages/ui/src/pages/home/components/extensions.tsx)
- [packages/ui/src/pages/home/components/routing.tsx](packages/ui/src/pages/home/components/routing.tsx)
- [packages/ui/src/pages/home/components/virtual-models.tsx](packages/ui/src/pages/home/components/virtual-models.tsx)
- [packages/ui/src/pages/home/shared/extensions.ts](packages/ui/src/pages/home/shared/extensions.ts)

</details>



Claude Code Router (CCR) provides a robust extension system that allows developers to extend the desktop application and the core gateway. Extensions can range from simple UI additions to complex request interceptors, custom MCP tools, and proxy-level modifications.

---

## Extension Architecture

The extension system operates across the Electron main process and the Gateway service. Extensions are loaded as modules that interact with a provided context API via the `GatewayPluginService`.

### Extension Lifecycle and Module Shape

A CCR extension is typically a JavaScript/CommonJS module (e.g., `.cjs`) that exports a `setup` function or an object containing `setup(ctx)` or `activate(ctx)` [packages/core/src/plugins/service.ts:141-156]().

```mermaid
sequenceDiagram
    participant Main as "GatewayPluginService"
    participant Ext as "Custom Extension"
    participant Route as "GatewayRoute"
    participant DB as "SqliteStore"

    Main->>Ext: "require(modulePath)"
    Main->>Ext: "setup(GatewayPluginContext)"
    Ext->>Main: "registerGatewayRoute(config)"
    Ext->>Main: "openSqliteStore(options)"
    Main->>DB: "create / open DB"
    Main->>Route: "Mount path on HTTP server"
    Note over Ext: "Extension is active"
    Main->>Ext: "stop() / onStop()"
    Main->>DB: "close()"
```

**Extension Registration Flow**
Sources: [packages/core/src/plugins/service.ts:141-156](), [packages/core/src/plugins/service.ts:158-179](), [docs/src/content/docs/en/configuration/extensions.md:21-38]()

### The Extension Context API

The `setup(ctx)` function receives a `GatewayPluginContext` object containing:
- `pluginId`: The unique ID assigned in the configuration [packages/core/src/plugins/service.ts:167-167]().
- `pluginConfig`: Custom value from `plugins[].config` [packages/core/src/plugins/service.ts:166-166]().
- `config`: Current CCR `AppConfig` snapshot [packages/core/src/plugins/service.ts:159-159]().
- `logger`: A scoped logger for the extension (`debug/info/warn/error`) [packages/core/src/plugins/service.ts:33-38](), [packages/core/src/plugins/service.ts:160-160]().
- `paths`: Access to `configDir`, `dataDir`, and a private `pluginDataDir` [packages/core/src/plugins/service.ts:161-165]().
- `openSqliteStore`: Opens a SQLite store under the plugin's private data directory [packages/core/src/plugins/service.ts:169-169]().

---

## Registration APIs

Extensions can register various components by calling methods on `ctx` or by returning a `GatewayPluginRegistration` object [packages/core/src/plugins/service.ts:141-156](), [packages/core/src/plugins/service.ts:158-179]().

### 1. Gateway Routes (`registerGatewayRoute`)
Allows extensions to add new endpoints to the CCR gateway. 
- **Auth**: Defaults to `"gateway"`, requiring a valid CCR API Key. Can be set to `"none"` [packages/core/src/plugins/service.ts:47-47](), [docs/src/content/docs/en/configuration/extensions.md:99-100]().
- **Helpers**: Handlers receive `readBody`, `readJson`, and `sendJson` to simplify HTTP processing [packages/core/src/plugins/service.ts:185-188]().

### 2. Proxy Routes (`registerProxyRoute`)
Routes proxy-captured traffic to a plugin backend or another upstream [packages/core/src/plugins/service.ts:56-58](), [packages/core/src/plugins/service.ts:178-178]().
- **Match Logic**: Matches based on configuration rules.
- **Transformation**: Supports path rewrites and upstream forwarding.

### 3. Built-in Browser Apps (`registerApp`)
Extensions can provide "Apps" that appear in the CCR Desktop UI [packages/core/src/plugins/service.ts:142-142](), [packages/core/src/plugins/service.ts:173-173]().
- **Properties**: Includes `id`, `name`, `url`, and optional `icon` / `description`.

### 4. Provider Account Connectors (`registerProviderAccountConnector`)
Enables extensions to fetch balance or quota information for specific providers [packages/core/src/plugins/service.ts:79-83](), [packages/core/src/plugins/service.ts:152-152](), [packages/core/src/plugins/service.ts:177-177]().
- **Resolve**: A function that returns `ProviderAccountMeter[]` or a `ProviderAccountSnapshot`.

### 5. Core Gateway & Virtual Model Profiles (`coreGateway`, `virtualModelProfiles`)
Extensions can inject provider plugins and virtual model profiles into the core gateway runtime [packages/core/src/plugins/service.ts:143-148](), [packages/core/src/plugins/service.ts:155-155](), [packages/core/src/plugins/service.ts:170-172]().

---

## Implementation and Data Flow

Extensions bridge the gap between local system resources (like SQLite) and the network gateway.

```mermaid
graph TD
    subgraph "GatewayPluginContext"
        A["ctx.registerGatewayRoute"] -- "Mounts" --> B["HTTP Gateway /v1/..."]
        C["ctx.openSqliteStore"] -- "Manages" --> D["plugin-data/*.sqlite"]
        E["ctx.registerProxyRoute"] -- "Intercepts" --> F["Proxy Service"]
    end

    subgraph "Execution Space"
        G["Incoming Request"] -- "Match" --> B
        B -- "Handler" --> H["Plugin Logic"]
        H -- "Read/Write" --> D
        F -- "Forward" --> H
    end
```

**Plugin Data and Route Flow**
Sources: [packages/core/src/plugins/service.ts:158-179](), [docs/src/content/docs/en/configuration/extensions.md:132-177]()

### Example: Hello Extension
A minimal extension registering a status route, an echo backend, and a proxy rule:

```javascript
"use strict";

module.exports = {
  async setup(ctx) {
    ctx.registerGatewayRoute({
      auth: "none",
      id: "hello-status",
      method: "GET",
      path: "/plugins/hello",
      handler(_request, response, helpers) {
        helpers.sendJson(response, 200, {
          ok: true,
          plugin: ctx.pluginId,
          message: ctx.pluginConfig?.message || "hello from CCR"
        });
      }
    });

    const backend = await ctx.registerHttpBackend({
      id: "hello-echo",
      async handler(request, response, helpers) {
        const body = request.method === "POST"
          ? (await helpers.readBody(request)).toString("utf8")
          : "";

        helpers.sendJson(response, 200, {
          method: request.method,
          path: request.url,
          body
        });
      }
    });

    ctx.registerProxyRoute({
      host: "api.example.local",
      id: "hello-example-api",
      paths: ["/v1"],
      preserveHost: true,
      upstream: backend.url
    });
  }
};
```
Sources: [docs/src/content/docs/en/configuration/extensions.md:132-177]()

---

## Debugging and Discovery

### Plugin Discovery
CCR discovers extensions by checking package manifests and directories:
1. `plugin.json` or `ccr-plugin.json` [docs/src/content/docs/zh/configuration/extensions.md:218-221]()
2. `.ccr-plugin/plugin.json` or `.codex-plugin/plugin.json` [docs/src/content/docs/zh/configuration/extensions.md:220-221]()
3. `package.json` (checking `main`, `ccr.module`, or `ccrPlugin.module`) [docs/src/content/docs/zh/configuration/extensions.md:222-222]()

Sources: [docs/src/content/docs/zh/configuration/extensions.md:216-222]()

### Debugging Tips
- **Syntax Check**: Use `node --check <file>` for CommonJS modules.
- **Logs**: Plugin logs are prefixed with `[plugin:<id>]` and use standard `debug`, `info`, `warn`, and `error` levels [packages/core/src/plugins/service.ts:33-38]().
- **Rollback**: If a plugin fails during initialization or throws an exception, CCR catches the error, logs a warning, and rolls back registrations made by that specific plugin.

---
**Sources:**
- [packages/core/src/plugins/service.ts:1-189]()
- [docs/src/content/docs/en/configuration/extensions.md:1-152]()
- [docs/src/content/docs/zh/configuration/extensions.md:1-223]()
- [packages/ui/src/pages/home/shared/extensions.ts:1-40]()

---

# Page: Observability and Usage

# Observability and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/models/pricing-service.ts](packages/core/src/models/pricing-service.ts)
- [packages/core/src/observability/request-log-model.ts](packages/core/src/observability/request-log-model.ts)
- [packages/core/src/observability/request-log-store.ts](packages/core/src/observability/request-log-store.ts)
- [packages/core/src/usage/model-attribution.ts](packages/core/src/usage/model-attribution.ts)
- [packages/core/src/usage/store.ts](packages/core/src/usage/store.ts)
- [packages/core/test/integration/observability/request-log-store.test.mjs](packages/core/test/integration/observability/request-log-store.test.mjs)
- [packages/core/test/integration/usage/usage-store.test.mjs](packages/core/test/integration/usage/usage-store.test.mjs)
- [packages/core/test/unit/models/pricing-service.test.mjs](packages/core/test/unit/models/pricing-service.test.mjs)
- [packages/ui/src/pages/home/components/network-logs.tsx](packages/ui/src/pages/home/components/network-logs.tsx)
- [packages/ui/src/pages/home/shared/logs.ts](packages/ui/src/pages/home/shared/logs.ts)
- [packages/ui/src/pages/home/shared/usage.ts](packages/ui/src/pages/home/shared/usage.ts)
- [packages/ui/test/unit/usage-format.test.ts](packages/ui/test/unit/usage-format.test.ts)

</details>



The Claude Code Router (CCR) provides a comprehensive observability suite designed to monitor request lifecycles, track AI agent behavior, and manage token consumption. By leveraging local SQLite databases managed via `RequestLogStore` [packages/core/src/observability/request-log-store.ts]() and `UsageStore` [packages/core/src/usage/store.ts](), CCR ensures that all logs and statistics remain private and accessible for real-time analysis through the Desktop UI and management endpoints.

This is a parent page providing a high-level overview of the observability subsystems. For detailed technical documentation, please refer to the child pages:

*   [Request Logs](#12.1) — RequestLogStore internals: schema, batched writes, sidecar body storage, filters/pagination, route hops and retention; request-log runtime and worker.
*   [Agent Observability and Analysis](#12.2) — Agent analysis snapshots: session grouping, tool calls and traces, trace payload extraction, concurrency time-series and the observability panel.
*   [Usage Statistics and Pricing](#12.3) — UsageStore aggregation, model attribution, pricing service and cost estimation, usage normalization, billing sync and how snapshots feed dashboard/tray.
*   [Raw Tracing](#12.4) — Wire raw tracing: spool directory, raw-trace-sync endpoint and synchronizer, updateFromRawTrace body capture policies and fallback attempt matching.

---

## System Architecture

Observability in CCR bridges runtime gateway traffic with dedicated SQLite persistence layers. The `GatewayService` intercepts and processes proxy and routing calls, emitting request metrics and usage records to `RequestLogStore` and `UsageStore` respectively.

### Architecture Data Flow

```mermaid
graph TB
    subgraph "Gateway Service"
        GW["GatewayService"]
    end
    
    subgraph "Storage Layer [packages/core/src/observability]"
        RLS["RequestLogStore (request-logs.sqlite)"]
        US["UsageStore (usage.sqlite)"]
        MPS["pricing-service.ts"]
    end
    
    subgraph "Presentation Layer [packages/ui/src/pages/home]"
        Logs["NetworkingView (network-logs.tsx)"]
        Dash["Overview Dashboard"]
    end

    GW -->|records transactions| RLS
    GW -->|emits usage events| US
    US -.->|estimates cost| MPS
    RLS -->|queries paginated logs| Logs
    US -->|aggregates stats| Dash
```

**Sources:** [packages/core/src/observability/request-log-store.ts:1-20](), [packages/core/src/usage/store.ts:1-15](), [packages/ui/src/pages/home/components/network-logs.tsx:50-62]()

---

## Core Data Entities

The observability system maps high-level agent sessions and network traffic to specific SQLite entities and TypeScript classes. 

### Code Entity Mapping

```mermaid
classDiagram
    class RequestLogStore {
        +record(input: RequestLogRecordInput)
        +updateFromRawTrace(input: RequestLogRawTraceUpdateInput)
        +list(filter: RequestLogListFilter)
    }

    class UsageStore {
        +record(event: UsageEventInput)
        +getStats(range: UsageStatsRange)
    }

    class PricingService {
        +estimateUsageCostUsd(input: UsageCostInput)
        +providerModelPricingForUsage(config, provider, model)
    }

    class ModelAttribution {
        +resolveUsageModelAttribution(config, value, options)
    }

    RequestLogStore ..> PricingService : calculates cost
    UsageStore ..> PricingService : delegates estimation
    UsageStore ..> ModelAttribution : attributes logical models
```

**Sources:** [packages/core/src/observability/request-log-store.ts:117-150](), [packages/core/src/usage/store.ts:39-56](), [packages/core/src/models/pricing-service.ts:7-24](), [packages/core/src/usage/model-attribution.ts:4-8]()

---

## Feature Overview

### Request Logs
The `RequestLogStore` records granular request and response metadata, headers, status codes, and route traces. Sensitive headers like `authorization` are filtered, and bodies can be stored via sidecar references or truncated to prevent excessive resource utilization. For details, see [Request Logs](#12.1).

### Agent Observability and Analysis
CCR groups requests into session identifiers, parsing tool calls and execution steps from agent runtimes. This data powers concurrency time-series graphs and agent-specific analysis panels in the UI. For details, see [Agent Observability and Analysis](#12.2).

### Usage Statistics and Pricing
The `UsageStore` aggregates token consumption counts (input, output, cache read/write) over sliding ranges (`today`, `24h`, `7d`, `30d`). The pricing service (`pricing-service.ts`) matches models against known providers and custom configurations to compute accurate USD cost estimates. For details, see [Usage Statistics and Pricing](#12.3).

### Raw Tracing
For advanced debugging, raw wire tracing spools payloads to a dedicated directory (`REQUEST_LOG_BODIES_DIR`) and synchronizes them via `updateFromRawTrace` handlers, ensuring complete visibility even under failure conditions and fallback retries. For details, see [Raw Tracing](#12.4).

**Sources:** [packages/core/src/observability/request-log-store.ts:1-25](), [packages/core/src/usage/store.ts:1-24](), [packages/core/src/models/pricing-service.ts:1-20]()

---

# Page: Request Logs

# Request Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/observability/raw-trace-sync.ts](packages/core/src/observability/raw-trace-sync.ts)
- [packages/core/src/observability/request-log-model.ts](packages/core/src/observability/request-log-model.ts)
- [packages/core/src/observability/request-log-runtime.ts](packages/core/src/observability/request-log-runtime.ts)
- [packages/core/src/observability/request-log-store.ts](packages/core/src/observability/request-log-store.ts)
- [packages/core/src/observability/request-log-worker.ts](packages/core/src/observability/request-log-worker.ts)
- [packages/core/test/integration/observability/request-log-pricing-transaction.test.mjs](packages/core/test/integration/observability/request-log-pricing-transaction.test.mjs)
- [packages/core/test/integration/observability/request-log-runtime.test.mjs](packages/core/test/integration/observability/request-log-runtime.test.mjs)
- [packages/core/test/integration/observability/request-log-store.test.mjs](packages/core/test/integration/observability/request-log-store.test.mjs)
- [packages/core/test/unit/observability/raw-trace-sync.test.mjs](packages/core/test/unit/observability/raw-trace-sync.test.mjs)
- [packages/ui/src/pages/home/components/network-logs.tsx](packages/ui/src/pages/home/components/network-logs.tsx)
- [packages/ui/src/pages/home/shared/logs.ts](packages/ui/src/pages/home/shared/logs.ts)
- [packages/ui/src/pages/home/shared/usage.ts](packages/ui/src/pages/home/shared/usage.ts)
- [packages/ui/test/unit/usage-format.test.ts](packages/ui/test/unit/usage-format.test.ts)

</details>



The Request Logs system provides comprehensive observability for every request flowing through the Claude Code Router (CCR) gateway. It persists detailed metadata, including routing decisions, token usage, costs, and full request/response bodies, into a local SQLite database using a multi-threaded runtime and worker model.

## Purpose and Scope

The request logging subsystem spans `RequestLogStore`, `RequestLogRuntime`, and background worker threads. It serves several critical functions:
- **Asynchronous Telemetry Ingestion**: Queueing and batching request records via Node.js worker threads to prevent gateway latency penalties [packages/core/src/observability/request-log-runtime.ts:132-166]().
- **Persistence**: Recording request metadata, headers, routing paths, and model-specific data into SQLite [packages/core/src/observability/request-log-store.ts:1-150]().
- **Sidecar Body Storage**: Offloading large request and response bodies to sidecar storage files or separate directory refs to keep database row overhead low [packages/core/src/observability/request-log-store.ts:5-19]().
- **Cost Analysis**: Estimating the USD cost of requests based on normalized token counts and cached or runtime-loaded provider pricing catalogs [packages/core/src/observability/request-log-store.ts:8-11]().
- **Route Hops & Tracing**: Tracking multi-attempt fallback chains, routing hops, and subagent traces [packages/core/src/observability/request-log-store.ts:64-66]().
- **Search & Retrieval**: Providing filtered pagination through `list()` and detail fetching for the desktop UI and network logs [packages/ui/src/pages/home/components/network-logs.tsx:50-78]().

Sources: [packages/core/src/observability/request-log-store.ts:1-150](), [packages/core/src/observability/request-log-runtime.ts:132-166](), [packages/ui/src/pages/home/components/network-logs.tsx:50-78]()

## System Architecture and Runtime

The runtime separates ingestion, writing, and querying. `RequestLogRuntime` accepts records from the gateway (`enqueueRecord`, `enqueueRawTrace`), maintains an in-memory queue and admission overlay (`RequestLogAdmissionStore`), and delegates disk operations to dedicated worker threads (`request-log-worker.ts`) [packages/core/src/observability/request-log-runtime.ts:132-193](), [packages/core/src/observability/request-log-worker.ts:38-60]().

```mermaid
graph TD
    subgraph "Gateway Space"
        GS["GatewayService"] -->|enqueueRecord| RLR["RequestLogRuntime"]
        GS -->|enqueueRawTrace| RLR
    end

    subgraph "Runtime & Admissions"
        RLR -->|overlay check| ALO["RequestLogAdmissionStore"]
        RLR -->|batched commands| Q["QueuedCommand Buffer"]
    end

    subgraph "Worker Threads"
        Q -->|worker message| WW["request-log-worker.ts (writer)"]
        WW -->|writeBatch| RLS["RequestLogStore"]
        QW["request-log-worker.ts (query)"] -->|list / getDetail / analyze| RLS
    end

    subgraph "Storage"
        RLS -->|SQL INSERT/SELECT| DB[("request-logs.sqlite")]
        RLS -->|sidecar writes| BODIES["REQUEST_LOG_BODIES_DIR"]
    end
```
Sources: [packages/core/src/observability/request-log-runtime.ts:132-193](), [packages/core/src/observability/request-log-worker.ts:38-60](), [packages/core/src/observability/request-log-store.ts:1-12]()

## Schema, Batched Writes and Sidecar Storage

The database schema is managed directly by `RequestLogStore` within `packages/core/src/observability/request-log-store.ts`. Writes are performed in batches via `writeBatch()`, which aggregates commands and evaluates whether a provider pricing catalog refresh is necessary [packages/core/src/observability/request-log-store.ts:218-220]().

To manage large payloads, request and response bodies can be stored via sidecar files under `REQUEST_LOG_BODIES_DIR` when exceeding inline string limits or when raw trace spooling is active [packages/core/src/observability/request-log-store.ts:5-19](), [packages/core/src/observability/raw-trace-sync.ts:9-15]().

```mermaid
sequenceDiagram
    participant GW as GatewayService
    participant RT as RequestLogRuntime
    participant WK as request-log-worker.ts
    participant ST as RequestLogStore
    participant DB as request-logs.sqlite

    GW->>RT: enqueueRecord(RequestLogRecordInput)
    Note over RT: Buffer into queue & check backpressure
    RT->>WK: postMessage({type: "batch", commands})
    WK->>ST: writeBatch(commands)
    Note over ST: Extract tokens, calculate cost & prune retention
    ST->>DB: BEGIN TRANSACTION ... COMMIT
    DB-->>ST: write committed
    ST-->>WK: RequestLogStoreWriteResult
    WK-->>RT: postMessage({type: "ack"})
```
Sources: [packages/core/src/observability/request-log-store.ts:218-220](), [packages/core/src/observability/request-log-runtime.ts:132-193](), [packages/core/src/observability/request-log-worker.ts:62-70]()

## Route Hops, Tracing and Analysis

Requests passing through routing rules, model fallbacks, or credential chains accumulate route trace telemetry. `RequestRouteTraceRecorder` and associated helper models record each hop (`RequestRouteTraceHop`) along with status codes, latency, and retry metrics [packages/core/test/integration/observability/request-log-store.test.mjs:8-14](), [packages/core/src/observability/request-log-store.ts:64-66]().

The `analyze()` method on `RequestLogStore` aggregates these records into an `AgentAnalysisSnapshot`, grouping by session ID, agent kind, tools, and endpoints for observability panels [packages/core/src/observability/request-log-store.ts:30-49](), [packages/core/test/integration/observability/request-log-pricing-transaction.test.mjs:156-170]().

Sources: [packages/core/src/observability/request-log-store.ts:30-66](), [packages/core/test/integration/observability/request-log-store.test.mjs:8-14]()

## Filters, Pagination and Retention

The `list()` method accepts a `RequestLogListFilter` and returns a paginated `RequestLogPage` containing metadata summaries while leaving heavy body text to `getDetail()` [packages/core/src/observability/request-log-store.ts:59-61](), [packages/core/test/integration/observability/request-log-store.test.mjs:70-74]().

| Filter Parameter | Type | Description |
|---|---|---|
| `status` | `RequestLogStatusFilter` | Filters logs by success/error states [packages/core/src/observability/request-log-store.ts:63-63](). |
| `model` | `string` | Restricts records to a specific requested or resolved model. |
| `provider` | `string` | Matches logs processed by a specific upstream provider name. |
| `credential` | `string` | Filters by credential ID or credential chain elements. |
| `pageSize` / `page` | `number` | Controls pagination window size and offset [packages/core/test/integration/observability/request-log-store.test.mjs:71-71](). |

Sources: [packages/core/src/observability/request-log-store.ts:59-63](), [packages/core/test/integration/observability/request-log-store.test.mjs:70-74]()

## Raw Tracing and Upgrades

When streaming responses or handling asynchronous proxy flows where final status and token counts are determined downstream, the gateway emits raw trace updates via `updateFromRawTrace()` [packages/core/src/observability/request-log-store.ts:152-184](), [packages/core/test/integration/observability/request-log-runtime.test.mjs:41-63](). `RawTraceSynchronizer` manages spool directories (`RAW_TRACE_SPOOL_DIR`), retries, and manifest ingestion to ensure logs are correctly patched even across gateway restarts [packages/core/src/observability/raw-trace-sync.ts:136-179]().

Sources: [packages/core/src/observability/request-log-store.ts:152-184](), [packages/core/src/observability/raw-trace-sync.ts:136-179](), [packages/core/test/integration/observability/request-log-runtime.test.mjs:41-63]()

---

# Page: Agent Observability and Analysis

# Agent Observability and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/observability/request-log-model.ts](packages/core/src/observability/request-log-model.ts)
- [packages/core/src/observability/request-log-store.ts](packages/core/src/observability/request-log-store.ts)
- [packages/core/test/integration/observability/request-log-store.test.mjs](packages/core/test/integration/observability/request-log-store.test.mjs)
- [packages/electron/src/main/tray-controller.ts](packages/electron/src/main/tray-controller.ts)
- [packages/ui/src/pages/home/components/dashboard.tsx](packages/ui/src/pages/home/components/dashboard.tsx)
- [packages/ui/src/pages/home/components/network-logs.tsx](packages/ui/src/pages/home/components/network-logs.tsx)
- [packages/ui/src/pages/home/shared/controls.tsx](packages/ui/src/pages/home/shared/controls.tsx)
- [packages/ui/src/pages/home/shared/logs.ts](packages/ui/src/pages/home/shared/logs.ts)
- [packages/ui/src/pages/home/shared/usage.ts](packages/ui/src/pages/home/shared/usage.ts)
- [packages/ui/src/styles/globals.css](packages/ui/src/styles/globals.css)
- [packages/ui/test/component/observability.test.tsx](packages/ui/test/component/observability.test.tsx)
- [packages/ui/test/component/overview-components.test.tsx](packages/ui/test/component/overview-components.test.tsx)
- [packages/ui/test/unit/usage-format.test.ts](packages/ui/test/unit/usage-format.test.ts)

</details>



Agent observability in Claude Code Router (CCR) provides deep visibility into the internal operations of AI coding agents (such as Claude Code, Codex, and ZCode). It enables developers to inspect execution traces, tool calls, session groupings, concurrency time-series, and performance metrics in real-time through the dedicated observability and network logging panels.

---

## 1. Architecture and Data Flow

The observability subsystem captures data at the gateway request-handling layer and persists it into local SQLite storage via `RequestLogStore`. This bridges the **Natural Language Space** (agent user prompts, assistant thoughts, and JSON tool call payloads) to the **Code Entity Space** (gateway request logs, route traces, and session analysis rows).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AI Agent (ClaudeCode/Codex)"] -- "ToolCall(JSON)" --> Gateway["GatewayService"]
        Gateway -- "ToolResult" --> Agent
    end

    subgraph "CodeEntitySpace"
        Gateway -- "RequestLogRecordInput" --> LogStore["RequestLogStore"]
        LogStore -- "INSERT INTO request_logs" --> SQLite[("request-logs.sqlite")]
        
        IPC["ipcMain.handle(IPC_CHANNELS.appGetAgentAnalysis)"] -- "SQL Query" --> SQLite
        Renderer["OverviewView"] -- "ccr.getAgentAnalysis()" --> IPC
    end

    subgraph "AnalysisUI"
        Renderer -- "Group by sessionId" --> SessionView["Agent Analysis Panel"]
        SessionView -- "Display Traces" --> TracePanel["Execution Trace Panel"]
    end
```
Sources: `packages/core/src/contracts/app.ts:204-207`(), `packages/core/src/observability/request-log-store.ts:1-70`()

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Prompt["User Prompt & Assistant Reasoning"]
        Tool["Tool Definitions & Arguments (JSON)"]
    end

    subgraph "CodeEntitySpace"
        LogRecord["RequestLogRecordInput"]
        Store["RequestLogStore"]
        DB[("request-logs.sqlite")]
    end

    Prompt --> LogRecord
    Tool --> LogRecord
    LogRecord --> Store
    Store --> DB
```
Sources: `packages/core/src/observability/request-log-store.ts:117-150`(), `packages/core/test/integration/observability/request-log-store.test.mjs:18-37`()

---

## 2. Data Storage, Persistence, and Migrations

Observability and usage metrics are persisted in isolated SQLite database files managed under the application configuration directory. The primary persistence engine is implemented in `RequestLogStore` (`packages/core/src/observability/request-log-store.ts`).

### Database Contracts and Schema Versioning
`RequestLogStore` manages schema evolution automatically, handling migrations such as backfilling model summaries (`requestLogRequestedModel`, `requestLogResponseModel`) and recording gateway attempt outcomes (`gateway-final-attempt-v1`, `gateway-outcome-v1`) across paged batches without blocking the event loop:

- **`request_logs`**: Stores primary request/response metadata, timing, token counts, error states, and route trace identifiers.
- **`request_log_schema_migrations`**: Tracks incremental database patches and resumption offsets.

Sources: `packages/core/src/observability/request-log-store.ts:1-53`(), `packages/core/test/integration/observability/request-log-store.test.mjs:39-80`()

---

## 3. Session Grouping and Concurrency Time-Series

Agent sessions group related API calls together. Requests are correlated using session headers (such as `x-codex-session-id` or path/client properties).

### Session Aggregations
The `AgentAnalysisSnapshot` aggregates raw logs into session rows (`AgentAnalysisSessionRow`), computing:
- **Totals**: Cumulative token usage, cache hit counts (`cacheReadTokens`, `cacheWriteTokens`), and total execution costs (`costUsd`).
- **Timing**: Average, p50, p95, and p99 duration metrics (`p50DurationMs`, `p95DurationMs`, `p99DurationMs`).
- **Tool Usage**: Frequencies and success metrics for specific agent tools (`topTools`).

### Concurrency Time-Series
Concurrency metrics are tracked across sliding buckets using `createEmptyAgentConcurrencySeries` and `AgentAnalysisSnapshot['concurrency']`, exposing peak concurrency (`maxConcurrentRequests`) and active request counts per time window.

Sources: `packages/ui/src/pages/home/shared/usage.ts:30-62`(), `packages/ui/src/pages/home/shared/usage.ts:81-88`()

---

## 4. Tool Calls, Traces, and Payload Extraction

When agents execute multi-step workflows, tool calls and model responses are captured via `RequestRouteTrace` and sidecar body storage files under `REQUEST_LOG_BODIES_DIR`.

### Trace Payload Extraction and Streaming Aggregation
The UI and core parsing utilities (`packages/ui/src/pages/home/shared/logs.ts`) extract model names, arguments, and streaming payloads from both plain JSON and Server-Sent Events (SSE) data streams:
- `logRequestModel(entry)` / `logResponseModel(entry)` extract the requested and resolved model metadata.
- `aggregateLogStreamPayloads(payloads)` flattens chunked SSE streams (`data: {...}`) into a unified view for trace inspection.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Gateway as "GatewayService"
    participant LogStore as "RequestLogStore"
    participant UI as "OverviewView / NetworkingView"

    Agent->>Gateway: POST /v1/messages (Tool Call)
    Gateway->>LogStore: record(RequestLogRecordInput)
    LogStore->>LogStore: Write Sidecar Body & SQLite Row
    UI->>LogStore: ccr.getRequestLogs() / ccr.getAgentAnalysis()
    LogStore-->>UI: RequestLogPage & AgentAnalysisSnapshot
    UI->>UI: Render Trace Hops & Stream Aggregation
```
Sources: `packages/core/src/observability/request-log-store.ts:117-150`(), `packages/ui/src/pages/home/shared/logs.ts:59-106`(), `packages/ui/src/pages/home/shared/logs.ts:199-205`()

---

## 5. Observability Panel and UI Integration

The React renderer presents observability insights through two primary components: `OverviewView` (`packages/ui/src/pages/home/components/dashboard.tsx`) and `NetworkingView` (`packages/ui/src/pages/home/components/network-logs.tsx`).

### Key UI Features
1. **Agent Analysis Snapshot Grid**: Summarizes agent sessions, active concurrency peaks, error rates, and tool distribution tables.
2. **Network Logs Inspector**: Provides collapsible request/response tabs (`header`, `body`, `query`, `raw`, `summary`), JSON auto-expansion, and route trace hop graphs.
3. **Stream Speed & Token Breakdown**: Real-time visualization of input, output, thinking/reasoning, and cache read/write token distributions via `formatLogTokenSummary`.

Sources: `packages/ui/src/pages/home/components/dashboard.tsx:48-72`(), `packages/ui/src/pages/home/components/network-logs.tsx:50-62`(), `packages/ui/src/pages/home/shared/logs.ts:30-57`()

---

# Page: Usage Statistics and Pricing

# Usage Statistics and Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/models/pricing-service.ts](packages/core/src/models/pricing-service.ts)
- [packages/core/src/usage/billing-sync.ts](packages/core/src/usage/billing-sync.ts)
- [packages/core/src/usage/model-attribution.ts](packages/core/src/usage/model-attribution.ts)
- [packages/core/src/usage/normalization.ts](packages/core/src/usage/normalization.ts)
- [packages/core/src/usage/store.ts](packages/core/src/usage/store.ts)
- [packages/core/test/integration/usage/usage-store.test.mjs](packages/core/test/integration/usage/usage-store.test.mjs)
- [packages/core/test/unit/models/pricing-service.test.mjs](packages/core/test/unit/models/pricing-service.test.mjs)
- [packages/core/test/unit/usage/usage-normalization.test.mjs](packages/core/test/unit/usage/usage-normalization.test.mjs)
- [packages/ui/src/lib/usage-activity.ts](packages/ui/src/lib/usage-activity.ts)
- [packages/ui/src/pages/home/shared/common.ts](packages/ui/src/pages/home/shared/common.ts)
- [packages/ui/src/pages/tray/components/overview-panel.tsx](packages/ui/src/pages/tray/components/overview-panel.tsx)
- [packages/ui/test/unit/tray-shared.test.ts](packages/ui/test/unit/tray-shared.test.ts)
- [packages/ui/test/unit/usage-activity.test.mjs](packages/ui/test/unit/usage-activity.test.mjs)

</details>



The Usage Statistics and Pricing subsystem in Claude Code Router (CCR) provides comprehensive observability into token consumption, cost estimation, model attribution, and billing synchronization. It aggregates request data from the gateway lifecycle into a persistent SQLite store, handles token normalization across diverse upstream protocols, estimates USD expenses using dynamic pricing catalogs or custom provider metadata, and powers real-time visualizations in the dashboard and system tray.

## Purpose and Scope

The usage tracking infrastructure ensures complete transparency regarding AI expenditures and model utilization. Key architectural responsibilities include:

- **SQLite Persistence & Aggregation**: Storing individual usage events in `usage.sqlite` and querying aggregated temporal windows (`today`, `24h`, `7d`, `30d`) via `UsageStore` [packages/core/src/usage/store.ts:129-140]().
- **Model Attribution**: Resolving logical models, virtual model profiles, and fusion routes to their physical upstream model and provider counterparts (`resolveUsageModelAttribution`) [packages/core/src/usage/model-attribution.ts:20-62]().
- **Cost Estimation**: Calculating USD amounts using remote price catalogs (LiteLLM, Models.dev, OpenRouter) or custom provider-defined pricing (`estimateUsageCostUsd`) [packages/core/src/models/pricing-service.ts:53-69]().
- **Token Normalization**: Adjusting input token metrics to account for cache-inclusive upstream counting behaviors (`normalizeUsageInputTokens`) [packages/core/test/unit/usage/usage-normalization.test.mjs:5-39]().
- **Billing Synchronization**: Ingesting authoritative billing payloads from internal fusion adapters via `GatewayBillingSynchronizer` [packages/core/src/usage/billing-sync.ts:30-63]().

Sources: [packages/core/src/usage/store.ts:129-140](), [packages/core/src/usage/model-attribution.ts:20-62](), [packages/core/src/models/pricing-service.ts:53-69](), [packages/core/src/usage/billing-sync.ts:30-63]()

---

## Core Components and Implementation

### UsageStore and SQLite Persistence
The `UsageStore` class manages the native SQLite database (`usage.sqlite`), recording events and querying stats without loading raw historical payloads into memory [packages/core/src/usage/store.ts:129-140](), [packages/core/test/integration/usage/usage-store.test.mjs:102-151]().

- **`record(event)`**: Normalizes token counts, evaluates route selectors, resolves model attribution, computes or accepts explicit costs, and executes an `INSERT INTO usage_events` statement [packages/core/src/usage/store.ts:141-216]().
- **Proxy Filtering**: Supports options to include or exclude proxy request metrics (`includeProxy`) during aggregation [packages/core/test/integration/usage/usage-store.test.mjs:186-199]().
- **Cache Ratio Accounting**: Correctly includes cache read/write tokens in total volume calculations and cache ratio denominators even when upstream totals omit cache tokens [packages/core/test/integration/usage/usage-store.test.mjs:153-184]().

Sources: [packages/core/src/usage/store.ts:129-216](), [packages/core/test/integration/usage/usage-store.test.mjs:102-199]()

### Model Attribution
The attribution engine (`resolveUsageModelAttribution`) maps incoming route selectors and virtual model aliases to their physical targets [packages/core/src/usage/model-attribution.ts:20-62](). It inspects virtual model profiles for exact matches, prefix matching, or suffix matching, resolving fixed bases or request-mode forwarding [packages/core/src/usage/model-attribution.ts:72-138]().

Sources: [packages/core/src/usage/model-attribution.ts:20-138]()

### Pricing Service and Cost Estimation
Managed under `pricing-service.ts`, the pricing subsystem computes financial cost based on token tiers (input, output, cache reads, 5m/1h cache writes) [packages/core/src/models/pricing-service.ts:7-35](). 

- **Custom Provider Pricing**: Evaluates `provider.modelMetadata[model].pricing` directly from app configuration without remote fetches [packages/core/src/models/pricing-service.ts:108-173]().
- **Remote Price Catalogs**: Fetches and caches pricing indexes from LiteLLM, Models.dev, or OpenRouter with a 24-hour time-to-live (`catalogTtlMs`) [packages/core/src/models/pricing-service.ts:37-52]().

Sources: [packages/core/src/models/pricing-service.ts:7-173](), [packages/core/test/unit/models/pricing-service.test.mjs:1-101]()

### Usage Normalization
Upstream AI providers differ in whether their reported `inputTokens` include cache tokens (OpenAI-compatible endpoints include cache tokens in input, whereas Anthropic keeps them separate) [packages/core/test/unit/usage/usage-normalization.test.mjs:5-39](). `normalizeUsageInputTokens` normalizes these metrics depending on the provider protocol and response body conventions [packages/core/test/unit/usage/usage-normalization.test.mjs:41-146]().

Sources: [packages/core/test/unit/usage/usage-normalization.test.mjs:1-146]()

### Billing Synchronization
The `GatewayBillingSynchronizer` service listens for internal fusion usage events via an HTTP endpoint (`ccr.fusion-usage.v1` schema) protected by an internal authorization token (`billingUsageSyncHeader`) [packages/core/src/usage/billing-sync.ts:30-63](). It validates adapters, prevents duplicate ingestion using `seenEventIds`, and delegates valid events to `UsageStore` [packages/core/src/usage/billing-sync.ts:65-144]().

Sources: [packages/core/src/usage/billing-sync.ts:30-187]()

---

## Data Flow Architecture

The following sequence illustrates how an execution event or internal billing sync event flows through normalization and storage into the usage SQLite database.

```mermaid
sequenceDiagram
    participant GW as "GatewayService"
    participant BS as "GatewayBillingSynchronizer"
    participant US as "UsageStore"
    participant DB as "usage.sqlite"

    alt Standard Gateway Request
        GW->>US: record(UsageEventInput)
    else Internal Fusion Billing Sync
        BS->>US: ingestValidatedEvent()
        US->>DB: INSERT INTO usage_events
    end

    Note over US: Normalizes tokens, model attribution & cost
    US->>DB: Execute statement.run()
    DB-->>US: Event persisted
    US-->>GW: Recording complete
```
Sources: [packages/core/src/usage/store.ts:141-216](), [packages/core/src/usage/billing-sync.ts:121-187]()

---

## Statistical Aggregation and Code Entity Mapping

The system bridges high-level user requirements (such as dashboard widgets and tray views) with internal persistence mechanisms and processing classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DASH["Overview Dashboard"]
        TRAY["System Tray Window"]
        CHART["Token Flow Chart"]
        CAL["Activity Calendar"]
    end

    subgraph "Code Entity Space (UI/Renderer)"
        USS["UsageStatsSnapshot"]
        UT["UsageTotals"]
        USP["UsageSeriesPoint"]
        BTA["buildTokenActivity()"]
    end

    subgraph "Code Entity Space (Main/Persistence)"
        US_CLS["UsageStore"]
        DB_U["usage.sqlite"]
        PS["estimateUsageCostUsd()"]
        MA["resolveUsageModelAttribution()"]
        BS["GatewayBillingSynchronizer"]
    end

    DASH --> USS
    TRAY --> UT
    CHART --> USP
    CAL --> BTA

    USS --> UT
    USS --> USP
    
    US_CLS --> DB_U
    US_CLS -.-> PS
    US_CLS -.-> MA
    BS -.-> US_CLS
    
    BTA -.-> USP
```
Sources: [packages/core/src/usage/store.ts:129-216](), [packages/core/src/usage/model-attribution.ts:20-62](), [packages/core/src/models/pricing-service.ts:53-69](), [packages/ui/src/lib/usage-activity.ts:41-115]()

---

## Visualization and Activity Tracking

The UI processes usage series and activity data to render GitHub-style contribution heatmaps and time-series charts [packages/ui/src/lib/usage-activity.ts:41-115]().

- **`buildTokenActivity(series, options)`**: Aggregates token history by calendar days, computes streaks (`longestStreak`), active days (`activeDays`), and assigns intensity tiers (`0` to `4`) relative to peak volume [packages/ui/src/lib/usage-activity.ts:41-115](), [packages/ui/test/unit/usage-activity.test.mjs:5-32]().
- **Time Windows**: Supports ranges including `"today"`, `"24h"`, `"7d"`, and `"30d"`, bucketed into hourly points for short ranges and daily points for extended ranges [packages/ui/src/lib/usage-activity.ts:133-154]().

Sources: [packages/ui/src/lib/usage-activity.ts:41-193](), [packages/ui/test/unit/usage-activity.test.mjs:5-56]()

---

# Page: Raw Tracing

# Raw Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/observability/raw-trace-sync.ts](packages/core/src/observability/raw-trace-sync.ts)
- [packages/core/src/observability/request-log-model.ts](packages/core/src/observability/request-log-model.ts)
- [packages/core/src/observability/request-log-runtime.ts](packages/core/src/observability/request-log-runtime.ts)
- [packages/core/src/observability/request-log-store.ts](packages/core/src/observability/request-log-store.ts)
- [packages/core/src/observability/request-log-worker.ts](packages/core/src/observability/request-log-worker.ts)
- [packages/core/test/integration/observability/request-log-pricing-transaction.test.mjs](packages/core/test/integration/observability/request-log-pricing-transaction.test.mjs)
- [packages/core/test/integration/observability/request-log-runtime.test.mjs](packages/core/test/integration/observability/request-log-runtime.test.mjs)
- [packages/core/test/integration/observability/request-log-store.test.mjs](packages/core/test/integration/observability/request-log-store.test.mjs)
- [packages/core/test/unit/observability/raw-trace-sync.test.mjs](packages/core/test/unit/observability/raw-trace-sync.test.mjs)
- [packages/ui/src/pages/home/components/network-logs.tsx](packages/ui/src/pages/home/components/network-logs.tsx)
- [packages/ui/src/pages/home/shared/logs.ts](packages/ui/src/pages/home/shared/logs.ts)
- [packages/ui/src/pages/home/shared/usage.ts](packages/ui/src/pages/home/shared/usage.ts)
- [packages/ui/test/unit/usage-format.test.ts](packages/ui/test/unit/usage-format.test.ts)

</details>



Raw Tracing is a specialized observability mode in Claude Code Router (CCR) that captures complete, unredacted wire traffic between AI agents and the gateway. While standard request logs store metadata and truncated bodies, Raw Tracing enables storing full request and response payloads in a temporary spool directory, synchronizing them asynchronously via the `RawTraceSynchronizer` and `/__ccr/raw-trace-sync` endpoint, and enforcing configurable body capture policies and fallback attempt matching.

## Architecture and Data Flow

The Raw Tracing subsystem relies on a localized spool directory structure (`RAW_TRACE_SPOOL_DIR`) managed by `RawTraceSynchronizer` [packages/core/src/observability/raw-trace-sync.ts:136-173](). Raw bundles are staged, indexed in `.ccr-inbox`, and synchronized into the primary SQLite-backed request log database.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent / Client"
    participant Gateway as "GatewayService"
    participant Spool as "Spool Directory (.ccr-staging/.ccr-inbox)"
    participant Sync as "RawTraceSynchronizer"
    participant Store as "RequestLogStore (SQLite)"

    Agent->>Gateway: POST /v1/messages (Wire Traffic)
    Gateway-->>Spool: Write Raw Bundle & Metadata Parts
    Spool->>Sync: Replay / Scan Inbox Bundles
    Sync->>Store: enqueueUpdate / updateFromRawTrace
    Note over Store: Patches or creates request log entry<br/>with full body and retry state
```
Sources: [packages/core/src/observability/raw-trace-sync.ts:136-173](), [packages/core/src/observability/request-log-store.ts:117-184]()

### Sync Endpoint: `/__ccr/raw-trace-sync`
The gateway exposes an internal synchronization route (`/__ccr/raw-trace-sync`) mapped in the core HTTP router [packages/core/src/observability/raw-trace-sync.ts:24](). External wrappers and agent runtimes post batched raw trace payloads here, which are processed and committed through `RequestLogStore` methods.

Sources: [packages/core/src/observability/raw-trace-sync.ts:24](), [packages/core/src/observability/request-log-store.ts:117-184]()

## Body Capture Policies and Deferred Outcomes

Raw tracing supports strict body privacy configurations (`all`, `errors`, `none`) defined via `bodyCapturePolicy` [packages/core/src/observability/request-log-store.ts:118](). The helper function `applyRawTraceRequestLogPolicy` evaluates whether a body should be captured, suppressed, or deferred until final admission status is known [packages/core/src/observability/raw-trace-sync.ts:11-17]().

- **`all`**: Captures both request and response bodies unconditionally (up to `maxBodyBytes`).
- **`errors`**: Defers body capture for 2xx responses until final status is confirmed, immediately capturing error responses (e.g., HTTP 429, 500) [packages/core/src/observability/raw-trace-sync.test.mjs:61-100]().
- **`none`**: Applies metadata-only privacy, recording exact byte sizes and truncation flags while purging body text [packages/core/src/observability/raw-trace-sync.test.mjs:19-38]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Policy["Body Capture Policy"]
        SuccessSample["Success Request Sampling"]
        Privacy["Metadata-Only Privacy"]
    end

    subgraph "CodeEntitySpace"
        ConfigEnum["bodyCapturePolicy: 'all' | 'errors' | 'none'"]
        PolicyFn["applyRawTraceRequestLogPolicy()"]
        Suppress["suppressRequestLogRawTraceBodies()"]
    end

    Policy --> ConfigEnum
    SuccessSample --> PolicyFn
    Privacy --> Suppress
```
Sources: [packages/core/src/observability/raw-trace-sync.ts:11-17](), [packages/core/src/observability/request-log-store.ts:117-184](), [packages/core/test/unit/observability/raw-trace-sync.test.mjs:19-78]()

## Fallback Attempt Matching and Synchronizer

When upstream providers fail, CCR executes fallback model chains and records retry attempts. The `RawTraceSynchronizer` matches these attempts using request identifiers (`requestId`) and sequence numbers to correlate multi-attempt runs into a unified trace session [packages/core/src/observability/raw-trace-sync.ts:136-173]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        SpoolDir["Spool Directory"]
        Synchronizer["Raw Trace Synchronizer"]
        AttemptMatch["Fallback Attempt Matching"]
    end

    subgraph "CodeEntitySpace"
        SpoolConst["RAW_TRACE_SPOOL_DIR"]
        SyncClass["class RawTraceSynchronizer"]
        UpdateMethod["RequestLogStore.updateFromRawTrace()"]
    end

    SpoolDir --> SpoolConst
    Synchronizer --> SyncClass
    AttemptMatch --> UpdateMethod
```
Sources: [packages/core/src/observability/raw-trace-sync.ts:136-173](), [packages/core/src/observability/request-log-store.ts:152-184]()

## Implementation Details and Key Classes

| Code Entity | Role |
|:---|:---|
| `RawTraceSynchronizer` | Manages background scanning, staging, inbox indexing, and replay of spooled raw trace bundles [packages/core/src/observability/raw-trace-sync.ts:136-173](). |
| `applyRawTraceRequestLogPolicy` | Evaluates privacy rules, body disposition (`capture`, `defer`, `suppress`), and sampling rates [packages/core/src/observability/raw-trace-sync.test.mjs:11-17](). |
| `RequestLogRawTraceUpdateInput` | Schema for patching existing request logs with deferred raw trace bodies, headers, and status codes [packages/core/src/observability/request-log-store.ts:152-184](). |
| `RequestLogStore` | SQLite persistence layer housing `updateFromRawTrace` and batch-writing functions [packages/core/src/observability/request-log-store.ts:117-210](). |

Sources: [packages/core/src/observability/raw-trace-sync.ts:136-173](), [packages/core/src/observability/request-log-store.ts:117-210]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/build.mjs](build/build.mjs)
- [build/dev.mjs](build/dev.mjs)
- [build/esbuild.config.mjs](build/esbuild.config.mjs)
- [tsconfig.json](tsconfig.json)
- [tsconfig.node.json](tsconfig.node.json)

</details>



This page serves as a high-level contributor guide for the Claude Code Router (CCR) monorepo. It covers the Electron-based build system, testing infrastructure, TypeScript configuration, automated release pipeline, and the documentation site.

## Overview

CCR Desktop is a TypeScript project that leverages Electron to provide a local gateway and control plane for AI agents. The project uses `esbuild` for high-performance bundling of the main process, renderer (React), CLI, and specialized MCP (Model Context Protocol) services. Data persistence is handled via `better-sqlite3`.

**Key Development Commands:**
*   **Install dependencies**: `npm install` (requires Node 22+)
*   **Development Mode**: `npm run dev` (executes `build/dev.mjs` for watch mode and hot-restarting) [build/dev.mjs:70-81]()
*   **Production Build**: `npm run build` (executes `build/build.mjs` to generate the distribution directory) [build/build.mjs:1-24]()

**Sources:** [build/dev.mjs:70-81](), [build/build.mjs:1-24]()

## Code-to-System Mapping

These diagrams bridge the natural language concepts of the system to specific code entities within the repository.

```mermaid
---
title: "Process Architecture and Entry Points"
---
graph TB
    subgraph "Main Process [packages/electron/src/]"
        main["main.ts"]
        preload["preload.ts"]
    end
    
    subgraph "Renderer Process [packages/ui/src/]"
        home["pages/home/index.html"]
        tray["pages/tray/index.html"]
        browser["pages/browser/index.html"]
    end
    
    subgraph "Service Layer [packages/core/src/]"
        gateway["gateway/service.ts:GatewayService"]
        router["gateway/claude-code-router-plugin.ts:ClaudeCodeRouterPlugin"]
        mcp["mcp/fusion-vision-mcp.ts"]
    end
    
    main --> gateway
    gateway --> router
    main --> preload
    preload --> home
    gateway --> mcp
```

```mermaid
---
title: "Build System Orchestration"
---
graph LR
    subgraph "Build Scripts [build/]"
        esbuildConfig["esbuild.config.mjs"]
        devMjs["dev.mjs"]
        buildMjs["build.mjs"]
    end
    
    subgraph "Input Paths"
        srcMain["packages/electron/src/main.ts"]
        srcRenderer["packages/ui/src/pages/home/index.html"]
        srcStyles["packages/ui/src/styles/globals.css"]
    end
    
    subgraph "Output [dist/]"
        distMain["packages/electron/dist/main/main.js"]
        distRenderer["packages/ui/dist/renderer/pages/home/index.html"]
        distCss["packages/ui/dist/renderer/assets/main.css"]
    end
    
    esbuildConfig --> srcMain
    esbuildConfig --> srcRenderer
    esbuildConfig --> srcStyles
    srcMain --> distMain
    srcRenderer --> distRenderer
    srcStyles --> distCss
```

**Sources:** [build/esbuild.config.mjs:11-68](), [build/dev.mjs:7-34](), [packages/core/src/gateway/claude-code-router-plugin.ts:39-49]()

## Build System

The build pipeline is powered by `esbuild`, producing optimized bundles for different Electron execution contexts across the monorepo [build/esbuild.config.mjs:1-50](). TypeScript project references and path aliases are managed via root configuration files like `tsconfig.json` and `tsconfig.node.json` [tsconfig.json:1-33](), [tsconfig.node.json:1-15]().

For details on bundling rules, development watch mode (`build/dev.mjs`), Tailwind integration, and packaging via `electron-builder`, see [Build System](#13.1).

**Sources:** [build/esbuild.config.mjs:1-50](), [tsconfig.json:1-33](), [tsconfig.node.json:1-15](), [build/dev.mjs:1-81]()

## Testing

The project uses a custom test runner that executes test suites within an Electron or Node environment, validating core logic, MCP tool calls, CLI commands, and UI components.

For details on the test layout, runners, and end-to-end Playwright specs, see [Testing](#13.2).

**Sources:** [tsconfig.json:26-31]()

## Release Pipeline

The release workflow is automated via GitHub Actions and `electron-builder`, handling multi-arch packaging, native module rebuilding (`electron-rebuild` for `better-sqlite3`), macOS notarization, and update metadata verification.

For details, see [Release Pipeline](#13.3).

**Sources:** [build/esbuild.config.mjs:87-92]()

## Documentation Site, CDN and Blog

The documentation is built using Astro, providing English and Chinese content, configuration pages, a component library for provider import buttons, and a blog directory.

For details, see [Documentation Site, CDN and Blog](#13.4).

**Sources:** [build/esbuild.config.mjs:1-20]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [build/build.mjs](build/build.mjs)
- [build/dev.mjs](build/dev.mjs)
- [build/esbuild.config.mjs](build/esbuild.config.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [tsconfig.json](tsconfig.json)
- [tsconfig.node.json](tsconfig.node.json)

</details>



The Claude Code Router (CCR) build system is a high-performance pipeline designed to produce a cross-platform Electron application, a standalone CLI, and a Docker-ready server environment. It leverages **esbuild** for rapid transpilation, **Tailwind CSS v4** for styling, and **electron-builder** for platform-specific packaging [package.json:33-45](), [build/esbuild.config.mjs:1-10]().

## Overview

The build process is orchestrated by scripts in the `build/` directory, primarily `esbuild.config.mjs` and `dev.mjs`. The system manages a monorepo structure with packages for `cli`, `core`, `electron`, and `ui` [build/esbuild.config.mjs:11-16]().

### Build Targets
1. **Main Process**: The Electron backend, including the gateway and service orchestration [build/esbuild.config.mjs:29]().
2. **Renderer Processes**: React-based UIs for the Home window, System Tray, and Browser views [build/esbuild.config.mjs:43-46]().
3. **Core/CLI**: Standalone logic and terminal utilities [build/esbuild.config.mjs:13-18]().
4. **Lightweight MCP Servers**: Specialized subprocesses for vision and search [build/esbuild.config.mjs:75-76]().

Sources: [build/esbuild.config.mjs:1-92](), [package.json:32-45]()

## Build Pipeline Architecture

The pipeline transforms source TypeScript and CSS into a unified distribution directory (`packages/electron/dist`), which serves as the base for the Electron ASAR.

### Entity Mapping: Source to Code Entity
This diagram maps source paths to the internal esbuild configuration functions that process them.

```mermaid
graph TD
    subgraph "Source Space"
        S_Main["packages/electron/src/main-app.ts"]
        S_Preload["packages/electron/src/preload.ts"]
        S_UI["packages/ui/src/pages/home/index.tsx"]
        S_Styles["packages/ui/src/styles/globals.css"]
        S_MCP["packages/core/src/mcp/fusion-vision-mcp.ts"]
    end

    subgraph "Code Entity Space (Build Logic)"
        B_Main["createMainBuildOptions()"]
        B_Render["createRendererBuildOptions()"]
        B_CSS["buildStyles()"]
        B_MCP["createLightweightMcpBuildOptions()"]
    end

    subgraph "Distribution Space (dist/)"
        D_Main["dist/main/main.js"]
        D_Render["dist/renderer/assets/main.js"]
        D_CSS["dist/renderer/assets/main.css"]
        D_MCP["dist/main/fusion-vision-mcp.js"]
    end

    S_Main --> B_Main --> D_Main
    S_Preload --> B_Main
    S_UI --> B_Render --> D_Render
    S_Styles --> B_CSS --> D_CSS
    S_MCP --> B_MCP --> D_MCP
```

Sources: [build/esbuild.config.mjs:11-49](), [build/dev.mjs:10-36]()

## Core Build Components

### esbuild Configuration
Bundling is performed using `esbuild` with specific targets:
* **Main Process**: Targets Node >= 22 and uses `cjs` format. It marks `electron` and `better-sqlite3` as external to allow native binding [build/esbuild.config.mjs:87-92]().
* **Lightweight MCP Subprocesses**: These are specialized sidecars. The build system enforces a 128KB size limit (`lightweightMcpBundleMaxBytes`) and forbids imports from `better-sqlite3`, storage modules, or Electron to ensure these sidecars remain portable and fast [build/esbuild.config.mjs:75-85]().

### Native Modules and SQLite
The application relies on `better-sqlite3`. Since it contains native C++ code, the build system ensures compatibility via `electron-rebuild`:
* **Rebuilding**: The root `package.json` provides a dedicated script `rebuild:sqlite3` which executes `electron-rebuild -f -w better-sqlite3` [package.json:76]().

### Tailwind CSS v4
The styling pipeline uses Tailwind CSS v4 (`@tailwindcss/cli`) to compile `globals.css` into `renderer/assets/main.css` [build/esbuild.config.mjs:66-67](), [package.json:93]().

Sources: [build/esbuild.config.mjs:1-92](), [package.json:76-115]()

## Development Mode (`dev.mjs`)

The `dev.mjs` script provides a sophisticated watch environment for rapid iteration [build/dev.mjs:1-60]().

### Watch and Signature Logic
To prevent unnecessary restarts, the system uses content-based signatures:
1. **Watch Event**: Monitors source directories for changes.
2. **contentSignature**: Calculates a SHA-1 hash of file contents [build/dev.mjs:130](). If a file's `mtime` changes but the content is identical, the build system skips unnecessary rebuild steps [build/dev.mjs:116-135]().
3. **Directory Signature**: For folder-level watches, it recursively hashes all files within the directory [build/dev.mjs:137-158]().

### Process Orchestration
When a valid change is detected in the main process code, `dev.mjs` schedules a process restart, terminating the stale child process and spawning a fresh instance [build/dev.mjs:187-212](). Style modifications invoke `rebuildStyles` dynamically [build/dev.mjs:187-217]().

Sources: [build/dev.mjs:1-220]()

## Packaging and Distribution

Packaging is coordinated through `electron-builder` via scripts defined in the root `package.json` [package.json:37-45]():
* **macOS**: `npm run build:app:mac:local` and release workflows [package.json:40-42]().
* **Windows**: `npm run build:app:win:local` and release pipelines [package.json:43-45]().
* **Assets and Preflight**: Preflight checks execute prior to bundling binaries to verify environment settings and model catalogs [package.json:42-46]().

Sources: [package.json:32-50]()

## TypeScript Project Configuration

TypeScript compilation and typechecking are governed by root and package-level configurations (`tsconfig.json`, `tsconfig.node.json`) supporting strict checking and modern NodeNext module resolution rules [tsconfig.node.json:1-15](), [package.json:75]().

Sources: [tsconfig.node.json:1-15](), [package.json:75]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/run-tests.mjs](build/run-tests.mjs)
- [build/test.mjs](build/test.mjs)
- [packages/core/src/agents/claude-code/environment.ts](packages/core/src/agents/claude-code/environment.ts)
- [packages/core/src/mcp/toolhub-mcp.ts](packages/core/src/mcp/toolhub-mcp.ts)
- [packages/ui/test/component/components.test.tsx](packages/ui/test/component/components.test.tsx)
- [tests/e2e/cli-web-runtime.ts](tests/e2e/cli-web-runtime.ts)
- [tests/e2e/cli-web.spec.ts](tests/e2e/cli-web.spec.ts)
- [tests/e2e/opencode-go-import.spec.ts](tests/e2e/opencode-go-import.spec.ts)
- [tests/e2e/provider-edit.spec.ts](tests/e2e/provider-edit.spec.ts)

</details>



This page documents the test infrastructure, runner layouts, unit/integration suites, UI component tests, and End-to-End (E2E) Playwright specifications for Claude Code Router (CCR). CCR employs a multi-layered testing strategy spanning core gateway logic, monorepo packages (`core`, `cli`, `electron`, `ui`), and browser-driven E2E specs.

Sources: [build/test.mjs:1-54](), [build/run-tests.mjs:1-17]()

---

## Test Infrastructure and Runners

CCR testing relies on a two-phase pipeline: an esbuild compilation step (`build/test.mjs`) that builds test bundles and runtime entry points into `.test-dist`, followed by an execution runner (`build/run-tests.mjs`) that spawns Node.js or Electron test processes with isolated application directories.

### Test Projects and Bundling

The build script `build/test.mjs` defines test projects for `architecture`, `cli`, `core`, `electron`, and `ui` [build/test.mjs:16-54](). It compiles test files matching `*.test.*` or `*.spec.*` while resolving workspace package aliases like `@ccr/core`, `@ccr/cli`, `@ccr/electron`, and `@ccr/ui` [build/test.mjs:141-183](). For core tests, it also bundles runtime sidecars such as `runtime/fusion-vision-mcp`, `runtime/gateway-bootstrap`, and `runtime/toolhub-mcp` [build/test.mjs:26-37]().

### Test Execution Runner

The runner script `build/run-tests.mjs` discovers compiled test artifacts under `.test-dist/<project>/test` and executes them using Node.js or Electron (`ELECTRON_RUN_AS_NODE: "1"`) [build/run-tests.mjs:11-56](). It guarantees isolation by allocating a temporary home directory (`ccr-<project>-test-home-`) and injecting environment variables such as `CCR_INTERNAL_APP_DATA_DIR` and `CCR_INTERNAL_USER_DATA_DIR` [build/run-tests.mjs:38-54]().

**Diagram: Test Execution Pipeline**
```mermaid
graph TD
    subgraph "BuildPhase"
        "SourceFiles[packages/ and tests/]" -->|esbuild| "EsbuildBundle[build/test.mjs]"
        "EsbuildBundle" --> "TestDist[.test-dist/]"
    end

    subgraph "ExecutionPhase"
        "TestDist" -->|Spawn| "RunTests[build/run-tests.mjs]"
        "RunTests" -->|Isolate| "TestHome[ccr-test-home]"
        "RunTests" -->|Execute| "TestRuntime[node or electron --test]"
    end
```
Sources: [build/test.mjs:16-116](), [build/run-tests.mjs:11-74]()

---

## Unit, Integration, and Architecture Suites

Main process, architecture, and CLI packages contain comprehensive unit and integration tests verifying internal services, gateway routing rules, and persistence stores.

- **Architecture Tests**: Located under `tests/architecture`, ensuring project dependency boundaries and structural rules are maintained [build/test.mjs:16-19]().
- **Core Unit/Integration**: Located in `packages/core/test`, testing gateway pipelines, model discovery, authentication helpers, and sidecar MCP tools [build/test.mjs:26-47]().
- **Electron Shell Tests**: Located in `packages/electron/test`, verifying IPC main handlers and app lifecycle hooks [build/test.mjs:48-50]().

**Diagram: Core Test Entities**
```mermaid
graph LR
    subgraph "CodeEntities"
        "GatewayBootstrap[gateway-bootstrap.ts]"
        "ToolHubMcp[toolhub-mcp.ts]"
        "RouterPlugin[router-plugin.ts]"
    end

    subgraph "TestRunners"
        "CoreTests[core test suite]" --> "GatewayBootstrap"
        "CoreTests" --> "ToolHubMcp"
        "CoreTests" --> "RouterPlugin"
    end
```
Sources: [build/test.mjs:26-47](), [packages/core/src/mcp/toolhub-mcp.ts:1-186]()

---

## UI Component Tests

Renderer tests located in `packages/ui/test/component/components.test.tsx` validate React components without needing a full browser instance by utilizing `renderToStaticMarkup` from `react-dom/server` [packages/ui/test/component/components.test.tsx:1-16]().

Key component assertions test:
- **Button Semantics**: Verifying default button types, variant classes (`border-input`), and unstyled mode [packages/ui/test/component/components.test.tsx:20-46]().
- **Form Primitives & Accessibility**: Asserting `Switch`, `Checkbox`, `Input`, and `Tabs` render correct ARIA attributes (`role="switch"`, `aria-checked`, `role="tab"`) [packages/ui/test/component/components.test.tsx:92-122]() [packages/ui/test/component/components.test.tsx:160-185]().
- **Visual Containers**: Validating `Card`, `Badge`, and `Dialog` structure and token classes [packages/ui/test/component/components.test.tsx:60-90]() [packages/ui/test/component/components.test.tsx:149-158]().

Sources: [packages/ui/test/component/components.test.tsx:1-185]()

---

## E2E and Playwright Specs

Root-level End-to-End tests reside in `tests/e2e/` and use Playwright to verify the CLI web management interface, provider configuration flows, and local agent imports.

### CLI Web Runtime and Specs
- **Runtime Harness**: `tests/e2e/cli-web-runtime.ts` spawns the CLI server in `serve --no-gateway` mode using an isolated temporary home directory and a pre-configured `CCR_WEB_AUTH_TOKEN` [tests/e2e/cli-web-runtime.ts:23-46]().
- **Web Management Tests**: `tests/e2e/cli-web.spec.ts` verifies authentication token protection, static asset delivery, and successful execution of authenticated JSON-RPC requests via `/api/ccr/rpc` [tests/e2e/cli-web.spec.ts:20-76]().
- **Provider Editing Specs**: `tests/e2e/provider-edit.spec.ts` tests saving providers with `extraBody`, `extraHeaders`, and `transformer` settings, JSON validation in advanced dialogs, and retry handling during creation failures [tests/e2e/provider-edit.spec.ts:14-140]().
- **OpenCode Go Import**: `tests/e2e/opencode-go-import.spec.ts` asserts localized handling of locked vs available OpenCode Go local credentials and candidate scanning [tests/e2e/opencode-go-import.spec.ts:12-81]().

**Diagram: E2E Playwright Architecture**
```mermaid
graph TD
    subgraph "PlaywrightTest"
        "PlaywrightRunner[tests/e2e/*.spec.ts]" -->|Spawns via CLI Runtime| "CliWebServer[cli.ts serve]"
        "CliWebServer" -->|JSON-RPC /api/ccr/rpc| "CoreBackend[packages/core]"
        "PlaywrightRunner" -->|Browser Automation| "ReactUIRoot[packages/ui]"
    end
```
Sources: [tests/e2e/cli-web-runtime.ts:23-46](), [tests/e2e/cli-web.spec.ts:20-76](), [tests/e2e/provider-edit.spec.ts:39-140](), [tests/e2e/opencode-go-import.spec.ts:53-81]()

---

## Test Execution Summary

| Test Suite | File Location | Primary Test Runner / Tool | Key Function / Scope |
| :--- | :--- | :--- | :--- |
| **Architecture** | `tests/architecture/` | `build/run-tests.mjs` (Node) | Dependency boundary checks |
| **Core & MCP** | `packages/core/test/` | `build/run-tests.mjs` (Node/Electron) | Gateway pipelines, toolhub, routers |
| **CLI** | `packages/cli/test/` | `build/run-tests.mjs` (Node) | CLI command handlers and args |
| **Electron** | `packages/electron/test/` | `build/run-tests.mjs` (Electron) | Main process IPC & lifecycle |
| **UI Components** | `packages/ui/test/component/` | `build/run-tests.mjs` (Node) | `renderToStaticMarkup` component assertions [packages/ui/test/component/components.test.tsx:4-16]() |
| **E2E Playwright** | `tests/e2e/` | Playwright (`@playwright/test`) | CLI web server, provider edits, UI flows [tests/e2e/cli-web.spec.ts:20-76](), [tests/e2e/provider-edit.spec.ts:39-76]() |

Sources: [build/test.mjs:16-54](), [build/run-tests.mjs:11-17](), [tests/e2e/cli-web.spec.ts:20-76](), [packages/ui/test/component/components.test.tsx:4-16]()

---

# Page: Release Pipeline

# Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build/electron-builder.local.cjs](build/electron-builder.local.cjs)
- [build/entitlements.mac.inherit.plist](build/entitlements.mac.inherit.plist)
- [build/entitlements.mac.plist](build/entitlements.mac.plist)
- [build/macos-release-preflight.mjs](build/macos-release-preflight.mjs)
- [build/merge-macos-update-metadata.mjs](build/merge-macos-update-metadata.mjs)
- [build/verify-macos-notarization.cjs](build/verify-macos-notarization.cjs)
- [build/verify-update-metadata.cjs](build/verify-update-metadata.cjs)
- [build/windows-package-preflight.mjs](build/windows-package-preflight.mjs)
- [packages/core/src/platform/windows-system.ts](packages/core/src/platform/windows-system.ts)
- [packages/electron/src/main/update-service.ts](packages/electron/src/main/update-service.ts)
- [packages/ui/src/pages/home/components/index.ts](packages/ui/src/pages/home/components/index.ts)
- [packages/ui/src/pages/home/components/layout.tsx](packages/ui/src/pages/home/components/layout.tsx)
- [packages/ui/src/pages/home/components/update.tsx](packages/ui/src/pages/home/components/update.tsx)
- [packages/ui/src/pages/home/shared/provider-accounts.ts](packages/ui/src/pages/home/shared/provider-accounts.ts)
- [packages/ui/test/component/layout.test.tsx](packages/ui/test/component/layout.test.tsx)

</details>



The Claude Code Router (CCR) release pipeline is a multi-platform release and deployment framework orchestrated via GitHub Actions. Its scope encompasses validating semantic version tags, compiling packages for macOS, Windows, and Linux, executing native macOS notarization and entitlement verification, merging multi-architecture update metadata manifests, performing Windows preflight checks, and driving the desktop application's internal auto-update lifecycle through `AppUpdateService`.

---

## 1. GitHub Actions Release Orchestration

The release workflow is triggered automatically upon pushing a Git tag matching the version pattern `v*` [`.github/workflows/release.yml:1-6`]. The workflow enforces concurrency controls based on the Git reference [`.github/workflows/release.yml:11-14`] and mandates that the tag version matches the root `package.json` version field before artifact compilation can proceed [`.github/workflows/release.yml:79-88`].

The pipeline is split into distinct jobs: `model-catalog` builds and uploads the latest model definitions [`.github/workflows/release.yml:16-39`], followed by architecture-specific build jobs for macOS, Windows, and Linux [`.github/workflows/release.yml:40-217`].

```mermaid
graph TD
    Tag["PushTag v*"] --> Workflow[".github/workflows/release.yml"]
    Workflow --> CatalogJob["model-catalog Job"]
    CatalogJob --> ModelArtifact["release-model-catalog Artifact"]
    ModelArtifact --> MacJob["macos Job"]
    ModelArtifact --> WinJob["windows Job"]
    ModelArtifact --> LinuxJob["linux Job"]
    
    subgraph "Publishing Pipeline"
        MacJob --> PublishMac["publish-macos Job"]
        PublishMac --> MergeMeta["merge-macos-update-metadata.mjs"]
        MergeMeta --> GhRelease["gh release create & upload"]
        WinJob --> GhRelease
        LinuxJob --> GhRelease
    end
```
**Sources:** [`.github/workflows/release.yml:1-217`]()

---

## 2. macOS Build, Entitlements, and Notarization

macOS builds are parallelized across Apple Silicon (`arm64` via `macos-14`) and Intel (`x64` via `macos-15-intel`) runners [`.github/workflows/release.yml:40-60`]. Because the compilation targets separate runner environments, artifact signing, notarization, and update metadata generation require specialized steps.

### Entitlements and Code Signing
The application bundle is signed using custom plist entitlements that enable Just-In-Time (JIT) compilation (`com.apple.security.cs.allow-jit`) and disable strict library validation (`com.apple.security.cs.disable-library-validation`) to accommodate native node modules like `better-sqlite3` [build/entitlements.mac.inherit.plist:1-10]().

### Notarization Verification
Following packaging, notarization and Gatekeeper compliance are validated via `verifyMacosNotarization` [build/verify-macos-notarization.cjs:8-24](). This function executes deep code signature checks, staple validation, and assessment commands:
- `codesign --verify --deep --strict --verbose=2 <appPath>` [build/verify-macos-notarization.cjs:21-21]()
- `xcrun stapler validate <appPath>` [build/verify-macos-notarization.cjs:22-22]()
- `spctl --assess --type execute --verbose=4 <appPath>` [build/verify-macos-notarization.cjs:23-23]()

### Multi-Architecture Update Metadata Merging
Because Apple Silicon and Intel builds run in parallel jobs, each produces its own `latest-mac.yml` update manifest. The `publish-macos` job downloads all macOS artifacts and invokes `merge-macos-update-metadata.mjs` to combine them into a unified `latest-mac.yml` file [`.github/workflows/release.yml:107-132]`, [build/merge-macos-update-metadata.mjs:1-58]().

```mermaid
graph TD
    MacArm["Apple Silicon Build"] --> ArtifactArm["latest-mac.yml (arm64)"]
    MacIntel["Intel Build"] --> ArtifactIntel["latest-mac.yml (x64)"]
    ArtifactArm --> MergeScript["merge-macos-update-metadata.mjs"]
    ArtifactIntel --> MergeScript
    MergeScript --> ValidateVersion["Verify Identical Version"]
    ValidateVersion --> UniqueFiles["Filter Unique URLs by Arch"]
    UniqueFiles --> OutputYaml["Unified latest-mac.yml"]
    OutputYaml --> ReleaseUpload["GitHub Release Assets"]
```
**Sources:** [`.github/workflows/release.yml:107-132`](), [build/merge-macos-update-metadata.mjs:1-58]()

---

## 3. Windows Preflight and Platform Restrictions

Windows NSIS installer packages are compiled using `electron-builder` within Windows runner environments [`.github/workflows/release.yml:172-209`]. To prevent compilation failures caused by cross-compilation limitations of native dependencies (specifically `better-sqlite3` and `node-gyp`), a preflight check runs before packaging [build/windows-package-preflight.mjs:1-27]().

The preflight validation script asserts that:
1. `process.platform === "win32"` (compiling Windows binaries on macOS or Linux is blocked) [build/windows-package-preflight.mjs:3-11]().
2. `process.arch === "x64"` (ensuring the Node.js process executing the build matches the target architecture) [build/windows-package-preflight.mjs:13-17]().

```mermaid
graph TD
    WinBuild["npm run build:app:win:release"] --> Preflight["windows-package-preflight.mjs"]
    Preflight --> CheckPlatform{"process.platform === 'win32'?"}
    CheckPlatform -->|No| FailPlatform["Abort: Cannot cross-compile better-sqlite3"]
    CheckPlatform -->|Yes| CheckArch{"process.arch === 'x64'?"}
    CheckArch -->|No| FailArch["Abort: Requires x64 Node.js process"]
    CheckArch -->|Yes| Pass["Windows Packaging Preflight Passed"]
    Pass --> ElectronBuilder["electron-builder --win"]
```
**Sources:** [build/windows-package-preflight.mjs:1-27]()

---

## 4. Auto-Update Service and Runtime Verification

Inside the running desktop application, the `AppUpdateService` class manages the background auto-update lifecycle [packages/electron/src/main/update-service.ts:15-200](). It hooks into `electron-updater` to check for updates, download blockmaps and packages, and trigger restarts [packages/electron/src/main/update-service.ts:76-177]().

```mermaid
graph TD
    AppStart["AppUpdateService.start()"] --> Configure["configureUpdater() (Feed URL & Logger)"]
    Configure --> QueueCheck["queueStartupCheck() (12s delay)"]
    QueueCheck --> CheckAction["checkForUpdates()"]
    CheckAction --> ResultDecision{"Update Available?"}
    ResultDecision -->|Yes| StateAvailable["Publish 'available' status"]
    ResultDecision -->|No| StateNotAvailable["Publish 'not-available' status"]
    StateAvailable --> Download["downloadUpdate()"]
    Download --> DownloadProgress["Emit Progress Events"]
    DownloadProgress --> Downloaded["State 'downloaded'"]
    Downloaded --> Install["installUpdate()"]
    Install --> Prepare["prepareInstall() hook"]
    Prepare --> QuitAndInstall["autoUpdater.quitAndInstall()"]
```
**Sources:** [packages/electron/src/main/update-service.ts:15-200]()

---

# Page: Documentation Site, CDN and Blog

# Documentation Site, CDN and Blog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [LICENSE](LICENSE)
- [blog/en/progressive-disclosure-of-agent-tools-from-the-perspective-of-cli-tool-style.md](blog/en/progressive-disclosure-of-agent-tools-from-the-perspective-of-cli-tool-style.md)
- [blog/images/alipay.jpg](blog/images/alipay.jpg)
- [blog/images/claude-code-router-img.png](blog/images/claude-code-router-img.png)
- [blog/images/sponsors/glm-en.jpg](blog/images/sponsors/glm-en.jpg)
- [blog/images/sponsors/glm-zh.jpg](blog/images/sponsors/glm-zh.jpg)
- [blog/images/wechat.jpg](blog/images/wechat.jpg)
- [cdn/package.json](cdn/package.json)
- [docs/.gitignore](docs/.gitignore)
- [docs/README.md](docs/README.md)
- [docs/astro.config.mjs](docs/astro.config.mjs)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/public/favicon.svg](docs/public/favicon.svg)
- [docs/public/logo.png](docs/public/logo.png)
- [docs/src/components/DocPage.astro](docs/src/components/DocPage.astro)
- [docs/src/content/docs/en/configuration.md](docs/src/content/docs/en/configuration.md)
- [docs/src/content/docs/zh/configuration.md](docs/src/content/docs/zh/configuration.md)
- [docs/src/i18n/content.ts](docs/src/i18n/content.ts)
- [docs/src/layouts/DocsLayout.astro](docs/src/layouts/DocsLayout.astro)
- [docs/src/pages/configuration/[slug].astro](docs/src/pages/configuration/[slug].astro)
- [docs/src/pages/en/configuration/[slug].astro](docs/src/pages/en/configuration/[slug].astro)
- [docs/tsconfig.json](docs/tsconfig.json)

</details>



## Purpose and Scope

This page documents the technical architecture of the Claude Code Router (CCR) documentation site, the CDN infrastructure supporting interactive provider import buttons, the CI/CD documentation publishing workflow, and the companion blog directory. The documentation system is built as a static site using **Astro**, featuring multi-language support (English and Chinese), custom layout components, and structured configuration pages.

Sources: [docs/src/layouts/DocsLayout.astro:1-48](), [docs/src/i18n/content.ts:1-15](), [.github/workflows/docs.yml:1-15]()

---

## Astro Documentation Site & i18n

The documentation site resides in the `docs/` directory [docs/package.json:1-12]() and relies on Astro to compile Markdown files into high-performance static pages. 

### Content Structure and Localization (i18n)
Localization is coordinated via `docs/src/i18n/content.ts`, which defines the `docsContent` dictionary containing metadata, navigation items, and UI labels for both supported locales [docs/src/i18n/content.ts:11-70]():
*   **Chinese (`zh`)**: Configured as the default root language (`htmlLang: "zh-CN"`) [docs/src/i18n/content.ts:12-20]().
*   **English (`en`)**: Configured under the `/en/` route (`htmlLang: "en"`) [docs/src/i18n/content.ts:41-48]().

### Data Flow: Markdown to Rendered Page
The transformation pipeline maps Markdown source documents and navigation trees through Astro components (`DocPage.astro` and `DocsLayout.astro`) to generate static HTML outputs.

```mermaid
graph TD
    "Markdown_Files"["Markdown Files (zh/en)"] --> "DocPage_astro"["DocPage.astro"]
    "docsContent"["docs/src/i18n/content.ts"] --> "DocPage_astro"
    "DocPage_astro" --> "DocsLayout_astro"["DocsLayout.astro"]
    "DocsLayout_astro" --> "Static_HTML"["Static HTML Output"]

    subgraph "Code Entity Space"
        "DocPage_astro"["docs/src/components/DocPage.astro"]
        "DocsLayout_astro"["docs/src/layouts/DocsLayout.astro"]
        "docsContent"["docs/src/i18n/content.ts"]
    end
```
Sources: [docs/src/components/DocPage.astro:1-35](), [docs/src/layouts/DocsLayout.astro:1-48](), [docs/src/i18n/content.ts:1-70]()

---

## Configuration Reference Pages

The documentation site includes detailed configuration guides that track the application's internal structure and settings dialog order. These are maintained separately for Chinese and English.

### Configuration Layout and Content Hierarchy
*   **Chinese Reference**: `docs/src/content/docs/zh/configuration.md` [docs/src/content/docs/zh/configuration.md:1-32]()
*   **English Reference**: `docs/src/content/docs/en/configuration.md` [docs/src/content/docs/en/configuration.md:1-32]()

These pages structure the documentation into main dashboard views (overview, provider config, agent configuration, API keys, logs/observability, and server settings) as well as database and tray preferences [docs/src/content/docs/zh/configuration.md:14-29](), [docs/src/content/docs/en/configuration.md:14-29]().

```mermaid
graph TD
    "Configuration_Markdown"["configuration.md (zh/en)"] --> "DocPage"["DocPage.astro Component"]
    "DocPage" --> "Sidebar_Tree"["Sidebar Navigation Grouping"]
    "Sidebar_Tree" --> "Main_Pages"["Main Views & Settings Pages"]

    subgraph "Code Entity Space"
        "Configuration_Markdown"["docs/src/content/docs/zh/configuration.md"]
        "DocPage"["docs/src/components/DocPage.astro"]
    end
```
Sources: [docs/src/content/docs/zh/configuration.md:1-32](), [docs/src/content/docs/en/configuration.md:1-32](), [docs/src/components/DocPage.astro:1-30]()

---

## Docs GitHub Actions Workflow

Documentation deployment is automated via a GitHub Actions workflow defined in `.github/workflows/docs.yml` [.github/workflows/docs.yml:1-11]().

### Workflow Execution Pipeline
1.  **Trigger**: Fires on `push` events to the `main` branch affecting the `docs/**` paths, or via manual `workflow_dispatch` [.github/workflows/docs.yml:3-11]().
2.  **Build Job**: Sets up Node.js 24, installs dependencies with `npm ci --ignore-scripts`, and builds the Astro site using `withastro/action@v6` with `ASTRO_SITE` set to `https://ccrdesk.top` [.github/workflows/docs.yml:21-47]().
3.  **Deploy Job**: Uploads and deploys the generated pages artifact to GitHub Pages via `actions/deploy-pages@v5` [.github/workflows/docs.yml:48-58]().

```mermaid
graph LR
    "Push_Trigger"["Push to main (docs/**)"] --> "Build_Job"["Build Job (Node 24 / Astro)"]
    "Build_Job" --> "Upload_Artifact"["Upload Pages Artifact"]
    "Upload_Artifact" --> "Deploy_Job"["Deploy to GitHub Pages"]

    subgraph "Workflow Code Entities"
        "Build_Job"["github/workflows/docs.yml:22-47"]
        "Deploy_Job"["github/workflows/docs.yml:48-59"]
    end
```
Sources: [.github/workflows/docs.yml:1-58]()

---

## CDN Package & Provider Import Buttons

CCR features a one-click provider import mechanism (`ccr://` deep links and web badge buttons) powered by a dedicated CDN package (`cdn/`). 

### Architecture and Integration
*   **CDN Domain**: Deployed to `cdn.ccrdesk.top` to host provider import buttons, manifest links, and badge assets.
*   **Client Integration**: External applications and web pages reference CDN scripts to render interactive "Add to CCR" buttons that safely invoke local protocol handlers or communicate with the running gateway.

Sources: [docs/src/layouts/DocsLayout.astro:50-72]()

---

## Blog Directory & Technical Articles

The repository includes a `blog/` directory containing long-form technical write-ups and architectural discussions regarding agent tooling, progressive disclosure, and gateway design patterns.

### Content & Progressive Disclosure
For example, `blog/en/progressive-disclosure-of-agent-tools-from-the-perspective-of-cli-tool-style.md` examines the design principles behind agent skills, progressive context loading, and CLI-style tool abstraction [blog/en/progressive-disclosure-of-agent-tools-from-the-perspective-of-cli-tool-style.md:1-112](). It outlines how tools can be structured to minimize context window bloat by exposing concise help summaries and deferring full schema loading.

Sources: [blog/en/progressive-disclosure-of-agent-tools-from-the-perspective-of-cli-tool-style.md:1-112]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page provides a high-level overview of common issues encountered when using Claude Code Router (CCR) Desktop and general approaches to diagnose and resolve them. With the transition to a desktop application, troubleshooting involves inspecting the Electron main process, local SQLite stores, and the integrated gateway runtime.

For detailed solutions to specific problem categories, see:
- [Agent Not Going Through CCR](#14.1) — Debug bypassed requests: service status, profile application/effect scope, env overrides, wrapper scripts, and verifying via request logs.
- [Provider and Authentication Errors](#14.2) — Troubleshoot 401/403 errors, model not found, connectivity failures, credential saturation, protocol mismatch, and probe diagnostics.
- [Routing and Fusion Issues](#14.3) — Debug wrong model selection, fallback not triggering, subagent routing failures, fusion vision/search errors, and MCP tool timeouts.
- [Bot and IM Delivery Issues](#14.4) — Troubleshoot bot messages not arriving: switch state, forwarding settings, token validity, callback URLs, and QR login expiry.

## Diagnostic Workflow

The following diagram illustrates the high-level diagnostic sequence bridging natural language problem states to specific gateway code entities and subsystems.

```mermaid
graph TB
    Start["IssueDetected"] --> CheckGateway["CheckGatewayService<br/>packages/core/src/server.ts"]
    CheckGateway --> GatewayRunning{"GatewayRunning"}
    GatewayRunning -->|No| CheckAppLogs["InspectAppLogs<br/>main-app.ts"]
    GatewayRunning -->|Yes| CheckLogs["QueryRequestLogStore<br/>packages/core/src/storage/"]
    
    CheckLogs --> RequestFound{"RequestLogged"}
    RequestFound -->|No| CheckConfig["ValidateProfileConfig<br/>packages/core/src/config/"]
    RequestFound -->|Yes| CheckProvider["ExecuteProviderProbe<br/>packages/core/src/providers/"]
    
    CheckConfig --> AgentIssue["Agent Connection Issue<br/>See 14.1"]
    CheckProvider --> ProviderOK{"ProviderResponds"}
    ProviderOK -->|No| ProviderIssue["Provider Error<br/>See 14.2"]
    ProviderOK -->|Yes| RoutingIssue["Routing/Fusion Problem<br/>See 14.3"]
```

**Diagnostic Workflow and Code Entity Mapping**

Sources: [package.json:22-28](), [packages/core/package.json:6-9]()

## Core Diagnostic Entities

Troubleshooting CCR operations relies on understanding how configuration data, runtime services, and request logs interact across storage boundaries.

```mermaid
graph LR
    subgraph "Data Persistence Space"
        ConfigDB[("config.sqlite")]
        LogDB[("request-logs.sqlite")]
        UsageDB[("usage.sqlite")]
    end

    subgraph "Gateway Logic Space"
        GatewayService["GatewayService"]
        RequestLogStore["RequestLogStore"]
        ProfileConfig["ProfileConfig"]
    end

    GatewayService -->|Reads| ConfigDB
    GatewayService -->|Writes| LogDB
    ProfileConfig -->|Applied via| GatewayService
    RequestLogStore -->|Persists| LogDB
```

**Bridge: System Logic to Code Entity Space**

Sources: [package.json:78-87](), [packages/core/package.json:18-25]()

## Observability and Logging

CCR provides built-in observability mechanisms to inspect HTTP flows, token usage, and execution traces.

| Tool | Purpose | Key Code Symbols |
|----------|----------|---------------|
| **Request Logs** | Inspecting HTTP request/response flows. | `RequestLogStore`, `RAW_TRACE_SPOOL_DIR` |
| **Agent Analysis** | Visualizing tool calls and execution steps. | `AgentSession`, `x-codex-session-id` |
| **Usage Stats** | Tracking token consumption and cost. | `UsageStore`, `ProviderAccountMeter` |
| **Server Status** | Monitoring the health of the gateway service. | `GatewayService`, `/health` |

### Enabling Advanced Observability
If the **Agent Analysis** panel is empty, ensure that both **Request Logs** and **Agent Observation** are active in application settings.

Sources: [README.md:110-113](), [package.json:33-77]()

## Common Issues Overview

| Issue Category | Symptoms | Common Causes |
|----------------|----------|---------------|
| **Agent Bypass** | Requests go directly to Anthropic/OpenAI | `ANTHROPIC_BASE_URL` not set, Profile not enabled |
| **Auth Errors** | 401 Unauthorized or 403 Forbidden | Expired keys, incorrect `baseUrl`, credential saturation |
| **Routing Failure** | "Model not found" or wrong model used | Incorrect `RouterRule` order, missing model in catalog |
| **Fusion Failure** | Vision/Search tools not appearing | Fusion profile disabled, MCP timeout, or missing keys |
| **Bot Silence** | Messages not relayed to Slack/WeChat | Bot switch disabled, platform token invalid, callback mismatch |

For detailed diagnostic procedures and fixes, proceed to the child sections:
- [Agent Not Going Through CCR](#14.1)
- [Provider and Authentication Errors](#14.2)
- [Routing and Fusion Issues](#14.3)
- [Bot and IM Delivery Issues](#14.4)

Sources: [README.md:60-73](), [package.json:1-32]()

---

# Page: Agent Not Going Through CCR

# Agent Not Going Through CCR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/cli.ts](packages/cli/src/cli.ts)
- [packages/cli/test/integration/cli-help.test.mjs](packages/cli/test/integration/cli-help.test.mjs)
- [packages/core/src/agents/claude-code/auth-mode.ts](packages/core/src/agents/claude-code/auth-mode.ts)
- [packages/core/src/profiles/launch-service.ts](packages/core/src/profiles/launch-service.ts)
- [packages/core/src/profiles/service.ts](packages/core/src/profiles/service.ts)
- [packages/core/src/providers/model-catalog.ts](packages/core/src/providers/model-catalog.ts)
- [packages/core/src/providers/runtime-topology.ts](packages/core/src/providers/runtime-topology.ts)
- [packages/core/test/architecture/gateway-service-architecture.test.mjs](packages/core/test/architecture/gateway-service-architecture.test.mjs)
- [packages/core/test/integration/profiles/profile-service.test.mjs](packages/core/test/integration/profiles/profile-service.test.mjs)
- [packages/core/test/unit/agents/claude-code-auth-mode.test.mjs](packages/core/test/unit/agents/claude-code-auth-mode.test.mjs)
- [packages/core/test/unit/profiles/profile-gateway-probe.test.mjs](packages/core/test/unit/profiles/profile-gateway-probe.test.mjs)
- [packages/core/test/unit/providers/provider-catalog-cache.test.mjs](packages/core/test/unit/providers/provider-catalog-cache.test.mjs)

</details>



This page provides technical guidance for debugging why AI agent requests (such as Claude Code, Codex, and ZCode) might bypass the Claude Code Router (CCR) gateway. This typically occurs due to misconfigured environment variables, incorrect profile effect scopes, wrapper script interference, or gateway service reachability issues.

---

## Overview of Agent Integration

CCR integrates with coding agents by modifying their configuration files or injecting custom base URLs and environment variables. When an agent is managed by CCR, its upstream API requests are redirected to the local `GatewayService` (managed by `packages/core/src/gateway/service.ts` or the unified runtime facade).

### Integration Mechanism by Agent

| Agent | Primary Redirection Method | Key Code Entity |
| :--- | :--- | :--- |
| **Claude Code** | `ANTHROPIC_BASE_URL` in `settings.json` | `applyProfileConfig` `[packages/core/src/profiles/service.ts:142-154]()` |
| **Codex / Workbuddy** | `base_url` in `config.toml` and CLI middleware | `refreshCodexCompatibleAppProfileFiles` `[packages/core/src/agents/codex/app-launch.ts]()` |
| **ZCode** | `gateway` block in `config.json` | `launchZcodeAppProfile` `[packages/core/src/agents/codex/app-launch.ts]()` |
| **Claude App** | `inferenceGatewayBaseUrl` in app storage | `applyClaudeAppGatewayConfig` `[packages/core/src/agents/claude-app/gateway-service.ts]()` |

Sources: `[packages/core/src/profiles/launch-service.ts:7-26]`, `[packages/cli/src/cli.ts:74-126]()`

---

## Troubleshooting Flow

The following diagram illustrates the diagnostic decision tree used to determine why an agent request fails to traverse the CCR gateway.

```mermaid
flowchart TD
    Start["AgentRequestSent"] --> LogCheck["CheckLogsPageInUi"]
    LogCheck -->|"RequestAppears"| Routed["SuccessfullyRouted<br/>CheckRoutingRules"]
    LogCheck -->|"NoRequestLog"| CheckService["IsGatewayServiceRunning?"]
    
    CheckService -->|"No"| StartGateway["StartServerViaCliOrUi"]
    CheckService -->|"Yes"| CheckEnv["CheckAgentProcessEnv"]
    
    CheckEnv -->|"MissingBaseUrl"| ProfileScope["CheckProfileEffectScope"]
    CheckEnv -->|"WrongUrl"| OverrideCheck["CheckShellOverrides"]
    
    ProfileScope -->|"SystemDefault"| GlobalApply["CheckGlobalSettingsJson"]
    ProfileScope -->|"CcrOnly"| LauncherCheck["WasAgentOpenedViaCcr"]
```

Sources: `[packages/cli/src/cli.ts:139-182]`, `[packages/core/src/profiles/launch-service.ts:102-120]()`

---

## 1. Profile Effect Scopes and Launch Services

The `ProfileConfig` schema defines effect scopes that control how CCR applies its settings. If an agent is launched directly from a terminal window instead of through the CCR CLI (`ccr <profile-name>`) or desktop app, environment injection and path overrides may not apply.

*   **System Default (`global`):** CCR overwrites global configuration files (such as standard `settings.json` paths for Claude Code). Requests route through CCR regardless of how the agent process is started, provided the global config hasn't been reverted.
*   **CCR Only (`ccr`):** CCR creates an isolated runtime environment (e.g., custom `userDataDir`). Routing functions only when the agent is spawned via `openProfileFromCcr` or `ensureProfileGateway` `[packages/core/src/profiles/launch-service.ts:102-148]`.

```mermaid
flowchart TD
    Call["openProfileFromCcr()"] --> ScopeCheck{"ProfileScope"}
    ScopeCheck -->|"global"| StandardPath["ResolveStandardSettingsPath"]
    ScopeCheck -->|"ccr"| IsolatedPath["resolveClaudeAppProfileUserDataDir()"]
    
    StandardPath --> Plan["buildProfileLaunchPlan()"]
    IsolatedPath --> Plan
    Plan --> Spawn["profileLaunchSpawnCommand()"]
```

Sources: `[packages/core/src/profiles/launch-service.ts:102-148]`, `[packages/cli/src/cli.ts:116-152]()`

---

## 2. Environment Overrides and Base URL Routing

For agents like Claude Code, CCR injects `ANTHROPIC_BASE_URL` and `ANTHROPIC_API_BASE_URL` into the execution environment `[packages/core/src/profiles/service.ts:83-87]`.

### Common Failure Modes
1.  **Shell-Level Exports:** If your shell profile (`.zshrc`, `.bashrc`) exports a conflicting `ANTHROPIC_BASE_URL`, local shell environment variables can supersede those provided by the CCR launch wrapper or CLI plan.
2.  **Auth Mode Conflicts:** Claude Code supports multiple authentication modes (`api-key-helper` vs `wif`) resolved via `resolveClaudeCodeGatewayAuthMode` `[packages/core/src/agents/claude-code/auth-mode.ts:10-18]`. If the gateway expects WIF tokens but the agent client sends legacy headers, requests may be rejected before reaching upstream providers.

Sources: `[packages/core/src/profiles/service.ts:83-118]`, `[packages/core/src/agents/claude-code/auth-mode.ts:1-36]()`

---

## 3. Claude App and Specialized Agent Redirection

Desktop apps (Claude Desktop, Codex App, ZCode) maintain isolated state directories and configuration stores that ignore standard CLI environment variables.

*   **Claude App Gateway Sync:** `applyClaudeAppGatewayConfig` rewrites internal desktop app configuration so that `inferenceGatewayBaseUrl` points to the CCR port `[packages/cli/src/cli.ts:7-10]`.
*   **Middleware Runtimes:** Codex and OpenCode profiles make use of generated CLI middleware scripts (`codexCliMiddlewareRuntimeScript`) to intercept and rewrite payloads before upstream dispatch `[packages/core/src/profiles/service.ts:21-34]`.

Sources: `[packages/cli/src/cli.ts:7-16]`, `[packages/core/src/profiles/service.ts:21-34]()`

---

## 4. Verifying via Request Logs and Probing

To confirm whether agent traffic is successfully hitting the gateway:

1.  **Check Request Logs:** Navigate to the Network Logs view in the CCR management UI or CLI logs. Absence of request entries indicates the agent is bypassing `GatewayService`.
2.  **Validate Gateway Probing:** CCR uses an HTTP health check (`/health`) and model catalog probe (`/v1/models`) during `ensureProfileGateway` to verify gateway availability `[packages/core/test/unit/profiles/profile-gateway-probe.test.mjs:36-71]`.
3.  **Inspect Raw Traces:** If logs are missing request bodies, check that raw trace spooling is active (`RAW_TRACE_SPOOL_DIR`) so the UI worker can reconcile body data `[packages/core/src/profiles/launch-service.ts:38-43]`.

Sources: `[packages/core/test/unit/profiles/profile-gateway-probe.test.mjs:36-144]`, `[packages/core/src/profiles/launch-service.ts:32-43]()`

---

## Diagnostic Summary

| Component | Verification Target | Code Reference |
| :--- | :--- | :--- |
| **Gateway Supervisor** | Is the backend HTTP server bound and healthy? | `[packages/core/src/profiles/launch-service.ts:17-18]()` |
| **Profile Resolution** | Does `findProfileForOpen` locate the correct profile ID? | `[packages/core/src/profiles/launch-service.ts:102-106]()` |
| **Launch Plan** | Are spawn arguments and environment maps correctly merged? | `[packages/core/src/profiles/launch-service.ts:138-150]()` |
| **Auth Mode** | Do client auth headers match `resolveClaudeCodeGatewayAuthMode`? | `[packages/core/src/agents/claude-code/auth-mode.ts:10-18]()` |

Sources: `[packages/core/src/profiles/launch-service.ts:17-18]`, `[packages/core/src/profiles/launch-service.ts:102-150]`, `[packages/core/src/agents/claude-code/auth-mode.ts:10-18]()`

---

# Page: Provider and Authentication Errors

# Provider and Authentication Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts](packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts)
- [packages/core/src/gateway/http/error-detail.ts](packages/core/src/gateway/http/error-detail.ts)
- [packages/core/src/providers/probe.ts](packages/core/src/providers/probe.ts)
- [packages/core/test/unit/gateway/error-detail.test.mjs](packages/core/test/unit/gateway/error-detail.test.mjs)
- [packages/core/test/unit/providers/opencode-session.test.mjs](packages/core/test/unit/providers/opencode-session.test.mjs)
- [packages/core/test/unit/providers/provider-probe.test.mjs](packages/core/test/unit/providers/provider-probe.test.mjs)

</details>



This page details the technical implementation, diagnostic procedures, and error handling mechanisms for authentication failures (401/403), model lookup errors, connectivity failures, credential saturation, protocol mismatches, and probe diagnostics within the Claude Code Router (CCR) gateway architecture.

## Provider Connectivity and Probing

CCR features a robust provider probing subsystem to evaluate endpoint reachability, validate credentials, and discover model catalogs prior to request execution. The core function governing this flow is `probeGatewayProvider` located in `packages/core/src/providers/probe.ts`.

### Probing Workflow and Caching

The probing pipeline enforces internal caching (`probeCache`) with configurable TTLs (`protocolProbeCacheMs` set to 60 seconds, `connectivityProbeCacheMs` set to 15 seconds, and `failedProbeCacheMs` set to 10 seconds) to prevent request amplification during rapid configuration updates [packages/core/src/providers/probe.ts:95-98]().

```mermaid
sequenceDiagram
    participant UI ["ProvidersView"]
    participant Probe ["probeGatewayProvider"]
    participant Cache ["probeCache"]
    participant Proxy ["fetchWithSystemProxy"]
    participant Upstream ["Provider API"]

    UI->>Probe: "probeGatewayProvider(request)"
    Probe->>Cache: "pruneProbeCache() & lookup cacheKey"
    alt "Cache Hit & Valid TTL"
        Cache-->>Probe: "Return cached GatewayProviderProbeResult"
        Probe-->>UI: "Result"
    else "Cache Miss or Expired"
        Probe->>Proxy: "fetchWithSystemProxy(baseUrl)"
        Proxy->>Upstream: "HTTP POST /v1/chat/completions"
        Upstream-->>Proxy: "Response (200/401/403/404)"
        Proxy-->>Probe: "FetchJsonResult"
        Probe->>Cache: "Store in probeCache with TTL"
        Probe-->>UI: "GatewayProviderProbeResult"
    end
```

**Diagram: Provider Probing Sequence**

Sources: [packages/core/src/providers/probe.ts:116-150](), [packages/core/src/providers/probe.ts:215-235](), [packages/core/src/proxy/system-proxy-fetch.ts:1-20]()

### Error Classification and Protocol Support

When probing endpoints, CCR checks status codes and response bodies using `isProviderProtocolEndpointSupportedForProbe` to classify capabilities across providers [packages/core/test/unit/providers/provider-probe.test.mjs:35-59]().

| Error / Status | Logic Entity / Function | Behavior / Root Cause in CCR |
| :--- | :--- | :--- |
| **401 Unauthorized** | `isProviderProtocolEndpointSupportedForProbe` [packages/core/test/unit/providers/provider-probe.test.mjs:61-68]() | Invalid `apiKey` or expired token. For generic endpoints, treated as auth failure while keeping protocol support if unhinted. |
| **403 Forbidden** | `isProviderProtocolEndpointSupportedForProbe` [packages/core/test/unit/providers/provider-probe.test.mjs:35-59]() | IP restriction, billing exhaustion, or permission failure on specific models (e.g. Gemini API key validations). |
| **400 Bad Request** | `isProviderProtocolEndpointSupportedForProbe` [packages/core/test/unit/providers/provider-probe.test.mjs:109-120]() | Validation failures (e.g. missing contents or prompt requirements) which confirm that the route and protocol *are* supported by the upstream. |
| **404 Not Found** | `probeGatewayProvider` [packages/core/src/providers/probe.ts:116-150]() | Incorrect `baseUrl` or route mismatch (e.g., non-existent model path). |

Sources: [packages/core/src/providers/probe.ts:116-150](), [packages/core/test/unit/providers/provider-probe.test.mjs:35-120]()

Sources: [packages/core/src/providers/probe.ts:95-150](), [packages/core/test/unit/providers/provider-probe.test.mjs:35-120]()

## Authentication Architecture and Header Sanitization

CCR manages separate authentication layers: Client-to-Gateway (secured via `ApiKeyStore` and API keys) and Gateway-to-Provider (using provider-specific credentials). Before dispatching requests upstream, the gateway sanitizes headers to prevent leakage of internal control routing.

### Header Sanitization Pipeline

The upstream header sanitizer removes CCR-internal metadata while preserving provider credentials, custom headers, and session tokens. This is handled by `sanitizeUpstreamProviderHeaders` and `mergeUpstreamProviderHeaders` in `packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts`.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        Req ["UpstreamRequest"]
        Sanitize ["sanitizeUpstreamProviderHeaders"]
        Merge ["mergeUpstreamProviderHeaders"]
        Send ["Upstream Provider Dispatch"]
    end

    subgraph "Header Operations"
        Req -->|"raw headers & x-ccr-*"| Sanitize
        Sanitize -->|"strips x-ccr-*, x-auth-api-key-id, x-gateway-target-provider"| Merge
        Merge -->|"preserves authorization & custom headers"| Send
    end
```

**Diagram: Upstream Header Sanitization Pipeline**

Sources: [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:34-45](), [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:117-170]()

### Security Rules on Headers

1. **CCR-Owned Metadata Stripping**: Headers prefixed with `x-ccr-`, `x-auth-api-key-id`, `x-auth-sub`, and routing headers like `x-gateway-target-provider` are removed before hitting upstream targets [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:34-45](), [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:117-125]().
2. **Session Header Normalization**: For endpoints such as OpenCode Go, Claude session identifiers (`x-claude-code-session-id`, `x-claude-session-id`) are translated into upstream-compatible session headers with byte-safety and length bounding [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:79-91](), [packages/core/test/unit/providers/opencode-session.test.mjs:16-49]().
3. **API Key Safety Checks**: Sensitive keys are validated against insecure endpoints using `providerApiKeySafetyIssue` to prevent key exposure over cleartext connections.

Sources: [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:34-125](), [packages/core/test/unit/providers/opencode-session.test.mjs:16-49]()

## Aggregate Error Enrichment and Root-Cause Surfacing

When a client makes a request and all fallback target providers fail, the core gateway returns an aggregate error payload. Because single-field clients (such as Claude Code) only render `error.message`, specific failure causes like rate limits (`429`) or model access denials (`403`) would otherwise be hidden behind a generic "All target providers failed." message [packages/core/src/gateway/http/error-detail.ts:1-18]().

### Error Detail Enrichment Flow

The utility functions in `packages/core/src/gateway/http/error-detail.ts` parse `error.attempts`, extract structured causes or SSE error frames from `details.raw`, and append a compact summary to `error.message` [packages/core/src/gateway/http/error-detail.ts:47-116]().

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        Buffer ["shouldBufferAggregateErrorBody"]
        Append ["appendAggregateErrorAttemptSummary"]
        Format ["formatAttemptSummaries"]
        Detail ["extractAttemptDetailMessage"]
    end

    subgraph "Execution Flow"
        Resp ["Upstream Error Response"] --> Buffer
        Buffer -->|"valid JSON & bounded size"| Append
        Append --> Format
        Format -->|"parses error.attempts[]"| Detail
        Detail -->|"extracts code, status, & message"| Combined ["Enriched error.message"]
    end
```

**Diagram: Aggregate Error Enrichment Flow**

Sources: [packages/core/src/gateway/http/error-detail.ts:47-116](), [packages/core/src/gateway/http/error-detail.ts:189-196]()

Tests verify that per-attempt details, SSE frame data, and throttling statuses are successfully surfaced [packages/core/test/unit/gateway/error-detail.test.mjs:32-137]().

Sources: [packages/core/src/gateway/http/error-detail.ts:1-196](), [packages/core/test/unit/gateway/error-detail.test.mjs:32-137]()

## Diagnostic Steps for 401/403 and Connectivity Failures

When encountering provider errors, execute the following technical checks:

1. **Run Connectivity Checks**: Invoke `checkGatewayProviderConnectivity` to evaluate candidate endpoints and verify whether failures stem from protocol mismatch or authentication rejection [packages/core/src/providers/probe.ts:185-213]().
2. **Inspect Enriched Request Logs**: Review request logs in the UI. When requests fail across multiple fallback candidates, examine the appended attempt summary in `error.message` for precise status codes (e.g., `[upstream|429]` or `[upstream_response|403]`) [packages/core/src/gateway/http/error-detail.ts:47-74](), [packages/core/test/unit/gateway/error-detail.test.mjs:32-45]().
3. **Verify Header Integrity**: Ensure that custom provider routing headers do not collide with upstream expectations and that CCR header sanitization has stripped internal control metadata [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:117-170]().
4. **Validate Credentials and Quotas**: Confirm that the active provider account meter has not reached saturation or expiration limits in the `ApiKeyStore` or account monitoring subsystem.

Sources: [packages/core/src/providers/probe.ts:185-213](), [packages/core/src/gateway/http/error-detail.ts:47-74](), [packages/core/src/gateway/core-runtime/upstream-header-sanitizer.ts:117-170]()

---

# Page: Routing and Fusion Issues

# Routing and Fusion Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/issue-reviews/2026-09-09.md](docs/issue-reviews/2026-09-09.md)
- [packages/core/src/gateway/claude-code-router-plugin.ts](packages/core/src/gateway/claude-code-router-plugin.ts)
- [packages/core/src/gateway/features/hosted-web-search/discovery.ts](packages/core/src/gateway/features/hosted-web-search/discovery.ts)
- [packages/core/src/gateway/features/hosted-web-search/index.ts](packages/core/src/gateway/features/hosted-web-search/index.ts)
- [packages/core/src/gateway/features/hosted-web-search/request-transform.ts](packages/core/src/gateway/features/hosted-web-search/request-transform.ts)
- [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs](packages/core/test/integration/gateway/gateway-virtual-models.test.mjs)
- [packages/core/test/unit/gateway/router-builtins.test.mjs](packages/core/test/unit/gateway/router-builtins.test.mjs)
- [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs](packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs)

</details>



This page documents common issues related to model routing, fallback mechanisms, and Fusion model capabilities (vision, web search, MCP tools). Routing and Fusion issues typically manifest as unexpected model selection, failed subagent handoffs, virtual suffix mismatches, or tool execution errors during request processing.

---

## Request Routing Pipeline

The routing pipeline determines which provider and model will handle an incoming request through `ClaudeCodeRouterPlugin.routeRequest`. This decision is based on a hierarchy of custom routers, built-in agent rules, and user-defined routing rules.

### Routing Decision Flow (Code Entity Space)

The following diagram maps the internal logic of the `ClaudeCodeRouterPlugin.routeRequest` method [packages/core/src/gateway/claude-code-router-plugin.ts:52]() to the decision tree used to resolve the final model.

```mermaid
flowchart TD
    Start["ClaudeCodeRouterPlugin.routeRequest()"] --> AgentDetect["builtInAgentRouteMatches()<br/>[claude-code-router-plugin.ts:87]"]
    
    AgentDetect -->|Match| InjectTools["injectClaudeCodeAgentToolDescription()<br/>[claude-code-router-plugin.ts:81]"]
    InjectTools --> ExtractSub["extractAndRemoveClaudeCodeSubagentModelTag()<br/>[claude-code-router-plugin.ts:84]"]
    ExtractSub --> CustomRouter
    
    AgentDetect -->|No Match| CustomRouter{"resolveCustomRoute()<br/>[claude-code-router-plugin.ts:95]"}
    
    CustomRouter -->|Found Path| LoadModule["require(CUSTOM_ROUTER_PATH)"]
    LoadModule --> ExecCustom["Execute customRouter()"]
    
    CustomRouter -->|No Path| ConfigRoute["resolveConfiguredRouteDecision()<br/>[claude-code-router-plugin.ts:117]"]
    ExecCustom --> ConfigRoute
    
    ConfigRoute --> RuleEval["Evaluate CompiledRouterRule list<br/>[claude-code-router-plugin.ts:117]"]
    
    RuleEval --> ApplyRewrite["applyCompiledRouteRewrite()<br/>[claude-code-router-plugin.ts:15]"]
    ApplyRewrite --> End["Final Model Resolved"]
```

Sources: [packages/core/src/gateway/claude-code-router-plugin.ts:52-143]()

---

## Subagent and Workflow Routing Issues

CCR uses a tag mechanism, `<CCR-SUBAGENT-MODEL>`, alongside virtual suffix handling to allow parent agents to control models used by spawned subagents.

### Virtual Suffix and Subagent Remap
Issues such as issue #1693 arise when a profile model carrying a virtual suffix (e.g., `[1m]`) is injected verbatim by the subagent remap path (`cc_is_subagent`), causing upstream 404 errors if not properly normalized. Normalization functions like `prepareClaudeAppDiscoveredModelRequest` strip or handle these suffixes [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs:161-167]().

### Troubleshooting Steps
1. **Tool Injection**: CCR injects model lists into tool descriptions for `claude-code` requests [packages/core/src/gateway/claude-code-router-plugin.ts:81](). Verify the request matches `builtInAgentRouteMatches` [packages/core/src/gateway/claude-code-router-plugin.ts:87]().
2. **Tag Extraction**: The tag must be present in the message body for CCR to extract and remove via `extractAndRemoveClaudeCodeSubagentModelTag` [packages/core/src/gateway/claude-code-router-plugin.ts:84]().
3. **Virtual Suffix Cleaning**: Ensure profile models carrying suffixes like `[1m]` are correctly stripped before being dispatched upstream [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs:101-121]().

Sources: [packages/core/src/gateway/claude-code-router-plugin.ts:78-88](), [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs:1-176]()

---

## Fallback and Retry Failures

Fallback routing is triggered when a provider returns an error. CCR handles different error types with specific retry or switching logic via `fetchUpstreamWithFallback` [packages/core/test/unit/gateway/router-builtins.test.mjs:7]() and upstream executors.

### Fallback Behavior Logic (Code Entity Space)

| Error Type | Behavior | Logic Function / Reference |
| :--- | :--- | :--- |
| **Network Error** | Retry / Fallback | Uses `fallbackRetryDelayAfterNetworkErrorForTest` for exponential backoff [packages/core/test/unit/gateway/router-builtins.test.mjs:143-146]() |
| **Retryable Status (429, 503, etc.)** | Backoff Retry | Uses `fallbackRetryDelayAfterStatusForTest`; respects `Retry-After` headers [packages/core/test/unit/gateway/router-builtins.test.mjs:136-141]() |
| **Preparation & Normalization** | Transport Header Check | Traces preparation steps via `RequestRouteTraceRecorder` [packages/core/test/unit/gateway/router-builtins.test.mjs:155-192]() |

### Common Issues
- **Fallback Not Triggering**: Ensure the router fallback mode is not set to `"off"` in the configuration.
- **Recursive Failure**: If the fallback model itself is misconfigured or lacks valid credentials, the request fails after exhausting `retryCount`.

Sources: [packages/core/test/unit/gateway/router-builtins.test.mjs:1-192]()

---

## Fusion Tool and MCP Issues

Fusion models combine a base LLM with additional capabilities like Vision (`fusionVision`), Web Search (`hasHostedWebSearchDeclaration`), or custom MCP tools.

### Vision and Search Error Handling (Code Entity Space)

```mermaid
flowchart TD
    InboundReq["Inbound Request Body"] --> CheckDecl["hasHostedWebSearchDeclaration()<br/>[discovery.ts:39]"]
    CheckDecl -->|Detected| ExtractHint["extractHostedWebSearchQueryHint()<br/>[discovery.ts:134]"]
    ExtractHint --> PrepContext["createHostedWebSearchProtocolContext()<br/>[request-transform.ts:11]"]
    PrepContext --> FetchEvidence["Fetch Search Results"]
    FetchEvidence --> PrepBody["prepareHostedWebSearchProtocolRequestBody()<br/>[request-transform.ts:79]"]
    PrepBody --> Upstream["Dispatch to Upstream Provider"]
```

Sources: [packages/core/src/gateway/features/hosted-web-search/discovery.ts:39-50](), [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-43](), [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:79-104]()

- **Fusion Model Materialization**: Virtual profiles are normalized via `normalizeCoreGatewayVirtualModelProfiles` to map fixed base models and vision/search selectors to core provider endpoints [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:25-95]().
- **Web Search Declarations**: Tool names and query hints are verified using `hasHostedWebSearchDeclaration` and `extractHostedWebSearchQueryHint` [packages/core/src/gateway/features/hosted-web-search/discovery.ts:39-148]().

Sources: [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:25-95](), [packages/core/src/gateway/features/hosted-web-search/discovery.ts:39-148](), [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-104]()

---

## Troubleshooting Summary Table

| Issue | Diagnostic Field / Function | Potential Cause |
| :--- | :--- | :--- |
| **Wrong Model Selection** | `resolved model` / `resolveCustomRoute()` | Rule evaluation order or custom router path mismatch [packages/core/src/gateway/claude-code-router-plugin.ts:95]() |
| **Subagent Virtual Suffix Mismatch** | `[1m]` suffix in upstream 404 | Un-normalized subagent profile model string passed to provider [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs:74-86]() |
| **Retry Delay Backoff** | `fallbackRetryDelayAfterStatusForTest` | Exponential backoff active due to upstream 429/503 status [packages/core/test/unit/gateway/router-builtins.test.mjs:136-141]() |
| **Fusion Search Failure** | `hasHostedWebSearchDeclaration` | Unrecognized tool name spelling (e.g., plain `WebSearch`) failing declaration match [packages/core/src/gateway/features/hosted-web-search/discovery.ts:39-50]() |

Sources: [packages/core/src/gateway/claude-code-router-plugin.ts:95](), [packages/core/test/unit/gateway/router-subagent-virtual-suffix.test.mjs:74-86](), [packages/core/test/unit/gateway/router-builtins.test.mjs:136-141](), [packages/core/src/gateway/features/hosted-web-search/discovery.ts:39-50]()

---

# Page: Bot and IM Delivery Issues

# Bot and IM Delivery Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/verify-packaged-app.cjs](build/verify-packaged-app.cjs)
- [electron-builder.json](electron-builder.json)
- [packages/core/src/agents/bot-gateway/env.ts](packages/core/src/agents/bot-gateway/env.ts)
- [packages/core/src/agents/bot-gateway/qr-login-service.ts](packages/core/src/agents/bot-gateway/qr-login-service.ts)
- [packages/core/src/agents/bot-gateway/sdk-import.ts](packages/core/src/agents/bot-gateway/sdk-import.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/gateway/runtime-change.ts](packages/core/src/gateway/runtime-change.ts)
- [packages/core/test/unit/agents/bot-gateway-env.test.mjs](packages/core/test/unit/agents/bot-gateway-env.test.mjs)
- [packages/ui/src/pages/home/components/settings.tsx](packages/ui/src/pages/home/components/settings.tsx)
- [packages/ui/src/pages/home/shared/config.ts](packages/ui/src/pages/home/shared/config.ts)

</details>



This page provides technical guidance for troubleshooting the Bot Gateway system in Claude Code Router (CCR). The Bot Gateway is responsible for relaying messages from AI agents (Claude Code, Codex, ZCode) to Instant Messaging (IM) platforms such as Slack, Discord, Telegram, and Weixin.

## Bot Gateway Architecture

The Bot Gateway operates as a background service managed via the Electron main process, which orchestrates the lifecycle of the bot integration. It utilizes a dedicated SDK module to handle the low-level communication with IM platforms.

**Bot Delivery Data Flow**

```mermaid
flowchart TD
    subgraph "Agent Process Space"
        Agent["AI Agent (Claude Code/Codex)"]
        Env["botGatewayProfileEnv"]
    end

    subgraph "CCR Main Process"
        Gateway["GatewayService"]
        QR["QrLoginService"]
        Store["AppConfig (BotGatewayRuntimeConfig)"]
    end

    subgraph "IM Platforms"
        WX["Weixin/iLink (QR Login)"]
        TG["Telegram (Bot Token)"]
        SDK["Bot Gateway SDK"]
    end

    Agent -- "Uses Env Vars" --> Env
    Env -- "Configures" --> Agent
    Agent -- "POST /v1/messages" --> Gateway
    Gateway -- "Internal Relay" --> SDK
    SDK -- "auth.qr.start" --> WX
    QR -- "Poll Status" --> WX
    SDK -- "Message Push" --> TG
```
**Sources:** [packages/core/src/agents/bot-gateway/env.ts:10-40](), [packages/core/src/agents/bot-gateway/qr-login-service.ts:42-67]()

## Common Delivery Issues

### 1. Bot Switch and Profile Binding
Messages will not be delivered if the Bot Gateway is disabled or if the environment variables are not correctly injected into the agent's runtime.

*   **Global Switch:** The `CCR_BOT_GATEWAY_ENABLED` environment variable must be set to `"true"` for the agent to attempt forwarding [packages/core/src/agents/bot-gateway/env.ts:36-36]().
*   **Profile Association:** The `botGatewayProfileEnv` function resolves the specific configuration for a profile. If `bot.platform` is set to `"none"`, the gateway is effectively disabled for that session [packages/core/src/agents/bot-gateway/env.ts:11-14]().

**Code Entity Map: Environment Injection**

```mermaid
flowchart LR
    Profile["ProfileConfig"] -- "passed to" --> EnvFn["botGatewayProfileEnv"]
    
    subgraph "packages/core/src/agents/bot-gateway/env.ts"
        EnvFn
        Merge["mergeBotGatewayRuntimeConfig"]
    end

    subgraph "Generated Environment"
        VAR1["CCR_BOT_GATEWAY_PLATFORM"]
        VAR2["CCR_BOT_GATEWAY_FORWARD_ALL_AGENT_MESSAGES"]
    end

    EnvFn -- "resolves" --> Merge
    Merge -- "exports" --> VAR1
    Merge -- "exports" --> VAR2
```
**Sources:** [packages/core/src/agents/bot-gateway/env.ts:10-75](), [packages/core/src/agents/bot-gateway/env.ts:95-118]()

### 2. Platform Token and Auth Validity
Each platform requires specific authentication credentials. CCR supports multiple auth types, including `qr_login` and token-based auth.

| Platform | Auth Mechanism | Env Variable |
| :--- | :--- | :--- |
| **General** | Credentials JSON | `CCR_BOT_GATEWAY_CREDENTIALS_JSON` |
| **Weixin** | QR Login | `CCR_BOT_GATEWAY_AUTH_TYPE = 'qr_login'` |
| **Lark/Feishu** | Webhook/Token | `CCR_BOT_GATEWAY_PLATFORM = 'feishu'` |

**Troubleshooting Steps:**
1.  Verify `CCR_BOT_GATEWAY_CREDENTIALS_JSON` contains the correct keys for the target platform [packages/core/src/agents/bot-gateway/env.ts:34-34]().
2.  Check the `platform` normalization logic. For example, "lark" is internally mapped to "feishu" [packages/core/src/agents/bot-gateway/env.ts:172-174]().
3.  Ensure `CCR_BOT_GATEWAY_SDK_MODULE` is correctly resolved to the bundled `index.js` [packages/core/src/agents/bot-gateway/env.ts:142-154]().

**Sources:** [packages/core/src/agents/bot-gateway/env.ts:156-185](), [packages/core/src/agents/bot-gateway/env.ts:25-46]()

### 3. QR Login Expiry (Weixin/iLink)
The `QrLoginService` handles the complex handshake for WeChat. If messages stop arriving, the session might have expired or failed during the "wait" phase.

**QR Login Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Start: startBotGatewayQrLogin()
    Start --> SessionCreated: auth.qr.start (Returns sessionId)
    SessionCreated --> Polling: waitBotGatewayQrLogin()
    Polling --> Confirmed: Status == 'confirmed'
    Polling --> Pending: Status == 'pending'
    Polling --> Terminal: Status == 'expired' / 'canceled'
    Confirmed --> Active: SDK Client Active
    Terminal --> [*]: closeQrClient()
```
**Sources:** [packages/core/src/agents/bot-gateway/qr-login-service.ts:42-113](), [packages/core/src/agents/bot-gateway/qr-login-service.ts:115-158]()

### 4. Callback URL and Webhook Configuration
For platforms requiring two-way communication, the `integrationConfig` must be properly populated.

*   **WebSocket Transport:** For platforms like Weixin-iLink, CCR defaults to WebSocket transport to bypass firewall issues [packages/core/src/agents/bot-gateway/qr-login-service.ts:128-130]().
*   **State Directory:** Ensure the `BOT_GATEWAY_STATE_DIR` is writable. This directory stores persistent session data for the bot [packages/core/src/agents/bot-gateway/env.ts:26-26]().

**Sources:** [packages/core/src/agents/bot-gateway/qr-login-service.ts:51-52](), [packages/core/src/agents/bot-gateway/env.ts:26-26]()

## Diagnostic Workflow

If a bot fails to deliver a message, follow this technical checklist:

1.  **Check Environment Variables:** Run `env | grep CCR_BOT` in the agent's terminal to ensure variables like `CCR_BOT_GATEWAY_ENABLED=true` are present [packages/core/src/agents/bot-gateway/env.ts:36-36]().
2.  **Verify SDK Loading:** Check if `CCR_BOT_GATEWAY_SDK_MODULE` points to a valid file path. If empty, the bot cannot start [packages/core/src/agents/bot-gateway/env.ts:140-143]().
3.  **Inspect QR Session:** If using Weixin, verify the `sessionId` via `waitBotGatewayQrLogin`. If the status is `expired`, a re-login is required [packages/core/src/agents/bot-gateway/qr-login-service.ts:122-165]().
4.  **Handoff Settings:** If using Handoff mode, verify `CCR_BOT_HANDOFF_ENABLED` and the idle timers [packages/core/src/agents/bot-gateway/env.ts:56-61]().
5.  **Agent Source:** Confirm the agent was opened from CCR. The `botGatewayProfileEnv` logic only triggers for the `app` surface by default unless overridden [packages/core/src/agents/bot-gateway/env.ts:10-14]().

**Sources:** [packages/core/src/agents/bot-gateway/env.ts:10-75](), [packages/core/src/agents/bot-gateway/qr-login-service.ts:122-165]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/agents/claude-code/auth-mode.ts](packages/core/src/agents/claude-code/auth-mode.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/contracts/app.ts](packages/core/src/contracts/app.ts)
- [packages/core/src/gateway/application/gateway-service.ts](packages/core/src/gateway/application/gateway-service.ts)
- [packages/core/src/gateway/core-runtime/supervisor.ts](packages/core/src/gateway/core-runtime/supervisor.ts)
- [packages/core/src/gateway/internal/shared.ts](packages/core/src/gateway/internal/shared.ts)
- [packages/core/src/gateway/request/pipeline.ts](packages/core/src/gateway/request/pipeline.ts)
- [packages/core/src/profiles/service.ts](packages/core/src/profiles/service.ts)
- [packages/core/src/providers/model-catalog.ts](packages/core/src/providers/model-catalog.ts)
- [packages/core/src/providers/runtime-topology.ts](packages/core/src/providers/runtime-topology.ts)
- [packages/core/src/proxy/undici-proxy-agent.ts](packages/core/src/proxy/undici-proxy-agent.ts)
- [packages/core/test/integration/profiles/profile-service.test.mjs](packages/core/test/integration/profiles/profile-service.test.mjs)
- [packages/core/test/unit/agents/claude-code-auth-mode.test.mjs](packages/core/test/unit/agents/claude-code-auth-mode.test.mjs)
- [packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs](packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs)
- [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs](packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs)
- [packages/core/test/unit/providers/provider-catalog-cache.test.mjs](packages/core/test/unit/providers/provider-catalog-cache.test.mjs)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/pages/home/App.tsx](packages/ui/src/pages/home/App.tsx)
- [packages/ui/src/pages/home/components/providers.tsx](packages/ui/src/pages/home/components/providers.tsx)
- [packages/ui/src/pages/home/shared/i18n.tsx](packages/ui/src/pages/home/shared/i18n.tsx)
- [packages/ui/src/pages/home/shared/providers.ts](packages/ui/src/pages/home/shared/providers.ts)
- [packages/ui/src/pages/home/shared/types.ts](packages/ui/src/pages/home/shared/types.ts)
- [packages/ui/test/integration/providers.test.ts](packages/ui/test/integration/providers.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page defines technical terms, architectural components, and jargon specific to the Claude Code Router (CCR) codebase. It serves as a definitive technical reference bridging high-level concepts to their TypeScript implementations across `@claude-code-router/core`, `@musistudio/claude-code-router`, and `@claude-code-router/ui`.

Sources: [README.md:35-63](), [packages/core/package.json:1-26](), [packages/core/src/contracts/app.ts:1-16]()

## Core Architecture Terminology

### Core Gateway
The underlying server engine responsible for request proxying, protocol translation, credential handling, and rule execution.
*   **Implementation**: Packaged as `@claude-code-router/core` and runnable via `ccr-core-server` [packages/core/package.json:1-10]().
*   **Role**: Handles upstream model communication using standard protocols like Anthropic Messages and OpenAI Chat Completions [packages/core/src/contracts/app.ts:146-152]().

### Unified Server
A runtime deployment mode where the gateway runs as a unified background service rather than isolated per-agent processes, simplifying resource management and persistence.
*   **Implementation**: Managed via `GatewayService` lifecycle methods in core gateway service orchestration modules.
*   **Data Flow**: Binds to a local port (`localhost:8080` by default) and serves both the gateway endpoints and management APIs.

### Gateway Service
The central HTTP server process that intercepts AI agent requests, applies routing plugins, normalizes headers, and writes audit logs.
*   **Implementation**: Managed through core gateway supervisor modules and HTTP route handlers.
*   **Lifecycle**: Started via CLI commands or Electron main process orchestration (`spawnGatewayProcess`).

### MCP (Model Context Protocol)
An open standard protocol used to connect AI models to external tools, data sources, and custom sidecar services.
*   **Implementation**: Configured via `GatewayMcpServerConfig` types and managed through `ToolHub` and built-in fusion servers [packages/core/src/contracts/app.ts:31-33]().
*   **Usage**: Injected into agent configurations (e.g., Claude Code, Codex) to supply vision, web search, and custom tool capabilities [packages/core/src/contracts/app.ts:109-144]().

### ToolHub
An intelligent MCP aggregator feature that exposes a compact, unified tool server to agents instead of inundating the model with dozens of individual tool definitions.
*   **Implementation**: Governed by `ToolHubConfig` parameters such as `enabled`, `maxTools`, `resolverModel`, and `timeout` [packages/core/src/config/config.ts:75](), [packages/ui/src/pages/home/shared/i18n.tsx:149-158]().
*   **Mechanism**: A resolver model evaluates user intent and dynamically exposes only the relevant tools needed for each turn.

Sources: [packages/core/package.json:1-10](), [packages/core/src/contracts/app.ts:31-33](), [packages/core/src/contracts/app.ts:109-144](), [packages/core/src/config/config.ts:75](), [packages/ui/src/pages/home/shared/i18n.tsx:149-158]()

## Routing & Models Terminology

### Fusion Model & Virtual Model Profile
A virtual model construct that combines a standard base upstream LLM with bundled capabilities such as computer vision, hosted web search, or custom MCP tool execution.
*   **Implementation**: Configured via `VirtualModelProfileConfig` and materialized into gateway model IDs [packages/core/src/contracts/app.ts:109-112]().
*   **Mechanism**: Leverages built-in sidecar servers like `ccr-fusion-builtins` to inject specialized tools (`vision_understand`, `web_search`) into execution payloads [packages/core/src/contracts/app.ts:109-111]().

### Encoded Route ID
A specialized identifier scheme used when integrating with the Claude Desktop App to encode complex routing paths and 1-million-token context variant configurations directly into model selectors.
*   **Implementation**: Processed by gateway model discovery and routing configuration mapping layers.

### Route Hop
An individual segment or retry attempt within a multi-provider routing chain or fallback sequence recorded during request execution.
*   **Implementation**: Tracked inside request log storage entries to record latency, failure classification, and upstream dispatch metadata.

### Credential Pool
A collection of multiple API keys or credentials associated with a provider, enabling automatic key rotation, load balancing, and saturation fallback.
*   **Implementation**: Defined via `ProviderCredentialConfig` arrays on `GatewayProviderConfig` [packages/core/src/contracts/app.ts:160-170]().

Sources: [packages/core/src/contracts/app.ts:109-112](), [packages/core/src/contracts/app.ts:160-170]()

## Agents & Profiles Terminology

### Agent Profile
A localized set of configuration blocks, environment variables (e.g., `ANTHROPIC_BASE_URL`), and launch parameters tailored for specific coding agents like Claude Code, Codex, Grok CLI, OpenCode, and ZCode.
*   **Implementation**: Defined by `ProfileConfig` and managed via profile application services [packages/core/src/contracts/app.ts:56]().
*   **Enforcement**: Supports single-enabled-global-profile checks (`enforceSingleEnabledGlobalProfilePerAgent`) [packages/core/src/config/config.ts:16]().

### Effect Scope
The operational boundary or targeting constraint determining which agent instances or directories receive specific profile overrides and environment variable injections.
*   **Implementation**: Managed via profile configuration schemas and runtime launcher components.

### WIF (Workload Identity Federation)
An advanced authentication mode supported by select agent integrations as an alternative to traditional API key helpers for secure token exchange.
*   **Implementation**: Configured in Claude Code auth mode selectors [packages/core/src/config/config.ts:16]().

Sources: [packages/core/src/config/config.ts:16](), [packages/core/src/contracts/app.ts:56]()

## Observability & Tracing Terminology

### Raw Trace
Detailed wire-level capture of raw HTTP request and response payloads, spool directories, and fallback matching logs stored for deep debugging.
*   **Implementation**: Synchronized via endpoints like `/__ccr/raw-trace-sync` and managed by observability runtime workers.

Sources: [README.md:35-63]()

## Comprehensive Terminology Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CCR** | Claude Code Router; local model gateway and control plane. | [README.md:35-40]() |
| **Core Gateway** | The underlying proxy and routing engine (`@claude-code-router/core`). | [packages/core/package.json:1-10]() |
| **Unified Server** | Single background gateway runtime managing multi-agent traffic. | [packages/core/package.json:6-8]() |
| **ToolHub** | Intelligent MCP aggregator exposing dynamic tool sets to models via a resolver. | [packages/ui/src/pages/home/shared/i18n.tsx:149-158]() |
| **Fusion Model** | Virtual model combining base LLMs with vision, web search, or custom tools. | [packages/core/src/contracts/app.ts:109-112]() |
| **Virtual Model Profile** | Configuration contract defining fusion model mappings and tool injections. | [packages/core/src/contracts/app.ts:109-112]() |
| **Credential Pool** | Array of rotating API keys and credentials for upstream fault tolerance. | [packages/core/src/contracts/app.ts:160-170]() |
| **Agent Profile** | Environment and configuration settings for a specific coding agent. | [packages/core/src/contracts/app.ts:56]() |
| **Effect Scope** | Operational boundaries determining profile application targets. | [packages/core/src/config/config.ts:16]() |
| **Raw Trace** | Wire-level spool capture of request/response payloads for debugging. | [README.md:35-40]() |
| **Route Hop** | Single segment or fallback attempt in an upstream execution path. | [packages/core/src/config/config.ts:1-80]() |
| **WIF** | Workload Identity Federation authentication mode. | [packages/core/src/config/config.ts:16]() |
| **Encoded Route ID** | Model selector encoding multi-hop routing paths and context length variants. | [packages/core/src/config/config.ts:1-80]() |
| **MCP** | Model Context Protocol for connecting models to external tools and sidecars. | [packages/core/src/contracts/app.ts:31-33]() |

Sources: [README.md:35-40](), [packages/core/package.json:1-10](), [packages/core/src/contracts/app.ts:31-170](), [packages/core/src/config/config.ts:16](), [packages/ui/src/pages/home/shared/i18n.tsx:149-158]()

## System Mapping: Natural Language to Code Entity

### Agent Profile Launch & Environment Injection
This diagram bridges the natural language concept of "Applying an Agent Profile and Launching an Agent" to the exact TypeScript functions and configuration parameters responsible for environment setup.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User selects Agent Profile"]
        B["Profile is applied to environment"]
        C["Agent launches with local gateway URL"]
    end

    subgraph "Code Entity Space"
        A --> D["ProfileConfig in contracts/app.ts"]
        D -- "Validates via" --> E["enforceSingleEnabledGlobalProfilePerAgent() in config.ts"]
        B --> F["applyProfileConfig() in profiles/service.ts"]
        F -- "Sets" --> G["ANTHROPIC_BASE_URL / CODEX_API_BASE"]
        C --> H["profileOpenCommandFallback() in pages/home/App.tsx"]
        H -- "Spawns" --> I["GatewayService running on localhost"]
    end
```
Sources: [packages/core/src/config/config.ts:16](), [packages/core/src/contracts/app.ts:56](), [packages/ui/src/pages/home/App.tsx:26-27]()

### Request Routing and Fusion Tool Injection
This diagram maps the conceptual request flow from an agent through virtual model fusion and routing rules to the core gateway implementation.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["Agent sends request"]
        Rule["Route evaluation & Fusion"]
        Upstream["Upstream Provider dispatch"]
    end

    subgraph "Code Entity Space"
        Req -- "POST /v1/messages" --> Srv["GatewayService"]
        Srv -- "Evaluates" --> Pipe["RouterRule & VirtualModelProfileConfig"]
        Pipe -- "Injects Tools" --> Tool["BUILTIN_FUSION_TOOL_SERVER_NAME"]
        Tool -- "Executes" --> Vision["vision_understand / web_search"]
        Pipe -- "Dispatches" --> Exec["Upstream Executor & Credential Pool"]
        Exec --> Upstream
    end
```
Sources: [packages/core/src/contracts/app.ts:109-170](), [packages/core/src/config/config.ts:1-80]()

## Implementation Details & Storage Persistence

CCR relies on SQLite databases managed through robust configuration and persistence layers:
*   **`config.sqlite`**: Persists `AppConfig` including global routing rules, provider presets, credential pools, and virtual model profiles [packages/core/src/config/config.ts:1-11]().
*   **`api-keys.sqlite`**: Stores local client access keys and rate-limiting rules [packages/core/src/config/config.ts:1-11]().
*   **`request-logs.sqlite`**: Records batched request audit logs, latency metrics, and route hops [packages/core/src/config/config.ts:1-11]().
*   **`usage.sqlite`**: Aggregates token usage, model attribution, and cost estimates [packages/core/src/config/config.ts:1-11]().

Sources: [packages/core/src/config/config.ts:1-11]()