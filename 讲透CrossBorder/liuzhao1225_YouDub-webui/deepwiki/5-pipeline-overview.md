<!-- source: DeepWiki mcp.deepwiki.com · repo liuzhao1225/YouDub-webui · page 5 Pipeline Overview · fetched 2026-11-17 -->

# Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/pipeline.py](backend/app/pipeline.py)
- [backend/app/stages.py](backend/app/stages.py)
- [backend/tests/test_pipeline.py](backend/tests/test_pipeline.py)

</details>



## Purpose and Scope

This document provides a technical overview of the video processing pipeline in `YouDub-webui`. The pipeline automates the transformation of source videos (YouTube, Bilibili, or local uploads) into dubbed versions in a target language. It is orchestrated by the `PipelineRunner` class, which manages state transitions across nine distinct stages, handles artifact caching, and ensures process persistence via a SQLite backend.

## Pipeline Architecture

The pipeline follows a strictly sequential execution model. Each stage produces specific files (artifacts) stored in a dedicated session directory.

### Pipeline Stage Sequence

The sequence of stages is defined in `backend/app/stages.py`.

```mermaid
graph TD
    S1["[download]<br/>Video Download"] --> S2["[separate]<br/>Demucs Audio Separation"]
    S2 --> S3["[asr]<br/>Whisper Transcription"]
    S3 --> S4["[asr_fix]<br/>Sentence Re-segmentation"]
    S4 --> S5["[translate]<br/>LLM Translation"]
    S5 --> S6["[split_audio]<br/>Vocal Segmenting"]
    S6 --> S7["[tts]<br/>VoxCPM Voice Synthesis"]
    S7 --> S8["[merge_audio]<br/>Audio Stretching & Mixing"]
    S8 --> S9["[merge_video]<br/>FFmpeg Video Assembly"]
```

Sources: [backend/app/stages.py:12-22](), [backend/app/pipeline.py:60-70]()

### Code Entity Mapping: Pipeline Orchestration

The `PipelineRunner` coordinates the transition between the high-level logic and specific code entities.

```mermaid
flowchart LR
    subgraph "Orchestration Layer"
        PR["PipelineRunner"]
        PA["PipelineArtifacts"]
    end

    subgraph "Execution Logic"
        RS["_run_stage()"]
        RC["_restore_cached_stage()"]
    end

    subgraph "Persistence"
        DB[("database.py")]
        FS["Session Directory"]
    end

    PR --> RS
    RS --> DB
    RS --> RC
    RC --> FS
    PA -.-> FS
```

Sources: [backend/app/pipeline.py:19-31](), [backend/app/pipeline.py:55-70](), [backend/app/pipeline.py:141-170]()

## Pipeline Orchestration

The `PipelineRunner` class is the central engine for task execution. It is initialized with a `task_id` and maintains an internal `PipelineArtifacts` dataclass to track file paths generated during the run.

### PipelineArtifacts
The `PipelineArtifacts` dataclass stores `Path` objects for all intermediate and final files, such as `video_file`, `vocals_file`, `asr_json`, and the `final_video`.

Sources: [backend/app/pipeline.py:18-31]()

### Caching and Resume Mechanism
The pipeline supports resuming from the last successful stage. 
1. **Status Check**: Before running a stage, `_run_stage` checks the database for a `"succeeded"` status. [backend/app/pipeline.py:142-147]()
2. **Artifact Restoration**: If a stage is cached, `_restore_cached_stage` verifies that the physical files exist in the session directory and populates the `PipelineArtifacts` object. [backend/app/pipeline.py:171-213]()
3. **Validation**: If a stage is marked as successful in the DB but the files are missing from disk, the pipeline raises a `RuntimeError` and marks the task as failed. [backend/app/pipeline.py:172-178]()

### Session Directory Structure
All processing occurs within a unique session directory inside the `WORKFOLDER`.

| Directory/File | Description |
| :--- | :--- |
| `media/video_source.mp4` | Original downloaded video. |
| `media/audio_vocals.wav` | Isolated vocal track from Demucs. |
| `metadata/asr.json` | Raw Whisper transcription. |
| `metadata/translation.json` | Translated segments. |
| `segments/tts/` | Individual synthesized audio clips. |
| `media/video_final.mp4` | The final dubbed output. |

Sources: [backend/app/pipeline.py:181-213](), [backend/tests/test_pipeline.py:19-35]()

## Pipeline Stages Detail

### 1. Video Download ([Video Download](#5.1))
Detects the source platform and uses `yt-dlp` to fetch the video and metadata. Local uploads use a `local://` URI scheme.
Sources: [backend/app/pipeline.py:221-236]()

### 2. Audio Separation ([Audio Separation](#5.2))
Uses the Demucs `htdemucs_ft` model to split the audio into `vocals` and `bgm`.
Sources: [backend/app/pipeline.py:238-251]()

### 3. Speech Recognition ([Speech Recognition](#5.3))
Utilizes Whisper (defaulting to `large-v3-turbo`) to generate a word-level timestamped transcript.
Sources: [backend/app/pipeline.py:253-261]()

### 4. Sentence Fixer ([Speech Recognition](#5.3))
The `asr_sentence_fixer` re-segments the raw Whisper output into grammatically correct sentences suitable for translation.
Sources: [backend/app/pipeline.py:263-271]()

### 5. Translation ([Translation](#5.4))
Sends the fixed transcript to an OpenAI-compatible API. It includes a preprocessing step for context (summarization) and handles parallel batch requests.
Sources: [backend/app/pipeline.py:273-289]()

### 6. Audio Splitting ([Text-to-Speech](#5.5))
Slices the original vocal track into segments based on the ASR timestamps to provide reference audio for TTS voice cloning.
Sources: [backend/app/pipeline.py:291-301]()

### 7. Text-to-Speech ([Text-to-Speech](#5.5))
Uses `VoxCPM2` to synthesize the translated text. It uses the segments from the previous step as voice cloning references.
Sources: [backend/app/pipeline.py:303-317]()

### 8. Audio Merging ([Video Synthesis](#5.6))
Stretches synthesized TTS audio to match original durations and mixes it with the background music (BGM) using `audiostretchy`.
Sources: [backend/app/pipeline.py:319-335]()

### 9. Video Synthesis ([Video Synthesis](#5.6))
The final assembly stage using FFmpeg. It combines the new audio track with the original video and burns in the translated subtitles.
Sources: [backend/app/pipeline.py:337-353]()

## Progress and Logging
The `PipelineRunner` provides real-time updates to the UI:
- **`stage_progress`**: Throttles database updates to at most once every 2 seconds to avoid overhead, unless the progress is 100%. [backend/app/pipeline.py:121-132]()
- **`log`**: Appends timestamped messages to a dedicated log file for each task. [backend/app/pipeline.py:34-41]()

Sources: [backend/app/pipeline.py:34-41](), [backend/app/pipeline.py:121-132]()

---

