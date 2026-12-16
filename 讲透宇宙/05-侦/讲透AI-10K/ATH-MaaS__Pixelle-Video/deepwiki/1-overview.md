<!-- source: DeepWiki mcp.deepwiki.com · repo ATH-MaaS/Pixelle-Video · page 1 Overview · fetched 2026-11-19 -->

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

