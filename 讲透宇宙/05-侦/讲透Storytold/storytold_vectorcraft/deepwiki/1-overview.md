<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/vectorcraft · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [apps/vectorcraft/Cargo.toml](apps/vectorcraft/Cargo.toml)
- [apps/vectorcraft/src/main.rs](apps/vectorcraft/src/main.rs)
- [crates/engine/src/tooling.rs](crates/engine/src/tooling.rs)
- [crates/mcp/Cargo.toml](crates/mcp/Cargo.toml)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/i18n/zh-hant.tsv](crates/ui-egui/src/i18n/zh-hant.tsv)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/panels/properties.rs](crates/ui-egui/src/panels/properties.rs)
- [crates/ui-egui/src/panels/transform.rs](crates/ui-egui/src/panels/transform.rs)
- [docs/development.md](docs/development.md)
- [docs/releasing.md](docs/releasing.md)
- [xtask/src/brands.rs](xtask/src/brands.rs)
- [xtask/src/layers.rs](xtask/src/layers.rs)

</details>



## Purpose and Scope

VectorCraft is a clean-room, open-source, pure-Rust vector illustration application designed to match and exceed the Adobe Illustrator workflow [README.md:1-20](). It supports native execution on macOS, Windows, Linux, and FreeBSD, as well as browser-based execution via WebAssembly [README.md:15-25](). It features an extensible command engine, multithreaded rendering via `vello_cpu`, comprehensive file import/export capabilities, an egui-based user interface, and first-class automation controls via a JSON control channel and Model Context Protocol (MCP) server [README.md:1-40]().

This page serves as the parent overview of the VectorCraft codebase architecture, directory layouts, and workspace organization. For deep technical details, refer to the child pages linked below.

Sources: [README.md:1-20](), [Cargo.toml:1-5]()

---

## Repository Layout and Workspace Structure

The VectorCraft repository is organized as a Cargo workspace containing a set of decoupled core crates, user-facing applications, task automation utilities, and supplementary assets [Cargo.toml:1-35](). 

### Workspace Directory Map

```mermaid
graph TD
    Root["Workspace root (Cargo.toml)"] --> Apps["apps/"]
    Root --> Crates["crates/"]
    Root --> Xtask["xtask/"]
    Root --> Docs["docs/"]
    Root --> Assets["assets/"]
    Root --> Packaging["packaging/"]
    
    Apps --> VectorcraftApp["vectorcraft (Desktop Host)"]
    Apps --> VectorcraftCli["vectorcraft-cli (CLI, MCP, Perf)"]
    Apps --> VectorcraftWeb["vectorcraft-web (WASM Target)"]
    
    Crates --> Engine["vectorcraft-engine (Session & Command Registry)"]
    Crates --> Tools["vectorcraft-tools (Interactive Tool State Machines)"]
    Crates --> UiEgui["vectorcraft-ui-egui (Frontend App & Panels)"]
    Crates --> Doc["vectorcraft-doc (CoW Document Tree)"]
    Crates --> Render["vectorcraft-render (Rasterization & Caching)"]
    
    Xtask --> XtaskMain["xtask (Automation & Linting Tasks)"]
```
Sources: [Cargo.toml:1-35](), [apps/vectorcraft/src/main.rs:1-15]()

* `apps/`: Houses entry points for deployable targets (`vectorcraft` desktop host, `vectorcraft-cli`, and `vectorcraft-web`) [Cargo.toml:3]().
* `crates/`: Contains library crates encapsulating distinct domains such as document representation (`vectorcraft-doc`), geometry (`vectorcraft-geom`), path operations (`vectorcraft-pathops`), styling and color (`vectorcraft-color`), text shaping (`vectorcraft-text`), effects (`vectorcraft-effects`), rendering (`vectorcraft-render`), parsing/file-io (`vectorcraft-svg`, `vectorcraft-pdf`, `vectorcraft-format`), tool implementations (`vectorcraft-tools`), the execution engine (`vectorcraft-engine`), UI frontend (`vectorcraft-ui-egui`), and automation (`vectorcraft-mcp`) [Cargo.toml:13-36]().
* `xtask/`: Automation utility crate implementing local building, linting, layering enforcement, and CI validation tasks [xtask/src/layers.rs]().
* `docs/`: User and developer documentation pages.
* `assets/`: Uncompiled application assets, icons, and fonts (with strict provenance requirements tracked in `ASSETS.md`) [AGENTS.md:16-27]().
* `packaging/`: Platform-specific packaging configurations (macOS app bundles, Windows MSI, Linux `.deb`/Flatpak, FreeBSD) [ROADMAP.md:40-45]().

Sources: [Cargo.toml:1-35](), [AGENTS.md:16-27]()

---

## System Architecture and Execution Flow

The architecture decouples pure data manipulation and command execution from frontend rendering and tool interactions. User interactions and automated MCP commands are routed through a centralized command execution layer hosted by `vectorcraft-engine::Session`.

### Core Data and Command Routing

```mermaid
graph LR
    InputSource["User Input / MCP / CLI"] --> AppRun["vectorcraft_ui_egui::VectorcraftApp::run"]
    AppRun --> SessionExecute["vectorcraft_engine::Session::execute"]
    SessionExecute --> CmdModule["vectorcraft_engine::cmd::*"]
    CmdModule --> MutateDoc["vectorcraft_doc::Document"]
    
    ToolInput["Canvas Pointer Event"] --> SessionTool["vectorcraft_engine::tooling::Session::pointer"]
    SessionTool --> ToolTrait["vectorcraft_tools::Tool::pointer"]
    ToolTrait --> ActionModel["vectorcraft_tools::Action"]
    ActionModel --> SessionExecute
```
Sources: [crates/ui-egui/src/lib.rs:1-15](), [crates/engine/src/tooling.rs:164-178](), [crates/tools/src/lib.rs:130-148]()

Sources: [crates/ui-egui/src/lib.rs:1-15](), [crates/engine/src/tooling.rs:164-178](), [crates/tools/src/lib.rs:130-148]()

---

## Child Pages

The architecture and subsystems of VectorCraft are detailed across the following child pages:

- **1.1 Getting Started & Development Workflow** — Covers building and running the desktop, CLI, and web applications, executing `cargo xtask` commands, enforcing strict coding rules (such as no panics or unwrap usage in production code), handling `CRAFT_FONTS_DIR`, and running quality gates. For details, see [Getting Started & Development Workflow](#1.1).
- **1.2 Crate Layering Architecture** — Details the 7-layer workspace layering model, `INTRA_LAYER_ORDER` constraints, `UI_CRATES` isolation restrictions, and how dependency enforcement is handled by `xtask/src/layers.rs`. For details, see [Crate Layering Architecture](#1.2).
- **1.3 Applications (desktop, CLI, web)** — Explores the primary application wrappers, including the `apps/vectorcraft` desktop host (`eframe`, platform `Services`, preferences, native menu integration), `vectorcraft-cli` (run, MCP, performance test harnesses), and the WebAssembly build target (`vectorcraft-web`). For details, see [Applications (desktop, CLI, web)](#1.3).

Sources: [Cargo.toml:1-5](), [xtask/src/layers.rs](), [apps/vectorcraft/src/main.rs:1-25]()

---

