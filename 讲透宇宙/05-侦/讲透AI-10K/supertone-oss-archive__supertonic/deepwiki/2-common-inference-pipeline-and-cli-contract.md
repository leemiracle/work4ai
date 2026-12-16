<!-- source: DeepWiki mcp.deepwiki.com · repo supertone-oss-archive/supertonic · page 2 Common Inference Pipeline and CLI Contract · fetched 2026-11-19 -->

# Common Inference Pipeline and CLI Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [py/README.md](py/README.md)

</details>



## Purpose and Scope

This page defines the common inference pipeline and command-line interface (CLI) contract replicated across all 11 language ports in the Supertonic engine. The engine standardizes how input text passes through multilingual normalization, optional long-form chunking or batching, ONNX-based acoustic and vocoder inference steps, and final 44.1kHz WAV serialization [README.md:38-44]().

As a parent page, this document provides a high-level architectural overview. Detailed semantics, edge cases, and code-level port comparisons are delegated to the following child pages:
- **CLI Arguments and Execution Modes** ([CLI Arguments and Execution Modes](#2.1)) — Detailed semantics of `--onnx-dir`, `--total-step`, `--speed`, `--n-test`, `--voice-style`, `--text`, `--lang`, `--save-dir`, and `--batch` [py/README.md:135-149]().
- **Text Preprocessing and Chunking** ([Text Preprocessing and Chunking](#2.2)) — Unicode normalization, emoji and symbol handling, 31 supported languages plus `lang='na'`, expression tags, and 300-character chunking with 0.3-second pauses [README.md:39-43](), [py/README.md:25-29]().
- **Audio Processing Helpers** ([Audio Processing Helpers](#2.3)) — Shared helper modules across implementations handling Short-Time Fourier Transform (STFT), mel spectrogram calculations, style file loading, and WAV container writing [README.md:44]().

---

## High-Level Pipeline Architecture

The Supertonic runtime transforms raw user input into studio-grade audio through a sequential pipeline. The flow maps natural language instructions and unstructured strings onto specific code entities and ONNX execution graphs.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserInput["Raw Text & Voice Style JSON"]
        Langs["31 Languages or lang='na'"]
        Tags["Expression Tags e.g. <laugh>"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CLIParser["CLI Argument Parser py/example_onnx.py"]
        Preprocessor["UnicodeProcessor Normalization & Chunking"]
        InferenceEngine["ONNX Runtime Session py/example_onnx.py"]
        AudioHelper["Audio Processing Helper WAV & STFT"]
    end

    UserInput --> CLIParser
    Langs --> Preprocessor
    Tags --> Preprocessor
    CLIParser --> Preprocessor
    Preprocessor --> InferenceEngine
    InferenceEngine --> AudioHelper
    AudioHelper --> OutputWAV["44.1kHz WAV File"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Pipeline mapping from natural language inputs to code entities and final audio output.*

**Sources:** `README.md:38-44` [README.md:38-44](), `py/README.md:135-149` [py/README.md:135-149]()

---

## 2.1. CLI Arguments and Execution Modes

Every language port exposes a consistent set of command-line flags to configure model paths, inference hyperparameters, generation counts, and batch behaviors. The execution engine supports three primary modes:
1. **Single-Sample Mode**: Processes a single text string with a default or specified voice style, generating multiple test runs if `--n-test` is set [py/README.md:54-66]().
2. **Batch Mode**: Enabled via `--batch`, this mode maps parallel arrays of voice styles and texts directly into the model without automatic text chunking [py/README.md:67-83, 111]().
3. **Long-Form Inference Mode**: Automatically detects texts exceeding character thresholds, splitting them into manageable segments, synthesizing them with interspersed pauses, and concatenating the result into a single output file [py/README.md:97-110]().

For detailed parameter tables, flag constraints, and port-specific execution nuances, see [CLI Arguments and Execution Modes](#2.1).

```mermaid
graph TD
    subgraph Execution_Modes ["Execution Modes"]
        Start["CLI Invocation"] --> ModeCheck{"Check --batch flag"}
        
        ModeCheck -->|False| ChunkCheck{"Text Length > Threshold?"}
        ModeCheck -->|True| BatchExec["Batch Pipeline py/example_onnx.py"]
        
        ChunkCheck -->|Yes| LongForm["Long-Form Chunking Pipeline 300-char segments"]
        ChunkCheck -->|No| SingleExec["Single-Sample Pipeline"]
        
        LongForm --> AudioGen["ONNX Inference Engine"]
        SingleExec --> AudioGen
        BatchExec --> AudioGen
        
        AudioGen --> WAVOut["WAV File Export"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution mode routing logic based on CLI parameters and text length.*

**Sources:** `py/README.md:54-111, 135-149` [py/README.md:54-111, 135-149]()

---

## 2.2. Text Preprocessing and Chunking

Before acoustic inference, all text inputs undergo normalization via the `UnicodeProcessor`. This layer handles Unicode normalization forms, filters or translates unsupported emojis and symbols, maps inline expression tags (such as `<laugh>`, `<breath>`, and `<sigh>`), and assigns language tokens across 31 supported locales or falls back to language-agnostic mode (`lang='na'`) [README.md:39-43](), [py/README.md:25-29]().

For long texts in non-batch execution, the preprocessor segments sentences into blocks of roughly 300 characters, injecting 0.3-second silent pauses between segments to preserve natural prosody and pacing [py/README.md:105-110]().

For complete implementation details on normalization rules, tag parsers, and chunking boundaries, see [Text Preprocessing and Chunking](#2.2).

**Sources:** `README.md:39-43` [README.md:39-43](), `py/README.md:25-29, 97-110` [py/README.md:25-29, 97-110]()

---

## 2.3. Audio Processing Helpers

The final stage of the inference pipeline converts model output tensors into playable audio assets. Across all language implementations, helper modules encapsulate mathematical operations and file I/O routines, including:
- **Mel Spectrogram & STFT**: Converting raw decoder output tensors into high-resolution acoustic representations [README.md:42]().
- **Style Loading**: Parsing JSON voice style configurations (e.g., `M1.json`, `F1.json`) into runtime tensor parameters [py/README.md:61-81]().
- **WAV Writing**: Serializing PCM audio data into 44.1kHz 16-bit uncompressed WAV container formats [README.md:42]().

Codebases implement these helpers via files such as `helper.py`, `helper.js`, `helper.go`, `Helper.cs`, `Helper.java`, `helper.rs`, `Helper.swift`, `helper.cpp`, and `helper.dart` [README.md:44](). For cross-language comparisons of helper class interfaces and utility functions, see [Audio Processing Helpers](#2.3).

**Sources:** `README.md:42, 44` [README.md:42, 44](), `py/README.md:61-81` [py/README.md:61-81]()

---

