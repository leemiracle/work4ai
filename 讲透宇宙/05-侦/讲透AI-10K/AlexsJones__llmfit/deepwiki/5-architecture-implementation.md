<!-- source: DeepWiki mcp.deepwiki.com · repo AlexsJones/llmfit · page 5 Architecture & Implementation · fetched 2026-11-19 -->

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

