<!-- source: DeepWiki mcp.deepwiki.com · repo SYSTRAN/faster-whisper · page 3 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the high-level architecture of faster-whisper, explaining how the major components interact to transform audio input into transcribed text output. It covers the system's layered structure, core transcription engines, processing pipelines, and external dependencies.

For detailed information on specific components:
- Core transcription classes: see [Core Transcription System](#4)
- Audio processing details: see [Audio Processing Pipeline](#5)
- Text processing mechanisms: see [Text Processing](#6)
- Model management: see [Model Management](#7)

---

## System Architecture

faster-whisper implements a modular, layered architecture that separates concerns across audio processing, feature extraction, inference, and text decoding. The system is designed around two primary transcription interfaces (`WhisperModel` and `BatchedInferencePipeline`) that orchestrate the entire pipeline.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Public API Layer"
        INIT["__init__.py<br/>Public Exports"]
    end
    
    subgraph "Core Transcription Layer"
        WM["WhisperModel<br/>(transcribe.py:620)"]
        BIP["BatchedInferencePipeline<br/>(transcribe.py:111)"]
    end
    
    subgraph "Audio Processing Layer"
        AUDIO["decode_audio()<br/>(audio.py)"]
        VAD["get_speech_timestamps()<br/>(vad.py)"]
        COLLECT["collect_chunks()<br/>(vad.py)"]
    end
    
    subgraph "Feature Extraction Layer"
        FE["FeatureExtractor<br/>(feature_extractor.py)"]
        PAD["pad_or_trim()<br/>(audio.py)"]
    end
    
    subgraph "Text Processing Layer"
        TOK["Tokenizer<br/>(tokenizer.py)"]
        DECODE["decode()<br/>(tokenizer.py)"]
    end
    
    subgraph "Model Management Layer"
        DL["download_model()<br/>(utils.py)"]
        AVAIL["available_models()<br/>(utils.py)"]
    end
    
    subgraph "Inference Engine"
        CT2["ctranslate2.models.Whisper<br/>(External)"]
        CT2_GEN["model.generate()"]
        CT2_ENC["model.encode()"]
    end
    
    subgraph "Data Structures"
        SEG["Segment<br/>(transcribe.py:48)"]
        WORD["Word<br/>(transcribe.py:32)"]
        INFO["TranscriptionInfo<br/>(transcribe.py:101)"]
        OPTS["TranscriptionOptions<br/>(transcribe.py:71)"]
    end
    
    INIT --> WM
    INIT --> BIP
    
    WM --> AUDIO
    WM --> VAD
    WM --> FE
    WM --> TOK
    WM --> DL
    
    BIP --> AUDIO
    BIP --> VAD
    BIP --> FE
    BIP --> TOK
    
    AUDIO --> FE
    VAD --> COLLECT
    COLLECT --> FE
    FE --> PAD
    
    PAD --> CT2_ENC
    CT2_ENC --> CT2_GEN
    CT2_GEN --> DECODE
    DECODE --> SEG
    
    WM --> CT2
    BIP --> CT2
    CT2 --> CT2_ENC
    CT2 --> CT2_GEN
    
    TOK --> DECODE
    
    WM --> SEG
    WM --> INFO
    BIP --> SEG
    BIP --> INFO
    
    WM --> OPTS
    BIP --> OPTS
    
    SEG --> WORD
```

**Sources:** [faster_whisper/transcribe.py:1-1523](), [faster_whisper/__init__.py]()

---

## Core Components

### WhisperModel

`WhisperModel` is the primary class for standard transcription. It provides sequential processing with quality control through temperature fallback mechanisms.

**Key Responsibilities:**
- Model initialization and configuration management [faster_whisper/transcribe.py:621-723]()
- Sequential segment generation with fallback [faster_whisper/transcribe.py:1402-1509]()
- Language detection [faster_whisper/transcribe.py:1532-1560]()
- Feature encoding and decoding orchestration [faster_whisper/transcribe.py:1391-1400]()

**Initialization Flow:**

```mermaid
graph LR
    INIT["WhisperModel.__init__()"] --> DOWNLOAD["download_model()"]
    DOWNLOAD --> LOAD_CT2["ctranslate2.models.Whisper()"]
    INIT --> LOAD_TOK["Load tokenizer.json"]
    INIT --> LOAD_CONFIG["Load preprocessor_config.json"]
    LOAD_CT2 --> MODEL["self.model"]
    LOAD_TOK --> HF_TOK["self.hf_tokenizer"]
    LOAD_CONFIG --> FEAT["FeatureExtractor.__init__()"]
    FEAT --> FE["self.feature_extractor"]
    
    INIT --> COMPUTE["Compute derived properties:<br/>frames_per_second<br/>tokens_per_second<br/>time_precision"]
```

**Sources:** [faster_whisper/transcribe.py:621-723]()

### BatchedInferencePipeline

`BatchedInferencePipeline` provides optimized parallel processing for high-throughput scenarios. It processes multiple audio segments simultaneously using batched inference.

**Key Responsibilities:**
- Batched feature extraction and stacking [faster_whisper/transcribe.py:463-467]()
- Parallel language detection for multilingual mode [faster_whisper/transcribe.py:212-221]()
- Batched generation with CTranslate2 [faster_whisper/transcribe.py:174-252]()
- Segment splitting and word timestamp alignment [faster_whisper/transcribe.py:119-172]()

**Processing Differences:**

| Aspect | WhisperModel | BatchedInferencePipeline |
|--------|--------------|--------------------------|
| Processing Mode | Sequential | Parallel |
| Temperature Fallback | Yes [faster_whisper/transcribe.py:1432-1509]() | No (single temperature) [faster_whisper/transcribe.py:233]() |
| VAD Default | Optional (`vad_filter=False`) | Enabled by default (`vad_filter=True`) [faster_whisper/transcribe.py:289]() |
| Context Conditioning | Supported [faster_whisper/transcribe.py:770]() | Not supported [faster_whisper/transcribe.py:547]() |
| Batch Size | 1 | Configurable (default 8) [faster_whisper/transcribe.py:295]() |

**Sources:** [faster_whisper/transcribe.py:111-618](), [faster_whisper/transcribe.py:747-1023]()

---

## Data Flow Architecture

### Standard Processing Pipeline

```mermaid
graph TB
    INPUT["Audio Input<br/>(str | BinaryIO | np.ndarray)"]
    
    DECODE["decode_audio()<br/>Convert to float32 @ 16kHz"]
    
    VAD_CHECK{"vad_filter<br/>enabled?"}
    VAD_PROC["get_speech_timestamps()<br/>Silero VAD v6"]
    VAD_COLLECT["collect_chunks()<br/>Extract speech segments"]
    
    FEATURES["FeatureExtractor()<br/>Mel Spectrogram STFT"]
    PAD["pad_or_trim()<br/>Normalize to 3000 frames"]
    
    LANG_CHECK{"language<br/>specified?"}
    LANG_DET["detect_language()<br/>Use encoder output"]
    
    TOK_INIT["Tokenizer()<br/>Initialize with language + task"]
    
    LOOP["For each segment"]
    ENCODE["encode()<br/>Get encoder output"]
    PROMPT["get_prompt()<br/>Build token sequence"]
    GENERATE["generate_with_fallback()<br/>Try temperatures [0.0, 0.2, ...]"]
    
    QUALITY_CHECK{"Quality<br/>thresholds<br/>met?"}
    NEXT_TEMP["Try next temperature"]
    
    SPLIT["_split_segments_by_timestamps()<br/>Split by timestamp tokens"]
    
    WORD_CHECK{"word_timestamps<br/>enabled?"}
    ALIGN["add_word_timestamps()<br/>DTW alignment"]
    
    SEGMENT["Yield Segment"]
    
    MORE{"More<br/>segments?"}
    
    INPUT --> DECODE
    DECODE --> VAD_CHECK
    VAD_CHECK -->|Yes| VAD_PROC
    VAD_CHECK -->|No| FEATURES
    VAD_PROC --> VAD_COLLECT
    VAD_COLLECT --> FEATURES
    
    FEATURES --> PAD
    PAD --> LANG_CHECK
    
    LANG_CHECK -->|No| LANG_DET
    LANG_CHECK -->|Yes| TOK_INIT
    LANG_DET --> TOK_INIT
    
    TOK_INIT --> LOOP
    LOOP --> ENCODE
    ENCODE --> PROMPT
    PROMPT --> GENERATE
    
    GENERATE --> QUALITY_CHECK
    QUALITY_CHECK -->|Fail| NEXT_TEMP
    NEXT_TEMP --> GENERATE
    QUALITY_CHECK -->|Pass| SPLIT
    
    SPLIT --> WORD_CHECK
    WORD_CHECK -->|Yes| ALIGN
    WORD_CHECK -->|No| SEGMENT
    ALIGN --> SEGMENT
    
    SEGMENT --> MORE
    MORE -->|Yes| LOOP
    MORE -->|No| END["Return Iterator[Segment], TranscriptionInfo"]
```

**Sources:** [faster_whisper/transcribe.py:747-1023](), [faster_whisper/transcribe.py:1103-1389]()

### Batched Processing Pipeline

```mermaid
graph TB
    INPUT["Audio Input"]
    
    DECODE["decode_audio()"]
    
    VAD["get_speech_timestamps()<br/>(Always enabled)"]
    COLLECT["collect_chunks()<br/>max_duration=chunk_length"]
    
    EXTRACT["Extract all features<br/>List comprehension"]
    STACK["np.stack()<br/>Create batch dimension"]
    
    LANG_CHECK{"multilingual<br/>mode?"}
    DETECT["model.detect_language()<br/>Per-chunk detection"]
    BUILD_PROMPTS["Build prompts for batch"]
    
    BATCH_GEN["model.generate()<br/>Process entire batch"]
    
    SPLIT_ALL["For each result:<br/>_split_segments_by_timestamps()"]
    
    WORD_CHECK{"word_timestamps<br/>enabled?"}
    BATCH_ALIGN["add_word_timestamps()<br/>Batch alignment"]
    
    YIELD["Yield segments<br/>from all chunks"]
    
    INPUT --> DECODE
    DECODE --> VAD
    VAD --> COLLECT
    COLLECT --> EXTRACT
    EXTRACT --> STACK
    
    STACK --> LANG_CHECK
    LANG_CHECK -->|Yes| DETECT
    LANG_CHECK -->|No| BUILD_PROMPTS
    DETECT --> BUILD_PROMPTS
    
    BUILD_PROMPTS --> BATCH_GEN
    BATCH_GEN --> SPLIT_ALL
    
    SPLIT_ALL --> WORD_CHECK
    WORD_CHECK -->|Yes| BATCH_ALIGN
    WORD_CHECK -->|No| YIELD
    BATCH_ALIGN --> YIELD
    
    YIELD --> END["Return Iterator[Segment], TranscriptionInfo"]
```

**Sources:** [faster_whisper/transcribe.py:254-618]()

---

## Processing Modes Comparison

### Standard Mode Architecture

The standard mode (`WhisperModel.transcribe`) implements a robust sequential processing approach with quality assurance:

**Temperature Fallback Mechanism:**
```
temperatures = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]  # default

For each segment:
    For each temperature in temperatures:
        result = generate(temperature=t)
        
        if compression_ratio < threshold AND avg_logprob > threshold:
            accept result
            break
        else:
            try next temperature
```

This mechanism is implemented in [faster_whisper/transcribe.py:1432-1509]() and provides fallback when:
- Compression ratio exceeds threshold (default 2.4) - indicates repetition
- Average log probability below threshold (default -1.0) - indicates low confidence

**Sources:** [faster_whisper/transcribe.py:1402-1509]()

### Batched Mode Architecture

The batched mode processes multiple chunks in parallel, trading temperature fallback for throughput:

**Batch Size Configuration:**

| Configuration | Typical VRAM | Throughput Multiplier |
|---------------|--------------|----------------------|
| `batch_size=1` | 2-3 GB | 1x (baseline) |
| `batch_size=8` | 4-6 GB | ~4x faster |
| `batch_size=16` | 6-10 GB | ~6x faster |

**Key Implementation Details:**
- VAD is always enabled [faster_whisper/transcribe.py:397-411]()
- Only first temperature value is used [faster_whisper/transcribe.py:529-532]()
- Chunks are collected with `max_duration=chunk_length` [faster_whisper/transcribe.py:422-424]()
- Features are stacked into batch dimension [faster_whisper/transcribe.py:514-516]()

**Sources:** [faster_whisper/transcribe.py:254-618]()

---

## Key Data Structures

### Segment

The `Segment` dataclass represents a transcribed segment with timing information:

```python
@dataclass
class Segment:
    id: int                      # Sequential segment ID
    seek: int                    # Position in frames
    start: float                 # Start time in seconds
    end: float                   # End time in seconds
    text: str                    # Transcribed text
    tokens: List[int]            # Token IDs
    avg_logprob: float           # Average log probability
    compression_ratio: float     # Text compression ratio
    no_speech_prob: float        # No-speech probability
    words: Optional[List[Word]]  # Word-level timestamps
    temperature: Optional[float] # Generation temperature
```

**Sources:** [faster_whisper/transcribe.py:48-68]()

### TranscriptionInfo

Metadata returned alongside segments:

```python
@dataclass
class TranscriptionInfo:
    language: str                              # Detected/specified language
    language_probability: float                # Detection confidence
    duration: float                            # Total audio duration
    duration_after_vad: float                  # Duration after VAD filtering
    all_language_probs: Optional[List[Tuple]]  # All language probabilities
    transcription_options: TranscriptionOptions # Used options
    vad_options: VadOptions                    # VAD configuration
```

**Sources:** [faster_whisper/transcribe.py:101-109]()

### TranscriptionOptions

Configuration parameters consolidated into a single dataclass:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `beam_size` | 5 | Beam search width |
| `temperature` | [0.0, 0.2, ...] | Sampling temperatures |
| `compression_ratio_threshold` | 2.4 | Repetition detection |
| `log_prob_threshold` | -1.0 | Low confidence detection |
| `no_speech_threshold` | 0.6 | Silence detection |
| `condition_on_previous_text` | True | Use context from previous segments |
| `word_timestamps` | False | Extract word-level timing |

**Sources:** [faster_whisper/transcribe.py:71-98]()

---

## External Dependencies

faster-whisper relies on several external libraries that provide critical functionality:

### Inference and Compute

**CTranslate2** (`ctranslate2>=4.0,<5`)
- Core inference engine providing 4x speedup over vanilla Whisper
- Loaded as `ctranslate2.models.Whisper` [faster_whisper/transcribe.py:689-698]()
- Provides `encode()` and `generate()` methods
- Supports both CPU and GPU execution with quantization

**ONNX Runtime** (`onnxruntime>=1.14,<2`)
- Runs Silero VAD model for voice activity detection
- Used by `get_speech_timestamps()` in [faster_whisper/vad.py]()

**Sources:** [requirements.txt:1-6](), [faster_whisper/transcribe.py:689-698]()

### Audio Processing

**PyAV** (`av>=11`)
- Provides `decode_audio()` functionality [faster_whisper/audio.py]()
- Bundles FFmpeg libraries for format support
- Handles resampling to 16kHz mono
- Supports 100+ audio/video formats

**Sources:** [requirements.txt:5](), [faster_whisper/audio.py]()

### Model Management

**Hugging Face Hub** (`huggingface_hub>=0.23`)
- Downloads models via `download_model()` [faster_whisper/utils.py]()
- Manages model caching in `~/.cache/huggingface/hub`
- Supports authentication for private models

**Tokenizers** (`tokenizers>=0.13,<1`)
- Rust-backed BPE tokenizer providing 10x speedup
- Loaded from `tokenizer.json` [faster_whisper/transcribe.py:700-708]()
- Wrapped by custom `Tokenizer` class [faster_whisper/tokenizer.py]()

**Sources:** [requirements.txt:2-3](), [faster_whisper/transcribe.py:700-708]()

---

## System Initialization

### Model Loading Sequence

```mermaid
graph TB
    START["User: WhisperModel(model_size)"]
    
    CHECK{"Is path<br/>a directory?"}
    
    DOWNLOAD["download_model()<br/>From Hugging Face Hub"]
    LOCAL["Use local path"]
    
    CACHE["Model cached at:<br/>~/.cache/huggingface/hub"]
    
    LOAD_CT2["ctranslate2.models.Whisper()<br/>Load model weights"]
    
    LOAD_TOK["Load tokenizer.json<br/>or from openai/whisper-tiny"]
    
    LOAD_CONFIG["Load preprocessor_config.json"]
    
    CREATE_FE["FeatureExtractor(**config)"]
    
    COMPUTE["Compute timing constants:<br/>frames_per_second = 50<br/>tokens_per_second = 50<br/>time_precision = 0.02"]
    
    READY["WhisperModel ready"]
    
    START --> CHECK
    CHECK -->|No| DOWNLOAD
    CHECK -->|Yes| LOCAL
    DOWNLOAD --> CACHE
    CACHE --> LOAD_CT2
    LOCAL --> LOAD_CT2
    
    LOAD_CT2 --> LOAD_TOK
    LOAD_TOK --> LOAD_CONFIG
    LOAD_CONFIG --> CREATE_FE
    CREATE_FE --> COMPUTE
    COMPUTE --> READY
```

**Key Constants Computed:**
- `frames_per_second = sampling_rate / hop_length = 16000 / 160 = 100` [faster_whisper/transcribe.py:715-717]()
- `input_stride = 2` (encoder downsampling factor) [faster_whisper/transcribe.py:711]()
- `tokens_per_second = sampling_rate / (hop_length * input_stride) = 50` [faster_whisper/transcribe.py:718-720]()
- `time_precision = 0.02` (seconds per timestamp token) [faster_whisper/transcribe.py:721]()
- `max_length = 448` (maximum sequence length) [faster_whisper/transcribe.py:722]()

**Sources:** [faster_whisper/transcribe.py:621-723](), [faster_whisper/utils.py]()

---

## Audio Processing Flow

### Decoding and Resampling

Audio input is normalized through a consistent pipeline regardless of input format:

```mermaid
graph LR
    INPUT["Input:<br/>Path | BinaryIO | np.ndarray"]
    
    TYPE_CHECK{"Input<br/>type?"}
    
    PYAV["PyAV decode<br/>Various formats"]
    ARRAY["Already np.ndarray"]
    
    MONO["Convert to mono<br/>Average channels"]
    
    RESAMPLE["Resample to 16kHz<br/>using PyAV"]
    
    FLOAT32["Convert to float32<br/>Range: [-1.0, 1.0]"]
    
    OUTPUT["Output:<br/>np.ndarray shape (samples,)"]
    
    INPUT --> TYPE_CHECK
    TYPE_CHECK -->|Path/BinaryIO| PYAV
    TYPE_CHECK -->|np.ndarray| ARRAY
    
    PYAV --> MONO
    MONO --> RESAMPLE
    RESAMPLE --> FLOAT32
    ARRAY --> OUTPUT
    FLOAT32 --> OUTPUT
```

**Sources:** [faster_whisper/audio.py]()

### Feature Extraction

The `FeatureExtractor` converts audio waveforms to log-Mel spectrograms:

**Parameters (from `preprocessor_config.json`):**
- `feature_size`: 80 (number of Mel bins)
- `sampling_rate`: 16000 Hz
- `hop_length`: 160 samples (10ms per frame)
- `chunk_length`: 30 seconds (default segment length)
- `n_fft`: 400 (FFT window size)

**Process:**
1. Apply Short-Time Fourier Transform (STFT) with Hann window
2. Compute magnitude spectrum
3. Apply Mel filter bank (80 filters)
4. Convert to log scale: `log10(max(mel_spec, 1e-10))`
5. Normalize and pad to fixed shape

**Sources:** [faster_whisper/feature_extractor.py](), [faster_whisper/transcribe.py:709-710]()

---

## Summary

The faster-whisper architecture implements a clean separation of concerns:

1. **Transcription Layer** (`WhisperModel`, `BatchedInferencePipeline`) orchestrates the pipeline
2. **Audio Processing Layer** handles decoding and VAD filtering
3. **Feature Extraction Layer** converts audio to model-ready spectrograms
4. **Inference Layer** (CTranslate2) provides optimized generation
5. **Text Processing Layer** handles tokenization and decoding

The system supports two processing modes optimized for different use cases:
- **Standard mode**: Sequential processing with quality fallbacks for maximum accuracy
- **Batched mode**: Parallel processing for maximum throughput

All components communicate through well-defined interfaces using standard NumPy arrays and Python data structures, making the system modular and maintainable.

---

