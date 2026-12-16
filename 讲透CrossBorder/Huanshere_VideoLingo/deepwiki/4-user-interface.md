<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 4 User Interface · fetched 2026-11-17 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.streamlit/config.toml](.streamlit/config.toml)
- [install.py](install.py)
- [requirements.txt](requirements.txt)
- [st.py](st.py)

</details>



This document provides a high-level overview of VideoLingo's Streamlit-based user interface, explaining its structure and interactive workflow. The interface is designed to guide users through a sequential pipeline of video acquisition, transcription, translation, and dubbing.

## UI Overview

VideoLingo's interface is built using Streamlit [requirements.txt:19](). It organizes the complex video processing pipeline into three distinct stages, supported by a comprehensive configuration sidebar. The main entry point is `st.py`, which initializes the page configuration and sets up the environment [st.py:21-25]().

```mermaid
flowchart TB
    subgraph "VideoLingo UI Structure (st.py)"
        Main["Main Application Loop"]
        Main --> Sidebar["Configuration Sidebar (sidebar_setting.py)"]
        Main --> VideoSection["a. Download/Upload Video"]
        Main --> TextSection["b. Translate & Generate Subtitles"] 
        Main --> AudioSection["c. Dubbing Section"]
        
        subgraph "State Management"
            Sidebar --> Config["config.yaml via config_utils.py"]
            TextSection --> TextRunner["TaskRunner (_text_runner)"]
            AudioSection --> AudioRunner["TaskRunner (_audio_runner)"]
        end

        subgraph "Key UI Components"
            VideoSection --> YT["yt-dlp Integration"]
            TextSection --> Progress["@st.fragment Progress Loop"]
            AudioSection --> Player["st.video Player"]
        end
    end
```

Sources: [st.py:13-18](), [st.py:122-152](), [st.py:156-218]()

## Core Sections

### 1. Video Input Section
The entry point of the application allows for video acquisition. It supports downloading from YouTube via `yt-dlp` or local file uploads.
*   **YouTube Download**: Includes URL input and resolution selection (360p to Best).
*   **File Upload**: Supports direct video/audio uploads, converting audio to video artifacts for processing.

### 2. Text Processing Section
This section manages the core linguistic pipeline. It uses a `TaskRunner` to execute a series of steps defined in `_get_text_steps()` [st.py:122-153]().
*   **Steps**: Transcription (WhisperX), Segmentation (NLP/LLM), Translation (Summarization + multi-step), and Subtitle Alignment [st.py:124-152]().
*   **Interaction**: Users trigger the process via the "Start Processing Subtitles" button. Once complete, it marks the task as finished via `_TEXT_DONE_MARKER` [st.py:150]().
*   **Tuning**: Includes inline controls for `max_split_length` and `subtitle.max_length` to adjust subtitle density [st.py:156-200]().

### 3. Audio Processing Section
The final stage handles the synthesis of new audio tracks. It executes steps defined in `_get_audio_steps()`.
*   **Steps**: Audio task generation, reference audio extraction, TTS synthesis, and final muxing via FFmpeg.
*   **Interaction**: Users trigger the dubbing via "Start Audio Processing". The final output is defined by `DUB_VIDEO` path [st.py:28]().

Sources: [st.py:122-153](), [st.py:156-200](), [st.py:27-28]()

## Navigation and State

The UI bridges user intent to backend code entities through a robust state machine and configuration manager.

```mermaid
flowchart LR
    UI_Action["UI Button Click"] -- "runner.start(steps)" --> TaskRunner["core.st_utils.task_runner.TaskRunner"]
    TaskRunner -- "executes" --> Pipeline["Numbered Modules (_1_... to _12_...)"]
    
    subgraph "Natural Language to Code Mapping"
        S1["'WhisperX transcription'"] <--> C1["_2_asr.transcribe"]
        S2["'Sentence segmentation'"] <--> C2["_3_1_split_nlp.split_by_spacy"]
        S3["'Summarization'"] <--> C3["_4_1_summarize.get_summary"]
        S4["'Finalize outputs'"] <--> C4["_touch(_TEXT_DONE_MARKER)"]
    end
    
    TaskRunner -- "updates" --> SessionState["st.session_state"]
    SessionState -- "renders" --> Fragment["@st.fragment _task_control_panel"]
```

Sources: [st.py:34-37](), [st.py:124-152](), [st.py:15-18]()

## Child Pages

For detailed technical documentation on specific UI components, please refer to the following sub-pages:

*   **[Configuration Panel](#4.1)**: Details the `sidebar_setting.py` implementation, LLM provider setup, WhisperX runtime selection (Local/Cloud/ElevenLabs), and TTS backend configurations.
*   **[Task Runner and Progress Management](#4.2)**: Documents the `TaskRunner` state machine, the `@st.fragment` auto-refresh loop for progress bars [st.py:34-103](), and the handling of long-running background processes.

## Internationalization
The UI supports multiple languages (English, Chinese, Japanese, etc.) through a translation utility `t()` that loads strings from `translations/` JSON files [st.py:17](). Users can toggle the display language in the sidebar, which updates the `DISPLAY_LANGUAGES` configuration.

Sources: [st.py:17](), [st.py:51-53]()

---

