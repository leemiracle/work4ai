<!-- source: DeepWiki mcp.deepwiki.com · repo tashfeenahmed/freellmapi · page 4 API Endpoints · fetched 2026-11-19 -->

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/en/architecture/06-observability.md](docs/en/architecture/06-observability.md)
- [docs/en/clients/01-agent-clients.md](docs/en/clients/01-agent-clients.md)
- [docs/en/env/01-variables.md](docs/en/env/01-variables.md)
- [examples/chatgpt/tunnel-client.yaml.example](examples/chatgpt/tunnel-client.yaml.example)
- [server/src/__tests__/routes/mcp.test.ts](server/src/__tests__/routes/mcp.test.ts)
- [server/src/__tests__/routes/reasoning-only-failover.test.ts](server/src/__tests__/routes/reasoning-only-failover.test.ts)
- [server/src/lib/inbound-chat.ts](server/src/lib/inbound-chat.ts)
- [server/src/routes/anthropic.ts](server/src/routes/anthropic.ts)
- [server/src/routes/mcp.ts](server/src/routes/mcp.ts)
- [server/src/routes/proxy.ts](server/src/routes/proxy.ts)
- [server/src/routes/responses.ts](server/src/routes/responses.ts)
- [server/src/services/router.ts](server/src/services/router.ts)

</details>



FreeLLMAPI exposes two distinct API surfaces: the public-facing **V1 API**, which provides multi-provider proxying for LLM clients, and the internal **Admin API**, which powers the React dashboard. The V1 surface is designed for high compatibility, supporting OpenAI, Anthropic, and Gemini wire formats, alongside a specialized **MCP (Model Context Protocol)** server and an Ollama-compatible emulation layer.

Sources: [server/src/app.ts:7-35]()

## Overview of API Surfaces

The server mounts routers based on the protocol and intended consumer. While the Admin API requires session-based authentication via `requireAuth` [server/src/app.ts:35](), the V1 API and MCP surfaces use a Unified API Key (Bearer, `x-api-key`, or `x-goog-api-key`) extracted via `extractApiToken` [server/src/routes/proxy.ts:72-83]().

### API Surface Mapping

| Surface | Path Prefix | Purpose | Auth Mechanism |
| :--- | :--- | :--- | :--- |
| **OpenAI Proxy** | `/v1` | Chat, Completions, Embeddings, Media | Unified API Key [server/src/routes/proxy.ts:60-67]() |
| **Anthropic Shim** | `/v1` | Messages API for Claude Code / SDKs | Unified API Key [server/src/routes/proxy.ts:72-83]() |
| **Gemini /v1beta** | `/v1beta` | Native Gemini SDK / CLI support | `x-goog-api-key` [server/src/routes/proxy.ts:85-86]() |
| **Codex Shim** | `/v1` | Responses API for Codex CLI | Unified API Key [server/src/routes/proxy.ts:60-67]() |
| **Ollama Emulation**| `/api` | Legacy Ollama client support | Key-required mode or Session [server/src/app.ts:32]() |
| **MCP Server** | `/mcp` | Gateway introspection for agents | Unified API Key [server/src/routes/mcp.ts:29]() |
| **Admin API** | `/api` | Key management, analytics, settings | Session Cookie [server/src/app.ts:35]() |
| **Documentation** | `/v1` | OpenAPI Spec and HTML Viewer | Public (No Auth) [server/src/app.ts:28]() |

Sources: [server/src/app.ts:7-35](), [server/src/routes/proxy.ts:60-86](), [server/src/routes/responses.ts:60-77](), [server/src/routes/anthropic.ts:34-46](), [server/src/routes/mcp.ts:29]()

## Protocol Translation Architecture

The following diagram illustrates how incoming requests from different "Natural Language Space" clients (OpenAI SDK, Anthropic SDK, Codex, and MCP Agents) are mapped to the "Code Entity Space" routers and unified into the internal `ChatMessage` format or gateway tools.

Title: Request Protocol Normalization
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space Clients"]
        OpenAI["OpenAISDK"]
        Claude["ClaudeCode"]
        GeminiSDK["GeminiSDK"]
        Codex["CodexCLI"]
        MCPAgent["MCPAgent"]
        OllamaClient["OllamaClient"]
    end

    subgraph CodeEntitySpace["Code Entity Space Routers"]
        PR["proxyRouter (server/src/routes/proxy.ts)"]
        AR["anthropicRouter (server/src/routes/anthropic.ts)"]
        GR["geminiRouter (server/src/routes/gemini.ts)"]
        RR["responsesRouter (server/src/routes/responses.ts)"]
        MR["mcpRouter (server/src/routes/mcp.ts)"]
        OR["ollamaRouter (server/src/routes/ollama.ts)"]
        FL["runFallbackLoop (server/src/lib/fallback-loop.ts)"]
        IC["runInboundChat (server/src/lib/inbound-chat.ts)"]
    end

    OpenAI -- "POST /v1/chat/completions" --> PR
    Claude -- "POST /v1/messages" --> AR
    GeminiSDK -- "POST /v1beta/models/...:generateContent" --> GR
    Codex -- "POST /v1/responses" --> RR
    MCPAgent -- "POST /mcp (JSON-RPC)" --> MR
    OllamaClient -- "POST /api/chat" --> OR

    PR -- "ChatMessage[]" --> FL
    AR -- "toChatMessages()" --> IC
    GR -- "toChatMessages()" --> IC
    RR -- "toChatMessages()" --> IC
    OR -- "toChatMessages()" --> IC
    
    MR -- "Introspection Tools" --> DB["getDb (server/src/db/index.ts)"]

    IC -- "Provider Selection" --> BaseProvider["BaseProvider (server/src/providers/base.ts)"]
    FL -- "Provider Selection" --> BaseProvider

    IC -- "Shared Logic" --> FL
