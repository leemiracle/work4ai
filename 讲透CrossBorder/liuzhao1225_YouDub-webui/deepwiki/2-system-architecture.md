<!-- source: DeepWiki mcp.deepwiki.com · repo liuzhao1225/YouDub-webui · page 2 System Architecture · fetched 2026-11-17 -->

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

