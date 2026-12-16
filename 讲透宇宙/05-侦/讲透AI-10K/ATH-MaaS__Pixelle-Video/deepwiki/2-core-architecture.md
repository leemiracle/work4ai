<!-- source: DeepWiki mcp.deepwiki.com · repo ATH-MaaS/Pixelle-Video · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/__init__.py](pixelle_video/__init__.py)
- [pixelle_video/pipelines/__init__.py](pixelle_video/pipelines/__init__.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/utils/__init__.py](pixelle_video/utils/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The Pixelle-Video architecture is built around a centralized service hub that orchestrates specialized AI services and a flexible pipeline system. It utilizes a strategy pattern to support diverse video generation workflows—from standard text-to-video to asset-driven and digital human synthesis—while maintaining a unified interface for the Web UI and REST API.

### High-Level System Overview

The system is divided into three primary layers:
1.  **Interface Layer**: The Streamlit Web UI and FastAPI REST API.
2.  **Orchestration Layer**: The `PixelleVideoCore` hub and the `Pipeline` system.
3.  **Service Layer**: Atomic providers for LLM, TTS, Media (ComfyUI/API), and Video processing.

The following diagram illustrates the relationship between these layers and the specific code entities involved.

**System Entity Map**
```mermaid
graph TD
    subgraph "Interface Layer"
        [WebUI] --> [PixelleVideoCore]
        [FastAPI_Router] --> [PixelleVideoCore]
    end

    subgraph "Orchestration Layer (pixelle_video/service.py)"
        [PixelleVideoCore] --> [StandardPipeline]
        [PixelleVideoCore] --> [AssetBasedPipeline]
        [PixelleVideoCore] --> [CustomPipeline]
        [PixelleVideoCore] -- "manages" --> [LLMService]
        [PixelleVideoCore] -- "manages" --> [TTSService]
        [PixelleVideoCore] -- "manages" --> [MediaService]
    end

    subgraph "Service Layer (pixelle_video/services/)"
        [StandardPipeline] --> [FrameProcessor]
        [FrameProcessor] --> [VideoService]
        [FrameProcessor] --> [PersistenceService]
        [MediaService] --> [ComfyKit]
    end
```
Sources: [pixelle_video/service.py:43-74](), [pixelle_video/services/__init__.py:13-27]()

---

### PixelleVideoCore Service Hub

`PixelleVideoCore` acts as the central registry and lifecycle manager for the entire application. It is responsible for initializing all sub-services, managing configuration hot-reloads via `ConfigManager`, and providing a simplified `generate_video` dispatch method.

Key responsibilities include:
*   **Lazy Initialization**: Services like `ComfyKit` are initialized only when needed to save resources [pixelle_video/service.py:87-89]().
*   **Config-Hash Reloading**: The hub detects changes in `config.yaml` by hashing the configuration and recreates service instances (like `TTSService` or `MediaService`) if the hash changes [pixelle_video/service.py:163-171]().
*   **Pipeline Registry**: It maintains a mapping of available generation strategies (e.g., "standard", "asset_based") [pixelle_video/service.py:101-102]().

For details, see [PixelleVideoCore Service Hub](#2.1).

**Sources**: [pixelle_video/service.py:43-106](), [pixelle_video/service.py:159-177]()

---

### Pipeline System

The pipeline system uses a Template Method pattern to define the lifecycle of video generation. Most pipelines inherit from `LinearVideoPipeline`, which enforces a structured eight-step execution flow.

**Pipeline Execution Flow**
```mermaid
sequenceDiagram
    participant P as LinearVideoPipeline
    participant C as PipelineContext
    participant S as Services

    P->>C: 1. setup_environment()
    P->>S: 2. generate_content() (LLM)
    P->>S: 3. determine_title() (LLM)
    P->>S: 4. plan_visuals() (Prompts)
    P->>S: 5. produce_frames() (FrameProcessor)
    P->>S: 6. assemble_video() (FFmpeg)
    P->>S: 7. post_production() (BGM/Watermark)
    P->>P: 8. finalize()
```

The system supports several concrete implementations:
*   **StandardPipeline**: The default text-to-video workflow [pixelle_video/pipelines/standard.py:55-74]().
*   **AssetBasedPipeline**: A workflow that uses user-provided images/videos as the primary content source [pixelle_video/pipelines/asset_based.py:1-25]().
*   **CustomPipeline**: A template for developers to implement unique generation logic [pixelle_video/pipelines/custom.py:39-64]().

For details, see [Pipeline System](#2.2).

**Sources**: [pixelle_video/pipelines/linear.py:21-29](), [pixelle_video/pipelines/standard.py:78-106](), [pixelle_video/pipelines/custom.py:127-153]()

---

### Data Models

Communication between the UI, the Core hub, and the Services is standardized using Pydantic data models. These models ensure type safety and consistent state management across the asynchronous pipeline.

| Model | Purpose | Location |
| :--- | :--- | :--- |
| `Storyboard` | The master plan for a video, containing all frames and global config. | `pixelle_video/models/storyboard.py` |
| `PipelineContext` | Volatile state object passed between pipeline steps. | `pixelle_video/pipelines/linear.py` |
| `VideoGenerationResult` | Final output containing the video path and task metadata. | `pixelle_video/models/storyboard.py` |
| `ProgressEvent` | Standardized object for reporting real-time status to the UI/API. | `pixelle_video/models/progress.py` |

For details, see [Data Models](#2.3).

**Sources**: [pixelle_video/pipelines/standard.py:31-37](), [pixelle_video/pipelines/custom.py:30-36](), [pixelle_video/pipelines/linear.py:21-29]()

---

