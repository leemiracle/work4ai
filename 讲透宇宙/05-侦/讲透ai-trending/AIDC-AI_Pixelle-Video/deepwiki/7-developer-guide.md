<!-- source: DeepWiki mcp.deepwiki.com · repo AIDC-AI/Pixelle-Video · page 7 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/dependencies.py](api/dependencies.py)
- [pixelle_video/__init__.py](pixelle_video/__init__.py)
- [pixelle_video/pipelines/__init__.py](pixelle_video/pipelines/__init__.py)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)
- [pixelle_video/utils/__init__.py](pixelle_video/utils/__init__.py)

</details>



This document provides guidance for developers who want to extend or customize Pixelle-Video. It covers the system's extension points, core abstractions, and development workflows.

**Scope**: This page focuses on architectural understanding and extension mechanisms. For specific topics, see:
- Project file organization → [Project Structure](#7.1)
- Creating custom video generation workflows → [Creating Custom Pipelines](#7.2)
- Designing HTML frame templates → [Creating Custom Templates](#7.3)
- Integrating ComfyUI workflows → [Creating Custom ComfyUI Workflows](#7.4)
- Adding new AI service providers → [Service Integration](#7.5)
- Development environment setup → [Testing and Development Workflow](#7.6)

---

## Key Extension Points

Pixelle-Video provides four primary extension mechanisms:

| Extension Point | Base Class/Interface | Primary Use Case | Complexity |
|-----------------|---------------------|------------------|------------|
| **Pipelines** | `BasePipeline` | Custom video generation workflows | Medium |
| **Templates** | HTML + Jinja2 | Custom frame layouts and styles | Low |
| **Workflows** | ComfyUI JSON | Custom media generation models | Medium |
| **Services** | `ComfyBaseService` | New AI provider integrations | High |

Sources: [pixelle_video/pipelines/base.py:20-33](), [pixelle_video/services/comfy_base_service.py:32-47]()

---

## Developer Architecture Overview

### System Layers from Developer Perspective

```mermaid
graph TB
    subgraph "Extension Points"
        CustomPipe["CustomPipeline<br/>(Inherit BasePipeline)"]
        CustomTemplate["HTML Template<br/>(Jinja2 + Meta Tags)"]
        CustomWorkflow["ComfyUI Workflow<br/>(JSON Configuration)"]
        CustomService["Custom Service<br/>(Inherit ComfyBaseService)"]
    end
    
    subgraph "Core Framework"
        PixelleVideoCore["PixelleVideoCore<br/>service.py"]
        BasePipeline["BasePipeline<br/>pipelines/base.py"]
        
        subgraph "Services"
            LLMService["LLMService<br/>services/llm_service.py"]
            TTSService["TTSService<br/>services/tts_service.py"]
            MediaService["MediaService<br/>services/media.py"]
            VideoService["VideoService<br/>services/video.py"]
            FrameProcessor["FrameProcessor<br/>services/frame_processor.py"]
        end
        
        subgraph "Data Models"
            Storyboard["Storyboard<br/>models/storyboard.py"]
            StoryboardFrame["StoryboardFrame"]
            StoryboardConfig["StoryboardConfig"]
        end
        
        subgraph "Utilities"
            ContentGen["content_generators.py<br/>Pure Functions"]
            TemplateUtil["template_util.py<br/>Template Resolution"]
            OSUtil["os_util.py<br/>Path Management"]
        end
    end
    
    subgraph "Configuration"
        ConfigManager["ConfigManager<br/>config.py<br/>Singleton Pattern"]
        ConfigYAML["config.yaml<br/>User Settings"]
    end
    
    CustomPipe --> BasePipeline
    CustomService --> MediaService
    
    PixelleVideoCore --> LLMService
    PixelleVideoCore --> TTSService
    PixelleVideoCore --> MediaService
    PixelleVideoCore --> VideoService
    PixelleVideoCore --> FrameProcessor
    PixelleVideoCore --> BasePipeline
    
    BasePipeline --> LLMService
    BasePipeline --> TTSService
    BasePipeline --> MediaService
    BasePipeline --> VideoService
    
    FrameProcessor --> Storyboard
    FrameProcessor --> StoryboardFrame
    
    BasePipeline --> ContentGen
    FrameProcessor --> TemplateUtil
    FrameProcessor --> CustomTemplate
    
    MediaService --> CustomWorkflow
    
    ConfigManager --> ConfigYAML
    LLMService --> ConfigManager
    TTSService --> ConfigManager
    MediaService --> ConfigManager
```

**Key Observations**:
- `PixelleVideoCore` [pixelle_video/service.py]() is a singleton service container with lazy initialization.
- `BasePipeline` [pixelle_video/pipelines/base.py]() defines the `__call__(text, **kwargs)` interface.
- Services are dependency-injected via `self.core` in pipeline constructors.
- `Storyboard`, `StoryboardFrame`, `StoryboardConfig` [pixelle_video/models/storyboard.py]() use Pydantic for validation.
- `ComfyKit` [comfykit package]() is lazily initialized per-core instance with hot-reload on config changes.
- Utilities in `pixelle_video/utils/` are pure functions (no state).

Sources: [pixelle_video/service.py](), [pixelle_video/pipelines/base.py](), [pixelle_video/models/storyboard.py](), [pixelle_video/utils/content_generators.py]()

---

## Core Abstractions

### PixelleVideoCore - Service Container

The `PixelleVideoCore` class [pixelle_video/service.py]() is the central service container:

```mermaid
graph LR
    Init["await core.initialize()"]
    Core["PixelleVideoCore<br/>service.py"]
    
    Init --> Core
    
    Core --> LLM["self.llm<br/>LLMService"]
    Core --> TTS["self.tts<br/>TTSService"]
    Core --> Media["self.media<br/>MediaService"]
    Core --> Video["self.video<br/>VideoService"]
    Core --> FrameProc["self.frame_processor<br/>FrameProcessor"]
    Core --> Kit["self._comfykit<br/>ComfyKit (lazy)"]
    Core --> Pipelines["self.pipelines<br/>Dict[str, BasePipeline]"]
```

**Key Methods**:
- `async initialize()` - Initializes services and creates pipeline instances.
- `async generate_video(text, pipeline, **kwargs)` - Entry point, delegates to `self.pipelines[pipeline]`.
- `async _get_or_create_comfykit()` - Lazy `ComfyKit` initialization with config hot-reload.
- `async cleanup()` - Closes `ComfyKit` connections.

**Pipeline Registration**:
Pipelines are instantiated in `initialize()` [pixelle_video/service.py:100-103]():
```python
self.pipelines = {
    "standard": StandardPipeline(self),
    "asset_based": AssetBasedPipeline(self),
}
```

**Dynamic Extension**:
```python
from my_module import MyPipeline
pixelle_video.pipelines["my_pipeline"] = MyPipeline(pixelle_video)
```

Sources: [pixelle_video/service.py](), [pixelle_video/pipelines/standard.py](), [pixelle_video/pipelines/asset_based.py]()

---

### BasePipeline - Workflow Abstraction

`BasePipeline` [pixelle_video/pipelines/base.py]() defines the abstract interface for video generation workflows:

```mermaid
classDiagram
    class BasePipeline {
        <<abstract>>
        +core PixelleVideoCore
        +llm LLMService
        +tts TTSService
        +media MediaService
        +video VideoService
        +__call__(text, **kwargs) VideoGenerationResult
        #_report_progress(callback, event_type, progress, data)
    }
    
    class StandardPipeline {
        +__call__(text, mode, title, n_scenes, frame_template, ...)
        -_check_template_media_type(frame_template) str
    }
    
    class AssetBasedPipeline {
        +__call__(text, mode, assets, ...)
        -_analyze_assets(assets) List[str]
        -_match_narrations_to_assets(narrations, descriptions) List
    }
    
    BasePipeline <|-- StandardPipeline
    BasePipeline <|-- AssetBasedPipeline
```

**Abstract Contract**:
- Must implement `async __call__(self, text: str, **kwargs) -> VideoGenerationResult`.
- Services available via properties: `self.llm`, `self.tts`, `self.media`, `self.video`.
- Use `self._report_progress(callback, event_type, progress, data)` for progress updates.

**Minimal Implementation**:
```python
from pixelle_video.pipelines.base import BasePipeline
from pixelle_video.models.storyboard import VideoGenerationResult

class MinimalPipeline(BasePipeline):
    async def __call__(self, text: str, **kwargs):
        # 1. Generate audio
        audio_path = await self.tts(text)
        
        # 2. Create video from audio
        video_path = await self.video.create_video_from_audio(audio_path)
        
        # 3. Return result
        return VideoGenerationResult(
            video_path=video_path,
            duration=get_duration(audio_path)
        )
```

Sources: [pixelle_video/pipelines/base.py](), [pixelle_video/pipelines/standard.py](), [pixelle_video/pipelines/asset_based.py]()

---

### Data Models - State Management

The system uses Pydantic models for type-safe state management:

```mermaid
graph TB
    SB["Storyboard"]
    Config["StoryboardConfig"]
    Frame["StoryboardFrame"]
    Metadata["ContentMetadata"]
    
    SB --> Config
    SB --> Frame
    SB --> Metadata
    
    Config -.describes.-> Frame
    
    subgraph "StoryboardConfig Fields"
        TaskID["task_id: str"]
        NStory["n_storyboard: int"]
        VoiceID["voice_id: str"]
        ImageW["image_width: int"]
        ImageH["image_height: int"]
        Template["frame_template: str"]
    end
    
    subgraph "StoryboardFrame Fields"
        Index["index: int"]
        Narration["narration: str"]
        ImagePrompt["image_prompt: str"]
        AudioPath["audio_path: str"]
        ImagePath["image_path: str"]
        VideoPath["video_segment_path: str"]
        Duration["duration: float"]
    end
```

**Key Models**:

| Model | File | Purpose |
|-------|------|---------|
| `Storyboard` | `models/storyboard.py` | Root container for entire video state |
| `StoryboardConfig` | `models/storyboard.py` | Generation parameters |
| `StoryboardFrame` | `models/storyboard.py` | Individual scene state |
| `VideoGenerationResult` | `models/storyboard.py` | Final output metadata |
| `ProgressEvent` | `models/progress.py` | Real-time progress updates |

**State Flow**:
1. Pipeline creates `StoryboardConfig` with parameters.
2. Pipeline creates `Storyboard` with config.
3. Pipeline creates `StoryboardFrame` objects for each scene.
4. `FrameProcessor` enriches frames with generated assets.
5. Pipeline returns `VideoGenerationResult` with final video path.

Sources: [pixelle_video/models/storyboard.py]()

---

## Service Architecture

### Service Hierarchy

```mermaid
graph TB
    subgraph "Service Layer"
        LLM["LLMService<br/>Direct OpenAI SDK"]
        TTS["TTSService<br/>Edge-TTS + ComfyKit"]
        Media["MediaService<br/>ComfyKit"]
        Video["VideoService<br/>FFmpeg"]
        FrameProc["FrameProcessor<br/>Orchestrator"]
    end
    
    subgraph "Base Abstractions"
        ComfyBase["ComfyBaseService<br/>Base for ComfyUI services"]
    end
    
    subgraph "External Dependencies"
        OpenAI["OpenAI API"]
        EdgeTTS["Microsoft Edge TTS"]
        ComfyUI["ComfyUI API"]
        FFmpeg["FFmpeg CLI"]
    end
    
    TTS --> ComfyBase
    Media --> ComfyBase
    
    LLM --> OpenAI
    TTS --> EdgeTTS
    TTS --> ComfyUI
    Media --> ComfyUI
    Video --> FFmpeg
```

**Service Responsibilities**:

| Service | File | Primary Responsibility | Key Methods | External Dependency |
|---------|------|------------------------|-------------|---------------------|
| `LLMService` | [pixelle_video/services/llm_service.py]() | Text generation | `__call__(prompt, **kwargs)` | OpenAI SDK |
| `TTSService` | [pixelle_video/services/tts_service.py]() | Text-to-speech | `__call__(text, workflow, **kwargs)` | Edge-TTS / ComfyUI |
| `MediaService` | [pixelle_video/services/media.py]() | Image/video generation | `__call__(prompt, media_type, **kwargs)` | ComfyUI |
| `VideoService` | [pixelle_video/services/video.py]() | Video processing | `concat_videos()`, `add_background_music()` | FFmpeg |
| `FrameProcessor` | [pixelle_video/services/frame_processor.py]() | Frame orchestration | `__call__(storyboard, config)` | All services |
| `HTMLFrameGenerator` | [pixelle_video/services/frame_html.py]() | HTML rendering | `render_frame(template, context)` | html2image |

**Service Call Pattern**:
All services implement `async __call__()` for uniform invocation:

```python
# LLM: Generate text
narrations = await self.llm(
    prompt="Generate 5 narrations about cats",
    temperature=0.7,
    max_tokens=500
)

# TTS: Generate audio
audio_path = await self.tts(
    text="Hello world",
    workflow="selfhost/tts_edge.json",
    voice="zh-CN-YunjianNeural"
)

# Media: Generate image
result = await self.media(
    prompt="A beautiful cat",
    media_type="image",
    width=1024,
    height=1024
)

# Media: Generate video
result = await self.media(
    prompt="A cat running",
    media_type="video",
    width=1024,
    height=1024,
    duration=5.0
)
```

Sources: [pixelle_video/services/llm_service.py](), [pixelle_video/services/tts_service.py](), [pixelle_video/services/media.py](), [pixelle_video/services/video.py](), [pixelle_video/services/frame_processor.py]()

---

## Configuration System

### Configuration Resolution

```mermaid
graph LR
    YAML["config.yaml<br/>(root directory)"]
    Env["Environment Variables<br/>COMFYUI_BASE_URL<br/>RUNNINGHUB_API_KEY"]
    
    Loader["ConfigManager.load()<br/>config.py"]
    
    Schema["ConfigSchema<br/>(Pydantic BaseModel)"]
    
    Singleton["config_manager<br/>(module-level singleton)"]
    
    YAML --> Loader
    Env --> Loader
    
    Loader --> Schema
    Schema --> Singleton
    
    Core["PixelleVideoCore"]
    Services["LLMService<br/>TTSService<br/>MediaService"]
    
    Singleton --> Core
    Singleton --> Services
```

**Configuration Priority** (highest to lowest):
1. `config.yaml` in project root.
2. Environment variables (e.g., `COMFYUI_BASE_URL`, `RUNNINGHUB_API_KEY`).
3. Default values in `ConfigSchema` [pixelle_video/config.py]().

**Access Pattern**:
```python
from pixelle_video.config import config_manager

# Get full config object (Pydantic model)
config = config_manager.config

# Convert to dict
config_dict = config.to_dict()

# Access nested values with type safety
llm_provider = config.llm.provider  # Type: str
comfyui_url = config.comfyui.comfyui_url  # Type: str
```

**Key Configuration Sections**:

| Section | Key | Purpose |
|---------|-----|---------|
| `llm` | `provider`, `api_key`, `model` | LLM provider settings |
| `comfyui` | `comfyui_url`, `runninghub_api_key` | ComfyUI connection settings |
| `comfyui.tts` | `inference_mode`, `default_workflow` | TTS configuration |
| `comfyui.image` | `default_workflow` | Image generation settings |
| `template` | `default_template` | Default frame template |
| `video` | `bgm_volume`, `fps` | Video processing parameters |

**Environment Variable Overrides**:
- `COMFYUI_BASE_URL` → `config.comfyui.comfyui_url`
- `RUNNINGHUB_API_KEY` → `config.comfyui.runninghub_api_key`
- `PIXELLE_VIDEO_ROOT` → Used by resource path resolution [pixelle_video/utils/os_util.py]()

Sources: [pixelle_video/config.py](), [config.example.yaml](), [pixelle_video/utils/os_util.py]()

---

## Pipeline Execution Flow

### Standard Pipeline Code Path

```mermaid
flowchart TD
    Start["StandardPipeline.__call__()<br/>standard.py"]
    
    CheckMode{"mode parameter"}
    
    GenTitle["generate_title()<br/>content_generators.py"]
    
    GenNarr["generate_narrations_from_topic()<br/>content_generators.py<br/>Uses LLMService"]
    SplitScript["split_narration_script()<br/>content_generators.py<br/>Regex-based splitting"]
    
    CheckTemplate{"get_template_type()<br/>template_util.py"}
    
    GenImgPrompt["generate_image_prompts()<br/>content_generators.py<br/>Batched LLM calls (10/batch)"]
    GenVidPrompt["generate_video_prompts()<br/>content_generators.py<br/>Batched LLM calls (10/batch)"]
    SkipPrompt["No media generation<br/>(static template)"]
    
    CreateStoryboard["Create Storyboard<br/>Initialize StoryboardConfig<br/>Create StoryboardFrame list"]
    
    LoopStart["for frame in frames:"]
    
    FrameProc["await frame_processor(<br/>  frame,<br/>  template_path,<br/>  media_type<br/>)<br/>frame_processor.py"]
    
    FrameProcSub["1. TTS (TTSService)<br/>2. Media (MediaService)<br/>3. Render HTML (HTMLFrameGenerator)<br/>4. Create segment (VideoService)"]
    
    FrameProc --> FrameProcSub
    
    Concat["video.concat_videos(<br/>  [f.video_segment_path for f in frames]<br/>)<br/>Uses FFmpeg"]
    
    CheckBGM{"add_bgm?"}
    
    AddBGM["video.add_background_music(<br/>  final_video, bgm_path<br/>)"]
    
    Result["VideoGenerationResult(<br/>  video_path,<br/>  storyboard,<br/>  duration<br/>)"]
    
    Start --> CheckMode
    
    CheckMode -->|"'generate'"| GenNarr
    CheckMode -->|"'fixed'"| SplitScript
    
    GenNarr --> GenTitle
    SplitScript --> GenTitle
    
    GenTitle --> CheckTemplate
    
    CheckTemplate -->|"'image'"| GenImgPrompt
    CheckTemplate -->|"'video'"| GenVidPrompt
    CheckTemplate -->|"'static'"| SkipPrompt
    
    GenImgPrompt --> CreateStoryboard
    GenVidPrompt --> CreateStoryboard
    SkipPrompt --> CreateStoryboard
    
    CreateStoryboard --> LoopStart
    
    LoopStart --> FrameProc
    
    FrameProcSub --> LoopStart
    
    LoopStart -->|"all frames done"| Concat
    
    Concat --> CheckBGM
    
    CheckBGM -->|"True"| AddBGM
    CheckBGM -->|"False"| Result
    
    AddBGM --> Result
```

**Critical Decision Points**:
1. **Mode Selection** (`generate` vs `fixed`): Calls `generate_narrations_from_topic()` or `split_narration_script()`.
2. **Template Type Detection**: Calls `get_template_type(template_name)` → returns `"static"`, `"image"`, or `"video"`.
3. **Prompt Generation Strategy**: Batches of 10 for efficiency when calling LLM.
4. **Frame Processing**: Sequential `await` for each frame (not parallel).

**Code Flow Mapping**:
- Pipeline coordination: [pixelle_video/pipelines/standard.py]()
- Content generation functions: [pixelle_video/utils/content_generators.py]()
- Template type detection: [pixelle_video/utils/template_util.py]()
- Frame-level processing: [pixelle_video/services/frame_processor.py]()
- Video assembly: [pixelle_video/services/video.py]()

Sources: [pixelle_video/pipelines/standard.py](), [pixelle_video/services/frame_processor.py](), [pixelle_video/utils/content_generators.py](), [pixelle_video/utils/template_util.py](), [pixelle_video/services/video.py]()

---

## Template System Architecture

### Template Resolution and Media Type Detection

```mermaid
graph TB
    TemplateReq["Template Name<br/>e.g., '1080x1920/image_default.html'"]
    
    GetResPath["get_resource_path(<br/>  'templates',<br/>  template_name<br/>)<br/>os_util.py"]
    
    CheckCustom{"File exists in<br/>data/templates/?"}
    
    DefaultPath["templates/{template}"]
    CustomPath["data/templates/{template}"]
    
    HTMLGen["HTMLFrameGenerator<br/>frame_html.py"]
    
    ParseMeta["parse_template()<br/>Reads <meta> tags<br/>video-width<br/>video-height<br/>media-width<br/>media-height"]
    
    TypeDetect["get_template_type(<br/>  template_name<br/>)<br/>template_util.py"]
    
    TypeResult["Returns:<br/>'static'<br/>'image'<br/>'video'"]
    
    TemplateReq --> GetResPath
    
    GetResPath --> CheckCustom
    
    CheckCustom -->|"Yes"| CustomPath
    CheckCustom -->|"No"| DefaultPath
    
    CustomPath --> HTMLGen
    DefaultPath --> HTMLGen
    
    HTMLGen --> ParseMeta
    
    TemplateReq --> TypeDetect
    TypeDetect --> TypeResult
```

**Template Naming Convention**:
Templates must follow the prefix-based naming pattern:
- `static_*.html`: Pure HTML/CSS, no AI media generation.
- `image_*.html`: Requires AI-generated image via `MediaService`.
- `video_*.html`: Requires AI-generated video via `MediaService`.

**Template Meta Tag Schema**:
```html
<!-- Video frame dimensions -->
<meta name="video-width" content="1080">
<meta name="video-height" content="1920">

<!-- Optional: specify different AI media dimensions -->
<meta name="media-width" content="1024">
<meta name="media-height" content="1024">
```

**Resolution Code Path**:
```python
# In pipelines/standard.py or frame_processor.py
from pixelle_video.utils.os_util import get_resource_path
from pixelle_video.utils.template_util import get_template_type

# Resolve path: data/templates/ > templates/
template_path = get_resource_path("templates", "1080x1920/image_default.html")

# Detect type from filename prefix
media_type = get_template_type("image_default.html")  # Returns "image"
```

**Type Detection Logic** [pixelle_video/utils/template_util.py:20-28]():
```python
def get_template_type(template_name: str) -> str:
    if template_name.startswith("static_"):
        return "static"
    elif template_name.startswith("image_"):
        return "image"
    elif template_name.startswith("video_"):
        return "video"
    else:
        return "static"  # Default fallback
```

Sources: [pixelle_video/utils/template_util.py](), [pixelle_video/utils/os_util.py](), [pixelle_video/services/frame_html.py]()

---

## ComfyUI Workflow Integration

### Workflow Resolution Path

```mermaid
graph TB
    WorkflowReq["Workflow Key<br/>e.g., 'selfhost/image_flux.json'"]
    
    GetDefault["_get_default_workflow()<br/>From config.comfyui.{service}.default_workflow"]
    
    ScanWF["_scan_workflows()<br/>Scans workflows/ and data/workflows/"]
    
    ResolveWF["_resolve_workflow(workflow_key)<br/>Returns workflow_info dict<br/>ComfyBaseService"]
    
    WorkflowInfo["workflow_info = {<br/>  'name': 'image_flux.json',<br/>  'source': 'selfhost',<br/>  'path': '/abs/path/to/workflow',<br/>  'key': 'selfhost/image_flux.json',<br/>  'workflow_id': '123' (optional)<br/>}"]
    
    CheckSource{"source ==<br/>'runninghub'?"}
    
    UseWorkflowID["Use workflow_info['workflow_id']<br/>for RunningHub API"]
    UseFilePath["Use workflow_info['path']<br/>for local ComfyUI"]
    
    GetKit["await core._get_or_create_comfykit()<br/>Lazy init + hot-reload"]
    
    Execute["await kit.execute(<br/>  workflow,<br/>  params<br/>)"]
    
    WorkflowReq --> ScanWF
    ScanWF --> ResolveWF
    ResolveWF --> WorkflowInfo
    
    WorkflowInfo --> CheckSource
    
    CheckSource -->|"Yes"| UseWorkflowID
    CheckSource -->|"No"| UseFilePath
    
    UseWorkflowID --> GetKit
    UseFilePath --> GetKit
    
    GetKit --> Execute
```

**Workflow Directory Structure**:
```
workflows/
├── selfhost/              # For self-hosted ComfyUI
│   ├── tts_edge.json
│   ├── image_flux.json
│   └── video_wan2.1.json
└── runninghub/            # For RunningHub cloud
    ├── image_flux.json    # Contains {"workflow_id": "123456", ...}
    └── video_fusionx.json

data/                   # User custom overrides (gitignored)
└── workflows/          # Custom workflows (same structure as workflows/)
    ├── selfhost/
    └── runninghub/
```

**Workflow Resolution Code** [pixelle_video/services/comfy_base_service.py:70-126]():

1. **Scan workflows** (`_scan_workflows()`):
   - Calls `list_resource_dirs("workflows")` to get all source directories.
   - For each source, calls `list_resource_files("workflows", source)` to get JSON files.
   - Filters by `WORKFLOW_PREFIX` (e.g., `"tts_"` for TTS service).
   - Parses each JSON to extract metadata (workflow_id for RunningHub).

2. **Resolve workflow** (`_resolve_workflow(workflow_key)`):
   - Looks up workflow by key (e.g., `"selfhost/image_flux.json"`).
   - Returns workflow info dict with path, source, and optional workflow_id.

3. **Execute workflow**:
```python
# In TTSService or MediaService
workflow_info = self._resolve_workflow(workflow)

# Get shared ComfyKit instance from core
kit = await self.core._get_or_create_comfykit()

# Route based on source
if workflow_info["source"] == "runninghub":
    result = await kit.execute(
        workflow_info["workflow_id"],  # RunningHub workflow ID
        params
    )
else:
    result = await kit.execute(
        workflow_info["path"],  # Local file path
        params
    )
```

**ComfyKit Instance Management** [pixelle_video/service.py:120-136]():
- `ComfyKit` is lazily initialized in `PixelleVideoCore._get_or_create_comfykit()`.
- Configuration is hot-reloaded: if config changes, old instance is closed and new one created.
- Instance is shared across all services for connection pooling.

Sources: [pixelle_video/services/comfy_base_service.py](), [pixelle_video/service.py](), [pixelle_video/services/tts_service.py](), [pixelle_video/services/media.py]()

---

## Development Workflow Essentials

### Entry Points and Development Commands

The project defines CLI entry points in [pyproject.toml]():

```toml
[project.scripts]
pixelle-video = "pixelle_video.cli:main"
pvideo = "pixelle_video.cli:main"
```

**CLI Implementation**: [pixelle_video/cli.py]() - Command-line interface with pipeline selection.

**Development Commands**:

| Task | Command | Notes |
|------|---------|-------|
| Install dependencies | `uv sync` | Install production dependencies |
| Install with dev tools | `uv sync --extra dev` | Add pytest, ruff |
| Run CLI | `uv run pixelle-video --help` | Entry point: [pixelle_video/cli.py]() |
| Run web UI | `uv run streamlit run web/app.py` | Port 8501, entry: [web/app.py]() |
| Run API server | `uv run python api/app.py` | Port 8000, entry: [api/app.py]() |
| Run tests | `uv run pytest` | Test directory: [tests/]() |
| Lint code | `uv run ruff check .` | Config: [pyproject.toml]() |
| Format code | `uv run ruff format .` | Auto-fix style issues |

**Package Structure**:
```
pixelle-video/
├── pyproject.toml          # Package metadata and entry points
├── uv.lock                 # Locked dependencies
├── pixelle_video/          # Main package
│   └── cli.py              # CLI entry point
├── web/
│   └── app.py              # Web UI entry point
├── api/
│   └── app.py              # API entry point
└── tests/                  # Test suite
```

**Environment Setup**:
```bash
# Clone repository
git clone https://github.com/AIDC-AI/Pixelle-Video.git
cd Pixelle-Video

# Install dependencies
uv sync --extra dev

# Copy example config
cp config.example.yaml config.yaml

# Edit config (add API keys)
vim config.yaml
```

Sources: [pyproject.toml](), [pixelle_video/cli.py](), [web/app.py](), [api/app.py]()

---

### Dependency Management

**Core Dependencies** [pyproject.toml]():

| Category | Package | Version | Purpose | Key Usage |
|----------|---------|---------|---------|-----------|
| **LLM** | `openai` | `>=2.6.0` | OpenAI SDK | [pixelle_video/services/llm_service.py]() |
| **TTS** | `edge-tts` | `==7.2.1` | Microsoft Edge TTS | [pixelle_video/utils/tts_util.py]() |
| **Media** | `comfykit` | `>=0.1.11` | ComfyUI workflows | [pixelle_video/services/media.py](), [pixelle_video/services/tts_service.py]() |
| **Video** | `ffmpeg-python` | `>=0.2.0` | FFmpeg wrapper | [pixelle_video/services/video.py]() |
| **Templates** | `html2image` | `>=2.0.7` | HTML rendering | [pixelle_video/services/frame_html.py]() |
| **Web UI** | `streamlit` | `>=1.40.0` | Web interface | [web/app.py]() |
| **REST API** | `fastapi` | `>=0.115.0` | API framework | [api/app.py]() |
| **Data** | `pydantic` | `>=2.0.0` | Validation | [pixelle_video/models/storyboard.py]() |
| **HTTP** | `httpx` | `>=0.28.1` | Async HTTP client | Various services |
| **Logging** | `loguru` | `>=0.7.0` | Structured logging | All modules |

**Development Dependencies**:
```toml
[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",           # Testing framework
    "pytest-asyncio>=0.23.0",  # Async test support
    "ruff>=0.6.0",             # Linter and formatter
]
```

**External System Requirements**:
- **FFmpeg**: Must be installed and in PATH for video processing.
- **Chromium**: Required by html2image for HTML rendering (auto-installed on first run).
- **Python**: 3.11 or higher (specified in `requires-python`).

Sources: [pyproject.toml](), [README.md]()

---

### Project Structure Quick Reference

**Core Package Structure**:
```
pixelle_video/
├── __init__.py         # Package exports
├── cli.py              # CLI entry point: main()
├── config.py           # ConfigManager singleton
├── service.py          # PixelleVideoCore
├── tts_voices.py       # Edge TTS voice mappings
│
├── models/             # Pydantic data models
│   ├── __init__.py
│   ├── storyboard.py   # Storyboard, StoryboardFrame, StoryboardConfig
│   ├── progress.py     # ProgressEvent
│   └── media.py        # MediaResult
│
├── pipelines/          # Video generation workflows
│   ├── __init__.py
│   ├── base.py         # BasePipeline (abstract)
│   ├── standard.py     # StandardPipeline (main workflow)
│   └── asset_based.py  # AssetBasedPipeline (user assets)
│
├── services/           # AI and processing services
│   ├── __init__.py
│   ├── comfy_base_service.py  # Base class for ComfyUI services
│   ├── llm_service.py         # LLMService (OpenAI SDK)
│   ├── tts_service.py         # TTSService (Edge-TTS + ComfyUI)
│   ├── media.py               # MediaService (image/video via ComfyUI)
│   ├── video.py               # VideoService (FFmpeg operations)
│   ├── frame_processor.py     # FrameProcessor (per-frame orchestration)
│   └── frame_html.py          # HTMLFrameGenerator (HTML rendering)
│
├── utils/              # Pure utility functions
│   ├── __init__.py
│   ├── content_generators.py  # LLM-based content generation
│   ├── template_util.py       # Template resolution and type detection
│   ├── tts_util.py            # Edge TTS helpers
│   └── os_util.py             # Path resolution and resource management
│
└── prompts/            # LLM prompt templates
    └── *.json          # Structured prompts for narration, title, etc.
```

**Resource Directories**:
```
templates/              # Built-in HTML templates
├── 1080x1920/         # Vertical (TikTok, Instagram Stories)
│   ├── static_*.html
│   ├── image_*.html
│   └── video_*.html
└── 1920x1080/         # Horizontal (YouTube)

workflows/              # Built-in ComfyUI workflows
├── selfhost/          # For local ComfyUI
│   ├── tts_*.json
│   ├── image_*.json
│   └── video_*.json
└── runninghub/        # For RunningHub cloud
    └── *.json

data/                   # User custom overrides (gitignored)
├── templates/         # Custom templates (overrides templates/)
├── workflows/         # Custom workflows (overrides workflows/)
└── bgm/               # Custom background music

output/                 # Generated videos (gitignored)
└── {task_id}/         # Per-task output directory
    ├── frames/        # Intermediate frame files
    ├── final.mp4      # Final video
    └── metadata.json  # Generation metadata
```

**Interface Entry Points**:
```
web/                    # Streamlit web UI
├── app.py             # Main entry: st.run
├── i18n.py            # Internationalization
└── state/
    └── session.py     # Session state management

api/                    # FastAPI REST API
├── app.py             # Main entry: uvicorn
├── dependencies.py    # Dependency injection
└── routers/           # API route handlers
    ├── llm.py
    ├── tts.py
    ├── image.py
    └── video.py
```

**Configuration Files**:
```
config.yaml            # User configuration (gitignored)
config.example.yaml    # Example configuration
pyproject.toml         # Package metadata, dependencies, entry points
uv.lock                # Locked dependencies
```

For detailed explanation of each component, see [Project Structure](#7.1).

Sources: Repository directory structure, [pixelle_video/__init__.py](), [web/app.py](), [api/app.py]()

---

## Quick Start for Extension

### Adding a Custom Pipeline

**1. Create Pipeline Class** (inherit from `BasePipeline`):
```python
# my_pipeline.py
from pixelle_video.pipelines.base import BasePipeline
from pixelle_video.models.storyboard import VideoGenerationResult
from typing import Optional, Callable

class MyPipeline(BasePipeline):
    """Custom pipeline that processes text in a unique way"""
    
    async def __call__(
        self,
        text: str,
        n_scenes: int = 5,
        progress_callback: Optional[Callable] = None,
        **kwargs
    ) -> VideoGenerationResult:
        # Report progress
        self._report_progress(progress_callback, "processing_input", 0.1)
        
        # Your custom content processing
        narrations = self._split_text_custom(text, n_scenes)
        
        # Process each scene
        audio_paths = []
        for i, narration in enumerate(narrations):
            # Generate audio using inherited TTS service
            audio = await self.tts(narration)
            audio_paths.append(audio)
            
            # Report progress
            progress = 0.1 + (i + 1) / len(narrations) * 0.8
            self._report_progress(progress_callback, "generating_audio", progress)
        
        # Concatenate audio files
        final_video = await self.video.create_video_from_audio_list(audio_paths)
        
        # Report completion
        self._report_progress(progress_callback, "completed", 1.0)
        
        return VideoGenerationResult(
            video_path=final_video,
            duration=sum(get_duration(a) for a in audio_paths)
        )
    
    def _split_text_custom(self, text: str, n: int) -> list[str]:
        # Your custom splitting logic
        words = text.split()
        chunk_size = len(words) // n
        return [' '.join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]
```

**2. Register Pipeline** (in your application code):
```python
from pixelle_video.service import PixelleVideoCore
from my_pipeline import MyPipeline

# Initialize core
core = PixelleVideoCore()
await core.initialize()

# Register custom pipeline
core.pipelines["my_pipeline"] = MyPipeline(core)

# Use it
result = await core.generate_video(
    text="Your content here",
    pipeline="my_pipeline",
    n_scenes=7
)
```

**3. Alternative: Modify service.py** (if you want it built-in):
Edit [pixelle_video/service.py:100-103]() `initialize()` method:
```python
async def initialize(self):
    # ... existing initialization ...
    
    # Register custom pipeline
    from my_pipeline import MyPipeline
    self.pipelines["my_pipeline"] = MyPipeline(self)
```

**Key Concepts**:
- Inherit from `BasePipeline` [pixelle_video/pipelines/base.py]().
- Implement `async __call__(text, **kwargs) -> VideoGenerationResult`.
- Access services via `self.llm`, `self.tts`, `self.media`, `self.video`.
- Use `self._report_progress(callback, event_type, progress)` for progress updates.
- Return `VideoGenerationResult` from `models/storyboard.py`.

For detailed pipeline development, see [Creating Custom Pipelines](#7.2).

Sources: [pixelle_video/pipelines/base.py](), [pixelle_video/pipelines/standard.py](), [pixelle_video/service.py]()

---

### Adding a Custom Template

**1. Create HTML Template File**:

Place in `data/templates/1080x1920/image_my_template.html`:
```html
<!DOCTYPE html>
<html>
<head>
    <!-- Required meta tags for frame dimensions -->
    <meta name="video-width" content="1080">
    <meta name="video-height" content="1920">
    
    <!-- Optional: specify different AI media dimensions -->
    <meta name="media-width" content="1024">
    <meta name="media-height" content="1024">
    
    <style>
        body {
            margin: 0;
            width: 1080px;
            height: 1920px;
            overflow: hidden;
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        
        .container {
            width: 100%;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            padding: 60px;
            box-sizing: border-box;
        }
        
        .media {
            width: 900px;
            height: 900px;
            border-radius: 20px;
            object-fit: cover;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        
        .text {
            margin-top: 40px;
            font-size: 48px;
            color: white;
            text-align: center;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- AI-generated image will be inserted here -->
        <img class="media" src="{{ image }}" alt="Generated Image">
        
        <!-- Narration text -->
        <div class="text">{{ text }}</div>
    </div>
</body>
</html>
```

**2. Use Template in Pipeline**:
```python
result = await pixelle_video.generate_video(
    text="Your content",
    pipeline="standard",
    mode="generate",
    frame_template="1080x1920/image_my_template.html"
)
```

**Template Naming Requirements**:
- **Prefix**: Must start with `static_`, `image_`, or `video_` to indicate media type.
- **Location**: Place in `data/templates/{aspect_ratio}/` for custom templates.
- **Fallback**: System templates in `templates/{aspect_ratio}/` are used if custom not found.

**Template Context Variables** (available in Jinja2):
- `{{ title }}` - Video title (string).
- `{{ text }}` - Current frame narration text (string).
- `{{ image }}` - Path to AI-generated image (string, for image templates).
- `{{ video }}` - Path to AI-generated video (string, for video templates).
- Custom parameters defined in template (see [Creating Custom Templates](#7.3)).

**Meta Tag Reference**:
- `video-width`, `video-height`: Output frame dimensions.
- `media-width`, `media-height`: AI media generation dimensions (optional).
- Parsed by `HTMLFrameGenerator` [pixelle_video/services/frame_html.py]().

For detailed template development, see [Creating Custom Templates](#7.3).

Sources: [templates/](), [pixelle_video/services/frame_html.py](), [pixelle_video/utils/template_util.py]()

---

## Next Steps

- **[Project Structure](#7.1)**: Understand file organization.
- **[Creating Custom Pipelines](#7.2)**: Build custom workflows.
- **[Creating Custom Templates](#7.3)**: Design frame layouts.
- **[Creating Custom ComfyUI Workflows](#7.4)**: Integrate AI models.
- **[Service Integration](#7.5)**: Add new AI providers.
- **[Testing and Development Workflow](#7.6)**: Development best practices.

For architectural deep dives, see [Architecture](#3).

For deployment strategies, see [Deployment](#6).

---

