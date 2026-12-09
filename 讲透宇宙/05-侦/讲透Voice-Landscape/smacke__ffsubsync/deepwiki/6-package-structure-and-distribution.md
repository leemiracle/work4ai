<!-- source: DeepWiki mcp.deepwiki.com · repo smacke/ffsubsync · page 6 Package Structure and Distribution · fetched 2026-12-09 -->

# Package Structure and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [ffsubsync/_version.py](ffsubsync/_version.py)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [versioneer.py](versioneer.py)

</details>



## Introduction

This document describes the organizational structure of the FFSubSync package, its installation process, and entry points. It covers the file layout, module relationships, and how the package is installed and executed. For information on the core synchronization algorithms, see [Core System Architecture](#2). For details on command-line options, see [Command Line Interface](#3).

## Package Organization

FFSubSync follows a modular Python package structure where components implement a pipeline architecture inspired by scikit-learn, allowing components to be chained together to process video and subtitle data.

### Package File Structure

```mermaid
graph TD
    subgraph "ffsubsync Package Structure"
        init["__init__.py - Entry points and version"]
        ffsubsyncFile["ffsubsync.py - Main module and CLI"]
        constants["constants.py - Configuration constants"]
        version_py["_version.py - Versioneer-managed version"]
        
        subgraph "Subtitle Processing"
            subtitle_parsers["subtitle_parsers.py - Multiple format parsers"]
            subtitle_transformers["subtitle_transformers.py - Timing adjustments"]
        end
        
        subgraph "Speech Processing"
            speech_transformers["speech_transformers.py - Extract speech patterns"]
            vad["vad.py - Voice activity detection methods"]
        end
        
        subgraph "Alignment"
            alignment["alignment.py - FFT and other aligners"]
            sklearn_transform["sklearn_transform.py - Pipeline components"]
        end
    end
    
    subgraph "Project Configuration"
        setupPy["setup.py - Installation and package metadata"]
        setupCfg["setup.cfg - Versioneer and build config"]
        pyprojectToml["pyproject.toml - Project metadata and tool config"]
        requirements["requirements.txt - Runtime dependencies"]
        requirements_dev["requirements-dev.txt - Development dependencies"]
        manifest["MANIFEST.in - Package file inclusion rules"]
        versioneerPy["versioneer.py - Versioneer script"]
    end
    
    setupPy --> init
    setupPy --> versioneerPy
    setupPy --> setupCfg
    setupPy --> pyprojectToml
    init --> ffsubsyncFile
    init --> version_py
    ffsubsyncFile --> subtitle_parsers
    ffsubsyncFile --> speech_transformers
    ffsubsyncFile --> alignment
    speech_transformers --> vad
    subtitle_parsers --> subtitle_transformers
    alignment --> sklearn_transform
```

Sources: [setup.py:23-61](), [ffsubsync/_version.py:1-5](), [setup.cfg:1-12](), [pyproject.toml:1-8]()

### Core Modules and Their Functions

The package contains several core modules, each responsible for a specific aspect of the subtitle synchronization process:

| Module | Description | Key Components |
|--------|-------------|----------------|
| `ffsubsync.py` | Main entry point and CLI handling | `main()` function, argument parsing |
| `subtitle_parsers.py` | Handles different subtitle formats | `GenericSubtitleParser`, format detection |
| `subtitle_transformers.py` | Transforms subtitle timing | `SubtitleScaler`, `SubtitleShifter` |
| `speech_transformers.py` | Extracts speech patterns | `VideoSpeechTransformer`, `SubtitleSpeechTransformer` |
| `vad.py` | Voice activity detection | Wrappers for WebRTC VAD, Auditok, Silero |
| `alignment.py` | Alignment algorithms | `FFTAligner`, `MaxScoreAligner` |
| `sklearn_transform.py` | Pipeline components | scikit-learn compatible transformers |
| `constants.py` | Configuration constants | Default values and settings |
| `_version.py` | Version information | Generated and managed by Versioneer |

Sources: [setup.py:23-61](), [ffsubsync/_version.py:1-5]()

## Installation Process

FFSubSync can be installed through various methods, with dependencies managed through requirements files.

### Installation Methods

```mermaid
flowchart TD
    subgraph "Installation Methods"
        pypi["pip install ffsubsync"]
        git["git clone + pip install -e ."]
    end
    
    subgraph "Dependencies"
        runtime["Runtime Dependencies"]
        dev["Development Dependencies"]
        optional_torch["Optional Torch Dependencies"]
    end
    
    subgraph "Runtime Dependencies"
        ffmpeg["ffmpeg-python: Video processing"]
        numpy["numpy: Numerical operations"]
        scipy["scipy: Signal processing & FFT"]
        srt["srt: Subtitle parsing"]
        webrtcvad["webrtcvad/auditok/silero: Voice detection"]
        tqdm["tqdm: Progress bars"]
        rich["rich: Terminal formatting"]
    end
    
    subgraph "Development Dependencies"
        pytest["pytest: Testing framework"]
        flake8["flake8: Code linting"]
        coverage["coverage: Test coverage"]
        twine["twine: Package distribution"]
        versioneer["versioneer: Version management"]
    end

    subgraph "Optional Torch Dependencies"
        torch["torch: For Silero/fused VAD backends"]
    end
    
    pypi --> runtime
    pypi --> optional_torch
    git --> runtime
    git --> dev
    git --> optional_torch
    
    runtime --> ffmpeg
    runtime --> numpy
    runtime --> scipy
    runtime --> srt
    runtime --> webrtcvad
    runtime --> tqdm
    runtime --> rich
    
    dev --> pytest
    dev --> flake8
    dev --> coverage
    dev --> twine
    dev --> versioneer

    optional_torch --> torch
    
    subgraph "Configuration Files"
        requirements["requirements.txt defines runtime dependencies"]
        requirements_dev["requirements-dev.txt defines development dependencies"]
        setupPy["setup.py defines optional dependencies"]
    end
    
    requirements --> runtime
    requirements_dev --> dev
    setupPy --> optional_torch
```

Sources: [setup.py:21-22](), [setup.py:35-39]()

### Standard Installation
For end users, the recommended installation method is via pip:

```bash
pip install ffsubsync
```

This installs the package and all required dependencies defined in `requirements.txt` [setup.py:35](). Optional dependencies, such as `torch` for certain VAD backends, can be installed using `pip install ffsubsync[torch]` [setup.py:36-39]().

### Development Installation
For development purposes, you can install the package in editable mode:

```bash
git clone https://github.com/smacke/ffsubsync.git
cd ffsubsync
pip install -e .
pip install -r requirements-dev.txt
```

This installs the package in development mode, allowing changes to the code to take effect immediately without reinstallation.

Sources: [setup.py:68-69]()

## Entry Points and Command Flow

FFSubSync provides multiple command-line entry points for ease of use, all invoking the same main functionality.

```mermaid
flowchart LR
    subgraph "Command-Line Interface"
        ffs["ffs command"]
        subsync["subsync command"]
        ffsubsync_cli["ffsubsync command"]
    end
    
    subgraph "setup.py Entry Points Configuration"
        entry_points["entry_points = {
            'console_scripts': [
                'ffs = ffsubsync:main',
                'subsync = ffsubsync:main',
                'ffsubsync = ffsubsync:main'
            ]
        }"]
    end
    
    subgraph "Package Entry Point"
        init["ffsubsync/__init__.py imports main"]
        main_func["ffsubsync.main() function"]
    end
    
    subgraph "Processing Pipeline"
        parseArgs["Parse command-line arguments"]
        validateInput["Validate input files"]
        createPipeline["Create processing pipeline"]
        processVideo["Process video/reference file"]
        processSubs["Process subtitle file"]
        align["Align subtitle timings"]
        writeOutput["Write synchronized subtitles"]
    end
    
    entry_points -.-> ffs
    entry_points -.-> subsync
    entry_points -.-> ffsubsync_cli
    
    ffs --> init
    subsync --> init
    ffsubsync_cli --> init
    
    init --> main_func
    main_func --> parseArgs
    parseArgs --> validateInput
    validateInput --> createPipeline
    createPipeline --> processVideo
    createPipeline --> processSubs
    processVideo --> align
    processSubs --> align
    align --> writeOutput
```

Sources: [setup.py:41-45]()

### Command Line Interfaces

The following CLI commands are defined in `setup.py` [setup.py:41-45]():

| Command | Function | Description |
|---------|----------|-------------|
| `ffs` | `ffsubsync:main` | Short alias command |
| `subsync` | `ffsubsync:main` | Alias focused on subtitle functionality |
| `ffsubsync` | `ffsubsync:main` | Full package name command |

All commands provide identical functionality and accept the same arguments. For details on command-line options, see [Command Line Interface](#3).

Sources: [setup.py:41-45]()

## Package Configuration and Metadata

FFSubSync uses `setuptools` for package configuration, with metadata defined in `setup.py` and `pyproject.toml`. `versioneer` is integrated for automatic version management.

| Configuration Item | Value | Description |
|--------------------|-------|-------------|
| Package Name | `ffsubsync` | The name used for pip installation [setup.py:24]() |
| Version Management | `versioneer` | Automatic version detection from Git tags [setup.py:6](), [setup.cfg:5]() |
| License | MIT | Open source license [setup.py:46]() |
| Python Support | 3.6-3.14 | Supported Python versions [setup.py:55-61]() |
| Dependencies | `requirements.txt` | Runtime dependencies [setup.py:35]() |
| Optional Dependencies | `torch` | For specific VAD backends [setup.py:36-39]() |
| Entry Points | `console_scripts` | CLI command definitions [setup.py:41-45]() |
| `pyproject.toml` | `dynamic` fields | Specifies fields managed dynamically by `setuptools` [pyproject.toml:3]() |

The package includes all non-Python files specified in `MANIFEST.in` [MANIFEST.in:1-3](), ensuring that configuration files and resources are properly included in distributions.

Sources: [setup.py:23-61](), [setup.cfg:1-12](), [pyproject.toml:1-8](), [MANIFEST.in:1-3]()

## Build and Distribution

The package can be built and distributed using standard Python packaging tools.

```bash
python setup.py sdist  # Create source distribution
twine upload dist/*    # Upload to PyPI
```

These commands create a source distribution package and upload it to the Python Package Index (PyPI), making it available for installation via pip. The `setup.py` script also integrates `versioneer` to ensure the correct version is embedded in the distribution [setup.py:10](), [setup.py:25]().

Sources: [setup.py:68-69](), [setup.py:10](), [setup.py:25]()

For information about build and deployment processes, see [Build and Deployment](#6.2).

## Version Management

The project uses `versioneer` for automated version management, ensuring that the package version is consistently derived from Git tags. This system handles `__version__` string generation, update checking, and provides scripts for version bumping. For details, see [Version Management](#6.1).

## Build and Deployment

The `Makefile` defines various targets for building, testing, and deploying the `ffsubsync` package and its associated artifacts, including Docker images. Release procedures are also documented. For details, see [Build and Deployment](#6.2).

## Desktop GUI Packaging

The `gui/` directory contains the necessary files and scripts for packaging the `ffsubsync` desktop GUI application using `PyInstaller`. This includes the `.spec` file, custom hooks, and platform-specific build scripts for macOS and Windows, creating the `ffsubsync_gui` entry point. For details, see [Desktop GUI Packaging](#6.3).

---

