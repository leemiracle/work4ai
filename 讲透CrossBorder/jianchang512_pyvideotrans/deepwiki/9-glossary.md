<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/pyvideotrans · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_CN.md](docs/README_CN.md)
- [videotrans/__init__.py](videotrans/__init__.py)
- [videotrans/configure/config.py](videotrans/configure/config.py)
- [videotrans/configure/contants.py](videotrans/configure/contants.py)
- [videotrans/language/en.json](videotrans/language/en.json)
- [videotrans/language/zh.json](videotrans/language/zh.json)
- [videotrans/recognition/__init__.py](videotrans/recognition/__init__.py)
- [videotrans/recognition/_base.py](videotrans/recognition/_base.py)
- [videotrans/task/_rate.py](videotrans/task/_rate.py)
- [videotrans/task/taskcfg.py](videotrans/task/taskcfg.py)
- [videotrans/task/trans_create.py](videotrans/task/trans_create.py)
- [videotrans/translator/__init__.py](videotrans/translator/__init__.py)
- [videotrans/translator/_base.py](videotrans/translator/_base.py)
- [videotrans/translator/_minimax.py](videotrans/translator/_minimax.py)
- [videotrans/tts/__init__.py](videotrans/tts/__init__.py)
- [videotrans/tts/_base.py](videotrans/tts/_base.py)
- [videotrans/tts/_edgetts.py](videotrans/tts/_edgetts.py)
- [videotrans/ui/setini.py](videotrans/ui/setini.py)
- [videotrans/util/help_ffmpeg.py](videotrans/util/help_ffmpeg.py)
- [videotrans/util/tools.py](videotrans/util/tools.py)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used within the `pyvideotrans` project. It serves as a technical reference for onboarding engineers to understand the underlying implementation logic and data flow.

## 1. Core Architecture Concepts

### 1.1. Task Configuration (TaskCfg)
The `TaskCfg` family of dataclasses represents the immutable (or semi-immutable) state of a translation/dubbing job. It defines the parameters for recognition, translation, and synthesis.

*   **TaskCfgVTT**: The primary configuration for the "Video-to-Video" pipeline. It contains paths for temporary files, language codes, and flags for enabling specific stages like diarization or background music separation. Defined in [videotrans/task/taskcfg.py:26-30]().
*   **Implementation**: `TransCreate` (the main orchestration class) holds an instance of `TaskCfgVTT` as `self.cfg` [videotrans/task/trans_create.py:31-32]().

### 1.2. The 9-Stage Pipeline
The core processing flow in `TransCreate` is divided into nine sequential stages, managed via thread-safe queues.

| Stage | Queue Name | Code Entity | Description |
| :--- | :--- | :--- | :--- |
| **Prepare** | `prepare_queue` | `TransCreate.prepare()` | Splits A/V, extracts audio, detects hardware acceleration [videotrans/task/trans_create.py:168-180](). |
| **Recogn** | `regcon_queue` | `run_recogn()` | Performs Speech-to-Text (ASR) using providers like Faster-Whisper [videotrans/recognition/__init__.py:158-171](). |
| **Diariz** | `diariz_queue` | `TransCreate.diariz()` | Speaker diarization to distinguish different voices [videotrans/task/trans_create.py:79-81](). |
| **Trans** | `trans_queue` | `run_trans()` | Translates SRT items using LLM or traditional MT APIs [videotrans/translator/__init__.py:18-20](). |
| **Dubbing** | `dubb_queue` | `run_tts()` | Generates audio for translated text via TTS engines [videotrans/tts/__init__.py:19-20](). |
| **Align** | `align_queue` | `SpeedRate` | Synchronizes audio and video via time-stretching or frame-rate adjustment [videotrans/task/_rate.py:23-28](). |
| **Recogn2** | `regcon2_queue` | `should_recogn2` | Optional second-pass recognition for improved timing [videotrans/task/trans_create.py:149-150](). |
| **Assembling** | `assemb_queue` | `TransCreate.assembling()` | Final FFmpeg muxing of audio, video, and subtitles. |
| **TaskDone** | `taskdone_queue` | `TransCreate.task_done()` | Cleanup and notification. |

**Sources**: [videotrans/task/trans_create.py:31-150](), [videotrans/configure/config.py:179-187]()

---

## 2. Code Entity Space Mapping

The following diagram bridges natural language concepts to specific code entities (classes, functions, and variables) used in the repository.

