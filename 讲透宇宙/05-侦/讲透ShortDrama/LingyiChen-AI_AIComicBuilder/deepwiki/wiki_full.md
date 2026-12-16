# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- README.md
- docs/v0.2.0-release-article.md
- images/lark-chat.png
- messages/en.json
- messages/ja.json
- messages/ko.json
- next.config.ts
- [src/app/[locale]/layout.tsx](src/app/[locale]/layout.tsx)
- src/proxy.ts

</details>



AI Comic Builder is an AI-powered pipeline designed to transform raw scripts into animated comic videos. It automates the entire creative workflow—from script parsing and character extraction to frame generation and final video assembly—while providing granular control at every stage. [README.md:8-9](), [README.md:138-152]()

The system is built as a **Next.js** application that orchestrates various AI models (text, image, and video) through a unified task queue and provider abstraction layer. [README.md:45-57]()

## Core Workflow

The generation process follows a linear pipeline where each stage enriches the project data. Users can trigger steps individually or use the "Auto-Run" feature to execute the pipeline end-to-end. [messages/en.json:79-80](), [README.md:154-154]()

### Workflow Pipeline
1.  **Script Ingestion**: Upload TXT, DOCX, or PDF files. AI parses the text and identifies story beats. [README.md:26-26](), [docs/v0.2.0-release-article.md:17-23]()
2.  **Character Extraction**: AI extracts characters and generates visual descriptions (Visual IDs). [README.md:30-30](), [docs/v0.2.0-release-article.md:27-31]()
3.  **Character Turnarounds**: Generates four-view reference images (front, side, back, 3/4) to ensure visual consistency. [README.md:31-31](), [messages/en.json:104-104]()
4.  **Shot Splitting**: The script is divided into a professional storyboard with composition and lighting instructions. [README.md:32-32](), [messages/en.json:53-53]()
5.  **Frame Generation**: For each shot, the system generates "First Frame" and "Last Frame" (or Scene Reference Frames) to define motion boundaries. [README.md:33-33](), [messages/en.json:137-140]()
6.  **Video Generation**: AI video models interpolate between frames or follow prompts to create 5-10s clips. [README.md:35-35](), [messages/en.json:55-55]()
7.  **Assembly**: Clips are merged with transitions, burned-in subtitles, and background music. [README.md:36-36](), [messages/en.json:82-82]()

**Sources:** [README.md:138-152](), [docs/v0.2.0-release-article.md:17-48](), [messages/en.json:68-77]()

## System Context: Natural Language to Code Entity

The following diagram illustrates how high-level user actions in "Natural Language Space" map to specific "Code Entity Space" components and API routes.

### User Action Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Parse my script'"]
        B["'Generate character images'"]
        C["'Create the storyboard'"]
        D["'Make the video'"]
    end

    subgraph "Code Entity Space"
        A1["handleScriptParse (Handler)"]
        B1["handleCharacterImage (Handler)"]
        C1["handleShotSplit (Handler)"]
        D1["handleVideoGenerate (Handler)"]
        
        R1["POST /api/projects/[id]/generate"]
        
        T1["TaskType: script-parse"]
        T2["TaskType: character-image"]
        T3["TaskType: shot-split"]
        T4["TaskType: video-generate"]
    end

    A --> R1
    B --> R1
    C --> R1
    D --> R1

    R1 --> T1
    R1 --> T2
    R1 --> T3
    R1 --> T4

    T1 -.-> A1
    T2 -.-> B1
    T3 -.-> C1
    T4 -.-> D1
```
**Sources:** [README.md:159-180](), [messages/en.json:44-55](), [docs/v0.2.0-release-article.md:105-115]()

## Technology Stack

The project utilizes a modern web stack optimized for heavy asynchronous processing and local persistence. [README.md:45-58]()

| Layer | Technologies |
| :--- | :--- |
| **Framework** | Next.js 15 (App Router), React 19 |
| **Styling** | Tailwind CSS 4, Base UI |
| **Database** | SQLite with Drizzle ORM |
| **State** | Zustand (Frontend stores) |
| **i18n** | next-intl (EN, ZH, JA, KO) |
| **AI Text/Image** | OpenAI (GPT/DALL-E), Gemini (Pro/Flash/Imagen), Kling |
| **AI Video** | Seedance, Kling, Veo, WanVideo |
| **Processing** | FFmpeg (fluent-ffmpeg) for video assembly |

**Sources:** [README.md:45-58](), [next.config.ts:1-15](), [src/app/[locale]/layout.tsx:1-31]()

## Codebase Architecture

The application is structured around a centralized generation pipeline that interacts with a SQLite database.

### System Architecture Overview
```mermaid
graph LR
    subgraph "Frontend (src/app/[locale])"
        UI["React Components"]
        Store["Zustand Stores"]
    end

    subgraph "Backend (src/app/api)"
        API["API Routes"]
        Queue["Task Queue (tasks table)"]
    end

    subgraph "Logic (src/lib)"
        Pipe["Pipeline Handlers"]
        Prov["AI Providers"]
        DB["Drizzle Schema"]
    end

    UI --> Store
    Store --> API
    API --> Queue
    Queue --> Pipe
    Pipe --> Prov
    Pipe --> DB
```
**Sources:** [README.md:156-180](), [src/proxy.ts:1-30](), [src/app/[locale]/layout.tsx:49-63]()

## Wiki Navigation

This documentation is organized to help you understand the system from setup to advanced customization.

*   **[Getting Started](#1.1)**: Environment setup, Docker deployment, and database initialization using `pnpm drizzle-kit push`. [README.md:59-101]()
*   **[Application Architecture](#1.2)**: Details on the Next.js structure, i18n routing, and the lifecycle of the task worker. [README.md:156-180]()
*   **Data Model & Database**: Documentation of the SQLite schema (Projects, Episodes, Shots, Assets) and Zustand state management. [README.md:182-189]()
*   **Generation Pipeline**: Deep dives into each stage: Script Import, Character Extraction, Shot Splitting, and Video Generation. [README.md:138-154]()
*   **AI Provider Layer**: How the system abstracts different AI vendors (OpenAI, Gemini, Kling, Seedance) into a unified interface. [README.md:43-43]()
*   **Prompt Engineering**: The slot-based prompt registry that allows for project-level overrides and multilingual generation. [messages/en.json:19-19]()
*   **Frontend UI Components**: Overview of the Storyboard Editor (List/Kanban views) and Project Dashboard. [README.md:190-223]()

**Sources:** [README.md:24-58](), [docs/v0.2.0-release-article.md:1-152]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- Dockerfile
- drizzle/0000_chemical_tyrannus.sql
- drizzle/meta/0000_snapshot.json
- package.json
- pnpm-lock.yaml
- src/lib/ai/index.ts
- src/lib/ai/setup.ts
- src/lib/bootstrap.ts
- src/lib/db/index.ts
- src/lib/import-utils.ts

</details>



This page provides technical instructions for setting up the AI Comic Builder environment. It covers environment configuration, Docker-based deployment, the automated database migration system, and the internal bootstrap sequence required to initialize the generation pipeline.

## Environment Configuration

The application requires specific environment variables to manage data persistence and AI provider authentication.

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `DATABASE_URL` | Connection string for the SQLite database. | `file:./data/aicomic.db` |
| `UPLOAD_DIR` | Filesystem path for storing generated frames and videos. | `./uploads` |
| `OPENAI_API_KEY` | API key for OpenAI (used for text and image generation). | `sk-...` |
| `GEMINI_API_KEY` | API key for Google Gemini (alternative text provider). | `AIza...` |
| `SEEDANCE_API_KEY` | API key for Seedance (video generation provider). | `...` |

**Sources:** [Dockerfile:37-38](), [.env.example:1-4](), [src/lib/ai/setup.ts:11-28]()

---

## Docker Deployment

The `Dockerfile` uses a multi-stage build process to ensure a lightweight production image while including necessary system dependencies for media processing.

### Build Stages
1.  **Base**: Installs `pnpm`, `ffmpeg` (with `libass` for subtitle burn-in), and CJK fonts (`font-noto-cjk`) [Dockerfile:1-8]().
2.  **Dependencies**: Installs native build tools (`python3`, `make`, `g++`) required for `better-sqlite3` [Dockerfile:10-14]().
3.  **Builder**: Runs `pnpm build` to generate the Next.js standalone output [Dockerfile:17-19]().
4.  **Runner**: Configures the production environment, sets default paths, and starts the server [Dockerfile:22-40]().

### Media Dependencies to Code Mapping
The following diagram illustrates how system-level binaries are utilized by the application logic.

**Media Dependency Integration**
```mermaid
graph LR
    subgraph "System_Space"
        FFMPEG["/usr/bin/ffmpeg"]
        FONTS["font-noto-cjk"]
    end

    subgraph "Code_Entity_Space"
        FF_LIB["fluent-ffmpeg"]
        DOCKER["Dockerfile"]
    end

    DOCKER -- "installs" --> FFMPEG
    DOCKER -- "installs" --> FONTS
    FF_LIB -- "invokes" --> FFMPEG
```
**Sources:** [Dockerfile:6-7](), [package.json:23]()

---

## Database Initialization & Migrations

The system uses **Drizzle ORM** with `better-sqlite3`. Database initialization is handled automatically during the bootstrap phase.

### Migration Flow
The `runMigrations` function in `src/lib/db/index.ts` performs the following steps:
1.  **Path Resolution**: Resolves the database path from `DATABASE_URL` [src/lib/db/index.ts:18-22]().
2.  **Table Verification**: Checks for the existence of `__drizzle_migrations` [src/lib/db/index.ts:81-89]().
3.  **Baselining**: If an existing schema is detected (e.g., from a legacy version) but no migration history exists, it calls `baselineMigrations` to record current state without re-running scripts [src/lib/db/index.ts:161-167]().
4.  **Execution**: Runs pending migrations from the `/drizzle` folder using the `migrate` utility [src/lib/db/index.ts:170-171]().

**Sources:** [src/lib/db/index.ts:156-172](), [drizzle/0000_chemical_tyrannus.sql:1-62]()

---

## First-Run Bootstrap Sequence

When the application starts, the `bootstrap()` function in `src/lib/bootstrap.ts` orchestrates the initialization of all core subsystems. This ensures that the database is ready, providers are authenticated, and the background worker is listening for tasks before any user requests are handled.

### Bootstrap Execution Order
1.  **`runMigrations()`**: Ensures the SQLite schema matches the current codebase [src/lib/bootstrap.ts:13]().
2.  **`initializeProviders()`**: Reads environment variables to set the default `AIProvider` and `VideoProvider` [src/lib/bootstrap.ts:16]().
3.  **`registerPipelineHandlers()`**: Maps `TaskType` constants to their respective execution logic (e.g., script parsing, frame generation) [src/lib/bootstrap.ts:19]().
4.  **`startWorker()`**: Begins the polling loop for the asynchronous task queue [src/lib/bootstrap.ts:22]().

### Logic to Entity Mapping
The following diagram maps the natural language "Bootstrap Process" to the specific code entities responsible for each stage.

**Bootstrap Sequence Architecture**
```mermaid
sequenceDiagram
    participant B as "bootstrap()"
    participant DB as "runMigrations()"
    participant AI as "initializeProviders()"
    participant PH as "registerPipelineHandlers()"
    participant W as "startWorker()"

    Note over B: src/lib/bootstrap.ts
    B->>DB: 1. Setup SQLite Schema
    Note right of DB: src/lib/db/index.ts
    B->>AI: 2. Auth AI Services
    Note right of AI: src/lib/ai/setup.ts
    B->>PH: 3. Bind Pipeline Logic
    Note right of PH: src/lib/pipeline/index.ts
    B->>W: 4. Launch Task Queue
    Note right of W: src/lib/task-queue/index.ts
```

**Sources:** [src/lib/bootstrap.ts:8-25](), [src/lib/ai/setup.ts:8-31](), [src/lib/db/index.ts:156-172]()

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- README.md
- docs/v0.2.0-release-article.md
- drizzle/0000_chemical_tyrannus.sql
- drizzle/meta/0000_snapshot.json
- images/lark-chat.png
- next.config.ts
- [src/app/[locale]/layout.tsx](src/app/[locale]/layout.tsx)
- src/lib/ai/index.ts
- src/lib/ai/setup.ts
- src/lib/bootstrap.ts
- src/lib/pipeline/index.ts
- src/proxy.ts

</details>



The AI Comic Builder is built on **Next.js 16** using the **App Router** architecture [README.md:49-49](). It follows a modular design that separates the UI components, the AI provider abstraction layer, a persistent SQLite database, and an asynchronous task-based generation pipeline.

## System Overview

The application is structured into a localized frontend and a backend that manages a long-running generation pipeline.

| Layer | Responsibility | Key Technologies |
|:---|:---|:---|
| **Frontend** | Interactive editors for scripts, characters, and storyboards. | React 19, Tailwind CSS 4, Zustand [README.md:50-50]() |
| **API Layer** | REST endpoints for CRUD operations and task dispatching. | Next.js Route Handlers [README.md:169-169]() |
| **State & Storage** | Persistent storage for project metadata and assets. | SQLite, Drizzle ORM [README.md:52-52]() |
| **Generation Pipeline** | Asynchronous execution of AI-intensive tasks. | Custom Task Queue, FFmpeg [README.md:55-56]() |
| **AI Layer** | Multi-vendor abstraction for Text, Image, and Video. | OpenAI, Gemini, Kling, Seedance [README.md:53-55]() |

### Codebase Structure

The source code is organized into logical domains within the `src/` directory [README.md:159-180]():
- `app/[locale]/`: Localized routing and page layouts.
- `components/`: UI library, divided into base `ui/` and domain-specific `editor/`.
- `lib/`: Core logic including `ai/` providers, `db/` schema, and `pipeline/` handlers.
- `stores/`: Zustand state management for frontend synchronization.

---

## Routing & Localization

The application uses `next-intl` for internationalization [README.md:51-51](). All user-facing routes are nested under a `[locale]` dynamic segment [src/app/[locale]/layout.tsx:33-44]().

### Localized Routing Structure
- **Dashboard**: `/` (mapped to `src/app/[locale]/(dashboard)/page.tsx`) - Project list and creation [README.md:161-163]().
- **Project Editor**: `/project/[id]/` - Root for project-specific management [README.md:163-163]().
  - **Script**: `/project/[id]/script` - Text editor and AI parsing [README.md:164-164]().
  - **Characters**: `/project/[id]/characters` - Visual asset management for actors [README.md:165-165]().
  - **Storyboard**: `/project/[id]/storyboard` - Shot-by-shot generation and editing [README.md:166-166]().
  - **Preview**: `/project/[id]/preview` - Video assembly and final playback [README.md:167-167]().
- **Settings**: `/settings` - Global model and API key configuration [README.md:168-168]().

### User Identification
To support persistent user sessions without a formal login system, the `proxy.ts` middleware generates a random UUID (`ai_comic_uid`) and stores it in a cookie if it does not exist [src/proxy.ts:16-23](). This ID is used by the `FingerprintProvider` to associate database records with specific browser instances [src/app/[locale]/layout.tsx:59-59]().

**Sources:** `src/app/[locale]/layout.tsx`, `src/proxy.ts`, `README.md`

---

## Bootstrap Sequence

The application requires a specific initialization sequence to ensure the database schema, AI providers, and task workers are ready before the server handles requests. This is orchestrated by the `bootstrap()` function [src/lib/bootstrap.ts:8-25]().

### Bootstrap Flow Diagram

```mermaid
graph TD
    subgraph "bootstrap()" [bootstrap.ts]
        A["runMigrations()"] --> B["initializeProviders()"]
        B --> C["registerPipelineHandlers()"]
        C --> D["startWorker()"]
    end

    subgraph "Entity Initialization"
        A -- "drizzle-kit push" --> DB[("SQLite (better-sqlite3)")]
        B -- "env check" --> P["AIProvider / VideoProvider"]
        C -- "mapping" --> Q["Task Queue Handlers"]
        D -- "setInterval" --> W["Polling Worker"]
    end
    
    DB ---|"drizzle/0000_chemical_tyrannus.sql"| A
    P ---|"lib/ai/setup.ts"| B
    Q ---|"lib/pipeline/index.ts"| C
    W ---|"lib/task-queue"| D
```

### Sequence Details
1.  **Migrations**: `runMigrations()` ensures the SQLite database matches the Drizzle schema [src/lib/bootstrap.ts:13-13]().
2.  **AI Providers**: `initializeProviders()` checks environment variables (e.g., `OPENAI_API_KEY`) and registers the default `AIProvider` and `VideoProvider` [src/lib/ai/setup.ts:8-31]().
3.  **Pipeline Registration**: `registerPipelineHandlers()` maps `TaskType` strings (like `shot_split` or `video_generate`) to their respective implementation functions in `src/lib/pipeline/` [src/lib/pipeline/index.ts:11-22]().
4.  **Worker Start**: `startWorker()` initiates the polling mechanism that dequeues and executes tasks from the `tasks` table [src/lib/bootstrap.ts:22-22]().

**Sources:** `src/lib/bootstrap.ts`, `src/lib/ai/setup.ts`, `src/lib/pipeline/index.ts`

---

## Data Flow: Frontend to Backend

The system bridges user interactions with heavy AI processing through an asynchronous task queue.

### Code Entity Interaction Diagram

```mermaid
sequenceDiagram
    participant UI as "Editor UI (React/Zustand)"
    participant API as "API Route (/api/projects/[id]/generate)"
    participant DB as "SQLite (tasks table)"
    participant Worker as "Task Worker (lib/task-queue)"
    participant Pipeline as "Pipeline Handler (lib/pipeline)"

    UI->>API: POST { action: "shot_split" }
    API->>DB: enqueueTask("shot_split", payload)
    API-->>UI: 200 OK (taskId)
    
    loop Polling
        Worker->>DB: dequeueTask()
        DB-->>Worker: Task Record
    end

    Worker->>Pipeline: handleShotSplit(payload)
    Pipeline->>Pipeline: Call AI Providers
    Pipeline->>DB: Update Shots / Assets
    Pipeline-->>Worker: Success
    Worker->>DB: updateTaskStatus("completed")
