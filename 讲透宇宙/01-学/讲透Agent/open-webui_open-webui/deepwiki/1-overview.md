<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/app.css](src/app.css)
- [src/lib/apis/images/index.ts](src/lib/apis/images/index.ts)
- [src/lib/components/ChangelogModal.svelte](src/lib/components/ChangelogModal.svelte)
- [src/lib/components/chat/Settings/About.svelte](src/lib/components/chat/Settings/About.svelte)
- [src/lib/components/common/RichTextInput.svelte](src/lib/components/common/RichTextInput.svelte)
- [src/routes/(app)/playground/images/+page.svelte](src/routes/(app)/playground/images/+page.svelte)
- [static/manifest.json](static/manifest.json)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose and Scope

Open WebUI is an extensible, feature-rich, self-hosted AI platform designed to run entirely offline while providing a unified interface for managing multiple large language model (LLM) runners, RAG pipelines, notes, and AI collaboration tools [README.md:1-3](). It integrates with local inference engines such as **Ollama** as well as OpenAI-compatible APIs, enabling flexible deployment scenarios ranging from individual desktops to enterprise server environments [README.md:1-3]().

The platform supports advanced workflows including **Retrieval Augmented Generation (RAG)**, native tool execution via `[backend/open_webui/routers/tools.py]`, real-time channels, and collaborative editing [README.md:1-21](). It provides fine-grained control via role-based access control (RBAC), authentication mechanisms (OAuth, LDAP, JWT), and secure environment configurations [README.md:30-74]().

This Overview page introduces the platform at a high level. Detailed breakdowns of features, architecture, installation, and codebase organization are provided in the linked child pages:

- For details on user-facing capabilities and deployment scenarios, see [Key Features and Use Cases](#1.1).
- For details on the codebase layout and directory structure, see [Repository Structure](#1.2).

Sources: `[README.md:1-3]()`, `[package.json:1-30]()`

---

## Core Capabilities

Open WebUI bridges the gap between raw AI model inference and a fully featured user experience. Its core capabilities span AI interaction, knowledge retrieval, extensibility, and team collaboration.

### AI Interface and Model Management

- **Multi-Model Conversations**: Interact with multiple AI models concurrently, allowing side-by-side responses and model comparison [README.md:1-15]().
- **Tabbed Workspace and Terminal Integration**: Open terminal desktop sessions, browsers, Git panels, and artifacts directly within a tabbed workspace alongside chats [CHANGELOG.md:12-18]().
- **Side Chats and Comments**: Spin off temporary side conversations using `/side` or `/btw`, and collaborate via threaded comments on chats and workspace items [CHANGELOG.md:19-20]().

### Retrieval Augmented Generation (RAG) and Web Search

- **Vector Database Support**: Integration with multiple vector database backends for scalable knowledge retrieval [README.md:3-3]().
- **Hybrid Search and Reranking**: Combines vector similarity search with keyword matching and reranking models [README.md:3-3]().
- **Multi-Source Web Search**: Inject live search results from external providers directly into chat streams [README.md:3-3]().

### Collaboration, Notes, and Automations

- **Channels**: Real-time shared spaces where team members and AI models collaborate in a single timeline with threads, reactions, and pins [README.md:1-21]().
- **Notes Workspace**: A dedicated workspace powered by `[src/lib/components/common/RichTextInput.svelte]` for rich text editing, autocompletion, and collaborative Yjs editing [CHANGELOG.md:1-21](), `[src/lib/components/common/RichTextInput.svelte:1-20]().`
- **Automations and Calendar**: Scheduled prompts using RRULE syntax linked to shared calendars and notification inboxes [CHANGELOG.md:19-21]().

Sources: `[README.md:1-3]()`, `[CHANGELOG.md:12-21]`, `[src/lib/components/common/RichTextInput.svelte:1-20]()`

---

## System Architecture

Open WebUI employs a full-stack architecture leveraging a SvelteKit frontend configured via `[vite.config.ts]` and a FastAPI backend (`[backend/open_webui/main.py]`), optimized for responsiveness, extensibility, and real-time synchronization.

### High-Level Component Interaction

The diagram below maps key UI components and backend services to their code artifacts, illustrating the end-to-end architecture:

```mermaid
graph TB
    subgraph "Frontend_Svelte_SPA"
        Layout["src/routes/+layout.svelte"]
        Chat["src/lib/components/chat/Chat.svelte"]
        RichTextEditor["src/lib/components/common/RichTextInput.svelte"]
    end

    subgraph "Application_State_Stores"
        Stores["src/lib/stores/index.ts"]
    end

    subgraph "Backend_FastAPI_App"
        MainApp["backend/open_webui/main.py"]
        SocketServer["backend/open_webui/socket/main.py"]
        AuthService["backend/open_webui/utils/auth.py"]
        ConfigSys["backend/open_webui/config.py"]
    end

    subgraph "Persistence_Services"
        Database["backend/open_webui/internal/db.py"]
        VectorDB["backend/open_webui/retrieval/vector/factory.py"]
    end

    Layout --> Stores
    Layout --> Chat
    Chat --> RichTextEditor
    MainApp --> Database
    MainApp --> VectorDB
    SocketServer --> ConfigSys
    MainApp --> AuthService
```
Sources: `[vite.config.ts:1-35]()`, `[src/lib/components/common/RichTextInput.svelte:1-20]()`

---

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how natural language input from the client maps through backend proxy routes (`[vite.config.ts]`) to AI model endpoints and storage layers:

```mermaid
graph LR
    subgraph "Client_Browser"
        UI["src/lib/components/chat/Chat.svelte"]
        TokenStorage["localStorage.token"]
        SocketIO_Client["socket.io-client"]
    end

    subgraph "Open_WebUI_Backend"
        APIProxy["backend/open_webui/main.py"]
        AuthMiddleware["backend/open_webui/utils/auth.py"]
        WebSocketHandler["backend/open_webui/socket/main.py"]
    end

    subgraph "External_AI_Providers"
        OllamaAPI["backend/open_webui/routers/ollama.py"]
        OpenAIAPI["backend/open_webui/routers/openai.py"]
        ImageGenerationAPI["backend/open_webui/routers/images.py"]
    end

    UI -- "API requests" --> APIProxy
    UI -- "Bearer token" --> TokenStorage
    TokenStorage -- "Authorization header" --> APIProxy
    APIProxy -- "Validate JWT" --> AuthMiddleware
    UI -- "WebSocket Events" --> SocketIO_Client
    SocketIO_Client -- "WebSocket connection" --> WebSocketHandler
    APIProxy -- "Forward chat calls" --> OllamaAPI
    APIProxy -- "Forward OpenAI calls" --> OpenAIAPI
    APIProxy -- "Forward image requests" --> ImageGenerationAPI
```
Sources: `[vite.config.ts:46-70]()`, `[src/lib/apis/images/index.ts:1-33]()`

---

- [Key Features and Use Cases](#1.1) — Detailed enumeration of user-facing features, capabilities, and deployment scenarios.
- [Repository Structure](#1.2) — Comprehensive map of the filesystem layout, modules, and workflows.

Sources: `[README.md:1-105]()`

---

