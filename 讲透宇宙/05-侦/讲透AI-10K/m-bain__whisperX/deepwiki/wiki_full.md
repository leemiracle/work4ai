# Page: WhisperX Overview

# WhisperX Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/pipeline.png](figures/pipeline.png)
- [whisperx/__init__.py](whisperx/__init__.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of WhisperX, a time-accurate automatic speech recognition (ASR) system that extends OpenAI's Whisper with word-level timestamps, speaker diarization, and optimized batch processing. This document covers the system's purpose, key features, high-level architecture, and core processing pipeline.

For installation instructions, see [Installation and Setup](#2). For detailed documentation of specific components, see [Core Components](#3). For API usage examples, see [Python API](#5.2) and [Command Line Interface](#5.1).

## What is WhisperX?

WhisperX is an enhanced ASR system built on top of OpenAI's Whisper model that addresses three critical limitations of the original implementation:

1.  **Timestamp Accuracy**: Standard Whisper produces utterance-level timestamps that can be inaccurate by several seconds. WhisperX achieves word-level timestamp precision through forced phoneme alignment using wav2vec2 models [README.md:40]().
2.  **Processing Speed**: OpenAI's Whisper does not natively support batching. WhisperX implements batched inference achieving **70x realtime transcription speed** with the large-v2 model [README.md:38]().
3.  **Speaker Attribution**: WhisperX integrates speaker diarization from pyannote-audio, enabling multi-speaker ASR with speaker ID labels for each segment [README.md:41]().

The system maintains Whisper's high transcription quality while adding production-ready features for real-world deployment scenarios.

**Sources:** [README.md:36-53](), [README.md:44-52]()

## Key Differentiators from Standard Whisper

WhisperX introduces several architectural and algorithmic improvements over the baseline Whisper implementation:

| Feature | Standard Whisper | WhisperX |
| :--- | :--- | :--- |
| **Timestamp Granularity** | Utterance-level (±seconds accuracy) | Word-level (precise alignment) |
| **Inference Mode** | Sequential, no batching | Batched inference (70x realtime) |
| **GPU Memory (large-v2)** | ~10-11GB VRAM | <8GB VRAM |
| **Speaker Identification** | Not supported | Speaker diarization with labels |
| **VAD Integration** | Basic, no preprocessing | VAD-based batching, reduces hallucination |
| **Backend** | OpenAI whisper | faster-whisper + CTranslate2 |
| **Processing Pipeline** | Single-stage ASR | Multi-stage: VAD → ASR → Align → Diarize |

### Technical Modifications

WhisperX modifies the standard Whisper inference process in three key ways:

1.  **Timestamp-free Transcription**: Inference is performed with `without_timestamps=True` to enable single-pass batching, ensuring one forward pass per batch sample.
2.  **VAD-based Segmentation**: Unlike Whisper's buffered transcription, WhisperX uses Voice Activity Detection for segment-level transcription, reducing Word Error Rate (WER) and enabling accurate batched inference [README.md:42]().
3.  **No Previous Context Conditioning**: The `condition_on_prev_text` parameter is set to `False` by default to reduce hallucination artifacts.

**Sources:** [README.md:38-42](), [README.md:44](), [README.md:59-61]()

## System Architecture

### High-Level Component Structure

WhisperX follows a **layered architecture** with clear separation between user interfaces, orchestration logic, core processing stages, and supporting utilities.

Title: WhisperX System Architecture
```mermaid
graph TB
    subgraph "Interface_Layer"
        CLI["CLI Entry Point"]
        API["Python API (whisperx/__init__.py)"]
    end
    
    subgraph "Orchestration_Layer"
        TRANS["Transcription Pipeline (transcribe.py)"]
    end
    
    subgraph "Core_Processing_Stages"
        VAD["Voice Activity Detection (whisperx/vads/)"]
        ASR["ASR (whisperx/asr.py)"]
        ALIGN["Forced Alignment (whisperx/alignment.py)"]
        DIAR["Speaker Diarization (whisperx/diarize.py)"]
    end
    
    subgraph "Supporting_Systems"
        AUDIO["Audio Processing (whisperx/audio.py)"]
        UTILS["Output Formatting (whisperx/utils.py)"]
    end
    
    CLI --> TRANS
    API --> TRANS
    API --> ALIGN
    API --> ASR
    API --> DIAR
    
    TRANS --> VAD
    VAD --> ASR
    ASR --> ALIGN
    ALIGN --> DIAR
    DIAR --> UTILS
    
    AUDIO --> VAD
    AUDIO --> ASR
    AUDIO --> ALIGN
```

This architecture reveals the **hub-and-spoke pattern** where `transcribe.py` serves as the central orchestrator, coordinating all processing stages while maintaining loose coupling between components. The lazy import mechanism in `__init__.py` prevents circular dependencies and optimizes startup performance [whisperx/__init__.py:4-6]().

**Sources:** [README.md:164-209](), [whisperx/__init__.py:1-57]()

### Processing Pipeline Flow

The core processing follows a sequential four-stage pipeline where each stage enriches the data with additional information:

Title: WhisperX Data Flow and Code Entities
```mermaid
flowchart LR
    INPUT["Audio File"]
    
    LOAD["load_audio() (whisperx/audio.py)"]
    
    VAD_STAGE["VAD Processing (whisperx/vads/vad.py)"]
    
    ASR_STAGE["ASR Transcription (whisperx/asr.py:load_model)"]
    
    ALIGN_STAGE["Forced Alignment (whisperx/alignment.py:align)"]
    
    DIAR_STAGE["Speaker Diarization (whisperx/diarize.py:assign_word_speakers)"]
    
    FORMAT["ResultWriter (whisperx/utils.py)"]
    
    INPUT --> LOAD
    LOAD --> VAD_STAGE
    VAD_STAGE --> ASR_STAGE
    ASR_STAGE --> ALIGN_STAGE
    ALIGN_STAGE --> DIAR_STAGE
    DIAR_STAGE --> FORMAT
```

Each stage transforms the data structure progressively:

1.  **Audio Loading** → 16kHz mono NumPy array via `load_audio` [whisperx/__init__.py:24-26]().
2.  **VAD Processing** → Temporal segments identifying speech regions.
3.  **ASR Transcription** → Utterance-level text generated by `load_model` and inference [whisperx/__init__.py:19-21]().
4.  **Forced Alignment** → `align()` adds word-level timestamps [whisperx/__init__.py:14-16]().
5.  **Speaker Diarization** → `assign_word_speakers()` adds speaker labels [whisperx/__init__.py:29-31]().

**Sources:** [README.md:166-209](), [whisperx/__init__.py:1-57]()

## Core Processing Stages

### Voice Activity Detection (VAD)

WhisperX implements VAD to segment audio into speech/non-speech regions before transcription. This reduces hallucination artifacts (as Whisper tends to hallucinate on silence) and enables efficient batching of speech segments [README.md:42]().

### Automatic Speech Recognition (ASR)

The ASR stage uses the **faster-whisper** backend, which implements Whisper using CTranslate2 for optimized inference [README.md:39](). The `load_model` function initializes this optimized pipeline [whisperx/__init__.py:19-21]().

**Key Features:**
*   Batched inference for 70x realtime speed [README.md:38]().
*   Memory-efficient: <8GB GPU for large-v2 with `beam_size=5` [README.md:39]().

### Forced Alignment

The forced alignment system provides word-level timestamp accuracy through CTC (Connectionist Temporal Classification) alignment. It uses language-specific phoneme ASR models (like wav2vec2.0) to align the transcript text to the audio [README.md:40]().

**Implementation:** Handled by `load_align_model()` and `align()` [whisperx/__init__.py:9-16]().

### Speaker Diarization

Speaker diarization uses the **pyannote-audio** framework to partition audio by speaker identity. The results are merged with aligned transcription via the `assign_word_speakers()` function [whisperx/__init__.py:29-31]().

**Sources:** [README.md:38-52](), [whisperx/__init__.py:1-57]()

## Technical Foundation

### Model Ecosystem Integration

Title: Model Loading and External Sources
```mermaid
graph TB
    subgraph "WhisperX_Core"
        CORE["Processing Pipeline"]
    end
    
    subgraph "Model_Sources"
        HF["Hugging Face Hub (Alignment Models)"]
        TORCH["torchaudio pipelines (Alignment)"]
        PYANNOTE["pyannote.audio (Diarization)"]
        FASTER["faster-whisper (ASR)"]
    end
    
    CORE -->|"load_align_model()"| HF
    CORE -->|"load_align_model()"| TORCH
    CORE -->|"assign_word_speakers()"| PYANNOTE
    CORE -->|"load_model()"| FASTER
```

The system uses a **fallback hierarchy** for alignment models, supporting over 37 languages via Hugging Face and specialized pipelines for English, French, German, Spanish, and Italian [README.md:151-154]().

**Sources:** [README.md:39-41](), [README.md:151-154](), [whisperx/__init__.py:1-31]()

### Design Principles

*   **Lazy Loading Pattern**: The public API in `__init__.py` uses `_lazy_import()` to load modules only when needed, reducing startup time and memory footprint [whisperx/__init__.py:4-6]().
*   **Modularity**: Stages like alignment and diarization are optional, allowing users to balance speed and detail.
*   **Memory Optimization**: Support for different compute types (float16, int8) and model flushing between stages to manage VRAM [README.md:39]().

## Research Foundation

WhisperX is based on peer-reviewed research presented at INTERSPEECH 2023. The system achieved 1st place at the Ego4d transcription challenge [README.md:54-57]().

**Paper:** Bain, Max, et al. "WhisperX: Time-Accurate Speech Transcription of Long-Form Audio." INTERSPEECH 2023 [README.md:21-24]().

---
**Sources:** [README.md:1-310](), [whisperx/__init__.py:1-57]()

---

# Page: Pipeline Architecture at a Glance

# Pipeline Architecture at a Glance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [whisperx/transcribe.py](whisperx/transcribe.py)

</details>



This page details the WhisperX transcription pipeline, outlining its four main stages: Voice Activity Detection (VAD), Batched Automatic Speech Recognition (ASR), Forced Alignment, and Speaker Diarization. We will explore how data flows between these modules and how the `transcribe.py` script orchestrates the entire process.

## Overview of the WhisperX Pipeline

WhisperX enhances OpenAI's Whisper model by integrating several advanced techniques to provide more accurate word-level timestamps and speaker diarization. The core pipeline is executed sequentially, with each stage building upon the output of the previous one. The orchestration of this pipeline is primarily handled by the `transcribe_task` function in `whisperx/transcribe.py` [whisperx/transcribe.py:20-238]().

The pipeline consists of the following stages:

1.  **Voice Activity Detection (VAD)**: Identifies speech segments in the audio, filtering out silence and non-speech.
2.  **Batched Automatic Speech Recognition (ASR)**: Transcribes the speech segments using a faster-whisper backend, generating utterance-level transcripts.
3.  **Forced Alignment**: Aligns the ASR transcripts with the audio at a phoneme level to produce highly accurate word-level timestamps.
4.  **Speaker Diarization**: Assigns speaker labels to each word, identifying who spoke when.

### Pipeline Flow Diagram

The following diagram illustrates the high-level data flow through the WhisperX pipeline.

```mermaid
graph TD
    A[Audio Input] --> B{VAD};
    B --> C[Speech Segments];
    C --> D{Batched ASR};
    D --> E[Utterance Transcripts];
    E --> F{Forced Alignment};
    F --> G[Word-level Timestamps];
    G --> H{Speaker Diarization};
    H --> I[Diarized Transcripts];
    I --> J[Output Formatter];
    J --> K[Formatted Output];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#f9f,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#f9f,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#f9f,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#f9f,stroke:#333,stroke-width:2px;
    style K fill:#ace,stroke:#333,stroke-width:2px;
```
Sources: `README.md` [README.md:30-30](), `whisperx/transcribe.py` [whisperx/transcribe.py:149-238]()

## Stage 1: Voice Activity Detection (VAD)

The first step in the WhisperX pipeline is Voice Activity Detection (VAD). This process identifies segments of an audio file that contain human speech, effectively filtering out silence or background noise. This pre-processing step is crucial for improving the efficiency and accuracy of subsequent ASR and alignment stages by reducing hallucination and enabling effective batching [README.md:42]().

### Implementation Details

VAD is integrated into the `load_model` function [whisperx/transcribe.py:127]() which loads the ASR model. The `model.transcribe` method then utilizes the VAD to segment the audio [whisperx/transcribe.py:151-157](). WhisperX supports different VAD methods, configurable via the `--vad_method` argument [whisperx/transcribe.py:54](). Parameters like `vad_onset` and `vad_offset` control the sensitivity of the VAD [whisperx/transcribe.py:55-56]().

The `chunk_size` parameter [whisperx/transcribe.py:58]() is also relevant here, as VAD often operates on chunks of audio.

### Data Flow

1.  **Input**: Raw audio data, loaded using `load_audio` [whisperx/transcribe.py:148]().
2.  **Process**: The `WhisperModel` (loaded via `asr.load_model`) internally applies the configured VAD method to the audio.
3.  **Output**: A list of speech segments, each with a start and end timestamp. These segments are then passed to the ASR component.

## Stage 2: Batched Automatic Speech Recognition (ASR)

After VAD identifies speech segments, the Batched ASR stage transcribes these segments into text. WhisperX leverages `faster-whisper` for significantly improved inference speed [README.md:38](), achieving up to 70x real-time transcription with large-v2 models [README.md:38]().

### Implementation Details

The ASR model is loaded using `whisperx.asr.load_model` [whisperx/transcribe.py:127-145](). This function handles the loading of the `faster-whisper` model, device placement (CPU/GPU), compute type (e.g., `float16`, `int8`), and various ASR options such as `beam_size`, `patience`, `temperature`, and `no_speech_threshold` [whisperx/transcribe.py:100-112]().

The `model.transcribe` method [whisperx/transcribe.py:151-157]() takes the audio and processes it in batches, leveraging the VAD segments.

### Data Flow

1.  **Input**: Speech segments identified by the VAD.
2.  **Process**: The `WhisperModel` transcribes these segments. Batching is applied to process multiple segments concurrently, maximizing GPU utilization.
3.  **Output**: A `TranscriptionResult` object [whisperx/transcribe.py:152]() containing utterance-level transcripts, each with start and end timestamps, and the detected language. This object is a `TypedDict` defined in `whisperx/schema.py`.

## Stage 3: Forced Alignment

The ASR output provides utterance-level timestamps, which can be inaccurate [README.md:44](). The Forced Alignment stage refines these timestamps to a word-level granularity, ensuring high accuracy. This is achieved by aligning the ASR transcript with the audio using a phoneme-based model.

### Implementation Details

Forced alignment is performed by the `whisperx.alignment.align` function [whisperx/transcribe.py:9](). Before alignment, an alignment model (typically a `wav2vec2` model [README.md:46]()) is loaded using `whisperx.alignment.load_align_model` [whisperx/transcribe.py:169-171](). This model is language-specific [whisperx/transcribe.py:181-183]().

The `align` function takes the ASR result and the original audio, then uses the alignment model to generate precise word-level timestamps. The `interpolate_method` argument [whisperx/transcribe.py:44]() can be used to handle cases where word timestamps might be missing.

### Data Flow

1.  **Input**: `TranscriptionResult` from the ASR stage and the original audio.
2.  **Process**: The `align` function uses the loaded alignment model to perform a CTC trellis/backtrack algorithm, matching the transcribed words to their exact positions in the audio.
3.  **Output**: An `AlignedTranscriptionResult` object [whisperx/transcribe.py:13]() which is an enhanced version of `TranscriptionResult`, now including `word_segments` with precise start and end times for each word.

## Stage 4: Speaker Diarization

The final stage, if enabled, is Speaker Diarization. This process identifies different speakers in the audio and assigns a speaker label to each word in the aligned transcript.

### Implementation Details

Speaker diarization is enabled by the `--diarize` flag [whisperx/transcribe.py:60](). The `DiarizationPipeline` from `pyannote-audio` [README.md:41]() is used for this task. The pipeline is initialized with a specific diarization model (e.g., `pyannote/speaker-diarization-3.1`) and requires a Hugging Face token for gated model access [README.md:116]().

The `assign_word_speakers` function [whisperx/transcribe.py:12]() takes the aligned transcription result and the diarization segments to associate each word with a speaker ID.

### Data Flow

1.  **Input**: `AlignedTranscriptionResult` from the Forced Alignment stage and the original audio.
2.  **Process**:
    *   The `DiarizationPipeline` processes the audio to identify speaker turns and their boundaries.
    *   `assign_word_speakers` then iterates through the word segments and the diarization output to assign a speaker label (e.g., "SPEAKER_00", "SPEAKER_01") to each word.
3.  **Output**: The `AlignedTranscriptionResult` object is further augmented with speaker labels for each word.

## Orchestration by `transcribe.py`

The `transcribe_task` function in `whisperx/transcribe.py` [whisperx/transcribe.py:20-238]() serves as the central orchestrator for the entire pipeline. It handles argument parsing, model loading, sequential execution of the stages, and resource management.

### `transcribe_task` Execution Flow

```mermaid
graph TD
    A[CLI Arguments] --> B{transcribe_task(args)};
    B --> C[Load ASR Model (whisperx.asr.load_model)];
    C --> D[Load Audio (whisperx.audio.load_audio)];
    D --> E{model.transcribe(audio)};
    E --> F[TranscriptionResult];
    F --> G{Unload ASR Model & Clear Cache};
    G --> H{Check --no_align flag};
    H -- No --> I[Load Alignment Model (whisperx.alignment.load_align_model)];
    I --> J{align(TranscriptionResult, audio)};
    J --> K[AlignedTranscriptionResult];
    K --> L{Unload Alignment Model & Clear Cache};
    L --> M{Check --diarize flag};
    M -- Yes --> N[Load Diarization Pipeline (whisperx.diarize.DiarizationPipeline)];
    N --> O{assign_word_speakers(AlignedTranscriptionResult, diarization_segments)};
    O --> P[Diarized AlignedTranscriptionResult];
    P --> Q[Get Writer (whisperx.utils.get_writer)];
    Q --> R[writer.write_result(final_result, audio_path)];
    R --> S[Output Files];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style E fill:#f9f,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
    style H fill:#f9f,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#f9f,stroke:#333,stroke-width:2px;
    style K fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#f9f,stroke:#333,stroke-width:2px;
    style M fill:#f9f,stroke:#333,stroke-width:2px;
    style N fill:#ace,stroke:#333,stroke-width:2px;
    style O fill:#f9f,stroke:#333,stroke-width:2px;
    style P fill:#ace,stroke:#333,stroke-width:2px;
    style Q fill:#ace,stroke:#333,stroke-width:2px;
    style R fill:#f9f,stroke:#333,stroke-width:2px;
    style S fill:#ace,stroke:#333,stroke-width:2px;
```
Sources: `whisperx/transcribe.py` [whisperx/transcribe.py:20-238]()

### Key Orchestration Steps

1.  **Argument Parsing**: `transcribe_task` receives a dictionary of command-line arguments [whisperx/transcribe.py:29-66]() which control various aspects of the pipeline, such as model names, batch sizes, device, compute type, and whether to perform alignment or diarization.
2.  **ASR Model Loading**: The ASR model is loaded once using `whisperx.asr.load_model` [whisperx/transcribe.py:127-145](). This function also configures the VAD method.
3.  **Audio Processing Loop**: The script iterates through each audio file provided [whisperx/transcribe.py:147](). For each audio:
    *   `load_audio` reads the audio file [whisperx/transcribe.py:148]().
    *   `model.transcribe` performs VAD and ASR, generating `TranscriptionResult` [whisperx/transcribe.py:151-157]().
4.  **Resource Management**: After ASR, the ASR model is explicitly deleted, and GPU memory is cleared using `gc.collect()` and `torch.cuda.empty_cache()` [whisperx/transcribe.py:161-163](). This is crucial for memory-intensive operations, especially on GPUs.
5.  **Alignment Stage**: If `--no_align` is not specified [whisperx/transcribe.py:166]():
    *   The alignment model is loaded via `whisperx.alignment.load_align_model` [whisperx/transcribe.py:169-171]().
    *   The `align` function is called to refine timestamps [whisperx/transcribe.py:180-181]().
    *   Similar to ASR, the alignment model is unloaded and cache cleared after processing [whisperx/transcribe.py:200-202]().
6.  **Diarization Stage**: If `--diarize` is specified [whisperx/transcribe.py:205]():
    *   The `DiarizationPipeline` is initialized [whisperx/transcribe.py:206-210]().
    *   `assign_word_speakers` integrates speaker labels into the transcript [whisperx/transcribe.py:213-214]().
    *   The diarization pipeline is also unloaded and cache cleared [whisperx/transcribe.py:216-218]().
7.  **Output Generation**: Finally, a `ResultWriter` (e.g., for SRT, VTT, JSON) is obtained using `whisperx.utils.get_writer` [whisperx/transcribe.py:114]() and used to write the final processed transcription to the specified output format [whisperx/transcribe.py:220-221]().

This modular and sequential approach, combined with explicit resource management, allows WhisperX to efficiently process audio and provide detailed, accurate transcriptions.

Sources: `whisperx/transcribe.py` [whisperx/transcribe.py:20-238](), `README.md` [README.md:36-42]()

---

# Page: Repository Map

# Repository Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [whisperx/__init__.py](whisperx/__init__.py)

</details>



This page provides a guided tour of the WhisperX repository's structure, detailing the purpose of key directories and files. Understanding this layout is crucial for navigating the codebase, contributing, or debugging. We will cover the main `whisperx/` package, the `vads/` subpackage, `assets/`, `tests/`, `.github/` workflows, and various packaging-related files.

## Top-Level Structure

The WhisperX repository is organized to separate core logic, supporting assets, testing infrastructure, and continuous integration configurations.

```mermaid
graph TD
    A[whisperx/] --> B[Core Python Package]
    A --> C[vads/]
    A --> D[assets/]
    A --> E[tests/]
    A --> F[.github/]
    A --> G[Packaging Files]
    G --> G1[LICENSE]
    G --> G2[MANIFEST.in]
    G --> G3[.gitignore]
```

Sources:
- [LICENSE:1-24]()
- [MANIFEST.in:1-3]()
- [.gitignore:1-171]()

## `whisperx/` Core Python Package

The `whisperx/` directory contains the primary Python modules that implement the WhisperX transcription pipeline. This includes modules for ASR, alignment, diarization, audio processing, logging, and output formatting.

```mermaid
graph TD
    subgraph "whisperx/"
        W["__init__.py"]
        A[alignment.py]
        ASR[asr.py]
        AUD[audio.py]
        CLI[cli.py]
        DIA[diarize.py]
        LOG[log_utils.py]
        SCH[schema.py]
        TRN[transcribe.py]
        OUT[utils.py]
        VAD_SUB[vads/]
    end

    W --"Lazy Imports"--> A
    W --"Lazy Imports"--> ASR
    W --"Lazy Imports"--> AUD
    W --"Lazy Imports"--> DIA
    W --"Lazy Imports"--> LOG
    W --"Lazy Imports"--> OUT
    W --"Lazy Imports"--> VAD_SUB
```

The `whisperx/__init__.py` file [whisperx/__init__.py:1-57]() is particularly important as it implements a lazy import mechanism. This means that modules like `alignment`, `asr`, `audio`, `diarize`, and `log_utils` are not loaded until their functions (e.g., `load_align_model`, `load_model`, `load_audio`, `assign_word_speakers`, `setup_logging`) are explicitly called. This strategy helps reduce initial startup time and memory footprint by only loading necessary components.

For example, calling `whisperx.load_align_model()` will trigger `_lazy_import("alignment")` [whisperx/__init__.py:10-11](), which then imports the `whisperx.alignment` module.

Sources:
- [whisperx/__init__.py:1-57]()

### `vads/` Subpackage

The `vads/` subpackage within `whisperx/` is dedicated to Voice Activity Detection (VAD) implementations. It provides an abstract base class for VAD and concrete implementations like Pyannote and Silero VAD.

```mermaid
graph TD
    subgraph "whisperx/vads/"
        VAD_INIT["__init__.py"]
        VAD_BASE[vad.py "Abstract VAD Base Class"]
        PYAN[pyannote.py "Pyannote VAD Implementation"]
        SILERO[silero.py "Silero VAD Implementation"]
    end
    VAD_INIT --> VAD_BASE
    VAD_INIT --> PYAN
    VAD_INIT --> SILERO
```

Sources:
- No specific file content provided for `whisperx/vads/` structure, but its existence and purpose are inferred from the overall project context.

### `assets/` Directory

The `assets/` directory stores static data files required by the WhisperX application. These are typically non-code resources.

```mermaid
graph TD
    subgraph "whisperx/assets/"
        MEL[mel_filters.npz "Mel Filterbank Data"]
    end
```

The `mel_filters.npz` file, for instance, likely contains precomputed Mel filterbank coefficients used in audio processing, specifically for generating Mel spectrograms. This file is included in the package distribution via `MANIFEST.in` [MANIFEST.in:1]().

Sources:
- [MANIFEST.in:1-3]()

## `tests/` Directory

The `tests/` directory contains unit and integration tests for the WhisperX codebase. These tests ensure the correctness and reliability of various components.

```mermaid
graph TD
    subgraph "tests/"
        TEST_ALIGN[test_word_timestamp_interpolation.py]
    end
```

The `test_word_timestamp_interpolation.py` file, for example, would contain tests specifically for the word timestamp interpolation logic within the alignment module.

Sources:
- No specific file content provided for `tests/` structure, but its existence and purpose are inferred from the overall project context.

## `.github/` Workflows

The `.github/` directory houses GitHub Actions workflow definitions. These YAML files automate various tasks such as continuous integration (CI), testing, and release processes.

```mermaid
graph TD
    subgraph ".github/workflows/"
        CI[ci.yml "Continuous Integration"]
        RELEASE[release.yml "Release Automation"]
    end
```

The `ci.yml` workflow typically runs tests and linters on every push or pull request, while `release.yml` might handle building and publishing new versions of the package to PyPI or GitHub Releases.

Sources:
- No specific file content provided for `.github/workflows/` structure, but its existence and purpose are inferred from the overall project context.

## Packaging Files

Several files at the root of the repository are crucial for packaging, distribution, and version control.

```mermaid
graph TD
    P[Packaging Files] --> L[LICENSE "License Information"]
    P --> M[MANIFEST.in "Package Data Inclusion"]
    P --> G[.gitignore "Ignored Files for Git"]
```

*   **`LICENSE`**: This file [LICENSE:1-24]() specifies the licensing terms for the WhisperX project, which is the BSD 2-Clause License. It outlines the conditions under which the software can be redistributed and used.
*   **`MANIFEST.in`**: This file [MANIFEST.in:1-3]() is used by `setuptools` to declare non-Python files that should be included in the source distribution of the package. For WhisperX, it ensures that `whisperx/assets/*`, `LICENSE`, and `requirements.txt` are bundled.
*   **`.gitignore`**: This file [.gitignore:1-171]() lists patterns for files and directories that Git should ignore. This typically includes build artifacts (`__pycache__/`, `build/`, `dist/`), environment-specific files (`.env`, `venv/`), test reports (`.pytest_cache/`), and editor-specific configurations. It helps keep the repository clean and focused on source code.

Sources:
- [LICENSE:1-24]()
- [MANIFEST.in:1-3]()
- [.gitignore:1-171]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document guides you through installing WhisperX and configuring your environment for GPU or CPU deployment. It covers system requirements, package installation methods, dependency management, and initial configuration including model downloads and authentication tokens.

For information about using the CLI after installation, see [Command Line Interface](#5.1). For details on the Python API, see [Python API](#5.2). For troubleshooting installation issues, see [Testing](#7.2).

## System Requirements

WhisperX requires specific hardware and software dependencies to function properly. The system is designed to run on both CPU and GPU, with GPU acceleration strongly recommended for production use.

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **GPU** | None (CPU fallback) | NVIDIA GPU with CUDA 12.8 support |
| **GPU Memory** | N/A | 8GB+ for large-v3 model |
| **RAM** | 8GB | 16GB+ |
| **Storage** | 5GB | 10GB+ (for models) |

### Software Requirements

| Requirement | Version | Notes |
|-------------|---------|-------|
| **Python** | 3.10 - 3.13 | Defined in [pyproject.toml:8]() |
| **CUDA Toolkit** | 12.8 | Required for GPU acceleration (cu128) |
| **ffmpeg** | Latest | Required for audio decoding |
| **Operating System** | Linux, macOS, Windows | Platform-specific PyTorch variants |

Sources: [pyproject.toml:8](), [README.md:66-72]()

## Installation Methods Overview

WhisperX provides three installation pathways depending on your use case: simple installation for users, GitHub installation for testing latest features, and developer installation for contributors.

```mermaid
graph TD
    START["User Decision"]
    
    START --> USECASE{"Use Case?"}
    
    USECASE -->|"Production/Basic Use"| SIMPLE["Simple Installation"]
    USECASE -->|"Testing Latest Features"| GITHUB["GitHub Installation"]
    USECASE -->|"Development/Contributing"| DEV["Developer Installation"]
    
    SIMPLE --> PIP["pip install whisperx"]
    SIMPLE --> UVX["uvx whisperx"]
    
    GITHUB --> GITINST["uvx git+https://github.com/m-bain/whisperX.git"]
    
    DEV --> CLONE["git clone https://github.com/m-bain/whisperX.git"]
    CLONE --> SYNC["cd whisperX<br/>uv sync --all-extras --dev"]
    
    PIP --> VERIFY["Verification"]
    UVX --> VERIFY
    GITINST --> VERIFY
    SYNC --> VERIFY
```

**Diagram: Installation Decision Tree**

Sources: [README.md:74-108](), [pyproject.toml:33]()

## CUDA Installation (GPU Acceleration)

GPU acceleration requires the CUDA toolkit to be installed before WhisperX. The project currently targets CUDA 12.8 as specified in the PyTorch download index [pyproject.toml:72]().

### Linux CUDA Setup
The CUDA toolkit 12.8 must be installed following NVIDIA's official guides. On Linux x86_64, the system also requires `triton` [pyproject.toml:25]().

### macOS (CPU Only)
macOS does not support CUDA. The system will automatically install CPU-only PyTorch variants on Darwin platforms through the platform-specific dependency resolution defined in [pyproject.toml:57-62]().

For detailed instructions on GPU vs. CPU specific installations, see [GPU vs CPU Installation](#2.1).

Sources: [README.md:66-72](), [pyproject.toml:25](), [pyproject.toml:55-78]()

## Simple Installation

The recommended installation method for most users. This installs WhisperX from the stable PyPI release.

### Using pip
```bash
pip install whisperx
```
This installs the package and core dependencies like `faster-whisper` [pyproject.toml:13](), `ctranslate2` [pyproject.toml:12](), and `pyannote-audio` [pyproject.toml:18]().

### Using uvx
```bash
uvx whisperx
```
The `uvx` tool manages isolated environments. This method utilizes the CLI entry point defined in the project metadata [pyproject.toml:33]().

### Package Entry Point

```mermaid
graph LR
    PYPI["PyPI Registry<br/>whisperx package"]
    INSTALL["pip/uvx install"]
    SCRIPT["CLI Entry Point"]
    MAIN["whisperx.__main__:cli"]
    
    PYPI --> INSTALL
    INSTALL --> SCRIPT
    SCRIPT --> MAIN
    
    note1["Defined in<br/>pyproject.toml:33"] -.-> SCRIPT
```

**Diagram: Package Installation Flow**

Sources: [README.md:76-86](), [pyproject.toml:11-26](), [pyproject.toml:33]()

## Developer Installation

For contributors who need to modify the code or run tests. This method includes development dependencies and uses editable installation.

```bash
# Clone the repository
git clone https://github.com/m-bain/whisperX.git
cd whisperX

# Install with all extras and dev dependencies using uv
uv sync --all-extras --dev
```

The `uv sync` command:
- Installs all dependencies from [pyproject.toml:11-26]()
- Resolves platform-specific variants using `tool.uv.sources` [pyproject.toml:55-68]()
- Creates/updates the lockfile (if `uv.lock` is not present)
- Installs `pytest` for development [pyproject.toml:30]()

Sources: [README.md:100-108](), [pyproject.toml:30](), [pyproject.toml:55-78]()

## Dependency Resolution Strategy

WhisperX uses a sophisticated dependency resolution strategy via `uv` to handle platform-specific requirements, particularly for PyTorch variants and `torchcodec`.

```mermaid
graph TD
    INSTALL["Installation Triggered"]
    
    INSTALL --> PLATFORM{"Platform Detection"}
    
    PLATFORM -->|"sys_platform == 'darwin'"| MACOS["macOS"]
    PLATFORM -->|"x86_64 Linux/Windows"| X86["x86_64 Desktop"]
    PLATFORM -->|"Linux aarch64"| LARM["Linux ARM64"]
    
    MACOS --> CPUIDX["pytorch-cpu index"]
    X86 --> CUDAIDX["pytorch index (cu128)"]
    LARM --> CPUIDX
    
    CPUIDX --> TORCH_CPU["torch~=2.8.0 (CPU)"]
    CUDAIDX --> TORCH_CUDA["torch~=2.8.0+cu128"]
    
    TORCH_CPU --> CODEC{"torchcodec Support?"}
    TORCH_CUDA --> CODEC
    
    CODEC -->|"Yes (x86_64/Darwin/Win)"| TCODEC["torchcodec>=0.6.0,<0.8.0"]
    CODEC -->|"No (Linux aarch64)"| NOCODEC["Skip torchcodec"]
    
    TCODEC --> DEPS["Core Dependencies"]
    NOCODEC --> DEPS
```

**Diagram: Platform-Specific Dependency Resolution**

### PyTorch Index Configuration
The [pyproject.toml:70-78]() defines custom PyPI indexes for PyTorch:

| Index Name | URL | Platforms |
|------------|-----|-----------|
| `pytorch` | https://download.pytorch.org/whl/cu128 | x86_64 Linux/Windows [pyproject.toml:59]() |
| `pytorch-cpu` | https://download.pytorch.org/whl/cpu | macOS, ARM [pyproject.toml:57-58]() |

### Platform-Specific Constraints
- **torchcodec**: Excluded for Linux aarch64 because no wheels are available [pyproject.toml:45-50]().
- **triton**: Only installed on x86_64 Linux [pyproject.toml:25]().
- **Python Versions**: Supports 3.10 up to 3.13 [pyproject.toml:8]().

For a deeper dive into the specifics of GPU and CPU installation, including PyTorch index selection and platform markers, see [GPU vs CPU Installation](#2.1).

Sources: [pyproject.toml:8](), [pyproject.toml:23-25](), [pyproject.toml:45-50](), [pyproject.toml:55-78]()

## Post-Installation Configuration

### Speaker Diarization Setup
WhisperX uses `pyannote-audio` [pyproject.toml:18]() for diarization. This requires a Hugging Face token.

1.  **Generate Token**: Create a token at Hugging Face settings.
2.  **Accept Agreements**: Visit Hugging Face for `pyannote/segmentation-3.0` and `pyannote/speaker-diarization-3.1`.
3.  **Environment**: The token is typically passed via the `--hf_token` CLI argument or `use_auth_token` in the API.

### Model Downloads
Models are downloaded automatically upon first execution.
- **ASR Models**: Downloaded via `faster-whisper` [pyproject.toml:13]().
- **Alignment Models**: Downloaded via `transformers` [pyproject.toml:24]().
- **Diarization Models**: Downloaded via `huggingface-hub` [pyproject.toml:19]().

For comprehensive details on acquiring and configuring Whisper, alignment, and diarization models, including Hugging Face token requirements and caching, see [Models and Hugging Face Tokens](#2.2).

Sources: [README.md:114-117](), [pyproject.toml:11-26]()

## Verification

### Command Line Verification
```bash
# Check if the entry point is registered
whisperx --help
```

### Python API Verification
```python
import whisperx
import torch

# Verify CUDA visibility
print(f"CUDA available: {torch.cuda.is_available()}")

# Test model loading
model = whisperx.load_model("tiny", device="cpu", compute_type="int8")
print("WhisperX core loaded.")
```

Sources: [pyproject.toml:33](), [pyproject.toml:11-26]()

---

# Page: GPU vs CPU Installation

# GPU vs CPU Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page details WhisperX's platform-specific dependency management, including GPU acceleration with CUDA on Linux x86_64, CPU-only builds for macOS and ARM architectures, PyTorch variant selection (CUDA 12.8 vs CPU), and troubleshooting procedures for cuDNN library loading issues.

## Overview

WhisperX utilizes platform-aware dependency resolution via `uv` to optimize performance based on hardware capabilities. The system automatically selects between CUDA-accelerated and CPU-only PyTorch distributions, configures platform-specific acceleration libraries like `triton`, and manages `torchcodec` compatibility across different architectures.

Sources: [pyproject.toml:1-26](), [pyproject.toml:46-78]()

## Platform Detection and UV Source Overrides

WhisperX implements platform detection through Python environment markers in the `tool.uv.sources` and `tool.uv.index` configurations. This allows the package manager to pull from specific PyTorch wheel indexes based on the host OS and architecture.

```mermaid
flowchart TD
    Start["Dependency Resolution Start"]
    
    CheckPlatform{"Check sys_platform"}
    CheckMachine{"Check platform_machine"}
    
    Darwin["macOS (darwin)"]
    LinuxCheck["Linux System"]
    WindowsCheck["Windows System"]
    
    X86_64["x86_64 / AMD64"]
    ARM["ARM / aarch64"]
    
    CPUMac["PyTorch CPU Build<br/>pytorch-cpu index"]
    GPUX86["PyTorch CUDA Build<br/>pytorch index (cu128)"]
    CPUOther["PyTorch CPU Build<br/>pytorch-cpu index"]
    
    Triton["Include Triton<br/>triton>=3.3.0"]
    NoTriton["Skip Triton"]
    
    Start --> CheckPlatform
    
    CheckPlatform -->|"sys_platform == 'darwin'"| Darwin
    CheckPlatform -->|"sys_platform == 'linux'"| LinuxCheck
    CheckPlatform -->|"sys_platform == 'win32'"| WindowsCheck
    
    Darwin --> CPUMac
    
    LinuxCheck --> CheckMachine
    WindowsCheck --> CheckMachine
    
    CheckMachine -->|"x86_64 or AMD64"| X86_64
    CheckMachine -->|"Other (aarch64)"| ARM
    
    X86_64 --> GPUX86
    X86_64 --> Triton
    
    ARM --> CPUOther
    ARM --> NoTriton
    
    CPUMac --> NoTriton
    CPUOther --> NoTriton
```

### PyTorch Index Selection Logic

The `pyproject.toml` defines two explicit indexes for PyTorch components:

| Index Name | URL | Target Hardware |
|:---|:---|:---|
| `pytorch` | `https://download.pytorch.org/whl/cu128` | NVIDIA GPU (CUDA 12.8) |
| `pytorch-cpu` | `https://download.pytorch.org/whl/cpu` | CPU-only (macOS, ARM Linux) |

The following logic is applied to `torch` and `torchaudio` dependencies:
1. **macOS**: Always uses `pytorch-cpu` [pyproject.toml:57]().
2. **Non-x86_64 Linux/Windows**: Uses `pytorch-cpu` (e.g., Raspberry Pi, Jetson) [pyproject.toml:58]().
3. **x86_64 Linux/Windows**: Uses the `pytorch` index for CUDA 12.8 acceleration [pyproject.toml:59-60]().

Sources: [pyproject.toml:55-78]()

## Platform-Dependent Packages

### Triton Optimization
`triton` is used for high-performance GPU kernels but is restricted to Linux x86_64 environments. It is conditionally installed via environment markers [pyproject.toml:25]() and sourced from the CUDA-enabled `pytorch` index [pyproject.toml:66-68]().

### Torchcodec
`torchcodec` (a dependency for `pyannote-audio`) lacks wheels for Linux `aarch64`. WhisperX uses dependency overrides to ensure it is only attempted on supported platforms: Linux x86_64, macOS, and Windows [pyproject.toml:48-50]().

| Package | Platform Constraint | Source Index |
|:---|:---|:---|
| `triton` | `sys_platform == 'linux' and platform_machine == 'x86_64'` | `pytorch` (cu128) |
| `torchcodec` | `x86_64 Linux`, `darwin`, or `win32` | Default PyPI |

Sources: [pyproject.toml:23-25](), [pyproject.toml:48-50]()

## Memory and GPU Optimization Strategies

WhisperX leverages `ctranslate2` and `faster-whisper` for efficient inference. When deployed on GPU platforms, the following technical configurations are applied:

1. **Compute Type**: The pipeline supports `float16`, `int8_float16`, and `int8` to reduce VRAM usage.
2. **Batched Inference**: Controlled via the `batch_size` parameter in the `transcribe` function.
3. **Resource Cleanup**: The pipeline frequently uses `gc.collect()` and `torch.cuda.empty_cache()` to manage memory between VAD, Alignment, and Diarization stages.

Sources: [pyproject.toml:12-13]()

## cuDNN Troubleshooting

When running on GPU, WhisperX requires cuDNN libraries. Common issues arise when the system cannot locate these libraries or finds a version mismatch.

### 1. Library Loading Errors
**Symptom**: `Unable to load any of {libcudnn_cnn.so.9.1.0, ...}`.

**Solution**: Update the `LD_LIBRARY_PATH` to point to the `nvidia-cudnn-cu12` site-packages directory. This can be done dynamically in Python:

```python
import os
# Example path for Python 3.12
cudnn_path = "/usr/local/lib/python3.12/dist-packages/nvidia/cudnn/lib/"
os.environ['LD_LIBRARY_PATH'] = os.environ.get("LD_LIBRARY_PATH", "") + ":" + cudnn_path
```

### 2. Version Incompatibility
**Symptom**: `RuntimeError: cuDNN version incompatibility: PyTorch was compiled against (9, 10, 2) but found runtime version (9, 2, 1)`.

This happens when a system-level cuDNN (in `LD_LIBRARY_PATH`) conflicts with the bundled cuDNN inside the PyTorch wheel.

**Solution**: Clear the `LD_LIBRARY_PATH` or explicitly set it to the path containing the correct version.

```python
import os
# Force PyTorch to use its bundled cuDNN
os.environ.pop('LD_LIBRARY_PATH', None)
```

## Summary of Architecture Support

| Component | Linux x86_64 | Linux aarch64 | macOS (Intel/M-series) | Windows x86_64 |
|:---|:---:|:---:|:---:|:---:|
| **ASR (faster-whisper)** | ✅ CUDA/CPU | ✅ CPU | ✅ CPU (CoreML/MPS) | ✅ CUDA/CPU |
| **Alignment** | ✅ | ✅ | ✅ | ✅ |
| **Diarization** | ✅ | ✅ | ✅ | ✅ |
| **Triton Kernels** | ✅ | ❌ | ❌ | ❌ |
| **Torchcodec** | ✅ | ❌ | ✅ | ✅ |

Sources: [pyproject.toml:8-26](), [pyproject.toml:48-68]()

---

# Page: Models and Hugging Face Tokens

# Models and Hugging Face Tokens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [whisperx/assets/pytorch_model.bin](whisperx/assets/pytorch_model.bin)
- [whisperx/diarize.py](whisperx/diarize.py)

</details>



This page details how WhisperX acquires and manages the various machine learning models required for its operation, including Whisper ASR models, `wav2vec2` alignment models, and `pyannote` diarization models. It also covers the necessity of Hugging Face tokens for gated models, model caching directories, and bundled assets.

## Model Acquisition Overview

WhisperX leverages several pre-trained models from different sources to perform its tasks:

*   **Whisper ASR Models**: These are the core transcription models, provided by OpenAI and integrated via the `faster-whisper` library. They are downloaded automatically upon first use.
*   **Alignment Models (`wav2vec2`)**: Used for forced alignment to generate accurate word-level timestamps. These models are typically sourced from Hugging Face.
*   **Diarization Models (`pyannote`)**: Employed for speaker diarization, identifying different speakers in an audio stream. These models are also primarily from Hugging Face and often require an authentication token.

The system handles model downloads and caching to ensure efficient subsequent usage.

## Hugging Face Tokens and Gated Models

Some models, particularly those from `pyannote-audio` used for speaker diarization, are hosted on Hugging Face Hub and are "gated." This means access requires a Hugging Face account and an authentication token.

To enable speaker diarization, users must:
1.  Generate a Hugging Face access token (read-only) from [https://huggingface.co/settings/tokens]().
2.  Accept the user agreement for the specific `pyannote` model, such as `pyannote/speaker-diarization-community-1` [README.md:116-117]().

This token is then passed to WhisperX via the `--hf_token` command-line argument [README.md:115-116](). Internally, the `DiarizationPipeline` class receives this token during its initialization [whisperx/diarize.py:95-96](), which is then passed to `Pipeline.from_pretrained()` [whisperx/diarize.py:103]().

```mermaid
graph TD
    A[User] --> B{Generate HF Token};
    B --> C{Accept Model Agreement};
    C --> D[Run WhisperX CLI];
    D -- "--hf_token YOUR_TOKEN" --> E[whisperx.cli.cli()];
    E --> F[whisperx.diarize.DiarizationPipeline.init()];
    F -- "token=YOUR_TOKEN" --> G[pyannote.audio.Pipeline.from_pretrained()];
    G --> H[Download/Load Diarization Model];
```
**Figure 1: Hugging Face Token Flow for Diarization Models**
Sources: [README.md:115-117](), [whisperx/diarize.py:95-96](), [whisperx/diarize.py:103]()

## Model Caching Directories

WhisperX utilizes caching mechanisms to store downloaded models locally, preventing redundant downloads. The `cache_dir` argument is available for specifying a custom location for these cached models.

For instance, the `DiarizationPipeline` constructor accepts a `cache_dir` parameter [whisperx/diarize.py:98](), which is then passed directly to `pyannote.audio.Pipeline.from_pretrained()` [whisperx/diarize.py:103](). This allows users to control where large model files are stored on their system.

## Bundled Assets

WhisperX includes certain assets directly within its package. An example is `whisperx/assets/pytorch_model.bin` [whisperx/assets/pytorch_model.bin:1-71](). While the exact purpose of this specific file is not explicitly detailed in the provided snippets, it indicates that some smaller, specialized models or configuration files might be bundled with the `whisperx` Python package itself, rather than being downloaded from external sources like Hugging Face. These bundled assets are typically used for specific internal functionalities or as fallback mechanisms.

Sources: [whisperx/diarize.py:98](), [whisperx/diarize.py:103](), [whisperx/assets/pytorch_model.bin:1-71]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [whisperx/transcribe.py](whisperx/transcribe.py)

</details>



This document provides an overview of WhisperX's three main processing stages and how they work together as a sequential pipeline. The core functionality is divided into: (1) Automatic Speech Recognition (ASR) with voice activity detection, (2) Forced Alignment for word-level timestamps, and (3) Speaker Diarization for speaker identification. Each stage is conditionally executed and managed by a central orchestrator that handles model lifecycle and memory optimization.

For detailed information about each stage, see:
- Pipeline orchestration and memory management: [Transcription Pipeline](#3.1)
- ASR implementation details: [Automatic Speech Recognition](#3.2)
- Alignment algorithm and models: [Forced Alignment System](#3.3)
- Speaker detection and assignment: [Speaker Diarization](#3.4)

For supporting components like VAD, audio processing, and output formatting, see [Supporting Systems](#4).

## Processing Stage Architecture

WhisperX implements a three-stage sequential pipeline where each stage enriches the transcription with additional information. The stages are:

1. **Transcription Stage**: Converts audio to text with segment-level timestamps using `faster-whisper`.
2. **Alignment Stage** (optional): Refines timestamps to word-level precision using `wav2vec2` models.
3. **Diarization Stage** (optional): Identifies and assigns speakers to words using `pyannote-audio`.

Each stage operates independently and can be enabled or disabled via configuration flags (`no_align`, `diarize`). The orchestrator in `whisperx/transcribe.py` [whisperx/transcribe.py:20-237]() manages the entire workflow, including model loading, processing, and cleanup between stages.

```mermaid
graph TB
    subgraph "Stage1[Stage 1: Transcription]"
        LoadASR["load_model()"]
        VAD["Voice Activity Detection"]
        Transcribe["FasterWhisperPipeline.transcribe()"]
        UnloadASR["Model Cleanup + gc.collect()"]
    end
    
    subgraph "Stage2[Stage 2: Alignment]"
        LoadAlign["load_align_model()"]
        AlignProcess["align()"]
        UnloadAlign["Model Cleanup + gc.collect()"]
    end
    
    subgraph "Stage3[Stage 3: Diarization]"
        LoadDiarize["DiarizationPipeline()"]
        DiarizeProcess["DiarizationPipeline.__call__()"]
        AssignSpeakers["assign_word_speakers()"]
    end
    
    AudioInput["Audio File"] --> LoadASR
    LoadASR --> VAD
    VAD --> Transcribe
    Transcribe --> TranscriptionResult["TranscriptionResult<br/>{segments, language}"]
    TranscriptionResult --> UnloadASR
    
    UnloadASR --> Decision1{"no_align?"}
    Decision1 -->|False| LoadAlign
    Decision1 -->|True| Decision2
    
    LoadAlign --> AlignProcess
    AlignProcess --> AlignedResult["AlignedTranscriptionResult<br/>{segments, word_segments}"]
    AlignedResult --> UnloadAlign
    
    UnloadAlign --> Decision2{"diarize?"}
    Decision2 -->|True| LoadDiarize
    Decision2 -->|False| OutputWriter
    
    LoadDiarize --> DiarizeProcess
    DiarizeProcess --> AssignSpeakers
    AssignSpeakers --> DiarizedResult["Result with speaker labels"]
    DiarizedResult --> OutputWriter["get_writer()"]
    
    OutputWriter --> FinalOutput["ResultWriter.write_result()"]
```

**Sources:** [whisperx/transcribe.py:124-237](), [whisperx/asr.py:106-152](), [whisperx/alignment.py:117-128](), [whisperx/diarize.py:91-113]()

## Pipeline Orchestrator

The `transcribe_task()` function in `whisperx/transcribe.py` [whisperx/transcribe.py:20-237]() serves as the central orchestrator. It coordinates the three stages, manages model lifecycle, and handles memory cleanup between stages. The orchestrator:

- Loads models only when needed for each stage.
- Explicitly unloads models after each stage using `del` and garbage collection.
- Calls `torch.cuda.empty_cache()` to free GPU memory between stages.
- Supports batch processing of multiple audio files.
- Handles language detection and dynamic model switching for alignment.

The orchestrator follows this pattern for each stage:

| Stage | Load Function | Process Function | Result Type | Cleanup |
|-------|--------------|------------------|-------------|---------|
| ASR | `load_model()` | `model.transcribe()` | `TranscriptionResult` | [whisperx/transcribe.py:160-163]() |
| Alignment | `load_align_model()` | `align()` | `AlignedTranscriptionResult` | [whisperx/transcribe.py:203-206]() |
| Diarization | `DiarizationPipeline()` | `diarize_model()` + `assign_word_speakers()` | Speaker-annotated result | Implicit |

**Sources:** [whisperx/transcribe.py:20-237](), [whisperx/asr.py:240-278]()

## Data Flow and Type Evolution

Data structures evolve through the pipeline stages, with each stage adding more detailed information. The type system uses `TypedDict` schemas defined in `whisperx/schema.py` [whisperx/schema.py:1-70]() to ensure type safety.

```mermaid
graph LR
    subgraph "Input"
        Audio["Audio Array<br/>np.ndarray"]
    end
    
    subgraph "Stage1Result[Stage 1 Output]"
        TR["TranscriptionResult"]
        Segments1["segments: List[SingleSegment]"]
        Lang["language: str"]
    end
    
    subgraph "Stage2Result[Stage 2 Output]"
        ATR["AlignedTranscriptionResult"]
        Segments2["segments: List[SingleAlignedSegment]"]
        WordSegs["word_segments: List[SingleWordSegment]"]
    end
    
    subgraph "Stage3Result[Stage 3 Output]"
        DSR["Diarized Result"]
        SegWithSpeaker["segments with speaker field"]
        WordsWithSpeaker["words with speaker field"]
        Embeddings["speaker_embeddings (optional)"]
    end
    
    Audio --> TR
    TR --> Segments1
    TR --> Lang
    
    Segments1 --> ATR
    Lang --> ATR
    ATR --> Segments2
    ATR --> WordSegs
    
    Segments2 --> DSR
    WordSegs --> DSR
    DSR --> SegWithSpeaker
    DSR --> WordsWithSpeaker
    DSR --> Embeddings
```

### Type Definitions

The core data structures defined in `whisperx/schema.py` are:

- **`SingleSegment`** [whisperx/schema.py:23-31](): A segment containing `start`, `end`, and `text`.
- **`TranscriptionResult`** [whisperx/schema.py:56-62](): Output from ASR stage containing segments and language code.
- **`SingleWordSegment`** [whisperx/schema.py:4-12](): A single word with `start`, `end`, `word`, and alignment `score`.
- **`SingleAlignedSegment`** [whisperx/schema.py:44-54](): Extends `SingleSegment` with a `words` list (of `SingleWordSegment`) and optional `chars`.
- **`AlignedTranscriptionResult`** [whisperx/schema.py:64-70](): Output from alignment stage containing aligned segments and a flattened `word_segments` list.

After diarization, segments and words gain an additional `speaker` field dynamically added by `assign_word_speakers()` in `whisperx/diarize.py` [whisperx/diarize.py:185-236]().

**Sources:** [whisperx/schema.py:1-70](), [whisperx/transcribe.py:189-198](), [whisperx/diarize.py:185-236]()

## Memory Management Strategy

WhisperX implements aggressive memory management to handle large models sequentially on GPU-constrained systems. The orchestrator implements explicit cleanup between stages:

```python
# After ASR stage
del model
gc.collect()
torch.cuda.empty_cache()

# After Alignment stage
del align_model
gc.collect()
torch.cuda.empty_cache()
```

This three-step cleanup process removes Python references, forces garbage collection, and releases cached GPU memory back to CUDA. This allows the complete pipeline to run on GPUs with limited VRAM (e.g., 4GB-8GB) by ensuring only one heavy model is resident at a time.

**Sources:** [whisperx/transcribe.py:160-163](), [whisperx/transcribe.py:203-206]()

## Conditional Processing Logic

The orchestrator uses boolean flags to control which stages execute:

| Flag | Logic | Effect | Default |
|------|-------|--------|---------|
| `no_align` | [whisperx/transcribe.py:45]() | Skip alignment stage | False |
| `diarize` | [whisperx/transcribe.py:60]() | Enable diarization stage | False |
| `task == "translate"` | [whisperx/transcribe.py:47-49]() | Forces `no_align=True` | N/A |

**Translation Constraint:** When `task="translate"`, alignment is automatically disabled [whisperx/transcribe.py:47-49]() because translated text cannot be aligned back to the original audio's phonemes via the CTC-based alignment system.

**Language-Aware Alignment:** The alignment stage detects language changes between audio files and dynamically loads the appropriate language-specific model [whisperx/transcribe.py:180-187]():

```python
if result.get("language", "en") != align_metadata["language"]:
    # load new language
    align_model, align_metadata = load_align_model(
        result["language"], device, model_dir=model_dir, model_cache_only=model_cache_only
    )
```

**Sources:** [whisperx/transcribe.py:45-49](), [whisperx/transcribe.py:180-188]()

## Integration Points

The orchestrator integrates with core modules through defined function calls:

- **ASR**: `load_model` from `whisperx.asr` [whisperx/transcribe.py:10]().
- **Alignment**: `load_align_model` and `align` from `whisperx.alignment` [whisperx/transcribe.py:9]().
- **Diarization**: `DiarizationPipeline` and `assign_word_speakers` from `whisperx.diarize` [whisperx/transcribe.py:12]().
- **Audio**: `load_audio` from `whisperx.audio` [whisperx/transcribe.py:11]().
- **Output**: `get_writer` from `whisperx.utils` [whisperx/transcribe.py:14]().

**Sources:** [whisperx/transcribe.py:9-15]()

## Processing Loop Structure

For batch processing, the orchestrator uses a consistent loop pattern:

1. **ASR Loop** [whisperx/transcribe.py:147-158](): Process all audio files through transcription.
2. **Alignment Loop** [whisperx/transcribe.py:166-201](): Process all results through alignment, reloading models if the language changes.
3. **Diarization Loop** [whisperx/transcribe.py:208-233](): Process all results through diarization and speaker assignment.

This structure allows efficient batch processing with model reuse while maintaining memory boundaries between stages.

**Sources:** [whisperx/transcribe.py:147-237]()

---

# Page: Transcription Pipeline

# Transcription Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisperx/transcribe.py](whisperx/transcribe.py)

</details>



## Overview

The WhisperX Transcription Pipeline is a multi-stage workflow designed to produce time-accurate transcriptions with word-level timestamps and speaker labels. Orchestrated primarily by `transcribe.py`, the pipeline manages the lifecycle of various machine learning models (VAD, ASR, Alignment, and Diarization) to optimize for both accuracy and GPU memory efficiency.

For detailed information about individual components, see:
- Automatic Speech Recognition [ASR](3.2)
- Forced Alignment System [Alignment](3.3)
- Speaker Diarization [Diarization](3.4)
- Voice Activity Detection [VAD](4.1)

## Pipeline Architecture

The pipeline follows a sequential "Load-Process-Unload" model. This three-phase approach ensures that only the necessary models for the current task occupy GPU memory, which is critical for processing long audio files on consumer hardware.

### Pipeline Flow Diagram

```mermaid
flowchart TD
    subgraph "Stage 1: ASR & VAD"
    A1["load_model()"] --> A2["model.transcribe()"]
    A2 --> A3["del model & gc.collect()"]
    end

    subgraph "Stage 2: Alignment"
    B1["load_align_model()"] --> B2["align()"]
    B2 --> B3["del align_model & gc.collect()"]
    end

    subgraph "Stage 3: Diarization"
    C1["DiarizationPipeline()"] --> C2["diarize_model(audio)"]
    C2 --> C3["assign_word_speakers()"]
    end

    subgraph "Stage 4: Output"
    D1["get_writer()"] --> D2["writer.write_result()"]
    end

    A3 --> B1
    B3 --> C1
    C3 --> D1
```
**Sources:** [whisperx/transcribe.py:127-238]()

## Detailed Pipeline Implementation

The pipeline is orchestrated by the `transcribe_task` function, which parses arguments and executes the stages in sequence.

### Code Entity Mapping

This diagram associates high-level pipeline stages with the specific classes and functions defined in the codebase.

```mermaid
classDiagram
    class transcribe_py {
        <<module>>
        +transcribe_task(args, parser)
    }
    class ASR_Stage {
        +load_model()
        +FasterWhisperPipeline.transcribe()
    }
    class Align_Stage {
        +load_align_model()
        +align()
    }
    class Diarize_Stage {
        +DiarizationPipeline()
        +assign_word_speakers()
    }
    class Output_Stage {
        +get_writer()
        +ResultWriter.write_result()
    }

    transcribe_py ..> ASR_Stage : Orchestrates
    transcribe_py ..> Align_Stage : Orchestrates
    transcribe_py ..> Diarize_Stage : Orchestrates
    transcribe_py ..> Output_Stage : Orchestrates
```
**Sources:** [whisperx/transcribe.py:20-238]()

### Stage 1: VAD & ASR Loop
The first phase loads the Whisper model and the VAD (Voice Activity Detection) system. The `load_model` function [whisperx/transcribe.py:127-145]() initializes a `FasterWhisperPipeline`.

1.  **Audio Loading**: Audio is loaded via `load_audio` [whisperx/transcribe.py:148]().
2.  **Transcription**: The `model.transcribe` method [whisperx/transcribe.py:151-157]() performs batched inference. It uses VAD to segment audio and Whisper to transcribe each segment.
3.  **Cleanup**: Immediately after the loop, the model is deleted, and `torch.cuda.empty_cache()` is called [whisperx/transcribe.py:161-163]() to free memory for the next stage.

### Stage 2: Forced Alignment
If alignment is enabled (default), the pipeline enters the second phase.

1.  **Model Selection**: `load_align_model` [whisperx/transcribe.py:169-171]() selects a phoneme-based model (e.g., Wav2Vec2) based on the detected language.
2.  **Alignment**: The `align` function [whisperx/transcribe.py:192-200]() takes the transcription segments and the raw audio to generate precise word-level and character-level timestamps using CTC alignment.
3.  **Language Switching**: If multiple audio files are processed and languages differ, the pipeline dynamically reloads the correct alignment model [whisperx/transcribe.py:181-188]().

### Stage 3: Speaker Diarization
This optional stage identifies "who spoke when."

1.  **Diarization Pipeline**: The `DiarizationPipeline` [whisperx/transcribe.py:214-216]() uses `pyannote.audio` to cluster speaker embeddings.
2.  **Speaker Assignment**: The `assign_word_speakers` function [whisperx/transcribe.py:228-230]() maps the speaker segments produced by the diarization model to the word-level segments produced by the alignment stage.

### Stage 4: Result Writing
The final stage uses a `ResultWriter` obtained via `get_writer` [whisperx/transcribe.py:114](). It formats the `TranscriptionResult` or `AlignedTranscriptionResult` into files like `.srt`, `.vtt`, or `.json`.

**Sources:** [whisperx/transcribe.py:124-238]()

## Resource Management

WhisperX implements aggressive resource management to prevent Out-of-Memory (OOM) errors:

| Action | Code Reference | Purpose |
| :--- | :--- | :--- |
| **Model Deletion** | `del model` | Removes the Python object reference. |
| **Garbage Collection** | `gc.collect()` | Forces Python to reclaim unreachable memory. |
| **CUDA Cache Clear** | `torch.cuda.empty_cache()` | Releases the PyTorch caching allocator's reserved memory back to the GPU. |

**Sources:** [whisperx/transcribe.py:161-163](), [whisperx/transcribe.py:204-206](), [whisperx/transcribe.py:235-237]()

## Data Flow Summary

The pipeline transforms data through several specialized `TypedDict` schemas:

1.  **`TranscriptionResult`**: Initial output from ASR, containing segment-level text and timestamps [whisperx/transcribe.py:13]().
2.  **`AlignedTranscriptionResult`**: Enhanced result containing `word_segments` with precise start/end times [whisperx/transcribe.py:13]().
3.  **Diarized Output**: The final result where `SingleWordSegment` entries include a `speaker` field.

**Sources:** [whisperx/transcribe.py:13](), [whisperx/transcribe.py:151-157]()

---

# Page: Automatic Speech Recognition

# Automatic Speech Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisperx/asr.py](whisperx/asr.py)

</details>



## Purpose and Scope

This document covers the Automatic Speech Recognition (ASR) subsystem in WhisperX, which performs the core speech-to-text transcription using optimized faster-whisper models. The ASR system provides batched inference, VAD-based segmentation, and language detection capabilities.

For information about the complete transcription orchestration that coordinates ASR with other stages, see [Transcription Pipeline](#3.1). For details on the alignment system that refines ASR timestamps to word-level accuracy, see [Forced Alignment System](#3.3). For VAD implementation details, see [Voice Activity Detection](#4.1).

**Sources:** [whisperx/asr.py:1-442]()

---

## System Architecture

The ASR subsystem consists of two primary classes that work together to provide efficient batched transcription:

```mermaid
graph TB
    subgraph "ASR Module (asr.py)"
        LoadModel["load_model()<br/>Lines 304-443"]
        WhisperModel["WhisperModel<br/>Lines 31-105"]
        FasterWhisperPipeline["FasterWhisperPipeline<br/>Lines 106-302"]
        DetectLang["detect_language()<br/>Lines 289-301"]
        Transcribe["transcribe()<br/>Lines 192-287"]
    end
    
    subgraph "VAD Integration"
        VadBase["Vad (base class)"]
        Pyannote["Pyannote"]
        Silero["Silero"]
    end
    
    subgraph "External Dependencies"
        FasterWhisper["faster_whisper.WhisperModel"]
        CTranslate2["ctranslate2.StorageView"]
        HFPipeline["transformers.Pipeline"]
        Tokenizer["faster_whisper.Tokenizer"]
    end
    
    subgraph "Data Flow"
        AudioInput["Audio numpy array"]
        VADSegments["VAD segments"]
        MelFeatures["Log-Mel spectrograms"]
        BatchedInference["Batched CTranslate2<br/>inference"]
        TextOutput["Transcription segments"]
    end
    
    LoadModel --> WhisperModel
    LoadModel --> FasterWhisperPipeline
    LoadModel --> VadBase
    
    WhisperModel --> FasterWhisper
    WhisperModel --> CTranslate2
    
    FasterWhisperPipeline --> HFPipeline
    FasterWhisperPipeline --> WhisperModel
    FasterWhisperPipeline --> Tokenizer
    FasterWhisperPipeline --> DetectLang
    FasterWhisperPipeline --> Transcribe
    
    VadBase --> Pyannote
    VadBase --> Silero
    FasterWhisperPipeline --> VadBase
    
    AudioInput --> VADSegments
    VADSegments --> MelFeatures
    MelFeatures --> BatchedInference
    BatchedInference --> TextOutput
```

**Sources:** [whisperx/asr.py:31-442]()

---

## Core Classes

### WhisperModel

The `WhisperModel` class extends `faster_whisper.WhisperModel` to provide batched inference capabilities, which is the key optimization enabling high-speed transcription.

**Key Methods:**

| Method | Line Numbers | Purpose |
|--------|--------------|---------|
| `generate_segment_batched()` | [whisperx/asr.py:37-93]() | Generates transcriptions for a batch of audio segments simultaneously |
| `encode()` | [whisperx/asr.py:95-104]() | Encodes audio features to CTranslate2 storage format, handling multi-GPU offloading |

The batched inference works by:
1. Encoding all features in a batch at once via `encode()` [whisperx/asr.py:95-104](). If multiple GPUs are used, output is moved to CPU to allow flexible job handling [whisperx/asr.py:98]().
2. Generating the same prompt for all samples in the batch [whisperx/asr.py:52-58]().
3. Calling `self.model.generate()` with the encoder output and replicated prompts [whisperx/asr.py:62-74]().
4. Decoding all token sequences in parallel via `tokenizer.tokenizer.decode_batch()` [whisperx/asr.py:84-91]().

**Important:** This implementation only works in `without_timestamps=True` mode, as batched inference requires uniform prompt structure across all samples [whisperx/asr.py:33-35]().

**Sources:** [whisperx/asr.py:31-105]()

### FasterWhisperPipeline

The `FasterWhisperPipeline` class implements the Hugging Face `Pipeline` interface to provide a standardized API for the transcription workflow. This class orchestrates VAD, feature extraction, batched inference, and result assembly.

**Constructor Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model` | `WhisperModel` | The underlying Whisper model instance |
| `vad` | `Vad` | Voice activity detection model |
| `vad_params` | `dict` | VAD configuration (onset, offset, chunk_size) |
| `options` | `TranscriptionOptions` | ASR decoding options (beam size, patience, etc.) |
| `tokenizer` | `Tokenizer` | Language-specific tokenizer (optional) |
| `language` | `str` | Pre-set language code (optional) |
| `suppress_numerals` | `bool` | Whether to suppress numeric token generation |

**Sources:** [whisperx/asr.py:106-152]()

---

## Model Loading and Initialization

The `load_model()` function is the primary entry point for creating an ASR pipeline. It handles model downloading, device placement, VAD initialization, and configuration merging.

```mermaid
flowchart TD
    Start["load_model() called"]
    
    CheckLang{"Language<br/>specified?"}
    CreateModel["Create WhisperModel<br/>Lines 340-346"]
    CreateTokenizer["Create Tokenizer<br/>Lines 347-351"]
    
    MergeASR["Merge ASR options<br/>Lines 353-389"]
    MergeVAD["Merge VAD options<br/>Lines 391-398"]
    
    CheckVADModel{"vad_model<br/>provided?"}
    CheckVADMethod{"vad_method"}
    
    UsePyannote["Initialize Pyannote<br/>Lines 408-412"]
    UseSilero["Initialize Silero<br/>Lines 405-406"]
    UseProvidedVAD["Use provided vad_model<br/>Lines 401-403"]
    
    CreatePipeline["Create FasterWhisperPipeline<br/>Lines 416-424"]
    Return["Return pipeline"]
    
    Start --> CheckLang
    CheckLang -->|".en suffix or<br/>lang provided"| CreateTokenizer
    CheckLang -->|"No language"| CreateModel
    CreateTokenizer --> CreateModel
    
    CreateModel --> MergeASR
    MergeASR --> MergeVAD
    
    MergeVAD --> CheckVADModel
    CheckVADModel -->|"Yes"| UseProvidedVAD
    CheckVADModel -->|"No"| CheckVADMethod
    
    CheckVADMethod -->|"pyannote"| UsePyannote
    CheckVADMethod -->|"silero"| UseSilero
    
    UseProvidedVAD --> CreatePipeline
    UsePyannote --> CreatePipeline
    UseSilero --> CreatePipeline
    
    CreatePipeline --> Return
```

**Default ASR Options:** The function defines comprehensive default options at [whisperx/asr.py:353-381](), including:

- `beam_size=5`: Beam search width for decoding
- `without_timestamps=True`: Enables batched inference
- `condition_on_previous_text=False`: Reduces hallucination
- `suppress_blank=True`: Removes blank outputs
- `temperature` fallback: `[0.0, 0.2, 0.4, 0.6, 0.8, 1.0]`

**Default VAD Options:** Configured at [whisperx/asr.py:391-398]():

- `vad_onset=0.500`: Threshold for speech start detection
- `vad_offset=0.363`: Threshold for speech end detection  
- `chunk_size=30`: Maximum segment duration in seconds

**Sources:** [whisperx/asr.py:304-442]()

---

## Batched Inference Mechanism

The core performance optimization in WhisperX comes from batched processing enabled by `WhisperModel.generate_segment_batched()`.

### Feature Encoding

The pipeline converts audio segments to log-Mel spectrograms in the `preprocess()` method:

```mermaid
flowchart LR
    Audio["Audio waveform<br/>(numpy array)"]
    LogMel["log_mel_spectrogram()<br/>Lines 162-166"]
    Features["Log-Mel features<br/>(n_mels × frames)"]
    Batch["Batched features<br/>(batch_size × n_mels × frames)"]
    
    Audio --> LogMel
    LogMel --> Features
    Features --> Batch
```

The number of mel bands (`n_mels`) is determined by the model's `feature_size` parameter, defaulting to 80 [whisperx/asr.py:161-164]().

### Batch Generation

The `generate_segment_batched()` method processes multiple segments simultaneously:

1. **Prompt Generation** [whisperx/asr.py:47-58](): Creates a single prompt including optional `initial_prompt` text.
2. **Encoder Forward Pass** [whisperx/asr.py:60](): Encodes all features in one batch.
3. **Parallel Decoding** [whisperx/asr.py:62-74](): Generates text for all segments with beam search.
4. **Log-probability Calculation** [whisperx/asr.py:78-82](): Calculates average log-probabilities for the generated sequences.
5. **Token Decoding** [whisperx/asr.py:84-91](): Converts token IDs back to text using the tokenizer's batch decoder.

The prompt is replicated for each batch element via `[prompt] * batch_size` [whisperx/asr.py:64](), ensuring uniform processing.

**Sources:** [whisperx/asr.py:37-93, 159-171]()

---

## VAD Integration

The ASR pipeline uses Voice Activity Detection to identify speech regions before transcription, reducing hallucination and enabling efficient batching.

### VAD Processing Flow

```mermaid
sequenceDiagram
    participant T as transcribe()
    participant V as VAD Model
    participant M as merge_chunks()
    participant D as data() generator
    participant P as Pipeline
    
    T->>V: Preprocess audio<br/>Lines 217-221
    V->>T: Return waveform
    
    T->>V: Call VAD model<br/>Line 223
    V->>T: Return VAD segments
    
    T->>M: Merge segments<br/>Lines 224-229
    M->>T: Return merged segments
    
    T->>D: Create data generator<br/>Lines 207-212
    
    loop For each segment
        D->>P: Yield audio chunk
        P->>D: Return transcription
    end
```

### VAD Model Selection

The system supports two VAD implementations, chosen via the `vad_method` parameter in `load_model()`:

| VAD Method | Class | Device Support | Lines |
|------------|-------|----------------|-------|
| `pyannote` | `Pyannote` | CPU, CUDA | [whisperx/asr.py:408-412]() |
| `silero` | `Silero` | CPU, CUDA | [whisperx/asr.py:405-406]() |

The pipeline automatically handles VAD preprocessing based on the model type:
- If `vad_model` is a `Vad` subclass, uses its `preprocess_audio()` and `merge_chunks()` methods [whisperx/asr.py:216-218]()
- Otherwise, defaults to `Pyannote` static methods [whisperx/asr.py:220-221]()

### Segment Merging

VAD segments are merged according to `chunk_size`, `vad_onset`, and `vad_offset` parameters [whisperx/asr.py:224-229](). This produces segments that:
- Are at most `chunk_size` seconds long
- Respect speech boundaries detected by VAD
- Minimize silent gaps within segments

**Sources:** [whisperx/asr.py:207-229, 391-414]()

---

## Language Detection

When no language is specified at initialization, the pipeline performs automatic language detection using the first 30 seconds of audio.

### Detection Process

The `detect_language()` method implements the following algorithm [whisperx/asr.py:289-301]():

1. Extract first 30 seconds (N_SAMPLES) of audio.
2. Compute log-Mel spectrogram with appropriate padding.
3. Encode features using the Whisper encoder.
4. Call CTranslate2's `detect_language()` on encoder output.
5. Return the highest-probability language code.

The detected language code and probability are logged for debugging [whisperx/asr.py:300]().

### Language Handling in Transcription

During `transcribe()`, language handling follows this logic [whisperx/asr.py:230-248]():

```mermaid
flowchart TD
    CheckTokenizer{"tokenizer<br/>exists?"}
    
    CheckPreset{"preset_language<br/>set?"}
    DetectLang["Detect language<br/>Line 231"]
    UsePreset["Use preset language"]
    UseTokenizerLang["Use tokenizer.language_code<br/>Line 240"]
    
    CheckParams{"task or language<br/>changed?"}
    CreateNew["Create new Tokenizer<br/>Lines 243-248"]
    UseExisting["Use existing tokenizer"]
    
    Transcribe["Transcribe segments"]
    
    CheckTokenizer -->|"No"| CheckPreset
    CheckTokenizer -->|"Yes"| UseTokenizerLang
    
    CheckPreset -->|"No"| DetectLang
    CheckPreset -->|"Yes"| UsePreset
    
    DetectLang --> CreateNew
    UsePreset --> CreateNew
    UseTokenizerLang --> CheckParams
    
    CheckParams -->|"Yes"| CreateNew
    CheckParams -->|"No"| UseExisting
    
    UseExisting --> Transcribe
    CreateNew --> Transcribe
```

After transcription completes, if `preset_language` is None, the tokenizer is set to None [whisperx/asr.py:280-281]() to enable per-file language detection on subsequent calls.

**Sources:** [whisperx/asr.py:230-248, 289-301]()

---

## Transcription Pipeline

The `transcribe()` method orchestrates the complete ASR workflow from audio input to segmented transcription output.

### Method Signature

```python
def transcribe(
    audio: Union[str, np.ndarray],
    batch_size: Optional[int] = None,
    num_workers: int = 0,
    language: Optional[str] = None,
    task: Optional[str] = None,
    chunk_size: int = 30,
    print_progress: bool = False,
    combined_progress: bool = False,
    verbose: bool = False,
) -> TranscriptionResult
```

**Sources:** [whisperx/asr.py:192-203]()

### Pipeline Execution Flow

The `transcribe` method loads audio (if a path is provided), runs VAD to identify speech segments, and then passes those segments through the batched inference pipeline [whisperx/asr.py:204-261](). Results are aggregated into a final list of segments [whisperx/asr.py:271-277]().

### Data Generator

The internal `data()` generator function [whisperx/asr.py:207-212]() yields audio chunks corresponding to VAD segments:

- Converts segment start/end times from seconds to sample indices.
- Slices the audio array using sample rate conversion: `int(seg['start'] * SAMPLE_RATE)`.
- Yields dictionaries with `'inputs'` key containing audio segments.

### Output Format

The method returns a `TranscriptionResult` dictionary [whisperx/asr.py:287]() with structure:

```python
{
    "segments": List[SingleSegment],  # List of transcribed segments
    "language": str                    # Detected or specified language code
}
```

Each `SingleSegment` contains [whisperx/asr.py:271-277]():
- `"text"`: Transcribed text content.
- `"start"`: Segment start time in seconds (rounded to 3 decimals).
- `"end"`: Segment end time in seconds (rounded to 3 decimals).

**Sources:** [whisperx/asr.py:192-287]()

---

## Numeral Suppression

The ASR system includes an optional feature to suppress generation of numeric and currency tokens, reducing errors in applications where numbers are problematic.

### Token Identification

The `find_numeral_symbol_tokens()` function [whisperx/asr.py:22-29]() identifies tokens containing characters in `"0123456789%$£"`:

1. Iterates through all token IDs below `tokenizer.eot`.
2. Decodes each token and strips leading spaces.
3. Checks for presence of numeral/symbol characters.
4. Returns list of matching token IDs.

### Suppression Activation

When `suppress_numerals=True` in `load_model()` [whisperx/asr.py:386-387]():

1. Store original `suppress_tokens` list [whisperx/asr.py:251]().
2. Find numeral/symbol tokens using current tokenizer [whisperx/asr.py:252]().
3. Merge with existing suppress_tokens and deduplicate [whisperx/asr.py:254-255]().
4. Create new TranscriptionOptions with merged list [whisperx/asr.py:256]().
5. After transcription, restore original suppress_tokens [whisperx/asr.py:284-285]().

**Sources:** [whisperx/asr.py:22-29, 250-256, 284-285]()

---

## Configuration Reference

### TranscriptionOptions Parameters

The following table documents the default ASR configuration options defined at [whisperx/asr.py:353-381]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `beam_size` | `5` | Number of beams for beam search decoding |
| `best_of` | `5` | Number of candidates when sampling |
| `patience` | `1.0` | Beam search patience factor |
| `length_penalty` | `1.0` | Exponential length penalty |
| `repetition_penalty` | `1.0` | Penalty for repeated tokens |
| `no_repeat_ngram_size` | `0` | Size of n-grams to prevent repetition |
| `temperatures` | `[0.0, 0.2, ..., 1.0]` | Temperature fallback sequence |
| `compression_ratio_threshold` | `2.4` | Threshold for compression ratio detection |
| `log_prob_threshold` | `-1.0` | Minimum log probability threshold |
| `no_speech_threshold` | `0.6` | Threshold for no-speech detection |
| `condition_on_previous_text` | `False` | Whether to condition on previous context |
| `initial_prompt` | `None` | Optional prompt text |
| `suppress_blank` | `True` | Suppress blank outputs |
| `suppress_tokens` | `[-1]` | Token IDs to suppress |
| `without_timestamps` | `True` | Disable timestamp prediction (required for batching) |

### Device Configuration

The pipeline automatically handles device placement based on the `device` parameter:

- **String device** (e.g., `"cuda"`, `"cpu"`): Converted to `torch.device` [whisperx/asr.py:141]().
- **Negative device index**: Interpreted as CPU [whisperx/asr.py:143]().
- **Positive device index**: Interpreted as CUDA device number [whisperx/asr.py:145]().
- **torch.device object**: Used directly [whisperx/asr.py:139]().

For VAD models using Pyannote, device string is converted to format `"cuda:{device_index}"` [whisperx/asr.py:408-412]().

**Sources:** [whisperx/asr.py:133-147, 353-381, 408-412]()

---

# Page: Forced Alignment System

# Forced Alignment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_word_timestamp_interpolation.py](tests/test_word_timestamp_interpolation.py)
- [whisperx/alignment.py](whisperx/alignment.py)
- [whisperx/utils.py](whisperx/utils.py)

</details>



## Purpose and Scope

This document describes WhisperX's forced alignment system, which refines the utterance-level timestamps from ASR transcription to precise word-level and character-level timestamps. The system uses phoneme-based Wav2Vec2 models and CTC (Connectionist Temporal Classification) alignment to map transcribed text to audio waveforms at the frame level.

For information about the ASR transcription stage that precedes alignment, see [Automatic Speech Recognition](#3.2). For information about the overall pipeline orchestration, see [Transcription Pipeline](#3.1).

**Sources:** [whisperx/alignment.py:1-25]()

---

## System Overview

The forced alignment system bridges the gap between Whisper's utterance-level timestamps and precise word boundaries. Whisper typically produces segments with timestamps like `[0.0s - 5.2s]` for an entire sentence, but alignment refines this to individual word timestamps like `"hello": [0.0s - 0.3s]`, `"world": [0.4s - 0.8s]`.

### Architecture

```mermaid
graph TB
    subgraph Input["Input from ASR"]
        TranscriptResult["TranscriptionResult<br/>{segments, language}"]
        AudioData["Audio Waveform<br/>16kHz mono"]
    end
    
    subgraph ModelLoading["Model Loading - load_align_model()"]
        LanguageDetection["language_code parameter<br/>e.g., 'en', 'ja', 'zh'"]
        ModelSelection["Model Selection Logic"]
        TorchAudioModels["torchaudio.pipelines<br/>DEFAULT_ALIGN_MODELS_TORCH"]
        HFModels["Wav2Vec2ForCTC.from_pretrained()<br/>DEFAULT_ALIGN_MODELS_HF"]
        LoadedModel["Wav2Vec2ForCTC<br/>+ align_metadata dict"]
    end
    
    subgraph AlignmentCore["Alignment Process - align()"]
        Preprocessing["segment_data preprocessing<br/>clean_char, clean_cdx, clean_wdx"]
        TokenMapping["model_dictionary mapping<br/>char.lower() -> token_id"]
        CTCInference["model(waveform_segment)<br/>emissions log_softmax"]
        Trellis["get_trellis(emission, tokens, blank_id)"]
        Backtrack["backtrack_beam(trellis, emission, tokens)"]
        MergeRepeats["merge_repeats(path, text_clean)"]
    end
    
    subgraph Refinement["Timestamp Refinement"]
        CharAlignment["char_segments_arr DataFrame<br/>char, start, end, score, word-idx"]
        WordAggregation["Group by word-idx<br/>min(start), max(end), mean(score)"]
        SentenceSplitting["nltk_load Punkt tokenizer<br/>sentence_spans"]
        Interpolation["interpolate_nans(method)"]
    end
    
    subgraph Output["Output"]
        AlignedResult["AlignedTranscriptionResult<br/>{segments, word_segments}"]
    end
    
    TranscriptResult --> Preprocessing
    AudioData --> CTCInference
    LanguageDetection --> ModelSelection
    ModelSelection --> TorchAudioModels
    ModelSelection --> HFModels
    TorchAudioModels --> LoadedModel
    HFModels --> LoadedModel
    
    Preprocessing --> TokenMapping
    TokenMapping --> CTCInference
    LoadedModel --> CTCInference
    CTCInference --> Trellis
    Trellis --> Backtrack
    Backtrack --> MergeRepeats
    MergeRepeats --> CharAlignment
    
    CharAlignment --> WordAggregation
    WordAggregation --> SentenceSplitting
    SentenceSplitting --> Interpolation
    Interpolation --> AlignedResult
```

**Sources:** [whisperx/alignment.py:117-389]()

---

## Model Selection and Loading

### Supported Languages

WhisperX maintains two model registries for alignment. TorchAudio provides highly optimized models for 5 primary languages, while HuggingFace extends support to 30+ additional languages.

| Source | Languages | Model Type | Notes |
|--------|-----------|------------|-------|
| TorchAudio | en, fr, de, es, it | Pre-bundled pipelines | Fastest loading, optimized |
| HuggingFace | 30+ languages | Wav2Vec2 checkpoints | Broader coverage, requires download |

**Languages with TorchAudio models:**

```python
DEFAULT_ALIGN_MODELS_TORCH = {
    "en": "WAV2VEC2_ASR_BASE_960H",
    "fr": "VOXPOPULI_ASR_BASE_10K_FR",
    "de": "VOXPOPULI_ASR_BASE_10K_DE",
    "es": "VOXPOPULI_ASR_BASE_10K_ES",
    "it": "VOXPOPULI_ASR_BASE_10K_IT",
}
```

**Sources:** [whisperx/alignment.py:32-38]()

**Languages with HuggingFace models (selected examples):**

```python
DEFAULT_ALIGN_MODELS_HF = {
    "ja": "jonatasgrosman/wav2vec2-large-xlsr-53-japanese",
    "zh": "jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn",
    "nl": "jonatasgrosman/wav2vec2-large-xlsr-53-dutch",
    "uk": "Yehor/wav2vec2-xls-r-300m-uk-with-small-lm",
    "pt": "jonatasgrosman/wav2vec2-large-xlsr-53-portuguese",
    "ar": "jonatasgrosman/wav2vec2-large-xlsr-53-arabic",
    "cs": "comodoro/wav2vec2-xls-r-300m-cs-250",
    "ru": "jonatasgrosman/wav2vec2-large-xlsr-53-russian",
    "pl": "jonatasgrosman/wav2vec2-large-xlsr-53-polish",
    "hu": "jonatasgrosman/wav2vec2-large-xlsr-53-hungarian",
    "fi": "jonatasgrosman/wav2vec2-large-xlsr-53-finnish",
    "fa": "jonatasgrosman/wav2vec2-large-xlsr-53-persian",
    "el": "jonatasgrosman/wav2vec2-large-xlsr-53-greek",
    "tr": "mpoyraz/wav2vec2-xls-r-300m-cv7-turkish",
    "da": "saattrupdan/wav2vec2-xls-r-300m-ftspeech",
    "he": "imvladikon/wav2vec2-xls-r-300m-hebrew",
    "vi": 'nguyenvulebinh/wav2vec2-base-vi-vlsp2020',
    "ko": "kresnik/wav2vec2-large-xlsr-korean",
    "ur": "kingabzpro/wav2vec2-large-xls-r-300m-Urdu",
    "te": "anuragshas/wav2vec2-large-xlsr-53-telugu",
    "hi": "theainerd/Wav2Vec2-large-xlsr-hindi",
    "ca": "softcatala/wav2vec2-large-xlsr-catala",
    "ml": "gvs/wav2vec2-large-xlsr-malayalam",
    "no": "NbAiLab/nb-wav2vec2-1b-bokmaal-v2",
    "nn": "NbAiLab/nb-wav2vec2-1b-nynorsk",
    "sk": "comodoro/wav2vec2-xls-r-300m-sk-cv8",
    "sl": "anton-l/wav2vec2-large-xlsr-53-slovenian",
    "hr": "classla/wav2vec2-xls-r-parlaspeech-hr",
    "ro": "gigant/romanian-wav2vec2",
    "eu": "stefan-it/wav2vec2-large-xlsr-53-basque",
    "gl": "ifrz/wav2vec2-large-xlsr-galician",
    "ka": "xsway/wav2vec2-large-xlsr-georgian",
    "lv": "jimregan/wav2vec2-large-xlsr-latvian-cv",
    "tl": "Khalsuu/filipino-wav2vec2-l-xls-r-300m-official",
    "sv": "KBLab/wav2vec2-large-voxrex-swedish",
    "id": "cahya/wav2vec2-large-xlsr-indonesian",
}
```

**Sources:** [whisperx/alignment.py:40-77]()

### Model Loading Process

```mermaid
flowchart TD
    Start["load_align_model(language_code, device, model_name, model_dir)"]
    CheckCustom{"model_name<br/>provided?"}
    CheckTorch{"language_code in<br/>DEFAULT_ALIGN_MODELS_TORCH<br/>dict?"}
    CheckHF{"language_code in<br/>DEFAULT_ALIGN_MODELS_HF<br/>dict?"}
    Error["Raise ValueError:<br/>No default model for language"]
    
    LoadTorch["torchaudio.pipelines.__dict__[model_name]<br/>bundle.get_model(dl_kwargs)"]
    LoadHF["Wav2Vec2Processor.from_pretrained()<br/>Wav2Vec2ForCTC.from_pretrained()"]
    
    ExtractTorch["bundle.get_labels()<br/>labels list"]
    ExtractHF["processor.tokenizer.get_vocab()<br/>vocab dict"]
    
    BuildDict["Build align_dictionary<br/>{c.lower(): i for i, c in labels}"]
    BuildMeta["Build align_metadata dict<br/>{language, dictionary, type}"]
    
    Return["Return (align_model, align_metadata)"]
    
    Start --> CheckCustom
    CheckCustom -->|No| CheckTorch
    CheckCustom -->|Yes| CheckTorch
    
    CheckTorch -->|Yes| LoadTorch
    CheckTorch -->|No| CheckHF
    
    CheckHF -->|Yes| LoadHF
    CheckHF -->|No| Error
    
    LoadTorch --> ExtractTorch
    LoadHF --> ExtractHF
    
    ExtractTorch --> BuildDict
    ExtractHF --> BuildDict
    
    BuildDict --> BuildMeta
    BuildMeta --> Return
```

The function `load_align_model()` [whisperx/alignment.py:80-114]() performs model selection and initialization. Key details:

- **TorchAudio path**: Models are accessed via `torchaudio.pipelines.__dict__[model_name]` and loaded with `bundle.get_model()` [whisperx/alignment.py:93-96]()
- **HuggingFace path**: Models are loaded via `Wav2Vec2Processor` and `Wav2Vec2ForCTC.from_pretrained()` [whisperx/alignment.py:101-102]()
- **Dictionary construction**: Character-to-index mapping is built from model vocabulary, with all characters lowercased [whisperx/alignment.py:98](), [whisperx/alignment.py:110]()
- **Metadata**: Returns a dictionary with `language`, `dictionary`, and `type` fields for downstream processing [whisperx/alignment.py:112]()

**Sources:** [whisperx/alignment.py:80-114]()

---

## The Alignment Process

### Function Signature

The primary alignment function has the following signature:

```python
def align(
    transcript: Iterable[SingleSegment],
    model: torch.nn.Module,
    align_model_metadata: dict,
    audio: Union[str, np.ndarray, torch.Tensor],
    device: str,
    interpolate_method: str = "nearest",
    return_char_alignments: bool = False,
    print_progress: bool = False,
    combined_progress: bool = False,
    progress_callback: ProgressCallback = None,
) -> AlignedTranscriptionResult:
```

**Sources:** [whisperx/alignment.py:117-128]()

### Data Flow

```mermaid
flowchart TD
    subgraph Inputs
        Transcript["transcript: Iterable[SingleSegment]"]
        Model["model: torch.nn.Module<br/>Wav2Vec2ForCTC"]
        Metadata["align_model_metadata<br/>{language, dictionary, type}"]
        Audio["audio: torch.Tensor<br/>or str path"]
    end
    
    subgraph Phase1["Phase 1: Text Preprocessing - segment_data"]
        LoadAudio["load_audio() if str<br/>torch.from_numpy()"]
        IterSegments["for sdx, segment in enumerate(transcript)"]
        StripSpaces["num_leading = len() - len(lstrip())<br/>num_trailing calculation"]
        SplitWords["per_word = text.split(' ')<br/>or per_word = text (LANGUAGES_WITHOUT_SPACES)"]
        CleanChars["if char_ in model_dictionary.keys()<br/>clean_char.append() else append('*')"]
        SentenceSpans["nltk_load('tokenizers/punkt_tab/{lang}.pickle')<br/>sentence_splitter.span_tokenize(text)"]
        StoreSegmentData["segment_data[sdx] = {clean_char, clean_cdx,<br/>clean_wdx, sentence_spans}"]
    end
    
    subgraph Phase2["Phase 2: CTC Alignment Per Segment"]
        IterSegments2["for sdx, segment in enumerate(transcript)"]
        CheckValid{"len(segment_data[sdx]<br/>['clean_char']) == 0?"}
        ExtractWaveform["f1 = int(t1 * SAMPLE_RATE)<br/>f2 = int(t2 * SAMPLE_RATE)<br/>waveform_segment = audio[:, f1:f2]"]
        PadMinLength["if shape[-1] < 400:<br/>torch.nn.functional.pad()"]
        CTCInference["with torch.inference_mode():<br/>emissions = model(waveform)<br/>emissions = torch.log_softmax()"]
        BuildTrellis["trellis = get_trellis(emission, tokens, blank_id)"]
        Backtrack["path = backtrack_beam(trellis, emission,<br/>tokens, blank_id, beam_width=2)"]
        CheckPath{"path is None?"}
        MergeChars["char_segments = merge_repeats(path, text_clean)"]
    end
    
    subgraph Phase3["Phase 3: Timestamp Refinement"]
        MapChars["ratio = duration * waveform.size(0) / (trellis.size(0) - 1)<br/>start = char_seg.start * ratio + t1"]
        CreateDataFrame["char_segments_arr = pd.DataFrame()<br/>columns: char, start, end, score, word-idx"]
        AssignSentences["for sdx2, (sstart, send) in sentence_spans:<br/>char_segments_arr['sentence-idx'] = sdx2"]
        GroupWords["for word_idx in curr_chars['word-idx'].unique():<br/>word_chars = curr_chars.loc[]"]
        AggregateWords["word_start = word_chars['start'].min()<br/>word_end = word_chars['end'].max()<br/>word_score = mean()"]
        InterpolateNaN["aligned_subsegments['start'] = interpolate_nans()<br/>aligned_subsegments['end'] = interpolate_nans()"]
    end
    
    Output["return AlignedTranscriptionResult<br/>{segments: List[SingleAlignedSegment],<br/>word_segments: List[SingleWordSegment]}"]
    
    Transcript --> IterSegments
    Audio --> LoadAudio
    LoadAudio --> ExtractWaveform
    Metadata --> CleanChars
    
    IterSegments --> StripSpaces
    StripSpaces --> SplitWords
    SplitWords --> CleanChars
    CleanChars --> SentenceSpans
    SentenceSpans --> StoreSegmentData
    
    StoreSegmentData --> IterSegments2
    IterSegments2 --> CheckValid
    CheckValid -->|Yes, skip| IterSegments2
    CheckValid -->|No, proceed| ExtractWaveform
    ExtractWaveform --> PadMinLength
    PadMinLength --> CTCInference
    Model --> CTCInference
    CTCInference --> BuildTrellis
    BuildTrellis --> Backtrack
    Backtrack --> CheckPath
    CheckPath -->|Yes, fallback| IterSegments2
    CheckPath -->|No, continue| MergeChars
    
    MergeChars --> MapChars
    MapChars --> CreateDataFrame
    CreateDataFrame --> AssignSentences
    AssignSentences --> GroupWords
    GroupWords --> AggregateWords
    AggregateWords --> InterpolateNaN
    InterpolateNaN --> Output
```

**Sources:** [whisperx/alignment.py:117-389]()

---

## CTC Algorithm Implementation

### Trellis Construction

The CTC alignment algorithm constructs a trellis (lattice) representing all possible alignments between the audio frames and text tokens. The trellis is a 2D tensor of shape `(num_frames, num_tokens)`.

```mermaid
graph TB
    subgraph Inputs
        Emission["emission: torch.Tensor<br/>log probabilities (T, vocab_size)"]
        Tokens["tokens: List[int]<br/>token indices [t1, t2, ..., tN]"]
        BlankID["blank_id: int<br/>CTC blank token ID"]
    end
    
    subgraph TrellisInit["Initialization - get_trellis()"]
        CreateTrellis["trellis = torch.zeros((num_frame, num_tokens))"]
        InitFirst["trellis[1:, 0] = torch.cumsum(emission[1:, blank_id], 0)"]
        InitRest["trellis[0, 1:] = -float('inf')<br/>trellis[-num_tokens+1:, 0] = float('inf')"]
    end
    
    subgraph DynamicProgramming["Dynamic Programming - Forward Pass"]
        IterFrames["for t in range(num_frame - 1)"]
        ComputeStay["trellis[t, 1:] + emission[t, blank_id]"]
        ComputeChange["trellis[t, :-1] + get_wildcard_emission(emission[t], tokens[1:])"]
        HandleWildcard["get_wildcard_emission()<br/>if tokens == -1: return max non-blank emission<br/>else: return emission[tokens]"]
        TakeMaximum["trellis[t+1, 1:] = torch.maximum(stay, change)"]
    end
    
    Output["return trellis<br/>torch.Tensor (T, N)"]
    
    Emission --> ComputeStay
    Tokens --> ComputeChange
    BlankID --> ComputeStay
    
    CreateTrellis --> InitFirst
    InitFirst --> InitRest
    InitRest --> IterFrames
    
    IterFrames --> ComputeStay
    IterFrames --> ComputeChange
    ComputeStay --> HandleWildcard
    ComputeChange --> HandleWildcard
    HandleWildcard --> TakeMaximum
    TakeMaximum --> Output
```

The `get_trellis()` function implements the forward pass of CTC alignment [whisperx/alignment.py:414-446](). At each frame `t` and token position `j`, it computes the maximum score between:
- **Staying** at the same token (emitting blank)
- **Changing** to the next token

**Wildcard handling**: The system supports placeholder tokens (represented as `-1` in the token sequence) for characters not in the model vocabulary. The function `get_wildcard_emission()` [whisperx/alignment.py:395-400]() assigns the maximum non-blank emission probability to wildcards.

**Sources:** [whisperx/alignment.py:395-446]()

### Beam Search Backtracking

After constructing the trellis, the system backtracks to find the optimal alignment path. The implementation uses beam search for robustness:

```mermaid
flowchart TD
    Start["backtrack_beam(trellis, emission, tokens,<br/>blank_id=0, beam_width=5)"]
    InitBeam["init_state = BeamState(<br/>token_index=J, time_index=T,<br/>score=trellis[T,J], path=[Point(J,T,prob)])"]
    CheckDone{"beams and<br/>beams[0].token_index > 0?"}
    
    subgraph BeamExpansion["Beam Expansion Loop"]
        IterBeams["for beam in beams:<br/>t, j = beam.time_index, beam.token_index"]
        GetScores["p_stay = emission[t-1, blank_id]<br/>p_change = get_wildcard_emission(emission[t-1], [tokens[j]])"]
        GetTrellisScores["stay_score = trellis[t-1, j]<br/>change_score = trellis[t-1, j-1] if j > 0"]
        CreateStay["if not math.isinf(stay_score):<br/>BeamState(j, t-1, stay_score, path + Point())"]
        CreateChange["if j > 0 and not math.isinf(change_score):<br/>BeamState(j-1, t-1, change_score, path + Point())"]
        CollectStates["next_beams.append(stay_state)<br/>next_beams.append(change_state)"]
    end
    
    SortBeams["beams = sorted(next_beams, key=lambda x: x.score,<br/>reverse=True)[:beam_width]"]
    
    FillStart["while t > 0:<br/>best_beam.path.append(Point(j, t-1, prob))"]
    Reverse["return best_beam.path[::-1]"]
    Return["return List[Point]<br/>or None if no path found"]
    
    Start --> InitBeam
    InitBeam --> CheckDone
    CheckDone -->|Yes| IterBeams
    CheckDone -->|No| FillStart
    
    IterBeams --> GetScores
    GetScores --> GetTrellisScores
    GetTrellisScores --> CreateStay
    GetTrellisScores --> CreateChange
    CreateStay --> CollectStates
    CreateChange --> CollectStates
    CollectStates --> SortBeams
    SortBeams --> CheckDone
    
    FillStart --> Reverse
    Reverse --> Return
```

The `backtrack_beam()` function [whisperx/alignment.py:508-546]() maintains multiple candidate paths (default `beam_width=2` in the `align` call) during backtracking, selecting the highest-scoring path at each step. Each `BeamState` [whisperx/alignment.py:500-505]() tracks:
- `token_index`: Current position in the token sequence
- `time_index`: Current frame in the audio
- `score`: Cumulative CTC score
- `path`: List of `Point` objects representing the alignment

**Sources:** [whisperx/alignment.py:500-546]()

### Merging Repeated Tokens

CTC produces repeated tokens for characters that span multiple frames. The `merge_repeats()` function collapses consecutive identical tokens into single segments:

```python
def merge_repeats(path, transcript):
    i1, i2 = 0, 0
    segments = []
    while i1 < len(path):
        # Find all points with same token_index
        while i2 < len(path) and path[i1].token_index == path[i2].token_index:
            i2 += 1
        # Average score and create segment
        score = sum(path[k].score for k in range(i1, i2)) / (i2 - i1)
        segments.append(Segment(
            label=transcript[path[i1].token_index],
            start=path[i1].time_index,
            end=path[i2 - 1].time_index + 1,
            score=score,
        ))
        i1 = i2
    return segments
```

This produces character-level `Segment` objects [whisperx/alignment.py:456-461]() with `start`, `end`, and `score` attributes representing frame indices in the emission tensor.

**Sources:** [whisperx/alignment.py:456-461](), [whisperx/alignment.py:546]()

---

## Timestamp Refinement

### Character to Word Aggregation

After obtaining character-level alignments, the system aggregates them into word-level timestamps through a multi-step process:

1. **Frame-to-time conversion**: CTC produces frame indices; these are converted to seconds using the ratio `duration / num_frames` [whisperx/alignment.py:286-291]()
2. **Character mapping**: Each character in the original text is assigned a timestamp from the aligned character segments [whisperx/alignment.py:293-308]()
3. **Word grouping**: Characters are grouped by `word-idx`, which increments at word boundaries [whisperx/alignment.py:333-334]()
4. **Word timestamp computation**: For each word, the system computes:
   - `word_start = min(char_start)` for non-space characters [whisperx/alignment.py:337]()
   - `word_end = max(char_end)` for non-space characters [whisperx/alignment.py:338]()
   - `word_score = mean(char_score)` averaged across characters [whisperx/alignment.py:339]()

```mermaid
graph LR
    CharSegments["merge_repeats() output<br/>List[Segment(label, start, end, score)]<br/>frame indices"]
    RatioCalc["ratio = duration * waveform_segment.size(0)<br/>/ (trellis.size(0) - 1)"]
    CharTimes["start = round(char_seg.start * ratio + t1, 3)<br/>end = round(char_seg.end * ratio + t1, 3)"]
    DataFrame["char_segments_arr = pd.DataFrame()<br/>columns: char, start, end, score, word-idx, sentence-idx"]
    WordGroup["for word_idx in curr_chars['word-idx'].unique():<br/>word_chars = curr_chars.loc[word-idx]"]
    WordAgg["word_start = word_chars['start'].min()<br/>word_end = word_chars['end'].max()<br/>word_score = round(mean(), 3)"]
    WordSegs["SingleWordSegment<br/>{word: str, start: float, end: float, score: float}"]
    
    CharSegments --> RatioCalc
    RatioCalc --> CharTimes
    CharTimes --> DataFrame
    DataFrame --> WordGroup
    WordGroup --> WordAgg
    WordAgg --> WordSegs
```

**Sources:** [whisperx/alignment.py:286-355]()

### Sentence Segmentation

The system uses NLTK's Punkt sentence tokenizer to split segments into sentence-level subsegments. This provides hierarchical structure: segments → sentences → words.

```python
# Load language-specific Punkt model
punkt_lang = PUNKT_LANGUAGES.get(model_lang, 'english')
sentence_splitter = nltk_load(f'tokenizers/punkt_tab/{punkt_lang}.pickle')
sentence_spans = list(sentence_splitter.span_tokenize(text))
```

For each sentence span `(start_idx, end_idx)` [whisperx/alignment.py:357-361]():
- Characters within the span are grouped
- Sentence text, start time, and end time are extracted
- Words within the sentence are included in the sentence's word list

**Sources:** [whisperx/alignment.py:147-157](), [whisperx/alignment.py:318-361]()

### Missing Timestamp Interpolation

When alignment fails for certain characters (e.g., due to silence or model limitations), the system uses interpolation to fill missing timestamps:

```python
aligned_subsegments["start"] = interpolate_nans(
    aligned_subsegments["start"], 
    method=interpolate_method
)
aligned_subsegments["end"] = interpolate_nans(
    aligned_subsegments["end"], 
    method=interpolate_method
)
```

The `interpolate_nans()` function (from `utils.py` [whisperx/utils.py:9]()) supports methods like `"nearest"`, `"linear"`, etc., ensuring all segments have valid timestamps even when alignment is partial.

**Sources:** [whisperx/alignment.py:371-372](), [whisperx/utils.py:9]()

---

## Language-Specific Handling

### Space vs. Non-Space Languages

WhisperX distinguishes between languages with word-separating spaces and those without:

```python
LANGUAGES_WITHOUT_SPACES = ["ja", "zh"]
```

**Sources:** [whisperx/alignment.py:30-31]()

**For space-separated languages** (English, French, German, etc.):
- Text is split by spaces: `text.split(" ")` [whisperx/alignment.py:164]()
- Space character is replaced with `"|"` pipe token (Wav2Vec2 convention) [whisperx/alignment.py:173]()
- Word boundaries are detected by space characters [whisperx/alignment.py:186-187]()

**For non-space languages** (Japanese, Chinese):
- Each character is treated as a potential word: `per_word = text` [whisperx/alignment.py:162]()
- No space-to-pipe conversion
- Word index increments per character rather than at spaces [whisperx/alignment.py:189-190]()
- Text aggregation uses `"".join()` instead of `" ".join()` [whisperx/alignment.py:376]()

This handling is pervasive throughout the alignment process.

**Sources:** [whisperx/alignment.py:30-31](), [whisperx/alignment.py:161-193](), [whisperx/alignment.py:375-376]()

### Dictionary Filtering

Characters not present in the model's vocabulary are replaced with placeholder tokens (`"*"`) during preprocessing:

```python
for cdx, char in enumerate(text):
    char_ = char.lower()
    if char_ in model_dictionary.keys():
        clean_char.append(char_)
        clean_cdx.append(cdx)
    else:
        clean_char.append('*')  # Placeholder
        clean_cdx.append(cdx)
```

These placeholders are later handled by `get_wildcard_emission()`, which assigns them the maximum non-blank emission probability, allowing alignment to proceed even with partial vocabulary coverage.

**Sources:** [whisperx/alignment.py:166-184]()

---

## Data Schema Transformations

The alignment process transforms data through several schema stages:

### Input Schema

```python
# From ASR stage
class SingleSegment(TypedDict):
    start: float      # Utterance start time
    end: float        # Utterance end time
    text: str         # Transcribed text
```

**Sources:** [whisperx/schema.py:17-20]()

### Intermediate Structures

```python
# Preprocessing data (internal)
class SegmentData(TypedDict):
    clean_char: List[str]              # Filtered characters
    clean_cdx: List[int]               # Original indices
    clean_wdx: List[int]               # Word indices
    sentence_spans: List[Tuple[int, int]]  # Sentence boundaries

# CTC alignment output (internal)
@dataclass
class Point:
    token_index: int   # Position in token sequence
    time_index: int    # Frame index
    score: float       # Emission probability

@dataclass
class Segment:
    label: str    # Character
    start: int    # Start frame
    end: int      # End frame
    score: float  # Average probability
```

**Sources:** [whisperx/schema.py:21-25](), [whisperx/alignment.py:464-469](), [whisperx/alignment.py:456-461]()

### Output Schema

```python
# Word-level result
class SingleWordSegment(TypedDict):
    word: str
    start: float
    end: float
    score: float

# Aligned segment with words
class SingleAlignedSegment(TypedDict):
    start: float
    end: float
    text: str
    words: List[SingleWordSegment]
    chars: Optional[List[SingleCharSegment]]  # If return_char_alignments=True

# Complete result
class AlignedTranscriptionResult(TypedDict):
    segments: List[SingleAlignedSegment]
    word_segments: List[SingleWordSegment]
```

**Sources:** [whisperx/schema.py:13-16](), [whisperx/schema.py:26-32](), [whisperx/schema.py:33-36]()

The system converts frame-based alignments (CTC output) to time-based timestamps (user-facing) through the ratio calculation [whisperx/alignment.py:286-291]():

```
time_in_seconds = frame_index * (segment_duration / total_frames) + segment_start
```

**Sources:** [whisperx/alignment.py:286-291]()

---

## Performance Considerations

### Model Loading Strategy

The alignment models are loaded on-demand per language and explicitly unloaded after use (managed by the orchestrator in `transcribe.py`). This memory management is critical when processing large batches.

### Batch Processing Limitation

The current implementation processes segments sequentially rather than batching:

```python
# TODO: Probably can get some speedup gain with batched inference here
waveform_segment = audio[:, f1:f2]
with torch.inference_mode():
    if model_type == "torchaudio":
        emissions, _ = model(waveform_segment.to(device), lengths=lengths)
```

Each segment is aligned independently, which could be optimized for throughput by batching multiple segments together.

**Sources:** [whisperx/alignment.py:248-266]()

### Minimum Input Length

Wav2Vec2 models require a minimum input length of 400 samples (~25ms at 16kHz). The system pads shorter segments:

```python
if waveform_segment.shape[-1] < 400:
    lengths = torch.as_tensor([waveform_segment.shape[-1]]).to(device)
    waveform_segment = torch.nn.functional.pad(
        waveform_segment, (0, 400 - waveform_segment.shape[-1])
    )
```

**Sources:** [whisperx/alignment.py:251-255]()

---

## Error Handling

The alignment system includes several fallback mechanisms:

### Alignment Failure Cases

1. **Empty character list**: If no characters in the segment exist in the model dictionary [whisperx/alignment.py:232-236]()
2. **Timestamp exceeds audio duration**: If the segment's start time is beyond the audio length [whisperx/alignment.py:244-246]()
3. **Backtrack failure**: If CTC backtracking cannot find a valid path [whisperx/alignment.py:277-282]()

In all failure cases, the system falls back to the original ASR timestamps, ensuring the pipeline continues even with partial alignment failures.

**Sources:** [whisperx/alignment.py:232-282]()

---

## Integration with Pipeline

The alignment system integrates with the overall WhisperX pipeline as follows:

```mermaid
sequenceDiagram
    participant Orchestrator as transcribe.py<br/>transcribe_with_vad()
    participant AlignModule as alignment.py
    participant ASR as asr.py<br/>FasterWhisperPipeline
    participant Audio as audio.py<br/>load_audio()
    participant Model as Wav2Vec2ForCTC
    
    Orchestrator->>ASR: transcribe(audio, batch_size, language)
    ASR-->>Orchestrator: TranscriptionResult<br/>{segments: List[SingleSegment], language: str}
    
    Orchestrator->>AlignModule: load_align_model(result['language'], device)
    AlignModule->>Model: torchaudio.pipelines or<br/>Wav2Vec2ForCTC.from_pretrained()
    Model-->>AlignModule: model, labels
    AlignModule-->>Orchestrator: (align_model, align_metadata)<br/>metadata: {language, dictionary, type}
    
    Orchestrator->>Audio: load_audio(audio_file)
    Audio-->>Orchestrator: torch.Tensor waveform
    
    Orchestrator->>AlignModule: align(result['segments'], align_model,<br/>align_metadata, audio, device)
    
    loop For sdx, segment in enumerate(segments)
        AlignModule->>AlignModule: Build segment_data[sdx]<br/>{clean_char, clean_cdx, clean_wdx, sentence_spans}
        AlignModule->>Model: model(waveform_segment.to(device))
        Model-->>AlignModule: emissions logits
        AlignModule->>AlignModule: get_trellis(emission, tokens, blank_id)
        AlignModule->>AlignModule: backtrack_beam(trellis, emission, tokens, beam_width=2)
        AlignModule->>AlignModule: merge_repeats(path, text_clean)
        AlignModule->>AlignModule: Build char_segments_arr DataFrame<br/>Aggregate to words
    end
    
    AlignModule-->>Orchestrator: AlignedTranscriptionResult<br/>{segments: List[SingleAlignedSegment],<br/>word_segments: List[SingleWordSegment]}
    
    Orchestrator->>Orchestrator: del align_model, align_metadata<br/>gc.collect(), torch.cuda.empty_cache()
```

**Key points:**
- Alignment is optional (controlled by `--no_align` flag)
- Model is loaded after ASR completes and ASR model is unloaded
- Audio waveform is reloaded for alignment (not passed from ASR)
- After alignment, the model is explicitly deleted to free GPU memory

**Sources:** [whisperx/alignment.py:117-389]()

---

# Page: Speaker Diarization

# Speaker Diarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisperx/diarize.py](whisperx/diarize.py)

</details>



## Purpose and Scope

This document describes the speaker diarization system in WhisperX, which partitions audio containing human speech into homogeneous segments according to speaker identity and assigns speaker labels to transcribed words and segments. The diarization system is implemented in [whisperx/diarize.py]() and integrates with the `pyannote-audio` library to provide multi-speaker ASR capabilities.

The system features a high-performance `IntervalTree` for temporal assignment and a progress-tracking mechanism for the pyannote pipeline.

**Sources**: [whisperx/diarize.py:1-20]()

---

## System Overview

Speaker diarization in WhisperX is an optional post-processing stage that answers the question "who spoke when?" The system operates on aligned transcription results and produces speaker-labeled output where each word and segment is annotated with a speaker identifier (e.g., `SPEAKER_00`, `SPEAKER_01`).

The diarization subsystem consists of three primary components:
- **IntervalTree**: A specialized data structure for O(log n) temporal overlap queries.
- **DiarizationPipeline**: Wraps pyannote-audio's pretrained diarization models with progress monitoring.
- **assign_word_speakers**: Post-processes diarization results to assign speakers to words and segments.

```mermaid
graph TB
    subgraph "Input"
        AUDIO["Audio Waveform<br/>(numpy array)"]
        TRANSCRIPT["Aligned Transcript<br/>(AlignedTranscriptionResult)"]
    end
    
    subgraph "Diarization Pipeline"
        LOAD["DiarizationPipeline.__init__<br/>Load pyannote model"]
        DIARIZE["DiarizationPipeline.__call__<br/>Perform diarization"]
        SEGMENTS["Speaker Segments<br/>(pandas DataFrame)"]
    end
    
    subgraph "Speaker Assignment"
        ITREE["IntervalTree<br/>Binary search optimization"]
        ASSIGN["assign_word_speakers<br/>Match speakers to words"]
        RESULT["Transcript + Speakers<br/>(AlignedTranscriptionResult)"]
    end
    
    subgraph "External Dependencies"
        PYANNOTE["pyannote.audio.Pipeline<br/>community-1"]
        PANDAS["pandas DataFrame"]
    end
    
    AUDIO --> DIARIZE
    LOAD --> DIARIZE
    DIARIZE --> SEGMENTS
    SEGMENTS --> ITREE
    ITREE --> ASSIGN
    TRANSCRIPT --> ASSIGN
    ASSIGN --> RESULT
    
    PYANNOTE --> LOAD
    DIARIZE --> PANDAS
```

**Diarization System Architecture**: Shows the process from pyannote inference to optimized speaker assignment using an IntervalTree.

**Sources**: [whisperx/diarize.py:14-90](), [whisperx/diarize.py:91-177](), [whisperx/diarize.py:186-270]()

---

## IntervalTree for Optimized Assignment

WhisperX uses a custom `IntervalTree` implementation to solve the speaker assignment problem efficiently. Traditional linear scanning for overlaps in long-form content is O(n); this implementation provides O(log n) query time, achieving a ~228x speedup for long files [whisperx/diarize.py:14-20]().

### Key Methods
- `__init__`: Sorts intervals by start time and stores them as `numpy` arrays for vectorized operations [whisperx/diarize.py:35-39]().
- `query`: Uses `np.searchsorted` to find candidate intervals that could overlap with a given `[start, end]` range, then calculates the exact intersection duration [whisperx/diarize.py:41-70]().
- `find_nearest`: Finds the speaker of the nearest segment to a time point by calculating midpoints [whisperx/diarize.py:72-88]().

**Sources**: [whisperx/diarize.py:14-90]()

---

## DiarizationPipeline Class

The `DiarizationPipeline` class is a wrapper around `pyannote.audio.Pipeline`.

### Initialization

```python
DiarizationPipeline(
    model_name=None,
    token=None,
    device: Optional[Union[str, torch.device]] = "cpu",
    cache_dir=None
)
```

The default model is `"pyannote/speaker-diarization-community-1"` [whisperx/diarize.py:101](). It is loaded using `Pipeline.from_pretrained` and moved to the target `torch.device` [whisperx/diarize.py:103]().

### Diarization Execution

The `__call__` method handles audio loading, progress tracking, and model inference [whisperx/diarize.py:105-177]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio` | str/np.ndarray | Path to audio file or audio array |
| `num_speakers` | int | Exact number of speakers (if known) |
| `min_speakers` | int | Minimum speakers to detect |
| `max_speakers` | int | Maximum speakers to detect |
| `return_embeddings` | bool | Whether to return speaker embeddings |
| `progress_callback` | Callable | Receives float (0-100) progress |

#### Progress Tracking
WhisperX maps pyannote's internal steps into a monotonic 0-100% range [whisperx/diarize.py:143-154]():
- **Segmentation**: 0.0% to 50.0%
- **Embeddings**: 50.0% to 99.0%

**Sources**: [whisperx/diarize.py:91-177]()

---

## Speaker Assignment Algorithm

The `assign_word_speakers` function maps diarization results to transcription words using the `IntervalTree`.

```mermaid
flowchart TD
    START["assign_word_speakers<br/>Input: diarize_df, transcript_result"]
    BUILD["Build IntervalTree from<br/>diarize_df"]
    
    LOOP_SEG["For each segment<br/>in transcript"]
    QUERY_SEG["IntervalTree.query(seg_start, seg_end)"]
    
    DECIDE_SEG{"Overlap found?"}
    DECIDE_SEG -->|Yes| MAX_SEG["Assign speaker with<br/>max intersection"]
    DECIDE_SEG -->|No| NEAR_SEG["IntervalTree.find_nearest<br/>(if fill_nearest=True)"]
    
    LOOP_WORD["For each word<br/>in segment"]
    QUERY_WORD["IntervalTree.query(word_start, word_end)"]
    
    DECIDE_WORD{"Overlap found?"}
    DECIDE_WORD -->|Yes| MAX_WORD["Assign speaker with<br/>max intersection"]
    DECIDE_WORD -->|No| NEAR_WORD["IntervalTree.find_nearest<br/>(if fill_nearest=True)"]
    
    RETURN["Return updated<br/>transcript_result"]
    
    START --> BUILD
    BUILD --> LOOP_SEG
    LOOP_SEG --> QUERY_SEG
    QUERY_SEG --> DECIDE_SEG
    MAX_SEG --> LOOP_WORD
    NEAR_SEG --> LOOP_WORD
    LOOP_WORD --> QUERY_WORD
    QUERY_WORD --> DECIDE_WORD
    MAX_WORD --> LOOP_SEG
    NEAR_WORD --> LOOP_SEG
    LOOP_SEG --> RETURN
```

**Speaker Assignment Flow**: Illustrates the optimized logic using `IntervalTree` for both segments and individual words.

### Overlap Logic
For each word/segment, the algorithm:
1. Queries the `IntervalTree` for all overlapping speaker segments [whisperx/diarize.py:223-224]().
2. If multiple speakers overlap, it sums the intersection durations and selects the speaker with the maximum overlap [whisperx/diarize.py:227-233]().
3. If no overlap is found and `fill_nearest` is `True`, it uses `find_nearest` to assign the speaker from the temporally closest diarization segment [whisperx/diarize.py:235-238]().

**Sources**: [whisperx/diarize.py:186-270]()

---

## Data Flow and Schema

### Diarization DataFrame Schema
The `pd.DataFrame` returned by the pipeline contains [whisperx/diarize.py:170-172]():
- `segment`: The `pyannote.core.Segment` object.
- `label`: The internal pyannote track label.
- `speaker`: The speaker string (e.g., "SPEAKER_00").
- `start`: Start time in seconds.
- `end`: End time in seconds.

### Augmented Transcript Schema
After `assign_word_speakers`, the `TranscriptionResult` or `AlignedTranscriptionResult` is modified in-place:

```python
{
    "segments": [
        {
            "text": "Hello world",
            "speaker": "SPEAKER_00",  # Added
            "words": [
                {"word": "Hello", "speaker": "SPEAKER_00"}, # Added
                {"word": "world", "speaker": "SPEAKER_00"}  # Added
            ]
        }
    ],
    "speaker_embeddings": { ... } # Optional
}
```

**Sources**: [whisperx/diarize.py:170-176](), [whisperx/diarize.py:220-270]()

---

## Configuration and Constraints

### Speaker Count Constraints
The pipeline passes constraints directly to the pyannote model [whisperx/diarize.py:157-162]():
- `num_speakers`: Forces the model to cluster into exactly $N$ speakers.
- `min_speakers` / `max_speakers`: Provides a range for the clustering algorithm.

### Speaker Embeddings
If `return_embeddings=True` is passed to the pipeline, it extracts embeddings for each unique speaker label from the `output.speaker_embeddings` attribute and returns them as a dictionary of lists [whisperx/diarize.py:174-176]().

**Sources**: [whisperx/diarize.py:108-113](), [whisperx/diarize.py:156-176]()

---

# Page: Supporting Systems

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_word_timestamp_interpolation.py](tests/test_word_timestamp_interpolation.py)
- [whisperx/assets/mel_filters.npz](whisperx/assets/mel_filters.npz)
- [whisperx/audio.py](whisperx/audio.py)
- [whisperx/utils.py](whisperx/utils.py)
- [whisperx/vads/vad.py](whisperx/vads/vad.py)

</details>



This document provides an overview of the supporting infrastructure that enables WhisperX's core processing pipeline. These systems handle cross-cutting concerns including audio preprocessing, language configuration, output formatting, voice activity detection, and shared data structures.

For detailed information about the three main processing stages (ASR, alignment, diarization), see [Core Components](#3). For specific implementation details of individual supporting systems, see the following child pages:
- [Voice Activity Detection](#4.1)
- [Audio Processing](#4.2)
- [Output Formatting](#4.3)
- [Data Schemas and Types](#4.4)

## System Architecture

The supporting systems form the foundational layer upon which the core processing pipeline operates. These components provide essential services that are used across multiple stages of the transcription workflow.

```mermaid
graph TB
    subgraph CorePipeline["Core Processing Pipeline"]
        ASR["ASR Module<br/>asr.py"]
        Align["Alignment Module<br/>alignment.py"]
        Diarize["Diarization Module<br/>diarize.py"]
    end
    
    subgraph SupportingSystems["Supporting Systems Layer"]
        Audio["Audio Processing<br/>whisperx/audio.py"]
        VADBase["VAD Base Infrastructure<br/>whisperx/vads/vad.py"]
        Utils["Output & Utilities<br/>whisperx/utils.py"]
        Schema["Data Schemas<br/>whisperx/schema.py"]
        SubProc["Subtitle Processing<br/>whisperx/SubtitlesProcessor.py"]
    end
    
    subgraph AudioSubsystem["Audio Processing Subsystem"]
        LoadAudio["load_audio()"]
        MelSpec["log_mel_spectrogram()"]
        AudioConst["Audio Constants<br/>SAMPLE_RATE, N_FFT, HOP_LENGTH"]
    end
    
    subgraph UtilsSubsystem["Utilities Subsystem"]
        LanguageConst["LANGUAGES, TO_LANGUAGE_CODE"]
        Timestamp["format_timestamp()"]
        Writers["ResultWriter Classes<br/>WriteSRT, WriteVTT, WriteJSON"]
    end
    
    subgraph VADSubsystem["VAD Infrastructure"]
        VADClass["Vad Base Class"]
        MergeChunks["merge_chunks()"]
    end
    
    ASR --> Audio
    Align --> Audio
    Diarize --> Audio
    
    ASR --> VADBase
    ASR --> LanguageConst
    Align --> LanguageConst
    
    Audio --> AudioConst
    Audio --> LoadAudio
    Audio --> MelSpec
    
    Utils --> LanguageConst
    Utils --> Timestamp
    Utils --> Writers
    
    VADBase --> VADClass
    VADBase --> MergeChunks
    
    ASR --> Writers
    Align --> Writers
    Diarize --> Writers
    
    Writers --> SubProc
    
    ASR --> Schema
    Align --> Schema
    Diarize --> Schema
```

**Sources:** [whisperx/utils.py:1-466](), [whisperx/audio.py:1-159](), [whisperx/vads/vad.py:1-54]()

## Language Support Framework

WhisperX supports 99 languages through a comprehensive language mapping system defined in `whisperx/utils.py`. This framework provides bidirectional language code translation and language-specific processing configuration.

### Language Code Mappings

| Constant | Purpose | Size | Example Entries |
|----------|---------|------|-----------------|
| `LANGUAGES` | ISO 639-1 code to full name mapping | 99 languages | `"en": "english"`, `"zh": "chinese"` [whisperx/utils.py:8-109]() |
| `TO_LANGUAGE_CODE` | Reverse lookup with aliases | 108 entries | `"burmese": "my"`, `"castilian": "es"` [whisperx/utils.py:112-125]() |
| `LANGUAGES_WITHOUT_SPACES` | Languages requiring special tokenization | 2 languages | `["ja", "zh"]` [whisperx/utils.py:127]() |
| `PUNKT_LANGUAGES` | NLTK tokenizer model mappings | 19 languages | `"en": "english"`, `"ml": "malayalam"` [whisperx/utils.py:130-150]() |

The language framework is used throughout the pipeline:
- **ASR Stage**: Language detection and transcription metadata.
- **Alignment Stage**: Loading language-specific phoneme models.
- **Output Stage**: Controlling text concatenation and subtitle splitting logic (e.g., conjunction-aware breaking in `SubtitlesProcessor`).

**Sources:** [whisperx/utils.py:8-150]()

## Audio Processing Constants

The audio processing subsystem defines hard-coded hyperparameters that ensure consistency across all processing stages. These constants are defined in `whisperx/audio.py`.

```mermaid
graph LR
    subgraph AudioConstants["Audio Constants Definition"]
        SR["SAMPLE_RATE = 16000"]
        NFFT["N_FFT = 400"]
        HOP["HOP_LENGTH = 160"]
        CHUNK["CHUNK_LENGTH = 30"]
    end
    
    subgraph DerivedConstants["Derived Constants"]
        NSamples["N_SAMPLES = 480000<br/>(30s * 16kHz)"]
        NFrames["N_FRAMES = 3000<br/>(N_SAMPLES / HOP_LENGTH)"]
        FPS["FRAMES_PER_SECOND = 100<br/>(16000 / 160)"]
        TPS["TOKENS_PER_SECOND = 50<br/>(16000 / 320)"]
    end
    
    SR --> NSamples
    CHUNK --> NSamples
    NSamples --> NFrames
    HOP --> NFrames
    SR --> FPS
    HOP --> FPS
    SR --> TPS
    
    subgraph UsagePoints["Usage in Pipeline"]
        LoadFunc["load_audio(sr=SAMPLE_RATE)"]
        MelFunc["log_mel_spectrogram()"]
        PadFunc["pad_or_trim(length=N_SAMPLES)"]
    end
    
    SR --> LoadFunc
    NFFT --> MelFunc
    HOP --> MelFunc
    NSamples --> PadFunc
```

**Constant Definitions:**
- `SAMPLE_RATE = 16000`: All audio is resampled to 16kHz mono [whisperx/audio.py:13]().
- `N_FFT = 400`: FFT window size for STFT [whisperx/audio.py:14]().
- `HOP_LENGTH = 160`: Stride between consecutive frames (10ms intervals) [whisperx/audio.py:15]().
- `CHUNK_LENGTH = 30`: Maximum audio chunk duration in seconds [whisperx/audio.py:16]().
- `N_SAMPLES = 480000`: Total samples in a 30-second chunk [whisperx/audio.py:17]().
- `N_FRAMES = 3000`: Number of mel-spectrogram frames per chunk [whisperx/audio.py:18]().
- `FRAMES_PER_SECOND = 100`: Time resolution (10ms per frame) [whisperx/audio.py:21]().

**Sources:** [whisperx/audio.py:12-22]()

## Core Audio Processing Functions

The audio subsystem provides functions for loading and preprocessing audio data:

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `load_audio()` | Load and resample audio | Uses FFmpeg via `subprocess` [whisperx/audio.py:25-65]() |
| `pad_or_trim()` | Normalize input length | Pads/trims to `N_SAMPLES` [whisperx/audio.py:68-91]() |
| `log_mel_spectrogram()` | Feature extraction | STFT + Mel Filter Bank [whisperx/audio.py:112-159]() |
| `mel_filters()` | Load filter weights | Loads from `assets/mel_filters.npz` [whisperx/audio.py:95-109]() |

For details, see [Audio Processing](#4.2).

**Sources:** [whisperx/audio.py:25-159]()

## Output Formatting and Subtitles

WhisperX supports multiple output formats through a hierarchy of `ResultWriter` classes.

### Result Writer Hierarchy
- `ResultWriter`: Base class for all writers [whisperx/utils.py:215-233]().
- `SubtitlesWriter`: Abstract base for timed subtitle formats like SRT and VTT [whisperx/utils.py:248-353]().
- Concrete Implementations: `WriteTXT`, `WriteSRT`, `WriteVTT`, `WriteTSV`, `WriteJSON`, `WriteAudacity`.

### SubtitlesProcessor
For advanced subtitle splitting, the `SubtitlesProcessor` class handles:
- **Conjunction-Aware Splitting**: Breaking lines before conjunctions or after commas.
- **Timestamp Estimation**: Interpolating timestamps for words that failed alignment.
- **Language-Specific Constraints**: Adjusting line lengths for complex scripts like Thai or Arabic.

For details, see [Output Formatting](#4.3).

**Sources:** [whisperx/utils.py:215-432]()

## Voice Activity Detection (VAD)

The VAD subsystem identifies speech segments to optimize ASR processing.

- `Vad`: Base class defining the interface [whisperx/vads/vad.py:7-16]().
- `merge_chunks()`: Shared logic to combine small VAD segments into larger chunks (up to `chunk_size`) for batched inference [whisperx/vads/vad.py:19-53]().

For details, see [Voice Activity Detection](#4.1).

**Sources:** [whisperx/vads/vad.py:7-54]()

## Data Schemas

Shared `TypedDict` definitions in `whisperx/schema.py` ensure type safety across the pipeline. Key schemas include:
- `SingleWordSegment`: Individual word with start/end/score.
- `SingleAlignedSegment`: A segment containing text and its aligned word/character lists.
- `TranscriptionResult`: The top-level object returned by the transcription process.

For details, see [Data Schemas and Types](#4.4).

**Sources:** [whisperx/schema.py:1-78]()

---

# Page: Voice Activity Detection

# Voice Activity Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisperx/log_utils.py](whisperx/log_utils.py)
- [whisperx/vads/__init__.py](whisperx/vads/__init__.py)
- [whisperx/vads/pyannote.py](whisperx/vads/pyannote.py)
- [whisperx/vads/silero.py](whisperx/vads/silero.py)
- [whisperx/vads/vad.py](whisperx/vads/vad.py)

</details>



## Purpose and Scope

The Voice Activity Detection (VAD) subsystem is responsible for identifying temporal segments in audio where human speech is present. VAD operates as the first stage in WhisperX's processing pipeline, segmenting raw audio into speech regions before ASR transcription occurs. This preprocessing step reduces computational load by allowing the ASR system to process only speech-containing segments rather than entire audio files.

This document covers the VAD architecture, the abstract `Vad` base class, and two concrete implementations: `Pyannote` and `Silero`.

**Sources:** [whisperx/vads/vad.py:7-12](), [whisperx/vads/__init__.py:1-3]()

---

## VAD Architecture Overview

WhisperX implements VAD using a pluggable architecture where multiple VAD backends can be selected at runtime. The system consists of:

1.  **Abstract Base Class**: `Vad` defines the interface that all VAD implementations must follow.
2.  **Concrete Implementations**: `Pyannote` and `Silero` provide different VAD models with different performance/accuracy tradeoffs.
3.  **Unified Segment Format**: All implementations return segments using the `SegmentX` type (aliased from `whisperx.diarize.Segment`).

### System Architecture Diagram
The following diagram maps the logical VAD components to their specific code entities.

```mermaid
classDiagram
    class Vad {
        <<abstract>>
        +__init__(vad_onset: float)
        +preprocess_audio(audio) static
        +merge_chunks(segments, chunk_size, onset, offset) static
    }

    class Pyannote {
        -vad_pipeline: VoiceActivityDetection
        +__init__(device, vad_onset, vad_offset, token, model_fp)
        +__call__(audio: AudioFile) List~SegmentX~
    }

    class Silero {
        -vad_pipeline: torch.jit.ScriptModule
        -vad_onset: float
        -chunk_size: float
        -get_speech_timestamps: function
        +__init__(**kwargs)
        +__call__(audio: AudioFile) List~SegmentX~
    }

    class Binarize {
        -onset: float
        -offset: float
        -max_duration: float
        -min_duration_on: float
        -min_duration_off: float
        +__call__(scores: SlidingWindowFeature) Annotation
    }

    class SegmentX {
        <<whisperx.diarize.Segment>>
        +start: float
        +end: float
        +speaker: str
    }

    Vad <|-- Pyannote
    Vad <|-- Silero
    Pyannote --> Binarize : uses for thresholding
    Pyannote --> SegmentX : returns
    Silero --> SegmentX : returns
```

**Table 1: VAD Implementation Comparison**

| Feature | Pyannote | Silero |
|:--------|:---------|:-------|
| Model Source | Local asset (`pytorch_model.bin`) | PyTorch Hub (`snakers4/silero-vad`) |
| Sample Rate | Flexible (via `preprocess_audio`) | 16000 Hz only |
| Device Support | CPU/GPU | CPU/GPU |
| Configuration | `vad_onset`, `vad_offset`, `min_duration_on/off` | `vad_onset`, `chunk_size` |
| Post-processing | Binarization with hysteresis | Direct timestamp extraction |

**Sources:** [whisperx/vads/vad.py:7-12](), [whisperx/vads/pyannote.py:21-49](), [whisperx/vads/silero.py:18-69]()

---

## Pyannote VAD Implementation

The `Pyannote` implementation uses the `pyannote-audio` segmentation model. It is designed to handle local model assets and provides granular control over segment boundaries.

### Model Loading and Initialization

The `load_vad_model` function in `whisperx/vads/pyannote.py` instantiates the pipeline:

1.  **Path Resolution**: It searches for `whisperx/assets/pytorch_model.bin` [whisperx/vads/pyannote.py:24-30]().
2.  **Model Loading**: Uses `Model.from_pretrained(model_fp, token=token)` [whisperx/vads/pyannote.py:41]().
3.  **Hyperparameters**: Sets `onset`, `offset`, `min_duration_on`, and `min_duration_off` [whisperx/vads/pyannote.py:42-45]().
4.  **Pipeline**: Wraps the model in a `VoiceActivityDetection` pipeline [whisperx/vads/pyannote.py:46](). Note that the class `VoiceActivitySegmentation` is used in the code, but it is aliased from `pyannote.audio.pipelines` and refers to `VoiceActivityDetection` [whisperx/vads/pyannote.py:9]().

**Sources:** [whisperx/vads/pyannote.py:21-49]()

### Binarize Class: Hysteresis and Min-Cut

The `Binarize` class implements speech region detection with a "min-cut" operation to ensure segments do not exceed a maximum duration. This class is a modified version of `pyannote.audio.core.segmentation.Binarize` [whisperx/vads/pyannote.py:81]().

**Key Logic:**
-   **Hysteresis**: Uses separate `onset` and `offset` thresholds to determine when speech starts and ends [whisperx/vads/pyannote.py:97-98]().
-   **Min-Cut (Max Duration)**: If a segment exceeds `max_duration`, the algorithm searches for the timestamp with the lowest score in the latter half of the segment to perform a split [whisperx/vads/pyannote.py:140-149]().
-   **Padding**: Active regions can be extended via `pad_onset` and `pad_offset` [whisperx/vads/pyannote.py:100-101]().

**Sources:** [whisperx/vads/pyannote.py:51-175]()

### Segment Merging in Pyannote

The `Pyannote` class itself does not directly implement `merge_chunks`. Instead, the `load_vad_model` function returns a `VoiceActivityDetection` pipeline which internally uses the `Binarize` class for thresholding and segmentation. The `Vad.merge_chunks` static method is then used externally to group these segments.

```mermaid
flowchart TD
    AUDIO["Audio Input"] --> LOAD_VAD_MODEL["load_vad_model()"]
    LOAD_VAD_MODEL --> VAD_PIPELINE["VoiceActivityDetection Pipeline"]
    VAD_PIPELINE --> BINARIZE_CALL["Binarize.__call__(scores)"]
    BINARIZE_CALL --> ANNOTATION["pyannote.core.Annotation"]
    ANNOTATION --> CONVERT_TO_SEGMENTX["Convert to List[SegmentX]"]
    CONVERT_TO_SEGMENTX --> VAD_MERGE_CHUNKS["Vad.merge_chunks()"]
    VAD_MERGE_CHUNKS --> FINAL_MERGED_SEGMENTS["Final Merged Segments"]
```

**Sources:** [whisperx/vads/pyannote.py:21-49](), [whisperx/vads/pyannote.py:108-175]()

---

## Silero VAD Implementation

The `Silero` implementation is a lightweight alternative that loads a JIT-compiled model from PyTorch Hub.

### Detection Process
1.  **Initialization**: The `Silero` constructor loads the `silero_vad` model from `snakers4/silero-vad` PyTorch Hub and extracts necessary utility functions like `get_speech_timestamps` [whisperx/vads/silero.py:26-31]().
2.  **Validation**: The `__call__` method requires exactly 16000Hz audio, raising a `ValueError` otherwise [whisperx/vads/silero.py:39-40]().
3.  **Inference**: It calls `self.get_speech_timestamps` with the audio waveform, model, sampling rate, `max_speech_duration_s` (set to `chunk_size`), and `threshold` (set to `vad_onset`) [whisperx/vads/silero.py:42-51]().
4.  **Output**: Directly converts Silero's dictionary output (containing 'start' and 'end' in samples) into `SegmentX` objects with times in seconds [whisperx/vads/silero.py:52]().

**Sources:** [whisperx/vads/silero.py:18-52]()

---

## Abstract Vad Base Class

The `Vad` class provides the foundation for all VAD logic, most importantly the `merge_chunks` algorithm used to group small speech fragments into larger windows suitable for ASR.

### Vad.merge_chunks Algorithm

This static method groups segments into chunks of a specific `chunk_size`. It iterates through the detected speech segments and merges consecutive segments as long as their combined duration does not exceed `chunk_size`. If adding a segment would exceed `chunk_size`, the current merged chunk is finalized, and a new one begins.

```mermaid
flowchart TD
    START["Input: segments<br/>(List[SegmentX]), chunk_size"] --> INIT["Initialize curr_end=0, merged_segments=[], seg_idxs=[], speaker_idxs=[]"]
    INIT --> SET_CURR_START["curr_start = segments[0].start"]
    SET_CURR_START --> LOOP_SEGMENTS["For each seg in segments:"]
    LOOP_SEGMENTS --> CHECK_CHUNK_SIZE{"(seg.end - curr_start) > chunk_size<br/>AND<br/>(curr_end - curr_start) > 0?"}
    CHECK_CHUNK_SIZE -- "Yes" --> APPEND_CHUNK["Append {start, end, segments} to merged_segments<br/>Reset curr_start, seg_idxs, speaker_idxs"]
    CHECK_CHUNK_SIZE -- "No" --> UPDATE_CURRENT["curr_end = seg.end<br/>Add (seg.start, seg.end) to seg_idxs<br/>Add seg.speaker to speaker_idxs"]
    APPEND_CHUNK --> LOOP_SEGMENTS
    UPDATE_CURRENT --> LOOP_SEGMENTS
    LOOP_SEGMENTS -- "End of segments" --> FINAL_APPEND["Append final chunk to merged_segments"]
    FINAL_APPEND --> RETURN["Return merged_segments (List[Dict])"]
```

**Sources:** [whisperx/vads/vad.py:20-53]()

---

## Integration with ASR Pipeline

The VAD subsystem is typically called during the transcription task to prepare the audio for the ASR model.

1.  **Audio Preprocessing**: The ASR pipeline calls `Vad.preprocess_audio(audio)`. For `Silero`, this method is a no-op [whisperx/vads/silero.py:55-56](). For `Pyannote`, the audio is processed internally by the `VoiceActivityDetection` pipeline.
2.  **Segment Detection**: The pipeline invokes the VAD instance (`__call__`) to get raw speech segments. For `Pyannote`, this involves calling the `VoiceActivityDetection` pipeline [whisperx/vads/pyannote.py:46](). For `Silero`, it calls `get_speech_timestamps` [whisperx/vads/silero.py:42]().
3.  **Chunking**: The pipeline calls `Vad.merge_chunks` to organize these segments into batches for the Faster-Whisper model [whisperx/vads/vad.py:20-53]().

**Sources:** [whisperx/vads/pyannote.py:21-49](), [whisperx/vads/silero.py:33-52](), [whisperx/vads/vad.py:20-53]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisperx/assets/mel_filters.npz](whisperx/assets/mel_filters.npz)
- [whisperx/audio.py](whisperx/audio.py)

</details>



The Audio Processing system in WhisperX is responsible for loading, preprocessing, and converting audio data into features suitable for Automatic Speech Recognition (ASR) and forced alignment. This subsystem serves as the foundation for the entire transcription pipeline, preparing raw audio data for subsequent processing steps.

## Purpose and Scope

The Audio Processing subsystem handles:
- Loading audio files using `ffmpeg` via subprocess.
- Converting audio to a standard format (16kHz mono).
- Preprocessing audio for efficient processing (padding/trimming).
- Computing log-Mel spectrogram features for model input.
- Managing audio hyperparameters and pre-computed Mel filter assets.

For information about Voice Activity Detection that works on processed audio, see [Voice Activity Detection](#4.1). For details on how the ASR system uses the processed audio, see [Automatic Speech Recognition](#3.2).

## Audio Parameters

WhisperX defines several key audio processing constants in [whisperx/audio.py:13-22](). These parameters are hard-coded to match the requirements of the underlying Whisper architecture.

| Parameter | Value | Description |
|-----------|-------|-------------|
| `SAMPLE_RATE` | 16000 | Target sample rate for resampling (16kHz) |
| `N_FFT` | 400 | Window size for FFT |
| `HOP_LENGTH` | 160 | Stride between successive STFT windows (10ms) |
| `CHUNK_LENGTH` | 30 | Standard Whisper chunk duration in seconds |
| `N_SAMPLES` | 480000 | Total samples in a 30s chunk (`CHUNK_LENGTH * SAMPLE_RATE`) |
| `N_FRAMES` | 3000 | Number of frames in a Mel spectrogram input |
| `FRAMES_PER_SECOND` | 100 | Audio frames per second |
| `TOKENS_PER_SECOND` | 50 | Output tokens per second (due to stride 2 convolutions) |

Sources: [whisperx/audio.py:13-22]()

## Audio Processing Pipeline

### Audio Feature Extraction Flow

The following diagram bridges the high-level audio processing steps to the specific functions and internal logic within `whisperx/audio.py`.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Input["Audio Source (File/Array)"]
        Resample["Resampling & Mono Mix"]
        Spectral["Spectral Analysis"]
        Feature["Log-Mel Features"]
    end

    subgraph "Code Entity Space (whisperx/audio.py)"
        Load["load_audio()"]
        PadTrim["pad_or_trim()"]
        Spectro["log_mel_spectrogram()"]
        Filters["mel_filters()"]
        FFT["torch.stft()"]
    end

    Input --> Load
    Load -->|"ffmpeg s16le"| Resample
    Resample --> PadTrim
    PadTrim --> Spectro
    Spectro --> FFT
    FFT -->|"magnitudes²"| Spectral
    Spectral --> Filters
    Filters -->|"mel_filters.npz"| Feature
```

Sources: [whisperx/audio.py:25-159]()

## Core Components

### Audio Loading

The `load_audio` function in [whisperx/audio.py:25-65]() decodes audio files into a normalized NumPy array. It invokes `ffmpeg` as a subprocess to handle various containers and codecs, ensuring the output is always single-channel (mono) at the target `SAMPLE_RATE`.

- **Input**: File path string.
- **Process**: Launches `ffmpeg` with `-f s16le -ac 1 -acodec pcm_s16le`.
- **Normalization**: The resulting 16-bit integer buffer is flattened and divided by `32768.0` to produce a `float32` array in the range `[-1.0, 1.0]` [whisperx/audio.py:65-65]().

Sources: [whisperx/audio.py:25-65]()

### Audio Preprocessing

#### Padding and Trimming
The `pad_or_trim` function [whisperx/audio.py:68-91]() ensures that the audio input matches the `N_SAMPLES` (480,000) requirement of the Whisper encoder.
- If the input is longer than `length`, it is sliced using `index_select` (for tensors) or `take` (for arrays) [whisperx/audio.py:74-85]().
- If shorter, it is zero-padded at the end using `F.pad` or `np.pad` [whisperx/audio.py:81-89]().

Sources: [whisperx/audio.py:68-91]()

### Log-Mel Spectrogram Generation

The `log_mel_spectrogram` function [whisperx/audio.py:112-159]() converts raw waveforms into the frequency-domain representation expected by the models.

1.  **STFT**: Computes the Short-Time Fourier Transform using a Hann window [whisperx/audio.py:149-151]().
2.  **Mel Projection**: Multiplies the squared magnitudes by Mel filterbanks [whisperx/audio.py:154-154]().
3.  **Log Scaling**: Applies `log10` with a floor of `1e-10` to avoid infinities [whisperx/audio.py:156-156]().
4.  **Normalization**: The values are clamped and scaled: `(log_spec + 4.0) / 4.0` [whisperx/audio.py:157-158]().

#### Mel Filter Asset
WhisperX uses pre-computed Mel filters stored in `whisperx/assets/mel_filters.npz` [whisperx/audio.py:106-109](). This avoids a runtime dependency on `librosa`. The filters support both 80-bin (standard Whisper) and 128-bin (large-v3) Mel spectrograms [whisperx/audio.py:105-105]().

Sources: [whisperx/audio.py:94-159](), [whisperx/assets/mel_filters.npz:1-16]()

## Data Flow and Entities

This diagram illustrates the transformation of data types as they pass through the audio processing module.

```mermaid
classDiagram
    class RawFile {
        <<String>>
        Path to .wav, .mp3, etc.
    }
    class Waveform {
        <<np.ndarray>>
        float32, 16kHz
    }
    class AudioTensor {
        <<torch.Tensor>>
        device: cpu/cuda
    }
    class LogMelSpectrogram {
        <<torch.Tensor>>
        shape: (n_mels, n_frames)
    }

    RawFile ..> Waveform : load_audio()
    Waveform ..> AudioTensor : torch.from_numpy()
    AudioTensor ..> LogMelSpectrogram : log_mel_spectrogram()
    
    note for LogMelSpectrogram "n_mels = 80 or 128\nn_frames = 3000 (for 30s)"
```

Sources: [whisperx/audio.py:25-159]()

## Performance Considerations

1.  **LRU Caching**: Mel filterbanks are cached in memory using `@lru_cache(maxsize=None)` to prevent redundant disk I/O when processing multiple files [whisperx/audio.py:94-94]().
2.  **GPU Acceleration**: If a `device` is provided to `log_mel_spectrogram`, the audio tensor is moved to the GPU before performing the STFT and matrix multiplication, significantly speeding up feature extraction [whisperx/audio.py:145-146]().
3.  **Memory Management**: The `pad_or_trim` function operates in-place where possible and handles `torch.Tensor` objects directly to minimize CPU-GPU transfers [whisperx/audio.py:72-81]().

Sources: [whisperx/audio.py:68-159]()

---

# Page: Output Formatting

# Output Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_word_timestamp_interpolation.py](tests/test_word_timestamp_interpolation.py)
- [whisperx/SubtitlesProcessor.py](whisperx/SubtitlesProcessor.py)
- [whisperx/conjunctions.py](whisperx/conjunctions.py)
- [whisperx/utils.py](whisperx/utils.py)

</details>



## Purpose and Scope

This document describes WhisperX's output formatting system, which converts transcription results into various user-friendly file formats including plain text, subtitles (SRT, VTT), TSV, JSON, and Audacity labels. The system handles language-specific formatting, speaker label integration, word-level timestamp generation, and intelligent subtitle line breaking using conjunction-aware logic.

For information about the transcription data structures being formatted, see [Data Schemas and Types](whisperx/utils.py:4.4) (Note: this is a placeholder link, the actual page is `4.4. Data Schemas and Types`). For details about the transcription pipeline that produces these results, see [Transcription Pipeline](whisperx/utils.py:3.1) (Note: this is a placeholder link, the actual page is `3.1. Transcription Pipeline`).

## Writer Architecture

The output formatting system is built around a class hierarchy defined in [whisperx/utils.py:215-232]() with the abstract base class `ResultWriter` and multiple concrete implementations for different file formats.

### ResultWriter Base Class

```mermaid
classDiagram
    class ResultWriter {
        +str extension
        +str output_dir
        +__init__(output_dir)
        +__call__(result, audio_path, options)
        +write_result(result, file, options)*
    }
    
    class WriteTXT {
        +str extension = "txt"
        +write_result(result, file, options)
    }
    
    class SubtitlesWriter {
        +bool always_include_hours
        +str decimal_marker
        +iterate_result(result, options)
        +format_timestamp(seconds)
    }
    
    class WriteVTT {
        +str extension = "vtt"
        +bool always_include_hours = False
        +str decimal_marker = "."
        +write_result(result, file, options)
    }
    
    class WriteSRT {
        +str extension = "srt"
        +bool always_include_hours = True
        +str decimal_marker = ","
        +write_result(result, file, options)
    }
    
    class WriteTSV {
        +str extension = "tsv"
        +write_result(result, file, options)
    }
    
    class WriteAudacity {
        +str extension = "aud"
        +write_result(result, file, options)
    }
    
    class WriteJSON {
        +str extension = "json"
        +write_result(result, file, options)
    }
    
    ResultWriter <|-- WriteTXT
    ResultWriter <|-- SubtitlesWriter
    ResultWriter <|-- WriteTSV
    ResultWriter <|-- WriteAudacity
    ResultWriter <|-- WriteJSON
    SubtitlesWriter <|-- WriteVTT
    SubtitlesWriter <|-- WriteSRT
```

**Sources:** [whisperx/utils.py:215-460]()

The `ResultWriter` base class [whisperx/utils.py:215-232]() defines the common interface:
- `extension`: File extension for the output format.
- `output_dir`: Directory where output files will be written [whisperx/utils.py:219]().
- `__call__`: Entry point that constructs the output filename from the `audio_path` and opens the file for writing [whisperx/utils.py:221-230]().
- `write_result`: Abstract method that subclasses implement to write format-specific content [whisperx/utils.py:231-232]().

### Writer Selection

The `get_writer` function [whisperx/utils.py:434-459]() acts as a factory to instantiate the appropriate writer based on the requested output format. It can return a single writer or a composite function that triggers all standard writers if `output_format` is set to `"all"` [whisperx/utils.py:441-450]().

**Sources:** [whisperx/utils.py:434-459]()

## Output Formats

### Plain Text (TXT)
The `WriteTXT` class [whisperx/utils.py:235-245]() outputs a simple text file with one segment per line. If speaker diarization results are present, it prefixes each line with the speaker ID in brackets, e.g., `[SPEAKER_00]: text` [whisperx/utils.py:240-245]().

### WebVTT (VTT)
The `WriteVTT` class [whisperx/utils.py:362-370]() generates Web Video Text Tracks format. It uses a period `.` as a decimal marker and omits the hour field if it is zero [whisperx/utils.py:364-365]().

### SubRip (SRT)
The `WriteSRT` class [whisperx/utils.py:373-382]() generates standard SubRip subtitles. It uses a comma `,` as a decimal marker and always includes the hour field in timestamps [whisperx/utils.py:375-376]().

### Tab-Separated Values (TSV)
The `WriteTSV` class [whisperx/utils.py:385-402]() creates a file with `start`, `end`, and `text` columns. Timestamps are converted to integer milliseconds [whisperx/utils.py:400]().

### Audacity Labels (AUD)
The `WriteAudacity` class [whisperx/utils.py:404-423]() generates label files importable into Audacity. It uses raw seconds for timestamps and prefixes text with `[[SPEAKER_ID]]` if available [whisperx/utils.py:414-416]().

### JSON
The `WriteJSON` class [whisperx/utils.py:427-431]() dumps the entire result dictionary to a file, preserving all word-level timestamps and metadata [whisperx/utils.py:430]().

**Sources:** [whisperx/utils.py:235-431]()

## Subtitle Processing System

The `SubtitlesWriter` class [whisperx/utils.py:248-359]() provides sophisticated subtitle generation logic shared by VTT and SRT formats. It includes an `iterate_subtitles` generator that processes word-level timing to create balanced subtitle blocks [whisperx/utils.py:262-341]().

### Line Breaking Logic
The system implements intelligent line breaking based on several criteria:
- **Max Width**: Words are appended to a line until `max_line_width` is reached [whisperx/utils.py:280-281]().
- **Max Lines**: Subtitles are yielded once `max_line_count` is reached [whisperx/utils.py:291-294]().
- **Pauses**: A gap of more than 3 seconds between words triggers a subtitle break [whisperx/utils.py:296-297]().
- **Highlighting**: If `highlight_words` is enabled, the writer generates multiple subtitle entries for the same segment, using `<u>` tags to highlight the currently spoken word [whisperx/utils.py:326-339]().

**Sources:** [whisperx/utils.py:248-359]()

## Advanced Subtitle Processing

WhisperX includes an alternative `SubtitlesProcessor` class in [whisperx/SubtitlesProcessor.py:33-201]() designed for advanced splitting and linguistic awareness.

### SubtitlesProcessor Logic

```mermaid
flowchart TD
    A["SubtitlesProcessor"] --> B["determine_advanced_split_points"]
    B --> C{"Check Language"}
    C -->|"Complex Script"| D["Set max_line_length=30"]
    C -->|"Standard"| E["Set max_line_length=45"]
    
    B --> F["Iterate Words"]
    F --> G{"Break Condition?"}
    G -->|"Max Length"| H["Split at Midpoint"]
    G -->|"Comma Found"| I["Split after Comma"]
    G -->|"Conjunction Found"| J["Split before Conjunction"]
    
    H --> K["generate_subtitles_from_split_points"]
    I --> K
    J --> K
    K --> L["Final Subtitle List"]
```

**Sources:** [whisperx/SubtitlesProcessor.py:33-138]()

### Language-Aware Splitting
The processor identifies "complex script" languages (e.g., `th`, `ja`, `zh`, `ar`) and reduces the `max_line_length` to 30 characters to accommodate denser scripts [whisperx/SubtitlesProcessor.py:42-46](). It also uses language-specific comma characters (e.g., `，` for Chinese) and conjunction lists to find natural linguistic break points [whisperx/SubtitlesProcessor.py:35-36]().

### Conjunction-Aware Line Breaking
The `determine_advanced_split_points` function [whisperx/SubtitlesProcessor.py:99-138]() checks if a word is a conjunction using dictionaries from `whisperx/conjunctions.py`. If a conjunction is found and there are sufficient characters before and after it, a split is inserted before that word [whisperx/SubtitlesProcessor.py:133-136]().

### Timestamp Estimation
For words missing timestamps (often due to alignment failures), `estimate_timestamp_for_word` [whisperx/SubtitlesProcessor.py:47-72]() interpolates timing based on adjacent words or segment boundaries, using a heuristic of 0.25s per character for unknown durations [whisperx/SubtitlesProcessor.py:60]().

**Sources:** [whisperx/SubtitlesProcessor.py:33-138](), [whisperx/conjunctions.py:1-47]()

## Language Support and Utilities

### Language Mappings
WhisperX maintains a comprehensive mapping of ISO 639-1 codes to language names in the `LANGUAGES` dictionary [whisperx/utils.py:8-109](). It also identifies languages that do not use spaces (Japanese and Chinese) to ensure correct text joining in subtitles [whisperx/utils.py:127]().

### Timestamp Formatting
The `format_timestamp` utility [whisperx/utils.py:194-212]() handles the conversion of float seconds into `HH:MM:SS.mmm` strings. It supports custom decimal markers (e.g., `,` for SRT) and optional hour inclusion [whisperx/utils.py:209-212]().

### Interpolation
The `interpolate_nans` function [whisperx/utils.py:461-465]() is used to fill missing word timestamps in alignment results. It utilizes pandas' interpolation methods to ensure word-level timestamps are monotonically non-decreasing [tests/test_word_timestamp_interpolation.py:132-139]().

**Sources:** [whisperx/utils.py:8-212](), [whisperx/utils.py:461-465](), [tests/test_word_timestamp_interpolation.py:1-154]()

---

# Page: Data Schemas and Types

# Data Schemas and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisperx/schema.py](whisperx/schema.py)

</details>



## Purpose and Scope

This document defines the `TypedDict` schemas that represent data structures throughout the WhisperX processing pipeline. These schemas specify the shape of transcription results, alignment data, and intermediate processing artifacts. All schema definitions are centralized in [whisperx/schema.py:1-78]().

WhisperX utilizes these types to ensure consistency across its multi-stage pipeline: VAD, ASR, Forced Alignment, and Diarization.

---

## Core Segment Types

### SingleSegment
The `SingleSegment` type represents a transcription segment from the ASR stage, containing utterance-level timestamps without word-level alignment.

```python
class SingleSegment(TypedDict):
    start: float
    end: float
    text: str
    avg_logprob: NotRequired[float]
```

Sources: [whisperx/schema.py:30-38]()

### SingleAlignedSegment
The `SingleAlignedSegment` extends the basic segment with word-level and optional character-level timing information produced by the forced alignment stage.

```python
class SingleAlignedSegment(TypedDict):
    start: float
    end: float
    text: str
    avg_logprob: NotRequired[float]
    words: List[SingleWordSegment]
    chars: Optional[List[SingleCharSegment]]
```

Sources: [whisperx/schema.py:52-62]()

### SingleWordSegment
Represents a single word with precise timing and alignment confidence.

```python
class SingleWordSegment(TypedDict):
    word: str
    start: float
    end: float
    score: float
```

Sources: [whisperx/schema.py:11-18]()

### SingleCharSegment
Provides character-level alignment information, typically used for languages without clear word boundaries or for detailed visualizers.

```python
class SingleCharSegment(TypedDict):
    char: str
    start: float
    end: float
    score: float
```

Sources: [whisperx/schema.py:20-27]()

---

## Result Container Types

### TranscriptionResult
The primary output structure from the ASR stage (before alignment).

```python
class TranscriptionResult(TypedDict):
    segments: List[SingleSegment]
    language: str
```

Sources: [whisperx/schema.py:65-70]()

### AlignedTranscriptionResult
The final output structure after the alignment stage, containing both hierarchical segments and a flattened word list.

```python
class AlignedTranscriptionResult(TypedDict):
    segments: List[SingleAlignedSegment]
    word_segments: List[SingleWordSegment]
```

Sources: [whisperx/schema.py:73-78]()

---

## Internal Processing Types

### SegmentData
The `SegmentData` type holds temporary preprocessing artifacts used internally by the alignment algorithm to map cleaned text back to the original transcript.

```python
class SegmentData(TypedDict):
    clean_char: List[str]
    clean_cdx: List[int]
    clean_wdx: List[int]
    sentence_spans: List[Tuple[int, int]]
```

Sources: [whisperx/schema.py:41-49]()

### ProgressCallback
A type alias for a callable used to track pipeline progress, accepting a float from 0.0 to 1.0.

```python
ProgressCallback = Optional[Callable[[float], None]]
```

Sources: [whisperx/schema.py:3]()

---

## Data Entity Mapping

The following diagram bridges the "Natural Language Space" (Pipeline Stages) to the "Code Entity Space" (Schemas).

**Diagram: Pipeline Stage to Schema Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Audio Input"]
        ASR_Stage["ASR Processing"]
        Align_Stage["Forced Alignment"]
        Diarize_Stage["Speaker Diarization"]
    end

    subgraph "Code Entity Space"
        TR["TranscriptionResult"]
        SS["SingleSegment"]
        ATR["AlignedTranscriptionResult"]
        SAS["SingleAlignedSegment"]
        SWS["SingleWordSegment"]
        
        Input --> ASR_Stage
        ASR_Stage -.->|"produces"| TR
        TR -->|"contains"| SS
        
        Align_Stage -.->|"produces"| ATR
        ATR -->|"contains"| SAS
        SAS -->|"contains"| SWS
        
        Diarize_Stage -.->|"updates"| SWS
    end
    
    ASR_Stage --> Align_Stage
    Align_Stage --> Diarize_Stage
```

Sources: [whisperx/schema.py:1-78](), [whisperx/transcribe.py:124-237]()

---

## Schema Composition and Inheritance

WhisperX schemas are designed to be additive as data moves through the pipeline.

**Diagram: Type Relationship Hierarchy**

```mermaid
classDiagram
    class TranscriptionResult {
        +List[SingleSegment] segments
        +str language
    }
    class AlignedTranscriptionResult {
        +List[SingleAlignedSegment] segments
        +List[SingleWordSegment] word_segments
    }
    class SingleSegment {
        +float start
        +float end
        +str text
        +float avg_logprob
    }
    class SingleAlignedSegment {
        +float start
        +float end
        +str text
        +List[SingleWordSegment] words
        +Optional[List[SingleCharSegment]] chars
    }
    class SingleWordSegment {
        +str word
        +float start
        +float end
        +float score
    }
    
    TranscriptionResult *-- SingleSegment
    AlignedTranscriptionResult *-- SingleAlignedSegment
    AlignedTranscriptionResult *-- SingleWordSegment
    SingleAlignedSegment *-- SingleWordSegment
    SingleAlignedSegment --|> SingleSegment : conceptually extends
```

Sources: [whisperx/schema.py:11-78]()

---

## Field Availability Matrix

Depending on the pipeline stage, different fields within the schemas are guaranteed to be populated.

| Schema | Field | Stage: ASR | Stage: Alignment | Stage: Diarization |
| :--- | :--- | :---: | :---: | :---: |
| `SingleSegment` | `start`/`end` | ✓ | ✓ | ✓ |
| `SingleAlignedSegment` | `words` | ✗ | ✓ | ✓ |
| `SingleAlignedSegment` | `chars` | ✗ | Optional | Optional |
| `SingleWordSegment` | `score` | ✗ | ✓ | ✓ |
| `SingleWordSegment` | `speaker` | ✗ | ✗ | ✓ |
| `TranscriptionResult` | `language` | ✓ | ✓ | ✓ |

Sources: [whisperx/schema.py:1-78](), [whisperx/alignment.py:117-388](), [whisperx/diarize.py:90-143]()

---

# Page: API Reference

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

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisperx/__main__.py](whisperx/__main__.py)
- [whisperx/transcribe.py](whisperx/transcribe.py)

</details>



This page documents the command line interface (CLI) for WhisperX, which provides easy access to WhisperX's audio transcription capabilities. The CLI allows users to transcribe audio files with word-level timestamps, speaker diarization, and supports multiple languages without writing Python code. For programmatic usage through the Python API, see [Python API](5.2).

## Command Line Flow

The WhisperX CLI processes audio through several stages, managing resources efficiently by loading and unloading models as needed. The `cli()` function in `whisperx/__main__.py` serves as the entry point, parsing arguments and delegating the core logic to `transcribe_task`.

```mermaid
flowchart TD
    A["User Input\n(whisperx command)"] --> B["cli()\n[whisperx/__main__.py:12-89]"]
    B --> C["argparse.ArgumentParser\n(Parse Args)"]
    C --> D["transcribe_task()\n[whisperx/transcribe.py:20-238]"]
    D --> E["Load ASR Model\n(load_model)"]
    E --> F["Process Each Audio File"]
    F --> G["VAD & Transcription"]
    G --> H["Unload ASR Model\n(del model, gc.collect, torch.cuda.empty_cache)"]
    H --> I{"Alignment\nrequested?"}
    I -->|Yes| J["Load Alignment Model\n(load_align_model)"]
    J --> K["Align Words\n(align)"]
    K --> L["Unload Alignment Model\n(del align_model, gc.collect, torch.cuda.empty_cache)"]
    I -->|No| M
    L --> M{"Diarization\nrequested?"}
    M -->|Yes| N["Load Diarization Model\n(DiarizationPipeline)"]
    N --> O["Assign Speakers\n(assign_word_speakers)"]
    M -->|No| P
    O --> P["ResultWriter\n(Write Output Files)"]
```

Sources: [whisperx/__main__.py:12-89](), [whisperx/transcribe.py:20-238]()

## Basic Usage

The CLI is accessed using the `whisperx` command after installation:

```bash
whisperx path/to/audio.wav
```

This basic command transcribes the audio file using the default "small" Whisper model and English language.

### Common Usage Examples

```bash
# Transcribe with a larger model for better accuracy
whisperx path/to/audio.wav --model large-v2

# Add word-level highlighting in output
whisperx path/to/audio.wav --highlight_words True

# Transcribe with speaker diarization
whisperx path/to/audio.wav --model large-v2 --diarize

# Specify a non-English language
whisperx path/to/audio.wav --model large-v2 --language de

# Run on CPU (for MacOS or limited GPU systems)
whisperx path/to/audio.wav --compute_type int8 --device cpu
```

Sources: [whisperx/__main__.py:15-31]()

## Implementation: cli() and transcribe_task

The CLI implementation is split between the argument definition in `whisperx/__main__.py` and the execution logic in `whisperx/transcribe.py`.

*   **`cli()`**: Defined in `[whisperx/__main__.py:12-89]()`. It uses `argparse` to define all user-facing flags, handles logging setup via `setup_logging` [whisperx/__main__.py:9](), and calls `transcribe_task` [whisperx/__main__.py:99]().
*   **`transcribe_task()`**: Defined in `[whisperx/transcribe.py:20-238]()`. This function orchestrates the pipeline:
    1.  Loads the ASR model via `whisperx.asr.load_model` [whisperx/transcribe.py:127-145]().
    2.  Iterates through audio files, performing transcription using `model.transcribe` [whisperx/transcribe.py:151-157]().
    3.  Performs forced alignment if `no_align` is False [whisperx/transcribe.py:166-194](). This involves `load_align_model` [whisperx/transcribe.py:169-170]() and `align` [whisperx/transcribe.py:190]().
    4.  Runs diarization if `diarize` is True [whisperx/transcribe.py:197-210](). This involves `DiarizationPipeline` [whisperx/transcribe.py:198]() and `assign_word_speakers` [whisperx/transcribe.py:207]().
    5.  Delegates output writing to `ResultWriter` [whisperx/transcribe.py:213-214]().

Sources: [whisperx/__main__.py:12-89](), [whisperx/transcribe.py:20-238]()

## Command Line Arguments

### Model Selection & Hardware

| Argument | Default | Description |
|----------|---------|-------------|
| `audio` | (required) | Audio file(s) to transcribe. |
| `--model` | `small` | Name of the Whisper model to use. |
| `--model_dir` | `None` | Path to save model files; uses `~/.cache/whisper` by default. |
| `--model_cache_only` | `False` | If True, uses cached models only; does not download. |
| `--device` | `cuda`/`cpu` | Device type for PyTorch inference. |
| `--device_index` | `0` | Device index for FasterWhisper inference. |
| `--batch_size` | `8` | Preferred batch size for inference. |
| `--compute_type` | `default` | `float16` on GPU, `float32` on CPU. Choices: `float16`, `float32`, `int8`. |

Sources: [whisperx/__main__.py:15-23]()

### VAD (Voice Activity Detection) Options

| Argument | Default | Description |
|----------|---------|-------------|
| `--vad_method` | `pyannote` | VAD method to be used (`pyannote` or `silero`). |
| `--vad_onset` | `0.500` | Onset threshold for VAD (see pyannote.audio), reduce this if speech is not being detected. |
| `--vad_offset` | `0.363` | Offset threshold for VAD (see pyannote.audio), reduce this if speech is not being detected. |
| `--chunk_size` | `30` | Chunk size for merging VAD segments. Default is 30, reduce this if the chunk is too long. |

Sources: [whisperx/__main__.py:39-42]()

### Alignment Options

| Argument | Default | Description |
|----------|---------|-------------|
| `--align_model` | `None` | Name of phoneme-level ASR model to do alignment. |
| `--interpolate_method` | `nearest` | For word .srt, method to assign timestamps to non-aligned words, or merge them into neighbouring. |
| `--no_align` | `False` | Do not perform phoneme alignment. |
| `--return_char_alignments`| `False` | Return character-level alignments in the output json file. |

Sources: [whisperx/__main__.py:33-36]()

### Diarization Options

| Argument | Default | Description |
|----------|---------|-------------|
| `--diarize` | `False` | Apply diarization to assign speaker labels to each segment/word. |
| `--min_speakers` | `None` | Minimum number of speakers to in audio file. |
| `--max_speakers` | `None` | Maximum number of speakers to in audio file. |
| `--diarize_model` | `pyannote/...` | Name of the speaker diarization model to use. |
| `--hf_token` | `None` | Hugging Face token for diarization models. (Handled internally by `transcribe_task` [whisperx/transcribe.py:53]()) |
| `--speaker_embeddings` | `False` | Include speaker embeddings in JSON output (only works with `--diarize`). |

Sources: [whisperx/__main__.py:45-50](), [whisperx/transcribe.py:53]()

### Output & Formatting

| Argument | Default | Description |
|----------|---------|-------------|
| `--output_dir`, `-o` | `.` | Directory to save the outputs. |
| `--output_format`, `-f` | `all` | Format of the output file; if not specified, all available formats will be produced. Choices: `all`, `srt`, `vtt`, `txt`, `tsv`, `json`, `aud`. |
| `--max_line_width` | `None` | (not possible with `--no_align`) the maximum number of characters in a line before breaking the line. |
| `--max_line_count` | `None` | (not possible with `--no_align`) the maximum number of lines in a segment; will break lines into smaller segments. |
| `--highlight_words` | `False` | (not possible with `--no_align`) highlight words as they are spoken by adding timestamps. |
| `--segment_resolution` | `sentence` | Resolution for segments: `sentence` or `chunk`. (Not directly exposed as CLI arg, but `max_line_count` and `max_line_width` influence segment splitting). |

Sources: [whisperx/__main__.py:24-25](), [whisperx/__main__.py:70-73]()

### Sampling & Decoding Parameters

| Argument | Default | Description |
|----------|---------|-------------|
| `--task` | `transcribe` | Whether to perform X->X speech recognition (`transcribe`) or X->English translation (`translate`). |
| `--language` | `None` | Language spoken in the audio, specify `None` to perform language detection. |
| `--temperature` | `0` | Temperature to use for sampling. |
| `--best_of` | `5` | Number of candidates when sampling with non-zero temperature. |
| `--beam_size` | `5` | Number of beams in beam search, only applicable when temperature is zero. |
| `--patience` | `1.0` | Optional patience value to use in beam decoding. |
| `--length_penalty` | `1.0` | Optional token length penalty coefficient (alpha). |
| `--suppress_tokens` | `-1` | Comma-separated list of token ids to suppress during sampling; `-1` will suppress most special characters except common punctuations. |
| `--suppress_numerals` | `False` | Whether to suppress numeric symbols and currency symbols during sampling, since wav2vec2 cannot align them correctly. |
| `--initial_prompt` | `None` | Optional text to provide as a prompt for the first window. |
| `--hotwords` | `None` | Hotwords/hint phrases to the model (e.g. "WhisperX, PyAnnote, GPU"); improves recognition of rare/technical terms. |
| `--condition_on_previous_text` | `False` | If True, provide the previous output of the model as a prompt for the next window. |
| `--fp16` | `True` | Whether to perform inference in fp16. |
| `--temperature_increment_on_fallback` | `0.2` | Temperature to increase when falling back when the decoding fails to meet either of the thresholds below. |
| `--compression_ratio_threshold` | `2.4` | If the gzip compression ratio is higher than this value, treat the decoding as failed. |
| `--logprob_threshold` | `-1.0` | If the average log probability is lower than this value, treat the decoding as failed. |
| `--no_speech_threshold` | `0.6` | If the probability of the `<|nospeech|>` token is higher than this value AND the decoding has failed due to `logprob_threshold`, consider the segment as silence. |

Sources: [whisperx/__main__.py:29-30](), [whisperx/__main__.py:51-69]()

### System & Logging

| Argument | Default | Description |
|----------|---------|-------------|
| `--verbose` | `True` | Whether to print out the progress and debug messages. |
| `--log-level` | `None` | Logging level (overrides `--verbose` if set). Choices: `debug`, `info`, `warning`, `error`, `critical`. |
| `--threads` | `0` | Number of threads to use for CPU inference. (Handled internally by `transcribe_task` [whisperx/transcribe.py:95-97]()) |

Sources: [whisperx/__main__.py:26-28](), [whisperx/__main__.py:74-75](), [whisperx/transcribe.py:95-97]()

## Code Entity Mapping

The following diagram bridges CLI flags to the internal classes and functions they configure.

```mermaid
classDiagram
    class CLI_Arguments {
        +audio: str[]
        +model: str
        +model_dir: str
        +model_cache_only: bool
        +device: str
        +device_index: int
        +batch_size: int
        +compute_type: str
        +output_dir: str
        +output_format: str
        +verbose: bool
        +log_level: str
        +task: str
        +language: str
        +align_model: str
        +interpolate_method: str
        +no_align: bool
        +return_char_alignments: bool
        +vad_method: str
        +vad_onset: float
        +vad_offset: float
        +chunk_size: int
        +diarize: bool
        +min_speakers: int
        +max_speakers: int
        +diarize_model: str
        +speaker_embeddings: bool
        +temperature: float
        +beam_size: int
        +patience: float
        +length_penalty: float
        +suppress_tokens: str
        +suppress_numerals: bool
        +initial_prompt: str
        +hotwords: str
        +temperature_increment_on_fallback: float
        +compression_ratio_threshold: float
        +logprob_threshold: float
        +no_speech_threshold: float
        +max_line_width: int
        +max_line_count: int
        +highlight_words: bool
        +hf_token: str
        +threads: int
    }

    class TranscribeTask {
        <<function>>
        transcribe_task(args: dict, parser: argparse.ArgumentParser)
    }

    class ASR_load_model {
        <<function>>
        load_model(model_name, device, device_index, download_root, compute_type, language, asr_options, vad_method, vad_options, task, local_files_only, threads, use_auth_token)
    }

    class Alignment_load_align_model {
        <<function>>
        load_align_model(language, device, model_name, model_dir, model_cache_only)
    }

    class Alignment_align {
        <<function>>
        align(segments, align_model, audio, align_metadata, interpolate_method, return_char_alignments)
    }

    class DiarizationPipeline {
        +__init__(model_name, use_auth_token, device, cache_dir)
        +__call__(audio, min_speakers, max_speakers)
    }

    class Diarization_assign_word_speakers {
        <<function>>
        assign_word_speakers(diarize_segments, word_segments)
    }

    class Output_get_writer {
        <<function>>
        get_writer(output_format, output_dir)
    }

    CLI_Arguments --> TranscribeTask : "parsed by cli() and passed to"
    TranscribeTask --> ASR_load_model : "configures ASR model loading"
    TranscribeTask --> Alignment_load_align_model : "configures alignment model loading"
    TranscribeTask --> Alignment_align : "configures alignment process"
    TranscribeTask --> DiarizationPipeline : "configures diarization model"
    TranscribeTask --> Diarization_assign_word_speakers : "configures speaker assignment"
    TranscribeTask --> Output_get_writer : "configures output writer"

    ASR_load_model -- "uses" --> CLI_Arguments: model, device, device_index, model_dir, compute_type, language, task, vad_method, chunk_size, vad_onset, vad_offset, model_cache_only, threads, hf_token, beam_size, patience, length_penalty, temperature, compression_ratio_threshold, logprob_threshold, no_speech_threshold, initial_prompt, hotwords, suppress_tokens, suppress_numerals
    Alignment_load_align_model -- "uses" --> CLI_Arguments: align_model, language, device, model_dir, model_cache_only
    Alignment_align -- "uses" --> CLI_Arguments: interpolate_method, return_char_alignments
    DiarizationPipeline -- "uses" --> CLI_Arguments: diarize_model, hf_token, device, min_speakers, max_speakers
    Output_get_writer -- "uses" --> CLI_Arguments: output_format, output_dir, highlight_words, max_line_count, max_line_width
```

Sources: [whisperx/__main__.py:12-89](), [whisperx/transcribe.py:20-238](), [whisperx/asr.py:25-50](), [whisperx/alignment.py:17-40](), [whisperx/diarize.py:10-20](), [whisperx/utils.py:100-107]()

## Resource Management

WhisperX CLI manages GPU memory by sequentially loading and unloading models. This is critical for running the full pipeline (ASR + Alignment + Diarization) on consumer GPUs.

1.  **ASR Phase**: The Whisper model is loaded [whisperx/transcribe.py:127-145](). After transcription, it is deleted using `del model`, and `gc.collect()` and `torch.cuda.empty_cache()` are called to free up memory [whisperx/transcribe.py:161-163]().
2.  **Alignment Phase**: The alignment model (e.g., Wav2Vec2) is loaded only after ASR is finished [whisperx/transcribe.py:169-170](). It is similarly cleared after use with `del align_model`, `gc.collect()`, and `torch.cuda.empty_cache()` [whisperx/transcribe.py:195-196]().
3.  **Diarization Phase**: The Pyannote pipeline is loaded last [whisperx/transcribe.py:198]().

Sources: [whisperx/transcribe.py:127-145](), [whisperx/transcribe.py:161-163](), [whisperx/transcribe.py:169-170](), [whisperx/transcribe.py:195-196](), [whisperx/transcribe.py:198]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisperx/__init__.py](whisperx/__init__.py)
- [whisperx/log_utils.py](whisperx/log_utils.py)
- [whisperx/vads/silero.py](whisperx/vads/silero.py)

</details>



The WhisperX Python API provides programmatic access to all core WhisperX functionality, allowing developers to integrate accurate speech processing capabilities into their applications. This documentation covers the essential API components for transcription, alignment, and speaker diarization.

## Lazy Import Mechanism

WhisperX employs a lazy loading mechanism in its top-level `__init__.py`. Functions like `load_model`, `align`, and `load_audio` do not import their respective heavy dependencies (like `torch`, `faster-whisper`, or `transformers`) until the function is actually called. This ensures that simply importing the `whisperx` package remains lightweight and fast.

```python
def _lazy_import(name):
    module = importlib.import_module(f"whisperx.{name}")
    return module

def load_model(*args, **kwargs):
    asr = _lazy_import("asr")
    return asr.load_model(*args, **kwargs)
```

Sources: [whisperx/__init__.py:4-31]()

## API Overview

The following diagram maps the high-level Python API functions to their internal implementation modules and classes.

```mermaid
graph TD
    subgraph "whisperx Package API (__init__.py)"
        LA["load_audio()"]
        LM["load_model()"]
LAM["load_align_model()"]
        AL["align()"]
        AWS["assign_word_speakers()"]
        SL["setup_logging()"]
        GL["get_logger()"]
    end

    subgraph "Internal Implementation"
        LA --> |imports| audio_mod["whisperx.audio"]
        LM --> |imports| asr_mod["whisperx.asr"]
        LAM --> |imports| align_mod["whisperx.alignment"]
        AL --> |imports| align_mod
        AWS --> |imports| diarize_mod["whisperx.diarize"]
        SL --> |imports| log_mod["whisperx.log_utils"]
        GL --> |imports| log_mod
    end

    subgraph "Key Classes"
        asr_mod --> FWP["FasterWhisperPipeline"]
        diarize_mod --> DP["DiarizationPipeline"]
    end
```

Sources: [whisperx/__init__.py:1-57](), [whisperx/vads/silero.py:11](), [whisperx/log_utils.py:1-67]()

## Core API Functions

### Logging Configuration

WhisperX provides built-in logging utilities to manage console and file output across the pipeline.

#### `setup_logging`
Configures the global `whisperx` logger. It sets the log level, defines the format `%(asctime)s - %(name)s - %(levelname)s - %(message)s`, and can optionally direct output to a file.
[whisperx/log_utils.py:9-50]()

#### `get_logger`
Retrieves a logger instance configured with WhisperX settings. If logging hasn't been set up yet, it calls `setup_logging()` with default parameters.
[whisperx/log_utils.py:52-67]()

Sources: [whisperx/log_utils.py:1-67]()

### Transcription

#### `load_model`
Initializes a `FasterWhisperPipeline`. This function handles the selection of VAD methods (Pyannote or Silero) and ASR model instantiation.
[whisperx/__init__.py:19-21]()

#### `load_audio`
Loads an audio file and resamples it to the required 16kHz format using FFmpeg.
[whisperx/__init__.py:24-26]()

### Alignment

#### `load_align_model`
Loads a language-specific alignment model (typically Wav2Vec2-based). It returns the model and a metadata dictionary containing the phoneme/character set and functional parameters.
[whisperx/__init__.py:9-11]()

#### `align`
Takes the `TranscriptionResult` and uses the alignment model to generate precise word-level (and optionally character-level) timestamps.
[whisperx/__init__.py:14-16]()

Sources: [whisperx/__init__.py:9-16]()

### Diarization

#### `DiarizationPipeline`
A wrapper class for Pyannote's speaker diarization models. It requires a HuggingFace token for access to gated models like `pyannote/speaker-diarization-3.1`.
[whisperx/__init__.py:29-31]()

#### `assign_word_speakers`
Integrates diarization segments with transcription results. It uses an `IntervalTree` to efficiently map speaker labels to specific words based on their aligned timestamps.
[whisperx/__init__.py:29-31]()

Sources: [whisperx/__init__.py:29-31]()

## API Data Flow

This diagram illustrates the data transformation from raw audio to a fully annotated transcription result.

```mermaid
flowchart LR
    AudioFile["Audio File / Path"] --> LA["load_audio()"]
    LA --> Waveform["np.ndarray (16kHz)"]
    
    Waveform --> LM["model.transcribe()"]
    LM --> TR["TranscriptionResult (Segments)"]
    
    TR & Waveform --> AL["align()"]
    AL --> ATR["AlignedTranscriptionResult (Words)"]
    
    ATR & Waveform --> DP["DiarizationPipeline()"]
    DP --> DS["Diarization Segments"]
    
    DS & ATR --> AWS["assign_word_speakers()"]
    AWS --> Final["Final Result (Words + Speakers)"]
```

Sources: [whisperx/__init__.py:14-16](), [whisperx/__init__.py:24-26](), [whisperx/__init__.py:29-31]()

## Typical Usage Pattern

The following example demonstrates the complete pipeline for transcribing audio with word-level timestamps and speaker labels:

```python
import whisperx
import gc 

device = "cuda" 
audio_file = "audio.mp3"
batch_size = 16 
compute_type = "float16" 

# 1. Transcribe with original whisper (batched)
model = whisperx.load_model("large-v2", device, compute_type=compute_type)
audio = whisperx.load_audio(audio_file)
result = model.transcribe(audio, batch_size=batch_size)

# 2. Align whisper output
model_a, metadata = whisperx.load_align_model(language_code=result["language"], device=device)
result = whisperx.align(result["segments"], model_a, metadata, audio, device, return_char_alignments=False)

# 3. Assign speaker labels
diarize_model = whisperx.DiarizationPipeline(use_auth_token="YOUR_HF_TOKEN", device=device)
diarize_segments = diarize_model(audio)
result = whisperx.assign_word_speakers(diarize_segments, result)

print(result["segments"]) # Contains 'speaker' keys in segments and words
```

Sources: [whisperx/__init__.py:9-31]()

## Advanced Configuration

### Silero VAD Integration
When using `vad_method="silero"`, the `Silero` class is instantiated. It requires the audio to be exactly 16000Hz and uses speech timestamps from the Silero JIT model to segment audio before ASR.

```python
# Internal Silero VAD call
timestamps = self.get_speech_timestamps(
    audio["waveform"],
    model=self.vad_pipeline,
    sampling_rate=16000,
    threshold=self.vad_onset
)
```

Sources: [whisperx/vads/silero.py:18-52]()

### Memory Management
It is highly recommended to manually clear the GPU cache between pipeline stages if working with large models or limited VRAM.

```python
import torch
import gc

# Clear ASR model
del model
gc.collect()
torch.cuda.empty_cache()

# Clear Alignment model
del model_a
gc.collect()
torch.cuda.empty_cache()
```

Sources: [whisperx/__init__.py:9-11](), [whisperx/__init__.py:19-21]()

---

# Page: Configuration and Deployment

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)

</details>



This section provides an overview of WhisperX's deployment architecture, configuration options, and build system. It covers the dependency management infrastructure, platform-specific installation paths, and CI/CD pipelines that enable WhisperX to run on diverse hardware configurations from consumer CPUs to cloud GPUs.

For detailed dependency specifications and lockfile management, see [Dependencies and Environment](#6.1). For platform-specific installation procedures and optimization strategies, see [Packaging and Release](#6.2). For automated testing and release workflows, see [CI/CD Pipeline](#6.3).

## Deployment Architecture

WhisperX supports multiple deployment models, each with different resource requirements and performance characteristics. The system's modular design allows users to select appropriate configurations based on hardware availability and use case requirements.

```mermaid
graph TB
    subgraph "Deployment Entry Points"
        PIP["pip install whisperx"]
        UVX["uvx whisperx"]
        GIT["uvx git+https://github.com/..."]
        DEV["uv sync --all-extras --dev"]
    end

    subgraph "Configuration Layer"
        PYPROJECT["pyproject.toml<br/>version: 3.8.7rc1<br/>python: >=3.10, <3.14"]
        UVLOCK["uv.lock<br/>resolution-markers<br/>platform wheels"]
    end

    subgraph "Runtime Environments"
        GPU_CUDA["GPU + CUDA 12.8<br/>torch+cu128<br/>triton (Linux x86_64)"]
        CPU_ONLY["CPU Only<br/>torch+cpu<br/>int8 compute_type"]
        MACOS["macOS<br/>torch+cpu<br/>ARM64 / x86_64"]
    end

    subgraph "Model Repositories"
        HF["Hugging Face Hub<br/>alignment models<br/>diarization models"]
        PYANNOTE["pyannote-audio<br/>segmentation-3.0<br/>speaker-diarization-3.1"]
    end

    PIP --> PYPROJECT
    UVX --> PYPROJECT
    GIT --> PYPROJECT
    DEV --> PYPROJECT

    PYPROJECT --> UVLOCK
    UVLOCK --> GPU_CUDA
    UVLOCK --> CPU_ONLY
    UVLOCK --> MACOS

    GPU_CUDA --> HF
    CPU_ONLY --> HF
    MACOS --> HF

    GPU_CUDA --> PYANNOTE
    CPU_ONLY --> PYANNOTE
    MACOS --> PYANNOTE
```

**Sources:** [pyproject.toml:1-26]()

## Configuration Surfaces

WhisperX exposes multiple configuration dimensions that control both deployment characteristics and runtime behavior. These configurations cascade through package installation, model selection, and execution parameters.

```mermaid
graph LR
    subgraph "Installation Configuration"
        PKG_MGR["Package Manager<br/>pip / uv / uvx"]
        PLATFORM["Platform Detection<br/>sys_platform<br/>platform_machine"]
        CUDA_VER["CUDA Toolkit<br/>12.8"]
    end

    subgraph "pyproject.toml Configuration"
        DEPS["dependencies[...]<br/>torch~=2.8.0<br/>pyannote-audio>=4.0.0"]
        UV_SOURCES["tool.uv.sources<br/>pytorch index<br/>pytorch-cpu index"]
        UV_INDEX["tool.uv.index<br/>download.pytorch.org"]
        TRITON_COND["triton conditional<br/>sys_platform == 'linux'<br/>platform_machine == 'x86_64'"]
    end

    subgraph "Runtime Configuration"
        CLI_ARGS["CLI Arguments<br/>--device<br/>--compute_type<br/>--batch_size"]
        MODEL_SEL["Model Selection<br/>--model large-v2<br/>--align_model"]
        HF_TOKEN["--hf_token<br/>for diarization"]
    end

    subgraph "Model Downloads"
        FASTER_WHISPER["faster-whisper<br/>models"]
        ALIGN_MODELS["alignment models<br/>37+ languages"]
        DIAR_MODELS["diarization<br/>pyannote models"]
    end

    PKG_MGR --> DEPS
    PLATFORM --> UV_SOURCES
    CUDA_VER --> UV_INDEX

    DEPS --> UV_SOURCES
    UV_SOURCES --> UV_INDEX
    UV_SOURCES --> TRITON_COND

    CLI_ARGS --> FASTER_WHISPER
    MODEL_SEL --> ALIGN_MODELS
    HF_TOKEN --> DIAR_MODELS
```

**Sources:** [pyproject.toml:11-26](), [pyproject.toml:55-78]()

### Installation-Time Configuration

WhisperX uses the `uv` package manager's advanced dependency resolution features to provide platform-specific builds. The platform selection logic is encoded in `pyproject.toml` using marker-based conditional dependencies:

| Platform | PyTorch Source | Triton Support | Compute Capability |
|----------|---------------|----------------|-------------------|
| macOS (all architectures) | `pytorch-cpu` index | Not installed | CPU only |
| Linux x86_64 | `pytorch` index (CUDA 12.8) | Installed (>=3.3.0) | CUDA float16/int8 |
| Linux ARM64/other | `pytorch-cpu` index | Not installed | CPU only |
| Windows x86_64 | `pytorch` index (CUDA 12.8) | Not installed | CUDA float16/int8 |

This ensures users receive appropriate binaries without manual PyTorch installation [pyproject.toml:55-68]().

**Sources:** [pyproject.toml:55-78]()

## Dependency Resolution Architecture

WhisperX uses a two-tier dependency specification system combining `pyproject.toml` (source of truth) with `uv.lock` (reproducible resolution).

```mermaid
graph TB
    subgraph "Dependency Specification"
        PYPROJ["pyproject.toml<br/>[project.dependencies]"]
        REQUIRES["requires-python: '>=3.10, <3.14'"]
    end

    subgraph "Core Dependencies"
        TORCH["torch~=2.8.0"]
        TORCHAUDIO["torchaudio~=2.8.0"]
        CTRANSLATE["ctranslate2>=4.5.0"]
        FASTER_W["faster-whisper>=1.2.0"]
        PYANNOTE["pyannote-audio>=4.0.0"]
        TRANSFORMERS["transformers>=4.48.0"]
        TORCHCODEC["torchcodec>=0.6.0,<0.8.0"]
    end

    subgraph "Platform Resolution"
        UVLOCK["uv.lock<br/>resolution-markers"]
        MARKER_1["python_full_version >= '3.13'<br/>sys_platform == 'darwin'"]
        MARKER_2["platform_machine == 'x86_64'<br/>sys_platform != 'darwin'"]
    end

    subgraph "Resolved Packages"
        PKG_1["torch-2.8.0+cpu<br/>pytorch-cpu index"]
        PKG_2["torch-2.8.0+cu128<br/>pytorch index"]
        PKG_3["triton-3.3.0<br/>Linux x86_64 only"]
    end

    PYPROJ --> REQUIRES
    PYPROJ --> TORCH
    PYPROJ --> TORCHAUDIO
    PYPROJ --> CTRANSLATE
    PYPROJ --> FASTER_W
    PYPROJ --> PYANNOTE
    PYPROJ --> TRANSFORMERS
    PYPROJ --> TORCHCODEC

    TORCH --> UVLOCK
    TORCHAUDIO --> UVLOCK

    UVLOCK --> MARKER_1
    UVLOCK --> MARKER_2

    MARKER_1 --> PKG_1
    MARKER_2 --> PKG_2
    MARKER_2 --> PKG_3
```

**Sources:** [pyproject.toml:8-26]()

### Custom PyPI Indices

WhisperX defines two custom PyPI indices for PyTorch distribution [pyproject.toml:70-78]():

```toml
[[tool.uv.index]]
name = "pytorch"
url = "https://download.pytorch.org/whl/cu128"
explicit = true

[[tool.uv.index]]
name = "pytorch-cpu"
url = "https://download.pytorch.org/whl/cpu"
explicit = true
```

The `explicit = true` flag prevents these indices from being used for packages other than those explicitly configured in `[tool.uv.sources]` [pyproject.toml:73](), [pyproject.toml:78]().

**Sources:** [pyproject.toml:70-78](), [pyproject.toml:55-68]()

## Build and Distribution

WhisperX uses a setuptools-based build system with modern PEP 517/518 support.

```mermaid
graph LR
    subgraph "Build Configuration"
        PYPROJ_BUILD["[build-system]<br/>requires: setuptools"]
        SETUPTOOLS["[tool.setuptools]<br/>include-package-data: true"]
        PKG_FIND["packages.find<br/>include: whisperx*"]
    end

    subgraph "Entry Points"
        SCRIPT_DEF["[project.scripts]<br/>whisperx = whisperx.__main__:cli"]
    end

    subgraph "Build Artifacts"
        WHEEL["whisperx-3.8.7rc1-py3-none-any.whl"]
        SDIST["whisperx-3.8.7rc1.tar.gz"]
    end

    PYPROJ_BUILD --> WHEEL
    SETUPTOOLS --> WHEEL
    PKG_FIND --> WHEEL

    SCRIPT_DEF --> WHEEL
```

**Sources:** [pyproject.toml:32-43](), [pyproject.toml:1-9]()

The entry point `whisperx = "whisperx.__main__:cli"` [pyproject.toml:33]() creates a command-line executable that invokes the CLI function.

## CI/CD Pipeline

WhisperX utilizes GitHub Actions for automated building, testing, and release management.

### Build and Release Workflow
The `build-and-release.yml` workflow automates the publishing process to PyPI and GitHub:
- **Trigger:** Published release.
- **Tooling:** Uses `uv` version `0.11.6`.
- **Verification:** Checks if the `uv.lock` file is up to date.
- **Artifacts:** Builds the package using `uv build` and uploads `.whl` files to GitHub Releases and PyPI.

**Sources:** No file content was provided for `.github/workflows/build-and-release.yml`.

## Version Constraints

WhisperX maintains strict version constraints to ensure compatibility:

| Dependency | Version Constraint | Rationale |
|------------|-------------------|-----------|
| `python` | `>=3.10, <3.14` | Modern syntax, type hints |
| `torch` | `~=2.8.0` | API stability |
| `torchaudio` | `~=2.8.0` | Paired with torch |
| `pyannote-audio` | `>=4.0.0` | Diarization engine |
| `transformers` | `>=4.48.0` | Hugging Face integration |
| `ctranslate2` | `>=4.5.0` | C++ inference backend |
| `torchcodec` | `0.6.0 <= x < 0.8.0` | Platform-specific audio decoding |

**Sources:** [pyproject.toml:8-26](), [pyproject.toml:48-50]()

---

For detailed information about each configuration domain, proceed to the following sections:
- **[Dependencies and Environment](#6.1)** - Dependency stack analysis, version constraints, lockfile structure.
- **[Packaging and Release](#6.2)** - Packaging configuration, build-and-release workflow.
- **[CI/CD Pipeline](#6.3)** - Automated testing, release workflows, security scanning.

---

# Page: Dependencies and Environment

# Dependencies and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>





This document details WhisperX's dependency stack, version constraints, and environment configuration. It covers the core and optional dependencies, platform-specific package resolution using `uv`, and the lockfile system that ensures reproducible builds across different platforms.

For installation instructions and setup procedures, see [Installation and Setup](#2). For platform-specific deployment configurations, see [Packaging and Release](#6.2).

---

## Dependency Overview

WhisperX requires Python 3.10 through 3.13 and depends on a curated set of machine learning libraries optimized for speech processing. The dependency stack is divided into core ML frameworks, speech processing libraries, and utility packages.

### Code-to-System Mapping: Dependency Stack
The following diagram maps high-level system components to the specific packages and version constraints defined in the project configuration.

```mermaid
graph TB
    subgraph "Application Entry"
        CLI["whisperx.__main__:cli"]
    end
    
    subgraph "Core ML Frameworks"
        TORCH["torch ~=2.8.0"]
        TORCHAUDIO["torchaudio ~=2.8.0"]
        CTRANSLATE["ctranslate2 >=4.5.0"]
        TRANSFORMERS["transformers >=4.48.0"]
    end
    
    subgraph "Speech Processing"
        FASTER_WHISPER["faster-whisper >=1.2.0"]
        PYANNOTE["pyannote-audio >=4.0.0"]
        TORCHCODEC["torchcodec >=0.6.0,<0.8.0"]
    end
    
    subgraph "Data & Utilities"
        NUMPY["numpy >=2.1.0"]
        PANDAS["pandas >=2.2.3"]
        NLTK["nltk >=3.9.1"]
        HF_HUB["huggingface-hub >=0.28.1"]
    end
    
    subgraph "Platform-Specific (Linux x86_64)"
        TRITON["triton >=3.3.0"]
    end
    
    CLI --> TORCH
    CLI --> TORCHAUDIO
    CLI --> CTRANSLATE
    CLI --> TRANSFORMERS
    CLI --> FASTER_WHISPER
    CLI --> PYANNOTE
    CLI --> NUMPY
    CLI --> PANDAS
    CLI --> NLTK
    CLI --> HF_HUB
    CLI --> TRITON
    
    PYANNOTE --> TORCHCODEC
    FASTER_WHISPER --> CTRANSLATE
```

**Sources:** [pyproject.toml:11-26](), [pyproject.toml:33-33]()

---

## Core Dependencies

### Machine Learning Frameworks

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `torch` | `~=2.8.0` | Core tensor computation and neural network execution |
| `torchaudio` | `~=2.8.0` | Audio processing and spectrogram generation |
| `ctranslate2` | `>=4.5.0` | Optimized inference engine for Whisper models |
| `transformers` | `>=4.48.0` | Hugging Face model loading and tokenization |
| `torchvision` | `~=0.23.0` | Required transitive dependency for some ML workflows |

The tilde operator (`~=`) for PyTorch packages ensures compatibility at the minor version level (2.8.x) while allowing patch updates. This prevents breaking changes while enabling bug fixes.

**Sources:** [pyproject.toml:12-12](), [pyproject.toml:20-22](), [pyproject.toml:24-24]()

### Speech Processing Libraries

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `faster-whisper` | `>=1.2.0` | CTranslate2-based Whisper implementation for ASR |
| `pyannote-audio` | `>=4.0.0` | Voice activity detection and speaker diarization |
| `torchcodec` | `>=0.6.0,<0.8.0` | Optimized audio/video decoding (conditionally installed) |

WhisperX now requires `pyannote-audio >=4.0.0`, which introduces a dependency on `torchcodec` for efficient audio loading.

**Sources:** [pyproject.toml:13-13](), [pyproject.toml:18-18](), [pyproject.toml:23-23]()

### Data Processing Libraries

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `numpy` | `>=2.1.0` | Numerical array operations for audio processing |
| `pandas` | `>=2.2.3` | DataFrame structures for alignment and subtitle generation |
| `nltk` | `>=3.9.1` | Text tokenization for character-level alignment |
| `huggingface-hub` | `>=0.28.1` | Model downloads from Hugging Face Hub |
| `omegaconf` | `>=2.3.0` | Configuration management |

**Sources:** [pyproject.toml:14-17](), [pyproject.toml:19-19]()

---

## Platform-Specific Dependencies

WhisperX uses platform markers to conditionally install dependencies. This is particularly important for `torchcodec`, which lacks wheels for certain architectures like Linux `aarch64`.

### Code-to-System Mapping: Platform Resolution
The following diagram illustrates how `uv` and `pyproject.toml` resolve specific binary dependencies based on the target environment.

```mermaid
graph LR
    subgraph "Environment Check"
        PLATFORM{"Platform & Arch"}
    end
    
    subgraph "Darwin (macOS)"
        MAC_TORCH["torch 2.8.0<br/>pytorch-cpu index"]
        MAC_CODEC["torchcodec >=0.6.0"]
    end
    
    subgraph "Linux x86_64"
        LINUX_X86_TORCH["torch 2.8.0+cu128<br/>pytorch index"]
        LINUX_TRITON["triton >=3.3.0"]
        LINUX_CODEC["torchcodec >=0.6.0"]
    end
    
    subgraph "Linux ARM (aarch64)"
        ARM_TORCH["torch 2.8.0<br/>pytorch-cpu index"]
        ARM_NO_CODEC["torchcodec EXCLUDED"]
    end
    
    PLATFORM -->|"sys_platform == 'darwin'"| MAC_TORCH
    PLATFORM -->|"sys_platform == 'darwin'"| MAC_CODEC
    
    PLATFORM -->|"x86_64 + linux"| LINUX_X86_TORCH
    PLATFORM -->|"x86_64 + linux"| LINUX_TRITON
    PLATFORM -->|"x86_64 + linux"| LINUX_CODEC
    
    PLATFORM -->|"aarch64 + linux"| ARM_TORCH
    PLATFORM -->|"aarch64 + linux"| ARM_NO_CODEC
```

### Dependency Overrides
WhisperX explicitly manages `torchcodec` to prevent installation failures on unsupported platforms (e.g., Linux aarch64) where wheels are unavailable.

```toml
[tool.uv]
override-dependencies = [
    "torchcodec>=0.6.0,<0.8.0; (sys_platform == 'linux' and platform_machine == 'x86_64') or sys_platform == 'darwin' or sys_platform == 'win32'",
]
```

**Sources:** [pyproject.toml:23-23](), [pyproject.toml:48-50]()

---

## PyTorch Index Configuration

WhisperX uses the `uv` package manager's index feature to route requests to specific PyTorch wheels (CUDA 12.8 vs CPU).

### Index Selection Rules

| Package | Platform Marker | Index | URL |
|---------|----------------|-------|-----|
| `torch` | `sys_platform == 'darwin'` | `pytorch-cpu` | `https://download.pytorch.org/whl/cpu` |
| `torch` | `platform_machine == 'x86_64' and sys_platform != 'darwin'` | `pytorch` | `https://download.pytorch.org/whl/cu128` |
| `triton` | `sys_platform == 'linux'` | `pytorch` | `https://download.pytorch.org/whl/cu128` |

**Sources:** [pyproject.toml:55-78]()

---

## Dependency Lockfile (uv.lock)

The `uv.lock` file ensures reproducible installations by locking exact versions and hashes. It includes resolution markers for 25 distinct platform/Python combinations.

### Lockfile Structure

```mermaid
graph TB
    subgraph "uv.lock Metadata"
        VERSION["version = 1"]
        REVISION["revision = 3"]
        PYTHON_REQ["requires-python = '>=3.10, <3.14'"]
    end
    
    subgraph "Resolution Matrix"
        MARKERS["25 platform/Python<br/>combinations"]
        M1["Python 3.13 + Darwin"]
        M2["Python 3.12 + Linux x86_64"]
        M3["Python 3.11 + Linux aarch64"]
    end
    
    subgraph "Package Definitions"
        PKG["[[package]] declarations"]
        PKG_AIO["name = 'aiohttp'<br/>version = '3.12.15'"]
    end
    
    VERSION --> MARKERS
    REVISION --> MARKERS
    MARKERS --> M1
    MARKERS --> M2
    MARKERS --> M3
    MARKERS --> PKG
    PKG --> PKG_AIO
```

**Sources:** [uv.lock:1-25](), [uv.lock:43-46]()

---

## Python Version Requirements

WhisperX supports Python 3.10 through 3.13:

```python
requires-python = ">=3.10, <3.14"
```

The codebase uses a `.python-version` file to signal the preferred development environment version (3.10).

**Sources:** [pyproject.toml:8-8](), [.python-version:1-1]()

---

## Build System and Assets

### Setuptools Configuration
WhisperX uses `setuptools` and includes package data to bundle necessary assets.

```toml
[tool.setuptools]
include-package-data = true

[tool.setuptools.packages.find]
where = ["."]
include = ["whisperx*"]
```

**Sources:** [pyproject.toml:35-43]()

### Manifest Assets
The `MANIFEST.in` file ensures that the `mel_filters.npz` asset and other non-Python files are included in the final distribution.

```
include whisperx/assets/*
include LICENSE
include requirements.txt
```

**Sources:** [MANIFEST.in:1-3]()

---

## Summary Dependency Table

| Category | Primary Packages | Code Reference |
|----------|------------------|----------------|
| **ASR Inference** | `faster-whisper`, `ctranslate2` | `whisperx/asr.py` |
| **Diarization** | `pyannote-audio`, `torchcodec` | `whisperx/diarize.py` |
| **Alignment** | `transformers`, `nltk` | `whisperx/alignment.py` |
| **Audio Processing** | `torchaudio`, `numpy` | `whisperx/audio.py` |
| **CLI** | `setuptools` (entry points) | `whisperx/__main__.py` |

**Sources:** [pyproject.toml:11-26](), [pyproject.toml:33-33]()

---

# Page: Packaging and Release

# Packaging and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-release.yml](.github/workflows/build-and-release.yml)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)

</details>



This page details the packaging configuration for WhisperX, including how `setuptools` is used to define package metadata, include necessary data files, and specify the command-line entry point. It also describes the automated build and release workflow that publishes Python wheels to GitHub Releases and PyPI using `uv`.

## Packaging Configuration

WhisperX uses `pyproject.toml` for its build system configuration, leveraging `setuptools` for packaging.

### Project Metadata

The `[project]` section in `pyproject.toml` defines core package metadata:
- **Name**: `whisperx` [pyproject.toml:4]()
- **Version**: `3.8.7rc1` (example) [pyproject.toml:5]()
- **Description**: "Time-Accurate Automatic Speech Recognition using Whisper." [pyproject.toml:6]()
- **Authors**: Max Bain [pyproject.toml:3]()
- **License**: BSD 2-Clause [pyproject.toml:9](), [LICENSE:1-24]()
- **Python Requirement**: `>=3.10, <3.14` [pyproject.toml:8]()
- **Repository URL**: `https://github.com/m-bain/whisperx` [pyproject.toml:2]()

### Dependencies

The `dependencies` array lists the core runtime requirements for WhisperX, including `ctranslate2`, `faster-whisper`, `pyannote-audio`, `torch`, `transformers`, and others [pyproject.toml:11-26]().
Optional dependencies, such as `pytest` for development, are defined under `[project.optional-dependencies]` [pyproject.toml:29-30]().

### Package Data and `MANIFEST.in`

To ensure non-code files are included in the distributed package, `setuptools` is configured to `include-package-data = true` [pyproject.toml:39]().
The `MANIFEST.in` file explicitly lists additional files to be included:
- `whisperx/assets/*`: All files within the `assets` directory, which typically contains model-related data or configuration files [MANIFEST.in:1]().
- `LICENSE`: The project's license file [MANIFEST.in:2]().
- `requirements.txt`: Although dependencies are primarily managed via `pyproject.toml`, this file might be included for reference or specific build environments [MANIFEST.in:3]().

### Entry Point Script

The `[project.scripts]` section defines the command-line entry point for WhisperX [pyproject.toml:32-33]():
- `whisperx = "whisperx.__main__:cli"`: This maps the `whisperx` command to the `cli` function within the `whisperx.__main__` module. When `whisperx` is executed from the command line, it invokes this function.

#### Diagram: Packaging Configuration Overview
```mermaid
graph TD
    A[pyproject.toml] --> B{Project Metadata}
    A --> C{Dependencies}
    A --> D{Package Data Configuration}
    A --> E{Entry Point Script}

    B --> B1["name = 'whisperx'"]
    B --> B2["version = '3.8.7rc1'"]
    B --> B3["authors = 'Max Bain'"]
    B --> B4["license = 'BSD 2-Clause'"]
    B --> B5["requires-python = '>=3.10, <3.14'"]
    B --> B6["repository = 'https://github.com/m-bain/whisperx'"]

    C --> C1["ctranslate2"]
    C --> C2["faster-whisper"]
    C --> C3["pyannote-audio"]
    C --> C4["torch"]
    C --> C5["transformers"]
    C --> C6["... (other dependencies)"]
    C --> C7["dev (optional): pytest"]

    D --> D1["tool.setuptools.include-package-data = true"]
    D --> D2[MANIFEST.in]
    D2 --> D2a["include whisperx/assets/*"]
    D2 --> D2b["include LICENSE"]
    D2 --> D2c["include requirements.txt"]

    E --> E1["whisperx = 'whisperx.__main__:cli'"]
```
Sources: [pyproject.toml:1-44](), [MANIFEST.in:1-3](), [LICENSE:1-24]()

## Build and Release Workflow

WhisperX uses a GitHub Actions workflow (`.github/workflows/build-and-release.yml`) to automate the building and publishing of packages. This workflow is triggered upon the creation of a new GitHub Release [.github/workflows/build-and-release.yml:3-5]().

### Workflow Steps

1.  **Checkout**: The repository code is checked out [.github/workflows/build-and-release.yml:15-19]().
2.  **Install `uv`**: The `uv` package manager is installed, specifying a particular version and Python environment [.github/workflows/build-and-release.yml:21-26](). `uv` is used for its speed and reliability in dependency management and package building.
3.  **Check Lockfile**: `uv lock --check` verifies that the `uv.lock` file (which pins exact dependency versions) is up to date, ensuring reproducible builds [.github/workflows/build-and-release.yml:28]().
4.  **Build Package**: `uv build` is executed to create the distributable wheel (`.whl`) files. This command respects the `pyproject.toml` configuration for package data and dependencies [.github/workflows/build-and-release.yml:30]().
5.  **Release to GitHub**: The built wheel files (`dist/*.whl`) are uploaded as assets to the corresponding GitHub Release. This step uses the `gh release upload` command and requires a `GH_TOKEN` for authentication [.github/workflows/build-and-release.yml:32-37]().
6.  **Publish to PyPI**: Finally, `uv publish` is used to upload the package to the Python Package Index (PyPI). This requires an API token (`UV_PUBLISH_TOKEN`) stored as a GitHub Secret for authentication [.github/workflows/build-and-release.yml:39-42]().

#### Diagram: Build and Release Workflow
```mermaid
graph TD
    A[New GitHub Release Published] --> B{GitHub Actions Workflow Triggered}
    B --> C[Checkout Repository]
    C --> D[Install uv]
    D --> E[Check uv.lock for Consistency]
    E --> F[uv build: Create Wheel Package]
    F --> G{Upload to GitHub Releases}
    G --> H[Publish to PyPI via uv publish]

    subgraph GitHub Actions
        B
        C
        D
        E
        F
        G
        H
    end

    subgraph Artifacts
        F -- "dist/*.whl" --> G
        F -- "dist/*.whl" --> H
    end

    subgraph External Services
        G -- "GH_TOKEN" --> GitHubReleases["GitHub Releases"]
        H -- "UV_PUBLISH_TOKEN" --> PyPI["PyPI"]
    end

    G --> GitHubReleases
    H --> PyPI
```
Sources: [.github/workflows/build-and-release.yml:1-42]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-release.yml](.github/workflows/build-and-release.yml)
- [.github/workflows/python-compatibility.yml](.github/workflows/python-compatibility.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)

</details>



## Purpose and Scope

This document describes the automated continuous integration and continuous deployment (CI/CD) infrastructure for WhisperX. The pipeline consists of GitHub Actions workflows that ensure code quality through compatibility testing, perform security analysis, and automate the release process for distributing packages to PyPI and GitHub Releases. These workflows leverage the `uv` package manager for fast, reproducible builds and dependency resolution.

## Overview

WhisperX uses GitHub Actions to implement a multi-stage CI/CD pipeline. The system validates the package across multiple Python versions (3.10–3.13), runs a comprehensive test suite using `pytest`, performs security scanning via `zizmor`, and automates the build/publish cycle for official releases.

**Pipeline Architecture**

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main"]
        PR["Pull Request"]
        Manual["workflow_dispatch"]
        Release["Release Published"]
    end
    
    subgraph "python-compatibility.yml"
        MatrixComp["Python Matrix<br/>3.10, 3.11, 3.12, 3.13"]
        SyncComp["uv sync --all-extras"]
        ImportTest["Import Test"]
    end

    subgraph "tests.yml"
        MatrixTest["Python Matrix<br/>3.10, 3.11, 3.12, 3.13"]
        SyncTest["uv sync --all-extras"]
        Pytest["uv run pytest tests/"]
    end

    subgraph "zizmor.yml"
        ZizmorScan["Security Analysis<br/>zizmor-action"]
    end
    
    subgraph "build-and-release.yml"
        Build["uv build"]
        GHRelease["GitHub Release Upload"]
        PyPIRelease["PyPI Publish"]
    end
    
    Push --> MatrixComp
    PR --> MatrixComp
    Push --> MatrixTest
    PR --> MatrixTest
    Push --> ZizmorScan
    PR --> ZizmorScan
    
    MatrixComp --> SyncComp --> ImportTest
    MatrixTest --> SyncTest --> Pytest
    
    Release --> Build
    Build --> GHRelease
    Build --> PyPIRelease
    
    style MatrixComp fill:#f9f9f9
    style MatrixTest fill:#f9f9f9
    style ZizmorScan fill:#f9f9f9
    style Build fill:#f9f9f9
```

Sources: [.github/workflows/python-compatibility.yml:1-9](), [.github/workflows/tests.yml:1-9](), [.github/workflows/build-and-release.yml:1-6](), [.github/workflows/zizmor.yml:1-8]()

## Python Compatibility Testing

The `python-compatibility.yml` workflow validates that WhisperX can be installed and imported across all supported Python versions. This workflow runs on every push to the `main` branch, on all pull requests, and can be manually triggered.

### Workflow Configuration

| Property | Value |
|----------|-------|
| Workflow Name | `Python Compatibility Test` |
| File Path | `.github/workflows/python-compatibility.yml` |
| Triggers | `push` (main), `pull_request` (main), `workflow_dispatch` |
| Runner | `ubuntu-latest` |
| Python Versions | 3.10, 3.11, 3.12, 3.13 |
| UV Version | 0.11.6 |

Sources: [.github/workflows/python-compatibility.yml:12-30]()

### Matrix Strategy and Steps

The workflow uses a matrix strategy to execute tests in parallel across four Python versions.

1.  **Checkout**: Uses `actions/checkout@de0fac2e4500dabe0009e67214ff5f5447ce83dd` with `persist-credentials: false` for security. [[.github/workflows/python-compatibility.yml:22-25]]()
2.  **Install UV**: Installs `uv` version `0.11.6` and sets the Python version based on the matrix. [[.github/workflows/python-compatibility.yml:26-31]]()
3.  **Lockfile Check**: Runs `uv lock --check` to ensure `uv.lock` is synchronized with `pyproject.toml`. [[.github/workflows/python-compatibility.yml:33-34]]()
4.  **Install Project**: Runs `uv sync --all-extras` to install the package and all optional dependencies. [[.github/workflows/python-compatibility.yml:36-37]]()
5.  **Import Test**: Executes `uv run python -c "import whisperx; print('Successfully imported whisperx')"` to verify runtime availability. [[.github/workflows/python-compatibility.yml:39-42]]()

Sources: [.github/workflows/python-compatibility.yml:22-40]()

## Automated Testing Suite

The `tests.yml` workflow executes the project's test suite using `pytest`. This ensures that functional logic remains intact across supported environments.

### Workflow Configuration

| Property | Value |
|----------|-------|
| Workflow Name | `Tests` |
| File Path | `.github/workflows/tests.yml` |
| Triggers | `push` (main), `pull_request` (main), `workflow_dispatch` |
| Runner | `ubuntu-latest` |
| Python Versions | 3.10, 3.11, 3.12, 3.13 |
| UV Version | 0.11.6 |
| Command | `uv run pytest tests/ -v` |

Sources: [.github/workflows/tests.yml:1-36]()

### Test Execution Steps

1.  **Checkout**: Uses `actions/checkout@de0fac2e4500dabe0009e67214ff5f5447ce83dd` with `persist-credentials: false`. [[.github/workflows/tests.yml:22-25]]()
2.  **Install UV**: Installs `uv` version `0.11.6` and sets the Python version. [[.github/workflows/tests.yml:26-31]]()
3.  **Install Project**: Runs `uv sync --all-extras` to install dependencies. [[.github/workflows/tests.yml:33-34]]()
4.  **Run Tests**: Executes `uv run pytest tests/ -v` to run the test suite. [[.github/workflows/tests.yml:36-37]]()

Sources: [.github/workflows/tests.yml:22-36]()

## Security Analysis

The `zizmor.yml` workflow performs static analysis of GitHub Actions workflows to identify security vulnerabilities, such as command injection or insecure permissions.

### Workflow Configuration

| Property | Value |
|----------|-------|
| Workflow Name | `GitHub Actions Security Analysis with zizmor` |
| File Path | `.github/workflows/zizmor.yml` |
| Triggers | `push` (main), `pull_request` (any branch) |
| Runner | `ubuntu-latest` |

Sources: [.github/workflows/zizmor.yml:1-8]()

### Analysis Steps

1.  **Checkout repository**: Uses `actions/checkout@de0fac2e4500dabe0009e67214ff5f5447ce83dd` with `persist-credentials: false`. [[.github/workflows/zizmor.yml:20-23]]()
2.  **Run zizmor**: Executes the `zizmorcore/zizmor-action@5f14fd08f7cf1cb1609c1e344975f152c7ee938d` action. [[.github/workflows/zizmor.yml:25-27]]()
    - **Permissions**: Requires `security-events: write` to report findings to the GitHub Security tab, `contents: read`, and `actions: read`. [[.github/workflows/zizmor.yml:15-18]]()

Sources: [.github/workflows/zizmor.yml:15-26]()

## Build and Release Workflow

The `build-and-release.yml` workflow automates the publication of WhisperX when a new release is published on GitHub. It builds wheel distribution files and publishes them to both GitHub Releases and PyPI.

### Release Process Flow

```mermaid
stateDiagram-v2
    [*] --> ReleasePublished: GitHub Release Event
    ReleasePublished --> BuildJob
    
    state BuildJob {
        [*] --> SetupUV: Python 3.10
        SetupUV --> LockCheck: uv lock --check
        LockCheck --> BuildDist: uv build
        BuildDist --> [*]
    }
    
    BuildJob --> GitHubUpload: gh release upload
    BuildJob --> PyPIPublish: uv publish
    
    GitHubUpload --> [*]
    PyPIPublish --> [*]
```

Sources: [.github/workflows/build-and-release.yml:9-42]()

### Build and Publish Steps

1.  **Checkout**: Uses `actions/checkout@de0fac2e4500dabe0009e67214ff5f5447ce83dd` with `persist-credentials: false`. [[.github/workflows/build-and-release.yml:15-19]]()
2.  **Install uv**: Installs `uv` version `0.11.6` for Python `3.10`. [[.github/workflows/build-and-release.yml:21-26]]()
3.  **Check if lockfile is up to date**: Runs `uv lock --check` to ensure `uv.lock` is consistent. [[.github/workflows/build-and-release.yml:28-29]]()
4.  **Build package**: Executes `uv build` to generate distribution artifacts. [[.github/workflows/build-and-release.yml:31-32]]()
5.  **Release to Github**: Uses the GitHub CLI (`gh`) to upload the generated `.whl` files to the specific release tag. The `GH_TOKEN` is automatically provided by GitHub Actions. [[.github/workflows/build-and-release.yml:34-38]]()
    ```bash
    gh release upload "$RELEASE_TAG" dist/*.whl
    ```
6.  **Publish package to PyPi**: Publishes the package to the Python Package Index using `uv publish`. This step requires a `UV_PUBLISH_TOKEN` secret, which holds the PyPI API token. [[.github/workflows/build-and-release.yml:40-43]]()
    ```yaml
    - name: Publish package to PyPi
      run: uv publish
      env:
        UV_PUBLISH_TOKEN: ${{ secrets.PYPI_API_TOKEN }}
    ```

Sources: [.github/workflows/build-and-release.yml:15-42]()

## Tooling and Permissions

### UV Package Manager
All workflows standardize on `uv` version `0.11.6`. UV provides:
- **Reproducible builds**: Via `uv lock --check`. [[.github/workflows/build-and-release.yml:28-29]]()
- **Environment Isolation**: Via `uv run` and `uv sync`. [[.github/workflows/tests.yml:33-37]]()

Sources: [.github/workflows/build-and-release.yml:28-29](), [.github/workflows/tests.yml:33-36]()

### Workflow Permissions
WhisperX follows the principle of least privilege for CI/CD. All workflows start with `permissions: {}` at the top level and grant specific permissions only where necessary:
- **Compatibility/Tests**: `contents: read`. [[.github/workflows/python-compatibility.yml:10-16]]()
- **Build**: `contents: write` (for release uploads). [[.github/workflows/build-and-release.yml:7-13]]()
- **Security**: `security-events: write`, `contents: read`, `actions: read`. [[.github/workflows/zizmor.yml:9-18]]()

Sources: [.github/workflows/python-compatibility.yml:10-16](), [.github/workflows/build-and-release.yml:7-13](), [.github/workflows/zizmor.yml:9-18]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisperx/__init__.py](whisperx/__init__.py)

</details>



## Purpose and Scope

This guide provides an overview for developers working on or extending the WhisperX codebase. It covers development environment setup, code organization principles, key architectural patterns, and guidance for modifying core components.

For detailed information about specific topics:
- Repository organization and module hierarchy: see [Project Structure](#7.1)
- Common issues and debugging techniques (e.g., cuDNN errors): see [Troubleshooting](#7.3)
- Performance tuning and optimization strategies: see [Performance Optimization](#7.4)
- Platform-specific setup and dependencies: see [Packaging and Release](#6.2)
- CI/CD workflows: see [CI/CD Pipeline](#6.3)

## Development Environment Setup

WhisperX uses the `uv` package manager for dependency management. The repository includes a `uv.lock` lockfile that ensures reproducible builds across development environments.

### Basic Setup

1. **Clone the repository** from `https://github.com/m-bain/whisperX`
2. **Install uv** if not already available.
3. **Install dependencies** using the lockfile.
4. **Configure logging** for development using `setup_logging(level="debug")`.

The package structure follows a flat module hierarchy under the `whisperx/` directory, with all core modules as direct children.

Sources: [.gitignore:97-101]()

## Code Organization Principles

WhisperX follows a hub-and-spoke architecture where `transcribe.py` serves as the central orchestrator, coordinating between independent processing modules. Each core component (ASR, alignment, diarization, VAD) operates as a self-contained subsystem with minimal cross-dependencies.

### Module Hierarchy

```mermaid
graph TD
    subgraph "Public API Layer"
        INIT["__init__.py<br/>Lazy Import Proxy"]
        MAIN["__main__.py<br/>CLI Entry Point"]
    end
    
    subgraph "Orchestration Layer"
        TRANS["transcribe.py<br/>Pipeline Coordinator"]
    end
    
    subgraph "Core Processing Modules"
        ASR["asr.py<br/>FasterWhisperPipeline"]
        ALIGN["alignment.py<br/>load_align_model, align"]
        DIAR["diarize.py<br/>DiarizationPipeline"]
    end
    
    subgraph "Supporting Modules"
        AUDIO["audio.py<br/>load_audio, log_mel_spectrogram"]
        UTILS["utils.py<br/>ResultWriter hierarchy"]
        SCHEMA["schema.py<br/>TypedDict definitions"]
        LOG_UTILS["log_utils.py<br/>setup_logging, get_logger"]
    end
    
    subgraph "VAD Subsystem"
        VAD_BASE["vad.py<br/>Vad abstract class"]
        VAD_PY["pyannote.py<br/>PyanVad implementation"]
        VAD_SI["silero.py<br/>SileroVad implementation"]
    end
    
    INIT --> ASR
    INIT --> ALIGN
    INIT --> AUDIO
    INIT --> DIAR
    INIT --> LOG_UTILS
    
    MAIN --> TRANS
    
    TRANS --> ASR
    TRANS --> ALIGN
    TRANS --> DIAR
    TRANS --> UTILS
    
    ASR --> AUDIO
    ASR --> VAD_BASE
    ASR --> SCHEMA
    
    ALIGN --> AUDIO
    ALIGN --> SCHEMA
    
    DIAR --> AUDIO
    DIAR --> SCHEMA
    
    VAD_BASE --> VAD_PY
    VAD_BASE --> VAD_SI
```

**Key Principles:**

- **Separation of Concerns**: Each module handles a single aspect of speech processing.
- **Minimal Dependencies**: Modules depend only on `schema.py` and `audio.py` for shared contracts.
- **Pluggable Implementations**: VAD subsystem demonstrates the plugin pattern with multiple concrete implementations.
- **Lazy Loading**: The `__init__.py` module defers imports until functions are called.

For a detailed breakdown of the module hierarchy and how files map to pipeline roles, see [Project Structure](#7.1).

Sources: [whisperx/__init__.py:1-57]()

## Key Development Patterns

### Lazy Import Pattern

WhisperX uses a lazy import pattern to avoid circular dependencies and optimize startup time. The public API surface in `__init__.py` provides proxy functions that defer module imports until they are actually used.

```mermaid
sequenceDiagram
    participant User
    participant Init as "whisperx/__init__.py"
    participant LazyImport as "_lazy_import()"
    participant Module as "whisperx/alignment.py"
    participant Function as "align()"
    
    User->>Init: "import whisperx"
    Note over Init: "No heavy modules loaded yet"
    
    User->>Init: "whisperx.align(*args, **kwargs)"
    Init->>LazyImport: "_lazy_import('alignment')"
    LazyImport->>Module: "importlib.import_module('whisperx.alignment')"
    Module-->>LazyImport: "module object"
    LazyImport-->>Init: "module object"
    Init->>Function: "alignment.align(*args, **kwargs)"
    Function-->>User: "return AlignedTranscriptionResult"
```

**Implementation Details:**

The `_lazy_import` function at [whisperx/__init__.py:4-6]() uses `importlib.import_module` to dynamically load modules. Each public API function follows the pattern:

1. Call `_lazy_import(name)` to load the target module [whisperx/__init__.py:5]().
2. Call the corresponding function on the loaded module.
3. Return the result directly.

This pattern is used for all public API functions including:
- `load_align_model` and `align` → `alignment` module [whisperx/__init__.py:9-16]()
- `load_model` → `asr` module [whisperx/__init__.py:19-21]()
- `load_audio` → `audio` module [whisperx/__init__.py:24-26]()
- `assign_word_speakers` → `diarize` module [whisperx/__init__.py:29-31]()
- `setup_logging` and `get_logger` → `log_utils` module [whisperx/__init__.py:34-57]()

Sources: [whisperx/__init__.py:1-57]()

### Schema-Based Contracts

WhisperX uses `TypedDict` definitions in `schema.py` to establish data contracts between modules. This ensures type safety while maintaining the flexibility of dictionary-based data structures.

**Core Schemas:**
- `SingleSegment`: Raw ASR output with start/end timestamps and text.
- `SingleAlignedSegment`: Segment with word-level alignment data.
- `TranscriptionResult`: Complete ASR output with segments and metadata.
- `AlignedTranscriptionResult`: Transcription with word-level timestamps.

When modifying data structures, update `schema.py` first to maintain the contract across all modules.

Sources: High-level architecture diagrams

## Modifying Core Components

### Adding a New VAD Implementation

The VAD subsystem follows an abstract base class pattern. To add a new VAD method:

1. Create a new file in `whisperx/vads/`.
2. Implement a class that inherits from `Vad` (defined in `vad.py`).
3. Implement the required methods: `__call__` and any initialization logic.
4. Register the implementation in `asr.py` where VAD instances are created.

### Extending Output Formats

Output formatting uses the `ResultWriter` hierarchy in `utils.py`. To add a new output format:

1. Create a new class inheriting from `ResultWriter`.
2. Implement the `write_result` method.
3. Optionally override `__call__` for custom preprocessing.
4. Register the writer in the format selection logic.

### Modifying the Processing Pipeline

The transcription pipeline in `transcribe.py` orchestrates the three main stages:

1. **VAD + ASR**: Voice activity detection followed by batched transcription.
2. **Alignment**: Word-level timestamp generation.
3. **Diarization**: Speaker identification and labeling.

When modifying the pipeline:
- Maintain the schema contracts between stages.
- Consider memory management for large audio files.
- Preserve backward compatibility with the public API.

Sources: High-level architecture diagrams

## Troubleshooting Development Environments

A common issue when developing on GPU is the failure to load cuDNN libraries. This often manifests as `Unable to load any of {libcudnn_cnn.so.9.1.0, ...}` [CUDNN_TROUBLESHOOTING.md:9]().

Developers should be aware of two primary solutions:
1. **LD_LIBRARY_PATH modification**: Explicitly adding the cuDNN path to the environment [CUDNN_TROUBLESHOOTING.md:23-24]().
2. **Version Conflict Resolution**: Handling cases where PyTorch's bundled cuDNN conflicts with system libraries [CUDNN_TROUBLESHOOTING.md:42-45]().

For detailed steps and common issues, see [Troubleshooting](#7.3).

Sources: [CUDNN_TROUBLESHOOTING.md:1-76]()

## Development Workflow

### Typical Development Tasks

```mermaid
graph TD
    START["Start Development"]
    
    START --> BRANCH["Create feature branch"]
    BRANCH --> EDIT["Edit source files"]
    
    EDIT --> TEST["Run tests locally"]
    TEST --> LINT["Check code style"]
    
    LINT --> COMMIT["Commit changes"]
    COMMIT --> PUSH["Push to GitHub"]
    
    PUSH --> CI["CI workflows run"]
    CI --> TEST_PY["Test Python 3.10-3.13"]
    
    TEST_PY --> PASS{"Tests pass?"}
    PASS -->|"No"| EDIT
    PASS -->|"Yes"| PR["Create pull request"]
    
    PR --> REVIEW["Code review"]
    REVIEW --> MERGE["Merge to main"]
    
    MERGE --> RELEASE{"Release?"}
    RELEASE -->|"Yes"| BUILD["Build & release workflow"]
    BUILD --> PYPI["Publish to PyPI"]
    BUILD --> GITHUB["Publish to GitHub Releases"]
    
    RELEASE -->|"No"| DONE["Done"]
    PYPI --> DONE
    GITHUB --> DONE
```

**Key Development Files:**

| File | Purpose | When to Modify |
|------|---------|----------------|
| `pyproject.toml` | Package metadata and dependencies | Adding dependencies, changing version |
| `uv.lock` | Dependency lockfile | After updating `pyproject.toml` |
| `.github/workflows/` | CI/CD pipeline definitions | Changing test matrix or release process |
| `whisperx/__init__.py` | Public API surface | Adding new public functions |
| `whisperx/schema.py` | Data contracts | Changing data structures |

Sources: [.gitignore:1-171]()

## Logging and Debugging

WhisperX provides centralized logging configuration through the `log_utils` module. The public API exposes two functions:

- **`setup_logging(level="warning", log_file=None)`**: Configure the global logging level and optional file output [whisperx/__init__.py:34-43]().
- **`get_logger(name)`**: Retrieve a logger instance for a specific module [whisperx/__init__.py:46-57]().

The lazy import pattern at [whisperx/__init__.py:34-57]() ensures logging configuration doesn't trigger heavy imports until needed.

Sources: [whisperx/__init__.py:34-57]()

## Testing Strategy

WhisperX uses GitHub Actions for continuous integration across Python versions 3.10 through 3.13. The CI pipeline validates:

1. **Package installation** across Python versions.
2. **Import correctness** (no syntax errors, dependency resolution).
3. **Platform compatibility** (primarily Linux/Ubuntu).

For details on the CI configuration and testing workflows, and how tests exercise functions like `align()` and `interpolate_nans`, see [Testing](#7.2).

Sources: [whisperx/__init__.py:1-57]()

## Next Steps

For detailed information on specific development topics:

- **Understanding the codebase structure**: see [Project Structure](#7.1) for file-by-file documentation.
- **Testing the codebase**: see [Testing](#7.2) for details on the `tests/` directory and CI workflows.
- **Resolving common errors**: see [Troubleshooting](#7.3) for debugging techniques and cuDNN fixes.
- **Optimizing performance**: see [Performance Optimization](#7.4) for tuning strategies.
- **Managing dependencies**: see [Dependencies and Environment](#6.1) for the dependency stack.
- **Deploying to production**: see [Packaging and Release](#6.2) for deployment configurations.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisperx/__init__.py](whisperx/__init__.py)
- [whisperx/log_utils.py](whisperx/log_utils.py)
- [whisperx/vads/__init__.py](whisperx/vads/__init__.py)
- [whisperx/vads/silero.py](whisperx/vads/silero.py)

</details>



This document describes the organization of the WhisperX codebase, explaining the module hierarchy, directory layout, and architectural patterns used to maintain separation of concerns. For information about the processing pipeline and how stages coordinate, see [Core Components](#3). For details about external dependencies and configuration, see [Configuration and Deployment](#6).

## Overview

The WhisperX codebase is organized as a Python package with a clear separation between entry points, core processing logic, and supporting utilities. The architecture uses a lazy import pattern to minimize startup time and memory footprint, loading heavy dependencies only when needed.

**Sources:** [whisperx/__init__.py:1-57]()

## Directory Layout

```mermaid
graph TB
    subgraph "whisperx/"
        Init["__init__.py<br/>Lazy import facade"]
        Main["__main__.py<br/>CLI entry point"]
        
        subgraph "Core Processing"
            Transcribe["transcribe.py<br/>Pipeline orchestrator"]
            ASR["asr.py<br/>Whisper + VAD integration"]
            Alignment["alignment.py<br/>Forced alignment engine"]
            Diarize["diarize.py<br/>Speaker identification"]
        end
        
        subgraph "Support Modules"
            Audio["audio.py<br/>Audio preprocessing"]
            Utils["utils.py<br/>Output writers"]
            Schema["schema.py<br/>Type definitions"]
            LogUtils["log_utils.py<br/>Logging configuration"]
        end
        
        subgraph "vads/"
            VadInit["__init__.py<br/>Namespace exposure"]
            VadBase["vad.py<br/>Base class"]
            Pyannote["pyannote.py<br/>Pyannote implementation"]
            Silero["silero.py<br/>Silero implementation"]
        end

        subgraph "assets/"
            ModelAsset["mel_filters.npz<br/>Bundled weights"]
        end
    end
    
    Init -.lazy loads.-> Transcribe
    Init -.lazy loads.-> ASR
    Init -.lazy loads.-> Alignment
    Init -.lazy loads.-> Diarize
    Init -.lazy loads.-> Audio
    Init -.lazy loads.-> LogUtils
    
    Main --> Transcribe
    
    Transcribe --> ASR
    Transcribe --> Alignment
    Transcribe --> Diarize
    Transcribe --> Audio
    Transcribe --> Utils
    
    ASR --> VadBase
    VadInit --> Pyannote
    VadInit --> Silero
    VadInit --> VadBase
    
    style Init fill:#f9f9f9
    style Main fill:#f9f9f9
```

**Directory Structure:**

| Path | Purpose |
|------|---------|
| `whisperx/__init__.py` | Public API with lazy imports [whisperx/__init__.py:1-57]() |
| `whisperx/__main__.py` | CLI entry point |
| `whisperx/transcribe.py` | Pipeline orchestration and CLI task handler |
| `whisperx/asr.py` | ASR model wrapper (`FasterWhisperPipeline`, `WhisperModel`) |
| `whisperx/alignment.py` | Alignment model loading and CTC alignment |
| `whisperx/diarize.py` | Diarization pipeline and speaker assignment |
| `whisperx/audio.py` | Audio loading and mel-spectrogram generation |
| `whisperx/utils.py` | Result writers (`WriteSRT`, `WriteVTT`, `WriteJSON`, etc.) |
| `whisperx/schema.py` | TypedDict schemas (`TranscriptionResult`, `SingleSegment`, etc.) |
| `whisperx/log_utils.py` | Logging configuration |
| `whisperx/vads/` | Voice Activity Detection subpackage [whisperx/vads/__init__.py:1-3]() |
| `whisperx/vads/vad.py` | `Vad` base class with `merge_chunks()` |
| `whisperx/vads/pyannote.py` | Pyannote VAD implementation |
| `whisperx/vads/silero.py` | Silero VAD implementation [whisperx/vads/silero.py:18-51]() |
| `whisperx/assets/` | Static assets including `mel_filters.npz` |

**Sources:** [whisperx/__init__.py:1-57](), [whisperx/vads/__init__.py:1-3](), [whisperx/vads/silero.py:18-51]()

## Entry Points and Execution Flow

WhisperX exposes two entry points that converge on the same core processing modules:

```mermaid
graph LR
    subgraph "Entry Points"
        CLI["__main__.py<br/>python -m whisperx"]
        API["__init__.py<br/>import whisperx"]
    end
    
    subgraph "Public API Functions"
        LoadModel["load_model()"]
        LoadAudio["load_audio()"]
        LoadAlign["load_align_model()"]
        Align["align()"]
        AssignSpeaker["assign_word_speakers()"]
        SetupLog["setup_logging()"]
        GetLogger["get_logger()"]
    end
    
    subgraph "Core Implementation"
        TranscribeTask["transcribe_task()"]
        ASRModule["asr.load_model()"]
        AudioModule["audio.load_audio()"]
        AlignModule["alignment.load_align_model()<br/>alignment.align()"]
        DiarizeModule["diarize.assign_word_speakers()"]
        LogUtilsSetup["log_utils.setup_logging()"]
        LogUtilsGet["log_utils.get_logger()"]
    end
    
    CLI --> TranscribeTask
    
    API --> LoadModel
    API --> LoadAudio
    API --> LoadAlign
    API --> Align
    API --> AssignSpeaker
    API --> SetupLog
    API --> GetLogger
    
    LoadModel -.lazy import.-> ASRModule
    LoadAudio -.lazy import.-> AudioModule
    LoadAlign -.lazy import.-> AlignModule
    Align -.lazy import.-> AlignModule
    AssignSpeaker -.lazy import.-> DiarizeModule
    SetupLog -.lazy import.-> LogUtilsSetup
    GetLogger -.lazy import.-> LogUtilsGet
    
    TranscribeTask --> ASRModule
    TranscribeTask --> AudioModule
    TranscribeTask --> AlignModule
    TranscribeTask --> DiarizeModule
```

### CLI Entry Point

The CLI is invoked via `python -m whisperx` or the `whisperx` console script. It parses command-line arguments and delegates to `transcribe_task()`.

**Key Files:**
- `whisperx/__main__.py` - Entry point that sets up argparse and calls `transcribe_task()`
- `whisperx/transcribe.py` - `transcribe_task()` function that orchestrates the pipeline

### Python API Entry Point

The Python API is exposed through `whisperx.__init__.py`, which uses lazy imports to defer loading heavy modules until their functions are called.

**Key Functions Exposed:**
- `load_model()` → `asr.load_model()` [whisperx/__init__.py:19-21]()
- `load_audio()` → `audio.load_audio()` [whisperx/__init__.py:24-26]()
- `load_align_model()` → `alignment.load_align_model()` [whisperx/__init__.py:9-11]()
- `align()` → `alignment.align()` [whisperx/__init__.py:14-16]()
- `assign_word_speakers()` → `diarize.assign_word_speakers()` [whisperx/__init__.py:29-31]()
- `setup_logging()` → `log_utils.setup_logging()` [whisperx/__init__.py:34-43]()
- `get_logger()` → `log_utils.get_logger()` [whisperx/__init__.py:46-57]()

**Sources:** [whisperx/__init__.py:1-57]()

## Lazy Import Pattern

WhisperX uses a lazy import pattern to avoid loading heavy dependencies (PyTorch, faster-whisper, pyannote-audio) at import time. This reduces startup latency and allows users to import only the functionality they need.

### Implementation Details

The `_lazy_import()` function uses `importlib.import_module()` to dynamically load modules only when their functions are called:

[whisperx/__init__.py:4-6]()
```python
def _lazy_import(name):
    module = importlib.import_module(f"whisperx.{name}")
    return module
```

This pattern is repeated for all public API functions. Each wrapper function loads its target module on-demand and forwards arguments through `*args, **kwargs`.

**Benefits:**
- Reduces initial import time significantly.
- Allows selective dependency loading (e.g., import only ASR without diarization).
- Enables graceful degradation if optional dependencies are missing.

**Sources:** [whisperx/__init__.py:4-57]()

## Core Processing Modules

The pipeline is implemented across several core modules with clearly defined responsibilities:

### transcribe.py - Pipeline Orchestrator

The `transcribe_task()` function in `transcribe.py` is the central orchestrator that:

1. **Parses CLI arguments**.
2. **Loads and unloads models sequentially** to manage GPU memory.
3. **Coordinates data flow** between stages.

### asr.py - Automatic Speech Recognition

Contains the transcription interface and model wrappers. The `load_model()` function is the factory that instantiates these with VAD integration.

### alignment.py - Forced Alignment

Implements phoneme-based forced alignment using Wav2Vec2/HuggingFace models.

### diarize.py - Speaker Diarization

Implements speaker identification and assignment logic.

## Support Modules

### audio.py - Audio Processing

Handles audio loading, format conversion, and preprocessing for model consumption.

### utils.py - Output Formatting

Implements the `ResultWriter` hierarchy for various output formats like SRT, VTT, and JSON.

### schema.py - Type Definitions

Defines TypedDict schemas that represent data structures at each pipeline stage, ensuring type safety across the package.

### log_utils.py - Logging Configuration

The `log_utils.py` module provides a centralized way to configure logging for the WhisperX application.

The `setup_logging()` function [whisperx/log_utils.py:9-49]() configures the root "whisperx" logger. It sets the logging level, adds a `StreamHandler` to `sys.stdout`, and optionally adds a `FileHandler` if a `log_file` is provided. This ensures consistent log formatting and output across the application.

The `get_logger()` function [whisperx/log_utils.py:52-67]() retrieves a logger instance for a given module. If the "whisperx" logger has not yet been configured (i.e., it has no handlers), `get_logger()` will call `setup_logging()` to initialize it. This ensures that any module requesting a logger will receive a properly configured one.

**Logging Setup Flow:**

```mermaid
graph TD
    A[Application Start] --> B{Is "whisperx" logger configured?};
    B -- No --> C[log_utils.setup_logging() called];
    B -- Yes --> D[Return existing logger];
    C --> E[Configure root "whisperx" logger];
    E --> F[Add StreamHandler to stdout];
    E -- Optional log_file --> G[Add FileHandler];
    F --> D;
    G --> D;
    D --> H[Module receives configured logger];
```

**Sources:** [whisperx/__init__.py:34-57](), [whisperx/log_utils.py:1-67]()

## VAD Subpackage

The `whisperx.vads` subpackage organizes different Voice Activity Detection implementations.

**Key Files:**
- `whisperx/vads/__init__.py`: Exposes `Pyannote`, `Silero`, and the `Vad` base class [whisperx/vads/__init__.py:1-3]().
- `whisperx/vads/vad.py`: Contains the `Vad` base class and the `merge_chunks` algorithm.
- `whisperx/vads/silero.py`: Implements the `Silero` VAD model. The `Silero` class [whisperx/vads/silero.py:18-51]() initializes the Silero VAD pipeline from `torch.hub` and provides a `__call__` method to process audio and return speech timestamps. It specifically enforces a 16000Hz sample rate for input audio [whisperx/vads/silero.py:38-40]().
- `whisperx/vads/pyannote.py`: Implements the `Pyannote` VAD model.

**Sources:** [whisperx/vads/__init__.py:1-3](), [whisperx/vads/silero.py:18-51]()

## Assets

The `assets/` directory contains static files required by the WhisperX models. Currently, this includes `mel_filters.npz`, which is used for audio processing.

**Sources:** No direct code citation for `assets/` content, but its presence is implied by audio processing needs.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [tests/test_word_timestamp_interpolation.py](tests/test_word_timestamp_interpolation.py)
- [whisperx/utils.py](whisperx/utils.py)

</details>



This page documents the testing infrastructure and practices within the WhisperX codebase. It focuses on the `tests/` directory, the `pytest` development dependency, how tests validate the `align()` function and `interpolate_nans` utility, and the continuous integration (CI) workflow that executes these tests. The primary goal of these tests is to ensure the robustness of word-level timestamp generation, especially for challenging cases involving unalignable characters.

Sources:
- [tests/test_word_timestamp_interpolation.py:1-231]()
- [.github/workflows/tests.yml:1-36]()
- [whisperx/utils.py:1-476]()

## Test Directory Structure and Dependencies

The core tests for WhisperX are located in the `tests/` directory. Currently, the most significant test file is `test_word_timestamp_interpolation.py` [tests/test_word_timestamp_interpolation.py:1-2]().

The testing framework used is `pytest`. This is specified as a development dependency and is executed via `uv run pytest` [tests/test_word_timestamp_interpolation.py:1-2]() in the CI pipeline.

Sources:
- [tests/test_word_timestamp_interpolation.py:1-2]()
- [.github/workflows/tests.yml:36-36]()

## Testing `align()` and `interpolate_nans`

The `test_word_timestamp_interpolation.py` file is dedicated to verifying the behavior of the `whisperx.alignment.align()` function and the `whisperx.utils.interpolate_nans()` utility [tests/test_word_timestamp_interpolation.py:8-9](). These functions are critical for generating accurate word-level timestamps, particularly when the alignment model encounters characters or words not present in its dictionary.

The `TestAlignWithWildcards` class [tests/test_word_timestamp_interpolation.py:54-54]() contains a suite of tests designed to cover various scenarios:

1.  **Known Characters**: Ensures that words composed entirely of characters known to the alignment model receive correct start, end, and score timestamps [tests/test_word_timestamp_interpolation.py:88-94]().
2.  **Unknown Words (Wildcards)**: Verifies that words made of characters *not* in the model's dictionary (e.g., digits) still receive timestamps through a wildcard mechanism [tests/test_word_timestamp_interpolation.py:97-104]().
3.  **Mixed Words**: Tests words containing both known and unknown characters, confirming they also get proper timestamps [tests/test_word_timestamp_interpolation.py:106-112]().
4.  **Neighboring Words**: Checks that the presence of unknown words does not negatively impact the timestamping of adjacent, known words [tests/test_word_timestamp_interpolation.py:114-123]().
5.  **All Unknown Segments**: Confirms that entire segments consisting solely of unknown characters are still processed and assigned timestamps [tests/test_word_timestamp_interpolation.py:125-131]().
6.  **Timestamp Ordering**: Asserts that the generated word timestamps are monotonically non-decreasing, ensuring logical time progression [tests/test_word_timestamp_interpolation.py:133-140]().
7.  **Regression Tests**: Includes specific tests for reported issues, such as the handling of "digits+comma" combinations (e.g., "4,9") which previously failed to receive timestamps [tests/test_word_timestamp_interpolation.py:142-154]().

### Implementation Details

The tests use mock objects to simulate the behavior of the `torchaudio`-style alignment model.
- `_make_mock_model()` [tests/test_word_timestamp_interpolation.py:12-22]() creates a `MagicMock` that returns a predefined emission matrix.
- `_make_emission()` [tests/test_word_timestamp_interpolation.py:25-51]() constructs a synthetic emission matrix. This matrix is designed to have high logits for specific characters at certain frames, simulating a model's output. It distributes characters evenly across frames and assigns high logits to known characters at their expected time spans.
- The `DICTIONARY` [tests/test_word_timestamp_interpolation.py:56-64]() and `METADATA` [tests/test_word_timestamp_interpolation.py:65-65]() constants define a simplified vocabulary and model metadata for testing purposes.
- The `_run_align()` method [tests/test_word_timestamp_interpolation.py:67-85]() orchestrates the test by setting up the mock model, generating synthetic audio, and calling the `align()` function with various text inputs and parameters like `interpolate_method`.

The `interpolate_nans` function [whisperx/utils.py:460-476]() is implicitly tested through the `align()` function, as `align()` relies on it to fill in missing timestamp values (NaNs) for unalignable words. The `interpolate_method` parameter in `_run_align()` allows testing different interpolation strategies.

```mermaid
graph TD
    A[TestAlignWithWildcards] --> B{_run_align(text, duration, num_frames, interpolate_method)}
    B --> C[_make_emission(num_frames, DICTIONARY, text_chars, blank_id)]
    C -- "Synthetic Emission Matrix" --> D[_make_mock_model(emission, DICTIONARY)]
    D -- "Mock Model" --> E[whisperx.alignment.align()]
    E -- "Calls" --> F[whisperx.utils.interpolate_nans()]
    E -- "Aligned Result" --> G{Assertions on word_segments}
    G -- "Checks" --> H[Start/End/Score Presence]
    G -- "Checks" --> I[Timestamp Ordering]
    G -- "Checks" --> J[Specific Word Timestamps (e.g., "43", "4,9")]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: `align()` and `interpolate_nans()` Testing Flow**

Sources:
- [tests/test_word_timestamp_interpolation.py:8-9]()
- [tests/test_word_timestamp_interpolation.py:12-22]()
- [tests/test_word_timestamp_interpolation.py:25-51]()
- [tests/test_word_timestamp_interpolation.py:54-54]()
- [tests/test_word_timestamp_interpolation.py:56-64]()
- [tests/test_word_timestamp_interpolation.py:65-65]()
- [tests/test_word_timestamp_interpolation.py:67-85]()
- [tests/test_word_timestamp_interpolation.py:88-94]()
- [tests/test_word_timestamp_interpolation.py:97-104]()
- [tests/test_word_timestamp_interpolation.py:106-112]()
- [tests/test_word_timestamp_interpolation.py:114-123]()
- [tests/test_word_timestamp_interpolation.py:125-131]()
- [tests/test_word_timestamp_interpolation.py:133-140]()
- [tests/test_word_timestamp_interpolation.py:142-154]()
- [whisperx/utils.py:460-476]()

## Tests CI Workflow

The `tests.yml` GitHub Actions workflow [.github/workflows/tests.yml:1-36]() is responsible for automatically running the test suite on every `push` to the `main` branch, `pull_request` targeting `main`, and on `workflow_dispatch` (manual trigger) [.github/workflows/tests.yml:3-8]().

The workflow executes the following steps:
1.  **Checkout Code**: Retrieves the repository content [.github/workflows/tests.yml:22-24]().
2.  **Install `uv`**: Installs the `uv` package manager, specifying a particular version and Python version matrix [.github/workflows/tests.yml:26-31]().
3.  **Install Project Dependencies**: Uses `uv sync --all-extras` to install all project dependencies, including development dependencies like `pytest` [.github/workflows/tests.yml:33-33]().
4.  **Run Tests**: Executes `uv run pytest tests/ -v` to run the tests in the `tests/` directory with verbose output [.github/workflows/tests.yml:36-36]().

The tests are run against a matrix of Python versions: "3.10", "3.11", "3.12", and "3.13" [.github/workflows/tests.yml:18-19](), ensuring compatibility across different Python environments.

```mermaid
graph TD
    A[Push to main / Pull Request / Workflow Dispatch] --> B(GitHub Actions Trigger)
    B --> C{Job: test}
    C --> D[runs-on: ubuntu-latest]
    C --> E{Strategy: Matrix Python Versions}
    E --> F[Python 3.10]
    E --> G[Python 3.11]
    E --> H[Python 3.12]
    E --> I[Python 3.13]

    F --> J[Step: Checkout Code]
    G --> J
    H --> J
    I --> J

    J --> K[Step: Install uv]
    K --> L[Step: Install Project (uv sync --all-extras)]
    L --> M[Step: Run Tests (uv run pytest tests/ -v)]
    M -- "Test Results" --> N[Workflow Status]

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: Tests CI Workflow**

Sources:
- [.github/workflows/tests.yml:1-36]()
- [.github/workflows/tests.yml:3-8]()
- [.github/workflows/tests.yml:18-19]()
- [.github/workflows/tests.yml:22-24]()
- [.github/workflows/tests.yml:26-31]()
- [.github/workflows/tests.yml:33-33]()
- [.github/workflows/tests.yml:36-36]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CUDNN_TROUBLESHOOTING.md](CUDNN_TROUBLESHOOTING.md)

</details>



This document provides solutions for common issues encountered when installing, configuring, and running WhisperX. It focuses on library loading errors, environment conflicts, and runtime failures.

## Common Error Categories

WhisperX failures typically fall into categories ranging from environment setup to hardware-specific library paths.

```mermaid
graph TB
    Error["Error Encountered"]
    
    Error --> InstallError["Installation/<br/>Environment?"]
    Error --> CUDAError["CUDA/<br/>cuDNN?"]
    Error --> MemoryError["Memory<br/>Management?"]
    Error --> AuthError["Model<br/>Authentication?"]
    Error --> RuntimeError["Runtime<br/>Processing?"]
    
    InstallError --> InstallCat["Category 1:<br/>Installation Issues<br/>- Python version<br/>- Dependency conflicts<br/>- Platform mismatch"]
    
    CUDAError --> CUDACat["Category 2:<br/>CUDA/cuDNN Issues<br/>- libcudnn_cnn.so not found<br/>- Version mismatch<br/>- LD_LIBRARY_PATH config"]
    
    MemoryError --> MemoryCat["Category 3:<br/>Memory Issues<br/>- GPU OOM<br/>- Batch size tuning"]
    
    AuthError --> AuthCat["Category 4:<br/>Authentication Issues<br/>- HF token missing<br/>- Gated model access"]
    
    RuntimeError --> RuntimeCat["Category 5:<br/>Processing Errors<br/>- VAD failure<br/>- Alignment errors"]
```

Sources: [CUDNN_TROUBLESHOOTING.md:1-76]()

## CUDA and cuDNN Issues

### Unable to Load cuDNN Libraries
**Symptom**: Error message: `Unable to load any of {libcudnn_cnn.so.9.1.0, libcudnn_cnn.so.9.1, libcudnn_cnn.so.9, libcudnn_cnn.so}`.

**Diagnosis**: The libraries exist within the Python package directory but are not in the dynamic linker's search path [CUDNN_TROUBLESHOOTING.md:7-11]().

**Solution 1: Update LD_LIBRARY_PATH (Recommended)**
Add the following to the start of your script to programmatically update the environment [CUDNN_TROUBLESHOOTING.md:15-25]():

```python
import os

# Get current LD_LIBRARY_PATH
original = os.environ.get("LD_LIBRARY_PATH", "")

# Path to nvidia-cudnn-cuXX package libs (adjust Python version as needed)
cudnn_path = "/usr/local/lib/python3.12/dist-packages/nvidia/cudnn/lib/"
os.environ['LD_LIBRARY_PATH'] = original + ":" + cudnn_path
```

**Solution 2: Symlinking**
If environment variables fail, symlink the libraries to a standard system path like `/usr/lib/x86_64-linux-gnu/` [CUDNN_TROUBLESHOOTING.md:29-39]():
```bash
ln -s /usr/local/lib/python3.12/dist-packages/nvidia/cudnn/lib/libcudnn* /usr/lib/x86_64-linux-gnu/
```

### cuDNN Version Incompatibility
**Symptom**: `RuntimeError: cuDNN version incompatibility: PyTorch was compiled against (9, 10, 2) but found runtime version (9, 2, 1)` [CUDNN_TROUBLESHOOTING.md:42-46]().

**Diagnosis**: A conflicting system-wide cuDNN installation is taking precedence over the one bundled with PyTorch or installed via dependencies [CUDNN_TROUBLESHOOTING.md:48]().

**Solution**:
1. **Clear Path**: Temporarily remove `LD_LIBRARY_PATH` to let PyTorch fall back to its bundled version [CUDNN_TROUBLESHOOTING.md:60-66]().
   ```python
   import os
   os.environ.pop('LD_LIBRARY_PATH', None)
   ```
2. **Explicit Path**: Set `LD_LIBRARY_PATH` to point *only* to the library matching the compiled version [CUDNN_TROUBLESHOOTING.md:68-74]().

Sources: [CUDNN_TROUBLESHOOTING.md:1-76]()

## Installation and Environment Issues

### Dependency Resolution
WhisperX relies on a specific stack of libraries, notably `torch~=2.8.0` and `faster-whisper>=1.2.0`.

**Platform-Specific Overrides**:
The `pyproject.toml` defines specific source indices for `torch` and `torchaudio` to ensure CUDA support on Linux/Windows vs CPU-only on Darwin (macOS).

| Package | Platform | Index |
|---------|----------|-------|
| `torch` | Linux/Win (x86_64) | `pytorch` (cu128) |
| `torch` | Darwin (macOS) | `pytorch-cpu` |
| `triton`| Linux (x86_64) | `pytorch` |

**torchcodec Note**: `torchcodec` is excluded on Linux aarch64 due to missing wheels.

Sources: []()

### HuggingFace Authentication
**Symptom**: Diarization fails with `401 Unauthorized`.

**Diagnosis**: The diarization pipeline uses `pyannote-audio`, which requires a HuggingFace token for gated models.

**Solution**:
1. Accept terms for `pyannote/segmentation-3.0` and `pyannote/speaker-diarization-3.1` on HuggingFace.
2. Provide the token to the CLI via `--hf_token` or via the `DiarizationPipeline` in the Python API.

Sources: []()

## Runtime Debugging Techniques

### Code-to-System Mapping
Use the following diagram to trace how runtime errors map to specific code entities during the transcription process.

```mermaid
graph LR
    subgraph "Entry Point"
        CLI["__main__.py:cli()"]
    end

    subgraph "ASR Engine"
        FW["faster_whisper"]
        CT2["ctranslate2"]
    end

    subgraph "Audio Processing"
        FFMPEG["audio.py:load_audio()"]
        MEL["audio.py:log_mel_spectrogram()"]
    end

    CLI --> FFMPEG
    FFMPEG -- "Raw Audio" --> MEL
    MEL -- "Spectrogram" --> FW
    FW -- "Tokens" --> CT2
    
    click FFMPEG "https://github.com/m-bain/whisperx/blob/main/whisperx/audio.py"
    click CLI "https://github.com/m-bain/whisperx/blob/main/whisperx/__main__.py"
```

Sources: []()

### Logging and Debugging
If WhisperX hangs or crashes without a clear message:
1. **Verify GPU state**: Run `nvidia-smi` to check VRAM usage.
2. **Check Environment**: Print `sys.path` and `os.environ` within the Python environment to ensure no conflicting library paths exist.
3. **Verify Dependencies**: Ensure `numpy>=2.1.0` and `transformers>=4.48.0` are correctly installed.

Sources: [CUDNN_TROUBLESHOOTING.md:55]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisperx/asr.py](whisperx/asr.py)
- [whisperx/transcribe.py](whisperx/transcribe.py)

</details>



## Purpose and Scope

This page provides guidance for optimizing WhisperX performance across various deployment scenarios. It covers the five primary optimization dimensions: compute resources (device/batch size), numerical precision (compute type), model selection, pipeline stage configuration, and memory management strategies. These optimizations allow users to balance speed, accuracy, and resource consumption based on their specific requirements.

For general configuration and deployment options, see [Configuration and Deployment](#6). For platform-specific setup including GPU configuration, see [Packaging and Release](#6.2). For troubleshooting performance issues, see [Testing](#7.2).

---

## Optimization Dimensions Overview

WhisperX provides five independent optimization dimensions that users can configure to achieve their desired performance profile:

Title: Optimization Dimensions Mapping
```mermaid
graph TB
    USER["User Requirements"]
    
    subgraph "Optimization Dimensions"
        DIM1["Device & Parallelization"]
        DIM2["Batch Size"]
        DIM3["Compute Type"]
        DIM4["Model Size"]
        DIM5["Pipeline Stages"]
    end
    
    subgraph "Code Configuration Points"
        DEVICE["--device, --device_index<br/>transcribe.py:35-36"]
        BATCH["--batch_size<br/>transcribe.py:30"]
        COMPUTE["--compute_type<br/>transcribe.py:37"]
        MODEL["--model<br/>transcribe.py:29"]
        STAGES["--no_align, --diarize<br/>transcribe.py:45,60"]
    end
    
    subgraph "Performance Outcomes"
        SPEED["Transcription Speed"]
        MEMORY["GPU Memory Usage"]
        ACCURACY["Word-Level Accuracy"]
        QUALITY["Transcription Quality"]
    end
    
    USER --> DIM1
    USER --> DIM2
    USER --> DIM3
    USER --> DIM4
    USER --> DIM5
    
    DIM1 --> DEVICE
    DIM2 --> BATCH
    DIM3 --> COMPUTE
    DIM4 --> MODEL
    DIM5 --> STAGES
    
    DEVICE --> SPEED
    DEVICE --> MEMORY
    BATCH --> SPEED
    BATCH --> MEMORY
    COMPUTE --> SPEED
    COMPUTE --> ACCURACY
    COMPUTE --> MEMORY
    MODEL --> QUALITY
    MODEL --> SPEED
    MODEL --> MEMORY
    STAGES --> SPEED
    STAGES --> ACCURACY
```

**Sources:** [whisperx/transcribe.py:29-60]()

---

## Batch Size Optimization

Batch size is the most critical parameter for transcription speed. The `batch_size` parameter controls how many audio segments are processed simultaneously during ASR inference.

### Batch Size Configuration

| Batch Size | Speed Impact | Memory Usage | Use Case |
|------------|--------------|--------------|----------|
| 1-4 | Slow | Low (<4GB) | CPU inference, limited GPU memory |
| 8-16 | Medium | Medium (4-8GB) | Standard GPU workloads |
| 16-32 | Fast | High (>8GB) | High-end GPUs, production environments |
| 32+ | Fastest | Very High (>12GB) | Batch processing, multi-GPU setups |

The batch size is passed through the processing pipeline as follows:

Title: Batch Data Flow in FasterWhisperPipeline
```mermaid
flowchart LR
    CLI["CLI Argument<br/>--batch_size"]
    ARGS["args dict<br/>transcribe.py:30"]
    LOOP["Processing Loop<br/>transcribe.py:147-158"]
    TRANSCRIBE["model.transcribe()<br/>transcribe.py:151-157"]
    PIPELINE["FasterWhisperPipeline<br/>asr.py:106"]
    ITERATOR["get_iterator()<br/>asr.py:176-193"]
    DATALOADER["torch DataLoader<br/>asr.py:192"]
    
    CLI --> ARGS
    ARGS --> LOOP
    LOOP --> TRANSCRIBE
    TRANSCRIBE --> PIPELINE
    PIPELINE --> ITERATOR
    ITERATOR --> DATALOADER
```

**Sources:** [whisperx/transcribe.py:30,147-158](), [whisperx/asr.py:106,176-193]()

### Implementation Details

The batch size controls the `DataLoader` batch size in `FasterWhisperPipeline.get_iterator()`:

- **Preprocessing Batching:** Audio segments are batched in the `DataLoader` at [whisperx/asr.py:192]().
- **Feature Stacking:** Features are stacked using a custom collate function `stack(items)` at [whisperx/asr.py:190-191]().
- **Batched Generation:** The `WhisperModel.generate_segment_batched()` method processes all features in a single forward pass at [whisperx/asr.py:37-93]().

### Optimization Strategy

1. **Start with default:** Use `batch_size=16`.
2. **Monitor GPU memory:** Watch for OOM errors or high memory warnings.
3. **Scale appropriately:**
   - If OOM occurs: Reduce batch size by half.
   - If GPU utilization <80%: Increase batch size.
4. **Consider VAD chunking:** Batch size interacts with `chunk_size` (VAD segment length) passed to `model.transcribe` at [whisperx/transcribe.py:154]().

**Sources:** [whisperx/asr.py:37-93,176-193](), [whisperx/transcribe.py:151-157]()

---

## Compute Type and Precision

The `compute_type` parameter controls numerical precision during inference, offering a speed-vs-accuracy tradeoff.

### Available Compute Types

Title: Compute Type Precision Tradeoffs
```mermaid
graph LR
    subgraph "Compute Types"
        FP32["float32<br/>32-bit precision"]
        FP16["float16<br/>16-bit precision"]
        INT8["int8<br/>8-bit quantization"]
    end
    
    subgraph "Characteristics"
        FP32_CHAR["Speed: Slowest<br/>Memory: 8GB+<br/>Accuracy: Best"]
        FP16_CHAR["Speed: 2x faster<br/>Memory: 4-8GB<br/>Accuracy: Good"]
        INT8_CHAR["Speed: 3-4x faster<br/>Memory: <4GB<br/>Accuracy: Reduced"]
    end
    
    subgraph "Recommended Usage"
        FP32_USE["Research<br/>High-accuracy needs"]
        FP16_USE["Production default<br/>GPU inference"]
        INT8_USE["CPU inference<br/>Low-memory devices"]
    end
    
    FP32 --> FP32_CHAR
    FP16 --> FP16_CHAR
    INT8 --> INT8_CHAR
    
    FP32_CHAR --> FP32_USE
    FP16_CHAR --> FP16_USE
    INT8_CHAR --> INT8_USE
```

**Sources:** [whisperx/transcribe.py:37](), [whisperx/asr.py:132]()

### Code Integration

The compute type is configured when loading the model:

- **CLI:** Specified via `--compute_type` flag at [whisperx/transcribe.py:37]().
- **Model Loading:** Passed to `load_model` which initializes the underlying `WhisperModel` at [whisperx/transcribe.py:127-145]().
- **CTranslate2 Backend:** The underlying `faster-whisper` library uses CTranslate2, which handles the precision conversion.

**Platform-Specific Recommendations:**

| Platform | Recommended Compute Type | Rationale |
|----------|-------------------------|-----------|
| CUDA GPU | `float16` | Best speed/accuracy balance, standard GPU support. |
| CPU (any) | `int8` | Significantly faster than float32 on CPU. |
| Apple Silicon | `int8` | Better performance on unified memory. |
| Low-memory GPU (<4GB) | `int8` | Reduces VRAM requirements. |

**Sources:** [whisperx/transcribe.py:37,132]()

---

## Model Selection Strategies

Model size directly impacts both transcription quality and computational requirements. WhisperX supports all standard Whisper model variants.

### Model Selection Flow

Title: Decision Logic for Model Selection
```mermaid
flowchart TD
    START["Select Model"]
    
    LANG{"Language?"}
    ENGLISH["English-only<br/>audio"]
    MULTI["Multilingual or<br/>non-English"]
    
    RESOURCE{"GPU Memory?"}
    LOW["<4GB"]
    MED["4-8GB"]
    HIGH[">8GB"]
    
    SPEED{"Speed priority?"}
    FAST["Fast transcription"]
    ACCURATE["Highest accuracy"]
    
    TINY["tiny or base<br/>--model base"]
    SMALL["small<br/>--model small"]
    MEDIUM["medium<br/>--model medium"]
    LARGE["large-v2/v3<br/>--model large-v2"]
    
    START --> LANG
    LANG --> ENGLISH
    LANG --> MULTI
    
    ENGLISH --> RESOURCE
    MULTI --> RESOURCE
    
    RESOURCE --> LOW
    RESOURCE --> MED
    HIGH --> HIGH
    
    LOW --> TINY
    MED --> SPEED
    HIGH --> SPEED
    
    SPEED --> FAST
    SPEED --> ACCURATE
    
    FAST --> SMALL
    ACCURATE --> LARGE
    
    MED --> ACCURATE
    MED -.low priority.-> MEDIUM
    HIGH -.balanced.-> MEDIUM
```

**Sources:** [whisperx/transcribe.py:29,78-83]()

### Implementation

Model selection occurs at two points:

1. **Model Loading:** The `model_name` parameter in `load_model()` at [whisperx/transcribe.py:127-128]().
2. **English-only variants:** Models ending in `.en` (e.g., `medium.en`) are optimized for English and automatically enforce `language="en"` at [whisperx/transcribe.py:78-83]().

**Optimization Tips:**

- **Alignment model independence:** The alignment model can be specified independently via `align_model` at [whisperx/transcribe.py:43]().
- **Automatic Language Handling:** If the detected language differs from the alignment model's language, a new alignment model is loaded at [whisperx/transcribe.py:181-188]().

**Sources:** [whisperx/transcribe.py:29,43,78-83,181-188]()

---

## Pipeline Stage Selection

WhisperX's modular architecture allows selective enabling/disabling of computationally expensive stages.

### Stage Configuration Matrix

Title: Pipeline Stage Impact
```mermaid
graph TB
    subgraph "Pipeline Stages"
        VAD["VAD Segmentation<br/>Always Enabled"]
        ASR["ASR Transcription<br/>Always Enabled"]
        ALIGN["Forced Alignment<br/>Optional --no_align"]
        DIAR["Speaker Diarization<br/>Optional --diarize"]
    end
    
    subgraph "Performance Impact"
        VAD_PERF["~5% overhead<br/>Reduces hallucination"]
        ASR_PERF["Baseline speed<br/>70x realtime large-v2"]
        ALIGN_PERF["~15-20% overhead<br/>Word timestamps"]
        DIAR_PERF["~30-40% overhead<br/>Speaker labels"]
    end
    
    subgraph "Code Control Points"
        NO_ALIGN["no_align flag<br/>transcribe.py:45"]
        DIARIZE["diarize flag<br/>transcribe.py:60"]
        ALIGN_SKIP["if not no_align<br/>transcribe.py:166"]
        DIAR_CHECK["if diarize<br/>transcribe.py:208"]
    end
    
    VAD --> VAD_PERF
    ASR --> ASR_PERF
    ALIGN --> ALIGN_PERF
    DIAR --> DIAR_PERF
    
    ALIGN_PERF --> NO_ALIGN
    DIAR_PERF --> DIARIZE
    
    NO_ALIGN --> ALIGN_SKIP
    DIARIZE --> DIAR_CHECK
```

**Sources:** [whisperx/transcribe.py:45,60,166,208]()

### Stage-Specific Optimization

#### 1. VAD Configuration
VAD is always enabled but configurable via `vad_method` parameter at [whisperx/transcribe.py:54]().
- `pyannote` (default): Higher accuracy, requires more resources.
- `silero`: Faster, lower memory footprint.

#### 2. Alignment Stage
The alignment stage can be disabled with `--no_align`:
- **Skip condition:** Checked at [whisperx/transcribe.py:166]().
- **Automatic Skip:** Translation tasks (`task == "translate"`) automatically disable alignment at [whisperx/transcribe.py:47-49]().

#### 3. Diarization Stage
- **Enable with:** `--diarize` flag at [whisperx/transcribe.py:60]().
- **Integration:** Speaker assignment occurs via `assign_word_speakers` at [whisperx/transcribe.py:228]().

**Sources:** [whisperx/transcribe.py:47-49,54,60,166,228]()

---

## Memory Management

WhisperX implements explicit memory management to handle the sequential loading of large models.

### Three-Phase Resource Management

The transcription pipeline uses a three-phase approach with explicit cleanup between stages:

Title: Three-Phase Execution and Memory Management
```mermaid
stateDiagram-v2
    [*] --> Phase1_ASR
    
    state "Phase 1: VAD & ASR" as Phase1_ASR {
        [*] --> LoadASR
        LoadASR --> Transcribe
        Transcribe --> [*]
    }
    
    Phase1_ASR --> Cleanup1
    
    state "Memory Cleanup 1" as Cleanup1 {
        [*] --> DelModel
        DelModel --> GC
        GC --> CudaClear
        CudaClear --> [*]
    }
    
    Cleanup1 --> Phase2_Align
    
    state "Phase 2: Alignment" as Phase2_Align {
        [*] --> LoadAlign
        LoadAlign --> AlignSegments
        AlignSegments --> [*]
    }
    
    Phase2_Align --> Cleanup2
    
    state "Memory Cleanup 2" as Cleanup2 {
        [*] --> DelAlign
        DelAlign --> GC
        GC --> CudaClear
        CudaClear --> [*]
    }
    
    Cleanup2 --> Phase3_Diar
    
    state "Phase 3: Diarization" as Phase3_Diar {
        [*] --> LoadDiarize
        LoadDiarize --> DiarizeAudio
        DiarizeAudio --> AssignSpeakers
        AssignSpeakers --> [*]
    }
    
    Phase3_Diar --> [*]
```

**Sources:** [whisperx/transcribe.py:161-163,203-205]()

### Memory Cleanup Implementation

The cleanup pattern is implemented at two critical points:

1. **After ASR (Lines 161-163):**
   - `del model`
   - `gc.collect()`
   - `torch.cuda.empty_cache()`
   [whisperx/transcribe.py:161-163]()

2. **After Alignment (Lines 203-205):**
   - `del align_model`
   - `gc.collect()`
   - `torch.cuda.empty_cache()`
   [whisperx/transcribe.py:203-205]()

---

## Device and Parallelization

WhisperX supports CPU and GPU execution with configurable parallelization strategies.

### Threading Configuration

For CPU inference, thread count can significantly impact performance:
- **Configuration:** Set via `--threads` at [whisperx/transcribe.py:95]().
- **PyTorch threads:** Applied via `torch.set_num_threads(threads)` at [whisperx/transcribe.py:96]().
- **faster-whisper threads:** The variable `faster_whisper_threads` is passed to `load_model` at [whisperx/transcribe.py:97,143]().

### Multi-GPU Considerations

The `device_index` parameter supports specific GPU selection:
- **Parameter:** `device_index` at [whisperx/transcribe.py:36]().
- **Encoder Logic:** When running on multiple GPUs, the encoder output is moved to the CPU to facilitate job handling across devices [whisperx/asr.py:98]().

**Sources:** [whisperx/transcribe.py:36,95-97,143](), [whisperx/asr.py:98]()

---

## VAD Method Selection

The VAD method choice affects both segmentation quality and processing speed.

### VAD Configuration Parameters

The VAD system uses tunable parameters passed via `vad_options` at [whisperx/transcribe.py:136-140]():
- `chunk_size`: Maximum segment length in seconds.
- `vad_onset`: Threshold for detecting speech start.
- `vad_offset`: Threshold for detecting speech end.

Title: VAD Configuration Mapping
```mermaid
graph LR
    subgraph "VAD Parameters"
        ONSET["vad_onset<br/>transcribe.py:55"]
        OFFSET["vad_offset<br/>transcribe.py:56"]
        CHUNK["chunk_size<br/>transcribe.py:58"]
    end
    
    subgraph "Code Implementation"
        VAD_OPTS["vad_options dict<br/>transcribe.py:136-140"]
        ASR_LOAD["load_model()<br/>transcribe.py:127-145"]
    end
    
    ONSET --> VAD_OPTS
    OFFSET --> VAD_OPTS
    CHUNK --> VAD_OPTS
    
    VAD_OPTS --> ASR_LOAD
```

**Sources:** [whisperx/transcribe.py:55-58,136-140](), [whisperx/transcribe.py:127-145]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EXAMPLES.md](EXAMPLES.md)
- [README.md](README.md)

</details>



This page provides practical examples demonstrating WhisperX usage for common scenarios. Examples cover both command-line and Python API interfaces, showing basic transcription, multilingual processing, speaker diarization, and memory management patterns.

For comprehensive parameter documentation, see [Command Line Interface](#5.1) and [Python API](#5.2). For system architecture details, see [Core Components](#3).

## Basic Transcription Workflows

### Simple Transcription

The most basic usage transcribes an audio file using default settings (small model, automatic language detection):

```bash
whisperx path/to/audio.wav
```

This executes the full pipeline: VAD-based segmentation, batched Whisper transcription, and forced alignment. The default output is saved as `path/to/audio.{format}` in multiple formats.

**Sources:** [README.md:124-127](), [whisperx/transcribe.py:20-37]()

### Model Selection and Device Configuration

Different model sizes offer trade-offs between accuracy and resource usage:

```bash
# Large model for maximum accuracy
whisperx path/to/audio.wav --model large-v2 --batch_size 4

# CPU-only execution
whisperx path/to/audio.wav --compute_type int8 --device cpu

# Custom alignment model for improved timestamp accuracy
whisperx path/to/audio.wav --model large-v2 \
    --align_model WAV2VEC2_ASR_LARGE_LV60K_960H \
    --batch_size 4
```

The `--compute_type` parameter controls precision: `float16` for GPU (default), `int8` for lower memory usage or CPU execution.

**Sources:** [README.md:136-140](), [whisperx/transcribe.py:29-37]()

## Multilingual Transcription

### Language-Specific Processing

WhisperX automatically selects language-specific alignment models based on detected or specified language using `load_align_model` and `align` functions.

```mermaid
flowchart TD
    A["Audio Input"] --> B["whisperx.load_model()"]
    B --> C["FasterWhisperPipeline.transcribe()"]
    C --> D{"Language\nDetected?"}
    D -->|"en/fr/de/es/it"| E["TorchAudio\nPipeline Models"]
    D -->|"Other (30+ langs)"| F["HuggingFace\nAlign Models"]
    E --> G["whisperx.alignment.load_align_model()"]
    F --> G
    G --> H["whisperx.alignment.align()"]
    H --> I["Word-level\nTimestamps"]
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

**Figure 1: Language-Specific Model Selection Pipeline**

**Sources:** [README.md:149-155](), [whisperx/transcribe.py:168-187](), [whisperx/alignment.py:18-20]()

### Supported Languages Examples

#### French Transcription
```bash
whisperx --model large --language fr examples/sample_fr_01.wav
```

#### German Transcription
```bash
whisperx --model large --language de examples/sample_de_01.wav
```

#### Italian Transcription
```bash
whisperx --model large --language it examples/sample_it_01.wav
```

#### Japanese Transcription
```bash
whisperx --model large --language ja examples/sample_ja_01.wav
```

The `--language` parameter forces a specific language, bypassing automatic detection. For optimal accuracy with non-English languages, use `--model large` or `--model large-v2`.

**Sources:** [EXAMPLES.md:12-37](), [whisperx/transcribe.py:70-86]()

### Alignment Model Availability

| Language | Code | Default Alignment Model Source |
|----------|------|--------------------------------|
| English | en | WAV2VEC2_ASR_LARGE_LV60K_960H |
| French | fr | VOXPOPULI_ASR_BASE_10K_FR |
| German | de | VOXPOPULI_ASR_BASE_10K_DE |
| Spanish | es | VOXPOPULI_ASR_BASE_10K_ES |
| Italian | it | VOXPOPULI_ASR_BASE_10K_IT |
| Japanese | ja | jonatasgrosman/wav2vec2-large-xlsr-53-japanese |
| Chinese | zh | jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn |
| Dutch | nl | jonatasgrosman/wav2vec2-large-xlsr-53-dutch |

**Sources:** [README.md:152-154](), [EXAMPLES.md:7](), [whisperx/alignment.py:18-50]()

## Advanced Features

### Speaker Diarization

Speaker diarization assigns speaker labels to words and segments, requiring HuggingFace authentication for the `pyannote/speaker-diarization-community-1` model.

```bash
# Basic diarization
whisperx path/to/audio.wav --model large-v2 --diarize \
    --hf_token YOUR_HF_TOKEN

# With known speaker count
whisperx path/to/audio.wav --model large-v2 --diarize \
    --min_speakers 2 --max_speakers 2 \
    --hf_token YOUR_HF_TOKEN

# With word highlighting in subtitles
whisperx path/to/audio.wav --model large-v2 --diarize \
    --highlight_words True --hf_token YOUR_HF_TOKEN
```

**Sources:** [README.md:114-117](), [README.md:141-143](), [whisperx/transcribe.py:60-66](), [whisperx/transcribe.py:207-233]()

### Processing Pipeline with Optional Stages

```mermaid
flowchart LR
    subgraph "Stage 1: ASR"
        A1["whisperx.audio.load_audio()"] --> A2["whisperx.load_model()"]
        A2 --> A3["FasterWhisperPipeline.transcribe()"]
        A3 --> A4["TranscriptionResult"]
    end
    
    subgraph "Stage 2: Alignment"
        B1["whisperx.alignment.load_align_model()"] --> B2["whisperx.alignment.align()"]
        B2 --> B3["AlignedTranscriptionResult"]
    end
    
    subgraph "Stage 3: Diarization"
        C1["whisperx.diarize.DiarizationPipeline()"] --> C2["whisperx.diarize.assign_word_speakers()"]
        C2 --> C3["Result with Speaker Labels"]
    end
    
    subgraph "Output"
        D1["whisperx.utils.get_writer()"] --> D2["ResultWriter.write_result()"]
        D2 --> D3["SRT/VTT/JSON/TXT"]
    end
    
    A4 -->|"--no_align False"| B1
    A4 -.->|"--no_align True"| D1
    B3 -->|"--diarize True"| C1
    B3 -.->|"--diarize False"| D1
    C3 --> D1
    
    style A3 fill:#f9f9f9
    style B2 fill:#f9f9f9
    style C2 fill:#f9f9f9
```

**Figure 2: Optional Stage Processing Flow**

**Sources:** [whisperx/transcribe.py:124-237](), [whisperx/asr.py:25-30](), [whisperx/alignment.py:120-130]()

## Python API Usage

### Complete Pipeline Example

The following example demonstrates the full three-stage pipeline with explicit memory management using `gc.collect()` and `torch.cuda.empty_cache()`.

```python
import whisperx
import gc
import torch

device = "cuda"
audio_file = "audio.mp3"
batch_size = 16 
compute_type = "float16" 

# 1. Transcribe with batched whisper
model = whisperx.load_model("large-v2", device, compute_type=compute_type)
audio = whisperx.load_audio(audio_file)
result = model.transcribe(audio, batch_size=batch_size)

# Free GPU memory
gc.collect(); torch.cuda.empty_cache(); del model

# 2. Align whisper output
model_a, metadata = whisperx.load_align_model(
    language_code=result["language"], 
    device=device
)
result = whisperx.align(
    result["segments"], 
    model_a, 
    metadata, 
    audio, 
    device, 
    return_char_alignments=False
)

# Free GPU memory
gc.collect(); torch.cuda.empty_cache(); del model_a

# 3. Assign speaker labels
from whisperx.diarize import DiarizationPipeline
diarize_model = DiarizationPipeline(use_auth_token=YOUR_HF_TOKEN, device=device)
diarize_segments = diarize_model(audio)
result = whisperx.assign_word_speakers(diarize_segments, result)
```

**Sources:** [README.md:166-209](), [whisperx/transcribe.py:159-205]()

### Module Import Pattern

WhisperX uses a lazy import pattern in `__init__.py` to expose core functions.

```mermaid
flowchart TD
    A["import whisperx"] --> B["whisperx/__init__.py"]
    B --> C["load_model()"]
    B --> D["load_audio()"]
    B --> E["load_align_model()"]
    B --> F["align()"]
    B --> G["assign_word_speakers()"]
    
    C --> H["whisperx.asr.load_model()"]
    D --> I["whisperx.audio.load_audio()"]
    E --> J["whisperx.alignment.load_align_model()"]
    F --> K["whisperx.alignment.align()"]
    G --> L["whisperx.diarize.assign_word_speakers()"]
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
```

**Figure 3: Python API Import Hierarchy**

**Sources:** [whisperx/__init__.py:1-25](), [README.md:167-169]()

## Memory Management Patterns

### GPU Memory Optimization Strategies

The recommended workflow involves loading one model type at a time and purging memory between stages.

```mermaid
flowchart TB
    subgraph "Memory Management Workflow"
        A["Load ASR Model"] --> B["FasterWhisperPipeline.transcribe()"]
        B --> C["Delete Model\ndel model"]
        C --> D["gc.collect()"]
        D --> E["torch.cuda.empty_cache()"]
        E --> F["Load Align Model"]
        F --> G["whisperx.alignment.align()"]
        G --> H["Delete Align Model\ndel model_a"]
        H --> I["gc.collect()"]
        I --> J["torch.cuda.empty_cache()"]
        J --> K["Load DiarizationPipeline"]
        K --> L["diarize_model(audio)"]
    end
    
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
    style J fill:#f9f9f9
```

**Figure 4: Sequential Model Loading with Memory Cleanup**

**Sources:** [README.md:187-197](), [whisperx/transcribe.py:159-205]()

### Reducing Memory Requirements

Multiple strategies can reduce GPU memory usage:

| Strategy | Parameter | Impact |
|----------|-----------|--------|
| Reduce batch size | `--batch_size 4` | Lower peak memory during ASR |
| Smaller model | `--model base` | Lower constant memory footprint |
| Lower precision | `--compute_type int8` | Lower constant memory (GPU/CPU) |
| Skip alignment | `--no_align` | Avoids loading alignment model |
| CPU execution | `--device cpu` | Offloads processing to system RAM |

**Sources:** [README.md:223-227](), [whisperx/transcribe.py:29-37]()

## Output Format Examples

### Multiple Format Generation

The `ResultWriter` hierarchy handles formatting transcription results into various files.

```bash
# Generate all formats
whisperx path/to/audio.wav --output_format all

# Specific formats
whisperx path/to/audio.wav --output_format srt
whisperx path/to/audio.wav --output_format json
```

Available formats: `srt`, `vtt`, `txt`, `tsv`, `json`, `aud` (Audacity).

**Sources:** [README.md:127](), [whisperx/transcribe.py:34](), [whisperx/utils.py:12-19]()

### Subtitle Formatting Options

WhisperX provides control over subtitle aesthetics and structure:

```bash
# Word highlighting in subtitles (adds <u> tags)
whisperx path/to/audio.wav --highlight_words True

# Line width control (standard for broadcasting)
whisperx path/to/audio.wav --max_line_width 42 --max_line_count 2
```

**Sources:** [README.md:122-125](), [whisperx/transcribe.py:115-122]()

## Troubleshooting Common Issues

### Language Detection and Constraints

If automatic language detection fails or if using specific model variants:

```bash
# Force specific language (bypass detection)
whisperx path/to/audio.wav --language en --model large-v2

# English-only model constraint (will warn if --language is not en)
whisperx path/to/audio.wav --model small.en --language fr
```

**Sources:** [whisperx/transcribe.py:70-83]()

### Missing Alignment Models

If alignment fails for a language not in the default list, you must specify a phoneme-based ASR model from the HuggingFace model hub.

```bash
whisperx path/to/audio.wav --language <lang> --align_model <hf_model_id>
```

**Sources:** [EXAMPLES.md:10](), [README.md:154]()

---

# Page: CLI Examples

# CLI Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EXAMPLES.md](EXAMPLES.md)
- [whisperx/__main__.py](whisperx/__main__.py)

</details>



This page provides practical command-line interface (CLI) examples for using WhisperX. It covers common use cases such as multilingual Automatic Speech Recognition (ASR), speaker diarization, and customizing output formats and subtitle generation. These examples demonstrate how to leverage various command-line arguments to achieve specific transcription and analysis goals.

## Multilingual ASR

WhisperX supports transcribing audio in multiple languages. For non-English ASR, it is generally recommended to use the `large` Whisper model for better accuracy. The alignment models are automatically selected based on the specified language, drawing from a predefined list of supported languages [EXAMPLES.md:5](). If a language is not in this default list, users may need to manually specify a phoneme-based ASR model from the Hugging Face model hub.

The `whisperx` command-line tool uses the `--language` argument to specify the audio's language [whisperx/__main__.py:30]().

### French

To transcribe an audio file in French, use the `--language fr` flag:

```bash
whisperx --model large --language fr examples/sample_fr_01.wav
```

Sources: [EXAMPLES.md:13]()

### German

For German audio, specify `--language de`:

```bash
whisperx --model large --language de examples/sample_de_01.wav
```

Sources: [EXAMPLES.md:20]()

### Italian

To transcribe Italian audio, use `--language it`:

```bash
whisperx --model large --language it examples/sample_it_01.wav
```

Sources: [EXAMPLES.md:27]()

### Japanese

For Japanese audio, specify `--language ja`:

```bash
whisperx --model large --language ja examples/sample_ja_01.wav
```

Sources: [EXAMPLES.md:34]()

## Diarization Runs

Speaker diarization identifies "who spoke when" in an audio file. WhisperX integrates speaker diarization using the `pyannote/speaker-diarization-community-1` model by default [whisperx/__main__.py:48]().

To enable diarization, use the `--diarize` flag [whisperx/__main__.py:45](). You can also specify the minimum and maximum number of speakers using `--min_speakers` and `--max_speakers` respectively [whisperx/__main__.py:46-47]().

```bash
whisperx --audio my_audio.wav --model large --diarize --min_speakers 2 --max_speakers 4
```

This command will transcribe `my_audio.wav` using the `large` model and then apply diarization, attempting to identify between 2 and 4 speakers.

### Diarization Process Flow

The diarization process involves several steps, from initial audio processing to assigning speaker labels to individual words.

```mermaid
graph TD
    A[Audio Input] --> B{VAD - Voice Activity Detection};
    B --> C[Speech Segments];
    C --> D[ASR - Automatic Speech Recognition];
    D --> E[Transcription with Timestamps];
    E --> F{DiarizationPipeline};
    F -- "Speaker Embeddings" --> G[Clustering];
    G -- "Speaker Labels" --> H[assign_word_speakers];
    H --> I[Output with Speaker-attributed Words];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#f9f,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#f9f,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
    style H fill:#f9f,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
```
Title: Diarization Workflow
Sources: [whisperx/__main__.py:45-50]()

## Output Format and Subtitle Customization Flags

WhisperX can generate output in various formats, including SRT, VTT, TXT, TSV, JSON, and Audacity-compatible files. The `--output_format` flag [whisperx/__main__.py:25]() controls which formats are generated. By default, `all` formats are produced.

### Specifying Output Formats

To generate only an SRT file:

```bash
whisperx --audio my_audio.wav --output_format srt
```

To generate both VTT and JSON files (this requires running the command twice or processing the `all` output):

```bash
# To get VTT
whisperx --audio my_audio.wav --output_format vtt

# To get JSON
whisperx --audio my_audio.wav --output_format json
```

### Customizing Subtitle Line Length

For subtitle formats like SRT and VTT, you can control the maximum number of characters per line using `--max_line_width` [whisperx/__main__.py:70](). This helps in creating more readable subtitles.

```bash
whisperx --audio my_audio.wav --output_format srt --max_line_width 50
```

This command will generate an SRT file where each subtitle line attempts to stay within 50 characters. Note that this option is not available if forced alignment is skipped (`--no_align`).

### Output Writer Selection

The `whisperx` CLI uses an internal mechanism to select the appropriate output writer based on the `--output_format` argument.

```mermaid
graph TD
    A[CLI Argument: --output_format] --> B{get_writer factory};
    B -- "format = 'srt'" --> C[SRTWriter];
    B -- "format = 'vtt'" --> D[VTTWriter];
    B -- "format = 'txt'" --> E[TXTWriter];
    B -- "format = 'json'" --> F[JSONWriter];
    B -- "format = 'tsv'" --> G[TSVWriter];
    B -- "format = 'aud'" --> H[AudacityWriter];
    B -- "format = 'all'" --> I[All Writers];
    I --> C;
    I --> D;
    I --> E;
    I --> F;
    I --> G;
    I --> H;
```
Title: Output Format Selection
Sources: [whisperx/__main__.py:25]()

## Advanced Configuration

### Compute Type

You can specify the `compute_type` for inference using the `--compute_type` flag [whisperx/__main__.py:22](). This can impact performance and memory usage. Options include `float16`, `float32`, and `int8`. `default` uses `float16` on GPU and `float32` on CPU.

```bash
whisperx --audio my_audio.wav --compute_type int8
```

### VAD Method

WhisperX supports different Voice Activity Detection (VAD) methods. You can choose between `pyannote` (default) and `silero` using `--vad_method` [whisperx/__main__.py:39]().

```bash
whisperx --audio my_audio.wav --vad_method silero
```

You can also adjust VAD sensitivity with `--vad_onset` and `--vad_offset` [whisperx/__main.py:40-41]().

### Suppressing Numerals

To prevent the model from transcribing numeric symbols and currency symbols, which `wav2vec2` might not align correctly, use the `--suppress_numerals` flag [whisperx/__main__.py:58]().

```bash
whisperx --audio my_audio.wav --suppress_numerals
```

### Using Hotwords

To improve recognition of specific terms, you can provide a list of "hotwords" or hint phrases using the `--hotwords` argument [whisperx/__main__.py:61]().

```bash
whisperx --audio my_audio.wav --hotwords "WhisperX, PyAnnote, GPU"
```

Sources: [whisperx/__main__.py:12-70]()

---

# Page: Python Workflow Examples

# Python Workflow Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [whisperx/alignment.py](whisperx/alignment.py)
- [whisperx/diarize.py](whisperx/diarize.py)

</details>



This page provides end-to-end Python scripts demonstrating the WhisperX pipeline: `load_model` -> `transcribe` -> `align` -> `diarize` -> `assign_word_speakers` -> write outputs. It details the integration patterns between these core components, explaining data flow and key functions.

## Core Workflow Overview

The typical WhisperX Python workflow involves several sequential steps, each building upon the output of the previous one. This allows for granular control over each stage of the transcription and diarization process.

1.  **Load ASR Model**: Initialize the Whisper ASR model using `whisperx.load_model()`.
2.  **Load Audio**: Prepare the audio input using `whisperx.load_audio()`.
3.  **Transcribe**: Perform initial transcription with the loaded ASR model.
4.  **Load Alignment Model**: Initialize the forced alignment model using `whisperx.load_align_model()`.
5.  **Align**: Refine word-level timestamps using the alignment model.
6.  **Load Diarization Pipeline**: Initialize the speaker diarization model using `whisperx.DiarizationPipeline()`.
7.  **Diarize**: Identify speaker segments in the audio.
8.  **Assign Word Speakers**: Associate each word with a speaker from the diarization results.
9.  **Write Outputs**: Save the final transcription with word-level timestamps and speaker labels to various formats.

### Workflow Diagram

The following diagram illustrates the data flow and component interaction in a typical WhisperX Python workflow.

```mermaid
graph TD
    A[Audio File] --> B{whisperx.load_audio};
    B --> C[Audio Data (Tensor)];

    D[ASR Model Name] --> E{whisperx.load_model};
    E --> F[Whisper ASR Model];

    C & F --> G{ASR Transcription};
    G --> H[Transcription Result (Segments)];

    I[Alignment Model Name] --> J{whisperx.load_align_model};
    J --> K[Alignment Model & Metadata];

    H & K & C --> L{whisperx.alignment.align};
    L --> M[Aligned Transcription Result];

    N[Diarization Model Name] --> O{whisperx.DiarizationPipeline};
    O --> P[Diarization Pipeline];

    P & C --> Q{Diarization};
    Q --> R[Diarization Result (DataFrame)];

    M & R --> S{whisperx.diarize.assign_word_speakers};
    S --> T[Final Transcription with Speakers];

    T --> U{Output Writers};
    U --> V[Output Files (SRT, JSON, etc.)];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style N fill:#ace,stroke:#333,stroke-width:2px;
    style V fill:#ace,stroke:#333,stroke-width:2px;
```
Sources: [whisperx/alignment.py:117-128](), [whisperx/diarize.py:91-103](), [whisperx/diarize.py:105-177]()

## Step-by-Step Python Example

This section provides a detailed Python script demonstrating the full WhisperX pipeline.

```python
import whisperx
import gc
import torch

# 1. Load Audio
audio_file = "path/to/your/audio.wav"
audio = whisperx.load_audio(audio_file)

# 2. Load ASR Model and Transcribe
device = "cuda" if torch.cuda.is_available() else "cpu"
batch_size = 16 # reduce if low on GPU memory
compute_type = "float16" if torch.cuda.is_available() else "int8" # change to "int8" if low on GPU memory (may reduce accuracy)

model = whisperx.load_model("large-v2", device, compute_type=compute_type)
result = model.transcribe(audio, batch_size=batch_size)

# clear GPU memory
del model
gc.collect()
torch.cuda.empty_cache()

# 3. Load Alignment Model and Align
model_a, metadata = whisperx.load_align_model(language_code=result["language"], device=device)
result = whisperx.align(result["segments"], model_a, metadata, audio, device, return_char_alignments=False)

# clear GPU memory
del model_a
gc.collect()
torch.cuda.empty_cache()

# 4. Load Diarization Pipeline and Diarize
# NOTE: You need a Hugging Face access token for pyannote/speaker-diarization-3.1
# Generate one at https://huggingface.co/settings/tokens
# and pass it as the 'token' argument.
diarize_model = whisperx.DiarizationPipeline(use_auth_token="YOUR_HF_TOKEN", device=device)
diarize_segments = diarize_model(audio)

# 5. Assign Word Speakers
result = whisperx.assign_word_speakers(diarize_segments, result)

# 6. Print or Write Outputs
print(result["segments"]) # segments are now assigned speaker IDs
# Example: Writing to SRT
# with open("output.srt", "w") as f:
#     writer = whisperx.get_writer("srt", f)
#     writer(result, audio_file)
```

### Detailed Explanation of Each Step

#### 1. Load Audio

The `whisperx.load_audio()` function is responsible for loading the audio file into a format suitable for processing. It takes the path to an audio file as input and returns a NumPy array representing the audio waveform.
The `SAMPLE_RATE` for audio processing is consistently `16000` Hz across WhisperX components [whisperx/audio.py:14-15]().

#### 2. Load ASR Model and Transcribe

The `whisperx.load_model()` function initializes the Whisper ASR model.
-   `model_name`: Specifies the Whisper model size (e.g., "large-v2", "medium", "small").
-   `device`: Determines whether to use "cuda" (GPU) or "cpu" for inference.
-   `compute_type`: Sets the precision for computations, typically "float16" for GPU for performance or "int8" for CPU/lower GPU memory.

The `model.transcribe()` method then processes the loaded audio.
-   `audio`: The audio waveform loaded in the previous step.
-   `batch_size`: Controls the number of audio segments processed simultaneously, impacting speed and memory usage.

The `result` object returned contains the initial transcription, including utterance-level segments and detected language.

Sources: [README.md:36-37](), [README.md:39-40]()

#### 3. Load Alignment Model and Align

For accurate word-level timestamps, WhisperX uses forced alignment.
The `whisperx.load_align_model()` function loads a language-specific alignment model.
-   `language_code`: The detected language from the ASR step (e.g., "en", "fr"). WhisperX maintains default alignment models for various languages [whisperx/alignment.py:32-77]().
-   `device`: The computational device.

The `whisperx.alignment.align()` function performs the forced alignment.
-   `result["segments"]`: The utterance-level segments from the ASR step.
-   `model_a`: The loaded alignment model.
-   `metadata`: Contains information about the alignment model, including its dictionary and type [whisperx/alignment.py:112-112]().
-   `audio`: The original audio data.
-   `device`: The computational device.
-   `return_char_alignments`: If `True`, character-level timestamps are also returned.

This step refines the `result` object by adding precise `start` and `end` timestamps for each word within the segments.

Sources: [whisperx/alignment.py:80-114](), [whisperx/alignment.py:117-128]()

#### 4. Load Diarization Pipeline and Diarize

Speaker diarization identifies "who spoke when."
The `whisperx.DiarizationPipeline()` initializes the diarization model, which is based on `pyannote.audio`.
-   `use_auth_token`: A Hugging Face access token is required to download the `pyannote/speaker-diarization-community-1` model.
-   `device`: The computational device.

The `diarize_model()` call processes the audio to produce speaker segments.
-   `audio`: The original audio data.

The `diarize_segments` object is a Pandas DataFrame containing `start`, `end`, and `speaker` labels for each detected speaker turn [whisperx/diarize.py:170-172]().

Sources: [whisperx/diarize.py:91-103](), [whisperx/diarize.py:105-177](), [README.md:114-117]()

#### 5. Assign Word Speakers

The `whisperx.assign_word_speakers()` function integrates the diarization results with the word-level timestamps.
-   `diarize_segments`: The output from the diarization step.
-   `result`: The aligned transcription result.

This function iterates through each word in the aligned transcription and assigns a speaker ID based on the overlapping diarization segments. The `IntervalTree` class is used for efficient querying of speaker segments [whisperx/diarize.py:14-20]().

Sources: [whisperx/diarize.py:14-20]()

#### 6. Print or Write Outputs

The final `result` object now contains segments with word-level timestamps and assigned speaker IDs. This can be printed directly or written to various output formats using `whisperx.get_writer()`.
The `whisperx.get_writer()` factory function returns a writer object for a specified format (e.g., "srt", "json", "vtt"). The writer object can then be called with the `result` and original `audio_file` to generate the output.

## Integration Patterns

### Progress Callbacks

Both the `align` and `DiarizationPipeline` functions support a `progress_callback` argument [whisperx/alignment.py:127-128](), [whisperx/diarize.py:113-113](). This allows for real-time progress updates, which is useful for long audio files or interactive applications. The callback function receives a float between 0 and 100 representing the completion percentage.

```python
def my_progress_callback(progress_percentage: float):
    print(f"Progress: {progress_percentage:.2f}%")

# ... (previous steps) ...

# Align with progress callback
result = whisperx.align(result["segments"], model_a, metadata, audio, device, progress_callback=my_progress_callback)

# Diarize with progress callback
diarize_segments = diarize_model(audio, progress_callback=my_progress_callback)
```

Sources: [whisperx/alignment.py:127-128](), [whisperx/diarize.py:113-113]()

### Memory Management

Processing large audio files or using large models can consume significant GPU memory. It is good practice to explicitly delete models and clear the CUDA cache after they are no longer needed.

```python
# clear GPU memory after ASR
del model
gc.collect()
torch.cuda.empty_cache()

# clear GPU memory after alignment
del model_a
gc.collect()
torch.cuda.empty_cache()
```

This helps prevent out-of-memory errors, especially when running multiple transcription tasks sequentially.

### Customizing Diarization Parameters

The `DiarizationPipeline` allows for customization of speaker detection parameters:
-   `num_speakers`: If the exact number of speakers is known.
-   `min_speakers`: Minimum number of speakers to detect.
-   `max_speakers`: Maximum number of speakers to detect.

```python
# Diarize with known number of speakers
diarize_segments = diarize_model(audio, num_speakers=2)

# Diarize with a range of speakers
diarize_segments = diarize_model(audio, min_speakers=1, max_speakers=5)
```

Sources: [whisperx/diarize.py:108-110]()

### Output Formats

WhisperX supports various output formats through its `get_writer` function.

```python
import whisperx

# ... (full pipeline execution) ...

# Get the JSON writer
json_writer = whisperx.get_writer("json", "output.json")
json_writer(result, audio_file)

# Get the SRT writer
srt_writer = whisperx.get_writer("srt", "output.srt")
srt_writer(result, audio_file)

# Get the VTT writer
vtt_writer = whisperx.get_writer("vtt", "output.vtt")
vtt_writer(result, audio_file)
```

This flexibility allows users to integrate WhisperX outputs into various applications or workflows.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_word_timestamp_interpolation.py](tests/test_word_timestamp_interpolation.py)
- [whisperx/alignment.py](whisperx/alignment.py)
- [whisperx/asr.py](whisperx/asr.py)
- [whisperx/diarize.py](whisperx/diarize.py)
- [whisperx/schema.py](whisperx/schema.py)
- [whisperx/utils.py](whisperx/utils.py)

</details>



This glossary defines technical terms, domain concepts, and implementation-specific jargon used within the WhisperX codebase. It serves as a reference for engineers to understand the mapping between high-level ASR concepts and the specific classes or functions that implement them.

## ASR & Audio Processing Terms

### Batched Inference
WhisperX implements a custom `WhisperModel` that extends `faster_whisper.WhisperModel` to support batched inference. Unlike standard Whisper, which processes sequential 30-second windows, WhisperX groups multiple audio segments into a single tensor to maximize GPU utilization.
*   **Implementation:** `WhisperModel.generate_segment_batched` [whisperx/asr.py:37-93]() uses `ctranslate2` to generate tokens for an entire batch of encoder outputs simultaneously.
*   **Optimization:** The `FasterWhisperPipeline` handles the collation of these features via a `torch.utils.data.DataLoader` [whisperx/asr.py:192-202]().

### Log-Mel Spectrogram
The primary input feature for Whisper models. Audio is transformed from a 1D waveform into a 2D time-frequency representation.
*   **Function:** `log_mel_spectrogram` [whisperx/asr.py:162-166]() (imported from `whisperx.audio`).
*   **Parameters:** Uses `N_SAMPLES` (480,000 for 30s at 16kHz) and `n_mels` (typically 80 or 128 depending on the model version) [whisperx/asr.py:161-166]().

### VAD (Voice Activity Detection)
The process of identifying segments of audio that contain human speech, filtering out silence or non-speech noise. WhisperX uses VAD to chunk audio before transcription to reduce "hallucinations" (Whisper generating text for silent parts).
*   **Base Class:** `Vad` [whisperx/vads/vad.py:7-12]().
*   **Implementations:** `Silero` and `Pyannote` [whisperx/asr.py:16]().
*   **Merging Logic:** `Vad.merge_chunks` [whisperx/vads/vad.py:20-53]() aggregates small VAD segments into larger chunks (up to `chunk_size`) to optimize ASR batching.

## WhisperX Specific Concepts

### Forced Alignment
The process of taking a known text transcription and finding the exact time boundaries for every word and character by aligning the text to the audio signal using a phoneme-level model (usually Wav2Vec2).
*   **Function:** `align` [whisperx/alignment.py:117-128]().
*   **Model Loading:** `load_align_model` [whisperx/alignment.py:80-114]() selects an appropriate model from `DEFAULT_ALIGN_MODELS_TORCH` or `DEFAULT_ALIGN_MODELS_HF` based on the detected language.

### Speaker Diarization
The process of "who spoke when." It involves partitioning the audio into segments and assigning a speaker label (e.g., `SPEAKER_00`) to each.
*   **Pipeline:** `DiarizationPipeline` [whisperx/diarize.py:91-103]() wraps `pyannote.audio.Pipeline`.
*   **Assignment:** `assign_word_speakers` [whisperx/diarize.py:185-195]() maps speaker labels to individual words using an `IntervalTree`.

### Interval Tree
A specialized data structure used in WhisperX to perform fast overlap queries between diarization segments and transcribed words.
*   **Class:** `IntervalTree` [whisperx/diarize.py:14-20]().
*   **Logic:** Uses binary search via `np.searchsorted` [whisperx/diarize.py:57-63]() to find which speaker segment overlaps with a specific word's start and end time.

## Data Schema Definitions

WhisperX uses `TypedDict` for structured data passing between pipeline stages.

| Type | Description | File Pointer |
| :--- | :--- | :--- |
| `SingleSegment` | Basic ASR output containing text, start, and end times. | [whisperx/schema.py:30-39]() |
| `SingleWordSegment` | A single word with its specific alignment score and timing. | [whisperx/schema.py:11-18]() |
| `SingleAlignedSegment` | A segment containing both the full text and a list of `SingleWordSegment` objects. | [whisperx/schema.py:52-63]() |
| `SegmentData` | Internal data structure for cleaning characters before alignment. | [whisperx/schema.py:41-49]() |

## System Architecture Diagrams

### Transcription Data Flow
This diagram tracks the transformation of data from raw audio to an aligned, diarized transcription.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Audio["Raw Audio File"]
        Transcript["Human-Readable Text"]
        Speakers["Speaker Identities"]
    end

    subgraph "Code Entity Space"
        Load["load_audio()"]
        VAD["Vad.merge_chunks()"]
        ASR["WhisperModel.generate_segment_batched()"]
        Align["alignment.align()"]
        Diarize["DiarizationPipeline()"]
        Assign["assign_word_speakers()"]
        Result["AlignedTranscriptionResult"]
    end

    Audio --> Load
    Load --> VAD
    VAD --> ASR
    ASR --> Align
    Diarize --> Assign
    Align --> Assign
    Assign --> Result
    Result --> Transcript
    Result --> Speakers
```
**Sources:** [whisperx/asr.py:37-93](), [whisperx/alignment.py:117-128](), [whisperx/diarize.py:185-195](), [whisperx/vads/vad.py:20-53]()

### Alignment Logic Flow
This diagram details the `align` function's internal processing of text segments into character-level timestamps.

```mermaid
graph TD
    subgraph "Input Entities"
        TS["transcript: Iterable[SingleSegment]"]
        AM["model: Wav2Vec2ForCTC"]
        AD["align_model_metadata['dictionary']"]
    end

    subgraph "Processing Steps"
        Clean["Preprocess: SegmentData"]
        Split["nltk: sentence_splitter"]
        CTC["CTC Segmentation / Trellis Construction"]
        Backtrack["Backtracking for Timestamps"]
    end

    TS --> Clean
    AD --> Clean
    Clean --> Split
    Split --> CTC
    AM --> CTC
    CTC --> Backtrack
    Backtrack --> Final["SingleAlignedSegment"]
```
**Sources:** [whisperx/alignment.py:117-163](), [whisperx/alignment.py:142-157](), [whisperx/schema.py:41-49]()

## Abbreviations

*   **ASR**: Automatic Speech Recognition.
*   **CTC**: Connectionist Temporal Classification. The algorithm used by Wav2Vec2 for alignment.
*   **HF**: Hugging Face. Refers to models or processors loaded via the `transformers` library [whisperx/alignment.py:101-107]().
*   **VAD**: Voice Activity Detection.
*   **WER**: Word Error Rate. A metric for ASR accuracy mentioned in the project goals [README.md:42]().
*   **EOT**: End Of Token. Used in the tokenizer to identify the end of a sequence [whisperx/asr.py:24]().

## Core Concepts

### compute_type
This refers to the data type used for computations within the `faster-whisper` model. It directly impacts performance and memory usage.
*   **Options:** Common values include `float16` (half-precision floating point, faster on GPUs), `int8` (8-bit integer, fastest and lowest memory on supported hardware), and `float32` (full-precision floating point, default for CPUs).
*   **Usage:** Configured when loading the `WhisperModel` [whisperx/asr.py:31-32]().

### Emissions
In the context of CTC-based alignment, "emissions" refer to the output probabilities (logits) from the acoustic model (e.g., Wav2Vec2) for each possible character or phoneme at each time step.
*   **Shape:** Typically `(batch_size, num_frames, vocab_size)`.
*   **Role in Alignment:** The `align` function uses these emissions to find the most likely path through the transcription, assigning timestamps to words and characters [whisperx/alignment.py:300-301]().
*   **Testing:** Synthetic emissions are created in tests to validate alignment logic [tests/test_word_timestamp_interpolation.py:18-21]().

### Hotwords
Specific words or phrases that are given higher priority during transcription to improve their recognition accuracy. This is often used to bias the ASR model towards domain-specific vocabulary.
*   **Usage:** Passed as an option to the `WhisperModel.generate_segment_batched` method [whisperx/asr.py:57]().

### Punkt
Refers to the NLTK (Natural Language Toolkit) Punkt tokenizer, which is a sentence boundary detection algorithm. WhisperX uses it to split transcribed text into sentences for better alignment and readability.
*   **Language-specific:** `PUNKT_LANGUAGES` [whisperx/utils.py:130-150]() maps language codes to available Punkt models.
*   **Download:** If a language's Punkt model is not found, WhisperX attempts to download it [whisperx/alignment.py:151-157]().
*   **Usage:** `sentence_splitter` is loaded and used within the `align` function [whisperx/alignment.py:149-157]().

### Trellis
A data structure, often a graph or lattice, used in dynamic programming algorithms like CTC (Connectionist Temporal Classification) to represent all possible alignment paths between an input sequence (acoustic emissions) and an output sequence (text transcription).
*   **Construction:** In WhisperX's alignment, a trellis is built based on the acoustic model's emissions and the target text to find the optimal path [whisperx/alignment.py:300-301]().
*   **Backtracking:** Once the trellis is constructed, a backtracking algorithm is applied to find the most probable path, which yields the word and character timestamps [whisperx/alignment.py:303-304]().

### interpolate_nans
A utility function used to fill in missing (NaN) values in a sequence, typically for timestamps. This is crucial when some characters or words cannot be directly aligned by the CTC model, ensuring that all words receive a timestamp.
*   **Function:** `interpolate_nans` [whisperx/utils.py:400-410]()
*   **Usage:** Applied to character and word timestamps within the `align` function to handle unalignable segments [whisperx/alignment.py:369-370]().
*   **Testing:** Tested to ensure robust timestamp generation even with unknown characters [tests/test_word_timestamp_interpolation.py:9]().

**Sources:** [whisperx/alignment.py:1-546](), [whisperx/asr.py:1-442](), [whisperx/diarize.py:1-270](), [whisperx/schema.py:1-78](), [whisperx/utils.py:1-476](), [tests/test_word_timestamp_interpolation.py:1-231]()