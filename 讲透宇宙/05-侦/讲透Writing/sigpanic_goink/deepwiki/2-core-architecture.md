<!-- source: DeepWiki mcp.deepwiki.com · repo sigpanic/goink · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .golangci.yml
- app/handler.go
- app/novel.go
- frontend/src/components/search/SearchPanel.tsx
- frontend/src/lib/wailsjs/go/app/App.d.ts
- frontend/src/lib/wailsjs/go/app/App.js
- frontend/src/lib/wailsjs/go/models.ts
- go.mod
- go.sum
- internal/git/rw.go
- internal/logger/logger.go
- internal/search/service.go
- internal/search/service_bench_test.go
- internal/search/service_test.go
- internal/search/types.go
- internal/storage/sqlite.go
- internal/web/fetch.go
- internal/web/fetch_internal_test.go
- internal/web/realworld_test.go
- main.go

</details>



Goink is built as a desktop application using the **Wails** framework, which bridges a **Go backend** with a **React frontend**. The architecture follows a modular design where the backend serves as a robust engine for novel management, version control, and AI agent orchestration, while the frontend provides a high-performance workspace for writers.

## System Overview

The system is organized into three primary layers: the **Frontend (UI)**, the **App Layer (Bindings)**, and the **Internal Packages (Core Logic)**. Communication between the frontend and backend is handled via Wails-generated TypeScript bindings that call Go methods exposed by the `app.App` struct.

### High-Level Data Flow

The following diagram illustrates how a user action (e.g., searching for a character) flows through the system:

```mermaid
graph TD
    subgraph "Frontend Space (React)"
        A["SearchPanel.tsx"] -- "calls" --> B["App.SearchAll()"]
    end

    subgraph "App Layer (Go Bindings)"
        B -- "delegates to" --> C["search.Service"]
    end

    subgraph "Internal Space (Go Logic)"
        C -- "SQL Query" --> D["character.Store"]
        C -- "SQL Query" --> E["location.Store"]
        C -- "Vector Search" --> F["rag.VectorStore"]
        D -- "GORM" --> G[("SQLite DB")]
        F -- "sqlite-vec" --> G
    end

    Sources: ["frontend/src/components/search/SearchPanel.tsx:164-184"(), "app/handler.go:225-243"(), "internal/search/service.go:63-87"()]
```

---

## The App Layer & Wails Bindings

The `app` package acts as the entry point for all frontend requests. The central `App` struct holds references to all major internal services and stores.

*   **Initialization**: The application lifecycle is managed through `OnStartup` and `OnShutdown` [app/handler.go:83-122]().
*   **Domain Handlers**: Backend logic is partitioned into domain-specific files (e.g., `app/novel.go`, `app/chapter.go`) that extend the `App` struct.
*   **Binding Generation**: Wails automatically generates TypeScript models and function proxies in `frontend/src/lib/wailsjs/go/` [frontend/src/lib/wailsjs/go/app/App.d.ts:1-176]().

For details, see [App Layer & Wails Bindings](#2.1).

---

## Internal Package Structure

The `internal/` directory contains the core business logic, isolated from the Wails framework.

| Package | Responsibility | Key Entity |
| :--- | :--- | :--- |
| `agent` | ReAct-based AI agent loop and tool execution. | `Agent` [app/handler.go:50]() |
| `git` | Git repository management and file I/O safety. | `SafePath` [internal/git/rw.go:92]() |
| `storage` | Database connection management and GORM hooks. | `RegisterOplogHooks` [app/handler.go:176]() |
| `search` | Unified search facade (SQL + Vector + Content). | `Service` [internal/search/service.go:26]() |
| `rag` | Vector storage and ONNX embedding management. | `VectorStore` [app/handler.go:54]() |

### Code Entity Relationship Map

This diagram maps natural language concepts to the specific Go structs and interfaces used in the codebase.

```mermaid
classDiagram
    class App {
        +ctx context.Context
        +db *gorm.DB
        +agent *agent.Agent
        +novel *novel.Store
        +Initialize(dataDir)
    }
    class Agent {
        +llmClient *llm.Client
        +registry *mcp_tools.Registry
        +Run(input)
    }
    class GitRepo {
        +Commit(message)
        +StageAll()
    }
    class SearchService {
        +SearchAll(query)
    }

    App *-- Agent : "orchestrates"
    App *-- SearchService : "queries"
    App *-- GitRepo : "manages novel files"
    Agent o-- LLMClient : "uses for inference"

    Sources: ["app/handler.go:40-73"(), "internal/search/service.go:26-40"(), "app/novel.go:54-78"()]
```

---

## Data Storage & Versioning

Goink uses a dual-storage strategy:
1.  **SQLite (GORM)**: Stores structured metadata such as character profiles, location graphs, and timeline entries [internal/search/service_test.go:38-50]().
2.  **Git**: Every novel is a standalone Git repository. Prose (chapters) and plans are stored as Markdown files within the repository to ensure versioning and easy diffing [app/novel.go:64-68]().

For details, see [Data Storage & Migration](#2.2) and [Git Integration & Version Control](#2.3).

---

## Configuration & Platform Abstraction

The system abstracts platform-specific details (Windows vs macOS vs Linux) via the `internal/platform` and `internal/config` packages. This includes:
*   **Path Resolution**: Dynamically locating data directories and bundled ONNX libraries [main.go:36-41]().
*   **Encryption**: Securely storing LLM API keys.
*   **Safety**: Using `SafePath` to prevent directory traversal attacks when the AI agent writes files [internal/git/rw.go:92-110]().

For details, see [Configuration & Platform Abstraction](#2.4).

---

## AI Agent Integration

The AI system is integrated deeply into the core architecture. The `agent.Agent` is initialized during `OnStartup` and has access to the `mcp_tools.Registry`, allowing it to perform actions like creating chapters or updating character notes directly via backend stores [app/handler.go:218-221]().

For details, see [AI Agent System](#3).

---

