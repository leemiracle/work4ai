<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleSpeech · page 9 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report-s2t.md](.github/ISSUE_TEMPLATE/bug-report-s2t.md)
- [.github/ISSUE_TEMPLATE/bug-report-tts.md](.github/ISSUE_TEMPLATE/bug-report-tts.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [audio/README.md](audio/README.md)
- [audio/paddleaudio/__init__.py](audio/paddleaudio/__init__.py)
- [audio/paddleaudio/backends/__init__.py](audio/paddleaudio/backends/__init__.py)
- [audio/paddleaudio/datasets/__init__.py](audio/paddleaudio/datasets/__init__.py)
- [audio/paddleaudio/features/__init__.py](audio/paddleaudio/features/__init__.py)
- [audio/paddleaudio/src/pybind/pybind.cpp](audio/paddleaudio/src/pybind/pybind.cpp)
- [audio/paddleaudio/utils/env.py](audio/paddleaudio/utils/env.py)
- [audio/setup.py](audio/setup.py)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/other/g2p/README.md](examples/other/g2p/README.md)
- [examples/other/tn/README.md](examples/other/tn/README.md)
- [paddlespeech/cli/download.py](paddlespeech/cli/download.py)
- [paddlespeech/cli/log.py](paddlespeech/cli/log.py)
- [paddlespeech/s2t/frontend/augmentor/spec_augment.py](paddlespeech/s2t/frontend/augmentor/spec_augment.py)
- [paddlespeech/s2t/utils/log.py](paddlespeech/s2t/utils/log.py)
- [paddlespeech/t2s/utils/profiler.py](paddlespeech/t2s/utils/profiler.py)
- [setup.py](setup.py)
- [tests/test_tipc/benchmark_train.sh](tests/test_tipc/benchmark_train.sh)
- [tests/test_tipc/common_func.sh](tests/test_tipc/common_func.sh)
- [tests/test_tipc/configs/conformer/train_infer_python.txt](tests/test_tipc/configs/conformer/train_infer_python.txt)
- [tests/test_tipc/configs/mdtc/train_infer_python.txt](tests/test_tipc/configs/mdtc/train_infer_python.txt)
- [tests/test_tipc/configs/pwgan/train_infer_python.txt](tests/test_tipc/configs/pwgan/train_infer_python.txt)
- [tests/test_tipc/docs/benchmark_train.md](tests/test_tipc/docs/benchmark_train.md)
- [tests/test_tipc/prepare.sh](tests/test_tipc/prepare.sh)
- [tests/test_tipc/test_train_inference_python.sh](tests/test_tipc/test_train_inference_python.sh)

</details>



This guide provides comprehensive information for developers who want to contribute to PaddleSpeech. It covers the build system, model management, testing infrastructure, and contribution workflows. For detailed technical specifications, refer to the child pages linked in each section.

## Environment Setup & Build System

PaddleSpeech requires a complex environment due to its mix of Python code, C++ extensions, and external toolkit dependencies. The build system is managed primarily through `setup.py`, which handles Python dependencies and triggers post-installation scripts for specialized components.

### Build Components
*   **Python Package**: Managed by `setup.py`, including `base` and `server` requirement sets [setup.py:82-138]().
*   **C++ Extensions**: Includes `paddleaudio` and `ctc_decoders`. The `paddleaudio` package contains C++ source code and requires `cmake` and `pybind11` for building [audio/setup.py:40-48](), [audio/paddleaudio/src/pybind/pybind.cpp:1-10]().
*   **External Tools**: The `tools/Makefile` manages the installation of critical third-party tools such as KenLM, MFA (Montreal Forced Aligner), SCTK, and Kaldi.

