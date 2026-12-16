<!-- source: DeepWiki mcp.deepwiki.com · repo AIDC-AI/Pixelle-Video · page 5 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/models/media.py](pixelle_video/models/media.py)
- [pixelle_video/models/storyboard.py](pixelle_video/models/storyboard.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/frame_processor.py](pixelle_video/services/frame_processor.py)
- [pixelle_video/services/media.py](pixelle_video/services/media.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/video.py](pixelle_video/services/video.py)
- [pixelle_video/utils/os_util.py](pixelle_video/utils/os_util.py)

</details>



This document provides a comprehensive overview of the key subsystems that power Pixelle-Video's video generation capabilities. These components form the business logic layer between user interfaces and external AI services.

For high-level architecture patterns, see [Architecture](#3). For extending or customizing these components, see [Developer Guide](#7). For deployment-specific considerations, see [Deployment](#6).

---

## Overview

The core components of Pixelle-Video are organized into major subsystems managed by `PixelleVideoCore` [pixelle_video/service.py:41-72]().

| Component | Purpose | Primary Files |
|-----------|---------|---------------|
| Configuration Management | Centralized configuration with validation and hot-reload | `pixelle_video/config/` |
| Template System | HTML-based video frame layouts and resolution | `templates/`, `pixelle_video/utils/template_util.py` |
| ComfyUI Workflow System | ComfyUI workflow resolution and execution routing | `workflows/`, `pixelle_video/services/comfy_base_service.py` |
| Frame Processing | Orchestration of TTS → Media → Compose → Segment | `pixelle_video/services/frame_processor.py` |
| HTML Frame Generation | Convert HTML templates to video frames via Chromium | `pixelle_video/services/htmlframe_generator.py` |
| Video Processing | FFmpeg operations for concatenation and BGM | `pixelle_video/services/video.py` |
| Resource Management | Path resolution and task directory isolation | `pixelle_video/utils/os_util.py` |

These components work together in a pipeline architecture, where each component has a well-defined responsibility and communicates through standardized data models like `Storyboard` and `StoryboardFrame` [pixelle_video/models/storyboard.py:58-134]().

Sources: [pixelle_video/service.py:41-72](), [pixelle_video/services/__init__.py:1-51]()

---

## Component Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        config_manager["config_manager<br/>(singleton)"]
        config_yaml["config.yaml"]
        config_manager -->|"loads"| config_yaml
    end
    
    subgraph "Resource Management"
        os_util["os_util.py<br/>get_resource_path()"]
        task_dir["output/{task_id}/<br/>frames/"]
        
        templates_dir["templates/"]
        workflows_dir["workflows/"]
        os_util -->|"manages"| task_dir
    end
    
    subgraph "Service Layer (PixelleVideoCore)"
        PixelleVideoCore["PixelleVideoCore"]
        ComfyBaseService["ComfyBaseService<br/>_scan_workflows()"]
        VideoService["VideoService<br/>concat_videos()"]
        FrameProcessor["FrameProcessor<br/>__call__()"]
        
        PixelleVideoCore -->|"manages"| ComfyBaseService
        PixelleVideoCore -->|"manages"| VideoService
        PixelleVideoCore -->|"manages"| FrameProcessor
    end
    
    subgraph "Processing Pipeline"
        StandardPipeline["StandardPipeline"]
        AssetBasedPipeline["AssetBasedPipeline"]
        
        StandardPipeline -->|"orchestrates"| FrameProcessor
        FrameProcessor -->|"uses"| VideoService
    end
    
    config_manager -.->|"provides settings"| PixelleVideoCore
    os_util -.->|"resolves paths"| PixelleVideoCore
```

**Figure 1: Core Component Architecture with Code Entities**

This diagram shows how the major components interact. The `PixelleVideoCore` class serves as the central registry for services [pixelle_video/service.py:89-99](), while specialized pipelines like `StandardPipeline` orchestrate the high-level workflow [pixelle_video/pipelines/standard.py:55-74]().

Sources: [pixelle_video/service.py:41-102](), [pixelle_video/pipelines/standard.py:55-74](), [pixelle_video/services/frame_processor.py:32-51]()

---

## Configuration Management

The configuration system provides centralized, validated settings management. It supports hot-reloading by checking configuration hashes before initializing external clients like `ComfyKit` [pixelle_video/service.py:144-177]().

For details, see [Configuration Management](#5.1).

### Key Features
- **Validation**: Uses Pydantic for schema enforcement.
- **Hot Reload**: `PixelleVideoCore` detects changes in `config.yaml` and recreates service instances if the configuration hash changes [pixelle_video/service.py:157-175]().
- **Environment Overrides**: Supports overriding YAML settings via environment variables.

Sources: [pixelle_video/service.py:104-177](), [pixelle_video/config/config_manager.py]()

---

## Template System

The template system defines video frame layouts using HTML/CSS with Jinja2 variable substitution. Templates are organized by video dimensions and media requirements [pixelle_video/models/storyboard.py:52-54]().

For details, see [Template System](#5.2).

### Template Types
Templates follow a naming convention that determines their media requirements [pixelle_video/pipelines/standard.py:159-161]():
- `static_`: No AI media; text rendering only.
- `image_`: Requires AI-generated images.
- `video_`: Requires AI-generated video clips.

Sources: [pixelle_video/pipelines/standard.py:154-170](), [pixelle_video/utils/template_util.py:48]()

---

## ComfyUI Workflow System

The workflow system manages JSON workflow definitions for AI generation tasks. It supports execution routing between local self-hosted instances and RunningHub cloud APIs [pixelle_video/service.py:114-128]().

For details, see [ComfyUI Workflow System](#5.3).

### ComfyBaseService
The `ComfyBaseService` provides a base for `TTSService` and `MediaService`, handling workflow discovery and execution via `ComfyKit` [pixelle_video/services/media.py:29-66]().

Sources: [pixelle_video/service.py:144-177](), [pixelle_video/services/media.py:68-108]()

---

## Frame Processing

The `FrameProcessor` is the primary orchestrator for individual scene generation. It manages the sequential execution of asset generation and composition [pixelle_video/services/frame_processor.py:32-70]().

For details, see [Frame Processing](#5.4).

```mermaid
graph LR
    subgraph "FrameProcessor.__call__"
        Step1["Step 1: TTS<br/>_step_generate_audio()"]
        Step2["Step 2: Media<br/>_step_generate_media()"]
        Step3["Step 3: Compose<br/>_step_compose_frame()"]
        Step4["Step 4: Segment<br/>_step_create_video_segment()"]
        
        Step1 --> Step2
        Step2 --> Step3
        Step3 --> Step4
    end
```

**Figure 2: Frame Processing Pipeline Stages**

Sources: [pixelle_video/services/frame_processor.py:81-145]()

---

## HTML Frame Generation

HTML frame generation converts HTML templates into video frame images using headless Chromium. This component allows for rich typography and complex layouts that are difficult to achieve with standard video filters.

For details, see [HTML Frame Generation](#5.5).

### Rendering Logic
1. **Jinja2 Rendering**: Injects `narration`, `title`, and `media_path` into the HTML template.
2. **Chromium Rendering**: Captures the rendered HTML as a high-resolution PNG.
3. **Sizing**: Dimensions are extracted from the template path (e.g., `1080x1920`) [pixelle_video/models/storyboard.py:53]().

Sources: [pixelle_video/services/frame_processor.py:129](), [pixelle_video/models/storyboard.py:27-28]()

---

## Video Processing

The `VideoService` handles final assembly using FFmpeg. It is responsible for concatenating segments and applying global audio tracks [pixelle_video/services/video.py:64-101]().

For details, see [Video Processing](#5.6).

### Key Operations
- **Concatenation**: Merges individual segment `.mp4` files into a single video [pixelle_video/services/video.py:103-141]().
- **BGM Mixing**: Adds background music with configurable volume and looping [pixelle_video/services/video.py:108-110]().
- **Format Conversion**: Handles image-to-video conversion for static frames [pixelle_video/services/video.py:96-100]().

Sources: [pixelle_video/services/video.py:103-179]()

---

## Resource and Path Management

The system uses a strict directory structure for task isolation and resource resolution [pixelle_video/utils/os_util.py:219-254]().

For details, see [Resource and Path Management](#5.7).

### Task Isolation
Every generation task is assigned a unique `task_id` [pixelle_video/utils/os_util.py:202-216](). All intermediate assets (audio, frames, segments) are stored in `output/{task_id}/frames/` [pixelle_video/utils/os_util.py:223-232]().

Sources: [pixelle_video/utils/os_util.py:202-254](), [pixelle_video/services/persistence.py:32-41]()

---

