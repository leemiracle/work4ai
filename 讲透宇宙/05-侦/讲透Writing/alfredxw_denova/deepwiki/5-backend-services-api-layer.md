<!-- source: DeepWiki mcp.deepwiki.com · repo alfredxw/denova · page 5 Backend Services & API Layer · fetched 2026-11-12 -->

# Backend Services & API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent/go.mod
- agent/go.sum
- cmd/denova/main.go
- cmd/denova/main_test.go
- go.mod
- go.sum
- internal/api/handler_lore_classification_test.go
- internal/api/handlers/handler_interactive.go
- internal/api/routes.go
- internal/api/server.go
- internal/app/app.go
- internal/app/chat_app_service.go
- internal/app/interactive_app_service.go
- internal/i18n/i18n.go
- internal/interactive/story.go
- internal/interactive/story_test.go
- internal/workspace/change/limits_test.go
- internal/workspace/change/service_test.go
- internal/workspace/documentreview/service_test.go
- internal/workspace/documentreview/target.go
- scripts/bootstrap.sh
- scripts/restart-backend.sh
- scripts/restart-dev.ps1
- web/pnpm-lock.yaml
- web/src/features/interactive/api.ts
- web/src/features/interactive/components/BranchTimeline.test.tsx
- web/src/features/interactive/components/BranchTimeline.tsx
- web/src/features/interactive/components/InteractiveLayout.test.tsx
- web/src/features/interactive/components/InteractiveLayout.tsx
- web/src/features/interactive/types.ts

</details>



The Denova backend is a high-performance Go application built on the **Hertz** HTTP framework. It serves as the orchestration layer between the React frontend and the underlying Agent Core, filesystem, and LLM providers. The backend follows a service-oriented architecture where a central `App` object aggregates specialized domain services.

## Application Architecture

The core of the backend is the `App` struct, which acts as a facade for the entire system. It manages the lifecycle of the agent execution runtime, workspace file watching, and coordinates transitions between different books or projects.

### The App Object
The `App` struct [internal/app/app.go:39-100]() maintains the global state and provides access to specialized services:
*   **Domain Services**: `interactiveApp`, `loreApp`, `automationApp`, `continualLearning`, etc. [internal/app/app.go:84-96]()
*   **Infrastructure**: `executionRuntime` (Agent Core), `projectRegistry` (Workspace tracking), and `terminals` (PTY management). [internal/app/app.go:48-79]()
*   **Concurrency**: Uses `concurrency.Scope` to manage goroutine lifecycles and `sync.RWMutex` for thread-safe state access. [internal/app/app.go:65-99]()

### Backend Service Map
The following diagram bridges the conceptual "Services" to their concrete Go entities and data stores.

**Diagram: Backend Service to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (internal/app)"
        App["App Struct (app.go)"]
        InteractiveSvc["InteractiveAppService (interactive_app_service.go)"]
        ChatSvc["ChatAppService (chat_app_service.go)"]
        AutomationSvc["AutomationService (automation/service.go)"]
    end

    subgraph "Domain Space"
        AgentCore["Agent Execution Runtime"]
        Workspace["Workspace / File System"]
        StoryStore["Story Store (JSONL)"]
    end

    App --> InteractiveSvc
    App --> ChatSvc
    App --> AutomationSvc
    App --> AgentCore
    
    InteractiveSvc --> StoryStore
    ChatSvc --> AgentCore
    App --> Workspace
```
Sources: [internal/app/app.go:39-100](), [internal/app/interactive_app_service.go:22-26](), [internal/app/chat_app_service.go:43-47]()

## API Layer & Routing

The API is served via the Hertz framework, organized into logical route groups under the `/api` prefix [internal/api/routes.go:21]().

### Route Groups
The routing system is partitioned by domain to ensure clear separation of concerns:
*   **Projects**: `/api/projects/:project_id` — File CRUD, book metadata, and lore management. [internal/api/routes.go:41-62]()
*   **Interactive**: `/api/interactive` — Story branching, director controls, and actor state. [internal/api/routes.go:111-135]() (Note: full interactive routes are defined in the handler file).
*   **Agents**: `/api/agent-runs` — Global and project-specific execution traces. [internal/api/routes.go:24, 100]()
*   **Skills**: `/api/projects/:project_id/skills` — Skill installation (ZIP, GitHub, Remote) and management. [internal/api/routes.go:77-89]()
*   **Continual Learning**: `/api/continual-learning` — Harness optimization and trajectory analysis. [internal/api/routes.go:25-40]()

### Communication Protocols
1.  **RESTful JSON**: Standard request/response for configuration and file operations.
2.  **SSE (Server-Sent Events)**: Used for streaming LLM responses, agent tool execution logs, and real-time workspace events. [internal/api/routes.go:31, 92]()

**Diagram: Request Flow (Natural Language to API Handler)**
```mermaid
sequenceDiagram
    participant User as "User Action (UI)"
    participant Hertz as "Hertz Router (routes.go)"
    participant Handler as "API Handler (handlers/)"
    participant Service as "App Service (internal/app/)"
    
    User->>Hertz: POST /api/interactive/stories
    Hertz->>Handler: HandleInteractiveStoryCreate
    Handler->>Service: app.CreateInteractiveStory()
    Service->>Service: withStoryDirectorDefaults()
    Service-->>User: JSON (StorySummary)
```
Sources: [internal/api/routes.go:19-21](), [internal/app/interactive_app_service.go:72-82](), [web/src/features/interactive/api.ts:17-23]()

## Domain Service Overview

### HTTP API Routes & Handlers
Details the Hertz server configuration, middleware (like `ProjectScopeMiddleware`), and the specific handlers for each feature set.  
For details, see [HTTP API Routes & Handlers](#5.1).

### Configuration System
Manages the hierarchical configuration (TOML) that allows settings to be overridden at the global, user, and workspace levels.  
For details, see [Configuration System](#5.2).

### Workspace & File Management
Handles the physical layout of books on disk, provides safe file operations, and powers the "Document Review" system.  
For details, see [Workspace & File Management](#5.3).

### Book & Project Domain
Defines the structure of a Denova project, including chapter management, character cards, and the `CREATOR.md` instruction set.  
For details, see [Book & Project Domain](#5.4).

### Version Control (Git-backed)
Provides an automated snapshot system using a detached Git repository to allow users to undo agent changes or restore previous book states.  
For details, see [Version Control (Git-backed Snapshots)](#5.5).

### Image Generation Service
An adapter-based service that connects to various providers (OpenAI, ComfyUI, etc.) to generate chapter illustrations and character portraits.  
For details, see [Image Generation Service](#5.6).

### Automations System
A background task runner that evaluates triggers and executes "Host Effects" or agent commands based on schedules or workspace events.  
For details, see [Automations System](#5.7).

## Data Integrity & Persistence
The backend prioritizes local-first storage:
*   **JSONL Journals**: Interactive stories and agent sessions are stored as append-only JSONL files to ensure durability and easy replaying [internal/interactive/story.go:48-53]().
*   **TOML Config**: All settings are human-readable and version-controllable.
*   **Concurrency Control**: The `App` uses a `mu sync.RWMutex` to prevent race conditions during workspace transitions or concurrent API calls [internal/app/app.go:99, 153]().

Sources: [internal/app/app.go:39-100](), [internal/api/routes.go:1-115](), [internal/interactive/story.go:37-45](), [internal/app/interactive_app_service.go:22-41]()

---

