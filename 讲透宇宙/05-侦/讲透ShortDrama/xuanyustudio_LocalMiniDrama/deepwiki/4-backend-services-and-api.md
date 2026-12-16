<!-- source: DeepWiki mcp.deepwiki.com · repo xuanyustudio/LocalMiniDrama · page 4 Backend Services and API · fetched 2026-11-12 -->

# Backend Services and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/migrations/04_async_tasks_columns.sql
- backend-node/package-lock.json
- backend-node/package.json
- backend-node/src/app.js
- backend-node/src/logger.js
- backend-node/src/server.js
- desktop/scripts/initial-migrations/01_init.sql
- desktop/scripts/initial-migrations/04_async_tasks_columns.sql
- frontweb/public/wx.jpg

</details>



The **LocalMiniDrama** backend is a Node.js application built with the Express framework. It serves as the orchestration layer between the Vue 3 frontend and various AI providers (OpenAI, DashScope, Volcengine, etc.). The backend manages the SQLite database, handles asynchronous generation tasks, performs prompt engineering, and coordinates media processing.

## Backend Architecture

The backend follows a modular service-oriented architecture. The application lifecycle begins in `server.js`, which bootstraps the Express instance via `app.js`.

### Core Components

| Component | Responsibility | Key File |
| :--- | :--- | :--- |
| **App Bootstrap** | Config loading, DB initialization, and middleware setup. | [backend-node/src/app.js:10-108]() |
| **Route Registry** | Organization of endpoints under the `/api/v1` prefix. | [backend-node/src/app.js:59-59]() |
| **Database Layer** | SQLite connection management and migration execution. | [backend-node/src/app.js:12-14]() |
| **Middleware** | CORS handling, JSON parsing (10MB limit), and logging. | [backend-node/src/app.js:22-36]() |
| **Static Serving** | Serving project assets from `/static` and frontend from root. | [backend-node/src/app.js:39-78]() |

### System Flow Diagram

The following diagram illustrates the request flow from the "Natural Language Space" (user intent) to the "Code Entity Space" (backend implementation).

**Request Lifecycle and Service Orchestration**
```mermaid
graph TD
    subgraph "Frontend Space"
        UI["Vue Components"]
    end

    subgraph "Backend Entity Space (Express)"
        App["createApp() [app.js]"]
        Router["setupRouter() [routes/index.js]"]
        Config["loadConfig() [config/index.js]"]
        DB["getDb() [db/index.js]"]
        
        App --> Router
        App --> Config
        App --> DB
    end

    subgraph "Service Layer"
        AI_Svc["aiClient.js"]
        Task_Svc["taskService.js"]
        Prompt_Svc["promptI18n.js"]
    end

    UI -- "HTTP POST /api/v1/..." --> Router
    Router --> Prompt_Svc
    Prompt_Svc --> AI_Svc
    AI_Svc -- "Async Poll" --> Task_Svc
    Task_Svc -- "Update Status" --> DB
```
Sources: [backend-node/src/app.js:10-108](), [backend-node/src/server.js:15-29]()

---

## Service Domains

The backend logic is partitioned into specialized services that handle different aspects of the production pipeline.

### AI Client and Configuration
The system uses a unified interface to interact with multiple AI vendors. It abstracts vendor-specific protocols into a single generation API. This layer also manages "Vendor Lock" modes where the system can be restricted to specific providers (e.g., Volcengine or Tongyi) via the configuration file.
*   For details, see [AI Client Abstraction Layer](#4.1) and [AI Configuration Service](#4.2).

### Prompt Engineering
The `promptI18n.js` service manages the construction of complex prompts. It supports multi-language templates, handles continuity snapshots for visual consistency, and allows for runtime prompt overrides without restarting the server.
*   For details, see [Prompt Engineering and Internationalization](#4.3).

### Asset and Library Management
To prevent redundant generation and manage visual assets, the backend implements a library system. This includes global character/scene libraries and drama-scoped assets, supported by deduplication logic to track the source of every image and prompt.
*   For details, see [Asset Library and Deduplication](#4.4).

### Infrastructure Services
Asynchronous operations (like video rendering or batch image generation) are managed via a Task Service. This service tracks the lifecycle of background jobs in the `async_tasks` table. File uploads and project-scoped storage layouts are handled by specialized utility services.
*   For details, see [Upload, Storage, and Task Services](#4.5).

---

## Data Entity Mapping

The backend maps complex production concepts to a relational SQLite schema. The diagram below shows how "Production Concepts" relate to "Database Entities".

**Production Concept to Code Entity Mapping**
```mermaid
erDiagram
    "Drama Project" ||--o{ "Episode" : contains
    "Episode" ||--o{ "Storyboard" : "divided into shots"
    "Storyboard" ||--o{ "Image_Generation" : "produces frame"
    "Storyboard" ||--o{ "Video_Generation" : "produces motion"
    "AI_Service_Config" ||--o{ "Async_Task" : "executes via"

    "Drama Project" {
        string title
        string style
        string status
    }
    "Storyboard" {
        string image_prompt
        string shot_type
        float duration
    }
    "Async_Task" {
        string id
        string status
        string result
    }
```
Sources: [desktop/scripts/initial-migrations/01_init.sql:3-229](), [backend-node/migrations/04_async_tasks_columns.sql:1-5]()

## Server Lifecycle and Middleware

The server handles graceful shutdowns by listening for `SIGINT` and `SIGTERM` signals, ensuring that database connections are closed properly [backend-node/src/server.js:31-42](). 

It also includes a global error handler that specifically detects `LIMIT_FILE_SIZE` errors (16MB limit) and provides user-friendly localized error messages [backend-node/src/app.js:97-105]().

Sources: [backend-node/src/app.js:1-110](), [backend-node/src/server.js:1-43](), [backend-node/src/logger.js:1-46]()

---

