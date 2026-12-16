<!-- source: DeepWiki mcp.deepwiki.com · repo abus-aikorea/voice-pro · page 7 Advanced Usage · fetched 2026-11-19 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)

</details>



This section covers advanced features and workflows designed for power users who need sophisticated multimedia processing capabilities beyond the basic WebUI operations. These features enable professional-grade automation, custom processing pipelines, and high-performance batch operations.

For basic usage of the WebUI tabs, see [User Interface Guide](#4). For specific AI model details, see [AI Technologies](#5). For subscription features, see [Subscription Plans and Features](#6).

## Advanced Processing Workflows

Voice-Pro's architecture supports complex multi-stage processing workflows that combine multiple AI engines in sophisticated pipelines. Advanced users can leverage the system's modular design to create custom processing chains that integrate speech recognition, translation, voice synthesis, and media manipulation.

```mermaid
graph TB
    subgraph "Input Processing Layer"
        YTD["yt-dlp<br/>YouTube Downloader"] 
        FFMPEG["ffmpeg<br/>Media Converter"]
        DEMUCS["Demucs<br/>Voice Separation"]
    end
    
    subgraph "AI Engine Orchestration"
        ASR_HUB["ASR Engine Hub"]
        WHISPER["openai-whisper"]
        FASTER["faster-whisper"] 
        TIMESTAMPED["whisper-timestamped"]
        WHISPERX["WhisperX"]
        
        TRANS_HUB["Translation Hub"]
        DEEP_TRANS["Deep-Translator"]
        AZURE_TRANS["Azure Translator"]
        
        TTS_HUB["TTS Engine Hub"]
        EDGE_TTS["Edge-TTS"]
        F5_TTS["F5-TTS"]
        COSY["CosyVoice"]
        KOKORO["kokoro"]
    end
    
    subgraph "Batch Processing System"
        BATCH_MGR["BatchManager<br/>app.abus_batch"]
        FILE_MGR["FileManager<br/>app.abus_files"]
        LOGGER["structlog<br/>Logger"]
    end
    
    subgraph "Configuration Management"
        CONFIG["config-user.json5"]
        USER_PREFS["User Preferences"]
        ENGINE_PARAMS["Engine Parameters"]
    end
    
    YTD --> FFMPEG
    FFMPEG --> DEMUCS
    DEMUCS --> ASR_HUB
    
    ASR_HUB --> WHISPER
    ASR_HUB --> FASTER
    ASR_HUB --> TIMESTAMPED
    ASR_HUB --> WHISPERX
    
    ASR_HUB --> TRANS_HUB
    TRANS_HUB --> DEEP_TRANS
    TRANS_HUB --> AZURE_TRANS
    
    TRANS_HUB --> TTS_HUB
    TTS_HUB --> EDGE_TTS
    TTS_HUB --> F5_TTS
    TTS_HUB --> COSY
    TTS_HUB --> KOKORO
    
    BATCH_MGR --> FILE_MGR
    BATCH_MGR --> LOGGER
    
    CONFIG --> ENGINE_PARAMS
    CONFIG --> USER_PREFS
    
    ENGINE_PARAMS --> ASR_HUB
    ENGINE_PARAMS --> TRANS_HUB
    ENGINE_PARAMS --> TTS_HUB
    
    style BATCH_MGR fill:#e1f5fe
    style CONFIG fill:#f3e5f5
```

**Advanced Pipeline Processing Architecture**

This diagram shows how advanced users can orchestrate complex processing workflows by combining multiple AI engines through the batch processing system and configuration management.

Sources: [README.md:54-94](), [README.md:225-241](), [app/abus_batch.cp310-win_amd64.pyd:1-600]()

## Batch Processing System

The batch processing system provides programmatic access to Voice-Pro's capabilities through the `BatchManager` class, enabling automated processing of multiple files and advanced workflow orchestration.

```mermaid
graph TB
    subgraph "BatchManager Core"
        BM["BatchManager<br/>app.abus_batch.BatchManager"]
        INIT["__init__()"]
        GET_FM["get_fm(key)"]
        SET_FM["set_fm(key, fm)"]
        GET_ALL_FM["get_all_fm()"]
        GET_ALL_FILES["get_all_files()"]
    end
    
    subgraph "File Management Layer"
        FM_STORE["file_managers<br/>Dict Storage"]
        FM_INST["FileManager<br/>app.abus_files"]
        LOGGER_INST["Logger Instance<br/>structlog.get_logger()"]
    end
    
    subgraph "Processing Operations"
        BATCH_OPS["Batch Operations"]
        FILE_PROC["File Processing"]
        STATUS_TRACK["Status Tracking"]
        ERROR_HANDLE["Error Handling"]
    end
    
    BM --> INIT
    BM --> GET_FM
    BM --> SET_FM
    BM --> GET_ALL_FM
    BM --> GET_ALL_FILES
    
    GET_FM --> FM_STORE
    SET_FM --> FM_STORE
    GET_ALL_FM --> FM_STORE
    GET_ALL_FILES --> FM_INST
    
    FM_STORE --> FM_INST
    BM --> LOGGER_INST
    
    BATCH_OPS --> FILE_PROC
    FILE_PROC --> STATUS_TRACK
    STATUS_TRACK --> ERROR_HANDLE
    
    FM_INST --> BATCH_OPS
    LOGGER_INST --> ERROR_HANDLE
```

**BatchManager Class Architecture**

The `BatchManager` class provides centralized management of file processing operations with methods for file manager lifecycle control and batch operation coordination.

Sources: [app/abus_batch.cp310-win_amd64.pyd:1-600]()

### Key Batch Processing Methods

| Method | Purpose | Usage Pattern |
|--------|---------|---------------|
| `get_fm(key)` | Retrieve file manager by key | Access existing processing context |
| `set_fm(key, fm)` | Store file manager instance | Initialize processing context |
| `get_all_fm()` | Get all file managers | Monitor all active contexts |
| `get_all_files()` | Enumerate all managed files | Batch status operations |

The batch system integrates with the logging framework through `structlog.get_logger()` to provide comprehensive operation tracking and error reporting for automated workflows.

Sources: [app/abus_batch.cp310-win_amd64.pyd:1-600]()

## AI Engine Integration Points

Advanced users can leverage fine-grained control over individual AI engines through configuration parameters and direct engine selection. The system supports multiple models for each processing stage.

### Speech Recognition Engine Selection

Voice-Pro provides four ASR engines with different performance characteristics:

| Engine | Optimization | Use Case |
|--------|-------------|-----------|
| `openai-whisper` | Accuracy | High-quality transcription |
| `faster-whisper` | Speed | Real-time processing |
| `whisper-timestamped` | Word-level timing | Subtitle generation |
| `WhisperX` | Advanced features | Professional workflows |

### Voice Synthesis Model Options

Advanced TTS capabilities include multiple synthesis engines:

- **Edge-TTS**: 400+ voices across 100+ languages
- **F5-TTS**: Zero-shot voice cloning with fine-tuned model support
- **CosyVoice**: 9GB professional-grade model
- **kokoro**: HuggingFace Arena #2 ranked model

Sources: [README.md:86-89](), [README.md:227-235](), [docs/README.eng.md:108-118]()

## Configuration Management

Advanced configuration is managed through `config-user.json5`, which provides fine-grained control over engine parameters, quality settings, and processing options.

### Key Configuration Categories

**ASR Engine Parameters**
- Model size selection (tiny, base, small, medium, large)
- Compute type configuration (int8, int16, float16, float32)
- Denoise level settings (0-2)

**TTS Engine Settings**
- Voice selection and customization
- Speed, volume, and pitch controls
- Language-specific model routing

**Performance Optimization**
- GPU memory management
- CUDA compute type selection
- Batch processing parameters

Sources: [README.md:454-462](), [docs/README.eng.md:448-456]()

## Professional Features and Subscription Integration

Advanced usage often requires subscription-tier features that provide enhanced capabilities beyond the trial version's 60-second limit.

### Subscription Tier Capabilities

| Feature | Trial | Contributor | Premium |
|---------|-------|-------------|---------|
| Processing Length | 60 seconds | Unlimited | Unlimited |
| Translation Service | Google Translate | Google Translate | Azure Translator |
| TTS Service | Edge-TTS | Edge-TTS | Azure TTS |

Advanced workflows typically require the unlimited processing capabilities and professional-grade Azure services available in higher subscription tiers.

Sources: [README.md:467-497](), [docs/README.eng.md:460-490]()

## Advanced Integration Workflows

Power users can combine Voice-Pro's capabilities with external systems through its modular architecture and batch processing interfaces. This enables integration with content management systems, automated publishing workflows, and professional media production pipelines.

The system's design supports programmatic access to all major processing stages, making it suitable for integration into larger multimedia processing systems and automated content creation workflows.

Sources: [README.md:84-94](), [app/abus_batch.cp310-win_amd64.pyd:1-600]()

---

