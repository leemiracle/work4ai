# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/web/public/qq-group-618246010.jpg](apps/web/public/qq-group-618246010.jpg)

</details>



YouDub-webui is an automated video localization and dubbing platform designed to transform videos from platforms like YouTube and Bilibili into dubbed versions in a target language. Unlike many demo-only tools, YouDub-webui is a production-hardened system used by creators to manage high-volume video localization workflows, specifically optimized for **YouTube English → Chinese** and **Bilibili Chinese → English** [README.md:11-15]().

The system automates the entire lifecycle of video localization: downloading source media, separating vocals from background music (BGM), transcribing speech (ASR), translating text via LLMs, generating cloned voiceovers (TTS), and synthesizing the final video with hardcoded subtitles [README.en.md:13-15]().

## System Architecture

YouDub-webui utilizes a modern web architecture consisting of a **FastAPI** backend and a **Next.js** frontend [README.md:234-241]().

### High-Level Component Interaction

The system follows a producer-consumer pattern where the frontend submits tasks to a persistent SQLite database, and a background worker executes the multi-stage pipeline.

```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        UI["User Interface (App Router)"]
        Polling["Task Status Polling"]
    end

    subgraph "Backend (FastAPI)"
        API["FastAPI Routes (backend/app/main.py)"]
        DB[("SQLite (tasks.db)")]
        Worker["Background Worker (backend/app/worker.py)"]
    end

    subgraph "Processing Pipeline"
        PR["PipelineRunner (backend/pipeline/runner.py)"]
        Submodules["AI Models (Whisper, Demucs, VoxCPM2)"]
    end

    UI -->|"POST /api/tasks"| API
    API -->|"Write Task"| DB
    Worker -->|"Watch/Update"| DB
    Worker -->|"Execute"| PR
    PR -->|"Invoke"| Submodules
    Polling -->|"GET /api/tasks/{id}"| API
```
Sources: [README.md:234-255](), [backend/app/main.py:1-50](), [backend/app/worker.py:1-30]()

## Key Features

The platform provides a comprehensive toolset for video localization:

| Feature | Implementation Detail |
| :--- | :--- |
| **Video Download** | Supports YouTube and Bilibili via `yt-dlp` with proxy and cookie support [README.md:218-219](). |
| **Audio Separation** | Uses `Demucs` (htdemucs_ft) to isolate clean vocals for ASR and preserve original BGM [README.md:128](). |
| **Speech Recognition** | Powered by `Whisper` (large-v3-turbo) with word-level timestamps [README.md:77, 213](). |
| **Translation** | OpenAI-compatible API integration with parallel batch processing [README.md:214-217](). |
| **Text-to-Speech** | `VoxCPM2` for high-fidelity zero-shot voice cloning [README.md:221-222](). |
| **Synthesis** | FFmpeg-based mixing with `audiostretchy` for precise audio-visual alignment [README.md:83](). |

Sources: [README.md:11-23](), [README.md:208-223]()

## Data Flow and Pipeline

The core of the system is the `PipelineRunner`, which orchestrates nine distinct stages. Each stage generates artifacts stored in a dedicated `WORKFOLDER` [README.md:210]().

### Technical Data Flow

The diagram below maps the transition from natural language concepts to the specific code entities and artifacts generated during a run.

```mermaid
flowchart LR
    URL["Source URL / Local File"] -->|"/api/tasks"| S1["Stage: download"]
    S1 -->| "download.mp4" | S2["Stage: separate_audio"]
    S2 -->| "vocal.wav / bgm.wav" | S3["Stage: asr"]
    S3 -->| "asr.json" | S4["Stage: translate"]
    S4 -->| "translation.json" | S5["Stage: tts"]
    S5 -->| "tts_segments/*.wav" | S6["Stage: synthesize"]
    S6 -->| "final_video.mp4" | S7["Stage: generate_info"]
    
    subgraph "Code Entities"
        S1["SourceConfig (backend/pipeline/sources.py)"]
        S2["Demucs (backend/pipeline/steps/step010_demucs.py)"]
        S3["Whisper (backend/pipeline/steps/step020_asr.py)"]
        S4["OpenAI Client (backend/pipeline/steps/step030_translate.py)"]
        S5["VoxCPM2 (backend/pipeline/steps/step040_tts.py)"]
        S6["FFmpeg (backend/pipeline/steps/step050_synthesize.py)"]
    end
```
Sources: [README.md:208-223](), [backend/pipeline/runner.py:1-100]()

## Implementation Details

### Backend (FastAPI)
The backend manages the lifecycle of localization tasks. It uses `uvicorn` as the ASGI server [README.md:234](). Key responsibilities include:
- **Task Management**: Creating, rerunning, and deleting tasks via the `tasks.db` SQLite database.
- **Artifact Serving**: Providing endpoints to stream logs and download final synthesized videos.
- **Background Processing**: A single-threaded worker ensures that heavy GPU/CPU tasks (like Whisper or Demucs) do not overlap and exhaust system resources.

### Frontend (Next.js)
The frontend is built with Next.js 20+ and provides a dashboard for task monitoring [README.md:82]().
- **Task Submission**: Interface for entering URLs or uploading local files.
- **Real-time Monitoring**: Uses polling to fetch task status and stage-level progress from the backend.
- **Settings Management**: UI for configuring OpenAI keys, proxy ports, and model parameters which are persisted in the backend [README.md:208-223]().

## Next Steps

To dive deeper into the technical implementation or set up your own instance:
- **[System Architecture](2)**: Detailed breakdown of the backend, frontend, and database schema.
- **[Installation and Setup](3)**: Step-by-step guide to configuring the environment and dependencies.
- **[Pipeline Overview](5)**: Deep dive into the logic of each processing stage.

Sources: [README.md:118-126](), [README.md:233-261]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/src/app/page.tsx](apps/web/src/app/page.tsx)
- [backend/app/main.py](backend/app/main.py)
- [backend/app/pipeline.py](backend/app/pipeline.py)

</details>



This document provides a high-level technical overview of the YouDub-webui system architecture. It describes how the FastAPI backend, Next.js frontend, SQLite database, and background worker interact to provide an automated video translation and dubbing experience.

## Core Architecture Overview

YouDub-webui is built on a modern web stack designed for asynchronous processing of long-running tasks. The system is divided into a frontend for user interaction and a backend for orchestration and heavy-duty media processing.

```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        ui["User Interface<br>(App Router)"]
        polling["Polling Mechanism<br>(refreshTasks)"]
    end
    
    subgraph "Backend (FastAPI)"
        api["REST API<br>(main.py)"]
        worker["Background Worker<br>(worker.py)"]
        pipeline["Pipeline Runner<br>(pipeline.py)"]
    end
    
    subgraph "Storage"
        db[("SQLite DB<br>(database.py)")]
        fs["Local File System<br>(WORKFOLDER)"]
    end

    ui --> api
    api --> db
    api --> worker
    worker --> pipeline
    pipeline --> db
    pipeline --> fs
    polling -.-> api
```

Sources: [backend/app/main.py:86-96](), [backend/app/pipeline.py:55-70](), [apps/web/src/app/page.tsx:68-91]()

## System Component Interaction

The lifecycle of a task involves multiple components coordinating through the database and a single-threaded FIFO worker.

1.  **Submission**: The Next.js frontend submits a URL or file via `create_task` [backend/app/main.py:147-162]() or `upload_local_video` [backend/app/main.py:194-215]().
2.  **Queueing**: The backend inserts a record into the SQLite database and calls `worker.enqueue(task_id)` [backend/app/main.py:160]().
3.  **Execution**: The `worker` module maintains a queue and executes the `PipelineRunner.run()` method [backend/app/pipeline.py:72-92]() for each task.
4.  **Feedback**: The frontend polls the `GET /api/tasks` endpoint [backend/app/main.py:222-225]() every 2 seconds [apps/web/src/app/page.tsx:86]() to update the UI with progress from the `task_stages` table.

