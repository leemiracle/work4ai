<!-- source: DeepWiki mcp.deepwiki.com · repo AlexsJones/llmfit · page 9 Development & Contributing · fetched 2026-11-19 -->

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

