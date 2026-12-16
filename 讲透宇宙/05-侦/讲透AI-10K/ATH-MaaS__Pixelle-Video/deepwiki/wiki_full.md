# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [pixelle_video/__init__.py](pixelle_video/__init__.py)
- [pixelle_video/pipelines/__init__.py](pixelle_video/pipelines/__init__.py)
- [pixelle_video/utils/__init__.py](pixelle_video/utils/__init__.py)
- [pyproject.toml](pyproject.toml)
- [resources/discord.png](resources/discord.png)
- [resources/flow.png](resources/flow.png)
- [resources/flow_en.png](resources/flow_en.png)
- [resources/webui.png](resources/webui.png)
- [resources/webui_en.png](resources/webui_en.png)
- [resources/wechat.png](resources/wechat.png)
- [uv.lock](uv.lock)

</details>



Pixelle-Video is an AI-powered automated short video engine designed to transform a single text topic or script into a complete, high-quality video. By orchestrating multiple AI capabilities—including Large Language Models (LLMs), Text-to-Speech (TTS), image/video generation, and HTML-based frame composition—it provides a "zero-threshold" creation experience [README.md:1-26]().

The system is built on a modular, convention-based architecture that allows for flexible swapping of AI providers (e.g., OpenAI, DashScope, Kling) and generation workflows [README.md:50-63](), [pixelle_video/__init__.py:13-17]().

## Core Capabilities

Pixelle-Video automates the entire video production lifecycle:
*   **Script Generation:** Automatically crafts narrations and visual plans from simple topics [README.md:20]().
*   **Media Synthesis:** Generates consistent AI images or video clips (e.g., via WAN 2.1) tailored to the script [README.md:53-55]().
*   **Voice & Audio:** Synthesizes narration using various TTS engines (Edge-TTS, Index-TTS) and mixes background music (BGM) [README.md:56-58]().
*   **Visual Styling:** Uses a template system to render HTML-based overlays, captions, and layouts at various resolutions (Portrait, Landscape, Square) [README.md:59-60]().

### System Architecture Overview

The following diagram illustrates how the core system components relate to the code entities that manage them.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Interface Layer"
        WebUI["Streamlit Web UI"]
        API["FastAPI Server"]
    end

    subgraph "Core Service Hub (PixelleVideoCore)"
        Core["pixelle_video.service:PixelleVideoCore"]
        Config["pixelle_video.config:ConfigManager"]
        Pipeline["pixelle_video.pipelines.base:BasePipeline"]
    end

    subgraph "Subsystems"
        LLM["LLMService"]
        TTS["TTSService"]
        Media["MediaService / APIProviderMediaService"]
        Video["VideoService (FFmpeg)"]
    end

    WebUI --> Core
    API --> Core
    Core --> Config
    Core --> Pipeline
    Pipeline --> LLM
    Pipeline --> TTS
    Pipeline --> Media
    Pipeline --> Video
```
**Sources:** [pixelle_video/service.py:46-47](), [pixelle_video/__init__.py:46-47](), [README.md:65-73]()

---

## The Four-Stage Pipeline

Pixelle-Video operates on a modular four-stage process that moves from abstract concepts to a final video file [README.md:65-71]().

| Stage | Code Responsibility | Description |
| :--- | :--- | :--- |
| **1. Scripting** | `content_generators.py` | LLM generates a structured narration script and splits it into logical scenes. |
| **2. Visual Planning** | `plan_visuals` (Pipeline Step) | LLM creates specific image/video prompts for each scene based on the narration. |
| **3. Frame Production** | `FrameProcessor` | Concurrent generation of audio, media (images/video), and HTML rendering for each scene. |
| **4. Assembly** | `VideoService` | Concatenates segments, applies BGM, and performs final FFmpeg encoding. |

**Pipeline Execution Flow**
```mermaid
sequenceDiagram
    participant U as User/API
    participant P as LinearVideoPipeline
    participant L as LLMService
    participant F as FrameProcessor
    participant V as VideoService

    U->>P: execute(text, config)
    P->>L: generate_narrations()
    P->>L: plan_visuals()
    loop For Each Scene
        P->>F: process_frame()
        F->>F: Generate Audio & Media
        F->>F: Render HTML Frame
    end
    P->>V: concat_videos()
    P->>V: add_bgm()
    V-->>U: Final Video Path
```
**Sources:** [README.md:65-73](), [pixelle_video/pipelines/linear.py:21-22](), [pixelle_video/pipelines/standard.py:22]()

---

## Specialized Pipelines

Beyond standard text-to-video, the system includes specialized pipelines for different creative needs [README_EN.md:35-46]():

*   **Asset-Based Pipeline:** Analyzes user-uploaded images/videos via VLM to generate a cohesive story around existing media [README.md:46]().
*   **Digital Human Pipeline:** Orchestrates lip-sync and character synthesis for talking-head videos [README.md:38]().
*   **Action Transfer:** Applies motion from a reference video to a target static image [README.md:37]().
*   **Image-to-Video:** Animates static images using text-guided motion prompts [README.md:38]().

For details on how these pipelines are structured, see [Pipeline System](#2.2) and [Specialized Pipelines](#4).

---

## Next Steps

To begin using or developing for Pixelle-Video, refer to the following guides:

*   **[Getting Started](#1.1):** Installation instructions for Windows (All-in-one), Docker, or Source-based setups.
*   **[Configuration Reference](#1.2):** Detailed guide for `config.yaml` to set up your LLM and Media API keys.
*   **[Core Architecture](#2):** A deep dive into the `PixelleVideoCore` service hub and the pipeline strategy pattern.

**Sources:** [README.md:182-225](), [pixelle_video/__init__.py:18-44]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreate.sh](.devcontainer/postCreate.sh)
- [.devcontainer/postStart.sh](.devcontainer/postStart.sh)
- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [NOTICE](NOTICE)
- [api/__init__.py](api/__init__.py)
- [api/dependencies.py](api/dependencies.py)
- [docker-compose.yml](docker-compose.yml)
- [docker-start.sh](docker-start.sh)
- [docs/en/getting-started/installation.md](docs/en/getting-started/installation.md)
- [docs/en/getting-started/quick-start.md](docs/en/getting-started/quick-start.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/zh/getting-started/installation.md](docs/zh/getting-started/installation.md)
- [docs/zh/getting-started/quick-start.md](docs/zh/getting-started/quick-start.md)
- [docs/zh/index.md](docs/zh/index.md)
- [packaging/windows/README.md](packaging/windows/README.md)
- [packaging/windows/build.py](packaging/windows/build.py)
- [packaging/windows/config/build_config.yaml](packaging/windows/config/build_config.yaml)
- [packaging/windows/requirements.txt](packaging/windows/requirements.txt)
- [packaging/windows/templates/README.txt](packaging/windows/templates/README.txt)
- [packaging/windows/templates/start.bat](packaging/windows/templates/start.bat)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)
- [pixelle_video/utils/os_util.py](pixelle_video/utils/os_util.py)
- [start_web.bat](start_web.bat)
- [start_web.sh](start_web.sh)

</details>



This page provides a technical guide for setting up Pixelle-Video. It covers installation via Windows portable bundles, source code, and Docker, as well as the initial configuration required to launch the Web UI and API services.

## Installation Options

Pixelle-Video supports three primary deployment methods depending on the user's environment and technical requirements.

### 1. Windows All-in-One (Portable)
Designed for end-users, this method provides a pre-packaged environment including a Python 3.11 embedded runtime and FFmpeg binaries [packaging/windows/config/build_config.yaml:10-21]().

*   **Requirements**: Windows 10/11 (64-bit), 4GB RAM [packaging/windows/templates/README.txt:67-68]().
*   **Setup**: Extract the zip package and run `start.bat`.
*   **Mechanism**: The `start.bat` script configures the environment by setting `PYTHON_HOME`, adding FFmpeg to the `PATH`, and defining `PIXELLE_VIDEO_ROOT` for reliable path resolution [packaging/windows/templates/start.bat:11-22](). It then launches the Web UI via `streamlit` [packaging/windows/templates/start.bat:33]().

### 2. Source Installation (Developer)
For developers wanting to modify the code or run in a custom Linux/macOS environment.

*   **Prerequisites**: Python 3.11, FFmpeg, and the `uv` package manager.
*   **Dependency Management**: The project uses `uv` for fast, reproducible builds [pyproject.toml]().
*   **Steps**:
    1.  Clone the repository.
    2.  Install dependencies: `uv sync`.
    3.  Install Playwright browser: `uv run playwright install --with-deps chromium`.
    4.  Launch Web UI: `bash start_web.sh` or `uv run streamlit run web/app.py` [start_web.sh:8]().

### 3. Docker Deployment
Best for server-side deployment or isolated testing.

*   **Images**: The `Dockerfile` is based on `python:3.11-slim` and includes `ffmpeg`, `fonts-noto-cjk`, and `playwright` [Dockerfile:4-55]().
*   **Orchestration**: `docker-compose.yml` defines three services:
    *   `init`: Ensures `config.yaml` exists by copying from `config.example.yaml` if missing [docker-compose.yml:15-32]().
    *   `api`: Runs the FastAPI server on port 8000 [docker-compose.yml:36-43]().
    *   `web`: Runs the Streamlit UI on port 8501 [docker-compose.yml:77-84]().

**Sources**: [Dockerfile:1-78](), [docker-compose.yml:1-123](), [packaging/windows/config/build_config.yaml:1-85](), [packaging/windows/templates/start.bat:1-44](), [start_web.sh:1-10]().

---

## First-Run Setup

Upon the first launch, the system requires configuration of AI providers (LLM, TTS, and Media Generation).

### Path Resolution
The system relies on `PIXELLE_VIDEO_ROOT` to locate resources. The utility `get_pixelle_video_root_path` checks this environment variable, falling back to the current working directory [pixelle_video/utils/os_util.py:27-45](). Key directories (`data/`, `output/`, `temp/`) are resolved relative to this root [pixelle_video/utils/os_util.py:62-158]().

### Configuration Flow
Users typically configure the system via the Web UI "Settings" tab. Changes are saved to `config.yaml` [packaging/windows/templates/README.txt:25-32]().

1.  **LLM Settings**: API Key, Base URL, and Model (e.g., GPT-4o, Qwen).
2.  **TTS Settings**: Choose between `local` (Edge TTS) or `comfyui` mode [pixelle_video/services/tts_service.py:114-118]().
3.  **Media Generation**: Configure local ComfyUI URLs or RunningHub API keys [packaging/windows/templates/README.txt:45-46]().

**Sources**: [pixelle_video/utils/os_util.py:27-158](), [pixelle_video/services/tts_service.py:114-118](), [packaging/windows/templates/README.txt:22-52]().

---

## Launching the Services

### Web UI (Streamlit)
The Web UI is the primary interface for video generation. It can be started using:
*   **Windows**: `start.bat`
*   **Linux/macOS**: `bash start_web.sh`
*   **Docker**: `docker-compose up web`

The interface defaults to port `8501`.

### API Server (FastAPI)
The API server provides programmatic access to the generation pipeline.
*   **Command**: `uv run python api/app.py --host 0.0.0.0 --port 8000` [docker-compose.yml:43]().
*   **Health Check**: Available at `/health` [docker-compose.yml:63]().

---

## System Initialization Diagram

The following diagram illustrates the boot process and how the system bridges environment configuration to code entities.

**Title: System Boot and Service Discovery**
```mermaid
graph TD
    subgraph "Environment Space"
        ENV_ROOT["PIXELLE_VIDEO_ROOT (Env Var)"]
        CONF_FILE["config.yaml"]
    end

    subgraph "Code Entity Space (pixelle_video/utils/os_util.py)"
        OS_UTIL["os_util.py"]
        GET_ROOT["get_pixelle_video_root_path()"]
        ENSURE_ROOT["ensure_pixelle_video_root_path()"]
    end

    subgraph "Service Layer (pixelle_video/services/)"
        CORE["PixelleVideoCore (service.py)"]
        TTS["TTSService (tts_service.py)"]
        COMFY["ComfyBaseService"]
    end

    ENV_ROOT --> GET_ROOT
    GET_ROOT --> ENSURE_ROOT
    CONF_FILE --> CORE
    CORE --> TTS
    TTS --"inherits"--> COMFY
    ENSURE_ROOT --"provides paths to"--> CORE
```
**Sources**: [pixelle_video/utils/os_util.py:27-59](), [pixelle_video/services/tts_service.py:30-62]().

---

## Deployment Data Flow

This diagram shows how data persists across different installation types (Docker vs. Local).

**Title: Data Persistence and Resource Mapping**
```mermaid
graph LR
    subgraph "Storage"
        DATA["/app/data"]
        OUT["/app/output"]
        TEMP["/app/temp"]
    end

    subgraph "Internal Logic (os_util.py)"
        F_DATA["get_data_path()"]
        F_OUT["get_output_path()"]
        F_TEMP["get_temp_path()"]
    end

    subgraph "Task Execution"
        TASK["create_task_output_dir()"]
        BYTES["save_bytes_to_file()"]
    end

    F_DATA --> DATA
    F_OUT --> OUT
    F_TEMP --> TEMP

    TASK --> F_OUT
    BYTES --> F_TEMP
```
**Sources**: [pixelle_video/utils/os_util.py:82-158](), [pixelle_video/utils/os_util.py:160-252]().

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [config.example.yaml](config.example.yaml)
- [docs/en/reference/config-schema.md](docs/en/reference/config-schema.md)
- [docs/en/user-guide/workflows.md](docs/en/user-guide/workflows.md)
- [docs/zh/reference/config-schema.md](docs/zh/reference/config-schema.md)
- [docs/zh/user-guide/workflows.md](docs/zh/user-guide/workflows.md)
- [pixelle_video/config/__init__.py](pixelle_video/config/__init__.py)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/llm_presets.py](pixelle_video/llm_presets.py)
- [pixelle_video/services/llm_service.py](pixelle_video/services/llm_service.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/settings.py](web/components/settings.py)

</details>



This page provides a comprehensive technical reference for the Pixelle-Video configuration system. The system utilizes a centralized `config.yaml` file, managed by a singleton `ConfigManager` with strict schema validation via Pydantic.

## Configuration Architecture

The configuration system is designed for high availability and hot-reloading. The `ConfigManager` acts as the single source of truth, loading data from `config.yaml` into a structured `PixelleVideoConfig` object [pixelle_video/config/manager.py:25-30]().

### Configuration Flow Diagram
This diagram illustrates how the `ConfigManager` bridges the physical `config.yaml` file to the service entities like `LLMService` and `MediaService`.

```mermaid
graph TD
    subgraph "Natural Language Space (Files & UI)"
        A["config.yaml"]
        B["Web UI Settings Panel"]
    end

    subgraph "Code Entity Space (Pixelle-Video Core)"
        C["ConfigManager (Singleton)"]
        D["PixelleVideoConfig (Pydantic Model)"]
        E["LLMService"]
        F["MediaService (ComfyUI/RunningHub)"]
        G["APIProviderMediaService"]
    end

    A -->|"load_config_dict()"| C
    B -->|"config_manager.update()"| C
    C -->|"Validates Schema"| D
    D -->|"Dynamic Access"| E
    D -->|"Workflow Resolution"| F
    D -->|"API Credentials"| G
    
    E -.->|"_get_config_value()"| D
```
**Sources:** [pixelle_video/config/manager.py:33-55](), [pixelle_video/services/llm_service.py:69-81](), [web/components/settings.py:24-30]()

---

## Core Configuration Sections

The configuration is partitioned into several functional blocks within `config.yaml` [config.example.yaml:7-92]().

### 1. LLM Configuration
Pixelle-Video supports any OpenAI-compatible API provider. The `LLMService` initializes a new `AsyncOpenAI` client for each call to support parameter overrides and hot-reloading [pixelle_video/services/llm_service.py:83-116]().

| Key | Description | Example |
| :--- | :--- | :--- |
| `api_key` | Authentication key for the provider. | `sk-xxxx...` |
| `base_url` | API root URL. Stripped of suffixes like `/chat/completions`. | `https://api.deepseek.com` |
| `model` | The specific model ID to invoke. | `qwen-max`, `gpt-4o` |

**Presets:** Common presets (Qwen, DeepSeek, OpenAI, Ollama) are defined in `pixelle_video/llm_presets.py` to simplify UI selection [pixelle_video/llm_presets.py:22-60]().

### 2. ComfyUI & RunningHub Configuration
This section manages the connection to ComfyUI backends, either locally hosted or via the RunningHub cloud platform [pixelle_video/config/schema.py:103-112]().

```mermaid
classDiagram
    class ComfyUIConfig {
        +str comfyui_url
        +str comfyui_api_key
        +str runninghub_api_key
        +int runninghub_concurrent_limit
        +TTSSubConfig tts
        +ImageSubConfig image
        +VideoSubConfig video
    }
    class TTSSubConfig {
        +str inference_mode
        +TTSLocalConfig local
        +TTSComfyUIConfig comfyui
    }
    ComfyUIConfig *-- TTSSubConfig
    ComfyUIConfig *-- ImageSubConfig
    ComfyUIConfig *-- VideoSubConfig
```
**Sources:** [pixelle_video/config/schema.py:61-112]()

*   **RunningHub:** Requires `runninghub_api_key`. The `runninghub_instance_type` can be set to `"plus"` to request 48GB VRAM instances [pixelle_video/config/schema.py:107-109]().
*   **Workflow Defaults:** Each media type (image, video, tts) defines a `default_workflow` (e.g., `runninghub/image_flux.json`) and an optional `prompt_prefix` to enforce visual consistency [config.example.yaml:58-75]().

### 3. Direct API Providers
Optional configuration for bypassing ComfyUI and using direct API providers for image/video generation [pixelle_video/config/schema.py:50-59]().

*   **Common Settings:** `local_proxy` allows routing API requests through a specific proxy (e.g., for accessing OpenAI from restricted regions) [pixelle_video/config/schema.py:29-33]().
*   **Provider Types:**
    *   `APIKeyProviderConfig`: Used by OpenAI, DashScope, ARK (Volcengine).
    *   `AccessSecretProviderConfig`: Used by Kling AI (requires `access_key` and `secret_key`).

### 4. Template Defaults
Determines the default aspect ratio and HTML layout if not specified in the generation request [pixelle_video/config/schema.py:115-120]().
*   **Key:** `template.default_template`
*   **Default:** `1080x1920/image_default.html`
*   **Validation:** The `ConfigManager` validates that the file exists in the `templates/` directory during initialization [pixelle_video/config/manager.py:57-69]().

---

## The ConfigManager Singleton

The `ConfigManager` class [pixelle_video/config/manager.py:25]() implements a singleton pattern to ensure consistent configuration state across the API server and Web UI.

### Key Functions
*   **`_load()`**: Reads `config.yaml` using `load_config_dict` and parses it into a `PixelleVideoConfig` Pydantic model [pixelle_video/config/manager.py:47-55]().
*   **`update(updates: dict)`**: Performs a deep merge of new values into the existing configuration and re-validates the schema [pixelle_video/config/manager.py:80-99]().
*   **`save()`**: Serializes the current state back to `config.yaml` [pixelle_video/config/manager.py:76-78]().
*   **`validate()`**: Checks if mandatory fields (primarily LLM credentials) are populated [pixelle_video/config/schema.py:139-141]().

### Validation Logic
Validation is handled by Pydantic in `pixelle_video/config/schema.py`. For example, `runninghub_concurrent_limit` is constrained between 1 and 10 [pixelle_video/config/schema.py:108](), and `TTSLocalConfig.speed` is constrained between 0.5 and 2.0 [pixelle_video/config/schema.py:64]().

**Sources:** [pixelle_video/config/manager.py:25-107](), [pixelle_video/config/schema.py:1-146]()

---

## LLM Utility & Discovery
Pixelle-Video includes utilities for testing connections and discovering available models from a provider.

*   **URL Normalization:** `normalize_openai_base_url` ensures that if a user provides a full endpoint (like `/v1/chat/completions`), it is trimmed to the base URL required by the OpenAI SDK [pixelle_video/utils/llm_util.py:39-51]().
*   **Model Fetching:** `fetch_available_models` queries the `/models` endpoint of the configured `base_url` using the provided `api_key` [pixelle_video/utils/llm_util.py:54-93]().
*   **Connection Test:** `test_llm_connection` validates the credentials by attempting to list models, returning specific error messages for 401 (Auth), 404 (URL), or timeout issues [pixelle_video/utils/llm_util.py:96-130]().

**Sources:** [pixelle_video/utils/llm_util.py:18-131]()

---

# Page: Core Architecture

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

# Page: PixelleVideoCore Service Hub

# PixelleVideoCore Service Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pixelle_video/__init__.py](pixelle_video/__init__.py)
- [pixelle_video/config/__init__.py](pixelle_video/config/__init__.py)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/llm_presets.py](pixelle_video/llm_presets.py)
- [pixelle_video/pipelines/__init__.py](pixelle_video/pipelines/__init__.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/llm_service.py](pixelle_video/services/llm_service.py)
- [pixelle_video/utils/__init__.py](pixelle_video/utils/__init__.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)
- [web/components/settings.py](web/components/settings.py)

</details>



The `PixelleVideoCore` class, defined in `pixelle_video/service.py`, serves as the central orchestration layer for the entire Pixelle-Video ecosystem [pixelle_video/service.py:43-74](). It acts as a unified service hub that initializes, manages, and exposes all atomic AI capabilities—including LLM, TTS, Media Generation, and Video Processing—while providing a dispatch mechanism for various generation pipelines [pixelle_video/service.py:13-17]().

## Service Initialization and Lifecycle

`PixelleVideoCore` follows a lazy initialization pattern for heavy resources (like `ComfyKit`) and a structured initialization for core service adapters [pixelle_video/service.py:87-99]().

### The `initialize()` Method
When `initialize()` is called, the hub performs the following actions:
1.  **Service Instantiation**: It creates instances of `LLMService`, `TTSService`, `MediaService`, `VideoService`, `FrameProcessor`, and `PersistenceService` [pixelle_video/service.py:202-211]().
2.  **Pipeline Registry**: It populates the `self.pipelines` dictionary with concrete pipeline implementations such as `StandardPipeline`, `CustomPipeline`, and `AssetBasedPipeline` [pixelle_video/service.py:214-218]().
3.  **Dispatch Binding**: It binds the `generate_video` method to the hub, allowing it to act as the primary entry point for video generation requests [pixelle_video/service.py:221]().

### Configuration-Hash-Based Hot-Reload
To support dynamic updates without restarting the service, `PixelleVideoCore` monitors configuration changes using MD5 hashing [pixelle_video/service.py:133-145]().

*   **Change Detection**: Every time a ComfyUI-dependent service is accessed, the core computes a hash of the current `comfyui` configuration block [pixelle_video/service.py:159-160]().
*   **Lazy Re-initialization**: If the hash differs from the stored `_comfykit_config_hash`, the existing `ComfyKit` instance is closed and a new one is instantiated with the updated parameters [pixelle_video/service.py:163-176]().

### Service Hub Entity Mapping
The following diagram maps the high-level service concepts to their specific implementation classes and file locations.

**PixelleVideoCore Entity Map**
```mermaid
graph TD
    subgraph "Core Hub [pixelle_video/service.py]"
        PVC["PixelleVideoCore"]
    end

    subgraph "Atomic Services [pixelle_video/services/]"
        LLM["LLMService (llm_service.py)"]
        TTS["TTSService (tts_service.py)"]
        MED["MediaService (media.py)"]
        VID["VideoService (video.py)"]
        FP["FrameProcessor (frame_processor.py)"]
        PS["PersistenceService (persistence.py)"]
    end

    subgraph "Pipelines [pixelle_video/pipelines/]"
        STD["StandardPipeline (standard.py)"]
        AST["AssetBasedPipeline (asset_based.py)"]
        CUS["CustomPipeline (custom.py)"]
    end

    PVC -->|Manages| LLM
    PVC -->|Manages| TTS
    PVC -->|Manages| MED
    PVC -->|Manages| VID
    PVC -->|Manages| FP
    PVC -->|Manages| PS
    PVC -->|Dispatches| STD
    PVC -->|Dispatches| AST
    PVC -->|Dispatches| CUS
```
Sources: [pixelle_video/service.py:43-106](), [pixelle_video/services/__init__.py:29-37]()

## Core Services and Capabilities

The hub exposes services through attributes, often wrapping them to provide a simplified interface or to handle complex dependencies like `ComfyKit`.

| Service | Code Reference | Responsibility |
| :--- | :--- | :--- |
| **LLM** | `LLMService` | Text generation, script splitting, and structured JSON output using OpenAI SDK [pixelle_video/services/llm_service.py:31-56](). |
| **TTS** | `TTSService` | Converts text to speech using either local Edge TTS or ComfyUI-based workflows [pixelle_video/services/tts_service.py:28-31](). |
| **Media** | `MediaService` | Orchestrates image and video generation via `ComfyKit` workflows [pixelle_video/services/media.py:29-32](). |
| **API Media** | `APIProviderMediaService` | Direct API adapters for external providers (DashScope, Kling, ARK) [pixelle_video/service.py:30](). |
| **Video** | `VideoService` | FFmpeg-based post-production: concatenation, audio mixing, and BGM [pixelle_video/services/video.py:34](). |
| **Persistence** | `PersistenceService` | Manages storage of task metadata and storyboard states [pixelle_video/services/persistence.py:35](). |

Sources: [pixelle_video/service.py:92-99](), [pixelle_video/services/__init__.py:13-27]()

## Video Generation Dispatch (`generate_video`)

The `generate_video()` method is the primary API for starting a generation task. It functions as a router that selects the appropriate pipeline based on the `pipeline` parameter [pixelle_video/service.py:224-255]().

### Data Flow and Pipeline Selection
1.  **Pipeline Resolution**: The method looks up the requested pipeline name (defaulting to "standard") in the `self.pipelines` registry [pixelle_video/service.py:245-247]().
2.  **Parameter Forwarding**: It passes the input `text` and all keyword arguments (`**kwargs`) directly to the selected pipeline instance [pixelle_video/service.py:254-255]().
3.  **Execution**: The pipeline instance (e.g., `StandardPipeline`) then executes its internal lifecycle (Setup → Content → Visuals → Production → Assembly) [pixelle_video/pipelines/standard.py:78-105]().

**Generation Dispatch Flow**
```mermaid
sequenceDiagram
    participant App as External Caller
    participant Core as PixelleVideoCore
    participant Registry as self.pipelines
    participant Pipe as StandardPipeline

    App->>Core: generate_video(text="topic", pipeline="standard", ...)
    Core->>Registry: get("standard")
    Registry-->>Core: <StandardPipeline Instance>
    Core->>Pipe: __call__(text, **kwargs)
    Note over Pipe: Executes Pipeline Lifecycle
    Pipe-->>Core: VideoGenerationResult
    Core-->>App: VideoGenerationResult
```
Sources: [pixelle_video/service.py:224-255](), [pixelle_video/pipelines/standard.py:55-75]()

## Lazy ComfyKit Management

`ComfyKit` is the underlying engine for workflow execution. `PixelleVideoCore` ensures that it is only initialized when a service actually requires it (e.g., when `MediaService` is invoked) [pixelle_video/service.py:147-158]().

*   **Config Retrieval**: The `_get_comfykit_config()` helper extracts relevant keys from the `ConfigManager` (URL, API keys, and instance types) [pixelle_video/service.py:107-131]().
*   **Resource Cleanup**: Before creating a new instance due to config changes, the core attempts to gracefully `close()` the old `ComfyKit` connection to prevent resource leaks [pixelle_video/service.py:165-171]().

Sources: [pixelle_video/service.py:147-183](), [pixelle_video/config/manager.py:129-148]()

---

# Page: Pipeline System

# Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/pipelines/asset_based.py](pixelle_video/pipelines/asset_based.py)
- [pixelle_video/pipelines/base.py](pixelle_video/pipelines/base.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/linear.py](pixelle_video/pipelines/linear.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/api_asset_analysis.py](pixelle_video/services/api_asset_analysis.py)
- [pixelle_video/services/api_services/vlm_client.py](pixelle_video/services/api_services/vlm_client.py)
- [pixelle_video/services/api_services/vlm_dashscope.py](pixelle_video/services/api_services/vlm_dashscope.py)
- [pixelle_video/utils/content_generators.py](pixelle_video/utils/content_generators.py)
- [pixelle_video/utils/tts_util.py](pixelle_video/utils/tts_util.py)
- [templates/1080x1920/static_default.html](templates/1080x1920/static_default.html)
- [web/components/content_input.py](web/components/content_input.py)
- [web/components/faq.py](web/components/faq.py)
- [web/pipelines/asset_based.py](web/pipelines/asset_based.py)
- [web/pipelines/base.py](web/pipelines/base.py)
- [web/pipelines/standard.py](web/pipelines/standard.py)

</details>



The Pipeline System in Pixelle-Video implements a structured, multi-stage workflow for transforming high-level intent (text or assets) into finished video products. It utilizes a **Template Method Pattern** via a hierarchical class structure to ensure consistency across different generation modes while allowing for specialized logic in asset handling and visual planning.

## Pipeline Hierarchy

The system is built on a three-tier hierarchy that separates abstract lifecycle management from concrete execution logic.

1.  **`BasePipeline`**: The root abstract class defining the basic interface and progress reporting utilities [pixelle_video/pipelines/base.py:28-39]().
2.  **`LinearVideoPipeline`**: An intermediate orchestration layer that defines a rigid eight-step lifecycle. It manages the sequential execution of content generation, visual planning, and media production [pixelle_video/pipelines/linear.py:29-43]().
3.  **Concrete Pipelines**: Specialized implementations like `StandardPipeline` (text-to-video) [pixelle_video/pipelines/standard.py:55-74](), `AssetBasedPipeline` (user-media-to-video) [pixelle_video/pipelines/asset_based.py:70-75](), and `CustomPipeline` (extensible template) [pixelle_video/pipelines/custom.py:39-79]().

### Pipeline Architecture Overview
The following diagram bridges the high-level generation concepts to the specific code entities responsible for them.

```mermaid
graph TD
    subgraph "Pipeline Interface Space"
        A["PixelleVideoCore.generate_video()"] -- "Dispatches to" --> B["BasePipeline.__call__"]
    end

    subgraph "Logic Hierarchy (Code Entity Space)"
        B --> C["LinearVideoPipeline"]
        C --> D["StandardPipeline"]
        C --> E["AssetBasedPipeline"]
        C --> F["CustomPipeline"]
    end

    subgraph "Context Management"
        G["PipelineContext"] -- "Stores state for" --> C
    end

    subgraph "Service Integration"
        D -- "Uses" --> H["LLMService"]
        D -- "Uses" --> I["FrameProcessor"]
        E -- "Uses" --> J["APIAssetAnalysisService"]
    end
```
**Sources:** [pixelle_video/service.py:101-105](), [pixelle_video/pipelines/linear.py:29-43](), [pixelle_video/pipelines/standard.py:55-74](), [pixelle_video/pipelines/asset_based.py:70-75]()

---

## The Eight-Step Lifecycle

All pipelines inheriting from `LinearVideoPipeline` follow a standardized execution flow. This ensures that progress tracking, directory management, and error handling are uniform.

