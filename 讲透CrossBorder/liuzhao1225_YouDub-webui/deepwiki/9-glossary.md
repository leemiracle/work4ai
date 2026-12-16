<!-- source: DeepWiki mcp.deepwiki.com · repo liuzhao1225/YouDub-webui · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/web/public/qq-group-618246010.jpg](apps/web/public/qq-group-618246010.jpg)
- [backend/app/adapters/demucs.py](backend/app/adapters/demucs.py)
- [backend/app/adapters/ffmpeg.py](backend/app/adapters/ffmpeg.py)
- [backend/app/adapters/openai_translate.py](backend/app/adapters/openai_translate.py)
- [backend/app/adapters/voxcpm.py](backend/app/adapters/voxcpm.py)
- [backend/app/database.py](backend/app/database.py)
- [backend/app/pipeline.py](backend/app/pipeline.py)
- [backend/app/stages.py](backend/app/stages.py)
- [backend/tests/test_demucs_adapter.py](backend/tests/test_demucs_adapter.py)
- [backend/tests/test_ffmpeg.py](backend/tests/test_ffmpeg.py)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used in the YouDub-webui project. It serves as a reference for onboarding engineers to understand the specialized terminology and how it maps to specific code entities.

## Core Concepts

### Pipeline and Stages
The **Pipeline** is the core orchestration logic that transforms a source URL into a dubbed video. It consists of a fixed sequence of **Stages**, each responsible for a specific transformation (e.g., ASR, TTS).

*   **PipelineRunner**: The class that manages the execution of stages, error handling, and state persistence. [backend/app/pipeline.py:55-70]()
*   **STAGES**: A tuple of `StageSpec` objects defining the order and labels of the 9 processing steps. [backend/app/stages.py:12-22]()
*   **Stage Status**: Every stage transitions through `pending`, `running`, `succeeded`, or `failed`. [backend/app/database.py:49-54]()

### Artifacts and Sessions
*   **Session**: A unique directory within the `WORKFOLDER` dedicated to a single task. It typically follows a naming convention based on the uploader and video ID. [backend/app/pipeline.py:178-180]()
*   **PipelineArtifacts**: A dataclass used to track paths to intermediate files (JSONs, WAVs, MP4s) across the pipeline's lifespan. [backend/app/pipeline.py:18-31]()
*   **Workfolder**: The root directory defined in `.env` where all sessions are stored. [backend/app/config.py:10-10]()

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ASR Fix** | The process of re-segmenting raw Whisper word-level timestamps into clean, human-readable sentences suitable for translation. | [backend/app/stages.py:16-16]() |
| **BGM Mixing** | Combining the original background music (separated by Demucs) with the newly generated TTS audio using FFmpeg's `amix` filter. | [backend/app/adapters/ffmpeg.py:89-95]() |
| **CFG Value** | Classifier-Free Guidance value used in VoxCPM2 to control the strength of the text prompt relative to the reference audio. | [backend/app/adapters/voxcpm.py:80-80]() |
| **Hotwords** | Specific terminology or names extracted during the translation "preprocess" step to ensure consistency across the video. | [backend/app/adapters/openai_translate.py:26-29]() |
| **Netscape Format** | The specific cookie file format required by `yt-dlp` to authenticate with YouTube. | [README.md:85-85]() |
| **Portrait/Landscape** | Orientation detection used to adjust subtitle font sizes and vertical margins (`MarginV`). | [backend/app/adapters/ffmpeg.py:221-227]() |
| **Reference Audio** | A short clip of the original speaker's voice used by VoxCPM to clone the vocal characteristics for TTS. | [backend/app/adapters/voxcpm.py:41-48]() |
| **Stale Task** | A task left in a `running` or `queued` state in the DB after a backend crash/restart, which must be marked as `failed`. | [backend/app/database.py:102-128]() |

## Domain Mapping: Natural Language to Code

The following diagrams bridge the gap between high-level system concepts and the actual implementation entities in the codebase.