```

### Component Roles
*   **Zustand Stores**: Manage optimistic UI updates and trigger API calls from the browser [README.md:50-50]().
*   **API Routes**: Validate requests and insert new rows into the `tasks` table [drizzle/0000_chemical_tyrannus.sql:49-62]().
*   **Task Queue**: Acts as a buffer. The `tasks` table stores the `payload` (input parameters) and `result` (output data or errors) [drizzle/0000_chemical_tyrannus.sql:54-56]().
*   **Pipeline Handlers**: Stateless functions that execute the actual logic, such as `handleFrameGenerate` or `handleVideoAssemble` [src/lib/pipeline/index.ts:12-21]().

**Sources:** `drizzle/0000_chemical_tyrannus.sql`, `src/lib/pipeline/index.ts`, `README.md`

---

## Technical Stack Summary

| Component | Implementation |
|:---|:---|
| **Framework** | Next.js (Standalone output) [next.config.ts:8-8]() |
| **Database** | `better-sqlite3` with Drizzle ORM [next.config.ts:9-9]() |
| **AI SDK** | Vercel AI SDK (for text/image) [README.md:53-54]() |
| **Video Processing** | `fluent-ffmpeg` for assembly and subtitles [README.md:56-56]() |
| **I18n** | `next-intl` with middleware-based locale detection [src/proxy.ts:7-10]() |

**Sources:** `next.config.ts`, `README.md`, `src/proxy.ts`

---

# Page: Data Model & Database

# Data Model & Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- drizzle/0009_add_character_visual_hint.sql
- drizzle/0050_add_shot_assets.sql
- drizzle/0051_drop_legacy_shot_columns.sql
- drizzle/meta/_journal.json
- scripts/kling_video.py
- [src/app/api/projects/[id]/route.ts](src/app/api/projects/[id]/route.ts)
- src/lib/db/schema.ts
- src/stores/project-store.ts

</details>



This section provides a high-level overview of the AI Comic Builder data architecture. The system uses a relational model managed by **Drizzle ORM** and persisted in a **SQLite** database. The data model is designed to support multi-episode projects, non-destructive asset versioning, and complex AI generation workflows.

## Core Entities

The data model is organized around the hierarchy of a production pipeline, starting from a high-level project idea down to individual frame assets.

### Entity Relationship Diagram
This diagram maps the logical flow from a `Project` down to the `ShotAssets` generated by AI providers.

```mermaid
erDiagram
    "projects" ||--o{ "episodes" : "contains"
    "projects" ||--o{ "characters" : "defines"
    "episodes" ||--o{ "scenes" : "organized_into"
    "episodes" ||--o{ "episode_characters" : "tracks_cast"
    "scenes" ||--o{ "shots" : "contains"
    "shots" ||--o{ "dialogues" : "has"
    "shots" ||--o{ "shot_assets" : "owns_versions"
    "episodes" ||--o{ "storyboard_versions" : "versions"

    "projects" {
        string id PK
        string title
        string generationMode "keyframe | reference"
        string status "draft | processing | completed"
    }
    "episodes" {
        string id PK
        string projectId FK
        integer sequence
        string scriptHash
    }
    "shot_assets" {
        string id PK
        string shotId FK
        string type "first_frame | last_frame | reference | ..."
        integer assetVersion
        integer isActive
        string fileUrl
    }
```
**Sources:** [src/lib/db/schema.ts:3-179]()

### Key Table Roles
*   **`projects`**: The root container. Stores global settings like `generationMode` (Keyframe vs. Reference) and `useProjectPrompts` [src/lib/db/schema.ts:3-28]().
*   **`episodes`**: Represents a single installment. Tracks its own script, outline, and target duration [src/lib/db/schema.ts:30-61]().
*   **`characters`**: Definitions of visual appearance (`visualHint`), physical traits (`heightCm`, `bodyType`), and a history of reference images [src/lib/db/schema.ts:63-81]().
*   **`shots`**: The atomic unit of the storyboard. Contains metadata for motion, camera direction, and transitions [src/lib/db/schema.ts:179-191]().
*   **`shot_assets`**: A unified table for all AI-generated artifacts. It handles images and videos using a type-discriminator and versioning logic [src/lib/db/schema.ts:143-177]().

For a complete field-by-field breakdown, see **[Schema Reference](#2.1)**.

## Asset Versioning Strategy

The system employs a **non-destructive versioning pattern** within the `shot_assets` table. Instead of overwriting files, every generation attempt creates a new row.

*   **`isActive`**: Only one row per `type` and `sequenceInType` is marked `1`. This is the "current" version shown in the UI.
*   **`assetVersion`**: An auto-incrementing integer (per shot/type) used to track history.
*   **`type`**: Distinguishes between `first_frame`, `last_frame`, `reference`, and video outputs.

This allows users to "roll back" to previous AI generations if a newer one is less desirable.

For details on implementation and helper utilities, see **[Shot Asset Versioning](#2.2)**.

## Migration History

The database schema is evolved using Drizzle Kit migrations located in `/drizzle`. The system tracks changes through a journaled history.

| Milestone | Migration Tag | Key Changes |
| :--- | :--- | :--- |
| **Initial Setup** | `0000_chemical_tyrannus` | Basic projects and shots tables. |
| **Multi-Episode** | `0010_add_episodes` | Migration from project-only to episode-based hierarchy. |
| **Unified Assets** | `0050_add_shot_assets` | Introduced the `shot_assets` table to replace flat columns in `shots`. |
| **Cleanup** | `0051_drop_legacy_shot_columns` | Removed `first_frame`, `last_frame`, and `video_url` from the `shots` table. |

**Sources:** [drizzle/meta/_journal.json:1-307](), [drizzle/0050_add_shot_assets.sql:1-21](), [drizzle/0051_drop_legacy_shot_columns.sql:1-18]()

## State Management

The frontend mirrors the database structure using **Zustand** stores. These stores handle data hydration from the API and provide helper functions to navigate the complex asset relationships.

### Code Entity Mapping
This diagram shows how the frontend `useProjectStore` maps the flat database response into an enriched object for the UI.

```mermaid
graph LR
    subgraph "Database (SQLite)"
        DB_S["shots table"]
        DB_A["shot_assets table"]
    end

    subgraph "Frontend (Zustand)"
        STORE["useProjectStore"]
        S_OBJ["Shot Object"]
        A_HELP["Asset Helpers"]
    end

    DB_S -->|GET /api/projects/:id| STORE
    DB_A -->|Joined & Filtered| STORE
    STORE --> S_OBJ
    S_OBJ -->|"assets: ShotAsset[]"| A_HELP
    
    A_HELP -->|"getFirstFrameUrl()"| UI["Storyboard UI"]
    A_HELP -->|"getAssetHistoryForSlot()"| HIST["History Drawer"]
```
**Sources:** [src/stores/project-store.ts:88-157](), [src/app/api/projects/[id]/route.ts:55-104]()

For details on store implementation and optimistic updates, see **[Frontend State Management](#2.3)**.

---

# Page: Schema Reference

# Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- drizzle/0007_add_storyboard_versions.sql
- drizzle/0009_add_character_visual_hint.sql
- drizzle/0010_add_episodes.sql
- drizzle/0014_add_prompt_templates.sql
- drizzle/0022_add_episode_script_hash.sql
- drizzle/0023_add_project_outline.sql
- drizzle/0024_add_episode_outline.sql
- drizzle/0025_add_character_relations.sql
- drizzle/0050_add_shot_assets.sql
- drizzle/0051_drop_legacy_shot_columns.sql
- drizzle/0052_add_agents.sql
- drizzle/meta/_journal.json
- scripts/kling_video.py
- [src/app/api/projects/[id]/route.ts](src/app/api/projects/[id]/route.ts)
- src/lib/db/schema.ts
- src/stores/project-store.ts

</details>



This page provides a detailed technical reference for the AI Comic Builder database schema. The system utilizes **SQLite** as the primary data store, managed via **Drizzle ORM**. The schema is designed to support multi-episode projects, non-destructive versioning of AI-generated assets, and a modular prompt engineering system.

## Database Architecture Overview

The database is structured around a hierarchical relationship: `projects` contain `episodes`, which contain `scenes` and `shots`. AI-generated artifacts (images and videos) are decoupled from the core `shots` table into a unified `shot_assets` table to support versioning and multiple generation modes (Keyframe vs. Reference).

### Entity Relationship Diagram

This diagram illustrates the core relationships between the primary code entities defined in `src/lib/db/schema.ts`.

Title: Core Entity Relationships
```mermaid
erDiagram
    projects ||--o{ episodes : "contains"
    projects ||--o{ characters : "defines"
    projects ||--o{ storyboard_versions : "tracks"
    episodes ||--o{ scenes : "segments"
    episodes ||--o{ shots : "contains"
    episodes ||--o{ episode_characters : "junction"
    scenes ||--o{ shots : "groups"
    shots ||--o{ shot_assets : "owns (versioned)"
    shots ||--o{ dialogues : "contains"
    characters ||--o{ episode_characters : "junction"
    characters ||--o{ character_relations : "defines"
    projects ||--o{ agent_bindings : "configures"
    agents ||--o{ agent_bindings : "bound_to"
```
Sources: [src/lib/db/schema.ts:1-200](), [drizzle/0052_add_agents.sql:1-22](), [drizzle/0010_add_episodes.sql:1-14]()

---

## Core Tables

### projects
The top-level container for all creative work. It stores global settings and the overarching story idea.
*   **Fields:**
    *   `id` (text, PK): Unique identifier.
    *   `userId` (text): Owner ID for multi-tenant isolation [src/lib/db/schema.ts:5]().
    *   `status`: Enum (`draft`, `processing`, `completed`) [src/lib/db/schema.ts:10-14]().
    *   `generationMode`: Default mode for the project (`keyframe` or `reference`) [src/lib/db/schema.ts:16]().
    *   `useProjectPrompts`: Boolean flag (0/1) to determine if project-specific prompt overrides should be used [src/lib/db/schema.ts:17]().

### episodes
Allows splitting a project into multiple segments. Each episode has its own script and video output.
*   **Fields:**
    *   `projectId` (text, FK): References `projects.id`.
    *   `sequence` (integer): Order of the episode in the project.
    *   `scriptHash` (text): Used to detect if the script has changed since the last generation [src/lib/db/schema.ts:50]().
*   **Note:** When episodes were introduced, a migration backfilled existing projects into a default "Episode 1" [drizzle/0010_add_episodes.sql:17-30]().

### characters
Stores visual and narrative metadata for AI consistency.
*   **Fields:**
    *   `referenceImage`: URL to the current active reference image.
    *   `referenceImageHistory`: JSON array of previous reference image URLs [src/lib/db/schema.ts:72]().
    *   `scope`: Enum (`main`, `guest`). Guest characters are scoped to specific episodes [src/lib/db/schema.ts:73]().
    *   `visualHint`: Descriptive keywords used in prompt construction [drizzle/0009_add_character_visual_hint.sql:1]().

### scenes
Used to group shots logically (e.g., by location or lighting).
*   **Fields:**
    *   `lighting`, `colorPalette`: Metadata used to influence shot generation within the scene [src/lib/db/schema.ts:118-119]().

### shots
The atomic unit of the storyboard.
*   **Fields:**
    *   `motionScript`, `videoScript`: Instructions for video generation providers.
    *   `cameraDirection`: e.g., "static", "pan left", "zoom in".
    *   `isStale`: Boolean flag indicating if upstream changes (script/character) require regeneration [src/lib/db/schema.ts:193]().

Sources: [src/lib/db/schema.ts:3-200](), [drizzle/0010_add_episodes.sql:1-60]()

---

## Asset & Versioning System

### shot_assets
A unified table for all generated artifacts. It replaces legacy columns in the `shots` table to allow for non-destructive updates.

| Field | Type | Description |
| :--- | :--- | :--- |
| `type` | Enum | `first_frame`, `last_frame`, `reference`, `keyframe_video`, `reference_video` [src/lib/db/schema.ts:148-156](). |
| `sequenceInType` | Integer | Index for multi-asset types (e.g., multiple reference images) [src/lib/db/schema.ts:157](). |
| `assetVersion` | Integer | Incremental version number for the specific slot [src/lib/db/schema.ts:158](). |
| `isActive` | Integer | 1 if this is the current version displayed in the UI [src/lib/db/schema.ts:159](). |
| `meta` | Text (JSON) | Provider-specific metadata (e.g., `sceneName`) [src/stores/project-store.ts:51](). |

### storyboard_versions
Snapshots of the entire shot list for an episode.
*   When a new version is created, the system clones the current shot list and assigns it a new `versionId` [drizzle/0007_add_storyboard_versions.sql:9-26]().

Sources: [src/lib/db/schema.ts:143-177](), [src/stores/project-store.ts:24-52](), [drizzle/0050_add_shot_assets.sql:1-22]()

---

## Prompt & Agent System

### prompt_templates
Stores modular prompt segments.
*   **Fields:**
    *   `promptKey`: Identifies the pipeline stage (e.g., `shot_split`, `video_generate`).
    *   `slotKey`: Identifies the specific editable part of the prompt.
    *   `scope`: `global` or `project` [drizzle/0014_add_prompt_templates.sql:6]().

### agents & agent_bindings
Defines external AI workflows (e.g., Dify, Coze) that can be bound to specific pipeline tasks.
*   **agent_bindings**: Maps a `project_id` and a task `category` to a specific `agent_id` [drizzle/0052_add_agents.sql:15-21]().

Sources: [drizzle/0014_add_prompt_templates.sql:1-40](), [drizzle/0052_add_agents.sql:1-22]()

---

## Technical Data Flow

This diagram bridges the **Natural Language Space** (User Inputs) to the **Code Entity Space** (Database Records) through the internal API and Store logic.

Title: Data Flow: Script to Assets
```mermaid
graph TD
    User["User Input (Script/Idea)"] -- "POST /api/projects" --> ProjectEntity["projects Table"]
    ProjectEntity -- "handleScriptParse()" --> EpisodeEntity["episodes Table"]
    EpisodeEntity -- "handleShotSplit()" --> ShotEntity["shots Table"]
    
    subgraph "Asset Generation"
        ShotEntity -- "enqueueTask(FRAME_GEN)" --> TaskQueue["tasks Table"]
        TaskQueue -- "AIProvider.generateImage()" --> ShotAssetEntity["shot_assets Table"]
    end

    subgraph "State Management"
        ShotAssetEntity -- "apiFetch()" --> ProjectStore["useProjectStore (Zustand)"]
        ProjectStore -- "activeAssets()" --> UI["Storyboard UI"]
    end
```
Sources: [src/app/api/projects/[id]/route.ts:16-125](), [src/stores/project-store.ts:80-158](), [src/lib/db/schema.ts:143-177]()

### Key Helper Functions for Assets
The system uses specific helpers in `src/stores/project-store.ts` to navigate the `shot_assets` table:
*   `activeAssets(shot)`: Filters assets where `isActive === 1` [src/stores/project-store.ts:93-95]().
*   `getAssetHistoryForSlot(shot, type, sequenceInType)`: Retrieves all versions for a specific slot, sorted by `assetVersion` desc [src/stores/project-store.ts:101-109]().
*   `getFirstFrameUrl(shot)`: Specialized getter for the primary keyframe [src/stores/project-store.ts:112-118]().

Sources: [src/stores/project-store.ts:80-186]()

---

# Page: Shot Asset Versioning

# Shot Asset Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- drizzle/0009_add_character_visual_hint.sql
- drizzle/0050_add_shot_assets.sql
- drizzle/0051_drop_legacy_shot_columns.sql
- scripts/kling_video.py
- [src/app/api/projects/[id]/shots/[shotId]/assets/[assetId]/activate/route.ts](src/app/api/projects/[id]/shots/[shotId]/assets/[assetId]/activate/route.ts)
- [src/app/api/projects/[id]/shots/[shotId]/assets/route.ts](src/app/api/projects/[id]/shots/[shotId]/assets/route.ts)
- src/lib/shot-asset-utils.ts

</details>



The AI Comic Builder employs a non-destructive versioning pattern for all generated artifacts (images and videos) associated with a shot. Instead of overwriting files or database columns, the system utilizes a unified `shot_assets` table to track every generation attempt, allowing users to browse history and switch between different versions of a frame or video.

## The Unified `shot_assets` Table

The `shot_assets` table replaces legacy columns in the `shots` table (such as `first_frame` or `video_url`) with a flexible, slot-based architecture [drizzle/0051_drop_legacy_shot_columns.sql:1-18]().

### Asset Types and Slots
An "Asset Slot" is uniquely identified by the triplet: `(shotId, type, sequenceInType)`.

| Type | Description |
| :--- | :--- |
| `first_frame` | The starting keyframe of a shot. |
| `last_frame` | The ending keyframe of a shot. |
| `reference` | Static reference images used for character or style consistency. |
| `keyframe_video` | Videos generated using image-to-video (I2V) with first/last frames. |
| `reference_video` | Videos generated using text-to-video (T2V) with a reference image. |

The `sequenceInType` field allows multiple assets of the same type (e.g., multiple reference images) to exist for a single shot [src/lib/shot-asset-utils.ts:34]().

### Versioning Implementation
The versioning logic follows a "Insert-and-Flip" pattern:
1.  **Insert**: When a new generation is triggered, a new row is inserted into `shot_assets` [src/lib/shot-asset-utils.ts:221]().
2.  **Increment**: The `assetVersion` is calculated as `max(existing_version) + 1` for that specific slot [src/lib/shot-asset-utils.ts:168]().
3.  **Flip**: The `isActive` flag of the previous version is set to `0`, and the new row is set to `1` [src/lib/shot-asset-utils.ts:179-184]().

**Sources:** [src/lib/db/schema.ts](), [drizzle/0050_add_shot_assets.sql:1-17](), [src/lib/shot-asset-utils.ts:1-10]()

---

## Data Flow: Asset Creation and Activation

The following diagram illustrates the transition from a user request to the database entities.

### Natural Language to Code Entity Mapping: Generation
"User clicks 'Regenerate First Frame' in the UI" -> `insertAssetVersion`

```mermaid
graph TD
    User["User Action: Regenerate"] -- "POST /api/.../generate" --> Handler["Pipeline Handler (e.g., handleFrameGenerate)"]
    Handler -- "input.prompt" --> Utils["insertAssetVersion()"]
    
    subgraph "Database: shot_assets table"
        V1["Row: ID_1, version: 1, is_active: 0"]
        V2["Row: ID_2, version: 2, is_active: 1"]
    end
    
    Utils -- "1. Deactivate current" --> V1
    Utils -- "2. Insert new row" --> V2
```
**Sources:** [src/lib/shot-asset-utils.ts:149-223](), [src/app/api/projects/[id]/shots/[shotId]/assets/route.ts:122-138]()

### Natural Language to Code Entity Mapping: Version Switching
"User selects a previous version from the history list" -> `activateAssetVersion`

```mermaid
graph TD
    UI["VersionCompare UI"] -- "POST /.../assets/[assetId]/activate" --> Route["activate/route.ts"]
    Route -- "assetId" --> Lib["activateAssetVersion()"]
    
    Lib -- "SQL: UPDATE is_active=0" --> Old["Previous Active Row"]
    Lib -- "SQL: UPDATE is_active=1" --> Target["Selected Target Row"]
```
**Sources:** [src/app/api/projects/[id]/shots/[shotId]/assets/[assetId]/activate/route.ts:19-55](), [src/lib/shot-asset-utils.ts:265-290]()

---

## Shot Asset Utility Functions

The `shot-asset-utils.ts` file provides the core logic for interacting with the versioned schema.

### `insertAssetVersion(input: UpsertAssetInput)`
This is the primary function for adding new artifacts. It handles:
*   Automatic version incrementing [src/lib/shot-asset-utils.ts:168]().
*   Deactivating existing active rows [src/lib/shot-asset-utils.ts:179-184]().
*   Inheriting metadata (characters, scene names) from the previous version if not explicitly provided [src/lib/shot-asset-utils.ts:187-200]().

### `getActiveAsset(shotId, type, sequenceInType)`
Retrieves the single row where `isActive = 1` for the specified slot. This is used by the frontend to display the "current" state of the storyboard [src/lib/shot-asset-utils.ts:88-106]().

### `patchAsset(assetId, patch)`
Updates an existing row in place. This is typically used by the Task Worker to update the `status` to `completed` and save the `fileUrl` once an AI provider finishes generation [src/lib/shot-asset-utils.ts:226-254]().

### `loadShotLegacyView(shotRow, assets)`
A compatibility helper that maps the flat `shot_assets` array back into a structured object (e.g., `shot.firstFrame`, `shot.videoUrl`) expected by legacy frontend components [src/lib/shot-asset-utils.ts:296-335]().

**Sources:** [src/lib/shot-asset-utils.ts:17-46](), [src/lib/shot-asset-utils.ts:149-151]()

---

## API Implementation

### Asset Synchronization (`PUT /api/.../assets`)
The `assets/route.ts` handler manages bulk updates to a shot's assets, specifically for types like `reference` where multiple items exist.
*   **Sync Logic**: It groups submitted items by `type`, identifies rows to delete (those missing from the payload), and performs a patch or insert for the rest [src/app/api/projects/[id]/shots/[shotId]/assets/route.ts:72-105]().
*   **Safety**: Operations are scoped by `type`; updating `reference` images will not accidentally modify `first_frame` rows [src/app/api/projects/[id]/shots/[shotId]/assets/route.ts:21-23]().

### Version Activation (`POST /api/.../activate`)
Allows the frontend to "roll back" or "roll forward" to a specific `assetId`.
*   It validates that the asset belongs to the specified shot before calling `activateAssetVersion` [src/app/api/projects/[id]/shots/[shotId]/assets/[assetId]/activate/route.ts:43-52]().

**Sources:** [src/app/api/projects/[id]/shots/[shotId]/assets/route.ts:1-26](), [src/app/api/projects/[id]/shots/[shotId]/assets/[assetId]/activate/route.ts:1-10]()

---

# Page: Frontend State Management

# Frontend State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drizzle/meta/_journal.json
- [src/app/[locale]/project/[id]/preview/page.tsx](src/app/[locale]/project/[id]/preview/page.tsx)
- [src/app/[locale]/project/[id]/script/page.tsx](src/app/[locale]/project/[id]/script/page.tsx)
- [src/app/[locale]/project/[id]/storyboard/page.tsx](src/app/[locale]/project/[id]/storyboard/page.tsx)
- [src/app/api/projects/[id]/route.ts](src/app/api/projects/[id]/route.ts)
- src/components/agent-picker.tsx
- src/lib/db/schema.ts
- src/lib/staleness.ts
- src/stores/agent-store.ts
- src/stores/episode-store.ts
- src/stores/project-store.ts
- src/stores/prompt-template-store.ts

</details>



The AI Comic Builder utilizes **Zustand** for client-side state management. The architecture is designed to handle complex relational data (Projects → Episodes → Shots → Assets) while maintaining UI responsiveness through optimistic updates and specialized asset helpers.

## Overview of Stores

The application state is partitioned into domain-specific stores located in `src/stores/`. These stores manage data fetching via `apiFetch`, local optimistic state, and synchronization with the SQLite backend.

| Store | Purpose | Key Responsibilities |
| :--- | :--- | :--- |
| `useProjectStore` | Project & Storyboard | Hydrates the current project, manages shots, and provides asset resolution logic. |
| `useEpisodeStore` | Episode CRUD | Handles episode creation, deletion, and sequence reordering. |
| `useAgentStore` | External Agents | Manages available AI agents and their project-level category bindings. |
| `usePromptTemplateStore` | Prompt Customization | Manages slot-based prompt editing, local overrides, and dirty state tracking. |
| `useModelStore` | Model Configuration | Tracks available providers and global/project model selections. |

**Sources:** [src/stores/project-store.ts:209-217](), [src/stores/episode-store.ts:21-33](), [src/stores/agent-store.ts:16-23](), [src/stores/prompt-template-store.ts:19-61]()

---

## Project Store & Asset Management

`useProjectStore` is the primary store for the storyboard editor. It handles the complex "Unified Asset" model where a single `Shot` can have multiple `ShotAsset` records representing different versions or generation modes (Keyframe vs. Reference).

### Unified Asset Data Flow
The store consumes data from `/api/projects/[id]`, which performs a bulk-load of all asset versions to enable historical navigation in the UI [src/app/api/projects/[id]/route.ts:55-65]().

Title: Project Data Hydration
```mermaid
graph TD
    subgraph "Server (API)"
        A["GET /api/projects/[id]"] --> B["Fetch Project + Episodes"]
        B --> C["Fetch Shots"]
        C --> D["Fetch ALL ShotAssets (History)"]
        D --> E["Group Assets by shotId"]
    end
    
    subgraph "Client (useProjectStore)"
        F["fetchProject()"] -- "apiFetch" --> A
        E -- "JSON Response" --> G["setProject(data)"]
        G --> H["UI Components"]
    end
    
    subgraph "Asset Helpers"
        H --> I["activeAssets(shot)"]
        H --> J["getAssetHistoryForSlot()"]
    end
```
**Sources:** [src/app/api/projects/[id]/route.ts:55-70](), [src/stores/project-store.ts:224-233]()

### Asset Access Helpers
Because the `shot_assets` table is unified, the frontend uses helper functions to filter and retrieve specific artifacts from the `shot.assets` array.

*   **`activeAssets(shot)`**: Returns only assets where `isActive === 1` [src/stores/project-store.ts:93-95]().
*   **`getFirstFrameUrl(shot)`**: Retrieves the URL for the `first_frame` type at `sequenceInType: 0` [src/stores/project-store.ts:112-118]().
*   **`getAssetHistoryForSlot(shot, type, seq)`**: Filters assets by type and sequence, sorted by `assetVersion` descending for version history UI [src/stores/project-store.ts:101-109]().

**Sources:** [src/stores/project-store.ts:80-186]()

---

## Episode Management & Reordering

`useEpisodeStore` manages the lifecycle of episodes within a project. It implements **Optimistic Updates** for reordering to ensure the UI feels instantaneous.

### Reorder Pattern
When a user drags an episode to a new position, `reorderEpisodes` updates the local `sequence` fields and sorts the array before the API call completes.

Title: Episode Reordering Logic
```mermaid
sequenceDiagram
    participant UI as EpisodeCard (Drag)
    participant Store as useEpisodeStore
    participant API as /api/projects/[id]/episodes/reorder

    UI->>Store: reorderEpisodes(orderedIds)
    Note over Store: 1. Update local sequence numbers<br/>2. Sort episodes array
    Store->>API: PUT { orderedIds }
    Note over API: Update SQLite sequence fields
    API-->>Store: 200 OK
    Note over Store: Sync confirmed
```
**Sources:** [src/stores/episode-store.ts:83-98](), [src/lib/db/schema.ts:30-61]()

---

## Agent & Prompt Stores

### Agent Bindings
`useAgentStore` facilitates the mapping of specific AI agents (e.g., from Coze or Dify) to pipeline tasks (categories) like `script_generate` or `character_extract`.
*   **`fetchBindings(projectId)`**: Retrieves project-specific agent overrides [src/stores/agent-store.ts:37-45]().
*   **`setBinding(...)`**: Persists a category-to-agent mapping via `PUT /api/projects/[id]/agent-bindings` [src/stores/agent-store.ts:47-54]().

### Prompt Template State
`usePromptTemplateStore` manages the complex state of the Prompt Editor, which supports both "Slot Mode" (editing specific variables) and "Advanced Mode" (editing the raw template).

*   **Content Priority**: The store resolves content using the chain: `editedSlots` (Local) > `serverOverrides` (DB) > `registry` (Default) [src/stores/prompt-template-store.ts:124-134]().
*   **Dirty Tracking**: `isDirty(promptKey)` checks if the local `editedSlots` differs from the saved state to prompt for save [src/stores/prompt-template-store.ts:136-139]().

**Sources:** [src/stores/agent-store.ts:25-55](), [src/stores/prompt-template-store.ts:63-151]()

---

## Synchronization & Staleness

The frontend state reflects the "Staleness" logic managed by the backend. When a project script is updated, the backend marks downstream entities as stale [src/lib/staleness.ts:13-36]().

*   **UI Reflection**: The `Shot` interface includes an `isStale` boolean [src/stores/project-store.ts:73]().
*   **API Trigger**: Updating a script via `PATCH /api/projects/[id]` triggers `markDownstreamStale`, which the frontend store picks up on the next `fetchProject` call [src/app/api/projects/[id]/route.ts:174-176]().

Title: State Synchronization & Staleness
```mermaid
graph LR
    subgraph "useProjectStore"
        Update["updateScript(text)"]
    end
    
    subgraph "Backend"
        Route["PATCH /api/projects/[id]"]
        Stale["markDownstreamStale()"]
        SQL["UPDATE shots SET is_stale = 1"]
    end
    
    Update -- "apiFetch" --> Route
    Route --> Stale
    Stale --> SQL
    SQL -.->|Next Fetch| Update
```
**Sources:** [src/lib/staleness.ts:13-36](), [src/app/api/projects/[id]/route.ts:174-176](), [src/stores/project-store.ts:73]()

---

# Page: Generation Pipeline

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/v0.2.0-release-article.md
- drizzle/0000_chemical_tyrannus.sql
- drizzle/meta/0000_snapshot.json
- images/lark-chat.png
- src/lib/ai/index.ts
- src/lib/ai/setup.ts
- src/lib/bootstrap.ts
- src/lib/pipeline/index.ts

</details>



The **Generation Pipeline** is the core engine of AI Comic Builder, orchestrating the transition from raw text input to a fully assembled video. It is designed as a series of modular, asynchronous stages managed by a centralized task queue. This architecture allows for human intervention at key milestones—such as refining character descriptions or adjusting storyboards—before proceeding to resource-intensive generation steps.

### Pipeline Overview

The pipeline follows a linear logical flow but supports concurrent execution for shot-level tasks. The high-level sequence is as follows:

1.  **Ingestion**: Script import (TXT/PDF/DOCX) or manual drafting.
2.  **Analysis**: Character extraction and automatic episode splitting.
3.  **Visualization**: Shot splitting (storyboarding) and character reference image generation.
4.  **Asset Generation**: Frame generation (continuity-aware) followed by video segment generation.
5.  **Assembly**: Final video stitching, subtitle burning, and BGM mixing.

#### Logical Workflow Diagram
The following diagram illustrates the progression of data through the system's functional stages.

"Pipeline Workflow"
```mermaid
graph TD
    subgraph "Ingestion & Analysis"
        A["Script Input"] --> B["Script Parsing"]
        B --> C["Character Extraction"]
        C --> D["Episode Splitting"]
    end

    subgraph "Creative Visualization"
        D --> E["Shot Splitting"]
        E --> F["Frame Generation"]
    end

    subgraph "Production"
        F --> G["Video Generation"]
        G --> H["Video Assembly"]
    end

    style A stroke-dasharray: 5 5
    style H stroke-width:4px
```

**Sources:**
- [README.md:141-151]()
- [src/lib/pipeline/index.ts:11-22]()

---

### Task Orchestration

The pipeline is powered by an asynchronous worker system. When a user triggers a generation action (e.g., "Generate Storyboard"), the system does not execute the logic immediately. Instead, it creates a entry in the `tasks` table, which is then picked up by a background worker.

#### Code Entity Space: Task Execution
This diagram bridges the high-level task types to the specific handler functions defined in the codebase.

"Task-to-Handler Mapping"
```mermaid
graph LR
    subgraph "Task Queue (tasks table)"
        T1["Task: script_parse"]
        T2["Task: character_extract"]
        T3["Task: shot_split"]
        T4["Task: frame_generate"]
        T5["Task: video_generate"]
    end

    subgraph "Pipeline Handlers (src/lib/pipeline/)"
        H1["handleScriptParse"]
        H2["handleCharacterExtract"]
        H3["handleShotSplit"]
        H4["handleFrameGenerate"]
        H5["handleVideoGenerate"]
    end

    T1 --> H1
    T2 --> H2
    T3 --> H3
    T4 --> H4
    T5 --> H5

    subgraph "Infrastructure"
        W["startWorker()"] -- "polls" --> T1
        RH["registerHandlers()"] -- "binds" --> H1
    end
```

**Sources:**
- [src/lib/task-queue/index.ts:1-22]() (Implicitly referenced via registration)
- [src/lib/pipeline/index.ts:1-22]()
- [src/lib/bootstrap.ts:18-22]()

---

### Pipeline Stages

Detailed documentation for each stage can be found in the child pages linked below.

#### 1. Task Queue System
The backbone of the pipeline. It manages the `tasks` table in SQLite, handles atomic task claiming (via `dequeueTask`), and manages retries.
*For details, see [Task Queue System](#3.1).*

#### 2. Script Ingestion & Parsing
Handles the conversion of raw documents into structured data. It utilizes `mammoth` for DOCX and `unpdf` for PDF files. The output is a structured project outline or a set of episodes.
*For details, see [Script Import & Parsing](#3.2) and [Script Generation (Outline & Draft)](#3.3).*

#### 3. Character & Storyboard Management
Extracts character entities into the `characters` table and splits scripts into individual `shots`. This stage focuses on maintaining visual consistency through character reference cards and cinematic descriptions.
*For details, see [Character Extraction & Management](#3.4) and [Shot Splitting & Storyboard](#3.5).*

#### 4. Frame & Video Generation
The generative core. Frame generation uses a "temporal continuity chain" (linking `last_frame` of a shot to `first_frame` of the next). Video generation then uses these frames as anchors for image-to-video diffusion.
*For details, see [Frame Generation](#3.6) and [Video Generation](#3.7).*

#### 5. Final Assembly
The post-production stage. It uses `fluent-ffmpeg` to merge individual `.mp4` shot assets, burn subtitles from the `dialogues` table, and apply cross-fade transitions.
*For details, see [Video Assembly & Post-Processing](#3.8).*

---

### System Initialization

The pipeline is initialized during the application bootstrap sequence. This ensures that providers are configured and handlers are registered before the worker begins polling.

"Bootstrap Sequence"
```mermaid
sequenceDiagram
    participant B as bootstrap.ts
    participant D as db/index.ts
    participant P as ai/setup.ts
    participant H as pipeline/index.ts
    participant W as task-queue/index.ts

    B->>D: runMigrations()
    B->>P: initializeProviders()
    B->>H: registerPipelineHandlers()
    H->>W: registerHandlers(handlers)
    B->>W: startWorker()
```

**Sources:**
- [src/lib/bootstrap.ts:8-25]()
- [src/lib/ai/setup.ts:8-31]()
- [src/lib/pipeline/index.ts:11-22]()
- [drizzle/0000_chemical_tyrannus.sql:49-62]()

---

# Page: Task Queue System

# Task Queue System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/api/projects/[id]/characters/[characterId]/costumes/route.ts](src/app/api/projects/[id]/characters/[characterId]/costumes/route.ts)
- [src/app/api/tasks/[id]/route.ts](src/app/api/tasks/[id]/route.ts)
- src/lib/pipeline/character-extract.ts
- src/lib/pipeline/index.ts
- src/lib/task-queue/queue.ts

</details>



The **Task Queue System** is a robust, asynchronous processing engine built on SQLite. it manages long-running AI generation tasks—such as script parsing, image generation, and video assembly—outside the request-response lifecycle. This ensures the application remains responsive while heavy workloads are processed in the background.

## Architecture Overview

The system follows a producer-consumer pattern where the Next.js API routes (producers) enqueue tasks into a `tasks` table, and a background worker (consumer) polls for and executes these tasks using registered pipeline handlers.

### Task State Machine & Data Flow

The following diagram illustrates the lifecycle of a task from creation to completion or failure, mapping logical states to the `tasks` table in the SQLite database.

**Task Lifecycle Diagram**
```mermaid
graph TD
    subgraph "Producer (API Routes)"
        A["enqueueTask()"] -->|"INSERT"| B[("tasks table")]
    end

    subgraph "Consumer (Worker Loop)"
        B -->|"dequeueTask() atomic claim"| C["Status: 'running'"]
        C --> D{"Execute Handler"}
        D -->|"Success"| E["completeTask()"]
        D -->|"Error"| F{"Retry Available?"}
        F -->|"Yes"| G["failTask() -> Status: 'pending'"]
        F -->|"No"| H["failTask() -> Status: 'failed'"]
        G --> B
        E -->|"Status: 'completed'"| I[("Result stored")]
    end
```
**Sources:** [src/lib/task-queue/queue.ts:7-92](), [src/lib/task-queue/worker.ts:1-50]() (referenced by logic)

## Core Components

### 1. Database Schema (`tasks`)
The system uses the `tasks` table as a persistent queue. Key fields include:
*   `status`: `pending`, `running`, `completed`, `failed`.
*   `type`: The `TaskType` identifying which handler to run.
*   `payload`: JSON blob containing task-specific parameters (e.g., `projectId`, `modelConfig`).
*   `retries` / `maxRetries`: Tracks execution attempts.
*   `scheduledAt`: Optional timestamp for delayed execution.

**Sources:** [src/lib/task-queue/queue.ts:15-28](), [src/lib/task-queue/types.ts:1-20]() (referenced by type)

### 2. Atomic Dequeue Logic
To prevent race conditions where multiple worker instances might claim the same task, `dequeueTask` uses an atomic SQL subquery. It updates a single record's status to `running` only if it is currently `pending` and its `scheduledAt` time has passed.

**Sources:** [src/lib/task-queue/queue.ts:31-50]()

### 3. Pipeline Handlers
The queue is decoupled from the logic it executes. Handlers are registered globally via `registerHandlers`. In the AI Comic Builder, these are centralized in the pipeline module.

| TaskType | Handler Function | Purpose |
| :--- | :--- | :--- |
| `script_outline` | `handleScriptOutline` | Generates a high-level story structure. |
| `script_parse` | `handleScriptParse` | Converts raw text into structured screenplay data. |
| `character_extract` | `handleCharacterExtract` | Identifies characters and relations from text. |
| `character_image` | `handleCharacterImage` | Generates consistent character turnaround sheets. |
| `shot_split` | `handleShotSplit` | Breaks scenes into individual camera shots. |
| `frame_generate` | `handleFrameGenerate` | Generates first/last frames for storyboard shots. |
| `video_generate` | `handleVideoGenerate` | Invokes video AI models (Kling, Seedance, etc.). |
| `video_assemble` | `handleVideoAssemble` | Merges shots into a final video file with FFmpeg. |

**Sources:** [src/lib/pipeline/index.ts:1-22](), [src/lib/pipeline/character-extract.ts:27-141]()

## Execution & Error Handling

### The Worker Loop
The system runs a polling worker (typically initialized during the application bootstrap). Every 2 seconds, it calls `dequeueTask()`. If a task is found, it looks up the handler in the internal registry and executes it.

### Retry Logic
If a handler throws an error, `failTask()` is invoked:
1.  It increments the `retries` count [src/lib/task-queue/queue.ts:70-71]().
2.  If `retries < maxRetries`, the status is reset to `pending` for a future attempt [src/lib/task-queue/queue.ts:73-81]().
3.  If retries are exhausted, the status is set to `failed` and the error message is persisted [src/lib/task-queue/queue.ts:83-91]().

## Code Entity Mapping

The following diagram bridges the high-level task concepts to the specific code entities and files that implement them.

**Entity Mapping Diagram**
```mermaid
classDiagram
    class QueueAPI {
        <<File: queue.ts>>
        +enqueueTask(params)
        +dequeueTask()
        +completeTask(id, result)
        +failTask(id, error)
    }

    class PipelineRegistry {
        <<File: pipeline/index.ts>>
        +registerPipelineHandlers()
    }

    class CharacterExtractHandler {
        <<File: character-extract.ts>>
        +handleCharacterExtract(task)
    }

    class TaskTable {
        <<Database Table>>
        +id: string
        +type: TaskType
        +status: string
        +payload: json
    }

    QueueAPI ..> TaskTable : "Writes/Reads"
    PipelineRegistry ..> CharacterExtractHandler : "Registers"
    PipelineRegistry ..> QueueAPI : "Uses registerHandlers"
```
**Sources:** [src/lib/task-queue/queue.ts:1-101](), [src/lib/pipeline/index.ts:1-22](), [src/lib/pipeline/character-extract.ts:27-34]()

## Implementation Example: Character Extraction
When a `character_extract` task is processed:
1.  The `handleCharacterExtract` function is called with the task object [src/lib/pipeline/character-extract.ts:27]().
2.  It resolves the necessary AI prompts and providers [src/lib/pipeline/character-extract.ts:36-41]().
3.  It parses the AI's JSON response, handling both legacy and modern formats [src/lib/pipeline/character-extract.ts:47-60]().
4.  It performs AI-based deduplication against existing "main" characters in the project [src/lib/pipeline/character-extract.ts:65-86]().
5.  Finally, it inserts new records into the `characters` and `characterRelations` tables [src/lib/pipeline/character-extract.ts:90-138]().

**Sources:** [src/lib/pipeline/character-extract.ts:27-141]()

---

# Page: Script Import & Parsing

# Script Import & Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- messages/zh.json
- [src/app/[locale]/project/[id]/import/page.tsx](src/app/[locale]/project/[id]/import/page.tsx)
- [src/app/api/projects/[id]/import/characters/route.ts](src/app/api/projects/[id]/import/characters/route.ts)
- [src/app/api/projects/[id]/import/generate/route.ts](src/app/api/projects/[id]/import/generate/route.ts)
- [src/app/api/projects/[id]/import/split/route.ts](src/app/api/projects/[id]/import/split/route.ts)
- [src/app/api/projects/[id]/upload-script/route.ts](src/app/api/projects/[id]/upload-script/route.ts)
- src/components/editor/script-editor.tsx
- src/components/editor/upload-script-dialog.tsx
- src/lib/ai/prompts/import-character-extract.ts
- src/lib/ai/providers/gemini.ts
- src/lib/pipeline/script-outline.ts
- src/lib/pipeline/script-parse.ts

</details>



The **Script Import Pipeline** is responsible for transforming raw storytelling materials—ranging from creative ideas to structured documents—into a structured project format consisting of characters, relationships, and episodes. It handles the transition from unstructured natural language to structured database entities through a multi-stage automated workflow.

## Pipeline Architecture

The system supports two primary entry points for script ingestion:
1.  **Manual Creation**: Users provide a "Creative Idea" which is then expanded into an Outline and a Script using LLMs [src/components/editor/script-editor.tsx:17-150]().
2.  **Document Import**: Users upload existing files (`.txt`, `.docx`, `.pdf`) which are parsed and automatically segmented into episodes and characters [src/app/[locale]/project/[id]/import/page.tsx:144-211]().

### The Four-Step Import Flow
When a document is uploaded via the `ImportPage`, it triggers a sequential pipeline monitored by `import_logs` [src/app/[locale]/project/[id]/import/page.tsx:47-52]().

| Step | Name | Technical Handler / Route | Description |
| :--- | :--- | :--- | :--- |
| **1** | **Text Parse** | `api/projects/[id]/import/parse` | Extracts raw text from binary formats (PDF/DOCX) using `mammoth` and `unpdf` [src/app/api/projects/[id]/upload-script/route.ts:19-47](). |
| **2** | **Character Extract** | `api/projects/[id]/import/characters` | Concurrently processes text chunks to identify characters, appearance frequency, and visual descriptions [src/app/api/projects/[id]/import/characters/route.ts:63-110](). |
| **3** | **Auto-Episode Split** | `api/projects/[id]/import/split` | Segments the full text into logical episodes based on narrative arcs and character presence [src/app/api/projects/[id]/import/split/route.ts:54-111](). |
| **4** | **Episode Creation** | `api/projects/[id]/import/generate` | Persists the structured data into the `episodes`, `characters`, and `character_relations` tables [src/app/api/projects/[id]/import/generate/route.ts:58-144](). |

### Import Pipeline Data Flow
This diagram illustrates the transition from a physical file to database entities managed by `Drizzle ORM`.

Title: Script Import Sequence
```mermaid
sequenceDiagram
    participant U as User (ImportPage)
    participant API as Next.js API Routes
    participant LLM as AI Provider (Gemini/OpenAI)
    participant DB as SQLite (Drizzle)

    U->>API: POST /import/parse (File)
    API->>API: extractText (mammoth/unpdf)
    API-->>U: { text, charCount }

    U->>API: POST /import/characters (text)
    API->>LLM: generateText (chunked text)
    LLM-->>API: JSON (characters + relations)
    API-->>U: { characters, relationships }

    U->>API: POST /import/split (text + charNames)
    API->>LLM: generateText (script_split prompt)
    LLM-->>API: JSON (episode list)
    API-->>U: { episodes }

    U->>API: POST /import/generate (final payload)
    API->>DB: insert characters
    API->>DB: insert character_relations
    API->>DB: insert episodes
    API->>DB: insert episode_characters
    API-->>U: 201 Created
```
Sources: [src/app/[locale]/project/[id]/import/page.tsx:144-211](), [src/app/api/projects/[id]/import/generate/route.ts:26-156](), [src/app/api/projects/[id]/upload-script/route.ts:35-47]()

## Implementation Details

### File Parsing & Chunking
Since LLMs have context window limits, the system employs a chunking strategy. The `chunkText` utility splits documents at paragraph boundaries (`\n{2,}`) to maintain narrative coherence, targeting approximately 10,000 characters per chunk [src/app/api/projects/[id]/upload-script/route.ts:53-73]().

*   **PDF**: Handled via `unpdf` using `Uint8Array` buffers [src/app/api/projects/[id]/upload-script/route.ts:29-33]().
*   **DOCX**: Handled via `mammoth.extractRawText` [src/app/api/projects/[id]/upload-script/route.ts:23-27]().
*   **TXT**: Direct UTF-8 string conversion [src/app/api/projects/[id]/upload-script/route.ts:19-21]().

### Character Extraction Logic
The extraction process in `api/projects/[id]/import/characters` performs concurrent requests for all text chunks [src/app/api/projects/[id]/import/characters/route.ts:66-105]().
1.  **Deduplication**: Merges characters by name (case-insensitive).
2.  **Frequency Analysis**: Sums appearances across chunks.
3.  **Classification**: Characters appearing $\ge 2$ times are marked as `scope: "main"`, otherwise `scope: "guest"` [src/app/api/projects/[id]/import/characters/route.ts:132-138]().
4.  **Visual Specification**: The `IMPORT_CHARACTER_EXTRACT_SYSTEM` prompt forces the LLM to generate professional cinematography-grade descriptions, including body type, facial features, and specific wardrobe breakdowns [src/lib/ai/prompts/import-character-extract.ts:1-42]().

### Script Generation (Creative Workflow)
For users starting from an idea, the `ScriptEditor` component manages a two-stage generation [src/components/editor/script-editor.tsx:150-200]():
1.  **`handleGenerateOutline`**: Calls the `script_outline` action to create a high-level narrative structure [src/lib/pipeline/script-outline.ts:9-47]().
2.  **`handleGenerateScript`**: Uses the outline to generate a full screenplay. If the outline is missing, it is automatically generated first [src/components/editor/script-editor.tsx:161-194]().

### Task Queue Integration
While the import UI uses direct API calls for immediate feedback, the system also supports background parsing via the `Task Queue`. The `handleScriptParse` function registers as a pipeline handler and, upon completion, automatically enqueues a `character_extract` task to continue the chain [src/lib/pipeline/script-parse.ts:10-53]().

## Logging & State Tracking
Every step of the import process is recorded in the `import_logs` table via `addImportLog` [src/app/api/projects/[id]/import/characters/route.ts:58-61](). This allows the `ImportPage` to:
*   Resume interrupted imports by fetching historical logs [src/app/[locale]/project/[id]/import/page.tsx:95-121]().
*   Display real-time progress and error messages for each chunk being processed [src/app/[locale]/project/[id]/import/page.tsx:128-133]().

Title: Code Entity Mapping
| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Import Log Utility** | `addImportLog` | `src/lib/import-utils.ts` |
| **Parsing Route** | `POST` | `src/app/api/projects/[id]/upload-script/route.ts` |
| **Character Prompt** | `IMPORT_CHARACTER_EXTRACT_SYSTEM` | `src/lib/ai/prompts/import-character-extract.ts` |
| **Outline Handler** | `handleScriptOutline` | `src/lib/pipeline/script-outline.ts` |
| **Task Handler** | `handleScriptParse` | `src/lib/pipeline/script-parse.ts` |

Sources: [src/app/api/projects/[id]/import/characters/route.ts:9](), [src/lib/pipeline/script-parse.ts:10](), [src/lib/pipeline/script-outline.ts:9](), [src/app/api/projects/[id]/upload-script/route.ts:86]()

---

# Page: Script Generation (Outline & Draft)

# Script Generation (Outline & Draft)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/docker-publish.yml
- messages/zh.json
- [src/app/[locale]/project/[id]/episodes/[episodeId]/layout.tsx](src/app/[locale]/project/[id]/episodes/[episodeId]/layout.tsx)
- [src/app/[locale]/project/[id]/episodes/[episodeId]/preview/page.tsx](src/app/[locale]/project/[id]/episodes/[episodeId]/preview/page.tsx)
- [src/app/[locale]/project/[id]/episodes/[episodeId]/script/page.tsx](src/app/[locale]/project/[id]/episodes/[episodeId]/script/page.tsx)
- src/components/editor/project-nav.tsx
- src/components/editor/script-editor.tsx
- src/lib/ai/prompts/script-generate.ts
- src/lib/ai/prompts/script-parse.ts
- src/lib/pipeline/script-outline.ts

</details>



The Script Generation stage is the entry point of the AI Comic Builder creative workflow. It provides a specialized environment for developing a creative idea into a structured screenplay, either through manual writing or AI-assisted generation. This stage is primarily managed by the `ScriptEditor` component and supported by specialized pipeline handlers for generating outlines and parsing raw text into structured scenes.

## Component Overview: ScriptEditor

The `ScriptEditor` serves as the central interface for script development. It handles two primary data entities: the **Creative Idea** (a high-level concept) and the **Script** (the full screenplay) [src/components/editor/script-editor.tsx:17-19]().

### Key Features
*   **Streaming Token Delivery**: Both outline and script generation utilize `ReadableStream` to provide real-time feedback as the AI generates text [src/components/editor/script-editor.tsx:114-124]().
*   **Debounced Auto-save**: Changes to the idea, outline, or script are persisted to the database automatically. The `persistNow` function is triggered 1.5 seconds after the last keystroke or on component blur [src/components/editor/script-editor.tsx:46-74]().
*   **Contextual Generation**: If a user attempts to generate a script without an outline, the system automatically triggers an outline generation step first [src/components/editor/script-editor.tsx:161-194]().

### Data Flow: Script Persistence
The following diagram illustrates how user input in the `ScriptEditor` is synchronized with the SQLite database via the `useProjectStore` and API routes.

**Diagram: Script State Synchronization**
```mermaid
graph TD
    subgraph "Frontend (Browser)"
        A["ScriptEditor UI"] -- "onChange" --> B["useProjectStore (Zustand)"]
        B -- "scheduleSave (1.5s debounce)" --> C["persistNow()"]
        C -- "PATCH /api/projects/:id" --> D["apiFetch"]
    end

    subgraph "Backend (Next.js API)"
        D --> E["Route Handler"]
        E -- "db.update(projects)" --> F[("SQLite DB")]
    end
```
Sources: [src/components/editor/script-editor.tsx:46-74](), [src/stores/project-store.ts:19-19]()

## Generation Pipelines

Script generation is divided into two distinct pipeline actions: `script_outline` and `script_generate`.

### 1. Outline Generation (`handleScriptOutline`)
This handler takes a creative idea and produces a structured story outline. It uses the `script_outline` prompt key from the `PROMPT_REGISTRY` [src/lib/pipeline/script-outline.ts:20-23]().

*   **Logic**: It resolves the AI provider based on the user's `modelConfig`, calls `ai.generateText`, and updates either the `projects` or `episodes` table depending on the scope [src/lib/pipeline/script-outline.ts:25-44]().
*   **Streaming**: While the handler itself returns a final object, the API route that calls it leverages the provider's streaming capabilities to pipe tokens to the `ScriptEditor` [src/components/editor/script-editor.tsx:114-124]().

### 2. Script Generation & Parsing
The system supports two ways to reach a final screenplay:
1.  **Direct Generation**: Generating a full script from an idea and outline using `buildScriptGeneratePrompt` [src/lib/ai/prompts/script-generate.ts:15-34]().
2.  **Parsing**: Converting unstructured text into a machine-readable JSON format via `SCRIPT_PARSE_SYSTEM` and `handleScriptParse` [src/lib/ai/prompts/script-parse.ts:1-37]().

**Diagram: Script Generation Logic Flow**
```mermaid
sequenceDiagram
    participant UI as "ScriptEditor"
    participant API as "POST /api/projects/:id/generate"
    participant H as "handleScriptOutline / handleScriptParse"
    participant AI as "AIProvider (OpenAI/Gemini/etc)"

    UI->>API: { action: "script_outline", payload: { idea } }
    API->>H: Invoke handler
    H->>AI: ai.generateText(systemPrompt, userPrompt)
    AI-->>H: Text Stream
    H-->>API: Stream Response
    API-->>UI: ReadableStream (Tokens)
    UI->>UI: setOutline(fullText)
    UI->>UI: persistNow()
```
Sources: [src/components/editor/script-editor.tsx:93-139](), [src/lib/pipeline/script-outline.ts:9-47]()

## Implementation Details

### Auto-Save Mechanism
The `persistNow` function is a critical utility within the editor to prevent data loss. It checks if a save is already in progress via `savingRef` and determines the correct API endpoint based on whether the user is editing a project-level script or a specific episode [src/components/editor/script-editor.tsx:46-67]().

| Function | Role | Trigger |
| :--- | :--- | :--- |
| `scheduleSave` | Manages the debounce timer | `onChange` events in Textareas |
| `persistNow` | Performs the actual `PATCH` request | Debounce timeout, `onBlur`, or Unmount |
| `handleSave` | Immediate manual save | "Save" button click |

Sources: [src/components/editor/script-editor.tsx:46-91]()

### Prompt Construction
The system uses a language-aware prompt builder for script generation. The `detectLanguage` utility ensures that the AI responds in the same language as the user's input (Chinese, Japanese, Korean, or English) [src/lib/ai/prompts/script-generate.ts:8-13]().

The `buildScriptGeneratePrompt` enforces a **Strict Format**:
*   **Section 1 (视觉风格)**: Machine-readable visual style.
*   **Section 2 (角色描述)**: Key:Value blocks for character attributes.
*   **Section 3 (场景)**: Free-form screenplay prose [src/lib/ai/prompts/script-generate.ts:24-27]().

### Parsing for Pipeline Ingestion
Before a script can proceed to the "Shot Splitting" stage, it must be parsed. The `SCRIPT_PARSE_SYSTEM` instructs the AI to output a JSON object containing a `title`, `synopsis`, and an array of `scenes` [src/lib/ai/prompts/script-parse.ts:1-24](). This structured data is essential for the downstream extraction of characters and dialogue.

Sources: [src/lib/ai/prompts/script-parse.ts:1-48](), [src/lib/ai/prompts/script-generate.ts:15-34]()

---

# Page: Character Extraction & Management

# Character Extraction & Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drizzle/0049_add_character_image_history.sql
- [src/app/[locale]/project/[id]/characters/page.tsx](src/app/[locale]/project/[id]/characters/page.tsx)
- [src/app/[locale]/project/[id]/episodes/[episodeId]/characters/page.tsx](src/app/[locale]/project/[id]/episodes/[episodeId]/characters/page.tsx)
- [src/app/api/projects/[id]/character-relations/[relationId]/route.ts](src/app/api/projects/[id]/character-relations/[relationId]/route.ts)
- [src/app/api/projects/[id]/character-relations/route.ts](src/app/api/projects/[id]/character-relations/route.ts)
- [src/app/api/projects/[id]/characters/[characterId]/costumes/route.ts](src/app/api/projects/[id]/characters/[characterId]/costumes/route.ts)
- [src/app/api/projects/[id]/characters/[characterId]/route.ts](src/app/api/projects/[id]/characters/[characterId]/route.ts)
- [src/app/api/projects/[id]/characters/route.ts](src/app/api/projects/[id]/characters/route.ts)
- [src/app/api/projects/[id]/continuity-check/route.ts](src/app/api/projects/[id]/continuity-check/route.ts)
- [src/app/api/projects/[id]/download/route.ts](src/app/api/projects/[id]/download/route.ts)
- src/components/editor/character-card.tsx
- src/components/editor/character-relations.tsx
- src/components/editor/version-compare.tsx
- src/lib/pipeline/character-extract.ts
- src/lib/task-queue/queue.ts

</details>



Character management in AI Comic Builder encompasses the automated identification of characters from screenplays, visual asset generation, and the maintenance of complex relationships and costumes across project episodes.

## Character Extraction Pipeline

The extraction process is triggered via the `handleCharacterExtract` function, typically registered as a handler for the `character_extract` task type in the `task-queue` [src/lib/pipeline/character-extract.ts:27-27]().

### Extraction Workflow
1.  **Prompt Resolution**: The system fetches the `character_extract` prompt from the `PROMPT_REGISTRY` using `resolvePrompt`, allowing for project-specific overrides [src/lib/pipeline/character-extract.ts:36-39]().
2.  **LLM Processing**: The screenplay is sent to the AI provider to extract character names, descriptions, and visual hints [src/lib/pipeline/character-extract.ts:42-45]().
3.  **Deduplication**: If extracting for a specific episode, the system performs an AI-driven deduplication step. It compares newly extracted names against existing "main" characters to avoid creating duplicate entities for aliases or nicknames [src/lib/pipeline/character-extract.ts:65-85]().
4.  **Persistence**: Extracted characters are saved to the `characters` table with a specific `scope` ("main" or "guest") [src/lib/pipeline/character-extract.ts:88-108]().
5.  **Relationship Extraction**: The pipeline also extracts interpersonal relationships and persists them in the `character_relations` table [src/lib/pipeline/character-extract.ts:111-138]().

### Character Data Flow: Script to Database
The following diagram illustrates how natural language script elements are transformed into structured database entities.

Character Extraction Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Script["Screenplay Text"]
        Desc["Character Descriptions"]
        RelText["Interaction Context"]
    end

    subgraph "Code Entity Space"
        HCE["handleCharacterExtract (Function)"]
        AI["resolveAIProvider (Factory)"]
        Dedupe["Deduplication Logic"]
    end

    subgraph "Database Space (SQLite)"
        TChar["characters (Table)"]
        TRel["character_relations (Table)"]
    end

    Script --> HCE
    HCE --> AI
    AI --> Desc
    AI --> RelText
    Desc --> Dedupe
    Dedupe --> TChar
    RelText --> TRel
```
Sources: [src/lib/pipeline/character-extract.ts:27-141](), [src/lib/db/schema.ts]()

## Character Management UI

The primary interface for managing characters is the `CharacterCard` component and the project-level characters page.

### Character Card Features
*   **Visual History**: The system maintains a `reference_image_history` column (JSON array of file paths) [drizzle/0049_add_character_image_history.sql:1-1](). Users can cycle through previous versions of generated character images using navigation arrows on the card [src/components/editor/character-card.tsx:168-185]().
*   **Visual Hints**: Users can manually edit `visualHint` fields to influence future image generation [src/components/editor/character-card.tsx:83-90]().
*   **Scope Management**: Characters are categorized into "Main" (project-wide) or "Guest" (episode-specific). Guest characters can be "promoted" to Main status, which clears their specific `episodeId` association [src/app/api/projects/[id]/characters/[characterId]/route.ts:40-45]().
*   **Manual Uploads**: Supports direct image uploads via the `/upload` API route to bypass AI generation [src/components/editor/character-card.tsx:114-132]().

### Character Relations
The `CharacterRelations` component allows users to define directed relationships between characters (e.g., "ally", "enemy", "lover") [src/components/editor/character-relations.tsx:10-12](). These relations are used by the LLM during shot splitting and frame generation to ensure consistent character dynamics.

## Technical Implementation

### Key Database Entities
| Entity | Role |
| :--- | :--- |
| `characters` | Stores name, description, visual hints, and the current `referenceImage`. |
| `character_relations` | Join table for character A/B relationships with types and descriptions. |
| `character_costumes` | Stores costume overrides (name, description, reference image) for specific scenes. |
| `episode_characters` | (Conceptual) Linked via `episodeId` in the `characters` table for guest scoping. |

Sources: [src/lib/db/schema.ts](), [src/lib/pipeline/character-extract.ts:90-106]()

### API Endpoints
*   `PATCH /api/projects/[id]/characters/[characterId]`: Updates character metadata or scope [src/app/api/projects/[id]/characters/[characterId]/route.ts:7-57]().
*   `POST /api/projects/[id]/character-relations`: Creates a new relationship link [src/app/api/projects/[id]/character-relations/route.ts:23-58]().
*   `POST /api/projects/[id]/characters/[characterId]/costumes`: Manages costume variations for specific visual consistency [src/app/api/projects/[id]/characters/[characterId]/costumes/route.ts:34-55]().

### System Component Map
The diagram below bridges the UI components to the underlying API and Pipeline handlers.

Component to Backend Mapping
```mermaid
graph LR
    subgraph "Frontend UI"
        CCard["CharacterCard (Component)"]
        CRel["CharacterRelations (Component)"]
        ECharPage["EpisodeCharactersPage (Page)"]
    end

    subgraph "API Layer"
        CRoute["/api/projects/[id]/characters/[charId]"]
        GRoute["/api/projects/[id]/generate"]
        RRoute["/api/projects/[id]/character-relations"]
    end

    subgraph "Pipeline / Logic"
        HCE["handleCharacterExtract"]
        BCI["handleBatchCharacterImage"]
    end

    CCard -- "PATCH" --> CRoute
    CRel -- "POST/GET" --> RRoute
    ECharPage -- "POST {action: character_extract}" --> GRoute
    GRoute -- "Task Queue" --> HCE
    ECharPage -- "POST {action: batch_character_image}" --> GRoute
    GRoute -- "Task Queue" --> BCI
```
Sources: [src/components/editor/character-card.tsx:83-105](), [src/app/[locale]/project/[id]/episodes/[episodeId]/characters/page.tsx:39-47](), [src/app/api/projects/[id]/characters/[characterId]/route.ts:7-11]()

## Image Generation & Continuity
Character images are generated using the `single_character_image` or `batch_character_image` actions [src/app/[locale]/project/[id]/episodes/[episodeId]/characters/page.tsx:73-75](). The system uses `buildCharacterTurnaroundPrompt` to create consistent 4-view character sheets which then serve as visual anchors for all subsequent shot generations [src/components/editor/character-card.tsx:16]().

When downloading project assets, character reference images are exported into a dedicated `characters/` directory within the ZIP archive, using sanitized character names for filenames [src/app/api/projects/[id]/download/route.ts:58-64]().

Sources: [src/app/api/projects/[id]/download/route.ts:58-64](), [src/components/editor/character-card.tsx:96-104]()

---

# Page: Shot Splitting & Storyboard

# Shot Splitting & Storyboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drizzle/0007_add_storyboard_versions.sql
- [src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx](src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx)
- [src/app/api/projects/[id]/shots/[shotId]/route.ts](src/app/api/projects/[id]/shots/[shotId]/route.ts)
- src/components/editor/characters-inline-panel.tsx
- src/components/editor/shot-drawer.tsx
- src/components/editor/shot-kanban.tsx
- src/lib/ai/prompts/ref-image-prompts.ts
- src/lib/ai/prompts/registry.ts
- src/lib/ai/prompts/shot-split.ts
- src/lib/pipeline/shot-split.ts

</details>



The Shot Splitting pipeline is the bridge between a high-level screenplay and the granular asset generation required for video production. It decomposes an episode's script into a sequence of technically detailed shots, grouped by scenes, and enriched with AI-optimized metadata for downstream frame and video generation.

## Shot Split Pipeline

The `handleShotSplit` function orchestrates the transformation of a text screenplay into structured database entities (`scenes`, `shots`, and `dialogues`).

### Data Flow & Implementation
1.  **Context Aggregation**: The handler fetches project-level metadata, including character descriptions, character relationships, world settings, and color palettes [src/lib/pipeline/shot-split.ts:20-83]().
2.  **Prompt Resolution**: It resolves the `shot_split` system prompt using the `resolvePrompt` utility, which checks for project-specific overrides before falling back to the global registry [src/lib/pipeline/shot-split.ts:68-71]().
3.  **AI Generation**: It calls the `generateText` method of the resolved AI provider with a payload containing the screenplay and aggregated context [src/lib/pipeline/shot-split.ts:89-92]().
4.  **Structured Persistence**:
    *   **Scenes**: Groups shots into logical environments. Each scene record includes lighting and color palette metadata [src/lib/pipeline/shot-split.ts:157-166]().
    *   **Shots**: Inserts individual shot metadata (duration, motion script, camera direction) into the `shots` table [src/lib/pipeline/shot-split.ts:108-129]().
    *   **Dialogues**: Links spoken lines to specific characters and shots [src/lib/pipeline/shot-split.ts:132-147]().

### Proportional Tiers
The system uses `buildShotSplitSystem` to construct a prompt that enforces movement magnitude based on shot duration. This ensures that a 15-second shot has significantly more visual progression than a 5-second shot [src/lib/ai/prompts/shot-split.ts:1-17]().

| Duration Tier | Expected Visual Change |
| :--- | :--- |
| **8s or less** | Changes proportional to duration (subtle) |
| **Tier 1 (up to 60% max)** | Subtle to medium (head turns, minor camera drift) |
| **Tier 2 (60% - 85% max)** | Medium (character relocation, clear camera movement) |
| **Tier 3 (85% - 100% max)** | Significant (crossing frame, major actions, large pans) |

**Sources:** [src/lib/pipeline/shot-split.ts:11-182](), [src/lib/ai/prompts/shot-split.ts:1-57]()

---

## Prompt Construction & Fields

The `shot_split` prompt instructs the AI to generate fields specifically designed for Seedance-style video models and image-to-video workflows.

### Key Shot Fields
*   **`motionScript`**: A detailed, time-stamped breakdown (e.g., "0-2s: ...") of every physical movement in the shot, used for human review and complex reasoning [src/lib/ai/prompts/shot-split.ts:166-175]().
*   **`videoScript`**: A concise, 30-60 word prose description that serves as the primary prompt for video generation models. It follows a strict format: `Character (Visual Identifier) + Action + Camera Movement` [src/lib/ai/prompts/shot-split.ts:177-191]().
*   **`startFrame` / `endFrame`**: Natural language descriptions used by the **Frame Generation** pipeline to create the visual anchors for the video [src/lib/ai/prompts/shot-split.ts:101-118]().
*   **`referenceImagePrompts`**: Descriptions for environment-only or prop-only reference images used in "Reference Mode" generation [src/lib/ai/prompts/shot-split.ts:64-75]().

### Prompt System Architecture
The following diagram illustrates how natural language requirements are mapped to system entities during the shot splitting process.

**Shot Split Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Script["Screenplay Text"]
        NL_Style["Visual Style & Palette"]
        NL_Chars["Character Biographies"]
    end

    subgraph "Code Entity Space (src/lib/pipeline/shot-split.ts)"
        Handler["handleShotSplit()"]
        PromptBuilder["buildShotSplitPrompt()"]
        Resolver["resolvePrompt('shot_split')"]
        DB_Scene["Table: scenes"]
        DB_Shot["Table: shots"]
        DB_Dialogue["Table: dialogues"]
    end

    NL_Script --> Handler
    NL_Style --> PromptBuilder
    NL_Chars --> PromptBuilder
    PromptBuilder --> Handler
    Resolver --> Handler
    Handler --> DB_Scene
    Handler --> DB_Shot
    Handler --> DB_Dialogue
```
**Sources:** [src/lib/ai/prompts/shot-split.ts:19-57](), [src/lib/ai/prompts/registry.ts:92-126](), [src/lib/pipeline/shot-split.ts:101-150]()

---

## Storyboard Management

The Storyboard UI provides two primary views for managing the generation lifecycle: **List View** and **Kanban View**.

### EpisodeStoryboardPage UI
The `EpisodeStoryboardPage` component manages the state of shot assets and triggers batch generation tasks [src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx:51-81]().

*   **List View**: Organizes shots by `scenes`. It allows for detailed editing of `motionScript` and `videoScript` via the `ShotDrawer` [src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx:113-136]().
*   **Kanban View**: Visualizes the production pipeline. Shots move through columns based on asset readiness [src/components/editor/shot-kanban.tsx:85-124]().
    *   **Needs Frames**: Missing `first_frame` or `last_frame`.
    *   **Needs Prompt**: Missing `videoPrompt`.
    *   **Needs Video**: Missing the final video asset.
    *   **Done**: All assets generated.
*   **Batch Generation**: Users can trigger generation for all shots in a specific column (e.g., "Generate all missing frames") [src/components/editor/shot-kanban.tsx:142-161]().

### Versioning & Comparison
The system supports multiple storyboard versions via the `storyboard_versions` table [drizzle/0007_add_storyboard_versions.sql:1-7]().
*   **Version Compare**: The `VersionCompare` component allows users to view assets from two different versions side-by-side to evaluate AI output consistency [src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx:79-80]().
*   **Shot Metadata Updates**: The `PATCH /api/projects/[id]/shots/[shotId]` route handles updates to metadata fields like `cameraDirection`, `duration`, and `videoPrompt` [src/app/api/projects/[id]/shots/[shotId]/route.ts:20-84]().

**Storyboard Production Flow**
```mermaid
graph LR
    subgraph "Frontend (src/components/editor/)"
        UI_Kanban["ShotKanban"]
        UI_Drawer["ShotDrawer"]
        UI_Compare["VersionCompare"]
    end

    subgraph "API & State (src/stores/)"
        Store_Proj["useProjectStore"]
        API_Gen["POST /api/projects/:id/generate"]
        API_Shot["PATCH /api/projects/:id/shots/:sid"]
    end

    UI_Kanban -- "Batch Action" --> API_Gen
    UI_Drawer -- "Update Metadata" --> API_Shot
    API_Shot -- "Sync" --> Store_Proj
    Store_Proj -- "Render" --> UI_Compare
```

**Sources:** [src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx:113-165](), [src/components/editor/shot-kanban.tsx:45-56](), [src/app/api/projects/[id]/shots/[shotId]/route.ts:51-81]()

---

# Page: Frame Generation

# Frame Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/api/projects/[id]/generate/route.ts](src/app/api/projects/[id]/generate/route.ts)
- src/components/editor/shot-card.tsx
- src/lib/ai/prompts/blocks.ts
- src/lib/ai/prompts/frame-generate.ts
- src/lib/ai/prompts/ref-image-prompts.ts
- src/lib/ai/prompts/ref-video-prompt-generate.ts
- src/lib/ai/prompts/registry.ts
- src/lib/ai/prompts/shot-split.ts
- src/lib/pipeline/continuity-check.ts
- src/lib/pipeline/frame-generate.ts
- src/lib/pipeline/shot-split.ts
- src/lib/pipeline/video-quality-check.ts
- src/lib/ref-image-utils.ts

</details>



The Frame Generation pipeline is responsible for producing the high-quality keyframes (first and last frames) that anchor each shot. This stage bridges the gap between the textual storyboard and the final video by transforming shot descriptions into visual assets while maintaining strict temporal and character continuity.

## 1. Pipeline Overview

The frame generation process is primarily handled by the `handleFrameGenerate` function within the task queue system. It follows a multi-step sequence to ensure that characters remain consistent with their reference sheets and that shots flow logically from one to the next.

### Key Responsibilities
*   **Character Anchor Injection:** Attaching character reference images to image generation prompts to ensure visual consistency.
*   **Temporal Continuity:** Using the `last_frame` of the previous shot as a visual reference for the `first_frame` of the current shot.
*   **Intra-shot Continuity:** Using the generated `first_frame` as a reference when generating the `last_frame` of the same shot.
*   **Costume & Style Management:** Applying project-wide color palettes and shot-specific costume overrides.

### Data Flow Diagram: Frame Generation Pipeline

This diagram illustrates how the `handleFrameGenerate` handler coordinates between the database, the prompt builders, and the AI providers.

```mermaid
graph TD
    subgraph "Task Queue System"
        Task["Task (type: frame_generate)"] --> Handler["handleFrameGenerate (lib/pipeline/frame-generate.ts)"]
    end

    subgraph "Context Assembly"
        Handler --> DB_Shot["db.select(shots)"]
        Handler --> DB_Chars["db.select(characters)"]
        Handler --> DB_Prev["db.select(previousShot)"]
        Handler --> Resolver["resolveSlotContents (lib/ai/prompts/resolver.ts)"]
    end

    subgraph "Prompt Construction"
        DB_Shot --> B1["buildFirstFramePrompt"]
        DB_Chars --> B1
        DB_Prev --> B1
        
        B1 --> AI_Img1["AIProvider.generateImage (First Frame)"]
        
        AI_Img1 --> B2["buildLastFramePrompt"]
        DB_Shot --> B2
        B2 --> AI_Img2["AIProvider.generateImage (Last Frame)"]
    end

    subgraph "Persistence"
        AI_Img1 --> Asset1["insertAssetVersion (shot_assets)"]
        AI_Img2 --> Asset2["insertAssetVersion (shot_assets)"]
        Asset2 --> DB_Update["db.update(shots).set(status: completed)"]
    end
```
**Sources:** [src/lib/pipeline/frame-generate.ts:14-188](), [src/lib/shot-asset-utils.ts:1-60]()

## 2. Character Anchor Injection

To maintain character consistency, the pipeline identifies relevant characters for each shot and injects their reference images as visual anchors for the AI model.

*   **Identification:** The system parses the `first_frame_asset` and `last_frame_asset` (created during shot splitting) to find character names [src/lib/pipeline/frame-generate.ts:137-143]().
*   **Costume Overrides:** If a shot has `costumeOverrides` defined in JSON format, the handler fetches the specific costume description from the `characterCostumes` table and appends it to the character's base description [src/lib/pipeline/frame-generate.ts:35-53]().
*   **Multi-Character Logic:** For shots with multiple characters, the system builds a "Character Height Context" (e.g., "Character A: 180cm, Character B: 160cm") to ensure the AI maintains correct relative proportions [src/lib/pipeline/frame-generate.ts:112-121]().

**Sources:** [src/lib/pipeline/frame-generate.ts:35-61](), [src/lib/pipeline/frame-generate.ts:109-121]()

## 3. Continuity Chains

The pipeline implements two types of continuity to prevent "flickering" or style drift between shots.

### 3.1 Temporal Continuity (Shot-to-Shot)
When generating the `first_frame` of Shot N, the system looks up the `last_frame` asset of Shot N-1. This image is passed to the AI provider as a reference image with the instruction that the new frame "immediately follows" the previous one [src/lib/pipeline/frame-generate.ts:158-169]().

### 3.2 Intra-shot Continuity (Frame-to-Frame)
Once the `first_frame` of the current shot is successfully generated, its file path is passed into `buildLastFramePrompt`. The prompt explicitly instructs the AI to use the first frame as a "visual anchor" for lighting, environment, and clothing, while only changing the character's pose or expression as dictated by the `motionScript` [src/lib/ai/prompts/frame-generate.ts:110-121]().

### Visual Continuity Logic

| Frame Target | Primary Reference | Secondary Reference | Logic Purpose |
| :--- | :--- | :--- | :--- |
| **First Frame** | Previous Shot Last Frame | Character Reference Sheets | Ensures smooth transition between shots. |
| **Last Frame** | Current Shot First Frame | Character Reference Sheets | Ensures environment/clothing stability within a shot. |

**Sources:** [src/lib/pipeline/frame-generate.ts:158-184](), [src/lib/ai/prompts/frame-generate.ts:53-61]()

## 4. Scene-Only Reference Frames

In "Reference Mode" generation (used by models like Seedance), the pipeline generates "Scene Reference Frames" that contain the environment but **no characters**.

### buildSceneFramePrompt
This utility is used to generate prompts for environmental anchors.
*   **Role:** It focuses on the `sceneDescription`, `lighting`, and `colorPalette` [src/lib/ai/prompts/scene-frame-generate.ts]().
*   **Character Exclusion:** It explicitly instructs the AI to exclude humans, silhouettes, or any character-specific items to create a clean "plate" for video synthesis [src/lib/ai/prompts/ref-image-prompts.ts:48-51]().

**Sources:** [src/app/api/projects/[id]/generate/route.ts:47](), [src/lib/ai/prompts/ref-image-prompts.ts:48-51]()

## 5. Implementation Details

### Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `handleFrameGenerate` | `src/lib/pipeline/frame-generate.ts` | The main task handler for the keyframe generation stage. |
| `buildFirstFramePrompt` | `src/lib/ai/prompts/frame-generate.ts` | Assembles the prompt for the shot's opening frame. |
| `buildLastFramePrompt` | `src/lib/ai/prompts/frame-generate.ts` | Assembles the prompt for the shot's closing frame. |
| `getActiveAsset` | `src/lib/shot-asset-utils.ts` | Retrieves the currently active version of a frame asset for a shot. |
| `checkContinuity` | `src/lib/pipeline/continuity-check.ts` | (Optional) Uses a Vision LLM to verify if two frames are visually consistent. |

### Technical Entity Mapping

The following diagram maps high-level pipeline concepts to specific code entities.

```mermaid
graph LR
    subgraph "Natural Language / UI"
        UI_Shot["Shot Card UI"]
        UI_Prompt["Prompt Template Editor"]
    end

    subgraph "Code Entity Space"
        Handler["handleFrameGenerate (src/lib/pipeline/frame-generate.ts)"]
        AssetUtils["getActiveAsset (src/lib/shot-asset-utils.ts)"]
        Registry["PROMPT_REGISTRY (src/lib/ai/prompts/registry.ts)"]
        Provider["resolveImageProvider (src/lib/ai/provider-factory.ts)"]
    end

    UI_Shot -- "Triggers Task" --> Handler
    Handler -- "Reads Metadata" --> AssetUtils
    Handler -- "Builds Text" --> Registry
    Handler -- "Calls API" --> Provider
```

**Sources:** [src/lib/pipeline/frame-generate.ts:14-25](), [src/lib/ai/prompts/registry.ts:1-56](), [src/lib/shot-asset-utils.ts:12-20]()

---

# Page: Video Generation

# Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drizzle/0004_add_last_frame_url.sql
- [src/app/api/projects/[id]/generate/route.ts](src/app/api/projects/[id]/generate/route.ts)
- [src/app/api/projects/[id]/shots/[shotId]/upload/route.ts](src/app/api/projects/[id]/shots/[shotId]/upload/route.ts)
- src/components/editor/shot-card.tsx
- src/lib/ai/prompts/blocks.ts
- src/lib/ai/prompts/frame-generate.ts
- src/lib/ai/prompts/ref-video-prompt-generate.ts
- src/lib/ai/prompts/scene-frame-generate.ts
- src/lib/ai/prompts/video-generate.ts
- src/lib/ai/providers/kling-video.ts
- src/lib/ai/providers/seedance.ts
- src/lib/ai/providers/veo.ts
- src/lib/ai/types.ts
- src/lib/pipeline/continuity-check.ts
- src/lib/pipeline/frame-generate.ts
- src/lib/pipeline/video-generate.ts
- src/lib/pipeline/video-quality-check.ts
- src/lib/ref-image-utils.ts

</details>



The Video Generation pipeline transforms static shot descriptions and generated keyframes into dynamic video clips. It supports two primary modes: **Keyframe-based** (interpolating between a start and end frame) and **Reference-based** (generating motion from a single scene reference and character anchors).

## Pipeline Overview: `handleVideoGenerate`

The core logic resides in `handleVideoGenerate`, which orchestrates the transition from shot metadata to a final video file.

### Execution Flow
1.  **State Initialization**: Marks the shot status as `generating` in the `shots` table [src/lib/pipeline/video-generate.ts:61-64]().
2.  **Asset Retrieval**: Fetches the active `first_frame` and `last_frame` from the `shot_assets` table [src/lib/pipeline/video-generate.ts:35-39]().
3.  **Prompt Assembly**: Calls `buildVideoPrompt` using the shot's `videoScript` (or fallback to `motionScript`), camera instructions, and frame descriptions [src/lib/pipeline/video-generate.ts:67-75]().
4.  **Provider Resolution**: Selects the appropriate `VideoProvider` based on the project's model configuration [src/lib/pipeline/video-generate.ts:51-51]().
5.  **Generation & Persistence**: Calls the provider's `generateVideo` method and saves the resulting file path into a new `shot_assets` row of type `keyframe_video` [src/lib/pipeline/video-generate.ts:77-93]().
6.  **Quality Assurance**: Performs a post-generation check using a Vision LLM to verify visual consistency [src/lib/pipeline/video-generate.ts:101-123]().

### Video Generation Data Flow
Title: Video Generation Pipeline Data Flow
```mermaid
graph TD
    subgraph "Input Data"
        SHOT["shots table"]
        ASSETS["shot_assets (first/last_frame)"]
        CHARS["characters table"]
    end

    subgraph "Processing: handleVideoGenerate"
        RESOLVE_SLOTS["resolveSlotContents"]
        BUILD_PROMPT["buildVideoPrompt"]
        PROVIDER["VideoProvider Interface"]
    end

    subgraph "Output"
        FS["File System (/uploads/videos)"]
        NEW_ASSET["shot_assets (keyframe_video)"]
    end

    SHOT --> BUILD_PROMPT
    ASSETS --> BUILD_PROMPT
    CHARS --> BUILD_PROMPT
    RESOLVE_SLOTS --> BUILD_PROMPT
    BUILD_PROMPT --> PROVIDER
    PROVIDER --> FS
    PROVIDER --> NEW_ASSET
```
Sources: [src/lib/pipeline/video-generate.ts:24-129](), [src/lib/ai/prompts/video-generate.ts:133-210]()

---

## Prompt Construction

The system uses two distinct prompt builders depending on the generation mode. Both utilize **Slot Resolution** to allow project-level overrides of specific prompt segments like interpolation headers or frame anchor labels.

### 1. Keyframe Mode: `buildVideoPrompt`
Used for models that support start/end frame interpolation (e.g., Kling, Seedance).
*   **Frame Anchors**: Injects `[FRAME ANCHORS]` (or localized equivalent) containing descriptions of the first and last frames [src/lib/ai/prompts/video-generate.ts:181-200]().
*   **Multilingual Support**: Automatically detects language (ZH/EN) and applies appropriate labels for "Camera Movement", "Duration", and "Dialogue Lip Sync" [src/lib/ai/prompts/video-generate.ts:10-44]().
*   **Interpolation Header**: Adds instructions to "Smoothly interpolate from the opening frame to the closing frame" [src/lib/ai/prompts/video-generate.ts:160-170]().

### 2. Reference Mode: `buildReferenceVideoPrompt`
Used for single-image reference generation.
*   **Prose Style**: Generates natural language descriptions instead of structured anchors [src/lib/ai/prompts/video-generate.ts:76-131]().
*   **Character Hints**: Appends visual hints to character names (e.g., "Alice (wearing a red hat)") to maintain consistency [src/lib/ai/prompts/video-generate.ts:46-51]().

### Prompt System Entity Mapping
Title: Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        P_DIR["Camera Direction"]
        P_DUR["Shot Duration"]
        P_SYNC["Lip Sync / Dialogue"]
    end

    subgraph "Code Entities (Prompt System)"
        V_PROMPT["buildVideoPrompt()"]
        REF_PROMPT["buildReferenceVideoPrompt()"]
        SLOTS["resolveSlot()"]
        REGISTRY["PROMPT_REGISTRY['video_generate']"]
    end

    P_DIR --> V_PROMPT
    P_DUR --> V_PROMPT
    P_SYNC --> SLOTS
    SLOTS --> V_PROMPT
    REGISTRY --> SLOTS
```
Sources: [src/lib/ai/prompts/video-generate.ts:1-210](), [src/lib/ai/prompts/resolver.ts:1-50]()

---

## Video Providers

The `VideoProvider` interface abstracts the specifics of different AI services.

| Provider | Modes Supported | Multi-Reference Support | Key Features |
| :--- | :--- | :--- | :--- |
| **Kling** | Keyframe, Reference | No | JWT auth, 5s/10s duration mapping, image2video vs text2video [src/lib/ai/providers/kling-video.ts:87-136]() |
| **Seedance** | Keyframe, Reference | Yes (Seedance 2.0) | Multi-reference mapping (up to 9 images), `return_last_frame` support, audio generation [src/lib/ai/providers/seedance.ts:96-153]() |
| **Veo** | Keyframe, Reference | Yes (Veo 3.1) | RAI safety filter detection, 4/6/8s duration clamping, `reference_type: "asset"` [src/lib/ai/providers/veo.ts:8-127]() |

### Multi-Reference Mapping (Seedance 2.0)
For Seedance 2.0, the provider maps the `initialImage` (scene) and `referenceImages` (characters) into a single `content` array with specific roles:
*   `role: "reference_image"` is applied to all visual anchors [src/lib/ai/providers/seedance.ts:121-135]().
*   `generate_audio: true` is toggled for Seedance 2.0 models [src/lib/ai/providers/seedance.ts:151]().

---

## Quality Assurance: `checkVideoQuality`

After generation, the pipeline performs an optional quality check using `checkVideoQuality`. This step does not block the task but provides metadata for the UI.

1.  **Frame Extraction**: Captures the first frame of the generated video.
2.  **Visual Comparison**: Uses a Vision LLM (via `AIProvider`) to compare the generated start frame against the original `first_frame` asset.
3.  **Scoring**: Evaluates the video based on:
    *   **Character Consistency**: Do the characters look the same?
    *   **Style Match**: Is the art style preserved?
    *   **Motion Fluidity**: Is the motion natural or glitched?
4.  **Reporting**: Returns a `qualityScore` and a list of `issues` (e.g., "Character face distortion", "Background flickering") [src/lib/pipeline/video-generate.ts:101-122]().

Sources: [src/lib/pipeline/video-generate.ts:101-122](), [src/lib/pipeline/video-quality-check.ts:1-50]()

---

# Page: Video Assembly & Post-Processing

# Video Assembly & Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/[locale]/project/[id]/episodes/[episodeId]/layout.tsx](src/app/[locale]/project/[id]/episodes/[episodeId]/layout.tsx)
- [src/app/[locale]/project/[id]/episodes/[episodeId]/preview/page.tsx](src/app/[locale]/project/[id]/episodes/[episodeId]/preview/page.tsx)
- [src/app/[locale]/project/[id]/episodes/[episodeId]/script/page.tsx](src/app/[locale]/project/[id]/episodes/[episodeId]/script/page.tsx)
- [src/app/api/projects/[id]/merge-episodes/route.ts](src/app/api/projects/[id]/merge-episodes/route.ts)
- src/components/editor/project-nav.tsx
- src/lib/pipeline/video-assemble.ts
- src/lib/video/ffmpeg.ts

</details>



The final stage of the AI Comic Builder pipeline transforms individual shot assets into a cohesive video. This process involves concatenating video clips with smooth transitions, burning in subtitles derived from the script's dialogue, mixing background music (BGM), and generating stylized title and credits cards.

## Video Assembly Pipeline

The assembly process is triggered via the `video_assemble` action in the generation orchestrator. It is handled by the `handleVideoAssemble` function, which prepares the data for the underlying FFmpeg engine.

### Assembly Logic Flow

1.  **Asset Retrieval**: The system fetches all shots for the project/episode, ordered by sequence [src/lib/pipeline/video-assemble.ts:13-17]().
2.  **Asset Resolution**: It uses `loadShotLegacyViewsBatch` to identify the active video asset for each shot (prioritizing `keyframe_video` or `reference_video`) [src/lib/pipeline/video-assemble.ts:21-27]().
3.  **Transition Mapping**: Transitions are calculated by looking at a shot's `transitionOut` field or the subsequent shot's `transitionIn` field [src/lib/pipeline/video-assemble.ts:37-43]().
4.  **Subtitle Preparation**: Dialogues are joined with character names and mapped to specific shots. The system calculates timing based on `startRatio` and `endRatio` or distributes them equally across the shot duration [src/lib/pipeline/video-assemble.ts:46-84]().
5.  **BGM Resolution**: The system checks for an episode-level `bgmUrl` before falling back to the project-level `bgmUrl` [src/lib/pipeline/video-assemble.ts:93-105]().
6.  **FFmpeg Execution**: The `assembleVideo` utility is called to perform the heavy lifting [src/lib/pipeline/video-assemble.ts:113-122]().

### Video Assembly Data Flow
This diagram bridges the high-level assembly request to the low-level FFmpeg implementation.

```mermaid
graph TD
    subgraph "Pipeline Layer"
        HVA["handleVideoAssemble (video-assemble.ts)"]
    end

    subgraph "Data Retrieval"
        DB_S[("shots table")]
        DB_D[("dialogues table")]
        LSLV["loadShotLegacyViewsBatch"]
    end

    subgraph "FFmpeg Integration"
        AV["assembleVideo (ffmpeg.ts)"]
        CWT["concatWithTransitions"]
        GSF["generateSrtFile"]
        GTC["generateTitleCard"]
    end

    HVA --> DB_S
    HVA --> DB_D
    HVA --> LSLV
    LSLV -.->|"Video Paths"| HVA
    HVA -->|"AssembleParams"| AV
    AV --> GTC
    AV --> GSF
    AV --> CWT
    CWT -->|"fluent-ffmpeg"| FinalVideo[("Final MP4 File")]
```

**Sources:** [src/lib/pipeline/video-assemble.ts:10-130](), [src/lib/video/ffmpeg.ts:21-36]()

## FFmpeg Integration & xfade Transitions

The system utilizes `fluent-ffmpeg` to manage complex filter chains.

### Concatenation Strategies
The `concatWithTransitions` function employs two different strategies based on the required output:
1.  **Fast Concat**: If all transitions are "cuts", it uses the FFmpeg `concat` demuxer for lossless, high-speed merging without re-encoding [src/lib/video/ffmpeg.ts:155-179]().
2.  **Complex Filter (xfade)**: If transitions like `dissolve`, `wipeleft`, or `circleopen` are present, it constructs an `xfade` filter chain [src/lib/video/ffmpeg.ts:181-215]().

### Supported Transitions
The system maps internal transition types to FFmpeg `xfade` names:
| Internal Type | FFmpeg xfade Name |
| :--- | :--- |
| `cut` | (Hard cut or 0ms fade) |
| `dissolve` | `dissolve` |
| `fade_in` / `fade_out` | `fade` |
| `wipeleft` | `wipeleft` |
| `slideright` | `slideright` |
| `circleopen` | `circleopen` |

**Sources:** [src/lib/video/ffmpeg.ts:131-135](), [src/lib/video/ffmpeg.ts:140-215]()

## Subtitles & Post-Processing

### Subtitle Burning (SRT)
Subtitles are generated as a physical `.srt` file before being burned into the video.
-   **Timing**: If `startRatio` and `endRatio` are missing from the `dialogues` table, the system auto-distributes text segments equally across the shot's duration [src/lib/video/ffmpeg.ts:101-105]().
-   **Formatting**: The `formatSrtTime` helper ensures the `HH:MM:SS,ms` format required by SRT [src/lib/video/ffmpeg.ts:117-123]().
-   **CJK Support**: The Docker environment and FFmpeg configuration are set up to handle CJK fonts, ensuring multi-lingual subtitles render correctly.

### Title and Credits Cards
The system can procedurally generate video cards for the start and end of the film:
-   **generateTitleCard**: Uses the `lavfi` (Libavfilter input) `color` source to create a background and the `drawtext` filter to render the project title [src/lib/video/ffmpeg.ts:38-67]().

### Audio Mixing
If a `bgmPath` is provided, the `assembleVideo` function adds the audio file as a separate input and uses the `amix` filter to combine it with any existing audio from the video clips (though currently, clips are often silent) [src/lib/video/ffmpeg.ts:29-30]().

**Sources:** [src/lib/video/ffmpeg.ts:69-115](), [src/lib/video/ffmpeg.ts:38-67]()

## Multi-Episode Merging

The `merge-episodes` API route allows users to combine multiple finished episodes into a single feature-length video.

### Merge Process
1.  **Validation**: The route verifies that the user owns the project and that all selected `episodeIds` have a valid `finalVideoUrl` [src/app/api/projects/[id]/merge-episodes/route.ts:16-60]().
2.  **Assembly**: It calls `assembleVideo` with the list of episode video paths. In this mode, subtitles are typically passed as an empty array because they are already burned into the episode files [src/app/api/projects/[id]/merge-episodes/route.ts:64-69]().

### Merge API Entity Mapping
This diagram shows the relationship between the API request and the database entities involved in merging.

```mermaid
graph LR
    subgraph "API Layer"
        ME_ROUTE["/api/projects/[id]/merge-episodes"]
    end

    subgraph "Domain Entities"
        P["projects (Table)"]
        E["episodes (Table)"]
    end

    subgraph "FFmpeg Engine"
        AV["assembleVideo"]
    end

    ME_ROUTE -->|"Verify Ownership"| P
    ME_ROUTE -->|"Fetch finalVideoUrl"| E
    E -->|"videoPaths"| AV
    AV -->|"videoUrl"| ME_ROUTE
```

**Sources:** [src/app/api/projects/[id]/merge-episodes/route.ts:8-79]()

## Preview & UI Integration

The `EpisodePreviewPage` provides the interface for triggering and viewing the assembly results.

-   **Mode Switching**: Users can toggle between `keyframe` and `reference` video previews before assembly [src/app/[locale]/project/[id]/episodes/[episodeId]/preview/page.tsx:112-115]().
-   **Assemble Trigger**: The "Assemble Video" button dispatches a POST request to the project's generate endpoint with the `video_assemble` action [src/app/[locale]/project/[id]/episodes/[episodeId]/preview/page.tsx:85-102]().
-   **Download**: Once the `finalVideoUrl` is valid (verified via a `HEAD` request), the download button is enabled [src/app/[locale]/project/[id]/episodes/[episodeId]/preview/page.tsx:62-69]().

**Sources:** [src/app/[locale]/project/[id]/episodes/[episodeId]/preview/page.tsx:85-115](), [src/components/editor/project-nav.tsx:24-29]()

---

# Page: AI Provider Layer

# AI Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/settings/provider-form.tsx
- src/lib/ai/model-limits.ts
- src/lib/ai/provider-factory.ts
- src/stores/model-store.ts

</details>



The AI Provider Layer is the abstraction system that decouples the application's generation logic from specific AI vendors. It provides a unified interface for text, image, and video generation, allowing the system to swap between providers (e.g., OpenAI, Gemini, Kling, Seedance) at runtime based on user configuration.

## Provider Abstraction Overview

The system categorizes AI capabilities into three primary types: `text`, `image`, and `video` [src/stores/model-store.ts:6-6](). Each category is governed by an interface that defines the expected behavior for generation and, in the case of video, status polling.

### Core Interfaces

*   **`AIProvider`**: Handles text generation (scripts, prompts) and image generation (frames, character turnarounds).
*   **`VideoProvider`**: Handles asynchronous video generation, including task submission and status polling.

The selection of a provider is managed by the `useModelStore`, which persists user-defined configurations for each capability [src/stores/model-store.ts:30-34]().

### Provider Selection Logic
At runtime, the system resolves which provider to use via a factory pattern. This resolution checks for project-specific overrides before falling back to global defaults configured in the settings.

**Provider Resolution Flow**
```mermaid
graph TD
    subgraph "Request Context"
        A["Pipeline Task"] --> B["resolveAIProvider / resolveVideoProvider"]
    end

    subgraph "Resolution Logic (provider-factory.ts)"
        B --> C{Project Config?}
        C -- "Yes" --> D["createAIProvider(config)"]
        C -- "No" --> E["getAIProvider() (Global Default)"]
    end

    subgraph "Code Entities"
        D --> F["OpenAIProvider"]
        D --> G["GeminiProvider"]
        D --> H["KlingVideoProvider"]
        D --> I["...others"]
    end
```
Sources: [src/lib/ai/provider-factory.ts:106-125](), [src/stores/model-store.ts:144-163]()

## Provider Factory

The `provider-factory.ts` serves as the central hub for instantiating provider classes based on a `Protocol` string. Supported protocols include `openai`, `gemini`, `seedance`, `ucloud-seedance`, `kling`, `wan`, and `dashscope` [src/stores/model-store.ts:5-5]().

| Function | Responsibility | Protocols Supported |
| :--- | :--- | :--- |
| `createAIProvider` | Instantiates text/image providers | `openai`, `gemini`, `kling`, `dashscope` |
| `createVideoProvider` | Instantiates video providers | `seedance`, `gemini`, `kling`, `wan`, `ucloud-seedance` |

Sources: [src/lib/ai/provider-factory.ts:27-104]()

## Model Configuration & Limits

Providers are configured via the `ProviderForm` component [src/components/settings/provider-form.tsx:55-55](). Users can define custom base URLs, API keys, and secret keys (required for Kling) [src/components/settings/provider-form.tsx:147-195]().

The system also enforces model-specific constraints, particularly for video duration. The `getModelMaxDuration` utility maps specific model IDs to their maximum supported output length (e.g., Kling V3 supports 15s, while Gemini Veo supports 8s) [src/lib/ai/model-limits.ts:1-33]().

**Model Capability Mapping**
```mermaid
graph LR
    subgraph "Capability: text"
        T1["OpenAI"]
        T2["Gemini"]
    end
    subgraph "Capability: image"
        I1["OpenAI (DALL-E)"]
        I2["Gemini"]
        I3["Kling (Image)"]
        I4["DashScope"]
    end
    subgraph "Capability: video"
        V1["Seedance / UCloud"]
        V2["Gemini (Veo)"]
        V3["Kling (Video)"]
        V4["Wan (百炼)"]
    end

    C["ProviderForm"] -.-> T1
    C -.-> I1
    C -.-> V1
```
Sources: [src/components/settings/provider-form.tsx:26-49](), [src/lib/ai/model-limits.ts:38-63]()

## Sub-Modules

Detailed documentation for specific provider implementations and the external agent system can be found in the following child pages:

### [Text & Image Providers](#4.1)
Covers the implementation of text generation for scripts and image generation for storyboard frames. Includes details on `OpenAIProvider`, `GeminiProvider`, and specialized image providers like `KlingImageProvider`.

### [Video Providers](#4.2)
Documents the asynchronous video generation pipeline. Details the polling mechanism, duration mapping for various vendors (Kling, Veo, Seedance, Wan), and multi-reference image support for temporal consistency.

### [External Agent Integration](#4.3)
Explains how the system integrates with external workflow platforms like **Bailian**, **Dify**, and **Coze**. This allows users to offload complex pipeline steps (like script parsing or character extraction) to pre-configured AI agents.

---

# Page: Text & Image Providers

# Text & Image Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/[locale]/project/[id]/import/page.tsx](src/app/[locale]/project/[id]/import/page.tsx)
- src/components/editor/model-selector.tsx
- src/components/editor/upload-script-dialog.tsx
- src/lib/ai/ai-sdk.ts
- src/lib/ai/prompts/character-extract.ts
- src/lib/ai/prompts/character-image.ts
- src/lib/ai/prompts/import-character-extract.ts
- src/lib/ai/providers/dashscope-image.ts
- src/lib/ai/providers/gemini.ts
- src/lib/ai/providers/kling-image.ts
- src/lib/ai/providers/openai.ts
- src/lib/pipeline/character-image.ts

</details>



This page documents the AI provider abstraction layer for text and image generation within AI Comic Builder. It covers the implementation of specific providers, the selection logic at runtime, and the specialized pipeline for generating consistent character reference sheets.

## Overview

The system utilizes a provider-based architecture to interface with various AI services. This allows the application to remain agnostic of the specific underlying model while providing a unified interface for text and image generation tasks. Providers are responsible for authentication, request formatting, and handling multi-modal inputs (such as passing reference images to vision-capable models).

## Provider Architecture

The `AIProvider` interface defines the contract that all text and image providers must implement.

### Core Interface
The interface requires two primary methods:
- `generateText(prompt: string, options?: TextOptions)`: Handles LLM interactions, including system prompts and image inputs for vision models.
- `generateImage(prompt: string, options?: ImageOptions)`: Handles T2I (Text-to-Image) requests, managing aspect ratios and local storage of the resulting files.

### Implementation Classes

| Provider | File Path | Capability | Notes |
| :--- | :--- | :--- | :--- |
| `OpenAIProvider` | [src/lib/ai/providers/openai.ts:7-94]() | Text & Image | Supports OpenAI-compatible APIs (DeepSeek, Doubao, etc.). |
| `GeminiProvider` | [src/lib/ai/providers/gemini.ts:7-128]() | Text & Image | Supports multi-modal image generation with reference frames. |
| `KlingImageProvider` | [src/lib/ai/providers/kling-image.ts:35-148]() | Image Only | Uses asynchronous task polling for image generation. |
| `DashScopeImageProvider` | [src/lib/ai/providers/dashscope-image.ts:94-221]() | Image Only | Supports Wan, Qwen-Image, and Z-Image model families. |

### Data Flow: Provider Selection
The `resolveImageProvider` and `resolveTextProvider` factories (referenced in [src/lib/pipeline/character-image.ts:21]()) instantiate the correct class based on the `modelConfig` stored in the `useModelStore` [src/components/editor/model-selector.tsx:38-40]().

Sources: [src/lib/ai/providers/openai.ts:7-94](), [src/lib/ai/providers/gemini.ts:7-128](), [src/lib/ai/providers/kling-image.ts:35-148](), [src/lib/ai/providers/dashscope-image.ts:94-221](), [src/components/editor/model-selector.tsx:1-167]()

## Image Generation Details

### Image Encoding & Storage
Providers are responsible for downloading generated images from cloud URLs to the local filesystem.
1. **Download**: The provider fetches the image from the AI service's temporary URL [src/lib/ai/providers/openai.ts:84-85]().
2. **Naming**: A unique ID is generated for the filename [src/lib/ai/providers/openai.ts:86]().
3. **Storage**: Images are saved to `${UPLOAD_DIR}/frames` or `${UPLOAD_DIR}/images` [src/lib/ai/providers/openai.ts:87-90]().
4. **Return**: The provider returns the local absolute path to the saved file [src/lib/ai/providers/openai.ts:92]().

### DashScope Model Handling
The `DashScopeImageProvider` includes specialized logic to map aspect ratios to pixel dimensions based on the model family (Wan, Qwen, or Z-Image) [src/lib/ai/providers/dashscope-image.ts:18-76]().

### Kling Async Polling
Since Kling is an asynchronous API, the `KlingImageProvider` implements a polling loop in `pollForResult` that checks the `task_status` every 5 seconds for up to 5 minutes [src/lib/ai/providers/kling-image.ts:112-147]().

Sources: [src/lib/ai/providers/openai.ts:81-92](), [src/lib/ai/providers/dashscope-image.ts:48-76](), [src/lib/ai/providers/kling-image.ts:112-147]()

## Character Image Pipeline

The character image pipeline is a specialized workflow designed to create a "Four-View Turnaround" reference sheet for characters, ensuring visual consistency across the project.

### Pipeline Logic: `handleCharacterImage`
This function is registered as a handler for the `character_image` task type.

1. **Fetch Data**: Retrieves character details (name, description) from the `characters` table [src/lib/pipeline/character-image.ts:12-15]().
2. **Prompt Construction**: Uses `buildCharacterTurnaroundPrompt` to create a highly detailed prompt requiring Front, Three-Quarter, Side, and Back views [src/lib/ai/prompts/character-image.ts:1-55]().
3. **Generation**: Calls the resolved image provider with specific dimensions (2560x1440) [src/lib/pipeline/character-image.ts:24-28]().
4. **Persistence**: Updates the character record with the path to the generated reference image [src/lib/pipeline/character-image.ts:30-33]().

### Prompt Strategy
The `buildCharacterTurnaroundPrompt` enforces strict rules:
- **Style Fidelity**: Prevents "medium drift" (e.g., turning a 3D CG description into a photograph) [src/lib/ai/prompts/character-image.ts:4-14]().
- **Layout**: Mandates four views arranged left-to-right on a white canvas [src/lib/ai/prompts/character-image.ts:31-37]().
- **Labeling**: Includes the character's name as a typographic label if provided [src/lib/ai/prompts/character-image.ts:50-51]().

### Natural Language to Code Entity Space: Character Pipeline
Title: Character Image Generation Workflow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserDescription["User Character Description"]
        StyleRules["Art Style Constraints"]
    end

    subgraph "Code Entity Space"
        DB_Char["Table: characters"]
        PromptBuilder["buildCharacterTurnaroundPrompt()"]
        PipelineHandler["handleCharacterImage()"]
        Factory["resolveImageProvider()"]
        Provider["OpenAIProvider / GeminiProvider"]
    end

    UserDescription --> DB_Char
    DB_Char -- "character.description" --> PipelineHandler
    StyleRules --> PromptBuilder
    PromptBuilder -- "Formatted Prompt" --> PipelineHandler
    PipelineHandler --> Factory
    Factory --> Provider
    Provider -- "imagePath" --> DB_Char
```

Sources: [src/lib/pipeline/character-image.ts:9-36](), [src/lib/ai/prompts/character-image.ts:1-55](), [src/lib/ai/provider-factory.ts:1-25]()

## Text Generation & Vision

Providers like `OpenAIProvider` and `GeminiProvider` support vision capabilities, allowing the pipeline to pass images as context for text generation (e.g., describing a scene based on a reference frame).

### Implementation Details
- **OpenAI**: Encodes images as Base64 Data URLs and includes them in the `messages` array as `image_url` parts [src/lib/ai/providers/openai.ts:27-41]().
- **Gemini**: Uses the `inlineData` structure to pass Base64 image data and MIME types [src/lib/ai/providers/gemini.ts:32-44]().

### JSON Extraction
Since many pipeline tasks require structured data, the `extractJSON` utility in `src/lib/ai/ai-sdk.ts` is used to strip markdown code fences and control characters from AI responses before parsing [src/lib/ai/ai-sdk.ts:36-41]().

### System Architecture: Provider Interaction
Title: Provider Capability & Data Flow
```mermaid
graph LR
    subgraph "Application Logic"
        TaskWorker["Task Worker"]
        Pipeline["Pipeline Handler"]
    end

    subgraph "AI Provider Layer"
        Base["AIProvider Interface"]
        OAI["OpenAIProvider"]
        GEM["GeminiProvider"]
        KLI["KlingImageProvider"]
    end

    subgraph "External Services"
        API_OAI["OpenAI API"]
        API_GEM["Google AI SDK"]
        API_KLI["Kling AI API"]
    end

    TaskWorker --> Pipeline
    Pipeline -- "TextOptions / ImageOptions" --> Base
    Base --> OAI
    Base --> GEM
    Base --> KLI

    OAI -- "fetch" --> API_OAI
    GEM -- "generateContent" --> API_GEM
    KLI -- "poll task" --> API_KLI
```

Sources: [src/lib/ai/providers/openai.ts:27-41](), [src/lib/ai/providers/gemini.ts:32-44](), [src/lib/ai/ai-sdk.ts:36-41]()

---

# Page: Video Providers

# Video Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/wechat-v0.2.4-ucloud-seedance.md
- drizzle/0004_add_last_frame_url.sql
- images/demo/ucloud-sd2-logs.png
- images/demo/ucloud-seedance2.png
- images/demo/wan.png
- src/app/api/models/list/route.ts
- [src/app/api/projects/[id]/shots/[shotId]/upload/route.ts](src/app/api/projects/[id]/shots/[shotId]/upload/route.ts)
- src/lib/ai/prompts/scene-frame-generate.ts
- src/lib/ai/providers/kling-video.ts
- src/lib/ai/providers/seedance.ts
- src/lib/ai/providers/ucloud-seedance.ts
- src/lib/ai/providers/veo.ts
- src/lib/ai/providers/wan-video.ts
- src/lib/ai/types.ts

</details>



The Video Provider layer abstracts the complexity of different AI video generation services into a unified `VideoProvider` interface. This allows the system to support diverse capabilities such as **Image-to-Video (I2V)**, **Text-to-Video (T2V)**, **Keyframe-to-Video** (first and last frame interpolation), and **Multi-reference** generation for character consistency.

## Video Provider Interface

All video providers must implement the `VideoProvider` interface defined in `src/lib/ai/types.ts`. This interface enforces a single method `generateVideo` which accepts a discriminated union of parameters to distinguish between keyframe and reference modes.

### Parameter Types
- **KeyframeVideoParams**: Requires both `firstFrame` and `lastFrame` [src/lib/ai/types.ts:25-29]().
- **ReferenceVideoParams**: Requires a single `initialImage` [src/lib/ai/types.ts:32-36]().
- **Common Params**: `prompt`, `duration`, `ratio`, and optional `referenceImages` (used for character consistency) [src/lib/ai/types.ts:38-44]().

### Data Flow: Provider Implementation
The following diagram illustrates the relationship between the provider interface and concrete implementations.

**Video Provider Class Hierarchy**
```mermaid
classDiagram
    class VideoProvider {
        <<interface>>
        +generateVideo(params: VideoGenerateParams) VideoGenerateResult
    }
    class KlingVideoProvider {
        -apiKey: string
        -secretKey: string
        +generateVideo()
        -pollForResult()
    }
    class VeoProvider {
        -client: GoogleGenAI
        +generateVideo()
        -finishGeneration()
    }
    class SeedanceProvider {
        -apiKey: string
        +generateVideo()
        -buildKeyframeBody()
    }
    class WanVideoProvider {
        -apiKey: string
        +generateVideo()
        -isWan27: boolean
    }

    VideoProvider <|.. KlingVideoProvider
    VideoProvider <|.. VeoProvider
    VideoProvider <|.. SeedanceProvider
    VideoProvider <|.. WanVideoProvider
```
Sources: [src/lib/ai/types.ts:51-53](), [src/lib/ai/providers/kling-video.ts:59](), [src/lib/ai/providers/veo.ts:31](), [src/lib/ai/providers/seedance.ts:28](), [src/lib/ai/providers/wan-video.ts:42]().

---

## KlingVideoProvider

The `KlingVideoProvider` implements authentication via a custom JWT-based token generation for its API [src/lib/ai/providers/kling-video.ts:7-18]().

### Key Features
- **Duration Mapping**: Maps requested durations to 5s or 10s (standard) or 3-15s for `kling-v3` [src/lib/ai/providers/kling-video.ts:87-92]().
- **Mode Switching**: 
    - **Keyframe Mode**: Uses the `/v1/videos/image2video` endpoint with `image` and `tail_image` [src/lib/ai/providers/kling-video.ts:109-123]().
    - **Reference Mode**: Uses `/v1/videos/text2video` with `reference_image`. Includes a fallback to standard T2V if the reference image is rejected [src/lib/ai/providers/kling-video.ts:146-178]().
- **Polling**: Implements `pollForResult` to check task status (`submitted` -> `processing` -> `succeed`) [src/lib/ai/providers/kling-video.ts:194]().

Sources: [src/lib/ai/providers/kling-video.ts:1-207]().

---

## VeoProvider

The `VeoProvider` utilizes the Google GenAI SDK to interface with Google's Veo models (2.0, 3.0, 3.1).

### Technical Details
- **Model Branching**: 
    - **Veo 3.1**: Supports `referenceImages` mode where the `initialImage` (scene frame) and character references are sent in the `config` object rather than as a primary image input [src/lib/ai/providers/veo.ts:108-138]().
    - **Veo 3.0**: Specifically disables `lastFrame` support as it is incompatible with this version [src/lib/ai/providers/veo.ts:83-86]().
- **Safety Filters**: Detects and throws errors if `raiMediaFilteredCount` is greater than zero, providing the reasons for the block [src/lib/ai/providers/veo.ts:147-151]().
- **Duration Clamping**: Strictly enforces valid durations of 4, 6, or 8 seconds [src/lib/ai/providers/veo.ts:8-14]().

Sources: [src/lib/ai/providers/veo.ts:1-193]().

---

## Seedance & UCloud Providers

The system provides two Seedance implementations: `SeedanceProvider` (direct Volcengine/Ark) and `UCloudSeedanceProvider` (via UCloud ModelVerse).

### Multi-Reference Capability (Seedance 2.0)
Both providers detect `seedance-2` in the model name to enable advanced features:
- **Audio Generation**: Sets `generate_audio: true` [src/lib/ai/providers/seedance.ts:108]().
- **Reference Roles**: Maps the `initialImage` and `referenceImages` array to multiple `reference_image` roles in the request body [src/lib/ai/providers/seedance.ts:121-135]().
- **Last Frame Return**: Seedance can return the final frame of the generated video, which is stored via `lastFrameUrl` to maintain temporal continuity in the pipeline [src/lib/ai/providers/seedance.ts:149]().

Sources: [src/lib/ai/providers/seedance.ts:97-153](), [src/lib/ai/providers/ucloud-seedance.ts:105-176]().

---

## WanVideoProvider

The `WanVideoProvider` supports the Wan 2.1, 2.6, and 2.7 model series via the DashScope API.

### Model Logic
- **Wan 2.7**: Uses a unified `wan2.7-r2v` model for both keyframe and reference modes, passing inputs via a `media` array [src/lib/ai/providers/wan-video.ts:145-161]().
- **Wan 2.6/2.1**: Uses standard `img_url` fields for image-to-video tasks [src/lib/ai/providers/wan-video.ts:165-175]().
- **Resolution Mapping**: Maps common aspect ratios (16:9, 4:3, etc.) to specific pixel dimensions required by the Wan API (e.g., "16:9" -> "1280*720") [src/lib/ai/providers/wan-video.ts:25-34]().

Sources: [src/lib/ai/providers/wan-video.ts:42-220]().

---

## Polling and Lifecycle

All video providers follow a common asynchronous execution pattern to handle the long-running nature of video generation.

**Generation Lifecycle and File Persistence**
```mermaid
sequenceDiagram
    participant Pipeline as Pipeline Handler
    participant Provider as VideoProvider
    participant API as External AI API
    participant FS as Local File System

    Pipeline->>Provider: generateVideo(params)
    Provider->>API: POST /tasks/submit (Base64/URL)
    API-->>Provider: task_id
    loop Every 5-10s
        Provider->>API: GET /tasks/status
        API-->>Provider: status (processing/succeed)
    end
    Provider->>API: GET video_url (Download)
    API-->>Provider: MP4 Buffer
    Provider->>FS: Write to /uploads/videos/{genId}.mp4
    Provider-->>Pipeline: { filePath: string }
```

### File Management
1. **Base64 Conversion**: Local frame assets (stored in `/uploads/frames/`) are converted to Base64 strings or temporary URLs before transmission to the provider [src/lib/ai/providers/kling-video.ts:37-57]().
2. **Persistence**: Once generation is complete, the provider downloads the video and saves it to a unique path using `genId()` [src/lib/ai/providers/kling-video.ts:199-203]().
3. **Clean-up**: The system tracks the `filePath` in the `shot_assets` table for subsequent assembly stages.

Sources: [src/lib/ai/providers/kling-video.ts:194-206](), [src/lib/ai/providers/veo.ts:161-168](), [src/app/api/projects/[id]/shots/[shotId]/upload/route.ts:41-47]().

---

# Page: External Agent Integration

# External Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drizzle/0052_add_agents.sql
- [src/app/api/agents/[id]/route.ts](src/app/api/agents/[id]/route.ts)
- src/app/api/agents/route.ts
- [src/app/api/projects/[id]/agent-bindings/route.ts](src/app/api/projects/[id]/agent-bindings/route.ts)
- src/components/agent-picker.tsx
- src/lib/ai/agent-caller.ts
- src/stores/agent-store.ts

</details>



The External Agent Integration system allows AI Comic Builder to delegate complex pipeline tasks—such as script parsing, character extraction, and storyboard splitting—to external LLM-based agents or workflows. This system provides a flexible alternative to standard AI providers by supporting specialized platforms like Alibaba Bailian, Dify, and Coze.

## Overview and Purpose

The agent system is designed to wrap specialized workflows that might involve multiple LLM steps, RAG, or custom logic hosted on third-party platforms. By binding an agent to a specific pipeline task (category), the application can bypass standard prompt templates and utilize the agent's internal logic instead.

### Key Data Entities

The system relies on two primary tables in the SQLite database:
1.  **`agents`**: Stores global agent configurations including API keys, application IDs, and the platform type [drizzle/0052_add_agents.sql:1-11]().
2.  **`agent_bindings`**: Manages the project-specific mapping between a pipeline task category and a configured agent [drizzle/0052_add_agents.sql:15-21]().

**Sources:** [drizzle/0052_add_agents.sql:1-21](), [src/app/api/agents/route.ts:32-35]()

---

## Agent System Architecture

The integration follows a "Router-Wrapper" pattern. When a pipeline task is executed, the system checks for a bound agent. If found, it routes the request through the `agent-caller.ts` utility.

### Data Flow Diagram

The following diagram illustrates how a pipeline task (e.g., `shot_split`) is routed to an external agent.

"Agent Integration Flow"
```mermaid
graph TD
    subgraph "Pipeline Execution Space"
        Task["Pipeline Handler (e.g. handleShotSplit)"]
        Router["findBoundAgent (Router)"]
        Wrapper["callAndValidateAgent (Wrapper)"]
    end

    subgraph "Code Entity Space"
        DB_Bindings[("Table: agent_bindings")]
        DB_Agents[("Table: agents")]
        Caller["src/lib/ai/agent-caller.ts"]
    end

    subgraph "External Platforms"
        Bailian["Alibaba Bailian (DashScope)"]
        Dify["Dify Workflow"]
        Coze["Coze Workflow"]
    end

    Task --> Router
    Router -- "Query Bindings" --> DB_Bindings
    Router -- "Fetch Config" --> DB_Agents
    Router -- "Agent Config" --> Wrapper
    Wrapper --> Caller
    
    Caller -- "SSE/POST" --> Bailian
    Caller -- "Streaming Workflow" --> Dify
    Caller -- "Workflow Run" --> Coze
```
**Sources:** [src/lib/ai/agent-caller.ts:14-31](), [src/app/api/projects/[id]/agent-bindings/route.ts:12-23](), [src/stores/agent-store.ts:25-55]()

---

## Implementation Details

### Multi-Platform Caller (`agent-caller.ts`)
The core logic for communicating with external platforms resides in `src/lib/ai/agent-caller.ts`. It supports both streaming and non-streaming interactions.

*   **Bailian (DashScope):** Uses the `completion` API with optional `X-DashScope-SSE` for incremental output [src/lib/ai/agent-caller.ts:34-51]().
*   **Dify:** Targets the `/v1/workflows/run` endpoint. It supports streaming by parsing `text_chunk` and `node_finished` events from the SSE stream [src/lib/ai/agent-caller.ts:103-121]().
*   **Coze:** Currently falls back to non-streaming for workflow runs, as workflows do not natively support SSE in the same manner as chat [src/lib/ai/agent-caller.ts:20-28]().

### Supported Task Categories
Agents can be bound to specific categories defined in the system [src/app/api/agents/route.ts:32-35]():
*   `script_outline`, `script_generate`, `script_parse`
*   `character_extract`, `shot_split`
*   `keyframe_prompts`, `video_prompts`, `ref_image_prompts`, `ref_video_prompts`

### Management APIs
The system provides REST endpoints for CRUD operations on agents and their project bindings:
*   **`GET /api/agents`**: Lists agents available to the current user [src/app/api/agents/route.ts:8-15]().
*   **`POST /api/agents`**: Registers a new agent configuration [src/app/api/agents/route.ts:17-54]().
*   **`PUT /api/projects/[id]/agent-bindings`**: Associates an agent with a task category for a specific project [src/app/api/projects/[id]/agent-bindings/route.ts:26-78]().

**Sources:** [src/lib/ai/agent-caller.ts:1-181](), [src/app/api/agents/route.ts:1-55](), [src/app/api/projects/[id]/agent-bindings/route.ts:1-79]()

---

## Frontend Integration

The frontend manages agents via the `useAgentStore` (Zustand) and provides a specialized `AgentPicker` component for UI selection.

### Agent Entity Mapping

"Frontend Agent Management"
```mermaid
classDiagram
    class AgentStore {
        +agents: AgentInfo[]
        +bindings: AgentBinding[]
        +fetchAgents()
        +fetchBindings(projectId)
        +setBinding(projectId, category, agentId)
    }
    class AgentPicker {
        +projectId: string
        +category: string
        +selectedAgent: AgentInfo
        +render()
    }
    class AgentAPI {
        +GET /api/agents
        +PUT /api/projects/:id/agent-bindings
    }

    AgentPicker ..> AgentStore : uses
    AgentStore ..> AgentAPI : calls
```

### UI Components
*   **`AgentPicker`**: A dropdown component used in settings or generation panels. It allows users to select a specific agent for a task category or revert to the "Default Agent" (the standard LLM provider) [src/components/agent-picker.tsx:13-52]().
*   **`useAgentStore`**: Orchestrates state for available agents and their current project-level bindings. It uses `apiFetch` to sync with the backend [src/stores/agent-store.ts:25-55]().

**Sources:** [src/components/agent-picker.tsx:1-102](), [src/stores/agent-store.ts:1-56]()

---

## Directory Structure: `agents/`
The codebase includes a dedicated `agents/` directory (located at the root) containing pre-built workflow definitions. These JSON or YAML files are intended to be imported into Dify or Coze to quickly set up the required logic for pipeline tasks.

| Directory | Content Description |
| :--- | :--- |
| `agents/dify/` | Exported DSL files for Dify workflows (e.g., Shot Splitter, Character Extractor). |
| `agents/coze/` | Workflow configurations and node definitions for the Coze platform. |
| `agents/prompts/` | System prompts used within these external agents to ensure output consistency with the application's parsers. |

**Sources:** [src/lib/ai/agent-caller.ts:1-4]() (Contextual reference to platform support).

---

# Page: Prompt Engineering System

# Prompt Engineering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/lib/ai/prompts/ref-image-prompts.ts
- src/lib/ai/prompts/registry.ts
- src/lib/ai/prompts/resolver.ts
- src/lib/ai/prompts/shot-split.ts
- src/lib/pipeline/shot-split.ts

</details>



The AI Comic Builder employs a modular, slot-based prompt architecture designed to decouple the complex logic of AI instructions from the execution code. This system allows for granular customization of instructions—ranging from high-level storytelling principles to low-level physical constraints for video generation—without requiring code changes.

### System Overview

The system is built around a centralized registry that defines the structure of prompts used across the entire pipeline. Prompts are not treated as static strings but as dynamic assemblies of "Slots" that can be overridden at different scopes (Global or Project-level).

**Prompt Generation Flow**
1.  **Request**: A pipeline handler (e.g., `handleShotSplit`) requests a prompt by its key.
2.  **Resolution**: The `resolvePrompt` function checks the database for overrides.
3.  **Prioritization**: The system follows a priority chain: `Project-level Override` > `Global Override` > `Code Default`.
4.  **Assembly**: The `buildFullPrompt` function concatenates the resolved slots into a final system string.

### Core Architecture

The architecture bridges the gap between natural language instructions and the technical requirements of the generation pipeline.

**Prompt System Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Role Definitions"]
        B["Output Formats (JSON/Markdown)"]
        C["Visual Style Guidelines"]
    end

    subgraph "Code Entity Space"
        D["PROMPT_REGISTRY"]
        E["PromptDefinition Interface"]
        F["resolvePrompt()"]
        G["buildFullPrompt()"]
        H["promptTemplates Table"]
    end

    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> G
    F --> H
    H --> G
    G --> I["Final System Prompt String"]
    
    style D stroke-width:2px
    style F stroke-width:2px
```
**Sources:** [src/lib/ai/prompts/registry.ts:16-56](), [src/lib/ai/prompts/resolver.ts:15-50]()

### The PROMPT_REGISTRY

The `PROMPT_REGISTRY` serves as the single source of truth for all 15+ prompt types used in the application. Each entry is a `PromptDefinition` that categorizes the prompt and defines its constituent slots.

| Category | Prompt Key | Purpose |
| :--- | :--- | :--- |
| **Script** | `script_generate` | Converts creative ideas into structured screenplays. |
| **Character** | `character_extract` | Parses characters, appearances, and traits from scripts. |
| **Shot** | `shot_split` | Decomposes scripts into time-stamped, JSON-formatted shot lists. |
| **Frame** | `keyframe_prompts` | Generates detailed visual descriptions for start/end frames. |
| **Video** | `video_generate` | Instructs video models on motion, speed, and temporal consistency. |

**Sources:** [src/lib/ai/prompts/registry.ts:29-56](), [src/lib/ai/prompts/registry.ts:90-235]()

### Slot-Based Modular Prompts

Instead of monolithic blocks of text, prompts are broken into `PromptSlot` objects. This allows the UI to present specific sections (like "Language Rules" or "Output Format") to the user for editing while potentially locking others to prevent breaking the pipeline.

**Slot Structure**
- **Editable**: Boolean flag determining if the slot appears in the Customization UI.
- **Default Content**: The fallback string defined in the codebase.
- **Reassembly**: The `buildFullPrompt` method in the registry defines how these slots are stitched together (e.g., adding specific separators or dynamic parameters like `maxDuration`).

**Sources:** [src/lib/ai/prompts/registry.ts:16-27](), [src/lib/ai/prompts/shot-split.ts:1-17]()

### Prompt Resolution Logic

The `resolver.ts` handles the complexity of merging user customizations with system defaults. It supports two modes:
1.  **Slot Mode**: Individual parts of a prompt are replaced by user versions.
2.  **Advanced Mode**: The entire system prompt is replaced by a single user-provided string (identified by a `null` `slotKey` in the database).

**Resolution Sequence Diagram**

```mermaid
sequenceDiagram
    participant P as Pipeline (e.g., handleShotSplit)
    participant R as resolver.ts
    participant DB as SQLite (promptTemplates)
    participant REG as registry.ts

    P->>R: resolvePrompt("shot_split", {projectId, userId})
    R->>DB: Query full-prompt overrides (slotKey IS NULL)
    alt Project-level Full Override exists
        DB-->>R: Return project-scoped content
    else Global Full Override exists
        DB-->>R: Return global-scoped content
    else No Full Override
        R->>REG: getDefaultSlotContents("shot_split")
        REG-->>R: Default Slot Map
        loop For each Slot
            R->>DB: Query project-level slot override
            R->>DB: Query global-level slot override
        end
        R->>REG: buildFullPrompt(mergedSlotContents)
        REG-->>R: Final Prompt String
    end
    R-->>P: Return Final Prompt
```
**Sources:** [src/lib/ai/prompts/resolver.ts:15-86](), [src/lib/pipeline/shot-split.ts:68-71]()

### Child Pages

For detailed implementation details, registry entries, and UI documentation, refer to the following sub-pages:

*   **[Prompt Registry & Slots](#5.1)**: Deep dive into the `PROMPT_REGISTRY`, individual `PromptSlot` definitions for all 15 keys, and the technical implementation of `buildFullPrompt`.
*   **[Prompt Template Customization UI](#5.2)**: Documentation of the `PromptEditor`, the transition between Slot Mode and Advanced Mode, and the Preset system for saving/restoring prompt configurations.

**Sources:** [src/lib/ai/prompts/registry.ts:1-235](), [src/lib/ai/prompts/resolver.ts:1-135]()

---

# Page: Prompt Registry & Slots

# Prompt Registry & Slots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/docker-publish.yml
- [src/app/api/projects/[id]/prompt-templates/[promptKey]/route.ts](src/app/api/projects/[id]/prompt-templates/[promptKey]/route.ts)
- [src/app/api/projects/[id]/prompt-templates/route.ts](src/app/api/projects/[id]/prompt-templates/route.ts)
- [src/app/api/prompt-templates/[promptKey]/route.ts](src/app/api/prompt-templates/[promptKey]/route.ts)
- src/app/api/prompt-templates/preview/route.ts
- src/app/api/prompt-templates/registry/route.ts
- src/app/api/prompt-templates/route.ts
- src/app/api/prompt-templates/validate/route.ts
- src/lib/ai/ai-sdk.ts
- src/lib/ai/prompts/blocks.ts
- src/lib/ai/prompts/character-image.ts
- src/lib/ai/prompts/frame-generate.ts
- src/lib/ai/prompts/keyframe-prompts.ts
- src/lib/ai/prompts/ref-image-prompts.ts
- src/lib/ai/prompts/ref-video-prompt-generate.ts
- src/lib/ai/prompts/registry.ts
- src/lib/ai/prompts/resolver.ts
- src/lib/ai/prompts/script-generate.ts
- src/lib/ai/prompts/script-parse.ts
- src/lib/ai/prompts/shot-split.ts
- src/lib/ai/providers/kling-image.ts
- src/lib/pipeline/character-image.ts
- src/lib/pipeline/continuity-check.ts
- src/lib/pipeline/shot-split.ts
- src/lib/pipeline/video-quality-check.ts

</details>



The AI Comic Builder utilizes a centralized **Prompt Engineering System** to manage the complex instructions required for script generation, character extraction, shot splitting, and video synthesis. This system decomposes monolithic prompts into modular **Slots**, allowing for granular customization, inheritance across project scopes, and consistent enforcement of physics or language rules.

## Core Data Structures

### PromptDefinition
A `PromptDefinition` represents a complete AI task (e.g., "Script Generation"). It acts as a template composed of multiple `PromptSlot` entries.

- **Key**: Unique identifier (e.g., `script_generate`, `shot_split`).
- **Category**: Groups prompts into `script`, `character`, `shot`, `frame`, or `video`.
- **Slots**: An ordered array of `PromptSlot` objects that are concatenated to form the final system prompt.
- **buildFullPrompt**: A function that assembles the slots, injecting dynamic parameters like `maxDuration` or `characterDescriptions`.

Sources: `[src/lib/ai/prompts/registry.ts:36-56]()`

### PromptSlot
A `PromptSlot` is the smallest unit of an AI instruction.

- **Editable**: Boolean flag. If `false`, the slot is "locked" (usually containing critical machine-parsing instructions or physics constraints) and cannot be modified via the UI.
- **DefaultContent**: The fallback text used if no override exists in the database.

Sources: `[src/lib/ai/prompts/registry.ts:16-27]()`

---

## The Prompt Registry (15 Entries)

The `PROMPT_REGISTRY` contains the logic for all pipeline stages. Below are the primary prompt keys and their roles:

| Key | Category | Purpose |
|:---|:---|:---|
| `script_generate` | `script` | Converts creative ideas into structured screenplays with machine-readable style/character blocks. |
| `script_outline` | `script` | Generates high-level story beats before the full script. |
| `script_parse` | `script` | Structured extraction of scenes and dialogue from uploaded text files. |
| `character_extract` | `character` | Identifies characters and visual traits from a script. |
| `character_image` | `character` | Generates a 4-view character turnaround (Front, 3/4, Side, Back). |
| `shot_split` | `shot` | Breaks scenes into 5-15s shots with `startFrame` and `endFrame` descriptions. |
| `ref_image_prompts` | `shot` | Generates 1-4 environment/scene reference image prompts per shot. |
| `frame_generate_first` | `frame` | Generates the opening frame of a shot using character/scene references. |
| `frame_generate_last` | `frame` | Generates the closing frame, ensuring continuity with the first frame. |
| `video_generate` | `video` | Final prompt for I2V (Image-to-Video) models like Kling or Veo. |
| `ref_video_prompts` | `video` | Generates Seedance-style prose with `@图片N` reference mapping. |
| `continuity_check` | `shot` | VLM-based check to ensure visual consistency between two frames. |
| `video_quality_check` | `video` | Evaluates generated video for artifacts or limb/face distortion. |

Sources: `[src/lib/ai/prompts/registry.ts:90-240]()`, `[src/lib/pipeline/continuity-check.ts:8-22]()`, `[src/lib/pipeline/video-quality-check.ts:9-23]()`

---

## Prompt Resolution Logic

The system uses a hierarchical priority chain to determine which text to use for a specific slot. This allows for global defaults while permitting project-specific fine-tuning.

### The Resolver Chain
The `resolvePrompt` function follows this priority:
1. **Project-Level Overrides**: Stored in the `prompt_templates` table with a specific `projectId`.
2. **Global Overrides**: Stored in `prompt_templates` where `projectId` is NULL.
3. **Code Defaults**: The `defaultContent` defined in `registry.ts`.

### Logic Flow: Natural Language to Code Entity
The following diagram illustrates how a user's intent (Natural Language Space) is transformed into a structured AI request through the `resolvePrompt` and `buildFullPrompt` functions.

**Prompt Assembly Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (User/System)"
        A["User Intent (e.g. 'Generate Script')"]
        B["Global Style Rules (blocks.ts)"]
        C["Project Customizations (UI)"]
    end

    subgraph "Code Entity Space (System Logic)"
        D["resolvePrompt() function"]
        E["PROMPT_REGISTRY (registry.ts)"]
        F["prompt_templates Table (SQLite)"]
        G["buildFullPrompt() method"]
        H["AI Provider (generateText)"]
    end

    A --> D
    C --> F
    F -- "Project > Global" --> D
    E -- "Fallback Defaults" --> D
    B -- "Imported into" --> E
    D --> G
    G -- "Assembled System Prompt" --> H
```
Sources: `[src/lib/ai/prompts/resolver.ts:1-20]()`, `[src/lib/ai/prompts/registry.ts:52-56]()`

---

## Technical Implementation Details

### Slot Assembly & Parameter Injection
Prompts are not just static text; they often require runtime data. The `buildFullPrompt` method accepts a `params` object to inject dynamic context.

**Example: Shot Splitting**
In `handleShotSplit`, the system fetches character descriptions and relations from the database, then passes them to the builder.
```typescript
// From src/lib/pipeline/shot-split.ts
const systemPrompt = await resolvePrompt("shot_split", { projectId });
const userPrompt = buildShotSplitPrompt(screenplay, characterDescriptions, ...);
```
The `shot_split` definition specifically calculates `proportionalTiers` based on the project's `maxDuration` to ensure the AI understands how much motion to describe for a 5s vs. 15s clip.

Sources: `[src/lib/pipeline/shot-split.ts:68-78]()`, `[src/lib/ai/prompts/shot-split.ts:1-17]()`

### Reusable Blocks
To maintain consistency across different AI tasks (e.g., ensuring "Art Style" rules are the same for both Character generation and Frame generation), the system uses shared "Blocks" in `blocks.ts`.

- `physicsRealismBlock`: Enforces gravity and forbids metaphors (e.g., "running like a cheetah") to prevent AI from drawing literal animals.
- `themeStyleMappingBlock`: Maps genres (Cyberpunk, Xianxia) to specific rendering styles.
- `languageRuleBlock`: Ensures the AI responds in the same language as the input script.

Sources: `[src/lib/ai/prompts/blocks.ts:6-82]()`

### Data Flow for Reference Video Prompts
The `ref_video_prompts` (Seedance/Jimeng style) require a specific mapping of image indices to `@图片N` syntax.

**Entity Association Diagram**
```mermaid
graph LR
    subgraph "Input Entities"
        S["Shot (motionScript)"]
        C["Characters (visualHint)"]
        SF["Scene Frames (label)"]
    end

    subgraph "Prompt Builder (ref-video-prompt-generate.ts)"
        B["buildRefVideoPromptRequest()"]
        M["Index Mapping (@图片1, @图片2)"]
    end

    subgraph "Final Output"
        P["Seedance Prose Prompt"]
    end

    S --> B
    C --> B
    SF --> B
    B --> M
    M --> P
```
Sources: `[src/lib/ai/prompts/ref-video-prompt-generate.ts:27-85]()`

### Registry Discovery API
The frontend discovers available prompts and their structures via the `/api/prompt-templates/registry` route, which serializes the `PROMPT_REGISTRY` for the `PromptEditor` UI.

Sources: `[src/app/api/prompt-templates/registry/route.ts:1-15]()`

---

# Page: Prompt Template Customization UI

# Prompt Template Customization UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drizzle/0014_add_prompt_templates.sql
- drizzle/0015_add_use_project_prompts.sql
- [src/app/[locale]/project/[id]/layout.tsx](src/app/[locale]/project/[id]/layout.tsx)
- [src/app/[locale]/project/[id]/prompts/page.tsx](src/app/[locale]/project/[id]/prompts/page.tsx)
- [src/app/[locale]/settings/prompts/page.tsx](src/app/[locale]/settings/prompts/page.tsx)
- [src/app/api/prompt-presets/[presetId]/apply/route.ts](src/app/api/prompt-presets/[presetId]/apply/route.ts)
- [src/app/api/prompt-presets/[presetId]/route.ts](src/app/api/prompt-presets/[presetId]/route.ts)
- src/app/api/prompt-presets/route.ts
- [src/app/api/prompt-templates/[promptKey]/versions/[vid]/restore/route.ts](src/app/api/prompt-templates/[promptKey]/versions/[vid]/restore/route.ts)
- [src/app/api/prompt-templates/[promptKey]/versions/route.ts](src/app/api/prompt-templates/[promptKey]/versions/route.ts)
- src/components/prompt-templates/advanced-editor.tsx
- src/components/prompt-templates/preset-dialog.tsx
- src/components/prompt-templates/project-prompt-cards.tsx
- src/components/prompt-templates/prompt-drawer.tsx
- src/components/prompt-templates/prompt-edit-button.tsx
- src/components/prompt-templates/prompt-editor.tsx
- src/components/prompt-templates/prompt-preview.tsx
- src/components/prompt-templates/slot-list.tsx
- src/lib/ai/prompts/presets.ts

</details>



The Prompt Template Customization UI provides a comprehensive interface for managing and overriding the AI generation prompts. It allows users to modify prompts at two levels: **Global** (affecting all projects) and **Project-scoped** (specific to a single project). The system supports a modular "Slot Mode" for guided editing and an "Advanced Mode" for full template control, backed by a versioning and preset system.

## UI Architecture Overview

The UI is built around the `usePromptTemplateStore`, which synchronizes local edits with the server-side `prompt_templates` table.

### Core Components

| Component | Role |
| :--- | :--- |
| `PromptEditor` | The main container that manages the editing mode (slots vs advanced) and data fetching [src/components/prompt-templates/prompt-editor.tsx:41-43](). |
| `SlotList` | Displays the segments of a prompt, distinguishing between editable and locked slots [src/components/prompt-templates/slot-list.tsx:12-14](). |
| `AdvancedEditor` | A raw text editor for the entire assembled prompt with structure validation [src/components/prompt-templates/advanced-editor.tsx:18-32](). |
| `PromptPreview` | A real-time previewer that assembles slots and highlights overridden sections [src/components/prompt-templates/prompt-preview.tsx:8-12](). |
| `ProjectPromptCards` | A dashboard view within a project to manage specific overrides and toggle project-scoped prompts [src/components/prompt-templates/project-prompt-cards.tsx:89-91](). |

### Component Interaction Diagram

This diagram maps the UI components to their underlying state management and API interactions.

```mermaid
graph TD
    subgraph "Frontend (React Components)"
        PE["PromptEditor (prompt-editor.tsx)"]
        SL["SlotList (slot-list.tsx)"]
        AE["AdvancedEditor (advanced-editor.tsx)"]
        PP["PromptPreview (prompt-preview.tsx)"]
        PPC["ProjectPromptCards (project-prompt-cards.tsx)"]
    end

    subgraph "State Management"
        Store["usePromptTemplateStore (Zustand)"]
    end

    subgraph "API Layer"
        RegistryAPI["/api/prompt-templates/registry"]
        TemplatesAPI["/api/prompt-templates/[promptKey]"]
        PreviewAPI["/api/prompt-templates/preview"]
    end

    PE --> Store
    SL --> Store
    AE --> Store
    PP --> PreviewAPI
    PPC --> TemplatesAPI
    Store --> RegistryAPI
    Store --> TemplatesAPI
```
Sources: [src/components/prompt-templates/prompt-editor.tsx:41-60](), [src/components/prompt-templates/prompt-preview.tsx:36-43](), [src/components/prompt-templates/project-prompt-cards.tsx:100-119]()

## Editing Modes

### Slot Mode
Slot mode breaks down complex prompts into logical chunks (e.g., "System Role", "Style Instructions", "Negative Prompt").
- **Editable Slots**: Users can modify the content of specific keys.
- **Locked Slots**: Structural parts of the prompt (like technical delimiters) that are read-only [src/components/prompt-templates/slot-list.tsx:69-84]().
- **Placeholders**: The UI automatically resolves dynamic values like `{{MIN_DURATION}}` and `{{MAX_DURATION}}` based on the selected model's limits [src/components/prompt-templates/prompt-editor.tsx:136-147]().

### Advanced Mode
Advanced mode allows editing the full raw text of the template.
- **Validation**: Before saving, the `handleValidateAndSave` function calls `/api/prompt-templates/validate` to ensure required structural markers are still present [src/components/prompt-templates/advanced-editor.tsx:70-89]().
- **Warnings**: If the structure is significantly altered, a warning banner is shown, allowing the user to "Save Anyway" or restore the default section [src/components/prompt-templates/advanced-editor.tsx:143-179]().

## Project-Scoped Overrides

The system allows projects to have their own set of prompt templates, which take precedence over global settings.

1.  **Toggle**: Projects must explicitly enable overrides via `useProjectPrompts` [src/components/prompt-templates/project-prompt-cards.tsx:140-146]().
2.  **Storage**: Overrides are stored in the `prompt_templates` table with `scope = 'project'` and a specific `project_id` [drizzle/0014_add_prompt_templates.sql:1-11]().
3.  **Inheritance**: If a project-scoped prompt is deleted, the system falls back to the global template, and eventually to the hardcoded defaults in the registry [src/components/prompt-templates/project-prompt-cards.tsx:167-188]().

### Data Flow for Project Overrides

```mermaid
sequenceDiagram
    participant UI as ProjectPromptCards
    participant API as /api/projects/[id]/prompt-templates
    participant DB as SQLite (prompt_templates)

    UI->>API: GET (Fetch overrides)
    API->>DB: SELECT WHERE project_id = id
    DB-->>API: Rows
    API-->>UI: ProjectPromptTemplate[]
    
    UI->>API: PUT /:promptKey (Save override)
    API->>DB: UPSERT (scope='project', project_id=id)
    DB-->>API: Success
    API-->>UI: Updated Template
```
Sources: [src/components/prompt-templates/project-prompt-cards.tsx:100-113](), [drizzle/0014_add_prompt_templates.sql:13-14]()

## Preset System

The `PresetDialog` manages both built-in and user-created presets.

- **Built-in Presets**: Defined in `BUILT_IN_PRESETS` [src/lib/ai/prompts/presets.ts]().
- **User Presets**: Stored in the `prompt_presets` table [drizzle/0014_add_prompt_templates.sql:29-36]().
- **Application**: Applying a preset triggers the `/api/prompt-presets/[presetId]/apply` route, which iterates through the preset's slots and performs an upsert into the `prompt_templates` table [src/app/api/prompt-presets/[presetId]/apply/route.ts:57-114]().
- **Versioning**: Before an existing template is overwritten by a preset or manual edit, the current content is archived into the `prompt_versions` table [src/app/api/prompt-presets/[presetId]/apply/route.ts:83-87]().

## Key API Endpoints

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/api/prompt-templates/registry` | GET | Returns the default prompt structure and slot definitions. |
| `/api/prompt-templates` | GET/PUT | Manages global prompt overrides. |
| `/api/projects/[id]/prompt-templates` | GET/PUT | Manages project-specific prompt overrides. |
| `/api/prompt-templates/preview` | POST | Assembles slots into a full prompt for UI display. |
| `/api/prompt-presets/[id]/apply` | POST | Overwrites current templates with preset values. |

Sources: [src/components/prompt-templates/prompt-editor.tsx:78-85](), [src/components/prompt-templates/prompt-preview.tsx:36-41](), [src/app/api/prompt-presets/[presetId]/apply/route.ts:10-13]()

---

# Page: Frontend UI Components

# Frontend UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drizzle/0001_add_user_id.sql
- [src/app/[locale]/(dashboard)/page.tsx](src/app/[locale]/(dashboard)/page.tsx)
- src/components/create-project-dialog.tsx
- src/components/project-card.tsx

</details>



The AI Comic Builder frontend is built using **React** and **Next.js (App Router)**, leveraging **Tailwind CSS** for styling and **Lucide React** for iconography. The UI is designed as a multi-stage editor that guides users through the comic creation pipeline: from project management to scriptwriting, character design, storyboard editing, and final video generation.

This page provides a high-level overview of the component library and the primary editor interfaces.

## UI Architecture Overview

The frontend is organized into functional domains, each corresponding to a stage in the production pipeline. Shared UI elements (buttons, dialogs, inputs) are located in `src/components/ui/`, while domain-specific logic is encapsulated in feature components.

### Component Relationship Map
The following diagram illustrates how core UI entities relate to the underlying code structures and API routes.

**UI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Project Dashboard"
        "Episode List"
        "Storyboard Editor"
        "Model Settings"
    end

    subgraph "Code Entity Space"
        "DashboardPage"["DashboardPage [src/app/[locale]/(dashboard)/page.tsx]"]
        "ProjectCard"["ProjectCard [src/components/project-card.tsx]"]
        "EpisodeStore"["useEpisodeStore [src/store/use-episode-store.ts]"]
        "StoryboardUI"["EpisodeStoryboardPage [src/app/[locale]/project/[id]/storyboard/page.tsx]"]
        "ModelStore"["useModelStore [src/store/use-model-store.ts]"]
    end

    "Project Dashboard" --> "DashboardPage"
    "DashboardPage" --> "ProjectCard"
    "Episode List" --> "EpisodeStore"
    "Storyboard Editor" --> "StoryboardUI"
    "Model Settings" --> "ModelStore"
    
    "ProjectCard" -- "DELETE /api/projects/[id]" --> "ProjectsAPI"["/api/projects"]
```
Sources: [src/app/[locale]/(dashboard)/page.tsx:10-77](), [src/components/project-card.tsx:46-148](), [src/components/create-project-dialog.tsx:20-88]()

## Key Editor Modules

The application is split into four primary functional areas, each documented in detail in its respective child page.

### 1. Dashboard & Project Management
The entry point of the application. It handles the creation and deletion of projects. The system uses a fingerprint-based identification system (`ai_comic_uid` cookie) to filter projects by user.
*   **Key Components:** `ProjectCard`, `CreateProjectDialog`.
*   **Workflow:** Projects transition through statuses: `draft` → `processing` → `completed`.
*   **For details, see [Dashboard & Project Management](#6.1).**

### 2. Episode Management
Allows users to split a large project into manageable episodes. This module handles the logical grouping of scenes and shots.
*   **Key Components:** `EpisodeCard`, `EpisodeDialog`.
*   **State:** Managed via `useEpisodeStore` for reordering and CRUD operations.
*   **For details, see [Episode Management](#6.2).**

### 3. Storyboard Editor
The core creative interface where users interact with AI to generate visual assets. It supports both list and Kanban views for managing shots.
*   **Key Components:** `ShotCard`, `ShotDrawer`, `ShotKanban`, `VersionCompare`.
*   **Features:** Batch generation, character anchor injection, and non-destructive asset versioning.
*   **For details, see [Storyboard Editor](#6.3).**

### 4. Settings & Model Configuration
The configuration hub for AI providers (OpenAI, Gemini, Kling, etc.). It allows users to bind specific models or external agents to different pipeline tasks.
*   **Key Components:** `ProviderForm`, `ModelSelector`, `AgentSection`.
*   **Logic:** Uses `useModelGuard` to ensure required models are configured before generation begins.
*   **For details, see [Settings & Model Configuration](#6.4).**

## Component Interaction Flow

The frontend components interact with the backend primarily through a task-based orchestration system. UI components dispatch actions that enqueue background tasks, and the UI polls for status updates.

**Component to Task Flow**
```mermaid
sequenceDiagram
    participant UI as "React Component (e.g., ShotCard)"
    participant Store as "Zustand Store"
    participant API as "Next.js API Route (/api/projects/[id]/generate)"
    participant DB as "SQLite (Tasks Table)"

    UI->>API: User clicks "Generate" (action: "frame-generate")
    API->>DB: "enqueueTask()" with payload
    API-->>UI: Returns 202 Accepted (Task ID)
    loop Polling
        UI->>API: GET /api/tasks/[id]
        DB-->>API: Task Status (pending/processing/completed)
        API-->>UI: Status Update
    end
    UI->>Store: Update local state with new Asset URL
```
Sources: [src/components/project-card.tsx:56-67](), [src/components/create-project-dialog.tsx:28-43](), [src/app/[locale]/(dashboard)/page.tsx:13-21]()

## Shared UI Components
The project utilizes a set of primitive components built on top of Radix UI primitives:
| Component | File Path | Purpose |
| :--- | :--- | :--- |
| `Button` | `src/components/ui/button.tsx` | Standardized buttons with primary/destructive/outline variants. |
| `Dialog` | `src/components/ui/dialog.tsx` | Modal overlays for creation and confirmation (e.g., `CreateProjectDialog`). |
| `Input` | `src/components/ui/input.tsx` | Styled text inputs for project titles and prompt overrides. |
| `Label` | `src/components/ui/label.tsx` | Accessible form labels. |

Sources: [src/components/create-project-dialog.tsx:4-18](), [src/components/project-card.tsx:10-19]()

---

# Page: Dashboard & Project Management

# Dashboard & Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drizzle/0001_add_user_id.sql
- [src/app/[locale]/(dashboard)/page.tsx](src/app/[locale]/(dashboard)/page.tsx)
- src/app/api/projects/route.ts
- src/components/create-project-dialog.tsx
- src/components/fingerprint-provider.tsx
- src/components/project-card.tsx
- src/lib/assert-project-ownership.ts
- src/lib/fingerprint.ts

</details>



The Dashboard serves as the primary entry point for the AI Comic Builder. It manages the high-level project lifecycle, from creation and listing to deletion. Identification of user data is handled through a fingerprint-based system that allows for persistent project management without a formal account registration system.

## User Identification System

The application uses a "fingerprint" system to associate projects with specific users. This is implemented via a unique ID (`ai_comic_uid`) generated by middleware and persisted in both cookies and `localStorage`.

### Implementation Details
*   **Cookie Generation**: Middleware ensures a unique `ai_comic_uid` exists on the first request.
*   **Synchronization**: The `FingerprintProvider` [src/components/fingerprint-provider.tsx:12-31]() reads this cookie and syncs it to `localStorage` under the key `ai_comic_uid`.
*   **Retrieval**: The `getUserId()` utility [src/lib/fingerprint.ts:7-10]() retrieves this ID for client-side API requests.
*   **Server-side Access**: API routes use `getUserIdFromRequest` to extract the ID from the request context [src/app/api/projects/route.ts:9]().

### Security & Ownership
Every project row in the `projects` table contains a `userId` column [drizzle/0001_add_user_id.sql:1](). Before any sensitive operation (PATCH/DELETE), the system calls `assertProjectOwnership` [src/lib/assert-project-ownership.ts:10-21]() to verify that the requesting user's ID matches the project's owner.

**Sources:**
* [src/components/fingerprint-provider.tsx:1-31]()
* [src/lib/fingerprint.ts:1-11]()
* [src/lib/assert-project-ownership.ts:1-22]()
* [drizzle/0001_add_user_id.sql:1-4]()

---

## Project Lifecycle & Status

Projects transition through three primary states, reflected in the `status` field of the `projects` table.

| Status | UI Indicator | Description |
| :--- | :--- | :--- |
| `draft` | Muted Circle | Initial state after creation. No processing has started. |
| `processing` | Pulsing Sparkle | Active generation tasks (script, character, or video) are running in the task queue. |
| `completed` | Green Check | All requested generation steps for the current scope are finished. |

The `ProjectCard` component [src/components/project-card.tsx:28-44]() maps these statuses to specific visual configurations (colors, icons, and animations).

**Sources:**
* [src/components/project-card.tsx:21-44]()
* [src/app/api/projects/route.ts:23-31]()

---

## Dashboard Components

### DashboardPage
The main dashboard [src/app/[locale]/(dashboard)/page.tsx:10-77]() performs a server-side fetch of all projects belonging to the current `userId`. It handles the empty state by displaying a call-to-action to create the first project.

### CreateProjectDialog
A modal component [src/components/create-project-dialog.tsx:20-88]() that captures a project title and triggers a `POST` request to `/api/projects`. Upon success, it redirects the user to the script editor for the new project.

### ProjectCard
Represents an individual project. It displays:
*   **Metadata**: Title and creation date [src/components/project-card.tsx:98-105]().
*   **Status**: Visual badge based on `statusConfig` [src/components/project-card.tsx:109-115]().
*   **Navigation**: Links to the project's episode list [src/components/project-card.tsx:71]().
*   **Management**: Provides a delete confirmation dialog [src/components/project-card.tsx:124-145]().

**Sources:**
* [src/app/[locale]/(dashboard)/page.tsx:1-77]()
* [src/components/create-project-dialog.tsx:1-89]()
* [src/components/project-card.tsx:1-149]()

---

## Project CRUD Operations

The following diagram illustrates the data flow for creating and retrieving projects, bridging the UI components to the API and Database layers.

### Project Data Flow: Creation and Retrieval

```mermaid
sequenceDiagram
    participant UI as "CreateProjectDialog"
    participant API as "api/projects/route.ts"
    participant DB as "SQLite (projects table)"

    Note over UI: User enters title
    UI->>API: POST { title }
    activate API
    API->>API: getUserIdFromRequest()
    API->>API: genId() (from lib/id)
    API->>DB: INSERT INTO projects (id, userId, title, status='draft')
    DB-->>API: Project Record
    API-->>UI: 201 Created (JSON)
    deactivate API
    UI->>UI: router.push(/project/[id]/script)

    Note over UI: Dashboard Loading
    UI->>API: GET /api/projects
    API->>DB: SELECT * FROM projects WHERE userId = ? ORDER BY createdAt DESC
    DB-->>API: Project List
    API-->>UI: JSON Array
```

**Sources:**
* [src/app/api/projects/route.ts:8-35]()
* [src/components/create-project-dialog.tsx:28-43]()
* [src/app/[locale]/(dashboard)/page.tsx:15-21]()

### Project Deletion Flow

Deletion is handled via a `DELETE` request to a dynamic route.

```mermaid
graph TD
    subgraph "Frontend: ProjectCard"
        A["Click Trash Icon"] --> B["setDeleteOpen(true)"]
        B --> C["handleDelete()"]
        C --> D["apiFetch('/api/projects/[id]', { method: 'DELETE' })"]
    end

    subgraph "Backend: Project API"
        D --> E["assertProjectOwnership(request, projectId)"]
        E -- "Owned" --> F["db.delete(projects).where(eq(id, projectId))"]
        E -- "Not Owned" --> G["403 Forbidden"]
        F --> H["200 OK"]
    end

    H --> I["router.refresh()"]
```

**Sources:**
* [src/components/project-card.tsx:56-67]()
* [src/lib/assert-project-ownership.ts:10-21]()
* [src/app/api/projects/route.ts:8-35]() (Context: Standard REST pattern used across project routes)

---

## API Reference: Projects

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/projects` | Returns all projects for the authenticated user ID [src/app/api/projects/route.ts:8-16](). |
| `POST` | `/api/projects` | Creates a new project. Required body: `{ title: string }` [src/app/api/projects/route.ts:18-34](). |
| `DELETE` | `/api/projects/[id]` | Deletes the project if the `userId` matches the owner. |

**Sources:**
* [src/app/api/projects/route.ts:1-35]()
* [src/lib/api-fetch.ts:1-30]() (Base utility for these calls)

---

# Page: Episode Management

# Episode Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drizzle/0011_add_episode_description_keywords.sql
- [src/app/[locale]/project/[id]/episodes/page.tsx](src/app/[locale]/project/[id]/episodes/page.tsx)
- [src/app/[locale]/project/[id]/preview/page.tsx](src/app/[locale]/project/[id]/preview/page.tsx)
- [src/app/[locale]/project/[id]/script/page.tsx](src/app/[locale]/project/[id]/script/page.tsx)
- [src/app/[locale]/project/[id]/storyboard/page.tsx](src/app/[locale]/project/[id]/storyboard/page.tsx)
- [src/app/api/projects/[id]/episodes/[episodeId]/route.ts](src/app/api/projects/[id]/episodes/[episodeId]/route.ts)
- [src/app/api/projects/[id]/episodes/reorder/route.ts](src/app/api/projects/[id]/episodes/reorder/route.ts)
- [src/app/api/projects/[id]/episodes/route.ts](src/app/api/projects/[id]/episodes/route.ts)
- src/components/editor/episode-card.tsx
- src/components/editor/episode-dialog.tsx
- src/stores/episode-store.ts

</details>



The Episode Management system provides the organizational structure for projects in AI Comic Builder. It allows users to divide a project into multiple logical segments (episodes), each maintaining its own script, characters, storyboard, and final video output.

## Overview

Episodes serve as the primary container for the generation pipeline. A project begins with one or more episodes, which are managed through a centralized dashboard. The system supports full CRUD operations, drag-and-drop reordering, and a video merging feature to combine multiple completed episodes into a single feature-length video.

### Legacy Route Redirects
To maintain backward compatibility and simplify the user journey, several legacy routes now redirect automatically to the Episodes page:
*   `storyboard/page.tsx` → `episodes` [src/app/[locale]/project/[id]/storyboard/page.tsx:1-10]()
*   `preview/page.tsx` → `episodes` [src/app/[locale]/project/[id]/preview/page.tsx:1-10]()
*   `script/page.tsx` → `episodes` [src/app/[locale]/project/[id]/script/page.tsx:1-10]()

---

## Data Flow & Architecture

The following diagram illustrates the interaction between the frontend components, the Zustand store, and the backend API routes.

### Episode Management Logic Flow
```mermaid
graph TD
    subgraph "Frontend (UI Space)"
        EP["EpisodesPage"]
        EC["EpisodeCard"]
        ED["EpisodeDialog"]
    end

    subgraph "State Management"
        Store["useEpisodeStore"]
    end

    subgraph "Backend (API Space)"
        GET_EP["GET /api/projects/[id]/episodes"]
        POST_EP["POST /api/projects/[id]/episodes"]
        PATCH_EP["PATCH /api/projects/[id]/episodes/[epId]"]
        PUT_REORDER["PUT /api/projects/[id]/episodes/reorder"]
    end

    EP -- "calls" --> Store
    Store -- "fetchEpisodes" --> GET_EP
    Store -- "createEpisode" --> POST_EP
    Store -- "updateEpisode" --> PATCH_EP
    Store -- "reorderEpisodes" --> PUT_REORDER
    
    EC -- "triggers edit" --> ED
    ED -- "submits data" --> EP
```
**Sources:** [src/stores/episode-store.ts:21-33](), [src/app/[locale]/project/[id]/episodes/page.tsx:24-31]()

---

## Frontend Components

### EpisodesPage
The main view for managing episodes within a project. It handles the layout of the episode grid, selection mode for merging videos, and orchestrates calls to the `useEpisodeStore`.
*   **Selection Mode:** Allows users to select multiple episodes with completed videos for merging [src/app/[locale]/project/[id]/episodes/page.tsx:79-91]().
*   **Merging:** Dispatches requests to `/api/projects/[projectId]/merge-episodes` [src/app/[locale]/project/[id]/episodes/page.tsx:93-119]().

### EpisodeCard
A visual representation of an episode. It features:
*   **Preview Carousel:** If no final video exists, it cycles through shot frames or character reference images [src/components/editor/episode-card.tsx:96-139]().
*   **Video Preview:** If a `finalVideoUrl` is present, it renders a video element with a play overlay [src/components/editor/episode-card.tsx:141-167]().
*   **Status Badges:** Displays "Draft" or "Processing" states based on the episode's status field [src/components/editor/episode-card.tsx:127-137]().

### EpisodeDialog
A modal component used for both creating and editing episodes. It captures the `title`, `description`, and `keywords` [src/components/editor/episode-dialog.tsx:73-116]().

**Sources:** [src/app/[locale]/project/[id]/episodes/page.tsx:15-40](), [src/components/editor/episode-card.tsx:23-44](), [src/components/editor/episode-dialog.tsx:24-30]()

---

## State Management: useEpisodeStore

The `useEpisodeStore` (Zustand) manages the local state of episodes and synchronizes with the database.

| Function | Description | Implementation Detail |
| :--- | :--- | :--- |
| `fetchEpisodes` | Loads all episodes for a project. | Performs a `GET` and updates the `episodes` array [src/stores/episode-store.ts:39-44](). |
| `createEpisode` | Adds a new episode. | `POST` to API; appends result to local state [src/stores/episode-store.ts:46-55](). |
| `updateEpisode` | Updates episode metadata. | `PATCH` to API; maps over local state to update the specific ID [src/stores/episode-store.ts:66-81](). |
| `deleteEpisode` | Removes an episode. | `DELETE` to API; filters out the ID from local state [src/stores/episode-store.ts:57-64](). |
| `reorderEpisodes` | Updates sequence numbers. | `PUT` to API; updates local `sequence` and re-sorts [src/stores/episode-store.ts:83-98](). |

**Sources:** [src/stores/episode-store.ts:35-99]()

---

## API Routes

### Episode Retrieval and Enrichment
`GET /api/projects/[id]/episodes`
This route fetches all episodes for a project and "enriches" them with preview images for the UI cards:
1.  Attempts to collect frame images from `shot_assets` [src/app/api/projects/[id]/episodes/route.ts:40-58]().
2.  If no frames exist, it falls back to character reference images linked to the episode [src/app/api/projects/[id]/episodes/route.ts:65-84]().

### Episode Creation
`POST /api/projects/[id]/episodes`
Calculates the next `sequence` number by finding the current `max(sequence)` and increments it by 1 [src/app/api/projects/[id]/episodes/route.ts:106-111]().

### Episode Reordering
`PUT /api/projects/[id]/episodes/reorder`
Accepts an array of `orderedIds` and performs a bulk update of `sequence` numbers in the database [src/app/api/projects/[id]/episodes/reorder/route.ts:38-47]().

### Individual Episode Operations
`GET / PATCH / DELETE /api/projects/[id]/episodes/[episodeId]`
*   **GET:** Returns detailed episode data, including all linked shots, dialogues, and storyboard versions [src/app/api/projects/[id]/episodes/[episodeId]/route.ts:38-174]().
*   **PATCH:** Updates episode fields. Notably, if the `script` is updated, it calls `markDownstreamStale` to invalidate dependent assets (storyboards, frames) [src/app/api/projects/[id]/episodes/[episodeId]/route.ts:223-225]().

### System Entity Mapping
```mermaid
classDiagram
    class episodes_Table {
        String id
        String projectId
        String title
        String description
        String keywords
        Int sequence
        String status
    }
    class useEpisodeStore {
        episodes: Episode[]
        fetchEpisodes(projectId)
        reorderEpisodes(orderedIds)
    }
    class EpisodeRoute {
        GET(request, params)
        POST(request, params)
    }
    class EpisodeDetailRoute {
        GET(request, params)
        PATCH(request, params)
        DELETE(request, params)
    }

    useEpisodeStore ..> EpisodeRoute : "fetches/creates"
    useEpisodeStore ..> EpisodeDetailRoute : "updates/deletes"
    EpisodeRoute --> episodes_Table : "queries/inserts"
    EpisodeDetailRoute --> episodes_Table : "updates/deletes"
```
**Sources:** [src/lib/db/schema.ts](), [src/stores/episode-store.ts:35-99](), [src/app/api/projects/[id]/episodes/route.ts:16-126](), [src/app/api/projects/[id]/episodes/[episodeId]/route.ts:38-227]()

---

# Page: Storyboard Editor

# Storyboard Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx](src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx)
- [src/app/api/projects/[id]/continuity-check/route.ts](src/app/api/projects/[id]/continuity-check/route.ts)
- [src/app/api/projects/[id]/download/route.ts](src/app/api/projects/[id]/download/route.ts)
- [src/app/api/projects/[id]/generate/route.ts](src/app/api/projects/[id]/generate/route.ts)
- [src/app/api/projects/[id]/shots/[shotId]/route.ts](src/app/api/projects/[id]/shots/[shotId]/route.ts)
- src/components/editor/ai-optimize-button.tsx
- src/components/editor/character-relations.tsx
- src/components/editor/characters-inline-panel.tsx
- src/components/editor/generation-mode-tab.tsx
- src/components/editor/shot-card.tsx
- src/components/editor/shot-drawer.tsx
- src/components/editor/shot-kanban.tsx
- src/components/editor/version-compare.tsx
- src/lib/pipeline/frame-generate.ts
- src/lib/ref-image-utils.ts

</details>



The **Storyboard Editor** is the central workspace for visual production within an episode. It provides a multi-view interface for managing shots, generating keyframes and videos, and maintaining visual consistency across the production pipeline.

## Overview

The editor is implemented primarily in `EpisodeStoryboardPage` [src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx:51-51](), which orchestrates state from `useProjectStore` and `useEpisodeStore`. It supports two primary visual workflows:
1.  **Keyframe Mode**: Focuses on generating a First Frame and Last Frame pair for each shot to guide video generation.
2.  **Reference Mode**: Focuses on generating a single Scene Reference Frame, which acts as a visual anchor for video generation models.

### Data Flow & Interaction
The editor interacts with the backend through two main channels:
-   **Synchronous Metadata Updates**: Directly patching shot fields (e.g., `prompt`, `duration`) via `PATCH /api/projects/[id]/shots/[shotId]` [src/app/api/projects/[id]/shots/[shotId]/route.ts:20-20]().
-   **Asynchronous Generation**: Dispatching tasks to the pipeline via `POST /api/projects/[id]/generate` [src/app/api/projects/[id]/generate/route.ts:1-1](), which triggers the `Task Queue System`.

## UI Components

### ShotCard & ShotDrawer
The `ShotCard` [src/components/editor/shot-card.tsx:173-173]() is the primary unit of the storyboard. It displays the shot's visual assets, metadata, and generation status.
-   **StepRow**: A progressive disclosure component [src/components/editor/shot-card.tsx:119-119]() that tracks the generation lifecycle (Frame -> Prompt -> Video).
-   **ShotDrawer**: A full-height side panel [src/components/editor/shot-drawer.tsx:49-49]() for detailed editing of a single shot, allowing for precise control over `motionScript`, `cameraDirection`, and `videoPrompt`.

### ShotKanban
The `ShotKanban` [src/components/editor/shot-kanban.tsx:58-58]() provides a status-based view of the episode. Shots are classified into four columns:
-   **Needs Frames**: Shots missing their initial visual anchors.
-   **Needs Prompt**: Shots with frames but missing a refined `videoPrompt`.
-   **Needs Video**: Shots ready for video generation.
-   **Done**: Completed shots.

### CharactersInlinePanel
The `CharactersInlinePanel` [src/components/editor/characters-inline-panel.tsx:27-27]() manages character visual consistency. It allows users to:
-   Monitor which characters have reference images [src/components/editor/characters-inline-panel.tsx:46-46]().
-   Trigger character turnaround generation (`single_character_image`) [src/components/editor/characters-inline-panel.tsx:89-89]().
-   Switch between character models using an `InlineModelPicker`.

### VersionCompare
The `VersionCompare` component [src/components/editor/version-compare.tsx]() allows users to compare different `storyboard_versions`. It visualizes differences in prompts and assets between the current working version and historical snapshots.

## Batch Generation Lifecycle

The Storyboard Editor implements a robust batch generation system to process multiple shots simultaneously.

### 1. Target Identification
The system identifies "stale" or "missing" assets based on the current `generationMode` [src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx:142-142](). For example, in `keyframe` mode, it looks for shots missing a `first_frame` or `last_frame` pair [src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx:141-141]().

### 2. Dispatch
Actions are dispatched via the `generate` orchestrator.
-   **Frames**: `shot_keyframe_assets_generate` or `single_frame_generate`.
-   **Video Prompts**: `batch_video_prompts`.
-   **Videos**: `batch_video_generate`.

### 3. Progress Tracking & Retry
The frontend tracks progress using `batchProgress` state [src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx:72-76](). If tasks fail, the IDs are stored in `lastFailedShots` [src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx:77-77](), enabling a "Retry Failed" action.

### Batch Generation Logic
| Action | Target | Logic |
| :--- | :--- | :--- |
| **Batch Frames** | Shots missing frames | Iterates through `project.shots` and identifies those without `hasKeyframePair`. |
| **Batch Prompts** | Shots with frames | Calls `single_video_prompt` for shots where frames exist but `videoPrompt` is empty. |
| **Batch Videos** | Shots with prompts | Dispatches `single_video_generate` for shots ready for rendering. |

Sources: `[src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx:550-750]()`, `[src/app/api/projects/[id]/generate/route.ts:34-35]()`

## Implementation Diagrams

### Component Hierarchy and Data Flow
This diagram maps the UI components to the state stores and API routes they interact with.

```mermaid
graph TD
    subgraph "UI Layer (React Components)"
        EP["EpisodeStoryboardPage"]
        SK["ShotKanban"]
        SC["ShotCard"]
        SD["ShotDrawer"]
        CIP["CharactersInlinePanel"]
    end

    subgraph "State Management (Zustand)"
        UPS["useProjectStore"]
        UES["useEpisodeStore"]
        UMS["useModelStore"]
    end

    subgraph "API Layer (Next.js Routes)"
        GEN["/api/projects/[id]/generate"]
        SHT["/api/projects/[id]/shots/[shotId]"]
        AST["/api/projects/[id]/shots/[shotId]/assets"]
    end

    EP --> UPS
    EP --> UES
    SK --> SC
    SC --> SD
    SD --> SHT
    CIP --> GEN
    SC --> AST
    EP --> GEN
```
Sources: `[src/app/[locale]/project/[id]/episodes/[episodeId]/storyboard/page.tsx:51-111]()`, `[src/components/editor/shot-card.tsx:173-212]()`, `[src/stores/project-store.ts:1-20]()`

### Shot Asset Versioning and Patching
This diagram illustrates how a shot update propagates from the UI to the `shot_assets` table.

```mermaid
sequenceDiagram
    participant UI as ShotCard / ShotDrawer
    participant API as PATCH /api/projects/.../shots/[id]
    participant DB as SQLite (shots table)
    participant ASSET as shot-asset-utils

    UI->>API: Send metadata (prompt, duration)
    API->>DB: Update shots row
    Note over UI, ASSET: For Image/Video Updates
    UI->>ASSET: insertAssetVersion()
    ASSET->>DB: Insert new row into shot_assets
    ASSET->>DB: Set is_active = 1 for new row
    ASSET->>DB: Set is_active = 0 for old rows
```
Sources: `[src/app/api/projects/[id]/shots/[shotId]/route.ts:16-84]()`, `[src/lib/shot-asset-utils.ts:58-60]()`, `[src/components/editor/shot-card.tsx:65-93]()`

## API Specification

### Shot Metadata (PATCH)
Updates non-asset fields of a shot.
- **Route**: `PATCH /api/projects/[id]/shots/[shotId]` [src/app/api/projects/[id]/shots/[shotId]/route.ts:20-20]()
- **Payload**: Partial of `Shot` schema (e.g., `prompt`, `motionScript`, `cameraDirection`) [src/app/api/projects/[id]/shots/[shotId]/route.ts:32-48]().
- **Validation**: Ensures project ownership via `assertProjectOwnership` [src/app/api/projects/[id]/shots/[shotId]/route.ts:25-27]().

### Shot Deletion (DELETE)
Removes a shot and its associated dialogues.
- **Route**: `DELETE /api/projects/[id]/shots/[shotId]` [src/app/api/projects/[id]/shots/[shotId]/route.ts:86-86]()
- **Cascade**: Deletes from `shots` table [src/app/api/projects/[id]/shots/[shotId]/route.ts:97-97](). Note: Dialogue cleanup is handled by DB foreign key constraints.

### Continuity Check
Analyzes the visual flow between shots.
- **Route**: `POST /api/projects/[id]/continuity-check`
- **Logic**: Compares `last_frame` of shot $N$ with `first_frame` of shot $N+1$ using vision models to detect jump cuts or character drift.

Sources: `[src/app/api/projects/[id]/shots/[shotId]/route.ts:1-100]()`, `[src/lib/pipeline/frame-generate.ts:158-161]()`

---

# Page: Settings & Model Configuration

# Settings & Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/wechat-v0.2.4-ucloud-seedance.md
- images/demo/ucloud-sd2-logs.png
- images/demo/ucloud-seedance2.png
- images/demo/wan.png
- [src/app/[locale]/(dashboard)/layout.tsx](src/app/[locale]/(dashboard)/layout.tsx)
- [src/app/[locale]/settings/page.tsx](src/app/[locale]/settings/page.tsx)
- src/app/api/models/list/route.ts
- src/components/settings/agent-section.tsx
- src/components/settings/default-model-picker.tsx
- src/components/settings/provider-card.tsx
- src/components/settings/provider-form.tsx
- src/components/settings/provider-section.tsx
- src/hooks/use-model-guard.ts
- src/lib/ai/model-limits.ts
- src/lib/ai/provider-factory.ts
- src/stores/model-store.ts

</details>



The Settings page and its underlying model configuration system provide the interface for managing AI providers, API credentials, and model selections. This system abstracts multiple AI protocols (OpenAI, Gemini, Kling, etc.) into a unified configuration used across the text, image, and video generation pipelines.

## Overview of the Model System

The configuration is managed via a centralized Zustand store (`useModelStore`) which persists to `localStorage`. The system distinguishes between **Providers** (the API endpoints and credentials) and **Models** (the specific versions or engines available under those providers).

### Core Entities

| Entity | Description | Code Reference |
|:---|:---|:---|
| **Provider** | A configuration object containing name, protocol, capability (text/image/video), base URL, and API keys. | [src/stores/model-store.ts:14-23]() |
| **Capability** | Defines the functional role: `text`, `image`, or `video`. | [src/stores/model-store.ts:6-6]() |
| **Protocol** | The API communication standard: `openai`, `gemini`, `seedance`, `ucloud-seedance`, `kling`, `wan`, or `dashscope`. | [src/stores/model-store.ts:5-5]() |
| **Model** | A specific model ID (e.g., `gpt-4o`) associated with a provider. | [src/stores/model-store.ts:8-12]() |

Sources: [src/stores/model-store.ts:5-23]()

## Component Architecture

The settings interface is organized into functional sections for global defaults, agent management, and capability-specific provider lists.

### Component Hierarchy
- **SettingsPage**: Main container for the settings route. [src/app/[locale]/settings/page.tsx:12-97]()
    - **DefaultModelPicker**: Selects the active model for each capability.
    - **AgentSection**: Manages external workflow agents (Bailian, Coze). [src/components/settings/agent-section.tsx:48-151]()
    - **ProviderSection**: A categorized list of providers for a specific capability.
        - **ProviderCard**: Collapsible card for a single provider.
            - **ProviderForm**: The editing interface for provider credentials and model fetching. [src/components/settings/provider-form.tsx:55-212]()

### Model Configuration Flow

The following diagram illustrates how user input in the `ProviderForm` travels through the store to be used by the generation pipelines.

```mermaid
graph TD
    subgraph "Frontend UI (Settings)"
        A["ProviderForm"] -- "updateProvider()" --> B["useModelStore"]
        A -- "POST /api/models/list" --> C["Model API"]
        C -- "Returns IDs" --> A
    end

    subgraph "State Management"
        B -- "persist" --> D[("localStorage (model-store)")]
        B -- "getModelConfig()" --> E["ModelConfig Object"]
    end

    subgraph "Generation Pipeline"
        F["Generation Handler (e.g., handleVideoGenerate)"] -- "useModelGuard(capability)" --> G{"Is Configured?"}
        G -- "Yes" --> H["resolveVideoProvider(config)"]
        H -- "createVideoProvider()" --> I["Provider Instance (e.g., KlingVideoProvider)"]
    end

    E -.-> F
```
Sources: [src/components/settings/provider-form.tsx:68-97](), [src/stores/model-store.ts:144-163](), [src/hooks/use-model-guard.ts:22-50](), [src/lib/ai/provider-factory.ts:106-125]()

## Provider Configuration (`ProviderForm`)

The `ProviderForm` component handles the specifics of different API protocols. It includes logic for default base URLs and specialized fields like Kling's Access Key/Secret Key pair.

### Protocol Defaults
The system provides default URLs for common providers to simplify setup:
- **OpenAI**: `https://api.openai.com`
- **Gemini**: `https://generativelanguage.googleapis.com`
- **Kling**: `https://api.klingai.com`
- **Wan/DashScope**: `https://dashscope.aliyuncs.com/api/v1`

Sources: [src/components/settings/provider-form.tsx:16-24]()

### Model Discovery
Models are discovered via the `/api/models/list` endpoint. This route acts as a proxy to:
1.  **OpenAI-compatible `/v1/models`**: Standard discovery for OpenAI and DashScope. [src/app/api/models/list/route.ts:14-41]()
2.  **Gemini `/v1beta/models`**: Specialized discovery for Google models. [src/app/api/models/list/route.ts:43-63]()
3.  **Static Lists**: For providers like Kling, Wan, and UCloud-Seedance that do not offer a public discovery API, the system uses hardcoded model lists. [src/app/api/models/list/route.ts:69-120]()

## Model Guards and Limits

### `useModelGuard`
Before any generation task begins, the `useModelGuard` hook is called. It checks the `useModelStore` to ensure a default model is selected for the required capability. If not, it interrupts the flow with a `sonner` toast notification and a redirect link to the settings page.

Sources: [src/hooks/use-model-guard.ts:22-50]()

### `getModelMaxDuration`
For video generation, the system must respect model-specific duration limits. The `getModelMaxDuration` utility determines the maximum allowed seconds based on the `modelId`.

| Model Pattern | Max Duration |
|:---|:---|
| `kling-v3` | 15s |
| `wan2.7`, `wan2.6` | 15s |
| `seedance` | 12s |
| `kling-v1`, `kling-v2` | 10s |
| `veo` | 8s |
| Default | 12s |

Sources: [src/lib/ai/model-limits.ts:1-35]()

## External Agent Management

The `AgentSection` allows users to configure external workflow agents from platforms like **Bailian** (Alibaba) or **Coze** (ByteDance). These agents are categorized by their pipeline role (e.g., `script_parse`, `shot_split`).

### Agent Entity Structure
Agents are stored in the backend database (managed via `/api/agents` endpoints) rather than the frontend Zustand store.
- **platform**: `bailian` or `coze`.
- **category**: The pipeline task this agent is designed to handle.
- **appId / apiKey**: Platform-specific credentials.

Sources: [src/components/settings/agent-section.tsx:11-37](), [src/components/settings/agent-section.tsx:91-116]()

## Implementation Details: `useModelStore`

The store uses a custom migration and merge strategy to handle schema changes (e.g., moving from `capabilities` array to a single `capability` string).

```typescript
// Migration logic for version 2
migrate: (persistedState, fromVersion) => {
  if (fromVersion < 2) {
    const state = persistedState as Record<string, unknown>;
    const providers = (state.providers as Array<Record<string, unknown>>) ?? [];
    return {
      ...state,
      providers: providers.map((p) => {
        const caps = (p.capabilities as string[]) ?? [];
        return { ...p, capability: caps[0] ?? "text" };
      }),
    };
  }
  return persistedState;
}
```
Sources: [src/stores/model-store.ts:168-195]()

### Factory Resolution
At runtime, the `resolveAIProvider`, `resolveImageProvider`, and `resolveVideoProvider` functions in `provider-factory.ts` take the configuration from the store and instantiate the appropriate provider class (e.g., `KlingVideoProvider`).

Sources: [src/lib/ai/provider-factory.ts:106-125]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/lib/api-fetch.ts
- src/lib/assert-project-ownership.ts

</details>



The AI Comic Builder provides a comprehensive REST API surface under the `/api/` prefix. The API is designed to handle long-running generative tasks through an asynchronous task queue, while providing synchronous CRUD operations for project metadata, characters, and shots.

All client-side requests are routed through a standardized `apiFetch` utility [src/lib/api-fetch.ts:10-24](), which automatically injects user identification headers for multi-tenant isolation. Server-side route handlers enforce data ownership by validating the `x-user-id` against the database [src/lib/assert-project-ownership.ts:10-21]().

## API Domain Architecture

The API is logically divided into three primary domains, each managing a specific set of resources and pipeline actions.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual requirements of the user with the specific API route handlers and database entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Create a new story'"]
        B["'Add a character'"]
        C["'Generate the script'"]
        D["'Tweak the prompt'"]
    end

    subgraph "Code Entity Space"
        A --> R1["POST /api/projects"]
        R1 --> E1[("projects table")]
        
        B --> R2["POST /api/projects/:id/characters"]
        R2 --> E2[("characters table")]
        
        C --> R3["POST /api/projects/:id/generate"]
        R3 --> E3["Task Queue / Pipeline Handlers"]
        
        D --> R4["PUT /api/prompt-templates/:key"]
        R4 --> E4[("prompt_templates table")]
    end

    style E1 stroke-dasharray: 5 5
    style E2 stroke-dasharray: 5 5
    style E3 stroke-dasharray: 5 5
    style E4 stroke-dasharray: 5 5
```
Sources: [src/lib/api-fetch.ts:1-24](), [src/lib/assert-project-ownership.ts:1-21]()

---

## 7.1 Projects & Episodes API
This domain handles the high-level structural components of a comic. It includes the orchestration of the generation pipeline, where complex tasks (like script parsing or video assembly) are dispatched to the task worker.

*   **Core Resources**: `projects`, `episodes`.
*   **Key Operations**: 
    *   CRUD for projects and episodes.
    *   **Orchestration**: The `generate` route serves as the entry point for all AI-driven pipeline actions (e.g., `script-parse`, `shot-split`, `video-generate`).
    *   **Post-Processing**: Specialized routes for merging episodes into final videos and performing emotional analysis on scripts.

For details, see [Projects & Episodes API](#7.1).

## 7.2 Characters & Shots API
This domain manages the visual assets and scene-level data. It handles the transition from abstract script lines to concrete visual frames and video clips.

*   **Core Resources**: `characters`, `shots`, `shot_assets`.
*   **Key Operations**:
    *   Character visual definition, costume overrides, and relationship mapping.
    *   Shot management, including the upload of reference frames (first/last/scene).
    *   **Asset Versioning**: Managing multiple iterations of frames and videos through the `shot_assets` table.
    *   **Continuity**: Routes for checking visual consistency across shot sequences.

For details, see [Characters & Shots API](#7.2).

## 7.3 Prompt Templates & Agents API
This domain controls the "intelligence" of the system. It manages the modular prompt system and the integration with external LLM/Workflow agents (Bailian, Dify, Coze).

*   **Core Resources**: `prompt_templates`, `agents`, `agent_bindings`.
*   **Key Operations**:
    *   **Template Management**: CRUD for prompt slots, versioning, and applying presets.
    *   **Agent Integration**: Binding specific AI agents to project-level tasks.
    *   **Validation**: Testing prompt templates against the registry before deployment.

For details, see [Prompt Templates & Agents API](#7.3).

---

## Request Pattern & Security

### User Identification
The system uses a fingerprinting mechanism to identify users in a serverless-friendly way. The `apiFetch` wrapper ensures every request includes the `x-user-id` header.

```mermaid
sequenceDiagram
    participant Client as Browser (apiFetch)
    participant Server as Next.js API Route
    participant DB as SQLite (Drizzle)

    Client->>Server: Request + x-user-id Header
    Server->>Server: assertProjectOwnership()
    Server->>DB: SELECT FROM projects WHERE id=? AND userId=?
    DB-->>Server: Project Record / Null
    alt Authorized
        Server-->>Client: 200 OK + Data
    else Unauthorized
        Server-->>Client: 403 Forbidden / 404 Not Found
    end
```
Sources: [src/lib/api-fetch.ts:10-24](), [src/lib/assert-project-ownership.ts:10-21]()

### Error Handling
The API uses a standard `ApiError` class to propagate HTTP status codes and error messages from the backend to the frontend UI [src/lib/api-fetch.ts:3-8]().

| Status Code | Meaning |
| :--- | :--- |
| `200/201` | Success / Resource Created |
| `401/403` | Missing user ID or ownership violation |
| `404` | Resource not found in the user's scope |
| `500` | Internal pipeline or provider error |

Sources: [src/lib/api-fetch.ts:1-24](), [src/lib/assert-project-ownership.ts:1-21]()

---

# Page: Projects & Episodes API

# Projects & Episodes API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drizzle/meta/_journal.json
- [src/app/api/projects/[id]/continuity-check/route.ts](src/app/api/projects/[id]/continuity-check/route.ts)
- [src/app/api/projects/[id]/download/route.ts](src/app/api/projects/[id]/download/route.ts)
- [src/app/api/projects/[id]/emotion-analysis/route.ts](src/app/api/projects/[id]/emotion-analysis/route.ts)
- [src/app/api/projects/[id]/episodes/[episodeId]/route.ts](src/app/api/projects/[id]/episodes/[episodeId]/route.ts)
- [src/app/api/projects/[id]/episodes/reorder/route.ts](src/app/api/projects/[id]/episodes/reorder/route.ts)
- [src/app/api/projects/[id]/episodes/route.ts](src/app/api/projects/[id]/episodes/route.ts)
- [src/app/api/projects/[id]/generate/route.ts](src/app/api/projects/[id]/generate/route.ts)
- [src/app/api/projects/[id]/mood-board/[imageId]/route.ts](src/app/api/projects/[id]/mood-board/[imageId]/route.ts)
- [src/app/api/projects/[id]/mood-board/route.ts](src/app/api/projects/[id]/mood-board/route.ts)
- [src/app/api/projects/[id]/route.ts](src/app/api/projects/[id]/route.ts)
- src/components/editor/character-relations.tsx
- src/components/editor/emotion-curve.tsx
- src/components/editor/shot-card.tsx
- src/components/editor/version-compare.tsx
- src/lib/db/schema.ts
- src/lib/pipeline/frame-generate.ts
- src/lib/ref-image-utils.ts
- src/stores/project-store.ts

</details>



The Projects & Episodes API serves as the central management layer for the AI Comic Builder. It handles the lifecycle of high-level project entities, their division into episodes, and orchestrates the complex multi-stage generation pipeline through a unified generation endpoint.

## Project Management

Projects are the root containers for all assets, characters, and storyboard versions. The API supports standard CRUD operations and enrichment of project data with linked episodes and characters.

### Endpoints
*   **`GET /api/projects/[id]`**: Retrieves full project details, including all associated `episodes`, `characters`, and `storyboardVersions`. It enriches `shots` with their `dialogues` and active `shot_assets` [src/app/api/projects/[id]/route.ts:16-125]().
*   **`PATCH /api/projects/[id]`**: Updates project metadata (title, idea, script, etc.). Updating the `script` field automatically triggers `markDownstreamStale` to invalidate existing downstream storyboard assets [src/app/api/projects/[id]/route.ts:127-179]().
*   **`DELETE /api/projects/[id]`**: Deletes the project and all cascading relations (episodes, shots, characters) [src/app/api/projects/[id]/route.ts:181-195]().
*   **`GET /api/projects/[id]/download`**: Generates a ZIP archive containing character reference images, all shot assets (first/last frames, videos, reference images), and the final assembled video [src/app/api/projects/[id]/download/route.ts:10-120]().

### Project Data Flow
The following diagram illustrates how a project request is resolved and enriched with related entities.

**Project Resolution Logic**
```mermaid
graph TD
    subgraph "API Layer"
        GET["GET /api/projects/[id]"]
    end

    subgraph "Logic: resolveProject"
        Auth["getUserIdFromRequest"] --> Query["db.select projects"]
        Query --> Match{"Project Found?"}
    end

    subgraph "Enrichment Pipeline"
        Match -- "Yes" --> FetchEP["Fetch episodes (ASC sequence)"]
        FetchEP --> FetchChars["Fetch characters"]
        FetchChars --> FetchVers["Fetch storyboardVersions"]
        FetchVers --> FetchShots["Fetch shots for resolvedVersionId"]
        FetchShots --> LoadAssets["loadShotLegacyViewsBatch (ShotAssets)"]
        LoadAssets --> Enriched["Final JSON Response"]
    end

    Match -- "No" --> R404["404 Not Found"]
```
Sources: [src/app/api/projects/[id]/route.ts:8-125](), [src/lib/shot-asset-utils.ts:55-60]()

## Episode Management

Episodes allow for modularizing long scripts. Each episode maintains its own `script`, `outline`, and `status`, but shares the project's character pool.

### Endpoints
*   **`GET /api/projects/[id]/episodes`**: Lists all episodes. Enriches the response with `previewImages` derived from either generated shot frames or linked character reference images [src/app/api/projects/[id]/episodes/route.ts:16-89]().
*   **`POST /api/projects/[id]/episodes`**: Creates a new episode, automatically calculating the next `sequence` number [src/app/api/projects/[id]/episodes/route.ts:91-126]().
*   **`GET /api/projects/[id]/episodes/[episodeId]`**: Similar to the project GET, but scoped to a single episode's shots and assets [src/app/api/projects/[id]/episodes/[episodeId]/route.ts:38-174]().
*   **`POST /api/projects/[id]/episodes/reorder`**: Updates the `sequence` field for multiple episodes to support drag-and-drop UI.

Sources: [src/app/api/projects/[id]/episodes/route.ts:1-127](), [src/app/api/projects/[id]/episodes/[episodeId]/route.ts:1-174]()

## The Generation Orchestrator

The endpoint `POST /api/projects/[id]/generate` is the primary entry point for all AI-driven tasks. It acts as a router that either performs immediate LLM operations (streaming/non-streaming) or enqueues long-running tasks into the `task_queue`.

### Action Types
The `action` field in the request body determines the pipeline stage:

| Action | Mode | Description |
| :--- | :--- | :--- |
| `script_outline` | Streaming | Generates a high-level plot outline using `streamText` [src/app/api/projects/[id]/generate/route.ts:250](). |
| `script_generate` | Streaming | Generates the full script based on the outline [src/app/api/projects/[id]/generate/route.ts:292](). |
| `script_parse` | Async | Enqueues a `script-parse` task to convert raw text into structured episodes/scenes [src/app/api/projects/[id]/generate/route.ts:344](). |
| `character_extract` | Async | Enqueues `character-extract` to identify names and descriptions from the script [src/app/api/projects/[id]/generate/route.ts:384](). |
| `shot_split` | Async | Enqueues `shot-split` to divide an episode into specific visual shots [src/app/api/projects/[id]/generate/route.ts:511](). |
| `frame_generate` | Async | Enqueues `frame-generate` for keyframe or reference image production [src/app/api/projects/[id]/generate/route.ts:743](). |
| `video_generate` | Async | Enqueues `video-generate` for I2V or T2V generation [src/app/api/projects/[id]/generate/route.ts:1010](). |

### Generation Logic & Agent Integration
The orchestrator uses `findBoundAgent` to check if a project has a specific external agent (e.g., Coze, Dify) bound to a task category [src/app/api/projects/[id]/generate/route.ts:153-166](). If an agent is found, `callAndValidateAgent` is used; otherwise, the system falls back to the internal `AIProvider` [src/app/api/projects/[id]/generate/route.ts:10-29]().

**Code Entity Mapping: Generation Orchestration**
```mermaid
graph LR
    subgraph "Frontend: useProjectStore"
        UI["ShotCard / Storyboard UI"]
    end

    subgraph "API Route: /api/projects/[id]/generate"
        Router["POST handler"]
        Resolver["resolvePrompt / resolveSlotContents"]
        AgentCheck["findBoundAgent"]
    end

    subgraph "Task Execution Space"
        TQ["task_queue (SQLite)"]
        H_Frame["handleFrameGenerate"]
        H_Video["handleVideoGenerate"]
    end

    UI -- "Action: frame_generate" --> Router
    Router -- "Category: frame_generate_first" --> AgentCheck
    Router -- "Payload: shotId, modelConfig" --> TQ
    TQ -- "Worker Poll" --> H_Frame
    H_Frame -- "Calls" --> Resolver
```
Sources: [src/app/api/projects/[id]/generate/route.ts:153-170](), [src/lib/task-queue.ts:1-50](), [src/lib/pipeline/frame-generate.ts:14-185]()

## Specialized Routes

### Emotion Analysis
*   **`POST /api/projects/[id]/emotion-analysis`**: Analyzes the script of an episode to produce a sequence of emotional states (joy, sadness, tension, etc.) for each shot. This data is used by the `EmotionCurve` component to visualize narrative pacing.

### Mood Board
*   **`GET /api/projects/[id]/mood-board`**: Returns a collection of reference images and style inspirations.
*   **`POST /api/projects/[id]/mood-board`**: Allows users to upload or generate style reference images that are applied globally to the project's visual style.

### Merge Episodes
*   **`POST /api/merge-episodes`**: A utility route that uses `fluent-ffmpeg` to concatenate the `finalVideoUrl` of multiple episodes into a single feature-length video, applying cross-fades and global BGM if specified.

Sources: [src/app/api/projects/[id]/emotion-analysis/route.ts:1-50](), [src/app/api/projects/[id]/mood-board/route.ts:1-40](), [src/lib/video/ffmpeg.ts:52-100]()

---

# Page: Characters & Shots API

# Characters & Shots API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drizzle/0004_add_last_frame_url.sql
- [src/app/api/projects/[id]/characters/[characterId]/upload/route.ts](src/app/api/projects/[id]/characters/[characterId]/upload/route.ts)
- [src/app/api/projects/[id]/characters/route.ts](src/app/api/projects/[id]/characters/route.ts)
- [src/app/api/projects/[id]/shots/[shotId]/assets/route.ts](src/app/api/projects/[id]/shots/[shotId]/assets/route.ts)
- [src/app/api/projects/[id]/shots/[shotId]/upload/route.ts](src/app/api/projects/[id]/shots/[shotId]/upload/route.ts)
- [src/app/api/projects/[id]/shots/route.ts](src/app/api/projects/[id]/shots/route.ts)
- src/lib/ai/prompts/scene-frame-generate.ts
- src/lib/ai/providers/kling-video.ts
- src/lib/ai/providers/seedance.ts
- src/lib/ai/providers/veo.ts
- src/lib/ai/types.ts

</details>



This page documents the API endpoints and implementation details for managing characters and shots within the AI Comic Builder. These resources form the core of the storyboard, handling visual references, costume overrides, and the non-destructive versioning of frame assets.

## Character Management API

Characters are scoped to a project and maintain a history of reference images used for visual consistency across episodes.

### Character CRUD & Upload
Characters are managed via `/api/projects/[id]/characters`. The system supports standard CRUD operations and a specialized upload route for reference images.

*   **GET `/api/projects/[id]/characters`**: Returns all characters associated with a project [src/app/api/projects/[id]/characters/route.ts:7-20]().
*   **POST `/api/projects/[id]/characters/[characterId]/upload`**: Handles multi-part form data to upload a new reference image. 
    *   The file is saved to `UPLOAD_DIR/characters/` [src/app/api/projects/[id]/characters/[characterId]/upload/route.ts:37-41]().
    *   The system maintains a `referenceImageHistory` JSON array. If the character already had a reference image, it is moved into history before the new one is set as the primary `referenceImage` [src/app/api/projects/[id]/characters/[characterId]/upload/route.ts:44-59]().

### Data Flow: Character Reference Upload
The following diagram illustrates the transition from a user-uploaded file to the persistent storage and history tracking.

Title: Character Image Upload Pipeline
```mermaid
graph TD
    subgraph "Client Space"
        "User" -- "Upload File" --> "CharacterCard UI"
    end

    subgraph "Code Entity Space"
        "CharacterCard UI" -- "POST /api/.../upload" --> "CharacterUploadRoute"["Character Upload Route"]
        "CharacterUploadRoute" -- "fs.writeFileSync" --> "FileSystem"["uploads/characters/"]
        "CharacterUploadRoute" -- "JSON.parse/push" --> "HistoryManager"["History Logic"]
        "HistoryManager" -- "db.update(characters)" --> "SQLite"["SQLite DB (characters table)"]
    end
```
Sources: [src/app/api/projects/[id]/characters/[characterId]/upload/route.ts:12-61](), [src/lib/db/schema.ts:135-155]()

---

## Shots & Storyboard API

Shots represent individual beats in a script. The API manages the shot metadata and the complex `shot_assets` associated with them.

### Shot CRUD
*   **GET `/api/projects/[id]/shots`**: Retrieves all shots for a project, ordered by `sequence`. It performs an inner join with the `dialogues` and `characters` tables to provide a fully enriched shot object containing character dialogue lines [src/app/api/projects/[id]/shots/route.ts:7-41]().

### Shot Asset Synchronization
The `shot_assets` table uses a non-destructive versioning pattern. Instead of overwriting files, the system manages versions via the `isActive` and `assetVersion` fields.

*   **PUT `/api/projects/[id]/shots/[shotId]/assets`**: Synchronizes a list of assets for a specific `ShotAssetType` (e.g., `first_frame`, `reference`).
    *   **Sync Logic**: It groups incoming items by type. For each type, it deletes existing active rows not present in the new list, updates existing rows by ID, and inserts new rows for items without IDs [src/app/api/projects/[id]/shots/[shotId]/assets/route.ts:82-138]().
    *   **Field Mapping**: Handles `prompt`, `characters` (stored as JSON), `fileUrl`, and `status` [src/app/api/projects/[id]/shots/[shotId]/assets/route.ts:110-117]().

### Shot File Uploads
Specialized uploads for specific shot components (frames and reference images) are handled via `/api/projects/[id]/shots/[shotId]/upload`.

*   **POST**: Accepts a `field` parameter (`firstFrame`, `lastFrame`, `sceneRefFrame`, or `reference_image`) [src/app/api/projects/[id]/shots/[shotId]/upload/route.ts:12-13]().
*   **Behavior**:
    *   If `field` is `reference_image`, the file is saved and the path is returned without modifying the database [src/app/api/projects/[id]/shots/[shotId]/upload/route.ts:50-52]().
    *   For other fields, the `shots` table is updated directly to point to the new file path in `uploads/frames/` [src/app/api/projects/[id]/shots/[shotId]/upload/route.ts:54-60]().

---

## Video Provider Implementation

The Shots API interacts with various video providers to generate content based on frame assets.

### Provider Logic Comparison
Different providers handle frame inputs (Keyframe vs. Reference mode) with varying logic:

| Feature | KlingVideoProvider | VeoProvider | SeedanceProvider |
| :--- | :--- | :--- | :--- |
| **Keyframe Mode** | `image2video`: Uses `firstFrame` and `tail_image` [src/lib/ai/providers/kling-video.ts:102-123]() | `image-to-video`: Uses `image` and `lastFrame` (except Veo 3.0) [src/lib/ai/providers/veo.ts:84-96]() | `content`: Uses `first_frame` and `last_frame` roles [src/lib/ai/providers/seedance.ts:96-110]() |
| **Reference Mode** | `text2video`: Uses `reference_image` array [src/lib/ai/providers/kling-video.ts:139-159]() | `referenceImages`: (Veo 3.1) Supports up to 3 ref images [src/lib/ai/providers/veo.ts:115-127]() | `reference_image`: Supports up to 9 images (Seedance 2.0) [src/lib/ai/providers/seedance.ts:121-135]() |
| **Audio** | Not specified | Not specified | Supported in Seedance 2.0 [src/lib/ai/providers/seedance.ts:108]() |

### System Mapping: Generation Request
This diagram maps the natural language "Video Generation" request to the specific code entities that handle the parameters and execution.

Title: Video Generation Parameter Mapping
```mermaid
graph LR
    subgraph "Natural Language Request"
        "R1"["'Generate video from these two frames'"]
        "R2"["'Generate video using this character ref'"]
    end

    subgraph "Code Entity Space (src/lib/ai/types.ts)"
        "R1" --> "KeyframeVideoParams"["KeyframeVideoParams"]
        "R2" --> "ReferenceVideoParams"["ReferenceVideoParams"]
        
        "KeyframeVideoParams" --> "VideoGenerateParams"["VideoGenerateParams"]
        "ReferenceVideoParams" --> "VideoGenerateParams"
    end

    subgraph "Provider Execution"
        "VideoGenerateParams" -- "params.prompt" --> "P_Prompt"["LLM Prompt"]
        "VideoGenerateParams" -- "params.firstFrame" --> "P_Kling"["Kling: image2video"]
        "VideoGenerateParams" -- "params.initialImage" --> "P_Veo"["Veo: referenceImages"]
    end
```
Sources: [src/lib/ai/types.ts:24-44](), [src/lib/ai/providers/kling-video.ts:94-138](), [src/lib/ai/providers/veo.ts:53-67]()

---

## Prompt Construction for Shots

The system uses a registry to build prompts for frame generation. The `buildSceneFramePrompt` utility resolves slots and injects shot-specific metadata.

*   **Key Inputs**: `sceneDescription`, `charRefMapping`, `characterDescriptions`, and `motionScript` [src/lib/ai/prompts/scene-frame-generate.ts:3-12]().
*   **Registry Access**: It retrieves the `scene_frame_generate` definition and uses its `buildFullPrompt` method to assemble the final string sent to the Image AI provider [src/lib/ai/prompts/scene-frame-generate.ts:13-25]().

Sources:
- `src/app/api/projects/[id]/characters/route.ts`
- `src/app/api/projects/[id]/characters/[characterId]/upload/route.ts`
- `src/app/api/projects/[id]/shots/route.ts`
- `src/app/api/projects/[id]/shots/[shotId]/upload/route.ts`
- `src/app/api/projects/[id]/shots/[shotId]/assets/route.ts`
- `src/lib/ai/providers/kling-video.ts`
- `src/lib/ai/providers/veo.ts`
- `src/lib/ai/providers/seedance.ts`
- `src/lib/ai/types.ts`
- `src/lib/ai/prompts/scene-frame-generate.ts`
- `src/lib/db/schema.ts`

---

# Page: Prompt Templates & Agents API

# Prompt Templates & Agents API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/api/agents/[id]/route.ts](src/app/api/agents/[id]/route.ts)
- src/app/api/agents/route.ts
- [src/app/api/projects/[id]/agent-bindings/route.ts](src/app/api/projects/[id]/agent-bindings/route.ts)
- [src/app/api/projects/[id]/prompt-templates/[promptKey]/route.ts](src/app/api/projects/[id]/prompt-templates/[promptKey]/route.ts)
- [src/app/api/projects/[id]/prompt-templates/route.ts](src/app/api/projects/[id]/prompt-templates/route.ts)
- [src/app/api/prompt-presets/[presetId]/apply/route.ts](src/app/api/prompt-presets/[presetId]/apply/route.ts)
- [src/app/api/prompt-presets/[presetId]/route.ts](src/app/api/prompt-presets/[presetId]/route.ts)
- src/app/api/prompt-presets/route.ts
- [src/app/api/prompt-templates/[promptKey]/route.ts](src/app/api/prompt-templates/[promptKey]/route.ts)
- [src/app/api/prompt-templates/[promptKey]/versions/[vid]/restore/route.ts](src/app/api/prompt-templates/[promptKey]/versions/[vid]/restore/route.ts)
- [src/app/api/prompt-templates/[promptKey]/versions/route.ts](src/app/api/prompt-templates/[promptKey]/versions/route.ts)
- src/app/api/prompt-templates/preview/route.ts
- src/app/api/prompt-templates/registry/route.ts
- src/app/api/prompt-templates/route.ts
- src/app/api/prompt-templates/validate/route.ts
- src/lib/ai/prompts/presets.ts
- src/lib/api-fetch.ts

</details>



The Prompt Templates and Agents API provides a comprehensive system for managing the modular prompt architecture and external workflow integrations. It supports multi-level overrides (global and project-scoped), non-destructive versioning of templates, and project-specific bindings to external AI agents (Bailian, Dify, Coze).

## Prompt Templates API

The prompt system is built around `promptKey` identifiers (e.g., `script_outline`, `shot_split`). Templates can be managed in "slots" mode (editing specific segments) or "full" mode (overriding the entire prompt) [src/app/api/prompt-templates/[promptKey]/route.ts:16-19]().

### Template Management Flow

Templates follow a hierarchical resolution: Project-level overrides > Global user overrides > Code-defined defaults.

#### 1. Global & Project Overrides
*   **PUT `/api/prompt-templates/[promptKey]`**: Saves global overrides for a user [src/app/api/prompt-templates/[promptKey]/route.ts:9-138]().
*   **PUT `/api/projects/[id]/prompt-templates/[promptKey]`**: Saves project-specific overrides. It verifies project ownership via `userId` before proceeding [src/app/api/projects/[id]/prompt-templates/[promptKey]/route.ts:9-149]().

#### 2. Non-destructive Versioning
Whenever a template is updated, the system automatically archives the current content into the `prompt_versions` table before applying the new content [src/app/api/prompt-templates/[promptKey]/route.ts:48-52]().

*   **GET `/api/prompt-templates/[promptKey]/versions`**: Retrieves a descending-order list of all historical versions for a specific prompt key [src/app/api/prompt-templates/[promptKey]/versions/route.ts:8-68]().
*   **POST `/api/prompt-templates/[promptKey]/versions/[vid]/restore`**: Restores a specific version. This operation also creates a new version of the *current* state to allow for undos [src/app/api/prompt-templates/[promptKey]/versions/[vid]/restore/route.ts:9-59]().

### Prompt Entity Mapping
This diagram maps the logical prompt management concepts to the underlying database entities and API routes.

**Prompt Data Flow & Storage**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input (Slots/Full)"]
        B["Preset Configuration"]
    end

    subgraph "Code Entity Space (API & DB)"
        C["/api/prompt-templates/[promptKey] (PUT)"]
        D["prompt_templates Table"]
        E["prompt_versions Table"]
        F["prompt_presets Table"]
        G["BUILT_IN_PRESETS (Code Constant)"]
    end

    A --> C
    C --> D
    D -- "Pre-update Archive" --> E
    B --> F
    B --> G
    F -- "Apply" --> D
    G -- "Apply" --> D
```
**Sources:** [src/app/api/prompt-templates/[promptKey]/route.ts:9-80](), [src/app/api/prompt-presets/[presetId]/apply/route.ts:57-114](), [src/lib/db/schema.ts]()

---

## Prompt Presets API

Presets allow users to apply a collection of slot overrides in a single operation.

*   **GET `/api/prompt-presets`**: Returns a combined list of `BUILT_IN_PRESETS` and user-created presets from the `prompt_presets` table [src/app/api/prompt-presets/route.ts:10-22]().
*   **POST `/api/prompt-presets`**: Captures the current slot configuration and saves it as a reusable preset for the user [src/app/api/prompt-presets/route.ts:25-52]().
*   **POST `/api/prompt-presets/[presetId]/apply`**: Iterates through the slots defined in the preset and performs an upsert into `prompt_templates` for either the `global` or `project` scope [src/app/api/prompt-presets/[presetId]/apply/route.ts:10-117]().

**Sources:** [src/app/api/prompt-presets/route.ts:1-53](), [src/app/api/prompt-presets/[presetId]/apply/route.ts:1-118]()

---

## Agents API

The Agents API manages external workflow integrations. Agents are categorized by their function (e.g., `script_parse`, `character_extract`) to match the generation pipeline stages [src/app/api/agents/route.ts:32-35]().

### Agent CRUD
*   **GET `/api/agents`**: Lists all agents created by the authenticated user [src/app/api/agents/route.ts:8-15]().
*   **POST `/api/agents`**: Registers a new agent. Required fields include `name`, `category`, `appId`, and `apiKey` [src/app/api/agents/route.ts:17-54]().
*   **PATCH/DELETE `/api/agents/[id]`**: Updates or removes an agent configuration, ensuring the `userId` matches the owner [src/app/api/agents/[id]/route.ts:7-64]().

### Project Agent Bindings
Projects can "bind" specific agents to pipeline tasks. When a pipeline task runs, the system checks for a bound agent before falling back to the standard AI provider.

*   **GET `/api/projects/[id]/agent-bindings`**: Returns all bindings for a project, joining with the `agents` table to provide the agent name [src/app/api/projects/[id]/agent-bindings/route.ts:7-24]().
*   **PUT `/api/projects/[id]/agent-bindings`**: Creates or updates a binding for a specific category. If `agentId` is null, the binding is deleted, effectively reverting that task to the default provider [src/app/api/projects/[id]/agent-bindings/route.ts:26-78]().

**Agent-Binding Integration**
```mermaid
graph LR
    subgraph "Pipeline Execution"
        Task["Pipeline Task (e.g. shot_split)"]
    end

    subgraph "API & Logic"
        Binding["/api/projects/[id]/agent-bindings (GET)"]
        Router["Agent Router Logic"]
    end

    subgraph "Database Entities"
        DB_Agent["agents Table"]
        DB_Binding["agent_bindings Table"]
    end

    Task --> Router
    Router --> DB_Binding
    DB_Binding -- "Foreign Key: agentId" --> DB_Agent
    Router -- "If Bound" --> DB_Agent
    Router -- "If No Binding" --> Default["Default AI Provider"]
```
**Sources:** [src/app/api/projects/[id]/agent-bindings/route.ts:12-23](), [src/app/api/agents/route.ts:32-35]()

---

## Utility: apiFetch Wrapper

The `apiFetch` utility is the primary wrapper for all client-side API calls. It standardizes error handling and ensures the user's fingerprint is sent with every request.

### Key Features
*   **Fingerprinting**: Automatically retrieves the user ID via `getUserId()` and sets the `x-user-id` header [src/lib/api-fetch.ts:11-13]().
*   **Error Handling**: Throws a custom `ApiError` if the response is not `ok`, attempting to parse the JSON error message from the response body [src/lib/api-fetch.ts:15-22]().

| Feature | Implementation |
| :--- | :--- |
| **Function** | `apiFetch(url, options)` |
| **Header** | `x-user-id` (from fingerprinting) |
| **Exception** | `ApiError` (includes `status` and `message`) |

**Sources:** [src/lib/api-fetch.ts:1-25]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- messages/en.json
- messages/ja.json
- messages/ko.json
- messages/zh.json
- next.config.ts
- [src/app/[locale]/layout.tsx](src/app/[locale]/layout.tsx)
- src/components/editor/script-editor.tsx
- src/lib/pipeline/script-outline.ts
- src/proxy.ts

</details>



The AI Comic Builder utilizes a robust internationalization (i18n) framework to support multiple languages across the user interface and AI generation pipelines. The system is built on `next-intl`, providing localized routing, server-side message resolution, and client-side hooks.

## i18n System Architecture

The application implements a localized routing strategy where the locale is a required segment of the URL path (e.g., `/en/dashboard`, `/zh/project/123`).

### Core Integration

The integration involves several layers of the Next.js stack:
1.  **Middleware**: `src/proxy.ts` uses `next-intl/middleware` to handle locale detection and redirection [src/proxy.ts:7-10]().
2.  **Configuration**: `next.config.ts` is wrapped with `createNextIntlPlugin` to enable the i18n build-time features [next.config.ts:5-15]().
3.  **Layout**: The root `LocaleLayout` wraps the application in a `NextIntlClientProvider`, injecting the messages for the active locale [src/app/[locale]/layout.tsx:58-61]().

### Data Flow Diagram

The following diagram illustrates how a request is localized and how translations are served to the components.

**i18n Request & Message Resolution**
```mermaid
graph TD
    subgraph "Request Layer"
        A["HTTP Request"] --> B["proxy.ts (Middleware)"]
        B --> C["intlMiddleware(routing)"]
    end

    subgraph "Next.js App Router"
        C --> D["[locale] Layout"]
        D --> E["getMessages()"]
        E --> F["src/i18n/request.ts"]
    end

    subgraph "Message Files"
        F --> G["messages/en.json"]
        F --> H["messages/zh.json"]
        F --> I["messages/ja.json"]
        F --> J["messages/ko.json"]
    end

    subgraph "Component Layer"
        D --> K["NextIntlClientProvider"]
        K --> L["Client Components (useTranslations)"]
        D --> M["Server Components (getTranslations)"]
    end
```
**Sources:** [src/proxy.ts:7-10](), [src/app/[locale]/layout.tsx:33-65](), [next.config.ts:5-15]()

---

## Locale Resource Files

The system supports four primary languages. Each language is defined in a JSON file within the `/messages` directory.

| Locale | Language | File Path | Key Features |
| :--- | :--- | :--- | :--- |
| `en` | English | `messages/en.json` | Primary development language. |
| `zh` | Chinese (Simplified) | `messages/zh.json` | Native support for CJK characters in UI and subtitles. |
| `ja` | Japanese | `messages/ja.json` | Localized terminology for "Storyboards" and "Turnarounds". |
| `ko` | Korean | `messages/ko.json` | Full translation of project and character management. |

### Nested Key Schema

The message files follow a strictly nested schema to organize UI strings by domain:
*   `common`: Global actions (`save`, `delete`, `loading`) [messages/en.json:2-22]().
*   `dashboard`: Project listing and creation [messages/en.json:23-34]().
*   `project`: Script editor, workflow steps, and generation modes [messages/en.json:35-100]().
*   `character`: Character extraction, turnaround generation, and relations [messages/en.json:101-128]().
*   `shot`: Storyboard details, camera directions, and optimization [messages/en.json:130-189]().
*   `episode`: Episode management and video merging [messages/en.json:199-231]().

**Sources:** [messages/en.json:1-231](), [messages/zh.json:1-231](), [messages/ja.json:1-231](), [messages/ko.json:1-231]()

---

## Language Rules in AI Prompts

Beyond the UI, the system manages language in the AI generation pipeline. This ensures that even if the UI is in English, the AI can be instructed to generate content (like scripts or image prompts) in specific languages or formats.

### Prompt Resolution and i18n

The `resolvePrompt` utility is used in pipeline handlers (e.g., `handleScriptOutline`) to fetch the appropriate prompt template [src/lib/pipeline/script-outline.ts:20-23](). While the system prompts themselves are often stored in English or Chinese to maintain model performance, the `languageRules` within the `PROMPT_REGISTRY` slots allow for dynamic language constraints.

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        L1["User Locale: 'ja'"]
        L2["UI Label: 'Generate Script'"]
        L3["AI Instruction: 'Write in Japanese'"]
    end

    subgraph "Code Entity Space"
        L1 --> R1["routing.locales"]
        L2 --> R2["messages/ja.json: project.generateScript"]
        L3 --> R3["PROMPT_REGISTRY: script_generate"]
    end

    R1 --> S1["src/i18n/routing.ts"]
    R2 --> S2["useTranslations() Hook"]
    R3 --> S3["resolvePrompt() Function"]
```
**Sources:** [src/lib/pipeline/script-outline.ts:20-26](), [src/components/editor/script-editor.tsx:18-19](), [messages/ja.json:45]()

---

## Implementation Details

### Client-Side Usage
In React components, the `useTranslations` hook is used to access localized strings. For example, in the `ScriptEditor`, it is used for button labels and toast notifications [src/components/editor/script-editor.tsx:18-135]().

### Server-Side Usage
In API routes or Server Components, `getMessages` and `getTranslations` are used to retrieve locale-specific data [src/app/[locale]/layout.tsx:2-46]().

### Language-Specific Assets
During the video assembly stage, the system ensures that CJK (Chinese, Japanese, Korean) fonts are correctly mapped for burning subtitles into the final MP4 file, preventing "tofu" characters in the output.

---

## Adding a New Locale

To add support for a new language (e.g., French - `fr`):

1.  **Register Locale**: Add `fr` to the `locales` array in `src/i18n/routing.ts`.
2.  **Create Message File**: Create `messages/fr.json` by copying `messages/en.json` and translating the values.
3.  **Update Type Definitions**: If using TypeScript strict mode for locales, ensure the `locale` parameter in `LocaleLayout` includes the new string [src/app/[locale]/layout.tsx:42]().
4.  **Font Support**: If the language requires specific glyphs not covered by standard sans-serif fonts, update the Dockerfile or the FFmpeg assembly logic to include the necessary `.ttf` files.

**Sources:** [src/i18n/routing.ts:3](), [src/app/[locale]/layout.tsx:42](), [messages/en.json:1-20]()

---

# Page: Infrastructure & Deployment

# Infrastructure & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .env.example
- Dockerfile
- drizzle/0000_chemical_tyrannus.sql
- drizzle/meta/0000_snapshot.json
- next.config.ts
- [src/app/[locale]/layout.tsx](src/app/[locale]/layout.tsx)
- src/lib/ai/index.ts
- src/lib/ai/setup.ts
- src/lib/bootstrap.ts
- src/lib/db/index.ts
- src/lib/utils/upload-url.ts
- src/proxy.ts

</details>



This page documents the system architecture, deployment configuration, and persistence layers of the AI Comic Builder. It covers how the application is packaged, how it handles local storage for assets and data, and the runtime environment configuration.

## Deployment Architecture

AI Comic Builder is designed as a self-contained, containerized application using Next.js **standalone** output mode. The infrastructure relies on local file system persistence for both the SQLite database and generated media assets.

### System Infrastructure Overview

The following diagram illustrates the relationship between the deployment environment, the filesystem, and the core runtime entities.

**Infrastructure to Code Mapping**
```mermaid
graph TD
    subgraph "Docker Container (runner)"
        A["node server.js"] -- "manages" --> B["Task Worker"]
        B -- "executes" --> C["Pipeline Handlers"]
        C -- "uses" --> D["AI Providers"]
    end

    subgraph "Persistent Volume (/app/data)"
        E[("aicomic.db")]
    end

    subgraph "Persistent Volume (/app/uploads)"
        F["/frames"]
        G["/videos"]
        H["/characters"]
    end

    A -- "DATABASE_URL" --> E
    A -- "UPLOAD_DIR" --> F
    A -- "UPLOAD_DIR" --> G
    
    subgraph "Code Entities"
        E -- "mapped via" --> I["src/lib/db/schema.ts"]
        D -- "configured in" --> J["src/lib/ai/setup.ts"]
        B -- "defined in" --> K["src/lib/task-queue/index.ts"]
    end
```
**Sources:** [Dockerfile:22-40](), [src/lib/db/index.ts:18-22](), [src/lib/bootstrap.ts:8-25]()

---

## Docker Environment

The application uses a multi-stage Docker build to optimize image size and ensure all native dependencies (like `ffmpeg` and `better-sqlite3`) are correctly compiled and available.

### Build Stages
1.  **Base**: Installs `pnpm`, `ffmpeg`, and `font-noto-cjk` [Dockerfile:1-8](). The inclusion of `libass` via `apk add ffmpeg` is critical for burning subtitles into videos [Dockerfile:7]().
2.  **Dependencies**: Installs build-time tools (`python3`, `make`, `g++`) required for compiling native Node.js modules like `better-sqlite3` [Dockerfile:10-14]().
3.  **Builder**: Runs `pnpm build` to generate the `.next/standalone` output [Dockerfile:17-19]().
4.  **Runner**: The production image. It sets `NODE_ENV=production` and exposes port 3000 [Dockerfile:22-35]().

### Container Entrypoint
On startup, the container executes `node server.js` [Dockerfile:40](). This triggers the `bootstrap()` sequence which performs the following:
*   Runs Drizzle migrations to ensure the SQLite schema is up-to-date [src/lib/bootstrap.ts:13]().
*   Initializes AI providers (OpenAI, Gemini, Seedance) based on environment variables [src/lib/bootstrap.ts:16]().
*   Starts the background `Task Worker` for asynchronous generation [src/lib/bootstrap.ts:22]().

---

## Persistence & Storage

### SQLite Database
The application uses **SQLite** via the `better-sqlite3` driver [next.config.ts:9](). 
*   **Path**: Configured via `DATABASE_URL` (default: `./data/aicomic.db`) [src/lib/db/index.ts:20]().
*   **Performance**: The database is initialized with `PRAGMA journal_mode = WAL` (Write-Ahead Logging) for better concurrency [src/lib/db/index.ts:40]().
*   **Migrations**: Managed by Drizzle ORM. For details on the migration history and schema evolution, see [Database Migrations](#9.1).

### Uploads Directory Layout
Media assets are stored in a local directory defined by `UPLOAD_DIR` [Dockerfile:38](). The `uploadUrl` utility converts these physical paths into accessible API endpoints [src/lib/utils/upload-url.ts:5-16]().

| Directory | Content Description |
| :--- | :--- |
| `/uploads/frames` | Generated PNG/JPG frames for shots and characters. |
| `/uploads/videos` | Generated MP4 clips and the final assembled episode. |
| `/uploads/temp` | Temporary storage for script imports (PDF/DOCX). |

---

## Environment Variables

The system requires several environment variables for core functionality and AI provider authentication.

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `DATABASE_URL` | `file:./data/aicomic.db` | Connection string for SQLite [.env.example:2](). |
| `UPLOAD_DIR` | `./uploads` | Root path for media storage [.env.example:3](). |
| `OPENAI_API_KEY` | - | Key for OpenAI/GPT-4o (Text/Image) [src/lib/ai/setup.ts:11](). |
| `GEMINI_API_KEY` | - | Key for Google Gemini (Text/Image) [src/lib/ai/setup.ts:16](). |
| `SEEDANCE_API_KEY` | - | Key for Seedance (Video Generation) [src/lib/ai/setup.ts:23](). |

---

## Routing & Proxy

### Request Interception (`proxy.ts`)
The application uses a custom middleware named `proxy` to manage user identity and internationalization before pages render.

**Request Flow**
```mermaid
sequenceDiagram
    participant Browser
    participant Middleware as proxy.ts
    participant Intl as next-intl
    participant App as Next.js Page

    Browser->>Middleware: GET /dashboard
    Middleware->>Middleware: Check "ai_comic_uid" cookie
    Note over Middleware: If missing, crypto.randomUUID()
    Middleware->>Intl: Pass to intlMiddleware
    Intl-->>Middleware: Locale-resolved response
    Middleware->>App: Render with userId
```
**Sources:** [src/proxy.ts:9-26](), [src/app/[locale]/layout.tsx:59]()

*   **User Identity**: If the `ai_comic_uid` cookie is missing, the proxy generates a random UUID. This allows server components to query data for a "user" even on the very first request before the client-side `FingerprintProvider` hydrates [src/proxy.ts:16-23]().
*   **i18n**: The proxy wraps `next-intl/middleware` to handle localized routing for `/en`, `/zh`, etc [src/proxy.ts:7-9]().

---

## Child Pages

*   [Database Migrations](#9.1) — Detailed guide on Drizzle ORM migrations, baselining existing schemas, and the history of schema changes.

---

# Page: Database Migrations

# Database Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- drizzle/0002_add_generation_mode.sql
- drizzle/0009_add_character_visual_hint.sql
- drizzle/0010_add_episodes.sql
- drizzle/0050_add_shot_assets.sql
- drizzle/0051_drop_legacy_shot_columns.sql
- drizzle/0052_add_agents.sql
- drizzle/meta/_journal.json
- scripts/kling_video.py
- [src/app/api/projects/[id]/route.ts](src/app/api/projects/[id]/route.ts)
- src/lib/db/schema.ts
- src/stores/project-store.ts

</details>



This page documents the evolution of the AI Comic Builder database schema using the Drizzle ORM migration system. It covers the structure of the migration journal, significant schema milestones that reshaped the application's capabilities, and the transition from legacy flat-table columns to a unified asset versioning system.

## Migration System Overview

The project uses **Drizzle ORM** with a **SQLite** dialect to manage schema changes [drizzle/meta/_journal.json:3](). Migrations are stored as a series of SQL files in the `drizzle/` directory, with their execution order and metadata tracked in a central journal file.

### The Migration Journal
The file `drizzle/meta/_journal.json` serves as the source of truth for the migration history. Each entry records:
*   **idx**: The sequential index of the migration.
*   **tag**: The filename prefix (e.g., `0010_add_episodes`).
*   **when**: A Unix timestamp of when the migration was generated.

### Data Flow: Schema to DB
The following diagram illustrates how schema definitions in TypeScript are transformed into live database structures.

**Schema Transformation Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        TS["src/lib/db/schema.ts"]
        Config["drizzle.config.ts"]
    end

    subgraph "Migration Artifacts"
        SQL["drizzle/XXXX_tag.sql"]
        Journal["drizzle/meta/_journal.json"]
    end

    subgraph "Database Space"
        DB[("SQLite DB: data/sqlite.db")]
        Meta["__drizzle_migrations table"]
    end

    TS -- "drizzle-kit generate" --> SQL
    SQL -- "Appends to" --> Journal
    SQL -- "drizzle-kit push / migrate" --> DB
    Journal -- "Sync check" --> Meta
```
Sources: [src/lib/db/schema.ts:1-28](), [drizzle/meta/_journal.json:1-10]()

---

## Key Migration Milestones

The database has undergone several structural shifts to support new features like multi-episode projects, storyboard versioning, and non-destructive asset regeneration.

### 1. Multi-Episode Support (`0010_add_episodes`)
Originally, projects were single-sequence entities. Migration `0010` introduced the `episodes` table to allow a single project to contain multiple scripts and storyboards.

*   **Logic**: Created the `episodes` table [drizzle/0010_add_episodes.sql:2-14]().
*   **Backfill**: For every existing project, a default "Episode 1" was created, and existing `shots`, `characters`, and `tasks` were re-linked to these new episode IDs [drizzle/0010_add_episodes.sql:17-56]().

### 2. Unified Shot Assets (`0050_add_shot_assets`)
This migration introduced the `shot_assets` table, moving away from storing image and video URLs directly on the `shots` table. This enabled:
*   **Multi-mode coexistence**: Storing both `keyframe` and `reference` mode assets for the same shot [src/lib/db/schema.ts:148-156]().
*   **Non-destructive versioning**: Keeping historical generations instead of overwriting them [src/lib/db/schema.ts:158-159]().

### 3. Cleanup of Legacy Columns (`0051_drop_legacy_shot_columns`)
After the transition to `shot_assets`, migration `0051` removed the redundant columns from the `shots` table to maintain schema hygiene.

| Dropped Column | Replaced By (`shot_assets.type`) |
| :--- | :--- |
| `first_frame` / `last_frame` | `first_frame` / `last_frame` |
| `video_url` | `keyframe_video` |
| `reference_video_url` | `reference_video` |
| `reference_images` | `reference` |

Sources: [drizzle/0050_add_shot_assets.sql:1-17](), [drizzle/0051_drop_legacy_shot_columns.sql:1-18]()

### 4. External Agent Integration (`0052_add_agents`)
Migration `0052` added support for the Agent system, allowing users to bind specific AI workflows (Bailian, Dify, Coze) to project tasks.
*   **Tables**: `agents` (provider config) and `agent_bindings` (project-to-agent mapping) [drizzle/0052_add_agents.sql:1-21]().

---

## Migration History Reference

The following table summarizes significant schema changes as recorded in the journal.

| Index | Tag | Purpose |
| :--- | :--- | :--- |
| 0 | `0000_chemical_tyrannus` | Initial schema (projects, shots, characters, tasks). |
| 2 | `0002_add_generation_mode` | Added `generation_mode` to projects (keyframe vs reference) [drizzle/0002_add_generation_mode.sql:1](). |
| 7 | `0007_add_storyboard_versions` | Added `storyboard_versions` table for snapshotting [drizzle/meta/_journal.json:58](). |
| 9 | `0009_add_character_visual_hint` | Added `visual_hint` for better LLM character descriptions [drizzle/0009_add_character_visual_hint.sql:1](). |
| 14 | `0014_add_prompt_templates` | Introduced the global and project-scoped prompt registry. |
| 26 | `0026_add_scenes_table` | Introduced `scenes` to group shots for visual continuity. |
| 50 | `0050_add_shot_assets` | Unified asset table with versioning [drizzle/0050_add_shot_assets.sql:1](). |

Sources: [drizzle/meta/_journal.json:4-102](), [src/lib/db/schema.ts:93-106]()

---

## Authoring and Running Migrations

### Running Migrations
Migrations are automatically applied during the application bootstrap sequence in production environments. Locally, developers use the following commands:

*   **Generate**: `npx drizzle-kit generate` - Compares `src/lib/db/schema.ts` against existing migrations and creates a new `.sql` file.
*   **Push**: `npx drizzle-kit push` - Directly updates the SQLite database (useful for rapid prototyping).
*   **Migrate**: `npx drizzle-kit migrate` - Executes the SQL files in order.

### Implementation of Versioning in Code
When a migration introduces versioning (like `shot_assets`), the application logic must shift from simple field access to helper-based resolution.

**Asset Resolution Logic**
```mermaid
graph LR
    subgraph "API Layer"
        GET["GET /api/projects/[id]"]
    end

    subgraph "Database Entity"
        SA["shot_assets table"]
    end

    subgraph "Frontend State (Zustand)"
        Store["useProjectStore"]
        Helper["getFirstFrameUrl(shot)"]
    end

    GET -- "Queries" --> SA
    SA -- "isActive = 1" --> GET
    GET -- "Hydrates" --> Store
    Store -- "Filtered by Type" --> Helper
```

In `src/app/api/projects/[id]/route.ts`, the system bulk-loads assets and filters them by the `isActive` flag to provide the current view while preserving history [src/app/api/projects/[id]/route.ts:57-70](). Frontend helpers like `getFirstFrameUrl` then extract the specific file URL from the `assets` array based on the `type` discriminator [src/stores/project-store.ts:112-118]().

Sources: [src/app/api/projects/[id]/route.ts:87-101](), [src/stores/project-store.ts:88-95]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/v0.2.0-release-article.md
- drizzle/0004_add_last_frame_url.sql
- drizzle/meta/_journal.json
- images/lark-chat.png
- messages/en.json
- messages/ja.json
- messages/ko.json
- messages/zh.json
- [src/app/api/projects/[id]/generate/route.ts](src/app/api/projects/[id]/generate/route.ts)
- [src/app/api/projects/[id]/route.ts](src/app/api/projects/[id]/route.ts)
- [src/app/api/projects/[id]/shots/[shotId]/upload/route.ts](src/app/api/projects/[id]/shots/[shotId]/upload/route.ts)
- src/components/editor/script-editor.tsx
- src/components/editor/shot-card.tsx
- src/lib/ai/prompts/ref-image-prompts.ts
- src/lib/ai/prompts/registry.ts
- src/lib/ai/prompts/scene-frame-generate.ts
- src/lib/ai/prompts/shot-split.ts
- src/lib/ai/prompts/video-generate.ts
- src/lib/ai/providers/kling-video.ts
- src/lib/ai/providers/seedance.ts
- src/lib/ai/providers/veo.ts
- src/lib/ai/types.ts
- src/lib/db/schema.ts
- src/lib/pipeline/frame-generate.ts
- src/lib/pipeline/script-outline.ts
- src/lib/pipeline/shot-split.ts
- src/lib/pipeline/video-generate.ts
- src/lib/ref-image-utils.ts
- src/lib/shot-asset-utils.ts
- src/lib/staleness.ts
- src/stores/project-store.ts

</details>



This page provides technical definitions for domain-specific terms, jargon, and architectural concepts used within the AI Comic Builder codebase.

## Core Domain Entities

The following terms represent the primary data entities and their relationships within the system.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **Project** | The top-level container for a creative work, owning global characters, prompts, and settings. | [src/lib/db/schema.ts:3-28]() |
| **Episode** | A subdivision of a project. Contains its own script, storyboard, and a subset of linked characters. | [src/lib/db/schema.ts:30-61]() |
| **Shot** | A single cinematic unit (5-15s). Contains scripts for motion, video generation, and dialogue. | [src/lib/db/schema.ts:179-211]() |
| **Asset** | A generated artifact (image or video) associated with a Shot. Managed via `shot_assets`. | [src/lib/db/schema.ts:143-177]() |
| **Character** | A visual entity with a description and reference images. Can be "Main" or "Guest". | [src/lib/db/schema.ts:63-81]() |

### Entity Relationship Mapping
This diagram bridges the Natural Language concepts to the specific TypeScript interfaces and Database tables.

**Entity Space Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Story/Series"]
        B["Chapter/Part"]
        C["Camera Cut"]
        D["Actor/Role"]
    end

    subgraph "Code Entity Space (schema.ts)"
        A1["projects table"]
        B1["episodes table"]
        C1["shots table"]
        D1["characters table"]
    end

    A -- "represented by" --> A1
    B -- "represented by" --> B1
    C -- "represented by" --> C1
    D -- "represented by" --> D1

    A1 -->|1:N| B1
    B1 -->|1:N| C1
    A1 -->|1:N| D1
    B1 -->|M:N via episode_characters| D1
```
Sources: [src/lib/db/schema.ts:3-91]()

---

## Generation Concepts

### Pipeline Modes
The system supports two distinct workflows for generating video from shots:

*   **Keyframe Mode**: Generates a `first_frame` and a `last_frame` for every shot. The video model then performs temporal interpolation between these two anchors.
    *   *Implementation:* `generationMode: 'keyframe'` in [src/lib/db/schema.ts:16]().
*   **Reference Mode**: Generates multiple `reference` assets (scene frames) that serve as visual anchors. The video model uses these as non-temporal style/content guides.
    *   *Implementation:* `generationMode: 'reference'` in [src/lib/db/schema.ts:45]().

### Prompt Slot System
Instead of monolithic strings, prompts are reassembled from "Slots".
*   **Slot**: A modular piece of a prompt (e.g., `art_style`, `physics_realism`) that can be individually edited by the user.
*   **Registry**: The `PROMPT_REGISTRY` contains the logic for building full system prompts from these slots.
*   **Resolver**: Logic that determines which slot content to use (Project-specific override > Global override > Default).

Sources: [src/lib/ai/prompts/registry.ts:16-56](), [src/app/api/projects/[id]/generate/route.ts:40-41]()

---

## Technical Jargon & Abbreviations

### Asset Versioning (Non-destructive)
The system never overwrites generated files. Instead, it uses a versioning pattern in the `shot_assets` table.
*   **`isActive`**: A boolean flag (1 or 0). Only one asset of a specific `type` and `sequenceInType` is active per shot.
*   **`assetVersion`**: An auto-incrementing integer. When a user "regenerates" a frame, a new row is inserted with `isActive=1`, and the previous row is set to `isActive=0`.

Sources: [src/lib/db/schema.ts:158-159](), [src/lib/shot-asset-utils.ts:58-60]()

### Multi-Stage Workflow
The "Pipeline" refers to the sequential execution of task handlers.

**Pipeline Execution Flow**
```mermaid
sequenceDiagram
    participant FE as Frontend (useProjectStore)
    participant API as /api/projects/[id]/generate
    participant TQ as Task Queue (SQLite)
    participant W as Task Worker (polling)
    participant PH as Pipeline Handlers

    FE->>API: POST { action: "shot-split" }
    API->>TQ: enqueueTask("shot-split", payload)
    API-->>FE: 202 Accepted
    W->>TQ: dequeueTask()
    W->>PH: handleShotSplit(task)
    PH->>PH: Call LLM (buildShotSplitSystem)
    PH->>TQ: updateTask(status: "completed")
```
Sources: [src/app/api/projects/[id]/generate/route.ts:34](), [src/lib/ai/prompts/shot-split.ts:1-57]()

### Script Parsing Terms
*   **Shot Splitting**: The process of using an LLM to turn a raw script into a structured JSON array of shots.
*   **Visual ID (Visual Hint)**: A short, high-weight string (e.g., "silver hair, gold eyes") injected into every image prompt to maintain character consistency.
*   **Staleness**: A state where a Shot's text has changed, but its generated Assets (frames/videos) haven't been updated to match.
    *   *Field:* `isStale` in [src/lib/db/schema.ts:200]().

---

## Component & Store Glossary

### Frontend State (Zustand)
*   **`useProjectStore`**: Manages the current project's metadata, shots, and assets. Includes critical helper functions like `getFirstFrameUrl` to navigate the `shot_assets` array.
    *   *Source:* [src/stores/project-store.ts:209-218]()
*   **`useModelStore`**: Stores user-configured API keys and provider selections (e.g., which model to use for "Video Generation").

### Key UI Components
*   **`ShotCard`**: The primary unit of the Storyboard. Displays asset history, prompt editors, and generation status.
    *   *Source:* [src/components/editor/shot-card.tsx:173-212]()
*   **`PromptEditor`**: A specialized interface for editing individual `PromptSlot` entries.

---

## Provider Abstractions

| Code Entity | Purpose |
|:---|:---|
| **`AIProvider`** | Interface for Text and Image generation (OpenAI, Gemini, Kling). |
| **`VideoProvider`** | Interface for Video generation (Seedance, Kling, Veo). |
| **`Agent`** | External workflow (Bailian, Dify, Coze) that can replace a standard LLM call for specific tasks like `character_extract`. |

Sources: [src/lib/ai/provider-factory.ts:48](), [src/app/api/projects/[id]/generate/route.ts:7-29]()