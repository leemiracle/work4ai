<!-- source: DeepWiki mcp.deepwiki.com · repo SYSTRAN/faster-whisper · page 8 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This document provides practical examples and workflows for using faster-whisper to transcribe audio files. It demonstrates the core transcription APIs (`WhisperModel` and `BatchedInferencePipeline`), configuration options, and how to work with transcription results.

For detailed parameter documentation, see [API Reference](#9). For specific advanced features like word timestamps and VAD filtering, see [Advanced Features](#8.2). For performance tuning, see [Performance Optimization](#8.3).

---

## Core Transcription Workflow

The typical transcription workflow follows three steps: model initialization, transcription execution, and result processing. The following diagram shows how these steps map to code entities:

**Workflow: From Audio File to Transcription Results**

```mermaid
flowchart TB
    subgraph "Step 1: Model Initialization"
        USER["Audio File<br/>(mp3, wav, flac, etc.)"]
        INIT["WhisperModel()<br/>or BatchedInferencePipeline()"]
        MODEL_SIZE["model_size parameter<br/>'tiny', 'base', 'small',<br/>'medium', 'large-v3', 'turbo'"]
        DEVICE["device parameter<br/>'cpu', 'cuda', 'auto'"]
        COMPUTE["compute_type parameter<br/>'float16', 'int8', 'float32'"]
    end
    
    subgraph "Step 2: Transcription Execution"
        TRANSCRIBE["model.transcribe()"]
        AUDIO_PARAM["audio parameter<br/>file path or np.ndarray"]
        OPTIONS["Optional parameters:<br/>language, beam_size,<br/>vad_filter, word_timestamps"]
    end
    
    subgraph "Step 3: Result Processing"
        RETURN["Returns tuple:<br/>(segments, info)"]
        SEGMENTS["segments: Iterable[Segment]<br/>Generator of transcription segments"]
        INFO["info: TranscriptionInfo<br/>Metadata about transcription"]
        ITERATE["Iterate segments:<br/>for segment in segments"]
        SEGMENT_DATA["segment.text<br/>segment.start<br/>segment.end<br/>segment.words"]
    end
    
    MODEL_SIZE --> INIT
    DEVICE --> INIT
    COMPUTE --> INIT
    INIT --> TRANSCRIBE
    
    USER --> AUDIO_PARAM
    AUDIO_PARAM --> TRANSCRIBE
    OPTIONS --> TRANSCRIBE
    
    TRANSCRIBE --> RETURN
    RETURN --> SEGMENTS
    RETURN --> INFO
    SEGMENTS --> ITERATE
    ITERATE --> SEGMENT_DATA
```

Sources: [faster_whisper/transcribe.py:620-698](), [faster_whisper/transcribe.py:747-791](), [README.md:125-148]()

---

## Standard Transcription with WhisperModel

The `WhisperModel` class provides the primary interface for transcription with sequential processing and robust error handling.

### Minimal Example

```python
from faster_whisper import WhisperModel

# Initialize model
model = WhisperModel("base", device="cuda", compute_type="float16")

# Transcribe audio
segments, info = model.transcribe("audio.mp3")

# Process results
for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
```

**Key Classes and Methods:**
- `WhisperModel.__init__()`: Initialize model with size and device settings [faster_whisper/transcribe.py:621-635]()
- `WhisperModel.transcribe()`: Main transcription method [faster_whisper/transcribe.py:747-791]()
- Return value: Tuple of `(Iterable[Segment], TranscriptionInfo)` [faster_whisper/transcribe.py:791]()

### Model Initialization Parameters

The following table summarizes the key initialization parameters for `WhisperModel`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_size_or_path` | `str` | Required | Model size ("tiny", "base", "small", "medium", "large-v3", "turbo") or path to converted model |
| `device` | `str` | `"auto"` | Device for computation: "cpu", "cuda", or "auto" |
| `device_index` | `int` or `List[int]` | `0` | GPU device ID(s). Use list for multi-GPU inference |
| `compute_type` | `str` | `"default"` | Quantization: "float16", "int8", "int8_float16", "float32" |
| `cpu_threads` | `int` | `0` | Number of CPU threads (0 = use OMP_NUM_THREADS) |
| `num_workers` | `int` | `1` | Number of parallel workers for multi-threaded inference |

Sources: [faster_whisper/transcribe.py:621-635](), [faster_whisper/transcribe.py:638-670]()

### Common Transcription Parameters

The `transcribe()` method accepts numerous parameters to control behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio` | `str`, `BinaryIO`, or `np.ndarray` | Required | Audio file path, file-like object, or waveform array |
| `language` | `str` | `None` | Language code ("en", "fr", etc.). Auto-detected if None |
| `task` | `str` | `"transcribe"` | Task type: "transcribe" or "translate" (to English) |
| `beam_size` | `int` | `5` | Beam search width. Higher = more accurate but slower |
| `temperature` | `float` or `List[float]` | `[0.0, 0.2, 0.4, 0.6, 0.8, 1.0]` | Sampling temperatures for fallback on failure |
| `vad_filter` | `bool` | `False` | Enable Voice Activity Detection to remove silence |
| `word_timestamps` | `bool` | `False` | Extract word-level timestamps using alignment |
| `initial_prompt` | `str` | `None` | Text prompt to guide the model's style |

Sources: [faster_whisper/transcribe.py:747-791](), [README.md:125-148]()

---

## Batched Transcription with BatchedInferencePipeline

The `BatchedInferencePipeline` class provides optimized parallel processing for improved throughput on GPU systems.

### When to Use Batched Transcription

```mermaid
flowchart TD
    START["Choose Transcription Mode"]
    
    USE_CASE{"Primary Use Case?"}
    
    REALTIME["Real-time or<br/>streaming transcription"]
    OFFLINE["Offline batch<br/>processing"]
    
    HARDWARE{"Available Hardware?"}
    
    CPU["CPU only"]
    GPU["GPU available"]
    
    QUALITY{"Quality Priority?"}
    
    MAX_QUALITY["Maximum quality<br/>with fallback"]
    SPEED["Maximum speed"]
    
    STANDARD["Use WhisperModel<br/>Standard mode"]
    BATCHED["Use BatchedInferencePipeline<br/>Batched mode"]
    
    START --> USE_CASE
    
    USE_CASE -->|"Real-time"| REALTIME
    USE_CASE -->|"Offline"| OFFLINE
    
    REALTIME --> STANDARD
    
    OFFLINE --> HARDWARE
    
    HARDWARE -->|"CPU"| QUALITY
    HARDWARE -->|"GPU"| BATCHED
    
    QUALITY -->|"Max quality"| STANDARD
    QUALITY -->|"Speed"| BATCHED
```

Sources: [README.md:157-169](), [faster_whisper/transcribe.py:111-118]()

### Batched Transcription Example

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

# Initialize base model
model = WhisperModel("turbo", device="cuda", compute_type="float16")

# Wrap with batched pipeline
batched_model = BatchedInferencePipeline(model=model)

# Transcribe with batching (3-5x faster than standard mode)
segments, info = batched_model.transcribe(
    "audio.mp3", 
    batch_size=16  # Process 16 chunks in parallel
)

for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
```

**Performance Impact:**
- Standard mode (batch_size=1): ~63 seconds for 13-minute audio
- Batched mode (batch_size=8): ~17 seconds (4x speedup)
- Batched mode (batch_size=16): ~12 seconds (5x speedup)

Sources: [README.md:157-169](), [faster_whisper/transcribe.py:254-299](), [README.md:20-30]()

### Key Differences: Standard vs Batched

| Feature | WhisperModel (Standard) | BatchedInferencePipeline (Batched) |
|---------|------------------------|-----------------------------------|
| Processing | Sequential, one segment at a time | Parallel, multiple segments simultaneously |
| Temperature fallback | Yes (tries multiple temperatures) | No (uses first temperature only) |
| VAD filter default | `False` | `True` (enabled by default) |
| `condition_on_previous_text` | Supported | Not supported (always False) |
| Speed on GPU | Baseline | 3-5x faster |
| Memory usage | Lower | Higher (proportional to batch_size) |
| Use case | Real-time, maximum quality | Offline, maximum throughput |

Sources: [faster_whisper/transcribe.py:254-299](), [faster_whisper/transcribe.py:747-1022](), [README.md:157-169]()

---

## Working with Transcription Results

The `transcribe()` method returns a tuple containing a segment generator and metadata object.

**Result Object Structure**

```mermaid
classDiagram
    class TranscribeReturn {
        <<tuple>>
        +Iterable~Segment~ segments
        +TranscriptionInfo info
    }
    
    class Segment {
        +int id
        +int seek
        +float start
        +float end
        +str text
        +List~int~ tokens
        +float avg_logprob
        +float compression_ratio
        +float no_speech_prob
        +List~Word~ words
        +float temperature
    }
    
    class Word {
        +float start
        +float end
        +str word
        +float probability
    }
    
    class TranscriptionInfo {
        +str language
        +float language_probability
        +float duration
        +float duration_after_vad
        +List~Tuple~ all_language_probs
        +TranscriptionOptions transcription_options
        +VadOptions vad_options
    }
    
    class TranscriptionOptions {
        +int beam_size
        +float patience
        +float temperature
        +bool word_timestamps
        +bool vad_filter
        +str initial_prompt
        ...
    }
    
    TranscribeReturn --> Segment
    TranscribeReturn --> TranscriptionInfo
    Segment --> Word
    TranscriptionInfo --> TranscriptionOptions
```

Sources: [faster_whisper/transcribe.py:31-68](), [faster_whisper/transcribe.py:70-109]()

### Iterating Segments

**Important:** `segments` is a generator that only executes transcription when iterated:

```python
# Transcription hasn't started yet
segments, info = model.transcribe("audio.mp3")

# Option 1: Iterate with for loop (transcription runs)
for segment in segments:
    process(segment)

# Option 2: Convert to list (transcription runs)
segments, info = model.transcribe("audio.mp3")
segments = list(segments)  # Transcription executes here
```

Sources: [README.md:150-155](), [tests/test_transcribe.py:14-29]()

### Accessing Segment Data

Each `Segment` dataclass provides the following fields:

```python
segment.id                  # Sequential segment number
segment.start               # Start timestamp (seconds)
segment.end                 # End timestamp (seconds)
segment.text                # Transcribed text
segment.tokens              # Token IDs
segment.avg_logprob         # Average log probability
segment.compression_ratio   # Text compression ratio
segment.no_speech_prob      # Probability of no speech
segment.words               # List[Word] if word_timestamps=True
segment.temperature         # Temperature used for generation
```

Sources: [faster_whisper/transcribe.py:47-68]()

### Accessing Word-Level Timestamps

When `word_timestamps=True`, each segment contains a `words` list:

```python
segments, _ = model.transcribe("audio.mp3", word_timestamps=True)

for segment in segments:
    print(f"Segment: {segment.text}")
    for word in segment.words:
        print(f"  [{word.start:.2f}s -> {word.end:.2f}s] {word.word} (prob={word.probability:.2f})")
```

Sources: [README.md:191-199](), [tests/test_transcribe.py:14-43]()

### Accessing Transcription Metadata

The `TranscriptionInfo` object provides metadata about the entire transcription:

```python
segments, info = model.transcribe("audio.mp3")

print(f"Detected language: {info.language}")
print(f"Language probability: {info.language_probability}")
print(f"Audio duration: {info.duration}s")
print(f"Duration after VAD: {info.duration_after_vad}s")

# Access all detected languages with probabilities
if info.all_language_probs:
    for lang_code, prob in info.all_language_probs[:5]:
        print(f"  {lang_code}: {prob:.3f}")

# Access transcription parameters used
print(f"Beam size: {info.transcription_options.beam_size}")
print(f"VAD enabled: {info.vad_options is not None}")
```

Sources: [faster_whisper/transcribe.py:100-109](), [tests/test_transcribe.py:14-27]()

---

## Audio Input Formats

The `audio` parameter accepts three input types:

**Audio Input Type Mapping**

```mermaid
flowchart LR
    subgraph "Input Types"
        FILE_PATH["File Path<br/>str"]
        FILE_OBJ["File Object<br/>BinaryIO"]
        ARRAY["NumPy Array<br/>np.ndarray"]
    end
    
    subgraph "Processing"
        DECODE["decode_audio()<br/>audio.py"]
        DIRECT["Direct to<br/>FeatureExtractor"]
    end
    
    subgraph "Feature Extraction"
        FEAT["FeatureExtractor<br/>Mel spectrogram"]
    end
    
    FILE_PATH --> DECODE
    FILE_OBJ --> DECODE
    ARRAY --> DIRECT
    
    DECODE --> FEAT
    DIRECT --> FEAT
    
    DECODE -.- NOTE1["Resamples to 16kHz<br/>Converts to float32<br/>Normalizes to [-1, 1]"]
```

Sources: [faster_whisper/transcribe.py:875-876](), [faster_whisper/audio.py:11-106]()

### Using File Paths

```python
# Supports mp3, wav, flac, m4a, ogg, and all FFmpeg-supported formats
segments, info = model.transcribe("audio.mp3")
segments, info = model.transcribe("/path/to/audio.wav")
```

### Using File Objects

```python
with open("audio.mp3", "rb") as audio_file:
    segments, info = model.transcribe(audio_file)
```

### Using NumPy Arrays

```python
import numpy as np
from faster_whisper import decode_audio

# Pre-decode audio (useful for custom preprocessing)
audio_array = decode_audio("audio.mp3")  # Returns np.ndarray at 16kHz

# Transcribe the array
segments, info = model.transcribe(audio_array)
```

**Array Requirements:**
- Shape: `(num_samples,)` for mono audio
- dtype: `float32`
- Sample rate: 16000 Hz (16 kHz)
- Value range: [-1.0, 1.0]

Sources: [faster_whisper/audio.py:11-106](), [faster_whisper/transcribe.py:875-876](), [tests/test_transcribe.py:91-98]()

---

## Language Detection and Selection

The model supports automatic language detection or manual language specification.

### Automatic Language Detection

When `language=None` (default), the model automatically detects the language:

```python
segments, info = model.transcribe("audio.mp3")

print(f"Detected language: {info.language}")
print(f"Confidence: {info.language_probability}")

# View all detected languages
for lang, prob in info.all_language_probs[:10]:
    print(f"  {lang}: {prob:.3f}")
```

Sources: [faster_whisper/transcribe.py:921-952](), [tests/test_transcribe.py:14-27]()

### Manual Language Specification

Specify the language to skip detection and improve speed:

```python
# Transcribe English audio
segments, info = model.transcribe("audio.mp3", language="en")

# Transcribe French audio
segments, info = model.transcribe("audio.mp3", language="fr")

# Transcribe Spanish audio
segments, info = model.transcribe("audio.mp3", language="es")
```

**Supported Languages:** All 99 languages supported by Whisper (for multilingual models). Use two-letter ISO 639-1 codes or three-letter codes from the Whisper language list.

To get the list of supported languages:

```python
print(model.supported_languages)
# ['en', 'zh', 'de', 'es', 'ru', 'ko', 'fr', ...]
```

Sources: [faster_whisper/transcribe.py:724-727](), [faster_whisper/tokenizer.py:11-111]()

### Multilingual Transcription

For audio with multiple languages, enable per-segment language detection:

```python
# Detect language for each segment independently
segments, info = model.transcribe(
    "multilingual_audio.mp3",
    multilingual=True,
    without_timestamps=True,
    condition_on_previous_text=False
)

for segment in segments:
    print(f"[{segment.start:.2f}s] {segment.text}")
```

**Note:** In `BatchedInferencePipeline`, `multilingual=True` detects language per chunk before generation.

Sources: [faster_whisper/transcribe.py:1192-1198](), [tests/test_transcribe.py:160-215]()

---

## Task Selection: Transcription vs Translation

The `task` parameter controls whether to transcribe or translate:

```python
# Transcription: Keep original language
segments, info = model.transcribe("french_audio.mp3", task="transcribe")
# Output: French text

# Translation: Translate to English
segments, info = model.transcribe("french_audio.mp3", task="translate")
# Output: English text
```

**Note:** Translation is always to English. The model translates any source language to English, not between arbitrary language pairs.

Sources: [faster_whisper/transcribe.py:751](), [faster_whisper/tokenizer.py:141-152]()

---

## Next Steps

For detailed examples of specific features:
- **Basic examples with minimal code:** See [Basic Transcription](#8.1)
- **Word timestamps, VAD, hotwords, and advanced options:** See [Advanced Features](#8.2)
- **Performance tuning and optimization strategies:** See [Performance Optimization](#8.3)
- **Docker container deployment:** See [Docker Deployment](#8.4)

For complete parameter documentation and return types:
- **WhisperModel API details:** See [WhisperModel API](#9.1)
- **BatchedInferencePipeline API details:** See [BatchedInferencePipeline API](#9.2)

Sources: [README.md:125-233](), [faster_whisper/transcribe.py:620-1022]()

---

