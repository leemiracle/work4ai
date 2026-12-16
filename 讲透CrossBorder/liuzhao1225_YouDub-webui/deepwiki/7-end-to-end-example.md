<!-- source: DeepWiki mcp.deepwiki.com · repo liuzhao1225/YouDub-webui · page 7 End-to-End Example · fetched 2026-11-17 -->

# End-to-End Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/web/public/qq-group-618246010.jpg](apps/web/public/qq-group-618246010.jpg)
- [backend/app/pipeline.py](backend/app/pipeline.py)
- [scripts/run_pipeline.py](scripts/run_pipeline.py)

</details>



This page provides a complete technical walkthrough of the **YouDub-webui** pipeline. It tracks a single YouTube URL through the internal state machine, illustrating how the `PipelineRunner` orchestrates nine distinct stages, manages the filesystem artifacts, and handles recovery.

## Execution Flow Overview

The pipeline is managed by the `PipelineRunner` class [backend/app/pipeline.py:55-70](). When a task is started, it transitions from `queued` to `running` and sequentially executes stages defined in `STAGES` [backend/app/stages.py:14-25]().

```mermaid
sequenceDiagram
    participant U as User (Web UI)
    participant DB as SQLite (database.py)
    participant W as Worker (worker.py)
    participant R as PipelineRunner (pipeline.py)
    participant S as Stages (stages.py)

    U->>DB: POST /api/tasks (URL)
    DB-->>U: task_id
    W->>DB: Fetch next task
    W->>R: run(task_id)
    R->>DB: update_task(status="running")
    loop For each Stage in STAGES
        R->>S: Execute stage handler
        S->>R: Update progress/artifacts
        R->>DB: update_stage(status="succeeded")
    end
    R->>DB: update_task(status="succeeded")
```
Sources: [backend/app/pipeline.py:72-92](), [backend/app/database.py:126-138]()

## Step-by-Step Stage Walkthrough

### 1. Download (`download`)
The pipeline detects the source using `detect_source` [backend/app/sources.py:101-112](). It uses `yt-dlp` to download the video and metadata.
*   **Artifacts**: `session/media/video_source.mp4`, `session/metadata/info.json`.
*   **Key Function**: `_download` [backend/app/pipeline.py:202-225]().

### 2. Audio Separation (`separate`)
The `separate_audio` function calls the **Demucs** model (via the `demucs` submodule) to extract vocals and background music (BGM).
*   **Artifacts**: `session/media/audio_vocals.wav`, `session/media/audio_bgm.wav`.
*   **Key Function**: `_separate` [backend/app/pipeline.py:227-241]().

### 3. Speech Recognition (`asr`)
The system loads the **Whisper** model (default `large-v3-turbo`) to generate word-level timestamps.
*   **Artifacts**: `session/metadata/asr.json`.
*   **Key Function**: `_asr` [backend/app/pipeline.py:243-255]().

### 4. Sentence Correction (`asr_fix`)
The `asr_sentence_fixer` processes the raw ASR JSON to merge fragments into clean, punctuated sentences.
*   **Artifacts**: `session/metadata/asr_fixed.json`.
*   **Key Function**: `_asr_fix` [backend/app/pipeline.py:257-268]().

### 5. Translation (`translate`)
The pipeline sends the fixed transcript to an OpenAI-compatible API. It uses `translate_batch` for parallel processing [backend/app/translate.py:173-195]().
*   **Artifacts**: `session/metadata/translation.json`.
*   **Key Function**: `_translate` [backend/app/pipeline.py:270-281]().

### 6. Audio Splitting (`split_audio`)
The original `audio_vocals.wav` is sliced into individual segments based on the ASR timestamps to serve as references for voice cloning.
*   **Artifacts**: `session/media/vocals/*.wav`.
*   **Key Function**: `_split_audio` [backend/app/pipeline.py:283-294]().

### 7. Text-to-Speech (`tts`)
The **VoxCPM2** model generates new audio for each translated sentence. It attempts to clone the speaker's voice using the split segments as references.
*   **Artifacts**: `session/media/tts/*.wav`.
*   **Key Function**: `_tts` [backend/app/pipeline.py:296-308]().

