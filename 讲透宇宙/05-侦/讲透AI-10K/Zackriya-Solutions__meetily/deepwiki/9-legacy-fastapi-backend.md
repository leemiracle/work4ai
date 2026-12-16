<!-- source: DeepWiki mcp.deepwiki.com · repo Zackriya-Solutions/meetily · page 9 Legacy FastAPI Backend · fetched 2026-11-19 -->

# Legacy FastAPI Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CLAUDE.md](CLAUDE.md)
- [backend/.gitignore](backend/.gitignore)
- [backend/API_DOCUMENTATION.md](backend/API_DOCUMENTATION.md)
- [backend/README.md](backend/README.md)
- [backend/SCRIPTS_DOCUMENTATION.md](backend/SCRIPTS_DOCUMENTATION.md)
- [backend/app/db.py](backend/app/db.py)
- [backend/app/main.py](backend/app/main.py)
- [backend/app/transcript_processor.py](backend/app/transcript_processor.py)
- [backend/build_whisper.cmd](backend/build_whisper.cmd)
- [backend/build_whisper.sh](backend/build_whisper.sh)
- [backend/clean_start_backend.sh](backend/clean_start_backend.sh)
- [backend/download-ggml-model.cmd](backend/download-ggml-model.cmd)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/set_env.sh](backend/set_env.sh)
- [backend/start_with_output.ps1](backend/start_with_output.ps1)
- [backend/temp.env](backend/temp.env)
- [frontend/API.md](frontend/API.md)
- [frontend/README.md](frontend/README.md)

</details>



This page documents the standalone Python backend located in the `backend/` directory. It is an **archived, self-contained variant** of the Meetily server that predates the primary Tauri/Rust application. It runs as a separate HTTP service (port 5167) alongside a companion `whisper-server` (port 8178).

Meetily no longer uses this backend as the supported application path. The current application is a self-contained Tauri desktop app where local transcription, storage, and summary workflows are handled by the bundled desktop app rather than a separate FastAPI service [backend/README.md:6-15]().

---

## System Overview

The legacy backend consists of two cooperating processes:

| Process | Port | Technology | Role |
|---|---|---|---|
| FastAPI app (`main.py`) | 5167 | Python / uvicorn | Meeting management, LLM orchestration, storage |
| whisper-server | 8178 | C++ (whisper.cpp) | Real-time audio transcription via HTTP |

The FastAPI app manages all persistent state in a local SQLite file (`meeting_minutes.db`). LLM calls for summarization are dispatched to external providers (Ollama, Claude, Groq, OpenAI) via the `TranscriptProcessor`.

**Legacy System Entity Mapping:**

```mermaid
flowchart TD
    Client["HTTP Client (Next.js Dev Server)"]
    
    subgraph FastAPI_Process ["FastAPI Process (port 5167)"]
        MainApp["main.py (FastAPI)"]
        SP["SummaryProcessor"]
        TP["TranscriptProcessor"]
        DBM["DatabaseManager (db.py)"]
        SV["SchemaValidator"]
    end

    subgraph External_Inference ["Inference Services"]
        WS["whisper-server (port 8178)"]
        Ollama["Ollama API"]
        LLM["External LLM APIs (OpenAI/Groq)"]
    end

    DB_File[("meeting_minutes.db")]

    Client -->|"REST API"| MainApp
    MainApp --> SP
    SP --> TP
    TP --> Ollama
    TP --> LLM
    MainApp --> DBM
    DBM --> SV
    DBM -.->|"aiosqlite"| DB_File
    Client -->|"Inference Request"| WS
```
Sources: [backend/app/main.py:37-54](), [backend/app/db.py:20-25](), [backend/README.md:29-31]()

---

## FastAPI Application (`main.py`)

The application entry point is [backend/app/main.py](), instantiated as a FastAPI app with wide CORS permissions for development [backend/app/main.py:37-51]().

### Core Components
- **`DatabaseManager`**: A global instance used for meeting management and persistence [backend/app/main.py:54]().
- **`SummaryProcessor`**: A thread-safe handler for processing summaries [backend/app/main.py:110-121](). It initializes the `TranscriptProcessor` [backend/app/main.py:117]().

### Data Models (Pydantic)
The backend defines several models for structured communication:
- `Transcript`: Represents a segment with text and `audio_start_time`/`audio_end_time` [backend/app/main.py:57-64]().
- `SaveTranscriptRequest`: Used to persist transcript segments and meeting folder paths [backend/app/main.py:84-88]().
- `TranscriptRequest`: Defines the parameters for summarization, including `chunk_size`, `overlap`, and `custom_prompt` [backend/app/main.py:100-108]().

