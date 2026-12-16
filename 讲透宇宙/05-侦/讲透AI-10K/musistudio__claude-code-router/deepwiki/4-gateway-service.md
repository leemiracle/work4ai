<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 4 Gateway Service · fetched 2026-11-19 -->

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

