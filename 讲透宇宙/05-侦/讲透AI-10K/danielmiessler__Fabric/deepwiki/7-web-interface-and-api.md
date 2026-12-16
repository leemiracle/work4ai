<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/Fabric · page 7 Web Interface and API · fetched 2026-11-19 -->

# Web Interface and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rest-api.md](docs/rest-api.md)
- [internal/server/auth.go](internal/server/auth.go)
- [internal/server/auth_limit_test.go](internal/server/auth_limit_test.go)
- [internal/server/chat.go](internal/server/chat.go)
- [internal/server/log_values_test.go](internal/server/log_values_test.go)
- [internal/server/ollama.go](internal/server/ollama.go)
- [internal/server/ollama_test.go](internal/server/ollama_test.go)
- [internal/server/patterns.go](internal/server/patterns.go)
- [internal/server/storage.go](internal/server/storage.go)
- [web/README.md](web/README.md)
- [web/src/lib/components/ui/label/label.svelte](web/src/lib/components/ui/label/label.svelte)
- [web/src/lib/content/posts/obsidian.md](web/src/lib/content/posts/obsidian.md)
- [web/src/routes/about/README.md](web/src/routes/about/README.md)
- [web/src/routes/posts/+page.svelte](web/src/routes/posts/+page.svelte)
- [web/src/routes/posts/Search.svelte](web/src/routes/posts/Search.svelte)

</details>



This page provides a high-level overview of Fabric's web-based interfaces and REST API capabilities. The system allows users to interact with Fabric's pattern-based AI augmentation through a modern SvelteKit web application and a programmatic REST API [web/README.md:1-54](), [internal/server/ollama.go:207-219]().

---

## Overview and Architecture

Fabric's web ecosystem consists of a Go-based backend server (`internal/server`) and a SvelteKit-based frontend (`web/`). The backend server acts as the central orchestrator, providing RESTful access to patterns, sessions, and AI model providers via `gin.Engine` routes. It facilitates structured communication between the user interface and underlying AI vendor plugins via `core.PluginRegistry` [internal/server/ollama.go:45-49](), [web/README.md:48-54]().

Diagram: "System Architecture: Web and API Layers"
```mermaid
graph TD
    subgraph FrontendLayer ["Frontend Layer (web/)"]
        SvelteKitApp["SvelteKitApp"]
        ChatComponents["ChatComponents"]
        ObsidianIntegration["ObsidianIntegration"]
        ContentSite["ContentSite"]
    end

    subgraph BackendAPIIDF ["Backend API Layer (internal/server/)"]
        GinEngine["gin.Engine"]
        ChatHandler["restapi.ChatHandler"]
        OllamaAPIConvert["restapi.APIConvert"]
        PatternsHandler["restapi.PatternsHandler"]
        APIKeyMiddleware["restapi.APIKeyMiddleware"]
    end

    subgraph CoreLogic ["Core Logic (internal/)"]
        PluginRegistry["core.PluginRegistry"]
        AIVendorPlugins["ai.Vendor"]
        FSDbPatternStorage["fsdb.Pattern"]
    end

    SvelteKitApp --> ChatComponents
    SvelteKitApp --> ContentSite
    ContentSite --> ObsidianIntegration
    ChatComponents --> ChatHandler
    ChatHandler --> PluginRegistry
    OllamaAPIConvert --> PluginRegistry
    PatternsHandler --> FSDbPatternStorage
    GinEngine --> APIKeyMiddleware
    APIKeyMiddleware --> ChatHandler
    APIKeyMiddleware --> OllamaAPIConvert
    APIKeyMiddleware --> PatternsHandler
    PluginRegistry --> AIVendorPlugins
```
Sources: [internal/server/ollama.go:45-49](), [internal/server/auth.go:10-38](), [web/README.md:1-21](), [internal/server/patterns.go:36-51]()

---

## REST API Server

The Fabric backend provides a comprehensive REST API built with the `gin-gonic/gin` framework and documented via Swagger/OpenAPI [docs/rest-api.md:21-37](), [internal/server/chat.go:1-18](). Key endpoints handle chat streaming (`POST /chat`), pattern retrieval and execution (`GET /patterns/{name}`, `POST /patterns/{name}/apply`), and other storage operations [docs/rest-api.md:120-158](), [internal/server/patterns.go:42-50](). Authentication is enforced via `APIKeyMiddleware` [internal/server/auth.go:118-123]().

