<!-- source: DeepWiki mcp.deepwiki.com · repo AIMixer/ComfyUI_MiniMaxH3_Director · page 6 Backend Services and Media Library · fetched 2026-11-12 -->

# Backend Services and Media Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/http_routes.py
- lib/__init__.py

</details>



This page provides a high-level overview of the backend services, HTTP API endpoints, media helper libraries, and prompt enhancement subsystems that support the ComfyUI MiniMax H3 Director extension. These components bridge the gap between the frontend web UI and the core execution engine, handling asynchronous media uploads, asset management, automated shot detection, and prompt augmentation.

For deep technical details, implementation specifics, and complete API specifications, please refer to the dedicated child pages linked below:
- [HTTP API Routes](#6.1)
- [Media Helper Library (lib/)](#6.2)
- [Prompt Enhancer](#6.3)

---

## 6.1. HTTP API Routes

The director backend registers a suite of custom aiohttp endpoints under the `/minimax/director/*` namespace inside `director/http_routes.py` [director/http_routes.py:1](). These routes manage high-bandwidth operations such as chunked video uploads for timeline assets, reference audio extraction, video probing, input media listing, automated shot detection, segment cache status inspection and clearing, as well as pack and LoRA preview routes.

### API Routing Architecture
```mermaid
graph TD
    ClientUI["Frontend UI minimax_*.js"] -->|HTTP Request| Server[PromptServer]
    Server -->|Route Dispatch| HttpRoutes["director/http_routes.py"]
    HttpRoutes --> ChunkHandler["minimax_upload_video_chunk"]
    HttpRoutes --> MediaLister["_list_input_media"]
    HttpRoutes --> VideoProber["peek_video_size / probe_video"]
    HttpRoutes --> CacheRoute["Segment Cache Status & Clear"]
    ChunkHandler --> TempChunks["minimax_upload_chunks/"]
    MediaLister --> FolderInput["folder_paths.get_input_directory()"]

    style ClientUI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style HttpRoutes fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Sources: `director/http_routes.py:1-182`*

For complete endpoint paths, request/response payloads, and error handling behaviors, see [HTTP API Routes](#6.1).

---

## 6.2. Media Helper Library (`lib/`)

The reusable library modules located in `lib/` provide core helper routines for processing input assets before they reach the sampling pipeline. These include utilities for reference images (`ref_images`), reference audios (`ref_audios`), reference videos (`ref_videos`), image preparation (`image_prep.py`), automated shot detection (`shot_detect.py`), task modes (`task_modes.py`), and task prompts (`task_prompts.py`) [lib/__init__.py:1]().

### Media Helper Integration
```mermaid
graph TD
    DirectorPlan["DirectorPlan / SegmentPlan"] --> LibInit["lib/__init__.py"]
    LibInit --> ImagePrep["image_prep.py"]
    LibInit --> ShotDetect["shot_detect.py"]
    LibInit --> TaskModes["task_modes.py"]
    LibInit --> TaskPrompts["task_prompts.py"]
    ImagePrep --> ExecutorCore["execute_director_plan_core"]
    ShotDetect --> FL2VTimeline["fl2v_timeline.py"]

    style DirectorPlan fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LibInit fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Sources: `lib/__init__.py:1-2`*

For detailed documentation on each helper module and its role in plan creation and execution, see [Media Helper Library (lib/)](#6.2).

---

## 6.3. Prompt Enhancer

The Prompt Enhancer subsystem supplies intelligent prompt expansion and styling tools. It consists of runtime handlers (`prompt_enhance_runtime`), media connectors (`prompt_enhance_media`), dedicated HTTP routes (`prompt_enhance_routes`), library templates (`lib/prompt_enhancer`), and frontend widgets that allow users to iteratively refine their visual and auditory descriptions before execution.

For details on prompt templates, runtime execution flow, and UI widget integration, see [Prompt Enhancer](#6.3).

---

