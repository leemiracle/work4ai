<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/VoxCPM · page 8 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)

</details>



This page provides high-level information for developers working on or contributing to the VoxCPM codebase. It serves as a central hub for understanding the development environment, build system, and core infrastructure components.

## Project Overview

VoxCPM is a tokenizer-free TTS system built with a modern Python stack. The development workflow is centered around `pyproject.toml` for dependency management and `setuptools` for building and distribution.

### Core Technology Stack
- **Language:** Python ≥ 3.10 [pyproject.toml:23-26]()
- **Deep Learning:** PyTorch ≥ 2.5.0, Torchaudio ≥ 2.5.0 [pyproject.toml:28-29]()
- **Audio Processing:** `torchcodec`, `soundfile`, `librosa`, `funasr` [pyproject.toml:30,44-45,47]()
- **Text Normalization:** `wetext`, `inflect` [pyproject.toml:34,36]()
- **Model Distribution:** `modelscope`, `huggingface-hub` [pyproject.toml:37,39]()

## Development Infrastructure

The following diagram illustrates the relationship between the natural language development requirements and the specific code entities that implement them.

### Development Workflow Mapping
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        req_dep["Dependency Management"]
        req_build["Build & Versioning"]
        req_fmt["Code Quality"]
        req_cli["Command Line Access"]
    end

    subgraph "Code Entity Space"
        file_toml["pyproject.toml"]
        pkg_scm["setuptools_scm"]
        tool_black["tool.black"]
        entry_cli["project.scripts: voxcpm"]
        src_dir["src/voxcpm/"]
    end

    req_dep --> file_toml
    req_build --> pkg_scm
    req_build --> file_toml
    req_fmt --> tool_black
    req_cli --> entry_cli
    entry_cli --> src_dir
```
**Sources:** [pyproject.toml:1-85]()

## Sub-System Documentation

Development of VoxCPM is divided into four major areas. For detailed technical specifications, please refer to the respective child pages.

### 1. Project Structure
The codebase follows a standard `src/` layout where the package is defined under `src/voxcpm/` [pyproject.toml:75-80](). The logic is organized into functional modules such as `model/` for architecture definitions, `training/` for the optimization pipeline, and `utils/` for helper functions.
For details, see [Project Structure](#8.1).

### 2. Build and Distribution
VoxCPM uses `setuptools_scm` for dynamic versioning based on Git tags [pyproject.toml:82-83](). The build process is configured via `pyproject.toml` using the `setuptools.build_meta` backend [pyproject.toml:1-3]().
For details, see [Build and Distribution](#8.2).

### 3. Configuration Files
The system relies on YAML-based configuration located in the `conf/` directory. These files define critical hyperparameters including `pretrained_path`, `learning_rate`, and LoRA settings such as `rank` and `alpha`.
For details, see [Configuration Files](#8.3).

### 4. Training Infrastructure
The training subsystem manages the complexities of distributed training (DDP) and mixed-precision (AMP). It includes specialized components for handling variable-length audio and logging training states.
For details, see [Training Infrastructure](#8.4).

## System Integration Mapping

This diagram bridges high-level system components to their corresponding file locations and identifiers within the repository.

### Codebase Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Core API"
        "CLI Tool"
        "Package Config"
        "Dev Dependencies"
    end

    subgraph "Code Entity Space"
        "voxcpm.cli:main"["voxcpm.cli:main"]
        "src/voxcpm/"["src/voxcpm/"]
        "pyproject.toml"["pyproject.toml"]
        "project.optional-dependencies.dev"["project.optional-dependencies.dev"]
    end

    "Core API" --- "src/voxcpm/"
    "CLI Tool" --- "voxcpm.cli:main"
    "Package Config" --- "pyproject.toml"
    "Dev Dependencies" --- "project.optional-dependencies.dev"
```
**Sources:** [pyproject.toml:54-61](), [pyproject.toml:66-67](), [pyproject.toml:75-80]()

## Code Standards

Developers must adhere to the following standards:
- **Formatting:** Code must be formatted using `black` with a line length of 120 [pyproject.toml:85-86]().
- **Exclusions:** Temporary files and build artifacts like `__pycache__`, `.venv/`, and `voxcpm.egg-info` are excluded via `.gitignore` [.gitignore:2-4]().
- **Entry Points:** The main CLI tool is mapped to `voxcpm.cli:main` [pyproject.toml:67]().
- **Versioning:** Versioning is handled dynamically; do not manually hardcode version strings in `__init__.py` [pyproject.toml:7,82]().

**Sources:** [pyproject.toml:1-101](), [.gitignore:1-8]()

---

