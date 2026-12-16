<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · page 2 Backend · fetched 2026-11-12 -->

# Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/lib/api.ts
- frontend/src/store/projectStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py

</details>



This page describes the Python backend of LumenX Studio: its FastAPI application, the directory layout, and how the API layer, pipeline orchestrator, and specialist generators relate to one another. For details on individual subsystems, see the child pages linked in each section — for example, data models ([Data Models](#2.1)), the pipeline class ([ComicGen Pipeline](#2.2)), REST endpoints ([REST API Endpoints](#2.3)), and the AI integrations ([LLM Integration and Prompt Assembly](#2.4)–[Playground Backend Service](#2.8)).

---

## Directory Layout

All backend Python source lives under `src/`. The primary application code is in `src/apps/comic_gen/`, and shared utilities are in `src/utils/`. Additionally, `src/apps/playground/` contains a separate FastAPI application for the Playground feature.

```
src/
├── apps/
│   ├── comic_gen/
│   │   ├── api.py          # FastAPI application + all HTTP routes for comic generation
│   │   ├── pipeline.py     # ComicGenPipeline — central orchestrator
│   │   ├── models.py       # Pydantic data models for comic generation
│   │   ├── llm.py          # ScriptProcessor — LLM integration for script analysis and prompt polishing
│   │   ├── assets.py       # AssetGenerator — image generation for characters, scenes, props
│   │   ├── storyboard.py   # StoryboardGenerator — frame rendering
│   │   ├── video.py        # VideoGenerator — video generation (I2V, R2V, T2V)
│   │   ├── audio.py        # AudioGenerator — TTS/SFX/BGM
│   │   └── export.py       # ExportManager — FFmpeg merge/export
│   └── playground/
│       ├── api.py          # FastAPI application + HTTP routes for playground
│       ├── service.py      # Playground generation orchestration
│       ├── models.py       # Pydantic data models for playground
│       └── storage.py      # Persistence for playground generations
└── utils/
    ├── oss_utils.py        # OSSImageUploader, sign_oss_urls_in_data
    ├── system_check.py     # FFmpeg/dependency checks
    ├── provider_registry.py # Resolves provider backends
    ├── model_catalog.py    # Model catalog utilities
    └── __init__.py         # setup_logging, get_user_data_dir, get_logger
output/
├── projects.json           # Project state (written by ComicGenPipeline)
├── series.json             # Series state (written by ComicGenPipeline)
├── library_assets.json     # Global asset library state (written by ComicGenPipeline)
└── playground/             # Playground output directories
    ├── images/
    └── videos/
```

Sources: [src/apps/comic_gen/pipeline.py:1-21](), [src/apps/comic_gen/api.py:1-20](), [src/apps/comic_gen/api.py:70-71](), [src/apps/comic_gen/api.py:96-100](), [src/apps/comic_gen/api.py:111-114]()

---

## High-Level Architecture

The backend consists of two main FastAPI applications: the core comic generation pipeline (`src/apps/comic_gen`) and the Playground service (`src/apps/playground`). The `comic_gen` app includes the `ComicGenPipeline` orchestrator, which delegates tasks to specialized generators for script processing, asset generation, storyboard rendering, video generation, audio generation, and export. Both applications interact with external AI providers and Alibaba Cloud OSS for storage.

**Component architecture and call flow**

```mermaid
graph TD
    FE["Frontend (Next.js)"]
    API_COMIC["src/apps/comic_gen/api.py\nFastAPI app"]
    API_PLAY["src/apps/playground/api.py\nFastAPI app"]
    PIPE["src/apps/comic_gen/pipeline.py\nComicGenPipeline"]
    LLM_PROC["src/apps/comic_gen/llm.py\nScriptProcessor"]
    ASSET_GEN["src/apps/comic_gen/assets.py\nAssetGenerator"]
    SB_GEN["src/apps/comic_gen/storyboard.py\nStoryboardGenerator"]
    VID_GEN["src/apps/comic_gen/video.py\nVideoGenerator"]
    AUD_GEN["src/apps/comic_gen/audio.py\nAudioGenerator"]
    EXP_MGR["src/apps/comic_gen/export.py\nExportManager"]
    OSS_UTIL["src/utils/oss_utils.py\nOSSImageUploader"]
    DISK_COMIC["output/projects.json\noutput/series.json\noutput/library_assets.json"]
    DISK_PLAY["output/playground/"]
    AI_PROVIDERS["AI Providers\n(Dashscope, Kling, Vidu, etc.)"]
    OSS_STORAGE["Alibaba OSS"]

    FE -->|"HTTP REST /comic_gen"| API_COMIC
    FE -->|"HTTP REST /playground"| API_PLAY

    API_COMIC -->|"delegates all ops"| PIPE
    PIPE --> LLM_PROC
    PIPE --> ASSET_GEN
    PIPE --> SB_GEN
    PIPE --> VID_GEN
    PIPE --> AUD_GEN
    PIPE --> EXP_MGR
    PIPE -->|"_save_data / _load_data"| DISK_COMIC

    LLM_PROC --> AI_PROVIDERS
    ASSET_GEN --> AI_PROVIDERS
    VID_GEN --> AI_PROVIDERS
    AUD_GEN --> AI_PROVIDERS

    ASSET_GEN --> OSS_UTIL
    VID_GEN --> OSS_UTIL
    AUD_GEN --> OSS_UTIL
    OSS_UTIL --> OSS_STORAGE

    API_COMIC -->|"sign_oss_urls_in_data"| OSS_UTIL

    API_PLAY -->|"orchestrates generation"| AI_PROVIDERS
    API_PLAY -->|"persists data"| DISK_PLAY
    API_PLAY -->|"uploads assets"| OSS_UTIL
```

Sources: [src/apps/comic_gen/api.py:14-17](), [src/apps/comic_gen/pipeline.py:23-40](), [src/apps/comic_gen/api.py:70-71]()

---

## API Layer

The entry point for the comic generation workflow is the `FastAPI` application instance created in `src/apps/comic_gen/api.py` [src/apps/comic_gen/api.py:57](). A single `ComicGenPipeline` instance is created at module load and shared across all request handlers [src/apps/comic_gen/api.py:117](). The Playground feature has its own router mounted under `/playground` [src/apps/comic_gen/api.py:70-71]().

### Middleware and Static Files

| Configuration | Detail |
|---|---|
| CORS | `allow_origins=["*"]`, all methods and headers [src/apps/comic_gen/api.py:78-85]() |
| Cache headers | `Cache-Control: public, max-age=86400` on `/files/` paths [src/apps/comic_gen/api.py:88-93]() |
| Static mounts | `output/` directory served under multiple `/files/…` aliases, including `/files/playground` [src/apps/comic_gen/api.py:101-114]() |
| `.env` loading | `load_dotenv` at startup; also reloaded after `POST /config/env` [src/apps/comic_gen/api.py:66-67]() |

The static file mounts support legacy path variations (`/files/outputs/videos`, `/files/videos`, `/files/assets`, etc.) because older `projects.json` files may reference different path formats.

### Async Execution Model

Long-running operations (LLM calls, image generation, video generation) are never run directly in the async event loop. Two mechanisms are used:

1.  **`BackgroundTasks`** — FastAPI background tasks are used for asset generation, video task processing, and motion reference generation. The endpoint returns immediately with a task ID; the client polls `GET /tasks/{task_id}`.
2.  **`def` handlers** — By default, all new endpoints are `def` (not `async def`) to ensure blocking I/O runs on AnyIO's threadpool, preventing the event loop from freezing [src/apps/comic_gen/api.py:1-22]().

For details, see [REST API Endpoints](#2.3).

### OSS URL Signing

All responses pass through the `signed_response()` helper before being sent to the frontend [src/apps/comic_gen/api.py:159](). This function:

1.  Converts Pydantic models to `dict` via `model_dump()`.
2.  If `OSSImageUploader` is configured, calls `sign_oss_urls_in_data()` to recursively replace OSS object keys with time-limited signed URLs [src/apps/comic_gen/api.py:159-161]().
3.  Returns a `JSONResponse` directly (bypassing FastAPI's re-validation, which would strip extra fields).

For details, see [OSS Storage Integration](#3.4).

Sources: [src/apps/comic_gen/api.py:1-161]()

---

## Pipeline Orchestrator

`ComicGenPipeline` ([src/apps/comic_gen/pipeline.py:72]()) is the central class that the API layer calls for all comic generation operations. It owns:

-   All in-memory project state (`self.scripts: Dict[str, Script]`, `self.series_store: Dict[str, Series]`, `self.library_store: GlobalAssetLibrary`) [src/apps/comic_gen/pipeline.py:82-89]()
-   References to each specialist generator (`ScriptProcessor`, `AssetGenerator`, `StoryboardGenerator`, `VideoGenerator`, `AudioGenerator`, `ExportManager`) [src/apps/comic_gen/pipeline.py:75-80]()
-   The persistence files (`output/projects.json`, `output/series.json`, `output/library_assets.json`) [src/apps/comic_gen/pipeline.py:82-84]()
-   In-memory task registries (`asset_generation_tasks`, `video_generation_tasks`) [src/apps/comic_gen/pipeline.py:96-97]()
-   Logic for recovering orphan tasks after a backend restart [src/apps/comic_gen/pipeline.py:111-142]()

**ComicGenPipeline constructor and dependencies**

```mermaid
classDiagram
    class ComicGenPipeline {
        +scripts: Dict[str, Script]
        +series_store: Dict[str, Series]
        +library_store: GlobalAssetLibrary
        +data_file: str
        +series_data_file: str
        +library_data_file: str
        +asset_generation_tasks: Dict
        +video_generation_tasks: Dict
        +create_project(...)
        +reparse_project(...)
        +generate_assets(...)
        +generate_asset(...)
        +create_asset_generation_task(...)
        +process_asset_generation_task(...)
        +analyze_text_to_frames(...)
        +refine_frame_prompt(...)
        +generate_storyboard(...)
        +create_video_task(...)
        +process_video_task(...)
        +generate_audio(...)
        +merge_videos(...)
        +export_project(...)
        +_load_data()
        +_load_series_data()
        +_load_library_data()
        +_save_data()
        +_save_series_data()
        +_save_library_data()
        +_recover_orphan_tasks()
    }
    class ScriptProcessor {
        +parse_novel(...)
        +analyze_to_storyboard(...)
        +polish_storyboard_prompt(...)
        +analyze_script_for_styles(...)
    }
    class AssetGenerator {
        +generate_character(...)
        +generate_scene(...)
        +generate_prop(...)
        +generate_motion_ref(...)
    }
    class StoryboardGenerator {
        +generate_storyboard_frames(...)
    }
    class VideoGenerator {
        +create_video_task(...)
        +poll_video_task(...)
    }
    class AudioGenerator {
        +get_available_voices(...)
        +generate_dialogue_line(...)
        +generate_sfx(...)
        +generate_bgm(...)
    }
    class ExportManager {
        +render_project(...)
    }

    ComicGenPipeline --> ScriptProcessor : script_processor
    ComicGenPipeline --> AssetGenerator : asset_generator
    ComicGenPipeline --> StoryboardGenerator : storyboard_generator
    ComicGenPipeline --> VideoGenerator : video_generator
    ComicGenPipeline --> AudioGenerator : audio_generator
    ComicGenPipeline --> ExportManager : export_manager
```

Sources: [src/apps/comic_gen/pipeline.py:72-80](), [src/apps/comic_gen/pipeline.py:82-89]()

### State Persistence

Projects, series, and global library assets are stored as JSON in `output/projects.json`, `output/series.json`, and `output/library_assets.json` respectively. The `_load_data()`, `_load_series_data()`, `_load_library_data()` methods deserialize each entry as a Pydantic model, and `_save_data()`, `_save_series_data()`, `_save_library_data()` serialize them back [src/apps/comic_gen/pipeline.py:82-89](). A `threading.RLock` (`_save_lock`) prevents concurrent write races when background tasks complete simultaneously [src/apps/comic_gen/pipeline.py:85]().

### Orphan Task Recovery

On startup, `ComicGenPipeline` attempts to recover orphan video tasks. Since FastAPI's `BackgroundTasks` are in-memory, any restart of the Uvicorn server will clear the queue, leaving tasks on disk in a "pending" or "processing" state. The `_recover_orphan_tasks()` method [src/apps/comic_gen/pipeline.py:127-142]() sweeps these records and marks them as "failed" with a specific reason, allowing the frontend to display a "Retry" option instead of an eternal spinner. Auto-resume is intentionally not implemented to avoid potential double-charging from AI providers.

Sources: [src/apps/comic_gen/pipeline.py:72-153]()

---

## Production Pipeline Stages

The `ComicGenPipeline` methods map directly to the user workflow, orchestrating the various specialist generators.

| Step | User Action | Pipeline Method | Specialist |
|---|---|---|---|
| 1 | Create/analyze script | `create_project`, `reparse_project` | `ScriptProcessor.parse_novel` [src/apps/comic_gen/llm.py:12-13]() |
| 2 | Generate assets | `generate_asset`, `create_asset_generation_task` | `AssetGenerator` [src/apps/comic_gen/assets.py:1-20]() |
| 3 | Build storyboard | `analyze_text_to_frames`, `generate_storyboard_frames` | `ScriptProcessor`, `StoryboardGenerator` [src/apps/comic_gen/storyboard.py:1-15]() |
| 4 | Generate video clips | `create_video_task`, `process_video_task` | `VideoGenerator` [src/apps/comic_gen/video.py:1-18]() |
| 5 | Generate audio | `generate_audio`, `generate_dialogue_line` | `AudioGenerator` [src/apps/comic_gen/audio.py:1-20]() |
| 6 | Mix and merge | `merge_videos` | `ExportManager` [src/apps/comic_gen/export.py:1-15]() + FFmpeg |
| 7 | Export | `export_project` | `ExportManager` [src/apps/comic_gen/export.py:1-15]() |

For details, see [ComicGen Pipeline](#2.2).

Sources: [src/apps/comic_gen/pipeline.py:75-80]()

---

## Key Dependencies

| Package | Role |
|---|---|
| `fastapi` | HTTP framework, routing, request/response validation |
| `uvicorn` | ASGI server (runs the FastAPI app) |
| `pydantic` ≥ 2.0 | Data model definition and serialization |
| `dashscope` | SDK for Alibaba Cloud Qwen LLM and Wanx image/video models |
| `oss2` | Alibaba Cloud OSS client for file storage |
| `alibabacloud-videoenhan20200320` | SDK for video enhancement APIs |
| `python-dotenv` | `.env` file loading at startup and `set_key` for saving |
| `requests` | Direct HTTP calls for model APIs that lack SDK support |
| `python-multipart` | File upload support in FastAPI |
| `pyyaml` | YAML configuration files |
| `ffmpeg-python` | Pythonic wrapper for FFmpeg commands |
| `demucs` | Audio source separation (for voice/music/sfx extraction) |

Sources: [requirements.txt:1-24]()

---

## Configuration and Environment

The API reads all credentials from environment variables. On startup, `api.py` loads `.env` from the project root [src/apps/comic_gen/api.py:66-67](). The `POST /config/env` endpoint writes updated values back to either `.env` (development) or `~/.lumen-x/config.json` (packaged desktop build).

| Variable | Purpose |
|---|---|
| `DASHSCOPE_API_KEY` | Required for all AI model calls (LLM, image, video, audio) |
| `ALIBABA_CLOUD_ACCESS_KEY_ID` | OSS and video enhancement SDK authentication |
| `ALIBABA_CLOUD_ACCESS_KEY_SECRET` | OSS and video enhancement SDK authentication |
| `OSS_BUCKET_NAME` | Target OSS bucket for file storage |
| `OSS_ENDPOINT` | OSS regional endpoint URL |
| `OSS_BASE_PATH` | Key prefix within the OSS bucket (default: `lumenx`) |
| `LUMEN_X_PACKAGED` | Set to `"true"` in packaged desktop builds to use JSON config path |
| `KLING_PROVIDER_MODE` | Provider backend for Kling models (`dashscope` or `vendor`) [src/apps/comic_gen/models.py:113-116]() |
| `VIDU_PROVIDER_MODE` | Provider backend for Vidu models (`dashscope` or `vendor`) [src/apps/comic_gen/models.py:117-120]() |
| `PIXVERSE_PROVIDER_MODE` | Provider backend for Pixverse models (`dashscope` or `vendor`) [src/apps/comic_gen/models.py:121-124]() |
| `KLING_ACCESS_KEY` | Access key for Kling vendor mode |
| `KLING_SECRET_KEY` | Secret key for Kling vendor mode |
| `VIDU_API_KEY` | API key for Vidu vendor mode |

For the packaged application context, see [Desktop Application and Packaging](#5).

Sources: [src/apps/comic_gen/api.py:258-392](), [src/apps/comic_gen/models.py:113-124](), [frontend/src/lib/api.ts:83-96]()

---

## Child Pages

Each subsystem has a dedicated page with full implementation details:

-   **[Data Models](#2.1)** — All Pydantic models in `src/apps/comic_gen/models.py`
-   **[ComicGen Pipeline](#2.2)** — Full method surface of `ComicGenPipeline`
-   **[REST API Endpoints](#2.3)** — All HTTP routes in `src/apps/comic_gen/api.py`
-   **[LLM Integration and Prompt Assembly](#2.4)** — `ScriptProcessor` in `src/apps/comic_gen/llm.py` and prompt assembly
-   **[Asset Generation](#2.5)** — `AssetGenerator` in `src/apps/comic_gen/assets.py`
-   **[Storyboard, Video and Export](#2.6)** — `StoryboardGenerator`, `VideoGenerator`, and `ExportManager`
-   **[Audio and Voice](#2.7)** — `AudioGenerator` and `src/audio/tts.py`
-   **[Playground Backend Service](#2.8)** — `src/apps/playground` architecture and functionality

---

