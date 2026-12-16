<!-- source: DeepWiki mcp.deepwiki.com · repo AIDC-AI/Pixelle-Video · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [pixelle_video/services/frame_html.py](pixelle_video/services/frame_html.py)
- [pyproject.toml](pyproject.toml)
- [resources/discord.png](resources/discord.png)
- [resources/flow.png](resources/flow.png)
- [resources/flow_en.png](resources/flow_en.png)
- [resources/webui.png](resources/webui.png)
- [resources/webui_en.png](resources/webui_en.png)
- [resources/wechat.png](resources/wechat.png)
- [uv.lock](uv.lock)

</details>



Pixelle-Video is an AI-powered video generation platform that automates the entire video creation pipeline from text input to final video output. Given a topic or script, the system generates narration scripts, synthesizes speech, creates visual media (images or videos), and assembles these components into a complete video with optional background music.

This document provides a comprehensive overview of the system architecture, core components, and design patterns. For installation instructions, see [Getting Started](#2). For detailed component documentation, see [Architecture](#3) and [Core Components](#5).

## System Purpose and Capabilities

Pixelle-Video automates the complete video production pipeline from text or user assets to final video output:

| Stage | Capability | Implementation |
|-------|-----------|----------------|
| **Script Generation** | AI-generated narration based on topic or asset analysis | LLM services (OpenAI, Qwen, DeepSeek, Ollama) |
| **Visual Generation** | AI-generated images or videos, or user-provided assets | ComfyUI workflows (local or cloud) |
| **Audio Synthesis** | Text-to-speech with optional voice cloning | Edge-TTS (local), ComfyUI TTS workflows |
| **Frame Composition** | HTML-based frame rendering with dynamic content | Jinja2 templates + headless Chromium (Playwright) |
| **Video Assembly** | Multi-track video composition with BGM | FFmpeg processing pipeline |

The system provides several specialized generation pipelines:
- **StandardPipeline** - Topic/script to video (most common).
- **AssetBasedPipeline** - User photos/videos with AI-generated script and voiceover.
- **MotionTransferPipeline** - Upload reference video and image to transfer motion.
- **DigitalHumanPipeline** - Generate talking head videos.

**Sources:** [README.md:19-24](), [README_EN.md:17-22](), [README_EN.md:35-37](), [pyproject.toml:1-30]()

## Architecture Overview

The following diagram maps the system's high-level architecture to key code entities:

```mermaid
graph TB
    subgraph UserInterfaces["User Interfaces"]
        WebUI["Streamlit Web UI<br/>web/app.py<br/>Port 8501"]
        API["FastAPI REST API<br/>api/app.py<br/>Port 8000"]
        CLI["CLI Tools<br/>pixelle_video/cli.py"]
    end
    
    subgraph CoreOrchestration["Core Orchestration Layer"]
        Core["PixelleVideoCore<br/>pixelle_video/core.py"]
        PipelineRegistry["Pipeline Registry<br/>standard/asset_based/etc."]
    end
    
    subgraph VideoGenPipelines["Video Generation Pipelines"]
        Standard["StandardPipeline<br/>pixelle_video/pipelines/standard.py"]
        AssetBased["AssetBasedPipeline<br/>pixelle_video/pipelines/asset_based.py"]
        LinearBase["LinearVideoPipeline<br/>pixelle_video/pipelines/linear.py"]
    end
    
    subgraph AIServiceLayer["AI Service Layer"]
        LLM["LLMService<br/>pixelle_video/services/llm.py"]
        TTS["TTSService<br/>pixelle_video/services/tts.py"]
        Media["MediaService<br/>pixelle_video/services/media.py"]
        HTMLGen["HTMLFrameGenerator<br/>pixelle_video/services/frame_html.py"]
    end
    
    subgraph CompositionLayer["Composition Layer"]
        FrameProc["FrameProcessor<br/>pixelle_video/core/frame_processor.py"]
        VideoSvc["VideoService<br/>pixelle_video/services/video.py"]
    end
    
    subgraph ExternalServices["External AI Services"]
        ComfyUI["ComfyUI<br/>Self-hosted/RunningHub"]
        LLMProviders["LLM Providers<br/>OpenAI/Qwen/DeepSeek/Ollama"]
        EdgeTTS["Microsoft Edge TTS<br/>Local synthesis"]
    end
    
    WebUI --> Core
    API --> Core
    CLI --> Core
    
    Core --> PipelineRegistry
    PipelineRegistry --> Standard
    PipelineRegistry --> AssetBased
    
    Standard -- inherits --> LinearBase
    AssetBased -- inherits --> LinearBase
    
    LinearBase --> LLM
    LinearBase --> TTS
    LinearBase --> Media
    LinearBase --> FrameProc
    
    FrameProc --> HTMLGen
    FrameProc --> VideoSvc
    
    LLM --> LLMProviders
    TTS --> EdgeTTS
    TTS --> ComfyUI
    Media --> ComfyUI
    
    HTMLGen --> Playwright["Playwright Chromium"]
```

The architecture follows a layered design:

1.  **User Interfaces**: Three access methods including a Streamlit Web UI, FastAPI REST API, and a CLI defined in `pyproject.toml` as `pixelle-video` [pyproject.toml:39-41]().
2.  **Core Orchestration**: `PixelleVideoCore` acts as the central service coordinator [pixelle_video/core.py:1-20]().
3.  **Pipeline Layer**: Implements generation logic. `LinearVideoPipeline` provides the base orchestration [pixelle_video/pipelines/linear.py:1-50]().
4.  **AI Services**: Specialized services for LLM interactions, TTS (including Edge-TTS and ComfyUI-based cloning), and Media generation [pixelle_video/services/tts.py:1-50](), [pixelle_video/services/media.py:1-50]().
5.  **Composition**: `FrameProcessor` handles the per-frame lifecycle [pixelle_video/core/frame_processor.py:1-50](), while `HTMLFrameGenerator` uses Playwright to render frames from HTML templates [pixelle_video/services/frame_html.py:39-57]().

**Sources:** [pyproject.toml:39-41](), [pixelle_video/services/frame_html.py:39-57](), [README_EN.md:62-71]()

## Video Generation Pipelines

Pixelle-Video utilizes modular pipelines to handle different creation workflows.

### StandardPipeline Workflow

The `StandardPipeline` is the primary entry point for topic-to-video generation. It follows a structured sequence:

```mermaid
flowchart TD
    Input["User Topic/Script"] --> ScriptGen["Script Generation<br/>LLMService"]
    ScriptGen --> PromptGen["Visual Prompt Generation<br/>LLMService"]
    PromptGen --> FrameLoop["Frame-by-Frame Processing<br/>FrameProcessor"]
    
    subgraph FrameProc["FrameProcessor.process_frame"]
        direction TB
        TTS["Audio Synthesis<br/>TTSService"] --> Media["Media Generation<br/>MediaService"]
        Media --> Render["HTML Rendering<br/>HTMLFrameGenerator"]
        Render --> Segment["Segment Encoding<br/>FFmpeg"]
    end
    
    FrameLoop --> FrameProc
    FrameProc --> Concat["Concatenation & BGM<br/>VideoService"]
    Concat --> Output["Final Video File"]
```

**Key optimizations:**
*   **Static Templates**: If a template is marked as static, media generation is skipped to save resources [README_EN.md:57-59]().
*   **Batching**: LLM prompt generation and certain media tasks are batched for efficiency.
*   **Parallelism**: Support for parallel processing via RunningHub for cloud-based generation [README_EN.md:45-46]().

### State Management

The `Storyboard` object serves as the central state container for a generation task. It tracks:
*   **Config**: Settings for LLM, TTS, and Media services.
*   **Frames**: A list of `StoryboardFrame` objects containing narration, generated prompts, and paths to intermediate assets (audio, images, video segments).
*   **Progress**: Task status and completion metadata.

**Sources:** [README_EN.md:62-71](), [pixelle_video/services/frame_html.py:173-194]()

## Core Components

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Orchestrator** | Entry point for all generation tasks | `PixelleVideoCore` |
| **HTML Renderer** | Converts HTML templates to images via Playwright | `HTMLFrameGenerator` |
| **Audio Engine** | Handles local Edge-TTS or ComfyUI voice cloning | `TTSService` |
| **Media Engine** | Interfaces with ComfyUI for Image/Video generation | `MediaService` |
| **Compositor** | Uses FFmpeg to merge audio, video, and BGM | `VideoService` |
| **Workflow Base** | Executes ComfyUI JSON workflows | `ComfyBaseService` |

**Sources:** [pixelle_video/services/frame_html.py:39-74](), [pyproject.toml:11-30]()

## HTML Template System

The `HTMLFrameGenerator` is a standout feature, allowing users to design video layouts using web technologies.

*   **Playwright Integration**: Uses headless Chromium to render HTML [pixelle_video/services/frame_html.py:44-57]().
*   **Parameter DSL**: Templates support a custom syntax `{{param:type=default}}` which is automatically parsed to create UI controls in the Web UI [pixelle_video/services/frame_html.py:173-194]().
*   **Media Meta Tags**: Templates can specify required media dimensions via `<meta name="template:media-width">` [pixelle_video/services/frame_html.py:123-155]().

**Sources:** [pixelle_video/services/frame_html.py:123-194]()

## Technology Stack

*   **Core**: Python 3.11+ [pyproject.toml:9]()
*   **UI**: Streamlit [pyproject.toml:21]()
*   **API**: FastAPI & Uvicorn [pyproject.toml:23-24]()
*   **Media**: FFmpeg (via `ffmpeg-python` and `moviepy`) [pyproject.toml:18, 28]()
*   **Browser**: Playwright (Chromium) [pyproject.toml:29]()
*   **AI Integration**: OpenAI SDK, ComfyKit [pyproject.toml:22, 26]()

**Sources:** [pyproject.toml:1-30]()

---

