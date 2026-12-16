<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 20 Captioner System · fetched 2026-11-19 -->

# Captioner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions_built_in/captioner/BaseCaptioner.py](extensions_built_in/captioner/BaseCaptioner.py)
- [extensions_built_in/captioner/Qwen3OmniCaptioner.py](extensions_built_in/captioner/Qwen3OmniCaptioner.py)
- [extensions_built_in/captioner/Qwen3VLCaptioner.py](extensions_built_in/captioner/Qwen3VLCaptioner.py)
- [scripts/convert_vllm_to_comfy.py](scripts/convert_vllm_to_comfy.py)
- [ui/src/components/CaptionSimpleJob.tsx](ui/src/components/CaptionSimpleJob.tsx)
- [ui/src/helpers/captionJobConfig.ts](ui/src/helpers/captionJobConfig.ts)
- [ui/src/helpers/captionOptions.ts](ui/src/helpers/captionOptions.ts)

</details>



The **Captioner System** is an automated pipeline within the AI Toolkit designed for dataset preparation. It allows users to generate high-quality descriptive captions for raw images, videos, and audio files, which are essential for training diffusion and multimodal models. The system is built on a modular architecture that supports various AI backends, ranging from visual language models (VLMs) like Qwen3-VL to specialized audio analyzers and multimodal models like Qwen3-Omni.

## Purpose and Scope
The primary goal of the system is to automate the labor-intensive task of manual labeling. It supports:
- **Visual Captioning:** Generating detailed natural language descriptions for images and videos.
- **Audio Analysis:** Transcribing lyrics and detecting musical metadata (BPM, Key) [ui/src/helpers/captionOptions.ts:23]().
- **Multimodal Video/Audio:** Using models like Qwen3-Omni to describe visual motion, camera work, and ambient soundscapes simultaneously [ui/src/helpers/captionOptions.ts:38-52]().
- **Thinking Models:** Support for reasoning-based captioning with dedicated token budget management to ensure the final caption gets the full token allocation regardless of reasoning length [extensions_built_in/captioner/Qwen3OmniCaptioner.py:67-76](), [extensions_built_in/captioner/Qwen3VLCaptioner.py:32-47]().
- **Progress Tracking:** Managing large-scale datasets via an integrated SQLite database for resume-and-skip functionality [extensions_built_in/captioner/BaseCaptioner.py:64-75]().

---

## System Architecture

The system is centered around the `BaseCaptioner` class, which inherits from `BaseExtensionProcess` [extensions_built_in/captioner/BaseCaptioner.py:59-60](). It orchestrates the lifecycle of a captioning job, including model loading, file discovery, and the main processing loop.

### System Components and Code Entities
The following diagram illustrates how the natural language concepts of "Captioning" map to specific code entities and their relationships.

Title: Captioner Architecture Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dataset Folder"]
        B["Auto-Captioning"]
        C["Progress Resume"]
    end

    subgraph "Code Entity Space"
        D["BaseCaptioner (Class)"]
        E["CaptionConfig (Dataclass)"]
        F["SQLite DB (aitk_db.db)"]
        G["run_caption_loop (Method)"]
    end

    A -->|Path provided to| E
    B -->|Executed by| D
    C -->|Tracked via| F
    D -->|Uses| E
    D -->|Iterates via| G
    G -->|Checks status in| F
```
Sources: [extensions_built_in/captioner/BaseCaptioner.py:22-58](), [extensions_built_in/captioner/BaseCaptioner.py:120-138]()

### The Captioning Workflow
1.  **Configuration:** A `CaptionConfig` object is initialized with parameters like `model_name_or_path`, `device`, `quantize`, `batch_size`, and `caption_prompt` [extensions_built_in/captioner/BaseCaptioner.py:22-57]().
2.  **File Discovery:** The system recursively scans the `path_to_caption` for files matching specified extensions (e.g., `.jpg`, `.mp4`, `.mp3`) [extensions_built_in/captioner/BaseCaptioner.py:28-30](), [extensions_built_in/captioner/BaseCaptioner.py:108]().
3.  **Database Sync:** If running via the Web UI, it checks the SQLite database at `sqlite_db_path` to track progress and skip files already captioned [extensions_built_in/captioner/BaseCaptioner.py:64-75](), [extensions_built_in/captioner/BaseCaptioner.py:109-112]().
4.  **Processing Loop:** The `run_caption_loop` calls backend-specific implementations of `get_caption_for_file` [extensions_built_in/captioner/BaseCaptioner.py:120-138]().
5.  **Persistence:** Captions are saved as sidecar files (e.g., `image.txt` or `image.json`) alongside the original media [extensions_built_in/captioner/BaseCaptioner.py:151-159]().

For details on the base class and lifecycle management, see [BaseCaptioner Architecture](#20.1).

---

## Available Backends

The toolkit provides several specialized backends for different media types. Backends are registered as extensions and discovered via `AI_TOOLKIT_EXTENSIONS` [extensions_built_in/captioner/__init__.py:52-57]().

### Backend Dispatch Logic
Backends are selected based on the `type` specified in the job configuration. The Web UI uses `handleCaptionerTypeChange` to update defaults and repair configuration keys when a user selects a new backend [ui/src/helpers/captionJobConfig.ts:52-80]().

Title: Backend Registry and Dispatch
```mermaid
graph LR
    subgraph "Backend Selection"
        Config["CaptionJobConfig"] --> Dispatch{"Captioner Type"}
        Dispatch --> QwenO["Qwen3OmniCaptioner"]
        Dispatch --> QwenV["Qwen3VLCaptioner"]
        Dispatch --> Ideo["Ideogram4Captioner"]
        Dispatch --> Ace["AceStepCaptioner"]
    end

    subgraph "Code Entities"
        QwenOExt["Qwen3OmniCaptionerExtension"]
        QwenVExt["Qwen3VLCaptionerExtension"]
        IdeoExt["Ideogram4CaptionerExtension"]
        AceExt["AceStepCaptionerExtension"]
    end

    QwenO -.-> QwenOExt
    QwenV -.-> QwenVExt
    Ideo -.-> IdeoExt
    Ace -.-> AceExt
