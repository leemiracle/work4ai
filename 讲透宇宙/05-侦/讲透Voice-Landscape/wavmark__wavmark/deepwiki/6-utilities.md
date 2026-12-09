<!-- source: DeepWiki mcp.deepwiki.com · repo wavmark/wavmark · page 6 Utilities · fetched 2026-12-09 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/utils/file_reader.py](src/wavmark/utils/file_reader.py)
- [src/wavmark/utils/my_parser.py](src/wavmark/utils/my_parser.py)

</details>



## Purpose and Scope

This document covers the utility modules in the WavMark codebase that provide supporting functionality for audio processing, file handling, and development tools. These utilities are located in `src/wavmark/utils/` and serve as foundational components for the main watermarking system.

For information about the core watermarking algorithms that use these utilities, see [Watermarking Process](#5). For details about the main API functions, see [API Reference](#3).

## Overview

The utilities module provides two main categories of functionality:

| Category | Module | Primary Purpose |
|----------|--------|----------------|
| Audio Processing | `file_reader.py` | Audio file I/O, format conversion, preprocessing |
| Development Tools | `my_parser.py` | Command-line argument parsing, configuration management |

These utilities handle the low-level operations that support the neural network-based watermarking pipeline, including audio format standardization and development workflow tools.

## Audio Processing Utilities

### File Format Support and Preprocessing

The `file_reader` module provides comprehensive audio file handling capabilities, supporting multiple formats and ensuring consistent preprocessing for the watermarking pipeline.

#### Audio File Reading Pipeline

```mermaid
flowchart TD
    INPUT["Audio File<br/>(MP3/WAV/FLAC)"] --> CHECK["is_wav_file()"]
    CHECK --> LOAD["Audio Loading"]
    
    subgraph LOAD_PROCESS["Loading Process"]
        MP3["MP3 Files"] --> LIBROSA["librosa.load()"]
        WAV["WAV/FLAC Files"] --> SOUNDFILE["soundfile.read()"]
    end
    
    LOAD --> CHANNEL["Channel Processing"]
    
    subgraph CHANNEL_PROCESS["Channel Processing"]
        MULTI["Multi-channel"] --> MONO["Extract First Channel"]
        SINGLE["Single-channel"] --> KEEP["Keep As-is"]
    end
    
    CHANNEL --> RESAMPLE["Sample Rate Check"]
    
    subgraph RESAMPLE_PROCESS["Resampling"]
        ORIG_SR["Original SR"] --> TARGET_SR["Target SR (16kHz)"]
        TARGET_SR --> RESAMPY["resampy.resample()"]
    end
    
    RESAMPLE --> DURATION["Duration Processing"]
    
    subgraph DURATION_PROCESS["Duration Adjustment"]
        SHORT["Too Short"] --> REPEAT["np.repeat()"]
        LONG["Too Long"] --> TRUNCATE["Truncate"]
        EXACT["Exact Length"] --> PASS["Pass Through"]
    end
    
    DURATION --> OUTPUT["Standardized Audio<br/>(16kHz, Mono)"]
```

**Sources:** [src/wavmark/utils/file_reader.py:1-67]()

#### Key Functions and Parameters

The `read_as_single_channel_16k` function serves as the primary entry point for audio preprocessing:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `audio_file` | str | Path to input audio file |
| `def_sr` | int | Target sample rate (default: 16000) |
| `verbose` | bool | Enable processing warnings |
| `aim_second` | int | Target duration in seconds |

**Sources:** [src/wavmark/utils/file_reader.py:13-52]()

### Audio Format Compatibility

The system handles different audio formats through format-specific loading strategies:

```mermaid
graph LR
    subgraph INPUT_FORMATS["Input Formats"]
        MP3["MP3 Files"]
        WAV["WAV Files"] 
        FLAC["FLAC Files"]
    end
    
    subgraph LOADERS["Format Loaders"]
        LIBROSA_LOADER["librosa.load()"]
        SOUNDFILE_LOADER["soundfile.read()"]
    end
    
    subgraph PROCESSORS["Audio Processors"]
        RESAMPY_PROC["resampy.resample()"]
        CHANNEL_PROC["Channel Extraction"]
        DURATION_PROC["Duration Control"]
    end
    
    subgraph OUTPUT["Standardized Output"]
        MONO_16K["16kHz Mono Audio"]
        METADATA["SR, Duration Info"]
    end
    
    MP3 --> LIBROSA_LOADER
    WAV --> SOUNDFILE_LOADER
    FLAC --> SOUNDFILE_LOADER
    
    LIBROSA_LOADER --> RESAMPY_PROC
    SOUNDFILE_LOADER --> RESAMPY_PROC
    
    RESAMPY_PROC --> CHANNEL_PROC
    CHANNEL_PROC --> DURATION_PROC
    DURATION_PROC --> MONO_16K
    DURATION_PROC --> METADATA
```

**Sources:** [src/wavmark/utils/file_reader.py:18-23](), [src/wavmark/utils/file_reader.py:56-66]()

## Development Tools

### Command-Line Argument Parsing

The `my_parser` module provides a flexible wrapper around Python's `argparse` for handling command-line arguments and configuration management.

#### MyParser Class Architecture

```mermaid
classDiagram
    class MyParser {
        +core_parser: ArgumentParser
        +project: str
        +name: str
        +dryrun: bool
        +__init__(epoch, batch_size, worker, seed, max_hour, early_stop, lr, model_save_folder)
        +use_wb(project, name, dryrun)
        +custom(the_dict)
        +parse()
        +show()
        +parse_in_jupyter()
    }
    
    class ArgumentParser {
        +add_argument()
        +parse_args()
    }
    
    MyParser --> ArgumentParser : contains
    
    note for MyParser "Provides training parameters:<br/>seed, worker, epoch, batch_size<br/>max_hour, early_stop, lr<br/>model_save_folder"
```

**Sources:** [src/wavmark/utils/my_parser.py:5-64]()

#### Configuration Management Features

The parser supports multiple configuration modes:

| Method | Purpose | Usage Context |
|--------|---------|---------------|
| `use_wb()` | Weights & Biases integration | Experiment tracking |
| `custom()` | Dynamic argument addition | Flexible configuration |
| `parse_in_jupyter()` | Jupyter notebook support | Interactive development |

**Sources:** [src/wavmark/utils/my_parser.py:22-59]()

### Argument Type Handling

The parser automatically handles different argument types based on Python type inspection:

```mermaid
flowchart TD
    INPUT["Argument Dictionary"] --> TYPE_CHECK["Type Detection"]
    
    subgraph TYPE_HANDLERS["Type Handlers"]
        STR_TYPE["str/None"] --> STR_ARG["type=str"]
        INT_TYPE["int"] --> INT_ARG["type=int"]
        FLOAT_TYPE["float"] --> FLOAT_ARG["type=float"]
        BOOL_TYPE["bool"] --> BOOL_ARG["type=ast.literal_eval"]
    end
    
    TYPE_CHECK --> STR_TYPE
    TYPE_CHECK --> INT_TYPE
    TYPE_CHECK --> FLOAT_TYPE
    TYPE_CHECK --> BOOL_TYPE
    
    STR_ARG --> PARSER["ArgumentParser.add_argument()"]
    INT_ARG --> PARSER
    FLOAT_ARG --> PARSER
    BOOL_ARG --> PARSER
    
    PARSER --> OUTPUT["Configured Parser"]
```

**Sources:** [src/wavmark/utils/my_parser.py:31-44]()

## Utility Integration with Main System

The utilities integrate with the main WavMark system through standardized interfaces:

```mermaid
graph TB
    subgraph MAIN_API["Main API Layer"]
        LOAD_MODEL["load_model()"]
        ENCODE_WM["encode_watermark()"]
        DECODE_WM["decode_watermark()"]
    end
    
    subgraph UTILS["Utility Layer"]
        FILE_READER["file_reader.py"]
        MY_PARSER["my_parser.py"]
    end
    
    subgraph EXTERNAL_DEPS["External Dependencies"]
        LIBROSA["librosa"]
        SOUNDFILE["soundfile"]
        RESAMPY["resampy"]
        ARGPARSE["argparse"]
        AST["ast"]
    end
    
    ENCODE_WM --> FILE_READER
    DECODE_WM --> FILE_READER
    MY_PARSER --> EXTERNAL_DEPS
    
    FILE_READER --> LIBROSA
    FILE_READER --> SOUNDFILE
    FILE_READER --> RESAMPY
    MY_PARSER --> ARGPARSE
    MY_PARSER --> AST
    
    subgraph CORE_FUNCTIONS["Core File Reader Functions"]
        IS_WAV["is_wav_file()"]
        READ_16K["read_as_single_channel_16k()"]
        READ_SINGLE["read_as_single_channel()"]
    end
    
    FILE_READER --> CORE_FUNCTIONS
```

**Sources:** [src/wavmark/utils/file_reader.py:8-66](), [src/wavmark/utils/my_parser.py:1-68]()

---

