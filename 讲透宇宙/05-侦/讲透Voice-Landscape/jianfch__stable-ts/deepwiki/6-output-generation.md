<!-- source: DeepWiki mcp.deepwiki.com · repo jianfch/stable-ts · page 6 Output Generation · fetched 2026-12-09 -->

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

