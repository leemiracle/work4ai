<!-- source: DeepWiki mcp.deepwiki.com · repo m-bain/whisperX · page 6 Configuration and Deployment · fetched 2026-11-19 -->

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