| Step | Method | Responsibility |
| :--- | :--- | :--- |
| 1 | `setup_environment` | Creates unique `task_id` and isolated `task_dir` [pixelle_video/pipelines/standard.py:78-92](). |
| 2 | `generate_content` | Uses LLM to generate narrations or splits a fixed script [pixelle_video/pipelines/standard.py:106-130](). |
| 3 | `determine_title` | Generates a video title using `generate_title` utility [pixelle_video/utils/content_generators.py:27-47](). |
| 4 | `plan_visuals` | Creates image/video prompts or descriptions for each scene [pixelle_video/pipelines/standard.py:154-180](). |
| 5 | `initialize_storyboard` | Initializes the `Storyboard` model with metadata and frames [pixelle_video/pipelines/linear.py:148-150](). |
| 6 | `produce_assets` | Orchestrates `FrameProcessor` to generate audio, media, and HTML frames [pixelle_video/pipelines/standard.py:214-230](). |
| 7 | `post_production` | Concatenates segments and mixes BGM via `VideoService` [pixelle_video/pipelines/standard.py:232-245](). |
| 8 | `finalize` | Cleans up temporary files and moves the final video to the output path [pixelle_video/pipelines/standard.py:247-260](). |

**Sources:** [pixelle_video/pipelines/standard.py:78-260](), [pixelle_video/pipelines/linear.py:29-160]()

---

## PipelineContext State Management

The `PipelineContext` object acts as the "source of truth" during a generation run. It travels through every lifecycle step, accumulating data and managing state.

*   **Input Storage**: Holds `input_text` and the `params` dictionary (e.g., `voice_id`, `media_workflow`).
*   **Artifact Paths**: Tracks `task_id`, `task_dir`, and `final_video_path`.
*   **Intermediate Data**: Stores the generated `narrations`, `title`, and the finalized `storyboard`.
*   **Progress Tracking**: Contains a `progress_callback` to emit `ProgressEvent` updates to the UI or API [pixelle_video/models/progress.py:1-40]().

**Sources:** [pixelle_video/pipelines/linear.py:29-43](), [pixelle_video/pipelines/standard.py:86-104]()

---

## Concrete Pipeline Implementations

### StandardPipeline
The default pipeline for text-to-video. It supports two modes:
*   **`generate`**: Uses `generate_narrations_from_topic` to create a script from a short prompt [pixelle_video/utils/content_generators.py:95-114]().
*   **`fixed`**: Uses `split_narration_script` to process a pre-written script into scenes [pixelle_video/utils/content_generators.py:209-222]().

### AssetBasedPipeline
Designed for marketing scenarios where the user provides their own media (images/videos).
*   **Asset Analysis**: Uses `APIAssetAnalysisService` and VLM models (like Qwen-VL) to describe uploaded assets [pixelle_video/services/api_asset_analysis.py:25-57]().
*   **Script Matching**: The LLM generates a script that specifically references the analyzed content of the uploaded assets [pixelle_video/pipelines/asset_based.py:164-200]().

### CustomPipeline
A template implementation provided for developers to build proprietary workflows. It includes a **Conditional Media Generation** optimization: if the selected HTML template (e.g., `static_default.html`) does not contain `{{image}}` or `{{video}}` tags, the pipeline automatically skips the expensive media generation steps [pixelle_video/pipelines/custom.py:51-64]().

### Pipeline Execution Flow
This diagram illustrates the internal call sequence within the `LinearVideoPipeline` framework.

```mermaid
sequenceDiagram
    participant C as PixelleVideoCore
    participant P as StandardPipeline
    participant CTX as PipelineContext
    participant FP as FrameProcessor
    participant VS as VideoService

    C->>P: __call__(text, params)
    P->>CTX: Initialize(text, params)
    P->>P: setup_environment(CTX)
    P->>P: generate_content(CTX)
    Note over P: Uses LLMService
    P->>P: plan_visuals(CTX)
    P->>P: produce_assets(CTX)
    loop For Each Frame
        P->>FP: process_frame(frame)
    end
    P->>P: post_production(CTX)
    P->>VS: concat_videos(segments)
    P->>P: finalize(CTX)
    P-->>C: Return VideoGenerationResult
```
**Sources:** [pixelle_video/pipelines/standard.py:55-260](), [pixelle_video/pipelines/linear.py:140-160](), [pixelle_video/service.py:101-105]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/models/media.py](pixelle_video/models/media.py)
- [pixelle_video/models/progress.py](pixelle_video/models/progress.py)
- [pixelle_video/models/storyboard.py](pixelle_video/models/storyboard.py)
- [pixelle_video/services/frame_processor.py](pixelle_video/services/frame_processor.py)

</details>



This page provides a technical reference for the core data structures and schemas used across the Pixelle-Video system. These models facilitate the flow of data from high-level natural language descriptions to granular frame-by-frame production assets.

## Overview

Pixelle-Video utilizes a hierarchy of models to represent the state of a video generation task. The primary container is the `Storyboard`, which encapsulates both the configuration (`StoryboardConfig`) and the individual units of production (`StoryboardFrame`).

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between high-level user concepts and the specific Pydantic/Dataclass entities used in the codebase.

**Figure 1: Conceptual Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Topic / Script"]
        B["Visual Style Description"]
        C["Narration Text"]
    end

    subgraph "Code Entity Space"
        D["Storyboard [pixelle_video/models/storyboard.py]"]
        E["StoryboardConfig [pixelle_video/models/storyboard.py]"]
        F["StoryboardFrame [pixelle_video/models/storyboard.py]"]
        G["ContentMetadata [pixelle_video/models/storyboard.py]"]
    end

    A -->|Refined into| G
    B -->|Stored in| E
    C -->|Distributed across| F
    D -->|Contains| E
    D -->|Contains| F
    D -->|Contains| G
```
**Sources:** [pixelle_video/models/storyboard.py:22-135]()

---

## Core Storyboard Models

### StoryboardConfig
The `StoryboardConfig` class defines the technical constraints and service parameters for a generation task. It includes hardware-related constraints (dimensions) and AI service routing (TTS modes, workflow paths).

| Field | Type | Description |
| :--- | :--- | :--- |
| `media_width` / `height` | `int` | Dimensions for the raw media (image/video) generation. |
| `task_id` | `str` | Unique identifier used for file isolation and directory naming. |
| `tts_inference_mode` | `str` | Either `"local"` (Edge TTS) or `"comfyui"` (Workflow-based). |
| `frame_template` | `str` | Path to the HTML template (e.g., `1080x1920/default.html`). |
| `media_workflow` | `str` | The filename of the ComfyUI workflow to use for image/video generation. |

**Sources:** [pixelle_video/models/storyboard.py:23-57]()

### StoryboardFrame
The `StoryboardFrame` is the atomic unit of the pipeline. It represents a single logical segment of the video, containing the narration, the visual prompt, and the resulting file paths after processing.

**Key Attributes:**
- `index`: 0-based sequence number [pixelle_video/models/storyboard.py:61]().
- `narration`: The text to be synthesized into speech [pixelle_video/models/storyboard.py:62]().
- `image_prompt`: The visual description for media generation [pixelle_video/models/storyboard.py:63]().
- `duration`: Calculated automatically from the generated audio or video asset [pixelle_video/models/storyboard.py:74]().

**Sources:** [pixelle_video/models/storyboard.py:59-80]()

### Storyboard
The `Storyboard` class acts as the aggregate root. It maintains the list of frames and provides helper properties to track completion status.

- `is_completed`: Returns `True` if every frame has a valid `video_segment_path` [pixelle_video/models/storyboard.py:117-122]().
- `progress`: Calculates a float (0.0 to 1.0) based on the ratio of completed frames [pixelle_video/models/storyboard.py:125-133]().

**Sources:** [pixelle_video/models/storyboard.py:95-134]()

---

## Pipeline and Media Schemas

### MediaResult
Used primarily by the `MediaService` and `APIProviderMediaService`, this Pydantic model standardizes the output from various generation backends (ComfyUI, DashScope, Kling, etc.).

- `media_type`: Literal value of `"image"` or `"video"` [pixelle_video/models/media.py:41-43]().
- `url`: The location of the generated asset [pixelle_video/models/media.py:44-46]().
- `duration`: Optional float for video assets, used to sync the timeline [pixelle_video/models/media.py:47-50]().

**Sources:** [pixelle_video/models/media.py:21-61]()

### ProgressEvent
The `ProgressEvent` model is the standard communication interface between the `FrameProcessor` and the UI layer (Streamlit or API consumers).

**Figure 2: Progress Tracking Flow**
```mermaid
sequenceDiagram
    participant FP as "FrameProcessor [pixelle_video/services/frame_processor.py]"
    participant PE as "ProgressEvent [pixelle_video/models/progress.py]"
    participant UI as "Web UI / API Response"

    FP->>PE: "Instantiate (event_type='frame_step', step=1, action='audio')"
    PE-->>FP: "Validated Event Object"
    FP->>UI: "Invoke progress_callback(event)"
```

**Step Mapping in FrameProcessor:**
1. **Step 1 (`audio`)**: TTS Generation [pixelle_video/services/frame_processor.py:85-91]().
2. **Step 2 (`media`)**: Image/Video Generation [pixelle_video/services/frame_processor.py:99-106]().
3. **Step 3 (`compose`)**: HTML Frame Composition (Playwright) [pixelle_video/services/frame_processor.py:121-128]().
4. **Step 4 (`video`)**: Final Segment Encoding (FFmpeg) [pixelle_video/services/frame_processor.py:133-140]().

**Sources:** [pixelle_video/models/progress.py:24-65](), [pixelle_video/services/frame_processor.py:81-142]()

---

## Resource and Result Models

### VideoGenerationResult
This is the final object returned by the `PixelleVideoCore.generate_video()` method and the `Pipeline.run()` method. It provides a summary of the production run.

- `video_path`: Absolute path to the final `.mp4` file [pixelle_video/models/storyboard.py:139]().
- `storyboard`: The final state of the `Storyboard` object, including all metadata [pixelle_video/models/storyboard.py:140]().
- `file_size`: Size of the final video in bytes [pixelle_video/models/storyboard.py:142]().

**Sources:** [pixelle_video/models/storyboard.py:137-144]()

### PipelineContext
*(Conceptual implementation details based on service orchestration)*
The `PipelineContext` (often passed implicitly or as a dictionary in specialized pipelines) maintains the state of the generation lifecycle. It tracks:
- **Environment**: Temporary directories created for the `task_id`.
- **Assets**: Pointers to user-uploaded images/videos in `AssetBasedPipeline`.
- **Global Config**: The active `config.yaml` state managed by `ConfigManager`.

**Sources:** [pixelle_video/models/storyboard.py:31](), [pixelle_video/services/frame_processor.py:160-161]()

---

# Page: Video Generation Pipeline

# Video Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [resources/discord.png](resources/discord.png)
- [resources/webui.png](resources/webui.png)
- [resources/webui_en.png](resources/webui_en.png)
- [resources/wechat.png](resources/wechat.png)

</details>



The Video Generation Pipeline in Pixelle-Video is a modular, four-stage workflow designed to transform a high-level text topic or a fixed script into a fully produced short video. The system utilizes a **Template Method Pattern** implemented in the `LinearVideoPipeline` class [pixelle_video/pipelines/linear.py:29](), which standardizes the progression from content creation to final assembly.

The pipeline is orchestrated by `PixelleVideoCore` [pixelle_video/service.py:43-105](), which manages the lifecycle of various AI services including LLM, TTS, Media Generation, and Video Processing.

### Pipeline Overview

The standard generation process follows a linear sequence of high-level steps defined in `StandardPipeline` [pixelle_video/pipelines/standard.py:55-74]().

```mermaid
graph TD
    A["Topic / Script (Input)"] --> B["Script & Content Generation"]
    B --> C["Visual Planning"]
    C --> D["Frame Processing (Loop)"]
    D --> E["Post-Production & Assembly"]
    E --> F["Finished Video (Output)"]

    subgraph "Natural Language Space"
        B
        C
    end

    subgraph "Code Entity Space"
        B -- "generate_narrations_from_topic()" --> G["content_generators.py"]
        C -- "generate_image_prompts()" --> G
        D -- "FrameProcessor.process_frame()" --> H["frame_processor.py"]
        E -- "VideoService.concat_videos()" --> I["services/video.py"]
    end
```
**Sources:** [pixelle_video/pipelines/standard.py:59-74](), [pixelle_video/service.py:64-74]()

---

### 1. Script & Content Generation
The first stage focuses on expanding the user's input into a structured screenplay. Depending on the mode, the pipeline either uses an LLM to brainstorm a story or parses a provided script into logical segments.

*   **Topic Mode:** Uses `generate_narrations_from_topic` to create a sequence of narration chunks based on desired scene counts [pixelle_video/pipelines/standard.py:116-122]().
*   **Fixed Mode:** Uses `split_narration_script` to break down user text by lines, paragraphs, or sentences [pixelle_video/pipelines/standard.py:126-127]().
*   **Title Generation:** An automated title is generated using `generate_title` to serve as metadata and potential overlay text [pixelle_video/pipelines/standard.py:148-152]().

For details, see [Script & Content Generation](#3.1).

**Sources:** [pixelle_video/pipelines/standard.py:106-130](), [pixelle_video/utils/content_generators.py:38-41]()

---

### 2. Visual Planning & Prompt Engineering
Once the script is finalized, the pipeline plans the visual elements. This stage bridges the gap between text narrations and generative AI models (Stable Diffusion, Flux, or Video models).

*   **Template Detection:** The system checks the `frame_template` (e.g., `static_*.html` vs `image_*.html`) to determine if media generation is even required [pixelle_video/pipelines/standard.py:157-170]().
*   **Prompt Synthesis:** If required, `generate_image_prompts` or `generate_video_prompts` are called to create detailed visual descriptions optimized for the selected model [pixelle_video/pipelines/standard.py:173-181]().
*   **Style Enforcement:** Prompts are often augmented with a `prompt_prefix` to maintain visual consistency across all frames of the video.

For details, see [Visual Planning & Prompt Engineering](#3.2).

**Sources:** [pixelle_video/pipelines/standard.py:154-185](), [pixelle_video/pipelines/custom.py:51-59]()

---

### 3. Frame Processing
This is the most resource-intensive stage, where the `FrameProcessor` orchestrates the creation of individual video segments. Each "frame" (segment) undergoes a four-step lifecycle:

| Step | Action | Code Entity |
| :--- | :--- | :--- |
| **Audio** | Synthesize speech from narration text. | `TTSService` |
| **Media** | Generate image/video from prompts. | `MediaService` / `APIProviderMediaService` |
| **Composition** | Render HTML/CSS templates with assets. | `HTMLFrameGenerator` (Playwright) |
| **Encoding** | Convert rendered frame + audio to `.mp4`. | `VideoService` (FFmpeg) |

The duration of each segment is dynamically driven by the length of the generated TTS audio [pixelle_video/services/frame_processor.py]().

For details, see [Frame Processing](#3.3).

**Sources:** [pixelle_video/pipelines/standard.py:63-67](), [pixelle_video/services/frame_processor.py:35]()

---

### 4. Post-Production & Assembly
The final stage merges the isolated segments into a cohesive video file. The `VideoService` handles the heavy lifting using FFmpeg.

*   **Concatenation:** Individual segments are stitched together using the FFmpeg demuxer [pixelle_video/services/video.py:34]().
*   **Audio Mixing:** Background music (BGM) is mixed with the narration track, typically with volume ducking logic [pixelle_video/pipelines/standard.py:255-263]().
*   **Persistence:** The final `VideoGenerationResult` and the `Storyboard` (metadata) are saved via the `PersistenceService` for history tracking [pixelle_video/service.py:98-99]().

For details, see [Post-Production & Assembly](#3.4).

**Sources:** [pixelle_video/pipelines/standard.py:245-265](), [pixelle_video/services/video.py:50]()

---

### Data Flow & Service Association

The following diagram maps the high-level pipeline stages to the specific service classes and utility modules within the codebase.

```mermaid
graph LR
    subgraph "Pipeline Orchestration"
        StandardPipeline["StandardPipeline<br/>(pipelines/standard.py)"]
    end

    subgraph "Core Services"
        LLM["LLMService<br/>(services/llm_service.py)"]
        TTS["TTSService<br/>(services/tts_service.py)"]
        Media["MediaService<br/>(services/media.py)"]
        Video["VideoService<br/>(services/video.py)"]
        FrameProc["FrameProcessor<br/>(services/frame_processor.py)"]
    end

    StandardPipeline -->|"1. Scripting"| LLM
    StandardPipeline -->|"2. Planning"| LLM
    StandardPipeline -->|"3. Orchestrate Frames"| FrameProc
    FrameProc --> TTS
    FrameProc --> Media
    FrameProc --> Video
    StandardPipeline -->|"4. Final Assembly"| Video
```
**Sources:** [pixelle_video/service.py:64-74](), [pixelle_video/pipelines/standard.py:55-74]()

---

# Page: Script & Content Generation

# Script & Content Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pixelle_video/config/__init__.py](pixelle_video/config/__init__.py)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/llm_presets.py](pixelle_video/llm_presets.py)
- [pixelle_video/pipelines/base.py](pixelle_video/pipelines/base.py)
- [pixelle_video/prompts/asset_script_generation.py](pixelle_video/prompts/asset_script_generation.py)
- [pixelle_video/prompts/content_narration.py](pixelle_video/prompts/content_narration.py)
- [pixelle_video/prompts/image_generation.py](pixelle_video/prompts/image_generation.py)
- [pixelle_video/prompts/title_generation.py](pixelle_video/prompts/title_generation.py)
- [pixelle_video/prompts/topic_narration.py](pixelle_video/prompts/topic_narration.py)
- [pixelle_video/services/llm_service.py](pixelle_video/services/llm_service.py)
- [pixelle_video/utils/content_generators.py](pixelle_video/utils/content_generators.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [pixelle_video/utils/tts_util.py](pixelle_video/utils/tts_util.py)
- [templates/1080x1920/static_default.html](templates/1080x1920/static_default.html)
- [web/components/content_input.py](web/components/content_input.py)
- [web/components/settings.py](web/components/settings.py)

</details>



The **Script & Content Generation** stage is the first phase of the Pixelle-Video pipeline. It transforms high-level user inputs (topics, themes, or raw scripts) into structured narrations suitable for Text-to-Speech (TTS) and visual planning. This process is primarily orchestrated by the `LLMService` and a suite of specialized content generation utilities.

## 1. Overview of Generation Modes

Pixelle-Video supports two primary modes for generating the textual foundation of a video:

1.  **AI Generation (`generate`)**: The LLM expands a short topic into a multi-scene script [web/components/content_input.py:42-48]().
2.  **Fixed Script (`fixed`)**: The system parses a user-provided script into segments based on structural markers (paragraphs, lines, or sentences) [web/components/content_input.py:63-75]().

### Content Generation Flow
The following diagram illustrates how user input moves from the UI through the LLM to become a structured list of narrations.

**Data Flow: From Input to Narration**
```mermaid
graph TD
    UI["Web UI (content_input.py)"] -->|Topic/Script| CG["content_generators.py"]
    
    subgraph "Logic Layer"
        CG -->|build_topic_narration_prompt| P1["topic_narration.py"]
        CG -->|build_content_narration_prompt| P2["content_narration.py"]
        CG -->|split_narration_script| SPLIT["Regex Splitting"]
    end

    P1 --> LLM["LLMService.__call__"]
    P2 --> LLM
    
    LLM -->|JSON Response| PARSE["_parse_json"]
    PARSE -->|List[str]| Result["Narrations Array"]
    SPLIT -->|List[str]| Result
```
**Sources:** [pixelle_video/utils/content_generators.py:95-150](), [pixelle_video/utils/content_generators.py:209-222](), [web/components/content_input.py:42-109]()

---

## 2. The LLM Service

The `LLMService` is a singleton-managed adapter that communicates with OpenAI-compatible APIs [pixelle_video/services/llm_service.py:31-56]().

### Key Capabilities
*   **Structured Output**: Uses `response_type` (Pydantic models) to enforce JSON schemas via the OpenAI Beta `.parse()` method [pixelle_video/services/llm_service.py:175-185]().
*   **Hot Reload**: Reads configuration (API keys, base URLs) dynamically from the `ConfigManager` to support runtime changes without restarts [pixelle_video/services/llm_service.py:69-82]().
*   **Model Discovery**: Includes utilities to fetch available models from the `/v1/models` endpoint of any provider [pixelle_video/utils/llm_util.py:54-93]().

### Implementation Details
The service uses a "client-per-call" pattern to ensure that parameter overrides (like switching models or temperatures for specific tasks) are thread-safe and isolated [pixelle_video/services/llm_service.py:162-170]().

**Sources:** [pixelle_video/services/llm_service.py:31-185](), [pixelle_video/utils/llm_util.py:54-93]()

---

## 3. Content Generation Utilities

The `content_generators.py` module contains the core logic for script manipulation.

### Narration Generation Functions
| Function | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `generate_narrations_from_topic` | Expands a theme into $N$ scenes. | `n_scenes`, `min_words`, `max_words` |
| `generate_narrations_from_content` | Summarizes/rewrites long text into scenes. | `content`, `n_scenes` |
| `split_narration_script` | Splits fixed text into segments. | `split_mode` (paragraph/line/sentence) |
| `generate_title` | Generates a catchy video title. | `strategy` (auto/direct/llm), `max_length` |

### JSON Parsing Strategy
LLM responses are often wrapped in markdown blocks. The `_parse_json` utility [pixelle_video/utils/content_generators.py:135]() uses regex to extract content between ` ```json ` markers and provides a fallback to raw string parsing if the markers are missing.

**Sources:** [pixelle_video/utils/content_generators.py:27-222]()

---

## 4. Prompt Engineering & Templates

Prompts are stored in the `pixelle_video/prompts/` directory and use a structured "Role-Task-Requirement" format.

### Topic Narration Prompt (`topic_narration.py`)
This prompt defines the "Professional Content Creation Expert" role [pixelle_video/prompts/topic_narration.py:20-22](). It enforces:
*   **Language Consistency**: The output language must match the input topic language [pixelle_video/prompts/topic_narration.py:34-35]().
*   **Ending Format**: Prohibits punctuation at the end of narrations to allow for smoother TTS transitions, while requiring internal punctuation for pauses [pixelle_video/prompts/topic_narration.py:37]().
*   **Opening Diversity**: Strictly prohibits repetitive sentence starters (e.g., "Sometimes...", "Actually...") to ensure the video doesn't feel formulaic [pixelle_video/prompts/topic_narration.py:51-65]().

### Asset-Based Scripting
For the Asset-Based Pipeline, the `build_asset_script_prompt` function incorporates available media metadata into the prompt, allowing the LLM to map specific narrations to existing user images or videos [pixelle_video/prompts/asset_script_generation.py:54-81]().

**Sources:** [pixelle_video/prompts/topic_narration.py:20-109](), [pixelle_video/prompts/asset_script_generation.py:20-51]()

---

## 5. Batch Processing

The system supports batch generation via the `SimpleBatchManager` [web/components/content_input.py:115-123]().
*   **Input**: A list of topics separated by newlines [web/components/content_input.py:133-140]().
*   **Limit**: Currently capped at 100 topics per batch [web/components/content_input.py:144-145]().
*   **Execution**: The UI iterates through the list, invoking the standard generation pipeline for each topic with the shared configuration (voice, template, media workflow) [web/components/content_input.py:168-185]().

**Sources:** [web/components/content_input.py:111-185]()

---

# Page: Visual Planning & Prompt Engineering

# Visual Planning & Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/pipelines/base.py](pixelle_video/pipelines/base.py)
- [pixelle_video/prompts/asset_script_generation.py](pixelle_video/prompts/asset_script_generation.py)
- [pixelle_video/prompts/content_narration.py](pixelle_video/prompts/content_narration.py)
- [pixelle_video/prompts/image_generation.py](pixelle_video/prompts/image_generation.py)
- [pixelle_video/prompts/title_generation.py](pixelle_video/prompts/title_generation.py)
- [pixelle_video/prompts/topic_narration.py](pixelle_video/prompts/topic_narration.py)
- [pixelle_video/prompts/video_generation.py](pixelle_video/prompts/video_generation.py)
- [pixelle_video/utils/content_generators.py](pixelle_video/utils/content_generators.py)
- [pixelle_video/utils/tts_util.py](pixelle_video/utils/tts_util.py)
- [templates/1080x1920/static_default.html](templates/1080x1920/static_default.html)
- [web/components/content_input.py](web/components/content_input.py)
- [workflows/runninghub/image_qwen_chinese_cartoon.json](workflows/runninghub/image_qwen_chinese_cartoon.json)
- [workflows/runninghub/video_Z_image_wan2.2.json](workflows/runninghub/video_Z_image_wan2.2.json)
- [workflows/runninghub/video_qwen_wan2.2.json](workflows/runninghub/video_qwen_wan2.2.json)
- [workflows/selfhost/image_qwen.json](workflows/selfhost/image_qwen.json)

</details>



The Visual Planning stage is the second phase of the Pixelle-Video pipeline. It transforms raw narrations (textual script segments) into structured visual instructions (prompts) that AI media generation models can understand. This process ensures visual-narrative alignment, maintains stylistic consistency through prompt prefixing, and handles the transition from natural language concepts to technical generation parameters.

## Visual Planning Workflow

The `plan_visuals` step in the pipeline orchestration is responsible for coordinating the generation of image or video prompts. It uses the `LLMService` to interpret narrations and output structured JSON containing the visual descriptions.

### Logic Flow: From Narration to Visual Plan

The system supports two primary visual planning modes:
1.  **Image-based Planning**: Generates static prompts for image synthesis models (e.g., Flux, SDXL).
2.  **Video-based Planning**: Generates dynamic prompts for video synthesis models (e.g., Wan2.2, Kling), emphasizing motion and camera work.

Title Generation
Narration Processing
Prompt Synthesis
Style Enforcement
`generate_title`
`generate_image_prompts`
`generate_video_prompts`
`prompt_prefix` injection
`LLMService` call
`LLMService` call
Final Visual Plan

**Sources:**
- [pixelle_video/utils/content_generators.py:27-47]()
- [pixelle_video/prompts/image_generation.py:50-56]()
- [pixelle_video/prompts/video_generation.py:23-30]()

---

## Prompt Engineering Modules

Pixelle-Video utilizes specialized prompt templates to guide the LLM in creating high-quality visual descriptions. These templates are designed to produce structured JSON outputs that the pipeline can parse directly.

### Image Prompt Generation
The `build_image_prompt_prompt` function [pixelle_video/prompts/image_generation.py:120-124]() constructs a request that instructs the LLM to act as a "professional visual creative designer."

Key requirements enforced by the prompt:
*   **English Language**: All prompts are generated in English to ensure compatibility with global AI models [pixelle_video/prompts/image_generation.py:64-64]().
*   **Structure**: Description must include scene, character action, emotion, and symbolic elements [pixelle_video/prompts/image_generation.py:65-65]().
*   **Symbolism**: The LLM is encouraged to use visual metaphors (e.g., paths for life choices) to represent abstract narration concepts [pixelle_video/prompts/image_generation.py:70-70]().

### Video Prompt Generation
The `build_video_prompt_prompt` function [pixelle_video/prompts/video_generation.py:102-106]() shifts the focus toward temporal dynamics.

Key requirements enforced:
*   **Dynamic Elements**: Emphasizes actions, movements, and lighting changes [pixelle_video/prompts/video_generation.py:40-40]().
*   **Camera Language**: Explicitly requests camera instructions such as "pan," "zoom," or "tracking shot" [pixelle_video/prompts/video_generation.py:51-51]().
*   **Duration Fluidity**: Instructions to ensure the video represents a coherent process rather than a static frame [pixelle_video/prompts/video_generation.py:72-73]().

**Sources:**
- [pixelle_video/prompts/image_generation.py:50-117]()
- [pixelle_video/prompts/video_generation.py:23-99]()

---

## Style Enforcement & Prompt Prefixes

To maintain a consistent visual "look" across all scenes in a video, Pixelle-Video uses a `prompt_prefix` mechanism. While the LLM generates the content-specific part of the prompt, a style-specific string is prepended before sending the final request to the media generation service (e.g., ComfyUI).

### Style Presets
The system includes predefined style descriptions that act as visual anchors:

| Style ID | Name | Description (Prompt Prefix) |
| :--- | :--- | :--- |
| `stick_figure` | Stick Figure Sketch | `stick figure style sketch, black and white lines, pure white background...` |
| `minimal` | Minimalist Abstract | `minimalist abstract art, geometric shapes, clean composition...` |
| `concept` | Conceptual Visual | `conceptual visual metaphors, symbolic elements...` |

These styles are defined in `pixelle_video/prompts/image_generation.py` [pixelle_video/prompts/image_generation.py:26-44]() and can be overridden via the `config.yaml` or UI settings.

**Sources:**
- [pixelle_video/prompts/image_generation.py:26-48]()

---

## Title Generation Logic

The title is a critical visual element used in HTML templates (e.g., `static_default.html` [templates/1080x1920/static_default.html:112-120]()). The `generate_title` function [pixelle_video/utils/content_generators.py:27-47]() handles title creation using three strategies:

1.  **Direct**: Truncates the input content to the `max_length` [pixelle_video/utils/content_generators.py:48-50]().
2.  **Auto**: Uses the content directly if short; otherwise, invokes the LLM [pixelle_video/utils/content_generators.py:52-55]().
3.  **LLM**: Uses the `build_title_generation_prompt` [pixelle_video/prompts/title_generation.py:67-77]() to synthesize a catchy, relevant title.

The LLM prompt for titles [pixelle_video/prompts/title_generation.py:20-64]() strictly enforces:
*   **Language Consistency**: The title must match the input narration's language [pixelle_video/prompts/title_generation.py:26-29]().
*   **Character Limits**: Defaulting to 15 characters to ensure it fits within template boundaries [pixelle_video/prompts/title_generation.py:31-35]().
*   **Formatting**: No trailing punctuation allowed [pixelle_video/prompts/title_generation.py:41-43]().

**Sources:**
- [pixelle_video/utils/content_generators.py:27-92]()
- [pixelle_video/prompts/title_generation.py:20-85]()

---

## Technical Data Flow

The following diagram illustrates how the `LinearVideoPipeline` (the default pipeline implementation) interacts with the prompt modules and LLM service.

### Entity Interaction Diagram

"Code Entity Space"
"Natural Language Space"
"User Input (Topic/Script)"
"LLM Service"
"JSON Response"
"Visual Plan"
`LinearVideoPipeline`
`build_topic_narration_prompt`
`build_image_prompt_prompt`
`_parse_json`
`StoryboardFrame`
`PipelineContext`

**Sources:**
- [pixelle_video/pipelines/base.py:54-71]()
- [pixelle_video/utils/content_generators.py:95-135]()
- [pixelle_video/prompts/topic_narration.py:100-110]()

---

# Page: Frame Processing

# Frame Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [NOTICE](NOTICE)
- [api/dependencies.py](api/dependencies.py)
- [packaging/windows/config/build_config.yaml](packaging/windows/config/build_config.yaml)
- [pixelle_video/models/storyboard.py](pixelle_video/models/storyboard.py)
- [pixelle_video/services/frame_html.py](pixelle_video/services/frame_html.py)
- [pixelle_video/services/frame_processor.py](pixelle_video/services/frame_processor.py)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)
- [web/utils/async_helpers.py](web/utils/async_helpers.py)

</details>



The `FrameProcessor` is the central orchestration engine for the per-frame lifecycle in Pixelle-Video. It transforms raw text narrations and visual prompts into synchronized video segments through a deterministic four-step pipeline. Its primary design goal is ensuring perfect synchronization between audio duration and visual media without requiring post-generation padding or trimming.

### Purpose and Scope
The `FrameProcessor` handles the transition from the "Planning Space" (Storyboard) to the "Asset Space" (Video Segments). It manages task isolation via unique directory structures and coordinates between the TTS, Media, and HTML rendering services.

---

## The Four-Step Lifecycle

Each `StoryboardFrame` is processed through the `__call__` method of the `FrameProcessor` class [[pixelle_video/services/frame_processor.py:44-70]](). The pipeline follows a strict sequential flow to ensure that downstream steps (like video segment creation) have the necessary metadata (like audio duration) from upstream steps.

