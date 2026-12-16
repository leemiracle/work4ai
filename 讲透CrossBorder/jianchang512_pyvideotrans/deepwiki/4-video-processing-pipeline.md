<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/pyvideotrans · page 4 Video Processing Pipeline · fetched 2026-11-17 -->

# Video Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/__init__.py](videotrans/__init__.py)
- [videotrans/component/onlyone_set_recogn2.py](videotrans/component/onlyone_set_recogn2.py)
- [videotrans/task/_base.py](videotrans/task/_base.py)
- [videotrans/task/job.py](videotrans/task/job.py)
- [videotrans/task/mult_video.py](videotrans/task/mult_video.py)
- [videotrans/task/only_one.py](videotrans/task/only_one.py)
- [videotrans/task/trans_create.py](videotrans/task/trans_create.py)
- [videotrans/util/tools.py](videotrans/util/tools.py)

</details>



This document describes the core video processing pipeline that transforms input videos into translated and dubbed output videos. The pipeline orchestrates speech recognition, translation, text-to-speech synthesis, and media processing to create fully localized video content.

For information about the main workflow orchestrator class, see [TransCreate Workflow Orchestration](#4.1). For details about media processing and FFmpeg integration, see [Media Processing and FFmpeg Integration](#4.2). For advanced synchronization techniques, see [Audio-Video Synchronization](#4.3).

## Pipeline Overview

The video processing pipeline consists of several main stages that transform a source video into a translated and dubbed target video. In the multi-video mode, these stages are orchestrated by a multi-worker queue architecture.

```mermaid
graph LR
    INPUT["Input Video"] --> PREPARE["WorkerPrepare<br/>prepare()"]
    PREPARE --> RECOGN["WorkerRegcon<br/>recogn()"]
    RECOGN --> DIARIZ["WorkerDiariz<br/>diariz()"]
    DIARIZ --> TRANS["WorkerTrans<br/>trans()"]
    TRANS --> DUBBING["WorkerDubb<br/>dubbing()"]
    DUBBING --> ALIGN["WorkerAlign<br/>align()"]
    ALIGN --> RECOGN2["WorkerRegcon2Pass<br/>recogn2pass()"]
    RECOGN2 --> ASSEMBLY["WorkerAssemb<br/>assembling()"]
    ASSEMBLY --> DONE["WorkerTaskDone<br/>task_done()"]
    
    subgraph "Support Services"
        RECOGNITION["Recognition Services<br/>BaseRecogn Providers"]
        TRANSLATOR["Translation Services<br/>BaseTrans Providers"]
        TTS["TTS Services<br/>BaseTTS Providers"]
        MEDIA["Media Processing<br/>FFmpeg Utilities"]
    end
    
    RECOGN -.-> RECOGNITION
    TRANS -.-> TRANSLATOR
    DUBBING -.-> TTS
    PREPARE -.-> MEDIA
    ASSEMBLY -.-> MEDIA
    
    subgraph "File Artifacts"
        SOURCE_WAV["source_wav<br/>Extracted Audio"]
        SOURCE_SRT["source_sub<br/>Recognized Subtitles"]
        TARGET_SRT["target_sub<br/>Translated Subtitles"]
        TARGET_WAV["target_wav<br/>Dubbed Audio"]
        NOVOICE_MP4["novoice_mp4<br/>Video Without Audio"]
        FINAL_MP4["targetdir_mp4<br/>Complete Output"]
    end
    
    PREPARE --> SOURCE_WAV
    PREPARE --> NOVOICE_MP4
    RECOGN --> SOURCE_SRT
    TRANS --> TARGET_SRT
    DUBBING --> TARGET_WAV
    ASSEMBLY --> FINAL_MP4
```

**Pipeline Stage Overview**

| Stage | Worker Class | Method | Purpose |
|-------|--------------|--------|---------|
| **Prepare** | `WorkerPrepare` | `prepare()` | Audio/video separation and info gathering |
| **Recognition** | `WorkerRegcon` | `recogn()` | Speech-to-text conversion (ASR) |
| **Diarization** | `WorkerDiariz` | `diariz()` | Speaker identification and assignment |
| **Translation** | `WorkerTrans` | `trans()` | Subtitle translation (MT) |
| **Dubbing** | `WorkerDubb` | `dubbing()` | Text-to-speech synthesis (TTS) |
| **Alignment** | `WorkerAlign` | `align()` | Audio-video synchronization and speed adjustment |
| **2nd Pass ASR** | `WorkerRegcon2Pass` | `recogn2pass()` | Recognition of dubbed audio for alignment verification |
| **Assembly** | `WorkerAssemb` | `assembling()` | Final muxing of audio, video, and subtitles |
| **Completion** | `WorkerTaskDone` | `task_done()` | Cleanup and success notification |

Sources: [videotrans/task/job.py:69-205](), [videotrans/task/trans_create.py:168-540]()

## TransCreate Orchestration

The `TransCreate` class (inheriting from `BaseTask`) serves as the primary task object containing the state and logic for a single video translation job. It encapsulates the `TaskCfgVTT` configuration and tracks the progress of subtitles and audio segments.

```mermaid
graph TB
    subgraph "TransCreate Entity"
        TC["TransCreate Class"]
        CFG["cfg: TaskCfgVTT"]
        S_SRT["source_srt_list: List"]
        T_SRT["target_srt_list: List"]
        Q_TTS["queue_tts: List"]
    end

    subgraph "Execution Logic (BaseTask Interface)"
        TC --> PREP["prepare()"]
        TC --> REC["recogn()"]
        TC --> DIA["diariz()"]
        TC --> TRA["trans()"]
        TC --> DUB["dubbing()"]
        TC --> ALI["align()"]
        TC --> ASM["assembling()"]
    end

    subgraph "Control Logic (Flags)"
        SR["should_recogn: bool"]
        ST["should_trans: bool"]
        SD["should_dubbing: bool"]
        SH["should_hebing: bool"]
    end

    CFG --> SR
    CFG --> ST
    CFG --> SD
    CFG --> SH
```

**Key TransCreate Attributes**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `cfg` | `TaskCfgVTT` | Dataclass holding all UI-passed parameters and calculated file paths |
| `video_info` | `Dict` | Metadata retrieved via `get_video_info()` (fps, codec, duration) |
| `source_srt_list` | `List[SrtItem]` | Internal representation of recognized subtitles |
| `target_srt_list` | `List[SrtItem]` | Internal representation of translated subtitles |
| `queue_tts` | `List[Dict]` | Queue of segments for TTS, including timing and role info |
| `should_dubbing` | `bool` | Calculated flag based on `voice_role` and `target_language_code` |

Sources: [videotrans/task/trans_create.py:31-63](), [videotrans/task/_base.py:14-32]()

## Data Flow and File Management

The pipeline manages a complex set of file artifacts within a dedicated cache folder (`self.cfg.cache_folder`) and a target directory (`self.cfg.target_dir`).

**File Path Configuration**

| File Type | Config Attribute | Purpose |
|-----------|------------------|---------|
| **Source Audio** | `cfg.source_wav` | PCM Wav extracted from video for ASR |
| **Source Subtitles** | `cfg.source_sub` | The `.srt` file generated after `recogn()` |
| **Target Subtitles** | `cfg.target_sub` | The `.srt` file generated after `trans()` |
| **Dubbed Audio** | `cfg.target_wav` | The combined dubbed audio file before muxing |
| **Silent Video** | `cfg.novoice_mp4` | Video stream extracted without audio for final assembly |
| **Final Output** | `cfg.targetdir_mp4` | The final localized video file |

Sources: [videotrans/task/trans_create.py:92-111]()

## Interactive Single-Video Mode

While the multi-worker queue handles batch processing, the `Worker` class in `videotrans/task/only_one.py` provides an interactive mode for single videos. This mode allows for human intervention at critical "pause points" to manually correct subtitles or audio before proceeding.

- **Pause Point 1**: After `recogn()` and `diariz()`. Allows editing the source subtitles.
- **Pause Point 2**: After `trans()`. Allows editing the target subtitles before TTS.
- **Pause Point 3**: After `dubbing()`. Allows checking and re-generating specific dubbed segments.
- **Pause Point 4**: After `recogn2pass()`. Allows final subtitle timing verification.

The interaction is managed via `app_cfg.task_countdown`, which holds the pipeline while the user interacts with dialogs like `EditRecognResultDialog2`.

Sources: [videotrans/task/only_one.py:53-125](), [videotrans/component/onlyone_set_recogn2.py:14-36]()

## Error Handling and Progress Tracking

The pipeline uses a robust error handling system defined in `BaseWorker`. When a stage fails, it captures the exception, maps it to a user-friendly message via `get_msg_from_except()`, and notifies the UI.

- **Progress Signals**: A background thread in `TransCreate` periodically emits progress updates to the UI based on `self.precent`.
- **Worker Isolation**: Each stage runs in its own `QThread` (multi-video) or a managed single thread (only-one), preventing UI freezes.
- **Cleanup**: On successful completion or fatal error, `set_end()` handles the deletion of the `cache_folder` if configured.

Sources: [videotrans/task/job.py:42-66](), [videotrans/task/trans_create.py:157-165](), [videotrans/task/_base.py:113-130]()

---

