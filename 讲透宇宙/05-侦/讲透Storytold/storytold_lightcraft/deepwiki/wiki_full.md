# Page: Overview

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
- [apps/lightcraft-cli/Cargo.toml](apps/lightcraft-cli/Cargo.toml)
- [apps/lightcraft/Cargo.toml](apps/lightcraft/Cargo.toml)
- [clippy.toml](clippy.toml)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/engine/examples/render_bench.rs](crates/engine/examples/render_bench.rs)
- [crates/engine/src/camera_preview.rs](crates/engine/src/camera_preview.rs)
- [crates/engine/src/cmd/color.rs](crates/engine/src/cmd/color.rs)
- [crates/engine/src/guard.rs](crates/engine/src/guard.rs)
- [crates/ui-egui/src/render.rs](crates/ui-egui/src/render.rs)
- [docs/camera-preview-colour.md](docs/camera-preview-colour.md)
- [docs/localization-ja.md](docs/localization-ja.md)

</details>



LightCraft is an open-source, clean-room reimplementation of Adobe Lightroom, built entirely in pure Rust [README.md:16](). It provides a non-destructive raw development pipeline [README.md:69-71] and a persistent photo library catalog, running natively on macOS, Windows, and Linux, in the browser via WebAssembly, and drivable end-to-end by AI agents over the Model Context Protocol (MCP) and JSON-lines control channel [README.md:17]().

This page serves as the parent overview for the LightCraft technical documentation wiki. For low-level execution details, refer to the child pages:
- **Getting Started & Build Workflow**: [Getting Started & Build Workflow](#1.1) (cargo profiles, `xtask` tasks, clippy rules, build workflows).
- **Project Conventions & Parity Tracking**: [Project Conventions & Parity Tracking](#1.2) (`AGENTS.md` rules, `docs/parity.md` ledger, layering enforcement).

---

## Crate Layering & Repository Architecture

The LightCraft codebase is organized as a Cargo workspace (`Cargo.toml`) containing modular libraries under `crates/`, frontend applications under `apps/`, and build/test automation tasks in `xtask` [Cargo.toml:1-3](). 

Strict layering rules are enforced by `cargo xtask layers` (documented in `plan/architecture.md`) [AGENTS.md:56]() to ensure that foundational image math, colour science, and decoding libraries remain independent of user interface frameworks like `egui` [Cargo.toml:69-71]() or window handles like `winit` [Cargo.toml:131]().

```mermaid
graph TD
    sub"Apps"
    Desktop["lightcraft (apps/lightcraft)"]
    Web["lightcraft-web (apps/lightcraft-web)"]
    CLI["lightcraft-cli (apps/lightcraft-cli)"]

    sub"UI & Engine (L4-L5)"
    UI["lightcraft-ui-egui (crates/ui-egui)"]
    Engine["lightcraft-engine (crates/engine)"]
    MCP["lightcraft-mcp (crates/mcp)"]

    sub"Pipeline & Processing (L2-L3)"
    Pipeline["lightcraft-pipeline (crates/pipeline)"]
    Develop["lightcraft-develop (crates/develop)"]
    Raw["lightcraft-raw (crates/raw)"]
    Catalog["lightcraft-catalog (crates/catalog)"]
    Preview["lightcraft-preview (crates/preview)"]

    sub"Foundational Math & Raster (L0-L1)"
    Raster["lightcraft-raster (crates/raster)"]
    Color["lightcraft-color (crates/color)"]
    Geom["lightcraft-geom (crates/geom)"]
    Sysmem["lightcraft-sysmem (crates/sysmem)"]

    Desktop --> UI
    Web --> UI
    CLI --> Engine
    UI --> Engine
    MCP --> Engine
    Engine --> Pipeline
    Engine --> Catalog
    Engine --> Preview
    Pipeline --> Develop
    Pipeline --> Raw
    Pipeline --> Raster
    Raw --> Raster
    Raster --> Color
    Raster --> Geom
    Sysmem --> Desktop
```

Sources: `Cargo.toml:1-32`, `AGENTS.md:56`

---

## Frontends & Platform Hosts

LightCraft supports multiple frontends and host environments, all driven by the core `lightcraft-engine` session state and command dispatcher:

| Frontend / Host | Crate / App Path | Target Environment | Primary Technologies |
| :--- | :--- | :--- | :--- |
| **Desktop App** | `apps/lightcraft` [Cargo.toml:2]() | macOS, Windows, Linux | `eframe`, `egui`, `wgpu`, `muda` (native menus) [Cargo.toml:18,31]() |
| **Web App** | `apps/lightcraft-web` | Browser (WASM) | `wasm-bindgen`, OPFS/IndexedDB, Web Workers [Cargo.toml:78-81]() |
| **CLI & Harness** | `apps/lightcraft-cli` | Headless batch / automation | `lightcraft-engine`, JSON-lines control stream |
| **MCP Server** | `crates/mcp` [Cargo.toml:31]() | AI Agent integration | JSON-RPC over stdio / network |

Sources: `README.md:17`, `Cargo.toml:1-82`, `apps/lightcraft/Cargo.toml:1-22`

---

## Core Architectural Principles

LightCraft adheres to strict engineering invariants to ensure reliability and photo integrity:

1. **Never Crash:** Non-test code must never panic (`unwrap`, `expect`, `panic`, `unreachable`, `todo`, `unimplemented`, or `unsafe` are forbidden outside isolated crates like `lightcraft-sysmem`) [AGENTS.md:25-39](). All error conditions flow through `Result` and `?` [AGENTS.md:32]().
2. **Everything is a Command:** All state changes in `crates/engine` are mediated through command specifications (`CommandSpec`) supporting programmatic execution, UI bindings, keyboard shortcuts, and control channel dispatch [AGENTS.md:57]().
3. **Clean-Room Pure Rust:** No C/C++ dependencies are permitted in the product binaries [AGENTS.md:54-55](). All decoders, parsers, and codecs are written entirely in Rust.

Sources: `AGENTS.md:25-57`, `Cargo.toml:83-85`

---

## Sub-Topics & Child Pages

For detailed instructions and tracking ledgers, consult the child pages:
- **[Getting Started & Build Workflow](#1.1)**: Workspace cargo profiles, `xtask` CI/layer checks, and environment setup.
- **[Project Conventions & Parity Tracking](#1.2)**: Feature parity ledgers (`docs/parity.md`), tier definitions, and adherence to `AGENTS.md` guidelines.

Sources: `AGENTS.md:1-13`, `Cargo.toml:1-138`

---

# Page: Getting Started & Build Workflow

# Getting Started & Build Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [apps/lightcraft-cli/Cargo.toml](apps/lightcraft-cli/Cargo.toml)
- [clippy.toml](clippy.toml)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/engine/examples/render_bench.rs](crates/engine/examples/render_bench.rs)
- [crates/engine/src/guard.rs](crates/engine/src/guard.rs)
- [crates/raw/Cargo.toml](crates/raw/Cargo.toml)
- [crates/raw/src/color.rs](crates/raw/src/color.rs)
- [crates/raw/src/tiffraw.rs](crates/raw/src/tiffraw.rs)
- [crates/ui-egui/src/render.rs](crates/ui-egui/src/render.rs)
- [xtask/src/bench.rs](xtask/src/bench.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/parity.rs](xtask/src/parity.rs)

</details>



## Purpose and Scope

This document specifies the build environment, workspace configuration, compilation profiles, automation tasks, and rigorous safety guarantees for LightCraft. LightCraft is a clean-room, pure-Rust photo library and non-destructive raw development engine targeting Adobe Lightroom feature parity, native across macOS, Windows, and Linux, and running in browsers via WebAssembly.

---

## Workspace Layout & Cargo Profiles

The LightCraft workspace is defined in the root `Cargo.toml`, managing multiple core library crates under `crates/`, frontend applications under `apps/`, and an automation utility in `xtask/` [Cargo.toml:1-3]().

The workspace uses Cargo resolver version 3 and enforces strict edition standards (`edition = "2024"`) [Cargo.toml:2-7](). Custom build profiles are defined to optimize for binary size and performance in web deployments versus debugging speed on native targets [Cargo.toml:97-137]().

```toml
[profile.web]
inherits = "release"
debug = false
lto = "fat"
codegen-units = 1
strip = true
panic = "abort"
opt-level = "s"
```

To prevent WebAssembly performance degradation in pixel-heavy computations, performance-critical crates (`lightcraft-pipeline`, `lightcraft-raster`, `lightcraft-color`, `lightcraft-develop`, `lightcraft-geom`, `lightcraft-raw`, `lightcraft-codecs`, `lightcraft-scenes`, `lightcraft-preview`) are explicitly pinned to `opt-level = 3` inside the web profile [Cargo.toml:122-137]().

```mermaid
graph TD
    Root["Root Cargo.toml"] --> Workspace["Workspace Members"]
    Workspace --> Crates["crates/* (Engine, Pipeline, Raw, GPU)"]
    Workspace --> Apps["apps/* (lightcraft, lightcraft-cli, lightcraft-web)"]
    Workspace --> Xtask["xtask (Automation Runner)"]
    
    Crates --> ProfileDev["[profile.dev] opt-level = 1"]
    Crates --> ProfileRelease["[profile.release] lto / strip"]
    Crates --> ProfileWeb["[profile.web] opt-level = \"s\" with opt-level = 3 overrides"]

    subsch [Code Entity Space]
    Xtask --> MainX["xtask/src/main.rs"]
    Crates --> EngineModule["crates/engine"]
    Apps --> WebApp["apps/lightcraft-web"]
    end
```

**Sources:** `Cargo.toml:1-138()`, `xtask/src/main.rs:1-70()`

---

## Building and Running Frontends

LightCraft includes multiple application entry points located in `apps/`:
1. **Desktop Host (`apps/lightcraft`)**: The native egui/eframe desktop application with hardware-accelerated wgpu rendering (Metal, Vulkan, DX12).
2. **Command Line Interface & MCP Server (`apps/lightcraft-cli`)**: Headless batch rendering, catalog snapshots, command listing, and Model Context Protocol (MCP) server integration [apps/lightcraft-cli/Cargo.toml:7]().
3. **Web Frontend (`apps/lightcraft-web`)**: Browser target leveraging WebAssembly, OPFS/IndexedDB persistent stores, and Web Workers for asynchronous render offloading.

Build and run workflows are invoked through standard Cargo commands:
* Run desktop app: `cargo run -p lightcraft`
* Run CLI batch processing: `cargo run --release -p lightcraft-cli -- help`
* Build WASM target: `cargo xtask web`

```mermaid
graph TD
    User["Developer / Agent"] --> Cargo["cargo run / xtask"]
    Cargo --> Desktop["apps/lightcraft (Desktop wgpu/eframe)"]
    Cargo --> CLI["apps/lightcraft-cli (Headless / MCP)"]
    Cargo --> Web["apps/lightcraft-web (WASM + Workers)"]
    
    Desktop --> Engine["crates/engine (Session & CommandSpec)"]
    CLI --> Engine
    Web --> Engine

    subsch [Code Entity Space]
    Desktop --> AppMain["apps/lightcraft/src/main.rs"]
    CLI --> CliMain["apps/lightcraft-cli/src/main.rs"]
    Web --> WebMain["apps/lightcraft-web/src/lib.rs"]
    end
```

**Sources:** `apps/lightcraft-cli/Cargo.toml:1-32()`, `xtask/src/main.rs:18-40()`

---

## The `xtask` Automation Engine

All workspace operations, compliance checks, and integration tests are driven by the pure-Rust `xtask` binary located in `xtask/` and invoked via `cargo xtask <command>` [xtask/src/main.rs:1-16]().

The dispatcher routes subcommands to dedicated modules inside `xtask/src/`:
* `cargo xtask layers`: Enforces crate dependency layering rules (`plan/architecture.md §3`) [xtask/src/main.rs:28,101-133]().
* `cargo xtask parity [--write]`: Validates all command identifiers and file paths referenced in `docs/parity.md` [xtask/src/main.rs:29-31]().
* `cargo xtask assets`: Verifies that every image, font, and asset is documented in `assets/ATTRIBUTION.md` without using Adobe assets [xtask/src/main.rs:22,49]().
* `cargo xtask wasm`: Runs `cargo check --target wasm32-unknown-unknown` across all L0–L5 crates and the web application [xtask/src/main.rs:32,135-166]().
* `cargo xtask ci`: Executes the complete quality gate sequence (`fmt --check`, `clippy -D warnings`, `test`, `parity`, `layers`, `assets`, `wasm`) [xtask/src/main.rs:36]().

```mermaid
graph TD
    Invoke["cargo xtask ci"] --> Main["xtask/src/main.rs:main()"]
    Main --> Layers["xtask::cmd_layers() -> layers.rs"]
    Main --> Parity["xtask::parity::run() -> parity.rs"]
    Main --> Assets["xtask::assets::run() -> assets.rs"]
    Main --> Wasm["xtask::cmd_wasm() -> wasm_set()"]
    
    Layers --> Meta["xtask::metadata()"]
    Wasm --> Check["cargo check --target wasm32-unknown-unknown"]

    subsch [Code Entity Space]
    Main --> MainRs["xtask/src/main.rs"]
    Layers --> LayersRs["xtask/src/layers.rs"]
    Parity --> ParityRs["xtask/src/parity.rs"]
    Assets --> AssetsRs["xtask/src/assets.rs"]
    end
```

**Sources:** `xtask/src/main.rs:1-168()`

---

## Clippy and "Never-Crash" Safety Rules

LightCraft enforces a strict **"Never Crash"** standard. Because users and autonomous agents entrust the application with precious photo libraries and non-destructive edit histories, data corruption or panic paths are strictly forbidden [AGENTS.md:25-30]().

### Lint and Safety Policies
* **Non-test code never panics**: The use of `.unwrap()`, `.expect()`, `panic!()`, `unreachable!()`, `todo!()`, and `unimplemented!()` is strictly denied in production code via crate-level attributes and `clippy.toml` [AGENTS.md:31-35](), [clippy.toml:1-4]().
* **Unsafe Code Isolation**: Unsafe operations are entirely banned (`#![forbid(unsafe_code)]`) across all production crates, with a single documented exception inside `crates/sysmem` for allocator pressure relief FFI calls (`malloc_zone_pressure_relief`) [AGENTS.md:36-39]().
* **Hostile Input Handling**: Offsets derived from files, user actions, or agents must use safe retrieval methods (`get()` instead of direct indexing `[i]`), checked/saturating arithmetic, and strict boundary validations [AGENTS.md:40-42]().
* **Guard Isolation**: A last-resort panic hook paired with `catch_unwind` wraps command execution to translate escaped panics into user-visible error dialogs rather than terminating the runtime [AGENTS.md:45-46]().

**Sources:** `AGENTS.md:25-52()`, `clippy.toml:1-5()`

---

# Page: Project Conventions & Parity Tracking

# Project Conventions & Parity Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [apps/lightcraft-cli/Cargo.toml](apps/lightcraft-cli/Cargo.toml)
- [apps/lightcraft/Cargo.toml](apps/lightcraft/Cargo.toml)
- [clippy.toml](clippy.toml)
- [crates/engine/src/camera_preview.rs](crates/engine/src/camera_preview.rs)
- [crates/engine/src/cmd/color.rs](crates/engine/src/cmd/color.rs)
- [crates/engine/src/guard.rs](crates/engine/src/guard.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [docs/camera-preview-colour.md](docs/camera-preview-colour.md)
- [docs/localization-ja.md](docs/localization-ja.md)
- [docs/parity.md](docs/parity.md)

</details>



## Purpose and Scope
This page details the governance, architectural conventions, and tracking systems enforced across the LightCraft codebase. It covers the operational rules for human contributors and autonomous agents (`AGENTS.md` / `CLAUDE.md`), the feature parity accounting ledger (`docs/parity.md`), project roadmap alignment (`ROADMAP.md`), and workspace-wide crate layering enforcement (`cargo xtask layers`). 

Sources: `AGENTS.md:1-15` [AGENTS.md:1-15](), `docs/parity.md:1-18` [docs/parity.md:1-18](), `ROADMAP.md:1-12` [ROADMAP.md:1-12]()

---

## 1. Contributor & Agent Operational Rules (`AGENTS.md` / `CLAUDE.md`)

All development activities—whether executed by humans or autonomous agents—must adhere to strict operational constraints outlined in the workspace root configuration files. 

### Session Initialization Protocol
1. Read `plan/STATUS.md` to identify the current milestone, active tasks, and blockers [AGENTS.md:5-6]().
2. Read the designated task in `plan/execution-plan.md` §3, the architectural specs in `plan/architecture.md`, and local crate documentation [AGENTS.md:7]().
3. Review `ROADMAP.md` (*Where we stand* and *Where we're going*) to calibrate feature expectations against reality [AGENTS.md:8-12]().
4. Select open work items from `docs/parity.md` (*Top gaps*) [AGENTS.md:13]().

### The "Never Crash" Standard
LightCraft handles user photo libraries and non-destructive edit stacks; panics or unhandled errors are critical data-integrity failures. 
* **Non-test code never panics**: Production code forbids `unwrap()`, `expect()`, `panic!()`, `unreachable!()`, `todo!()`, `unimplemented!()`, and `unsafe` [AGENTS.md:31-35](). 
* **Clippy enforcement**: Every production crate root (`lib.rs`, binary `main.rs`) explicitly denies panic-inducing constructs via lint attributes [AGENTS.md:48-51](). Test code exceptions are configured via `clippy.toml` [clippy.toml:1-4]().
* **Unsafe isolation**: `unsafe` is strictly confined to `crates/sysmem` (specifically for macOS memory allocator pressure relief FFI calls) [AGENTS.md:36-39]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent/Contributor Brief"] --> B["Identify Feature Gap"]
    end
    subgraph "Code Entity Space"
        B --> C["crates/engine CommandSpec"]
        C --> D["cargo xtask ci"]
        D --> E["clippy lints deny(unwrap_used)"]
    end
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Governance pipeline bridging agent instructions to strict code lints and xtask verification.*

Sources: `AGENTS.md:1-66` [AGENTS.md:1-66](), `clippy.toml:1-5` [clippy.toml:1-4]()

---

## 2. Parity Tracking Ledger (`docs/parity.md`)

LightCraft tracks feature parity against Adobe Lightroom using a living ledger located at `docs/parity.md` [docs/parity.md:1-5](). 

### Ledger Anatomy & Identifiers
* **IDs**: Stable identifiers link rows to reference lists in `plan/lightroom/`: `LR-…` (feature catalog), `MENU-…` (menu items), `KEY-…` / `KEYC-…` (shortcuts), and `LRC-…` (Classic extras) [docs/parity.md:6-8]().
* **Tiers**: Categorized into **P0** (core), **P1** (important parity), **P2** (later/AI/niche), and **OOS** (out of scope) [docs/parity.md:9]().
* **Status**: Tracked via symbols: `✅` (done), `🟡` (partial), `⬜` (missing), and `🚫` (out of scope) [docs/parity.md:10-11]().
* **Evidence Strings**: Every implemented feature must point to verification anchors, such as engine command specs (`cmd:<id>`) or UI develop control specs (`ctl:<id>`) [docs/parity.md:12-13]().

### Automated Validation
The build system validates parity ledger consistency via an xtask command, which is integrated into the continuous integration gate [docs/parity.md:16-17]().

```bash
cargo xtask parity
cargo xtask parity --write
```

```mermaid
graph TD
    subgraph "Natural Language Space"
        LP["docs/parity.md Ledger"] --> ID["Evidence Strings cmd:id & ctl:id"]
    end
    subgraph "Code Entity Space"
        ID --> XT["cargo xtask parity"]
        XT --> ENG["crates/engine::command_specs()"]
        XT --> UI["crates/ui-egui::UI_COMMANDS"]
    end

    style LP fill:none,stroke:#000,stroke-width:1px
    style ID fill:none,stroke:#000,stroke-width:1px
    style XT fill:none,stroke:#000,stroke-width:1px
    style ENG fill:none,stroke:#000,stroke-width:1px
    style UI fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Parity tracking validation linkage between ledger documentation and codebase command registries.*

Sources: `docs/parity.md:1-18` [docs/parity.md:1-18](), `crates/ui-egui/src/menus.rs:13-20` [crates/ui-egui/src/menus.rs:13-20]()

---

## 3. Roadmap and Strategic Assessment (`ROADMAP.md`)

The roadmap document outlines development milestones and provides an honest, dimensions-based assessment of user readiness [ROADMAP.md:1-34]().

### Evaluation Dimensions
* **Feature Checklist**: High completion rates on core workflows (import, library, edit sliders, masks, export) [ROADMAP.md:25]().
* **RAW Coverage**: Support for containers and formats (DNG, CR2, ARW, NEF, uncompressed RAF/ORF, PEF, alongside embedded preview fallbacks for CR3) [ROADMAP.md:26]().
* **Colour & Image Quality**: Scene-referred pipeline speed vs. measured camera calibration databases (e.g., Sony ARW starting look estimation via `crates/engine/src/camera_preview.rs`) [ROADMAP.md:27](), [crates/engine/src/camera_preview.rs:1-17]().
* **AI & Computational**: Segmentation and generative tools (subject/sky/background masks, denoise) [ROADMAP.md:28]().

Sources: `ROADMAP.md:1-43` [ROADMAP.md:1-43](), `crates/engine/src/camera_preview.rs:1-44` [crates/engine/src/camera_preview.rs:1-44]()

---

## 4. Crate Layering & Architecture Enforcement

LightCraft enforces strict dependency boundaries across crates in the workspace using architectural layers. Lower-level domain logic and engines must remain agnostic of upper-level UI frameworks (`egui`, `eframe`, `winit`).

| Layer | Component Focus | Allowed Dependencies |
| :--- | :--- | :--- |
| **L0** | Math, System Memory, Raster primitives | Core Rust standard library, allocation management (`crates/sysmem`) [AGENTS.md:36-39]() |
| **L1** | Codecs, Color spaces, Raw decoders | L0 crates |
| **L2** | Pipeline processing, Merge & Export | L0–L1 crates |
| **L3** | Engine, Persistence, Journal, Commands | L0–L2 crates |
| **L4** | UI Framework (`crates/ui-egui`) | L0–L3 crates |
| **L5** | Binaries (`apps/lightcraft`, `apps/lightcraft-cli`) | L0–L4 crates |

Layering violations are automatically flagged and blocked by the build harness command:
```bash
cargo xtask layers
```

Sources: `AGENTS.md:56` [AGENTS.md:56](), `apps/lightcraft/Cargo.toml:12-21` [apps/lightcraft/Cargo.toml:12-21]()

---

## 5. UI Commands & Mappings (`crates/ui-egui/src/menus.rs`)

User interaction routing relies on centralized declarations of UI-level commands (`UiCommand`), linking menu paths, keyboard shortcuts, and action IDs [crates/ui-egui/src/menus.rs:10-13]().

```rust
pub type UiCommand = (&'static str, &'static str, Option<&'static str>, &'static str);
```

As specified in `crates/ui-egui/src/menus.rs`, commands map unique identifiers like `"view.photoGrid"` or `"view.detail"` to labels, optional shortcuts (e.g., `Some("D")`), and menu hierarchies (`"View"`) [crates/ui-egui/src/menus.rs:16-23]().

Sources: `crates/ui-egui/src/menus.rs:1-25` [crates/ui-egui/src/menus.rs:1-25]()

---

# Page: Engine & Command Architecture

# Engine & Command Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/library.rs](crates/engine/src/cmd/library.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/library.rs](crates/engine/src/library.rs)
- [crates/engine/src/tests_import.rs](crates/engine/src/tests_import.rs)

</details>



The engine layer (`crates/engine`) acts as LightCraft's central coordination façade, managing core state, command dispatch, persistence, library queries, import workflows, and media rendering. Every user-visible action is modeled as a structured command with a stable identifier (e.g., `photo.rate`, `develop.set`, `album.create`, `mask.add`) and JSON parameters [crates/engine/src/lib.rs:1-10](). Frontends including the egui desktop application, CLI, control channel, and MCP server all route execution through `Session::execute` [crates/engine/src/lib.rs:1-10]().

```mermaid
graph TD
    UserAction["User Action / Frontend"] --> SessionExecute["Session::execute"]
    SessionExecute --> FindCmd["find_command()"]
    FindCmd --> SpecRegistry["CommandSpec Registry"]
    SpecRegistry --> RunFn["Command Run Function"]
    RunFn --> CatalogMut["Catalog Mutation (Op)"]
    CatalogMut --> JournalWrite["Journal Append & Fsync"]

    subschannel["Frontends"]
    subschannel -.-> egui["ui-egui"]
    subschannel -.-> cli["lightcraft-cli"]
    subschannel -.-> mcp["MCP Server"]
```
Sources: `crates/engine/src/lib.rs:1-10](), [crates/engine/src/cmd/mod.rs:32-150]()`

---

## 2.1. Session and CommandSpec Registry

The `Session` struct manages the active state, including the `Catalog`, current `LibrarySource`, active filters, sorting parameters, photo selection, clipboard buffers, undo/redo stacks, and media caches [crates/engine/src/lib.rs:105-166](). Commands are declared via `CommandSpec` definitions containing metadata, enablement predicates (`Enabled`), execution closures (`Run`), and journaling flags [crates/engine/src/cmd/mod.rs:32-53](). Panic isolation is enforced via guard facilities to ensure runtime stability during command evaluation.

For comprehensive details on execution flow, command parameter parsing, guard macros, and auto-sync behavior, see [Session and CommandSpec Registry](#2.1).

Sources: `crates/engine/src/lib.rs:105-166](), [crates/engine/src/cmd/mod.rs:32-80]()`

---

## 2.2. Catalog Model, Journal & Persistence

State changes within LightCraft are driven exclusively by pure operations (`Op`), ensuring that every mutation is journaled and fully undoable [crates/engine/src/lib.rs:7-10](). The `Library` struct coordinates persistence against storage backends via `Store` traits such as `FsStore` [crates/engine/src/library.rs:45-76](). Torn-append safety, background log compaction into snapshots, file locking, and crash resilience are handled natively [crates/engine/src/library.rs:1-23]().

```mermaid
graph TD
    LibraryStruct["Library"] --> FsStoreImpl["FsStore (Store)"]
    FsStoreImpl --> CatalogSnap["catalog.snap"]
    FsStoreImpl --> CatalogLog["catalog.log"]
    FsStoreImpl --> MetadataFiles["presets.json / view.json / prefs.json"]
    LibraryStruct --> LibraryLock["LibraryLock (Concurrency Control)"]
    LibraryStruct --> ThumbsDir["thumbs/ Disk Cache"]
    LibraryStruct --> OriginalsDir["Originals/ Storage"]
```
Sources: `crates/engine/src/library.rs:1-88](), [crates/engine/src/lib.rs:140-155]()`

For full details on transactional catalogs, journaling policies, compaction mechanics, and smart catalog rules, see [Catalog Model, Journal & Persistence](#2.2).

Sources: `crates/engine/src/library.rs:1-125]()`

---

## 2.3. Library Query, Filtering & Views

The engine provides robust querying through `LibrarySource`, filtering via `FilterChip` arrangements, and sorting via `Sort` keys [crates/engine/src/lib.rs:41-45](). The `Catalog::query` interface processes search tokens, smart albums, and quick collection memberships while caching visible photo sets (`visible`) across frames [crates/engine/src/lib.rs:115-120]().

For detailed coverage of library views, multi-criterion filtering, search grammars, and visibility caching, see [Library Query, Filtering & Views](#2.3).

Sources: `crates/engine/src/lib.rs:41-46,105-122]()`

---

## 2.4. Import, Rename & File Management

File ingestion is managed by `library.import` requests supporting `Add`, `Copy`, and `Move` modes [crates/engine/src/cmd/library.rs:24-83](). The ingestion subsystem performs content-based and path-based duplicate detection, batch renames using `MoveFs`, sidecar metadata interop, and missing file tracking [crates/engine/src/tests_import.rs:1-58]().

For deep dives into import option resolution, folder templates, duplicate mitigation, and sidecar management, see [Import, Rename & File Management](#2.4).

Sources: `crates/engine/src/cmd/library.rs:24-83](), [crates/engine/src/tests_import.rs:1-96]()`

---

## 2.5. Media Cache & Render Jobs

The engine coordinates asynchronous image decoding and rendering via `MediaCache`, utilizing `SourceLevel` and `SourceRef` abstractions [crates/engine/src/lib.rs:145](). `RenderJob` and `QuickJob` instances are designed to be `Send`, allowing worker threads to handle heavy decoding and develop pipelines off the primary UI thread [crates/engine/src/lib.rs:7-10]().

For specifics on memory budgeting, disk preview caches, and `FileLoader` probing behavior, see [Media Cache & Render Jobs](#2.5).

Sources: `crates/engine/src/lib.rs:38-46,145()`

---

# Page: Session and CommandSpec Registry

# Session and CommandSpec Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [apps/lightcraft-cli/Cargo.toml](apps/lightcraft-cli/Cargo.toml)
- [clippy.toml](clippy.toml)
- [crates/engine/src/cmd/library.rs](crates/engine/src/cmd/library.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/guard.rs](crates/engine/src/guard.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/library.rs](crates/engine/src/library.rs)
- [crates/engine/src/tests_import.rs](crates/engine/src/tests_import.rs)

</details>



This page documents the core engine architecture of LightCraft, focusing on [`Session`](../../crates/engine/src/lib.rs#()) state management, the declarative [`CommandSpec`](../../crates/engine/src/cmd/mod.rs#()) registry, command execution flow via [`Session::execute`](../../crates/engine/src/lib.rs#()), enablement validation, last-resort panic isolation through [`guard::catch`](../../crates/engine/src/guard.rs#()), and auto-sync interaction flows.

---

## 1. The `Session` Engine Core & State

The [`Session`](../../crates/engine/src/lib.rs#()) struct serves as the primary engine state container and execution environment. Every user-visible action, CLI invocation, web frontend request, or MCP tool call operates on or through a [`Session`](../../crates/engine/src/lib.rs#()).

Key components managed within [`Session`](../../crates/engine/src/lib.rs#()) include:
- **Catalog and View State**: The underlying [`Catalog`](../../crates/engine/src/lib.rs#()), active [`LibrarySource`](../../crates/engine/src/lib.rs#()), [`Filter`](../../crates/engine/src/lib.rs#()), [`Sort`](../../crates/engine/src/lib.rs#()), and [`Selection`](../../crates/engine/src/lib.rs#()).
- **Cached Visible Lists**: Arc-wrapped photo ID slices (`visible`) keyed by revision and query string to support efficient multi-frame UI rendering without rebuilding queries [../../crates/engine/src/lib.rs:115-117]().
- **Undo/Redo Stacks**: Vectors of [`UndoEntry`](../../crates/engine/src/lib.rs#()) storing inverse operations (`Op`) and folder move configurations [../../crates/engine/src/lib.rs:71-79, 123-124]().
- **Interaction Management**: Tracking active slider drags or brush strokes via [`Interaction`](../../crates/engine/src/lib.rs#()) for batched undo history entry [../../crates/engine/src/lib.rs:94-100, 125]().
- **Auto Sync**: When `auto_sync` is enabled, adjustments made to the active photo are automatically propagated to other selected photos [../../crates/engine/src/lib.rs:106-108]().

```rust
pub struct Session {
    pub auto_sync: bool,
    pub catalog: Catalog,
    pub source: LibrarySource,
    pub filter: Filter,
    pub sort: Sort,
    pub selection: Selection,
    visible: Arc<[PhotoId]>,
    pub undo: Vec<UndoEntry>,
    pub redo: Vec<UndoEntry>,
    pub interaction: Option<Interaction>,
    pub clipboard: Option<Value>,
    pub journal: Vec<(String, Value)>,
    pub media: media::MediaCache,
    pub library: Option<library::Library>,
    // ...
}
```

Sources: [`crates/engine/src/lib.rs:38-166]()

---

## 2. Command Registry and `CommandSpec`

