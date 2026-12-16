<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 9 Advanced Configuration · fetched 2026-11-17 -->

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yaml](config.yaml)

</details>



This document provides detailed information about VideoLingo's configuration system, covering all available settings that control the system's behavior. It explains both user-facing configuration options and advanced settings that can only be modified manually in the configuration file.

For basic setup information, see [Configuration Setup](#2.3). For detailed API-specific parameters, see [API Configurations](#9.1).

## Configuration System Overview

VideoLingo uses a YAML-based configuration system to manage all aspects of the application. The configuration system encompasses:

1.  A central `config.yaml` file that stores all settings [config.yaml:1-181]().
2.  A Streamlit-based UI for modifying common settings [st_components/sidebar_setting.py:16-154]().
3.  Utility functions for reading and updating configuration values.

### Configuration Data Flow

The following diagram illustrates how configuration flows from the user interface to the core processing modules.

**Diagram: Configuration Management Architecture**
```mermaid
graph TD
    subgraph "Configuration System"
        ConfigFile["config.yaml\n(Configuration Storage)"]
        ConfigUI["sidebar_setting.py\n(UI Configuration Panel)"]
        ConfigUtils["config_utils.py\n(Configuration Access Layer)"]
    end

    User["User"] -- "Modifies Settings" --> ConfigUI
    ConfigUI -- "update_key()" --> ConfigUtils
    ConfigUtils -- "Reads/Writes" --> ConfigFile
    
    subgraph "System Components"
        VideoProc["_1_ytdlp.py\n_2_extract_audio.py"]
        Transcription["whisperX_local.py\nwhisperX_api.py"]
        TranslationSys["ask_gpt.py\n_4_2_translate_all.py"]
        DubbingEngine["tts_main.py\n_8_1_audio_task.py"]
    end
    
    ConfigFile -- "ytb_resolution" --> VideoProc
    ConfigFile -- "whisper.model" --> Transcription
    ConfigFile -- "api.model" --> TranslationSys
    ConfigFile -- "tts_method" --> DubbingEngine
```
Sources: [config.yaml:1-181](), [st_components/sidebar_setting.py:16-154]().

## Configuration File Structure

The `config.yaml` file is organized into several logical sections:

1.  **Basic Settings**: Core parameters like `display_language`, `target_language`, and `demucs` [config.yaml:10-25]().
2.  **API Settings**: Connection details for LLMs and Whisper services [config.yaml:13-38]().
3.  **Advanced Settings**: Parameters for ffmpeg GPU acceleration, subtitle constraints, and translation logic [config.yaml:43-70]().
4.  **Dubbing Settings**: Exhaustive configuration for multiple TTS providers including SiliconFlow, OpenAI, Azure, and FishTTS [config.yaml:73-131]().
5.  **Additional Settings**: System paths, file format allow-lists, and NLP model mappings [config.yaml:137-181]().

**Diagram: config.yaml Entity Mapping**
```mermaid
classDiagram
    class ConfigYAML {
        +String display_language
        +String target_language
        +Boolean demucs
        +Boolean burn_subtitles
    }
    
    ConfigYAML --> api
    ConfigYAML --> whisper
    ConfigYAML --> subtitle
    ConfigYAML --> speed_factor
    ConfigYAML --> tts_backends
    
    class api {
        +String key
        +String base_url
        +String model
        +Int max_workers
    }
    
    class whisper {
        +String model
        +String runtime
        +String language
    }
    
    class subtitle {
        +Int max_length
        +Float target_multiplier
    }

    class speed_factor {
        +Float min
        +Float accept
        +Float max
    }

    class tts_backends {
        +sf_fish_tts
        +sf_cosyvoice2
        +azure_tts
        +openai_tts
        +edge_tts
    }
```
Sources: [config.yaml:10-131]().

## Core Configuration Sections

### LLM and Translation
The `api` section controls the primary intelligence of the system.
- `max_workers`: Controls parallelization of translation tasks; set to 1 for local LLMs [config.yaml:18-19]().
- `reflect_translate`: Enables the three-step "Translate-Reflect-Adapt" workflow [config.yaml:67]().
- `summary_length`: Limits context for video summarization, recommended 2k for local LLMs [config.yaml:60-61]().
- `pause_before_translate`: Allows manual adjustment of extracted terminology before the translation phase [config.yaml:70]().

For details on configuring specific LLM providers, see [API Configurations](#9.1).

### Transcription (Whisper)
Controls how audio is converted to text.
- `runtime`: Supports `local`, `cloud` (302.ai), or `elevenlabs` [config.yaml:34]().
- `model`: Options include `large-v3` or `large-v3-turbo` [config.yaml:29]().
- `demucs`: If `true`, runs vocal separation before transcription to improve accuracy [config.yaml:25]().

### Subtitle and NLP Constraints
These settings fine-tune the visual output and segmentation logic.
- `max_split_length`: Maximum words for the initial NLP cut (recommended 18-22) [config.yaml:64]().
- `max_length`: Maximum character length per subtitle line [config.yaml:56]().
- `target_multiplier`: Adjusts reference length for translated subtitles which are often longer than source [config.yaml:58]().
- `spacy_model_map`: Maps language codes to specific spaCy models [config.yaml:159-167]().

### Dubbing and Audio
Governs the synthesis and synchronization of the translated audio.
- `tts_method`: Dispatches the synthesis task to backends like `sf_fish_tts`, `azure_tts`, or `edge_tts` [config.yaml:74]().
- `speed_factor`: Defines the range of audio time-stretching (`min`, `accept`, `max`) to fit subtitle durations [config.yaml:123-126]().
- `min_subtitle_duration`: Forcibly extends short segments (default 2.5s) for better readability/dubbing [config.yaml:129]().
- `tolerance`: Allowed extension time (default 1.5s) to the next subtitle to avoid overlap [config.yaml:131]().

For details on configuring TTS backends, see [API Configurations](#9.1).

## Technical Implementation

The configuration is managed by `config_utils.py` and rendered in the UI via `sidebar_setting.py`.

- **Reading/Writing**: The UI uses `load_key()` to fetch values and `update_key()` to persist changes to `config.yaml` [st_components/sidebar_setting.py:10-13]().
- **GPU Acceleration**: The `ffmpeg_gpu` setting (mapped to `h264_nvenc`) is a manual advanced setting that bypasses the UI for safety [config.yaml:45]().
- **Format Support**: `allowed_video_formats` and `allowed_audio_formats` define the system's file ingestion capabilities [config.yaml:143-157]().
- **Language Support**: `language_split_with_space` and `language_split_without_space` determine the tokenization strategy for different scripts [config.yaml:170-181]().

Sources: [config.yaml:45-181](), [st_components/sidebar_setting.py:9-154]().

---
*For a deep dive into API keys, endpoint URLs, and specific TTS model parameters, proceed to the child page:* **[API Configurations](#9.1)**.

---

