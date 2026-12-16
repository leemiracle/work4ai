<!-- source: DeepWiki mcp.deepwiki.com · repo SYSTRAN/faster-whisper · page 9 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/__init__.py](faster_whisper/__init__.py)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [faster_whisper/utils.py](faster_whisper/utils.py)

</details>



This document provides a complete reference for the faster-whisper public API. It covers all classes, methods, data structures, and utility functions exposed by the library. For detailed documentation of specific components, see:

- For complete `WhisperModel` API details, see [WhisperModel API](#9.1)
- For complete `BatchedInferencePipeline` API details, see [BatchedInferencePipeline API](#9.2)
- For utility function details, see [Utility Functions API](#9.3)
- For usage examples and practical guides, see [Usage Guide](#8)

---

## API Surface Overview

The faster-whisper library exposes a minimal, focused API through its top-level module. All public symbols are imported into the `faster_whisper` namespace for convenient access.

**Diagram: Public API Structure**

```mermaid
graph TB
    subgraph "faster_whisper Package"
        INIT["__init__.py"]
    end
    
    subgraph "Core Classes"
        WM["WhisperModel"]
        BIP["BatchedInferencePipeline"]
    end
    
    subgraph "Data Structures"
        SEG["Segment<br/>dataclass"]
        WORD["Word<br/>dataclass"]
        INFO["TranscriptionInfo<br/>dataclass"]
        OPT["TranscriptionOptions<br/>dataclass"]
        VAD["VadOptions<br/>dataclass"]
    end
    
    subgraph "Utility Functions"
        AVAIL["available_models()"]
        DOWN["download_model()"]
        DEC["decode_audio()"]
        FMT["format_timestamp()"]
    end
    
    INIT --> WM
    INIT --> BIP
    INIT --> AVAIL
    INIT --> DOWN
    INIT --> DEC
    INIT --> FMT
    
    WM -.returns.-> SEG
    WM -.returns.-> INFO
    BIP -.returns.-> SEG
    BIP -.returns.-> INFO
    
    SEG -.contains.-> WORD
    INFO -.contains.-> OPT
    INFO -.contains.-> VAD
```

**Sources:** [faster_whisper/__init__.py:1-14]()

---

## Core Transcription Classes

The library provides two primary interfaces for speech-to-text transcription, each optimized for different use cases.

### Class Comparison

| Class | Purpose | Processing Mode | Best For | VAD Default |
|-------|---------|----------------|----------|-------------|
| `WhisperModel` | Standard transcription with quality fallback | Sequential | Single files, real-time, maximum quality | Off (optional) |
| `BatchedInferencePipeline` | High-throughput batch processing | Parallel batched | Bulk processing, offline workflows | On (always enabled) |

**Diagram: Transcription Class APIs**

```mermaid
graph TB
    subgraph "WhisperModel"
        WM_INIT["__init__()<br/>model_size_or_path, device, compute_type"]
        WM_TRANS["transcribe()<br/>→ (Iterable[Segment], TranscriptionInfo)"]
        WM_DETECT["detect_language()<br/>→ (str, float, List[Tuple])"]
        WM_ENCODE["encode()<br/>→ StorageView"]
        WM_PROPS["supported_languages: List[str]"]
    end
    
    subgraph "BatchedInferencePipeline"
        BIP_INIT["__init__()<br/>model: WhisperModel"]
        BIP_TRANS["transcribe()<br/>→ (Iterable[Segment], TranscriptionInfo)"]
        BIP_FWD["forward()<br/>internal batch processing"]
    end
    
    WM_INIT --> WM_TRANS
    WM_INIT --> WM_DETECT
    WM_INIT --> WM_ENCODE
    WM_INIT --> WM_PROPS
    
    BIP_INIT --> BIP_TRANS
    BIP_TRANS --> BIP_FWD
    
    BIP_INIT -.requires.-> WM_INIT
```

**Sources:** [faster_whisper/transcribe.py:620-723](), [faster_whisper/transcribe.py:111-118]()

---

## WhisperModel Class

The `WhisperModel` class provides the standard interface for audio transcription with built-in quality assurance through temperature fallback.

### Constructor Signature

```python
WhisperModel(
    model_size_or_path: str,
    device: str = "auto",
    device_index: Union[int, List[int]] = 0,
    compute_type: str = "default",
    cpu_threads: int = 0,
    num_workers: int = 1,
    download_root: Optional[str] = None,
    local_files_only: bool = False,
    files: dict = None,
    revision: Optional[str] = None,
    use_auth_token: Optional[Union[str, bool]] = None,
    **model_kwargs
)
```

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_size_or_path` | `str` | Required | Model size (`tiny`, `base`, `small`, `medium`, `large-v3`, `turbo`) or path to converted model |
| `device` | `str` | `"auto"` | Computation device: `"cpu"`, `"cuda"`, or `"auto"` |
| `device_index` | `Union[int, List[int]]` | `0` | GPU device ID(s). List enables multi-GPU parallel processing |
| `compute_type` | `str` | `"default"` | Quantization type: `"float32"`, `"float16"`, `"int8_float16"`, `"int8"` |
| `cpu_threads` | `int` | `0` | Number of CPU threads (overrides `OMP_NUM_THREADS`) |
| `num_workers` | `int` | `1` | Number of parallel workers for multi-threaded calls |

### Methods

**transcribe()**

The primary method for converting audio to text. Returns a generator of `Segment` objects and a `TranscriptionInfo` metadata object.

```python
def transcribe(
    self,
    audio: Union[str, BinaryIO, np.ndarray],
    language: Optional[str] = None,
    task: str = "transcribe",
    # ... 25+ additional parameters
) -> Tuple[Iterable[Segment], TranscriptionInfo]
```

**detect_language()**

Detects the spoken language in audio features.

```python
def detect_language(
    self,
    features: np.ndarray,
    language_detection_segments: int = 1,
    language_detection_threshold: Optional[float] = 0.5
) -> Tuple[str, float, List[Tuple[str, float]]]
```

**encode()**

Encodes audio features using the Whisper encoder.

```python
def encode(
    self,
    features: np.ndarray
) -> ctranslate2.StorageView
```

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `supported_languages` | `List[str]` | Languages supported by the loaded model |

**Sources:** [faster_whisper/transcribe.py:620-1023]()

---

## BatchedInferencePipeline Class

The `BatchedInferencePipeline` class provides optimized batch processing for high-throughput transcription workloads.

### Constructor Signature

```python
BatchedInferencePipeline(
    model: WhisperModel
)
```

The pipeline wraps an existing `WhisperModel` instance and adds batching capabilities on top of it.

### Methods

**transcribe()**

Processes audio in parallel batches. The signature is similar to `WhisperModel.transcribe()` with batch-specific parameters.

```python
def transcribe(
    self,
    audio: Union[str, BinaryIO, np.ndarray],
    language: Optional[str] = None,
    task: str = "transcribe",
    batch_size: int = 8,
    # ... additional parameters
) -> Tuple[Iterable[Segment], TranscriptionInfo]
```

### Batch-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `batch_size` | `int` | `8` | Number of audio chunks to process in parallel |
| `chunk_length` | `Optional[int]` | `None` | Length of audio segments in seconds (uses feature extractor default if None) |
| `vad_filter` | `bool` | `True` | Enable VAD (always recommended for batched mode) |
| `multilingual` | `bool` | `False` | Detect language for each chunk independently |

### Key Differences from WhisperModel

| Feature | WhisperModel | BatchedInferencePipeline |
|---------|--------------|--------------------------|
| Processing | Sequential | Parallel batched |
| Temperature fallback | Yes (0.0, 0.2, 0.4, 0.6, 0.8, 1.0) | No (single temperature) |
| `condition_on_previous_text` | Supported | Always `False` |
| VAD | Optional (off by default) | Always on |
| Speed | Baseline | 3-5x faster on GPU |

**Sources:** [faster_whisper/transcribe.py:111-618]()

---

## Data Structures

The API uses several dataclasses to represent transcription results and configuration.

**Diagram: Data Structure Relationships**

```mermaid
graph LR
    subgraph "transcribe() Return"
        GEN["Generator[Segment]"]
        INFO["TranscriptionInfo"]
    end
    
    subgraph "Segment"
        SEG_FIELDS["id: int<br/>seek: int<br/>start: float<br/>end: float<br/>text: str<br/>tokens: List[int]<br/>avg_logprob: float<br/>compression_ratio: float<br/>no_speech_prob: float<br/>words: Optional[List[Word]]<br/>temperature: Optional[float]"]
    end
    
    subgraph "Word"
        WORD_FIELDS["start: float<br/>end: float<br/>word: str<br/>probability: float"]
    end
    
    subgraph "TranscriptionInfo"
        INFO_FIELDS["language: str<br/>language_probability: float<br/>duration: float<br/>duration_after_vad: float<br/>transcription_options: TranscriptionOptions<br/>vad_options: VadOptions<br/>all_language_probs: Optional[List[Tuple]]"]
    end
    
    GEN --> SEG_FIELDS
    SEG_FIELDS -.contains.-> WORD_FIELDS
    INFO --> INFO_FIELDS
```

### Segment

Represents a continuous segment of transcribed text with timing and quality metrics.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `int` | Sequential segment identifier (1-indexed) |
| `seek` | `int` | Audio frame position where segment starts |
| `start` | `float` | Start timestamp in seconds |
| `end` | `float` | End timestamp in seconds |
| `text` | `str` | Transcribed text for this segment |
| `tokens` | `List[int]` | Token IDs produced by the model |
| `avg_logprob` | `float` | Average log probability of tokens |
| `compression_ratio` | `float` | Gzip compression ratio of text (higher = more repetitive) |
| `no_speech_prob` | `float` | Probability that segment contains no speech (0.0-1.0) |
| `words` | `Optional[List[Word]]` | Word-level timestamps (only if `word_timestamps=True`) |
| `temperature` | `Optional[float]` | Sampling temperature used for this segment |

**Sources:** [faster_whisper/transcribe.py:47-68]()

### Word

Represents a single word with precise timing information.

| Field | Type | Description |
|-------|------|-------------|
| `start` | `float` | Word start timestamp in seconds |
| `end` | `float` | Word end timestamp in seconds |
| `word` | `str` | The word text (may include punctuation) |
| `probability` | `float` | Model confidence for this word (0.0-1.0) |

**Sources:** [faster_whisper/transcribe.py:31-44]()

### TranscriptionInfo

Metadata about the entire transcription process.

| Field | Type | Description |
|-------|------|-------------|
| `language` | `str` | Detected or specified language code (e.g., `"en"`) |
| `language_probability` | `float` | Confidence in language detection (0.0-1.0) |
| `duration` | `float` | Total audio duration in seconds |
| `duration_after_vad` | `float` | Duration after VAD filtering (may be less than `duration`) |
| `transcription_options` | `TranscriptionOptions` | All transcription parameters used |
| `vad_options` | `VadOptions` | VAD configuration (if enabled) |
| `all_language_probs` | `Optional[List[Tuple[str, float]]]` | Probabilities for all detected languages |

**Sources:** [faster_whisper/transcribe.py:100-109]()

### TranscriptionOptions

Configuration dataclass containing all transcription parameters. This is populated internally based on arguments passed to `transcribe()`.

| Field | Type | Example | Description |
|-------|------|---------|-------------|
| `beam_size` | `int` | `5` | Beam search width |
| `temperature` | `List[float]` | `[0.0, 0.2, 0.4, ...]` | Sampling temperatures for fallback |
| `initial_prompt` | `Optional[Union[str, Iterable[int]]]` | `"Hello"` | Context for the first window |
| `word_timestamps` | `bool` | `False` | Enable word-level timing |
| `without_timestamps` | `bool` | `False` | Disable all timestamps |
| `hotwords` | `Optional[str]` | `"Python,API"` | Hint words for the model |

*(22 total fields - see full details in [TranscriptionOptions documentation](#4.3))*

**Sources:** [faster_whisper/transcribe.py:70-98]()

### VadOptions

Configuration for Voice Activity Detection using the Silero VAD model.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `threshold` | `float` | `0.5` | Speech probability threshold (0.0-1.0) |
| `min_speech_duration_ms` | `int` | `250` | Minimum speech segment duration |
| `max_speech_duration_s` | `float` | `float('inf')` | Maximum speech segment duration |
| `min_silence_duration_ms` | `int` | `2000` | Minimum silence to split segments |
| `window_size_samples` | `int` | `1024` | VAD model window size |
| `speech_pad_ms` | `int` | `400` | Padding added to speech segments |

**Sources:** [faster_whisper/vad.py]() (referenced from transcribe.py)

---

## Utility Functions

The library provides several standalone utility functions for model management and data processing.

**Diagram: Utility Function Flow**

```mermaid
graph TB
    subgraph "Model Discovery"
        AVAIL["available_models()<br/>→ List[str]"]
        AVAIL_OUT["['tiny', 'base', 'small',<br/>'medium', 'large-v3',<br/>'turbo', ...]"]
    end
    
    subgraph "Model Download"
        DOWN["download_model()<br/>size_or_id, cache_dir"]
        HF["HuggingFace Hub<br/>huggingface_hub.snapshot_download()"]
        CACHE["~/.cache/huggingface/hub/"]
    end
    
    subgraph "Audio Processing"
        DEC["decode_audio()<br/>input, sampling_rate"]
        PYAV["PyAV/FFmpeg<br/>av.open()"]
        ARRAY["np.ndarray<br/>(samples,) float32"]
    end
    
    subgraph "Formatting"
        FMT["format_timestamp()<br/>seconds"]
        TS["'HH:MM:SS.mmm'"]
    end
    
    AVAIL --> AVAIL_OUT
    DOWN --> HF
    HF --> CACHE
    DEC --> PYAV
    PYAV --> ARRAY
    FMT --> TS
```

### available_models()

Returns the list of pre-converted model names that can be automatically downloaded.

```python
def available_models() -> List[str]
```

**Returns:** List of model size strings: `['tiny', 'tiny.en', 'base', 'base.en', 'small', 'small.en', 'medium', 'medium.en', 'large-v1', 'large-v2', 'large-v3', 'large', 'distil-small.en', 'distil-medium.en', 'distil-large-v2', 'distil-large-v3', 'large-v3-turbo', 'turbo']`

**Sources:** [faster_whisper/utils.py:34-36]()

### download_model()

Downloads a CTranslate2-converted Whisper model from the Hugging Face Hub.

```python
def download_model(
    size_or_id: str,
    output_dir: Optional[str] = None,
    local_files_only: bool = False,
    cache_dir: Optional[str] = None,
    revision: Optional[str] = None,
    use_auth_token: Optional[Union[str, bool]] = None
) -> str
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `size_or_id` | `str` | Model size name or Hugging Face repo ID |
| `output_dir` | `Optional[str]` | Custom directory to save model (uses cache if None) |
| `local_files_only` | `bool` | Only use cached files, don't download |
| `cache_dir` | `Optional[str]` | Custom cache directory path |
| `revision` | `Optional[str]` | Git revision (branch, tag, or commit hash) |
| `use_auth_token` | `Optional[Union[str, bool]]` | HuggingFace authentication token |

**Returns:** Path to the downloaded model directory

**Raises:** `ValueError` if model size is invalid

**Sources:** [faster_whisper/utils.py:49-116]()

### decode_audio()

Decodes audio from various formats to a normalized NumPy array.

```python
def decode_audio(
    input: Union[str, BinaryIO],
    sampling_rate: int = 16000,
    split_stereo: bool = False
) -> np.ndarray
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input` | `Union[str, BinaryIO]` | Required | Path to audio file or file-like object |
| `sampling_rate` | `int` | `16000` | Target sampling rate in Hz |
| `split_stereo` | `bool` | `False` | Return separate channels if True |

**Returns:** NumPy array with shape `(samples,)` for mono or `(2, samples)` for stereo when `split_stereo=True`. Values are float32 in range [-1.0, 1.0].

**Sources:** [faster_whisper/audio.py]() (referenced from __init__.py)

### format_timestamp()

Formats a timestamp in seconds to a human-readable string.

```python
def format_timestamp(
    seconds: float,
    always_include_hours: bool = False,
    decimal_marker: str = "."
) -> str
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `seconds` | `float` | Required | Timestamp in seconds (must be non-negative) |
| `always_include_hours` | `bool` | `False` | Include hours even if zero |
| `decimal_marker` | `str` | `"."` | Character to separate seconds from milliseconds |

**Returns:** Formatted string like `"01:23:45.678"` or `"23:45.678"`

**Example:**
```python
format_timestamp(83.456)  # "01:23.456"
format_timestamp(83.456, always_include_hours=True)  # "00:01:23.456"
```

**Sources:** [faster_whisper/utils.py:118-138]()

---

## API Usage Patterns

The following diagram illustrates the typical workflow for using the API from initialization through transcription.

**Diagram: Typical API Usage Flow**

```mermaid
graph TB
    START["User Application"]
    
    subgraph "Initialization"
        IMPORT["import faster_whisper"]
        CHECK["available_models()<br/>Optional: check models"]
        INIT["WhisperModel()<br/>or BatchedInferencePipeline()"]
    end
    
    subgraph "Audio Input"
        PATH["File path (str)"]
        BUF["File buffer (BinaryIO)"]
        ARR["NumPy array"]
        DECODE["decode_audio()<br/>Optional: preprocess"]
    end
    
    subgraph "Transcription"
        TRANS["model.transcribe(audio)"]
        GEN["Generator[Segment]"]
        INFO["TranscriptionInfo"]
    end
    
    subgraph "Processing Results"
        ITER["for segment in segments:"]
        ACCESS["segment.text<br/>segment.start<br/>segment.end<br/>segment.words"]
        METADATA["info.language<br/>info.duration"]
    end
    
    START --> IMPORT
    IMPORT --> CHECK
    CHECK --> INIT
    
    INIT --> TRANS
    
    PATH --> TRANS
    BUF --> TRANS
    ARR --> TRANS
    DECODE --> ARR
    
    TRANS --> GEN
    TRANS --> INFO
    
    GEN --> ITER
    ITER --> ACCESS
    INFO --> METADATA
```

**Sources:** [faster_whisper/__init__.py:1-14](), [faster_whisper/transcribe.py:747-1023]()

---

## Error Handling

The API raises standard Python exceptions for error conditions.

| Exception | Condition | Raised By |
|-----------|-----------|-----------|
| `ValueError` | Invalid model size | `download_model()` |
| `ValueError` | `max_new_tokens` + prompt length exceeds model limit | `transcribe()`, `generate_with_fallback()` |
| `RuntimeError` | No clip timestamps and VAD disabled | `BatchedInferencePipeline.transcribe()` |
| `AssertionError` | Negative timestamp in `format_timestamp()` | `format_timestamp()` |

**Sources:** [faster_whisper/utils.py:86-89](), [faster_whisper/transcribe.py:416-419](), [faster_whisper/transcribe.py:1421-1430]()

---

## Type Hints

The API extensively uses type hints for better IDE support and static analysis.

**Common Type Aliases:**

```python
from typing import Union, BinaryIO, Iterable, List, Tuple, Optional
import numpy as np

# Audio input can be path, file object, or array
AudioInput = Union[str, BinaryIO, np.ndarray]

# Language detection results
LanguageResult = Tuple[str, float, Optional[List[Tuple[str, float]]]]

# Transcription output
TranscriptionOutput = Tuple[Iterable[Segment], TranscriptionInfo]
```

**Sources:** [faster_whisper/transcribe.py:1-10]()

---

## Compatibility Notes

### CTranslate2 Integration

All model inference is performed through the `ctranslate2.models.Whisper` engine. The `WhisperModel` and `BatchedInferencePipeline` classes wrap this engine with preprocessing and postprocessing logic.

**Key CTranslate2 Objects:**

- `ctranslate2.models.Whisper`: The underlying inference engine ([faster_whisper/transcribe.py:689-698]())
- `ctranslate2.StorageView`: Encoded audio features ([faster_whisper/transcribe.py:1391-1400]())
- `ctranslate2.models.WhisperGenerationResult`: Raw generation output ([faster_whisper/transcribe.py:1402-1460]())

### NumPy Arrays

Audio data is always represented as NumPy arrays with:
- **dtype:** `float32`
- **shape:** `(samples,)` for mono audio
- **range:** `[-1.0, 1.0]` (normalized amplitude)

### Python Version

The API requires **Python 3.8+** for proper type hint support and dataclass functionality.

**Sources:** [faster_whisper/transcribe.py:13-15](), [faster_whisper/audio.py]()

---

## Next Steps

For detailed documentation of specific components:

- **[WhisperModel API](#9.1)** - Complete method signatures, parameter descriptions, and examples
- **[BatchedInferencePipeline API](#9.2)** - Batch processing details and optimization parameters
- **[Utility Functions API](#9.3)** - Detailed function documentation with examples

For practical usage:

- **[Basic Transcription](#8.1)** - Quick start examples
- **[Advanced Features](#8.2)** - Word timestamps, VAD, multilingual support
- **[Performance Optimization](#8.3)** - Tuning batch sizes and compute types

---

