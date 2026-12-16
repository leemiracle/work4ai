<!-- source: DeepWiki mcp.deepwiki.com · repo SYSTRAN/faster-whisper · page 7 Model Management · fetched 2026-11-19 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/utils.py](faster_whisper/utils.py)

</details>



This document covers the model management system in faster-whisper, which handles model discovery, downloading, and caching. The system provides automatic model retrieval from Hugging Face Hub and manages local model storage for efficient access during transcription.

For information about how models are used during transcription, see [Core Transcription System](#3). For installation requirements related to model downloads, see [Installation](#2).

## Overview

The model management system in faster-whisper consists of three main components:

- **Model Registry**: A predefined catalog of available Whisper models with their Hugging Face repository mappings
- **Download System**: Automated downloading and caching of models from Hugging Face Hub
- **Local Storage**: Efficient local caching and retrieval of downloaded models

## Model Repository Structure

### Available Models

The faster-whisper project maintains a curated set of pre-converted CTranslate2 models hosted on Hugging Face Hub. These models are defined in the `_MODELS` dictionary and accessible through the `available_models()` function.

```mermaid
graph TB
    subgraph "Model Categories"
        TINY["tiny/tiny.en<br/>Systran/faster-whisper-tiny*"]
        BASE["base/base.en<br/>Systran/faster-whisper-base*"]
        SMALL["small/small.en<br/>Systran/faster-whisper-small*"]
        MEDIUM["medium/medium.en<br/>Systran/faster-whisper-medium*"]
        LARGE["large-v1/v2/v3<br/>Systran/faster-whisper-large-*"]
        DISTIL["distil variants<br/>Systran/faster-distil-whisper-*"]
        TURBO["turbo<br/>mobiuslabsgmbh/faster-whisper-large-v3-turbo"]
    end
    
    subgraph "Functions"
        available_models["available_models()"]
        _MODELS["_MODELS dictionary"]
    end
    
    _MODELS --> available_models
    _MODELS --> TINY
    _MODELS --> BASE
    _MODELS --> SMALL
    _MODELS --> MEDIUM
    _MODELS --> LARGE
    _MODELS --> DISTIL
    _MODELS --> TURBO
```

**Sources:** [faster_whisper/utils.py:12-32](), [faster_whisper/utils.py:35-37]()

### Model Size Categories

| Category | Model Names | Repository Pattern | Use Case |
|----------|-------------|-------------------|----------|
| **Tiny** | `tiny`, `tiny.en` | `Systran/faster-whisper-tiny*` | Fast inference, limited accuracy |
| **Base** | `base`, `base.en` | `Systran/faster-whisper-base*` | Balanced speed/accuracy |
| **Small** | `small`, `small.en` | `Systran/faster-whisper-small*` | Good accuracy, moderate speed |
| **Medium** | `medium`, `medium.en` | `Systran/faster-whisper-medium*` | High accuracy |
| **Large** | `large-v1`, `large-v2`, `large-v3`, `large` | `Systran/faster-whisper-large-*` | Best accuracy |
| **Distilled** | `distil-large-v2`, `distil-medium.en`, etc. | `Systran/faster-distil-whisper-*` | Compressed models |
| **Turbo** | `turbo`, `large-v3-turbo` | `mobiuslabsgmbh/faster-whisper-large-v3-turbo` | Optimized large model |

**Sources:** [faster_whisper/utils.py:12-32]()

## Model Download System

### Download Process

The `download_model()` function handles the complete model acquisition process, including error handling and fallback to cached versions.

```mermaid
flowchart TD
    INPUT["size_or_id parameter"]
    
    INPUT --> CHECK_FORMAT{"Format check<br/>re.match('.*/.*', size_or_id)"}
    CHECK_FORMAT -->|"Direct repo ID"| REPO_ID["repo_id = size_or_id"]
    CHECK_FORMAT -->|"Model name"| LOOKUP["repo_id = _MODELS.get(size_or_id)"]
    
    LOOKUP --> VALIDATE{"repo_id exists?"}
    VALIDATE -->|"No"| ERROR["ValueError:<br/>Invalid model size"]
    VALIDATE -->|"Yes"| REPO_ID
    
    REPO_ID --> PREPARE_KWARGS["Prepare download kwargs:<br/>allow_patterns, local_files_only,<br/>cache_dir, output_dir, etc."]
    
    PREPARE_KWARGS --> DOWNLOAD["huggingface_hub.snapshot_download()"]
    
    DOWNLOAD --> SUCCESS{"Download successful?"}
    SUCCESS -->|"Yes"| RETURN_PATH["Return model path"]
    SUCCESS -->|"No"| CATCH_ERROR["Catch HfHubHTTPError or<br/>ConnectionError"]
    
    CATCH_ERROR --> LOG_WARNING["Log warning message"]
    LOG_WARNING --> RETRY_LOCAL["Retry with local_files_only=True"]
    RETRY_LOCAL --> RETURN_PATH
```

**Sources:** [faster_whisper/utils.py:50-134]()

### Download Parameters

The `download_model()` function accepts several configuration parameters for controlling the download behavior:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `size_or_id` | `str` | Model name or Hugging Face repository ID | Required |
| `output_dir` | `Optional[str]` | Custom output directory | `None` (uses cache) |
| `local_files_only` | `bool` | Skip download, use cached only | `False` |
| `cache_dir` | `Optional[str]` | Custom cache directory | `None` (default HF cache) |
| `revision` | `Optional[str]` | Git revision (branch, tag, commit) | `None` |
| `use_auth_token` | `Optional[Union[str, bool]]` | HF authentication token | `None` |

**Sources:** [faster_whisper/utils.py:50-57]()

### File Patterns and Assets

The download system specifically retrieves the following files required for CTranslate2 models:

- `config.json` - Model configuration
- `preprocessor_config.json` - Preprocessing configuration  
- `model.bin` - Model weights in CTranslate2 format
- `tokenizer.json` - Tokenizer configuration
- `vocabulary.*` - Vocabulary files

**Sources:** [faster_whisper/utils.py:92-98]()

## Caching and Storage

### Local Cache Behavior

The model management system leverages Hugging Face Hub's caching mechanism with automatic fallback behavior:

1. **Primary Download**: Attempts to download from Hugging Face Hub
2. **Error Handling**: Catches network errors (`HfHubHTTPError`, `ConnectionError`)
3. **Local Fallback**: Automatically retries with `local_files_only=True` to use cached versions
4. **Symlink Control**: Uses `local_dir_use_symlinks=False` when `output_dir` is specified

**Sources:** [faster_whisper/utils.py:117-134]()

### Progress Tracking

Downloads use a disabled tqdm progress bar (`disabled_tqdm` class) to prevent output clutter while maintaining the progress tracking interface required by `huggingface_hub.snapshot_download()`.

**Sources:** [faster_whisper/utils.py:103](), [faster_whisper/utils.py:160-163]()

## Integration with Core System

### Model Loading Flow

```mermaid
sequenceDiagram
    participant User
    participant WhisperModel
    participant download_model
    participant HuggingFaceHub
    participant LocalCache
    
    User->>WhisperModel: "__init__(model='large-v3')"
    WhisperModel->>download_model: "download_model('large-v3')"
    download_model->>download_model: "_MODELS.get('large-v3')"
    download_model->>HuggingFaceHub: "snapshot_download('Systran/faster-whisper-large-v3')"
    
    alt Download successful
        HuggingFaceHub->>LocalCache: "Store model files"
        LocalCache->>download_model: "Return cache path"
    else Network error
        download_model->>LocalCache: "Check for cached version"
        LocalCache->>download_model: "Return cached path or error"
    end
    
    download_model->>WhisperModel: "Return model path"
    WhisperModel->>User: "Model ready for transcription"
```

**Sources:** [faster_whisper/utils.py:50-134]()

### Model Path Resolution

The system supports two input formats for model identification:

1. **Named Models**: Short names like `"large-v3"` that map to predefined repositories
2. **Direct Repository IDs**: Full Hugging Face repository paths like `"Systran/faster-whisper-large-v3"`

The resolution logic uses regex pattern matching to distinguish between these formats and handle them appropriately.

**Sources:** [faster_whisper/utils.py:82-90]()

## Utility Functions

### Additional Helper Functions

The utils module provides several supporting functions for the broader faster-whisper system:

- `get_assets_path()` - Returns path to bundled assets directory
- `get_logger()` - Returns the module logger instance  
- `format_timestamp()` - Formats floating-point seconds into timestamp strings
- `get_end()` - Extracts the end timestamp from transcription segments

**Sources:** [faster_whisper/utils.py:40-42](), [faster_whisper/utils.py:45-47](), [faster_whisper/utils.py:137-157](), [faster_whisper/utils.py:166-170]()

---

