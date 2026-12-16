<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/pyvideotrans · page 7 Text-to-Speech System · fetched 2026-11-17 -->

# Text-to-Speech System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/language/en.json](videotrans/language/en.json)
- [videotrans/language/zh.json](videotrans/language/zh.json)
- [videotrans/recognition/__init__.py](videotrans/recognition/__init__.py)
- [videotrans/translator/__init__.py](videotrans/translator/__init__.py)
- [videotrans/tts/__init__.py](videotrans/tts/__init__.py)
- [videotrans/tts/_ai302tts.py](videotrans/tts/_ai302tts.py)
- [videotrans/tts/_azuretts.py](videotrans/tts/_azuretts.py)
- [videotrans/tts/_elevenlabs.py](videotrans/tts/_elevenlabs.py)
- [videotrans/tts/_minimaxi.py](videotrans/tts/_minimaxi.py)
- [videotrans/tts/_openaitts.py](videotrans/tts/_openaitts.py)

</details>



The Text-to-Speech (TTS) System is responsible for generating dubbed audio from translated subtitles in the pyvideotrans application. This system supports a wide range of providers, from cloud-based services like Azure and OpenAI to local inference engines like F5-TTS, GPT-SoVITS, and ChatTTS.

For information about the overall video processing pipeline, see [Video Processing Pipeline](#4). For subtitle translation that feeds into TTS, see [Translation System](#6). For audio-video synchronization details, see [Audio-Video Synchronization](#4.3).

## TTS System Architecture

The TTS system follows a provider factory pattern. The `videotrans/tts/__init__.py` file acts as a registry, mapping integer IDs to `ChannelProvider` objects that specify implementation modules and UI configuration forms.

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User selects TTS Provider"]
        UI["TTS Settings UI"]
    end

    subgraph "Code Entity Space: videotrans/tts/"
        Init["__init__.py<br/>_ID_NAME_DICT Registry"]
        Base["_base.py<br/>BaseTTS Class"]
        
        subgraph "Engines"
            Edge["_edgetts.py<br/>EDGE_TTS (0)"]
            Azure["_azuretts.py<br/>AZURE_TTS (28)"]
            OpenAI["_openaitts.py<br/>OPENAI_TTS (18)"]
            F5["_f5tts.py<br/>F5_TTS (8)"]
            Clone["_clone.py<br/>CLONE_VOICE_TTS (26)"]
        end
    end

    subgraph "Task Orchestration"
        DubbingSrt["task/_dubbing.py<br/>DubbingSrt Task"]
        RoleMgr["util/help_role.py<br/>Voice Role Management"]
    end

    User --> UI
    UI --> Init
    Init --> Base
    Base --> Edge
    Base --> Azure
    Base --> OpenAI
    Base --> F5
    Base --> Clone
    DubbingSrt --> Init
    RoleMgr -.-> Init
```

**Sources:** [videotrans/tts/__init__.py:8-111](), [videotrans/tts/_base.py:12-25](), [videotrans/task/_dubbing.py:22-45]()

## Base TTS System

The `BaseTTS` class provides the foundation for all TTS implementations, handling common functionality like thread management, audio processing, and speech parameter normalization.

### Core Components and Dispatch
The system utilizes a `ThreadPoolExecutor` to handle concurrent synthesis of multiple subtitle lines. The number of concurrent threads is governed by `params['dubbing_thread']`.

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Base Class** | `BaseTTS` | Abstract interface for `_run()` and shared utilities like `convert_to_wav()`. |
| **Data Structure** | `data_item` | Dictionary containing `text`, `role`, `filename`, and timing. |
| **Parameter Normalization** | `_fomat_vrp()` | Standardizes `rate`, `volume`, and `pitch` strings (e.g., adding `+` or `%`). |
| **Multi-threading** | `_local_mul_thread()` | Dispatches tasks to `ThreadPoolExecutor`. |

For deep technical details on the base class and roles, see [TTS Architecture and Base Classes](#7.1).

**Sources:** [videotrans/tts/_base.py:17-217](), [videotrans/tts/_base.py:55-75](), [videotrans/tts/_base.py:134-169]()

## TTS Engines and Providers

The application supports over 30 TTS providers. These are categorized into local built-in engines, local API-based engines, and cloud-based services.

### Provider Classification

```mermaid
graph LR
    subgraph "Local Built-in"
        Piper["Piper"]
        Kokoro["Kokoro"]
        Moss["MOSS-TTS"]
    end

    subgraph "Local API / Clone"
        GPTSoVITS["GPT-SoVITS"]
        F5TTS["F5-TTS"]
        CosyVoice["CosyVoice"]
        ChatTTS["ChatTTS"]
    end

    subgraph "Cloud API"
        Azure["Azure AI"]
        OpenAI["OpenAI TTS"]
        Edge["Edge-TTS (Free)"]
        Eleven["ElevenLabs"]
    end

    Init["videotrans/tts/__init__.py"] --> LocalBuiltin
    Init --> LocalAPI
    Init --> CloudAPI
```

### Voice Role Management
Voice roles are managed via `videotrans/util/help_role.py`. Some providers (like Edge or Azure) have roles that change based on the target language, tracked in `CHANGE_BY_LANGUAGE`. Others support voice cloning, identified in the `SUPPORT_CLONE` list.

| Provider ID | Implementation Class | File |
|-------------|----------------------|------|
| `EDGE_TTS` (0) | `EdgeTTS` | `videotrans/tts/_edgetts.py` |
| `AZURE_TTS` (28) | `AzureTTS` | `videotrans/tts/_azuretts.py` |
| `OPENAI_TTS` (18) | `OPENAITTS` | `videotrans/tts/_openaitts.py` |
| `F5_TTS` (8) | `F5TTS` | `videotrans/tts/_f5tts.py` |
| `AI302_TTS` (29) | `AI302` | `videotrans/tts/_ai302tts.py` |

For details on individual engine implementations and their configuration forms, see [TTS Engines and Providers](#7.2).

**Sources:** [videotrans/tts/__init__.py:52-70](), [videotrans/tts/_azuretts.py:13-15](), [videotrans/tts/_openaitts.py:14-16](), [videotrans/tts/_ai302tts.py:15-18]()

## Task Orchestration and Dubbing

The `DubbingSrt` task class in `videotrans/task/_dubbing.py` orchestrates the dubbing workflow. It prepares the subtitle queue, handles multi-role assignments, invokes the TTS engine, and manages the resulting audio files.

### Multi-role Assignment
The system allows assigning specific voice roles to individual subtitle lines through `is_multi_role` logic. If enabled, it fetches roles from `config.dubbing_role`; otherwise, it uses the global default role.

### Cache and Persistence
To optimize processing, the system uses MD5 hashing of the text and voice parameters to cache generated audio. This prevents redundant API calls for unchanged subtitle lines.

**Sources:** [videotrans/task/_dubbing.py:72-175](), [videotrans/task/_dubbing.py:134-156]()

## Audio-Video Synchronization

After audio generation, the system must align the dubbed audio with the video timeline. This is handled by the `SpeedRate` engine.

*   **Speed Adjustment:** If dubbed audio is longer than the original subtitle duration, the system can automatically accelerate the audio or slow down the video (or both) to maintain synchronization.
*   **Silence Handling:** The `remove_silence` setting allows trimming silence from the end of generated audio segments to improve timing precision.

For details on the synchronization logic, see [Audio-Video Synchronization](#4.3).

**Sources:** [videotrans/task/_rate.py:228-310](), [videotrans/tts/_base.py:116-125]()

---

