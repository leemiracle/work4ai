<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 3 System Architecture · fetched 2026-11-17 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/asr_backend/elevenlabs_asr.py](core/asr_backend/elevenlabs_asr.py)
- [core/utils/models.py](core/utils/models.py)
- [docs/pages/docs/start.en-US.md](docs/pages/docs/start.en-US.md)
- [docs/pages/docs/start.zh-CN.md](docs/pages/docs/start.zh-CN.md)
- [install.py](install.py)
- [requirements.txt](requirements.txt)
- [st.py](st.py)

</details>



## Purpose and Scope

This document provides a high-level overview of VideoLingo's system architecture, detailing the core components, processing pipelines, and integration points. It explains how different modules interact to transform videos from one language to another with high-quality subtitles and dubbing.

For deep technical details on specific modules, see the child pages:
- [Core Components](#3.1) — Detailed explanation of pipeline modules and idempotency patterns.
- [Data Flow and Processing Pipeline](#3.2) — Explanation of the sequential stages and intermediate file artifacts.

## High-Level Architecture Overview

VideoLingo follows a modular architecture centered around a Streamlit interface (`st.py`) that coordinates multiple processing pipelines using a `TaskRunner` state machine [st.py:15]().

### System Components Diagram

```mermaid
graph TD
    User(("User")) --> |"Interacts with"| UI["Streamlit UI (st.py)"]
    
    subgraph "Core Components"
        UI --> VideoInput["Video Input (_1_ytdlp.py)"]
        UI --> ConfigPanel["Configuration (sidebar_setting.py)"]
        UI --> TextPipeline["Text Pipeline (_2_asr.py to _7_sub_into_vid.py)"]
        UI --> AudioPipeline["Audio Pipeline (_8_1_audio_task.py to _12_dub_to_vid.py)"]
        
        VideoInput --> |"Download"| VideoFiles[("output/ folder")]
        ConfigPanel --> |"Read/Write"| ConfigDB[("config.yaml")]
        TextPipeline --> |"SRT/Logs"| OutputFiles[("output/log/")]
        AudioPipeline --> |"WAV/MP3"| AudioFiles[("output/audio/")]
    end
    
    subgraph "External Services"
        LLM["LLM Services\n(ask_gpt.py)"]
        ASR["Speech Recognition\n(whisperX_local.py / elevenlabs_asr.py)"]
        TTS["TTS Services\n(tts_main.py)"]
    end
    
    TextPipeline <--> LLM
    TextPipeline <--> ASR
    AudioPipeline <--> TTS
    
    ConfigDB -.-> |"Controls"| TextPipeline
    ConfigDB -.-> |"Controls"| AudioPipeline
    ConfigDB -.-> |"API Keys"| LLM
```

Sources: [st.py:1-12](), [README.md:13-42](), [core/utils/models.py:19-26](), [core/asr_backend/elevenlabs_asr.py:67-72]()

## Core Components

VideoLingo is composed of four main subsystems, each responsible for a distinct part of the video localization process:

### 1. Video Input Processing
This component handles video acquisition through `yt-dlp` for YouTube downloads or local file detection. It ensures the workspace is prepared for transcription.
- **Key File**: `core/_1_ytdlp.py`
- **Functions**: `download_video_ytdlp`, `find_video_files` [core/_1_ytdlp.py:26-62]()

### 2. Configuration and State Management
Manages `config.yaml` settings and handles long-running tasks via a state machine. The `TaskRunner` manages states like `idle`, `running`, `paused`, and `error` [st.py:39-99]().
- **Key Files**: `core/utils/config_utils.py`, `core/st_utils/task_runner.py`
- **Constants**: File path constants are centralized in `core/utils/models.py` [core/utils/models.py:5-33]().

### 3. Text Processing Pipeline
The core intelligence of the system, transforming audio into high-quality translated subtitles. It uses a multi-stage NLP approach (spaCy + LLM) to ensure "Netflix-quality" segmentation [README.md:22-28]().
- **Key Stages**: ASR → Segmentation → Summarization → Translation → Alignment.
- **For details, see [Core Components](#3.1)**.

### 4. Audio Processing Pipeline
Handles the synthesis of speech and its temporal alignment with the video. It supports advanced features like voice separation via Demucs and speed adjustment to fit original timing [README.md:173-177]().
- **Key Stages**: Task Generation → TTS Synthesis → Speed Adjustment → Merging.
- **For details, see [Data Flow and Processing Pipeline](#3.2)**.

## Processing Pipeline Flow

The VideoLingo workflow follows a strict sequential process managed by the `TaskRunner` in `st.py`. Completion is tracked via "done markers" like `.subtitle_done` and `.dubbing_done` [core/utils/models.py:32-33]().

```mermaid
flowchart TD
    Input["Input Video"] --> Step1["_1_ytdlp.py\nDownload/Locate"]
    Step1 --> Step2["_2_asr.py\nWhisperX/ElevenLabs ASR"]
    Step2 --> Step3["_3_1_split_nlp.py\nNLP Segmentation"]
    Step3 --> Step4["_3_2_split_meaning.py\nLLM Meaning Split"]
    Step4 --> Step5["_4_2_translate.py\n3-Step Translation"]
    Step5 --> Step6["_6_gen_sub.py\nTimeline Alignment"]
    Step6 --> Step7["_7_sub_into_vid.py\nSubtitle Merge"]
    Step7 --> Step8["_8_1_audio_task.py\nTTS Task Prep"]
    Step8 --> Step9["_11_merge_audio.py\nAudio Assembly"]
    Step9 --> Step10["_12_dub_to_vid.py\nFinal Dubbing"]

    subgraph "Sub-modules"
        Step2 -.-> Demucs["demucs_vl.py\nVoice Separation"]
        Step5 -.-> Summary["_4_1_summarize.py\nTerminology Extraction"]
    end
```

Sources: [st.py:122-153](), [core/utils/models.py:5-13](), [core/asr_backend/elevenlabs_asr.py:33-65]()

## Service Integration

VideoLingo integrates with a variety of AI backends to provide flexibility between local performance and cloud quality [docs/pages/docs/start.en-US.md:4-36]().

### LLM and ASR Integration
The system uses `ask_gpt.py` as a unified interface for LLM calls, supporting OpenAI-compatible APIs. For transcription, it supports local `whisperx` execution or cloud APIs like ElevenLabs [core/asr_backend/elevenlabs_asr.py:93-109]().
- **Local ASR**: `core/asr_backend/whisperX_local.py`
- **Cloud ASR**: `core/asr_backend/elevenlabs_asr.py`, `core/asr_backend/whisperX_302.py`

### Text-to-Speech (TTS) Systems
The `tts_main.py` script acts as a dispatcher for various backends [docs/pages/docs/start.en-US.md:27-40]().

| TTS Method | Implementation File | Key Features |
| :--- | :--- | :--- |
| **Azure** | `core/all_tts_functions/azure_tts.py` | Natural effect, 302AI support |
| **OpenAI** | `core/all_tts_functions/openai_tts.py` | Realistic emotions |
| **GPT-SoVITS** | `core/all_tts_functions/gpt_sovits_tts.py` | Local voice cloning |
| **Fish TTS** | `core/all_tts_functions/fish_tts.py` | Authentic native voices |
| **Edge-TTS** | `core/all_tts_functions/edge_tts.py` | Completely free, local |

Sources: [docs/pages/docs/start.en-US.md:29-36](), [README.md:162-167]()

## Data Flow and Code Structure

VideoLingo's codebase is organized to reflect the sequential nature of video processing, with intermediate results stored in specific directories defined in `models.py`.

| Directory | Purpose |
| :--- | :--- |
| `core/` | Contains the numbered pipeline steps (`_1_` to `_12_`). |
| `core/asr_backend/` | Logic for transcription (WhisperX, ElevenLabs). |
| `core/all_tts_functions/`| Adapters for various TTS providers. |
| `core/utils/` | Shared utilities, including `models.py` (file paths) and `ask_gpt.py`. |
| `output/log/` | Storage for intermediate text/JSON artifacts [core/utils/models.py:5-11](). |
| `output/audio/` | Storage for generated audio segments and tasks [core/utils/models.py:13-26](). |

Sources: [core/utils/models.py:1-58](), [st.py:14-18]()

---

