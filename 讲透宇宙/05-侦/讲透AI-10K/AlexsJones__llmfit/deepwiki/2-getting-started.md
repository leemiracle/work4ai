<!-- source: DeepWiki mcp.deepwiki.com · repo AlexsJones/llmfit · page 2 Getting Started · fetched 2026-11-19 -->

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