For details, see [Backend Architecture](#2.1).

## Data Flow and Pipeline Orchestration

The `PipelineRunner` manages the transition between 9 distinct stages. Each stage persists its output to the `WORKFOLDER` and updates the database state.

```mermaid
flowchart LR
    subgraph "Data Space"
        url["Input URL / File"]
        db_task["database.py<br>(tasks table)"]
        db_stage["database.py<br>(task_stages table)"]
    end

    subgraph "Execution Space (PipelineRunner)"
        direction TB
        s1["_download()"]
        s2["_separate()"]
        s3["_asr()"]
        s4["_asr_fix()"]
        s5["_translate()"]
        s6["_split_audio()"]
        s7["_tts()"]
        s8["_merge_audio()"]
        s9["_merge_video()"]
    end

    url --> s1
    s1 --> s2 --> s3 --> s4 --> s5 --> s6 --> s7 --> s8 --> s9
    
    s1 -.-> db_task
    s1 -.-> db_stage
    s9 -.-> final["final_video.mp4"]
```

Sources: [backend/app/pipeline.py:55-70](), [backend/app/pipeline.py:83-84](), [backend/app/database.py:1-50]()

## Interface Architecture

The frontend is a Next.js application using the App Router. It communicates with the FastAPI backend through a configured API proxy.

*   **API Proxy**: The frontend uses `next.config.ts` to rewrite requests from `/api/*` to the backend URL (default `http://127.0.0.1:8000`) [apps/web/next.config.ts:13-20]().
*   **State Management**: It uses React hooks like `useEffect` to manage periodic data fetching [apps/web/src/app/page.tsx:73-91]().
*   **I18n**: A custom `useI18n` hook handles multi-language support for the UI [apps/web/src/app/page.tsx:15]().

For details, see [Frontend Architecture](#2.2).

## Data Persistence and State

The system relies on SQLite for metadata and the local file system for media artifacts.

| Entity | Storage Type | Key Logic / File |
| :--- | :--- | :--- |
| **Tasks** | SQLite (`tasks`) | `create_task`, `update_task` in `database.py` |
| **Stages** | SQLite (`task_stages`) | `update_stage` tracks progress (0-100%) |
| **Settings** | SQLite (`settings`) | Persistence for API keys and proxy ports |
| **Media** | File System | `WORKFOLDER` contains session-specific subdirs |
| **Logs** | File System | `_write_log` appends to `task_id.log` |

For details, see [Data Models and Database](#2.3).

## Hardware and Runtime Logic

Before executing a pipeline, the system performs a `validate_runtime_device()` check [backend/app/main.py:140-144](). This ensures that the required compute devices (CUDA, MPS, or CPU) are available and compatible with the underlying models (e.g., Demucs and Whisper).

Sources: [backend/app/pipeline.py:81-82](), [backend/app/main.py:140-144]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/lib/status.ts](apps/web/src/lib/status.ts)
- [backend/app/config.py](backend/app/config.py)
- [backend/app/database.py](backend/app/database.py)
- [backend/app/main.py](backend/app/main.py)
- [backend/app/stages.py](backend/app/stages.py)
- [backend/app/worker.py](backend/app/worker.py)

</details>



The YouDub-webui backend is built on **FastAPI**, serving as the orchestration layer for video processing tasks. It manages a persistent SQLite database, handles asynchronous task execution via a dedicated worker thread, and provides a RESTful API for the Next.js frontend. The architecture is designed for a single-user or small-group environment where compute-heavy tasks (ASR, TTS, Synthesis) are processed sequentially to prevent resource contention.

## Core Components

The backend is organized into several functional layers that interact during the application lifespan.

| Component | Responsibility |
| :--- | :--- |
| **App Entrypoint** | FastAPI instance handling routing, CORS, and lifespan events. |
| **Worker Module** | A single-threaded FIFO queue that executes long-running pipeline tasks. |
| **Database Layer** | SQLite persistence for task states, stage progress, and system settings. |
| **Configuration** | Environment variable management and runtime directory initialization. |

### System Entity Mapping
The following diagram illustrates the relationship between the logical backend components and their corresponding code entities.

**Backend Entity Relationship**
```mermaid
graph TD
    subgraph "FastAPI Entrypoint [app/main.py]"
        A["FastAPI Instance (app)"]
        B["Lifespan Manager"]
    end

    subgraph "Worker System [app/worker.py]"
        C["_queue (queue.Queue)"]
        D["_thread (threading.Thread)"]
        E["_loop function"]
    end

    subgraph "Data Persistence [app/database.py]"
        F[("youdub.sqlite")]
        G["init_db()"]
    end

    subgraph "Pipeline Logic [app/pipeline.py]"
        H["run_task(task_id)"]
    end

    B -- "Calls" --> G
    B -- "Starts" --> D
    D -- "Runs" --> E
    E -- "Pops Task" --> C
    E -- "Executes" --> H
    A -- "POST /api/tasks" --> C
```
Sources: [backend/app/main.py:86-96](), [backend/app/worker.py:12-34](), [backend/app/database.py:27-65]()

---

## Application Lifespan and Startup

The backend utilizes the FastAPI `lifespan` decorator to manage the application lifecycle. This ensures that the environment is ready before any API requests are accepted.

1.  **Directory Initialization**: `ensure_runtime_dirs()` creates necessary folders for data, cookies, logs, and model caches [backend/app/config.py:20-25]().
2.  **Database Migration**: `init_db()` creates the `tasks`, `task_stages`, and `settings` tables if they do not exist [backend/app/database.py:27-65]().
3.  **Data Recovery**:
    *   `backfill_titles_from_metadata()` attempts to recover missing video titles from local JSON files [backend/app/database.py:85-100]().
    *   `fail_stale_active_tasks()` marks any tasks that were "running" or "queued" during a crash as "failed" to prevent deadlocks [backend/app/database.py:102-128]().
4.  **Worker Activation**: The background worker thread is started, and any tasks still in the "queued" state in the database are re-added to the in-memory FIFO queue [backend/app/worker.py:28-37]().

Sources: [backend/app/main.py:86-93](), [backend/app/database.py:102-128](), [backend/app/worker.py:28-37]()

---

## Single-Thread FIFO Worker

To manage high-load compute tasks (like Whisper ASR or VoxCPM TTS) on a single GPU/CPU, the backend employs a strict FIFO (First-In-First-Out) worker pattern.

*   **Implementation**: Uses a `queue.Queue` for thread-safe task management and a single `threading.Thread` marked as `daemon=True` [backend/app/worker.py:12-13]().
*   **Task Flow**:
    1.  The API receives a task request and calls `worker.enqueue(task_id)` [backend/app/main.py:160]().
    2.  The worker loop (`_loop`) blocks on `_queue.get()` [backend/app/worker.py:21-25]().
    3.  When a `task_id` is retrieved, it calls the `runner` (the `run_task` function from the pipeline) [backend/app/worker.py:24]().
    4.  The worker processes exactly one task at a time, ensuring predictable resource usage.

**Worker Thread Execution Flow**
```mermaid
sequenceDiagram
    participant API as FastAPI [main.py]
    participant DB as SQLite [database.py]
    participant W as Worker [worker.py]
    participant P as Pipeline [pipeline.py]

    API->>DB: create_task(url)
    DB-->>API: task_id
    API->>W: enqueue(task_id)
    Note over W: _queue.put(task_id)
    W->>W: _loop() pops task_id
    W->>P: run_task(task_id)
    activate P
    P->>DB: update_task(status='running')
    P-->>W: task finished
    deactivate P
    W->>W: _queue.task_done()
```
Sources: [backend/app/worker.py:1-38](), [backend/app/main.py:147-162]()

---

## Configuration System

The configuration is driven by a `.env` file and managed in `config.py`. It provides defaults and handles path resolutions for the entire system.

### Key Configuration Entities
*   **Storage Paths**: Defines `DATA_DIR`, `WORKFOLDER`, and `MODEL_CACHE_DIR` [backend/app/config.py:10-18]().
*   **Device Selection**: The `device()` function resolves the compute target (defaulting to `cuda` if not specified in `DEVICE` or `CUDA_DEVICE` environment variables) [backend/app/config.py:28-32]().
*   **External Service Defaults**: Provides initial settings for OpenAI-compatible APIs and `yt-dlp` proxies, which are then persisted into the SQLite `settings` table during DB initialization [backend/app/config.py:35-55]().

Sources: [backend/app/config.py:1-56](), [backend/app/database.py:66-76]()

---

## CORS Configuration

The backend implements a flexible Cross-Origin Resource Sharing (CORS) policy to allow the Next.js frontend (typically on port 3000) to communicate with the API.

*   **Default Origins**: Includes `localhost:3000` and `127.0.0.1:3000` [backend/app/main.py:113-117]().
*   **Regex Support**: A default regex `DEFAULT_CORS_ORIGIN_REGEX` covers common local network IP patterns (192.168.x.x, 10.x.x.x, etc.) to allow access from other devices on the same network [backend/app/main.py:99-110]().
*   **Environment Overrides**: Users can specify `CORS_ALLOW_ORIGINS` (comma-separated list) or `CORS_ALLOW_ORIGIN_REGEX` in their `.env` file [backend/app/main.py:115-122]().

Sources: [backend/app/main.py:99-132]()

---

## Database Schema and Task Stages

The database uses SQLite to track the state of every task and its individual stages.

### Tables
1.  **`tasks`**: Main record for a video processing job. Tracks `status` (queued, running, succeeded, failed) and `current_stage` [backend/app/database.py:31-43]().
2.  **`task_stages`**: Granular progress for the 9 pipeline stages (Download, Demucs, Whisper, etc.). Tracks `progress` (0-100) and `last_message` [backend/app/database.py:45-57]().
3.  **`settings`**: Key-value store for application-wide configuration like OpenAI API keys and proxy ports [backend/app/database.py:59-63]().

### Stage Definitions
The `STAGES` tuple in `stages.py` defines the fixed sequence of operations every task must pass through [backend/app/stages.py:12-22]().

| Stage Name | Label | Code Reference |
| :--- | :--- | :--- |
| `download` | Download | [backend/app/stages.py:13]() |
| `separate` | Demucs | [backend/app/stages.py:14]() |
| `asr` | Whisper | [backend/app/stages.py:15]() |
| `translate` | Translate | [backend/app/stages.py:17]() |
| `tts` | VoxCPM | [backend/app/stages.py:19]() |

Sources: [backend/app/database.py:27-65](), [backend/app/stages.py:1-26]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/src/app/layout.tsx](apps/web/src/app/layout.tsx)
- [apps/web/src/app/page.tsx](apps/web/src/app/page.tsx)
- [apps/web/src/app/tasks/[id]/page.tsx](apps/web/src/app/tasks/[id]/page.tsx)
- [apps/web/src/components/app-header.tsx](apps/web/src/components/app-header.tsx)
- [apps/web/src/components/settings-dialog.tsx](apps/web/src/components/settings-dialog.tsx)
- [apps/web/src/components/ui/dialog.tsx](apps/web/src/components/ui/dialog.tsx)
- [apps/web/src/lib/api.ts](apps/web/src/lib/api.ts)
- [apps/web/src/lib/i18n.tsx](apps/web/src/lib/i18n.tsx)

</details>



The YouDub-webui frontend is a modern web application built with **Next.js 15**, utilizing the **App Router** for navigation and state management. It provides a responsive interface for submitting video URLs, monitoring multi-stage pipeline progress in real-time, and managing global translation settings.

## Core Structure and Layout

The frontend is organized within the `apps/web` directory. It uses a single `RootLayout` that wraps the entire application in a `LanguageProvider` to handle internationalization [apps/web/src/app/layout.tsx:21-35]().

### API Proxy Configuration
To avoid Cross-Origin Resource Sharing (CORS) issues during development and simplify deployment, the frontend utilizes Next.js rewrites to proxy `/api/*` requests to the FastAPI backend [apps/web/next.config.ts:13-20](). The proxy target is determined by environment variables `NEXT_SERVER_API_BASE_URL` or `NEXT_PUBLIC_API_BASE_URL`, defaulting to `http://127.0.0.1:8000` [apps/web/next.config.ts:3-9]().

### Data Flow and Code Entities
The following diagram illustrates how the UI components interact with the API layer to manage tasks.

**Task Management Data Flow**
```mermaid
graph TD
    subgraph "UI Layer (Code Entity Space)"
        Home["Home Page (apps/web/src/app/page.tsx)"]
        Detail["TaskDetailPage (apps/web/src/app/tasks/[id]/page.tsx)"]
        Settings["SettingsDialog (apps/web/src/components/settings-dialog.tsx)"]
    end

    subgraph "API Client (lib/api.ts)"
        Create["createTask()"]
        List["listTasks()"]
        Get["getTask()"]
        Log["getTaskLog()"]
        UpdateSet["saveOpenAISettings()"]
    end

    subgraph "Backend (FastAPI)"
        BE_Task["/api/tasks"]
        BE_Set["/api/settings"]
    end

    Home -->|"submitTask"| Create
    Home -->|"useEffect polling"| List
    Detail -->|"useEffect polling"| Get
    Detail -->|"fetch logs"| Log
    Settings -->|"submit"| UpdateSet
    
    Create --> BE_Task
    List --> BE_Task
    Get --> BE_Task
    Log --> BE_Task
    UpdateSet --> BE_Set
```
Sources: [apps/web/src/lib/api.ts:130-135](), [apps/web/src/app/page.tsx:98-121](), [apps/web/src/app/tasks/[id]/page.tsx:142-162](), [apps/web/src/components/settings-dialog.tsx:108-137]().

## Task Dashboard (Home Page)

The Home page [apps/web/src/app/page.tsx:56]() serves as the primary entry point for users.

*   **Task Submission**: Supports YouTube URLs, Bilibili URLs, and local file uploads. For local uploads, users select a translation direction (`en-zh` or `zh-en`) [apps/web/src/app/page.tsx:162-187]().
*   **Task List**: Displays a summary of recent tasks, including their title, status (queued, running, succeeded, failed), and creation time [apps/web/src/app/page.tsx:227-250]().
*   **Polling Mechanism**: The page uses `setInterval` within a `useEffect` hook to call `listTasks()` every 2000ms, ensuring the task list reflects the current backend state [apps/web/src/app/page.tsx:73-91]().

## Task Detail Page

Located at `/tasks/[id]`, this page [apps/web/src/app/tasks/[id]/page.tsx:83]() provides deep visibility into a specific processing pipeline.

### Real-time Monitoring
The page polls the backend every 2000ms using `getTask(id)` and `getTaskLog(id)` [apps/web/src/app/tasks/[id]/page.tsx:142-162](). It visualizes the pipeline through:
*   **Overall Progress**: A `Progress` bar calculated based on the ratio of succeeded stages to total stages [apps/web/src/app/tasks/[id]/page.tsx:164-168]().
*   **Stage Breakdown**: A list of all 9 pipeline stages (e.g., `Download`, `Whisper`, `VoxCPM`) with their individual status, start/end times, and progress percentages [apps/web/src/app/tasks/[id]/page.tsx:238-270]().
*   **Live Logs**: A scrollable area displaying the raw text logs from the backend worker [apps/web/src/app/tasks/[id]/page.tsx:313-322]().

### Task Control
Users can interact with tasks based on their current state:
*   **Resume**: If a task fails, users can resume it. The backend will attempt to restart from the last failed stage using cached artifacts [apps/web/src/app/tasks/[id]/page.tsx:126-137]().
*   **Rerun**: Wipes the session directory and restarts the task from scratch [apps/web/src/app/tasks/[id]/page.tsx:111-124]().
*   **Delete**: Permanently removes the task record and its files [apps/web/src/app/tasks/[id]/page.tsx:99-109]().

## Settings Dialog

The `SettingsDialog` component [apps/web/src/components/settings-dialog.tsx:64]() manages global configuration stored on the backend.

| Setting Category | Fields Managed | Code Entity |
| :--- | :--- | :--- |
| **Translation** | OpenAI Base URL, API Key, Model, Concurrency | `OpenAISettings` [apps/web/src/lib/api.ts:48-54]() |
| **YouTube** | Netscape format Cookie content | `CookieInfo` [apps/web/src/lib/api.ts:41-46]() |
| **Network** | yt-dlp Proxy Port | `YtdlpSettings` [apps/web/src/lib/api.ts:60-62]() |
| **Interface** | UI Language (English/Chinese) | `UiLanguage` [apps/web/src/lib/i18n.tsx:5]() |

The dialog includes a "Get models" feature that calls `getOpenAIModels` to fetch available models from the configured OpenAI-compatible endpoint [apps/web/src/components/settings-dialog.tsx:139-159]().

## Technical Implementation Details

### i18n System
The application uses a custom React Context-based i18n system defined in `apps/web/src/lib/i18n.tsx`. 
*   **LanguageProvider**: Stores the selected language in `localStorage` (`youdub-ui-language`) [apps/web/src/lib/i18n.tsx:7]().
*   **Messages**: Translation strings are defined for `en` and `zh` locales, covering all UI labels, stage names, and error messages [apps/web/src/lib/i18n.tsx:30-220]().

### UI Component Architecture
The frontend is built using **Tailwind CSS** and components from **shadcn/ui**, which are built on top of **Base UI** (formerly Radix UI) primitives.

**Component Hierarchy and Dependencies**
```mermaid
graph TD
    subgraph "Pages"
        P_Home["page.tsx (Home)"]
        P_Detail["page.tsx (Detail)"]
    end

    subgraph "Shared Components"
        Header["AppHeader (app-header.tsx)"]
        SDialog["SettingsDialog (settings-dialog.tsx)"]
    end

    subgraph "UI Primitives (shadcn/ui)"
        Dialog["Dialog (ui/dialog.tsx)"]
        Button["Button (ui/button.tsx)"]
        Card["Card (ui/card.tsx)"]
        Prog["Progress (ui/progress.tsx)"]
    end

    P_Home --> Header
    P_Detail --> Header
    Header --> SDialog
    SDialog --> Dialog
    P_Detail --> Prog
    P_Home --> Card
```
Sources: [apps/web/src/components/app-header.tsx:7](), [apps/web/src/app/page.tsx:17-35](), [apps/web/src/app/tasks/[id]/page.tsx:30-50]().

### API Client
The `lib/api.ts` file acts as the central service layer. It uses the standard `fetch` API with a custom `request<T>` wrapper that handles JSON parsing and error status codes [apps/web/src/lib/api.ts:66-83](). It defines TypeScript interfaces for all backend models, such as `Task`, `TaskStage`, and `TaskSummary` [apps/web/src/lib/api.ts:11-39]().

Sources:
- `apps/web/src/lib/api.ts`
- `apps/web/src/app/page.tsx`
- `apps/web/src/app/tasks/[id]/page.tsx`
- `apps/web/src/components/settings-dialog.tsx`
- `apps/web/src/lib/i18n.tsx`
- `apps/web/next.config.ts`
- `apps/web/src/app/layout.tsx`

---

# Page: Data Models and Database

# Data Models and Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/database.py](backend/app/database.py)
- [backend/app/stages.py](backend/app/stages.py)
- [backend/tests/test_settings_and_api.py](backend/tests/test_settings_and_api.py)

</details>



YouDub-webui utilizes a SQLite database to manage the state of video processing tasks, track the progress of individual pipeline stages, and persist system-wide settings. The database layer is centralized in `backend/app/database.py`, providing a synchronous interface for the FastAPI backend and the background worker.

## Database Schema

The system uses three primary tables to manage data: `tasks`, `task_stages`, and `settings`. The schema is initialized and maintained via the `init_db` function [[backend/app/database.py:27-83]]().

### Tasks Table (`tasks`)
This table tracks the top-level state of a video translation request.

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | TEXT (PK) | Unique identifier (UUID or video ID) [[backend/app/database.py:32]](). |
| `url` | TEXT | Source video URL [[backend/app/database.py:33]](). |
| `title` | TEXT | Video title, extracted from metadata [[backend/app/database.py:34]](). |
| `status` | TEXT | Task state (`queued`, `running`, `succeeded`, `failed`) [[backend/app/database.py:35]](). |
| `current_stage` | TEXT | The name of the stage currently being executed [[backend/app/database.py:36]](). |
| `session_path` | TEXT | Filesystem path to the task's work directory [[backend/app/database.py:37]](). |
| `final_video_path`| TEXT | Path to the generated dubbed video [[backend/app/database.py:38]](). |
| `error_message` | TEXT | Detailed error description if the task fails [[backend/app/database.py:39]](). |

### Task Stages Table (`task_stages`)
Each task is composed of multiple sequential stages defined in `STAGES` [[backend/app/stages.py:12-22]](). This table tracks the granular progress of each step.

| Column | Type | Description |
| :--- | :--- | :--- |
| `task_id` | TEXT (FK) | Reference to the parent task [[backend/app/database.py:56]](). |
| `name` | TEXT | Internal name (e.g., `asr`, `tts`) [[backend/app/database.py:47]](). |
| `status` | TEXT | Stage state (`pending`, `running`, `succeeded`, `failed`) [[backend/app/database.py:49]](). |
| `progress` | INTEGER | Percentage completion (0-100) [[backend/app/database.py:50]](). |
| `last_message` | TEXT | The most recent log entry from the stage [[backend/app/database.py:53]](). |

### Settings Table (`settings`)
A simple key-value store for persisting configuration such as OpenAI API keys and proxy settings [[backend/app/database.py:59-63]]().

**Sources:** `backend/app/database.py`, `backend/app/stages.py`

---

## Task Lifecycle State Machine

Tasks transition through a defined set of states. The background worker updates these states as it orchestrates the `PipelineRunner`.

### State Transitions
1.  **`queued`**: Initial state when a task is created via `create_task` [[backend/app/database.py:130-148]]().
2.  **`running`**: Set when the worker begins processing. The `current_stage` is updated as the pipeline progresses via `update_stage` [[backend/app/database.py:227-254]]().
3.  **`succeeded`**: Final state when all stages in `STAGES` complete successfully [[backend/app/database.py:215-225]]().
4.  **`failed`**: Terminal state if any stage raises an exception [[backend/app/database.py:215-225]]().

### Entity Relationship and State Flow
The following diagram maps the relationship between the database tables and the `StageSpec` entities defined in the code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Submits URL"]
        Pipeline["Translation Pipeline"]
    end

    subgraph "Code Entity Space"
        DB_TASKS[("Table: tasks")]
        DB_STAGES[("Table: task_stages")]
        STAGES_DEF["STAGES (StageSpec list)"]
        
        main_create["main.create_task()"]
        db_create["database.create_task()"]
        db_update["database.update_stage()"]
    end

    UserRequest --> main_create
    main_create --> db_create
    db_create --> DB_TASKS
    
    STAGES_DEF -- "Defines rows for" --> DB_STAGES
    db_create -- "Initializes stages" --> DB_STAGES
    
    Pipeline -- "Calls" --> db_update
    db_update -- "Updates status/progress" --> DB_STAGES
    db_update -- "Updates current_stage" --> DB_TASKS
```
**Sources:** `backend/app/database.py`, `backend/app/stages.py`, `backend/app/main.py`

---

## Stale Task Recovery and Backfill

The system includes logic to handle interruptions (e.g., server crashes) and data migration.

### Stale Task Recovery
On startup, the backend calls `fail_stale_active_tasks()` [[backend/app/database.py:102-128]](). This function:
1.  Identifies tasks with `status` in `("queued", "running")` [[backend/app/database.py:106-109]]().
2.  Marks them as `failed` with the message: "Backend restarted before the task completed" [[backend/app/database.py:103-118]]().
3.  Updates the specific `current_stage` to `failed` to ensure the UI reflects the interruption [[backend/app/database.py:119-127]]().

### Metadata Backfill
The `backfill_titles_from_metadata()` function [[backend/app/database.py:85-99]]() allows the database to recover video titles if they were missing during task creation. It reads `ytdlp_info.json` from the `session_path/metadata/` directory and updates the `tasks` table [[backend/app/database.py:92-99]]().

**Sources:** `backend/app/database.py`

---

## Settings Persistence and Security

The `settings` table stores configuration for external services.

### Key-Value Storage
Settings are stored with prefixed keys (e.g., `openai.api_key`, `ytdlp.proxy_port`). Default values are populated during `init_db` using `openai_defaults()` and `ytdlp_defaults()` [[backend/app/database.py:66-76]]().

### Data Masking
To prevent sensitive information leakage, the API layer masks secrets. For example, `get_openai_settings` masks the `api_key` before returning it to the frontend [[backend/app/main.py]] (implied by test behavior in `backend/tests/test_settings_and_api.py:29-41`). 

The logic for handling masked keys during updates is as follows:
```mermaid
flowchart TD
    subgraph "database.py & main.py"
        Input["POST /api/settings/openai"]
        CheckMask{"Is API Key '********'?"}
        CheckClear{"Is clear_api_key True?"}
        SaveNew["Save New Key"]
        KeepOld["Keep Existing Key"]
        ClearKey["Save Empty String"]
    end

    Input --> CheckMask
    CheckMask -- "No" --> CheckClear
    CheckMask -- "Yes" --> KeepOld
    CheckClear -- "Yes" --> ClearKey
    CheckClear -- "No" --> SaveNew
```
**Sources:** `backend/app/database.py`, `backend/tests/test_settings_and_api.py`

---

## Key Database Functions

| Function | Description |
| :--- | :--- |
| `connect()` | Returns a `sqlite3.Connection` with `sqlite3.Row` factory enabled [[backend/app/database.py:20-24]](). |
| `create_task(url, task_id)` | Creates a task record and initializes all stages to `pending` [[backend/app/database.py:130-148]](). |
| `update_stage(...)` | Updates progress, messages, and status for a specific stage [[backend/app/database.py:227-254]](). |
| `get_task(task_id)` | Retrieves a task and joins it with its ordered stages [[backend/app/database.py:187-213]](). |
| `delete_task(task_id)` | Removes task and stage records (cascading delete) [[backend/app/database.py:257-261]](). |

**Sources:** `backend/app/database.py`

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/web/public/qq-group-618246010.jpg](apps/web/public/qq-group-618246010.jpg)
- [backend/app/devices.py](backend/app/devices.py)
- [backend/app/runtime_checks.py](backend/app/runtime_checks.py)
- [backend/tests/test_devices.py](backend/tests/test_devices.py)
- [backend/tests/test_openai_client.py](backend/tests/test_openai_client.py)
- [backend/tests/test_runtime_checks.py](backend/tests/test_runtime_checks.py)
- [package.json](package.json)
- [requirements.txt](requirements.txt)

</details>



This guide provides instructions for installing YouDub-webui, setting up the necessary dependencies for both the FastAPI backend and Next.js frontend, and configuring the environment for video processing.

## Prerequisites

Before beginning the installation, ensure your system meets the following requirements:

- **Python 3.12**: The backend logic is built for this version [[README.md:81]]().
- **Node.js 20+**: Required for the Next.js frontend [[README.md:82]]().
- **FFmpeg**: Must be installed and available in your system `PATH` [[README.md:83]]().
- **Git**: Required for cloning the repository and submodules.

## Installation Workflow

The following diagram maps the installation process to the system components:

### Setup and Code Entity Mapping
```mermaid
graph TD
    subgraph "Local Environment"
        REPO["YouDub-webui Repo"]
        SUB["Demucs Submodule"]
        VENV[".venv (Python 3.12)"]
        NODE["node_modules (Next.js)"]
    end

    subgraph "External Dependencies"
        PYPI["PyPI (requirements.txt)"]
        NPM["NPM (apps/web/package.json)"]
        TORCH["PyTorch CUDA (requirements-pytorch-cu128.txt)"]
    end

    REPO -->|"git submodule update"| SUB
    VENV -->|"pip install"| PYPI
    VENV -->|"pip install (Optional)"| TORCH
    NODE -->|"npm install"| NPM
```
Sources: [README.md:122-128](), [package.json:1-11]()

### 1. Clone the Repository
Clone the main repository and initialize the submodules. The `Demucs` audio separation engine is included as a source submodule and is required for the pipeline [[README.md:128]]().

```powershell
git clone https://github.com/liuzhao1225/YouDub-webui.git
cd YouDub-webui
git submodule update --init --recursive
```
Sources: [README.md:122-125]()

### 2. Python Backend Setup
Create a virtual environment and install the required Python packages.

**Windows PowerShell:**
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
```

**macOS / Linux:**
```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
```
Sources: [README.md:136-156]()

#### Optional: NVIDIA CUDA Support
If you have an NVIDIA GPU, it is highly recommended to install the CUDA-enabled PyTorch build to accelerate Whisper, Demucs, and VoxCPM components [[README.md:168]]().

```bash
# Example for CUDA 12.8
pip install -r requirements-pytorch-cu128.txt
```
Sources: [README.md:173-179](), [requirements-pytorch-cu128.txt:1-1]()

### 3. Frontend Setup
The frontend is located in `apps/web`. Install the dependencies using `npm`.

```bash
npm --prefix apps/web install
```
Sources: [README.md:145-161]()

## Environment Configuration

Configuration is managed via a `.env` file in the root directory. This file controls compute devices, API keys for translation, and storage paths.

1. Copy the example file: `cp env.txt.example .env` [[README.md:195-201]]().
2. Key variables include:
   - `DEVICE`: Set to `cuda`, `mps`, or `cpu` [[.env.example:9]]().
   - `OPENAI_API_KEY`: Required for the translation stage [[.env.example:22]]().
   - `WORKFOLDER`: Directory for task artifacts [[.env.example:2]]().

For a detailed breakdown of all available variables and how the system resolves hardware devices, see:
- **[Environment Configuration](#3.1)**: Detailed variable definitions and proxy settings.
- **[Runtime Device Management](#3.2)**: Logic for CUDA/MPS detection and Whisper/Demucs device overrides.

Sources: [.env.example:1-43](), [backend/app/devices.py:112-142]()

## Starting the Services

You must run both the backend FastAPI server and the frontend Next.js development server.

### Start Backend (Uvicorn)
The backend runs on port `8000` by default.
```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```
Sources: [README.md:234](), [package.json:6]()

### Start Frontend (Next.js)
The frontend runs on port `3000` and proxies requests to the backend.
```bash
npm --prefix apps/web run dev
```
Sources: [README.md:240](), [package.json:7]()

### Service Interaction
```mermaid
sequenceDiagram
    participant Browser as "User Browser (Port 3000)"
    participant Next as "Next.js Frontend"
    participant FastAPI as "FastAPI Backend (Port 8000)"
    
    Browser->>Next: Load UI
    Next->>FastAPI: Proxy /api requests
    FastAPI-->>Next: Task Status / JSON
    Next-->>Browser: Render Dashboard
```
Sources: [README.md:257-261](), [package.json:6-7]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [backend/app/config.py](backend/app/config.py)
- [backend/app/devices.py](backend/app/devices.py)
- [backend/app/runtime_checks.py](backend/app/runtime_checks.py)
- [backend/tests/test_devices.py](backend/tests/test_devices.py)
- [backend/tests/test_runtime_checks.py](backend/tests/test_runtime_checks.py)
- [env.txt.example](env.txt.example)

</details>



The YouDub-webui environment is configured primarily through a `.env` file located at the project root. This configuration manages filesystem paths, compute device allocation for AI models, external API credentials, and network proxy settings. The backend utilizes `python-dotenv` to load these variables into the process environment during startup [[backend/app/config.py:6-8]]().

## Configuration Files
Users can initialize their environment by copying `.env.example` or `env.txt.example` to a file named `.env`.
*   `.env.example`: Provides a comprehensive template of all available keys [[.env.example:1-43]]().
*   `env.txt.example`: An alternative template for local editing [[env.txt.example:1-24]]().

## Filesystem and Path Settings
These variables define where the system stores intermediate artifacts, downloaded models, and logs.

| Variable | Default | Description |
| :--- | :--- | :--- |
| `WORKFOLDER` | `./workfolder` | Directory for task-specific artifacts (audio, video, JSON transcripts) [[backend/app/config.py:15-15]](). |
| `MODEL_CACHE_DIR`| `./data/modelscope` | Storage for downloaded weights (Whisper, FunASR, VoxCPM) [[backend/app/config.py:17-17]](). |
| `FFMPEG_PATH` | `ffmpeg` | Explicit path to the FFmpeg executable if not in system PATH [[backend/app/config.py:44-45]](). |
| `FFPROBE_PATH` | `ffprobe` | Explicit path to the ffprobe executable if not in system PATH [[backend/app/config.py:48-49]](). |

Sources: [[backend/app/config.py:10-25]](), [[.env.example:1-15]]()

## Compute Device Management
YouDub-webui implements a sophisticated device resolution logic to handle heterogeneous hardware (NVIDIA GPUs, Apple Silicon, or CPUs).

### Global and Component Overrides
The system allows for a global `DEVICE` setting with optional overrides for specific pipeline stages.
*   **`DEVICE`**: The default fallback for all components (default: `cuda`) [[backend/app/config.py:28-32]]().
*   **`DEMUCS_DEVICE`**: Overrides `DEVICE` specifically for the audio separation stage [[backend/app/devices.py:41-45]]().
*   **`WHISPER_DEVICE`**: Overrides `DEVICE` specifically for the speech recognition stage [[backend/app/devices.py:41-45]]().

### Device Selection Logic
The function `resolve_device(component)` determines the actual hardware used [[backend/app/devices.py:112-142]]().

1.  **Auto-detection**: If a device is set to `auto`, the system checks for `torch.cuda.is_available()`, then `mps` availability, falling back to `cpu` [[backend/app/devices.py:91-101]]().
2.  **Whisper/MPS Constraint**: If `WHISPER_DEVICE` (or the global `DEVICE`) resolves to `mps`, it is automatically forced to `cpu`. This is because Whisper word timestamps require `float64 DTW` operations, which are currently unsupported by the MPS backend [[backend/app/devices.py:128-135]]().
3.  **VoxCPM Unmanaged**: VoxCPM2 uses its own internal library-level auto-detection and is marked as `managed=False` in the `DeviceResolution` dataclass [[backend/app/devices.py:116-124]]().

### Device Resolution Data Flow
The following diagram illustrates how the `DeviceResolution` entity is constructed from environment variables.

**Device Resolution Flow**
```mermaid
graph TD
    ENV_VAR["Environment Variables (.env)"] --> CONFIG_FUNC["config.py: device()"]
    CONFIG_FUNC --> RESOLVE["devices.py: resolve_device(component)"]
    
    subgraph "Resolution Logic"
        CHECK_OVERRIDE["Check Component Override (e.g., WHISPER_DEVICE)"]
        FALLBACK["Fallback to DEVICE"]
        AUTO_DET["Auto-detection (Torch Check)"]
        WHISPER_FIX["Whisper MPS-to-CPU Fallback"]
    end
    
    RESOLVE --> CHECK_OVERRIDE
    CHECK_OVERRIDE -- "Not Set" --> FALLBACK
    RESOLVE -- "If 'auto'" --> AUTO_DET
    RESOLVE -- "If component='whisper' & device='mps'" --> WHISPER_FIX
    
    WHISPER_FIX --> D_RES["DeviceResolution Object"]
    AUTO_DET --> D_RES
    FALLBACK --> D_RES
```
Sources: [[backend/app/devices.py:1-142]](), [[backend/app/config.py:28-32]]()

## External Services and AI Models

### OpenAI-Compatible Translation
The translation stage requires an LLM API. Settings are retrieved via `openai_defaults()` [[backend/app/config.py:35-41]]().

*   **`OPENAI_BASE_URL`**: The endpoint for the translation API (e.g., OpenAI, DeepSeek, or local Ollama) [[.env.example:21-21]]().
*   **`OPENAI_API_KEY`**: Your API authentication key [[.env.example:22-22]]().
*   **`OPENAI_MODEL`**: The model ID (e.g., `gpt-4o-mini`) [[.env.example:23-23]]().
*   **`OPENAI_TRANSLATE_CONCURRENCY`**: Number of parallel translation requests (default: 50) [[env.txt.example:16-16]]().

### ASR and TTS Models
*   **`FUNASR_MODEL`**: Model ID for FunASR (default: `iic/SenseVoiceSmall`) [[.env.example:26-26]]().
*   **`VOXCPM_MODEL`**: Model ID for VoxCPM2 (default: `OpenBMB/VoxCPM2`) [[.env.example:30-30]]().
*   **`VOXCPM_CFG_VALUE`**: Classifier-Free Guidance value (default: 2.0) [[.env.example:33-33]]().
*   **`VOXCPM_INFERENCE_TIMESTEPS`**: Number of diffusion steps (default: 10) [[.env.example:34-34]]().

Sources: [[backend/app/config.py:35-41]](), [[.env.example:20-36]]()

## Network and Proxy Settings
These settings control how the system interacts with external content and APIs.

| Variable | Description |
| :--- | :--- |
| `HTTP_PROXY` | Used by `httpx` and OpenAI SDK for API calls [[.env.example:39-39]](). |
| `NO_PROXY` | Comma-separated hosts to bypass proxy (e.g., `localhost`) [[.env.example:42-42]](). |
| `YTDLP_PROXY_PORT` | Specific port for `yt-dlp` proxying, often used to bypass regional blocks on YouTube/Bilibili [[env.txt.example:17-17]](). |
| `CORS_ALLOW_ORIGINS` | Comma-separated list of allowed origins for the FastAPI backend [[.env.example:4-4]](). |

Sources: [[.env.example:37-43]](), [[backend/app/config.py:52-55]]()

## Implementation Details: Runtime Validation
Upon startup, the backend performs a series of checks via `validate_runtime_device()` [[backend/app/runtime_checks.py:6-10]]() to ensure the configured hardware is actually accessible to the PyTorch runtime.

**Runtime Validation Logic**
```mermaid
graph TD
    START["validate_runtime_device()"] --> LOOP["For component in MANAGED_COMPONENTS"]
    LOOP --> RESOLVE["resolve_device(component)"]
    RESOLVE --> VALIDATE["validate_device_available(selected, setting_name)"]
    
    subgraph "Validation Checks"
        IS_CPU["Is CPU? (Pass)"]
        CHECK_TORCH["Check PyTorch Installed"]
        CHECK_CUDA["If CUDA: Check is_available() & Device Count"]
        CHECK_MPS["If MPS: Check is_built() & is_available()"]
    end
    
    VALIDATE --> IS_CPU
    VALIDATE --> CHECK_TORCH
    CHECK_TORCH -- "Success" --> CHECK_CUDA
    CHECK_TORCH -- "Success" --> CHECK_MPS
    
    CHECK_CUDA -- "Failure" --> ERR["RuntimeError + CUDA_INSTALL_HINT"]
    CHECK_MPS -- "Failure" --> ERR
```
Sources: [[backend/app/runtime_checks.py:1-10]](), [[backend/app/devices.py:145-185]](), [[backend/tests/test_runtime_checks.py:34-83]]()

---

# Page: Runtime Device Management

# Runtime Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/config.py](backend/app/config.py)
- [backend/app/devices.py](backend/app/devices.py)
- [backend/app/runtime_checks.py](backend/app/runtime_checks.py)
- [backend/tests/test_devices.py](backend/tests/test_devices.py)
- [backend/tests/test_runtime_checks.py](backend/tests/test_runtime_checks.py)

</details>



The YouDub-webui system utilizes a sophisticated device resolution and validation layer to ensure that compute-intensive components like **Demucs** (audio separation) and **Whisper** (ASR) utilize the best available hardware (CUDA, MPS, or CPU). This system handles environment-based overrides, automatic hardware detection, and hardware-specific limitations such as Whisper's incompatibility with MPS for specific tasks.

## Device Resolution Logic

Device selection is managed through a tiered priority system. The application first checks for component-specific environment variables, then falls back to a global `DEVICE` setting, and finally performs auto-detection if "auto" is specified.

### The DeviceResolution Dataclass
The core of this system is the `DeviceResolution` dataclass, which tracks the intent versus the actual outcome of device selection for a specific component.

| Field | Description |
| :--- | :--- |
| `component` | The name of the component (e.g., "demucs", "whisper"). |
| `configured` | The raw string value from environment variables. |
| `selected` | The final resolved device string (e.g., "cuda:0", "cpu"). |
| `setting_name` | The name of the environment variable that provided the configuration. |
| `managed` | Boolean indicating if the app controls this device (False for `voxcpm`). |
| `reason` | A string explaining why a fallback occurred (e.g., MPS to CPU for Whisper). |

**Sources:** [backend/app/devices.py:20-28]()

### Resolution Workflow
The `resolve_device` function follows these steps to determine the execution device:

1.  **Override Check**: It looks for `{COMPONENT}_DEVICE` in the environment. If not found, it defaults to the global `DEVICE` or `CUDA_DEVICE` setting [backend/app/devices.py:40-46](), [backend/app/config.py:28-32]().
2.  **Auto-Detection**: If the configured value is `auto`, the system attempts to load PyTorch and checks `torch.cuda.is_available()` followed by `mps.is_available()`. It falls back to `cpu` if no accelerators are found [backend/app/devices.py:91-102]().
3.  **Component Constraints**: Specific logic is applied based on component limitations. For example, **Whisper** is forced to `cpu` if `mps` is selected because Whisper's word-level timestamp generation requires `float64 DTW` operations, which are currently unsupported on the MPS backend [backend/app/devices.py:128-135]().
4.  **Management Status**: Components like `voxcpm` are marked as `managed=False` because their upstream packages handle device selection internally [backend/app/devices.py:116-124]().

**Device Resolution Flow**
```mermaid
graph TD
    Start["Start resolve_device(component)"] --> CheckEnv["Check {COMPONENT}_DEVICE or DEVICE"]
    CheckEnv --> IsAuto{Is value 'auto'?}
    
    IsAuto -- "Yes" --> Detect["_auto_device(): Check CUDA -> MPS -> CPU"]
    IsAuto -- "No" --> ValidateKind["Validate device_type (cpu/cuda/mps)"]
    
    Detect --> ComponentLogic["Apply Component-Specific Rules"]
    ValidateKind --> ComponentLogic
    
    ComponentLogic --> IsWhisperMPS{Whisper on MPS?}
    IsWhisperMPS -- "Yes" --> ForceCPU["Set selected='cpu' (Reason: float64 DTW)"]
    IsWhisperMPS -- "No" --> Finalize["Return DeviceResolution"]
    ForceCPU --> Finalize
```
**Sources:** [backend/app/devices.py:112-142]()

## Runtime Validation

Before the pipeline starts, the system performs a validation pass via `validate_runtime_device()` to ensure the environment actually supports the resolved devices.

### Validation Checks
The `validate_device_available` function performs the following checks:
*   **PyTorch Installation**: Ensures PyTorch is importable if a GPU device is requested [backend/app/devices.py:150-156]().
*   **CUDA Availability**: If `cuda` is selected, it verifies `torch.cuda.is_available()`. If validation fails, it provides a helpful `CUDA_INSTALL_HINT` suggesting specific `requirements-pytorch-cuXXX.txt` files [backend/app/devices.py:158-166]().
*   **Device Indexing**: For configurations like `cuda:1`, it verifies that `torch.cuda.device_count()` is sufficient [backend/app/devices.py:168-173]().
*   **MPS Support**: For `mps`, it checks both `mps.is_built()` and `mps.is_available()`. It also restricts indices to `mps:0` as higher indices are not supported [backend/app/devices.py:70-71](), [backend/app/devices.py:176-184]().

**Code Entity Relationship: Validation**
```mermaid
graph LR
    subgraph "app.runtime_checks"
        RTC["validate_runtime_device()"]
    end

    subgraph "app.devices"
        DR["resolve_device()"]
        VDA["validate_device_available()"]
        LT["_load_torch()"]
    end

    RTC --> DR
    RTC --> VDA
    VDA --> LT
```
**Sources:** [backend/app/runtime_checks.py:6-10](), [backend/app/devices.py:145-184]()

## Component Specifics

### Demucs
Demucs is a "managed" component. It supports `cuda`, `mps`, and `cpu`. The system will attempt to run Demucs on the highest performing available hardware detected or configured.

### Whisper
Whisper is "managed" but has a hard override for MPS.
*   **Constraint**: Whisper word timestamps use `float64` Dynamic Time Warping (DTW).
*   **Result**: If a user sets `DEVICE=mps`, `resolve_device("whisper")` will return `selected="cpu"` with a reason string [backend/app/devices.py:134-135]().

### VoxCPM
VoxCPM is "unmanaged" by the YouDub device resolution logic.
*   **Reason**: The upstream package for VoxCPM (inference via ModelScope/FunASR) implements its own device selection logic.
*   **Resolution**: The `selected` field is set to `library-auto` to indicate the app is not explicitly passing a device handle to this component [backend/app/devices.py:116-124]().

## Configuration Summary

The `device_plan_summary()` function provides a human-readable string of the final hardware allocation, which is typically logged at startup.

| Component | Default Logic | MPS Behavior |
| :--- | :--- | :--- |
| **Demucs** | Follows `DEVICE` | Runs on `mps` |
| **Whisper** | Follows `DEVICE` | **Fallback to `cpu`** |
| **VoxCPM** | Library Internal | Library Internal |

**Sources:** [backend/app/devices.py:186-197](), [backend/tests/test_devices.py:70-77]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/src/app/layout.tsx](apps/web/src/app/layout.tsx)
- [apps/web/src/app/page.tsx](apps/web/src/app/page.tsx)
- [apps/web/src/app/tasks/[id]/page.tsx](apps/web/src/app/tasks/[id]/page.tsx)
- [apps/web/src/components/settings-dialog.tsx](apps/web/src/components/settings-dialog.tsx)
- [apps/web/src/components/ui/dialog.tsx](apps/web/src/components/ui/dialog.tsx)
- [apps/web/src/lib/api.ts](apps/web/src/lib/api.ts)
- [apps/web/src/lib/i18n.tsx](apps/web/src/lib/i18n.tsx)

</details>



This document details the Next.js web interface of YouDub-webui, explaining its structure, components, and how to use the available functions. The interface provides a modern, responsive dashboard for managing automated video translation tasks, monitoring progress, and configuring system settings.

## Interface Overview

The YouDub-webui user interface is built using Next.js with the App Router [apps/web/src/app/layout.tsx:1-37](). It communicates with the FastAPI backend via a REST API proxy configured in `next.config.ts` [apps/web/next.config.ts:13-20](). The UI is organized into three main areas: the Task Dashboard (Home), the Task Detail page, and the Settings Dialog.

```mermaid
graph TD
    subgraph "Next.js Frontend (App Router)"
        A["RootLayout (layout.tsx)"]
        A --> B["Home Page (page.tsx)"]
        A --> C["Task Detail Page (tasks/[id]/page.tsx)"]
        B --> D["Settings Dialog (settings-dialog.tsx)"]
    end

    subgraph "API Layer (lib/api.ts)"
        E["Task Management API"]
        F["Settings API"]
        G["Artifact API"]
    end

    B & C --> E
    D --> F
    C --> G
```

Sources: [apps/web/src/app/layout.tsx:1-37](), [apps/web/src/app/page.tsx:56-121](), [apps/web/src/app/tasks/[id]/page.tsx:83-162](), [apps/web/src/lib/api.ts:66-209]()

## Task Submission and Management

The Home page [apps/web/src/app/page.tsx:56]() serves as the primary entry point for creating new translation tasks.

### Submitting URLs
Users can submit video URLs from supported platforms. The interface performs basic validation and source detection:
*   **YouTube**: Targeted for English to Chinese translation [apps/web/src/app/page.tsx:140-148]().
*   **Bilibili**: Targeted for Chinese to English translation [apps/web/src/app/page.tsx:149-158]().

### Uploading Local Videos
The interface supports direct file uploads [apps/web/src/app/page.tsx:161-170](). When uploading a local file, users must manually select the translation direction (`en-zh` or `zh-en`) via a dropdown menu [apps/web/src/app/page.tsx:171-186]().

### Data Flow: Submission to Backend
The following diagram maps the UI interaction to the `api.ts` functions and backend routes:

```mermaid
sequenceDiagram
    participant User
    participant Page as "Home (page.tsx)"
    participant API as "api.ts"
    participant Backend as "FastAPI Backend"

    User->>Page: Enter URL / Select File
    User->>Page: Click "Create Task"
    
    alt is URL
        Page->>API: createTask(url)
        API->>Backend: POST /api/tasks
    else is Local File
        Page->>API: uploadLocalTask(file, direction)
        API->>Backend: POST /api/tasks/upload
    end
    
    Backend-->>API: Task Object
    API-->>Page: Task Object
    Page->>User: Redirect to /tasks/[id]
```

Sources: [apps/web/src/app/page.tsx:98-121](), [apps/web/src/lib/api.ts:130-152]()

## Task Monitoring and Control

The Task Detail page [apps/web/src/app/tasks/[id]/page.tsx:83]() provides granular control and real-time monitoring of a specific task's lifecycle.

### Progress Monitoring
*   **Polling**: The page polls the backend every 2000ms using `getTask(id)` and `getTaskLog(id)` [apps/web/src/app/tasks/[id]/page.tsx:142-162]().
*   **Stage Tracking**: Each of the 9 pipeline stages (Download, Demucs, Whisper, etc.) is displayed with its current status icon (pending, running, succeeded, failed) [apps/web/src/app/tasks/[id]/page.tsx:52-57]().
*   **Logs**: A real-time log viewer displays the raw output from the `PipelineRunner` [apps/web/src/app/tasks/[id]/page.tsx:288-294]().

### Task Controls
The UI provides actions based on the current `TaskStatus`:
*   **Resume**: Available for failed tasks. It calls `resumeTask(id)` [apps/web/src/lib/api.ts:126-128](), allowing the pipeline to restart from the last successful stage using cached artifacts [apps/web/src/app/tasks/[id]/page.tsx:126-137]().
*   **Rerun**: Available for non-running tasks. It calls `rerunTask(id)` [apps/web/src/lib/api.ts:122-124](), which wipes the session directory and restarts from scratch [apps/web/src/app/tasks/[id]/page.tsx:111-124]().
*   **Delete**: Removes the task record and all local artifacts [apps/web/src/app/tasks/[id]/page.tsx:99-109]().

### Result Download
Once a task reaches the `succeeded` status, a video player appears, and a download button is enabled [apps/web/src/app/tasks/[id]/page.tsx:244-266](). The download link uses the `?download=1` query parameter to trigger a file attachment response from the backend [apps/web/src/lib/api.ts:207-209]().

Sources: [apps/web/src/app/tasks/[id]/page.tsx:52-162](), [apps/web/src/lib/api.ts:114-128]()

## Settings Management

The `SettingsDialog` component [apps/web/src/components/settings-dialog.tsx:64]() manages global runtime configuration persisted on the backend.

| Setting | Code Entity | Description |
| :--- | :--- | :--- |
| **YouTube Cookie** | `cookie` | Netscape format cookies for age-restricted or member-only videos [apps/web/src/components/settings-dialog.tsx:196-210](). |
| **OpenAI Base URL** | `baseUrl` | The endpoint for the translation LLM [apps/web/src/components/settings-dialog.tsx:226-231](). |
| **OpenAI API Key** | `apiKey` | Masked in the UI for security (`********`) [apps/web/src/components/settings-dialog.tsx:46](). |
| **Model Selection** | `model` | Dynamic list fetched from the provider via `getOpenAIModels` [apps/web/src/components/settings-dialog.tsx:139-159](). |
| **Concurrency** | `translateConcurrency` | Controls parallel requests during the translation stage [apps/web/src/components/settings-dialog.tsx:275-283](). |
| **Proxy Port** | `proxyPort` | Port for `yt-dlp` to bypass regional restrictions [apps/web/src/components/settings-dialog.tsx:285-290](). |

### Localization (i18n)
The UI supports English (`en`) and Simplified Chinese (`zh`) [apps/web/src/lib/i18n.tsx:5-12](). Language state is managed via `LanguageProvider` and persisted in `localStorage` [apps/web/src/lib/i18n.tsx:3-36]().

Sources: [apps/web/src/components/settings-dialog.tsx:37-160](), [apps/web/src/lib/api.ts:165-201](), [apps/web/src/lib/i18n.tsx:1-140]()

---

# Page: Pipeline Overview

# Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/pipeline.py](backend/app/pipeline.py)
- [backend/app/stages.py](backend/app/stages.py)
- [backend/tests/test_pipeline.py](backend/tests/test_pipeline.py)

</details>



## Purpose and Scope

This document provides a technical overview of the video processing pipeline in `YouDub-webui`. The pipeline automates the transformation of source videos (YouTube, Bilibili, or local uploads) into dubbed versions in a target language. It is orchestrated by the `PipelineRunner` class, which manages state transitions across nine distinct stages, handles artifact caching, and ensures process persistence via a SQLite backend.

## Pipeline Architecture

The pipeline follows a strictly sequential execution model. Each stage produces specific files (artifacts) stored in a dedicated session directory.

### Pipeline Stage Sequence

The sequence of stages is defined in `backend/app/stages.py`.

```mermaid
graph TD
    S1["[download]<br/>Video Download"] --> S2["[separate]<br/>Demucs Audio Separation"]
    S2 --> S3["[asr]<br/>Whisper Transcription"]
    S3 --> S4["[asr_fix]<br/>Sentence Re-segmentation"]
    S4 --> S5["[translate]<br/>LLM Translation"]
    S5 --> S6["[split_audio]<br/>Vocal Segmenting"]
    S6 --> S7["[tts]<br/>VoxCPM Voice Synthesis"]
    S7 --> S8["[merge_audio]<br/>Audio Stretching & Mixing"]
    S8 --> S9["[merge_video]<br/>FFmpeg Video Assembly"]
```

Sources: [backend/app/stages.py:12-22](), [backend/app/pipeline.py:60-70]()

### Code Entity Mapping: Pipeline Orchestration

The `PipelineRunner` coordinates the transition between the high-level logic and specific code entities.

```mermaid
flowchart LR
    subgraph "Orchestration Layer"
        PR["PipelineRunner"]
        PA["PipelineArtifacts"]
    end

    subgraph "Execution Logic"
        RS["_run_stage()"]
        RC["_restore_cached_stage()"]
    end

    subgraph "Persistence"
        DB[("database.py")]
        FS["Session Directory"]
    end

    PR --> RS
    RS --> DB
    RS --> RC
    RC --> FS
    PA -.-> FS
```

Sources: [backend/app/pipeline.py:19-31](), [backend/app/pipeline.py:55-70](), [backend/app/pipeline.py:141-170]()

## Pipeline Orchestration

The `PipelineRunner` class is the central engine for task execution. It is initialized with a `task_id` and maintains an internal `PipelineArtifacts` dataclass to track file paths generated during the run.

### PipelineArtifacts
The `PipelineArtifacts` dataclass stores `Path` objects for all intermediate and final files, such as `video_file`, `vocals_file`, `asr_json`, and the `final_video`.

Sources: [backend/app/pipeline.py:18-31]()

### Caching and Resume Mechanism
The pipeline supports resuming from the last successful stage. 
1. **Status Check**: Before running a stage, `_run_stage` checks the database for a `"succeeded"` status. [backend/app/pipeline.py:142-147]()
2. **Artifact Restoration**: If a stage is cached, `_restore_cached_stage` verifies that the physical files exist in the session directory and populates the `PipelineArtifacts` object. [backend/app/pipeline.py:171-213]()
3. **Validation**: If a stage is marked as successful in the DB but the files are missing from disk, the pipeline raises a `RuntimeError` and marks the task as failed. [backend/app/pipeline.py:172-178]()

### Session Directory Structure
All processing occurs within a unique session directory inside the `WORKFOLDER`.

| Directory/File | Description |
| :--- | :--- |
| `media/video_source.mp4` | Original downloaded video. |
| `media/audio_vocals.wav` | Isolated vocal track from Demucs. |
| `metadata/asr.json` | Raw Whisper transcription. |
| `metadata/translation.json` | Translated segments. |
| `segments/tts/` | Individual synthesized audio clips. |
| `media/video_final.mp4` | The final dubbed output. |

Sources: [backend/app/pipeline.py:181-213](), [backend/tests/test_pipeline.py:19-35]()

## Pipeline Stages Detail

### 1. Video Download ([Video Download](#5.1))
Detects the source platform and uses `yt-dlp` to fetch the video and metadata. Local uploads use a `local://` URI scheme.
Sources: [backend/app/pipeline.py:221-236]()

### 2. Audio Separation ([Audio Separation](#5.2))
Uses the Demucs `htdemucs_ft` model to split the audio into `vocals` and `bgm`.
Sources: [backend/app/pipeline.py:238-251]()

### 3. Speech Recognition ([Speech Recognition](#5.3))
Utilizes Whisper (defaulting to `large-v3-turbo`) to generate a word-level timestamped transcript.
Sources: [backend/app/pipeline.py:253-261]()

### 4. Sentence Fixer ([Speech Recognition](#5.3))
The `asr_sentence_fixer` re-segments the raw Whisper output into grammatically correct sentences suitable for translation.
Sources: [backend/app/pipeline.py:263-271]()

### 5. Translation ([Translation](#5.4))
Sends the fixed transcript to an OpenAI-compatible API. It includes a preprocessing step for context (summarization) and handles parallel batch requests.
Sources: [backend/app/pipeline.py:273-289]()

### 6. Audio Splitting ([Text-to-Speech](#5.5))
Slices the original vocal track into segments based on the ASR timestamps to provide reference audio for TTS voice cloning.
Sources: [backend/app/pipeline.py:291-301]()

### 7. Text-to-Speech ([Text-to-Speech](#5.5))
Uses `VoxCPM2` to synthesize the translated text. It uses the segments from the previous step as voice cloning references.
Sources: [backend/app/pipeline.py:303-317]()

### 8. Audio Merging ([Video Synthesis](#5.6))
Stretches synthesized TTS audio to match original durations and mixes it with the background music (BGM) using `audiostretchy`.
Sources: [backend/app/pipeline.py:319-335]()

### 9. Video Synthesis ([Video Synthesis](#5.6))
The final assembly stage using FFmpeg. It combines the new audio track with the original video and burns in the translated subtitles.
Sources: [backend/app/pipeline.py:337-353]()

## Progress and Logging
The `PipelineRunner` provides real-time updates to the UI:
- **`stage_progress`**: Throttles database updates to at most once every 2 seconds to avoid overhead, unless the progress is 100%. [backend/app/pipeline.py:121-132]()
- **`log`**: Appends timestamped messages to a dedicated log file for each task. [backend/app/pipeline.py:34-41]()

Sources: [backend/app/pipeline.py:34-41](), [backend/app/pipeline.py:121-132]()

---

# Page: Video Download

# Video Download

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/adapters/local_video.py](backend/app/adapters/local_video.py)
- [backend/app/adapters/openai_client.py](backend/app/adapters/openai_client.py)
- [backend/app/adapters/ytdlp.py](backend/app/adapters/ytdlp.py)
- [backend/app/sources.py](backend/app/sources.py)
- [backend/app/youtube.py](backend/app/youtube.py)
- [backend/tests/test_local_video.py](backend/tests/test_local_video.py)
- [backend/tests/test_youtube.py](backend/tests/test_youtube.py)
- [backend/tests/test_ytdlp.py](backend/tests/test_ytdlp.py)

</details>



## Purpose and Scope

The Video Download component is the primary entry point of the YouDub-webui pipeline. It is responsible for retrieving video content from external platforms (YouTube, Bilibili) or importing locally uploaded files. This module handles source detection, authentication via cookies, proxy routing, and the standardization of video formats (MP4) and metadata storage to ensure a consistent environment for subsequent processing stages like Audio Separation and ASR.

## System Overview

The system uses `yt-dlp` for external downloads and `ffmpeg` for processing local uploads. It maps incoming URLs to specific `SourceConfig` definitions to determine the required handling logic.

### Natural Language to Code Entity Mapping

The following diagram maps high-level concepts to the specific code entities that implement them.

```mermaid
flowchart TD
    subgraph "Input Space"
        URL["Video URL / local:// URI"]
    end

    subgraph "Logic Space (backend/app/)"
        DET["detect_source()"]:::func
        EXT["extract_video_id()"]:::func
        YDL["download_video()"]:::func
        LOC["import_local_video()"]:::func
    end

    subgraph "Configuration & Adapters"
        SRC["SOURCES (list of SourceConfig)"]:::data
        ADAP_YDL["adapters/ytdlp.py"]:::file
        ADAP_LOC["adapters/local_video.py"]:::file
    end

    URL --> DET
    DET --> SRC
    SRC --> EXT
    EXT --> YDL
    EXT --> LOC
    
    YDL --> ADAP_YDL
    LOC --> ADAP_LOC

    classDef func stroke-dasharray: 5 5
    classDef data font-weight:bold
    classDef file font-style:italic
```

Sources: [backend/app/sources.py:38-79](), [backend/app/youtube.py:49-55](), [backend/app/adapters/ytdlp.py:128-158](), [backend/app/adapters/local_video.py:78-111]()

## Source Detection and Configuration

Every URL submitted to the system is passed through `detect_source` [backend/app/sources.py:74-79](), which iterates through the `SOURCES` registry [backend/app/sources.py:38-71]().

### Supported Sources

| Source Name | Match Logic | Proxy | Cookie File | Default ASR |
| :--- | :--- | :--- | :--- | :--- |
| `youtube` | `is_youtube_url` | Yes | `youtube.txt` | `en` |
| `bilibili` | `is_bilibili_url` | No | `bilibili.txt` | `zh` |
| `local` (en-zh) | `is_local_en_to_zh_url` | No | None | `en` |
| `local` (zh-en) | `is_local_zh_to_en_url` | No | None | `zh` |

Sources: [backend/app/sources.py:38-71](), [backend/app/youtube.py:57-95]()

## YouTube and Bilibili Downloads

External downloads are handled by the `yt-dlp` adapter. It implements a retry mechanism across multiple format candidates to ensure the best available quality is retrieved.

### Data Flow: External Download

```mermaid
sequenceDiagram
    participant P as PipelineRunner
    participant Y as adapters/ytdlp.py
    participant D as yt_dlp.YoutubeDL
    participant FS as File System

    P->>Y: download_video(url, workfolder, source)
    Y->>Y: _ensure_cookie(source)
    Y->>D: extract_info(url, download=False)
    D-->>Y: info_dict
    Y->>Y: _session_path(workfolder, info)
    Y->>FS: Write metadata/ytdlp_info.json
    Y->>Y: _download_with_format_candidates()
    loop Format Candidates
        Y->>D: download([url])
        Note over D: Tries 1080p, then best, then bv*+ba
    end
    Y-->>P: session_path, info_dict
```

Sources: [backend/app/adapters/ytdlp.py:102-126](), [backend/app/adapters/ytdlp.py:128-158]()

### Proxy and Cookie Management
- **Proxy Priority**: The system first checks for a `proxy_port` provided in settings. If empty, it falls back to system environment variables `HTTP_PROXY` or `http_proxy` [backend/app/adapters/ytdlp.py:48-51]().
- **Bilibili Anonymous Auth**: If a Bilibili cookie is missing, `_bootstrap_bilibili_cookie` performs a HEAD request to generate an anonymous session cookie to bypass basic bot detection [backend/app/adapters/ytdlp.py:31-45]().
- **YouTube Cookies**: Uses the `youtube.txt` file in the cookie directory if it exists [backend/app/adapters/ytdlp.py:71-73]().

## Local Video Uploads

Local videos are handled via a custom `local://` URI scheme. The format is `local://upload/{task_id}?direction={en-zh|zh-en}&filename={name}` [backend/app/youtube.py:68-87]().

### Processing Logic
1. **File Retrieval**: Locates the file in the `_uploads/{task_id}` directory [backend/app/adapters/local_video.py:15-16]().
2. **Transcoding**: Since local uploads may be in various containers (MOV, MKV, etc.), the system uses `ffmpeg` to transcode them to a standardized MP4 format (`libx264` video, `aac` audio) [backend/app/adapters/local_video.py:51-75]().
3. **Metadata Generation**: Creates a `local_info.json` mimicking the structure of `yt-dlp` info to maintain pipeline compatibility [backend/app/adapters/local_video.py:92-102]().

Sources: [backend/app/adapters/local_video.py:78-111](), [backend/app/youtube.py:85-87]()

## Storage and Metadata

Downloaded artifacts are stored in a session directory structured by uploader and title.

### Directory Structure
```text
{WORKFOLDER}/
├── {Uploader}/
│   └── {Title}__{VideoID}/
│       ├── media/
│       │   └── video_source.mp4   # The standardized source video
│       └── metadata/
│           └── ytdlp_info.json    # Full metadata from platform
└── local/
    └── {Title}__{TaskID}/
        ├── media/
        │   └── video_source.mp4
        └── metadata/
            └── local_info.json
```

### Key Metadata Fields
The system sanitizes and stores the following in `ytdlp_info.json` or `local_info.json`:
- `id`: The unique identifier (YouTube ID, Bilibili BV, or Task ID).
- `title`: The video title (sanitized for file system safety) [backend/app/adapters/ytdlp.py:85]().
- `uploader`: The channel or user name [backend/app/adapters/ytdlp.py:84]().
- `webpage_url`: The original source URL.

Sources: [backend/app/adapters/ytdlp.py:83-87](), [backend/app/adapters/ytdlp.py:140-148](), [backend/app/adapters/local_video.py:46-48](), [backend/app/adapters/local_video.py:92-102]()

---

# Page: Audio Separation

# Audio Separation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [backend/app/adapters/demucs.py](backend/app/adapters/demucs.py)
- [backend/app/adapters/voxcpm.py](backend/app/adapters/voxcpm.py)
- [backend/tests/test_demucs_adapter.py](backend/tests/test_demucs_adapter.py)

</details>



## Purpose and Scope

This document details the Audio Separation component of the YouDub-webui system. This stage is responsible for isolating human speech (vocals) from background elements (music, noise, sound effects) using the Demucs neural network. High-quality separation is critical for clean speech recognition in the ASR stage and for maintaining high-fidelity background tracks during final video synthesis.

## Overview

Audio separation in YouDub-webui is implemented via the `separate_audio` adapter. It utilizes the `htdemucs_ft` model from the Demucs library, which is integrated into the project as a git submodule. The process transforms a source video file into two distinct WAV files: `audio_vocals.wav` and `audio_bgm.wav`.

```mermaid
flowchart TD
    Video["video_file (Path)"] --> Adapter["separate_audio()"]
    subgraph "backend/app/adapters/demucs.py"
        Adapter --> Submodule["demucs.api.Separator"]
        Submodule --> HTDemucs["htdemucs_ft Model"]
    end
    HTDemucs --> Stems["Separated Stems"]
    Stems --> Vocals["audio_vocals.wav"]
    Stems --> BGM["audio_bgm.wav (All non-vocal stems)"]
```

Sources: [backend/app/adapters/demucs.py:27-31](), [backend/app/adapters/demucs.py:51-58](), [backend/app/adapters/demucs.py:72-81]()

## Implementation Details

### Submodule Integration
Unlike other components that rely on pip packages, Demucs is managed as a git submodule located at `submodule/demucs`. The system dynamically injects this path into `sys.path` at runtime to access the `demucs.api` [backend/app/adapters/demucs.py:32-35]().

### Device Selection
The compute device (CUDA, MPS, or CPU) is resolved through a central utility `resolve_device("demucs")`. This ensures that the audio separation respects global settings while allowing for component-specific overrides [backend/app/adapters/demucs.py:11-12]().

### The Separation Process
The `separate_audio` function follows this execution flow:
1. **Cache Check**: If `audio_vocals.wav` and `audio_bgm.wav` already exist in the session's `media` directory, the function returns immediately [backend/app/adapters/demucs.py:37-41]().
2. **Initialization**: A `demucs.api.Separator` is instantiated with the `htdemucs_ft` model and a fixed `shifts=3` parameter to balance quality and speed [backend/app/adapters/demucs.py:43-57]().
3. **Execution**: The video file is processed. Demucs internally handles the audio extraction from the video container [backend/app/adapters/demucs.py:58]().
4. **Stem Merging**: Demucs typically produces multiple stems (vocals, drums, bass, other). The adapter extracts the `vocals` stem and merges all other stems into a single `bgm` track [backend/app/adapters/demucs.py:60-65]().
5. **Persistence**: The resulting tracks are saved using the separator's native samplerate [backend/app/adapters/demucs.py:67-68]().

## Progress Tracking

Because audio separation can be time-consuming, the adapter implements a sophisticated progress calculation logic. It tracks progress across multiple dimensions: the "bag" of models, random shifts, and the current segment offset.

### Progress Calculation Logic
The function `_demucs_progress` calculates a percentage (0-99) based on the following data provided by the Demucs API:

| Variable | Description |
| :--- | :--- |
| `models` | Total number of models in the ensemble (bag). |
| `model_idx_in_bag` | Current model index being processed. |
| `shifts` | Total number of random shifts configured (default 3). |
| `shift_idx` | Current shift index for the active model. |
| `segment_ratio` | Completion ratio of the current audio segment. |

```mermaid
graph TD
    A["report_progress(info)"] --> B["_demucs_progress()"]
    B --> C["Calculate completed_units"]
    C --> D["completed_units = (model_idx * shifts) + shift_idx + segment_ratio"]
    D --> E["Calculate total_units = models * shifts"]
    E --> F["Return (completed_units / total_units) * 100"]
```

Sources: [backend/app/adapters/demucs.py:15-24](), [backend/app/adapters/demucs.py:45-49]()

## Technical Specifications

| Feature | Specification |
| :--- | :--- |
| **Model Variant** | `htdemucs_ft` (Fine-tuned Hybrid Transformer Demucs) |
| **Input** | Video file (any format supported by Demucs/FFmpeg) |
| **Output Format** | WAV (PCM) |
| **Output Path** | `{session}/media/audio_vocals.wav`, `{session}/media/audio_bgm.wav` |
| **Inference Shifts** | 3 (Hardcoded in adapter) |
| **Submodule Path** | `submodule/demucs` |

## Error Handling and Validation

The adapter performs a critical check for the Demucs submodule. If the submodule is missing or if the user downloaded the source as a ZIP file (which excludes submodules), the system raises a `RuntimeError` with instructions to run `git submodule update --init --recursive` [backend/app/adapters/demucs.py:72-81]().

Tests verify this behavior and ensure the progress logic correctly handles edge cases like zero-length audio or single-model bags [backend/tests/test_demucs_adapter.py:10-43]().

Sources: [backend/app/adapters/demucs.py:72-81](), [backend/tests/test_demucs_adapter.py:10-43]()

---

# Page: Speech Recognition

# Speech Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/adapters/asr_sentence_fixer.py](backend/app/adapters/asr_sentence_fixer.py)
- [backend/app/adapters/whisper_asr.py](backend/app/adapters/whisper_asr.py)
- [backend/tests/test_asr_sentence_fixer.py](backend/tests/test_asr_sentence_fixer.py)
- [backend/tests/test_whisper_asr.py](backend/tests/test_whisper_asr.py)

</details>



This page describes the speech recognition (ASR) subsystem of YouDub-webui. The system utilizes OpenAI's Whisper model to convert vocal audio into text with word-level timestamps. It also includes a post-processing layer to re-segment and pad utterances for cleaner downstream translation and synthesis.

## Overview

The ASR system takes the separated vocal audio (typically produced by the [Audio Separation](5.2) stage) and produces a structured JSON transcript. 

**Key Features:**
- **Whisper-based Transcription**: Uses the `large-v3-turbo` model by default for high-speed, high-accuracy recognition [[backend/app/adapters/whisper_asr.py:46-46]]().
- **Word-Level Timestamps**: Enables precise alignment by tracking the start and end of every individual word [[backend/app/adapters/whisper_asr.py:99-99]]().
- **Sentence Fixing**: Normalizes and pads segments to ensure they are natural sentences suitable for translation [[backend/app/adapters/asr_sentence_fixer.py:66-68]]().

## Architecture and Data Flow

The ASR process is split into two primary adapters: `whisper_asr.py` for raw transcription and `asr_sentence_fixer.py` for refining the output.

### ASR Component Relationship
The following diagram bridges the Natural Language Space to the Code Entity Space.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        A["Vocal Audio File"]
        B["Raw Transcription"]
        C["Refined Sentences"]
    end

    subgraph "Code Entity Space"
        direction TB
        F1["recognize_speech()"]
        F2["_load_model()"]
        F3["fix_asr_sentences()"]
        F4["_apply_padding()"]
        
        M1[("whisper model (large-v3-turbo)")]
        
        F1 --> F2
        F2 -.->|loads| M1
        F1 -->|produces| J1["asr.json"]
        F3 -->|reads| J1
        F3 --> F4
        F4 -->|produces| J2["asr_fixed.json"]
    end

    A --- F1
    B --- J1
    C --- J2
```
Sources: [[backend/app/adapters/whisper_asr.py:39-58]](), [[backend/app/adapters/whisper_asr.py:88-116]](), [[backend/app/adapters/asr_sentence_fixer.py:66-87]]()

## Model Loading and Device Management

The system loads the Whisper model lazily and caches it in memory. It uses the `resolve_device` utility to determine the optimal hardware (CUDA, MPS, or CPU) for the "whisper" component [[backend/app/adapters/whisper_asr.py:47-47]]().

### Automatic Error Recovery
If a model download is interrupted or the cache is corrupted (e.g., a SHA256 checksum error), the system automatically identifies the corrupt file, deletes it, and attempts a re-download [[backend/app/adapters/whisper_asr.py:49-56]]().

| Function | Responsibility |
| :--- | :--- |
| `_load_model` | Global singleton loader for the Whisper model [[backend/app/adapters/whisper_asr.py:39-58]](). |
| `_whisper_cache_file` | Resolves the local path for the downloaded model weights [[backend/app/adapters/whisper_asr.py:15-24]](). |
| `_remove_corrupt_whisper_cache` | Unlinks files that fail checksum validation [[backend/app/adapters/whisper_asr.py:31-36]](). |

Sources: [[backend/app/adapters/whisper_asr.py:15-58]]()

## Transcription Process

The `recognize_speech` function performs the primary transcription. It requests word-level timestamps from Whisper to ensure the highest granularity for timing [[backend/app/adapters/whisper_asr.py:96-101]]().

### Data Transformation
Whisper's raw output is converted from seconds to milliseconds using `_to_ms` [[backend/app/adapters/whisper_asr.py:61-62]]() and structured into a standard payload:

1. **`audio_info`**: Contains the total duration of the input audio in milliseconds [[backend/app/adapters/whisper_asr.py:109-109]]().
2. **`result`**: Contains the full text and a list of `utterances` [[backend/app/adapters/whisper_asr.py:110-113]]().
3. **`utterances`**: Each utterance includes `text`, `start_time`, `end_time`, and a list of `words` with their own individual timestamps [[backend/app/adapters/whisper_asr.py:76-85]]().

Sources: [[backend/app/adapters/whisper_asr.py:61-85]](), [[backend/app/adapters/whisper_asr.py:108-114]]()

## ASR Sentence Fixing

Raw Whisper segments can sometimes be fragmented or lack sufficient "breathing room" for natural-sounding TTS. The `asr_sentence_fixer` module processes the `asr.json` to produce `asr_fixed.json`.

### Normalization and Padding Logic
1. **Normalization**: Removes empty or whitespace-only utterances [[backend/app/adapters/asr_sentence_fixer.py:59-63]]().
2. **Padding**: Adds a `start_pad` (default 100ms) and `end_pad` (default 300ms) to each segment [[backend/app/adapters/asr_sentence_fixer.py:67-67]]().
3. **Collision Avoidance**: The `_start_pad` and `_end_pad` functions ensure that padding does not cause segments to overlap. It maintains a `min_gap` (50ms) between adjacent utterances [[backend/app/adapters/asr_sentence_fixer.py:45-49]]().

### Padding Calculation Flow
```mermaid
flowchart TD
    Start["_apply_padding(utts)"] --> Loop["For each utterance idx"]
    Loop --> CalcStart["_start_pad()"]
    Loop --> CalcEnd["_end_pad()"]
    
    subgraph "Padding Logic"
        CalcStart --> GapCheck{"Gap > total_pad + min_gap?"}
        GapCheck -->|Yes| FullPad["Apply full start_pad"]
        GapCheck -->|No| SharePad["Proportional share of available gap"]
        SharePad --> MidPoint["If gap very small, split at midpoint"]
    end
    
    CalcEnd --> DurationClamp["Clamp to total audio duration"]
    DurationClamp --> Result["Update start_time/end_time"]
```
Sources: [[backend/app/adapters/asr_sentence_fixer.py:7-39]](), [[backend/app/adapters/asr_sentence_fixer.py:41-56]]()

## Output Format

The final artifact is `asr_fixed.json`, stored in the session's `metadata` directory [[backend/app/adapters/asr_sentence_fixer.py:69-69]]().

### JSON Schema Example
```json
{
  "audio_info": {
    "duration": 5000
  },
  "result": {
    "text": "Hello world.",
    "utterances": [
      {
        "text": "Hello world.",
        "start_time": 900,
        "end_time": 2300
      }
    ]
  }
}
```
Sources: [[backend/app/adapters/asr_sentence_fixer.py:82-86]](), [[backend/tests/test_asr_sentence_fixer.py:46-57]]()

## Testing

The ASR system is verified through comprehensive unit tests:
- **`test_whisper_asr.py`**: Validates model loading, device resolution, and the corrupt cache recovery mechanism [[backend/tests/test_whisper_asr.py:9-33]]().
- **`test_asr_sentence_fixer.py`**: Tests padding logic, duration clamping, and the removal of empty utterances [[backend/tests/test_asr_sentence_fixer.py:26-68]]().

Sources: [[backend/tests/test_whisper_asr.py:1-33]](), [[backend/tests/test_asr_sentence_fixer.py:1-86]]()

---

# Page: Translation

# Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/adapters/_translate_prompts.py](backend/app/adapters/_translate_prompts.py)
- [backend/app/adapters/openai_translate.py](backend/app/adapters/openai_translate.py)
- [backend/tests/test_openai_client.py](backend/tests/test_openai_client.py)
- [backend/tests/test_translation.py](backend/tests/test_translation.py)
- [requirements.txt](requirements.txt)

</details>



The translation component in YouDub-webui converts transcripts generated by the ASR stage into the target language using OpenAI-compatible APIs. It employs a two-stage process: a global **preprocess** step to establish context and terminology, followed by a high-concurrency **batch translation** step.

## System Architecture

The translation logic is primarily implemented in `openai_translate.py`. It bridges the gap between raw ASR output and the structured data required for TTS and subtitling.

### Natural Language to Code Entity Mapping

The following diagram illustrates how translation concepts map to specific code entities and data structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Video Context & Summary"]
        B["Terminology (Hotwords)"]
        C["ASR Error Correction"]
        D["Sentence Translation"]
    end

    subgraph "Code Entity Space"
        A --> E["PreprocessResponse.summary"]
        B --> F["HotwordItem (src, dst)"]
        C --> G["CorrectionItem (wrong, correct)"]
        D --> H["TranslationItem (dst)"]
        
        I["openai_translate.py"] --> E
        I --> F
        I --> G
        I --> H
        
        J["_translate_prompts.py"] -- "System Prompts" --> I
    end
```

Sources: [backend/app/adapters/openai_translate.py:26-45](), [backend/app/adapters/_translate_prompts.py:4-35]()

## Translation Workflow

The translation process is orchestrated through a sequence of API calls that first analyze the video and then translate the content sentence-by-sentence.

```mermaid
sequenceDiagram
    participant P as PipelineRunner
    participant OT as openai_translate.py
    participant OA as OpenAI API
    
    P->>OT: translate_asr(asr_file, session_path, settings, source)
    OT->>OT: _read_meta() & _full_text()
    OT->>OA: preprocess(full_text, meta)
    OA-->>OT: PreprocessResponse (JSON)
    
    Note over OT, OA: Start Parallel Translation
    
    OT->>OT: _translate_system(source, meta, pre)
    OT->>OA: translate_batch(texts, concurrency)
    loop For each sentence
        OT->>OA: translate_sentence(text, system_prompt)
        OA-->>OT: {"dst": "translated_text"}
    end
    
    OT->>OT: _post_process() (Cleanup)
    OT-->>P: Save translation.{lang}.json
```

Sources: [backend/app/adapters/openai_translate.py:118-143](), [backend/app/adapters/openai_translate.py:184-207]()

## Implementation Details

### 1. Preprocessing (Contextual Analysis)
Before translating individual sentences, the system calls the LLM with the `PREPROCESS_PROMPT`. This prompt includes the video title, uploader, description, and the full transcript text.

The LLM returns a `PreprocessResponse` containing:
- **Summary**: A 3-5 sentence summary of the video.
- **Hotwords**: A list of technical terms or names with recommended translations (e.g., `Transformer` -> `Transformer`).
- **Corrections**: Fixes for common ASR misspellings (e.g., `java script` -> `JavaScript`).

Sources: [backend/app/adapters/openai_translate.py:126-143](), [backend/app/adapters/_translate_prompts.py:4-35]()

### 2. Parallel Translation
The system uses a `ThreadPoolExecutor` in `translate_batch` to perform translations in parallel. The concurrency level is configurable via settings (default: 50).

- **Retry Logic**: Each sentence translation has a `TRANSLATE_RETRY` limit (default: 2).
- **Strict JSON**: The system prompt forces the model to return a strict JSON object `{"dst": "..."}` to ensure machine readability.
- **System Prompt Stability**: The system prompt (generated by `_translate_system`) is identical for every sentence in a batch to maximize the efficiency of provider-side prompt caching.

Sources: [backend/app/adapters/openai_translate.py:184-207](), [backend/app/adapters/openai_translate.py:163-181](), [backend/tests/test_translation.py:142-161]()

### 3. Language Rules and Prompts
Translation behavior is governed by `TRANSLATE_RULES` in `_translate_prompts.py`. Currently, it supports `en -> zh` and `zh -> en` directions.

| Rule Type | Description | Example Implementation |
| :--- | :--- | :--- |
| **Sentence Alignment** | One-to-one mapping; maintains sentence length. | [backend/app/adapters/_translate_prompts.py:54-54]() |
| **Terminology** | Preserves code, function names, and specific AI terms. | [backend/app/adapters/_translate_prompts.py:55-55]() |
| **Formatting** | Handles Chinese punctuation (e.g., replacing `——` with `,`). | [backend/app/adapters/openai_translate.py:156-160]() |
| **Strong Language** | Explicitly instructs to preserve the intensity of curses. | [backend/app/adapters/_translate_prompts.py:62-62]() |

Sources: [backend/app/adapters/_translate_prompts.py:38-104](), [backend/app/adapters/openai_translate.py:156-160]()

## Data Formats

### Input (ASR JSON)
The translation stage expects an ASR result containing an array of utterances with `text`, `start_time`, and `end_time`.

### Output (Translation JSON)
The final artifact is saved as `translation.{lang}.json` (e.g., `translation.zh.json`).

```json
{
  "translation": [
    {
      "src": "Hello world.",
      "dst": "你好，世界。",
      "start_time": 0,
      "end_time": 1000,
      "speaker": "1",
      "src_lang": "en",
      "dst_lang": "zh"
    }
  ]
}
```

Sources: [backend/app/adapters/openai_translate.py:223-251](), [backend/tests/test_translation.py:54-70]()

## Configuration Settings
The translation behavior is controlled by several keys in the application settings:

- `base_url`: The OpenAI-compatible API endpoint.
- `api_key`: The authentication key (masked in the UI).
- `model`: The specific LLM model to use (e.g., `gpt-4o`).
- `translate_concurrency`: Number of simultaneous API requests.

Sources: [backend/app/adapters/openai_translate.py:19-23](), [backend/app/adapters/openai_client.py:5-14]()

---

# Page: Text-to-Speech

# Text-to-Speech

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [backend/app/adapters/demucs.py](backend/app/adapters/demucs.py)
- [backend/app/adapters/voxcpm.py](backend/app/adapters/voxcpm.py)
- [backend/tests/test_demucs_adapter.py](backend/tests/test_demucs_adapter.py)

</details>



This document explains the Text-to-Speech (TTS) component of the YouDub-webui system. The TTS module converts translated text into synthesized speech using the **VoxCPM2** model, which supports high-quality voice cloning via reference audio.

## System Overview

The TTS system in YouDub-webui utilizes the `VoxCPM2` architecture for zero-shot voice cloning. It processes the translation results and attempts to match the original speaker's characteristics by using specific vocal segments extracted during the [Audio Separation](5.2) stage as references.

### TTS Component Architecture

```mermaid
graph TD
    subgraph "Logic Layer"
        A["generate_tts()"] --> B["_load_model()"]
        A --> C["_fallback_reference()"]
    end

    subgraph "Model Space"
        B --> D["voxcpm.VoxCPM"]
        D --> E["modelscope.snapshot_download"]
    end

    subgraph "Data Flow"
        F["translation_file (JSON)"] --> A
        G["vocals_dir (WAV segments)"] --> A
        A --> H["VoxCPM.generate()"]
        H --> I["output_dir/0001.wav..."]
    end
```

Sources:
- [backend/app/adapters/voxcpm.py:51-56]()
- [backend/app/adapters/voxcpm.py:29-38]()

## Model Loading and Configuration

The system uses `modelscope` to manage model weights. The default model is `OpenBMB/VoxCPM2`.

### Model Initialization
The `_load_model` function performs a singleton load of the `VoxCPM` class. It expands the model path using `_model_path`, which either uses a manually configured directory or downloads the snapshot from ModelScope.

| Variable | Description | Default |
| :--- | :--- | :--- |
| `VOXCPM_MODEL` | Model ID for ModelScope | `OpenBMB/VoxCPM2` |
| `VOXCPM_MODEL_DIR` | Local path to skip download | None |
| `VOXCPM_LOAD_DENOISER` | Whether to load the denoiser | `false` |
| `MODEL_CACHE_DIR` | Base directory for downloaded models | `./data/modelscope` |

Sources:
- [backend/app/adapters/voxcpm.py:16-38]()
- [.env.example:3-32]()

## Reference-Based Voice Cloning

The core feature of the TTS system is its ability to clone the original speaker's voice using reference clips.

### Reference Selection Logic
For every segment in the translation file, the system attempts to find a matching reference:
1. **Direct Match**: It looks for a WAV file in the `vocals_dir` with a filename matching the segment index (e.g., `0001.wav`).
2. **Validation**: The reference must exist and meet the minimum duration requirement defined by `VOXCPM_MIN_REFERENCE_MS` (default 1200ms).
3. **Fallback**: If the direct match is too short or missing, the system uses a pre-selected fallback reference.

### Fallback Logic
The `_fallback_reference` function scans the `vocals_dir` for the first segment that meets the `min_ms` threshold. If no segments meet the threshold, it defaults to the very first available segment.

```mermaid
flowchart TD
    A["Start Segment N"] --> B{"Reference N exists?"}
    B -- "No" --> C["Use Fallback Reference"]
    B -- "Yes" --> D{"Length >= VOXCPM_MIN_REFERENCE_MS?"}
    D -- "No" --> C
    D -- "Yes" --> E["Use Reference N"]
    E --> F["model.generate()"]
    C --> F
```

Sources:
- [backend/app/adapters/voxcpm.py:41-48]()
- [backend/app/adapters/voxcpm.py:71-76]()

## Inference Parameters

The generation process is governed by two key parameters that balance quality and speed, configurable via environment variables:

*   **CFG Value (`VOXCPM_CFG_VALUE`)**: Controls Classifier-Free Guidance. A higher value (default `2.0`) increases adherence to the reference and text but may introduce artifacts.
*   **Inference Timesteps (`VOXCPM_INFERENCE_TIMESTEPS`)**: Determines the number of diffusion steps. Higher values increase quality at the cost of processing time. The default is `10`.

Sources:
- [backend/app/adapters/voxcpm.py:80-81]()
- [.env.example:33-34]()

## Data Flow and Output

The `generate_tts` function iterates through the `translation` array in the provided JSON file.

### Input/Output Specification
*   **Input**: A `translation_file` (JSON) containing `dst` (target text) or `zh` (fallback text) fields.
*   **Reference**: `vocals_dir` containing segmented audio from the original video.
*   **Output**: Individual WAV files stored in `session/segments/tts/`, named sequentially (e.g., `0001.wav`, `0002.wav`).

### Progress Tracking
The function accepts a `progress_callback` to report completion percentages to the worker/UI, calculated as `round(index / total * 100)`.

Sources:
- [backend/app/adapters/voxcpm.py:51-60]()
- [backend/app/adapters/voxcpm.py:71-88]()

---

# Page: Video Synthesis

# Video Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/adapters/audio.py](backend/app/adapters/audio.py)
- [backend/app/adapters/ffmpeg.py](backend/app/adapters/ffmpeg.py)
- [backend/tests/test_ffmpeg.py](backend/tests/test_ffmpeg.py)

</details>



## Purpose and Scope

The Video Synthesis component is the final assembly stage of the YouDub-webui pipeline. It is responsible for stretching and merging generated TTS segments into a continuous dubbed track, mixing that track with background music (BGM), generating synchronized SRT subtitles, and burning those subtitles into the final video using FFmpeg.

Sources: [backend/app/adapters/audio.py:76-123](), [backend/app/adapters/ffmpeg.py:255-309]()

## Audio Processing and Synchronization

Before the video is rendered, the system must synchronize the Text-to-Speech (TTS) segments with the original video's timeline. This involves complex audio stretching to fit the translated speech into the available time slots.

### Audio Stretching Logic
The system uses `audiostretchy` to adjust the speed of TTS segments. It applies a two-tier speed factor approach:
1.  **Base Factor**: A global speed adjustment calculated in `_base_speed_factor` to align the total duration of all TTS segments with the total available time in the original video. [backend/app/adapters/audio.py:42-52]()
2.  **Local Factor**: A per-segment adjustment in `_local_factor` to ensure individual sentences fit their specific timestamps without exceeding safety limits (0.9x to 1.1x). [backend/app/adapters/audio.py:65-69]()

### Merging and Padding
The `merge_tts_audio` function iterates through the translation data and TTS files, inserting silence padding where necessary to maintain synchronization.

```mermaid
graph TD
    subgraph "Audio Synthesis (merge_tts_audio)"
    A["TTS Segment Files"] --> B["Calculate _base_speed_factor"]
    B --> C["Iterate Segments"]
    C --> D{"Gap before segment?"}
    D -- "Yes" --> E["Insert _silence"]
    D -- "No" --> F["Calculate _local_factor"]
    F --> G["stretch_audio (audiostretchy)"]
    G --> H["Concatenate to final_audio"]
    H --> I["Update actual_start/end_time"]
    I --> J["Save audio_dubbing.wav"]
    I --> K["Save timings.json"]
    end
```
Sources: [backend/app/adapters/audio.py:76-123](), [backend/app/adapters/audio.py:94-116]()

## Subtitle Generation

The system generates `.srt` files with sophisticated text splitting logic to ensure readability.

### Text Splitting Logic
The `split_subtitle_text` function segments long translations into readable fragments using several rules:
- **Punctuation Splitting**: Breaks text at characters like `，`, `。`, `?`, etc. [backend/app/adapters/ffmpeg.py:10-13]()
- **Protected Pairs**: Prevents splitting inside brackets or quotes (e.g., `《...》`). [backend/app/adapters/ffmpeg.py:11](), [backend/app/adapters/ffmpeg.py:53-76]()
- **Fragment Merging**: Merges segments shorter than `SUBTITLE_MIN_FRAGMENT_LEN` (5 characters) with the next segment. [backend/app/adapters/ffmpeg.py:13](), [backend/app/adapters/ffmpeg.py:89-100]()

### SRT Assembly
The `write_srt` function takes the split fragments and allocates the segment's total duration among them based on character length using `_allocate_durations`. [backend/app/adapters/ffmpeg.py:128-145](), [backend/app/adapters/ffmpeg.py:166-186]()

Sources: [backend/app/adapters/ffmpeg.py:115-125](), [backend/app/adapters/ffmpeg.py:166-186]()

## Video Rendering and Mixing

The final stage uses FFmpeg to combine video, dubbed audio, BGM, and subtitles.

### Orientation-Aware Styling
The system detects if a video is "portrait" or "landscape" using `ffprobe` in `get_video_orientation`. Subtitle styles (font size and vertical margin) are adjusted accordingly.

| Orientation | Language | Font Size | MarginV | Font Name |
| :--- | :--- | :--- | :--- | :--- |
| Landscape | zh | 24 | 5 | Noto Sans CJK SC |
| Portrait | zh | 12 | 70 | Noto Sans CJK SC |
| Landscape | en | 18 | 5 | Arial |
| Portrait | en | 9 | 70 | Arial |

Sources: [backend/app/adapters/ffmpeg.py:19-27](), [backend/app/adapters/ffmpeg.py:221-227](), [backend/app/adapters/ffmpeg.py:229-236]()

### FFmpeg Filter Chain
The `merge_video` function executes a two-step FFmpeg process:
1.  **Audio Mixing**: Uses the `amix` filter to combine the dubbed vocals and the original BGM. [backend/app/adapters/ffmpeg.py:269-281]()
2.  **Video Synthesis**: Burns the SRT subtitles into the video stream using the `subtitles` filter with the calculated orientation styles. [backend/app/adapters/ffmpeg.py:291-309]()

```mermaid
graph TD
    subgraph "Video Synthesis (merge_video)"
    V["video_source.mp4"] --> M["FFmpeg Filter Complex"]
    D["audio_dubbing.wav"] --> A["amix filter"]
    B["audio_bgm.wav"] --> A
    A --> M
    S["subtitles.srt"] --> ST["subtitles filter (style-aware)"]
    ST --> M
    M --> F["video_final.mp4"]
    end
    
    subgraph "Code Entities"
    direction LR
    F1["ffmpeg.py: merge_video"]
    F2["ffmpeg.py: subtitle_filter"]
    F3["ffmpeg.py: get_video_orientation"]
    end
```

Sources: [backend/app/adapters/ffmpeg.py:255-309](), [backend/tests/test_ffmpeg.py:89-106]()

---

# Page: Source Detection and Language Routing

# Source Detection and Language Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/adapters/ytdlp.py](backend/app/adapters/ytdlp.py)
- [backend/app/sources.py](backend/app/sources.py)
- [backend/app/youtube.py](backend/app/youtube.py)
- [backend/tests/test_youtube.py](backend/tests/test_youtube.py)
- [backend/tests/test_ytdlp.py](backend/tests/test_ytdlp.py)

</details>



This page explains how the YouDub-webui pipeline identifies video platforms and determines translation directions. The system uses a centralized configuration registry to manage platform-specific behaviors, including authentication (cookies), proxy requirements, and default language pairs.

## Overview

The routing logic acts as the entry point for the pipeline. When a URL is submitted, the system must determine if it is a YouTube link, a Bilibili link, or a local file reference. This detection dictates the `asr_language` (source) and `target_language` (dubbing destination), as well as the networking configuration for the `yt-dlp` adapter.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
    URL["Input URL (YouTube/Bili/Local)"]
    end

    subgraph "Code Entity Space"
    DS["detect_source(url)"]
    SC["SourceConfig (Dataclass)"]
    SList["SOURCES (Registry)"]
    YTDLP["ytdlp.py Adapter"]
    end

    URL --> DS
    DS --> SList
    SList --> SC
    SC -->|Matches| YTDLP
    
    SC -.->|Defines| ASR["asr_language"]
    SC -.->|Defines| TGT["target_language"]
    SC -.->|Defines| CP["cookie_path"]
```
Sources: [backend/app/sources.py:14-79](), [backend/app/adapters/ytdlp.py:128-130]()

## Source Configuration (SourceConfig)

The `SourceConfig` dataclass is the core entity representing a supported platform. It encapsulates the matching logic and the operational parameters for that source.

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | Internal identifier (e.g., "youtube", "bilibili", "local"). |
| `matches` | `Callable` | A predicate function that returns `True` if the URL belongs to this source. |
| `use_proxy` | `bool` | Whether to route requests through the configured proxy. |
| `cookie_filename` | `str \| None` | Filename for authentication cookies stored in `COOKIE_DIR`. |
| `asr_language` | `str` | The source language for speech recognition (e.g., "en"). |
| `target_language` | `str` | The destination language for translation/TTS (e.g., "zh"). |

Sources: [backend/app/sources.py:14-36]()

## Routing Logic and Registry

The `SOURCES` list defines the priority and configuration for all supported inputs. The `detect_source` function iterates through this list to find the first matching configuration.

### Supported Routes

| Source | Direction | Logic | Proxy |
| :--- | :--- | :--- | :--- |
| **YouTube** | en → zh | `is_youtube_url` | Yes |
| **Bilibili** | zh → en | `is_bilibili_url` | No |
| **Local Upload** | en → zh | `is_local_en_to_zh_url` | No |
| **Local Upload** | zh → en | `is_local_zh_to_en_url` | No |

Sources: [backend/app/sources.py:38-71](), [backend/app/youtube.py:49-95]()

### URL Identification Patterns

The system uses specific regex and parsing logic in `backend/app/youtube.py` to identify IDs:
* **YouTube**: Matches 11-character IDs in `watch?v=`, `shorts/`, `embed/`, or `youtu.be/` formats [backend/app/youtube.py:16-36]().
* **Bilibili**: Matches `BV` identifiers (e.g., `BV1xx411c7mD`) [backend/app/youtube.py:39-46]().
* **Local**: Uses a custom URI scheme `local://upload/{task_id}?direction={en-zh|zh-en}` [backend/app/youtube.py:68-87]().

## Implementation in yt-dlp Adapter

The `ytdlp.py` adapter consumes the `SourceConfig` to initialize the `yt-dlp` environment.

### Cookie Resolution
The `cookie_path` property resolves filenames against the global `COOKIE_DIR` [backend/app/sources.py:23-27](). 
For Bilibili, if no cookie exists, the system performs a "bootstrap" by hitting the Bilibili homepage to generate an anonymous `SESSDATA` cookie file, ensuring `yt-dlp` can access video info [backend/app/adapters/ytdlp.py:31-45](), [backend/app/adapters/ytdlp.py:54-60]().

### Proxy Usage
The `_ydl_base` function determines the proxy string based on `SourceConfig.use_proxy`. If enabled, it prioritizes the user-provided `proxy_port` (mapped to `127.0.0.1:{port}`) before falling back to system environment variables like `HTTP_PROXY` [backend/app/adapters/ytdlp.py:48-51](), [backend/app/adapters/ytdlp.py:63-80]().

```mermaid
flowchart TD
    subgraph "Proxy Selection Logic (_ydl_base)"
    A["SourceConfig.use_proxy == True?"]
    B["proxy_port provided?"]
    C["Check os.getenv('HTTP_PROXY')"]
    D["Set opts['proxy'] = ''"]
    E["Set opts['proxy'] = 'http://127.0.0.1:{port}'"]
    F["Set opts['proxy'] = env_value"]
    end

    A -- No --> D
    A -- Yes --> B
    B -- Yes --> E
    B -- No --> C
    C -- Found --> F
    C -- Not Found --> D
```
Sources: [backend/app/adapters/ytdlp.py:63-80](), [backend/tests/test_ytdlp.py:25-51]()

## Data Flow for Source Detection

When a task is processed by the `PipelineRunner`, the following sequence occurs:

1.  **Detection**: `detect_source(url)` is called to retrieve the `SourceConfig` [backend/app/sources.py:74-79]().
2.  **Download Prep**: The `download_video` adapter receives the config and resolves the video ID [backend/app/adapters/ytdlp.py:128-131]().
3.  **Authentication**: `_ensure_cookie(source)` is called to prepare the Netscape cookie file if required [backend/app/adapters/ytdlp.py:132]().
4.  **Option Merging**: `_ydl_base` creates the `YoutubeDL` options dictionary, including `cookiefile`, `proxy`, and `js_runtimes` [backend/app/adapters/ytdlp.py:63-80]().
5.  **Execution**: `yt-dlp` downloads the media and saves metadata to `ytdlp_info.json` [backend/app/adapters/ytdlp.py:146-148]().

Sources: [backend/app/adapters/ytdlp.py:128-158]()

---

# Page: REST API Reference

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/lib/api.ts](apps/web/src/lib/api.ts)
- [backend/app/main.py](backend/app/main.py)
- [backend/tests/test_settings_and_api.py](backend/tests/test_settings_and_api.py)