### Task Lifecycle Mapping
This diagram shows how a user's "Task" is represented across the Database and the Execution Worker.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTask["A Video Dubbing Job"]
    end

    subgraph "Code Entity Space (Database)"
        DB_Task["tasks table (id, status, current_stage)"]
        DB_Stages["task_stages table (task_id, name, progress)"]
    end

    subgraph "Code Entity Space (Execution)"
        Runner["PipelineRunner class"]
        Artifacts["PipelineArtifacts dataclass"]
        Worker["Worker (Single-thread FIFO)"]
    end

    UserTask -->|POST /api/tasks| DB_Task
    DB_Task -->|Foreign Key| DB_Stages
    Worker -->|Instantiates| Runner
    Runner -->|Updates| DB_Task
    Runner -->|Tracks| Artifacts
```
**Sources:** [backend/app/database.py:31-57](), [backend/app/pipeline.py:55-58]()

### Media Processing Data Flow
This diagram maps the conceptual "Audio/Video Pipeline" to the specific adapter functions and file system entities.

```mermaid
graph LR
    subgraph "System Logic"
        Download["Download Stage"]
        Separate["Separation Stage"]
        TTS["Synthesis Stage"]
        Merge["Final Merge"]
    end

    subgraph "Code Entities (Adapters)"
        YTDLP["yt-dlp adapter"]
        Demucs["separate_audio()"]
        VoxCPM["generate_tts()"]
        FFmpeg["merge_video()"]
    end

    subgraph "File System (Session Path)"
        V_Src["video_source.mp4"]
        A_Voc["audio_vocals.wav"]
        A_BGM["audio_bgm.wav"]
        A_Dub["audio_dubbing.wav"]
        V_Fin["video_final.mp4"]
    end

    Download --> YTDLP --> V_Src
    Separate --> Demucs --> A_Voc & A_BGM
    TTS --> VoxCPM --> A_Dub
    Merge --> FFmpeg --> V_Fin
```
**Sources:** [backend/app/pipeline.py:181-205](), [backend/app/adapters/demucs.py:27-31](), [backend/app/adapters/ffmpeg.py:89-95](), [backend/app/adapters/voxcpm.py:51-56]()

## Component Glossary

### Demucs
A source submodule used for music source separation. It extracts `vocals` and `bgm` (Background Music) from the source audio.
*   **Implementation**: `separate_audio` in `backend/app/adapters/demucs.py`.
*   **Progress Calculation**: Derived from `model_idx_in_bag` and `shift_idx`. [backend/app/adapters/demucs.py:15-24]()

### VoxCPM2
The Text-to-Speech (TTS) engine used for voice cloning.
*   **Reference Selection**: It attempts to use the original vocal segment as a reference; if too short (defined by `VOXCPM_MIN_REFERENCE_MS`), it falls back to the longest available segment. [backend/app/adapters/voxcpm.py:41-48]()
*   **Model Loading**: Models are downloaded via `modelscope` and cached in `MODEL_CACHE_DIR`. [backend/app/adapters/voxcpm.py:22-25]()

### FFmpeg Adapter
Handles complex audio stretching, mixing, and subtitle burning.
*   **Subtitle Splitting**: Logic to break long translated sentences into SRT fragments based on punctuation and protected pairs (like brackets). [backend/app/adapters/ffmpeg.py:115-125]()
*   **Styling**: Automatically selects fonts (e.g., `Noto Sans CJK SC` for Chinese) and sizes based on video orientation. [backend/app/adapters/ffmpeg.py:19-27]()

**Sources:**
- [backend/app/pipeline.py:18-31]()
- [backend/app/stages.py:12-22]()
- [backend/app/database.py:31-65]()
- [backend/app/adapters/demucs.py:15-24]()
- [backend/app/adapters/ffmpeg.py:19-27]()
- [backend/app/adapters/voxcpm.py:41-48]()
- [backend/app/adapters/openai_translate.py:26-39]()