<!-- source: DeepWiki mcp.deepwiki.com · repo tashfeenahmed/freellmapi · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [README.zh-cn.md](README.zh-cn.md)
- [docs/en/desktop/01-desktop-app.md](docs/en/desktop/01-desktop-app.md)
- [docs/zh-cn/install/01-install.md](docs/zh-cn/install/01-install.md)
- [server/src/app.ts](server/src/app.ts)

</details>



FreeLLMAPI is a high-level LLM gateway designed to aggregate the free tiers of multiple AI providers into a single, OpenAI-compatible endpoint. It supports **34 providers** and **635 free model endpoints**, providing a combined inference capacity of approximately **7.4 billion tokens per month** [README.md:5-7](). 

The system handles the operational complexity of managing disparate provider SDKs, rate limit ledgers, and shifting model catalogs by offering a transparent routing layer that manages automatic fallbacks, cryptographic key protection, and dynamic model discovery [README.md:60-65]().

---

## System Architecture

The codebase is structured as a monorepo containing server, client dashboard, CLI, and shared packages. The Express backend orchestrated via `createApp` [server/src/app.ts:96-104]() acts as the central orchestrator, bridging inbound client protocols to backend provider adapters via an intelligent routing engine.

### High-Level Component Relationship

```mermaid
graph TD
    subgraph "ClientSpace"
        UserClient["UserClient"] -- "OpenAI API (/v1)" --> proxyRouter["proxyRouter<br/>(server/src/routes/proxy.ts)"]
        WebBrowser["WebBrowser"] -- "Admin UI (/api)" --> ReactDashboard["ReactDashboard<br/>(client/src/App.tsx)"]
        MCPClient["MCPClient"] -- "JSON-RPC (/mcp)" --> mcpRouter["mcpRouter<br/>(server/src/routes/mcp.ts)"]
        AnthropicClient["AnthropicClient"] -- "Messages API (/v1/messages)" --> anthropicRouter["anthropicRouter<br/>(server/src/routes/anthropic.ts)"]
        OllamaClient["OllamaClient"] -- "Ollama API (/api/*)" --> ollamaRouter["ollamaRouter<br/>(server/src/routes/ollama.ts)"]
    end

    subgraph "ServerSpace"
        ReactDashboard -- "Authenticated API Calls" --> AdminRoutes["keysRouter<br/>(server/src/routes/keys.ts)"]
        proxyRouter -- "routeRequest()" --> RoutingEngine["RoutingEngine<br/>(server/src/services/router.ts)"]
        anthropicRouter -- "runInboundChat()" --> RoutingEngine
        ollamaRouter -- "runInboundChat()" --> RoutingEngine
        AdminRoutes -- "CRUD Operations" --> DatabaseSQLite["initDb()<br/>(server/src/db/index.ts)"]
        RoutingEngine -- "Query Model/Key" --> DatabaseSQLite
        RoutingEngine -- "Call Provider" --> ProviderRegistry["resolveProvider()<br/>(server/src/providers/index.ts)"]
    end

    subgraph "ExternalLLMSpace"
        ProviderRegistry -- "HTTPS" --> GoogleProvider["GoogleProvider"]
        ProviderRegistry -- "HTTPS" --> OpenAICompatProvider["OpenAICompatProvider"]
        ProviderRegistry -- "HTTPS" --> CustomEndpoints["CustomEndpoints<br/>(llama.cpp, vLLM)"]
    end

    DatabaseSQLite -- "Read/Write" --> DiskStorage["DiskStorage"]
```
Sources: [server/src/app.ts:7-33](), [server/src/app.ts:98-108](), [server/src/db/index.ts:1-10]()

---

## Key Capabilities

