<!-- source: DeepWiki mcp.deepwiki.com · repo KittenML/KittenTTS · page 4 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kittentts/get_model.py](kittentts/get_model.py)
- [kittentts/onnx_model.py](kittentts/onnx_model.py)

</details>



This page provides comprehensive documentation for all public classes, methods, and functions in the KittenTTS API. It covers the main user-facing interfaces for text-to-speech synthesis, model management, and configuration options.

For architectural details about how these components work internally, see [Architecture](#3). For usage examples and tutorials, see [Getting Started](#2).

## API Overview

The KittenTTS public API consists of three main entry points that provide different levels of abstraction for text-to-speech functionality:

```mermaid
graph TB
    subgraph "Public_API_Surface"
        A["KittenTTS_class"]
        B["get_model_function"]  
        C["download_from_huggingface_function"]
    end
    
    subgraph "Core_Implementation"
        D["KittenTTS_1_Onnx_class"]
        E["onnxruntime_InferenceSession"]
        F["Voice_Embeddings_npz"]
    end
    
    subgraph "External_Services"
        G["Hugging_Face_Hub"]
        H["Local_Cache_Dir"]
    end
    
    A --> D
    B --> A
    C --> D
    D --> E
    D --> F
    C --> G
    C --> H
    A --> C
```

**Sources:** [kittentts/get_model.py:7-55](), [kittentts/get_model.py:58-98](), [kittentts/onnx_model.py:80-106]()

## Quick Reference

| Component | Purpose | Primary Methods | Location |
|-----------|---------|----------------|----------|
| `KittenTTS` | Main user interface for TTS synthesis | `generate()`, `generate_to_file()`, `available_voices` | [kittentts/get_model.py:7-55]() |
| `get_model()` | Legacy function for model instantiation | Returns `KittenTTS` instance | [kittentts/get_model.py:101-103]() |
| `download_from_huggingface()` | Model acquisition from HF Hub | Downloads and instantiates `KittenTTS_1_Onnx` | [kittentts/get_model.py:58-98]() |
| `KittenTTS_1_Onnx` | Low-level ONNX inference engine | `generate_single_chunk()`, `_prepare_inputs()` | [kittentts/onnx_model.py:80-185]() |

**Sources:** [kittentts/get_model.py:7-103](), [kittentts/onnx_model.py:80-185]()

## API Call Flow

This diagram shows how user API calls translate to internal operations and code entities:

```mermaid
sequenceDiagram
    participant User
    participant KittenTTS as "KittenTTS_Class"
    participant DFH as "download_from_huggingface()"
    participant HF as "hf_hub_download()"
    participant ONNX as "KittenTTS_1_Onnx_Class"
    participant GEN as "model.generate()"
    
    User->>KittenTTS: "KittenTTS(model_name, cache_dir)"
    KittenTTS->>DFH: "download_from_huggingface(repo_id, cache_dir)"
    DFH->>HF: "fetch config.json"
    DFH->>HF: "fetch model_file and voices"
    HF-->>DFH: "local file paths"
    DFH->>ONNX: "KittenTTS_1_Onnx(model_path, voices_path, ...)"
    ONNX-->>DFH: "instance"
    DFH-->>KittenTTS: "self.model = instance"
    
    User->>KittenTTS: "generate(text, voice, speed)"
    KittenTTS->>GEN: "self.model.generate(text, voice, speed)"
    GEN-->>KittenTTS: "numpy.ndarray"
    KittenTTS-->>User: "audio data"
```

**Sources:** [kittentts/get_model.py:10-24](), [kittentts/get_model.py:26-38](), [kittentts/get_model.py:58-98](), [kittentts/onnx_model.py:142-148]()

## Constructor Parameters and Return Types

### KittenTTS Class Initialization

The `KittenTTS` constructor handles model resolution and caching:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name` | `str` | `"KittenML/kitten-tts-nano-0.8"` | HF repository ID or short name |
| `cache_dir` | `str` or `None` | `None` | Custom cache directory path |

**Name Resolution Logic:**
- If `model_name` contains `/`: Used as full repository ID [kittentts/get_model.py:21-22]().
- If no `/` present: Prefixed with `"KittenML/"` namespace [kittentts/get_model.py:18-20]().

**Sources:** [kittentts/get_model.py:10-24]()

### Audio Generation Methods

The high-level API provides two ways to retrieve synthesized audio:

| Method | Return Type | Sample Rate | Description |
|--------|-------------|-------------|-------------|
| `generate()` | `numpy.ndarray` | 24 kHz | Returns raw audio data [kittentts/get_model.py:26-38](). |
| `generate_to_file()` | `None` | Configurable | Saves audio to disk via `soundfile` [kittentts/get_model.py:40-50](). |

**Sources:** [kittentts/get_model.py:26-50](), [kittentts/onnx_model.py:142-185]()

## Voice and Speed Parameters

### Voice Selection

The `voice` parameter accepts predefined voice identifiers or aliases defined in the model configuration. The `KittenTTS.available_voices` property provides a list of human-readable names [kittentts/get_model.py:52-55]().

```mermaid
graph LR
    subgraph "Input_Voice_Identifier"
        A["Voice_Name_e.g._'Bella'"]
    end
    
    subgraph "Internal_Mapping"
        B["voice_aliases_lookup"]
        C["expr-voice-X-f/m"]
    end
    
    subgraph "Data_Retrieval"
        D["voices.npz_Embeddings"]
    end
    
    A --> B
    B --> C
    C --> D
```

**Sources:** [kittentts/get_model.py:52-55](), [kittentts/onnx_model.py:103-114](), [kittentts/onnx_model.py:133-134]()

### Speed Control

The `speed` parameter is a `float` (default `1.0`) that adjusts the synthesis rate. It is combined with `speed_priors` from the model configuration during input preparation [kittentts/onnx_model.py:116-117]().

**Sources:** [kittentts/get_model.py:26](), [kittentts/onnx_model.py:108-140]()

## Error Handling

The API validates model configurations and input parameters:

| Error Type | Trigger Condition | Source Location |
|------------|-------------------|----------------|
| `ValueError` | Unsupported model type (not `ONNX1` or `ONNX2`) | [kittentts/get_model.py:79-80]() |
| `ValueError` | Requested voice not found in `available_voices` | [kittentts/onnx_model.py:113-114]() |
| `KeyError` | Tokenization character not in `word_index_dictionary` | [kittentts/onnx_model.py:75-76]() |

**Sources:** [kittentts/get_model.py:79-80](), [kittentts/onnx_model.py:113-114]()

## Detailed Component Documentation

For comprehensive documentation of individual API components, see the following child pages:

- **[KittenTTS Class](#4.1)** — Complete documentation of the main `KittenTTS` class including constructor parameters, `generate()`, and the `available_voices` property.
- **[Model Loading Functions](#4.2)** — Documentation for `get_model()` and `download_from_huggingface()`, including the `config.json` schema and asset retrieval lifecycle.
- **[ONNX Implementation](#4.3)** — Lower-level documentation of the `KittenTTS_1_Onnx` class, `TextCleaner`, and text processing utilities like `chunk_text`.

**Sources:** [kittentts/get_model.py:1-103](), [kittentts/onnx_model.py:1-185]()

---

