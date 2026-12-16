<!-- source: DeepWiki mcp.deepwiki.com · repo ATH-MaaS/Pixelle-Video · page 11 Glossary · fetched 2026-11-19 -->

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