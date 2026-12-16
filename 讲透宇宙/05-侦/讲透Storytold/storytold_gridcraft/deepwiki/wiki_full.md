# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)

</details>



GridCraft is a high-performance, clean-room reimplementation of Microsoft Excel built entirely in Rust [README.md:13-19](). Designed for speed, safety, and agent-driven workflows, it runs natively across macOS, Windows, Linux, and FreeBSD, as well as in the browser via WebAssembly [README.md:17-18](). 

This page serves as the high-level parent reference for the GridCraft codebase architecture, workspace organization, and core capabilities. Detailed technical information is delegated to the child pages linked throughout.

---

## Workspace Layout & Architecture Overview

The GridCraft repository is structured as a Cargo workspace containing modular core libraries, UI components, application binaries, and build automation tasks [Cargo.toml:1-4](). The codebase is partitioned into strict dependency tiers (L0 through L7) to maintain clear boundaries between data models, calculation logic, file parsing, and frontends.

```mermaid
graph TD
    subgraph "L7 Application & Interfaces"
        A1["gridcraft (Desktop App)"]:::node
        A2["gridcraft-web (Wasm App)"]:::node
        A3["gridcraft-cli (CLI Tool)"]:::node
        A4["gridcraft-mcp (MCP Server)"]:::node
    end
    subgraph "L3-L6 Engine & UI"
        B1["gridcraft-ui-egui"]:::node
        B2["gridcraft-engine"]:::node
        B3["gridcraft-xlsx"]:::node
        B4["gridcraft-pdf"]:::node
        B5["gridcraft-chart"]:::node
    end
    subgraph "L0-L2 Core & Calc"
        C1["gridcraft-core"]:::node
        C2["gridcraft-numfmt"]:::node
        C3["gridcraft-formula"]:::node
        C4["gridcraft-functions"]:::node
        C5["gridcraft-model"]:::node
        C6["gridcraft-calc"]:::node
    end
    
    A1 --> B1
    A1 --> B2
    A2 --> B1
    A3 --> B2
    A4 --> B2
    B1 --> B2
    B2 --> C5
    B2 --> C6
    B3 --> C5
    B4 --> C5
    B5 --> C5
    C6 --> C5
    C5 --> C3
    C5 --> C4
    C4 --> C3
    C3 --> C1
    C2 --> C1

    classDef node stroke:#000,stroke-width:1px;
```
*Figure 1: Workspace dependency topology illustrating crate relationships from L0 core primitives to L7 applications.*

Sources: `Cargo.toml:1-27`