### Step 1: Audio Generation (TTS)
The processor invokes the `TTSService` to convert the `narration` text into an audio file. This step is critical because the resulting audio duration becomes the "master clock" for the frame [[pixelle_video/services/frame_processor.py:15-21]]().
- **Inference Modes**: Supports `local` (Edge TTS) or `comfyui` workflows [[pixelle_video/services/tts_service.py:114-139]]().
- **Output**: An `.mp3` or `.wav` file stored in the task's specific frame directory [[pixelle_video/services/frame_processor.py:161-162]]().

### Step 2: Media Generation
If the frame requires new visuals (determined by the presence of an `image_prompt`), the processor calls the `MediaService`.
- **Duration Sync**: The duration calculated from the TTS output in Step 1 is passed to video generation workflows to ensure the generated video matches the narration length [[pixelle_video/services/frame_processor.py:18-21]]().
- **Asset Handling**: If the frame already contains an `image_path` or `video_path` (e.g., in the Asset-Based Pipeline), this step is skipped [[pixelle_video/services/frame_processor.py:76-78]]().

### Step 3: HTML Frame Composition
The `HTMLFrameGenerator` uses Playwright to render a high-fidelity image by overlaying text, subtitles, and metadata onto the generated media.
- **Template Rendering**: Replaces placeholders in HTML templates (e.g., `{{narration}}`) with frame data [[pixelle_video/services/frame_html.py:41-56]]().
- **Overlay Logic**: Allows for complex layouts, branding, and styling that are difficult to achieve with standard FFmpeg filters.

### Step 4: Video Segment Creation
The final step combines the composed image (or raw video) with the audio file to create a `.mp4` segment.
- **Image-to-Video**: If the media is a static image, it is extended to the audio's duration.
- **Video-Audio Merge**: If the media is a video, it is muxed with the audio.

### Frame Processing Workflow
The following diagram illustrates the flow from a `StoryboardFrame` through the `FrameProcessor` internal methods.

**Diagram: FrameProcessor Entity Flow**
```mermaid
graph TD
    subgraph "Input Space"
        SF["StoryboardFrame"]
        SC["StoryboardConfig"]
    end

    subgraph "FrameProcessor Logic"
        FP["FrameProcessor.__call__"]
        S1["_step_generate_audio"]
        S2["_step_generate_media"]
        S3["_step_compose_frame"]
        S4["_step_create_video_segment"]
    end

    subgraph "External Services"
        TTS["TTSService"]
        MS["MediaService"]
        HTML["HTMLFrameGenerator"]
        VS["VideoService"]
    end

    SF --> FP
    FP --> S1
    S1 --> TTS
    TTS -- "audio_path + duration" --> S1
    S1 --> S2
    S2 --> MS
    MS -- "image_path / video_path" --> S2
    S2 --> S3
    S3 --> HTML
    HTML -- "composed_image_path" --> S3
    S3 --> S4
    S4 --> VS
    VS -- "video_segment_path" --> SF
```
**Sources:** [[pixelle_video/services/frame_processor.py:44-145]](), [[pixelle_video/models/storyboard.py:59-80]]()

---

## HTML Frame Composition

The `HTMLFrameGenerator` handles the visual assembly of the frame. It leverages a headless Chromium browser via Playwright to ensure that web-standard typography and CSS layouts are rendered accurately.

### Template Rendering Pipeline
1.  **Loading**: The generator loads an HTML file from the `templates/` directory based on the resolution requested in `StoryboardConfig.frame_template` [[pixelle_video/services/frame_html.py:114-124]]().
2.  **Substitution**: Variables defined in the template (e.g., `{{topic}}`, `{{narration}}`) are replaced with actual content [[pixelle_video/services/frame_html.py:44-56]]().
3.  **Media Sizing**: The generator parses `<meta>` tags in the HTML (e.g., `template:media-width`) to determine the aspect ratio for image/video generation [[pixelle_video/services/frame_html.py:126-157]]().
4.  **Screenshot**: Playwright captures a high-resolution screenshot of the rendered DOM, which becomes the `composed_image_path` [[pixelle_video/services/frame_html.py:41-47]]().

### Browser Lifecycle Management
To optimize performance, Pixelle-Video maintains a browser instance that is cleaned up during system shutdown via `shutdown_pixelle_video` [[api/dependencies.py:47-57]](). On Windows, a `ProactorEventLoop` is explicitly used to prevent conflicts between Streamlit and Playwright's subprocess requirements [[web/utils/async_helpers.py:25-44]]().

**Sources:** [[pixelle_video/services/frame_html.py:41-77]](), [[api/dependencies.py:47-57]](), [[web/utils/async_helpers.py:25-44]]()

---

## Task Isolation and Data Flow

The `FrameProcessor` ensures that multiple generation tasks do not collide by using a `task_id` for file system isolation.

### Directory Structure
Files are organized using the `get_task_frame_path` utility [[pixelle_video/services/frame_processor.py:160-161]]():
- `output/{task_id}/frame_{index}_audio.mp3`
- `output/{task_id}/frame_{index}_media.png`
- `output/{task_id}/frame_{index}_composed.png`
- `output/{task_id}/frame_{index}_segment.mp4`

### Data Model Association
The `StoryboardFrame` dataclass acts as the state container throughout the process.

| Field | Purpose | Populated In |
| :--- | :--- | :--- |
| `audio_path` | Path to generated TTS file | `_step_generate_audio` |
| `duration` | Audio length in seconds | `_step_generate_audio` |
| `image_path` | Raw generated image | `_step_generate_media` |
| `composed_image_path` | Image with HTML overlays | `_step_compose_frame` |
| `video_segment_path` | Final .mp4 for this frame | `_step_create_video_segment` |

**Sources:** [[pixelle_video/models/storyboard.py:59-80]](), [[pixelle_video/services/frame_processor.py:151-170]]()

---

## Technical Dependencies

### System Requirements
For HTML rendering to work correctly on Linux (Docker), the environment must have `fontconfig` and CJK fonts installed to support multi-language subtitles [[pixelle_video/services/frame_html.py:18-26]]().
- **Packages**: `fonts-noto-cjk`, `fonts-liberation`, `fontconfig` [[Dockerfile:24-28]]().
- **Playwright**: Chromium must be installed with system dependencies [[Dockerfile:55]]().

### Implementation Mapping
The following diagram maps high-level processing steps to specific code entities and system requirements.

**Diagram: System Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Generate Speech"]
        B["Render Subtitles"]
        C["Combine Assets"]
    end

    subgraph "Code Entity Space"
        A --- TTS["TTSService._call_local_tts"]
        B --- HTML["HTMLFrameGenerator.generate_frame"]
        C --- VS["VideoService.create_video_segment"]
    end

    subgraph "System Requirements"
        TTS --- E["edge-tts lib"]
        HTML --- F["Playwright/Chromium"]
        HTML --- G["fontconfig / Noto CJK"]
        VS --- H["FFmpeg binary"]
    end
```
**Sources:** [[pixelle_video/services/tts_service.py:141-147]](), [[pixelle_video/services/frame_html.py:18-26]](), [[Dockerfile:24-28]](), [[packaging/windows/config/build_config.yaml:17-21]]()

---

# Page: Post-Production & Assembly

# Post-Production & Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bgm/default.mp3](bgm/default.mp3)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/video.py](pixelle_video/services/video.py)

</details>



This stage represents the final phase of the Pixelle-Video pipeline. After individual video segments (corresponding to storyboard frames) have been generated, the system must consolidate these assets into a cohesive final product. This process involves concatenating video clips, normalizing audio levels, mixing background music (BGM), and ensuring temporal alignment between visual and auditory components.

## VideoService Overview

The `VideoService` class is the primary engine for media manipulation, built on top of `ffmpeg-python` [pixelle_video/services/video.py:60-64](). It provides high-performance composition utilities that prioritize "stream copying" to preserve video quality whenever possible [pixelle_video/services/video.py:65-65]().

### Key Capabilities
- **Concatenation**: Joining multiple `.mp4` segments into a single file [pixelle_video/services/video.py:108-116]().
- **Audio Merging**: Overlaying narration or sound effects onto video streams [pixelle_video/services/video.py:77-81]().
- **BGM Mixing**: Adding looped or single-play background music with configurable volume [pixelle_video/services/video.py:83-89]().
- **Static Conversion**: Creating video segments from a single image and an audio file [pixelle_video/services/video.py:91-96]().

## Assembly Implementation & Data Flow

The assembly process is typically triggered at the end of a pipeline's lifecycle (e.g., in `StandardPipeline`). It transforms a collection of segment files into the `final.mp4` stored in the task's persistence directory.

### Concatenation Methods

`VideoService` supports two distinct methods for joining video segments, selected via the `method` parameter in `concat_videos` [pixelle_video/services/video.py:112-112]().

| Method | Implementation | Use Case | Pros/Cons |
| :--- | :--- | :--- | :--- |
| **Demuxer** | `_concat_demuxer` | Segments with identical codecs/resolution | **Fast**: No re-encoding; uses `-c copy` [pixelle_video/services/video.py:194-194](). |
| **Filter** | `_concat_filter` | Segments with varying formats | **Flexible**: Handles mixed resolutions; requires re-encoding [pixelle_video/services/video.py:208-210](). |

### BGM Mixing Strategy

Background music is integrated during the concatenation process. If a `bgm_path` is provided to `concat_videos`, the service first creates a silent concatenated video, then applies the BGM [pixelle_video/services/video.py:142-161]().

1. **Looping**: If `bgm_mode="loop"`, the BGM is looped to match the total duration of the video [pixelle_video/services/video.py:115-115]().
2. **Volume Control**: The `bgm_volume` parameter (default `0.2`) scales the BGM amplitude to ensure narrations remain audible [pixelle_video/services/video.py:114-114]().
3. **Temporary Files**: Intermediate files (e.g., `_no_bgm.mp4`) are generated and automatically cleaned up after the final mix [pixelle_video/services/video.py:144-159]().

### Code Entity Mapping: Assembly Logic
The following diagram illustrates how the `VideoService` interacts with FFmpeg to produce the final asset.

Title: Video Assembly Data Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        VS["VideoService (video.py)"]
        CV["concat_videos()"]
        AB["_add_bgm_to_video()"]
        CD["_concat_demuxer()"]
    end

    subgraph "Natural Language Space"
        Segs["Video Segments (01.mp4, 02.mp4...)"]
        BGM["BGM File (default.mp3)"]
        Final["final.mp4"]
    end

    Segs --> CV
    CV --> CD
    CD -->|"Intermediate File"| AB
    BGM --> AB
    AB --> Final

    style VS stroke-width:2px
    style CV stroke-dasharray: 5 5
```
Sources: [pixelle_video/services/video.py:108-161](), [pixelle_video/services/video.py:169-206]()

## Task Storage & Persistence

The `PersistenceService` manages the directory structure where post-production results are stored. Every generation task is assigned a unique `task_id` [pixelle_video/services/persistence.py:34-34]().

### Directory Structure
- `output/{task_id}/final.mp4`: The finished video [pixelle_video/services/persistence.py:37-37]().
- `output/{task_id}/metadata.json`: Contains task status and configuration [pixelle_video/services/persistence.py:35-35]().
- `output/{task_id}/storyboard.json`: Stores the prompts and frame metadata [pixelle_video/services/persistence.py:36-36]().
- `output/{task_id}/frames/`: Contains intermediate assets like segment `.mp4` files and TTS `.mp3` files [pixelle_video/services/persistence.py:38-41]().

### Indexing
To support rapid retrieval in the Web UI's History page, the `PersistenceService` maintains a `.index.json` file in the root output directory [pixelle_video/services/persistence.py:71-72](). This index is updated every time `save_task_metadata` is called [pixelle_video/services/persistence.py:132-132]().

Title: Persistence Service Architecture
```mermaid
graph LR
    subgraph "PersistenceService (persistence.py)"
        STM["save_task_metadata()"]
        SSB["save_storyboard()"]
        UIX["_update_index_for_task()"]
    end

    subgraph "Filesystem (output/)"
        IDX[".index.json"]
        META["metadata.json"]
        SBJ["storyboard.json"]
        VID["final.mp4"]
    end

    STM --> META
    STM --> UIX
    UIX --> IDX
    SSB --> SBJ
    
    style IDX stroke-width:2px
```
Sources: [pixelle_video/services/persistence.py:28-132](), [pixelle_video/services/persistence.py:200-204]()

## Error Handling in Post-Production

The assembly stage includes several safeguards:
1. **FFmpeg Check**: The `VideoService` lazily verifies the existence of the FFmpeg binary on the system path during the first operation [pixelle_video/services/video.py:102-106]().
2. **Empty Input**: `concat_videos` raises a `ValueError` if the input segment list is empty [pixelle_video/services/video.py:131-132]().
3. **Single Segment Optimization**: If only one video segment exists, the service performs a simple file copy instead of invoking a complex FFmpeg concatenation filter [pixelle_video/services/video.py:134-137]().
4. **Subprocess Capture**: FFmpeg errors are captured from `stderr` and wrapped in a `RuntimeError` with the specific command output for debugging [pixelle_video/services/video.py:200-203]().

Sources: [pixelle_video/services/video.py:44-57](), [pixelle_video/services/video.py:129-167](), [pixelle_video/services/persistence.py:13-58]()

---

# Page: Specialized Pipelines

# Specialized Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/pipelines/asset_based.py](pixelle_video/pipelines/asset_based.py)
- [pixelle_video/services/api_asset_analysis.py](pixelle_video/services/api_asset_analysis.py)
- [pixelle_video/services/api_services/vlm_client.py](pixelle_video/services/api_services/vlm_client.py)
- [pixelle_video/services/api_services/vlm_dashscope.py](pixelle_video/services/api_services/vlm_dashscope.py)
- [pixelle_video/services/media.py](pixelle_video/services/media.py)
- [web/pipelines/action_transfer.py](web/pipelines/action_transfer.py)
- [web/pipelines/asset_based.py](web/pipelines/asset_based.py)
- [web/pipelines/digital_human.py](web/pipelines/digital_human.py)
- [web/pipelines/i2v.py](web/pipelines/i2v.py)

</details>



Beyond standard text-to-video generation, Pixelle-Video provides three specialized pipelines designed for professional content creation using existing assets, digital human synthesis, and motion transfer. These pipelines extend the `LinearVideoPipeline` [pixelle_video/pipelines/asset_based.py:43-43]() or use custom UI orchestrators to handle complex multi-stage workflows.

## 4.1 Asset-Based Pipeline
The Asset-Based Pipeline is designed for users who have a library of existing images and videos and wish to transform them into a cohesive marketing video with AI-generated narrations and background music.

*   **VLM Analysis**: Uses `APIAssetAnalysisService` [pixelle_video/services/api_asset_analysis.py:25-25]() to analyze uploaded assets via Vision-Language Models (VLMs) like Qwen-VL [pixelle_video/services/api_services/vlm_dashscope.py:21-21](). It generates descriptive metadata for each asset.
*   **Asset Indexing**: Builds an in-memory `asset_index` [pixelle_video/pipelines/asset_based.py:85-85]() that maps user intent to the most relevant uploaded media.
*   **Workflow Execution**: Supports animating static images via Image-to-Video (I2V) workflows or directly using video clips within the final assembly.

For implementation details on asset analysis and scene matching, see [Asset-Based Pipeline](#4.1).

**Pipeline to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent & Assets"]
    end

    subgraph "Code Entity Space"
        UI["AssetBasedPipelineUI"]
        Core["AssetBasedPipeline"]
        VLM["APIAssetAnalysisService"]
        Index["asset_index (Dict)"]
    end

    UserIntent --> UI
    UI --> Core
    Core -- "analyzes via" --> VLM
    VLM -- "populates" --> Index
    Index -- "guides" --> Core
```
Sources: [web/pipelines/asset_based.py:43-47](), [pixelle_video/pipelines/asset_based.py:70-85](), [pixelle_video/services/api_asset_analysis.py:25-58]()

## 4.2 Digital Human Pipeline
The Digital Human Pipeline focuses on creating "talking head" videos. It orchestrates a complex sequence involving character synthesis, script generation, and lip-syncing.

*   **Multi-Stage Workflow**: The pipeline typically follows a three-step process:
    1.  **Character Synthesis**: Generating or using a provided character image.
    2.  **Audio Generation**: Converting an LLM-generated script into speech via `TTSService`.
    3.  **Lip-Sync**: Using specialized ComfyUI workflows (e.g., `digital_combination.json`) to synchronize the character's mouth movements with the audio [web/pipelines/digital_human.py:152-152]().
*   **UI Modes**: Supports both standard "digital" and "customize" modes for varying levels of control over the character's appearance and background [web/pipelines/digital_human.py:151-154]().

For details on the lip-sync orchestration and character customization, see [Digital Human Pipeline](#4.2).

**Digital Human Logic Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        UI["DigitalHumanPipelineUI"]
        W1["digital_image.json (Character)"]
        W2["digital_combination.json (Lip-Sync)"]
        TTS["TTSService"]
    end

    UI --> W1
    UI --> TTS
    W1 --> W2
    TTS --> W2
    W2 --> FinalVideo["Final Talking Head Video"]
```
Sources: [web/pipelines/digital_human.py:26-32](), [web/pipelines/digital_human.py:150-155]()

## 4.3 Action Transfer & Image-to-Video Pipelines
These pipelines provide focused creative tools for animating static content or transferring motion between subjects.

*   **Action Transfer**: The `ActionTransferPipelineUI` [web/pipelines/action_transfer.py:28-28]() extracts motion from a reference video and applies it to a target image. It relies on workflows prefixed with `af_` (Action Follow) [web/pipelines/action_transfer.py:186-186]().
*   **Image-to-Video (I2V)**: The `ImageToVideoPipelineUI` [web/pipelines/i2v.py:27-27]() animates a single static image based on a text prompt. It filters for workflows prefixed with `i2v_` [web/pipelines/i2v.py:86-86]() or API models with `first_frame_i2v` capabilities [web/pipelines/i2v.py:79-79]().

For details on motion extraction and I2V parameter mapping, see [Action Transfer & Image-to-Video Pipelines](#4.3).

| Pipeline | UI Class | Workflow Prefix | Key Input |
| :--- | :--- | :--- | :--- |
| **Action Transfer** | `ActionTransferPipelineUI` | `af_*` | Reference Video + Target Image |
| **Image-to-Video** | `ImageToVideoPipelineUI` | `i2v_*` | Target Image + Text Prompt |

Sources: [web/pipelines/action_transfer.py:28-34](), [web/pipelines/i2v.py:27-33](), [web/pipelines/i2v.py:82-87]()

---

# Page: Asset-Based Pipeline

# Asset-Based Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/pipelines/asset_based.py](pixelle_video/pipelines/asset_based.py)
- [pixelle_video/services/api_asset_analysis.py](pixelle_video/services/api_asset_analysis.py)
- [pixelle_video/services/api_services/vlm_client.py](pixelle_video/services/api_services/vlm_client.py)
- [pixelle_video/services/api_services/vlm_dashscope.py](pixelle_video/services/api_services/vlm_dashscope.py)
- [pixelle_video/services/video_analysis.py](pixelle_video/services/video_analysis.py)
- [templates/1080x1920/asset_default.html](templates/1080x1920/asset_default.html)
- [web/pipelines/asset_based.py](web/pipelines/asset_based.py)
- [workflows/runninghub/video_understanding.json](workflows/runninghub/video_understanding.json)
- [workflows/selfhost/analyse_image.json](workflows/selfhost/analyse_image.json)
- [workflows/selfhost/analyse_video.json](workflows/selfhost/analyse_video.json)

</details>



The **Asset-Based Pipeline** is a specialized video generation workflow designed to transform user-provided media (images and videos) into cohesive marketing or storytelling videos. Unlike the standard text-to-video pipeline which generates AI media from scratch, this pipeline leverages Vision Language Models (VLMs) to understand existing assets and arrange them according to an LLM-generated script.

## 1. Pipeline Lifecycle & Implementation

The `AssetBasedPipeline` inherits from `LinearVideoPipeline` and implements an eight-step lifecycle [pixelle_video/pipelines/asset_based.py:70-75](). It manages an internal `asset_index` to store metadata about the user's files after analysis [pixelle_video/pipelines/asset_based.py:85]().

### 1.1 Execution Flow
When the pipeline is invoked via `__call__`, it initializes a `PipelineContext` containing the asset paths, target duration, and user intent [pixelle_video/pipelines/asset_based.py:87-141]().

| Step | Method | Description |
| :--- | :--- | :--- |
| **1. Setup** | `setup_environment` | Creates task directories and performs VLM analysis on all provided assets [pixelle_video/pipelines/asset_based.py:164-183](). |
| **2. Title** | `determine_title` | Generates a video title if not provided by the user. |
| **3. Content** | `generate_content` | LLM generates a `VideoScript` (scenes + narrations) based on asset descriptions and user intent [pixelle_video/pipelines/asset_based.py:57-68](). |
| **4. Planning** | `plan_visuals` | Matches the generated script scenes to the most appropriate assets in the `asset_index`. |
| **5. Storyboard** | `initialize_storyboard` | Constructs the `Storyboard` object, mapping assets to frames. |
| **6. Production** | `produce_assets` | Generates TTS audio for narrations and processes static images into video segments. |
| **7. Post-Prod** | `post_production` | Concatenates segments and mixes background music. |
| **8. Finalize** | `finalize` | Cleans up temporary files and returns the final video path. |

**Sources:** [pixelle_video/pipelines/asset_based.py:70-157]()

## 2. Asset Analysis & VLM Integration

The pipeline uses `APIAssetAnalysisService` (or workflow-based services) to "see" the content of uploaded files. This analysis is critical for the LLM to write a script that actually refers to the visual content provided.

### 2.1 API-Based Analysis
The `APIAssetAnalysisService` interacts with VLM providers like DashScope (Qwen-VL) [pixelle_video/services/api_asset_analysis.py:25-40](). It uses specialized prompts to extract marketing-relevant details from images and videos [pixelle_video/services/api_asset_analysis.py:41-57]().

### 2.2 Workflow-Based Analysis
Alternatively, the system can use local or cloud-based ComfyUI workflows:
*   **Image:** `workflows/selfhost/analyse_image.json` uses the `AILab_QwenVL` node [workflows/selfhost/analyse_image.json:39-43]().
*   **Video:** `workflows/selfhost/analyse_video.json` utilizes `VHS_LoadVideo` to sample frames for the VLM [workflows/selfhost/analyse_video.json:13-17]().

### Data Flow: Asset to Metadata
The following diagram illustrates how raw assets are converted into the `asset_index` used by the LLM.

**Asset Analysis Logic**
```mermaid
graph TD
    A["User Assets (List[str])"] --> B["AssetBasedPipeline.setup_environment()"]
    B --> C{"Asset Type?"}
    C -- "Image" --> D["APIAssetAnalysisService.analyze_image()"]
    C -- "Video" --> E["VideoAnalysisService.__call__()"]
    
    subgraph "VLM Providers"
        D --> F["QwenVLClient.chat() (DashScope)"]
        E --> G["ComfyKit.execute(analyse_video.json)"]
    end
    
    F --> H["Text Description"]
    G --> H
    H --> I["asset_index (Dict)"]
    I --> J["LLM Script Generation"]
```
**Sources:** [pixelle_video/pipelines/asset_based.py:164-201](), [pixelle_video/services/api_asset_analysis.py:125-133](), [pixelle_video/services/video_analysis.py:140-150]()

## 3. Scripting and Asset Matching

The pipeline generates a structured `VideoScript` using Pydantic models to ensure the LLM output includes scene numbers, specific asset paths, and narrations [pixelle_video/pipelines/asset_based.py:57-68]().

1.  **Context Injection:** The descriptions stored in `asset_index` are injected into the LLM prompt.
2.  **Scene Mapping:** The LLM selects which asset (e.g., `img_01.jpg`) fits which part of the narration.
3.  **Duration Estimation:** The LLM estimates scene duration, which is later refined by the actual TTS audio length [pixelle_video/pipelines/asset_based.py:62]().

**Sources:** [pixelle_video/pipelines/asset_based.py:55-68]()

## 4. Technical Implementation of Production

### 4.1 HTML-Based Composition
Static assets (images) are rendered into video frames using HTML templates like `templates/1080x1920/asset_default.html`. This template contains logic to conditionally render the `<img>` tag only if an image asset is provided, otherwise leaving space for a video overlay [templates/1080x1920/asset_default.html:157-171]().

### 4.2 Multi-Narration Audio
For scenes with multiple narration sentences [pixelle_video/pipelines/asset_based.py:61](), the `AssetBasedPipeline` generates individual TTS files and concatenates them to form the full audio track for that segment.

### 4.3 Image-to-Video (I2V) Animation
If configured, static images can be "animated" using I2V workflows before being sent to the frame processor, adding dynamic motion to otherwise still marketing assets.

**System Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Intent["'Sell pet food'"]
        Assets["[dog.jpg, cat.mp4]"]
    end

    subgraph "Code Entity Space"
        Pipeline["AssetBasedPipeline (pipelines/asset_based.py)"]
        UI["AssetBasedPipelineUI (web/pipelines/asset_based.py)"]
        Analysis["APIAssetAnalysisService (services/api_asset_analysis.py)"]
        VLM["QwenVLClient (services/api_services/vlm_dashscope.py)"]
        Template["asset_default.html (templates/1080x1920/)"]
    end

    UI -- "collects" --> Assets
    UI -- "triggers" --> Pipeline
    Pipeline -- "calls" --> Analysis
    Analysis -- "requests" --> VLM
    Pipeline -- "renders" --> Template
```
**Sources:** [web/pipelines/asset_based.py:43-59](), [pixelle_video/pipelines/asset_based.py:70-85](), [pixelle_video/services/api_asset_analysis.py:25-35](), [templates/1080x1920/asset_default.html:1-20]()

## 5. UI Implementation

The `AssetBasedPipelineUI` provides a specialized interface for this workflow [web/pipelines/asset_based.py:43-49]():
*   **Asset Upload:** A multi-file uploader that handles images and videos, saving them to a temporary task directory [web/pipelines/asset_based.py:103-117]().
*   **Preview Grid:** A 3-column grid for users to verify their uploaded media [web/pipelines/asset_based.py:128-139]().
*   **Intent Configuration:** Text areas for "Video Title" and "Video Intent" which serve as the primary prompt for the LLM [web/pipelines/asset_based.py:144-166]().

**Sources:** [web/pipelines/asset_based.py:91-166]()

---

# Page: Digital Human Pipeline

# Digital Human Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/services/media.py](pixelle_video/services/media.py)
- [web/components/digital_tts_config.py](web/components/digital_tts_config.py)
- [web/pipelines/__init__.py](web/pipelines/__init__.py)
- [web/pipelines/action_transfer.py](web/pipelines/action_transfer.py)
- [web/pipelines/digital_human.py](web/pipelines/digital_human.py)
- [web/pipelines/i2v.py](web/pipelines/i2v.py)
- [workflows/runninghub/digital_combination.json](workflows/runninghub/digital_combination.json)
- [workflows/runninghub/digital_customize.json](workflows/runninghub/digital_customize.json)
- [workflows/runninghub/digital_image.json](workflows/runninghub/digital_image.json)

</details>



The Digital Human Pipeline is a specialized video generation system designed to create talking-head videos. It integrates character synthesis, script-driven audio generation, and lip-sync video production into a cohesive three-stage workflow. This pipeline is particularly optimized for marketing and presentation content where a digital avatar interacts with products or speaks directly to the camera.

## Pipeline Architecture

The pipeline operates by orchestrating multiple AI services: character image generation (MediaService), narration generation (LLMService), voice synthesis (TTSService), and finally, lip-sync video synthesis (MediaService via specialized workflows).

### Data Flow & Orchestration
The following diagram illustrates the transition from user input (Natural Language Space) to the execution of code entities and AI workflows.

**Digital Human Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input (Topic/Script)"]
        B["Character Description"]
    end

    subgraph "Code Entity Space (DigitalHumanPipelineUI)"
        C["render_digital_human_input()"]
        D["render_digital_human_mode()"]
        E["render_style_config()"]
        F["_render_output_preview()"]
    end

    subgraph "Service Layer (PixelleVideoCore)"
        G["LLMService.generate_narrations()"]
        H["TTSService.synthesize()"]
        I["MediaService (Workflow Execution)"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F -- "Dispatch" --> G
    G -- "Script" --> H
    H -- "Audio" --> I
    I -- "Final Video" --> F
```
**Sources:** [web/pipelines/digital_human.py:26-75](), [web/components/digital_tts_config.py:28-53]()

---

## Core Components

### 1. DigitalHumanPipelineUI
Defined in `web/pipelines/digital_human.py`, this class manages the Streamlit interface for the pipeline. It uses a three-column layout to separate asset management, configuration, and preview.

*   **Left Column:** Handles character asset uploads (JPG, PNG, WebP) and saves them to a session-specific temporary directory `temp/assets_{session_id}` [web/pipelines/digital_human.py:49-110]().
*   **Middle Column:** Configures the generation mode (Digital Image vs. Digital Customize) and TTS settings [web/pipelines/digital_human.py:58-62]().
*   **Right Column:** Aggregates parameters and triggers the `_render_output_preview` method to start generation [web/pipelines/digital_human.py:66-75]().

### 2. Generation Modes
The pipeline supports distinct operational modes based on the required output complexity:

| Mode | Workflow Identifier | Description |
| :--- | :--- | :--- |
| **Digital Image** | `digital_image.json` | Generates a static digital human character from a prompt or reference. |
| **Digital Combination** | `digital_combination.json` | Combines a digital human with product assets. |
| **Digital Customize** | `digital_customize.json` | Full customization of character actions and backgrounds. |

**Sources:** [web/pipelines/digital_human.py:150-154](), [workflows/runninghub/digital_image.json:1-4](), [workflows/runninghub/digital_customize.json:1-4]()

---

## Technical Implementation

### Workflow Orchestration
The pipeline relies on `MediaService` to execute ComfyUI workflows. It identifies these workflows by scanning the `workflows/` directory for files with the `digital_` prefix [pixelle_video/services/media.py:68-103]().

**Workflow Execution Sequence**
```mermaid
sequenceDiagram
    participant UI as DigitalHumanPipelineUI
    participant Core as PixelleVideoCore
    participant Media as MediaService
    participant Comfy as ComfyKit/RunningHub

    UI->>Core: generate_video(params)
    Core->>Media: __call__(prompt, workflow="digital_image.json")
    Media->>Media: _resolve_workflow_path()
    Media->>Comfy: execute(workflow_id, inputs)
    Comfy-->>Media: MediaResult (URL/Duration)
    Media-->>Core: MediaResult
    Core-->>UI: VideoGenerationResult
```
**Sources:** [pixelle_video/services/media.py:118-183](), [web/pipelines/digital_human.py:128-154]()

### TTS Integration
The `render_style_config` function provides two modes for audio generation [web/components/digital_tts_config.py:46-53]():
1.  **Local Mode:** Uses Edge TTS for fast, high-quality synthesis with adjustable speed and voice selection [web/components/digital_tts_config.py:64-116]().
2.  **ComfyUI Mode:** Allows for voice cloning by uploading a reference audio file (`ref_audio`), which is processed through a dedicated workflow like `tts_index2.json` [web/components/digital_tts_config.py:124-147]().

---

## Specialized Sub-Pipelines

Beyond the standard digital human flow, the system includes related specialized UIs that share the asset-handling logic:

### Action Transfer Pipeline
Managed by `ActionTransferPipelineUI`, this pipeline extracts motion from a reference video and applies it to a target image [web/pipelines/action_transfer.py:28-42]().
*   **Input:** Video asset (MP4/MKV) and target image [web/pipelines/action_transfer.py:73-151]().
*   **Logic:** Uses `VideoFileClip` to determine the duration of the reference motion to ensure the generated video matches the source timing [web/pipelines/action_transfer.py:122-132]().

### Image-to-Video (I2V) Pipeline
Managed by `ImageToVideoPipelineUI`, it animates static images based on text prompts [web/pipelines/i2v.py:27-41]().
*   **Workflow Filtering:** Specifically looks for workflows with the `i2v_` prefix or API models with `first_frame_i2v` capability [web/pipelines/i2v.py:74-87]().

**Sources:** [web/pipelines/action_transfer.py:1-42](), [web/pipelines/i2v.py:1-41](), [web/pipelines/__init__.py:26-31]()

---

# Page: Action Transfer & Image-to-Video Pipelines

# Action Transfer & Image-to-Video Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/services/media.py](pixelle_video/services/media.py)
- [web/pipelines/action_transfer.py](web/pipelines/action_transfer.py)
- [web/pipelines/digital_human.py](web/pipelines/digital_human.py)
- [web/pipelines/i2v.py](web/pipelines/i2v.py)
- [workflows/runninghub/af_scail.json](workflows/runninghub/af_scail.json)
- [workflows/runninghub/i2v_LTX2.json](workflows/runninghub/i2v_LTX2.json)

</details>



This section covers the specialized pipelines designed for animating static assets and transferring motion from reference videos. Unlike the standard text-to-video pipeline, these workflows prioritize visual consistency and precise motion control through the use of reference media and specialized ComfyUI workflows.

## Overview of Specialized Animation Pipelines

Pixelle-Video provides two primary interfaces for advanced media manipulation:
1.  **Action Transfer (`ActionTransferPipelineUI`)**: Extracts motion/pose information from a reference video and applies it to a target image.
2.  **Image-to-Video (`ImageToVideoPipelineUI`)**: Animates a static image based on a text prompt describing the desired movement.

These pipelines rely on specific workflow naming conventions (`af_*` for Action Transfer and `i2v_*` for Image-to-Video) to facilitate automatic discovery and parameter mapping within the `MediaService`.

### Workflow Prefix Conventions
The system uses prefixes to categorize workflows in the `workflows/` directory:
*   `af_`: Action Follow / Action Transfer workflows (e.g., `af_scail.json`) [workflows/runninghub/af_scail.json:1-4]().
*   `i2v_`: Image-to-Video workflows (e.g., `i2v_LTX2.json`) [workflows/runninghub/i2v_LTX2.json:1-4]().

Sources: [web/pipelines/action_transfer.py:28-33](), [web/pipelines/i2v.py:27-32](), [pixelle_video/services/media.py:68-108]()

---

## Action Transfer Pipeline

The `ActionTransferPipelineUI` allows users to provide a reference video and a target image. The system processes the reference video to extract skeletal or optical flow data (depending on the underlying ComfyUI nodes) and applies that motion to the character or object in the uploaded image.

### Implementation and Data Flow
The UI is structured into a three-column layout:
*   **Left Column**: Reference Video Upload. It supports `mp4`, `mkv`, and `mov` formats [web/pipelines/action_transfer.py:86-87](). It also calculates the reference video duration using `moviepy.editor.VideoFileClip` [web/pipelines/action_transfer.py:5-5](), [web/pipelines/action_transfer.py:123-125]().
*   **Middle Column**: Target Image Upload. Users upload the static image they wish to animate [web/pipelines/action_transfer.py:145-151]().
*   **Right Column**: Execution and Preview. Combines all parameters and dispatches the generation task [web/pipelines/action_transfer.py:65-75]().

### Action Transfer System Architecture
The following diagram bridges the UI components to the underlying service logic.

"Action Transfer System Mapping"
```mermaid
graph TD
    subgraph "Web UI (ActionTransferPipelineUI)"
        UI["ActionTransferPipelineUI [web/pipelines/action_transfer.py]"]
        V_IN["render_action_transfer_video_input()"]
        I_IN["render_action_transfer_assets_input()"]
    end

    subgraph "Core Services"
        PVC["PixelleVideoCore [pixelle_video/service.py]"]
        MS["MediaService [pixelle_video/services/media.py]"]
        CBS["ComfyBaseService [pixelle_video/services/comfy_base_service.py]"]
    end

    subgraph "Workflows"
        WF["af_*.json (e.g. af_scail.json)"]
    end

    UI -- "1. Upload Assets" --> V_IN
    UI -- "2. Upload Image" --> I_IN
    UI -- "3. Dispatch" --> PVC
    PVC -- "4. Generate Media" --> MS
    MS -- "5. Resolve Workflow" --> CBS
    CBS -- "6. Execute" --> WF
```
Sources: [web/pipelines/action_transfer.py:28-75](), [pixelle_video/services/media.py:29-66](), [workflows/runninghub/af_scail.json:1-4]()

---

## Image-to-Video (I2V) Pipeline

The `ImageToVideoPipelineUI` focuses on animating static images via text prompts. It is highly flexible, supporting both local ComfyUI workflows and cloud-based API providers (e.g., DashScope, Kling).

### Workflow Discovery Logic
The pipeline uses `list_i2v_workflows()` to filter available models [web/pipelines/i2v.py:74-87]():
*   **API Source**: Filters for models with the `first_frame_i2v` ability [web/pipelines/i2v.py:79-80]().
*   **Local/RunningHub Source**: Scans for workflows prefixed with `i2v_` [web/pipelines/i2v.py:86-87]().

### Data Flow for I2V
1.  **Asset Handling**: Images are uploaded and stored in a temporary directory (`temp/assets_{session_id}`) [web/pipelines/i2v.py:102-104]().
2.  **Prompt Input**: Users provide a text prompt describing the motion [web/pipelines/i2v.py:127-133]().
3.  **Workflow Selection**: The UI identifies compatible workflows based on the `i2v_` prefix or `first_frame_i2v` capability [web/pipelines/i2v.py:169-176]().

### Image-to-Video Pipeline Flow
This diagram illustrates the transition from user input to the execution of specialized I2V workflows.

"Image-to-Video Data Flow"
```mermaid
graph LR
    subgraph "User Input"
        IMG["Uploaded Image"]
        TXT["Motion Prompt"]
    end

    subgraph "UI Registry"
        I2V_UI["ImageToVideoPipelineUI [web/pipelines/i2v.py]"]
    end

    subgraph "Media Dispatcher"
        MS["MediaService [pixelle_video/services/media.py]"]
        LIST["_scan_workflows()"]
    end

    subgraph "Execution Target"
        RH["RunningHub (i2v_LTX2.json)"]
        API["API Provider (first_frame_i2v)"]
    end

    IMG & TXT --> I2V_UI
    I2V_UI -- "Request Generation" --> MS
    LIST -- "Filters i2v_ prefix" --> MS
    MS -- "Selects" --> RH
    MS -- "Selects" --> API
```
Sources: [web/pipelines/i2v.py:74-110](), [pixelle_video/services/media.py:68-108](), [workflows/runninghub/i2v_LTX2.json:1-4]()

---

## Result Handling and Persistence

Both pipelines utilize shared utility functions for handling the output of the `MediaService`.

### Storage and History
*   **Task Output**: Each generation creates a unique task directory via `create_task_output_dir` [web/pipelines/action_transfer.py:26-26](), [web/pipelines/i2v.py:25-25]().
*   **History Persistence**: Successful generations are recorded in the local history index using `save_web_generation_history` [web/pipelines/action_transfer.py:23-23](), [web/pipelines/i2v.py:22-22]().

### MediaService Call Structure
When these pipelines call the `MediaService`, they pass specific `media_type` and `workflow` parameters:
```python
# Conceptual call within the pipeline
media_result = await pixelle_video.media(
    prompt=prompt_text,
    workflow="i2v_LTX2.json",
    media_type="video",
    image_path=uploaded_image_path,
    duration=duration
)
```
The `MediaService` then maps these to the correct ComfyUI nodes or API endpoints [pixelle_video/services/media.py:118-139]().

Sources: [web/pipelines/action_transfer.py:23-26](), [web/pipelines/i2v.py:22-25](), [pixelle_video/services/media.py:118-183]()

---

# Page: AI Services & Provider Integrations

# AI Services & Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [NOTICE](NOTICE)
- [api/dependencies.py](api/dependencies.py)
- [packaging/windows/config/build_config.yaml](packaging/windows/config/build_config.yaml)
- [pixelle_video/config/__init__.py](pixelle_video/config/__init__.py)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/llm_presets.py](pixelle_video/llm_presets.py)
- [pixelle_video/services/llm_service.py](pixelle_video/services/llm_service.py)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/settings.py](web/components/settings.py)