### 8. Audio Merging (`merge_audio`)
Synthesized segments are stretched/compressed using `audiostretchy` to match original timing and mixed with the original BGM using FFmpeg `amix`.
*   **Artifacts**: `session/media/audio_dubbing.wav`.
*   **Key Function**: `_merge_audio` [backend/app/pipeline.py:310-323]().

### 9. Video Synthesis (`merge_video`)
The final stage burns subtitles into the video and muxes the dubbed audio. Subtitles are styled based on video orientation (Vertical vs. Horizontal) [backend/app/ffmpeg.py:254-281]().
*   **Artifacts**: `session/final_video.mp4`.
*   **Key Function**: `_merge_video` [backend/app/pipeline.py:325-341]().

## Artifact & Data Mapping

This diagram maps the logical pipeline stages to the specific code entities and the files they produce in the `WORKFOLDER`.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        P_RUN["PipelineRunner (pipeline.py)"]
        F_EXT["ffmpeg.py / extract_audio"]
        D_SEP["demucs_adapter.py / separate_audio"]
        W_ASR["whisper_adapter.py / transcribe"]
        T_LLM["translate.py / translate_batch"]
        V_TTS["voxcpm_adapter.py / generate_tts"]
    end

    subgraph "Filesystem (WORKFOLDER)"
        SESS["session_id/"]
        S_VID["media/video_source.mp4"]
        S_VOC["media/audio_vocals.wav"]
        S_BGM["media/audio_bgm.wav"]
        S_ASR["metadata/asr.json"]
        S_TRN["metadata/translation.json"]
        S_FIN["final_video.mp4"]
    end

    P_RUN -->|calls| F_EXT
    F_EXT -->|creates| S_VID
    P_RUN -->|calls| D_SEP
    D_SEP -->|creates| S_VOC
    D_SEP -->|creates| S_BGM
    P_RUN -->|calls| W_ASR
    W_ASR -->|creates| S_ASR
    P_RUN -->|calls| T_LLM
    T_LLM -->|creates| S_TRN
    P_RUN -->|calls| S_FIN
```
Sources: [backend/app/pipeline.py:18-31](), [backend/app/pipeline.py:171-200](), [backend/app/ffmpeg.py:18-35]()

## Resume-After-Failure Workflow

The `PipelineRunner` supports incremental resumes. If a task fails at Stage 7 (TTS), the user can click "Resume" in the Web UI.

1.  **Request**: The frontend calls `POST /api/tasks/{id}/resume` [backend/app/main.py:184-192]().
2.  **Check**: `_run_stage` checks the database for existing stage statuses [backend/app/pipeline.py:141-147]().
3.  **Restore**: For stages marked `succeeded`, `_restore_cached_stage` populates the `PipelineArtifacts` dataclass by verifying files exist on disk [backend/app/pipeline.py:171-200]().
4.  **Execute**: The runner skips completed stages and starts exactly at the failed stage.

| Stage Name | Success Criteria for Cache Reuse |
| :--- | :--- |
| `download` | `video_source.mp4` exists |
| `separate` | `audio_vocals.wav` and `audio_bgm.wav` exist |
| `asr` | `asr.json` exists |
| `translate` | `translation.json` exists |

Sources: [backend/app/pipeline.py:141-170](), [backend/app/database.py:226-241]()

## Example Directory Structure

For a task with ID `yt-12345`, the `WORKFOLDER` will contain:

```text
WORKFOLDER/
└── yt-12345/
    ├── logs.txt              # Combined task logs [pipeline.py:34-40]
    ├── media/
    │   ├── video_source.mp4  # Original video
    │   ├── audio_vocals.wav  # Extracted speech
    │   ├── audio_bgm.wav     # Extracted music
    │   ├── vocals/           # Split segments for TTS reference
    │   ├── tts/              # Synthesized segments
    │   └── audio_dubbing.wav # Final mixed audio
    ├── metadata/
    │   ├── info.json         # yt-dlp metadata
    │   ├── asr.json          # Raw Whisper output
    │   ├── asr_fixed.json    # Re-segmented sentences
    │   └── translation.json  # LLM translated text
    └── final_video.mp4       # Final output with subtitles
```
Sources: [backend/app/pipeline.py:18-31](), [backend/app/config.py:11-20]()

---

