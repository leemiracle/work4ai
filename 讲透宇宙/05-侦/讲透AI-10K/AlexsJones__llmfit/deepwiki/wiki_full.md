# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [version.txt](version.txt)

</details>



## Purpose and Scope

This page provides a comprehensive introduction to **llmfit**, a hardware-aware LLM model recommendation tool. It covers the tool's purpose, key features, high-level architecture, and its multi-component workspace structure. For installation instructions, see [Getting Started](). For detailed information about specific subsystems, see [Core Concepts]() and [Architecture & Implementation]().

---

## What is llmfit?

`llmfit` is a terminal-based tool that matches Large Language Model (LLM) specifications against your system's hardware capabilities. It detects available RAM, CPU cores, GPU type, and VRAM, then evaluates hundreds of pre-cataloged models across multiple dimensions (Quality, Speed, Fit, Context) to determine which models can run effectively on your system [README.md:22-26]().

The tool addresses a fundamental problem in local LLM deployment: determining which models will actually run on specific hardware without manual calculation or trial-and-error. It provides an interactive Terminal User Interface (TUI), a Command Line Interface (CLI), a Web Dashboard, and a Desktop application [README.md:113-150]().

**Sources:** [README.md:1-28](), [Cargo.toml:1-9]()

---

## Workspace Structure

The project is organized as a Rust workspace with multiple specialized components [Cargo.toml:1-4]():

| Component | Description | Primary Technology |
|-----------|-------------|--------------------|
| **`llmfit-core`** | Core library for hardware detection, model fitting, and scoring logic. | Rust |
| **`llmfit-tui`** | Interactive terminal user interface (the primary entry point). | Rust (`ratatui`, `crossterm`) |
| **`llmfit-desktop`** | Cross-platform desktop application using Tauri. | Rust/JS (`Tauri`) |
| **`llmfit-web`** | React-based web dashboard served by the `serve` command. | JavaScript (`React`, `Vite`) |
| **`llmfit-python`** | Python wrapper for distribution via PyPI. | Python (`hatchling`) |

**Sources:** [Cargo.toml:1-4](), [README.md:32-36](), [CHANGELOG.md:27-29]()

---

## Key Capabilities

| Capability | Description | Implementation |
|------------|-------------|----------------|
| **Hardware Detection** | Multi-platform profiling (CPU, RAM, GPU, VRAM). | `hardware.rs` using `sysinfo` and vendor tools like `nvidia-smi` [CHANGELOG.md:36-37](). |
| **GPU Support** | NVIDIA (CUDA), AMD (ROCm), Intel Arc (SYCL), Apple Silicon (Metal). | `hardware.rs` with multi-GPU and ROCm tabular parsing [CHANGELOG.md:37](). |
| **Model Database** | Hundreds of curated models with metadata. | `hf_models.json` embedded via `include_str!`. |
| **MoE Architecture** | Mixture-of-Experts support with expert offloading logic. | `fit.rs` distinguishes between active and total parameters [CHANGELOG.md:38-39](). |
| **Dynamic Quantization** | Automatic selection of best quantization level that fits. | `fit.rs` walks down quantization hierarchy. |
| **Provider Integration** | Check availability and pull models from local runtimes. | `providers.rs` (Ollama, MLX, llama.cpp, LM Studio, etc.) [CHANGELOG.md:53-54](). |
| **Community Data** | Real-world tok/s, TTFT, and VRAM data. | Integration with [localmaxxing.com](https://localmaxxing.com) via `b` key [README.md:20-28](). |

**Sources:** [README.md:20-31](), [CHANGELOG.md:25-46](), [llmfit-core/src/lib.rs:1-50]()

---

## High-Level Architecture

The following diagram maps the core system components to their corresponding code entities:

```mermaid
graph TB
    subgraph "Interfaces"
        tui["llmfit-tui<br/>tui_app.rs (App struct)<br/>tui_ui.rs (Rendering)"]
        cli["llmfit-core CLI<br/>main.rs (Cli struct)"]
        web["llmfit-web<br/>App.jsx<br/>ModelTable.jsx"]
        desktop["llmfit-desktop<br/>main.rs (Tauri Commands)"]
    end
    
    subgraph "Core Business Logic (llmfit-core)"
        hardware["hardware.rs<br/>SystemSpecs struct<br/>detect_system_specs()"]
        models["models.rs<br/>LlmModel struct<br/>ModelDatabase struct"]
        fit["fit.rs<br/>ModelFit struct<br/>analyze() method"]
        analysis["analysis.rs<br/>InstalledIndex<br/>build_model_fits()"]
        providers["providers.rs<br/>ModelProvider Trait<br/>OllamaProvider"]
        serve["serve_api.rs<br/>Axum Router<br/>serve_dashboard()"]
    end
    
    subgraph "Data & External"
        json_data["data/hf_models.json<br/>include_str! macro"]
        external_tools["nvidia-smi / rocm-smi<br/>system_profiler<br/>Ollama API"]
    end
    
    tui --> hardware
    tui --> fit
    cli --> fit
    web -->|REST API| serve
    desktop -->|Tauri Invoke| hardware
    
    fit --> hardware
    fit --> models
    analysis --> providers
    models --> json_data
    hardware --> external_tools
    providers --> external_tools
    serve --> fit
```

**Key Code Entities:**
- **`SystemSpecs`**: Hardware specification struct with fields for CPU, RAM, and `GpuInfo` [CHANGELOG.md:36-37]().
- **`ModelDatabase`**: Container for `LlmModel` instances loaded from embedded JSON.
- **`ModelFit`**: Result of analyzing a model against hardware, containing `RunMode` and `FitLevel` [CHANGELOG.md:34-35]().
- **`InstalledIndex`**: Consolidates model detection across multiple providers [CHANGELOG.md:25]().
- **`ModelProvider`**: Trait defining interaction with local runtimes like Ollama or MLX.

**Sources:** [CHANGELOG.md:25-46](), [Cargo.toml:1-4](), [README.md:121-146]()

---

## Recommendation Pipeline Data Flow

This diagram shows how a model recommendation request flows through the core logic:

```mermaid
graph TB
    start["User Invocation<br/>(TUI, CLI, or Web)"]
    
    hw_detect["hardware::SystemSpecs::detect()<br/>Returns SystemSpecs"]
    
    load_db["models::ModelDatabase::new()<br/>Deserialize hf_models.json"]
    
    subgraph "Analysis Loop (fit.rs & analysis.rs)"
        analyze["ModelFit::analyze(system, model)"]
        installed["analysis::InstalledIndex::new()<br/>Parallel detection"]
        quant_select["select_best_quantization()<br/>Walk Q8_0 → Q2_K"]
        run_mode["determine_run_mode()<br/>Gpu/MoeOffload/CpuOnly"]
        score_calc["calculate_scores()<br/>ScoreComponents"]
    end
    
    rank["rank_models_by_fit()<br/>Sort by FitLevel + Score"]
    
    output["Render Results<br/>(Table, JSON, or TUI)"]
    
    start --> hw_detect
    start --> load_db
    hw_detect --> analyze
    load_db --> analyze
    analyze --> installed
    installed --> quant_select
    quant_select --> run_mode
    run_mode --> score_calc
    score_calc --> rank
    rank --> output
```

**Key Functions:**
- **`SystemSpecs::detect()`**: Probes system for CPU, RAM, and GPU info using platform-specific tools.
- **`InstalledIndex::new()`**: Parallelized provider detection using `thread::scope` [CHANGELOG.md:46]().
- **`ModelFit::analyze()`**: Core evaluation function that returns a `ModelFit` struct for a model-hardware pair.
- **`rank_models_by_fit()`**: Implementation of the sorting algorithm that prioritizes runnable models.

**Sources:** [CHANGELOG.md:25-46](), [README.md:121-146]()

---

## Scoring and Fit Classification

`llmfit` uses a classification system to describe how well a model fits:

| FitLevel | Description |
|----------|-------------|
| **Perfect** | Fits entirely in VRAM with significant headroom [CHANGELOG.md:40](). |
| **Good** | Fits in VRAM or CPU-only with headroom [CHANGELOG.md:34-35](). |
| **Marginal** | Tight VRAM fit or CPU-only inference with low headroom. |
| **TooTight** | Model exceeds total available system memory (VRAM + RAM). |

The composite score includes a multi-dimensional analysis:
- **Quality**: Based on parameters and MoE active-param counts [CHANGELOG.md:38-39]().
- **Speed**: Estimated tok/s based on hardware and quantization.
- **Fit**: Smooth curve based on memory headroom [CHANGELOG.md:38-40]().
- **Recency**: Bonus for newer model releases [CHANGELOG.md:38-39]().

**Sources:** [CHANGELOG.md:34-40](), [README.md:121-146]()

---

## Next Steps

- **[Getting Started]()**: Installation and basic usage.
- **[Core Concepts]()**: Deep dive into hardware detection and scoring logic.
- **[User Interfaces]()**: Detailed documentation for TUI, CLI, and Web Dashboard.
- **[Architecture & Implementation]()**: Technical breakdown of the codebase and modules.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [index.html](index.html)
- [install.sh](install.sh)

</details>



This section guides you through installing `llmfit` and running it for the first time. It covers installation prerequisites, available installation methods, initial setup verification, and an overview of the primary usage modes (TUI and CLI). For detailed installation instructions, see [Installation](#2.1). For comprehensive usage examples and workflows, see [Quick Start Guide](#2.2).

## Prerequisites

`llmfit` is a self-contained binary with no runtime dependencies. However, to take full advantage of hardware detection and acceleration, certain system utilities are used to probe GPU capabilities:

| Platform | Required | Optional (for GPU detection) |
|----------|----------|------------------------------|
| **Linux** | None | `nvidia-smi` (NVIDIA), `rocm-smi` (AMD), `lspci` (Intel Arc) |
| **macOS** | None | `system_profiler` (Apple Silicon/Metal) |
| **Windows** | None | `nvidia-smi` (NVIDIA), WMI (AMD APU/Integrated) |

All CPU and RAM detection uses the embedded `sysinfo` crate and requires no external tools.

**Sources:** [README.md:23-25](), [README.md:292-306]()

## Installation Methods Overview

`llmfit` provides several installation methods suited for different environments:

```mermaid
graph TB
    User["User"]
    
    subgraph "Installation Methods"
        QuickInstall["Quick Install Script<br/>install.sh"]
        Homebrew["Homebrew Tap<br/>brew install llmfit"]
        Scoop["Scoop (Windows)<br/>scoop install llmfit"]
        Cargo["Cargo Install<br/>cargo install llmfit"]
        Source["Build from Source<br/>git clone + cargo build"]
        Python["Python Package<br/>uv tool install llmfit"]
    end
    
    subgraph "Artifact Sources"
        GHReleases["GitHub Releases<br/>Pre-compiled binaries"]
        CratesIO["crates.io<br/>Rust package registry"]
        GitRepo["GitHub Repository<br/>Source code"]
        PyPI["PyPI<br/>Python Package Index"]
    end
    
    subgraph "Build Pipeline"
        CI["GitHub Actions<br/>ci.yml"]
        CompileTime["Compile-time Embedding<br/>include_str! macro"]
    end
    
    subgraph "Installation Targets"
        UsrLocalBin["/usr/local/bin/llmfit"]
        LocalBin["~/.local/bin/llmfit"]
        CargoDir["~/.cargo/bin/llmfit"]
        TargetDir["./target/release/llmfit"]
        PythonEnv["Python Site-Packages"]
    end
    
    subgraph "Embedded Data"
        ModelJSON["llmfit-core/data/hf_models.json"]
    end
    
    User --> QuickInstall
    User --> Homebrew
    User --> Scoop
    User --> Cargo
    User --> Source
    User --> Python
    
    QuickInstall --> GHReleases
    Homebrew --> GHReleases
    Scoop --> GHReleases
    Cargo --> CratesIO
    Source --> GitRepo
    Python --> PyPI
    
    GHReleases --> UsrLocalBin
    GHReleases --> LocalBin
    CratesIO --> CargoDir
    GitRepo --> TargetDir
    PyPI --> PythonEnv
    
    CI --> GHReleases
    CI --> CratesIO
    CI --> PyPI
    
    Source --> CompileTime
    Cargo --> CompileTime
    CompileTime --> ModelJSON
    
    UsrLocalBin -.->|"contains"| ModelJSON
    LocalBin -.->|"contains"| ModelJSON
    CargoDir -.->|"contains"| ModelJSON
    TargetDir -.->|"contains"| ModelJSON
```

| Method | Install Time | Best For | Details |
|--------|--------------|----------|---------|
| **Quick Install** | ~5 seconds | Linux/macOS users | `curl -fsSL https://llmfit.axjns.dev/install.sh \| sh` |
| **Homebrew** | ~10 seconds | macOS/Linux | `brew install llmfit` |
| **Scoop** | ~10 seconds | Windows | `scoop install llmfit` |
| **Python (uv/pip)** | ~10 seconds | Data Scientists | `uv tool install llmfit` |
| **Cargo** | ~2 minutes | Rust Developers | `cargo install llmfit` |
| **Docker** | ~1 minute | Containerized envs | `docker run ghcr.io/alexsjones/llmfit` |

**Sources:** [README.md:41-101](), [install.sh:1-10](), [flake.nix:16-35]()

## First Run Workflow

On execution, `llmfit` initializes by detecting hardware and loading its embedded model database.

```mermaid
sequenceDiagram
    participant User
    participant Main as "llmfit-core/src/main.rs"
    participant Hardware as "llmfit-core/src/hardware.rs"
    participant Models as "llmfit-core/src/models.rs"
    participant TUI as "llmfit-tui/src/tui_app.rs"
    
    User->>Main: "llmfit"
    
    Main->>Hardware: "SystemSpecs::detect()"
    activate Hardware
    Hardware->>Hardware: "Probing CPU/RAM (sysinfo)"
    Hardware->>Hardware: "Probing GPU (nvidia-smi/rocm-smi/etc)"
    Hardware-->>Main: "SystemSpecs struct"
    deactivate Hardware
    
    Main->>Models: "ModelDatabase::new()"
    activate Models
    Note over Models: Loads hf_models.json via include_str!
    Models-->>Main: "ModelDatabase instance"
    deactivate Models
    
    Main->>TUI: "App::new(specs, db)"
    TUI-->>User: "Display Interactive TUI"
```

**Key Code Entities:**
- **Hardware Detection:** `SystemSpecs::detect()` in `llmfit-core/src/hardware.rs` probes system resources.
- **Model Database:** `ModelDatabase` in `llmfit-core/src/models.rs` manages the catalog of models embedded at compile time via `include_str!`.
- **TUI Entry:** `App::new()` in `llmfit-tui/src/tui_app.rs` initializes the interactive state machine.

**Sources:** [README.md:113-122](), [README.md:217-227](), [install.sh:52-69]()

## Verification

Verify your installation and hardware detection with the following commands:

```bash
# Check version
llmfit --version

# Display detected system hardware
llmfit system

# Run a quick recommendation in CLI mode
llmfit recommend --use-case coding
```

### Expected System Output
The `system` command provides a summary of the resources `llmfit` will use for fitting:
```text
System Specifications:
  CPU: 12 cores
  Total RAM: 32.0 GB
  GPU: NVIDIA GeForce RTX 4080
  VRAM: 16.0 GB
  Backend: CUDA
```

**Sources:** [README.md:113-122](), [README.md:167-186]()

## Usage Modes

`llmfit` provides two distinct interfaces optimized for different workflows:

### Terminal User Interface (TUI)
The default mode. Provides an interactive, scrollable table with real-time filtering (`f`), search (`/`), and hardware simulation (`S`). It is ideal for exploring models and performing "what-if" scenarios.

- **Launch:** `llmfit`
- **Navigation:** Vim-like keys (`j`, `k`, `g`, `G`) or arrow keys.
- **Features:** Download manager (`D`), Plan mode (`p`), and Community Leaderboard (`b`).

### Command Line Interface (CLI)
Activated via subcommands. It is designed for automation, scripting, and quick lookups.

- **Subcommands:** `fit`, `recommend`, `list`, `system`, `info`, `serve`, `bench`.
- **Output:** Supports human-readable tables or machine-readable JSON via the `--json` flag.

```mermaid
graph LR
    subgraph "User Interface Selection"
        Input["llmfit command"]
        CheckArgs{"Has Subcommand?"}
        
        TUI["TUI Mode<br/>(Interactive)"]
        CLI["CLI Mode<br/>(Subcommands/Flags)"]
        
        Input --> CheckArgs
        CheckArgs -- No --> TUI
        CheckArgs -- Yes --> CLI
    end
    
    subgraph "Core Logic"
        Fit["llmfit-core/src/fit.rs<br/>(Scoring & Fitting)"]
        Prov["llmfit-core/src/providers.rs<br/>(Ollama/MLX/llama.cpp)"]
    end
    
    TUI --> Fit
    CLI --> Fit
    TUI --> Prov
```

**Sources:** [README.md:113-146](), [README.md:167-186]()

## Next Steps

- For detailed installation guides, see [Installation](#2.1).
- For usage examples and common workflows, see [Quick Start Guide](#2.2).
- To understand how models are scored, see [Fit Analysis & Scoring](#3.3).

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [index.html](index.html)
- [install.sh](install.sh)
- [llmfit-python/LICENSE](llmfit-python/LICENSE)
- [llmfit-python/Makefile](llmfit-python/Makefile)
- [llmfit-python/hatch_build.py](llmfit-python/hatch_build.py)
- [llmfit-python/pyproject.toml](llmfit-python/pyproject.toml)
- [llmfit-python/src/llmfit/__init__.py](llmfit-python/src/llmfit/__init__.py)
- [llmfit-python/src/llmfit/__main__.py](llmfit-python/src/llmfit/__main__.py)
- [llmfit-python/tests/test_llmfit.py](llmfit-python/tests/test_llmfit.py)

</details>



This document provides detailed instructions for installing `llmfit` on your system. It covers all supported installation methods, including the quick install script, Homebrew, Cargo, Python (PyPI), and building from source.

---

## Installation Methods Overview

llmfit provides several installation methods to suit different environments and user preferences:

| Method | Use Case | Platforms | Requires |
|--------|----------|-----------|----------|
| **Quick Install Script** | Fastest for end users | Linux, macOS | `curl`, `tar` |
| **Homebrew** | macOS/Linux package management | macOS, Linux | `brew` |
| **Cargo Install** | Rust developers | All platforms | Rust toolchain |
| **pip (llmfit-python)** | Python environments | Linux, macOS, Windows | `pip` / `uv` |
| **Nix** | Reproducible environments | Linux, macOS | `nix` |
| **Build from Source** | Development, custom builds | All platforms | Rust toolchain, `git` |

---

## Installation Flow Architecture

The following diagrams illustrate how various installation methods map to the underlying code entities and distribution channels.

**Installation & Artifact Data Flow**

```mermaid
graph TD
    subgraph "Distribution_Channels"
        GH["GitHub Releases"]
        PyPI["PyPI (llmfit-python)"]
        Crates["crates.io"]
        NixRegistry["Nix Flake"]
    end

    subgraph "Installation_Methods"
        Script["install.sh"]
        Pip["pip install llmfit"]
        Cargo["cargo install llmfit"]
        NixRun["nix run ."]
    end

    subgraph "Code_Entities"
        Bin["llmfit (Binary)"]
        Hatch["hatch_build.py"]
        Flake["flake.nix"]
    end

    GH -->|Downloads| Script
    PyPI -->|Downloads| Pip
    Crates -->|Downloads| Cargo
    NixRegistry -->|Evaluates| NixRun

    Script --> Bin
    Pip --> Hatch
    Hatch -->|Injects| Bin
    NixRun --> Flake
    Flake -->|Builds| Bin

    Bin -->|Detects| SystemSpecs["SystemSpecs (hardware.rs)"]
```

Sources: [install.sh:12-13](), [llmfit-python/hatch_build.py:4-15](), [flake.nix:16-35]()

**Python Package Binary Resolution**

This diagram shows how the `llmfit-python` package locates and executes the underlying Rust engine.

```mermaid
graph TD
    subgraph "llmfit-python"
        Entry["__main__.py:main"]
        Finder["__init__.py:find_llmfit_bin"]
        HatchHook["hatch_build.py:LlmfitBinaryBuildHook"]
    end

    subgraph "System_Environment"
        SysPath["sysconfig.get_path('scripts')"]
        BinFile["llmfit / llmfit.exe"]
    end

    HatchHook -->|Installs to| SysPath
    Entry --> Finder
    Finder -->|Probes| SysPath
    SysPath -->|Contains| BinFile
    Entry -->|os.execv / subprocess.run| BinFile
```

Sources: [llmfit-python/src/llmfit/__init__.py:27-33](), [llmfit-python/src/llmfit/__main__.py:9-22](), [llmfit-python/hatch_build.py:76-80]()

---

## Quick Install Script

The [install.sh]() script is the recommended method for most users on Unix-like systems. It automatically detects your platform and downloads the correct binary.

### Usage
```bash
# Standard install to /usr/local/bin (requires sudo if not writable)
curl -fsSL https://raw.githubusercontent.com/AlexsJones/llmfit/main/install.sh | sh

# Local install to ~/.local/bin (no sudo)
curl -fsSL https://raw.githubusercontent.com/AlexsJones/llmfit/main/install.sh | sh -s -- --local
```

### Implementation Details
- **Platform Detection**: The script uses `uname -s` and `uname -m` to determine the target architecture and OS [install.sh:52-69]().
- **Checksum Verification**: It attempts to download a `.sha256` file and verify the asset integrity using `sha256sum` or `shasum` [install.sh:90-109]().
- **Binary Placement**: It attempts to install to `/usr/local/bin` by default, falling back to `~/.local/bin` if permissions are insufficient or if the `--local` flag is provided [install.sh:134-169]().

Sources: [install.sh:1-195]()

---

## Python Package (llmfit-python)

The `llmfit` package on PyPI is a wrapper that bundles the compiled Rust binary. This is ideal for users who want to use `llmfit` within a Python virtual environment.

### Usage
```bash
pip install llmfit
# or using uv
uv tool install llmfit
```

### Implementation Details
The Python package uses custom `hatchling` build hooks defined in [llmfit-python/hatch_build.py]().
- **Binary Injection**: The `LlmfitBinaryBuildHook` class [llmfit-python/hatch_build.py:76]() locates the appropriate Rust binary for the target platform and injects it into the wheel's `shared_scripts`.
- **Platform Tags**: It supports specific wheel tags like `manylinux_2_17_x86_64`, `macosx_11_0_arm64`, and `win_amd64` [llmfit-python/hatch_build.py:41-51]().
- **Version Sync**: The `LlmfitMetadataHook` [llmfit-python/hatch_build.py:54]() ensures the Python package version matches the Rust workspace version defined in `Cargo.toml` or the `LLMFIT_VERSION` environment variable.
- **Execution**: When running `python -m llmfit`, the package uses `os.execv` (Unix) or `subprocess.run` (Windows) to hand off execution to the bundled binary [llmfit-python/src/llmfit/__main__.py:13-22]().

Sources: [llmfit-python/hatch_build.py:1-168](), [llmfit-python/pyproject.toml:21-30](), [llmfit-python/src/llmfit/__init__.py:27-34](), [llmfit-python/src/llmfit/__main__.py:1-26]()

---

## Cargo Install

If you have the Rust toolchain installed, you can install directly from source via `cargo`.

### Usage
```bash
cargo install llmfit
```
This will compile the `llmfit` binary (which includes the TUI and CLI) and place it in your `~/.cargo/bin` directory.

---

## Nix Installation

The project includes a [flake.nix]() for users of the Nix package manager, providing a reproducible build environment.

### Usage
```bash
# Run without installing
nix run github:AlexsJones/llmfit

# Enter a development shell with all dependencies
nix develop
```

### Implementation
The flake defines a default package using `pkgs.rustPlatform.buildRustPackage` [flake.nix:16](). It specifically targets the `llmfit` package within the workspace and includes the `Cargo.lock` for reproducibility [flake.nix:22-25]().

Sources: [flake.nix:1-47]()

---

## Building from Source

For development or platforms not covered by pre-built binaries, you can build manually.

### Prerequisites
- Rust 1.75+
- (Optional) Node.js & NPM (if building the web dashboard)

### Build Steps
```bash
git clone https://github.com/AlexsJones/llmfit.git
cd llmfit
cargo build --release
```
The resulting binary will be located at `target/release/llmfit`. For the Python package, you can run `make build` in the root and then install the local version.

### Platform-Specific Notes

| Platform | Notes |
|----------|-------|
| **Linux** | The `install.sh` script defaults to `unknown-linux-musl` for maximum portability [install.sh:57](). |
| **macOS** | Supports both Intel (`x86_64`) and Apple Silicon (`aarch64`) [install.sh:63-64](). |
| **Windows** | Supported via `pip install`. The binary is named `llmfit.exe` and located via `sysconfig` [llmfit-python/src/llmfit/__init__.py:29-30](). |

---

## Verification

After installation, verify the setup by running the `system` command to ensure hardware detection is functioning correctly:

```bash
llmfit system
```

This triggers the hardware detection logic to probe your CPU, RAM, and GPU capabilities. You can also verify the version via:

```bash
llmfit --version
```

Sources: [install.sh:191](), [llmfit-python/hatch_build.py:132-140]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfit-tui/src/main.rs](llmfit-tui/src/main.rs)

</details>



This guide provides basic usage examples for both CLI and TUI modes of `llmfit`, demonstrating common workflows to get you productive immediately after installation.

## Overview

`llmfit` operates in two primary modes:

- **TUI (Terminal User Interface)**: The default interactive mode for exploring the model catalog, simulating hardware, and managing downloads.
- **CLI (Command Line Interface)**: A classic terminal interface for one-shot commands, scripting, and integration with LLM agents via JSON output.

Both modes utilize the core analysis engine defined in `llmfit-core` to match your system hardware against the embedded model database.

```mermaid
graph LR
    User["User executes llmfit"]
    Main["llmfit-tui/src/main.rs<br/>main()"]
    Args["Clap argument parsing"]
    
    User --> Main
    Main --> Args
    
    Args -->|"No args"| TUI["tui_app::run()"]
    Args -->|"--cli flag"| CLI["display::print_table()"]
    Args -->|"Subcommand"| CLI
    
    TUI --> Hardware["hardware::detect_system()"]
    CLI --> Hardware
    
    Hardware --> Models["models::ModelDatabase::load()"]
    Models --> Fit["fit::ModelFit::analyze()"]
    
    Fit -->|TUI| Render["tui_ui::ui()"]
    Fit -->|CLI| Output["Table or JSON output"]
```
**Figure 1: Execution flow from command invocation to interface selection**

Sources: [llmfit-tui/src/main.rs:91-179](), [llmfit-tui/src/main.rs:181-228](), [README.md:113-146]()

---

## TUI Mode Quick Start

### Launching the TUI

To launch the interactive interface, simply run:

```sh
llmfit
```

The TUI displays your detected system specifications (CPU, RAM, GPU, VRAM) at the top and a scrollable table of models ranked by their composite fit score. This view is powered by the `tui_app::App` state machine and the `tui_ui::ui` rendering pipeline.

### TUI Layout

```mermaid
graph TB
    subgraph TUI_Layout["TUI Screen Layout (tui_ui.rs)"]
        Header["Header Block<br/>SystemSpecs display<br/>CPU, RAM, GPU, VRAM, Backend"]
        FilterBar["Filter Bar<br/>Active filters: fit level, providers, search query"]
        Table["Model Table<br/>Columns: Score, Model, Params, Quant, Run Mode, Fit, Tok/s, Memory, Use Case"]
        Footer["Footer Bar<br/>Keyboard shortcuts help"]
        Detail["Detail Panel (when toggled)<br/>Full model specs and metadata"]
    end
    
    Header --> FilterBar
    FilterBar --> Table
    Table --> Footer
    Table -.->|"Enter key"| Detail
```
**Figure 2: TUI screen regions and their functional roles**

Sources: [llmfit-tui/src/main.rs:10-12](), [README.md:121-145]()

### Essential TUI Shortcuts

| Key | Action |
|-----|--------|
| `↑` / `↓` or `j` / `k` | Navigate model list |
| `/` | Enter search mode (filters by name, provider, or use-case) |
| `f` | Cycle fit filter (All → Runnable → Perfect → Good → Marginal) |
| `s` | Cycle sort column (Score, Params, Mem%, Ctx, Date, Use Case) |
| `S` | Open **Hardware Simulation** popup (override RAM/VRAM/CPU) |
| `p` | Open **Plan Mode** (hardware upgrade path for selected model) |
| `D` | Open **Download Manager** (manage downloads and view history) |
| `b` | Open **Community Leaderboard** (real-world performance data) |
| `Enter` | Toggle expanded detail view for the selected model |
| `q` | Quit |

Sources: [README.md:123-146](), [llmfit-tui/src/main.rs:116-179]()

---

## CLI Mode Quick Start

### System Detection
View detected hardware specifications. This command utilizes `SystemSpecs` from `llmfit-core::hardware`.

```sh
llmfit system
llmfit system --json
```

Sources: [llmfit-tui/src/main.rs:183-205](), [README.md:95-102]()

### Model Recommendations
Find the best models for your current hardware. The `recommend` subcommand is designed for programmatic use and agent integration.

```sh
# Top 5 models for your system
llmfit recommend --limit 5

# Find coding models that fit perfectly
llmfit recommend --use-case coding --perfect
```

Sources: [llmfit-tui/src/main.rs:227-228](), [README.md:98-102]()

### Fitting and Planning
Use the `fit` command for a classic CLI table output, or `plan` to estimate hardware requirements for specific targets.

```sh
# Classic table view of runnable models
llmfit fit --cli

# Plan hardware for a specific model using ModelSelector resolution
llmfit plan "llama3:70b" --target-tps 15
```

Sources: [llmfit-tui/src/main.rs:21-24](), [llmfit-tui/src/main.rs:135-141]()

---

## Data Flow: From Detection to Recommendation

This diagram illustrates how `llmfit` bridges the gap between physical hardware and logical model requirements using the `ModelFit` analysis engine.

```mermaid
graph TB
    Invoke["User invokes llmfit"]
    
    Invoke --> DetectHW["hardware::SystemSpecs::detect_system()<br/>Probes CPU, RAM, GPU"]
    
    DetectHW --> LoadDB["ModelDatabase::load()<br/>Includes hf_models.json"]
    
    LoadDB --> ApplyFilters["Apply filters:<br/>use_case, provider, search query"]
    
    ApplyFilters --> ForEach["For each model:<br/>ModelFit::analyze(system, model)"]
    
    ForEach --> SelectMode["Select RunMode:<br/>Gpu, CpuOffload, MoeOffload, etc."]
    
    SelectMode --> DynQuant["Dynamic quantization selection:<br/>Quantization enum walk-down"]
    
    DynQuant --> Score["Calculate ScoreComponents:<br/>Quality, Speed, Fit, Context"]
    
    Score --> Composite["Weighted composite score"]
    
    Composite --> Rank["fit::rank_models_by_fit()"]
    
    Rank --> CLI_Output["CLI: display::print_table()"]
    Rank --> TUI_Output["TUI: tui_ui::ui()"]
```
**Figure 3: Technical data flow through core modules**

Sources: [llmfit-tui/src/main.rs:20-24](), [llmfit-tui/src/main.rs:40-79](), [README.md:22-31]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODELS.md](MODELS.md)
- [data/hf_models.json](data/hf_models.json)
- [llmfit-core/data/hf_models.json](llmfit-core/data/hf_models.json)
- [llmfit-core/src/fit.rs](llmfit-core/src/fit.rs)
- [llmfit-core/src/hardware.rs](llmfit-core/src/hardware.rs)
- [llmfit-core/src/plan.rs](llmfit-core/src/plan.rs)

</details>



This page explains the fundamental concepts behind llmfit's operation: how it detects hardware capabilities, represents LLM models, analyzes compatibility, and scores recommendations. These concepts form the foundation for understanding how llmfit bridges the gap between hardware specifications and model selection.

For detailed implementation specifics, see [Architecture & Implementation](#5). For user-facing interfaces, see [User Interfaces](#4).

---

## Overview

llmfit operates on three core abstractions that work together to produce hardware-aware model recommendations:

1. **Hardware Abstraction** - System capabilities represented as `SystemSpecs` [[llmfit-core/src/hardware.rs:43-64]()]
2. **Model Representation** - LLM metadata and requirements represented as `LlmModel` [[llmfit-core/src/models.rs:1-125]()]
3. **Fit Analysis** - Compatibility scoring represented as `ModelFit` [[llmfit-core/src/fit.rs:202-211]()]

The tool evaluates every model in its database against detected hardware, producing a multi-dimensional score that reflects quality, speed, memory fit, and context capability.

**Sources:** [llmfit-core/src/hardware.rs:43-64](), [llmfit-core/src/fit.rs:188-211]()

---

## The Recommendation Pipeline

```mermaid
graph TB
    subgraph "Input Layer"
        HW["SystemSpecs::detect()<br/>(hardware.rs)"]
        DB["ModelDatabase::load()<br/>(models.rs)"]
    end
    
    subgraph "Analysis Engine"
        Analyze["ModelFit::analyze()"]
        SelectMode["RunMode Selection<br/>GPU/MoE/CpuOffload/CpuOnly"]
        SelectQuant["best_quant_for_budget()"]
        Score["compute_scores()"]
    end
    
    subgraph "Output Layer"
        MF["ModelFit<br/>struct"]
        Rank["rank_models_by_fit()"]
        Results["Ranked Vec&lt;ModelFit&gt;"]
    end
    
    HW --> Analyze
    DB --> Analyze
    
    Analyze --> SelectMode
    SelectMode --> SelectQuant
    SelectQuant --> Score
    
    Score --> MF
    MF --> Rank
    Rank --> Results
    
    SelectMode -.->|"RunMode enum<br/>fit.rs:180-186"| MF
    Score -.->|"ScoreComponents<br/>fit.rs:190-199"| MF
    MF -.->|"FitLevel enum<br/>fit.rs:170-175"| MF
```

**The Recommendation Pipeline**

The pipeline flows from hardware detection and model loading through analysis to produce ranked recommendations. The `ModelFit::analyze()` function is the central orchestrator that determines execution modes, selects optimal quantization, and computes multi-dimensional scores.

**Sources:** [llmfit-core/src/fit.rs:54-178](), [llmfit-core/src/hardware.rs:67-133]()

---

## Hardware Abstraction

Hardware capabilities are captured in the `SystemSpecs` struct, which provides a normalized view across different platforms and GPU vendors.

### SystemSpecs Structure

```mermaid
classDiagram
    class SystemSpecs {
        +total_ram_gb: f64
        +available_ram_gb: f64
        +total_cpu_cores: usize
        +gpu_name: Option~String~
        +gpu_vram_gb: Option~f64~
        +total_gpu_vram_gb: Option~f64~
        +has_gpu: bool
        +unified_memory: bool
        +backend: GpuBackend
        +gpus: Vec~GpuInfo~
    }
    
    class GpuBackend {
        <<enumeration>>
        Cuda
        Metal
        Rocm
        Vulkan
        Sycl
        CpuArm
        CpuX86
    }
    
    SystemSpecs --> GpuBackend
```

**SystemSpecs Data Structure**

| Field | Purpose |
|-------|---------|
| `total_ram_gb` / `available_ram_gb` | System RAM capacity and currently available memory [[llmfit-core/src/hardware.rs:44-45]()] |
| `total_cpu_cores` | Physical + logical core count for threading estimates [[llmfit-core/src/hardware.rs:46]()] |
| `gpu_name` / `gpu_vram_gb` | Primary GPU identification and dedicated VRAM [[llmfit-core/src/hardware.rs:49-54]()] |
| `total_gpu_vram_gb` | Aggregated VRAM for multi-GPU setups [[llmfit-core/src/hardware.rs:53]()] |
| `unified_memory` | True for Apple Silicon or AMD APUs [[llmfit-core/src/hardware.rs:56]()] |
| `backend` | Acceleration backend for speed estimation constants [[llmfit-core/src/hardware.rs:57]()] |

### Backend Detection

The `GpuBackend` enum determines speed estimation constants used in scoring [[llmfit-core/src/hardware.rs:5-30]()]. Detection happens via platform-specific tools:

- **NVIDIA CUDA** - Detected via `nvidia-smi` parsing or sysfs fallback [[llmfit-core/src/hardware.rs:142-149]()]
- **AMD ROCm/Vulkan** - Detected via `rocm-smi` or sysfs [[llmfit-core/src/hardware.rs:152-157]()]
- **Apple Metal** - Detected for Apple Silicon/macOS architectures [[llmfit-core/src/hardware.rs:110-111]()]
- **Windows WMI** - Fallback for general GPU detection on Windows catching hardware missed by vendor tools [[llmfit-core/src/hardware.rs:160-170]()]

For details, see [Hardware Detection](#3.1).

**Sources:** [llmfit-core/src/hardware.rs:5-30](), [llmfit-core/src/hardware.rs:67-122]()

---

## Model Representation

Models are represented by the `LlmModel` struct, which captures all metadata required for fit analysis and scoring. This data is primarily sourced from a compiled-in model database.

```mermaid
classDiagram
    class LlmModel {
        +name: String
        +provider: String
        +size: String
        +quantization: String
        +min_ram_gb: f64
        +recommended_ram_gb: f64
        +context_length: u32
        +use_case: UseCase
        +is_moe: bool
        +num_experts: Option~u32~
        +active_experts: Option~u32~
        +params_b() f64
        +best_quant_for_budget() Option
        +moe_active_vram_gb() Option~f64~
    }
    
    class ModelDatabase {
        +models: Vec~LlmModel~
        +load() Result~Self~
    }
    
    ModelDatabase o-- LlmModel
```

**Model Data Structures**

### Key Characteristics

- **Schema**: Models include parameters like `parameter_count`, `context_length`, and `architecture` [[llmfit-core/data/hf_models.json:1-28]()].
- **MoE (Mixture-of-Experts) Support**: MoE models have special handling because only a subset of experts is active per token. `llmfit` calculates both total and active parameter memory footprints to determine if expert offloading is viable [[llmfit-core/src/models.rs:175-216]()].
- **Quantization**: Most estimates default to `Q4_K_M` (0.5 bytes per parameter) [[MODELS.md:3]()].

For details, see [Model Database](#3.2).

**Sources:** [llmfit-core/src/models.rs:1-125](), [llmfit-core/data/hf_models.json:1-113](), [MODELS.md:1-102]()

---

## Fit Analysis Engine

The `ModelFit` struct encapsulates the analysis result for a single model on the detected hardware.

### Execution Path Selection

The analysis first determines which execution path (`RunMode`) is viable:

1. **GPU Path** [[llmfit-core/src/fit.rs:181]()] - Model fits in dedicated VRAM.
2. **MoE Offload Path** [[llmfit-core/src/fit.rs:182]()] - Active experts in VRAM, inactive in RAM.
3. **CPU+GPU Offload** [[llmfit-core/src/fit.rs:183]()] - VRAM insufficient, spills to system RAM.
4. **CPU-Only Path** [[llmfit-core/src/fit.rs:184]()] - Entirely in system RAM.
5. **Tensor Parallel** [[llmfit-core/src/fit.rs:185]()] - Distributed across multi-GPU or cluster nodes.

### Memory Fit Scoring

`score_fit()` evaluates memory headroom and classifies the fit level [[llmfit-core/src/fit.rs:212-249]()]:

| FitLevel | Description |
|----------|-------------|
| `Perfect` | Recommended memory met on GPU [[llmfit-core/src/fit.rs:171]()] |
| `Good` | Fits with headroom (GPU tight, or CPU comfortable) [[llmfit-core/src/fit.rs:172]()] |
| `Marginal` | Minimum memory met but tight [[llmfit-core/src/fit.rs:173]()] |
| `TooTight` | Does not fit in available memory [[llmfit-core/src/fit.rs:174]()] |

For details, see [Fit Analysis & Scoring](#3.3).

**Sources:** [llmfit-core/src/fit.rs:170-186](), [llmfit-core/src/fit.rs:212-249]()

---

## Multi-Dimensional Scoring

Models are scored across four dimensions (0-100 each), combined into a weighted composite score [[llmfit-core/src/fit.rs:190-200]()].

### Dimension Definitions

| Dimension | Key Factors |
|-----------|-------------|
| **Quality** | Model family reputation, parameter count, and quantization penalty [[llmfit-core/src/fit.rs:398-464]()] |
| **Speed** | Estimated tokens/sec normalized against target performance [[llmfit-core/src/fit.rs:467-474]()] |
| **Fit** | Memory utilization efficiency (closer to filling without exceeding is better) [[llmfit-core/src/fit.rs:477-495]()] |
| **Context** | Context window capability vs use-case targets [[llmfit-core/src/fit.rs:498-512]()] |

### Use-Case Specific Weighting

The `ScoringWeights` struct defines priorities per use case [[llmfit-core/src/fit.rs:70-90]()]. For example, **Reasoning** weights Quality highest (0.55), while **Chat** gives more weight to Speed (0.35) [[llmfit-core/src/fit.rs:81-86]()].

For details, see [Fit Analysis & Scoring](#3.3).

**Sources:** [llmfit-core/src/fit.rs:70-105](), [llmfit-core/src/fit.rs:377-527]()

---

## Run Modes & Memory Management

`llmfit` manages memory by estimating the footprint of model weights, KV cache, and runtime overhead.

- **KV Cache Sizing**: Uses a default estimation cap of 8,192 tokens to avoid overestimating memory for long-context models [[llmfit-core/src/fit.rs:4-8]()].
- **Efficiency Factors**: TPS and memory estimates are tuned via `CalcConfig`, including an efficiency factor (default 0.55) to account for hardware overhead [[llmfit-core/src/fit.rs:15-46]()].
- **Hardware Planning**: The tool provides `UpgradeDelta` suggestions to help users understand what hardware upgrades (RAM or VRAM) would enable better fit levels for specific models [[llmfit-core/src/plan.rs:81-88]()].

For details, see [Run Modes & Memory Management](#3.4).

**Sources:** [llmfit-core/src/fit.rs:4-67](), [llmfit-core/src/plan.rs:81-130]()

---

# Page: Hardware Detection

# Hardware Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfit-core/src/fit.rs](llmfit-core/src/fit.rs)
- [llmfit-core/src/hardware.rs](llmfit-core/src/hardware.rs)
- [llmfit-core/src/plan.rs](llmfit-core/src/plan.rs)

</details>



## Purpose and Scope

This page details the hardware detection subsystem in llmfit, which identifies CPU, RAM, GPU, and VRAM specifications across different platforms. The detection layer provides the `SystemSpecs` structure that drives model fitting analysis, speed estimation, and run mode selection.

The detection engine is designed to be cross-platform, supporting NVIDIA (CUDA), AMD (ROCm/Vulkan), Intel (SYCL/Arc), and Apple Silicon (Metal), with robust fallbacks for headless or driver-limited environments.

## Overview

Hardware detection is implemented in [llmfit-core/src/hardware.rs:1-122]() and centers around the `SystemSpecs` struct, which captures all relevant system characteristics:

```rust
pub struct SystemSpecs {
    pub total_ram_gb: f64,
    pub available_ram_gb: f64,
    pub total_cpu_cores: usize,
    pub cpu_name: String,
    pub has_gpu: bool,
    pub gpu_vram_gb: Option<f64>,
    pub total_gpu_vram_gb: Option<f64>,
    pub gpu_name: Option<String>,
    pub gpu_count: u32,
    pub unified_memory: bool,
    pub backend: GpuBackend,
    pub gpus: Vec<GpuInfo>,
    pub cluster_mode: bool,
    pub cluster_node_count: u32,
}
```
[llmfit-core/src/hardware.rs:42-64]()

The detection process is triggered via `SystemSpecs::detect()` [llmfit-core/src/hardware.rs:67-133](), which orchestrates CPU, RAM, and GPU detection. Unlike simpler tools, llmfit aggregates multiple GPUs and identifies Unified Memory Architectures (UMA) for both Apple Silicon and modern AMD APUs.

**Sources:** [llmfit-core/src/hardware.rs:42-133](), [README.md:121-122]()

## Detection Architecture

```mermaid
graph TB
    Entry["SystemSpecs::detect()"]
    SysInfo["sysinfo::System::new_all()"]
    
    Entry --> SysInfo
    SysInfo --> CPUDetect["detect_cpu_name()"]
    SysInfo --> RAMDetect["RAM Detection"]
    
    CPUDetect --> CoreCount["sys.cpus().len()"]
    
    RAMDetect --> TotalRAM["sys.total_memory()"]
    RAMDetect --> AvailRAM["sys.available_memory()"]
    
    AvailRAM --> CheckZero{"available == 0?"}
    CheckZero -->|Yes| Fallback["available_ram_fallback()"]
    CheckZero -->|No| Convert["Convert bytes to GB"]
    
    Convert --> GPUDetect["detect_all_gpus()"]
    
    GPUDetect --> NVIDIA["detect_nvidia_gpus()"]
    GPUDetect --> AMD["detect_amd_gpu_rocm_info() / detect_amd_gpu_sysfs_info()"]
    GPUDetect --> WMI["detect_gpu_windows_info()"]
    GPUDetect --> Apple["detect_apple_gpu_info()"]
    
    GPUDetect --> UnifiedCheck{"is_amd_unified_memory_apu()?"}
    UnifiedCheck -->|Yes| WinRAM["detect_windows_physical_total_ram_gb()"]
    
    GPUDetect --> Sort["Sort by VRAM Descending"]
    Sort --> Result["Populate SystemSpecs"]
```

**Sources:** [llmfit-core/src/hardware.rs:67-133](), [llmfit-core/src/hardware.rs:138-190]()

## GPU Backend Classification

The `GpuBackend` enum [llmfit-core/src/hardware.rs:5-15]() identifies the acceleration backend. Each backend has an associated speed constant used in tokens-per-second (TPS) calculations.

| Backend | Label | Detection Method | Speed Constant (k) |
|---------|-------|------------------|--------------------|
| `Cuda` | CUDA | `nvidia-smi` or sysfs | 220.0 |
| `Metal` | Metal | Apple Silicon detection | 160.0 |
| `Rocm` | ROCm | `rocm-smi` or sysfs | 180.0 |
| `Vulkan` | Vulkan | Windows WMI / AMD fallback | 150.0 |
| `Sycl` | SYCL | Intel Arc detection | 100.0 |
| `CpuArm` | CPU (ARM) | aarch64 architecture | 90.0 |
| `CpuX86` | CPU (x86) | Default for x86_64 | 70.0 |
| `Ascend` | NPU (Ascend) | Huawei NPU detection | 390.0 |

**Sources:** [llmfit-core/src/hardware.rs:5-30](), [llmfit-core/src/plan.rs:222-231]()

## Platform-Specific Detection

### NVIDIA Detection (CUDA)
llmfit first attempts to run `nvidia-smi` to query memory and names [llmfit-core/src/hardware.rs:434-469](). If the binary is missing (e.g., in some Docker containers), it falls back to reading `/sys/class/drm/` to identify NVIDIA devices via sysfs and uses `estimate_vram_from_name()` [llmfit-core/src/hardware.rs:480-517]().

### AMD Detection (ROCm & Unified Memory)
AMD detection uses `rocm-smi` [llmfit-core/src/hardware.rs:520-556](). A key feature is the detection of **AMD Unified Memory APUs** (e.g., Ryzen AI MAX series). For these chips, llmfit identifies them via `is_amd_unified_memory_apu(cpu_name)` and overrides the standard VRAM reporting with the total system RAM, as these devices share a single memory pool [llmfit-core/src/hardware.rs:182-187]().

### Windows WMI Detection
On Windows, llmfit uses WMI queries (`Win32_VideoController`) to detect GPUs that might be missed by vendor-specific tools [llmfit-core/src/hardware.rs:623-668](). It specifically handles the "32-bit AdapterRAM cap" (where WMI caps at 4GB) by querying `Win32_PhysicalMemory` to get the true SMBIOS-reported RAM capacity for APUs, bypassing BIOS UMA carveouts [llmfit-core/src/hardware.rs:177-181]().

### Apple Silicon (Metal)
Detected via `system_profiler SPDisplaysDataType` [llmfit-core/src/hardware.rs:586-621](). It identifies the chipset (e.g., M1, M2 Max) and sets `unified_memory: true`, treating the system RAM as the VRAM pool for fitting logic.

## Memory Detection & Fallbacks

On modern macOS versions where standard system calls for available memory may fail, llmfit implements a robust fallback chain [llmfit-core/src/hardware.rs:319-335]():
1. **Direct Query**: `sysinfo` available memory.
2. **Calculation**: `Total - Used`.
3. **Shell Fallback**: Parsing `vm_stat` on macOS to calculate `(free + inactive + purgeable) * page_size` [llmfit-core/src/hardware.rs:341-375]().
4. **Conservative**: 80% of total RAM.

## Hardware Overrides

Users can override detected hardware specs for simulation purposes. This is handled via CLI flags (e.g., `llmfit fit --ram-gb 64`) or the TUI "S" menu [README.md:141]().

| Flag | Target Field | Purpose |
|------|--------------|---------|
| `--ram-gb` | `total_ram_gb` | Simulate different system RAM |
| `--vram-gb` | `total_gpu_vram_gb` | Simulate different GPU capacity |
| `--cpu-cores` | `total_cpu_cores` | Test CPU-bound performance |

**Sources:** [llmfit-core/src/hardware.rs:205-220](), [README.md:141]()

## Code Entity Map

```mermaid
graph LR
    subgraph "Hardware Logic [llmfit-core/src/hardware.rs]"
        DS["SystemSpecs::detect()"]
        DAG["detect_all_gpus()"]
        EVN["estimate_vram_from_name()"]
        ARF["available_ram_fallback()"]
    end

    subgraph "Platform Probes"
        NV["detect_nvidia_gpus()"]
        AMD["detect_amd_gpu_rocm_info()"]
        WIN["detect_gpu_windows_info()"]
        APL["detect_apple_gpu_info()"]
    end

    subgraph "External Entities"
        SMI["nvidia-smi / rocm-smi"]
        WMI_CMD["Win32_VideoController / Win32_PhysicalMemory"]
        SYSFS["/sys/class/drm"]
        VMSTAT["vm_stat (macOS)"]
    end

    DS --> DAG
    DS --> ARF
    DAG --> NV
    DAG --> AMD
    DAG --> WIN
    DAG --> APL
    
    NV --> SMI
    NV --> SYSFS
    WIN --> WMI_CMD
    AMD --> SMI
    ARF --> VMSTAT
    
    EVN -.->|Used by| NV
    EVN -.->|Used by| WIN
```

**Sources:** [llmfit-core/src/hardware.rs:67-133](), [llmfit-core/src/hardware.rs:138-190](), [llmfit-core/src/hardware.rs:319-375](), [llmfit-core/src/hardware.rs:723-765]()

---

# Page: Model Database

# Model Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODELS.md](MODELS.md)
- [data/hf_models.json](data/hf_models.json)
- [llmfit-core/data/hf_models.json](llmfit-core/data/hf_models.json)
- [llmfit-core/src/models.rs](llmfit-core/src/models.rs)

</details>



## Purpose and Scope

The Model Database is a curated catalog of 106 Large Language Models (LLMs) from HuggingFace, embedded directly into the `llmfit` binary. This page describes the database schema, model metadata fields, organization structure, and how models are stored and queried at runtime.

For information about how this database is updated and maintained, see [Updating the Database](#7.2). For details on how models are scored and ranked based on hardware compatibility, see [Fit Analysis & Scoring](#3.3).

**Sources:** [llmfit-core/src/models.rs:1-307](), [data/hf_models.json:1-1582](), [MODELS.md:1-248]()

---

## Database Architecture

### Embedded JSON Storage

```mermaid
graph TB
    subgraph "Build Time"
        JSON["data/hf_models.json<br/>106 model entries"]
        Scraper["scripts/scrape_hf_models.py<br/>generates JSON"]
        Scraper --> JSON
    end
    
    subgraph "Compile Time"
        IncludeStr["include_str! macro<br/>llmfit-core/src/models.rs:230"]
        Binary["llmfit binary<br/>self-contained"]
        JSON --> IncludeStr
        IncludeStr --> Binary
    end
    
    subgraph "Runtime"
        Deserialize["serde_json::from_str<br/>llmfit-core/src/models.rs:238-239"]
        DB["ModelDatabase struct<br/>Vec of LlmModel"]
        Cache["hf_models_cache.json<br/>Merged via load_cache()"]
        Query["Query methods<br/>find_model, models_fitting_system"]
        
        Binary --> Deserialize
        Deserialize --> DB
        Cache -.->|Merged| DB
        DB --> Query
    end
    
    style DB stroke-width:3px
    style JSON stroke-width:2px
```

The database uses a compile-time embedding strategy via the `include_str!` macro at [llmfit-core/src/models.rs:230](). This makes llmfit completely self-contained—no external data files are required for core functionality. At runtime, the database is enhanced by a local cache in `~/.llmfit/hf_models_cache.json` which is merged during initialization at [llmfit-core/src/models.rs:238-262]().

**Sources:** [llmfit-core/src/models.rs:230-262](), [llmfit-core/src/update.rs:7-9](), [llmfit-core/src/update.rs:49-52]()

---

## Model Schema

### Core Data Structure

```mermaid
classDiagram
    class LlmModel {
        +String name
        +String provider
        +String parameter_count
        +Option~u64~ parameters_raw
        +f64 min_ram_gb
        +f64 recommended_ram_gb
        +Option~f64~ min_vram_gb
        +String quantization
        +ModelFormat format
        +u32 context_length
        +String use_case
        +Vec~Capability~ capabilities
        +bool is_moe
        +Option~u32~ num_experts
        +params_b() f64
        +estimate_memory_gb(quant, ctx) f64
        +best_quant_for_budget(budget_gb, ctx) Option
    }
    
    class ModelDatabase {
        -Vec~LlmModel~ models
        +new() Self
        +get_all_models() Vec~LlmModel~
        +find_model(query) Vec~LlmModel~
        +models_fitting_system(ram, has_gpu, vram) Vec~LlmModel~
    }
    
    class ModelFormat {
        <<enumeration>>
        Gguf
        Awq
        Gptq
        Mlx
        Safetensors
    }
    
    ModelDatabase o-- LlmModel
    LlmModel *-- ModelFormat
```

The `LlmModel` struct at [llmfit-core/src/models.rs:94-115]() represents a single model entry. Models are deserialized from the intermediate `HfModelEntry` struct at [llmfit-core/src/models.rs:207-228]() which matches the JSON schema.

**Sources:** [llmfit-core/src/models.rs:94-115](), [llmfit-core/src/models.rs:207-228](), [llmfit-core/src/models.rs:173-183]()

---

## Model Metadata Fields

### Field Reference Table

| Field | Type | Required | Purpose | Example |
|-------|------|----------|---------|---------|
| `name` | String | Yes | HuggingFace model identifier | `"meta-llama/Llama-3.1-8B"` |
| `provider` | String | Yes | Model creator/organization | `"Meta"`, `"Mistral AI"` |
| `parameter_count` | String | Yes | Human-readable param count | `"7.6B"`, `"1.1B"` |
| `parameters_raw` | Option\<u64\> | No | Exact parameter count | `7615616512` |
| `min_ram_gb` | f64 | Yes | Minimum RAM requirement | `4.3` |
| `min_vram_gb` | Option\<f64\> | No | Minimum GPU VRAM requirement | `3.9` |
| `quantization` | String | Yes | Default quantization level | `"Q4_K_M"`, `"mlx-4bit"` |
| `format` | ModelFormat | Yes | Weight format (GGUF, MLX, etc) | `gguf` |
| `context_length` | u32 | Yes | Maximum context window (tokens) | `131072` |
| `capabilities` | Vec\<Capability\> | No | Vision or Tool Use flags | `["vision"]` |
| `is_moe` | bool | No | Mixture-of-Experts architecture flag | `true` |

**Sources:** [llmfit-core/src/models.rs:94-115](), [data/hf_models.json:2-17]()

---

## Model Organization

### Provider Distribution

The 106 models span various providers. The breakdown by provider:

| Provider | Count | Representative Models |
|----------|-------|----------------------|
| Alibaba (Qwen) | 30+ | Qwen2.5, Qwen3, Qwen3.5, QwenVL |
| Meta (Llama) | 12 | Llama 3.1, 3.2, 3.3, 4 Scout/Maverick |
| Mistral AI | 7 | Mistral, Mixtral, Ministral |
| Google (Gemma) | 8 | Gemma 2, Gemma 3, Gemma 4 |
| DeepSeek | 5 | DeepSeek-R1, V3, Coder-V2 |
| Microsoft | 7 | Phi-3, Phi-3.5, Phi-4, Orca-2 |
| Liquid AI | 10+ | LFM2 series (350M to 24B) |

**Sources:** [MODELS.md:1-248](), [data/hf_models.json:1-1582](), [scripts/scrape_hf_models.py:35-202]()

### Capability Inference

The database can automatically infer capabilities like `Vision` or `ToolUse` from model names if they aren't explicitly defined in the JSON. This logic is handled by `Capability::infer` at [llmfit-core/src/models.rs:133-169]().

**Sources:** [llmfit-core/src/models.rs:133-169]()

---

## Quantization and Scoring

### Quantization Hierarchy

The database defines quality-ordered quantization hierarchies for different formats at [llmfit-core/src/models.rs:5-8]():

```rust
pub const QUANT_HIERARCHY: &[&str] = &["Q8_0", "Q6_K", "Q5_K_M", "Q4_K_M", "Q3_K_M", "Q2_K"];
pub const MLX_QUANT_HIERARCHY: &[&str] = &["mlx-8bit", "mlx-4bit"];
```

### Quantization Characteristics

| Quantization | Bytes/Param (BPP) | Speed Multiplier | Quality Penalty |
|--------------|-------------------|------------------|-----------------|
| F16/BF16 | 2.0 | 0.6× | 0.0 |
| Q8_0 | 1.05 | 0.8× | 0.0 |
| Q4_K_M | 0.58 | 1.15× | -5.0 |
| Q2_K | 0.37 | 1.35× | -12.0 |
| mlx-4bit | 0.55 | 1.15× | -4.0 |

**Sources:** [llmfit-core/src/models.rs:11-35](), [llmfit-core/src/models.rs:38-59](), [llmfit-core/src/models.rs:87-112]()

---

## Memory Estimation

### Memory Calculation Formula

The `estimate_memory_gb` method at [llmfit-core/src/models.rs:142-151]() computes total memory requirements based on parameters, quantization (BPP), and KV cache size.

```rust
let weights_gb = self.params_b() * quant_bpp(quant);
let kv_cache_gb = 0.000008 * self.params_b() * (ctx as f64);
let overhead_gb = 0.5; // Runtime overhead
weights_gb + kv_cache_gb + overhead_gb
```

**Sources:** [llmfit-core/src/models.rs:142-151]()

### Dynamic Quantization Selection

```mermaid
flowchart TD
    Start["best_quant_for_budget<br/>budget_gb, ctx"]
    
    TryQuants["Iterate hierarchy<br/>(QUANT_HIERARCHY or MLX)"]
    
    Estimate["estimate_memory_gb(quant, ctx)"]
    
    CheckFit{"mem <= budget?"}
    
    Return["Return (quant, mem)"]
    
    HalveCtx["Reduce context window"]
    
    Start --> TryQuants
    TryQuants --> Estimate
    Estimate --> CheckFit
    CheckFit -->|Yes| Return
    CheckFit -->|No, try next| Estimate
    CheckFit -->|All failed| HalveCtx
    HalveCtx --> TryQuants
```

The dynamic selector at [llmfit-core/src/models.rs:155-174]() attempts to find the highest quality quantization that fits within the provided memory budget.

**Sources:** [llmfit-core/src/models.rs:155-174]()

---

## Runtime Access and Querying

### Initialization Flow

```mermaid
sequenceDiagram
    participant App as llmfit-core
    participant DB as ModelDatabase
    participant Cache as update::load_cache()
    
    App->>DB: ModelDatabase::new()
    activate DB
    DB->>DB: include_str!("hf_models.json")
    DB->>Cache: load_cache()
    Cache-->>DB: Returns cached models
    DB->>DB: Merge and Deduplicate
    DB-->>App: ModelDatabase Instance
    deactivate DB
```

The database is instantiated via `ModelDatabase::new()` at [llmfit-core/src/models.rs:237](). It merges the compile-time JSON with any runtime updates fetched from HuggingFace via `load_cache()` at [llmfit-core/src/update.rs:58-71]().

**Sources:** [llmfit-core/src/models.rs:237-262](), [llmfit-core/src/update.rs:58-71]()

### Query Methods

| Method | Purpose | File:Line |
|--------|---------|-----------|
| `find_model(query)` | Substring search in name, provider, or params | [llmfit-core/src/models.rs:268-278]() |
| `models_fitting_system()` | Filters models based on detected RAM/VRAM | [llmfit-core/src/models.rs:280-305]() |
| `get_all_models()` | Returns the complete catalog | [llmfit-core/src/models.rs:264-266]() |

**Sources:** [llmfit-core/src/models.rs:264-306]()

---

# Page: Fit Analysis & Scoring

# Fit Analysis & Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-core/src/analysis.rs](llmfit-core/src/analysis.rs)
- [llmfit-core/src/fit.rs](llmfit-core/src/fit.rs)
- [llmfit-core/src/hardware.rs](llmfit-core/src/hardware.rs)
- [llmfit-core/src/plan.rs](llmfit-core/src/plan.rs)

</details>



## Purpose and Scope

This page documents the fit analysis and scoring system that evaluates LLM models against detected hardware capabilities. The system produces multi-dimensional scores across Quality, Speed, Fit, and Context dimensions, then combines them into a weighted composite score that ranks models by suitability for the user's hardware and use case.

For hardware detection mechanisms, see [Hardware Detection](#3.1). For run mode execution paths and memory management details, see [Run Modes & Memory Management](#3.4). For the model database schema, see [Model Database](#3.2).

---

## Analysis Pipeline Overview

The fit analysis system is orchestrated by the `ModelFit::analyze()` function, which takes a model and hardware specs as input and produces a comprehensive fit assessment including execution mode, memory requirements, speed estimation, and multi-dimensional scoring.

```mermaid
graph TB
    Input["ModelFit::analyze() [llmfit-core/src/fit.rs:136]"] --> DetectPath["Run Mode Selection [llmfit-core/src/fit.rs:146-200]"]
    
    DetectPath --> GPU["RunMode::Gpu [llmfit-core/src/fit.rs:180]"]
    DetectPath --> MoE["RunMode::MoeOffload [llmfit-core/src/fit.rs:182]"]
    DetectPath --> CPUOff["RunMode::CpuOffload [llmfit-core/src/fit.rs:184]"]
    DetectPath --> CPUOnly["RunMode::CpuOnly [llmfit-core/src/fit.rs:186]"]
    
    GPU --> FitScore["score_fit() [llmfit-core/src/fit.rs:343]"]
    MoE --> FitScore
    CPUOff --> FitScore
    CPUOnly --> FitScore
    
    FitScore --> Perfect["FitLevel::Perfect"]
    FitScore --> Good["FitLevel::Good"]
    FitScore --> Marginal["FitLevel::Marginal"]
    FitScore --> TooTight["FitLevel::TooTight"]
    
    DetectPath --> Quant["best_quant_for_budget() [llmfit-core/src/models.rs:244]"]
    Quant --> Q8["Q8_0 (best)"]
    Quant --> Q6["Q6_K"]
    Quant --> Q5["Q5_K_M"]
    Quant --> Q4["Q4_K_M"]
    Quant --> Q3["Q3_K_M"]
    Quant --> Q2["Q2_K (most compressed)"]
    
    Quant --> Speed["estimate_tps() [llmfit-core/src/fit.rs:493]"]
    
    Speed --> Scoring["compute_scores() [llmfit-core/src/fit.rs:548]"]
    
    Scoring --> QualScore["quality_score() [llmfit-core/src/fit.rs:565]"]
    Scoring --> SpeedScore["speed_score() [llmfit-core/src/fit.rs:634]"]
    Scoring --> FitScoreCalc["fit_score() [llmfit-core/src/fit.rs:644]"]
    Scoring --> CtxScore["context_score() [llmfit-core/src/fit.rs:665]"]
    
    QualScore --> Composite["weighted_score() [llmfit-core/src/fit.rs:683]"]
    SpeedScore --> Composite
    FitScoreCalc --> Composite
    CtxScore --> Composite
    
    Composite --> Result["ModelFit struct [llmfit-core/src/fit.rs:202]"]
```

**Sources:** [llmfit-core/src/fit.rs:136-227](), [llmfit-core/src/fit.rs:343-380](), [llmfit-core/src/fit.rs:548-562]()

---

## Fit Level Classification

The `FitLevel` enum categorizes how well a model's memory requirements match available hardware resources. Fit levels are independent of execution quality—they measure pure memory compatibility.

### FitLevel Enum

| Level | Criteria | GPU Required |
|-------|----------|--------------|
| `Perfect` | Recommended memory met on GPU | Yes |
| `Good` | Fits with headroom (≥20% margin) | No |
| `Marginal` | Minimum memory met but tight | No |
| `TooTight` | Exceeds available memory | N/A |

```mermaid
graph LR
    subgraph "score_fit() Decision Tree [llmfit-core/src/fit.rs:343]"
        Start["Memory Check"] --> Exceeds{"required > available"}
        
        Exceeds -->|Yes| TooTight["FitLevel::TooTight"]
        Exceeds -->|No| Mode{"run_mode?"}
        
        Mode -->|"RunMode::Gpu"| GpuPath["GPU Path"]
        Mode -->|"RunMode::MoeOffload"| MoEPath["MoE Path"]
        Mode -->|"RunMode::CpuOffload"| CPUOffPath["CPU+GPU Path"]
        Mode -->|"RunMode::CpuOnly"| CPUOnlyPath["CPU-Only Path"]
        
        GpuPath --> GpuRec{"available >= recommended"}
        GpuRec -->|Yes| Perfect["FitLevel::Perfect"]
        GpuRec -->|No| GpuHead{"available >= required * 1.2"}
        GpuHead -->|Yes| GoodGPU["FitLevel::Good"]
        GpuHead -->|No| MargGPU["FitLevel::Marginal"]
        
        MoEPath --> MoEHead{"available >= required * 1.2"}
        MoEHead -->|Yes| GoodMoE["FitLevel::Good"]
        MoEHead -->|No| MargMoE["FitLevel::Marginal"]
        
        CPUOffPath --> CPUOffHead{"available >= required * 1.2"}
        CPUOffHead -->|Yes| GoodCPUOff["FitLevel::Good"]
        CPUOffHead -->|No| MargCPUOff["FitLevel::Marginal"]
        
        CPUOnlyPath --> MargCPU["FitLevel::Marginal<br/>(CPU-only always caps here)"]
    end
```

**Key Rules:**
- **Perfect** requires GPU acceleration and meeting the model's `recommended_ram_gb` threshold ([llmfit-core/src/fit.rs:349-351]())
- **CPU-only** execution always caps at Marginal, regardless of headroom ([llmfit-core/src/fit.rs:375-378]())
- 20% headroom (`available >= required * 1.2`) is the threshold for Good vs Marginal ([llmfit-core/src/fit.rs:352-355, 361-365, 369-373]())

**Sources:** [llmfit-core/src/fit.rs:170-175](), [llmfit-core/src/fit.rs:343-380]()

---

## Run Mode Selection

The `RunMode` enum determines the execution path for a model based on hardware capabilities. Run mode selection occurs before fit scoring and directly impacts memory pool selection and performance penalties.

### RunMode Decision Logic

```mermaid
graph TB
    Start["ModelFit::analyze() [llmfit-core/src/fit.rs:136]"] --> HasGPU{"system.has_gpu? [llmfit-core/src/fit.rs:146]"}
    
    HasGPU -->|No| CPUOnlyMode["RunMode::CpuOnly [llmfit-core/src/fit.rs:186]"]
    
    HasGPU -->|Yes| Unified{"system.unified_memory? [llmfit-core/src/fit.rs:148]"}
    
    Unified -->|Yes| ApplePath["Apple Silicon Path [llmfit-core/src/fit.rs:149]"]
    ApplePath --> AppleGPU["RunMode::Gpu [llmfit-core/src/fit.rs:155]"]
    
    Unified -->|No| VRAMCheck{"min_vram <= system_vram? [llmfit-core/src/fit.rs:163]"}
    
    VRAMCheck -->|Yes| GPUMode["RunMode::Gpu [llmfit-core/src/fit.rs:164]"]
    
    VRAMCheck -->|No| IsMoE{"model.is_moe? [llmfit-core/src/fit.rs:172]"}
    
    IsMoE -->|Yes| MoEPath["moe_offload_path() [llmfit-core/src/fit.rs:395]"]
    
    MoEPath --> MoECheck{"moe_active_vram <= system_vram [llmfit-core/src/fit.rs:412]"}
    MoECheck -->|Yes| MoEMode["RunMode::MoeOffload [llmfit-core/src/fit.rs:173]"]
    MoECheck -->|No| MoEFallback["Fallback to CpuOffload"]
    
    IsMoE -->|No| RAMCheck{"min_ram <= system_ram? [llmfit-core/src/fit.rs:177]"}
    
    RAMCheck -->|Yes| CPUOffMode["RunMode::CpuOffload [llmfit-core/src/fit.rs:178]"]
    RAMCheck -->|No| Unrunnable["FitLevel::TooTight"]
    
    MoEFallback --> RAMCheck
```

**Path Selection Priorities:**
1. **Unified memory** (Apple Silicon): single pool, usually `RunMode::Gpu` ([llmfit-core/src/fit.rs:148-161]())
2. **Discrete GPU + full fit**: `RunMode::Gpu` ([llmfit-core/src/fit.rs:163-170]())
3. **MoE model + partial VRAM fit**: `RunMode::MoeOffload` ([llmfit-core/src/fit.rs:172-175, 395-434]())
4. **GPU present + RAM fit**: `RunMode::CpuOffload` ([llmfit-core/src/fit.rs:177-180]())
5. **No GPU**: `RunMode::CpuOnly` ([llmfit-core/src/fit.rs:186-192]())

**Sources:** [llmfit-core/src/fit.rs:180-186](), [llmfit-core/src/fit.rs:146-200](), [llmfit-core/src/fit.rs:383-434]()

---

## Multi-Dimensional Scoring

The scoring system evaluates four independent dimensions, each normalized to 0-100. These are computed by `compute_scores()` and stored in the `ScoreComponents` struct.

### Score Components Structure

```mermaid
classDiagram
    class ScoreComponents {
        +f64 quality
        +f64 speed
        +f64 fit
        +f64 context
    }
    
    class ModelFit {
        +ScoreComponents score_components
        +f64 score
        +f64 estimated_tps
        +String best_quant
        +UseCase use_case
    }
    
    ModelFit *-- ScoreComponents
    
    class UseCase {
        <<enum>>
        General
        Coding
        Reasoning
        Chat
        Multimodal
        Embedding
    }
    
    ModelFit --> UseCase
```

**Sources:** [llmfit-core/src/fit.rs:189-199](), [llmfit-core/src/fit.rs:202-227]()

---

### Quality Score

Evaluates model capability based on parameter count, family reputation, quantization quality, and task alignment. Computed by `quality_score()` ([llmfit-core/src/fit.rs:565-631]()).

**Formula Components:**

| Component | Range | Logic |
|-----------|-------|-------|
| **Base** | 30-95 | Parameter count tiers: <1B=30, 1-3B=45, 3-7B=60, 7-10B=75, 10-20B=82, 20-40B=89, 40B+=95 ([llmfit-core/src/fit.rs:569-583]()) |
| **Family Bump** | 0-3 | Reputation: DeepSeek +3, Qwen +2, Llama +2, Mistral/Mixtral +1 ([llmfit-core/src/fit.rs:585-603]()) |
| **Quant Penalty** | 0 to -12 | Q8_0: 0, Q6_K: -1, Q5_K_M: -2, Q4_K_M: -5, Q3_K_M: -8, Q2_K: -12 ([llmfit-core/src/models.rs:114-126]()) |
| **Task Bump** | 0-6 | Coding: +6 for code models, Reasoning: +5 for ≥13B, Multimodal: +6 for vision ([llmfit-core/src/fit.rs:609-628]()) |

**Quantization penalty lookup:**
```rust
// llmfit-core/src/models.rs:114-126
pub fn quant_quality_penalty(quant: &str) -> f64 {
    match quant {
        "F32" | "F16" | "BF16" => 0.0,
        "Q8_0" => 0.0,
        "Q6_K" => -1.0,
        "Q5_K_M" => -2.0,
        "Q4_K_M" | "Q4_0" => -5.0,
        "Q3_K_M" => -8.0,
        "Q2_K" => -12.0,
        _ => -5.0,
    }
}
```

**Sources:** [llmfit-core/src/fit.rs:565-631](), [llmfit-core/src/models.rs:114-126]()

---

### Speed Score

Normalizes estimated tokens per second against use-case targets. Computed by `speed_score()` ([llmfit-core/src/fit.rs:634-641]()).

**Target TPS by Use Case:**

| Use Case | Target TPS | Rationale |
|----------|-----------|-----------|
| General, Coding, Multimodal, Chat | 40 | Interactive response quality |
| Reasoning | 25 | Complex inference acceptable slower |
| Embedding | 200 | Batch processing throughput |

**Formula:**
```
speed_score = (estimated_tps / target) * 100
clamped to [0, 100]
```

Example: 30 TPS for Coding (target 40) → 75/100 score

**Sources:** [llmfit-core/src/fit.rs:634-641]()

---

### Fit Score

Measures memory utilization efficiency. The sweet spot is 50-80% utilization—models that nearly fill available memory without exceeding it score highest. Computed by `fit_score()` ([llmfit-core/src/fit.rs:644-662]()).

**Scoring Curve:**

```mermaid
graph LR
    subgraph "fit_score() Utilization Zones [llmfit-core/src/fit.rs:644]"
        Zone1["0-50% util<br/>Under-utilizing<br/>60-100 score<br/>Linear scale"]
        Zone2["50-80% util<br/>Sweet spot<br/>100 score"]
        Zone3["80-90% util<br/>Getting tight<br/>70 score"]
        Zone4["90-100% util<br/>Very tight<br/>50 score"]
        Zone5[">100% util<br/>Exceeds memory<br/>0 score"]
    end
```

**Implementation:**
```rust
// llmfit-core/src/fit.rs:644-662
fn fit_score(required: f64, available: f64) -> f64 {
    if available <= 0.0 || required > available {
        return 0.0;
    }
    let ratio = required / available;
    if ratio <= 0.5 {
        60.0 + (ratio / 0.5) * 40.0
    } else if ratio <= 0.8 {
        100.0
    } else if ratio <= 0.9 {
        70.0
    } else {
        50.0
    }
}
```

**Sources:** [llmfit-core/src/fit.rs:644-662]()

---

### Context Score

Evaluates context window capability against use-case requirements. Computed by `context_score()` ([llmfit-core/src/fit.rs:665-680]()).

**Target Context Windows:**

| Use Case | Target | Score Logic |
|----------|--------|-------------|
| General, Chat | 4096 | ≥4096: 100, ≥2048: 70, <2048: 30 |
| Coding, Reasoning | 8192 | ≥8192: 100, ≥4096: 70, <4096: 30 |
| Multimodal | 4096 | ≥4096: 100, ≥2048: 70, <2048: 30 |
| Embedding | 512 | ≥512: 100, ≥256: 70, <256: 30 |

**Sources:** [llmfit-core/src/fit.rs:665-680]()

---

## Weighted Composite Score

The final score combines the four dimensions using use-case-specific weights. Computed by `weighted_score()` ([llmfit-core/src/fit.rs:683-692]()).

### Weight Profiles by Use Case

Weights are configurable via `ScoringWeights` ([llmfit-core/src/fit.rs:70-90]()).

| Use Case | Quality | Speed | Fit | Context |
|----------|---------|-------|-----|---------|
| **General** | 0.45 | 0.30 | 0.15 | 0.10 |
| **Coding** | 0.50 | 0.20 | 0.15 | 0.15 |
| **Reasoning** | 0.55 | 0.15 | 0.15 | 0.15 |
| **Chat** | 0.40 | 0.35 | 0.15 | 0.10 |
| **Multimodal** | 0.50 | 0.20 | 0.15 | 0.15 |
| **Embedding** | 0.30 | 0.40 | 0.20 | 0.10 |

**Sources:** [llmfit-core/src/fit.rs:81-86](), [llmfit-core/src/fit.rs:683-692]()

---

## Speed Estimation

The `estimate_tps()` function predicts tokens per second based on bandwidth (if GPU is recognized) or fixed constants ([llmfit-core/src/fit.rs:493-546]()).

### Bandwidth-Based Estimation

If a GPU is recognized and its memory bandwidth is known, `llmfit` uses a more accurate calculation ([llmfit-core/src/fit.rs:502-514]()):
```rust
let raw_tps = (bw / model_gb) * efficiency; // efficiency default 0.55
```

### Fallback Constants

If bandwidth is unknown, backend-specific constants `K` are used ([llmfit-core/src/fit.rs:517-526]()):
- **Cuda**: 220.0
- **Rocm**: 180.0
- **Metal**: 160.0
- **CpuArm**: 90.0
- **CpuX86**: 70.0

**Sources:** [llmfit-core/src/fit.rs:493-546](), [llmfit-core/src/fit.rs:10-24]()

---

## Model Ranking

The `rank_models_by_fit()` function sorts models by composite score with special handling for unrunnable models ([llmfit-core/src/fit.rs:446-466]()).

### Ranking Algorithm

```mermaid
graph TB
    Start["rank_models_by_fit() [llmfit-core/src/fit.rs:446]"] --> Sort["Sort models"]
    
    Sort --> Primary["Primary: Runnability"]
    Primary --> Runnable{"fit_level != TooTight [llmfit-core/src/fit.rs:451-452]"}
    
    Runnable -->|Yes| RunnableGroup["Runnable models"]
    Runnable -->|No| UnrunnableGroup["Unrunnable models"]
    
    RunnableGroup --> SecondaryR["Sort by score DESC [llmfit-core/src/fit.rs:461-463]"]
    UnrunnableGroup --> SecondaryU["Sort by score DESC (always after runnable)"]
    
    SecondaryR --> Result["Sorted Vec<ModelFit>"]
    SecondaryU --> Result
```

**Key Rules:**
1. **Runnable models always rank higher than unrunnable** ([llmfit-core/src/fit.rs:454-457]())
2. Within each group, sort by composite score descending ([llmfit-core/src/fit.rs:461-463]())

**Sources:** [llmfit-core/src/fit.rs:446-466]()

---

# Page: Run Modes & Memory Management

# Run Modes & Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfit-core/src/fit.rs](llmfit-core/src/fit.rs)
- [llmfit-core/src/hardware.rs](llmfit-core/src/hardware.rs)
- [llmfit-core/src/plan.rs](llmfit-core/src/plan.rs)

</details>



This document details llmfit's execution mode selection and memory management system. It covers the different run modes (`RunMode` enum), memory fit levels (`FitLevel` enum), the decision logic that selects appropriate execution paths based on hardware capabilities, memory requirement estimation formulas, and special handling for Mixture-of-Experts (MoE) architectures.

For information about hardware detection, see **3.1 Hardware Detection**. For the multi-dimensional scoring system, see **3.3 Fit Analysis & Scoring**. For hardware simulation and planning, see **8.2 Hardware Simulation & Planning**.

---

## Run Modes Overview

llmfit categorizes model execution into five distinct run modes, represented by the `RunMode` enum. Each mode reflects a different hardware utilization strategy with distinct performance characteristics.

| Run Mode | Enum Value | Memory Pool | Speed Factor | Use Case |
|----------|------------|-------------|--------------|----------|
| **GPU** | `RunMode::Gpu` | VRAM only | 1.0x | Model fits entirely in VRAM |
| **MoE Offload** | `RunMode::MoeOffload` | VRAM + RAM | 0.8x | MoE models with active experts in VRAM, inactive in RAM |
| **CPU+GPU** | `RunMode::CpuOffload` | RAM (with GPU assist) | 0.5x | Model spills from VRAM to system RAM |
| **CPU Only** | `RunMode::CpuOnly` | RAM only | 0.3x | No GPU available or VRAM insufficient |
| **Tensor Parallel**| `RunMode::TensorParallel`| Multi-GPU / Cluster | 0.9x | Distributed across multiple GPUs or nodes |

**Sources:** [llmfit-core/src/fit.rs:180-186](), [llmfit-core/src/fit.rs:58-67]()

### Run Mode Mapping to Code Entities

```mermaid
graph LR
    subgraph "RunMode Enum (fit.rs)"
        GPU["RunMode::Gpu"]
        TP["RunMode::TensorParallel"]
        MoE["RunMode::MoeOffload"]
        CpuGpu["RunMode::CpuOffload"]
        CpuOnly["RunMode::CpuOnly"]
    end
    
    subgraph "SystemSpecs Struct (hardware.rs)"
        VRAM["total_gpu_vram_gb"]
        RAM["available_ram_gb"]
        Unified["unified_memory (bool)"]
        Gpus["gpus: Vec<GpuInfo>"]
    end
    
    GPU --> VRAM
    TP --> Gpus
    MoE --> VRAM
    MoE -.-> RAM
    CpuGpu --> RAM
    CpuOnly --> RAM
    
    Unified -.-> GPU
```

**Sources:** [llmfit-core/src/fit.rs:180-186](), [llmfit-core/src/hardware.rs:43-64]()

---

## Memory Fit Levels

The `FitLevel` enum categorizes how well a model fits within available memory, independent of the execution mode. Fit levels determine user-visible quality indicators and ranking.

| Fit Level | Enum Value | Criteria | GPU Requirement | Notes |
|-----------|------------|----------|-----------------|-------|
| **Perfect** | `FitLevel::Perfect` | Recommended memory met on GPU | Yes | Only achievable with GPU acceleration |
| **Good** | `FitLevel::Good` | Fits with 20%+ headroom | No | Best achievable for MoE offload or CPU+GPU |
| **Marginal** | `FitLevel::Marginal` | Minimum memory met, tight fit | No | CPU-only models cap here regardless of headroom |
| **Too Tight** | `FitLevel::TooTight` | Insufficient memory | No | Model cannot run |

**Sources:** [llmfit-core/src/fit.rs:170-175](), [llmfit-core/src/fit.rs:213-255]()

### Fit Level Determination Logic

The `score_fit()` function in `fit.rs` determines fit level based on memory utilization and run mode. It applies different headroom buffers (typically 20%) to distinguish between "Good" and "Marginal" fits.

```mermaid
graph TD
    Start["score_fit()"]
    
    Start --> CheckFit{"mem_required > mem_available?"}
    CheckFit -->|"> (too large)"| TooTight["FitLevel::TooTight"]
    CheckFit -->|"≤ (fits)"| CheckMode{"run_mode?"}
    
    CheckMode -->|"Gpu / TensorParallel"| GpuPath{"recommended ≤ mem_available?"}
    GpuPath -->|"Yes"| Perfect["FitLevel::Perfect"]
    GpuPath -->|"No"| GpuHeadroom{"mem_available ≥ mem_required * 1.2?"}
    GpuHeadroom -->|"Yes"| Good["FitLevel::Good"]
    GpuHeadroom -->|"No"| Marginal["FitLevel::Marginal"]
    
    CheckMode -->|"MoeOffload / CpuOffload"| Headroom{"mem_available ≥ mem_required * 1.2?"}
    Headroom -->|"Yes"| Good
    Headroom -->|"No"| Marginal
    
    CheckMode -->|"CpuOnly"| CpuOnlyPath["FitLevel::Marginal"]
```

**Sources:** [llmfit-core/src/fit.rs:213-255]()

---

## Run Mode Selection Logic

The `ModelFit::analyze()` function orchestrates run mode selection. It evaluates hardware configurations (including multi-GPU and unified memory) to choose the optimal path.

### Decision Logic

1.  **Hardware Capability**: If no GPU is detected, the system defaults to `RunMode::CpuOnly` using `available_ram_gb` [llmfit-core/src/fit.rs:60-61]().
2.  **Unified Memory**: On Apple Silicon or AMD APUs, the system treats the memory as a shared pool. If the model fits the unified pool, it uses `RunMode::Gpu` [llmfit-core/src/fit.rs:69-77]().
3.  **VRAM Fit**: If `total_gpu_vram_gb` is sufficient for the model weights and KV cache, it selects `RunMode::Gpu` (or `RunMode::TensorParallel` if `gpu_count > 1`) [llmfit-core/src/fit.rs:90-112]().
4.  **MoE Offload**: If the model is a Mixture-of-Experts and doesn't fit in VRAM, the `moe_offload_path()` function checks if active experts fit in VRAM while inactive ones fit in system RAM [llmfit-core/src/fit.rs:264-305]().
5.  **CPU Offload**: If the model doesn't fit in VRAM but fits in system RAM, it selects `RunMode::CpuOffload` [llmfit-core/src/fit.rs:152-162]().

**Sources:** [llmfit-core/src/fit.rs:54-178]()

---

## Memory Estimation & Context Capping

Memory requirements are estimated using the model's parameter count, quantization bits-per-parameter (BPP), and KV cache size.

### KV Cache Sizing & Context Capping

To prevent wild overestimations on models with massive context windows (e.g., 1M+ tokens), llmfit applies a context cap during estimation:
*   **Default Cap**: `DEFAULT_ESTIMATION_CTX` is 8,192 tokens [llmfit-core/src/fit.rs:8]().
*   **Configurable**: Users can override this via `CalcConfig.context_cap` in the Advanced Configuration panel [llmfit-core/src/fit.rs:19]().
*   **Logic**: The system uses `model.context_length.min(cap)` for memory calculations [llmfit-core/src/fit.rs:17]().

### Calculation Components

| Component | Code Entity | Logic |
|-----------|-------------|-------|
| **Weights** | `quant_bytes_per_param()` | Multiplies `params_b` by bytes-per-parameter based on quantization [llmfit-core/src/models.rs:200-224]() |
| **KV Cache** | `KvQuant` enum | Calculates cache size based on context length and KV quantization (FP16, Q8, Q4) [llmfit-core/src/models.rs:114-138]() |
| **Overhead** | Fixed Constant | Adds ~0.5 GB for runtime overhead (CUDA/Metal contexts) [llmfit-core/src/models.rs:149]() |

**Sources:** [llmfit-core/src/models.rs:114-151](), [llmfit-core/src/fit.rs:4-22]()

---

## Dynamic Quantization Walk-Down

llmfit performs a "walk-down" through available quantization levels to find the highest quality version that fits the user's hardware.

### Quantization Hierarchy
The system iterates through `QUANT_HIERARCHY` from highest to lowest quality:
1.  **Q8_0** (8-bit)
2.  **Q6_K** (6-bit)
3.  **Q5_K_M** (5-bit)
4.  **Q4_K_M** (4-bit)
5.  **Q3_K_M** (3-bit)
6.  **Q2_K** (2-bit)

### The Walk-Down Process
The `best_quant_for_budget()` function implements this logic:
1.  **Phase 1**: Attempt to fit each quantization in the hierarchy at the full (capped) context window [llmfit-core/src/models.rs:154-162]().
2.  **Phase 2**: If no quantization fits, halve the context window (down to a minimum of 1024) and retry the hierarchy [llmfit-core/src/models.rs:164-173]().

**Sources:** [llmfit-core/src/models.rs:5](), [llmfit-core/src/models.rs:153-174]()

---

## Hardware Planning (Plan Mode)

The `plan.rs` module provides an estimation engine for hardware upgrades. It calculates `UpgradeDelta` structs to suggest specific hardware changes (RAM/VRAM) to reach a desired `FitLevel`.

```mermaid
graph TD
    subgraph "PlanEstimate Struct (plan.rs)"
        Req["PlanRequest (Context, Quant, Target TPS)"]
        Min["HardwareEstimate (Minimum)"]
        Rec["HardwareEstimate (Recommended)"]
        Deltas["upgrade_deltas: Vec<UpgradeDelta>"]
        Alts["kv_alternatives: Vec<KvQuantAlternative>"]
    end
    
    subgraph "Plan Functions"
        EP["estimate_model_plan()"]
        ET["estimate_tps_with_gpu()"]
    end
    
    Req --> EP
    EP --> Min
    EP --> Rec
    EP --> Deltas
    EP --> Alts
    EP --> ET
```

**Sources:** [llmfit-core/src/plan.rs:113-130](), [llmfit-core/src/plan.rs:188-219]()

### TPS Estimation Factors
Speed estimation is adjusted by `RunModeFactors` to account for the efficiency of different execution paths:
*   **GPU**: 1.0x
*   **Tensor Parallel**: 0.9x
*   **MoE Offload**: 0.8x
*   **CPU Offload**: 0.5x
*   **CPU Only**: 0.3x

**Sources:** [llmfit-core/src/fit.rs:58-67](), [llmfit-core/src/plan.rs:212-216]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfit-tui/src/main.rs](llmfit-tui/src/main.rs)

</details>



This document provides an overview of llmfit's interaction modes: the Terminal User Interface (TUI), the Command Line Interface (CLI), the Web Dashboard, and the Desktop Application. All interfaces consume the same core analysis engine but are optimized for different environments and workflows.

For detailed documentation of specific subcommands and flags, see [Command Line Interface (CLI)](#4.1). For interactive TUI navigation and keyboard shortcuts, see [Terminal User Interface (TUI)](#4.2). For the React-based web interface, see [Web Dashboard](#4.3). For the cross-platform GUI, see [Desktop Application](#4.4).

---

## Interface Selection and Modes

llmfit provides four distinct interaction paradigms that share the same core analysis engine:

| Interface | Activation | Primary Use Case | Output Format | Execution Model |
|-----------|-----------|------------------|---------------|-----------------|
| **TUI** | Default (no args) | Interactive exploration, model discovery | Live terminal UI | Persistent session |
| **CLI** | `--cli` flag or subcommand | Automation, scripting, one-shot queries | Tables or JSON | Single execution |
| **Web** | `llmfit serve` | Remote monitoring, visual dashboard | React SPA | REST API + Static files |
| **Desktop** | GUI executable | Local model management, easy installation | Tauri/Webview | Native Application |

**Sources:** [llmfit-tui/src/main.rs:113-179](), [llmfit-tui/src/tui_app.rs:10-50](), [README.md:113-145]()

### Entry Point Routing

The `llmfit-tui` binary serves as the primary entry point, determining the mode based on command-line arguments using the `Cli` parser.

```mermaid
graph TB
    Start["llmfit execution"] --> ParseArgs["main.rs: parse CLI args<br/>(clap Cli struct)"]
    
    ParseArgs --> CheckMode{"Args present?"}
    
    CheckMode -->|"No args"| LaunchTUI["Launch TUI Mode<br/>tui_app::App::new()"]
    CheckMode -->|"--cli flag"| LaunchCLI["Launch CLI Mode<br/>display::* functions"]
    CheckMode -->|"Subcommand<br/>(fit, list, system)"| LaunchCLI
    CheckMode -->|"serve subcommand"| LaunchWeb["Launch Axum Server<br/>serve_api::start_server()"]
    
    LaunchTUI --> TUILoop["TUI Event Loop<br/>tui_events.rs"]
    TUILoop --> Render["Render UI<br/>tui_ui.rs"]
    
    LaunchWeb --> Axum["Axum Router<br/>serve_api::start_server()"]
    Axum --> Static["Serve Embedded Web UI<br/>DashboardGuard"]
    Axum --> API["REST Endpoints<br/>/api/v1/models"]
```

**Sources:** [llmfit-tui/src/main.rs:119-182](), [llmfit-tui/src/main.rs:205-230](), [llmfit-tui/src/tui_app.rs:350-400]()

---

## Shared Core Architecture

The architecture separates hardware detection and model fitting logic into `llmfit-core`, which is then consumed by the various UI layers.

```mermaid
graph TB
    subgraph "Core Engine (llmfit-core)"
        Hardware["hardware.rs<br/>SystemSpecs::detect()"]
        Models["models.rs<br/>ModelDatabase::new()"]
        Fit["fit.rs<br/>ModelFit::analyze()"]
    end
    
    subgraph "Terminal Layer (llmfit-tui)"
        TUI["tui_ui.rs<br/>draw()"]
        CLI["display.rs<br/>display_model_fits()"]
        API["serve_api.rs<br/>axum::Router"]
    end
    
    subgraph "Web Layer (llmfit-web)"
        React["App.jsx<br/>ModelTable.jsx"]
    end
    
    subgraph "Desktop Layer (llmfit-desktop)"
        Tauri["main.rs<br/>tauri::command"]
    end
    
    TUI --> Hardware
    TUI --> Models
    CLI --> Fit
    API --> Fit
    
    React --> API
    Tauri --> Hardware
    Tauri --> Models
    Tauri --> Fit
```

**Architectural Principle:** The core logic resides in `llmfit-core`. The `llmfit-tui` crate provides the terminal interfaces and the web server, while `llmfit-desktop` wraps the core logic into a Tauri-based GUI.

**Sources:** [llmfit-tui/src/main.rs:20-25](), [llmfit-tui/src/main.rs:181-205](), [README.md:22-26]()

---

## Interface Capabilities Comparison

| Capability | CLI | TUI | Web Dashboard | Desktop App |
|------------|-----|-----|---------------|-------------|
| **Hardware Detection** | `llmfit system` | Top system bar | `SystemPanel` component | `get_system_specs` |
| **Model Analysis** | `llmfit fit` | Main table view | `ModelTable` component | `get_model_fits` |
| **Filtering** | Subcommand flags | `f`, `a`, `P`, `U` keys | `FilterBar` component | Sidebar/Dropdowns |
| **Hardware Sim** | `--ram`, `--memory` | `S` key Popup | Query parameters | UI Controls |
| **Model Pulling** | `llmfit download` | `D` key Manager | N/A | `start_pull` command |
| **REST API** | N/A | `llmfit serve` | Consumer of API | N/A |
| **JSON Output** | `--json` flag | N/A | REST Responses | Tauri IPC |

**Sources:** [llmfit-tui/src/main.rs:143-169](), [README.md:123-145](), [llmfit-tui/src/main.rs:205-230]()

---

## Command Line Interface (CLI)

The CLI is optimized for one-shot queries and integration with other tools. It supports subcommands like `fit`, `recommend`, `system`, and `bench`. It can output data in a human-readable table format using the `tabled` crate or in machine-readable JSON using the `--json` flag.

For details, see [Command Line Interface (CLI)](#4.1).

**Sources:** [llmfit-tui/src/main.rs:119-179](), [llmfit-tui/src/main.rs:181-250]()

---

## Terminal User Interface (TUI)

The TUI is the default interactive mode. It provides a real-time view of system hardware and a searchable, filterable list of models. It includes advanced features like:
- **Simulation Mode:** Press `S` to test how models fit on different hardware.
- **Download Manager:** Press `D` to track model pulls from providers like Ollama.
- **Community Leaderboard:** Press `b` to view real-world performance data from [localmaxxing.com](https://localmaxxing.com).

For details, see [Terminal User Interface (TUI)](#4.2).

**Sources:** [README.md:115-145](), [llmfit-tui/src/main.rs:117-119]()

---

## Web Dashboard

The Web Dashboard is a React-based SPA (Single Page Application) served by the `llmfit serve` command. It uses an Axum-based REST API to fetch hardware and model data. The frontend is built using Vite and is embedded into the Rust binary at compile time. It supports internationalization (i18n) for English and Chinese.

For details, see [Web Dashboard](#4.3).

**Sources:** [llmfit-tui/src/main.rs:7-8](), [llmfit-tui/src/main.rs:37-38](), [README.md:8-11]()

---

## Desktop Application

The Desktop Application is a cross-platform GUI built with Tauri. It wraps `llmfit-core` and provides a native windowing experience. It communicates with the core logic via Tauri commands like `get_model_fits` and `get_system_specs`, and manages model downloads through a native bridge to the `ModelProvider` implementations.

For details, see [Desktop Application](#4.4).

**Sources:** [README.md:35-36](), [llmfit-tui/src/main.rs:14-18]()

---

## Summary

llmfit's multi-interface approach ensures that users can access hardware-aware LLM recommendations in the environment that best suits their needs, whether it's a remote server terminal, a local shell script, a web browser, or a native desktop application. All interfaces leverage the shared `llmfit-core` for consistent analysis results.

**Sources:** [README.md:22-31](), [llmfit-tui/src/main.rs:92-116]()

---

# Page: Command Line Interface (CLI)

# Command Line Interface (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-core/src/update.rs](llmfit-core/src/update.rs)
- [llmfit-tui/src/display.rs](llmfit-tui/src/display.rs)
- [llmfit-tui/src/main.rs](llmfit-tui/src/main.rs)

</details>



## Purpose and Scope

The `llmfit` CLI provides programmatic and direct terminal access to hardware-aware LLM model recommendations. It serves as the primary interface for scripting, hardware auditing, and integration with external tools like OpenClaw. The CLI can detect local hardware, query the embedded model database, calculate compatibility scores, and generate structured JSON reports.

For the interactive terminal user interface, see [Terminal User Interface (TUI)](#4.2). For the underlying logic, see [Core Modules](#5.2).

## CLI Architecture Overview

The CLI is built using the `clap` crate with a derive-based subcommand architecture [llmfit-tui/src/main.rs:91-121](). The entry point in `main.rs` parses arguments and routes to specific handlers. Output is managed by `display.rs`, which provides both formatted tables (via the `tabled` crate) and machine-readable JSON (via `serde_json`) [llmfit-tui/src/display.rs:10-38]().

**CLI Routing and Data Flow**

```mermaid
graph TD
    User["User Invocation"] --> Parser["clap::Parser (main.rs)"]
    Parser -->|"Global Flags"| Overrides["Hardware Overrides<br/>(memory, ram, cpu_cores)"]
    Parser --> SubCmd{"Subcommand?"}

    subgraph "Subcommand Logic"
        SubCmd -->|"system"| SysCmd["SystemSpecs::detect()"]
        SubCmd -->|"list"| ListCmd["ModelDatabase::load()"]
        SubCmd -->|"fit"| FitCmd["ModelFit::analyze()"]
        SubCmd -->|"recommend"| RecCmd["rank_models_by_fit()"]
        SubCmd -->|"update"| UpdCmd["update_model_cache()"]
        SubCmd -->|"plan"| PlanCmd["estimate_model_plan()"]
    end

    SysCmd --> Render
    ListCmd --> Render
    FitCmd --> Render
    RecCmd --> Render
    UpdCmd --> Render
    PlanCmd --> Render

    subgraph "Display Layer [display.rs]"
        Render{"--json flag?"}
        Render -->|"No"| Table["tabled::Table"]
        Render -->|"Yes"| Json["serde_json::Value"]
    end

    Table --> Stdout["Stdout (Human)"]
    Json --> Stdout["Stdout (JSON)"]
```

**Sources**: [llmfit-tui/src/main.rs:91-182](), [llmfit-tui/src/display.rs:1-148]()

## Global Flags and Overrides

The CLI supports several global flags that modify the behavior of hardware detection and output format [llmfit-tui/src/main.rs:123-179]().

| Flag | Argument | Description |
| :--- | :--- | :--- |
| `--json` | N/A | Output structured JSON for all subcommands. |
| `--memory` | `<SIZE>` | Override detected GPU VRAM (e.g., "24G", "16000M"). |
| `--ram` | `<SIZE>` | Override detected system RAM (e.g., "64G"). |
| `--cpu-cores` | `<N>` | Override detected CPU core count. |
| `--max-context` | `<TOKENS>` | Cap context length for memory estimation. |
| `--no-dashboard` | N/A | Prevent the background Axum server from starting. |
| `--csv` | N/A | Output results as CSV for spreadsheet analysis. |

**Sources**: [llmfit-tui/src/main.rs:143-179]()

## Subcommand Reference

### System Specs (`system`)
Detects and displays system hardware specifications including CPU, RAM, and GPU details [llmfit-tui/src/main.rs:182-205]().

*   **Implementation**: Calls `SystemSpecs::detect()` in `llmfit-core/src/hardware.rs`.
*   **JSON Fields**: `cpu`, `ram_gb`, `gpu_name`, `gpu_vram_gb`, `gpu_backend`, `unified_memory`, `os` [llmfit-tui/src/main.rs:203-204]().

### Model Listing (`list`)
Prints all models in the database with their basic specifications [llmfit-tui/src/main.rs:207-228]().

*   **Implementation**: Loads the embedded `ModelDatabase` and sorts based on the `--sort` flag (Score, Tps, Params, Mem, Ctx, Date, Use, Provider) [llmfit-tui/src/main.rs:41-79]().
*   **Citations**: [llmfit-tui/src/display.rs:40-102]()

### Fit Analysis (`fit`)
Performs a hardware-aware analysis of all models against the current system.

*   **Implementation**: Calculates `ModelFit` for every entry in the database.
*   **Flags**: Use `--perfect` to filter for models that fit entirely in VRAM with high performance [llmfit-tui/src/main.rs:124-125]().
*   **Display**: Shows `Status` (emoji), `Score`, `tok/s est.`, `Mode` (GPU/CPU/Mixed), and `Mem %` utilization [llmfit-tui/src/display.rs:104-148]().

### Model Recommendations (`recommend`)
Provides a curated list of top models based on the system's hardware.

*   **Logic**: Uses `rank_models_by_fit` to score models across Quality, Speed, Fit, and Context dimensions.
*   **Use Cases**: Can be filtered by `tool_use` or specific use-case categories.

### Hardware Planning (`plan`)
Simulates hardware upgrades to see how they would affect model compatibility.

*   **Implementation**: Uses `estimate_model_plan` from `llmfit-core/src/plan.rs` [llmfit-tui/src/main.rs:24]().
*   **Usage**: `llmfit plan <MODEL_NAME>` with hardware override flags like `--memory`.

### Online Updates (`update`)
Syncs the local model cache with the HuggingFace Hub [llmfit-core/src/update.rs:1-9]().

*   **Logic**: Fetches trending models and saves them to `hf_models_cache.json` in the platform's data directory [llmfit-core/src/update.rs:33-40]().
*   **Implementation**: Handles schema versioning via `CACHE_VERSION` to prevent corruption [llmfit-core/src/update.rs:19-22]().

**Sources**: [llmfit-tui/src/main.rs:182-228](), [llmfit-core/src/update.rs:1-75](), [llmfit-tui/src/display.rs:104-148]()

## Programmatic Usage (JSON Format)

When the `--json` flag is provided, the CLI outputs a single JSON object. This is specifically intended for tool/agent integration.

**Entity Mapping: CLI to Code**

```mermaid
graph LR
    subgraph "CLI Command"
        CMD["llmfit fit --json"]
    end

    subgraph "Code Entity Space"
        MAIN["llmfit_tui::main::Cli"]
        FIT["llmfit_core::fit::ModelFit"]
        UP["llmfit_core::update::CacheEnvelope"]
    end

    subgraph "JSON Schema"
        JSON["{ models: [...], system: {...} }"]
    end

    CMD --> MAIN
    MAIN --> FIT
    FIT --> JSON
    UP -.->|"Cached Data"| FIT
```

**Key JSON Output Objects**:
1.  **system**: Serialized `SystemSpecs` struct including detected backends.
2.  **models**: An array of objects representing `ModelFit`, including `score_components` (Quality, Speed, Fit, Context) and `estimated_tps` [llmfit-tui/src/display.rs:180-190]().

**Sources**: [llmfit-tui/src/main.rs:144-145](), [llmfit-tui/src/display.rs:150-202](), [llmfit-core/src/update.rs:25-29]()

---

# Page: Terminal User Interface (TUI)

# Terminal User Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-core/src/lib.rs](llmfit-core/src/lib.rs)
- [llmfit-tui/src/tui_app.rs](llmfit-tui/src/tui_app.rs)
- [llmfit-tui/src/tui_events.rs](llmfit-tui/src/tui_events.rs)
- [llmfit-tui/src/tui_ui.rs](llmfit-tui/src/tui_ui.rs)

</details>



The Terminal User Interface (TUI) is llmfit's interactive mode, providing real-time model exploration with keyboard-driven navigation, search, and hardware simulation. This page documents the TUI's architecture, event handling, rendering pipeline, and complex modal systems.

## Purpose and Scope

The TUI provides an interactive terminal-based interface for exploring LLM model compatibility with detected hardware. It renders system specifications, a scrollable model table with multi-dimensional scoring, real-time filtering controls, and advanced tools like the Download Manager, Plan Mode, and Benchmarking. The TUI is implemented using `ratatui` for layout/widgets and `crossterm` for terminal I/O, with a sophisticated state machine supporting multiple input modes and modal popups.

## Architecture Overview

The TUI implementation is split across several core modules in the `llmfit-tui` crate, bridging the gap between hardware detection and user interaction.

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main.rs<br/>TUI launch logic"]
    end
    
    subgraph "TUI Core (llmfit-tui)"
        App["tui_app.rs<br/>App struct<br/>State machine & Business logic"]
        UI["tui_ui.rs<br/>draw()<br/>Stateless rendering pipeline"]
        Events["tui_events.rs<br/>handle_events()<br/>Modal event dispatcher"]
        Theme["theme.rs<br/>ThemeColors<br/>Color system"]
    end
    
    subgraph "External Dependencies"
        Ratatui["ratatui crate<br/>Frame, Widget, Layout"]
        Crossterm["crossterm crate<br/>Event, KeyCode"]
    end
    
    subgraph "Core Data (llmfit-core)"
        Hardware["hardware.rs<br/>SystemSpecs"]
        Models["models.rs<br/>LlmModel, ModelDatabase"]
        Fit["fit.rs<br/>ModelFit, analyze()"]
        Plan["plan.rs<br/>PlanEstimate"]
        Bench["bench.rs<br/>BenchRun"]
    end
    
    Main -->|"tui_loop()"| App
    App -->|"state updates"| App
    App -->|"provides state"| UI
    App -->|"modifies state"| Events
    
    UI -->|"uses"| Ratatui
    UI -->|"queries"| Theme
    Events -->|"polls"| Crossterm
    
    App -->|"contains"| Hardware
    App -->|"references"| Models
    App -->|"stores"| Fit
    
    Events -->|"calls methods"| App
    Main -->|"calls draw()"| UI
```

**Sources:** [llmfit-tui/src/tui_app.rs:1-40](), [llmfit-tui/src/tui_ui.rs:26-96](), [llmfit-tui/src/tui_events.rs:7-44]()

## Application State Machine

The `App` struct in [llmfit-tui/src/tui_app.rs]() serves as the central state container. It manages the `InputMode` state machine, which dictates how keyboard events are routed.

### Input Modes

The TUI transitions between various `InputMode` states to handle focused interactions:

| InputMode | Purpose |
|-----------|---------|
| `Normal` | Default navigation and table interaction. |
| `Search` | Focused text input for model filtering. |
| `Simulation` | Hardware override popup (RAM/VRAM/Cores). |
| `Plan` | Dedicated view for procurement planning and upgrade paths. |
| `FilterPopup` | Range filters (Params Min/Max, Mem % Min/Max). |
| `AdvancedConfig` | Tuning efficiency factors and context caps. |
| `DownloadManager` | Viewing active pulls and download history. |
| `Benchmarks` | Viewing community and local inference benchmarks. |
| `ProviderPopup` | Multi-select filter for model providers. |

**Sources:** [llmfit-tui/src/tui_app.rs:106-127](), [llmfit-tui/src/tui_events.rs:19-40]()

### State Persistence

TUI state is persisted across sessions in `~/.config/llmfit/`:
*   **Filters:** `FilterConfig` handles saving search queries, sort columns, and multi-select states to `filters.json`.
*   **Theme:** The active `Theme` is saved to the config directory.
*   **Downloads:** `DownloadHistory` persists completed download records to `download_history.json` [llmfit-tui/src/tui_app.rs:19]().

## Rendering Pipeline

The `draw()` function in [llmfit-tui/src/tui_ui.rs:26-96]() orchestrates the render frame using a conditional pipeline.

```mermaid
graph TD
    Draw["draw(frame, app)"]
    
    Draw -->|"vertical split"| Layout["Layout::default()<br/>4 vertical constraints"]
    
    Layout --> SystemBar["Area 0: Height 4<br/>draw_system_bar()"]
    Layout --> SearchFilters["Area 1: Height 3<br/>draw_search_and_filters()"]
    Layout --> MainArea["Area 2: Min 10<br/>Conditional View"]
    Layout --> StatusBar["Area 3: Height 2<br/>draw_status_bar()"]
    
    MainArea --> ViewSelect{"Active View?"}
    ViewSelect -->|"Downloads"| DrawDL["draw_downloads()"]
    ViewSelect -->|"Plan"| DrawPlan["draw_plan()"]
    ViewSelect -->|"Compare"| DrawCompare["draw_compare()"]
    ViewSelect -->|"Detail"| DrawDetail["draw_detail()"]
    ViewSelect -->|"Benchmarks"| DrawBench["draw_benchmarks()"]
    ViewSelect -->|"Default"| DrawTable["draw_table()"]
    
    Draw --> Popups["Overlay Popups<br/>draw_filter_popup()<br/>draw_simulation_popup()<br/>etc."]
```

**Sources:** [llmfit-tui/src/tui_ui.rs:35-64](), [llmfit-tui/src/tui_ui.rs:69-95]()

### System Bar & Hardware Detection
The system bar displays real-time hardware status and capability probes. It detects availability for multiple providers:
*   **Ollama:** Checks for local API server [llmfit-tui/src/tui_ui.rs:136-140]().
*   **MLX:** Scans Apple Silicon HF cache [llmfit-tui/src/tui_ui.rs:147-153]().
*   **llama.cpp:** Locates GGUF model directories [llmfit-tui/src/tui_ui.rs:162-172]().
*   **Docker:** Detects Docker Model Runner availability [llmfit-tui/src/tui_ui.rs:181-185]().

### Modal Popups
Popups use `Clear` widgets to overlay the main interface. Key modals include:
*   **Simulation Popup:** Allows overriding `ram_gb`, `vram_gb`, and `cpu_cores` to test models on hypothetical hardware [llmfit-tui/src/tui_app.rs:214-218]().
*   **Filter Popup:** Provides numeric range inputs for parameter counts and memory utilization percentages [llmfit-tui/src/tui_app.rs:131-138]().
*   **Advanced Config:** Exposes global efficiency factors and per-run-mode overhead multipliers like `FactorMoe` or `FactorTp` [llmfit-tui/src/tui_app.rs:177-185]().

## Specialized Modes

### Download Manager
The Download Manager provides a three-pane view: Active Pulls, Provider Configuration, and Download History.
*   **Data Flow:** It uses an asynchronous pipeline. `App::tick_pull()` polls `mpsc` channels for `PullEvent` updates from background threads [llmfit-tui/src/tui_events.rs:9]().
*   **Providers:** Supports downloading via `OllamaProvider`, `LlamaCppProvider` (GGUF), `MlxProvider`, `VllmProvider`, and `DockerModelRunnerProvider` [llmfit-tui/src/tui_app.rs:5-8]().

### Plan Mode
Plan mode visualizes `PlanEstimate` data from `llmfit-core`. It calculates upgrade deltas (e.g., "Add 12GB VRAM") required to reach specific performance targets.
*   **Implementation:** It calls `estimate_model_plan` with a `PlanRequest` containing user-defined target context and quantization [llmfit-tui/src/tui_app.rs:4]().

### Benchmarking Mode
The TUI includes a dedicated view for both local inference benchmarking and viewing community leaderboard data.
*   **Live Bench:** When running a live benchmark, the TUI receives updates via `app.tick_bench()` [llmfit-tui/src/tui_events.rs:10]().
*   **View Modes:** Users can toggle between local results and community data using the `r` key [llmfit-tui/src/tui_events.rs:111-113]().

### Compare Mode
*   **Compare View:** Renders two models side-by-side for direct specification comparison [llmfit-tui/src/tui_ui.rs:58-59]().
*   **Multi-Compare:** An "Excel-like" horizontal scrolling view for comparing many models simultaneously [llmfit-tui/src/tui_ui.rs:56-57]().

## Keyboard Shortcuts (Normal Mode)

| Key | Action | File Reference |
|-----|--------|----------------|
| `/` | Enter Search Mode | [llmfit-tui/src/tui_events.rs:143]() |
| `f` | Cycle Fit Filter (Perfect/Good/Marginal/TooTight) | [llmfit-tui/src/tui_events.rs:146]() |
| `F` | Open Advanced Filter Popup | [llmfit-tui/src/tui_events.rs:149]() |
| `S` | Open Hardware Simulation Popup | [llmfit-tui/src/tui_events.rs:172]() |
| `p` | Open Plan Mode | [llmfit-tui/src/tui_events.rs:164]() |
| `D` | Toggle Download Manager | [llmfit-tui/src/tui_events.rs:201]() |
| `B` | Toggle Benchmarks View | [llmfit-tui/src/tui_events.rs:204]() |
| `t` | Cycle Theme (Dracula, Nord, Gruvbox, etc.) | [llmfit-tui/src/tui_events.rs:161]() |
| `j`/`k` | Navigate model list | [llmfit-tui/src/tui_events.rs:131-132]() |

**Sources:** [llmfit-tui/src/tui_events.rs:46-210]()

## Theme System

The TUI features a semantic color system defined in `theme.rs`. Each `Theme` maps to functional color assignments used by the rendering pipeline to provide visual cues about model fit and runtime status.

| Semantic Color Category | Purpose |
|----------------|---------|
| `FitLevel` | Colors for "Perfect", "Good", "Marginal", and "Too Tight" statuses. |
| `RunMode` | Visual distinction between GPU, CPU, and MoE Offload modes. |
| `Providers` | Specific colors for Ollama, MLX, and llama.cpp indicators. |

**Sources:** [llmfit-tui/src/tui_app.rs:21](), [llmfit-tui/src/tui_ui.rs:27-33]()

---

# Page: Web Dashboard

# Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-web/src/App.jsx](llmfit-web/src/App.jsx)
- [llmfit-web/src/api.js](llmfit-web/src/api.js)
- [llmfit-web/src/components/DetailPanel.jsx](llmfit-web/src/components/DetailPanel.jsx)
- [llmfit-web/src/components/FilterBar.jsx](llmfit-web/src/components/FilterBar.jsx)
- [llmfit-web/src/components/Header.jsx](llmfit-web/src/components/Header.jsx)
- [llmfit-web/src/components/ModelTable.jsx](llmfit-web/src/components/ModelTable.jsx)
- [llmfit-web/src/components/SystemPanel.jsx](llmfit-web/src/components/SystemPanel.jsx)
- [llmfit-web/src/contexts/FilterContext.jsx](llmfit-web/src/contexts/FilterContext.jsx)
- [llmfit-web/src/contexts/I18nContext.jsx](llmfit-web/src/contexts/I18nContext.jsx)
- [llmfit-web/src/contexts/ModelContext.jsx](llmfit-web/src/contexts/ModelContext.jsx)
- [llmfit-web/src/hooks/useModels.js](llmfit-web/src/hooks/useModels.js)
- [llmfit-web/src/hooks/useSystem.js](llmfit-web/src/hooks/useSystem.js)
- [llmfit-web/src/main.jsx](llmfit-web/src/main.jsx)
- [llmfit-web/src/styles.css](llmfit-web/src/styles.css)
- [llmfit-web/src/utils.js](llmfit-web/src/utils.js)

</details>



The **Web Dashboard** is a React-based single-page application (SPA) provided by `llmfit-web`. It is served by the `llmfit serve` command and provides a visual interface for hardware-aware model recommendations, system diagnostics, and hardware planning [llmfit-web/src/App.jsx:72-90]().

## Architecture Overview

The dashboard follows a modern frontend architecture built with React, Vite, and CSS variables for theming [llmfit-web/src/main.jsx:1-11](). It communicates with the `llmfit` binary via a REST API hosted by an `axum` server [llmfit-web/src/api.js:121-187]().

### Component Hierarchy
The UI is organized into several functional panels coordinated by the main `App` component and a set of React Contexts for state management [llmfit-web/src/App.jsx:72-90]().

| Component | Responsibility |
| :--- | :--- |
| `Header` | Handles global actions (refresh, reset filters), theme switching, and locale selection [llmfit-web/src/components/Header.jsx:44-103](). |
| `SystemPanel` | Displays detected hardware (CPU, RAM, GPU) and hosts the hardware simulation form [llmfit-web/src/components/SystemPanel.jsx:15-168](). |
| `FilterBar` | Provides multi-select dropdowns and search inputs for filtering the model list [llmfit-web/src/components/FilterBar.jsx:71-215](). |
| `ModelTable` | Renders the ranked list of models with their fit levels, scores, and performance estimates [llmfit-web/src/components/ModelTable.jsx:12-149](). |
| `DetailPanel` | Shows detailed metadata for the selected model and includes the interactive Hardware Planning tool [llmfit-web/src/components/DetailPanel.jsx:52-238](). |
| `ComparePanel` | Provides a side-by-side comparison of selected models [llmfit-web/src/App.jsx:20-69](). |

### Data Flow and Code Entity Mapping
The following diagram illustrates how natural language user intents map to specific code entities across the frontend and backend.

**User Intent to Code Entity Mapping**
```mermaid
graph TD
    subgraph "User Interface (llmfit-web)"
        UI_Filter["Filter Selection"] -- "updates" --> FilterCtx["FilterContext.jsx"]
        UI_Sim["Simulation Form"] -- "sets" --> ModelCtx["ModelContext.jsx"]
        UI_Table["Model Selection"] -- "triggers" --> useModels["useModels.js"]
    end

    subgraph "API Layer (llmfit-web/src/api.js)"
        fetchModels["fetchModels()"]
        fetchSystem["fetchSystemInfo()"]
        fetchPlan["fetchPlanEstimate()"]
    end

    subgraph "Backend Server (llmfit-tui)"
        ModelsHandler["/api/v1/models"]
        SystemHandler["/api/v1/system"]
        PlanHandler["/api/v1/plan"]
    end

    subgraph "Core Logic (llmfit-core)"
        Ranker["rank_models_by_fit"]
        Hardware["SystemSpecs::detect"]
        Planner["estimate_model_plan"]
    end

    FilterCtx --> fetchModels
    ModelCtx --> fetchSystem
    fetchModels --> ModelsHandler
    fetchSystem --> SystemHandler
    fetchPlan --> PlanHandler
    ModelsHandler --> Ranker
    SystemHandler --> Hardware
    PlanHandler --> Planner
```
Sources: [llmfit-web/src/api.js:128-133](), [llmfit-web/src/hooks/useModels.js:21-48](), [llmfit-web/src/contexts/ModelContext.jsx:20-114]()

## Backend Integration & Embedding

The dashboard is not served from a disk directory at runtime. Instead, the entire frontend build is embedded into the Rust binary during compilation.

1.  **Build Process**: The `llmfit-web` project is built using `npm run build`, generating static assets in a `dist/` folder.
2.  **In-Memory Serving**: The backend server uses a router to resolve requested paths to embedded assets.
3.  **SPA Fallback**: Any route not matching an API endpoint or a specific static file is served the `index.html` to support client-side routing.

Sources: [llmfit-web/src/api.js:121-187](), [llmfit-web/src/main.jsx:7-11]()

## REST API and Hardware Simulation

The dashboard consumes a versioned REST API (`/api/v1/*`). A key feature is the ability to simulate different hardware configurations via query parameters.

### API Endpoints

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/v1/system` | GET | Returns current or simulated hardware specs [llmfit-web/src/api.js:121-126](). |
| `/api/v1/models` | GET | Returns a ranked list of model fits based on filters [llmfit-web/src/api.js:128-133](). |
| `/api/v1/plan` | POST | Generates hardware upgrade paths for a specific model [llmfit-web/src/api.js:160-187](). |
| `/api/v1/download` | POST | Initiates a model pull via a supported provider [llmfit-web/src/api.js:145-153](). |
| `/api/v1/runtimes` | GET | Lists available model runtimes [llmfit-web/src/api.js:135-138](). |

### Hardware Simulation Flow
Simulation allows users to see how models would fit on hypothetical hardware (e.g., "What if I had 64GB of RAM?").

1.  **Frontend State**: The `SystemPanel` maintains a `simulationDraft` [llmfit-web/src/components/SystemPanel.jsx:21-22]().
2.  **Query Parameter Injection**: Functions like `appendSimulationParams` convert the simulation state into `ram_gb`, `vram_gb`, and `cpu_cores` query parameters [llmfit-web/src/api.js:29-46]().
3.  **Backend Override**: The server merges detected system specs with these overrides before passing them to the fitting engine.

**Hardware Simulation Data Flow**
```mermaid
sequenceDiagram
    participant User as User (SystemPanel)
    participant Ctx as ModelContext.jsx
    participant API as api.js (fetchModels)
    participant Srv as Axum Backend
    participant Core as fit.rs (rank_models)

    User->>Ctx: Enter 64GB RAM Override
    User->>Ctx: Click "Apply Simulation"
    Ctx->>API: fetchModels(filters, {ramGb: 64})
    API->>Srv: GET /api/v1/models?ram_gb=64
    Srv->>Core: rank_models_by_fit(simulated_specs, ...)
    Core-->>Srv: Ranked List
    Srv-->>API: JSON Response
    API-->>Ctx: Update Model List
```
Sources: [llmfit-web/src/api.js:29-46](), [llmfit-web/src/components/SystemPanel.jsx:103-167](), [llmfit-web/src/contexts/ModelContext.jsx:48-50]()

## Key Features Implementation

### Model Comparison
The comparison feature allows side-by-side analysis of multiple models. Users select models via checkboxes in the `ModelTable` [llmfit-web/src/components/ModelTable.jsx:89-101](). The `ModelContext` tracks the `compareList` with a maximum limit defined by `MAX_COMPARE` [llmfit-web/src/contexts/ModelContext.jsx:5](). When triggered, the `ComparePanel` renders the selected models' metadata in a comparison matrix [llmfit-web/src/App.jsx:60-61]().

### Hardware Planning Tool
Located within the `DetailPanel`, this tool allows users to specify a target context length and quantization level. It calls the `/api/v1/plan` endpoint via `fetchPlanEstimate` [llmfit-web/src/api.js:160-187](). The UI then renders `HardwareEstimateCard` components to show the hardware requirements for the specified configuration [llmfit-web/src/components/DetailPanel.jsx:22-46]().

### Localization and Theming
The dashboard supports multiple languages (English, Chinese) and a wide variety of themes (e.g., Catppuccin, Nord, Gruvbox) [llmfit-web/src/components/Header.jsx:8-24]().
*   **i18n**: Managed via `I18nProvider`, supporting `en` and `zh-CN` [llmfit-web/src/components/Header.jsx:21-24]().
*   **Theming**: Theme state is persisted in `localStorage` and applied via a `data-theme` attribute on the `document.documentElement` [llmfit-web/src/components/Header.jsx:50-53](). The CSS uses variables to define colors for both light and dark modes [llmfit-web/src/styles.css:10-52]().

Sources: [llmfit-web/src/components/DetailPanel.jsx:132-174](), [llmfit-web/src/components/Header.jsx:44-103](), [llmfit-web/src/contexts/ModelContext.jsx:59-73](), [llmfit-web/src/styles.css:1-52]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-desktop/src/main.rs](llmfit-desktop/src/main.rs)
- [llmfit-desktop/tauri.conf.json](llmfit-desktop/tauri.conf.json)
- [llmfit-desktop/ui/app.js](llmfit-desktop/ui/app.js)
- [llmfit-desktop/ui/styles.css](llmfit-desktop/ui/styles.css)

</details>



The `llmfit-desktop` component is a cross-platform GUI application built using the [Tauri](https://tauri.app/) framework. It provides a visual interface for the `llmfit-core` engine, allowing users to inspect their hardware specifications, browse model compatibility rankings, and manage model downloads via a webview-based UI.

## Architecture Overview

The application follows the standard Tauri architecture, separating the high-performance system logic (Rust) from the presentation layer (HTML/JS/CSS).

### High-Level Data Flow

Title: Desktop Application Data Flow
```mermaid
graph TD
    subgraph "Webview UI Layer (HTML/JS)"
        UI["ui/app.js"]
        I18N["ui/i18n.js"]
        DOM["ui/index.html"]
    end

    subgraph "Tauri Core (Rust)"
        CMD["src/main.rs: Tauri Commands"]
        STATE["AppState Struct"]
        BRIDGE["tauri::generate_handler!"]
    end

    subgraph "Core Logic (llmfit-core)"
        DET["SystemSpecs::detect()"]
        DB["ModelDatabase::new()"]
        FIT["ModelFit::analyze()"]
        PROV["OllamaProvider"]
    end

    UI -- "invoke('get_system_specs')" --> BRIDGE
    UI -- "invoke('get_model_fits')" --> BRIDGE
    BRIDGE --> CMD
    
    CMD -- "Call" --> DET
    CMD -- "Query" --> DB
    CMD -- "Calculate" --> FIT
    CMD -- "Download" --> PROV
    
    DET -- "SystemInfo" --> UI
    FIT -- "Vec<ModelFitInfo>" --> UI
```
Sources: [llmfit-desktop/src/main.rs:62-205](), [llmfit-desktop/ui/app.js:1-134]()

## Tauri Backend Implementation

The backend is implemented in `llmfit-desktop/src/main.rs`. It manages the application state and exposes several "commands" to the frontend.

### State Management
The application maintains an `AppState` struct which is injected into Tauri commands using `tauri::State`. This state holds the `OllamaProvider` and a `Mutex` protected `PullHandle` for tracking active downloads [llmfit-desktop/src/main.rs:57-60]().

### Core Commands

| Command | Description | Return Type |
| :--- | :--- | :--- |
| `get_system_specs` | Triggers hardware detection via `llmfit-core` [llmfit-desktop/src/main.rs:63-84](). | `SystemInfo` |
| `get_model_fits` | Analyzes the entire model database against current hardware [llmfit-desktop/src/main.rs:87-134](). | `Vec<ModelFitInfo>` |
| `is_ollama_available` | Checks if the Ollama service is reachable [llmfit-desktop/src/main.rs:186-188](). | `bool` |
| `start_pull` | Initiates a model download via the `OllamaProvider` [llmfit-desktop/src/main.rs:137-142](). | `Result<String, String>` |
| `poll_pull` | Polls the `mpsc` receiver in the `PullHandle` for progress updates [llmfit-desktop/src/main.rs:145-183](). | `PullStatus` |

Sources: [llmfit-desktop/src/main.rs:62-188]()

## Frontend UI Layer

The frontend is a vanilla JavaScript application located in the `ui/` directory. It uses `i18n.js` for localization and `app.js` for logic.

### Data Synchronization

Title: UI Update Loop
```mermaid
graph TD
    INIT["window.onload"] --> SPECS["loadSpecs()"]
    SPECS -- "invoke('get_system_specs')" --> RENDER_S["renderSpecs(specs)"]
    
    INIT --> FITS["loadFits()"]
    FITS -- "invoke('get_model_fits')" --> RENDER_T["renderTable(fits)"]
    
    RENDER_T -- "User Click" --> MODAL["showModal(fit)"]
    MODAL -- "Click Download" --> PULL["pullModel(name)"]
    
    PULL -- "setInterval" --> POLL["poll_pull"]
    POLL -- "Progress Update" --> UI_BAR["Update .pull-bar-fill"]
```
Sources: [llmfit-desktop/ui/app.js:68-134](), [llmfit-desktop/ui/app.js:202-230]()

### Key Components

*   **System Panel**: Displays CPU details, RAM availability, and GPU specifications. It dynamically renders "spec cards" for each detected GPU [llmfit-desktop/ui/app.js:28-66]().
*   **Model Table**: A sortable/filterable list of models. It maps internal `FitLevel` and `RunMode` enums to CSS classes (e.g., `fit-perfect`, `mode-gpu`) for visual coding [llmfit-desktop/ui/app.js:80-96]().
*   **Model Modal**: Provides a detailed breakdown of a specific model's fit analysis, including a memory utilization bar and download actions [llmfit-desktop/ui/app.js:98-190]().

## Model Download Pipeline

The desktop app leverages the `ModelProvider` trait from `llmfit-core` to handle asynchronous downloads.

1.  **Initiation**: `start_pull` is called with a model tag. It invokes `state.ollama.start_pull(&model_tag)` and starts a pull thread [llmfit-desktop/src/main.rs:137-142]().
2.  **Tracking**: The resulting `PullHandle` (containing a `std::sync::mpsc::Receiver<PullEvent>`) is stored in the global `AppState` [llmfit-desktop/src/main.rs:139-140]().
3.  **Polling**: The UI calls `poll_pull` every 500ms via `pullInterval` [llmfit-desktop/ui/app.js:18]().
4.  **Event Handling**:
    *   `PullEvent::Progress`: Updates the `PullStatus` with current status and percentage [llmfit-desktop/src/main.rs:149-154]().
    *   `PullEvent::Done`: Returns a "Complete" status with `done: true` [llmfit-desktop/src/main.rs:155-160]().
    *   `PullEvent::Error`: Captures the error string and returns it to the webview [llmfit-desktop/src/main.rs:161-166]().

Sources: [llmfit-desktop/src/main.rs:145-183](), [llmfit-desktop/ui/app.js:202-230]()

## Configuration and Build

The application configuration is defined in `llmfit-desktop/tauri.conf.json`.

*   **Identifier**: `com.llmfit.desktop` [llmfit-desktop/tauri.conf.json:4]().
*   **Window Settings**: The main window is titled "llmfit — LLM Hardware Fitting" with a default size of 1200x800 [llmfit-desktop/tauri.conf.json:17-19]().
*   **Security**: Implements a strict Content Security Policy (CSP) allowing only `'self'` for scripts and styles [llmfit-desktop/tauri.conf.json:24]().
*   **Bundle**: The frontend assets in `./ui` are specified as the `frontendDist` and bundled into the binary at compile time [llmfit-desktop/tauri.conf.json:6]().

Sources: [llmfit-desktop/tauri.conf.json:1-27]()

---

# Page: Architecture & Implementation

# Architecture & Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [llmfit-core/Cargo.toml](llmfit-core/Cargo.toml)
- [llmfit-tui/Cargo.toml](llmfit-tui/Cargo.toml)

</details>



This document provides a technical overview of llmfit's internal architecture, module organization, and implementation details. It covers the high-level system design, workspace layout, module relationships, and the data flow from hardware detection through model analysis to UI rendering.

For detailed documentation of individual subsystems, see the following child pages:
- [System Architecture](#5.1) — High-level layout and module relationships.
- [Core Modules](#5.2) — Implementation details of the Rust core engine.
- [Data Structures](#5.3) — Schema definitions for hardware, models, and fit analysis.
- [TUI Implementation](#5.4) — The interactive terminal state machine and rendering pipeline.
- [REST API & MCP Server](#5.5) — Axum-based HTTP server, Model Context Protocol support, and NATS event publishing.

---

## Workspace Layout

llmfit is organized as a Cargo workspace containing multiple crates and specialized directories. This structure separates the core logic from the various interface implementations.

| Component | Path | Language | Purpose |
|:---|:---|:---|:---|
| **llmfit-core** | `llmfit-core/` | Rust | The "engine" containing hardware detection, model database, and fit analysis. |
| **llmfit-tui** | `llmfit-tui/` | Rust | The primary CLI and TUI binary. Includes the API server, MCP server, and TUI rendering. |
| **llmfit-web** | `llmfit-web/` | React/JS | The web dashboard frontend, served by `llmfit serve`. |
| **llmfit-desktop** | `llmfit-desktop/` | Tauri/Rust | The desktop GUI application wrapping the core engine. |
| **llmfit-python** | `llmfit-python/` | Python/Rust | PyPI package bundling the compiled binary. |

**Sources:** [Cargo.toml:1-4](), [llmfit-tui/Cargo.toml:24-24](), [llmfit-core/Cargo.toml:1-4]()

---

## High-Level Architecture

The architecture follows a layered design where the core logic is agnostic of the presentation layer. The `llmfit-core` crate provides the data models and analysis functions used by all other components.

```mermaid
graph TB
    subgraph "Interfaces (Presentation Layer)"
        tui["llmfit-tui<br/>(CLI / TUI)"]
        web["llmfit-web<br/>(React Dashboard)"]
        desktop["llmfit-desktop<br/>(Tauri GUI)"]
        python["llmfit-python<br/>(Python Wrapper)"]
    end
    
    subgraph "Service Layer"
        api["serve_api.rs<br/>(Axum REST API)"]
        mcp["mcp_server.rs<br/>(MCP Protocol)"]
        nats["async-nats<br/>(Event Publishing)"]
    end

    subgraph "Core Engine (llmfit-core)"
        hardware["hardware.rs<br/>SystemSpecs"]
        models["models.rs<br/>ModelDatabase"]
        fit["fit.rs<br/>ModelFit Engine"]
        plan["plan.rs<br/>Upgrade Planner"]
        providers["providers.rs<br/>ModelProvider Trait"]
    end
    
    subgraph "External Systems"
        ollama["Ollama API"]
        hf["HuggingFace Cache"]
        llama["llama.cpp / GGUF"]
    end
    
    tui --> api
    tui --> mcp
    api --> hardware
    api --> fit
    
    tui --> hardware
    tui --> fit
    tui --> providers
    
    desktop --> hardware
    desktop --> fit
    
    providers --> ollama
    providers --> hf
    providers --> llama
    
    hardware --> fit
    models --> fit
```

**Sources:** [llmfit-tui/src/main.rs:1-40](), [llmfit-tui/Cargo.toml:38-41](), [llmfit-core/Cargo.toml:1-12]()

---

## Data Flow: Natural Language to Code Entities

To bridge the gap between user concepts and implementation, the following diagrams map system features to specific code entities (structs, functions, and files).

### 1. Hardware Detection & Simulation Flow
When a user runs `llmfit system` or uses `--memory` overrides, the data flows through these specific entities:

```mermaid
graph LR
    subgraph "User Input"
        cli_flag["--memory 24G"]
        auto["Auto-detect"]
    end

    subgraph "Code Entity Space"
        spec_struct["SystemSpecs struct<br/>(hardware.rs)"]
        detect_fn["detect_system_specs()<br/>(hardware.rs)"]
        gpu_info["GpuInfo struct<br/>(hardware.rs)"]
        cli_parse["Cli::parse()<br/>(main.rs)"]
    end

    cli_flag --> cli_parse
    auto --> detect_fn
    detect_fn --> gpu_info
    gpu_info --> spec_struct
    cli_parse --> spec_struct
```
**Sources:** [llmfit-tui/src/main.rs:15-30](), [llmfit-core/Cargo.toml:21-21]()

### 2. Model Fitting & Scoring Pipeline
The process of determining if a model fits on a specific hardware configuration is handled by the following pipeline:

```mermaid
graph TD
    subgraph "Input Entities"
        db["ModelDatabase<br/>(models.rs)"]
        specs["SystemSpecs<br/>(hardware.rs)"]
    end

    subgraph "Processing Entities"
        analyze["ModelFit::analyze()<br/>(fit.rs)"]
        run_mode["RunMode enum<br/>(fit.rs)"]
        scores["ScoreComponents struct<br/>(fit.rs)"]
    end

    subgraph "Output Entities"
        fit_lvl["FitLevel enum<br/>(fit.rs)"]
        rank_fn["rank_models_by_fit()<br/>(fit.rs)"]
    end

    db --> analyze
    specs --> analyze
    analyze --> run_mode
    analyze --> scores
    scores --> fit_lvl
    fit_lvl --> rank_fn
```
**Sources:** [llmfit-tui/src/main.rs:16-19](), [llmfit-core/Cargo.toml:18-20]()

---

## Core Module Relationships

The core logic is divided into specialized modules within `llmfit-core`. These modules are designed to be composable and reusable across different frontends.

| Module | Key Code Symbols | Responsibility |
|:---|:---|:---|
| `hardware.rs` | `SystemSpecs`, `GpuInfo`, `GpuBackend` | Probing hardware (NVIDIA, AMD, Apple, Intel) and managing overrides. |
| `models.rs` | `LlmModel`, `ModelDatabase` | Managing the catalog of models embedded via `include_str!`. |
| `fit.rs` | `ModelFit`, `FitLevel`, `ScoreComponents` | Calculating memory requirements and quality/speed scores. |
| `plan.rs` | `PlanEstimate`, `UpgradeDelta` | Estimating hardware needs for models that don't currently fit. |
| `providers.rs` | `ModelProvider`, `PullHandle` | Abstracting external runtimes (Ollama, MLX, llama.cpp). |

**Sources:** [llmfit-tui/Cargo.toml:24-24](), [llmfit-core/Cargo.toml:1-12]()

---

## Execution Modes

llmfit supports multiple execution paths through the `llmfit-tui` binary:

1.  **CLI Path**: One-shot execution. The `main.rs` parses arguments via `clap`, calls core functions, and outputs formatted text or JSON.
2.  **TUI Path**: Interactive event loop. Triggered when no subcommand is provided. It manages a stateful loop of event handling and rendering.
3.  **Service Path**: Long-running process. Triggered via `llmfit serve`, launching the Axum API, MCP server, and optionally NATS event publishing.

**Sources:** [llmfit-tui/src/main.rs:15-40](), [llmfit-tui/Cargo.toml:25-25](), [llmfit-tui/Cargo.toml:38-41]()

---

## API & Dashboard Integration

The `llmfit serve` command launches a multi-protocol server infrastructure:

- **REST API**: An Axum-based server providing endpoints for system specs and model recommendations.
- **MCP Server**: Implements the Model Context Protocol, allowing LLMs to use llmfit as a tool for hardware-aware recommendations.
- **NATS Integration**: If the `nats` feature is enabled, the server can publish system and model events to a NATS cluster.
- **Web Dashboard**: The `llmfit-web` React frontend is served as static assets by the Axum server.

For details, see [REST API & MCP Server](#5.5).

**Sources:** [llmfit-tui/Cargo.toml:21-21](), [llmfit-tui/Cargo.toml:38-41]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [llmfit-core/Cargo.toml](llmfit-core/Cargo.toml)
- [llmfit-tui/Cargo.toml](llmfit-tui/Cargo.toml)

</details>



## Purpose and Scope

This document describes the high-level architecture of `llmfit`, a hardware-aware LLM recommendation tool. It details the workspace layout, the multi-component structure, and the data flow from hardware detection through model analysis to UI rendering across multiple interfaces (TUI, Web, Desktop, and CLI).

---

## Workspace Layout

`llmfit` is organized as a Cargo workspace containing multiple packages and directories that separate core logic from various user interfaces and language bindings.

| Component | Path | Language | Responsibility |
|-----------|------|----------|----------------|
| **llmfit-core** | `llmfit-core/` | Rust | Hardware detection, model fitting algorithms, scoring logic, and provider abstractions. |
| **llmfit-tui** | `llmfit-tui/` | Rust | The primary terminal user interface and command-line entry point. |
| **llmfit-web** | `llmfit-web/` | React/JS | A web-based dashboard for model exploration, served by the core API. |
| **llmfit-desktop** | `llmfit-desktop/` | Rust/TS | A Tauri-based desktop application wrapping the core logic. |
| **llmfit-python** | `llmfit-python/` | Python | A PyPI-distributed wrapper that bundles the compiled Rust binary. |

Sources: [Cargo.toml:1-3](), [llmfit-tui/Cargo.toml:24-24](), [README.md:21-33]()

---

## High-Level Architecture

The system follows a layered architecture where the core logic is isolated from the presentation layers.

```mermaid
graph TB
    subgraph "Interface Layer"
        TUI["llmfit-tui<br/>(Terminal UI)"]
        WEB["llmfit-web<br/>(React Dashboard)"]
        DESKTOP["llmfit-desktop<br/>(Tauri App)"]
        CLI["CLI Commands<br/>(llmfit-tui binary)"]
    end
    
    subgraph "Service Layer"
        API["REST API Server<br/>(axum in llmfit-core)"]
    end
    
    subgraph "Core Business Logic (llmfit-core)"
        HW["Hardware Detection<br/>(hardware.rs)"]
        FIT["Fit Analysis & Scoring<br/>(fit.rs)"]
        MODELS["Model Database<br/>(models.rs)"]
        PROVIDERS["Model Providers<br/>(providers.rs)"]
    end
    
    subgraph "Data & External"
        DB["Embedded Catalog<br/>(hf_models.json)"]
        RUNTIMES["Local Runtimes<br/>(Ollama, MLX, etc.)"]
    end

    TUI --> HW
    TUI --> FIT
    CLI --> HW
    CLI --> FIT
    
    DESKTOP --> API
    WEB --> API
    
    API --> HW
    API --> FIT
    
    FIT --> HW
    FIT --> MODELS
    MODELS --> DB
    
    PROVIDERS --> RUNTIMES
    TUI --> PROVIDERS
```

**Architecture: System-Wide Component Relationships**

Sources: [Cargo.toml:1-3](), [llmfit-tui/Cargo.toml:24-41](), [README.md:21-28]()

---

## Data Flow: From Hardware to UI

The application lifecycle follows a specific data flow pipeline to transform raw hardware specs into ranked model recommendations.

### 1. Hardware Detection Phase
The system initiates by querying the physical environment. `llmfit-core` utilizes the `sysinfo` crate and platform-specific tools like `nvidia-smi` or `system_profiler` to populate the `SystemSpecs` struct.

### 2. Model Analysis Phase
The `ModelDatabase` loads the embedded `hf_models.json`. For each model, `ModelFit::analyze()` is called, taking the `SystemSpecs` as input. This calculates:
- **Run Mode**: Determines if the model runs on GPU, CPU, or via MoE Offloading.
- **Quantization**: Selects the highest quality quantization (e.g., Q8_0, Q4_K_M) that fits the available VRAM/RAM.
- **Scoring**: Computes a composite score based on Quality, Speed (TPS), Fit level, and Context length.

### 3. Rendering Phase
The analyzed `ModelFit` objects are passed to the active UI component.
- In **TUI mode**, `tui_ui.rs` renders these into `ratatui` widgets.
- In **Web/Desktop mode**, the `axum` server serializes these into JSON for the React frontend.

```mermaid
flowchart LR
    subgraph "Detection"
        A["SystemSpecs::detect()"]
    end
    
    subgraph "Analysis"
        B["ModelDatabase::load()"]
        C["ModelFit::analyze(specs, model)"]
        D["Scoring Engine"]
    end
    
    subgraph "Presentation"
        E["TUI Rendering"]
        F["JSON API / Web UI"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
```

**Data Flow: Recommendation Pipeline**

Sources: [README.md:92-131](), [README.md:133-185](), [llmfit-core/Cargo.toml:21-21]()

---

## Module Relationships (llmfit-core)

The internal structure of the core library defines how hardware, models, and providers interact.

| Module | Key Code Entities | Responsibility |
|--------|-------------------|----------------|
| `hardware` | `SystemSpecs`, `GpuInfo` | Probing CPU, RAM, and GPU (NVIDIA, AMD, Intel, Apple). |
| `models` | `LlmModel`, `ModelDatabase` | Schema for the model catalog and compile-time data embedding. |
| `fit` | `ModelFit`, `FitLevel`, `RunMode` | The logic for calculating memory requirements and performance scores. |
| `providers` | `ModelProvider` (trait), `OllamaProvider` | Abstraction for interacting with local LLM runtimes. |
| `serve_api` | `serve_api()` | Axum-based HTTP server providing the REST interface. |

```mermaid
classDiagram
    class SystemSpecs {
        +total_ram: u64
        +gpus: Vec~GpuInfo~
        +detect() SystemSpecs
    }
    class LlmModel {
        +name: String
        +parameters: f32
        +quantizations: Vec~Quantization~
    }
    class ModelFit {
        +fit_level: FitLevel
        +estimated_tps: f32
        +analyze(SystemSpecs, LlmModel) ModelFit
    }
    class ModelProvider {
        <<interface>>
        +is_available() bool
        +installed_models() Vec~String~
    }
    
    ModelFit ..> SystemSpecs : uses
    ModelFit ..> LlmModel : analyzes
    ModelProvider <|-- OllamaProvider : implements
```

**Natural Language to Code Entity Mapping**

Sources: [README.md:133-185](), [README.md:214-235](), [llmfit-core/Cargo.toml:15-24]()

---

## Interface Specifics

### Terminal User Interface (llmfit-tui)
The TUI is built using an event-driven state machine.
- **`tui_app.rs`**: Manages the application state (search queries, filters, selected models).
- **`tui_events.rs`**: Handles keyboard input via `crossterm`.
- **`tui_ui.rs`**: A stateless rendering pipeline that draws the UI based on the current `App` state.

### Web Dashboard & API (llmfit-web)
When `llmfit serve` is executed:
1. An `axum` server starts in `llmfit-core`.
2. It serves a REST API (e.g., `/api/v1/models`) that returns analyzed `ModelFit` data.
3. The React-based `llmfit-web` (built into the binary) is served at the root, providing a graphical view of the recommendations.

Sources: [llmfit-tui/Cargo.toml:32-33](), [llmfit-tui/Cargo.toml:38-39](), [README.md:92-131](), [README.md:214-235]()

---

# Page: Core Modules

# Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-core/src/analysis.rs](llmfit-core/src/analysis.rs)
- [llmfit-core/src/fit.rs](llmfit-core/src/fit.rs)
- [llmfit-core/src/hardware.rs](llmfit-core/src/hardware.rs)
- [llmfit-core/src/lib.rs](llmfit-core/src/lib.rs)
- [llmfit-core/src/models.rs](llmfit-core/src/models.rs)
- [llmfit-core/src/plan.rs](llmfit-core/src/plan.rs)
- [llmfit-core/src/providers.rs](llmfit-core/src/providers.rs)
- [llmfit-tui/src/tui_events.rs](llmfit-tui/src/tui_events.rs)

</details>



This page provides detailed documentation of the core Rust modules in `llmfit-core` that implement the system's business logic: `hardware.rs`, `models.rs`, `fit.rs`, `plan.rs`, `providers.rs`, `analysis.rs`, `update.rs`, and `lib.rs`. These modules form the foundation of hardware detection, model database management, compatibility analysis, and provider integration.

## Module Overview

The core library is structured as a collection of specialized modules exposed via `lib.rs`.

Title: Core Module Dependency Graph
```mermaid
graph TB
    subgraph "llmfit-core"
        lib["lib.rs<br/>Public API"]
        hardware["hardware.rs<br/>SystemSpecs Detection"]
        models["models.rs<br/>ModelDatabase & LlmModel"]
        fit["fit.rs<br/>ModelFit Analysis & Scoring"]
        plan["plan.rs<br/>Upgrade Planning & KV Quant"]
        providers["providers.rs<br/>ModelProvider Trait & Impls"]
        analysis["analysis.rs<br/>InstalledIndex Aggregation"]
        update["update.rs<br/>HF Hub Sync & Cache"]
    end
    
    fit --> hardware
    fit --> models
    plan --> fit
    plan --> hardware
    plan --> models
    analysis --> providers
    update --> models
    providers --> models
    lib --> fit
    lib --> hardware
    lib --> models
    lib --> plan
    lib --> providers
    lib --> update
    lib --> analysis
```

**Sources:** [llmfit-core/src/lib.rs:1-26]()

| Module | Primary Responsibility | Key Exports |
|--------|----------------------|-------------|
| `hardware.rs` | Cross-platform hardware probing | `SystemSpecs`, `GpuBackend`, `GpuInfo` |
| `models.rs` | Model catalog and quant math | `ModelDatabase`, `LlmModel`, `UseCase` |
| `fit.rs` | Compatibility scoring and TPS estimation | `ModelFit`, `FitLevel`, `RunMode`, `CalcConfig` |
| `plan.rs` | Hardware upgrade and KV cache analysis | `PlanEstimate`, `UpgradeDelta`, `KvQuantAlternative` |
| `providers.rs` | External runtime integration | `ModelProvider`, `OllamaProvider`, `MlxProvider` |
| `analysis.rs` | Parallel discovery of local models | `InstalledIndex`, `build_model_fits` |
| `update.rs` | HuggingFace metadata synchronization | `update_model_cache`, `load_cache` |

## Hardware Detection (`hardware.rs`)

The hardware module detects system specifications across Windows, macOS, and Linux. It provides a unified `SystemSpecs` struct representing the machine's inference capacity.

### Detection Flow
The `SystemSpecs::detect()` function initializes a `sysinfo` state and then cascades through vendor-specific GPU probes.

Title: System Hardware Detection Pipeline
```mermaid
graph TD
    start["SystemSpecs::detect()"] --> sysinfo["sysinfo::System::new_all()"]
    sysinfo --> mem["Detect RAM<br/>(with available_ram_fallback)"]
    mem --> gpus["detect_all_gpus()"]
    
    subgraph "GPU Probing"
        gpus --> nv["NVIDIA: detect_nvidia_gpus()"]
        gpus --> amd["AMD: detect_amd_gpu_rocm_info()"]
        gpus --> win["Windows: detect_gpu_windows_info()"]
        gpus --> apple["Apple: detect_apple_gpu_info()"]
    end
    
    nv --> sort["Sort by VRAM Descending"]
    amd --> sort
    win --> sort
    apple --> sort
    
    sort --> primary["Identify Primary GPU<br/>(Best for inference)"]
```

**Sources:** [llmfit-core/src/hardware.rs:67-132](), [llmfit-core/src/hardware.rs:138-181]()

### Key Implementation Details
*   **Unified Memory:** Detects Apple Silicon and AMD APUs (Ryzen AI MAX) where system RAM is shared with the GPU. For these APUs, `is_amd_unified_memory_apu` triggers a total system RAM override [llmfit-core/src/hardware.rs:182-185]().
*   **VRAM Summation:** For multi-GPU setups (e.g., 2x RTX 3090), `total_gpu_vram_gb` is calculated to support tensor-parallel fit estimates [llmfit-core/src/hardware.rs:100-106]().
*   **Backends:** Maps hardware to `GpuBackend` variants: `Cuda`, `Metal`, `Rocm`, `Vulkan`, `Sycl`, `Ascend`, or CPU architectures (`CpuArm`, `CpuX86`) [llmfit-core/src/hardware.rs:6-30]().

## Model Database (`models.rs`)

This module defines the `LlmModel` schema and the `ModelDatabase` which holds the catalog.

### Quantization Hierarchy
`llmfit` uses hardcoded bit-per-parameter (BPP) and quality penalty tables to estimate memory and quality across different quantization levels.

| Quant Level | BPP (Weight) | Quality Penalty | Speed Multiplier |
|-------------|--------------|-----------------|------------------|
| F16 / BF16  | 2.0          | 0.0             | 0.6              |
| Q8_0        | 1.0          | 0.0             | 0.8              |
| Q4_K_M      | 0.5          | -5.0            | 1.15             |
| Q2_K        | 0.25         | -12.0           | 1.35             |

**Sources:** [llmfit-core/src/models.rs:38-59](), [llmfit-core/src/models.rs:63-84](), [llmfit-core/src/models.rs:87-112]()

### Generation Parsing
The `parse_generation` function extracts model versions (e.g., Llama 3.1, Qwen 2.5) from architecture strings and names to assist in quality scoring [llmfit-core/src/models.rs:118-152]().

## Fit Analysis & Scoring (`fit.rs`)

The `fit` module is the core engine that calculates how a model will perform on detected hardware.

### Scoring Logic
The system computes a multi-dimensional `ScoreComponents` struct (0-100) based on weights defined in `ScoringWeights` [llmfit-core/src/fit.rs:70-105]():
1.  **Quality:** Parameter count + model family reputation + quantization penalty [llmfit-core/src/fit.rs:192]().
2.  **Speed:** Estimated tokens/sec (TPS) normalized against a target [llmfit-core/src/fit.rs:193]().
3.  **Fit:** Memory utilization efficiency (penalizes being too close to the limit or having too much wasted headroom) [llmfit-core/src/fit.rs:195]().
4.  **Context:** Capability vs. the required context window [llmfit-core/src/fit.rs:197]().

### Run Mode Selection
The engine determines the most efficient `RunMode` for a model:
*   **Gpu:** Fully loaded into VRAM [llmfit-core/src/fit.rs:181]().
*   **MoeOffload:** MoE active experts in VRAM, others in RAM [llmfit-core/src/fit.rs:182]().
*   **CpuOffload:** Partial GPU offload, spills to system RAM [llmfit-core/src/fit.rs:183]().
*   **TensorParallel:** Distributed via NCCL across cluster nodes [llmfit-core/src/fit.rs:186]().

**Sources:** [llmfit-core/src/fit.rs:180-187](), [llmfit-core/src/fit.rs:189-199]()

## Planning & Upgrades (`plan.rs`)

`plan.rs` provides the "What-if" analysis used by the TUI's Plan Mode and the CLI `plan` command.

### Upgrade Deltas
The `estimate_model_plan` function calculates `UpgradeDelta` objects, suggesting specific hardware changes (e.g., `add_gb` VRAM) to move a model from `TooTight` to a higher `FitLevel` [llmfit-core/src/plan.rs:81-88]().

### KV Cache Alternatives
It evaluates the impact of KV cache quantization (`KvQuant`) on total memory footprint, generating `KvQuantAlternative` entries to show potential `savings_fraction` vs the fp16 baseline [llmfit-core/src/plan.rs:98-110]().

## Model Providers (`providers.rs`)

This module implements the `ModelProvider` trait for interacting with local LLM runtimes.

Title: Model Provider Class Diagram
```mermaid
classDiagram
    class ModelProvider {
        <<interface>>
        +name() str
        +is_available() bool
        +installed_models() HashSet
        +start_pull(tag) PullHandle
    }
    class OllamaProvider {
        -base_url: String
        -fallback_url: Option<String>
        +delete_model(tag)
        +detect_with_installed()
    }
    class MlxProvider {
        -hf_cache_path: PathBuf
    }
    class LlamaCppProvider {
        -executable_path: PathBuf
    }
    ModelProvider <|-- OllamaProvider
    ModelProvider <|-- MlxProvider
    ModelProvider <|-- LlamaCppProvider
```

**Sources:** [llmfit-core/src/providers.rs:13-27](), [llmfit-core/src/providers.rs:50-56]()

### Provider Details
*   **OllamaProvider:** Communicates via REST API. Includes IPv6 to IPv4 fallback logic in `detect_with_installed` for `localhost` [llmfit-core/src/providers.rs:183-199]().
*   **Pull Interface:** Uses `PullHandle` and an `mpsc::Receiver<PullEvent>` to stream download progress (`Progress`, `Done`, `Error`) back to the UI [llmfit-core/src/providers.rs:31-44]().

## Analysis & Discovery (`analysis.rs`)

The `analysis` module provides the `InstalledIndex` to aggregate models across all providers.

### Parallel Discovery
`InstalledIndex::detect_all()` uses `std::thread::scope` to spawn parallel probes for Ollama, MLX, Llama.cpp, Docker, LM Studio, and vLLM. This prevents a single slow provider from blocking the entire UI [llmfit-core/src/analysis.rs:53-83]().

### Model Fitting
`build_model_fits` takes the aggregated `InstalledIndex` and maps it onto the `ModelDatabase` to produce a list of `ModelFit` results with the `installed` flag correctly set [llmfit-core/src/analysis.rs:141-160]().

**Sources:** [llmfit-core/src/analysis.rs:16-28](), [llmfit-core/src/analysis.rs:53-98]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-core/src/analysis.rs](llmfit-core/src/analysis.rs)
- [llmfit-core/src/fit.rs](llmfit-core/src/fit.rs)
- [llmfit-core/src/hardware.rs](llmfit-core/src/hardware.rs)
- [llmfit-core/src/plan.rs](llmfit-core/src/plan.rs)
- [llmfit-core/src/providers.rs](llmfit-core/src/providers.rs)

</details>



This document provides technical documentation of the core data structures used throughout llmfit. These structures form the foundation for hardware detection, model representation, fit analysis, and provider integration.

## Overview

The llmfit architecture is built around several primary data structures organized into four domains:

1.  **Hardware Domain**: `SystemSpecs`, `GpuInfo`, and `GpuBackend` represent detected system capabilities.
2.  **Model Domain**: `LlmModel`, `UseCase`, `ModelFormat`, and `ModelDatabase` represent the LLM catalog.
3.  **Analysis & Planning**: `ModelFit`, `FitLevel`, `RunMode`, `ScoreComponents`, `PlanEstimate`, `PlanRunPath`, and `UpgradeDelta` represent compatibility analysis and hardware procurement planning.
4.  **Provider Domain**: `ModelProvider` trait, `PullHandle`, `PullEvent`, and `InstalledIndex` manage integration and discovery across external runtimes like Ollama and MLX.

## Hardware Detection Structures

### GpuBackend Enum
The `GpuBackend` enum identifies the acceleration backend available on the system, which directly impacts inference speed estimation and provider compatibility.

```mermaid
classDiagram
    class "GpuBackend" {
        <<enumeration>>
        "Cuda"
        "Metal"
        "Rocm"
        "Vulkan"
        "Sycl"
        "CpuArm"
        "CpuX86"
        "Ascend"
        +label() &str
    }
```

**Sources**: [llmfit-core/src/hardware.rs:6-30]()

### GpuInfo and SystemSpecs
`GpuInfo` represents an individual accelerator, while `SystemSpecs` aggregates the entire machine's state, including CPU, RAM, and multi-GPU configurations.

| Struct | Purpose | Key Fields |
| :--- | :--- | :--- |
| `GpuInfo` | Individual GPU metadata | `name`, `vram_gb`, `backend`, `count`, `unified_memory` |
| `SystemSpecs` | Global system state | `total_ram_gb`, `total_gpu_vram_gb`, `gpus: Vec<GpuInfo>`, `backend`, `cluster_mode` |

**Key Functions**:
*   `SystemSpecs::detect()`: Orchestrates multi-vendor detection logic [llmfit-core/src/hardware.rs:67-133]().
*   `detect_all_gpus()`: Aggregates results from `nvidia-smi`, `rocm-smi`, sysfs, and Windows WMI [llmfit-core/src/hardware.rs:138-170]().

**Sources**: [llmfit-core/src/hardware.rs:34-64]()

## Model Representation Structures

### LlmModel Struct
The `LlmModel` struct represents a model in the catalog. It includes metadata for Mixture-of-Experts (MoE) architectures, distinguishing between total and active parameters for accurate VRAM vs. compute estimation.

```mermaid
classDiagram
    class "LlmModel" {
        +String "name"
        +String "parameter_count"
        +Option~u64~ "parameters_raw"
        +u32 "context_length"
        +UseCase "use_case"
        +bool "is_moe"
        +Option~u64~ "active_parameters"
        +params_b() f64
    }
```

**Sources**: [llmfit-core/src/models.rs:193-228]()

### ModelFormat and Capability
*   **ModelFormat**: Identifies the weight format (GGUF, AWQ, GPTQ, MLX, Safetensors) [llmfit-core/src/models.rs:173-184]().
*   **Capability**: Enumerates model features like `Vision` or `ToolUse`, often inferred from the model name [llmfit-core/src/models.rs:113-170]().

## Analysis & Scoring Structures

### ModelFit and ScoreComponents
`ModelFit` is the primary output of the recommendation engine. It combines a model with a specific system's capability to determine if it fits and how well it will perform.

| Component | Logic |
| :--- | :--- |
| `FitLevel` | Classification: `Perfect`, `Good`, `Marginal`, `TooTight` [llmfit-core/src/fit.rs:170-175](). |
| `RunMode` | Execution path: `Gpu`, `MoeOffload`, `CpuOffload`, `CpuOnly`, `TensorParallel` [llmfit-core/src/fit.rs:180-186](). |
| `ScoreComponents` | Multi-dimensional scoring: `quality`, `speed`, `fit`, `context` [llmfit-core/src/fit.rs:190-199](). |

**Sources**: [llmfit-core/src/fit.rs:169-223]()

### Planning and Upgrades
When a user wants to "plan" for a model that doesn't currently fit, the `PlanEstimate` structure describes what is needed.

*   **PlanEstimate**: A comprehensive report including `HardwareEstimate` (min/rec), `PathEstimate` (feasibility per run mode), and `UpgradeDelta` [llmfit-core/src/plan.rs:113-130]().
*   **PlanRunPath**: A simplified execution path for planning: `Gpu`, `CpuOffload`, or `CpuOnly` [llmfit-core/src/plan.rs:45-49]().
*   **UpgradeDelta**: Specifically calculates the "gap" (e.g., "Add 12GB VRAM") to reach a target `FitLevel` [llmfit-core/src/plan.rs:81-88]().
*   **KvQuantAlternative**: Shows memory savings for using 4-bit or 8-bit KV cache quantization (e.g., FlashAttention/TurboQuant) [llmfit-core/src/plan.rs:98-110]().

## Provider Integration Structures

### ModelProvider Trait
The `ModelProvider` trait abstracts the underlying LLM runtime (Ollama, MLX, llama.cpp, etc.).

```mermaid
classDiagram
    class "ModelProvider" {
        <<trait>>
        +name() &str
        +is_available() bool
        +installed_models() HashSet~String~
        +start_pull(model_tag) Result~PullHandle~
    }
    class "OllamaProvider" {
        -String "base_url"
        +detect_with_installed()
    }
    "ModelProvider" <|-- "OllamaProvider"
```

**Sources**: [llmfit-core/src/providers.rs:13-27]()

### PullHandle and PullEvent
Used for asynchronous model downloads. `PullHandle` contains a thread-safe receiver for `PullEvent` updates.

*   **PullEvent**: Can be `Progress` (with percentage), `Done`, or `Error` [llmfit-core/src/providers.rs:37-44]().

**Sources**: [llmfit-core/src/providers.rs:31-44]()

### InstalledIndex
The `InstalledIndex` aggregates sets of installed models from all providers in parallel, serving as a single source of truth for the UI [llmfit-core/src/analysis.rs:16-28]().

**Sources**: [llmfit-core/src/analysis.rs:53-98]()

## Data Flow Diagrams

### Natural Language to Code Entity Mapping: Hardware Detection
This diagram bridges the conceptual hardware detection process to the specific Rust entities that implement it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Detect my GPU'"]
        B["'Check VRAM'"]
        C["'Identify Backend'"]
    end

    subgraph "Code Entity Space"
        D["SystemSpecs::detect()"]
        E["GpuInfo struct"]
        F["GpuBackend enum"]
        G["detect_all_gpus()"]
    end

    A --- D
    B --- E
    C --- F
    D --> G
    G --> E
    E --> F
```

**Sources**: [llmfit-core/src/hardware.rs:43-133]()

### Natural Language to Code Entity Mapping: Fit Analysis
This diagram maps the user's intent to the analysis data structures and functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["'Will Llama 3 fit?'"]
        I["'How fast is it?'"]
        J["'Is it good quality?'"]
    end

    subgraph "Code Entity Space"
        K["ModelFit struct"]
        L["FitLevel enum"]
        M["ScoreComponents.speed"]
        N["ScoreComponents.quality"]
        O["ModelFit::analyze_with_forced_runtime()"]
    end

    H --- L
    I --- M
    J --- N
    H --- O
    O --> K
    K --> L
    K --> M
    K --> N
```

**Sources**: [llmfit-core/src/fit.rs:170-206](), [llmfit-core/src/analysis.rs:141-160]()

---

# Page: TUI Implementation

# TUI Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-core/data/baselines.json](llmfit-core/data/baselines.json)
- [llmfit-core/data/benchmarks.yaml](llmfit-core/data/benchmarks.yaml)
- [llmfit-core/src/bench.rs](llmfit-core/src/bench.rs)
- [llmfit-core/src/lib.rs](llmfit-core/src/lib.rs)
- [llmfit-core/src/quality.rs](llmfit-core/src/quality.rs)
- [llmfit-tui/src/download_history.rs](llmfit-tui/src/download_history.rs)
- [llmfit-tui/src/filter_config.rs](llmfit-tui/src/filter_config.rs)
- [llmfit-tui/src/theme.rs](llmfit-tui/src/theme.rs)
- [llmfit-tui/src/tui_app.rs](llmfit-tui/src/tui_app.rs)
- [llmfit-tui/src/tui_events.rs](llmfit-tui/src/tui_events.rs)
- [llmfit-tui/src/tui_ui.rs](llmfit-tui/src/tui_ui.rs)

</details>



## Purpose and Scope

This document provides technical documentation of `llmfit`'s Terminal User Interface (TUI) implementation, covering its architecture, rendering pipeline, event handling system, and state management. The TUI is built using the `ratatui` framework for rendering and `crossterm` for terminal I/O. It provides an interactive environment for hardware-aware model recommendation, local model management, and hardware simulation.

---

## Architecture Overview

The TUI implementation follows a Model-View-Controller (MVC) inspired pattern across several core modules:

### Module Structure

```mermaid
graph TB
    subgraph "TUI Layer [llmfit-tui]"
        App["tui_app.rs<br/>(App State Machine)"]
        UI["tui_ui.rs<br/>(Stateless Rendering)"]
        Events["tui_events.rs<br/>(Event Handling)"]
        Theme["theme.rs<br/>(Theme System)"]
        History["download_history.rs<br/>(Download Persistence)"]
        Filter["filter_config.rs<br/>(Filter Persistence)"]
    end
    
    subgraph "Core Logic [llmfit-core]"
        Hardware["hardware.rs<br/>(SystemSpecs)"]
        Fit["fit.rs<br/>(ModelFit Analysis)"]
        Providers["providers.rs<br/>(ModelProvider Trait)"]
        Bench["bench.rs<br/>(Inference Benchmarking)"]
    end
    
    Events -->|"Mutates State"| App
    App -->|"Provides Data"| UI
    UI -->|"Reads Colors"| Theme
    App -->|"Polls"| Providers
    App -->|"Uses"| Fit
    App -->|"Loads/Saves"| History
    App -->|"Triggers"| Bench
```

**Module Responsibilities:**

| Module | File | Responsibility |
|--------|------|----------------|
| **App State** | `tui_app.rs` | Maintains the `App` struct, which acts as the central state machine. Handles filtering, sorting, and provider orchestration. [llmfit-tui/src/tui_app.rs:26-103]() |
| **Rendering** | `tui_ui.rs` | Contains the `draw` function and sub-renderers. It is strictly stateless, reading from `App` to produce `ratatui` frames. [llmfit-tui/src/tui_ui.rs:26-96]() |
| **Event Handling** | `tui_events.rs` | Dispatches keyboard events based on the current `InputMode`. [llmfit-tui/src/tui_events.rs:7-44]() |
| **Theme System** | `theme.rs` | Defines `Theme` and `ThemeColors` structs to provide consistent styling across the interface. [llmfit-tui/src/theme.rs:7-18]() |
| **Persistence** | `filter_config.rs` | Saves and loads user preferences (filters, search, theme) to `~/.config/llmfit/filters.json`. [llmfit-tui/src/filter_config.rs:13-40]() |

**Sources:** [llmfit-tui/src/tui_app.rs:26-103](), [llmfit-tui/src/tui_ui.rs:26-96](), [llmfit-tui/src/tui_events.rs:7-44](), [llmfit-tui/src/theme.rs:7-18](), [llmfit-tui/src/filter_config.rs:13-40]()

---

## State Management & Input Modes

The TUI uses a central `App` struct to track application state. A key component of this state is the `InputMode`, which determines how keyboard events are interpreted.

### Input Mode State Machine

```mermaid
stateDiagram-v2
    [*] --> Normal
    Normal --> Search : "/"
    Search --> Normal : "Enter/Esc"
    Normal --> FilterPopup : "F"
    FilterPopup --> Normal : "Esc"
    Normal --> Simulation : "S"
    Simulation --> Normal : "Esc"
    Normal --> Plan : "p"
    Plan --> Normal : "Esc"
    Normal --> DownloadManager : "D"
    DownloadManager --> Normal : "q/Esc"
    Normal --> Benchmarks : "B"
    Benchmarks --> Normal : "q/Esc"
    
    state Normal {
        [*] --> Navigation
        Navigation --> DetailView : "Enter"
        Navigation --> MultiCompare : "m (mark)"
    }
```

**Key Input Modes:**
- `Normal`: Default mode for navigation and basic filtering [llmfit-tui/src/tui_app.rs:107]().
- `Search`: Focuses the search bar for real-time model filtering [llmfit-tui/src/tui_app.rs:110]().
- `Simulation`: Allows users to override detected RAM/VRAM to test hypothetical hardware [llmfit-tui/src/tui_app.rs:122]().
- `AdvancedConfig`: Modifies efficiency factors and run-mode penalties used by `llmfit-core` [llmfit-tui/src/tui_app.rs:123]().
- `DownloadManager`: Manages active downloads and views history [llmfit-tui/src/tui_app.rs:124]().
- `Benchmarks`: Displays the community leaderboard and local benchmark results [llmfit-tui/src/tui_app.rs:127]().

**Sources:** [llmfit-tui/src/tui_app.rs:106-128](), [llmfit-tui/src/tui_events.rs:19-40]()

---

## Event Handling Pipeline

The `handle_events` function in `tui_events.rs` is the primary entry point for user interaction. It uses `crossterm` to poll for events and delegates handling based on the current `InputMode`.

### Event Dispatch Logic

| Mode | Function | Key Actions |
|------|----------|-------------|
| `Normal` | `handle_normal_mode` | Navigation (`j/k`), cycling filters (`f`), opening modals (`F`, `S`, `L`, `P`), and starting downloads (`d`). [llmfit-tui/src/tui_events.rs:46-165]() |
| `Search` | `handle_search_mode` | Text input, backspace, and clearing search. |
| `Simulation` | `handle_simulation_mode` | Tab between fields (RAM, VRAM, CPU), numeric input. [llmfit-tui/src/tui_app.rs:214-218]() |
| `Plan` | `handle_plan_mode` | Adjust context size, quantization, and target TPS for a specific model plan. [llmfit-tui/src/tui_app.rs:4-8]() |

**Asynchronous Tick:**
Every event loop iteration calls `app.tick_pull()` and `app.tick_bench()` [llmfit-tui/src/tui_events.rs:9-10](). These non-blocking calls poll any active `PullHandle` from providers or background benchmark tasks to update progress bars without freezing the UI.

**Sources:** [llmfit-tui/src/tui_events.rs:7-44](), [llmfit-tui/src/tui_events.rs:46-165](), [llmfit-tui/src/tui_app.rs:214-218]()

---

## Rendering Pipeline

The rendering logic in `tui_ui.rs` is responsible for transforming the `App` state into a visual layout. It uses a `Layout` with four primary vertical constraints:

1. **System Bar**: Displays detected hardware and provider status (Ollama, MLX, etc.) [llmfit-tui/src/tui_ui.rs:38]().
2. **Search & Filters**: Shows the active search query and filter toggles [llmfit-tui/src/tui_ui.rs:39]().
3. **Main Content**: Dynamically switches between the `Table`, `Detail`, `Plan`, `Compare`, `Benchmarks`, or `Download` views [llmfit-tui/src/tui_ui.rs:48-64]().
4. **Status Bar**: Displays keybindings and the currently selected model name [llmfit-tui/src/tui_ui.rs:41]().

### Visual Data Mapping

```mermaid
graph LR
    subgraph "App State (tui_app.rs)"
        Specs["specs: SystemSpecs"]
        Fits["filtered_fits: Vec<ModelFit>"]
        ActiveDL["pull_active: Option<PullHandle>"]
        BenchRes["bench_results: Vec<BenchResult>"]
    end
    
    subgraph "UI Widgets (tui_ui.rs)"
        SysBar["draw_system_bar()"]
        ModelTable["draw_table()"]
        DLPanel["draw_downloads()"]
        BenchView["draw_benchmarks()"]
    end
    
    Specs --> SysBar
    Fits --> ModelTable
    ActiveDL --> DLPanel
    BenchRes --> BenchView
```

**Sources:** [llmfit-tui/src/tui_ui.rs:26-96](), [llmfit-tui/src/tui_ui.rs:98-134]()

---

## Filter and Sort Logic

The TUI provides complex filtering capabilities to narrow down the model catalog. These are persisted in `filters.json`.

### Filter Hierarchy
1. **Fit Filter**: Filters by `FitLevel` (e.g., Perfect, Runnable, Too Tight) [llmfit-tui/src/tui_app.rs:132]().
2. **Availability Filter**: Filters models based on whether they are already installed in a local runtime [llmfit-tui/src/tui_ui.rs:15]().
3. **Search Query**: Substring matching against model names and providers.
4. **Range Filters**: Min/Max parameters and memory utilization percentages, managed via the `FilterPopup` [llmfit-tui/src/tui_app.rs:130-138]().

### Sorting
Models can be sorted by any column in the table (Score, TPS, Params, etc.) via `SortColumn`. The `app.cycle_sort_column()` function rotates through these options [llmfit-tui/src/tui_events.rs:158]().

**Sources:** [llmfit-tui/src/tui_app.rs:130-162](), [llmfit-tui/src/filter_config.rs:12-40]()

---

## Download Lifecycle & Capability Probing

The TUI manages model downloads through an asynchronous pipeline.

1. **Capability Probing**: On startup, background threads are spawned to detect providers (Ollama, MLX, Docker, etc.) and their installed models. Messages are sent back to the main TUI via `ProviderDetectionMsg` [llmfit-tui/src/tui_app.rs:76-103]().
2. **Provider Selection**: When a user triggers a download, the TUI identifies compatible providers.
3. **Download Execution**: The `App` spawns a background task via the `ModelProvider` trait, returning a `PullHandle` [llmfit-tui/src/tui_app.rs:7-8]().
4. **Progress Tracking**: The `tick_pull()` function receives `PullEvent` updates (downloading, verifying, completed) and updates the `DownloadHistory` [llmfit-tui/src/download_history.rs:15-22]().

**Sources:** [llmfit-tui/src/tui_app.rs:76-103](), [llmfit-tui/src/tui_events.rs:9](), [llmfit-tui/src/download_history.rs:59-67]()

---

## Theme System

The TUI supports multiple color themes defined in `theme.rs`. Each theme implements a `ThemeColors` struct that maps semantic UI elements to specific `ratatui::style::Color` values.

| Theme | Description |
|-------|-------------|
| `Default` | Uses `Color::Reset` to inherit terminal defaults, supporting both light and dark modes [llmfit-tui/src/theme.rs:147-184](). |
| `Dracula` | High-contrast dark theme with pastel accents [llmfit-tui/src/theme.rs:186-221](). |
| `Solarized` | Solarized Dark palette [llmfit-tui/src/theme.rs:223-229](). |
| `Catppuccin` | Supports Latte, Frappe, Macchiato, and Mocha variants [llmfit-tui/src/theme.rs:14-17](). |

Themes are persisted in `~/.config/llmfit/theme` [llmfit-tui/src/theme.rs:67-79]().

**Sources:** [llmfit-tui/src/theme.rs:7-18](), [llmfit-tui/src/theme.rs:106-145](), [llmfit-tui/src/theme.rs:147-221]()

---

# Page: REST API & MCP Server

# REST API & MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API.md](API.md)
- [llmfit-tui/src/events.rs](llmfit-tui/src/events.rs)
- [llmfit-tui/src/main.rs](llmfit-tui/src/main.rs)
- [llmfit-tui/src/mcp_server.rs](llmfit-tui/src/mcp_server.rs)
- [llmfit-tui/src/serve_api.rs](llmfit-tui/src/serve_api.rs)
- [llmfit-tui/src/serve_shared.rs](llmfit-tui/src/serve_shared.rs)

</details>



The `llmfit` serve module provides a multi-protocol interface for hardware-aware LLM recommendations. It includes a high-performance **REST API** (Axum), a **Model Context Protocol (MCP)** server for AI agent integration, and a **NATS** event publisher for cluster-wide monitoring.

## REST API Server

Implemented in the `serve_api` module, the REST server exposes the core fitting logic and system detection capabilities of `llmfit-core` to external clients and the embedded React dashboard.

### Overview and Lifecycle
The API server is launched via `llmfit serve` [llmfit-tui/src/main.rs:1071-1073](). It uses the **Axum** framework and **Tokio** runtime to handle concurrent requests [llmfit-tui/src/serve_api.rs:181-201]().

#### DashboardGuard Lifecycle
When the TUI is launched, it manages a `DashboardGuard`. This guard ensures the background API server starts (defaulting to port `8787`) and shuts down gracefully when the TUI exits [llmfit-tui/src/main.rs:37-38]().

### Diagram: API Request Processing Pipeline
This diagram illustrates how a request flows from the REST API through the internal modules to produce a scored model list.

Title: API Request Processing Pipeline
```mermaid
graph TD
    subgraph "External Space"
        User["HTTP Client / Dashboard"]
    end

    subgraph "llmfit-tui (serve_api.rs)"
        Router["Axum Router [build_router]"]
        Handlers["API Handlers (models, system, plan)"]
        State["AppState (Arc-wrapped)"]
    end

    subgraph "llmfit-core"
        HW["hardware.rs (SystemSpecs)"]
        DB["models.rs (ModelDatabase)"]
        Fit["fit.rs (rank_models_by_fit_opts_col)"]
    end

    User -->|GET /api/v1/models| Router
    Router --> Handlers
    Handlers -->|Read| State
    Handlers -->|Analyze| Fit
    Fit -->|Query| DB
    Fit -->|Detect/Override| HW
    Handlers -->|JSON Response| User
```
Sources: [llmfit-tui/src/serve_api.rs:205-221](), [llmfit-tui/src/serve_api.rs:31-39](), [llmfit-tui/src/serve_api.rs:260-312]()

---

## API Endpoints

The server implements a versioned API under the `/api/v1/` prefix [llmfit-tui/src/serve_api.rs:210-218]().

### System & Health
*   `GET /health`: Returns liveness status and node metadata (hostname, OS) [llmfit-tui/src/serve_api.rs:223-231]().
*   `GET /api/v1/system`: Returns detailed hardware specifications. Supports query parameter overrides for simulation [llmfit-tui/src/serve_api.rs:233-238]().

### Model Discovery
*   `GET /api/v1/models`: Returns filtered/sorted model-fit rows for the node [llmfit-tui/src/serve_api.rs:240-255]().
*   `GET /api/v1/models/top`: Convenience endpoint for scheduling; defaults to `limit=5` and excludes `too_tight` fits [llmfit-tui/src/serve_api.rs:364-375]().
*   `GET /api/v1/models/{name}`: Path-constrained search for a specific model [llmfit-tui/src/serve_api.rs:377-386]().

### Operations & Planning
*   `POST /api/v1/plan`: Accepts a `PlanRequest` body to estimate hardware requirements for a model [llmfit-tui/src/serve_api.rs:524-533]().
*   `POST /api/v1/download`: Initiates a model download via a `ModelProvider` [llmfit-tui/src/serve_api.rs:434-444]().
*   `GET /api/v1/download/{id}/status`: Polls progress of an active download [llmfit-tui/src/serve_api.rs:488-495]().

Sources: [llmfit-tui/src/serve_api.rs:205-221](), [API.md:43-158]()

---

## MCP Server Mode

llmfit can run as a **Model Context Protocol (MCP)** server over stdio, enabling AI agents (like Claude or Cursor) to query local hardware capabilities and model recommendations.

### Available Tools
The MCP server, implemented in `LlmfitMcpServer`, exposes several tools to agents [llmfit-tui/src/mcp_server.rs:74-80]():

| Tool | Function | Description |
| :--- | :--- | :--- |
| `get_system_specs` | `get_system_specs` | Returns CPU, RAM, and GPU details [llmfit-tui/src/mcp_server.rs:103-113](). |
| `recommend_models` | `recommend_models` | Returns top fitting models based on current hardware [llmfit-tui/src/mcp_server.rs:116-158](). |
| `search_models` | `search_models` | Free-text search across the model database [llmfit-tui/src/mcp_server.rs:161-194](). |
| `plan_hardware` | `plan_hardware` | Estimates hardware needed for a specific model/context [llmfit-tui/src/mcp_server.rs:197-201](). |
| `get_runtimes` | `get_runtimes` | Lists available inference engines (Ollama, MLX, etc.) [llmfit-tui/src/mcp_server.rs:246-264](). |

Sources: [llmfit-tui/src/mcp_server.rs:86-270](), [API.md:230-270]()

---

## NATS Event Publishing

When started with `llmfit serve --send-events`, the server publishes hardware and lifecycle events to a NATS cluster [llmfit-tui/src/main.rs:1078-1080]().

### Event Envelope
All events are wrapped in a standard `EventEnvelope` [llmfit-tui/src/events.rs:13-19]():
*   `timestamp`: ISO 8601 formatted time.
*   `hostname`: The node identifier.
*   `event_type`: The category (e.g., "system").
*   `data`: The JSON payload.

### Subjects
Events are published to subjects following the pattern: `llmfit.<event_type>.<hostname>` [llmfit-tui/src/events.rs:45]().
A background task periodically publishes system specs every 60 seconds to ensure the cluster state remains fresh [llmfit-tui/src/events.rs:69-81]().

Sources: [llmfit-tui/src/events.rs:7-91](), [API.md:273-280]()

---

## Implementation Details

### Asset Embedding
The server serves a React-based dashboard. Assets are embedded at compile time using a generated `web_assets.rs` file [llmfit-tui/src/serve_api.rs:26](). An `ASSET_MAP` provides fast lookup for these static files [llmfit-tui/src/serve_api.rs:28-29]().

### Hardware Simulation
The `effective_specs` function allows query parameters to override physical detection [llmfit-tui/src/serve_api.rs:556-565](). This enables the "Hardware Planning" feature in the web UI.

### Diagram: Component Mapping
This diagram maps logical server components to their implementation entities.

Title: serve_api and mcp_server Component Mapping
```mermaid
classDiagram
    class REST_Server {
        serve_api.rs
        build_router()
        AppState
    }
    class MCP_Server {
        mcp_server.rs
        LlmfitMcpServer
        tool_router()
    }
    class Event_System {
        events.rs
        EventPublisher
        publish_system()
    }
    class Shared_Logic {
        serve_shared.rs
        system_json()
        fit_to_json()
    }

    REST_Server ..> Shared_Logic : "Formats JSON"
    MCP_Server ..> Shared_Logic : "Formats JSON"
    Event_System ..> Shared_Logic : "Formats JSON"
```
Sources: [llmfit-tui/src/serve_api.rs:31-39](), [llmfit-tui/src/mcp_server.rs:74-80](), [llmfit-tui/src/events.rs:7-10](), [llmfit-tui/src/serve_shared.rs:4-71]()

---

# Page: Provider Integrations

# Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-core/src/providers.rs](llmfit-core/src/providers.rs)

</details>



`llmfit` integrates with multiple external Large Language Model (LLM) runtimes to detect installed models and facilitate the downloading of new ones. This integration is handled through a unified abstraction layer that allows the TUI and CLI to interact with various backends—such as Ollama, MLX, and llama.cpp—using a consistent interface.

The provider system serves two primary roles:
1.  **Inventory Discovery**: Querying local runtimes or file systems to identify which models from the `llmfit` database are already available for execution [llmfit-core/src/providers.rs:20-22]().
2.  **Model Acquisition**: Managing the asynchronous pulling or downloading of model files, providing real-time progress updates to the user interface [llmfit-core/src/providers.rs:24-27]().

### Code Entity Relationship: Provider Architecture

The following diagram illustrates how the `ModelProvider` trait bridges the gap between the abstract model database and concrete local runtimes.

**Provider Integration Logic**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User_requests_model_download"]
        B["System_checks_for_installed_models"]
    end

    subgraph "Code_Entity_Space"
        C["ModelProvider_Trait"]
        D["OllamaProvider"]
        E["MlxProvider"]
        F["LlamaCppProvider"]
        G["PullHandle"]
        H["PullEvent"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    D -- "returns" --> G
    G -- "yields" --> H
```
Sources: [llmfit-core/src/providers.rs:13-44]()

---

## ModelProvider Abstraction

The `ModelProvider` trait is the core interface for all runtime integrations. It defines standard methods for checking availability, listing models, and starting downloads.

*   **Trait Definition**: Located in `llmfit-core/src/providers.rs`, it requires implementations for `name()`, `is_available()`, `installed_models()`, and `start_pull()` [llmfit-core/src/providers.rs:13-27]().
*   **Asynchronous Downloads**: The `start_pull` method returns a `PullHandle` containing a `mpsc::Receiver<PullEvent>` [llmfit-core/src/providers.rs:31-34](). This allows the TUI to poll for progress (percentage and status strings) without blocking the main thread [llmfit-core/src/providers.rs:37-44]().
*   **Name Resolution**: Because different providers use different naming conventions (e.g., Ollama's `llama3:8b` vs. HuggingFace's repo paths), the system includes helpers to map HuggingFace model names to provider-specific candidates.

For details on implementing new providers or the download pipeline, see [ModelProvider Abstraction](#6.1).

Sources: [llmfit-core/src/providers.rs:1-46]()

---

## Supported Runtimes

`llmfit` supports a variety of runtimes, each with specific detection logic and environment configurations.

| Provider | Detection Method | Key Config / Env Var |
| :--- | :--- | :--- |
| **Ollama** | REST API (`/api/tags`) | `OLLAMA_HOST` [llmfit-core/src/providers.rs:105-121]() |
| **MLX** | HF Cache Scanning | `HF_HOME` or `~/.cache/huggingface` |
| **llama.cpp** | Local GGUF File Search | `LLAMA_CPP_PATH` |
| **LM Studio** | Local Path Scanning | Platform-specific app data paths |
| **Docker** | Container Image Inspection | `docker` or `podman` socket |

### Runtime Interaction Flow

The following diagram shows how `llmfit` resolves a model from the internal database to a specific provider implementation.

**Model Resolution and Provider Interaction**
```mermaid
graph LR
    subgraph "System_Logic"
        MDB["ModelDatabase"]
        FIT["rank_models_by_fit"]
    end

    subgraph "Providers_llmfit_core_src_providers_rs"
        OP["OllamaProvider"]
        MP["MlxProvider"]
        LCP["LlamaCppProvider"]
    end

    MDB --> FIT
    FIT --> OP
    FIT --> MP
    FIT --> LCP
    
    OP -- "HTTP_API" --> OLL["Ollama_Daemon"]
    MP -- "File_System" --> MLX_C["MLX_Cache"]
    LCP -- "GGUF_Search" --> GGUF["Local_Files"]
```
Sources: [llmfit-core/src/providers.rs:50-138]()

### Key Provider Details
*   **Ollama**: Supports IPv4/IPv6 fallback for local connections by trying `localhost` and `127.0.0.1` sequentially [llmfit-core/src/providers.rs:130-137](). It also handles model deletion via the `/api/delete` endpoint [llmfit-core/src/providers.rs:152-176]().
*   **MLX**: Specifically targets Apple Silicon users, scanning the HuggingFace hub cache for MLX-formatted weights.
*   **llama.cpp**: Focuses on GGUF files, including logic to select the "best" quantization shard if multiple are present.
*   **Docker Model Runner**: Integrates with containerized environments to run models within isolated Docker or Podman containers.

For details on specific runtime configurations and environment variables, see [Supported Runtimes](#6.2).

Sources: [llmfit-core/src/providers.rs:1-190]()

---

# Page: ModelProvider Abstraction

# ModelProvider Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-core/src/providers.rs](llmfit-core/src/providers.rs)

</details>



The `ModelProvider` abstraction serves as the integration layer between `llmfit` and external LLM runtimes. It provides a unified interface for detecting available services, querying installed models, and managing asynchronous model downloads (pulling). This allows the TUI and other interfaces to interact with diverse backends—such as Ollama, MLX, or llama.cpp—without needing to implement runtime-specific logic for each operation.

### The ModelProvider Trait

The core of this abstraction is the `ModelProvider` trait defined in `llmfit-core`. Any runtime that can serve or manage LLM models locally must implement this trait.

| Method | Description |
| :--- | :--- |
| `name()` | Returns a human-readable string for the provider (e.g., "Ollama"). |
| `is_available()` | Performs a health check or reachability probe to see if the runtime is active. |
| `installed_models()` | Returns a `HashSet<String>` of normalized model names currently available in the provider's local storage. |
| `start_pull(model_tag)` | Initiates an asynchronous download of a model, returning a `PullHandle`. |

Sources: [llmfit-core/src/providers.rs:13-27]()

### Streaming Interface: PullHandle and PullEvent

Because model downloads are long-running I/O operations, the `ModelProvider` uses a non-blocking streaming interface. When `start_pull` is called, it returns a `PullHandle` containing a thread-safe `mpsc::Receiver`.

The provider emits `PullEvent` variants into this channel, which the TUI or CLI then consumes to update progress bars or status indicators.

*   **`PullEvent::Progress`**: Contains a `status` string and an optional `percent` (0.0 to 100.0). [llmfit-core/src/providers.rs:38-41]()
*   **`PullEvent::Done`**: Signals successful completion. [llmfit-core/src/providers.rs:42-42]()
*   **`PullEvent::Error`**: Contains a string describing the failure. [llmfit-core/src/providers.rs:43-43]()

Sources: [llmfit-core/src/providers.rs:31-44]()

### Name Resolution Helpers

Since different providers use different naming conventions for the same HuggingFace (HF) models, `llmfit` includes utility functions to map HF model IDs to provider-specific candidates.

| Helper Function | Target Provider | Logic |
| :--- | :--- | :--- |
| `hf_name_to_ollama_candidates` | Ollama | Maps HF IDs to library tags (e.g., `meta-llama/Llama-3-8b` → `llama3:8b`). |
| `hf_name_to_gguf_candidates` | llama.cpp | Looks for `.gguf` file patterns and quantized suffixes. |
| `hf_name_to_mlx_candidates` | MLX | Targets HF repo IDs that follow the MLX community naming (e.g., `-mlx` suffix). |

Sources: [llmfit-core/src/providers.rs:200-250]()

### Asynchronous Download Pipeline

For providers that do not have a native "pull" API (like `LlamaCppProvider` or `MlxProvider`), `llmfit` implements a robust asynchronous download pipeline. This pipeline ensures data integrity and system safety through several key mechanisms:

1.  **Atomic Renames**: Files are downloaded to a `.partial` extension first. Only upon successful completion and checksum verification is the file moved to its final destination using an atomic filesystem rename.
2.  **Shell Safety**: Model names and paths are sanitized to prevent command injection when invoking external downloaders or creating directories.
3.  **Directory Management**: The pipeline automatically handles the creation of local model repositories (e.g., `~/.cache/lm-studio/models` or custom GGUF paths).

### Architecture Diagrams

#### Provider Entity Mapping
The following diagram bridges the natural language concepts of "Providers" to the specific Rust entities and file locations.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["External Runtimes (Ollama, MLX, etc.)"]
        ["Progress Streaming"]
    end

    subgraph "CodeEntitySpace"
        Trait["trait ModelProvider [llmfit-core/src/providers.rs:13]"]
        Handle["struct PullHandle [llmfit-core/src/providers.rs:31]"]
        Event["enum PullEvent [llmfit-core/src/providers.rs:37]"]
        
        Ollama["struct OllamaProvider [llmfit-core/src/providers.rs:50]"]
        Mlx["struct MlxProvider"]
        Llama["struct LlamaCppProvider"]
    end

    ["External Runtimes (Ollama, MLX, etc.)"] --> Trait
    ["Progress Streaming"] --> Handle
    Handle --> Event
    Trait --> Ollama
    Trait --> Mlx
    Trait --> Llama
```
Sources: [llmfit-core/src/providers.rs:13-56]()

#### Data Flow: Model Pull Request
This diagram illustrates the flow of data from a user request in the TUI through the abstraction layer to an external service.

```mermaid
sequenceDiagram
    participant UI as "TUI (tui_app.rs)"
    participant P as "ModelProvider (providers.rs)"
    participant T as "Background Thread"
    participant S as "External Service (e.g. Ollama API)"

    UI->>P: "start_pull(model_tag)"
    P->>S: "POST /api/pull"
    P-->>UI: "Return PullHandle { receiver }"
    
    loop "Streaming Progress"
        S->>T: "Chunked JSON Response"
        T->>UI: "mpsc::send(PullEvent::Progress)"
        UI->>UI: "Update Progress Bar"
    end

    S->>T: "Stream Closed (Success)"
    T->>UI: "mpsc::send(PullEvent::Done)"
```
Sources: [llmfit-core/src/providers.rs:26-44](), [llmfit-core/src/providers.rs:141-180]()

### Implementation Details

#### Ollama Implementation
The `OllamaProvider` handles complex networking scenarios, such as IPv4/IPv6 fallback. If `localhost` (which might resolve to `::1`) fails, it automatically attempts to connect to `127.0.0.1`. [llmfit-core/src/providers.rs:133-136]()

*   **Normalization**: The `normalize_ollama_host` function ensures that the `OLLAMA_HOST` environment variable is correctly formatted with a scheme (http/https). [llmfit-core/src/providers.rs:58-74]()
*   **Wildcard Handling**: It detects if `OLLAMA_HOST` is set to a wildcard bind address (like `0.0.0.0`) which cannot be used as a connection target, falling back to `localhost`. [llmfit-core/src/providers.rs:81-101]()
*   **Model Deletion**: Unlike standard `ureq` calls, model deletion requires a custom `http::Request` to support a `DELETE` body. [llmfit-core/src/providers.rs:152-176]()

Sources: [llmfit-core/src/providers.rs:50-194]()

#### Dependency Requirements
The provider system relies on several core crates for its functionality:
*   `ureq`: Used for synchronous and streaming HTTP requests to provider APIs.
*   `serde_json`: Used for parsing API responses from Ollama and mapping model tags.
*   `http`: Used for constructing complex requests (e.g., `DELETE` with a body).

Sources: [llmfit-core/src/providers.rs:158-167]()

---

# Page: Supported Runtimes

# Supported Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfit-core/src/providers.rs](llmfit-core/src/providers.rs)

</details>



The `llmfit` ecosystem integrates with several local LLM runtime providers to detect installed models and facilitate downloads. Each provider implements the `ModelProvider` trait, which defines a standard interface for availability checks, model listing, and asynchronous pulling [llmfit-core/src/providers.rs:13-27]().

## Runtime Provider Architecture

The following diagram illustrates the relationship between the `ModelProvider` trait and its concrete implementations, and how they interact with external runtime services.

### Provider Entity Mapping
```mermaid
graph TD
    subgraph "Code Entity Space (llmfit-core)"
        Trait["ModelProvider (Trait)"]
        Ollama["OllamaProvider (Struct)"]
        MLX["MlxProvider (Struct)"]
        LlamaCpp["LlamaCppProvider (Struct)"]
        Docker["DockerModelRunnerProvider (Struct)"]
        LMStudio["LmStudioProvider (Struct)"]
        Vllm["VllmProvider (Struct)"]
        
        Trait --> Ollama
        Trait --> MLX
        Trait --> LlamaCpp
        Trait --> Docker
        Trait --> LMStudio
        Trait --> Vllm
    end

    subgraph "External Runtime Space"
        OllamaSvc["Ollama API (:11434)"]
        HFCache["HF Cache (~/.cache/huggingface)"]
        LocalFiles["GGUF Files (LLAMA_CPP_PATH)"]
        DockerSvc["Docker Engine API"]
        LMS["LM Studio API (:1234)"]
        VLLMSvc["vLLM API (:8000)"]
    end

    Ollama -- "REST API" --> OllamaSvc
    MLX -- "FS Scan" --> HFCache
    LlamaCpp -- "FS Scan" --> LocalFiles
    Docker -- "CLI Subprocess" --> DockerSvc
    LMStudio -- "REST API" --> LMS
    Vllm -- "REST API" --> VLLMSvc
```
Sources: [llmfit-core/src/providers.rs:13-750]()

---

## OllamaProvider

The `OllamaProvider` manages interaction with the Ollama API. It handles environment-based configuration and provides a robust detection mechanism that accounts for IPv4/IPv6 loopback discrepancies.

### Key Features
*   **IPv4/IPv6 Fallback**: If `localhost` (often resolving to `::1`) fails, it automatically attempts a fallback to `127.0.0.1` [llmfit-core/src/providers.rs:133-136](). This is critical for systems where the Ollama daemon only listens on the IPv4 interface.
*   **Dynamic Base URL**: Upon a successful fallback during `detect_with_installed`, the provider updates its internal `base_url` for all subsequent requests [llmfit-core/src/providers.rs:205-207]().
*   **Wildcard Handling**: It detects if `OLLAMA_HOST` is set to a wildcard bind address (like `0.0.0.0`) and prevents using it as a connection target, falling back to localhost instead [llmfit-core/src/providers.rs:81-101]().

### Implementation Details
*   **Detection**: Uses `detect_with_installed` to perform a single-pass probe of `/api/tags` with a short 800ms timeout [llmfit-core/src/providers.rs:183-190]().
*   **Model Management**: Implements `delete_model` by constructing a raw `http::Request` with a JSON body to handle `DELETE` operations [llmfit-core/src/providers.rs:152-176]().

Sources: [llmfit-core/src/providers.rs:50-240]()

---

## MlxProvider

The `MlxProvider` is specialized for Apple Silicon users running MLX-based models. It functions primarily by scanning the local filesystem rather than communicating with a daemon.

### Implementation Details
*   **HF Cache Scanning**: It scans the standard Hugging Face cache directory (`~/.cache/huggingface/hub`) for directories that appear to be MLX models [llmfit-core/src/providers.rs:356-385]().
*   **Availability**: It is strictly limited to macOS environments via `cfg!(target_os = "macos")` [llmfit-core/src/providers.rs:394-396]().

Sources: [llmfit-core/src/providers.rs:352-416]()

---

## LlamaCppProvider

The `LlamaCppProvider` manages local GGUF files. It is responsible for organizing model shards and selecting the optimal quantization level for a given hardware profile.

### File & Shard Management
*   **Path Configuration**: Searches for GGUF files in the path specified by the `LLAMA_CPP_PATH` environment variable, falling back to the current working directory [llmfit-core/src/providers.rs:260-270]().
*   **Shard Handling**: Implements logic to group split GGUF files (e.g., `model-00001-of-00002.gguf`) into single logical model entries by parsing the shard patterns [llmfit-core/src/providers.rs:300-315]().

### Best GGUF Selection
The provider uses `hf_name_to_gguf_candidates` to map Hugging Face model names to local GGUF candidates, prioritizing files that match the requested model's architecture [llmfit-core/src/providers.rs:242-250]().

Sources: [llmfit-core/src/providers.rs:242-350]()

---

## DockerModelRunnerProvider

This provider facilitates running LLMs via containerized environments, specifically targeting the `ai/` namespace.

### Data Flow & Subprocess Execution
```mermaid
sequenceDiagram
    participant P as DockerModelRunnerProvider
    participant D as Docker CLI
    participant H as Docker Hub

    P->>D: "docker images --format {{.Repository}}:{{.Tag}}"
    D-->>P: List of local images
    Note over P: Filter for "ai/" prefix
    P->>H: Query available tags (via embedded docker_models.json)
    P->>D: "docker pull ai/model:tag" (via start_pull)
```
Sources: [llmfit-core/src/providers.rs:418-510]()

### Implementation Details
*   **Subprocess Execution**: Uses `std::process::Command` to invoke the Docker CLI [llmfit-core/src/providers.rs:475-485]().
*   **Model Pulling**: The `start_pull` method spawns a background thread to run `docker pull` and parses the stdout to emit `PullEvent::Progress` events [llmfit-core/src/providers.rs:460-505]().

Sources: [llmfit-core/src/providers.rs:418-510]()

---

## LmStudioProvider & VllmProvider

These providers integrate with popular LLM serving tools via their REST APIs.

### LmStudioProvider
*   **API Integration**: Communicates with the LM Studio API (defaulting to `localhost:1234`) [llmfit-core/src/providers.rs:515-530]().
*   **Pulling**: Currently uses a placeholder implementation for `start_pull` as LM Studio's download API is not as standardized for external CLI triggers as Ollama [llmfit-core/src/providers.rs:555-558]().

### VllmProvider
*   **API Integration**: Targets the vLLM API (defaulting to `localhost:8000`) [llmfit-core/src/providers.rs:610-620]().
*   **Functionality**: Primarily used for listing models that are currently loaded into the vLLM instance [llmfit-core/src/providers.rs:630-645]().

Sources: [llmfit-core/src/providers.rs:512-660]()

---

## Environment Variables Reference

| Variable | Provider | Purpose |
| :--- | :--- | :--- |
| `OLLAMA_HOST` | `OllamaProvider` | Sets the base URL for the Ollama API (e.g., `192.168.1.10:11434`) [llmfit-core/src/providers.rs:105]() |
| `LLAMA_CPP_PATH` | `LlamaCppProvider` | Directory to scan for `.gguf` files [llmfit-core/src/providers.rs:260]() |
| `VLLM_URL` | `VllmProvider` | Sets the base URL for the vLLM API [llmfit-core/src/providers.rs:610]() |

Sources: [llmfit-core/src/providers.rs:79-610]()

---

# Page: Model Database Management

# Model Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODELS.md](MODELS.md)
- [data/hf_models.json](data/hf_models.json)
- [llmfit-core/data/hf_models.json](llmfit-core/data/hf_models.json)
- [scripts/scrape_hf_models.py](scripts/scrape_hf_models.py)

</details>



This document covers the lifecycle of llmfit's model database, from scraping metadata from HuggingFace to embedding it in the compiled binary. It details the JSON schema, the Python scraping pipeline, compile-time embedding, and runtime access patterns.

For information about how models are evaluated for hardware compatibility, see [Fit Analysis & Scoring](#3.3). For details on the in-memory data structures used at runtime, see [Data Structures](#5.3).

---

## Overview

llmfit ships with a curated database of over 100 LLM models embedded directly in its binary at compile time. The database is maintained through a Python scraping pipeline that queries HuggingFace's API, computes resource estimates, and outputs a JSON file that is embedded using Rust's `include_str!` macro. This architecture ensures llmfit remains a self-contained tool that requires no network access for its core fitting logic.

The model database lifecycle consists of three phases:
1. **Scraping**: Python script `scrape_hf_models.py` queries HuggingFace API and generates `data/hf_models.json` [scripts/scrape_hf_models.py:2-11]().
2. **Compilation**: JSON is embedded in the Rust binary via `include_str!`.
3. **Runtime**: JSON is deserialized into `ModelDatabase` and queried by the fit analysis engine.

Sources: [data/hf_models.json:1-255](), [scripts/scrape_hf_models.py:1-11]()

---

## Database Schema

The model database uses a flat JSON array structure where each entry represents a single LLM model with complete metadata and resource requirements.

### Core Schema

```mermaid
erDiagram
    "LlmModel" {
        string name "HuggingFace repo ID"
        string provider "Friendly org name"
        string parameter_count "Human readable, e.g. 7.6B"
        int parameters_raw "Exact parameter count"
        float min_ram_gb "Minimum RAM for Q4 quant"
        float recommended_ram_gb "Comfortable headroom"
        float min_vram_gb "GPU memory for weights"
        string quantization "Default quant level"
        int context_length "Max sequence length"
        string use_case "Brief description"
        string architecture "Model type identifier"
    }
    
    "MoeFields" {
        bool is_moe "True for MoE models"
        int num_experts "Total expert count"
        int active_experts "Active per token"
        int active_parameters "Active param count"
    }
    
    "LlmModel" ||--o| "MoeFields" : "optional MoE fields"
```

### Example Entry

[data/hf_models.json:1-29]() shows a typical entry for `reve-positions`, highlighting the schema used for discovered models:

```json
{
  "name": "brain-bzh/reve-positions",
  "provider": "brain-bzh",
  "parameter_count": "2K",
  "parameters_raw": 1629,
  "min_ram_gb": 1.0,
  "recommended_ram_gb": 2.0,
  "min_vram_gb": 0.5,
  "quantization": "Q4_K_M",
  "format": "gguf",
  "context_length": 4096,
  "use_case": "General purpose",
  "_discovered": true
}
```

Sources: [data/hf_models.json:1-255]()

---

## Scraping Pipeline

The `scrape_hf_models.py` script orchestrates the database generation process. It targets a curated list of models including Llama 3.3, Qwen 3.5, DeepSeek V4, and Mistral Small [scripts/scrape_hf_models.py:37-191]().

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        "TARGET_MODELS"["TARGET_MODELS<br/>scripts/scrape_hf_models.py:37-191"]
    end
    
    subgraph "HF API Integration"
        "HF_API"["HF_API<br/>scripts/scrape_hf_models.py:23"]
        "auth"["_auth_headers()<br/>scripts/scrape_hf_models.py:29-34"]
    end
    
    subgraph "Processing Logic"
        "scraper"["scrape_hf_models.py"]
        "moe_logic"["MoE Parameter Calculation"]
    end
    
    subgraph "Storage"
        "hf_models_json"["data/hf_models.json"]
    end
    
    "TARGET_MODELS" --> "scraper"
    "HF_API" --> "scraper"
    "auth" --> "scraper"
    "scraper" --> "moe_logic"
    "moe_logic" --> "hf_models_json"
```

The script supports parallel fetching via `--threads` and can discover new trending models beyond the curated `TARGET_MODELS` list using the `--discover` flag [scripts/scrape_hf_models.py:7-12]().

Sources: [scripts/scrape_hf_models.py:1-191](), [data/hf_models.json:1-255]()

---

## Child Pages

For detailed information on specific areas of model management, see the following child pages:

### [Model Catalog Reference](#7.1)
A comprehensive reference of the curated model catalog. Organized by provider (Meta, Mistral, Alibaba/Qwen, Google/Gemma, etc.), it lists parameters, context lengths, and intended use cases as defined in the `MODELS.md` documentation [MODELS.md:1-102]().

### [Updating the Database](#7.2)
Instructions for developers and advanced users on how to refresh the model database. This covers using the `scrape_hf_models.py` script with flags like `--discover` to find trending models [scripts/scrape_hf_models.py:9-11](), and using the `llmfit update` CLI command for runtime synchronization.

Sources: [MODELS.md:1-102](), [scripts/scrape_hf_models.py:1-11]()

---

# Page: Model Catalog Reference

# Model Catalog Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODELS.md](MODELS.md)
- [data/hf_models.json](data/hf_models.json)
- [llmfit-core/data/hf_models.json](llmfit-core/data/hf_models.json)

</details>



## Purpose and Scope

This page provides a technical reference for the LLM model catalog included in `llmfit`. The catalog contains metadata for over 100 models, covering parameters, memory requirements, quantization hierarchies, context windows, and recommended use cases. This data is compiled at build time from `llmfit-core/data/hf_models.json` and is utilized by the `ModelDatabase` to perform hardware-aware fit analysis.

For information on refreshing this catalog, see [7.2 Updating the Database](). For details on how the scoring engine uses this metadata, see [3.3 Fit Analysis & Scoring]().

---

## Model Schema and Implementation

The catalog is defined by a standardized JSON schema that maps directly to the `LlmModel` struct in the core library.

### Model Data Flow

The following diagram illustrates how model metadata transitions from raw HuggingFace data to internal Rust structures used for memory estimation.

**Model Data Pipeline**
```mermaid
graph TD
    subgraph "Build Time"
        SCR["scrape_hf_models.py"] --> JSON["llmfit-core/data/hf_models.json"]
        JSON --> INC["include_str! in llmfit-core/src/lib.rs"]
    end

    subgraph "Runtime Code Space"
        INC --> DB["ModelDatabase::new()"]
        DB --> LMOD["LlmModel Struct"]
        
        subgraph "llmfit-core/src/models.rs"
            LMOD --> CAP["Capability::infer()"]
            LMOD --> FMT["ModelFormat Enum"]
            LMOD --> UC["UseCase Enum"]
        end
    end

    subgraph "Memory Logic"
        LMOD --> QBPP["quant_bpp()"]
        LMOD --> QSPD["quant_speed_multiplier()"]
        LMOD --> QPEN["quant_quality_penalty()"]
    end
```

**Sources:** [llmfit-core/src/lib.rs:1-10](), [llmfit-core/src/models.rs:112-195](), [llmfit-core/data/hf_models.json:1-100]()

### Field Descriptions and Quantization Constants

The system uses specific constants to calculate hardware fit based on the model metadata defined in `LlmModel`.

| Constant / Field | File Reference | Purpose |
|------------------|----------------|---------|
| `QUANT_HIERARCHY` | [llmfit-core/src/models.rs:5-5]() | Defines the order for dynamic quantization walk-down (Q8_0 to Q2_K). |
| `quant_bpp()` | [llmfit-core/src/models.rs:11-35]() | Returns bytes per parameter for memory estimation (e.g., Q4_K_M = 0.58). |
| `quant_quality_penalty()` | [llmfit-core/src/models.rs:87-110]() | Used in scoring to penalize aggressive compression (e.g., Q2_K = -12.0). |
| `Capability::infer()` | [llmfit-core/src/models.rs:133-170]() | Logic to detect `Vision` or `ToolUse` based on name/use-case strings. |

---

## Quantization Hierarchy Reference

`llmfit` supports multiple quantization formats, each with different memory footprints and performance characteristics. These are used by the `ModelFit` analysis to determine if a model can fit in VRAM or System RAM.

| Format | Quantization | Bytes/Param (Memory) | Speed Multiplier | Quality Penalty |
|--------|--------------|----------------------|------------------|-----------------|
| **GGUF** | Q8_0 | 1.05 | 0.8x | 0.0 |
| **GGUF** | Q4_K_M | 0.58 | 1.15x | -5.0 |
| **GGUF** | Q2_K | 0.37 | 1.35x | -12.0 |
| **MLX** | mlx-4bit | 0.55 | 1.15x | -4.0 |
| **MLX** | mlx-8bit | 1.0 | 0.85x | 0.0 |
| **AWQ** | AWQ-4bit | 0.5 | 1.2x | -3.0 |

**Sources:** [llmfit-core/src/models.rs:11-110]()

---

## Model Catalog by Provider

### Alibaba (Qwen Family)

Qwen models are featured heavily for their strong performance in coding and multilingual tasks. They often include complex Mixture-of-Experts (MoE) configurations.

| Model | Parameters | Context | Use Case |
|-------|------------|---------|----------|
| [Qwen/Qwen3-0.6B]() | 600M | 40k | Lightweight, edge deployment |
| [Qwen/Qwen2.5-Coder-7B-Instruct]() | 7.6B | 32k | Code generation and completion |
| [Qwen/Qwen3-30B-A3B]() | 30.5B (MoE) | 40k | Efficient MoE, general purpose |
| [Qwen/Qwen3.5-397B-A17B]() | 403.4B (MoE) | 256k | Multimodal, vision and text |

**Sources:** [MODELS.md:16-46](), [llmfit-core/data/hf_models.json:31-57]()

### DeepSeek

DeepSeek models provide high-efficiency architectures, particularly the R1 reasoning series and Coder V2.

| Model | Total Params | Context | Use Case |
|-------|--------------|---------|----------|
| [DeepSeek-R1-Distill-Qwen-7B]() | 7.6B | 128k | Advanced reasoning, CoT |
| [DeepSeek-Coder-V2-Lite-Instruct]() | 16B (MoE) | 128k | Code generation and completion |

**Sources:** [MODELS.md:101-106]()

### Small Language Models (SLM) & Edge Deployment

The catalog includes several "tiny" models used for testing and edge deployment on low-power hardware.

| Model | Parameters | Architecture | Context |
|-------|------------|--------------|---------|
| [brain-bzh/reve-positions]() | 2K | reve-position-bank | 4096 |
| [Harley-ml/PicoWord-5k]() | 5K | qwen3 | 4096 |
| [echarlaix/tiny-random-PhiForCausalLM]() | 80K | phi | 512 |
| [optimum-intel-internal-testing/tiny-random-deberta]() | 83K | deberta | 512 |

**Sources:** [llmfit-core/data/hf_models.json:1-198]()

---

## Mixture-of-Experts (MoE) Architecture

The catalog tracks MoE parameters to distinguish between the memory required to load the model (Total Parameters) and the compute required for inference (Active Parameters). This is reflected in the `parameters_raw` and `moe_intermediate_size` fields.

**MoE Fit Analysis Logic**
```mermaid
graph LR
    subgraph "MoE Metadata (LlmModel Struct)"
        TP["parameters_raw"]
        MIS["moe_intermediate_size"]
        SEIS["shared_expert_intermediate_size"]
    end

    subgraph "Fit Calculation (llmfit-core/src/fit.rs)"
        TP --> MEM["Memory Fit (VRAM/RAM)"]
        MIS --> SPD["Speed Fit (Tokens/sec)"]
    end
```

**Key MoE Entries in Catalog:**
* **Qwen/Qwen3-30B-A3B**: 30.5B total parameters. [MODELS.md:37-37]()
* **DeepSeek-Coder-V2-Lite-Instruct**: 16B total parameters. [MODELS.md:102-102]()
* **baidu/ERNIE-4.5-300B-A47B-Paddle**: 300B total parameters. [MODELS.md:70-70]()

**Sources:** [llmfit-core/src/models.rs:112-170](), [llmfit-core/data/hf_models.json:1-250]()

---

## Special Model Categories

### Embedding Models
Optimized for RAG (Retrieval Augmented Generation) and vector similarity.
* **BAAI/bge-large-en-v1.5**: 335M parameters, 512 context. [MODELS.md:64-64]()

### Long Context Specialists
* **Qwen3.5-0.8B**: 256k context window. [MODELS.md:17-17]()
* **Qwen2.5-14B-Instruct**: 128k context window. [MODELS.md:33-33]()

### Edge Specialists
* **TinyLlama-1.1B-Chat-v1.0**: 1.1B parameters, 2k context. [MODELS.md:95-95]()
* **optimum-intel-internal-testing/tiny-random-squeezebert**: 78K parameters. [llmfit-core/data/hf_models.json:87-113]()

**Sources:** [llmfit-core/data/hf_models.json:1-200](), [MODELS.md:1-110]()

---

# Page: Updating the Database

# Updating the Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [llmfit-core/data/docker_models.json](llmfit-core/data/docker_models.json)
- [scripts/scrape_docker_models.py](scripts/scrape_docker_models.py)
- [scripts/scrape_hf_models.py](scripts/scrape_hf_models.py)
- [scripts/update_models.sh](scripts/update_models.sh)
- [scripts/verify_models.py](scripts/verify_models.py)

</details>



This page documents the process of refreshing llmfit's embedded model database by scraping updated metadata from HuggingFace. The database consists of hundreds of LLM models stored in `data/hf_models.json` and is compiled into the binary at build time via `include_str!`.

For information about the database schema and model catalog, see [Model Catalog Reference](#7.1). For details on how the database is queried at runtime, see [Core Modules](#5.2).

---

## Purpose and Scope

The model database requires periodic updates to:
- Add newly released models to the `TARGET_MODELS` list.
- Refresh metadata (download counts, context lengths, parameter counts) as models evolve.
- Incorporate new quantization formats or MoE architecture patterns.
- Fix incorrect metadata for gated models via the `FALLBACKS` mechanism.
- Map HuggingFace models to runtime provider tags (Ollama, Docker Model Runner).

The update process is a build-time operation that regenerates `data/hf_models.json` from live HuggingFace API queries. Once updated, the JSON file is embedded into the Rust binary during compilation via `include_str!` in `models.rs`.

---

## Update Methods

Three primary methods are available to refresh the database, ranging from fully automated scripts to granular CLI commands:

| Method | Command | Use Case |
|--------|---------|----------|
| **Automated Script** | `make update-models` | Recommended. Backs up existing data, validates JSON output, and rebuilds binary. |
| **Full Catalog Refresh** | `make update-catalogs` | Refreshes HF models and Docker Model Runner mappings, then rebuilds. |
| **Direct Script** | `./scripts/update_models.sh` | Manual control over backup/validation steps. |
| **CLI Sync** | `llmfit update` | Runtime synchronization of local provider caches (MLX/Ollama) with HuggingFace. |

All build-time methods execute the same core scraper ([scripts/scrape_hf_models.py]()), which queries HuggingFace's REST API for each model in the `TARGET_MODELS` list and computes memory requirements.

**Sources:** [Makefile:45-61](), [scripts/scrape_hf_models.py:1-12](), [scripts/update_models.sh:1-111]()

---

## Update Pipeline Overview

The following diagram illustrates the data flow from HuggingFace API through the scraping and validation logic into the final compiled binary.

```mermaid
graph TB
    Dev["Developer"] -->|"make update-models"| UpdateScript["scripts/update_models.sh"]
    Dev -->|"manual"| Scraper["scrape_hf_models.py"]
    
    UpdateScript --> Backup["Backup existing<br/>hf_models.json"]
    Backup --> Scraper
    
    Scraper --> Loop["For each model in<br/>TARGET_MODELS"]
    Loop --> FetchAPI["fetch_model_info()<br/>GET /api/models/{repo_id}"]
    
    FetchAPI -->|success| Extract["Extract safetensors.total<br/>parameter count"]
    FetchAPI -->|HTTP error| CheckFallback{"In FALLBACKS?"}
    
    Extract --> FetchConfig["fetch_config_json()<br/>GET config.json"]
    FetchConfig --> DetectMoE["detect_moe()<br/>Check num_local_experts"]
    
    DetectMoE --> Calculate["estimate_ram()<br/>estimate_vram()<br/>infer_context_length()"]
    
    Calculate --> BuildRecord["Build model dict:<br/>name, provider, params,<br/>RAM, VRAM, use_case"]
    
    CheckFallback -->|yes| UseFallback["Use hardcoded<br/>FALLBACKS entry"]
    CheckFallback -->|no| Skip["Skip model"]
    
    UseFallback --> BuildRecord
    
    BuildRecord --> WriteJSON["Sort by params_raw<br/>Write data/hf_models.json"]
    Skip --> WriteJSON
    
    WriteJSON --> Validate["Validate JSON syntax"]
    Validate --> CargoBuild["cargo build --release<br/>Embed via include_str!"]
    
    CargoBuild --> Binary["llmfit binary<br/>with updated models"]
    
    style Scraper stroke-width:2px
    style FetchAPI stroke-width:2px
    style WriteJSON stroke-width:2px
    style Binary stroke-width:2px
```

**Pipeline Stages:**

1. **Backup**: `update_models.sh` creates a timestamped backup of existing `data/hf_models.json` [scripts/update_models.sh:33-40]().
2. **Scrape**: Python scraper queries HuggingFace API for each model in `TARGET_MODELS` [scripts/scrape_hf_models.py:37-191]().
3. **Extract**: Parameter counts extracted from `safetensors.total` metadata field [scripts/scrape_hf_models.py:379-388]().
4. **Enrich**: Fetch full `config.json` to detect MoE architectures and context lengths [scripts/scrape_hf_models.py:333-341]().
5. **Compute**: Calculate RAM/VRAM requirements using quantization multipliers in `QUANT_BPP` [scripts/scrape_hf_models.py:146-157]().
6. **Fallback**: For gated/failed models, use hardcoded entries from `FALLBACKS` list [scripts/scrape_hf_models.py:436-863]().
7. **Write**: Sort models by `parameters_raw` and write to `data/hf_models.json` [scripts/scrape_hf_models.py:891-898]().
8. **Rebuild**: Run `cargo build --release` to embed JSON into binary via `include_str!` [scripts/update_models.sh:78-83]().

**Sources:** [scripts/scrape_hf_models.py:433-913](), [scripts/update_models.sh:1-111]()

---

## The Scraper Architecture

The scraper logic is encapsulated in `scrape_hf_models.py`. It uses a combination of API calls and hardcoded heuristics to determine model specifications.

```mermaid
graph LR
    subgraph "Input Configuration"
        TARGET["TARGET_MODELS<br/>[repo_id list]<br/>Lines 37-191"]
        QUANT["QUANT_BPP<br/>{quantization: bytes/param}<br/>Lines 146-157"]
        MOE_CFG["MOE_CONFIGS<br/>{arch: experts config}<br/>Lines 162-170"]
        MOE_ACT["MOE_ACTIVE_PARAMS<br/>{model: active params}<br/>Lines 173-187"]
        FALLBACKS["FALLBACKS<br/>[gated model dicts]<br/>Lines 436-863"]
    end
    
    subgraph "API Interaction"
        FetchInfo["fetch_model_info()<br/>urllib GET /api/models<br/>Lines 190-202"]
        FetchConfig["fetch_config_json()<br/>urllib GET config.json<br/>Lines 333-341"]
    end
    
    subgraph "Data Extraction"
        ExtractParams["safetensors.total<br/>or max(parameters.values())<br/>Lines 379-388"]
        InferCtx["infer_context_length()<br/>max_position_embeddings<br/>Lines 314-330"]
        DetectMoE["detect_moe()<br/>num_local_experts<br/>num_experts_per_tok<br/>Lines 244-279"]
    end
    
    subgraph "Computation"
        EstRAM["estimate_ram()<br/>params * bpp * 1.2<br/>Lines 217-232"]
        EstVRAM["estimate_vram()<br/>params * bpp * 1.1<br/>Lines 235-241"]
        EstActive["estimate_active_params()<br/>shared + active * per_expert<br/>Lines 282-293"]
    end
    
    subgraph "Output"
        BuildDict["scrape_model()<br/>Assemble dict<br/>Lines 372-430"]
        WriteJSON["Write JSON<br/>Sort by params_raw<br/>Lines 891-898"]
    end
    
    TARGET --> Main["main() loop"]
    Main --> FetchInfo
    FetchInfo -->|success| ExtractParams
    FetchInfo -->|fail| FALLBACKS
    
    ExtractParams --> FetchConfig
    FetchConfig --> InferCtx
    FetchConfig --> DetectMoE
    
    DetectMoE -->|is_moe=true| MOE_ACT
    DetectMoE -->|unknown| EstActive
    MOE_ACT --> EstActive
    
    ExtractParams --> EstRAM
    ExtractParams --> EstVRAM
    QUANT --> EstRAM
    QUANT --> EstVRAM
    
    EstRAM --> BuildDict
    EstVRAM --> BuildDict
    EstActive --> BuildDict
    InferCtx --> BuildDict
    FALLBACKS --> BuildDict
    
    BuildDict --> WriteJSON
    
    style FetchInfo stroke-width:2px
    style FetchConfig stroke-width:2px
    style BuildDict stroke-width:2px
    style WriteJSON stroke-width:2px
```

### Key Scraper Components

| Component | Description | Location |
|-----------|-------------|----------|
| `TARGET_MODELS` | List of curated HuggingFace repository IDs to scrape. | [37-191]() |
| `FALLBACKS` | Hardcoded metadata for gated models (e.g., Llama 3) that cannot be scraped without a token. | [436-863]() |
| `QUANT_BPP` | Mapping of quantization formats to bytes-per-parameter for memory estimation. | [146-157]() |
| `fetch_model_info` | Uses `urllib` to fetch basic model metadata from the HF API. | [190-202]() |
| `detect_moe` | Inspects `config.json` for expert-related fields to flag Mixture-of-Experts models. | [244-279]() |
| `GGUF Source Discovery` | Optional discovery of GGUF-specific repositories using the `--gguf-sources` flag. | [875-876]() |

**Sources:** [scripts/scrape_hf_models.py:1-913]()

---

## Quantization and Memory Estimation

The scraper uses a quantization hierarchy to estimate memory requirements. Each quantization level has a bytes-per-parameter multiplier.

```mermaid
graph TD
    Params["Model Parameter Count<br/>from safetensors.total"]
    
    QUANT_BPP["QUANT_BPP Dictionary<br/>Lines 146-157"]
    
    Params --> SelectQuant["Select default_quant = Q4_K_M<br/>bpp = 0.5"]
    
    QUANT_BPP --> SelectQuant
    
    SelectQuant --> CalcModel["model_size_gb =<br/>params * bpp / 1024³"]
    
    CalcModel --> EstRAM["estimate_ram()<br/>min = size * 1.2<br/>rec = size * 2.0"]
    CalcModel --> EstVRAM["estimate_vram()<br/>vram = size * 1.1"]
    
    EstRAM --> MinRAM["min_ram_gb<br/>Q4 + 20% overhead"]
    EstRAM --> RecRAM["recommended_ram_gb<br/>Q4 + 2x for KV cache"]
    
    EstVRAM --> MinVRAM["min_vram_gb<br/>Weights + 10% activations"]
```

### Quantization Levels (QUANT_BPP)

| Quantization | Bytes/Parameter | Precision | Use Case |
|--------------|-----------------|-----------|----------|
| F32 | 4.0 | Full 32-bit float | Maximum quality |
| F16 / BF16 | 2.0 | Half precision | High quality, embeddings |
| Q8_0 | 1.0 | 8-bit quantized | Near-lossless |
| **Q4_K_M** | **0.5** | **4-bit medium** | **Default for estimates** |
| Q2_K | 0.3125 | 2-bit | Maximum compression |

The scraper uses **Q4_K_M** (0.5 bytes/param) as the default quantization for all models when computing estimates.

**Sources:** [scripts/scrape_hf_models.py:146-157](), [scripts/scrape_hf_models.py:217-241]()

---

## Mixture-of-Experts (MoE) Detection

The scraper automatically detects MoE architectures to compute accurate memory requirements based on active (not total) parameters.

### MoE Detection Logic
1. **Config Inspection**: Checks `config.json` for `num_local_experts` [scripts/scrape_hf_models.py:244-255]().
2. **Architecture Mapping**: Cross-references against `MOE_CONFIGS` (e.g., `mixtral`, `deepseek_v3`) [scripts/scrape_hf_models.py:162-170]().
3. **Active Param Calculation**: Uses published values from `MOE_ACTIVE_PARAMS` or estimates via `shared_params + (active_experts * per_expert)` [scripts/scrape_hf_models.py:282-293]().

**Sources:** [scripts/scrape_hf_models.py:162-187](), [scripts/scrape_hf_models.py:244-293]()

---

## Provider Catalog Management

Beyond HuggingFace, llmfit manages catalogs for other runtimes.

### Docker Model Runner
The `scrape_docker_models.py` script queries the Docker Hub API for models in the `ai/` namespace [scripts/scrape_docker_models.py:19-20](). It matches these against the HF database using `OLLAMA_MAPPINGS` to generate `data/docker_models.json` [scripts/scrape_docker_models.py:24-154]().

### Verification Script
The `verify_models.py` script ensures that:
- All models in `hf_models.json` exist on HuggingFace [scripts/verify_models.py:53-66]().
- All Ollama mappings in `providers.rs` point to valid registry entries [scripts/verify_models.py:100-113]().

**Sources:** [scripts/scrape_docker_models.py:1-154](), [scripts/verify_models.py:1-165]()

---

## Adding New Models

To add models to the database:

1. **Update TARGET_MODELS**: Add the repo ID to [scripts/scrape_hf_models.py:37-191]().
2. **Handle Gated Models**: If gated, add a full entry to `FALLBACKS` [scripts/scrape_hf_models.py:436-863]().
3. **Update Provider Mappings**: If the model is available on Ollama or Docker, update the mapping tables in `providers.rs` and `scrape_docker_models.py` [scripts/scrape_docker_models.py:24-154]().
4. **Run Refresh**:
   ```bash
   make update-catalogs
   ```

**Sources:** [Makefile:57-61](), [scripts/scrape_hf_models.py:37-191]()

---

## Troubleshooting and Validation

### Validation Steps
1. **JSON Syntax**: `update_models.sh` uses `python3 -m json.tool` to verify output [scripts/update_models.sh:60-69]().
2. **Model Count**: The script reports the final model count after scraping [scripts/update_models.sh:71-72]().
3. **Binary Embedding**: Compilation will fail if the JSON does not match the `LlmModel` struct in `models.rs`.

### Common Issues
- **HTTP 401/403**: Model is gated. Requires an HF token via `--token` or environment variable [scripts/scrape_hf_models.py:23-34]().
- **Missing Parameters**: If `safetensors.total` is missing, the scraper defaults to a fallback or skips the model [scripts/scrape_hf_models.py:379-388]().

**Sources:** [scripts/scrape_hf_models.py:23-34](), [scripts/update_models.sh:60-72]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [version.txt](version.txt)

</details>



This page covers advanced features and integrations in `llmfit` that go beyond basic hardware detection and model recommendation. Topics include Mixture-of-Experts (MoE) architecture support with expert offloading, multi-GPU detection and VRAM aggregation, hardware simulation, the Python distribution package, and live benchmarking via the community leaderboard.

For detailed coverage of specific sub-topics, see the following child pages:
- [Multi-GPU & MoE Support](#8.1) — Detail support for multi-GPU setups (tensor parallelism, aggregated VRAM) and MoE model architectures.
- [Hardware Simulation & Planning](#8.2) — Document the hardware simulation mode and the Plan mode for hardware procurement decisions.
- [Python Package (llmfit-python)](#8.3) — Document the PyPI package, build hooks, and binary distribution.
- [OpenClaw Integration](#8.4) — Document the `llmfit-advisor` skill and JSON-based recommendation engine.
- [Live Benchmarking & Community Leaderboard](#8.5) — Document the `llmfit bench` command and localmaxxing.com integration.

---

## Mixture-of-Experts (MoE) Support

`llmfit` provides specialized handling for Mixture-of-Experts architectures, which contain multiple "expert" sub-networks but only activate a subset per token. This reduces active memory requirements compared to treating the model as a dense network.

MoE models are identified by the `is_moe` flag on the `LlmModel` struct [llmfit-core/src/models.rs:16-50](). When a GPU has insufficient VRAM for the full model but sufficient VRAM for active experts, `llmfit` selects `RunMode::MoeOffload` [llmfit-core/src/fit.rs:16-25]().

**MoE Memory Logic:**
- `moe_active_vram_gb()`: Calculates VRAM for active experts only [llmfit-core/src/models.rs:164-177]().
- `moe_offloaded_ram_gb()`: Calculates RAM for inactive experts [llmfit-core/src/models.rs:179-192]().

For details, see [Multi-GPU & MoE Support](#8.1).

**Sources:** [llmfit-core/src/models.rs:16-192](), [llmfit-core/src/fit.rs:16-25]()

---

## Multi-GPU Support

`llmfit` aggregates VRAM across all detected GPUs when multiple cards are present. This enables recommendations for models that exceed single-GPU capacity but fit when distributed via tensor parallelism.

```mermaid
graph LR
    subgraph "hardware.rs: detect_all_gpus"
        A["NVIDIA Backend"] --> B["nvidia-smi --query-gpu"]
        D["ROCm Backend"] --> E["rocm-smi --showmeminfo"]
        B --> C["Sum VRAM"]
        E --> C
        C --> F["SystemSpecs.gpu_vram_gb"]
    end
```
**Diagram: Multi-GPU VRAM Aggregation**

The implementation in `hardware.rs` parses multi-GPU tabular data and sums reported values across all detected units [CHANGELOG.md:36-37](). For details, see [Multi-GPU & MoE Support](#8.1).

**Sources:** [CHANGELOG.md:36-37](), [llmfit-core/src/hardware.rs:114-135]()

---

## Hardware Simulation & Planning

`llmfit` allows users to explore hypothetical hardware configurations or plan upgrades for specific target models.

### Simulation Mode
Users can override detected RAM, VRAM, and CPU cores via the TUI popup (triggered by `S`) or CLI flags like `--memory` [README.md:141-141](). This triggers a re-calculation of all model fits using the `SystemSpecs` override values [llmfit-core/src/fit.rs:54-70]().

### Plan Mode
The `llmfit plan` command and TUI Plan mode (`p`) provide an "inverse fit" analysis. Instead of asking what runs on your hardware, it estimates what hardware is required for a specific model at a target quantization and speed using the `PlanEstimate` and `UpgradeDelta` structures [llmfit-core/src/plan.rs:24-45]().

For details, see [Hardware Simulation & Planning](#8.2).

**Sources:** [README.md:141-141](), [llmfit-core/src/fit.rs:54-70](), [llmfit-core/src/plan.rs:24-45]()

---

## Python Package (llmfit-python)

The `llmfit-python` package on PyPI provides a thin wrapper that bundles the compiled Rust binary. It uses a custom `hatch_build.py` hook to inject platform tags and ensure the correct binary is installed for the user's environment [CHANGELOG.md:27-28]().

**Key Components:**
- `find_llmfit_bin()`: Locates the bundled binary within the site-packages directory.
- `LLMFIT_PYTHON_PLATFORM_TAG`: Environment variable to force specific platform builds during installation.

For details, see [Python Package (llmfit-python)](#8.3).

**Sources:** [CHANGELOG.md:27-28](), [README.md:81-92]()

---

## Live Benchmarking & Community Leaderboard

`llmfit` bridges the gap between theoretical estimates and real-world performance through local benchmarking and a community leaderboard powered by [localmaxxing.com](https://localmaxxing.com).

```mermaid
graph TD
    subgraph "llmfit-core: benchmarking.rs"
        A["llmfit bench"] --> B["BenchRun"]
        B --> C["Inference Loop"]
        C --> D["BenchResult (TPS/TTFT/VRAM)"]
    end
    D --> E["localmaxxing.com API"]
    E --> F["Community Leaderboard (b)"]
    F --> G["TUI: benchmark_cache.json"]
```
**Diagram: Benchmarking and Leaderboard Integration**

Users can run `llmfit bench` to measure actual performance on their specific hardware [README.md:144-144](). The results populate a local cache and can be compared against 27+ hardware presets to inform purchasing decisions [README.md:20-20]().

For details, see [Live Benchmarking & Community Leaderboard](#8.5).

**Sources:** [README.md:20-28](), [README.md:144-144](), [CHANGELOG.md:38-40]()

---

# Page: Multi-GPU & MoE Support

# Multi-GPU & MoE Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfit-core/src/fit.rs](llmfit-core/src/fit.rs)
- [llmfit-core/src/hardware.rs](llmfit-core/src/hardware.rs)
- [llmfit-core/src/plan.rs](llmfit-core/src/plan.rs)

</details>



This document covers llmfit's advanced hardware detection and memory optimization features for multi-GPU systems and Mixture-of-Experts (MoE) model architectures. These features enable accurate VRAM aggregation across multiple GPUs and intelligent memory management for MoE models like Mixtral, DeepSeek-V2, and DeepSeek-V3.

For general hardware detection concepts, see [Hardware Detection](#3.1). For core fit analysis and scoring, see [Fit Analysis & Scoring](#3.3). For run mode fundamentals, see [Run Modes & Memory Management](#3.4).

---

## Multi-GPU Detection & VRAM Aggregation

llmfit automatically detects and aggregates VRAM across multiple GPUs in a system, treating the total VRAM pool as available for model inference. This is particularly useful for multi-GPU setups common in data center environments or high-end workstations.

### Detection Mechanism

Multi-GPU detection is handled by `SystemSpecs::detect_all_gpus`, which queries multiple backends (NVIDIA, AMD, Windows WMI) to build a comprehensive view of the system's accelerator resources [llmfit-core/src/hardware.rs:138-170](). Unlike older versions, this method does not short-circuit; it reports all detected GPUs across different vendors [llmfit-core/src/hardware.rs:135-137]().

**Multi-GPU Detection Flow**

```mermaid
graph TB
    Start["SystemSpecs::detect()"] --> DetectAll["detect_all_gpus()"]
    
    subgraph "Hardware Scanners"
        DetectAll --> NV["detect_nvidia_gpus()"]
        DetectAll --> AMD["detect_amd_gpu_rocm_info()"]
        DetectAll --> WMI["detect_gpu_windows_info()"]
    end
    
    NV --> ParseNV["Parse nvidia-smi lines"]
    AMD --> ParseAMD["Parse rocm-smi lines"]
    
    ParseNV --> Agg["Aggregate GpuInfo"]
    ParseAMD --> Agg
    WMI --> Agg
    
    Agg --> Primary["Select Primary GPU<br/>(Max VRAM)"]
    
    Primary --> Total["Sum VRAM for<br/>total_gpu_vram_gb"]
```

**Sources:** [llmfit-core/src/hardware.rs:85-95](), [llmfit-core/src/hardware.rs:138-170]()

### VRAM Aggregation Implementation

The `SystemSpecs` struct stores both per-card and aggregated VRAM metrics. The primary GPU is defined as the one with the most VRAM [llmfit-core/src/hardware.rs:87-89]().

| Field | Purpose |
|-------|---------|
| `gpu_vram_gb` | VRAM of the primary (best) GPU card [llmfit-core/src/hardware.rs:94](). |
| `total_gpu_vram_gb` | Aggregated VRAM across all detected GPUs for tensor splitting [llmfit-core/src/hardware.rs:100-106](). |
| `gpu_count` | Total number of cards detected [llmfit-core/src/hardware.rs:107](). |
| `gpus` | A `Vec<GpuInfo>` containing all detected hardware [llmfit-core/src/hardware.rs:59](). |

For fit scoring, llmfit uses `total_gpu_vram_gb` because multi-GPU inference backends like llama.cpp and vLLM can split models across cards [llmfit-core/src/hardware.rs:51-53]().

**Sources:** [llmfit-core/src/hardware.rs:43-64](), [llmfit-core/src/hardware.rs:87-107]()

---

## Mixture-of-Experts (MoE) Architecture

Mixture-of-Experts models use a different architecture than traditional dense models. Instead of activating all parameters for every token, MoE models route each token through a subset of specialized "expert" networks.

### MoE Model Structure

```mermaid
graph TB
    subgraph "Dense Model (e.g., Llama 3)"
        D1["All parameters active<br/>for every token"]
    end
    
    subgraph "MoE Model (e.g., Mixtral 8x7B)"
        M1["Total Parameters<br/>(parameters_raw)"]
        M2["Active Parameters<br/>(active_parameters)"]
        M3["Inactive Experts<br/>(offloaded_ram_gb)"]
        
        M1 --> M2
        M1 --> M3
    end
    
    subgraph "Code Entities"
        M1 --- LlmModel_params["LlmModel::parameters_raw"]
        M2 --- LlmModel_active["LlmModel::active_parameters"]
        M3 --- MoeCalc["LlmModel::moe_offloaded_ram_gb()"]
    end
```

**Key MoE Characteristics in `LlmModel`:**
* `is_moe`: Boolean flag identifying the architecture [llmfit-core/src/models.rs:108]().
* `num_experts`: Total expert count [llmfit-core/src/models.rs:109]().
* `active_experts`: Experts used per token [llmfit-core/src/models.rs:110]().
* `active_parameters`: The parameter count that determines inference VRAM footprint [llmfit-core/src/models.rs:112]().

**Sources:** [llmfit-core/src/models.rs:108-115]()

---

## MoE Expert Offloading Strategy

When a MoE model's total size exceeds VRAM but its active components fit, llmfit recommends `RunMode::MoeOffload` [llmfit-core/src/fit.rs:181](). This mode keeps active experts in VRAM while offloading inactive ones to system RAM.

### Memory Computation Methods

The `LlmModel` struct provides logic to calculate the split memory footprint:

1.  **`moe_active_vram_gb()`**: Calculates VRAM needed for active experts plus a 10% overhead for KV cache and buffers [llmfit-core/src/models.rs:182-192]().
2.  **`moe_offloaded_ram_gb()`**: Calculates the remaining system RAM needed for the inactive experts [llmfit-core/src/models.rs:194-202]().

**Sources:** [llmfit-core/src/models.rs:176-202]()

### Expert Offloading Decision Tree

```mermaid
graph TD
    Start["ModelFit::analyze()"] --> IsMoE{LlmModel::is_moe?}
    IsMoE -- Yes --> CalcVRAM["LlmModel::moe_active_vram_gb()"]
    CalcVRAM --> FitVRAM{Fits in VRAM?}
    
    FitVRAM -- Yes --> CalcRAM["LlmModel::moe_offloaded_ram_gb()"]
    CalcRAM --> FitRAM{Fits in RAM?}
    
    FitRAM -- Yes --> ModeMoE["RunMode::MoeOffload"]
    FitRAM -- No --> ModeCPU["RunMode::CpuOffload"]
    
    FitVRAM -- No --> ModeCPU
```

**Sources:** [llmfit-core/src/fit.rs:264-305]()

---

## MoE Performance Estimation

MoE models receive specific speed multipliers to account for the overhead of routing and expert switching.

### Speed Multipliers

The `RunModeFactors` struct defines how performance is scaled for MoE scenarios [llmfit-core/src/fit.rs:49-55]():

| Run Mode | Default Factor | Description |
|----------|----------------|-------------|
| `gpu` | 1.0 | Full VRAM residency. |
| `moe_offload` | 0.8 | Active experts in VRAM; switching latency applied [llmfit-core/src/fit.rs:62](). |
| `tensor_parallel` | 0.9 | Multi-GPU communication overhead (NCCL/Gloo) [llmfit-core/src/fit.rs:61](). |

Users can tune these factors via the TUI's **Advanced Configuration (A)** panel to calibrate estimates for specific hardware [llmfit-core/src/fit.rs:15-31]().

**Sources:** [llmfit-core/src/fit.rs:49-67](), [llmfit-core/src/fit.rs:333-375]()

---

## Summary of MoE & Multi-GPU Implementation

| Feature | Code Entity | Implementation Detail |
|---------|-------------|-----------------------|
| **VRAM Summing** | `SystemSpecs::detect` | Aggregates VRAM from all detected GPUs for `total_gpu_vram_gb` [llmfit-core/src/hardware.rs:100-106](). |
| **MoE Detection** | `LlmModel` | Fields like `active_parameters` allow sizing based on expert activation rather than total size [llmfit-core/src/models.rs:112](). |
| **Offload Logic** | `fit::moe_offload_path` | Logic for splitting experts between VRAM and RAM [llmfit-core/src/fit.rs:264](). |
| **TPS Scaling** | `CalcConfig` | Tunable `run_mode_factors` for MoE and Multi-GPU (Tensor Parallel) [llmfit-core/src/fit.rs:27](). |

**Sources:** [llmfit-core/src/hardware.rs:43-64](), [llmfit-core/src/models.rs:94-115](), [llmfit-core/src/fit.rs:15-31]()

---

# Page: Hardware Simulation & Planning

# Hardware Simulation & Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-core/src/fit.rs](llmfit-core/src/fit.rs)
- [llmfit-core/src/hardware.rs](llmfit-core/src/hardware.rs)
- [llmfit-core/src/plan.rs](llmfit-core/src/plan.rs)
- [llmfit-tui/src/tui_app.rs](llmfit-tui/src/tui_app.rs)

</details>



Hardware Simulation and Planning in `llmfit` allows users to evaluate model performance and resource requirements on hypothetical hardware configurations. This is critical for hardware procurement decisions and optimizing model deployment strategies before investing in physical components.

## Hardware Simulation

Hardware simulation allows the user to override detected system specifications (RAM, VRAM, and CPU cores) to see how models would fit and perform on a different machine.

### TUI Simulation Popup
In the TUI, simulation mode is triggered by a modal popup where users can input custom hardware values. This state is managed within the `App` struct [llmfit-tui/src/tui_app.rs:213-233]().

- **Fields**: The simulation popup tracks three primary fields: `Ram`, `Vram`, and `CpuCores` [llmfit-tui/src/tui_app.rs:214-218]().
- **Activation**: When simulation is active, the `sim_active` flag is set to true, and the system bar in the UI displays the simulated values in a distinct style to alert the user. The TUI uses `SimulationField` to manage navigation between input fields in the modal [llmfit-tui/src/tui_app.rs:220-233]().

### CLI Implementation
The CLI supports simulation through override flags. These flags bypass the standard `SystemSpecs::detect()` logic [llmfit-core/src/hardware.rs:67]().

| Flag | Description |
| :--- | :--- |
| `--ram` | Overrides detected system RAM in GB. |
| `--vram` | Overrides detected GPU VRAM in GB. |
| `--cores` | Overrides detected CPU core count. |

### Data Flow: Simulation Override
The following diagram illustrates how simulated hardware values propagate through the system to influence model ranking.

**Hardware Simulation Propagation**
```mermaid
graph TD
    subgraph "Input Layer"
        CLI["CLI Flags (--ram, --vram)"]
        TUI["TUI SimulationPopup (SimulationField)"]
    end

    subgraph "State Management"
        App["App State (tui_app.rs)"]
        Specs["SystemSpecs Struct (hardware.rs)"]
    end

    subgraph "Analysis Engine"
        Fit["rank_models_by_fit (fit.rs)"]
        Score["ScoreComponents calculation"]
    end

    CLI --> Specs
    TUI --> App
    App -- "Override values" --> Specs
    Specs -- "total_ram_gb / total_gpu_vram_gb" --> Fit
    Fit --> Score
```
Sources: [llmfit-tui/src/tui_app.rs:213-233](), [llmfit-core/src/hardware.rs:43-64](), [llmfit-core/src/fit.rs:189-201]()

---

## Planning Mode

The Plan mode provides a deep-dive analysis for a specific model, estimating its performance across different execution paths and suggesting hardware upgrades.

### Key Functions and Classes
- `estimate_model_plan`: The entry point for planning logic. It takes a `PlanRequest` and returns a `PlanEstimate` [llmfit-core/src/plan.rs:113-130]().
- `PlanEstimate`: The primary data structure containing hardware requirements, current status, and upgrade paths [llmfit-core/src/plan.rs:113-130]().
- `UpgradeDelta`: Represents a specific hardware change (e.g., adding GB of VRAM) required to reach a better `FitLevel` [llmfit-core/src/plan.rs:81-88]().

### Execution Paths (`PlanRunPath`)
The planner evaluates three distinct execution paths [llmfit-core/src/plan.rs:45-49]():
1. **Gpu**: Full offload to VRAM.
2. **CpuOffload**: Hybrid execution splitting layers between VRAM and RAM.
3. **CpuOnly**: Execution entirely on system RAM using CPU cores.

### KV Cache Alternatives
The planner evaluates `KvQuantAlternative` options to show how different Key-Value cache quantizations (e.g., Q4_0, Q8_0) affect the total memory footprint [llmfit-core/src/plan.rs:98-110](). This is particularly useful for long-context scenarios where the KV cache might otherwise exceed available VRAM.

**Planning Logic Entity Relationship**
```mermaid
classDiagram
    class PlanRequest {
        +u32 context
        +Option~String~ quant
        +Option~KvQuant~ kv_quant
    }
    class PlanEstimate {
        +String model_name
        +HardwareEstimate minimum
        +HardwareEstimate recommended
        +Vec~PathEstimate~ run_paths
        +Vec~UpgradeDelta~ upgrade_deltas
        +Vec~KvQuantAlternative~ kv_alternatives
    }
    class PathEstimate {
        +PlanRunPath path
        +bool feasible
        +Option~f64~ estimated_tps
        +Option~FitLevel~ fit_level
    }
    class UpgradeDelta {
        +String resource
        +Option~f64~ add_gb
        +PlanRunPath path
        +String description
    }

    PlanRequest ..> PlanEstimate : "processed by estimate_model_plan"
    PlanEstimate *-- PathEstimate
    PlanEstimate *-- UpgradeDelta
    PlanEstimate *-- KvQuantAlternative
```
Sources: [llmfit-core/src/plan.rs:27-130](), [llmfit-tui/src/tui_app.rs:106-127]()

---

## Performance Estimation Logic

The planner uses bandwidth-aware estimation to predict tokens per second (TPS).

### TPS Calculation
The function `estimate_tps_with_gpu` calculates speed based on the hardware backend and execution path [llmfit-core/src/plan.rs:188-219]().

- **Bandwidth-Based**: If the GPU is recognized (via `gpu_memory_bandwidth_gbps`), it applies an efficiency factor (default 0.55) to the theoretical maximum: `(bandwidth / model_size_gb) * efficiency` [llmfit-core/src/plan.rs:201-208]().
- **Fallback**: If hardware is unknown, it uses fixed constants (`k`) specific to the `GpuBackend` (e.g., CUDA: 220.0, Metal: 160.0, Ascend: 390.0) [llmfit-core/src/plan.rs:222-231]().
- **Mode Factors**:
    - `Gpu`: 1.0x multiplier [llmfit-core/src/plan.rs:213]().
    - `CpuOffload`: 0.5x multiplier [llmfit-core/src/plan.rs:214]().
    - `CpuOnly`: Uses CPU-specific logic and architecture multipliers [llmfit-core/src/plan.rs:242-245]().

### Hardware Procurement Decisions
The `UpgradeDelta` logic helps users decide what to buy by identifying the resource bottleneck [llmfit-core/src/plan.rs:81-88](). For example, if a model is "Too Tight" for current VRAM, the planner generates a delta suggesting the specific amount of VRAM (`add_gb`) or system RAM needed to reach a `TargetFit` level [llmfit-core/src/plan.rs:85]().

Sources: [llmfit-core/src/plan.rs:188-245](), [llmfit-core/src/hardware.rs:6-15](), [llmfit-core/src/fit.rs:15-31]()

---

# Page: Python Package (llmfit-python)

# Python Package (llmfit-python)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-python/LICENSE](llmfit-python/LICENSE)
- [llmfit-python/Makefile](llmfit-python/Makefile)
- [llmfit-python/hatch_build.py](llmfit-python/hatch_build.py)
- [llmfit-python/pyproject.toml](llmfit-python/pyproject.toml)
- [llmfit-python/src/llmfit/__init__.py](llmfit-python/src/llmfit/__init__.py)
- [llmfit-python/src/llmfit/__main__.py](llmfit-python/src/llmfit/__main__.py)
- [llmfit-python/tests/test_llmfit.py](llmfit-python/tests/test_llmfit.py)

</details>



The `llmfit-python` package provides a Python-native distribution of the `llmfit` tool via PyPI. It acts as a thin wrapper that bundles the pre-compiled Rust binary for various platforms, allowing users to install `llmfit` using standard Python package managers like `pip` or `uv`.

## Implementation Overview

The package is designed to bridge the gap between the Rust-based `llmfit-core` and the Python ecosystem. It uses `hatchling` as a build backend and employs custom build hooks to manage the inclusion of the compiled binary.

### Key Components

| Component | File | Responsibility |
| :--- | :--- | :--- |
| **Build Hook** | `hatch_build.py` | Handles binary injection, version synchronization, and platform tag overriding [llmfit-python/hatch_build.py:2-7](). |
| **Metadata Hook** | `hatch_build.py` | Dynamically populates version and license info from `Cargo.toml` [llmfit-python/hatch_build.py:54-74](). |
| **API Entry Point** | `src/llmfit/__init__.py` | Provides the `find_llmfit_bin()` utility and version metadata [llmfit-python/src/llmfit/__init__.py:8-33](). |
| **CLI Wrapper** | `src/llmfit/__main__.py` | Forwards Python CLI calls (`python -m llmfit`) to the bundled binary [llmfit-python/src/llmfit/__main__.py:9-22](). |
| **Project Config** | `pyproject.toml` | Defines build requirements and dynamic metadata hooks [llmfit-python/pyproject.toml:21-29](). |

**Sources:**
- [llmfit-python/pyproject.toml:21-29]()
- [llmfit-python/src/llmfit/__init__.py:27-34]()
- [llmfit-python/src/llmfit/__main__.py:9-22]()
- [llmfit-python/hatch_build.py:2-75]()

## Binary Distribution Logic

The `llmfit-python` package does not compile the Rust code during the Python installation process. Instead, it expects the binary to have been built previously (e.g., via `cargo build` or a CI pipeline).

### The Build Hook (`hatch_build.py`)
The `LlmfitBinaryBuildHook` class manages the lifecycle of the binary within the wheel:

1.  **Platform Detection**: It identifies the correct wheel platform tag (e.g., `manylinux_2_17_x86_64`, `macosx_11_0_arm64`) using `packaging.tags` [llmfit-python/hatch_build.py:81-88]().
2.  **Binary Resolution**:
    *   **Editable Installs**: It searches `target/debug/` or `target/release/` for a locally compiled binary [llmfit-python/hatch_build.py:105-124]().
    *   **Release Installs**: It looks for binaries in target-specific paths (e.g., `target/x86_64-unknown-linux-gnu/release/`) [llmfit-python/hatch_build.py:90-103]().
3.  **Version Verification**: Before bundling, it executes the binary with `--version` to ensure it matches the version defined in `Cargo.toml` or the `LLMFIT_VERSION` environment variable [llmfit-python/hatch_build.py:126-149]().
4.  **Injection**: It adds the binary to the `shared_scripts` build data, which ensures the installer places it in the environment's `bin` or `Scripts` directory [llmfit-python/hatch_build.py:171-180]().

### Platform Mapping
The package maps Python platform tags to Rust target triples via `TARGET_CONFIGS` [llmfit-python/hatch_build.py:41-51]().

| Python Platform Tag | Rust Target Triple | Binary Name |
| :--- | :--- | :--- |
| `manylinux_2_17_x86_64` | `x86_64-unknown-linux-gnu` | `llmfit` |
| `macosx_11_0_arm64` | `aarch64-apple-darwin` | `llmfit` |
| `win_amd64` | `x86_64-pc-windows-msvc` | `llmfit.exe` |

**Sources:**
- [llmfit-python/hatch_build.py:41-51]()
- [llmfit-python/hatch_build.py:76-180]()

## Data Flow: CLI Execution

When a user runs `llmfit` through the Python package, the execution flow moves from the Python interpreter back to the compiled Rust binary.

**Execution Flow Diagram**
```mermaid
graph TD
    User["User Command"] -- "python -m llmfit fit" --> Main["llmfit.__main__:main()"]
    Main -- "calls" --> Finder["llmfit.__init__:find_llmfit_bin()"]
    Finder -- "sysconfig.get_path('scripts')" --> Path["Resolve Binary Path"]
    Path -- "Binary Found" --> Exec["os.execv (Unix) / subprocess.run (Windows)"]
    Path -- "Binary Missing" --> Error["BinaryNotFoundError"]
    Exec -- "executes" --> RustBin["llmfit (Rust Binary)"]
```

**Sources:**
- [llmfit-python/src/llmfit/__init__.py:27-33]()
- [llmfit-python/src/llmfit/__main__.py:9-22]()

## Environment Variables

The build process can be influenced by specific environment variables:

*   **`LLMFIT_PYTHON_PLATFORM_TAG`**: Overrides the detected platform tag during release builds. This is essential for cross-compiling wheels in CI environments [llmfit-python/hatch_build.py:19-21, 154-165]().
*   **`LLMFIT_VERSION`**: Overrides the version string. If not set, the hook reads the version from the workspace `Cargo.toml` [llmfit-python/hatch_build.py:22-24, 66-69]().

## Programming Interface (API)

While primarily a CLI wrapper, `llmfit-python` exposes a small API for other Python tools to locate the binary.

### `find_llmfit_bin()`
This function uses `sysconfig` to locate the `llmfit` binary within the current Python environment's scripts directory [llmfit-python/src/llmfit/__init__.py:27-33]().

### `LlmfitError` and `BinaryNotFoundError`
Custom exceptions are provided to handle cases where the installation is corrupt or the binary is missing from the expected path [llmfit-python/src/llmfit/__init__.py:14-25]().

**Sources:**
- [llmfit-python/src/llmfit/__init__.py:14-34]()

## Testing Integration

The Python package includes a test suite that ensures the binary is correctly bundled and functional.

**Python-Rust Integration Diagram**
```mermaid
graph LR
    subgraph "Python_Space"
        Test["test_llmfit.py"]
        API["llmfit.find_llmfit_bin()"]
    end
    
    subgraph "File_System"
        Bin["llmfit (.exe)"]
    end
    
    subgraph "Rust_Space"
        Core["llmfit-core"]
    end

    Test -- "calls" --> API
    API -- "locates" --> Bin
    Test -- "subprocess.run" --> Bin
    Bin -- "compiled_from" --> Core
```

Tests marked with `@pytest.mark.rust_integration` specifically check that the compiled binary can be executed and returns a successful exit code when running `--help` [llmfit-python/tests/test_llmfit.py:27-32]().

**Sources:**
- [llmfit-python/tests/test_llmfit.py:15-37]()
- [llmfit-python/pyproject.toml:43-45]()

---

# Page: OpenClaw Integration

# OpenClaw Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/install-openclaw-skill.sh](scripts/install-openclaw-skill.sh)
- [skills/llmfit-advisor/SKILL.md](skills/llmfit-advisor/SKILL.md)

</details>



## Purpose and Scope

This document describes the integration between `llmfit` and the OpenClaw agent system via the `llmfit-advisor` skill. OpenClaw is an AI agent framework that can be extended with skills to perform specialized tasks. The `llmfit-advisor` skill enables OpenClaw agents to detect local hardware capabilities, recommend compatible LLM models, and automatically configure local inference providers (Ollama, vLLM, LM Studio) based on the recommendations.

The integration relies on the `llmfit` binary's JSON output modes to provide structured data to the agent, allowing it to bridge the gap between natural language requests (e.g., "What can I run?") and technical configuration (e.g., VRAM constraints and quantization levels).

---

## Integration Architecture

The `llmfit-advisor` skill acts as a bridge between the OpenClaw agent system and the `llmfit` binary, enabling agents to make hardware-aware model selection decisions.

### Data Flow Diagram

```mermaid
graph TB
    subgraph "OpenClaw Agent System"
        Agent["OpenClaw Agent<br/>(AI decision-making)"]
        SkillRegistry["Skill Registry<br/>(~/.openclaw/skills/)"]
        Config["openclaw.json<br/>(configuration file)"]
    end
    
    subgraph "llmfit-advisor Skill"
        SkillDef["SKILL.md<br/>(skill definition)"]
        Metadata["Skill Metadata<br/>(triggers, requirements)"]
        InstallSpec["Installation Specs<br/>(brew, cargo)"]
    end
    
    subgraph "llmfit Binary (Rust Core)"
        CLI["CLI Entry Point<br/>(main.rs)"]
        SystemCmd["llmfit system --json<br/>(hardware.rs)"]
        RecommendCmd["llmfit recommend --json<br/>(fit.rs)"]
    end
    
    subgraph "Local Inference Providers"
        Ollama["Ollama"]
        vLLM["vLLM"]
        LMStudio["LM Studio"]
    end
    
    Agent -->|"consults"| SkillRegistry
    SkillRegistry -->|"loads"| SkillDef
    SkillDef -->|"defines"| Metadata
    SkillDef -->|"specifies"| InstallSpec
    
    Agent -->|"executes"| SystemCmd
    Agent -->|"executes"| RecommendCmd
    
    SystemCmd -->|"returns SystemSpecs JSON"| Agent
    RecommendCmd -->|"returns ModelFit JSON"| Agent
    
    Agent -->|"updates"| Config
    Config -->|"configures"| Ollama
    Config -->|"configures"| vLLM
    Config -->|"configures"| LMStudio
```

**Sources:** [skills/llmfit-advisor/SKILL.md:1-28](), [scripts/install-openclaw-skill.sh:7-34]()

---

## Skill Definition and Metadata

The skill is defined in `skills/llmfit-advisor/SKILL.md`, providing both human-readable documentation and machine-parseable metadata in YAML frontmatter.

### Skill Metadata Structure

The frontmatter [skills/llmfit-advisor/SKILL.md:1-28]() defines the skill's identity and dependencies. The `requires.bins` field specifies that the `llmfit` binary must be available on the system `PATH`.

```mermaid
graph LR
    subgraph "SKILL.md Frontmatter"
        Name["name: llmfit-advisor"]
        Desc["description:<br/>Detect hardware and recommend models"]
        Meta["metadata.openclaw"]
        
        Meta --> Emoji["emoji: 🧠"]
        Meta --> Requires["requires.bins:<br/>['llmfit']"]
        Meta --> Install["install: []"]
        
        Install --> BrewSpec["id: brew<br/>kind: brew<br/>formula: llmfit"]
        Install --> CargoSpec["id: cargo<br/>kind: node<br/>label: cargo install llmfit"]
    end
```

**Sources:** [skills/llmfit-advisor/SKILL.md:1-28]()

### Trigger Phrases

The skill defines specific natural language phrases that activate the advisor. When an agent detects these triggers, it invokes the `llmfit` CLI to gather data.

| Trigger Category | Example Phrases |
|-----------------|-----------------|
| **Hardware Queries** | "which LLMs fit my hardware?", "what models fit my VRAM?" |
| **Recommendations** | "recommend a local model", "what's the best model for my GPU?" |
| **Specific Models** | "can I run Llama 70B locally?" |
| **Configuration** | "configure local models", "set up Ollama models" |

**Sources:** [skills/llmfit-advisor/SKILL.md:34-53]()

---

## Installation

### Automated Skill Installation
The repository provides a script to link the skill to the OpenClaw environment.

```bash
./scripts/install-openclaw-skill.sh
```

The script verifies the existence of `SKILL.md` [scripts/install-openclaw-skill.sh:12-15](), checks if `llmfit` is in the `PATH` [scripts/install-openclaw-skill.sh:18-25](), and copies the files to `~/.openclaw/skills/llmfit-advisor` [scripts/install-openclaw-skill.sh:28-29]().

### Manual Installation
Copy the skill directory directly:
```bash
mkdir -p ~/.openclaw/skills/llmfit-advisor
cp skills/llmfit-advisor/SKILL.md ~/.openclaw/skills/llmfit-advisor/
```

**Sources:** [scripts/install-openclaw-skill.sh:1-35](), [skills/llmfit-advisor/SKILL.md:10-26]()

---

## JSON Output Reference

The OpenClaw integration relies on the structured output of two specific subcommands.

### System Specs (`llmfit --json system`)
This command returns a `SystemSpecs` snapshot [skills/llmfit-advisor/SKILL.md:58-60](). The JSON output provides the agent with a snapshot of the available compute resources.

| Field | Meaning |
|-------|---------|
| `cpu_cores` | Number of logical CPU cores |
| `total_ram_gb` | Total system memory |
| `gpu_vram_gb` | Total VRAM (aggregated if multi-GPU) |
| `unified_memory` | `true` for Apple Silicon (VRAM = System RAM) |
| `backend` | Detection source (e.g., `Metal`, `Cuda`, `Rocm`) |

**Sources:** [skills/llmfit-advisor/SKILL.md:92-109]()

### Model Recommendations (`llmfit recommend --json`)
This command generates model recommendations ranked by composite score [skills/llmfit-advisor/SKILL.md:65-68]().

| Field | Description |
|-------|-------------|
| `score` | Composite score (0-100) based on Quality, Speed, Fit, Context |
| `fit_level` | `Perfect`, `Good`, `Marginal`, or `TooTight` |
| `run_mode` | `GPU`, `CPU+GPU Offload`, or `CPU` |
| `best_quant` | The optimal GGUF quantization level (e.g., `Q4_K_M`) |
| `estimated_tps` | Estimated tokens per second on detected hardware |

**Sources:** [skills/llmfit-advisor/SKILL.md:111-134]()

---

## Provider Configuration

Once a model is selected, the OpenClaw agent maps the HuggingFace name to a provider-specific identifier to update `openclaw.json`.

### Ollama Mapping
The skill includes a mapping table to translate HuggingFace IDs to Ollama tags:

| llmfit (HF) Name | Ollama Tag |
|------------------|------------|
| `meta-llama/Llama-3.1-8B-Instruct` | `llama3.1:8b` |
| `Qwen/Qwen2.5-Coder-7B-Instruct` | `qwen2.5-coder:7b` |
| `deepseek-ai/DeepSeek-R1-Distill-Qwen-32B` | `deepseek-r1:32b` |

### openclaw.json Example
The agent can programmatically update the user's configuration:

```json
{
  "models": {
    "providers": {
      "ollama": {
        "models": ["ollama/llama3.1:8b"]
      }
    }
  },
  "agents": {
    "defaults": { "model": { "primary": "ollama/llama3.1:8b" } }
  }
}
```

**Sources:** [skills/llmfit-advisor/SKILL.md:153-195]()

---

## Agent-Code Entity Mapping

This diagram maps the natural language intents used by OpenClaw to the internal Rust logic in `llmfit-core`.

```mermaid
graph LR
    subgraph "Natural Language Space (OpenClaw)"
        IntentSystem["'What hardware do I have?'"]
        IntentRecommend["'What coding model fits?'"]
        IntentFit["'Can I run Llama 70B?'"]
    end

    subgraph "Code Entity Space (llmfit-core)"
        HWDetect["SystemSpecs::detect()<br/>(hardware.rs)"]
        FitAnalyze["ModelFit::analyze()<br/>(fit.rs)"]
        RankAlgo["rank_models_by_fit()<br/>(fit.rs)"]
        DB["ModelDatabase<br/>(models.rs)"]
    end

    IntentSystem --> HWDetect
    IntentRecommend --> DB
    DB --> FitAnalyze
    FitAnalyze --> RankAlgo
    IntentFit --> FitAnalyze
    
    HWDetect -.->|"Provides Specs"| FitAnalyze
```

**Sources:** [skills/llmfit-advisor/SKILL.md:34-53](), [README.md:22-31]()

---

## Technical Implementation Details

### Detection Mechanics
The `llmfit-advisor` skill relies on `llmfit`'s ability to detect platform-specific hardware:
1. **NVIDIA**: via `nvidia-smi` [skills/llmfit-advisor/SKILL.md:220]().
2. **AMD**: via `rocm-smi` [skills/llmfit-advisor/SKILL.md:220]().
3. **Apple Silicon**: Unified memory detection [skills/llmfit-advisor/SKILL.md:220]().

### Fit Logic
The agent uses the `fit_level` field [skills/llmfit-advisor/SKILL.md:136-141]() to decide whether to suggest a model:
- **Perfect/Good**: Recommended as ideal or working well.
- **Marginal**: Recommended with a warning about performance or context limits.
- **TooTight**: Model does not fit and should not be recommended.

**Sources:** [skills/llmfit-advisor/SKILL.md:136-148](), [README.md:121-122]()

---

# Page: Live Benchmarking & Community Leaderboard

# Live Benchmarking & Community Leaderboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/benchmark_cache.json](data/benchmark_cache.json)
- [llmfit-core/data/baselines.json](llmfit-core/data/baselines.json)
- [llmfit-core/data/benchmark_cache.json](llmfit-core/data/benchmark_cache.json)
- [llmfit-core/data/benchmarks.yaml](llmfit-core/data/benchmarks.yaml)
- [llmfit-core/src/bench.rs](llmfit-core/src/bench.rs)
- [llmfit-core/src/benchmarks.rs](llmfit-core/src/benchmarks.rs)
- [llmfit-core/src/quality.rs](llmfit-core/src/quality.rs)
- [llmfit-tui/src/main.rs](llmfit-tui/src/main.rs)
- [llmfit-tui/src/theme.rs](llmfit-tui/src/theme.rs)
- [llmfit-tui/src/tui_ui.rs](llmfit-tui/src/tui_ui.rs)
- [scripts/scrape_benchmarks.py](scripts/scrape_benchmarks.py)

</details>



llmfit provides a comprehensive benchmarking suite for measuring real-world LLM inference performance. This includes local execution profiling via the `bench` command and integration with the **Community Leaderboard** at [localmaxxing.com](https://localmaxxing.com), allowing users to compare their hardware performance against global crowdsourced data.

## Inference Benchmarking Pipeline

The benchmarking system measures three primary metrics: **Time-to-First-Token (TTFT)**, **Tokens Per Second (TPS)**, and **Total Latency**. The pipeline supports Ollama, vLLM, and MLX endpoints [llmfit-core/src/bench.rs:1-5]().

### Data Structures
The core benchmarking logic utilizes three main structs to track and aggregate performance data:
*   `BenchRun`: Captures metrics for a single inference request, including prompt/output token counts and TTFT [llmfit-core/src/bench.rs:10-24]().
*   `BenchResult`: Container for all runs of a specific model/provider pair, including a summary [llmfit-core/src/bench.rs:28-33]().
*   `BenchSummary`: Statistical aggregation (Min, Max, Avg) across multiple runs [llmfit-core/src/bench.rs:37-45]().

### Execution Flow
When a benchmark is initiated (e.g., via `llmfit bench`), the system follows a standardized workflow:
1.  **Warmup**: A throwaway request ("Say hello") is sent to ensure the model is fully loaded into VRAM/RAM [llmfit-core/src/bench.rs:119-126]().
2.  **Iterative Testing**: Multiple runs are performed using a set of standard prompts (`BENCH_PROMPTS`) covering summarization, coding, and reasoning [llmfit-core/src/bench.rs:81-86]().
3.  **Provider-Specific Measurement**: 
    *   **Ollama**: Uses native timing from the `/api/generate` response (`eval_duration`, `prompt_eval_duration`) for high-precision TTFT [llmfit-core/src/bench.rs:174-180]().
    *   **OpenAI-Compatible (vLLM/MLX)**: Measures wall-clock time from request start to completion [llmfit-core/src/bench.rs:245-250]().

**Sources:** [llmfit-core/src/bench.rs:1-250]()

---

## Role-Based Quality Scoring

Beyond raw speed, llmfit evaluates model **Quality** using role-based rubrics defined in `benchmarks.yaml`. This produces a routing matrix to identify the best model for specific tasks (e.g., coding vs. general chat) [llmfit-core/src/quality.rs:1-4]().

### Quality Components
*   **Role Definitions**: The system recognizes 13 roles (e.g., `general`, `coding`, `fast`, `reasoning`) [llmfit-core/data/benchmarks.yaml:1-92]().
*   **Scoring Rules**: Each test uses regex-based `ScoringRule` objects to check for specific patterns in the output, applying weights or negations to calculate a score from 0-10 [llmfit-core/src/quality.rs:19-27]().
*   **Composite Score**: Blends `quality` and `speed` based on the `speed_weight` defined for the specific test [llmfit-core/src/quality.rs:66-74]().

### The Routing Matrix
The quality engine generates a `RoutingRecommendation` for each role, mapping the optimal model based on the highest composite score [llmfit-core/src/quality.rs:110-119]().

### Entity Relationship: Quality Evaluation
The following diagram illustrates how YAML definitions are transformed into scored results.

**Diagram: Quality Scoring Pipeline**
```mermaid
graph TD
    YAML["benchmarks.yaml"] -- "RoleDef" --> QC["QualityConfig"]
    QC -- "QualityTestDef" --> EVAL["evaluate_response()"]
    INPUT["Model Response"] --> EVAL
    RULES["ScoringRule (Regex)"] --> EVAL
    EVAL -- "0-10 Score" --> QR["QualityResult"]
    QR -- "Aggregation" --> RS["RoleScore"]
    RS --> ROUTE["RoutingRecommendation"]
```
**Sources:** [llmfit-core/src/quality.rs:19-119](), [llmfit-core/data/benchmarks.yaml:1-100]()

---

## Community Leaderboard Integration

llmfit integrates with the **localmaxxing.com** API to provide real-world performance context. It matches the user's local hardware against a global database of thousands of benchmark entries [llmfit-core/src/benchmarks.rs:1-5]().

### Hardware Matching Logic
The function `hw_query_params` maps the detected `SystemSpecs` to API query parameters:
*   **Unified Memory**: Identifies Apple Silicon chip families (M1, M2, M3, M4) and variants (Pro, Max, Ultra) [llmfit-core/src/benchmarks.rs:208-227]().
*   **Discrete GPU**: Matches by `gpu_name` (e.g., "RTX 4090") and VRAM capacity [llmfit-core/src/benchmarks.rs:229-233]().

### Data Flow & Caching
To ensure functionality without internet access, llmfit employs a two-tier data strategy:
1.  **Live API**: Attempts to fetch the latest rows from `https://localmaxxing.com/api/leaderboard` [llmfit-core/src/benchmarks.rs:11-12]().
2.  **Embedded Cache**: A `benchmark_cache.json` file is included at compile-time using `include_str!`, containing thousands of pre-scraped results for common hardware like the RTX 5090 or M4 Max [llmfit-core/src/benchmarks.rs:14-15](), [llmfit-core/data/benchmark_cache.json:1-68]().

### Entity Mapping: Local to Global
This diagram shows how local hardware detection triggers the retrieval of community data.

**Diagram: Hardware-Aware Leaderboard Retrieval**
```mermaid
graph LR
    subgraph "Local System"
        SPEC["SystemSpecs"] -- "hw_query_params()" --> QUERY["API Query"]
    end
    
    subgraph "Data Sources"
        QUERY -- "HTTPS GET" --> LMX["localmaxxing.com API"]
        QUERY -- "Fallback" --> CACHE["benchmark_cache.json (Embedded)"]
    end
    
    LMX -- "JSON" --> BE["BenchmarkEntry"]
    CACHE -- "JSON" --> BE
    BE -- "Render" --> TUI["TUI Benchmarks View"]
```
**Sources:** [llmfit-core/src/benchmarks.rs:1-15](), [llmfit-core/src/benchmarks.rs:205-235](), [llmfit-core/data/benchmark_cache.json:1-50]()

---

## TUI Benchmarking Interface

The TUI provides a dedicated view for visualizing both local bench results and community data.

### Bench View (`draw_bench`)
Displays live inference progress and results. It uses `ratatui` to render a table of runs showing:
*   **TPS**: Tokens per second.
*   **TTFT**: Time to first token.
*   **Total**: Total wall-clock time.
*   **Tokens**: Count of prompt and output tokens [llmfit-core/src/bench.rs:10-24]().

### Community Benchmarks View (`draw_benchmarks`)
Renders the `LeaderboardEntry` data, allowing users to see:
*   **Rank**: How a specific configuration performs relative to others.
*   **Quantization**: The impact of different bit-widths (e.g., Q4_K_M vs. UD-Q6_K_XL) on performance [llmfit-core/data/benchmark_cache.json:53-54]().
*   **Verified Status**: Indicates results from verified community members [llmfit-core/src/benchmarks.rs:175-177]().

### UI Implementation Details
The TUI switches to these views based on the `app.show_bench` and `app.show_benchmarks` flags [llmfit-tui/src/tui_ui.rs:48-51](). Navigation and rendering are handled in `tui_ui.rs`, leveraging the `ThemeColors` struct for status highlighting (e.g., `tc.good` for high TPS) [llmfit-tui/src/tui_ui.rs:141-145](), [llmfit-tui/src/theme.rs:106-145]().

**Sources:** [llmfit-tui/src/tui_ui.rs:26-66](), [llmfit-tui/src/tui_app.rs:14-18](), [llmfit-tui/src/theme.rs:106-145]()

---

# Page: Development & Contributing

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides technical guidance for developers who want to build, modify, or contribute to llmfit. It covers the development environment setup, project structure, contribution workflows, and release processes.

For detailed build instructions, see [Building from Source](#9.1). For testing infrastructure, see [Testing](#9.2). For release pipeline documentation, see [Release Process & CI/CD](#9.3). For the dependency catalog, see [Dependencies](#9.4).

---

## Development Overview

llmfit is a multi-component Rust workspace designed for hardware-aware LLM analysis. The codebase is organized into discrete crates with clear separation between core logic, terminal interfaces, and desktop/web presentation layers. Development follows standard Rust tooling conventions using `cargo` for building and testing, supplemented by `make` for common tasks and `scripts/` for database maintenance.

**Key development areas:**
- **Core logic (`llmfit-core`)** — Hardware detection, model scoring, and fit analysis algorithms.
- **Terminal UI (`llmfit-tui`)** — Interactive dashboard using `ratatui`.
- **Web Interface (`llmfit-web`)** — React-based dashboard served by the core API.
- **Desktop App (`llmfit-desktop`)** — Tauri-based wrapper for the core functionality.
- **Python Wrapper (`llmfit-python`)** — PyPI distribution logic using `hatch`.

Sources: [CONTRIBUTING.md:41-57](), [AGENTS.md:7-18]()

---

## Project Structure

```mermaid
graph TB
    subgraph "Workspace Crates"
        Core["llmfit-core<br/>Hardware detection<br/>Fit analysis<br/>API Server"]
        TUI["llmfit-tui<br/>Interactive Terminal UI<br/>ratatui implementation"]
        Web["llmfit-web<br/>React Dashboard<br/>Vite build"]
        Desktop["llmfit-desktop<br/>Tauri App<br/>WebView UI"]
        Python["llmfit-python<br/>PyPI Packaging<br/>hatch_build.py"]
    end
    
    subgraph "llmfit-core Internal Space"
        Hardware["hardware.rs<br/>SystemSpecs::detect()<br/>GPU Probing"]
        Models["models.rs<br/>ModelDatabase<br/>LlmModel"]
        Fit["fit.rs<br/>ModelFit::analyze()<br/>Scoring"]
    end
    
    subgraph "Data Assets"
        ModelJson["data/hf_models.json<br/>Embedded via include_str!"]
    end
    
    subgraph "CI/CD & Scripts"
        Scraper["scripts/scrape_hf_models.py<br/>HF API Scraper"]
        Makefile["Makefile<br/>build/test/fmt tasks"]
    end
    
    TUI --> Core
    Desktop --> Core
    Web -.->|Served by| Core
    
    Core --> Hardware
    Core --> Models
    Core --> Fit
    
    Models -.->|include_str!| ModelJson
    Scraper -->|Generates| ModelJson
    
    Makefile -->|Invokes| TUI
    Makefile -->|Invokes| Core
```

**Crate Responsibilities:**

| Crate | Primary Role | Key Entities |
|-------|--------------|--------------|
| `llmfit-core` | Business logic & API | `SystemSpecs`, `ModelFit`, `ModelDatabase` |
| `llmfit-tui` | Terminal Interface | `tui_app.rs`, `tui_ui.rs`, `tui_events.rs` |
| `llmfit-web` | Browser Interface | `src/api.test.js`, `App.test.jsx` |
| `llmfit-desktop` | GUI Application | `tauri::Builder`, `get_system_specs` |
| `llmfit-python` | Python Distribution | `hatch_build.py`, `test_llmfit.py` |

Sources: [CONTRIBUTING.md:41-57](), [AGENTS.md:19-55]()

---

## Development Workflow

The development lifecycle transitions from local Rust development to automated validation.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["Add new GPU support"]
        Bug["Fix memory calc bug"]
        UI["Add new TUI filter"]
    end

    subgraph "Code Entity Space"
        Detect["hardware.rs: detect_gpu()"]
        FitLogic["fit.rs: ModelFit::analyze()"]
        TuiApp["tui_app.rs: apply_filters()"]
    end

    Req --> Detect
    Bug --> FitLogic
    UI --> TuiApp
    
    subgraph "Workflow Actions"
        Build["make build"]
        Test["make test"]
        Lint["make clippy"]
        Fmt["make fmt"]
    end

    Detect --> Build
    FitLogic --> Test
    TuiApp --> Fmt
```

**Typical cycle:**
1. **Setup** — `make build` to compile the workspace.
2. **Database** — If updating models, run `python3 scripts/scrape_hf_models.py`.
3. **Validation** — Run `make test`, `make clippy`, and `make fmt` to ensure code quality.
4. **Contribution** — Follow [AGENTS.md]() conventions (no `unsafe`, no `.unwrap()` on user paths).

Sources: [CONTRIBUTING.md:13-39](), [AGENTS.md:84-117]()

---

## Setting Up Development Environment

### Prerequisites
- **Rust toolchain** — Edition 2024, MSRV 1.85+.
- **Python 3** — Required for model database scripts (stdlib only).
- **Git** — For version control.
- **Make** — For executing project tasks.

### Building from Source
```bash
# Clone the repository
git clone https://github.com/AlexsJones/llmfit.git
cd llmfit

# Standard builds
make build        # Debug build
make release      # Release build

# Running specific modes
cargo run -- --cli            # Classic table output
cargo run -- system           # Show detected hardware
```
For detailed instructions on Nix flakes and specific build targets, see [Building from Source](#9.1).

Sources: [CONTRIBUTING.md:5-30](), [AGENTS.md:11-16]()

---

## Release Process & CI/CD

llmfit uses an automated pipeline to handle its multi-platform nature.

- **Automated Releases** — Uses `release-please` for versioning and changelog generation.
- **Multi-platform Rust builds** — Handled via GitHub Actions for Linux, macOS, and Windows.
- **Distribution** — Publishes to crates.io, PyPI (via `llmfit-python`), and Homebrew taps.
- **Docker** — Automated image builds for containerized deployment.

For details on the desktop app release workflow or PyPI wheel publishing, see [Release Process & CI/CD](#9.3).

Sources: [CONTRIBUTING.md:109](), [AGENTS.md:3-6]()

---

## Dependencies

The workspace maintains a strict dependency policy, preferring well-maintained crates with minimal transitive trees.
- **UI:** `ratatui` (TUI), `crossterm` (Terminal handling), `tabled` (CLI tables).
- **System:** `sysinfo` (Hardware detection).
- **Core:** `clap` (CLI arguments), `serde` (JSON parsing).
- **Networking:** `axum` (API), `tokio` (Async runtime), `async-nats` (Event publishing).

For a full catalog and the workspace dependency resolution policy, see [Dependencies](#9.4).

Sources: [AGENTS.md:127-134](), [CONTRIBUTING.md:100-101]()

---

## Contributing Guidelines

1. **Model Updates** — Modify `TARGET_MODELS` in `scripts/scrape_hf_models.py` and run `make update-models`.
2. **Code Quality** — No `unsafe` code is permitted. Use proper error handling instead of `.unwrap()`.
3. **TUI State** — Keep rendering stateless; `tui_ui::draw()` must not mutate application state.
4. **Testing** — Verify changes with `make test`. Add CLI smoke tests in `llmfit-tui/tests/cli_smoke.rs` for new features.

Sources: [CONTRIBUTING.md:86-102](), [AGENTS.md:86-94]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [llmfit-core/data/docker_models.json](llmfit-core/data/docker_models.json)
- [scripts/scrape_docker_models.py](scripts/scrape_docker_models.py)
- [scripts/update_models.sh](scripts/update_models.sh)

</details>



This document guides developers through compiling `llmfit` from source code. It covers prerequisites, build configuration, compilation process, and model database management. `llmfit` is a multi-component workspace, and this page details how to build the core logic, the TUI, and associated catalogs.

---

## Prerequisites

Building `llmfit` requires the Rust toolchain. The project uses Rust edition 2024 [AGENTS.md:13-16]().

**Install Rust:**

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

**Python 3:**
Required for running model database scrapers and update scripts [scripts/update_models.sh:28-31]().

**Nix (Optional):**
If you use Nix, a `flake.nix` is provided for a reproducible development environment [flake.nix:1-47]().

---

## Workspace Structure

The `llmfit` project is organized as a Cargo workspace [flake.nix:13]().

| Component | Path | Description |
|-----------|------|-------------|
| `llmfit-core` | `./llmfit-core` | Core logic: hardware detection, model fitting, and providers [AGENTS.md:25-38](). |
| `llmfit` (TUI/CLI) | `./llmfit-tui` | The primary terminal interface and CLI entry point [AGENTS.md:21-23](). |
| `llmfit-python` | `./llmfit-python` | Python wrapper for the compiled Rust binary. |

Sources: [flake.nix:24-26](), [AGENTS.md:7-54]()

---

## Build Commands (Makefile)

A `Makefile` is provided to simplify common development tasks [Makefile:1-80]().

| Target | Command | Description |
|--------|---------|-------------|
| `make build` | `cargo build` | Build debug binary [Makefile:26-27](). |
| `make release` | `cargo build --release` | Build optimized release binary [Makefile:30-31](). |
| `make check` | `cargo check` | Fast compilation check without building [Makefile:63-64](). |
| `make fmt` | `cargo fmt` | Format code with `rustfmt` [Makefile:67-68](). |
| `make clippy` | `cargo clippy -- -D warnings` | Run linter and treat warnings as errors [Makefile:71-72](). |
| `make test` | `cargo test` | Run all unit tests [Makefile:42-43](). |
| `make install` | `cargo install --path .` | Install release binary to `~/.cargo/bin` [Makefile:75-76](). |

Sources: [Makefile:7-23](), [Makefile:26-76]()

---

## Reproducible Builds with Nix

For developers using Nix, the provided `flake.nix` ensures a consistent environment [flake.nix:1-47]().

**Enter development shell:**
```bash
nix develop
```
This shell includes `rustc`, `cargo`, `rust-analyzer`, `clippy`, and `rustfmt` [flake.nix:37-45]().

**Build using Nix:**
```bash
nix build .#default
```
The Nix build specifically targets the `llmfit` package (TUI) and includes tests for both `llmfit` and `llmfit-core` [flake.nix:24-26]().

Sources: [flake.nix:10-45]()

---

## Model Database Management

The model database consists of JSON files embedded into the binary at compile time via `include_str!` [AGENTS.md:31-32]().

### Data Flow and Compilation

The following diagram bridges the script-based data collection to the Rust code entities.

**Model Database Compilation Flow**

```mermaid
graph TD
    subgraph "Natural Language Space (Metadata)"
        HF["HuggingFace Repos"]
        DH["Docker Hub ai/ namespace"]
    end

    subgraph "Script Space"
        ScrapeHF["scripts/scrape_hf_models.py"]
        ScrapeDocker["scripts/scrape_docker_models.py"]
        UpdateSH["scripts/update_models.sh"]
    end

    subgraph "Code Entity Space (Rust)"
        DataFile["data/hf_models.json"]
        DockerFile["llmfit-core/data/docker_models.json"]
        ModDB["models.rs: ModelDatabase"]
        LlmM["models.rs: LlmModel"]
    end

    HF -- "fetched by" --> ScrapeHF
    ScrapeHF -- "generates" --> DataFile
    DH -- "queried by" --> ScrapeDocker
    DataFile -- "cross-referenced" --> ScrapeDocker
    ScrapeDocker -- "generates" --> DockerFile
    UpdateSH -- "orchestrates" --> ScrapeHF
    DataFile -- "include_str!" --> ModDB
    ModDB -- "deserializes to" --> LlmM
```

Sources: [scripts/update_models.sh:11-13](), [scripts/scrape_docker_models.py:1-11](), [AGENTS.md:31-33](), [llmfit-core/data/docker_models.json:1-5]()

### Update Pipeline Details

Developers can refresh the model data using provided automation [scripts/update_models.sh:1-108]().

**Common Tasks:**
- **Update HuggingFace Models:** `make update-models` runs `scripts/update_models.sh`. It performs a backup of `data/hf_models.json`, runs the Python scraper, verifies the JSON integrity, and executes `cargo build --release` to embed the new data [scripts/update_models.sh:34-80](), [Makefile:46-47]().
- **Update Docker Models:** `make update-docker-models` runs `scripts/scrape_docker_models.py` which queries the Docker Hub API for the `ai/` namespace and maps tags to HuggingFace names [scripts/scrape_docker_models.py:19-24](), [Makefile:50-51]().
- **Full Catalog Refresh:** `make update-catalogs` runs the HF scraper first, followed by the Docker scraper, and finally rebuilds the binary [Makefile:57-60]().

Sources: [scripts/update_models.sh:42-93](), [Makefile:45-60](), [llmfit-core/data/docker_models.json:1-10]()

---

## AGENTS.md Conventions

When contributing or automating tasks with AI agents, follow the instructions in `AGENTS.md` [AGENTS.md:1-4]().

**Key Conventions:**
- **No Unsafe:** The project prohibits `unsafe` code [AGENTS.md:29](), [AGENTS.md:86]().
- **Stable Toolchain:** Only stable Rust features are allowed [AGENTS.md:15]().
- **Model Formulas:** RAM and VRAM requirements are calculated based on parameter counts and quantization (Q4_K_M by default) [AGENTS.md:72-73]().
- **Stateless UI:** TUI rendering in `tui_ui.rs` must remain stateless [AGENTS.md:50](), [AGENTS.md:92]().

**Development Workflow Diagram**

```mermaid
graph LR
    subgraph "Development Tasks"
        Fmt["make fmt"]
        Check["make check"]
        Clip["make clippy"]
        Test["make test"]
    end

    subgraph "Rust Toolchain"
        RFmt["rustfmt"]
        CCheck["cargo check"]
        Clippy["clippy"]
        CTest["cargo test"]
    end

    Fmt --> RFmt
    Check --> CCheck
    Clip --> Clippy
    Test --> CTest
```

Sources: [Makefile:62-76](), [AGENTS.md:13-16](), [flake.nix:37-45]()

---

## Troubleshooting

### JSON Verification Failures
The `update_models.sh` script uses `python3 -m json.tool` to verify that the generated model database is valid before attempting a build [scripts/update_models.sh:60-69](). If this fails, the script will attempt to restore the backup file [scripts/update_models.sh:64-67]().

### Missing Toolchain
If `cargo` is not found during an update, the `update_models.sh` script will skip the rebuild phase and advise the user to run it manually [scripts/update_models.sh:94-97]().

Sources: [scripts/update_models.sh:60-69](), [scripts/update_models.sh:94-97]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-python/LICENSE](llmfit-python/LICENSE)
- [llmfit-python/Makefile](llmfit-python/Makefile)
- [llmfit-python/hatch_build.py](llmfit-python/hatch_build.py)
- [llmfit-python/pyproject.toml](llmfit-python/pyproject.toml)
- [llmfit-python/src/llmfit/__init__.py](llmfit-python/src/llmfit/__init__.py)
- [llmfit-python/src/llmfit/__main__.py](llmfit-python/src/llmfit/__main__.py)
- [llmfit-python/tests/test_llmfit.py](llmfit-python/tests/test_llmfit.py)
- [llmfit-tui/tests/cli_smoke.rs](llmfit-tui/tests/cli_smoke.rs)
- [llmfit-web/src/App.test.jsx](llmfit-web/src/App.test.jsx)
- [llmfit-web/src/api.test.js](llmfit-web/src/api.test.js)
- [scripts/test_api.py](scripts/test_api.py)

</details>



This page documents the test infrastructure for the `llmfit` workspace. The project employs a multi-layered testing strategy encompassing Rust CLI smoke tests, Python integration tests, React frontend unit tests, and a dedicated API validation suite.

## Test Infrastructure Overview

The test suite is designed to validate the end-to-end data flow from hardware detection and model analysis to the final presentation in various user interfaces.

### Data Flow and Testing Touchpoints

The following diagram illustrates how different test suites target specific layers of the `llmfit` architecture.

**Test Coverage Map**
```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        A["App.test.jsx"] -- "renders" --> B["React UI Components"]
        C["api.test.js"] -- "validates" --> D["API Query Building"]
    end

    subgraph "Code Entity Space"
        E["cli_smoke.rs"] -- "executes" --> F["llmfit CLI binary"]
        G["test_api.py"] -- "requests" --> H["axum::Router (serve_api.rs)"]
        I["test_llmfit.py"] -- "invokes" --> J["find_llmfit_bin()"]
        
        F -- "calls" --> K["llmfit_core::fit::rank_models_by_fit"]
        H -- "calls" --> K
        K -- "reads" --> L["llmfit_core::models::ModelDatabase"]
    end

    B -- "fetches" --> H
    J -- "wraps" --> F
```
Sources: [llmfit-web/src/App.test.jsx:1-10](), [llmfit-tui/tests/cli_smoke.rs:1-15](), [scripts/test_api.py:1-11](), [llmfit-python/tests/test_llmfit.py:27-32]()

---

## Rust CLI Smoke Tests

Located in `llmfit-tui/tests/cli_smoke.rs`, these integration tests use the `assert_cmd` crate to execute the compiled `llmfit` binary and verify its output.

### Key Test Cases
*   **Metadata Validation**: Ensures `--help` and `--version` return correct strings matching the `CARGO_PKG_VERSION` [llmfit-tui/tests/cli_smoke.rs:17-45]().
*   **JSON Schema Integrity**: Validates that `llmfit --json system` and `llmfit --json list` return valid JSON objects with required keys like `available_ram_gb`, `cpu_cores`, and `backend` [llmfit-tui/tests/cli_smoke.rs:47-73]().
*   **Hardware Overrides**: Tests the `fit` subcommand with simulated hardware flags (e.g., `--memory 8G`, `--ram 16G`) to ensure the analysis engine respects constraints and limits [llmfit-tui/tests/cli_smoke.rs:75-106]().
*   **Boundary Conditions**: Verifies that extremely constrained hardware (e.g., 1MB RAM) correctly returns an empty model list when filtered with `--perfect` [llmfit-tui/tests/cli_smoke.rs:109-132]().
*   **Argument Validation**: Ensures the `cpu_cores` parser rejects invalid values like zero [llmfit-tui/tests/cli_smoke.rs:135-141]().

Sources: [llmfit-tui/tests/cli_smoke.rs:1-142]()

---

## Web API & Frontend Tests

The web dashboard (`llmfit-web`) uses `vitest` and `React Testing Library` to validate the frontend logic and API interaction.

### API Logic (`api.test.js`)
This file tests the `buildModelsQuery` function, ensuring that the frontend's filter state (search, runtime, use case) is correctly transformed into URL query parameters for the Axum backend [llmfit-web/src/api.test.js:1-88](). It specifically validates:
*   Mapping of filter state to API parameters [llmfit-web/src/api.test.js:4-24]().
*   Handling of "too-tight" mode which sets `include_too_tight=true` [llmfit-web/src/api.test.js:26-41]().
*   Injection of hardware simulation parameters (`ram_gb`, `vram_gb`, `cpu_cores`) [llmfit-web/src/api.test.js:65-87]().

### UI Component Tests (`App.test.jsx`)
*   **Mocking**: Uses `vi.stubGlobal('fetch', ...)` to simulate backend responses for `/api/v1/system` and `/api/v1/models` [llmfit-web/src/App.test.jsx:109-123]().
*   **State Management**: Verifies that changing the "Sort" dropdown triggers a new fetch with the appropriate `sort=tps` parameter [llmfit-web/src/App.test.jsx:147-161]().
*   **Internationalization**: Tests that the UI correctly defaults to Chinese when `navigator.language` is `zh-CN` [llmfit-web/src/App.test.jsx:217-226]().
*   **Error Handling**: Verifies that a failed model fetch displays an actionable error message mentioning `llmfit serve` [llmfit-web/src/App.test.jsx:175-192]().

Sources: [llmfit-web/src/api.test.js:1-102](), [llmfit-web/src/App.test.jsx:1-243]()

---

## Python Integration Tests

The `llmfit-python` package includes tests to ensure the Python wrapper correctly locates and interacts with the Rust binary. The build process uses a custom `hatch_build.py` hook to inject the correct platform-specific binary into the wheel [llmfit-python/hatch_build.py:76-80]().

### Implementation Details
*   **Binary Discovery**: `test_find_llmfit_bin_raises_when_missing` verifies that the `BinaryNotFoundError` is raised if the binary is missing from the `scripts` directory [llmfit-python/tests/test_llmfit.py:15-20]().
*   **Rust Integration Marker**: Tests decorated with `@pytest.mark.rust_integration` perform actual subprocess calls to the compiled binary (e.g., `llmfit --help`) to verify it is executable in the Python environment [llmfit-python/tests/test_llmfit.py:27-32]().
*   **Version Consistency**: The build hook verifies that the binary version matches the `Cargo.toml` or `LLMFIT_VERSION` environment variable during the build process [llmfit-python/hatch_build.py:127-150]().

Sources: [llmfit-python/tests/test_llmfit.py:1-37](), [llmfit-python/src/llmfit/__init__.py:27-33](), [llmfit-python/hatch_build.py:1-168]()

---

## API Validation Script

The `scripts/test_api.py` script provides a comprehensive validation suite for the `llmfit serve` REST API. It can either test an existing server or spawn one automatically using `cargo run` [scripts/test_api.py:5-10]().

**API Request Lifecycle**
```mermaid
sequenceDiagram
    participant S as test_api.py
    participant B as llmfit serve (Axum)
    participant C as llmfit_core
    
    S->>B: GET /api/v1/system
    B->>C: detect_hardware()
    C-->>B: SystemSpecs
    B-->>S: 200 OK (JSON)
    
    S->>B: GET /api/v1/models?limit=3&sort=score
    B->>C: rank_models_by_fit()
    C-->>B: Vec<ModelFit>
    B-->>S: 200 OK (JSON Envelope)
```

### Key Validations
*   **Health Check**: Verifies `/health` returns status `ok` and node metadata [scripts/test_api.py:54-61]().
*   **Envelope Integrity**: Checks that responses include `node`, `system`, and `filters` metadata alongside the `models` array [scripts/test_api.py:74-81]().
*   **Filtering Logic**: Ensures `/api/v1/models/top` strictly excludes models with a `fit_level` of `too_tight` [scripts/test_api.py:83-89]().
*   **Sorting**: Validates that `sort=score` returns models in non-increasing order of their score [scripts/test_api.py:159-174]().
*   **Error Handling**: Confirms that invalid query parameters (e.g., `min_fit=nope`) return a `400 Bad Request` [scripts/test_api.py:153-157]().

Sources: [scripts/test_api.py:1-189]()

---

## Guidelines for Adding New Tests

1.  **Core Logic**: Add unit tests within the `llmfit-core` modules (e.g., `fit.rs`) for mathematical calculations.
2.  **CLI Features**: Add a new `#[test]` function in `llmfit-tui/tests/cli_smoke.rs` using the `run_json_command` helper [llmfit-tui/tests/cli_smoke.rs:4-15]().
3.  **API Endpoints**: Add a corresponding `test_*` function in `scripts/test_api.py` and use `_expect_keys` to validate the JSON shape [scripts/test_api.py:49-52]().
4.  **Frontend**: If adding a new UI component, create or update a `.test.jsx` file in `llmfit-web/src/` and mock the API response using `installFetchMock` [llmfit-web/src/App.test.jsx:109-123]().
5.  **Python**: If modifying the binary wrapper, update `llmfit-python/tests/test_llmfit.py`. Run tests via `make test` in the `llmfit-python` directory [llmfit-python/Makefile:31-32]().

---

# Page: Release Process & CI/CD

# Release Process & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/release-desktop.yml](.github/workflows/release-desktop.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [release-please-config.json](release-please-config.json)
- [version.txt](version.txt)

</details>



This page documents the automated release pipeline for `llmfit`. The project utilizes a sophisticated CI/CD stack to manage versioning, multi-platform compilation, containerization, and distribution across multiple package managers (crates.io, PyPI, Homebrew).

## Release Workflow Overview

The release process is orchestrated by two primary GitHub Action workflows: `release-please.yml` for version management and `release.yml` for artifact generation.

```mermaid
graph TD
    subgraph "Phase 1: Versioning"
        Main["Push to main"] --> RP["release-please-action<br/>.github/workflows/release-please.yml"]
        RP --> PR["Release PR<br/>(Bumps version, updates CHANGELOG)"]
        PR -- "Merge PR" --> Tag["Create Git Tag<br/>(e.g., v0.9.14)"]
    end

    subgraph "Phase 2: Build & Distribute"
        Tag --> Rel["Release Workflow<br/>.github/workflows/release.yml"]
        Rel --> Build["Build Matrix<br/>(8 targets)"]
        Build --> Sign["Sign Windows Binaries<br/>(SignPath)"]
        Sign --> GHRel["GitHub Release<br/>(Assets + Checksums)"]
        
        GHRel --> Crates["Publish to crates.io"]
        GHRel --> Docker["Build & Push Docker<br/>.github/workflows/docker.yml"]
        GHRel --> Python["Publish to PyPI<br/>(llmfit-python)"]
        GHRel --> Brew["Update Homebrew Tap"]
    end

    subgraph "Phase 3: Desktop"
        MacTag["Push v*-mac Tag"] --> Desktop["Desktop Release Workflow<br/>.github/workflows/release-desktop.yml"]
        Desktop --> Tauri["Build Tauri Bundle<br/>(macOS .app)"]
        Tauri --> GHRel
    end
```

**Sources:** [.github/workflows/release-please.yml:1-22](), [.github/workflows/release.yml:1-150](), [.github/workflows/release-desktop.yml:1-40]()

## Automated Versioning (Release Please)

`llmfit` uses `release-please` to automate versioning based on [Conventional Commits](https://www.conventionalcommits.org/).

*   **Mechanism**: When changes are merged to `main`, `release-please` opens a "Release PR" that updates `CHANGELOG.md`, `.release-please-manifest.json`, and `Cargo.toml` [release-please-config.json:1-21]().
*   **Trigger**: Merging this PR creates a GitHub Release and a corresponding Git tag (e.g., `v0.9.34`) [.release-please-manifest.json:1-3]().
*   **Cargo.lock Sync**: To ensure the workspace remains consistent, the workflow automatically runs `cargo update --workspace` and commits the updated `Cargo.lock` to the release branch before the PR is merged [.github/workflows/release-please.yml:29-41]().

**Sources:** [.github/workflows/release-please.yml:13-41](), [release-please-config.json:1-21](), [CHANGELOG.md:1-50]()

## Multi-Platform Build Pipeline

The `build` job in `release.yml` compiles the Rust binary for 9 specific targets across Linux, macOS, and Windows.

### Build Matrix Configuration

| Target Triple | OS Runner | Tool | Static/Dynamic |
| :--- | :--- | :--- | :--- |
| `x86_64-unknown-linux-musl` | `ubuntu-latest` | `cross` | Static (musl) |
| `aarch64-unknown-linux-musl` | `ubuntu-latest` | `cross` | Static (musl) |
| `x86_64-unknown-linux-gnu` | `ubuntu-latest` | `cargo` | Dynamic (glibc) |
| `aarch64-unknown-linux-gnu` | `ubuntu-latest` | `cross` | Dynamic (glibc) |
| `riscv64gc-unknown-linux-gnu` | `ubuntu-latest` | `cross` | Dynamic (glibc) |
| `x86_64-apple-darwin` | `macos-latest` | `cargo` | macOS Intel |
| `aarch64-apple-darwin` | `macos-latest` | `cargo` | macOS Silicon |
| `x86_64-pc-windows-msvc` | `windows-latest` | `cargo` | Windows x64 |
| `aarch64-pc-windows-msvc` | `windows-latest` | `cargo` | Windows ARM64 |

**Sources:** [.github/workflows/release.yml:30-78]()

### Build Implementation Details
For every target, the workflow first builds the web dashboard assets in `llmfit-web` using `npm run build` [.github/workflows/release.yml:93-97](). These assets are then embedded into the final binary via Rust's `include_str!` or similar macros during the `cargo build --release` step [.github/workflows/release.yml:103-110]().

### Windows Binary Signing
Windows executables undergo an additional `sign-windows` job. This job extracts `llmfit.exe` from the initial build artifact, submits it to **SignPath** for Authenticode signing, and repackages it into the final `.zip` archive [.github/workflows/release.yml:158-214]().

**Sources:** [.github/workflows/release.yml:93-110](), [.github/workflows/release.yml:158-214]()

## Distribution Channels

### 1. Docker Images
The `docker.yml` workflow builds multi-arch images (`linux/amd64`, `linux/arm64`) using a multi-stage `Dockerfile`.
*   **Stage 1 (Builder)**: Uses `rust:1.95-slim-bookworm` to ensure glibc compatibility with the runtime stage. It installs `pkg-config` and `libssl-dev`, copies the workspace, and builds the release binary for `llmfit` [.Dockerfile:9-30]().
*   **Stage 2 (Runtime)**: Uses `debian:bookworm-slim` and installs `pciutils` and `lshw` to support hardware detection at runtime [.Dockerfile:33-39]().
*   **Output**: Images are pushed to `ghcr.io/alexsjones/llmfit` with semver tags [.github/workflows/docker.yml:39-57]().

### 2. PyPI (llmfit-python)
The Python package is a thin wrapper that bundles the pre-built Rust binary.
*   **Build Hook**: `llmfit-python/hatch_build.py` uses a `LlmfitBinaryBuildHook` to locate the correct binary for the target platform (e.g., mapping `manylinux_2_17_x86_64` to `x86_64-unknown-linux-gnu`) [llmfit-python/hatch_build.py:75-102]().
*   **Platform Tagging**: It overrides the wheel platform tag so that PyPI users receive the binary compatible with their OS and architecture [llmfit-python/hatch_build.py:159-166]().
*   **Version Sync**: The `LlmfitMetadataHook` ensures the Python package version matches the workspace version in `Cargo.toml` [llmfit-python/hatch_build.py:53-73]().

### 3. Desktop Application
Desktop releases for macOS are triggered by tags matching `v*-mac` [.github/workflows/release-desktop.yml:3-6]().
*   **Tauri Build**: The workflow installs the `tauri-cli` and runs `cargo tauri build --bundles app` inside the `llmfit-desktop` directory [.github/workflows/release-desktop.yml:35-40]().
*   **Packaging**: The resulting `.app` bundle is compressed into a `.tar.gz` and uploaded to the GitHub Release [.github/workflows/release-desktop.yml:42-63]().

**Sources:** [Dockerfile:1-47](), [.github/workflows/docker.yml:1-60](), [llmfit-python/hatch_build.py:1-170](), [.github/workflows/release-desktop.yml:1-86]()

## Release Data Flow

The following diagram maps the release pipeline to the specific code entities involved in the build process.

```mermaid
graph LR
    subgraph "Source Space"
        WS_TOML["Cargo.toml<br/>(Workspace Version)"]
        VER_TXT["version.txt"]
        MANIFEST[".release-please-manifest.json"]
    end

    subgraph "Build Space (Hatch/Cargo)"
        HATCH["hatch_build.py<br/>(LlmfitBinaryBuildHook)"]
        META["hatch_build.py<br/>(LlmfitMetadataHook)"]
        CORE["llmfit-core"]
        TUI["llmfit-tui"]
    end

    subgraph "Artifact Space"
        BIN["llmfit (Binary)"]
        WHL["llmfit-python (Wheel)"]
        DOCKER["Docker Image"]
    end

    WS_TOML --> MANIFEST
    MANIFEST --> VER_TXT
    WS_TOML --> META
    CORE --> BIN
    TUI --> BIN
    BIN --> HATCH
    HATCH --> WHL
    BIN --> DOCKER
```

**Sources:** [llmfit-python/hatch_build.py:53-170](), [version.txt:1](), [.release-please-manifest.json:1-3](), [Dockerfile:15-25]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [llmfit-core/Cargo.toml](llmfit-core/Cargo.toml)
- [llmfit-tui/Cargo.toml](llmfit-tui/Cargo.toml)
- [llmfit-web/package.json](llmfit-web/package.json)

</details>



This page catalogs and explains all external dependencies used by the `llmfit` workspace, including Rust crates for core/TUI logic, web dependencies for the dashboard, and integration protocols like MCP and NATS.

## Workspace Dependency Policy

`llmfit` is organized as a Cargo workspace containing multiple packages to ensure modularity and separation of concerns:
- `llmfit-core`: The engine for hardware detection, model analysis, and provider integration [llmfit-core/Cargo.toml:2-6]().
- `llmfit` (llmfit-tui): The main TUI/CLI application and API server [llmfit-tui/Cargo.toml:2-7]().
- `llmfit-web`: The React-based web dashboard [llmfit-web/package.json:2-4]().
- `llmfit-desktop`: The Tauri-based desktop application [Cargo.toml:2-2]().

**Sources:** [Cargo.toml:1-5](), [llmfit-tui/Cargo.toml:1-12](), [llmfit-core/Cargo.toml:1-12]()

## Rust Dependencies (Backend & CLI)

The workspace leverages a robust set of Rust crates to handle system-level interactions and terminal rendering.

| Crate | Version | Purpose | Primary Consumers |
|-------|---------|---------|-------------------|
| `ratatui` | 0.30 | Terminal UI framework for layout and widgets [llmfit-tui/Cargo.toml:32]() | `llmfit-tui` |
| `crossterm` | 0.29 | Cross-platform terminal manipulation and event handling [llmfit-tui/Cargo.toml:33]() | `llmfit-tui` |
| `clap` | 4.6 | CLI argument parsing with `derive` and `env` features [llmfit-tui/Cargo.toml:25]() | `llmfit-tui` |
| `sysinfo` | 0.39 | System hardware detection (CPU/RAM) [llmfit-core/Cargo.toml:21]() | `llmfit-core` |
| `axum` | 0.8 | High-performance HTTP server for the REST API [llmfit-tui/Cargo.toml:38]() | `llmfit-tui` |
| `tokio` | 1.52 | Async runtime for networking, signals, and multi-threading [llmfit-tui/Cargo.toml:39]() | `llmfit-tui` |
| `serde` | 1.0 | Serialization/Deserialization framework [llmfit-core/Cargo.toml:18]() | All packages |
| `ureq` | 3.2 | Synchronous HTTP client for HuggingFace/Provider checks [llmfit-core/Cargo.toml:22]() | `llmfit-core` |
| `rmcp` | 1.7 | Implementation of the Model Context Protocol (MCP) [llmfit-tui/Cargo.toml:40]() | `llmfit-tui` |
| `async-nats` | 0.49 | Optional NATS client for event publishing [llmfit-tui/Cargo.toml:41]() | `llmfit-tui` |
| `tabled` | 0.21 | ASCII table formatting for CLI output [llmfit-tui/Cargo.toml:29]() | `llmfit-tui` |

### Implementation Detail: CLI & TUI Integration

The `llmfit` binary uses `clap` to route commands. If no subcommand is provided, it defaults to launching the interactive TUI.

**Code Entity Mapping: CLI to TUI Flow**
```mermaid
graph TD
    subgraph "llmfit-tui (Application Layer)"
        Main["main.rs"]
        TuiApp["tui_app.rs"]
        TuiEvents["tui_events.rs"]
        ServeApi["serve_api.rs"]
    end

    subgraph "External Rust Crates"
        Clap["clap 4.6"]
        Ratatui["ratatui 0.30"]
        Crossterm["crossterm 0.29"]
        Axum["axum 0.8"]
        Tokio["tokio 1.52"]
        RMCP["rmcp 1.7"]
    end

    Main -->|"parse args"| Clap
    Main -->|"init UI"| TuiApp
    Main -->|"spawn server"| ServeApi
    TuiApp -->|"render widgets"| Ratatui
    TuiEvents -->|"read input"| Crossterm
    ServeApi -->|"route requests"| Axum
    ServeApi -->|"MCP tools"| RMCP
    ServeApi -->|"runtime"| Tokio
```

**Sources:** [llmfit-tui/Cargo.toml:23-41](), [llmfit-tui/src/main.rs:1-18]()

## Web Dependencies (Dashboard)

The `llmfit-web` project is a React application built with Vite. It consumes the `llmfit` REST API to provide a visual interface for model fitting and hardware simulation.

| Dependency | Version | Purpose |
|------------|---------|---------|
| `react` | 18.2.0 | Core UI library [llmfit-web/package.json:14]() |
| `vite` | 5.4.12 | Frontend build tool and dev server [llmfit-web/package.json:22]() |
| `vitest` | 2.1.8 | Unit testing framework [llmfit-web/package.json:23]() |
| `@testing-library/react` | 16.2.0 | React component testing [llmfit-web/package.json:19]() |

**Sources:** [llmfit-web/package.json:1-25]()

## Integration & Protocol Dependencies

`llmfit` implements modern integration protocols to allow LLMs and other services to query hardware capabilities.

- **RMCP (Model Context Protocol)**: Uses the `rmcp` crate to provide a server-side implementation of MCP tools, allowing agents to call `recommend_models` or `get_system_specs` [llmfit-tui/Cargo.toml:40]().
- **NATS**: Enabled via the `nats` feature, using `async-nats` to publish system events and model fit updates to a NATS message broker [llmfit-tui/Cargo.toml:21,41]().

**Code Entity Mapping: Core Logic to System Specs**
```mermaid
graph LR
    subgraph "llmfit-core (System Detection)"
        SysInfo["sysinfo 0.39"]
        Which["which 8.0.2"]
        Hardware["hardware.rs"]
    end

    subgraph "System Resources"
        CPU["/proc/cpuinfo / WMI"]
        RAM["GlobalMemoryStatusEx / sysctl"]
        GPU["nvidia-smi / rocm-smi"]
    end

    Hardware -->|"detect CPU/RAM"| SysInfo
    Hardware -->|"find CLI tools"| Which
    SysInfo --> CPU
    SysInfo --> RAM
    Which --> GPU
```

**Sources:** [llmfit-core/Cargo.toml:14-24](), [Cargo.lock:142-175]()

## Testing Dependencies

The workspace uses specific crates to ensure CLI reliability and API correctness:

- **assert_cmd**: Executes the `llmfit` binary in integration tests to verify exit codes and output [llmfit-tui/Cargo.toml:46]().
- **http-body-util** & **tower**: Used to mock and test `axum` service layers without full network overhead [llmfit-tui/Cargo.toml:44-45]().
- **schemars**: Generates JSON schemas for the model fit data structures to ensure API consistency [llmfit-tui/Cargo.toml:28]() .

**Sources:** [llmfit-tui/Cargo.toml:43-47](), [Cargo.lock:127-140]()

## Transitive Dependency Graph

The `Cargo.lock` file ensures reproducible builds by locking the entire tree. Notable transitive dependencies include:
- **libc**: Low-level system bindings for Unix-like platforms [Cargo.lock:42-48]().
- **windows-sys**: Bindings for Windows API calls used by `sysinfo` and `arboard` [Cargo.lock:86-87, 122]().
- **ring** & **rustls**: Cryptographic and TLS support for `async-nats` and `ureq` [Cargo.lock:157-160]().

**Sources:** [Cargo.lock:1-271]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API.md](API.md)
- [llmfit-core/src/analysis.rs](llmfit-core/src/analysis.rs)
- [llmfit-core/src/fit.rs](llmfit-core/src/fit.rs)
- [llmfit-core/src/hardware.rs](llmfit-core/src/hardware.rs)
- [llmfit-core/src/plan.rs](llmfit-core/src/plan.rs)
- [llmfit-core/src/providers.rs](llmfit-core/src/providers.rs)
- [llmfit-tui/src/events.rs](llmfit-tui/src/events.rs)
- [llmfit-tui/src/main.rs](llmfit-tui/src/main.rs)
- [llmfit-tui/src/mcp_server.rs](llmfit-tui/src/mcp_server.rs)
- [llmfit-tui/src/serve_shared.rs](llmfit-tui/src/serve_shared.rs)

</details>





This glossary defines the technical terms, jargon, and domain concepts used throughout the `llmfit` codebase.

## Hardware Terms

### VRAM (Video RAM)
The dedicated memory on a GPU used to store model weights and the KV cache. `llmfit` detects VRAM using vendor-specific tools like `nvidia-smi` or `rocm-smi`.
*   **Code Pointers**: `GpuInfo` struct in [llmfit-core/src/hardware.rs:34-40](), `SystemSpecs` detection in [llmfit-core/src/hardware.rs:66-122]().

### Unified Memory
A memory architecture where the CPU and GPU share the same physical RAM pool. This is characteristic of Apple Silicon (M1/M2/M3) and some AMD APUs. In these systems, `llmfit` treats the total system RAM as potential VRAM.
*   **Code Pointers**: `unified_memory` boolean in [llmfit-core/src/hardware.rs:39](), detection logic for AMD APUs in [llmfit-core/src/hardware.rs:170-185]().

### ATS (Address Translation Services)
A hardware feature allowing GPUs to access system memory directly via the PCIe bus. In `llmfit`, this is often relevant to "CPU Offload" or "Marginal" fit levels where weights spill over from VRAM to RAM.
*   **Code Pointers**: Referenced in the context of `RunMode::CpuOffload` in [llmfit-core/src/fit.rs:183]().

### GpuBackend
An enumeration of the acceleration frameworks supported by the hardware.
*   **Variants**: `Cuda`, `Metal`, `Rocm`, `Vulkan`, `Sycl`, `CpuArm`, `CpuX86`, `Ascend`.
*   **Code Pointers**: `GpuBackend` enum in [llmfit-core/src/hardware.rs:5-15]().

---

## Model Terms

### Quantization
The process of reducing the precision of model weights (e.g., from 16-bit to 4-bit) to save memory. `llmfit` performs "dynamic quantization walk-down" to find the highest precision that fits in your hardware.
*   **Code Pointers**: `LlmModel` quantization field in [API.md:131](), `normalize_quant` in [llmfit-core/src/plan.rs:130-164]().

### BPP (Bits Per Parameter)
The average number of bits used to store one parameter after quantization. Used for calculating memory requirements: `Memory = Parameters * BPP / 8`.
*   **Code Pointers**: `quant_bytes_per_param` in [llmfit-core/src/plan.rs:198]().

### MoE (Mixture of Experts)
A model architecture where only a subset of parameters ("active experts") are used for each token. `llmfit` distinguishes between `total_params` and `active_params` to estimate memory savings when offloading inactive experts.
*   **Code Pointers**: `RunMode::MoeOffload` in [llmfit-core/src/fit.rs:182](), `is_moe` in [API.md:116]().

### KV Cache
Memory used to store the Key and Value vectors for previously processed tokens. It grows linearly with context length.
*   **Code Pointers**: `KvQuant` enum in [llmfit-core/src/plan.rs:31](), `kv_cache_gb` calculation in [llmfit-core/src/plan.rs:101]().

### GGUF
A binary format for LLM models optimized for fast loading and inference, primarily used by `llama.cpp`.
*   **Code Pointers**: `gguf_sources` in [API.md:136]().

### TPS (Tokens Per Second)
A measure of inference speed. `llmfit` estimates this based on hardware bandwidth and model size.
*   **Code Pointers**: `estimated_tps` in [llmfit-core/src/fit.rs:207](), bandwidth-aware estimation logic in [llmfit-core/src/plan.rs:186-219]().

### TTFT (Time To First Token)
The time taken for the model to generate its first output token. While not explicitly a field in `ModelFit`, it's a key metric in live benchmarking.
*   **Code Pointers**: `BenchRun` and `BenchResult` in `llmfit-core/src/bench.rs` (not provided in snippet, but implied by context).

### RTF (Real-Time Factor)
A measure of how much faster or slower inference is compared to real-time. For example, an RTF of 2.0 means inference is twice as fast as real-time. Not explicitly a field, but derivable from TPS and token count.

---

## Fit & Scoring Terms

### FitLevel
A classification of how well a model fits into the detected hardware memory.
*   **Perfect**: Recommended memory met on GPU.
*   **Good**: Fits with headroom (GPU tight, or CPU comfortable).
*   **Marginal**: Minimum memory met but tight.
*   **TooTight**: Does not fit in available memory.
*   **Code Pointers**: `FitLevel` enum in [llmfit-core/src/fit.rs:170-175](), `fit_level_code` in [llmfit-tui/src/serve_shared.rs:73-79]().

### RunMode
The execution strategy determined by memory availability.
*   **Gpu**: Fully loaded into VRAM -- fast.
*   **MoeOffload**: MoE: active experts in VRAM, inactive offloaded to RAM.
*   **CpuOffload**: Partial GPU offload, spills to system RAM -- mixed.
*   **CpuOnly**: Entirely in system RAM, no GPU -- slow.
*   **TensorParallel**: Distributed via NCCL across cluster nodes.
*   **Code Pointers**: `RunMode` enum in [llmfit-core/src/fit.rs:180-186](), `run_mode_code` in [llmfit-tui/src/serve_shared.rs:82-88]().

### ScoreComponents
The four dimensions used to calculate the final model score (0-100).
1.  **Quality**: Model family reputation + param count + quant penalty + task alignment.
2.  **Speed**: Estimated tokens/sec normalized to 0-100.
3.  **Fit**: Memory utilization efficiency (closer to filling without exceeding = higher).
4.  **Context**: Context window capability vs reasonable target.
*   **Code Pointers**: `ScoreComponents` struct in [llmfit-core/src/fit.rs:190-199](), `score_components` in [llmfit-tui/src/serve_shared.rs:50-55]().

---

## Provider Terms

### ModelProvider Trait
The interface that all runtime integrations (Ollama, MLX, etc.) must implement to allow `llmfit` to list and download models.
*   **Methods**: `name()`, `is_available()`, `installed_models()`, `start_pull()`.
*   **Code Pointers**: [llmfit-core/src/providers.rs:14-28]().

### PullHandle & PullEvent
Structures used for asynchronous model downloading. `PullHandle` contains a receiver for `PullEvent` updates (Progress, Done, Error).
*   **Code Pointers**: [llmfit-core/src/providers.rs:31-45]().

### Supported Providers
*   **Ollama**: Local API-based provider. `OllamaProvider` in [llmfit-core/src/providers.rs:50](). It handles `OLLAMA_HOST` environment variable and IPv4/IPv6 fallbacks [llmfit-core/src/providers.rs:103-137]().
*   **MLX**: Apple Silicon specific framework. `MlxProvider` in [llmfit-core/src/analysis.rs:6]().
*   **llama.cpp**: GGUF-based local runner. `LlamaCppProvider` in [llmfit-core/src/analysis.rs:6]().
*   **Docker Model Runner**: Containerized inference. `DockerModelRunnerProvider` in [llmfit-core/src/analysis.rs:6]().
*   **LM Studio**: Desktop application provider. `LmStudioProvider` in [llmfit-core/src/analysis.rs:6]().
*   **vLLM**: High-throughput inference engine. `VllmProvider` in [llmfit-core/src/analysis.rs:7]().

---

## Architecture Terms

### ModelProvider Trait
(See "Provider Terms" above for details).

### PullHandle
(See "Provider Terms" above for details).

### DashboardGuard
An RAII guard that manages the lifecycle of the web dashboard server. When it is dropped, the server shuts down. This is implicitly handled by the `axum` server setup in `llmfit-tui/src/serve_api.rs` which is not fully provided, but the concept is that the server runs as long as the guard is in scope.
*   **Code Pointers**: The `serve` command in [llmfit-tui/src/main.rs:290]() starts the server, and its lifecycle is managed by the `axum` framework.

### InstalledIndex
A struct that aggregates the sets of installed models from all supported inference providers. It's used to quickly check if a model is already available locally.
*   **Code Pointers**: `InstalledIndex` struct in [llmfit-core/src/analysis.rs:15-28](), `detect_all` method in [llmfit-core/src/analysis.rs:48-97]().

### hf_models.json
The embedded model database containing metadata for hundreds of models.
*   **Code Pointers**: The file itself is `data/hf_models.json`. Its content is loaded into `ModelDatabase` in `llmfit-core/src/models.rs` (not provided in snippet).

### include_str!
A Rust macro used to embed the `hf_models.json` file directly into the binary at compile time, ensuring the tool works offline.
*   **Concept**: This macro is typically used in `lib.rs` or `models.rs` to load static data. For example: `const MODEL_DATA: &str = include_str!("../data/hf_models.json");`.

### release-please
The automated release management tool used by the project to handle versioning and changelogs. It automates changelog generation, version bumping, and GitHub releases.
*   **Code Pointers**: Configuration files like `.release-please-manifest.json` and `.github/workflows/release-please.yml` (not provided in snippet).

---

## Protocol Terms

### MCP (Model Context Protocol)
A protocol used by `llmfit` to expose its capabilities to AI agents (like Claude or Cursor) over standard I/O. It allows agents to query system specs, recommend models, search, and plan hardware.
*   **Code Pointers**: `LlmfitMcpServer` struct in [llmfit-tui/src/mcp_server.rs:74](), `llmfit serve --mcp` command in [API.md:236]().

### NATS
A high-performance, open-source messaging system. `llmfit` can publish system and event data to a NATS server when built with the `nats` feature.
*   **Code Pointers**: `EventPublisher` struct in [llmfit-tui/src/events.rs:7](), `async_nats::Client` in [llmfit-tui/src/events.rs:23](), `llmfit serve --send-events` command (not provided in snippet, but implied by `events.rs`).

### EventPublisher
A struct responsible for connecting to a NATS server and publishing structured events, such as system specifications, to specific subjects.
*   **Code Pointers**: `EventPublisher` struct in [llmfit-tui/src/events.rs:7-10](), `publish_system` method in [llmfit-tui/src/events.rs:35-38]().

### rmcp
The Rust library used to implement the Model Context Protocol (MCP) server. It provides the framework for defining tools and handling agent requests.
*   **Code Pointers**: `rmcp::handler::server::router::tool::ToolRouter` in [llmfit-tui/src/mcp_server.rs:12](), `#[tool_handler]` and `#[tool_router]` macros in [llmfit-tui/src/mcp_server.rs:82-85]().

---

## Diagrams

### Natural Language to Code Entity Mapping: Hardware Detection

This diagram shows how physical hardware concepts are mapped to specific Rust structs and detection functions.

"Natural Language Concept" | "Code Entity (Rust)" | "File Path"
---|---|---
"Physical GPU" | `GpuInfo` | [llmfit-core/src/hardware.rs:34]()
"Total System Specs" | `SystemSpecs` | [llmfit-core/src/hardware.rs:43]()
"Hardware Backend" | `GpuBackend` | [llmfit-core/src/hardware.rs:5]()
"Detection Logic" | `SystemSpecs::detect()` | [llmfit-core/src/hardware.rs:67]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Physical GPU"]
        B["System RAM & CPU"]
        C["Compute API (CUDA/Metal)"]
    end

    subgraph "Code Entity Space"
        D["GpuInfo (struct)"]
        E["SystemSpecs (struct)"]
        F["GpuBackend (enum)"]
        G["SystemSpecs::detect() (fn)"]
        H["SystemSpecs::detect_all_gpus() (fn)"]
    end

    A -- "detected by" --> H
    H -- "populates" --> D
    B -- "measured by" --> G
    C -- "represented as" --> F
    D -- "contained in" --> E
    G -- "creates" --> E
```
**Sources**: [llmfit-core/src/hardware.rs:5-64](), [llmfit-core/src/hardware.rs:67](), [llmfit-core/src/hardware.rs:138]()

### Natural Language to Code Entity Mapping: Model Fitting

This diagram maps the user's goal of "finding a model that fits" to the internal scoring and analysis entities.

"Natural Language Concept" | "Code Entity (Rust)" | "File Path"
---|---|---
"Model Entry" | `LlmModel` | `llmfit-core/src/models.rs` (not provided)
"Fit Analysis" | `ModelFit` | [llmfit-core/src/fit.rs:202]()
"Scoring Weights" | `ScoringWeights` | [llmfit-core/src/fit.rs:70]()
"Upgrade Planning" | `PlanEstimate` | [llmfit-core/src/plan.rs:111]()

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'Will Llama-3 fit on my system?'"]
        UserHardware["'My 16GB Mac'"]
    end

    subgraph "Code Entity Space"
        LlmModel_struct["LlmModel (struct)"]
        SystemSpecs_struct["SystemSpecs (struct)"]
        ModelFit_struct["ModelFit (struct)"]
        ScoreComponents_struct["ScoreComponents (struct)"]
        ScoringWeights_struct["ScoringWeights (struct)"]
        PlanEstimate_struct["PlanEstimate (struct)"]
        ModelFit_analyze["ModelFit::analyze() (fn)"]
        estimate_model_plan_fn["estimate_model_plan() (fn)"]
    end

    UserQuery --> LlmModel_struct
    UserHardware --> SystemSpecs_struct

    LlmModel_struct & SystemSpecs_struct -- "input to" --> ModelFit_analyze
    ModelFit_analyze -- "produces" --> ModelFit_struct
    ModelFit_struct -- "contains" --> ScoreComponents_struct
    ScoreComponents_struct -- "calculated using" --> ScoringWeights_struct

    ModelFit_struct -- "can lead to" --> estimate_model_plan_fn
    estimate_model_plan_fn -- "produces" --> PlanEstimate_struct
```
**Sources**: [llmfit-core/src/fit.rs:202-210](), [llmfit-core/src/plan.rs:111-128](), [llmfit-core/src/fit.rs:70](), [llmfit-core/src/mcp_server.rs:7]()

### Model Provider Data Flow

The following diagram illustrates the relationship between the `ModelProvider` trait and its concrete implementations.

```mermaid
graph TD
    subgraph "Trait Definition"
        ModelProvider_trait["ModelProvider (trait)"]
    end

    subgraph "Implementations"
        OllamaProvider_impl["OllamaProvider"]
        MlxProvider_impl["MlxProvider"]
        LlamaCppProvider_impl["LlamaCppProvider"]
        DockerModelRunnerProvider_impl["DockerModelRunnerProvider"]
        LmStudioProvider_impl["LmStudioProvider"]
        VllmProvider_impl["VllmProvider"]
    end

    subgraph "Output Structures"
        PullHandle_struct["PullHandle"]
        PullEvent_enum["PullEvent"]
    end

    OllamaProvider_impl -- "implements" --> ModelProvider_trait
    MlxProvider_impl -- "implements" --> ModelProvider_trait
    LlamaCppProvider_impl -- "implements" --> ModelProvider_trait
    DockerModelRunnerProvider_impl -- "implements" --> ModelProvider_trait
    LmStudioProvider_impl -- "implements" --> ModelProvider_trait
    VllmProvider_impl -- "implements" --> ModelProvider_trait

    ModelProvider_trait -- "start_pull() returns" --> PullHandle_struct
    PullHandle_struct -- "receiver yields" --> PullEvent_enum
```
**Sources**: [llmfit-core/src/providers.rs:14-45](), [llmfit-core/src/analysis.rs:4-7]()

### MCP Server Interaction Flow

This diagram illustrates how an external AI agent interacts with `llmfit` running in MCP server mode.

```mermaid
graph TD
    Agent["AI Agent (e.g., Claude, Cursor)"]
    StdIO["Standard I/O (stdin/stdout)"]
    LlmfitMCP["llmfit serve --mcp"]
    LlmfitMcpServer_struct["LlmfitMcpServer (struct)"]
    ToolRouter_struct["ToolRouter (struct)"]

    subgraph "llmfit-core"
        SystemSpecs_struct["SystemSpecs"]
        ModelDatabase_struct["ModelDatabase"]
        ModelFit_struct["ModelFit"]
        PlanEstimate_struct["PlanEstimate"]
    end

    Agent -- "sends JSON-RPC request" --> StdIO
    StdIO -- "parsed by" --> LlmfitMCP
    LlmfitMCP -- "instantiates" --> LlmfitMcpServer_struct
    LlmfitMcpServer_struct -- "uses" --> ToolRouter_struct
    ToolRouter_struct -- "calls tool functions (e.g., recommend_models)" --> LlmfitMcpServer_struct

    LlmfitMcpServer_struct -- "queries" --> SystemSpecs_struct
    LlmfitMcpServer_struct -- "queries" --> ModelDatabase_struct
    LlmfitMcpServer_struct -- "generates" --> ModelFit_struct
    LlmfitMcpServer_struct -- "generates" --> PlanEstimate_struct

    ModelFit_struct & PlanEstimate_struct & SystemSpecs_struct -- "formatted as JSON" --> LlmfitMcpServer_struct
    LlmfitMcpServer_struct -- "sends JSON-RPC response" --> StdIO
    StdIO -- "received by" --> Agent
```
**Sources**: [llmfit-tui/src/mcp_server.rs:73-100](), [API.md:229-270]()