* **OpenAI Compatibility**: Exposes standard `/v1/chat/completions` and `/v1/models` endpoints handled by `proxyRouter` [README.md:62-63](), [server/src/app.ts:12-12]() compatible with any official OpenAI client library.
* **Multi-Protocol Emulation**: Implements shims for the **Anthropic Messages API** (`/v1/messages`) via `anthropicRouter` [server/src/app.ts:14-14](), **Ollama** (`/api/*`) via `ollamaRouter` [server/src/app.ts:32-32](), **Gemini** (`/v1beta`) via `geminiRouter` [server/src/app.ts:31-31](), and the **Model Context Protocol** (`/mcp`) via `mcpRouter` [server/src/app.ts:29-29]().
* **Intelligent Routing & Fallbacks**: Automatically selects optimal models based on profiles and strategies, executing serial retries across fallback chains when rate limits occur [README.md:7]().
* **Encrypted Key Management**: Securely stores provider API keys using AES-256-GCM encryption [.env.example:1-7]().
* **Live Catalog Sync**: Periodically pulls a signed model catalog feed via `startCatalogSync` [desktop/src/server-host.ts:37-37]() to keep model lists and quotas updated.
* **Multi-Modal Support**: Routes chat, embeddings, image generation, video generation, and audio transcripts via `embeddingsRouter` and `mediaRouter` [server/src/app.ts:17-18]().

Sources: [README.md:5-65](), [.env.example:1-7](), [server/src/app.ts:1-45]()

---

## Major Subsystems

### Server Architecture
The backend Express application instantiated via `createApp` [server/src/app.ts:96-104]() manages security middleware (`helmet`, `cors`, `createProxyRateLimiter`) [server/src/app.ts:36-36](), [server/src/app.ts:127-135](), database initializations `initDb` [desktop/src/server-host.ts:37-37](), and background maintenance workers like `startHealthChecker` [desktop/src/server-host.ts:37-37](). 

Sources: [server/src/app.ts:96-110](), [desktop/src/server-host.ts:30-40]()

### Routing Engine
Intersects incoming proxy calls via `proxyRouter` [server/src/app.ts:12-12](), executing the core request dispatcher and managing sliding-window rate limit ledgers, cooldown tiers, and error classification loops.

Sources: [server/src/app.ts:12-12]()

### Provider Adapters
Leverages a provider registry pattern via `resolveProvider` to normalize platform-specific wire formats into internal chat message structures.

### Provider Class Hierarchy
```mermaid
classDiagram
    class BaseProvider {
        <<abstract>>
        +platform: string
        +chatCompletion(key, messages, model, options)
        +validateKey(key)
    }
    class OpenAICompatProvider {
        +executeRequest()
        +toolCallRescue()
    }
    class GoogleProvider {
        +toGeminiContents()
        +sanitizeForGemini()
        +google_search_grounding
    }
    class ProviderRegistry {
        +register(provider)
        +getProvider(platform)
        +resolveProvider(model)
    }

    BaseProvider <|-- OpenAICompatProvider
    BaseProvider <|-- GoogleProvider
    ProviderRegistry o-- BaseProvider
```
Sources: [README.md:70-101](), [.env.example:108-117]()

### React Dashboard
A Single Page Application (SPA) built with React and Tailwind CSS providing KPI summaries, key management, fallback chain reordering, and an interactive playground.

Sources: [README.md:28-28]()

---

## Deployment & Client Integration

FreeLLMAPI supports multiple runtime configurations and integration surfaces across distinct subsystems:

* **Getting Started & Deployment**: How to install, configure, and run FreeLLMAPI — Docker, desktop Electron app, bare-metal Node.js. Environment variables, first-run setup, declarative config interface. For details, see [Getting Started & Deployment](#1.1).
* **Desktop Application (Electron)**: The Electron menu-bar wrapper: tray popover, IPC bridge, LAN access toggle, theme/locale mirroring, and how it embeds the server and React dashboard. For details, see [Desktop Application (Electron)](#1.2).
* **CLI & Coding Agent Setup**: The `npx freellmapi` CLI: commands for auto-configuring coding agents, `--dry-run` diffs, non-destructive config merging, backups, and launch credential injection. Covers supported agents and wire formats. For details, see [CLI & Coding Agent Setup](#1.3).

Sources: [README.md:20-35](), [desktop/src/server-host.ts:30-54](), [docs/en/install/01-install.md:1-16]()

---

