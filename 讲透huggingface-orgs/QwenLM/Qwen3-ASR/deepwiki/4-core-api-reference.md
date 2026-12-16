<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 4 Core API Reference · fetched 2026-11-18 -->

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_asr/__init__.py](qwen_asr/__init__.py)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



The Core API consists of the primary Python classes exposed by the `qwen-asr` package for programmatic access to automatic speech recognition and timestamp generation functionality. This page provides an overview of the main API components and their relationships.

For detailed documentation of specific classes, see:
- [Qwen3ASRModel](#4.1) - Main ASR transcription interface
- [Qwen3ForcedAligner](#4.2) - Timestamp generation interface
- [Audio Input Formats](#4.3) - Supported audio input types

For information about inference backends and performance optimization, see [Inference Backends](#5).

---

## Public API Exports

The `qwen_asr` package exposes three main components through [qwen_asr/__init__.py:20-23]():

| Export | Type | Purpose |
|--------|------|---------|
| `Qwen3ASRModel` | Class | Main ASR transcription model supporting 52 languages |
| `Qwen3ForcedAligner` | Class | Word and character-level timestamp generation for 11 languages |
| `parse_asr_output` | Function | Utility for parsing raw ASR output strings |

```mermaid
graph TB
    subgraph "qwen_asr Package Exports"
        INIT["qwen_asr/__init__.py"]
        ASR["Qwen3ASRModel"]
        FA["Qwen3ForcedAligner"]
        PARSE["parse_asr_output()"]
    end
    
    subgraph "Implementation Modules"
        ASR_IMPL["inference/qwen3_asr.py"]
        FA_IMPL["inference/qwen3_forced_aligner.py"]
        UTILS_IMPL["inference/utils.py"]
    end
    
    INIT -->|"imports"| ASR
    INIT -->|"imports"| FA
    INIT -->|"imports"| PARSE
    
    ASR -.->|"implemented in"| ASR_IMPL
    FA -.->|"implemented in"| FA_IMPL
    PARSE -.->|"implemented in"| UTILS_IMPL
    
    USER["User Code"] -->|"from qwen_asr import"| INIT
```

**Sources:** [qwen_asr/__init__.py:1-26]()

---

## Class Architecture

The Core API provides two main model classes that can be used independently or together. Both classes follow a similar initialization and inference pattern.

```mermaid
classDiagram
    class Qwen3ASRModel {
        +from_pretrained(model_path, dtype, device_map, ...)
        +transcribe(audio, language, return_time_stamps, context, ...)
        -forced_aligner: Qwen3ForcedAligner
        -max_inference_batch_size: int
        -max_new_tokens: int
    }
    
    class Qwen3ForcedAligner {
        +from_pretrained(model_path, dtype, device_map, ...)
        +align(audio, text, language, ...)
    }
    
    class TranscriptionResult {
        +language: str
        +text: str
        +time_stamps: List~TimeStampSegment~
    }
    
    class TimeStampSegment {
        +text: str
        +start_time: float
        +end_time: float
    }
    
    Qwen3ASRModel "0..1" --> "0..1" Qwen3ForcedAligner : optionally uses
    Qwen3ASRModel --> TranscriptionResult : returns
    TranscriptionResult --> TimeStampSegment : contains
    Qwen3ForcedAligner --> TimeStampSegment : returns
```

**Sources:** [examples/example_qwen3_asr_transformers.py:128-141](), [examples/example_qwen3_forced_aligner.py:199-204]()

---

## Basic Usage Patterns

### Single Audio Transcription

The simplest usage pattern involves initializing a model and transcribing a single audio input:

```python
from qwen_asr import Qwen3ASRModel
import torch

# Initialize model
asr = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0"
)

# Transcribe audio
results = asr.transcribe(
    audio="https://example.com/audio.wav",
    language=None,  # Auto-detect
    return_time_stamps=False
)

print(results[0].text)
print(results[0].language)
```

**Sources:** [examples/example_qwen3_asr_transformers.py:74-81]()

### Batch Transcription

The API supports batch processing with mixed audio input formats:

```python
# Batch with mixed inputs
results = asr.transcribe(
    audio=[url1, base64_data, (numpy_array, sample_rate)],
    language=["Chinese", "English", None],
    context=["", "specialized context", ""],
    return_time_stamps=False
)

for i, result in enumerate(results):
    print(f"Sample {i}: {result.text}")
```

**Sources:** [examples/example_qwen3_asr_transformers.py:84-98]()

---

## Audio Input Flexibility

The Core API accepts three distinct audio input formats, allowing users to choose the most convenient option:

```mermaid
graph LR
    subgraph "Audio Input Types"
        URL["URL String<br/>'https://...'"]
        B64["Base64 Data URL<br/>'data:audio/wav;base64,...'"]
        NP["NumPy Tuple<br/>(np.ndarray, sample_rate)"]
    end
    
    subgraph "API Methods"
        TRANS["transcribe()"]
        ALIGN["align()"]
    end
    
    subgraph "Internal Processing"
        PARSE["Audio Parser"]
        RESAMPLE["Resampler (16kHz)"]
        FEAT["Feature Extraction"]
    end
    
    URL --> TRANS
    B64 --> TRANS
    NP --> TRANS
    
    URL --> ALIGN
    B64 --> ALIGN
    NP --> ALIGN
    
    TRANS --> PARSE
    ALIGN --> PARSE
    PARSE --> RESAMPLE
    RESAMPLE --> FEAT
```

| Format | Example | Use Case |
|--------|---------|----------|
| **HTTP(S) URL** | `"https://example.com/audio.wav"` | Remote audio files |
| **Base64 Data URL** | `"data:audio/wav;base64,UklGRiQAA..."` | Embedded audio data |
| **NumPy Tuple** | `(wav_array, 16000)` | In-memory audio arrays |

**Sources:** [examples/example_qwen3_asr_transformers.py:45-59](), [examples/example_qwen3_forced_aligner.py:51-94]()

---

## ASR and ForcedAligner Integration

The `Qwen3ASRModel` can optionally integrate a `Qwen3ForcedAligner` for timestamp generation. This integration happens automatically when `return_time_stamps=True`.

```mermaid
sequenceDiagram
    participant User
    participant Qwen3ASRModel
    participant ASRBackend as "ASR Backend<br/>(Transformers/vLLM)"
    participant Qwen3ForcedAligner
    
    User->>Qwen3ASRModel: transcribe(audio, return_time_stamps=True)
    
    Qwen3ASRModel->>ASRBackend: Generate transcription
    ASRBackend-->>Qwen3ASRModel: text + language
    
    alt forced_aligner configured
        Qwen3ASRModel->>Qwen3ForcedAligner: align(audio, text, language)
        Qwen3ForcedAligner-->>Qwen3ASRModel: List[TimeStampSegment]
        Qwen3ASRModel-->>User: TranscriptionResult with time_stamps
    else no forced_aligner
        Qwen3ASRModel-->>User: TranscriptionResult with time_stamps=None
    end
```

### Integrated Usage

```python
# Initialize with forced aligner
asr = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs=dict(
        dtype=torch.bfloat16,
        device_map="cuda:0"
    )
)

# Timestamps are automatically generated when requested
results = asr.transcribe(
    audio=url,
    return_time_stamps=True
)

for segment in results[0].time_stamps:
    print(f"{segment.text}: {segment.start_time}-{segment.end_time}s")
```

**Sources:** [examples/example_qwen3_asr_transformers.py:128-141](), [examples/example_qwen3_asr_transformers.py:101-109]()

### Standalone ForcedAligner Usage

The `Qwen3ForcedAligner` can also be used independently when you already have transcribed text:

```python
from qwen_asr import Qwen3ForcedAligner

aligner = Qwen3ForcedAligner.from_pretrained(
    "Qwen/Qwen3-ForcedAligner-0.6B",
    dtype=torch.bfloat16,
    device_map="cuda:0"
)

# Align existing transcript with audio
results = aligner.align(
    audio=url,
    text="甚至出现交易几乎停滞的情况。",
    language="Chinese"
)

for segment in results[0]:
    print(f"{segment.text}: {segment.start_time}-{segment.end_time}s")
```

**Sources:** [examples/example_qwen3_forced_aligner.py:116-127]()

---

## Return Types and Data Structures

### TranscriptionResult

The `transcribe()` method returns a list of results with the following structure:

| Attribute | Type | Description |
|-----------|------|-------------|
| `language` | `str` | Detected or forced language (e.g., "Chinese", "English") |
| `text` | `str` | Transcribed text content |
| `time_stamps` | `List[TimeStampSegment]` or `None` | Word/character-level timestamps if requested |

**Example Access Pattern:**

```python
results = asr.transcribe(audio=[url1, url2], return_time_stamps=True)

# First sample
print(f"Language: {results[0].language}")
print(f"Text: {results[0].text}")

# Timestamps (if available)
if results[0].time_stamps:
    first_segment = results[0].time_stamps[0]
    print(f"First segment: '{first_segment.text}' at {first_segment.start_time}s")
```

**Sources:** [examples/example_qwen3_asr_transformers.py:62-71]()

### TimeStampSegment

Timestamp segments returned by `align()` or included in `TranscriptionResult.time_stamps`:

| Attribute | Type | Description |
|-----------|------|-------------|
| `text` | `str` | Word or character segment text |
| `start_time` | `float` | Segment start time in seconds |
| `end_time` | `float` | Segment end time in seconds |

**Example Access Pattern:**

```python
aligner_results = aligner.align(audio=url, text=text, language="Chinese")

# Each result is a list of TimeStampSegments
for segment in aligner_results[0]:
    duration = segment.end_time - segment.start_time
    print(f"'{segment.text}': {segment.start_time:.2f}s → {segment.end_time:.2f}s ({duration:.2f}s)")
```

**Sources:** [examples/example_qwen3_forced_aligner.py:97-113]()

---

## Initialization Parameters

Both `Qwen3ASRModel` and `Qwen3ForcedAligner` share common initialization parameters through their `from_pretrained()` class methods:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_path` | `str` | HuggingFace model identifier or local path |
| `dtype` | `torch.dtype` | Model precision (e.g., `torch.bfloat16`, `torch.float16`) |
| `device_map` | `str` or `dict` | Device placement (e.g., `"cuda:0"`, `"auto"`) |
| `attn_implementation` | `str` (optional) | Attention backend (e.g., `"flash_attention_2"`) |

**Qwen3ASRModel-Specific Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `forced_aligner` | `str` or `Qwen3ForcedAligner` | `None` | Path to forced aligner model or instance |
| `forced_aligner_kwargs` | `dict` | `{}` | Initialization kwargs for forced aligner |
| `max_inference_batch_size` | `int` | `32` | Maximum batch size for inference |
| `max_new_tokens` | `int` | `256` | Maximum tokens to generate per sample |

**Sources:** [examples/example_qwen3_asr_transformers.py:128-141](), [examples/example_qwen3_forced_aligner.py:199-204]()

---

## Language Control

### Auto-Detection

When `language=None`, the model automatically detects the input language:

```python
results = asr.transcribe(audio=url, language=None)
print(results[0].language)  # e.g., "Chinese" or "English"
```

### Forced Language

Specify the output language explicitly to skip detection:

```python
# Force English transcription
results = asr.transcribe(audio=url, language="English")

# Batch with mixed language settings
results = asr.transcribe(
    audio=[url1, url2, url3],
    language=["Chinese", None, "English"]  # Mixed: forced, auto, forced
)
```

**Sources:** [examples/example_qwen3_asr_transformers.py:84-98]()

---

## Context Parameter

The optional `context` parameter provides hints to improve transcription accuracy for domain-specific terms or proper nouns:

```python
results = asr.transcribe(
    audio=url,
    context="交易 停滞",  # Context hint for Chinese financial terms
    language="Chinese"
)
```

In batch mode, context can be provided per sample:

```python
results = asr.transcribe(
    audio=[url1, url2, url3],
    context=["", "specialized terminology", ""],  # Empty string for no context
    language=["Chinese", "English", "Chinese"]
)
```

**Sources:** [examples/example_qwen3_asr_transformers.py:91-96](), [examples/example_qwen3_asr_transformers.py:116-121]()

---

## Error Handling

The Core API methods may raise exceptions in the following scenarios:

| Scenario | Exception Type | Example |
|----------|---------------|---------|
| Invalid audio URL | Network exceptions | URL not accessible, timeout |
| Malformed base64 | Decoding exceptions | Invalid base64 encoding |
| Unsupported audio format | Audio processing exceptions | Corrupt audio file |
| Device memory exceeded | CUDA exceptions | Batch size too large for GPU |
| Invalid language parameter | ValueError | Unsupported language code |

Example error handling pattern:

```python
try:
    results = asr.transcribe(audio=url, language="Chinese")
except Exception as e:
    print(f"Transcription failed: {e}")
```

---

## Summary

The Core API provides:

1. **Two main classes**: `Qwen3ASRModel` for transcription, `Qwen3ForcedAligner` for timestamps
2. **Flexible audio inputs**: URLs, base64, and NumPy arrays
3. **Batch processing**: Mixed inputs, languages, and contexts in a single call
4. **Optional timestamp generation**: Integrated or standalone forced alignment
5. **Language control**: Auto-detection or forced language output
6. **Context hints**: Improve accuracy for domain-specific terminology

For detailed API reference and advanced features, see the sub-pages: [Qwen3ASRModel](#4.1), [Qwen3ForcedAligner](#4.2), and [Audio Input Formats](#4.3).

**Sources:** [qwen_asr/__init__.py:1-26](), [examples/example_qwen3_asr_transformers.py:1-151](), [examples/example_qwen3_forced_aligner.py:1-214]()

---

