<!-- source: DeepWiki mcp.deepwiki.com · repo m-bain/whisperX · page 7 Development Guide · fetched 2026-11-19 -->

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

