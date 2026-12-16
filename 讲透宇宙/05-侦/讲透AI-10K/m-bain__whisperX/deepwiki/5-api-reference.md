<!-- source: DeepWiki mcp.deepwiki.com · repo m-bain/whisperX · page 5 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisperx/__init__.py](whisperx/__init__.py)
- [whisperx/__main__.py](whisperx/__main__.py)

</details>



This document provides a high-level overview of the user-facing interfaces for WhisperX. It covers both the Python API for programmatic integration and the Command Line Interface (CLI) for terminal-based workflows.

WhisperX orchestrates multiple stages—transcription, alignment, and diarization—into a unified pipeline. For a deep dive into the underlying systems, see [Core Components](#3).

## Interface Overview

WhisperX exposes its functionality through two primary entry points:

1.  **Python API**: A collection of functions in the `whisperx` namespace that allow for granular control over the transcription and alignment process.
2.  **Command Line Interface (CLI)**: A robust terminal command that exposes pipeline configuration via arguments, suitable for batch processing and shell scripting.

### Natural Language to Code Mapping

The following diagram maps high-level user requirements to the specific code entities that implement them.

**System Entry Points**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_TRANS["'I want to transcribe audio'"]
        NL_ALIGN["'I need word-level timestamps'"]
        NL_DIARIZE["'I want to identify speakers'"]
        NL_CLI["'I want to run from terminal'"]
    end

    subgraph "Code Entity Space"
        CE_LOAD_MODEL["load_model()"]
        CE_ALIGN["align()"]
        CE_DIARIZE["assign_word_speakers()"]
        CE_CLI["cli() function"]
        CE_TASK["transcribe_task()"]
    end

    NL_TRANS -.-> CE_LOAD_MODEL
    NL_ALIGN -.-> CE_ALIGN
    NL_DIARIZE -.-> CE_DIARIZE
    NL_CLI -.-> CE_CLI
    CE_CLI --> CE_TASK
```
Sources: [whisperx/__init__.py:9-31](), [whisperx/__main__.py:12-102]()

## Python API

The Python API is designed for flexibility, utilizing a lazy-loading mechanism to minimize initial import overhead [whisperx/__init__.py:4-6](). Most core functions are exposed directly at the package level.

### Primary Functions
*   `load_model`: Initializes the Faster-Whisper ASR pipeline [whisperx/__init__.py:19-21]().
*   `load_audio`: Loads and resamples audio files using ffmpeg [whisperx/__init__.py:24-26]().
*   `load_align_model` & `align`: The core of the forced alignment system, providing word-level precision [whisperx/__init__.py:9-16]().
*   `assign_word_speakers`: Merges diarization segments with aligned transcription results [whisperx/__init__.py:29-31]().

For detailed function signatures, return types, and integration examples, see the [Python API](#5.2).

## Command Line Interface

The CLI is the primary way many users interact with WhisperX. It is defined in `whisperx/__main__.py` and provides a comprehensive set of arguments to control every stage of the pipeline.

### Component Interaction
The CLI translates user arguments into calls to the `transcribe_task` function, which manages the sequence of VAD, transcription, alignment, and diarization.

**CLI Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant CLI as "cli() in __main__.py"
    participant Task as "transcribe_task()"
    participant ASR as "asr.load_model()"
    participant Align as "alignment.align()"
    
    User->>CLI: whisperx audio.mp3 --model large
    CLI->>Task: Passes parsed argparse.Namespace
    Task->>ASR: Transcribe segments
    Task->>Align: Precise word timing
    Task-->>User: Writes output (SRT/JSON/TXT)
```
Sources: [whisperx/__main__.py:12-102](), [whisperx/__main__.py:99-102]()

### Argument Categories
*   **Model Selection**: Options like `--model`, `--compute_type`, and `--device` [whisperx/__main__.py:16-22]().
*   **Alignment**: Flags for `--align_model` and `--interpolate_method` [whisperx/__main__.py:33-36]().
*   **Diarization**: Settings for `--diarize`, `--min_speakers`, and `--max_speakers` [whisperx/__main__.py:45-49]().
*   **Output**: Controls for `--output_format` and `--output_dir` [whisperx/__main__.py:24-25]().

For a full list of all 50+ CLI arguments and usage patterns, see the [Command Line Interface](#5.1).

## Logging and Utilities

WhisperX provides built-in logging utilities to monitor pipeline progress and debug issues.
*   `setup_logging`: Configures the global logging state, including log levels (DEBUG, INFO, etc.) [whisperx/__init__.py:34-43]().
*   `get_logger`: Retrieves a logger instance configured with WhisperX defaults [whisperx/__init__.py:46-57]().

Sources: [whisperx/__init__.py:34-57](), [whisperx/log_utils.py:9-20]()

---