For details, see [REST API Server](#7.1).

Sources: [internal/server/chat.go:1-18](), [internal/server/auth.go:10-66](), [docs/rest-api.md:1-158](), [internal/server/patterns.go:36-132]()

---

## SvelteKit Frontend Overview

The primary web interface is a reactive application built using SvelteKit, Vite, and Tailwind CSS v4, integrated with Skeleton UI [web/README.md:1-6](). It utilizes `mdsvex` for Markdown processing and supports opening `web/src/lib/content/` as an Obsidian vault for synchronized note-taking [web/README.md:118-124]().

For details, see [SvelteKit Frontend Overview](#7.2).

Sources: [web/README.md:1-120](), [web/src/routes/about/README.md:1-7]()

---

## Chat Components and UI

The web UI provides structured AI interaction through components like `Chat.svelte`, `ChatInput.svelte`, and `ChatMessages.svelte`, supporting real-time streaming and session management. Backend responses distinguish types (`markdown`, `mermaid`, `plain`) for frontend rendering via `restapi.StreamResponse` [internal/server/chat.go:44-48]().

For details, see [Chat Components and UI](#7.3).

Sources: [internal/server/chat.go:44-48]()

---

## Environment Configuration

Web application configuration manages environment variables, API base setups, static assets, and deployment parameters to coordinate communication between the client and backend components [web/README.md:14-54]().

For details, see [Environment Configuration](#7.4).

Sources: [web/README.md:14-54]()

---

## Ollama Compatibility Mode

Fabric includes an Ollama-compatible API server activated via `--serveOllama`, managed by `restapi.APIConvert` [internal/server/ollama.go:44-49](), enabling Fabric to function as a drop-in replacement for Ollama clients [internal/server/ollama.go:207-219](). This mode handles requests and responses in a format compatible with Ollama's API, including message structures and options like `num_ctx` [internal/server/ollama.go:51-62](), [internal/server/ollama.go:89-187]().

For details, see [Ollama Compatibility Mode](#7.5).

Sources: [internal/server/ollama.go:44-62](), [internal/server/ollama.go:89-187](), [internal/server/ollama.go:207-219]()

---

## Content Site: Posts, Tags, and Static Pages

Beyond the chat interface, the SvelteKit application serves a content site featuring markdown blog posts, tag searches via `TagsInputField`, and static documentation [web/src/routes/posts/+page.svelte:1-49](), [web/src/lib/content/posts/obsidian.md:1-9](). The `web/src/routes/posts/+page.svelte` component handles the display of posts, filtering by tags and search queries [web/src/routes/posts/+page.svelte:14-40]().

For details, see [Content Site: Posts, Tags, and Static Pages](#7.6).

Sources: [web/src/routes/posts/+page.svelte:1-49](), [web/src/lib/content/posts/obsidian.md:1-9]()

---

## Data Flow and Compatibility

The frontend communicates with the Go backend via HTTP and Server-Sent Events [web/README.md:48-54](), [internal/server/chat.go:96-100]().

Diagram: "Data Flow: API Request Handling"
```mermaid
sequenceDiagram
    participant Client as "SvelteKitFrontend"
    participant Router as "gin.Engine"
    participant Auth as "restapi.APIKeyMiddleware"
    participant ChatH as "restapi.ChatHandler"
    participant Registry as "core.PluginRegistry"
    participant Vendor as "ai.Vendor"

    Client->>Router: "POST /chat (restapi.ChatRequest)"
    Router->>Auth: "Check X-API-Key Header"
    Auth->>ChatH: "HandleChat(gin.Context)"
    ChatH->>Registry: "GetChatter(model, contextLength, vendor, ...)"
    Registry-->>ChatH: "Chatter Instance"
    ChatH->>Vendor: "Send(context, chatReq, opts)"
    Vendor-->>ChatH: "domain.StreamUpdate (via channel)"
    ChatH->>Router: "Write SSE (restapi.StreamResponse)"
    Router-->>Client: "text/event-stream"
```
Sources: [internal/server/auth.go:10-66](), [web/README.md:48-54](), [internal/server/chat.go:72-157]()

---

