<!-- source: DeepWiki mcp.deepwiki.com · repo jianfch/stable-ts · page 2 Core Concepts and Data Structures · fetched 2026-12-09 -->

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