### Diagram: System Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Configuration"]
        B["Translation Logic"]
        C["Audio Synthesis"]
        D["Video Processing"]
    end

    subgraph "Code Entity Space"
        A --> E["AppSettings (cfg.json)"]
        A --> F["AppParams (params.json)"]
        E --> G["videotrans/configure/config.py"]
        
        B --> H["BaseTrans Class"]
        H --> I["videotrans/translator/_base.py"]
        
        C --> J["BaseTTS Class"]
        J --> K["videotrans/tts/_base.py"]
        
        D --> L["runffmpeg() Utility"]
        L --> M["videotrans/util/help_ffmpeg.py"]
    end
```
**Sources**: [videotrans/configure/config.py:154-195](), [videotrans/translator/__init__.py:6-9](), [videotrans/tts/__init__.py:4-5]()

---

## 3. Domain Jargon & Abbreviations

### 3.1. ASR (Automated Speech Recognition)
The process of converting audio to text (STT).
*   **Faster-Whisper**: A high-performance implementation of OpenAI's Whisper model using CTranslate2. It is the default engine in `pyvideotrans` [videotrans/recognition/__init__.py:10-11]().
*   **VAD (Voice Activity Detection)**: Used to filter out silence or noise before recognition to improve accuracy and speed [videotrans/ui/setini.py:48-49]().

### 3.2. TTS (Text-to-Speech)
The process of synthesizing spoken audio from text.
*   **Edge-TTS**: A free service leveraging Microsoft Edge's online voices [videotrans/tts/__init__.py:8]().
*   **Voice Cloning**: Creating a digital replica of a specific voice using models like GPT-SoVITS or CosyVoice [videotrans/tts/__init__.py:52-65]().

### 3.3. Synchronization Terms
*   **PTS (Presentation Time Stamp)**: An FFmpeg concept used to adjust video speed. `pyvideotrans` uses `setpts` filters to slow down video to match longer dubbed audio [videotrans/task/_rate.py:7-16]().
*   **Rubberband**: A library used for high-quality audio time-stretching (speeding up/slowing down audio without changing pitch) [videotrans/task/_rate.py:80-86]().

---

## 4. Implementation Patterns

### 4.1. Provider Factory Pattern
The system uses a lazy-loading factory pattern to instantiate recognition, translation, and TTS providers. This minimizes memory usage by only importing required modules.

```mermaid
sequenceDiagram
    participant User as WinAction
    participant Factory as videotrans/__init__.py
    participant Module as videotrans/tts/_edgetts.py

    User->>Factory: get_class(channel_id, provider_type="tts")
    Factory->>Factory: Check _loaded_modules cache
    Factory->>Module: importlib.import_module()
    Module-->>Factory: Return Class Object
    Factory-->>User: Return Class
```
**Sources**: [videotrans/__init__.py:21-35](), [videotrans/tts/__init__.py:150-156]()

### 4.2. Global State Management (`AppCfg`)
The `AppCfg` dataclass serves as the central runtime state holder. It manages the lifecycle of worker threads and task-specific UUID tracking.

*   **stoped_uuid_set**: A set of task UUIDs that have been cancelled by the user. Workers check this set before starting each pipeline stage [videotrans/configure/config.py:162]().
*   **SignalHub**: A singleton for managing cross-thread communication using PySide6 signals [videotrans/configure/config.py:27]().

### 4.3. Language Code Mapping (`LANG_CODE`)
A complex dictionary mapping internal language identifiers (e.g., `zh-cn`) to the specific codes required by different APIs (Google, Baidu, DeepL, OpenAI, etc.) [videotrans/translator/__init__.py:158-171]().

| Internal Code | Google | Subtitle (ISO) | DeepL | AI (LLM) |
| :--- | :--- | :--- | :--- | :--- |
| `zh-cn` | `zh-cn` | `zho` | `ZH-HANS` | `Simplified Chinese` |

**Sources**: [videotrans/translator/__init__.py:158-185]()

---

## 5. Directory Structure & Key Files

| Path | Purpose |
| :--- | :--- |
| `videotrans/configure/` | Configuration logic (`config.py`), constants (`contants.py`), and signal management. |
| `videotrans/task/` | Core business logic for video processing (`trans_create.py`) and speed adjustment (`_rate.py`). |
| `videotrans/recognition/` | ASR provider implementations and orchestration. |
| `videotrans/translator/` | Translation provider implementations and orchestration. |
| `videotrans/tts/` | TTS provider implementations and voice role management. |
| `videotrans/util/` | Helper functions for FFmpeg (`help_ffmpeg.py`), SRT parsing (`help_srt.py`), and roles. |

**Sources**: [videotrans/util/tools.py:4-8](), [videotrans/task/trans_create.py:1-27](), [videotrans/configure/config.py:1-42]()