For a thorough breakdown of the L0-L7 dependency tiers and boundary enforcement via `cargo xtask layers`, see [Crate Layering Architecture](#1.3).

---

## Key Capabilities

GridCraft provides a broad feature set designed to match and exceed traditional spreadsheet workflows while remaining fully extensible by automated agents [ROADMAP.md:3-5]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NS1["Excel Compatibility"]:::node
        NS2["Copy-on-Write Workbook"]:::node
        NS3["Agent-Native Control Channel"]:::node
    end
    subgraph "CodeEntitySpace"
        CE1["crates/xlsx"]:::node
        CE2["crates/model"]:::node
        CE3["crates/mcp & crates/engine"]:::node
    end
    
    NS1 --> CE1
    NS2 --> CE2
    NS3 --> CE3

    classDef node stroke:#000,stroke-width:1px;
```
*Mapping natural language feature descriptions to underlying code entities.*

Sources: `Cargo.toml:15-26`, `README.md:79-96`

Key capabilities include:
- **Comprehensive Formula Engine:** A dependency-graph calculation engine supporting dynamic arrays (`#SPILL!`), 500+ worksheet functions, and advanced lambdas (`LET`, `LAMBDA`, `MAP`, `REDUCE`, `SCAN`, `BYROW`, `BYCOL`, `MAKEARRAY`) [ROADMAP.md:68-73]().
- **Native XLSX & Round-Tripping:** Full fidelity reading and writing of styles, themes, formulas, conditional formatting, tables, charts, pivot tables, and print settings [README.md:84-86]().
- **Copy-on-Write (CoW) Workbook Model:** Efficient memory utilization and near-zero cost undo snapshots powered by structural sharing in `crates/model` [README.md:91-92]().
- **Agent-Native Architecture:** Every action (ribbon click, menu item, keystroke) is expressed as a formal command executable via the CLI, JSON control channel, or Model Context Protocol (`crates/mcp`) [README.md:93-94]().

---

## Build System & Getting Started

GridCraft targets Rust edition 2024 with a minimum supported Rust version (MSRV) of `1.90` [Cargo.toml:7-10](). The workspace includes development and release profiles with optimized settings for compilation speed and runtime performance [Cargo.toml:56-66]().

To build and run the native desktop shell or open sample workbooks, use Cargo [README.md:101-103]():
```sh
cargo run --release -p gridcraft                              # desktop app
cargo run --release -p gridcraft -- --sample sales            # open a sample
cargo run --release -p gridcraft -- book.xlsx                 # open a workbook
```

Sources: `Cargo.toml:1-67`, `README.md:100-103`

For detailed instructions on building web (Wasm/Trunk), desktop, and CLI targets, workspace configuration, lints, and dependency pinning, see [Getting Started & Build System](#1.1).

---

## Contributing & Project Conventions

Development within the GridCraft codebase adheres to strict engineering guidelines:
- **No-Panic Policy:** Unsafe code blocks are forbidden (`forbid(unsafe_code)`) [Cargo.toml:47-48](), and library crates avoid panics in favor of robust error handling (`thiserror`).
- **Clean-Room Design:** Re-implementations of spreadsheet specifications are written from functional requirements without proprietary reference code.
- **Command-Centric Design:** All UI interactions and headless mutations route through centralized command specs and sessions in `crates/engine`.

Sources: `Cargo.toml:47-48`, `README.md:13-19`

For complete guidelines on attribution requirements, coding conventions, and developer workflows, see [Contributing & Project Conventions](#1.2).

---

## Related Child Pages

- [Getting Started & Build System](#1.1)
- [Contributing & Project Conventions](#1.2)
- [Crate Layering Architecture](#1.3)

---

# Page: Getting Started & Build System

# Getting Started & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/parity.md](docs/parity.md)

</details>



## Purpose and Scope
This page details the build system, workspace configuration, compilation profiles, lints, and dependency management for GridCraft. It covers building and executing desktop, web (via `trunk`), and CLI targets, as well as leveraging workspace automation via cargo aliases and xtasks.

Sources: `Cargo.toml:1-12`, `.cargo/config.toml:1-3`

---

## Workspace Layout & Configuration
GridCraft is structured as a Cargo workspace with a resolver version of `"3"`, containing multiple internal crates under `crates/`, application binaries under `apps/`, and a workspace automation task runner under `xtask` [Cargo.toml:1-5]().

The workspace package specifies Rust edition 2024, Rust version 1.90, and standard licensing (`MIT OR Apache-2.0`) [Cargo.toml:6-12](). Internal crates are centrally pinned and declared under `[workspace.dependencies]` to ensure version alignment across sub-packages [Cargo.toml:13-27]().

```mermaid
graph TD
    subgraph Workspace["Cargo Workspace (Cargo.toml)"]
        Root[Workspace Root] --> Crates["crates/* (Core, Calc, Model, Engine, UI, etc.)"]
        Root --> Apps["apps/* (gridcraft, gridcraft-cli, gridcraft-web)"]
        Root --> Xtask["xtask (Build Automation)"]
    end

    subgraph Targets["Build & Execution Targets"]
        Apps --> Desktop["apps/gridcraft (Native Desktop)"]
        Apps --> Web["apps/gridcraft-web (WASM via Trunk)"]
        Apps --> CLI["apps/gridcraft-cli (Headless / MCP)"]
    end
```
*Figure 1: Workspace component hierarchy mapping workspace definitions to physical build targets.*

Sources: `Cargo.toml:1-27`

---

## Build Targets & Execution Commands
GridCraft provides three primary runtime targets corresponding to the applications defined in the workspace:

1. **Desktop Native Application (`apps/gridcraft`)**: Built using `eframe`/`egui` with native window decorations, file dialogs (`rfd`), and system clipboard support.
   - Run via: `cargo run -p gridcraft`
2. **Web Application (`apps/gridcraft-web` / WASM)**: Compiled to WebAssembly and served via `trunk`.
   - Run via: `trunk serve apps/gridcraft-web/index.html` (or equivalent target configuration)
3. **Command Line Interface (`apps/gridcraft-cli`)**: Headless runner supporting evaluation, script running, data catalog dumps, and the Model Context Protocol (MCP) server.
   - Run via: `cargo run -p gridcraft-cli -- --help`

Workspace configuration simplifies execution tasks by defining cargo aliases, such as invoking the task automation harness through `.cargo/config.toml` [.cargo/config.toml:1-2](). For instance, `cargo xtask` maps directly to running the `xtask` package [.cargo/config.toml:2]().

```mermaid
sequenceDiagram
    participant User as Developer
    participant Cargo as Cargo CLI
    participant Config as .cargo/config.toml
    participant Xtask as xtask Package

    User->>Cargo: cargo xtask ci
    Cargo->>Config: Read [alias] mapping
    Config->>Xtask: cargo run --package xtask -- ci
    Xtask-->>User: Execute quality gates & checks
```
*Figure 2: Execution flow for cargo xtask automation commands.*

Sources: `Cargo.toml:1-5`, `.cargo/config.toml:1-3`

---

## Profiles, Lints, and Dependency Pinning
To balance fast iteration times with high-performance numerical execution, GridCraft customizes Cargo build profiles and workspace-wide lints in the root configuration [Cargo.toml:47-66]().

### Lints
* **Unsafe Code**: Explicitly forbidden at the workspace level (`unsafe_code = "forbid"`) to enforce memory safety guarantees across clean-room calculation modules [Cargo.toml:47-48]().
* **Clippy Warnings**: `dbg_macro` and `todo` produce warnings, while common complex typing and argument limits are explicitly adjusted [Cargo.toml:50-55]().

### Profiles
* **Development (`[profile.dev]`)**: Configured with `opt-level = 1` for general code, while external dependencies (`[profile.dev.package."*"]`) are forced to `opt-level = 2` to accelerate numerical calculations during local debugging [Cargo.toml:56-60]().
* **Release (`[profile.release]`)**: Optimized for maximum execution speed with `opt-level = 3`, `lto = "thin"`, `codegen-units = 16`, and debug symbols disabled (`debug = 0`) [Cargo.toml:62-66]().

Sources: `Cargo.toml:47-67`

---

# Page: Contributing & Project Conventions

# Contributing & Project Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [AGENTS.md](AGENTS.md)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [CLAUDE.md](CLAUDE.md)
- [contributors/contributors.json](contributors/contributors.json)
- [contributors/people.toml](contributors/people.toml)
- [docs/contributors.md](docs/contributors.md)

</details>



## Purpose and Scope
This page documents the core engineering standards, project rules, asset attribution requirements, and contributor data handling for GridCraft. These conventions, established in `AGENTS.md`, `CLAUDE.md`, and `ATTRIBUTION.md`, govern all code modifications, architectural additions, and build-time validation gates across the workspace.

Sources: [AGENTS.md:1-6](), [ATTRIBUTION.md:1-5]()

---

## 1. Project Rules & Engineering Standards

GridCraft enforces strict safety and architectural standards to ensure zero data loss and deterministic behavior across all target platforms (macOS, Windows, Linux, BSD, and WASM).

### No-Panic & Safety Policy
To ensure user data is never lost due to unexpected panics, non-test code is bound by zero-tolerance compilation rules (`AGENTS.md:22-31`). 
- **Prohibited Constructs:** `unwrap()`, `expect()`, `panic()`, `unreachable()`, `todo()`, `unimplemented()`, and `unsafe` blocks are forbidden (`unsafe_code = "forbid"`).
- **Error Handling:** Errors must be propagated explicitly using `Result<T, E>` and the `?` operator.
- **Input Hostility:** Data derived from external sources (files, formulas, command payloads, MCP channels) must use safe accessors such as `.get()` instead of direct indexing, apply checked/saturating arithmetic, and bound large resource allocations (e.g., massive ranges, `REPT`, `SEQUENCE`).
- **Safety Net:** `Session::execute` acts as a last-resort guard that catches escaped panics and restores the workbook state, though this is treated as a containment mechanism rather than a license to panic.
- **Clippy Enforcements:** Crates deny panic macros and unwrap/expect calls via `#![deny(clippy::unwrap_used, clippy::expect_used, ...)]`.

Sources: [AGENTS.md:22-31]()

### Clean-Room Development
Microsoft Excel may be observed strictly in a black-box fashion: running the application, utilizing its user interface with synthetic datasets, and capturing window screenshots stored exclusively under `plan/excel/screenshots/` (`AGENTS.md:33`). Disassembling Office binaries, copying proprietary resources, or incorporating GPL/AGPL/LGPL codebases is strictly prohibited.

Sources: [AGENTS.md:33]()

### Command-Centric Architecture
User-visible behaviors and operations are implemented as discrete commands (`AGENTS.md:36`). Each command is registered in `crates/engine/src/cmd/*` and encapsulates metadata (`id`, label, ribbon path, shortcut, parameter documentation), an `enabled` predicate, and a `run` execution closure.
- **Identifiers:** Follow Excel ribbon identifiers (e.g., `home.bold`, `insert.chart`, `data.sortAscending`) alongside core primitive commands (`cell.set`, `selection.set`, `range.setValues`).
- **Programmatic Constraints:** Programmatic invocations via the control channel, CLI, or MCP server never open dialogs; empty parameters execute with defaults or return an explicit error.

Sources: [AGENTS.md:36-37]()

```mermaid
graph TD
  UserCall[""User Action / MCP Tool / CLI""] --> SessionExec[""Session::execute()""]
  SessionExec --> Guard[""Panic Guard & Recovery""]
  Guard --> CommandRegistry[""crates/engine/src/cmd/* Registry""]
  CommandRegistry --> CommandSpec[""CommandSpec (id, enabled, run)""]
  CommandSpec --> WorkbookModel[""crates/model & crates/calc Engine""]

  subs: [AGENTS.md:28-36]
```
*Figure 1: Command Execution Flow bridging external invocation interfaces to engine command specs.*

Sources: [AGENTS.md:28-36]()

---

## 2. Asset Attribution & Enforcement

GridCraft enforces a strict asset policy to eliminate proprietary third-party artwork, templates, and fonts (`ATTRIBUTION.md:1-6`).

### Asset Policy
- **Prohibited Assets:** No Microsoft, Adobe, Avid, or Autodesk iconography, images, artwork, fonts, templates, themes, or sample files are permitted.
- **Required Attribution:** Every non-code asset (images, icons, presets) must be listed in `ATTRIBUTION.md` detailing its author, source, and open-source license.
- **Automated Validation:** `cargo xtask assets` (integrated into `cargo xtask ci`) verifies that every asset file present in the repository contains a corresponding entry in `ATTRIBUTION.md`. Missing entries cause the build to fail.
- **Generated Art:** Art generated in code (such as the UI icon set in `crates/ui-egui/src/icons.rs`, themes in `crates/engine/src/cmd/view.rs`, and cell styles in `crates/engine/src/cmd/format.rs`) requires no static attribution file.

Sources: [ATTRIBUTION.md:1-7](), [AGENTS.md:13-20]()

```mermaid
graph TD
  BuildTask[""cargo xtask ci / cargo xtask assets""] --> CheckFiles[""Scan Repository Asset Files""]
  CheckFiles --> MatchAttribution[""Verify Entry in ATTRIBUTION.md""]
  MatchAttribution -->|Missing Entry| FailBuild[""Fail Build & Report Error""]
  MatchAttribution -->|Verified| PassBuild[""Proceed to Next Quality Gate""]

  subs: [ATTRIBUTION.md:3-5]
```
*Figure 2: Asset Validation Pipeline executed during continuous integration gates.*

Sources: [ATTRIBUTION.md:3-5]()

---

## 3. Contributor & AI Model Attribution Data

GridCraft maintains transparent contribution records compiled directly into the application binary for the **About** window (`docs/contributors.md:1-11`).

### Data Sources and Pipeline
Contribution statistics and credits are compiled from two primary sources:
1. **`contributors/contributors.json`:** Generated programmatically by `craftrules/scripts/contributors.py`, tracking commit counts, pull requests, lines added/deleted, and commit date ranges per GitHub username. This file must never be hand-edited (`docs/contributors.md:10-13`).
2. **`contributors/people.toml`:** An opt-in configuration file where individual contributors register their preferred display names, real names, and profile synchronizations (`contributors/people.toml:1-24`, `docs/contributors.md:14-18`).

### Compilation Process
During the build lifecycle, the UI crate's `build.rs` compiles `contributors.json` and `people.toml` directly into the binary executable and WASM bundle. No network requests or runtime disk lookups are performed to resolve contributor metadata (`docs/contributors.md:10-11`).

Sources: [contributors/contributors.json:1-61](), [contributors/people.toml:1-23](), [docs/contributors.md:1-23]()

```mermaid
graph TD
  PythonScript[""craftrules/scripts/contributors.py""] --> JsonData[""contributors/contributors.json""]
  UserPR[""Contributor PR""] --> TomlData[""contributors/people.toml""]
  JsonData --> BuildRs[""crates/ui-egui build.rs""]
  TomlData --> BuildRs
  BuildRs --> Binary[""Compiled Binary / WASM Bundle""]
  Binary --> AboutWindow[""About Window (Contributors / Models)""]

  subs: [docs/contributors.md:10-15, contributors/contributors.json:1-5]
```
*Figure 3: Contributor Data Compilation Pipeline from source tracking files to the UI About window.*

Sources: [docs/contributors.md:10-15](), [contributors/contributors.json:1-5]()

---

# Page: Crate Layering Architecture

# Crate Layering Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [xtask/src/layers.rs](xtask/src/layers.rs)

</details>



## Purpose and Scope

This page details the structural organization of the GridCraft workspace, defining the strict L0-L7 dependency layering model. GridCraft enforces modular decoupling to ensure core calculation logic, number formatting, formula parsers, and file format round-tripping remain independent of UI toolkits (such as `egui`) and application shells. 

Boundary rules are programmatically validated by the build system task runner (`cargo xtask layers`), preventing circular dependencies, upward layer violations, unauthorized format cross-dependencies, and premature UI integration.

Sources: `Cargo.toml:1-5()`, `xtask/src/layers.rs:1-46()`

---

## The L0-L7 Dependency Tiers

The GridCraft workspace divides internal crates into strict vertical tiers, designated as L0 through L7. According to the architecture rules, a crate in layer $N$ may only depend on workspace crates in layers strictly lower than $N$, unless explicitly exempted by intra-layer ordering rules.

| Layer | Crates | Primary Responsibility |
| :--- | :--- | :--- |
| **L0** | `gridcraft-core`, `gridcraft-numfmt`, `gridcraft-pdf` | Fundamental types, cell addresses, values, error values, date conversions, Excel number format parser/formatter, and PDF layout metrics. |
| **L1** | `gridcraft-formula`, `gridcraft-functions` | Formula lexer, parser, Abstract Syntax Tree (AST), reference adjustment, and 500+ worksheet function implementations. |
| **L2** | `gridcraft-model`, `gridcraft-calc`, `gridcraft-xlsx` | Copy-on-write workbook model (`LineIndex`, sheets, styles), dependency-graph calculation engine, and XLSX read/write pipeline. |
| **L3** | `gridcraft-chart` | Toolkit-agnostic chart layout engines, sparklines, and series calculations. |
| **L5** | `gridcraft-engine` | Session orchestration, command registry, undo/redo state machines, and high-level feature integration. |
| **L6** | `gridcraft-ui-egui`, `gridcraft-mcp` | The `egui` frontend application shell, virtualized grid rendering, and Model Context Protocol (MCP) server integration. |
| **L7** | `gridcraft` (desktop), `cli`, `web` | Top-level application entry points, platform native wrappers, and WebAssembly compilation targets. |
| **Exempt** | `xtask` | Build automation, validation scripts, and task runner utilities. |

Sources: `Cargo.toml:13-27()`, `xtask/src/layers.rs:28-46()`

---

## Diagram: Crate Layering & Code Entity Mapping

The following diagram bridges the natural-language description of architectural tiers to specific workspace crates, module names, and core types within the codebase.

```mermaid
graph TD
    subgraph "L7 Application Binaries"
        App["gridcraft (apps/gridcraft)"]
        Cli["cli (apps/gridcraft-cli)"]
        Web["web (apps/gridcraft-web)"]
    end

    subgraph "L6 UI & Automation"
        UiEgui["ui-egui (crates/ui-egui) <br/> SheetApp, SheetView, grid.rs"]
        Mcp["mcp (crates/mcp) <br/> Server, MCP tools backend"]
    end

    subgraph "L5 Engine & Command System"
        Engine["engine (crates/engine) <br/> Session, CommandSpec, undo/redo"]
    end

    subgraph "L3 Visualization"
        Chart["chart (crates/chart) <br/> toolkit-agnostic layout"]
    end

    subgraph "L2 Models & Formats"
        Model["model (crates/model) <br/> CoW Workbook, LineIndex"]
        Calc["calc (crates/calc) <br/> dependency graph, spill engine"]
        Xlsx["xlsx (crates/xlsx) <br/> ZIP / XML round-trip"]
    end

    subgraph "L1 Formulae & Library"
        Formula["formula (crates/formula) <br/> Lexer, Parser, AST"]
        Functions["functions (crates/functions) <br/> 500+ spreadsheet functions"]
    end

    subgraph "L0 Primitives & Formatting"
        Core["core (crates/core) <br/> CellValue, CellAddr, SheetId"]
        Numfmt["numfmt (crates/numfmt) <br/> Excel format codes"]
        Pdf["pdf (crates/pdf) <br/> layout and metrics"]
    end

    App --> UiEgui
    App --> Engine
    UiEgui --> Engine
    Engine --> Calc
    Engine --> Model
    Engine --> Chart
    Calc --> Model
    Calc --> Formula
    Xlsx --> Model
    Xlsx --> Formula
    Formula --> Core
    Functions --> Core
    Model --> Core
    Model --> Numfmt
```

Sources: `Cargo.toml:13-27()`, `xtask/src/layers.rs:28-46()`

---

## Intra-Layer Ordering and Format Constraints

While strict vertical layering prevents upward dependencies, certain crates within the same layer require explicit ordering constraints. Furthermore, file format parsers are legally restricted from pulling in unnecessary evaluation logic.

### Intra-Layer Order
Intra-layer chains define permissible directed dependencies within the same tier (where earlier entries may be consumed by later entries):
* `core` and `numfmt` (`xtask/src/layers.rs:50()`)
* `formula` and `functions` (`xtask/src/layers.rs:50()`)
* `model` and `calc` (`xtask/src/layers.rs:50()`)
* `model` and `xlsx` (`xtask/src/layers.rs:50()`)

### Format Crate Restrictions
Format parsers such as `xlsx` are restricted to prevent circular dependencies or deep engine coupling. The `xlsx` crate may only depend on `core`, `formula`, and `model`, ensuring that reading or writing spreadsheets never pulls in calculation engines or UI code.

Sources: `xtask/src/layers.rs:48-62()`

---

## UI Isolation and L6 Boundary

GridCraft maintains a strict separation between domain logic and presentation layers. UI toolkits such as `egui`, `eframe`, `winit`, `rfd`, and `wgpu` are strictly forbidden in layers below L6.

```rust
pub const UI_CRATES: &[&str] = &["egui*", "eframe", "winit", "rfd", "wgpu*"];
pub const UI_MIN_LAYER: u8 = 6;
```

If any crate in layers L0 through L5 attempts to import a UI crate in its normal or build dependencies, the layering check task fails immediately.

Sources: `xtask/src/layers.rs:64-70()`, `xtask/src/layers.rs:172-175()`

---

## Diagram: `cargo xtask layers` Rule Enforcement Flow

This diagram illustrates how `cargo xtask layers` builds its metadata model, scans crate relationships, and validates them against the architectural constraints defined in code.

```mermaid
graph TD
    CargoMeta["cargo metadata --format-version 1"] --> FromMeta["xtask::layers::from_metadata()"]
    FromMeta --> CrateVec["Vec<Crate> (Parsed Workspace Model)"]
    
    CrateVec --> CheckFn["xtask::layers::check()"]
    
    CheckFn --> Classify["classify(&c.name)"]
    Classify --> CheckDeps["Iterate over c.deps"]
    
    CheckDeps --> Rule1{"Workspace Dep?"}
    Rule1 -- Yes --> RuleFormat{"Format Allowed Check? <br/> FORMAT_ALLOWED"}
    RuleFormat -- Violation --> PushFormat["Violation::FormatDep"]
    RuleFormat -- Pass --> RuleUpward{"To Layer >= From Layer? <br/> (unless Intra-Layer)"}
    RuleUpward -- Yes --> PushUpward["Violation::Upward"]
    
    Rule1 -- No --> RuleUI{"Is UI Crate? <br/> AND Layer < UI_MIN_LAYER"}
    RuleUI -- Yes --> PushUI["Violation::UiBelowL6"]

    PushFormat --> Collect["Sort & Deduplicate Violations"]
    PushUpward --> Collect
    PushUI --> Collect
    
    Collect --> Output["Report Violations to CLI"]
```

Sources: `xtask/src/layers.rs:87-180()`

---

## Enforcement and CI Integration

Boundary rules are enforced automatically by the workspace xtask runner. Developers and continuous integration pipelines execute the validation rule engine via the command line:

```sh
cargo xtask layers
```

The underlying validator inspects workspace metadata, constructs a list of `Crate` and `Dep` entities [xtask/src/layers.rs:87-106()] and evaluates them against the `TABLE` definitions [xtakh/src/layers.rs:28-46()]. Any detected `Violation`—such as an `Upward` dependency, an unauthorized `FormatDep`, or a `UiBelowL6` infraction—is printed and halts the build or test pipeline.

Sources: `xtask/src/layers.rs:1-5()`, `xtask/src/layers.rs:135-180()`

---

# Page: Core Data & Calculation Layers

# Core Data & Calculation Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/calc/src/eval.rs](crates/calc/src/eval.rs)
- [crates/calc/src/recalc.rs](crates/calc/src/recalc.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/engine/examples/perf.rs](crates/engine/examples/perf.rs)
- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/engine/src/cmd/draw.rs](crates/engine/src/cmd/draw.rs)
- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/model/src/sheet.rs](crates/model/src/sheet.rs)
- [crates/ui-egui/src/panes.rs](crates/ui-egui/src/panes.rs)

</details>



This page provides an architectural overview of tiers L0 through L2 in the GridCraft workspace. These foundational layers implement core data primitives, number formatting, formula parsing, built-in function evaluation, the pure data workbook model, and the incremental calculation engine. 

For deep technical specifications, implementation details, and API references, consult the respective child pages:
- [Core Primitives & Number Formatting](#2.1)
- [Formula Language & Function Library](#2.2)
- [Workbook Model](#2.3)
- [Calculation Engine](#2.4)

---

## 2.1 Core Primitives & Number Formatting

The L0 tier establishes the foundational types used across the entire workspace, including cell coordinates, typed scalar and array values, error representations, and date/time serial systems. Built directly on top of these primitives, `crates/numfmt` implements Excel-compatible format code parsing and rendering to translate numeric values into localized display strings.

For detailed information on cell addressing, value enums, and formatting engines, see [Core Primitives & Number Formatting](#2.1).

### Natural Language to Code Entity Mapping: Primitives & Formatting

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Cell["Cell Address (e.g. A1)"]
        NL_Value["Cell Value / Type"]
        NL_Error["Calculation Error (#REF!)"]
        NL_Format["Excel Format Code ($#,##0.00)"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CE_Cell["gridcraft_core::CellRef [crates/core/src/address.rs]()"]
        CE_Value["gridcraft_core::Value [crates/core/src/value.rs]()"]
        CE_Error["gridcraft_core::CellError [crates/core/src/error.rs]()"]
        CE_Numfmt["gridcraft_numfmt [crates/numfmt/src/lib.rs]()"]
    end

    NL_Cell --> CE_Cell
    NL_Value --> CE_Value
    NL_Error --> CE_Error
    NL_Format --> CE_Numfmt
```
*Sources: [crates/model/src/lib.rs:1-28](), [crates/calc/src/eval.rs:1-1423]()*

---

## 2.2 Formula Language & Function Library

The formula subsystem (`crates/formula` and `crates/functions`) provides tokenization, recursive-descent parsing, AST generation, and reference adjustment for spreadsheet formulas. The companion function library implements hundreds of standard Excel functions spanning math, statistics, text manipulation, lookups, financial modeling, dynamic arrays, and `LAMBDA` expressions.

For details on lexing, AST structures, reference translation, and function categories, see [Formula Language & Function Library](#2.2).

### Natural Language to Code Entity Mapping: Formulas & Functions

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Expr["Formula String (=SUM(A1:A10))"]
        NL_AST["Abstract Syntax Tree"]
        NL_Func["Built-in Functions (XLOOKUP, SUM)"]
        NL_Lambda["Lambda Expressions & Closures"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CE_Expr["gridcraft_formula::Expr [crates/formula/src/ast.rs]()"]
        CE_Parser["gridcraft_formula::parser [crates/formula/src/parser.rs]()"]
        CE_Registry["gridcraft_functions registry [crates/functions/src/lib.rs]()"]
        CE_Lambda["gridcraft_calc::Lambda [crates/calc/src/eval.rs]()"]
    end

    NL_Expr --> CE_Expr
    NL_AST --> CE_Parser
    NL_Func --> CE_Registry
    NL_Lambda --> CE_Lambda
```
*Sources: [crates/calc/src/eval.rs:1-1423](), [crates/calc/src/recalc.rs:1-604]()*

---

## 2.3 Workbook Model

The workbook model (`crates/model`) represents spreadsheets as pure data structures without execution or UI logic. A `Workbook` contains one or more `Sheet` structures, which maintain cell stores, row and column metadata, geometry information via `LineIndex` prefix sums, copy-on-write cell management (`CellStore`), interned styles, tables, conditional formats, shapes, and features flags.

For information on sheet layout, geometry indexing, serialization, and styling tables, see [Workbook Model](#2.3).

*Sources: [crates/model/src/lib.rs:1-28](), [crates/model/src/sheet.rs:1-193]*

---

## 2.4 Calculation Engine

The calculation engine (`crates/calc`) manages a directional dependency graph (`Graph`), tracks dirty cell sets across edits, performs incremental topological recalculation, handles dynamic array spilling, and executes formula expressions via the `Evaluator` and `Host` traits. It supports circular reference detection, iterative calculation modes, and performance benchmarking on large workbooks.

For details on graph topology, incremental evaluation passes, spill mechanics, and performance characteristics, see [Calculation Engine](#2.4).

*Sources: [crates/calc/src/eval.rs:1-1423](), [crates/calc/src/recalc.rs:1-604](), [crates/engine/examples/perf.rs:1-58]*

---

# Page: Core Primitives & Number Formatting

# Core Primitives & Number Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/model/src/cell.rs](crates/model/src/cell.rs)

</details>



This page documents the foundational layer of GridCraft, specifically `crates/core` (L0) and `crates/numfmt` (L0/L1), which define the essential primitive data types, cell addressing, values, error types, date-time serial representations, input parsing, and Excel-compatible number formatting codes used across the entire workspace.

---

## 1. Crate Overview & Responsibilities

`crates/core` provides zero-dependency (or minimal-dependency) foundational types such as cell coordinates (`CellAddr`, `RowIdx`, `ColIdx`), bounding box ranges (`RangeRef`), strongly typed cell values (`Value`), and standard error enums (`CellError`). 

`crates/numfmt` builds directly upon these primitives to handle the formatting of numeric, percentage, currency, and date-time values using standard Excel format strings, as well as parsing user input text back into typed values.

```mermaid
graph TD
    sub:NatSpace ["Natural Language Space"]
    sub:CodeSpace ["Code Entity Space"]

    UserText[""User Input Text""] -->|Parse| InputParser[""crates/numfmt Parser""]
    InputParser --> TypedValue[""gridcraft_core::Value""]
    
    ExcelFormat[""Excel Format String e.g. #,##0.00""] --> NumFmtEngine[""crates/numfmt Engine""]
    TypedValue --> NumFmtEngine
    NumFmtEngine --> RenderedText[""Formatted Cell String""]

    CellCoords[""Cell A1 / R1C1""] --> AddrType[""gridcraft_core::CellAddr / RangeRef""]
    AddrType --> ModelCell[""gridcraft_model::Cell""]

    sub:NatSpace -.-> sub:CodeSpace
```
*Sources: `Cargo.toml:15-16`*, `crates/model/src/cell.rs:1-51`

---

## 2. Cell Addresses and Ranges

Cell coordinates and ranges are handled by core index types to ensure type safety and prevent off-by-one errors across the calculation engine, workbook model, and rendering layers.

- **`RowIdx` and `ColIdx`**: Zero-based strongly-typed integer wrappers representing rows and columns.
- **`CellAddr`**: A combination of `RowIdx` and `ColIdx`, supporting conversion to/from A1-notation strings (e.g., `"A1"`, `"XFD1048576"`).
- **`RangeRef`**: Represents a rectangular block of cells defined by a top-left `CellAddr` and bottom-right `CellAddr`, utilized heavily in formula evaluations and array formulas (such as legacy CSE or dynamic spilling, as referenced in `crates/model/src/cell.rs`).

```mermaid
graph LR
    A[""CellAddr { row, col }"""] --> B[""RangeRef { start, end }"""]
    B --> C[""Expr::Ref / Expr::Range"""]
    
    sub:NatSpace ["Coordinate String e.g. B2:D4"] --> A
```
*Sources: `crates/model/src/cell.rs:17-19`*, `Cargo.toml:15`

---

## 3. Core Values and Error Enums

The `Value` enum represents the runtime type of any cell in GridCraft. Excel-compatible types include:
- `Value::Empty`: Blank cells.
- `Value::Number(f64)`: IEEE 754 double-precision floats.
- `Value::Text(String)`: UTF-8 strings.
- `Value::Bool(bool)`: Boolean flags (`TRUE` / `FALSE`).
- `Value::Error(CellError)`: Standard evaluation or syntax errors.

### Cell Errors
GridCraft implements all standard spreadsheet error codes via `CellError`:
- `#DIV/0!`: Division by zero.
- `#N/A`: Value not available.
- `#NAME?`: Unrecognized function or named range name.
- `#NULL!`: Intersection of two non-intersecting ranges.
- `#NUM!`: Numeric range or argument error.
- `#REF!`: Invalid cell reference.
- `#VALUE!`: Wrong data type passed to an operation or function.

```mermaid
graph TD
    Val[""Value Enum""] --> Empty[""Value::Empty""]
    Val --> Num[""Value::Number(f64)""]
    Val --> Text[""Value::Text(String)""]
    Val --> Bool[""Value::Bool(bool)""]
    Val --> Err[""Value::Error(CellError)""]

    Err --> Div0[""#DIV/0!""]
    Err --> Ref[""#REF!""]
    Err --> ValueErr[""#VALUE!""]
    Err --> NameErr[""#NAME?""]
```
*Sources: `crates/model/src/cell.rs:45-51`*, `Cargo.toml:15`

---

## 4. Dates, Times, and Serial Numbers

Like Excel, GridCraft stores dates and times as floating-point serial numbers where the integer part represents the number of days since a specific epoch (typically January 1, 1900, accounting for the historical 1900 leap year bug), and the fractional part represents the fraction of a 24-hour day.

- Conversion utilities in `crates/core` map `Value::Number` representations into calendar dates (year, month, day, hour, minute, second).
- Timezone-agnostic local representations are maintained to ensure deterministic calculation results across different platforms.

```mermaid
graph TD
    Serial[""Serial Number (e.g. 45292.5)""] --> Split[""Integer / Fraction Split""]
    Split --> DatePart[""Days since Jan 1, 1900 -> Date""]
    Split --> TimePart[""0.5 -> 12:00 PM -> Time""]
    DatePart --> Display[""Formatted Date/Time String""]
    TimePart --> Display
```
*Sources: `Cargo.toml:15-16`*

---

## 5. Input Parsing & Excel Number Formatting

`crates/numfmt` provides two primary capabilities:
1. **Input Parsing**: Automatically inspecting a raw text string entered by a user and coercing it into the correct `Value` variant (e.g., parsing `"123.45"` into `Value::Number`, `"12%"` into `Value::Number(0.12)` with a percentage format applied, or `"2023-10-01"` into a date serial).
2. **Format Code Engine**: Interpreting Excel-style format strings (e.g., `#,##0.00;[Red](#,##0.00);"-"`) to transform raw numeric and date values into localized, stylized display strings for the grid rendering and PDF/XLSX export pipelines.

```mermaid
graph TD
    RawInput[""Raw User String""] --> Tokenizer[""numfmt Tokenizer""]
    Tokenizer --> TypeInfer[""Type Inference / Coercion""]
    TypeInfer --> StoredValue[""Value::Number / Text / Bool""]
    
    StoredValue --> FormatEngine[""FormatCode Engine""]
    FormatString[""Excel Format Mask e.g. $#,##0.00""] --> FormatEngine
    FormatEngine --> FinalOutput[""String for UI / Rendering""]
```
*Sources: `Cargo.toml:16`*

---

## Sources
- `Cargo.toml` (lines 1-67)
- `crates/model/src/cell.rs` (lines 1-79)

---

# Page: Formula Language & Function Library

# Formula Language & Function Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/calc/src/eval.rs](crates/calc/src/eval.rs)
- [crates/calc/src/recalc.rs](crates/calc/src/recalc.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/engine/examples/perf.rs](crates/engine/examples/perf.rs)
- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/ui-egui/src/editor.rs](crates/ui-egui/src/editor.rs)
- [crates/ui-egui/src/formula_bar.rs](crates/ui-egui/src/formula_bar.rs)
- [crates/ui-egui/tests/interaction.rs](crates/ui-egui/tests/interaction.rs)

</details>



## Purpose and Scope
This page details the implementation of formula parsing, expression representation, reference manipulation, and the comprehensive function library powering GridCraft. It covers `crates/formula` (lexer, parser, Abstract Syntax Tree, and reference adjustments) and `crates/functions` (function categories including math, statistical, text, lookup, financial, dynamic arrays, and `LAMBDA`), along with their integration into the calculation evaluator and user interface editing components (`crates/ui-egui`).

---

## 1. Formula Lexer, Parser & AST (`crates/formula`)

The formula pipeline ingests raw text strings starting with `=`, `+`, or `-` and tokenizes them into an intermediate representation before parsing them into an Abstract Syntax Tree (AST) defined by `Expr`. 

The core expression enum models numbers, text, booleans, errors, cell references (`Reference`), sheet selectors (`SheetSel`), structured references (`StructRef`), arrays, unary/binary operations, and function calls.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Formula Input & UI Layer"]
        UserInput["Cell Input / Formula Bar Text"]
    end
    subgraph CodeEntitySpace ["crates/formula & crates/calc"]
        Lexer["Lexer Token Stream"] --> Parser["Parser::parse()"]
        Parser --> AST["Expr Enum (crates/formula)"]
        AST --> Evaluator["Evaluator::eval() (crates/calc/src/eval.rs)"]
    end
    UserInput --> Lexer

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Formula parsing data flow bridging input strings to AST execution.*

Sources: `crates/calc/src/eval.rs:160-197](), [crates/ui-egui/src/editor.rs:65-70]()`

---

## 2. Reference Adjustment & Manipulation

References inside formulas maintain relative, absolute, or mixed locking flags (e.g., `A1`, `$A$1`, `A$1`, `$A1`). When rows or columns are inserted, deleted, or when formulas are copied across ranges via auto-fill (`edit.autoFill`), reference adjustment routines recalculate offsets.

References resolve across sheets using `SheetSel`, supporting single sheets, named sheets, and sheet spans (e.g., `Sheet1:Sheet3!A1`). Range structures are normalized into `RangeRef` objects, enabling efficient intersection and union operations within the dependency graph.

```mermaid
graph TD
    subgraph CodeEntitySpace ["Reference Resolution & Graph"]
        Ref["Reference Struct"] --> SheetSel["SheetSel (Current, Named, Span)"]
        SheetSel --> Range["RangeRef (crates/core)"]
        Range --> GraphNode["Graph Node Precedent Registration (crates/calc/src/recalc.rs)"]
    end

    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Reference structure and dependency mapping.*

Sources: `crates/calc/src/recalc.rs:77-94](), [crates/calc/src/eval.rs:98-114]()`

---

## 3. Function Library & Categories (`crates/functions`)

GridCraft organizes built-in spreadsheet functions into modular evaluation categories within `crates/functions`. Functions interact with the calculation engine through the `Ctx` trait, which supplies date systems, random number generators, and time context.

### Function Categories

| Category | Key Functions | Implementation Scope |
| :--- | :--- | :--- |
| **Math & Trig** | `SUM`, `PRODUCT`, `ROUND`, `SQRT`, `LOG`, `SIN`, `SUMIF`, `SUMIFS` | Numeric transformations, conditional aggregation over ranges. |
| **Statistical** | `AVERAGE`, `COUNT`, `STDEV`, `MEDIAN`, `PERCENTILE`, `COUNTIF` | Distribution metrics and frequency analysis. |
| **Text** | `CONCAT`, `MID`, `LEFT`, `RIGHT`, `LEN`, `SUBSTITUTE`, `TEXT` | String manipulation, parsing, and formatting. |
| **Lookup & Reference** | `VLOOKUP`, `HLOOKUP`, `XLOOKUP`, `INDEX`, `MATCH`, `OFFSET`, `CHOOSE` | Matrix indexing, spatial searching, and dynamic offsets. |
| **Financial** | `PMT`, `PV`, `FV`, `NPV`, `IRR`, `RATE` | Cash flow modeling and loan amortization calculations. |
| **Dynamic Arrays** | `FILTER`, `SORT`, `UNIQUE`, `SEQUENCE`, `RANDARRAY` | Multi-cell array generation and spill management. |
| **LAMBDA** | `LAMBDA`, `MAP`, `REDUCE`, `BYROW`, `BYCOL`, `SCAN` | Higher-order functional programming primitives. |

```mermaid
graph TD
    subgraph CodeEntitySpace ["Function Evaluation Pipeline"]
        Eval["Evaluator::eval_fn (crates/calc/src/eval.rs)"] --> FnCtx["FnCtx implementing Ctx"]
        FnCtx --> Registry["Function Registry (crates/functions)"]
        Registry --> ArrayHandling["Array Spilling / Lambda Binding"]
    end

    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Diagram 3: Function dispatch architecture.*

Sources: `crates/calc/src/eval.rs:71-86](), [crates/calc/src/eval.rs:160-197]()`

---

## 4. Formula Editing & UI Integration (`crates/ui-egui`)

Interactive formula creation is managed by `EditState` and rendered via the formula bar and in-cell editor components. 

### Key Editing Features
* **Point Mode**: When typing formulas, operators or tokens (like `=`, `(`, `,`) enable point mode (`can_point()`), allowing arrow keys or cell clicks to inject references (`insert_ref()`) [crates/ui-egui/src/editor.rs:75-105]().
* **Reference Coloring**: Distinct palette entries (`REF_COLORS`) highlight matching formula references against sheet highlights [crates/ui-egui/src/editor.rs:8-17]().
* **Function Autocomplete**: Matches prefixes against function catalogs (`update_autocomplete()`, `accept_autocomplete()`) [crates/ui-egui/src/editor.rs:108-142]().
* **Argument Hints**: Inspects nesting depth via `current_function()` to display active argument tooltips [crates/ui-egui/src/editor.rs:145-171]().

```mermaid
graph TD
    subgraph CodeEntitySpace ["UI Editing Subsystems"]
        FormulaBar["formula_bar.rs::show()"] --> EditState["EditState (editor.rs)"]
        EditState --> PointMode["Point Mode & Ref Insertion"]
        EditState --> AutoComplete["Function Autocomplete & Argument Hints"]
        EditState --> EditorWidget["editor_widget (formula_bar.rs)"]
    end

    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Diagram 4: Formula editing state machine and UI components.*

Sources: `crates/ui-egui/src/editor.rs:1-171](), [crates/ui-egui/src/formula_bar.rs:1-63]()`

---

## Sources
- `crates/ui-egui/src/editor.rs`
- `crates/ui-egui/src/formula_bar.rs`
- `crates/calc/src/eval.rs`
- `crates/calc/src/recalc.rs`

---

# Page: Workbook Model

# Workbook Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/draw.rs](crates/engine/src/cmd/draw.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/model/src/cell.rs](crates/model/src/cell.rs)
- [crates/model/src/features.rs](crates/model/src/features.rs)
- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/model/src/sheet.rs](crates/model/src/sheet.rs)
- [crates/ui-egui/src/panes.rs](crates/ui-egui/src/panes.rs)

</details>



## Purpose and Scope

The `gridcraft-model` crate (`crates/model`) defines the core document model for GridCraft, encompassing workbooks, worksheets, a copy-on-write cell store, interned styles, defined names, tables, conditional formatting, data validation, comments, charts, shapes, and print settings [crates/model/src/lib.rs:1-3](). It is designed as a pure data library completely decoupled from the calculation engine (`gridcraft-calc`) and user interface (`ui-egui`) [crates/model/src/lib.rs:1-3](). All code strictly forbids unsafe blocks (`#![forbid(unsafe_code)]`) and enforces a zero-panic policy via lints (`#![deny(clippy::unwrap_used, clippy::panic)]`) [crates/model/src/lib.rs:4-5]().

Sources: [crates/model/src/lib.rs:1-5]()

---

## Workbook & Sheet Architecture

At the root of the data hierarchy is the `Workbook` structure [crates/model/src/lib.rs:23](), which manages collections of worksheets, calculation settings (`CalcSettings`), document properties (`DocProps`), and workbook-level defined names (`DefinedName`) [crates/model/src/workbook.py` (implied), [crates/model/src/lib.rs:23](). Each worksheet is represented by the `Sheet` struct [crates/model/src/sheet.rs:21-65]().

A `Sheet` contains the cell store (`cells`), dynamic array spill caches (`spill`, `spill_ranges`), column and row sizing metadata (`cols`, `rows`), merged regions (`merges`), frozen pane definitions (`freeze`), and feature lists such as conditional formats (`cond_formats`), data validations (`validations`), tables (`tables`), shapes (`shapes`), and charts (`charts`) [crates/model/src/sheet.rs:21-65]().

### Diagram: Workbook Model Architecture (Code Entity Space)

```mermaid
graph TD
    WB["Workbook"] -->|contains| S["Sheet"]
    WB -->|defines| DN["DefinedName"]
    WB -->|configures| CS["CalcSettings"]
    
    S -->|stores| CSStore["CellStore"]
    S -->|caches| Spill["spill: BTreeMap<CellRef, Value>"]
    S -->|metadata| ColsRows["cols / rows: BTreeMap<u32, LineInfo>"]
    S -->|features| Tables["tables: Vec<Table>"]
    S -->|features| CF["cond_formats: Vec<CondFormat>"]
    S -->|features| Shapes["shapes: Vec<Shape>"]
    
    CSStore -->|maps to| Cell["Cell"]
    Cell -->|contains| Val["value: Value"]
    Cell -->|contains| Form["formula: Option<Arc<Formula>>"]
    Cell -->|references| Sty["style: StyleId"]
```

Sources: [crates/model/src/lib.rs:23](), [crates/model/src/sheet.rs:21-65](), [crates/model/src/cell.rs:45-51]()

---

## Copy-on-Write Cell Store & Cell Primitives

Cells and formulas are decoupled from the layout containers to optimize memory usage and cloning performance.

- **`Cell`**: Represents an individual cell, containing a constant or cached formula result (`value`), an optional parsed formula (`formula`), and an interned style reference (`style`) [crates/model/src/cell.rs:45-51]().
- **`Formula`**: Stores the canonical formula string (`text`), a lazily-evaluated parsed AST (`expr: Option<Arc<Expr>>`), and optional array formula bounds (`array`) [crates/model/src/cell.rs:12-20]().
- **`CellStore`**: Implements sparse storage for worksheet cells using copy-on-write (CoW) semantics, facilitating efficient structural snapshots for undo/redo history stacks in `DocState` [crates/model/src/sheet.rs:24](), [crates/engine/src/lib.rs:55-73]().

```rust
pub struct Cell {
    pub value: Value,
    pub formula: Option<Arc<Formula>>,
    pub style: StyleId,
}
```
*(Reference: [crates/model/src/cell.rs:45-51]())*

Sources: [crates/model/src/cell.rs:12-51](), [crates/model/src/sheet.rs:24](), [crates/engine/src/lib.rs:55-73]()

---

## Sheet Geometry & Prefix Sums

Worksheet columns and rows support custom sizing, hiding, and default dimensions (`default_col_width`, `default_row_height`) [crates/model/src/sheet.rs:31-35](). Coordinate resolution functions compute absolute pixel/point offsets by evaluating cumulative line heights and widths [crates/model/src/sheet.rs:167-191]().

Methods like `Sheet::row_top` and `Sheet::col_left` calculate the cumulative position of a given row or column index [crates/model/src/sheet.rs:167-184](). Inverse lookups (`Sheet::row_at` and `Sheet::col_at`) map a coordinate offset back to a grid index [crates/model/src/sheet.rs:185-191]().

### Diagram: Geometry Coordinate Resolution Flow

```mermaid
graph TD
    Coord["Input Coordinate (y pixels)"] --> RowAt["Sheet::row_at(y)"]
    RowAt --> LineAt["line_at(y, default_row_height, &rows, MAX_ROWS)"]
    LineAt --> Result["Resolved Row Index (u32)"]
    
    RowIdx["Row Index"] --> RowTop["Sheet::row_top(row)"]
    RowTop --> PrefixSum["Iterate BTreeMap<u32, LineInfo> range(..row)"]
    PrefixSum --> Offset["Accumulated Y Offset (f64)"]
```

Sources: [crates/model/src/sheet.rs:31-35](), [crates/model/src/sheet.rs:167-191]()

---

## Styles & Interning

To prevent style duplication across cells, styles are managed via a centralized style table (`StyleTable`) [crates/model/src/lib.rs:23]() and referenced by lightweight integer IDs (`StyleId`) [crates/model/src/style.rs` (implied), [crates/model/src/lib.rs:19-22](). 

- **`Style`**: Encompasses font definitions (`Font`), alignment settings (`Alignment`, `HAlign`, `VAlign`), background fills (`Fill`, `PatternType`), and cell borders (`Borders`) [crates/model/src/lib.rs:19-22]().
- **`Color`**: Represents RGB values, theme colors, or automatic colors [crates/model/src/lib.rs:19-22]().
- **`StyleId`**: A compact identifier wrapper stored directly inside `Cell` and fallback row/column metadata [crates/model/src/sheet.rs:126-134]().

Sources: [crates/model/src/lib.rs:19-22](), [crates/model/src/sheet.rs:126-134]()

---

## Sheet Features (Tables, Conditional Formatting, Shapes)

Beyond basic cells, `Sheet` embeds complex feature collections [crates/model/src/sheet.rs:47-60]() that mirror advanced spreadsheet capabilities:

- **`Table`**: Structured tables defined by a `range`, header and totals row flags (`header_row`, `totals_row`), named columns (`TableColumn`), and styling properties [crates/model/src/features.rs:53-68](). Helper methods like `Table::data_range` compute boundaries excluding headers and footers [crates/model/src/features.rs:70-78]().
- **`CondFormat`**: Conditional formatting rules (`CfRule`) applied across target ranges (`ranges`), supporting cell value comparisons, custom formulas, color scales, data bars, and icon sets [crates/model/src/features.rs:115-205]().
- **`Validation`**: Data validation rules (`Validation`) restricting cell input types (`ValidationKind`), error alert styles (`ErrorStyle`), and dropdown configurations [crates/model/src/features.rs:209-247]().
- **`Shape` / `Chart`**: Visual objects and embedded charts [crates/model/src/sheet.rs:53-55](). In particular, freeform ink strokes are stored as shapes (`ShapeKind::Ink`), where geometry points are serialized into the shape's text field [crates/engine/src/cmd/draw.rs:80-89]().

Sources: [crates/model/src/sheet.rs:47-60](), [crates/model/src/features.rs:53-247](), [crates/engine/src/cmd/draw.rs:80-89]()

---

# Page: Calculation Engine

# Calculation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/calc/src/eval.rs](crates/calc/src/eval.rs)
- [crates/calc/src/recalc.rs](crates/calc/src/recalc.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/engine/examples/perf.rs](crates/engine/examples/perf.rs)
- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)

</details>



## Purpose and Scope

The calculation engine (`crates/calc`) powers GridCraft's spreadsheet dependency tracking, incremental recalculation, expression evaluation, and dynamic array spilling. It interfaces directly with `gridcraft-core` for values and errors [crates/calc/src/recalc.rs:40-40](), `gridcraft-formula` for parsed abstract syntax trees [crates/calc/src/recalc.rs:41-41](), and `gridcraft-model` for workbook state and calculation modes [crates/calc/src/recalc.rs:42-42](). 

Sources: `crates/calc/src/recalc.rs:40-42`

---

## Dependency Graph & Incremental Recalculation

The calculation state is encapsulated in the `Calc` struct [crates/calc/src/recalc.rs:154-164](), which maintains a dependency `Graph` [crates/calc/src/recalc.rs:58-67]() mapping formula cells to their precedents. 

To optimize dependency lookups across single cells, column ranges, and wide ranges, the graph indexes dependents using three distinct buckets:
- `cell_deps`: A hash map tracking single-cell precedents [crates/calc/src/recalc.rs:61-61]().
- `col_deps`: Per-column buckets storing row intervals `(r0, r1, dependent)` for ranges whose width is $\le \text{WIDE}$ (`64` columns) [crates/calc/src/recalc.rs:62-63]().
- `wide_deps`: A separate vector list for ranges wider than `64` columns [crates/calc/src/recalc.rs:64-65,82-83]().

Hash computations utilize a fast, non-cryptographic `FxHasher` (`FxHash`-style multiply-rotate) [crates/calc/src/recalc.rs:13-35]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Dependency Indexing System"]
        SingleCell["Single-Cell Precedent"]
        NarrowRange["Narrow Range (Width <= 64)"]
        WideRange["Wide Range (Width > 64)"]
    end

    subgraph CodeEntitySpace["Code Entity Space (`crates/calc/src/recalc.rs`)"]
        CellDeps["Graph::cell_deps"]
        ColDeps["Graph::col_deps"]
        WideDeps["Graph::wide_deps"]
        GraphStruct["Graph"]
    end

    SingleCell --> CellDeps
    NarrowRange --> ColDeps
    WideRange --> WideDeps
    CellDeps --> GraphStruct
    ColDeps --> GraphStruct
    WideDeps --> GraphStruct
```
Sources: `crates/calc/src/recalc.rs:13-89`

---

## Formula Evaluation & The `Host` Trait

Expression evaluation is handled by `Evaluator` [crates/calc/src/eval.rs:63-69]() operating against a `Host` trait implementation [crates/calc/src/eval.rs:49-61](). The `Host` abstraction decouples evaluation from the concrete workbook and calculation structures, allowing on-demand evaluation of dirty precedents during a recalculation pass [crates/calc/src/eval.rs:4-5]().

Expressions evaluate to an `Ev` enum [crates/calc/src/eval.rs:31-36]():
- `Ev::V(Value)`: Evaluated scalar or array values [crates/calc/src/eval.rs:33-33]().
- `Ev::R(Vec<Area>)`: Unresolved reference areas (allowing functions like `ROW`, `OFFSET`, `INDEX`, and range operators to manipulate coordinates lazily) [crates/calc/src/eval.rs:2-3,34-34]().
- `Ev::L(Arc<Lambda>)`: Lambda expressions [crates/calc/src/eval.rs:35-35]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Evaluation Pipeline"]
        ExprInput["Formula AST Expression"]
        EvalProcess["Evaluator::eval"]
        DerefProcess["Evaluator::deref"]
        HostInterface["Host::cell_value"]
    end

    subgraph CodeEntitySpace["Code Entity Space (`crates/calc/src/eval.rs`)"]
        ExprEnum["Expr"]
        EvEnum["Ev"]
        EvaluatorStruct["Evaluator"]
        HostTrait["Host"]
    end

    ExprInput --> ExprEnum
    ExprEnum --> EvalProcess
    EvalProcess --> EvaluatorStruct
    EvaluatorStruct --> EvEnum
    EvEnum --> DerefProcess
    EvaluatorStruct --> HostTrait
    HostTrait --> HostInterface
```
Sources: `crates/calc/src/eval.rs:1-61`

---

## Dynamic Array Spilling & Evaluation Passes

Recalculation passes are managed via `PassHost` [crates/calc/src/recalc.rs:172-185](), which tracks results, pending nodes, in-progress cycles, and newly discovered dynamic array spills (`spills: HashMap<Key, Arc<Array>>`) [crates/calc/src/recalc.rs:175-179](). When a formula outputs a multi-cell array, the engine calculates spill boundaries and propagates dependency updates to adjacent cells. Circular references are detected during traversal and yield `#CIRC!` errors unless iterative calculation is enabled [crates/calc/src/recalc.rs:7-8,182-184]().

Sources: `crates/calc/src/recalc.rs:172-194`

---

## Performance Benchmarking

Performance of the calculation engine and command system under high loads is verified via benchmark scenarios [crates/engine/examples/perf.rs:1-3](). The benchmark harness exercises large-scale workbook operations:
- Populating large numeric ranges (e.g., $100,000 \times 6$ grid cells) via batched `range.setValues` executions [crates/engine/examples/perf.rs:10-24]().
- Auto-filling formula chains (`G = B*C+D` and chained running sums `H = H1+G2`) [crates/engine/examples/perf.rs:26-35]().
- Executing aggregate lookup and summary formulas (`SUM`, `SUMIFS`, `XLOOKUP`) [crates/engine/examples/perf.rs:37-40]().
- Triggering cascading incremental recalculation via top-level cell edits (`cell.set`) [crates/engine/examples/perf.rs:41-44]().
- Performing descending sorts, XLSX serialization (`file.saveBytes`), and round-trip opening [crates/engine/examples/perf.rs:46-54]().

| Scenario Step | Target Code / Command | Description |
| :--- | :--- | :--- |
| Bulk Value Injection | `range.setValues` | Populates rows in chunks of 10,000 [crates/engine/examples/perf.rs:15-24]() |
| Formula Auto-Fill | `edit.autoFill` | Propagates arithmetic and running-sum formulas [crates/engine/examples/perf.rs:27-34]() |
| Aggregations | `cell.set` | Evaluates heavy summary functions (`SUMIFS`, `XLOOKUP`) [crates/engine/examples/perf.rs:36-40]() |
| Cascading Recalc | `cell.set` (`B1`) | Measures incremental recalculation footprint across dependents [crates/engine/examples/perf.rs:41-44]() |

Sources: `crates/engine/examples/perf.rs:1-58`

---

# Page: Engine & Command System

# Engine & Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/model/src/features.rs](crates/model/src/features.rs)
- [docs/parity.md](docs/parity.md)

</details>



The engine and command system (`crates/engine`) serves as the central orchestration layer for GridCraft. It provides the core application state management (`Session`), a unified command registry (`CommandSpec`), undo/redo history tracking, feature parity tracking, and helper modules for data editing, selection, clipboard operations, and domain features `[crates/engine/src/lib.rs:1-19]()`. Every user-visible action—whether originating from the egui frontend, a CLI invocation, an automation script, or an MCP agent—is expressed as a command with a stable identifier and JSON parameters routed through `Session::execute` `[crates/engine/src/lib.rs:3-5]()`.

```mermaid
graph TD
    UserAction["User Action / RPC"] --> SessionExecute["Session::execute"]
    SessionExecute --> CommandLookup["find_command"]
    CommandLookup --> CommandSpec["CommandSpec Run Fn"]
    CommandSpec --> WorkbookModel["Workbook / Calc Engine"]
    
    classDef default stroke:#000,fill:none;
```
*Sources: [crates/engine/src/lib.rs:1-5](), [crates/engine/src/cmd/mod.rs:28-43]()*

---

## 3.1 Session, Commands and Catalog

The `Session` struct manages open documents (`DocState`), clipboard state (`Clipboard`), active views, preferences (`Prefs`), and journaling `[crates/engine/src/lib.rs:181-203]()`. Commands are defined via `CommandSpec` in `crates/engine/src/cmd/` and contain metadata such as menu placement, keyboard shortcuts, enablement functions, and execution handlers `[crates/engine/src/cmd/mod.rs:32-43]()`. 

The system tracks feature parity against Microsoft Excel by declaring commands in `catalog.rs`, which drives automated documentation generation like `docs/parity.md` via `cargo xtask parity` `[docs/parity.md:1-7]()`. Clipboard, range selection, fill handles, and sorting helpers reside as foundational engine utilities supporting higher-level editing `[crates/engine/src/lib.rs:9-18]()`.

For full technical details, see [Session, Commands and Catalog](#3.1).

*Sources: [crates/engine/src/lib.rs:181-203](), [crates/engine/src/cmd/mod.rs:32-43](), [docs/parity.md:1-7]()*

---

## 3.2 Editing, Formatting and Insert Commands

Editing, formatting, and insertion tasks are partitioned into dedicated command modules under `crates/engine/src/cmd/` `[crates/engine/src/cmd/mod.rs:4-19]()`. These modules handle standard cell mutations, font and cell formatting, structural modifications (inserting or deleting rows, columns, and sheets), and view adjustments `[crates/engine/src/cmd/mod.rs:4-19]()`.

Additionally, the engine incorporates vector drawing and digital ink tools (`crates/engine/src/cmd/draw.rs`), specialized shape and chart insertion logic, and interactive object manipulation primitives [crates/engine/src/cmd/mod.rs:5](). These enable both traditional spreadsheet layouts and freeform sketching or rich content embedding.

For full technical details, see [Editing, Formatting and Insert Commands](#3.2).

```mermaid
graph TD
    CmdModule["crates/engine/src/cmd/mod.rs"] --> EditCmd["edit.rs"]
    CmdModule --> FormatCmd["format.rs"]
    CmdModule --> InsertCmd["insert.rs"]
    CmdModule --> DrawCmd["draw.rs"]
    
    EditCmd --> CellMut["Cell Mutation & Fill"]
    FormatCmd --> StyleApply["Styles & Formatting"]
    InsertCmd --> ObjectAdd["Charts, Shapes & Tables"]
    DrawCmd --> InkEngine["Pen, Eraser & Lasso"]
    
    classDef default stroke:#000,fill:none;
```
*Sources: [crates/engine/src/cmd/mod.rs:4-19]()*

---

## 3.3 Data Analysis: Pivot, What-If, Review

Advanced analytical capabilities are implemented across dedicated subsystems in `crates/engine/src/` `[crates/engine/src/lib.rs:9-19]()`. The pivot engine (`pivot.rs`) computes multi-dimensional aggregations and layout tables, while what-if analysis handlers execute goal-seeking and scenario management.

Review and inspection workflows encompass spelling correction, comments management, workbook protection, spreadsheet auditing, printing configurations, and export helpers `[crates/engine/src/cmd/mod.rs:12-19]()`. These subsystems coordinate closely with the calculation engine and workbook model to ensure integrity during complex analysis tasks.

For full technical details, see [Data Analysis: Pivot, What-If, Review](#3.3).

*Sources: [crates/engine/src/lib.rs:9-19](), [crates/engine/src/cmd/mod.rs:12-19]()*

---

# Page: Session, Commands and Catalog

# Session, Commands and Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [crates/engine/src/cmd/extra.rs](crates/engine/src/cmd/extra.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/model/src/features.rs](crates/model/src/features.rs)
- [docs/parity.md](docs/parity.md)

</details>



This page covers the core engine architecture of GridCraft (`crates/engine`), focusing on the `Session` state container, the `CommandSpec` registry under `cmd/*`, the feature catalog (`catalog.rs`), parity document generation, and core editing/selection helpers like clipboard operations, auto-fill, selection management, and sorting.

---

## 1. The Session and Document State (`Session` & `DocState`)

The engine façade is anchored by [`Session`](crates/engine/src/lib.rs) and [`DocState`](crates/engine/src/lib.rs), which manage open workbooks, undo/redo history stacks, user preferences, and active UI modes. 

Every user-visible action or automation command—whether triggered via the `egui` user interface, the command-line interface, or the Model Context Protocol (MCP) server—flows through [`Session::execute`](crates/engine/src/lib.rs). This guarantees that every mutation is scriptable, journaled, and transactional.

### Key Data Structures

- **`Session`**: Coordinates multiple open workbooks (`docs`), the currently active document index (`active`), the system clipboard (`clipboard`), user preferences (`prefs`), the current edit mode (`mode`), the action journal (`journal`), pending UI requests (`ui_requests`), and auxiliary tools such as the format painter and draw tools [crates/engine/src/lib.rs:181-203]().
- **`DocState`**: Encapsulates a single open workbook instance (`wb`), its associated calculation engine instance (`calc`), the current selection (`selection`), `undo` and `redo` history stacks composed of `HistoryEntry` items, file path info, revision counters, and per-sheet selection memory [crates/engine/src/lib.rs:86-99]().
- **`Clipboard`**: Stores a source workbook snapshot (`wb`), sheet index, source range (`range`), cut/copy flag (`cut`), document UID (`doc_uid`), and plain text representation for interoperability with the host operating system clipboard [crates/engine/src/lib.rs:63-73]().
- **`Mode`**: Represents the current in-cell input state (`Ready`, `Enter`, `Edit`, `Point`) [crates/engine/src/lib.rs:76-83]().
- **`UiRequest`**: Emitted by commands to signal the frontend to open dialogs, display messages, initiate cell editing (`EditCell`), or open URLs [crates/engine/src/lib.rs:171-178]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserActionOrScriptRequest"] --> B["CommandExecution"]
    end

    subgraph "CodeEntitySpace"
        B --> C["Session::execute"]
        C --> D["DocState"]
        D --> E["Workbook"]
        D --> F["Calc"]
        D --> G["Selection"]
        C --> H["Clipboard"]
    end

    Sources: crates/engine/src/lib.rs:1-217
```
*(Sources: `crates/engine/src/lib.rs`)*

---

## 2. Command Registry and Specification System (`CommandSpec` & `cmd/*`)

GridCraft organizes all ribbon items, menus, and primitive engine mutations into a unified command registry [crates/engine/src/cmd/mod.rs:1-3]().

### Command Specification Schema

Each command is defined by a [`CommandSpec`](crates/engine/src/cmd/mod.rs) struct containing:
- `id`: A stable, Excel-aligned string identifier (e.g., `home.bold`, `data.sortAscending`, `cell.set`) [crates/engine/src/cmd/mod.rs:33]().
- `label`: Human-readable display name [crates/engine/src/cmd/mod.rs:34]().
- `menu`: Ribbon or menu hierarchy paths (e.g., `&["Home", "Font"]`) [crates/engine/src/cmd/mod.rs:35-36]().
- `shortcut`: Optional keybinding hint [crates/engine/src/cmd/mod.rs:37]().
- `params`: JSON parameter schema description [crates/engine/src/cmd/mod.rs:38]().
- `enabled`: A validation function of type `Fn(&Session) -> Result<(), String>` determining if the command can run under current conditions [crates/engine/src/cmd/mod.rs:30,39]().
- `run`: The execution closure or function pointer of type `Fn(&mut Session, &Json) -> Result<Json>` [crates/engine/src/cmd/mod.rs:29,40]().
- Flags governing journaling (`journal`) and undo capability (`undoable`) [crates/engine/src/cmd/mod.rs:41-42]().

The `cmd!` macro family simplifies the registration of commands with distinct undo and journal semantics [crates/engine/src/cmd/mod.rs:91-102](). All subcommand modules (`file`, `edit`, `format`, `sheet`, `insert`, `data`, `formulas`, `review`, `view`, `inspect`, `extra`, `draw`, `spelling`, `pivot`, `whatif`, `print`) aggregate their specs via [`command_specs()`](crates/engine/src/cmd/mod.rs:104-126) and look up commands using [`find_command()`](crates/engine/src/cmd/mod.rs:128-130) [crates/engine/src/cmd/mod.rs:4-19]().

```mermaid
graph TD
    subgraph "CommandRegistrationAndDispatch"
        CS["command_specs()"] --> M1["file::specs()"]
        CS --> M2["edit::specs()"]
        CS --> M3["format::specs()"]
        CS --> M4["data::specs()"]
        FC["find_command(id)"] --> CSpec["CommandSpec"]
        CSpec --> En["enabled(Session)"]
        CSpec --> RunFn["run(&mut Session, &Json)"]
    end

    Sources: crates/engine/src/cmd/mod.rs:1-130
```
*(Sources: `crates/engine/src/cmd/mod.rs`)*

---

## 3. Catalog and Feature Parity (`catalog.rs` & `xtask parity`)

GridCraft tracks feature completeness against Microsoft Excel through a structured catalog and automated tooling [docs/parity.md:1-7]().

- **Catalog Definitions**: The codebase maintains registry listings of ribbon features, mapping their implemented status to corresponding command IDs.
- **Parity Document Generation**: Running `cargo xtask parity` parses the command definitions and updates [`docs/parity.md`](docs/parity.md:1-4) automatically [docs/parity.md:3]().
- **Parity Metrics**: The parity document breaks down implementation percentages across individual Excel ribbon tabs (e.g., Home, Insert, Page Layout, Formulas, Data, Review, View) [docs/parity.md:9-26]().

---

## 4. Helper Subsystems (Clipboard, Fill, Selection, and Sorting)

The engine provides dedicated modules supporting range selection, clipboard manipulation, sequence filling, and table sorting.

- **Clipboard (`io` / `edit`)**: Manages cut, copy, and paste operations, handling rich block transfers including cell values, formula AST adjustments, and styling attributes across sheets and workbook instances [crates/engine/src/lib.rs:62-73]().
- **Selection (`selection.rs`)**: Manages multi-range selections, active cell tracking, and per-sheet selection memory [`DocState::sheet_selections`](crates/engine/src/lib.rs:97-98]().
- **Fill (`fill.rs`)**: Implements auto-fill mechanics (fill down, fill right, series generation) for numeric progressions, dates, and patterned text.
- **Sorting (`cmd/data.rs`)**: Provides multi-column ascending/descending sorting logic and custom sort rule application over workbook data ranges.

---

---

# Page: Editing, Formatting and Insert Commands

# Editing, Formatting and Insert Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/draw.rs](crates/engine/src/cmd/draw.rs)
- [crates/engine/src/cmd/insert.rs](crates/engine/src/cmd/insert.rs)
- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/model/src/sheet.rs](crates/model/src/sheet.rs)
- [crates/ui-egui/src/panes.rs](crates/ui-egui/src/panes.rs)

</details>



This page documents the engine modules responsible for user interactions and manipulations within GridCraft spreadsheets. It covers the command specifications and handlers for editing cells, applying formatting, inserting objects (charts, shapes, tables, sparklines, pictures, icons, and links), managing sheet and view properties, and processing freehand drawing/ink strokes.

---

## Purpose and Scope

The editing, formatting, and insertion subsystems act as the translation layer between user interface actions (or remote MCP/CLI control commands) and the core immutable workbook model. These operations are hosted primarily within the `crates/engine/src/cmd/` module (`draw.rs`, `insert.rs`, and related command files), interacting with structural definitions in `crates/model/` [crates/engine/src/cmd/draw.rs:1-2](), [crates/model/src/sheet.rs:1-65]().

Sources: `crates/engine/src/cmd/draw.rs:1-2`, `crates/model/src/sheet.rs:1-65`

---

## Drawing and Ink Commands (`draw.rs`)

The drawing subsystem enables freehand pen inputs, eraser functions, lasso selections, and heuristic conversion of rough ink annotations into geometric shapes. 

### Core Functions and Data Flow

Commands defined in `crates/engine/src/cmd/draw.rs::specs()` register actions such as `draw.pen`, `draw.eraser`, `draw.lasso`, `draw.stroke`, and `draw.inkToShape` [crates/engine/src/cmd/draw.rs:9-28]().

```
User Input / UI Canvas -> draw.stroke -> Point Normalization -> Sheet::shapes Push -> ShapeKind::Ink
                                                                                 |
                                             draw.inkToShape -> Geometric Analysis -> ShapeKind::[Rectangle|Ellipse|Triangle|Line]
```

- **`pen` / `eraser`**: Non-undoable state modifications that alter `Session::draw_tool`, `Session::draw_color`, and `Session::draw_width` [crates/engine/src/cmd/draw.rs:30-46]().
- **`stroke`**: Converts an array of coordinate points into an `Ink` shape stored inside the active sheet's `shapes` vector. Points are bounded to a maximum of 20,000 per stroke [crates/engine/src/cmd/draw.rs:52-94]().
- **`ink_to_shape`**: Evaluates the bounding box, closure state, corner proximity, and apex placement of an ink stroke to convert it into structured vector shapes (`ShapeKind::Rectangle`, `ShapeKind::Ellipse`, `ShapeKind::Triangle`, or `ShapeKind::Line`) [crates/engine/src/cmd/draw.rs:108-149]().

```mermaid
graph TD
    A["UserInkStroke"] --> B["draw::stroke"]
    B --> C["ParsePointsAndComputeBounds"]
    C --> D["ShapeKind::Ink Added to Sheet.shapes"]
    D --> E["draw::ink_to_shape"]
    E --> F{"Is Stroke Closed?"}
    F -- "No" --> G["ShapeKind::Line"]
    F -- "Yes" --> H["Evaluate Corners And Apex"]
    H --> I["ShapeKind::Rectangle / Ellipse / Triangle"]
```
Sources: `crates/engine/src/cmd/draw.rs:9-149`

---

## Insert and Object Commands (`insert.rs`)

The insertion command surface handles high-level structural constructs including tables, charts, sparklines, illustrations, links, and threaded comments.

### Command Catalog and Categories

Command specifications in `crates/engine/src/cmd/insert.rs` populate the ribbon tabs (`Insert`, `Home › Styles`, `Table`, `Review`) [crates/engine/src/cmd/insert.rs:1-155]():

| Command ID | Ribbon Group | Description |
| :--- | :--- | :--- |
| `insert.table` / `home.formatAsTable` | Insert / Tables, Home / Styles | Creates a `Table` range with filtering and formatting styles [crates/engine/src/cmd/insert.rs:13-30]() |
| `insert.chart` | Insert / Charts | Inserts charts (column, bar, line, pie, waterfall, etc.) [crates/engine/src/cmd/insert.rs:62-69]() |
| `insert.sparkline` | Insert / Sparklines | Inserts inline mini-charts (line, column, winLoss) [crates/engine/src/cmd/insert.rs:86-93]() |
| `insert.picture` / `insert.shape` | Insert / Illustrations | Inserts base64/path images or geometric vectors [crates/engine/src/cmd/insert.rs:94-111]() |
| `insert.link` | Insert / Links | Creates hyperlink associations over cells [crates/engine/src/cmd/insert.rs:128-135]() |
| `review.newComment` / `review.newNote` | Review / Comments & Notes | Attaches comment threads or standalone notes to `CellRef` keys [crates/engine/src/cmd/insert.rs:136-141]() |

Sources: `crates/engine/src/cmd/insert.rs:1-155`

---

## Workbook Model Representation (`sheet.rs`)

Inserted items and formatted properties are stored directly on the `Sheet` struct inside `crates/model/src/sheet.rs` [crates/model/src/sheet.rs:21-65]().

```rust
pub struct Sheet {
    pub name: String,
    pub cells: CellStore,
    pub cols: BTreeMap<u32, LineInfo>,
    pub rows: BTreeMap<u32, LineInfo>,
    pub merges: Vec<RangeRef>,
    pub freeze: Option<(u32, u32)>,
    pub tables: Vec<Table>,
    pub comments: BTreeMap<CellRef, Comment>,
    pub hyperlinks: BTreeMap<CellRef, Hyperlink>,
    pub charts: Vec<Chart>,
    pub images: Vec<Image>,
    pub shapes: Vec<Shape>,
    pub sparklines: Vec<Sparkline>,
    pub pivots: Vec<PivotTable>,
    // ...
}
```

Sources: `crates/model/src/sheet.rs:21-65`

---

## Natural Language Space to Code Entity Space Mapping

To bridge high-level user actions to internal codebase implementation, the following diagram maps functional commands to their corresponding handlers and structural containers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Draw Freehand Pen Stroke"]
        NL2["Insert Table / Format Range"]
        NL3["Insert Shape or Text Box"]
        NL4["Add Comment / Thread Reply"]
    end

    subgraph "CodeEntitySpace"
        CE1["crates/engine/src/cmd/draw.rs::stroke"]
        CE2["crates/engine/src/cmd/insert.rs::insert_table"]
        CE3["crates/engine/src/cmd/insert.rs::insert_shape"]
        CE4["crates/engine/src/cmd/insert.rs::comment"]
        
        M1["Sheet::shapes (Vec<Shape>)"]
        M2["Sheet::tables (Vec<Table>)"]
        M3["Sheet::comments (BTreeMap<CellRef, Comment>)"]
    end

    NL1 --> CE1 --> M1
    NL2 --> CE2 --> M2
    NL3 --> CE3 --> M1
    NL4 --> CE4 --> M3
```
Sources: `crates/engine/src/cmd/draw.rs:52-94`, `crates/engine/src/cmd/insert.rs:13-30`, `crates/engine/src/cmd/insert.rs:104-124`, `crates/model/src/sheet.rs:21-65`

---

# Page: Data Analysis: Pivot, What-If, Review

# Data Analysis: Pivot, What-If, Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/pivot.rs](crates/engine/src/cmd/pivot.rs)
- [crates/engine/src/cmd/print.rs](crates/engine/src/cmd/print.rs)
- [crates/engine/src/cmd/spelling.rs](crates/engine/src/cmd/spelling.rs)
- [crates/engine/src/cmd/whatif.rs](crates/engine/src/cmd/whatif.rs)
- [crates/engine/src/pivot.rs](crates/engine/src/pivot.rs)

</details>



## Purpose and Scope
This document details the technical implementation of advanced data analysis features in GridCraft (`crates/engine`), covering the PivotTable engine and command set (`[crates/engine/src/cmd/pivot.rs:1-171]()`, `[crates/engine/src/pivot.rs:1-176]()`), What-If analysis tooling including Goal Seek and Scenarios (`[crates/engine/src/cmd/whatif.rs:1-87]()`), spelling review and proofing utilities (`[crates/engine/src/cmd/spelling.rs:1-19]()`), and printing, inspection, and PDF export subsystems (`[crates/engine/src/cmd/print.rs:1-58]()`).

---

## 1. PivotTable Engine & Commands

The pivot architecture separates source ingestion, multidimensional aggregation, layout rendering, and command handling. 

### Source Resolution and Data Reading
Pivot tables read data ranges, named ranges, or Excel tables via `[crates/engine/src/pivot.rs:resolve_source]()` and ingest them into memory structures using `[crates/engine/src/pivot.rs:read_source]()`. Constraints such as `MAX_SOURCE_CELLS` (`10,000,000`) and `MAX_OUTPUT_CELLS` (`2,000,000`) protect memory boundaries during processing (`[crates/engine/src/pivot.rs:15-22]()`).

```rust
pub struct Source {
    pub sheet: usize,
    pub range: RangeRef,
    pub headers: Vec<String>,
    pub formats: Vec<String>,
    pub numeric: Vec<bool>,
    pub dates: Vec<bool>,
    pub rows: Vec<Vec<Value>>,
}
```
*Sources: `[crates/engine/src/pivot.rs:28-40]()`*

### Command Surface
The pivot command set (`[crates/engine/src/cmd/pivot.rs:17-171]()`) exposes operations like `insert.pivotTable`, `pivot.addField`, `pivot.valueSettings`, `pivot.group`, and `data.refreshAll`. Every alteration re-renders the report as a single atomic undo step.

### Diagram: Pivot Request Routing to Code Entities
The following diagram maps high-level user actions in natural language space to specific functions and modules within `crates/engine`.

```mermaid
graph TD
    A["Insert PivotTable UI"] -->|Execute| B["crates/engine/src/cmd/pivot.rs::insert_pivot"]
    C["Refresh All Data"] -->|Execute| D["crates/engine/src/cmd/pivot.rs::refresh_all"]
    B --> E["crates/engine/src/pivot.rs::resolve_source"]
    D --> E
    E --> F["crates/engine/src/pivot.rs::read_source"]
    F --> G["crates/engine/src/pivot.rs::Source struct"]
    
    subgraph "Code Entity Space"
        B
        D
        E
        F
        G
    end
```
*Sources: `[crates/engine/src/cmd/pivot.rs:17-164]`, `[crates/engine/src/pivot.rs:28-77]()`*

---

## 2. What-If Analysis Engine

The What-If engine (`[crates/engine/src/cmd/whatif.rs:1-87]`) implements Goal Seek, Scenario Manager, and Data Tables. 

### Trial-Based Evaluation Model
To evaluate speculative data inputs without permanently mutating the document graph during calculation exploration, the workbook state leverages copy-on-write (CoW) semantics. Every trial clones the workbook structure cheaply, overwrites targeted input cells, and executes dependent cell recalculations using `gridcraft_calc` (`[crates/engine/src/cmd/whatif.rs:1-7]()`).

*   **Goal Seek (`data.goalSeek`)**: Employs a secant search algorithm combined with bisection once an answer is bracketed, terminating within `Maximum Change` (`0.001`) or `Maximum Iterations` (`100`) (`[crates/engine/src/cmd/whatif.rs:21-29]()`).
*   **Scenario Manager (`data.scenarioManager`)**: Records named collections of changing cell states and generates comparison summaries via `data.scenarioSummary` (`[crates/engine/src/cmd/whatif.rs:31-58]()`).
*   **Data Tables (`data.dataTable`)**: Evaluates one-variable or two-variable substitutions across grids up to `100,000` cells, outputting static calculated snapshots (`[crates/engine/src/cmd/whatif.rs:60-67]()`).

*Sources: `[crates/engine/src/cmd/whatif.rs:1-87]()`*

---

## 3. Spelling, Review, and Proofing

Spelling validation and proofing operations (`[crates/engine/src/cmd/spelling.rs:1-19]()`) inspect text nodes across worksheet cells.

### Dictionary and Suggestion Mechanics
The dictionary subsystem initializes a thread-safe `OnceLock<HashSet<String>>` loaded from system word lists (e.g., `/usr/share/dict/words`) or appended user dictionary preferences (`[crates/engine/src/cmd/spelling.rs:21-36]`, `[crates/engine/src/cmd/spelling.rs:144-150]()`).

```rust
fn suggestions(w: &str) -> Vec<String> {
    let dict = dictionary();
    let l = w.to_lowercase();
    let mut out: Vec<String> = edits1(&l).into_iter().filter(|c| dict.contains(c)).collect();
    out.sort();
    out.dedup();
    out.truncate(6);
    ...
}
```
*Sources: `[crates/engine/src/cmd/spelling.rs:21-36]`, `[crates/engine/src/cmd/spelling.rs:90-109]()`*

---

## 4. Print, Inspect, and PDF Export

Printing and PDF export pipelines are implemented in `[crates/engine/src/cmd/print.rs:1-58]()`. 

### Pagination and Layout Engine
Sheets are paginated using an Excel-compatible "down, then over" flow. The layout engine calculates print boundaries based on print areas, used ranges, manual page breaks, repeating title rows/columns, and scaling requirements (`[crates/engine/src/cmd/print.rs:1-113]()`).

```rust
pub struct SheetLayout {
    pub sheet: usize,
    pub settings: PrintSettings,
    pub page_w: f32,
    pub page_h: f32,
    pub margins: [f32; 6],
    pub scale: f32,
    pub area: RangeRef,
    pub row_bands: Vec<(u32, u32)>,
    pub col_bands: Vec<(u32, u32)>,
    pub pages: Vec<(usize, usize)>,
    pub title_rows: Option<(u32, u32)>,
    pub title_cols: Option<(u32, u32)>,
    pub heading_w: f32,
    pub heading_h: f32,
}
```
*Sources: `[crates/engine/src/cmd/print.rs:1-113]()`*

### Diagram: Print and Export Routing
The diagram below maps print/export user intents to internal print service modules and PDF generation entities.

```mermaid
graph TD
    A["File -> Export PDF Menu"] -->|Execute| B["crates/engine/src/cmd/print.rs::export_pdf"]
    C["File -> Print Menu"] -->|Execute| D["crates/engine/src/cmd/print.rs::print"]
    E["Page Layout -> Page Setup"] -->|Execute| F["crates/engine/src/cmd/print.rs::page_setup"]
    
    B --> G["crates/engine/src/cmd/print.rs::SheetLayout"]
    D --> G
    G --> H["gridcraft_pdf::PdfDoc"]
    
    subgraph "Code Entity Space"
        B
        D
        F
        G
        H
    end
```
*Sources: `[crates/engine/src/cmd/print.rs:19-58]`, `[crates/engine/src/cmd/print.rs:94-113]`*

---

# Page: File Formats & Export

# File Formats & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/xlsx/src/lib.rs](crates/xlsx/src/lib.rs)
- [crates/xlsx/src/pivot.rs](crates/xlsx/src/pivot.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of GridCraft's file formats, round-tripping subsystems, and export capabilities. GridCraft implements a clean-room parser and writer for Office Open XML SpreadsheetML (`.xlsx`/`.xlsm`) packages and CSV files, bounded for memory safety and WebAssembly compatibility [crates/xlsx/src/lib.rs:1-12](). Additionally, it includes a self-contained PDF generation engine and a layout toolkit for charts and sparklines.

For fine-grained technical details, implementation mechanics, and test corpora, refer to the child pages:
- [XLSX Reader/Writer](#4.1)
- [PDF Export & Chart Rendering](#4.2)

---

## 4.1 XLSX & CSV Interoperability

GridCraft interacts with external spreadsheet ecosystems by providing package-level parsing and serialization that operates entirely on byte slices without relying on direct file system access [crates/xlsx/src/lib.rs:1-5](). The crate `crates/xlsx` exposes format sniffing [crates/xlsx/src/lib.rs:100-117](), lenient error recovery reporting (`ReadReport`) [crates/xlsx/src/lib.rs:50-62](), and domain-specific translation for complex OOXML structures such as PivotTables [crates/xlsx/src/pivot.rs:1-13], styles [crates/xlsx/src/lib.rs:22](), and embedded drawings [crates/xlsx/src/lib.rs:15]().

```
Title: File Format Pipeline and Code Entities

graph TD
    BytesIn["User Byte Slice"] --> Sniff["sniff() [crates/xlsx/src/lib.rs:100-117]"]
    Sniff -->|PK Zip Header| ReadXlsx["read_xlsx() [crates/xlsx/src/lib.rs:65-67]"]
    Sniff -->|Text Content| ReadCsv["read_csv() [crates/xlsx/src/lib.rs:34]"]
    ReadXlsx --> Workbook["Workbook Model [crates/model]"]
    Workbook --> WriteXlsx["write_xlsx() [crates/xlsx/src/lib.rs:70-72]"]
    WriteXlsx --> ErrHandling["IoError [crates/xlsx/src/lib.rs:37-47]"]
```
Sources: `crates/xlsx/src/lib.rs:34-117`

For details on package structures, cell caching, and pivot tables, see [XLSX Reader/Writer](#4.1).

---

## 4.2 Document Export & Chart Rendering

GridCraft features a self-contained PDF 1.7 writer (`crates/pdf`) that supports standard 14 PostScript fonts, text width metrics [crates/pdf/src/lib.rs:147-150](), character encoding translation, and vector primitives without external dependencies [crates/pdf/src/lib.rs:1-10](). Alongside document export, the charting subsystem (`crates/chart`) handles toolkit-agnostic chart layouts, axis scale computations, and sparkline rendering.

```
Title: PDF Metrics and Text Rendering Entities

graph TD
    RawText["String Input"] --> TextWidth["text_width() [crates/pdf/src/lib.rs:147-150]"]
    TextWidth --> FontTarget["Font [crates/pdf/src/lib.rs:22-37]"]
    FontTarget --> CharWidth["char_width() [crates/pdf/src/lib.rs:120-144]"]
    RawText --> Encoding["win_ansi() [crates/pdf/src/lib.rs:153-189]"]
    Encoding --> PdfStream["PDF Output Stream"]
```
Sources: `crates/pdf/src/lib.rs:22-189`

For details on PDF layout calculations and chart coordinate mapping, see [PDF Export & Chart Rendering](#4.2).

---

# Page: XLSX Reader/Writer

# XLSX Reader/Writer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/xlsx/src/drawing.rs](crates/xlsx/src/drawing.rs)
- [crates/xlsx/src/lib.rs](crates/xlsx/src/lib.rs)
- [crates/xlsx/src/pivot.rs](crates/xlsx/src/pivot.rs)
- [crates/xlsx/src/read.rs](crates/xlsx/src/read.rs)
- [crates/xlsx/src/styles.rs](crates/xlsx/src/styles.rs)
- [crates/xlsx/src/tests/mod.rs](crates/xlsx/src/tests/mod.rs)
- [crates/xlsx/src/tests/pivot_tests.rs](crates/xlsx/src/tests/pivot_tests.rs)
- [crates/xlsx/src/write.rs](crates/xlsx/src/write.rs)

</details>



The `crates/xlsx` library implements a clean-room parser and serializer for Microsoft Excel Open XML SpreadsheetML (`.xlsx`/`.xlsm`) and CSV formats [crates/xlsx/src/lib.rs:1-12](). Designed from ECMA-376 / ISO/IEC 29500 specifications and observed software behavior [crates/xlsx/src/lib.rs:1-12](), the crate operates entirely on byte slices without file system dependencies, ensuring full compatibility with WebAssembly targets [crates/xlsx/src/lib.rs:1-12](). 

It enforces strict parsing boundaries: decompressed parts are capped (512 MB per part, 1 GB per package), cell locations exceeding Excel grid limits are discarded, and XML nesting depth is restricted [crates/xlsx/src/lib.rs:1-12](). Lenient recovery mechanics skip malformed optional parts while logging non-fatal diagnostics into [`ReadReport::warnings`] [crates/xlsx/src/lib.rs:6-9, 49-62]().

---

## Read/Write Pipeline Architecture

The orchestration of XLSX package consumption and production coordinates several internal structures: [`Ctx`] (shared read context) [crates/xlsx/src/read.rs:13-29](), [`Out`] (package builder) [crates/xlsx/src/write.rs:85-100](), and [`Package`] (ZIP file wrapper) [crates/xlsx/src/package.rs](). 

### Reading Pipeline (`read_xlsx`)
The primary entry point `read_xlsx` opens the ZIP package via [`Package::open`] [crates/xlsx/src/read.rs:65-66](), locates the workbook relationship via `officeDocument` [crates/xlsx/src/read.rs:80-81](), parses root properties (`workbookPr`, `calcPr`, `workbookProtection`) [crates/xlsx/src/read.rs:148-171](), streams shared strings (`si` elements via [`xml::parse_streaming`]) [crates/xlsx/src/read.rs:120-135](), and initializes styles/themes before mapping worksheets [crates/xlsx/src/read.rs:101-177]().

### Writing Pipeline (`write_xlsx`)
The serializer [`write_xlsx`] validates worksheet presence [crates/xlsx/src/write.rs:129-132](), allocates an [`Out`] accumulator instance [crates/xlsx/src/write.rs:133-147](), iterates over workbook sheets to invoke sheet-level serializers [`crate::sheet_write::write_sheet`], resolves PivotTable cache entries [`crate::pivot::PivotWriter`], and compiles root relationships, content types, and parts into a ZIP byte vector [crates/xlsx/src/write.rs:160-181]().

```mermaid
graph TD
    subgraph "Natural Space: Package Ingestion"
        A["Raw XLSX Bytes"] --> B["Package::open"]
    end

    subgraph "Code Entity Space: read::rs & write::rs Pipeline"
        B --> C["read::read_xlsx"]
        C --> D["Ctx State Init"]
        D --> E["xml::parse_streaming"]
        D --> F["read_styles & theme"]
        D --> G["sheet_read::read_sheet"]
        
        H["Workbook Model"] --> I["write::write_xlsx"]
        I --> J["Out Builder"]
        J --> K["sheet_write::write_sheet"]
        K --> L["ZipOut Serialization"]
        L --> M["Output XLSX Bytes"]
    end

    Sources: [crates/xlsx/src/read.rs:65-177](), [crates/xlsx/src/write.rs:129-181]()
```
*Figure 4.1.1: XLSX Reader and Writer Pipeline Data Flow.*

Sources: [crates/xlsx/src/lib.rs:1-12](), [crates/xlsx/src/read.rs:13-177](), [crates/xlsx/src/write.rs:85-181]()

---

## Styles, Themes, and DrawingML

The submodules `styles.rs`, `theme.rs`, and `drawing.rs` map rich OpenXML formatting and graphic structures to model definitions.

### Styles Management (`styles.rs`)
`read_styles` processes `styles.xml` into a [`StylesIn`] struct, populating cell format mappings (`cellXfs` mapped via [`Ctx::xf_map`]), differential formats (`dxfs`), palette definitions, named cell styles, and custom number formats [`crates/xlsx/src/styles.rs:1-29`](). Font properties (such as bold, italic, underline, vertical alignment, and colors) are decoded using [`read_font`] [`crates/xlsx/src/styles.rs:60-93]() and fill patterns via [`read_fill`] [`crates/xlsx/src/styles.rs:145-170]() with differential format fallback handling.

### Drawings and Shapes (`drawing.rs`)
Spreadsheet drawings (`xl/drawings/drawingN.xml`) are parsed via [`read_drawing`] [`crates/xlsx/src/drawing.rs:114-161`](). Anchor elements (`twoCellAnchor`, `oneCellAnchor`, `absoluteAnchor`) are translated into model [`Anchor`] structures using [`read_anchor`] [`crates/xlsx/src/drawing.rs:34-67`](). Embedded images retrieve their binaries from package relationships and assign MIME types using [`mime_for`] [`crates/xlsx/src/drawing.rs:98-112]() while graphic frames handle embedded charts and shapes.

```mermaid
graph TD
    subgraph "Natural Space: Drawing & Style Definitions"
        A["styles.xml"] --> B["styles::read_styles"]
        C["drawingN.xml"] --> D["drawing::read_drawing"]
    end

    subgraph "Code Entity Space: Model Target Mappings"
        B --> E["Ctx::xf_map / StyleTable"]
        D --> F["Anchor Parsing read_anchor"]
        D --> G["Image Extraction mime_for"]
        D --> H["Chart / Shape Push sheet.images"]
    end

    Sources: [crates/xlsx/src/drawing.rs:34-161](), [crates/xlsx/src/styles.rs:1-29]()
```
*Figure 4.1.2: Styles and DrawingML Subsystem Architecture.*

Sources: [crates/xlsx/src/drawing.rs:1-161](), [crates/xlsx/src/styles.rs:1-716]()

---

## Pivot Tables and Parts

PivotTables and their caches (`xl/pivotCache/pivotCacheDefinitionN.xml`, `pivotCacheRecordsN.xml`, and `pivotTable/pivotTableN.xml`) are handled by [`crates/xlsx/src/pivot.rs`] [crates/xlsx/src/pivot.rs:1-14](). 

The writer evaluates source cells up to [`MAX_SOURCE_CELLS`] and generates shared items or date group definitions [`crates/xlsx/src/pivot.rs:31-8`](). During reading, cache definitions, record sources, field names, report layouts, aggregation functions (`PivotFunc`), and value display modifications (`PivotShowAs`) are loaded directly into model [`PivotTable`] structures [crates/xlsx/src/pivot.rs:10-20]().

| OpenXML Part | Model Target | Key Responsibilities |
| :--- | :--- | :--- |
| `pivotCacheDefinitionN.xml` | [`PivotTable`] Source | Fields, source ranges, custom groupings |
| `pivotCacheRecordsN.xml` | Source Data Snapshot | Caching record lists (omitted if `> MAX_RECORD_CELLS`) |
| `pivotTableN.xml` | [`PivotLayout`], Filters | Row/column axes, data fields, subtotal flags |

Sources: [crates/xlsx/src/pivot.rs:1-42]()

---

## Test Corpora and Round-Trip Tests

Integration test coverage across `crates/xlsx/src/tests/` verifies package robustness, malformed payload resilience, and round-trip fidelity [crates/xlsx/src/tests/mod.rs:1-9]().

- **Zip Builder Utility**: [`make_zip`] constructs synthetic package byte arrays from component pairs for testing [crates/xlsx/src/tests/mod.rs:11-19]().
- **Minimal Sheet Fixtures**: [`minimal`] generates structurally valid single-sheet workbook zip buffers with customizable XML bodies [crates/xlsx/src/tests/mod.rs:26-47]().
- **Engine Integration**: Tests such as `xlsx_roundtrip_through_engine` perform full-cycle verification by taking session state, exporting to XLSX base64 bytes via `file.saveBytes`, reopening via `file.open`, and validating calculations [crates/engine/src/tests.rs:138-146]().

Sources: [crates/engine/src/tests.rs:138-146](), [crates/xlsx/src/tests/mod.rs:1-47]()

---

# Page: PDF Export & Chart Rendering

# PDF Export & Chart Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pdf/Cargo.toml](crates/pdf/Cargo.toml)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/metrics.rs](crates/pdf/src/metrics.rs)
- [crates/pdf/src/tests.rs](crates/pdf/src/tests.rs)
- [crates/ui-egui/src/chartview.rs](crates/ui-egui/src/chartview.rs)

</details>



This page details the implementation of GridCraft's document export and chart rendering pipelines, encompassing the self-contained PDF generation engine (`crates/pdf`) and the toolkit-agnostic chart primitive rendering and layout system (`crates/chart` via `crates/ui-egui/src/chartview.rs`). 

---

## 1. PDF Export Engine (`gridcraft-pdf`)

The `gridcraft-pdf` crate provides a zero-dependency, self-contained PDF 1.7 writer optimized for print outputs and document export `[crates/pdf/Cargo.toml:1-12]`, `[crates/pdf/src/lib.rs:1-10]`. To avoid external dependencies, streams are written uncompressed, except for trivial RunLengthDecode filters used on image soft masks `[crates/pdf/src/lib.rs:9-10]`.

### Core Architectural Components

Coordinates follow a top-left origin model where the $y$-axis grows downward, aligning with standard layout engines `[crates/pdf/src/lib.rs:6-7]`. 

```mermaid
graph TD
    sub5[""PdfDoc struct""]
    sub6[""add_page(width, height)""]
    sub7[""Font and Family enums""]
    sub8[""run_length compression""]
    
    sub5 -->|Manages| sub6
    sub7 -->|Defines standard fonts| sub5
    sub8 -->|Encodes image alpha masks| sub5

    classDef default stroke:#000,fill:#fff;
```
*Sources: `[crates/pdf/src/lib.rs:1-191]`, `[crates/pdf/src/tests.rs:1-160]`*

The `PdfDoc` struct acts as the primary builder, managing pages, resources, object cross-reference tables (`xref`), and trailers `[crates/pdf/src/tests.rs:10-44]`. Text metrics rely on subsetted Adobe Core 14 font metrics embedded directly in the crate (`crates/pdf/src/metrics.rs`) without requiring external font file binaries `[crates/pdf/src/metrics.rs:1-13]`.

### Font Management & Character Mapping

The engine supports the standard 14 PostScript fonts (excluding Symbol and ZapfDingbats) through the `Font` enum and family mappings via `Family` `[crates/pdf/src/lib.rs:21-46]`. Character widths are mapped to 1/1000ths of an em using built-in arrays (`metrics::HELVETICA`, `metrics::TIMES`, etc.) `[crates/pdf/src/lib.rs:120-144]`, `[crates/pdf/src/metrics.rs:1-65]`. 

* **`text_width(font: Font, size: f32, text: &str) -> f32`**: Sums character advance widths to compute precise text block metrics for layout alignment `[crates/pdf/src/lib.rs:146-150]`.
* **`win_ansi(c: char) -> u8`**: Translates Unicode code points into `WinAnsiEncoding` (CP1252) byte indices, safely falling back to `?` for unmappable glyphs `[crates/pdf/src/lib.rs:152-189]`.

```
Sources: [crates/pdf/src/lib.rs:21-191](), [crates/pdf/src/metrics.rs:1-114]()
```

### Vector Operations & Image Handling

Vector drawing commands—such as `fill_rect`, `rect_stroke`, `stroke_line`, `stroke_line_dashed`, `polygon`, and `circle`—emit direct PDF operators into the current page content stream `[crates/pdf/src/tests.rs:50-60]`.

For images containing transparency, `image_rgba` splits the RGBA pixel buffer into an RGB image XObject and a separate soft mask (`/SMask`) processed via run-length encoding (`run_length`) to reduce output size without external compression libraries `[crates/pdf/src/lib.rs:6-7]`, `[crates/pdf/src/tests.rs:80-130]`.

```
Sources: [crates/pdf/src/lib.rs:1-191](), [crates/pdf/src/tests.rs:47-96]()
```

---

## 2. Chart Rendering & Toolkit-Agnostic Layout

Charts and floating shapes are modeled independently of specific UI toolkits, allowing them to be rendered both interactively in `ui-egui` and exported via PDF or print routines. The `gridcraft-chart` crate generates intermediate layout primitives (`Prim`) that UI layers paint onto their respective canvases `[crates/ui-egui/src/chartview.rs:1-12]`.

### Primitive Rendering Pipeline (`Prim`)

The `paint_prims` function interprets the toolkit-agnostic primitive list and renders them using `egui` painting commands `[crates/ui-egui/src/chartview.rs:33-138]`.

```mermaid
graph TD
    sub1[""gridcraft_chart::Prim""]
    sub2[""paint_prims()""]
    sub3[""Prim::Rect""]
    sub4[""Prim::Line""]
    sub5[""Prim::Polygon""]
    sub6[""Prim::Wedge""]
    sub7[""Prim::Circle""]
    sub8[""Prim::Text""]

    sub1 --> sub2
    sub2 --> sub3
    sub2 --> sub4
    sub2 --> sub5
    sub2 --> sub6
    sub2 --> sub7
    sub2 --> sub8

    classDef default stroke:#000,fill:#fff;
```
*Sources: `[crates/ui-egui/src/chartview.rs:1-138]`*

The `Prim` enum maps to the following rendering logic:
* **`Prim::Rect`**: Draws filled or stroked rectangles with optional corner rounding radii `[crates/ui-egui/src/chartview.rs:37-45]`.
* **`Prim::Line`**: Supports solid line paths or dashed stroke patterns using `egui::Shape::dashed_line` `[crates/ui-egui/src/chartview.rs:46-56]`.
* **`Prim::Polygon`**: Handles arbitrary polygons, checking convexity via `is_convex` to optimize triangulation for simple shapes or generating area meshes for concave regions `[crates/ui-egui/src/chartview.rs:57-73, 140-157]`.
* **`Prim::Wedge`**: Renders pie/doughnut chart slices by tessellating angular sectors into `egui::Mesh` triangles with inner and outer radii `[crates/ui-egui/src/chartview.rs:74-100]`.
* **`Prim::Circle`**: Draws filled or outlined circles given a center point and radius `[crates/ui-egui/src/chartview.rs:101-108]`.
* **`Prim::Text`**: Layouts text strings with horizontal/vertical alignment anchors and optional rotation angles `[crates/ui-egui/src/chartview.rs:109-135]`.

```
Sources: [crates/ui-egui/src/chartview.rs:33-157]()
```

### Text Measurement & Layout Integration (`EguiMeasure`)

To enable toolkit-agnostic chart layout algorithms to calculate label bounding boxes without depending on `egui`, `gridcraft-chart` defines a `Measure` trait. The UI integration layer implements this via `EguiMeasure`:

```rust
struct EguiMeasure<'a> {
    painter: &'a Painter,
    z: f32,
}
```
`[crates/ui-egui/src/chartview.rs:20-23]`

By implementing `gridcraft_chart::Measure` for `EguiMeasure`, the engine delegates text width calculations directly back to the active `egui::Painter` typography pipeline, accounting for scaling factors (`z`) and font bold weights `[crates/ui-egui/src/chartview.rs:25-30]`.

```
Sources: [crates/ui-egui/src/chartview.rs:20-30]()
```

---

# Page: User Interface (ui-egui)

# User Interface (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)

</details>



The `gridcraft-ui-egui` crate provides the graphical user interface for GridCraft, implemented using the `egui` immediate mode GUI library [crates/ui-egui/Cargo.toml:2-2](). It presents an Excel-style window, including a ribbon, formula bar, grid, sheet tabs, and status bar [crates/ui-egui/src/lib.rs:1-2](). This UI layer is designed to be thin, primarily reading engine state and executing commands through the `SheetApp::run` method [crates/ui-egui/src/lib.rs:4-5](). All UI functionalities are also accessible via a control channel, enabling programmatic interaction [crates/ui-egui/src/lib.rs:5-5]().

This page provides a high-level overview of the `ui-egui` crate's architecture, its core components, and how they interact with the underlying `gridcraft-engine`. Detailed explanations of specific UI subsystems are covered in dedicated child pages.

## Application Shell & State

The `SheetApp` struct is the central component of the egui frontend, managing the application's overall state and lifecycle [crates/ui-egui/src/lib.rs:91-112](). It holds the `Session` from `gridcraft-engine`, UI preferences (`UiState`), per-sheet view states (`SheetView`), and various UI elements like the editor, dialogs, and message boxes [crates/ui-egui/src/lib.rs:92-108](). `SheetApp` also provides methods for running engine commands and handling UI-specific commands [crates/ui-egui/src/lib.rs:149-188](). The `Services` struct defines host-provided functionalities such as file pickers and URL opening, which integrate the UI with the underlying platform [crates/ui-egui/src/lib.rs:67-77]().

For details, see [Application Shell & State](#5.1).

### SheetApp Lifecycle

The `SheetApp` is initialized with a `Session` and `Services` [crates/ui-egui/src/lib.rs:114-115](). It sets up the egui context, including fonts and visual themes, via `setup_context` [crates/ui-egui/src/lib.rs:143-146](). Commands, whether engine-related or UI-specific, are executed through `SheetApp::run` [crates/ui-egui/src/lib.rs:149-157](). Errors from command execution are handled by `run_or_alert`, which can display toasts or message boxes [crates/ui-egui/src/lib.rs:160-167]().

Title: "SheetApp" Lifecycle
```mermaid
graph TD
    A[SheetApp::new] --> B{Initialize Session & Services};
    B --> C{Setup egui Context};
    C --> D{Event Loop};
    D -- User Input / Control Request --> E{SheetApp::run(id, params)};
    E -- UI-only Command --> F{run_ui_command};
    E -- Engine Command --> G{session.run(id, params)};
    F -- Updates UiState / Dialogs --> D;
    G -- Handles UiRequest --> H{after_engine};
    H -- Updates UI based on engine state --> D;
    E -- Error --> I{run_or_alert};
    I -- Displays Toast / Message Box --> D;
```
Sources: [crates/ui-egui/src/lib.rs:91-112](), [crates/ui-egui/src/lib.rs:114-115](), [crates/ui-egui/src/lib.rs:143-146](), [crates/ui-egui/src/lib.rs:149-157](), [crates/ui-egui/src/lib.rs:160-167]()

## Grid Rendering & Interaction

The `grid` module is responsible for rendering the spreadsheet grid and handling user interactions within it [crates/ui-egui/src/lib.rs:15-15](). This includes managing the geometry of cells, virtualized painting of quadrants, handling frozen panes, and processing drag states. Keyboard input for navigation and editing is also managed here. The `GridState` struct holds various UI-specific settings related to grid appearance, such as last used border, fill, and font colors [crates/ui-egui/src/lib.rs:127-132]().

For details, see [Grid Rendering & Interaction](#5.2).

## Formula Editing & Formula Bar

The `formula_bar` and `editor` modules manage the formula editing experience [crates/ui-egui/src/lib.rs:13-14](), [crates/ui-egui/src/lib.rs:14-14](). This includes the formula bar itself, the in-cell editor, and features like "point mode" for selecting cell ranges, autocomplete suggestions, and reference coloring. The `EditState` struct within `SheetApp` tracks the current state of the formula editor [crates/ui-egui/src/lib.rs:95-95]().

For details, see [Formula Editing & Formula Bar](#5.3).

## Ribbon, Tabs, Panes and Icons

The `ribbon` module implements the command surface, similar to Excel's ribbon interface [crates/ui-egui/src/lib.rs:19-19](). This includes various tabs and controls for executing commands. The `tabs` and `panes` modules manage sheet tabs and task panes (e.g., for comments, watch windows, selection details, or chart formatting) [crates/ui-egui/src/lib.rs:17-17](), [crates/ui-egui/src/lib.rs:20-20](). The `icons` module provides the icon set used throughout the UI [crates/ui-egui/src/lib.rs:16-16](). The `UiState` struct stores preferences related to the ribbon, such as the active tab and its collapsed state [crates/ui-egui/src/lib.rs:38-39]().

For details, see [Ribbon, Tabs, Panes and Icons](#5.4).

## UI Testing & Snapshots

The `gridcraft-ui-egui` crate utilizes `egui_kittest` for interaction tests and visual snapshot testing [crates/ui-egui/Cargo.toml:21-21](). This allows for verifying UI behavior and appearance across changes. Snapshots are also used to generate documentation screenshots, ensuring visual consistency and correctness. The `control::Shots` field within `SheetApp` is related to managing these snapshots [crates/ui-egui/src/lib.rs:108-108]().

For details, see [UI Testing & Snapshots](#5.5).

Title: `gridcraft-ui-egui` Module Overview
```mermaid
graph TD
    subgraph "gridcraft-ui-egui"
        A[SheetApp] --> B(UiState);
        A --> C(SheetView);
        A --> D(Services);
        A --> E(editor::EditState);
        A --> F(dialogs::Dialog);
        A --> G(grid::GridState);
        A --> H(control::Shots);

        subgraph "UI Subsystems"
            I[ribbon.rs] --> A;
            J[formula_bar.rs] --> A;
            K[grid.rs] --> A;
            L[tabs.rs] --> A;
            M[panes.rs] --> A;
            N[icons.rs];
            O[credits.rs];
            P[chartview.rs];
            Q[pivot_pane.rs];
            R[theme.rs];
            S[widgets.rs];
        end

        I --> N;
        J --> E;
        K --> G;
        L --> C;
        M --> P;
        M --> Q;
        A -- "Uses" --> I;
        A -- "Uses" --> J;
        A -- "Uses" --> K;
        A -- "Uses" --> L;
        A -- "Uses" --> M;
        A -- "Uses" --> N;
        A -- "Uses" --> O;
        A -- "Uses" --> P;
        A -- "Uses" --> Q;
        A -- "Uses" --> R;
        A -- "Uses" --> S;
    end

    subgraph "Dependencies"
        gridcraft_engine --> A;
        egui --> A;
        serde --> A;
        serde_json --> A;
        log --> A;
        image --> A;
        egui_kittest --> H;
    end
```
Sources: [crates/ui-egui/src/lib.rs:9-22](), [crates/ui-egui/src/lib.rs:36-44](), [crates/ui-egui/src/lib.rs:60-64](), [crates/ui-egui/src/lib.rs:67-77](), [crates/ui-egui/src/lib.rs:91-112](), [crates/ui-egui/Cargo.toml:12-21]()

---

# Page: Application Shell & State

# 5.1. Application Shell & State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)

</details>



This page details the core components of the GridCraft egui frontend, focusing on the `SheetApp` lifecycle, UI state management, interaction with host services, and the handling of user input and application messages. It covers the `SheetApp` struct, `UiState` for persistent preferences, `SheetView` for per-sheet display settings, and the `Services` and `Inbox` mechanisms for platform integration. The page also explains the frame logic, autosave functionality, and how dialogs and message boxes are managed.

## SheetApp: The Application Core

The `SheetApp` struct [crates/ui-egui/src/lib.rs:91-111]() is the central hub of the egui frontend. It encapsulates the entire application state and provides methods for interacting with the `gridcraft-engine` session and managing the user interface.

```mermaid
graph TD
    subgraph "GridCraft Application"
        A[SheetApp] --> B(Session);
        A --> C(UiState);
        A --> D(HashMap<SheetId, SheetView>);
        A --> E(Option<EditState>);
        A --> F(Option<Dialog>);
        A --> G(Option<Message>);
        A --> H(Services);
        A --> I(GridState);
        A --> J(Perf);
        A --> K(ControlRequest Receiver);
        A --> L(Synthetic Input Queue);
    end

    subgraph "Engine Layer"
        B --> M(Workbook Model);
        B --> N(Command System);
    end

    subgraph "UI Components"
        C --> C1(Dark Mode);
        C --> C2(Ribbon State);
        C --> C3(Formula Bar State);
        C --> C4(Recent Files);
        D --> D1(Scroll Position);
        E --> E1(Formula Editor State);
        F --> F1(Dialog Definition);
        G --> G1(Message Box Content);
        H --> H1(File Pickers);
        H --> H2(URL Opener);
        H --> H3(File Downloader);
        H --> H4(Async File Opener);
        H --> H5(Inbox);
        I --> I1(Grid Rendering State);
        K --> K1(Control Channel);
        L --> L1(Agent Input);
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#cfc,stroke:#333,stroke-width:2px
    style D fill:#cfc,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
    style F fill:#cfc,stroke:#333,stroke-width:2px
    style G fill:#cfc,stroke:#333,stroke-width:2px
    style H fill:#fcc,stroke:#333,stroke-width:2px
    style I fill:#cfc,stroke:#333,stroke-width:2px
    style J fill:#eee,stroke:#333,stroke-width:1px
    style K fill:#eee,stroke:#333,stroke-width:1px
    style L fill:#eee,stroke:#333,stroke-width:1px
```
**Diagram: SheetApp Structure and Dependencies**
Sources: [crates/ui-egui/src/lib.rs:91-111]()

Key fields of `SheetApp` include:
*   `session`: An instance of `gridcraft_engine::Session` [crates/ui-egui/src/lib.rs:92](), which manages the workbook model and command execution.
*   `ui`: Stores persistent UI preferences in a `UiState` struct [crates/ui-egui/src/lib.rs:93]().
*   `views`: A `HashMap` mapping sheet IDs to `SheetView` instances [crates/ui-egui/src/lib.rs:94](), holding per-sheet display state like scroll position.
*   `editor`: An `Option<editor::EditState>` [crates/ui-egui/src/lib.rs:95]() for managing the formula bar's editing state.
*   `dialog`: An `Option<dialogs::Dialog>` [crates/ui-egui/src/lib.rs:96]() to manage the currently open dialog.
*   `message`: An `Option<(String, String)>` [crates/ui-egui/src/lib.rs:97]() for displaying simple message boxes.
*   `services`: A `Services` struct [crates/ui-egui/src/lib.rs:99]() providing platform-specific functionalities.
*   `synthetic`: A `VecDeque` for queuing synthetic input events, primarily used for agent-driven interactions [crates/ui-egui/src/lib.rs:101]().
*   `control_rx`: An optional `mpsc::Receiver` for `ControlRequest`s [crates/ui-egui/src/lib.rs:102](), enabling external control of the UI.
*   `grid`: `grid::GridState` [crates/ui-egui/src/lib.rs:103]() for managing grid rendering specific state.

The `SheetApp::new` constructor [crates/ui-egui/src/lib.rs:115-140]() initializes these fields. `SheetApp::setup_context` [crates/ui-egui/src/lib.rs:143-146]() handles one-time egui context setup, including fonts and theme application.

## UI State Management

### UiState

The `UiState` struct [crates/ui-egui/src/lib.rs:34-44]() holds user interface preferences that are persisted across sessions. It is marked with `#[derive(Serialize, Deserialize)]` [crates/ui-egui/src/lib.rs:34]() to allow easy serialization and deserialization, typically for saving to a configuration file or local storage.

Fields include:
*   `dark`: A boolean indicating if dark mode is enabled [crates/ui-egui/src/lib.rs:37]().
*   `ribbon_tab`: The currently active ribbon tab [crates/ui-egui/src/lib.rs:38]().
*   `ribbon_collapsed`: A boolean indicating if the ribbon is collapsed [crates/ui-egui/src/lib.rs:39]().
*   `formula_bar`: A boolean indicating if the formula bar is visible [crates/ui-egui/src/lib.rs:40]().
*   `formula_bar_expanded`: A boolean indicating if the formula bar is expanded [crates/ui-egui/src/lib.rs:41]().
*   `status_bar`: A boolean indicating if the status bar is visible [crates/ui-egui/src/lib.rs:42]().
*   `recent`: A `Vec<String>` storing paths to recently opened files [crates/ui-egui/src/lib.rs:43]().

The `Default` implementation for `UiState` [crates/ui-egui/src/lib.rs:46-56]() provides initial values for these preferences.

### SheetView

`SheetView` [crates/ui-egui/src/lib.rs:61-64]() stores per-sheet display state, primarily the `scroll` position as an `egui::Vec2`. This allows each sheet to maintain its own scroll state independently.

## Services and Inbox

The `Services` struct [crates/ui-egui/src/lib.rs:67-78]() acts as an interface for platform-specific functionalities that the UI needs but are not part of the core egui framework. These are typically provided by the application shell (e.g., desktop or web app).

Fields include:
*   `pick_open`: An `Option<Box<dyn Fn() -> Option<String>>>` for opening a file picker dialog [crates/ui-egui/src/lib.rs:69]().
*   `pick_save`: An `Option<Box<dyn Fn(&str) -> Option<String>>>` for opening a save file dialog [crates/ui-egui/src/lib.rs:70]().
*   `open_url`: An `Option<Box<dyn Fn(&str)>>` for opening a URL in the system's default browser [crates/ui-egui/src/lib.rs:71]().
*   `download`: An `Option<Box<dyn Fn(&str, &[u8])>>` for initiating a file download (especially relevant for web targets) [crates/ui-egui/src/lib.rs:73]().
*   `open_async`: An `Option<Box<dyn Fn()>>` for starting an asynchronous file pick, where the file contents arrive later via the `inbox` [crates/ui-egui/src/lib.rs:75]().
*   `inbox`: An `Option<Inbox>` [crates/ui-egui/src/lib.rs:77](), which is a shared queue (`std::sync::Arc<std::sync::Mutex<Vec<(String, Vec<u8>)>>>` [crates/ui-egui/src/lib.rs:81]()) for files delivered asynchronously (e.g., from browser file pickers or drag-and-drop). These files are processed on the next frame.

## Frame Logic and Command Execution

The `SheetApp::run` method [crates/ui-egui/src/lib.rs:150-156]() is the primary entry point for executing commands, whether they are UI-specific or engine commands.

```mermaid
flowchart TD
    A[User Interaction / Agent Request] --> B{Call SheetApp::run(id, params)};
    B --> C{Is it a UI-only command?};
    C -- Yes --> D[Execute run_ui_command];
    D --> E{Update UiState / Open Dialog};
    E --> F[Return Result];
    C -- No --> G[Call session.run(id, params)];
    G --> H[Engine executes command];
    H --> I[Engine may issue UiRequest];
    I --> J[SheetApp::after_engine processes UiRequests];
    J --> K{Update UI based on UiRequest};
    K --> L[Return Result];
    B -- Error --> M[SheetApp::run_or_alert handles error];
    M --> N[Display Message Box / Toast];
```
**Diagram: Command Execution Flow**
Sources: [crates/ui-egui/src/lib.rs:150-156](), [crates/ui-egui/src/lib.rs:171-192]()

1.  **`SheetApp::run(id, params)`**: Takes a command `id` (string) and `params` (JSON) [crates/ui-egui/src/lib.rs:150]().
2.  **`run_ui_command`**: First, it attempts to execute the command as a UI-only command using `SheetApp::run_ui_command` [crates/ui-egui/src/lib.rs:151](). These commands directly manipulate `UiState` or open dialogs without involving the engine. Examples include `ui.ribbonTab`, `view.formulaBar`, `view.darkMode`, and `ui.dialog` [crates/ui-egui/src/lib.rs:173-192]().
3.  **Engine Command Execution**: If it's not a UI-only command, `SheetApp::run` delegates to `self.session.run(id, params)` [crates/ui-egui/src/lib.rs:154](). This executes the command within the `gridcraft-engine`.
4.  **`after_engine`**: After an engine command, `self.after_engine()` is called [crates/ui-egui/src/lib.rs:155](). This method processes any `UiRequest`s that the engine might have generated during command execution. `UiRequest`s are a mechanism for the engine to request UI actions, such as showing a message or opening a dialog.
5.  **Error Handling**: `SheetApp::run_or_alert` [crates/ui-egui/src/lib.rs:159-167]() is a utility function that calls `run` and, if an error occurs, displays it either as a toast notification or a message box.

## Dialogs and Message Boxes

Dialogs are managed by the `dialogs` module [crates/ui-egui/src/dialogs.rs:1-6](). The `Dialog` struct [crates/ui-egui/src/dialogs.rs:23-34]() represents an active dialog, including its name, title, fields, current values, and the command to execute upon confirmation.

```mermaid
classDiagram
    class SheetApp {
        +Option~Dialog~ dialog
        +Option~(String, String)~ message
        +open_dialog(name: &str, params: Json)
        +run_or_alert(id: &str, params: Json)
    }

    class Dialog {
        +String name
        +String title
        +Vec~Field~ fields
        +Map~String, Json~ values
        +Option~&'static str~ command
        +open(app: &mut SheetApp, name: &str, params: Json) -> Option~Dialog~
        +build() -> Json
    }

    class Field {
        <<enum>>
        Text
        Number
        Choice
        Check
        Note
    }

    SheetApp "1" -- "0..1" Dialog : manages
    Dialog "1" -- "*" Field : contains
```
**Diagram: Dialog Management in SheetApp**
Sources: [crates/ui-egui/src/lib.rs:96](), [crates/ui-egui/src/lib.rs:97](), [crates/ui-egui/src/lib.rs:190-192](), [crates/ui-egui/src/dialogs.rs:23-34](), [crates/ui-egui/src/dialogs.rs:69-72]()

*   **Opening Dialogs**: The `SheetApp::open_dialog` method [crates/ui-egui/src/lib.rs:190-192]() is responsible for creating and setting the `dialog` field in `SheetApp`. It calls `Dialog::open` [crates/ui-egui/src/dialogs.rs:69-72]() which constructs a `Dialog` instance based on the provided `name` and `params`.
*   **Dialog Types**: Dialogs can be simple forms (defined by a `Vec<Field>`) that map directly to engine commands, or custom dialogs with specialized UI logic [crates/ui-egui/src/dialogs.rs:41-66](). Examples of form-based dialogs include "Insert Cells", "Delete Cells", "Row Height", and "Rename Sheet" [crates/ui-egui/src/dialogs.rs:75-166]().
*   **Message Boxes**: Simple messages are displayed by setting the `SheetApp::message` field [crates/ui-egui/src/lib.rs:97](). This is typically used by `SheetApp::run_or_alert` [crates/ui-egui/src/lib.rs:165]() to show errors.
*   **Toasts**: Short-lived notifications are handled by the `SheetApp::toast` field [crates/ui-egui/src/lib.rs:98]().

## Autosave

The autosave mechanism is not explicitly detailed in the provided snippets, but it would typically involve:
1.  A timer or event listener that periodically triggers a save operation.
2.  Checking if the workbook has unsaved changes.
3.  Calling an engine command (e.g., `file.save`) with a designated autosave path.
4.  Handling any errors during the autosave process.

Given the `UiState` contains `recent` files [crates/ui-egui/src/lib.rs:43](), it's likely that autosave paths or recovery information would be managed alongside these.

Sources:
*   [crates/ui-egui/src/lib.rs:34-56]()
*   [crates/ui-egui/src/lib.rs:61-64]()
*   [crates/ui-egui/src/lib.rs:67-78]()
*   [crates/ui-egui/src/lib.rs:81]()
*   [crates/ui-egui/src/lib.rs:91-111]()
*   [crates/ui-egui/src/lib.rs:115-140]()
*   [crates/ui-egui/src/lib.rs:143-146]()
*   [crates/ui-egui/src/lib.rs:150-156]()
*   [crates/ui-egui/src/lib.rs:159-167]()
*   [crates/ui-egui/src/lib.rs:171-192]()
*   [crates/ui-egui/src/dialogs.rs:1-6]()
*   [crates/ui-egui/src/dialogs.rs:23-34]()
*   [crates/ui-egui/src/dialogs.rs:41-66]()
*   [crates/ui-egui/src/dialogs.rs:69-72]()
*   [crates/ui-egui/src/dialogs.rs:75-166]()

---

# Page: Grid Rendering & Interaction

# Grid Rendering & Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/draw.rs](crates/engine/src/cmd/draw.rs)
- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/model/src/sheet.rs](crates/model/src/sheet.rs)
- [crates/ui-egui/src/grid.rs](crates/ui-egui/src/grid.rs)
- [crates/ui-egui/src/panes.rs](crates/ui-egui/src/panes.rs)

</details>



This page details the implementation of the grid rendering and user interaction within the `ui-egui` crate, specifically focusing on `crates/ui-egui/src/grid.rs` [crates/ui-egui/src/grid.rs:1-2108](). It covers how the grid's geometry is managed, how cells are painted efficiently, the handling of frozen panes, the state machine for drag operations, keyboard input processing, and the caching mechanism for conditional formatting.

## Grid Geometry (`Geo`)

The `Geo` struct [crates/ui-egui/src/grid.rs:99-114]() is central to managing the grid's visual layout. It encapsulates all necessary geometric information for rendering, taking into account zoom levels and frozen panes. This includes the overall `rect` of the grid, the `cells` drawing area, the current `z` (zoom) factor, header dimensions (`header_w`, `header_h`), and the dimensions of frozen areas (`frozen_w`, `frozen_h`). It also stores the current `scroll` position.

A key aspect of `Geo` is its use of `LineIndex` [crates/ui-egui/src/grid.rs:112-113]() for efficient calculation of row heights and column widths. `LineIndex` [crates/model/src/lib.rs:17]() is a prefix sum structure that allows for quick lookups of coordinates and dimensions, especially when dealing with variable row heights and column widths. This is crucial for virtualization, as it avoids iterating over all rows/columns to find the position of a specific one.

The `Geo::new` constructor [crates/ui-egui/src/grid.rs:116-131]() initializes these properties based on the current `Sheet` [crates/model/src/sheet.rs:22]() state, including `zoom` [crates/model/src/sheet.rs:91()], `show_headings` [crates/model/src/sheet.rs:88()], `default_row_height` [crates/model/src/sheet.rs:35()], `default_col_width` [crates/model/src/sheet.rs:34()], and `freeze` [crates/model/src/sheet.rs:38()] settings.

Methods like `x`, `y`, `cell_rect`, `range_rect`, `col_at`, `row_at`, and `cell_at` [crates/ui-egui/src/grid.rs:132-175]() provide conversions between sheet coordinates (row/column indices) and screen coordinates (pixels), correctly accounting for frozen panes and scroll positions.

```mermaid
classDiagram
    direction LR
    class SheetApp {
        +UiState ui
        +GridState grid
        +Session session
        +render_grid(ui: &mut Ui)
    }
    class GridState {
        +Drag drag
        +bool ensure_visible
        +Option<Rect> rect
        +Option<CellRef> hover_cell
        +bool autosave
        +Option<String> pane
    }
    class Geo {
        +Rect rect
        +Rect cells
        +f32 z
        +f32 header_w
        +f32 header_h
        +u32 fr
        +u32 fc
        +f32 frozen_w
        +f32 frozen_h
        +Vec2 scroll
        +Arc<LineIndex> ri
        +Arc<LineIndex> ci
        +new(sh: &Sheet, rect: Rect, scroll: Vec2) Geo
        +x(sh: &Sheet, col: u32) f32
        +y(sh: &Sheet, row: u32) f32
        +cell_rect(sh: &Sheet, c: CellRef) Rect
        +col_at(sh: &Sheet, x: f32) u32
        +row_at(sh: &Sheet, y: f32) u32
        +cell_at(sh: &Sheet, p: Pos2) CellRef
    }
    class Sheet {
        +String name
        +CellStore cells
        +BTreeMap<u32, LineInfo> cols
        +BTreeMap<u32, LineInfo> rows
        +f32 default_col_width
        +f32 default_row_height
        +Option<(u32, u32)> freeze
        +u16 zoom
        +bool show_headings
        +LineIndex ri
        +LineIndex ci
        +col_width(col: u32) f32
        +row_height(row: u32) f32
        +row_top(row: u32) f64
        +col_left(col: u32) f64
        +row_at(y: f64) u32
        +col_at(x: f64) u32
    }
    class LineIndex {
        +new(lines: &BTreeMap<u32, LineInfo>, default_size: f32, max: u32) LineIndex
        +start(idx: u32) f64
        +at(pos: f64) u32
    }

    SheetApp "1" -- "1" GridState : owns
    SheetApp "1" -- "1" Session : interacts with
    GridState "1" -- "1" Geo : uses for rendering
    Geo "1" -- "1" Sheet : calculates geometry from
    Geo "1" -- "2" LineIndex : uses for row/col indexing
    Sheet "1" -- "2" LineInfo : contains
    Sheet "1" -- "1" CellStore : contains
    LineIndex "1" -- "1" LineInfo : uses
```
Sources:
- [crates/ui-egui/src/grid.rs:99-114]()
- [crates/ui-egui/src/grid.rs:112-113]()
- [crates/model/src/lib.rs:17]()
- [crates/ui-egui/src/grid.rs:116-131]()
- [crates/model/src/sheet.rs:22]()
- [crates/model/src/sheet.rs:91]()
- [crates/model/src/sheet.rs:88]()
- [crates/model/src/sheet.rs:35]()
- [crates/model/src/sheet.rs:34]()
- [crates/model/src/sheet.rs:38]()
- [crates/ui-egui/src/grid.rs:132-175]()

## Virtualized Quadrant Painting

The grid rendering employs virtualization to only paint the visible cells, significantly improving performance. This is achieved by dividing the visible area into four quadrants, corresponding to the unfrozen and frozen sections of the grid.

The `render_grid` function [crates/ui-egui/src/grid.rs:180-2108]() in `SheetApp` is responsible for orchestrating the painting process. It first calculates the `Geo` [crates/ui-egui/src/grid.rs:99-114]() for the current frame. Then, it determines the visible range of rows and columns for each quadrant:

1.  **Frozen Top-Left**: `(0..fr, 0..fc)`
2.  **Frozen Top-Right**: `(0..fr, fc..)`
3.  **Frozen Bottom-Left**: `(fr.., 0..fc)`
4.  **Unfrozen (Scrolled)**: `(fr.., fc..)`

For each quadrant, it iterates through the visible cells, fetching their values and styles from the `Sheet` [crates/model/src/sheet.rs:22()] and `Workbook` [crates/model/src/workbook.rs:23()] models. Conditional formatting is applied using a `CfCache` [crates/ui-egui/src/grid.rs:9-9]() to avoid redundant calculations.

The actual drawing of cell content (text, borders, fills) is handled by helper functions within `render_grid`, such as `paint_cell_text`, `paint_cell_fill`, and `paint_cell_borders`. These functions use `egui::Painter` [crates/ui-egui/src/grid.rs:8-8]() to draw directly onto the UI.

```mermaid
graph TD
    A[SheetApp::render_grid] --> B{Calculate Geo};
    B --> C{Determine Visible Rows/Cols for Quadrants};
    C --> D[Quadrant 1: Frozen Top-Left];
    C --> E[Quadrant 2: Frozen Top-Right];
    C --> F[Quadrant 3: Frozen Bottom-Left];
    C --> G[Quadrant 4: Unfrozen (Scrolled)];

    D --> H{Iterate Cells in Quadrant};
    E --> H;
    F --> H;
    G --> H;

    H --> I{Fetch Cell Value & Style};
    I --> J{Apply Conditional Formatting (CfCache)};
    J --> K{Paint Cell Fill};
    K --> L{Paint Cell Text};
    L --> M{Paint Cell Borders};
    M --> N{Handle Merged Cells};
    N --> O{Draw Selection/Active Cell};
    O --> P{Draw Fill Handle};
    P --> Q{Draw Objects (Shapes, Charts, Images)};
```
Sources:
- [crates/ui-egui/src/grid.rs:180-2108]()
- [crates/ui-egui/src/grid.rs:99-114]()
- [crates/model/src/sheet.rs:22]()
- [crates/model/src/workbook.rs:23]()
- [crates/ui-egui/src/grid.rs:9-9]()
- [crates/ui-egui/src/grid.rs:8-8]()

## Frozen Panes

Frozen panes are implemented by dividing the grid into logical sections based on the `freeze` property of the `Sheet` [crates/model/src/sheet.rs:38()]. The `Geo` struct [crates/ui-egui/src/grid.rs:99-114]() stores `fr` (frozen rows) and `fc` (frozen columns) [crates/ui-egui/src/grid.rs:107-107()], along with their calculated pixel dimensions `frozen_w` and `frozen_h` [crates/ui-egui/src/grid.rs:108-109()].

When calculating the screen coordinates for a cell using `Geo::x` and `Geo::y` [crates/ui-egui/src/grid.rs:132-144](), these methods check if the cell falls within the frozen region. If it does, its position is calculated relative to the top-left of the grid's cell area. If it's outside the frozen region, its position is adjusted by the scroll offset and the dimensions of the frozen panes. This ensures that frozen cells remain fixed while the rest of the grid scrolls.

The rendering loop [crates/ui-egui/src/grid.rs:180-2108]() explicitly handles the four quadrants (frozen top-left, frozen top-right, frozen bottom-left, and unfrozen) to ensure correct drawing order and clipping. Headers are also drawn separately, with their positions adjusted for frozen rows/columns.

Sources:
- [crates/model/src/sheet.rs:38]()
- [crates/ui-egui/src/grid.rs:99-114]()
- [crates/ui-egui/src/grid.rs:107-107]()
- [crates/ui-egui/src/grid.rs:108-109]()
- [crates/ui-egui/src/grid.rs:132-144]()
- [crates/ui-egui/src/grid.rs:180-2108]()

## Drag State Machine

User interactions involving dragging (e.g., selecting cells, resizing rows/columns, moving selections, filling ranges) are managed by the `Drag` enum [crates/ui-egui/src/grid.rs:24-55()] within `GridState` [crates/ui-egui/src/grid.rs:58-87()]. This enum defines the different states a drag operation can be in.

The `render_grid` function [crates/ui-egui/src/grid.rs:180-2108]() processes user input events (mouse clicks, drags, releases) and updates the `GridState::drag` [crates/ui-egui/src/grid.rs:59-59()] accordingly.

Here's a breakdown of some `Drag` states:
*   `Drag::None` [crates/ui-egui/src/grid.rs:25-25()]: No active drag operation.
*   `Drag::Select` [crates/ui-egui/src/grid.rs:26-26()]: User is dragging to select a range of cells.
*   `Drag::Rows(u32)` [crates/ui-egui/src/grid.rs:27-27()]: User is dragging to select multiple rows.
*   `Drag::Cols(u32)` [crates/ui-egui/src/grid.rs:28-28()]: User is dragging to select multiple columns.
*   `Drag::ResizeCol { col, start, orig }` [crates/ui-egui/src/grid.rs:30-33()]: User is resizing a column. `col` is the column index, `start` is the initial mouse position, and `orig` is the original width.
*   `Drag::ResizeRow { row, start, orig }` [crates/ui-egui/src/grid.rs:34-37()]: User is resizing a row.
*   `Drag::Fill { target }` [crates/ui-egui/src/grid.rs:38-41()]: User is dragging the fill handle to extend a range. `target` stores the proposed fill range.
*   `Drag::Move { grab, to }` [crates/ui-egui/src/grid.rs:43-46()]: User is moving the current selection (cut & paste). `grab` is the cell where the drag started, `to` is the current target cell.
*   `Drag::Object { kind, id, start, orig, resize }` [crates/ui-egui/src/grid.rs:48-54()]: User is interacting with a graphical object (chart, image, shape). `kind` identifies the object type, `id` is its unique identifier, `start` is the initial mouse position, `orig` stores original object dimensions/position, and `resize` indicates if it's a resize operation.

When a drag operation ends (mouse release), the `render_grid` function [crates/ui-egui/src/grid.rs:180-2108]() dispatches the appropriate command to the `Session` [crates/ui-egui/src/SheetApp.rs:10-10]() (e.g., `selection.set`, `sheet.resizeCol`, `sheet.fill`, `selection.move`) to apply the changes to the underlying data model.

```mermaid
stateDiagram
    direction LR
    state "No Drag" as None
    state "Selecting Cells" as Select
    state "Selecting Rows" as Rows
    state "Selecting Columns" as Cols
    state "Resizing Column" as ResizeCol
    state "Resizing Row" as ResizeRow
    state "Filling Range" as Fill
    state "Moving Selection" as Move
    state "Interacting with Object" as Object

    None --> Select : Mouse Down (on cell)
    None --> Rows : Mouse Down (on row header)
    None --> Cols : Mouse Down (on col header)
    None --> ResizeCol : Mouse Down (on col resize handle)
    None --> ResizeRow : Mouse Down (on row resize handle)
    None --> Fill : Mouse Down (on fill handle)
    None --> Move : Mouse Down (on selection border)
    None --> Object : Mouse Down (on object)

    Select --> Select : Mouse Drag
    Rows --> Rows : Mouse Drag
    Cols --> Cols : Mouse Drag
    ResizeCol --> ResizeCol : Mouse Drag
    ResizeRow --> ResizeRow : Mouse Drag
    Fill --> Fill : Mouse Drag
    Move --> Move : Mouse Drag
    Object --> Object : Mouse Drag

    Select --> None : Mouse Up / Command Dispatch (selection.set)
    Rows --> None : Mouse Up / Command Dispatch (selection.set)
    Cols --> None : Mouse Up / Command Dispatch (selection.set)
    ResizeCol --> None : Mouse Up / Command Dispatch (sheet.resizeCol)
    ResizeRow --> None : Mouse Up / Command Dispatch (sheet.resizeRow)
    Fill --> None : Mouse Up / Command Dispatch (sheet.fill)
    Move --> None : Mouse Up / Command Dispatch (selection.move)
    Object --> None : Mouse Up / Command Dispatch (object.move/resize)
```
Sources:
- [crates/ui-egui/src/grid.rs:24-55]()
- [crates/ui-egui/src/grid.rs:58-87]()
- [crates/ui-egui/src/grid.rs:180-2108]()
- [crates/ui-egui/src/grid.rs:59-59]()

## Keyboard Handling

Keyboard input is handled within the `render_grid` function [crates/ui-egui/src/grid.rs:180-2109()] by checking `ui.input(|i| i.key_pressed(...))`. This allows for various keyboard shortcuts and navigation actions.

Key actions include:
*   **Navigation**: Arrow keys, Page Up/Down, Home/End to move the active cell or scroll the view.
*   **Selection**: Shift + Arrow keys to extend selection.
*   **Editing**: F2 to enter edit mode, Enter to commit changes or move down, Tab to move right.
*   **Commands**: Ctrl+C/X/V for copy/cut/paste, Ctrl+Z/Y for undo/redo, Ctrl+S for save, Ctrl+F for find, etc. These typically trigger `Session::run` [crates/ui-egui/src/SheetApp.rs:10-10()] calls with the corresponding command.
*   **Drawing**: When a drawing tool is active (`GridState::ink` [crates/ui-egui/src/grid.rs:82-82()]), keyboard input might be used to finalize or cancel strokes.

The `SheetApp::run` method [crates/ui-egui/src/SheetApp.rs:10-10()] is the primary interface for dispatching commands based on user input, including keyboard events.

Sources:
- [crates/ui-egui/src/grid.rs:180-2108]()
- [crates/ui-egui/src/grid.rs:82-82]()
- [crates/ui-egui/src/SheetApp.rs:10-10]()

## Conditional Formatting Cache

Conditional formatting (CF) can be computationally intensive, especially on large sheets with many rules. To optimize this, the `render_grid` function [crates/ui-egui/src/grid.rs:180-2109()] utilizes a `CfCache` [crates/ui-egui/src/grid.rs:9-9()] from `gridcraft_engine::cf`.

The `CfCache` stores the results of conditional formatting evaluations for cells. When a cell is about to be rendered, the system first checks the cache. If the CF result for that cell is available and still valid (e.g., the cell's value or relevant rules haven't changed), the cached style is used. Otherwise, the CF rules are evaluated, and the result is stored in the cache for future use. This significantly reduces redundant calculations during scrolling or minor UI updates.

The `CfLook` struct [crates/ui-egui/src/grid.rs:9-9()] represents the looked-up conditional format, which includes the applied style and any associated icons or data bars.

Sources:
- [crates/ui-egui/src/grid.rs:180-2108]()
- [crates/ui-egui/src/grid.rs:9-9]()

---

# Page: Formula Editing & Formula Bar

# Formula Editing & Formula Bar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/editor.rs](crates/ui-egui/src/editor.rs)
- [crates/ui-egui/src/formula_bar.rs](crates/ui-egui/src/formula_bar.rs)
- [crates/ui-egui/tests/interaction.rs](crates/ui-egui/tests/interaction.rs)

</details>



This page details the implementation of formula editing within GridCraft, covering both in-cell editing and the dedicated formula bar. It explains the `EditState` struct, point mode, autocomplete functionality, reference coloring, the name box, and the shared `editor_widget`.

## EditState

The `EditState` struct [crates/ui-egui/src/editor.rs:20-42]() manages the entire state of an active cell or formula bar edit session. It holds crucial information such as:
*   `sheet` and `cell`: The location being edited.
*   `text`: The current content of the editor.
*   `enter_mode`: A boolean indicating if editing started by typing (arrows commit) or by pressing F2 (arrows move caret).
*   `from_formula_bar`: True if the edit originated from the formula bar.
*   `caret`: The current character index of the text cursor.
*   `point`: An `Option<(usize, usize)>` representing the byte range of the most recently inserted reference via point mode.
*   `point_cell`: An `Option<CellRef>` indicating the cell currently highlighted by point mode's keyboard cursor.
*   `autocomplete`: A `Vec<String>` of suggested function names.
*   `ac_index`: The index of the currently highlighted autocomplete suggestion.
*   `request_focus`, `sync_caret`, `caret_to_end`: Flags to control UI focus and caret positioning.
*   `completion`: An `Option<String>` for column autocomplete, holding the full entry the typed text completes to.

The `EditState::new` function [crates/ui-egui/src/editor.rs:44-62]() initializes a new editing session. The `is_formula` method [crates/ui-egui/src/editor.rs:65-69]() determines if the current text is a formula based on its starting characters (`=`, `+`, or `-` followed by non-digit).

Sources:
*   crates/ui-egui/src/editor.rs

## Point Mode

Point mode allows users to select cell references by navigating the grid with arrow keys or clicking cells while editing a formula. This mode is active when the caret follows an operator, parenthesis, comma, or equals sign [crates/ui-egui/src/editor.rs:77-89]().

When `EditState::can_point()` returns true, subsequent grid interactions (arrow keys, clicks) will insert or replace a cell reference in the formula. The `EditState::insert_ref` method [crates/ui-egui/src/editor.rs:92-105]() handles the insertion of the reference string `r` into the `text` at the caret position, updating the `point` range and `caret` accordingly.

Sources:
*   crates/ui-egui/src/editor.rs

## Autocomplete

Autocomplete provides suggestions for function names as the user types in a formula. The `EditState::update_autocomplete` method [crates/ui-egui/src/editor.rs:108-126]() populates the `autocomplete` vector based on the word preceding the caret and a list of available function names. It filters names that start with the typed word (case-insensitive) and limits the suggestions to 12.

When a user accepts an autocomplete suggestion (e.g., by pressing Tab or Enter), `EditState::accept_autocomplete` [crates/ui-egui/src/editor.rs:129-142]() replaces the typed word with the selected function name and appends an opening parenthesis `(`.

Sources:
*   crates/ui-egui/src/editor.rs

## Reference Coloring

Formula references are color-coded to improve readability and aid in identifying different parts of a formula. The `REF_COLORS` constant [crates/ui-egui/src/editor.rs:8-17]() defines a palette of 8 distinct colors used for this purpose. The `formula_refs` function (not fully shown in provided code, but imported in `formula_bar.rs`) is responsible for parsing the formula text and identifying cell and range references, which are then rendered with these colors.

Sources:
*   crates/ui-egui/src/editor.rs
*   crates/ui-egui/src/formula_bar.rs

## Name Box

The name box, located to the left of the formula bar, displays the address of the active cell or the name of the selected range/named range. It also serves as an input field for navigating to specific cells or defining new named ranges.

The `name_box` function [crates/ui-egui/src/formula_bar.rs:86-139]() handles its rendering and logic:
*   It displays the current selection's A1 address or a named range.
*   When focused, it allows editing. If the user types a valid cell/range reference or a known name and presses Enter, the `edit.goTo` command is executed [crates/ui-egui/src/formula_bar.rs:109]().
*   If a new name is entered, the `formulas.defineName` command is executed [crates/ui-egui/src/formula_bar.rs:111]().
*   A dropdown menu provides a list of all defined names, allowing quick navigation.

Sources:
*   crates/ui-egui/src/formula_bar.rs

## Anchor Cycling

Anchor cycling (e.g., pressing F4 in Excel) is a feature that cycles through different reference types (absolute, mixed, relative) for a selected reference in a formula. While not explicitly detailed in the provided `editor.rs` snippet, it's a common feature in spreadsheet editors that would interact with the `EditState` to modify the `text` property.

## Editor Widget

The `editor_widget` is a shared UI component used for both in-cell editing and the formula bar. It takes the `EditState` as input and renders a `TextEdit` widget with additional features like reference coloring, autocomplete suggestions, and function argument hints.

The `formula_bar::show` function [crates/ui-egui/src/formula_bar.rs:11-62]() orchestrates the display of the formula bar, including the name box, action buttons (cancel, enter, insert function), and the main formula input field. When `app.editor.is_some()`, it calls `editor_widget` to render the active editor [crates/ui-egui/src/formula_bar.rs:43](). Otherwise, it displays the active cell's content, which can be clicked to start editing [crates/ui-egui/src/formula_bar.rs:47-53]().

The `active_input` function [crates/ui-egui/src/formula_bar.rs:65-84]() retrieves the text to display in the formula bar when not editing, handling formulas, values, and spilled array formulas.

### Formula Bar UI Flow

```mermaid
graph TD
    A[User Interaction] --> B{Is app.editor active?};

    B -- Yes --> C[Call editor_widget];
    C --> D[Render TextEdit with EditState];
    D --> E[Apply Reference Coloring];
    D --> F[Show Autocomplete/Hints];
    D --> G[Handle Point Mode Input];

    B -- No --> H[Call active_input];
    H --> I[Display Active Cell Content];
    I --> J{User Clicks Formula Bar};
    J -- Yes --> K[app.begin_edit(None, true)];
    K --> B;

    L[Name Box] --> M[Display Selection/Named Range];
    M --> N{User Edits Name Box};
    N -- Enter --> O[Execute edit.goTo or formulas.defineName];
    N -- Dropdown Click --> P[Execute edit.goTo];

    Q[Cancel Button] --> R[app.cancel_edit()];
    S[Enter Button] --> T[app.commit_edit()];
    U[Fx Button] --> V[app.open_dialog("insertFunction")];
```
Sources:
*   crates/ui-egui/src/formula_bar.rs

### `EditState` Data Flow

```mermaid
graph TD
    subgraph UI Layer (ui-egui)
        SheetApp["SheetApp (crates/ui-egui/src/app.rs)"]
        FormulaBar["formula_bar::show (crates/ui-egui/src/formula_bar.rs)"]
        EditorWidget["editor_widget (crates/ui-egui/src/formula_bar.rs)"]
        EditState["EditState (crates/ui-egui/src/editor.rs)"]
        GridInteraction["Grid Rendering & Interaction (crates/ui-egui/src/grid.rs)"]
    end

    subgraph Engine Layer (engine)
        Session["Session (crates/engine/src/session.rs)"]
        Workbook["Workbook (crates/model/src/workbook.rs)"]
        FormulaParser["Formula Parser (crates/formula/src/parser.rs)"]
        FunctionLibrary["Function Library (crates/functions/src/lib.rs)"]
    end

    SheetApp -- owns --> EditState
    FormulaBar -- uses --> EditState
    EditorWidget -- modifies/reads --> EditState
    GridInteraction -- updates point_cell --> EditState

    EditState -- text changes --> FormulaParser
    FormulaParser -- parses references --> EditState (for coloring)
    FormulaParser -- parses function names --> FunctionLibrary (for autocomplete)

    EditState -- commit edit --> Session (via app.commit_edit)
    Session -- updates cell value --> Workbook
    Workbook -- provides cell data --> SheetApp (for initial edit text)

    SheetApp -- requests function names --> Session (for autocomplete)
    Session -- provides function names --> FunctionLibrary
```
Sources:
*   crates/ui-egui/src/app.rs
*   crates/ui-egui/src/formula_bar.rs
*   crates/ui-egui/src/editor.rs
*   crates/ui-egui/src/grid.rs
*   crates/engine/src/session.rs
*   crates/model/src/workbook.rs
*   crates/formula/src/parser.rs
*   crates/functions/src/lib.rs

## UI Interaction Tests

The `crates/ui-egui/tests/interaction.rs` file contains tests that simulate user interactions with the UI, including formula editing.
*   `typing_enters_values_and_moves_down` [crates/ui-egui/tests/interaction.rs:43-55]() tests basic typing, entering values, and formula entry.
*   `arrows_escape_and_undo` [crates/ui-egui/tests/interaction.rs:57-71]() verifies navigation, escaping an edit, and undoing changes.
*   `column_autocomplete_completes_on_enter` [crates/ui-egui/tests/interaction.rs:137-148]() specifically tests the column autocomplete feature, ensuring it completes correctly for unambiguous entries and leaves ambiguous entries as typed.

These tests use `egui_kittest::Harness` to simulate input events and assert the resulting UI state and underlying session data.

Sources:
*   crates/ui-egui/tests/interaction.rs

---

# Page: Ribbon, Tabs, Panes and Icons

# Ribbon, Tabs, Panes and Icons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/build.rs](crates/ui-egui/build.rs)
- [crates/ui-egui/src/credits.rs](crates/ui-egui/src/credits.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/pivot_pane.rs](crates/ui-egui/src/pivot_pane.rs)
- [crates/ui-egui/src/ribbon.rs](crates/ui-egui/src/ribbon.rs)
- [crates/ui-egui/src/tabs.rs](crates/ui-egui/src/tabs.rs)

</details>



This page details the implementation of the user interface elements that provide the primary command surface and contextual information in GridCraft. This includes the ribbon, sheet tabs, various task panes (comments, watch, selection, format chart, pivot), the icon set used throughout the application, and the credits screen.

## Ribbon and Title Bar

The ribbon and title bar are implemented in `crates/ui-egui/src/ribbon.rs` [crates/ui-egui/src/ribbon.rs:1-1777](). The `title_bar` function [crates/ui-egui/src/ribbon.rs:17-119]() renders the top-most bar of the application, which includes the application title, quick access toolbar (QAT) buttons, and window controls. The `show` function [crates/ui-egui/src/ribbon.rs:121-1777]() is responsible for drawing the main ribbon interface, which consists of tabs and groups of command buttons.

The title bar handles window dragging and maximization [crates/ui-egui/src/ribbon.rs:22-29](). It also displays the workbook's title and a dirty indicator if unsaved changes exist [crates/ui-egui/src/ribbon.rs:89-97](). Key features in the title bar include:
*   **AutoSave Toggle**: A switch to enable or disable automatic saving [crates/ui-egui/src/ribbon.rs:33-42]().
*   **Quick Access Toolbar**: Buttons for common actions like Home, Save, Undo, Redo, and a "More commands" dropdown [crates/ui-egui/src/ribbon.rs:44-87]().
*   **Search, Share, and Comments**: Buttons for searching commands, sharing/exporting the workbook, and opening the comments pane [crates/ui-egui/src/ribbon.rs:100-115]().

The ribbon itself is structured into tabs, defined by the `TABS` constant [crates/ui-egui/src/ribbon.rs:12](). Each tab contains multiple groups of related commands. The `show` function dynamically renders these tabs and their associated command buttons. Commands are executed by calling `app.run_or_alert` [crates/ui-egui/src/ribbon.rs:48]() with a command ID and JSON payload, which dispatches to the `gridcraft_engine`'s command system.

### Ribbon Structure
```mermaid
graph TD
    A[SheetApp] --> B{ribbon.rs::show};
    B --> C[egui::Panel::top("ribbon")];
    C --> D[Tabs Row];
    D --> D1[Home Tab];
    D --> D2[Insert Tab];
    D --> D3[Draw Tab];
    D --> D4[Page Layout Tab];
    D --> D5[Formulas Tab];
    D --> D6[Data Tab];
    D --> D7[Review Tab];
    D --> D8[View Tab];
    D --> D9[Automate Tab];

    D1 --> E1[Clipboard Group];
    D1 --> E2[Font Group];
    D1 --> E3[Alignment Group];
    D1 --> E4[Number Group];
    D1 --> E5[Styles Group];
    D1 --> E6[Cells Group];
    D1 --> E7[Editing Group];

    E1 --> F1[Icon::Paste];
    E1 --> F2[Icon::Cut];
    E1 --> F3[Icon::Copy];
    E1 --> F4[Icon::Brush];

    E2 --> G1[Icon::Bold];
    E2 --> G2[Icon::Italic];
    E2 --> G3[Icon::Underline];
    E2 --> G4[Icon::Strike];
    E2 --> G5[Icon::Borders];
    E2 --> G6[Icon::Fill];
    E2 --> G7[Icon::FontColor];

    F1 -- "app.run_or_alert('edit.paste')" --> H[Command System];
    G1 -- "app.run_or_alert('format.bold')" --> H;
    D1 -- "app.ui.active_tab = 'Home'" --> B;
```
**Diagram: Ribbon Structure and Command Flow**

Sources:
*   [crates/ui-egui/src/ribbon.rs:1-1777]()

## Sheet Tabs

Sheet tabs are rendered at the bottom of the application window by the `sheet_tabs` function in `crates/ui-egui/src/tabs.rs` [crates/ui-egui/src/tabs.rs:11-287](). This panel displays the names of all visible sheets in the active workbook and allows users to switch between them, rename them, reorder them, and access sheet-specific commands via a context menu.

Each sheet tab is an interactive element that responds to clicks, double-clicks, and drag events [crates/ui-egui/src/tabs.rs:74-99]().
*   **Clicking a tab**: Activates the corresponding sheet. If in point mode (for formula editing), it switches the sheet without committing the edit [crates/ui-egui/src/tabs.rs:75-84]().
*   **Double-clicking a tab**: Initiates renaming of the sheet [crates/ui-egui/src/tabs.rs:85-88](). An `egui::TextEdit` widget appears for the user to type the new name.
*   **Dragging a tab**: Allows reordering of sheets within the workbook [crates/ui-egui/src/tabs.rs:89-99]().
*   **Context Menu**: Right-clicking a tab opens a menu with options like "Insert Sheet", "Delete", "Rename", "Move or Copy", "Duplicate", "Tab Color", "Hide", and "Unhide" [crates/ui-egui/src/tabs.rs:100-131](). These actions trigger corresponding `sheet.*` or `home.*` commands.

Sheet visibility and tab colors are also handled, with `Visibility::Visible` sheets being displayed [crates/ui-egui/src/tabs.rs:27-31]().

Sources:
*   [crates/ui-egui/src/tabs.rs:1-287]()

## Task Panes

GridCraft utilizes several task panes to provide contextual information and controls. These panes typically appear on the right side of the application window.

### Pivot Pane

The PivotTable Fields task pane is implemented in `crates/ui-egui/src/pivot_pane.rs` [crates/ui-egui/src/pivot_pane.rs:1-149](). It is shown when the active cell is within a pivot report [crates/ui-egui/src/pivot_pane.rs:11-17](). The `show` function [crates/ui-egui/src/pivot_pane.rs:19-149]() renders the pane, which allows users to manage fields in a pivot table.

The pane displays:
*   **Available Fields**: A list of fields from the pivot table's source data. Ticking a field adds it to a default area (text to Rows, numbers to Values) [crates/ui-egui/src/pivot_pane.rs:31-52]().
*   **Field Areas**: Sections for "Filters", "Columns", "Rows", and "Values". Fields can be dragged or moved between these areas via context menus [crates/ui-egui/src/pivot_pane.rs:67-123]().
*   **Field Settings**: Context menus for fields in the "Values" area allow summarizing by different functions (Sum, Count, Average, etc.) and showing values as various calculations (e.g., % of Grand Total) [crates/ui-egui/src/pivot_pane.rs:90-106](). For other areas, sorting and grouping options are available [crates/ui-egui/src/pivot_pane.rs:107-122]().

All interactions in the pivot pane trigger `pivot.*` commands, which are executed via `app.run` or `app.run_or_alert` [crates/ui-egui/src/pivot_pane.rs:41-47]().

```mermaid
graph TD
    A[SheetApp] --> B{pivot_pane.rs::active_pivot};
    B -- "Active cell in pivot report?" --> C{pivot_pane.rs::show};
    C --> D[egui::Panel::right("pivot_pane")];
    D --> E[PivotTable Fields Label];
    D --> F[Choose fields to add to report:];
    D --> G[ScrollArea (Available Fields)];
    G --> H[Field Checkboxes];
    H -- "Checkbox changed" --> I{app.run("pivot.addField" / "pivot.removeField")};
    D --> J[Separator];
    D --> K[Use a field's menu to move it between areas:];
    D --> L[Columns (Filters, Columns, Rows, Values)];
    L --> M[Field Buttons (e.g., "Sales ▾")];
    M -- "Button clicked" --> N[egui::Popup::menu];
    N --> O[Move to Row Labels];
    N --> P[Summarize by Sum];
    O -- "Clicked" --> Q{app.run_or_alert("pivot.moveField")};
    P -- "Clicked" --> R{app.run_or_alert("pivot.valueSettings")};
```
**Diagram: Pivot Pane Interaction Flow**

Sources:
*   [crates/ui-egui/src/pivot_pane.rs:1-149]()

### Other Task Panes

While not explicitly detailed in the provided code snippets, the ribbon's "Comments" button [crates/ui-egui/src/ribbon.rs:113-115]() suggests the existence of a comments task pane, which would likely be opened via `app.open_dialog("comments", json!({}))`. Similarly, other task panes for features like "Watch Window", "Selection Pane", or "Format Chart" would follow a similar pattern of being opened by a command and then managing their own UI state and interactions.

## Icon Set

GridCraft uses a custom icon set, defined and drawn in `crates/ui-egui/src/icons.rs` [crates/ui-egui/src/icons.rs:1-647](). The `Icon` enum [crates/ui-egui/src/icons.rs:8-114]() lists all available icons. These icons are drawn programmatically using `egui`'s painter API, rather than using image assets.

The `paint` function [crates/ui-egui/src/icons.rs:176-647]() takes an `Icon` enum variant, a `Rect` for its bounding box, and a `Color32` for its color, and draws the icon within the given rectangle. The drawing logic uses a `G` helper struct [crates/ui-egui/src/icons.rs:116-165]() to simplify coordinate transformations and drawing primitives like lines, rectangles, circles, and text. This approach ensures scalability and consistent styling across different UI scales and themes.

Accent colors for icons are defined as constants like `GREEN`, `BLUE`, `RED`, `YELLOW`, `ORANGE`, and `PURPLE` [crates/ui-egui/src/icons.rs:168-173]().

Sources:
*   [crates/ui-egui/src/icons.rs:1-647]()

## Credits Screen

The credits screen, typically displayed in an "About" window, lists contributors and AI models used in the project. The data for this screen is baked into the binary at compile time by `crates/ui-egui/build.rs` [crates/ui-egui/build.rs:1-105]() and then used by `crates/ui-egui/src/credits.rs` [crates/ui-egui/src/credits.rs:1-399]().

### Data Generation (`build.rs`)

The `build.rs` script reads `contributors/contributors.json` and `contributors/people.toml` [crates/ui-egui/build.rs:16-22]().
*   `contributors.json`: Contains commit statistics per GitHub username, generated by a `craftrules` script.
*   `people.toml`: Stores self-chosen names for contributors.

The script then generates a Rust source file (`credits.rs`) in the `OUT_DIR` [crates/ui-egui/build.rs:23-24](). This generated file contains static `CONTRIBUTORS` and `MODELS` arrays [crates/ui-egui/build.rs:61-103](), populated with data from the JSON and TOML files. This ensures that the credits information is always up-to-date with the project's contribution records and is embedded directly into the application binary.

### Data Structures and Display (`credits.rs`)

The `crates/ui-egui/src/credits.rs` file defines the data structures `Contributor` [crates/ui-egui/src/credits.rs:11-24]() and `Model` [crates/ui-egui/src/credits.rs:27-34]() to hold the information generated by `build.rs`. The `include!(concat!(env!("OUT_DIR"), "/credits.rs"));` macro [crates/ui-egui/src/credits.rs:36]() pulls in the generated static data.

This file also provides:
*   `NameMode` enum [crates/ui-egui/src/credits.rs:40-45]() to specify how contributor names should be displayed (Username, DisplayName, RealName).
*   `SortKey` enum [crates/ui-egui/src/credits.rs:60-72]() for sorting contributors by various metrics (commits, lines added, etc.).
*   Functions like `Contributor::name` [crates/ui-egui/src/credits.rs:111-118]() and `Contributor::summary` [crates/ui-egui/src/credits.rs:125-139]() to format contributor information.
*   The `sorted` function [crates/ui-egui/src/credits.rs:168-176]() to sort the list of contributors based on the chosen `SortKey` and `NameMode`.

This setup allows the "About" window to present a dynamic and sortable list of contributors and models without needing to parse external files at runtime.

```mermaid
graph TD
    A[contributors/contributors.json] --> B{build.rs};
    C[contributors/people.toml] --> B;
    B -- "Generates static Rust code" --> D[OUT_DIR/credits.rs];
    D --> E{credits.rs};
    E --> F[Contributor Struct];
    E --> G[Model Struct];
    E --> H[CONTRIBUTORS Static Array];
    E --> I[MODELS Static Array];
    E --> J[NameMode Enum];
    E --> K[SortKey Enum];
    E --> L[credits.rs::sorted];
    L --> M[About Window UI];
```
**Diagram: Credits Data Flow**

Sources:
*   [crates/ui-egui/build.rs:1-105]()
*   [crates/ui-egui/src/credits.rs:1-399]()

---

# Page: UI Testing & Snapshots

# UI Testing & Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/examples/snapshot.rs](crates/ui-egui/examples/snapshot.rs)
- [crates/ui-egui/src/editor.rs](crates/ui-egui/src/editor.rs)
- [crates/ui-egui/src/formula_bar.rs](crates/ui-egui/src/formula_bar.rs)
- [crates/ui-egui/tests/interaction.rs](crates/ui-egui/tests/interaction.rs)
- [docs/images/budget.png](docs/images/budget.png)
- [docs/images/dark-insert.png](docs/images/dark-insert.png)
- [docs/images/format-chart.png](docs/images/format-chart.png)
- [docs/images/grades-formulas.png](docs/images/grades-formulas.png)
- [docs/images/hero-sales.png](docs/images/hero-sales.png)
- [docs/images/page-break.png](docs/images/page-break.png)
- [docs/images/pivot.png](docs/images/pivot.png)

</details>



This page details the UI testing strategy for GridCraft, focusing on interaction tests using `egui_kittest` and the generation of visual snapshots. These snapshots are crucial for visual verification in documentation and for detecting unintended UI changes.

## UI Interaction Tests with `egui_kittest`

GridCraft employs `egui_kittest` for simulating user interactions and verifying UI behavior without requiring a GPU or a graphical window. This allows for fast and reliable UI tests that can run in a CI/CD environment. The tests simulate keyboard input, mouse clicks, and other user actions, then assert on the resulting application state or rendered output.

The core of the interaction testing is the `harness` function [crates/ui-egui/tests/interaction.rs:9-20](), which sets up an `egui_kittest::Harness` for the `SheetApp`. This harness provides a controlled environment to interact with the UI.

### Test Harness Setup

The `harness` function initializes a `SheetApp` with a `Session` and then runs a few initial steps to ensure the UI is ready for interaction [crates/ui-egui/tests/interaction.rs:9-20]().

```mermaid
graph TD
    A[Start Test] --> B{Call harness(session)};
    B --> C[Create egui_kittest::HarnessBuilder];
    C --> D[Set UI size and build_ui_state];
    D --> E[Initialize SheetApp with Session];
    E --> F[Run app.logic and app.ui within the harness];
    F --> G[Run harness for 4 steps];
    G --> H[Return configured Harness];
```
**Diagram: UI Test Harness Initialization Flow**
Sources: [crates/ui-egui/tests/interaction.rs:9-20]()

### Simulating User Input

The `egui_kittest` harness provides methods to inject events, such as key presses and text input.
- `key(h, k, m)`: Simulates a key press and release with specified modifiers [crates/ui-egui/tests/interaction.rs:28-32]().
- `text(h, t)`: Simulates typing a string of text [crates/ui-egui/tests/interaction.rs:34-37]().

These input functions are followed by `h.run_steps(2)` to allow the UI to process the events and update its state.

### Example Interaction Tests

Several tests demonstrate common user flows:

- **Typing and Entering Values**: `typing_enters_values_and_moves_down` [crates/ui-egui/tests/interaction.rs:44-55]() verifies that typing text into a cell and pressing Enter correctly updates the cell's value and moves the active selection.
- **Navigation and Undo**: `arrows_escape_and_undo` [crates/ui-egui/tests/interaction.rs:58-71]() tests arrow key navigation, escaping an edit, and undoing an action using `COMMAND+Z`.
- **Shortcuts and Formatting**: `shortcuts_format_and_extend` [crates/ui-egui/tests/interaction.rs:74-86]() checks selection extension with Shift+Arrow keys, applying bold formatting with `COMMAND+B`, and deleting cell content.
- **Ribbon Tab Rendering**: `renders_every_ribbon_tab_without_panicking` [crates/ui-egui/tests/interaction.rs:89-99]() iterates through all ribbon tabs to ensure they render without panicking, including switching between light and dark themes.
- **Dialogs**: `dialogs_open_and_close` [crates/ui-egui/tests/interaction.rs:102-123]() tests opening and closing various dialogs, such as "formatCells", "insertFunction", and "about".
- **Column Autocomplete**: `column_autocomplete_completes_on_enter` [crates/ui-egui/tests/interaction.rs:137-148]() verifies the column autocomplete feature, including cases where completion is ambiguous.

The `value` helper function [crates/ui-egui/tests/interaction.rs:39-41]() is used to retrieve the value of a cell for assertions.

```mermaid
graph TD
    A[User Action] --> B{Simulate Input};
    B -- "Key::Enter" --> C[Commit Edit];
    B -- "Key::ArrowDown" --> D[Move Selection];
    B -- "Key::Escape" --> E[Cancel Edit];
    B -- "Key::Z + Modifiers::COMMAND" --> F[Undo Action];
    B -- "Key::B + Modifiers::COMMAND" --> G[Apply Bold Format];
    B -- "Text Input" --> H[Start/Continue Editing];
    H -- "Editor State" --> I[Update Cell Value];
    C --> I;
    I --> J[Assert Cell Value];
    D --> K[Assert Active Selection];
    E --> L[Assert Cell Value is Empty];
    F --> L;
    G --> M[Assert Cell Style];
```
**Diagram: Interaction Test Flow for UI Elements**
Sources: [crates/ui-egui/tests/interaction.rs:44-86]()

## Snapshot Generation

GridCraft uses a dedicated example, `crates/ui-egui/examples/snapshot.rs` [crates/ui-egui/examples/snapshot.rs:1-113](), to generate visual snapshots of the UI. These snapshots are PNG images that capture the rendered state of the application under specific conditions. They are invaluable for:
- **Visual Regression Testing**: Detecting unintended visual changes in the UI.
- **Documentation**: Providing up-to-date screenshots for wiki pages and user guides.
- **Feature Verification**: Visually confirming that new features render as expected.

The `snapshot.rs` example can be run with various command-line arguments to control the application's state and the output image:
- `--sample <name>`: Loads a sample workbook (e.g., "sales").
- `--in <file.xlsx>`: Opens a specific XLSX file.
- `--size <WxH>`: Sets the window size.
- `--scale <factor>`: Sets the UI scaling factor.
- `--cmd 'id={json}'`: Executes a GridCraft command.
- `--tab <name>`: Sets the active ribbon tab.
- `--dark`: Enables dark mode.
- `--dialog 'name={json}'`: Opens a specific dialog.
- `out.png`: Specifies the output filename.

The example uses `egui_kittest::Harness` in WGPU mode to render the UI offscreen to a PNG image [crates/ui-egui/examples/snapshot.rs:86-108]().

### Snapshot Example Usage

To generate a snapshot, you would typically run a command like this:
`cargo run --release -p gridcraft-ui-egui --example snapshot -- --sample sales --size 1440x900 --scale 2 --tab Insert --dark docs/images/dark-insert.png`

This command would:
1. Load the "sales" sample workbook.
2. Set the window size to 1440x900 pixels.
3. Apply a UI scaling factor of 2.
4. Activate the "Insert" ribbon tab.
5. Enable dark mode.
6. Save the rendered image to `docs/images/dark-insert.png`.

### Screenshots for Visual Verification

The generated snapshots are stored in the `docs/images/` directory and are referenced throughout the documentation. Examples include:

- `docs/images/hero-sales.png`: A general overview of the sales sample workbook.
- `docs/images/budget.png`: A snapshot of a budget spreadsheet.
- `docs/images/grades-formulas.png`: Demonstrates formulas in a gradesheet.
- `docs/images/dark-insert.png`: Shows the "Insert" tab in dark mode.
- `docs/images/format-chart.png`: Displays the chart formatting pane.
- `docs/images/page-break.png`: Illustrates page breaks.
- `docs/images/pivot.png`: Shows a pivot table.

These images serve as visual references, ensuring that the documented features accurately reflect the current UI implementation.

Sources:
[crates/ui-egui/examples/snapshot.rs:1-113]()
[docs/images/budget.png]()
[docs/images/dark-insert.png]()
[docs/images/format-chart.png]()
[docs/images/grades-formulas.png]()
[docs/images/hero-sales.png]()
[docs/images/page-break.png]()
[docs/images/pivot.png]()

---

# Page: Applications & Automation Interfaces

# Applications & Automation Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/gridcraft/src/native_menu.rs](apps/gridcraft/src/native_menu.rs)

</details>



This page provides a high-level overview of the various applications and agent-facing interfaces available in GridCraft. These components represent the L7 layer of the architecture, providing user-facing applications and programmatic access to the GridCraft engine. For details on the architectural layering, see [Crate Layering Architecture](#1.3).

GridCraft offers both interactive applications for end-users and powerful automation interfaces for agents and scripting. The interactive applications include a native desktop application and a web-based version, both built on the same core engine. For automation, GridCraft provides a command-line interface (CLI) for headless operations and a sophisticated MCP (Multi-Control Protocol) server with a JSON control channel, enabling external agents to drive GridCraft programmatically.

## Desktop & Web Apps

The primary user-facing applications for GridCraft are the native desktop application and the web application. The desktop application, found in `apps/gridcraft/` [apps/gridcraft/src/main.rs](), provides a rich user experience with native menu integration (especially on macOS) [apps/gridcraft/src/native_menu.rs:1-2]() and platform-specific dialogs (e.g., file open/save dialogs using `rfd`). The web application, located in `apps/gridcraft-web/`, leverages WebAssembly (WASM) bindings to run GridCraft directly in a browser environment, using `trunk` for building and serving. Both applications share the `gridcraft-ui-egui` crate for their user interface components, ensuring a consistent look and feel across platforms.

For details, see [Desktop & Web Apps](#6.1).

Sources:
* [apps/gridcraft/src/native_menu.rs:1-2]()
* [apps/gridcraft/src/main.rs]()

## CLI

The `gridcraft-cli` application provides a command-line interface for interacting with GridCraft in a headless manner. This is particularly useful for scripting, batch processing, and integration into automated workflows. The CLI exposes several key commands, including `eval` for evaluating formulas, `run` for executing command sequences, `cat` for viewing workbook contents, `commands` for listing available commands, `snapshot` for capturing workbook states, and `mcp` for interacting with the MCP server. These commands allow users and agents to perform complex operations without a graphical interface.

For details, see [CLI](#6.2).

Sources:
* [README.md:93-94]()

## MCP Server & Control Channel

The Multi-Control Protocol (MCP) server, implemented within the `crates/mcp` crate, provides a robust interface for external agents to control GridCraft programmatically. This server exposes a JSON-based control channel, allowing agents to send commands and receive responses. The `crates/mcp` crate includes tools and backend components for headless operation, making it a powerful interface for automation, testing, and integration with other systems. Every action performable through the graphical user interface, from ribbon button clicks to menu selections, can be executed via the MCP server.

For details, see [MCP Server & Control Channel](#6.3).

### Diagram: GridCraft Application & Automation Interfaces

```mermaid
graph TD
    subgraph "User-Facing Applications (L7)"
        A["apps/gridcraft (Desktop App)"] --> C["gridcraft-ui-egui::SheetApp"]
        B["apps/gridcraft-web (Web App)"] --> C
        C -- "Sends Commands" --> D["crates/engine::Session"]
    end

    subgraph "Automation Interfaces (L7)"
        E["gridcraft-cli (CLI)"] -- "Sends Commands" --> D
        F["crates/mcp::server (MCP Server)"] -- "JSON Control Channel" --> D
        G["External Agents"] -- "JSON Protocol" --> F
    end

    subgraph "Core Engine (L3)"
        D -- "Executes Commands" --> H["crates/model::Workbook"]
        D -- "Executes Commands" --> I["crates/calc::CalcEngine"]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
* [README.md:24]()
* [README.md:93-94]()
* [apps/gridcraft/src/native_menu.rs:1-2]()
* [apps/gridcraft/src/main.rs]()

### Diagram: Desktop App Command Flow

```mermaid
graph TD
    subgraph "User Interaction"
        U[("User Input (Click, Keypress)")]
    end

    subgraph "apps/gridcraft (Desktop App)"
        U --> A["apps/gridcraft::native_menu::tree()"]
        A -- "Menu Item Selection" --> B["muda::MenuEvent"]
        B --> C["gridcraft_ui_egui::SheetApp::handle_menu_event()"]
        C -- "Command String/Dialog Request" --> D["crates/engine::Session::execute()"]
    end

    subgraph "Core Engine"
        D -- "Executes Command" --> E["crates/cmd::* (CommandSpec)"]
        E -- "Modifies Workbook" --> F["crates/model::Workbook"]
    end

    style U fill:#ace,stroke:#333,stroke-width:2px
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
* [apps/gridcraft/src/native_menu.rs:14-155]()
* [apps/gridcraft/src/native_menu.rs:7-9]()
* [apps/gridcraft/src/native_menu.rs:5-6]()
* [apps/gridcraft/src/native_menu.rs:1-2]()

---

# Page: Desktop & Web Apps

# Desktop & Web Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [apps/gridcraft/src/native_menu.rs](apps/gridcraft/src/native_menu.rs)

</details>



This page details the implementation of GridCraft's desktop and web applications. It covers the native shell for desktop, including menu bar integration and file dialogs, and the WebAssembly (WASM) bindings and Trunk setup for the web application.

## Desktop Application (`apps/gridcraft`)

The desktop application provides a native user experience, leveraging platform-specific features like the menu bar and file dialogs. It is built using `winit` for window management and `egui` for the UI, with `muda` handling native menu integration.

### Native Menu Bar

On macOS, the desktop application integrates a native menu bar (File, Edit, View, etc.) that mirrors the functionality available in the egui-based ribbon. This provides a familiar experience for macOS users.

The menu structure is defined by the `tree()` function [apps/gridcraft/src/native_menu.rs:15-155](), which returns a vector of tuples. Each tuple represents a top-level menu, containing its label and a list of menu entries. Each menu entry consists of a label, a command string (or a special `dialog:name` string), and an optional keyboard accelerator.

The `setup_native_menu()` function [apps/gridcraft/src/native_menu.rs:157-209]() iterates through this `tree()` to construct the `muda` menu hierarchy. For each top-level menu, a `Submenu` is created. For each entry within a submenu:
*   If the label is `"-"`, a `PredefinedMenuItem::separator()` is added.
*   Otherwise, a `MenuItem` is created with the specified label and accelerator. The command string is stored as metadata in the `MenuItem`.

The `MenuEvent::receiver()` [apps/gridcraft/src/native_menu.rs:211-211]() is used to listen for menu item clicks. When a menu item is clicked, the associated command string is retrieved. If the command starts with `"dialog:"`, it triggers a dialog with the specified name. Otherwise, it's treated as a standard command and executed via `SheetApp::execute_command()` [apps/gridcraft/src/native_menu.rs:229-231]().

```mermaid
graph TD
    A[apps/gridcraft/src/native_menu.rs::tree()] --> B{Iterate Top-Level Menus};
    B --> C{Create muda::Submenu};
    C --> D{Iterate Menu Entries};
    D -- "-" --> E[Add PredefinedMenuItem::separator];
    D -- Other --> F[Create muda::MenuItem];
    F -- "command" --> G[Store command string as metadata];
    F -- "accelerator" --> H[Set accelerator];
    I[muda::MenuEvent::receiver()] --> J{Menu Item Clicked};
    J --> K[Get command string from MenuItem metadata];
    K -- "dialog:*" --> L[Trigger Dialog (e.g., SheetApp::show_dialog)];
    K -- Other --> M[SheetApp::execute_command(command)];
```
**Diagram 1: Native Menu Bar Construction and Event Flow**

Sources:
*   [apps/gridcraft/src/native_menu.rs:1-256]()

### File Dialogs

The desktop application uses `rfd` (Rust File Dialog) for native file dialogs. This provides a platform-native look and feel for operations like opening and saving files.

The `SheetApp` struct [gridcraft_ui_egui/src/app.rs:100-100]() contains methods for handling file operations, which internally use `rfd`. For example, `SheetApp::open_file_dialog()` [gridcraft_ui_egui/src/app.rs:100-100]() and `SheetApp::save_file_dialog()` [gridcraft_ui_egui/src/app.rs:100-100]() would leverage `rfd::AsyncFileDialog` to interact with the operating system's file picker.

```mermaid
graph TD
    A[SheetApp] --> B{File Operations};
    B -- "Open File" --> C[SheetApp::open_file_dialog()];
    B -- "Save File" --> D[SheetApp::save_file_dialog()];
    C --> E[rfd::AsyncFileDialog::new()];
    D --> E;
    E --> F[Show Native File Dialog];
    F --> G[User Selects File];
    G --> H[Return File Path to SheetApp];
```
**Diagram 2: Native File Dialog Interaction**

Sources:
*   [gridcraft_ui_egui/src/app.rs:100-100]()

## Web Application (`apps/gridcraft-web`)

The web application is built using WebAssembly (WASM) and `trunk`. It provides a browser-based version of GridCraft, allowing users to access spreadsheet functionality directly in their web browser.

### WASM Bindings

The core GridCraft logic, written in Rust, is compiled to WebAssembly. This allows the same business logic to be reused across desktop and web platforms. The `apps/gridcraft-web` crate contains the necessary bindings to expose Rust functions to JavaScript and vice-versa.

Key aspects of WASM integration include:
*   **`wasm-bindgen`**: This tool is used to facilitate high-level interactions between Rust and JavaScript. It generates the necessary boilerplate code to call Rust functions from JavaScript and pass complex data structures.
*   **`web-sys`**: Provides raw bindings to Web APIs, allowing Rust code to interact directly with the browser's DOM, console, and other features.
*   **`egui_web`**: The `egui` UI framework has a web backend that renders the UI to a canvas element in the browser.

The `main.rs` file in `apps/gridcraft-web` is the entry point for the web application. It initializes the `egui_web` backend and sets up the `SheetApp` to run within the browser environment.

```mermaid
graph TD
    A[Rust Core Logic] --> B[wasm-bindgen];
    B --> C[WebAssembly Module (.wasm)];
    C --> D[JavaScript Glue Code];
    D --> E[Browser Environment];
    E -- "Calls Rust functions" --> D;
    D -- "Calls Web APIs" --> F[web-sys];
    F --> E;
    G[egui_web] --> H[HTML Canvas];
    H --> E;
    I[apps/gridcraft-web/src/main.rs] --> G;
    I --> C;
```
**Diagram 3: WebAssembly Architecture**

Sources:
*   `apps/gridcraft-web/src/main.rs` (Implicit, as the entry point for WASM)

### Trunk Setup

`trunk` is a build tool for Rust WASM applications. It handles the entire build process, from compiling Rust to WASM, to bundling assets, and serving the application.

The `Trunk.toml` file (not provided, but implied by the use of `trunk`) would configure the build process, specifying the entry point (`main.rs`), output directory, and any assets to be included.

When `trunk build` or `trunk serve` is executed, it performs the following steps:
1.  **Compiles Rust to WASM**: `cargo build --target wasm32-unknown-unknown` is invoked.
2.  **Generates JavaScript glue code**: `wasm-bindgen` is run on the compiled `.wasm` file.
3.  **Bundles assets**: HTML, CSS, and other static files are copied to the output directory.
4.  **Injects WASM into HTML**: The generated WASM and JS files are linked into the `index.html`.
5.  **Serves the application**: For `trunk serve`, a local development server is started.

This streamlined process simplifies the development and deployment of the GridCraft web application.

Sources:
*   `apps/gridcraft-web/src/main.rs` (Implicit, as the entry point for Trunk)

---

# Page: CLI

# CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/model/src/features.rs](crates/model/src/features.rs)

</details>



This page details the `gridcraft-cli` application, which provides a command-line interface for interacting with GridCraft workbooks. It covers the available commands: `eval`, `run`, `cat`, `commands`, `snapshot`, and `mcp`, along with common headless usage patterns. The CLI leverages the core GridCraft engine, allowing for programmatic manipulation and inspection of workbooks without a graphical user interface.

## `gridcraft-cli` Overview

The `gridcraft-cli` is a standalone executable that allows users to perform various operations on GridCraft workbooks from the command line. It's built on the same `crates/engine` as the desktop and web applications, ensuring consistent behavior and access to the full range of GridCraft commands. This makes it ideal for automation, scripting, and integration into larger workflows.

The CLI is part of the "L7" application layer, as described in the Crate Layering Architecture [1.3. Crate Layering Architecture](). It provides an "agent-native" interface, meaning every action available through the UI is also accessible via the CLI or the MCP server [README.md:93-94]().

## Commands

The `gridcraft-cli` supports several subcommands, each designed for a specific task.

### `eval`

The `eval` command evaluates a formula or expression within a specified workbook context.

**Usage:**
`gridcraft-cli eval <workbook_path> <formula>`

**Example:**
`gridcraft-cli eval my_workbook.xlsx "=SUM(A1:A10)"`

This command utilizes the `gridcraft_calc` crate for formula evaluation, which is part of the L2 layer [2.4. Calculation Engine]().

Sources:
* [README.md:93-94]()
* [2.4. Calculation Engine]()

### `run`

The `run` command executes one or more GridCraft engine commands on a workbook. This is the primary way to programmatically interact with a workbook, mimicking user actions. Commands are specified as JSON objects.

**Usage:**
`gridcraft-cli run <workbook_path> <command_json_file>`
`gridcraft-cli run <workbook_path> --command '{"id": "cell.set", "params": {"cell": "A1", "value": "Hello"}}'`

The `run` command directly interfaces with the `Session::execute` function in `crates/engine` [crates/engine/src/lib.rs:5](). This function is the central entry point for all user-visible actions, ensuring that CLI operations are consistent with UI interactions.

**Command Structure:**
Each command is a JSON object with an `id` field (e.g., `"cell.set"`, `"home.bold"`) and a `params` object containing command-specific arguments [crates/engine/src/cmd/mod.rs:43](). The available commands and their parameters are defined in the `CommandSpec` registry [crates/engine/src/cmd/mod.rs:32, 104-126]().

**Example:**
To set cell A1 to "Hello" and then bold it:
```json
[
  {"id": "cell.set", "params": {"cell": "A1", "value": "Hello"}},
  {"id": "home.bold", "params": {"range": "A1"}}
]
```

**Data Flow for `run` command:**

```mermaid
graph TD
    A[CLI Input: `gridcraft-cli run workbook.xlsx --command '...'`] --> B{Parse CLI Arguments};
    B --> C[Load Workbook: `Workbook::load_from_path`];
    C --> D[Create `Session` and `DocState`];
    D --> E{Parse JSON Command(s)};
    E --> F[Iterate through Commands];
    F --> G{Find `CommandSpec` by ID: `find_command`};
    G --> H{Validate Command Parameters};
    H -- Valid --> I[Execute Command: `CommandSpec::run`];
    H -- Invalid --> J[Return `EngineError::BadParams`];
    I --> K[Update `Workbook` and `Calc` state];
    K --> L[Record Command in `Session::journal` (if journalable)];
    L --> M[Update `DocState` (undo/redo)];
    M --> N{Save Workbook (if specified)};
    N --> O[Output Result/Errors];
```
Sources:
* [crates/engine/src/lib.rs:5]()
* [crates/engine/src/cmd/mod.rs:32]()
* [crates/engine/src/cmd/mod.rs:43]()
* [crates/engine/src/cmd/mod.rs:104-126]()

### `cat`

The `cat` command prints the content of a specified range or the entire workbook to standard output. This is useful for inspecting workbook data in a plain text format.

**Usage:**
`gridcraft-cli cat <workbook_path> [range]`

**Example:**
`gridcraft-cli cat my_workbook.xlsx A1:C5`
`gridcraft-cli cat my_workbook.xlsx` (prints entire active sheet)

The output format is typically tab-separated values, suitable for piping to other command-line tools.

Sources:
* (No direct code citation for `cat` command implementation details in provided files, but its functionality is implied by the CLI context.)

### `commands`

The `commands` command lists all available GridCraft engine commands, their parameters, and whether they are currently enabled. This is invaluable for discovering what actions can be performed via the CLI or MCP server.

**Usage:**
`gridcraft-cli commands`
`gridcraft-cli commands --json` (output in JSON format)

This command retrieves information from the `command_specs()` function, which returns a static slice of `CommandSpec` objects [crates/engine/src/cmd/mod.rs:104-126](). Each `CommandSpec` contains metadata like `id`, `label`, `menu` placement, `shortcut`, `params` (as a JSON schema string), and `enabled` status [crates/engine/src/cmd/mod.rs:33-43]().

**Output Structure (JSON example):**
```json
[
  {
    "id": "file.new",
    "label": "New Workbook",
    "menu": ["File"],
    "shortcut": "CmdOrCtrl+N",
    "params": "{}",
    "enabled": true,
    "disabled_reason": null
  },
  {
    "id": "cell.set",
    "label": "Set Cell Value",
    "menu": [],
    "shortcut": null,
    "params": "{\"cell\": \"string\", \"value\": \"string\"}",
    "enabled": true,
    "disabled_reason": null
  }
]
```

**Relationship between `CommandSpec` and `CommandInfo`:**

```mermaid
graph TD
    A[CommandSpec] --> B{id: &'static str};
    A --> C{label: &'static str};
    A --> D{menu: &'static [&'static str]};
    A --> E{shortcut: Option<&'static str>};
    A --> F{params: &'static str};
    A --> G{enabled: `Enabled` fn};
    A --> H{run: `Run` fn};
    A --> I{journal: bool};
    A --> J{undoable: bool};

    K[Session] --> G;
    A -- `CommandSpec::info(s: &Session)` --> L[CommandInfo];
    L --> B;
    L --> C;
    L --> D;
    L --> E;
    L --> F;
    L --> M{enabled: bool};
    L --> N{disabled_reason: Option<String>};
```
Sources:
* [crates/engine/src/cmd/mod.rs:33-43]()
* [crates/engine/src/cmd/mod.rs:46-55]()
* [crates/engine/src/cmd/mod.rs:58-68]()
* [crates/engine/src/cmd/mod.rs:104-126]()

### `snapshot`

The `snapshot` command generates a visual representation (e.g., an image) of a workbook or a specific sheet. This is primarily used for testing and documentation purposes, allowing for visual verification of workbook state.

**Usage:**
`gridcraft-cli snapshot <workbook_path> [output_path]`

This command is crucial for UI testing and generating documentation screenshots [5.5. UI Testing & Snapshots]().

Sources:
* [5.5. UI Testing & Snapshots]()

### `mcp`

The `mcp` command launches the GridCraft MCP (Multi-Craft Protocol) server, enabling external agents to control GridCraft instances via a JSON control channel. This is the most powerful headless interface for automation.

**Usage:**
`gridcraft-cli mcp [port]`

When the MCP server is running, agents can send JSON commands to it, similar to how the `run` command works, but over a network socket. This allows for real-time, interactive control of GridCraft. More details on the MCP server and its protocol can be found in [6.3. MCP Server & Control Channel]().

Sources:
* [6.3. MCP Server & Control Channel]()

## Headless Usage Patterns

The `gridcraft-cli` facilitates various headless usage patterns, enabling GridCraft to be integrated into automated scripts, CI/CD pipelines, and server-side applications.

**1. Batch Processing:**
Process multiple workbooks or apply a series of commands to a single workbook.

```bash
#!/bin/bash
for file in *.xlsx; do
  gridcraft-cli run "$file" --command '{"id": "data.sortAscending", "params": {"range": "A:Z"}}'
  gridcraft-cli cat "$file" > "${file%.xlsx}.csv"
done
```

**2. Data Extraction and Transformation:**
Extract data from workbooks and transform it into other formats.

```bash
gridcraft-cli cat sales_report.xlsx A1:D10 | awk '{print $1","$2}' > sales_data.csv
```

**3. Automated Testing:**
Use `eval` and `snapshot` for automated testing of workbook logic and visual integrity.

```bash
# Test a formula result
result=$(gridcraft-cli eval test_book.xlsx "=A1+B1")
if [ "$result" -ne "10" ]; then
  echo "Test failed: A1+B1 was not 10"
fi

# Generate a snapshot for visual regression testing
gridcraft-cli snapshot dashboard.xlsx dashboard_snapshot.png
```

**4. Integration with Other Tools:**
The plain text output of `cat` and the JSON output of `commands` make it easy to pipe `gridcraft-cli` output to other command-line utilities or parse it in scripting languages.

**5. Agent Control via MCP:**
For more complex, interactive automation, the `mcp` command allows external programs to act as agents, sending commands and receiving responses in real-time. This is particularly useful for building custom GridCraft frontends or integrating with AI agents.

Sources:
* (No direct code citation for headless usage patterns, but these are common applications of the CLI commands described.)

---

# Page: MCP Server & Control Channel

# 6.3. MCP Server & Control Channel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)

</details>



The MCP (Multi-Craft Protocol) server and control channel provide programmatic interfaces for GridCraft, enabling external agents to interact with the application. This allows for automation, scripting, and headless operation, treating every user-visible action as a command that can be executed remotely. The `crates/mcp` crate facilitates this by exposing a JSON-based control channel protocol.

## Purpose and Scope

The `crates/mcp` crate is part of the L6 layer in GridCraft's architecture [AGENTS.md:38](), meaning it depends on the core engine but is independent of specific UI implementations. It provides the server-side implementation for the control channel, allowing agents to send commands and receive responses. This is crucial for headless operations, automated testing, and integration with other systems. The control channel protocol is documented in `docs/control-protocol.md` [AGENTS.md:45]().

The MCP server can be launched alongside the desktop application using the `--control` flag [AGENTS.md:44]() or as a standalone headless server via `gridcraft-cli mcp` [AGENTS.md:47]().

## Control Channel Protocol

The control channel operates over TCP, accepting JSON-line messages. Each message is a JSON object with an `id`, a `method`, and `params`.

### Request Structure

A typical request from an agent to the MCP server follows this structure:

```json
{
  "id": 1,
  "method": "engine.execute",
  "params": {
    "command": "cell.set",
    "params": {
      "cell": "B2",
      "input": "=SUM(A1:A9)"
    }
  }
}
```
[AGENTS.md:45]()

- `id`: A unique identifier for the request, used to correlate responses.
- `method`: Specifies the action to be performed. Common methods include `engine.execute` for running GridCraft commands and `ui.screenshot` for capturing UI snapshots.
- `params`: An object containing method-specific parameters. For `engine.execute`, this includes the `command` name and its specific `params`.

### Response Structure

Responses from the MCP server are also JSON-line messages, typically including the `id` of the request they correspond to, and either a `result` or an `error` field.

### Exposed Tools and Methods

The control channel exposes a variety of methods, primarily falling into two categories:

1.  **Engine Commands (`engine.execute`)**: These methods allow agents to execute any command available in the GridCraft engine. As stated in the `AGENTS.md`, "Everything is a command" [AGENTS.md:36](). This includes commands for cell manipulation (`cell.set`), selection (`selection.set`), formatting (`home.bold`), and more complex operations like pivot tables or charts. The `command` field within `params` specifies which engine command to run, and its `params` field provides the arguments for that command.
2.  **UI-specific Commands (`ui.*`)**: When the MCP server is running alongside a UI (e.g., the desktop app), it can expose UI-specific methods like `ui.screenshot` [AGENTS.md:45](). This allows agents to capture visual output of the application state, which is particularly useful for automated testing and visual regression.

### Example Data Flow

The following diagram illustrates the data flow for an agent interacting with the MCP server to execute a command and then request a screenshot.

```mermaid
sequenceDiagram
    participant Agent
    participant MCPServer as "MCP Server (crates/mcp)"
    participant GridCraftEngine as "GridCraft Engine (crates/engine)"
    participant GridCraftUI as "GridCraft UI (crates/ui-egui)"

    Agent->>MCPServer: JSON Request: {"id":1, "method":"engine.execute", "params":{"command":"cell.set", ...}}
    MCPServer->>GridCraftEngine: Call `Session::execute("cell.set", ...)`
    GridCraftEngine-->>MCPServer: Command Result (e.g., success)
    MCPServer-->>Agent: JSON Response: {"id":1, "result": "ok"}

    Agent->>MCPServer: JSON Request: {"id":2, "method":"ui.screenshot", "params":{"path":"/tmp/shot.png"}}
    MCPServer->>GridCraftUI: Trigger screenshot capture
    GridCraftUI-->>MCPServer: Screenshot data/path
    MCPServer-->>Agent: JSON Response: {"id":2, "result": "/tmp/shot.png"}
```
Diagram: MCP Server Control Channel Data Flow
Sources: [AGENTS.md:44-47]()

## Implementation Details

The `crates/mcp` crate is responsible for:

-   **TCP Server**: Listening for incoming connections on a specified port (e.g., `127.0.0.1:7979`) [AGENTS.md:44]().
-   **JSON Parsing**: Deserializing incoming JSON-line requests into internal command structures.
-   **Command Dispatch**: Mapping `method` names to corresponding functions within the GridCraft engine or UI.
-   **Response Serialization**: Serializing results or errors back into JSON-line responses.

The core logic for handling commands resides in `crates/engine/src/session.rs`, where `Session::execute` is the entry point for all engine commands [AGENTS.md:28](). UI-specific commands, like `ui.screenshot`, are handled by the `crates/ui-egui` crate [AGENTS.md:45]().

### Key Components

-   **`mcp::server::run_server`**: The main function to start the TCP server and handle incoming connections.
-   **`mcp::protocol::Request` / `mcp::protocol::Response`**: Data structures defining the JSON request and response formats.
-   **`mcp::handler::handle_request`**: A function that dispatches requests to the appropriate engine or UI methods.

```mermaid
graph TD
    subgraph "Agent"
        A[Agent Client]
    end

    subgraph "GridCraft Application"
        subgraph "crates/mcp"
            B[TCP Listener] --> C{Request Deserialization}
            C --> D[Request Handler]
            D --> E{Response Serialization}
            E --> B
        end

        subgraph "crates/engine"
            F[Session::execute]
        end

        subgraph "crates/ui-egui"
            G[UI Control Methods (e.g., ui.screenshot)]
        end

        D -- "Calls engine.execute" --> F
        D -- "Calls ui.screenshot" --> G
    end

    A -- "JSON Request" --> B
    B -- "JSON Response" --> A
```
Diagram: MCP Server Component Interaction
Sources: [AGENTS.md:44-47]()

## Headless Usage

The `gridcraft-cli` application provides a `mcp` subcommand to run the MCP server in a headless mode [AGENTS.md:47](). This is particularly useful for scenarios where a graphical interface is not required, such as:

-   **Automated Scripting**: Running GridCraft operations from scripts without launching the full UI.
-   **CI/CD Pipelines**: Integrating GridCraft into continuous integration and deployment workflows for automated testing or report generation.
-   **Backend Processing**: Using GridCraft as a calculation or data manipulation service.

For example, to run the MCP server headless:
`gridcraft-cli mcp` [AGENTS.md:47]()

This will start the server, typically listening on `127.0.0.1:7979`, ready to accept control channel commands.

Sources:
- [README.md:26]()
- [AGENTS.md:3]()
- [AGENTS.md:38]()
- [AGENTS.md:44-47]()

---

# Page: Build Tooling, CI and Packaging

# Build Tooling, CI and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/releasing.md](docs/releasing.md)

</details>



This page provides a high-level overview of GridCraft's build tooling, Continuous Integration (CI) workflows, and multi-platform packaging strategies. It covers the `xtask` automation suite, the structure and purpose of CI pipelines, and the methods used to package GridCraft for various operating systems and the web. Detailed explanations for each topic are provided in dedicated child pages.

## xtask Automation

GridCraft leverages `cargo xtask` for a variety of automation tasks, streamlining development and ensuring code quality. These tasks range from enforcing architectural layering to managing versioning and generating documentation. `xtask` commands act as quality gates, ensuring that the codebase adheres to defined standards before integration or release. For details, see [xtask Automation](#7.1).

Sources:
- [docs/releasing.md:48-50]()
- [docs/releasing.md:67-69]()

## CI Workflows

The Continuous Integration system for GridCraft is defined by GitHub Actions workflows, primarily `release.yml`. This workflow orchestrates the build, testing, and packaging process for all supported platforms upon pushes to the `release` branch. It incorporates environment-specific policies for secrets management and ensures that artifacts are signed and notarized where applicable. Other workflows handle specific platform builds or linting tasks. For details, see [CI Workflows](#7.2).

### Release Workflow Overview

The `release.yml` workflow is central to GridCraft's CI/CD pipeline. It defines a Directed Acyclic Graph (DAG) of jobs that execute sequentially or in parallel, ensuring all necessary steps are completed for a release.

```mermaid
graph TD
    A[Trigger: Push to `release` branch or manual dispatch] --> B{Resolve Version};
    B --> C[macOS Build, Sign, Notarize];
    B --> D[Windows x64 Build, Sign, Package];
    B --> E[Windows x86 Build, Sign, Package];
    B --> F[Windows ARM64 Cross-compile, Sign, Package];
    B --> G[Linux x86_64 Build & Package];
    B --> H[Linux aarch64 Build & Package];
    B --> I[Flatpak x86_64 Build];
    B --> J[Flatpak aarch64 Build];
    B --> K[FreeBSD x86_64 Build];
    B --> L[Web Build];

    C --> M[Upload macOS Artifacts];
    D --> N[Upload Windows x64 Artifacts];
    E --> O[Upload Windows x86 Artifacts];
    F --> P[Upload Windows ARM64 Artifacts];
    G --> Q[Upload Linux x86_64 Artifacts];
    H --> R[Upload Linux aarch64 Artifacts];
    I --> S[Upload Flatpak x86_64 Artifacts];
    J --> T[Upload Flatpak aarch64 Artifacts];
    K --> U[Upload FreeBSD Artifacts];
    L --> V[Upload Web Artifacts];

    M & N & O & P & Q & R & S & T & U & V --> W[Create/Update Draft GitHub Release];

    subgraph "Signing and Notarization (Release Environment)"
        C; D; E; F; W;
    end
```
Sources:
- [.github/workflows/release.yml:1-386]()
- [docs/releasing.md:3-6]()

## Platform Packaging

GridCraft is designed for multi-platform deployment, with dedicated packaging scripts for each target environment. This includes generating macOS `.app` bundles and `.dmg` installers with notarization, Windows WiX MSI installers, various Linux packages (AppImage, deb, rpm, Flatpak), FreeBSD archives, and a web bundle. Each packaging process is tailored to the platform's conventions and requirements, often incorporating application icons and other assets. For details, see [Platform Packaging](#7.3).

### Packaging Artifacts Overview

GridCraft produces a comprehensive set of artifacts for various platforms and architectures, ensuring broad compatibility.

| Platform | Artifacts | Built on |
|---|---|---|
| macOS 11+ (universal: Apple silicon + Intel) | `gridcraft-<v>-macos-universal.dmg`, `gridcraft-cli-<v>-macos-universal.zip` | `macos-15` |
| Windows 10+ x64 | `gridcraft-<v>-windows-x64.msi`, `gridcraft-<v>-windows-x64-portable.zip` | `windows-latest` |
| Windows 10+ x86 (32-bit) | `gridcraft-<v>-windows-x86.msi`, `gridcraft-<v>-windows-x86-portable.zip` | `windows-latest` |
| Windows 11 ARM64 | `gridcraft-<v>-windows-arm64.msi`, `…-portable.zip` (cross-compiled, signed like x64) | `windows-latest`; installed and run on `windows-11-arm` by `windows-arm64.yml` |
| Linux x86_64 | `gridcraft-<v>-linux-x86_64.{AppImage,AppImage.zsync,deb,rpm,tar.gz}` | `ubuntu-22.04` |
| Linux aarch64 | `gridcraft-<v>-linux-aarch64.{AppImage,AppImage.zsync,deb,rpm,tar.gz}` | `ubuntu-22.04-arm` |
| Flatpak x86_64, aarch64 | `gridcraft-<v>-linux-<arch>.flatpak` (repackages the Linux tarball) | `ubuntu-24.04`, `ubuntu-24.04-arm` |
| FreeBSD 14 x86_64 | `gridcraft-<v>-freebsd-x86_64.tar.gz` | FreeBSD 14.3 VM (`freebsd.yml`, called by `release.yml`) |
| Web | `gridcraft-web-<v>.zip` (static site; see `packaging/web/README.md`) | `ubuntu-latest` |

Sources:
- [docs/releasing.md:77-87]()

## Release Process

The release process for GridCraft follows a defined playbook, ensuring consistency and reliability. This involves specific steps such as version bumping, merging code into the `release` branch, verifying generated artifacts, and publishing draft releases on GitHub. The process is designed to be robust, with mechanisms for testing release candidates and handling signing and notarization requirements. For details, see [Release Process](#7.4).

### Release Playbook

```mermaid
graph TD
    A[Developer bumps version on `main` branch using `cargo xtask version set`] --> B{Commit and Merge to `main`};
    B --> C[Merge `main` into `release` branch];
    C --> D{GitHub Actions `release.yml` workflow triggered};
    D --> E[Build, Sign, Notarize for macOS];
    D --> F[Build, Sign, Package for Windows (x64, x86, ARM64)];
    D --> G[Build and Package for Linux (AppImage, deb, rpm, tar.gz)];
    D --> H[Build and Package for Flatpak];
    D --> I[Build and Package for FreeBSD];
    D --> J[Build Web Bundle];
    E & F & G & H & I & J --> K[Upload all artifacts];
    K --> L[Create/Update Draft GitHub Release `GridCraft v<version>`];
    L --> M{Maintainer reviews draft release: artifacts, checksums, parity delta};
    M -- "Issues found" --> N[Push to `release` again to rebuild/replace assets];
    M -- "No issues" --> O[Maintainer publishes draft release on GitHub];
    O --> P[Tag `v<version>` created];
```
Sources:
- [docs/releasing.md:43-74]()

---

# Page: xtask Automation

# xtask Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [docs/parity.md](docs/parity.md)
- [xtask/src/layers.rs](xtask/src/layers.rs)

</details>



This page details the `xtask` automation tool, which centralizes various development and CI tasks for the GridCraft project. `xtask` subcommands act as quality gates, enforcing project conventions, architectural rules, and ensuring the integrity of assets and documentation.

## Overview of `xtask`

`xtask` is a common pattern in Rust projects for custom build and automation tasks that are too complex for `cargo` aliases or shell scripts alone. In GridCraft, `xtask` is implemented as a separate crate [xtask/src/main.rs]() within the workspace. It provides a command-line interface for developers and CI systems to perform actions such as checking crate layering, verifying asset attribution, generating documentation, and managing application icons.

The `xtask` binary is invoked via a `cargo` alias defined in [.cargo/config.toml:1-2]():
```toml
[alias]
xtask = "run --package xtask --"
```
This allows running `cargo xtask <subcommand>` from the project root.

Sources:
- [.cargo/config.toml:1-2]()
- [xtask/src/main.rs]()

## `ci` Subcommand

The `ci` subcommand orchestrates a series of checks designed to ensure code quality and adherence to project standards. It acts as the primary quality gate for continuous integration workflows.

The `ci` subcommand executes the following checks:
1.  **`cargo fmt --check`**: Verifies code formatting according to `rustfmt` rules.
2.  **`cargo clippy --workspace --all-targets --all-features -- -D warnings`**: Runs the `clippy` linter with strict settings, treating all warnings as errors.
3.  **`cargo xtask layers`**: Checks the crate layering architecture.
4.  **`cargo xtask assets`**: Verifies asset attribution.
5.  **`cargo xtask parity`**: Generates and checks the Excel parity documentation.
6.  **`cargo test --workspace --all-targets --all-features`**: Runs all unit and integration tests across the workspace.

This comprehensive set of checks ensures that new contributions maintain the project's high standards before being merged.

Sources:
- [xtask/src/main.rs]()

## `layers` Subcommand

The `layers` subcommand enforces the GridCraft crate layering architecture, as described in "1.3. Crate Layering Architecture". This is a critical quality gate to maintain the modularity and clean separation of concerns within the codebase.

### Implementation Details

The `layers` check operates on a model of the workspace crates and their dependencies, built from `cargo metadata`.

**Data Structures:**
*   `Class`: An enum representing whether a crate is a `Layer(u8)` (with its corresponding layer number) or `Exempt` (e.g., build tooling or L7 apps) [xtask/src/layers.rs:9-15]().
*   `TABLE`: A constant array mapping crate short names to their `Class` [xtask/src/layers.rs:28-46](). This table defines the official layering for each crate.
*   `INTRA_LAYER_ORDER`: Defines allowed dependencies *within* the same layer [xtask/src/layers.rs:49]().
*   `FORMAT_ALLOWED`: Specifies which crates format-related crates (like `xlsx`) are allowed to depend on, overriding general layer rules for specific cases [xtask/src/layers.rs:60]().
*   `UI_CRATES`: A list of external crates considered part of the UI toolkit [xtask/src/layers.rs:64]().
*   `UI_MIN_LAYER`: The minimum layer number where UI crates are allowed to be used [xtask/src/layers.rs:69]().
*   `Crate`: Represents a workspace crate with its name and a list of its dependencies [xtask/src/layers.rs:103-106]().
*   `Dep`: Represents a dependency, including its name, kind (`Normal`, `Dev`, `Build`), and whether it's a workspace member [xtask/src/layers.rs:95-101]().
*   `Violation`: An enum detailing different types of layering rule breaches, such as `Unregistered`, `Upward` (dependency on a higher or same layer), `FormatDep` (format crate depending on disallowed crates), or `UiBelowL6` (UI dependency in a low layer) [xtask/src/layers.rs:109-114]().

### Data Flow

1.  **Metadata Collection**: The `from_metadata` function [xtask/src/layers.rs:183-184]() parses the output of `cargo metadata --format-version 1 --no-deps` to construct a `Vec<Crate>` representing the workspace.
2.  **Rule Checking**: The `check` function [xtask/src/layers.rs:136-180]() iterates through each `Crate` and its `Dep`s, applying the following rules:
    *   **Registration**: Every workspace crate must be listed in `TABLE` [xtask/src/layers.rs:140-141]().
    *   **Upward Dependencies**: A crate in layer `L` can only depend on crates in layers strictly less than `L`, unless explicitly allowed by `INTRA_LAYER_ORDER` for same-layer dependencies [xtask/src/layers.rs:162-171]().
    *   **Format Crate Restrictions**: Specific format crates (e.g., `xlsx`) have a restricted set of allowed workspace dependencies defined in `FORMAT_ALLOWED` [xtask/src/layers.rs:154-159]().
    *   **UI Crate Restrictions**: Dependencies on external UI crates (`UI_CRATES`) are only permitted for crates in `UI_MIN_LAYER` (L6) or higher [xtask/src/layers.rs:172-174]().
3.  **Violation Reporting**: Any detected rule breaches are collected as `Violation` enums and returned. These are then printed to the console, causing the `xtask layers` command to fail if any violations are found.

### Layering Check Data Flow
```mermaid
graph TD
    A["`cargo metadata --no-deps`"] --> B{{"`from_metadata(meta)`"}};
    B --> C["`Vec<Crate>`"];
    C --> D{{"`check(crates)`"}};
    D -- "Iterate Crate" --> E{{"`classify(crate.name)`"}};
    E -- "Unregistered?" --> F["`Violation::Unregistered`"];
    E -- "Registered (Layer L)" --> G{{"`classify(dep.name)`"}};
    G -- "Unregistered?" --> F;
    G -- "Registered (Layer L')" --> H{{"`L' >= L && !intra_layer_allowed`"}};
    H -- "True" --> I["`Violation::Upward`"];
    H -- "False" --> J{{"`is_format_crate && !format_allowed`"}};
    J -- "True" --> K["`Violation::FormatDep`"];
    J -- "False" --> L{{"`is_ui_crate && L < UI_MIN_LAYER`"}};
    L -- "True" --> M["`Violation::UiBelowL6`"];
    M --> N["`Vec<Violation>`"];
    K --> N;
    I --> N;
    F --> N;
    N --> O["`xtask layers` Output"];
```
Sources:
- [xtask/src/layers.rs:9-15]()
- [xtask/src/layers.rs:28-46]()
- [xtask/src/layers.rs:49]()
- [xtask/src/layers.rs:60]()
- [xtask/src/layers.rs:64]()
- [xtask/src/layers.rs:69]()
- [xtask/src/layers.rs:95-101]()
- [xtask/src/layers.rs:103-106]()
- [xtask/src/layers.rs:109-114]()
- [xtask/src/layers.rs:136-180]()
- [xtask/src/layers.rs:140-141]()
- [xtask/src/layers.rs:154-159]()
- [xtask/src/layers.rs:162-171]()
- [xtask/src/layers.rs:172-174]()
- [xtask/src/layers.rs:183-184]()

## `version` Subcommand

The `version` subcommand is responsible for managing the project's version number. It can either print the current version or bump it according to semantic versioning rules.

*   **`cargo xtask version`**: Prints the current version of the `gridcraft` package.
*   **`cargo xtask version patch`**: Bumps the patch version.
*   **`cargo xtask version minor`**: Bumps the minor version.
*   **`cargo xtask version major`**: Bumps the major version.

This subcommand ensures that the project's version is consistently managed and updated, which is crucial for releases and dependency tracking.

Sources:
- [xtask/src/main.rs]()

## `parity` Subcommand

The `parity` subcommand generates the `docs/parity.md` file, which tracks GridCraft's feature parity with Excel. This document is a critical quality gate, providing a clear overview of implemented and missing Excel commands.

### Implementation Details

The `parity` subcommand reads the command catalog from `crates/engine/src/catalog.rs` and compares it against a predefined list of Excel commands.

**Key Functions/Classes:**
*   `crates::engine::catalog::ALL_COMMANDS`: A static array containing metadata for all commands registered in GridCraft. Each command includes an `id` (e.g., `file.new`, `home.bold`) and a `category` (e.g., "File", "Home").
*   `docs/parity.md`: The output file, which is explicitly marked as generated and should not be edited manually [docs/parity.md:3]().

### Data Flow

1.  **Command Discovery**: The `parity` subcommand loads the `ALL_COMMANDS` array from the `engine` crate.
2.  **Excel Command Reference**: It uses an internal, hardcoded list of Excel commands, categorized by ribbon tab.
3.  **Comparison and Categorization**: For each Excel command, `parity` checks if a corresponding command ID exists in GridCraft's `ALL_COMMANDS`.
4.  **Markdown Generation**: It then generates the `docs/parity.md` file, listing implemented and missing commands per Excel tab, along with overall and per-tab parity percentages.

### Parity Generation Data Flow
```mermaid
graph TD
    A["`cargo xtask parity`"] --> B{{"`crates::engine::catalog::ALL_COMMANDS`"}};
    B --> C["Internal Excel Command Reference"];
    C --> D{{"Compare & Categorize"}};
    D -- "Implemented Commands" --> E["`docs/parity.md` (Implemented Section)"];
    D -- "Missing Commands" --> F["`docs/parity.md` (Missing Section)"];
    E & F --> G["`docs/parity.md` (Summary Table)"];
    G --> H["Generated Parity Document"];
```
Sources:
- [docs/parity.md:3]()
- [xtask/src/main.rs]()
- `crates/engine/src/catalog.rs` (implicitly, as the source of `ALL_COMMANDS`)

## `assets` Subcommand

The `assets` subcommand ensures that all non-code assets used in the project are properly attributed and listed in `ATTRIBUTION.md`. This is a crucial quality gate for legal compliance and maintaining a clean-room development environment.

### Implementation Details

The `assets` subcommand scans the project for asset files and compares them against the entries in `ATTRIBUTION.md`.

**Key Files:**
*   `ATTRIBUTION.md`: This markdown file lists every non-code asset with its author, source, and license [ATTRIBUTION.md:1-4](). It explicitly states the policy against using Microsoft, Adobe, Avid, or Autodesk iconography [ATTRIBUTION.md:5]().

### Data Flow

1.  **Scan Assets**: The `assets` subcommand identifies all asset files within the repository (e.g., images, icons, fonts, example files).
2.  **Parse `ATTRIBUTION.md`**: It reads `ATTRIBUTION.md` and extracts the list of attributed assets.
3.  **Verification**: For each discovered asset file, it checks if an entry exists in `ATTRIBUTION.md`.
4.  **Reporting**: If any asset file is found that is not listed in `ATTRIBUTION.md`, the `xtask assets` command fails, indicating a violation of the attribution policy.

Sources:
- [ATTRIBUTION.md:1-4]()
- [ATTRIBUTION.md:5]()
- [xtask/src/main.rs]()

## `ico` Subcommand

The `ico` subcommand is responsible for generating the application icon files from a source SVG. This ensures consistency across different platforms and resolutions.

### Implementation Details

The `ico` subcommand typically uses external tools or Rust libraries to convert a master SVG icon into various formats required by different operating systems (e.g., `.ico` for Windows, `.icns` for macOS, various PNG sizes for Linux hicolor themes).

**Key Files:**
*   `assets/app-icon/gridcraft.svg`: The primary source SVG for the application icon [ATTRIBUTION.md:20]().
*   `packaging/icons.sh`: A shell script that likely orchestrates the generation of various icon formats from the SVG.
*   Generated files:
    *   `assets/app-icon/gridcraft.ico` (Windows) [ATTRIBUTION.md:26]()
    *   `assets/app-icon/gridcraft.icns` (macOS) [ATTRIBUTION.md:25]()
    *   `assets/app-icon/hicolor/...` (Linux) [ATTRIBUTION.md:27-35]()

### Data Flow

1.  **Input**: The `gridcraft.svg` file serves as the single source of truth for the application icon.
2.  **Processing**: The `ico` subcommand (or an underlying script like `packaging/icons.sh`) takes the SVG and renders it at different sizes and formats.
3.  **Output**: A set of platform-specific icon files are generated and placed in their respective directories.

Sources:
- [ATTRIBUTION.md:20]()
- [ATTRIBUTION.md:25]()
- [ATTRIBUTION.md:26]()
- [ATTRIBUTION.md:27-35]()
- [xtask/src/main.rs]()
- `packaging/icons.sh` (implicitly, as the tool mentioned in `ATTRIBUTION.md`)

## `stats` Subcommand

The `stats` subcommand provides various statistics about the codebase, such as lines of code, test coverage, or other metrics. This helps developers monitor the project's health and progress.

### Implementation Details

The exact metrics collected by `stats` are not detailed in the provided content, but typically such a subcommand would integrate with tools like `tokei` for LOC, or `grcov` for coverage.

Sources:
- [xtask/src/main.rs]()

---

# Page: CI Workflows

# CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [CLAUDE.md](CLAUDE.md)

</details>



This page details the Continuous Integration (CI) workflows used in the GridCraft project. It covers the `release.yml` workflow, which orchestrates the creation of signed installers for various platforms, the `windows-arm64.yml` workflow for validating Windows ARM64 builds, the `freebsd.yml` workflow for FreeBSD builds and tests, and the `packaging-lint.yml` workflow for static checks on packaging scripts and metadata. It also explains the use of GitHub Environments and secrets for secure operations.

## Release Workflow (`release.yml`)

The `release.yml` workflow [`.github/workflows/release.yml:1-387`]() is triggered on pushes to the `release` branch or manually via `workflow_dispatch`. Its primary purpose is to build signed installers for all supported platforms and create or update a draft GitHub Release.

### Workflow Overview

The workflow is designed as a Directed Acyclic Graph (DAG) of jobs, ensuring that dependencies are met before a job starts. It leverages GitHub Environments for managing secrets, particularly for signing artifacts.

**Diagram: `release.yml` Workflow DAG**
```mermaid
graph TD
    A[Trigger: push to release, workflow_dispatch] --> B(version);
    B --> C(macos);
    B --> D(windows);
    B --> E(linux);
    B --> F(freebsd-package);
    B --> G(web);
    B --> H(draft-release);

    C -- "Uploads release-macos artifact" --> H;
    D -- "Uploads release-windows artifact" --> H;
    E -- "Uploads release-linux artifact" --> H;
    F -- "Uploads release-freebsd artifact" --> H;
    G -- "Uploads release-web artifact" --> H;
```
Sources: [`.github/workflows/release.yml:1-387`]()

### Job Details

#### `version` Job

This job [`.github/workflows/release.yml:39-66`]() is responsible for resolving the version number for the release. It can either use a version provided via `workflow_dispatch` input (`INPUT_VERSION`) or derive it from `Cargo.toml` via `packaging/env.sh`. It outputs the resolved `version`, `date`, and a `prerelease` flag. This job does not run in the `release` environment, as it doesn't require any secrets.

#### Platform-Specific Build Jobs (macOS, Windows, Linux, FreeBSD, Web)

Each platform (macOS [`.github/workflows/release.yml:67-115`](), Windows [`.github/workflows/release.yml:117-168`](), Linux, FreeBSD, Web) has a dedicated job that builds the application and packages it into an installer or archive. These jobs depend on the `version` job to get the release version.

*   **macOS Universal Build**: This job runs on a `macos-15-xlarge` runner [`.github/workflows/release.yml:70-71`]. It checks out the `craft-fonts` repository [`.github/workflows/release.yml:78-83`] (which is an optional build input, but always embedded in releases [CLAUDE.md:34-35]()), sets up the Rust toolchain for `aarch64-apple-darwin` and `x86_64-apple-darwin` targets [`.github/workflows/release.yml:84-86`], and uses `rust-cache` for faster builds [`.github/workflows/release.yml:87-90`]. If an `inputs.version` is provided, it overrides the version in `Cargo.toml` using `cargo run -p xtask -- version set` [`.github/workflows/release.yml:91-92`]. It then imports the Apple signing certificate [`.github/workflows/release.yml:93-98`] and executes `packaging/macos/package.sh` to build, sign, and notarize the universal macOS application [`.github/workflows/release.yml:99-106`]. The resulting artifacts are uploaded as `release-macos` [`.github/workflows/release.yml:107-111`]. This job runs in the `release` environment to access signing secrets.

*   **Windows Build**: This job runs on `windows-latest` [`.github/workflows/release.yml:120-121`] and uses a matrix strategy [`.github/workflows/release.yml:123-130`] to build for `x64`, `x86`, and `arm64` architectures. Similar to macOS, it checks out `craft-fonts` [`.github/workflows/release.yml:137-142`], sets up the Rust toolchain for the respective target [`.github/workflows/release.yml:143-145`], and uses `rust-cache` [`.github/workflows/release.yml:146-149`]. It applies version overrides if specified [`.github/workflows/release.yml:150-152`] and installs WiX [`.github/workflows/release.yml:153-155`]. The `packaging/windows/package.ps1` script is then invoked to build, sign, and package the Windows installer [`.github/workflows/release.yml:156-168`]. This job also runs in the `release` environment for signing secrets.

*   **FreeBSD Package**: This job is called by `release.yml` using `workflow_call` to the `freebsd.yml` workflow. It builds the release binaries and uploads a `gridcraft-<version>-freebsd-x86_64.tar.gz` artifact.

#### `draft-release` Job

This job is responsible for creating or updating the draft GitHub Release. It depends on all platform-specific build jobs to ensure all artifacts are ready. It runs in the `release` environment.

### Secrets and Environment Policy

The `release.yml` workflow utilizes the `release` GitHub Environment [`.github/workflows/release.yml:5-6`] to manage sensitive information like signing certificates and credentials.
*   **Optional Secrets**: All secrets are optional. If a secret is missing, the corresponding signing step is skipped, and a warning is issued, but the build does not fail [`.github/workflows/release.yml:7-8`]. This allows for dry runs or builds in environments where signing is not possible.
*   **Restricted Access**: The `release` environment is restricted to the `release` branch, ensuring that secrets are only accessible in the intended context [`.github/workflows/release.yml:5-6`].
*   **Dry Runs**: Jobs that do not require secrets (e.g., `version`) can run from any branch. If a manual run is initiated from a branch other than `release`, the signing jobs (which require the `release` environment) are skipped, and the `draft-release` job (which depends on them) is also skipped [`.github/workflows/release.yml:8-10`].

Sources: [`.github/workflows/release.yml:1-387`]

## Windows ARM64 Workflow (`windows-arm64.yml`)

The `windows-arm64.yml` workflow [`.github/workflows/windows-arm64.yml:1-88`]() focuses on validating the Windows ARM64 build. GitHub does not provide native ARM64 runners for Windows, so this workflow cross-compiles the ARM64 installer on an x64 runner and then installs and tests it on a Windows 11 ARM64 runner.

### Workflow Overview

**Diagram: `windows-arm64.yml` Workflow**
```mermaid
graph TD
    A[Trigger: push to release, workflow_dispatch] --> B(package);
    B -- "Uploads gridcraft-windows-arm64 artifact" --> C(install);
```
Sources: [`.github/workflows/windows-arm64.yml:1-88`]()

### Job Details

#### `package` Job

This job [`.github/workflows/windows-arm64.yml:25-52`]() runs on `windows-latest` (x64) and is conditional on the `release` branch [`.github/workflows/windows-arm64.yml:27-28`].
1.  It checks out the repository [`.github/workflows/windows-arm64.yml:31`].
2.  Sets up the Rust toolchain for the `aarch64-pc-windows-msvc` target [`.github/workflows/windows-arm64.yml:32-34`].
3.  Uses `rust-cache` [`.github/workflows/windows-arm64.yml:35-38`].
4.  Installs WiX [`.github/workflows/windows-arm64.yml:39-41`].
5.  Executes `packaging/windows/package.ps1` to build and package the unsigned ARM64 installer [`.github/workflows/windows-arm64.yml:42-46`].
6.  Uploads the resulting MSI as the `gridcraft-windows-arm64` artifact [`.github/workflows/windows-arm64.yml:47-51`].

#### `install` Job

This job [`.github/workflows/windows-arm64.yml:53-88`]() depends on the `package` job and runs on a `windows-11-arm` runner [`.github/workflows/windows-arm64.yml:55-56`].
1.  It downloads the `gridcraft-windows-arm64` artifact [`.github/workflows/windows-arm64.yml:59-62`].
2.  Installs the MSI using `msiexec.exe` [`.github/workflows/windows-arm64.yml:63-69`].
3.  Verifies that the installed executables (`gridcraft.exe`, `gridcraft-cli.exe`) are indeed ARM64 binaries by checking their PE header machine type [`.github/workflows/windows-arm64.yml:70-78`].
4.  Runs `gridcraft-cli --version` to confirm the CLI functions natively on ARM64 [`.github/workflows/windows-arm64.yml:79-83`].
5.  Uninstalls the MSI [`.github/workflows/windows-arm64.yml:84-85`] and verifies that no files are left behind [`.github/workflows/windows-arm64.yml:86-87`].

Sources: [`.github/workflows/windows-arm64.yml:1-88`]

## FreeBSD Workflow (`freebsd.yml`)

The `freebsd.yml` workflow [`.github/workflows/freebsd.yml:1-97`]() builds and tests the GridCraft workspace on FreeBSD. Since GitHub Actions does not offer native FreeBSD runners, this workflow uses a FreeBSD VM on a Linux runner. It can either run tests or build a release tarball.

### Workflow Overview

**Diagram: `freebsd.yml` Workflow**
```mermaid
graph TD
    A[Trigger: workflow_dispatch, workflow_call] --> B(freebsd);
    B -- "If package input is true, uploads release-freebsd artifact" --> C(Artifact Upload);
```
Sources: [`.github/workflows/freebsd.yml:1-97`]()

### Job Details

#### `freebsd` Job

This job [`.github/workflows/freebsd.yml:43-97`]() runs on `ubuntu-latest` [`.github/workflows/freebsd.yml:46-47`]. It is conditional on either being on the `release` branch or having the `package` input set to `true` [`.github/workflows/freebsd.yml:44-45`].
1.  It checks out the repository [`.github/workflows/freebsd.yml:54`].
2.  Checks out `craft-fonts` [`.github/workflows/freebsd.yml:55-61`].
3.  Uses `vmactions/freebsd-vm@v1` [`.github/workflows/freebsd.yml:62-73`] to provision a FreeBSD 14.3 VM with specified CPU and memory.
4.  The `prepare` step within the VM installs necessary packages like `bash`, `git`, `curl`, `cmake`, `python3`, various X11/Wayland libraries, `mesa-libs`, `vulkan-loader`, `gtk3`, `fontconfig`, `freetype2`, and Rustup [`.github/workflows/freebsd.yml:73-75`].
5.  The `run` step within the VM:
    *   Sets up the Rust environment [`.github/workflows/freebsd.yml:77`].
    *   Configures Git for safe directories [`.github/workflows/freebsd.yml:78-79`].
    *   Sets `CARGO_TARGET_DIR` and `CARGO_PROFILE_DEV_DEBUG` [`.github/workflows/freebsd.yml:80`].
    *   If `GRIDCRAFT_PACKAGE` is set (meaning `inputs.package` is true), it applies version overrides if `GRIDCRAFT_VERSION_OVERRIDE` is set [`.github/workflows/freebsd.yml:82-84`] and then runs `packaging/freebsd/package.sh` to build the release tarball [`.github/workflows/freebsd.yml:85`].
    *   Otherwise, it builds the workspace and runs all tests [`.github/workflows/freebsd.yml:87-88`].
6.  If `inputs.package` is true, it uploads the `release-freebsd` artifact [`.github/workflows/freebsd.yml:91-96`].

Sources: [`.github/workflows/freebsd.yml:1-97`]

## Packaging Lint Workflow (`packaging-lint.yml`)

The `packaging-lint.yml` workflow [`.github/workflows/packaging-lint.yml:1-67`]() performs quick static checks on workflow syntax, packaging scripts, and Linux desktop/AppStream/Flatpak metadata. This workflow is designed to be fast, running in seconds without requiring a Rust build.

### Workflow Overview

**Diagram: `packaging-lint.yml` Workflow**
```mermaid
graph TD
    A[Trigger: push to main/release, pull_request, workflow_dispatch] --> B(lint);
    B --> C(actionlint);
    B --> D(shellcheck);
    B --> E(PowerShell);
    B --> F(XML_desktop_AppStream_Flatpak);
```
Sources: [`.github/workflows/packaging-lint.yml:1-67`]()

### Job Details

#### `lint` Job

This job [`.github/workflows/packaging-lint.yml:21-67`]() runs on `ubuntu-latest`.
1.  It checks out the repository [`.github/workflows/packaging-lint.yml:26`].
2.  Installs various linting tools: `shellcheck`, `desktop-file-utils`, `appstream`, `libxml2-utils`, `python3-yaml`, and `actionlint` [`.github/workflows/packaging-lint.yml:27-33`].
3.  **`actionlint`**: Runs `actionlint` to check the workflow syntax [`.github/workflows/packaging-lint.yml:34-35`].
4.  **`shellcheck`**: Runs `shellcheck` on all `.sh` scripts in the `packaging/` directory [`.github/workflows/packaging-lint.yml:36-37`].
5.  **PowerShell**: Uses PowerShell to parse and check the syntax of `.ps1` scripts in `packaging/windows/` [`.github/workflows/packaging-lint.yml:38-46`].
6.  **XML, Desktop Entry, AppStream, Flatpak Manifest**:
    *   Uses `xmllint` to validate XML files related to Windows Installer (`gridcraft.wxs`), macOS property lists (`.plist`), and Linux metadata (`.xml`) [`.github/workflows/packaging-lint.yml:47-48`].
    *   Checks that Windows Installer `Icon Id` attributes end in `.ico` or `.exe` to ensure icons display correctly [`.github/workflows/packaging-lint.yml:49-52`].
    *   Uses `desktop-file-validate` to check the `.desktop` entry for Linux [`.github/workflows/packaging-lint.yml:53`].
    *   Substitutes version and date placeholders in the AppStream metadata file and validates it with `appstreamcli` [`.github/workflows/packaging-lint.yml:54-56`].
    *   A Python script is used to parse and compare the Flatpak manifest files (`ai.storyteller.gridcraft.yml` and `ai.storyteller.gridcraft.bundle.yml`) to ensure consistency in critical fields like `id`, `command`, `runtime`, `runtime-version`, `sdk`, and `finish-args` [`.github/workflows/packaging-lint.yml:57-66`].

Sources: [`.github/workflows/packaging-lint.yml:1-67`]

---

# Page: Platform Packaging

# Platform Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releasing.md](docs/releasing.md)
- [packaging/linux/flatpak-bundle.sh](packaging/linux/flatpak-bundle.sh)
- [packaging/linux/flatpak/ai.storyteller.gridcraft.bundle.yml](packaging/linux/flatpak/ai.storyteller.gridcraft.bundle.yml)
- [packaging/linux/flatpak/ai.storyteller.gridcraft.yml](packaging/linux/flatpak/ai.storyteller.gridcraft.yml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/macos/dmg/README.md](packaging/macos/dmg/README.md)
- [packaging/macos/dmg/background.svg](packaging/macos/dmg/background.svg)
- [packaging/macos/dmg/background.tiff](packaging/macos/dmg/background.tiff)
- [packaging/macos/dmg/dmg-layout.DS_Store](packaging/macos/dmg/dmg-layout.DS_Store)
- [packaging/macos/dmg/generate.py](packaging/macos/dmg/generate.py)
- [packaging/macos/package.sh](packaging/macos/package.sh)

</details>



This page details the platform-specific packaging scripts used to create distributable artifacts for GridCraft. It covers macOS application bundles and DMGs, Windows WiX MSI installers, and various Linux formats including AppImage, Debian packages (`.deb`), RPM packages (`.rpm`), Flatpak bundles, and generic tarballs. It also touches upon the web bundle and the management of application assets like icons. The packaging process is largely automated through GitHub Actions workflows and `packaging/` scripts.

## macOS Packaging

macOS packaging involves creating a universal application bundle (`.app`) and a disk image (`.dmg`) for distribution. This process includes building for multiple architectures, code signing, and notarization.

The `packaging/macos/package.sh` script orchestrates the macOS build and packaging. It supports building for `universal` (Apple silicon + Intel), `aarch64`, or `x86_64` architectures [packaging/macos/package.sh:20-35](). The `MACOSX_DEPLOYMENT_TARGET` is set to `11.0` to ensure compatibility with macOS 11 and later [packaging/macos/package.sh:38]().

### Build Process

1.  **Cross-Compilation**: The script first builds the `gridcraft` and `gridcraft-cli` binaries for the specified target architectures using `cargo build --release --locked` [packaging/macos/package.sh:58-61]().
2.  **Universal Binary Creation**: If `universal` architecture is selected, `lipo -create` is used to combine the `aarch64` and `x86_64` binaries into a single universal binary [packaging/macos/package.sh:66-70]().

### Application Bundle (`.app`) Assembly

The `GridCraft.app` bundle is assembled with the following components:
*   **Executable**: The universal `gridcraft` binary is placed in `GridCraft.app/Contents/MacOS/GridCraft` [packaging/macos/package.sh:104]().
*   **Icon**: The application icon `gridcraft.icns` is copied to `GridCraft.app/Contents/Resources/GridCraft.icns` [packaging/macos/package.sh:105]().
*   **Info.plist**: This file, generated from `Info.plist.in`, contains metadata such as the bundle ID (`ai.storyteller.gridcraft`), minimum system version (`11.0`), and document type associations for `.xlsx`, `.xlsm`, `.csv`, and `.tsv` files [packaging/macos/package.sh:94-98](). These document types are set with rank **Alternate** to avoid taking over default associations from other applications [docs/releasing.md:96-98]().
*   **PkgInfo**: A `PkgInfo` file is created with `APPL????` content [packaging/macos/package.sh:112]().
*   **Font Licenses**: Licenses for embedded fonts are copied to `GridCraft.app/Contents/Resources` if `CRAFT_FONTS_DIR` is set [packaging/macos/package.sh:107]().

### Code Signing and Notarization

Code signing is performed "inside-out", meaning nested code (like the main executable) is signed first, followed by the application bundle itself [packaging/macos/package.sh:114-117](). The `codesign` command uses the hardened runtime and a secure timestamp [packaging/macos/package.sh:75-76](). An empty `entitlements.plist` is used [docs/releasing.md:99]().

Notarization is a crucial step for macOS distribution, ensuring the application is free of malicious content. If `APPLE_ID`, `APPLE_PASSWORD`, and `APPLE_TEAM_ID` environment variables are set, the application is zipped and submitted to Apple's notary service using `xcrun notarytool submit --wait` [packaging/macos/package.sh:121-122](). After successful notarization, the staple ticket is attached to the application using `xcrun stapler staple` [packaging/macos/package.sh:123]().

### Disk Image (`.dmg`) Creation

The `.dmg` file is created to provide a user-friendly installation experience.
1.  **Staging**: The `GridCraft.app` bundle is copied into a staging directory, and a symbolic link to `/Applications` is created [packaging/macos/package.sh:131-133]().
2.  **DMG Layout**: The DMG's visual layout (background, icon positions, window size) is configured using `background.tiff` and `dmg-layout.DS_Store` files [packaging/macos/package.sh:135-137](). These files are generated by `packaging/macos/dmg/generate.py` [packaging/macos/dmg/README.md:13]().
    *   The `background.svg` [packaging/macos/dmg/background.svg]() is the source for `background.tiff`, featuring the app icon cropped on the GridCraft color field (`#1f9d55`) [packaging/macos/dmg/README.md:10]().
    *   `dmg-layout.DS_Store` [packaging/macos/dmg/dmg-layout.DS_Store]() stores Finder's view settings, including window size, icon size, and the positions of `GridCraft.app` and `Applications` [packaging/macos/dmg/README.md:12]().
    *   The volume name for the mounted DMG is `GridCraft` (without a version) because the `.DS_Store` alias for the background relies on this fixed name [packaging/macos/dmg/README.md:17-20]().
3.  **Image Creation**: `hdiutil makehybrid` creates a raw disk image, which is then converted to a compressed `UDZO` format using `hdiutil convert` [packaging/macos/package.sh:142-143]().
4.  **Signing and Notarization**: The `.dmg` is also signed and, if enabled, notarized and stapled [packaging/macos/package.sh:145-151]().

### CLI Tool Packaging

The `gridcraft-cli` binary is packaged into a `.zip` archive. This involves copying the universal `gridcraft-cli` binary and relevant documentation into a directory, then zipping it [packaging/macos/package.sh:155-159]().

```mermaid
graph TD
    subgraph "macOS Packaging Workflow"
        A[Start] --> B{Build Binaries};
        B --> C{Combine Universal Binaries};
        C --> D[Assemble GridCraft.app];
        D --> E[Sign GridCraft.app];
        E --> F{Notarize GridCraft.app};
        F --> G[Create DMG Staging Area];
        G --> H[Generate DMG Layout Files];
        H --> I[Create and Compress DMG];
        I --> J[Sign DMG];
        J --> K{Notarize DMG};
        K --> L[Package gridcraft-cli.zip];
        L --> M[End];

        subgraph "DMG Layout Generation (generate.py)"
            H1[background.svg] --> H2[render SVG to TIFF];
            H2 --> H3[quantize TIFF];
            H3 --> H4[write background.tiff];
            H5[Layout Constants] --> H6[create DS_Store alias];
            H6 --> H7[write dmg-layout.DS_Store];
            H4 & H7 --> H;
        end
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style H1 fill:#f9f,stroke:#333,stroke-width:2px
    style H2 fill:#f9f,stroke:#333,stroke-width:2px
    style H3 fill:#f9f,stroke:#333,stroke-width:2px
    style H4 fill:#f9f,stroke:#333,stroke-width:2px
    style H5 fill:#f9f,stroke:#333,stroke-width:2px
    style H6 fill:#f9f,stroke:#333,stroke-width:2px
    style H7 fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: macOS Packaging Workflow**
Sources:
*   [packaging/macos/package.sh:20-35]()
*   [packaging/macos/package.sh:38]()
*   [packaging/macos/package.sh:58-61]()
*   [packaging/macos/package.sh:66-70]()
*   [packaging/macos/package.sh:104]()
*   [packaging/macos/package.sh:105]()
*   [packaging/macos/package.sh:94-98]()
*   [docs/releasing.md:96-98]()
*   [packaging/macos/package.sh:112]()
*   [packaging/macos/package.sh:107]()
*   [packaging/macos/package.sh:114-117]()
*   [packaging/macos/package.sh:75-76]()
*   [docs/releasing.md:99]()
*   [packaging/macos/package.sh:121-122]()
*   [packaging/macos/package.sh:123]()
*   [packaging/macos/package.sh:131-133]()
*   [packaging/macos/package.sh:135-137]()
*   [packaging/macos/dmg/README.md:13]()
*   [packaging/macos/dmg/background.svg]()
*   [packaging/macos/dmg/README.md:10]()
*   [packaging/macos/dmg/dmg-layout.DS_Store]()
*   [packaging/macos/dmg/README.md:12]()
*   [packaging/macos/dmg/README.md:17-20]()
*   [packaging/macos/package.sh:142-143]()
*   [packaging/macos/package.sh:145-151]()
*   [packaging/macos/package.sh:155-159]()

## Windows Packaging

Windows packaging focuses on creating WiX MSI installers and portable `.zip` archives. The `packaging/windows/package.ps1` PowerShell script handles this process.

### Prerequisites

Before packaging, specific prerequisites must be met:
*   **`apps/gridcraft` and `apps/gridcraft-web`**: These must be workspace members [docs/releasing.md:25]().
*   **Windows Resources**: `packaging/windows/app-build.rs.in` needs to be moved to `apps/gridcraft/build.rs` and `winresource` added as a build dependency. This ensures the application icon is embedded [docs/releasing.md:28-30]().
*   **GUI Subsystem**: The `gridcraft.exe` binary must be a GUI-subsystem binary, requiring `#![cfg_attr(all(target_os = "windows", not(debug_assertions)), windows_subsystem = "windows")]` in `main.rs` [docs/releasing.md:31-32]().
*   **Build Info**: CI exports `GRIDCRAFT_BUILD_SHA` and `GRIDCRAFT_BUILD_DATE` for `--version` and "About GridCraft" information [docs/releasing.md:33-35]().
*   **Runtime Icon**: `assets/app-icon/gridcraft-macos-512.png` (macOS Dock) and `hicolor/256x256/apps/ai.storyteller.gridcraft.png` (Windows/Linux) are used as window icons [docs/releasing.md:36-37]().

### WiX MSI Installer

The WiX Toolset is used to create `.msi` installers. The `packaging/windows/gridcraft.wxs` file defines the installer's structure, including components, features, and registry entries. A fixed `UpgradeCode` (`5511327B-F305-41BE-92D0-EB84944E7C4D`) is used for consistent upgrades [docs/releasing.md:17](). File type associations for `.xlsx`, `.xlsm`, `.csv`, and `.tsv` are configured via `ProgIds`/`OpenWithProgids` [docs/releasing.md:18]().

### Portable Zip Archives

In addition to MSI installers, portable `.zip` archives are created for each architecture. These archives contain the executable and necessary dependencies, allowing for distribution without a formal installer.

Sources:
*   [docs/releasing.md:25]()
*   [docs/releasing.md:28-30]()
*   [docs/releasing.md:31-32]()
*   [docs/releasing.md:33-35]()
*   [docs/releasing.md:36-37]()
*   [docs/releasing.md:17]()
*   [docs/releasing.md:18]()

## Linux Packaging

Linux packaging supports a variety of formats to ensure broad compatibility across distributions. The `packaging/linux/package.sh` script handles the creation of AppImages, Debian packages (`.deb`), RPM packages (`.rpm`), and generic tarballs (`.tar.gz`).

### Shared Staging Area

All Linux packaging formats share a common staging area, which is an FHS-style (Filesystem Hierarchy Standard) tree.
1.  **Binaries**: `gridcraft` and `gridcraft-cli` executables are installed into `$STAGE/usr/bin/` [packaging/linux/package.sh:53-54](). They are then stripped to reduce size [packaging/linux/package.sh:55]().
2.  **Desktop Entry**: A `.desktop` file (`ai.storyteller.gridcraft.desktop`) is installed to `$STAGE/usr/share/applications/` [packaging/linux/package.sh:56](). This file provides application metadata for desktop environments.
3.  **MIME Type**: An XML file (`ai.storyteller.gridcraft.mime.xml`) defining MIME type associations is placed in `$STAGE/usr/share/mime/packages/` [packaging/linux/package.sh:57]().
4.  **Metainfo**: The `ai.storyteller.gridcraft.metainfo.xml` file, generated from a template (`.in`) with version and date substitutions, is installed to `$STAGE/usr/share/metainfo/` [packaging/linux/package.sh:58-60](). This file is used by AppStream for software centers.
5.  **Icons**: Hicolor icons from `assets/app-icon/hicolor` are copied to `$STAGE/usr/share/icons/` [packaging/linux/package.sh:61-62]().
6.  **Documentation**: Project documentation is copied to `$STAGE/usr/share/doc/gridcraft` [packaging/linux/package.sh:63-64]().
7.  **Validation**: `desktop-file-validate` and `appstreamcli validate` are used to check the desktop entry and metainfo files, respectively [packaging/linux/package.sh:66-71]().

### Tarball (`.tar.gz`)

A simple `.tar.gz` archive is created by compressing the staged FHS tree. This provides a basic, universal distribution method [packaging/linux/package.sh:76-79]().

### Debian (`.deb`) and RPM (`.rpm`) Packages

`nfpm` (a GoReleaser tool) is used to create `.deb` and `.rpm` packages from the staged files [packaging/linux/package.sh:83-92](). The `nfpm.yaml` configuration file is dynamically generated to include the correct staging path and architecture [packaging/linux/package.sh:88-89]().

### AppImage

AppImage provides a portable, self-contained application format that runs on various Linux distributions.
1.  **AppDir Creation**: The staged FHS tree is copied into an `AppDir` directory [packaging/linux/package.sh:97-98]().
2.  **AppRun**: A symbolic link `AppRun` is created pointing to the main executable within the `AppDir` [packaging/linux/package.sh:100]().
3.  **Desktop File and Icon**: The desktop file and a PNG icon are copied into the `AppDir` [packaging/linux/package.sh:101-102]().
4.  **`appimagetool`**: The `appimagetool` utility (downloaded if not present) is used to convert the `AppDir` into a `.AppImage` file [packaging/linux/package.sh:105-111]().
5.  **Update Information**: The AppImage includes update information (`gh-releases-zsync`) to enable delta updates via tools like AppImageUpdate [packaging/linux/package.sh:124-126]().
6.  **`.zsync` File**: If `zsyncmake` is available, `appimagetool` also generates a `.zsync` file alongside the AppImage, which is essential for efficient delta updates [packaging/linux/package.sh:128-135]().

### Flatpak

Flatpak provides a sandboxed application distribution system for Linux. The `packaging/linux/flatpak-bundle.sh` script creates a single-file Flatpak bundle (`.flatpak`).

There are two Flatpak manifest files:
*   `ai.storyteller.gridcraft.bundle.yml` [packaging/linux/flatpak/ai.storyteller.gridcraft.bundle.yml](): Used for the release bundle. It repackages a pre-built Linux tarball, avoiding a full Rust compilation within the Flatpak build environment [packaging/linux/flatpak/ai.storyteller.gridcraft.bundle.yml:6-8]().
*   `ai.storyteller.gridcraft.yml` [packaging/linux/flatpak/ai.storyteller.gridcraft.yml](): Intended for Flathub submissions, this manifest builds GridCraft from source, requiring vendored crate sources [packaging/linux/flatpak/ai.storyteller.gridcraft.yml:4-6]().

Both manifests share common `runtime`, `runtime-version`, `sdk`, and `finish-args` to ensure consistency [packaging/linux/flatpak/ai.storyteller.gridcraft.bundle.yml:14-16](). The `finish-args` define permissions, including Wayland/X11 sockets, IPC, GPU access, and limited filesystem access for documents and downloads [packaging/linux/flatpak/ai.storyteller.gridcraft.bundle.yml:20-31](). Network access is deliberately not granted by default but can be enabled by users [packaging/linux/flatpak/ai.storyteller.gridcraft.bundle.yml:32-34]().

The `flatpak-bundle.sh` script performs the following steps:
1.  **Extract Tarball**: The pre-built Linux tarball is extracted into a staging directory [packaging/linux/flatpak-bundle.sh:50-51]().
2.  **`flatpak-builder`**: `flatpak-builder` is used to create the Flatpak repository and build the application module, referencing the extracted tarball as its source [packaging/linux/flatpak-bundle.sh:57-58]().
3.  **Bundle Creation**: `flatpak build-bundle` creates the final `.flatpak` file, optionally including a runtime repository for fetching dependencies [packaging/linux/flatpak-bundle.sh:61-62]().
4.  **Testing**: Optionally, the bundle is installed and `gridcraft-cli --version` is run inside the sandbox as a smoke test [packaging/linux/flatpak-bundle.sh:66-70]().

```mermaid
graph TD
    subgraph "Linux Packaging Workflow"
        A[Start] --> B{Build Binaries};
        B --> C[Create FHS Staging Tree];
        C --> C1[Install gridcraft & gridcraft-cli];
        C --> C2[Install .desktop, .mime.xml, .metainfo.xml];
        C --> C3[Copy Icons & Docs];
        C --> C4[Validate Desktop & Metainfo];

        C1 & C2 & C3 & C4 --> D{Select Packaging Format};

        D -- "tar" --> E[Create .tar.gz];
        D -- "deb/rpm" --> F[Generate nfpm.yaml];
        F --> G[Create .deb & .rpm];
        D -- "AppImage" --> H[Create AppDir];
        H --> I[Run appimagetool];
        I --> J[Generate .AppImage & .zsync];
        D -- "Flatpak" --> K[Extract Linux Tarball];
        K --> L[Run flatpak-builder];
        L --> M[Create .flatpak Bundle];
        M --> N{Optional: Install & Test Flatpak};

        E & G & J & N --> O[End];
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style C1 fill:#f9f,stroke:#333,stroke-width:2px
    style C2 fill:#f9f,stroke:#333,stroke-width:2px
    style C3 fill:#f9f,stroke:#333,stroke-width:2px
    style C4 fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Linux Packaging Workflow**
Sources:
*   [packaging/linux/package.sh:53-54]()
*   [packaging/linux/package.sh:55]()
*   [packaging/linux/package.sh:56]()
*   [packaging/linux/package.sh:57]()
*   [packaging/linux/package.sh:58-60]()
*   [packaging/linux/package.sh:61-62]()
*   [packaging/linux/package.sh:63-64]()
*   [packaging/linux/package.sh:66-71]()
*   [packaging/linux/package.sh:76-79]()
*   [packaging/linux/package.sh:83-92]()
*   [packaging/linux/package.sh:88-89]()
*   [packaging/linux/package.sh:97-98]()
*   [packaging/linux/package.sh:100]()
*   [packaging/linux/package.sh:101-102]()
*   [packaging/linux/package.sh:105-111]()
*   [packaging/linux/package.sh:124-126]()
*   [packaging/linux/package.sh:128-135]()
*   [packaging/linux/flatpak-bundle.sh]()
*   [packaging/linux/flatpak/ai.storyteller.gridcraft.bundle.yml]()
*   [packaging/linux/flatpak/ai.storyteller.gridcraft.bundle.yml:6-8]()
*   [packaging/linux/flatpak/ai.storyteller.gridcraft.yml]()
*   [packaging/linux/flatpak/ai.storyteller.gridcraft.yml:4-6]()
*   [packaging/linux/flatpak/ai.storyteller.gridcraft.bundle.yml:14-16]()
*   [packaging/linux/flatpak/ai.storyteller.gridcraft.bundle.yml:20-31]()
*   [packaging/linux/flatpak/ai.storyteller.gridcraft.bundle.yml:32-34]()
*   [packaging/linux/flatpak-bundle.sh:50-51]()
*   [packaging/linux/flatpak-bundle.sh:57-58]()
*   [packaging/linux/flatpak-bundle.sh:61-62]()
*   [packaging/linux/flatpak-bundle.sh:66-70]()

## FreeBSD Packaging

For FreeBSD, the packaging process generates a simple `.tar.gz` archive containing the `gridcraft` and `gridcraft-cli` binaries. This is typically built on a FreeBSD VM as part of the CI workflow [docs/releasing.md:86](). The `freebsd.yml` workflow is responsible for this.

Sources:
*   [docs/releasing.md:86]()

## Web Bundle

The web application (`apps/gridcraft-web`) is packaged into a `.zip` archive containing the static site files. The `packaging/web/package.sh` script is responsible for this [docs/releasing.md:19](). This bundle is then deployed to serve the web version of GridCraft.

Sources:
*   [docs/releasing.md:19]()

## Application Icons and Assets

Application icons and other assets are crucial for platform integration and user experience.
*   **App Icon**: The primary application icon is `assets/app-icon/gridcraft.svg`. This SVG is used to generate various platform-specific icon formats, such as `.icns` for macOS and `hicolor` PNGs for Linux [packaging/macos/package.sh:105](), [packaging/linux/package.sh:62]().
*   **Color Scheme**: The app's primary color (`#1f9d55`) and ink color (`#147a40`) are defined in `assets/app-icon/README.md` and used in various branding elements, including the macOS DMG background [docs/releasing.md:20](), [packaging/macos/dmg/README.md:10]().

Sources:
*   [packaging/macos/package.sh:105]()
*   [packaging/linux/package.sh:62]()
*   [docs/releasing.md:20]()
*   [packaging/macos/dmg/README.md:10]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [docs/releasing.md](docs/releasing.md)

</details>



This page outlines the step-by-step process for cutting a new release of GridCraft. It covers version bumping, merging changes into the `release` branch, artifact verification, checksum generation, and drafting the GitHub release. The process is largely automated via GitHub Actions workflows, specifically `.github/workflows/release.yml` [`.github/workflows/release.yml:1-387`]().

## Release Playbook

The release process follows a shared playbook, adapted from `craftrules release/playbook.md`, with GridCraft-specific details. Key identifiers and names are standardized across the project [docs/releasing.md:8-11]().

| App-specific value | Where |
|---|---|
| Display name `GridCraft`, binaries `gridcraft` + `gridcraft-cli` | every script and workflow |
| Bundle / app id `ai.storyteller.gridcraft` | `packaging/macos/Info.plist.in`, `packaging/linux/*`, flatpak manifest |
| WiX UpgradeCode `5511327B-F305-41BE-92D0-EB8494944E7C4D` (fixed forever) | `packaging/windows/gridcraft.wxs` |
| File types `.xlsx` `.xlsm` `.csv` `.tsv` | Info.plist (`CFBundleDocumentTypes`), WiX (ProgIds/OpenWithProgids), `.desktop` `MimeType=`, `ai.storyteller.gridcraft.mime.xml`, metainfo |
| Web app dir `apps/gridcraft-web` | `packaging/web/package.sh` |
| App colour `#1f9d55` (ink `#147a40`), **proposed** | `assets/app-icon/README.md`, metainfo `<branding>` |

Sources: [docs/releasing.md:13-20]()

### Prerequisites

Before a release can be cut, certain application-specific crates and configurations must be in place:

*   **`apps/gridcraft`** (GUI binary) and **`apps/gridcraft-web`** (Trunk site) must be workspace members. `apps/gridcraft-cli` is already present.
*   **Windows resources**: `packaging/windows/app-build.rs.in` needs to be moved to `apps/gridcraft/build.rs`, and `winresource = "0.1"` added to `[build-dependencies]`. The `main.rs` for the GUI app must include `#![cfg_attr(all(target_os = "windows", not(debug_assertions)), windows_subsystem = "windows")]` for correct GUI subsystem behavior [docs/releasing.md:28-32]().
*   **Build info**: The CI workflow exports `GRIDCRAFT_BUILD_SHA` and `GRIDCRAFT_BUILD_DATE` environment variables, which should be read using `option_env!` for `--version` output and the "About GridCraft" dialog [docs/releasing.md:33-35]().
*   **Runtime icon**: The application window should embed `assets/app-icon/gridcraft-macos-512.png` (macOS) and `hicolor/256x256/apps/ai.storyteller.gridcraft.png` (Windows/Linux) as its icon. The Wayland app ID / `StartupWMClass` should be `ai.storyteller.gridcraft` [docs/releasing.md:36-38]().
*   **`cargo xtask` alias**: For local development, an alias `xtask = "run --package xtask --"` in `.cargo/config.toml` is recommended. The CI workflows directly call `cargo run -p xtask` [docs/releasing.md:39-41]().

Sources: [docs/releasing.md:22-41]()

### Release Steps

The release process involves a few manual steps followed by an automated GitHub Actions workflow.

1.  **Bump the version**: The version is managed in the `[workspace.package] version` field of the root `Cargo.toml`. Use `cargo xtask version set <new-version>` to update it. This command also updates `Cargo.lock`. Commit these changes through the standard review process.
    ```sh
    cargo xtask version                 # prints the current version, e.g. 0.1.0
    cargo xtask version set 0.2.0       # or 0.2.0-rc.1; updates Cargo.toml and Cargo.lock
    ```
    The `version` job in the `release.yml` workflow resolves the version from `Cargo.toml` or an optional `INPUT_VERSION` override [`.github/workflows/release.yml:39-66`]().
2.  **Merge `main` into `release`**: Fast-forward or merge the `main` branch into the `release` branch and push the changes. This action automatically triggers the `release.yml` GitHub Actions workflow [docs/releasing.md:53]().
3.  **Wait for the draft release**: The workflow builds signed installers for various platforms (macOS, Windows, Linux, FreeBSD, web) and then creates or updates a **draft** GitHub Release named `GridCraft v<version>`. This draft includes all generated artifacts and a `SHA256SUMS.txt` file. Notarization and FreeBSD VM builds are typically the slowest parts of this process [docs/releasing.md:54-56]().
4.  **Check the artifacts**: Download and test a few installers. Review the job summaries for any `::warning::` messages, which indicate missing signing secrets and unsigned artifacts [docs/releasing.md:57-58]().
5.  **Add parity delta to notes**: Generate the difference in `docs/parity.md` between the previous and current versions using `git diff v<previous> v<this> -- docs/parity.md` and add it to the release notes [docs/releasing.md:59-60]().
6.  **Publish the draft**: Once satisfied, publish the draft release through the GitHub UI. Publishing creates the `v<version>` tag. Pre-release versions (e.g., `0.2.0-rc.1`) are automatically marked as pre-releases [docs/releasing.md:61-62]().

Pushing to `release` again before publishing will rebuild and replace assets in the existing draft. After a draft is published, the workflow will not modify that version again, requiring a version bump for subsequent releases [docs/releasing.md:64-65]().

Sources: [docs/releasing.md:43-65](), [`.github/workflows/release.yml:39-66`](), [`.github/workflows/release.yml:1-387`](), [`.github/workflows/release.yml:117-168`](), [`.github/workflows/release.yml:67-115`]()

### Release Workflow Overview

The `release.yml` workflow is triggered on pushes to the `release` branch or manually via `workflow_dispatch` [`.github/workflows/release.yml:13-16`](). It uses a `concurrency` group to prevent simultaneous runs from canceling each other, especially during notarization or uploads [`.github/workflows/release.yml:26-29`]().

The workflow consists of several jobs:

*   **`version`**: Resolves the release version from `Cargo.toml` or an optional input, and determines if it's a pre-release. This job runs on `ubuntu-latest` and does not require release environment secrets [`.github/workflows/release.yml:39-66`]().
*   **`macos`**: Builds, signs, and notarizes the macOS universal binary (`.dmg`, `.zip`). It runs on a `macos-15-xlarge` runner and requires `release` environment secrets for signing and notarization [`.github/workflows/release.yml:67-115`]().
*   **`windows`**: Builds, signs, and packages Windows installers (`.msi`, `.zip`) for x64, x86, and ARM64 architectures. It uses `windows-latest` runners and the `release` environment for signing [`.github/workflows/release.yml:117-168`]().
*   Other jobs (not shown in provided content) would handle Linux, Flatpak, FreeBSD, and web builds.

#### Release Workflow Diagram

```mermaid
graph TD
    A[Push to release branch or workflow_dispatch] --> B{version job};
    B --> C[Resolve version];
    C -- outputs version, date, prerelease --> D[macos job];
    C -- outputs version, date, prerelease --> E[windows job];
    D --> D1[Checkout craft-fonts];
    D --> D2[Install Rust toolchain];
    D --> D3[Apply version override (if any)];
    D --> D4[Import Apple signing certificate];
    D --> D5[Build, sign, notarize macOS universal];
    D5 --> D6[Upload macOS artifacts];
    D6 --> D7[Remove temporary keychain];
    E --> E1[Checkout craft-fonts];
    E --> E2[Install Rust toolchain];
    E --> E3[Apply version override (if any)];
    E --> E4[Install WiX];
    E --> E5[Build, sign, package Windows MSI/portable];
    E5 --> E6[Upload Windows artifacts];
    D5 -- "uses secrets from" --> F[release environment];
    E5 -- "uses secrets from" --> F;
    F[release environment]
```
Sources: [`.github/workflows/release.yml:1-168`](), [docs/releasing.md:67-87]()

### Test Runs

The `workflow_dispatch` trigger allows for manual test runs of the release pipeline. An optional `version` input can override the `Cargo.toml` version for that specific run. When run from a branch other than `release`, the signing jobs (macOS, Windows) and the draft release job are skipped because they require the `release` environment secrets, which are restricted to the `release` branch. This allows for dry runs where only unsigned artifacts for Linux, Flatpak, FreeBSD, and web are built and uploaded [docs/releasing.md:67-74]().

Sources: [docs/releasing.md:67-74](), [`.github/workflows/release.yml:17-22`](), [`.github/workflows/release.yml:42-43`](), [`.github/workflows/release.yml:71-72`](), [`.github/workflows/release.yml:121-122`]()

### Artifacts Generated

The release workflow generates a variety of artifacts for different platforms and architectures:

| Platform | Artifacts | Built on |
|---|---|---|
| macOS 11+ (universal: Apple silicon + Intel) | `gridcraft-<v>-macos-universal.dmg`, `gridcraft-cli-<v>-macos-universal.zip` | `macos-15` |
| Windows 10+ x64 | `gridcraft-<v>-windows-x64.msi`, `gridcraft-<v>-windows-x64-portable.zip` | `windows-latest` |
| Windows 10+ x86 (32-bit) | `gridcraft-<v>-windows-x86.msi`, `gridcraft-<v>-windows-x86-portable.zip` | `windows-latest` |
| Windows 11 ARM64 | `gridcraft-<v>-windows-arm64.msi`, `…-portable.zip` (cross-compiled, signed like x64) | `windows-latest`; installed and run on `windows-11-arm` by `windows-arm64.yml` |
| Linux x86_64 | `gridcraft-<v>-linux-x86_64.{AppImage,AppImage.zsync,deb,rpm,tar.gz}` | `ubuntu-22.04` |
| Linux aarch64 | `gridcraft-<v>-linux-aarch64.{AppImage,AppImage.zsync,deb,rpm,tar.gz}` | `ubuntu-22.04-arm` |
| Flatpak x86_64, aarch64 | `gridcraft-<v>-linux-<arch>.flatpak` (repackages the Linux tarball) | `ubuntu-24.04`, `ubuntu-24.04-arm` |
| FreeBSD 14 x86_64 | `gridcraft-<v>-freebsd-x86_64.tar.gz` | FreeBSD 14.3 VM (`freebsd.yml`, called by `release.yml`) |
| Web | `gridcraft-web-<v>.zip` (static site; see [`packaging/web/README.md`](../packaging/web/README.md)) | `ubuntu-latest` |

Sources: [docs/releasing.md:77-87]()

### macOS Specifics

The `packaging/macos/package.sh` script is responsible for building macOS artifacts. It compiles for both `aarch64-apple-darwin` and `x86_64-apple-darwin` targets with `MACOSX_DEPLOYMENT_TARGET=11.0`, then combines them using `lipo` to create a universal `GridCraft.app` [docs/releasing.md:90-92]().

Key aspects of macOS packaging:

*   **`Info.plist`**: Generated from `Info.plist.in`, it defines the bundle ID (`ai.storyteller.gridcraft`), minimum system version (`11.0`), high-resolution capability, productivity category, and `CFBundleDocumentTypes` for `.xlsx`, `.xlsm`, `.csv`, and `.tsv`. These document types are set with `Alternate` rank to avoid taking over default associations [docs/releasing.md:93-98]().
*   **Signing**: The application is signed inside-out with the hardened runtime and a secure timestamp. The `entitlements.plist` is intentionally empty [docs/releasing.md:99-101]().
*   **Notarization**: The app is zipped and submitted to Apple's notarization service using `xcrun notarytool submit --wait`, then stapled. The resulting DMG (which includes an `Applications` link) is also signed, notarized, and stapled. Verification is performed using `codesign --verify --strict`, `stapler validate`, and `spctl -a -vvv` [docs/releasing.md:102-104]().

Sources: [docs/releasing.md:89-104]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/model/src/features.rs](crates/model/src/features.rs)
- [crates/ui-egui/src/grid.rs](crates/ui-egui/src/grid.rs)

</details>



This page defines GridCraft-specific terms, concepts, and architectural components. It aims to provide a comprehensive reference for developers, explaining the implementation details, data flow, and key code entities associated with each term.

## Layering Tiers (L0-L7)

GridCraft's codebase is structured into distinct layering tiers (L0-L7) to enforce modularity, manage dependencies, and ensure the UI is swappable. This architecture is enforced by `cargo xtask layers` [AGENTS.md:38-38]().

*   **L0 (Core Primitives):** `crates/core` and `crates/numfmt`. Contains fundamental data structures like cell addresses, values, errors, and number formatting logic.
*   **L1 (Formula Language & Functions):** `crates/formula` and `crates/functions`. Handles formula parsing, AST generation, reference adjustment, and the standard function library.
*   **L2 (Workbook Model & Calc Engine):** `crates/model`, `crates/calc`, and `crates/xlsx`. Manages the workbook structure, sheet geometry, cell storage, styles, tables, and the calculation engine.
*   **L3 (Charting):** `crates/chart`. Provides toolkit-agnostic chart layout and sparkline rendering.
*   **L5 (Engine):** `crates/engine`. The core business logic layer, containing the `Session`, command registry, undo/redo, and feature catalog.
*   **L6 (UI & MCP):** `crates/ui-egui` and `crates/mcp`. The user interface implementation (using egui) and the MCP server for agent interaction.
*   **L7 (Applications):** `apps/*`. The top-level binaries for desktop, web, and CLI applications.

This layering ensures that lower layers have no knowledge of higher layers, preventing circular dependencies and promoting a clean separation of concerns. For example, `crates/engine` (L5) cannot depend on `crates/ui-egui` (L6).

```mermaid
graph TD
    L7[L7: Applications] --> L6
    L6[L6: UI & MCP] --> L5
    L5[L5: Engine] --> L3
    L3[L3: Charting] --> L2
    L2[L2: Workbook Model & Calc Engine] --> L1
    L1[L1: Formula Language & Functions] --> L0
    L0[L0: Core Primitives]

    subgraph L7_crates
        apps_gridcraft[apps/gridcraft]
        apps_gridcraft_web[apps/gridcraft-web]
        apps_gridcraft_cli[apps/gridcraft-cli]
    end

    subgraph L6_crates
        crates_ui_egui[crates/ui-egui]
        crates_mcp[crates/mcp]
    end

    subgraph L5_crates
        crates_engine[crates/engine]
    end

    subgraph L3_crates
        crates_chart[crates/chart]
    end

    subgraph L2_crates
        crates_model[crates/model]
        crates_calc[crates/calc]
        crates_xlsx[crates/xlsx]
    end

    subgraph L1_crates
        crates_formula[crates/formula]
        crates_functions[crates/functions]
    end

    subgraph L0_crates
        crates_core[crates/core]
        crates_numfmt[crates/numfmt]
    end

    L7 --> apps_gridcraft
    L7 --> apps_gridcraft_web
    L7 --> apps_gridcraft_cli

    L6 --> crates_ui_egui
    L6 --> crates_mcp

    L5 --> crates_engine

    L3 --> crates_chart

    L2 --> crates_model
    L2 --> crates_calc
    L2 --> crates_xlsx

    L1 --> crates_formula
    L1 --> crates_functions

    L0 --> crates_core
    L0 --> crates_numfmt
```
Sources: [AGENTS.md:38-38]()

## CommandSpec

A `CommandSpec` is a metadata structure that defines a user-visible action in GridCraft. Every action, from clicking a ribbon button to a keyboard shortcut, is represented by a `CommandSpec` [AGENTS.md:36-37](). It includes:

*   `id`: A unique identifier (e.g., `"home.bold"`, `"cell.set"`) [crates/engine/src/cmd/mod.rs:33-33]().
*   `label`: The display name for the command [crates/engine/src/cmd/mod.rs:34-34]().
*   `menu`: An array of strings indicating its placement in menus (e.g., `["Home", "Font"]`) [crates/engine/src/cmd/mod.rs:36-36]().
*   `shortcut`: Optional keyboard shortcut [crates/engine/src/cmd/mod.rs:37-37]().
*   `params`: A JSON string describing the expected parameters [crates/engine/src/cmd/mod.rs:38-38]().
*   `enabled`: A function that determines if the command is currently available [crates/engine/src/cmd/mod.rs:39-39]().
*   `run`: The function that executes the command's logic [crates/engine/src/cmd/mod.rs:40-40]().
*   `journal`: A boolean indicating if the command should be recorded in the journal [crates/engine/src/cmd/mod.rs:41-41]().
*   `undoable`: A boolean indicating if the command can be undone [crates/engine/src/cmd/mod.rs:42-42]().

All `CommandSpec` instances are registered in `crates/engine/src/cmd/mod.rs` via the `command_specs()` function [crates/engine/src/cmd/mod.rs:104-125](). The `Session::execute` method is the entry point for running any command [crates/engine/src/lib.rs:5-5]().

```mermaid
graph TD
    A[User Interaction] --> B{Session::execute(command_id, params)}
    B --> C{find_command(command_id)}
    C --> D[CommandSpec]
    D -- "enabled()" --> E{Check if Enabled}
    E -- "Ok" --> F[Run command logic: "run()"]
    E -- "Err" --> G[Return Disabled Error]
    F --> H[Update Workbook State]
    F --> I[Record in Journal (if journal=true)]
    F --> J[Push to Undo Stack (if undoable=true)]
    H --> K[UI Updates]
    J --> L[Redo Stack Cleared]

    subgraph CommandSpec_Fields
        D_id["id: 'home.bold'"]
        D_label["label: 'Bold'"]
        D_menu["menu: ['Home', 'Font']"]
        D_shortcut["shortcut: 'Ctrl+B'"]
        D_params["params: '{ "range": "A1" }'"]
        D_enabled["enabled: fn(&Session) -> Result<(), String>"]
        D_run["run: fn(&mut Session, &Json) -> Result<Json>"]
        D_journal["journal: true"]
        D_undoable["undoable: true"]
    end

    D_id --- D
    D_label --- D
    D_menu --- D
    D_shortcut --- D
    D_params --- D
    D_enabled --- D
    D_run --- D
    D_journal --- D
    D_undoable --- D
```
Sources: [crates/engine/src/cmd/mod.rs:32-43](), [crates/engine/src/cmd/mod.rs:104-125](), [crates/engine/src/lib.rs:5-5]()

## Session

The `Session` struct [crates/engine/src/lib.rs:190-203]() is the central state manager for the GridCraft engine. It holds all open workbooks (`docs`), the currently active workbook (`active`), the clipboard content, user preferences (`prefs`), the current editing mode (`mode`), a journal of executed commands, and UI requests.

Key responsibilities of `Session`:

*   **Document Management:** Manages a collection of `DocState` instances, each representing an open workbook [crates/engine/src/lib.rs:209-211]().
*   **Command Execution:** Provides the `execute` method, which is the single entry point for all commands [crates/engine/src/lib.rs:5-5]().
*   **Undo/Redo:** Manages the undo and redo stacks within each `DocState` [crates/engine/src/lib.rs:89-90]().
*   **Clipboard:** Stores data for copy/cut/paste operations [crates/engine/src/lib.rs:184-184]().
*   **Preferences:** Holds user-configurable settings [crates/engine/src/lib.rs:185-185]().
*   **UI Communication:** Collects `UiRequest`s to be processed by the frontend [crates/engine/src/lib.rs:188-188]().

```mermaid
graph TD
    A[User Action (UI/CLI/MCP)] --> B{Session::execute(command_id, params)}
    B --> C[Find CommandSpec]
    C --> D{CommandSpec::run()}
    D --> E[Modify DocState (Workbook, Selection)]
    E --> F[Update Session State (Clipboard, Mode, Journal)]
    E --> G[Generate UiRequest (e.g., Dialog, Message)]
    F --> H[Push HistoryEntry to DocState::undo]
    G --> I[Session::ui_requests]
    H --> J[DocState::redo Cleared]

    subgraph Session_Struct
        S_docs["docs: Vec<DocState>"]
        S_active["active: usize"]
        S_clipboard["clipboard: Option<Clipboard>"]
        S_prefs["prefs: Prefs"]
        S_mode["mode: Mode"]
        S_journal["journal: Vec<(String, Json)>"]
        S_ui_requests["ui_requests: Vec<UiRequest>"]
    end

    S_docs --- B
    S_active --- B
    S_clipboard --- F
    S_prefs --- F
    S_mode --- F
    S_journal --- F
    S_ui_requests --- G
```
Sources: [crates/engine/src/lib.rs:190-203](), [crates/engine/src/lib.rs:209-211](), [crates/engine/src/lib.rs:5-5](), [crates/engine/src/lib.rs:89-90](), [crates/engine/src/lib.rs:184-184](), [crates/engine/src/lib.rs:185-185](), [crates/engine/src/lib.rs:188-188]()

## Point Mode

Point mode is an interactive editing state in the UI where a user is building a formula by selecting cells or ranges directly on the grid. When in point mode, clicking or dragging on the grid inserts cell references into the formula bar instead of changing the active cell.

The `Mode` enum in `crates/engine/src/lib.rs` defines `Point` as one of the possible in-cell edit modes [crates/engine/src/lib.rs:82-83](). The UI (`crates/ui-egui`) handles the visual feedback and logic for point mode, such as coloring selected references [crates/ui-egui/src/editor.rs:15-15]().

Sources: [crates/engine/src/lib.rs:82-83](), [crates/ui-egui/src/editor.rs:15-15]()

## Spill Range

A spill range refers to the area on a worksheet where a dynamic array formula expands its results. When a formula returns multiple values (e.g., using `SEQUENCE`, `FILTER`, or custom LAMBDA functions), these values "spill" into adjacent cells. GridCraft's calculation engine (`crates/calc`) supports dynamic arrays and spilling. The UI (`crates/ui-egui`) is responsible for rendering these spilled ranges correctly.

Sources: [README.md:88-89]()

## LineIndex

`LineIndex` is a data structure used in `crates/model` and `crates/ui-egui` to efficiently manage variable row heights and column widths. It stores prefix sums of line dimensions (heights or widths), allowing for fast lookup of the pixel position of a given row/column index, or the row/column index at a given pixel position. This is crucial for the virtualized grid rendering in the UI.

The `Geo` struct in `crates/ui-egui/src/grid.rs` uses `LineIndex` for both rows (`ri`) and columns (`ci`) to calculate positions and dimensions on the screen, especially when dealing with frozen panes and scrolling [crates/ui-egui/src/grid.rs:112-113](). The `LineIndex::new` constructor builds the prefix sums [crates/ui-egui/src/grid.rs:121-122](), and methods like `start()` and `at()` are used for conversions [crates/ui-egui/src/grid.rs:133-137](), [crates/ui-egui/src/grid.rs:157-171]().

Sources: [crates/ui-egui/src/grid.rs:112-113](), [crates/ui-egui/src/grid.rs:121-122](), [crates/ui-egui/src/grid.rs:133-137](), [crates/ui-egui/src/grid.rs:157-171]()

## Control Channel

The control channel is a JSON-based communication interface that allows external agents to interact with a running GridCraft instance. It operates over a TCP socket (e.g., `127.0.0.1:7979`) and accepts JSON-line messages. Agents can send commands (e.g., `{"id":1,"method":"engine.execute","params":{"command":"cell.set","params":{"cell":"B2","input":"=SUM(A1:A9)"}}}`) and receive responses.

This mechanism enables programmatic control of GridCraft, making every UI action scriptable [AGENTS.md:44-45](). The `crates/ui-egui/src/control.rs` module handles the control channel protocol.

Sources: [AGENTS.md:44-45]()

## MCP Tools

MCP (Multi-Craft Protocol) tools refer to a set of utilities and a server within the `crates/mcp` crate that provide agent-native interfaces to GridCraft. This includes:

*   **MCP Server:** A server that exposes GridCraft's functionality to external agents, often using the control channel protocol.
*   **Headless Operation:** The ability to run GridCraft logic without a graphical user interface, useful for automation and scripting.
*   **CLI Integration:** The `gridcraft-cli` application can act as an MCP client or expose MCP-like functionality directly [AGENTS.md:47-47]().

The MCP system is designed to make GridCraft fully agent-drivable, meaning any action a user can perform through the UI can also be automated by an external program [README.md:93-94]().

Sources: [AGENTS.md:47-47](), [README.md:93-94]()

## Clean-Room

"Clean-room" refers to the development methodology used for GridCraft, meaning it is a reimplementation of Microsoft Excel without any direct copying or reverse-engineering of Microsoft's proprietary code or assets. Developers are allowed to *observe* Excel's behavior (black-box testing) but must never inspect its internal code or use its copyrighted assets.

This principle is a strict non-negotiable rule for GridCraft development [AGENTS.md:33-35](). It ensures that the codebase is entirely original and free from intellectual property infringement.

Sources: [README.md:13-13](), [AGENTS.md:33-35]()

## Parity

Parity, in the context of GridCraft, refers to the goal of matching the features, behavior, and compatibility of Microsoft Excel. This includes:

*   **Feature Parity:** Implementing the same functions, commands, conditional formatting rules, charting capabilities, etc., as Excel [README.md:81-90]().
*   **File Format Parity:** Ensuring that XLSX files can be round-tripped (read and written) without loss of data or formatting [README.md:84-86]().
*   **Behavioral Parity:** Replicating Excel's exact calculation rules, error handling, and UI interactions.

The `cargo xtask parity` command is used to regenerate `docs/parity.md` from `crates/engine/src/catalog.rs`, which tracks the implementation status of various Excel features [AGENTS.md:53-53]().

Sources: [README.md:81-90](), [README.md:84-86](), [AGENTS.md:53-53]()

## CoW Workbook (Copy-on-Write Workbook)

A CoW (Copy-on-Write) workbook is an optimization strategy used in GridCraft's `crates/model` to make undo/redo operations very efficient. Instead of creating a full copy of the entire workbook for each undo snapshot, only the parts that are modified are copied. Unchanged parts are shared between different versions of the workbook using `Arc` (atomic reference counting).

This approach makes "undo snapshots nearly free" [README.md:91-91](), as it avoids expensive deep copies of large data structures. The `DocState` struct in `crates/engine/src/lib.rs` holds `Arc<Workbook>` instances for the current workbook (`wb`) and saved state (`saved`), facilitating this CoW behavior [crates/engine/src/lib.rs:87-88](), [crates/engine/src/lib.rs:108-108]().

Sources: [README.md:91-91](), [crates/engine/src/lib.rs:87-88](), [crates/engine/src/lib.rs:108-108]()

## AppImage/zsync

**AppImage** is a universal Linux package format that allows applications to run on various distributions without needing to be installed in the traditional sense. An AppImage bundles the application and all its dependencies into a single executable file.

**zsync** is a file transfer program that allows for efficient partial downloads of files. When used with AppImages, `zsync` enables users to download only the changed parts of an updated AppImage, rather than the entire file, saving bandwidth and time.

GridCraft uses AppImage for Linux distribution, and `zsync` is likely employed for efficient updates of these packages. This is part of the multi-platform packaging strategy [7.3. Platform Packaging]().

Sources: [7.3. Platform Packaging]()

## WiX UpgradeCode

The **WiX Toolset** is a set of tools that build Windows installation packages from XML source code.

The **UpgradeCode** is a GUID (Globally Unique Identifier) that uniquely identifies a family of related products or versions of the same product. In WiX, it's used to ensure that when a new version of an application is installed, it correctly upgrades or replaces previous versions, rather than installing side-by-side or causing conflicts. It's a critical component for managing software updates on Windows.

GridCraft uses WiX for its Windows MSI installer [7.3. Platform Packaging](), and the `UpgradeCode` would be a key part of its installer configuration to handle upgrades correctly.

Sources: [7.3. Platform Packaging]()