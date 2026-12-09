<!-- source: DeepWiki mcp.deepwiki.com · repo jianfch/stable-ts · page 3 Transcription and Alignment · fetched 2026-12-09 -->

# Transcription and Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/alignment.py](stable_whisper/alignment.py)

</details>



## Purpose and Scope

This document covers the core transcription and alignment operations in stable-ts, which form the foundation for generating accurate word-level timestamps from audio. These operations include standard transcription, text-to-audio alignment, timestamp refinement, and word localization.

For detailed information about specific subsystems:
- Alignment system internals and the `Aligner` class: see [Alignment System](#3.1)
- Timestamp refinement process and the `Refiner` class: see [Timestamp Refinement](#3.2)
- Silence detection and timestamp adjustment: see [Stabilization and Silence Detection](#3.3)

For information about model loading and backend integration, see [Model Integrations](#4). For audio preprocessing, see [Audio Processing Pipeline](#5).

## Core Operations Overview

Stable-ts provides four primary operations for working with audio and transcriptions:

| Operation | Primary Function | Purpose | Output |
|-----------|-----------------|---------|--------|
| **Transcription** | `transcribe()`, `transcribe_minimal()` | Convert audio to text with word-level timestamps | `WhisperResult` with segments and words |
| **Alignment** | `align()`, `align_words()` | Synchronize existing text with audio at word-level | `WhisperResult` with aligned timestamps |
| **Refinement** | `refine()` | Iteratively improve existing timestamps through audio muting | Updated `WhisperResult` with refined timestamps |
| **Location** | `locate()` | Find specific words/phrases in audio without full transcription | List of `Segment` objects or timestamp approximations |

Sources: [README.md:85-1116](), [stable_whisper/alignment.py:27-1116]()

## Operation Relationship Diagram

```mermaid
graph TB
    subgraph "Input Sources"
        AUDIO["Audio File/Array/Tensor"]
        TEXT["Plain Text or WhisperResult"]
    end
    
    subgraph "Primary Operations"
        TRANSCRIBE["transcribe()<br/>transcribe_minimal()"]
        ALIGN["align()"]
        ALIGN_WORDS["align_words()"]
        REFINE["refine()"]
        LOCATE["locate()"]
    end
    
    subgraph "Core Processing Classes"
        ALIGNER["Aligner<br/>(non_whisper/alignment.py)"]
        REFINER["Refiner<br/>(non_whisper/refinement.py)"]
    end
    
    subgraph "Output"
        RESULT["WhisperResult<br/>(segments + words + timestamps)"]
        MATCHES["List[Segment]<br/>(located matches)"]
    end
    
    AUDIO --> TRANSCRIBE
    AUDIO --> LOCATE
    
    AUDIO --> ALIGN
    TEXT --> ALIGN
    
    AUDIO --> ALIGN_WORDS
    RESULT --> ALIGN_WORDS
    
    AUDIO --> REFINE
    RESULT --> REFINE
    
    TRANSCRIBE --> RESULT
    
    ALIGN --> ALIGNER
    ALIGN_WORDS --> ALIGNER
    ALIGNER --> RESULT
    
    REFINE --> REFINER
    REFINER --> RESULT
    
    LOCATE --> MATCHES
    
    RESULT -.can be input to.-> ALIGN
    RESULT -.can be input to.-> REFINE
```

Sources: [stable_whisper/alignment.py:27-1116](), [stable_whisper/non_whisper/alignment.py](), [stable_whisper/non_whisper/refinement.py]()

## Transcription Operations

### Standard Transcription

The `transcribe()` function is the primary method for converting audio to text with word-level timestamps. It provides enhanced decoding logic compared to vanilla Whisper while supporting preprocessing, silence detection, and automatic regrouping.

**Function Signature:**
```python
def transcribe(
    model: "Whisper",
    audio: Union[str, np.ndarray, torch.Tensor, bytes, AudioLoader],
    verbose: bool = False,
    temperature: Union[float, tuple] = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0),
    word_timestamps: bool = True,
    regroup: Union[bool, str] = True,
    suppress_silence: bool = True,
    # ... many more parameters
) -> WhisperResult
```

**Key Features:**
- Automatic word-level timestamp extraction via cross-attention and DTW
- Temperature-based fallback for challenging segments
- Optional silence-based timestamp adjustment
- Configurable segment regrouping algorithms
- Support for audio preprocessing (denoising, VAD, frequency filtering)

Sources: [README.md:140-297](), [stable_whisper/alignment.py:1-24]()

### Minimal Transcription

The `transcribe_minimal()` function uses the original Whisper transcription implementation while still allowing stable-ts preprocessing and postprocessing features.

**Use Case:** When you want preprocessing (denoising, VAD) and postprocessing (regrouping, silence suppression) but prefer the original Whisper decoding behavior.

Sources: [README.md:299-377]()

## Alignment Operations

### Full Text Alignment

The `align()` function synchronizes plain text or tokens with audio at word-level, producing timestamps for each word. This is significantly faster than transcription and useful for:
- Testing different alignment settings without re-transcribing
- Timing a manually corrected transcript
- Aligning translations with original audio

**Function Location:** [stable_whisper/alignment.py:27-216]()

**Key Parameters:**
- `text`: Plain text string, list of tokens, or existing `WhisperResult`
- `token_step` (default 100): Maximum tokens to align per pass
- `original_split` (default False): Whether to preserve segment boundaries from input
- `max_word_dur` (default 3.0): Global maximum word duration for quality control
- `word_dur_factor` (default 2.0): Local maximum as multiple of median duration
- `fast_mode` (default False): Speed up by skipping some fallback mechanisms

**Processing Flow:**

```mermaid
graph LR
    INPUT["Text Input"]
    TOKENIZE["Tokenize Text<br/>(encode)"]
    SPLIT_TOKENS["Split into Word Tokens<br/>(split_word_tokens)"]
    ALIGNER["Aligner.align()"]
    INFERENCE["inference_func<br/>(model-specific)"]
    FALLBACK["Fallback & Quality Control<br/>(_fallback, _redo_words)"]
    SUPPRESS["Silence Suppression<br/>(_suppress_silence)"]
    RESULT["WhisperResult"]
    
    INPUT --> TOKENIZE
    TOKENIZE --> SPLIT_TOKENS
    SPLIT_TOKENS --> ALIGNER
    ALIGNER --> INFERENCE
    INFERENCE --> FALLBACK
    FALLBACK --> SUPPRESS
    SUPPRESS --> RESULT
```

Sources: [stable_whisper/alignment.py:27-216](), [README.md:871-1039]()

### Confined Word Alignment

The `align_words()` function is a faster variant that confines alignment within pre-specified segment boundaries. It eliminates fallback mechanisms by assuming accurate segment start/end timestamps.

**Function Location:** [stable_whisper/alignment.py:219-368]()

**When to Use:**
- Re-aligning words within segments after transcription
- Working with pre-segmented transcripts with reliable boundaries
- Need faster processing than full `align()`

**Key Difference:** No fallback or quality control mechanisms; each segment's words must fit within its start/end timestamps.

Sources: [stable_whisper/alignment.py:219-368](), [README.md:891-900]()

## Refinement Operation

The `refine()` function iteratively improves existing timestamps by muting portions of audio and monitoring token probability changes. It finds the "most precise" timestamps—the latest start and earliest end that maintain acceptable probability.

**Function Location:** [stable_whisper/alignment.py:512-637]()

**Algorithm Overview:**

```mermaid
graph TB
    START["Input: WhisperResult + Audio"]
    LOAD["Load Audio & Tokenize"]
    ITERATE["For Each Word/Segment"]
    MUTE_START["Mute Audio Before Current Start"]
    INFER_START["Compute Token Probabilities"]
    CHECK_START{"Probability<br/>Acceptable?"}
    MOVE_START["Move Start Later"]
    MUTE_END["Mute Audio After Current End"]
    INFER_END["Compute Token Probabilities"]
    CHECK_END{"Probability<br/>Acceptable?"}
    MOVE_END["Move End Earlier"]
    NEXT["Next Word/Segment"]
    DONE["Output: Refined WhisperResult"]
    
    START --> LOAD
    LOAD --> ITERATE
    ITERATE --> MUTE_START
    MUTE_START --> INFER_START
    INFER_START --> CHECK_START
    CHECK_START -->|No| NEXT
    CHECK_START -->|Yes| MOVE_START
    MOVE_START --> MUTE_END
    MUTE_END --> INFER_END
    INFER_END --> CHECK_END
    CHECK_END -->|No| NEXT
    CHECK_END -->|Yes| MOVE_END
    MOVE_END --> NEXT
    NEXT --> ITERATE
    ITERATE --> DONE
```

**Key Parameters:**
- `steps` (default 'se'): Controls what to refine ('s' for start, 'e' for end)
- `rel_prob_decrease` (default 0.03): Max relative probability drop allowed
- `abs_prob_decrease` (default 0.05): Max absolute probability drop allowed
- `prob_threshold` (default 0.5): Stop if probability falls below this
- `precision` (default 0.1): Timestamp precision in seconds

**Note:** Refinement is significantly slower on faster-whisper models than vanilla models.

Sources: [stable_whisper/alignment.py:512-637](), [README.md:1175-1273]()

## Location Operation

The `locate()` function finds specific words or phrases in audio without full transcription, making it much faster for targeted searches.

**Function Location:** [stable_whisper/alignment.py:756-1116]()

**Three Operating Modes:**

| Mode | Speed | Description | Output |
|------|-------|-------------|--------|
| 2 | Fastest | Approximate end timestamp only | List of floats (timestamps) |
| 1 | Medium | Mode 2 + transcribe duration window to confirm | List of dicts (timestamps + context) |
| 0 | Slowest | Mode 1 + add word timestamps | List of `Segment` objects |

**Algorithm (Mode 2 - Approximation):**

```mermaid
graph TB
    CHUNK["Process Audio Chunk"]
    MEL["Generate Mel Spectrogram"]
    ENCODE["Encoder: Audio → Features"]
    DECODE["Decoder: Target Tokens"]
    QK["Extract Cross-Attention QK Matrices"]
    WEIGHT["Compute Attention Weights"]
    MEDIAN["Apply Median Filter"]
    ARGMAX["Find Peak Attention Position"]
    APPROX["Approximate End Timestamp"]
    
    CHUNK --> MEL
    MEL --> ENCODE
    ENCODE --> DECODE
    DECODE --> QK
    QK --> WEIGHT
    WEIGHT --> MEDIAN
    MEDIAN --> ARGMAX
    ARGMAX --> APPROX
```

**Use Cases:**
- Finding timestamps of specific quotes or phrases
- Verifying presence of particular words without full transcription
- Building indices of keyword occurrences

Sources: [stable_whisper/alignment.py:756-1116](), [README.md:1947-2056]()

## Shared Processing Components

### Audio Preparation

All operations use `prep_audio()` for consistent audio preprocessing:
- Optional denoising (Demucs, DeepFilterNet, noisereduce)
- Voice frequency filtering (200-5000 Hz bandpass)
- Format conversion and resampling to 16kHz

### Tokenization

All text-based operations require language-appropriate tokenization:

```python
tokenizer = get_tokenizer(
    model, 
    is_faster_model=is_faster_model, 
    language=language, 
    task='transcribe'
)
```

The tokenizer handles:
- Text encoding to token IDs
- Token decoding to text
- Language-specific word splitting (spaces vs. character-based)

Sources: [stable_whisper/alignment.py:371-386]()

### Options Management

All operations accept an `**options` parameter processed by `AllOptions`:

```python
options = AllOptions(options, vanilla_align=True)  # For align()
options = AllOptions(options)                       # For align_words()
options = AllOptions(options, post=False, silence=False, align=False)  # For refine()
```

`AllOptions` aggregates configuration for:
- Preprocessing (denoising, frequency filtering)
- Silence detection (VAD settings, quantization levels)
- Post-processing (regrouping, silence suppression)
- Alignment (token step, dynamic heads, extra models)

For full configuration options, see [Configuration and Options System](#2.3).

Sources: [stable_whisper/alignment.py:189-211](), [stable_whisper/options.py]()

## Model Backend Integration

All operations support multiple Whisper backends through abstraction:

### Inference Function Abstraction

Each operation obtains a model-specific inference function:

```python
# For alignment
inference_func = get_whisper_alignment_func(model, tokenizer, model_type, options)

# For refinement  
inference_func = get_whisper_refinement_func(model, tokenizer, model_type, single_batch)
```

**Function Location:** [stable_whisper/alignment.py:396-509]() (alignment), [stable_whisper/alignment.py:640-753]() (refinement)

### Supported Model Types

| Model Type | Code Value | Implementation |
|------------|------------|----------------|
| Vanilla Whisper | `None` | Direct PyTorch implementation |
| Faster-Whisper | `'fw'` | CTranslate2 backend via `model.add_word_timestamps()` |
| MLX Whisper | `'mlx'` | Apple Silicon optimized via `mlx_whisper.timing` |
| Hugging Face | Via transcribe_any | Transformers pipeline |

For details on model loading and backend differences, see [Model Integrations](#4).

Sources: [stable_whisper/alignment.py:396-509](), [stable_whisper/alignment.py:640-753]()

## Operation Selection Guide

**Choose `transcribe()` when:**
- Starting from raw audio without any transcript
- You need the enhanced decoding logic with temperature fallback
- You want automatic preprocessing and postprocessing

**Choose `transcribe_minimal()` when:**
- You prefer original Whisper decoding behavior
- You only need preprocessing and postprocessing features

**Choose `align()` when:**
- You have a corrected transcript to sync with audio
- Testing different alignment settings without re-transcribing
- The text has no timing information or unreliable segment boundaries

**Choose `align_words()` when:**
- You have segments with accurate start/end boundaries
- Re-aligning words within existing segments after transcription
- Speed is critical and segment boundaries are reliable

**Choose `refine()` when:**
- Timestamps start too early or end too late
- You need the highest precision timestamps possible
- Processing time is acceptable (slower than alignment)

**Choose `locate()` when:**
- Finding specific words/phrases without full transcription
- Building a keyword index
- Verifying presence of particular content

Sources: [README.md:85-2116]()

---

