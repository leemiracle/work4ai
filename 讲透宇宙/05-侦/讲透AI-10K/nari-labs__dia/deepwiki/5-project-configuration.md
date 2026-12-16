<!-- source: DeepWiki mcp.deepwiki.com · repo nari-labs/dia · page 5 Project Configuration · fetched 2026-11-19 -->

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Introduction

This document provides details about the Dia project's configuration and setup requirements, including dependencies, build configurations, and development environment. It serves as a technical reference for contributors and implementers working with the Dia text-to-speech system.

For deployment instructions, see [Installation & Deployment](#4).

## Configuration Files Overview

The core configuration of the Dia project is defined through several critical files:

```mermaid
flowchart TD
    config["Project Configuration"] --> pyproject["pyproject.toml"]
    config --> uvlock["uv.lock"]
    config --> pythonver[".python-version"]
    config --> gitignore[".gitignore"]
    
    pyproject --> buildinfo["Build Information"]
    pyproject --> metadata["Package Metadata"]
    pyproject --> dependencies["Project Dependencies"]
    pyproject --> linting["Code Quality Tools"]
    pyproject --> pkgmanager["Package Manager Config"]
    
    uvlock --> lockedver["Locked Dependency Versions"]
    
    pythonver --> pyver["Python 3.10"]
    
    gitignore --> ignored["Ignored Files & Patterns"]
```

| File | Purpose |
|------|---------|
| `pyproject.toml` | Primary configuration file defining metadata, dependencies, and build settings |
| `uv.lock` | Dependency lock file ensuring reproducible builds |
| `.python-version` | Specifies the required Python version |
| `.gitignore` | Defines excluded files and directories |

Sources: [pyproject.toml](), [uv.lock](), [.python-version](), [.gitignore]()

## Package Metadata

The Dia system is packaged as `nari-tts` with the following metadata:

| Key | Value |
|-----|-------|
| Name | nari-tts |
| Version | 0.1.0 |
| Description | Dia - A text-to-speech model for dialogue generation |
| Python Requirement | >=3.10 |
| License | See LICENSE file |
| Authors | Nari Labs (contact@narilabs.ai) |

Project URLs:
- Homepage: https://github.com/nari-labs/dia
- Bug Tracker: https://github.com/nari-labs/dia/issues

Sources: [pyproject.toml:1-30]()

## Dependency Management

### Core Dependencies

Dia relies on several key dependencies for its functionality:

```mermaid
flowchart TD
    subgraph "Primary Dependencies"
        dia["Dia TTS System"] --> dac["descript-audio-codec\n>=1.0.0"]
        dia --> gradio["gradio\n>=5.25.2"]
        dia --> hf["huggingface-hub\n>=0.30.2"]
        dia --> numpy["numpy\n>=2.2.4"]
        dia --> pydantic["pydantic\n>=2.11.3"]
        dia --> sf["soundfile\n>=0.13.1"]
        dia --> torch["torch\n>=2.6.0"]
        dia --> torchaudio["torchaudio\n>=2.6.0"]
    end
    
    subgraph "Platform-Specific"
        dia --> platform["Platform Detection"]
        platform --> linux["Linux"]
        platform --> windows["Windows"]
        
        linux --> triton["triton\n>=3.2.0"]
        windows --> triton_win["triton-windows\n>=3.2.0.post18"]
    end
    
    dac --> audio["Audio Processing\n(audio.py)"]
    torch --> model["Transformer Architecture\n(layers.py)"]
    gradio --> ui["Web Interface\n(app.py)"]
    hf --> modelloader["Model Loading\n(from_pretrained)"]
```

Dependencies can be categorized as follows:

| Category | Dependencies |
|----------|-------------|
| Core ML | torch, torchaudio, triton/triton-windows |
| Audio Processing | descript-audio-codec, soundfile |
| User Interface | gradio |
| Utilities | numpy, pydantic, huggingface-hub |

Sources: [pyproject.toml:11-22]()

### PyTorch CUDA Configuration

The project is configured to use PyTorch with CUDA 12.6 support on compatible platforms:

```mermaid
flowchart TD
    pyproject["pyproject.toml"] --> uvsources["UV Package Sources"]
    
    uvsources --> torch_config["torch Configuration"]
    uvsources --> torchaudio_config["torchaudio Configuration"]
    
    torch_config --> pytorch_index["PyTorch CUDA 12.6 Index"]
    torchaudio_config --> pytorch_index
    
    pytorch_index --> cuda["CUDA 12.6 Support\nfor Linux/Windows"]
```

The configuration explicitly specifies a custom PyTorch package index for CUDA support:

```
[tool.uv.sources]
torch = [
  { index = "pytorch-cu126", marker = "sys_platform == 'linux' or sys_platform == 'win32'" },
]
torchaudio = [
  { index = "pytorch-cu126", marker = "sys_platform == 'linux' or sys_platform == 'win32'" },
]

[[tool.uv.index]]
name = "pytorch-cu126"
url = "https://download.pytorch.org/whl/cu126"
explicit = true
```

This ensures that the appropriate CUDA-enabled versions of PyTorch are installed on supported platforms.

Sources: [pyproject.toml:48-59]()

### Dependency Lock File

The `uv.lock` file locks all dependencies to specific versions, ensuring build reproducibility. It contains detailed information about each package:

- Exact version numbers
- Source registries
- File hashes and URLs
- Platform-specific requirements

This comprehensive lock file helps maintain consistent environments across development, testing, and production.

Sources: [uv.lock]()

## Build System Configuration

Dia uses Hatchling as its build backend:

```mermaid
flowchart TD
    pyproject["pyproject.toml"] --> buildsys["Build System Configuration"]
    
    buildsys --> hatchling["requires = ['hatchling']"]
    buildsys --> backend["build-backend = 'hatchling.build'"]
    
    pyproject --> buildtarget["Build Target Configuration"]
    buildtarget --> diagpkg["packages = ['dia']"]
```

Key build configuration settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| Build Backend | hatchling | Defines the tool used for building the package |
| Wheel Packages | dia | Specifies which packages to include in the built wheel |

Sources: [pyproject.toml:24-33]()

## Code Quality Tools

The project uses Ruff for linting and code quality enforcement:

```mermaid
flowchart TD
    ruff["Ruff Configuration"] --> ignores["Ignored Rules\nC901, E501, E741, W605"]
    ruff --> select["Selected Categories\nC, E, F, I, W"]
    ruff --> line_len["Line Length\n119 characters"]
    
    ruff --> file_specific["File-Specific Rules"]
    file_specific --> init_py["__init__.py Exceptions\nE402, F401, F403, F811"]
    
    ruff --> isort["Import Sorting\nlines-after-imports = 2"]
```

The Ruff configuration includes:

| Setting | Value | Description |
|---------|-------|-------------|
| Line Length | 119 | Maximum allowed line length |
| Selected Rules | C, E, F, I, W | Enabled rule categories (complexity, errors, F-strings, imports, warnings) |
| Ignored Rules | C901, E501, E741, W605 | Specific rules that are disabled |
| Per-file Rules | Special rules for `__init__.py` files | Allows common import patterns in module initialization files |

Sources: [pyproject.toml:35-47]()

## Version Control Configuration

The `.gitignore` file defines patterns for files that should be excluded from version control:

```mermaid
flowchart TD
    gitignore[".gitignore"] --> categories["Excluded File Categories"]
    
    categories --> py_gen["Python Generated Files\n__pycache__/, *.py[oc], build/, etc."]
    categories --> env["Virtual Environments\n.venv"]
    categories --> app_files["Application Files\n.gradio, *.pth, *.mp3"]
    categories --> cache["Cache Directories\n.ruff_cache, .ipynb_checkpoints"]
    categories --> conf["Configuration\nconfig.json"]
```

Key exclusion categories:

| Category | Patterns | Rationale |
|----------|----------|-----------|
| Python-generated files | `__pycache__/`, `*.py[oc]`, `build/`, `dist/`, `wheels/`, `*.egg-info` | Temporary and build artifacts |
| Virtual environments | `.venv` | Environment-specific dependencies |
| Application files | `.gradio`, `**/*.pth`, `**/*.mp3` (with exception for example prompt) | Runtime-generated and large binary files |
| Cache files | `.ruff_cache`, `.ipynb_checkpoints` | Tool-specific caches |
| Configuration | `config.json` | Local configuration that shouldn't be shared |

Sources: [.gitignore]()

## Development Environment Setup

To set up a development environment for Dia:

1. Ensure Python 3.10 or newer is installed (as specified in `.python-version`)
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Unix/macOS
   # OR
   .venv\Scripts\activate     # On Windows
   ```
3. Install dependencies using UV (recommended) or pip:
   ```bash
   uv pip install -e .
   # OR
   pip install -e .
   ```

This creates an isolated environment with all dependencies installed in editable mode for development.

Sources: [pyproject.toml:6](), [.python-version]()

## Platform Compatibility

Dia is designed to work across multiple platforms with platform-specific configurations:

```mermaid
flowchart TD
    platform["Platform Detection"] --> systems["Supported Systems"]
    
    systems --> linux["Linux"]
    systems --> windows["Windows"]
    systems --> macos["macOS"]
    
    linux --> linux_deps["Linux Dependencies\ntriton >= 3.2.0"]
    windows --> win_deps["Windows Dependencies\ntriton-windows >= 3.2.0.post18"]
    
    linux --> linux_torch["CUDA-enabled PyTorch\n(cu126)"]
    windows --> win_torch["CUDA-enabled PyTorch\n(cu126)"]
```

Platform-specific package handling:
- On Linux and Windows: Uses CUDA-enabled PyTorch from the PyTorch CUDA 12.6 index
- Platform-specific Triton packages for optimized ML operations

Sources: [pyproject.toml:20-21](), [pyproject.toml:48-59]()

---

