<!-- source: DeepWiki mcp.deepwiki.com · repo AIDC-AI/Pixelle-Video · page 3 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/dependencies.py](api/dependencies.py)
- [pixelle_video/__init__.py](pixelle_video/__init__.py)
- [pixelle_video/pipelines/__init__.py](pixelle_video/pipelines/__init__.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)
- [pixelle_video/utils/__init__.py](pixelle_video/utils/__init__.py)

</details>



This document provides a comprehensive overview of Pixelle-Video's system architecture, including its layered design, core components, and key design patterns. It covers the overall structure at a high level, establishing the foundation for understanding how the system works.

For detailed information about specific subsystems:
- **System layers and service interactions**: See [System Architecture Overview](#3.1)
- **Individual service implementations**: See [Core Services](#3.2)
- **Video generation workflow**: See [Video Generation Pipelines](#3.3)
- **Data structures and models**: See [Data Models](#3.4)

---

## Architectural Overview

Pixelle-Video is built on a **three-layer architecture** with clear separation of concerns:

1. **User Interface Layer**: Multiple entry points (Web UI, REST API, CLI)
2. **Core Orchestration Layer**: Central service coordinator and pipeline registry
3. **Service & Integration Layer**: Specialized services and external AI adapters

The system follows the **service-oriented architecture** pattern, where `PixelleVideoCore` (in [pixelle_video/service.py:41-72]()) acts as a central service facade coordinating specialized services for LLM, TTS, media generation, and video processing.

### System Architecture Overview

**Three-Layer Architecture with Service Facade Pattern**

```mermaid
graph TB
    subgraph UserInterfaces["User Interface Layer"]
        WebUI["Streamlit Web UI<br/>web/app.py"]
        API["FastAPI REST API<br/>api/app.py"]
        CLI["CLI Tools<br/>pvideo command"]
    end
    
    subgraph CoreOrchestration["Core Orchestration Layer"]
        Core["PixelleVideoCore<br/>pixelle_video/service.py:41-183<br/>Singleton Facade"]
        PipelineRegistry["Pipeline Registry<br/>self.pipelines: dict"]
        ComfyKit["ComfyKit Instance<br/>Shared, lazy-initialized"]
    end
    
    subgraph VideoGeneration["Video Generation Pipelines"]
        StandardPipe["StandardPipeline<br/>pipelines/standard.py:55-74<br/>Linear Workflow"]
        AssetBasedPipe["AssetBasedPipeline<br/>pipelines/asset_based.py<br/>Media-centric"]
        LinearBase["LinearVideoPipeline<br/>pipelines/linear.py<br/>Template Method"]
    end
    
    subgraph AIServices["AI Service Layer"]
        LLMSvc["LLMService<br/>services/llm_service.py<br/>Text Generation"]
        TTSSvc["TTSService<br/>services/tts_service.py:30-48<br/>Local/ComfyUI Modes"]
        MediaSvc["MediaService<br/>services/media.py<br/>Image/Video Gen"]
        AnalysisSvc["AnalysisService<br/>services/video_analysis.py"]
    end
    
    subgraph CompositionLayer["Composition Layer"]
        FrameProc["FrameProcessor<br/>services/frame_processor.py<br/>Orchestration"]
        HTMLGen["HTMLFrameGenerator<br/>services/frame_html.py<br/>Jinja2 Rendering"]
        VideoSvc["VideoService<br/>services/video.py<br/>FFmpeg Ops"]
    end
    
    subgraph ExternalServices["External AI Services"]
        ComfyUI["ComfyUI Server<br/>Self-hosted API"]
        RunningHub["RunningHub API<br/>Cloud ComfyUI"]
        LLMProviders["LLM Providers<br/>OpenAI/Qwen/DeepSeek"]
        EdgeTTS["Edge TTS<br/>Local Synthesis"]
    end
    
    subgraph ResourceManagement["Resource Management"]
        Templates["Template System<br/>templates/ + data/templates/"]
        Workflows["ComfyUI Workflows<br/>workflows/ + data/workflows/"]
        Config["Configuration<br/>config.yaml"]
    end
    
    WebUI --> Core
    API --> Core
    CLI --> Core
    
    Core --> PipelineRegistry
    Core --> ComfyKit
    Core --> Config
    
    PipelineRegistry --> StandardPipe
    PipelineRegistry --> AssetBasedPipe
    StandardPipe --> LinearBase
    AssetBasedPipe --> LinearBase
    
    Core --> LLMSvc
    Core --> TTSSvc
    Core --> MediaSvc
    Core --> AnalysisSvc
    
    StandardPipe --> FrameProc
    AssetBasedPipe --> FrameProc
    FrameProc --> HTMLGen
    FrameProc --> VideoSvc
    
    LLMSvc --> LLMProviders
    TTSSvc --> EdgeTTS
    TTSSvc --> ComfyKit
    MediaSvc --> ComfyKit
    AnalysisSvc --> ComfyKit
    
    ComfyKit --> ComfyUI
    ComfyKit --> RunningHub
    
    HTMLGen --> Templates
    FrameProc --> Workflows
    VideoSvc --> Templates
```

**Sources**: [pixelle_video/service.py:41-102](), [pixelle_video/pipelines/standard.py:55-74](), [pixelle_video/services/__init__.py:13-27](), [api/dependencies.py:23-44]()

---

## Core Components and Code Mapping

The following diagram bridges architectural concepts to actual code entities, showing class names and instance management:

### Core Service Facade: PixelleVideoCore

**Service Lifecycle and Instance Management**

```mermaid
graph TB
    subgraph CoreClass["PixelleVideoCore Class"]
        Constructor["__init__()<br/>service.py:74-102<br/>Init registry & config"]
        Initialize["initialize()<br/>service.py:179-183<br/>Init sub-services"]
        GetComfyKit["_get_or_create_comfykit()<br/>service.py:144-177<br/>Lazy init + config hash"]
        
        ServiceProps["Service Properties<br/>llm, tts, media, video,<br/>frame_processor, history"]
        PipelineDict["pipelines: dict<br/>{'standard', 'custom', 'asset_based'}"]
    end
    
    subgraph ServiceInstances["Service Instances"]
        LLMInstance["LLMService<br/>services/llm_service.py"]
        TTSInstance["TTSService<br/>services/tts_service.py:30-48"]
        MediaInstance["MediaService<br/>services/media.py"]
        VideoInstance["VideoService<br/>services/video.py"]
        FrameInstance["FrameProcessor<br/>services/frame_processor.py"]
        HistoryInstance["HistoryManager<br/>services/history_manager.py"]
    end
    
    subgraph PipelineInstances["Pipeline Instances"]
        StdPipeInstance["StandardPipeline<br/>pipelines/standard.py:55-74"]
        CustomPipeInstance["CustomPipeline<br/>pipelines/custom.py:39-79"]
        LinearBaseClass["LinearVideoPipeline<br/>pipelines/linear.py"]
    end
    
    subgraph SharedResources["Shared Resources"]
        ComfyKitShared["ComfyKit instance<br/>service.py:86-87<br/>Config hot-reload support"]
        Persistence["PersistenceService<br/>services/persistence.py:28-58"]
    end
    
    Constructor --> Initialize
    Initialize --> ServiceProps
    Initialize --> PipelineDict
    
    ServiceProps --> LLMInstance
    ServiceProps --> TTSInstance
    ServiceProps --> MediaInstance
    ServiceProps --> VideoInstance
    ServiceProps --> FrameInstance
    ServiceProps --> HistoryInstance
    
    PipelineDict --> StdPipeInstance
    PipelineDict --> CustomPipeInstance
    StdPipeInstance --> LinearBaseClass
    CustomPipeInstance --> LinearBaseClass
    
    GetComfyKit --> ComfyKitShared
    TTSInstance --> ComfyKitShared
    MediaInstance --> ComfyKitShared
    
    Initialize --> Persistence
```

**Sources**: [pixelle_video/service.py:41-183](), [pixelle_video/services/tts_service.py:30-63](), [pixelle_video/services/comfy_base_service.py:32-68](), [pixelle_video/pipelines/custom.py:39-79]()

---

## Service Architecture and External Integration

The service layer implements an abstraction for ComfyUI-based workflows via `ComfyBaseService`, allowing the system to switch between local servers and cloud providers like RunningHub.

### Service Layer and ComfyUI Integration

**ComfyBaseService: Workflow Resolution and Execution**

```mermaid
graph TB
    subgraph ServiceFacade["PixelleVideoCore Facade"]
        Core["PixelleVideoCore<br/>service.py:41-72"]
        SharedKit["_comfykit: ComfyKit<br/>service.py:144-177"]
    end
    
    subgraph ServiceImpls["Service Implementations"]
        TTSSvc["TTSService<br/>tts_service.py:65-113<br/>Local Edge TTS vs ComfyUI"]
        MediaSvc["MediaService<br/>media.py<br/>Image/Video generation"]
    end
    
    subgraph ComfyBase["ComfyBaseService Base Class"]
        ScanMethod["_scan_workflows()<br/>comfy_base_service.py:70-125<br/>Scans resource dirs"]
        ResolveMethod["_resolve_workflow()<br/>comfy_base_service.py:186-228<br/>Matches workflow keys"]
        ListMethod["list_workflows()<br/>comfy_base_service.py:268-289<br/>Public registry API"]
    end
    
    subgraph ExternalEndpoints["External Service Endpoints"]
        LocalComfy["Self-hosted ComfyUI<br/>comfyui_url config"]
        CloudComfy["RunningHub API<br/>runninghub_api_key config"]
        EdgeTTSAPI["Edge TTS<br/>Local local_tts synthesis"]
    end
    
    Core --> SharedKit
    TTSSvc --> ComfyBase
    MediaSvc --> ComfyBase
    
    ComfyBase --> ScanMethod
    ComfyBase --> ResolveMethod
    
    TTSSvc --> SharedKit
    MediaSvc --> SharedKit
    TTSSvc --> EdgeTTSAPI
    
    SharedKit --> LocalComfy
    SharedKit --> CloudComfy
```

**Sources**: [pixelle_video/services/comfy_base_service.py:32-185](), [pixelle_video/services/tts_service.py:114-140](), [pixelle_video/service.py:104-128]()

---

## StandardPipeline Data Flow

The `StandardPipeline` uses a template method pattern to execute a structured video generation lifecycle.

### StandardPipeline 8-Step Lifecycle

**From Topic/Script to Final Video**

```mermaid
flowchart TD
    Input["User Input<br/>text, mode, template"]
    
    Call["StandardPipeline.__call__()<br/>pipelines/standard.py"]
    
    Setup["Step 1: setup_environment()<br/>standard.py:78-105<br/>Create task directory"]
    
    GenContent["Step 2: generate_content()<br/>standard.py:106-130<br/>Topic vs Fixed mode"]
    
    Title["Step 3: determine_title()<br/>standard.py:131-153<br/>LLM Title Gen"]
    
    PlanVisuals["Step 4: plan_visuals()<br/>standard.py:154-229<br/>Detect template requirements"]
    
    subgraph VisualLogic["Conditional Media Gen"]
        TypeCheck{Template type?}
        Static["Static → Skip Media Gen<br/>⚡ Fast & Cheap"]
        MediaReq["Image/Video → Generate Prompts"]
    end
    
    InitSB["Step 5: initialize_storyboard()<br/>standard.py:231-293<br/>Build Storyboard model"]
    
    ProduceAssets["Step 6: produce_assets()<br/>standard.py:295-340<br/>Frame Processor Loop"]
    
    PostProd["Step 7: post_production()<br/>standard.py:342-364<br/>FFmpeg Concat + BGM"]
    
    Finalize["Step 8: finalize()<br/>standard.py:366-382<br/>Save Metadata & Results"]
    
    Input --> Call
    Call --> Setup
    Setup --> GenContent
    GenContent --> Title
    Title --> PlanVisuals
    PlanVisuals --> TypeCheck
    TypeCheck --> Static
    TypeCheck --> MediaReq
    Static --> InitSB
    MediaReq --> InitSB
    InitSB --> ProduceAssets
    ProduceAssets --> PostProd
    PostProd --> Finalize
```

**Sources**: [pixelle_video/pipelines/standard.py:78-382](), [pixelle_video/pipelines/linear.py:21-29]()

---

## Resource and Persistence Management

Pixelle-Video manages persistent state and resources using a convention-based filesystem structure.

### Persistence and Directory Structure

The `PersistenceService` manages task metadata and storyboard serialization to the `output/` directory.

```mermaid
graph LR
    subgraph TaskDir["Task Directory (output/{task_id}/)"]
        Meta["metadata.json<br/>Status, Input, Result"]
        Story["storyboard.json<br/>Frames & Prompts"]
        Video["final.mp4<br/>Generated Video"]
        Frames["frames/<br/>Segments & Media"]
    end
    
    Svc["PersistenceService<br/>services/persistence.py:28-58"]
    Core["PixelleVideoCore"]
    
    Core --> Svc
    Svc --> Meta
    Svc --> Story
```

**Sources**: [pixelle_video/services/persistence.py:28-58](), [pixelle_video/service.py:95]()

---

## Design Patterns

The architecture employs several key design patterns for extensibility:

### 1. Service Facade Pattern
`PixelleVideoCore` provides a unified interface to all services, managing initialization and lazy resource creation.
**Implementation**: [pixelle_video/service.py:41-72]()

### 2. Template Method Pattern
`LinearVideoPipeline` defines the skeleton of the video generation algorithm, allowing subclasses like `StandardPipeline` to redefine certain steps without changing the algorithm's structure.
**Implementation**: [pixelle_video/pipelines/linear.py:29-50]()

### 3. Adapter Pattern
`ComfyBaseService` acts as an adapter for different ComfyUI backends (Self-hosted vs RunningHub), providing a consistent internal API regardless of the provider.
**Implementation**: [pixelle_video/services/comfy_base_service.py:32-42]()

### 4. Singleton-like Global Instance
The `pixelle_video` instance is initialized once and shared across the application via dependency injection in the API and direct import in the Web UI.
**Implementation**: [pixelle_video/__init__.py:46-51](), [api/dependencies.py:27-44]()

---

## Summary

The Pixelle-Video architecture achieves modularity by separating the orchestration of video generation (Pipelines) from the atomic capabilities (Services). This allows for rapid development of new video styles by simply implementing a new Pipeline that utilizes existing Services.

**Key Files**:
- Core Orchestrator: [pixelle_video/service.py]()
- Base Service: [pixelle_video/services/comfy_base_service.py]()
- Base Pipeline: [pixelle_video/pipelines/linear.py]()
- Data Models: [pixelle_video/models/storyboard.py]()

---