</details>



This page provides a high-level overview of the AI service layer in Pixelle-Video. The system is designed with a provider-agnostic architecture, allowing it to interface with local models (Ollama, Edge TTS), self-hosted ComfyUI instances, and various commercial cloud APIs (OpenAI, DashScope, Kling, etc.).

All AI services are managed by the `PixelleVideoCore` hub [pixelle_video/service.py:23-23](), which ensures that configuration changes are propagated through the `ConfigManager` singleton [pixelle_video/config/manager.py:25-25]().

### AI Service Architecture Overview

The architecture bridges the gap between the "Natural Language Space" (prompts, scripts) and the "Code Entity Space" (API clients, workflow JSONs) through specialized service classes.

**Service-Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Topic["Topic / Script"]
        VisualDesc["Visual Descriptions"]
    end

    subgraph "Service Layer (Code Entity Space)"
        LLM["LLMService"]
        TTS["TTSService"]
        Media["MediaService / APIProviderMediaService"]
    end

    subgraph "Provider Space"
        OpenAI["OpenAI / Qwen / Ollama"]
        Edge["Edge TTS / ComfyUI TTS"]
        Comfy["ComfyUI / RunningHub"]
        CloudMedia["Kling / DashScope / ARK"]
    end

    Topic --> LLM
    VisualDesc --> Media
    LLM --> OpenAI
    TTS --> Edge
    Media --> Comfy
    Media --> CloudMedia
    
    style LLM stroke-dasharray: 5 5
    style TTS stroke-dasharray: 5 5
    style Media stroke-dasharray: 5 5
```
**Sources:** [pixelle_video/services/llm_service.py:31-31](), [pixelle_video/services/tts_service.py:30-30](), [pixelle_video/service.py:23-60]()

---

### LLM Service

The `LLMService` handles all text generation tasks, including scriptwriting, visual planning, and asset analysis. It uses a "client-per-call" pattern [pixelle_video/services/llm_service.py:162-163]() to support dynamic parameter overrides and hot-reloading of API credentials from `ConfigManager` [pixelle_video/services/llm_service.py:69-81]().

*   **Standardization**: All providers (OpenAI, Claude, DeepSeek, Qwen, Ollama) are accessed via the OpenAI SDK protocol [pixelle_video/services/llm_service.py:37-45]().
*   **Structured Output**: Supports Pydantic schema injection to ensure the LLM returns valid JSON for storyboards and prompts [pixelle_video/services/llm_service.py:139-140]().
*   **Discovery**: Includes utility functions to fetch available models from the provider's `/v1/models` endpoint [pixelle_video/utils/llm_util.py:54-54]().

For implementation details, model presets, and parsing strategies, see **[LLM Service](#5.1)**.

**Sources:** [pixelle_video/services/llm_service.py:31-161](), [pixelle_video/llm_presets.py:22-60](), [pixelle_video/utils/llm_util.py:96-110]()

---

### TTS Service

The `TTSService` converts generated narrations into audio files. It operates in two primary modes determined by the `inference_mode` configuration [pixelle_video/services/tts_service.py:115-115]():

1.  **Local Mode**: Uses `edge-tts` for high-quality, zero-cost synthesis without external GPU requirements [pixelle_video/services/tts_service.py:141-147]().
2.  **Workflow Mode**: Inherits from `ComfyBaseService` to execute complex TTS workflows (e.g., GPT-SoVITS, CosyVoice) on ComfyUI or RunningHub [pixelle_video/services/tts_service.py:30-30]().

The service handles speed-to-rate conversion [pixelle_video/services/tts_service.py:168-168]() and voice selection via a standardized catalog [pixelle_video/tts_voices.py]().

For details on voice cloning and workflow resolution, see **[TTS Service](#5.2)**.

**Sources:** [pixelle_video/services/tts_service.py:30-140](), [pixelle_video/utils/tts_util.py:26-26]()

---

### Media Generation Services

Media generation is split between workflow-based execution and direct API adapters.

*   **MediaService**: Manages media generation via ComfyUI JSON workflows. It utilizes `ComfyKit` to handle node injection and remote execution [pixelle_video/service.py:114-118]().
*   **APIProviderMediaService**: Provides direct integration with commercial media APIs (Kling AI, Alibaba DashScope, ByteDance ARK) for users who do not wish to maintain a ComfyUI server.

**Media Provider Dispatch Logic**

```mermaid
graph LR
    Core["PixelleVideoCore"] -- "generate_video()" --> Pipeline["VideoPipeline"]
    Pipeline -- "produce_frame()" --> MediaSvc["MediaService / APIProviderMediaService"]
    
    MediaSvc -- "Workflow" --> Comfy["ComfyUI / RunningHub"]
    MediaSvc -- "Direct API" --> DashScope["DashScope (Qwen-VL/Wan)"]
    MediaSvc -- "Direct API" --> Kling["Kling AI"]
    MediaSvc -- "Direct API" --> ARK["Volcengine ARK"]
```

For information on capability metadata, prompt neutralization, and duration normalization, see **[Media Generation Services](#5.3)**.

**Sources:** [pixelle_video/service.py:100-130](), [pixelle_video/config/manager.py:150-156]()

---

### Provider Configuration & Discovery

System configuration is managed through `web/components/settings.py`, which provides a UI for:
*   Selecting LLM presets (Qwen, GPT-4o, etc.) [web/components/settings.py:42-60]().
*   Testing LLM connections and fetching model lists [web/components/settings.py:145-153]().
*   Configuring ComfyUI/RunningHub endpoints [web/components/settings.py:32-32]().

**Sources:** [web/components/settings.py:24-155](), [pixelle_video/config/manager.py:109-128]()

---

# Page: LLM Service

# LLM Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pixelle_video/config/__init__.py](pixelle_video/config/__init__.py)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/llm_presets.py](pixelle_video/llm_presets.py)
- [pixelle_video/services/llm_service.py](pixelle_video/services/llm_service.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/settings.py](web/components/settings.py)

</details>



The `LLMService` is the central text-intelligence engine of Pixelle-Video. It provides a unified interface for interacting with various Large Language Models (LLMs) via the OpenAI-compatible SDK protocol. It is responsible for script generation, visual planning, and structured data extraction throughout the video generation pipeline.

## Architecture and Core Pattern

The `LLMService` is designed around an **AsyncOpenAI client-per-call** pattern [pixelle_video/services/llm_service.py:162-163](). Instead of maintaining a persistent client, a new `AsyncOpenAI` instance is created for every invocation [pixelle_video/services/llm_service.py:83-116](). This architecture ensures that parameter overrides (such as a temporary `api_key` or `base_url`) and configuration hot-reloads are applied immediately without requiring a service restart.

### Data Flow and Hot Reload
The service integrates with the `ConfigManager` singleton [pixelle_video/config/manager.py:25-30]() to fetch settings dynamically [pixelle_video/services/llm_service.py:69-81](). When a user updates LLM settings in the Web UI [web/components/settings.py:101-116](), the `ConfigManager` updates the underlying `config.yaml` [pixelle_video/config/manager.py:76-79](), and the next `LLMService` call automatically reflects these changes.

### LLM Call Flow Diagram
This diagram illustrates how a call to the `LLMService` retrieves configuration and dispatches the request to an external provider.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt / Script Request"]
    end

    subgraph "Code Entity Space: LLMService"
        B["LLMService.__call__"]
        C["_get_config_value()"]
        D["_create_client()"]
        E["AsyncOpenAI Client"]
        F["_call_with_structured_output()"]
        G["Standard Completion"]
    end

    subgraph "Infrastructure"
        H["ConfigManager (Singleton)"]
        I["OpenAI Compatible API"]
    end

    A --> B
    B --> C
    C -- "Fetch current settings" --> H
    B --> D
    D -- "Instantiate with API Key/Base URL" --> E
    B -- "response_type provided?" --> F
    B -- "no response_type" --> G
    F & G -- "HTTP Request" --> I
```
**Sources:** [pixelle_video/services/llm_service.py:31-161](), [pixelle_video/config/manager.py:25-31](), [pixelle_video/services/llm_service.py:162-198]()

---

## Structured Output and Parsing

A key feature of `LLMService` is its ability to return validated Pydantic models instead of raw strings [pixelle_video/services/llm_service.py:126-140](). This is achieved through `_call_with_structured_output` [pixelle_video/services/llm_service.py:177-185]().

### Three-Strategy JSON Parsing
To ensure robustness against different LLM capabilities, the service employs three distinct strategies to extract structured data:

1.  **Native SDK Parsing**: It first attempts to use the OpenAI SDK's native `beta.chat.completions.parse` method [pixelle_video/services/llm_service.py:228-236]().
2.  **Schema Injection**: If native parsing fails or is unsupported, it injects the Pydantic schema into the prompt and uses a standard completion call [pixelle_video/services/llm_service.py:246-258]().
3.  **Regex Extraction**: As a fallback for models that wrap JSON in Markdown blocks (e.g., ` ```json `), it uses regex to locate and extract the JSON string before parsing it into the Pydantic model [pixelle_video/services/llm_service.py:302-315]().

### Parsing Strategy Diagram
```mermaid
flowchart TD
    Start["LLMService.__call__(response_type=BaseModel)"] --> Strategy1["Try OpenAI SDK Native Parse"]
    Strategy1 -- "Success" --> Return[Return Pydantic Instance]
    Strategy1 -- "Fail/Unsupported" --> Strategy2["Inject Schema into Prompt"]
    Strategy2 --> Call["Standard completion.create()"]
    Call --> Strategy3["Regex Extraction (handle Markdown)"]
    Strategy3 --> Validation["Pydantic model_validate_json()"]
    Validation -- "Success" --> Return
    Validation -- "Fail" --> Error["Raise Exception / Log Error"]
```
**Sources:** [pixelle_video/services/llm_service.py:214-318]()

---

## Model Discovery and Connectivity

The service includes utilities for discovering available models and testing connections, which are heavily used in the **Settings** page of the Web UI.

*   **`fetch_available_models`**: Queries the `/v1/models` endpoint of the configured provider [pixelle_video/utils/llm_util.py:54-93](). It automatically normalizes base URLs (e.g., stripping `/chat/completions` if accidentally pasted by the user) [pixelle_video/utils/llm_util.py:39-51]().
*   **`test_llm_connection`**: A wrapper that validates the API key and connectivity, returning detailed error messages for common HTTP failures like 401 (Unauthorized) or 404 (Not Found) [pixelle_video/utils/llm_util.py:96-130]().

**Sources:** [pixelle_video/utils/llm_util.py:1-131]()

---

## Supported Presets

Pixelle-Video comes pre-configured with several popular LLM providers via `llm_presets.py` [pixelle_video/llm_presets.py:22-60](). These presets simplify the setup process in the UI [web/components/settings.py:73-91]().

| Preset Name | Provider | Default Model | Base URL |
| :--- | :--- | :--- | :--- |
| **Qwen** | Alibaba DashScope | `qwen-max` | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| **GPT-4o** | OpenAI | `gpt-4o` | `https://api.openai.com/v1` |
| **Claude** | Anthropic | `claude-sonnet-4-5` | `https://api.anthropic.com/v1/` |
| **DeepSeek** | DeepSeek | `deepseek-chat` | `https://api.deepseek.com` |
| **Ollama** | Local (Self-hosted) | `llama3.2` | `http://localhost:11434/v1` |
| **Moonshot** | Moonshot AI (Kimi) | `moonshot-v1-8k` | `https://api.moonshot.cn/v1` |

**Sources:** [pixelle_video/llm_presets.py:22-60](), [web/components/settings.py:41-70]()

---

# Page: TTS Service

# TTS Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [NOTICE](NOTICE)
- [api/dependencies.py](api/dependencies.py)
- [packaging/windows/config/build_config.yaml](packaging/windows/config/build_config.yaml)
- [pixelle_video/pipelines/base.py](pixelle_video/pipelines/base.py)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)
- [pixelle_video/tts_voices.py](pixelle_video/tts_voices.py)
- [pixelle_video/utils/content_generators.py](pixelle_video/utils/content_generators.py)
- [pixelle_video/utils/tts_util.py](pixelle_video/utils/tts_util.py)
- [templates/1080x1920/static_default.html](templates/1080x1920/static_default.html)
- [web/components/content_input.py](web/components/content_input.py)

</details>



The `TTSService` is a hybrid architectural component responsible for converting text narrations into high-quality audio segments. It supports two primary execution paths: a high-performance **Local Edge TTS** mode for standard narrations and a flexible **ComfyUI Workflow** mode for advanced features like voice cloning, custom character voices, and specialized audio processing.

## Service Architecture

The `TTSService` inherits from `ComfyBaseService`, allowing it to leverage the unified workflow resolution and execution lifecycle used throughout the Pixelle-Video ecosystem [pixelle_video/services/tts_service.py:30-31](). It acts as a router, dispatching requests to either the local provider or a remote ComfyUI instance based on the provided configuration or runtime overrides [pixelle_video/services/tts_service.py:114-125]().

### TTS Service Class Relationships
The following diagram illustrates how `TTSService` relates to the core system and its underlying utility providers.

"TTS Service Class Hierarchy"
```mermaid
classDiagram
    class ComfyBaseService {
        +config: dict
        +service_name: str
        +_resolve_workflow(workflow)
    }
    class TTSService {
        +WORKFLOW_PREFIX: str = "tts_"
        +__call__(text, workflow, voice, speed)
        -_call_local_tts(text, voice, speed)
        -_call_comfyui_workflow(workflow_info, text)
    }
    class PixelleVideoCore {
        +tts: TTSService
        +initialize()
    }
    
    ComfyBaseService <|-- TTSService
    PixelleVideoCore o-- TTSService : "exposes as .tts"
    TTSService ..> edge_tts : "calls for local mode"
    TTSService ..> ComfyKit : "calls for workflow mode"
```
Sources: [pixelle_video/services/tts_service.py:30-62](), [pixelle_video/service.py:100-110](), [pixelle_video/pipelines/base.py:65]()

## Local Edge TTS Mode

Local mode utilizes the `edge-tts` library to provide a fast, cost-effective solution without requiring external GPU resources or API keys [pixelle_video/utils/tts_util.py:75-79](). 

### Key Features:
- **Rate Conversion**: Speed multipliers (e.g., 1.2x) are converted to Edge TTS rate strings (e.g., `+20%`) using `speed_to_rate()` [pixelle_video/tts_voices.py:225-242]().
- **Reliability**: Implements a retry mechanism with exponential backoff and jitter to handle 401 errors or temporary network instability [pixelle_video/utils/tts_util.py:130-140]().
- **Concurrency Control**: Uses a global semaphore to limit concurrent requests to the Edge TTS servers, preventing rate-limiting blocks [pixelle_video/utils/tts_util.py:42-62]().

### Data Flow: Local Mode
"Local TTS Execution Flow"
```mermaid
sequenceDiagram
    participant P as Pipeline
    participant S as TTSService
    participant U as tts_util.py
    participant E as Microsoft Edge API

    P->>S: __call__(text, mode="local")
    S->>S: _call_local_tts()
    S->>U: edge_tts(text, voice, rate)
    U->>U: _get_request_semaphore()
    U->>E: WebSocket stream()
    E-->>U: audio_chunks
    U-->>S: audio_bytes
    S->>S: save to output/uuid.mp3
    S-->>P: file_path
```
Sources: [pixelle_video/services/tts_service.py:141-192](), [pixelle_video/utils/tts_util.py:121-168]()

## ComfyUI Workflow Mode

For advanced scenarios, the service resolves workflows prefixed with `tts_` [pixelle_video/services/tts_service.py:50](). This allows users to utilize specific ComfyUI nodes for audio generation.

### Workflow Resolution Lifecycle:
1. **Resolution**: `_resolve_workflow()` searches for the workflow in the `workflows/` directory or on RunningHub [pixelle_video/services/tts_service.py:127]().
2. **Parameter Mapping**: Standard parameters like `text`, `voice`, and `speed` are mapped to the ComfyUI JSON structure.
3. **Execution**: The `ComfyKit` client executes the workflow and returns the resulting audio file [pixelle_video/services/tts_service.py:130-139]().

### Voice Cloning & Ref Audio
Workflows such as `tts_index2` or `tts_spark` support voice cloning. In these modes, the `**params` argument in `__call__` can pass a `ref_audio` path to the ComfyUI node, enabling zero-shot voice replication [pixelle_video/services/tts_service.py:79]().

Sources: [pixelle_video/services/tts_service.py:197-210](), [pixelle_video/services/comfy_base_service.py:25]()

## Voice Catalog

The service maintains a curated catalog of voices in `tts_voices.py`. Each entry includes metadata for localization and gender-based filtering.

### Available Voices (Partial List)
| ID | Locale | Gender | Label Key |
| :--- | :--- | :--- | :--- |
| `zh-CN-XiaoxiaoNeural` | zh-CN | Female | `tts.voice.zh_CN_XiaoxiaoNeural` |
| `zh-CN-YunjianNeural` | zh-CN | Male | `tts.voice.zh_CN_YunjianNeural` |
| `en-US-GuyNeural` | en-US | Male | `tts.voice.en_US_GuyNeural` |
| `ko-KR-SunHiNeural` | ko-KR | Female | `tts.voice.ko-KR-SunHiNeural` |

The function `get_voice_display_name()` is used by the Web UI to provide localized names based on the user's selected language [pixelle_video/tts_voices.py:198-222]().

Sources: [pixelle_video/tts_voices.py:23-195]()

## Implementation Details

### Speed/Rate Conversion
The conversion from a float multiplier to the string format required by Edge TTS is handled by a mathematical transformation:
- `1.0` multiplier becomes `+0%`.
- `1.2` multiplier becomes `+20%`.
- `0.8` multiplier becomes `-20%`.

```python
# Implementation logic in pixelle_video/tts_voices.py
percentage = int((speed - 1.0) * 100)
sign = "+" if percentage >= 0 else ""
return f"{sign}{percentage}%"
```
Sources: [pixelle_video/tts_voices.py:240-242]()

### Integration in Frame Processing
During the `FrameProcessor` lifecycle, the `TTSService` is called for every frame. The duration of the generated audio file is used to determine the temporal length of the video segment for that specific frame [pixelle_video/services/tts_service.py:38]().

Sources: [pixelle_video/pipelines/base.py:48]()

---

# Page: Media Generation Services

# Media Generation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/services/api_media.py](pixelle_video/services/api_media.py)
- [pixelle_video/services/api_services/image_client.py](pixelle_video/services/api_services/image_client.py)
- [pixelle_video/services/api_services/image_dashscope.py](pixelle_video/services/api_services/image_dashscope.py)
- [pixelle_video/services/api_services/image_gpt.py](pixelle_video/services/api_services/image_gpt.py)
- [pixelle_video/services/api_services/image_processor.py](pixelle_video/services/api_services/image_processor.py)
- [pixelle_video/services/api_services/image_seedream.py](pixelle_video/services/api_services/image_seedream.py)
- [pixelle_video/services/api_services/video_client.py](pixelle_video/services/api_services/video_client.py)
- [pixelle_video/services/api_services/video_dashscope.py](pixelle_video/services/api_services/video_dashscope.py)
- [pixelle_video/services/api_services/video_kling.py](pixelle_video/services/api_services/video_kling.py)
- [pixelle_video/services/api_services/video_seedance.py](pixelle_video/services/api_services/video_seedance.py)
- [pixelle_video/services/media.py](pixelle_video/services/media.py)
- [web/components/output_preview.py](web/components/output_preview.py)
- [web/components/style_config.py](web/components/style_config.py)
- [web/pipelines/action_transfer.py](web/pipelines/action_transfer.py)
- [web/pipelines/api_workflows.py](web/pipelines/api_workflows.py)
- [web/pipelines/digital_human.py](web/pipelines/digital_human.py)
- [web/pipelines/i2v.py](web/pipelines/i2v.py)

</details>



Media generation in Pixelle-Video is handled by two complementary service layers: the **MediaService**, which orchestrates workflow-based generation via ComfyUI and RunningHub, and the **APIProviderMediaService**, which provides direct adapters for cloud-based model providers. Together, they enable the generation of static images and dynamic video segments used within the production pipeline.

## MediaService (Workflow-Based)

The `MediaService` class [pixelle_video/services/media.py:29-183]() is a specialized implementation of `ComfyBaseService` designed to execute ComfyUI JSON workflows. It supports both image and video generation by automatically scanning for workflows with `image_` and `video_` prefixes [pixelle_video/services/media.py:92-95]().

### Workflow Discovery and Execution
The service scans the `workflows/` directory [pixelle_video/services/media.py:56]() across multiple sources (e.g., `selfhost`, `runninghub`) [pixelle_video/services/media.py:87](). When a generation request is made via `__call__`, it utilizes `ComfyKit` to dispatch the task to the configured backend.

**Key features include:**
*   **Automatic Resolution:** Determines the media type based on the workflow filename or the `ExecuteResult` from ComfyKit [pixelle_video/services/media.py:17-18]().
*   **Duration Normalization:** For video workflows, it accepts a `duration` parameter (typically derived from TTS audio length) to ensure the generated visual matches the narration [pixelle_video/services/media.py:130]().
*   **Parameter Mapping:** Passes common parameters like `width`, `height`, `steps`, and `seed` directly into the workflow nodes [pixelle_video/services/media.py:128-137]().

**Sources:** [pixelle_video/services/media.py:29-108](), [pixelle_video/services/media.py:118-183]()

---

## APIProviderMediaService (Adapter-Based)

The `APIProviderMediaService` [pixelle_video/services/api_media.py:20-258]() acts as a bridge between the core pipeline and external cloud providers. It avoids the overhead of ComfyUI by calling provider SDKs or REST APIs directly.

### Supported Providers and Models
The service maintains a registry of supported models categorized by provider:

| Provider | Image Models | Video Models |
| :--- | :--- | :--- |
| **DashScope** | `wan2.7-image`, `wan2.6-t2i` | `wan2.7-t2v`, `wan2.7-i2v`, `wan2.7-videoedit` |
| **Kling AI** | - | `kling-v3`, `kling-v2.6` |
| **Volcengine (ARK)** | `doubao-seedream-*` | `doubao-seedance-*` |
| **OpenAI** | `gpt-image-2` | - |

**Sources:** [pixelle_video/services/api_media.py:23-62]()

### Capability Metadata
Unlike generic workflows, API models have strict contracts. The service uses `VIDEO_MODEL_CAPABILITIES` [pixelle_video/services/api_media.py:64]() to define:
*   **Ability Types:** `text_to_video`, `image_to_video`, `action_transfer`, etc [pixelle_video/services/api_media.py:67]().
*   **Constraints:** Min/max duration, supported resolutions, and aspect ratios [pixelle_video/services/api_media.py:71-73]().
*   **Input Modalities:** Which combinations of text, image, and video are accepted [pixelle_video/services/api_media.py:113]().

**Sources:** [pixelle_video/services/api_media.py:64-175]()

---

## Technical Architecture

The following diagram illustrates how the `PixelleVideoCore` hub routes requests to either the workflow-based service or the direct API adapters.