For details on the build process and dependency management, see [Build System & Dependencies](#9.1).

Sources: [setup.py:82-138](), [setup.py:208-221](), [audio/setup.py:40-48](), [audio/README.md:9-15]().

## Project Architecture

PaddleSpeech bridges the gap between high-level task execution and low-level model implementations.

### System Entity Map: CLI to Code

This diagram maps the high-level Command Line Interface to the underlying Python classes and execution logic.

```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        UserCmd["paddlespeech [task]"]
    end

    subgraph "Code Entity Space (paddlespeech/cli)"
        Entry["main() in paddlespeech/cli/entry.py"]
        BaseExecutor["BaseExecutor"]
        
        subgraph "Task Executors"
            ASRExec["ASRExecutor"]
            TTSExec["TTSExecutor"]
            CLSExec["CLSExecutor"]
        end
        
        subgraph "Resource Management"
            Download["get_path_from_url"]
            Registry["model_alias mapping"]
        end
    end

    UserCmd --> Entry
    Entry --> ASRExec & TTSExec & CLSExec
    ASRExec & TTSExec & CLSExec -- inherits --> BaseExecutor
    BaseExecutor --> Download
    Download -.-> Registry
```

Sources: [paddlespeech/cli/download.py:68-73](), [setup.py:104-107]().

## Model Management & Registry

PaddleSpeech uses a centralized registry to manage pretrained models. This system handles the mapping between model aliases (e.g., `conformer_aishell`) and their remote download URLs.

*   **Downloading**: The utility `get_path_from_url` handles downloading and decompressing model weights and datasets [paddlespeech/cli/download.py:68-112]().
*   **Caching**: Models are cached locally (typically in `~/.paddlespeech/models`) to avoid redundant network requests.
*   **Registry**: Models are registered with metadata including sample rate, language, and versioning.

For details on how to add new models or manage the registry, see [Model Management & Registry](#9.2).

Sources: [paddlespeech/cli/download.py:68-112](), [paddlespeech/cli/download.py:175-205]().

## Testing & Benchmarking

Quality assurance in PaddleSpeech is divided into unit tests, integration tests, and performance benchmarks.

### TIPC (Training and Inference Pipeline Check)
The TIPC system ensures that the entire pipeline—from data preparation to training and finally to inference—is functional across different hardware configurations.

```mermaid
graph LR
    subgraph "TIPC Workflow (tests/test_tipc)"
        Prepare["prepare.sh<br>Data & Env Setup"]
        Train["benchmark_train.sh<br>Training Check"]
        Infer["test_train_inference_python.sh<br>Inference Check"]
    end

    subgraph "Models under Test"
        Conf["Conformer (ASR)"]
        PWG["PWGAN (TTS)"]
        MDTC["MDTC (KWS)"]
    end

    Prepare --> Train --> Infer
    Train -.-> Conf & PWG & MDTC
```

### Key Testing Utilities
*   **Unit Tests**: Located in `tests/unit`, executed via `nosetests` or `pytest` [setup.py:235-245]().
*   **Benchmarking**: Scripts like `benchmark_train.sh` measure training speed (samples/sec) and memory usage [tests/test_tipc/benchmark_train.sh:1-25]().
*   **Accuracy Metrics**: Tasks use standard metrics like WER (Word Error Rate) for ASR [examples/other/g2p/README.md:6-18]() and CER (Character Error Rate) for Text Normalization [examples/other/tn/README.md:4-13]().

For detailed procedures on running tests and submitting benchmarks, see [Testing & Benchmarking](#9.3).

Sources: [tests/test_tipc/prepare.sh:1-103](), [tests/test_tipc/benchmark_train.sh:1-25](), [setup.py:235-245](), [examples/other/g2p/README.md:6-18]().

## Contribution Workflow

We welcome contributions via GitHub Pull Requests. Please follow these steps:

1.  **Bug Reporting**: Use the provided templates for [ASR/S2T](.github/ISSUE_TEMPLATE/bug-report-s2t.md) or [TTS](.github/ISSUE_TEMPLATE/bug-report-tts.md) bugs.
2.  **Feature Requests**: Use the [Feature Request](.github/ISSUE_TEMPLATE/feature-request.md) template to propose new functionality.
3.  **Development Mode**: Install the package in editable mode: `pip install -e .[develop]` [setup.py:139-153]().
4.  **Pre-commit**: Use `pre-commit` to ensure code style consistency [audio/setup.py:55]().

Sources: [.github/ISSUE_TEMPLATE/bug-report-s2t.md:1-43](), [.github/ISSUE_TEMPLATE/bug-report-tts.md:1-42](), [setup.py:139-153]().

---

