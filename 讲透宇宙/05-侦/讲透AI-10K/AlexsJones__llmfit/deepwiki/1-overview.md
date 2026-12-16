<!-- source: DeepWiki mcp.deepwiki.com · repo AlexsJones/llmfit · page 1 Overview · fetched 2026-11-19 -->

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

