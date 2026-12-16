<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/liquid-audio · page 6 Development and Infrastructure · fetched 2026-11-26 -->

# Development and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document covers the development infrastructure, build configuration, and CI/CD pipeline for the LFM2-Audio project. It provides essential information for developers contributing to the codebase, including project setup, automated quality checks, and configuration management.

## Project Configuration

The project uses modern Python packaging standards with `pyproject.toml` as the central configuration file. The build system leverages `uv` for fast dependency resolution and package management.

### Package Metadata and Dependencies

The project is configured as `liquid-audio` version 1.1.0 [pyproject.toml:2-3](), requiring Python 3.12 or later [pyproject.toml:11](). Core dependencies include:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `torch` | ≥2.8.0 | Deep learning framework [pyproject.toml:17]() |
| `transformers` | ≥4.55.4 | HuggingFace model integration [pyproject.toml:20]() |
| `torchaudio` | ≥2.8.0 | Audio processing [pyproject.toml:18]() |
| `accelerate` | ≥1.10.1 | Model acceleration and distributed training [pyproject.toml:13]() |
| `librosa` | ≥0.11.0 | Audio analysis and feature extraction [pyproject.toml:15]() |
| `sentencepiece` | ≥0.2.1 | Text tokenization [pyproject.toml:16]() |
| `einops` | ≥0.8.1 | Tensor operations [pyproject.toml:14]() |
| `torchcodec` | ≥0.9.1 | Audio/Video decoding [pyproject.toml:19]() |

The project provides an optional `demo` dependency group that includes `fastrtc[vad]` for voice activity detection in real-time demos [pyproject.toml:32-35]().

### Console Scripts

The package exposes a single console script:
- `liquid-audio-demo`: Entry point for the chat demo interface, mapped to the `main` function in `liquid_audio.demo.chat` [pyproject.toml:29-30]().

For detailed explanation of pyproject.toml configuration, dependencies, and build settings, see [Project Configuration](#6.1).

### Build System Configuration

```mermaid
graph TB
    subgraph "Build System"
        UV_BUILD["uv_build"] 
        PYPROJECT["pyproject.toml"]
        UV_LOCK["uv.lock"]
    end
    
    subgraph "Dependencies"
        CORE_DEPS["Core Dependencies<br/>torch, transformers, etc."]
        OPTIONAL_DEPS["Optional Dependencies<br/>demo group"]
        DEV_DEPS["Development Dependencies<br/>ruff, mypy, ipython"]
    end
    
    subgraph "Package Output"
        WHEEL["liquid-audio wheel"]
        CONSOLE_SCRIPT["liquid-audio-demo script"]
    end
    
    PYPROJECT --> UV_BUILD
    UV_LOCK --> UV_BUILD
    CORE_DEPS --> UV_BUILD
    OPTIONAL_DEPS --> UV_BUILD
    DEV_DEPS --> UV_BUILD
    
    UV_BUILD --> WHEEL
    UV_BUILD --> CONSOLE_SCRIPT
```

The build system uses `uv_build` as the build backend [pyproject.toml:37-39](). Dependencies are locked in `uv.lock` for reproducible builds [uv.lock:1-7]().

Sources: [pyproject.toml:1-46](), [uv.lock:1-25]()

## CI/CD Pipeline

The project implements automated quality assurance through GitHub Actions, with a comprehensive check workflow that runs on every push and pull request to the `main` branch [.github/workflows/check.yml:1-14]().

### Workflow Configuration

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main"]
        PR["Pull Request Events<br/>opened, reopened, synchronize"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Check Job"
        CHECKOUT["actions/checkout@v4"]
        PYTHON_SETUP["actions/setup-python@v5<br/>Python 3.12"]
        UV_SETUP["astral-sh/setup-uv@v3<br/>with cache"]
        INSTALL["uv sync --dev --frozen"]
        RUFF_CHECK["uv run ruff check"]
        RUFF_FORMAT["uv run ruff format --check"]
    end
    
    subgraph "Execution Context"
        UBUNTU["ubuntu-latest"]
        TIMEOUT["10 minute timeout"]
        CONCURRENCY["Cancel in-progress runs"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    MANUAL --> CHECKOUT
    
    CHECKOUT --> PYTHON_SETUP
    PYTHON_SETUP --> UV_SETUP
    UV_SETUP --> INSTALL
    INSTALL --> RUFF_CHECK
    RUFF_CHECK --> RUFF_FORMAT
    
    UBUNTU -.-> CHECKOUT
    TIMEOUT -.-> CHECKOUT
    CONCURRENCY -.-> CHECKOUT
```

### Job Execution Logic

The workflow includes intelligent conditional execution to avoid running on draft PRs unless a review is specifically requested [.github/workflows/check.yml:26-29](). It implements concurrency control to cancel in-progress runs for the same reference [.github/workflows/check.yml:20-22]().

For documentation on the GitHub Actions workflow for automated code quality checks, see [CI/CD Pipeline](#6.2).

Sources: [.github/workflows/check.yml:1-54]()

## Development Tools Configuration

### Ruff Configuration

Ruff serves as both linter and formatter with a line length of 127 to match the GitHub editor width [pyproject.toml:48-49](). The linting ruleset includes `pycodestyle` (E), `Pyflakes` (F), `isort` (I), and `flake8-bugbear` (B) among others [pyproject.toml:55-77]().

### MyPy Type Checking

MyPy provides static type checking with strict configuration, including `strict_equality` and `check_untyped_defs` [pyproject.toml:106-121]().

```mermaid
graph LR
    subgraph "MyPy Configuration"
        PACKAGES["Packages: liquid_audio"]
        EXCLUDES["Excludes: liquid_audio.model.conformer"]
        OVERRIDES["Overrides: liquid_audio.moshi.*"]
    end
    
    subgraph "Check Settings"
        STRICT["strict_equality=true"]
        EXTRA["extra_checks=true"]
        UNTYPED["check_untyped_defs=true"]
        UNUSED["warn_unused_*=true"]
    end
    
    PACKAGES --> STRICT
    EXCLUDES --> STRICT
    OVERRIDES --> STRICT
    
    STRICT --> EXTRA
    EXTRA --> UNTYPED
    UNTYPED --> UNUSED
```

### Excluded Directories

Both Ruff and MyPy exclude specific directories containing external code to prevent linting errors in third-party logic:
- `src/liquid_audio/model/conformer` [pyproject.toml:51, 112]()
- `src/liquid_audio/moshi` [pyproject.toml:52, 133-135]()

For an overview of the codebase organization and supporting files like `.gitignore`, see [Project Structure and Supporting Files](#6.3).

Sources: [pyproject.toml:48-136]()

---