```
Sources: [extensions_built_in/captioner/__init__.py:4-57](), [ui/src/helpers/captionJobConfig.ts:52-80]()

### Summary of Backends
| Backend | Media Type | Key Features |
| :--- | :--- | :--- |
| **Qwen3-Omni** | Video/Image/Audio | Unified multimodal understanding. Supports `convrot8` quantization and `OstrisQwen3OmniThinker` for static-cache-safe reasoning [extensions_built_in/captioner/Qwen3OmniCaptioner.py:47-64](), [extensions_built_in/captioner/Qwen3OmniCaptioner.py:94-104](). |
| **Qwen3-VL** | Image/Video | High-performance visual captioning with support for "thinking" reasoning blocks [extensions_built_in/captioner/Qwen3VLCaptioner.py:50-155](). |
| **Ideogram 4** | Image | Generates high-fidelity descriptions for Ideogram-style training, including verbatim text transcription [ui/src/helpers/captionOptions.ts:73-74](). |
| **AceStep** | Audio | Specialized for music, detecting BPM, key, and transcribing lyrics [extensions_built_in/captioner/__init__.py:4-13](). |

For implementation details and model-specific configurations, see [Captioner Backends](#20.2).

---

## Web UI Integration

The toolkit includes a comprehensive UI for managing captioning jobs, typically via a `CaptionSimpleJob` component [ui/src/components/CaptionSimpleJob.tsx:32]().

- **Configuration Interface:** Allows selecting captioner types, setting model paths, and toggling quantization (e.g., `qtype: convrot8`) [ui/src/components/CaptionSimpleJob.tsx:44-51](), [ui/src/components/CaptionSimpleJob.tsx:114-127]().
- **Prompt Presets:** Provides standard prompts for different training targets, such as MiniMax T2VA format which requires specific fields like `integrated_multimodal_description`, `overall_soundscape`, and `non_diegetic_music` [ui/src/helpers/captionOptions.ts:38-68]().
- **Performance Tuning:** Controls for `batch_size`, `max_res`, and `max_new_tokens` to balance quality and GPU throughput [ui/src/components/CaptionSimpleJob.tsx:142-186]().

For more details on the UI components and job flow, see [Captioning UI and Job Flow](#20.3).

---

## Structured Data Formats

While most backends produce plain text `.txt` files, the system supports complex requirements:

### Thinking Models Support
The `BatchThinkingBudgetCriteria` in `Qwen3OmniCaptioner` and `ThinkingBudgetCriteria` in `Qwen3VLCaptioner` ensure that models which reason before answering (e.g., `Qwen3-Omni-30B-A3B-Thinking`) do not consume their entire output budget on reasoning tokens by starting the `max_new_tokens` count only after the `</think>` token [extensions_built_in/captioner/Qwen3OmniCaptioner.py:67-91](), [extensions_built_in/captioner/Qwen3VLCaptioner.py:32-47]().

### Quantization and Optimization
To fit large 30B+ models on consumer hardware, the toolkit supports `convrot8` (int8) quantization [extensions_built_in/captioner/Qwen3OmniCaptioner.py:47-64](). This quantization scheme is compatible with ComfyUI's `int8_tensorwise` + `convrot` layout, allowing for bit-identical loading and saving of models [scripts/convert_vllm_to_comfy.py:1-36](). For Qwen3-VL, the system swaps slow `Conv3d` patch embeddings for fast linear equivalents via `patch_qwen_vl_patch_embed` to improve inference speed [extensions_built_in/captioner/Qwen3VLCaptioner.py:61-62]().

---

## Child Pages
- [BaseCaptioner Architecture](#20.1) — Details on the `BaseCaptioner` class, async execution, and SQLite progress management.
- [Captioner Backends](#20.2) — Technical documentation for Qwen3-VL, Qwen3-Omni, Ideogram 4, and AceStep implementations.
- [Captioning UI and Job Flow](#20.3) — Document CaptionSimpleJob, captionJobConfig.ts, captionOptions.ts grouping, CaptionDatasetModal, CaptionMonitor, IdeogramCaptionSidebar, and the caption API routes that read and write caption files.

---

