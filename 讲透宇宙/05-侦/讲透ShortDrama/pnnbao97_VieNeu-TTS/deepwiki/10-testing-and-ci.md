<!-- source: DeepWiki mcp.deepwiki.com · repo pnnbao97/VieNeu-TTS · page 10 Testing and CI · fetched 2026-11-12 -->

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- tests/test_engine_fast.py
- tests/test_engine_remote.py
- tests/test_engine_standard.py
- tests/test_engine_turbo.py
- tests/test_factory.py
- tests/test_utils.py

</details>



This page documents the testing infrastructure and Continuous Integration (CI) pipelines for VieNeu-TTS. The project employs a comprehensive test suite covering all inference engines, utility functions, and factory patterns to ensure reliability across different hardware backends.

For details on individual test implementations, see [Test Suite](#10.1).
For details on automated workflows and package publishing, see [CI/CD and Release](#10.2).

---

## Testing Infrastructure Overview

VieNeu-TTS uses `pytest` as its primary testing framework, integrated with the `uv` package manager for deterministic environment execution. The test suite is designed to validate the core TTS pipeline, from text normalization to audio waveform generation, across multiple engine variants.

### Test Architecture and Code Entities

The following diagram bridges the testing logic to the specific code entities and engine implementations they validate.

**Testing to Code Mapping**

```mermaid
graph TD
    subgraph "Test Suite (tests/)"
        T_Factory["test_factory.py"]
        T_Remote["test_engine_remote.py"]
        T_Standard["test_engine_standard.py"]
        T_Turbo["test_engine_turbo.py"]
        T_Fast["test_engine_fast.py"]
        T_Utils["test_utils.py"]
    end

    subgraph "Engine Implementations (vieneu/)"
        Factory["factory.py: Vieneu()"]
        Remote["remote.py: RemoteVieNeuTTS"]
        Standard["standard.py: VieNeuTTS"]
        Turbo["turbo.py: TurboVieNeuTTS"]
        Fast["fast.py: FastVieNeuTTS"]
    end

    subgraph "Utility Layer (vieneu_utils/)"
        CUtils["core_utils.py"]
        PUtils["phonemize_text.py"]
    end

    T_Factory --> Factory
    T_Remote --> Remote
    T_Standard --> Standard
    T_Turbo --> Turbo
    T_Fast --> Fast
    T_Utils --> CUtils
    T_Utils --> PUtils

    Standard -.inherits.-> Base["base.py: BaseVieneuTTS"]
    Remote -.inherits.-> Base
```

Sources: [tests/test_factory.py:18-49](), [tests/test_engine_remote.py:6-14](), [tests/test_engine_standard.py:6-56](), [tests/test_engine_turbo.py:16-37]()

---

## Test Suite

The test suite is located in the `tests/` directory and covers functional testing, unit testing for utilities, and mock-based testing for heavy model components. Because the models require significant VRAM/RAM, tests frequently use `unittest.mock` to simulate model outputs and codec behavior without loading multi-gigabyte weights.

### Key Test Components

| Test File | Target Component | Coverage Description |
|-----------|------------------|----------------------|
| `test_factory.py` | `Vieneu()` factory | Validates that the factory returns the correct class instance for each `mode` (turbo, fast, remote, etc.). |
| `test_engine_standard.py` | `VieNeuTTS` | Tests GGUF/PyTorch initialization, inference, and LoRA adapter loading/unloading. |
| `test_engine_remote.py` | `RemoteVieNeuTTS` | Validates API prompt formatting and asynchronous chunk inference via `aiohttp`. |
| `test_engine_turbo.py` | `TurboVieNeuTTS` | Tests ONNX session management, voice cloning encoding, and GGUF backbone integration. |
| `test_utils.py` | `vieneu.utils` | Validates audio processing logic like `_linear_overlap_add` and text chunking. |

For details, see [Test Suite](#10.1).

Sources: [tests/test_factory.py:20-53](), [tests/test_engine_standard.py:61-96](), [tests/test_engine_remote.py:21-66](), [tests/test_engine_turbo.py:36-131](), [tests/test_utils.py:24-82]()

---

## CI/CD and Release

The project uses GitHub Actions to automate testing and deployment. The CI pipeline ensures that every push or pull request to the `main` branch maintains code quality across supported Python versions.

### CI Workflow Pipeline

The `ci.yml` workflow manages the automated testing lifecycle.

**CI Pipeline Flow**

```mermaid
graph LR
    Push["Push / PR to main"] --> SetupUV["setup-uv (Actions)"]
    SetupUV --> Matrix["Matrix: Python 3.11, 3.12"]
    Matrix --> Sync["uv sync --group dev"]
    Sync --> InstallTorch["Install CPU PyTorch"]
    InstallTorch --> Pytest["uv run pytest -v"]
    Pytest --> Status["CI Status Result"]
```

### Automation Components

- **Automated Testing**: Triggered on every push to `main` and pull requests. It runs the full suite using CPU-only dependencies to minimize runner overhead.
- **Dependency Management**: Uses `uv.lock` to ensure deterministic builds in the CI environment.
- **Release Management**: A dedicated `release.yml` handles the publishing of the `vieneu` package to PyPI when a new release is tagged.

For details, see [CI/CD and Release](#10.2).

Sources: [.github/workflows/ci.yml:3-32]()

---

## Benchmarking

Beyond functional testing, the repository includes infrastructure for measuring Real-Time Factor (RTF) and latency. This is primarily handled via `benchmark.py` (referenced in the test guides), which evaluates the performance of different backends (Standard vs. Fast vs. Turbo) on specific hardware targets.

### Performance Metrics
- **RTF (Real-Time Factor)**: Ratio of processing time to the duration of generated audio.
- **First Token Latency**: Time from text input to the first audio chunk generated (critical for streaming).
- **Memory Footprint**: Peak VRAM/RAM usage during batched inference.

Sources: [tests/test_engine_fast.py:35-42](), [tests/test_engine_standard.py:77-84]()

---