### Media Generation Routing Logic
Title: Media Service Dispatch Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Narration"]
        UserAsset["User Image/Video Asset"]
    end

    subgraph "Code Entity Space"
        Core["PixelleVideoCore [pixelle_video/service.py]"]
        MS["MediaService [pixelle_video/services/media.py]"]
        APMS["APIProviderMediaService [pixelle_video/services/api_media.py]"]
        
        IC["ImageClient [pixelle_video/services/api_services/image_client.py]"]
        VC["VideoClient [pixelle_video/services/api_services/video_client.py]"]
        
        CK["ComfyKit [External Dependency]"]
    end

    UserPrompt --> Core
    Core -- "workflow_key starts with 'api/'" --> APMS
    Core -- "standard workflow_key" --> MS
    
    MS -- "execute_workflow()" --> CK
    CK -- "JSON API" --> ComfyUI["ComfyUI / RunningHub"]
    
    APMS -- "generate_image()" --> IC
    APMS -- "generate_video()" --> VC
    
    IC -- "Route by model name" --> DashScopeImage["DashScopeClient"]
    IC -- "Route by model name" --> GPTImage["ImageGPT"]
    
    VC -- "Route by model name" --> DashScopeVideo["DashscopeVideoClient"]
    VC -- "Route by model name" --> KlingVideo["KlingVideoClient"]
    VC -- "Route by model name" --> SeedanceVideo["SeedanceVideoClient"]
```
**Sources:** [pixelle_video/services/media.py:118-140](), [pixelle_video/services/api_media.py:216-258](), [pixelle_video/services/api_services/image_client.py:19-115](), [pixelle_video/services/api_services/video_client.py:25-140]()

---

## Direct API Implementation Details

### Video Generation Clients
The `VideoClient` [pixelle_video/services/api_services/video_client.py:25]() manages the lifecycle of cloud video generation tasks, which are typically asynchronous (Submit -> Poll -> Download).

1.  **Submission:** The client sends the prompt and assets (e.g., `image_path` for I2V) to the provider [pixelle_video/services/api_services/video_seedance.py:80-142]().
2.  **Polling:** It enters a loop, checking the task status (e.g., `succeeded`, `failed`) at regular intervals [pixelle_video/services/api_services/video_seedance.py:144-167]().
3.  **Prompt Neutralization:** If a provider returns a content inspection failure (NSFW/Safety), the adapter handles the error and may attempt to neutralize the prompt for retries.
4.  **Network Resilience:** `DashscopeVideoClient` implements `_with_network_retry` to handle transient `ConnectionError` or `Timeout` issues during large asset uploads [pixelle_video/services/api_services/video_dashscope.py:80-109]().

### Image Generation Clients
The `ImageClient` [pixelle_video/services/api_services/image_client.py:19]() provides a unified `generate_image` method. It performs resolution mapping based on the `video_ratio` (e.g., "16:9" at "1080P" becomes "1920*1080") before calling specific provider backends [pixelle_video/services/api_services/image_client.py:117-151]().

**Sources:** [pixelle_video/services/api_services/video_client.py:95-121](), [pixelle_video/services/api_services/video_seedance.py:47-78](), [pixelle_video/services/api_services/video_dashscope.py:127-175](), [pixelle_video/services/api_services/image_client.py:93-172]()

---

## Streamlit UI Integration

Pipeline UIs (like `DigitalHumanPipelineUI` or `ImageToVideoPipelineUI`) use helper functions to present available models to the user.

### Workflow Selection Logic
Title: UI Workflow Resolution
```mermaid
graph LR
    subgraph "UI Components"
        Radio["Source Radio [api_workflows.py]"]
        Select["Model Selectbox [api_workflows.py]"]
    end

    subgraph "Resolution Logic"
        LMW["list_local_media_workflows()"]
        AMW["list_api_media_workflows()"]
    end

    subgraph "Backend Services"
        Media["MediaService"]
        APIMedia["APIProviderMediaService"]
    end

    Radio -- "Source: 'api'" --> AMW
    Radio -- "Source: 'runninghub/selfhost'" --> LMW
    
    AMW -- "fetch" --> APIMedia
    LMW -- "fetch" --> Media
    
    AMW --> Select
    LMW --> Select
```

The UI utilizes `render_api_video_controls` [web/pipelines/api_workflows.py:163]() to dynamically display parameters like `duration` and `video_ratio` only when an API model is selected, ensuring the user interface remains consistent with the model's verified capabilities [web/pipelines/api_workflows.py:171-183]().

**Sources:** [web/pipelines/api_workflows.py:58-122](), [web/pipelines/api_workflows.py:125-160](), [web/pipelines/api_workflows.py:163-187]()

---

# Page: ComfyUI Workflow System

# ComfyUI Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/config-schema.md](docs/en/reference/config-schema.md)
- [docs/en/user-guide/workflows.md](docs/en/user-guide/workflows.md)
- [docs/zh/reference/config-schema.md](docs/zh/reference/config-schema.md)
- [docs/zh/user-guide/workflows.md](docs/zh/user-guide/workflows.md)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/video.py](pixelle_video/services/video.py)

</details>



The ComfyUI Workflow System is the generative engine of Pixelle-Video. It allows the platform to remain model-agnostic by using JSON-based workflow definitions to drive Text-to-Speech (TTS), image generation, and video synthesis. By decoupling the execution logic from the application code, users can swap models or generation techniques simply by updating a JSON file.

### Workflow Architecture Overview

The system operates by resolving abstract generation requests into specific ComfyUI API JSON payloads. These payloads are then executed via `ComfyKit` on either a local ComfyUI instance or the RunningHub cloud platform.

#### Workflow Resolution Logic
The `ComfyBaseService` class provides the foundational logic for discovering and parsing these workflows from the filesystem.

```mermaid
graph TD
    subgraph "Filesystem (workflows/)"
        SH["selfhost/"] --> SH_JSON["image_flux.json"]
        RH["runninghub/"] --> RH_JSON["video_wan2.1.json"]
    end

    subgraph "Code Entity Space"
        CBS["ComfyBaseService"]
        CK["ComfyKit"]
        CV["ComfyBaseService._scan_workflows()"]
    end

    SH_JSON & RH_JSON --> CV
    CV --> CBS
    CBS -- "Execute JSON" --> CK
    CK -- "API Call" --> Target["Local ComfyUI / RunningHub"]
```
**Sources:** [pixelle_video/services/comfy_base_service.py:32-46](), [pixelle_video/services/comfy_base_service.py:70-131]()

---

### Directory Structure and Discovery

Workflows are stored in the `workflows/` directory, categorized by their execution source. The `ComfyBaseService` scans these directories to populate the available options in the Web UI and API.

| Directory | Source Type | Description |
| :--- | :--- | :--- |
| `workflows/selfhost/` | `selfhost` | Workflows designed to run on a local ComfyUI instance (configured via `comfyui_url`). |
| `workflows/runninghub/` | `runninghub` | Workflows designed for the RunningHub cloud platform (requires `runninghub_api_key`). |

#### Naming Conventions
The system uses prefixes to categorize workflows during discovery:
- `image_*`: Handled by `ImageService` for background generation.
- `video_*`: Handled by `VideoService` for dynamic asset generation.
- `tts_*`: Handled by `TTSService` for narration synthesis.
- `analyse_*`: Used for VLM-based asset analysis.

**Sources:** [pixelle_video/services/comfy_base_service.py:44-46](), [pixelle_video/services/comfy_base_service.py:109-121](), [docs/en/user-guide/workflows.md:15-37]()

---

### Workflow Sources: Selfhost vs. RunningHub

Pixelle-Video supports a hybrid execution model, allowing users to mix local and cloud-based generation.

#### 1. Selfhost (Local)
Selfhost workflows are standard ComfyUI API JSON files. When executed, `ComfyKit` sends the prompt to the local `comfyui_url` specified in `config.yaml`.
- **Requirement:** A running ComfyUI instance with necessary custom nodes installed.
- **Config:** `comfyui.comfyui_url` [docs/en/reference/config-schema.md:51]().

#### 2. RunningHub (Cloud)
RunningHub workflows often act as "wrappers." The JSON file in the `workflows/runninghub/` directory contains a `workflow_id` that points to a hosted workflow on the RunningHub platform.
- **Requirement:** `runninghub_api_key` in `config.yaml`.
- **Feature:** Supports `runninghub_instance_type: "plus"` for 48GB VRAM tasks.
- **Sources:** [pixelle_video/services/comfy_base_service.py:164-170](), [docs/en/reference/config-schema.md:54-61]()

---

### Integration in Services

The `ComfyBaseService` is inherited by specific AI services to provide specialized functionality.

#### Service Mapping to Workflows
| Service Class | Workflow Prefix | Default Configuration Key |
| :--- | :--- | :--- |
| `TTSService` | `tts_` | `comfyui.tts.default_workflow` |
| `ImageService` | `image_` | `comfyui.image.default_workflow` |
| `MediaService` | `video_` | `comfyui.video.default_workflow` |

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User selects 'video_wan2.1.json'"]
    end

    subgraph "Code Entity Space"
        Config["config.yaml"]
        CBS["ComfyBaseService._get_default_workflow()"]
        CK["ComfyKit.run_workflow()"]
    end

    User --> Config
    Config --> CBS
    CBS --> CK
```
**Sources:** [pixelle_video/services/comfy_base_service.py:172-185](), [docs/en/reference/config-schema.md:22-32]()

---

### Detailed Workflow Documentation

For specific implementation details and customization guides, refer to the following child pages:

*   **[Workflow Types & Catalog](#6.1)**
    A comprehensive reference of all built-in workflows, including parameters for FLUX (images), WAN 2.1 (video), and Edge/Index TTS.
*   **[Custom Workflow Development](#6.2)**
    A technical guide on exporting workflows from ComfyUI, mapping internal variables (like `{{prompt}}` and `{{audio}}`), and registering them within the `workflows/` directory for auto-discovery.

---

# Page: Workflow Types & Catalog

# Workflow Types & Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/services/video_analysis.py](pixelle_video/services/video_analysis.py)
- [templates/1080x1920/asset_default.html](templates/1080x1920/asset_default.html)
- [workflows/runninghub/image_Z-image.json](workflows/runninghub/image_Z-image.json)
- [workflows/runninghub/image_flux.json](workflows/runninghub/image_flux.json)
- [workflows/runninghub/tts_spark.json](workflows/runninghub/tts_spark.json)
- [workflows/runninghub/video_understanding.json](workflows/runninghub/video_understanding.json)
- [workflows/runninghub/video_wan2.2.json](workflows/runninghub/video_wan2.2.json)
- [workflows/selfhost/analyse_image.json](workflows/selfhost/analyse_image.json)
- [workflows/selfhost/analyse_video.json](workflows/selfhost/analyse_video.json)
- [workflows/selfhost/image_flux.json](workflows/selfhost/image_flux.json)
- [workflows/selfhost/tts_edge.json](workflows/selfhost/tts_edge.json)
- [workflows/selfhost/tts_index2.json](workflows/selfhost/tts_index2.json)

</details>



This page provides a technical reference for the built-in ComfyUI workflows that power the Pixelle-Video media generation engine. Workflows are categorized by their functional role (TTS, Image, Video, Analysis) and source (Self-hosted vs. RunningHub).

## Overview

Workflows in Pixelle-Video are JSON-based execution graphs. They are resolved by the `ComfyBaseService` and executed via `ComfyKit` [pixelle_video/services/video_analysis.py:134-137](). The system distinguishes between two sources:
- **Self-hosted**: Standard ComfyUI API JSON files stored in `workflows/selfhost/`.
- **RunningHub**: Lightweight JSON pointers containing a `workflow_id` for cloud execution, stored in `workflows/runninghub/`.

### Workflow Resolution Logic
The system uses a naming convention `{source}/{workflow_prefix}.json` to locate the correct file [pixelle_video/services/video_analysis.py:35-37]().

**Workflow Mapping to Code Space**
The following diagram illustrates how the high-level service calls translate into specific workflow file executions.

**Diagram: Service to Workflow Dispatch**
```mermaid
graph TD
    subgraph "Service Layer"
        V_ANALYSIS["VideoAnalysisService"]
        TTS_SERV["TTSService"]
        MEDIA_SERV["MediaService"]
    end

    subgraph "Workflow Registry"
        WH_ANALYSE["analyse_video.json"]
        SH_FLUX["image_flux.json"]
        SH_EDGE["tts_edge.json"]
    end

    subgraph "Execution Engine"
        CK["ComfyKit.execute()"]
        RH["RunningHub Cloud API"]
        L_COMFY["Local ComfyUI API"]
    end

    V_ANALYSIS -- "resolve_workflow_path('analyse_video', source)" --> WH_ANALYSE
    MEDIA_SERV -- "resolve_workflow_path('image_flux', 'selfhost')" --> SH_FLUX
    TTS_SERV -- "resolve_workflow_path('tts_edge', 'selfhost')" --> SH_EDGE

    WH_ANALYSE -- "workflow_id" --> RH
    SH_FLUX -- "JSON graph" --> L_COMFY
    SH_EDGE -- "JSON graph" --> L_COMFY
    
    RH --> CK
    L_COMFY --> CK
```
Sources: [pixelle_video/services/video_analysis.py:53-54](), [pixelle_video/services/video_analysis.py:108-119](), [workflows/runninghub/video_understanding.json:1-4]()

---

## 1. TTS Workflows
These workflows handle Text-to-Speech synthesis. They are unique because they often require specific audio nodes to handle output sampling and file saving.

| Workflow Name | Source | Key Node Types | Description |
|:---|:---|:---|:---|
| `tts_edge` | Self-hosted | `EdgeTTS`, `SaveAudioMP3` | High-speed synthesis using Microsoft Edge TTS [workflows/selfhost/tts_edge.json:18-42](). |
| `tts_index2` | Self-hosted | `IndexTTS2BaseNode`, `VHS_LoadAudioUpload` | High-quality synthesis with reference audio (voice cloning) [workflows/selfhost/tts_index2.json:33-59](). |
| `tts_spark` | RunningHub | N/A (Cloud ID) | iFlytek Spark-based TTS synthesis [workflows/runninghub/tts_spark.json:3](). |

**Implementation Detail: `tts_edge`**
The `tts_edge.json` workflow maps inputs via `PrimitiveStringMultiline` and `easy float` nodes to the `EdgeTTS` node [workflows/selfhost/tts_edge.json:23-77]().

Sources: [workflows/selfhost/tts_edge.json](), [workflows/selfhost/tts_index2.json](), [workflows/runninghub/tts_spark.json]()

---

## 2. Image Generation Workflows
Image workflows generate the visual base for video frames. They are typically called during the `MediaService` execution phase.

### Flux Family
- **`image_flux` (Self-hosted)**: Uses `DualCLIPLoader` and `UNETLoader` to load `flux1-dev.safetensors`. It features a `FluxGuidance` node for precision control [workflows/selfhost/image_flux.json:68-167]().
- **`image_flux` (RunningHub)**: Cloud-optimized version of the Flux.1 model [workflows/runninghub/image_flux.json:3]().
- **`image_flux2`**: Advanced variant of the Flux pipeline.

### Other Architectures
- **`image_sdxl`**: Stable Diffusion XL implementation.
- **`image_sd3.5`**: Stable Diffusion 3.5 implementation.
- **`image_qwen`**: Visual generation via Qwen-VL models.
- **`image_Z-image`**: Specialized high-fidelity generation [workflows/runninghub/image_Z-image.json:3]().

**Diagram: Flux Self-hosted Data Flow**
```mermaid
graph LR
    P["$prompt.value"] --> CLIP["DualCLIPLoader"]
    CLIP --> FG["FluxGuidance"]
    FG --> K["KSampler"]
    
    W["$width.value"] --> EL["EmptyLatentImage"]
    H["$height.value"] --> EL
    EL --> K
    
    K --> VAE["VAEDecode"]
    VAE --> S["Save Image"]
```
Sources: [workflows/selfhost/image_flux.json:102-177]()

---

## 3. Video Generation Workflows
These workflows generate motion segments from text or image inputs.

- **`video_wan2.2`**: Implementation of the Wan 2.2 model for high-motion video generation [workflows/runninghub/video_wan2.2.json:3]().
- **`video_Z_image_wan2.2`**: Image-to-Video (I2V) variant using Wan 2.2, allowing animation of static assets.

Sources: [workflows/runninghub/video_wan2.2.json]()

---

## 4. Analysis & Understanding Workflows
Used by the `VideoAnalysisService` and `APIAssetAnalysisService` to describe uploaded media for script generation.

### Image Analysis (`analyse_image`)
Uses the `AILab_QwenVL` node with the `Qwen3-VL-8B-Instruct` model. It resizes input images to a maximum of 1080x1080 before processing [workflows/selfhost/analyse_image.json:26-60]().

### Video Analysis (`analyse_video`)
Utilizes `VHS_LoadVideo` to sample frames (every nth frame) and passes them to `AILab_QwenVL` with a `📹 Video Summary` preset [workflows/selfhost/analyse_video.json:13-48]().

### Video Understanding
- **`video_understanding`**: A specialized RunningHub workflow for deep semantic analysis of video content [workflows/runninghub/video_understanding.json:3]().

Sources: [workflows/selfhost/analyse_image.json](), [workflows/selfhost/analyse_video.json](), [pixelle_video/services/video_analysis.py:53-54]()

---

## 5. Specialized Workflows

### Digital Human (`digital_*`)
Workflows designed for talking-head synthesis. They integrate lip-syncing nodes with character generation.

### Action Transfer (`af_*`)
Used in the `ActionTransferPipelineUI`. These workflows extract motion from a source video and apply it to a target image (e.g., making a static character perform a dance).

### Image-to-Video (`i2v_*`)
Dedicated I2V workflows that prioritize temporal consistency from a starting frame.

---

## Parameter Mapping Convention
To allow the Python services to inject values into these JSON workflows, Pixelle-Video uses a title-based mapping convention in the `_meta` field of nodes:

| Code Parameter | Workflow Meta Title | Example Node Type |
|:---|:---|:---|
| `prompt` | `$prompt.value!` | `PrimitiveStringMultiline` [workflows/selfhost/image_flux.json:143]() |
| `width` | `$width.value` | `easy int` [workflows/selfhost/image_flux.json:108]() |
| `text` | `$text.value!` | `PrimitiveStringMultiline` [workflows/selfhost/tts_edge.json:29]() |
| `video` | `$video.video` | `VHS_LoadVideo` [workflows/selfhost/analyse_video.json:15]() |
| `image` | `$image.image` | `LoadImage` [workflows/selfhost/analyse_image.json:8]() |

Sources: [workflows/selfhost/image_flux.json](), [workflows/selfhost/tts_edge.json](), [workflows/selfhost/analyse_video.json]()

---

# Page: Custom Workflow Development

# Custom Workflow Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/config-schema.md](docs/en/reference/config-schema.md)
- [docs/en/user-guide/workflows.md](docs/en/user-guide/workflows.md)
- [docs/zh/reference/config-schema.md](docs/zh/reference/config-schema.md)
- [docs/zh/user-guide/workflows.md](docs/zh/user-guide/workflows.md)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/video.py](pixelle_video/services/video.py)
- [workflows/selfhost/image_nano_banana.json](workflows/selfhost/image_nano_banana.json)

</details>



This page provides technical details for developing, integrating, and validating custom ComfyUI workflows within the Pixelle-Video ecosystem. The system uses a flexible JSON-based workflow architecture that allows developers to extend image, video, and TTS capabilities by placing exported ComfyUI API JSONs into specific directory structures.

## Workflow Architecture & Discovery

Pixelle-Video employs a decentralized workflow discovery mechanism managed by the `ComfyBaseService` class. Workflows are treated as resources that can reside in two primary locations: the application root `workflows/` directory or the user data `data/workflows/` directory [pixelle_video/services/comfy_base_service.py:101-103]().

### Directory Structure and Sources
Workflows are categorized by their "source," which determines how they are executed (locally via `comfyui_url` or remotely via `runninghub_api_key`).

| Source | Local Path | Execution Target |
| :--- | :--- | :--- |
| `selfhost` | `workflows/selfhost/*.json` | Local ComfyUI Instance [docs/en/reference/config-schema.md:51-52]() |
| `runninghub` | `workflows/runninghub/*.json` | RunningHub Cloud API [docs/en/reference/config-schema.md:54-58]() |

### Auto-Discovery Logic
The `ComfyBaseService._scan_workflows` method performs a recursive scan of these directories [pixelle_video/services/comfy_base_service.py:70-131](). It filters files based on a `WORKFLOW_PREFIX` defined by the inheriting service (e.g., `image_`, `video_`, `tts_`) [pixelle_video/services/comfy_base_service.py:39-41]().

**Workflow Discovery Flow**
Title: Workflow Discovery and Registration
```mermaid
graph TD
    subgraph Filesystem ["Filesystem (workflows/ & data/workflows/)"]
        SH["selfhost/"]
        RH["runninghub/"]
    end

    subgraph ServiceRegistry ["ComfyBaseService (Registry)"]
        CBS["_scan_workflows()"]
        CACHE["_workflows_cache"]
    end

    SH -->|list_resource_files| CBS
    RH -->|list_resource_files| CBS
    CBS -->|Filter by WORKFLOW_PREFIX| CACHE
    
    subgraph UI ["Web UI / API"]
        Dropdown["Workflow Selection"]
    end
    
    CACHE -->|WorkflowInfo| Dropdown
```
Sources: [pixelle_video/services/comfy_base_service.py:70-131](), [pixelle_video/services/comfy_base_service.py:133-170]()

---

## Designing Custom Workflows

To create a custom workflow compatible with Pixelle-Video, follow these technical requirements:

### 1. ComfyUI Design and Export
1.  **API Format**: You must export the workflow as **API Format JSON**. Standard ComfyUI save files (which include UI metadata) are not compatible with the `comfykit` execution engine.
2.  **Node Identification**: Use unique titles for nodes that require dynamic input injection. Pixelle-Video uses `$variable` syntax in node titles to identify injection points.

### 2. Parameter Mapping (The DSL)
Pixelle-Video maps internal pipeline variables to ComfyUI nodes using a specific naming convention in the node's `_meta` title [workflows/selfhost/image_nano_banana.json:21-23]().

| Variable | Node Title Convention | Purpose |
| :--- | :--- | :--- |
| `prompt` | `$prompt.value!` | Injects the generated LLM prompt into a String node [workflows/selfhost/image_nano_banana.json:22]() |
| `seed` | `$seed` | Injects the generation seed for reproducibility |
| `negative_prompt` | `$negative_prompt` | Injects negative constraints |
| `width` / `height` | `$width`, `$height` | Maps to resolution settings in Latent nodes |

### 3. Workflow File Content
A valid `selfhost` workflow is a direct ComfyUI API JSON. A `runninghub` workflow is typically a wrapper containing a `workflow_id` and optional parameter overrides [pixelle_video/services/comfy_base_service.py:164-169]().

**Example: Custom Image Workflow (`workflows/selfhost/image_custom.json`)**
```json
{
  "3": {
    "inputs": { "value": "" },
    "class_type": "PrimitiveStringMultiline",
    "_meta": { "title": "$prompt.value!" }
  },
  "10": {
    "inputs": { "images": ["20", 0] },
    "class_type": "SaveImage",
    "_meta": { "title": "Save Image" }
  }
}
```
Sources: [workflows/selfhost/image_nano_banana.json:1-38](), [pixelle_video/services/comfy_base_service.py:133-170]()

---

## Integration and Deployment

### Naming Conventions
To ensure your workflow is discovered by the correct service, use the following filename prefixes:
*   **Image**: `image_*.json`
*   **Video**: `video_*.json`
*   **TTS**: `tts_*.json`
*   **Analysis**: `analyse_*.json`

### Validation Requirements
Before deploying a workflow to production, verify:
1.  **Output Node**: The workflow must contain a `SaveImage` or `SaveVideo` node. The system tracks the output of these nodes to retrieve the generated media.
2.  **Resource Paths**: For `selfhost` workflows, ensure all models (Checkpoints, LoRAs, VAEs) referenced in the JSON are present in the local ComfyUI `models/` directory.
3.  **RunningHub ID**: For `runninghub` workflows, the JSON must contain a valid `workflow_id` string that matches a published workflow on the RunningHub platform [pixelle_video/services/comfy_base_service.py:167-168]().

### Execution Data Flow
When a pipeline triggers media generation, the `PixelleVideoCore` service hub dispatches the request to the appropriate service, which uses `ComfyKit` to execute the workflow.

Title: Workflow Execution Data Flow
```mermaid
sequenceDiagram
    participant P as LinearVideoPipeline
    participant S as MediaService (ComfyBaseService)
    participant CK as ComfyKit
    participant CUI as ComfyUI / RunningHub

    P->>S: generate_media(prompt, workflow_key)
    S->>S: _resolve_workflow(workflow_key)
    S->>CK: run_workflow(json_data, inputs)
    CK->>CUI: POST /prompt (API Call)
    CUI-->>CK: Execution Result (Media Path)
    CK-->>S: Resource Handle
    S-->>P: Media File Path
```
Sources: [pixelle_video/services/comfy_base_service.py:172-189](), [pixelle_video/services/video.py:60-97]()

---

## Configuration
After adding a custom workflow, you can set it as the system default in `config.yaml` [docs/en/reference/config-schema.md:22-32]().

```yaml
comfyui:
  image:
    default_workflow: "selfhost/image_custom.json"
  video:
    default_workflow: "runninghub/video_custom.json"
```
Sources: [docs/en/reference/config-schema.md:22-32](), [pixelle_video/services/comfy_base_service.py:172-189]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user-guide/templates.md](docs/en/user-guide/templates.md)
- [docs/zh/user-guide/templates.md](docs/zh/user-guide/templates.md)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [templates/1080x1920/image_excerpt.html](templates/1080x1920/image_excerpt.html)
- [templates/1080x1920/image_health_preservation.html](templates/1080x1920/image_health_preservation.html)
- [templates/1080x1920/image_life_insights_light.html](templates/1080x1920/image_life_insights_light.html)
- [templates/1920x1080/image_book.html](templates/1920x1080/image_book.html)
- [web/app.py](web/app.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)

</details>



The Template System in Pixelle-Video is an HTML-based rendering engine that defines the visual layout, typography, and composition of every video frame. By utilizing standard web technologies (HTML/CSS), the system allows for high-fidelity overlays, complex text styling, and dynamic positioning of AI-generated media.

Templates serve as the "blueprint" for the `HTMLFrameGenerator`, which uses a headless browser to render these layouts into high-resolution images that form the visual basis of the final video segments [web/i18n/locales/en_US.json:86-87]().

### Template Categories

Templates are categorized by their media requirements, indicated by their filename prefix. This prefix informs the generation pipeline whether it needs to invoke AI media services (like ComfyUI) or simply render text [docs/en/user-guide/templates.md:287-302]().

| Prefix | Type | Description | Generation Cost |
| :--- | :--- | :--- | :--- |
| `static_` | **Static Style** | Uses built-in CSS/HTML styles. No AI media generated. | ⚡ Fast / Low |
| `image_` | **Image Gen** | AI generates a background image based on the narration. | 🖼️ Medium |
| `video_` | **Video Gen** | AI generates a background video clip for the segment. | 🎬 High |

**Sources:** [docs/en/user-guide/templates.md:287-302](), [web/i18n/locales/en_US.json:90-95]()

### Resolution & Directory Structure

Templates are organized into subdirectories based on their target resolution. The system automatically detects these directories to determine the final video aspect ratio [pixelle_video/utils/template_util.py:33-52]().

```text
templates/
├── 1080x1920/      # Portrait (Shorts, TikTok, Reels)
│   ├── image_default.html
│   └── static_modern.html
├── 1920x1080/      # Landscape (YouTube, Bilibili)
│   └── image_film.html
└── 1080x1080/      # Square (Instagram, Feed)
    └── image_minimal.html
```

**Sources:** [pixelle_video/utils/template_util.py:91-118](), [docs/en/user-guide/templates.md:304-316]()

### System Data Flow

The following diagram illustrates how the `Template System` bridges the gap between high-level user intent and the low-level rendering code.

**Template Pipeline Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["Topic/Script"] --> B["Narration Split"]
        B --> C["Visual Style Choice"]
    end

    subgraph "Code Entity Space (System Logic)"
        C --> D["template_util.py"]
        D -- "Discovers" --> E["templates/WIDTHxHEIGHT/*.html"]
        
        F["StoryboardFrame"] -- "Context" --> G["HTMLFrameGenerator"]
        E -- "HTML Template" --> G
        
        G -- "Playwright Render" --> H["Frame Image (PNG)"]
        H --> I["VideoService.concat_videos"]
    end

    style D stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [pixelle_video/utils/template_util.py:121-142](), [web/i18n/locales/en_US.json:86-87]()

### Template DSL and Placeholders

Templates use a Jinja2-inspired syntax for dynamic content. Placeholders defined in the HTML are automatically populated by the generation pipeline using data from the `StoryboardFrame` [docs/en/user-guide/templates.md:329-336]().

*   `{{ text }}`: The current narration text for the frame.
*   `{{ title }}`: The overall video title.
*   `{{ image }}`: The path to the AI-generated image or video asset.
*   `{{ name:type=default }}`: Custom parameters (e.g., `{{ author=Pixelle.AI }}`) [templates/1080x1920/image_excerpt.html:135]().

**Template Metadata**
Templates can also declare required media dimensions using meta tags, ensuring that AI-generated assets perfectly fit the layout:
```html
<meta name="template:media-width" content="1024">
<meta name="template:media-height" content="1024">
```
**Sources:** [templates/1080x1920/image_excerpt.html:6-7](), [docs/en/user-guide/templates.md:339-370]()

### Rendering Architecture

The rendering process maps template entities to the underlying `Playwright` browser instance.

**Rendering Entity Mapping**
```mermaid
graph LR
    subgraph "Template Definition"
        T1["HTML Structure"]
        T2["CSS Styling"]
        T3["DSL Placeholders"]
    end

    subgraph "HTMLFrameGenerator (Rendering Engine)"
        R1["Jinja2.render()"]
        R2["Headless Browser (Chromium)"]
        R3["Screenshot API"]
    end

    T1 --> R1
    T3 --> R1
    R1 -- "Final HTML" --> R2
    T2 -- "Applied Styles" --> R2
    R2 --> R3
    R3 -- "Output" --> IMG["frame_0001.png"]
```
**Sources:** [web/i18n/locales/en_US.json:87](), [pixelle_video/utils/template_util.py:173-188]()

---

### Detailed Documentation

For specific information on templates, please refer to the following child pages:

