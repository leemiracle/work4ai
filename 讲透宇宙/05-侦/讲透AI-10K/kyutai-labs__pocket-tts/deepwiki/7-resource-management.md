<!-- source: DeepWiki mcp.deepwiki.com · repo kyutai-labs/pocket-tts · page 7 Resource Management · fetched 2026-11-19 -->

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/utils/utils.py](pocket_tts/utils/utils.py)

</details>





## Purpose and Scope

This document describes how Pocket TTS manages external resources including model weights, audio files, voice embeddings, and cached data. Resource management encompasses:

- **Download Management**: Fetching resources from HTTP/HTTPS URLs and Hugging Face Hub (`[pocket_tts/utils/utils.py:106-129]()`).
- **Cache System**: Local caching of downloaded resources and computed voice states (`[pocket_tts/utils/utils.py:54-57]()`).
- **Predefined Voices**: Accessing pre-computed voice embeddings available from Hugging Face (`[pocket_tts/utils/utils.py:50-52]()`).
- **Memory Utilities**: Tools for monitoring resource usage and parameter counts (`[pocket_tts/utils/utils.py:60-77]()`).

For details on voice state caching specifically, see [Voice State Management](#3.2). For the overall caching architecture, see [Caching System](#7.1). For downloading logic, see [Download Management](#7.3).

## Resource Flow Overview

The following diagram illustrates how resources flow from external sources through the download and caching system to the TTS components:

```mermaid
flowchart TB
    subgraph "External Sources"
        HF["Hugging Face Hub<br/>kyutai/pocket-tts-*"]
        HTTP["HTTP/HTTPS URLs"]
        FS["Local File System"]
    end
    
    subgraph "Download Layer"
        DIN["download_if_necessary()"]
    end
    
    subgraph "Cache Layer"
        CACHE_DIR["~/.cache/pocket_tts/"]
        HASH["SHA256-named files<br/>for HTTP downloads"]
        HF_CACHE["HF Hub cache<br/>via hf_hub_download"]
    end
    
    subgraph "Resource Consumers"
        TTSModel["TTSModel.load_model()"]
        VOICE_LOAD["get_predefined_voice()"]
    end
    
    HF -->|"hf://"| DIN
    HTTP -->|"http(s)://"| DIN
    FS -->|"local path"| DIN
    
    DIN -->|"HTTP downloads"| HASH
    DIN -->|"HF downloads"| HF_CACHE
    DIN -->|"local paths"| FS
    
    HASH --> CACHE_DIR
    HF_CACHE -.->|"managed by<br/>huggingface_hub"| CACHE_DIR
    
    CACHE_DIR --> TTSModel
    CACHE_DIR --> VOICE_LOAD
```

**Sources:** [pocket_tts/utils/utils.py:106-129]()

## Cache Directory Structure

Pocket TTS uses a centralized cache directory for storing downloaded resources. The cache directory is created by the `make_cache_directory()` function (`[pocket_tts/utils/utils.py:54-57]()`).

### Cache Location

The cache directory is located at:
```
~/.cache/pocket_tts/
```
`[pocket_tts/utils/utils.py:55-55]()`

### Directory Creation

The cache directory is created lazily when needed, with all parent directories created if they don't exist:

`[pocket_tts/utils/utils.py:54-57]()`

### Cache Contents

| Resource Type | File Pattern | Description |
|--------------|-------------|-------------|
| HTTP Downloads | `{sha256}.{ext}` | Files downloaded from HTTP/HTTPS URLs, named by SHA256 hash (`[pocket_tts/utils/utils.py:109-110]()`). |
| Predefined Voices | (via HF Hub) | Voice embeddings cached by `huggingface_hub` (`[pocket_tts/utils/utils.py:126-127]()`). |
| Model Weights | (via HF Hub) | Model checkpoint files cached by `huggingface_hub` (`[pocket_tts/utils/utils.py:126-127]()`). |

**Sources:** [pocket_tts/utils/utils.py:54-57](), [pocket_tts/utils/utils.py:106-129]()

## Download Management System

The `download_if_necessary()` function is the central entry point for all resource downloads (`[pocket_tts/utils/utils.py:106-130]`). It handles multiple URL schemes and implements caching to avoid redundant downloads.

```mermaid
flowchart TB
    START["download_if_necessary(file_path)"]
    
    CHECK_HTTP{"Starts with<br/>http:// or https://?"}
    CHECK_HF{"Starts with<br/>hf://?"}
    LOCAL["Return Path(file_path)"]
    
    HTTP_CACHE["Compute SHA256 hash<br/>of URL"]
    HTTP_CHECK{"File exists<br/>in cache?"}
    HTTP_DOWNLOAD["requests.get(file_path)<br/>Save to cache"]
    HTTP_RETURN["Return cached Path"]
    
    HF_PARSE["Parse hf://org/repo/path@rev"]
    HF_CALL["hf_hub_download()<br/>repo_id, filename, revision"]
    HF_RETURN["Return HF cache Path"]
    
    START --> CHECK_HTTP
    CHECK_HTTP -->|"Yes"| HTTP_CACHE
    CHECK_HTTP -->|"No"| CHECK_HF
    
    HTTP_CACHE --> HTTP_CHECK
    HTTP_CHECK -->|"No"| HTTP_DOWNLOAD
    HTTP_CHECK -->|"Yes"| HTTP_RETURN
    HTTP_DOWNLOAD --> HTTP_RETURN
    
    CHECK_HF -->|"Yes"| HF_PARSE
    CHECK_HF -->|"No"| LOCAL
    
    HF_PARSE --> HF_CALL
    HF_CALL --> HF_RETURN
```

**Sources:** [pocket_tts/utils/utils.py:106-129]()

### URL Scheme Handling

The function supports three types of resource locations:

#### 1. HTTP/HTTPS URLs
Files are downloaded using `requests` and cached with SHA256-based naming in the `pocket_tts` cache directory (`[pocket_tts/utils/utils.py:107-116]()`). Identical URLs map to the same cached file.

#### 2. Hugging Face Hub URLs
Resources use the `hf://` scheme (e.g., `hf://org/repo/path/file@revision`). The function parses the repository ID, filename, and optional revision before calling `hf_hub_download()` (`[pocket_tts/utils/utils.py:117-127]()`).

#### 3. Local File Paths
If no network scheme is detected, the string is treated as a local filesystem path (`[pocket_tts/utils/utils.py:128-129]()`).

For details, see [Download Management](#7.3).

## Predefined Voice Resources

Pocket TTS provides access to predefined voice embeddings and their source audio origins (`[pocket_tts/utils/utils.py:19-47]()`).

### Available Predefined Voices

The dictionary `_ORIGINS_OF_PREDEFINED_VOICES` maps voice names to their original source audio or hosted assets on Hugging Face Hub (`[pocket_tts/utils/utils.py:19-47]()`).

| Voice Name | Source URL |
|-----------|------------|
| cosette | `hf://kyutai/tts-voices/expresso/ex04-ex02_confused_001_channel1_499s.wav` (`[pocket_tts/utils/utils.py:20-20]`) |
| marius | `hf://kyutai/tts-voices/voice-donations/Selfie.wav` (`[pocket_tts/utils/utils.py:21-21]`) |
| alba | `hf://kyutai/tts-voices/alba-mackenna/casual.wav` (`[pocket_tts/utils/utils.py:23-23]`) |
| jean | `hf://kyutai/tts-voices/ears/p010/freeform_speech_01_enhanced.wav` (`[pocket_tts/utils/utils.py:24-24]`) |

**Sources:** [pocket_tts/utils/utils.py:19-47]()

### Voice Loading Mechanism

The `get_predefined_voice()` function generates a URL for pre-computed Safetensors embeddings:

`[pocket_tts/utils/utils.py:50-52]()`

These embeddings are hosted in the `kyutai/pocket-tts-without-voice-cloning` repository (`[pocket_tts/utils/utils.py:51-51]()`). 

For details, see [Predefined Voices](#7.2).

## Memory and Performance Utilities

### Parameter Counting
`print_nb_parameters()` logs the number of parameters in a model, iterating through the `state_dict()` to provide a detailed breakdown and total count (`[pocket_tts/utils/utils.py:60-67]()`).

### Memory Footprint
`size_of_dict()` recursively calculates the total memory size (in bytes) of a dictionary containing PyTorch tensors (`[pocket_tts/utils/utils.py:70-77]()`).

### Execution Time
The `display_execution_time` context manager is used to measure and log the duration of tasks in milliseconds (`[pocket_tts/utils/utils.py:80-103]()`).

**Sources:** [pocket_tts/utils/utils.py:60-103]()

---