LightCraft implements an "Everything is a Command" architecture. Every action has a stable string identifier (e.g., `photo.rate`, `develop.set`, `album.create`) mapped to a [`CommandSpec`](../../crates/engine/src/cmd/mod.rs#()).

### Command Definition Schema
A [`CommandSpec`](../../crates/engine/src/cmd/mod.rs#()) defines metadata, menu placement, keyboard shortcuts, parameter documentation, enablement rules, and execution closures:

```rust
pub struct CommandSpec {
    pub id: &'static str,
    pub label: &'static str,
    pub menu: &'static [&'static str],
    pub shortcut: Option<&'static str>,
    pub params: &'static str,
    pub enabled: Enabled,
    pub run: Run,
    pub journal: bool,
}
```

Commands are declared across various submodules in `crates/engine/src/cmd/` and aggregated dynamically via [`command_specs`](../../crates/engine/src/cmd/mod.rs#()) using a thread-safe `OnceLock` registry [../../crates/engine/src/cmd/mod.rs:114-145]().

### Diagram: Command Execution and Dispatch Flow
The following diagram maps natural language concepts to concrete code entities involved during a command execution request.

```mermaid
graph TD
    UI["UI/CLI/MCP Request"] -->|Session::execute| FindCmd["find_command(id)"]
    FindCmd -->|CommandSpec found| CheckEn["(spec.enabled)(s)"]
    CheckEn -->|Ok(())| Guard["guard::catch(spec.id, ...)" ]
    Guard -->|Execution success| Run["(spec.run)(s, &params)"]
    Run -->|Op applied & journaled| Return["Result<Value>"]
    
    subgraph "Code Space"
        FindCmd
        CheckEn
        Guard
        Run
    end
```
Sources: [`crates/engine/src/cmd/mod.rs:37-53, 114-149]()`, [`crates/engine/src/guard.rs:21-27]()

---

## 3. Enablement Predicates and UI Integration

Commands define enablement predicates (`Enabled`) that determine whether they can be executed under the current session state. Common predicates include:

| Predicate | Implementation Behavior | Cited File |
| :--- | :--- | :--- |
| `always` | Always returns `Ok(())` | [`crates/engine/src/cmd/mod.rs:84-86]() |
| `has_active` | Checks if a single active photo is selected | [`crates/engine/src/cmd/mod.rs:87-89]() |
| `has_selection` | Verifies non-empty selection or active photo | [`crates/engine/src/cmd/mod.rs:90-92]() |
| `can_undo` | Checks if `session.undo` stack is non-empty | [`crates/engine/src/cmd/mod.rs:93-95]() |
| `can_redo` | Checks if `session.redo` stack is non-empty | [`crates/engine/src/cmd/mod.rs:96-98]() |
| `has_clipboard` | Verifies selection and non-empty settings clipboard | [`crates/engine/src/cmd/mod.rs:99-102]() |

Frontends query command statuses via [`CommandSpec::info`](../../crates/engine/src/cmd/mod.rs#()), which evaluates the enablement predicate and returns a [`CommandInfo`](../../crates/engine/src/cmd/mod.rs#()) descriptor containing enablement state and failure reasons [../../crates/engine/src/cmd/mod.rs:67-80]().

Sources: [`crates/engine/src/cmd/mod.rs:37-80]()

---

## 4. Panic Isolation via `guard::catch`

To adhere to LightCraft's non-negotiable **Never Crash** standard, command executions and critical document mutations are wrapped inside [`guard::catch`](../../crates/engine/src/guard.rs#()).

```rust
pub fn catch<T>(what: &str, f: impl FnOnce() -> T) -> Result<T, String> {
    panic::catch_unwind(AssertUnwindSafe(f)).map_err(|p| {
        let msg = format!("{what} failed unexpectedly: {}", panic_message(p.as_ref()));
        log::error!("{msg}");
        msg
    })
}
```

If an unexpected panic occurs due to malformed input, indexing issues, or unexpected conditions, `panic::catch_unwind` intercepts the unwind, extracts the payload message, logs an error, and converts the panic into an `EngineError` or `String` error. This guarantees that user libraries, undo history, and sessions remain operational.

Sources: [`crates/engine/src/guard.rs:1-28]()

---

## 5. Interactions, Auto-Sync, and Undo Semantics

Batch slider adjustments and brush strokes utilize [`Interaction`](../../crates/engine/src/lib.rs#) records to coalesce continuous mouse movements into a single undo step.

### Diagram: Interaction and Auto-Sync Architecture
The diagram below illustrates how user manipulations trigger auto-sync expansion and interaction state tracking.

```mermaid
graph TD
    Drag["UI Slider Drag / Value Change"] -->|develop.set params| Exec["Session::execute"]
    Exec -->|Check auto_sync flag| CheckSync{"Session.auto_sync == true?"}
    
    CheckSync -->|Yes| MultiTarget["Expand targets to all selected photos"]
    CheckSync -->|No| SingleTarget["Target active photo only"]
    
    MultiTarget --> ApplyOp["Apply Op to Catalog & Record Undo"]
    SingleTarget --> ApplyOp
    
    ApplyOp --> StoreInteraction["Update Session.interaction state"]

    subgraph "Code Entities"
        Exec["Session::execute"]
        CheckSync["Session::auto_sync"]
        ApplyOp["Catalog::apply"]
        StoreInteraction["Session::interaction"]
    end
```

When an interaction ends (e.g., mouse release), [`Session::end_interaction`](../../crates/engine/src/lib.rs#()) pushes the initial pre-interaction state onto the `undo` vector as an atomic [`UndoEntry`](../../crates/engine/src/lib.rs#()).

Sources: [`crates/engine/src/lib.rs:71-100, 125]()

---

# Page: Catalog Model, Journal & Persistence

# Catalog Model, Journal & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/catalog/examples/persist_bench.rs](crates/catalog/examples/persist_bench.rs)
- [crates/catalog/src/dates.rs](crates/catalog/src/dates.rs)
- [crates/catalog/src/journal.rs](crates/catalog/src/journal.rs)
- [crates/catalog/src/keywords.rs](crates/catalog/src/keywords.rs)
- [crates/catalog/src/lib.rs](crates/catalog/src/lib.rs)
- [crates/catalog/src/local.rs](crates/catalog/src/local.rs)
- [crates/catalog/src/lock.rs](crates/catalog/src/lock.rs)
- [crates/catalog/src/model.rs](crates/catalog/src/model.rs)
- [crates/catalog/src/rules.rs](crates/catalog/src/rules.rs)
- [crates/catalog/src/stacks.rs](crates/catalog/src/stacks.rs)
- [crates/catalog/src/store.rs](crates/catalog/src/store.rs)
- [crates/catalog/src/tests_journal.rs](crates/catalog/src/tests_journal.rs)
- [crates/catalog/src/tests_local.rs](crates/catalog/src/tests_local.rs)
- [crates/catalog/src/tests_lock.rs](crates/catalog/src/tests_lock.rs)
- [crates/catalog/src/tests_torn_append.rs](crates/catalog/src/tests_torn_append.rs)
- [crates/engine/src/cmd/organize.rs](crates/engine/src/cmd/organize.rs)
- [crates/engine/src/tests_organize.rs](crates/engine/src/tests_organize.rs)
- [crates/engine/src/tests_persist.rs](crates/engine/src/tests_persist.rs)
- [crates/engine/src/view.rs](crates/engine/src/view.rs)

</details>



## Purpose and Scope

This page documents the catalog data structures, operation log architecture, crash-safe journaling, storage abstractions, and metadata organization primitives (smart rules, keywords, stacks, and date groupings) implemented in the `lightcraft-catalog` and `lightcraft-engine` crates.

---

## 1. Catalog & Operation Model (`Op`)

LightCraft enforces a strict unidirectional state mutation pattern: catalog state changes exclusively through discrete, serializable operations called [`Op`]s [crates/catalog/src/lib.rs:3-7]. When [`Catalog::apply`] processes an operation, it updates the in-memory graph and returns an inverse operation (`Op`) utilized for undo/redo stacks and determinism verification [crates/catalog/src/lib.rs:3-7].

The core data structures representing the catalog domain include [`Photo`], [`Album`], [`Stack`], [`Meta`], [`Version`], and [`HistoryStep`] [crates/catalog/src/model.rs:20-205]. Every mutation—ranging from setting a rating to renaming an album or updating raw developer settings—maps to a specific variant of the [`Op`] enum [crates/catalog/src/lib.rs:69-212].

### Core Operation Variants

| Operation Variant | Description | Code Definition |
|-------------------|-------------|-----------------|
| `AddPhoto` / `RemovePhoto` | Inserts or removes a [`Photo`] entity from the catalog. | [crates/catalog/src/lib.rs:72-77]() |
| `SetRating` / `SetFlag` / `SetLabel` | Updates image curation markers (ratings 0–5, flags, color labels). | [crates/catalog/src/lib.rs:78-89]() |
| `SetDevelop` / `PushHistory` | Modifies raw development parameters (`DevelopSettings`) or appends history steps [crates/catalog/src/lib.rs:119-122]. | [crates/catalog/src/lib.rs:90-122]() |
| `AddAlbum` / `SetAlbumRules` | Manages manual or smart albums (filtering via [`Filter`]). | [crates/catalog/src/lib.rs:123-149]() |
| `AddStack` / `SetStack` | Groups photos under a common stack container [crates/catalog/src/model.rs:20-29]. | [crates/catalog/src/lib.rs:150-161]() |
| `SetFile` / `Relink` | Updates file paths or handles relocated/converted (`Source::File`) assets [crates/catalog/src/lib.rs:172-188]. | [crates/catalog/src/lib.rs:172-188]() |

```mermaid
title "Catalog Mutation and Operation Flow"
graph TD
    UI["Session::execute / UI Command"] --> Op["Op Enum Variant"]
    Op --> Apply["Catalog::apply(op)"]
    Apply --> MemUpdate["Update In-Memory Catalog State"]
    Apply --> InvOp["Return Inverse Op (Undo/Redo)"]
    MemUpdate --> Journal["Journal::append(&[op])"]
    Journal --> Store["Store::append (FsStore)"]
```

Sources:
- `crates/catalog/src/lib.rs:3-7`
- `crates/catalog/src/lib.rs:69-212`
- `crates/catalog/src/model.rs:20-205`

---

## 2. Journal, Snapshot & Persistence Architecture

Persistence relies on a hybrid storage strategy combining periodic snapshots (`catalog.snap`) with an append-only operation log (`catalog.log`) [crates/catalog/src/journal.rs:1-10]. 

### File Layout & Formats
- **`catalog.snap`**: Contains the full serialized catalog state at sequence number `N` under format version `VERSION` [crates/catalog/src/journal.rs:4-6, 72]. Replaced atomically using write-tmp, `fsync`, and `rename` [crates/catalog/src/journal.rs:4-6].
- **`catalog.log`**: JSON lines format where each entry is recorded as `{"seq":N,"crc":C,"op":{…}}`, with `C` representing the CRC-32 checksum of the operation's JSON text [crates/catalog/src/journal.rs:7-9]. Appends are forced to disk via `sync_data` before [`Journal::append`] returns [crates/catalog/src/journal.rs:9].

### Format Versioning & Upgrades
The catalog format is governed by [`VERSION`] (currently set to `2`) [crates/catalog/src/journal.rs:72]. 
- **Upgrades**: Opening an older format triggers an automatic snapshot write in the current build format right after loading, preventing mixed-format logs [crates/catalog/src/journal.rs:54-57].
- **Rejection**: Newer catalog formats or unrecognized records are rejected immediately with [`CatalogError::Newer`] prior to modifying any storage files [crates/catalog/src/lib.rs:57-60, crates/catalog/src/journal.rs:58-62].

### Storage Abstraction (`Store` & `FsStore`)
Bytes are mediated through the [`Store`] trait, implemented natively by [`FsStore`] (operating over a directory structure) and [`MemStore`] (for testing and ephemeral memory catalogs) [crates/catalog/src/store.rs:1-46]. [`FsStore`] enforces durability by syncing directory handles and using atomic temporary file swaps [crates/catalog/src/store.rs:48-98].

Sources:
- `crates/catalog/src/lib.rs:43-61`
- `crates/catalog/src/journal.rs:1-73`
- `crates/catalog/src/store.rs:1-98`

---

## 3. Torn-Append Safety & Background Compaction

To survive sudden power loss or process termination mid-write, the journaling subsystem enforces strict recovery rules [crates/catalog/src/journal.rs:11-36].

### Recovery Mechanics
1. **Torn Final Records**: If a crash occurs mid-append, the trailing truncated line or invalid CRC record is detected, dropped, and the log file is truncated back to the last valid record boundary [crates/catalog/src/journal.rs:11-14].
2. **Failed Appends**: Write errors (such as a full disk) invoke [`Store::truncate`] to roll back partial writes before subsequent retry attempts [crates/catalog/src/store.rs:34-37].
3. **Damaged Logs**: If unrecoverable corruption occurs amidst valid records, the damaged log is preserved as `catalog.log.damaged-<seq>` and a fresh snapshot is generated to keep the library operational [crates/catalog/src/journal.rs:22-23].

### Background Compaction
When a store provides a [`Store::background_writer`], [`Journal::snapshot_in_background`] offloads snapshot serialization to a background worker thread [crates/catalog/src/journal.rs:25-30, crates/catalog/src/store.rs:42-45].
- Appends continue synchronously to the active log during background serialization [crates/catalog/src/journal.rs:25-27].
- Once the background snapshot is durable, [`Journal::poll`] atomically replaces the log, pruning records older than or equal to snapshot sequence `N` [crates/catalog/src/journal.rs:27-33].

```mermaid
title "Background Compaction State Transitions"
graph TD
    Start["Journal::snapshot_in_background"] --> Worker["Background Thread: Serialize Catalog Copy at Seq N"]
    Appends["Foreground: Journal::append()"] --> ActiveLog["Write to catalog.log concurrently"]
    Worker --> Durable["Snapshot Written & Fsynced"]
    Durable --> Poll["Journal::poll() called"]
    Poll --> Swap["Atomic Log Pruning (seq > N retained)"]
```

Sources:
- `crates/catalog/src/journal.rs:11-36`
- `crates/catalog/src/store.rs:34-45`

---

## 4. Smart Rules, Keywords, Stacks & Dates

### Smart Albums & Filtering (`rules.rs`)
Smart albums evaluate dynamic filter rules defined by [`RuleSet`] and [`Rule`] [crates/catalog/src/rules.rs:21-40]. A `RuleSet` contains a matching mode [`Match`] (`All`, `Any`, `None`) and a vector of conditions [crates/catalog/src/rules.rs:12-27]. Supported fields and field kinds (`Text`, `Keywords`, `Number`, `Date`, `Choice`, `Bool`) are cataloged in [`FIELDS`], with operator validation handled via `ops_for` [crates/catalog/src/rules.rs:43-124].

### Stacks & Grouping (`stacks.rs`)
Stacks allow multiple photos (such as brackets, bursts, or merge results) to be bound together under a common identifier [`StackId`] [crates/catalog/src/model.rs:20-29, crates/catalog/src/stacks.rs:1-13]. 
- `photos[0]` represents the top of the stack, determining grid visibility when collapsed [crates/catalog/src/model.rs:31-34].
- Mutation helpers (`Catalog::group_ops`, `Catalog::ungroup_ops`, `Catalog::set_top_ops`) construct multi-operation batches (`Op::Batch`) to manipulate stack membership atomically [crates/catalog/src/stacks.rs:50-157].

### Dates & Grid Headers (`dates.rs`)
Capture dates and timestamps are formatted and indexed via ISO 8601 helper functions in [`dates.rs`] [crates/catalog/src/dates.rs:1-4]. [`GroupBy`] (`Auto`, `None`, `Day`, `Month`, `Year`) splits sorted photo collections into contiguous [`DateRun`] slices, ensuring stack integrity is preserved across time boundary headers [crates/catalog/src/dates.rs:63-106, 145-167].

```mermaid
title "Metadata Organization Subsystems Mapping to Code Entities"
graph TD
    SmartAlbum["Smart Album Query"] --> RuleEngine["RuleSet & Rule (crates/catalog/src/rules.rs)"]
    RuleEngine --> Fields["FIELDS Catalog & field_kind()"]
    
    Stacking["Photo Grouping Gesture"] --> StackModel["Stack Struct (crates/catalog/src/model.rs)"]
    StackModel --> StackOps["group_ops / set_top_ops (crates/catalog/src/stacks.rs)"]
    
    GridGrouping["Timeline Grid Headers"] --> GroupEnum["GroupBy Enum (crates/catalog/src/dates.rs)"]
    GroupEnum --> DateRuns["Catalog::date_runs() -> Vec<DateRun>"]
```

Sources:
- `crates/catalog/src/model.rs:20-38`
- `crates/catalog/src/rules.rs:12-124`
- `crates/catalog/src/stacks.rs:1-157`
- `crates/catalog/src/dates.rs:63-167`

---

# Page: Library Query, Filtering & Views

# Library Query, Filtering & Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/catalog/proptest-regressions/tests_background.txt](crates/catalog/proptest-regressions/tests_background.txt)
- [crates/catalog/src/query.rs](crates/catalog/src/query.rs)
- [crates/catalog/src/tests.rs](crates/catalog/src/tests.rs)
- [crates/catalog/src/tests_background.rs](crates/catalog/src/tests_background.rs)
- [crates/catalog/src/tests_format_version.rs](crates/catalog/src/tests_format_version.rs)
- [crates/engine/src/cmd/browse.rs](crates/engine/src/cmd/browse.rs)
- [crates/engine/src/tests_library.rs](crates/engine/src/tests_library.rs)
- [crates/ui-egui/src/panels/filterbar.rs](crates/ui-egui/src/panels/filterbar.rs)
- [crates/ui-egui/src/panels/left.rs](crates/ui-egui/src/panels/left.rs)

</details>



This page documents the library query, filtering, sorting, and view-state management architecture of LightCraft. The subsystem bridges raw user inputs and UI interactions (such as the filter bar, left navigation panel, and search text) with catalog query evaluation, live smart albums, and performance caching (`visible()` caching).

Sources: `crates/catalog/src/query.rs` [crates/catalog/src/query.rs:1-415](), `crates/ui-egui/src/panels/left.rs` [crates/ui-egui/src/panels/left.rs:1-130](), `crates/ui-egui/src/panels/filterbar.rs` [crates/ui-egui/src/panels/filterbar.rs:1-298]()

---

## 1. Library Sources (`LibrarySource`)

The application navigation divides photo views into logical subsets represented by the `LibrarySource` enum (used across engine and UI components). These sources define the primary domain scope before any active `Filter` criteria are applied.

- `LibrarySource::All`: All non-deleted photos in the catalog.
- `LibrarySource::RecentlyAdded`: Photos imported recently (tracked via import timestamp and session thresholds).
- `LibrarySource::Picks`: Photos marked with `Flag::Pick`.
- `LibrarySource::Missing`: Photos whose underlying files cannot be verified on disk.
- `LibrarySource::Folder`: Photos browsed locally via `library.browse` without permanent import [crates/engine/src/cmd/browse.rs:1-10]().
- Album / Smart Album views: Photos belonging to a specific `AlbumId`.

### Diagram: Library Source Resolution to Code Entities
```mermaid
graph TD
    UI["User Clicks Left Panel" / crates/ui-egui/src/panels/left.rs] -->|run library.source| SessionExec["Session::execute" / crates/engine]
    SessionExec -->|Updates Source| StateSet["Session::source = LibrarySource"]
    StateSet --> QueryEval["Catalog::query(&Filter, &Sort)" / crates/catalog/src/query.rs]
    QueryEval --> FilterMatch["Filter::match_photo(p)" / crates/catalog/src/query.rs]
    FilterMatch --> VisibleCache["Session::visible()" / caching]
```
Sources: `crates/ui-egui/src/panels/left.rs` [crates/ui-egui/src/panels/left.rs:58-130](), `crates/catalog/src/query.rs` [crates/catalog/src/query.rs:1-127]()

---

## 2. Filtering, Search Tokens & Sorting (`Filter`, `Sort`, `Catalog::query`)

The filtering subsystem is centralized in `crates/catalog/src/query.rs`. The `Filter` struct specifies multi-faceted criteria including rating, flags, color labels, media kind, edited state, date ranges, folder scopes, and free-text search queries.

### Filter Data Structure
`Filter` contains fields such as:
- `text`: Free-text search string with support for fielded search tokens.
- `rating` and `rating_op`: `RatingOp::AtLeast`, `RatingOp::Exactly`, or `RatingOp::AtMost`.
- `flag`: Optional `Flag::Pick` or `Flag::Reject`.
- `labels`: Multi-select color labels (`ColorLabel`).
- `keyword`: Hierarchical keyword match (`travel` matches `travel|italy`).
- `camera` and `lens`: Substring match against metadata.
- `date_from` / `date_to`: Inclusive capture date bounds.

### Free-Text Search Tokens
When `text` contains fielded tokens, `token_matches(p: &Photo, tok: &str)` parses fields before falling back to full-text search across filenames, titles, captions, camera specs, lenses, locations, formats, and keywords [crates/catalog/src/query.rs:90-126]():
- `rating:3` or `stars:>=4`
- `flag:pick`
- `iso:>800`
- `f:2.8` or `aperture:<=4`
- `camera:x2`
- `keyword:landscape`
- `edited:true`
- `date:2026-04`

### Sorting (`Sort` and `SortKey`)
The `Sort` struct controls ordering (`SortKey::CaptureDate`, `ImportDate`, `EditDate`, `FileName`, `Rating`, `FileSize`) alongside an `ascending` boolean and a `group` configuration for grid date headers [crates/catalog/src/query.rs:63-88]().

### Diagram: Query Evaluation and Token Parsing Flow
```mermaid
graph TD
    CatalogQuery["Catalog::query(filter, sort)" / crates/catalog/src/query.rs] --> IterPhotos["Catalog::photos()"]
    IterPhotos --> CheckDeleted["Exclude deleted unless filter.deleted"]
    CheckDeleted --> MatchFilter["Filter fields check"]
    MatchFilter --> CheckText["token_matches(photo, text)" / crates/catalog/src/query.rs]
    CheckText -->|Field Token?| ParseField["Parse field: value operator"]
    CheckText -->|Plain Text?| SubstringMatch["Substring search in metadata"]
    ParseField --> SortResults["Sort results by SortKey"]
    SortResults --> ReturnVec["Returns Vec<PhotoId>"]
```
Sources: `crates/catalog/src/query.rs` [crates/catalog/src/query.rs:1-127](), `crates/catalog/src/tests.rs` [crates/catalog/src/tests.rs:81-114]()

---

## 3. Smart Albums, Rules & Quick Collection

Smart albums evaluate `RuleSet` expressions dynamically against catalog photos rather than maintaining a static list of `PhotoId` handles.

- **Rule Evaluation**: Rules combine conditions on metadata (e.g., rating, date, camera, keywords) using hierarchical group operators (`All`, `Any`, `None`).
- **Quick Collection**: A special quick-access container where photos can be staged rapidly during culling workflows without manual album creation.
- **Live Updates**: Because smart albums evaluate live against `Catalog::query`, any metadata modification or rating change immediately reflects in the smart album's visible set without manual synchronization.

Sources: `crates/catalog/src/query.rs` [crates/catalog/src/query.rs:1-61](), `crates/catalog/src/tests.rs` [crates/catalog/src/tests.rs:155-158]()

---

## 4. Visibility Caching & Performance (`visible()`)

Evaluating filters across large catalogs on every UI frame would introduce unacceptable latency. LightCraft caches the resolved visible photo list (`visible()`) inside the active session state.

- **Invalidation Strategy**: The cached visible list is invalidated whenever an operation (`Op`) modifies filtering criteria, source selection, sort orders, or photo metadata/ratings.
- **Background Computation**: For heavy queries or asynchronous catalog modifications, query evaluations execute deterministically against the catalog model snapshot, ensuring thread safety and preventing UI jank.

Sources: `crates/engine/src/tests_library.rs` [crates/engine/src/tests_library.rs:107-124](), `crates/catalog/src/query.rs` [crates/catalog/src/query.rs:1-127]()

---

# Page: Import, Rename & File Management

# Import, Rename & File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/manage.rs](crates/engine/src/cmd/manage.rs)
- [crates/engine/src/cmd/metadata.rs](crates/engine/src/cmd/metadata.rs)
- [crates/engine/src/cmd/missing.rs](crates/engine/src/cmd/missing.rs)
- [crates/engine/src/import.rs](crates/engine/src/import.rs)
- [crates/engine/src/import_move.rs](crates/engine/src/import_move.rs)
- [crates/engine/src/rename.rs](crates/engine/src/rename.rs)
- [crates/engine/src/tests_import_move.rs](crates/engine/src/tests_import_move.rs)
- [crates/engine/src/tests_libops.rs](crates/engine/src/tests_libops.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/import.rs](crates/ui-egui/src/import.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/whats-new.md](docs/whats-new.md)

</details>



## Purpose and Scope
This section details LightCraft’s file ingestion pipelines, duplicate detection algorithms, multi-phase atomic file moving (`MoveFs`), template-based batch renaming, sidecar handling, missing file resolution, and tracklog-based geotagging. LightCraft handles storage operations through pure-Rust implementations ensuring zero data loss, safe transactional rollbacks, and concurrent batch evaluation.

Sources: `crates/engine/src/import.rs:1-23]`, `crates/engine/src/import_move.rs:1-22]`, `docs/whats-new.md:25-41]()`

---

## 1. Import Modes & Duplicate Detection

The engine supports three ingestion strategies defined by `ImportMode`: `Add`, `Copy`, and `Move` (`[crates/engine/src/import.rs:39-49]()`).

- **`Add`**: References files in-place without copying bytes.
- **`Copy`**: Copies raw/raster sources into the library's structured destination folder with optional DNG conversion (`[crates/engine/src/import.rs:44-48]()`, `[crates/engine/src/import.rs:72-74]()`).
- **`Move`**: Transfers files to the library structure using a two-phase transactional verification protocol, safely pruning originals post-commit (`[crates/engine/src/import_move.rs:1-22]()`).

Files are filtered by supported extensions (`[crates/engine/src/import.rs:33-37]()`) and organized using `Organize` templates (`[crates/engine/src/import.rs:78-91]()`). Duplicate detection evaluates content hashes via `lightcraft_preview::hash_bytes` during library scanning (`[crates/engine/src/import.rs:132-135]()`, `[crates/engine/src/cmd/missing.rs:94-96]()`).

### Diagram: Import Pipeline and Data Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
    Scan["crate::import::scan_with"] --> Probe["crate::media::ProbeInfo"]
    Probe --> Hash["lightcraft_preview::hash_bytes"]
    Hash --> CheckDup["ImportCandidate.duplicate"]
    CheckDup --> ModeSelect{"ImportMode"}
    ModeSelect -->|Add| Ref["Reference In-Place"]
    ModeSelect -->|Copy| CopyRoutine["Copy to Originals/"]
    SelectMove["ImportMode::Move"] --> Place["crate::import_move::place"]
    Place --> Commit["Session::commit"]
    end
```
Sources: `[crates/engine/src/import.rs:1-22]`, `[crates/engine/src/import_move.rs:1-16]`, `[crates/engine/src/cmd/missing.rs:94-96]()`

---

## 2. Move Safety and Phase-2 File Transfer

The `Move` mode relies on `crates/engine/src/import_move.rs` to prevent data loss. The operation is split into two phases:

1. **`place()`**: Copies or hardlinks files (and associated XMP sidecars) to the destination. If volume boundaries allow, an instant hardlink is attempted (`Fault::NoLink` falls back to full binary copy). Every copied file is verified byte-for-byte against the source before catalog persistence (`[crates/engine/src/import_move.rs:1-16]()`). If any file write or verification fails, `rollback()` purges partial destinations (`[crates/engine/src/import_move.rs:164-165]()`).
2. **`finish()`**: After catalog records are safely committed, original sources are unlinked. If a source file is locked or resides on a read-only volume, it is preserved and reported as skipped while the catalog links to the successfully placed copy.

### Diagram: Move Safety Control Flow

```mermaid
graph TD
    subgraph "crates/engine/src/import_move.rs"
    Start["import_move::place"] --> CreateDir["fs::create_dir_all"]
    CreateDir --> LinkOrCopy["link_or_copy"]
    LinkOrCopy --> Verify{"Verify Match?"}
    Verify -->|Corrupt/Fail| Rollback["rollback()"]
    Verify -->|Success| StorePlaced["Placed Struct"]
    StorePlaced --> CatalogCommit["Session::commit"]
    CatalogCommit --> RemoveSrc["Remove Source Files"]
    end
```
Sources: `[crates/engine/src/import_move.rs:1-165]()`

---

## 3. Batch Rename & Template Engine

Batch renaming uses formatting templates applied across selected photos (`[crates/engine/src/rename.rs:1-24]()`). The engine parses tokens via `TOKENS` (`[crates/engine/src/rename.rs:100-116]()`), supporting sequence identifiers (`{seq}`, `{seq:3}`), capture timestamps (`{date:%Y%m%d}`), metadata fields (`{camera}`, `{lens}`, `{iso}`, `{rating}`, `{title}`, `{creator}`), and file tokens (`{name}`, `{ext}`).

- **Sanitization**: Dangerous filesystem characters (`/ \ : * ? " < > |`) are converted to hyphens (`[crates/engine/src/rename.rs:54-58]()`).
- **Collision Avoidance**: If a target filename conflicts with an existing file or another rename item in the batch, numerical suffixes (`-1`, `-2`, etc.) are dynamically assigned. Case-only renaming is safely verified via file identity rather than string equality to accommodate case-insensitive filesystems (`[crates/engine/src/rename.rs:12-18]()`).
- **Virtual Copies & Sidecars**: Virtual copies track their parent master's file renaming actions automatically (`[crates/engine/src/rename.rs:23]()`). XMP sidecars are renamed concurrently.

Sources: `[crates/engine/src/rename.rs:1-140]()`

---

## 4. Missing Files, Relinking & Find Missing Photos

When original media files are moved externally, renamed, or unmounted, they are tracked as missing (`[crates/engine/src/cmd/missing.rs:1-5]`).

- **Scope Rules**: `checked_path()` ensures only valid library-backed original files are scanned; temporary browser records are excluded (`[crates/engine/src/cmd/missing.rs:22-27]()`).
- **Relinking**: `photo.relink` binds a photo record to a new absolute file path, optionally re-probing dimensions, content hashes, and decoder compatibility (`[crates/engine/src/cmd/missing.rs:59-86]()`).
- **Find Missing Photos**: `find_candidates()` matches missing assets against newly specified directories by combining:
  - **Name + Size Matching**: Fast structural lookups (`[crates/engine/src/cmd/missing.rs:122-123]()`).
  - **Content Hash Verification**: Robust fallback for renamed files using stored byte hashes (`[crates/engine/src/cmd/missing.rs:124-125]()`). Ambiguous candidate pools are intentionally skipped to prevent false-positive matches (`[crates/engine/src/cmd/missing.rs:148-154]()`).

Sources: `[crates/engine/src/cmd/missing.rs:1-166]()`

---

## 5. Capture Time & Tracklog Auto-Tagging

The command `photo.autoTagTracklog` parses GPS GPX track logs to geotag photos based on their capture timestamps (`[crates/engine/src/cmd/manage.rs:65-73]()`).

- **Timezone Resolution**: EXIF offset metadata (`OffsetTimeOriginal`) or explicit user-provided offset parameters reconcile camera local time with UTC GPX logs (`[crates/engine/src/cmd/manage.rs:75-90]()`).
- **Interpolation**: Track points missing exact timestamp matches are linearly interpolated within configurable gaps (`maxGap`) (`[crates/engine/src/cmd/manage.rs:91-127]()`).
- **Persistence**: Successful tag matches generate batch metadata updates (`Op::SetMeta`) committed to the session journal (`[crates/engine/src/cmd/manage.rs:129-138]()`).

Sources: `[crates/engine/src/cmd/manage.rs:65-151]()`

---

# Page: Media Cache & Render Jobs

# Media Cache & Render Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/lightcraft-web/src/wire.rs](apps/lightcraft-web/src/wire.rs)
- [crates/engine/src/cmd/previews.rs](crates/engine/src/cmd/previews.rs)
- [crates/engine/src/files.rs](crates/engine/src/files.rs)
- [crates/engine/src/media.rs](crates/engine/src/media.rs)
- [crates/engine/src/merge.rs](crates/engine/src/merge.rs)
- [crates/engine/src/smart.rs](crates/engine/src/smart.rs)
- [crates/pipeline/src/output.rs](crates/pipeline/src/output.rs)
- [crates/preview/src/disk.rs](crates/preview/src/disk.rs)
- [crates/preview/src/lib.rs](crates/preview/src/lib.rs)
- [crates/preview/src/lru.rs](crates/preview/src/lru.rs)
- [crates/preview/src/pool.rs](crates/preview/src/pool.rs)
- [crates/preview/src/tests.rs](crates/preview/src/tests.rs)

</details>



This leaf page details Lightcraft's media caching subsystem, source hierarchy definitions (`SourceLevel`, `SourceRef`), file probing and loading workflows, background render job scheduling (`JobPool`), disk preview cache mechanics, memory budget management, and smart preview representations.

---

## 1. Source Hierarchies and References

Lightcraft decouples raw/file decoding from rendering by classifying image representations into distinct resolution tiers (`SourceLevel`) and concrete access wrappers (`SourceRef`). 

The three source resolution tiers are defined in `SourceLevel`:
- `Thumb`: Long edge $\le 512$ pixels (optimized for grid and filmstrip views) [crates/engine/src/media.rs:3-5]().
- `Preview`: Long edge $\le 2560$ pixels (optimized for the loupe view) [crates/engine/src/media.rs:3-5]().
- `Full`: Native resolution of the original asset (used exclusively for exports larger than a preview) [crates/engine/src/media.rs:3-5]().

The `SourceRef` enum specifies how source pixels are retrieved or generated:
- `SourceRef::Loaded`: Holds a boxed `DecodedSource` containing pre-decoded floating-point pixel data (`Rgb32f`) [crates/engine/src/media.rs:98]().
- `SourceRef::Demo`: Generates procedural synthetic test scenes via `lightcraft_scenes::Scene` [crates/engine/src/media.rs:99-102]().
- `SourceRef::File`: Points to an external image path, a `FileLoader` closure, and an optional smart preview fallback path [crates/engine/src/media.rs:103-110]().
- `SourceRef::Smart`: Acts as a standing proxy for an offline or missing original file [crates/engine/src/media.rs:111-114]().

```mermaid
title "Source Hierarchy and Resolution Tiers"
graph TD
    subcode["Code Entity Space"]
    SL[SourceLevel] -->|Thumb| T512["512px max edge"]
    SL -->|Preview| P2560["2560px max edge"]
    SL -->|Full| FNative["Native Resolution"]
    
    SR[SourceRef] -->|Loaded| DS[DecodedSource]
    SR -->|Demo| Scn["lightcraft_scenes::Scene"]
    SR -->|File| FPath["Path + FileLoader + Fallback"]
    SR -->|Smart| SPath["PathBuf (.lcsp)"]
```
Sources: [crates/engine/src/media.rs:3-115]()

---

## 2. File Probing and Loading

File ingestion uses specialized loader functions to probe headers and decode raw or standard formats without locking the main thread.

- `FileLoader`: An `Arc`-wrapped closure that decodes a file path and maximum edge into a linear `Rgb32f` image and `SourceInfo` [crates/engine/src/media.rs:67-68]().
- `PreviewLoader`: Extracts embedded camera JPEGs as display `Rgba8` for instantaneous unedited raw inspection [crates/engine/src/media.rs:71-72]().
- `probe_bytes`: Inspects raw headers (`lightcraft_raw::probe_info`) to populate orientation, dimensions, metadata, and embedded lens corrections (`embedded_lens`) without decompressing raw sensor arrays [crates/engine/src/files.rs:97-140]().

| Function / Type | Crate | Role |
| :--- | :--- | :--- |
| `FileLoader` | `lightcraft-engine` | Decodes files into linear Rec.2020 `Rgb32f` buffers [crates/engine/src/media.rs:67-68]() |
| `PreviewLoader` | `lightcraft-engine` | Extracts camera-rendered embedded preview JPEGs [crates/engine/src/media.rs:71-72]() |
| `probe_bytes` | `lightcraft-engine` | Extracts EXIF, dimensions, and lens profiles without full decode [crates/engine/src/files.rs:99-140]() |

Sources: [crates/engine/src/media.rs:67-72](), [crates/engine/src/files.rs:99-140]()

---

## 3. Memory Budgets and `MediaCache` Management

The engine bounds memory consumption across decoded sources and rendered buffers using strict allocation ceilings:

- `THUMB_SOURCE_BYTES`: $384\text{ MB}$ budget for decoded thumbnail-level sources [crates/engine/src/media.rs:35]().
- `RENDERED_MEM_BYTES`: $128\text{ MB}$ budget for intermediate render stages [crates/engine/src/media.rs:36]().
- `DISK_CACHE_BYTES`: $2\text{ GB}$ upper disk budget for persistent preview caches [crates/engine/src/media.rs:38]().

`MediaCache` utilizes cost-bounded `Lru` maps (`lightcraft_preview::Lru`) coordinated via process-wide transaction ticks (`next_tick`) to evict stale preview data deterministically [crates/preview/src/lru.rs:1-117]().

```mermaid
title "MediaCache Memory Budget Allocation"
graph LR
    subcode["Code Entity Space"]
    MC[MediaCache] --> Thumbs[thumbs: Lru<PhotoId, DecodedSource>]
    MC --> Prev[previews: Vec<PhotoId, DecodedSource, u64>]
    MC --> Full[full: Option<PhotoId, DecodedSource, u64>]
    
    Thumbs -->|Budget| B1["384MB THUMB_SOURCE_BYTES"]
    Prev -->|Budget| B2["128MB RENDERED_MEM_BYTES"]
    Full -->|Single Entry| B3["~300MB at 24MP"]
```
Sources: [crates/engine/src/media.rs:34-156](), [crates/preview/src/lru.rs:1-117]()

---

## 4. Disk Preview Cache and Pruning

Rendered thumbnails are persisted via `DiskCache` using a hashed directory shard structure (`<dir>/<2 hex>/<32 hex>.jpg`) [crates/preview/src/disk.rs:1-6]().

- **Atomicity**: Files are written to temporary suffixes (`.tmp...`) via atomic renames to prevent partial reads [crates/preview/src/disk.rs:3-5]().
- **Foreign File Safety**: Scanning algorithms strictly validate path shapes (`is_cache_file`) to ensure pre-existing foreign directories (such as user-managed `thumbs/` folders) are never modified or deleted [crates/preview/src/disk.rs:104-131]().
- **Pruning**: When total disk usage exceeds `DISK_CACHE_BYTES`, files are sorted by modification time and deleted until consumption drops to $80\%$ of the budget [crates/preview/src/disk.rs:133-148]().

```mermaid
title "DiskCache Layout and Pruning Flow"
graph TD
    subcode["Code Entity Space"]
    DC[DiskCache::put] --> Enc[encode_jpeg]
    Enc --> Tmp[Write to .tmp file]
    Tmp --> Ren[Atomic Rename to .jpg]
    Ren --> Chk["Total Size > Budget?"]
    Chk -->|Yes| Prune[DiskCache::prune]
    Prune --> Sort[Sort by SystemTime modified]
    Sort --> Del[Remove LRU files down to 80 percent]
```
Sources: [crates/preview/src/disk.rs:1-162]()

---

## 5. Render Jobs & Worker Pool Execution

Background rendering is managed by `JobPool`, which assigns work items to dedicated worker threads with slot-based de-duplication [crates/preview/src/pool.rs:1-10].

- **Slot De-duplication**: Submitting a job for an active `slot` (such as a grid cell or loupe view) automatically drops unstarted pending jobs for that slot to prevent queues from bloating during rapid scrolling [crates/preview/src/pool.rs:3-6]().
- **Web Assembly Support**: When compiled for `wasm32`, worker threads are disabled; the host invokes `JobPool::run_inline` synchronously once per frame [crates/preview/src/pool.rs:8-9]().
- **Wire Protocol**: In browser environments, `WireJob` and `WorkerCore` marshal render requests across Web Worker boundaries [apps/lightcraft-web/src/wire.rs:1-120]().

```mermaid
title "JobPool Task Scheduling and Execution Loop"
graph TD
    subcode["Code Entity Space"]
    UI[Frontend UI / Scroll] -->|JobPool::submit| Sub[Queue Entry with Slot & Priority]
    Sub --> Dedup[Retain and replace existing slot]
    Dedup --> Worker{Thread Pool / wasm32?}
    Worker -->|Native Threads| Th[lc-job worker threads]
    Worker -->|WASM target| Inl[JobPool::run_inline]
    Th --> Recv[JobPool::try_recv]
    Inl --> Recv
    Recv --> Canvas[Render Result to UI Texture]
```
Sources: [crates/preview/src/pool.rs:1-155](), [apps/lightcraft-web/src/wire.rs:26-81]()

---

## 6. Smart Previews

When original raw files reside on offline storage media, Lightcraft uses Smart Previews (`.lcsp`) [crates/engine/src/smart.rs:1-7].

- **Format Structure**: Encoded as the magic header `LCSP1\n`, followed by a JSON metadata line (`w`, `h`, `scale`, optional `CameraTone`), followed by high-quality 4:4:4 compressed JPEG pixel data [crates/engine/src/smart.rs:16-64].
- **Writable Verification**: `check_writable` verifies destination directory mount points and performs atomic test writes without silently recreating missing parent directories on root partitions [crates/engine/src/smart.rs:89-101]().

```mermaid
title "Smart Preview Encoding and Decoding Pipeline"
graph TD
    subcode["Code Entity Space"]
    RawImg[Rgb32f Scene-Linear Source] --> Enc[smart::encode]
    Enc --> Comp[Compute scale factor and JPEG 444]
    Comp --> Header[Append LCSP1 magic + JSON header]
    Header --> Disk[.lcsp File on Disk]
    Disk --> Dec[smart::decode]
    Dec --> Parse[Parse JSON header and CameraTone]
    Parse --> Img[Recovered Rgb32f Source Image]
```
Sources: [crates/engine/src/smart.rs:1-79]()

---

# Page: Image Processing Pipeline

# Image Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/src/lib.rs](crates/color/src/lib.rs)
- [crates/color/src/perceptual.rs](crates/color/src/perceptual.rs)
- [crates/develop/src/lib.rs](crates/develop/src/lib.rs)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/pipeline/src/finish.rs](crates/pipeline/src/finish.rs)
- [crates/pipeline/src/lib.rs](crates/pipeline/src/lib.rs)
- [crates/pipeline/src/local.rs](crates/pipeline/src/local.rs)
- [crates/pipeline/src/tone.rs](crates/pipeline/src/tone.rs)
- [crates/raster/src/lib.rs](crates/raster/src/lib.rs)
- [crates/scenes/src/lib.rs](crates/scenes/src/lib.rs)

</details>



## Purpose and Scope

The LightCraft image processing pipeline is a pure-Rust, scene-referred raw and raster processing engine implemented primarily in `crates/pipeline`. The pipeline takes a scene-referred, linear Rec.2020 source image (along with [`DevelopSettings`]) and produces a display-encoded sRGB image (or high-bit-depth export) and its corresponding [`Histogram`] [crates/pipeline/src/lib.rs:1-5]. 

This page serves as a high-level parent overview of the pipeline architecture. Detailed technical mechanics are delegated to the child pages listed below.

Sources: `crates/pipeline/src/lib.rs:1-17`

---

## Pipeline Architecture & Stage Order

The processing model follows a strict, predictable stage order designed around scene-referred light values where highlights exceed `1.0`:

1. **Geometry & Optics** — User orientation, lens corrections (distortion, chromatic aberration, vignetting), perspective, crop and straighten, flips, and a single resample at output resolution [crates/pipeline/src/lib.rs:8-9].
2. **Scene-Linear** — White balance, exposure compensation, dehaze, local tone (highlights/shadows), texture, clarity, and local adjustments via masks [crates/pipeline/src/lib.rs:10-11].
3. **Tone Map** — Contrast, whites, and blacks filmic curve applied on log luminance, along with highlight desaturation [crates/pipeline/src/lib.rs:12].
4. **Colour** — Vibrance, saturation, colour mixer, colour grading, and black-and-white conversions computed in OkLCh [crates/pipeline/src/lib.rs:13].
5. **Display & Finish** — Gamut mapping to the output space, encoding curves, parametric and point tone curves, vignette, and film grain [crates/pipeline/src/lib.rs:14].

Spatial calculations are relative to the image's long edge, ensuring previews and full-size exports scale identically [crates/pipeline/src/lib.rs:16-17]. Exposure is treated as a multiplicative gain applied in the final per-pixel stage (`finish`), allowing spatial preparation stages to run on un-exposed image data and leverage [`StageCache`] reuse [crates/pipeline/src/lib.rs:19-22].

Sources: `crates/pipeline/src/lib.rs:1-25`

### Diagram: Pipeline Execution Flow

```mermaid
graph TD
    Source[""Raw / Raster Source""] --> Decode[""raw::decode""]
    Decode --> Geometry[""geometry::Frame / optics""]
    Geometry --> SceneLinear[""local::scene_linear_pre""]
    SceneLinear --> ToneMap[""tone::ToneMap""]
    ToneMap --> ColorOps[""colorops::ColorOps""]
    ColorOps --> Finish[""finish::render""]
    Finish --> Output[""output::Rendered""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `crates/pipeline/src/lib.rs:7-15`, `crates/pipeline/src/finish.rs:1-15`

---

## Sub-Topics and Child Pages

### Raw Decoding & Vendor Formats
* **Scope:** Handled by `crates/raw`. Covers TIFF and DNG parsing, proprietary vendor decoders (CR2, NEF, ARW, RAF, ORF, RW2, PEF), demosaicing algorithms, highlight recovery routines, color profiles, embedded preview extraction, and regression corpus tests.
* For details, see [Raw Decoding & Vendor Formats](#3.1).

### Develop Settings & Pipeline Stages
* **Scope:** Handled by `crates/develop` and `crates/pipeline`. Defines [`DevelopSettings`], control specs, tone and color operations, geometry/upright/optics modules, local mask structures, spot removal, redeye correction, auto-adjustment heuristics, and profile visualization.
* For details, see [Develop Settings & Pipeline Stages](#3.2).

### Masking Subsystem
* **Scope:** Handled by `crates/pipeline/src/masks.rs`. Covers mask types, component definitions, brush/linear/radial spatial tools, engine mask command execution, pipeline mask evaluation passes, and GPU mask shaders.
* For details, see [Masking Subsystem](#3.3).

### GPU Backend & CPU/GPU Equivalence
* **Scope:** Handled by `crates/gpu`. Covers the `wgpu` rendering context, render passes, WGSL shader pipelines, parameter packing structures (`FinishParams`), and CPU/GPU parity test suites.
* For details, see [GPU Backend & CPU/GPU Equivalence](#3.4).

### Codecs, Color & Export Output
* **Scope:** Handled by `crates/color` and `crates/pipeline/src/output.rs`. Covers JPEG, PNG, and JXL encode-decode loops, ICC profile handling, color working spaces (`WORKING` Rec.2020, sRGB, Display P3, ProPhoto), raster blur/resample utilities, and export/merge operations (HDR/pano).
* For details, see [Codecs, Color & Export Output](#3.5).

### Metadata, XMP & Presets
* **Scope:** Handled by metadata crates and sidecar interop logic. Covers EXIF/IPTC/XMP read-write operations, sidecar file synchronization, Camera Raw settings (`crs`) mapping, preset import/export (Lightroom and Luminar), and profile browsers.
* For details, see [Metadata, XMP & Presets](#3.6).

Sources: `crates/pipeline/src/lib.rs:23-44`, `crates/develop/src/lib.rs:1-16`

---

## Code Entity Architecture

To bridge conceptual design with concrete implementation, the relationship between pipeline data structures and underlying crates is mapped below.

### Diagram: Component and Code Entity Mapping

```mermaid
graph TD
    SubSettings[""DevelopSettings (crates/develop)""] --> PipelineEngine[""pipeline::render (crates/pipeline)""]
    SourceImg[""Rgb32f / Rgba8 (crates/raster)""] --> PipelineEngine
    PipelineEngine --> PreparedState[""Prepared (crates/pipeline/src/lib.rs)""]
    PreparedState --> FinishStage[""finish::FinishParams (crates/pipeline/src/finish.rs)""]
    FinishStage --> ColorSpace[""RgbSpace / WORKING (crates/color)""]
    FinishStage --> GpuBackend[""wgpu / WGSL (crates/gpu)""]
    FinishStage --> OutputRender[""DeepImage / OutputSpace (crates/pipeline/src/output.rs)""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `crates/pipeline/src/lib.rs:48-147`, `crates/pipeline/src/finish.rs:152-172`, `crates/color/src/lib.rs:105-125`

---

# Page: Raw Decoding & Vendor Formats

# Raw Decoding & Vendor Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/merge/src/output.rs](crates/merge/src/output.rs)
- [crates/raw/examples/colstats.rs](crates/raw/examples/colstats.rs)
- [crates/raw/examples/rawdump.rs](crates/raw/examples/rawdump.rs)
- [crates/raw/src/demosaic/mod.rs](crates/raw/src/demosaic/mod.rs)
- [crates/raw/src/demosaic/xtrans.rs](crates/raw/src/demosaic/xtrans.rs)
- [crates/raw/src/dng.rs](crates/raw/src/dng.rs)
- [crates/raw/src/dngwrite.rs](crates/raw/src/dngwrite.rs)
- [crates/raw/src/highlight.rs](crates/raw/src/highlight.rs)
- [crates/raw/src/lib.rs](crates/raw/src/lib.rs)
- [crates/raw/src/ljpeg.rs](crates/raw/src/ljpeg.rs)
- [crates/raw/src/opcodes.rs](crates/raw/src/opcodes.rs)
- [crates/raw/src/preview.rs](crates/raw/src/preview.rs)
- [crates/raw/src/profile.rs](crates/raw/src/profile.rs)
- [crates/raw/src/unpack.rs](crates/raw/src/unpack.rs)
- [crates/raw/src/vendor/arw.rs](crates/raw/src/vendor/arw.rs)
- [crates/raw/src/vendor/cr2.rs](crates/raw/src/vendor/cr2.rs)
- [crates/raw/src/vendor/mod.rs](crates/raw/src/vendor/mod.rs)
- [crates/raw/src/vendor/nef.rs](crates/raw/src/vendor/nef.rs)
- [crates/raw/src/vendor/nefc.rs](crates/raw/src/vendor/nefc.rs)
- [crates/raw/src/vendor/orf.rs](crates/raw/src/vendor/orf.rs)
- [crates/raw/src/vendor/pef.rs](crates/raw/src/vendor/pef.rs)
- [crates/raw/src/vendor/raf.rs](crates/raw/src/vendor/raf.rs)
- [crates/raw/src/vendor/rw2.rs](crates/raw/src/vendor/rw2.rs)
- [crates/raw/tests/corpus.rs](crates/raw/tests/corpus.rs)
- [crates/raw/tests/dng.rs](crates/raw/tests/dng.rs)
- [crates/tiff/src/lib.rs](crates/tiff/src/lib.rs)
- [crates/tiff/src/reader.rs](crates/tiff/src/reader.rs)
- [crates/tiff/src/tags.rs](crates/tiff/src/tags.rs)

</details>



## Purpose and Scope

The `crates/raw` crate provides clean-room, pure-Rust RAW image parsing, decoding, color management model implementations, and vendor-specific bitstream unpacking for LightCraft. It handles container formats such as Adobe DNG, Canon CR2, Nikon NEF/NRW, Sony ARW, Fujifilm RAF, Olympus ORF, Panasonic RW2, and Pentax PEF. It bridges raw sensor samples into normalized float or integer raster data (`Rgb32f` or CFA grids) via `RawImage`, applying black/white levels, active area cropping, opcode corrections, demosaicing, and DNG color look-up tables.

Sources: `crates/raw/src/lib.rs:1-22`

---

## Container Probing & TIFF/DNG Parsing

Raw files are recognized using container-specific magic numbers or structural inspection through `lightcraft_tiff`. The entry point function `probe` analyzes file headers to classify containers into `RawFormat` variants.

```mermaid
graph TD
    subgraph "Container Probing & Parsing"
        A["Bytes Input"] --> B["probe(bytes)"]
        B --> C{"Check Magic / TIFF Sniff"}
        C -->| "ftypcrx" | D["RawFormat::Cr3"]
        C -->| "FUJIFILMCCD-RAW" | E["RawFormat::Raf"]
        C -->| "IIRO / IIRS / MMOR" | F["RawFormat::Orf"]
        C -->| "IIU\0" | G["RawFormat::Rw2"]
        C -->| "II*\0 + CR" | H["RawFormat::Cr2"]
        C -->| "TIFF Structure" | I["Tiff::parse_with"]
        I --> J{"Check DNG_VERSION / MAKE / CFA"}
        J -->| "Has DNG Tag" | K["RawFormat::Dng"]
        J -->| "Canon Make" | L["RawFormat::Cr2"]
        J -->| "Nikon Make" | M["RawFormat::Nef / Nrw"]
        J -->| "Sony Make" | N["RawFormat::Arw"]
        J -->| "Pentax/Ricoh" | O["RawFormat::Pef"]
    end
```
*Diagram 1: Raw container detection routing from `probe` [crates/raw/src/lib.rs:99-147]().*

Sources: `crates/raw/src/lib.rs:71-147`, `crates/tiff/src/tags.rs:105-174`

---

## Vendor Decoders & Unpacking

Vendor decoders parse proprietary image strips, tiles, or maker notes. Proprietary compression schemes—such as Sony ARW2, Nikon Huffman, Pentax PEF categories, and Canon slice layouts—are mapped to clean 16-bit or float buffers.

| Vendor Format | Primary Container / Compression | Key Metadata & Extraction Modules | Code Reference |
| :--- | :--- | :--- | :--- |
| **Adobe DNG** | TIFF / Lossless JPEG / Deflate / Uncompressed | `dng.rs` (IFD selection, matrices, profiles) | `crates/raw/src/dng.rs:13-72` |
| **Sony ARW** | TIFF / ARW2 (Delta-packed rows) / LJ92 Tiles | `arw.rs` (Inverse tone curve, quad tiles) | `crates/raw/src/vendor/arw.rs:36-150` |
| **Nikon NEF/NRW** | TIFF SubIFDs / Huffman Compression (34713) | `nef.rs`, `nefc.rs` (Masked columns, linearization) | `crates/raw/src/vendor/nef.rs:21-44` |
| **Canon CR2** | TIFF IFD#3 / Lossless JPEG Slices | `cr2.rs` (Slice widths, `SensorInfo`, `ColorBalance`) | `crates/raw/src/vendor/cr2.rs:33-64` |
| **Fujifilm RAF** | Proprietary Header Directory / TIFF raw block | `raf.rs` (Header records, X-Trans pattern reversal) | `crates/raw/src/vendor/raf.rs:34-71` |
| **Pentax PEF** | TIFF / T.81 Huffman Categories / Maker Note | `pef.rs` (Huffman decoding, 12-bit lookup table) | `crates/raw/src/vendor/pef.rs:33-58` |

```mermaid
graph TD
    subgraph "Vendor Decoding Router"
        S1["decode(bytes)"] --> S2{"Format Match"}
        S2 -->| "RawFormat::Dng" | DNG["dng::decode(bytes, mode)"]
        S2 -->| "RawFormat::Cr2" | CR2["cr2::decode(bytes, mode)"]
        S2 -->| "RawFormat::Nef" | NEF["nef::decode(bytes)"]
        S2 -->| "RawFormat::Arw" | ARW["arw::decode(bytes, mode)"]
        S2 -->| "RawFormat::Raf" | RAF["raf::decode(bytes, mode)"]
        S2 -->| "RawFormat::Pef" | PEF["pef::decode(bytes, mode)"]
    end
```
*Diagram 2: Dispatch architecture mapping raw formats to decoder modules.*

Sources: `crates/raw/src/lib.rs:149-164`, `crates/raw/src/vendor/arw.rs:36-105`, `crates/raw/src/vendor/nef.rs:45-100`, `crates/raw/src/vendor/cr2.rs:66-125`, `crates/raw/src/vendor/raf.rs:117-143`, `crates/raw/src/vendor/pef.rs:143-168`

---

## Normalization, Black/White Levels, and Opcodes

Once decoded, raw image containers provide raw sensor arrays that require calibration via black subtraction, white level scaling, and spatial cropping. 

* **Black Levels**: Calculated via masked sensor columns or header tags, supporting repeated patterns (`repeat_rows`, `repeat_cols`) and delta corrections (`delta_h`, `delta_v`) [crates/raw/src/vendor/mod.rs:15-32]().
* **White Level**: Evaluated as a saturation plateau or fallback maximum bit depth limit (`white_from_data`) [crates/raw/src/vendor/mod.rs:36-62]().
* **Opcode Lists**: DNG container opcodes (`OpcodeList1`, `OpcodeList2`, `OpcodeList3`) apply geometric, bad-pixel, or gain-map corrections before demosaicing [crates/raw/src/lib.rs:3-9]().

Sources: `crates/raw/src/vendor/mod.rs:15-62`, `crates/raw/src/lib.rs:1-22`

---

## Profiles, Embedded Previews & Corpus Tests

* **Color Profiles**: DNG dual-illuminant color matrices, forward matrices, camera calibration matrices, hue-sat maps, and profile tone curves are parsed and applied to convert camera-space values into linear working spaces [crates/raw/src/dng.rs:36-71]().
* **Embedded Previews**: `embedded_preview` locates and extracts the largest embedded preview JPEG from containers, allowing fast thumbnail generation without full raw decompression [crates/raw/src/lib.rs:3-5]().
* **Corpus Integration Tests**: `tests/corpus.rs` performs end-to-end regression testing across CC0 sample data from raw.pixls.us. It verifies container recognition, embedded previews, round-trip bit-exactness, and expected `RawError::Unsupported` exceptions for known missing variants [crates/raw/tests/corpus.rs:1-94]().

Sources: `crates/raw/src/dng.rs:36-71`, `crates/raw/src/lib.rs:3-45`, `crates/raw/tests/corpus.rs:1-94`

---

# Page: Develop Settings & Pipeline Stages

# Develop Settings & Pipeline Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/develop/src/controls.rs](crates/develop/src/controls.rs)
- [crates/develop/src/settings.rs](crates/develop/src/settings.rs)
- [crates/engine/src/tests_spots.rs](crates/engine/src/tests_spots.rs)
- [crates/pipeline/src/auto.rs](crates/pipeline/src/auto.rs)
- [crates/pipeline/src/finish.rs](crates/pipeline/src/finish.rs)
- [crates/pipeline/src/geometry.rs](crates/pipeline/src/geometry.rs)
- [crates/pipeline/src/lib.rs](crates/pipeline/src/lib.rs)
- [crates/pipeline/src/local.rs](crates/pipeline/src/local.rs)
- [crates/pipeline/src/optics.rs](crates/pipeline/src/optics.rs)
- [crates/pipeline/src/profiles.rs](crates/pipeline/src/profiles.rs)
- [crates/pipeline/src/spots.rs](crates/pipeline/src/spots.rs)
- [crates/pipeline/src/tests.rs](crates/pipeline/src/tests.rs)
- [crates/pipeline/src/tests_geometry.rs](crates/pipeline/src/tests_geometry.rs)
- [crates/pipeline/src/tone.rs](crates/pipeline/src/tone.rs)
- [crates/pipeline/src/upright.rs](crates/pipeline/src/upright.rs)
- [crates/pipeline/src/visualize.rs](crates/pipeline/src/visualize.rs)

</details>



## Purpose and Scope

This page details the implementation of the image processing pipeline and the develop settings architecture within LightCraft (`crates/pipeline` and `crates/develop`). It covers the end-to-end data flow from scene-referred raw/rendered source images to display-encoded outputs, the schema layout of `DevelopSettings`, dynamic control mapping via `ControlSpec`, geometric and optical transformations (`Frame`, `Warp`, `Upright`), global and local tone mapping, noise reduction, spot healing, profile applications, and diagnostic visualizations.

Sources: `crates/pipeline/src/lib.rs:1-44`, `crates/develop/src/settings.rs:1-42`

---

## 1. DevelopSettings Schema & Control Mapping

The develop configuration is governed by the `DevelopSettings` structure, which aggregates all non-destructive editing parameters across separate modules (light, tone curves, color adjustments, color mixer, grading, geometry, optics, masks, spots, and calibration) [crates/develop/src/settings.rs:9-41].

Parameters are exposed to the user interface, automation harnesses, and Model Context Protocol (MCP) servers through `ControlSpec` definitions [crates/develop/src/controls.rs:1-4]. The `controls!` macro registers numeric sliders by mapping text identifiers (e.g., `"light.exposure"`, `"mixer.red.hue"`) directly to nested fields within `DevelopSettings` [crates/develop/src/controls.rs:104-129].

```mermaid
graph TD
    A["ControlSpec Registry"] --> B["controls! Macro"]
    B --> C["DevelopSettings Struct"]
    C --> D["Section::Light"]
    C --> E["Section::Curve"]
    C --> F["Section::Mixer"]
    C --> G["Section::Optics & Geometry"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Mapping Natural Language Control Identifiers to Code Entities (`ControlSpec`, `controls!`, `DevelopSettings`).*

Sources: `crates/develop/src/settings.rs:9-41`, `crates/develop/src/controls.rs:80-129`

---

## 2. Pipeline Execution Architecture & Stage Order

The processing pipeline is structured as a CPU reference implementation (with parallelized raster passes) designed around five sequential stages, as detailed in `crates/pipeline/src/lib.rs`:

1. **Geometry**: User orientation, lens distortion, chromatic aberration (CA), perspective correction, crop, straighten, and flips. Resampling happens once at output resolution [crates/pipeline/src/lib.rs:7-9].
2. **Scene-Linear**: White balance, exposure scaling, dehaze, local tone (highlights/shadows), texture, clarity, and local adjustments (masks) [crates/pipeline/src/lib.rs:10-11].
3. **Tone Map**: Contrast, whites, and blacks via a filmic luminance curve and highlight desaturation [crates/pipeline/src/lib.rs:12].
4. **Colour**: Vibrance, saturation, color mixer, color grading, and Black & White conversion in OkLCh color space [crates/pipeline/src/lib.rs:13].
5. **Display**: Gamut mapping to the target space, display encoding, parametric/point tone curves, vignette, and film grain [crates/pipeline/src/lib.rs:14].

Performance is optimized via the `Prepared` intermediate struct, which computes spatial planes *before* exposure [crates/pipeline/src/lib.rs:132-147]. Because exposure is a gain multiplier, dragging exposure sliders avoids re-running expensive spatial filters.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        S1["GeometryStage"]
        S2["SceneLinearStage"]
        S3["ToneMapStage"]
        S4["ColourOpsStage"]
        S5["DisplayFinishStage"]
    end

    subgraph "CodeEntitySpace"
        F1["geometry::Frame"] --> F2["Prepared struct"]
        F2 --> F3["ToneMap::new"]
        F3 --> F4["ColorOps"]
        F4 --> F5["finish::FinishParams"]
    end

    S1 --> F1
    S2 --> F2
    S3 --> F3
    S4 --> F4
    S5 --> F5

    style S1 fill:#fff,stroke:#000,stroke-width:1px
    style S2 fill:#fff,stroke:#000,stroke-width:1px
    style S3 fill:#fff,stroke:#000,stroke-width:1px
    style S4 fill:#fff,stroke:#000,stroke-width:1px
    style S5 fill:#fff,stroke:#000,stroke-width:1px
    style F1 fill:#fff,stroke:#000,stroke-width:1px
    style F2 fill:#fff,stroke:#000,stroke-width:1px
    style F3 fill:#fff,stroke:#000,stroke-width:1px
    style F4 fill:#fff,stroke:#000,stroke-width:1px
    style F5 fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Bridging Conceptual Pipeline Stages to Rust Structs and Modules (`Frame`, `Prepared`, `ToneMap`, `ColorOps`, `FinishParams`).*

Sources: `crates/pipeline/src/lib.rs:1-44`, `crates/pipeline/src/lib.rs:132-147`

---

## 3. Geometry, Upright & Optics

Geometric processing is managed by the `Frame` struct, which maintains image dimensions, user orientation, crop geometry, flips, and lens warp configurations [crates/pipeline/src/geometry.rs:19-34].

- **Constrain Crop**: Automatically shrinks the crop box about its center until no areas fall outside the warped source bounds [crates/pipeline/src/geometry.rs:73-98].
- **Chromatic Aberration**: Automatically estimates lateral CA via `optics::estimate_lateral_ca` and feeds offsets into the warp frame [crates/pipeline/src/lib.rs:163-165, crates/pipeline/src/geometry.rs:100-108].
- **Upright Perspective Correction**: Evaluates luminance gradients to detect straight line segments, groups them into vanishing point families using RANSAC, and applies a virtual camera rotation `K·R·K⁻¹` to level or fully straighten perspective [crates/pipeline/src/upright.rs:1-16].

Sources: `crates/pipeline/src/geometry.rs:19-70`, `crates/pipeline/src/upright.rs:1-17`

---

## 4. Scene-Linear & Tone Mapping Subsystems

### White Balance & Denoising
White balance scaling computes a luminance-preserving linear Rec.2020 matrix from effective Kelvin temperatures and tint values [crates/pipeline/src/local.rs:27-39]. Luminance noise reduction utilizes an edge-aware self-guided filter (He et al.) on log-luminance planes via `guided` or `guided_fast` routines [crates/pipeline/src/local.rs:70-113].

### Global Tone Mapping
The `ToneMap` module builds lookup tables spanning logarithmic EV ranges around middle grey (`GREY = 0.18`) [crates/pipeline/src/tone.rs:11-17]. Scene-linear luminance maps through an extended Reinhard curve with customizable white points, avoiding highlight clipping [crates/pipeline/src/tone.rs:87-116]. Rendered sources (such as JPEGs) employ `ToneMap::display`, applying an S-curve in a gamma-2.2 domain with a controlled shoulder [crates/pipeline/src/tone.rs:119-151]. Camera-specific looks are handled separately by `CameraTone` interpolation knots [crates/pipeline/src/tone.rs:20-66].

Sources: `crates/pipeline/src/local.rs:27-113`, `crates/pipeline/src/tone.rs:11-151`

---

## 5. Color Operations, Profiles & Spot Healing

### Profiles
Base rendering profiles are applied beneath user slider adjustments through `profiles::effective`, which scales look-specific deltas (contrast, saturation, color mixer values, and point curve black/white points) by `profile.amount` [crates/pipeline/src/profiles.rs:1-50].

### Spot Healing
The `spots` subsystem supports Clone, Heal, and Remove operations at output resolution [crates/pipeline/src/spots.rs:1-8]. 
- **Heal** isolates detail by combining source texture with target tone using frequency separation: $\text{result} = \text{src} + \text{blur}(\text{target} - \text{src})$ [crates/pipeline/src/spots.rs:4-6].
- **Remove** automatically scans surrounding annuli rings to score candidate source patches based on texture continuity and annular match [crates/pipeline/src/spots.rs:6-8, 38-55].

Sources: `crates/pipeline/src/profiles.rs:1-50`, `crates/pipeline/src/spots.rs:1-78`

---

# Page: Masking Subsystem

# Masking Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/masks.rs](crates/engine/src/cmd/masks.rs)
- [crates/gpu/src/wgsl/mask.wgsl](crates/gpu/src/wgsl/mask.wgsl)
- [crates/pipeline/src/masks.rs](crates/pipeline/src/masks.rs)
- [crates/ui-egui/src/panels/masking.rs](crates/ui-egui/src/panels/masking.rs)
- [crates/ui-egui/src/shortcuts.rs](crates/ui-egui/src/shortcuts.rs)
- [crates/ui-egui/src/tests_masking.rs](crates/ui-egui/src/tests_masking.rs)

</details>



The masking subsystem provides non-destructive local adjustments in LightCraft. It handles spatial shapes (linear and radial gradients, freehand brush strokes), range selectors (luminance and color ranges), and semantic segments (sky, subject, background). The subsystem bridges engine command processing (`crates/engine`), UI interactions (`crates/ui-egui`), CPU rasterization pipelines (`crates/pipeline`), and GPU compute shaders (`crates/gpu`).

---

## 1. Mask Types, Components, and Tools

A mask consists of an identifier, display name, visibility flag, inversion flag, an optional edge refinement factor, and a list of `MaskComponent` items. Each component combines a `MaskShape` with a set boolean operation (`MaskOp::Add`, `MaskOp::Subtract`, `MaskOp::Intersect`) and an inversion flag.

Supported shapes include:
- `Brush`: Freehand vector points with sizing, feathering, flow, density, erase flags, and auto-masking support.
- `Linear` and `Radial`: Oriented geometric gradients with feathering and rotation parameters.
- `LuminanceRange` and `ColorRange`: Pixel-value selectors based on pre-exposure luminance or OkLab color distances.
- Semantic shapes: `Sky`, `Subject`, `Background`, `Object`, `People`, `Landscape`.

Local adjustments (`LocalAdjustments`) bound to each mask control photographic attributes such as temperature, tint, exposure, contrast, highlights, shadows, texture, clarity, and saturation.

```
Sources: crates/ui-egui/src/panels/masking.rs:20-58, crates/engine/src/cmd/masks.rs:10-43
```

---

## 2. Engine Commands & Dispatch

Engine commands modify the active photo's develop settings (`DevelopSettings`) through transactional session updates. Commands like `mask.add`, `mask.addComponent`, and `mask.brushStroke` translate incoming JSON parameters into concrete geometric or procedural structures.

Diagram: Natural Language to Code Entity Space for Masking Commands
```mermaid
graph TD
    UI[""UI / Control Protocol Request""] --> Dispatch[""Session::execute()""]
    Dispatch --> AddCmd[""cmd!("mask.add") in crates/engine/src/cmd/masks.rs:65-88""]
    Dispatch --> CompCmd[""cmd!("mask.addComponent") in crates/engine/src/cmd/masks.rs:89-109""]
    Dispatch --> BrushCmd[""cmd!("mask.brushStroke") in crates/engine/src/cmd/masks.rs:110-146""]
    
    AddCmd --> ShapeParser[""shape_from() in crates/engine/src/cmd/masks.rs:10-43""]
    CompCmd --> ShapeParser
    BrushCmd --> SessionUpdate[""masks_edit() in crates/engine/src/cmd/masks.rs:45-53""]
    ShapeParser --> SessionUpdate
    SessionUpdate --> DevelopSet[""Session::set_develop()""]
```
Sources: `crates/engine/src/cmd/masks.rs:10-146`

---

## 3. Pipeline Mask Evaluation

During image processing, visible masks are evaluated into alpha planes at output resolution. The pipeline execution flow computes individual component shapes, combines them using set operators, applies edge refinement guided by local luminance, and scales by the mask's adjustment amount.

```mermaid
graph TD
    Start[""evaluate(masks, frame, w, h, img, log_l, ev)""] --> Filter[""Filter visible masks with components""]
    Filter --> EvalOne[""evaluate_one() in crates/pipeline/src/masks.rs:37-77""]
    
    subgraph ComponentEvaluation
        EvalOne --> LoopComps[""For each MaskComponent""]
        LoopComps --> ShapeAlpha[""shape_alpha() in crates/pipeline/src/masks.rs:91-155""]
        ShapeAlpha --> BoolOp[""Combine via Add, Subtract, Intersect""]
    end
    
    BoolOp --> Refine[""Edge Refinement (guided_cross)""]
    Refine --> InvertScale[""Invert & Scale by Amount""]
    InvertScale --> Output[""Vec<Evaluated> (Alpha Plane + LocalAdjustments)""]
```
Sources: `crates/pipeline/src/masks.rs:27-140`

---

## 4. GPU Mask Evaluation Shader

For accelerated execution, mask components are evaluated via WGSL compute shaders. The GPU shader matches the CPU evaluation logic, processing shapes in parallel across workgroups.

The compute shader structure includes:
- `shape`: Evaluates individual component shapes (linear, radial, luminance range, color range, brush strokes) per pixel (`crates/gpu/src/wgsl/mask.wgsl:29-128`).
- `combine`: Combines component alpha buffers using max (add), multiplication (subtract/intersect) (`crates/gpu/src/wgsl/mask.wgsl:131-151`).
- `finalize`: Applies inversion and scaling amounts (`crates/gpu/src/wgsl/mask.wgsl:154-171`).

Sources: `crates/gpu/src/wgsl/mask.wgsl:29-171`

---

## 5. Testing and UI Integration

The masking subsystem is verified via headless integration tests that simulate user input, pointer events, and keyboard shortcuts. 

Key test scenarios include:
- `mask_overlay_keys_and_pins`: Verifies mask creation, overlay toggling (`O`), overlay color cycling (`Shift+O`), pin selection, and dragging component shapes (`crates/ui-egui/src/tests_masking.rs:43-93`).
- `brush_strokes_carry_auto_mask`: Validates brush auto-masking flags and alt-key modifier stroke parsing (`crates/ui-egui/src/tests_masking.rs:95-123`).

UI interactions are driven by the masking panel (`crates/ui-egui/src/panels/masking.rs:71-121`), which renders grid selection tiles for each mask type and exposes local adjustment sliders (`LOCAL`).

Sources: `crates/ui-egui/src/tests_masking.rs:43-123`, `crates/ui-egui/src/panels/masking.rs:20-121`

---

# Page: GPU Backend & CPU/GPU Equivalence

# GPU Backend & CPU/GPU Equivalence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/query.rs](crates/engine/src/cmd/query.rs)
- [crates/engine/src/tests_color.rs](crates/engine/src/tests_color.rs)
- [crates/gpu/src/ctx.rs](crates/gpu/src/ctx.rs)
- [crates/gpu/src/lib.rs](crates/gpu/src/lib.rs)
- [crates/gpu/src/params.rs](crates/gpu/src/params.rs)
- [crates/gpu/src/render.rs](crates/gpu/src/render.rs)
- [crates/gpu/src/wgsl/finish.wgsl](crates/gpu/src/wgsl/finish.wgsl)
- [crates/gpu/src/wgsl/map.wgsl](crates/gpu/src/wgsl/map.wgsl)
- [crates/gpu/tests/equivalence.rs](crates/gpu/tests/equivalence.rs)
- [crates/pipeline/src/redeye.rs](crates/pipeline/src/redeye.rs)
- [docs/gpu-pipeline.md](docs/gpu-pipeline.md)

</details>



## Purpose and Scope
This document covers the GPU acceleration architecture of LightCraft located in `crates/gpu` and its relationship with the reference CPU image processing pipeline (`crates/pipeline`) [crates/gpu/src/lib.rs:1-8](). It details the `wgpu` rendering context setup, backend selection and safety safeguards, parameter and table packing for compute shaders, WGSL kernel implementation details, and the CPU/GPU equivalence testing framework which ensures strict numerical parity (`docs/gpu-pipeline.md:1-5]`).

---

## 1. wgpu Context, Initialization, and Device Lifecycle

The GPU backend relies on `wgpu` to execute compute shaders across Metal, Vulkan, and DirectX 12 backends without including an OpenGL implementation [docs/gpu-pipeline.md:1-5](). To prevent platform-specific driver crashes during instance enumeration (such as Intel Vulkan driver access violations), LightCraft restricts loaded backends via `lightcraft_gpu::backend` [crates/gpu/src/lib.rs:9-11]().

Device creation employs a crash sentinel mechanism writing a `gpu-init.marker` file into the application settings directory (`%APPDATA%\LightCraft`, `~/Library/Application Support/LightCraft`, or `~/.config/lightcraft`) [docs/gpu-pipeline.md:35-42](). If a driver crash terminates the process during initialization, the sentinel remains present at the next launch, forcing the system to automatically disable GPU rendering and fallback to the CPU reference pipeline [docs/gpu-pipeline.md:35-46]().

Memory management for GPU operations avoids textures in favor of flat device-resident buffers (`array<f32>` with interleaved layout matching the CPU representation), ensuring upload and readback operations are clean memory copies [docs/gpu-pipeline.md:72-73](). Furthermore, dropped device buffers (`Buf`) are recycled using a thread-local pooling mechanism linked to command submissions (`Gpu::submitted`) to avoid frequent allocation costs [crates/gpu/src/ctx.rs:78-85]().

```mermaid
graph TD
    subgraph "Initialization & Safety"
        A[AppStart] --> B[WriteGpuInitMarker]
        B --> C[lightcraft_gpu::backend]
        C --> D[wgpu::Instance::request_adapter]
        D --> E[RemoveGpuInitMarker]
        E --> F[GpuContextReady]
    end
    subgraph "Buffer Lifecycle"
        G[Buf::drop] --> H{InRenderScope?}
        H -- Yes --> I[RetiredQueue]
        H -- No --> J[Gpu::pool]
        I --> K[Gpu::submitted] --> J
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: GPU Context Initialization and Buffer Recycling Architecture.*

Sources: `crates/gpu/src/ctx.rs:76-123`, `crates/gpu/src/lib.rs:9-11`, `docs/gpu-pipeline.md:7-46`

---

## 2. Render Passes, Execution Pipeline & Hybrid Model

The GPU renderer evaluates image processing stages directly on the device where compute kernels exist, while executing unsupported or complex stages (such as fine-grained spot removal or defringe) on the CPU via a *per-stage hybrid* design [crates/gpu/src/render.rs:1-3]().

Device-resident stages for views are cached in `GpuStages`, acting as an extension to the CPU's `StageCache` structure with an entry capacity limit (`CAPACITY = 2`) [crates/gpu/src/render.rs:18-28](). During rendering, `Cx` manages a command encoder and automatically flushes recorded operations when invocation thresholds (`FLUSH_INVOCATIONS = 16 << 20`) are reached to prevent driver watchdog resets [crates/gpu/src/render.rs:128-138]().

```mermaid
graph TD
    subgraph "Pipeline Routing"
        A[RenderRequest] --> B[lightcraft_gpu::render]
        B --> C{GpuAvailable?}
        C -- Yes --> D[Cx::new]
        C -- No --> E[lightcraft_pipeline::render]
    end
    subgraph "GPU Dispatch Loop"
        D --> F[GpuStages::get]
        F --> G[Run WGSL Kernels]
        G --> H{Invocations >= FlushLimit?}
        H -- Yes --> I[Cx::flush] --> G
        H -- No --> J[FinishAndRead]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: GPU Render Request Routing and Execution Flow.*

Sources: `crates/gpu/src/render.rs:1-187`, `docs/gpu-pipeline.md:53-93`

---

## 3. WGSL Shaders and Kernel Modules

Kernel modules are compiled from WGSL source files defined in `crates/gpu/src/ctx.rs:16-68`. The shader code mirrors the mathematical models implemented in `crates/pipeline` [docs/gpu-pipeline.md:74-80]().

| Module Source | Entry Points / Functions | Role & Description |
| --- | --- | --- |
| `finish.wgsl` | `main` | Full per-pixel styling, tone mapping, color grading, vignette, and grain synthesis [crates/gpu/src/ctx.rs:16-31, crates/gpu/src/wgsl/finish.wgsl:1-5] |
| `blur.wgsl` | `box_h`, `box_v` | Separable box blur running sums for guided filtering and local contrast [crates/gpu/src/ctx.rs:32] |
| `resize.wgsl` | `resize_h`, `resize_v` | Resampling using prefilter and coefficient tables [crates/gpu/src/ctx.rs:33-37] |
| `map.wgsl` | `log_lum_k`, `dark_k`, `wb_k`, `nr_lum`, `redeye_k`, etc. | Element-wise map operations, white balance matrices, noise reduction, and dark-channel estimation [crates/gpu/src/ctx.rs:38-57, crates/gpu/src/wgsl/map.wgsl:1-204] |
| `mask.wgsl` | `shape`, `combine`, `finalize` | Mask component rasterization and layer combination [crates/gpu/src/ctx.rs:58-62] |
| `geom.wgsl` | `orient`, `sample_affine`, `sample_warp` | Geometric transformation, perspective correction, and interpolation [crates/gpu/src/ctx.rs:63-68] |

Sources: `crates/gpu/src/ctx.rs:16-68`, `crates/gpu/src/wgsl/finish.wgsl:1-197`, `crates/gpu/src/wgsl/map.wgsl:1-204`, `docs/gpu-pipeline.md:74-80`

---

## 4. Parameter Packing & Auxiliary Tables

To dispatch compute shaders, parameters and lookup tables are packed into uniform blocks and auxiliary buffers [crates/gpu/src/params.rs:1-10](). `FinishParams` from the develop pipeline are mapped via `finish_block()` into an array of 32-bit words according to the layout described in `FIELDS` [crates/gpu/src/params.rs:11-76]().

The auxiliary data vector (`aux`) packs sequential tables directly consumable by WGSL shaders:
1. Tone curve lookup table (`tone.lut()`) [crates/gpu/src/params.rs:142]
2. sRGB encoding lookup table (`srgb_lut()`) [crates/gpu/src/params.rs:143-144]
3. Custom user curve tables (`CURVE_N = 1024`) [crates/gpu/src/params.rs:8-151]
4. Local adjustment mask terms [crates/gpu/src/params.rs:152-155]

Sources: `crates/gpu/src/params.rs:1-225`, `crates/gpu/src/wgsl/finish.wgsl:1-35`

---

## 5. CPU Parity & Equivalence Test Suites

Numerical equivalence between the CPU reference pipeline (`lightcraft_pipeline`) and the GPU backend (`lightcraft_gpu`) is verified using integration tests located in `crates/gpu/tests/equivalence.rs` [crates/gpu/tests/equivalence.rs:1-6](). 

The test harness renders identical scenes with varying developer settings (e.g., exposure, tone curves, point color, color grading, local masks) using both engines, comparing the resulting 8-bit sRGB buffers against strict error boundaries [crates/gpu/tests/equivalence.rs:25-113]().

$$\text{Mean } |\Delta| < 0.5 \text{ LSB}, \quad \text{Max } |\Delta| \le 3 \text{ LSB}$$

If a GPU adapter is missing (such as inside standard CI headless environments), equivalence tests gracefully skip execution with an explanatory warning [crates/gpu/tests/equivalence.rs:17-23]().

Sources: `crates/gpu/tests/equivalence.rs:1-180`, `docs/gpu-pipeline.md:1-5`

---

# Page: Codecs, Color & Export Output

# Codecs, Color & Export Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/catalog/src/safe_file.rs](crates/catalog/src/safe_file.rs)
- [crates/codecs/Cargo.toml](crates/codecs/Cargo.toml)
- [crates/codecs/README.md](crates/codecs/README.md)
- [crates/codecs/examples/jpeg_bench.rs](crates/codecs/examples/jpeg_bench.rs)
- [crates/codecs/src/convert.rs](crates/codecs/src/convert.rs)
- [crates/codecs/src/encode.rs](crates/codecs/src/encode.rs)
- [crates/codecs/src/exif.rs](crates/codecs/src/exif.rs)
- [crates/codecs/src/icc.rs](crates/codecs/src/icc.rs)
- [crates/codecs/src/jpeg.rs](crates/codecs/src/jpeg.rs)
- [crates/codecs/src/jpeg_par.rs](crates/codecs/src/jpeg_par.rs)
- [crates/codecs/src/jxl.rs](crates/codecs/src/jxl.rs)
- [crates/codecs/src/lib.rs](crates/codecs/src/lib.rs)
- [crates/codecs/src/other.rs](crates/codecs/src/other.rs)
- [crates/codecs/src/png_codec.rs](crates/codecs/src/png_codec.rs)
- [crates/codecs/tests/bench.rs](crates/codecs/tests/bench.rs)
- [crates/codecs/tests/corpus.rs](crates/codecs/tests/corpus.rs)
- [crates/codecs/tests/fuzz.rs](crates/codecs/tests/fuzz.rs)
- [crates/codecs/tests/roundtrip.rs](crates/codecs/tests/roundtrip.rs)
- [crates/engine/src/cmd/convert.rs](crates/engine/src/cmd/convert.rs)
- [crates/engine/src/export.rs](crates/engine/src/export.rs)
- [crates/engine/src/originals.rs](crates/engine/src/originals.rs)
- [crates/engine/src/tests_export.rs](crates/engine/src/tests_export.rs)
- [crates/engine/src/tests_merge.rs](crates/engine/src/tests_merge.rs)
- [crates/merge/src/align.rs](crates/merge/src/align.rs)
- [crates/merge/src/features.rs](crates/merge/src/features.rs)
- [crates/merge/src/lib.rs](crates/merge/src/lib.rs)
- [crates/merge/src/pano/blend.rs](crates/merge/src/pano/blend.rs)
- [crates/merge/src/pano/camera.rs](crates/merge/src/pano/camera.rs)
- [crates/merge/src/pano/mod.rs](crates/merge/src/pano/mod.rs)
- [crates/merge/src/synth.rs](crates/merge/src/synth.rs)
- [crates/raster/Cargo.toml](crates/raster/Cargo.toml)
- [crates/raster/examples/blur_bench.rs](crates/raster/examples/blur_bench.rs)
- [crates/raster/src/blur.rs](crates/raster/src/blur.rs)
- [crates/raster/src/resample.rs](crates/raster/src/resample.rs)

</details>



## Purpose & Scope
This page details the implementation of image codecs (JPEG, PNG, TIFF, WebP, AVIF, JXL), ICC color profile management and color space transformations, raster operations (blur and resample), the export pipeline, DNG conversion, and crash-safe file writing policies in LightCraft. These subsystems span across `lightcraft-codecs`, `lightcraft-color`, `lightcraft-raster`, and `lightcraft-engine`.

---

## 1. Codecs & Container Subsystem (`lightcraft-codecs`)

The `lightcraft-codecs` crate provides pure-Rust, memory-safe encoding and decoding for standard image formats [crates/codecs/src/lib.rs:1-16](). Decoders parse input containers and convert pixels into linear-light `Rgb32f` float buffers within their source color spaces [crates/codecs/src/lib.rs:6-7](). 

### Decoding Architecture
Decoding begins by sniffing the container header via `sniff()` [crates/codecs/src/lib.rs:3-6](). The `decode()` entry point wraps decoding in a panic guard to safely isolate third-party parser panics, mapping them to `Error::Malformed` [crates/codecs/src/lib.rs:154-157]().

```mermaid
graph TD
    A["Bytes Input"] --> B["lightcraft_codecs::sniff"]
    B --> C{"Format Recognized?"}
    C -->|Yes| D["std::panic::catch_unwind"]
    D --> E["Decoder Selection (jpeg::decode, png_codec::decode, etc.)"]
    E --> F["Parse Markers & Extract ICC/EXIF/XMP"]
    F --> G["Decode to Linear Rgb32f Decoded Struct"]
    C -->|No| H["Error::UnknownFormat"]

    subclassDef default stroke:#000,fill:none;
```
*Sources: [crates/codecs/src/lib.rs:150-173](), [crates/codecs/src/jpeg.rs:30-105]()*

### JPEG Parallel Encoding
JPEG encoding supports baseline 8-bit output with customizable chroma subsampling (`S444`, `S422`, `S420`) [crates/codecs/src/encode.rs:71-78]() and parallel processing via restart intervals [crates/codecs/src/jpeg_par.rs:1-8](). `encode_jpeg` checks sample types, inserts JFIF, EXIF, XMP, and ICC chunk segments (split into 64 KiB segments according to ICC.1 Annex B.4), and dispatches to `lightcraft_codecs::jpeg_par::encode` [crates/codecs/src/encode.rs:83-132]().

*Sources: [crates/codecs/src/encode.rs:1-162](), [crates/codecs/src/jpeg_par.rs:1-12]() *

---

## 2. ICC Color Management & Spaces (`lightcraft-color` / `icc.rs`)

Color profiles are parsed via `moxcms` in `lightcraft-codecs::icc` [crates/codecs/src/icc.rs:1-8](). 

### Profile Analysis and Types
`icc::parse()` inspects profiles and classifies them into an `IccKind`:
* `MatrixTrc`: Exact analytical RGB shaper profiles with red, green, and blue colorants and tone reproduction curves [crates/codecs/src/icc.rs:21-25]().
* `Gray`: Grayscale profiles with a single `kTRC` [crates/codecs/src/icc.rs:26-27]().
* `NeedsCms`: LUT-based (A2B), CMYK, or complex profiles requiring full color management system transformations [crates/codecs/src/icc.rs:27-29]().

```mermaid
graph TD
    A["Raw ICC Profile Bytes"] --> B["ColorProfile::new_from_slice"]
    B --> C{"Check Color Model & Tags"}
    C -->|RGB Matrix/Shaper| D["IccKind::MatrixTrc"]
    C -->|Gray TRC| E["IccKind::Gray"]
    C -->|LUT / CMYK / Other| F["IccKind::NeedsCms"]
    D --> G["Extract to_xyz_d50 & Trc Arrays"]
    G --> H["NamedSpace::recognize"]

    subclassDef default stroke:#000,fill:none;
```
*Sources: [crates/codecs/src/icc.rs:42-73]()*

### Profile Generation & Tag Alignment
For export embedding, `icc::write_matrix_trc()` builds an ICC v4 display-class matrix/TRC profile for a target `RgbSpace` and `Trc` [crates/codecs/src/icc.rs:126-150](). To prevent profile rejection by strict parsers (such as macOS ImageIO), `align_tags()` re-lays tag data on strict 4-byte boundaries [crates/codecs/src/icc.rs:154-159]().

*Sources: [crates/codecs/src/icc.rs:1-159]()*

---

## 3. Raster Processing: Blur & Resample

Raster operations handle multi-threaded pixel manipulation, gaussian blurring, and resampling across image planes (`Plane` and `Rgb32f`) [crates/raster/examples/blur_bench.rs:1-4](). 

* **Gaussian Blur**: Implemented separably across rows and columns using Rayon thread pools for parallel execution, tested for performance in micro-benchmarks [crates/raster/examples/blur_bench.rs:34-42]().
* **Resampling**: Handles scaling operations required by preview generation and the export pipeline, maintaining float-precision color accuracy.

*Sources: [crates/raster/examples/blur_bench.rs:1-42]() *

---

## 4. Export Pipeline & Crash-Safe Storage

The export engine (`lightcraft-engine::export`) formats rendered pixel buffers or raw files into JPEG, PNG, TIFF, WebP, AVIF, Original, or DNG formats [crates/engine/src/export.rs:14-27]().

### Resize Modes and Calculations
`Resize` structures compute output dimensions based on `ResizeMode` (LongEdge, ShortEdge, Width, Height, Dimensions, Megapixels, Percent) while optionally preventing upscaling via `dont_enlarge` [crates/engine/src/export.rs:61-92](). The scale factor calculation clamps output dimensions within valid encoder boundaries [crates/engine/src/export.rs:106-125]().

```mermaid
graph TD
    A["Export Request & Resize Options"] --> B["Resize::scale(w, h)"]
    B --> C{"ResizeMode Check"}
    C -->|LongEdge| D["value / long_edge"]
    C -->|Megapixels| E["(value * 1e6 / (w * h)).sqrt()"]
    C -->|Percent| F["value / 100.0"]
    D & E & F --> G["Apply dont_enlarge Clamp"]
    G --> H["Output Dimensions (usize, usize)"]

    subclassDef default stroke:#000,fill:none;
```
*Sources: [crates/engine/src/export.rs:61-132]()*

### Crash-Safe Storage & Original Guard
LightCraft distinguishes between **durable** writes (which cannot be recreated, such as originals, sidecars, catalog data, and smart previews) and **atomic** writes (recreatable exports and temporary render caches) [crates/catalog/src/safe_file.rs:1-17]().

```mermaid
graph TD
    A["Export / Write Request"] --> B["OriginalGuard::check"]
    B --> C{"Target is Protected Original?"}
    C -->|Yes| D["Return Err: Refuse to Overwrite"]
    C -->|No| E{"Write Policy Check"}
    E -->|Durable Write| F["Write Temp File -> fs::sync_all -> Rename -> sync_dir"]
    E -->|Atomic Recreatable| G["Write Temp File -> Rename (No Sync)"]

    subclassDef default stroke:#000,fill:none;
```
*Sources: [crates/catalog/src/safe_file.rs:1-108](), [crates/engine/src/originals.rs:15-63]()*

`OriginalGuard` inspects target file paths by physical identity (inode/device on Unix, canonical paths) rather than string matching, preventing users from accidentally overwriting original library raws or XMP sidecars [crates/engine/src/originals.rs:1-63]().

*Sources: [crates/engine/src/export.rs:1-196](), [crates/catalog/src/safe_file.rs:1-164](), [crates/engine/src/originals.rs:1-80]()*

---

## 5. Convert to DNG & External Editing

Raw files can be converted to lossless DNGs via the `photo.convertToDng` command [crates/engine/src/cmd/convert.rs:1-57](). 

### DNG Verification Flow
`write_dng_for` / `write_dng_with` decodes the input file bytes, generates a lossless DNG container with embedded develop sidecar packets, and **roundtrip-decodes the resulting DNG** to verify bit-for-bit equivalence before replacing or writing files [crates/engine/src/cmd/convert.rs:28-57]().

```mermaid
graph TD
    A["photo.convertToDng Trigger"] --> B["lightcraft_raw::decode(bytes)"]
    B --> C["lightcraft_raw::write_dng(&raw)"]
    C --> &nbsp;D["lightcraft_raw::decode(&dng)"]
    D --> E{"Verify Dimensions & Pixel Data Match"}
    E -->|Match| F["safe_file::write_new_unique"]
    E -->|Mismatch| G["Abort: Keep Original Raw Intact"]
    F --> H["Commit Op::Relink to Catalog"]

    subclassDef default stroke:#000,fill:none;
```
*Sources: [crates/engine/src/cmd/convert.rs:28-108]()*

*Sources: [crates/engine/src/cmd/convert.rs:1-141](), [crates/engine/src/tests_export.rs:32-75]()*

---

# Page: Metadata, XMP & Presets

# Metadata, XMP & Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/develop/src/presets.rs](crates/develop/src/presets.rs)
- [crates/engine/src/cmd/preset_files.rs](crates/engine/src/cmd/preset_files.rs)
- [crates/engine/src/cmd/xmp.rs](crates/engine/src/cmd/xmp.rs)
- [crates/engine/src/crs.rs](crates/engine/src/crs.rs)
- [crates/engine/src/preset_import.rs](crates/engine/src/preset_import.rs)
- [crates/engine/src/preset_luminar.rs](crates/engine/src/preset_luminar.rs)
- [crates/engine/src/presets.rs](crates/engine/src/presets.rs)
- [crates/engine/src/sidecar.rs](crates/engine/src/sidecar.rs)
- [crates/engine/src/tests_xmp.rs](crates/engine/src/tests_xmp.rs)
- [crates/meta/Cargo.toml](crates/meta/Cargo.toml)
- [crates/meta/README.md](crates/meta/README.md)
- [crates/meta/src/container.rs](crates/meta/src/container.rs)
- [crates/meta/src/datetime.rs](crates/meta/src/datetime.rs)
- [crates/meta/src/exif.rs](crates/meta/src/exif.rs)
- [crates/meta/src/iptc.rs](crates/meta/src/iptc.rs)
- [crates/meta/src/lib.rs](crates/meta/src/lib.rs)
- [crates/meta/src/xmp.rs](crates/meta/src/xmp.rs)
- [crates/meta/src/xmp_merge.rs](crates/meta/src/xmp_merge.rs)
- [crates/meta/tests/robust.rs](crates/meta/tests/robust.rs)
- [crates/pipeline/src/colorops.rs](crates/pipeline/src/colorops.rs)
- [docs/xmp-interop.md](docs/xmp-interop.md)

</details>



## Purpose and Scope
This section covers the metadata management subsystem of LightCraft, handling EXIF, IPTC, and XMP read-write operations, sidecar interoperability, Camera Raw settings (`crs`) translation, preset import/export pipelines supporting Lightroom and Luminar formats, and profile browsing. LightCraft treats the catalog as the primary source of truth while ensuring high-fidelity sidecar synchronization and third-party format portability.

Sources: `crates/meta/src/lib.rs:1-12`, `crates/engine/src/sidecar.rs:1-25`, `crates/engine/src/crs.rs:1-12`, `crates/engine/src/presets.rs:1-5`

---

## 1. Metadata Architecture & EXIF/XMP Parsing

LightCraft encapsulates all photo metadata within the `Metadata` struct [crates/meta/src/lib.rs:52-116] located in `crates/meta`. This structure abstracts camera properties, lens specifications, capture parameters, descriptive tags, ratings, and color labels.

XMP parsing is implemented in `crates/meta/src/xmp.rs` using `quick-xml`. It resolves standard namespaces (`dc`, `xmp`, `photoshop`, `exif`, `tiff`, `lr`) and LightCraft's proprietary `lc:` namespace (`http://ns.lightcraft.app/lc/1.0/`). The parsing routine converts XML descriptions into an `XmpData` structure containing structured properties and opaque develop JSON strings (`lc:settings`) [crates/meta/src/xmp.rs:59-71].

```mermaid
graph TD
    A["Raw/Image File"] --> B["lightcraft_meta::extract"]
    B --> C["Metadata Struct"]
    D["XMP Sidecar String"] --> E["lightcraft_meta::parse_xmp"]
    E --> F["XmpData Struct"]
    F --> G["Properties & lc:settings"]
    G --> H["Session Catalog Overlay"]
```
Sources: `crates/meta/src/lib.rs:1-32`, `crates/meta/src/xmp.rs:1-71`

---

## 2. Sidecar Interop & File Lifecycle

XMP sidecars allow edits and metadata to travel alongside original image files. Managed via `crates/engine/src/sidecar.rs`, sidecars support both stem-based naming (`<stem>.xmp`) and full naming (`<file>.xmp`) [crates/engine/src/sidecar.rs:37-46].

When writing metadata via `Session::save_sidecar` or automatically when `XmpPrefs::auto_write` is enabled [crates/engine/src/sidecar.rs:51-55], LightCraft performs an atomic file write (temp file, `fsync`, rename) [crates/engine/src/sidecar.rs:10-13]. Existing sidecars belonging to other applications are merged rather than overwritten: LightCraft's owned properties (`xmp:Rating`, `dc:title`, `lc:settings`, etc.) are updated while foreign namespaces (`crs:`, `xmpMM:`) are preserved byte-for-byte [docs/xmp-interop.md:40-64].

```mermaid
graph TD
    subgraph "Session & Command Layer"
        S["Session::execute('photo.saveMetadataToFile')"] --> W["sidecar::sidecar_path"]
    end
    subgraph "Sidecar Processing"
        W --> F["sidecar::find_sidecar"]
        F --> M["lightcraft_meta::merge_xmp"]
        M --> A["Atomic Write (Temp -> Fsync -> Rename)"]
    end
```
Sources: `crates/engine/src/sidecar.rs:1-77`, `docs/xmp-interop.md:1-65`

---

## 3. Camera Raw Settings (`crs:`) Interchange

LightCraft interprets third-party Camera Raw settings (`crs:`) found in foreign sidecars, DNG-embedded XMP packets, and presets [crates/engine/src/crs.rs:1-12]. 

The `crs::to_partial` function maps properties like `Exposure2012`, `Contrast2012`, and white balance fields into a partial `DevelopSettings` JSON object [crates/engine/src/crs.rs:133-166]. Because LightCraft's processing pipeline differs from third-party raw developers, these values represent a best-effort approximation of the visual look rather than exact pixel matching [docs/xmp-interop.md:73-78]. Packets flagged with `crs:AlreadyApplied="True"` are bypassed [crates/engine/src/crs.rs:50-56].

```mermaid
graph TD
    A["XMP Properties Map (Props)"] --> B["crs::has_adjustments"]
    B --> C["crs::to_partial"]
    C --> D["Partial DevelopSettings JSON"]
    D --> E["Session::add_presets / Merge Pipeline"]
```
Sources: `crates/engine/src/crs.rs:1-166`, `docs/xmp-interop.md:73-93`

---

## 4. Preset Import, Export & Formats

LightCraft supports native presets (`.lcpreset`), Lightroom templates (`.lrtemplate`), ZIP collections, and Luminar looks (`.lmp`, `.mplumpack`) [crates/engine/src/presets.rs:1-25, crates/engine/src/preset_import.rs:1-28, crates/engine/src/preset_luminar.rs:1-17].

- **Native `.lcpreset`**: JSON format storing structured preset arrays with preserved group names [crates/engine/src/presets.rs:18-24]. Handled via `parse_preset_file` and serialized with `to_lcpreset` [crates/engine/src/presets.rs:41-84].
- **Lightroom `.lrtemplate`**: Parsed via a custom Lua table literal parser (`LuaParser`) in `crates/engine/src/preset_import.rs` [crates/engine/src/preset_import.rs:72-105].
- **Luminar Looks `.lmp`**: Parsed via a property list (`Plist`) XML parser in `crates/engine/src/preset_luminar.rs` [crates/engine/src/preset_luminar.rs:26-63].

Imported presets are ingested into the session through `Session::add_presets`, filtering duplicates and assigning unique identifiers [crates/engine/src/presets.rs:112-137].

Sources: `crates/engine/src/presets.rs:1-137`, `crates/engine/src/preset_import.rs:1-105`, `crates/engine/src/preset_luminar.rs:1-63`

---

# Page: User Interface (ui-egui)

# User Interface (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/lightcraft-web/src/web.rs](apps/lightcraft-web/src/web.rs)
- [apps/lightcraft/src/main.rs](apps/lightcraft/src/main.rs)
- [crates/ui-egui/src/headless.rs](crates/ui-egui/src/headless.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/panels/detail.rs](crates/ui-egui/src/panels/detail.rs)
- [crates/ui-egui/src/panels/right.rs](crates/ui-egui/src/panels/right.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)

</details>



LightCraft's egui frontend (`crates/ui-egui`) provides a responsive, Lightroom-style desktop and web user interface built on top of `lightcraft-engine` [crates/ui-egui/src/lib.rs:1-5](). The UI architecture is intentionally thin: user actions are processed via `LightcraftApp::logic` and `LightcraftApp::ui`, translating user gestures, menus, and shortcuts into UI commands or direct mutations on the engine session [crates/ui-egui/src/lib.rs:3-5]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        AppLoop["App Execution Loop"]
        StateManagement["State & Preferences"]
        PanelsAndViews["Panels & Views"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        App["LightcraftApp (crates/ui-egui/src/lib.rs)"]
        UiState["UiState & AppSettings (crates/ui-egui/src/state.rs)"]
        Panels["panels::* (crates/ui-egui/src/panels/)"]
        Renderer["render::Renderer (crates/ui-egui/src/render/)"]
    end

    AppLoop --> App
    StateManagement --> UiState
    PanelsAndViews --> Panels
    PanelsAndViews --> Renderer
```

Sources: [crates/ui-egui/src/lib.rs:1-161](), [crates/ui-egui/src/state.rs:1-208]()

---

## 4.1 LightcraftApp, State & Services

The central entry point for the frontend is `LightcraftApp`, which manages the main state structure, per-catalog-revision caches, the underlying `Session`, and host-injected platform services [crates/ui-egui/src/lib.rs:75-161](). Host services (`Services`) handle platform-specific capabilities such as file dialogs, opening URLs, background writes, and library backups without leaking platform dependencies into the core crate [crates/ui-egui/src/lib.rs:74-108](). User preferences and window layout states are split between `UiState` and `AppSettings` [crates/ui-egui/src/state.rs:131-208]().

For details, see [LightcraftApp, State & Services](#4.1).

Sources: [crates/ui-egui/src/lib.rs:47-161](), [crates/ui-egui/src/state.rs:131-208]()

---

## 4.2 Menus, Shortcuts & UI Commands

Commands within the UI are registered globally through the `UI_COMMANDS` registry [crates/ui-egui/src/lib.rs:3-5](). Menu trees, native menu integrations, and keyboard shortcut dispatchers all query this registry to execute commands or evaluate enablement predicates [crates/ui-egui/src/lib.rs:3-5](). The system avoids duplicate handling by coordinating between egui's native shortcut handlers and host window definitions [crates/ui-egui/src/lib.rs:137-139]().

For details, see [Menus, Shortcuts & UI Commands](#4.2).

Sources: [crates/ui-egui/src/lib.rs:1-27]()

---

## 4.3 Panels & Views

The viewing layout dynamically adjusts depending on the active `ViewMode` (such as `PhotoGrid`, `Detail`, `Compare`, or `Survey`) [crates/ui-egui/src/state.rs:7-19]() and the active `RightPanel` selector (`Edit`, `Crop`, `Masking`, `Info`, etc.) [crates/ui-egui/src/state.rs:24-38](). The Detail view manages on-canvas gestures (brushing, spot healing, cropping, and grading) via coordinate mapping (`CanvasMap`), while side panels handle parameters, metadata inspectors, and library management trees [crates/ui-egui/src/panels/detail.rs:18-93](), [crates/ui-egui/src/panels/right.rs:1-46]().

For details, see [Panels & Views](#4.3).

Sources: [crates/ui-egui/src/state.rs:1-44](), [crates/ui-egui/src/panels/detail.rs:1-93](), [crates/ui-egui/src/panels/right.rs:1-46]()

---

## 4.4 UI Renderer & Texture Management

Image rendering and preview presentation rely on a priority queue, renderer slots, and stage caches (`StageCache`) to manage high-resolution texture uploads efficiently [crates/ui-egui/src/lib.rs:131](). For WebAssembly targets, `RenderOffload` coordinates background workers, while offscreen CPU rendering (`HeadlessView`) facilitates testing and background frame captures without an active GPU window compositor [crates/ui-egui/src/headless.rs:1-103]().

For details, see [UI Renderer & Texture Management](#4.4).

Sources: [crates/ui-egui/src/lib.rs:131](), [crates/ui-egui/src/headless.rs:1-103]()

---

```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        App["LightcraftApp"] --> Logic["LightcraftApp::logic"]
        App --> Ui["LightcraftApp::ui"]
        Logic --> Control["control channel"]
        Logic --> Persistence["pending catalog saves"]
        Ui --> RightPanel["panels::right::show"]
        Ui --> DetailView["panels::detail::show"]
        DetailView --> Canvas["CanvasMap"]
    end
```

Sources: [crates/ui-egui/src/lib.rs:110-160](), [crates/ui-egui/src/panels/detail.rs:70-93](), [crates/ui-egui/src/panels/right.rs:14-46]()

---

# Page: LightcraftApp, State & Services

# LightcraftApp, State & Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [apps/lightcraft-web/src/web.rs](apps/lightcraft-web/src/web.rs)
- [apps/lightcraft/src/main.rs](apps/lightcraft/src/main.rs)
- [assets/ATTRIBUTION.md](assets/ATTRIBUTION.md)
- [assets/fonts/BIZUDMincho-Regular.ttf](assets/fonts/BIZUDMincho-Regular.ttf)
- [assets/fonts/OFL-BIZUDMincho.txt](assets/fonts/OFL-BIZUDMincho.txt)
- [crates/ui-egui/src/headless.rs](crates/ui-egui/src/headless.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/panels/detail.rs](crates/ui-egui/src/panels/detail.rs)
- [crates/ui-egui/src/panels/right.rs](crates/ui-egui/src/panels/right.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)

</details>



This page covers the core architecture of LightCraft's egui-based frontend (`lightcraft-ui-egui`). It details the main application controller [`LightcraftApp`](crates/ui-egui/src/lib.rs), platform abstraction via service injection, UI and app-level state management, the styling system (theme tokens and procedural vector icons), and custom widget automation registries.

---

## 1. LightcraftApp Lifecycle & Update Loop

The `LightcraftApp` struct serves as the primary controller for the egui frontend [crates/ui-egui/src/lib.rs:124-161](). It bridges raw window events, input polling, background rendering queues, and control channel commands directly into the underlying engine [`Session`](crates/ui-egui/src/lib.rs:49).

The host environment (whether desktop eframe, web WASM runner, or headless test harness) repeatedly invokes two primary methods per frame:
1. `logic(&mut self, ctx: &egui::Context)`: Pre-layout phase handling command queues, control protocol requests, shortcut triggers, render polling, and pending library persistence [crates/ui-egui/src/lib.rs:114-116].
2. `ui(&mut self, ui: &mut egui::Ui)`: Immediate-mode layout and painting phase drawing the top bar, tool strips, active view (grid/loupe/compare), side panels, and bottom bar.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Host["eframe / web.rs / Headless"] -->|Calls per frame| Logic["LightcraftApp::logic(ctx)"]
    Logic -->|Processes| Ctrl["Control Channel Rx"]
    Logic -->|Updates| Sess["Session::execute()"]
    Host -->|Calls per frame| Ui["LightcraftApp::ui(ui)"]
    Ui -->|Renders| TopBar["Top Bar & Menus"]
    Ui -->|Renders| Views["Grid / Detail / Compare"]
    Ui -->|Renders| Panels["Left / Right Inspectors"]
    Ui -->|Renders| Bottom["Filmstrip & Status"]
    end
```
*Sources: [crates/ui-egui/src/lib.rs:110-161](), [apps/lightcraft/src/main.rs:49-63](), [crates/ui-egui/src/headless.rs:149-170]()*

---

## 2. Platform Services Injection (`Services`)

To keep the `lightcraft-ui-egui` crate platform-agnostic and free of direct desktop/web system dependencies, host capabilities are injected via the `Services` struct [crates/ui-egui/src/lib.rs:74-108](). 

Depending on whether LightCraft runs as a desktop binary (`apps/lightcraft`) or inside a browser (`apps/lightcraft-web`), different function pointers and closures are bound to handle file open/save dialogs, system shell reveals, and browser storage backups.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    App["LightcraftApp"] -->|Uses| Svc["Services struct"]
    Svc -->|pick_files| DesktopFilePicker["Desktop Dialogs / Browser HTML Input"]
    Svc -->|write_shared| DesktopWriter["Background Rayon / Threadpool Writer"]
    Svc -->|reveal| DesktopReveal["Finder / Explorer / XDG Open"]
    Svc -->|backup_library| WebStorage["Browser OPFS / IndexedDB Backup"]
    end
```
*Sources: [crates/ui-egui/src/lib.rs:74-108](), [apps/lightcraft-web/src/web.rs:167-171]()*

| Service Field | Type | Role |
| :--- | :--- | :--- |
| `pick_files` | `Option<PickFiles>` | Opens a native or browser file picker for raw/raster images [crates/ui-egui/src/lib.rs:55,78]. |
| `write_shared` | `Option<SharedWrite>` | Thread-safe writer closure enabling asynchronous background exports [crates/ui-egui/src/lib.rs:60,91]. |
| `reveal` | `Option<RevealFn>` | Reveals a file in the host system file manager (Finder/Explorer) [crates/ui-egui/src/lib.rs:64,95]. |
| `backup_library` | `Option<HostAction>` | Packs and exports browser storage state or library bundles (web vs desktop) [crates/ui-egui/src/lib.rs:70,102]. |

*Sources: [crates/ui-egui/src/lib.rs:55-108]*

---

## 3. State Management (`UiState`, `AppSettings`, Dialogs)

State in LightCraft is segregated into transient view properties, persistent user interface settings, and library-specific data.

### `AppSettings` vs `UiState`
- **`AppSettings`**: Global user preferences saved in the application config folder (`ui.json`, under the `settings` key). This includes fields like `gpu`, `preview_edge`, `external_editor`, `memory_mb`, and `startup_view` [crates/ui-egui/src/state.rs:128-153]().
- **`UiState`**: View-specific operational flags including active tool selections, panel dimensions (`RIGHT_WIDTH`, `LEFT_WIDTH`), zoom levels, and layout modes (`ViewMode`, `RightPanel`, `BeforeAfter`, `CropOverlay`) [crates/ui-egui/src/state.rs:5-82,180-208]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Config["ui.json on Disk"] -->|Deserializes into| Settings["AppSettings"]
    Config -->|Deserializes into| UIState["UiState"]
    UIState -->|Controls| View["ViewMode (PhotoGrid / Detail / Compare)"]
    UIState -->|Controls| Panel["RightPanel (Edit / Crop / Masking / Info)"]
    end
```
*Sources: [crates/ui-egui/src/state.rs:5-208]()*

---

## 4. Theme, Typography & Vector Icons

### Theme Tokens (`Tokens`)
UI aesthetics are centralized through the `Tokens` struct [crates/ui-egui/src/theme.rs:10-53](). Inspired by professional dark-mode photo editing interfaces, all chrome panels, canvases, cell selections, track backgrounds, and accent highlights use strict color definitions.

### Typography (`install_fonts`)
LightCraft bundles specific open-source fonts to guarantee consistent cross-platform rendering without relying on Adobe-derived font assets [assets/ATTRIBUTION.md:27-28]().
- **Inter**: Primary proportional font for UI text and semibold headers (`assets/fonts/Inter-Regular.ttf`, `assets/fonts/Inter-SemiBold.ttf`) [crates/ui-egui/src/theme.rs:111-112]().
- **BIZ UDPGothic**: Fallback font for Japanese localization support (`assets/fonts/BIZUDPGothic-Regular.ttf`) [crates/ui-egui/src/theme.rs:113]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    FontInit["install_fonts(ctx)"] -->|Loads Bytes| Inter["Inter Regular & SemiBold"]
    FontInit -->|Loads Bytes| Biz["BIZ UDPGothic Regular & Bold"]
    FontInit -->|Inserts into| FontDefs["egui::FontDefinitions"]
    FontDefs -->|Applies via| GlobalStyle["egui::Context::set_fonts"]
    end
```
*Sources: [crates/ui-egui/src/theme.rs:109-124]()*

### Procedural Vector Icons (`Icon`)
To avoid external asset loading bottlenecks and scale cleanly at any DPI scaling factor, UI icons are drawn programmatically using a custom `Pen` structure across a 20×20 design coordinate grid [crates/ui-egui/src/icons.rs:1-81]().

---

## 5. Widgets, Automation Registry & Localization

### Automation Registry (`Registry`)
Every interactive widget in LightCraft registers its screen rectangle and automation identifier via `register(ctx, id, rect)` [crates/ui-egui/src/widgets.rs:17-20](). This registry powers the JSON-lines control protocol (`ui.inspect`, `clickWidget`), allowing headless test harness scripts and external automation clients to inspect UI layout hierarchies and synthesize precise pointer interactions [crates/ui-egui/src/lib.rs:14-16].

### Localization (`i18n`)
User-facing strings pass through the `i18n::tr()` translation lookup helper, supporting multilingual environments with language configurations stored within `UiState` [crates/ui-egui/src/state.rs:203-204]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    WidgetCode["slider() / text_button()"] -->|Calls| Register["widgets::register(ctx, id, rect)"]
    Register -->|Appends to| RegStore["Temporary Registry Data"]
    RegStore -->|Queried by| ControlServer["Control Protocol (ui.inspect)"]
    ControlServer -->|Simulates clicks on| Headless["Headless UI Test Driver"]
    end
```
*Sources: [crates/ui-egui/src/widgets.rs:17-24](), [crates/ui-egui/src/headless.rs:105-170]()*

*Sources: [crates/ui-egui/src/widgets.rs:1-24](), [crates/ui-egui/src/headless.rs:105-170]()*

---

# Page: Menus, Shortcuts & UI Commands

# Menus, Shortcuts & UI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/lightcraft/src/native_menu.rs](apps/lightcraft/src/native_menu.rs)
- [crates/ui-egui/src/links.rs](crates/ui-egui/src/links.rs)
- [crates/ui-egui/src/menubar.rs](crates/ui-egui/src/menubar.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/dialogs.rs](crates/ui-egui/src/panels/dialogs.rs)
- [crates/ui-egui/src/panels/grid.rs](crates/ui-egui/src/panels/grid.rs)
- [crates/ui-egui/src/panels/topbar.rs](crates/ui-egui/src/panels/topbar.rs)
- [docs/parity.md](docs/parity.md)

</details>



This page details how LightCraft manages its user interface commands, including menu structures, keyboard shortcuts, and their execution. It covers the `UI_COMMANDS` registry, the `run_ui_command` and `ui_enabled` mechanisms, the construction of the menubar tree, the integration with native menu bars (specifically macOS), and the handling of keyboard shortcuts.

## UI Command Registry

LightCraft defines a comprehensive set of UI-level commands that control various aspects of the application, such as views, panels, zoom levels, tools, and dialogs. These commands are registered in the `UI_COMMANDS` constant, which is an array of `UiCommand` tuples. Each `UiCommand` consists of an `id`, a `label`, an optional `shortcut` string, and a `menu path` [crates/ui-egui/src/menus.rs:10-12]().

The `UI_COMMANDS` array serves as the central registry for all UI actions that can be triggered by user interaction, whether through menus, keyboard shortcuts, or the control channel.

```rust
pub type UiCommand = (&'static str, &'static str, Option<&'static str>, &'static str);

pub const UI_COMMANDS: &[UiCommand] = &[
    ("app.language.english", "English", None, "Edit>Language"),
    ("app.language.japanese", "日本語", None, "Edit>Language"),
    ("view.photoGrid", "Photo Grid", None, "View"),
    // ... many more commands
];
```
Sources: [crates/ui-egui/src/menus.rs:10-14]()

### Command Structure

Each `UiCommand` entry provides:
*   `id`: A unique string identifier for the command (e.g., `"view.photoGrid"`) [crates/ui-egui/src/menus.rs:13]().
*   `label`: The display text for the command in menus (e.g., `"Photo Grid"`) [crates/ui-egui/src/menus.rs:13]().
*   `shortcut`: An optional string representing the default keyboard shortcut (e.g., `"G"`, `"Cmd+Shift+L"`) [crates/ui-egui/src/menus.rs:19-20]().
*   `menu path`: A string indicating where the command should appear in the menu hierarchy (e.g., `"View"`, `"Edit>Language"`) [crates/ui-egui/src/menus.rs:14-15]().

## Running UI Commands and Enablement

UI commands are executed through the `LightcraftApp::run` method, which dispatches the command based on its `id` and any associated parameters [crates/ui-egui/src/panels/topbar.rs:29-30](). The `run` method handles both UI-specific commands and engine commands.

The enablement state of UI commands (whether they are active or greyed out) is dynamically determined. For engine commands, this is managed by enablement predicates defined in their `CommandSpec` [2.1. Session and CommandSpec Registry](). For UI-specific commands, the enablement logic resides within the `LightcraftApp`'s UI logic.

### Data Flow for UI Command Execution

The following diagram illustrates the flow of a UI command from user interaction to execution.

```mermaid
graph TD
    A[User Interaction: Menu Click / Shortcut] --> B{LightcraftApp::run(command_id, params)};
    B --> C{Is command_id a UI-specific command?};
    C -- Yes --> D[Execute UI-specific logic in LightcraftApp];
    C -- No --> E[Map command_id to Engine Command];
    E --> F[Session::execute(engine_command_id, params)];
    F --> G[Engine Command Logic];
    G --> H[Update UI State / Catalog];
    D --> H;
    H --> I[UI Rerender];
```
Title: UI Command Execution Flow
Sources: [crates/ui-egui/src/panels/topbar.rs:29-30]()

## Menubar Tree Construction

The menu bar structure is generated dynamically from the `UI_COMMANDS` registry and engine command specifications. This ensures that all menu surfaces (native macOS menu bar, in-window menu bar, and control channel) are driven by a single, consistent model [crates/ui-egui/src/menubar.rs:1-8]().

The `menubar` module defines the `MenuNode` enum, which represents either an `Item` (a command), a `Separator`, or a `Submenu` [crates/ui-egui/src/menubar.rs:17-37]().

```rust
#[derive(Clone, Debug, PartialEq, Serialize)]
#[serde(tag = "kind", rename_all = "camelCase")]
pub enum MenuNode {
    Item {
        id: String,
        params: Value,
        label: String,
        shortcut: Option<String>,
        enabled: bool,
        checked: Option<bool>,
    },
    Separator,
    Submenu {
        label: String,
        children: Vec<MenuNode>,
    },
}
```
Sources: [crates/ui-egui/src/menubar.rs:17-37]()

The `MENUS` constant defines the top-level menu categories (e.g., "File", "Edit", "View") [crates/ui-egui/src/menubar.rs:55](). The `LAYOUT` constant specifies the order and grouping of commands within each menu, including separators and submenu placeholders (e.g., `@Import from Device`) [crates/ui-egui/src/menubar.rs:61-214](). Commands not explicitly listed in `LAYOUT` are appended at the end of their respective menus [crates/ui-egui/src/menubar.rs:59-60]().

The `menu_bar` function in `crates/ui-egui/src/menubar.rs` is responsible for constructing the complete menu tree by iterating through the `MENUS` and `LAYOUT` definitions, resolving command details (labels, shortcuts, enablement, checked state) from `UI_COMMANDS` and the `LightcraftApp`'s current state.

### Menu Bar Generation Process

```mermaid
graph TD
    A[UI_COMMANDS Registry] --> B[Engine Command Specs];
    B --> C[LightcraftApp State];
    C --> D[menubar::menu_bar function];
    D --> E[Iterate MENUS (File, Edit, View, ...)];
    E --> F[Apply LAYOUT for each menu];
    F --> G{Resolve Command Details: Label, Shortcut, Enabled, Checked};
    G --> H[Construct MenuNode::Item];
    F --> I[Handle "---" for MenuNode::Separator];
    F --> J[Handle "@Submenu" for MenuNode::Submenu];
    J --> F;
    H --> K[Add to Menu Tree];
    I --> K;
    K --> L[Complete Menu Bar Tree (Vec<(String, Vec<MenuNode>)>)];
```
Title: Menu Bar Tree Construction
Sources: [crates/ui-egui/src/menus.rs:13](), [crates/ui-egui/src/menubar.rs:1-8](), [crates/ui-egui/src/menubar.rs:17-37](), [crates/ui-egui/src/menubar.rs:55](), [crates/ui-egui/src/menubar.rs:61-214]()

## Native Menu Bar (macOS)

On macOS, LightCraft utilizes a native menu bar for a more integrated user experience. This is implemented using the `muda` crate, which provides Rust bindings for AppKit's menu functionalities [apps/lightcraft/src/native_menu.rs:1-2]().

The `NativeMenu` struct manages the native menu bar. It builds the menu from the same `MenuNode` model generated by `lightcraft_ui_egui::menubar` [apps/lightcraft/src/native_menu.rs:16]().

Key aspects of the native menu bar implementation:
*   **Installation**: The `NativeMenu::install` function builds and installs the menu bar after the application launches [apps/lightcraft/src/native_menu.rs:192-193]().
*   **Synchronization**: The native menu bar is kept in sync with the application's state. Changes in command enablement, checked state, or labels trigger updates to the native menu items. The `structure_of` function generates a string representation of the menu structure to detect changes and rebuild the menu if necessary [apps/lightcraft/src/native_menu.rs:51-53](), [apps/lightcraft/src/native_menu.rs:154-179]().
*   **Keyboard Shortcuts**: Native keyboard shortcuts are handled by `muda` before egui sees them. To prevent double-firing, shortcuts installed natively are listed in `LightcraftApp::native_shortcuts` and skipped by egui's handler [apps/lightcraft/src/native_menu.rs:6-9]().
*   **Contextual Shortcuts**: Some shortcuts (e.g., `X`, `Delete`) are contextual and are left to the egui handler, which can interpret them based on the current UI context (e.g., rejecting a photo vs. deleting a mask) [apps/lightcraft/src/native_menu.rs:26-27]().
*   **Text Field Interaction**: When a text field has focus, certain accelerators (those without `Cmd` or `Ctrl`, and standard text-editing shortcuts like `Cmd+A/C/V/X/Z`) are temporarily disabled in the native menu to allow normal typing and text editing [apps/lightcraft/src/native_menu.rs:8-10](), [apps/lightcraft/src/native_menu.rs:28-29](), [apps/lightcraft/src/native_menu.rs:144-147]().

## Keyboard Shortcuts

Keyboard shortcuts are defined within the `UI_COMMANDS` registry [crates/ui-egui/src/menus.rs:13](). The `shortcut` field of a `UiCommand` specifies the key combination (e.g., `"Cmd+0"`, `"Shift+G"`) [crates/ui-egui/src/menus.rs:37-38]().

LightCraft aims for Lightroom parity in its keyboard shortcuts, as tracked in `docs/parity.md` [docs/parity.md:77-81](). The `docs/parity.md` document also lists deliberate differences and still-missing/broken shortcuts [docs/parity.md:87-102]().

The `accelerator` function in `apps/lightcraft/src/native_menu.rs` converts the shortcut string into a `muda::accelerator::Accelerator` for native menu integration [apps/lightcraft/src/native_menu.rs:57-142]().

### Shortcut Conflict Resolution

The `docs/parity.md` file mentions `no_conflicting_bindings` (in `crates/ui-egui/src/shortcuts.rs`) which fails if one key fires two actions [docs/parity.md:81-82](). This mechanism ensures that each keyboard shortcut maps to a unique action.

## UI Links

LightCraft includes various links to community resources, documentation, and feedback channels. These links are defined in `crates/ui-egui/src/links.rs` [crates/ui-egui/src/links.rs:1-28]().

The `LINKS` constant is an array of tuples, each containing a UI command ID, a menu label, and the corresponding URL [crates/ui-egui/src/links.rs:18]().

```rust
pub const LINKS: &[(&str, &str, &str)] = &[
    ("app.help", "LightCraft Help", HELP),
    ("app.discord", "Join the ArtCraft Discord…", DISCORD),
    ("app.website", "LightCraft Website", APP_PAGE),
    ("app.github", "LightCraft on GitHub", GITHUB),
    ("app.artcraft", "ArtCraft Website", WEBSITE),
    ("app.feedback", "Send Feedback…", FEEDBACK),
];
```
Sources: [crates/ui-egui/src/links.rs:18-25]()

The `url_of` function retrieves the URL for a given command ID [crates/ui-egui/src/links.rs:31-32](), and the `open` function uses the host's `open_url` service to open the URL in the user's browser [crates/ui-egui/src/links.rs:35-39](). These links are typically found in the "Help" menu and "About" dialog [crates/ui-egui/src/links.rs:1-2]().

Sources:
*   [apps/lightcraft/src/native_menu.rs:1-193]()
*   [crates/ui-egui/src/links.rs:1-40]()
*   [crates/ui-egui/src/menus.rs:1-114]()
*   [crates/ui-egui/src/menubar.rs:1-223]()
*   [crates/ui-egui/src/panels/dialogs.rs:1-134]()
*   [crates/ui-egui/src/panels/grid.rs:1-166]()
*   [crates/ui-egui/src/panels/topbar.rs:1-135]()
*   [docs/parity.md:1-102]()

---

# Page: Panels & Views

# Panels & Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/catalog/src/query.rs](crates/catalog/src/query.rs)
- [crates/catalog/src/tests.rs](crates/catalog/src/tests.rs)
- [crates/engine/src/cmd/curves.rs](crates/engine/src/cmd/curves.rs)
- [crates/engine/src/cmd/develop.rs](crates/engine/src/cmd/develop.rs)
- [crates/engine/src/cmd/prefs.rs](crates/engine/src/cmd/prefs.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_library.rs](crates/engine/src/tests_library.rs)
- [crates/engine/src/tests_prefs.rs](crates/engine/src/tests_prefs.rs)
- [crates/ui-egui/src/menubar.rs](crates/ui-egui/src/menubar.rs)
- [crates/ui-egui/src/panels/bottombar.rs](crates/ui-egui/src/panels/bottombar.rs)
- [crates/ui-egui/src/panels/compare.rs](crates/ui-egui/src/panels/compare.rs)
- [crates/ui-egui/src/panels/dialogs.rs](crates/ui-egui/src/panels/dialogs.rs)
- [crates/ui-egui/src/panels/edit.rs](crates/ui-egui/src/panels/edit.rs)
- [crates/ui-egui/src/panels/filterbar.rs](crates/ui-egui/src/panels/filterbar.rs)
- [crates/ui-egui/src/panels/grid.rs](crates/ui-egui/src/panels/grid.rs)
- [crates/ui-egui/src/panels/left.rs](crates/ui-egui/src/panels/left.rs)
- [crates/ui-egui/src/panels/library_problem.rs](crates/ui-egui/src/panels/library_problem.rs)
- [crates/ui-egui/src/panels/presets.rs](crates/ui-egui/src/panels/presets.rs)
- [crates/ui-egui/src/panels/profiles.rs](crates/ui-egui/src/panels/profiles.rs)
- [crates/ui-egui/src/panels/settings.rs](crates/ui-egui/src/panels/settings.rs)
- [crates/ui-egui/src/tests_curve.rs](crates/ui-egui/src/tests_curve.rs)
- [crates/ui-egui/src/tests_library_problem.rs](crates/ui-egui/src/tests_library_problem.rs)

</details>



### Purpose & Scope
This page documents the user interface panels, view modes, and layout architecture implemented in the `ui-egui` crate (`crates/ui-egui/`). It covers the virtualized grid rendering engines, left navigation and album trees, filter bars, right-hand inspector tabs (including develop control panels), the bottom bar with rating/flag pills, and interactive modal dialogs.

---

## 1. View Modes & Grid Architecture

The user interface supports multiple primary viewing modalities managed via the `ViewMode` enum: Photo Grid, Square Grid, Detail (Loupe), Compare, and Survey [crates/ui-egui/src/state.rs:1-25] [crates/ui-egui/src/panels/bottombar.rs:23-33]. View switching and command execution are dispatched through the central `LightcraftApp` and run command registry.

The Photo Grid and Square Grid render virtualized justified rows (`crates/ui-egui/src/panels/grid.rs:1-47`). To maintain high frame rates over large catalogs, the grid utilizes `GridCache`, which stores layout computations, date runs, and stack indexes keyed against the active session's visible-list generation (`lightcraft_engine::Session::visible_shared`) [crates/ui-egui/src/panels/grid.rs:61-111]. Only cells intersecting the current viewport are evaluated and request thumbnail generation [crates/ui-egui/src/panels/grid.rs:1-2].

```mermaid
graph TD
    subcode["Code Entity Space: Grid Architecture"]
        Session["lightcraft_engine::Session"] -->|visible_shared()| VisibleList["&[PhotoId] & Generation"]
        VisibleList --> GridCache["crate::panels::grid::GridCache"]
        GridCache --> Runs["runs() -> Arc<Vec<DateRun>>"]
        GridCache --> Stacks["stacks() -> Arc<StackIndex>"]
        GridCache --> Layout["layout -> Arc<GridLayout>"]
        Layout --> ShowGrid["crate::panels::grid::show()"]
        ShowGrid --> VCells["Virtualized Cell Renderer"]
    end
```
*Sources: `crates/ui-egui/src/panels/grid.rs:1-111`, `crates/ui-egui/src/panels/grid.rs:136-162`*

---

## 2. Left Navigator & Filter Bar

The left navigator panel ("My Photos") controls library source selection, album hierarchies, and date-based group browsing [crates/ui-egui/src/panels/left.rs:1-57]. 

The layout renders top-level library filters (All Photos, Recently Added, Picks, Missing Photos) mapped to `LibrarySource` variants [crates/ui-egui/src/panels/left.rs:68-85]. Below sources, an interactive album tree supports folder hierarchies, smart album rulesets, and context popup menus for folder/album creation [crates/ui-egui/src/panels/left.rs:87-116]. The lower section groups photos hierarchically by capture date (Year → Month → Day) [crates/ui-egui/src/panels/left.rs:118-130].

The filter bar (`crates/ui-egui/src/panels/filterbar.rs`) interacts with `Filter` and `Sort` structures defined in catalog queries (`crates/catalog/src/query.rs:17-61`), parsing tokens such as `rating:3`, `flag:pick`, `iso:>800`, or free-text substrings matching camera metadata, file names, and hierarchical keywords [crates/catalog/src/query.rs:90-126].

```mermaid
graph TD
    subcode["Code Entity Space: Left Navigator & Filters"]
        LeftPanel["crate::panels::left::show()"] --> Sources["LibrarySource::All / Picks / Missing"]
        LeftPanel --> Albums["albums_tree() -> Vec<Album>"]
        LeftPanel --> Dates["date_groups() -> Vec<DateGroup>"]
        FilterBar["crate::panels::filterbar::show()"] --> FilterModel["lightcraft_catalog::Filter"]
        FilterModel --> TokenMatch["token_matches(&Photo, &str)"]
        FilterModel --> CatalogQuery["Catalog::query(&Filter, &Sort)"]
    end
```
*Sources: `crates/ui-egui/src/panels/left.rs:58-130`, `crates/catalog/src/query.rs:17-126`*

---

## 3. Right Inspector Tabs & Edit Panels

The right inspector panel houses develop controls, metadata, keywords, and version stacks. The Edit panel (`crates/ui-egui/src/panels/edit.rs`) dynamically builds sections (Light, Color, Effects, Detail, Optics) directly from engine control specifications (`lightcraft_develop::ControlSpec`) [crates/ui-egui/src/panels/edit.rs:1-37].

Slider adjustments use transaction hooks to support undo/redo grouping: interactions begin with `develop.beginInteraction`, stream live parameter updates via `develop.set`, and commit upon release via `develop.endInteraction` [crates/ui-egui/src/panels/edit.rs:18-35]. Profile management, black-and-white treatment toggles, and automatic tone adjustment bindings operate through the same command pipeline [crates/ui-egui/src/panels/edit.rs:100-151].

---

## 4. Bottom Bar, Rating Pill & Notices

The bottom bar (`crates/ui-egui/src/panels/bottombar.rs`) spans the base of the application window, hosting view mode switchers, sort menus, central rating/flag pills, copy/paste edit settings, and zoom controls [crates/ui-egui/src/panels/bottombar.rs:1-46].

The central pill contains interactive star rating widgets and flag indicators (Pick, Reject, None) bound to `photo.rate` and `photo.flag` commands [crates/ui-egui/src/panels/bottombar.rs:55-96]. Adjacent copy/paste edit buttons reflect clipboard availability (`app.session.clipboard`) and trigger parameter sync routines [crates/ui-egui/src/panels/bottombar.rs:98-127].

Modal dialogs and notifications (such as rename previews and settings configurations) are managed via `LightcraftApp::ui.dialog` and rendered with a backdrop dimming layer [crates/ui-egui/src/panels/dialogs.rs:17-68]. Background worker threads execute disk-blocking checks (such as `plan_rename_photos`) asynchronously to prevent frame stuttering [crates/ui-egui/src/panels/dialogs.rs:17-55].

```mermaid
sequenceDiagram
    participant User
    participant BottomBar as crates::panels::bottombar
    participant Session as lightcraft_engine::Session
    participant Catalog as lightcraft_catalog::Catalog

    User->>BottomBar: Click Star Rating / Flag
    BottomBar->>Session: execute("photo.rate" / "photo.flag", params)
    Session->>Catalog: apply(Op::SetRating / Op::SetFlag)
    Catalog-->>Session: Return Inverse Op
    Session-->>BottomBar: UI Repaint Triggered
    BottomBar->>User: Updated UI State Reflected
```
*Sources: `crates/ui-egui/src/panels/bottombar.rs:55-127`, `crates/ui-egui/src/panels/dialogs.rs:17-55`*

---

# Page: UI Renderer & Texture Management

# UI Renderer & Texture Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/engine/examples/render_bench.rs](crates/engine/examples/render_bench.rs)
- [crates/ui-egui/examples/grid_bench.rs](crates/ui-egui/examples/grid_bench.rs)
- [crates/ui-egui/src/render.rs](crates/ui-egui/src/render.rs)
- [crates/ui-egui/src/softpaint.rs](crates/ui-egui/src/softpaint.rs)
- [crates/ui-egui/src/tests_grid.rs](crates/ui-egui/src/tests_grid.rs)

</details>



The purpose and scope of this page cover the technical architecture of the UI rendering engine in LightCraft (`lightcraft-ui-egui`). This subsystem coordinates asynchronous background render jobs, manages texture slots, handles priority queues, executes variant LRU caching, implements WebAssembly background offloading via web workers, maintains stage caches for interactive slider manipulation, handles idle buffer trimming, and provides a pure CPU rasterizer (`softpaint`) for headless egui rendering and automated testing.

---

## 1. Renderer Slots and Texture Representation

The UI maintains a set of distinct visual targets called *slots* via the `Slot` enum, which differentiates between grid thumbnails, quick stand-ins, active loupe renders, before/after states, comparisons, background prefetches, variants, hover looks, and import dialog items. Each texture is wrapped in a `Tex` struct holding metadata like rendering time, pixel dimensions, histograms, and optional CPU pixel buffers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Grid Thumbnail"]
        B["Active Loupe View"]
        C["Variant Browser Lookup"]
    end
    subgraph "Code Entity Space"
        D["Slot::Thumb(PhotoId)"]
        E["Slot::Main"]
        F["Slot::Variant(u64)"]
    end
    A --> D
    B --> E
    C --> F

    classDef default stroke:#000,fill:#fff,color:#000;
```

*Figure 1: Mapping natural language UI concepts to `Slot` variants.*

- **Slot Definitions**: Defined in `crates/ui-egui/src/render.rs` [crates/ui-egui/src/render.rs:27-50]().
- **Texture Containers**: `Tex` struct tracks texture handles, photos, metrics, quick source tags, and optional CPU pixel copies [crates/ui-egui/src/render.rs:52-63]().

Sources: `crates/ui-egui/src/render.rs`

---

## 2. Priority Queues, Deduplication & Variant LRU

The `Renderer` structure maintains pending job mappings, priority queues, completion statistics, stage cache references, and LRU tracking for preset/profile variants. Jobs are deduplicated per slot so that a newer request overrides an older queued request. Priorities rank the loupe and on-screen thumbnails above background prefetch operations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        G["Priority Queue Manager"]
        H["Variant LRU Cache"]
    end
    subgraph "Code Entity Space"
        I["Renderer::pool"]
        J["VARIANT_TEXTURES"]
    end
    G --> I
    H --> J

    classDef default stroke:#000,fill:#fff,color:#000;
```

*Figure 2: Priority execution and LRU cache mapping to code structures.*

- **Renderer Structure**: Manages the underlying `JobPool`, queues, sequence numbers, and pending task maps [crates/ui-egui/src/render.rs:87-121]().
- **Variant LRU Limits**: Bounded by `VARIANT_TEXTURES` set to 96 items [crates/ui-egui/src/render.rs:83-85]().

Sources: `crates/ui-egui/src/render.rs`

---

## 3. WebAssembly Render Offload (`RenderOffload`)

When targeting WebAssembly (`wasm32`), rendering work cannot block the main browser UI thread. LightCraft offloads compute tasks to Web Workers using the `RenderOffload` trait, which allows the main renderer to push tasks and harvest results asynchronously per frame.

```mermaid
graph TD
    subgraph "Natural Language Space"
        K["Background Worker Bridge"]
        L["Job Submission"]
        M["Result Collection"]
    end
    subgraph "Code Entity Space"
        N["RenderOffload"]
        O["RenderOffload::try_start"]
        P["RenderOffload::finished"]
    end
    K --> N
    L --> O
    M --> P

    classDef default stroke:#000,fill:#fff,color:#000;
```

*Figure 3: WebAssembly Offload architecture mapping.*

- **Offload Trait**: Declared as `RenderOffload` with `try_start` and `finished` methods [crates/ui-egui/src/render.rs:68-73]().
- **Integration**: Attached to the `Renderer` via `Renderer::set_offload` [crates/ui-egui/src/render.rs:155-157]().

Sources: `crates/ui-egui/src/render.rs`

---

## 4. Stage Cache & Incremental Renders

To achieve real-time feedback during adjustment slider drags, the UI renderer stores per-view intermediate rendering states via `StageCache`. This ensures that slider changes avoid full re-decoding when upstream pipeline stages remain invariant.

- **Stage Cache Storage**: Maintained inside `Renderer::stages` mapping slots to `Arc<StageCache>` [crates/ui-egui/src/render.rs:103-103]().
- **Pipeline Integration**: Interacts with engine render jobs defined in `lightcraft_engine::media::RenderJob` [crates/ui-egui/src/render.rs:20-22]().

Sources: `crates/ui-egui/src/render.rs`

---

## 5. Idle Trim Management

On native platforms, when the application remains idle without pending render operations for a specified duration (`IDLE_TRIM`), the GPU rendering subsystem frees recycled memory buffers to minimize the idle memory footprint.

- **Idle Tracking**: `Renderer::idle` records the timestamp and trim status [crates/ui-egui/src/render.rs:119-121]().
- **Timeout Window**: Configured using `IDLE_TRIM` set to 3 seconds [crates/ui-egui/src/render.rs:124-126]().

Sources: `crates/ui-egui/src/render.rs`

---

## 6. Softpaint CPU Rasterization (`softpaint.rs`)

The `softpaint` module provides a pure CPU rasterizer for egui primitive outputs, enabling headless UI screenshot capture, automated testing, and CI runs without requiring a physical display or GPU hardware context.

```mermaid
graph TD
    Q["TexturesDelta"] --> R["TextureStore::apply"]
    R --> S["TextureSource::texture"]
    S --> T["softpaint::paint"]
    T --> U["Parallel Band Rasterizer"]
    U --> V["ColorImage Output"]

    classDef default stroke:#000,fill:#fff,color:#000;
```

*Figure 4: Softpaint rasterization data flow.*

- **Texture Management**: `TextureStore` processes `TexturesDelta` updates and handles deferred texture freeing [crates/ui-egui/src/softpaint.rs:43-94]().
- **Rasterization Pipeline**: `paint` function iterates over clipped primitives, parses vertex coordinates, and dispatches parallel row bands across available CPU threads [crates/ui-egui/src/softpaint.rs:136-177]().

Sources: `crates/ui-egui/src/softpaint.rs`

---

# Page: Automation, Frontends & Platform Hosts

# Automation, Frontends & Platform Hosts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/lightcraft-cli/src/main.rs](apps/lightcraft-cli/src/main.rs)
- [apps/lightcraft-cli/tests/cli.rs](apps/lightcraft-cli/tests/cli.rs)
- [apps/lightcraft-web/src/web.rs](apps/lightcraft-web/src/web.rs)
- [apps/lightcraft/src/main.rs](apps/lightcraft/src/main.rs)
- [crates/gpu/src/backend.rs](crates/gpu/src/backend.rs)
- [crates/mcp/src/headless.rs](crates/mcp/src/headless.rs)
- [crates/mcp/src/tests.rs](crates/mcp/src/tests.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [docs/mcp.md](docs/mcp.md)

</details>



This page provides an overview of LightCraft's deployment surfaces, embedding hosts, and automation interfaces. LightCraft is architected so that the core engine (`lightcraft-engine`) and UI (`lightcraft-ui-egui`) can run natively on the desktop, inside a web browser via WebAssembly, inside a command-line interface, or exposed as an AI agent tool surface via the Model Context Protocol (MCP).

For details, see the child pages:
- [Control Protocol & Headless Harness](#5.1)
- [CLI & MCP Server](#5.2)
- [Web (WASM) Frontend](#5.3)
- [Desktop Host, Memory & Devices](#5.4)

---

## 5.1 Control Protocol & Headless Harness

The control protocol provides a standardized JSON-lines based communication channel for driving LightCraft programmatically or via external test harnesses (`[apps/lightcraft/src/main.rs:14-16]()`). The headless harness allows executing commands, running UI inspection routines, capturing screenshots, and feeding synthetic input events without requiring a physical window or GPU context (`[crates/ui-egui/src/headless.rs:1-27]()`, `[crates/ui-egui/src/lib.rs:140-156]()`).

For complete implementation details, see [Control Protocol & Headless Harness](#5.1).

```mermaid
graph TD
    A["ControlClientRequest"] -->|JSONLines| B["control_server::run_server"]
    B -->|ControlRequest| C["LightcraftApp::logic"]
    C -->|SessionExecute| D["lightcraft_engine::Session"]
    C -->|Screenshot| E["headless::HeadlessView"]

    sub5_1["Sources: apps/lightcraft/src/main.rs:14-16, crates/ui-egui/src/headless.rs:1-27"]
```
Sources: `apps/lightcraft/src/main.rs:14-16`, `crates/ui-egui/src/headless.rs:1-27`, `crates/ui-egui/src/lib.rs:140-156`

---

## 5.2 CLI & MCP Server

The `lightcraft-cli` binary (`[apps/lightcraft-cli/src/main.rs:1-12]()`) acts as the command-line orchestrator for headless batch processing, snapshot rendering, photo merge tasks, and running MCP servers (`[docs/mcp.md:1-15]()`). The MCP server implementation (`[crates/mcp/src/tools.rs:1-4]()`) exposes helper tools (such as import, query, develop, export) and maps the entire engine command registry into callable JSON-RPC 2.0 tools over stdio.

For complete implementation details, see [CLI & MCP Server](#5.2).

```mermaid
graph TD
    F["ModelContextProtocolClient"] -->|StdioJSONRPC| G["lightcraft_mcp::Server"]
    G -->|DispatchTool| H["lightcraft_mcp::Headless"]
    H -->|ExecuteCommand| I["lightcraft_engine::Session"]
    G -->|ConnectMode| J["control_server::Client"]

    sub5_2["Sources: apps/lightcraft-cli/src/main.rs:1-12, crates/mcp/src/tools.rs:1-4"]
```
Sources: `apps/lightcraft-cli/src/main.rs:1-12`, `docs/mcp.md:1-15`, `crates/mcp/src/tools.rs:1-4`

---

## 5.3 Web (WASM) Frontend

The web frontend (`[apps/lightcraft-web/src/web.rs:1-4]()`) boots the egui application inside a browser canvas (`<canvas id="lightcraft_canvas">`), mounting it onto WebAssembly. It manages persistent libraries using the Origin Private File System (OPFS) or IndexedDB fallback layers (`[apps/lightcraft-web/src/web.rs:70-75]()`), dispatches heavy tasks to web workers (`[apps/lightcraft-web/src/workers.rs]`), and serializes exports directly into browser download objects (`[apps/lightcraft-web/src/web.rs:143-165]()`).

For complete implementation details, see [Web (WASM) Frontend](#5.3).

```mermaid
graph TD
    K["BrowserCanvas"] -->|WasmBindgen| L["apps/lightcraft_web::run"]
    L -->|OpfsStore| M["library::LibraryStores"]
    L -->|WorkerPool| N["workers::Workers"]
    L -->|ServicesWire| O["lightcraft_ui_egui::LightcraftApp"]

    sub5_3["Sources: apps/lightcraft-web/src/web.rs:1-75"]
```
Sources: `apps/lightcraft-web/src/web.rs:1-75`

---

## 5.4 Desktop Host, Memory & Devices

The native desktop application host (`[apps/lightcraft/src/main.rs:1-22]()`) configures the `eframe` window, loads and saves persistent user preferences via `PrefsWriter`, installs platform-specific native menu bars (`[apps/lightcraft/src/main.rs:27-28]()`), and checks for GPU initialization crashes using a filesystem marker sentinel (`[apps/lightcraft/src/main.rs:85-101]()`, `[crates/gpu/src/backend.rs:129-161]()`).

For complete implementation details, see [Desktop Host, Memory & Devices](#5.4).

```mermaid
graph TD
    P["MainFn"] -->|ParseCli| Q["apps/lightcraft::App"]
    Q -->|CheckSentinel| R["gpu::backend::take_init_marker"]
    Q -->|TickPrefs| S["PrefsWriter::tick"]
    Q -->|RunEframe| T["lightcraft_ui_egui::LightcraftApp"]

    sub5_4["Sources: apps/lightcraft/src/main.rs:1-101, crates/gpu/src/backend.rs:129-161"]
```
Sources: `apps/lightcraft/src/main.rs:1-101`, `crates/gpu/src/backend.rs:129-161`

---

# Page: Control Protocol & Headless Harness

# Control Protocol & Headless Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/lightcraft/src/control_server.rs](apps/lightcraft/src/control_server.rs)
- [crates/engine/src/cmd/manage.rs](crates/engine/src/cmd/manage.rs)
- [crates/engine/src/rename.rs](crates/engine/src/rename.rs)
- [crates/engine/src/tests_libops.rs](crates/engine/src/tests_libops.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/headless.rs](crates/ui-egui/src/headless.rs)
- [crates/ui-egui/src/panels/detail.rs](crates/ui-egui/src/panels/detail.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/right.rs](crates/ui-egui/src/panels/right.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/whats-new.md](docs/whats-new.md)

</details>



## Purpose & Scope

This page documents the control protocol and headless execution infrastructure of LightCraft. This subsystem exposes a programmatic JSON-lines control channel over a loopback TCP socket, enabling automation, MCP server integration, CLI batch processing, and testing without requiring an interactive window manager or GPU. It covers network transport wiring, request validation rules, inspection payloads, synthetic input injection, and the software-rasterized headless egui rendering harness.

---

## 1. JSON-Lines Control Server & Transport Wiring

The control protocol operates over a TCP loopback connection (`127.0.0.1`), parsing line-delimited JSON objects. Each line represents a single request containing a string `method`, optional `params`, and an optional `id`. The server replies with a JSON object containing `id`, `ok`, and either `result` or `error`.

To prevent cross-origin attacks (such as a malicious web page executing an HTTP `fetch` request targeting the control port), strict input validation is enforced at the network read boundary:
- Lines exceeding `MAX_LINE` (4 MiB) are rejected (`[apps/lightcraft/src/control_server.rs:20-22]()`).
- Concurrent connections are capped at `MAX_CONNECTIONS` (16) (`[apps/lightcraft/src/control_server.rs:23-24]()`).
- Any input line that is not valid UTF-8, fails JSON parsing, is not a JSON object, or lacks a string `method` triggers an immediate error reply and connection termination (`[apps/lightcraft/src/control_server.rs:80-103]()`).

The server is spawned via `control_server::start`, which launches an asynchronous listener thread and returns a channel receiver of `ControlRequest` items consumed by the UI thread (`[apps/lightcraft/src/control_server.rs:26-38]`).

```mermaid
title "Control Server Data Flow"
graph TD
    Client["TCPClient"] -->| "JSON-Lines Request" | AcceptLoop["control_server::accept_loop"]
    AcceptLoop -->| "Bounded Read" | ParseLine["control_server::parse_line"]
    ParseLine -->| "Valid Method" | SendReq["Channel Sender: ControlRequest"]
    ParseLine -->| "Malformed/HTTP Junk" | Reject["Reject & Close Connection"]
    SendReq -->| "UI Thread Poll" | LightcraftApp["LightcraftApp::logic"]
    LightcraftApp -->| "ControlResponse" | Reply["Write Line to Stream"]
```

Sources: `apps/lightcraft/src/control_server.rs:1-157`

---

## 2. Control API Methods & Inspection (`ui.inspect`)

Incoming requests are translated into `ControlRequest` structs containing the method name, parameter JSON value, and a response channel sender (`[crates/ui-egui/src/control.rs:25-36]()`). 

The control protocol provides rich inspection and manipulation commands (`[docs/control-protocol.md:25-48]()`):
- `engine.execute`: Dispatches engine and UI commands through the command pattern architecture.
- `ui.inspect`: Gathers comprehensive application state, including window dimensions, canvas/image bounding rects, active photo ID, current selection, performance counters (`frameMs`, `logicMs`, `updateMs`, `fps`), GPU availability and fallback reasons, cache memory statistics, active tasks, and unsaved changes (`[crates/ui-egui/src/control.rs:68-95]()`).
- `ui.widgets`: Returns bounding boxes for all active UI widgets registered on screen (`[crates/ui-egui/src/control.rs:7]()`).
- `ui.screenshot`: Captures the current framebuffer, supporting both windowed and headless CPU-rendered modes (`[docs/control-protocol.md:44]()`).

Sources: `crates/ui-egui/src/control.rs:1-104`, `docs/control-protocol.md:25-48`

---

## 3. Synthetic Input & Pointer Interaction

Automation agents and test suites drive the UI by injecting synthetic egui events. The control protocol maps high-level commands into low-level pointer, keyboard, and scroll events:
- `ui.clickWidget` and `ui.dragWidget`: Resolve widget bounding rects registered during the previous frame and generate corresponding mouse down, move, and up events (`[crates/ui-egui/src/control.rs:8-9]()`).
- `ui.pointer`: Accepts gestures in normalized image coordinates (used for brush strokes, local mask adjustments, and crop handles) and transforms them into screen coordinates (`[crates/ui-egui/src/control.rs:11-12]()`).
- `ui.key`, `ui.text`, and `ui.scroll`: Inject keyboard strokes, text input sequences, and mouse wheel deltas (`[crates/ui-egui/src/control.rs:13]()`).

Helper functions parse modifier flags (`alt`, `ctrl`, `shift`, `cmd`) and map string representations to `egui::Key` enums (`[crates/ui-egui/src/control.rs:106-128]()`).

Sources: `crates/ui-egui/src/control.rs:106-138`

---

## 4. Headless egui Rendering & Rasterization

The headless rendering harness enables running the LightCraft UI without a physical window, GPU, or window compositor (`[crates/ui-egui/src/headless.rs:1-13]()`). It consists of two main abstractions:

1. `HeadlessView`: Maintains an offscreen `egui::Context` initialized with custom fonts and themes (`[crates/ui-egui/src/headless.rs:32-53]()`). It runs frame logic via `HeadlessView::run`, tessellates primitives, and rasterizes them onto the CPU using the `softpaint` module (`[crates/ui-egui/src/headless.rs:76-102]`, `[crates/ui-egui/src/softpaint.rs]()`).
2. `Headless`: Wraps `LightcraftApp` in a windowless session, driving `logic` and `ui` frame-by-frame at a fixed timestep (`FRAME_DT = 1.0 / 60.0`), intercepting viewport commands such as `ViewportCommand::Screenshot` and `ViewportCommand::Close` (`[crates/ui-egui/src/headless.rs:105-170]()`).

```mermaid
title "Headless Rendering Pipeline"
graph TD
    HeadlessSession["Headless::step"] -->| "Build RawInput" | HeadlessViewRun["HeadlessView::run"]
    HeadlessViewRun -->| "Execute App Logic & UI" | LightcraftAppLogic["LightcraftApp::logic & ui"]
    LightcraftAppLogic -->| "Tessellate Shapes" | Tessellate["egui::Context::tessellate"]
    Tessellate -->| "Primitives & Textures" | SoftPaint["softpaint::paint"]
    SoftPaint -->| "CPU Rasterized ColorImage" | ScreenshotCmd["ViewportAction / PNG Export"]
```

Sources: `crates/ui-egui/src/headless.rs:1-176`

---

## 5. Host Integration & CLI Snapshots

The headless harness powers batch tasks and snapshot generation in the command-line interface (`lightcraft-cli snapshot`). It boots a complete app session, processes script files containing JSON-lines control requests, and dumps rendered results or UI state without initializing graphics drivers (`[docs/control-protocol.md:70-86]()`).

Integration with the control server ensures that whether LightCraft runs as an interactive desktop app or as a headless CLI instance, identical control protocol handlers process requests uniformly.

Sources: `docs/control-protocol.md:70-86`, `crates/ui-egui/src/headless.rs:1-14`

---

# Page: CLI & MCP Server

# CLI & MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/lightcraft-cli/src/main.rs](apps/lightcraft-cli/src/main.rs)
- [apps/lightcraft-cli/tests/cli.rs](apps/lightcraft-cli/tests/cli.rs)
- [crates/gpu/src/backend.rs](crates/gpu/src/backend.rs)
- [crates/mcp/Cargo.toml](crates/mcp/Cargo.toml)
- [crates/mcp/src/backend.rs](crates/mcp/src/backend.rs)
- [crates/mcp/src/base64.rs](crates/mcp/src/base64.rs)
- [crates/mcp/src/headless.rs](crates/mcp/src/headless.rs)
- [crates/mcp/src/lib.rs](crates/mcp/src/lib.rs)
- [crates/mcp/src/server.rs](crates/mcp/src/server.rs)
- [crates/mcp/src/tests.rs](crates/mcp/src/tests.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)
- [docs/mcp.md](docs/mcp.md)

</details>



### Purpose and Scope
This page details the implementation of the `lightcraft-cli` binary (`apps/lightcraft-cli/src/main.rs`) and the `lightcraft-mcp` server library (`crates/mcp`, layer L5). Together, they provide non-interactive automation, headless batch processing, snapshot rendering, and Model Context Protocol (MCP) integration for AI agents and external scripts without requiring a graphical window or GPU context.

Sources: `apps/lightcraft-cli/src/main.rs` [apps/lightcraft-cli/src/main.rs:1-12](), `docs/mcp.md` [docs/mcp.md:1-15]()

---

## 1. CLI Architecture & Command Surface

The command-line interface `lightcraft-cli` is dispatched via `main()` in `apps/lightcraft-cli/src/main.rs` [apps/lightcraft-cli/src/main.rs:105-121](). It supports several subcommands designed for batch operations, headless evaluation, and inter-process communication:

| Subcommand | Description | Code Entry Point / Handler |
|---|---|---|
| `run` | Execute one or more engine commands or control-channel requests sequentially, printing JSON-lines outputs. | `apps/lightcraft-cli/src/main.rs` |
| `mcp` | Start a Model Context Protocol server over stdio (JSON-RPC 2.0). | `crates/mcp/src/server.rs` |
| `render` | Develop a single raw or raster image and export it to a specified format (`.jpg`, `.png`, `.tif`, `.webp`, `.avif`, `.dng`). | `apps/lightcraft-cli/src/main.rs` |
| `snapshot` | Execute the full egui UI headlessly (CPU-rasterized) using control protocol scripts. | `apps/lightcraft-cli/src/main.rs` |
| `merge` | Execute HDR, panorama, or combined multi-shot alignment and blending. | `apps/lightcraft-cli/src/main.rs` |
| `commands` | Dump every registered engine and UI command descriptor in JSON format. | `apps/lightcraft-cli/src/main.rs` |
| `controls` | Dump every develop slider control definition and range. | `apps/lightcraft-cli/src/main.rs` |

### CLI Subcommand Dispatch Flow
```mermaid
graph TD
  subgraph NaturalLanguageSpace["Command-Line Arguments"]
    CLIInput["lightcraft-cli args"]
  end

  subgraph CodeEntitySpace["Dispatch & Handlers"]
    Main["main() apps/lightcraft-cli/src/main.rs"]
    RunCmd["run()"]
    McpCmd["mcp()"]
    RenderCmd["render()"]
    SnapshotCmd["snapshot()"]
  end

  CLIInput --> Main
  Main -->| "Some(\"run\")" | RunCmd
  Main -->| "Some(\"mcp\")" | McpCmd
  Main -->| "Some(\"render\")" | RenderCmd
  Main -->| "Some(\"snapshot\")" | SnapshotCmd
```
Sources: `apps/lightcraft-cli/src/main.rs` [apps/lightcraft-cli/src/main.rs:118-121](), `docs/mcp.md` [docs/mcp.md:3-14]()

---

## 2. Headless Engine & Batch Execution (`Headless`)

The `Headless` struct (`crates/mcp/src/headless.rs`) wraps an in-process `Session` (`lightcraft_engine::Session`) and provides filesystem hooks, import scanning, and rendering pipeline access without graphical dependencies.

### Key Structs and Operations
- **`Headless`**: Manages an instance of `Session`, implementing cleanup via `Drop` to automatically close persistent libraries (`crates/mcp/src/headless.rs`) [crates/mcp/src/headless.rs:18-27]().
- **`Headless::render`**: Resolves the target photo (active or specified by `id`), clamps scaling constraints (`16` to `16384` pixels), and invokes `Session::render_now` (`crates/mcp/src/headless.rs`) [crates/mcp/src/headless.rs:50-54]().
- **`Headless::export`**: Emulates the `app.export` UI command, delegating to `export_batch` with custom destination structures, sidecar generation, and filtering rules (`crates/mcp/src/headless.rs`) [crates/mcp/src/headless.rs:59-90]().
- **Safety Guards (Issue #93)**: Prevents export or render workflows from overwriting input files or originals. Operations targeting an original source path return an explicit validation error (`apps/lightcraft-cli/tests/cli.rs`) [apps/lightcraft-cli/tests/cli.rs:90-105]().

Sources: `crates/mcp/src/headless.rs` [crates/mcp/src/headless.rs:18-91](), `apps/lightcraft-cli/tests/cli.rs` [apps/lightcraft-cli/tests/cli.rs:90-105]()

---

## 3. Model Context Protocol (MCP) Server & Backend Architecture

The MCP server implementation in `crates/mcp` implements newline-delimited JSON-RPC 2.0 over `stdio` conforming to protocol revision `2025-06-18` (while accepting legacy clients `2025-03-26` and `2024-11-05`) (`docs/mcp.md`) [docs/mcp.md:3-7]().

### The `Backend` Trait
All tool invocations and requests abstract over the `Backend` trait (`crates/mcp/src/backend.rs`), which unifies headless operations and live app interop:

```rust
pub trait Backend {
    fn call(&mut self, method: &str, params: Value) -> Result<Value, String>;
    fn has_ui(&self) -> bool;
    fn describe(&self) -> String;
}
```

- **`Headless`**: Hosts an in-process `Session`, serving direct engine method calls.
- **`Remote`**: Connects via a loopback TCP stream to a running desktop application instance (`lightcraft --control PORT`), driving the control protocol described in `docs/control-protocol.md` (`crates/mcp/src/backend.rs`) [crates/mcp/src/backend.rs:20-112]().

### MCP Server & Backend Interaction
```mermaid
graph TD
  subgraph NaturalLanguageSpace["MCP Client / AI Agent"]
    StdioInput["stdio JSON-RPC Stream"]
  end

  subgraph CodeEntitySpace["MCP Server & Backends"]
    Server["Server::handle_line() crates/mcp/src/server.rs"]
    BackendTrait["Backend Trait crates/mcp/src/backend.rs"]
    HeadlessImpl["Headless Struct crates/mcp/src/headless.rs"]
    RemoteImpl["Remote Struct crates/mcp/src/backend.rs"]
    SessionEngine["Session lightcraft_engine::Session"]
    TCPControl["TCP Loopback lightcraft --control"]
  end

  StdioInput --> Server
  Server --> BackendTrait
  BackendTrait -->| "headless mode" | HeadlessImpl
  BackendTrait -->| "connect mode" | RemoteImpl
  HeadlessImpl --> SessionEngine
  RemoteImpl --> TCPControl
```
Sources: `crates/mcp/src/backend.rs` [crates/mcp/src/backend.rs:11-18](), `crates/mcp/src/server.rs` [crates/mcp/src/server.rs:37-91]()

---

## 4. MCP Tool Surface and JSON-RPC Framing

The server exposes two categories of tools through `tools/list` and handles execution via `tools/call`:

1. **Helper Tools**: Hand-written utilities for common workflows:
   - `list_commands`: Lists engine and UI commands with parameters (`crates/mcp/src/tools.rs`) [crates/mcp/src/tools.rs:80-87]().
   - `run_command`: Executes arbitrary commands by ID (`crates/mcp/src/tools.rs`) [crates/mcp/src/tools.rs:88-94]().
   - `import`: Scans and ingests files or folders recursively with copy, move, or add modes, supporting custom date and renaming templates (`crates/mcp/src/tools.rs`) [crates/mcp/src/tools.rs:96-108]().
   - `query_photos`, `select_photos`, `list_controls`, `get_develop`, `set_develop`, `apply_preset`, `crop`, `render_photo`, `export` (`docs/mcp.md`) [docs/mcp.md:80-92]().
2. **Dynamic Command Tools**: Every registered engine command (and UI command when connected) is surfaced as an individual tool named `cmd_<id with dots replaced by underscores>` (e.g., `photo.rate` becomes `cmd_photo_rate`) (`crates/mcp/src/tools.rs`) [crates/mcp/src/tools.rs:1-4]().
3. **Connect-Mode Exclusive Tools**: When connected to a running desktop instance via `Remote`, UI automation tools (`screenshot`, `inspect_ui`, `set_ui`, `list_widgets`, `click`, `press_key`, `type_text`, `pointer_gesture`) become active (`docs/mcp.md`) [docs/mcp.md:95-105]().

Sources: `crates/mcp/src/tools.rs` [crates/mcp/src/tools.rs:1-142](), `docs/mcp.md` [docs/mcp.md:74-106]()

---

## 5. Testing and Verification Suites

The correctness of the CLI and MCP components is validated through comprehensive end-to-end integration tests:

- **`apps/lightcraft-cli/tests/cli.rs`**: Spawns real `lightcraft-cli` binary processes, communicates via `stdio` pipes using JSON-RPC protocol frames, tests exposure adjustments, export options, and validates guards against original file overwriting (`apps/lightcraft-cli/tests/cli.rs`) [apps/lightcraft-cli/tests/cli.rs:28-105]().
- **`crates/mcp/src/tests.rs`**: Tests protocol version negotiation (`initialize`), error codes (`-32700`, `-32601`, etc.), tool schema generation, and template-based imports (`crates/mcp/src/tests.rs`) [crates/mcp/src/tests.rs:18-94]().

Sources: `apps/lightcraft-cli/tests/cli.rs` [apps/lightcraft-cli/tests/cli.rs:1-144](), `crates/mcp/src/tests.rs` [crates/mcp/src/tests.rs:1-134]()

---

# Page: Web (WASM) Frontend

# Web (WASM) Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/lightcraft-web/Cargo.toml](apps/lightcraft-web/Cargo.toml)
- [apps/lightcraft-web/index.html](apps/lightcraft-web/index.html)
- [apps/lightcraft-web/src/backend.rs](apps/lightcraft-web/src/backend.rs)
- [apps/lightcraft-web/src/backup.rs](apps/lightcraft-web/src/backup.rs)
- [apps/lightcraft-web/src/bench.rs](apps/lightcraft-web/src/bench.rs)
- [apps/lightcraft-web/src/files.rs](apps/lightcraft-web/src/files.rs)
- [apps/lightcraft-web/src/lib.rs](apps/lightcraft-web/src/lib.rs)
- [apps/lightcraft-web/src/safety.rs](apps/lightcraft-web/src/safety.rs)
- [apps/lightcraft-web/src/store.rs](apps/lightcraft-web/src/store.rs)
- [apps/lightcraft-web/src/wire.rs](apps/lightcraft-web/src/wire.rs)
- [apps/lightcraft-web/src/workers.rs](apps/lightcraft-web/src/workers.rs)
- [crates/engine/src/cmd/previews.rs](crates/engine/src/cmd/previews.rs)
- [crates/engine/src/merge.rs](crates/engine/src/merge.rs)
- [crates/engine/src/smart.rs](crates/engine/src/smart.rs)
- [crates/pipeline/src/output.rs](crates/pipeline/src/output.rs)
- [docs/web.md](docs/web.md)
- [packaging/web/.htaccess](packaging/web/.htaccess)
- [packaging/web/README.md](packaging/web/README.md)
- [packaging/web/_headers](packaging/web/_headers)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/src/web.rs](xtask/src/web.rs)

</details>



The `apps/lightcraft-web` crate provides a WebAssembly (WASM) frontend for LightCraft, allowing the application to run in a web browser. It reuses the `lightcraft-ui-egui` crate, offering the same user interface as the desktop application. This page details the architecture, data persistence mechanisms, worker-based rendering, build process, and deployment considerations specific to the web environment.

Sources:
- [apps/lightcraft-web/src/lib.rs:1-15]()
- [docs/web.md:3-4]()

## Boot and Start-up

The web application starts by loading the `lightcraft-web` WASM module. The `eframe` library handles the initial setup, drawing the egui UI using WebGL2. During initialization, the application determines its storage backend and sets up the necessary services.

The `LightcraftApp` is the central component, managing the application's state and UI. It is initialized with a `start_ms` timestamp for benchmarking purposes [apps/lightcraft-web/src/bench.rs:43-44]().

The application can be configured via URL parameters:
- `?store=idb`: Forces the use of IndexedDB for persistence.
- `?store=memory`: Disables persistence entirely.
- `?reset`: Deletes the stored library (with confirmation) before starting.
- `?workers=0`: Forces rendering on the main thread, bypassing web workers.
- `?bench`: Activates a scripted performance benchmark [apps/lightcraft-web/src/lib.rs:13-15]().

Sources:
- [apps/lightcraft-web/src/lib.rs:1-15]()
- [apps/lightcraft-web/src/bench.rs:43-44]()
- [docs/web.md:96-98]()

## OPFS/IndexedDB Stores

LightCraft for the web uses browser storage for persistence, mimicking the desktop application's file-based storage. The primary storage mechanism is the Origin Private File System (OPFS) when available and writable from the main thread. Otherwise, it falls back to IndexedDB [apps/lightcraft-web/src/lib.rs:5-7]().

The storage backend is determined by the `Backend::open` function, which checks for OPFS writability and user preferences [apps/lightcraft-web/src/backend.rs:89-100]().

### Stored Data

The browser storage holds the following data:
- **Library files**: `library/catalog.snap` and `library/catalog.log` for the crash-safe journal, along with `presets.json`, `view.json`, `prefs.json`, and `ui.json` for application settings and UI layout. These files are mirrored in memory and flushed asynchronously [docs/web.md:80-84]().
- **Originals**: `originals/<content hash>` stores the raw bytes of every imported photo. The catalog refers to these using synthetic paths like `web/<hash>/<file name>` [docs/web.md:89-90](). The `Originals` struct manages a memory cache for these bytes, loading them on demand and prefetching the active photo's original [apps/lightcraft-web/src/store.rs:10-11]().
- **Thumbnail cache**: `thumbs/<key>.jpg` and `thumbs/index.json` store rendered thumbnails, managed with a budget similar to the desktop version [docs/web.md:92-93]().

### Data Flow for Persistence

```mermaid
graph TD
    A[LightcraftApp] --> B{Storage Backend Selection};
    B -- OPFS Writable --> C[OPFS Backend];
    B -- Fallback --> D[IndexedDB Backend];

    C -- FileSystemDirectoryHandle --> E[files.rs: File Operations];
    D -- IdbDatabase --> E;

    E -- Catalog Journal --> F[library/catalog.snap, library/catalog.log];
    E -- Presets/Prefs --> G[presets.json, prefs.json, ui.json, view.json];
    E -- Imported Originals --> H[originals/<content_hash>];
    E -- Thumbnail Cache --> I[thumbs/<key>.jpg, thumbs/index.json];

    subgraph Memory Caches
        J[Originals Cache (store.rs)] -- Prefetch/On-demand --> H;
        K[Catalog Mirror] -- Async Flush --> F;
    end

    H -- Synthetic Path (web/<hash>/<name>) --> L[Catalog];
    L -- PhotoId --> J;
```
**Diagram 1: Web Storage Backend and Data Flow**

Sources:
- [apps/lightcraft-web/src/lib.rs:5-7]()
- [apps/lightcraft-web/src/backend.rs:89-100]()
- [apps/lightcraft-web/src/store.rs:10-11]()
- [docs/web.md:80-93]()

## Workers

To maintain UI responsiveness, computationally intensive rendering tasks are offloaded to Web Workers. Each worker runs a separate WASM instance of `lightcraft-web` [apps/lightcraft-web/src/lib.rs:9-10]().

### Wire Protocol

Communication between the main thread and workers uses a "wire protocol" defined in `apps/lightcraft-web/src/wire.rs`. Instead of sharing `Arc`s (which is not possible across WASM instances), the main thread sends a `WireJob` struct to the worker. This struct contains all necessary information for rendering, such as the source, develop settings, and render request parameters [apps/lightcraft-web/src/wire.rs:1-7]().

The `WireJob` includes:
- `level`: Source level for rendering.
- `origin`: The catalog `Source` (e.g., `Source::File` or `Source::Demo`).
- `max_edge`: Maximum edge length for decoding the source.
- `raw`, `relative_wb`, `as_shot_temp`, `as_shot_tint`, `lens`: Raw decoding and white balance parameters.
- `settings`: `Arc<DevelopSettings>` for image adjustments.
- `max_w`, `max_h`, `draft`, `apply_crop`: Render request dimensions and quality.
- `thumb`, `thumb_cached`: Thumbnail cache key and status.
- `stages`: Optional string for reusing intermediate stage cache results (e.g., for loupe views).
- `overlay`: Diagnostic overlay parameters [apps/lightcraft-web/src/wire.rs:27-52]().

Workers maintain their own `WorkerCore` which includes a cache for decoded sources (`Lru<String, DecodedSource>`) and a `MediaCache` [apps/lightcraft-web/src/wire.rs:130-133](). When a worker receives a `WireJob`, it first checks its local source cache. If the source is not present, it requests the original bytes from browser storage [apps/lightcraft-web/src/wire.rs:145-152]().

```mermaid
graph TD
    A[Main Thread] --> B{Render Request};
    B -- RenderJob --> C[wire.rs: WireJob::from_job];
    C -- Serialized WireJob --> D[Web Worker];

    D -- WorkerCore::needs_original --> E{Original in Worker Cache?};
    E -- No --> F[Request Original from Browser Storage];
    E -- Yes --> G[WorkerCore::render];

    F -- Bytes --> G;
    G -- Rendered Pixels (RGBA bytes) --> A;

    subgraph Worker Internal
        H[WorkerCore]
        I[Decoded Sources LRU Cache]
        J[MediaCache]
        K[StageCache (per view)]
        H -- Manages --> I;
        H -- Uses --> J;
        H -- Uses --> K;
    end
    D --> H;
```
**Diagram 2: Web Worker Rendering Data Flow**

Sources:
- [apps/lightcraft-web/src/lib.rs:9-10]()
- [apps/lightcraft-web/src/wire.rs:1-7]()
- [apps/lightcraft-web/src/wire.rs:27-52]()
- [apps/lightcraft-web/src/wire.rs:130-133]()
- [apps/lightcraft-web/src/wire.rs:145-152]()

## Safety and Backup

The web frontend includes features to ensure the safety and integrity of the user's library, which lives entirely within the browser's storage.

### Persistent Storage Request
The application requests persistent storage from the browser (`navigator.storage.persist()`). If this request is denied, a notice informs the user that the library might be evicted under storage pressure [docs/web.md:100-102]().

### Backup and Restore
- **File ▸ Back Up Library…**: This command downloads a zip file containing all library files and stored originals. The backup is structured so that an unzipped copy is browsable, and entries are stored uncompressed (up to 4 GB) [docs/web.md:103-106]().
- **File ▸ Restore Library from Backup…**: This command reads a previously created zip backup into a new library folder (`library-restored-<time>/`). It skips already stored originals and verifies checksums. After a successful restore, the application switches to the new library, leaving the old one intact [docs/web.md:106-109]().

These backup and restore functionalities are web-only commands (`file.backupLibrary`, `file.restoreLibrary`) [docs/web.md:109-110]().

### Error Handling for Persistence
- **Failed Saves**: If a save operation fails (e.g., due to quota exceeded or storage cleared), the catalog refuses new writes. Commands will report "saved in memory but not written", and the top bar will display an unsaved warning. Saving is retried every 2 seconds until successful [docs/web.md:110-113]().
- **Failed Original Storage**: If the bytes of a picked or dropped photo cannot be stored, the photo is not added to the library, and a notice explains the reason [docs/web.md:113-114]().

Sources:
- [docs/web.md:100-114]()

## `xtask web` Build

The `cargo xtask web` command is used to build and bundle the `lightcraft-web` application for WASM.

### Build Process
1.  **Target Addition**: Requires `wasm32-unknown-unknown` target to be added to `rustup` [docs/web.md:10-11]().
2.  **`wasm-bindgen-cli`**: Installs `wasm-bindgen-cli` at the exact version specified in `Cargo.lock` [docs/web.md:12-13](). The `xtask` script checks for the correct version and provides installation instructions if needed [xtask/src/web.rs:37-46]().
3.  **Cargo Build**: Compiles `lightcraft-web` for the `wasm32-unknown-unknown` target using the `web` profile (or `dev` for unoptimized builds) [xtask/src/web.rs:58-61]().
4.  **`wasm-bindgen`**: Bundles the compiled WASM module (`lightcraft_web.wasm`) with JavaScript glue code into the `<target>/web/` directory. This generates `index.html`, `worker.js`, `lightcraft_web.js`, and `lightcraft_web_bg.wasm` [xtask/src/web.rs:63-71]().
5.  **`wasm-opt` (Optional)**: If `wasm-opt` (from binaryen) is available on the `PATH`, it is used to further optimize the WASM module for size [xtask/src/web.rs:73-83]().
6.  **Static File Copy**: Copies `index.html` and `worker.js` from `apps/lightcraft-web/` to the output directory [xtask/src/web.rs:84-86]().
7.  **Compression**: Generates gzip (`-9`) and brotli (`-11`) precompressed copies (`*.gz`, `*.br`) for each bundle file (`index.html`, `worker.js`, `lightcraft_web.js`, `lightcraft_web_bg.wasm`) [xtask/src/web.rs:89-107]().

### Build Profiles and Size Optimization
The `web` Cargo profile is optimized for size. It uses `opt-level "s"` for most crates but keeps performance-critical crates (e.g., `pipeline`, `raster`, `color`, `develop`, `raw`, `codecs`) at `opt-level 3` to balance bundle size and runtime performance [docs/web.md:46-52]().

### Serving
The `--serve` argument builds the application and then serves the output directory using a simple static HTTP server. This server sends cross-origin isolation headers and serves precompressed files when supported by the browser [xtask/src/web.rs:49-50]().

Sources:
- [docs/web.md:10-13]()
- [docs/web.md:20-23]()
- [docs/web.md:46-52]()
- [xtask/src/web.rs:37-46]()
- [xtask/src/web.rs:49-50]()
- [xtask/src/web.rs:58-61]()
- [xtask/src/web.rs:63-71]()
- [xtask/src/web.rs:73-83]()
- [xtask/src/web.rs:84-86]()
- [xtask/src/web.rs:89-107]()

## Packaging and Web Headers

The `xtask web` command prepares the web application for deployment.

### Output Structure
The build process places all necessary files in the `<target>/web/` directory:
- `index.html`: The main entry point.
- `worker.js`: The Web Worker script.
- `lightcraft_web.js`: JavaScript glue code generated by `wasm-bindgen`.
- `lightcraft_web_bg.wasm`: The compiled WebAssembly module.
- Precompressed versions (`.gz`, `.br`) of these files [xtask/src/web.rs:1-3]().

### Web Headers
The `cargo xtask web --serve` command sends specific HTTP headers to enable cross-origin isolation. These headers are important for future features like WASM threads (`SharedArrayBuffer`) and high-resolution `performance.now()`:
- `Cross-Origin-Opener-Policy: same-origin`
- `Cross-Origin-Embedder-Policy: require-corp`
- `Cross-Origin-Resource-Policy: same-origin`

While currently optional, these headers make the page `crossOriginIsolated === true`. If `COEP` is enabled, all subresources must be same-origin or send appropriate `CORP`/`CORS` headers. The LightCraft bundle does not include third-party resources, so this is not an issue [docs/web.md:56-72]().

For production deployment, a static HTTP server (e.g., Nginx) should be configured to send these headers and serve the precompressed files with `Content-Encoding` headers [docs/web.md:30-33](). The `packaging/web/README.md` (shipped as `HOSTING.md`) provides detailed hosting instructions.

Sources:
- [docs/web.md:30-33]()
- [docs/web.md:56-72]()
- [xtask/src/web.rs:1-3]()
- [xtask/src/web.rs:146-149]()

---

# Page: Desktop Host, Memory & Devices

# Desktop Host, Memory & Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [apps/lightcraft-cli/src/alloc_release.rs](apps/lightcraft-cli/src/alloc_release.rs)
- [apps/lightcraft-web/src/web.rs](apps/lightcraft-web/src/web.rs)
- [apps/lightcraft/src/alloc_release.rs](apps/lightcraft/src/alloc_release.rs)
- [apps/lightcraft/src/main.rs](apps/lightcraft/src/main.rs)
- [crates/engine/src/devices.rs](crates/engine/src/devices.rs)
- [crates/engine/src/memory.rs](crates/engine/src/memory.rs)
- [crates/sysmem/Cargo.toml](crates/sysmem/Cargo.toml)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)

</details>



This page details the implementation of the LightCraft desktop application, focusing on its main entry point, command-line interface (CLI) flags, GPU crash detection, preference management, memory allocation strategies, system memory budgets, and device detection mechanisms.

## Desktop Application Entry Point (`apps/lightcraft/src/main.rs`)

The `apps/lightcraft/src/main.rs` file serves as the main entry point for the LightCraft desktop application. It handles application initialization, command-line argument parsing, and the main event loop.

The application supports several CLI flags:
*   `--library DIR`: Specifies the directory for the library (catalog, presets, thumbnail cache). If not provided, it defaults to `$LIGHTCRAFT_LIBRARY`, the last opened library, or `~/Pictures/LightCraft Library`.
*   `--memory`: Runs an in-memory session that does not persist any changes. This is primarily used for testing and demonstration purposes.
*   `--no-demo`: Prevents the loading of procedural demo photos when a new library is created or `--memory` is used without specifying files.
*   `--control <port>`: Starts a localhost JSON-lines control server for automation and inspection. This is handled by the `control_server` module [apps/lightcraft/src/main.rs:26-26]().

On Windows, release builds are configured with `windows_subsystem = "windows"` [apps/lightcraft/src/main.rs:21-21]() to prevent a console window from opening. For `--help` or `--version` output, `lightcraft-cli` should be used from a terminal.

The `App` struct [apps/lightcraft/src/main.rs:47-47]() implements the `eframe::App` trait, providing the core application logic:
*   `logic()`: Handles per-frame logic, including macOS native menu updates [apps/lightcraft/src/main.rs:51-54](), `LightcraftApp`'s internal logic [apps/lightcraft/src/main.rs:55-55](), and preference saving [apps/lightcraft/src/main.rs:56-56]().
*   `raw_input_hook()`: Passes raw input events to the `LightcraftApp` [apps/lightcraft/src/main.rs:58-58]().
*   `ui()`: Renders the user interface using `LightcraftApp` [apps/lightcraft/src/main.rs:61-61]().
*   `on_exit()`: Saves preferences and closes the library when the application exits [apps/lightcraft/src/main.rs:64-70]().

### Desktop Application Flow
```mermaid
graph TD
    A[User launches LightCraft] --> B{Parse CLI Arguments};
    B -- "--library DIR" --> C[Use specified library directory];
    B -- "--memory" --> D[Start in-memory session];
    B -- "--no-demo" --> E[Skip demo photos];
    B -- "--control <port>" --> F[Start Control Server];
    B -- "No library specified" --> G[Determine library path: $LIGHTCRAFT_LIBRARY -> last opened -> ~/Pictures/LightCraft Library];
    G --> H[Load Preferences (ui.json)];
    H -- "GPU crash detected" --> I[Display GPU crash notice];
    H -- "No GPU crash" --> J[Initialize GPU backend];
    J --> K[Create LightcraftApp instance];
    K --> L[eframe::run_native];
    L -- "Main Loop" --> M[App::logic (updates, prefs save)];
    L -- "Main Loop" --> N[App::ui (renders UI)];
    L -- "Application Exit" --> O[App::on_exit (save prefs, close library)];
```
**Diagram Title: Desktop Application Startup and Main Loop**

Sources:
*   [apps/lightcraft/src/main.rs:1-72]()
*   [crates/ui-egui/src/lib.rs:124-161]()

## GPU Crash Check

The desktop application includes a mechanism to detect and report GPU driver crashes from previous sessions. This is crucial for user experience, as a crashed GPU can lead to rendering issues or further instability.

The `gpu_crash_check()` function [apps/lightcraft/src/main.rs:96-101]() performs the following steps:
1.  It determines the path for a GPU initialization marker file using `gpu_marker_path()` [apps/lightcraft/src/main.rs:87-92](). This marker is typically located in the application's configuration directory.
2.  It attempts to `take_init_marker` [apps/lightcraft/src/main.rs:98-98]() from the `lightcraft_engine::gpu::backend` module. If a marker file exists, it indicates that the application crashed during GPU initialization in the previous run.
3.  A new marker is then set using `set_init_marker` [apps/lightcraft/src/main.rs:99-99]().
4.  If a previous crash marker was found, `gpu_crash_notice()` [apps/lightcraft/src/main.rs:103-109]() generates a user-friendly message explaining the situation and suggesting troubleshooting steps, such as enabling GPU rendering in settings or trying different GPU backends.

If a GPU crash is detected, GPU rendering is initially turned off, and photos are rendered on the CPU to ensure stability.

Sources:
*   [apps/lightcraft/src/main.rs:87-109]()

## Preference Management (`PrefsWriter`)

User preferences and UI state are persisted to disk. The `PrefsWriter` struct [apps/lightcraft/src/main.rs:47-47]() (implicitly part of the `App` struct) is responsible for managing this.

The `load_prefs()` function [apps/lightcraft/src/main.rs:128-134]() attempts to load the `ui.json` file from the application's configuration directory (`config_dir()` [apps/lightcraft/src/main.rs:111-122]()).
*   If the file is not found, default preferences are used.
*   If the file is corrupted or unreadable, a warning message is generated, and the file is not overwritten during the current session to prevent data loss [apps/lightcraft/src/main.rs:137-142](). Instead, the corrupted file is renamed to `ui.json.corrupt-<unix time>`.

The `PrefsWriter::tick()` method [apps/lightcraft/src/main.rs:56-56]() is called periodically to save the current UI state and app settings. The `PrefsWriter::save()` method [apps/lightcraft/src/main.rs:65-67]() is called on application exit to ensure all changes are written to disk.

Sources:
*   [apps/lightcraft/src/main.rs:47-47]()
*   [apps/lightcraft/src/main.rs:56-56]()
*   [apps/lightcraft/src/main.rs:65-67]()
*   [apps/lightcraft/src/main.rs:111-142]()

## Allocators and System Memory Budgets

LightCraft employs a sophisticated memory management strategy to optimize performance and prevent out-of-memory errors, especially when dealing with large image files.

### System Memory Release Hook
The `alloc_release.rs` files in both `apps/lightcraft` [apps/lightcraft/src/alloc_release.rs:1-12]() and `apps/lightcraft-cli` [apps/lightcraft-cli/src/alloc_release.rs:1-12]() install a hook to release freed memory back to the operating system. This is achieved by calling `lightcraft_engine::memory::set_release_hook()` [apps/lightcraft/src/alloc_release.rs:7-7]() with a function that invokes `lightcraft_sysmem::release_free_memory()` [apps/lightcraft/src/alloc_release.rs:11-11](). The `lightcraft-sysmem` crate [crates/sysmem/Cargo.toml:1-18]() is the only crate in the workspace allowed to use `unsafe` code, specifically for this FFI call to interact with the system's memory management.

### Memory Budgeting
The `crates/engine/src/memory.rs` module [crates/engine/src/memory.rs:1-300]() defines the memory budgeting system. The total memory budget is determined by `default_budget()` [crates/engine/src/memory.rs:23-31](), which defaults to a quarter of the machine's RAM, capped at 1.5 GiB. This can be overridden by the `LIGHTCRAFT_MEMORY_MB` environment variable.

The budget is divided among different components:
*   **Engine's caches**: Half of the budget is allocated for decoded sources and rendered previews, managed by `crate::media::MediaCache` [crates/engine/src/memory.rs:16-17]().
*   **Working memory for decodes**: A quarter of the budget is reserved for in-flight decodes, managed by the `WorkGate` [crates/engine/src/memory.rs:18-18]().
*   **GPU renderer's buffer pool**: An eighth of the budget is for recycled GPU buffers, which are trimmed when the application is idle [crates/engine/src/memory.rs:19-19]().

The `set_budget()` function [crates/engine/src/memory.rs:75-80]() allows dynamically changing the budget, which immediately affects the decode gate and GPU pool. Sessions apply their cache share via `crate::Session::set_memory_budget`.

### WorkGate
The `WorkGate` struct [crates/engine/src/memory.rs:96-99]() acts as a weighted semaphore for working memory. It ensures that memory-intensive operations, such as image decodes, do not exceed their allocated budget.
*   `acquire()` [crates/engine/src/memory.rs:127-133]() waits until the requested bytes fit within the limit.
*   `acquire_urgent()` [crates/engine/src/memory.rs:136-139]() allows urgent operations to proceed without waiting, but still counts towards the total usage, causing background tasks to wait.
*   The `Permit` struct [crates/engine/src/memory.rs:102-105]() represents held memory and releases it when dropped [crates/engine/src/memory.rs:143-149]().

Background tasks can be marked using `in_background()` [crates/engine/src/memory.rs:158-163]() to ensure they yield to interactive work when memory is constrained.

### Memory Accounting Diagram
```mermaid
graph TD
    A[Total System RAM] --> B{default_budget()};
    B -- "1/4 of RAM, max 1.5 GiB" --> C[Memory Budget (BUDGET)];

    C -- "1/2 of Budget" --> D[Engine Caches (MediaCache)];
    C -- "1/4 of Budget" --> E[WorkGate (Decode Working Memory)];
    C -- "1/8 of Budget" --> F[GPU Renderer Buffer Pool];
    C -- "Remaining" --> G[Headroom (UI, textures, in-progress renders)];

    E -- "acquire(bytes)" --> E1[Wait if (current_usage + bytes > limit) AND current_usage > 0];
    E -- "acquire_urgent(bytes)" --> E2[Proceed, but increment current_usage];
    E1 & E2 --> H[Permit (holds bytes)];
    H -- "Drop Permit" --> I[Release bytes, notify WorkGate];

    subgraph "WorkGate (crates/engine/src/memory.rs)"
        E
        E1
        E2
        H
        I
    end

    subgraph "System Memory Release (apps/lightcraft/src/alloc_release.rs)"
        J[lightcraft_engine::memory::set_release_hook] --> K[lightcraft_sysmem::release_free_memory];
    end
```
**Diagram Title: LightCraft Memory Budgeting and Allocation Flow**

Sources:
*   [apps/lightcraft/src/alloc_release.rs:1-12]()
*   [apps/lightcraft-cli/src/alloc_release.rs:1-12]()
*   [crates/sysmem/Cargo.toml:1-18]()
*   [crates/engine/src/memory.rs:1-300]()

## Device Detection

The `crates/engine/src/devices.rs` module [crates/engine/src/devices.rs:1-288]() is responsible for detecting connected cameras and memory cards. These are identified as mounted volumes containing a `DCIM` folder, adhering to the Digital Camera Images (DCF) standard.

The `DeviceWatch` struct [crates/engine/src/devices.rs:66-72]() manages the device list:
*   It uses a `scanner` function to find devices.
*   The `get()` method [crates/engine/src/devices.rs:89-105]() returns the last scanned list immediately. If the list is older than `MAX_AGE` [crates/engine/src/devices.rs:27-27]() (2 seconds), it triggers a background rescan.
*   `scan_now()` [crates/engine/src/devices.rs:108-112]() performs a synchronous scan, useful for explicit user requests.
*   An `on_change()` hook [crates/engine/src/devices.rs:84-86]() allows the UI to be notified and repainted when the device list changes (e.g., when a new device is plugged in).

The `mount_parents()` function [crates/engine/src/devices.rs:31-49]() determines common mount points based on the operating system:
*   **macOS**: `/Volumes`
*   **Linux/FreeBSD**: `/media/$USER`, `/run/media/$USER`, `/media`, `/mnt`
*   On Windows, drive letters (D: to Z:) are also checked if `LIGHTCRAFT_DEVICE_ROOTS` is not set [crates/engine/src/devices.rs:163-165]().

The `LIGHTCRAFT_DEVICE_ROOTS` environment variable can override these default mount points for testing or unusual configurations.

### Device Detection Flow
```mermaid
graph TD
    A[Application Starts] --> B[DeviceWatch::new (global)];
    B --> C{User requests devices (e.g., File -> Import from Device)};
    C --> D[DeviceWatch::get()];

    D -- "List is fresh (< MAX_AGE)" --> E[Return cached device list];
    D -- "List is stale (>= MAX_AGE) AND no scan running" --> F[Start background scan thread];
    F --> G[Call scanner function (scan())];
    G --> H[scan() identifies mount_parents()];
    H --> I[Iterate mount_parents() and extra paths];
    I --> J{Check for DCIM folder in subdirectories};
    J -- "DCIM found" --> K[Create Device entry (name, path, root)];
    K --> L[Collect all Devices];
    L --> M[DeviceWatch::store(new_list)];
    M -- "List changed" --> N[Call on_change() hook (UI repaints)];
    M -- "List unchanged" --> O[No UI repaint];
    F --> P[Return cached device list (from before scan)];

    C -- "User requests explicit scan (e.g., Add from Device without path)" --> Q[DeviceWatch::scan_now()];
    Q --> G;
    G --> M;
    M --> Q_return[Return new device list];
```
**Diagram Title: Device Detection and Refresh Mechanism**

Sources:
*   [crates/engine/src/devices.rs:1-288]()
*   [crates/engine/src/devices.rs:27-27]()
*   [crates/engine/src/devices.rs:31-49]()
*   [crates/engine/src/devices.rs:66-72]()
*   [crates/engine/src/devices.rs:84-86]()
*   [crates/engine/src/devices.rs:89-105]()
*   [crates/engine/src/devices.rs:108-112]()
*   [crates/engine/src/devices.rs:163-165]()

---

# Page: Testing, CI, Packaging & Assets

# Testing, CI, Packaging & Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [crates/raw/Cargo.toml](crates/raw/Cargo.toml)
- [crates/raw/src/color.rs](crates/raw/src/color.rs)
- [crates/raw/src/tiffraw.rs](crates/raw/src/tiffraw.rs)
- [packaging/web/package.sh](packaging/web/package.sh)
- [packaging/windows/package.ps1](packaging/windows/package.ps1)
- [xtask/src/bench.rs](xtask/src/bench.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/parity.rs](xtask/src/parity.rs)

</details>



This page provides a high-level overview of the quality assurance, continuous integration, and distribution mechanisms within the LightCraft project. It covers the various testing methodologies, the automated CI/CD pipelines, and the packaging strategies for different platforms, as well as the management of project assets and licensing. Detailed information for each of these areas can be found in their respective child pages.

## Test Suites & Benchmarks

LightCraft employs a comprehensive testing strategy to ensure the reliability and performance of its codebase. This includes unit and integration tests for the engine, catalog, and UI components, as well as property-based testing (`proptest`) for robust data handling. Corpus tests are used to validate raw image decoding against a diverse set of real-world files, and snapshot scripts help maintain consistency in UI and output. Performance is monitored through dedicated benchmarks, which measure rendering times, grid operations, JPEG encoding, persistence, and blur effects.

For details, see [Test Suites & Benchmarks](#6.1).

Sources:
- [crates/raw/Cargo.toml:26]()
- [xtask/src/bench.rs:1-8]()
- [xtask/src/main.rs:23-26]()

## CI Workflows & Packaging

The project leverages GitHub Actions for continuous integration and delivery, automating builds, tests, and packaging across various platforms. Dedicated workflows handle releases, Windows ARM64 builds, and FreeBSD compatibility. Packaging scripts are in place for generating installers for Windows (using MSI/WiX), macOS, and Linux (including Flatpak). A packaging lint workflow ensures consistency and correctness of packaging configurations.

For details, see [CI Workflows & Packaging](#6.2).

### Release Workflow
The `release.yml` GitHub Actions workflow is triggered on pushes to the `release` branch or manually via `workflow_dispatch`. It orchestrates the building, signing, and packaging of LightCraft for macOS, Windows, and Linux.

```mermaid
graph TD
    A[Push to 'release' or workflow_dispatch] --> B{Resolve Version};
    B --> C[macOS Universal Build];
    B --> D[Windows x64 Build];
    B --> E[Windows x86 Build];
    B --> F[Windows ARM64 Build];
    B --> G[Linux x86_64 Build];
    B --> H[Linux aarch64 Build];

    C --> C1[Checkout Code];
    C1 --> C2[Install Rust Toolchain];
    C2 --> C3[Apply Version Override];
    C3 --> C4[Import Apple Certificate];
    C4 --> C5[Build, Sign, Notarize macOS];
    C5 --> C6[Upload macOS Artifact];
    C6 --> C7[Remove Keychain];

    D --> D1[Checkout Code];
    D1 --> D2[Install Rust Toolchain];
    D2 --> D3[Apply Version Override];
    D3 --> D4[Install WiX];
    D4 --> D5[Build, Sign, Package Windows x64];
    D5 --> D6[Upload Windows x64 Artifact];

    E --> E1[Checkout Code];
    E1 --> E2[Install Rust Toolchain];
    E2 --> E3[Apply Version Override];
    E3 --> E4[Install WiX];
    E4 --> E5[Build, Sign, Package Windows x86];
    E5 --> E6[Upload Windows x86 Artifact];

    F --> F1[Checkout Code];
    F1 --> F2[Install Rust Toolchain];
    F2 --> F3[Apply Version Override];
    F3 --> F4[Install WiX];
    F4 --> F5[Build, Sign, Package Windows ARM64];
    F5 --> F6[Upload Windows ARM64 Artifact];

    G --> G1[Checkout Code];
    G1 --> G2[Install Build Tools];
    G2 --> G3[Apply Version Override];
    G3 --> G4[Build Linux x86_64];
    G4 --> G5[Package Linux x86_64];
    G5 --> G6[Upload Linux x86_64 Artifact];

    H --> H1[Checkout Code];
    H1 --> H2[Install Build Tools];
    H2 --> H3[Apply Version Override];
    H3 --> H4[Build Linux aarch64];
    H4 --> H5[Package Linux aarch64];
    H5 --> H6[Upload Linux aarch64 Artifact];
```
Sources:
- [.github/workflows/release.yml:1-290]()

### Windows ARM64 CI
The `windows-arm64.yml` workflow specifically targets Windows on ARM64. It cross-compiles the ARM64 release on an x64 runner, packages it, and then installs and runs it on a native Windows 11 ARM64 runner to verify functionality. This ensures that the `lightcraft.exe` and `lightcraft-cli.exe` binaries are correctly built for the ARM64 architecture and function as expected.

```mermaid
graph TD
    A[Push to 'main' or PR to relevant files] --> B[Package (cross-compiled on x64)];
    B --> C[Install and Run on ARM64];

    B1[Checkout Code] --> B2[Install Rust Toolchain (aarch64-pc-windows-msvc)];
    B2 --> B3[Install WiX];
    B3 --> B4[Build and Package (unsigned) lightcraft.exe, lightcraft-cli.exe];
    B4 --> B5[Upload lightcraft-windows-arm64 Artifact];
    B = B1 & B2 & B3 & B4 & B5;

    C1[Download lightcraft-windows-arm64 Artifact] --> C2[Install MSI];
    C2 --> C3[Verify PE Headers (Machine: 0xAA64, Subsystem: 2/3)];
    C3 --> C4[Run lightcraft-cli.exe --version];
    C4 --> C5[Uninstall MSI];
    C = C1 & C2 & C3 & C4 & C5;
```
Sources:
- [.github/workflows/windows-arm64.yml:1-95]()
- [packaging/windows/package.ps1:70-85]()

### `xtask` Commands for CI and Packaging
The `cargo xtask` utility provides several commands relevant to CI and packaging, such as `ci` for running a full CI check, `wasm` for checking WebAssembly compatibility, and `ico` for creating Windows icon files. The `web` command builds the browser application, which is then packaged by `packaging/web/package.sh`.

Sources:
- [xtask/src/main.rs:46-56]()
- [xtask/src/main.rs:135-166]()
- [packaging/web/package.sh:1-16]()

## Assets, Branding & Licensing

This section covers the management of various project assets, branding elements, and the licensing framework. It includes details on fonts and their Open Font License (OFL), application icons, and brand marks. The project maintains an `ATTRIBUTION/NOTICE` file to acknowledge all third-party components and is distributed under a dual MIT/Apache license. Documentation images and showcase examples are also considered part of the project's assets.

For details, see [Assets, Branding & Licensing](#6.3).

Sources:
- [xtask/src/main.rs:22-22]()
- [xtask/src/main.rs:49-49]()

---

# Page: Test Suites & Benchmarks

# Test Suites & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/catalog/proptest-regressions/tests_background.txt](crates/catalog/proptest-regressions/tests_background.txt)
- [crates/catalog/src/tests_background.rs](crates/catalog/src/tests_background.rs)
- [crates/catalog/src/tests_format_version.rs](crates/catalog/src/tests_format_version.rs)
- [crates/engine/src/demo.rs](crates/engine/src/demo.rs)
- [crates/engine/src/tests_settings_files.rs](crates/engine/src/tests_settings_files.rs)
- [crates/raw/Cargo.toml](crates/raw/Cargo.toml)
- [crates/raw/src/color.rs](crates/raw/src/color.rs)
- [crates/raw/src/tiffraw.rs](crates/raw/src/tiffraw.rs)
- [crates/scenes/Cargo.toml](crates/scenes/Cargo.toml)
- [crates/scenes/examples/contact_sheet.rs](crates/scenes/examples/contact_sheet.rs)
- [crates/scenes/src/noise.rs](crates/scenes/src/noise.rs)
- [crates/scenes/src/paint.rs](crates/scenes/src/paint.rs)
- [crates/ui-egui/src/panels/notices.rs](crates/ui-egui/src/panels/notices.rs)
- [crates/ui-egui/src/tests_panels.rs](crates/ui-egui/src/tests_panels.rs)
- [crates/ui-egui/src/tests_quit_unsaved.rs](crates/ui-egui/src/tests_quit_unsaved.rs)
- [xtask/src/bench.rs](xtask/src/bench.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/parity.rs](xtask/src/parity.rs)

</details>



This page details the testing and benchmarking infrastructure used in LightCraft. It covers various types of tests, including unit tests, property-based tests, corpus tests, and UI snapshot tests, as well as performance benchmarks. The goal is to ensure correctness, robustness, and performance across the codebase.

## Test Modules

LightCraft utilizes standard Rust testing practices, with `#[test]` functions organized within `tests` modules in each crate. These tests cover specific functionalities of the engine, catalog, and UI components.

### Engine Tests

The `lightcraft-engine` crate contains tests for core functionalities such as session management, command execution, and library operations. For example, the `crates/engine/src/tests_settings_files.rs` module focuses on the robustness of settings file handling, ensuring that damaged or unreadable configuration files are managed gracefully without data loss or silent overwrites.

The `damaged_prefs_are_kept_aside_and_reported` test [crates/engine/src/tests_settings_files.rs:21-46]() verifies that a corrupted `prefs.json` file is moved to a `.corrupt-` backup and a warning is issued. Similarly, `unreadable_settings_are_not_overwritten` [crates/engine/src/tests_settings_files.rs:77-97]() uses a custom `Unreadable` store [crates/engine/src/tests_settings_files.rs:49-75]() to simulate I/O errors, confirming that unreadable files are not overwritten.

Sources:
* [crates/engine/src/tests_settings_files.rs]()

### Catalog Tests

The `lightcraft-catalog` crate includes extensive tests for its persistence layer, journal, and catalog model.

#### Background Compaction Tests

The `crates/catalog/src/tests_background.rs` module contains tests for the background compaction mechanism, which ensures data integrity during concurrent operations. The `Gated` struct [crates/catalog/src/tests_background.rs:16-20]() is a `MemStore` wrapper that allows controlling snapshot writes, simulating scenarios like crashes or slow disk operations.

The `background_snapshot_keeps_edits_made_while_it_runs` test [crates/catalog/src/tests_background.rs:118-165]() simulates edits being made while a snapshot is in progress, then verifies that all edits are recovered correctly, regardless of when a "crash" (simulated by copying files) occurs. The `failed_background_snapshot_loses_nothing_and_retries_later` test [crates/catalog/src/tests_background.rs:168-181]() checks that a failed snapshot does not lead to data loss and that the system retries the snapshot later.

#### Format Version Tests

The `crates/catalog/src/tests_format_version.rs` module addresses catalog format versioning. It ensures backward compatibility and graceful handling of newer formats. The `v1_library_loads_and_is_upgraded` test [crates/catalog/src/tests_format_version.rs:32-48]() verifies that older catalog versions (v1) are loaded and automatically upgraded to the current format. The `newer_snapshot_is_refused_untouched` test [crates/catalog/src/tests_format_version.rs:84-102]() confirms that catalogs saved with a newer, incompatible format are refused with an error and left untouched, preventing data corruption. The `op_variants_are_versioned` test [crates/catalog/src/tests_format_version.rs:148-162]() acts as a guard, ensuring that any new `Op` variants are explicitly handled in the versioning scheme.

Sources:
* [crates/catalog/src/tests_background.rs]()
* [crates/catalog/src/tests_format_version.rs]()

### UI Tests

The `crates/ui-egui` crate includes tests for the graphical user interface, often using a headless Egui instance to simulate user interactions.

#### Panel Resizing Tests

The `crates/ui-egui/src/tests_panels.rs` module focuses on UI panel behavior, particularly resizing and state persistence. The `side_panels_resize_by_their_inner_edge_and_remember_it` test [crates/ui-egui/src/tests_panels.rs:38-80]() simulates dragging panel edges and verifies that the new sizes are respected across panel switches and UI state save/load operations. It also checks that panel widths adhere to defined minimum and maximum limits. The `assert_inside_right_panel` function [crates/ui-egui/src/tests_panels.rs:82-101]() is a helper to ensure that all widgets within a panel remain visually contained, preventing layout issues.

#### Quit/Unsaved Changes Tests

The `crates/ui-egui/src/tests_quit_unsaved.rs` module (not fully shown but referenced by `crates/ui-egui/src/panels/notices.rs`) tests the application's behavior when quitting with unsaved changes. The `may_close` function [crates/ui-egui/src/panels/notices.rs:19-40]() in the `notices` module is central to this, attempting to persist changes and, if unsuccessful, prompting the user.

Sources:
* [crates/ui-egui/src/tests_panels.rs]()
* [crates/ui-egui/src/panels/notices.rs]()

## Property-Based Testing (Proptests)

LightCraft uses `proptest` for property-based testing, particularly in areas where input variations can be complex, such as the catalog's background compaction.

The `crates/catalog/proptest-regressions/tests_background.txt` file (not shown) likely stores regression cases found by proptests for the background compaction logic, ensuring that once a bug is found, it remains fixed.

Sources:
* [crates/catalog/proptest-regressions/tests_background.txt]()
* [crates/catalog/src/tests_background.rs:9]()

## Corpus Tests

Corpus tests are used to validate raw image decoding against a diverse set of real-world and synthetic raw files.

The `xtask corpus` command [xtask/src/main.rs:37]() is used to manage the test corpora, including downloading `PngSuite` and CC0 raw samples from `raw.pixls.us` into the `corpus/` directory.

The `crates/raw` crate, responsible for raw decoding, relies on these corpora. For instance, `crates/raw/src/tiffraw.rs` handles TIFF/DNG parsing and decoding. Functions like `check_image` [crates/raw/src/tiffraw.rs:28-54]() and `read_image` [crates/raw/src/tiffraw.rs:76-136]() are critical for robustly handling various image formats and potential corruptions.

Sources:
* [xtask/src/main.rs:37]()
* [crates/raw/src/tiffraw.rs]()

## Snapshot Scripts

Snapshot scripts are used for end-to-end testing and visual regression. While not explicitly detailed as "snapshot scripts" in the provided files, the `xtask bench` command [xtask/src/main.rs:22]() and the `render_bench` example [xtask/src/bench.rs:80]() serve a similar purpose by capturing and comparing rendering outputs.

## Benchmarks

LightCraft includes a dedicated benchmarking tool accessible via `cargo xtask bench`. This tool measures the performance of various operations, primarily focusing on the image processing pipeline.

### `xtask bench` Command

The `xtask bench` command [xtask/src/main.rs:50]() runs the end-to-end render benchmark. It records results in `target/bench/history.jsonl` and compares the current run's CPU time with previous runs.

```mermaid
graph TD
    A[Start: cargo xtask bench] --> B{Parse Arguments};
    B -- Optional FILE --> C[Use specified RAW file];
    B -- No FILE --> D[Use default: corpus/raw/arw-sony-a7m3-compressed.arw];
    C --> E[Execute render_bench example];
    D --> E;
    E[Execute `cargo run --release -p lightcraft-engine --example render_bench`] --> F{Capture stdout};
    F --> G[Parse metrics from stdout];
    G --> H[Load previous metrics from target/bench/history.jsonl];
    H -- If history exists --> I{Compare current vs. previous CPU times};
    I -- Regressions found > threshold --> J[Report Regressions];
    I -- No regressions or below threshold --> K[Report No Regressions];
    J -- --strict flag --> L[Exit with Failure];
    J -- No --strict flag --> M[Exit with Success];
    K --> M;
    G --> N[Record current metrics to history.jsonl];
    N --> M;
```
**Diagram: `cargo xtask bench` Workflow**

Sources:
* [xtask/src/main.rs:22]()
* [xtask/src/main.rs:50]()
* [xtask/src/bench.rs:70-128]()

### Benchmarking Details

The `xtask/src/bench.rs` module implements the benchmarking logic.

*   **`parse` function** [xtask/src/bench.rs:16-40](): This function parses the output of the `render_bench` example, extracting CPU and wall times for different operations (e.g., "loupe draft", "export JPEG encode"). Metrics are stored in a `BTreeMap<String, f64>` where keys are formatted as `name/backend/kind` (e.g., "loupe draft 1152×768 cold/cpu/wall").
*   **`regressions` function** [xtask/src/bench.rs:45-51](): Compares the current run's CPU-time metrics against a previous run. It identifies regressions where a metric has slowed down by more than a specified `threshold` (default 20%).
*   **`load_avg` function** [xtask/src/bench.rs:53-58](): Captures the system load average, providing context for benchmark results.
*   **`git_rev` function** [xtask/src/bench.rs:60-68](): Records the current Git revision, allowing for easy tracking of performance changes across commits.

The `render_bench` example (part of `lightcraft-engine`) performs various rendering tasks, including:

*   **Render Benchmarks**: Measures the time taken to render images at different resolutions and quality settings (e.g., "loupe draft").
*   **JPEG Encoding**: Benchmarks the performance of JPEG encoding.
*   **Grid Rendering**: (Implied by UI tests, but not explicitly detailed in `xtask/src/bench.rs` output parsing).
*   **Persistence**: (Implied by catalog tests, but not explicitly detailed in `xtask/src/bench.rs` output parsing).
*   **Blur**: (Implied by image processing, but not explicitly detailed in `xtask/src/bench.rs` output parsing).

Sources:
* [xtask/src/bench.rs:16-40]()
* [xtask/src/bench.rs:45-51]()
* [xtask/src/bench.rs:53-58]()
* [xtask/src/bench.rs:60-68]()
* [xtask/src/bench.rs:80]()

### CI Integration

The `xtask ci` command [xtask/src/main.rs:36]() integrates various checks, including `fmt --check`, `clippy -D warnings`, `test`, `parity refs`, `layers`, `assets`, and `wasm`. This ensures that code quality, correctness, and adherence to architectural layers are maintained before merging changes. The `parity` check [xtask/src/main.rs:29]() specifically validates references in `docs/parity.md` to ensure all cited commands, controls, and file paths exist.

```mermaid
graph TD
    A[xtask ci] --> B[fmt --check];
    B --> C[clippy -D warnings];
    C --> D[cargo test];
    D --> E[parity refs];
    E --> F[layers];
    F --> G[assets];
    G --> H[wasm];
    H --> I[Success];
    B -- Failure --> J[Exit with Error];
    C -- Failure --> J;
    D -- Failure --> J;
    E -- Failure --> J;
    F -- Failure --> J;
    G -- Failure --> J;
    H -- Failure --> J;
```
**Diagram: `xtask ci` Workflow**

Sources:
* [xtask/src/main.rs:36]()
* [xtask/src/main.rs:29]()
* [xtask/src/main.rs:167]()
* [xtask/src/parity.rs:1-8]()

### Procedural Scene Generation

The `lightcraft-scenes` crate is used to procedurally generate test data, particularly for the demo library and potentially for benchmarks. The `crates/engine/src/demo.rs` module uses `lightcraft_scenes::demo_library()` [crates/engine/src/demo.rs:11]() to create a library of photos with realistic metadata and edits. This ensures a consistent and reproducible dataset for testing and demonstration purposes. The `crates/scenes/src/paint.rs` module contains the actual painting logic for generating these scenes, including sky, terrain, and other elements.

Sources:
* [crates/engine/src/demo.rs:11]()
* [crates/scenes/src/paint.rs]()
* [crates/scenes/examples/contact_sheet.rs]()

---

# Page: CI Workflows & Packaging

# CI Workflows & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [packaging/web/.htaccess](packaging/web/.htaccess)
- [packaging/web/README.md](packaging/web/README.md)
- [packaging/web/_headers](packaging/web/_headers)
- [packaging/web/package.sh](packaging/web/package.sh)
- [packaging/windows/lightcraft.wxs](packaging/windows/lightcraft.wxs)
- [packaging/windows/package.ps1](packaging/windows/package.ps1)

</details>



This page details the Continuous Integration (CI) workflows and packaging mechanisms used in the LightCraft codebase. It covers the GitHub Actions workflows responsible for building, testing, and packaging the application for various platforms, including macOS, Windows, and Linux. Additionally, it describes the specific tools and scripts used for creating installers (MSI for Windows, `.deb`/`.rpm` for Linux, `.zip` for web) and managing platform-specific considerations like code signing and notarization.

## GitHub Actions Workflows

LightCraft leverages GitHub Actions to automate its build and release processes. Several workflows are defined to handle different aspects of CI and packaging.

### Release Workflow

The `release.yml` workflow [`.github/workflows/release.yml:1-291`]() is triggered on pushes to the `release` branch or manually via `workflow_dispatch`. Its primary purpose is to build signed installers for all supported platforms and create or update a draft GitHub Release.

**Key Features:**
*   **Environment:** All jobs run in the `release` environment, which is restricted to the `release` branch and holds signing secrets [`.github/workflows/release.yml:38-39`]().
*   **Signing:** Signing secrets are optional; missing secrets result in unsigned artifacts and a warning, not a failed build [`.github/workflows/release.yml:5-6`]().
*   **Concurrency:** Ensures that only one release workflow runs at a time, preventing issues during notarization or upload [`.github/workflows/release.yml:23-25`]().
*   **Version Resolution:** The `version` job resolves the application version from `Cargo.toml` or an optional `INPUT_VERSION` [`.github/workflows/release.yml:35-62`]().
*   **Platform-Specific Jobs:**
    *   **macOS:** Builds a universal macOS application, handles certificate import, code signing, and notarization [`.github/workflows/release.yml:64-102`]().
    *   **Windows:** Builds MSI installers for `x64`, `x86`, and `arm64` architectures. It uses WiX for MSI creation and supports Azure Code Signing [`.github/workflows/release.yml:104-153`]().
    *   **Linux:** Builds `.deb` and `.rpm` packages for `x86_64` and `aarch64` using `nfpm` [`.github/workflows/release.yml:154-181`]().

#### Release Workflow Data Flow
```mermaid
graph TD
    A[Push to 'release' branch or workflow_dispatch] --> B{Resolve Version};
    B --> C[macOS Build, Sign, Notarize];
    B --> D[Windows Build, Sign, Package];
    B --> E[Linux Build, Package];

    C --> F[Upload macOS Artifacts];
    D --> G[Upload Windows Artifacts];
    E --> H[Upload Linux Artifacts];

    F & G & H --> I[Create/Update GitHub Release];

    subgraph macOS Job
        C1[Checkout] --> C2[Install Rust Toolchain];
        C2 --> C3[Rust Cache] --> C4[Apply Version Override];
        C4 --> C5[Import Signing Certificate] --> C6[Build, Sign, Notarize Script];
        C6 --> C7[Remove Keychain];
    end

    subgraph Windows Job
        D1[Checkout] --> D2[Install Rust Toolchain];
        D2 --> D3[Rust Cache] --> D4[Apply Version Override];
        D4 --> D5[Install WiX] --> D6[Build, Sign, Package Script];
    end

    subgraph Linux Job
        E1[Checkout] --> E2[Install Build Tools];
        E2 --> E3[Install nfpm] --> E4[Build, Package Script];
    end
```
Sources: [`.github/workflows/release.yml:1-291`]()

### Windows ARM64 Workflow

The `windows-arm64.yml` workflow [`.github/workflows/windows-arm64.yml:1-96`]() focuses specifically on validating the ARM64 build for Windows. It cross-compiles the ARM64 installer on an x64 runner, then installs and tests it on a native Windows 11 ARM64 runner.

**Key Features:**
*   **Cross-Compilation:** The `package` job builds the ARM64 MSI on an `windows-latest` (x64) runner [`.github/workflows/windows-arm64.yml:34-60`]().
*   **Native Installation & Test:** The `install` job downloads the ARM64 MSI, installs it on a `windows-11-arm` runner, verifies the installed binaries are ARM64, runs the CLI natively, and then uninstalls the application [`.github/workflows/windows-arm64.yml:61-96`]().
*   **Binary Architecture Check:** It explicitly checks the PE headers of `lightcraft.exe` and `lightcraft-cli.exe` to ensure they are compiled for ARM64 [`.github/workflows/windows-arm64.yml:81-85`]().

#### Windows ARM64 Workflow Overview
```mermaid
graph TD
    A[Trigger: Push to main, PR, Schedule, Dispatch] --> B[Package (cross-compiled on x64)];
    B --> C[Upload lightcraft-windows-arm64 Artifact];
    C --> D[Install and Run on ARM64];

    subgraph Package Job
        B1[Checkout] --> B2[Install Rust Toolchain (aarch64-pc-windows-msvc)];
        B2 --> B3[Rust Cache] --> B4[Install WiX];
        B4 --> B5[Build and Package (unsigned) Script];
    end

    subgraph Install Job
        D1[Download lightcraft-windows-arm64 Artifact] --> D2[Install MSI];
        D2 --> D3[Check PE Headers for ARM64];
        D3 --> D4[Run lightcraft-cli --version];
        D4 --> D5[Uninstall MSI];
    end
```
Sources: [`.github/workflows/windows-arm64.yml:1-96`]()

### Packaging Lint Workflow

The `packaging-lint.yml` workflow [`.github/workflows/packaging-lint.yml:1-58`]() performs quick static checks on packaging-related files without a full Rust build. This ensures early detection of issues in workflow syntax, shell scripts, and metadata files.

**Key Features:**
*   **Static Analysis:** Uses `actionlint` for GitHub Actions workflow syntax, `shellcheck` for shell scripts, and PowerShell parsing for `.ps1` scripts [`.github/workflows/packaging-lint.yml:33-46`]().
*   **Metadata Validation:** Validates XML files (WiX, macOS plists, Linux metadata), desktop entry files (`.desktop`), and AppStream metadata using `xmllint`, `desktop-file-validate`, and `appstreamcli` [`.github/workflows/packaging-lint.yml:47-57`]().
*   **Flatpak Manifest Check:** Verifies the Flatpak manifest YAML structure [`.github/workflows/packaging-lint.yml:57`]().

Sources: [`.github/workflows/packaging-lint.yml:1-58`]()

## Packaging Scripts and Tools

LightCraft uses a combination of platform-specific scripts and third-party tools for packaging.

### Windows Packaging

The `packaging/windows/package.ps1` script [`.packaging/windows/package.ps1:1-126`]() is responsible for building, signing, and packaging LightCraft for Windows.

**Outputs:**
*   `lightcraft-<version>-windows-<arch>.msi`: A per-machine installer created with WiX.
*   `lightcraft-<version>-windows-<arch>-portable.zip`: A portable zip containing `lightcraft.exe` and `lightcraft-cli.exe`.

**Process:**
1.  **Version Resolution:** Reads the version from `Cargo.toml` or `LIGHTCRAFT_VERSION` environment variable [`.packaging/windows/package.ps1:36-46`]().
2.  **Static CRT Linking:** Sets `RUSTFLAGS` to link the C runtime statically, eliminating the need for the Visual C++ redistributable [`.packaging/windows/package.ps1:61-62`]().
3.  **Build:** Invokes `cargo build --release` for the specified target architecture (`x86_64-pc-windows-msvc`, `i686-pc-windows-msvc`, `aarch64-pc-windows-msvc`) [`.packaging/windows/package.ps1:65`]().
4.  **PE Header Validation:** Checks the PE headers of `lightcraft.exe` and `lightcraft-cli.exe` to ensure correct machine architecture and subsystem (GUI for app, console for CLI) [`.packaging/windows/package.ps1:70-85`]().
5.  **Code Signing:** Calls `sign.ps1` to sign the executables and the MSI installer [`.packaging/windows/package.ps1:91`][`.packaging/windows/package.ps1:102`]().
6.  **MSI Creation:** Uses WiX Toolset v5 (`wix build`) with `lightcraft.wxs` to generate the MSI installer [`.packaging/windows/package.ps1:95-99`]().
7.  **Portable Zip Creation:** Creates a zip archive containing the executables and license files [`.packaging/windows/package.ps1:104-115`]().
8.  **CLI Smoke Test:** Runs `lightcraft-cli --version` if the host architecture matches the build architecture [`.packaging/windows/package.ps1:119-122`]().

#### WiX Installer (`lightcraft.wxs`)

The `packaging/windows/lightcraft.wxs` file [`.packaging/windows/lightcraft.wxs:1-60`]() defines the Windows Installer (MSI) package using WiX Toolset v5.

**Key Elements:**
*   **Package Metadata:** Defines `Name`, `Manufacturer`, `Version`, `UpgradeCode`, and `Scope` (per-machine) [`.packaging/windows/lightcraft.wxs:12-19`]().
*   **Major Upgrade:** Allows same-version upgrades, useful for pre-release versions [`.packaging/windows/lightcraft.wxs:22-23`]().
*   **Icon and Properties:** Sets the application icon and various ARP (Add/Remove Programs) properties [`.packaging/windows/lightcraft.wxs:27-31`]().
*   **Directory Structure:** Installs into `ProgramFiles6432Folder\LightCraft` [`.packaging/windows/lightcraft.wxs:33-35`]().
*   **Components:**
    *   `LightcraftApp`: Installs `lightcraft.exe`, creates a Start Menu shortcut, and registers an App Path [`.packaging/windows/lightcraft.wxs:45-53`]().
    *   `LightcraftCli`: Installs `lightcraft-cli.exe` [`.packaging/windows/lightcraft.wxs:55-57`]().

Sources: [`.packaging/windows/package.ps1:1-126`](), [`.packaging/windows/lightcraft.wxs:1-60`]()

### Web Packaging

The `packaging/web/package.sh` script [`.packaging/web/package.sh:1-38`]() builds the browser version of LightCraft and packages it into a zip file.

**Process:**
1.  **Build:** Calls `cargo xtask web` to build the WebAssembly (WASM) application [`.packaging/web/package.sh:15`](). This command generates the static site files in `$CARGO_TARGET_DIR/web`.
2.  **URL Validation:** Checks `index.html` for root-absolute URLs, ensuring the site works under any URL prefix [`.packaging/web/package.sh:21-24`]().
3.  **Staging:** Copies the generated web assets into a temporary directory [`.packaging/web/package.sh:28-29`]().
4.  **Server Configs:** Includes sample server configuration files (`_headers`, `.htaccess`) and a `HOSTING.md` guide [`.packaging/web/package.sh:31-32`]().
5.  **Zip Creation:** Compresses the staged files into `lightcraft-web-<version>.zip` [`.packaging/web/package.sh:36`]().

#### Web Hosting Considerations

The `packaging/web/README.md` [`.packaging/web/README.md:1-108`]() and accompanying configuration files (`_headers` [`.packaging/web/_headers:1-10`](), `.htaccess` [`.packaging/web/.htaccess:1-15`]()) provide essential guidelines for hosting the LightCraft web application.

**Key Requirements:**
*   **MIME Types:** `.wasm` must be served as `application/wasm`, `.js` as `text/javascript` [`.packaging/web/README.md:31-32`]().
*   **Compression:** Gzip or Brotli compression for `.wasm`, `.js`, and `.html` is highly recommended to reduce download size [`.packaging/web/README.md:34-36`]().
*   **Caching:** `Cache-Control: no-cache` should be used for `index.html`, `.js`, and `.wasm` to prevent browsers from serving outdated versions after an upgrade [`.packaging/web/README.md:38-41`]().
*   **HTTPS:** A secure context (`https://`) is required for browser storage (OPFS), module workers, and clipboard access [`.packaging/web/README.md:43-45`]().
*   **URL Options:** The web app supports URL parameters like `?workers=N`, `?store=idb`, `?store=memory`, and `?reset` to control rendering workers, storage backend, and library reset [`.packaging/web/README.md:97-108`]().

Sources: [`.packaging/web/package.sh:1-38`](), [`.packaging/web/README.md:1-108`](), [`.packaging/web/_headers:1-10`](), [`.packaging/web/.htaccess:1-15`]()

---

# Page: Assets, Branding & Licensing

# 6.3. Assets, Branding & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)
- [NOTICE](NOTICE)
- [assets/ATTRIBUTION.md](assets/ATTRIBUTION.md)
- [assets/fonts/BIZUDMincho-Regular.ttf](assets/fonts/BIZUDMincho-Regular.ttf)
- [assets/fonts/OFL-BIZUDMincho.txt](assets/fonts/OFL-BIZUDMincho.txt)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [docs/brand/LICENSE-brand.txt](docs/brand/LICENSE-brand.txt)
- [docs/brand/artcraft-logo-white.png](docs/brand/artcraft-logo-white.png)
- [docs/brand/artcraft-logo-white.svg](docs/brand/artcraft-logo-white.svg)
- [docs/brand/artcraft-logo.png](docs/brand/artcraft-logo.png)
- [docs/brand/artcraft-logo.svg](docs/brand/artcraft-logo.svg)
- [docs/brand/artcraft-mark-black.png](docs/brand/artcraft-mark-black.png)
- [docs/brand/artcraft-mark-black.svg](docs/brand/artcraft-mark-black.svg)
- [docs/brand/artcraft-mark.png](docs/brand/artcraft-mark.png)
- [docs/brand/artcraft-mark.svg](docs/brand/artcraft-mark.svg)
- [docs/images/ba-blue-marble.jpg](docs/images/ba-blue-marble.jpg)
- [docs/images/ba-earthrise.jpg](docs/images/ba-earthrise.jpg)
- [docs/images/ba-migrant-mother.jpg](docs/images/ba-migrant-mother.jpg)
- [docs/images/ba-tetons.jpg](docs/images/ba-tetons.jpg)
- [docs/images/bw-split.jpg](docs/images/bw-split.jpg)
- [docs/images/crop-tetons.jpg](docs/images/crop-tetons.jpg)
- [docs/images/curve-tetons.jpg](docs/images/curve-tetons.jpg)
- [docs/images/grading-migrant-mother.jpg](docs/images/grading-migrant-mother.jpg)
- [docs/images/grid-demo.jpg](docs/images/grid-demo.jpg)
- [docs/images/grid-pd.jpg](docs/images/grid-pd.jpg)
- [docs/showcase/README.md](docs/showcase/README.md)
- [docs/showcase/demo.jsonl](docs/showcase/demo.jsonl)

</details>



This page details the various assets used within the LightCraft project, including fonts, application icons, brand marks, and the associated licensing. It also covers the project's overall licensing model and how attribution is handled for third-party components.

## Fonts and Licensing (OFL)

LightCraft utilizes several fonts, primarily for its user interface. These fonts are carefully selected to ensure a consistent and readable experience across different platforms. All fonts included in the project are licensed under the SIL Open Font License (OFL) 1.1, which permits free use, study, modification, and redistribution, provided certain conditions are met, such as not selling the fonts by themselves and retaining the original license.

The primary fonts used are:
*   **Inter**: Used for general proportional text. The regular and semi-bold variants are included. [assets/ATTRIBUTION.md:11]()
*   **BIZ UDMincho**: Used for Japanese proportional text. [assets/ATTRIBUTION.md:12]()
*   **BIZ UDPGothic**: Used for Japanese proportional text, with regular and bold variants. [assets/ATTRIBUTION.md:24]()

The font files are embedded directly into the `ui-egui` crate during compilation using `include_bytes!`. The `install_fonts` function in `crates/ui-egui/src/theme.rs` is responsible for loading these fonts into the egui context. [crates/ui-egui/src/theme.rs:109-124]()

### Font Loading Process

```mermaid
graph TD
    A[LightcraftApp Initialization] --> B{Call install_fonts};
    B --> C[Load Inter-Regular.ttf];
    C --> D[Load Inter-SemiBold.ttf];
    D --> E[Load BIZUDPGothic-Regular.ttf];
    E --> F[Load BIZUDPGothic-Bold.ttf];
    F --> G[Create FontDefinitions];
    G --> H[Insert "Inter" FontData];
    H --> I[Insert "Inter-SemiBold" FontData];
    I --> J[Insert "Japanese" FontData];
    J --> K[Insert "Japanese-Bold" FontData];
    K --> L[Configure Proportional Font Family];
    L --> M[Configure Semibold Font Family];
    M --> N[Configure Monospace Font Family];
    N --> O[Set Fonts in egui Context];
    O --> P[Fonts Available for UI Rendering];

    subgraph Font Files
        C -- "assets/fonts/Inter-Regular.ttf" --> H;
        D -- "assets/fonts/Inter-SemiBold.ttf" --> I;
        E -- "assets/fonts/BIZUDPGothic-Regular.ttf" --> J;
        F -- "assets/fonts/BIZUDPGothic-Bold.ttf" --> K;
    end
```
**Description:** This diagram illustrates the process of loading and installing fonts within the LightCraft application. The `install_fonts` function is called during application initialization, which then loads various font files using `include_bytes!` and configures them within the egui context for use in the UI.
Sources: [crates/ui-egui/src/theme.rs:109-124]()

## Application Icons and Brand Marks

The LightCraft application icon, featuring a lynx, is an original work created by the project owner and vectorized into an SVG. [assets/ATTRIBUTION.md:14]() This SVG is then used to generate various PNG, ICNS, and ICO files for different platforms by the `packaging/icons.sh` script. [assets/ATTRIBUTION.md:14]()

The project also includes brand marks for "ArtCraft", which is the team behind LightCraft. These brand marks (wordmark and logo) are original work and are explicitly noted as not open source, covered by a separate trademark license. [assets/ATTRIBUTION.md:22](), [NOTICE:6-8]()

## ATTRIBUTION/NOTICE

A comprehensive `ATTRIBUTION.md` file is maintained in the `assets/` directory. [assets/ATTRIBUTION.md:1-23]() This file lists every asset shipped with the repository, including its path, asset name, creator, source, license, date added, and any modifications. The `cargo xtask assets` command, part of the continuous integration (CI) process, verifies that all assets are properly attributed and licensed. [assets/ATTRIBUTION.md:5-7]()

The `NOTICE` file provides a high-level overview of the project's copyright and licensing, along with a summary of third-party material and their respective licenses. [NOTICE:1-20]() It explicitly states the dual MIT/Apache-2.0 licensing for LightCraft itself and highlights the proprietary nature of the ArtCraft brand marks. [NOTICE:2-8]()

## Dual MIT/Apache-2.0 License

The LightCraft codebase is licensed under a dual MIT License or Apache License, Version 2.0. This allows users to choose the license that best suits their needs. The full text of these licenses is provided in `LICENSE-MIT` and `LICENSE-APACHE` respectively. [NOTICE:3-4]()

## Documentation Images and Showcase

The `docs/images/` directory contains various images used in the project's documentation. Many of these are original application screenshots captured using the `docs/showcase/` scripts. [assets/ATTRIBUTION.md:21]()

Additionally, several iconic public domain photographs are used within the documentation and for showcasing LightCraft's image processing capabilities. These include:
*   "The Tetons and the Snake River" by Ansel Adams [assets/ATTRIBUTION.md:17]()
*   "Migrant Mother" by Dorothea Lange [assets/ATTRIBUTION.md:18]()
*   "Earthrise" by NASA / Bill Anders [assets/ATTRIBUTION.md:19]()
*   "The Blue Marble" by NASA, Apollo 17 crew [assets/ATTRIBUTION.md:20]()

These public domain images are often shown as "before and after" examples or within grid views to demonstrate the application's features. For instance, `docs/images/grid-pd.jpg` shows a grid of these public domain images. [docs/images/grid-pd.jpg:1-74]() Other examples include `docs/images/crop-tetons.jpg` [docs/images/crop-tetons.jpg:1-79](), `docs/images/grading-migrant-mother.jpg` [docs/images/grading-migrant-mother.jpg:1-79](), `docs/images/curve-tetons.jpg` [docs/images/curve-tetons.jpg:1-79](), `docs/images/ba-migrant-mother.jpg` [docs/images/ba-migrant-mother.jpg:1-79](), and `docs/images/ba-blue-marble.jpg` [docs/images/ba-blue-marble.jpg:1-79]().

### Showcase Image Generation

The `docs/showcase/` directory contains scripts and data (`demo.jsonl`) used to generate these showcase images and application screenshots. The `README.md` in this directory would typically detail how these images are created and updated.

```mermaid
graph TD
    A[Public Domain Images] --> B[docs/images/grid-pd.jpg];
    A --> C[docs/images/crop-tetons.jpg];
    A --> D[docs/images/grading-migrant-mother.jpg];
    A --> E[docs/images/curve-tetons.jpg];
    A --> F[docs/images/ba-migrant-mother.jpg];
    A --> G[docs/images/ba-blue-marble.jpg];

    H[LightCraft Application] --> I[Screenshot Capture];
    I --> J[docs/images/*.jpg (UI Screenshots)];

    K[docs/showcase/demo.jsonl] --> L[docs/showcase/README.md];
    L --> M[Showcase Generation Scripts];
    M --> J;

    subgraph Image Sources
        A["Ansel Adams, Dorothea Lange, NASA (Public Domain)"]
        H["LightCraft Contributors (Original Work)"]
    end

    subgraph Documentation Assets
        B; C; D; E; F; G; J;
    end
```
**Description:** This diagram illustrates the origin and generation of images used in the LightCraft documentation. Public domain images are directly included, while UI screenshots are generated from the LightCraft application itself, often using scripts defined in `docs/showcase/`.
Sources: [assets/ATTRIBUTION.md:17-21](), [docs/images/grid-pd.jpg:1-74](), [docs/images/crop-tetons.jpg:1-79](), [docs/images/grading-migrant-mother.jpg:1-79](), [docs/images/curve-tetons.jpg:1-79](), [docs/images/ba-migrant-mother.jpg:1-79](), [docs/images/ba-blue-marble.jpg:1-79]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [apps/lightcraft-cli/Cargo.toml](apps/lightcraft-cli/Cargo.toml)
- [clippy.toml](clippy.toml)
- [crates/engine/src/cmd/library.rs](crates/engine/src/cmd/library.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/files.rs](crates/engine/src/files.rs)
- [crates/engine/src/guard.rs](crates/engine/src/guard.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/library.rs](crates/engine/src/library.rs)
- [crates/engine/src/media.rs](crates/engine/src/media.rs)
- [crates/engine/src/tests_import.rs](crates/engine/src/tests_import.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [docs/parity.md](docs/parity.md)

</details>



This page defines key terms used within the LightCraft codebase, providing technical explanations, implementation details, and code pointers to aid understanding for developers.

## Session
The central state object in LightCraft's engine, encapsulating the current library, user selections, filters, undo/redo history, and various caches. All user-visible actions are processed through a `Session`. It manages the `Catalog`, `LibrarySource`, `Filter`, `Sort`, and `Selection` of photos.
The `Session` struct holds references to the `Catalog`, `LibrarySource`, `Filter`, `Sort`, `Selection`, and manages the `undo` and `redo` stacks. It also contains the `MediaCache` for image data.
The `Session::execute` method is the primary entry point for all commands, whether from the UI, CLI, or control channel.
- **Key fields**:
    - `catalog`: The underlying photo catalog. [crates/engine/src/lib.rs:109]()
    - `source`: The current `LibrarySource` (e.g., "All Photos", a specific album, or a folder). [crates/engine/src/lib.rs:110]()
    - `filter`: The active `Filter` applied to the `source`. [crates/engine/src/lib.rs:111]()
    - `sort`: The current `Sort` order for photos. [crates/engine/src/lib.rs:112]()
    - `selection`: The currently selected photos. [crates/engine/src/lib.rs:113]()
    - `undo`, `redo`: Stacks of `UndoEntry` for managing changes. [crates/engine/src/lib.rs:123-124]()
    - `media`: The `MediaCache` for decoded image data. [crates/engine/src/lib.rs:145]()
    - `library`: An optional `library::Library` struct representing the persistent library on disk. [crates/engine/src/lib.rs:154]()

```mermaid
graph TD
    A[User Action] --> B{Session::execute(CommandSpec, params)};
    B --> C{Command Dispatch};
    C --> D[Command Logic (e.g., library.import, develop.set)];
    D -- Mutates --> E[Catalog];
    D -- Mutates --> F[Session State (selection, filter, sort, undo/redo)];
    E -- Generates --> G[Op (for Journal)];
    G --> H[Session::commit];
    H --> I[Journal (persistence)];
    I -- Updates --> J[Library Files (catalog.snap, catalog.log)];
    F -- Updates --> K[UI (re-renders based on Session state)];
```
Sources: [crates/engine/src/lib.rs:1-10](), [crates/engine/src/lib.rs:105-166]()

## CommandSpec
A struct that defines a single executable action within the LightCraft engine. Every user-visible action, from applying a develop setting to creating an album, is represented by a `CommandSpec`. These are registered and dispatched by `Session::execute`.
A `CommandSpec` includes an `id`, `label`, `menu` path, optional `shortcut`, `params` description, an `enabled` predicate (a function that determines if the command can be run), and the `run` function itself.
- **Definition**: `crates/engine/src/cmd/mod.rs:40-53`
- **Registry**: All `CommandSpec` instances are collected in `command_specs()` [crates/engine/src/cmd/mod.rs:114-145]().
- **Usage**: `Session::execute` looks up the `CommandSpec` by its `id` and then calls its `run` function if `enabled` returns `Ok`.

```mermaid
graph TD
    A[User Input (UI, CLI, MCP)] --> B{Command ID, Params};
    B --> C[Session::execute(id, params)];
    C --> D{find_command(id)};
    D -- Returns --> E[CommandSpec];
    E --> F{CommandSpec::enabled(Session)};
    F -- If Ok --> G{CommandSpec::run(Session, params)};
    F -- If Err --> H[EngineError::Disabled];
    G -- May return --> I[Result<Value, EngineError>];
    G -- May generate --> J[Op];
    J --> K[Session::commit];
```
Sources: [crates/engine/src/cmd/mod.rs:40-53](), [crates/engine/src/cmd/mod.rs:114-145](), [crates/engine/src/lib.rs:1-10]()

## Op
An atomic, reversible operation that modifies the `Catalog`. All changes to the `Catalog` are represented as `Op`s, which are then recorded in the `Journal` for persistence and undo/redo functionality.
`Op` is an enum defined in `lightcraft_catalog` crate, representing various changes like adding/removing photos, updating metadata, or modifying develop settings.
- **Usage**: When a `CommandSpec` modifies the `Catalog`, it generates one or more `Op`s. These `Op`s are then passed to `Session::commit` [crates/engine/src/cmd/library.rs:123]() to be applied to the in-memory `Catalog` and recorded in the `Journal`.
- **Undo/Redo**: Each `UndoEntry` contains an `Op` and its inverse, allowing changes to be reversed. [crates/engine/src/lib.rs:73-79]()
Sources: [crates/engine/src/lib.rs:73-79](), [crates/engine/src/cmd/library.rs:123]()

## Journal
The persistent log of all `Op`s applied to the `Catalog`. It ensures data integrity and provides the basis for undo/redo. The `Journal` is stored on disk as `catalog.log` and `catalog.snap` files within the library directory.
The `Journal` is part of the `lightcraft_catalog` crate. It records `Op`s and periodically compacts them into snapshots to optimize performance and storage.
- **Persistence**: `Session::commit` writes `Op`s to the `Journal`, which then handles writing them to disk. [crates/engine/src/lib.rs:143-144]()
- **Torn-append safety**: The journal is designed to be resilient to crashes, ensuring that at most the command in flight is lost. [crates/engine/src/library.rs:16-17]()
- **Compaction**: The `Journal` compacts its log into a snapshot (`catalog.snap`) when it grows, or on `Session::close_library`. [crates/engine/src/library.rs:20-22]()
Sources: [crates/engine/src/library.rs:1-23](), [crates/engine/src/lib.rs:143-144]()

## LibrarySource
An enum defining the current view or source of photos in the library. This determines which photos are displayed in the UI.
- **Variants**: Examples include `AllPhotos`, `Album`, `Folder`, `QuickCollection`, `SmartAlbum`, etc.
- **Usage**: The `Session::source` field [crates/engine/src/lib.rs:110]() holds the currently active `LibrarySource`. Commands like `library.source` [crates/engine/src/tests_import.rs:127]() allow changing this view.
Sources: [crates/engine/src/lib.rs:110](), [crates/engine/src/tests_import.rs:127]()

## Virtual Copy
A non-destructive duplicate of a photo that shares the same original image data but has independent develop settings. This allows for multiple versions of an edit without duplicating the raw file.
- **Implementation**: A virtual copy is represented by a new `PhotoId` in the `Catalog` but points to the same underlying `Source` file. Its `DevelopSettings` are distinct.
- **Command**: The `photo.createVirtualCopy` command creates a new virtual copy.

## Smart Preview
A smaller, DNG-based proxy of an original raw file, used when the original is offline or for faster rendering. Smart Previews contain enough information to allow most develop adjustments.
- **Storage**: Smart Previews are stored in a dedicated directory, typically `Smart Previews` within the library. [crates/engine/src/library.rs:154]()
- **Usage**: When an original file is unavailable (e.g., external drive disconnected), LightCraft can fall back to using its Smart Preview. [crates/engine/src/media.rs:107-114]()
- **Loading**: `crate::smart::load` is used to load a Smart Preview. [crates/engine/src/media.rs:133]()
Sources: [crates/engine/src/media.rs:107-114](), [crates/engine/src/media.rs:133](), [crates/engine/src/library.rs:154]()

## Slot
In the UI rendering context, a `Slot` refers to a position or container for displaying an image. This is particularly relevant for managing textures and rendering surfaces efficiently.
- **UI Renderer**: The UI renderer uses slots to manage where rendered images are displayed, especially in views like the grid or filmstrip.
- **Texture Management**: `Renderer slots` are part of the UI's texture management, allowing for efficient updates and reuse of GPU resources.

## StageCache
A cache within the image processing pipeline that stores intermediate results of develop stages. This helps optimize rendering by avoiding redundant computations when only a portion of the pipeline changes.
- **Location**: `lightcraft_pipeline::StageCache` [crates/engine/src/media.rs:23]()
- **Purpose**: Improves performance by caching results of expensive operations, especially when interactively adjusting sliders.
Sources: [crates/engine/src/media.rs:23]()

## Loupe
The detailed, single-photo view in the LightCraft UI, where users perform most of their develop adjustments. It displays the image at a higher resolution than the grid or filmstrip.
- **UI Command**: `view.detail` [crates/ui-egui/src/menus.rs:21]()
- **Rendering**: The `MediaCache` stores `Preview` level sources (up to 2560px) for the loupe. [crates/engine/src/media.rs:3-4]()
Sources: [crates/ui-egui/src/menus.rs:21](), [crates/engine/src/media.rs:3-4]()

## Filmstrip
A horizontal strip of thumbnails, typically at the bottom of the UI, showing a subset of photos from the current `LibrarySource`. It allows quick navigation between photos while in the Loupe view.
- **UI Command**: `view.filmstrip` [crates/ui-egui/src/menus.rs:29]()
- **Rendering**: Uses `Thumb` level sources (up to 512px) from the `MediaCache`. [crates/engine/src/media.rs:2-3]()
Sources: [crates/ui-egui/src/menus.rs:29](), [crates/engine/src/media.rs:2-3]()

## CanvasMap
A mapping between screen coordinates and image coordinates, essential for interactive tools like brushes, gradients, and spot removal. It translates UI interactions into image-relative operations.
- **Usage**: Used by masking and local adjustment tools to ensure that user input on the screen is correctly applied to the underlying image data, regardless of zoom level or image orientation.

## Soft Proofing
A feature that simulates how an image will appear when printed or displayed on a different device, based on a specified output profile. This helps users make adjustments to ensure their images look as intended in the final output.
- **UI Command**: `view.softProof` [crates/ui-egui/src/menus.rs:45]()
Sources: [crates/ui-egui/src/menus.rs:45]()

## XMP sidecar
An external `.xmp` file stored alongside an image file (e.g., `image.raw` and `image.xmp`). It contains metadata and develop settings for the image, allowing non-destructive editing and interoperability with other applications.
- **Persistence**: `XmpPrefs` in the `Session` [crates/engine/src/lib.rs:156]() controls how XMP sidecars are handled (e.g., whether to read/write them automatically). These preferences are persisted in `prefs.json`. [crates/engine/src/library.rs:129]()
- **Metadata**: `lightcraft_meta::extract` can read XMP data from files. [crates/engine/src/files.rs:101]()
Sources: [crates/engine/src/lib.rs:156](), [crates/engine/src/library.rs:129](), [crates/engine/src/files.rs:101]()

## Case-only respelling
A file system operation where a file or directory is renamed only by changing its casing (e.g., `image.jpg` to `Image.jpg`). This is a common operation on case-insensitive file systems (like macOS or Windows) but can be problematic on case-sensitive ones (like Linux).
- **`MoveFs`**: The `MoveFs` utility handles file system operations, including case-only respelling, ensuring cross-platform compatibility.

## MoveFs
A utility for performing file system operations (move, rename, copy, delete) in a robust and cross-platform manner, handling edge cases like case-only respelling and ensuring atomicity where possible.
- **Purpose**: Provides a reliable abstraction over native file system operations, especially important for managing original image files during import or renaming.

## Tier/P0-OOS
A classification system used in the `docs/parity.md` document to prioritize features based on their importance and scope relative to Adobe Lightroom.
- **Tiers**:
    - **P0**: Core features, essential for basic functionality.
    - **P1**: Important parity features, crucial for a complete Lightroom alternative.
    - **P2**: Later, AI, or niche features.
    - **OOS**: Out of scope.
- **Usage**: Developers use this classification to pick work from the "Top gaps" list. [docs/parity.md:9-10]()
Sources: [docs/parity.md:9-10]()

## Control Channel
A JSON-lines based communication interface that allows external agents (like AI or automated testing scripts) to interact with LightCraft. It enables programmatic control of the UI and engine.
- **Usage**: Used for headless testing, automation, and driving the application programmatically. [README.md:17]()
- **UI Commands**: The control channel can dispatch `UI_COMMANDS` [crates/ui-egui/src/menus.rs:1-2]() and engine commands.
Sources: [README.md:17](), [crates/ui-egui/src/menus.rs:1-2]()

## MCP
**M**ulti-**C**raft **P**rotocol. A server-side component that allows LightCraft to be driven by external agents, enabling advanced automation and integration with other Crafting Apps. It's a higher-level abstraction built on top of the control channel.
- **Purpose**: Facilitates automated testing, scripting, and integration within the broader ArtCraft ecosystem. [README.md:17]()
- **CLI**: The `lightcraft-cli` can act as an MCP tool surface.
Sources: [README.md:17]()

## OPFS
**O**rigin **P**rivate **F**ile**S**ystem. A browser API that provides a persistent, private file system for web applications. In LightCraft's WASM build, OPFS is used to store the library files (catalog, presets, etc.) persistently in the browser.
- **Web Frontend**: The web (WASM) frontend uses OPFS (or IndexedDB) for storage. [crates/engine/src/library.rs:14-15]()
Sources: [crates/engine/src/library.rs:14-15]()

## WorkGate
A mechanism to manage concurrent work, particularly in the context of rendering or background tasks. It ensures that resources are not over-utilized and that tasks are processed efficiently.

## RenderCacheVersion
A constant integer that is incremented whenever the image processing pipeline's output changes in a way that invalidates previously cached renders (e.g., thumbnails, previews).
- **Purpose**: Ensures that cached images are regenerated when the rendering logic or quality changes, preventing stale or incorrect displays.
- **Definition**: `pub const RENDER_CACHE_VERSION: u64 = 7;` [crates/engine/src/media.rs:29]()
Sources: [crates/engine/src/media.rs:29]()

## Scene-referred
An image processing approach where adjustments are applied to image data that represents the light captured by the camera, before any tone mapping or display-specific transformations. This preserves highlight and shadow detail and maintains color integrity throughout the pipeline.
- **Pipeline**: LightCraft's image processing pipeline is scene-referred, wide-gamut, and uses 32-bit float precision. [README.md:69-70]()
Sources: [README.md:69-70]()

## Auto Sync
A feature that automatically applies develop settings changes made to the active photo to all other selected photos. Only the specific settings that were changed are synchronized.
- **Session Field**: `pub auto_sync: bool` in `Session` [crates/engine/src/lib.rs:107]() controls this behavior.
Sources: [crates/engine/src/lib.rs:107]()

## Quick Collection
A temporary collection of photos that can be quickly populated and cleared. It's useful for short-term organization or for gathering photos for a specific task without creating a permanent album.
- **Implementation**: Managed as a special `LibrarySource` variant.

## Assisted Culling
A workflow feature that helps users quickly review and select (cull) photos, often by automatically advancing to the next photo after an action (like flagging or rating).
- **`advance_if`**: The `advance_if` helper function [crates/engine/src/cmd/library.rs:132]() is used by commands to optionally advance the selection after an action.
Sources: [crates/engine/src/cmd/library.rs:132]()

## Headless
Refers to running LightCraft without a graphical user interface. This mode is typically used for automation, batch processing, or server-side operations.
- **Control Channel**: The control channel enables headless operation by providing a programmatic interface.
- **CLI**: `lightcraft-cli` can perform headless batch operations.
Sources: [README.md:17]()

## Parity ledger
The `docs/parity.md` document, which serves as a living checklist of every Lightroom feature LightCraft aims to match. It tracks the status (done, partial, missing, out of scope) and provides evidence (command IDs, control IDs, source files) for each feature.
- **Purpose**: Guides development, tracks progress, and ensures comprehensive feature coverage.
- **Tools**: `cargo xtask parity` checks the validity of entries in the ledger. [docs/parity.md:16]()
Sources: [docs/parity.md:1-16]()