Sources: [backend/app/main.py:37-121]()

---

## Summary and Transcript Processing

The summarization logic is split between a background task coordinator and a provider-specific processor.

### `TranscriptProcessor`
Located in `backend/app/transcript_processor.py`, this class handles the logic for:
1.  **Chunking**: Splitting large transcripts into manageable segments based on `chunk_size` and `overlap` [backend/app/main.py:129-141]().
2.  **Provider Routing**: Dispatching chunks to providers like `ollama`, `groq`, `openai`, or `anthropic` [backend/app/main.py:89-98]().

### Background Task Flow
When a user requests a summary via `POST /process-transcript`, the following flow occurs:
1.  The endpoint creates a process entry in the database with status `PENDING` [backend/app/main.py:482]().
2.  A FastAPI `BackgroundTasks` is triggered, calling `process_transcript_background` [backend/app/main.py:494-500]().
3.  The task iterates through chunks, calls the LLM, and aggregates results (Action Items, Key Points, Summary) [backend/app/main.py:284-441]().
4.  Upon completion, the `summary_processes` table is updated with the final JSON result [backend/app/main.py:452-458]().

Sources: [backend/app/main.py:123-156](), [backend/app/main.py:245-458]()

---

## Data Layer (`db.py`)

The `DatabaseManager` handles all SQLite interactions using `aiosqlite` for asynchronous operations [backend/app/db.py:1]().

### Schema and Migrations
The database is initialized via `_legacy_init_db`, which creates the following core tables:
- `meetings`: Stores `id`, `title`, and `folder_path` [backend/app/db.py:51-59]().
- `transcripts`: Stores segments linked to `meeting_id` with timing data [backend/app/db.py:69-83]().
- `summary_processes`: Tracks AI processing status (PENDING, completed, error) and stores the `result` [backend/app/db.py:100-115]().
- `settings` / `transcript_settings`: Stores API keys for various providers [backend/app/db.py:132-157]().

The manager includes `ALTER TABLE` logic to migrate older schemas, such as adding the `folder_path` column to existing installations [backend/app/db.py:61-66]().

### Schema Validation
A `SchemaValidator` class is utilized during initialization to ensure database integrity before the API starts accepting requests [backend/app/db.py:25-37]().

Sources: [backend/app/db.py:20-159]()

---

## Execution and Tooling

### Startup Scripts
- **`clean_start_backend.sh`**: A comprehensive bash script for macOS/Linux that checks for existing processes, allows model selection (e.g., `small`, `base`, `large-v3-turbo`), downloads missing GGML models, and starts both the `whisper-server` and the FastAPI app [backend/clean_start_backend.sh:1-248]().
- **`start_with_output.ps1`**: The PowerShell equivalent for Windows environments, managing process termination and directory setup [backend/start_with_output.ps1:1-38]().

### Build Process
The `build_whisper.sh` script automates the compilation of the `whisper.cpp` server:
1.  Updates git submodules [backend/build_whisper.sh:42]().
2.  Copies custom server files into the `whisper.cpp` examples directory [backend/build_whisper.sh:58]().
3.  Compiles the binary using `cmake` and `make` [backend/build_whisper.sh:73-76]().
4.  Packages the binary, models, and a `run-server.sh` script into a `whisper-server-package` directory [backend/build_whisper.sh:81-99]().

Sources: [backend/clean_start_backend.sh:171-248](), [backend/build_whisper.sh:39-99](), [backend/start_with_output.ps1:1-38]()

---

## Comparison with Tauri Backend

The legacy backend represents a decoupled architecture, whereas the current Meetily app is integrated.

| Feature | Legacy Backend (`/backend`) | Current Tauri Backend (`/frontend/src-tauri`) |
|---|---|---|
| **Language** | Python (FastAPI) | Rust |
| **ASR Engine** | Standalone `whisper-server` (C++) | Embedded `WhisperEngine` (Rust) |
| **LLM Orchestration** | `pydantic-ai` Agents | `llama-helper` Sidecar & Rust Clients |
| **IPC** | REST API (HTTP) | Tauri Commands / Events |
| **Deployment** | Docker / Manual Scripts | Single Binary Executable |

Sources: [backend/README.md:6-15](), [CLAUDE.md:7-18]()

---

