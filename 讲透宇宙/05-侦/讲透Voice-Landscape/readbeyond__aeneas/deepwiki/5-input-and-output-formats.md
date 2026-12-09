<!-- source: DeepWiki mcp.deepwiki.com · repo readbeyond/aeneas · page 5 Input and Output Formats · fetched 2026-12-09 -->

# Input and Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)
- [aeneas/diagnostics.py](aeneas/diagnostics.py)
- [aeneas/tools/execute_task.py](aeneas/tools/execute_task.py)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/libtutorial.rst](docs/source/libtutorial.rst)
- [setupmeta.py](setupmeta.py)

</details>



This document describes the various input and output formats supported by aeneas, how they are specified in task configurations, and how they are processed internally. For information about configuring tasks with these formats, see [Task and Task Configuration](#2.1). For details on audio processing, see [Audio Processing](#3.2).

## Audio Input Formats

Aeneas leverages FFmpeg to support a wide range of audio input formats. Any audio format that can be processed by FFmpeg can be used with aeneas.

| Format | Extensions | Description |
|--------|------------|-------------|
| MP3 | .mp3 | MPEG-1/2 Audio Layer III |
| WAVE | .wav | Waveform Audio File Format |
| OGG | .ogg | Ogg Vorbis |
| FLAC | .flac | Free Lossless Audio Codec |
| AAC | .aac, .m4a | Advanced Audio Coding |
| MP4 | .mp4 | MPEG-4 Part 14 |

The audio file processing workflow is as follows:

1. The input audio file is converted to a monaural (single channel) WAVE file
2. The audio is resampled to the appropriate sample rate (default: 16000 Hz)
3. Audio samples are extracted for MFCC computation

Sources: [aeneas/ffmpegwrapper.py](), [aeneas/ffprobewrapper.py](), [aeneas/audiofile.py]()

## Text Input Formats

Aeneas supports several text input formats to accommodate different use cases. The text format is specified using the `is_text_type` parameter in the task configuration.

| Format | Value | Description |
|--------|-------|-------------|
| Plain | `plain` | Simple text files with one fragment per line |
| Parsed | `parsed` | Text files with ID and text separated by a delimiter |
| Subtitles | `subtitles` | Text files supporting multi-line fragments |
| Unparsed XML | `unparsed` | XML/XHTML files where fragments are identified by element attributes |
| Multilevel Plain | `mplain` | Plain text with multiple levels of hierarchy |
| Multilevel Unparsed | `munparsed` | XML/XHTML with multiple levels of hierarchy |

### Plain Text Format

One text fragment per line:

```
First fragment
Second fragment
Third fragment
```

### Parsed Format

ID and text separated by a delimiter (default: `|`):

```
f001|First fragment
f002|Second fragment
f003|Third fragment
```

### Subtitles Format

Text fragments that can span multiple lines, separated by blank lines:

```
First fragment
that spans
multiple lines

Second fragment
```

### Unparsed XML Format

XML/XHTML files where fragments are identified by `id` or `class` attributes:

```xml
<div id="f001">First fragment</div>
<div id="f002">Second fragment</div>
<div id="f003">Third fragment</div>
```

For unparsed XML, additional parameters can be used:
- `is_text_unparsed_id_regex`: Regular expression to match `id` attributes
- `is_text_unparsed_id_sort`: How to sort IDs (`lexicographic`, `numeric`, `unsorted`)
- `is_text_unparsed_class_regex`: Regular expression to match `class` attributes

### Multilevel Formats

Multilevel formats allow for hierarchical text structures, such as chapters, paragraphs, sentences, and words:

**Multilevel Plain** (`mplain`):
```
# Level 1 Fragment
## Level 2 Fragment 1
### Level 3 Fragment 1
### Level 3 Fragment 2
## Level 2 Fragment 2
```

**Multilevel Unparsed** (`munparsed`):
```xml
<div id="p001">
  <div id="p001s001">
    <span id="p001s001w001">Word</span>
    <span id="p001s001w002">by</span>
    <span id="p001s001w003">word</span>
  </div>
</div>
```

For multilevel unparsed XML, you specify regex patterns for each level:
- `is_text_munparsed_l1_id_regex`: Regex for level 1 IDs
- `is_text_munparsed_l2_id_regex`: Regex for level 2 IDs
- `is_text_munparsed_l3_id_regex`: Regex for level 3 IDs

Sources: [aeneas/textfile.py](), [aeneas/tools/execute_task.py:200-230]()

## Output Formats (Sync Maps)

Aeneas can generate synchronization maps in numerous formats suited for different applications. The output format is specified using the `os_task_file_format` parameter in the task configuration.

### Format Categories

#### Research Formats
- **Audacity Labels**:
  - `AUD`: Basic Audacity label format
  - `AUDH`: Human-readable Audacity label format
  - `AUDM`: Machine-readable Audacity label format
- **ELAN (`EAF`)**: For use with ELAN linguistic analysis software
- **TextGrid (`TEXTGRID`, `TEXTGRID_SHORT`)**: For use with Praat phonetic analysis software

#### Digital Publishing Formats
- **SMIL**:
  - `SMIL`, `SMILH`: Human-readable SMIL for EPUB 3 Media Overlays
  - `SMILM`: Machine-readable SMIL

#### Closed Captioning Formats
- **SubRip (`SRT`)**: Common subtitle format
- **SubViewer**: 
  - `SBV`: SubViewer format with newline (used by YouTube)
  - `SUB`: SubViewer format with `[br]`
- **TTML/DFXP**: Timed Text Markup Language
- **WebVTT (`VTT`)**: Web Video Text Tracks format

#### Web Formats
- **JSON**: For web applications and APIs

#### General Processing Formats
- **CSV/TSV/SSV**: 
  - `CSV`, `CSVH`: Comma-Separated Values (machine/human readable)
  - `TSV`, `TSVH`: Tab-Separated Values
  - `SSV`, `SSVH`: Space-Separated Values
- **TXT**, `TXTH`: Basic text format
- **XML**, `XML_LEGACY`: Extensible Markup Language

Each format has different settings and requirements, which can be specified through additional parameters:

- `os_task_file_smil_audio_ref`: Audio file reference for SMIL output
- `os_task_file_smil_page_ref`: Page reference for SMIL output
- `os_task_file_eaf_audio_ref`: Audio file URI for EAF output

Sources: [aeneas/syncmap/__init__.py](), [aeneas/syncmap/format.py]()

## Format Handling in aeneas

### Input and Output Processing Flow

```mermaid
graph TD
    InputAudio["Input Audio File"] --> FFmpeg["FFmpeg/FFprobe"]
    FFmpeg --> WAVFile["Mono WAVE File"]
    WAVFile --> AudioFileMFCC["AudioFileMFCC"]
    
    InputText["Input Text File"] --> TextFile["TextFile Parser"]
    TextFile --> TextFragments["Text Fragments Tree"]
    
    TextFragments --> TTSEngine["TTS Engine"]
    TTSEngine --> SynthAudio["Synthesized Audio"]
    SynthAudio --> SynthMFCC["Synthesized Audio MFCC"]
    
    AudioFileMFCC --> DTWAligner["DTWAligner"]
    SynthMFCC --> DTWAligner
    DTWAligner --> RawAlignment["Raw Alignment"]
    RawAlignment --> ABA["AdjustBoundaryAlgorithm"]
    ABA --> SyncMap["SyncMap Object"]
    
    SyncMap --> FormatSelection["Format Selection"]
    FormatSelection --> SyncMapWriter["SyncMap Writer"]
    SyncMapWriter --> OutputFile["Output Sync Map File"]
```

Sources: [aeneas/executetask.py](), [aeneas/task.py]()

### Format-Related Class Structure

```mermaid
classDiagram
    class TextFileFormat {
        +PLAIN
        +PARSED
        +SUBTITLES
        +UNPARSED
        +MPLAIN
        +MUNPARSED
        +ALLOWED_VALUES
    }
    
    class SyncMapFormat {
        +AUD
        +CSV
        +JSON
        +SMIL
        +SRT
        +TEXTGRID
        +VTT
        +ALLOWED_VALUES
    }
    
    class TextFile {
        +file_path
        +file_format
        +fragments_tree
        +read()
        +write()
        +add_fragment()
    }
    
    class TextFragment {
        +identifier
        +language
        +text
        +filtered_text
    }
    
    class SyncMap {
        +fragments_tree
        +output_format
        +read()
        +write()
        +output_html_for_tuning()
    }
    
    class SyncMapFragment {
        +identifier
        +begin
        +end
        +text
        +children
    }
    
    class Task {
        +text_file
        +sync_map
        +configuration
        +output_sync_map_file()
    }
    
    class Tree {
        +value
        +children
        +add_child()
        +get_subtree()
        +vleaves()
    }
    
    TextFile --> TextFileFormat
    SyncMap --> SyncMapFormat
    Task --> TextFile
    Task --> SyncMap
    TextFile --> Tree
    SyncMap --> Tree
    Tree --> TextFragment
    Tree --> SyncMapFragment
```

Sources: [aeneas/textfile.py](), [aeneas/syncmap/__init__.py](), [aeneas/tree.py]()

### Format Specification Parameters

Formats are specified in the task configuration using parameters. Here are the key parameters related to input and output formats:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `is_text_type` | Input text format | `plain`, `unparsed`, `mplain` |
| `os_task_file_format` | Output sync map format | `json`, `smil`, `srt` |
| `is_text_unparsed_id_regex` | Regex pattern for IDs in unparsed XML | `f[0-9]+` |
| `is_text_unparsed_id_sort` | How to sort extracted IDs | `numeric` |
| `is_text_unparsed_class_regex` | Regex pattern for class attributes | `fragment` |
| `os_task_file_smil_audio_ref` | Audio file reference for SMIL output | `audio.mp3` |
| `os_task_file_smil_page_ref` | Page reference for SMIL output | `page.xhtml` |
| `os_task_file_head_tail_format` | Format for head/tail fragments | `stretch` |
| `os_task_file_levels` | Levels to include in multilevel output | `123` |

Sources: [aeneas/task.py](), [aeneas/tools/execute_task.py:300-350]()

## Internal Format Representation

Internally, aeneas represents both text and sync map data using tree structures:

1. **Text representation**: The `TextFile` class contains a tree of `TextFragment` objects
2. **Sync map representation**: The `SyncMap` class contains a tree of `SyncMapFragment` objects

Both structures use the `Tree` class to represent hierarchical relationships, especially important for multilevel formats.

### Tree Structure for Multilevel Content

```mermaid
graph TD
    Root["Root (virtual)"] --> Level1A["Level 1 Fragment 1"]
    Root --> Level1B["Level 1 Fragment 2"]
    
    Level1A --> Level2A["Level 2 Fragment 1"]
    Level1A --> Level2B["Level 2 Fragment 2"]
    
    Level2A --> Level3A["Level 3 Fragment 1"]
    Level2A --> Level3B["Level 3 Fragment 2"]
```

Sources: [aeneas/tree.py](), [aeneas/textfile.py](), [aeneas/syncmap/__init__.py]()

## Multilevel Format Processing

For multilevel formats, aeneas can:
1. Process alignment at each level separately
2. Propagate timing information from higher to lower levels
3. Output sync maps for specific levels or all levels

This capability is especially useful for word-level alignment or creating sync maps with different granularities. The `os_task_file_levels` parameter controls which levels are included in the output sync map.

For example:
- `os_task_file_levels=1`: Include only level 1 fragments
- `os_task_file_levels=123`: Include all three levels
- `os_task_file_levels=13`: Include only levels 1 and 3

The multilevel processing flow is as follows:

```mermaid
graph TD
    InputText["Multilevel Text"] --> ParseText["Parse Text"]
    ParseText --> L1["Level 1 Fragments"]
    ParseText --> L2["Level 2 Fragments"]
    ParseText --> L3["Level 3 Fragments"]
    
    InputAudio["Audio File"] --> L1Process["Level 1 Processing"]
    L1 --> L1Process
    L1Process --> L1Align["Level 1 Alignment"]
    
    L1Align --> L2Process["Level 2 Processing"]
    L2 --> L2Process
    L2Process --> L2Align["Level 2 Alignment"]
    
    L2Align --> L3Process["Level 3 Processing"]
    L3 --> L3Process
    L3Process --> L3Align["Level 3 Alignment"]
    
    L1Align --> LevelSelection["Level Selection\n(os_task_file_levels)"]
    L2Align --> LevelSelection
    L3Align --> LevelSelection
    
    LevelSelection --> OutputSyncMap["Output Sync Map"]
```

Sources: [aeneas/executetask.py](), [aeneas/tools/execute_task.py:143-170]()

## Example Usage

Here's an example of specifying input and output formats in a task configuration:

```python
from aeneas.task import Task

# Plain text input, JSON output
config_string = "task_language=eng|is_text_type=plain|os_task_file_format=json"
task = Task(config_string=config_string)
task.audio_file_path_absolute = "/path/to/audio.mp3"
task.text_file_path_absolute = "/path/to/text.txt"
task.sync_map_file_path_absolute = "/path/to/output.json"
```

Using the command line tool:

```bash
python -m aeneas.tools.execute_task \
    audio.mp3 \
    text.txt \
    "task_language=eng|is_text_type=plain|os_task_file_format=json" \
    output.json
```

For more complex cases like unparsed XML input with SMIL output:

```python
config_string = (
    "task_language=eng|"
    "is_text_type=unparsed|"
    "is_text_unparsed_id_regex=f[0-9]+|"
    "is_text_unparsed_id_sort=numeric|"
    "os_task_file_format=smil|"
    "os_task_file_smil_audio_ref=audio.mp3|"
    "os_task_file_smil_page_ref=page.xhtml"
)
```

Sources: [aeneas/tools/execute_task.py:143-186](), [aeneas/tools/execute_task.py:300-350]()

---

