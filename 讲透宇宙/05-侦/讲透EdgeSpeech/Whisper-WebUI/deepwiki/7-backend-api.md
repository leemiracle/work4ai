<!-- source: DeepWiki mcp.deepwiki.com · repo jhj0517/Whisper-WebUI · page 7 Backend API · fetched 2026-11-25 -->

# Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [backend/tests/test_backend_bgm_separation.py](backend/tests/test_backend_bgm_separation.py)
- [modules/utils/files_manager.py](modules/utils/files_manager.py)
- [modules/uvr/music_separator.py](modules/uvr/music_separator.py)
- [tests/test_config.py](tests/test_config.py)

</details>



The Backend API component of Whisper-WebUI provides RESTful endpoints that expose the core transcription, voice activity detection, and background music separation features as HTTP services. This enables headless operation and integration with other systems without requiring the Gradio web interface. For information about the web interface itself, see [Gradio Web Interface](#2.1).

## Architecture Overview

The Backend API is built using FastAPI, a modern, high-performance web framework for building APIs with Python. It implements a microservice architecture that separates concerns into distinct routers while sharing resources through dependency injection.

```mermaid
graph TD
    subgraph "Backend System"
        Main["main.py FastAPI Application"]
        
        subgraph "API Routers"
            TR["transcription_router"]
            VR["vad_router"]
            BR["bgm_separation_router"]
            TaskR["task_router"]
        end
        
        subgraph "Core Processing"
            Pipeline["Transcription Pipeline"]
            VAD["SileroVAD"]
            BGM["MusicSeparator"]
        end
        
        subgraph "Task Management"
            DB["SQLite Database"]
            Cache["Cache Directory"]
            TaskModel["Task Models"]
        end
        
        Main --> TR
        Main --> VR
        Main --> BR
        Main --> TaskR
        
        TR --> Pipeline
        VR --> VAD
        BR --> BGM
        
        TR --> TaskModel
        VR --> TaskModel
        BR --> TaskModel
        TaskR --> TaskModel
        
        TaskModel --> DB
        TaskModel -.-> Cache
    end
    
    Client["API Client"] --> Main
```

The system initializes resources during startup through FastAPI's lifespan management, which ensures proper resource allocation and cleanup.

Sources: [backend/main.py:1-92]()

## Server Lifecycle Management

The Backend API implements proper lifecycle management using FastAPI's `lifespan` context manager. This ensures that resources are properly initialized during startup and released during shutdown.

```mermaid
sequenceDiagram
    participant S as "Server"
    participant DB as "Database"
    participant P as "Pipeline"
    participant V as "VAD Model"
    participant B as "BGM Separator"
    participant C as "Cache Cleaner"
    
    Note over S: Server Start
    S->>DB: init_db()
    S->>P: get_pipeline()
    S->>V: get_vad_model()
    S->>B: get_bgm_separation_inferencer()
    S->>C: Start cache_thread
    
    Note over S,C: Server Running
    
    Note over S: Server Shutdown
    S->>P: Release
    S->>V: Release
    S->>B: Release
    C->>C: Thread terminates
```

During startup, the server:
1. Loads configuration from YAML files
2. Initializes the database
3. Prepares inference models
4. Starts background thread for cache cleanup

During shutdown, models are properly released to free VRAM.

Sources: [backend/main.py:34-56]()

## API Endpoints

The Backend API exposes several groups of endpoints:

### Transcription Endpoints

Endpoints for transcribing audio files with various processing options.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/transcribe` | POST | Transcribe an audio file |
| `/transcribe/youtube` | POST | Transcribe a YouTube video |
| `/transcribe/status/{task_id}` | GET | Get status of a transcription task |
| `/transcribe/result/{task_id}` | GET | Get result of a completed transcription |

### Voice Activity Detection Endpoints

Endpoints for processing audio files with VAD to identify speech segments.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/vad/process` | POST | Process an audio file with VAD |
| `/vad/status/{task_id}` | GET | Get status of a VAD processing task |
| `/vad/result/{task_id}` | GET | Get result of a completed VAD processing |

### BGM Separation Endpoints

Endpoints for separating vocals from background music in audio files.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/bgm-separation/process` | POST | Separate vocals from BGM |
| `/bgm-separation/status/{task_id}` | GET | Get status of a BGM separation task |
| `/bgm-separation/result/{task_id}` | GET | Get result of a completed BGM separation |

### Task Management Endpoints

Endpoints for managing long-running tasks.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tasks` | GET | List all tasks |
| `/tasks/{task_id}` | GET | Get details of a specific task |
| `/tasks/{task_id}/cancel` | POST | Cancel a running task |

Sources: [backend/main.py:80-83]()

## Task Management System

The Backend API implements an asynchronous task management system that allows long-running operations to be executed in the background, with clients checking status and retrieving results later.

```mermaid
flowchart TD
    Client["Client"] -->|"POST /endpoint"| API["API Router"]
    API -->|"Create Task"| DB[(Database)]
    API -->|"Return task_id"| Client
    
    API -->|"Process in background"| Worker["Task Processor"]
    Worker -->|"Update status"| DB
    Worker -->|"Save outputs"| Cache[("Cache Directory")]
    
    Client -->|"GET /status/{task_id}"| API
    API -->|"Fetch status"| DB
    API -->|"Return status"| Client
    
    Client -->|"GET /result/{task_id}"| API
    API -->|"Fetch result metadata"| DB
    API -->|"Fetch result files"| Cache
    API -->|"Return complete result"| Client
```

Tasks go through several states:
- PENDING: Task has been created but not yet started
- RUNNING: Task is currently being processed
- COMPLETED: Task has successfully completed
- FAILED: Task encountered an error during processing
- CANCELED: Task was canceled by the user

The system uses SQLite for task metadata storage and a file-based cache for storing output files.

## Cache Management

The backend includes a cache management system that automatically cleans up old files to prevent disk space issues. A background thread periodically scans the cache directory and removes files older than the configured TTL (Time-To-Live).

```mermaid
sequenceDiagram
    participant M as "main.py"
    participant C as "Cache Cleaner Thread"
    participant F as "File System"
    
    M->>C: Start thread(ttl, frequency)
    loop Every 'frequency' seconds
        C->>F: Find files older than 'ttl'
        F-->>C: Old files list
        C->>F: Delete old files
        C->>C: Sleep for 'frequency' seconds
    end
```

The cache TTL and cleanup frequency are configurable in the server configuration file.

Sources: [backend/main.py:21-31](), [backend/common/cache_manager.py]()

## Configuration Options

The Backend API is configured through YAML files and environment variables.

### Main Configuration File

Located at `configs/server_config.yaml`, this file contains settings for:
- Whisper model configuration (model size, compute type)
- VAD parameters
- BGM separation parameters
- Cache TTL and cleanup frequency

### Environment Variables

The backend also uses environment variables for sensitive configuration such as database connection strings. These can be set in a `.env` file located in the `configs` directory.

| Variable | Description | Default |
|----------|-------------|---------|
| `DB_URL` | SQLite database URL | `sqlite:///backend/db/tasks.db` |
| `TEST_ENV` | Set to "true" when running tests | `false` |

Sources: [backend/common/config_loader.py:1-25]()

## Deployment Options

The Backend API can be deployed in several ways:

### Direct Deployment

Run the main.py file directly:

```bash
cd backend
python main.py
```

### Docker Deployment

The Backend API is included in the Whisper-WebUI Docker container, so you can deploy it using Docker:

```bash
docker compose build
docker compose up
```

### Accessing the API

Once deployed, you can access:
- API documentation: `http://localhost:8000/docs`
- ReDoc alternative documentation: `http://localhost:8000/redoc`
- API endpoints: `http://localhost:8000/{endpoint}`

Sources: [Dockerfile:1-35](), [backend/main.py:85-92]()

## CORS Support

The API includes CORS middleware that allows cross-origin requests, making it easier to integrate with web applications hosted on different domains.

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "OPTIONS"],  # Disable DELETE
    allow_headers=["*"],
)
```

Sources: [backend/main.py:73-79]()

---