```
Sources: [server/src/routes/proxy.ts:12](), [server/src/routes/responses.ts:13](), [server/src/app.ts:7-32](), [server/src/routes/anthropic.ts:14](), [server/src/lib/inbound-chat.ts:172-177]()

---

## OpenAI-Compatible Proxy (/v1) {#4.1}

The `proxyRouter` [server/src/routes/proxy.ts:40]() is the primary entry point for standard chat completions, legacy text completions, model discovery, and media/embedding routing. It handles streaming, tool-call rescue, response caching, sampling parameters, and content normalization.

For details, see [OpenAI-Compatible Proxy (/v1)](#4.1).

Sources: [server/src/app.ts:12](), [server/src/routes/proxy.ts:40]()

## Anthropic Messages API Shim (/v1/messages) {#4.2}

The `anthropicRouter` [server/src/routes/anthropic.ts:46]() provides wire-format translation from Anthropic's Messages API to internal `ChatMessage` structures, enabling seamless integration for tools like Claude Code. It includes an SSE adapter, dialect rescue, document block handling, model mapping, and a token counting endpoint.

For details, see [Anthropic Messages API Shim (/v1/messages)](#4.2).

Sources: [server/src/app.ts:14](), [server/src/routes/anthropic.ts:34-46]()

## Embeddings & Media Endpoints {#4.3}

These endpoints handle non-chat modalities, routing requests to specialized vector embedding models and media generation backends. This includes family-based embedding routing, Matryoshka dimension support, image/video generation, TTS and transcription routing, and provider-specific adapters. The `EmbeddingsPage` and `MediaPage` UIs are also related.

For details, see [Embeddings & Media Endpoints](#4.3).

Sources: [server/src/routes/proxy.ts:8-10]()

## Fusion Multi-Model Synthesis {#4.4}

Fusion fans out a single request to a panel of models concurrently, using a judge model to synthesize the final output. This system supports a "BestOf" strategy and allows for explicit or automatic panel selection. The `FusionPage` UI provides an interface for this functionality.

For details, see [Fusion Multi-Model Synthesis](#4.4).

Sources: [server/src/routes/proxy.ts:22]()

---

## MCP Server & OpenAPI Docs {#4.5}

The stateless Model Context Protocol (MCP) server at `POST /mcp` [server/src/routes/mcp.ts:14-17]() exposes gateway introspection tools via JSON-RPC, accompanied by OpenAPI documentation endpoints. It uses a unified API key for authentication and supports methods like `listModels`, `providerHealth`, and `usageSummary`.

For details, see [MCP Server & OpenAPI Docs](#4.5).

Sources: [server/src/routes/mcp.ts:29](), [server/src/routes/mcp.ts:14-17](), [server/src/routes/mcp.ts:77-94](), [server/src/routes/mcp.ts:96-130](), [server/src/routes/mcp.ts:134-152]()

---

## Responses API, Gemini & Ollama Emulation Surfaces {#4.6}

Non-OpenAI inbound protocol surfaces include the OpenAI Responses API shim for Codex [server/src/routes/responses.ts:60-77](), native Gemini `/v1beta` routing, Ollama emulation, and shared inbound execution logic via `runInboundChat` [server/src/lib/inbound-chat.ts:173](). These surfaces translate their respective wire formats to the internal `ChatMessage` format and leverage the shared routing, retry, cooldown, and accounting mechanisms.

For details, see [Responses API, Gemini & Ollama Emulation Surfaces](#4.6).

Sources: [server/src/routes/responses.ts:60-77](), [server/src/lib/inbound-chat.ts:173]()

## Admin Surface

The Admin API (`/api/*`) is restricted to the dashboard. It handles the management of encrypted keys, routing penalties, and analytics. It is protected by rate limiting and session validation middleware.

Title: Admin API Routing
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Administrative Intent Space"]
        AdminUser["DashboardUser"]
    end

    subgraph CodeEntitySpace["Admin API Routers"]
        Keys["keysRouter"]
        Models["modelsRouter"]
        Profiles["profilesRouter"]
        Fallback["fallbackRouter"]
        Analytics["analyticsRouter"]
        Settings["settingsRouter"]
        Logs["logsRouter"]
        Backups["backupsRouter"]
        Cache["cacheRouter"]
        Compression["compressionRouter"]
        Auth["authRouter"]
        Status["statusRouter"]
        Update["updateRouter"]
        ClientProfiles["clientProfilesRouter"]
        Conversations["conversationsRouter"]
        FreeTier["freeTierRouter"]
        Health["healthRouter"]
        Premium["premiumRouter"]
    end

    AdminUser -- "Authenticated Session" --> AuthGate["requireAuth"]
    AuthGate --> Keys
    AuthGate --> Models
    AuthGate --> Profiles
    AuthGate --> Fallback
    AuthGate --> Analytics
    AuthGate --> Settings
    AuthGate --> Logs
    AuthGate --> Backups
    AuthGate --> Cache
    AuthGate --> Compression
    AuthGate --> Auth
    AuthGate --> Status
    AuthGate --> Update
    AuthGate --> ClientProfiles
    AuthGate --> Conversations
    AuthGate --> FreeTier
    AuthGate --> Health
    AuthGate --> Premium
```
Sources: [server/src/app.ts:7-35]()

---

