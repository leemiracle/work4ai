<!-- source: DeepWiki mcp.deepwiki.com · repo SYSTRAN/faster-whisper · page 4 Core Transcription System · fetched 2026-11-19 -->

# Core Transcription System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This document provides an overview of the core transcription system in faster-whisper, focusing on the two main transcription interfaces: `WhisperModel` and `BatchedInferencePipeline`. These classes orchestrate the entire speech-to-text pipeline from audio input to transcribed segments with timestamps.

For detailed API documentation of each class, see [WhisperModel](#4.1) and [BatchedInferencePipeline](#4.2). For comprehensive coverage of transcription parameters, see [Transcription Options and Configuration](#4.3). For information about output data structures, see [Output Formats](#4.4).

## Overview

The faster-whisper transcription system provides two primary interfaces, both located in `faster_whisper/transcribe.py`:

| Class | Primary Use Case | Processing Mode | Key Features |
|-------|-----------------|-----------------|--------------|
| `WhisperModel` | Single-file, quality-critical transcription | Sequential with fallback | Temperature fallback, conditioning on previous text, robust error handling |
| `BatchedInferencePipeline` | Bulk processing, throughput optimization | Parallel batch processing | 3-5x faster, VAD-enabled by default, simplified parameters |

Both classes produce the same output format: an iterable of `Segment` objects and a `TranscriptionInfo` metadata object. They share the same underlying CTranslate2 inference engine and audio preprocessing pipeline.

**Sources:** [faster_whisper/transcribe.py:111-618](), [faster_whisper/transcribe.py:620-1842]()

## Core Data Structures

### Input/Output Types

```mermaid
graph LR
    subgraph "Input Types"
        A1["audio: Union[str, BinaryIO, np.ndarray]"]
    end
    
    subgraph "Core Classes"
        B1["WhisperModel"]
        B2["BatchedInferencePipeline"]
    end
    
    subgraph "Output Types"
        C1["Iterable[Segment]"]
        C2["TranscriptionInfo"]
    end
    
    subgraph "Segment Components"
        D1["Segment.text: str"]
        D2["Segment.start: float"]
        D3["Segment.end: float"]
        D4["Segment.words: List[Word]"]
        D5["Segment.tokens: List[int]"]
    end
    
    A1 --> B1
    A1 --> B2
    B1 --> C1
    B1 --> C2
    B2 --> C1
    B2 --> C2
    C1 --> D1
    C1 --> D2
    C1 --> D3
    C1 --> D4
    C1 --> D5
```

**Diagram: Input and Output Data Flow**

The transcription process accepts audio in three formats: file path (string), file-like object (BinaryIO), or preprocessed audio array (numpy ndarray). Both classes return a generator of `Segment` objects and a `TranscriptionInfo` metadata object.

**Sources:** [faster_whisper/transcribe.py:31-109](), [faster_whisper/transcribe.py:747-791](), [faster_whisper/transcribe.py:254-299]()

### Data Structures

The system defines four primary data structures using Python dataclasses:

```mermaid
classDiagram
    class Word {
        +float start
        +float end
        +str word
        +float probability
    }
    
    class Segment {
        +int id
        +int seek
        +float start
        +float end
        +str text
        +List[int] tokens
        +float avg_logprob
        +float compression_ratio
        +float no_speech_prob
        +Optional[List[Word]] words
        +Optional[float] temperature
    }
    
    class TranscriptionOptions {
        +int beam_size
        +List[float] temperatures
        +bool condition_on_previous_text
        +bool word_timestamps
        +bool multilingual
        +Optional[str] initial_prompt
        +Optional[str] hotwords
        ...25+ parameters
    }
    
    class TranscriptionInfo {
        +str language
        +float language_probability
        +float duration
        +float duration_after_vad
        +TranscriptionOptions transcription_options
        +VadOptions vad_options
        +Optional[List[Tuple]] all_language_probs
    }
    
    Segment "1" *-- "0..*" Word
    TranscriptionInfo "1" *-- "1" TranscriptionOptions
```

**Diagram: Core Data Structure Relationships**

- **`Word`**: Represents a single word with precise timing and confidence ([transcribe.py:31-45]())
- **`Segment`**: A contiguous segment of transcribed speech with metadata ([transcribe.py:47-68]())
- **`TranscriptionOptions`**: Configuration object containing all transcription parameters ([transcribe.py:70-98]())
- **`TranscriptionInfo`**: Metadata about the transcription run, including detected language and durations ([transcribe.py:100-109]())

**Sources:** [faster_whisper/transcribe.py:31-109]()

## WhisperModel Architecture

`WhisperModel` is the standard transcription interface that processes audio sequentially with robust quality controls.

### Class Structure

```mermaid
graph TB
    subgraph "WhisperModel Components"
        A["WhisperModel"]
        B["self.model: ctranslate2.models.Whisper"]
        C["self.hf_tokenizer: tokenizers.Tokenizer"]
        D["self.feature_extractor: FeatureExtractor"]
    end
    
    subgraph "Key Methods"
        E["transcribe()"]
        F["generate_segments()"]
        G["generate_with_fallback()"]
        H["encode()"]
        I["detect_language()"]
        J["add_word_timestamps()"]
        K["find_alignment()"]
    end
    
    subgraph "External Dependencies"
        L["CTranslate2 Engine"]
        M["Tokenizer JSON"]
        N["Preprocessor Config"]
    end
    
    L --> B
    M --> C
    N --> D
    
    A --> B
    A --> C
    A --> D
    
    E --> F
    F --> G
    F --> H
    F --> J
    J --> K
```

**Diagram: WhisperModel Component Architecture**

The `WhisperModel` class wraps three core components:
- **CTranslate2 Whisper Model**: Optimized inference engine loaded at initialization ([transcribe.py:689-698]())
- **Tokenizer**: Handles text encoding/decoding with language-specific vocabularies ([transcribe.py:700-708]())
- **FeatureExtractor**: Converts audio to Mel spectrograms ([transcribe.py:709-723]())

**Sources:** [faster_whisper/transcribe.py:620-745]()

### Transcription Workflow

```mermaid
sequenceDiagram
    participant User
    participant transcribe as "transcribe()"
    participant decode as "decode_audio()"
    participant vad as "get_speech_timestamps()"
    participant generate as "generate_segments()"
    participant fallback as "generate_with_fallback()"
    participant align as "add_word_timestamps()"
    
    User->>transcribe: audio, options
    transcribe->>decode: Decode audio to numpy array
    decode-->>transcribe: float32 array @ 16kHz
    
    alt VAD Enabled
        transcribe->>vad: Filter silence
        vad-->>transcribe: Speech chunks
    end
    
    transcribe->>generate: features, tokenizer, options
    
    loop For each 30s segment
        generate->>fallback: Try temperatures [0.0, 0.2, 0.4, ...]
        fallback-->>generate: Best result
        
        opt Word Timestamps
            generate->>align: Cross-attention alignment
            align-->>generate: Word timings
        end
        
        generate-->>User: Yield Segment
    end
    
    transcribe-->>User: TranscriptionInfo
```

**Diagram: WhisperModel Sequential Processing Flow**

Key stages in the standard transcription workflow:

1. **Audio Decoding**: Convert input to 16kHz mono float32 array ([transcribe.py:875-876]())
2. **VAD Filtering** (optional): Remove silence using Silero VAD ([transcribe.py:885-898]())
3. **Feature Extraction**: Generate Mel spectrograms ([transcribe.py:916]())
4. **Language Detection**: Auto-detect if not specified ([transcribe.py:922-952]())
5. **Segment Generation**: Process in 30-second windows with temperature fallback ([transcribe.py:1103-1389]())
6. **Word Alignment** (optional): Extract word-level timestamps ([transcribe.py:1278-1287]())

**Sources:** [faster_whisper/transcribe.py:747-1022](), [faster_whisper/transcribe.py:1103-1389]()

### Temperature Fallback Mechanism

A distinctive feature of `WhisperModel` is its temperature fallback strategy for quality assurance:

```mermaid
graph TD
    A["Start Generation"] --> B["Try temperature = 0.0<br/>(greedy decoding)"]
    B --> C{"Quality Checks Pass?"}
    
    C -->|"compression_ratio <= 2.4<br/>AND avg_logprob >= -1.0"| D["Return Result"]
    C -->|"Failed"| E["Try temperature = 0.2"]
    
    E --> F{"Quality Checks Pass?"}
    F -->|"Pass"| D
    F -->|"Failed"| G["Try temperature = 0.4"]
    
    G --> H{"Quality Checks Pass?"}
    H -->|"Pass"| D
    H -->|"Failed"| I["Continue with 0.6, 0.8, 1.0"]
    
    I --> J["Select best result<br/>by avg_logprob"]
    J --> D
```

**Diagram: Temperature Fallback Strategy in generate_with_fallback()**

The fallback mechanism ensures robustness against common failure modes:
- **High compression ratio** (>2.4): Indicates repetitive output ([transcribe.py:1482-1492]())
- **Low average log probability** (<-1.0): Indicates low confidence ([transcribe.py:1495-1505]())
- **High no_speech probability** (>0.6): Indicates silence ([transcribe.py:1508-1513]())

When quality thresholds fail, the system increments temperature to increase sampling diversity. If all temperatures fail, it selects the result with the highest average log probability ([transcribe.py:1518-1528]()).

**Sources:** [faster_whisper/transcribe.py:1402-1530]()

## BatchedInferencePipeline Architecture

`BatchedInferencePipeline` is designed for high-throughput transcription by processing multiple audio chunks in parallel.

### Class Structure and Relationship

```mermaid
graph TB
    subgraph "BatchedInferencePipeline"
        A["BatchedInferencePipeline"]
        B["self.model: WhisperModel"]
        C["self.last_speech_timestamp: float"]
    end
    
    subgraph "Delegation to WhisperModel"
        D["model.encode()"]
        E["model.model.generate()"]
        F["model.add_word_timestamps()"]
        G["model._split_segments_by_timestamps()"]
    end
    
    subgraph "Pipeline-Specific Methods"
        H["transcribe()"]
        I["forward()"]
        J["generate_segment_batched()"]
        K["_batched_segments_generator()"]
    end
    
    A --> B
    B --> D
    B --> E
    B --> F
    B --> G
    
    A --> H
    H --> K
    K --> I
    I --> J
    J --> E
```

**Diagram: BatchedInferencePipeline Delegation Pattern**

Unlike `WhisperModel`, `BatchedInferencePipeline` does not duplicate the full model infrastructure. Instead, it wraps a `WhisperModel` instance and delegates to its methods for encoding, generation, and alignment. The pipeline adds batch-specific logic for chunk management and parallel processing.

**Sources:** [faster_whisper/transcribe.py:111-118](), [faster_whisper/transcribe.py:254-618]()

### Batched Transcription Workflow

```mermaid
sequenceDiagram
    participant User
    participant transcribe as "transcribe()"
    participant vad as "get_speech_timestamps()"
    participant collect as "collect_chunks()"
    participant batched as "_batched_segments_generator()"
    participant forward as "forward()"
    participant generate as "generate_segment_batched()"
    
    User->>transcribe: audio, batch_size=8
    transcribe->>vad: VAD filter (enabled by default)
    vad-->>transcribe: speech_timestamps
    transcribe->>collect: Split into <=30s chunks
    collect-->>transcribe: audio_chunks, metadata
    
    transcribe->>batched: features[N], batch_size=8
    
    loop For each batch of 8 chunks
        batched->>forward: features[i:i+8]
        forward->>generate: Parallel generation
        generate-->>forward: outputs[8]
        forward->>forward: Split by timestamps
        
        opt Word Timestamps
            forward->>forward: Batch alignment
        end
        
        forward-->>batched: segmented_outputs[8]
        batched-->>User: Yield Segments
    end
    
    transcribe-->>User: TranscriptionInfo
```

**Diagram: BatchedInferencePipeline Parallel Processing Flow**

Key differences from `WhisperModel`:

1. **Mandatory VAD**: VAD is enabled by default and highly recommended ([transcribe.py:289](), [transcribe.py:397-411]())
2. **Chunk Collection**: Audio is split into manageable chunks before processing ([transcribe.py:422-451]())
3. **Batch Processing**: Multiple chunks are processed in parallel ([transcribe.py:585-591]())
4. **Single Temperature**: Only uses the first temperature value, no fallback ([transcribe.py:529-532](), [transcribe.py:233]())
5. **Simplified Conditioning**: Does not support `condition_on_previous_text` ([transcribe.py:547]())

**Sources:** [faster_whisper/transcribe.py:254-578](), [faster_whisper/transcribe.py:580-617]()

### Batch Generation Process

```mermaid
graph LR
    subgraph "Input Preparation"
        A["features[batch_size, n_mels, n_frames]"]
        B["Build prompts per chunk"]
    end
    
    subgraph "Language Detection (if multilingual)"
        C["model.model.detect_language()"]
        D["Update language tokens in prompts"]
    end
    
    subgraph "Parallel Generation"
        E["model.model.generate()<br/>encoder_output, prompts"]
        F["Returns results[batch_size]"]
    end
    
    subgraph "Output Processing"
        G["Extract tokens, logprobs, no_speech_prob"]
        H["Return outputs[batch_size]"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

**Diagram: generate_segment_batched() Batch Processing**

The `generate_segment_batched()` method orchestrates parallel generation:

1. **Prompt Construction**: Build initial prompts with task/language tokens ([transcribe.py:182-191]())
2. **Language Detection**: If multilingual, detect language per chunk ([transcribe.py:212-220]())
3. **Parallel Generation**: Single CTranslate2 call processes entire batch ([transcribe.py:222-236]())
4. **Result Aggregation**: Collect tokens and scores for each chunk ([transcribe.py:238-252]())

This approach reduces the overhead of sequential generation and maximizes GPU utilization.

**Sources:** [faster_whisper/transcribe.py:174-252]()

## Comparison: WhisperModel vs BatchedInferencePipeline

### Feature Comparison Matrix

| Feature | WhisperModel | BatchedInferencePipeline |
|---------|-------------|--------------------------|
| **Processing Mode** | Sequential (one segment at a time) | Parallel (batch_size segments) |
| **Speed** | Baseline | 3-5x faster on GPU |
| **Temperature Fallback** | ✅ Yes (0.0 → 0.2 → 0.4 → ...) | ❌ No (uses first temperature only) |
| **Condition on Previous Text** | ✅ Supported | ❌ Not supported (set to False) |
| **VAD Filter** | Optional (default: False) | Default: True, highly recommended |
| **Quality Thresholds** | ✅ Enforced (compression ratio, log prob) | ❌ Not enforced |
| **Memory Usage** | Lower (processes one segment) | Higher (holds batch_size segments) |
| **Best Use Case** | Quality-critical, real-time, single files | Bulk processing, offline workflows |
| **Prompt Reset** | ✅ Configurable via temperature threshold | ❌ Fixed at 0.5 |

**Sources:** [faster_whisper/transcribe.py:747-1022](), [faster_whisper/transcribe.py:254-578]()

### Performance Characteristics

```mermaid
graph LR
    subgraph "WhisperModel"
        A1["Segment 1"] --> A2["Segment 2"]
        A2 --> A3["Segment 3"]
        A3 --> A4["Segment 4"]
        A4 --> A5["Total: 4 × T"]
    end
    
    subgraph "BatchedInferencePipeline (batch_size=4)"
        B1["Segments 1-4<br/>(parallel)"] --> B2["Total: ~T"]
    end
```

**Diagram: Processing Time Comparison**

For a long audio file with 4 segments:
- **WhisperModel**: Processes sequentially, total time = 4T
- **BatchedInferencePipeline**: Processes in parallel, total time ≈ T (assuming perfect parallelization)

Real-world benchmarks show:
- **13-minute audio, large-v2 model**:
  - WhisperModel: ~63 seconds
  - BatchedInferencePipeline (batch_size=8): ~17 seconds (3.7x speedup)
  - BatchedInferencePipeline (batch_size=16): ~12 seconds (5.3x speedup)

**Sources:** Test results from [tests/test_transcribe.py:62-88](), benchmarking documentation

### When to Use Each Interface

**Use WhisperModel when:**
- Transcribing a single audio file
- Quality and accuracy are paramount
- You need conditioning on previous text for context continuity
- Processing real-time or streaming audio
- You want automatic quality recovery via temperature fallback
- Memory is constrained

**Use BatchedInferencePipeline when:**
- Processing multiple files or long audio (>5 minutes)
- Throughput is more important than maximum quality
- You have GPU resources available
- Processing offline/batch workloads
- You can enable VAD filtering (removes silence)
- You want 3-5x faster transcription

**Sources:** [faster_whisper/transcribe.py:747-791](), [faster_whisper/transcribe.py:300-375]()

## Code Organization and Entry Points

### Primary Classes and Key Methods

```mermaid
graph TB
    subgraph "faster_whisper/transcribe.py"
        A["WhisperModel<br/>(lines 620-1842)"]
        B["BatchedInferencePipeline<br/>(lines 111-618)"]
    end
    
    subgraph "WhisperModel Methods"
        C["__init__()<br/>621-723"]
        D["transcribe()<br/>747-1022"]
        E["generate_segments()<br/>1103-1389"]
        F["generate_with_fallback()<br/>1402-1530"]
        G["detect_language()<br/>1768-1841"]
    end
    
    subgraph "BatchedInferencePipeline Methods"
        H["__init__()<br/>112-117"]
        I["transcribe()<br/>254-578"]
        J["forward()<br/>119-172"]
        K["generate_segment_batched()<br/>174-252"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    
    B --> H
    B --> I
    B --> J
    B --> K
```

**Diagram: Code Structure and Line Number References**

Key entry points for developers:
- **Initialization**: [faster_whisper/transcribe.py:621-723]() (WhisperModel), [faster_whisper/transcribe.py:112-117]() (BatchedInferencePipeline)
- **Main Transcription**: [faster_whisper/transcribe.py:747-1022]() (WhisperModel.transcribe), [faster_whisper/transcribe.py:254-578]() (BatchedInferencePipeline.transcribe)
- **Core Generation Logic**: [faster_whisper/transcribe.py:1103-1389]() (generate_segments), [faster_whisper/transcribe.py:174-252]() (generate_segment_batched)
- **Quality Control**: [faster_whisper/transcribe.py:1402-1530]() (generate_with_fallback)

**Sources:** [faster_whisper/transcribe.py:1-1942]()

### Common Utility Functions

Both classes use shared utility functions defined in the same module:

| Function | Purpose | Line Numbers |
|----------|---------|--------------|
| `restore_speech_timestamps()` | Maps VAD-compressed timestamps back to original audio | [1844-1871]() |
| `get_compression_ratio()` | Calculates gzip compression ratio for quality checks | [1879-1881]() |
| `get_suppressed_tokens()` | Builds list of tokens to suppress during generation | [1884-1907]() |
| `merge_punctuations()` | Merges punctuation with adjacent words in alignment | [1910-1941]() |
| `get_ctranslate2_storage()` | Converts numpy arrays to CTranslate2 storage format | [1873-1876]() |

**Sources:** [faster_whisper/transcribe.py:1844-1941]()

## Integration with Other Components

The core transcription system integrates with several subsystems:

```mermaid
graph TB
    subgraph "Core Transcription"
        A["WhisperModel / BatchedInferencePipeline"]
    end
    
    subgraph "Audio Processing"
        B["decode_audio()<br/>audio.py"]
        C["FeatureExtractor<br/>feature_extractor.py"]
    end
    
    subgraph "Voice Activity Detection"
        D["get_speech_timestamps()<br/>vad.py"]
        E["collect_chunks()<br/>vad.py"]
    end
    
    subgraph "Text Processing"
        F["Tokenizer<br/>tokenizer.py"]
    end
    
    subgraph "Model Management"
        G["download_model()<br/>utils.py"]
    end
    
    subgraph "Inference Engine"
        H["ctranslate2.models.Whisper"]
    end
    
    G --> A
    B --> A
    C --> A
    D --> A
    E --> A
    F --> A
    A --> H
```

**Diagram: Integration Points with Other Subsystems**

- **Audio Processing** ([#5](#5)): Handles decoding and feature extraction
- **VAD** ([#5.2](#5.2)): Provides speech detection and chunking
- **Tokenizer** ([#6.1](#6.1)): Handles text encoding/decoding
- **Model Management** ([#7](#7)): Downloads and caches models
- **CTranslate2**: External inference engine providing optimized kernels

**Sources:** [faster_whisper/transcribe.py:19-28]()

## Next Steps

For detailed information on specific aspects of the transcription system:

- **WhisperModel API Reference**: See [WhisperModel](#4.1) for complete method signatures, parameters, and examples
- **BatchedInferencePipeline API Reference**: See [BatchedInferencePipeline](#4.2) for batch processing details
- **Configuration Options**: See [Transcription Options and Configuration](#4.3) for all available parameters
- **Output Data Structures**: See [Output Formats](#4.4) for Segment, Word, and TranscriptionInfo specifications
- **Audio Processing Pipeline**: See [Audio Processing Pipeline](#5) for preprocessing details
- **Usage Examples**: See [Usage Guide](#8) for practical examples and best practices

**Sources:** Table of Contents structure

---