</details>



The YouDub-webui backend is powered by **FastAPI**, providing a structured REST API for managing the video translation pipeline. This API facilitates task lifecycle management, configuration persistence, and artifact retrieval.

The API is primarily consumed by the Next.js frontend via the `apps/web/src/lib/api.ts` client [apps/web/src/lib/api.ts:1-210]().

### API Interaction Overview

The following diagram illustrates how the API endpoints bridge the web interface to the internal system entities.

**Entity Mapping: API to Code Space**
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User / Frontend"]
    end

    subgraph "Code Entity Space (FastAPI)"
        Main["backend/app/main.py"]
        DB["backend/app/database.py"]
        Worker["backend/app/worker.py"]
        
        User -- "POST /api/tasks" --> Main
        Main -- "database.create_task()" --> DB
        Main -- "worker.enqueue()" --> Worker
        
        User -- "GET /api/tasks/{id}" --> Main
        Main -- "database.get_task()" --> DB
        
        User -- "POST /api/settings/openai" --> Main
        Main -- "database.save_openai_settings()" --> DB
    end
```
Sources: [backend/app/main.py:147-161](), [backend/app/main.py:222-225](), [backend/app/main.py:318-348]()

---

## 6.1 Task Management API

The Task Management API handles the submission of video URLs (YouTube/Bilibili) or local file uploads. It manages the lifecycle of a task from `queued` to `succeeded` or `failed`.

### Key Features
*   **Deduplication**: Submitting a URL that matches an existing `video_id` returns the existing task rather than creating a duplicate [backend/app/main.py:154-156]().
*   **State Protection**: Operations like `DELETE` or `rerun` are blocked if the task is currently in a `running` state [backend/app/main.py:244-246](), [backend/app/main.py:261-263]().
*   **Local Uploads**: Supports multipart file uploads which are assigned a `local://` URI scheme and stored in a temporary upload directory [backend/app/main.py:194-214]().

