<!-- source: DeepWiki mcp.deepwiki.com · repo AIDC-AI/Pixelle-Video · page 8 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/frame.py](api/routers/frame.py)
- [api/routers/resources.py](api/routers/resources.py)
- [api/routers/video.py](api/routers/video.py)
- [api/schemas/frame.py](api/schemas/frame.py)
- [api/schemas/video.py](api/schemas/video.py)
- [config.example.yaml](config.example.yaml)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/settings.py](web/components/settings.py)

</details>



This page provides an overview of the comprehensive reference documentation for Pixelle-Video. The reference documentation is organized into five main areas covering configuration schemas, REST APIs, data models, utility functions, and environment variables. Use this page as a starting point to locate specific technical specifications, API contracts, and data structure definitions.

For implementation guides and tutorials, see [Getting Started](#2) and [Developer Guide](#7). For architectural concepts, see [Architecture](#3).

## Purpose and Scope

The Reference section serves as the authoritative technical specification for all programmatic interfaces, data structures, and configuration options in Pixelle-Video. This documentation is intended for:

- **API Consumers**: REST API endpoint specifications with request/response schemas
- **Configuration Administrators**: Complete configuration option reference with validation rules
- **Extension Developers**: Data model schemas and utility function APIs
- **System Integrators**: Environment variable reference and runtime configuration

Each subsection focuses on a specific aspect of the system:

| Section | Coverage | Primary Use Case |
|---------|----------|------------------|
| [Configuration Schema](#8.1) | `config.yaml` options, Pydantic models, validation rules | Configure LLM, ComfyUI, templates, and defaults |
| [REST API Reference](#8.2) | All `/api/*` endpoints with request/response schemas | Build integrations, call services programmatically |
| [Data Model Reference](#8.3) | `Storyboard`, `StoryboardFrame`, `VideoGenerationResult` classes | Understand data structures, extend pipelines |
| [Utility Functions Reference](#8.4) | Helper modules: `os_util`, `template_util`, `content_generators`, `tts_util`, `llm_util` | Use utility functions in custom code |
| [Environment Variables](#8.5) | Runtime configuration via environment | Deploy in containers, CI/CD, production |

## Reference Documentation Structure

The following diagram shows how reference documentation is organized and the relationships between different specification areas:

**Diagram: Reference Documentation Organization**

```mermaid
graph TB
    subgraph "Configuration Reference"
        ConfigSchema["Config Schema<br/>pixelle_video/config/schema.py"]
        ConfigExample["Example Config<br/>config.example.yaml"]
        ConfigManager["Config Manager API<br/>pixelle_video/config/manager.py"]
    end
    
    subgraph "API Reference"
        APIApp["FastAPI App<br/>api/app.py"]
        APIRouters["API Routers<br/>api/routers/*.py"]
        APISchemas["Request/Response Schemas<br/>api/schemas/*.py"]
    end
    
    subgraph "Data Model Reference"
        StoryboardModels["Storyboard Models<br/>pixelle_video/models/storyboard.py"]
        ProgressModels["Progress Models<br/>pixelle_video/models/progress.py"]
        ConfigModels["Config Models<br/>pixelle_video/config/schema.py"]
    end
    
    subgraph "Utility Reference"
        OSUtil["OS Utilities<br/>pixelle_video/utils/os_util.py"]
        TemplateUtil["Template Utilities<br/>pixelle_video/utils/template_util.py"]
        ContentGen["Content Generators<br/>pixelle_video/utils/content_generators.py"]
        LLMUtil["LLM Utilities<br/>pixelle_video/utils/llm_util.py"]
    end
    
    subgraph "Environment Reference"
        EnvVars["Environment Variables<br/>Runtime Configuration"]
    end
    
    ConfigSchema -.example.-> ConfigExample
    ConfigSchema -.used by.-> ConfigManager
    
    APIApp --> APIRouters
    APIRouters --> APISchemas
    APISchemas -.uses.-> StoryboardModels
    APISchemas -.uses.-> ConfigModels
    
    APIRouters -.uses.-> OSUtil
    APIRouters -.uses.-> TemplateUtil
    APIRouters -.uses.-> LLMUtil
    
    EnvVars -.overrides.-> ConfigManager
```

**Sources:**
- [pixelle_video/config/schema.py:1-111]()
- [config.example.yaml:1-66]()
- [pixelle_video/config/manager.py:1-159]()
- [api/schemas/video.py:1-117]()
- [api/schemas/frame.py:1-69]()
- [api/routers/video.py:1-186]()
- [api/routers/frame.py:1-161]()
- [api/routers/resources.py:1-230]()
- [pixelle_video/utils/llm_util.py:1-107]()

## Quick Reference: Common Tasks

This table maps common development tasks to the relevant reference sections:

| Task | Reference Section | Key Files |
|------|------------------|-----------|
| Configure LLM provider | [Configuration Schema](#8.1) | `config.yaml` → `llm.*` |
| Configure ComfyUI workflows | [Configuration Schema](#8.1) | `config.yaml` → `comfyui.*` |
| Call video generation API | [REST API Reference](#8.2) | `POST /api/video/generate/async` |
| Understand storyboard structure | [Data Model Reference](#8.3) | `Storyboard`, `StoryboardFrame` classes |
| Find available templates | [Utility Functions Reference](#8.4) | `template_util.get_all_templates_with_info()` |
| Override config in Docker | [Environment Variables](#8.5) | `PIXELLE_*` environment variables |
| List available workflows | [REST API Reference](#8.2) | `GET /api/resources/workflows/*` |
| Parse template dimensions | [Utility Functions Reference](#8.4) | `template_util.parse_template_size()` |
| Test LLM connection | [Utility Functions Reference](#8.4) | `llm_util.test_llm_connection()` |

## Configuration to Code Mapping

The following diagram shows how configuration in `config.yaml` maps to Python code entities:

**Diagram: Configuration Schema to Code Entity Mapping**

```mermaid
graph LR
    subgraph "config.yaml Structure"
        YAMLRoot["config.yaml"]
        YAMLLLM["llm:<br/>api_key, base_url, model"]
        YAMLComfy["comfyui:<br/>comfyui_url, runninghub_api_key"]
        YAMLTTS["comfyui.tts:<br/>inference_mode, local, comfyui"]
        YAMLImage["comfyui.image:<br/>default_workflow, prompt_prefix"]
        YAMLVideo["comfyui.video:<br/>default_workflow, prompt_prefix"]
        YAMLTemplate["template:<br/>default_template"]
        
        YAMLRoot --> YAMLLLM
        YAMLRoot --> YAMLComfy
        YAMLComfy --> YAMLTTS
        YAMLComfy --> YAMLImage
        YAMLComfy --> YAMLVideo
        YAMLRoot --> YAMLTemplate
    end
    
    subgraph "Pydantic Schema Classes"
        PydanticConfig["PixelleVideoConfig<br/>pixelle_video/config/schema.py:91-111"]
        PydanticLLM["LLMConfig<br/>pixelle_video/config/schema.py:22-27"]
        PydanticComfy["ComfyUIConfig<br/>pixelle_video/config/schema.py:71-80"]
        PydanticTTS["TTSSubConfig<br/>pixelle_video/config/schema.py:40-51"]
        PydanticTTSLocal["TTSLocalConfig<br/>pixelle_video/config/schema.py:29-34"]
        PydanticTTSComfy["TTSComfyUIConfig<br/>pixelle_video/config/schema.py:36-39"]
        PydanticImage["ImageSubConfig<br/>pixelle_video/config/schema.py:53-60"]
        PydanticVideo["VideoSubConfig<br/>pixelle_video/config/schema.py:62-69"]
        PydanticTemplate["TemplateConfig<br/>pixelle_video/config/schema.py:83-89"]
        
        PydanticConfig --> PydanticLLM
        PydanticConfig --> PydanticComfy
        PydanticComfy --> PydanticTTS
        PydanticTTS --> PydanticTTSLocal
        PydanticTTS --> PydanticTTSComfy
        PydanticComfy --> PydanticImage
        PydanticComfy --> PydanticVideo
        PydanticConfig --> PydanticTemplate
    end
    
    subgraph "Runtime Access"
        ConfigMgr["ConfigManager<br/>pixelle_video/config/manager.py:25-172"]
        CoreService["PixelleVideoCore<br/>pixelle_video/core.py"]
    end
    
    YAMLLLM -.parsed as.-> PydanticLLM
    YAMLComfy -.parsed as.-> PydanticComfy
    YAMLTTS -.parsed as.-> PydanticTTS
    YAMLImage -.parsed as.-> PydanticImage
    YAMLVideo -.parsed as.-> PydanticVideo
    YAMLTemplate -.parsed as.-> PydanticTemplate
    
    PydanticConfig -.managed by.-> ConfigMgr
    ConfigMgr -.used by.-> CoreService
```

**Sources:**
- [pixelle_video/config/schema.py:22-111]()
- [pixelle_video/config/manager.py:25-172]()
- [config.example.yaml:1-66]()

## REST API Organization

The FastAPI application exposes services through a structured router system:

**Diagram: API Router to Module Mapping**

```mermaid
graph TB
    subgraph "FastAPI Application"
        AppRoot["FastAPI app<br/>api/app.py:82-109"]
    end
    
    subgraph "API Routers - Basic Services"
        HealthRouter["/health<br/>api/routers/health.py"]
        LLMRouter["/api/llm<br/>api/routers/llm.py"]
        TTSRouter["/api/tts<br/>api/routers/tts.py"]
        ImageRouter["/api/image<br/>api/routers/image.py"]
    end
    
    subgraph "API Routers - Video Generation"
        ContentRouter["/api/content<br/>api/routers/content.py"]
        VideoRouter["/api/video<br/>api/routers/video.py"]
        FrameRouter["/api/frame<br/>api/routers/frame.py"]
        TasksRouter["/api/tasks<br/>api/routers/tasks.py"]
    end
    
    subgraph "API Routers - Resources"
        FilesRouter["/api/files<br/>api/routers/files.py"]
        ResourcesRouter["/api/resources<br/>api/routers/resources.py"]
    end
    
    subgraph "Request/Response Schemas"
        VideoGenerateRequest["VideoGenerateRequest<br/>api/schemas/video.py:20-86"]
        VideoGenerateResponse["VideoGenerateResponse<br/>api/schemas/video.py:102-109"]
        FrameRenderRequest["FrameRenderRequest<br/>api/schemas/frame.py:20-38"]
        TemplateParamsResponse["TemplateParamsResponse<br/>api/schemas/frame.py:59-68"]
        WorkflowListResponse["WorkflowListResponse<br/>api/schemas/resources.py:36-39"]
        TemplateListResponse["TemplateListResponse<br/>api/schemas/resources.py:58-61"]
    end
    
    AppRoot --> HealthRouter
    AppRoot --> LLMRouter
    AppRoot --> TTSRouter
    AppRoot --> ImageRouter
    AppRoot --> ContentRouter
    AppRoot --> VideoRouter
    AppRoot --> FrameRouter
    AppRoot --> TasksRouter
    AppRoot --> FilesRouter
    AppRoot --> ResourcesRouter
    
    VideoRouter -.uses.-> VideoGenerateRequest
    VideoRouter -.uses.-> VideoGenerateResponse
    FrameRouter -.uses.-> FrameRenderRequest
    FrameRouter -.uses.-> TemplateParamsResponse
    ResourcesRouter -.uses.-> WorkflowListResponse
    ResourcesRouter -.uses.-> TemplateListResponse
```

**Sources:**
- [api/routers/video.py:1-186]()
- [api/routers/frame.py:1-161]()
- [api/routers/resources.py:1-230]()
- [api/schemas/video.py:20-117]()
- [api/schemas/frame.py:20-69]()
- [api/schemas/resources.py:36-61]()

## Data Model Hierarchy

The core data structures follow a hierarchical design pattern:

**Diagram: Core Data Model Relationships**

```mermaid
graph TB
    subgraph "Video Generation Result"
        VGResult["VideoGenerationResult<br/>pixelle_video/models/storyboard.py:134-141"]
    end
    
    subgraph "Storyboard Container"
        SB["Storyboard<br/>pixelle_video/models/storyboard.py:92-131"]
        SBConfig["StoryboardConfig<br/>pixelle_video/models/storyboard.py:23-53"]
        ContentMeta["ContentMetadata<br/>pixelle_video/models/storyboard.py:80-89"]
    end
    
    subgraph "Frame Level Data"
        SBFrame["StoryboardFrame<br/>pixelle_video/models/storyboard.py:56-77"]
    end
    
    subgraph "File Paths in Frame"
        AudioPath["audio_path"]
        MediaType["media_type: 'image' | 'video'"]
        ImagePath["image_path"]
        VideoPath["video_path"]
        ComposedPath["composed_image_path"]
        SegmentPath["video_segment_path"]
    end
    
    VGResult -->|"contains"| SB
    VGResult -->|"references"| FinalVideo["final_video_path"]
    
    SB -->|"contains 1"| SBConfig
    SB -->|"contains 0-1"| ContentMeta
    SB -->|"contains N"| SBFrame
    
    SBFrame --> AudioPath
    SBFrame --> MediaType
    SBFrame --> ImagePath
    SBFrame --> VideoPath
    SBFrame --> ComposedPath
    SBFrame --> SegmentPath
    
    SBConfig -.configures.-> TaskID["task_id"]
    SBConfig -.configures.-> VideoFPS["video_fps"]
    SBConfig -.configures.-> TTSMode["tts_inference_mode"]
    SBConfig -.configures.-> FrameTemplate["frame_template"]
```

**Sources:**
- [pixelle_video/models/storyboard.py:23-141]()

## Common Configuration Patterns

Quick reference for frequently used configuration patterns:

### LLM Provider Configuration

```yaml
# OpenAI
llm:
  api_key: "sk-..."
  base_url: "https://api.openai.com/v1"
  model: "gpt-4o"

# Qwen (Alibaba)
llm:
  api_key: "sk-..."
  base_url: "https://dashscope.aliyuncs.com/compatible-mode/v1"
  model: "qwen-max"

# Local Ollama
llm:
  api_key: "ollama"
  base_url: "http://localhost:11434/v1"
  model: "llama3.2"
```

**Sources:**
- [config.example.yaml:9-18]()
- [pixelle_video/config/schema.py:22-27]()

### ComfyUI Deployment Configuration

```yaml
# Local ComfyUI
comfyui:
  comfyui_url: "http://127.0.0.1:8188"
  image:
    default_workflow: "selfhost/image_flux.json"
  video:
    default_workflow: "selfhost/video_wan2.1.json"

# Cloud RunningHub
comfyui:
  runninghub_api_key: "rh_..."
  image:
    default_workflow: "runninghub/image_flux.json"
  video:
    default_workflow: "runninghub/video_wan2.1_fusionx.json"
```

**Sources:**
- [config.example.yaml:20-49]()
- [pixelle_video/config/schema.py:71-80]()

### TTS Mode Configuration

```yaml
# Local Edge TTS (free)
comfyui:
  tts:
    inference_mode: "local"
    local:
      voice: "zh-CN-YunjianNeural"
      speed: 1.2

# ComfyUI TTS (voice cloning)
comfyui:
  tts:
    inference_mode: "comfyui"
    default_workflow: "selfhost/tts_index.json"
```

**Sources:**
- [config.example.yaml:27-29]()
- [pixelle_video/config/schema.py:29-51]()

## API Endpoint Categories

REST API endpoints are organized by functional area:

| Category | Endpoints | Description |
|----------|-----------|-------------|
| **Health** | `GET /health` | Service health check |
| **LLM** | `POST /api/llm/chat` | Direct LLM completion |
| **TTS** | `POST /api/tts/synthesize` | Text-to-speech synthesis |
| **Image** | `POST /api/image/generate` | AI image generation |
| **Content** | `POST /api/content/narration`<br/>`POST /api/content/image-prompts` | LLM-powered content generation |
| **Video** | `POST /api/video/generate/sync`<br/>`POST /api/video/generate/async` | End-to-end video generation |
| **Frame** | `POST /api/frame/render`<br/>`GET /api/frame/template/params` | Single frame rendering and template parameter discovery |
| **Tasks** | `GET /api/tasks/{task_id}`<br/>`GET /api/tasks/{task_id}/status` | Async task management |
| **Files** | `GET /api/files/{path}` | Static file serving |
| **Resources** | `GET /api/resources/workflows/*`<br/>`GET /api/resources/templates`<br/>`GET /api/resources/bgm` | Resource discovery |

**Sources:**
- [api/routers/video.py:88-186]()
- [api/routers/frame.py:28-161]()
- [api/routers/resources.py:38-230]()

## Configuration Manager API Methods

The `ConfigManager` singleton provides runtime configuration access:

| Method | Purpose | Example |
|--------|---------|---------|
| `config_manager.config` | Access typed config | `config_manager.config.llm.api_key` |
| `config_manager.update(dict)` | Update configuration | `config_manager.update({"llm": {"api_key": "new"}})` |
| `config_manager.save()` | Persist to `config.yaml` | `config_manager.save()` |
| `config_manager.reload()` | Reload from file | `config_manager.reload()` |
| `config_manager.validate()` | Check completeness | `if config_manager.validate(): ...` |
| `config_manager.get_llm_config()` | Get LLM config dict | Returns `{"api_key": ..., "base_url": ..., "model": ...}` |
| `config_manager.set_llm_config()` | Set LLM config | `set_llm_config(api_key, base_url, model)` |
| `config_manager.get_comfyui_config()` | Get ComfyUI config dict | Returns nested dict with tts/image/video configs |
| `config_manager.set_comfyui_config()` | Set ComfyUI global config | `set_comfyui_config(comfyui_url=..., runninghub_api_key=...)` |

**Sources:**
- [pixelle_video/config/manager.py:25-172]()
- [pixelle_video/config/manager.py:101-107]()
- [pixelle_video/config/manager.py:109-126]()
- [pixelle_video/config/manager.py:128-145]()
- [pixelle_video/config/manager.py:147-172]()
- [web/components/settings.py:21-22]()

## Utility Function Categories

Utility modules provide helper functions organized by purpose:

**Diagram: Utility Module Organization**

```mermaid
graph LR
    subgraph "Path & File Utilities"
        OSUtil["os_util.py"]
        GetRoot["get_root_path()"]
        GetData["get_data_path()"]
        GetOutput["get_output_path()"]
        ListRes["list_resource_files()"]
        
        OSUtil --> GetRoot
        OSUtil --> GetData
        OSUtil --> GetOutput
        OSUtil --> ListRes
    end
    
    subgraph "Template Utilities"
        TemplateUtil["template_util.py"]
        ParseSize["parse_template_size()"]
        GetType["get_template_type()"]
        ResolvePath["resolve_template_path()"]
        GetAll["get_all_templates_with_info()"]
        
        TemplateUtil --> ParseSize
        TemplateUtil --> GetType
        TemplateUtil --> ResolvePath
        TemplateUtil --> GetAll
    end
    
    subgraph "Content Generators"
        ContentGen["content_generators.py"]
        GenNarration["generate_narration()"]
        GenImagePrompts["generate_image_prompts()"]
        GenVideoPrompts["generate_video_prompts()"]
        
        ContentGen --> GenNarration
        ContentGen --> GenImagePrompts
        ContentGen --> GenVideoPrompts
    end

    subgraph "LLM Utilities"
        LLMUtil["llm_util.py"]
        FetchModels["fetch_available_models()"]
        TestLLMConn["test_llm_connection()"]

        LLMUtil --> FetchModels
        LLMUtil --> TestLLMConn
    end
```

**Sources:**
- [pixelle_video/utils/os_util.py]() (referenced in [api/routers/resources.py:32]())
- [pixelle_video/utils/template_util.py]() (referenced in [api/routers/frame.py:23]())
- [pixelle_video/utils/content_generators.py]() (referenced in system)
- [pixelle_video/utils/llm_util.py:1-107]()

## StoryboardFrame Field Reference

Complete field reference for `StoryboardFrame` showing data flow:

| Field | Type | Purpose | Set During Phase |
|-------|------|---------|------------------|
| `index` | `int` | Frame sequence number | Narration generation |
| `narration` | `str` | Text to speak | Narration generation |
| `image_prompt` | `str` | Media generation prompt | Prompt generation |
| `audio_path` | `Optional[str]` | Generated audio file | TTS synthesis |
| `media_type` | `Optional[str]` | `"image"` or `"video"` or `None` | Media generation |
| `image_path` | `Optional[str]` | Original image file | Image generation |
| `video_path` | `Optional[str]` | Original video file | Video generation |
| `composed_image_path` | `Optional[str]` | Frame with subtitles | Frame composition |
| `video_segment_path` | `Optional[str]` | Final segment file | Segment creation |
| `duration` | `float` | Segment duration (seconds) | From audio/video |
| `created_at` | `datetime` | Creation timestamp | Auto-set |

**Sources:**
- [pixelle_video/models/storyboard.py:56-77]()

## Navigation to Detailed References

For detailed specifications of each reference area, see:

- **[Configuration Schema](#8.1)** - Complete `config.yaml` reference with all options, defaults, and validation rules
- **[REST API Reference](#8.2)** - All endpoints with request/response schemas and examples
- **[Data Model Reference](#8.3)** - Complete Pydantic model specifications
- **[Utility Functions Reference](#8.4)** - Helper function APIs and usage patterns
- **[Environment Variables](#8.5)** - Runtime environment configuration

For implementation guides using these references, see [Developer Guide](#7).

---

