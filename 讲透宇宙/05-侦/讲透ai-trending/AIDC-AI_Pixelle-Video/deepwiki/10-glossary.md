<!-- source: DeepWiki mcp.deepwiki.com · repo AIDC-AI/Pixelle-Video · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [api/dependencies.py](api/dependencies.py)
- [api/routers/frame.py](api/routers/frame.py)
- [api/routers/resources.py](api/routers/resources.py)
- [api/routers/video.py](api/routers/video.py)
- [api/schemas/frame.py](api/schemas/frame.py)
- [api/schemas/video.py](api/schemas/video.py)
- [config.example.yaml](config.example.yaml)
- [docs/en/user-guide/templates.md](docs/en/user-guide/templates.md)
- [docs/zh/user-guide/templates.md](docs/zh/user-guide/templates.md)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/frame_html.py](pixelle_video/services/frame_html.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [pyproject.toml](pyproject.toml)
- [resources/discord.png](resources/discord.png)
- [resources/webui.png](resources/webui.png)
- [resources/webui_en.png](resources/webui_en.png)
- [resources/wechat.png](resources/wechat.png)
- [templates/1080x1920/image_excerpt.html](templates/1080x1920/image_excerpt.html)
- [templates/1080x1920/image_health_preservation.html](templates/1080x1920/image_health_preservation.html)
- [templates/1080x1920/image_life_insights_light.html](templates/1080x1920/image_life_insights_light.html)
- [templates/1920x1080/image_book.html](templates/1920x1080/image_book.html)
- [uv.lock](uv.lock)
- [web/app.py](web/app.py)
- [web/components/settings.py](web/components/settings.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)

</details>



This page defines key terms, jargon, abbreviations, and domain concepts specific to the Pixelle-Video codebase. It aims to provide an onboarding engineer with a comprehensive understanding of the system's terminology, including pipeline stages, service names, template syntax, workflow types, and configuration keys.

## Core Concepts

### Pixelle-Video
The main application, an AI-powered platform for automated short video generation. It orchestrates various AI services (LLM, TTS, Image/Video generation) and media processing tools (FFmpeg, Chromium) to produce videos from a simple topic or script. [README.md:1-2]()

### Storyboard
A data structure representing the entire video generation plan. It contains a list of `StoryboardFrame` objects, along with global configuration (`StoryboardConfig`) and metadata. [pixelle_video/pipelines/standard.py:32-37]()

### StoryboardFrame
Represents a single scene or segment within a video. Each frame includes its narration text, generated image/video prompt, media paths (audio, image, video), and other frame-specific parameters. [pixelle_video/pipelines/standard.py:32-37]()

### StoryboardConfig
Configuration settings applied to the entire video generation process, such as template choice, BGM, and output path. [pixelle_video/pipelines/standard.py:32-37]()

## Pipeline Terminology

### LinearVideoPipeline
An abstract base class defining the common structure and lifecycle for video generation pipelines using the Template Method Pattern. Concrete pipelines like `StandardPipeline` extend this class. [pixelle_video/pipelines/linear.py:29-30]()

### StandardPipeline
The default video generation pipeline. It takes a topic or a fixed script, generates narrations, image/video prompts, synthesizes audio, generates media, composes frames, and finally concatenates them into a video. [pixelle_video/pipelines/standard.py:55-74]()

#### Pipeline Stages
The `StandardPipeline` executes through several distinct stages:
1.  **`setup_environment`**: Initializes the task directory and determines output paths. [pixelle_video/pipelines/standard.py:78-105]()
2.  **`generate_content`**: Generates narrations from a topic using an LLM or splits a fixed script. [pixelle_video/pipelines/standard.py:107-130]()
3.  **`determine_title`**: Generates or uses a user-provided video title. [pixelle_video/pipelines/standard.py:132-153]()
4.  **`plan_visuals`**: Generates image or video prompts based on narrations and the selected template type. [pixelle_video/pipelines/standard.py:155-180]()
5.  **`process_frames`**: Iterates through each `StoryboardFrame`, performing TTS, media generation (image/video), HTML rendering, and segment creation. [pixelle_video/pipelines/linear.py:170-171]()
6.  **`post_production`**: Concatenates all video segments, adds background music, and applies any final video effects. [pixelle_video/pipelines/linear.py:172-173]()

### PipelineContext
An object passed through the pipeline stages, holding all relevant data and state for the current video generation task, such as input text, narrations, task directory, and progress callback. [pixelle_video/pipelines/linear.py:30]()

## Service Names

### LLM Service
Responsible for interacting with Large Language Models (LLMs) to generate video titles, narrations from topics, and image/video prompts. Configured via `LLMConfig`. [pixelle_video/config/schema.py:22-26]()

### TTS Service
Handles Text-to-Speech synthesis. It can operate in `local` mode (using Edge TTS) or `comfyui` mode (using ComfyUI workflows). Configured via `TTSSubConfig`. [pixelle_video/config/schema.py:40-51]()

### ComfyUI Service
Manages interactions with ComfyUI instances, either self-hosted or via RunningHub. It orchestrates image and video generation workflows. Configured via `ComfyUIConfig`. [pixelle_video/config/schema.py:71-80]()

### HTMLFrameGenerator
A service that renders HTML templates into static image frames using a headless browser (Playwright). It supports variable substitution within templates. [pixelle_video/services/frame_html.py:39-54]()

### VideoService
Utilizes FFmpeg to perform video processing operations such as concatenating video segments, merging audio, adding background music, and applying overlays. [pixelle_video/pipelines/standard.py:50]()

## Template System

### HTML Templates
HTML files that define the visual layout and design of each video frame. They are located in the `templates/` directory, grouped by resolution (e.g., `templates/1080x1920/`). [docs/en/user-guide/templates.md:304-316]()

### Template Naming Convention
Templates are named with a prefix indicating their type: [docs/en/user-guide/templates.md:285-302]()
-   **`static_*.html`**: Static templates that do not require AI-generated media. They render pure text styles. [docs/en/user-guide/templates.md:287-290]()
-   **`image_*.html`**: Image templates that use AI-generated images as backgrounds. They invoke ComfyUI image generation workflows. [docs/en/user-guide/templates.md:292-295]()
-   **`video_*.html`**: Video templates that use AI-generated video clips as backgrounds. They invoke ComfyUI video generation workflows. [docs/en/user-guide/templates.md:297-300]()

### Template Variables (Jinja2 DSL)
HTML templates support Jinja2-like variables for dynamic content: [docs/en/user-guide/templates.md:330-335]()
-   `{{ title }}`: The video title.
-   `{{ text }}`: The narration text for the current frame.
-   `{{ image }}`: The path to the generated image for the current frame (if applicable).

### Custom Template Parameters
Templates can define custom parameters using a specific DSL within comments or meta tags, allowing for dynamic configuration from the UI. The `HTMLFrameGenerator` parses these. [pixelle_video/services/frame_html.py:173-194]()
Example syntax: `{{param:type=default}}`
-   `param`: The name of the parameter.
-   `type`: The data type (e.g., `text`, `number`, `color`, `bool`).
-   `default`: The default value.

## ComfyUI Workflow System

### ComfyUI Workflows
JSON files representing a graph of nodes for image or video generation within ComfyUI. These workflows are executed by the `ComfyUI Service`. [web/i18n/locales/en_US.json:47-51]()

### Workflow Types
-   **Image Workflows**: Used by `image_*.html` templates to generate static images for frames. [web/i18n/locales/en_US.json:47-49]()
-   **Video Workflows**: Used by `video_*.html` templates to generate short video clips for frames. [web/i18n/locales/en_US.json:50-51]()
-   **TTS Workflows**: Used for Text-to-Speech generation when `tts.inference_mode` is set to `comfyui`. [pixelle_video/config/schema.py:40-41]()

### Workflow Execution Routing
Workflows can be executed in two modes:
-   **`selfhost`**: The workflow is executed on a locally running ComfyUI instance. Workflows are placed in `workflows/selfhost/`. [web/i18n/locales/en_US.json:49]()
-   **`runninghub`**: The workflow is sent to a remote ComfyUI instance managed by RunningHub. Workflows are placed in `workflows/runninghub/`. [web/i18n/locales/en_US.json:49]()

## Configuration Keys

### `config.yaml`
The primary configuration file for Pixelle-Video. It defines settings for LLM, ComfyUI, templates, and other services. [pixelle_video/config/schema.py:15-17]()

### `LLMConfig`
-   `api_key`: API key for the LLM service. [pixelle_video/config/schema.py:23]()
-   `base_url`: Base URL for the LLM API endpoint. [pixelle_video/config/schema.py:24]()
-   `model`: The specific LLM model to use (e.g., GPT, Qwen). [pixelle_video/config/schema.py:25]()

### `ComfyUIConfig`
-   `comfyui_url`: URL of the ComfyUI server. [pixelle_video/config/schema.py:73]()
-   `comfyui_api_key`: API key for ComfyUI (optional). [pixelle_video/config/schema.py:74]()
-   `runninghub_api_key`: API key for RunningHub (optional). [pixelle_video/config/schema.py:75]()
-   `runninghub_concurrent_limit`: Maximum concurrent executions on RunningHub. [pixelle_video/config/schema.py:76]()
-   `runninghub_instance_type`: Instance type for RunningHub (e.g., 'plus' for 48GB VRAM). [pixelle_video/config/schema.py:77]()
-   `tts`: Sub-configuration for TTS. [pixelle_video/config/schema.py:78]()
-   `image`: Sub-configuration for image generation. [pixelle_video/config/schema.py:79]()
-   `video`: Sub-configuration for video generation. [pixelle_video/config/schema.py:80]()

### `TTSSubConfig`
-   `inference_mode`: Specifies whether to use `local` (Edge TTS) or `comfyui` for TTS. [pixelle_video/config/schema.py:41]()
-   `local`: Configuration for local Edge TTS (voice, speed). [pixelle_video/config/schema.py:42]()
-   `comfyui`: Configuration for ComfyUI-based TTS (default workflow). [pixelle_video/config/schema.py:43]()

### `ImageSubConfig`
-   `default_workflow`: The default ComfyUI workflow for image generation. [pixelle_video/config/schema.py:55]()
-   `prompt_prefix`: A prefix automatically added to all image generation prompts to control style. [pixelle_video/config/schema.py:56-59]()

### `VideoSubConfig`
-   `default_workflow`: The default ComfyUI workflow for video generation. [pixelle_video/config/schema.py:64]()
-   `prompt_prefix`: A prefix automatically added to all video generation prompts. [pixelle_video/config/schema.py:65-68]()

### `TemplateConfig`
-   `default_template`: The default HTML template to use for video frames. [pixelle_video/config/schema.py:86-89]()

## Workflow Diagram: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[User Input: Topic/Script] --> B{Video Generation Request}
        B --> C[Desired Visual Style]
        B --> D[Desired Voice]
        B --> E[Desired BGM]
        C --> F[Template Choice]
        C --> G[Image/Video Generation Style]
    end

    subgraph "Code Entity Space"
        subgraph "Configuration & Models"
            CM[config.yaml]
            LLMC(LLMConfig)
            CUC(ComfyUIConfig)
            TTSC(TTSSubConfig)
            ISC(ImageSubConfig)
VSC(VideoSubConfig)
            TC(TemplateConfig)
            SB(Storyboard)
            SBF(StoryboardFrame)
        end

        subgraph "Services"
            LLMS(LLM Service)
            TTSS(TTS Service)
            CUS(ComfyUI Service)
            HFG(HTMLFrameGenerator)
            VS(VideoService)
        end

        subgraph "Pipelines"
            LVP(LinearVideoPipeline)
            SP(StandardPipeline)
        end

        B --> SP
        SP --> LLMS
        SP --> TTSS
        SP --> CUS
        SP --> HFG
        SP --> VS

        CM --> LLMC
        CM --> CUC
        CM --> TC
        CUC --> TTSC
        CUC --> ISC
        CUC --> VSC

        LLMC --> LLMS
        TTSC --> TTSS
        ISC --> CUS
        VSC --> CUS
        TC --> HFG

        SP -- "Generates" --> SB
        SB -- "Contains" --> SBF
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#fcf,stroke:#333,stroke-width:2px
    style D fill:#fcf,stroke:#333,stroke-width:2px
    style E fill:#fcf,stroke:#333,stroke-width:2px
    style F fill:#fcf,stroke:#333,stroke-width:2px
    style G fill:#fcf,stroke:#333,stroke-width:2px

    style CM fill:#afa,stroke:#333,stroke-width:2px
    style LLMC fill:#afa,stroke:#333,stroke-width:2px
    style CUC fill:#afa,stroke:#333,stroke-width:2px
    style TTSC fill:#afa,stroke:#333,stroke-width:2px
    style ISC fill:#afa,stroke:#333,stroke-width:2px
    style VSC fill:#afa,stroke:#333,stroke-width:2px
    style TC fill:#afa,stroke:#333,stroke-width:2px
    style SB fill:#add8e6,stroke:#333,stroke-width:2px
    style SBF fill:#add8e6,stroke:#333,stroke-width:2px

    style LLMS fill:#ffc,stroke:#333,stroke-width:2px
    style TTSS fill:#ffc,stroke:#333,stroke-width:2px
    style CUS fill:#ffc,stroke:#333,stroke-width:2px
    style HFG fill:#ffc,stroke:#333,stroke-width:2px
    style VS fill:#ffc,stroke:#333,stroke-width:2px

    style LVP fill:#e0e0e0,stroke:#333,stroke-width:2px
    style SP fill:#e0e0e0,stroke:#333,stroke-width:2px
```
Sources:
- [README.md:1-2]()
- [pixelle_video/pipelines/standard.py:32-37]()
- [pixelle_video/pipelines/linear.py:29-30]()
- [pixelle_video/pipelines/standard.py:55-74]()
- [pixelle_video/pipelines/standard.py:78-105]()
- [pixelle_video/pipelines/standard.py:107-130]()
- [pixelle_video/pipelines/standard.py:132-153]()
- [pixelle_video/pipelines/standard.py:155-180]()
- [pixelle_video/pipelines/linear.py:170-171]()
- [pixelle_video/pipelines/linear.py:172-173]()
- [pixelle_video/pipelines/linear.py:30]()
- [pixelle_video/config/schema.py:22-26]()
- [pixelle_video/config/schema.py:40-51]()
- [pixelle_video/config/schema.py:71-80]()
- [pixelle_video/services/frame_html.py:39-54]()
- [pixelle_video/pipelines/standard.py:50]()
- [docs/en/user-guide/templates.md:304-316]()
- [docs/en/user-guide/templates.md:285-302]()
- [docs/en/user-guide/templates.md:287-290]()
- [docs/en/user-guide/templates.md:292-295]()
- [docs/en/user-guide/templates.md:297-300]()
- [docs/en/user-guide/templates.md:330-335]()
- [pixelle_video/services/frame_html.py:173-194]()
- [web/i18n/locales/en_US.json:47-51]()
- [web/i18n/locales/en_US.json:47-49]()
- [web/i18n/locales/en_US.json:50-51]()
- [pixelle_video/config/schema.py:40-41]()
- [web/i18n/locales/en_US.json:49]()
- [pixelle_video/config/schema.py:15-17]()
- [pixelle_video/config/schema.py:23]()
- [pixelle_video/config/schema.py:24]()
- [pixelle_video/config/schema.py:25]()
- [pixelle_video/config/schema.py:73]()
- [pixelle_video/config/schema.py:74]()
- [pixelle_video/config/schema.py:75]()
- [pixelle_video/config/schema.py:76]()
- [pixelle_video/config/schema.py:77]()
- [pixelle_video/config/schema.py:78]()
- [pixelle_video/config/schema.py:79]()
- [pixelle_video/config/schema.py:80]()
- [pixelle_video/config/schema.py:41]()
- [pixelle_video/config/schema.py:42]()
- [pixelle_video/config/schema.py:43]()
- [pixelle_video/config/schema.py:55]()
- [pixelle_video/config/schema.py:56-59]()
- [pixelle_video/config/schema.py:64]()
- [pixelle_video/config/schema.py:65-68]()
- [pixelle_video/config/schema.py:86-89]()

## Template Naming and Type Resolution

```mermaid
graph TD
    subgraph "Template File System"
        TDIR["templates/"] --> T1080x1920["templates/1080x1920/"]
        T1080x1920 --> SDEF["static_default.html"]
        T1080x1920 --> IBOOK["image_book.html"]
        T1080x1920 --> VDEF["video_default.html"]
        TDIR --> T1920x1080["templates/1920x1080/"]
        T1920x1080 --> IFILM["image_film.html"]
        TDIR --> T1080x1080["templates/1080x1080/"]
        T1080x1080 --> IMIN["image_minimal_framed.html"]
    end

    subgraph "Code Logic"
        GETT["get_template_type(template_name)"]
        PTN["parse_template_size(template_path)"]
        SP["StandardPipeline.plan_visuals()"]
        HFG["HTMLFrameGenerator.__init__()"]
    end

    SDEF -- "Prefix 'static_'" --> GETT
    IBOOK -- "Prefix 'image_'" --> GETT
    VDEF -- "Prefix 'video_'" --> GETT
    IFILM -- "Prefix 'image_'" --> GETT
    IMIN -- "Prefix 'image_'" --> GETT

    GETT -- "Returns 'static'" --> SP
    GETT -- "Returns 'image'" --> SP
    GETT -- "Returns 'video'" --> SP

    T1080x1920 -- "Path '1080x1920/default.html'" --> PTN
    PTN -- "Returns (1080, 1920)" --> HFG

    SP -- "Checks template_type" --> "Template Requires Media?"
    "Template Requires Media?" -- "Yes (image/video)" --> "Generate Image/Video Prompts"
    "Template Requires Media?" -- "No (static)" --> "Skip Media Generation"

    style SDEF fill:#f9f,stroke:#333,stroke-width:2px
    style IBOOK fill:#f9f,stroke:#333,stroke-width:2px
    style VDEF fill:#f9f,stroke:#333,stroke-width:2px
    style IFILM fill:#f9f,stroke:#333,stroke-width:2px
    style IMIN fill:#f9f,stroke:#333,stroke-width:2px

    style GETT fill:#ccf,stroke:#333,stroke-width:2px
    style PTN fill:#ccf,stroke:#333,stroke-width:2px
    style SP fill:#e0e0e0,stroke:#333,stroke-width:2px
    style HFG fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
- [docs/en/user-guide/templates.md:285-302]()
- [pixelle_video/utils/template_util.py]()
- [pixelle_video/services/frame_html.py:69-71]()
- [pixelle_video/pipelines/standard.py:159-161]()
- [templates/1080x1920/image_excerpt.html]()
- [templates/1080x1920/image_life_insights_light.html]()
- [templates/1080x1920/image_health_preservation.html]()
- [templates/1920x1080/image_book.html]()