For details on request schemas and state transition rules, see [Task Management API](#6.1).

Sources: [backend/app/main.py:147-285](), [backend/tests/test_settings_and_api.py:131-160]()

---

## 6.2 Settings and Configuration API

This API manages persistent settings for the translation pipeline, including credentials for LLMs and proxy configurations for video downloaders.

### Security and Validation
*   **Credential Masking**: The `api_key` for OpenAI is masked (returned as `********`) when queried to prevent leaking secrets to the frontend [backend/app/main.py:29-32](), [backend/app/main.py:326-328]().
*   **Range Validation**: Numeric settings like `proxy_port` (1-65535) and `translate_concurrency` (1-200) are strictly validated before saving [backend/app/main.py:60-83]().
*   **Cookie Management**: Allows updating YouTube cookies to bypass bot detection, returning only metadata (size/expiry) rather than the raw cookie content [backend/app/main.py:296-316]().

For details on configuration schemas and masking logic, see [Settings and Configuration API](#6.2).

Sources: [backend/app/main.py:318-384](), [backend/tests/test_settings_and_api.py:29-130]()

---

## 6.3 Artifact and Utility Endpoints

Beyond task and settings management, the API serves generated files and system health information.

### Artifact Serving
The backend exposes endpoints to stream the final dubbed video or retrieve execution logs.
*   **Final Video**: `GET /api/tasks/{task_id}/artifact/final-video` serves the processed MP4 file. It supports a `download=1` query parameter to set the `Content-Disposition` header [backend/app/main.py:387-408]().
*   **Logs**: `GET /api/tasks/{task_id}/log` returns the plaintext execution log for debugging [backend/app/main.py:235-241]().

### System Health
*   **Health Check**: `GET /api/health` returns a simple JSON status to verify the FastAPI service is responsive [backend/app/main.py:135-137]().
*   **Model Proxy**: `POST /api/settings/openai/models` acts as a proxy to the OpenAI-compatible `v1/models` endpoint, allowing the UI to populate model selection dropdowns using the currently configured credentials [backend/app/main.py:343-353]().

**Data Flow: Artifact Retrieval**
```mermaid
sequenceDiagram
    participant UI as "Next.js Frontend"
    participant API as "FastAPI (main.py)"
    participant FS as "File System (WORKFOLDER)"

    UI->>API: GET /api/tasks/{id}/artifact/final-video
    API->>API: database.get_task(id)
    API->>FS: Check final_video_path
    FS-->>API: video.mp4 exists
    API-->>UI: FileResponse (video/mp4)
```
Sources: [backend/app/main.py:387-408](), [apps/web/src/lib/api.ts:203-209]()

---

# Page: Task Management API

# Task Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/main.py](backend/app/main.py)
- [backend/tests/test_settings_and_api.py](backend/tests/test_settings_and_api.py)

</details>



The Task Management API provides a RESTful interface for orchestrating the video translation and dubbing lifecycle. It handles task creation via external URLs (YouTube/Bilibili) or local file uploads, manages task persistence in SQLite, and interfaces with the background worker for FIFO execution.

## Task Lifecycle and State Transitions

Tasks follow a linear state machine managed by the `database` module and the `worker` thread. The system enforces state protection rules to ensure data integrity, particularly preventing the modification or deletion of tasks currently being processed by the `PipelineRunner`.

### State Machine Logic
- **Queued**: Task is created and added to the `worker` queue.
- **Running**: The `worker` has picked up the task and is executing `run_task` [backend/app/main.py:19-19]().
- **Succeeded**: All pipeline stages completed successfully.
- **Failed**: An exception occurred during processing.

### Task Lifecycle Flow
The following diagram illustrates the transition from API request to background execution.

**Task Submission to Execution Flow**
```mermaid
graph TD
    subgraph "FastAPI Layer [main.py]"
        A["POST /api/tasks"] --> B["extract_video_id()"]
        B --> C{"Task Exists?"}
        C -- "Yes" --> D["Return Existing Task"]
        C -- "No" --> E["database.create_task()"]
        E --> F["worker.enqueue(task_id)"]
    end

    subgraph "Worker Layer [worker.py]"
        F --> G["FIFO Queue"]
        G --> H["_worker_loop()"]
        H --> I["run_task(task_id)"]
    end

    subgraph "Database Layer [database.py]"
        E --> J[("tasks Table")]
        I --> K["update_task(status='running')"]
    end
```
Sources: [backend/app/main.py:147-161](), [backend/app/worker.py:27-55](), [backend/app/database.py:104-132]()

## Task Submission Endpoints

### 1. URL Submission (Deduplication)
`POST /api/tasks` accepts a JSON payload with a `url`. The system uses `extract_video_id` to generate a unique identifier (e.g., YouTube video ID). If a task with that ID already exists, the API returns the existing record instead of creating a duplicate [backend/app/main.py:154-156]().

- **Request Shape**: `{"url": "string"}`
- **Deduplication Logic**: Uses the raw video ID from the source platform as the primary key [backend/tests/test_settings_and_api.py:131-145]().

### 2. Local File Upload
`POST /api/tasks/upload` handles multipart form data. It assigns a UUID to the task and stores the file in a specific directory structure using the `local://` URI scheme.

- **Local URI Scheme**: `local://upload/{task_id}?direction={direction}&filename={original_name}` [backend/app/main.py:210-210]().
- **Storage Path**: Files are saved to `WORKFOLDER/upload/{task_id}/` via `upload_dir()` [backend/app/adapters/local_video.py:11-13]().
- **Constraints**: 
    - Supported extensions: `.mp4`, `.mov`, `.mkv`, etc. [backend/app/main.py:24-24]().
    - Default max size: 4GB (configurable via `LOCAL_UPLOAD_MAX_BYTES`) [backend/app/main.py:26-26]().

Sources: [backend/app/main.py:194-215](), [backend/app/adapters/local_video.py:7-13]()

## Management and Control

The API provides endpoints to monitor progress and manipulate the queue.

| Endpoint | Method | Description | State Rules |
| :--- | :--- | :--- | :--- |
| `/api/tasks` | GET | Lists tasks (newest first). | None |
| `/api/tasks/{id}` | GET | Returns full detail including stage progress. | None |
| `/api/tasks/{id}` | DELETE | Removes DB record and workfolder files. | Forbidden if `running` |
| `/api/tasks/{id}/rerun` | POST | Clears all progress and re-enqueues. | Forbidden if `running` |
| `/api/tasks/{id}/resume`| POST | Re-enqueues without clearing cache. | Forbidden if `running` |

### State Protection Rules
To prevent race conditions, the `DELETE`, `rerun`, and `resume` endpoints check the current task status. If a task is `running`, the API returns a `409 Conflict` [backend/app/main.py:265-267]().

**State Protection Implementation**
```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI [main.py]
    participant DB as SQLite [database.py]
    participant Worker

    Client->>API: POST /api/tasks/{id}/rerun
    API->>DB: get_task(id)
    DB-->>API: status="running"
    API-->>Client: 409 Conflict (Task is running)
    
    Note over Client, Worker: If status was "failed"
    Client->>API: POST /api/tasks/{id}/rerun
    API->>DB: clear_task_progress(id)
    API->>Worker: enqueue(id)
    API-->>Client: 200 OK
```
Sources: [backend/app/main.py:263-281](), [backend/app/database.py:175-188]()

## Data Retrieval and Monitoring

### Task Polling
The frontend typically polls `/api/tasks` for the dashboard and `/api/tasks/{id}` for the detail view. The detail view includes a list of `stages`, providing granular progress for ASR, Translation, and TTS [backend/app/main.py:242-247]().

### Artifact Access
Final results and logs are served via specialized endpoints:
- **Final Video**: `GET /api/tasks/{id}/video` returns the dubbed file [backend/app/main.py:315-325]().
- **Logs**: `GET /api/logs/{id}.log` returns the plaintext execution log [backend/app/main.py:334-340]().

### Implementation Details

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Route Handler** | `create_task` | Validates URL, checks DB for dups, enqueues to worker [backend/app/main.py:148-161](). |
| **Route Handler** | `upload_local_video` | Streams file to disk, creates `local://` task [backend/app/main.py:195-215](). |
| **Data Access** | `database.get_task` | Joins `tasks` and `task_stages` tables [backend/app/database.py:135-154](). |
| **File Logic** | `_save_uploaded_file` | Handles chunked writes and size enforcement [backend/app/main.py:175-191](). |

Sources: [backend/app/main.py:148-215](), [backend/app/database.py:135-154]()

---

# Page: Settings and Configuration API

# Settings and Configuration API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/adapters/openai_translate.py](backend/app/adapters/openai_translate.py)
- [backend/app/main.py](backend/app/main.py)
- [backend/tests/test_settings_and_api.py](backend/tests/test_settings_and_api.py)

</details>



The Settings and Configuration API provides endpoints for managing global application state, including external service credentials (OpenAI), network configurations (yt-dlp proxies), and authentication tokens (YouTube cookies). These settings are persisted in the SQLite database and are used by the `PipelineRunner` and its various adapters during task execution.

## OpenAI Settings

The OpenAI configuration controls the translation stage of the pipeline. It supports custom base URLs (for local LLMs or proxies), model selection, and parallel processing limits.

### Data Flow and Masking logic
To protect sensitive credentials, the API implements a masking logic for the `api_key`. When settings are retrieved via `GET`, the key is replaced with a fixed string of asterisks. When updating via `POST`, the backend determines whether to update the key based on the provided value and a `clear_api_key` flag.

| Action | `api_key` Value | `clear_api_key` | Resulting State |
| :--- | :--- | :--- | :--- |
| Retrieve | N/A | N/A | Returns `"********"` if key exists [backend/app/main.py:29-32]() |
| Update | `"********"` | `False` | Existing key is preserved [backend/tests/test_settings_and_api.py:43-62]() |
| Update | `""` | `True` | Key is deleted (set to empty string) [backend/tests/test_settings_and_api.py:64-86]() |
| Update | `"sk-..."` | `False` | New key is saved [backend/tests/test_settings_and_api.py:88-118]() |

### Implementation Details
The `OpenAISettingsUpdate` Pydantic model defines the structure for updates, while `normalize_translate_concurrency` ensures the worker count stays within safe bounds (1 to 200) [backend/app/main.py:43-49, 72-83]().

**Sources:** [backend/app/main.py](), [backend/tests/test_settings_and_api.py]()

---

## Model Proxy API

The backend provides a proxy endpoint to fetch available models from the configured OpenAI-compatible service. This allows the frontend to populate a selection dropdown without needing direct access to the API key.

### Code Entity Relationship: OpenAI Model Fetching
This diagram shows how the `list_openai_models` adapter interacts with the external OpenAI client.

```mermaid
graph TD
    subgraph "FastAPI Route"
        A["POST /api/settings/openai/models"] --> B["main.OpenAIModelsRequest"]
    end

    subgraph "Logic Layer"
        B --> C["openai_translate.list_models"]
        C --> D["openai_client.normalize_openai_base_url"]
        C --> E["openai.OpenAI.models.list()"]
    end

    subgraph "External API"
        E --> F["External LLM Provider"]
    end

    style A stroke-width:2px
    style C stroke-width:2px
```
**Sources:** [backend/app/main.py:284-293](), [backend/app/adapters/openai_translate.py:46-58]()

---

## Network and yt-dlp Configuration

The application allows configuring a local proxy specifically for the `yt-dlp` download stage. This is primarily used to bypass regional restrictions or IP rate limits when fetching from YouTube or Bilibili.

### Validation and Normalization
The `proxy_port` is validated via `normalize_proxy_port` to ensure it is a valid integer between 1 and 65535 [backend/app/main.py:60-70]().

### YouTube Cookie Management
For age-restricted videos or private content, users can upload a `cookies.txt` content string.
- **Persistence:** The content is written to a file defined by `YOUTUBE_COOKIE_PATH` [backend/app/main.py:302-307]().
- **Security:** To prevent accidental leakage, the API response for cookie updates always returns an empty content field, even if the save was successful [backend/tests/test_settings_and_api.py:120-129]().

**Sources:** [backend/app/main.py](), [backend/app/config.py](), [backend/tests/test_settings_and_api.py]()

---

## API Endpoint Reference

### Settings Endpoints Summary

| Method | Path | Entity | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/settings/openai` | `database.get_openai_settings` | Returns URL, masked key, and model. |
| `POST` | `/api/settings/openai` | `database.save_openai_settings` | Updates OpenAI config with masking logic. |
| `POST` | `/api/settings/openai/models` | `list_openai_models` | Proxies a request to fetch available models. |
| `GET` | `/api/settings/ytdlp` | `database.get_ytdlp_settings` | Returns the configured proxy port. |
| `POST` | `/api/settings/ytdlp` | `database.save_ytdlp_settings` | Updates the yt-dlp proxy port. |
| `POST` | `/api/cookies/youtube` | `YOUTUBE_COOKIE_PATH` | Writes cookie content to disk for `yt-dlp`. |

### Configuration Persistence Diagram
This diagram maps the Natural Language concepts of "Saving Settings" to the specific `database.py` functions and the `settings` table in SQLite.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        S1["Update API Key"]
        S2["Set Proxy"]
        S3["Change LLM Model"]
    end

    subgraph "Code Entity Space (backend/app/database.py)"
        D1["save_openai_settings(url, key, model, conc)"]
        D2["save_ytdlp_settings(port)"]
        D3["_set_setting(key, value)"]
        DB[("SQLite Table: settings")]
    end

    S1 --> D1
    S3 --> D1
    S2 --> D2
    D1 --> D3
    D2 --> D3
    D3 --> DB
```
**Sources:** [backend/app/main.py:257-307](), [backend/app/database.py:220-258]() (Note: database logic inferred from usage in main.py)

---

## Validation Ranges

The API enforces strict ranges for numeric configuration values to prevent system instability:

1.  **Translate Concurrency:** `1` to `200`. High values may trigger rate limits on LLM providers or exhaust local memory if running local models [backend/app/main.py:79-82]().
2.  **Proxy Port:** `1` to `65535`. Standard TCP port range validation [backend/app/main.py:67-68]().
3.  **Local Upload Size:** Defaults to 4GB, configurable via `LOCAL_UPLOAD_MAX_BYTES` environment variable [backend/app/main.py:26]().

**Sources:** [backend/app/main.py]()

---

# Page: End-to-End Example

# End-to-End Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/web/public/qq-group-618246010.jpg](apps/web/public/qq-group-618246010.jpg)
- [backend/app/pipeline.py](backend/app/pipeline.py)
- [scripts/run_pipeline.py](scripts/run_pipeline.py)

</details>



This page provides a complete technical walkthrough of the **YouDub-webui** pipeline. It tracks a single YouTube URL through the internal state machine, illustrating how the `PipelineRunner` orchestrates nine distinct stages, manages the filesystem artifacts, and handles recovery.

## Execution Flow Overview

The pipeline is managed by the `PipelineRunner` class [backend/app/pipeline.py:55-70](). When a task is started, it transitions from `queued` to `running` and sequentially executes stages defined in `STAGES` [backend/app/stages.py:14-25]().

```mermaid
sequenceDiagram
    participant U as User (Web UI)
    participant DB as SQLite (database.py)
    participant W as Worker (worker.py)
    participant R as PipelineRunner (pipeline.py)
    participant S as Stages (stages.py)

    U->>DB: POST /api/tasks (URL)
    DB-->>U: task_id
    W->>DB: Fetch next task
    W->>R: run(task_id)
    R->>DB: update_task(status="running")
    loop For each Stage in STAGES
        R->>S: Execute stage handler
        S->>R: Update progress/artifacts
        R->>DB: update_stage(status="succeeded")
    end
    R->>DB: update_task(status="succeeded")
```
Sources: [backend/app/pipeline.py:72-92](), [backend/app/database.py:126-138]()

## Step-by-Step Stage Walkthrough

### 1. Download (`download`)
The pipeline detects the source using `detect_source` [backend/app/sources.py:101-112](). It uses `yt-dlp` to download the video and metadata.
*   **Artifacts**: `session/media/video_source.mp4`, `session/metadata/info.json`.
*   **Key Function**: `_download` [backend/app/pipeline.py:202-225]().

### 2. Audio Separation (`separate`)
The `separate_audio` function calls the **Demucs** model (via the `demucs` submodule) to extract vocals and background music (BGM).
*   **Artifacts**: `session/media/audio_vocals.wav`, `session/media/audio_bgm.wav`.
*   **Key Function**: `_separate` [backend/app/pipeline.py:227-241]().

### 3. Speech Recognition (`asr`)
The system loads the **Whisper** model (default `large-v3-turbo`) to generate word-level timestamps.
*   **Artifacts**: `session/metadata/asr.json`.
*   **Key Function**: `_asr` [backend/app/pipeline.py:243-255]().

### 4. Sentence Correction (`asr_fix`)
The `asr_sentence_fixer` processes the raw ASR JSON to merge fragments into clean, punctuated sentences.
*   **Artifacts**: `session/metadata/asr_fixed.json`.
*   **Key Function**: `_asr_fix` [backend/app/pipeline.py:257-268]().

### 5. Translation (`translate`)
The pipeline sends the fixed transcript to an OpenAI-compatible API. It uses `translate_batch` for parallel processing [backend/app/translate.py:173-195]().
*   **Artifacts**: `session/metadata/translation.json`.
*   **Key Function**: `_translate` [backend/app/pipeline.py:270-281]().

### 6. Audio Splitting (`split_audio`)
The original `audio_vocals.wav` is sliced into individual segments based on the ASR timestamps to serve as references for voice cloning.
*   **Artifacts**: `session/media/vocals/*.wav`.
*   **Key Function**: `_split_audio` [backend/app/pipeline.py:283-294]().

### 7. Text-to-Speech (`tts`)
The **VoxCPM2** model generates new audio for each translated sentence. It attempts to clone the speaker's voice using the split segments as references.
*   **Artifacts**: `session/media/tts/*.wav`.
*   **Key Function**: `_tts` [backend/app/pipeline.py:296-308]().

### 8. Audio Merging (`merge_audio`)
Synthesized segments are stretched/compressed using `audiostretchy` to match original timing and mixed with the original BGM using FFmpeg `amix`.
*   **Artifacts**: `session/media/audio_dubbing.wav`.
*   **Key Function**: `_merge_audio` [backend/app/pipeline.py:310-323]().

### 9. Video Synthesis (`merge_video`)
The final stage burns subtitles into the video and muxes the dubbed audio. Subtitles are styled based on video orientation (Vertical vs. Horizontal) [backend/app/ffmpeg.py:254-281]().
*   **Artifacts**: `session/final_video.mp4`.
*   **Key Function**: `_merge_video` [backend/app/pipeline.py:325-341]().

## Artifact & Data Mapping

This diagram maps the logical pipeline stages to the specific code entities and the files they produce in the `WORKFOLDER`.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        P_RUN["PipelineRunner (pipeline.py)"]
        F_EXT["ffmpeg.py / extract_audio"]
        D_SEP["demucs_adapter.py / separate_audio"]
        W_ASR["whisper_adapter.py / transcribe"]
        T_LLM["translate.py / translate_batch"]
        V_TTS["voxcpm_adapter.py / generate_tts"]
    end

    subgraph "Filesystem (WORKFOLDER)"
        SESS["session_id/"]
        S_VID["media/video_source.mp4"]
        S_VOC["media/audio_vocals.wav"]
        S_BGM["media/audio_bgm.wav"]
        S_ASR["metadata/asr.json"]
        S_TRN["metadata/translation.json"]
        S_FIN["final_video.mp4"]
    end

    P_RUN -->|calls| F_EXT
    F_EXT -->|creates| S_VID
    P_RUN -->|calls| D_SEP
    D_SEP -->|creates| S_VOC
    D_SEP -->|creates| S_BGM
    P_RUN -->|calls| W_ASR
    W_ASR -->|creates| S_ASR
    P_RUN -->|calls| T_LLM
    T_LLM -->|creates| S_TRN
    P_RUN -->|calls| S_FIN
```
Sources: [backend/app/pipeline.py:18-31](), [backend/app/pipeline.py:171-200](), [backend/app/ffmpeg.py:18-35]()

## Resume-After-Failure Workflow

The `PipelineRunner` supports incremental resumes. If a task fails at Stage 7 (TTS), the user can click "Resume" in the Web UI.

1.  **Request**: The frontend calls `POST /api/tasks/{id}/resume` [backend/app/main.py:184-192]().
2.  **Check**: `_run_stage` checks the database for existing stage statuses [backend/app/pipeline.py:141-147]().
3.  **Restore**: For stages marked `succeeded`, `_restore_cached_stage` populates the `PipelineArtifacts` dataclass by verifying files exist on disk [backend/app/pipeline.py:171-200]().
4.  **Execute**: The runner skips completed stages and starts exactly at the failed stage.

| Stage Name | Success Criteria for Cache Reuse |
| :--- | :--- |
| `download` | `video_source.mp4` exists |
| `separate` | `audio_vocals.wav` and `audio_bgm.wav` exist |
| `asr` | `asr.json` exists |
| `translate` | `translation.json` exists |

Sources: [backend/app/pipeline.py:141-170](), [backend/app/database.py:226-241]()

## Example Directory Structure

For a task with ID `yt-12345`, the `WORKFOLDER` will contain:

```text
WORKFOLDER/
└── yt-12345/
    ├── logs.txt              # Combined task logs [pipeline.py:34-40]
    ├── media/
    │   ├── video_source.mp4  # Original video
    │   ├── audio_vocals.wav  # Extracted speech
    │   ├── audio_bgm.wav     # Extracted music
    │   ├── vocals/           # Split segments for TTS reference
    │   ├── tts/              # Synthesized segments
    │   └── audio_dubbing.wav # Final mixed audio
    ├── metadata/
    │   ├── info.json         # yt-dlp metadata
    │   ├── asr.json          # Raw Whisper output
    │   ├── asr_fixed.json    # Re-segmented sentences
    │   └── translation.json  # LLM translated text
    └── final_video.mp4       # Final output with subtitles
```
Sources: [backend/app/pipeline.py:18-31](), [backend/app/config.py:11-20]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/adapters/ffmpeg.py](backend/app/adapters/ffmpeg.py)
- [backend/tests/conftest.py](backend/tests/conftest.py)
- [backend/tests/test_ffmpeg.py](backend/tests/test_ffmpeg.py)
- [backend/tests/test_pipeline.py](backend/tests/test_pipeline.py)
- [backend/tests/test_settings_and_api.py](backend/tests/test_settings_and_api.py)
- [backend/tests/test_worker.py](backend/tests/test_worker.py)
- [requirements-pytorch-cu128.txt](requirements-pytorch-cu128.txt)

</details>



The YouDub-webui test infrastructure is built on `pytest` and focuses on verifying the task lifecycle, pipeline orchestration, API security, and the robustness of media processing adapters. Tests utilize a combination of unit tests with extensive mocking and integration tests that exercise the FastAPI backend and SQLite database.

## Test Infrastructure and Setup

The testing environment is configured via `backend/tests/conftest.py`. It ensures that all tests run in a predictable environment, specifically forcing the compute device to CPU to avoid dependency on GPU hardware during CI/CD or local testing.

```mermaid
graph TD
    subgraph "Test Setup"
        A["pytest"] --> B["conftest.py"]
        B --> C["sys.path.insert(ROOT)"]
        B --> D["default_test_device fixture"]
    end

    subgraph "Test Execution"
        E["test_settings_and_api.py"]
        F["test_pipeline.py"]
        G["test_ffmpeg.py"]
        H["test_worker.py"]
    end

    D -->|"monkeypatch DEVICE=cpu"| E
    D -->|"monkeypatch DEVICE=cpu"| F
    D -->|"monkeypatch DEVICE=cpu"| G
    D -->|"monkeypatch DEVICE=cpu"| H
```

Sources: [backend/tests/conftest.py:1-17]()

## API and Settings Testing

The `backend/tests/test_settings_and_api.py` module verifies the FastAPI endpoints and database persistence. A key pattern used here is `configure_tmp_runtime`, which redirects the database path, workfolders, and log directories to a temporary path provided by `pytest`'s `tmp_path` fixture.

### Key Test Cases

| Test Function | Target Logic | Verification |
| :--- | :--- | :--- |
| `test_openai_key_is_masked` | `database.get_openai_settings` | Ensures API keys are returned as `********` to the frontend [backend/tests/test_settings_and_api.py:29-41](). |
| `test_masked_openai_key_is_not_saved_back` | `database.save_openai_settings` | Ensures that sending a masked key back to the API does not overwrite the real key in the DB [backend/tests/test_settings_and_api.py:43-62](). |
| `test_task_id_is_video_id_and_dedupes` | `main.create_task` | Validates that YouTube URLs are parsed for IDs and duplicate submissions do not create new tasks [backend/tests/test_settings_and_api.py:131-146](). |
| `test_delete_task_removes_session_log` | `database.delete_task` | Verifies that deleting a task cleans up the filesystem (logs and session folders) [backend/tests/test_settings_and_api.py:192-205](). |

Sources: [backend/tests/test_settings_and_api.py:13-27](), [backend/tests/test_settings_and_api.py:29-160]()

## Pipeline Orchestration Testing

Pipeline tests in `backend/tests/test_pipeline.py` verify the `PipelineRunner` state machine. These tests use `monkeypatch` to mock the heavy lifting stages (ASR, TTS, etc.) while testing the logic for stage progression, failure handling, and resuming from cache.

### Pipeline State Transitions

```mermaid
stateDiagram-v2
    [*] --> test_pipeline_marks_all_stages_succeeded
    test_pipeline_marks_all_stages_succeeded --> Succeeded: All _noop_stage calls finish
    
    [*] --> test_pipeline_fails_when_succeeded_stage_cache_is_missing
    test_pipeline_fails_when_succeeded_stage_cache_is_missing --> Failed: Artifact check fails

    [*] --> test_pipeline_failure_stops_following_stages
    test_pipeline_failure_stops_following_stages --> Failed: RuntimeError in _asr
```

### Resume Logic Verification
The function `test_pipeline_skips_already_succeeded_stages` verifies that if a task is resumed, the `PipelineRunner` checks `database.update_stage` status and skips stages that are already marked `succeeded`, provided the `PipelineArtifacts` (like `video_source.mp4`) exist on disk [backend/tests/test_pipeline.py:61-124]().

Sources: [backend/tests/test_pipeline.py:38-173]()

## Media Adapter Testing (FFmpeg)

The `backend/tests/test_ffmpeg.py` module focuses on the complex logic of subtitle generation and video synthesis.

### Subtitle Splitting and Styling
The tests verify that `split_subtitle_text` correctly handles punctuation and "protected" characters (like Chinese quotes `《》`) to prevent awkward line breaks in the middle of titles [backend/tests/test_ffmpeg.py:161-167]().

### Video Orientation Logic
The `test_video_orientation_uses_height_greater_than_width` test mocks `ffprobe` output to ensure the system correctly identifies "portrait" vs "landscape" videos, which triggers different font sizes and vertical margins in the final render [backend/tests/test_ffmpeg.py:10-17]().

| Orientation | Font Size (zh) | MarginV | Source Code Reference |
| :--- | :--- | :--- | :--- |
| Portrait | 12 | 70 | [backend/app/adapters/ffmpeg.py:25]() |
| Landscape | 24 | 5 | [backend/app/adapters/ffmpeg.py:25]() |

Sources: [backend/app/adapters/ffmpeg.py:10-40](), [backend/tests/test_ffmpeg.py:28-54]()

## Worker Thread Testing

The `backend/tests/test_worker.py` module ensures the background task queue correctly picks up tasks. It verifies that the worker:
1. Scans the database for existing `pending` tasks on startup [backend/tests/test_worker.py:11-13]().
2. Correcty processes new tasks added via the `enqueue` function while the worker is running [backend/tests/test_worker.py:26-30]().

The test uses a `threading.Event` to synchronize the test runner with the background worker thread [backend/tests/test_worker.py:17-28]().

Sources: [backend/tests/test_worker.py:1-31]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/web/public/qq-group-618246010.jpg](apps/web/public/qq-group-618246010.jpg)
- [backend/app/adapters/demucs.py](backend/app/adapters/demucs.py)
- [backend/app/adapters/ffmpeg.py](backend/app/adapters/ffmpeg.py)
- [backend/app/adapters/openai_translate.py](backend/app/adapters/openai_translate.py)
- [backend/app/adapters/voxcpm.py](backend/app/adapters/voxcpm.py)
- [backend/app/database.py](backend/app/database.py)
- [backend/app/pipeline.py](backend/app/pipeline.py)
- [backend/app/stages.py](backend/app/stages.py)
- [backend/tests/test_demucs_adapter.py](backend/tests/test_demucs_adapter.py)
- [backend/tests/test_ffmpeg.py](backend/tests/test_ffmpeg.py)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used in the YouDub-webui project. It serves as a reference for onboarding engineers to understand the specialized terminology and how it maps to specific code entities.

## Core Concepts

### Pipeline and Stages
The **Pipeline** is the core orchestration logic that transforms a source URL into a dubbed video. It consists of a fixed sequence of **Stages**, each responsible for a specific transformation (e.g., ASR, TTS).

*   **PipelineRunner**: The class that manages the execution of stages, error handling, and state persistence. [backend/app/pipeline.py:55-70]()
*   **STAGES**: A tuple of `StageSpec` objects defining the order and labels of the 9 processing steps. [backend/app/stages.py:12-22]()
*   **Stage Status**: Every stage transitions through `pending`, `running`, `succeeded`, or `failed`. [backend/app/database.py:49-54]()

### Artifacts and Sessions
*   **Session**: A unique directory within the `WORKFOLDER` dedicated to a single task. It typically follows a naming convention based on the uploader and video ID. [backend/app/pipeline.py:178-180]()
*   **PipelineArtifacts**: A dataclass used to track paths to intermediate files (JSONs, WAVs, MP4s) across the pipeline's lifespan. [backend/app/pipeline.py:18-31]()
*   **Workfolder**: The root directory defined in `.env` where all sessions are stored. [backend/app/config.py:10-10]()

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ASR Fix** | The process of re-segmenting raw Whisper word-level timestamps into clean, human-readable sentences suitable for translation. | [backend/app/stages.py:16-16]() |
| **BGM Mixing** | Combining the original background music (separated by Demucs) with the newly generated TTS audio using FFmpeg's `amix` filter. | [backend/app/adapters/ffmpeg.py:89-95]() |
| **CFG Value** | Classifier-Free Guidance value used in VoxCPM2 to control the strength of the text prompt relative to the reference audio. | [backend/app/adapters/voxcpm.py:80-80]() |
| **Hotwords** | Specific terminology or names extracted during the translation "preprocess" step to ensure consistency across the video. | [backend/app/adapters/openai_translate.py:26-29]() |
| **Netscape Format** | The specific cookie file format required by `yt-dlp` to authenticate with YouTube. | [README.md:85-85]() |
| **Portrait/Landscape** | Orientation detection used to adjust subtitle font sizes and vertical margins (`MarginV`). | [backend/app/adapters/ffmpeg.py:221-227]() |
| **Reference Audio** | A short clip of the original speaker's voice used by VoxCPM to clone the vocal characteristics for TTS. | [backend/app/adapters/voxcpm.py:41-48]() |
| **Stale Task** | A task left in a `running` or `queued` state in the DB after a backend crash/restart, which must be marked as `failed`. | [backend/app/database.py:102-128]() |

## Domain Mapping: Natural Language to Code

The following diagrams bridge the gap between high-level system concepts and the actual implementation entities in the codebase.

### Task Lifecycle Mapping
This diagram shows how a user's "Task" is represented across the Database and the Execution Worker.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTask["A Video Dubbing Job"]
    end

    subgraph "Code Entity Space (Database)"
        DB_Task["tasks table (id, status, current_stage)"]
        DB_Stages["task_stages table (task_id, name, progress)"]
    end

    subgraph "Code Entity Space (Execution)"
        Runner["PipelineRunner class"]
        Artifacts["PipelineArtifacts dataclass"]
        Worker["Worker (Single-thread FIFO)"]
    end

    UserTask -->|POST /api/tasks| DB_Task
    DB_Task -->|Foreign Key| DB_Stages
    Worker -->|Instantiates| Runner
    Runner -->|Updates| DB_Task
    Runner -->|Tracks| Artifacts
```
**Sources:** [backend/app/database.py:31-57](), [backend/app/pipeline.py:55-58]()

### Media Processing Data Flow
This diagram maps the conceptual "Audio/Video Pipeline" to the specific adapter functions and file system entities.

```mermaid
graph LR
    subgraph "System Logic"
        Download["Download Stage"]
        Separate["Separation Stage"]
        TTS["Synthesis Stage"]
        Merge["Final Merge"]
    end

    subgraph "Code Entities (Adapters)"
        YTDLP["yt-dlp adapter"]
        Demucs["separate_audio()"]
        VoxCPM["generate_tts()"]
        FFmpeg["merge_video()"]
    end

    subgraph "File System (Session Path)"
        V_Src["video_source.mp4"]
        A_Voc["audio_vocals.wav"]
        A_BGM["audio_bgm.wav"]
        A_Dub["audio_dubbing.wav"]
        V_Fin["video_final.mp4"]
    end

    Download --> YTDLP --> V_Src
    Separate --> Demucs --> A_Voc & A_BGM
    TTS --> VoxCPM --> A_Dub
    Merge --> FFmpeg --> V_Fin
```
**Sources:** [backend/app/pipeline.py:181-205](), [backend/app/adapters/demucs.py:27-31](), [backend/app/adapters/ffmpeg.py:89-95](), [backend/app/adapters/voxcpm.py:51-56]()

## Component Glossary

### Demucs
A source submodule used for music source separation. It extracts `vocals` and `bgm` (Background Music) from the source audio.
*   **Implementation**: `separate_audio` in `backend/app/adapters/demucs.py`.
*   **Progress Calculation**: Derived from `model_idx_in_bag` and `shift_idx`. [backend/app/adapters/demucs.py:15-24]()

### VoxCPM2
The Text-to-Speech (TTS) engine used for voice cloning.
*   **Reference Selection**: It attempts to use the original vocal segment as a reference; if too short (defined by `VOXCPM_MIN_REFERENCE_MS`), it falls back to the longest available segment. [backend/app/adapters/voxcpm.py:41-48]()
*   **Model Loading**: Models are downloaded via `modelscope` and cached in `MODEL_CACHE_DIR`. [backend/app/adapters/voxcpm.py:22-25]()

### FFmpeg Adapter
Handles complex audio stretching, mixing, and subtitle burning.
*   **Subtitle Splitting**: Logic to break long translated sentences into SRT fragments based on punctuation and protected pairs (like brackets). [backend/app/adapters/ffmpeg.py:115-125]()
*   **Styling**: Automatically selects fonts (e.g., `Noto Sans CJK SC` for Chinese) and sizes based on video orientation. [backend/app/adapters/ffmpeg.py:19-27]()

**Sources:**
- [backend/app/pipeline.py:18-31]()
- [backend/app/stages.py:12-22]()
- [backend/app/database.py:31-65]()
- [backend/app/adapters/demucs.py:15-24]()
- [backend/app/adapters/ffmpeg.py:19-27]()
- [backend/app/adapters/voxcpm.py:41-48]()
- [backend/app/adapters/openai_translate.py:26-39]()