*   **[Built-in Template Gallery](#7.1)**
    A visual catalog of all included templates for 1080x1920, 1920x1080, and 1080x1080 resolutions, including their style descriptions and use cases.
*   **[Custom Template Development](#7.2)**
    A technical guide for developers on creating new templates, including CSS best practices, using the Template DSL, and configuring font support for Playwright.

---

# Page: Built-in Template Gallery

# Built-in Template Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user-guide/templates.md](docs/en/user-guide/templates.md)
- [docs/images/1080x1920/image_simple_line_drawing.jpg](docs/images/1080x1920/image_simple_line_drawing.jpg)
- [docs/images/1080x1920/image_simple_line_drawing_en.jpg](docs/images/1080x1920/image_simple_line_drawing_en.jpg)
- [docs/images/1920x1080/image_film.jpg](docs/images/1920x1080/image_film.jpg)
- [docs/images/1920x1080/image_film_en.jpg](docs/images/1920x1080/image_film_en.jpg)
- [docs/zh/user-guide/templates.md](docs/zh/user-guide/templates.md)
- [templates/1080x1080/image_minimal_framed.html](templates/1080x1080/image_minimal_framed.html)
- [templates/1080x1920/image_blur_card.html](templates/1080x1920/image_blur_card.html)
- [templates/1080x1920/image_book.html](templates/1080x1920/image_book.html)
- [templates/1080x1920/image_cartoon.html](templates/1080x1920/image_cartoon.html)
- [templates/1080x1920/image_default.html](templates/1080x1920/image_default.html)
- [templates/1080x1920/image_elegant.html](templates/1080x1920/image_elegant.html)
- [templates/1080x1920/image_excerpt.html](templates/1080x1920/image_excerpt.html)
- [templates/1080x1920/image_fashion_vintage.html](templates/1080x1920/image_fashion_vintage.html)
- [templates/1080x1920/image_healing.html](templates/1080x1920/image_healing.html)
- [templates/1080x1920/image_health_preservation.html](templates/1080x1920/image_health_preservation.html)
- [templates/1080x1920/image_life_insights.html](templates/1080x1920/image_life_insights.html)
- [templates/1080x1920/image_life_insights_light.html](templates/1080x1920/image_life_insights_light.html)
- [templates/1080x1920/image_long_text.html](templates/1080x1920/image_long_text.html)
- [templates/1080x1920/image_psychology_card.html](templates/1080x1920/image_psychology_card.html)
- [templates/1080x1920/image_satirical_cartoon.html](templates/1080x1920/image_satirical_cartoon.html)
- [templates/1080x1920/image_simple_line_drawing.html](templates/1080x1920/image_simple_line_drawing.html)
- [templates/1080x1920/video_default.html](templates/1080x1920/video_default.html)
- [templates/1080x1920/video_healing.html](templates/1080x1920/video_healing.html)
- [templates/1920x1080/image_book.html](templates/1920x1080/image_book.html)
- [templates/1920x1080/image_film.html](templates/1920x1080/image_film.html)
- [templates/1920x1080/image_full.html](templates/1920x1080/image_full.html)

</details>



This page provides a comprehensive catalog of the built-in HTML templates provided by Pixelle-Video. These templates define the visual layout, typography, and media positioning for video frames during the generation pipeline.

## Overview and Architecture

Templates in Pixelle-Video are HTML files processed using the Jinja2 engine [docs/zh/user-guide/templates.md:331-331](). They are organized by resolution and type within the `templates/` directory [docs/zh/user-guide/templates.md:304-307]().

### Template Data Flow

The following diagram illustrates how natural language content and AI-generated media are mapped into the code entities that populate the built-in templates.

**Diagram: Data Mapping to Template Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Narration Text"]
        B["Visual Descriptions"]
        C["Video Topic"]
    end

    subgraph "Code Entity Space (PipelineContext)"
        D["StoryboardFrame.text"]
        E["StoryboardFrame.image_path"]
        F["Storyboard.title"]
    end

    subgraph "Template Entity Space (Jinja2)"
        G["{{ text }}"]
        H["{{ image }}"]
        I["{{ title }}"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
```
Sources: [docs/zh/user-guide/templates.md:331-335](), [docs/en/user-guide/templates.md:331-335]()

### Implementation Details

The system distinguishes between three primary template types based on their filename prefix [docs/zh/user-guide/templates.md:285-302]():

| Prefix | Type | Media Requirement | Workflow Interaction |
| :--- | :--- | :--- | :--- |
| `static_` | Static | None (Pure Text/CSS) | No media generation called |
| `image_` | Image | AI Generated Background | Calls ComfyUI Image Workflows |
| `video_` | Video | AI Generated Video | Calls ComfyUI Video Workflows |

Sources: [docs/zh/user-guide/templates.md:287-302](), [docs/en/user-guide/templates.md:289-303]()

---

## Portrait Templates (1080x1920)

Designed for mobile-first platforms such as TikTok, Instagram Reels, and Shorts [docs/zh/user-guide/templates.md:15-17]().

### Static Templates
*   **static_default**: Standard layout for rapid text-based content [docs/zh/user-guide/templates.md:21-27]().
*   **static_excerpt**: Optimized for quotes and literary snippets [docs/zh/user-guide/templates.md:29-35]().

### Image-Based Templates
These templates use the `{{image}}` variable to set a background or central visual [docs/zh/user-guide/templates.md:335-335]().

| Template Name | Visual Style | Best Use Case |
| :--- | :--- | :--- |
| **Default** | Minimalist & Versatile | General purpose content |
| **Blur Card** | Blurred background with floating card | Graphic-heavy displays |
| **Elegant** | Artistic typography, refined spacing | Cultural or intellectual content |
| **Life Insights** | Warm, inspirational aesthetic | Emotional or motivational quotes |
| **Psychology Card** | Educational card layout | Knowledge sharing/Infographics |
| **Satirical Cartoon** | 80s satirical illustration style | Short stories or social commentary |
| **Simple Line Drawing** | Sketch-like, hand-drawn feel | Cognitive growth or "Doodle" videos |
| **Book** | Overlay for book covers/interpretation | Book reviews and reading lists |
| **Long Text** | Large typography, high line-height | Inspirational "Wall of Text" style |

Sources: [docs/zh/user-guide/templates.md:37-180](), [docs/en/user-guide/templates.md:37-180](), [templates/1080x1920/image_book.html:19-27](), [templates/1080x1920/image_long_text.html:66-73]()

### Video-Based Templates
*   **Video_Default**: Standard dynamic background template [docs/zh/user-guide/templates.md:197-203]().
*   **Video_Healing**: Calming, slow-motion background focus [docs/zh/user-guide/templates.md:205-211]().

---

## Landscape Templates (1920x1080)

Optimized for desktop viewing platforms like YouTube and Bilibili [docs/zh/user-guide/templates.md:216-218]().

| Template Name | Key Features | Implementation Detail |
| :--- | :--- | :--- |
| **Ultrawide Minimal** | Clean, wide margins | Minimalist text overlay |
| **Wide Darktech** | High contrast, dark mode | `background: #1a1a1a` |
| **Film** | Cinematic letterboxing | `object-fit: contain` for images |
| **Full** | Edge-to-edge background | High visibility for book list content |

Sources: [docs/zh/user-guide/templates.md:222-261](), [templates/1920x1080/image_film.html:68-72]()

---

## Square Templates (1080x1080)

Optimized for Instagram feed and social media sharing [docs/zh/user-guide/templates.md:265-267]().

*   **Minimal Framed**: Features a distinct border around the AI-generated media to create a "social post" look [docs/zh/user-guide/templates.md:271-277]().

---

## Technical Metadata and Constraints

Built-in templates use `<meta>` tags to communicate required media dimensions to the `FrameProcessor` [templates/1080x1920/image_book.html:5-6]().

**Diagram: Metadata Extraction Flow**
```mermaid
graph LR
    subgraph "Template File"
        M1["meta: media-width"]
        M2["meta: media-height"]
    end

    subgraph "HTMLFrameGenerator"
        P1["Parse Meta Tags"]
        P2["Set Browser Viewport"]
    end

    subgraph "MediaService"
        W1["Request Media (Width/Height)"]
    end

    M1 & M2 --> P1
    P1 --> P2
    P1 --> W1
```
Sources: [templates/1080x1920/image_book.html:5-8](), [templates/1920x1080/image_film.html:6-8]()

### Key Variables
The `HTMLFrameGenerator` injects the following keys into the Jinja2 context:
*   `title`: The overall video title [docs/zh/user-guide/templates.md:333-333]().
*   `text`: The specific narration for the current frame [docs/zh/user-guide/templates.md:334-334]().
*   `image`: The local path or URL to the generated image/video frame [docs/zh/user-guide/templates.md:335-335]().
*   `author`: Defaulting to `@Pixelle.AI` in most built-in templates [templates/1080x1920/image_book.html:116-116]().

Sources: [docs/zh/user-guide/templates.md:329-335](), [templates/1080x1920/image_book.html:108-117]()

---

# Page: Custom Template Development

# Custom Template Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/pipelines/base.py](pixelle_video/pipelines/base.py)
- [pixelle_video/services/frame_html.py](pixelle_video/services/frame_html.py)
- [pixelle_video/utils/content_generators.py](pixelle_video/utils/content_generators.py)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [pixelle_video/utils/tts_util.py](pixelle_video/utils/tts_util.py)
- [templates/1080x1920/static_default.html](templates/1080x1920/static_default.html)
- [web/app.py](web/app.py)
- [web/components/content_input.py](web/components/content_input.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)
- [web/utils/async_helpers.py](web/utils/async_helpers.py)

</details>



This page provides technical details on creating and integrating custom HTML templates into the Pixelle-Video engine. Templates define the visual layout, typography, and media positioning for every frame in the generated video.

## 1. Overview
Pixelle-Video uses a headless browser-based rendering pipeline. Templates are standard HTML/CSS files enhanced with a specific **Template DSL** (Domain Specific Language) for data binding and **Meta Tags** for media configuration [pixelle_video/services/frame_html.py:16-26]().

The rendering is handled by the `HTMLFrameGenerator` class, which uses Playwright to capture high-resolution screenshots of the populated HTML [pixelle_video/services/frame_html.py:41-56]().

### Data Flow: Template to Frame
The following diagram illustrates how the system transforms a raw HTML template into a rendered image frame.

**Diagram: Rendering Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Template Definition"
        A["HTML Template File (.html)"]
        B["DSL Placeholders {{key:type=val}}"]
        C["Meta Dimensions template:media-width"]
    end

    subgraph "Code Entity Space"
        D["HTMLFrameGenerator.__init__"]
        E["HTMLFrameGenerator.parse_template_parameters"]
        F["HTMLFrameGenerator.generate_frame"]
    end

    subgraph "Execution Pipeline"
        G["Playwright (Chromium)"]
        H["Variable Substitution"]
        I["Rendered PNG Frame"]
    end

    A --> D
    B --> E
    C --> D
    D --> F
    E --> F
    F --> H
    H --> G
    G --> I
```
**Sources:** [pixelle_video/services/frame_html.py:41-77](), [pixelle_video/services/frame_html.py:176-200]()

---

## 2. Template Naming & Organization
Templates are stored in the `templates/` directory, organized by resolution subfolders. The system automatically discovers templates based on this structure [pixelle_video/utils/template_util.py:33-52]().

### Resolution Folders
Templates must be placed in folders named `WIDTHxHEIGHT` (e.g., `1080x1920`). The `parse_template_size` function extracts the target video resolution directly from these parent directory names [pixelle_video/utils/template_util.py:55-82]().

### Type Prefix Conventions
The system uses filename prefixes to determine the generation strategy in the UI and pipeline [web/i18n/locales/en_US.json:87-95]():

| Prefix | Type | Description |
| :--- | :--- | :--- |
| `static_` | **Static Style** | Uses built-in assets/CSS. No AI media generation (images/videos) is triggered. |
| `image_` | **Image Gen** | Triggers the AI Image Generation service to fill `{{image}}` placeholders. |
| `video_` | **Video Gen** | Triggers the AI Video Generation service to fill `{{video}}` placeholders. |

**Sources:** [pixelle_video/utils/template_util.py:33-89](), [web/i18n/locales/en_US.json:87-95]()

---

## 3. Template DSL (Placeholders)
The `HTMLFrameGenerator` parses templates for placeholders using the syntax `{{name:type=default}}` [pixelle_video/services/frame_html.py:176-184]().

### Supported Syntax
- `{{param}}`: Simple text substitution.
- `{{param=value}}`: Text type with a default value.
- `{{param:type}}`: Specified type (text, number, color, bool).
- `{{param:type=value}}`: Specified type with a default value.

### Logic Mapping
The `parse_template_parameters` method uses regex to extract these definitions and presents them to the UI or API, allowing users to customize template-specific fields (like `author_name` or `background_color`) [pixelle_video/services/frame_html.py:176-215]().

**Sources:** [pixelle_video/services/frame_html.py:176-220]()

---

## 4. Meta Tag Dimension Declarations
While the resolution folder determines the final video size, the size of the AI-generated media (images/videos) within that frame is controlled by `<meta>` tags inside the HTML `<head>` [pixelle_video/services/frame_html.py:126-136]().

```html
<meta name="template:media-width" content="1024">
<meta name="template:media-height" content="1024">
```

The `_parse_media_size_from_meta` function reads these tags to tell the `MediaService` what dimensions to use for generation [pixelle_video/services/frame_html.py:137-158](). If missing, the system defaults to `1024x1024` [pixelle_video/services/frame_html.py:173-174]().

**Sources:** [pixelle_video/services/frame_html.py:126-175](), [templates/1080x1920/static_default.html:5-6]()

---

## 5. Rendering Pipeline Implementation
The rendering lifecycle is managed by `HTMLFrameGenerator.generate_frame` [pixelle_video/services/frame_html.py:270-285]().

### Step-by-Step Execution
1.  **Substitution**: The engine replaces all DSL placeholders with actual data (narrations, titles, or generated image paths) [pixelle_video/services/frame_html.py:314-325]().
2.  **Headless Launch**: Playwright launches a Chromium instance [pixelle_video/services/frame_html.py:222-240]().
3.  **Content Loading**: The substituted HTML is loaded into the browser context.
4.  **Screenshot**: The browser takes a screenshot at the resolution defined by the template's parent folder [pixelle_video/services/frame_html.py:334-345]().

**Diagram: Entity Association**
This diagram maps the logical rendering steps to specific functions in `pixelle_video/services/frame_html.py`.

```mermaid
graph LR
    subgraph "Natural Language Step"
        L1["1. Parse Tags"]
        L2["2. Setup Browser"]
        L3["3. Populate Data"]
        L4["4. Capture Image"]
    end

    subgraph "Code Entity (HTMLFrameGenerator)"
        C1["parse_template_parameters()"]
        C2["_setup_browser()"]
        C3["generate_frame()"]
        C4["page.screenshot()"]
    end

    L1 --- C1
    L2 --- C2
    L3 --- C3
    L4 --- C4
```
**Sources:** [pixelle_video/services/frame_html.py:176-180](), [pixelle_video/services/frame_html.py:222-225](), [pixelle_video/services/frame_html.py:270-280](), [pixelle_video/services/frame_html.py:334-340]()

---

## 6. System Requirements
To ensure custom templates render correctly, the host system must meet specific font and browser requirements.

### Linux Dependencies
Rendering requires `fontconfig` to manage system fonts. The `_check_linux_dependencies` method verifies this at runtime [pixelle_video/services/frame_html.py:79-105]().
- **Packages**: `fontconfig`, `fonts-liberation`, `fonts-noto-cjk`.
- **Browser**: Playwright requires Chromium (`playwright install --with-deps chromium`) [pixelle_video/services/frame_html.py:25]().

### Windows Environment
On Windows, the system uses the `ProactorEventLoop` within `run_async` to ensure Playwright's subprocesses don't conflict with Streamlit's event loop [web/utils/async_helpers.py:27-35]().

**Sources:** [pixelle_video/services/frame_html.py:18-26](), [pixelle_video/services/frame_html.py:79-112](), [web/utils/async_helpers.py:25-44]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/pipelines/linear.py](pixelle_video/pipelines/linear.py)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [web/__init__.py](web/__init__.py)
- [web/app.py](web/app.py)
- [web/components/__init__.py](web/components/__init__.py)
- [web/components/faq.py](web/components/faq.py)
- [web/components/header.py](web/components/header.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)
- [web/pages/__init__.py](web/pages/__init__.py)
- [web/pipelines/base.py](web/pipelines/base.py)
- [web/pipelines/standard.py](web/pipelines/standard.py)
- [web/state/__init__.py](web/state/__init__.py)
- [web/state/session.py](web/state/session.py)

</details>



The Pixelle-Video Web UI is a multi-page **Streamlit** application designed for both high-level video creation and deep system configuration. It utilizes a modular component architecture, a robust internationalization (i18n) system, and a registry-based pipeline UI system to support diverse video generation workflows.

### Multi-Page Structure
The application entry point is defined in `web/app.py`, which uses `st.navigation` to manage the primary interface areas [web/app.py:40-58]().

| Page | Role | File |
| :--- | :--- | :--- |
| **Home** | Main generation interface for all video pipelines. | [web/pages/1_🎬_Home.py]() |
| **History** | Management of past tasks, video playback, and re-runs. | [web/pages/2_📚_History.py]() |
| **Settings** | (Sidebar/Dialog) LLM, Media API, and ComfyUI configuration. | [web/components/style_config.py]() |

### Core Layout & Registry
The generation interface follows a **Three-Column Layout** pattern implemented in `PipelineUI` subclasses [web/pipelines/standard.py:47-84](). This layout is orchestrated by a **Pipeline UI Registry** that allows the system to switch between different generation modes (e.g., Standard, Digital Human, Asset-Based) dynamically.

#### Pipeline UI Registry System
The `PipelineUI` base class defines the protocol for all generation interfaces [web/pipelines/base.py:21-40](). Concrete implementations register themselves via `register_pipeline_ui` [web/pipelines/base.py:46-49]().

```mermaid
graph TD
    subgraph "UI Registry [web/pipelines/base.py]"
        Registry["_pipeline_uis (Dict)"]
        RegFunc["register_pipeline_ui()"]
    end

    subgraph "Implementations"
        StdUI["StandardPipelineUI [web/pipelines/standard.py]"]
        DHUI["DigitalHumanPipelineUI"]
        AssetUI["AssetBasedPipelineUI"]
    end

    StdUI -- "registers" --> RegFunc
    DHUI -- "registers" --> RegFunc
    AssetUI -- "registers" --> RegFunc
    RegFunc --> Registry
    
    Registry -- "provides UI to" --> Home["Home Page [web/pages/1_🎬_Home.py]"]
```
**Sources:** [web/pipelines/base.py:1-58](), [web/pipelines/standard.py:31-88]()

---

### UI Data Flow & Service Integration
The Web UI interacts with the backend through the `PixelleVideoCore` service hub. This instance is managed within the Streamlit `session_state` and is automatically re-initialized if the underlying configuration (e.g., ComfyUI URL) changes [web/state/session.py:42-88]().

#### Service Lifecycle Diagram
This diagram shows how the Web UI entities connect to the core service classes.

```mermaid
graph LR
    subgraph "Web UI Layer"
        Session["st.session_state['pixelle_video']"]
        App["web/app.py"]
    end

    subgraph "Core Service Layer [pixelle_video/service.py]"
        Core["PixelleVideoCore"]
        LLM["LLMService"]
        Media["MediaService / APIProviderMediaService"]
    end

    App --> Session
    Session -- "Initializes/Caches" --> Core
    Core -- "dispatches to" --> LLM
    Core -- "dispatches to" --> Media
```
**Sources:** [web/state/session.py:42-88](), [pixelle_video/service.py:1-100]()

---

### Internationalization (i18n) System
The UI supports multiple languages through a JSON-based localization system. Locales are stored in `web/i18n/locales/` [web/i18n/locales/zh_CN.json:1-10]().

- **Language Detection:** Automatically detects system language on first run [web/state/session.py:24-30]().
- **Translation Utility:** The `tr()` function is used throughout the UI to fetch localized strings [web/components/header.py:27]().
- **Switching:** A language selector in the header allows hot-swapping locales, which triggers a session refresh [web/components/header.py:32-51]().

**Sources:** [web/i18n/locales/zh_CN.json:1-100](), [web/i18n/locales/en_US.json:1-100](), [web/state/session.py:31-40]()

---

### Major UI Areas

#### 1. Home Page & Generation UI
The primary workspace for creating videos. It provides inputs for topics or fixed scripts, BGM selection, and style configuration.
- **Key Components:** `render_content_input`, `render_style_config`, and `render_output_preview`.
- **For details, see [Home Page & Generation UI](#8.1).**

#### 2. History & Task Management
A dedicated page for auditing past work. It leverages the `PersistenceService` to index and retrieve metadata for every generation task.
- **Key Features:** Video playback, parameter duplication, and task deletion.
- **For details, see [History & Task Management](#8.2).**

#### 3. Settings & Configuration UI
A configuration panel for managing API keys and service connections.
- **Key Features:** Connection testing for ComfyUI/RunningHub and model discovery for API providers (DashScope, Kling, etc.).
- **For details, see [Settings & Configuration UI](#8.3).**

---
**Sources:** [web/app.py:40-62](), [web/pipelines/standard.py:13-88](), [web/state/session.py:42-88](), [web/components/faq.py:105-145]()

---

# Page: Home Page & Generation UI

# Home Page & Generation UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/pipelines/base.py](pixelle_video/pipelines/base.py)
- [pixelle_video/pipelines/linear.py](pixelle_video/pipelines/linear.py)
- [pixelle_video/services/api_media.py](pixelle_video/services/api_media.py)
- [pixelle_video/utils/content_generators.py](pixelle_video/utils/content_generators.py)
- [pixelle_video/utils/tts_util.py](pixelle_video/utils/tts_util.py)
- [templates/1080x1920/static_default.html](templates/1080x1920/static_default.html)
- [web/components/content_input.py](web/components/content_input.py)
- [web/components/digital_tts_config.py](web/components/digital_tts_config.py)
- [web/components/faq.py](web/components/faq.py)
- [web/components/output_preview.py](web/components/output_preview.py)
- [web/components/style_config.py](web/components/style_config.py)
- [web/pipelines/__init__.py](web/pipelines/__init__.py)
- [web/pipelines/api_workflows.py](web/pipelines/api_workflows.py)
- [web/pipelines/base.py](web/pipelines/base.py)
- [web/pipelines/standard.py](web/pipelines/standard.py)
- [workflows/runninghub/digital_combination.json](workflows/runninghub/digital_combination.json)
- [workflows/runninghub/digital_customize.json](workflows/runninghub/digital_customize.json)
- [workflows/runninghub/digital_image.json](workflows/runninghub/digital_image.json)

</details>



The **Home Page** serves as the primary operational hub for Pixelle-Video, providing a multi-column Streamlit interface designed to guide users through the video creation lifecycle. It integrates content generation, style orchestration, and real-time execution feedback into a unified workspace.

## Interface Layout Overview

The UI is structured into three functional columns that map to the data flow of the generation pipeline:

1.  **Left Column (Content Input):** Handles the "What" of the video. Users provide topics for LLM generation or fixed scripts for direct processing [web/components/content_input.py:23-26]().
2.  **Middle Column (Style Config):** Handles the "How" of the video. Users configure TTS voices, visual templates, and media generation workflows (ComfyUI or API-based) [web/components/style_config.py:43-44]().
3.  **Right Column (Output & Progress):** Handles execution and preview. Displays real-time progress events and the final rendered video [web/components/output_preview.py:30-31]().

### UI Component to Code Mapping

| UI Section | Source File | Key Responsibility |
| :--- | :--- | :--- |
| **Content Input** | `web/components/content_input.py` | Topic/Script entry, Batch mode toggle, Scene count slider. |
| **Style Config** | `web/components/style_config.py` | TTS mode (Local/ComfyUI), Workflow selection, API model parameters. |
| **Output Preview** | `web/components/output_preview.py` | `ProgressEvent` handling, video playback, batch progress tracking. |
| **BGM Selection** | `web/components/bgm_config.py` | Background music selection and volume control. |

**Sources:** [web/components/content_input.py:23-26](), [web/components/style_config.py:43-44](), [web/components/output_preview.py:30-31]()

---

## Content Input & Generation Modes

The system supports three primary input workflows managed by `render_content_input` [web/components/content_input.py:23-24]().

### 1. Topic Generation (`generate`)
Users provide a brief topic (e.g., "The history of coffee"). The system utilizes `LLMService` via `generate_narrations_from_topic` to create a structured set of narrations based on the requested number of scenes [pixelle_video/utils/content_generators.py:95-101]().

### 2. Fixed Script (`fixed`)
Users provide a complete script. The UI allows selecting a `split_mode` (`paragraph`, `line`, or `sentence`) [web/components/content_input.py:63-68](). This script is processed by `split_narration_script` to create the storyboard [pixelle_video/utils/content_generators.py:209-212]().

### 3. Batch Mode
A specialized interface for high-throughput creation.
- **Input:** A list of topics separated by newlines [web/components/content_input.py:126-132]().
- **Logic:** Each line is treated as a separate generation task.
- **Constraints:** Limited to 100 topics per batch to ensure stability [web/components/content_input.py:144-145]().

**Sources:** [web/components/content_input.py:23-110](), [pixelle_video/utils/content_generators.py:95-212]()

---

## Style Configuration & Media Workflow

The style section orchestrates the transition from "Natural Language" (prompts) to "Media Assets" (images/videos/audio).

### TTS Orchestration
Users choose between two inference modes [web/components/style_config.py:61-63]():
- **Local Mode:** Uses `edge-tts` for fast, free synthesis. Users select from `EDGE_TTS_VOICES` and adjust speech speed [web/components/style_config.py:81-86]().
- **ComfyUI Mode:** Routes audio generation through specific workflows (e.g., `tts_edge.json`). This supports advanced features like voice cloning via `ref_audio` uploads [web/components/style_config.py:141-177]().

### Media Workflow Selection
The UI dynamically populates workflow options based on the source:
- **Selfhost:** Local ComfyUI instances.
- **RunningHub:** Cloud-based ComfyUI execution.
- **API Models:** Direct provider integrations (DashScope, Kling, OpenAI) [web/pipelines/api_workflows.py:23-31]().

For API models, the UI renders specific controls (e.g., duration, resolution, ratio) based on the model's `VIDEO_MODEL_CAPABILITIES` metadata [pixelle_video/services/api_media.py:64-150](), [web/pipelines/api_workflows.py:163-173]().

### Data Flow: Configuration to Execution

```mermaid
graph TD
    subgraph "UI Space (web/components/)"
        A["style_config.py"] -- "Selected Workflow Key" --> B["output_preview.py"]
    end

    subgraph "Code Entity Space (pixelle_video/)"
        B -- "video_params" --> C["PixelleVideoCore.generate_video()"]
        C -- "Dispatch" --> D["StandardPipeline"]
        D -- "Media Task" --> E["MediaService / APIProviderMediaService"]
        E -- "Execute" --> F["ComfyKit / DashScope / Kling"]
    end

    style A stroke-width:2px
    style F stroke-width:2px
```

**Sources:** [web/components/style_config.py:61-177](), [web/pipelines/api_workflows.py:23-173](), [pixelle_video/services/api_media.py:64-150]()

---

## Generation Lifecycle & Real-time Feedback

When the "Generate" button is clicked in `render_single_output`, a `progress_callback` is initialized to bridge the backend `PipelineContext` with the Streamlit frontend [web/components/output_preview.py:74-104]().

### Progress Tracking
The UI listens for `ProgressEvent` objects and updates a progress bar and status text [web/components/output_preview.py:104-134]().
- **frame_step:** Indicates progress within a single scene (e.g., "Scene 2/5 - Generating Image").
- **processing_frame:** Indicates overall scene progress.
- **Simple events:** High-level stages like "Scripting" or "Assembling".

### Real-time UI Updates
The generation logic runs within an async wrapper. The `update_progress` function uses `tr()` (i18n) to map technical event types to user-friendly strings based on the selected language [web/components/output_preview.py:107-127]().

```mermaid
sequenceDiagram
    participant UI as "web/components/output_preview.py"
    participant Core as "pixelle_video/service.py"
    participant Pipe as "pixelle_video/pipelines/linear.py"

    UI->>Core: "generate_video(params)"
    Core->>Pipe: "run()"
    loop "For each Frame"
        Pipe->>UI: "ProgressEvent(event_type='frame_step', action='media_gen')"
        Note over UI: "Update st.progress & st.status"
    end
    Pipe-->>UI: "VideoGenerationResult"
    UI->>UI: "st.video(output_path)"
```

**Sources:** [web/components/output_preview.py:74-134](), [pixelle_video/models/progress.py:26]() (implied by usage)

---

## Batch Generation Logic

Batch mode utilizes `SimpleBatchManager` to handle sequential execution of multiple video tasks.

- **Workflow:** The UI collects a list of topics and a shared configuration (TTS, Template, Workflow) [web/components/content_input.py:181-188]().
- **Progress:** The `render_batch_output` component displays a specialized table or list showing the status of every item in the batch [web/components/output_preview.py:37-40]().
- **Error Handling:** If one video in a batch fails, the manager continues to the next, logging the failure but preserving the overall batch progress.

**Sources:** [web/components/content_input.py:115-188](), [web/components/output_preview.py:32-40]()

---

# Page: History & Task Management

# History & Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/history_manager.py](pixelle_video/services/history_manager.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/video.py](pixelle_video/services/video.py)
- [web/utils/history_persistence.py](web/utils/history_persistence.py)

</details>



The History page provides a centralized interface for managing past video generation tasks. It enables users to browse their generation history, download completed videos, inspect task metadata (such as LLM prompts and TTS settings), and duplicate tasks to re-run or refine them. The system relies on a filesystem-based persistence layer that indexes tasks for high-performance retrieval without requiring a heavy external database.

## Persistence Architecture

Task data is stored within the `output/` directory, organized by unique task IDs. The `PersistenceService` manages the lifecycle of these records, including metadata, storyboards, and final media assets.

### Data Storage Structure
Each task is encapsulated in its own directory with the following structure:
*   **`metadata.json`**: Contains the task status, input parameters, generation results (duration, file size), and configuration snapshots [pixelle_video/services/persistence.py:35-37]().
*   **`storyboard.json`**: Stores the structured data for each frame, including narrations, image/video prompts, and specific resource paths [pixelle_video/services/persistence.py:36-36]().
*   **`final.mp4`**: The resulting video file [pixelle_video/services/persistence.py:37-37]().
*   **`frames/`**: A subdirectory containing intermediate assets like per-frame audio (`.mp3`) and media (`.png` or `.mp4`) [pixelle_video/services/persistence.py:38-41]().

### Indexing Mechanism
To avoid expensive recursive directory scanning, `PersistenceService` maintains a hidden `.index.json` file in the root of the output directory [pixelle_video/services/persistence.py:71-72](). This index caches summary metadata for all tasks, allowing for fast pagination and filtering in the Web UI.

### Task Data Flow
The following diagram illustrates how task data flows from generation into the persistence layer and back to the History UI.

**Task Persistence Data Flow**
```mermaid
graph TD
    subgraph "Generation Phase"
        [BasePipeline] -- "save_task_metadata" --> [PersistenceService]
        [BasePipeline] -- "save_storyboard" --> [PersistenceService]
        [VideoService] -- "final.mp4" --> [Task_Folder]
    end

    subgraph "Persistence Layer"
        [PersistenceService] -- "Update" --> [Index_JSON]
        [PersistenceService] -- "Write" --> [Metadata_JSON]
        [PersistenceService] -- "Write" --> [Storyboard_JSON]
    end

    subgraph "History UI"
        [HistoryManager] -- "list_tasks_paginated" --> [PersistenceService]
        [PersistenceService] -- "Read" --> [Index_JSON]
        [History_Page] -- "duplicate_task" --> [HistoryManager]
    end

    [Index_JSON] -.-> [pixelle_video/services/persistence.py:71]
    [PersistenceService] -.-> [pixelle_video/services/persistence.py:28]
    [HistoryManager] -.-> [pixelle_video/services/history_manager.py:27]
```
**Sources:** [pixelle_video/services/persistence.py:28-72](), [pixelle_video/services/history_manager.py:27-55]()

## History Manager Service

The `HistoryManager` class serves as the business logic layer between the raw `PersistenceService` and the UI/API. It handles higher-level operations such as pagination, statistics, and task duplication.

### Key Capabilities
*   **Pagination & Filtering**: Supports paginated retrieval of tasks with sorting by `created_at`, `completed_at`, or `title` [pixelle_video/services/history_manager.py:48-81]().
*   **Task Duplication**: Extracts the original `input` dictionary from a task's metadata, allowing the Web UI to pre-fill generation forms with previous settings [pixelle_video/services/history_manager.py:135-168]().
*   **Cleanup**: Deletes a task's entire directory and updates the global index [pixelle_video/services/history_manager.py:123-133]().
*   **Statistics**: Aggregates data across all tasks, including total duration generated and total storage used [pixelle_video/services/history_manager.py:108-121]().

### Code Entity Mapping
This diagram maps the logical history concepts to their implementation classes and methods.

**History Logic to Code Mapping**
```mermaid
classDiagram
    class HistoryManager {
        +get_task_list(page, status)
        +get_task_detail(task_id)
        +duplicate_task(task_id)
        +delete_task(task_id)
    }
    class PersistenceService {
        +list_tasks_paginated()
        +load_task_metadata(task_id)
        +save_task_metadata(task_id, metadata)
        +update_task_status(task_id, status)
        +_update_index_for_task(task_id, metadata)
    }
    class HistoryPersistence_Web {
        +save_web_generation_history()
        +_probe_video_duration()
    }

    HistoryManager --> PersistenceService : uses
    HistoryPersistence_Web --> PersistenceService : calls
```
**Sources:** [pixelle_video/services/history_manager.py:27-168](), [pixelle_video/services/persistence.py:28-132](), [web/utils/history_persistence.py:32-85]()

## Web-Specific History Handling

While the core pipelines automatically handle persistence, some specialized Web UI workflows (like those bypassing the standard `PixelleVideoCore` dispatch) use `web/utils/history_persistence.py`.

### `save_web_generation_history`
This utility function creates a history record for videos generated via manual UI interactions. It performs the following steps:
1.  **Duration Probing**: Uses `ffprobe` via `_probe_video_duration` to determine the length of the generated video [web/utils/history_persistence.py:13-29]().
2.  **Metadata Normalization**: Packages the UI input parameters (e.g., prompt, pipeline mode) into a standard metadata schema [web/utils/history_persistence.py:58-81]().
3.  **Persistence Hand-off**: Calls `persistence.save_task_metadata` to commit the record to the filesystem and index [web/utils/history_persistence.py:83-83]().

**Sources:** [web/utils/history_persistence.py:13-85]()

## Task Metadata Schema

The `metadata.json` file is the source of truth for task state. Below is a summary of its key fields:

| Field | Description | Source |
| :--- | :--- | :--- |
| `task_id` | Unique UUID for the generation task. | [pixelle_video/services/persistence.py:102]() |
| `status` | One of: `pending`, `running`, `completed`, `failed`, `cancelled`. | [pixelle_video/services/persistence.py:105]() |
| `input` | Dictionary of all parameters passed to the pipeline. | [pixelle_video/services/persistence.py:106]() |
| `result` | Contains `video_path`, `duration`, `file_size`, and `n_frames`. | [web/utils/history_persistence.py:70-75]() |
| `config` | A snapshot of the LLM model and source (e.g., "web" or "api"). | [web/utils/history_persistence.py:76-80]() |
| `error` | Error message string if the status is `failed`. | [pixelle_video/services/persistence.py:189]() |

**Sources:** [pixelle_video/services/persistence.py:90-195](), [web/utils/history_persistence.py:64-81]()

---

# Page: Settings & Configuration UI

# Settings & Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pixelle_video/config/__init__.py](pixelle_video/config/__init__.py)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/llm_presets.py](pixelle_video/llm_presets.py)
- [pixelle_video/services/api_media.py](pixelle_video/services/api_media.py)
- [pixelle_video/services/llm_service.py](pixelle_video/services/llm_service.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/output_preview.py](web/components/output_preview.py)
- [web/components/settings.py](web/components/settings.py)
- [web/components/style_config.py](web/components/style_config.py)
- [web/pipelines/api_workflows.py](web/pipelines/api_workflows.py)

</details>



The Settings & Configuration UI provides a centralized interface for managing the external AI services and infrastructure required for the video generation pipeline. It handles the persistence and validation of credentials for LLMs, media generation APIs, and ComfyUI/RunningHub connections.

## Overview

The settings panel is implemented as a Streamlit component in `web/components/settings.py` [web/components/settings.py:1-24](). It interacts directly with the `ConfigManager` singleton to perform deep-merge updates on the system's `config.yaml` [pixelle_video/config/manager.py:80-100]().

The UI is organized into three primary sections:
1.  **LLM Settings**: Configuration for script generation and visual planning.
2.  **ComfyUI/RunningHub**: Configuration for local or cloud-based workflow execution.
3.  **Direct API Providers**: Credentials for specialized media models (DashScope, Kling, ARK/Seedance).

### Configuration Data Flow

The following diagram illustrates how user input in the Web UI is validated, persisted, and propagated to the underlying services.

**Configuration Persistence and Hot-Reload Flow**
```mermaid
graph TD
    subgraph "Web UI (Streamlit)"
        UI["web/components/settings.py"]
        PRESET["pixelle_video/llm_presets.py"]
    end

    subgraph "Core Configuration"
        CM["ConfigManager (Singleton)"]
        CV["PixelleVideoConfig (Pydantic)"]
        YAML["config.yaml"]
    end

    subgraph "Service Layer"
        LLMS["LLMService"]
        MEDS["MediaService"]
    end

    UI -- "1. select_preset()" --> PRESET
    UI -- "2. update()" --> CM
    CM -- "3. validate()" --> CV
    CM -- "4. save()" --> YAML
    LLMS -- "5. _get_config_value()" --> CM
    MEDS -- "6. get_comfyui_config()" --> CM

    style UI stroke-width:2px
    style CM stroke-width:2px
    style YAML stroke-dasharray: 5 5
```
**Sources:** [web/components/settings.py:24-155](), [pixelle_video/config/manager.py:71-100](), [pixelle_video/services/llm_service.py:69-81]()

---

## LLM Configuration

The LLM section allows users to configure OpenAI-compatible providers. It supports a preset system for popular services like Qwen, GPT-4o, and DeepSeek [pixelle_video/llm_presets.py:22-60]().

### Preset Selection and Discovery
When a preset is selected, the UI auto-fills the `base_url` and `model` fields [web/components/settings.py:72-97](). Users can then use the "Load Models" button to dynamically fetch available model IDs from the provider's `/v1/models` endpoint [pixelle_video/utils/llm_util.py:54-93]().

### Connection Testing
The "Test Connection" button triggers `test_llm_connection`, which attempts an authenticated request to the provider to verify the API key and base URL [pixelle_video/utils/llm_util.py:96-130]().

| Function | File | Description |
| :--- | :--- | :--- |
| `fetch_available_models` | `pixelle_video/utils/llm_util.py` | Fetches model list via `httpx` from OpenAI-compatible endpoint. |
| `normalize_openai_base_url` | `pixelle_video/utils/llm_util.py` | Strips common suffixes like `/chat/completions` from user input. |
| `find_preset_by_base_url_and_model` | `pixelle_video/llm_presets.py` | Maps existing config back to a UI preset name. |

**Sources:** [web/components/settings.py:37-155](), [pixelle_video/utils/llm_util.py:1-131](), [pixelle_video/llm_presets.py:13-88]()

---

## ComfyUI & RunningHub Settings

This section manages the connection to the workflow execution backend. It supports two primary modes:
1.  **Local ComfyUI**: Requires a `comfyui_url` (e.g., `http://127.0.0.1:8188`).
2.  **RunningHub (Cloud)**: Requires a `runninghub_api_key` and configuration for instance types and concurrency limits [pixelle_video/config/manager.py:158-182]().

The UI includes a "Test Connection" feature that validates the API key or URL by attempting to list workflows through the `pixelle_video.media.list_workflows()` service [web/components/settings.py:230-260]().

**Sources:** [web/components/settings.py:200-280](), [pixelle_video/config/manager.py:129-148]()

---

## Direct API Media Providers

For high-performance video generation, Pixelle-Video supports direct API integrations that bypass ComfyUI workflows. The settings panel provides specific entry fields for:
*   **DashScope (Alibaba)**: API key for Wan 2.1/2.7 models.
*   **Kling AI**: API key and Secret for Kling v2/v3 models.
*   **Volcengine ARK (Seedance)**: API key and Endpoint ID for Doubao models [pixelle_video/services/api_media.py:20-62]().

### Model Discovery Dropdown
The `list_api_media_workflows` function in `web/pipelines/api_workflows.py` filters available models based on their verified capabilities (e.g., `text_to_video`, `image_to_video`) [web/pipelines/api_workflows.py:125-160]().

**API Configuration to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language / UI Space"
        UI_DS["DashScope API Key"]
        UI_KL["Kling Secret"]
        UI_ARK["ARK Endpoint ID"]
    end

    subgraph "Code Entity Space"
        CM_API["ConfigManager.set_api_provider_config()"]
        APS["APIProviderMediaService"]
        P_DS["api_providers.dashscope"]
        P_KL["api_providers.kling"]
        P_ARK["api_providers.seedance"]
    end

    UI_DS --> CM_API
    UI_KL --> CM_API
    UI_ARK --> CM_API
    CM_API --> P_DS
    CM_API --> P_KL
    CM_API --> P_ARK
    P_DS --> APS
    P_KL --> APS
    P_ARK --> APS

    style CM_API stroke-width:2px
    style APS stroke-width:2px
```
**Sources:** [pixelle_video/config/manager.py:150-156](), [pixelle_video/services/api_media.py:20-62](), [web/components/settings.py:282-350]()

---

## Config Save & Reload Flow

The configuration system uses a "Safe Reload" pattern. When the user clicks the "Save Configuration" button in the UI:
1.  **UI Collection**: Streamlit collects all input values from session state [web/components/settings.py:354-400]().
2.  **Manager Update**: `ConfigManager.update()` performs a deep merge of the new values into the `PixelleVideoConfig` Pydantic model [pixelle_video/config/manager.py:80-100]().
3.  **Persistence**: `ConfigManager.save()` writes the validated dictionary back to `config.yaml` [pixelle_video/config/manager.py:76-79]().
4.  **Hot Reload**: Services like `LLMService` read config values dynamically via `_get_config_value()` on every call, ensuring updates take effect immediately without a server restart [pixelle_video/services/llm_service.py:69-81]().

**Sources:** [web/components/settings.py:352-420](), [pixelle_video/config/manager.py:25-108](), [pixelle_video/services/llm_service.py:65-81]()

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app.py](api/app.py)
- [api/routers/__init__.py](api/routers/__init__.py)
- [api/routers/files.py](api/routers/files.py)
- [api/routers/frame.py](api/routers/frame.py)
- [api/routers/resources.py](api/routers/resources.py)
- [api/routers/video.py](api/routers/video.py)
- [api/schemas/frame.py](api/schemas/frame.py)
- [api/schemas/resources.py](api/schemas/resources.py)
- [api/schemas/tts.py](api/schemas/tts.py)
- [api/schemas/video.py](api/schemas/video.py)

</details>



The Pixelle-Video REST API is built on **FastAPI** and serves as the primary interface for programmatic interaction with the video generation engine. It exposes endpoints for end-to-end video creation, individual frame rendering, resource discovery (templates, workflows, BGM), and AI service access (LLM/TTS).

### API Lifecycle and Management

The API server is initialized via `api/app.py` [api/app.py:82-109](). It utilizes a `lifespan` context manager to coordinate the startup and shutdown of background subsystems.

*   **Startup**: The server initializes the `task_manager` to handle asynchronous background jobs [api/app.py:68-69]().
*   **Shutdown**: The server gracefully stops the `task_manager` and triggers the `shutdown_pixelle_video` dependency to clean up service resources [api/app.py:75-77]().

**Sources:** [api/app.py:60-79](), [api/app.py:108-109]()

### Router Structure

The API is organized into functional modules using FastAPI Routers, all prefixed with `/api` (configurable via `api_config.api_prefix`) [api/app.py:127-135]().

| Router | Prefix | Responsibility |
| :--- | :--- | :--- |
| `video_router` | `/video` | Sync and Async video generation orchestration. |
| `frame_router` | `/frame` | HTML template rendering and parameter discovery. |
| `resources_router` | `/resources` | Discovery of workflows, templates, and BGM assets. |
| `files_router` | `/files` | Secure serving of generated output and static resources. |
| `tasks_router` | `/tasks` | Monitoring and management of asynchronous generation tasks. |
| `llm`/`tts`/`image` | Multiple | Direct access to underlying AI service adapters. |

**Sources:** [api/app.py:46-57](), [api/routers/__init__.py:17-26]()

### System Mapping: API to Code Entities

The following diagram illustrates how external REST requests map to internal code controllers and data schemas.

**API Entity Mapping**
```mermaid
graph TD
    subgraph "Request Layer"
        R_SYNC["POST /api/video/generate/sync"]
        R_ASYNC["POST /api/video/generate/async"]
        R_FRAME["POST /api/frame/render"]
    end

    subgraph "Router Logic (api/routers/)"
        V_ROT["video.py: generate_video_sync"]
        F_ROT["frame.py: render_frame"]
    end

    subgraph "Data Models (api/schemas/)"
        V_REQ["VideoGenerateRequest"]
        F_REQ["FrameRenderRequest"]
    end

    subgraph "Core Services"
        PVC["PixelleVideoCore: generate_video()"]
        HFG["HTMLFrameGenerator: generate_frame()"]
    end

    R_SYNC --> V_ROT
    R_ASYNC --> V_ROT
    R_FRAME --> F_ROT

    V_ROT -.-> V_REQ
    F_ROT -.-> F_REQ

    V_ROT --> PVC
    F_ROT --> HFG
```
**Sources:** [api/routers/video.py:88-93](), [api/routers/frame.py:28-32](), [api/schemas/video.py:21-22](), [api/schemas/frame.py:21-22]()

### Generation Modes: Sync vs Async

The API provides two distinct patterns for video generation based on the expected duration of the task.

1.  **Synchronous Mode**: The `generate_video_sync` endpoint blocks the connection until the video is fully rendered and assembled [api/routers/video.py:97-100](). It returns a `VideoGenerateResponse` containing the final `video_url` [api/routers/video.py:167-171]().
2.  **Asynchronous Mode**: The `generate_video_async` endpoint validates the request and immediately returns a `task_id` [api/routers/video.py:178-184](). The generation runs in the background via the `task_manager` [api/routers/video.py:29]().

**Sources:** [api/routers/video.py:88-184](), [api/schemas/video.py:102-116]()

### File Security Model

The API serves files through the `files_router`, which implements a strict security check to prevent directory traversal attacks.

*   **Allowed Directories**: Access is restricted to a whitelist including `output/`, `workflows/`, `templates/`, `bgm/`, and `resources/` [api/routers/files.py:54-62]().
*   **Path Normalization**: The router converts requested paths to absolute paths and verifies they reside within the project root's allowed subdirectories [api/routers/files.py:84-97]().
*   **URL Construction**: The `path_to_url` utility dynamically generates accessible URLs by mapping local filesystem paths to the `/api/files/` endpoint, respecting the requester's `base_url` [api/routers/video.py:34-85]().

**Sources:** [api/routers/files.py:27-127](), [api/routers/video.py:34-85]()

### Child Pages

For detailed endpoint specifications, request/response schemas, and parameter documentation, see the following child pages:

*   **[Video & Frame Endpoints](#9.1)**: Details on `/api/video/generate` (sync/async), template parameter discovery via `/api/frame/template/params`, and individual frame rendering.
*   **[Supporting API Endpoints](#9.2)**: Reference for AI service proxies (LLM, TTS), resource discovery (workflows, BGM), task status polling, and health checks.

**Sources:** [api/app.py:127-135](), [api/routers/resources.py:14-17]()

---

# Page: Video & Frame Endpoints

# Video & Frame Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/frame.py](api/routers/frame.py)
- [api/routers/resources.py](api/routers/resources.py)
- [api/routers/video.py](api/routers/video.py)
- [api/schemas/__init__.py](api/schemas/__init__.py)
- [api/schemas/base.py](api/schemas/base.py)
- [api/schemas/frame.py](api/schemas/frame.py)
- [api/schemas/video.py](api/schemas/video.py)

</details>



This page provides a detailed technical reference for the core video generation and frame rendering endpoints of the Pixelle-Video API. These endpoints facilitate the transition from raw text and configuration to fully rendered video assets and individual frames.

## Video Generation Endpoints

The video generation system is exposed via two primary endpoints: a synchronous version for rapid processing and an asynchronous version for production-scale video generation.

### Video Generation Schema: `VideoGenerateRequest`

Both endpoints utilize the `VideoGenerateRequest` Pydantic model defined in [api/schemas/video.py:21-99](). This schema centralizes all parameters required to drive the `PixelleVideoCore` generation pipeline.

| Category | Parameter | Type | Description |
| :--- | :--- | :--- | :--- |
| **Input** | `text` | `str` | The source content or topic for the video. |
| **Mode** | `mode` | `Literal["generate", "fixed"]` | `generate` triggers AI narration creation; `fixed` treats input as a literal script. |
| **LLM** | `n_scenes` | `int` | Target number of scenes (1-20). |
| **TTS** | `tts_workflow` | `str` | Workflow key (e.g., `runninghub/tts_edge.json`). |
| **Visuals** | `frame_template` | `str` | Path to HTML template (e.g., `1080x1920/default.html`). |
| **Visuals** | `media_workflow` | `str` | ComfyUI/RunningHub workflow for image/video generation. |
| **Custom** | `template_params` | `Dict` | Key-value pairs for Template DSL placeholders. |

**Sources:** [api/schemas/video.py:21-99](), [api/routers/video.py:122-156]()

### Synchronous Generation: `/api/video/generate/sync`

The sync endpoint [api/routers/video.py:88-171]() blocks the HTTP request until the entire pipeline completes. 

1.  **Template Resolution**: It uses `resolve_template_path` to find the physical file [api/routers/video.py:116]().
2.  **Dimension Auto-detection**: It initializes an `HTMLFrameGenerator` to extract `media_width` and `media_height` from the template's meta tags [api/routers/video.py:117-118]().
3.  **Service Dispatch**: Calls `pixelle_video.generate_video` with the constructed parameter dictionary [api/routers/video.py:159]().
4.  **Path Conversion**: Converts the local file path to a public URL using the `path_to_url` utility [api/routers/video.py:165]().

### Asynchronous Generation: `/api/video/generate/async`

The async endpoint [api/routers/video.py:178-204]() is preferred for videos exceeding 30 seconds. It submits a task to the `task_manager` [api/routers/video.py:202]() and immediately returns a `task_id`. Clients must poll the status via supporting task endpoints.

### Natural Language to Code Entity Mapping: Video Generation

The following diagram bridges the conceptual "Request" to the internal "Service" entities.

**Diagram: Request-to-Service Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Create a 5-scene video about cats'"]
        B["'Use the modern portrait style'"]
    end

    subgraph "Code Entity Space (api/routers/video.py)"
        C["VideoGenerateRequest"]
        D["generate_video_sync()"]
        E["generate_video_async()"]
    end

    subgraph "Core Service (pixelle_video/service.py)"
        F["PixelleVideoCore.generate_video()"]
        G["Pipeline Dispatcher"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    F --> G
```
**Sources:** [api/routers/video.py:88-204](), [api/schemas/video.py:21-99]()

---

## Frame & Template Endpoints

These endpoints allow for granular control over the rendering engine, primarily used for UI previews and template discovery.

### Frame Rendering: `/api/frame/render`

This endpoint [api/routers/frame.py:28-84]() allows rendering a single static frame without running the full video pipeline.

*   **Process**: It resolves the template, parses the target dimensions via `parse_template_size`, and invokes `HTMLFrameGenerator.generate_frame` [api/routers/frame.py:60-69]().
*   **Use Case**: Generating thumbnails or previewing how specific text/images look within a chosen HTML layout.

### Template Parameter Discovery: `/api/frame/template/params`

Pixelle-Video uses a custom Template DSL. This endpoint [api/routers/frame.py:86-161]() inspects an HTML template to find dynamic placeholders.

**Template DSL Syntax**: `{{param_name:type=default}}` [api/routers/frame.py:96-103]().
*   **Types**: `text`, `number`, `color`, `bool`.
*   **Implementation**: `HTMLFrameGenerator.parse_template_parameters()` scans the HTML file and returns a structured `TemplateParamsResponse` [api/routers/frame.py:146-149]().

**Sources:** [api/routers/frame.py:28-161](), [api/schemas/frame.py:51-69]()

---

## Implementation Details

### Path-to-URL Conversion
The `path_to_url` function [api/routers/video.py:34-85]() handles the security and accessibility of generated assets. It:
1.  Normalizes separators for cross-platform (Windows/Linux) compatibility [api/routers/video.py:61]().
2.  Strips absolute paths to isolate the relative path within the `output/` directory [api/routers/video.py:69-74]().
3.  Prepends the request's `base_url` to ensure the link is reachable by the client [api/routers/video.py:84-85]().

### Template Data Flow
The following diagram illustrates how template metadata and parameters flow from the file system through the API to the rendering engine.

**Diagram: Template Data Flow**
```mermaid
graph LR
    subgraph "Storage"
        TPL["HTML Template File"]
    end

    subgraph "API Layer (api/routers/frame.py)"
        GP["get_template_params()"]
        RF["render_frame()"]
    end

    subgraph "Logic Layer (pixelle_video/services/frame_html.py)"
        HFG["HTMLFrameGenerator"]
        PS["parse_template_parameters()"]
        GF["generate_frame()"]
    end

    TPL -- "Read DSL Tags" --> PS
    PS -- "Return Dict" --> GP
    RF -- "Pass User Params" --> GF
    GF -- "Render via Playwright" --> IMG["PNG Frame"]
```
**Sources:** [api/routers/frame.py:28-161](), [api/routers/video.py:114-118]()

### Resource Discovery
The API provides discovery endpoints in `api/routers/resources.py` to populate frontend selectors:
*   `/resources/workflows/tts`: Filters workflows starting with `tts_` [api/routers/resources.py:38-76]().
*   `/resources/workflows/media`: Lists all media workflows (image/video) [api/routers/resources.py:79-121]().
*   `/resources/templates`: Groups templates by orientation (portrait/landscape/square) [api/routers/resources.py:148-197]().

**Sources:** [api/routers/resources.py:38-197](), [pixelle_video/utils/template_util.py:33]()

---

# Page: Supporting API Endpoints

# Supporting API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app.py](api/app.py)
- [api/config.py](api/config.py)
- [api/routers/__init__.py](api/routers/__init__.py)
- [api/routers/content.py](api/routers/content.py)
- [api/routers/files.py](api/routers/files.py)
- [api/routers/health.py](api/routers/health.py)
- [api/routers/image.py](api/routers/image.py)
- [api/routers/llm.py](api/routers/llm.py)
- [api/routers/tasks.py](api/routers/tasks.py)
- [api/routers/tts.py](api/routers/tts.py)
- [api/schemas/resources.py](api/schemas/resources.py)
- [api/schemas/tts.py](api/schemas/tts.py)
- [api/tasks/manager.py](api/tasks/manager.py)
- [api/tasks/models.py](api/tasks/models.py)

</details>



The Pixelle-Video API provides a comprehensive suite of supporting endpoints beyond core video generation. These services handle atomic operations such as Large Language Model (LLM) interaction, Text-to-Speech (TTS) synthesis, image generation, content planning, resource discovery, and asynchronous task management.

## System Architecture & Data Flow

The supporting endpoints act as a bridge between the FastAPI web layer and the `PixelleVideoCore` service hub. Requests are validated via Pydantic schemas before being dispatched to specialized services.

### API to Service Mapping
The following diagram illustrates how external API requests are routed to internal code entities.

**Diagram: Request Dispatch Architecture**
```mermaid
graph TD
    subgraph "API Layer (FastAPI)"
        A["/api/llm/chat"] --> |"LLMChatRequest"| AR["llm_router"]
        B["/api/tts/synthesize"] --> |"TTSSynthesizeRequest"| BR["tts_router"]
        C["/api/image/generate"] --> |"ImageGenerateRequest"| CR["image_router"]
        D["/api/content/*"] --> |"NarrationGenerateRequest"| DR["content_router"]
    end

    subgraph "Dependency Injection"
        DEP["PixelleVideoDep"]
    end

    subgraph "Service Layer (PixelleVideoCore)"
        LS["LLMService"]
        TS["TTSService"]
        MS["MediaService"]
    end

    AR --> |"pixelle_video.llm()"| LS
    BR --> |"pixelle_video.tts()"| TS
    CR --> |"pixelle_video.media()"| MS
    DR --> |"LLM Utilities"| LS
```
Sources: [api/app.py:127-135](), [api/routers/llm.py:27-30](), [api/routers/tts.py:28-31](), [api/routers/image.py:27-30](), [api/routers/content.py:40-43]()

## Atomic Service Endpoints

### LLM Chat
The `/api/llm/chat` endpoint provides direct access to the configured LLM provider. It accepts a `LLMChatRequest` containing the prompt, temperature, and max tokens.
*   **Implementation**: Dispatched via `pixelle_video.llm` [api/routers/llm.py:46-50]().
*   **Data Structure**: Returns `LLMChatResponse` containing the generated string [api/routers/llm.py:52-55]().

### TTS Synthesis
The `/api/tts/synthesize` endpoint converts text to audio. It supports workflow selection and voice cloning via reference audio.
*   **Request Schema**: `TTSSynthesizeRequest` [api/schemas/tts.py:21-35]().
*   **Workflow Selection**: The `workflow` field allows specifying `runninghub/` or `selfhost/` workflows [api/schemas/tts.py:24-27]().
*   **Logic**: It calculates audio duration using `get_audio_duration` before returning the local path to the generated `.wav` or `.mp3` file [api/routers/tts.py:84-89]().

### Image Generation
The `/api/image/generate` endpoint is a specialized wrapper around the `MediaService`. 
*   **Constraint**: If the requested workflow produces a video instead of an image, the endpoint returns a `400 Bad Request` [api/routers/image.py:55-59]().
*   **Dimensions**: Supports width/height parameters between 512 and 2048 [api/routers/image.py:37-38]().

Sources: [api/routers/llm.py:17-61](), [api/routers/tts.py:17-94](), [api/routers/image.py:17-70]()

## Content Planning Endpoints

The `content_router` exposes utilities from `pixelle_video.utils.content_generators` to help automate the scripting phase of video production.

| Endpoint | Function | Key Parameters |
| :--- | :--- | :--- |
| `/content/narration` | Splits a topic into segments | `n_scenes`, `min_words`, `max_words` |
| `/content/image-prompt` | Generates visual prompts | `narrations` (List of strings) |
| `/content/title` | Generates an engaging title | `text`, `style` |

Sources: [api/routers/content.py:40-146](), [pixelle_video/utils/content_generators.py:31-35]()

## Resource Discovery

The `/api/resources` router allows clients to discover available assets without direct filesystem access.

*   **Workflows**: Lists available ComfyUI workflows, categorized by `source` (runninghub/selfhost) and `key` [api/schemas/resources.py:21-29]().
*   **Templates**: Lists HTML templates including metadata for `width`, `height`, and `orientation` [api/schemas/resources.py:38-48]().
*   **BGM**: Lists background music files from both default and custom `data/bgm/` directories [api/schemas/resources.py:57-62]().

Sources: [api/routers/resources.py:1-26](), [api/schemas/resources.py:1-70]()

## Async Task Management

The `TaskManager` provides a lifecycle for long-running video generation jobs. It maintains an in-memory registry of `Task` objects.

### Task Lifecycle
**Diagram: Task State Transitions**
```mermaid
stateDiagram-v2
    [*] --> PENDING: create_task()
    PENDING --> RUNNING: execute_task()
    RUNNING --> COMPLETED: coro_func success
    RUNNING --> FAILED: Exception caught
    RUNNING --> CANCELLED: cancel_task()
    COMPLETED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

### Key Components
*   **Task Storage**: Uses `self._tasks` (Dict[str, Task]) for metadata and `self._task_futures` (Dict[str, asyncio.Task]) for the running coroutines [api/tasks/manager.py:41-42]().
*   **Cleanup Loop**: A background loop `_cleanup_loop` runs periodically to remove tasks older than `api_config.task_retention_time` [api/tasks/manager.py:53](), [api/config.py:36]().
*   **Progress Tracking**: The `update_progress` method calculates percentage completion and updates the `TaskProgress` model [api/tasks/manager.py:181-207]().

Sources: [api/tasks/manager.py:29-235](), [api/config.py:33-36]()

## File Serving and Security

The `/api/files/{file_path:path}` endpoint serves generated assets and resources. It implements a strict security model to prevent directory traversal.

### Security Implementation
1.  **Allowed Prefixes**: Only paths starting with specific directories (e.g., `output/`, `workflows/`, `templates/`, `bgm/`, `resources/`) are permitted [api/routers/files.py:54-62]().
2.  **Path Validation**: The requested path is resolved relative to the current working directory. If the resolved path falls outside the allowed prefixes, a `403 Forbidden` is returned [api/routers/files.py:84-97]().
3.  **MIME Mapping**: The service maps file extensions to standard media types (e.g., `.mp4` -> `video/mp4`) to ensure correct browser rendering [api/routers/files.py:100-112]().
4.  **Inline Disposition**: Files are served with `Content-Disposition: inline` to allow previewing in the browser rather than forcing a download [api/routers/files.py:118-121]().

Sources: [api/routers/files.py:27-127]()

## Health and Metadata

*   **Health Check**: `/health` returns the service status and version [api/routers/health.py:36-44]().
*   **Lifespan Management**: The FastAPI `lifespan` context manager ensures the `TaskManager` starts on boot and all pending tasks are cancelled/stopped gracefully on shutdown [api/app.py:60-79]().

Sources: [api/app.py:60-79](), [api/routers/health.py:17-54]()

---

# Page: Infrastructure & Deployment

# Infrastructure & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [NOTICE](NOTICE)
- [api/dependencies.py](api/dependencies.py)
- [docker-compose.yml](docker-compose.yml)
- [docker-start.sh](docker-start.sh)
- [packaging/windows/config/build_config.yaml](packaging/windows/config/build_config.yaml)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)

</details>



This page provides a high-level overview of the deployment strategies and developer infrastructure for Pixelle-Video. The system is designed to be portable across containerized environments, standalone Windows distributions, and local development setups.

## Deployment Topology

Pixelle-Video is structured as a multi-service application, typically separating the frontend Web UI from the backend API. In production and containerized environments, these services communicate via the `pixelle-network` bridge [docker-compose.yml:74-122]().

### Service Components
*   **API Service**: A FastAPI application running on port `8000`. It hosts the `PixelleVideoCore` service hub and handles all video generation logic [docker-compose.yml:36-75]().
*   **Web UI Service**: A Streamlit application running on port `8501`. It provides the user interface for configuration and pipeline management [docker-compose.yml:77-118]().
*   **Init Service**: A transient utility service that ensures `config.yaml` is correctly initialized from `config.example.yaml` before the main services start [docker-compose.yml:13-33]().

### Code Entity to Infrastructure Mapping

The following diagram bridges the logical code services to their deployment containers.

**Service Deployment Mapping**
```mermaid
graph TD
    subgraph "Docker Container: pixelle-video-api"
        A["api/app.py"] --> B["PixelleVideoCore"]
        B --> C["LLMService"]
        B --> D["TTSService"]
        B --> E["MediaService"]
    end

    subgraph "Docker Container: pixelle-video-web"
        F["web/app.py"] --> G["Streamlit UI"]
        G -- "REST API" --> A
    end

    subgraph "Host Filesystem"
        H["config.yaml"] -.-> A
        H -.-> F
        I["data/"] -.-> A
        J["output/"] -.-> A
    end

    style A stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
**Sources:** [docker-compose.yml:36-118](), [api/app.py:1-76](), [web/app.py:1-50](), [pixelle_video/service.py:1-100]()

---

## Docker Deployment

The primary method for server-side deployment is via **Docker** and **Docker Compose**. The environment is built on `python:3.11-slim` and includes system-level dependencies like `ffmpeg` for media processing and `fonts-noto-cjk` for CJK character rendering [Dockerfile:4-28]().

*   **Package Management**: Uses `uv` for fast, reproducible dependency installation [Dockerfile:30-55]().
*   **Resource Mounting**: Critical directories like `data/` (custom workflows/templates) and `output/` (generated videos) are mounted as volumes to ensure persistence across container restarts [docker-compose.yml:49-58]().
*   **Regional Optimization**: Supports a `USE_CN_MIRROR` build argument to switch to Aliyun and Tsinghua mirrors for apt and pip during build [Dockerfile:7-18]().

For details, see [Docker Deployment](#10.1).

**Sources:** [Dockerfile:1-78](), [docker-compose.yml:1-124](), [docker-start.sh:1-85]()

---

## Windows Packaging

For users requiring a "one-click" experience without Docker or Python knowledge, Pixelle-Video provides a standalone Windows distribution pipeline. This pipeline uses a specialized `build_config.yaml` to bundle all necessary binaries [packaging/windows/config/build_config.yaml:1-85]().

*   **Portable Python**: Bundles the Python 3.11 embeddable zip [packaging/windows/config/build_config.yaml:10-14]().
*   **Binary Inclusion**: Automatically downloads and includes `FFmpeg 6.1.1` and manages `Playwright` Chromium binaries [packaging/windows/config/build_config.yaml:17-26]().
*   **Exclusion Logic**: The build process strips development artifacts like `.git`, `__pycache__`, and sensitive files like `.env` or existing `config.yaml` backups [packaging/windows/config/build_config.yaml:30-57]().

For details, see [Windows Packaging](#10.2).

**Sources:** [packaging/windows/config/build_config.yaml:1-85]()

---

## Development Environment

The development infrastructure is optimized for rapid iteration using modern Python tooling.

*   **Dependency Management**: The project utilizes `uv` as the primary package manager, defined in `pyproject.toml` [Dockerfile:30-39]().
*   **Lifecycle Management**: The `api/dependencies.py` module manages the singleton lifecycle of `PixelleVideoCore`, including proper browser closure for `HTMLFrameGenerator` during shutdown [api/dependencies.py:27-56]().
*   **Documentation**: Technical docs are maintained using MkDocs and published via GitHub Actions.

For details, see [Development Environment](#10.3).

**Sources:** [api/dependencies.py:1-62](), [pyproject.toml:1-50]()

---

## Resource Persistence Strategy

The system distinguishes between **Baked-in Resources** (default templates and workflows inside the image) and **User Resources** (stored in the `data/` directory).

| Resource Type | Default Path (Baked) | Override Path (Host/Data) |
| :--- | :--- | :--- |
| **BGM** | `bgm/` [Dockerfile:60]() | `data/bgm/` [docker-compose.yml:55]() |
| **Templates** | `templates/` [Dockerfile:61]() | `data/templates/` [docker-compose.yml:55]() |
| **Workflows** | `workflows/` [Dockerfile:62]() | `data/workflows/` [docker-compose.yml:55]() |
| **Persistence** | N/A | `data/users/` [docker-compose.yml:55]() |

**Sources:** [Dockerfile:57-63](), [docker-compose.yml:49-58](), [docker-start.sh:73-77]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [NOTICE](NOTICE)
- [api/dependencies.py](api/dependencies.py)
- [docker-compose.yml](docker-compose.yml)
- [docker-start.sh](docker-start.sh)
- [packaging/windows/config/build_config.yaml](packaging/windows/config/build_config.yaml)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)

</details>



Pixelle-Video provides a containerized deployment strategy using Docker and Docker Compose. This approach ensures a consistent environment for the complex dependency chain required by the system, including FFmpeg for video processing, Playwright for HTML rendering, and various Python-based AI services.

## Service Topology

The deployment is orchestrated into a three-tier architecture within a dedicated bridge network named `pixelle-network` [docker-compose.yml:121-122]().

1.  **Init Service**: A transient `alpine:latest` container that performs filesystem preparation [docker-compose.yml:15-33](). It ensures `config.yaml` exists by copying `config.example.yaml` if necessary, preventing Docker from incorrectly creating a directory when mounting a non-existent file.
2.  **API Service**: The FastAPI backend running the core logic. It exposes the REST API on port `8000` [docker-compose.yml:36-74]().
3.  **Web UI Service**: The Streamlit frontend providing the graphical interface on port `8501` [docker-compose.yml:77-118]().

### Deployment Data Flow

The following diagram illustrates how the Docker services interact with host volumes and the internal network.

**Docker Service Interaction Map**
```mermaid
graph TD
    subgraph "Host Filesystem"
        H_CFG["config.yaml"]
        H_DATA["data/ (Resources/Persistence)"]
        H_OUT["output/ (Generated Videos)"]
    end

    subgraph "Docker Compose Network"
        INIT["init (Alpine)"]
        API["api (FastAPI)"]
        WEB["web (Streamlit)"]
    end

    INIT -- "Check/Copy" --> H_CFG
    API -- "Read/Write" --> H_CFG
    API -- "Store/Load" --> H_DATA
    API -- "Write" --> H_OUT
    
    WEB -- "Read/Write" --> H_CFG
    WEB -- "Display" --> H_OUT
    WEB -- "Proxy/Call" --> API
    
    API -- "Port 8000" --> External["External API Clients"]
    WEB -- "Port 8501" --> Browser["User Browser"]
```
Sources: [docker-compose.yml:12-118](), [docker-start.sh:11-35]()

## Image Construction

The `Dockerfile` uses `python:3.11-slim` as the base image to minimize size while providing the necessary runtime [Dockerfile:4]().

### Key Build Components
*   **System Dependencies**: Installs `ffmpeg` for media manipulation, `curl` for health checks, and `fonts-noto-cjk` to support CJK characters in HTML templates [Dockerfile:24-28]().
*   **Package Management**: Uses `uv` for high-performance dependency resolution [Dockerfile:30-39]().
*   **Browser Runtime**: Executes `uv run playwright install --with-deps chromium` to ensure the `HTMLFrameGenerator` has a headless browser for rendering [Dockerfile:55]().
*   **Mirror Support**: Includes a `USE_CN_MIRROR` build argument. When set to `true`, it switches Debian sources to Aliyun and Python package indices to Tsinghua [Dockerfile:15-18, 50-51]().

### Implementation Mapping
The following diagram bridges the Docker build stages to the specific code entities they enable.

**Build Stage to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Dockerfile Stages"
        APT["apt install ffmpeg"]
        PLAY["playwright install"]
        UV["uv pip install -e ."]
    end

    subgraph "Code Entities"
        VS["VideoService (FFmpeg)"]
        HFG["HTMLFrameGenerator (Chromium)"]
        PVC["PixelleVideoCore (Services)"]
    end

    APT --> VS
    PLAY --> HFG
    UV --> PVC
```
Sources: [Dockerfile:24-55](), [api/dependencies.py:55-56](), [pixelle_video/services/tts_service.py:30-34]()

## Volume Mounts and Persistence

Persistence is handled via host-mounted volumes to ensure data survives container restarts and to allow users to easily provide custom assets.

| Host Path | Container Path | Purpose |
| :--- | :--- | :--- |
| `./config.yaml` | `/app/config.yaml` | Shared configuration (API keys, model settings) [docker-compose.yml:52](). |
| `./data` | `/app/data` | Persistent storage for `users/`, and custom `bgm/`, `templates/`, or `workflows/` [docker-compose.yml:55](). |
| `./output` | `/app/output` | Final generated video files [docker-compose.yml:56](). |

*Note: Default resources are baked into the image at `/app/bgm`, `/app/templates`, etc. [Dockerfile:60-63](). Custom files placed in the host `./data` directory will override these defaults if configured in `config.yaml`.*

Sources: [docker-compose.yml:49-59](), [Dockerfile:60-68]()

## Configuration and Environment

### Environment Variables
The services use standard environment variables for localization and runtime behavior:
*   `TZ=Asia/Shanghai`: Sets the container timezone [docker-compose.yml:60]().
*   `STREAMLIT_SERVER_PORT=8501`: Configures the frontend port [docker-compose.yml:102]().
*   `STREAMLIT_BROWSER_GATHER_USAGE_STATS=false`: Disables telemetry [docker-compose.yml:104]().

### Health Checks
Both services include health checks to ensure the stack is operational:
*   **API**: `curl -f http://localhost:8000/health` [docker-compose.yml:63]().
*   **Web**: `curl -f http://localhost:8501/_stcore/health` [docker-compose.yml:107]().

### Network Ports
*   **8000**: API Service (FastAPI) [Dockerfile:71]().
*   **8501**: Web UI (Streamlit) [Dockerfile:72]().

## Deployment Commands

The `docker-start.sh` script provides a wrapper for the deployment process [docker-start.sh:1-84]().

**Standard Start:**
```bash
docker-compose up -d
```

**China Mirror Start:**
```bash
USE_CN_MIRROR=true docker-compose up -d --build
```

Sources: [docker-compose.yml:1-11](), [docker-start.sh:48-59]()

---

# Page: Windows Packaging

# Windows Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [NOTICE](NOTICE)
- [api/dependencies.py](api/dependencies.py)
- [packaging/windows/build.py](packaging/windows/build.py)
- [packaging/windows/config/build_config.yaml](packaging/windows/config/build_config.yaml)
- [packaging/windows/requirements.txt](packaging/windows/requirements.txt)
- [packaging/windows/templates/README.txt](packaging/windows/templates/README.txt)
- [packaging/windows/templates/start.bat](packaging/windows/templates/start.bat)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)
- [pixelle_video/utils/os_util.py](pixelle_video/utils/os_util.py)

</details>



The Windows Packaging system provides a streamlined, all-in-one distribution method for Pixelle-Video. It automates the creation of a portable, "one-click" environment by bundling a Python 3.11 embeddable runtime, FFmpeg binaries, and pre-installed dependencies. This allows end-users to run the platform on Windows 10/11 without requiring a pre-existing Python installation or manual environment configuration.

## Build Pipeline Architecture

The packaging process is driven by `packaging/windows/build.py`, which orchestrates the assembly of the portable distribution based on the specifications in `packaging/windows/config/build_config.yaml`.

### Data Flow and Assembly Logic
The builder follows a multi-stage pipeline to construct the final directory structure:

1.  **Environment Preparation**: Reads versioning from `pyproject.toml` [packaging/windows/build.py:72-73]() and initializes output directories [packaging/windows/build.py:74-75]().
2.  **Binary Acquisition**: Downloads the Python 3.11.9 embeddable zip and FFmpeg 6.1.1 [packaging/windows/config/build_config.yaml:11-19](). It utilizes a local cache directory (`packaging/windows/.cache`) to avoid redundant downloads [packaging/windows/config/build_config.yaml:76-78]().
3.  **Dependency Injection**: Uses `uv` for high-speed dependency installation [packaging/windows/config/build_config.yaml:60](). It configures the embeddable Python environment to enable `site-packages` and installs Playwright with Chromium binaries [packaging/windows/config/build_config.yaml:24-26]().
4.  **Project Bundling**: Copies the core application files while applying strict exclusion rules to remove sensitive data (like `config.yaml` or `.env`) and development artifacts [packaging/windows/config/build_config.yaml:31-57]().
5.  **Script Generation**: Deploys `start.bat` and `README.txt` from templates to the package root [packaging/windows/build.py:69-70]().

### Package Pipeline Overview
This diagram illustrates the transition from the build configuration to the physical entities in the packaged distribution.

**Package Assembly Mapping**
```mermaid
graph TD
    subgraph "Configuration Space (build_config.yaml)"
        BC_PYTHON["python: version 3.11.9"]
        BC_FFMPEG["ffmpeg: version 6.1.1"]
        BC_EXCLUDE["build: exclude_patterns"]
        BC_UV["build: use_uv: true"]
    end

    subgraph "Code & Template Space"
        T_START["packaging/windows/templates/start.bat"]
        T_README["packaging/windows/templates/README.txt"]
        P_CORE["pixelle_video/"]
    end

    subgraph "Packaged Entity Space (dist/windows/)"
        D_PY["python/python311/"]
        D_FF["tools/ffmpeg/bin/"]
        D_APP["Pixelle-Video/"]
        D_BAT["start.bat"]
    end

    BC_PYTHON --> D_PY
    BC_FFMPEG --> D_FF
    BC_EXCLUDE -- "Filters" --> P_CORE
    P_CORE --> D_APP
    T_START --> D_BAT
    T_README --> D_APP
    BC_UV -- "Installs to" --> D_PY
```
Sources: [packaging/windows/config/build_config.yaml:1-85](), [packaging/windows/build.py:53-75](), [packaging/windows/templates/start.bat:1-33]()

## Core Components

### 1. Python Embeddable Bundle
The package uses the `python-3.11.9-embed-amd64.zip` distribution [packaging/windows/config/build_config.yaml:12](). During the build, the `WindowsPackageBuilder` modifies the Python environment to ensure it can load the installed dependencies and the `pixelle_video` module.

### 2. FFmpeg Integration
FFmpeg 6.1.1 is included as a static binary in the `tools/ffmpeg/bin` directory [packaging/windows/templates/start.bat:12](). This is critical for `VideoService` operations such as concatenation and audio mixing [pixelle_video/services/video_service.py]().

### 3. Exclusion Rules
To ensure security and portability, the builder excludes several categories of files:
*   **Sensitive Data**: `config.yaml`, `.env`, and `*.yaml.bak` [packaging/windows/config/build_config.yaml:54-57]().
*   **Development Artifacts**: `.git`, `__pycache__`, `.venv`, and `node_modules` [packaging/windows/config/build_config.yaml:32-52]().
*   **User Data**: `output/*` and `temp/*` directories are cleared, but empty folders are recreated to ensure the application has valid write targets [packaging/windows/config/build_config.yaml:40-41, 71-73]().

### 4. Path Resolution (OS Util)
The application relies on `pixelle_video/utils/os_util.py` to handle paths across different environments. In the Windows package, the `PIXELLE_VIDEO_ROOT` environment variable is set by the launcher to point to the internal `Pixelle-Video` folder [packaging/windows/templates/start.bat:22]().

**Path Resolution Logic**
```mermaid
flowchart TD
    subgraph "Launcher (start.bat)"
        S1["Set PIXELLE_VIDEO_ROOT=%~dp0Pixelle-Video"]
    end

    subgraph "OS Utility (os_util.py)"
        F1["get_pixelle_video_root_path()"]
        F2["get_output_path()"]
        F3["get_temp_path()"]
    end

    S1 -- "Environment Variable" --> F1
    F1 --> F2
    F1 --> F3

    F2 -- "Resolves to" --> P_OUT[".../output/"]
    F3 -- "Resolves to" --> P_TMP[".../temp/"]
```
Sources: [pixelle_video/utils/os_util.py:27-45](), [packaging/windows/templates/start.bat:21-22]()

## Launcher Implementation

The `start.bat` script serves as the entry point. It performs environment injection before starting the Streamlit Web UI.

### Key Operations in start.bat:
*   **Encoding**: Sets code page to UTF-8 (`chcp 65001`) for proper log display [packaging/windows/templates/start.bat:2]().
*   **Path Injection**: Prepends the embedded Python and FFmpeg directories to the system `PATH` [packaging/windows/templates/start.bat:11-12]().
*   **Python Path**: Sets `PYTHONPATH` to the project root to enable module discovery without a formal `pip install -e .` in the portable environment [packaging/windows/templates/start.bat:19]().
*   **Execution**: Launches the Web UI using `python.exe -m streamlit run web\app.py` [packaging/windows/templates/start.bat:33]().

## Directory Structure
The resulting portable distribution is organized as follows:

| Directory/File | Description |
| :--- | :--- |
| `python/` | Python 3.11 embedded runtime and site-packages [packaging/windows/templates/README.txt:57]() |
| `tools/ffmpeg/` | FFmpeg 6.1.1 binaries [packaging/windows/templates/README.txt:58]() |
| `Pixelle-Video/` | Main application source code [packaging/windows/templates/README.txt:59]() |
| `data/` | User data including BGM, templates, and workflows [packaging/windows/templates/README.txt:60]() |
| `output/` | Target directory for generated video files [packaging/windows/templates/README.txt:61]() |
| `start.bat` | Main launcher script [packaging/windows/templates/README.txt:14]() |

Sources: [packaging/windows/templates/README.txt:54-61](), [packaging/windows/templates/start.bat:10-13]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreate.sh](.devcontainer/postCreate.sh)
- [.devcontainer/postStart.sh](.devcontainer/postStart.sh)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [mkdocs.yml](mkdocs.yml)
- [requirements-docs.txt](requirements-docs.txt)

</details>



The Pixelle-Video development environment is designed for rapid onboarding and consistent execution across different platforms. It leverages modern Python tooling via `uv`, containerized development via GitHub Codespaces (Devcontainers), and an automated documentation pipeline using MkDocs and GitHub Actions.

## Devcontainer Configuration

The project provides a pre-configured environment for GitHub Codespaces or local VS Code Devcontainers. This ensures all system-level dependencies, such as FFmpeg and Playwright browsers, are correctly installed and configured.

### Lifecycle Scripts

The environment initialization is split into two phases: creation and startup.

1.  **Post-Creation (`postCreate.sh`)**: This script handles the heavy lifting of system and Python dependency installation.
    *   **System Packages**: Installs `ffmpeg` for video processing, `fontconfig` and CJK fonts (`fonts-noto-cjk`) for multi-language HTML template rendering, and `ca-certificates` [.devcontainer/postCreate.sh:28-35]().
    *   **Python Tooling**: Installs the `uv` package manager [.devcontainer/postCreate.sh:48]() and synchronizes the environment using `uv sync --frozen` [.devcontainer/postCreate.sh:52]().
    *   **Playwright**: Installs the Chromium browser and its system dependencies, which are required by the `HTMLFrameGenerator` for rendering video frames [.devcontainer/postCreate.sh:55-56]().
2.  **Post-Start (`postStart.sh`)**: This script executes every time the container starts to ensure the Web UI is available.
    *   It sets Streamlit environment variables for headless operation and port binding (port `8501`) [.devcontainer/postStart.sh:8-11]().
    *   It launches the Web UI in the background via `start_web.sh` and redirects logs to `/tmp/pixelle_streamlit.log` [.devcontainer/postStart.sh:15]().

### Environment Provisioning Flow

The following diagram illustrates the transition from the Devcontainer configuration to a running development state.

**Devcontainer Provisioning Flow**

```mermaid
graph TD
    subgraph "Container Definition"
        JSON[".devcontainer/devcontainer.json"]
    end

    subgraph "Phase 1: postCreate.sh"
        APT["apt-get install: ffmpeg, fonts-noto-cjk"]
        UV_INST["pip install uv"]
        UV_SYNC["uv sync --frozen"]
        PW["playwright install chromium"]
    end

    subgraph "Phase 2: postStart.sh"
        ENV["Export STREAMLIT_SERVER_PORT=8501"]
        START["bash start_web.sh"]
        LOGS["/tmp/pixelle_streamlit.log"]
    end

    JSON -->|triggers| APT
    APT --> UV_INST
    UV_INST --> UV_SYNC
    UV_SYNC --> PW
    PW -->|completion| ENV
    ENV --> START
    START --> LOGS
```

**Sources:**
*   [.devcontainer/devcontainer.json:1-8]()
*   [.devcontainer/postCreate.sh:1-59]()
*   [.devcontainer/postStart.sh:1-45]()

## Python Workflow with `uv`

The project utilizes `uv` for lightning-fast dependency management and reproducible builds.

*   **Dependency Resolution**: `uv sync --frozen` ensures that the exact versions specified in the lockfile are installed [.devcontainer/postCreate.sh:52]().
*   **Execution**: Scripts within the devcontainer are executed via `uv run` to ensure they use the isolated virtual environment (e.g., `uv run playwright install`) [.devcontainer/postCreate.sh:56]().
*   **Link Mode**: The environment uses `UV_LINK_MODE=copy` to handle filesystem constraints within certain container runtimes [.devcontainer/postStart.sh:12]().

**Sources:**
*   [.devcontainer/postCreate.sh:47-53]()
*   [.devcontainer/postStart.sh:12]()

## Documentation System

Pixelle-Video uses **MkDocs** with the **Material theme** to generate its technical documentation.

### MkDocs Configuration
The `mkdocs.yml` file defines the site structure, internationalization (i18n) settings, and Markdown extensions.
*   **Theme**: Uses `material` with support for both light and dark modes [.mkdocs.yml:12-31]().
*   **i18n**: The `i18n` plugin supports English (default) and Chinese (zh) versions [.mkdocs.yml:61-70](). It uses a folder-based structure for translated content [.mkdocs.yml:62]().
*   **Extensions**: Includes `pymdownx.superfences` for Mermaid diagram support and `pymdownx.highlight` for code syntax highlighting [.mkdocs.yml:120-132]().

### CI/CD Docs Publishing
Documentation is automatically built and deployed to GitHub Pages via a GitHub Actions workflow.

**Documentation Build Pipeline**

```mermaid
graph LR
    subgraph "GitHub Repository"
        DOCS["/docs/*.md"]
        CONFIG["mkdocs.yml"]
        REQ["requirements-docs.txt"]
    end

    subgraph "GitHub Actions: Deploy Documentation"
        PY["Setup Python 3.12"]
        CACHE["Cache pip dependencies"]
        INSTALL["pip install -r requirements-docs.txt"]
        BUILD["mkdocs gh-deploy --force"]
    end

    DOCS --> PY
    CONFIG --> PY
    REQ --> INSTALL
    PY --> INSTALL
    INSTALL --> BUILD
    BUILD -->|Push to gh-pages branch| GHP["GitHub Pages Site"]
```

The workflow `docs.yml` triggers on any push to the `main` branch that modifies the `docs/` directory or `mkdocs.yml` [.github/workflows/docs.yml:3-10](). It uses `requirements-docs.txt` to install `mkdocs-material`, the i18n plugin, and the git-revision-date plugin [.requirements-docs.txt:4-6]().

**Sources:**
*   [mkdocs.yml:1-172]()
*   [.github/workflows/docs.yml:1-44]()
*   [requirements-docs.txt:1-8]()

## Development Utilities

The environment provides several helper commands for managing the background Streamlit process:

| Action | Command |
| :--- | :--- |
| **View Logs** | `tail -f /tmp/pixelle_streamlit.log` |
| **Stop Service** | `pkill -f 'streamlit run web/app.py'` |
| **Restart Service** | `pkill -f 'streamlit run web/app.py' && nohup bash start_web.sh > /tmp/pixelle_streamlit.log 2>&1 &` |
| **Check Port** | `lsof -i:8501` |

**Sources:**
*   [.devcontainer/postStart.sh:32-42]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [config.example.yaml](config.example.yaml)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/models/storyboard.py](pixelle_video/models/storyboard.py)
- [pixelle_video/pipelines/asset_based.py](pixelle_video/pipelines/asset_based.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/api_asset_analysis.py](pixelle_video/services/api_asset_analysis.py)
- [pixelle_video/services/api_media.py](pixelle_video/services/api_media.py)
- [pixelle_video/services/api_services/vlm_client.py](pixelle_video/services/api_services/vlm_client.py)
- [pixelle_video/services/api_services/vlm_dashscope.py](pixelle_video/services/api_services/vlm_dashscope.py)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/frame_processor.py](pixelle_video/services/frame_processor.py)
- [pixelle_video/services/media.py](pixelle_video/services/media.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/video.py](pixelle_video/services/video.py)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [resources/discord.png](resources/discord.png)
- [resources/webui.png](resources/webui.png)
- [resources/webui_en.png](resources/webui_en.png)
- [resources/wechat.png](resources/wechat.png)
- [web/app.py](web/app.py)
- [web/components/output_preview.py](web/components/output_preview.py)
- [web/components/style_config.py](web/components/style_config.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)
- [web/pipelines/action_transfer.py](web/pipelines/action_transfer.py)
- [web/pipelines/api_workflows.py](web/pipelines/api_workflows.py)
- [web/pipelines/asset_based.py](web/pipelines/asset_based.py)
- [web/pipelines/digital_human.py](web/pipelines/digital_human.py)
- [web/pipelines/i2v.py](web/pipelines/i2v.py)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used throughout the Pixelle-Video engine. It serves as a reference for onboarding engineers to understand how natural language concepts map to specific implementation entities.

## Core Concepts & Data Structures

### Storyboard
The central data structure representing the logical structure of a video before assembly. It consists of a collection of `StoryboardFrame` objects and metadata.
*   **Implementation**: `Storyboard` class in [pixelle_video/models/storyboard.py:73-108]().
*   **Role**: Acts as the "source of truth" for the generation pipeline, containing the title, narrations, and frame configurations.

### StoryboardFrame
A single logical segment of the video, typically corresponding to one "scene" or one sentence of narration.
*   **Implementation**: `StoryboardFrame` class in [pixelle_video/models/storyboard.py:32-70]().
*   **Data Flow**:
    1.  Initialized with `narration` and `index` [pixelle_video/pipelines/standard.py:202-212]().
    2.  Populated with `image_prompt` or `video_prompt` during the `plan_visuals` step [pixelle_video/pipelines/standard.py:172-180]().
    3.  Updated with `audio_path`, `image_path`/`video_path`, and `video_segment_path` by the `FrameProcessor` [pixelle_video/services/frame_processor.py:44-145]().

### PipelineContext
A state container that travels through the lifecycle of a `LinearVideoPipeline`.
*   **Implementation**: `PipelineContext` class in [pixelle_video/pipelines/linear.py:27-58]().
*   **Purpose**: Stores task-specific state like `task_id`, `task_dir`, `narrations`, and `final_video_path` to avoid passing dozens of arguments between pipeline steps [pixelle_video/pipelines/standard.py:78-105]().

---

## Pipeline & Services

### LinearVideoPipeline
A base class implementing the **Template Method Pattern** for video generation.
*   **Implementation**: `LinearVideoPipeline` in [pixelle_video/pipelines/linear.py:61-120]().
*   **Steps**: It defines a strict execution order: `setup_environment` → `determine_title` → `generate_content` → `plan_visuals` → `initialize_storyboard` → `produce_assets` → `post_production` → `finalize` [pixelle_video/pipelines/standard.py:76-235]().

### FrameProcessor
The service responsible for the "Atomic Generation" of a single frame.
*   **Implementation**: `FrameProcessor` in [pixelle_video/services/frame_processor.py:32-150]().
*   **Key Logic**: It orchestrates the four-step per-frame lifecycle:
    1.  `_step_generate_audio`: TTS generation [pixelle_video/services/frame_processor.py:151-188]().
    2.  `_step_generate_media`: Image or Video generation via ComfyUI or API [pixelle_video/services/frame_processor.py:190-210]().
    3.  `_step_compose_frame`: HTML rendering via Playwright [pixelle_video/services/frame_processor.py:212-225]().
    4.  `_step_create_video_segment`: FFmpeg encoding of media + audio [pixelle_video/services/frame_processor.py:227-240]().

### Media Generation Modes
Pixelle-Video supports three primary ways to generate the visual content for a frame:
| Term | Description | Source |
| :--- | :--- | :--- |
| **Selfhost** | Local ComfyUI instance processing JSON workflows. | [config.example.yaml:47]() |
| **RunningHub** | Cloud-based ComfyUI execution via RunningHub API. | [config.example.yaml:50]() |
| **Direct API** | Direct calls to providers like DashScope, Kling, or OpenAI. | [config.example.yaml:22-42]() |

---

## Mapping: Natural Language to Code Entities

### Logic Flow: Topic to Video
This diagram maps the conceptual stages of video generation to the specific classes and functions in the codebase.

Title: Topic to Video Generation Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Topic["'How to build passive income'"]
        Narrations["'1. Invest in stocks... 2. Start a blog...'"]
    end

    subgraph "Code Entity Space"
        PVCore["PixelleVideoCore (service.py)"]
        StdPipe["StandardPipeline (pipelines/standard.py)"]
        
        GenNarr["generate_narrations_from_topic() (utils/content_generators.py)"]
        PlanVis["plan_visuals() (pipelines/standard.py)"]
        
        FP["FrameProcessor (services/frame_processor.py)"]
        TTS["TTSService (services/tts.py)"]
        Media["MediaService / APIProviderMediaService"]
        
        VideoSvc["VideoService (services/video.py)"]
    end

    Topic --> PVCore
    PVCore -- "dispatch" --> StdPipe
    StdPipe -- "Step 2" --> GenNarr
    GenNarr --> Narrations
    Narrations --> PlanVis
    PlanVis -- "Per Frame" --> FP
    
    FP --> TTS
    FP --> Media
    
    FP -- "Segments" --> VideoSvc
    VideoSvc -- "concat_videos" --> FinalVideo[".mp4 Output"]
```
**Sources**: [pixelle_video/service.py:15-80](), [pixelle_video/pipelines/standard.py:106-230](), [pixelle_video/services/frame_processor.py:44-70](), [pixelle_video/services/video.py:25-60]()

### Asset-Based Pipeline Entity Mapping
This diagram maps user-provided assets to the analysis and synthesis entities.

Title: Asset-Based Pipeline Mapping
```mermaid
graph LR
    subgraph "Input Space"
        UserImages["User JPG/PNG Files"]
        UserVideos["User MP4 Files"]
    end

    subgraph "Analysis Space"
        AnalysisSvc["APIAssetAnalysisService (services/api_asset_analysis.py)"]
        AssetIndex["asset_index (Dict[str, Any])"]
    end

    subgraph "Synthesis Space"
        AssetPipe["AssetBasedPipeline (pipelines/asset_based.py)"]
        SceneScript["SceneScript (Pydantic Model)"]
    end

    UserImages --> AnalysisSvc
    UserVideos --> AnalysisSvc
    AnalysisSvc -- "VLM Analysis" --> AssetIndex
    AssetIndex --> AssetPipe
    AssetPipe -- "LLM Planning" --> SceneScript
    SceneScript --> FinalVideo["Final Composition"]
```
**Sources**: [pixelle_video/pipelines/asset_based.py:57-85](), [pixelle_video/services/api_asset_analysis.py:20-100](), [web/pipelines/asset_based.py:91-142]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **TTS** | Text-to-Speech | Used in `TTSService` to generate narration audio [pixelle_video/services/tts.py](). |
| **VLM** | Vision Language Model | Used in `APIAssetAnalysisService` to describe user-uploaded images/videos [pixelle_video/services/api_asset_analysis.py](). |
| **BGM** | Background Music | Handled by `VideoService.add_bgm` during final assembly [pixelle_video/services/video.py](). |
| **I2V** | Image-to-Video | Refers to workflows that animate a static image [web/pipelines/i2v.py](). |
| **AF** | Action Transfer | (Internal shorthand) Refers to motion transfer from a reference video to a target image [web/pipelines/action_transfer.py:33](). |

---

## Template System Terms

### Template DSL
The placeholder syntax used in HTML templates to define dynamic fields.
*   **Syntax**: `{{name:type=default}}`
*   **Types**: `text`, `image`, `video`.
*   **Source**: [pixelle_video/utils/template_util.py]()

### Template Type Prefixes
The codebase uses filename prefixes to determine the generation strategy for a template:
*   `static_`: No AI media generation; uses template defaults [pixelle_video/pipelines/standard.py:167-170]().
*   `image_`: Requires AI image generation [pixelle_video/pipelines/standard.py:163-164]().
*   `video_`: Requires AI video generation [pixelle_video/pipelines/standard.py:165-166]().

**Sources**:
*   `StandardPipeline` logic: [pixelle_video/pipelines/standard.py:154-172]()
*   `StoryboardFrame` definition: [pixelle_video/models/storyboard.py:32-70]()
*   `FrameProcessor` steps: [pixelle_video/services/frame_processor.py:71-145]()
*   `AssetBasedPipeline` structure: [pixelle_video/pipelines/asset_based.py:70-153]()
*   Configuration schema: [config.example.yaml:1-92]()