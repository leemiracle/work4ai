<!-- source: DeepWiki mcp.deepwiki.com · repo ATH-MaaS/Pixelle-Video · page 3 Video Generation Pipeline · fetched 2026-11-19 -->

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

