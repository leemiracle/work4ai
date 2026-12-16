<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 1 VideoLingo Overview · fetched 2026-11-17 -->

# VideoLingo Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/pages/docs/docker.en-US.md](docs/pages/docs/docker.en-US.md)
- [docs/pages/docs/docker.zh-CN.md](docs/pages/docs/docker.zh-CN.md)
- [docs/pages/docs/introduction.en-US.md](docs/pages/docs/introduction.en-US.md)
- [docs/pages/docs/introduction.zh-CN.md](docs/pages/docs/introduction.zh-CN.md)
- [docs/pages/docs/start.en-US.md](docs/pages/docs/start.en-US.md)
- [docs/pages/docs/start.zh-CN.md](docs/pages/docs/start.zh-CN.md)
- [translations/README.es.md](translations/README.es.md)
- [translations/README.fr.md](translations/README.fr.md)
- [translations/README.ja.md](translations/README.ja.md)
- [translations/README.ru.md](translations/README.ru.md)
- [translations/README.zh-TW.md](translations/README.zh-TW.md)
- [translations/README.zh.md](translations/README.zh.md)

</details>



This document provides a technical overview of VideoLingo, a comprehensive video translation, localization, and dubbing system. It explains the system's architecture, core components, processing pipeline, and integration points to help developers understand the codebase structure. For detailed installation instructions, please refer to [Installation and Setup](#2), and for specific feature documentation, see [Key Features and Capabilities](#1.1).

## Purpose and Scope

VideoLingo is an all-in-one tool designed to transform videos across language barriers by providing high-quality translations and dubbing. Unlike conventional machine translation tools, it focuses on creating "Netflix-quality" subtitles with proper segmentation while strictly maintaining single-line limitations [README.md:15-28](). The system processes videos through a sophisticated pipeline that handles transcription, translation, subtitle generation, and optional dubbing using various AI technologies.

Sources: [README.md:13-15](), [docs/pages/docs/introduction.en-US.md:3-5]()

## System Architecture Overview

```mermaid
graph TD
    User["User"] --> |"Input/Configuration"| UI["st.py (Streamlit UI)"]
    
    subgraph "Core Components"
        UI --> TaskRunner["task_runner.py (TaskRunner)"]
        TaskRunner --> Pipeline["Sequential Pipeline (_1_ytdlp.py to _12_dub_to_vid.py)"]
        UI --> ConfigUtils["config_utils.py"]
        
        Pipeline --> |"Video/Audio"| OutputDir[("output/")]
        ConfigUtils --> |"Read/Write"| ConfigFile[("config.yaml")]
    end
    
    subgraph "External Integrations"
        LLMAPI["ask_gpt.py (ask_gpt)"]
        WhisperX["whisperX_local.py"]
        TTSEngines["tts_main.py"]
    end
    
    Pipeline <--> LLMAPI
    Pipeline <--> WhisperX
    Pipeline <--> TTSEngines
    
    ConfigFile -.-> |"API Keys/Prefs"| LLMAPI
    ConfigFile -.-> |"API Keys/Prefs"| WhisperX
    ConfigFile -.-> |"API Keys/Prefs"| TTSEngines
```

**Core System Architecture Diagram**

VideoLingo follows a modular architecture with a Streamlit-based user interface (`st.py`) that coordinates background tasks via a `TaskRunner` [st.py:1-20](). The system relies on a numbered sequential pipeline located in the `core` directory, ranging from initial download (`_1_ytdlp.py`) to final video muxing (`_12_dub_to_vid.py`). It interfaces with external services via dedicated modules for LLM APIs (using `ask_gpt.py`), local or cloud WhisperX processing, and a unified TTS dispatch system in `tts_main.py`.

Sources: [README.md:17-42](), [st.py:1-20](), [docs/pages/docs/introduction.en-US.md:7-26]()

## Processing Pipeline

```mermaid
flowchart LR
    Input["Video URL/File"] --> Download["_1_ytdlp.py
    (yt-dlp)"]
    Download --> Transcription["_2_extract_audio.py
    whisperX_local.py"]
    Transcription --> Segmentation["_3_1_split_sentence.py
    _3_2_split_meaning.py"]
    Segmentation --> Summary["_4_1_summarize.py
    (Terminology Extraction)"]
    Summary --> Translation["_4_2_translate_all.py
    (Translate-Reflect-Adapt)"]
    Translation --> SubGen["_5_split_sub.py
    _6_gen_sub.py"]
    SubGen --> SubVideo["_7_sub_into_vid.py
    (Subtitled Output)"]
    SubVideo --> Dubbing["_8_1_audio_task.py to _12_dub_to_vid.py
    (Optional Dubbing)"]
```

