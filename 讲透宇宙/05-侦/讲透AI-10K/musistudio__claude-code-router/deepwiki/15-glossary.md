<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 15 Glossary · fetched 2026-11-19 -->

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