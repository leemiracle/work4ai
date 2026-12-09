# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [stable_whisper/__init__.py](stable_whisper/__init__.py)
- [stable_whisper/utils.py](stable_whisper/utils.py)

</details>



Stable-ts is a library that enhances the capabilities of OpenAI's [Whisper](https://github.com/openai/whisper) automatic speech recognition (ASR) model by focusing on timestamp reliability and extending its functionality. It addresses one of Whisper's primary limitations: inaccurate word and segment timestamps that can drift or misalign with the actual speech.

This page provides a high-level understanding of stable-ts, its architecture, and its key components. For detailed information about specific components, refer to the [Architecture and Core Components](#2) page.

Sources: [README.md:1-24](), [stable_whisper/_version.py:1-2]()

## Purpose and Key Features

Stable-ts modifies Whisper to:

1. Produce more accurate word-level and segment-level timestamps
2. Detect and suppress silence to improve timing accuracy
3. Support various model backends (original Whisper, Faster-Whisper, Hugging Face Transformers, MLX)
4. Enable text-to-audio alignment for correcting transcripts with accurate timings
5. Support multiple output formats (SRT, VTT, ASS, TSV, JSON)
6. Provide refinement tools for further improving timestamp precision

Sources: [README.md:3-24](), [README.md:64-96]()

## System Architecture Overview

Stable-ts builds upon Whisper's foundation while adding several key systems that work together to improve timestamp reliability.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Stable-ts Core"
        WhisperResult["WhisperResult\nData Structure"]
        TranscriptionEngine["Transcription Engine"]
        AlignmentSystem["Alignment System"]
        TimestampRefinement["Timestamp Refinement"]
        StabilizationSystem["Silence Suppression\n& Stabilization"]
        OutputFormatting["Output Formatting"]
    end

    subgraph "Model Backends"
        OriginalWhisper["Original Whisper"]
        FasterWhisper["Faster-Whisper"]
        HFWhisper["Hugging Face Whisper"]
        MLXWhisper["MLX Whisper"]
        NonWhisperASR["Non-Whisper ASR"]
    end

    subgraph "Audio Processing"
        AudioLoading["Audio Loading"]
        VoiceIsolation["Voice Isolation/Denoising"]
        VAD["Voice Activity Detection"]
    end

    subgraph "User Interface"
        PythonAPI["Python API"]
        CLI["Command Line Interface"]
    end

    OriginalWhisper & FasterWhisper & HFWhisper & MLXWhisper & NonWhisperASR --> TranscriptionEngine
    
    TranscriptionEngine <--> WhisperResult
    TranscriptionEngine <--> AlignmentSystem
    TranscriptionEngine <--> TimestampRefinement
    TranscriptionEngine <--> StabilizationSystem
    WhisperResult <--> OutputFormatting
    
    AudioLoading --> TranscriptionEngine
    VoiceIsolation --> TranscriptionEngine
    VAD --> StabilizationSystem
    
    PythonAPI & CLI --> TranscriptionEngine
```

Sources: [README.md:7-22](), [README.md:85-90](), [README.md:375-388](), [README.md:514-536]()

### Core Data Flow

```mermaid
flowchart LR
    Audio["Audio Input"] --> Preprocessing["Audio\nPreprocessing"]
    Preprocessing --> ModelSelection["Model Selection"]
    
    ModelSelection --> |Original| OW["Original Whisper"]
    ModelSelection --> |Faster| FW["Faster-Whisper"]
    ModelSelection --> |HF| HW["HuggingFace\nWhisper"]
    ModelSelection --> |MLX| MW["MLX Whisper"]
    ModelSelection --> |Custom| CW["Non-Whisper ASR"]
    
    OW & FW & HW & MW & CW --> RawTranscription["Raw Transcription"]
    
    RawTranscription --> WordTimestamps["Word-Level\nTimestamps"]
    WordTimestamps --> SilenceSuppression["Silence\nSuppression"]
    SilenceSuppression --> Refinement["Timestamp\nRefinement"]
    Refinement --> Regrouping["Segment\nRegrouping"]
    
    Regrouping --> Result["WhisperResult"]
    
    Result --> OutputFormat["Output Format"]
    OutputFormat --> |SRT/VTT| Subtitles
    OutputFormat --> |ASS| AdvancedSubtitles
    OutputFormat --> |TSV| TSV
    OutputFormat --> |TXT| PlainText
    OutputFormat --> |JSON| JSONData
```

Sources: [README.md:84-91](), [README.md:566-761]()

## Core Components

### WhisperResult Data Structure

The central data structure in stable-ts is `WhisperResult`, which contains the transcription results with accurate timestamps. It organizes data hierarchically:

```mermaid
classDiagram
    class WhisperResult {
        +segments: List[Segment]
        +language: str
        +to_srt_vtt()
        +to_ass()
        +to_tsv()
        +to_txt()
        +save_as_json()
        +suppress_silence()
        +regroup()
    }
    
    class Segment {
        +id: int
        +start: float
        +end: float
        +text: str
        +words: List[WordTiming]
    }
    
    class WordTiming {
        +word: str
        +start: float
        +end: float
        +probability: float
    }
    
    WhisperResult "1" *-- "many" Segment : contains
    Segment "1" *-- "many" WordTiming : contains
```

Sources: [README.md:92-293]()

### Alignment System

The alignment system allows synchronizing existing text with audio at the word level:

```mermaid
flowchart TD
    AudioInput["Audio Input"] --> AudioProcessing["Audio Processing"]
    TextInput["Text or\nExisting Result"] --> Tokenization["Tokenization"]
    
    AudioProcessing & Tokenization --> AlignFunction["align()"]
    
    AlignFunction --> VADDetection["Voice Activity\nDetection"]
    AlignFunction --> TextSplitting["Text Splitting"]
    
    VADDetection & TextSplitting --> WordLevelAlignment["Word-Level\nAlignment"]
    
    WordLevelAlignment --> TimestampAdjustment["Timestamp\nAdjustment"]
    
    TimestampAdjustment --> AlignedResult["WhisperResult\nwith Aligned Timings"]
```

Sources: [README.md:860-882](), [README.md:889-890]()

### Model Integration

Stable-ts integrates with multiple Whisper implementations through a common interface:

```mermaid
flowchart TD
    subgraph "Model Loading Functions"
        LM["load_model()"]
        LFW["load_faster_whisper()"]
        LHW["load_hf_whisper()"]
        LMW["load_mlx_whisper()"]
    end
    
    subgraph "Model Implementations"
        OW["Original Whisper"]
        FW["Faster-Whisper"]
        HF["HuggingFace Transformers"]
        MLX["MLX Whisper"]
    end
    
    subgraph "Common Interface Methods"
        Transcribe["transcribe()"]
        Align["align()"]
        Refine["refine()"]
        Locate["locate()"]
    end
    
    LM --> OW
    LFW --> FW
    LHW --> HF
    LMW --> MLX
    
    OW & FW & HF & MLX --> Transcribe & Align & Refine & Locate
```

Sources: [README.md:87-90](), [README.md:102-137](), [README.md:375-506](), [README.md:514-563]()

### Stabilization and Silence Suppression

A key feature of stable-ts is its ability to detect silent periods and adjust timestamps accordingly:

```mermaid
flowchart TD
    Audio["Audio Input"] --> AudioPreprocessing["Audio Preprocessing"]
    
    subgraph "Silence Detection Methods"
        VAD["Voice Activity\nDetection (VAD)"]
        QuantizedWaveform["Waveform\nQuantization"]
    end
    
    AudioPreprocessing --> VAD
    AudioPreprocessing --> QuantizedWaveform
    
    VAD & QuantizedWaveform --> SilenceMask["Generate Silence Mask"]
    
    SilenceMask --> WordTimestampAdjustment["Word Timestamp\nAdjustment"]
    SilenceMask --> SegmentTimestampAdjustment["Segment Timestamp\nAdjustment"]
    
    WordTimestampAdjustment & SegmentTimestampAdjustment --> StabilizedResult["Stabilized WhisperResult"]
```

Sources: [README.md:142-148](), [README.md:192-203](), [README.md:207-218]()

## Usage

Stable-ts can be used both through its Python API and command-line interface.

### Python API

```python
import stable_whisper
model = stable_whisper.load_model('base')
result = model.transcribe('audio.mp3')
result.to_srt_vtt('audio.srt')
```

The library supports various functions:
- `load_model()` - Load original Whisper models
- `load_faster_whisper()` - Load Faster-Whisper models
- `load_hf_whisper()` - Load Hugging Face Whisper models
- `load_mlx_whisper()` - Load MLX Whisper models
- `transcribe()` - Transcribe audio with improved timestamps
- `align()` - Align existing text with audio
- `refine()` - Refine timestamps for greater accuracy

Sources: [README.md:87-90](), [README.md:375-439](), [README.md:514-548](), [README.md:860-890]()

### Command Line Interface

```
stable-ts audio.mp3 -o audio.srt
```

The CLI supports various options for model selection, output format, and timestamp adjustment.

Sources: [README.md:94-99](), [README.md:390-394](), [README.md:529-535](), [README.md:558-562]()

## Integration with Other Systems

Stable-ts can be used with:

1. **Original Whisper** - Direct enhancement of OpenAI's Whisper
2. **Faster-Whisper** - For improved performance through CTranslate2
3. **Hugging Face Whisper** - Integration with Hugging Face Transformers
4. **MLX Whisper** - Optimized for Apple Silicon devices
5. **Any ASR System** - Can post-process output from other ASR systems

Table of Available Models:

| Implementation | Speed | Accuracy | GPU Support | Notes |
|---------------|-------|----------|-------------|-------|
| Original Whisper | Standard | High | Yes | Base implementation |
| Faster-Whisper | 4x-9x faster | Similar to original | Yes | Uses CTranslate2 |
| HF Whisper | Up to 9x faster | Similar to original | Yes | Uses Transformers |
| MLX Whisper | Faster on Apple Silicon | Similar to original | Apple Silicon | Optimized for Mac |

Sources: [README.md:375-505](), [README.md:514-562]()

## Summary

Stable-ts enhances Whisper by focusing on timestamp reliability through silence detection, timestamp refinement, and flexible model integration. Its core data structure, `WhisperResult`, provides a consistent way to work with transcription results across different model implementations and output formats.

For detailed information about specific components, refer to the [Architecture and Core Components](#2) page.

Sources: [README.md:1-24](), [stable_whisper/__init__.py:1-9]()

---

# Page: Core Concepts and Data Structures

# Core Concepts and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/result.py](stable_whisper/result.py)

</details>



This page documents the fundamental data structures and concepts that underpin stable-ts. Understanding these structures is essential for working with the library, as they represent transcription results and provide the interface for all operations.

## Overview

Stable-ts uses a hierarchical data model to represent transcription results with word-level precision. The three core classes are:

1. **`WhisperResult`** - Container for the entire transcription result
2. **`Segment`** - Represents a logical grouping of words (e.g., a sentence or phrase)
3. **`WordTiming`** - Represents a single word with precise timing information

These classes work together to provide rich functionality for manipulating, analyzing, and outputting transcription data.

Sources: [stable_whisper/result.py:20-21](), [README.md:85-92]()

## Hierarchical Data Model

### Data Structure Relationships

The following diagram shows the hierarchical relationship between the core data structures and their key attributes:

```mermaid
classDiagram
    class WhisperResult {
        +List~Segment~ segments
        +str language
        +str _regroup_history
        +List _nonspeech_sections
        +float duration
        +to_srt_vtt()
        +to_ass()
        +to_tsv()
        +save_as_json()
        +split_by_gap()
        +merge_by_gap()
        +suppress_silence()
        +adjust_by_silence()
        +all_words()
    }
    
    class Segment {
        +int id
        +float start
        +float end
        +str text
        +List~WordTiming~ words
        +float seek
        +float temperature
        +float avg_logprob
        +float compression_ratio
        +float no_speech_prob
        +List~int~ tokens
        +float duration
        +split()
        +add()
        +suppress_silence()
    }
    
    class WordTiming {
        +str word
        +float start
        +float end
        +float probability
        +List~int~ tokens
        +bool left_locked
        +bool right_locked
        +int id
        +Segment segment
        +float duration
        +suppress_silence()
        +clamp_max()
        +offset_time()
    }
    
    WhisperResult "1" *-- "0..*" Segment : contains
    Segment "1" *-- "0..*" WordTiming : contains
    WordTiming "1" --> "1" Segment : references
    Segment "1" --> "1" WhisperResult : references
```

Sources: [stable_whisper/result.py:74-258](), [stable_whisper/result.py:277-926](), [stable_whisper/result.py:928-2835]()

### WhisperResult Class

`WhisperResult` is the top-level container that holds all transcription data. It can be created from multiple sources:

- Dictionary output from transcription functions
- JSON file from a saved result
- List of segment dictionaries
- List of lists of word dictionaries

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `segments` | `List[Segment]` | List of transcribed segments |
| `language` | `str` | Detected or specified language |
| `_regroup_history` | `str` | String representation of regrouping operations |
| `_nonspeech_sections` | `List[dict]` | Detected silence/nonspeech sections |
| `ori_dict` | `dict` | Original dictionary from transcription |

**Key Properties:**

- `duration`: Total duration from first to last segment
- `has_words`: Whether result contains word-level timestamps

**Instantiation:**

```python
# From transcription
result = model.transcribe('audio.mp3')

# From JSON file
result = WhisperResult('result.json')

# From dictionary
result = WhisperResult({'segments': [...]})
```

Sources: [stable_whisper/result.py:928-996](), [stable_whisper/result.py:959-963]()

### Segment Class

`Segment` represents a logical grouping of words, typically corresponding to a sentence or phrase. Segments can have word-level timestamps or operate at the segment level only.

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | `int` | Index in parent WhisperResult |
| `start` | `float` | Start timestamp in seconds |
| `end` | `float` | End timestamp in seconds |
| `text` | `str` | Concatenated text from all words |
| `words` | `List[WordTiming]` | List of words (may be None) |
| `tokens` | `List[int]` | Token IDs from model |
| `avg_logprob` | `float` | Average log probability |
| `no_speech_prob` | `float` | Probability of no speech |
| `compression_ratio` | `float` | Compression ratio metric |
| `result` | `WhisperResult` | Reference to parent result |

**Key Properties:**

- `has_words`: Whether segment contains word timestamps
- `duration`: Segment duration (end - start)
- `left_locked`/`right_locked`: Lock status preventing splits/merges

**Dynamic Attributes:**

When `words` is not None, `start`, `end`, `text`, and `tokens` are computed dynamically from the words list. This ensures consistency between word-level and segment-level data.

Sources: [stable_whisper/result.py:277-394](), [stable_whisper/result.py:406-454]()

### WordTiming Class

`WordTiming` represents a single word with precise timing information. This is the atomic unit of transcription data in stable-ts.

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `word` | `str` | The word text (includes spacing/punctuation) |
| `start` | `float` | Start timestamp in seconds |
| `end` | `float` | End timestamp in seconds |
| `probability` | `float` | Confidence score for this word |
| `tokens` | `List[int]` | Token IDs comprising this word |
| `left_locked` | `bool` | Prevents merge/split to the left |
| `right_locked` | `bool` | Prevents merge/split to the right |
| `id` | `int` | Index within parent segment |
| `segment` | `Segment` | Reference to parent segment |

**Key Properties:**

- `duration`: Word duration (end - start)
- `segment_id`: ID of parent segment (via segment.id)

**Lock System:**

The `left_locked` and `right_locked` attributes prevent specific regrouping operations from modifying boundaries. This allows fine-grained control over which word boundaries are preserved during operations like `split_by_gap()` or `merge_by_gap()`.

Sources: [stable_whisper/result.py:74-258](), [stable_whisper/result.py:178-184]()

## Word-Level Timing Extraction

Word-level timestamps are extracted using cross-attention analysis and dynamic time warping. This process occurs during transcription or alignment operations.

### Cross-Attention Analysis

Whisper's decoder produces cross-attention weights that indicate which parts of the audio the model focused on when predicting each token. These attention patterns are analyzed to estimate word boundaries.

**Key Concepts:**

1. **Attention Heads**: Different attention heads in the model capture different aspects of alignment. Stable-ts can use predefined heads or dynamically select optimal heads.

2. **QK Matrices**: Query-Key attention matrices are extracted and analyzed to determine timing.

3. **Dynamic Head Selection**: When `dynamic_heads=True`, the system tests multiple attention heads to find the best alignment.

### Dynamic Time Warping (DTW)

After extracting attention patterns, DTW is used to find the optimal alignment path between tokens and audio frames. This produces precise start/end timestamps for each word.

**Process:**

1. Extract cross-attention weights for each token
2. Apply DTW to find alignment path
3. Group tokens into words based on tokenizer
4. Assign start/end timestamps to each word
5. Apply post-processing (silence suppression, refinement)

Sources: [README.md:176-180](), [README.md:259-264]()

### Timestamp Precision

All timestamps in stable-ts are stored as floats representing seconds. By default, timestamps are rounded to 3 decimal places (millisecond precision) through the `round_ts` parameter.

```python
# Default behavior (rounded)
word = WordTiming(word="hello", start=1.2345, end=1.5678, round_ts=True)
print(word.start)  # 1.235

# Without rounding
word = WordTiming(word="hello", start=1.2345, end=1.5678, round_ts=False)
print(word.start)  # 1.2345
```

Sources: [stable_whisper/result.py:95-98](), [stable_whisper/result.py:153-157]()

## Data Operations and Methods

### Access Patterns

The hierarchical structure supports multiple access patterns:

```python
# Access by index
first_segment = result[0]
first_word = result[0][0]

# Iterate over segments
for segment in result.segments:
    print(segment.text)

# Get all words across all segments
all_words = result.all_words()

# Get content by time range
words = result.get_content_by_time((5.0, 10.0))
```

Sources: [stable_whisper/result.py:952-957](), [stable_whisper/result.py:1381-1386](), [stable_whisper/result.py:1540-1584]()

### Modification Operations

The data structures support in-place modifications:

```python
# Delete a word
del result[0][0]

# Delete a segment
del result[0]

# Remove specific word
result.remove_word((0, 1))  # segment 0, word 1

# Remove segment
result.remove_segment(0)
```

Sources: [stable_whisper/result.py:955-957](), [stable_whisper/result.py:2149-2236]()

### Combining and Splitting

Segments and words can be combined or split:

```python
# Combine two words
combined_word = word1 + word2

# Combine two segments  
combined_segment = segment1 + segment2

# Split segment by indices
new_segments = segment.split([5, 10, 15])

# Add (merge) two segments in result
result.add_segments(0, 1, inplace=True)
```

Sources: [stable_whisper/result.py:112-127](), [stable_whisper/result.py:466-496](), [stable_whisper/result.py:886-902](), [stable_whisper/result.py:1074-1100]()

## Core Data Relationships

The core data structures in stable-ts and their relationships:

```mermaid
classDiagram
    class WhisperResult {
        +segments: List[Segment]
        +language: str
        +to_srt_vtt()
        +to_ass()
        +to_tsv()
        +to_txt()
        +save_as_json()
        +split_by_gap()
        +merge_by_gap()
        +regroup()
        +suppress_silence()
    }
    
    class Segment {
        +id: int
        +start: float
        +end: float
        +text: str
        +words: List[WordTiming]
    }
    
    class WordTiming {
        +word: str
        +start: float
        +end: float
        +probability: float
        +tokens: List[int]
    }
    
    WhisperResult "1" *-- "many" Segment : "contains"
    Segment "1" *-- "many" WordTiming : "contains"
    
    class TranscriptionEngine {
        +transcribe()
        +align()
        +align_words()
        +refine()
    }
    
    class AudioProcessor {
        +load_audio()
        +denoise()
        +detect_voice_activity()
    }
    
    TranscriptionEngine --> WhisperResult : "produces"
    TranscriptionEngine --> AudioProcessor : "uses"
```

Sources: [README.md:838-850](), [README.md:85-132]()

## User Interface

Stable-ts provides two main interfaces for users:

1. **Python API**: Primary interface for programmatic use
   ```python
   import stable_whisper
   model = stable_whisper.load_model('base')
   result = model.transcribe('audio.mp3')
   result.to_srt_vtt('audio.srt')
   ```

2. **Command Line Interface**: For direct use from the terminal
   ```bash
   stable-ts audio.mp3 -o audio.srt
   ```

Both interfaces expose the same core functionality with similar parameter options.

Sources: [README.md:85-101](), [README.md:92-99]()

## Utility Functions

The library includes various utility functions to support the core components:

```mermaid
classDiagram
    class Utils {
        +format_timestamp()
        +make_safe()
        +str_to_valid_type()
        +get_func_parameters()
        +isolate_useful_options()
        +update_options()
    }
```

Sources: [stable_whisper/utils.py:1-92]()

## Integration with External Systems

The modular design of stable-ts allows integration with various external systems:

1. **ASR Models**: Multiple Whisper implementations and non-Whisper ASR systems
2. **Audio Processing Libraries**: For voice isolation, noise reduction, and VAD
3. **Output Consumers**: Media players, subtitle editors, data processing pipelines

Sources: [README.md:373-563]()

## Conclusion

The stable-ts architecture is designed around enhancing Whisper's timestamp reliability through a combination of specialized components. The modular design allows for flexibility in model selection, audio processing, and output formatting, while maintaining a consistent interface for timestamp enhancement. The key differentiating features - silence suppression and timestamp refinement - work together to produce more accurate and reliable timestamps than standard Whisper implementations.

For more detailed information about specific components, see the dedicated pages for [Data Structures](#2.1), [Alignment System](#2.2), [Timestamp Refinement](#2.3), and [Stabilization System](#2.4).

---

# Page: WhisperResult and Data Model

# WhisperResult and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stable_whisper/result.py](stable_whisper/result.py)

</details>



## Overview

This page documents the hierarchical data model at the core of stable-ts: `WhisperResult`, `Segment`, and `WordTiming`. These three classes form a tree structure that represents transcription results at multiple levels of granularity. All transcription, alignment, and refinement operations in stable-ts produce or manipulate instances of these classes.

The data model supports both segment-level (traditional Whisper output) and word-level (enhanced with timing) representations, with property-based access that automatically computes derived values like text concatenation and duration calculations.
</thinking>

## Core Data Model Hierarchy

stable-ts organizes transcription results in a three-level hierarchy:

1. **`WhisperResult`** [stable_whisper/result.py:928-3103]() - Top-level container for entire transcription
2. **`Segment`** [stable_whisper/result.py:277-926]() - Mid-level container for sentence/phrase segments  
3. **`WordTiming`** [stable_whisper/result.py:74-258]() - Lowest-level container for individual words

Each level contains references to the level below (parent-to-child) and above (child-to-parent), enabling both top-down traversal and bottom-up navigation.

```mermaid
classDiagram
    class WhisperResult {
        +List~Segment~ segments
        +str language
        +str _regroup_history
        +List~dict~ _nonspeech_sections
        +dict ori_dict
        +split_by_gap(max_gap)
        +split_by_punctuation(punctuation)
        +split_by_length(max_chars, max_words)
        +split_by_duration(max_dur)
        +merge_by_gap(min_gap)
        +merge_by_punctuation(punctuation)
        +merge_all_segments()
        +suppress_silence(silent_starts, silent_ends)
        +adjust_by_silence(audio, vad)
        +regroup(regroup_algo)
        +to_srt_vtt(format, word_level)
        +to_ass(segment_level, word_level)
        +save_as_json(path)
    }
    
    class Segment {
        +int id
        +float _default_start
        +float _default_end
        +str _default_text
        +List~int~ _default_tokens
        +List~WordTiming~ words
        +WhisperResult result
        +float start @property
        +float end @property
        +str text @property
        +List~int~ tokens @property
        +split(indices)
        +get_gap_indices(max_gap)
        +get_punctuation_indices(punctuation)
        +suppress_silence(silent_starts, silent_ends)
        +reassign_ids(start)
    }
    
    class WordTiming {
        +str word
        +float _start
        +float _end
        +float probability
        +List~int~ tokens
        +bool left_locked
        +bool right_locked
        +Segment segment
        +int id
        +bool round_ts
        +float start @property
        +float end @property
        +float duration @property
        +offset_time(offset_seconds)
        +suppress_silence(silent_starts, silent_ends)
        +clamp_max(max_dur, clip_start)
        +lock_left()
        +lock_right()
        +lock_both()
    }
    
    WhisperResult "1" *-- "0..*" Segment : segments
    Segment "1" *-- "0..*" WordTiming : words
    WordTiming --> Segment : segment
    Segment --> WhisperResult : result
```

**Class Structure and Key Attributes/Methods**

Sources: [stable_whisper/result.py:74-258](), [stable_whisper/result.py:277-926](), [stable_whisper/result.py:928-3103]()

## WhisperResult Class

`WhisperResult` [stable_whisper/result.py:928-3103]() is the top-level container representing an entire transcription. It is instantiated from raw transcription output (dict, JSON file, or list of segments) and provides the primary interface for all post-processing operations.

### Initialization and Data Standardization

The constructor [stable_whisper/result.py:930-950]() accepts multiple input formats:
- Dictionary with `segments` key (standard Whisper output)
- JSON file path (loaded via `load_result`)
- List of segment dictionaries
- List of lists of word dictionaries (converted to segments)

The `_standardize_result()` method [stable_whisper/result.py:966-996]() normalizes all input formats into a consistent dictionary structure before creating `Segment` instances.

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `segments` | List[Segment] | Ordered list of transcript segments |
| `language` | str | Detected/specified language code |
| `_regroup_history` | str | String encoding of regrouping operations (see `regroup_algo` syntax) |
| `_nonspeech_sections` | List[dict] | Silence intervals with `start`/`end` keys, populated by VAD or non-VAD methods |
| `ori_dict` | dict | Original input data preserved for reset operations |
| `path` | str or None | File path if loaded from JSON |
| `unfinished_start` | float | Timestamp where transcription was interrupted (-1.0 if complete) |

### Method Categories

```mermaid
graph TD
    WR["WhisperResult"]
    
    WR --> Split["Splitting Methods"]
    WR --> Merge["Merging Methods"]
    WR --> Timing["Timestamp Adjustment"]
    WR --> Export["Output Methods"]
    WR --> Edit["Editing Methods"]
    WR --> Util["Utility Methods"]
    
    Split --> split_by_gap["split_by_gap(max_gap)"]
    Split --> split_by_punctuation["split_by_punctuation(punctuation)"]
    Split --> split_by_length["split_by_length(max_chars, max_words)"]
    Split --> split_by_duration["split_by_duration(max_dur)"]
    
    Merge --> merge_by_gap["merge_by_gap(min_gap)"]
    Merge --> merge_by_punctuation["merge_by_punctuation(punctuation)"]
    Merge --> merge_all_segments["merge_all_segments()"]
    
    Timing --> suppress_silence["suppress_silence(silent_starts, silent_ends)"]
    Timing --> adjust_by_silence["adjust_by_silence(audio, vad)"]
    Timing --> adjust_by_result["adjust_by_result(other_result)"]
    Timing --> adjust_gaps["adjust_gaps(duration_threshold)"]
    Timing --> pad["pad(start_pad, end_pad)"]
    Timing --> clamp_max["clamp_max(medium_factor, max_dur)"]
    
    Export --> to_srt_vtt["to_srt_vtt(format, word_level)"]
    Export --> to_ass["to_ass(segment_level, word_level)"]
    Export --> to_tsv["to_tsv()"]
    Export --> to_txt["to_txt()"]
    Export --> save_as_json["save_as_json(path)"]
    
    Edit --> remove_word["remove_word(word)"]
    Edit --> remove_segment["remove_segment(segment)"]
    Edit --> remove_repetition["remove_repetition(max_words)"]
    Edit --> remove_words_by_str["remove_words_by_str(words)"]
    Edit --> fill_in_gaps["fill_in_gaps(other_result, min_gap)"]
    
    Util --> regroup["regroup(regroup_algo)"]
    Util --> custom_operation["custom_operation(key, operator, value, method)"]
    Util --> lock["lock(startswith, endswith)"]
    Util --> find["find(pattern, word_level)"]
    Util --> reassign_ids["reassign_ids(only_segments, start)"]
```

**WhisperResult Methods by Category**

Sources: [stable_whisper/result.py:1606-1687](), [stable_whisper/result.py:1689-1796](), [stable_whisper/result.py:1798-2020](), [stable_whisper/result.py:2149-2513](), [stable_whisper/result.py:3098-3102]()

### Regrouping Operation System

`WhisperResult` implements a domain-specific language for chaining regrouping operations via the `regroup()` method [stable_whisper/result.py:2893-2978](). Operations are encoded as strings and stored in `_regroup_history` [stable_whisper/result.py:1533-1538](), enabling reproducibility.

**Algorithm String Syntax:**
- Method keys: `sg` (split_by_gap), `mg` (merge_by_gap), `sp` (split_by_punctuation), `sl` (split_by_length), etc.
- Metacharacters: `=` (arguments), `_` (method separator), `+` (argument separator), `/` (list separator), `*` (nested list)
- Example: `"sg=.5_mg=.15+3"` → split by 0.5s gaps, then merge by 0.15s gaps with max 3 words

The `parse_regroup_algo()` method [stable_whisper/result.py:2980-3024]() converts these strings into callable method sequences.

## Segment Class

`Segment` [stable_whisper/result.py:277-926]() represents a sentence or phrase unit within a transcription. It can operate in two modes: word-level (with `words` populated) or segment-level (with `words=None` and fallback to `_default_*` attributes).

### Dual-Mode Design

The `Segment` class uses properties that dynamically switch between word-based and default values:

```python
@property
def start(self):
    if self.has_words:
        return self.words[0].start
    return self._default_start
```

This design [stable_whisper/result.py:415-424]() allows seamless transitions between word-level and segment-level representations.

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | int or None | Segment index within parent `WhisperResult` |
| `words` | List[WordTiming] or None | Word-level timing data; `None` for segment-level mode |
| `_default_start` | float | Fallback start timestamp when `words` is empty |
| `_default_end` | float | Fallback end timestamp when `words` is empty |
| `_default_text` | str | Fallback text content when `words` is empty |
| `_default_tokens` | List[int] | Fallback token IDs when `words` is empty |
| `result` | WhisperResult or None | Reference to parent result object |
| `seek` | float or None | Audio seek position (from Whisper decode) |
| `temperature` | float or None | Sampling temperature used for decoding |
| `avg_logprob` | float or None | Average log probability of tokens |
| `compression_ratio` | float or None | Text compression ratio (metric for repetition) |
| `no_speech_prob` | float or None | Probability of no speech in segment |
| `round_ts` | bool | Whether to round timestamps to 3 decimal places |

### Properties (Computed Attributes)

| Property | Computed From | Implementation |
|----------|---------------|----------------|
| `start` | First word's start or `_default_start` | [stable_whisper/result.py:415-418]() |
| `end` | Last word's end or `_default_end` | [stable_whisper/result.py:421-424]() |
| `text` | Concatenated word texts or `_default_text` | [stable_whisper/result.py:441-444]() |
| `tokens` | Concatenated word tokens or `_default_tokens` | [stable_whisper/result.py:447-450]() |
| `duration` | `end - start` | [stable_whisper/result.py:453-454]() |
| `has_words` | `bool(self.words)` | [stable_whisper/result.py:407-408]() |
| `left_locked` | First word's `left_locked` flag | [stable_whisper/result.py:642-645]() |
| `right_locked` | Last word's `right_locked` flag | [stable_whisper/result.py:648-651]() |

### Key Methods

**Splitting:** `split(indices)` [stable_whisper/result.py:886-902]() divides the segment at specified word indices, creating new `Segment` instances for each partition.

**Gap Analysis:**
- `get_gaps()` [stable_whisper/result.py:713-719]() - Returns list of time gaps between consecutive words
- `get_gap_indices(max_gap)` [stable_whisper/result.py:721-727]() - Returns indices where gaps exceed threshold (used for splitting)
- `get_punctuation_indices(punctuation)` [stable_whisper/result.py:729-747]() - Returns indices where words match punctuation patterns

**Duration Analysis:**
- `get_length_indices(max_chars, max_words, even_split)` [stable_whisper/result.py:788-851]() - Computes split points based on character/word counts
- `get_duration_indices(max_dur, even_split)` [stable_whisper/result.py:853-884]() - Computes split points based on time duration

**Merging:** `add(other, copy_words, newline, reassign_ids)` [stable_whisper/result.py:466-493]() combines two segments, with options for newline insertion and ID reassignment.

**ID Management:** `reassign_ids(start)` [stable_whisper/result.py:668-672]() updates `segment` and `id` references for all child words.

Sources: [stable_whisper/result.py:277-926]()

## WordTiming Class

`WordTiming` [stable_whisper/result.py:74-258]() represents the atomic unit of transcription data: a single word with its timing boundaries and metadata. It is the target of most fine-grained timestamp adjustments.

### Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `word` | str | Word text (may include whitespace/punctuation) |
| `_start` | float | Internal start timestamp storage |
| `_end` | float | Internal end timestamp storage |
| `probability` | float or None | Confidence score from ASR model (0.0 to 1.0) |
| `tokens` | List[int] or None | Token IDs from Whisper tokenizer |
| `left_locked` | bool | Prevents merging/splitting on left boundary |
| `right_locked` | bool | Prevents merging/splitting on right boundary |
| `segment` | Segment or None | Reference to parent segment |
| `id` | int or None | Word index within parent segment |
| `round_ts` | bool | Whether to round timestamps to 3 decimals on assignment |

### Properties and Timestamp Rounding

The `start` and `end` properties [stable_whisper/result.py:162-175]() apply optional rounding via the `round()` method [stable_whisper/result.py:153-156](), which uses `_round_timestamp()` [stable_whisper/result.py:41-44]() to round to 3 decimal places when `round_ts=True`.

### Timing Adjustment Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `offset_time(offset_seconds)` | Shift both timestamps by fixed amount | [stable_whisper/result.py:191-193]() |
| `rescale_time(scale_factor)` | Multiply both timestamps by factor | [stable_whisper/result.py:227-229]() |
| `clamp_max(max_dur, clip_start)` | Limit duration by adjusting start or end | [stable_whisper/result.py:231-243]() |
| `suppress_silence(silent_starts, silent_ends, ...)` | Adjust timestamps to avoid detected silence | [stable_whisper/result.py:218-225]() |

### Lock System

The lock flags prevent regrouping operations from breaking up locked word groups:
- `lock_left()` [stable_whisper/result.py:204-205]() - Prevents merging with previous word
- `lock_right()` [stable_whisper/result.py:207-208]() - Prevents merging with next word
- `lock_both()` [stable_whisper/result.py:210-212]() - Locks both boundaries
- `unlock_both()` [stable_whisper/result.py:214-216]() - Removes all locks

The `_words_by_lock()` helper [stable_whisper/result.py:260-274]() groups words into sublists based on lock boundaries, used by regrouping algorithms to respect locked segments.

### Combining Words

The `__add__` operator [stable_whisper/result.py:112-127]() creates a new `WordTiming` with:
- Concatenated `word` text
- Combined timestamp range (`min(starts)` to `max(ends)`)
- Averaged `probability` (if both are present)
- Concatenated `tokens` (if both are present)
- Combined lock flags (`or` of left/right locks)

This is used by `Segment.add_words()` to merge adjacent words.

Sources: [stable_whisper/result.py:74-258]()

## Instantiation and Data Flow

```mermaid
sequenceDiagram
    participant Input as "Raw Input"
    participant WR as "WhisperResult.__init__"
    participant Std as "_standardize_result"
    participant Seg as "Segment.__init__"
    participant WT as "WordTiming.__init__"
    
    Input->>WR: dict/list/str path
    WR->>Std: Normalize input format
    
    alt Input is JSON path
        Std->>Std: load_result(path)
    else Input is list of word lists
        Std->>Std: Convert to segments dict
    else Input is list of segment dicts
        Std->>Std: Wrap in segments dict
    end
    
    Std-->>WR: Standardized dict
    
    loop For each segment dict
        WR->>Seg: Create Segment(**seg_dict)
        Seg->>Seg: Check for words key
        
        alt Segment has words
            loop For each word dict
                Seg->>WT: Create WordTiming(**word_dict)
                WT->>WT: Set segment=self
                WT-->>Seg: WordTiming instance
            end
        end
        
        Seg-->>WR: Segment instance
    end
    
    WR->>WR: reassign_ids()
    WR->>WR: force_order() if forced
    WR->>WR: raise_for_unsorted()
    WR-->>Input: WhisperResult instance
```

**WhisperResult Instantiation Flow**

The constructor chain [stable_whisper/result.py:930-950]() → [stable_whisper/result.py:966-996]() → [stable_whisper/result.py:943]() ensures all input formats converge to a consistent internal representation.

**Word Timing Integration:** When `words` are present in segment dicts, the `Segment` constructor [stable_whisper/result.py:323-331]() automatically instantiates `WordTiming` objects and sets bidirectional references.

Sources: [stable_whisper/result.py:930-996](), [stable_whisper/result.py:279-334](), [stable_whisper/result.py:76-104]()

## Bidirectional References and ID Management

The data model maintains parent-child references in both directions, enabling navigation up and down the hierarchy.

```mermaid
graph TB
    subgraph "Reference Structure"
        WR["WhisperResult<br/>segments: List[Segment]"]
        S1["Segment (id=0)<br/>words: List[WordTiming]<br/>result: WhisperResult"]
        S2["Segment (id=1)<br/>words: List[WordTiming]<br/>result: WhisperResult"]
        W1["WordTiming (id=0)<br/>segment: Segment"]
        W2["WordTiming (id=1)<br/>segment: Segment"]
        W3["WordTiming (id=0)<br/>segment: Segment"]
        
        WR -->|segments[0]| S1
        WR -->|segments[1]| S2
        S1 -->|result| WR
        S2 -->|result| WR
        
        S1 -->|words[0]| W1
        S1 -->|words[1]| W2
        S2 -->|words[0]| W3
        W1 -->|segment| S1
        W2 -->|segment| S1
        W3 -->|segment| S2
    end
```

**Bidirectional Reference Graph with IDs**

### ID Assignment and Reassignment

- `Segment.id`: Index in `WhisperResult.segments` list
- `WordTiming.id`: Index in `Segment.words` list

IDs can become stale after insertions/deletions. The `reassign_ids()` methods synchronize IDs with current list positions:

- `WhisperResult.reassign_ids(only_segments, start)` [stable_whisper/result.py:1327-1332]()
  - Updates `Segment.id` and `Segment.result` references
  - Optionally propagates to `Segment.reassign_ids()` for word IDs
  
- `Segment.reassign_ids(start)` [stable_whisper/result.py:668-672]()
  - Updates `WordTiming.id` and `WordTiming.segment` references

These methods are called automatically after most modification operations (splits, merges, removals) unless explicitly disabled via `reassign_ids=False` parameter.

### Navigation Helpers

- `WordTiming.segment_id` property [stable_whisper/result.py:178-179]() - Returns `self.segment.id` (None if no parent)
- `WhisperResult.all_words()` [stable_whisper/result.py:1381-1382]() - Flattens all words from all segments
- `WhisperResult.all_words_or_segments()` [stable_whisper/result.py:1384-1385]() - Returns words if available, else segments

Sources: [stable_whisper/result.py:103-104](), [stable_whisper/result.py:178-179](), [stable_whisper/result.py:334](), [stable_whisper/result.py:668-672](), [stable_whisper/result.py:1327-1332](), [stable_whisper/result.py:1381-1385]()

## Common Usage Patterns

### Accessing Text at Different Levels

```python
# Access full transcription text (property concatenates all segment texts)
full_text = result.text  # result.py:3047-3048

# Access segment text (property concatenates word texts if words exist)
seg_text = result[0].text  # result.py:441-444

# Access individual word text
word_text = result[0][0].word  # direct attribute

# Access by timestamp
words = result.get_content_by_time((10.0, 20.0), segment_level=False)  # result.py:1540-1583
```

### Modifying Timestamps

```python
# Shift all timestamps by offset
result.offset_time(1.5)  # result.py:1133-1135

# Adjust using detected silence (VAD or non-VAD)
result.adjust_by_silence(audio, vad=True, q_levels=20, k_size=5)  # result.py:1191-1285

# Minimize durations using another result's timestamps
result.adjust_by_result(other_result, min_word_dur=0.05)  # result.py:1287-1325

# Add padding to timestamps
result.pad(start_pad=0.1, end_pad=0.1, word_level=True)  # result.py:1798-1861

# Clamp maximum word durations
result.clamp_max(medium_factor=2.5, max_dur=3.0)  # result.py:2022-2080
```

### Regrouping Segments

```python
# Split at gaps > 0.5s
result.split_by_gap(max_gap=0.5)  # result.py:1606-1640

# Merge where gaps < 0.1s
result.merge_by_gap(min_gap=0.1, max_words=10)  # result.py:1642-1687

# Split at punctuation
result.split_by_punctuation(['.', '?', '!'])  # result.py:1689-1748

# Apply algorithm string
result.regroup('sg=.5_mg=.15_sp=./,/?_sl=50')  # result.py:2893-2978
```

### Editing Operations

```python
# Remove specific word
result.remove_word((segment_id, word_id))  # result.py:2149-2194

# Remove repeated words
result.remove_repetition(max_words=2, extend_duration=True)  # result.py:2238-2326

# Remove words matching pattern
result.remove_words_by_str(['um', 'uh'], min_prob=0.3)  # result.py:2328-2405

# Fill gaps with content from another result
result.fill_in_gaps(other_result, min_gap=0.5)  # result.py:2407-2513
```

### Locking Boundaries

```python
# Lock words starting with capital letters
result.lock(startswith=['Mr.', 'Ms.', 'Dr.'], right=True)  # result.py:2082-2147

# Check locked word groups
locked_groups = result.all_words_by_lock(only_text=True)  # result.py:1387-1393
```

Sources: [stable_whisper/result.py:1133-1861](), [stable_whisper/result.py:1606-2147](), [stable_whisper/result.py:2149-2513](), [stable_whisper/result.py:2893-2978]()

## Lock System for Boundary Preservation

The lock system prevents regrouping operations from splitting or merging at specific word boundaries. This is useful for preserving semantic units (e.g., names, titles, acronyms).

```mermaid
graph LR
    subgraph "Locked vs Unlocked Boundaries"
        W1["Word A<br/>right_locked=False"]
        W2["Word B<br/>left_locked=False<br/>right_locked=True"]
        W3["Word C<br/>left_locked=True<br/>right_locked=False"]
        W4["Word D<br/>left_locked=False"]
        
        W1 -.->|Can merge| W2
        W2 -->|Locked boundary| W3
        W3 -.->|Can merge| W4
    end
```

**Lock Boundary Semantics**

### Lock Enforcement

Regrouping methods check locks before modifying boundaries:

- `Segment.get_gap_indices(max_gap)` [stable_whisper/result.py:721-727]() excludes locked indices via `get_locked_indices()` [stable_whisper/result.py:707-711]()
- `Segment.get_punctuation_indices(punctuation)` [stable_whisper/result.py:729-747]() similarly excludes locked boundaries
- `WhisperResult.get_gap_indices(min_gap)` [stable_whisper/result.py:1353-1359]() excludes segment boundaries with locked edges

### Setting Locks

**Explicit locking:**
```python
# Lock individual word boundaries
word.lock_left()  # result.py:204-205
word.lock_right()  # result.py:207-208
word.lock_both()  # result.py:210-212

# Lock segment boundaries (delegates to first/last word)
segment.lock_left()  # result.py:653-655
segment.lock_right()  # result.py:657-659
```

**Pattern-based locking:**
```python
# Lock all words starting with "Mr." or "Dr."
result.lock(startswith=['Mr.', 'Dr.'], right=True, left=True)  # result.py:2082-2147
```

**Automatic locking:** Split and merge operations can set locks via `lock=True` parameter [stable_whisper/result.py:1089-1093](), [stable_whisper/result.py:1476-1478]().

### Querying Locks

- `_words_by_lock(words, only_text, include_single)` [stable_whisper/result.py:260-274]() groups words into locked segments
- `Segment.words_by_lock(...)` [stable_whisper/result.py:638-639]() exposes this for a single segment
- `WhisperResult.all_words_by_lock(...)` [stable_whisper/result.py:1387-1393]() provides result-wide view

Sources: [stable_whisper/result.py:101-102](), [stable_whisper/result.py:203-216](), [stable_whisper/result.py:260-274](), [stable_whisper/result.py:635-666](), [stable_whisper/result.py:707-711](), [stable_whisper/result.py:721-747](), [stable_whisper/result.py:1341-1359](), [stable_whisper/result.py:2082-2147]()

## Summary

The data structures in stable-ts form a hierarchical system designed to represent and manipulate transcription results at multiple levels of granularity. The `WhisperResult`, `Segment`, and `WordTiming` classes each serve specific roles:

- `WhisperResult`: Overall container and high-level operations
- `Segment`: Mid-level grouping and phrase-level operations
- `WordTiming`: Individual word timing and fine-grained adjustments

These structures enable the library's core functionality of timestamp stabilization, silence suppression, and flexible output formatting. Their design allows for precise control over transcription results while maintaining intuitive access patterns.

The bidirectional references between classes and property-based attribute calculation create a flexible system that automatically keeps data consistent during modifications, while the locking mechanism preserves important structural boundaries during regrouping operations.

Sources: [stable_whisper/result.py:20-73]()

---

# Page: Word-Level Timing Extraction

# Word-Level Timing Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/timing.py](stable_whisper/timing.py)

</details>



## Purpose and Scope

This document explains how stable-ts extracts precise word-level timestamps from audio using cross-attention analysis and dynamic time warping. Word-level timing extraction is the core mechanism that enables stable-ts to provide more accurate timestamps than vanilla Whisper.

This page covers the internal algorithms and data structures used during timestamp extraction. For information about how word-level timestamps are used in alignment operations, see [Alignment System](#3.1). For configuration options that control timing extraction, see [Configuration and Options System](#2.3). For the data structures that store the extracted timestamps, see [WhisperResult and Data Model](#2.1).

## Overview

Word-level timing extraction occurs after Whisper's decoder has predicted tokens for a segment. The process analyzes the cross-attention weights between the decoder and encoder to determine precisely when each word was spoken. This is fundamentally different from Whisper's native approach, which only provides token-level timestamps at coarser granularity.

The extraction pipeline consists of four main stages:

1. **Token Splitting**: Convert token sequences into word-level token groups
2. **Cross-Attention Extraction**: Capture attention weights (QK matrices) from decoder cross-attention layers
3. **DTW Alignment**: Use dynamic time warping to find optimal alignment between text tokens and audio frames
4. **Timestamp Assignment**: Convert frame indices to time values and create `WordTiming` objects

```mermaid
graph TB
    subgraph "Input"
        SEG["segments: List[dict]<br/>text, tokens, seek"]
        MEL["mel: torch.Tensor<br/>log-mel spectrogram"]
        MODEL["model: Whisper<br/>encoder-decoder"]
    end
    
    subgraph "Token Processing"
        SPLIT["split_word_tokens()<br/>stable_whisper/timing.py"]
        TOK["text_tokens: List[int]<br/>word_tokens: List[List[int]]"]
        PADDING["gap_padding insertion<br/>' ...' between segments"]
    end
    
    subgraph "Alignment Core"
        FIND["find_alignment_stable()<br/>stable_whisper/timing.py"]
        COMPUTE_QK["_compute_qks()<br/>extract cross-attention"]
        QKS["qks: List[torch.Tensor]<br/>attention weights per layer"]
        COMPUTE_WEIGHTS["_compute_atten_weights() or<br/>_compute_atten_weights_new()"]
        WEIGHTS["weights: torch.Tensor<br/>normalized attention matrix"]
        DTW_CALL["dtw()<br/>dynamic time warping"]
        JUMP["jump_indices: np.ndarray<br/>aligned frame positions"]
    end
    
    subgraph "Output Generation"
        BOUNDARIES["word_boundaries<br/>token position boundaries"]
        TIMES["start_times, end_times<br/>frame indices / TOKENS_PER_SECOND"]
        PROBS["word_probabilities<br/>mean token probabilities"]
        WT["WordTiming objects<br/>word, tokens, start, end, probability"]
    end
    
    subgraph "Post-Processing"
        MERGE["merge_punctuations()<br/>attach punctuation to words"]
        ASSIGN["assign to segments<br/>segment['words']"]
    end
    
    SEG --> SPLIT
    SPLIT --> TOK
    SPLIT --> PADDING
    TOK --> FIND
    MEL --> FIND
    MODEL --> FIND
    
    FIND --> COMPUTE_QK
    COMPUTE_QK --> QKS
    QKS --> COMPUTE_WEIGHTS
    COMPUTE_WEIGHTS --> WEIGHTS
    WEIGHTS --> DTW_CALL
    DTW_CALL --> JUMP
    
    JUMP --> BOUNDARIES
    BOUNDARIES --> TIMES
    TIMES --> PROBS
    PROBS --> WT
    
    WT --> MERGE
    MERGE --> ASSIGN
    
    style FIND fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WT fill:#e8f4f8,stroke:#333,stroke-width:2px
    style DTW_CALL fill:#fff4e6,stroke:#333,stroke-width:2px
```

**Sources:** [stable_whisper/timing.py:411-501](), [README.md:179-180]()

## Core Data Structure

### WordTiming Class

The `WordTiming` dataclass stores the extracted timing information for a single word:

```python
@dataclass
class WordTiming:
    word: str              # The word text (including whitespace/punctuation)
    tokens: List[int]      # Token IDs that comprise this word
    start: float           # Start timestamp in seconds
    end: float             # End timestamp in seconds
    probability: float     # Mean probability of constituent tokens
```

This class is defined at [stable_whisper/timing.py:22-28]() and serves as the intermediate representation before timestamps are converted to dictionaries and stored in segment objects.

**Sources:** [stable_whisper/timing.py:22-28]()

## Entry Point: add_word_timestamps_stable

The main function `add_word_timestamps_stable` orchestrates the entire word-level timing extraction process. It is called during transcription when `word_timestamps=True` (the default).

### Function Signature

[stable_whisper/timing.py:411-429]()

Key parameters:
- `segments`: List of segment dictionaries containing tokens and text
- `model`: The Whisper model instance
- `tokenizer`: Tokenizer for encoding/decoding
- `mel`: Log-mel spectrogram of the audio
- `num_samples`: Number of audio samples
- `prepend_punctuations`: Punctuation marks to attach to following words
- `append_punctuations`: Punctuation marks to attach to preceding words
- `gap_padding`: Text inserted between segments (default: `' ...'`)
- `aligner`: Alignment algorithm - `'legacy'` or `'new'` or dict of parameters

### Processing Flow

```mermaid
graph TB
    START["add_word_timestamps_stable()"]
    INIT["Initialize: segments['words'] = []"]
    
    SPLIT_CALL["split_word_tokens()<br/>tokenize and group by words"]
    SPLIT_OUT["text_tokens: List[int]<br/>token_split: (words, word_tokens)<br/>seg_indices: List[int]"]
    
    ALIGN_CALL["find_alignment_stable()<br/>compute word timestamps"]
    ALIGN_OUT["alignment: List[WordTiming]"]
    
    POP["pop_empty_alignment()<br/>remove padding WordTimings"]
    ALT["alt_beginning_alignment<br/>padding timings for fallback"]
    
    MERGE_CALL["merge_punctuations()<br/>attach punctuation to words"]
    
    ASSIGN_LOOP["Loop: assign WordTiming to segments<br/>based on seg_indices"]
    OFFSET["Apply time_offset = segment['seek']"]
    FALLBACK["Use alt_beginning if word too short"]
    
    ADJUST["Adjust segment start/end<br/>to match first/last word"]
    
    START --> INIT
    INIT --> SPLIT_CALL
    SPLIT_CALL --> SPLIT_OUT
    SPLIT_OUT --> ALIGN_CALL
    ALIGN_CALL --> ALIGN_OUT
    ALIGN_OUT --> POP
    POP --> ALT
    ALT --> MERGE_CALL
    MERGE_CALL --> ASSIGN_LOOP
    ASSIGN_LOOP --> OFFSET
    OFFSET --> FALLBACK
    FALLBACK --> ADJUST
    
    style ALIGN_CALL fill:#fff4e6,stroke:#333,stroke-width:2px
    style SPLIT_CALL fill:#e8f4f8,stroke:#333,stroke-width:2px
```

**Sources:** [stable_whisper/timing.py:411-501]()

## Token Splitting

Before alignment can occur, the flat token sequence must be split into word-level groups. The `split_word_tokens` function handles this conversion.

### split_word_tokens Function

[stable_whisper/timing.py:344-392]()

This function processes all segments and returns:
- `tokens`: Flat list of all tokens (with padding inserted)
- `(words, word_tokens)`: Tuple of word strings and their corresponding token lists
- `seg_indices`: Maps each word to its source segment index

### Token Splitting Logic

The internal `_split_tokens` function [stable_whisper/timing.py:309-341]() implements language-aware word boundary detection:

| Language Type | Strategy |
|--------------|----------|
| `zh`, `ja`, `th`, `lo`, `my` | No space splitting - each token is a word |
| Others | Split on spaces and punctuation boundaries |

The algorithm incrementally builds words by:
1. Adding tokens one at a time to `curr_tokens`
2. Decoding to check if the result matches the prefix of remaining text
3. Determining if the decoded text should append to previous word or start new word
4. Considering punctuation-only tokens as separate words

### Gap Padding

When `gap_padding` is specified (default: `' ...'`), padding tokens are inserted between segments at [stable_whisper/timing.py:371-378](). This reduces timestamp prediction errors at segment boundaries by giving the model context that there is a gap.

The padding creates special `WordTiming` entries with `word=None` which are later removed by `pop_empty_alignment` but can serve as fallback timestamps for very short words.

**Sources:** [stable_whisper/timing.py:309-392]()

## Cross-Attention Analysis

The core of word-level timing extraction is analyzing cross-attention weights between the decoder and encoder. These attention weights reveal which audio frames the model focuses on when predicting each token.

### Computing QK Matrices

The `_compute_qks` function [stable_whisper/timing.py:41-67]() extracts raw attention weights from the model:

```mermaid
graph LR
    subgraph "Model Forward Pass"
        MEL_IN["mel: torch.Tensor<br/>[1, n_mels, n_frames]"]
        ENC["model.encoder"]
        AUDIO_FEAT["audio_features<br/>[1, n_audio_ctx, n_state]"]
        
        TOKENS_IN["tokens: torch.Tensor<br/>[1, n_tokens]"]
        DEC["model.decoder"]
        HOOKS["Forward hooks on<br/>cross_attn layers"]
        LOGITS["logits<br/>[1, n_tokens, vocab_size]"]
        
        QKS_OUT["qks: List[torch.Tensor]<br/>n_text_layer tensors<br/>[1, n_heads, n_tokens, n_audio_ctx]"]
    end
    
    subgraph "Cache Storage"
        CACHE["cache dict:<br/>audio_features<br/>qks<br/>text_token_probs"]
    end
    
    MEL_IN --> ENC
    ENC --> AUDIO_FEAT
    AUDIO_FEAT --> DEC
    TOKENS_IN --> DEC
    HOOKS -.monitors.-> DEC
    DEC --> LOGITS
    HOOKS --> QKS_OUT
    
    AUDIO_FEAT --> CACHE
    QKS_OUT --> CACHE
    LOGITS --> CACHE
    
    style HOOKS fill:#fff4e6,stroke:#333,stroke-width:2px
    style QKS_OUT fill:#e8f4f8,stroke:#333,stroke-width:2px
```

The function uses PyTorch forward hooks to intercept the outputs of each cross-attention layer's `cross_attn` module. Each captured QK matrix has shape `[batch=1, n_heads, n_text_tokens, n_audio_tokens]`, where `n_audio_tokens ≈ audio_duration * 50` (since Whisper processes 50 tokens per second).

**Sources:** [stable_whisper/timing.py:41-67]()

### Attention Weight Processing

Two algorithms are available for processing attention weights:

#### Legacy Algorithm (_compute_atten_weights)

[stable_whisper/timing.py:70-112]()

The legacy algorithm:
1. Optionally performs **dynamic head selection** if `dynamic_heads_count` is specified
2. Otherwise uses pre-defined alignment heads from `model.alignment_heads`
3. Applies QK scaling and softmax normalization
4. Standardizes weights (subtract mean, divide by std)
5. Applies median filtering to smooth the weights

**Dynamic Head Selection** [stable_whisper/timing.py:87-103]():
- Analyzes QK peaks to find which attention heads best correlate with word boundaries
- Scores heads based on distance from expected positions
- Selects top `dynamic_heads_count` heads with lowest scores
- Can iterate multiple times, using previous alignment to improve head selection

#### New Algorithm (_compute_atten_weights_new)

[stable_whisper/timing.py:115-163]()

Implements the algorithm from [arxiv.org/abs/2509.09987](https://arxiv.org/abs/2509.09987). This algorithm:
1. Concatenates attention weights from all layers/heads
2. Applies median filtering and softmax
3. Scores each head using three criteria:
   - `w_colnorm`: Column-wise norm sum (frame consistency)
   - `w_rownorm`: Row-wise norm sum (token coverage)  
   - `w_coverage`: Penalty for uneven coverage
4. Selects top `topk` heads (default: 20)
5. Normalizes and averages the selected heads

The new algorithm generally provides better alignment for challenging cases but may be slower.

**Sources:** [stable_whisper/timing.py:70-163]()

## Dynamic Time Warping Alignment

After computing attention weights, dynamic time warping (DTW) finds the optimal monotonic alignment path between text tokens and audio frames.

### The DTW Process

```mermaid
graph TB
    subgraph "Input"
        WEIGHTS["weights: torch.Tensor<br/>[n_heads, n_tokens, n_frames]<br/>or [n_tokens, n_frames] for new aligner"]
        AVG["weights.mean(dim=0)<br/>average across heads"]
        MATRIX["matrix: [n_tokens, n_frames]<br/>alignment cost matrix"]
    end
    
    subgraph "DTW Computation"
        NEG["-matrix<br/>negate for cost minimization"]
        DTW["dtw(cost_matrix)<br/>from whisper_compatibility"]
        PATH["text_indices, time_indices<br/>aligned positions"]
    end
    
    subgraph "Jump Extraction"
        DIFF["np.diff(text_indices)<br/>detect token transitions"]
        JUMPS["jumps: bool array<br/>True where text_index changes"]
        JUMP_IDX["jump_indices = time_indices[jumps]<br/>frame index for each token boundary"]
    end
    
    subgraph "Timestamp Conversion"
        BOUNDARIES["word_boundaries<br/>cumulative token counts per word"]
        SELECT["jump_times[word_boundaries]<br/>select frames for word boundaries"]
        DIVIDE["/ TOKENS_PER_SECOND<br/>convert to seconds"]
        STARTS["start_times: np.ndarray"]
        ENDS["end_times: np.ndarray"]
    end
    
    WEIGHTS --> AVG
    AVG --> MATRIX
    MATRIX --> NEG
    NEG --> DTW
    DTW --> PATH
    PATH --> DIFF
    DIFF --> JUMPS
    JUMPS --> JUMP_IDX
    JUMP_IDX --> BOUNDARIES
    BOUNDARIES --> SELECT
    SELECT --> DIVIDE
    DIVIDE --> STARTS
    DIVIDE --> ENDS
    
    style DTW fill:#fff4e6,stroke:#333,stroke-width:2px
    style JUMP_IDX fill:#e8f4f8,stroke:#333,stroke-width:2px
```

The DTW algorithm (imported from `whisper_compatibility` module) finds the minimum-cost path through the cost matrix. Because we negate the weights, high attention values become low costs, encouraging the path to follow strong attention patterns.

The resulting `jump_indices` array contains frame indices where each token boundary occurs. These are converted to word boundaries using the `word_boundaries` array computed from cumulative token counts.

**Sources:** [stable_whisper/timing.py:192-198](), [stable_whisper/timing.py:286-294]()

## find_alignment_stable Function

The `find_alignment_stable` function [stable_whisper/timing.py:202-306]() is the central coordination point that combines all the above components.

### Process Overview

| Step | Operation | Key Code |
|------|-----------|----------|
| 1 | Prepare token sequence | Add SOT, no_timestamps, text tokens, EOT |
| 2 | Parse dynamic_heads parameter | Extract count and iterations from string/bool/int |
| 3 | Create cache structure | `_new_cache()` with extra_models support |
| 4 | Iterate alignment computation | Call `_compute_jump_indices()` for each iteration |
| 5 | Convert frames to times | `jump_times = jump_indices / TOKENS_PER_SECOND` |
| 6 | Extract word boundaries | Use `word_boundaries` from token groups |
| 7 | Compute probabilities | Mean of `text_token_probs` for each word |
| 8 | Create WordTiming objects | Combine all data into list of WordTiming |

### Multi-Model Ensemble

When `extra_models` is provided [stable_whisper/timing.py:178-189](), the function:
1. Computes attention weights separately for each model
2. Concatenates weights from all models along the head dimension
3. Averages token probabilities across all models
4. Performs DTW on the combined weights

This ensemble approach can improve timing accuracy when models disagree.

**Sources:** [stable_whisper/timing.py:202-306]()

## Punctuation Merging

After alignment, the `merge_punctuations` function (from `whisper_compatibility`) attaches punctuation marks to adjacent words based on the `prepend_punctuations` and `append_punctuations` parameters.

Default values:
- `prepend_punctuations = "\"'"¿([{-"`
- `append_punctuations = "\"'.。,，!！?？:：")]}、"`

This prevents punctuation from appearing as separate words in the output and ensures natural reading flow.

**Sources:** [stable_whisper/timing.py:418-420](), [stable_whisper/timing.py:436-440](), [stable_whisper/timing.py:468]()

## Configuration and Parameters

### Alignment Algorithm Selection

The `aligner` parameter controls which processing algorithm is used:

```python
# Use legacy algorithm (default)
aligner='legacy'

# Use new algorithm with default parameters
aligner='new'

# Use new algorithm with custom parameters
aligner={'topk': 30, 'w_colnorm': 1.5, 'w_rownorm': 0.8, 'w_coverage': 0.1}

# Enable character-level splitting
aligner={'char_split': True}
```

Character-level splitting (`char_split=True`) makes the alignment operate at character granularity instead of word granularity, which can improve accuracy for languages without clear word boundaries.

**Sources:** [stable_whisper/timing.py:217](), [stable_whisper/timing.py:279-285](), [stable_whisper/timing.py:442-444]()

### Dynamic Heads Parameter

The `dynamic_heads` parameter controls runtime head selection:

```python
# Disable dynamic heads (use pre-defined alignment heads)
dynamic_heads=None

# Enable with default 6 heads, 1 iteration
dynamic_heads=True

# Specify number of heads
dynamic_heads=8

# Specify heads and iterations (format: "heads,iterations")
dynamic_heads="10,3"  # 10 heads, 3 iterations
```

More iterations allow the algorithm to refine head selection based on increasingly accurate alignments, but increase computation time proportionally.

**Sources:** [stable_whisper/timing.py:254-267]()

### Filtering Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `medfilt_width` | int | 7 | Kernel size for median filtering of attention weights |
| `qk_scale` | float | 1.0 | Scaling factor applied to QK matrices before softmax |
| `min_word_dur` | float | 0.1 | Minimum word duration; shorter words use fallback timing |
| `gap_padding` | str | `' ...'` | Text inserted between segments to indicate gaps |
| `pad_first_seg` | bool | True | Whether to add padding before first segment |

The `qk_scale` parameter can help when attention weights are too diffuse (use > 1.0) or too peaked (use < 1.0).

**Sources:** [stable_whisper/timing.py:209-210](), [stable_whisper/timing.py:276-277](), [stable_whisper/timing.py:433-434](), [stable_whisper/timing.py:425]()

## Integration with Transcription Pipeline

Word-level timing extraction is called from the main transcription functions after decoder inference completes:

```mermaid
graph TB
    TRANS["transcribe() or<br/>transcribe_minimal() or<br/>faster_transcribe()"]
    DECODE["Decoder inference<br/>produces segments with tokens"]
    CHECK{"word_timestamps<br/>parameter?"}
    CALL["add_word_timestamps_stable()"]
    SUPPRESS["Silence suppression<br/>adjust_by_silence()"]
    REGROUP["Regrouping operations<br/>split/merge segments"]
    RESULT["WhisperResult object"]
    
    TRANS --> DECODE
    DECODE --> CHECK
    CHECK -->|True| CALL
    CHECK -->|False| SUPPRESS
    CALL --> SUPPRESS
    SUPPRESS --> REGROUP
    REGROUP --> RESULT
    
    style CALL fill:#fff4e6,stroke:#333,stroke-width:2px
```

The `word_timestamps` parameter defaults to `True` in stable-ts (unlike vanilla Whisper). When disabled, segments do not have word-level data and many post-processing features become unavailable.

**Sources:** [README.md:178-181](), [README.md:319-322]()

## Advanced Features

### Fallback Timing for Short Words

When a word's duration is less than `min_word_dur` and it's the first word in a segment, the function falls back to using the timestamp from gap padding [stable_whisper/timing.py:478-483]():

```python
if (
    len(segments[i]['words']) == 0 and
    ((end - start) < min_word_dur) and
    i in alt_beginning_alignment
):
    start = alt_beginning_alignment[i].start
```

This prevents extremely short words from having unrealistically compressed timestamps.

### Cache Reuse

The cache structure [stable_whisper/timing.py:31-38]() stores:
- `audio_features`: Encoder output (reused across iterations)
- `qks`: Cross-attention weights
- `text_token_probs`: Token probability values
- `jump_indices`: DTW alignment results
- `extra_caches`: Separate caches for each extra_model

Caching encoder output and QK matrices avoids redundant computation when multiple alignment iterations are performed.

**Sources:** [stable_whisper/timing.py:31-38](), [stable_whisper/timing.py:286]()

### Iterative Refinement

When `dynamic_heads` includes an iteration count, the alignment process runs multiple times [stable_whisper/timing.py:287-288]():

```python
for _ in range(dynamic_iterations or 1):
    _compute_jump_indices(cache=cache, new=new, **kwargs)
```

Each iteration uses the previous alignment (stored in `cache['jump_indices']`) to improve head selection. The `_compute_atten_weights` function uses previous jumps to calculate expected peak positions [stable_whisper/timing.py:96-99]().

**Sources:** [stable_whisper/timing.py:287-288](), [stable_whisper/timing.py:94-103]()

---

# Page: Configuration and Options System

# Configuration and Options System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/non_whisper/alignment.py](stable_whisper/non_whisper/alignment.py)
- [stable_whisper/options.py](stable_whisper/options.py)

</details>



This document describes the hierarchical configuration system used throughout stable-ts to control transcription, alignment, preprocessing, and postprocessing behavior. The options system provides a structured way to pass parameters through the various processing stages while maintaining type safety and clear separation of concerns.

For information about how these options are used during transcription, see [Transcription and Alignment](#3). For details on the data structures that result from transcription, see [WhisperResult and Data Model](#2.1).

## Overview

The configuration system is built around a hierarchy of option classes that aggregate related parameters. All options ultimately flow through the `AllOptions` class, which serves as the top-level container. This design allows options to be passed as dictionaries from user code, validated, and then distributed to the appropriate processing components.

### Options Class Hierarchy

```mermaid
graph TB
    AllOptions["AllOptions<br/>(stable_whisper/options.py)"]
    BasicOptions["BasicOptions<br/>Base class"]
    
    ProgressOptions["ProgressOptions<br/>verbose, progress_callback"]
    PreprocessingOptions["PreprocessingOptions<br/>denoiser, only_voice_freq, stream"]
    SilenceOptions["SilenceOptions<br/>vad, q_levels, k_size"]
    PostprocessingOptions["PostprocessingOptions<br/>regroup, suppress_silence, min_word_dur"]
    AlignmentOptions["AlignmentOptions<br/>gap_padding, presplit, dynamic_heads"]
    
    BasicOptions --> AllOptions
    AllOptions --> ProgressOptions
    AllOptions --> PreprocessingOptions
    AllOptions --> SilenceOptions
    AllOptions --> PostprocessingOptions
    AllOptions --> AlignmentOptions
    
    Aligner["Aligner class<br/>(alignment.py:58)"]
    AudioLoader["AudioLoader<br/>(audio processing)"]
    NonSpeechPredictor["NonSpeechPredictor<br/>(stabilization)"]
    WhisperResult["WhisperResult<br/>(result manipulation)"]
    
    AllOptions -.instantiated by.-> Aligner
    ProgressOptions -.used by.-> Aligner
    PreprocessingOptions -.used by.-> AudioLoader
    SilenceOptions -.used by.-> NonSpeechPredictor
    PostprocessingOptions -.used by.-> WhisperResult
    AlignmentOptions -.used by.-> Aligner
```

Sources: [stable_whisper/options.py:1-174](), [stable_whisper/non_whisper/alignment.py:58-230]()

## AllOptions Class

The `AllOptions` class is the primary entry point for the options system. It accepts a dictionary of keyword arguments and distributes them to the appropriate sub-option classes.

**Key responsibilities:**
- Accept and validate all user-provided options
- Instantiate sub-option objects (progress, pre, post, silence, align)
- Raise errors for unrecognized options
- Provide a unified interface for updating options

**Constructor parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `options` | dict | required | Dictionary of all options to process |
| `progress` | bool | True | Whether to create ProgressOptions |
| `pre` | bool | True | Whether to create PreprocessingOptions |
| `post` | bool | True | Whether to create PostprocessingOptions |
| `silence` | bool | True | Whether to create SilenceOptions |
| `align` | bool | True | Whether to create AlignmentOptions |
| `vanilla_align` | bool | False | Whether to use vanilla alignment mode |

The class extracts known options from the input dictionary and raises `TypeError` for any remaining unrecognized options via `raise_extras()`.

Sources: [stable_whisper/options.py:46-102]()

## ProgressOptions

Controls progress display and callback mechanisms during processing operations.

```mermaid
graph LR
    ProgressOptions["ProgressOptions"]
    
    verbose["verbose: Optional[bool]<br/>default: False"]
    progress_callback["progress_callback: Callable<br/>default: None"]
    
    ProgressOptions --> verbose
    ProgressOptions --> progress_callback
    
    tqdm["tqdm progress bar<br/>(alignment.py:286)"]
    callback_invocation["progress_callback invocation<br/>(alignment.py:1032)"]
    
    verbose -.controls.-> tqdm
    progress_callback -.invoked by.-> callback_invocation
```

**Options:**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `verbose` | Optional[bool] | False | Controls console output. `True` shows all details, `False` shows progress bar, `None` shows nothing |
| `progress_callback` | Callable | None | Function called when progress updates. Takes two float arguments: (seconds_transcribed, total_duration) |

**Usage context:**
- `verbose is not False` disables tqdm progress bars [stable_whisper/non_whisper/alignment.py:289]()
- `progress_callback` is invoked in `_update_pbar()` method [stable_whisper/non_whisper/alignment.py:1031-1032]()

Sources: [stable_whisper/options.py:104-112]()

## PreprocessingOptions

Controls audio preprocessing before transcription or alignment, including denoising and frequency filtering.

**Options:**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `denoiser` | Optional[str] | None | Name of denoiser to use. See `SUPPORTED_DENOISERS` for available options (e.g., 'demucs', 'dfnet', 'noisereduce') |
| `denoiser_options` | Optional[dict] | None | Dictionary of options to pass to the denoiser |
| `only_voice_freq` | bool | False | Whether to apply bandpass filter (200-5000 Hz) where most human speech occurs |
| `stream` | Optional[bool] | None | Whether to load audio in 30-second chunks. If `None`, automatically set to `True` for file paths/URLs, `False` for arrays |
| `only_ffmpeg` | bool | False | Whether to use only FFmpeg (not yt-dlp) for URL processing |

**Preprocessing pipeline:**

```mermaid
graph LR
    AudioInput["Audio Input"]
    Denoiser["Denoiser<br/>(if specified)"]
    VoiceFreq["Voice Frequency Filter<br/>(if only_voice_freq=True)"]
    AudioLoader["AudioLoader"]
    
    AudioInput --> AudioLoader
    AudioLoader --> Denoiser
    Denoiser --> VoiceFreq
    VoiceFreq --> ProcessedAudio["Processed Audio"]
    
    denoiser_option["denoiser option"]
    denoiser_options_dict["denoiser_options"]
    only_voice_freq_option["only_voice_freq"]
    
    denoiser_option -.configures.-> Denoiser
    denoiser_options_dict -.configures.-> Denoiser
    only_voice_freq_option -.configures.-> VoiceFreq
```

Sources: [stable_whisper/options.py:114-125](), [stable_whisper/non_whisper/alignment.py:596-624]()

## SilenceOptions

Controls silence detection parameters used for timestamp adjustment and suppression.

**Options:**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `q_levels` | int | 20 | Quantization levels for non-VAD silence detection. Lower values increase the volume threshold for marking audio as silent. Ignored if `vad=True` |
| `k_size` | int | 5 | Kernel size for average-pooling waveform in non-VAD mode. Recommended values: 3 or 5. Higher values reduce silence detection sensitivity. Ignored if `vad=True` |
| `vad` | Union[bool, dict] | False | Whether to use Silero VAD. Pass `True` to enable with defaults, or pass a dict with VAD initialization arguments |
| `vad_threshold` | float | 0.35 | Speech detection threshold for Silero VAD (range: 0.0-1.0). Lower values reduce false positives for silence |

**VAD vs Non-VAD modes:**

```mermaid
graph TB
    SilenceDetection["Silence Detection"]
    
    VAD_Check{{"vad option"}}
    SilenceDetection --> VAD_Check
    
    VAD_Mode["Silero VAD Mode"]
    NonVAD_Mode["Non-VAD Mode"]
    
    VAD_Check -->|"True or dict"| VAD_Mode
    VAD_Check -->|"False"| NonVAD_Mode
    
    VAD_Neural["Neural network detection<br/>vad_threshold controls sensitivity"]
    VAD_Mode --> VAD_Neural
    
    NonVAD_Quant["Audio quantization<br/>q_levels controls threshold"]
    NonVAD_Pool["Average pooling<br/>k_size controls kernel"]
    NonVAD_Mode --> NonVAD_Quant
    NonVAD_Quant --> NonVAD_Pool
    
    NonSpeechPredictor["NonSpeechPredictor<br/>(alignment.py:627)"]
    VAD_Neural -.instantiated in.-> NonSpeechPredictor
    NonVAD_Pool -.instantiated in.-> NonSpeechPredictor
```

**Relationship to timestamp suppression:**
- Detected silence regions are stored as `nonspeech_timings` [stable_whisper/non_whisper/alignment.py:365]()
- Used by `suppress_silence()` to adjust word timestamps [stable_whisper/non_whisper/alignment.py:1008-1023]()
- Can be visualized using visualization methods (see [Output Generation](#6))

Sources: [stable_whisper/options.py:127-137](), [stable_whisper/non_whisper/alignment.py:625-642]()

## PostprocessingOptions

Controls timestamp adjustment, silence suppression, and regrouping after initial timestamp extraction.

**Options:**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `regroup` | Union[bool, str] | True | Regrouping algorithm string or `True` for default ('da'). `False` disables regrouping. See [WhisperResult and Data Model](#2.1) for regroup syntax |
| `suppress_silence` | bool | True | Whether to adjust timestamps based on detected silence |
| `suppress_word_ts` | bool | True | Whether to adjust word-level timestamps. Only effective if `suppress_silence=True` |
| `use_word_position` | bool | True | Whether to use word position (first/last) in segment to determine which timestamp (start/end) to preserve during adjustments |
| `min_word_dur` | Optional[float] | None | Minimum word duration in seconds. Uses default from `stable_whisper.default.DEFAULT_VALUES` if `None` |
| `min_silence_dur` | Optional[float] | None | Minimum silence duration in seconds for suppression |
| `nonspeech_error` | float | 0.1 | Relative error tolerance (0.0-1.0) for nonspeech sections appearing within words |
| `prepend_punctuations` | Optional[str] | None | Punctuation marks to prepend to next word (e.g., opening quotes). Uses defaults if `None` |
| `append_punctuations` | Optional[str] | None | Punctuation marks to append to previous word (e.g., periods, commas). Uses defaults if `None` |

**Postprocessing flow:**

```mermaid
graph TB
    WordTimings["Word Timestamps<br/>(from alignment)"]
    
    SuppressCheck{{"suppress_silence?"}}
    WordTimings --> SuppressCheck
    
    AdjustTimestamps["Adjust Timestamps<br/>(suppress_silence method)"]
    SuppressCheck -->|True| AdjustTimestamps
    
    WordLevelCheck{{"suppress_word_ts?"}}
    AdjustTimestamps --> WordLevelCheck
    
    AdjustWords["Adjust Word Timestamps<br/>(use_word_position)"]
    WordLevelCheck -->|True| AdjustWords
    
    RegroupCheck{{"regroup?"}}
    SuppressCheck -->|False| RegroupCheck
    WordLevelCheck -->|False| RegroupCheck
    AdjustWords --> RegroupCheck
    
    ApplyRegroup["Apply Regrouping Algorithm<br/>(result.regroup)"]
    RegroupCheck -->|"True or string"| ApplyRegroup
    
    FinalResult["Final WhisperResult"]
    RegroupCheck -->|False| FinalResult
    ApplyRegroup --> FinalResult
    
    min_word_dur["min_word_dur"]
    min_silence_dur["min_silence_dur"]
    nonspeech_error["nonspeech_error"]
    use_word_position["use_word_position"]
    
    min_word_dur -.constrains.-> AdjustTimestamps
    min_silence_dur -.constrains.-> AdjustTimestamps
    nonspeech_error -.constrains.-> AdjustTimestamps
    use_word_position -.controls.-> AdjustWords
```

**Punctuation handling:**
The `prepend_punctuations` and `append_punctuations` options control how punctuation marks are merged with adjacent words during tokenization. This affects word boundaries in the final output.

- Default prepend: opening quotes, parentheses, etc.
- Default append: periods, commas, closing quotes, etc.
- Retrieved via `get_prepend_punctuations()` and `get_append_punctuations()` [stable_whisper/non_whisper/alignment.py:212-214]()

Sources: [stable_whisper/options.py:139-154](), [stable_whisper/non_whisper/alignment.py:1008-1023]()

## AlignmentOptions

Controls parameters specific to word-level alignment operations, including text preprocessing and attention head selection.

**Options:**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `split_callback` | Callable | None | Custom callback for grouping tokens with words. Takes (tokens, tokenizer) and returns (words, nested_token_lists) |
| `gap_padding` | Optional[str] | ' ...' | Text prepended to segments during alignment to reduce early timestamp predictions. Only used if `presplit=True` |
| `presplit` | Union[bool, List[str]] | True | List of ending punctuation for pre-splitting text. `True` uses `append_punctuations` defaults |
| `extra_models` | Optional[list] | None | List of additional Whisper models for ensemble word-timestamp computation. **Vanilla Whisper only** |
| `dynamic_heads` | Optional[Union[bool, int, str]] | None | Enable dynamic attention head selection. `True` uses 6 heads, int specifies count, string format "heads,iterations" (e.g., "8,3"). **Vanilla Whisper only** |
| `aligner` | Union[str, dict] | 'legacy' | Alignment algorithm: 'legacy' or 'new'. Dict specifies kwargs for 'new' algorithm |

**Alignment configuration flow:**

```mermaid
graph TB
    AlignmentOptions["AlignmentOptions"]
    
    VanillaCheck{{"Model type?"}}
    AlignmentOptions --> VanillaCheck
    
    VanillaFeatures["Vanilla Features Available"]
    NonVanillaFeatures["Non-Vanilla Features"]
    
    VanillaCheck -->|"Vanilla Whisper"| VanillaFeatures
    VanillaCheck -->|"Faster/HF/MLX"| NonVanillaFeatures
    
    ExtraModels["extra_models<br/>Ensemble alignment"]
    DynamicHeads["dynamic_heads<br/>Runtime head optimization"]
    
    VanillaFeatures --> ExtraModels
    VanillaFeatures --> DynamicHeads
    
    Warning["Warnings issued<br/>(options.py:170-173)"]
    NonVanillaFeatures --> Warning
    
    GapPadding["gap_padding<br/>Segment preprocessing"]
    Presplit["presplit<br/>Text segmentation"]
    Aligner["aligner<br/>Algorithm selection"]
    
    AlignmentOptions --> GapPadding
    AlignmentOptions --> Presplit
    AlignmentOptions --> Aligner
    
    PadSegments["pad_segment_word_tokens<br/>(alignment.py:1098)"]
    GapPadding -.used by.-> PadSegments
```

**Gap padding mechanism:**
When `presplit=True`, the `gap_padding` string is prepended to each segment before alignment. This helps the model avoid predicting timestamps earlier than the first actual utterance, as the padding tokens absorb the pre-speech audio.

Example: With `gap_padding=' ...'`, a segment "Hello world" becomes " ...Hello world" during alignment, then the padding tokens are removed from the final output.

**Dynamic heads:**
The `dynamic_heads` option enables runtime optimization of which attention heads to use for timestamp extraction. Instead of using predefined heads, the system tests different head combinations and selects the best performers. Format: `"num_heads,num_iterations"` (e.g., `"8,3"` tests 8 heads over 3 iterations).

**Non-vanilla limitations:**
The `to_non_vanilla()` method [stable_whisper/options.py:169-173]() issues warnings if `extra_models` or `dynamic_heads` are specified for non-vanilla models (Faster-Whisper, Hugging Face, MLX), as these features rely on vanilla Whisper's internal architecture.

Sources: [stable_whisper/options.py:156-174](), [stable_whisper/non_whisper/alignment.py:58-196]()

## Options Flow Through System Components

The following diagram illustrates how options are distributed from user input through the `AllOptions` class to various system components:

```mermaid
graph TB
    UserCode["User Code<br/>transcribe/align call"]
    KwargsDict["**kwargs dictionary"]
    
    UserCode --> KwargsDict
    
    AllOptionsInit["AllOptions.__init__<br/>(options.py:48)"]
    KwargsDict --> AllOptionsInit
    
    ProgressOpts["ProgressOptions<br/>verbose, progress_callback"]
    PreOpts["PreprocessingOptions<br/>denoiser, only_voice_freq"]
    SilenceOpts["SilenceOptions<br/>vad, q_levels, k_size"]
    PostOpts["PostprocessingOptions<br/>regroup, suppress_silence"]
    AlignOpts["AlignmentOptions<br/>gap_padding, dynamic_heads"]
    
    AllOptionsInit --> ProgressOpts
    AllOptionsInit --> PreOpts
    AllOptionsInit --> SilenceOpts
    AllOptionsInit --> PostOpts
    AllOptionsInit --> AlignOpts
    
    AlignerClass["Aligner<br/>(alignment.py:200)"]
    AllOptionsInit -.stored in.-> AlignerClass
    
    LoadAudio["_load_audio<br/>(alignment.py:596)"]
    LoadNonSpeech["_load_nonspeech_detector<br/>(alignment.py:625)"]
    SuppressSilence["_suppress_silence<br/>(alignment.py:1008)"]
    UpdatePbar["_update_pbar<br/>(alignment.py:1024)"]
    
    PreOpts -.used by.-> LoadAudio
    SilenceOpts -.used by.-> LoadNonSpeech
    PostOpts -.used by.-> SuppressSilence
    ProgressOpts -.used by.-> UpdatePbar
    
    AudioLoaderClass["AudioLoader<br/>(audio module)"]
    NonSpeechClass["NonSpeechPredictor<br/>(stabilization module)"]
    
    LoadAudio --> AudioLoaderClass
    LoadNonSpeech --> NonSpeechClass
    
    PreOpts -.passed to.-> AudioLoaderClass
    SilenceOpts -.passed to.-> NonSpeechClass
```

**Initialization sequence:**

1. User calls `transcribe()`, `align()`, or `align_words()` with keyword arguments
2. Function creates `AllOptions` instance, passing all kwargs [stable_whisper/non_whisper/alignment.py:200]()
3. `AllOptions.__init__()` distributes options to sub-option objects
4. Remaining unrecognized options trigger `raise_extras()` with `TypeError`
5. `Aligner` instance stores the `AllOptions` object as `self.options`
6. During processing, components access relevant options via `self.options.progress`, `self.options.pre`, etc.

Sources: [stable_whisper/options.py:46-102](), [stable_whisper/non_whisper/alignment.py:60-230]()

## Option Defaults and Special Values

Several options have special default handling through the `stable_whisper.default` module:

**Default value functions:**

```mermaid
graph LR
    DefaultModule["stable_whisper.default<br/>DEFAULT_VALUES"]
    
    GetMinWordDur["get_min_word_dur"]
    GetPrependPunct["get_prepend_punctuations"]
    GetAppendPunct["get_append_punctuations"]
    
    DefaultModule --> GetMinWordDur
    DefaultModule --> GetPrependPunct
    DefaultModule --> GetAppendPunct
    
    MinWordDurUsage["min_word_dur=None<br/>→ uses default"]
    PrependUsage["prepend_punctuations=None<br/>→ uses default"]
    AppendUsage["append_punctuations=None<br/>→ uses default"]
    
    GetMinWordDur -.resolves.-> MinWordDurUsage
    GetPrependPunct -.resolves.-> PrependUsage
    GetAppendPunct -.resolves.-> AppendUsage
    
    Aligner["Aligner initialization<br/>(alignment.py:215-216)"]
    MinWordDurUsage --> Aligner
    PrependUsage --> Aligner
    AppendUsage --> Aligner
```

**Special value handling:**

| Option | None Behavior | Special Values |
|--------|---------------|----------------|
| `min_word_dur` | Uses `DEFAULT_VALUES` constant | Floating point seconds |
| `prepend_punctuations` | Uses default set (opening quotes, brackets) | Custom string of characters |
| `append_punctuations` | Uses default set (periods, commas, closing quotes) | Custom string of characters |
| `vad` | Disabled | `True` for defaults, `dict` for custom args |
| `stream` | Auto-detect based on audio type | Explicitly `True`/`False` |
| `verbose` | No output | `True` for details, `False` for progress bar |

**Validation and constraints:**

- `failure_threshold`: Must be between 0 and 1 [stable_whisper/non_whisper/alignment.py:197-198]()
- `max_segment_length`: If string, must end with 's' (e.g., '30s') [stable_whisper/non_whisper/alignment.py:202-205]()
- `vad_threshold`: Float between 0.0 and 1.0 for speech detection sensitivity
- `nonspeech_error`: Float between 0.0 and 1.0 for relative error tolerance

Sources: [stable_whisper/non_whisper/alignment.py:212-216](), [stable_whisper/options.py:1-174]()

## Using Options in Practice

**Example 1: Basic transcription with custom options**

```python
import stable_whisper

model = stable_whisper.load_model('base')

# Options passed as keyword arguments
result = model.transcribe(
    'audio.mp3',
    vad=True,                    # SilenceOptions
    vad_threshold=0.4,           # SilenceOptions
    denoiser='demucs',           # PreprocessingOptions
    only_voice_freq=True,        # PreprocessingOptions
    regroup='da',                # PostprocessingOptions
    suppress_silence=True,       # PostprocessingOptions
    min_word_dur=0.2,           # PostprocessingOptions
    verbose=True                 # ProgressOptions
)
```

**Example 2: Alignment with explicit option objects**

```python
from stable_whisper.options import AllOptions

# Create option objects directly (advanced usage)
options_dict = {
    'vad': {'threshold': 0.4},
    'gap_padding': ' [PAUSE]',
    'presplit': ['.', '!', '?'],
    'suppress_word_ts': True,
    'min_word_dur': 0.15
}

# AllOptions processes the dictionary
all_options = AllOptions(options_dict)

# Access sub-options
print(all_options.silence.vad)           # {'threshold': 0.4}
print(all_options.align.gap_padding)     # ' [PAUSE]'
print(all_options.post.min_word_dur)     # 0.15
```

**Example 3: Options with callbacks**

```python
def progress_callback(seconds_processed, total_duration):
    percent = (seconds_processed / total_duration) * 100
    print(f"Progress: {percent:.1f}%")

result = model.transcribe(
    'audio.mp3',
    progress_callback=progress_callback,  # ProgressOptions
    verbose=False                          # Show progress bar + callback
)
```

**Example 4: Alignment-specific options**

```python
# For vanilla Whisper models - enable dynamic heads
result = model.align(
    'audio.mp3',
    text='The quick brown fox',
    dynamic_heads='8,3',      # AlignmentOptions: 8 heads, 3 iterations
    gap_padding=' ...',       # AlignmentOptions: padding string
    presplit=True,            # AlignmentOptions: pre-split by punctuation
    fast_mode=True            # Alignment algorithm parameter
)
```

**Example 5: Disabling post-processing**

```python
# Minimal post-processing for raw timestamps
result = model.transcribe(
    'audio.mp3',
    suppress_silence=False,   # Disable timestamp adjustment
    regroup=False,            # Disable segment regrouping
    word_timestamps=True      # Still extract word timestamps
)
```

Sources: [README.md:140-297](), [stable_whisper/non_whisper/alignment.py:252-394]()

## BasicOptions Base Class

All option classes inherit from `BasicOptions`, which provides common functionality:

**Key methods:**

| Method | Description |
|--------|-------------|
| `pop()` | Returns tuple of (self, remaining_kwargs). Extracts processed options and returns leftover kwargs |
| `raise_extras()` | Raises `TypeError` if `_kwargs` contains unrecognized options |
| `dict()` | Returns dictionary representation of options (excluding `_kwargs`) |
| `update(options)` | Updates option values from dictionary, removing recognized keys |
| `_has_obj(key)` | Checks if `_kwargs` contains a pre-constructed option object and merges it |
| `_pop(key, default)` | Pops key from `_kwargs` with default value |

**Design pattern:**

The `BasicOptions` class implements a builder-like pattern where:
1. All unknown kwargs are stored in `_kwargs` dictionary
2. Each option class pops its known keys from `_kwargs`
3. Remaining keys after all option classes process indicate errors
4. This ensures no option is silently ignored

Example flow:
```python
# User passes mixed options
kwargs = {
    'verbose': True,          # For ProgressOptions
    'vad': True,              # For SilenceOptions
    'unknown_option': 123     # Unrecognized
}

# AllOptions distributes to sub-options
all_opts = AllOptions(kwargs)
# ProgressOptions pops 'verbose'
# SilenceOptions pops 'vad'
# 'unknown_option' remains in _kwargs

# raise_extras() detects the leftover
all_opts.raise_extras()  # TypeError: got unexpected keyword argument(s): unknown_option
```

Sources: [stable_whisper/options.py:5-44]()

---

# Page: Transcription and Alignment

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

# Page: Alignment System

# Alignment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/alignment.py](stable_whisper/alignment.py)
- [stable_whisper/non_whisper/alignment.py](stable_whisper/non_whisper/alignment.py)
- [stable_whisper/options.py](stable_whisper/options.py)

</details>



## Purpose and Scope

The Alignment System provides word-level timestamp alignment of text with audio. It enables precise synchronization between transcribed text and audio by computing start/end timestamps for each word. This system operates independently of transcription, making it faster than full re-transcription when text is already known.

The system supports two primary use cases:
- **Full Alignment** (`align`): Aligns arbitrary text with audio, discovering segment boundaries automatically
- **Confined Alignment** (`align_words`): Re-aligns words within pre-defined segment boundaries

For refinement of existing timestamps through audio muting, see [Timestamp Refinement](#3.2). For silence detection used to adjust timestamps, see [Stabilization and Silence Detection](#3.3).

Sources: [stable_whisper/alignment.py:27-175](), [stable_whisper/non_whisper/alignment.py:58-230](), [README.md:871-900]()

---

## Entry Points and API

### align() Function

The `align()` function aligns plain text or tokens with audio at word-level. It is the primary interface for full audio-text alignment.

**Function Signature**: [stable_whisper/alignment.py:27-44]()

```python
def align(
    model: "Whisper",
    audio: Union[str, np.ndarray, torch.Tensor, bytes, AudioLoader],
    text: Union[str, List[int], WhisperResult],
    language: str = None,
    *,
    tokenizer: "Tokenizer" = None,
    token_step: int = 100,
    original_split: bool = False,
    word_dur_factor: Optional[float] = 2.0,
    max_word_dur: Optional[float] = 3.0,
    nonspeech_skip: Optional[float] = 5.0,
    fast_mode: bool = False,
    failure_threshold: Optional[float] = None,
    **options
) -> Union[WhisperResult, None]
```

**Key Parameters**:
- `token_step`: Maximum tokens per alignment pass (default 100). Higher values reduce misalignment chance but increase memory usage.
- `word_dur_factor`: Multiplier for computing local maximum word duration (default 2.0)
- `max_word_dur`: Global maximum word duration in seconds (default 3.0)
- `fast_mode`: Skip fallback re-alignment using duration limits
- `failure_threshold`: Abort when zero-duration word percentage exceeds threshold

The function internally creates an `Aligner` instance and calls its `align()` method.

Sources: [stable_whisper/alignment.py:27-216](), [README.md:904-1039]()

---

### align_words() Function

The `align_words()` function is a faster variant that confines alignment to pre-defined segment boundaries. This eliminates fallback mechanisms, making it drastically faster than `align()` when segment timestamps are accurate.

**Function Signature**: [stable_whisper/alignment.py:219-230]()

```python
def align_words(
    model: "Whisper",
    audio: Union[str, np.ndarray, torch.Tensor, bytes, AudioLoader],
    result: Union[WhisperResult, List[dict]],
    language: str = None,
    *,
    tokenizer: "Tokenizer" = None,
    normalize_text: bool = True,
    inplace: bool = True,
    **options
) -> WhisperResult
```

**Key Differences from `align()`**:
- Input is `result` (existing segments) instead of raw text
- No fallback mechanisms (no `word_dur_factor`, `max_word_dur`, `fast_mode`, `failure_threshold`)
- Each segment is processed independently within its [start, end] range
- `inplace` parameter controls whether to modify the input `WhisperResult` object

Sources: [stable_whisper/alignment.py:219-368](), [README.md:892-900]()

---

## Aligner Class Architecture

The `Aligner` class orchestrates the alignment process. It manages audio loading, text tokenization, timestamp computation, and quality control.

### Class Structure

```mermaid
graph TB
    subgraph "Aligner Class"
        ALIGN_METHOD["align() method"]
        ALIGN_WORDS_METHOD["align_words() method"]
        
        subgraph "Input Processing"
            LOAD_TEXT["_load_text()"]
            LOAD_AUDIO["_load_audio()"]
            LOAD_NS["_load_nonspeech_detector()"]
            LOAD_RESULT["_load_result()"]
        end
        
        subgraph "Core Alignment"
            GET_CURR["_get_curr_words()"]
            COMPUTE_TS["_compute_timestamps()"]
            SKIP_NS["_skip_nonspeech()"]
        end
        
        subgraph "Quality Control"
            FALLBACK["_fallback()"]
            REDO["_redo_words()"]
            FIX_TEMP["_fix_temp_words()"]
        end
        
        subgraph "Output Processing"
            SUPPRESS["_suppress_silence()"]
            UPDATE_PBAR["_update_pbar()"]
        end
        
        ALIGN_METHOD --> LOAD_TEXT
        ALIGN_METHOD --> LOAD_AUDIO
        ALIGN_METHOD --> LOAD_NS
        ALIGN_METHOD --> GET_CURR
        ALIGN_METHOD --> SKIP_NS
        ALIGN_METHOD --> COMPUTE_TS
        ALIGN_METHOD --> FALLBACK
        ALIGN_METHOD --> SUPPRESS
        
        ALIGN_WORDS_METHOD --> LOAD_RESULT
        ALIGN_WORDS_METHOD --> LOAD_AUDIO
        ALIGN_WORDS_METHOD --> LOAD_NS
        ALIGN_WORDS_METHOD --> COMPUTE_TS
        ALIGN_WORDS_METHOD --> SUPPRESS
        
        FALLBACK --> REDO
        REDO --> FIX_TEMP
    end
    
    subgraph "External Dependencies"
        INFERENCE["inference_func"]
        AUDIO_LOADER["AudioLoader"]
        NSP["NonSpeechPredictor"]
    end
    
    COMPUTE_TS --> INFERENCE
    LOAD_AUDIO --> AUDIO_LOADER
    LOAD_NS --> NSP
    SKIP_NS --> NSP
```

Sources: [stable_whisper/non_whisper/alignment.py:58-1033]()

---

### Key Instance Variables

The `Aligner` class maintains state across alignment iterations:

| Variable | Type | Purpose |
|----------|------|---------|
| `inference_func` | Callable | Model-specific timestamp computation function |
| `decode` / `encode` | Callable | Token ↔ text conversion functions |
| `_all_word_tokens` | List[WordToken] | Remaining words to align |
| `_curr_words` | List[BasicWordTiming] | Words aligned in current iteration |
| `_temp_data` | AlignmentTmpData | Temporary data for fallback logic |
| `_seek_sample` | int | Current position in audio (samples) |
| `_time_offset` | float | Current position in audio (seconds) |
| `audio_loader` | AudioLoader | Manages audio chunk loading |
| `nonspeech_predictor` | NonSpeechPredictor | Detects silence regions |

Sources: [stable_whisper/non_whisper/alignment.py:231-250]()

---

### Data Structures

#### BasicWordTiming

Represents a word with its computed timestamps:

```python
@dataclass
class BasicWordTiming:
    word: str
    start: float
    end: float
    tokens: List[int]
    probability: float
```

Sources: [stable_whisper/non_whisper/alignment.py:19-26]()

---

#### WordToken

Represents a word before timestamp computation:

```python
@dataclass
class WordToken:
    word: str
    tokens: List[int]
    is_padding: bool = False
```

The `is_padding` field marks padding tokens (e.g., " ...") added via `gap_padding` parameter. Padding tokens are used during alignment but excluded from final output.

Sources: [stable_whisper/non_whisper/alignment.py:40-56]()

---

#### AlignmentTmpData

Stores temporary state for fallback re-alignment:

```python
@dataclass
class AlignmentTmpData:
    word: Optional[BasicWordTiming] = None
    extra_words: Optional[List[BasicWordTiming]] = None
    mask: Optional[torch.Tensor] = None
    offset: Optional[float] = None
```

Used to cache previous alignment results when re-aligning words with adjusted parameters.

Sources: [stable_whisper/non_whisper/alignment.py:28-37]()

---

## Word Tokenization Process

Before timestamp computation, text must be split into word-level tokens. This process handles language-specific segmentation and punctuation merging.

### Tokenization Pipeline

```mermaid
graph LR
    TEXT["Input Text/Tokens"]
    ENCODE["encode()"]
    TOKENS["Token List"]
    SPLIT["tokens_to_word_tokens()"]
    WORD_TOKENS["List[WordToken]"]
    MERGE["merge_punctuations()"]
    FINAL["Final Word Tokens"]
    
    TEXT --> ENCODE
    ENCODE --> TOKENS
    TOKENS --> SPLIT
    SPLIT --> WORD_TOKENS
    WORD_TOKENS --> MERGE
    MERGE --> FINAL
```

Sources: [stable_whisper/non_whisper/alignment.py:1065-1095]()

---

### tokens_to_word_tokens()

Converts token sequence to word-level tokens. The function builds words by iteratively decoding tokens and checking if the decoded text matches the original.

**Algorithm**: [stable_whisper/non_whisper/alignment.py:1065-1095]()

1. Decode all tokens to get full text
2. For each token:
   - Append to `curr_tokens`
   - Decode `curr_tokens`
   - If decoded text matches start of remaining full text:
     - If not starting with space and previous word exists → append to previous word
     - Otherwise → create new `WordToken`
3. Call `merge_punctuations()` to handle punctuation attachment

**Language Handling**: The `split_by_space` parameter controls word boundaries:
- `True` for space-delimited languages (English, Spanish, etc.)
- `False` for character-based languages (Chinese, Japanese, Thai, Lao, Myanmar)

Sources: [stable_whisper/non_whisper/alignment.py:1065-1095](), [stable_whisper/alignment.py:190]()

---

### merge_punctuations()

Attaches punctuation to adjacent words according to language conventions:

**Prepend Punctuations**: Characters that should attach to the following word (e.g., "¿", "¡", opening quotes)

**Append Punctuations**: Characters that should attach to the preceding word (e.g., ".", ",", "!", "?", closing quotes)

**Algorithm**: [stable_whisper/non_whisper/alignment.py:1035-1063]()

1. Iterate backwards through word tokens
2. If word starts with space and is pure prepend punctuation → move to next word
3. If word is pure append punctuation → move to previous word

Sources: [stable_whisper/non_whisper/alignment.py:1035-1063]()

---

### Gap Padding

The `gap_padding` parameter (default `" ..."`) prepends padding to segment boundaries. This reduces timestamp prediction before the first utterance.

**Padding Application**: [stable_whisper/non_whisper/alignment.py:1098-1128]()

```mermaid
graph LR
    SEG1["Segment 1 Words"]
    SEG2["Segment 2 Words"]
    PAD1["WordToken(' ...', [...], is_padding=True)"]
    PAD2["WordToken(' ...', [...], is_padding=True)"]
    
    PAD1 --> SEG1
    PAD2 --> SEG2
    
    SEG1 --> FLAT["Flattened for Inference"]
    SEG2 --> FLAT
```

Padding tokens are:
1. Inserted at segment boundaries
2. Passed to `inference_func` for context
3. Filtered from final output (marked with `is_padding=True`)

Sources: [stable_whisper/non_whisper/alignment.py:1098-1128](), [README.md:1003-1006]()

---

## Timestamp Computation Flow

The core alignment logic computes timestamps by calling model-specific inference functions on audio segments.

### Main Loop (align method)

```mermaid
graph TD
    START["Start"]
    CHECK_WORDS{"_all_word_tokens empty?"}
    LOAD_CHUNK["audio_segment = audio_loader.next_chunk()"]
    CHECK_AUDIO{"audio_segment is None?"}
    PREDICT_NS["nonspeech_predictor.predict()"]
    SKIP_NS["_skip_nonspeech()"]
    CHECK_SKIP{"audio_segment is None?"}
    GET_WORDS["_get_curr_words()"]
    COMPUTE["_compute_timestamps()"]
    FALLBACK["_fallback()"]
    APPEND["Append _curr_words to result"]
    CHECK_FAIL{"failure_count > max_fail?"}
    END["Return WhisperResult"]
    
    START --> CHECK_WORDS
    CHECK_WORDS -->|No| LOAD_CHUNK
    CHECK_WORDS -->|Yes| END
    LOAD_CHUNK --> CHECK_AUDIO
    CHECK_AUDIO -->|Yes| END
    CHECK_AUDIO -->|No| PREDICT_NS
    PREDICT_NS --> SKIP_NS
    SKIP_NS --> CHECK_SKIP
    CHECK_SKIP -->|Yes| CHECK_WORDS
    CHECK_SKIP -->|No| GET_WORDS
    GET_WORDS --> COMPUTE
    COMPUTE --> FALLBACK
    FALLBACK --> APPEND
    APPEND --> CHECK_FAIL
    CHECK_FAIL -->|Yes| END
    CHECK_FAIL -->|No| CHECK_WORDS
```

Sources: [stable_whisper/non_whisper/alignment.py:252-394]()

---

### _get_curr_words()

Determines which words to align in the current iteration based on `token_step` limit.

**Logic**: [stable_whisper/non_whisper/alignment.py:731-750]()

1. Initialize `word_tokens = []`, `split_indices = []`, `curr_tk_count = 0`
2. While there are remaining words:
   - Calculate token count for next word
   - If adding word would exceed `token_step` → break
   - If word ends segment (from `_pad_mask`) → record split index
   - Pop word from `_all_word_tokens`, append to `word_tokens`
   - Update token count
3. Return `(word_tokens, split_indices, is_start_gap)`

The `split_indices` track segment boundaries for applying `gap_padding`.

Sources: [stable_whisper/non_whisper/alignment.py:731-750]()

---

### _compute_timestamps()

Calls `inference_func` to compute timestamps for a batch of words.

**Process**: [stable_whisper/non_whisper/alignment.py:657-729]()

```mermaid
graph TD
    INPUT["word_tokens, audio_segment"]
    CHECK_SPLIT{"split_indices provided?"}
    PAD["pad_segment_word_tokens()"]
    FLATTEN["flatten_segment_word_tokens()"]
    INFERENCE["inference_func(audio_segment, word_tokens)"]
    OUTPUT["List[dict] with word/start/end/probability"]
    RECONSTRUCT["Reconstruct BasicWordTiming list"]
    FILTER["Filter padding tokens"]
    RETURN["Return List[BasicWordTiming]"]
    
    INPUT --> CHECK_SPLIT
    CHECK_SPLIT -->|Yes| PAD
    CHECK_SPLIT -->|No| INFERENCE
    PAD --> FLATTEN
    FLATTEN --> INFERENCE
    INFERENCE --> OUTPUT
    OUTPUT --> RECONSTRUCT
    RECONSTRUCT --> FILTER
    FILTER --> RETURN
```

The function handles reconstruction of full words from potentially split output (words may be returned as multiple tokens that need to be combined).

Sources: [stable_whisper/non_whisper/alignment.py:657-729]()

---

## Model-Specific Inference Functions

The `inference_func` abstraction enables the same alignment logic to work across different Whisper implementations. Each model type has its own inference function factory.

### Inference Function Interface

```python
def inference_func(
    audio_segment: torch.Tensor,
    word_tokens: List[WordToken]
) -> List[dict]:
    # Returns list of dicts with keys: word, start, end, probability
    pass
```

Sources: [stable_whisper/alignment.py:396-509]()

---

### Implementation Matrix

| Model Type | Factory Function | Key Modules Used |
|------------|------------------|------------------|
| Vanilla Whisper | `get_whisper_alignment_func(..., model_type=None)` | `add_word_timestamps_stable` |
| Faster-Whisper | `get_whisper_alignment_func(..., model_type='fw')` | `model.add_word_timestamps` |
| MLX Whisper | `get_whisper_alignment_func(..., model_type='mlx')` | `mlx_whisper.timing.add_word_timestamps` |
| Hugging Face | Uses `transcribe_any` path | (not directly in alignment.py) |

Sources: [stable_whisper/alignment.py:396-509]()

---

### Vanilla Whisper Implementation

[stable_whisper/alignment.py:404-429]()

```mermaid
graph TD
    AUDIO["audio_segment: torch.Tensor"]
    WT["word_tokens: List[WordToken]"]
    PREP["Prepare temp_segments structure"]
    MEL["log_mel_spectrogram()"]
    PAD["pad_or_trim()"]
    CALL["add_word_timestamps_stable()"]
    EXTRACT["Extract words from segments"]
    RETURN["Return List[dict]"]
    
    AUDIO --> MEL
    MEL --> PAD
    PAD --> CALL
    WT --> PREP
    PREP --> CALL
    CALL --> EXTRACT
    EXTRACT --> RETURN
```

The function:
1. Converts audio to mel spectrogram
2. Creates temporary segment structure with words and tokens
3. Calls `add_word_timestamps_stable()` which uses cross-attention analysis
4. Extracts word timings from modified segments

Sources: [stable_whisper/alignment.py:404-429]()

---

### Faster-Whisper Implementation

[stable_whisper/alignment.py:478-508]()

The faster-whisper implementation:
1. Extracts audio features using `model.feature_extractor()`
2. Encodes features with `model.encode()`
3. Calls `model.add_word_timestamps()` (CTranslate2 implementation)
4. Returns word timings from modified segment

**Special Handling**: The code checks `is_faster_whisper_on_pt()` to handle PyTorch vs NumPy inputs, and version-specific segment wrapping for compatibility.

Sources: [stable_whisper/alignment.py:478-508]()

---

### MLX Whisper Implementation

[stable_whisper/alignment.py:431-476]()

The MLX implementation:
1. Converts PyTorch tensor to NumPy to MLX array
2. Computes mel spectrogram using `mlx_whisper.audio.log_mel_spectrogram`
3. Pads using `mlx_whisper.audio.pad_or_trim`
4. Calls `mlx_whisper.timing.add_word_timestamps()`
5. Returns word timings from segment

Sources: [stable_whisper/alignment.py:431-476]()

---

## Quality Control Mechanisms

The alignment system includes sophisticated fallback logic to handle words with poor timestamp quality (e.g., zero duration, excessive duration).

### Fallback System Overview

```mermaid
graph TD
    CURR_WORDS["_curr_words: List[BasicWordTiming]"]
    CALC_DUR["Calculate durations"]
    CHECK_NONZERO{"Any nonzero durations?"}
    CALC_MEDIAN["Calculate median duration"]
    CHECK_EXCEED{"Any words exceed max_word_dur?"}
    CHECK_LAST{"Last word at segment end?"}
    CALC_MAX["Calculate local_max_dur from median"]
    CHECK_FIRST{"First word exceeds global_max_dur?"}
    CALC_NEW_START["Calculate new_start timestamp"]
    REDO_ALL["_redo_words() - all words"]
    REDO_FROM["_redo_words(index) - from index"]
    CONTINUE["Continue to next iteration"]
    
    CURR_WORDS --> CALC_DUR
    CALC_DUR --> CHECK_NONZERO
    CHECK_NONZERO -->|No| REDO_ALL
    CHECK_NONZERO -->|Yes| CALC_MEDIAN
    CALC_MEDIAN --> CHECK_LAST
    CHECK_LAST -->|Yes| CALC_MEDIAN
    CHECK_LAST -->|No| CALC_MEDIAN
    CALC_MEDIAN --> CALC_MAX
    CALC_MAX --> CHECK_FIRST
    CHECK_FIRST -->|Yes| CALC_NEW_START
    CHECK_FIRST -->|No| CHECK_EXCEED
    CALC_NEW_START --> REDO_ALL
    CHECK_EXCEED -->|Yes| REDO_FROM
    CHECK_EXCEED -->|No| REDO_FROM
    REDO_FROM --> CONTINUE
    REDO_ALL --> CONTINUE
```

Sources: [stable_whisper/non_whisper/alignment.py:937-1006]()

---

### _fallback() Logic

The `_fallback()` method analyzes word durations and decides whether re-alignment is needed.

**Parameters Involved**:
- `word_dur_factor` (default 2.0): Multiplier for local median to compute local maximum duration
- `max_word_dur` (default 3.0): Global maximum word duration
- `fast_mode` (default False): Skip duration-based re-alignment if True

**Algorithm**: [stable_whisper/non_whisper/alignment.py:937-1006]()

1. Calculate durations for all words in `_curr_words`
2. Find nonzero durations
3. If no nonzero durations → re-align all words from current position
4. Calculate median duration of nonzero words
5. Calculate `local_max_dur = median * word_dur_factor` (capped by `max_word_dur`)
6. If first word exceeds global max:
   - Calculate `new_start` to constrain word within limits
   - Re-align all words from `new_start`
7. Otherwise:
   - Find first word exceeding `global_max_dur`
   - Re-align from that word onwards
8. Update `_seek_sample` to new position

Sources: [stable_whisper/non_whisper/alignment.py:937-1006]()

---

### _redo_words() Method

Manages re-alignment by moving words back to the `_all_word_tokens` queue.

**Three Modes**: [stable_whisper/non_whisper/alignment.py:825-871]()

1. **Redo All** (`index=None`):
   - Move all `_seg_word_tokens` back to `_all_word_tokens`
   - Clear `_curr_words` and `_temp_data.word`

2. **Redo From Index** (`index < len(_seg_word_tokens)`):
   - Move words from `index` onwards back to queue
   - Keep words before `index`
   - Save last kept word in `_temp_data` for comparison

3. **Update Current** (`index == len(_seg_word_tokens)`):
   - Just update `_curr_words` with `_temp_words`

**Special Logic**: When re-doing from an index, the method compares new alignments with cached alignments in `_temp_data` using `_is_new_better()` to decide which to keep.

Sources: [stable_whisper/non_whisper/alignment.py:825-871]()

---

### _is_new_better() Comparison

Compares two word alignments to determine which is better.

**Metrics**: [stable_whisper/non_whisper/alignment.py:803-816]()

```python
speech0 = speech_percentage(word0, mask0, offset0)  # % of word in speech regions
speech1 = speech_percentage(word1, mask1, offset1)
w0p = word0.probability
w1p = word1.probability

is_better = (
    (w1p ** 0.75 - w0p ** 0.75) < 0.35 and speech0 >= speech1
) or w0p >= w1p
```

The function prioritizes:
1. Higher probability
2. When probabilities are close (within 0.35 after power transform), higher speech percentage

Sources: [stable_whisper/non_whisper/alignment.py:803-816]()

---

### Failure Threshold

The `failure_threshold` parameter aborts alignment when too many words fail (zero duration).

**Tracking**: [stable_whisper/non_whisper/alignment.py:324-327]()

```python
if self.failure_threshold is not None:
    self.failure_count += sum(1 for wts in self._curr_words if wts.end - wts.start == 0)
    if self.failure_count > self.max_fail:
        break
```

Where `max_fail = total_words * failure_threshold`.

This prevents infinite loops when alignment consistently fails (e.g., mismatched audio/text).

Sources: [stable_whisper/non_whisper/alignment.py:324-340]()

---

## Nonspeech Skipping

The `nonspeech_skip` parameter (default 5.0 seconds) allows skipping long silence regions to avoid alignment errors in speechless sections.

### _skip_nonspeech() Logic

[stable_whisper/non_whisper/alignment.py:873-935]()

```mermaid
graph TD
    AUDIO["audio_segment"]
    GET_NS["Get nonspeech_timings from predictor"]
    CHECK_NS{"Has nonspeech sections?"}
    CHECK_ENTIRE{"Entire segment is nonspeech?"}
    SKIP_ENTIRE["Skip entire segment"]
    CHECK_VALID{"Valid sections >= nonspeech_skip?"}
    CHECK_BEFORE{"Current time before first section?"}
    FIND_END["Find end of first valid section"]
    UPDATE_SEEK["Update _seek_sample to section end"]
    LOAD_NEW["Load new audio_segment"]
    CHECK_MORE{"More sections?"}
    TRIM["Trim at start of second section"]
    RETURN["Return audio_segment"]
    
    AUDIO --> GET_NS
    GET_NS --> CHECK_NS
    CHECK_NS -->|No| RETURN
    CHECK_NS -->|Yes| CHECK_ENTIRE
    CHECK_ENTIRE -->|Yes| SKIP_ENTIRE
    CHECK_ENTIRE -->|No| CHECK_VALID
    CHECK_VALID -->|No| RETURN
    CHECK_VALID -->|Yes| CHECK_BEFORE
    CHECK_BEFORE -->|Yes| RETURN
    CHECK_BEFORE -->|No| FIND_END
    FIND_END --> UPDATE_SEEK
    UPDATE_SEEK --> LOAD_NEW
    LOAD_NEW --> CHECK_MORE
    CHECK_MORE -->|Yes| TRIM
    CHECK_MORE -->|No| RETURN
    TRIM --> RETURN
    SKIP_ENTIRE --> RETURN
```

**Key Steps**:
1. Get nonspeech timings from `NonSpeechPredictor`
2. Filter sections by minimum duration (`nonspeech_skip`)
3. If current position is within a valid section:
   - Jump to end of section
   - Load new audio segment
   - Trim if another section starts soon
4. Otherwise return original segment

Sources: [stable_whisper/non_whisper/alignment.py:873-935]()

---

## Configuration Options

Alignment behavior is controlled through `AlignmentOptions` and parameters passed to `align()` / `align_words()`.

### AlignmentOptions Class

[stable_whisper/options.py:156-174]()

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `split_callback` | Callable | None | Custom callback for token-to-word grouping |
| `gap_padding` | str | " ..." | Padding prepended to segments |
| `presplit` | bool \| List[str] | True | Punctuation for pre-splitting text |
| `extra_models` | list | None | Additional models for ensemble alignment (vanilla only) |
| `dynamic_heads` | bool \| int \| str | None | Runtime attention head optimization (vanilla only) |
| `aligner` | str \| dict | "legacy" | Head selection algorithm ("legacy" or "new") |

Sources: [stable_whisper/options.py:156-174]()

---

### Key Alignment Parameters

Parameters unique to the alignment process (not in other systems):

| Parameter | Default | Effect |
|-----------|---------|--------|
| `token_step` | 100 | Max tokens per inference pass. Higher = fewer passes but more memory |
| `original_split` | False | Preserve line breaks from input text as segment boundaries |
| `word_dur_factor` | 2.0 | Local max duration = median * factor |
| `max_word_dur` | 3.0 | Global max duration in seconds |
| `nonspeech_skip` | 5.0 | Skip silence regions >= N seconds |
| `fast_mode` | False | Disable fallback re-alignment |
| `failure_threshold` | None | Abort when failure % exceeds threshold |
| `remove_instant_words` | False | Truncate zero-duration words instead of keeping them |

Sources: [stable_whisper/alignment.py:27-44](), [stable_whisper/non_whisper/alignment.py:60-79]()

---

### Shared Options

Alignment also uses options from other systems:

- **Preprocessing**: `denoiser`, `denoiser_options`, `only_voice_freq` (see [Preprocessing and Denoising](#5.2))
- **Silence Detection**: `vad`, `vad_threshold`, `q_levels`, `k_size` (see [Voice Activity Detection](#5.3))
- **Post-processing**: `suppress_silence`, `suppress_word_ts`, `min_word_dur`, `regroup`, punctuation options (see [Configuration and Options System](#2.3))

Sources: [stable_whisper/options.py:46-102]()

---

## Usage Examples

### Basic Alignment

```python
import stable_whisper

model = stable_whisper.load_model('base')

# Align text with audio
text = 'Machines thinking, breeding. You were to bear us a new, promised land.'
result = model.align('audio.mp3', text, language='en')

# Save as subtitle
result.to_srt_vtt('audio.srt')
```

Sources: [README.md:873-878]()

---

### Re-aligning Existing Transcription

```python
# Transcribe audio
result = model.transcribe('audio.mp3')

# Re-align with different settings
new_result = model.align('audio.mp3', result, language='en')
```

Sources: [README.md:877-881]()

---

### Fast Re-alignment with align_words

```python
# Start with segments (from transcription or manual creation)
segments = [
    dict(start=0.0, end=0.5, text='hello world 1'),
    dict(start=0.5, end=1.0, text='hello world 2')
]

# Quickly re-align words within boundaries
result = model.align_words('audio.mp3', segments, 'English')
```

Sources: [README.md:894-899]()

---

### Alignment with Custom Parameters

```python
result = model.align(
    'audio.mp3',
    'The quick brown fox jumps over the lazy dog.',
    language='en',
    token_step=200,           # Larger batches
    max_word_dur=5.0,         # Allow longer words
    nonspeech_skip=10.0,      # Skip 10+ second silence
    fast_mode=True,           # Disable fallback re-alignment
    failure_threshold=0.3     # Abort if >30% words fail
)
```

Sources: [stable_whisper/alignment.py:27-44]()

---

# Page: Timestamp Refinement

# Timestamp Refinement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/alignment.py](stable_whisper/alignment.py)

</details>



## Purpose and Scope

The Timestamp Refinement system is a core component of stable-ts that improves the accuracy of word and segment timestamps in transcription results. While the Alignment System ([2.2](#2.2)) establishes the initial timestamps, the Refinement system optimizes these timestamps by finding the most precise word boundaries. This is particularly useful for correcting timestamps that start too early or end too late, resulting in more accurate subtitles and better synchronization with audio or video content.

Sources: [stable_whisper/alignment.py:507-632]()

## Overview

Timestamp refinement works by iteratively muting portions of the audio and monitoring token probabilities to find the most precise word boundaries. The system aims to determine the latest possible start time and earliest possible end time for each word while maintaining acceptable probability scores.

```mermaid
flowchart TD
    A["Audio Input"] --> B["Existing Transcription\nwith Timestamps"]
    B --> C["Refinement Process"]
    C --> D["Improved Timestamps"]
    
    subgraph "Refinement Process"
        E["Mute Audio Portions"] --> F["Compute Token Probabilities"]
        F --> G["Find Optimal Boundaries"]
        G --> H["Apply Constraints"]
        H --> I["Update Timestamps"]
    end
    
    I --> D
```

Sources: [stable_whisper/alignment.py:507-632]()

## Architecture

The refinement system consists of two primary components:

1. **The `refine()` function**: The main entry point that prepares inputs and sets up the refinement process
2. **The `Refiner` class**: Implements the actual refinement algorithm (from the `non_whisper.refinement` module)

These components work together with model-specific inference functions to iteratively test different timestamp boundaries.

```mermaid
classDiagram
    class refine {
        +process audio input
        +verify word-level timestamps
        +setup inference function
        +create Refiner instance
        +return refined result
    }
    
    class Refiner {
        +inference_func
        +refinement parameters
        +refine(audio, result)
    }
    
    class get_whisper_refinement_func {
        +create model-specific inference
        +support different model types
    }
    
    refine --> Refiner : creates
    refine --> get_whisper_refinement_func : uses
```

Sources: [stable_whisper/alignment.py:507-632](), [stable_whisper/alignment.py:635-747]()

## Key Parameters

The refinement process is highly configurable through several parameters that control how timestamps are adjusted:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `steps` | 'se' | Instructions for refinement ('s' for start, 'e' for end times) |
| `rel_prob_decrease` | 0.03 | Maximum percent decrease in probability relative to original |
| `abs_prob_decrease` | 0.05 | Maximum absolute decrease in probability |
| `prob_threshold` | 0.5 | Stop refining if probability falls below this value |
| `rel_dur_change` | 0.5 | Maximum percent change in word duration |
| `precision` | 0.1 | Precision of refined timestamps in seconds (min 0.02s) |
| `word_level` | True | Whether to refine word-level timestamps or just segments |

These parameters allow for fine-tuning the balance between timestamp accuracy and transcript reliability.

Sources: [stable_whisper/alignment.py:508-522]()

## Refinement Workflow

The refinement process follows these steps:

```mermaid
sequenceDiagram
    participant A as "Application"
    participant R as "refine() function"
    participant M as "Whisper Model"
    participant RF as "Refiner"
    
    A->>R: Call with audio and result
    R->>R: Check for word timestamps
    R->>M: Align words if needed
    R->>R: Get model-specific inference function
    R->>RF: Create Refiner with parameters
    RF->>RF: For each segment/word
    loop Refinement
        RF->>M: Test different timestamp boundaries
        M->>RF: Return token probabilities
        RF->>RF: Apply constraints and update
    end
    RF->>R: Return refined result
    R->>A: Return final result
```

Sources: [stable_whisper/alignment.py:507-632]()

## Multi-Model Support

The refinement system is designed to work with different Whisper model implementations:

```mermaid
flowchart TD
    A["refine() function"] --> B{"Model Type"}
    
    B -->|"Original Whisper"| C["Vanilla Inference Function"]
    B -->|"Faster-Whisper"| D["Faster-Whisper Inference Function"]
    B -->|"MLX Whisper"| E["MLX Inference Function"]
    
    C --> F["Refiner"]
    D --> F
    E --> F
    
    F --> G["Refined Timestamps"]
```

For each model type, a specialized inference function is created through `get_whisper_refinement_func()` that handles the specific API requirements of that model implementation.

Sources: [stable_whisper/alignment.py:635-747]()

## Technical Implementation

The core of the refinement process involves:

1. **Token Probability Analysis**: Calculating probabilities for tokens when portions of audio are muted
2. **Boundary Adjustment**: Finding the optimal word boundaries based on probability thresholds
3. **Constraint Application**: Ensuring refined timestamps stay within acceptable bounds

### Inference Functions

Different model types require different inference approaches:

For Original Whisper:
```mermaid
flowchart TD
    A["Audio"] --> B["MEL Spectrogram"]
    B --> C["Model Inference"]
    C --> D["Token Probabilities"]
    D --> E["Boundary Decisions"]
```

For Faster-Whisper and MLX models, the process is similar but uses model-specific APIs.

Sources: [stable_whisper/alignment.py:635-747]()

### Boundary Determination

The refinement algorithm searches for optimal word boundaries using these criteria:

1. Latest possible start time that maintains acceptable probability
2. Earliest possible end time that maintains acceptable probability
3. Respect for minimum duration constraints
4. Adherence to relative and absolute probability decrease limits

This approach corrects imprecise timestamps while avoiding radical changes that might compromise the reliability of the transcription.

Sources: [stable_whisper/alignment.py:507-632]()

## Integration With Alignment

The refinement system works as a complementary step to the alignment process:

```mermaid
flowchart LR
    A["Audio Input"] --> B["Initial Transcription"]
    B --> C["Word-Level Alignment\n(align/align_words)"]
    C --> D["Timestamp Refinement\n(refine)"]
    D --> E["Final Result with\nPrecise Timestamps"]
```

While alignment establishes the initial word-level timestamps, refinement fine-tunes these timestamps for maximum accuracy.

Sources: [stable_whisper/alignment.py:507-632](), [test/test_align.py](), [test/test_refine.py]()

## Usage Examples

The refinement function is typically called after transcription or alignment:

```python
# Example usage
model = stable_whisper.load_model('base')
result = model.transcribe('audio.mp3')  # Initial transcription with timestamps
refined_result = model.refine('audio.mp3', result)  # Refine timestamps
refined_result.to_srt_vtt('audio.srt')  # Export with improved timestamps
```

Refinement can also be applied with different parameters to control the process:

```python
# Refined with custom parameters
refined_result = model.refine(
    'audio.mp3', 
    result, 
    steps='s',  # Only refine start times
    rel_prob_decrease=0.05,  # Allow 5% probability decrease
    precision=0.05  # Higher precision (0.05s)
)
```

Sources: [stable_whisper/alignment.py:594-596]()

## Performance Considerations

Timestamp refinement is a computationally intensive process:

1. Lower precision values (e.g., 0.02s vs 0.1s) significantly increase processing time
2. Faster-Whisper models are notably slower than vanilla Whisper models for refinement
3. The `single_batch` parameter can be used to reduce memory usage at the cost of speed

The balance between refinement precision and performance should be considered based on the specific use case requirements.

Sources: [stable_whisper/alignment.py:585-586]()

## Related Systems

The Timestamp Refinement system works closely with:

1. **Alignment System** ([2.2](#2.2)) - Provides the initial word-level timestamps
2. **Stabilization System** ([2.4](#2.4)) - Further processes timestamps with silence suppression
3. **Data Structures** ([2.1](#2.1)) - Uses and modifies the `WhisperResult` and `WordTiming` objects

Together, these systems form the foundation of stable-ts's enhanced timestamp accuracy.

Sources: [stable_whisper/alignment.py:507-632](), [stable_whisper/timing.py]()

---

# Page: Stabilization and Silence Detection

# Stabilization and Silence Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/stabilization/__init__.py](stable_whisper/stabilization/__init__.py)
- [stable_whisper/stabilization/utils.py](stable_whisper/stabilization/utils.py)

</details>



The Stabilization and Silence Detection system improves the reliability of transcription timestamps by detecting and handling silent or non-speech regions in audio. While Whisper and similar ASR models produce transcriptions with timestamps, they often include silent portions at the beginning or end of segments, reducing their accuracy. This system solves the problem by identifying these silent regions and adjusting the timestamps accordingly.

For information about how timestamps are further refined after stabilization, see page 3.2 (Timestamp Refinement).

## Core Components and Architecture

**Diagram: Stabilization System Components**
```mermaid
graph TD
    A["Audio Input<br/>(torch.Tensor)"] --> B["NonSpeechPredictor"]
    B -->|"vad=True"| C["predict_with_vad()<br/>Silero VAD"]
    B -->|"vad=False"| D["predict_with_nonvad()<br/>audio2loudness + wav2mask"]
    B -->|"vad=None"| E["predict_with_samples()<br/>direct sample check"]
    C & D & E --> F["dict:<br/>timings (np.ndarray)<br/>mask (torch.Tensor)<br/>is_silent (bool)"]
    F --> G["suppress_silence()"]
    H["Segment/WordTiming<br/>objects"] --> G
    G --> I["Adjusted Timestamps"]
```

The system consists of two primary components:

1. **NonSpeechPredictor**: A class that detects silence in audio using multiple methods (VAD, non-VAD, or sample-based)
2. **suppress_silence**: A function that adjusts segment/word timestamps based on detected silence

Sources: [stable_whisper/stabilization/__init__.py:16-272]()

### NonSpeechPredictor

The `NonSpeechPredictor` class provides three different methods for detecting silence in audio:

| Method | Function | Approach | When to Use |
|--------|----------|----------|-------------|
| VAD-based | `predict_with_vad()` | Uses Silero VAD neural network | When accuracy is critical |
| Non-VAD | `predict_with_nonvad()` | Uses `audio2loudness()` + `wav2mask()` quantization | For faster processing without VAD dependencies |
| Sample-based | `predict_with_samples()` | Direct zero-sample checking | For very fast, basic detection |

**Diagram: NonSpeechPredictor Class Structure**
```mermaid
classDiagram
    class NonSpeechPredictor {
        +bool vad
        +float min_word_dur
        +int q_levels
        +int k_size
        +float vad_threshold
        +int sampling_rate
        +int vad_window
        +Model vad_model
        +predict(audio, offset) dict
        +predict_with_vad(audio, offset) dict
        +predict_with_nonvad(audio, offset) dict
        +predict_with_samples(audio, offset) dict
        +reset() void
        +finalize_timings() void
        +get_on_prep_callback(stream) callable
    }
    
    class PredictionResult {
        <<dict>>
        +timings: np.ndarray or None
        +mask: torch.Tensor or None
        +is_silent: bool
    }
    
    NonSpeechPredictor --> PredictionResult: "returns"
```

The `predict()` method automatically routes to the appropriate detection method based on the `vad` parameter:
- `vad=True` or `vad=dict`: Routes to `predict_with_vad()`
- `vad=False`: Routes to `predict_with_nonvad()`
- `vad=None`: Routes to `predict_with_samples()`

Sources: [stable_whisper/stabilization/__init__.py:16-271]()

## Silence Detection Methods

### VAD-based Detection

Voice Activity Detection (VAD) provides high-accuracy silence detection using the Silero VAD model. The model is loaded via `load_silero_vad_model()` and cached for reuse.

**Diagram: VAD-based Detection Flow**
```mermaid
sequenceDiagram
    participant Audio as "audio: torch.Tensor"
    participant NSP as "NonSpeechPredictor"
    participant VADFunc as "compute_vad_probs()"
    participant Model as "vad_model<br/>(Silero VAD)"
    participant Utils as "mask2timing()"
    
    Audio->>NSP: predict_with_vad(audio, offset)
    NSP->>NSP: _vad_probs()
    NSP->>VADFunc: compute_vad_probs(audio, sr, window)
    VADFunc->>Model: process chunks
    Model->>VADFunc: speech_probs: List[float]
    VADFunc->>NSP: speech_probs
    NSP->>NSP: _vad_timings_mask(speech_probs, threshold)
    NSP->>Utils: mask2timing(prob_mask)
    Utils->>NSP: (silent_starts, silent_ends)
    NSP->>Audio: dict(timings, mask, is_silent)
```

The VAD-based method (`predict_with_vad()`):
1. Calls `_vad_probs()` which invokes `compute_vad_probs()` to process audio through the Silero VAD model
2. Obtains speech probabilities for each time window (default window size: 512 samples)
3. Calls `_vad_timings_mask()` to apply `vad_threshold` to determine speech/non-speech regions
4. Converts boolean mask to timing pairs using `mask2timing()`
5. Returns dictionary with timings, mask, and `is_silent` flag

Sources: [stable_whisper/stabilization/__init__.py:218-239](), [stable_whisper/stabilization/silero_vad.py]()

### Non-VAD Detection

Non-VAD detection uses audio amplitude analysis and quantization for silence detection without requiring the VAD model.

**Diagram: Non-VAD Detection Flow**
```mermaid
sequenceDiagram
    participant Audio as "audio: torch.Tensor"
    participant NSP as "NonSpeechPredictor"
    participant Wav2Mask as "wav2mask()"
    participant Loudness as "audio2loudness()"
    participant Utils as "mask2timing()"
    
    Audio->>NSP: predict_with_nonvad(audio, offset)
    NSP->>Wav2Mask: wav2mask(audio, q_levels, k_size, sr)
    Wav2Mask->>Loudness: audio2loudness(audio)
    Loudness->>Wav2Mask: loudness tensor
    Wav2Mask->>Wav2Mask: quantize + avg_pool1d
    Wav2Mask->>NSP: mask: torch.Tensor (bool)
    NSP->>Utils: mask2timing(mask, offset)
    Utils->>NSP: (silent_starts, silent_ends)
    NSP->>Audio: dict(timings, mask, is_silent)
```

The non-VAD method (`predict_with_nonvad()`):
1. Calls `wav2mask()` which converts audio to loudness via `audio2loudness()`
2. Quantizes the loudness into `q_levels` discrete levels
3. Applies average pooling with kernel size `k_size` to smooth the signal
4. Creates a boolean mask where values below threshold indicate silence
5. Converts mask to timing pairs using `mask2timing()`
6. Optionally pads the mask to match Whisper's token frame count (1501)

Sources: [stable_whisper/stabilization/__init__.py:241-254](), [stable_whisper/stabilization/nonvad.py]()

## Silence Suppression

The `suppress_silence()` function takes detected silence regions and adjusts transcription segment/word timestamps to exclude silent portions. This function operates on objects with `start` and `end` attributes (typically `Segment` or `WordTiming` objects).

**Diagram: suppress_silence Algorithm Flow**
```mermaid
graph TD
    A["result_obj<br/>(has .start, .end)"] --> B["suppress_silence()"]
    C["silent_starts:<br/>np.ndarray"] --> B
    D["silent_ends:<br/>np.ndarray"] --> B
    E["min_word_dur:<br/>float"] --> B
    F["keep_end:<br/>Optional[bool]"] --> B
    B --> G{"Check start_overlaps"}
    G -->|"Silence overlaps start"| H["Adjust result_obj.start<br/>to silent_ends[i]"]
    G -->|"No overlap"| I{"Check end_overlaps"}
    I -->|"Silence overlaps end"| J["Adjust result_obj.end<br/>to silent_starts[i]"]
    I -->|"No overlap"| K{"Silence fully within?"}
    K -->|"Yes"| L["Error-based adjustment<br/>using nonspeech_error"]
    H & J & L --> M["Enforce min_word_dur"]
    M --> N["Modified result_obj"]
```

**Diagram: Example Silence Suppression**
```mermaid
graph LR
    A["Original Word\n[0.5s - 2.5s]"] --> B["Detected Silence\n[0.5s-0.8s] [2.2s-2.5s]"]
    B --> C["suppress_silence()<br/>min_word_dur=0.1"]
    C --> D["Adjusted Word\n[0.8s - 2.2s]"]
```

The algorithm handles several cases:

1. **Start overlap** (`keep_end is None or True`): If silence overlaps the start, adjust `result_obj.start` to `silent_ends[i]`
2. **End overlap** (`keep_end is False`): If silence overlaps the end, adjust `result_obj.end` to `silent_starts[i]`
3. **Silence within segment**: If silence is fully contained within the segment, use `nonspeech_error` parameter to decide adjustment
4. **Minimum duration enforcement**: Always ensures `result_obj.end - result_obj.start >= min_word_dur`

The `keep_end` parameter controls adjustment behavior:
- `True`: Prefer adjusting start times (keep end times)
- `False`: Prefer adjusting end times (keep start times)
- `None`: Choose based on which has lower error

Sources: [stable_whisper/stabilization/__init__.py:300-380]()

## Utility Functions

The system includes several utility functions in `stable_whisper/stabilization/utils.py` for handling silence representations:

**Diagram: Utility Functions for Mask/Timing Conversion**
```mermaid
graph TD
    A["Boolean Mask<br/>(np.ndarray/torch.Tensor)<br/>True = Silent"] -->|"mask2timing()<br/>time_offset, second_per_unit"| B["Timing Pairs<br/>(silent_starts, silent_ends)<br/>np.ndarray"]
    B -->|"timing2mask()<br/>size, units_per_second"| A
    B -->|"filter_timings()<br/>min_silence_dur"| C["Filtered Timings<br/>(np.ndarray, np.ndarray)"]
```

### mask2timing()

Converts a boolean mask to timing pairs (start/end arrays).

**Parameters:**
- `silence_mask`: Boolean array where `True` indicates silence
- `time_offset`: Offset to add to all timestamps (default: 0.0)
- `second_per_unit`: Seconds per mask unit (default: uses `TOKENS_PER_SECOND`)
- `min_start`, `max_end`: Optional clipping boundaries

**Returns:** Tuple of `(silent_starts, silent_ends)` as numpy arrays, or `None` if no silence detected

### timing2mask()

Converts timing pairs to a boolean mask.

**Parameters:**
- `silent_starts`, `silent_ends`: Arrays of silence start/end times
- `size`: Size of the output mask
- `time_offset`: Offset to subtract from timestamps
- `units_per_second`: Units per second (default: `TOKENS_PER_SECOND`)

**Returns:** `torch.Tensor` of booleans

### filter_timings()

Filters silence timings to only include silences longer than minimum duration.

**Parameters:**
- `silent_timings`: Tuple of `(silent_starts, silent_ends)` or `None`
- `min_silence_dur`: Minimum duration in seconds

**Returns:** Filtered tuple of `(silent_starts, silent_ends)` or `None`

Sources: [stable_whisper/stabilization/utils.py:43-122]()

## Integration with Transcription Pipeline

The stabilization and silence detection system integrates with the transcription pipeline at multiple stages:

**Diagram: Integration Points in Transcription Pipeline**
```mermaid
graph TD
    A["Audio Input"] --> B["AudioLoader"]
    B --> C["NonSpeechPredictor.predict()"]
    C --> D["nonspeech_sections<br/>(timings array)"]
    B --> E["Whisper Model<br/>(transcribe/align)"]
    E --> F["WhisperResult<br/>(segments + words)"]
    D --> G["suppress_silence()<br/>called on each word/segment"]
    F --> G
    G --> H["Stabilized WhisperResult"]
    H --> I["Optional: refine()"]
    I --> J["Optional: regroup()"]
```

**Integration Steps:**

1. **During transcription** (`transcribe()`, `align()` functions):
   - Audio is preprocessed and loaded via `AudioLoader`
   - `NonSpeechPredictor` detects silence and stores timings in `nonspeech_sections`
   - Whisper model generates transcription with initial timestamps
   
2. **Post-processing** (when `suppress_silence=True`):
   - For each word/segment, `suppress_silence()` is called with the `nonspeech_sections`
   - Timestamps are adjusted to exclude detected silence regions
   - The `use_word_position` parameter determines whether to adjust start or end times
   
3. **Result storage**:
   - Final `WhisperResult` contains `nonspeech_sections` attribute for reference
   - Adjusted timestamps are stored in `Segment` and `WordTiming` objects

Sources: [stable_whisper/stabilization/__init__.py:300-380](), [stable_whisper/result.py]()

## Configuration Options

### NonSpeechPredictor Options

| Option | Description | Default | When to Adjust |
|--------|-------------|---------|----------------|
| vad | Use VAD-based detection (True/False/dict) | False | For higher accuracy detection |
| min_word_dur | Minimum word duration in seconds | 0.2 | To prevent over-suppression |
| q_levels | Quantization levels for non-VAD detection | 20 | To adjust non-VAD sensitivity |
| k_size | Kernel size for non-VAD detection | 5 | To adjust non-VAD smoothing |
| vad_threshold | Threshold for speech detection | 0.35 | To adjust VAD sensitivity |
| vad_onnx | Use ONNX version of VAD | False | For deployment without PyTorch |
| vad_window | Window size for VAD | 512 | To balance speed/accuracy |
| sampling_rate | Audio sampling rate | 16000 | To match input audio |
| store_timings | Store detected timings | False | For reuse across calls |
| min_silence_dur | Minimum silence duration to consider | None | To ignore brief silences |

Sources: [stable_whisper/stabilization/__init__.py:16-72]()

### suppress_silence Options

| Option | Description | Default | When to Adjust |
|--------|-------------|---------|----------------|
| min_word_dur | Minimum word duration in seconds | Required | To prevent too-short segments |
| nonspeech_error | Tolerance for non-speech detection errors | 0.1 | For flexible boundary adjustment |
| keep_end | Whether to keep the end timestamp | True | To control which boundary adjusts |

Sources: [stable_whisper/stabilization/__init__.py:300-307]()

## Usage Examples

### Automatic Stabilization During Transcription

The most common usage is to enable stabilization during transcription:

```python
import stable_whisper

model = stable_whisper.load_model('base')

# VAD-based stabilization (most accurate)
result = model.transcribe(
    'audio.mp3',
    suppress_silence=True,       # Enable silence suppression
    vad=True,                     # Use Silero VAD
    vad_threshold=0.35,          # Speech detection threshold
    min_word_dur=0.1,            # Minimum word duration
    suppress_word_ts=True        # Adjust word-level timestamps
)

# Non-VAD stabilization (faster, no VAD dependency)
result = model.transcribe(
    'audio.mp3',
    suppress_silence=True,
    vad=False,                   # Use non-VAD method
    q_levels=20,                 # Quantization levels
    k_size=5                     # Kernel size for smoothing
)
```

### Manual Silence Detection

For custom processing or debugging:

```python
from stable_whisper.stabilization import NonSpeechPredictor
import torch

# Create predictor with VAD
predictor = NonSpeechPredictor(
    vad=True, 
    vad_threshold=0.35,
    min_word_dur=0.1,
    store_timings=True
)

# Detect silence
audio = torch.randn(16000 * 10)  # 10 seconds of audio at 16kHz
prediction = predictor.predict(audio, offset=0.0)

# Access results
timings = prediction['timings']     # np.ndarray: (2, N) - starts and ends
mask = prediction['mask']           # torch.Tensor or None
is_silent = prediction['is_silent'] # bool

# Get stored timings across multiple calls
predictor.finalize_timings()
all_timings = predictor.nonspeech_timings
```

### Manual Timestamp Adjustment

For applying silence suppression to custom objects:

```python
from stable_whisper.stabilization import suppress_silence
import numpy as np

# Create a mock word object
class Word:
    def __init__(self, start, end):
        self.start = start
        self.end = end

word = Word(start=0.5, end=2.5)

# Apply suppression
silent_starts = np.array([0.5, 2.2])
silent_ends = np.array([0.8, 2.5])

suppress_silence(
    word,
    silent_starts,
    silent_ends,
    min_word_dur=0.1,
    nonspeech_error=0.1,
    keep_end=None  # Auto-determine which end to adjust
)

print(f"Adjusted: [{word.start}, {word.end}]")  # [0.8, 2.2]
```

### Visualizing Silence Detection

Debug silence detection with visual output:

```python
from stable_whisper.stabilization import visualize_suppression

# Visualize VAD detection
visualize_suppression(
    audio="audio.mp3",
    vad=True,
    vad_threshold=0.35,
    output="silence_vad.png"
)

# Visualize non-VAD detection
visualize_suppression(
    audio="audio.mp3",
    vad=False,
    q_levels=20,
    k_size=5,
    output="silence_nonvad.png",
    max_width=1500  # Limit width for long audio
)
```

Sources: [stable_whisper/stabilization/__init__.py:16-446](), [README.md:142-296]()

## Advanced Features

### Streaming Support for Long Audio

`NonSpeechPredictor` supports streaming mode for processing long audio files in chunks:

```python
from stable_whisper.stabilization import NonSpeechPredictor

# Initialize for streaming
predictor = NonSpeechPredictor(
    vad=True,
    stream=True,
    store_timings=True
)

# Get callback for audio preprocessing
callback = predictor.get_on_prep_callback(stream=True)

# Process audio in chunks (typically 30-second chunks)
current_offset = 0.0
for chunk in audio_chunks:
    # Predict with cumulative offset
    prediction = predictor.predict(chunk, offset=current_offset)
    
    # Process the prediction
    if prediction['timings'] is not None:
        process_timings(prediction['timings'])
    
    current_offset += chunk.shape[-1] / 16000  # Update offset

# Finalize to merge overlapping timings
predictor.finalize_timings()
all_timings = predictor.nonspeech_timings
```

Sources: [stable_whisper/stabilization/__init__.py:162-173]()

### Minimum Silence Duration Filtering

Filter out brief silences that may be natural speech pauses:

```python
# Apply filtering during prediction
predictor = NonSpeechPredictor(
    vad=True,
    min_silence_dur=0.5  # Only report silence >= 0.5 seconds
)

# Or filter after detection
from stable_whisper.stabilization.utils import filter_timings

timings = predictor.predict(audio)['timings']
filtered = filter_timings(timings, min_silence_dur=0.5)
```

Sources: [stable_whisper/stabilization/utils.py:114-122](), [stable_whisper/stabilization/__init__.py:84-86]()

### VAD Model Caching and Reuse

The Silero VAD model is automatically cached for reuse:

```python
# First predictor loads the model
predictor1 = NonSpeechPredictor(vad=True)

# Second predictor reuses the cached model
predictor2 = NonSpeechPredictor(vad=True)

# Force reload if needed
predictor3 = NonSpeechPredictor(vad=dict(force_reload=True))

# Access the cache directly
from stable_whisper.default import cached_model_instances
vad_model = cached_model_instances['silero_vad']['model']
```

Sources: [stable_whisper/stabilization/__init__.py:88-91](), [stable_whisper/stabilization/silero_vad.py]()

### Custom VAD Parameters

For specialized use cases, customize VAD parameters:

```python
predictor = NonSpeechPredictor(
    vad=dict(
        onnx=True,           # Use ONNX runtime (faster, no PyTorch needed)
        force_reload=False,  # Use cached model if available
    ),
    vad_threshold=0.35,      # Lower = more sensitive to speech
    vad_window=512,          # Window size in samples
    sampling_rate=16000      # Audio sample rate
)
```

Sources: [stable_whisper/stabilization/__init__.py:17-62]()

## Limitations and Considerations

- VAD-based detection requires PyTorch 1.12.0+ and the Silero VAD model
- Non-VAD detection may be less accurate in noisy environments
- Adjusting `min_word_dur` affects how aggressively silence is suppressed
- The `keep_end` parameter controls whether to adjust the start time, end time, or determine it based on error
- Processing large audio files may require significant memory unless streaming mode is used

## Conclusion

The Stabilization System is a key differentiator for stable-ts compared to standard Whisper implementations. By intelligently detecting and handling silent regions in audio, it significantly improves the reliability of transcription timestamps, making them more accurately reflect the actual speech regions. This is particularly valuable for applications where precise timing is important, such as subtitle generation, audio editing, and speech analysis.

Sources: [stable_whisper/stabilization/__init__.py:16-380](), [stable_whisper/stabilization/utils.py:43-122]()

---

# Page: Model Integrations

# Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/whisper_compatibility.py](stable_whisper/whisper_compatibility.py)

</details>



This page documents how stable-ts integrates with four different Whisper implementations (vanilla Whisper, Faster-Whisper, Hugging Face Transformers, MLX-Whisper) and generic ASR models. The integration architecture provides a unified interface while leveraging backend-specific optimizations.

## Overview of Model Integration Architecture

Stable-ts supports multiple Whisper backends through a compatibility layer that abstracts differences between implementations. Each backend has a dedicated loader function and integration module:

**Model Integration Architecture**
```mermaid
graph TB
    subgraph User["User Code Space"]
        U[User Application]
    end
    
    subgraph Loaders["Loader Functions"]
        LM["load_model()"]
        LFW["load_faster_whisper()"]
        LHF["load_hf_whisper()"]
        LMLX["load_mlx_whisper()"]
    end
    
    subgraph Compat["whisper_compatibility.py"]
        WC["warn_compatibility_issues()"]
        GT["get_tokenizer()"]
        GVL["get_valid_language()"]
    end
    
    subgraph Integrations["Integration Modules"]
        OW["stable_whisper/whisper_word_level/\noriginal_whisper.py"]
        FW["stable_whisper/whisper_word_level/\nfaster_whisper.py"]
        HF["stable_whisper/whisper_word_level/\nhf_whisper.py"]
        MLX["stable_whisper/whisper_word_level/\nmlx_whisper.py"]
    end
    
    subgraph Backend["Backend Libraries"]
        VW["whisper.model.Whisper"]
        FWM["faster_whisper.WhisperModel"]
        HFP["transformers.Pipeline"]
        MLXM["mlx_whisper"]
    end
    
    subgraph Methods["Unified Interface"]
        TR["transcribe()"]
        AL["align()"]
        ALW["align_words()"]
        REF["refine()"]
        LOC["locate()"]
    end
    
    U --> LM
    U --> LFW
    U --> LHF
    U --> LMLX
    
    LM --> OW
    LFW --> FW
    LHF --> HF
    LMLX --> MLX
    
    OW --> VW
    FW --> FWM
    HF --> HFP
    MLX --> MLXM
    
    OW --> WC
    FW --> WC
    HF --> WC
    MLX --> WC
    
    OW --> TR
    FW --> TR
    HF --> TR
    MLX --> TR
    
    OW --> AL
    FW --> AL
    HF --> AL
    MLX --> AL
    
    OW --> ALW
    FW --> ALW
    HF --> ALW
    MLX --> ALW
    
    OW --> REF
    FW --> REF
    HF --> REF
    MLX --> REF
    
    OW --> LOC
```

Sources: [README.md:88-91](), [README.md:383-396](), [README.md:525-533](), [README.md:552-560](), [stable_whisper/whisper_compatibility.py:1-353]()
</thinking>

## Compatibility Layer

The `whisper_compatibility.py` module provides cross-version and cross-backend compatibility, allowing stable-ts to work with multiple Whisper versions and implementations seamlessly.

**Compatibility Layer Architecture**
```mermaid
graph LR
    subgraph Apps["Application Layer"]
        TC["transcribe()"]
        AL["align()"]
    end
    
    subgraph Compat["whisper_compatibility.py"]
        WCV["warn_compatibility_issues()"]
        GT["get_tokenizer()"]
        GVL["get_valid_language()"]
        IFWP["is_faster_whisper_on_pt()"]
    end
    
    subgraph Constants["Compatibility Constants"]
        CV["_COMPATIBLE_WHISPER_VERSIONS"]
        TP["_TOKENIZER_PARAMS"]
        IWA["IS_WHISPER_AVAILABLE"]
    end
    
    subgraph Backends["Backend Models"]
        W["whisper.model.Whisper"]
        FW["faster_whisper.WhisperModel"]
        HF["transformers.Pipeline"]
    end
    
    TC --> WCV
    AL --> WCV
    TC --> GT
    AL --> GT
    TC --> GVL
    
    WCV --> CV
    GT --> TP
    GT --> IWA
    
    GT --> W
    GT --> FW
    GT --> HF
    
    GVL --> W
    GVL --> FW
```

Key compatibility functions:

| Function | Purpose |
|----------|---------|
| `warn_compatibility_issues()` | Checks installed Whisper version against compatible versions, warns if mismatch detected |
| `get_tokenizer()` | Unified tokenizer creation for both vanilla and Faster-Whisper backends |
| `get_valid_language()` | Validates and normalizes language codes across different backends |
| `is_faster_whisper_on_pt()` | Detects if Faster-Whisper is using PyTorch backend |

The compatibility layer maintains a list of compatible Whisper versions in `_COMPATIBLE_WHISPER_VERSIONS` [stable_whisper/whisper_compatibility.py:11-21](). When an incompatible version is detected, `warn_compatibility_issues()` alerts the user [stable_whisper/whisper_compatibility.py:246-274]().

Sources: [stable_whisper/whisper_compatibility.py:1-353]()

## Integration Methods

Stable-ts uses two primary approaches to integrate with different Whisper backends:

**Integration Approach by Backend**
```mermaid
graph TB
    subgraph VanillaFW["Vanilla & Faster-Whisper"]
        VFM["Model Instance"]
        MM["modify_model()"]
        PATCH["Direct Method Patching"]
    end
    
    subgraph HFMLX["HF & MLX"]
        HFM["Model Instance"]
        WC["Wrapper Class"]
        WRAP["WhisperHF / WhisperMLX"]
    end
    
    VFM --> MM
    MM --> PATCH
    PATCH --> METHODS1["transcribe(), align(),\nalign_words(), refine()"]
    
    HFM --> WC
    WC --> WRAP
    WRAP --> METHODS2["transcribe(), align(),\nalign_words(), refine()"]
```

### Direct Patching (Vanilla & Faster-Whisper)

The `modify_model()` function adds enhanced methods directly to vanilla Whisper and Faster-Whisper model instances. This approach preserves the original model object while extending its capabilities.

### Wrapper Classes (HF & MLX)

`WhisperHF` and `WhisperMLX` wrapper classes encapsulate their respective backend models and provide the unified interface. These wrappers delegate core inference to the underlying model while adding stable-ts enhancements.

Sources: [README.md:88-91](), [README.md:383-396](), [README.md:525-533](), [README.md:552-560]()

## Original Whisper Integration

The vanilla Whisper integration uses `modify_model()` to patch the official OpenAI Whisper implementation with enhanced methods for timestamp stability.

### Loading Function: `load_model()`

**Function Flow: load_model()**
```mermaid
graph LR
    LM["load_model()"]
    WLM["whisper.load_model()"]
    WCI["warn_compatibility_issues()"]
    MM["modify_model()"]
    ENH["Enhanced Model"]
    
    LM --> WLM
    LM --> WCI
    WLM --> MM
    MM --> ENH
    ENH --> TR["transcribe()"]
    ENH --> TS["transcribe_stable()"]
    ENH --> TM["transcribe_minimal()"]
    ENH --> AL["align()"]
    ENH --> ALW["align_words()"]
    ENH --> REF["refine()"]
    ENH --> LOC["locate()"]
```

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | str | required | Model size: 'tiny', 'base', 'small', 'medium', 'large-v1', 'large-v2', 'large-v3' |
| `device` | str/torch.device | None | PyTorch device for model |
| `download_root` | str | "~/.cache/whisper" | Model download location |
| `in_memory` | bool | False | Preload weights to host memory |
| `cpu_preload` | bool | True | Load to CPU first to reduce GPU memory spike |
| `dq` | bool | False | Apply Dynamic Quantization (CPU only) |
| `engine` | str | None | Dynamic Quantization engine |

### Enhanced Methods

After loading, the model instance has these stable-ts methods added:

- `transcribe()` - Full transcription with timestamp stabilization [README.md:140-297]()
- `transcribe_stable()` - Alias for `transcribe()` with stable-ts enhancements
- `transcribe_minimal()` - Uses original Whisper transcribe with pre/post-processing [README.md:299-377]()
- `align()` - Align text with audio at word-level [README.md:904-1039]()
- `align_words()` - Faster alignment within segment boundaries [README.md:1041-1146]()
- `refine()` - Iteratively improve existing timestamps [README.md:1198-1274]()
- `locate()` - Find specific words in audio without full transcription [README.md:1959-2057]()

### Usage Example

```python
import stable_whisper

# Load model with CPU preload and dynamic quantization
model = stable_whisper.load_model('base', cpu_preload=True, dq=True)

# Full transcription with stability enhancements
result = model.transcribe('audio.mp3', vad=True)

# Alignment of known text
result = model.align('audio.mp3', 'Hello world', language='en')

# Refinement of existing timestamps
model.refine('audio.mp3', result)
```

Sources: [README.md:88-137](), [README.md:140-297](), [README.md:299-377]()

## Faster-Whisper Integration

Faster-Whisper uses CTranslate2 for 2-3x performance improvements. Stable-ts patches Faster-Whisper models similarly to vanilla Whisper using `modify_model()`.

### Loading Function: `load_faster_whisper()`

**Function Flow: load_faster_whisper()**
```mermaid
graph LR
    LFW["load_faster_whisper()"]
    FWWM["faster_whisper.WhisperModel()"]
    MM["modify_model()"]
    ENH["Enhanced FW Model"]
    
    LFW --> FWWM
    FWWM --> MM
    MM --> ENH
    ENH --> TR["transcribe()"]
    ENH --> TRS["transcribe_stable()"]
    ENH --> AL["align()"]
    ENH --> ALW["align_words()"]
    ENH --> REF["refine()"]
```

### Installation

```bash
pip install -U stable-ts[fw]
```

### Usage

```python
import stable_whisper

# Load Faster-Whisper model
model = stable_whisper.load_faster_whisper('base')

# Standard transcription
result = model.transcribe('audio.mp3')

# Batched transcription for higher throughput
result = model.transcribe('audio.mp3', batch_size=16)

# For versions < 2.18.0, use transcribe_stable()
result = model.transcribe_stable('audio.mp3')
```

### Command Line

```bash
stable-ts audio.mp3 -o audio.srt -fw
```

### Key Differences from Vanilla

| Aspect | Behavior |
|--------|----------|
| Performance | 2-3x faster transcription |
| Memory | Lower memory usage |
| Refinement | Significantly slower than vanilla |
| Backend | CTranslate2 (CPU/GPU) |
| Batching | Supports `BatchedInferencePipeline` with `batch_size` parameter |

### Backend-Specific Features

Faster-Whisper supports batched inference through `BatchedInferencePipeline`, which processes multiple audio segments in parallel. This is enabled by passing `batch_size` parameter to `transcribe()`:

```python
# Process 16 segments at once
result = model.transcribe('audio.mp3', batch_size=16)
```

Sources: [README.md:380-517](), [README.md:409-428]()

## Hugging Face Integration

The Hugging Face integration wraps `transformers.AutomaticSpeechRecognitionPipeline` in a `WhisperHF` class to provide up to 9x faster transcription while maintaining stable-ts functionality.

### Loading Function: `load_hf_whisper()`

**Function Flow: load_hf_whisper()**
```mermaid
graph LR
    LHF["load_hf_whisper()"]
    PL["pipeline('automatic-speech-recognition')"]
    WHF["WhisperHF wrapper"]
    ENH["Enhanced HF Model"]
    
    LHF --> PL
    PL --> WHF
    WHF --> ENH
    ENH --> TR["transcribe()"]
    ENH --> AL["align()"]
    ENH --> ALW["align_words()"]
    ENH --> REF["refine()"]
```

### WhisperHF Wrapper Class

The `WhisperHF` class wraps the Hugging Face pipeline and provides the unified interface:

```python
class WhisperHF:
    def __init__(self, pipeline, ...)
    def transcribe(self, audio, ...)  # Delegates to pipeline
    def align(self, audio, text, ...)
    def align_words(self, audio, result, ...)
    def refine(self, audio, result, ...)
```

### Installation

```bash
pip install -U stable-ts[hf]
```

### Usage

```python
import stable_whisper

# Load default HF model
model = stable_whisper.load_hf_whisper('base')

# Load specific HF model identifier
model = stable_whisper.load_hf_whisper('openai/whisper-base.en')

# Use with pipeline_kwargs for custom configuration
model = stable_whisper.load_hf_whisper(
    'base',
    pipeline_kwargs={'device': 0, 'torch_dtype': 'float16'}
)

# Transcribe
result = model.transcribe('audio.mp3')
```

### Command Line

```bash
stable-ts audio.mp3 -o audio.srt -hw
```

### Key Features

| Aspect | Details |
|--------|---------|
| Performance | Up to 9x faster than vanilla Whisper |
| Backend | PyTorch with optimized transformers pipeline |
| Model Support | All Whisper models on Hugging Face Hub |
| Configuration | Supports `pipeline_kwargs` for custom setup |

Sources: [README.md:522-546]()

## MLX Integration

MLX-Whisper is optimized for Apple Silicon (M1/M2/M3) devices. The `WhisperMLX` wrapper class provides stable-ts functionality with MLX backend optimizations.

### Loading Function: `load_mlx_whisper()`

**Function Flow: load_mlx_whisper()**
```mermaid
graph LR
    LMLX["load_mlx_whisper()"]
    MLX["mlx_whisper.load_model()"]
    WMLX["WhisperMLX wrapper"]
    ENH["Enhanced MLX Model"]
    
    LMLX --> MLX
    MLX --> WMLX
    WMLX --> ENH
    ENH --> TR["transcribe()"]
    ENH --> AL["align()"]
    ENH --> ALW["align_words()"]
    ENH --> REF["refine()"]
```

### WhisperMLX Wrapper Class

The `WhisperMLX` class wraps the MLX model and provides the unified interface:

```python
class WhisperMLX:
    def __init__(self, model, ...)
    def transcribe(self, audio, ...)  # Delegates to mlx_whisper
    def align(self, audio, text, ...)
    def align_words(self, audio, result, ...)
    def refine(self, audio, result, ...)
```

### Installation

```bash
pip install -U stable-ts[mlx]
```

### Usage

```python
import stable_whisper

# Load MLX model (requires Apple Silicon)
model = stable_whisper.load_mlx_whisper('base')

# Transcribe with MLX optimizations
result = model.transcribe('audio.mp3')
```

### Command Line

```bash
stable-ts audio.mp3 -o audio.srt -mlx
```

### Key Features

| Aspect | Details |
|--------|---------|
| Hardware | Optimized for Apple Silicon (M1/M2/M3) |
| Backend | MLX framework |
| Performance | Leverages Metal acceleration |
| Memory | Efficient unified memory usage |

Sources: [README.md:550-572]()

## Generic Model Support

The `transcribe_any()` function allows integration with non-Whisper ASR models while still benefiting from stable-ts preprocessing and postprocessing capabilities.

### Function: `transcribe_any()`

**Generic ASR Integration Flow**
```mermaid
graph TB
    subgraph Input["Input Processing"]
        AUD["Audio Input"]
        AL["AudioLoader"]
        PP["Preprocessing"]
    end
    
    subgraph External["External ASR"]
        ASR["inference_func()"]
        RES["Raw Transcription"]
    end
    
    subgraph StableTS["stable-ts Processing"]
        TA["transcribe_any()"]
        ALIGN["Aligner"]
        SUPP["Silence Suppression"]
        REG["Regrouping"]
    end
    
    subgraph Output["Output"]
        WR["WhisperResult"]
    end
    
    AUD --> AL
    AL --> PP
    PP --> ASR
    PP --> TA
    ASR --> RES
    RES --> TA
    TA --> ALIGN
    ALIGN --> SUPP
    SUPP --> REG
    REG --> WR
```

### Integration Requirements

To use `transcribe_any()`, you need:

1. **Inference Function**: A function that takes audio and returns segments with text and timestamps
2. **Format Converter**: Convert ASR output to stable-ts compatible format
3. **Configuration**: Specify language and other parameters

### Usage Example

```python
from stable_whisper import transcribe_any

def my_asr_inference(audio):
    # Your ASR model inference here
    # Return list of dicts with 'text', 'start', 'end'
    return [
        {'text': 'Hello world', 'start': 0.0, 'end': 1.5},
        {'text': 'How are you', 'start': 2.0, 'end': 3.5}
    ]

# Transcribe with preprocessing and postprocessing
result = transcribe_any(
    inference_func=my_asr_inference,
    audio='audio.mp3',
    language='en',
    vad=True,  # Use VAD for silence detection
    regroup=True  # Apply regrouping algorithm
)

# Use all WhisperResult methods
result.to_srt_vtt('output.srt')
```

### Available Preprocessing Options

- Audio denoising (Demucs, DeepFilterNet, noisereduce)
- Voice frequency filtering (200-5000 Hz)
- Silence detection (VAD or non-VAD)

### Available Postprocessing Options

- Silence suppression and timestamp adjustment
- Word-level timestamp alignment (if ASR provides word tokens)
- Regrouping algorithms
- All WhisperResult manipulation methods

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `inference_func` | Callable | Function that performs ASR inference |
| `audio` | str/array | Audio input |
| `language` | str | Language code |
| `vad` | bool/dict | Enable Silero VAD |
| `regroup` | str/bool | Apply regrouping algorithm |
| `suppress_silence` | bool | Adjust timestamps based on silence |

Sources: [README.md:2362-2363]()

## Model Selection Guide

### Feature Comparison Matrix

| Feature | Vanilla Whisper | Faster-Whisper | HF Whisper | MLX Whisper |
|---------|-----------------|----------------|------------|-------------|
| **Performance** | Baseline | 2-3x faster | Up to 9x faster | Optimized for Apple Silicon |
| **Backend** | PyTorch | CTranslate2 | Transformers | MLX |
| **Hardware** | CPU/GPU | CPU/GPU | CPU/GPU | Apple Silicon only |
| **Refinement Speed** | Fast | Significantly slower | Medium | Medium |
| **Memory Usage** | High | Lower | Medium | Optimized (unified) |
| **Batching** | No | Yes (`batch_size`) | Pipeline batching | No |
| **Installation** | `stable-ts` | `stable-ts[fw]` | `stable-ts[hf]` | `stable-ts[mlx]` |
| **Loading Function** | `load_model()` | `load_faster_whisper()` | `load_hf_whisper()` | `load_mlx_whisper()` |
| **Integration Method** | `modify_model()` | `modify_model()` | `WhisperHF` wrapper | `WhisperMLX` wrapper |
| **CLI Flag** | (none/default) | `-fw` | `-hw` | `-mlx` |
| **locate() Support** | ✓ | ✓ | ✓ | ✗ |

### Decision Tree

**Model Backend Selection**
```mermaid
graph TD
    Start["Choose Backend"] --> HW{"Hardware\nType?"}
    
    HW -->|"Apple Silicon\nM1/M2/M3"| MLX["MLX Whisper\nload_mlx_whisper()"]
    HW -->|"NVIDIA GPU"| GPU["GPU Options"]
    HW -->|"CPU Only"| CPU["CPU Options"]
    
    GPU --> GPUQ{"Primary\nGoal?"}
    GPUQ -->|"Maximum Speed"| HF["HF Whisper\nload_hf_whisper()\n9x faster"]
    GPUQ -->|"Balance"| FWG["Faster-Whisper\nload_faster_whisper()\n2-3x faster"]
    GPUQ -->|"Need Refinement"| VG["Vanilla Whisper\nload_model()\nBest refinement"]
    
    CPU --> CPUQ{"Memory\nConstraint?"}
    CPUQ -->|"Limited Memory"| FWC["Faster-Whisper\nload_faster_whisper()\nLower memory"]
    CPUQ -->|"Need Speed"| DQ["Vanilla with DQ\nload_model(dq=True)"]
    CPUQ -->|"Need Accuracy"| VC["Vanilla Whisper\nload_model()"]
```

### Backend-Specific Considerations

**Vanilla Whisper**
- Best choice when using `refine()` extensively
- Full feature support including `locate()`
- Highest memory usage
- Use `dq=True` for CPU optimization
- Use `cpu_preload=True` to reduce GPU memory spikes

**Faster-Whisper**
- Best for production transcription workloads
- Supports batched inference (`batch_size` parameter)
- Significantly slower refinement operations
- Lower memory footprint
- CTranslate2 backend provides good CPU performance

**HF Whisper**
- Best for maximum transcription speed
- Leverages transformers optimizations
- Access to all models on Hugging Face Hub
- Supports custom `pipeline_kwargs`
- Good for research and experimentation

**MLX Whisper**
- Only option for Apple Silicon optimization
- Efficient unified memory architecture
- Metal acceleration
- No `locate()` support currently

### Quick Reference Commands

```bash
# Vanilla Whisper
stable-ts audio.mp3 -o output.srt

# Faster-Whisper with batching
stable-ts audio.mp3 -o output.srt -fw --batch_size 16

# HF Whisper
stable-ts audio.mp3 -o output.srt -hw

# MLX Whisper (Apple Silicon)
stable-ts audio.mp3 -o output.srt -mlx
```

Sources: [README.md:88-137](), [README.md:380-517](), [README.md:522-546](), [README.md:550-572]()

## Integration Implementation Details

The stable-ts library implements model integrations by patching or wrapping the original model implementations. This approach allows it to maintain a consistent interface while leveraging the specific features of each backend.

```mermaid
classDiagram
    class WhisperResult {
        +segments: List[Segment]
        +language: str
        +to_srt_vtt()
        +to_ass()
        +to_tsv()
        +to_txt()
        +save_as_json()
    }
    
    class ModelLoader {
        +load_model()
        +load_faster_whisper()
        +load_hf_whisper()
        +load_mlx_whisper()
    }
    
    class TranscriptionEngine {
        +transcribe()
        +align()
        +align_words()
        +refine()
        +locate()
    }
    
    class AudioPreprocessing {
        +denoising
        +voice_isolation
        +vad
    }
    
    class PostProcessing {
        +suppress_silence
        +timestamp_refinement
        +regrouping
    }
    
    ModelLoader --> TranscriptionEngine : creates
    TranscriptionEngine --> AudioPreprocessing : uses
    TranscriptionEngine --> PostProcessing : applies
    TranscriptionEngine --> WhisperResult : produces
```

Each model implementation follows the same general pattern:
1. A loader function that initializes the appropriate model
2. Patching/wrapping the model to add stable-ts specific functionality
3. Implementing the common interface for transcription and post-processing

Sources: [README.md:88-91](), [README.md:374-396](), [README.md:514-536](), [README.md:542-563]()

## Use Cases for Different Model Integrations

Different model integrations are suitable for different use cases:

1. **Original Whisper**: Best for compatibility and when refinement is important
2. **Faster-Whisper**: Best for general performance improvement while maintaining feature parity
3. **HF Whisper**: Best for maximum speed improvement
4. **MLX Whisper**: Best for Apple Silicon devices
5. **Non-Whisper ASR**: Best when you need to use a specialized ASR system but still want timestamp stabilization

When selecting a model integration, consider your specific requirements for:
- Hardware compatibility
- Processing speed
- Memory usage
- Feature compatibility (especially refinement functionality)

Sources: [README.md:88-91](), [README.md:374-396](), [README.md:514-536](), [README.md:542-563](), [README.md:2362-2363]()

---

# Page: Original Whisper Integration

# Original Whisper Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/whisper_compatibility.py](stable_whisper/whisper_compatibility.py)
- [stable_whisper/whisper_word_level/original_whisper.py](stable_whisper/whisper_word_level/original_whisper.py)

</details>



## Purpose and Scope

This page documents how stable-ts integrates with and enhances the original OpenAI Whisper model. It covers the `load_model()` function, the `transcribe_stable()` and `transcribe_minimal()` transcription functions, and the `modify_model()` mechanism that adds enhanced methods to Whisper model instances.

For integration with other Whisper implementations, see [Faster-Whisper Integration](#4.2), [Hugging Face Integration](#4.3), and [MLX Integration](#4.4). For general alignment functionality that works across all backends, see [Alignment System](#3.1).

## Model Loading and Enhancement

### The `load_model()` Function

The `load_model()` function serves as the entry point for loading and enhancing an OpenAI Whisper model instance. It wraps the original `whisper.load_model()` with additional features and automatically applies stable-ts enhancements.

**Function signature:** [stable_whisper/whisper_word_level/original_whisper.py:953-1009]()

```mermaid
graph TB
    subgraph "User Code"
        USER["stable_whisper.load_model('base')"]
    end
    
    subgraph "load_model Function"
        PARAMS["Parameters:<br/>name, device, download_root,<br/>in_memory, cpu_preload, dq, engine"]
        CPU_LOAD["cpu_preload=True?"]
        WHISPER_LOAD["whisper.load_model()"]
        DEVICE_MOVE["model.to(device)"]
        MODIFY["modify_model(model)"]
        DQ_APPLY["Apply Dynamic Quantization"]
    end
    
    subgraph "Enhanced Model"
        ENHANCED["Whisper model with<br/>stable-ts methods"]
    end
    
    USER --> PARAMS
    PARAMS --> CPU_LOAD
    CPU_LOAD -->|Yes| WHISPER_LOAD
    WHISPER_LOAD --> DEVICE_MOVE
    CPU_LOAD -->|No| WHISPER_LOAD
    DEVICE_MOVE --> MODIFY
    MODIFY --> DQ_APPLY
    DQ_APPLY --> ENHANCED
    
    style MODIFY fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ENHANCED fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key features:**

| Feature | Description | Default |
|---------|-------------|---------|
| `cpu_preload` | Load model to CPU first, then move to target device to reduce GPU memory spike | `True` |
| `dq` | Apply Dynamic Quantization for CPU inference (reduces memory, increases speed) | `False` |
| `device` | Target device (`'cuda'` or `'cpu'`); auto-detected if not specified | Auto |
| `in_memory` | Preload model weights into host memory | `False` |

The function performs device handling by loading to CPU first if `cpu_preload=True`, which reduces peak GPU memory usage during model loading. If `dq=True`, it applies PyTorch dynamic quantization via `ptdq_linear()` to reduce model size for CPU inference.

**Sources:** [stable_whisper/whisper_word_level/original_whisper.py:953-1009](), [README.md:103-137]()

### The `modify_model()` Function

The `modify_model()` function is the core mechanism that transforms a vanilla Whisper model into an enhanced stable-ts model by replacing and adding methods.

```mermaid
graph LR
    subgraph "Vanilla Whisper Model"
        VANILLA["whisper.model.Whisper<br/>transcribe()<br/>detect_language()<br/>decode()"]
    end
    
    subgraph "modify_model Process"
        REPLACE["Replace transcribe()<br/>with transcribe_stable()"]
        ADD_MIN["Add transcribe_minimal()"]
        ADD_ORIG["Preserve original as<br/>transcribe_original()"]
        ADD_ALIGN["Add align()"]
        ADD_REFINE["Add refine()"]
        ADD_LOCATE["Add locate()"]
        ADD_ALIGN_W["Add align_words()"]
    end
    
    subgraph "Enhanced Model"
        ENHANCED["Whisper model with:<br/>transcribe() → transcribe_stable<br/>transcribe_minimal()<br/>transcribe_original()<br/>align()<br/>refine()<br/>locate()<br/>align_words()"]
    end
    
    VANILLA --> REPLACE
    REPLACE --> ADD_MIN
    ADD_MIN --> ADD_ORIG
    ADD_ORIG --> ADD_ALIGN
    ADD_ALIGN --> ADD_REFINE
    ADD_REFINE --> ADD_LOCATE
    ADD_LOCATE --> ADD_ALIGN_W
    ADD_ALIGN_W --> ENHANCED
    
    style VANILLA fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ENHANCED fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Method transformations:** [stable_whisper/whisper_word_level/original_whisper.py:931-949]()

| Original Method | Enhanced Method | Purpose |
|----------------|-----------------|---------|
| `transcribe()` | `transcribe_stable()` | Replaces original with enhanced version |
| N/A | `transcribe_minimal()` | Adds wrapper around original transcription |
| `transcribe()` | `transcribe_original()` | Preserves access to original method |
| N/A | `align()` | Adds text-audio alignment capability |
| N/A | `refine()` | Adds timestamp refinement capability |
| N/A | `locate()` | Adds word localization capability |
| N/A | `align_words()` | Adds confined word alignment |

The transformation uses `types.MethodType` to bind functions to the model instance, making them appear as native methods.

**Sources:** [stable_whisper/whisper_word_level/original_whisper.py:931-949]()

## Transcription Functions

### `transcribe_stable()` - Enhanced Transcription

The `transcribe_stable()` function is the primary transcription method that provides stable-ts's enhanced word-level timing capabilities. It replaces the original `whisper.transcribe()` with a modified decoding strategy and extensive pre/post-processing.

```mermaid
graph TB
    subgraph "Inputs"
        AUDIO["audio:<br/>str/ndarray/Tensor/bytes/AudioLoader"]
        PARAMS["Parameters:<br/>temperature, word_timestamps,<br/>suppress_silence, vad, etc."]
    end
    
    subgraph "Preprocessing"
        AUDIO_LOAD["AudioLoader<br/>format conversion, streaming"]
        DENOISE["Denoiser<br/>(optional)"]
        VOICE_FREQ["Voice Frequency Filter<br/>200-5000 Hz (optional)"]
        NSP["NonSpeechPredictor<br/>VAD or quantization-based"]
    end
    
    subgraph "Core Transcription Loop"
        CHUNK["Process 30s audio chunks"]
        MEL["log_mel_spectrogram()"]
        DETECT_LANG["detect_language()"]
        DECODE["decode_with_fallback()<br/>temperature fallback mechanism"]
        TOKENS["Extract tokens<br/>and timestamps"]
    end
    
    subgraph "Word Timing"
        WORD_TS["add_word_timestamps_stable()<br/>cross-attention + DTW"]
    end
    
    subgraph "Post-Processing"
        SUPPRESS["Suppress silence<br/>adjust timestamps"]
        REGROUP["Regroup segments<br/>(if enabled)"]
        RESULT["WhisperResult"]
    end
    
    AUDIO --> AUDIO_LOAD
    PARAMS --> AUDIO_LOAD
    AUDIO_LOAD --> DENOISE
    DENOISE --> VOICE_FREQ
    VOICE_FREQ --> NSP
    
    NSP --> CHUNK
    CHUNK --> MEL
    MEL --> DETECT_LANG
    DETECT_LANG --> DECODE
    DECODE --> TOKENS
    
    TOKENS --> WORD_TS
    WORD_TS --> SUPPRESS
    NSP -.silence timings.-> SUPPRESS
    SUPPRESS --> REGROUP
    REGROUP --> RESULT
    
    style NSP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WORD_TS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RESULT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key architectural components:**

**1. Audio Processing Pipeline:**
- `AudioLoader` [stable_whisper/audio.py]() handles format conversion and optional streaming
- Optional denoising via Demucs, DeepFilterNet, or noisereduce
- Optional voice frequency filtering (200-5000 Hz bandpass)
- `NonSpeechPredictor` [stable_whisper/stabilization.py]() detects silence using VAD or quantization

**2. Decoding Strategy:** [stable_whisper/whisper_word_level/original_whisper.py:349-393]()

The `decode_with_fallback()` inner function implements temperature-based fallback:
- Attempts decoding with temperatures from tuple (default: 0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
- Falls back to next temperature if compression ratio or log probability thresholds exceeded
- Calls `decode_stable()` which handles the actual decoding and optional timestamp token suppression

**3. Word Timestamp Extraction:**
- `add_word_timestamps_stable()` [stable_whisper/timing.py]() extracts word-level timestamps
- Uses cross-attention weights and dynamic time warping (DTW)
- Supports dynamic head selection and multiple model ensemble via `extra_models`

**4. Silence Suppression:**
- Adjusts timestamps based on `NonSpeechPredictor` output
- Segment-level via `Segment.suppress_silence()` [stable_whisper/result.py]()
- Word-level adjustment when `suppress_word_ts=True`

**Major parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `word_timestamps` | bool | `True` | Enable word-level timestamp extraction |
| `suppress_silence` | bool | `True` | Adjust timestamps based on detected silence |
| `vad` | bool/dict | `False` | Use Silero VAD instead of quantization-based detection |
| `regroup` | bool/str | `True` | Apply regrouping algorithm to segments |
| `temperature` | float/tuple | `(0.0, 0.2, ...)` | Sampling temperatures with fallback |
| `dynamic_heads` | bool/int/str | `None` | Find optimal attention heads at runtime |
| `extra_models` | list | `None` | Additional models for ensemble alignment |
| `resume` | WhisperResult/str | `None` | Resume from incomplete transcription |

**Sources:** [stable_whisper/whisper_word_level/original_whisper.py:27-781](), [README.md:140-297]()

### `transcribe_minimal()` - Original Whisper Wrapper

The `transcribe_minimal()` function provides a lighter-weight alternative that wraps the original `whisper.transcribe()` while still enabling stable-ts's preprocessing and postprocessing.

```mermaid
graph TB
    subgraph "transcribe_minimal Flow"
        INPUT["audio + parameters"]
        PREP["Preprocessing:<br/>denoiser, only_voice_freq"]
        WHISPER["whisper.transcribe()<br/>(original implementation)"]
        WRAP["transcribe_any() wrapper"]
        POST["Postprocessing:<br/>suppress_silence, regroup"]
        OUTPUT["WhisperResult"]
    end
    
    INPUT --> PREP
    PREP --> WHISPER
    WHISPER --> WRAP
    WRAP --> POST
    POST --> OUTPUT
    
    style WHISPER fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WRAP fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key differences from `transcribe_stable()`:**

| Aspect | `transcribe_stable()` | `transcribe_minimal()` |
|--------|----------------------|------------------------|
| Base implementation | Custom decoding loop | Original `whisper.transcribe()` |
| Decoding strategy | Modified with fallback | Original Whisper decoding |
| Word timestamps | `add_word_timestamps_stable()` | Original Whisper method |
| Performance | Slower, more features | Faster, fewer features |
| Use case | Production, best quality | Quick testing, compatibility |

**Implementation:** [stable_whisper/whisper_word_level/original_whisper.py:784-928]()

The function delegates to `transcribe_any()` [stable_whisper/non_whisper.py](), which is a generic wrapper that:
1. Applies preprocessing (denoising, voice frequency filtering)
2. Calls the inference function (`whisper.transcribe`)
3. Applies postprocessing (silence suppression, regrouping)
4. Returns `WhisperResult`

**Sources:** [stable_whisper/whisper_word_level/original_whisper.py:784-928](), [README.md:299-377]()

## Enhanced Method Additions

When `modify_model()` is called, several additional methods are bound to the model instance:

### Alignment Methods

**`align()`** - Full text-to-audio alignment at word level. Significantly faster than transcription when you already have correct text. See [Alignment System](#3.1) for details.

**`align_words()`** - Confined alignment that operates within existing segment boundaries. Even faster than `align()` when segment timestamps are accurate.

**Sources:** [stable_whisper/whisper_word_level/original_whisper.py:945-949]()

### Refinement Method

**`refine()`** - Iteratively improves existing timestamps by muting portions of audio and monitoring token probabilities. See [Timestamp Refinement](#3.2) for details.

**Sources:** [stable_whisper/whisper_word_level/original_whisper.py:947]()

### Localization Method

**`locate()`** - Finds precise timestamps for specific words or phrases in audio. Only available for original Whisper models (not faster-whisper, HF, or MLX).

**Sources:** [stable_whisper/whisper_word_level/original_whisper.py:948]()

## Integration with Whisper Compatibility Layer

The stable-ts integration relies on the `whisper_compatibility` module to abstract Whisper version differences and provide fallback implementations.

```mermaid
graph TB
    subgraph "stable_whisper Code"
        LOAD_MODEL["load_model()"]
        TRANSCRIBE["transcribe_stable()"]
        MODIFY["modify_model()"]
    end
    
    subgraph "whisper_compatibility Module"
        CHECK["IS_WHISPER_AVAILABLE"]
        IMPORT["Import Whisper:<br/>whisper.audio<br/>whisper.tokenizer<br/>whisper.model"]
        CONSTANTS["Constants:<br/>SAMPLE_RATE, N_FRAMES,<br/>HOP_LENGTH, etc."]
        FUNCTIONS["Functions:<br/>log_mel_spectrogram()<br/>pad_or_trim()<br/>get_tokenizer()"]
        WARN["warn_compatibility_issues()"]
    end
    
    subgraph "OpenAI Whisper"
        WHISPER_PKG["whisper package<br/>versions 20230314-20250625"]
    end
    
    LOAD_MODEL --> CHECK
    TRANSCRIBE --> FUNCTIONS
    TRANSCRIBE --> WARN
    MODIFY --> IMPORT
    
    CHECK -->|True| IMPORT
    CHECK -->|False| CONSTANTS
    IMPORT --> WHISPER_PKG
    CONSTANTS -.fallback implementations.-> FUNCTIONS
    
    style CHECK fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WARN fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key compatibility features:** [stable_whisper/whisper_compatibility.py]()

1. **Version Detection and Warnings:**
   - `warn_compatibility_issues()` checks installed Whisper version against compatible versions [stable_whisper/whisper_compatibility.py:246-273]()
   - Compatible versions: `20230314`, `20230918`, `20231105`, `20231106`, `20231117`, `20240927`, `20240930`, `20250625`

2. **Import Strategy:**
   - If Whisper is available: imports from `whisper` package [stable_whisper/whisper_compatibility.py:58-76]()
   - If not available: provides fallback implementations and raises helpful errors [stable_whisper/whisper_compatibility.py:78-243]()

3. **Unified Tokenizer Access:**
   - `get_tokenizer()` abstracts differences across Whisper versions [stable_whisper/whisper_compatibility.py:310-335]()
   - Handles parameter changes (e.g., `num_languages` parameter added in later versions)

**Sources:** [stable_whisper/whisper_compatibility.py:1-353](), [stable_whisper/whisper_word_level/original_whisper.py:9-21]()

## Usage Examples

### Basic Transcription

```python
import stable_whisper

# Load and automatically enhance model
model = stable_whisper.load_model('base')

# Transcribe with enhanced features
result = model.transcribe('audio.mp3')

# Save as subtitle file
result.to_srt_vtt('audio.srt')
```

### Advanced Configuration

```python
# Load with specific device and quantization
model = stable_whisper.load_model(
    'large-v3',
    device='cuda:0',
    cpu_preload=True,  # Reduce GPU memory spike
    dq=False  # No quantization for GPU
)

# Transcribe with custom settings
result = model.transcribe(
    'audio.mp3',
    vad=True,  # Use Silero VAD
    suppress_silence=True,
    regroup='da',  # Default algorithm
    word_timestamps=True,
    dynamic_heads=True,  # Find optimal attention heads
    temperature=(0.0, 0.2, 0.4),  # Custom fallback temperatures
)
```

### Using Original Whisper Method

```python
model = stable_whisper.load_model('base')

# Access original Whisper transcription
original_result = model.transcribe_original('audio.mp3')

# Or use minimal wrapper
minimal_result = model.transcribe_minimal('audio.mp3', vad=True)
```

**Sources:** [README.md:85-99](), [stable_whisper/whisper_word_level/original_whisper.py:228-235]()

---

# Page: Faster-Whisper Integration

# Faster-Whisper Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/whisper_compatibility.py](stable_whisper/whisper_compatibility.py)

</details>



## Purpose and Scope

This page documents the integration of [Faster-Whisper](https://github.com/guillaumekln/faster-whisper), a CTranslate2-based reimplementation of OpenAI's Whisper model, into the stable-ts framework. Faster-Whisper provides significantly improved inference performance compared to the original Whisper implementation while maintaining compatibility with stable-ts's enhanced timestamp accuracy features.

This page covers model loading, transcription with batch processing support, and integration-specific considerations. For details on the alignment system that works across all backends, see [Alignment System](#3.1). For configuration options applicable to all backends, see [Configuration and Options System](#2.3). For comparison with the original Whisper integration, see [Original Whisper Integration](#4.1).

**Key Integration Features:**
- CTranslate2-optimized inference for faster transcription
- Batch processing support via `BatchedInferencePipeline`
- Unified interface compatible with stable-ts operations
- Automatic model enhancement with word-level timestamp methods

---

## Installation and Model Loading

### Installation

Faster-Whisper support requires additional dependencies installed via:

```bash
pip install -U stable-ts[fw]
```

This installs the `faster-whisper` package along with its CTranslate2 backend dependencies.

**Sources:** [README.md:383-386]()

### Loading Models

Models are loaded using the `load_faster_whisper()` function, which returns an enhanced `faster_whisper.WhisperModel` instance:

```python
import stable_whisper

model = stable_whisper.load_faster_whisper('base')
```

#### Load Function Signature

The `load_faster_whisper()` function accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_size_or_path` | str | Model size identifier ('tiny', 'base', 'small', 'medium', 'large', 'large-v2', 'large-v3') or path to model files |
| `**model_init_options` | dict | Additional options passed to `faster_whisper.WhisperModel` constructor (e.g., `device`, `compute_type`, `cpu_threads`) |

**Example with Options:**

```python
# Load model with specific device and compute type
model = stable_whisper.load_faster_whisper(
    'base',
    device='cuda',
    compute_type='float16',
    cpu_threads=4
)
```

**Sources:** [README.md:410-428]()

---

## Enhanced Model Architecture

### Model Wrapping Flow

```mermaid
graph TB
    subgraph "Loading Phase"
        USER["User calls<br/>load_faster_whisper()"]
        FW_INIT["faster_whisper.WhisperModel<br/>instantiation"]
        COMPAT["whisper_compatibility<br/>get_tokenizer()"]
    end
    
    subgraph "Enhancement Phase"
        MODIFY["modify_model()<br/>adds enhanced methods"]
        INJECT_TRANS["inject transcribe()"]
        INJECT_ALIGN["inject align()"]
        INJECT_REFINE["inject refine()"]
        INJECT_ALIGN_W["inject align_words()"]
    end
    
    subgraph "Result"
        ENHANCED["Enhanced WhisperModel<br/>with stable-ts methods"]
        TRANS_METHOD["transcribe()"]
        ALIGN_METHOD["align()"]
        REFINE_METHOD["refine()"]
        ALIGN_W_METHOD["align_words()"]
    end
    
    USER --> FW_INIT
    FW_INIT --> COMPAT
    COMPAT --> MODIFY
    
    MODIFY --> INJECT_TRANS
    MODIFY --> INJECT_ALIGN
    MODIFY --> INJECT_REFINE
    MODIFY --> INJECT_ALIGN_W
    
    INJECT_TRANS --> TRANS_METHOD
    INJECT_ALIGN --> ALIGN_METHOD
    INJECT_REFINE --> REFINE_METHOD
    INJECT_ALIGN_W --> ALIGN_W_METHOD
    
    TRANS_METHOD --> ENHANCED
    ALIGN_METHOD --> ENHANCED
    REFINE_METHOD --> ENHANCED
    ALIGN_W_METHOD --> ENHANCED
```

**Sources:** [README.md:410-428](), [stable_whisper/whisper_compatibility.py:310-336]()

### Compatibility Layer

The `whisper_compatibility` module provides a unified interface for accessing tokenizers and handling language codes across different Whisper implementations:

```mermaid
graph LR
    subgraph "Compatibility Functions"
        GET_TOK["get_tokenizer()"]
        GET_LANG["get_valid_language()"]
        IS_FW_PT["is_faster_whisper_on_pt()"]
    end
    
    subgraph "Faster-Whisper Specific"
        FW_TOK["faster_whisper.tokenizer.Tokenizer"]
        FW_CODES["_LANGUAGE_CODES"]
        FW_PARAMS["model.hf_tokenizer"]
    end
    
    subgraph "Unified Access"
        MODEL["Enhanced Model"]
        TOKENIZER["Tokenizer Instance"]
        LANG_CODE["Normalized Language"]
    end
    
    GET_TOK --> FW_TOK
    GET_TOK --> FW_PARAMS
    GET_LANG --> FW_CODES
    IS_FW_PT --> MODEL
    
    FW_TOK --> TOKENIZER
    FW_CODES --> LANG_CODE
    FW_PARAMS --> TOKENIZER
    
    TOKENIZER --> MODEL
    LANG_CODE --> MODEL
```

**Key Compatibility Functions:**

| Function | Purpose | File Location |
|----------|---------|---------------|
| `get_tokenizer()` | Returns appropriate tokenizer for faster-whisper models | [whisper_compatibility.py:310-336]() |
| `get_valid_language()` | Normalizes language codes for faster-whisper | [whisper_compatibility.py:276-308]() |
| `is_faster_whisper_on_pt()` | Checks if faster-whisper uses PyTorch backend | [whisper_compatibility.py:32-41]() |

**Sources:** [stable_whisper/whisper_compatibility.py:32-41](), [stable_whisper/whisper_compatibility.py:276-336]()

---

## Transcription with Faster-Whisper

### Standard Transcription

The enhanced `transcribe()` method maintains the same interface as other backends while leveraging faster-whisper's optimized inference:

```python
result = model.transcribe('audio.mp3')
result.to_srt_vtt('audio.srt')
```

**Method Signature Overview:**

The transcribe method accepts all standard stable-ts options including:
- Audio preprocessing (denoising, VAD, frequency filtering)
- Timestamp adjustment (silence suppression)
- Post-processing (regrouping, word timestamps)
- Progress tracking

**Sources:** [README.md:388-397](), [README.md:431-517]()

### Batch Processing

Faster-Whisper supports batch processing for improved throughput via the `BatchedInferencePipeline`:

```python
# Enable batch processing with specified batch size
result = model.transcribe('audio.mp3', batch_size=16)
```

**Batch Processing Architecture:**

```mermaid
graph TB
    subgraph "Input Processing"
        AUDIO["Audio Input"]
        LOADER["AudioLoader<br/>chunk management"]
        CHUNKS["Audio Chunks<br/>30-second segments"]
    end
    
    subgraph "Batch Inference Pipeline"
        BATCH_CONFIG["batch_size parameter"]
        BIP["BatchedInferencePipeline"]
        MEL_BATCH["Batch Mel Spectrograms"]
        ENCODE_BATCH["Parallel Encoding"]
        DECODE_BATCH["Parallel Decoding"]
    end
    
    subgraph "Output Processing"
        SEGMENTS["Segment Results"]
        WORD_TS["Word Timestamps"]
        POST_PROC["Post-processing<br/>silence suppression, regroup"]
        RESULT["WhisperResult"]
    end
    
    AUDIO --> LOADER
    LOADER --> CHUNKS
    CHUNKS --> BATCH_CONFIG
    
    BATCH_CONFIG --> BIP
    CHUNKS --> BIP
    BIP --> MEL_BATCH
    MEL_BATCH --> ENCODE_BATCH
    ENCODE_BATCH --> DECODE_BATCH
    
    DECODE_BATCH --> SEGMENTS
    SEGMENTS --> WORD_TS
    WORD_TS --> POST_PROC
    POST_PROC --> RESULT
```

**Batch Size Recommendations:**

| Use Case | Recommended Batch Size | Notes |
|----------|------------------------|-------|
| Real-time processing | 1-4 | Lower latency, minimal memory |
| General transcription | 8-16 | Balance of speed and memory |
| Batch processing | 16-32 | Maximum throughput, higher memory |
| Limited VRAM | 1-8 | Prevent out-of-memory errors |

**Sources:** [README.md:392-397]()

### Version Compatibility

For versions of stable-ts prior to 2.18.0, the method was named `transcribe_stable()`:

```python
# For stable-ts < 2.18.0
result = model.transcribe_stable('audio.mp3')
```

The functionality is identical; the method was renamed to `transcribe()` for consistency across backends.

**Sources:** [README.md:395-397]()

---

## Transcription Options

### Faster-Whisper Specific Parameters

The following table shows parameters specific to or particularly relevant for faster-whisper:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `batch_size` | int | None | Batch size for `BatchedInferencePipeline`; enables parallel processing |
| `check_sorted` | bool | True | Raise error if timestamps from faster-whisper are not in ascending order |
| `language` | str | None | Language code (validated against faster-whisper's supported languages) |

### Common Stable-ts Options

All preprocessing and post-processing options are supported:

| Option Category | Examples |
|----------------|----------|
| **Preprocessing** | `denoiser`, `only_voice_freq`, `vad`, `vad_threshold` |
| **Word Timestamps** | `word_timestamps=True` (default), word-level timing extraction |
| **Silence Suppression** | `suppress_silence=True`, `suppress_word_ts=True`, `min_word_dur` |
| **Regrouping** | `regroup=True` (default), segment boundary optimization |
| **Progress** | `verbose`, `progress_callback` |

**Sources:** [README.md:441-503]()

### Configuration Example

```python
result = model.transcribe(
    'audio.mp3',
    # Faster-whisper specific
    batch_size=16,
    check_sorted=True,
    
    # Preprocessing
    vad=True,
    vad_threshold=0.35,
    denoiser='demucs',
    
    # Post-processing
    suppress_silence=True,
    regroup=True,
    
    # Decoding options
    language='en',
    beam_size=5
)
```

**Sources:** [README.md:431-517]()

---

## Alignment with Faster-Whisper

### Standard Alignment

The `align()` method works with faster-whisper models to align plain text with audio at word-level:

```python
text = 'This is the text to align with audio.'
result = model.align('audio.mp3', text, language='en')
```

**Alignment Flow with Faster-Whisper:**

```mermaid
graph TB
    subgraph "Input"
        AUDIO["Audio File"]
        TEXT["Plain Text or WhisperResult"]
        LANG["Language Code"]
    end
    
    subgraph "Tokenization"
        TOKENIZER["faster_whisper.tokenizer.Tokenizer"]
        ENCODE["encode()<br/>text to tokens"]
        SPLIT["split_word_tokens()<br/>segment to word-level"]
    end
    
    subgraph "Inference"
        ALIGNER["Aligner Class"]
        FW_INFERENCE["faster_whisper specific<br/>model.add_word_timestamps()"]
        CROSS_ATTN["Cross-attention Analysis"]
        DTW["Dynamic Time Warping"]
    end
    
    subgraph "Quality Control"
        FALLBACK["Fallback Mechanism<br/>duration checks"]
        REDO["Re-align poor segments"]
    end
    
    subgraph "Output"
        WORD_TIMINGS["BasicWordTiming objects"]
        SUPPRESS["Silence Suppression"]
        REGROUP["Regrouping"]
        RESULT["WhisperResult"]
    end
    
    AUDIO --> ALIGNER
    TEXT --> ENCODE
    LANG --> TOKENIZER
    
    TOKENIZER --> ENCODE
    ENCODE --> SPLIT
    SPLIT --> ALIGNER
    
    ALIGNER --> FW_INFERENCE
    FW_INFERENCE --> CROSS_ATTN
    CROSS_ATTN --> DTW
    DTW --> WORD_TIMINGS
    
    WORD_TIMINGS --> FALLBACK
    FALLBACK --> REDO
    REDO --> FW_INFERENCE
    
    FALLBACK --> SUPPRESS
    SUPPRESS --> REGROUP
    REGROUP --> RESULT
```

### Faster-Whisper Alignment Features

Unlike vanilla Whisper models, faster-whisper models use their native `add_word_timestamps()` method during alignment:

- **Native Implementation:** Leverages CTranslate2's optimized attention mechanisms
- **No Gap Padding:** The `gap_padding` and `presplit` parameters are ignored for faster-whisper models
- **Consistent API:** Same interface and parameters as other backends

**Sources:** [README.md:1002-1006](), [README.md:1123-1127]()

### Alignment Options

Key alignment parameters (all backends including faster-whisper):

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `token_step` | int | 100 | Max tokens to align per pass; higher reduces misalignment |
| `max_word_dur` | float | 3.0 | Global maximum word duration for re-alignment |
| `word_dur_factor` | float | 2.0 | Local maximum = factor × local median duration |
| `fast_mode` | bool | False | Speed up by using stricter duration limits |
| `nonspeech_skip` | float | 5.0 | Skip non-speech sections ≥ this duration (seconds) |
| `dynamic_heads` | bool/int/str | None | Find optimal attention heads at runtime |

**Sources:** [README.md:926-1013]()

---

## Refinement with Faster-Whisper

### Performance Considerations

**Important:** Refinement operations are significantly slower on faster-whisper models compared to vanilla Whisper models. This is documented in the README:

> Refinement is slower on Faster-Whisper models than on vanilla models (i.e. ones loaded with `stable_whisper.load_model()`)

```python
# Refinement works but is slower
model.refine('audio.mp3', result)
```

### Why Refinement is Slower

```mermaid
graph LR
    subgraph "Vanilla Whisper"
        V_MODEL["PyTorch Model"]
        V_MUTE["Direct Audio Muting"]
        V_INFERENCE["Forward Pass"]
        V_PROBS["Token Probabilities"]
    end
    
    subgraph "Faster-Whisper"
        F_MODEL["CTranslate2 Model"]
        F_CONVERT["Audio Conversion"]
        F_INFERENCE["CTranslate2 Inference"]
        F_EXTRACT["Extract Probabilities"]
    end
    
    V_MODEL --> V_MUTE
    V_MUTE --> V_INFERENCE
    V_INFERENCE --> V_PROBS
    
    F_MODEL --> F_CONVERT
    F_CONVERT --> F_INFERENCE
    F_INFERENCE --> F_EXTRACT
    F_EXTRACT --> V_PROBS
    
    style F_CONVERT fill:#ffeeee
    style F_EXTRACT fill:#ffeeee
```

The additional conversion overhead between PyTorch tensors and CTranslate2's internal format makes iterative refinement slower compared to vanilla models where audio can be directly manipulated in PyTorch.

**Recommendation:** For workflows requiring extensive refinement, consider using vanilla Whisper models loaded via `load_model()` instead. See [Original Whisper Integration](#4.1).

**Sources:** [README.md:387](), [README.md:1263]()

---

## CLI Usage

### Basic Transcription

```bash
stable-ts audio.mp3 -o audio.srt -fw
```

The `-fw` flag instructs the CLI to use faster-whisper backend.

### With Batch Processing

```bash
stable-ts audio.mp3 -o audio.srt -fw --batch_size 16
```

### With Preprocessing Options

```bash
stable-ts audio.mp3 -o audio.srt -fw \
    --batch_size 16 \
    --vad true \
    --denoiser demucs \
    --language en
```

**Sources:** [README.md:400-405]()

---

## Backend Detection and Model Type

### Checking Model Type

When working with generic model objects, you can check if a model is a faster-whisper instance:

```python
from faster_whisper import WhisperModel

is_faster = isinstance(model, WhisperModel)
```

### PyTorch Backend Detection

Faster-Whisper can use either a pure CTranslate2 backend or a PyTorch-based backend. The compatibility layer provides detection:

```python
from stable_whisper.whisper_compatibility import is_faster_whisper_on_pt

if is_faster_whisper_on_pt():
    print("Faster-Whisper is using PyTorch backend")
else:
    print("Faster-Whisper is using pure CTranslate2 backend")
```

This function checks the faster-whisper package requirements to determine if PyTorch is a dependency.

**Sources:** [stable_whisper/whisper_compatibility.py:32-41]()

---

## Language Code Handling

### Language Validation

Faster-Whisper uses its own language code system. The compatibility layer handles conversion:

```python
# Valid inputs: language codes ('en'), full names ('english'), or mixed case
model.transcribe('audio.mp3', language='English')  # Converted to 'en'
model.transcribe('audio.mp3', language='EN')       # Normalized to 'en'
model.transcribe('audio.mp3', language='en')       # Used directly
```

### Language Resolution Flow

```mermaid
graph TD
    INPUT["language parameter"]
    CHECK_CODES["Check _LANGUAGE_CODES"]
    CHECK_LOWER["Check lowercase codes"]
    CHECK_NAMES["Check language names"]
    FOUND["Return valid code"]
    ERROR["Raise ValueError"]
    
    INPUT --> CHECK_CODES
    CHECK_CODES -->|found| FOUND
    CHECK_CODES -->|not found| CHECK_LOWER
    CHECK_LOWER -->|found| FOUND
    CHECK_LOWER -->|not found| CHECK_NAMES
    CHECK_NAMES -->|found| FOUND
    CHECK_NAMES -->|not found| ERROR
```

**Implementation:** The `get_valid_language()` function handles this conversion by:
1. Checking if input is already a valid faster-whisper language code
2. Converting to lowercase and checking again
3. Looking up the language name in `LANGUAGES` dict and converting to code
4. Raising `ValueError` if no match found

**Sources:** [stable_whisper/whisper_compatibility.py:276-308]()

---

## Tokenizer Integration

### Tokenizer Access

The enhanced model provides access to the faster-whisper tokenizer:

```python
tokenizer = model.hf_tokenizer  # HuggingFace tokenizer used by faster-whisper
```

### Unified Tokenizer Interface

The `get_tokenizer()` function provides a unified interface:

```python
from stable_whisper.whisper_compatibility import get_tokenizer

tokenizer = get_tokenizer(
    model=model,
    is_faster_model=True,
    language='en',
    task='transcribe'
)
```

**Parameters handled automatically:**
- `tokenizer`: Uses `model.hf_tokenizer` for faster-whisper
- `multilingual`: Determined from model properties
- `num_languages`: Extracted from model if available

**Sources:** [stable_whisper/whisper_compatibility.py:310-336]()

---

## Integration Summary

### Capabilities Matrix

| Feature | Faster-Whisper Support | Notes |
|---------|------------------------|-------|
| **Transcription** | ✓ Full support | Optimized with CTranslate2 |
| **Batch Processing** | ✓ Full support | Via `BatchedInferencePipeline` |
| **Word Timestamps** | ✓ Full support | Native `add_word_timestamps()` |
| **Alignment** | ✓ Full support | No gap padding support |
| **Refinement** | ✓ Slower performance | Use vanilla models for extensive refinement |
| **Silence Suppression** | ✓ Full support | VAD and non-VAD methods |
| **Regrouping** | ✓ Full support | All regrouping operations available |
| **Output Formats** | ✓ Full support | SRT, VTT, ASS, TSV, TXT, JSON |

### Performance Characteristics

```mermaid
graph LR
    subgraph "Performance Comparison"
        VANILLA["Vanilla Whisper"]
        FASTER["Faster-Whisper"]
    end
    
    subgraph "Operations"
        TRANS["Transcription"]
        ALIGN["Alignment"]
        REFINE["Refinement"]
    end
    
    subgraph "Speed"
        TRANS_SPEED["Faster-Whisper:<br/>2-4x faster"]
        ALIGN_SPEED["Faster-Whisper:<br/>Similar speed"]
        REFINE_SPEED["Vanilla Whisper:<br/>Faster"]
    end
    
    VANILLA --> TRANS
    FASTER --> TRANS
    TRANS --> TRANS_SPEED
    
    VANILLA --> ALIGN
    FASTER --> ALIGN
    ALIGN --> ALIGN_SPEED
    
    VANILLA --> REFINE
    FASTER --> REFINE
    REFINE --> REFINE_SPEED
```

**Sources:** [README.md:381-519]()

---

## Best Practices

### When to Use Faster-Whisper

**Recommended for:**
- High-throughput batch transcription
- Production deployments requiring speed
- Resource-constrained environments (lower memory usage)
- Real-time or near-real-time applications

**Consider vanilla Whisper for:**
- Workflows with extensive refinement operations
- Maximum alignment accuracy (though differences are minimal)
- Debugging and development (PyTorch stack traces)

### Optimization Tips

1. **Batch Size Selection:**
   ```python
   # Start with batch_size=8 and increase until memory limits
   result = model.transcribe('audio.mp3', batch_size=8)
   ```

2. **VAD for Long Audio:**
   ```python
   # Use VAD for better silence detection in long files
   result = model.transcribe('long_audio.mp3', vad=True, batch_size=16)
   ```

3. **Compute Type Selection:**
   ```python
   # Use int8 for maximum speed, float16 for balance
   model = stable_whisper.load_faster_whisper('base', compute_type='int8')
   ```

4. **Skip Refinement:**
   ```python
   # If timestamps are accurate enough, skip refinement
   result = model.transcribe('audio.mp3', batch_size=16)
   # Skip: model.refine('audio.mp3', result)
   ```

**Sources:** [README.md:381-519]()

---

# Page: Hugging Face Integration

# Hugging Face Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/whisper_word_level/hf_whisper.py](stable_whisper/whisper_word_level/hf_whisper.py)

</details>



This page documents the integration with Hugging Face Transformers' Whisper implementation. The integration is provided through the `WhisperHF` class and `load_hf_whisper()` function, enabling use of Hugging Face models with stable-ts's word-level timestamp extraction and post-processing features.

## Overview

The Hugging Face integration wraps Hugging Face Transformers' `AutomaticSpeechRecognitionPipeline` to provide the same interface as other stable-ts model backends. The integration supports Flash Attention 2 and BetterTransformer optimizations when available.

### Integration Architecture

```mermaid
graph TB
    User["User Code"] --> load_hf["load_hf_whisper()"]
    load_hf --> WhisperHF["WhisperHF class"]
    WhisperHF --> load_pipe["load_hf_pipe()"]
    
    load_pipe --> AutoModel["AutoModelForSpeechSeq2Seq"]
    load_pipe --> AutoProc["AutoProcessor"]
    load_pipe --> pipeline["transformers.pipeline()"]
    
    AutoModel --> ASRPipe["ASR Pipeline"]
    AutoProc --> ASRPipe
    pipeline --> ASRPipe
    
    WhisperHF --> transcribe["transcribe()"]
    WhisperHF --> inner_trans["_inner_transcribe()"]
    WhisperHF --> as_vanilla["as_vanilla_model()"]
    WhisperHF --> align_m["align/align_words/refine"]
    
    transcribe --> inner_trans
    transcribe --> transcribe_any["transcribe_any()"]
    inner_trans --> ASRPipe
    
    as_vanilla --> Whisper["whisper.model.Whisper"]
    align_m --> AlignSystem["stable_whisper.alignment"]
```

Sources: [stable_whisper/whisper_word_level/hf_whisper.py:64-102](), [stable_whisper/whisper_word_level/hf_whisper.py:105-377](), [stable_whisper/whisper_word_level/hf_whisper.py:379-380]()

## Model Loading

### load_hf_whisper() Function

The `load_hf_whisper()` function creates a `WhisperHF` instance:

```python
def load_hf_whisper(model_name: str, device: str = None, flash: bool = False, 
                    pipeline=None, **pipeline_kwargs):
    return WhisperHF(model_name, device, flash=flash, pipeline=pipeline, **pipeline_kwargs)
```

**Parameters:**
- `model_name`: Shorthand name (e.g., "base") or full Hugging Face model ID (e.g., "openai/whisper-base")
- `device`: Target device ("cuda:0", "mps", "cpu", or `None` for automatic selection)
- `flash`: Whether to enable Flash Attention 2 (`use_flash_attention_2=True`)
- `pipeline`: Pre-existing Hugging Face pipeline to use
- `**pipeline_kwargs`: Additional arguments passed to `transformers.pipeline()`

### Pipeline Loading Process

```mermaid
graph TB
    loadhf["load_hf_whisper()"] --> WhisperHFInit["WhisperHF.__init__()"]
    WhisperHFInit --> load_pipe["load_hf_pipe()"]
    
    load_pipe --> get_dev["get_device()"]
    get_dev --> device_sel["Device: cuda/mps/cpu"]
    
    load_pipe --> from_pre["AutoModelForSpeechSeq2Seq.from_pretrained()"]
    from_pre --> model_loaded["Model loaded with torch_dtype"]
    
    load_pipe --> proc["AutoProcessor.from_pretrained()"]
    proc --> tokenizer["processor.tokenizer"]
    proc --> feat_ext["processor.feature_extractor"]
    
    model_loaded --> to_better["to_bettertransformer()"]
    to_better --> opt_model["Optimized model"]
    
    opt_model --> pipe_create["transformers.pipeline()"]
    tokenizer --> pipe_create
    feat_ext --> pipe_create
    
    pipe_create --> asr_pipe["ASR Pipeline"]
    asr_pipe --> WhisperHFInit
```

Sources: [stable_whisper/whisper_word_level/hf_whisper.py:64-102](), [stable_whisper/whisper_word_level/hf_whisper.py:379-380]()

### HF_MODELS Dictionary

The `HF_MODELS` dictionary maps shorthand names to full Hugging Face model IDs:

| Shorthand | Full Model ID |
|-----------|---------------|
| tiny.en, tiny | openai/whisper-tiny.en, openai/whisper-tiny |
| base.en, base | openai/whisper-base.en, openai/whisper-base |
| small.en, small | openai/whisper-small.en, openai/whisper-small |
| medium.en, medium | openai/whisper-medium.en, openai/whisper-medium |
| large-v1, large-v2, large-v3 | openai/whisper-large-v1, openai/whisper-large-v2, openai/whisper-large-v3 |
| large | openai/whisper-large-v3 |
| large-v3-turbo, turbo | openai/whisper-large-v3-turbo |

Any string not in this dictionary is treated as a full Hugging Face model ID, allowing use of custom or fine-tuned models.

Sources: [stable_whisper/whisper_word_level/hf_whisper.py:13-28]()

### Device Selection: get_device()

The `get_device()` function automatically selects the optimal device:

1. If `device` parameter is provided, use it
2. If CUDA is available, return `"cuda:0"`
3. If MPS (Apple Metal) is available, return `"mps"`
4. Otherwise, return `"cpu"`

The `load_hf_pipe()` function uses this to configure:
- `torch_dtype`: `torch.float16` for CUDA/MPS, `torch.float32` for CPU
- `use_flash_attention_2`: Based on `flash` parameter
- `to_bettertransformer()`: Attempted automatically for optimization (fails gracefully if unavailable)

Sources: [stable_whisper/whisper_word_level/hf_whisper.py:54-61](), [stable_whisper/whisper_word_level/hf_whisper.py:64-102]()

## WhisperHF Class

### Class Structure

The `WhisperHF` class wraps a Hugging Face ASR pipeline and provides stable-ts functionality:

```mermaid
classDiagram
    class WhisperHF {
        -_model_name: str
        -_pipe: Pipeline
        -_vanilla_model: Whisper
        +sampling_rate: int
        +model_name: str
        +__init__(model_name, device, flash, pipeline, **pipeline_kwargs)
        +_inner_transcribe(audio, language, task, batch_size, word_timestamps, verbose, **kwargs)
        +transcribe(audio, language, task, batch_size, word_timestamps, verbose, regroup, suppress_silence, ...)
        +as_vanilla_model() Whisper
        +align(audio, text, language, ...)
        +align_words(audio, result, language, ...)
        +refine(audio, result, ...)
    }
    
    WhisperHF --> "1" Pipeline : _pipe
    WhisperHF --> "0..1" Whisper : _vanilla_model
```

Sources: [stable_whisper/whisper_word_level/hf_whisper.py:105-377]()

### Properties

- `sampling_rate`: Returns `self._pipe.feature_extractor.sampling_rate` (typically 16000 Hz)
- `model_name`: Returns the Hugging Face model ID (e.g., "openai/whisper-base")

Sources: [stable_whisper/whisper_word_level/hf_whisper.py:114-122]()

## Transcription Methods

### _inner_transcribe()

The `_inner_transcribe()` method interfaces directly with the Hugging Face pipeline:

```mermaid
graph TB
    inner["_inner_transcribe()"] --> config["Configure generate_kwargs"]
    config --> lang_task["Set language/task"]
    lang_task --> pipe_call["self._pipe(audio, ...)"]
    
    pipe_call --> output["output['chunks']"]
    output --> word_check{word_timestamps?}
    
    word_check -->|Yes| extract_words["Extract word timestamps"]
    word_check -->|No| extract_segs["Extract segment timestamps"]
    
    extract_words --> replace_none["replace_none_ts()"]
    extract_segs --> replace_none
    
    replace_none --> format["Format as segments"]
    format --> return["Return dict with segments and language"]
```

**Key Operations:**
1. Configures `generate_kwargs` with `language` and `task`
2. Calls Hugging Face pipeline with `return_timestamps='word'` or `True`
3. Extracts chunks from output
4. Uses local `replace_none_ts()` function to fill in missing timestamps using median duration heuristics
5. Formats output as `dict(segments=..., language=...)`

Sources: [stable_whisper/whisper_word_level/hf_whisper.py:124-228]()

### transcribe()

The `transcribe()` method provides the full stable-ts processing pipeline:

```mermaid
graph TB
    transcribe["transcribe()"] --> prep["prep_audio() if needed"]
    prep --> inner["_inner_transcribe()"]
    inner --> raw["Raw HF transcription"]
    
    raw --> transcribe_any["transcribe_any()"]
    
    transcribe_any --> preprocess["Audio Preprocessing"]
    preprocess --> denoise["Denoiser/voice_freq filter"]
    
    transcribe_any --> suppress["Silence Suppression"]
    suppress --> vad_check{vad?}
    vad_check -->|Yes| silero["Silero VAD"]
    vad_check -->|No| nonvad["NonSpeechPredictor"]
    
    transcribe_any --> regroup_op["Regrouping Operations"]
    transcribe_any --> result["WhisperResult"]
```

**Processing Flow:**
1. Isolates transcribe_any-specific options using `isolate_useful_options()`
2. Converts audio to numpy array using `prep_audio()` if it's a file path or bytes
3. Calls `_inner_transcribe()` to get raw transcription
4. Passes to `transcribe_any()` which handles:
   - Audio preprocessing (denoising, voice frequency filtering)
   - Silence detection (VAD or non-VAD)
   - Silence suppression (timestamp adjustment)
   - Word timestamp post-processing
   - Segment regrouping
5. Returns `WhisperResult` object

Sources: [stable_whisper/whisper_word_level/hf_whisper.py:230-309]()

### Transcription Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio` | str/bytes/np.ndarray | - | Audio file path, raw bytes, or numpy array (16kHz) |
| `language` | str | None | Language code (e.g., "en") |
| `task` | str | "transcribe" | "transcribe" or "translate" |
| `batch_size` | int | 24 | Batch size for HF pipeline |
| `word_timestamps` | bool | True | Generate word-level timestamps |
| `verbose` | bool | False | Print transcription progress |
| `regroup` | bool/str | True | Regrouping algorithm string |
| `suppress_silence` | bool | True | Adjust timestamps based on silence |
| `suppress_word_ts` | bool | True | Adjust word timestamps |
| `use_word_position` | bool | True | Use word position for timestamp adjustment |
| `q_levels` | int | 20 | Quantization levels for non-VAD silence detection |
| `k_size` | int | 5 | Kernel size for silence detection |
| `denoiser` | str | None | Denoiser type ("demucs", "dfnet", "noisereduce") |
| `denoiser_options` | dict | None | Options for denoiser |
| `vad` | bool/dict | False | Use Silero VAD for silence detection |
| `vad_threshold` | float | 0.35 | VAD speech detection threshold |
| `min_word_dur` | float | None | Minimum word duration for suppression |
| `nonspeech_error` | float | 0.1 | Relative error tolerance for nonspeech sections |
| `only_voice_freq` | bool | False | Apply 200-5000Hz bandpass filter |
| `only_ffmpeg` | bool | False | Use only FFmpeg for audio loading (not yt-dlp) |
| `check_sorted` | bool | True | Verify timestamps are in ascending order |

Sources: [stable_whisper/whisper_word_level/hf_whisper.py:230-256]()

## Model Conversion: as_vanilla_model()

### Conversion Process

The `as_vanilla_model()` method converts a Hugging Face Whisper model to OpenAI's vanilla Whisper format:

```mermaid
graph TB
    call["as_vanilla_model()"] --> check{_vanilla_model cached?}
    check -->|Yes| return_cached["Return cached model"]
    check -->|No| convert["Convert model"]
    
    convert --> state["Extract state_dict from self._pipe.model.model"]
    state --> config["Extract config"]
    
    convert --> mapping["Apply WHISPER_TO_HF_MAPPING"]
    mapping --> remap["Remap parameter names"]
    
    remap --> dims["Create ModelDimensions"]
    dims --> whisper_init["Whisper(dims)"]
    
    whisper_init --> align_heads["Copy alignment_heads if available"]
    align_heads --> load_state["load_state_dict()"]
    
    load_state --> device_move["Move to device"]
    device_move --> ln_fp32["ln_to_fp32()"]
    ln_fp32 --> modify["modify_model()"]
    
    modify --> cache["Cache in _vanilla_model"]
    cache --> return_model["Return Whisper instance"]
    return_cached --> return_model
```

**Conversion Steps:**
1. Extracts `state_dict` from `self._pipe.model.model`
2. Uses `WHISPER_TO_HF_MAPPING` (or `WHISPER_MAPPING` from transformers) to remap parameter names
3. Creates `ModelDimensions` from Hugging Face config
4. Instantiates vanilla `Whisper` model
5. Copies `alignment_heads` from generation config if available
6. Loads state dict with `assign=True` to share memory when possible
7. Applies `ln_to_fp32()` to convert LayerNorm to FP32
8. Applies `modify_model()` to add stable-ts enhancements
9. Caches result in `self._vanilla_model`

Sources: [stable_whisper/whisper_word_level/hf_whisper.py:311-372]()

### WHISPER_TO_HF_MAPPING

This dictionary maps vanilla Whisper parameter names to Hugging Face names:

```python
WHISPER_TO_HF_MAPPING = {
    "blocks": "layers",
    "mlp.0": "fc1",
    "mlp.2": "fc2",
    ".attn.query": ".self_attn.q_proj",
    ".attn.key": ".self_attn.k_proj",
    ".attn.value": ".self_attn.v_proj",
    ".attn.out": ".self_attn.out_proj",
    ".cross_attn.query": ".encoder_attn.q_proj",
    ".cross_attn.key": ".encoder_attn.k_proj",
    ".cross_attn.value": ".encoder_attn.v_proj",
    ".cross_attn.out": ".encoder_attn.out_proj",
    "token_embedding": "embed_tokens",
    "encoder.positional_embedding": "encoder.embed_positions.weight",
    "decoder.positional_embedding": "decoder.embed_positions.weight",
    # ... and more
}
```

The conversion inverts this mapping to transform Hugging Face parameter names back to vanilla Whisper names.

Sources: [stable_whisper/whisper_word_level/hf_whisper.py:30-51](), [stable_whisper/whisper_word_level/hf_whisper.py:323-342]()

## Alignment and Refinement Methods

The `WhisperHF` class provides alignment and refinement methods by assigning them from the `stable_whisper.alignment` module:

```python
# At module level
align = align
align_words = align_words
refine = refine
```

These methods are directly assigned as class attributes, making them accessible as:

```python
model = load_hf_whisper("base")

# Full text alignment
result = model.align(audio, text, language="en")

# Confined word alignment within existing segment boundaries
result = model.align_words(audio, result, language="en")

# Timestamp refinement through iterative muting
model.refine(audio, result)
```

**Note:** For alignment and refinement, the `WhisperHF` model is converted to vanilla Whisper format using `as_vanilla_model()` internally. This conversion is cached after the first call.

Sources: [stable_whisper/whisper_word_level/hf_whisper.py:10-10](), [stable_whisper/whisper_word_level/hf_whisper.py:374-376]()

## Usage Examples

### Basic Usage

```python
from stable_whisper import load_hf_whisper

# Load a model
model = load_hf_whisper("medium")

# Transcribe an audio file
result = model.transcribe("audio.mp3")

# Work with the results
for segment in result.segments:
    print(f"{segment.start:.2f} - {segment.end:.2f}: {segment.text}")
```

### Advanced Usage with Optimizations

```python
from stable_whisper import load_hf_whisper

# Load with Flash Attention 2 on GPU
model = load_hf_whisper("large-v3", flash=True)

# Transcribe with advanced options
result = model.transcribe(
    "audio.mp3",
    language="en",
    word_timestamps=True,
    suppress_silence=True,
    denoiser="demucs",
    vad=True
)

# Export as subtitles
result.to_srt_vtt("subtitles.srt")
```

### Using Custom Hugging Face Models

```python
from stable_whisper import load_hf_whisper

# Load a custom fine-tuned model from Hugging Face
model = load_hf_whisper("organization/custom-whisper-model")

# Transcribe with the custom model
result = model.transcribe("audio.mp3")
```

## Summary

The Hugging Face Whisper integration in stable-ts provides a powerful and flexible way to use Whisper models from the Hugging Face Transformers library. It combines the stability and accuracy improvements of stable-ts with the optimization and compatibility features of Hugging Face, offering users the best of both worlds for high-quality transcription with reliable timestamps.

---

# Page: MLX Integration

# MLX Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [stable_whisper/whisper_word_level/__init__.py](stable_whisper/whisper_word_level/__init__.py)
- [stable_whisper/whisper_word_level/mlx_whisper.py](stable_whisper/whisper_word_level/mlx_whisper.py)

</details>



## Purpose and Scope

This document describes the integration of MLX Whisper into stable-ts for optimized transcription on Apple Silicon devices. MLX Whisper provides GPU-accelerated inference using Apple's MLX framework, offering faster transcription on Mac devices with M-series chips.

For general model backend architecture, see [Model Integrations](#4). For the original Whisper implementation, see [Original Whisper Integration](#4.1). For Faster-Whisper, see [Faster-Whisper Integration](#4.2). For Hugging Face models, see [Hugging Face Integration](#4.3).

---

## System Architecture

The MLX integration follows stable-ts's multi-backend pattern, providing a unified interface while leveraging Apple Silicon optimization. The integration consists of a wrapper class (`WhisperMLX`) that adapts MLX models to the stable-ts API and a loader function (`load_mlx_whisper()`) that initializes models with enhanced methods.

```mermaid
graph TB
    subgraph "Entry Point"
        LOAD["load_mlx_whisper()<br/>[mlx_whisper.py:316-334]"]
    end
    
    subgraph "Model Loading"
        LOAD_MLX["load_mlx_model()<br/>[mlx_whisper.py:59-65]"]
        MLX_LOAD["mlx_whisper.load_models.load_model()"]
        MLX_MODELS_DICT["MLX_MODELS dict<br/>[mlx_whisper.py:14-29]"]
    end
    
    subgraph "Wrapper Layer"
        WRAPPER["WhisperMLX class<br/>[mlx_whisper.py:68-313]"]
        INNER_TRANS["_inner_transcribe()<br/>[mlx_whisper.py:159-232]"]
        PUBLIC_TRANS["transcribe()<br/>[mlx_whisper.py:234-313]"]
    end
    
    subgraph "MLX Library"
        MLX_TRANS["mlx_whisper.transcribe()"]
        MLX_AUDIO["mlx_whisper.audio.SAMPLE_RATE"]
    end
    
    subgraph "Stable-ts Core"
        TRANS_ANY["transcribe_any()<br/>[non_whisper.py]"]
        ALIGN_FUNC["align()<br/>[alignment.py]"]
        ALIGN_WORDS_FUNC["align_words()<br/>[alignment.py]"]
        REFINE_FUNC["refine()<br/>[alignment.py]"]
    end
    
    subgraph "Post-Processing"
        PROCESS_SEG["_process_segments()<br/>[mlx_whisper.py:87-111]"]
        FIX_TS["_fix_timestamps()<br/>[mlx_whisper.py:113-158]"]
    end
    
    LOAD --> LOAD_MLX
    LOAD_MLX --> MLX_MODELS_DICT
    LOAD_MLX --> MLX_LOAD
    
    LOAD --> WRAPPER
    WRAPPER --> INNER_TRANS
    WRAPPER --> PUBLIC_TRANS
    
    INNER_TRANS --> MLX_TRANS
    PUBLIC_TRANS --> TRANS_ANY
    TRANS_ANY --> INNER_TRANS
    
    INNER_TRANS --> PROCESS_SEG
    PROCESS_SEG --> FIX_TS
    
    LOAD -.attaches methods.-> ALIGN_FUNC
    LOAD -.attaches methods.-> ALIGN_WORDS_FUNC
    LOAD -.attaches methods.-> REFINE_FUNC
    
    WRAPPER -.queries.-> MLX_AUDIO
```

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:1-335](), [README.md:550-574]()

---

## Model Loading and Initialization

### Entry Point Function

The `load_mlx_whisper()` function serves as the primary entry point for loading MLX-optimized Whisper models:

```mermaid
graph LR
    USER["User Code"]
    LOAD["load_mlx_whisper()"]
    CACHE["@lru_cache(maxsize=4)"]
    LOAD_MODEL["load_mlx_model()"]
    MLX_LIB["mlx_whisper.load_models"]
    WRAPPER["WhisperMLX instance"]
    METHODS["attach methods:<br/>align, align_words, refine"]
    MODEL_OBJ["Modified MLX Model"]
    
    USER --> LOAD
    LOAD --> LOAD_MODEL
    LOAD_MODEL --> CACHE
    CACHE --> MLX_LIB
    LOAD --> WRAPPER
    WRAPPER --> METHODS
    METHODS --> MODEL_OBJ
    LOAD --> MODEL_OBJ
```

The function performs these steps:

1. **Model Loading**: Calls `load_mlx_model()` with the specified model name and dtype
2. **Wrapper Creation**: Instantiates `WhisperMLX` with the loaded model
3. **Method Attachment**: Adds `transcribe`, `align`, `align_words`, and `refine` methods to the model object
4. **Return**: Returns the enhanced model ready for transcription

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:316-334]()

### Model Name Mapping

The `MLX_MODELS` dictionary maps friendly model names to Hugging Face repository identifiers:

| Model Name | Hugging Face Repository |
|------------|-------------------------|
| `tiny.en` | `mlx-community/whisper-tiny.en-mlx` |
| `tiny` | `mlx-community/whisper-tiny-mlx` |
| `base.en` | `mlx-community/whisper-base.en-mlx` |
| `base` | `mlx-community/whisper-base-mlx` |
| `small.en` | `mlx-community/whisper-small.en-mlx` |
| `small` | `mlx-community/whisper-small-mlx` |
| `medium.en` | `mlx-community/whisper-medium.en-mlx` |
| `medium` | `mlx-community/whisper-medium-mlx` |
| `large-v1` | `mlx-community/whisper-large-v1-mlx` |
| `large-v2` | `mlx-community/whisper-large-v2-mlx` |
| `large-v3` | `mlx-community/whisper-large-v3-mlx` |
| `large` | `mlx-community/whisper-large-v3-mlx` |
| `large-v3-turbo` | `mlx-community/whisper-large-v3-turbo` |
| `turbo` | `mlx-community/whisper-large-v3-turbo` |

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:14-29]()

### Cached Model Loading

The `load_mlx_model()` function uses `@lru_cache(maxsize=4)` to cache up to 4 models in memory, preventing redundant downloads and initializations. The function resolves model names through `MLX_MODELS` dictionary before calling `mlx_whisper.load_models.load_model()`.

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:59-65]()

---

## WhisperMLX Wrapper Class

The `WhisperMLX` class adapts MLX models to the stable-ts interface, providing compatibility with preprocessing, postprocessing, and alignment operations.

### Class Structure

```mermaid
graph TB
    subgraph "WhisperMLX Class"
        INIT["__init__()<br/>stores model and model_name"]
        
        subgraph "Properties"
            SR["sampling_rate<br/>queries MLX SAMPLE_RATE"]
            NAME["model_name<br/>returns name_or_path"]
        end
        
        subgraph "Transcription Methods"
            INNER["_inner_transcribe()<br/>calls mlx_whisper.transcribe()"]
            PUBLIC["transcribe()<br/>wraps with transcribe_any()"]
        end
        
        subgraph "Processing Methods"
            PROCESS["_process_segments()<br/>converts MLX format"]
            FIX["_fix_timestamps()<br/>repairs missing timestamps"]
        end
    end
    
    INIT --> SR
    INIT --> NAME
    PUBLIC --> INNER
    INNER --> PROCESS
    PROCESS --> FIX
```

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:68-313]()

### Properties

The class exposes two key properties:

1. **`sampling_rate`** [mlx_whisper.py:74-79](): Lazy-loads and returns the sampling rate from `mlx_whisper.audio.SAMPLE_RATE` (16000 Hz)

2. **`model_name`** [mlx_whisper.py:81-85](): Returns the model's `name_or_path` attribute if available, otherwise returns the stored `_model_name`

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:74-85]()

---

## Transcription Pipeline

### Inner Transcription Method

The `_inner_transcribe()` method [mlx_whisper.py:159-232]() handles the core transcription logic:

```mermaid
flowchart TD
    START["_inner_transcribe()"]
    KWARGS["Build generate_kwargs<br/>task, language"]
    LANG_CHECK{"Model ends with<br/>.en or .en-mlx?"}
    ARRAY_CHECK{"Audio is<br/>np.ndarray?"}
    CONVERT["Convert to mx.array"]
    RESOLVE["Resolve model_path_or_repo<br/>via MLX_MODELS"]
    BUILD_TRANS["Build transcribe_kwargs"]
    TRANSCRIBE["Call mlx_whisper.transcribe()"]
    PROCESS["_process_segments()"]
    RESULT["Return segments + language"]
    
    START --> KWARGS
    KWARGS --> LANG_CHECK
    LANG_CHECK -->|Yes| CLEAR_LANG["Set language/task = None"]
    LANG_CHECK -->|No| ARRAY_CHECK
    CLEAR_LANG --> ARRAY_CHECK
    ARRAY_CHECK -->|Yes| CONVERT
    ARRAY_CHECK -->|No| RESOLVE
    CONVERT --> RESOLVE
    RESOLVE --> BUILD_TRANS
    BUILD_TRANS --> TRANSCRIBE
    TRANSCRIBE --> PROCESS
    PROCESS --> RESULT
```

Key behaviors:

1. **Language Detection**: For English-only models (`.en` suffix), sets language and task to `None`
2. **Array Conversion**: Converts NumPy arrays to MLX arrays using `mx.array()`
3. **Model Resolution**: Maps short names to full Hugging Face repository IDs
4. **Direct Transcription**: Calls `mlx_whisper.transcribe()` with resolved parameters
5. **Output Processing**: Converts MLX output format to stable-ts segment format

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:159-232]()

### Public Transcription Method

The `transcribe()` method [mlx_whisper.py:234-313]() wraps `_inner_transcribe()` with preprocessing and postprocessing:

```mermaid
graph TB
    TRANS["transcribe()"]
    ISOLATE["isolate_useful_options()<br/>extract transcribe_any options"]
    DEMUCS["convert_demucs_kwargs()<br/>handle denoiser compatibility"]
    PREP{"audio is<br/>str or bytes?"}
    PREP_AUDIO["prep_audio()<br/>convert to numpy"]
    SET_SR["Set input_sr"]
    BUILD["Build inference_kwargs"]
    TRANS_ANY["transcribe_any()"]
    INNER["_inner_transcribe()"]
    RESULT["WhisperResult"]
    
    TRANS --> ISOLATE
    ISOLATE --> DEMUCS
    DEMUCS --> PREP
    PREP -->|Yes| PREP_AUDIO
    PREP -->|No| SET_SR
    PREP_AUDIO --> SET_SR
    SET_SR --> BUILD
    BUILD --> TRANS_ANY
    TRANS_ANY --> INNER
    INNER --> RESULT
```

This method provides:

1. **Audio Preprocessing**: Denoising, voice frequency filtering
2. **Silence Detection**: VAD or non-VAD methods for timestamp adjustment
3. **Post-Processing**: Regrouping segments, suppressing silence
4. **Format Conversion**: Handles string paths, bytes, and NumPy arrays

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:234-313]()

---

## Timestamp Processing

### Segment Processing

The `_process_segments()` method [mlx_whisper.py:87-111]() converts MLX output to stable-ts format:

```mermaid
graph LR
    INPUT["MLX segments"]
    LOOP["For each segment"]
    BUILD["Build segment_dict:<br/>start, end, text"]
    WORDS_CHECK{"word_timestamps<br/>enabled?"}
    EXTRACT["Extract words list"]
    APPEND["Add to processed_segments"]
    FIX["_fix_timestamps()"]
    OUTPUT["Return processed_segments"]
    
    INPUT --> LOOP
    LOOP --> BUILD
    BUILD --> WORDS_CHECK
    WORDS_CHECK -->|Yes| EXTRACT
    WORDS_CHECK -->|No| APPEND
    EXTRACT --> APPEND
    APPEND --> FIX
    FIX --> OUTPUT
```

Each word in the output includes:
- `word`: The word text
- `start`: Start timestamp
- `end`: End timestamp
- `probability`: Confidence score (defaults to 1.0 if missing)

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:87-111]()

### Timestamp Repair

The `_fix_timestamps()` method [mlx_whisper.py:113-158]() repairs missing or invalid timestamps:

**Algorithm:**

1. **Calculate Medium Duration**: Computes median duration × 2 from non-zero segments
2. **Fix Missing Starts**:
   - For first segment: `start = max(end - medium_dur, 0.0)`
   - For other segments: `start = previous_segment.end`
3. **Fix Missing Ends**:
   - Find next non-zero timestamp or use total audio duration
   - Set `end = min(start + medium_dur, next_start or total_dur)`

**Helper Functions:**

- `ts_nonzero_mask()`: Creates boolean mask of segments with timestamps
- `medium_dur()`: Returns median segment duration × 2
- `_curr_max_end()`: Calculates maximum allowed end time

This ensures all segments have valid timestamps even if MLX produces incomplete data.

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:113-158]()

---

## Enhanced Method Attachment

The `load_mlx_whisper()` function attaches stable-ts methods to the loaded model:

```mermaid
graph TB
    MODEL["Loaded MLX Model"]
    TRANS["wrapper.transcribe<br/>(WhisperMLX method)"]
    SR["wrapper.sampling_rate<br/>(property)"]
    ALIGN["align()<br/>(MethodType)"]
    ALIGN_W["align_words()<br/>(MethodType)"]
    REFINE["refine()<br/>(MethodType)"]
    ENHANCED["Enhanced Model"]
    
    MODEL --> TRANS
    MODEL --> SR
    MODEL --> ALIGN
    MODEL --> ALIGN_W
    MODEL --> REFINE
    
    TRANS --> ENHANCED
    SR --> ENHANCED
    ALIGN --> ENHANCED
    ALIGN_W --> ENHANCED
    REFINE --> ENHANCED
```

Methods attached:

| Method | Source | Purpose |
|--------|--------|---------|
| `transcribe` | `wrapper.transcribe` | Full transcription with preprocessing |
| `sampling_rate` | `wrapper.sampling_rate` | Audio sampling rate property |
| `align` | `alignment.align` via `MethodType` | Align text with audio |
| `align_words` | `alignment.align_words` via `MethodType` | Re-align existing segments |
| `refine` | `alignment.refine` via `MethodType` | Iteratively improve timestamps |

The `MethodType` binding allows these standalone functions to access the model instance as `self`.

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:328-332]()

---

## Layer Name Mapping

The `MLX_TO_WHISPER_MAPPING` dictionary [mlx_whisper.py:31-56]() maps MLX model layer names to standard Whisper layer names. This mapping is necessary because MLX uses different naming conventions for MLP layers:

**Pattern:**
- MLX: `encoder.blocks.N.mlp1` → Whisper: `encoder.blocks.N.mlp.0`
- MLX: `encoder.blocks.N.mlp2` → Whisper: `encoder.blocks.N.mlp.2`

The mapping covers blocks 0-5 for both encoder and decoder. This enables cross-compatibility with alignment and refinement operations that may reference Whisper-style layer names.

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:31-56]()

---

## Testing and CI/CD

### Test Configuration

The MLX integration includes dedicated CI/CD testing on macOS:

```mermaid
graph TB
    TRIGGER["GitHub Actions Trigger"]
    MACOS["macos-latest runner"]
    PYTHON["Python 3.12"]
    FFMPEG["brew install ffmpeg"]
    INSTALL["pip3 install .[mlx]"]
    TEST_TRANS["test_transcribe.py load_mlx_whisper"]
    TEST_ALIGN["test_align.py load_mlx_whisper"]
    TEST_REFINE["test_refine.py load_mlx_whisper"]
    
    TRIGGER --> MACOS
    MACOS --> PYTHON
    PYTHON --> FFMPEG
    FFMPEG --> INSTALL
    INSTALL --> TEST_TRANS
    INSTALL --> TEST_ALIGN
    INSTALL --> TEST_REFINE
```

**Test Coverage:**
- **Transcription**: `test/test_transcribe.py load_mlx_whisper`
- **Alignment**: `test/test_align.py load_mlx_whisper`
- **Refinement**: `test/test_refine.py load_mlx_whisper`

Tests run exclusively on macOS due to MLX's Apple Silicon requirement.

**Sources:** [.github/workflows/test.yml:80-98]()

---

## Usage Examples

### Basic Transcription

```python
import stable_whisper

# Load MLX model
model = stable_whisper.load_mlx_whisper('base')

# Transcribe audio
result = model.transcribe('audio.mp3')

# Save as SRT
result.to_srt_vtt('output.srt')
```

### CLI Usage

```bash
# Basic transcription
stable-ts audio.mp3 -o output.srt -mlx

# With specific model
stable-ts audio.mp3 -o output.srt -mlx --model large-v3-turbo
```

### Advanced Options

```python
# Transcription with preprocessing
result = model.transcribe(
    'audio.mp3',
    language='en',
    vad=True,
    denoiser='demucs',
    only_voice_freq=True
)

# Alignment
text = "Hello, world!"
result = model.align('audio.mp3', text, language='en')

# Refinement
result = model.refine('audio.mp3', result)
```

**Sources:** [README.md:550-574](), [stable_whisper/whisper_word_level/mlx_whisper.py:234-313]()

---

## Integration Flow

```mermaid
sequenceDiagram
    participant User
    participant load_mlx_whisper
    participant WhisperMLX
    participant mlx_whisper
    participant transcribe_any
    participant Result
    
    User->>load_mlx_whisper: load_mlx_whisper('base')
    load_mlx_whisper->>mlx_whisper: load_models.load_model()
    mlx_whisper-->>load_mlx_whisper: model
    load_mlx_whisper->>WhisperMLX: new WhisperMLX(model)
    load_mlx_whisper->>WhisperMLX: attach methods
    load_mlx_whisper-->>User: enhanced_model
    
    User->>WhisperMLX: model.transcribe('audio.mp3')
    WhisperMLX->>transcribe_any: transcribe_any(...)
    transcribe_any->>WhisperMLX: _inner_transcribe(audio)
    WhisperMLX->>mlx_whisper: transcribe(audio_mx)
    mlx_whisper-->>WhisperMLX: raw_segments
    WhisperMLX->>WhisperMLX: _process_segments()
    WhisperMLX->>WhisperMLX: _fix_timestamps()
    WhisperMLX-->>transcribe_any: segments
    transcribe_any-->>User: WhisperResult
```

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:316-334](), [stable_whisper/whisper_word_level/mlx_whisper.py:234-313]()

---

## Key Differences from Other Backends

| Feature | MLX | Vanilla Whisper | Faster-Whisper | Hugging Face |
|---------|-----|----------------|----------------|--------------|
| **Platform** | Apple Silicon only | Cross-platform | Cross-platform | Cross-platform |
| **Direct Transcription** | Via `mlx_whisper.transcribe()` | Via modified decode loop | Via `WhisperModel.transcribe()` | Via pipeline |
| **Refinement Speed** | Fast (GPU) | Slower (CPU/GPU) | Slower | Moderate |
| **Wrapper Class** | `WhisperMLX` | None (direct modification) | None (direct modification) | `WhisperHF` |
| **Timestamp Repair** | Built-in `_fix_timestamps()` | Not needed | Not needed | Not needed |
| **Method Attachment** | `MethodType` | `modify_model()` | `modify_model()` | Wrapper methods |

**Sources:** [stable_whisper/whisper_word_level/mlx_whisper.py:1-335]()

---

# Page: Generic Model Support

# Generic Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stable_whisper/__init__.py](stable_whisper/__init__.py)
- [stable_whisper/non_whisper/alignment.py](stable_whisper/non_whisper/alignment.py)
- [stable_whisper/options.py](stable_whisper/options.py)
- [stable_whisper/utils.py](stable_whisper/utils.py)

</details>



## Overview

The `transcribe_any()` function enables integration of non-Whisper ASR models with stable-ts processing capabilities. This function acts as an adapter layer that accepts transcription output from any ASR system and applies stable-ts's word-level alignment, silence suppression, and timestamp refinement operations.

The generic model support system consists of two primary components:
- **`transcribe_any()`**: High-level function that orchestrates the entire transcription and alignment pipeline
- **`Aligner`**: Low-level class for word-level timestamp alignment when ASR output lacks word timings

Sources: [stable_whisper/non_whisper/__init__.py:1-4](), [stable_whisper/__init__.py:6]()
</thinking>

<old_str>
## Architecture

### transcribe_any() Processing Pipeline

```mermaid
flowchart TB
    subgraph "Input Layer"
        INPUT_FUNC["inference_func\n(user-provided ASR wrapper)"]
        INPUT_AUDIO["audio\n(file/array/tensor/bytes)"]
    end
    
    subgraph "transcribe_any() Function"
        AUDIO_PREP["AudioLoader\naudio preprocessing"]
        INFERENCE["Call inference_func\nwith audio"]
        CHECK_FORMAT{"Has word-level\ntimestamps?"}
        DIRECT_RESULT["Create WhisperResult\ndirectly from output"]
        ALIGNER["Aligner.align()\nword-level alignment"]
    end
    
    subgraph "Post-Processing"
        SUPPRESS["NonSpeechPredictor\nsilence suppression"]
        REGROUP["WhisperResult.regroup()\nsegment regrouping"]
    end
    
    subgraph "Output"
        RESULT["WhisperResult\nobject"]
    end
    
    INPUT_FUNC --> INFERENCE
    INPUT_AUDIO --> AUDIO_PREP
    AUDIO_PREP --> INFERENCE
    INFERENCE --> CHECK_FORMAT
    CHECK_FORMAT -->|"Yes"| DIRECT_RESULT
    CHECK_FORMAT -->|"No"| ALIGNER
    DIRECT_RESULT --> SUPPRESS
    ALIGNER --> SUPPRESS
    SUPPRESS --> REGROUP
    REGROUP --> RESULT
```

Sources: [stable_whisper/non_whisper/alignment.py:252-394](), [stable_whisper/non_whisper/__init__.py:1-4]()
</old_str>
<new_str>
# Generic Model Support

## Overview

The `transcribe_any()` function enables integration of non-Whisper ASR models with stable-ts processing capabilities. This function acts as an adapter layer that accepts transcription output from any ASR system and applies stable-ts's word-level alignment, silence suppression, and timestamp refinement operations.

The generic model support system consists of two primary components:
- **`transcribe_any()`**: High-level function that orchestrates the entire transcription and alignment pipeline
- **`Aligner`**: Low-level class for word-level timestamp alignment when ASR output lacks word timings

Sources: [stable_whisper/non_whisper/__init__.py:1-4](), [stable_whisper/__init__.py:6]()

## Core Components

### transcribe_any() Function

The `transcribe_any()` function is the primary entry point for integrating non-Whisper ASR systems. It accepts a user-provided inference function and manages the complete pipeline: audio preprocessing, transcription, alignment, and post-processing.

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `inference_func` | Callable | Function that performs ASR transcription |
| `audio` | str/array/tensor/bytes | Audio input in various formats |
| `audio_type` | str | Expected audio format for inference_func ('str', 'byte', 'torch', 'numpy') |
| `input_sr` | int | Sample rate of input audio |
| `model_sr` | int | Sample rate expected by ASR model |
| `decode` | Callable | Token decoding function (required if output lacks word timings) |
| `encode` | Callable | Text tokenization function (required if output lacks word timings) |
| `split_words_by_space` | bool | Whether to use spaces for word boundaries (language-dependent) |

The function handles three output scenarios:
1. **Word-level output**: ASR provides words with start/end times → direct WhisperResult creation
2. **Segment-level output**: ASR provides only segment timings → uses `Aligner.align()` for word timestamps
3. **Text-only output**: ASR provides text without timestamps → uses `Aligner.align()` for all timestamps

Sources: [stable_whisper/non_whisper/__init__.py:1]()

### Aligner Class

The `Aligner` class ([stable_whisper/non_whisper/alignment.py:58-230]()) performs word-level timestamp alignment for ASR output that lacks word timings.

**Constructor Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `inference_func` | Callable | Computes word timestamps from audio segments |
| `decode` | Callable | Converts tokens to text |
| `encode` | Callable | Converts text to tokens |
| `split_words_by_space` | bool | Whether spaces delimit words |
| `sample_rate` | int | Audio sample rate (default: 16000) |
| `max_segment_length` | int/str | Maximum audio segment length (default: '30s') |
| `time_precision` | float | Timestamp precision in seconds (default: 0.02) |
| `token_step` | int | Maximum tokens per alignment pass (default: 100) |
| `word_dur_factor` | float | Factor for local maximum word duration (default: 2.0) |
| `max_word_dur` | float | Global maximum word duration in seconds (default: 3.0) |
| `fast_mode` | bool | Speed up alignment with duration constraints (default: False) |

**Core Methods:**

```mermaid
classDiagram
    class Aligner {
        +inference_func: Callable
        +decode: Callable
        +encode: Callable
        +align(audio, text) WhisperResult
        +align_words(audio, result) WhisperResult
        -_load_text(text)
        -_load_audio(audio)
        -_compute_timestamps(audio_segment, word_tokens)
        -_fallback(segment_samples) float
        -_redo_words(index)
        -_skip_nonspeech(audio_segment)
        -_suppress_silence(result)
    }
    
    class BasicWordTiming {
        +word: str
        +start: float
        +end: float
        +tokens: List~int~
        +probability: float
    }
    
    class WordToken {
        +word: str
        +tokens: List~int~
        +is_padding: bool
        +append(other)
        +prepend(other)
    }
    
    Aligner --> BasicWordTiming : produces
    Aligner --> WordToken : processes
```

**`align()` vs `align_words()`:**
- `align(audio, text)` ([stable_whisper/non_whisper/alignment.py:252-394]()): Full alignment from scratch, includes fallback mechanisms for quality control
- `align_words(audio, result)` ([stable_whisper/non_whisper/alignment.py:396-474]()): Fast alignment within predefined segment boundaries, no fallback needed

Sources: [stable_whisper/non_whisper/alignment.py:58-230](), [stable_whisper/non_whisper/alignment.py:252-474]()

## ASR Output Formats

The `inference_func` provided to `transcribe_any()` must return data in one of three supported formats:

### Format 1: Word-Level Output

Complete word-level timestamps. Each segment contains a list of word timing dictionaries.

**Segment Structure:**
```python
{
    'text': str,           # Segment text
    'start': float,        # Segment start time
    'end': float,          # Segment end time
    'words': [             # List of word timings
        {
            'word': str,   # Word text
            'start': float, # Word start time
            'end': float   # Word end time
        }
    ]
}
```

**Return Format:** List of segment dictionaries or dict with `'segments'` key

When this format is returned, `transcribe_any()` creates a `WhisperResult` directly without invoking the `Aligner`.

Sources: [examples/non-whisper.ipynb:74-94]()

### Format 2: Segment-Level Output

Only segment-level timestamps, no word timings. Requires `decode` and `encode` functions.

**Segment Structure:**
```python
{
    'text': str,    # Segment text
    'start': float, # Segment start time
    'end': float    # Segment end time
}
```

**Return Format:** List of segment dictionaries

When this format is returned, `transcribe_any()` calls `Aligner.align_words()` to compute word-level timestamps within each segment boundary.

Sources: [examples/non-whisper.ipynb:114-126]()

### Format 3: Text-Only Output

Plain text without timestamps. Requires `decode` and `encode` functions.

**Return Format:** String or dict with `'text'` key

When this format is returned, `transcribe_any()` calls `Aligner.align()` to compute all timestamps from scratch.

### Format 4: Full WhisperResult-Compatible

Complete format matching `WhisperResult` structure:

```python
{
    'language': str,         # Language code (optional)
    'text': str,             # Full transcription (optional)
    'segments': [
        {
            'id': int,       # Segment ID (optional)
            'start': float,
            'end': float,
            'text': str,
            'words': [       # Optional
                {
                    'word': str,
                    'start': float,
                    'end': float,
                    'probability': float  # Optional
                }
            ]
        }
    ]
}
```

Sources: [examples/non-whisper.ipynb:146-194]()

## Alignment Process

### Aligner Workflow

The `Aligner` processes audio in chunks, applying quality control through fallback mechanisms:

```mermaid
flowchart TB
    START["align(audio, text)"]
    LOAD_TEXT["_load_text()\ntokenize text to WordTokens"]
    LOAD_AUDIO["AudioLoader\nload audio in chunks"]
    LOAD_NSP["NonSpeechPredictor\nfor silence detection"]
    
    LOOP_START{"More\nWordTokens?"}
    GET_CHUNK["audio_loader.next_chunk()\nget audio segment"]
    NSP_PREDICT["nonspeech_predictor.predict()\ndetect silence"]
    SKIP_CHECK["_skip_nonspeech()\nskip long silence?"]
    
    GET_WORDS["_get_curr_words()\nextract word tokens for segment"]
    COMPUTE["_compute_timestamps()\ninference_func on audio + tokens"]
    FALLBACK["_fallback()\ncheck word durations"]
    
    REDO_CHECK{"Duration\nissues?"}
    REDO["_redo_words(index)\nre-align problematic words"]
    
    APPEND["Append results\nto output list"]
    ADVANCE["Advance seek position"]
    
    SUPPRESS["_suppress_silence()\nadjust timestamps"]
    REGROUP["regroup()\norganize segments"]
    RETURN["Return WhisperResult"]
    
    START --> LOAD_TEXT
    LOAD_TEXT --> LOAD_AUDIO
    LOAD_AUDIO --> LOAD_NSP
    LOAD_NSP --> LOOP_START
    
    LOOP_START -->|"Yes"| GET_CHUNK
    LOOP_START -->|"No"| SUPPRESS
    
    GET_CHUNK --> NSP_PREDICT
    NSP_PREDICT --> SKIP_CHECK
    SKIP_CHECK -->|"Skip"| ADVANCE
    SKIP_CHECK -->|"Process"| GET_WORDS
    
    GET_WORDS --> COMPUTE
    COMPUTE --> FALLBACK
    FALLBACK --> REDO_CHECK
    
    REDO_CHECK -->|"Yes"| REDO
    REDO_CHECK -->|"No"| APPEND
    REDO --> LOOP_START
    
    APPEND --> ADVANCE
    ADVANCE --> LOOP_START
    
    SUPPRESS --> REGROUP
    REGROUP --> RETURN
```

**Key Functions in Alignment:**

| Function | Location | Purpose |
|----------|----------|---------|
| `_compute_timestamps()` | [stable_whisper/non_whisper/alignment.py:657-729]() | Calls inference_func to get word timestamps |
| `_fallback()` | [stable_whisper/non_whisper/alignment.py:937-1006]() | Quality control: checks durations, triggers re-alignment |
| `_redo_words()` | [stable_whisper/non_whisper/alignment.py:825-871]() | Re-aligns words with adjusted parameters |
| `_skip_nonspeech()` | [stable_whisper/non_whisper/alignment.py:873-935]() | Skips long silence sections |
| `_suppress_silence()` | [stable_whisper/non_whisper/alignment.py:1008-1023]() | Adjusts timestamps based on detected silence |

Sources: [stable_whisper/non_whisper/alignment.py:252-394](), [stable_whisper/non_whisper/alignment.py:657-1023]()

## Usage

### Basic Integration

**Step 1: Create ASR Wrapper Function**

The wrapper function receives audio and returns transcription in a supported format:

```python
def my_asr_wrapper(audio, **kwargs):
    """
    Args:
        audio: Audio data in format specified by audio_type parameter
        **kwargs: Additional parameters passed through from transcribe_any()
    
    Returns:
        One of the supported output formats (see ASR Output Formats section)
    """
    # Example: Call external ASR API or model
    result = external_asr.transcribe(audio)
    
    # Return in supported format
    return {
        'segments': [
            {
                'text': seg.text,
                'start': seg.start,
                'end': seg.end
            }
            for seg in result.segments
        ]
    }
```

**Step 2: Call transcribe_any()**

```python
import stable_whisper

result = stable_whisper.transcribe_any(
    inference_func=my_asr_wrapper,
    audio='path/to/audio.wav',
    audio_type='str',            # Format expected by wrapper ('str', 'byte', 'torch', 'numpy')
    input_sr=16000,              # Input audio sample rate
    model_sr=16000,              # ASR model sample rate
    vad=True,                    # Enable Silero VAD
    suppress_silence=True,       # Adjust timestamps for silence
    regroup=True                 # Regroup into natural segments
)
```

**Step 3: Access Results**

```python
# Export formats
result.to_srt_vtt('output.srt')
result.save_as_json('output.json')

# Programmatic access
for segment in result.segments:
    print(f"[{segment.start:.2f} -> {segment.end:.2f}] {segment.text}")
    for word in segment.words:
        print(f"  {word.word}: {word.start:.2f}-{word.end:.2f}")
```

Sources: [examples/non-whisper.ipynb:216-232](), [examples/non-whisper.ipynb:7-393]()

### Word-Level Alignment Example

When ASR output lacks word timestamps, provide `decode` and `encode` functions:

```python
# Tokenizer functions
def encode_text(text):
    """Convert text to token IDs"""
    return tokenizer.encode(text)

def decode_tokens(tokens):
    """Convert token IDs to text"""
    return tokenizer.decode(tokens)

# Use with transcribe_any
result = stable_whisper.transcribe_any(
    inference_func=my_segment_only_asr,  # Returns segments without words
    audio='audio.wav',
    decode=decode_tokens,
    encode=encode_text,
    split_words_by_space=True,  # Language-dependent
    token_step=100,              # Max tokens per alignment pass
    word_dur_factor=2.0,         # Max word duration factor
    max_word_dur=3.0             # Global max word duration
)
```

Sources: [stable_whisper/non_whisper/alignment.py:58-230]()

## Configuration Options

### Audio Processing Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio_type` | str | 'str' | Format for inference_func: 'str' (path), 'byte' (bytes), 'torch' (tensor), 'numpy' (array) |
| `input_sr` | int | None | Input audio sample rate |
| `model_sr` | int | 16000 | Sample rate expected by ASR model |
| `denoiser` | str | None | Denoiser: 'demucs', 'dfnet', 'noisereduce' |
| `denoiser_options` | dict | None | Options for denoiser |
| `only_voice_freq` | bool | False | Filter to 200-5000Hz (human speech range) |

Sources: [stable_whisper/non_whisper/alignment.py:147-165]()

### Alignment Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `decode` | Callable | None | Token-to-text function (required if no word timings) |
| `encode` | Callable | None | Text-to-token function (required if no word timings) |
| `split_words_by_space` | bool | True | Whether spaces delimit words (language-dependent) |
| `token_step` | int | 100 | Max tokens per alignment pass |
| `word_dur_factor` | float | 2.0 | Factor for local max word duration |
| `max_word_dur` | float | 3.0 | Global max word duration in seconds |
| `fast_mode` | bool | False | Speed up with duration constraints |
| `failure_threshold` | float | None | Abort if zero-duration words exceed this fraction |

Sources: [stable_whisper/non_whisper/alignment.py:104-125]()

### Silence Detection Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vad` | bool/dict | False | Enable Silero VAD or dict of VAD options |
| `vad_threshold` | float | 0.35 | Speech detection threshold for VAD |
| `q_levels` | int | 20 | Quantization levels for non-VAD silence detection |
| `k_size` | int | 5 | Kernel size for non-VAD pooling |
| `nonspeech_skip` | float | 5.0 | Skip silence sections ≥ this duration (seconds) |

Sources: [stable_whisper/non_whisper/alignment.py:115-156]()

### Post-Processing Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `suppress_silence` | bool | True | Adjust timestamps based on detected silence |
| `suppress_word_ts` | bool | True | Apply silence suppression to word timestamps |
| `min_word_dur` | float | None | Minimum word duration for suppression |
| `min_silence_dur` | float | None | Minimum silence duration to consider |
| `regroup` | bool/str | True | Regroup algorithm or False to disable |
| `prepend_punctuations` | str | None | Punctuations to prepend to next word |
| `append_punctuations` | str | None | Punctuations to append to previous word |

Sources: [stable_whisper/non_whisper/alignment.py:132-169]()

## Direct Aligner Usage

For granular control, instantiate `Aligner` directly instead of using `transcribe_any()`:

### Aligner Initialization

```python
from stable_whisper import Aligner

def inference_func(audio_segment, word_tokens):
    """
    Compute word timestamps for audio segment.
    
    Args:
        audio_segment: torch.Tensor of audio samples
        word_tokens: List of WordToken objects
    
    Returns:
        List of dicts with keys: 'word', 'start', 'end', 'probability'
    """
    # Implementation specific to your ASR model
    return word_timings

aligner = Aligner(
    inference_func=inference_func,
    decode=decode_tokens,      # Token IDs -> text
    encode=encode_text,        # Text -> token IDs
    sample_rate=16000,
    max_segment_length='30s',  # Or integer sample count
    time_precision=0.02,       # Timestamp precision
    token_step=100,
    word_dur_factor=2.0,
    max_word_dur=3.0
)
```

### Aligner Methods

**Full Alignment:**
```python
# Align text with audio from scratch
result = aligner.align(
    audio='audio.wav',        # str/array/tensor/bytes/AudioLoader
    text='transcription text' # str/List[int]/WhisperResult
)
```

**Confined Alignment:**
```python
# Align within predefined segment boundaries (faster, no fallback)
result = aligner.align_words(
    audio='audio.wav',
    result=segments_with_timestamps,  # WhisperResult or List[dict]
    normalize_text=True,               # Normalize text before alignment
    inplace=True                       # Update result object directly
)
```

### Supporting Data Classes

**BasicWordTiming** ([stable_whisper/non_whisper/alignment.py:19-26]()):
```python
@dataclass
class BasicWordTiming:
    word: str
    start: float
    end: float
    tokens: List[int]
    probability: float
```

**WordToken** ([stable_whisper/non_whisper/alignment.py:39-56]()):
```python
@dataclass
class WordToken:
    word: str
    tokens: List[int]
    is_padding: bool
    
    def append(other: WordToken)  # Merge with following word
    def prepend(other: WordToken) # Merge with preceding word
```

**AlignmentTmpData** ([stable_whisper/non_whisper/alignment.py:28-36]()):
Used internally to track temporary alignment state during fallback operations.

Sources: [stable_whisper/non_whisper/alignment.py:19-56](), [stable_whisper/non_whisper/alignment.py:58-230](), [stable_whisper/non_whisper/alignment.py:252-474]()

## Advanced Usage: The Aligner Class

For more control over the alignment process, you can use the `Aligner` class directly:

```mermaid
classDiagram
    class Aligner {
        +__init__(inference_func, decode, encode, ...)
        +align(audio, text)
        +align_words(audio, result, normalize_text, inplace)
        -_reset()
        -_load_text(text)
        -_load_audio(audio)
        -_compute_timestamps(audio_segment, word_tokens)
        -_suppress_silence(result)
    }
    
    class AlignmentTmpData {
        +word
        +extra_words
        +mask
        +offset
        +clear()
    }
    
    class WordToken {
        +word
        +tokens
        +is_padding
        +append(other)
        +prepend(other)
    }
    
    Aligner --> AlignmentTmpData : uses
    Aligner --> WordToken : processes
```

The Aligner class requires three key functions to operate:

1. `inference_func`: Function that computes timestamps of audio segments
2. `decode`: Function for decoding tokens to text
3. `encode`: Function for encoding text to tokens

Sources: [stable_whisper/non_whisper/alignment.py:58-189](), [stable_whisper/non_whisper/alignment.py:245-387]()

## Integration with Audio Processing

The non-Whisper ASR integration works seamlessly with stable-ts's audio processing capabilities:

```mermaid
flowchart LR
    A["Audio Input"] --> B["AudioLoader"]
    B --> C["Optional Processing"]
    C --> D["Audio Preprocessing"]
    D -->|"Preprocessed Audio"| E["Custom ASR Function"]
    E -->|"Transcription Data"| F["transcribe_any()"]
    
    subgraph "Optional Processing"
        G["Demucs (Voice Isolation)"]
        H["Frequency Filtering"]
        I["Voice Activity Detection"]
    end
    
    F --> J["Alignment Engine"]
    J --> K["Timestamp Refinement"]
    K --> L["WhisperResult"]
    L --> M["Output Formats"]
    
    subgraph "Output Formats"
        N["SRT/VTT"]
        O["JSON"]
        P["TSV"]
        Q["TXT"]
    end
```

Sources: [examples/non-whisper.ipynb:347-382]()

## Conclusion

The Non-Whisper ASR Integration system provides a flexible way to use stable-ts's advanced timestamp refinement and word alignment capabilities with any ASR system. By implementing a simple wrapper function, you can bring the benefits of stable-ts to your preferred ASR technology.

This modular approach allows for a customized transcription pipeline that can be adapted to different ASR technologies while maintaining the core benefits of stable-ts: reliable timestamps, noise suppression, and clean subtitle output.

---

# Page: Audio Processing Pipeline

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/whisper_word_level/original_whisper.py](stable_whisper/whisper_word_level/original_whisper.py)

</details>



This document covers the audio processing capabilities within the `stable-ts` library. Audio processing is a critical component that handles loading, preprocessing, and enhancing audio files before they are fed into the transcription engine. For information about the transcription engine itself, see [Architecture and Core Components](#2).

## 1. Overview

The audio processing system in `stable-ts` is responsible for:

1. Loading audio from various sources (files, URLs, bytes, tensors)
2. Converting audio to a consistent format for transcription
3. Enhancing audio quality through voice isolation and denoising
4. Identifying speech segments using voice activity detection
5. Providing both synchronous and streaming APIs for audio processing

### Audio Processing Pipeline

```mermaid
flowchart TD
    Input["Audio Input\n(file, URL, bytes, tensor)"] --> LoadAudio["load_audio() / load_source()"]
    LoadAudio --> Streaming{"Streaming?"}
    Streaming -->|"Yes"| AudioLoader["AudioLoader class\nChunked processing"]
    Streaming -->|"No"| PrepAudio["prep_audio()\nEntire file processing"]
    
    PrepAudio --> Denoising{"Apply Denoiser?"}
    AudioLoader --> ChunkProcessing["Process audio chunks"]
    ChunkProcessing --> Denoising
    
    Denoising -->|"Yes"| DenoisingModel["Denoiser Models:\n- Demucs\n- DFNet\n- NoiseReduce"]
    Denoising -->|"No"| VoiceFreq{"Filter Voice Frequencies?"}
    
    DenoisingModel --> VoiceFreq
    VoiceFreq -->|"Yes"| FreqFilter["voice_freq_filter()\n200-5000 Hz"]
    VoiceFreq -->|"No"| Output["Processed Audio\n(torch.Tensor)"]
    
    FreqFilter --> Output
```

Sources: [stable_whisper/audio/__init__.py:74-149]()

## 2. Audio Loading System

The audio loading system handles various audio sources and formats, converting them to the standardized format required by Whisper models: 16kHz mono audio as a PyTorch tensor.

### 2.1 Core Functions

The primary function for loading and processing audio is `prep_audio()`, which handles:

- Loading audio from files, URLs, bytes or tensors
- Applying denoising if requested
- Filtering for voice frequencies if requested
- Returning a standardized torch.Tensor

```python
# Example usage of prep_audio
from stable_whisper.audio import prep_audio

# Basic audio loading
audio = prep_audio("path/to/audio.mp3")

# With denoising
audio = prep_audio("path/to/audio.mp3", denoiser="demucs")

# With voice frequency filtering
audio = prep_audio("path/to/audio.mp3", only_voice_freq=True)
```

Sources: [stable_whisper/audio/__init__.py:74-149]()

### 2.2 AudioLoader Class

The `AudioLoader` class provides a more advanced interface for loading audio, with support for:

- Streaming audio in chunks
- Processing very large files without loading them completely into memory
- Seeking to specific positions in the audio
- Loading only specific sections of audio

```mermaid
classDiagram
    class AudioLoader {
        +source: Union[str, np.ndarray, torch.Tensor, bytes]
        +buffer_size: int
        +sr: int
        +stream: bool
        +denoiser: Optional[str]
        +only_voice_freq: bool
        +next_chunk(seek: int, size: Optional[int]) -> torch.Tensor
        +next_valid_chunk(seek: int, size: Optional[int]) -> Tuple[torch.Tensor, int]
        +get_duration(ndigits: int) -> float
        +terminate()
    }
```

Sources: [stable_whisper/audio/__init__.py:152-638]()

### 2.3 Streaming Flow

When using `AudioLoader` for streaming, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Client
    participant AudioLoader
    participant FFmpeg
    participant Denoiser
    
    Client->>AudioLoader: Create loader(source, options)
    AudioLoader->>FFmpeg: Start subprocess for streaming
    
    loop Until all audio processed
        Client->>AudioLoader: next_chunk(seek)
        AudioLoader->>FFmpeg: Read samples
        FFmpeg-->>AudioLoader: Raw audio bytes
        
        alt Denoising enabled
            AudioLoader->>Denoiser: Process audio
            Denoiser-->>AudioLoader: Denoised audio
        end
        
        alt Voice frequency filtering enabled
            AudioLoader->>AudioLoader: Apply voice_freq_filter
        end
        
        AudioLoader-->>Client: Processed audio chunk
    end
    
    Client->>AudioLoader: terminate()
    AudioLoader->>FFmpeg: Terminate subprocess
    AudioLoader->>AudioLoader: Save processed audio if needed
```

Sources: [stable_whisper/audio/__init__.py:402-430](), [stable_whisper/audio/__init__.py:552-591]()

## 3. Voice Isolation and Denoising

The library supports multiple voice isolation and denoising methods to improve transcription accuracy in noisy environments.

### 3.1 Supported Denoisers

`stable-ts` integrates with three denoising systems:

| Denoiser | Description | Implementation |
|----------|-------------|----------------|
| `demucs` | Facebook's audio source separation model | `demucs_audio()` |
| `dfnet` | Deep Filtering Network | `dfnet_audio()` |
| `noisereduce` | Spectral gating noise reduction | `noisereduce_audio()` |

The denoiser interface is standardized, allowing for easy selection between methods:

```mermaid
flowchart TD
    AudioInput["Audio Input"] --> DenoisingSelection["denoiser parameter"]
    
    DenoisingSelection -->|"denoiser='demucs'"| Demucs["demucs_audio()"]
    DenoisingSelection -->|"denoiser='dfnet'"| DFNet["dfnet_audio()"]
    DenoisingSelection -->|"denoiser='noisereduce'"| NoiseReduce["noisereduce_audio()"]
    
    Demucs & DFNet & NoiseReduce --> ProcessedAudio["Processed Audio"]
```

Sources: [stable_whisper/audio/__init__.py:10-12](), [stable_whisper/audio/__init__.py:19-23]()

### 3.2 Denoising Process

The denoising process occurs within the audio processing pipeline:

1. The appropriate denoiser model is loaded using the corresponding `load_X_model()` function
2. Audio is passed to the denoiser's processing function
3. The denoised audio is returned as a tensor

Denoising can be customized through additional options passed in the `denoiser_options` dictionary parameter.

Sources: [stable_whisper/audio/__init__.py:26-33](), [stable_whisper/audio/__init__.py:286-291]()

## 4. Voice Frequency Filtering

The `voice_freq_filter` function focuses on the frequency range where human speech is most prevalent (approximately 200-5000 Hz). This can improve transcription accuracy by reducing interference from non-speech frequencies.

Key aspects of voice frequency filtering:

- Applied when `only_voice_freq=True` is passed to audio processing functions
- Works independently or in combination with denoisers
- Implemented as a bandpass filter focused on speech frequencies
- Can significantly improve transcription in environments with low-frequency noise (HVAC, motors) or high-frequency noise (hissing)

Sources: [stable_whisper/audio/__init__.py:8](), [stable_whisper/audio/__init__.py:147-148]()

## 5. Integration with Transcription System

The audio processing system interfaces with the transcription engine through a standardized format:

```mermaid
flowchart LR
    subgraph "Audio Processing System"
        AudioLoading["load_audio() / AudioLoader"]
        Denoising["Voice Isolation / Denoising"]
        FrequencyFiltering["Voice Frequency Filtering"]
        
        AudioLoading --> Denoising
        Denoising --> FrequencyFiltering
    end
    
    subgraph "Transcription Engine"
        DecodingTaskStable["DecodingTaskStable class"]
        WhisperModel["Whisper Model Variants"]
        
        DecodingTaskStable --> WhisperModel
    end
    
    FrequencyFiltering -->|"Audio tensor\n(mono, 16kHz)"| DecodingTaskStable
    WhisperModel -->|"WhisperResult"| TranscriptionOutput["Transcription Output"]
```

The processed audio tensor is passed to the decoding system, which uses it for the transcription process. The audio processing system helps ensure optimal audio quality for accurate transcription.

Sources: [stable_whisper/audio/__init__.py:74-149](), [stable_whisper/decode.py:69-110]()

## 6. Usage Examples

### 6.1 Basic Audio Loading

```python
from stable_whisper.audio import prep_audio

# Load from file
audio = prep_audio("path/to/file.mp3")

# Load from URL
audio = prep_audio("https://example.com/audio.wav")

# Load with denoising
audio = prep_audio("path/to/file.mp3", denoiser="demucs")
```

### 6.2 Streaming Audio Processing

```python
from stable_whisper.audio import AudioLoader

# Create a streaming loader
loader = AudioLoader(
    "path/to/long_file.mp3", 
    buffer_size="30s",  # 30-second chunks
    stream=True,
    denoiser="dfnet"
)

# Process in chunks
chunk = loader.next_chunk(0)
while chunk is not None:
    # Process chunk
    # ...
    # Get next chunk
    chunk = loader.next_chunk(len(chunk))

# Clean up
loader.terminate()
```

### 6.3 Selective Section Loading

```python
from stable_whisper.audio import AudioLoader

# Load only specific sections of audio
loader = AudioLoader(
    "path/to/file.mp3",
    load_sections=[(10.5, 45.2), (60.0, 90.0)],  # Only load these time ranges
    denoiser="noisereduce"
)
```

## 7. Performance Considerations

When working with the audio processing system, consider the following performance factors:

| Feature | Performance Impact | When to Use |
|---------|-------------------|-------------|
| Streaming API | Lower memory usage | For very large files |
| Demucs denoiser | High CPU/GPU usage | For significantly noisy audio |
| DFNet denoiser | Medium CPU/GPU usage | For moderate noise removal |
| NoiseReduce | Low CPU usage | For light noise removal |
| Voice frequency filtering | Very low CPU usage | For focusing on speech frequencies |

For optimal performance with long audio files, use the `AudioLoader` class with appropriate `buffer_size` settings to control memory usage.

Sources: [stable_whisper/audio/__init__.py:152-291]()

---

# Page: Audio Loading

# Audio Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/whisper_word_level/original_whisper.py](stable_whisper/whisper_word_level/original_whisper.py)

</details>



This page documents how stable-ts loads audio from various input formats and converts them into a standardized representation for transcription. Audio loading handles format detection, resampling, streaming, and optional preprocessing like denoising and frequency filtering.

For information about audio preprocessing (denoising, filtering), see [Preprocessing and Denoising](#5.2). For silence detection that operates on loaded audio, see [Voice Activity Detection](#5.3).

---

## Purpose and Scope

The audio loading subsystem is responsible for accepting audio in multiple formats and converting it into a uniform representation suitable for Whisper's mel-spectrogram generation. This includes:

- **Format handling**: Files, URLs, raw arrays, tensors, and byte streams
- **Resampling**: Converting all audio to 16kHz sample rate
- **Streaming**: Loading long audio files in chunks to manage memory
- **Integration points**: Connecting to preprocessing and silence detection pipelines

Sources: [README.md:153-156](), [stable_whisper/whisper_word_level/original_whisper.py:29](), [stable_whisper/whisper_word_level/original_whisper.py:92-95]()

---

## Supported Input Formats

Stable-ts accepts audio in five distinct input types, each handled differently by the loading system:

| Input Type | Description | Requirements | Example |
|------------|-------------|--------------|---------|
| `str` | File path or URL | FFmpeg required for files; FFmpeg or yt-dlp for URLs | `'audio.mp3'`, `'https://example.com/audio.wav'` |
| `np.ndarray` | NumPy array | Must be pre-resampled to 16kHz | `numpy.array([...])` |
| `torch.Tensor` | PyTorch tensor | Must be pre-resampled to 16kHz | `torch.tensor([...])` |
| `bytes` | Raw audio file bytes | FFmpeg required for decoding | `open('audio.mp3', 'rb').read()` |
| `AudioLoader` | Pre-configured loader | Already initialized with settings | `AudioLoader(...)` |

When arrays or tensors are provided, stable-ts assumes they are already sampled at 16kHz. For all other formats, resampling is handled automatically using FFmpeg.

Sources: [README.md:153-156](), [stable_whisper/whisper_word_level/original_whisper.py:92-95](), [stable_whisper/whisper_word_level/original_whisper.py:822-823]()

---

## AudioLoader Class

The `AudioLoader` class is the central component for audio loading. It encapsulates all format handling, streaming, and preprocessing coordination.

### Instantiation Logic

```mermaid
graph TB
    INPUT["Audio Input<br/>(str, ndarray, Tensor, bytes, AudioLoader)"]
    CHECK{"Is AudioLoader?"}
    VALIDATE["validate_external_args()<br/>Check compatibility with<br/>vad, stream, denoiser options"]
    CREATE["Create new AudioLoader<br/>with configuration"]
    READY["AudioLoader ready for use"]
    
    INPUT --> CHECK
    CHECK -->|Yes| VALIDATE
    CHECK -->|No| CREATE
    VALIDATE --> READY
    CREATE --> READY
    
    style INPUT fill:#f9f9f9
    style READY fill:#e8f5e9
```

**Diagram: AudioLoader Instantiation Flow**

When audio is passed to transcription functions, the system first checks if it's already an `AudioLoader` instance. If so, it validates that external arguments (VAD settings, streaming mode, denoiser configuration) are compatible. Otherwise, it creates a new `AudioLoader` with the specified configuration.

Sources: [stable_whisper/whisper_word_level/original_whisper.py:289-311]()

### Key AudioLoader Parameters

The `AudioLoader` constructor accepts several critical parameters that control its behavior:

```python
AudioLoader(
    audio,                    # Input audio in any supported format
    stream=None,              # Enable chunk-based loading (default: True for str, False otherwise)
    denoiser=None,            # Denoiser name (e.g., 'demucs', 'dfnet')
    denoiser_options=None,    # Options for the denoiser
    only_voice_freq=False,    # Apply 200-5000 Hz bandpass filter
    only_ffmpeg=False,        # Use only FFmpeg (not yt-dlp) for URLs
    verbose=None,             # Display progress information
    new_chunk_divisor=512,    # Chunk size divisor for VAD compatibility
    load_sections=None        # List of [start, end] timestamps to load
)
```

Sources: [stable_whisper/whisper_word_level/original_whisper.py:300-311]()

### Core Methods

```mermaid
graph LR
    AL["AudioLoader"]
    
    subgraph "Primary Methods"
        NVC["next_valid_chunk(seek, size)<br/>Returns next audio segment"]
        GD["get_duration(precision)<br/>Returns total duration"]
        UPC["update_post_prep_callback()<br/>Registers preprocessing callback"]
        T["terminate()<br/>Cleanup resources"]
    end
    
    AL --> NVC
    AL --> GD
    AL --> UPC
    AL --> T
    
    NVC --> |"Returns"| CHUNK["(audio_segment, new_seek)"]
    GD --> |"Returns"| DUR["duration in seconds"]
```

**Diagram: AudioLoader Core Methods**

The `AudioLoader` exposes methods that abstract away the complexity of different input formats:

- **`next_valid_chunk(seek_sample, chunk_size)`**: Returns the next chunk of audio starting from `seek_sample` with the specified size. Returns `None` when audio is exhausted. Used during streaming transcription. [stable_whisper/whisper_word_level/original_whisper.py:494]()

- **`get_duration(precision)`**: Returns the total duration of the audio in seconds. Precision parameter affects the number of decimal places. [stable_whisper/whisper_word_level/original_whisper.py:425]()

- **`update_post_prep_callback(callback)`**: Registers a callback function to be invoked after each chunk is preprocessed. Used to integrate with `NonSpeechPredictor`. [stable_whisper/whisper_word_level/original_whisper.py:442]()

- **`terminate()`**: Cleans up resources, particularly important for streaming audio. [stable_whisper/whisper_word_level/original_whisper.py:731]()

Sources: [stable_whisper/whisper_word_level/original_whisper.py:425](), [stable_whisper/whisper_word_level/original_whisper.py:442](), [stable_whisper/whisper_word_level/original_whisper.py:494](), [stable_whisper/whisper_word_level/original_whisper.py:731]()

---

## Audio Format Conversion Pipeline

The conversion from various input formats to the standardized representation follows this pipeline:

```mermaid
graph TB
    subgraph "Input Processing"
        STR["String Input<br/>(file/URL)"]
        ARR["Array/Tensor Input<br/>(ndarray/Tensor)"]
        BYT["Bytes Input<br/>(file bytes)"]
        
        STR --> FFMPEG["FFmpeg/yt-dlp<br/>Decode & Resample to 16kHz"]
        BYT --> FFMPEG
        ARR --> CHECK["Check if 16kHz"]
    end
    
    subgraph "Optional Preprocessing"
        FFMPEG --> DENOISE{"Denoiser<br/>enabled?"}
        CHECK --> DENOISE
        DENOISE -->|Yes| DENOISER["Apply denoiser<br/>(Demucs/DeepFilterNet/noisereduce)"]
        DENOISE -->|No| VOICEFREQ
        DENOISER --> VOICEFREQ{"Voice freq<br/>filter?"}
        VOICEFREQ -->|Yes| BANDPASS["Bandpass filter<br/>200-5000 Hz"]
        VOICEFREQ -->|No| READY
        BANDPASS --> READY
    end
    
    subgraph "Output"
        READY["Audio ready for<br/>mel-spectrogram"]
    end
    
    style READY fill:#e8f5e9
```

**Diagram: Audio Format Conversion Pipeline**

The pipeline operates in stages:

1. **Format Detection & Decoding**: Input type determines the decoding path
2. **Resampling**: All audio is converted to 16kHz (Whisper's expected sample rate)
3. **Optional Preprocessing**: Denoising and frequency filtering if enabled
4. **Output**: Standardized audio array ready for processing

For string and byte inputs, FFmpeg handles format detection automatically, supporting virtually any audio/video format. The `only_ffmpeg` parameter controls whether yt-dlp is used as a fallback for URLs (yt-dlp can handle more streaming services but is slower).

Sources: [stable_whisper/whisper_word_level/original_whisper.py:289-311](), [README.md:179](), [README.md:216-217]()

---

## Streaming Mode

Streaming mode enables processing of long audio files without loading the entire file into memory. This is particularly important for:

- Long recordings (hours of audio)
- Limited memory environments
- Real-time or near-real-time processing

### Streaming Behavior

The `stream` parameter controls whether audio is loaded incrementally:

| Input Type | Default `stream` | Behavior |
|------------|------------------|----------|
| `str` (file/URL) | `True` | Load in 30-second chunks |
| `np.ndarray` | `False` | Already in memory |
| `torch.Tensor` | `False` | Already in memory |
| `bytes` | `False` | Decode entire buffer |
| `AudioLoader` | As configured | Respects existing setting |

When `stream=True`, the `AudioLoader` loads audio in chunks of approximately 30 seconds (`N_SAMPLES = 480000` samples at 16kHz). The transcription loop repeatedly calls `next_valid_chunk()` to fetch the next segment.

Sources: [stable_whisper/whisper_word_level/original_whisper.py:161-163](), [stable_whisper/whisper_word_level/original_whisper.py:223-224](), [stable_whisper/whisper_word_level/original_whisper.py:303]()

### Chunk Processing Loop

```mermaid
sequenceDiagram
    participant T as "Transcription Loop"
    participant AL as "AudioLoader"
    participant NSP as "NonSpeechPredictor"
    participant M as "Model"
    
    T->>AL: next_valid_chunk(seek_sample, N_SAMPLES)
    AL->>AL: Load/decode next 30s
    AL->>NSP: Post-prep callback
    NSP->>NSP: Analyze chunk for silence
    AL->>T: Return (audio_segment, new_seek)
    T->>M: Generate mel-spectrogram
    M->>M: Transcribe segment
    T->>T: Increment seek_sample
    T->>AL: next_valid_chunk(seek_sample, N_SAMPLES)
    Note over AL: Repeat until audio exhausted
```

**Diagram: Streaming Audio Processing Sequence**

The streaming loop operates as follows:

1. **Chunk Request**: Transcription loop requests next chunk starting at `seek_sample`
2. **Load & Preprocess**: `AudioLoader` loads and preprocesses the chunk
3. **Silence Analysis**: `NonSpeechPredictor` callback analyzes the chunk
4. **Transcription**: Chunk is converted to mel-spectrogram and transcribed
5. **Advance**: `seek_sample` is incremented by chunk size
6. **Repeat**: Process continues until `next_valid_chunk()` returns `None`

The `new_seek` returned by `next_valid_chunk()` may differ from the requested `seek_sample` if the audio has gaps or if clip timestamps are specified via `load_sections`.

Sources: [stable_whisper/whisper_word_level/original_whisper.py:492-512](), [stable_whisper/whisper_word_level/original_whisper.py:712-723]()

### VAD Compatibility

When VAD (Voice Activity Detection) is enabled, the chunk divisor is set to 512 to ensure chunk boundaries align with VAD frame boundaries:

```python
new_chunk_divisor=512 if vad else None
```

This prevents timing misalignment between VAD predictions and audio chunks.

Sources: [stable_whisper/whisper_word_level/original_whisper.py:309]()

---

## Integration with Preprocessing

The `AudioLoader` serves as the integration point between raw audio input and preprocessing systems (denoising, frequency filtering, silence detection).

### Preprocessing Configuration

```mermaid
graph TB
    subgraph "Configuration Sources"
        TC["transcribe() parameters"]
        AL_ARGS["AudioLoader constructor args"]
    end
    
    subgraph "AudioLoader State"
        AL["AudioLoader instance"]
        DEN_CFG["denoiser settings"]
        FREQ_CFG["only_voice_freq flag"]
        VAD_CFG["vad configuration"]
    end
    
    subgraph "Preprocessing Components"
        DENOISER["Denoiser module<br/>(Demucs/DeepFilterNet/etc)"]
        BANDPASS["Bandpass filter<br/>200-5000 Hz"]
        NSP["NonSpeechPredictor<br/>(VAD integration)"]
    end
    
    TC --> AL_ARGS
    AL_ARGS --> AL
    AL --> DEN_CFG
    AL --> FREQ_CFG
    AL --> VAD_CFG
    
    DEN_CFG -.configures.-> DENOISER
    FREQ_CFG -.enables.-> BANDPASS
    VAD_CFG -.configures.-> NSP
    
    AL -->|"update_post_prep_callback()"| NSP
```

**Diagram: AudioLoader Preprocessing Integration**

The `AudioLoader` receives preprocessing configuration and coordinates with external components:

- **Denoiser Configuration**: Passed to `AudioLoader` constructor and applied during chunk loading
- **Voice Frequency Filter**: Applied after denoising if `only_voice_freq=True`
- **VAD Integration**: `NonSpeechPredictor` registers a callback via `update_post_prep_callback()` to analyze each chunk after preprocessing

Sources: [stable_whisper/whisper_word_level/original_whisper.py:289-311](), [stable_whisper/whisper_word_level/original_whisper.py:442]()

### Preprocessing Callback Flow

When preprocessing is enabled, each audio chunk goes through this callback mechanism:

1. `AudioLoader` preprocesses chunk (denoise, filter)
2. Registered callback is invoked with preprocessed chunk
3. `NonSpeechPredictor.get_on_prep_callback()` analyzes chunk for silence
4. Silence predictions are stored for later use in timestamp adjustment
5. Original audio (or preprocessed) is returned to transcription loop

This design allows silence detection to operate on the same audio that will be transcribed, ensuring timing consistency.

Sources: [stable_whisper/whisper_word_level/original_whisper.py:427-442](), [stable_whisper/whisper_word_level/original_whisper.py:504]()

---

## AudioLoader Validation

When an existing `AudioLoader` instance is passed to transcription functions, validation ensures consistency:

```python
if isinstance(audio, AudioLoader):
    audio.validate_external_args(
        sr=SAMPLE_RATE,
        vad=vad,
        stream=stream,
        denoiser=denoiser,
        denoiser_options=denoiser_options,
        only_voice_freq=only_voice_freq
    )
    audio.load_sections = clip_timestamps
```

The `validate_external_args()` method checks that the `AudioLoader`'s internal configuration matches the parameters passed to `transcribe()`. This prevents mismatches like:

- Sample rate mismatch (AudioLoader configured for 44.1kHz but model expects 16kHz)
- VAD settings conflict (AudioLoader without VAD but transcription requests VAD)
- Streaming mode mismatch (AudioLoader in non-streaming mode but transcription expects streaming)

If validation fails, an error is raised indicating which parameter is inconsistent.

Sources: [stable_whisper/whisper_word_level/original_whisper.py:289-298]()

---

## Clip Timestamps

The `clip_timestamps` parameter allows selective loading of specific time ranges from audio:

```python
clip_timestamps = [
    [0.0, 30.0],      # Load 0-30 seconds
    [60.0, 90.0],     # Load 60-90 seconds
    [120.0, None]     # Load 120 seconds to end
]
```

When specified, `AudioLoader` only loads the requested sections, skipping other portions. This is useful for:

- Processing specific segments of long recordings
- Batch processing of known speech regions
- Reducing processing time by skipping silence/music

The last clip can omit the end timestamp (or use `None`) to process until the end of the file.

Sources: [stable_whisper/whisper_word_level/original_whisper.py:280-288](), [stable_whisper/whisper_word_level/original_whisper.py:298](), [README.md:205-207]()

---

## Memory Management

The `AudioLoader` implements careful memory management to handle long audio files:

### Chunk-Based Loading

When `stream=True`, audio is never fully loaded into memory. Instead, `next_valid_chunk()` loads only the next 30-second segment, processes it, and discards it before loading the next segment.

### Termination Cleanup

The `terminate()` method should be called when transcription is complete to clean up resources:

```python
audio.terminate()
```

This is particularly important when processing URLs or streams where FFmpeg processes may remain active. The transcription functions automatically call `terminate()` after processing completes or on interruption.

Sources: [stable_whisper/whisper_word_level/original_whisper.py:731]()

### Resume Functionality

For very long audio files, stable-ts supports resuming interrupted transcriptions. The `AudioLoader` can be configured to start from a specific timestamp:

```python
# Resume from 120 seconds into the audio
seek_sample = round(120.0 * SAMPLE_RATE)
```

When combined with the resume feature in `transcribe()`, this allows processing to continue from where it left off without re-processing already transcribed segments.

Sources: [stable_whisper/whisper_word_level/original_whisper.py:446-462]()

---

## Summary

The audio loading subsystem provides a flexible, format-agnostic interface for ingesting audio into stable-ts. Key characteristics:

- **Format Flexibility**: Accepts files, URLs, arrays, tensors, and bytes
- **Streaming Support**: Handles long files via chunk-based loading
- **Preprocessing Integration**: Coordinates denoising and filtering
- **Memory Efficiency**: Processes audio in manageable segments
- **Validation**: Ensures configuration consistency across system boundaries

The `AudioLoader` class encapsulates all format-specific logic, presenting a uniform interface to the transcription pipeline regardless of the original input format.

Sources: [stable_whisper/whisper_word_level/original_whisper.py:289-311](), [stable_whisper/whisper_word_level/original_whisper.py:492-512](), [README.md:153-156]()

---

# Page: Preprocessing and Denoising

# Voice Isolation and Denoising

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/whisper_word_level/original_whisper.py](stable_whisper/whisper_word_level/original_whisper.py)

</details>



## Purpose and Scope

This document details the voice isolation and denoising capabilities within the stable-ts library. These components serve as audio preprocessing tools to improve transcription quality by removing background noise and isolating vocal content before feeding audio to speech recognition models. For information on how these processed audio files are loaded and further preprocessed, see [Audio Loading and Preprocessing](#4.1).

## Architecture Overview

stable-ts implements three primary methods for voice isolation and denoising, each leveraging different external libraries:

1. **Noise Reduction** using the `noisereduce` library
2. **Voice Isolation** using Facebook's `demucs` library
3. **Noise Reduction** using the `DeepFilterNet` library

These components follow a common architectural pattern with consistent interfaces, making them interchangeable in the audio preprocessing pipeline.

```mermaid
flowchart TD
    A["Audio Input"] --> B{"Audio Preprocessing"}
    B --> C["Voice Isolation (Demucs)"]
    B --> D["Noise Reduction (noisereduce)"]
    B --> E["Noise Reduction (DeepFilterNet)"]
    
    C --> F["Processed Audio"]
    D --> F
    E --> F
    
    F --> G["Transcription Pipeline"]
    
    subgraph "External Libraries"
        H["demucs (Facebook)"]
        I["noisereduce"]
        J["DeepFilterNet"]
    end
    
    C --- H
    D --- I
    E --- J
```

Sources: [stable_whisper/audio/demucs.py](), [stable_whisper/audio/noisereduce.py](), [stable_whisper/audio/dfnet.py]()

## Common Interface

All three denoising/isolation methods implement a similar interface to ensure consistency and interchangeability. Each module provides:

1. A function to check if the required library is available
2. A function to load the model (with caching)
3. A main processing function that accepts various input formats

```mermaid
classDiagram
    class AudioProcessor {
        +is_library_available()
        +load_model(cache: bool)
        +process_audio(audio, input_sr, output_sr, model, device, save_path)
    }
    
    class NoiseReduceProcessor {
        +is_noisereduce_available()
        +load_noisereduce_model(cache: bool)
        +noisereduce_audio(audio, input_sr, output_sr, model, device, save_path)
    }
    
    class DemucsProcessor {
        +is_demucs_available()
        +load_demucs_model(cache: bool)
        +demucs_audio(audio, input_sr, output_sr, model, device, save_path)
    }
    
    class DFNetProcessor {
        +is_dfnet_available()
        +load_dfnet_model(cache: bool)
        +dfnet_audio(audio, input_sr, output_sr, model, device, save_path)
    }
    
    AudioProcessor <|-- NoiseReduceProcessor
    AudioProcessor <|-- DemucsProcessor
    AudioProcessor <|-- DFNetProcessor
```

Sources: [stable_whisper/audio/demucs.py](), [stable_whisper/audio/noisereduce.py](), [stable_whisper/audio/dfnet.py]()

## Noise Reduction with noisereduce

This component uses the `noisereduce` library to remove background noise from audio. It works by applying spectral gating techniques to suppress noise components.

### Key Functions

| Function | Description |
|----------|-------------|
| `is_noisereduce_available()` | Checks if the noisereduce library is installed |
| `load_noisereduce_model(cache=True, **kwargs)` | Creates a wrapper for the noisereduce library |
| `noisereduce_audio(audio, input_sr=None, output_sr=None, model=None, device="cuda", verbose=True, save_path=None, **noisereduce_options)` | Processes audio to remove noise |

### Implementation Details

The `NRWrapper` class serves as a simple wrapper around noisereduce's `reduce_noise` function:

```mermaid
sequenceDiagram
    participant User
    participant noisereduce_audio
    participant NRWrapper
    participant reduce_noise
    
    User->>noisereduce_audio: Call with audio input
    noisereduce_audio->>noisereduce_audio: Load audio if needed
    noisereduce_audio->>noisereduce_audio: Resample if needed
    
    alt model not provided
        noisereduce_audio->>NRWrapper: Create new wrapper
    end
    
    noisereduce_audio->>NRWrapper: Process audio
    NRWrapper->>reduce_noise: Call with configured params
    reduce_noise-->>NRWrapper: Return denoised audio
    NRWrapper-->>noisereduce_audio: Return processed tensor
    
    alt output_sr specified
        noisereduce_audio->>noisereduce_audio: Resample output
    end
    
    alt save_path provided
        noisereduce_audio->>noisereduce_audio: Save audio
    end
    
    noisereduce_audio-->>User: Return processed audio
```

Sources: [stable_whisper/audio/noisereduce.py:17-35](), [stable_whisper/audio/noisereduce.py:38-87]()

## Voice Isolation with Demucs

This component uses Facebook's `demucs` library, specifically the HTDemucs model, to isolate vocals from mixed audio. Demucs is a source separation model that can decompose audio into separate stems (vocals, drums, bass, etc.).

### Key Functions

| Function | Description |
|----------|-------------|
| `is_demucs_available()` | Checks if the demucs library is installed |
| `load_demucs_model(cache=True)` | Loads the 'htdemucs' model |
| `apply_demucs_model(model, mix, shifts=0, split=True, overlap=0.25, transition_power=1., progress=False, device=None, num_workers=0, pool=None, as_dict=False)` | Low-level function to apply the model |
| `demucs_audio(audio, input_sr=None, output_sr=None, model=None, device=None, verbose=True, save_path=None, **demucs_options)` | High-level function for users to isolate vocals |

### Implementation Details

The `demucs_audio` function handles the preprocessing, model application, and postprocessing:

```mermaid
flowchart TD
    A["demucs_audio()"] --> B{"Is model provided?"}
    B -->|No| C["load_demucs_model()"]
    B -->|Yes| D["Use provided model"]
    C --> E["Process input"]
    D --> E
    
    E --> F{"Input type?"}
    F -->|File path/bytes| G["load_audio()"]
    F -->|Tensor| H{"Resample needed?"}
    
    G --> I["Prepare tensor"]
    H -->|Yes| J["resample()"]
    H -->|No| I
    J --> I
    
    I --> K["apply_demucs_model()"]
    K --> L["Split processing?"]
    L -->|Yes| M["Process in chunks with overlap"]
    L -->|No| N["Process whole audio"]
    
    M --> O["Extract vocals"]
    N --> O
    
    O --> P{"Output resampling needed?"}
    P -->|Yes| Q["resample()"]
    P -->|No| R{"Save output?"}
    Q --> R
    
    R -->|Yes| S["Save audio"]
    R -->|No| T["Return audio tensor"]
    S --> T
```

Sources: [stable_whisper/audio/demucs.py:20-30](), [stable_whisper/audio/demucs.py:33-150](), [stable_whisper/audio/demucs.py:153-214]()

## Noise Reduction with DeepFilterNet

This component uses the `DeepFilterNet` library to reduce noise in audio files. DeepFilterNet is a deep learning-based approach to speech enhancement and noise reduction.

### Key Functions

| Function | Description |
|----------|-------------|
| `is_dfnet_available()` | Checks if the DeepFilterNet library is installed |
| `load_dfnet_model(cache=True, **kwargs)` | Loads and initializes the DeepFilterNet model |
| `dfnet_audio(audio, input_sr=None, output_sr=None, model=None, device=None, verbose=True, save_path=None, **dfnet_options)` | Processes audio to reduce noise |

### Implementation Details

The `load_dfnet_model` function initializes the DeepFilterNet model and adds a convenient `enhance` method to it:

```mermaid
sequenceDiagram
    participant User
    participant dfnet_audio
    participant load_dfnet_model
    participant DeepFilterNet
    
    User->>dfnet_audio: Call with audio input
    
    alt model not provided
        dfnet_audio->>load_dfnet_model: Get model
        load_dfnet_model->>DeepFilterNet: Initialize model
        load_dfnet_model->>load_dfnet_model: Add enhance method wrapper
        load_dfnet_model-->>dfnet_audio: Return model
    end
    
    dfnet_audio->>dfnet_audio: Process audio input
    dfnet_audio->>DeepFilterNet: Call enhance
    DeepFilterNet-->>dfnet_audio: Return denoised audio
    
    alt output_sr specified
        dfnet_audio->>dfnet_audio: Resample output
    end
    
    alt save_path provided
        dfnet_audio->>dfnet_audio: Save audio
    end
    
    dfnet_audio-->>User: Return processed audio
```

Sources: [stable_whisper/audio/dfnet.py:18-36](), [stable_whisper/audio/dfnet.py:39-92]()

## Audio Processing Pipeline Integration

The voice isolation and denoising components integrate with the larger stable-ts pipeline, allowing for preprocessing of audio before transcription:

```mermaid
flowchart LR
    A["Raw Audio"] --> B{"Preprocessing Needed?"}
    B -->|No| F["Transcription"]
    B -->|Yes| C{"Select Method"}
    
    C -->|Voice Isolation| D["demucs_audio()"]
    C -->|Noise Reduction 1| E["noisereduce_audio()"]
    C -->|Noise Reduction 2| G["dfnet_audio()"]
    
    D --> F
    E --> F
    G --> F
    
    F --> H["WhisperResult"]
```

Sources: [stable_whisper/audio/demucs.py](), [stable_whisper/audio/noisereduce.py](), [stable_whisper/audio/dfnet.py]()

## Usage Examples

### Basic Usage

To use these audio preprocessing functions, you need to install the corresponding libraries first:

For noisereduce:
```
pip install -U noisereduce
```

For Demucs:
```
pip install -U demucs
```

For DeepFilterNet:
```
pip install -U deepfilternet
```

### Processing Audio with Different Methods

Here's how to use each method to process an audio file:

| Method | Example Usage |
|--------|--------------|
| Noise Reduction (noisereduce) | `from stable_whisper.audio.noisereduce import noisereduce_audio`<br>`denoised_audio = noisereduce_audio("input.wav", output_sr=16000)` |
| Voice Isolation (Demucs) | `from stable_whisper.audio.demucs import demucs_audio`<br>`vocals = demucs_audio("input.wav", output_sr=16000)` |
| Noise Reduction (DeepFilterNet) | `from stable_whisper.audio.dfnet import dfnet_audio`<br>`denoised_audio = dfnet_audio("input.wav", output_sr=16000)` |

Each function accepts various parameters to customize processing:
- `audio`: Input audio (file path, bytes, or tensor)
- `input_sr`: Sample rate of input audio (if tensor)
- `output_sr`: Desired sample rate of output audio
- `device`: Processing device ("cuda" or "cpu")
- `save_path`: Path to save processed audio
- Method-specific options (passed as kwargs)

Sources: [stable_whisper/audio/noisereduce.py:38-87](), [stable_whisper/audio/demucs.py:153-214](), [stable_whisper/audio/dfnet.py:39-92]()

## Performance Considerations

- GPU acceleration is supported by all three methods and is recommended for faster processing
- Demucs is more computationally intensive but offers better vocal isolation
- noisereduce is faster but may be less effective for complex noise profiles
- DeepFilterNet offers a good balance between speed and quality for speech enhancement

When processing long audio files, consider the memory requirements:
- Demucs processes audio in chunks with overlap for long files
- For limited memory environments, increase chunk size or reduce overlap

Sources: [stable_whisper/audio/demucs.py:33-150](), [stable_whisper/audio/noisereduce.py:38-87](), [stable_whisper/audio/dfnet.py:39-92]()

---

# Page: Voice Activity Detection

# Voice Activity Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/stabilization/__init__.py](stable_whisper/stabilization/__init__.py)
- [stable_whisper/stabilization/utils.py](stable_whisper/stabilization/utils.py)

</details>



## Purpose and Scope

This document describes the Voice Activity Detection (VAD) system in the stable-ts library. VAD is a critical component that distinguishes between speech and non-speech (silence or background noise) in audio files. In stable-ts, VAD is primarily used to improve timestamp accuracy by identifying and handling silent regions. For information about how these detected silent regions are used in stabilization, see [Stabilization System](#2.4).

## Overview

The VAD system in stable-ts provides multiple methods for detecting speech vs. non-speech sections in audio. This detection is crucial for:

1. Improving timestamp accuracy by adjusting segment boundaries
2. Suppressing silence to create more natural-sounding transcripts
3. Providing better word-level alignments by understanding audio content

The core implementation offers three approaches:
- Silero VAD-based detection (ML-based approach)
- Non-VAD detection using audio quantization
- Sample-based detection for simple silence identification

Sources: [stable_whisper/stabilization/__init__.py:5-14]()

## Architecture

### NonSpeechPredictor System

```mermaid
flowchart TD
    subgraph "NonSpeechPredictor Class"
        INIT["__init__()"] --> PRED["predict()"]
        PRED --> DETECT["Detection Method"]
        
        subgraph "Detection Method"
            VAD["predict_with_vad()"]
            NONVAD["predict_with_nonvad()"]
            SAMPLES["predict_with_samples()"]
        end
        
        DETECT --> RESULTS["Result Processing"]
        
        subgraph "Result Processing"
            FILTER["filter_timings()"]
            MASK["mask2timing()"]
            APPEND["_append_timings()"]
        end
    end
    
    AUDIO[("Audio Input")] --> INIT
    RESULTS --> TIMINGS["Non-speech Timings"]
    RESULTS --> MASK_OUT["Binary Mask"]
    RESULTS --> IS_SILENT["is_silent Flag"]
```

The `NonSpeechPredictor` class is the central component of the VAD system, with configurable detection strategies and processing methods.

Sources: [stable_whisper/stabilization/__init__.py:16-270]()

### Detection Methods

```mermaid
flowchart LR
    AUDIO[("Audio")] --> PRED["NonSpeechPredictor"]
    
    PRED --> VAD{"vad parameter?"}
    
    VAD -->|"vad=True"| SVAD["Silero VAD Model"]
    VAD -->|"vad=False"| NONVAD["Quantization & Kernel Method"]
    VAD -->|"vad=None"| SAMPLES["Direct Sample Analysis"]
    
    SVAD --> SPROB["Speech Probabilities"]
    SPROB --> THRESH["Apply Threshold"]
    THRESH --> MASK1["Generate Mask"]
    
    NONVAD --> QUANT["Audio Quantization"]
    QUANT --> KERNEL["Kernel Processing"]
    KERNEL --> MASK2["Generate Mask"]
    
    SAMPLES --> ZEROS["Detect Zero Samples"]
    ZEROS --> MASK3["Generate Mask"]
    
    MASK1 & MASK2 & MASK3 --> TIMING["Mask to Timings Conversion"]
    TIMING --> RESULT["Detection Result"]
```

The system offers three different approaches to detect non-speech regions, each with different strengths and characteristics.

Sources: [stable_whisper/stabilization/__init__.py:72-270]()

## NonSpeechPredictor

The `NonSpeechPredictor` class is the primary implementation for VAD in stable-ts. It provides a flexible interface for detecting non-speech segments in audio with multiple approaches.

### Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vad` | `bool, dict, None` | `False` | Whether to use Silero VAD model. Can be a dict of parameters for Silero VAD |
| `get_mask` | `bool` | `False` | Whether to return detection mask in addition to timings |
| `min_word_dur` | `float` | `None` | Minimum duration for word segments |
| `q_levels` | `int` | `20` | Quantization levels for non-VAD method |
| `k_size` | `int` | `5` | Kernel size for non-VAD method |
| `vad_threshold` | `float` | `0.35` | Threshold for speech detection using Silero VAD |
| `vad_onnx` | `bool` | `False` | Whether to use ONNX version of Silero VAD |
| `min_silence_dur` | `float` | `None` | Minimum duration of silence to be detected |

Sources: [stable_whisper/stabilization/__init__.py:16-64]()

### Prediction Methods

The `predict()` method automatically selects the appropriate prediction method based on the configuration:

- **VAD-based method** (`predict_with_vad`): Uses Silero VAD model to compute speech probabilities and identifies segments below the speech threshold as non-speech.
- **Non-VAD method** (`predict_with_nonvad`): Uses audio quantization and kernel-based processing to identify quiet sections.
- **Sample-based method** (`predict_with_samples`): Directly analyzes audio samples to detect silent regions.

All prediction methods return a dictionary containing:
- `timings`: Array of non-speech segment start/end times
- `mask`: Binary mask indicating speech/non-speech (if `get_mask=True`)
- `is_silent`: Flag indicating if the entire audio segment is considered silent

Sources: [stable_whisper/stabilization/__init__.py:78-270]()

## Silero VAD Integration

### VAD Model Management

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant NSP as "NonSpeechPredictor"
    participant VAD as "Silero VAD"
    participant CACHE as "Model Cache"
    
    APP->>NSP: Create with vad=True
    NSP->>NSP: _load_vad_model()
    NSP->>CACHE: Check for cached model
    
    alt Model in cache
        CACHE-->>NSP: Return cached model
    else Model not in cache
        NSP->>VAD: load_silero_vad_model()
        VAD-->>NSP: Model instance
        NSP->>CACHE: Store in cache
    end
    
    APP->>NSP: predict(audio)
    NSP->>VAD: compute_vad_probs()
    VAD-->>NSP: Speech probabilities
    NSP->>NSP: Process results
    NSP-->>APP: Return detection results
```

The system efficiently manages Silero VAD models with a caching mechanism, allowing models to be reused across multiple predictions.

Sources: [stable_whisper/stabilization/__init__.py:88-91](), [stable_whisper/stabilization/__init__.py:145-191]()

### Speech Probability Analysis

When using VAD, the system:
1. Processes audio with the Silero VAD model to obtain speech probabilities
2. Applies a threshold (`vad_threshold`) to classify each segment as speech or non-speech
3. Converts the binary classification into timestamp pairs (start/end of non-speech regions)
4. Optionally converts these timings back to a binary mask for visualization

This approach leverages machine learning to accurately identify speech patterns.

Sources: [stable_whisper/stabilization/__init__.py:193-216](), [stable_whisper/stabilization/__init__.py:218-239]()

## Non-VAD Detection Method

When VAD is disabled, the system uses a quantization-based approach:

1. Converts audio to loudness values
2. Quantizes these values into `q_levels` levels
3. Applies kernel averaging with size `k_size`
4. Generates a binary mask marking regions below the threshold as non-speech
5. Converts this mask to timestamp pairs

This approach is computationally lighter than VAD but may be less accurate for complex audio.

Sources: [stable_whisper/stabilization/__init__.py:241-254]()

## Silence Suppression

The `suppress_silence` function is a key component that uses VAD results to adjust transcription segments:

```mermaid
flowchart TD
    SEGMENT["Transcription Segment"] --> CHECK{"Has Silence Overlaps?"}
    TIMINGS["Non-speech Timings"] --> CHECK
    
    CHECK -->|"No"| DONE["No Changes"]
    CHECK -->|"Yes"| TYPE{"Type of Overlap"}
    
    TYPE -->|"Start Overlap"| ADJUST_START["Adjust Segment Start"]
    TYPE -->|"End Overlap"| ADJUST_END["Adjust Segment End"]
    TYPE -->|"Internal Overlap"| ANALYZE["Analyze Error Ratio"]
    
    ANALYZE -->|"Start Error Lower"| ADJUST_START
    ANALYZE -->|"End Error Lower"| ADJUST_END
    
    ADJUST_START & ADJUST_END --> VALIDATE["Ensure Minimum Duration"]
    VALIDATE --> FINAL["Updated Segment"]
```

This function analyzes how detected non-speech regions overlap with transcription segments and intelligently adjusts segment boundaries while respecting minimum duration constraints.

Sources: [stable_whisper/stabilization/__init__.py:300-380]()

## Visualization

The system includes a visualization utility (`visualize_suppression`) that generates waveform images with non-speech regions highlighted. This is useful for debugging and fine-tuning the VAD parameters.

Key parameters for visualization:
- `q_levels` and `k_size`: For non-VAD detection
- `vad_threshold`: For VAD-based detection
- `max_width` and `height`: For image dimensions

Sources: [stable_whisper/stabilization/__init__.py:382-446]()

## Helper Functions

### get_vad_silence_func

The `get_vad_silence_func` creates a standalone function for detecting non-speech regions using Silero VAD:

```python
silence_timings = get_vad_silence_func()(audio, speech_threshold=0.35)
```

This is useful when you only need the VAD functionality without the full `NonSpeechPredictor` system.

Sources: [stable_whisper/stabilization/__init__.py:273-297]()

## Integration with Transcription Pipeline

```mermaid
flowchart LR
    AUDIO[("Audio Input")] --> LOAD["Audio Loading"]
    LOAD --> TRANSCRIBE["Whisper Transcription"]
    TRANSCRIBE --> SEGMENTS["Raw Segments"]
    
    AUDIO --> VAD["NonSpeechPredictor"]
    VAD --> TIMINGS["Non-speech Timings"]
    
    SEGMENTS --> SUPPRESS["suppress_silence()"]
    TIMINGS --> SUPPRESS
    
    SUPPRESS --> REFINED["Refined Segments"]
    REFINED --> OUTPUT["Final Transcription"]
```

The VAD system integrates with the broader transcription pipeline by identifying non-speech regions that are then used to adjust segment boundaries through the `suppress_silence` function.

Sources: [stable_whisper/stabilization/__init__.py:300-380]()

## Advanced Usage

### Streaming Mode

The VAD system supports streaming mode for processing long audio files incrementally. This is configured through:
- Setting `stream=True` in the `NonSpeechPredictor` constructor
- Using the `get_on_prep_callback` method to process audio chunks as they're loaded

### Timing Management

For long audio files or complex processing, the system provides methods to manage and finalize timings:
- `_append_timings`: Adds new timings to the existing collection
- `finalize_timings`: Resolves overlaps and inconsistencies in the collected timings

Sources: [stable_whisper/stabilization/__init__.py:105-136](), [stable_whisper/stabilization/__init__.py:161-173]()

## Performance Considerations

- Silero VAD provides more accurate results but requires more computational resources
- The non-VAD method is faster but may be less accurate in complex audio environments
- Parameter tuning (especially `vad_threshold`, `q_levels`, and `k_size`) can significantly impact detection quality
- Using the cached model feature improves performance for repeated operations

---

# Page: Output Generation

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/text_output.py](stable_whisper/text_output.py)

</details>



## Purpose and Scope

This page documents the output generation system in stable-ts, which converts `WhisperResult` objects containing transcription data into various text-based formats. This includes subtitle formats (SRT, VTT, ASS), data formats (TSV, TXT, JSON), and the mechanisms for controlling word-level and segment-level timestamp display.

For information about the `WhisperResult` data structure itself, see [WhisperResult and Data Model](#2.1). For post-processing operations that modify results before output, see the regrouping and editing sections in the usage guide.

**Sources:** [README.md:576-869]()

---

## Overview

The output generation system provides a unified interface for exporting transcription results to multiple formats through methods on the `WhisperResult` class. All output functions are implemented in the `text_output.py` module and support flexible configuration of timestamp granularity (word-level, segment-level, or both simultaneously).

**Key capabilities:**
- Export to five text formats: SRT, VTT, ASS, TSV, TXT
- Full data preservation through JSON serialization
- Simultaneous word-level and segment-level timestamps (except TSV)
- Format-specific features (highlighting, karaoke effects, styling)
- RTL text support with optional word reversal
- Minimum duration filtering to merge short segments

**Sources:** [stable_whisper/text_output.py:1-10](), [README.md:576-586]()

---

## Output Format Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        WR["WhisperResult"]
        DICT["dict/list"]
    end
    
    subgraph "Processing Layer"
        GET_SEG["_get_segments<br/>Extract segments with min_dur"]
        PREPROCESS["_preprocess_args<br/>Validate word_level support"]
        RESULT_TO_ANY["result_to_any<br/>Common output pipeline"]
    end
    
    subgraph "Format-Specific Logic"
        TO_WORD_SEG["words2segments<br/>Merge words with tags"]
        TO_WORD_LEVEL["to_word_level<br/>Flatten to word list"]
        TO_VTT_WORD["to_vtt_word_level_segments<br/>VTT timestamp syntax"]
        TO_ASS_WORD["to_ass_word_level_segments<br/>Karaoke effects"]
    end
    
    subgraph "Block Generators"
        SRT_BLOCK["segment2srtblock<br/>Numbered blocks"]
        VTT_BLOCK["segment2vttblock<br/>WEBVTT format"]
        ASS_BLOCK["segment2assblock<br/>Dialogue lines"]
        TSV_BLOCK["segment2tsvblock<br/>Tab-separated"]
        TXT_BLOCK["Plain text blocks"]
    end
    
    subgraph "Output Layer"
        SRT["result_to_srt_vtt<br/>SRT/VTT files"]
        ASS["result_to_ass<br/>ASS files with styling"]
        TSV["result_to_tsv<br/>TSV files"]
        TXT["result_to_txt<br/>Plain text files"]
        JSON_OUT["save_as_json<br/>JSON serialization"]
    end
    
    subgraph "File System"
        FILES["Output Files<br/>.srt .vtt .ass .tsv .txt .json"]
    end
    
    WR --> GET_SEG
    DICT --> GET_SEG
    GET_SEG --> PREPROCESS
    PREPROCESS --> RESULT_TO_ANY
    
    RESULT_TO_ANY --> TO_WORD_SEG
    RESULT_TO_ANY --> TO_WORD_LEVEL
    RESULT_TO_ANY --> TO_VTT_WORD
    RESULT_TO_ANY --> TO_ASS_WORD
    
    TO_WORD_SEG --> SRT_BLOCK
    TO_WORD_LEVEL --> SRT_BLOCK
    TO_VTT_WORD --> VTT_BLOCK
    TO_ASS_WORD --> ASS_BLOCK
    
    SRT_BLOCK --> SRT
    VTT_BLOCK --> SRT
    ASS_BLOCK --> ASS
    TSV_BLOCK --> TSV
    TXT_BLOCK --> TXT
    
    SRT --> FILES
    ASS --> FILES
    TSV --> FILES
    TXT --> FILES
    JSON_OUT --> FILES
    WR --> JSON_OUT
```

**Diagram: Output Generation Pipeline**

The output generation system follows a layered architecture where input data flows through validation, format-specific processing, and block generation before being written to files.

**Sources:** [stable_whisper/text_output.py:189-256]()

---

## Common Output Infrastructure

### The `result_to_any` Function

The `result_to_any` function at [stable_whisper/text_output.py:201-256]() serves as the central orchestrator for all text-based output formats. It provides the common logic for:

1. **Segment extraction and validation** via `_get_segments()` and `_preprocess_args()`
2. **Word-level/segment-level timing logic** to determine which timestamp granularity to use
3. **Minimum duration filtering** through the `min_dur` parameter
4. **Tag insertion** for word highlighting when both timing levels are active
5. **Timestamp validation** to warn about out-of-order timestamps
6. **File writing** through `_save_as_file()`

**Key parameters:**
- `segment_level` (bool): Include segment boundaries
- `word_level` (bool): Include word boundaries  
- `min_dur` (float): Merge segments/words shorter than this duration
- `tag` (tuple): HTML/formatting tags for word highlighting
- `strip` (bool): Remove leading/trailing spaces
- `reverse_text` (bool/tuple): Reverse word order for RTL languages

**Sources:** [stable_whisper/text_output.py:201-256](), [stable_whisper/text_output.py:189-199]()

### Time Conversion Utilities

The module provides format-specific time conversion functions at [stable_whisper/text_output.py:34-59]():

| Function | Format | Example Output |
|----------|--------|----------------|
| `sec2srt(seconds)` | SRT | `00:01:23,456` |
| `sec2vtt(seconds)` | VTT | `00:01:23.456` |
| `sec2ass(seconds)` | ASS | `0:01:23.45` |
| `sec2milliseconds(seconds)` | TSV | `83456` |

**Sources:** [stable_whisper/text_output.py:34-59]()

### Segment Extraction

The `_get_segments()` function at [stable_whisper/text_output.py:18-25]() handles three input types:

```python
# 1. Dictionary (raw transcribe output)
result = {'segments': [...]}

# 2. List of segments
result = [{'start': 0.0, 'end': 1.0, 'text': '...'}, ...]

# 3. WhisperResult object
result = model.transcribe('audio.mp3')
result.to_srt_vtt('output.srt')  # Uses apply_min_dur() and segments_to_dicts()
```

For `WhisperResult` objects, the method calls `apply_min_dur()` to merge short segments and `segments_to_dicts()` to convert to dictionary format with optional word reversal for RTL languages.

**Sources:** [stable_whisper/text_output.py:18-25]()

---

## Subtitle Formats

### SRT and VTT Output

The `result_to_srt_vtt()` function at [stable_whisper/text_output.py:258-331]() generates SubRip (SRT) or WebVTT (VTT) format subtitles. The format is automatically detected from the file extension or explicitly specified via the `vtt` parameter.

**SRT format structure:**
```
1
00:00:07,760 --> 00:00:09,900
But when you arrived at that distant world,

2
00:00:10,000 --> 00:00:12,500
you discovered something unexpected.
```

**VTT format structure:**
```
WEBVTT

00:00:07.760 --> 00:00:09.900
But when you arrived at that distant world,

00:00:10.000 --> 00:00:12.500
you discovered something unexpected.
```

**Word-level highlighting in SRT:**
When both `segment_level=True` and `word_level=True`, words are highlighted as they are spoken using HTML tags (SRT) or underline tags (VTT):

```
00:00:07.760 --> 00:00:09.900
But<00:00:07.860> when<00:00:08.040> you<00:00:08.280> arrived<00:00:08.580>
```

The implementation at [stable_whisper/text_output.py:122-148]() inserts inline timestamps in VTT format, while SRT uses tags defined by the `tag` parameter (default: `('<font color="#00ff00">', '</font>')`).

**Sources:** [stable_whisper/text_output.py:258-331](), [stable_whisper/text_output.py:62-69](), [stable_whisper/text_output.py:122-148](), [README.md:587-839]()

### ASS (Advanced SubStation Alpha) Output

The `result_to_ass()` function at [stable_whisper/text_output.py:400-525]() generates ASS subtitle files with extensive styling capabilities and optional karaoke effects.

**ASS format components:**

```mermaid
graph LR
    subgraph "ASS File Structure"
        SCRIPT["[Script Info]<br/>Metadata"]
        STYLES["[V4+ Styles]<br/>Format + Style definitions"]
        EVENTS["[Events]<br/>Dialogue lines"]
    end
    
    subgraph "Style Properties"
        FONT["Fontname, Fontsize"]
        COLOR["PrimaryColour, OutlineColour"]
        LAYOUT["Alignment, Margins"]
        EFFECT["Bold, Italic, Shadow"]
    end
    
    subgraph "Dialogue Properties"
        TIMING["Start, End timestamps"]
        TEXT["Text with inline tags"]
        KARAOKE["\\k tags for timing"]
    end
    
    SCRIPT --> STYLES
    STYLES --> EVENTS
    
    FONT --> STYLES
    COLOR --> STYLES
    LAYOUT --> STYLES
    EFFECT --> STYLES
    
    TIMING --> EVENTS
    TEXT --> EVENTS
    KARAOKE --> TEXT
```

**Diagram: ASS File Structure**

**Key features:**

1. **Default styling** at [stable_whisper/text_output.py:472-477]() with customizable properties:
   - Font: `Fontname`, `Fontsize` (default: Arial, 48)
   - Colors: `PrimaryColour`, `OutlineColour`, `BackColour` (hexadecimal)
   - Layout: `Alignment`, `MarginL`, `MarginR`, `MarginV`
   - Effects: `Bold`, `Italic`, `Underline`, `Shadow`

2. **Word-level highlighting**: Uses ASS inline tags `{\1c<color>&}...\{\r}` for color changes

3. **Karaoke effects** at [stable_whisper/text_output.py:151-174](): When `karaoke=True`, generates progressive filling highlights using `\k` or `\kf` tags with centisecond durations:
   ```
   {\k50}Hello {\k30}world
   ```

4. **Individual word highlighting**: Set `tag=-1` to generate separate style tags for each word

**Example ASS dialogue line:**
```
Dialogue: 0,0:00:07.76,0:00:09.90,Default,,0,0,0,,But when you arrived
```

**Sources:** [stable_whisper/text_output.py:400-525](), [stable_whisper/text_output.py:151-174](), [stable_whisper/text_output.py:72-74](), [README.md:636-691]()

---

## Data Formats

### TSV (Tab-Separated Values)

The `result_to_tsv()` function at [stable_whisper/text_output.py:334-397]() generates tab-separated output with millisecond timestamps. Unlike other formats, TSV does not support simultaneous word-level and segment-level timing.

**Format constraint:** Either `segment_level` or `word_level` must be `True`, but not both (enforced at [stable_whisper/text_output.py:380-383]()).

**Output structure:**
```
0       1500    Hello world
1500    3000    How are you
```

Each line contains:
1. Start timestamp (milliseconds)
2. End timestamp (milliseconds)
3. Text content

The conversion is performed by `segment2tsvblock()` at [stable_whisper/text_output.py:77-80]() which uses `sec2milliseconds()` for timestamp conversion.

**Sources:** [stable_whisper/text_output.py:334-397](), [stable_whisper/text_output.py:77-80](), [README.md:693-733]()

### Plain Text Output

The `result_to_txt()` function at [stable_whisper/text_output.py:528-584]() generates plain text without any timestamps, simply concatenating segment text with newlines.

**Output example:**
```
But when you arrived at that distant world,
you discovered something unexpected.
It was a place of wonder and mystery.
```

This format is useful when timestamps are not needed, such as for:
- Creating transcripts for documentation
- Text analysis or processing
- Simple readability

The implementation at [stable_whisper/text_output.py:571-572]() joins segment text with newlines, with optional stripping of whitespace.

**Sources:** [stable_whisper/text_output.py:528-584](), [README.md:736-772]()

### JSON Serialization

The `save_as_json()` function at [stable_whisper/text_output.py:587-613]() and `load_result()` at [stable_whisper/text_output.py:616-621]() provide full data preservation for transcription results.

**Purpose:** JSON format preserves all data from transcription including:
- Word-level timestamps and probabilities
- Segment-level metadata (avg_logprob, no_speech_prob, compression_ratio)
- Token sequences and IDs
- Language and model information
- Regrouping history

**Workflow:**

```mermaid
graph LR
    subgraph "Save Workflow"
        WR1["WhisperResult"]
        TO_DICT["to_dict method"]
        JSON_DUMP["json.dumps"]
        FILE1["audio.json"]
        
        WR1 --> TO_DICT
        TO_DICT --> JSON_DUMP
        JSON_DUMP --> FILE1
    end
    
    subgraph "Load Workflow"
        FILE2["audio.json"]
        JSON_LOAD["json.load"]
        RESULT_DICT["dict"]
        WR2["WhisperResult constructor"]
        WR_OUT["WhisperResult"]
        
        FILE2 --> JSON_LOAD
        JSON_LOAD --> RESULT_DICT
        RESULT_DICT --> WR2
        WR_OUT --> WR2
    end
    
    subgraph "Use Case"
        REPROCESS["Reprocess with<br/>different options"]
    end
    
    FILE1 -.-> FILE2
    WR_OUT --> REPROCESS
```

**Diagram: JSON Serialization and Deserialization**

**Key use case:** Testing different post-processing parameters without re-running inference:

```python
# Initial transcription (expensive)
result = model.transcribe('audio.mp3')
result.save_as_json('audio.json')

# Later: Load and try different regrouping
result = stable_whisper.WhisperResult('audio.json')
result.regroup('sp=.* /。/?/？_sg=.5')  # Different algorithm
result.to_srt_vtt('output1.srt')

result.reset()  # Undo all operations
result.regroup('da')  # Try default algorithm
result.to_srt_vtt('output2.srt')
```

**Implementation details:**
- Uses `allow_nan=True` to handle NaN values in probabilities
- The `ensure_ascii` parameter (default `False`) controls Unicode character escaping
- Automatic `.json` extension appending if not present

**Sources:** [stable_whisper/text_output.py:587-621](), [README.md:841-869]()

---

## Word-Level and Segment-Level Timing

### Timing Granularity Options

All output formats (except TSV) support three timing configurations:

```mermaid
graph TB
    subgraph "Configuration Options"
        BOTH["segment_level=True<br/>word_level=True"]
        SEG_ONLY["segment_level=True<br/>word_level=False"]
        WORD_ONLY["segment_level=False<br/>word_level=True"]
    end
    
    subgraph "Processing Path"
        CHECK{"Both levels?"}
        TAG_INSERT["Insert tags<br/>words2segments"]
        WORD_FLAT["Flatten to words<br/>to_word_level"]
        NO_CHANGE["Use segments as-is"]
    end
    
    subgraph "Output Examples"
        BOTH_OUT["00:00:07.760 --> 00:00:09.900<br/>But&lt;00:00:07.860&gt; when&lt;00:00:08.040&gt; you"]
        SEG_OUT["00:00:07.760 --> 00:00:09.900<br/>But when you arrived"]
        WORD_OUT["00:00:07.760 --> 00:00:07.860<br/>But<br/><br/>00:00:07.860 --> 00:00:08.040<br/>when"]
    end
    
    BOTH --> CHECK
    SEG_ONLY --> CHECK
    WORD_ONLY --> CHECK
    
    CHECK -->|Yes| TAG_INSERT
    CHECK -->|Segment only| NO_CHANGE
    CHECK -->|Word only| WORD_FLAT
    
    TAG_INSERT --> BOTH_OUT
    NO_CHANGE --> SEG_OUT
    WORD_FLAT --> WORD_OUT
```

**Diagram: Timing Granularity Processing**

### Word-Level Segment Generation

When both timing levels are enabled, the `words2segments()` function at [stable_whisper/text_output.py:83-110]() transforms word timestamps into segments with inline tags:

**Process:**
1. **Gap filling**: Inserts empty words between consecutive words with non-contiguous timestamps
2. **Tag injection**: Wraps each word with the specified HTML/formatting tags
3. **Segment creation**: Creates one segment per word with appropriate timestamps

**Example transformation:**
```python
# Input: Words with timestamps
[
    {'word': 'But', 'start': 7.76, 'end': 7.86},
    {'word': ' when', 'start': 7.86, 'end': 8.04}
]

# Output: Segments with tags
[
    {'text': '<u>But</u>', 'start': 7.76, 'end': 7.86},
    {'text': '<u>when</u>', 'start': 7.86, 'end': 8.04}
]
```

The function at [stable_whisper/text_output.py:113-119]() chains these word-level segments across all segments in the result.

**Sources:** [stable_whisper/text_output.py:83-119](), [README.md:800-839]()

### Format-Specific Word-Level Handling

Different formats have specialized word-level processing:

**VTT format** ([stable_whisper/text_output.py:122-148]()):
- Uses inline timestamps: `<00:00:07.860>` between words
- Handles gaps by inserting two timestamps: `<end> <start>`
- Maintains space handling to avoid double spaces

**ASS format** ([stable_whisper/text_output.py:151-174]()):
- Uses `\k` tags with centisecond durations for karaoke effects
- Format: `{\k<duration>}word` where duration is in 1/100th seconds
- Optional `\kf` tag for progressive filling effect

**Sources:** [stable_whisper/text_output.py:122-174]()

---

## Special Features

### Minimum Duration Filtering

The `min_dur` parameter (default: 0.02 seconds) prevents extremely short segments or words from appearing in output by merging them with adjacent elements. This is applied via `apply_min_dur()` on `WhisperResult` objects before conversion to dictionaries.

**Purpose:** 
- Removes artifacts from timestamp jitter
- Improves subtitle readability
- Reduces flicker in video players

**Sources:** [stable_whisper/text_output.py:18-25](), [README.md:280]()

### RTL (Right-to-Left) Text Support

The `reverse_text` parameter provides support for RTL languages (Arabic, Hebrew, etc.) by reversing word order within segments:

**Usage:**
```python
# Use default punctuation handling
result.to_srt_vtt('output.srt', reverse_text=True)

# Custom punctuation lists
result.to_srt_vtt('output.srt', 
                  reverse_text=('prepend_puncts', 'append_puncts'))
```

**Limitation:** This reverses word order but does not fix tag display issues in some video players. VLC player handles RTL tags correctly.

**Sources:** [README.md:611-623](), [stable_whisper/text_output.py:18-25]()

### Timestamp Validation

Before generating output, the system validates timestamp ordering at [stable_whisper/text_output.py:244-245]() using `valid_ts()` from the stabilization module. If out-of-order timestamps are detected, a warning is issued:

```
Result contains out of order timestamp(s). Output file may not playback properly.
```

This can occur when manual editing operations produce invalid timestamp sequences.

**Sources:** [stable_whisper/text_output.py:244-245]()

### Text Finalization

The `finalize_text()` function at [stable_whisper/text_output.py:28-31]() applies final text processing:

1. **Stripping** (if `strip=True`): Removes leading/trailing whitespace
2. **Newline normalization**: Replaces `'\n '` with `'\n'` to clean up line breaks

This ensures consistent formatting across all output formats.

**Sources:** [stable_whisper/text_output.py:28-31]()

---

## Usage Examples

### Basic Output Generation

```python
import stable_whisper

model = stable_whisper.load_model('base')
result = model.transcribe('audio.mp3')

# Generate different formats
result.to_srt_vtt('output.srt')      # SRT with word highlighting
result.to_srt_vtt('output.vtt')      # VTT with word highlighting
result.to_ass('output.ass')           # ASS with styling
result.to_tsv('output.tsv')           # TSV with segment timestamps
result.to_txt('output.txt')           # Plain text
result.save_as_json('output.json')    # Full data preservation
```

### Timing Level Control

```python
# Segment-level only
result.to_srt_vtt('seg_only.srt', word_level=False)

# Word-level only (one subtitle per word)
result.to_srt_vtt('word_only.srt', segment_level=False)

# Both levels with custom highlighting
result.to_srt_vtt('custom.srt', 
                  tag=('<b>', '</b>'))
```

### ASS with Karaoke Effects

```python
# Standard karaoke with progressive filling
result.to_ass('karaoke.ass', 
              karaoke=True,
              font='Arial',
              font_size=48,
              highlight_color='00ff00')

# Custom styling
result.to_ass('styled.ass',
              Fontname='Comic Sans MS',
              Bold='1',
              PrimaryColour='&Hffffff',
              OutlineColour='&H000000')
```

### JSON Workflow for Reprocessing

```python
# Initial transcription
result = model.transcribe('audio.mp3')
result.save_as_json('audio.json')

# Later: Load and modify
result = stable_whisper.WhisperResult('audio.json')

# Try different minimum durations
result.to_srt_vtt('short_dur.srt', min_dur=0.1)
result.to_srt_vtt('long_dur.srt', min_dur=0.5)

# Try different regrouping algorithms
result.regroup('sp=.* /。/?/？_sg=.5')
result.to_srt_vtt('regroup1.srt')

result.reset()
result.regroup('da')
result.to_srt_vtt('regroup2.srt')
```

**Sources:** [README.md:87-869]()

---

# Page: Subtitle Formats

# Subtitle Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/text_output.py](stable_whisper/text_output.py)

</details>



This page documents the subtitle formats supported by the stable-ts library, explaining their capabilities and how they are implemented in the codebase. These formats are used to export transcription results with accurate timestamps for video or audio playback. For information about other data output formats (such as TSV, JSON, or plain text), see [Data Formats](#5.2).

## Supported Subtitle Formats

The stable-ts library supports three primary subtitle formats:

1. **SRT (SubRip Text)** - A widely used subtitle format compatible with most video players
2. **VTT (Web Video Text Tracks)** - HTML5-compatible subtitle format for web videos
3. **ASS (Advanced SubStation Alpha)** - Feature-rich subtitle format with advanced styling options

These formats are implemented in the `text_output.py` file, which contains the functions for converting transcription results to various subtitle formats.

Sources: [stable_whisper/text_output.py:8-9]()

## Format Conversion Flow

The following diagram illustrates how transcription results flow through the stable-ts system to generate different subtitle formats:

```mermaid
flowchart TD
    A["WhisperResult"] --> B["_get_segments()"]
    B --> C{"Word-level timestamps<br>available?"}
    
    C -->|"Yes"| D["Process word timestamps"]
    C -->|"No"| E["Warning: Missing word timestamps"]
    
    D --> F{"Format selection"}
    E --> F
    
    F -->|"SRT"| G["result_to_srt_vtt(vtt=False)"]
    F -->|"VTT"| H["result_to_srt_vtt(vtt=True)"]
    F -->|"ASS"| I["result_to_ass()"]
    
    G --> J["sec2srt() for timestamps"]
    H --> K["sec2vtt() for timestamps"]
    I --> L["sec2ass() for timestamps"]
    
    J --> M["segment2srtblock()"]
    K --> N["segment2vttblock()"]
    L --> O["segment2assblock()"]
    
    M & N & O --> P["result_to_any()"]
    P --> Q["Subtitle file or string"]
```

Sources: [stable_whisper/text_output.py:189-198](), [stable_whisper/text_output.py:201-255]()

## Format Features Comparison

Below is a comparison of features available in each subtitle format:

| Feature | SRT | VTT | ASS |
|---------|-----|-----|-----|
| Segment-level timestamps | ✓ | ✓ | ✓ |
| Word-level timestamps | ✓ | ✓ | ✓ |
| Word highlighting | ✓ (font color) | ✓ (underline) | ✓ (custom) |
| Karaoke effect | ✗ | ✗ | ✓ |
| Custom fonts | ✗ | ✗ | ✓ |
| Font size control | ✗ | ✗ | ✓ |
| Color customization | Limited | Limited | Full |
| RTL text support | ✓ | ✓ | ✓ |

Sources: [stable_whisper/text_output.py:258-331](), [stable_whisper/text_output.py:400-525]()

## Subtitle Format Implementations

### Time Format Conversion

Each subtitle format uses a specific time representation. The library provides functions to convert seconds to the appropriate format:

```mermaid
classDiagram
    class "Timestamp Converters" {
        +sec2srt(seconds) : str
        +sec2vtt(seconds) : str
        +sec2ass(seconds) : str
        +sec2hhmmss(seconds) : tuple
        +sec2milliseconds(seconds) : int
        +sec2centiseconds(seconds) : int
    }
    
    note for "Timestamp Converters" "SRT: 00:00:00,000\nVTT: 00:00:00.000\nASS: 0:00:00.00"
```

For example:
- `sec2srt(61.5)` returns "00:01:01,500" 
- `sec2vtt(61.5)` returns "00:01:01.500"
- `sec2ass(61.5)` returns "0:01:01.50"

Sources: [stable_whisper/text_output.py:34-59]()

### Segment Formatting

Each subtitle format has a specific function to format segment data:

```mermaid
classDiagram
    class "Segment" {
        +id: int
        +start: float
        +end: float
        +text: str
        +words: List[dict]
    }
    
    class "Segment Formatters" {
        +segment2srtblock(segment, idx, strip) : str
        +segment2vttblock(segment, strip) : str
        +segment2assblock(segment, idx, strip) : str
    }
    
    "Segment" --> "Segment Formatters" : input for
```

Sources: [stable_whisper/text_output.py:62-74]()

### Word-Level Timestamp Processing

The library provides specialized processing for word-level timestamps in different formats:

```mermaid
flowchart TD
    A["Segments with word timestamps"] --> B["to_word_level_segments()"]
    A --> C["to_vtt_word_level_segments()"]
    A --> D["to_ass_word_level_segments()"]
    
    B --> E["Generic word highlighting<br>with tags"]
    C --> F["VTT-specific word<br>timestamp formatting"]
    D --> G["ASS-specific word<br>timestamp formatting"]
    
    G --> H{"karaoke=True?"}
    H -->|"Yes"| I["Progressive highlighting"]
    H -->|"No"| J["Standard word highlighting"]
```

Sources: [stable_whisper/text_output.py:113-174]()

## SRT and VTT Format

SRT and VTT formats are handled by the same function `result_to_srt_vtt()` with slight differences in output formatting:

### SRT Example
```
1
00:00:01,000 --> 00:00:05,000
This is a sample subtitle with <font color="#00ff00">highlighted</font> words.
```

### VTT Example
```
WEBVTT

00:00:01.000 --> 00:00:05.000
This is a sample subtitle with <u>highlighted</u> words.
```

The function supports:
- Segment-level timestamps
- Word-level timestamps with customizable tags
- Reverse text order for RTL languages
- Optional space stripping

Sources: [stable_whisper/text_output.py:258-331]()

## ASS Format

The ASS format is the most feature-rich subtitle format supported by stable-ts. It provides advanced customization options and features:

```mermaid
flowchart TD
    A["result_to_ass()"] --> B["Configure styling<br>parameters"]
    B --> C["Process word-level<br>timestamps"]
    C --> D{"karaoke mode?"}
    
    D -->|"Yes"| E["Progressive filling<br>effect"]
    D -->|"No"| F["Standard word<br>highlighting"]
    
    E & F --> G["Generate ASS header<br>with style definition"]
    G --> H["Format segments<br>with segment2assblock()"]
    H --> I["Complete ASS file"]
```

Key features of ASS support:
- Customizable fonts and font sizes
- Color customization for highlights
- Karaoke-style progressive highlighting
- Advanced styling through format style parameters
- Support for both segment-level and word-level timestamps

Sources: [stable_whisper/text_output.py:400-525]()

## Using Subtitle Formats

The subtitle format functions are accessible through both the Python API and as methods on the `WhisperResult` class:

### Through Python API
```python
# Using dedicated functions
result_to_srt_vtt(result, "output.srt")  # For SRT
result_to_srt_vtt(result, "output.vtt", vtt=True)  # For VTT
result_to_ass(result, "output.ass")  # For ASS
```

### Through WhisperResult methods
```python
# From WhisperResult object
result.to_srt_vtt("output.srt")  # For SRT
result.to_srt_vtt("output.vtt", vtt=True)  # For VTT
result.to_ass("output.ass")  # For ASS
```

Sources: [stable_whisper/text_output.py:267-301](), [stable_whisper/text_output.py:414-465]()

## Customization Options

### Common Parameters

All subtitle format functions support these common parameters:

| Parameter | Description |
|-----------|-------------|
| `segment_level` | Whether to include segment-level timestamps (default: `True`) |
| `word_level` | Whether to include word-level timestamps (default: `True`) |
| `min_dur` | Minimum duration for segments/words (default: `0.02`) |
| `strip` | Whether to strip whitespace from text (default: `True`) |
| `reverse_text` | Whether to reverse text for RTL languages (default: `False`) |

### ASS-Specific Parameters

ASS format supports additional parameters:

| Parameter | Description |
|-----------|-------------|
| `font` | Font family to use |
| `font_size` | Font size (default: `24`) |
| `highlight_color` | Color for word highlighting |
| `karaoke` | Whether to use progressive highlighting effect (default: `False`) |
| Style parameters | Various styling options like Bold, Italic, Outline, etc. |

Sources: [stable_whisper/text_output.py:267-301](), [stable_whisper/text_output.py:414-465]()

## Implementation Details

The subtitle generation process follows these general steps:

1. Extract segments from the transcription result
2. Verify if word-level timestamps are available
3. Process segments according to selected format
4. Convert timestamps to the appropriate format representation
5. Format each segment into the correct subtitle block
6. Combine all blocks into a complete subtitle file

All subtitle format functions ultimately call the generic `result_to_any()` function, which handles common processing steps and applies format-specific formatting.

Sources: [stable_whisper/text_output.py:201-255]()

---

# Page: Data Formats

# Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/result.py](stable_whisper/result.py)
- [stable_whisper/text_output.py](stable_whisper/text_output.py)

</details>



This page documents the data formats supported by stable-ts for exporting transcription results. While [Subtitle Formats](#5.1) focuses on video subtitle-specific formats (SRT, VTT, ASS), this page covers the additional data formats (TSV, JSON, TXT) that are useful for further processing or analysis of transcribed content.

## Format Overview

stable-ts provides multiple ways to export transcription results, each suited for different use cases:

- **JSON**: The native format containing all transcription data including timestamps and word-level information
- **TSV**: Tab-separated values format for easy import into spreadsheets or data analysis tools
- **TXT**: Plain text format containing only the transcribed text without any timing information

```mermaid
flowchart LR
    subgraph "WhisperResult"
        result["WhisperResult Data Structure"]
    end
    
    subgraph "Output Formats"
        json["JSON Format"]
        tsv["TSV Format"]
        txt["TXT Format"]
    end
    
    result -->|"save_as_json()"| json
    result -->|"to_tsv()"| tsv
    result -->|"to_txt()"| txt
    
    subgraph "Usage"
        data_analysis["Data Analysis"]
        automated_processing["Automated Processing"]
        reading["Human Reading"]
    end
    
    json --> automated_processing
    json --> data_analysis
    tsv --> data_analysis
    txt --> reading
```

Sources: [stable_whisper/text_output.py:8-9]()

## Common Parameters

All data format export functions share some common parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `result` | dict/list/WhisperResult | - | Transcription result to convert |
| `filepath` | str | None | Path to save file (returns string if None) |
| `min_dur` | float | 0.02 | Minimum duration for segments before merging |
| `strip` | bool | True | Whether to remove extra spaces in text |
| `reverse_text` | bool/tuple | False | Whether to reverse text order (for RTL languages) |

Sources: [stable_whisper/text_output.py:189-198]()

## JSON Format

JSON is the native format for stable-ts and contains the complete transcription data, including all metadata, segments, words, and timestamps.

### Structure

```mermaid
classDiagram
    class "JSON Result" {
        language: str
        segments: List[Segment]
        text: str
    }
    
    class "Segment" {
        id: int
        start: float
        end: float
        text: str
        words: List[Word]
    }
    
    class "Word" {
        word: str
        start: float
        end: float
        probability: float
    }
    
    "JSON Result" "1" --> "many" "Segment": contains
    "Segment" "1" --> "many" "Word": contains
```

### Usage

The JSON format can be saved using the `save_as_json()` function:

```python
# Using directly
save_as_json(result, 'transcript.json', ensure_ascii=False)

# Or from WhisperResult object
result.save_as_json('transcript.json')
```

The JSON format is also the only format that can be reloaded back into stable-ts using the `load_result()` function.

Sources: [stable_whisper/text_output.py:587-621]()

## TSV Format

TSV (Tab-Separated Values) provides a simple tabular format with timestamps that can be easily imported into spreadsheets or processed by data analysis tools.

### Structure

Each line in the TSV format contains:
- Start time (in milliseconds)
- End time (in milliseconds)
- Transcribed text

```
1000    3500    This is the first segment
3600    5200    This is the second segment
```

### Key Features

The TSV export provides these unique capabilities:

- Can export at either segment-level or word-level granularity (but not both, unlike subtitle formats)
- Timestamps are represented in milliseconds for precision
- Simple format for parsing in data analysis pipelines

### Usage

```python
# Export at segment level (default)
result_to_tsv(result, 'transcript.tsv', segment_level=True, word_level=False)

# Export at word level
result_to_tsv(result, 'transcript.tsv', segment_level=False, word_level=True)
```

Sources: [stable_whisper/text_output.py:334-397]()

## TXT Format

The plain text format contains only the transcribed text without any timestamps or formatting. This is useful for human reading or when only the text content is needed.

### Structure

The text output is simply the transcribed text of each segment, separated by newlines:

```
This is the first segment.
This is the second segment.
And so on.
```

### Usage

```python
# Export as plain text
result_to_txt(result, 'transcript.txt')
```

Sources: [stable_whisper/text_output.py:528-584]()

## Data Conversion Flow

The following diagram shows how transcription data flows through the system and is converted into different formats:

```mermaid
flowchart TD
    subgraph "Input"
        audio["Audio File"]
    end
    
    subgraph "Processing"
        model["Transcription Model"]
        result["WhisperResult"]
    end
    
    subgraph "Data Export Functions"
        to_json["save_as_json()"]
        to_tsv["result_to_tsv()"]
        to_txt["result_to_txt()"]
        to_any["result_to_any()"]
    end
    
    subgraph "Output Formats"
        json["JSON File"]
        tsv["TSV File"]
        txt["TXT File"]
    end
    
    audio --> model
    model --> result
    
    result --> to_json
    result --> to_tsv
    result --> to_txt
    
    to_json --> json
    to_tsv --> to_any
    to_txt --> to_any
    
    to_any --> tsv
    to_any --> txt
    
    subgraph "Format Conversion"
        get_segments["_get_segments()"]
        preprocess_args["_preprocess_args()"]
    end
    
    result --> get_segments
    get_segments --> preprocess_args
    preprocess_args --> to_any
```

Sources: [stable_whisper/text_output.py:201-255]()

## Implementation Details

All format conversions in stable-ts use a common internal function `result_to_any()` that handles the core conversion logic. This enables consistent behavior across different export formats.

```mermaid
classDiagram
    class "result_to_any()" {
        +convert transcription result to any format
        +handle segment/word level options
        +process common parameters
    }
    
    class "Format-specific functions" {
        +result_to_srt_vtt()
        +result_to_ass()
        +result_to_tsv()
        +result_to_txt()
        +save_as_json()
    }
    
    class "Helper functions" {
        +sec2milliseconds()
        +segment2tsvblock()
        +to_word_level()
        +_preprocess_args()
    }
    
    "Format-specific functions" --> "result_to_any()": call
    "result_to_any()" --> "Helper functions": use
```

The export process follows these general steps:

1. Preprocess the transcription result to extract segments
2. Apply minimum duration constraints to merge very short segments
3. Convert to word-level or segment-level format as requested
4. Format the data according to the specific output format requirements
5. Save to file or return as string

Sources: [stable_whisper/text_output.py:18-26](), [stable_whisper/text_output.py:201-255]()

## Comparison of Data Formats

| Format | Contains Timestamps | Granularity Options | Typical Use Cases | Reloadable into stable-ts |
|--------|---------------------|---------------------|-------------------|---------------------------|
| JSON | Yes (full) | All data | Complete data storage, Processing | Yes |
| TSV | Yes | Segment or Word (not both) | Data analysis, Spreadsheet import | No |
| TXT | No | Segment only | Human reading, Text processing | No |
| SRT/VTT* | Yes | Segment and/or Word | Video subtitles | No |
| ASS* | Yes | Segment and/or Word | Advanced video subtitles | No |

*See [Subtitle Formats](#5.1) for more details on SRT, VTT, and ASS

Sources: [stable_whisper/text_output.py:8-9]()

## Loading Saved Results

JSON is the only format that can be reloaded back into stable-ts:

```python
# Save result
save_as_json(result, 'transcript.json')

# Later, reload it
loaded_result = load_result('transcript.json')
```

The JSON format preserves all the necessary information to reconstruct the complete transcription result, including segment and word-level timestamps.

Sources: [stable_whisper/text_output.py:616-621]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This guide provides an overview of how to use stable-ts for audio transcription with reliable word-level timestamps. Stable-ts can be used through both a Python API and a command-line interface (CLI).

For detailed information, see:
- [Python API](#7.1) - Detailed Python API documentation with examples
- [Command Line Interface](#7.2) - CLI command reference and options
- [Common Use Cases](#7.3) - Practical examples for common scenarios

## Overview

Stable-ts enhances Whisper's automatic speech recognition (ASR) capabilities by providing more reliable word-level timestamps and extensive post-processing features. The library supports multiple Whisper backends and offers a unified interface for transcription, alignment, and refinement operations.

### Core Workflow

The typical stable-ts workflow follows this pattern:

```mermaid
flowchart TB
    IN["Audio Input<br/>(file, URL, array)"] --> LOAD["Model Loading<br/>load_model()<br/>load_faster_whisper()<br/>load_hf_whisper()<br/>load_mlx_whisper()"]
    
    LOAD --> OP{"Operation Type"}
    
    OP -->|"New Transcription"| TRANS["model.transcribe()<br/>Returns WhisperResult"]
    OP -->|"Align Text"| ALIGN["model.align()<br/>model.align_words()<br/>Returns WhisperResult"]
    OP -->|"Refine Existing"| REFINE["model.refine()<br/>Modifies WhisperResult"]
    
    TRANS --> RESULT["WhisperResult<br/>segments + words + metadata"]
    ALIGN --> RESULT
    REFINE --> RESULT
    
    RESULT --> POST["Post-processing<br/>(optional)"]
    POST --> REGROUP["result.split_by_gap()<br/>result.merge_by_gap()<br/>result.split_by_punctuation()"]
    POST --> EDIT["result.remove_word()<br/>result.remove_repetition()<br/>result.adjust_gaps()"]
    
    RESULT --> OUT["Output Generation"]
    OUT --> FORMATS["result.to_srt_vtt()<br/>result.to_ass()<br/>result.to_tsv()<br/>result.save_as_json()"]
```

Sources: [README.md:83-99](), [README.md:576-798]()

## Entry Points

Stable-ts provides two main ways to interact with the system:

### Python API

The Python API offers programmatic access with full control over all parameters:

```python
import stable_whisper

# Load a model
model = stable_whisper.load_model('base')

# Transcribe audio
result = model.transcribe('audio.mp3')

# Save output
result.to_srt_vtt('audio.srt')
```

See [Python API](#7.1) for comprehensive documentation.

Sources: [README.md:85-99]()

### Command Line Interface

The CLI provides quick access for common operations:

```bash
stable-ts audio.mp3 -o audio.srt
```

The CLI entry point is defined in [setup.py:47-48]() as `stable-ts=stable_whisper.whisper_word_level:cli`.

See [Command Line Interface](#7.2) for complete CLI reference.

Sources: [README.md:94-99](), [setup.py:46-49]()

## Model Backends

Stable-ts supports four Whisper model backends through separate loading functions. Each backend has different performance characteristics and installation requirements:

**Backend Loading Functions and Code Entities**

```mermaid
graph TB
    USER["User Code"] --> API["stable_whisper module"]
    
    API --> LM["load_model()<br/>→ whisper.model.Whisper"]
    API --> LFW["load_faster_whisper()<br/>→ faster_whisper.WhisperModel"]
    API --> LHF["load_hf_whisper()<br/>→ transformers.Pipeline<br/>wrapped in WhisperHF"]
    API --> LMLX["load_mlx_whisper()<br/>→ mlx_whisper<br/>wrapped in WhisperMLX"]
    
    LM --> METHODS["Unified Methods"]
    LFW --> METHODS
    LHF --> METHODS
    LMLX --> METHODS
    
    METHODS --> MT["transcribe()"]
    METHODS --> MA["align()"]
    METHODS --> MAW["align_words()"]
    METHODS --> MR["refine()"]
    METHODS --> ML["locate()"]
```

| Loading Function | Backend | Installation | Performance Notes |
|------------------|---------|--------------|-------------------|
| `load_model()` | OpenAI Whisper | Default | Standard performance |
| `load_faster_whisper()` | CTranslate2 | `pip install stable-ts[fw]` | Faster inference, lower memory |
| `load_hf_whisper()` | Transformers | `pip install stable-ts[hf]` | Up to 9x faster |
| `load_mlx_whisper()` | MLX | `pip install stable-ts[mlx]` | Optimized for Apple Silicon |

All backends return model instances with the same core methods: `transcribe()`, `align()`, `align_words()`, and `refine()`. The models are enhanced by `modify_model()` or wrapped in compatibility classes (`WhisperHF`, `WhisperMLX`).

Sources: [README.md:103-136](), [README.md:380-428](), [README.md:522-546](), [README.md:550-573]()

## Core Operations

Stable-ts provides three primary operations, each implemented as methods on model instances:

**Operation Methods and Data Flow**

```mermaid
graph LR
    AUDIO["Audio Input<br/>(AudioLoader)"] --> OPS["Core Operations"]
    TEXT["Text Input<br/>(str or tokens)"] --> OPS
    RESULT_IN["WhisperResult<br/>(existing)"] --> OPS
    
    subgraph OPS["Core Operations"]
        TRANS["transcribe(audio, ...)<br/>Full ASR pipeline"]
        ALIGN["align(audio, text, ...)<br/>Text-to-audio alignment"]
        AWORDS["align_words(audio, result, ...)<br/>Confined alignment"]
        REFINE["refine(audio, result, ...)<br/>Timestamp refinement"]
    end
    
    TRANS --> WR["WhisperResult"]
    ALIGN --> WR
    AWORDS --> WR
    REFINE --> WR
    
    WR --> SEG["Segment objects"]
    SEG --> WORDS["WordTiming objects"]
```

### transcribe()

Performs full automatic speech recognition to generate transcripts with word-level timestamps. This method processes audio through the complete pipeline including preprocessing, inference, word timing extraction, silence suppression, and regrouping.

Key options: `word_timestamps`, `suppress_silence`, `vad`, `regroup`, `denoiser`, `temperature`, `language`

Sources: [README.md:140-297]()

### align()

Aligns existing text with audio to generate accurate word-level timestamps. This is faster than transcription and useful when you have a correct transcript but need timing information.

Key options: `language`, `token_step`, `max_word_dur`, `word_dur_factor`, `fast_mode`, `original_split`

Sources: [README.md:860-1039]()

### align_words()

A faster variant of `align()` that confines word timestamps within pre-defined segment boundaries. Requires input with start/end timestamps for each segment.

Key options: `language`, `tokenizer`, `regroup`, `suppress_silence`

Sources: [README.md:1041-1146]()

### refine()

Iteratively improves existing timestamps by muting audio sections and monitoring token probabilities. Finds the most precise timestamps where words still maintain acceptable probability.

Key options: `steps`, `rel_prob_decrease`, `abs_prob_decrease`, `word_level`, `precision`

Sources: [README.md:1198-1273]()

See [Common Use Cases](#7.3) for practical examples of each operation.

## Result Processing

All operations return a `WhisperResult` object, which provides extensive methods for processing and exporting transcription data.

**WhisperResult Structure and Methods**

```mermaid
graph TB
    WR["WhisperResult<br/>(list-like container)"]
    
    WR --> SEG["Segment objects<br/>(indexed access)"]
    SEG --> WT["WordTiming objects<br/>(indexed access)"]
    
    WR --> PROPS["Properties:<br/>language, regroup_history,<br/>nonspeech_sections"]
    
    WR --> REGROUP["Regrouping Methods"]
    REGROUP --> RG1["split_by_gap()<br/>split_by_punctuation()<br/>split_by_length()"]
    REGROUP --> RG2["merge_by_gap()<br/>merge_by_punctuation()"]
    REGROUP --> RG3["clamp_max()<br/>lock()<br/>pad()"]
    
    WR --> EDIT["Editing Methods"]
    EDIT --> ED1["remove_word()<br/>remove_segment()"]
    EDIT --> ED2["remove_repetition()<br/>remove_words_by_str()"]
    EDIT --> ED3["fill_in_gaps()"]
    
    WR --> ADJ["Adjustment Methods"]
    ADJ --> AD1["adjust_by_result()<br/>adjust_gaps()"]
    
    WR --> SEARCH["Search Methods"]
    SEARCH --> SR1["find()<br/>(regex pattern)"]
    
    WR --> OUTPUT["Output Methods"]
    OUTPUT --> OP1["to_srt_vtt()<br/>to_ass()<br/>to_tsv()"]
    OUTPUT --> OP2["to_txt()<br/>save_as_json()"]
```

### Output Formats

`WhisperResult` supports multiple output formats through dedicated methods:

| Method | Format | Key Options | Use Case |
|--------|--------|-------------|----------|
| `to_srt_vtt()` | SRT/VTT | `segment_level`, `word_level`, `tag` | Standard subtitles with word highlighting |
| `to_ass()` | ASS | `font`, `font_size`, `highlight_color`, `karaoke` | Advanced subtitles with styling |
| `to_tsv()` | TSV | `segment_level`, `word_level` | Data analysis and processing |
| `to_txt()` | TXT | `min_dur`, `strip` | Plain text without timestamps |
| `save_as_json()` | JSON | `ensure_ascii` | Full data preservation for reprocessing |

The JSON format preserves all transcription data including word probabilities, token information, and metadata. It can be reloaded to avoid re-transcription:

```python
result.save_as_json('audio.json')
# Later...
result = stable_whisper.WhisperResult('audio.json')
```

Sources: [README.md:576-798](), [README.md:841-869]()

### Post-Processing Operations

`WhisperResult` is mutable and supports in-place modifications through chaining methods:

- **Regrouping**: Reorganize word/segment boundaries (`split_by_gap()`, `merge_by_gap()`, `split_by_punctuation()`, etc.)
- **Editing**: Remove or modify content (`remove_word()`, `remove_repetition()`, `fill_in_gaps()`)
- **Adjustment**: Refine timestamps (`adjust_by_result()`, `adjust_gaps()`, `clamp_max()`)

All regrouping and editing operations are recorded in `result.regroup_history` for reproducibility.

Sources: [README.md:1277-1760]()

## Text-to-Audio Alignment

When you already have a transcript but need accurate timestamps:

```mermaid
flowchart LR
    A["Audio Input"] --> AA["align()"]
    T["Text Input<br>(string, tokens, or result)"] --> AA
    AA --> B["WhisperResult with<br>Word-level Timestamps"]
    
    subgraph "Alignment Methods"
        M1["align()<br>Align full text"]
        M2["align_words()<br>Align within segments"]
    end
    
    AA --- M1 & M2
    
    B --> C["Post-processing<br>(Same as transcribe)"]
    C --> D["Output Formats<br>(Same as transcribe)"]
```

### Basic Alignment

Align plain text with audio:

```python
text = 'Machines thinking, breeding. You were to bear us a new, promised land.'
result = model.align('audio.mp3', text, language='en')
result.to_srt_vtt('aligned.srt')
```

Sources: [README.md:860-890]()

### Word-Level Alignment

For faster alignment when you have existing segment timestamps:

```python
segments = [
    dict(start=0.0, end=0.5, text='hello world 1'), 
    dict(start=0.5, end=1.0, text='hello world 2')
]
result = model.align_words('audio.mp3', segments, 'English')
```

Sources: [README.md:892-902]()

### Alignment Parameters

Alignment functions support many of the same parameters as transcription:

```python
# More accurate alignment with VAD
result = model.align('audio.mp3', text, language='en', vad=True)

# Preserve original segment groupings
result = model.align('audio.mp3', text, language='en', original_split=True)

# Use fast mode for better alignment with accurate text
result = model.align('audio.mp3', text, language='en', fast_mode=True)
```

Sources: [README.md:891-1026]()

## Timestamp Refinement

To improve the precision of existing timestamps:

```python
result = model.transcribe('audio.mp3')
# Refines timestamps in-place
model.refine('audio.mp3', result)
result.to_srt_vtt('refined.srt')
```

The `refine()` method iteratively mutes portions of the audio and monitors token probabilities to find more precise timestamps:

```python
# Refine only start timestamps
model.refine('audio.mp3', result, steps='s')

# Refine only end timestamps
model.refine('audio.mp3', result, steps='e')

# Control how much timestamps can change
model.refine('audio.mp3', result, rel_dur_change=0.3)
```

Sources: [README.md:1160-1259]()

## Word Regrouping

stable-ts offers powerful methods for regrouping words into natural segments:

```mermaid
flowchart TD
    A["WhisperResult"] --> B["regroup()"]
    
    subgraph "Regrouping Methods"
        R1["split_by_gap()<br>Split by speech gaps"]
        R2["split_by_punctuation()<br>Split by punctuation"]
        R3["split_by_length()<br>Split by character count"]
        R4["merge_by_gap()<br>Merge close segments"]
        R5["custom_operation()<br>Custom logic"]
    end
    
    B --- R1 & R2 & R3 & R4 & R5
    
    B --> C["Adjusted Segments"]
    
    C --> D["Output Formats"]
```

### Default vs. Custom Regrouping

```python
# Default regrouping (recommended for most cases)
result = model.transcribe('audio.mp3', regroup=True)

# Custom regrouping with method chaining
result = model.transcribe('audio.mp3', regroup=False)
(
    result
    .ignore_special_periods()
    .clamp_max()
    .split_by_punctuation([('.', ' '), '。', '?', '？'])
    .split_by_gap(.5)
    .split_by_punctuation([(',', ' '), '，'], min_chars=50)
    .split_by_length(70)
    .clamp_max()
)

# Equivalent string-based regrouping
result = model.transcribe('audio.mp3', 
    regroup='isp_cm_sp=.* /。/?/？_sg=.5_sp=,* /，++++50_sl=70_cm')
```

Sources: [README.md:1262-1296]()

### Regrouping Methods

Table of common regrouping methods:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `split_by_gap()` | Split at speech gaps | `max_gap`, `lock`, `newline` |
| `split_by_punctuation()` | Split at punctuations | `punctuation`, `lock`, `min_chars` |
| `split_by_length()` | Split by character count | `max_chars`, `max_words`, `even_split` |
| `merge_by_gap()` | Merge segments with small gaps | `min_gap`, `max_words`, `max_chars` |
| `custom_operation()` | Custom regrouping logic | `key`, `operator`, `value`, `method` |
| `clamp_max()` | Limit word durations | `medium_factor`, `max_dur` |

Sources: [README.md:1300-1604]()

### Custom Operations

Use `custom_operation()` for complex regrouping logic:

```python
# Split on the right of words that end with "." or "," or "?":
result.custom_operation('word', 'end', 'any=.,\,,?', 'splitright', word_level=True)

# Merge with next segment if the current segment is less than 15 chars:
result.custom_operation('len=text', '<', 15, 'mergeright', word_level=False)

# If there is split after " Mr." or " Ms." or " Mrs.", merge with next segment:
result.custom_operation('word', 'in', (' Mr.', ' Ms.', ' Mrs.'), 'mergeright', word_level=True)
```

Sources: [README.md:1672-1740]()

## Transcript Editing

Edit transcripts by removing words/segments or fixing repetitions:

### Removing Words and Segments

```python
# Remove a specific word
first_word = result[0][0]  # First word of first segment
result.remove_word(first_word)
# Alternative syntax
del result[0][0]

# Remove a specific segment
last_segment = result[-1]  # Last segment
result.remove_segment(last_segment)
# Alternative syntax
del result[-1]
```

Sources: [README.md:1750-1811]()

### Fixing Repetitions

```python
# Example 1: "This is is is a test." -> "This is a test."
# Removes the last two " is":
result.remove_repetition(1)

# Example 2: "This is is is a test this is a test." -> "This is a test."
# The max_words=4 considers phrases up to 4 words long for repetition
result.remove_repetition(4)
```

Sources: [README.md:1812-1849]()

### Removing Specific Words

```python
# Remove all occurrences of "ok"
result.remove_words_by_str('ok')

# Remove multiple words
result.remove_words_by_str(['ok', 'um'])

# Remove words with low confidence
result.remove_words_by_str(None, min_prob=0.5)
```

Sources: [README.md:1851-1890]()

## Silence Suppression

Silence suppression improves timestamp accuracy by adjusting them based on detected silent portions:

```python
# Using non-VAD silence suppression (default)
result = model.transcribe('audio.mp3', suppress_silence=True)

# Using Silero VAD for better silence detection
result = model.transcribe('audio.mp3', vad=True, vad_threshold=0.35)

# Customize minimum word duration
result = model.transcribe('audio.mp3', min_word_dur=0.2)

# Adjust tolerance for non-speech detection
result = model.transcribe('audio.mp3', nonspeech_error=0.2)
```

Sources: [README.md:2096-2133]()

### Gap Adjustment

For improving segment boundaries at speech gaps:

```python
result = model.transcribe('audio.mp3')
result.adjust_gaps()

# For better results with less accurate timestamps
result.convert_to_segment_level().adjust_gaps()
```

Sources: [README.md:2135-2225]()

## Locating Words

### Fast Location Without Full Transcription

Find when specific words are spoken without transcribing the whole audio:

```python
matches = model.locate('audio.mp3', 'are', language='en', count=0)
for match in matches:
    print(match.to_display_str())
```

CLI equivalent:

```bash
stable-ts audio.mp3 --locate "are" --language en -to "count=0"
```

Sources: [README.md:1932-2051]()

### Pattern Matching in Transcripts

Search an existing transcript using regular expressions:

```python
result = model.transcribe('audio.mp3')
# Find every sentence that contains "and"
matches = result.find(r'[^.]+and[^.]+\.')
# Print all matches
for match in matches:
  print(f'match: {match.text_match}\n'
        f'text: {match.text}\n'
        f'start: {match.start}\n'
        f'end: {match.end}\n')
  
# Find the word before and after "and" in the matches
word_matches = matches.find(r'\s\S+\sand\s\S+')
```

Sources: [README.md:2053-2095]()

## Advanced Use Cases

### Processing Multiple Files

Using CLI to process multiple files:

```bash
stable-ts audio1.mp3 audio2.mp3 audio3.mp3 -o audio1.srt audio2.srt audio3.srt
```

Sources: [README.md:2356-2359]()

### Comparing Transcriptions

Create a comparison video with multiple subtitle tracks:

```python
stable_whisper.encode_video_comparison(
    'audio.mp3', 
    ['audio_sub1.srt', 'audio_sub2.srt'], 
    output_videopath='audio.mp4', 
    labels=['Example 1', 'Example 2']
)
```

Sources: [README.md:2295-2348]()

### Visualizing Silence Detection

To visualize which parts of the audio will be marked as silent:

```python
# Without VAD (default)
stable_whisper.visualize_suppression('audio.mp3', 'image.png', q_levels=20, k_size=5)

# With Silero VAD
stable_whisper.visualize_suppression('audio.mp3', 'image.png', vad=True, vad_threshold=0.35)
```

Sources: [README.md:2239-2293]()

### Using with Other ASR Systems

stable-ts features can be used with non-Whisper ASR models/APIs.

For detailed examples, see the [non-whisper.ipynb](https://github.com/jianfch/stable-ts/blob/main/examples/non-whisper.ipynb) example notebook.

Sources: [README.md:2361-2363]()

## Best Practices and Tips

Here are some best practices for getting optimal results with stable-ts:

- Do not disable word timestamps (`word_timestamps=False`) for reliable segment timestamps
- Use `vad=True` for more accurate non-speech detection, especially for audio with background noise
- Use `denoiser="demucs"` to isolate vocals, even without music
- Use both `denoiser="demucs"` and `vad=True` for audio with music
- Set the same random seed for consistent results with denoiser
- Use dynamic quantization on CPU for faster inference: `dq=True` or `--dq true`
- Use `refinement()` when silence suppression isn't effective (slower but more precise)
- For accurate subtitles with word highlighting, use `result.to_ass('audio.ass')` 
- Use `--persist`/`-p` with CLI to avoid reloading the model between commands

Sources: [README.md:2227-2238]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/__init__.py](stable_whisper/__init__.py)
- [stable_whisper/utils.py](stable_whisper/utils.py)

</details>



This document provides detailed documentation of the stable-ts Python API, which serves as the primary programmatic interface for accessing all functionality of the stable-ts library. This includes loading models, transcribing audio, aligning text with audio, refining timestamps, and exporting results in various formats. For information about the command line interface, see [Command Line Interface](#6.2).

## Python API Overview

The stable-ts library provides a comprehensive Python API for working with Whisper models to produce more accurate and reliable timestamps in transcriptions. The API is designed to be intuitive and flexible, supporting multiple model backends and offering extensive configuration options.

```mermaid
graph TD
    subgraph "Python API Entry Points"
        A1["Model Loading Functions"] --> A11["load_model()"]
        A1 --> A12["load_faster_whisper()"]
        A1 --> A13["load_hf_whisper()"]
        A1 --> A14["load_mlx_whisper()"]
        
        A2["Core Functions"] --> A21["transcribe()"]
        A2 --> A22["transcribe_minimal()"]
        A2 --> A23["align()"]
        A2 --> A24["align_words()"]
        A2 --> A25["refine()"]
        
        A3["WhisperResult"] --> A31["Output Methods"]
        A31 --> A311["to_srt_vtt()"]
        A31 --> A312["to_ass()"]
        A31 --> A313["to_tsv()"]
        A31 --> A314["to_txt()"]
        A31 --> A315["save_as_json()"]
        
        A3 --> A32["Processing Methods"]
        A32 --> A321["regroup()"]
        A32 --> A322["suppress_silence()"]
        A32 --> A323["split_by_gap()"]
        A32 --> A324["merge_by_gap()"]
    end
```

Sources: [README.md:83-91](), [stable_whisper/__init__.py:1-8]()

## Loading Models

The stable-ts library provides several functions to load different types of Whisper models, each optimized for specific use cases.

### Original Whisper Models

```python
import stable_whisper
model = stable_whisper.load_model('base')
```

The `load_model()` function loads an original Whisper model with enhanced timestamp capabilities. Key parameters include:

| Parameter | Type | Description |
|-----------|------|-------------|
| name | str | Model size ('tiny', 'tiny.en', 'base', 'base.en', 'small', 'small.en', 'medium', 'medium.en', 'large-v1', 'large-v2', 'large-v3', or 'large') |
| device | str or torch.device | PyTorch device to place the model on |
| download_root | str | Path for downloading model files (default: "~/.cache/whisper") |
| in_memory | bool | Whether to preload model weights into host memory |
| cpu_preload | bool | Whether to load model into CPU first to reduce GPU memory usage |
| dq | bool | Whether to apply Dynamic Quantization for reduced memory usage |

Sources: [README.md:83-91](), [README.md:104-136]()

### Faster-Whisper Models

For improved performance, use Faster-Whisper models:

```python
model = stable_whisper.load_faster_whisper('base')
result = model.transcribe('audio.mp3')
```

Requires the optional dependency:
```bash
pip install -U stable-ts[fw]
```

Sources: [README.md:374-387](), [README.md:398-417]()

### Hugging Face Transformers

For up to 9x faster transcription:

```python
model = stable_whisper.load_hf_whisper('base')
# Or specify a specific model from Hugging Face
model = stable_whisper.load_hf_whisper('openai/whisper-base.en')
```

Requires the optional dependency:
```bash
pip install -U stable-ts[hf]
```

Sources: [README.md:514-536]()

### MLX Whisper (Apple Silicon)

For faster transcription on Apple devices:

```python
model = stable_whisper.load_mlx_whisper('base')
```

Requires the optional dependency:
```bash
pip install -U stable-ts[mlx]
```

Sources: [README.md:542-563]()

## Model Interaction Diagram

```mermaid
flowchart LR
    subgraph "Client Code"
        User["User Code"]
    end
    
    subgraph "Model Loaders"
        LoadModel["load_model()"]
        LoadFaster["load_faster_whisper()"]
        LoadHF["load_hf_whisper()"]
        LoadMLX["load_mlx_whisper()"]
    end
    
    subgraph "Model Instances"
        WhisperModel["Whisper Model"]
        FasterModel["Faster-Whisper Model"]
        HFModel["HuggingFace Model"]
        MLXModel["MLX Model"]
    end
    
    subgraph "Core Methods"
        Transcribe["transcribe()"]
        Align["align()"]
        AlignWords["align_words()"]
        Refine["refine()"]
    end
    
    subgraph "Results"
        WhisperResult["WhisperResult"]
    end
    
    User --> LoadModel & LoadFaster & LoadHF & LoadMLX
    LoadModel --> WhisperModel
    LoadFaster --> FasterModel
    LoadHF --> HFModel
    LoadMLX --> MLXModel
    
    WhisperModel & FasterModel & HFModel & MLXModel --> Transcribe & Align & AlignWords & Refine
    Transcribe & Align & AlignWords & Refine --> WhisperResult
```

Sources: [README.md:87-91](), [README.md:374-387](), [README.md:514-527](), [README.md:542-552]()

## Transcription API

### Basic Transcription

The core functionality is provided through the `transcribe()` method:

```python
result = model.transcribe('audio.mp3')
```

The method accepts audio in multiple formats:
- Path to local audio file
- URL to remote audio file
- Raw audio data as numpy array or torch tensor
- Bytes of audio file
- AudioLoader instance

Sources: [README.md:87-91](), [README.md:141-289]()

### Transcription Options

The `transcribe()` method accepts numerous parameters to control the transcription process. Key parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| word_timestamps | True | Extract word-level timestamps |
| regroup | True | Control segment regrouping algorithm |
| suppress_silence | True | Adjust timestamps based on detected silence |
| vad | False | Use Silero VAD for timestamp suppression mask |
| vad_threshold | 0.35 | Threshold for detecting speech with VAD |
| denoiser | None | Denoiser for audio preprocessing |
| only_voice_freq | False | Only use sound between 200-5000 Hz |
| condition_on_previous_text | True | Provide previous output as prompt for next window |
| initial_prompt | None | Text prompt for first window |

For a complete list of parameters, refer to the docstring in the README.

Sources: [README.md:141-289]()

### Minimal Transcription

For cases where you want to use the original Whisper transcribe function with preprocessing and postprocessing:

```python
result = model.transcribe_minimal('audio.mp3')
```

This method has fewer parameters but still supports key features like silence suppression and word timestamps.

Sources: [README.md:292-368]()

## Result Handling

### Result Structure

The result of transcription is a `WhisperResult` object containing segments, words, timestamps, and metadata.

```mermaid
classDiagram
    class WhisperResult {
        +segments: List[Segment]
        +language: str
        +to_srt_vtt()
        +to_ass()
        +to_tsv()
        +to_txt()
        +save_as_json()
        +split_by_gap()
        +merge_by_gap()
        +regroup()
        +suppress_silence()
    }
    
    class Segment {
        +id: int
        +start: float
        +end: float
        +text: str
        +words: List[WordTiming]
    }
    
    class WordTiming {
        +word: str
        +start: float
        +end: float
        +probability: float
    }
    
    WhisperResult "1" *-- "many" Segment : contains
    Segment "1" *-- "many" WordTiming : contains
```

Sources: [README.md:566-836]()

### Output Formats

The `WhisperResult` object provides methods to export results in various formats:

```python
# Format exports
result.to_srt_vtt('audio.srt')  # SRT format
result.to_srt_vtt('audio.vtt')  # VTT format
result.to_ass('audio.ass')      # ASS format (advanced subtitles)
result.to_tsv('audio.tsv')      # TSV format
result.to_txt('audio.txt')      # Plain text
result.save_as_json('audio.json')  # JSON for further processing
```

Each format has options to control the output:

| Parameter | Default | Description |
|-----------|---------|-------------|
| segment_level | True | Use segment-level timestamps |
| word_level | True | Use word-level timestamps |
| min_dur | 0.2 | Minimum duration before merging words/segments |
| strip | True | Remove spaces at segment boundaries |

Sources: [README.md:577-722](), [README.md:766-785]()

### Loading Saved Results

You can load previously saved JSON results for further processing:

```python
result = stable_whisper.WhisperResult('audio.json')
result.to_srt_vtt('audio.srt')
```

Sources: [README.md:847-858]()

## Advanced Features

### Alignment

The alignment feature aligns existing text with audio at the word level:

```python
text = 'Machines thinking, breeding. You were to bear us a new, promised land.'
result = model.align('audio.mp3', text, language='en')
```

This is useful when you have a transcript and need precise timestamps. Key parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| language | None | Language of the text |
| token_step | 100 | Max tokens to align each pass |
| original_split | False | Preserve original segment groupings |
| fast_mode | False | Speed up alignment process |
| suppress_silence | True | Enable timestamp adjustments based on detected silence |
| vad | False | Use Silero VAD for silence detection |

For faster word-level alignment within existing segments:

```python
result = model.align_words('audio.mp3', result, 'English')
```

Sources: [README.md:861-890](), [README.md:894-1130]()

### Refinement

The refinement feature improves existing timestamps through iterative analysis:

```python
model.refine('audio.mp3', result)
```

Key refinement parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| steps | 'se' | 's' for start-timestamps, 'e' for end-timestamps |
| rel_prob_decrease | 0.3 | Maximum percent decrease in probability |
| precision | 0.1 | Precision of refined timestamps in seconds |
| word_level | True | Refine timestamps at word-level |
| inplace | True | Modify timestamps in-place |

Sources: [README.md:1161-1258]()

### Regrouping Words

Stable-ts offers sophisticated methods for regrouping words into segments with natural boundaries:

```python
# Apply default regrouping (automatically applied in transcribe)
result.regroup()

# Custom regrouping chains
result.split_by_gap(0.5).merge_by_gap(0.15, 3)

# Using string representation of regrouping algorithm
result.regroup('sg=.5_mg=.15+3')
```

The default regrouping algorithm is equivalent to:

```python
(
    result
    .ignore_special_periods()
    .clamp_max()
    .split_by_punctuation([('.', ' '), '。', '?', '？'])
    .split_by_gap(.5)
    .split_by_punctuation([(',', ' '), '，'], min_chars=50)
    .split_by_length(70)
    .clamp_max()
)
```

Sources: [README.md:1262-1298](), [README.md:1301-1371]()

### Timestamp Adjustment

You can adjust timestamps based on another result:

```python
# Adjust timestamps in-place using another result
result.adjust_by_result(new_result)
```

This performs a logical AND operation on timestamps of both results, reducing word durations where appropriate.

Sources: [README.md:1133-1158]()

## Common Usage Patterns

### Basic Transcription Workflow

```python
import stable_whisper

# Load model
model = stable_whisper.load_model('base')

# Transcribe audio
result = model.transcribe('audio.mp3')

# Export as subtitle file
result.to_srt_vtt('audio.srt')
```

### Using VAD for Better Silence Detection

```python
# Transcribe with Silero VAD for improved silence detection
result = model.transcribe('audio.mp3', vad=True)
```

### Alignment Workflow

```python
# When you have a transcript but need timestamps
with open('transcript.txt', 'r') as f:
    text = f.read()

result = model.align('audio.mp3', text, language='en')
result.to_srt_vtt('aligned.srt')
```

### Refinement Workflow

```python
# Refine timestamps for more precision
result = model.transcribe('audio.mp3')
model.refine('audio.mp3', result)
result.to_srt_vtt('refined.srt')
```

### Save and Reload Results

```python
# Save for later processing
result.save_as_json('transcription.json')

# Load in another script
loaded_result = stable_whisper.WhisperResult('transcription.json')
loaded_result.to_srt_vtt('transcription.srt')
```

Sources: [README.md:87-91](), [README.md:283-289](), [README.md:861-890](), [README.md:1161-1258](), [README.md:847-858]()

## Utility Functions

The library includes several utility functions that support the main API:

| Function | Description |
|----------|-------------|
| `format_timestamp()` | Convert seconds to formatted timestamp string |
| `make_safe()` | Ensure strings are compatible with system encoding |
| `update_options()` | Update options dictionary with new values |

Sources: [stable_whisper/utils.py:47-65](), [stable_whisper/utils.py:8-17](), [stable_whisper/utils.py:85-91]()

## Type Conversion Diagram

```mermaid
flowchart LR
    subgraph "Input Formats"
        AudioFile["Audio File Path"]
        AudioURL["Audio URL"]
        AudioArray["Audio Array"]
        AudioBytes["Audio Bytes"]
        AudioLoader["AudioLoader"]
    end
    
    subgraph "API Functions"
        Transcribe["transcribe()"]
        Align["align()"]
        AlignWords["align_words()"]
        Refine["refine()"]
    end
    
    subgraph "Result Format"
        Result["WhisperResult"]
    end
    
    subgraph "Output Formats"
        SRT["SRT/VTT"]
        ASS["ASS"]
        TSV["TSV"]
        TXT["Plain Text"]
        JSON["JSON"]
    end
    
    AudioFile & AudioURL & AudioArray & AudioBytes & AudioLoader --> Transcribe & Align & AlignWords & Refine
    Transcribe & Align & AlignWords & Refine --> Result
    Result --> SRT & ASS & TSV & TXT & JSON
```

Sources: [README.md:141-165](), [README.md:566-722](), [README.md:766-785]()

This documentation covers the main aspects of the stable-ts Python API. For more detailed information about specific components, refer to the corresponding pages in this wiki.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page documents the `stable-ts` command-line interface (CLI), which provides direct terminal access to stable-ts functionality without writing Python code. The CLI is the primary method for batch processing audio files, scripting workflows, and quick one-off transcription tasks.

For Python API usage, see [7.1 Python API](#7.1). For information about the underlying transcription and alignment systems that the CLI invokes, see [3 Transcription and Alignment](#3).

The CLI entry point is registered as the `stable-ts` command, which maps to the `cli()` function in [stable_whisper/whisper_word_level.py:1]().

---

## Command Structure

The basic structure of all `stable-ts` commands follows this pattern:

```bash
stable-ts [INPUT] [OPTIONS] [MODE_FLAGS] [OUTPUT]
```

**Key components:**
- `INPUT`: Path to audio file, video file, URL, or JSON file
- `OPTIONS`: Configuration parameters for transcription/alignment/processing
- `MODE_FLAGS`: Flags that determine operation mode (e.g., `-fw`, `--align`, `--refine`, `--locate`)
- `OUTPUT`: `-o` or `--output` flag specifying output file path

The output format is automatically determined by the file extension (`.srt`, `.vtt`, `.ass`, `.tsv`, `.txt`, `.json`).

Sources: [README.md:96-98](), [setup.py:46-48]()

---

## Operation Modes

The CLI operates in one of five mutually exclusive modes, determined by command-line flags:

```mermaid
flowchart TD
    Start["stable-ts INPUT OPTIONS"]
    
    CheckAlign{"--align flag?"}
    CheckRefine{"--refine flag?"}
    CheckLocate{"--locate flag?"}
    CheckJSON{"INPUT is .json?"}
    
    TransMode["Transcription Mode<br/>transcribe audio"]
    AlignMode["Alignment Mode<br/>align text with audio"]
    RefineMode["Refinement Mode<br/>refine timestamps"]
    LocateMode["Location Mode<br/>find words in audio"]
    JSONMode["JSON Processing Mode<br/>reprocess result"]
    
    Start --> CheckAlign
    CheckAlign -->|Yes| AlignMode
    CheckAlign -->|No| CheckRefine
    CheckRefine -->|Yes| RefineMode
    CheckRefine -->|No| CheckLocate
    CheckLocate -->|Yes| LocateMode
    CheckLocate -->|No| CheckJSON
    CheckJSON -->|Yes| JSONMode
    CheckJSON -->|No| TransMode
    
    AlignMode --> Output["Generate Output<br/>-o OUTPUT_FILE"]
    RefineMode --> Output
    LocateMode --> Output
    JSONMode --> Output
    TransMode --> Output
```

### Transcription Mode (Default)

Default mode when no special flags are provided. Transcribes audio to text with word-level timestamps.

```bash
stable-ts audio.mp3 -o audio.srt
```

Maps to: `model.transcribe(audio, **options)` in Python API (see [4.1 Original Whisper Integration](#4.1))

### Alignment Mode

Enabled with `--align TEXT_OR_JSON`. Aligns existing text or JSON result with audio at word-level.

```bash
# Align plain text
stable-ts audio.mp3 --align text.txt --language en -o audio.srt

# Re-align existing result
stable-ts audio.mp3 --align result.json --language en -o audio.srt
```

Maps to: `model.align(audio, text, language, **options)` in Python API (see [3.1 Alignment System](#3.1))

### Refinement Mode

Enabled with `--refine`. Iteratively improves timestamps of an existing result.

```bash
# Refine during transcription
stable-ts audio.mp3 --refine -o audio.srt

# Refine existing JSON result
stable-ts result.json --refine -o audio.srt --refine_option "audio=audio.mp3"
```

Maps to: `model.refine(audio, result, **options)` in Python API (see [3.2 Timestamp Refinement](#3.2))

### Location Mode

Enabled with `--locate TEXT`. Finds specific words/phrases in audio without full transcription.

```bash
stable-ts audio.mp3 --locate "are" --language en -to "count=0"
```

Maps to: `model.locate(audio, text, language, **options)` in Python API (see [README.md:1952-2066]())

### JSON Processing Mode

Automatically enabled when INPUT is a `.json` file (without `--refine` or `--align`). Reprocesses an existing WhisperResult.

```bash
# Convert JSON to SRT
stable-ts audio.json -o audio.srt

# Apply new regrouping to JSON
stable-ts audio.json -o audio.srt --regroup "custom_algo"
```

Maps to: Loading `WhisperResult` from JSON and applying post-processing operations (see [2.1 WhisperResult and Data Model](#2.1))

Sources: [README.md:94-99](), [README.md:848-869](), [README.md:1186-1195](), [README.md:2060-2067]()

---

## Model Backend Selection

The CLI supports four Whisper implementations via backend flags:

| Backend | Flag | Description | Python Equivalent |
|---------|------|-------------|-------------------|
| **Vanilla Whisper** | *(default)* | Original OpenAI Whisper implementation | `stable_whisper.load_model()` |
| **Faster-Whisper** | `-fw` or `--faster_whisper` | CTranslate2-based backend for performance | `stable_whisper.load_faster_whisper()` |
| **Hugging Face** | `-hw` or `--hf_whisper` | Transformers pipeline implementation | `stable_whisper.load_hf_whisper()` |
| **MLX Whisper** | `-mlx` or `--mlx_whisper` | Apple Silicon optimized implementation | `stable_whisper.load_mlx_whisper()` |

**Example usage:**

```bash
# Default vanilla Whisper
stable-ts audio.mp3 -o audio.srt

# Faster-Whisper backend
stable-ts audio.mp3 -o audio.srt -fw

# Hugging Face backend
stable-ts audio.mp3 -o audio.srt -hw

# MLX backend (Apple Silicon)
stable-ts audio.mp3 -o audio.srt -mlx
```

```mermaid
flowchart LR
    CLI["stable-ts command"]
    
    subgraph "Backend Selection"
        Default["No flag:<br/>Vanilla Whisper"]
        FW["-fw flag:<br/>Faster-Whisper"]
        HF["-hw flag:<br/>Hugging Face"]
        MLX["-mlx flag:<br/>MLX Whisper"]
    end
    
    subgraph "Python API Loaders"
        LoadModel["load_model()"]
        LoadFW["load_faster_whisper()"]
        LoadHF["load_hf_whisper()"]
        LoadMLX["load_mlx_whisper()"]
    end
    
    CLI --> Default
    CLI --> FW
    CLI --> HF
    CLI --> MLX
    
    Default --> LoadModel
    FW --> LoadFW
    HF --> LoadHF
    MLX --> LoadMLX
    
    LoadModel --> Transcribe["transcribe()<br/>align()<br/>refine()<br/>locate()"]
    LoadFW --> Transcribe
    LoadHF --> Transcribe
    LoadMLX --> Transcribe
```

**Backend-specific considerations:**
- Refinement is slower with Faster-Whisper compared to vanilla models
- MLX backend is only available on Apple Silicon devices
- Hugging Face backend can leverage various Whisper variants from the model hub

Sources: [README.md:380-407](), [README.md:523-548](), [README.md:550-574](), [setup.py:33-45]()

---

## Common Options and Flags

### Input and Output Options

| Option | Type | Description |
|--------|------|-------------|
| `INPUT` | Positional | Audio file path, URL, or JSON result file |
| `-o`, `--output` | String | Output file path (format determined by extension) |
| `-m`, `--model` | String | Model size: `tiny`, `base`, `small`, `medium`, `large` |
| `--model_dir` | String | Directory to save/load model files |

### Transcription Control

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--task` | String | `transcribe` | Task type: `transcribe` or `translate` |
| `--language` | String | Auto-detect | Audio language (ISO code or English name) |
| `--temperature` | Float/List | `0` | Sampling temperature(s) for fallback |
| `--beam_size` | Integer | `5` | Beam size for beam search decoding |
| `--best_of` | Integer | `5` | Number of candidates for non-zero temperature |

### Word-Level Timestamp Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--word_timestamps` | Boolean | `True` | Extract word-level timestamps |
| `--prepend_punctuations` | String | `"¿([{-"` | Punctuations to prepend to next word |
| `--append_punctuations` | String | `".,!?:;、。，！？：；）]}」"` | Punctuations to append to previous word |

### Silence Detection Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--suppress_silence` | Boolean | `True` | Adjust timestamps based on silence |
| `--vad` | Boolean | `False` | Use Silero VAD for silence detection |
| `--vad_threshold` | Float | `0.35` | VAD speech detection threshold |
| `--q_levels` | Integer | `20` | Quantization levels (non-VAD mode) |
| `--k_size` | Integer | `5` | Kernel size for pooling (non-VAD mode) |

### Audio Preprocessing Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--denoiser` | String | `None` | Denoiser: `demucs`, `dfnet`, `noisereduce` |
| `--denoiser_options` | Dict String | `None` | Denoiser configuration (JSON format) |
| `--only_voice_freq` | Boolean | `False` | Apply 200-5000Hz bandpass filter |

### Post-Processing Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--regroup` | String/Boolean | `True` | Regrouping algorithm string or `True` for default |
| `--suppress_word_ts` | Boolean | `True` | Adjust word timestamps with silence |
| `--min_word_dur` | Float | `0.1` | Minimum word duration (seconds) |
| `--min_silence_dur` | Float | `None` | Minimum silence duration (seconds) |

### Output Format Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--segment_level` | Boolean | `True` | Include segment-level timestamps in output |
| `--word_level` | Boolean | `True` | Include word-level timestamps in output |
| `--min_dur` | Float | `0.2` | Minimum duration before merging words/segments |

### Verbosity and Progress

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--verbose` | String | `False` | Verbosity: `True`, `False`, or `None` (no output) |

Sources: [README.md:140-297](), [README.md:430-517]()

---

## CLI-to-Python API Mapping

The following diagram illustrates how CLI arguments map to Python API function parameters:

```mermaid
flowchart TB
    subgraph "CLI Arguments"
        CLIInput["INPUT<br/>(audio.mp3)"]
        CLIOutput["-o OUTPUT"]
        CLIModel["-m MODEL"]
        CLILang["--language LANG"]
        CLIVad["--vad"]
        CLIRegroup["--regroup ALGO"]
        CLIDenoise["--denoiser TYPE"]
    end
    
    subgraph "Python API Call"
        LoadFunc["load_model(MODEL)"]
        TransFunc["model.transcribe(INPUT)"]
        
        subgraph "Keyword Arguments"
            LangArg["language=LANG"]
            VadArg["vad=True"]
            RegroupArg["regroup=ALGO"]
            DenoiseArg["denoiser=TYPE"]
        end
        
        ResultObj["result: WhisperResult"]
        OutputFunc["result.to_srt_vtt(OUTPUT)"]
    end
    
    CLIInput --> TransFunc
    CLIModel --> LoadFunc
    LoadFunc --> TransFunc
    
    CLILang --> LangArg
    CLIVad --> VadArg
    CLIRegroup --> RegroupArg
    CLIDenoise --> DenoiseArg
    
    LangArg --> TransFunc
    VadArg --> TransFunc
    RegroupArg --> TransFunc
    DenoiseArg --> TransFunc
    
    TransFunc --> ResultObj
    ResultObj --> OutputFunc
    CLIOutput --> OutputFunc
```

**Argument Transformation Rules:**

1. **Boolean flags**: CLI flags like `--vad` become `vad=True` in Python
2. **Value options**: Options like `--language en` become `language='en'`
3. **Complex options**: Some options accept dictionary strings:
   ```bash
   --denoiser_options '{"device": "cuda"}'
   # Becomes: denoiser_options={'device': 'cuda'}
   ```
4. **List options**: Temperature can be specified as comma-separated values:
   ```bash
   --temperature 0.0,0.2,0.4,0.6,0.8,1.0
   # Becomes: temperature=(0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
   ```

Sources: [setup.py:46-48](), [README.md:87-99]()

---

## Special Option Syntax

### Refine Options (`--refine_option`)

When using `--refine`, additional refinement-specific options can be passed:

```bash
# Single option
stable-ts result.json --refine -o audio.srt --refine_option "audio=audio.mp3"

# Multiple options (separated by semicolons)
stable-ts result.json --refine -o audio.srt --refine_option "audio=audio.mp3;precision=0.05;steps=se"
```

Format: `"key1=value1;key2=value2"`

### Locate Options (`-to`)

When using `--locate`, location-specific options can be passed:

```bash
stable-ts audio.mp3 --locate "text" --language en -to "count=0;mode=1;duration_window=5.0"
```

Format: `"key1=value1;key2=value2"`

### Dictionary Options

Some options accept JSON-formatted dictionaries:

```bash
# VAD options
stable-ts audio.mp3 -o audio.srt --vad '{"threshold": 0.5}'

# Denoiser options
stable-ts audio.mp3 -o audio.srt --denoiser demucs --denoiser_options '{"device": "cuda"}'
```

Sources: [README.md:1186-1195](), [README.md:2060-2067]()

---

## Output Format Control

### Format Selection by Extension

Output format is automatically determined by the file extension provided to `-o`:

| Extension | Format | Word-Level Support | Segment-Level Support |
|-----------|--------|-------------------|----------------------|
| `.srt` | SubRip | ✓ | ✓ |
| `.vtt` | WebVTT | ✓ | ✓ |
| `.ass` | Advanced SubStation Alpha | ✓ (with styling) | ✓ |
| `.tsv` | Tab-Separated Values | ✓ | ✓ (exclusive) |
| `.txt` | Plain Text | ✗ | ✓ |
| `.json` | JSON (full data) | ✓ | ✓ |

### Controlling Timestamp Levels

Both segment-level and word-level timestamps can be enabled/disabled independently:

```bash
# Default: both enabled
stable-ts audio.mp3 -o audio.srt --segment_level true --word_level true

# Only segment-level timestamps
stable-ts audio.mp3 -o audio.srt --segment_level true --word_level false

# Only word-level timestamps
stable-ts audio.mp3 -o audio.srt --segment_level false --word_level true
```

**VTT Example Output:**

```
# Both levels enabled (default)
00:00:07.760 --> 00:00:09.900
But<00:00:07.860> when<00:00:08.040> you<00:00:08.280> arrived<00:00:08.580>

# Segment-level only
00:00:07.760 --> 00:00:09.900
But when you arrived

# Word-level only
00:00:07.760 --> 00:00:07.860
But

00:00:07.860 --> 00:00:08.040
when
```

Sources: [README.md:580-839](), [README.md:800-839]()

---

## Practical CLI Examples

### Basic Transcription Workflow

```bash
# 1. Quick transcription with default settings
stable-ts audio.mp3 -o audio.srt

# 2. Transcription with VAD and specific language
stable-ts audio.mp3 -o audio.srt --vad --language en

# 3. High-quality transcription with denoising
stable-ts audio.mp3 -o audio.srt \
  --denoiser demucs \
  --vad \
  --model large-v3 \
  --beam_size 10

# 4. Save as JSON for later reprocessing
stable-ts audio.mp3 -o result.json --vad
```

### Alignment and Refinement Workflow

```bash
# 1. Align text with audio
stable-ts audio.mp3 --align transcript.txt --language en -o aligned.srt

# 2. Refine timestamps during transcription
stable-ts audio.mp3 --refine -o refined.srt

# 3. Post-process existing JSON with refinement
stable-ts result.json --refine --refine_option "audio=audio.mp3;precision=0.05" -o refined.srt
```

### Multi-Backend Comparison

```bash
# Compare different backends on same audio
stable-ts audio.mp3 -o vanilla.srt
stable-ts audio.mp3 -o faster.srt -fw
stable-ts audio.mp3 -o huggingface.srt -hw
stable-ts audio.mp3 -o mlx.srt -mlx  # Apple Silicon only
```

### Custom Regrouping

```bash
# Apply custom regrouping algorithm
stable-ts audio.mp3 -o audio.srt --regroup "sp=.* /。/?/？_sg=.5_mg=.15+3"

# Reprocess JSON with different regrouping
stable-ts result.json -o regrouped.srt --regroup "sl=50_sd=10"
```

### Location and Search

```bash
# Find all occurrences of "hello"
stable-ts audio.mp3 --locate "hello" --language en -to "count=0;verbose=true"

# Find first occurrence with context
stable-ts audio.mp3 --locate "hello" --language en -to "count=1;mode=0;duration_window=5.0"
```

### Output Format Variations

```bash
# Generate multiple formats from JSON
stable-ts result.json -o output.srt
stable-ts result.json -o output.vtt
stable-ts result.json -o output.ass
stable-ts result.json -o output.tsv
stable-ts result.json -o output.txt
```

Sources: [README.md:87-99](), [README.md:380-407](), [README.md:848-869](), [README.md:1186-1195]()

---

## Error Handling and Validation

The CLI performs validation and provides informative error messages for common issues:

```mermaid
flowchart TD
    Start["CLI Invocation"]
    
    ValidateInput{"INPUT file<br/>exists?"}
    ValidateBackend{"Multiple backend<br/>flags?"}
    ValidateMode{"Multiple mode<br/>flags?"}
    ValidateOptions{"Options<br/>valid?"}
    ValidateOutput{"Output path<br/>writable?"}
    
    ErrorInput["Error: Input file not found"]
    ErrorBackend["Error: Only one backend allowed"]
    ErrorMode["Error: Conflicting mode flags"]
    ErrorOptions["Error: Invalid option value"]
    ErrorOutput["Error: Cannot write to output"]
    
    Execute["Execute Operation"]
    Success["Generate Output"]
    
    Start --> ValidateInput
    ValidateInput -->|No| ErrorInput
    ValidateInput -->|Yes| ValidateBackend
    ValidateBackend -->|Yes| ErrorBackend
    ValidateBackend -->|No| ValidateMode
    ValidateMode -->|Yes| ErrorMode
    ValidateMode -->|No| ValidateOptions
    ValidateOptions -->|No| ErrorOptions
    ValidateOptions -->|Yes| ValidateOutput
    ValidateOutput -->|No| ErrorOutput
    ValidateOutput -->|Yes| Execute
    Execute --> Success
```

**Common Error Messages:**

1. **Missing input**: "Error: Input file 'audio.mp3' not found"
2. **Invalid model**: "Error: Model 'invalid' not available. Use: tiny, base, small, medium, large"
3. **Conflicting flags**: "Error: Cannot use --align and --refine together"
4. **Invalid language**: "Error: Language 'xyz' not supported"
5. **Missing required option**: "Error: --align requires --language to be specified"

Sources: [stable_whisper/whisper_word_level.py:1]()

---

## Advanced Usage Patterns

### Batch Processing with Shell Scripts

```bash
#!/bin/bash
# Process all MP3 files in directory
for file in *.mp3; do
    stable-ts "$file" -o "${file%.mp3}.srt" --vad --model medium
done
```

### Piping and Redirection

```bash
# Capture JSON output
stable-ts audio.mp3 -o /dev/stdout > result.json

# Process from URL
stable-ts "https://example.com/audio.mp3" -o audio.srt
```

### Integration with Other Tools

```bash
# Download and transcribe YouTube video
yt-dlp -x --audio-format mp3 "VIDEO_URL" -o audio.mp3
stable-ts audio.mp3 -o audio.srt --vad

# Combine with ffmpeg for video processing
ffmpeg -i video.mp4 -vn -acodec pcm_s16le -ar 16000 audio.wav
stable-ts audio.wav -o subtitles.srt --model large-v3
```

Sources: [README.md:96-98]()

---

## Performance Considerations

### Model Size vs Speed Trade-offs

| Model | Speed | Memory | Quality | Recommended Use |
|-------|-------|--------|---------|----------------|
| `tiny` | Very Fast | ~1 GB | Basic | Quick drafts, testing |
| `base` | Fast | ~1 GB | Good | General purpose |
| `small` | Moderate | ~2 GB | Better | Standard transcription |
| `medium` | Slow | ~5 GB | Very Good | High quality needs |
| `large-v3` | Very Slow | ~10 GB | Best | Production, critical accuracy |

### Backend Performance Characteristics

```bash
# Fastest: Faster-Whisper with batching
stable-ts audio.mp3 -o audio.srt -fw --batch_size 16

# Memory efficient: Streaming mode
stable-ts audio.mp3 -o audio.srt --stream true

# GPU optimization: Hugging Face with device specification
stable-ts audio.mp3 -o audio.srt -hw --device cuda
```

### Optimizing for Long Audio Files

```bash
# Use streaming to reduce memory usage
stable-ts long_audio.mp3 -o output.srt --stream true

# Skip non-speech sections for speed
stable-ts long_audio.mp3 -o output.srt --nonspeech_skip 5.0

# Disable refinement to speed up processing
stable-ts long_audio.mp3 -o output.srt --refine false
```

Sources: [README.md:380-407](), [README.md:523-548]()

---

## Summary

The `stable-ts` CLI provides comprehensive access to all stable-ts functionality through a unified command-line interface. Key takeaways:

1. **Five operation modes**: Transcription (default), alignment, refinement, location, and JSON processing
2. **Four model backends**: Vanilla Whisper (default), Faster-Whisper (`-fw`), Hugging Face (`-hw`), MLX (`-mlx`)
3. **Automatic format detection**: Output format determined by file extension
4. **Extensive configuration**: Over 50 options controlling preprocessing, transcription, alignment, and post-processing
5. **Direct API mapping**: CLI arguments map directly to Python API parameters

For detailed information about the underlying systems the CLI invokes, see:
- [3.1 Alignment System](#3.1) - Word-level alignment details
- [3.2 Timestamp Refinement](#3.2) - Refinement process
- [3.3 Stabilization and Silence Detection](#3.3) - Silence suppression
- [4 Model Integrations](#4) - Backend implementation details
- [6 Output Generation](#6) - Output format specifications

Sources: [README.md:87-99](), [setup.py:46-48](), [stable_whisper/whisper_word_level.py:1]()

---

# Page: Common Use Cases

# Common Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/result.py](stable_whisper/result.py)

</details>



This page provides practical examples for common stable-ts workflows including subtitle generation, transcript refinement, working with different model backends, and advanced operations. Each example demonstrates how to use stable-ts's core features effectively.

Sources: [README.md:1-100]()

## Basic Subtitle Generation

The most common use case is transcribing audio and generating subtitle files with word-level timestamps.

### Simple Transcription and SRT Generation

Title: Basic Transcription Workflow
```mermaid
flowchart LR
    A["audio.mp3"] --> B["load_model()"]
    B --> C["model.transcribe()"]
    C --> D["WhisperResult"]
    D --> E["result.to_srt_vtt()"]
    E --> F["audio.srt"]
```

Sources: [README.md:87-92]()

```python
import stable_whisper
model = stable_whisper.load_model('base')
result = model.transcribe('audio.mp3')
result.to_srt_vtt('audio.srt')
```

The `transcribe()` method returns a `WhisperResult` object containing segments with word-level timestamps. By default, it enables word timestamps (`word_timestamps=True`), silence suppression (`suppress_silence=True`), and automatic regrouping (`regroup=True`).

Sources: [README.md:87-92](), [README.md:139-297]()

### Generating Different Subtitle Formats

stable-ts supports multiple subtitle formats with both segment-level and word-level timestamps:

| Format | Method | Use Case |
|--------|--------|----------|
| SRT | `result.to_srt_vtt('audio.srt')` | Standard subtitle format |
| VTT | `result.to_srt_vtt('audio.vtt')` | WebVTT for web players |
| ASS | `result.to_ass('audio.ass')` | Advanced styling with karaoke effects |
| TSV | `result.to_tsv('audio.tsv')` | Tab-separated data for analysis |
| TXT | `result.to_txt('audio.txt')` | Plain text without timestamps |
| JSON | `result.save_as_json('audio.json')` | Full data preservation |

Sources: [README.md:576-773]()

### Word-Level Highlighting in Subtitles

Title: Subtitle Timestamp Configuration
```mermaid
graph TB
    A["WhisperResult"] --> B{"Output Configuration"}
    B -->|"segment_level=True<br/>word_level=True"| C["Highlighted Words<br/>in Segment"]
    B -->|"segment_level=True<br/>word_level=False"| D["Segment Text Only"]
    B -->|"segment_level=False<br/>word_level=True"| E["One Word Per Line"]
    
    C --> F["00:00:07.760 --> 00:00:09.900<br/>But<00:00:07.860> when<00:00:08.040> you..."]
    D --> G["00:00:07.760 --> 00:00:09.900<br/>But when you arrived..."]
    E --> H["00:00:07.760 --> 00:00:07.860<br/>But"]
```

Sources: [README.md:800-839]()

The default `segment_level=True` + `word_level=True` produces subtitles with word-level highlighting, where each word's timestamp is embedded in the subtitle:

```
00:00:07.760 --> 00:00:09.900
But<00:00:07.860> when<00:00:08.040> you<00:00:08.280> arrived<00:00:08.580> at<00:00:08.800> that<00:00:09.000> distant<00:00:09.400> world,
```

Sources: [README.md:813-816]()

### ASS Format with Karaoke Effects

The ASS format supports progressive word highlighting for karaoke-style effects:

```python
result.to_ass('audio.ass', karaoke=True)
```

Sources: [README.md:636-690]()

## Working with Different Model Backends

stable-ts supports four different Whisper implementations, each with its own performance characteristics.

Title: Model Backend Options
```mermaid
graph TB
    A["stable_whisper"] --> B["load_model()"]
    A --> C["load_faster_whisper()"]
    A --> D["load_hf_whisper()"]
    A --> E["load_mlx_whisper()"]
    
    B --> B1["whisper.model.Whisper<br/>Original OpenAI"]
    C --> C1["faster_whisper.WhisperModel<br/>CTranslate2 backend"]
    D --> D1["transformers.Pipeline<br/>Hugging Face"]
    E --> E1["mlx_whisper<br/>Apple Silicon"]
    
    B1 & C1 & D1 & E1 --> F["Unified Interface<br/>transcribe/align/refine"]
```

Sources: [README.md:379-574]()

### Original Whisper (Default)

The default backend using OpenAI's original Whisper implementation:

```python
import stable_whisper
model = stable_whisper.load_model('base')
result = model.transcribe('audio.mp3')
```

This backend supports all stable-ts features including refinement, alignment, and localization.

Sources: [README.md:87-137]()

### Faster-Whisper (Recommended for Speed)

Uses CTranslate2 for significantly faster transcription with lower memory usage:

```bash
pip install -U stable-ts[fw]
```

```python
model = stable_whisper.load_faster_whisper('base')
result = model.transcribe('audio.mp3')

# Even faster with batched inference
result = model.transcribe('audio.mp3', batch_size=16)
```

**Note**: Refinement (`model.refine()`) is slower on Faster-Whisper models than on vanilla models.

Sources: [README.md:379-517]()

### Hugging Face Transformers (Up to 9x Faster)

Leverages Hugging Face's optimized implementation:

```bash
pip install -U stable-ts[hf]
```

```python
model = stable_whisper.load_hf_whisper('base')
result = model.transcribe('audio.mp3')

# Can use any Hugging Face Whisper model
model = stable_whisper.load_hf_whisper('openai/whisper-base.en')
```

Sources: [README.md:520-547]()

### MLX Whisper (Apple Silicon)

Optimized for Apple Silicon devices:

```bash
pip install -U stable-ts[mlx]
```

```python
model = stable_whisper.load_mlx_whisper('base')
result = model.transcribe('audio.mp3')
```

Sources: [README.md:550-573]()

### Backend Comparison

| Backend | Speed | Memory Usage | Refinement Speed | All Features |
|---------|-------|--------------|------------------|--------------|
| Original | Baseline | Baseline | Fast | ✓ |
| Faster-Whisper | ~4x faster | Lower | Slower | Most |
| Hugging Face | Up to 9x | Lower | N/A | Most |
| MLX | Fast on Apple | Lower | N/A | Most |

Sources: [README.md:379-574]()

## Use Cases

### Web API Integration

stable-ts can be integrated with speech-to-text APIs like Google Speech, Azure Speech, or AssemblyAI:

```python
def google_speech_api(audio, **kwargs):
    # Convert audio to appropriate format
    # Make API call to Google Speech API
    # Convert response to stable-ts format
    return formatted_response
```

### Custom Model Integration

You can use your own fine-tuned speech recognition models:

```python
def custom_asr_model(audio, **kwargs):
    # Load your model
    # Run inference on audio
    # Format results for stable-ts
    return formatted_results
```

### Online Service Integration

For transcription services that operate on audio URLs:

```python
def online_transcription_service(audio, **kwargs):
    # If audio is local, upload to temporary URL
    # Submit URL to service
    # Poll for results
    # Format results for stable-ts
    return formatted_results
```

## Conclusion

Integration with external ASR systems allows stable-ts to be used as a powerful post-processing tool for improving timestamp accuracy and generating well-formatted outputs regardless of the underlying transcription engine. By following the patterns outlined in this document, you can leverage stable-ts's advanced features with any speech recognition system.

For more information on the core API, see [Python API](#6.1), and for details on built-in model support, see [Model Integrations](#3).

---

# Page: Development and Maintenance

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [stable_whisper/_version.py](stable_whisper/_version.py)
- [stable_whisper/whisper_word_level/__init__.py](stable_whisper/whisper_word_level/__init__.py)
- [stable_whisper/whisper_word_level/mlx_whisper.py](stable_whisper/whisper_word_level/mlx_whisper.py)

</details>



This document provides essential information for developers who want to contribute to or extend the stable-ts library. It covers the development environment setup, project structure, dependency management, and compatibility considerations. For specific information about testing procedures, see [Testing](#7.1), and for version history, see [Version History and Changelog](#7.2).

## Development Environment Setup

Setting up a development environment for stable-ts requires understanding its dependencies and structure. The project is designed with modularity in mind, allowing for compatibility with multiple Whisper implementations.

### Basic Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/jianfch/stable-ts.git
   cd stable-ts
   ```

2. Install in development mode with all extras:
   ```bash
   pip install -e ".[fw,hf,mlx]"
   ```

This installs the package in editable mode with all optional dependencies for different model backends.

Sources: [setup.py:15-50]()

### Dependency Structure

stable-ts maintains a flexible dependency structure with core requirements and optional extras that enable different Whisper backends.

```mermaid
graph TD
    subgraph "Core Dependencies"
        A["numpy"]
        B["torch"]
        C["torchaudio"]
        D["tqdm"]
        E["openai-whisper"]
    end
    
    subgraph "Optional Extras"
        F["faster-whisper [fw]"]
        G["transformers [hf]"]
        H["optimum [hf]"]
        I["accelerate [hf]"]
        J["mlx-whisper [mlx]"]
    end
    
    K["stable-ts Developer"] --> L["Development Installation"]
    L --> M["Core + Selected Extras"]
    M --> A & B & C & D & E
    M -.-> F & G & H & I & J
```

Sources: [setup.py:26-45]()

## Project Structure Overview

The stable-ts project is structured to maintain flexibility across different Whisper implementations while providing enhanced timestamp functionality.

### Core Architecture for Developers

```mermaid
classDiagram
    class "WhisperCompatibility" {
        +warn_compatibility_issues()
        +get_valid_language()
        +get_tokenizer()
        +as_vanilla()
    }
    
    class "ModelWrappers" {
        +Original Whisper
        +Faster-Whisper
        +HF Whisper
        +MLX Whisper
    }
    
    class "Core Functionality" {
        +Alignment System
        +Timestamp Refinement
        +Stabilization
    }
    
    class "Developer" {
        +Extends Functionality
        +Fixes Bugs
        +Improves Performance
    }
    
    "Developer" --> "WhisperCompatibility": Manages
    "Developer" --> "ModelWrappers": Extends
    "Developer" --> "Core Functionality": Enhances
    "ModelWrappers" --> "WhisperCompatibility": Uses
    "Core Functionality" --> "ModelWrappers": Builds on
```

Sources: [stable_whisper/whisper_compatibility.py:1-352]()

## Dependency Management

stable-ts is designed to work with multiple versions of Whisper and related libraries. Understanding how dependencies are managed is crucial for development.

### Core and Optional Dependencies

The package uses a modular approach to dependencies:

| Dependency Type | Package(s) | Purpose |
|----------------|------------|---------|
| Core | numpy, torch, torchaudio, tqdm, openai-whisper | Basic functionality |
| Faster-Whisper | faster-whisper | CTranslate2-based optimized inference |
| Hugging Face | transformers, optimum, accelerate | HF implementation support |
| MLX | mlx-whisper | Apple Silicon optimization |

When developing, you can install specific extras based on which implementation you're working with:

```bash
# For Faster-Whisper development
pip install -e ".[fw]"

# For Hugging Face Whisper development
pip install -e ".[hf]"

# For MLX Whisper development
pip install -e ".[mlx]"
```

Sources: [setup.py:26-45]()

## Whisper Compatibility Management

A critical aspect of development for stable-ts is managing compatibility with different Whisper implementations and versions.

### Compatibility Framework

```mermaid
flowchart LR
    A["Developer Changes"] --> B{"Compatibility Check"}
    B -- "Compatible" --> C["Merge"]
    B -- "Incompatible" --> D["Fix Compatibility"]
    D --> B
    
    subgraph "Compatibility Layer"
        E["whisper_compatibility.py"]
        F["Version Checks"]
        G["API Adapters"]
        H["Feature Detection"]
    end
    
    B --> E
    E --- F
    E --- G
    E --- H
```

The compatibility layer manages differences between various Whisper implementations and versions, providing a unified interface for the core functionality.

Sources: [stable_whisper/whisper_compatibility.py:1-352]()

### Version Compatibility

stable-ts maintains compatibility with specific versions of the OpenAI Whisper package. Current compatible versions include:

- 20230314
- 20230918
- 20231105
- 20231106
- 20231117
- 20240927
- 20240930

When developing, be aware of these version constraints and test against supported versions.

Sources: [stable_whisper/whisper_compatibility.py:11-20]()

## Code Architecture for Developers

Understanding the code architecture is essential for effective development. The following diagram shows the key components and their relationships from a developer's perspective.

```mermaid
graph TD
    subgraph "Developer Interface"
        A["Extension Points"]
        B["API Surface"]
        C["CLI Entry Point"]
    end
    
    subgraph "Core Components"
        D["WhisperResult"]
        E["Alignment System"]
        F["Timestamp Refinement"]
        G["Model Integration"]
    end
    
    subgraph "Compatibility Layer"
        H["whisper_compatibility.py"]
        I["Model Adapters"]
    end
    
    A --> D & E & F & G
    B --> D & E & F
    C --> B
    G --> H
    H --> I
    
    classDef default width:150px;
```

Key extension points for developers include:

1. Adding support for new ASR models
2. Improving alignment algorithms
3. Enhancing timestamp refinement methods
4. Adding new output formats

Sources: [stable_whisper/whisper_compatibility.py:1-352](), [setup.py:15-50]()

## Contributing Guidelines

When contributing to stable-ts, keep these key considerations in mind:

1. **Whisper Compatibility**: Ensure changes maintain compatibility with supported Whisper versions
2. **Model Agnosticism**: Code should work across different model implementations when possible
3. **Error Handling**: Provide graceful fallbacks when specific implementations aren't available
4. **Documentation**: Include clear docstrings and update relevant documentation

### Development Workflow

```mermaid
sequenceDiagram
    participant D as Developer
    participant G as Git Repository
    participant C as CI System
    participant P as PyPI
    
    D->>D: Set up development environment
    D->>D: Make changes
    D->>D: Run local tests
    D->>G: Submit pull request
    G->>C: Run CI tests
    C-->>G: Report test results
    G-->>D: Review feedback
    D->>D: Address feedback
    D->>G: Update PR
    G->>G: Merge PR
    G->>P: Release new version
```

## Common Development Tasks

### Adding Support for a New Model Backend

To add support for a new ASR model backend:

1. Create a new adapter in the whisper_word_level module
2. Implement the necessary conversion between the model's output format and the WhisperResult structure
3. Add appropriate dependency management in setup.py
4. Ensure compatibility with existing timestamp refinement methods

### Extending the CLI

The command-line interface is defined through an entry point in setup.py:

```python
entry_points={
    "console_scripts": ["stable-ts=stable_whisper.whisper_word_level:cli"],
}
```

To extend the CLI, modify the cli function in the whisper_word_level module to add new options and functionality.

Sources: [setup.py:46-48]()

## Conclusion

Development for stable-ts requires understanding its modular architecture, dependency management, and compatibility considerations. By following the guidelines in this document and leveraging the flexible architecture, you can effectively contribute to or extend the library.

For specific information about testing procedures, see [Testing](#7.1), and for version history and changelog details, see [Version History and Changelog](#7.2).

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [stable_whisper/whisper_word_level/__init__.py](stable_whisper/whisper_word_level/__init__.py)
- [stable_whisper/whisper_word_level/mlx_whisper.py](stable_whisper/whisper_word_level/mlx_whisper.py)
- [test/test_locate.py](test/test_locate.py)

</details>



## Purpose and Scope

This page documents the testing infrastructure and continuous integration/continuous deployment (CI/CD) workflows for stable-ts. It covers the automated test suite, GitHub Actions workflows, test matrix configurations, and procedures for running tests locally. For information about the model backends being tested, see [Model Integrations](#4). For details on specific functionality being tested, see [Transcription and Alignment](#3).

---

## CI/CD Workflow Overview

The stable-ts project uses GitHub Actions for automated testing on every push to `main` and on all pull requests. The CI/CD system is configured through [.github/workflows/test.yml:1-98]() and consists of two parallel jobs that test different backend implementations across multiple environments.

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main"]
        PR["Pull Request"]
    end
    
    subgraph "GitHub Actions Workflow"
        WORKFLOW[".github/workflows/test.yml"]
    end
    
    subgraph "Job: whisper-test"
        MATRIX["Matrix Strategy<br/>Python 3.8-3.12<br/>PyTorch 1.10.1-2.6.0"]
        UBUNTU["Ubuntu Runner"]
        SETUP_CONDA["setup-miniconda"]
        INSTALL_FFMPEG["Install FFmpeg"]
        INSTALL_BASE["Install base package"]
        TEST_VANILLA["Test Vanilla Whisper<br/>transcribe/align/refine/locate"]
        INSTALL_FW["Install faster-whisper"]
        TEST_FW["Test faster-whisper<br/>transcribe/align/refine"]
        INSTALL_HF["Install Hugging Face"]
        TEST_HF["Test Hugging Face<br/>transcribe/align/refine"]
    end
    
    subgraph "Job: mlx-test"
        MACOS["macOS Runner"]
        SETUP_PY["setup-python 3.12"]
        INSTALL_FFMPEG_MAC["Install FFmpeg via brew"]
        INSTALL_MLX["Install MLX dependencies"]
        TEST_MLX["Test MLX Whisper<br/>transcribe/align/refine"]
    end
    
    PUSH --> WORKFLOW
    PR --> WORKFLOW
    
    WORKFLOW --> MATRIX
    WORKFLOW --> MACOS
    
    MATRIX --> UBUNTU
    UBUNTU --> SETUP_CONDA
    SETUP_CONDA --> INSTALL_FFMPEG
    INSTALL_FFMPEG --> INSTALL_BASE
    INSTALL_BASE --> TEST_VANILLA
    TEST_VANILLA --> INSTALL_FW
    INSTALL_FW --> TEST_FW
    TEST_FW --> INSTALL_HF
    INSTALL_HF --> TEST_HF
    
    MACOS --> SETUP_PY
    SETUP_PY --> INSTALL_FFMPEG_MAC
    INSTALL_FFMPEG_MAC --> INSTALL_MLX
    INSTALL_MLX --> TEST_MLX
    
    style WORKFLOW fill:#e1f5ff,stroke:#333,stroke-width:3px
    style TEST_VANILLA fill:#fff4e1,stroke:#333,stroke-width:2px
    style TEST_MLX fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Workflow Diagram: GitHub Actions CI/CD Pipeline**

The workflow separates testing into two distinct jobs based on backend requirements:

1. **whisper-test**: Tests vanilla Whisper, faster-whisper, and Hugging Face backends on Ubuntu
2. **mlx-test**: Tests MLX Whisper on macOS (required for Apple Silicon optimization)

**Sources:** [.github/workflows/test.yml:1-98]()

---

## Test Matrix Strategy

The `whisper-test` job uses a matrix strategy to ensure compatibility across a wide range of Python and PyTorch versions. This approach provides comprehensive coverage of dependency combinations that users might encounter in production.

### Matrix Configuration

| Python Version | PyTorch Version | NumPy Requirement | Tokenizers Requirement | Transformers Requirement |
|----------------|-----------------|-------------------|------------------------|--------------------------|
| 3.8 | 1.10.1 | `numpy<2` | `tokenizers<=0.20.3` | `transformers<=4.46.3` |
| 3.8 | 1.13.1 | `numpy<2` | `tokenizers<=0.20.3` | `transformers<=4.46.3` |
| 3.8 | 2.0.1 | `numpy<2` | `tokenizers<=0.20.3` | `transformers<=4.46.3` |
| 3.9 | 2.2.2 | `numpy<2` | `tokenizers` (latest) | `transformers` (latest) |
| 3.10 | 2.2.2 | `numpy<2` | `tokenizers` (latest) | `transformers` (latest) |
| 3.11 | 2.3.1 | `numpy` (latest) | `tokenizers` (latest) | `transformers` (latest) |
| 3.12 | 2.4.1 | `numpy` (latest) | `tokenizers` (latest) | `transformers` (latest) |
| 3.12 | 2.5.0 | `numpy` (latest) | `tokenizers` (latest) | `transformers` (latest) |
| 3.12 | 2.6.0 | `numpy` (latest) | `tokenizers` (latest) | `transformers` (latest) |

The matrix is defined in [.github/workflows/test.yml:14-60]() and covers:

- **Python 3.8-3.12**: Ensures compatibility with both legacy and modern Python versions
- **PyTorch 1.10.1-2.6.0**: Tests across major PyTorch releases, including CPU-only builds
- **NumPy constraints**: Python 3.8-3.10 use `numpy<2` due to compatibility requirements
- **Library version pinning**: Older Python versions pin `tokenizers` and `transformers` to avoid breaking changes

```mermaid
graph LR
    subgraph "Python Version Coverage"
        PY38["Python 3.8<br/>3 PyTorch variants"]
        PY39["Python 3.9<br/>1 PyTorch variant"]
        PY310["Python 3.10<br/>1 PyTorch variant"]
        PY311["Python 3.11<br/>1 PyTorch variant"]
        PY312["Python 3.12<br/>3 PyTorch variants"]
    end
    
    subgraph "Dependency Strategies"
        OLD_DEPS["Pinned Versions<br/>Python 3.8"]
        MID_DEPS["Mixed Versions<br/>Python 3.9-3.10"]
        NEW_DEPS["Latest Versions<br/>Python 3.11-3.12"]
    end
    
    PY38 --> OLD_DEPS
    PY39 --> MID_DEPS
    PY310 --> MID_DEPS
    PY311 --> NEW_DEPS
    PY312 --> NEW_DEPS
    
    OLD_DEPS --> REASON1["Reason:<br/>Compatibility with<br/>legacy systems"]
    NEW_DEPS --> REASON2["Reason:<br/>Test latest<br/>features"]
    
    style PY38 fill:#fff4e1,stroke:#333,stroke-width:2px
    style PY312 fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Matrix Strategy Coverage Diagram**

**Sources:** [.github/workflows/test.yml:14-60]()

---

## Test Suite Organization

The test suite is organized into four primary test modules, each targeting a specific core operation of stable-ts:

```mermaid
graph TB
    subgraph "Test Modules"
        TEST_TRANS["test_transcribe.py<br/>Transcription operations"]
        TEST_ALIGN["test_align.py<br/>Alignment operations"]
        TEST_REFINE["test_refine.py<br/>Refinement operations"]
        TEST_LOCATE["test_locate.py<br/>Localization operations"]
    end
    
    subgraph "Backend Arguments"
        ARG_NONE["No argument<br/>(load_model default)"]
        ARG_FW["load_faster_whisper"]
        ARG_HF["load_hf_whisper"]
        ARG_MLX["load_mlx_whisper"]
    end
    
    subgraph "Test Execution Flow"
        LOAD_MODEL["Load model using<br/>specified backend"]
        RUN_TESTS["Execute backend-specific<br/>test cases"]
        ASSERT["Assertions on<br/>results/outputs"]
    end
    
    TEST_TRANS --> ARG_NONE
    TEST_ALIGN --> ARG_NONE
    TEST_REFINE --> ARG_NONE
    TEST_LOCATE --> ARG_NONE
    
    TEST_TRANS --> ARG_FW
    TEST_ALIGN --> ARG_FW
    TEST_REFINE --> ARG_FW
    
    TEST_TRANS --> ARG_HF
    TEST_ALIGN --> ARG_HF
    TEST_REFINE --> ARG_HF
    
    TEST_TRANS --> ARG_MLX
    TEST_ALIGN --> ARG_MLX
    TEST_REFINE --> ARG_MLX
    
    ARG_NONE --> LOAD_MODEL
    ARG_FW --> LOAD_MODEL
    ARG_HF --> LOAD_MODEL
    ARG_MLX --> LOAD_MODEL
    
    LOAD_MODEL --> RUN_TESTS
    RUN_TESTS --> ASSERT
    
    style TEST_TRANS fill:#fff4e1,stroke:#333,stroke-width:2px
    style TEST_LOCATE fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Test Suite Organization Diagram**

### Test Modules

1. **test_transcribe.py**: Tests core transcription functionality with different models and backends
2. **test_align.py**: Tests alignment operations (`align` and `align_words` methods)
3. **test_refine.py**: Tests timestamp refinement operations
4. **test_locate.py**: Tests word localization functionality (vanilla Whisper only)

Each test module accepts an optional backend loader function name as a command-line argument, enabling the same test logic to run against different backends:

```python
python test/test_transcribe.py                    # Tests vanilla Whisper
python test/test_transcribe.py load_faster_whisper  # Tests faster-whisper
python test/test_transcribe.py load_hf_whisper      # Tests Hugging Face
python test/test_transcribe.py load_mlx_whisper     # Tests MLX Whisper
```

**Sources:** [.github/workflows/test.yml:67-97]()

### Test Locate Example

The `test_locate.py` module provides a concrete example of test structure:

```mermaid
graph TB
    TEST_FUNC["test_locate(model_names)"]
    
    subgraph "Setup Phase"
        DETECT_DEVICE["Detect device<br/>(CUDA or CPU)"]
        AUDIO_PATH["audio_path = 'jfk.flac'"]
        LOAD_MODELS["Load models:<br/>['tiny', 'tiny.en']"]
    end
    
    subgraph "Test Mode 0"
        LOCATE_MODE0["model.locate()<br/>mode=0"]
        ASSERT_WORDS["Assert 'americans'<br/>in word list"]
    end
    
    subgraph "Test Mode 1"
        LOCATE_MODE1["model.locate()<br/>mode=1"]
        ASSERT_TEXT["Assert 'americans'<br/>in duration window text"]
    end
    
    TEST_FUNC --> DETECT_DEVICE
    DETECT_DEVICE --> AUDIO_PATH
    AUDIO_PATH --> LOAD_MODELS
    
    LOAD_MODELS --> LOCATE_MODE0
    LOCATE_MODE0 --> ASSERT_WORDS
    
    ASSERT_WORDS --> LOCATE_MODE1
    LOCATE_MODE1 --> ASSERT_TEXT
    
    style TEST_FUNC fill:#e1f5ff,stroke:#333,stroke-width:3px
```

**Test Locate Function Flow**

The test uses [test/test_locate.py:6-18]():
- Loads multiple models (`tiny` and `tiny.en`)
- Tests `model.locate()` with different modes
- Validates that specific words are found in the audio
- Uses assertions to verify expected behavior

**Sources:** [test/test_locate.py:1-26]()

---

## Running Tests Locally

To run the test suite locally, follow the installation and execution patterns used in the CI/CD workflow.

### Prerequisites

1. **FFmpeg**: Required for audio processing
   ```bash
   # Ubuntu/Debian
   sudo apt-get install ffmpeg
   
   # macOS
   brew install ffmpeg
   ```

2. **Python Environment**: Python 3.8 or higher

### Running Vanilla Whisper Tests

```bash
# Install base package with dependencies
pip install . torch

# Run all vanilla Whisper tests
python test/test_transcribe.py
python test/test_align.py
python test/test_refine.py
python test/test_locate.py
```

### Running Faster-Whisper Tests

```bash
# Install faster-whisper dependencies
pip install .["fw"]

# Run faster-whisper tests
python test/test_transcribe.py load_faster_whisper
python test/test_align.py load_faster_whisper
python test/test_refine.py load_faster_whisper
```

### Running Hugging Face Tests

```bash
# Install Hugging Face dependencies
pip install .["hf"]

# Run Hugging Face tests
python test/test_transcribe.py load_hf_whisper
python test/test_align.py load_hf_whisper
python test/test_refine.py load_hf_whisper
```

### Running MLX Tests (macOS only)

```bash
# Install MLX dependencies
pip install .["mlx"]

# Run MLX tests
python test/test_transcribe.py load_mlx_whisper
python test/test_align.py load_mlx_whisper
python test/test_refine.py load_mlx_whisper
```

**Sources:** [.github/workflows/test.yml:62-97]()

---

## Backend Testing Strategy

The CI/CD workflow employs a progressive testing strategy that validates each backend independently with appropriate dependencies.

```mermaid
graph TB
    subgraph "Test Execution Sequence"
        STAGE1["Stage 1: Vanilla Whisper"]
        STAGE2["Stage 2: Faster-Whisper"]
        STAGE3["Stage 3: Hugging Face"]
        STAGE4["Stage 4: MLX (separate job)"]
    end
    
    subgraph "Stage 1 Details"
        S1_INSTALL["pip install .<br/>numpy, torch"]
        S1_TRANS["test_transcribe.py"]
        S1_ALIGN["test_align.py"]
        S1_REFINE["test_refine.py"]
        S1_LOCATE["test_locate.py"]
    end
    
    subgraph "Stage 2 Details"
        S2_INSTALL["pip install .['fw']<br/>tokenizers"]
        S2_TRANS["test_transcribe.py<br/>load_faster_whisper"]
        S2_ALIGN["test_align.py<br/>load_faster_whisper"]
        S2_REFINE["test_refine.py<br/>load_faster_whisper"]
    end
    
    subgraph "Stage 3 Details"
        S3_INSTALL["pip install .['hf']<br/>transformers"]
        S3_TRANS["test_transcribe.py<br/>load_hf_whisper"]
        S3_ALIGN["test_align.py<br/>load_hf_whisper"]
        S3_REFINE["test_refine.py<br/>load_hf_whisper"]
    end
    
    subgraph "Stage 4 Details"
        S4_INSTALL["pip install .['mlx']"]
        S4_TRANS["test_transcribe.py<br/>load_mlx_whisper"]
        S4_ALIGN["test_align.py<br/>load_mlx_whisper"]
        S4_REFINE["test_refine.py<br/>load_mlx_whisper"]
    end
    
    STAGE1 --> S1_INSTALL
    S1_INSTALL --> S1_TRANS
    S1_TRANS --> S1_ALIGN
    S1_ALIGN --> S1_REFINE
    S1_REFINE --> S1_LOCATE
    
    S1_LOCATE --> STAGE2
    
    STAGE2 --> S2_INSTALL
    S2_INSTALL --> S2_TRANS
    S2_TRANS --> S2_ALIGN
    S2_ALIGN --> S2_REFINE
    
    S2_REFINE --> STAGE3
    
    STAGE3 --> S3_INSTALL
    S3_INSTALL --> S3_TRANS
    S3_TRANS --> S3_ALIGN
    S3_ALIGN --> S3_REFINE
    
    STAGE4 --> S4_INSTALL
    S4_INSTALL --> S4_TRANS
    S4_TRANS --> S4_ALIGN
    S4_ALIGN --> S4_REFINE
    
    style STAGE1 fill:#fff4e1,stroke:#333,stroke-width:2px
    style STAGE4 fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Backend Testing Execution Flow**

### Testing Coverage by Backend

| Backend | Transcribe | Align | Refine | Locate | Platform |
|---------|-----------|-------|--------|--------|----------|
| Vanilla Whisper | ✓ | ✓ | ✓ | ✓ | Ubuntu |
| Faster-Whisper | ✓ | ✓ | ✓ | ✗ | Ubuntu |
| Hugging Face | ✓ | ✓ | ✓ | ✗ | Ubuntu |
| MLX Whisper | ✓ | ✓ | ✓ | ✗ | macOS |

**Note**: The `locate` functionality is only tested with vanilla Whisper because it requires access to internal model structures not available in other backends.

### Backend-Specific Installation Commands

The workflow uses extras notation to install backend-specific dependencies:

- **Base package**: [.github/workflows/test.yml:66]() - Installs core stable-ts with vanilla Whisper support
- **Faster-Whisper**: [.github/workflows/test.yml:71]() - Adds `faster-whisper` and compatible `tokenizers`
- **Hugging Face**: [.github/workflows/test.yml:75]() - Adds `transformers` and dependencies
- **MLX**: [.github/workflows/test.yml:91]() - Adds `mlx-whisper` for Apple Silicon

**Sources:** [.github/workflows/test.yml:66-97]()

---

## Test Artifacts and Audio Files

All test modules use a common audio file for testing: `jfk.flac`, located in the `test/` directory. This file contains a short speech segment used to verify transcription accuracy, alignment quality, and refinement capabilities.

The test files are referenced as:
```python
audio_path = os.path.join(os.path.dirname(__file__), "jfk.flac")
```

This approach ensures tests can be run from any working directory while maintaining consistent test data.

**Sources:** [test/test_locate.py:8]()

---

## CI/CD Environment Configuration

### Conda Environment Setup

The `whisper-test` job uses Miniconda for environment management:

1. **Environment Creation**: [.github/workflows/test.yml:62]() sets up Miniconda with Python version from matrix
2. **FFmpeg Installation**: [.github/workflows/test.yml:63]() installs FFmpeg via conda
3. **Path Configuration**: [.github/workflows/test.yml:65]() adds conda environment to system PATH

### Python Environment Setup (MLX)

The `mlx-test` job uses native Python setup:

1. **Python Installation**: [.github/workflows/test.yml:84-87]() installs Python 3.12 via `setup-python`
2. **FFmpeg Installation**: [.github/workflows/test.yml:89]() installs FFmpeg via Homebrew
3. **MLX Dependencies**: [.github/workflows/test.yml:91]() installs Apple Silicon-optimized packages

**Sources:** [.github/workflows/test.yml:62-97]()

---

## Extending the Test Suite

To add new tests or test additional backends:

1. **Create test module**: Follow the pattern in existing test files
2. **Accept backend argument**: Allow optional backend loader function name as command-line argument
3. **Load models dynamically**: Use the provided backend function or default to `load_model`
4. **Add to workflow**: Update [.github/workflows/test.yml]() to include new test commands
5. **Document test coverage**: Ensure new functionality is documented in this wiki page

### Example Test Structure

```python
import sys
import stable_whisper

def test_new_feature(load_func_name='load_model'):
    # Dynamically load backend
    load_func = getattr(stable_whisper, load_func_name)
    model = load_func('tiny')
    
    # Run tests
    result = model.some_new_method(...)
    assert expected_condition
    
if __name__ == '__main__':
    backend = sys.argv[1] if len(sys.argv) > 1 else 'load_model'
    test_new_feature(backend)
```

**Sources:** [test/test_locate.py:1-26]()

---

# Page: Version History and Changelog

# Version History and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [stable_whisper/_version.py](stable_whisper/_version.py)

</details>



This page documents the version history of stable-ts, tracking major releases, feature additions, breaking changes, and the evolution of the codebase from version 2.0.0 to the current release. The changelog serves as a comprehensive record of all modifications, bug fixes, and enhancements made to the project over time.

For information about testing and CI/CD practices, see [Testing and CI/CD](#8.1). For development setup and contribution guidelines, refer to the main repository documentation.

## Purpose and Scope

This document covers:
- **Version numbering scheme** and how versions are tracked in the codebase
- **Major milestones** marking significant architectural changes or feature additions
- **Breaking changes** that require user code modifications
- **Feature evolution** showing how capabilities have been added over time
- **Changelog format** and how to interpret version entries
- **Version compatibility** between stable-ts and backend Whisper implementations

## Version Tracking in the Codebase

### Version Number Management

```mermaid
graph LR
    subgraph "Version Source"
        VERSION_FILE["stable_whisper/_version.py<br/>__version__ = '2.19.1'"]
    end
    
    subgraph "Documentation"
        CHANGELOG["CHANGELOG.md<br/>Detailed change records"]
        README["README.md<br/>References changelog"]
    end
    
    subgraph "Package Distribution"
        SETUP["setup.py<br/>Reads version from _version.py"]
        PYPI["PyPI Package<br/>Published with version"]
    end
    
    subgraph "Usage Points"
        IMPORT["import stable_whisper<br/>stable_whisper.__version__"]
        CLI["stable-ts --version"]
    end
    
    VERSION_FILE --> SETUP
    VERSION_FILE --> IMPORT
    SETUP --> PYPI
    CHANGELOG -.documents.-> VERSION_FILE
    VERSION_FILE -.displayed.-> CLI
    
    style VERSION_FILE fill:#ffe1e1,stroke:#333,stroke-width:2px
    style CHANGELOG fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Sources:** [stable_whisper/_version.py:1](), [CHANGELOG.md:1-607]()

The version number is maintained in a single source file [`stable_whisper/_version.py`]() which contains only the `__version__` variable. This follows Python packaging best practices and ensures consistency across the entire codebase.

### Changelog Structure

Each version entry in [`CHANGELOG.md`]() follows a consistent format:

```
## X.Y.Z
* type: description ([commit_hash](link))
* type: description ([commit_hash](link))
...
```

**Entry types:**
- `added` - New features, functions, or parameters
- `fixed` - Bug fixes and error corrections
- `changed` - Modifications to existing behavior
- `deprecated` - Features marked for future removal
- `removed` - Deleted features or dependencies
- `updated` - General improvements or documentation updates
- `refactored` - Code restructuring without behavior changes

**Sources:** [CHANGELOG.md:1-607]()

## Major Version Milestones

### Version 2.0.0 - Foundation Rewrite (Earliest Recorded)

**Title: Complete Architecture Redesign**

```mermaid
graph TB
    subgraph "2.0.0 Core Changes"
        RESULT["WhisperResult Class<br/>Structured data model"]
        VAD["Silero VAD Support<br/>Neural silence detection"]
        REGROUP["Regrouping Methods<br/>Flexible segment organization"]
        OUTPUTS["Enhanced Output Formats<br/>Segment/word-level SRT/VTT/ASS"]
        VIZ["visualize_suppression()<br/>Debugging visualization"]
    end
    
    subgraph "Technical Requirements"
        PY38["Python 3.8+ Required<br/>Up from 3.7+"]
    end
    
    RESULT --> REGROUP
    VAD --> RESULT
    RESULT --> OUTPUTS
    RESULT --> VIZ
    
    style RESULT fill:#ffe1e1,stroke:#333,stroke-width:3px
```

**Major Changes:**
- Introduced `result.WhisperResult` as the primary data structure for transcription results
- Added Silero VAD integration for neural network-based silence detection
- Implemented regrouping methods (`split_by_gap`, `split_by_punctuation`, `merge_by_gap`, etc.)
- Enhanced subtitle outputs with segment-level and word-level highlighting
- Improved word-level timestamp reliability
- Minimum Python version increased to 3.8

**Breaking Changes:**
- Complete API redesign - not backward compatible with 1.x
- New result format requiring code migration

**Sources:** [CHANGELOG.md:597-607]()

---

### Version 2.11.0 - Alignment System (November 2023)

**Title: Multi-Backend Support and Alignment**

```mermaid
graph TB
    subgraph "2.11.0 Key Features"
        ALIGN["align()<br/>Text-to-audio alignment"]
        FASTER["load_faster_whisper()<br/>CTranslate2 backend"]
        ADJUST["adjust_by_result()<br/>Minimize overlap"]
    end
    
    subgraph "Alignment Capabilities"
        TEXT["Plain Text Input"]
        RESULT["WhisperResult Input"]
        AUDIO["Audio Source"]
    end
    
    subgraph "Backend Support"
        VANILLA["Original Whisper"]
        FW["Faster-Whisper"]
    end
    
    TEXT --> ALIGN
    RESULT --> ALIGN
    AUDIO --> ALIGN
    
    ALIGN --> FASTER
    FASTER --> FW
    ALIGN -.uses.-> VANILLA
    
    style ALIGN fill:#ffe1e1,stroke:#333,stroke-width:3px
    style FASTER fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Major Changes:**
- `alignment.align()` - Align existing text transcripts with audio at word-level
- `load_faster_whisper()` - Support for faster-whisper backend using CTranslate2
- `adjust_by_result()` - Timestamp adjustment to minimize segment duration
- `encode_video_comparison()` - Enhanced to support multiple subtitle files
- Refactored compatibility warnings into `warn_compatibility_issues()`

**API Additions:**
- `alignment.align(model, audio, text, language, ...)`
- `load_faster_whisper(model_size_or_path, device, ...)`
- `WhisperResult.adjust_by_result(other_result, ...)`

**Sources:** [CHANGELOG.md:428-436]()

---

### Version 2.12.0 - Timestamp Refinement (December 2023)

**Title: Iterative Refinement System**

```mermaid
graph TB
    subgraph "2.12.0 Features"
        REFINE["refine()<br/>Iterative timestamp improvement"]
        CLI_ALIGN["--align CLI flag<br/>Command-line alignment"]
        CLI_REFINE["--refine CLI flag<br/>Command-line refinement"]
        WORD_ID["Word IDs<br/>segment_id and id tracking"]
    end
    
    subgraph "Refinement Process"
        EXISTING["Existing Timestamps"]
        MUTE["Audio Muting"]
        RETRANSCRIBE["Re-transcription"]
        COMPARE["Probability Comparison"]
        IMPROVED["Improved Timestamps"]
    end
    
    REFINE --> MUTE
    EXISTING --> MUTE
    MUTE --> RETRANSCRIBE
    RETRANSCRIBE --> COMPARE
    COMPARE --> IMPROVED
    
    CLI_REFINE -.triggers.-> REFINE
    WORD_ID -.enables.-> REFINE
    
    style REFINE fill:#ffe1e1,stroke:#333,stroke-width:3px
```

**Major Changes:**
- `alignment.refine()` - Iterative timestamp refinement by muting audio segments and monitoring probabilities
- CLI support for alignment (`--align`) and refinement (`--refine`, `--refine_option`)
- Added `segment_id` and `id` properties to `WordTiming` for tracking
- Progress bar descriptions for transcription operations

**Parameters:**
- `abs_dur_change`, `rel_dur_change` - Control duration change thresholds
- `abs_prob_decrease`, `rel_prob_decrease` - Control probability decrease thresholds
- `word_level` - Refine at word-level vs segment-level

**Sources:** [CHANGELOG.md:368-377]()

---

### Version 2.13.0 - Location System (January 2024)

**Title: Word Localization in Audio**

```mermaid
graph TB
    subgraph "2.13.0 Features"
        LOCATE["locate()<br/>Find words in audio"]
        UTILS["Utility Functions<br/>format_timestamp, make_safe, safe_print"]
        AUDIO_PREP["prep_audio()<br/>Unified preprocessing"]
        DEMUCS_REF["Demucs in refine()<br/>Optional denoising"]
    end
    
    subgraph "locate() Workflow"
        PATTERN["Regex Pattern"]
        AUDIO["Audio File"]
        LOCATE_FUNC["locate()"]
        MATCHES["SegmentMatch Results"]
    end
    
    PATTERN --> LOCATE_FUNC
    AUDIO --> LOCATE_FUNC
    LOCATE_FUNC --> MATCHES
    
    LOCATE -.implements.-> LOCATE_FUNC
    AUDIO_PREP -.preprocesses.-> AUDIO
    DEMUCS_REF -.enhances.-> LOCATE_FUNC
    
    style LOCATE fill:#ffe1e1,stroke:#333,stroke-width:3px
```

**Major Changes:**
- `alignment.locate()` - Find and timestamp specific words/phrases using regex patterns
- `utils.format_timestamp()`, `utils.make_safe()`, `utils.safe_print()` - Utility functions for output formatting
- `audio.prep_audio()` - Refactored audio preprocessing into unified function
- `Segment.to_display_str()` - Formatted display of segment information
- `demucs`, `demucs_options`, `only_voice_freq` added to `refine()`

**Breaking Changes:**
- `original_spit` renamed to `original_split` in `align()`
- Audio as `torch.Tensor` or `numpy.ndarray` always expected to be 16kHz
- Deprecated: `time_scale`, `input_sr`, `demucs_output`, `demucs_device`

**Sources:** [CHANGELOG.md:327-347]()

---

### Version 2.15.0 - Architecture Refactoring (March 2024)

**Title: Modular Audio and Silence Detection**

```mermaid
graph TB
    subgraph "2.15.0 Architecture"
        AUDIO_LOADER["AudioLoader Class<br/>Unified audio loading"]
        NSP["NonSpeechPredictor Class<br/>Silence detection"]
        DEFAULT["default.py<br/>Global defaults"]
    end
    
    subgraph "Refactored Structure"
        AUDIO_PKG["audio package<br/>audio.py → subpackage"]
        STAB_PKG["stabilization package<br/>stabilization.py → subpackage"]
        WWL_PKG["whisper_word_level package<br/>whisper_word_level.py → subpackage"]
    end
    
    subgraph "Input Handling"
        FILES["Audio Files"]
        URLS["URLs"]
        ARRAYS["numpy/torch arrays"]
        BYTES["Raw bytes"]
    end
    
    FILES --> AUDIO_LOADER
    URLS --> AUDIO_LOADER
    ARRAYS --> AUDIO_LOADER
    BYTES --> AUDIO_LOADER
    
    AUDIO_LOADER --> NSP
    NSP -.detects.-> STAB_PKG
    
    style AUDIO_LOADER fill:#ffe1e1,stroke:#333,stroke-width:3px
    style NSP fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Major Changes:**
- `AudioLoader` class - Centralized handling of all audio input types (files, URLs, arrays, tensors, bytes)
- `NonSpeechPredictor` class - Unified interface for VAD and non-VAD silence detection
- `default.py` - Global default state management
- Major refactoring: `audio.py`, `stabilization.py`, `whisper_word_level.py` converted to subpackages
- `stream` parameter - Process audio in 30-second chunks to reduce memory usage
- Progress bars for VAD and Demucs operations
- Dropped dependencies: `ffmpeg-python`, `more-itertools`, `transformers`

**Breaking Changes:**
- `demucs` and `demucs_options` replaced with `denoiser` and `denoiser_options`
- Changed default: `nonspeech_error` from 0.3 to 0.1
- Changed default: `nonspeech_skip` from 3.0 to 5.0 for `align()`
- Modified `use_word_position` behavior

**Sources:** [CHANGELOG.md:212-235]()

---

### Version 2.18.0 - Aligner and Refiner Classes (September 2024)

**Title: Unified Processing Architecture**

```mermaid
graph TB
    subgraph "2.18.0 Refactoring"
        NON_WHISPER["non_whisper subpackage<br/>non_whisper.py → package"]
        ALIGNER["Aligner Class<br/>non_whisper.alignment"]
        REFINER["Refiner Class<br/>non_whisper.refinement"]
        OPTIONS["options.py<br/>Configuration classes"]
    end
    
    subgraph "align() Refactored"
        ALIGN_OLD["align() function"]
        ALIGN_NEW["Uses Aligner internally"]
        
        ALIGN_OLD -.refactored.-> ALIGN_NEW
        ALIGN_NEW --> ALIGNER
    end
    
    subgraph "refine() Refactored"
        REFINE_OLD["refine() function"]
        REFINE_NEW["Uses Refiner internally"]
        
        REFINE_OLD -.refactored.-> REFINE_NEW
        REFINE_NEW --> REFINER
    end
    
    subgraph "Backend Compatibility"
        VANILLA_B["Original Whisper"]
        FASTER_B["Faster-Whisper"]
        HF_B["Hugging Face"]
    end
    
    ALIGNER -.supports.-> VANILLA_B
    ALIGNER -.supports.-> FASTER_B
    ALIGNER -.supports.-> HF_B
    REFINER -.supports.-> VANILLA_B
    REFINER -.supports.-> FASTER_B
    
    style ALIGNER fill:#ffe1e1,stroke:#333,stroke-width:3px
    style REFINER fill:#e1f5ff,stroke:#333,stroke-width:2px
    style NON_WHISPER fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Major Changes:**
- Refactored `non_whisper.py` into `non_whisper` subpackage with modules:
  - `alignment.py` - Contains `Aligner` class
  - `refinement.py` - Contains `Refiner` class
  - `transcribe.py` - Transcription logic for non-Whisper models
- `align()` and `align_words()` now use `non_whisper.alignment.Aligner`
- `refine()` now uses `non_whisper.refinement.Refiner`
- `options.py` - Centralized configuration option classes
- `refine()` added to Faster-Whisper model instances
- New methods: `adjust_gaps()`, `convert_to_segment_level()`, `custom_operation()`
- Deprecated `transcribe_stable()` for Faster-Whisper models, replaced with `transcribe()`

**Breaking Changes:**
- `transcribe_stable()` deprecated for faster-whisper backend
- Changed default regroup algorithm
- `even_split = True` no longer ignores locked words

**Sources:** [CHANGELOG.md:39-83]()

---

## Feature Evolution Timeline

**Title: Major Feature Additions by Version**

```mermaid
gantt
    title stable-ts Feature Evolution (v2.0.0 - v2.19.1)
    dateFormat YYYY-MM
    axisFormat %Y-%m
    
    section Core Data
    WhisperResult Class          :2023-01, 2023-12
    Segment/Word Operations      :2023-01, 2024-09
    
    section Backends
    Original Whisper             :2023-01, 2024-12
    Faster-Whisper               :2023-11, 2024-12
    Hugging Face                 :2023-10, 2024-12
    MLX-Whisper                  :2024-12, 2024-12
    
    section Alignment
    align() function             :2023-11, 2024-12
    align_words() function       :2024-09, 2024-12
    Aligner Class                :2024-09, 2024-12
    
    section Refinement
    refine() function            :2023-12, 2024-12
    Refiner Class                :2024-09, 2024-12
    
    section Audio Processing
    AudioLoader                  :2024-03, 2024-12
    NonSpeechPredictor           :2024-03, 2024-12
    Denoiser Support             :2023-01, 2024-12
    
    section Utilities
    locate() function            :2024-01, 2024-12
    Regrouping Methods           :2023-01, 2024-12
    Visualization                :2023-01, 2024-12
```

**Sources:** [CHANGELOG.md:1-607]()

---

## Breaking Changes Summary

### Major Breaking Changes by Version

| Version | Breaking Change | Migration Required |
|---------|----------------|-------------------|
| 2.0.0 | Complete API redesign | Full code rewrite from 1.x |
| 2.0.0 | Python 3.8+ required | Environment upgrade |
| 2.13.0 | Audio tensors must be 16kHz | Ensure proper sampling rate |
| 2.13.0 | `original_spit` → `original_split` | Rename parameter |
| 2.13.0 | Deprecated: `time_scale`, `input_sr`, `demucs_output`, `demucs_device` | Remove or replace parameters |
| 2.15.0 | `demucs`/`demucs_options` → `denoiser`/`denoiser_options` | Rename parameters |
| 2.15.0 | Dropped: `ffmpeg-python`, `more-itertools`, `transformers` deps | Dependencies no longer required |
| 2.16.0 | Deprecated: `suppress_attention`, `ts_num`, `ts_noise` | Remove parameters |
| 2.18.0 | `transcribe_stable()` deprecated for Faster-Whisper | Use `transcribe()` instead |

**Sources:** [CHANGELOG.md:1-607]()

---

## Deprecation Timeline

**Title: Deprecated Features and Replacements**

```mermaid
graph LR
    subgraph "Deprecated in 2.13.0"
        TS["time_scale"]
        ISR["input_sr"]
        DO["demucs_output"]
        DD["demucs_device"]
    end
    
    subgraph "Deprecated in 2.15.0"
        DEM["demucs parameter"]
        DOPT["demucs_options"]
    end
    
    subgraph "Deprecated in 2.15.7"
        UPD_SEG["update_seg_with_words()"]
        UPD_ALL["update_all_segs_with_words()"]
        ROUND["WordTiming.round_all_timestamps()"]
    end
    
    subgraph "Deprecated in 2.16.0"
        SA["suppress_attention"]
        TSN["ts_num"]
        TSNOISE["ts_noise"]
    end
    
    subgraph "Deprecated in 2.17.4"
        VO["vad_onnx"]
    end
    
    subgraph "Deprecated in 2.18.0"
        TS_FW["transcribe_stable()<br/>for Faster-Whisper"]
    end
    
    subgraph "Replacements"
        DENOISE["denoiser/denoiser_options"]
        PROPS["Segment properties"]
        ROUND_INIT["round_ts=True at init"]
        EXTRA["extra_models parameter"]
        VAD_DICT["vad as dict"]
        TRANS["transcribe()"]
    end
    
    DEM --> DENOISE
    DOPT --> DENOISE
    UPD_SEG --> PROPS
    UPD_ALL --> PROPS
    ROUND --> ROUND_INIT
    SA --> EXTRA
    VO --> VAD_DICT
    TS_FW --> TRANS
    
    style DENOISE fill:#ffe1e1,stroke:#333,stroke-width:2px
    style TRANS fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Sources:** [CHANGELOG.md:1-607]()

---

## Recent Developments (2.18.x - 2.19.x)

### Version 2.19.0 (Latest Minor)

**Key Features:**
- **Hugging Face Alignment/Refinement Support** - Extended `align()` and `refine()` to work with Hugging Face Transformers models
- **Bug Fixes:**
  - `fill_in_gaps()` functionality restored
  - `align()` no longer fails to skip audio segments without speech
  - `denoiser="demucs"` + `suppress_silence=False` PyTorch conversion error fixed
  - `refine()` handles missing word tokens/probabilities in input results

**Improvements:**
- Hugging Face transcription always returns language information
- Better compatibility with old PyTorch versions for HF models
- Warning on BetterTransformer conversion failure

**Sources:** [CHANGELOG.md:11-21]()

---

### Version 2.19.1 (Current)

**Key Features:**
- **MLX-Whisper Support** - Added integration for Apple Silicon optimized Whisper via `load_mlx_whisper()`
- **BatchedInferencePipeline Support** - Compatibility with `faster_whisper.BatchedInferencePipeline` for parallel processing
- **Bug Fix:** Fixed repetition of failed alignment words

**Updates:**
- Whisper updated to 20250625 commit
- HuggingFace Transformers pinned to <=4.47.1

**Sources:** [CHANGELOG.md:3-9](), [stable_whisper/_version.py:1]()

---

## Version Compatibility Matrix

### Backend Model Compatibility

| stable-ts Version | Original Whisper | Faster-Whisper | Hugging Face | MLX-Whisper |
|-------------------|-----------------|----------------|--------------|-------------|
| 2.0.x - 2.10.x | ✓ (v20230314+) | ✗ | ✗ | ✗ |
| 2.11.x - 2.14.x | ✓ | ✓ (basic) | ✗ | ✗ |
| 2.15.x - 2.17.x | ✓ | ✓ | ✓ (transcribe only) | ✗ |
| 2.18.x | ✓ | ✓ (refine added) | ✓ (transcribe only) | ✗ |
| 2.19.0 | ✓ | ✓ | ✓ (align/refine added) | ✗ |
| 2.19.1 (current) | ✓ (≤20240930) | ✓ | ✓ (≤4.47.1) | ✓ |

**Legend:**
- ✓ = Supported with full features
- ✓ (basic) = Supported with limited features
- ✓ (transcribe only) = Only transcription supported
- ✗ = Not supported

**Sources:** [CHANGELOG.md:1-607]()

---

## Understanding Changelog Entries

### Commit Reference Format

Each changelog entry links to a specific git commit using this format:

```
* description ([commit_hash](https://github.com/jianfch/stable-ts/commit/full_hash))
```

For example:
```
* fixed `align()` failing skip audio segment without speech ([cc2d6bf](https://github.com/jianfch/stable-ts/commit/cc2d6bf088e2b09b7be7337e83246289f34c0318))
```

This allows tracing each change back to the exact code modification.

**Sources:** [CHANGELOG.md:1-607]()

---

### Common Entry Patterns

**Title: Changelog Entry Type Patterns**

```mermaid
graph TB
    subgraph "Entry Types"
        ADDED["added X to Y<br/>New functionality"]
        FIXED["fixed X<br/>Bug correction"]
        CHANGED["changed X to Y<br/>Behavior modification"]
        UPDATED["updated X<br/>Improvement"]
        DEPRECATED["deprecated X<br/>Marked for removal"]
        REMOVED["removed X<br/>Feature deletion"]
        REFACTORED["refactored X<br/>Code restructure"]
    end
    
    subgraph "Target Components"
        FUNCTIONS["Functions"]
        CLASSES["Classes"]
        PARAMS["Parameters"]
        DOCS["Documentation"]
        DEPS["Dependencies"]
    end
    
    ADDED --> FUNCTIONS
    ADDED --> CLASSES
    ADDED --> PARAMS
    FIXED --> FUNCTIONS
    FIXED --> CLASSES
    CHANGED --> PARAMS
    CHANGED --> FUNCTIONS
    UPDATED --> DOCS
    DEPRECATED --> PARAMS
    REMOVED --> DEPS
    REFACTORED --> CLASSES
```

**Example Patterns:**

1. **Feature Addition:**
   ```
   * added `function_name()` to `module.Class` ([hash](link))
   ```

2. **Bug Fix:**
   ```
   * fixed `function_name()` [issue_description] ([hash](link))
   ```

3. **Breaking Change:**
   ```
   * changed default to `param=value` for `function_name()` ([hash](link))
   * deprecated and replaced `old_name` with `new_name` ([hash](link))
   ```

4. **Documentation:**
   ```
   * updated `README.md` ([hash](link))
   * updated docstrings ([hash](link))
   ```

**Sources:** [CHANGELOG.md:1-607]()

---

## Semantic Versioning Pattern

stable-ts follows a **modified semantic versioning** scheme:

```
Major.Minor.Patch
  2  . 19  . 1
```

**Version Number Meanings:**

- **Major (2.x.x)** - Breaking API changes, major architectural rewrites
  - Example: 1.x → 2.0.0 (complete rewrite)
  
- **Minor (x.Y.x)** - New features, backend additions, significant enhancements
  - Examples: 2.11.0 (alignment), 2.15.0 (AudioLoader), 2.18.0 (Aligner class)
  
- **Patch (x.x.Z)** - Bug fixes, minor improvements, documentation updates
  - Examples: 2.19.1 (bug fix), 2.17.5 (compatibility update)

**Release Frequency:**
- Patch versions: Released as needed for bug fixes (can be frequent)
- Minor versions: Every 1-2 months with new features
- Major versions: Rare, only for breaking redesigns

**Sources:** [CHANGELOG.md:1-607](), [stable_whisper/_version.py:1]()

---

## Version-Specific Migration Guides

### Migrating to 2.x from 1.x

The 2.0.0 release was a complete rewrite. Key changes:

**Data Structure:**
- Old: Dictionary-based results
- New: `WhisperResult`, `Segment`, `WordTiming` classes

**Word Timestamps:**
- Old: Experimental flag
- New: Default behavior with improved reliability

**Regrouping:**
- Old: Limited post-processing
- New: Rich regrouping API (`split_by_*`, `merge_by_*`)

**Silence Detection:**
- Old: Basic audio-level detection
- New: Silero VAD support + enhanced non-VAD methods

**Sources:** [CHANGELOG.md:597-607]()

---

### Migrating to 2.15.0 (AudioLoader/NonSpeechPredictor)

**Parameter Renames:**
```python
# Old (< 2.15.0)
transcribe(audio, demucs=True, demucs_options={'device': 'cuda'})

# New (>= 2.15.0)
transcribe(audio, denoiser='demucs', denoiser_options={'device': 'cuda'})
```

**Removed Parameters:**
- `time_scale` - No longer needed
- `input_sr` - Automatically handled
- `demucs_output` - Internal management
- `demucs_device` - Use `denoiser_options={'device': 'cuda'}`

**New Features:**
- `stream=True` - Process audio in chunks
- `failure_threshold` - Control alignment retry behavior

**Sources:** [CHANGELOG.md:212-235]()

---

### Migrating to 2.18.0 (Aligner/Refiner Classes)

**Faster-Whisper Transcription:**
```python
# Old (< 2.18.0)
result = model.transcribe_stable(audio)

# New (>= 2.18.0)
result = model.transcribe(audio)  # transcribe_stable deprecated
```

**Internal Architecture:**
- `align()` now uses `non_whisper.alignment.Aligner` internally
- `refine()` now uses `non_whisper.refinement.Refiner` internally
- No breaking changes to user-facing API
- Enhanced support for Faster-Whisper in both functions

**Sources:** [CHANGELOG.md:39-83]()

---

## Future Compatibility Notes

### Whisper Version Requirements

stable-ts is tested against specific versions of the original Whisper:

- **2.17.x and earlier:** Compatible with Whisper v20230314 - v20230918
- **2.18.x - 2.19.0:** Compatible with Whisper v20230314 - v20240930
- **2.19.1 (current):** Updated to Whisper 20250625

**Version Checking:**

The codebase includes compatibility checks in `whisper_compatibility.py` that warn users if their installed Whisper version may have compatibility issues:

```python
# Automatic version compatibility warning
warn_compatibility_issues()
```

**Sources:** [CHANGELOG.md:8-9](), [CHANGELOG.md:88-91]()

---

### Planned Deprecations

Based on changelog patterns, these features are marked deprecated and may be removed in future major versions:

1. **Already Deprecated (will be removed):**
   - `transcribe_stable()` for Faster-Whisper models
   - `suppress_attention` parameter
   - `ts_num`, `ts_noise` parameters
   - `vad_onnx` parameter
   - Various segment update methods replaced by properties

2. **Stability Guarantees:**
   - Core API (`transcribe`, `align`, `refine`) - Stable
   - `WhisperResult` structure - Stable
   - Regrouping methods - Stable
   - Output formats (SRT, VTT, ASS, JSON) - Stable

**Sources:** [CHANGELOG.md:1-607]()

---

## Accessing Version Information Programmatically

### In Python Code

```python
import stable_whisper

# Get version string
version = stable_whisper.__version__
print(f"stable-ts version: {version}")

# Example: Check minimum version
from packaging import version as pkg_version

min_version = "2.18.0"
current_version = stable_whisper.__version__

if pkg_version.parse(current_version) >= pkg_version.parse(min_version):
    # Use new features
    result = model.align(audio, text, language='en')
else:
    # Fallback behavior
    print(f"Please upgrade to stable-ts >= {min_version}")
```

**Sources:** [stable_whisper/_version.py:1]()

---

### Via Command Line

```bash
# Check installed version
stable-ts --version

# Or
python -c "import stable_whisper; print(stable_whisper.__version__)"
```

---

## Summary of Version Progression

**Title: Feature Accumulation Over Versions**

```mermaid
graph LR
    subgraph "v2.0.x"
        R1["WhisperResult"]
        V1["VAD Support"]
        RG1["Regrouping"]
    end
    
    subgraph "v2.11.x"
        R1 --> R2["+ align()"]
        V1 --> V2["+ Faster-Whisper"]
    end
    
    subgraph "v2.12.x"
        R2 --> R3["+ refine()"]
    end
    
    subgraph "v2.13.x"
        R3 --> R4["+ locate()"]
    end
    
    subgraph "v2.15.x"
        R4 --> R5["+ AudioLoader"]
        V2 --> V3["+ NonSpeechPredictor"]
    end
    
    subgraph "v2.18.x"
        R5 --> R6["+ Aligner Class"]
        R6 --> R7["+ Refiner Class"]
    end
    
    subgraph "v2.19.x"
        V3 --> V4["+ HF align/refine"]
        V4 --> V5["+ MLX-Whisper"]
    end
    
    style R1 fill:#ffe1e1,stroke:#333,stroke-width:2px
    style R7 fill:#ffe1e1,stroke:#333,stroke-width:2px
    style V5 fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Key Observations:**

1. **Incremental Enhancement** - Each version builds on previous capabilities
2. **Backend Expansion** - Growing support for more Whisper implementations
3. **Modularization** - Trend toward class-based architecture (AudioLoader, Aligner, Refiner)
4. **Stability** - Core APIs remain consistent despite internal refactoring
5. **Feature Richness** - Continuous addition of utilities (locate, regrouping, editing)

**Sources:** [CHANGELOG.md:1-607]()