**Processing Pipeline Flow**

The VideoLingo workflow follows a strict sequential process. First, `_1_ytdlp.py` handles video acquisition. `whisperX_local.py` provides word-level timestamps [README.md:20](). The transcription undergoes a two-stage segmentation: first by NLP markers (`_3_1_split_sentence.py`) and then by LLM-based meaning splitting (`_3_2_split_meaning.py`). Translation uses a unique "Translate-Reflect-Adaptation" 3-step process to ensure cinematic quality [README.md:26](). Subtitles are then formatted to Netflix standards. Optional dubbing involves audio task generation, TTS synthesis via `tts_main.py`, and final merging using FFmpeg.

Sources: [README.md:17-30](), [docs/pages/docs/introduction.en-US.md:10-22]()

## Key Features

| Feature | Description | Core Implementation |
|---------|-------------|---------------------|
| **YouTube Download** | High-speed video download via yt-dlp | `core/_1_ytdlp.py` |
| **WhisperX ASR** | Word-level, low-illusion subtitle recognition | `core/all_whisper_methods/whisperX_local.py` |
| **AI Segmentation** | NLP and AI-powered sentence segmentation | `core/_3_1_split_sentence.py` |
| **Terminology** | AI-generated terminology for coherent translation | `core/_4_1_summarize.py` |
| **3-Step Translation** | Translate-Reflect-Adaptation workflow | `core/_4_2_translate_all.py` |
| **Netflix Standards** | Single-line subtitles only, no multi-line clutter | `core/_5_split_sub.py` |
| **Diverse TTS** | Support for GPT-SoVITS, Azure, FishTTS, and more | `core/all_tts_functions/tts_main.py` |
| **Task Control** | Pause, resume, or stop processing at any step | `st.py` & `core/task_runner.py` |

For a more detailed explanation of these features, see [Key Features and Capabilities](#1.1).

Sources: [README.md:17-42](), [docs/pages/docs/introduction.en-US.md:7-26]()

## TTS Methods

VideoLingo supports a wide array of TTS backends, managed through a unified interface in `tts_main.py`.

*   **Cloud-based:** `azure_tts.py`, `openai_tts.py`, `fish_tts.py`, `sf_fishtts.py` (SiliconFlow), `sf_cosyvoice2.py`.
*   **Local/Custom:** `edge_tts.py` (Free), `gpt_sovits_tts.py`, `f5tts.py`, and a `custom_tts.py` template for user extensions [docs/pages/docs/start.en-US.md:40]().
*   **302.ai Integration:** A unified gateway for multiple services including LLM, Whisper, and TTS [README.md:167]().

For more detailed information about the TTS methods and their configuration, see [TTS Methods and Configuration](#8.1).

Sources: [README.md:30](), [README.md:162-167](), [docs/pages/docs/introduction.en-US.md:100-105]()

## Installation and Deployment

VideoLingo provides several paths for setup:
1.  **uv (Recommended):** Uses `setup_env.py` for an automated, isolated Python 3.10 environment [README.md:97-111]().
2.  **Docker:** A CUDA-enabled containerized environment for consistent deployment [README.md:153-159]().
3.  **Conda:** Traditional environment management (no longer recommended) [README.md:123-125]().

For detailed installation instructions, see [Installation and Setup](#2).

## Language Support

| Category | Supported Languages |
|---------|---------------------|
| **Input (ASR)** | English, Russian, French, German, Italian, Spanish, Japanese, Chinese (punctuation-enhanced) |
| **Translation** | All languages (LLM-dependent) |
| **UI** | English, Simplified Chinese, Traditional Chinese, Japanese, Spanish, Russian, French |

Sources: [README.md:72-80](), [docs/pages/docs/introduction.en-US.md:49-57]()

## Current Limitations

1.  **Background Noise:** WhisperX (wav2vac) performance can degrade with loud music; Voice Separation Enhancement is recommended [README.md:173]().
2.  **Numeric Truncation:** wav2vac may fail to map numbers (e.g., "1") to spoken forms ("one"), leading to early truncation [README.md:173]().
3.  **JSON Strictness:** Weaker LLMs may fail to produce the strict JSON required for the pipeline [README.md:175]().
4.  **Monolingual Focus:** Multilingual videos will only retain the primary language during word-level alignment [README.md:179]().
5.  **Single Speaker:** The system currently lacks reliable multi-character separate dubbing [README.md:181]().

For troubleshooting these limitations, see [Troubleshooting and Error Handling](#12).

Sources: [README.md:171-181](), [docs/pages/docs/introduction.en-US.md:107-117]()

---

