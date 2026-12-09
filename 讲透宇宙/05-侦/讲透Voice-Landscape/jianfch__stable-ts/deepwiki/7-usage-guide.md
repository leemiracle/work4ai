<!-- source: DeepWiki mcp.deepwiki.com · repo jianfch/stable-ts · page 7 Usage Guide · fetched 2026-12-09 -->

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

