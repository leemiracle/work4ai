# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [apps/wordcraft/Cargo.toml](apps/wordcraft/Cargo.toml)
- [apps/wordcraft/src/graphics.rs](apps/wordcraft/src/graphics.rs)
- [apps/wordcraft/src/main.rs](apps/wordcraft/src/main.rs)
- [contributors/people.toml](contributors/people.toml)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/layout/src/para.rs](crates/layout/src/para.rs)
- [crates/layout/src/table.rs](crates/layout/src/table.rs)
- [crates/layout/src/tests.rs](crates/layout/src/tests.rs)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/i18n/audit.rs](crates/ui-egui/src/i18n/audit.rs)
- [crates/ui-egui/src/i18n/tests.rs](crates/ui-egui/src/i18n/tests.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/layout-parity.md](docs/layout-parity.md)

</details>



## Purpose and Scope

WordCraft is a clean-room reimplementation of a Microsoft Word-compatible word processing system written entirely in Rust `[README.md:13-20]`. It provides a high-performance document editing and layout engine, exposing multiple frontends including a GPU-accelerated desktop application (`apps/wordcraft`), a WebAssembly browser app (`apps/wordcraft-web`), a command-line interface (`apps/wordcraft-cli`), and an Agent-drivable Model Context Protocol (MCP) server (`crates/mcp`) `[README.md:18-27, Cargo.toml:3]`. 

The architecture is structured as a strict dependency-layered set of Cargo workspace crates (`geom` → `doc` → `fonts/layout` → `render/pdf` → `engine` → `UI`), enforcing clean separation between geometric primitives, document models, layout algorithms, rendering targets, editing command dispatch, and user interfaces `[Cargo.toml:15-26]`.

Sources: `README.md:13-27`, `Cargo.toml:1-27`

---

## Architecture and Crate Layering

The workspace separates responsibilities into distinct crates defined under `crates/` and `apps/` `[Cargo.toml:3]`. Lower-level crates handle fundamental geometry and document data models (`wordcraft-geom`, `wordcraft-doc`) without awareness of UI or rendering. Higher-level crates consume these models to perform typography, layout pagination (`wordcraft-layout`), editing sessions (`wordcraft-engine`), and presentation (`wordcraft-ui-egui`).

```mermaid
graph TD
  subgraph "Natural Language Space: Low-Level Foundations"
    geom["wordcraft-geom\ncrates/geom"]
    doc["wordcraft-doc\ncrates/doc"]
  end

  subgraph "Natural Language Space: Typography and Layout"
    fonts["wordcraft-fonts\ncrates/fonts"]
    proof["wordcraft-proof\ncraft-proof"]
    layout["wordcraft-layout\ncrates/layout"]
  end

  subgraph "Natural Language Space: Rendering and Serialization"
    render["wordcraft-render\ncrates/render"]
    pdf["wordcraft-pdf\ncrates/pdf"]
    docx["wordcraft-docx\ncrates/docx"]
    formats["wordcraft-formats\ncrates/formats"]
  end

  subgraph "Natural Language Space: Core Logic & Interface"
    engine["wordcraft-engine\ncrates/engine"]
    mcp["wordcraft-mcp\ncrates/mcp"]
    ui["wordcraft-ui-egui\ncrates/ui-egui"]
  end

  geom --> doc
  doc --> fonts
  doc --> layout
  fonts --> layout
  proof --> layout
  layout --> render
  layout --> pdf
  doc --> docx
  docx --> formats
  doc --> engine
  layout --> engine
  engine --> ui
  engine --> mcp
```
Sources: `Cargo.toml:13-27`

---

## Frontends and Automation Interfaces

WordCraft shares a common command catalog (`wordcraft-engine`) across all entrypoints, allowing identical editing actions to be driven interactively via the GPU-accelerated desktop UI, headlessly via `apps/wordcraft-cli`, or via automated agent channels using `crates/mcp` and control protocols `[README.md:98-100, Cargo.toml:3]`.

```mermaid
graph TD
  subgraph "Frontends"
    cli["wordcraft-cli\napps/wordcraft-cli"]
    mcp["wordcraft-mcp\ncrates/mcp"]
    desktop["wordcraft\napps/wordcraft"]
    web["wordcraft-web\napps/wordcraft-web"]
  end

  subgraph "Control and Transport"
    control["ControlServer\napps/wordcraft/src/control_server.rs"]
  end

  subgraph "Execution Core"
    engine["wordcraft-engine\ncrates/engine"]
  end

  cli --> engine
  mcp --> control
  control --> desktop
  desktop --> engine
  web --> engine
```
Sources: `Cargo.toml:3`, `README.md:98-100`

---

## Sub-Topics and Child Pages

- [Workspace Layout and Build](#1.1) — Details on Cargo workspace members, shared workspace dependencies, build profiles, MSRV (`1.95`), `.cargo` configuration, and architectural layering constraints enforced by `xtask` `[Cargo.toml:1-78]`
- [Getting Started and Contributing](#1.2) — Instructions for building and running applications, conventions in `AGENTS.md`/`CLAUDE.md`, contributor registry generation, project roadmap, and feature parity tracking `[ROADMAP.md:1-1114, contributors/people.toml:1-190]`

Sources: `Cargo.toml:1-78`, `ROADMAP.md:1-1114`, `contributors/people.toml:1-190`

---

# Page: Workspace Layout and Build

# Workspace Layout and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/wordcraft/Cargo.toml](apps/wordcraft/Cargo.toml)
- [apps/wordcraft/src/graphics.rs](apps/wordcraft/src/graphics.rs)
- [apps/wordcraft/src/main.rs](apps/wordcraft/src/main.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/formats/Cargo.toml](crates/formats/Cargo.toml)
- [crates/layout/Cargo.toml](crates/layout/Cargo.toml)
- [crates/layout/src/contour.rs](crates/layout/src/contour.rs)
- [crates/layout/src/textbox.rs](crates/layout/src/textbox.rs)
- [crates/metafile/Cargo.toml](crates/metafile/Cargo.toml)
- [crates/metafile/src/bytes.rs](crates/metafile/src/bytes.rs)
- [crates/metafile/src/canvas.rs](crates/metafile/src/canvas.rs)
- [crates/metafile/src/dib.rs](crates/metafile/src/dib.rs)
- [crates/metafile/src/emf.rs](crates/metafile/src/emf.rs)
- [crates/metafile/src/geom.rs](crates/metafile/src/geom.rs)
- [crates/metafile/src/lib.rs](crates/metafile/src/lib.rs)
- [crates/metafile/src/place.rs](crates/metafile/src/place.rs)
- [crates/metafile/src/tests.rs](crates/metafile/src/tests.rs)
- [crates/metafile/src/wmf.rs](crates/metafile/src/wmf.rs)
- [crates/pdf/Cargo.toml](crates/pdf/Cargo.toml)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [xtask/src/layers.rs](xtask/src/layers.rs)

</details>



### Purpose and Scope
This document outlines the structural layout of the `wordcraft` Cargo workspace, shared dependency management, build profiles, Minimum Supported Rust Version (MSRV), `.cargo` config conventions, and the architectural dependency layering rules enforced automatically by the `xtask` development task runner.

---

## Cargo Workspace Architecture and Members

The `wordcraft` codebase is structured as a Cargo workspace using resolver version 3 [`Cargo.toml:1-5`](). It contains foundational math and document model crates, pagination and layout engines, file format converters, rendering and export pipelines, editing session logic, MCP tools, the `egui` user interface, and standalone desktop and CLI applications.

The workspace root manifest defines the workspace members, resolver version, and shared package settings [`Cargo.toml:1-12`]().

```mermaid
graph TD
    subgraph WorkspaceRoot ["Cargo.toml"]
        WRoot["workspace resolver = 3"] --> Members["members = [crates/*, apps/*, xtask]"]
    end

    subgraph Crates ["crates/"]
        geom["wordcraft-geom"]
        doc["wordcraft-doc"]
        fonts["wordcraft-fonts"]
        layout["wordcraft-layout"]
        docx["wordcraft-docx"]
        docbin["wordcraft-docbin"]
        formats["wordcraft-formats"]
        render["wordcraft-render"]
        pdf["wordcraft-pdf"]
        proof["wordcraft-proof"]
        engine["wordcraft-engine"]
        mcp["wordcraft-mcp"]
        zotero["wordcraft-zotero"]
        ui["wordcraft-ui-egui"]
        metafile["wordcraft-metafile"]
    end

    subgraph Apps ["apps/"]
        app_main["wordcraft"]
        app_cli["wordcraft-cli"]
    end

    subgraph Tooling ["xtask/"]
        xtask_mod["xtask"]
    end

    Members --> Crates
    Members --> Apps
    Members --> Tooling

    classDef default stroke:#000,fill:#fff,stroke-width:1px;
```
*Figure 1: Workspace topology mapping directory boundaries to workspace crates and applications.*

Sources: `Cargo.toml` [Cargo.toml:1-39]()

The workspace package configuration enforces a unified version (`0.15.0`), edition (`2024`), license (`MIT OR Apache-2.0`), and MSRV (`rust-version = "1.95"`) across all member crates [`Cargo.toml:6-11`](). Internal workspace dependencies are centralized under `[workspace.dependencies]` to guarantee version alignment [`Cargo.toml:13-39`]().

Sources: `Cargo.toml` [Cargo.toml:6-39]()

---

## Dependency Stratification and Layering Enforcement

To prevent architectural degradation, dependency relationships between workspace crates are strictly layered. The layering rules are defined and statically validated by the validation engine in `xtask/src/layers.rs`. Crates are classified into layers ranging from `Layer(0)` (foundational mathematics) up to `Layer(6)` (`egui` UI integration), alongside standalone crates, testkits, and exempt binaries.

```mermaid
graph TD
    subgraph Layer6 ["Layer 6: UI Integration"]
        ui_egui["wordcraft-ui-egui"]
    end

    subgraph Layer5 ["Layer 5: Protocol"]
        mcp["wordcraft-mcp"]
    end

    subgraph Layer4 ["Layer 4: Engine"]
        engine["wordcraft-engine"]
    end

    subgraph Layer3 ["Layer 3: Output & Rendering"]
        render["wordcraft-render"]
        pdf["wordcraft-pdf"]
    end

    subgraph Layer2 ["Layer 2: Layout & Formats"]
        layout["wordcraft-layout"]
        docx["wordcraft-docx"]
        formats["wordcraft-formats"]
    end

    subgraph Layer1 ["Layer 1: Document & Typography"]
        doc["wordcraft-doc"]
        fonts["wordcraft-fonts"]
        proof["wordcraft-proof"]
    end

    subgraph Layer0 ["Layer 0: Foundations"]
        geom["wordcraft-geom"]
    end

    subgraph EnforcementEngine ["xtask/src/layers.rs"]
        check_fn["xtask::layers::check()"]
        violation_enum["xtask::layers::Violation"]
    end

    ui_egui --> mcp
    mcp --> engine
    engine --> render
    engine --> pdf
    render --> layout
    pdf --> layout
    layout --> doc
    layout --> fonts
    layout --> proof
    doc --> geom
    fonts --> geom

    check_fn -.-> violation_enum

    classDef default stroke:#000,fill:#fff,stroke-width:1px;
```
*Figure 2: Crate layer graph and validation pathways enforced by `xtask::layers`.*

Sources: `xtask/src/layers.rs` [xtask/src/layers.rs:1-54]()

---

## Build Profiles, Compiler Lints, and MSRV

### Build Profiles
The workspace optimizes compilation speeds and runtime performance through custom profile configurations [`Cargo.toml:118-131`]():
- **Development (`[profile.dev]`)**: Sets `opt-level = 1` and `debug = "line-tables-only"`, while enabling `opt-level = 2` and `debug = false` specifically for external dependencies (`[profile.dev.package."*"]`) to maintain responsive evaluation loops [`Cargo.toml:118-124`]().
- **Release (`[profile.release]`)**: Configures `opt-level = 3`, `lto = "thin"`, `codegen-units = 16`, and strips debug info (`debug = 0`) for production builds [`Cargo.toml:126-130`]().

Sources: `Cargo.toml` [Cargo.toml:118-130]()

### Compiler and Clippy Lints
Global workspace lints enforce code safety and hygiene [`Cargo.toml:104-113`]():
- `unsafe_code = "forbid"` strictly prohibits unsafe blocks across all member crates [`Cargo.toml:104-105`]().
- Clippy lints deny cognitive complexity, wildcard imports, and too many arguments, while warning on debugging macros (`dbg_macro = "warn"`) and unresolved placeholders (`todo = "warn"`) [`Cargo.toml:107-112`]().

Sources: `Cargo.toml` [Cargo.toml:104-113]()

### Minimum Supported Rust Version (MSRV)
The MSRV is pinned to `1.95` via `rust-version = "1.95"` under `[workspace.package]` [`Cargo.toml:10`](), aligning with the `edition = "2024"` configuration [`Cargo.toml:8`]().

Sources: `Cargo.toml` [Cargo.toml:6-11]()

---

## Platform Builds and Packaging Integration

Platform-specific packaging scripts and graphics configurations integrate with Cargo to generate native binaries, configure window states, and manage rendering backends.

### Desktop Applications and Graphics Initialization
Desktop applications like `wordcraft` (`apps/wordcraft/src/main.rs`) configure platform-specific window behaviors, control servers, file dialog launchers, and graphics initialization. Graphics backends are configured in `apps/wordcraft/src/graphics.rs` to select appropriate `wgpu` backends and handle platform quirks (such as Intel Mac indirect validation skips and DirectX 12 compiler selection) [`apps/wordcraft/src/graphics.rs:1-128`]().

Sources: `apps/wordcraft/src/main.rs` [apps/wordcraft/src/main.rs:1-127](), `apps/wordcraft/src/graphics.rs` [apps/wordcraft/src/graphics.rs:1-128]()

---

# Page: Getting Started and Contributing

# Getting Started and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [clippy.toml](clippy.toml)
- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/ui-egui/build.rs](crates/ui-egui/build.rs)
- [crates/ui-egui/src/credits.rs](crates/ui-egui/src/credits.rs)
- [docs/contributors.md](docs/contributors.md)
- [docs/parity-checklist.md](docs/parity-checklist.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



## Purpose and Scope
This page covers the operational workflows for building, running, and developing WordCraft. It details the developer conventions established in `AGENTS.md` and `CLAUDE.md`, the static credit generation pipeline that bakes contributor statistics and opted-in names into the binary via build scripts, and the feature parity documentation framework (`docs/target-app-parity.md` and `docs/parity-checklist.md`) driven by command catalogs [AGENTS.md:1-57, crates/ui-egui/build.rs:1-10, docs/target-app-parity.md:1-18]().

---

## Building and Running the Application
WordCraft is a Cargo workspace containing multiple library crates, CLI tools, and UI applications [AGENTS.md:31-42](). Developers can run the primary egui-based desktop application with a sample document and a control channel using Cargo [AGENTS.md:56-56]():

```sh
cargo run --release -p wordcraft -- --sample --control 7981
```

The application exposes a JSON-lines control protocol over TCP (default `127.0.0.1:7981`) [AGENTS.md:56-56](). Clients can execute commands or query state programmatically:

```json
{"id":1,"method":"engine.execute","params":{"command":"text.insert","params":{"text":"Hello"}}}
{"id":2,"method":"ui.screenshot","params":{"path":"/tmp/shot.png"}}
```

The `wordcraft-cli` binary supports headless document conversion, automated command scripting, and parity reports [AGENTS.md:31-42]().

```mermaid
graph TD
    sub5["User / Agent Space"] -->|JSON Lines TCP| sub6["apps/wordcraft-cli"]
    sub5 -->|CLI Args| sub6
    sub6 -->|Dispatches| sub7["crates/engine"]
    sub7 -->|Session State| sub8["crates/layout"]
    sub8 -->|Display Lists| sub9["crates/render"]
    
    style sub6 fill:none,stroke:#000,stroke-width:1px
    style sub7 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1.1: Build, CLI, and Execution Data Flow mapping command execution from automation interfaces to core engine layers.*

Sources: [AGENTS.md:31-56]()

---

## Agent and Developer Conventions (`AGENTS.md` / `CLAUDE.md`)
Development on WordCraft follows strict architectural and safety rules defined in `AGENTS.md` and `CLAUDE.md` [AGENTS.md:1-57, CLAUDE.md:1-57]().

### Never Crash
A word processor must never lose user data due to panics [AGENTS.md:9-17](). 
- **No Panics:** Production code forbids `unwrap()`, `expect()`, `panic!()`, `unreachable!()`, `todo!()`, and `unimplemented!()` via `#![deny(clippy::unwrap_used, ...)]` [AGENTS.md:11-16](). Unsafe code is forbidden (`#![forbid(unsafe_code)]`) [AGENTS.md:11]().
- **Error Propagation:** All errors return via `Result<T, E>` [AGENTS.md:12]().
- **Hostile Inputs:** Input-derived numbers from files, CLI commands, or MCP protocols are treated as hostile, using bounds checking (`get()` instead of indexing), checked arithmetic, and clamped allocations [AGENTS.md:13]().
- **Safety Net:** `Session::run` intercepts any runaway panic, translates it into an `Err`, and restores document session state [AGENTS.md:14]().

### Asset Rules
No proprietary Microsoft, Adobe, Avid, or Autodesk assets (icons, fonts, themes, cursors) may be copied or referenced [AGENTS.md:18-25](). All assets must be original, public domain, or openly licensed [AGENTS.md:21](). Every asset file requires a corresponding entry in `ATTRIBUTION.md`, validated automatically by `cargo xtask assets` [AGENTS.md:22]().

### Clean Room Implementation
File formats (OOXML ECMA-376 / ISO 29500, RTF, ODF 1.3) are implemented strictly from public specifications without decompiling or referencing proprietary source code or copyleft implementations [AGENTS.md:26-30]().

Sources: [AGENTS.md:1-57](), [CLAUDE.md:1-57]()

---

## Contributor Registry and Credits Generation
WordCraft compiles contributor metrics and localized names directly into binaries via build scripts, avoiding runtime disk or network lookups [crates/ui-egui/build.rs:1-37, crates/ui-egui/src/credits.rs:1-5]().

### Data Sources
1. `contributors/contributors.json`: Commit statistics, PR counts, line deltas, and AI model co-authorship metadata [crates/ui-egui/build.rs:21-26]().
2. `contributors/people.toml`: Opt-in self-service name mappings where contributors record their preferred display names [crates/ui-egui/build.rs:27-28]().

### Build-Time Processing
During compilation of `crates/ui-egui`, `crates/ui-egui/build.rs` reads `contributors.json` and `people.toml`, merging verified contributor records (`people_entry = true`) and generating static Rust source code written to `OUT_DIR/credits.rs` [crates/ui-egui/build.rs:1-37, crates/ui-egui/build.rs:149-149]().

```mermaid
graph TD
    sub10["contributors/contributors.json"] -->|Parsed by| sub12["crates/ui-egui/build.rs"]
    sub11["contributors/people.toml"] -->|Verified & Merged by| sub12
    sub12 -->|Generates Rust Static Tables| sub13["OUT_DIR/credits.rs"]
    sub13 -->|Included into| sub14["crates/ui-egui/src/credits.rs"]
    sub14 -->|Rendered in UI by| sub15["Dialog::About"]
    
    style sub12 fill:none,stroke:#000,stroke-width:1px
    style sub14 fill:none,stroke:#000,stroke-width:1px
    style sub15 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1.2: Contributor Credits Generation Pipeline mapping JSON/TOML sources to static Rust structs consumed by the About dialog.*

### Data Structures and Sorting
The generated structs are consumed in `crates/ui-egui/src/credits.rs` [crates/ui-egui/src/credits.rs:36-37](). The `Contributor` and `Model` structs represent credit lines and AI participation [crates/ui-egui/src/credits.rs:10-34](). Sorting utilities support keys such as `SortKey::Name`, `SortKey::Prs`, `SortKey::Commits`, and `SortKey::LinesAdded`, handling alphabetical sorting and case-insensitive username normalization [crates/ui-egui/src/credits.rs:60-176]().

Sources: [crates/ui-egui/build.rs:1-37](), [crates/ui-egui/src/credits.rs:1-206]()

---

## Roadmap and Parity Documentation
WordCraft tracks its feature completeness against Microsoft Word through automated parity tasks [AGENTS.md:45, docs/target-app-parity.md:1-18](). 

- **Catalog Definition:** `crates/engine/src/catalog.rs` enumerates Word ribbon tabs, groups, and features alongside their corresponding WordCraft command identifiers [crates/engine/src/catalog.rs:1-10]().
- **Parity Generation:** Running `cargo xtask parity` (`wordcraft-cli parity --markdown`) compares registered command handlers against the catalog and outputs `docs/parity-checklist.md` [docs/parity-checklist.md:1-5]().
- **Parity Floor:** CI workflows enforce an automated parity floor test ensuring that implementation coverage only increases over time [AGENTS.md:45]().

Sources: [AGENTS.md:45](), [docs/target-app-parity.md:1-18](), [docs/parity-checklist.md:1-5](), [crates/engine/src/catalog.rs:1-10]()

---

# Page: Document Model and Core Data Structures

# Document Model and Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/block.rs](crates/doc/src/block.rs)
- [crates/doc/src/compare.rs](crates/doc/src/compare.rs)
- [crates/doc/src/document.rs](crates/doc/src/document.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/parts.rs](crates/doc/src/parts.rs)
- [crates/doc/src/position.rs](crates/doc/src/position.rs)
- [crates/doc/src/settings.rs](crates/doc/src/settings.rs)
- [crates/doc/src/text_walk.rs](crates/doc/src/text_walk.rs)
- [crates/engine/src/cmd/format.rs](crates/engine/src/cmd/format.rs)
- [crates/engine/src/cmd/review.rs](crates/engine/src/cmd/review.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)
- [crates/engine/src/cmd/tools.rs](crates/engine/src/cmd/tools.rs)
- [docs/typing-parity.md](docs/typing-parity.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the `wordcraft-doc` crate, which defines the core document model, data structures, and in-memory representation for WordCraft. It covers documents, stories, blocks, paragraphs, runs, inline objects, style sheets, numbering definitions, math models, and section properties.

As a parent page, this section outlines how these components relate to each other and interact within the larger engine and layout pipelines. For deep technical details, refer to the child pages:
- [Blocks, Paragraphs and Runs](#2.1) — Block/Paragraph/Run model, inline objects, fields, revisions, paths and positions addressing, editing primitives in `doc/edit.rs`.
- [Styles, Numbering and Sections](#2.2) — Style sheets and resolution, list numbering definitions, section properties and page setup, char/para/table property structs.
- [Math, Equations and Geometry Primitives](#2.3) — OMML/linear/LaTeX math models in `doc`, equation editing commands, math layout, and the `wordcraft-geom` picture/pixel primitives.

Sources: `crates/doc/src/lib.rs:1-12`

---

## Document and Story Architecture

At the heart of the document model is the `Document` structure (`[crates/doc/src/lib.rs:93-130]()`), which manages both primary text content and secondary content containers known as stories and parts. A document contains a main narrative story (`body`) alongside secondary stories (`parts`), which include headers, footers, footnotes, endnotes, comments, and text boxes (`[crates/doc/src/parts.rs:26-36]()`).

Stories consist of a vector of `Block` elements (`[crates/doc/src/block.rs:3-10]()`). The `Block` type is an enumeration supporting paragraphs (`Block::Para`) and tables (`Block::Table`), where each table cell contains its own nested block list. To make operations like undo/redo snapshots and handing frozen copies to the renderer extremely cheap, blocks are wrapped in `Arc` references. Edits utilize copy-on-write semantics via `Arc::make_mut` to duplicate only the modified blocks (`[crates/doc/src/lib.rs:3-7]()`).

```mermaid
graph TD
    Document["Document"] --> Body["body: Blocks"]
    Document --> Parts["parts: BTreeMap<u32, Part>"]
    Document --> Styles["styles: StyleSheet"]
    Document --> Numbering["numbering: Numbering"]
    Body --> BlockEnum["Block::Para(Paragraph) or Block::Table(Table)"]
    BlockEnum --> TableStruct["Table -> rows: Vec<Row>"]
    TableStruct --> CellStruct["Cell -> blocks: Blocks"]

    subgraph CodeEntitySpace ["Code Entity Mapping"]
    Document
    Body
    Parts
    Styles
    Numbering
    BlockEnum
    TableStruct
    CellStruct
    end
```
*Figure 1: Natural Language to Code Entity Mapping for Document and Story Architecture.*

Sources: `crates/doc/src/lib.rs:3-7`, `crates/doc/src/lib.rs:93-130`, `crates/doc/src/block.rs:3-10`, `crates/doc/src/parts.rs:26-36`

---

## Blocks, Paragraphs, and Runs

Paragraphs represent sequences of text accompanied by formatting `runs`, paragraph properties, and inline objects (`[crates/doc/src/lib.rs:61]()`). Each paragraph owns a single `String` containing its text, while formatting runs divide this text string into contiguous spans that share a `CharProps` style configuration. 

Special elements such as images, shapes, fields, bookmarks, and comments are embedded directly into the text stream using the Unicode object replacement character (`\u{FFFC}`), which maps to an `InlineObject` entry. Addressing positions across these nested structures uses `Pos` objects containing a `StoryRef`, a hierarchical `Path` vector, and a character byte offset (`[crates/doc/src/lib.rs:9-10]`, `[crates/doc/src/lib.rs:85]()`).

For comprehensive details on block layout models, inline elements, revisions, and position addressing, see [Blocks, Paragraphs and Runs](#2.1).

Sources: `crates/doc/src/lib.rs:9-10`, `crates/doc/src/lib.rs:61`, `crates/doc/src/lib.rs:85`

---

## Styles, Numbering, and Sections

Formatting and structural layout are governed by three core subsystems within `wordcraft-doc`:
1. **Styles**: The `StyleSheet` struct maintains paragraph, character, table, and numbering styles (`[crates/doc/src/lib.rs:64]()`). Formatting is resolved dynamically through inheritance chains (`based_on`) cascading down from document defaults to direct formatting.
2. **Numbering**: The `Numbering` structure defines abstract numbering schemes and concrete instances across multiple levels to handle bullets, legal outlines, and numbered lists (`[crates/doc/src/lib.rs:60]()`).
3. **Sections**: Document pagination, page setup, header/footer assignments, and column geometries are controlled via `SectionProps` (`[crates/doc/src/lib.rs:63]()`).

```mermaid
graph TD
    StyleSheet["StyleSheet"] --> Style["Style (kind, based_on, para, chr)"]
    Numbering["Numbering"] --> AbstractNum["AbstractNum / Num instances"]
    SectionProps["SectionProps"] --> PageGeometry["Margins, Columns, Header/Footer Refs"]

    subgraph CodeEntitySpace ["Code Entity Mapping"]
    StyleSheet
    Style
    Numbering
    AbstractNum
    SectionProps
    PageGeometry
    end
```
*Figure 2: Natural Language to Code Entity Mapping for Styles, Numbering, and Sections.*

For comprehensive details on style resolution algorithms, numbering overrides, and page geometry setups, see [Styles, Numbering and Sections](#2.2).

Sources: `crates/doc/src/lib.rs:60-64`, `crates/doc/src/styles.rs:1-3`, `crates/doc/src/numbering.rs:1-3`, `crates/doc/src/section.rs:1-3`

---

## Math, Equations, and Geometry Primitives

Mathematical content and vector geometry primitives are modeled directly within the document tree and layout modules (`[crates/doc/src/lib.rs:25-39]()`):
- **Math Models**: OMML, linear math representations, and LaTeX structures allow complex mathematical typesetting and equation editing commands (`[crates/doc/src/math.rs:1-3]`, `[crates/doc/src/math_edit.rs:1-3]`).
- **Geometry Primitives**: The `wordcraft-geom` crate handles low-level picture, coordinate spaces, and pixel primitives consumed by renderers and layout engines.

For comprehensive details on equation trees, math layout algorithms, and geometry definitions, see [Math, Equations and Geometry Primitives](#2.3).

Sources: `crates/doc/src/lib.rs:25-39`, `crates/doc/src/math.rs:1-3`, `crates/doc/src/math_edit.rs:1-3`

---

# Page: Blocks, Paragraphs and Runs

# Blocks, Paragraphs and Runs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/control.rs](crates/doc/src/control.rs)
- [crates/doc/src/edit.rs](crates/doc/src/edit.rs)
- [crates/doc/src/edit/tests.rs](crates/doc/src/edit/tests.rs)
- [crates/doc/src/math_edit.rs](crates/doc/src/math_edit.rs)
- [crates/doc/src/math_latex.rs](crates/doc/src/math_latex.rs)
- [crates/doc/src/para.rs](crates/doc/src/para.rs)
- [crates/doc/src/para/float.rs](crates/doc/src/para/float.rs)
- [crates/doc/src/para/inline_kinds.rs](crates/doc/src/para/inline_kinds.rs)
- [crates/doc/src/para/inline_object.rs](crates/doc/src/para/inline_object.rs)
- [crates/doc/src/para/run.rs](crates/doc/src/para/run.rs)
- [crates/doc/src/tests.rs](crates/doc/src/tests.rs)
- [crates/docx/src/read/chunk.rs](crates/docx/src/read/chunk.rs)
- [crates/docx/src/read/story.rs](crates/docx/src/read/story.rs)
- [crates/docx/src/write/story.rs](crates/docx/src/write/story.rs)
- [crates/docx/tests/it/alt_chunks.rs](crates/docx/tests/it/alt_chunks.rs)
- [crates/engine/src/cmd/controls.rs](crates/engine/src/cmd/controls.rs)
- [crates/engine/src/cmd/protect.rs](crates/engine/src/cmd/protect.rs)
- [crates/engine/src/cmd/protect/tests.rs](crates/engine/src/cmd/protect/tests.rs)

</details>



The purpose of this page is to detail the core text and structural representation of documents within WordCraft's document model (`wordcraft-doc`). It covers the hierarchical nesting of content blocks, text paragraphs, formatting runs, inline objects, fields, tracked revisions, spatial addressing via paths and positions, and the range-editing primitives implemented in `doc/edit.rs`.

---

## 1. The Block, Paragraph, and Run Hierarchy

At the foundational level, a document story is composed of a sequence of structural containers known as blocks (`Block`). Blocks are wrapped in reference-counted smart pointers (`Arc<Block>`) to allow cheap cloning for undo snapshots and concurrent access by layout and rendering engines, utilizing copy-on-write semantics via `Arc::make_mut` during edits [crates/doc/src/lib.rs:7-8]().

```
Document Model Hierarchy (Natural Language Space to Code Entity Space)
```
```mermaid
graph TD
    Document["Document Model [crates/doc/lib.rs]"] --> Stories["Stories [StoryRef::Body / Part]"]
    Stories --> Blocks["Blocks vector [Blocks / Arc<Block>]"]
    Blocks -->|Block::Para| Paragraph["Paragraph [crates/doc/para.rs]"]
    Blocks -->|Block::Table| Table["Table [crates/doc/table.rs]"]
    Paragraph --> Text["Text String (UTF-8)"]
    Paragraph --> Runs["Runs [Vec<Run>]"]
    Paragraph --> ParaProps["ParaProps [crates/doc/props.rs]"]
    Runs --> Run["Run [len, CharProps]"]
    Paragraph --> InlineObjects["Inline Objects [InlineObject at U+FFFC]"]

    style Document fill:none,stroke:#000,stroke-width:1px
    style Paragraph fill:none,stroke:#000,stroke-width:1px
    style Run fill:none,stroke:#000,stroke-width:1px
```
Sources: `[crates/doc/src/lib.rs:48-76]`, `[crates/doc/src/para.rs:38-44]`, `[crates/doc/src/para.rs:215-224]`

A `Block` can be either a paragraph (`Block::Para`) or a table (`Block::Table`) [crates/doc/src/lib.rs:48-55](). Tables contain nested rows and cells, where each cell houses its own independent sequence of blocks.

A `Paragraph` (`Paragraph`) manages its payload through a single contiguous `String` of UTF-8 text alongside a collection of formatting runs (`Vec<Run>`) [crates/doc/src/para.rs:215-221](). A `Run` defines a span of text of a given byte `len` that shares uniform character properties (`CharProps`) [crates/doc/src/para.rs:38-44](). The sum of all run byte lengths equals the byte length of the paragraph's text string.

Sources: `[crates/doc/src/lib.rs:48-76]`, `[crates/doc/src/para.rs:38-44]`, `[crates/doc/src/para.rs:215-224]`

---

## 2. Inline Objects and Special Characters

Inline objects (`InlineObject`) are embedded directly into paragraph text streams via the Unicode Object Replacement Character sentinel, `OBJ` (`\u{FFFC}`) [crates/doc/src/para.rs:1-7](). The $k$-th occurrence of `U+FFFC` in a paragraph text string corresponds to the $k$-th object within the paragraph's object registry. In addition to objects, special control characters such as tabs (`\t`), manual line breaks (`\n`), page breaks (`U+000C`), and column breaks (`U+000E`) are embedded directly in the text stream [crates/doc/src/para.rs:1-7]().

```
Inline Object Architecture and Registry Mapping
```
```mermaid
graph LR
    TextStream["Paragraph.text (UTF-8 with U+FFFC)"] -->|Index k| Marker["U+FFFC (OBJ)"]
    Marker --> Registry["Paragraph.objects[k]"]
    Registry --> Image["InlineObject::Image"]
    Registry --> Shape["InlineObject::Shape"]
    Registry --> Field["InlineObject::Field"]
    Registry --> NoteRef["InlineObject::NoteRef"]
    Registry --> Bookmarks["BookmarkStart / End"]
    Registry --> Comments["CommentStart / End"]
    Registry --> Equation["InlineObject::Equation"]

    style TextStream fill:none,stroke:#000,stroke-width:1px
    style Registry fill:none,stroke:#000,stroke-width:1px
```
Sources: `[crates/doc/src/para.rs:1-7]`, `[crates/doc/src/para.rs:23-25]`

The `InlineObject` enum models various embedded elements:
* **`Image`**: References media keys with explicit display dimensions, float wrapping models, and cropping parameters [crates/doc/src/para.rs:23-25]().
* **`Shape`**: Vector geometry containers supporting fills, strokes, and text box content linking [crates/doc/src/para.rs:23-25]().
* **`Field`**: Dynamic text generators holding instruction codes and cached evaluation results [crates/doc/src/para.rs:23-25]().
* **`NoteRef`**: Anchors for footnotes and endnotes pointing to secondary part stories [crates/doc/src/para.rs:22-22]().
* **`BookmarkStart` / `BookmarkEnd`** and **`CommentStart` / `CommentEnd`**: Zero-width span markers that delimit document regions for hyperlinking and review comments [crates/doc/src/para.rs:23-25]().
* **`Equation`**: Linear-formatted mathematical expressions [crates/doc/src/para.rs:23-25]().

Sources: `[crates/doc/src/para.rs:1-7]`, `[crates/doc/src/para.rs:21-25]`

---

## 3. Fields and Dynamic Content

Fields represent dynamic insertion zones inside the document stream. Encapsulated as `InlineObject::Field`, they separate the raw calculation rule (`instr`) from the cached string presentation (`result`) [crates/docx/src/read/story.rs:67-84]().

```
Field Evaluation and Display Data Flow
```
```mermaid
sequenceDiagram
    participant Engine as "Engine Command [crates/engine]"
    participant Doc as "Document Model [crates/doc]"
    participant Field as "InlineObject::Field"

    Engine->>Doc: Request field update (e.g., PAGE / TOC)
    Doc->>Field: Evaluate instr ("PAGE", "NUMPAGES", "XE", etc.)
    Field-->>Field: Update cached result string
    Field-->>Doc: Rendered display text
    Doc-->>Engine: Synchronized document state
```
Sources: `[crates/docx/src/read/story.rs:67-84]`, `[crates/doc/src/para.rs:23-25]`

Common field categories include pagination counters (`PAGE`, `NUMPAGES`), reference lists (`TOC`, `BIBLIOGRAPHY`), and index markers (`XE`, `TA`). Fields may be flagged as `locked` or `dirty` (indicating stale cache results requiring refresh upon open) [crates/docx/src/read/story.rs:67-84]().

Sources: `[crates/docx/src/read/story.rs:67-84]`, `[crates/doc/src/para.rs:23-25]`

---

## 4. Track Changes and Revisions

WordCraft tracks edits via revision tracking structures marking additions, deletions, or formatting modifications at both the block and character run granularities [crates/doc/src/lib.rs:135](). Revisions store metadata such as author identifiers and timestamps. Character-level revisions map change tokens to run ranges, allowing renderers and layout engines to visually decorate insertions (e.g., underlining) and deletions (e.g., strikethrough).

Sources: `[crates/doc/src/lib.rs:183-199]`

---

## 5. Paths, Positions, and Addressing

Precise spatial and structural addressing within a document utilizes the `Path` and `Pos` types [crates/doc/src/lib.rs:89-135]().

* **`StoryRef`**: Identifies whether a position resides in the primary document body (`StoryRef::Body`) or an auxiliary part story (`StoryRef::Part(u32)` such as headers, footers, or text boxes) [crates/doc/src/lib.rs:78-85]().
* **`Path`**: Encapsulates a `Vec<u32>` of hierarchical indices. Top-level blocks use single-element vectors (`[block_index]`). Nested structures (such as table cells) extend the vector with additional indices representing table block, row, column, and inner block hierarchies [crates/doc/src/lib.rs:89-124](). Lexicographic ordering of `Path` vectors guarantees strict document-order traversal.
* **`Pos`**: Combines a `StoryRef`, a `Path`, and a byte offset (`off`) into a paragraph [crates/doc/src/lib.rs:133-135]().

```
Document Addressing via StoryRef, Path, and Pos
```
```mermaid
graph TD
    Pos["Pos [story, path, off]"] --> Story["StoryRef [Body / Part(id)]"]
    Pos --> Path["Path [Vec<u32>]"]
    Pos --> Offset["off (Byte Offset)"]
    Path --> TopLevel["Top-Level Block: [block_idx]"]
    Path --> Nested["Table Cell: [table_idx, row_idx, cell_idx, block_idx]"]

    style Pos fill:none,stroke:#000,stroke-width:1px
    style Path fill:none,stroke:#000,stroke-width:1px
```
Sources: `[crates/doc/src/lib.rs:78-140]`

These addressing primitives are consumed across layout and hit-testing routines to map mouse coordinates directly back to concrete document offsets and to govern cursor placement and selection bounding boxes [crates/doc/src/lib.rs:78-135]().

Sources: `[crates/doc/src/lib.rs:78-140]`

---

## 6. Editing Primitives in `doc/edit.rs`

Range editing and manipulation primitives are implemented centrally in `crates/doc/src/edit.rs`. This module provides robust operations over `Document` instances:

* **`Fragment`**: Represents a copied snippet of a document containing a vector of blocks (`Vec<Block>`) and associated text box parts (`BTreeMap<u32, Part>`) [crates/doc/src/edit.rs:15-23](). Fragments support plain text export, clipboard formatting, equation detection (`has_equation`, `sole_equation`), and spike/clipboard appending (`append_piece`) [crates/doc/src/edit.rs:25-121]().
* **`split_paragraph`**: Splits a paragraph at a given byte offset `off`, creating a new subsequent paragraph and adjusting runs and inline object indices [crates/doc/src/edit.rs:30-38]().
* **`delete_range`**: Removes content between two `Pos` coordinates across paragraphs and nested table boundaries, automatically cleaning up empty blocks and balancing markup structures [crates/doc/src/edit.rs:40-70]().
* **`format_range`**: Applies character or paragraph formatting modifications uniformly across arbitrary selection spans [crates/doc/src/edit.rs:96-106]().
* **`copy_range` & `insert_fragment`**: Copy document subtrees into a `Fragment` and re-inject fragments into target document positions with identifier renumbering for embedded parts [crates/doc/src/edit.rs:108-119]().

Sources: `[crates/doc/src/edit.rs:1-159]`

---

# Page: Styles, Numbering and Sections

# Styles, Numbering and Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/numbering.rs](crates/doc/src/numbering.rs)
- [crates/doc/src/props.rs](crates/doc/src/props.rs)
- [crates/doc/src/props/char_props.rs](crates/doc/src/props/char_props.rs)
- [crates/doc/src/props/color.rs](crates/doc/src/props/color.rs)
- [crates/doc/src/props/para_props.rs](crates/doc/src/props/para_props.rs)
- [crates/doc/src/props/table_props.rs](crates/doc/src/props/table_props.rs)
- [crates/doc/src/resolve.rs](crates/doc/src/resolve.rs)
- [crates/doc/src/section.rs](crates/doc/src/section.rs)
- [crates/doc/src/styles.rs](crates/doc/src/styles.rs)
- [crates/docbin/src/list.rs](crates/docbin/src/list.rs)
- [crates/docx/src/read/props.rs](crates/docx/src/read/props.rs)
- [crates/docx/src/write/props.rs](crates/docx/src/write/props.rs)
- [crates/docx/tests/it/run_props.rs](crates/docx/tests/it/run_props.rs)
- [crates/engine/src/cmd/lists.rs](crates/engine/src/cmd/lists.rs)

</details>



This leaf page details the implementation of style sheets and hierarchical resolution, abstract list numbering definitions, and section properties with page setup structures inside the `wordcraft-doc` crate (`crates/doc/src/styles.rs`, `crates/doc/src/numbering.rs`, `crates/doc/src/section.rs`, `crates/doc/src/props/`).

---

## 1. Style Sheets and Resolution Architecture

Word processors rely on layered formatting hierarchies where properties cascade from document defaults through a style inheritance chain (`based_on`) down to direct formatting on text runs and paragraphs. 

The core style structures are defined in `crates/doc/src/styles.rs`. The global style container is `StyleSheet`, which aggregates document-wide default character properties, default paragraph properties, and a collection of `Style` items `[crates/doc/src/styles.rs:23-55]()`. 

```mermaid
graph TD
    A["StyleSheet"] --> B["default_chr: CharProps"]
    A --> C["default_para: ParaProps"]
    A --> D["styles: Vec<Style>"]
    D --> E["Style (Normal)"]
    D --> F["Style (Heading1)"]
    F -->|based_on| E
```
Sources: `crates/doc/src/styles.rs:23-55`

Each `Style` contains metadata such as its stable `id`, display `name`, `kind` (`StyleKind`), inheritance pointer (`based_on`), next-paragraph style (`next`), and linked style references `[crates/doc/src/styles.rs:23-55]()`. Style kinds are categorized via `StyleKind`:
* `Paragraph`
* `Character`
* `Table`
* `Numbering`
`[crates/doc/src/styles.rs:13-22]()`

Concrete styling values are produced by `crates/doc/src/resolve.rs` via `ResolvedChar` and `ResolvedPara` structs `[crates/doc/src/resolve.rs:18-154]()`. Resolution walks the style chain via `StyleSheet::chain()`, accumulating character properties, paragraph spacing, and resolving tab stops or overrides `[crates/doc/src/styles.rs:133-135]()`.

```mermaid
graph TD
    DocDefaults["StyleSheet Defaults"] --> Chain["StyleSheet::chain()"]
    Chain --> StyleMerge["Property Accumulation & Tab Merging"]
    StyleMerge --> Resolved["ResolvedChar / ResolvedPara"]
```
Sources: `crates/doc/src/styles.rs:133-135`, `crates/doc/src/resolve.rs:18-154`

---

## 2. List Numbering Definitions and Counter State

List numbering in WordCraft separates abstract list structures from list instances, supporting up to nine levels per abstract list.

Abstract numbering definitions and numbering instances are implemented in `crates/doc/src/numbering.rs`. The root `Numbering` struct contains a vector of `AbstractNum` entries and concrete `Num` instances `[crates/doc/src/numbering.rs:107-110]()`.

* **`AbstractNum`**: Defines the template for a numbering scheme, consisting of an `id`, optional `name`, and a vector of up to 9 `Level` definitions `[crates/doc/src/numbering.rs:75-90]()`.
* **`Level`**: Specifies formatting per level, including `start` index, `NumFormat`, label text templates (e.g., `%1.`), text `align`, `indent`, hanging indent, `LevelSuffix`, and linked paragraph `style` `[crates/doc/src/numbering.rs:23-51]()`.
* **`Num`**: References an `abstract_id` and contains per-level start overrides `[crates/doc/src/numbering.rs:92-103]()`.

```mermaid
graph TD
    NumberingStruct["Numbering"] --> Abstracts["abstracts: Vec<AbstractNum>"]
    NumberingStruct --> Nums["nums: Vec<Num>"]
    Abstracts --> AbsNum["AbstractNum"]
    AbsNum --> Levels["levels: Vec<Level> (9 levels)"]
    Levels --> LvlProps["Level (format, text, indent, hanging)"]
    Nums --> NumInst["Num (abstract_id, start_overrides)"]
```
Sources: `crates/doc/src/numbering.rs:75-110`

Built-in galleries are handled by `ListKind`, which maps gallery types (`Bullet`, `Numbered`, `Outline`, `Legal`, etc.) into 9-level configurations via `levels_for()` `[crates/doc/src/numbering.rs:113-184]()`.

Sources: `crates/doc/src/numbering.rs:113-184`

---

## 3. Section Properties and Page Setup

Section properties divide a document into regions with distinct page layouts, column counts, headers, footers, and page numbering rules.

Section definitions reside in `crates/doc/src/section.rs`. Key data components include:
* **`SectionStart`**: Determines section break flow behaviors (`NextPage`, `Continuous`, `EvenPage`, `OddPage`, `NextColumn`) `[crates/doc/src/section.rs:36-45]()`.
* **`NumFormat`**: Encodes page and list numbering schemes such as `Decimal`, `UpperRoman`, `LowerRoman`, `UpperLetter`, `LowerLetter`, `Ordinal`, and `Bullet` `[crates/doc/src/section.rs:50-116]()`.
* **`PageVAlign`**: Controls vertical alignment of content across pages (`Top`, `Center`, `Justify`, `Bottom`) `[crates/doc/src/section.rs:10-21]()`.

```mermaid
graph TD
    SectionProps["SectionProps"] --> Start["SectionStart (NextPage, Continuous...)"]
    SectionProps --> NumFmt["NumFormat (Decimal, Roman...)"]
    SectionProps --> VAlign["PageVAlign (Top, Center, Justify, Bottom)"]
    NumFmt --> FormatFuncs["Formatting Utilities: roman(), letters(), cardinal_text()"]
```
Sources: `crates/doc/src/section.rs:10-116`

The `NumFormat` implementation provides formatting functions for converting numeric indices to strings across document layouts and pagination routines `[crates/doc/src/section.rs:118-207]()`.

Sources: `crates/doc/src/section.rs:118-207`

---

## 4. Property Structs: Characters, Paragraphs, and Tables

Formatting properties for runs, paragraphs, and tables are defined as modular structs in `crates/doc/src/props/`, where fields use `Option<T>` types to denote inheritance from style sheets or document defaults [crates/doc/src/props:1-5]().

* **`CharProps`**: Handles inline text attributes including fonts (`font`, `font_ea`, `font_cs`), font sizing (`size`, `size_cs`), style toggles (`bold`, `italic`, `strike`, `caps`, `small_caps`, `hidden`), text color (`color`), underlining (`underline`, `underline_color`), and shading (`shading`) [crates/docx/src/write/props.rs:25-134]().
* **`ParaProps`**: Manages paragraph geometry and layout behavior, including alignment (`align`), line spacing (`LineSpacing`), indentation, list references (`NumRef`), and paragraph borders (`Borders`) [crates/doc/src/props/para_props.rs:5-217]().
* **`TableProps` & `CellProps`**: Specifies table-level attributes such as preferred width (`width`, `width_pct`), table alignment, cell margins, and structural attributes like floating table coordinates (`TableFloat`) and conditional table look options (`TableLook`) [crates/doc/src/props/table_props.rs:124-161]().

```mermaid
graph TD
    DocModel["Document Model"] --> Char["CharProps (Run formatting)"]
    DocModel --> Para["ParaProps (Paragraph formatting)"]
    DocModel --> Tbl["TableProps / CellProps (Table layout)"]
    Char --> ResolvedC["ResolvedChar"]
    Para --> ResolvedP["ResolvedPara"]
```
Sources: `crates/docx/src/write/props.rs:25-134`, `crates/doc/src/props/para_props.rs:5-217`, `crates/doc/src/props/table_props.rs:124-161`

Sources: `crates/doc/src/props.rs:1-33`, `crates/docx/src/write/props.rs:25-134`, `crates/doc/src/props/para_props.rs:5-217`, `crates/doc/src/props/table_props.rs:124-161`

---

# Page: Math, Equations and Geometry Primitives

# Math, Equations and Geometry Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/wordcraft/src/clipboard.rs](apps/wordcraft/src/clipboard.rs)
- [crates/doc/src/math.rs](crates/doc/src/math.rs)
- [crates/doc/src/math_edit.rs](crates/doc/src/math_edit.rs)
- [crates/doc/src/math_latex.rs](crates/doc/src/math_latex.rs)
- [crates/doc/src/math_linear.rs](crates/doc/src/math_linear.rs)
- [crates/doc/src/math_symbols.rs](crates/doc/src/math_symbols.rs)
- [crates/doc/src/para/float.rs](crates/doc/src/para/float.rs)
- [crates/doc/src/para/inline_kinds.rs](crates/doc/src/para/inline_kinds.rs)
- [crates/doc/src/para/inline_object.rs](crates/doc/src/para/inline_object.rs)
- [crates/doc/src/para/run.rs](crates/doc/src/para/run.rs)
- [crates/docx/src/read/math.rs](crates/docx/src/read/math.rs)
- [crates/docx/src/write/math.rs](crates/docx/src/write/math.rs)
- [crates/engine/src/cmd/equation.rs](crates/engine/src/cmd/equation.rs)
- [crates/engine/src/cmd/equation/tests.rs](crates/engine/src/cmd/equation/tests.rs)
- [crates/formats/src/mathml.rs](crates/formats/src/mathml.rs)
- [crates/geom/Cargo.toml](crates/geom/Cargo.toml)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/geom/src/picture.rs](crates/geom/src/picture.rs)
- [crates/geom/src/pixels.rs](crates/geom/src/pixels.rs)
- [crates/layout/src/math.rs](crates/layout/src/math.rs)
- [crates/layout/src/math/tests.rs](crates/layout/src/math/tests.rs)
- [crates/layout/src/tests/budget.rs](crates/layout/src/tests/budget.rs)
- [crates/layout/src/tests/complex.rs](crates/layout/src/tests/complex.rs)
- [crates/layout/src/tests/grid.rs](crates/layout/src/tests/grid.rs)
- [crates/layout/src/tests/ligature.rs](crates/layout/src/tests/ligature.rs)
- [crates/render/Cargo.toml](crates/render/Cargo.toml)
- [crates/ui-egui/src/paste_picture.rs](crates/ui-egui/src/paste_picture.rs)
- [crates/ui-egui/src/system_clipboard.rs](crates/ui-egui/src/system_clipboard.rs)

</details>



This page details the mathematical models, equation editing frameworks, OpenType layout systems, and geometric primitives implemented across `wordcraft-doc`, `wordcraft-engine`, `wordcraft-layout`, and `wordcraft-geom`.

---

## 1. Equation Data Models (OMML, UnicodeMath, LaTeX)

WordCraft represents mathematical content as an abstract syntax tree of nodes (`MNode`) stored within document structures [crates/doc/src/math.rs:1-15](). The model maps directly to the Office Open XML Math (OMML) specification (ECMA-376 Part 1 §22.1) while maintaining compatibility with UnicodeMath linear syntax and LaTeX input/output.

### Core Structures and Serialization
The central document model container is `Math`, which holds an expression node list (`nodes`), original raw OMML source strings for lossless round-tripping, alignment flags (`MathJc`), and rendering mode settings (`linear`) [crates/doc/src/math.rs:20-34]().

```rust
pub struct Math {
    pub nodes: Arg,
    pub omml: String,
    pub jc: MathJc,
    pub linear: bool,
}
```
* `Arg` is a type alias for `Vec<MNode>` [crates/doc/src/math.rs:13-14]().
* `MRun` handles runs of math text with specific styles (`MSty`) and alphabets (`MScr`) such as Script, Fraktur, Double-Struck, and Monospace [crates/doc/src/math.rs:125-174]().

### Parsing Pipelines
1. **UnicodeMath Linear Format**: Parsed via `wordcraft_doc::math_linear::parse`, converting plain-text notation into an `Arg` tree without throwing fatal errors on malformed input [crates/doc/src/math_linear.rs:39-57]().
2. **LaTeX Math Model**: Parsed via `wordcraft_doc::math_latex::parse_latex`, translating commands like `\frac`, `\sqrt`, explicit scripts, and matrices into equivalent `MNode` trees [crates/doc/src/math_latex.rs:98-118]().

```mermaid
graph TD
    A["Input Text Sources"] --> B["parse_linear (UnicodeMath)"]
    A --> C["parse_latex (LaTeX Engine)"]
    A --> D["DOCX Reader (OMML XML)"]
    
    B --> E["Arg / Vec<MNode> Tree"]
    C --> E
    D --> E
    
    E --> F["MathLayout Engine"]
    E --> G["MathML Serializer"]
    E --> H["DOCX Writer (OMML XML)"]

    subgraph "Code Entity Space"
    B
    C
    E
    F
    G
    H
    end
```

**Sources:**
- `crates/doc/src/math.rs:1-174` [crates/doc/src/math.rs:1-174]()
- `crates/doc/src/math_linear.rs:1-57` [crates/doc/src/math_linear.rs:1-57]()
- `crates/doc/src/math_latex.rs:1-118` [crates/doc/src/math_latex.rs:1-118]()

---

## 2. Equation Editing & Navigation Mechanics

Editing equations requires precise caret management across deeply nested tree structures. The editing architecture is implemented in `wordcraft-doc::math_edit` [crates/doc/src/math_edit.rs:1-8] and driven by engine commands in `wordcraft-engine::cmd::equation` [crates/engine/src/cmd/equation.rs:1-80]().

### Caret Addressing with `MathPos`
A caret position inside an equation is expressed via `MathPos`, which contains a navigation `path` (a sequence of node and child-argument index pairs from the root) and an integer character offset `off` [crates/doc/src/math_edit.rs:13-22]().

```rust
pub struct MathPos {
    pub path: Vec<(usize, usize)>,
    pub off: usize,
}
```

* **Node Units**: Each character in a text run counts as 1 unit, whereas structural nodes count as 1 unit collectively [crates/doc/src/math_edit.rs:38-47]().
* **Clamping**: `wordcraft_doc::math_edit::clamp` ensures any user navigation or programmatic selection falls on valid structural offsets without panicking [crates/doc/src/math_edit.rs:181-185]().

### Command Registry
Command specifications are compiled in `crates/engine/src/cmd/equation.rs`, exposing operations for insertion (`insert.equation`), structural additions (`equation.insertStructure`), typing (`equation.type`), and conversions (`equation.convert`) [crates/engine/src/cmd/equation.rs:26-80]().

```mermaid
graph TD
    A["User Input / UI Ribbon"] -->|Execute Command| B["wordcraft_engine::cmd::equation::specs"]
    B -->|Type / Edit| C["wordcraft_doc::math_edit"]
    C -->|Update Tree| D["Session State (Session)"]
    D -->|Invalidate Layout| E["MathLayout Render Pass"]

    subgraph "Code Entity Space"
    B
    C
    D
    E
    end
```

**Sources:**
- `crates/doc/src/math_edit.rs:1-185` [crates/doc/src/math_edit.rs:1-185]()
- `crates/engine/src/cmd/equation.rs:1-80` [crates/engine/src/cmd/equation.rs:1-80]()

---

## 3. OpenType `MATH` Layout Engine

The layout engine located in `wordcraft-layout::math` transforms the equation syntax tree into positioned glyphs, layout lines, and hit-test slots [crates/layout/src/math.rs:1-12](). It follows the OpenType `MATH` table specification (script shifts, fraction/radical gaps, limits, and stretchy glyph assemblies).

### Layout Primitive Structures
The layout output generates an array of displayable items (`MItem`) and interaction slots (`Slot`) [crates/layout/src/math.rs:33-112]().

```rust
pub enum MItem {
    Glyphs { face: FaceRef, size: f32, color: Rgb, glyphs: Vec<(u32, f32, f32)>, text: String },
    Rect { x: f32, y: f32, w: f32, h: f32, color: Rgb },
    Line { x0: f32, y0: f32, x1: f32, y1: f32, width: f32, color: Rgb, dotted: bool },
    ScreenOnly(Box<MItem>),
}

pub struct MathLayout {
    pub width: f32,
    pub ascent: f32,
    pub descent: f32,
    pub items: Vec<MItem>,
    pub slots: Vec<Slot>,
}
```

* **Coordinates**: The layout coordinate space positions `x` to the right of the equation's left edge and `y` *up* from its baseline [crates/layout/src/math.rs:9]().
* **Hit Testing**: `MathLayout::hit` resolves screen coordinate selections to the nearest editable `Slot` structure [crates/layout/src/math.rs:123-125]().

**Sources:**
- `crates/layout/src/math.rs:1-136` [crates/layout/src/math.rs:1-136]()

---

## 4. Geometry Primitives (`wordcraft-geom`)

The `wordcraft-geom` crate defines measurement systems, scaling factors, bounding geometries, and secure media decoding routines utilized across all rendering and layout layers [crates/geom/src/lib.rs:1-6]().

### Unit Conversions
WordCraft operates internally in layout **points** (`f32`, 1/72 inch), while mapping external document formats through centralized scale functions:
* **Twips**: Twentieths of a point (`TWIPS_PER_PT = 20.0`) [crates/geom/src/lib.rs:20-30]()
* **EMUs**: English Metric Units (`EMU_PER_PT = 12700.0` per inch) [crates/geom/src/lib.rs:23-38]()
* **Half-Points**: OOXML font sizes [crates/geom/src/lib.rs:43-50]()

### Geometric Primitives
Basic spatial entities are defined as flat, serializable structs with invariant enforcement:
* `Point`: 2D coordinate pair (`x`, `y`) in page space [crates/geom/src/lib.rs:138-149]().
* `Rect`: Axis-aligned bounding box providing containment checking, intersection tests, and insets [crates/geom/src/lib.rs:151-188]().

### Memory-Budgeted Picture Decoding
`wordcraft_geom::picture` implements header probing and resource-bounded decoding for raster graphics (PNG, JPEG, GIF, WebP, BMP, TIFF) to prevent allocation bombs or denial-of-service vulnerabilities from hostile file inputs [crates/geom/src/picture.rs:1-55]().

```rust
pub struct Probe<'a> {
    pub format: ImageFormat,
    pub width: u32,
    pub height: u32,
    // ...
}
```

* `Probe::fits` checks projected peak allocation budgets before pixels are decoded into memory [crates/geom/src/picture.rs:103-112]().
* `Probe::decode` enforces strict limits on maximum image dimensions and decoder allocations [crates/geom/src/picture.rs:114-133]().

```mermaid
graph TD
    A["Raw Image Buffer / Clipboard bytes"] --> B["wordcraft_geom::picture::probe"]
    B --> C["Extract Header Dimensions & Peak Memory"]
    C -->|Passes Budget Limit| D["wordcraft_geom::picture::Probe::decode"]
    C -->|Exceeds Limits| E["Return Refusal::TooLarge"]
    D --> F["DynamicImage Output"]

    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    end
```

**Sources:**
- `crates/geom/src/lib.rs:1-199` [crates/geom/src/lib.rs:1-199]()
- `crates/geom/src/picture.rs:1-138` [crates/geom/src/picture.rs:1-138]()

---

# Page: Layout and Typography Engine

# Layout and Typography Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/engine/examples/export_bench.rs](crates/engine/examples/export_bench.rs)
- [crates/layout/src/boxes.rs](crates/layout/src/boxes.rs)
- [crates/layout/src/cache.rs](crates/layout/src/cache.rs)
- [crates/layout/src/ctx.rs](crates/layout/src/ctx.rs)
- [crates/layout/src/flow.rs](crates/layout/src/flow.rs)
- [crates/layout/src/headers.rs](crates/layout/src/headers.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/layout/src/notes.rs](crates/layout/src/notes.rs)
- [crates/layout/src/page.rs](crates/layout/src/page.rs)
- [crates/layout/src/para.rs](crates/layout/src/para.rs)
- [crates/layout/src/pass.rs](crates/layout/src/pass.rs)
- [crates/layout/src/table.rs](crates/layout/src/table.rs)
- [crates/layout/src/table_flow.rs](crates/layout/src/table_flow.rs)
- [crates/layout/src/tests.rs](crates/layout/src/tests.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/layout-parity.md](docs/layout-parity.md)

</details>



## Purpose and Scope

The WordCraft layout and typography engine (housed in the `wordcraft-layout` crate) is responsible for transforming a hierarchical abstract syntax tree (`Document`) into a concrete, paginated representation (`DocLayout`) [crates/layout/src/lib.rs:1-8](). It bridges the logical document structure (stories, paragraphs, runs, and tables) with visual page geometry (lines, coordinates, glyph runs, borders, and fills) [crates/layout/src/lib.rs:55-152](). 

The engine implements paragraph shaping, first-fit line breaking, multi-column pagination, table cell calculations, header/footer integration, and coordinate mapping for hit-testing and user selections [crates/layout/src/lib.rs:3-8](). 

This is a parent overview page. Detailed technical mechanics are documented in the following child pages:
- [Pagination and PageBuilder](#3.1)
- [Paragraph Layout and Line Breaking](#3.2)
- [Table Layout](#3.3)
- [Fonts, Shaping and Proofing](#3.4)
- [Hit Testing and Display Lists](#3.5)

```mermaid
graph TD
    Doc["Document"] --> Opts["LayoutOptions"]
    Cache["LayoutCache"] --> Engine["layout()"]
    Doc --> Engine
    Opts --> Engine
    Engine --> Layout["DocLayout"]
    Layout --> Pages["Vec<Page>"]
    Pages --> PlacedItems["Vec<Placed>"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: High-level document-to-layout transformation pipeline associating architectural inputs (`Document`, `LayoutOptions`, `LayoutCache`) with execution functions (`layout`) and output structures (`DocLayout`, `Page`, `Placed`).*

Sources: [crates/layout/src/lib.rs:1-153]()

---

## 3.1. Pagination and PageBuilder

The pagination pipeline coordinates how document blocks flow across physical or virtual pages [crates/layout/src/lib.rs:5-6](). Managed primarily via the `layout()` function and helper builders, it evaluates section margins, column configurations, exclusion zones, footnotes, endnotes, and running headers/footers [crates/layout/src/lib.rs:5-6](). 

It enforces pagination constraints such as widow/orphan control and explicit page breaks, while caching stable paragraph layouts in `LayoutCache` to minimize redundant calculations [crates/layout/src/lib.rs:3-4, 166-188]().

For detailed mechanics, see [Pagination and PageBuilder](#3.1).

Sources: [crates/layout/src/lib.rs:1-188]()

---

## 3.2. Paragraph Layout and Line Breaking

Paragraph layout (`layout_para`) translates individual paragraph blocks into ordered lines of text [crates/layout/src/lib.rs:3-4](). It performs cluster analysis, processes tab stops against default or custom intervals, handles drop caps, executes text justification algorithms, and applies hyphenation rules within designated hyphenation zones [crates/layout/src/lib.rs:3-4]().

For detailed mechanics, see [Paragraph Layout and Line Breaking](#3.2).

Sources: [crates/layout/src/lib.rs:1-10](), [crates/layout/src/tests.rs:28-105]()

---

## 3.3. Table Layout

The table layout engine (`layout_table`) processes complex grid structures, calculating explicit and proportional column widths, cell padding margins, vertical alignments, cell background fills, and custom borders [crates/layout/src/table.rs:1-173](). It treats rows as free-standing layout blocks, allowing multi-line table rows to split gracefully across page boundaries when necessary [crates/layout/src/table.rs:1-3]().

For detailed mechanics, see [Table Layout](#3.3).

Sources: [crates/layout/src/table.rs:1-173]()

---

## 3.4. Fonts, Shaping and Proofing

Typography services rely on external integrations—specifically `wordcraft-fonts` for font resolution, fallback chains, metric extraction, and symbol mapping, alongside spelling dictionaries and hyphenation pattern assets [crates/layout/src/lib.rs:196-199](). These subsystems ensure platform-independent text shaping and glyph placement.

For detailed mechanics, see [Fonts, Shaping and Proofing](#3.4).

Sources: [crates/layout/src/lib.rs:1-10](), [crates/layout/src/tests.rs:1-67]()

---

## 3.5. Hit Testing and Display Lists

The hit-testing and coordinate mapping engine allows user interaction by translating screen or page coordinates back to logical document positions via `DocLayout::hit()`, calculating caret rendering geometries via `DocLayout::caret()`, and managing vertical line navigation via `DocLayout::vertical()` [crates/layout/src/tests.rs:48-63](). It outputs structured display primitives (`Placed`) consumed directly by rendering backends [crates/layout/src/lib.rs:7-8, 54-100]().

For detailed mechanics, see [Hit Testing and Display Lists](#3.5).

```mermaid
graph TD
    Coord["(x, y) Point"] --> DocHit["DocLayout::hit()"]
    DocHit --> PosStruct["Pos (StoryRef, Path, offset)"]
    
    PosStruct --> DocCaret["DocLayout::caret()"]
    DocCaret --> CaretGeom["Caret Geometry (page, x, top, height)"]

    PosStruct --> DocVert["DocLayout::vertical()"]
    DocVert --> TargetPos["Adjacent Line Position"]

    DocLayoutStruct["DocLayout"] --> PlacedList["Vec<Placed>"]
    PlacedList --> Renderers["Rendering Backends"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Mapping natural user interactions to code entities such as `DocLayout::hit`, `DocLayout::caret`, `DocLayout::vertical`, and `Placed` display items.*

Sources: [crates/layout/src/lib.rs:54-100](), [crates/layout/src/tests.rs:48-63]()

---

# Page: Pagination and PageBuilder

# Pagination and PageBuilder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/engine/examples/export_bench.rs](crates/engine/examples/export_bench.rs)
- [crates/layout/src/boxes.rs](crates/layout/src/boxes.rs)
- [crates/layout/src/cache.rs](crates/layout/src/cache.rs)
- [crates/layout/src/ctx.rs](crates/layout/src/ctx.rs)
- [crates/layout/src/flow.rs](crates/layout/src/flow.rs)
- [crates/layout/src/headers.rs](crates/layout/src/headers.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/layout/src/notes.rs](crates/layout/src/notes.rs)
- [crates/layout/src/page.rs](crates/layout/src/page.rs)
- [crates/layout/src/para.rs](crates/layout/src/para.rs)
- [crates/layout/src/pass.rs](crates/layout/src/pass.rs)
- [crates/layout/src/table.rs](crates/layout/src/table.rs)
- [crates/layout/src/table_flow.rs](crates/layout/src/table_flow.rs)
- [crates/layout/src/tests.rs](crates/layout/src/tests.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/layout-parity.md](docs/layout-parity.md)

</details>



## Purpose and Scope

This wiki page covers the pagination and page layout pipeline in the `wordcraft-layout` crate. It details how documents are transformed into paginated display structures through core components like `layout()`, `PageBuilder`, column managers, exclusion areas, footnotes/endnotes, headers and footers, widow/orphan controls, and memoization via `LayoutCache`.

Sources: `[crates/layout/src/lib.rs:1-10]()`, `[crates/layout/src/tests.rs:24-27]()`

---

## 1. Overview of the Layout Pipeline and Data Structures

The layout engine consumes a `Document` along with `LayoutOptions` and a `LayoutCache`, returning a `DocLayout` containing laid-out pages and an item index `[crates/layout/src/tests.rs:24-27]`. The pagination architecture turns documents into positioned visual primitives (`Placed` enums) `[crates/layout/src/lib.rs:77]()`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Document["Document struct"]
        LayoutCache["LayoutCache struct"]
        LayoutOptions["LayoutOptions struct"]
        layoutFn["layout() function"]
        DocLayout["DocLayout struct"]
        Page["Page struct"]
        Placed["Placed enum"]

        Document -->|"input"| layoutFn
        LayoutCache -->|"memoization lookup"| layoutFn
        LayoutOptions -->|"view mode & settings"| layoutFn
        layoutFn -->|"produces"| DocLayout
        DocLayout -->|"contains"| Page
        Page -->|"contains collection of"| Placed
    end

    style Document fill:none
    style LayoutCache fill:none
    style LayoutOptions fill:none
    style layoutFn fill:none
    style DocLayout fill:none
    style Page fill:none
    style Placed fill:none
```
*Figure 1: Natural language to code entity mapping for the layout input/output pipeline.*

Sources: `[crates/layout/src/lib.rs:31-78]()`, `[crates/layout/src/tests.rs:24-27]()`

---

## 2. LayoutCache and Memoization

To prevent redundant reflows during editing, paragraph layouts are cached in `LayoutCache` `[crates/layout/src/lib.rs:58]()`. The cache key is constructed using the paragraph revision, width, label, page context, table characteristics, notes, and exclusions `[crates/layout/src/cache.rs:1-50]()`.

The `LayoutCache` struct maintains statistics on cache hits and misses along with the cached paragraph layouts `[crates/layout/src/cache.rs:51-120]()`:

```mermaid
graph TD
    subgraph "Code Entity Space"
        LayoutCache["LayoutCache struct"]
        Key["Key struct"]
        ParaLayout["ParaLayout struct"]
        HashMap["paras: HashMap<Key, Arc<ParaLayout>>"]

        LayoutCache -->|"owns"| HashMap
        HashMap -->|"maps"| Key
        HashMap -->|"to"| ParaLayout
    end

    style LayoutCache fill:none
    style Key fill:none
    style ParaLayout fill:none
    style HashMap fill:none
```
*Figure 2: Memoization architecture linking `LayoutCache` to `ParaLayout` instances via `Key` hashes.*

Sources: `[crates/layout/src/lib.rs:58]()`, `[crates/layout/src/cache.rs:1-120]()`

---

## 3. PageBuilder and Pagination Flow

Pagination walks through document sections, blocks, tables, and paragraphs, accumulating vertical height within a page's body bounds (`Rect`) `[crates/layout/src/page.rs:9-91]()`. When the available vertical space is exhausted, a new `Page` is spawned, incorporating running headers, footers, and column balancing `[crates/layout/src/page.rs:122-140]()`.

The `PageBuilder` struct tracks the running state of pagination for current sections, columns, and notes `[crates/layout/src/page.rs:9-91]()`:

```rust
pub(crate) struct PageBuilder<'a> {
    pub(crate) pages: Vec<Page>,
    pub(crate) sect: &'a SectionProps,
    pub(crate) sect_idx: usize,
    pub(crate) col: usize,
    pub(crate) cols: Vec<(f32, f32)>,
    pub(crate) y: f32,
    pub(crate) top: f32,
    pub(crate) page_top: f32,
    pub(crate) bottom: f32,
    pub(crate) number: u32,
    pub(crate) web: bool,
    pub(crate) notes: Vec<NoteBox>,
    pub(crate) carry: Vec<NoteBox>,
    pub(crate) orig_bottom: f32,
    pub(crate) prev: Option<(String, bool, f32, bool, bool)>,
    // ...
}
```

The `Placed` enum represents all elements rendered or hit-tested on a page, such as text lines, fills, rules, images, shapes, and table cells `[crates/layout/src/placed.rs:1-60]()`:

```rust
pub enum Placed {
    Lines { story: StoryRef, path: Path, para: Arc<ParaLayout>, l0: usize, l1: usize, x: f32, y: f32, turn: Option<TextDirection> },
    Fill { rect: Rect, color: Rgb },
    Rule { x0: f32, y0: f32, x1: f32, y1: f32, border: Border },
    Image { rect: Rect, media: String, crop: [f32; 4], story: StoryRef, path: Path, off: usize },
    Shape { rect: Rect, kind: wordcraft_doc::para::ShapeKind, fill: Option<Rgb>, stroke: Option<Rgb>, stroke_width: f32 },
    Cell { rect: Rect, table: Path, row: usize, cell: usize, story: StoryRef },
}
```

Sources: `[crates/layout/src/lib.rs:77]()`, `[crates/layout/src/page.rs:9-91]()`, `[crates/layout/src/placed.rs:1-60]()`

---

## 4. Columns, Exclusions, and Tables

The engine partitions page widths into columns and handles complex block flows, including table fragmentation across pages `[crates/layout/src/table.rs:1-64]()`. Rows are laid out as individual boxes, and pagination handles splitting rows between lines where needed (`split_row`) `[crates/layout/src/table_flow.rs:1-80]`.

* **Column Layout**: Margins and column gaps are computed per section properties (`SectionProps`) `[crates/layout/src/pass.rs:43-49]()`.
* **Table Layout**: `layout_table` calculates column grids based on explicit cell widths, table widths, or proportional distributions `[crates/layout/src/table.rs:17-64]()`. If a table spans multiple pages, rows are divided or kept intact depending on constraint flags.

Sources: `[crates/layout/src/table.rs:17-64]()`, `[crates/layout/src/table_flow.rs:1-80]()`, `[crates/layout/src/pass.rs:43-49]()`

---

## 5. Footnotes, Endnotes, Headers, and Footers

Headers and footers are evaluated per section and rendered dynamically via `Ctx` and helper routines in `headers.rs` and `notes.rs` `[crates/layout/src/ctx.rs:19-72]()`. Page-numbering fields (such as `PAGE`, `NUMPAGES`, `SECTIONPAGES`, and `SECTION`) are evaluated using `FieldCtx` during layout passes `[crates/layout/src/pass.rs:74-92]()`.

```rust
fn has_page_fields(p: &Paragraph) -> bool {
    p.objects.iter().any(|o| match o {
        InlineObject::Field { instr, .. } => {
            matches!(fields::field_name(instr).as_str(), "PAGE" | "NUMPAGES" | "SECTIONPAGES" | "SECTION")
        }
        _ => false,
    })
}
```

Sources: `[crates/layout/src/cache.rs:1-40]()`, `[crates/layout/src/ctx.rs:19-72]()`, `[crates/layout/src/pass.rs:74-92]()`

---

## 6. Widow/Orphan Control and Constraints

Paragraph breaking handles keeping lines together and preventing widows (single lines left at the bottom of a page) and orphans (single lines pushed to the top of a page). Keeping rules (`keep_with_next`, `keep_lines`) are evaluated during the block allocation loop in `Ctx` walks and `flow.rs` `[crates/layout/src/flow.rs:1-69]()`.

Sources: `[crates/layout/src/flow.rs:1-69]()`, `[crates/layout/src/para.rs:41]()`

---

# Page: Paragraph Layout and Line Breaking

# Paragraph Layout and Line Breaking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/layout/src/para.rs](crates/layout/src/para.rs)
- [crates/layout/src/para/builder.rs](crates/layout/src/para/builder.rs)
- [crates/layout/src/para/grid.rs](crates/layout/src/para/grid.rs)
- [crates/layout/src/para/justify.rs](crates/layout/src/para/justify.rs)
- [crates/layout/src/para/lines.rs](crates/layout/src/para/lines.rs)
- [crates/layout/src/para/model.rs](crates/layout/src/para/model.rs)
- [crates/layout/src/para/proof.rs](crates/layout/src/para/proof.rs)
- [crates/layout/src/para/tabs.rs](crates/layout/src/para/tabs.rs)
- [crates/layout/src/table.rs](crates/layout/src/table.rs)
- [crates/layout/src/tests.rs](crates/layout/src/tests.rs)
- [crates/layout/src/tests/autospace.rs](crates/layout/src/tests/autospace.rs)
- [crates/layout/src/tests/bidi.rs](crates/layout/src/tests/bidi.rs)
- [crates/layout/src/tests/linear.rs](crates/layout/src/tests/linear.rs)
- [crates/layout/src/tests/numeral.rs](crates/layout/src/tests/numeral.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/layout-parity.md](docs/layout-parity.md)

</details>



## Purpose and Scope
This page details the text layout and paragraph formatting engine implemented in `wordcraft-layout` and `wordcraft-fonts`. The subsystem transforms raw document paragraph contents and character styles into shaped glyph clusters, processes list labels, resolves tab stops, computes line metrics, handles drop caps, applies justification, manages automatic spacing (`auto_space`), numeral modes (`NumeralMode`), and executes first-fit line breaking with soft and automatic hyphenation zones.

Sources: [crates/layout/src/para.rs:1-12](), [crates/fonts/src/word.rs:1-4]()

---

## 1. Core Data Structures and Layout Primitives

The layout pipeline relies on several foundational data structures defined in `crates/layout/src/para.rs` to represent typography at different granularities, ranging from individual font style runs to finished lines and complete paragraph layout trees.

### Style Runs, Glyphs, and Clusters
A `StyleRun` maps a specific font face, size, synthesis flags, and line metrics to a text run [crates/layout/src/para.rs:50](). Individual glyphs are tracked using `Glyph`, containing glyph IDs (`gid`) and point offsets relative to their parent cluster [crates/layout/src/para.rs:51](). The fundamental unit of layout is the `Cluster`, which represents a grapheme cluster, tab, break, or inline object [crates/layout/src/para.rs:52](). Clusters are categorized via `ClKind` and assembled into structured `Line` sequences [crates/layout/src/para.rs:53]().

```rust
pub struct ParaLayout {
    pub rp: ResolvedPara,
    pub styles: Vec<StyleRun>,
    pub glyphs: Vec<Glyph>,
    pub clusters: Vec<Cluster>,
    pub lines: Vec<Line>,
    pub label: Option<Label>,
    pub height: f32,
    pub text_len: usize,
    pub auto_space: Vec<(usize, f32)>,
    pub drop_cap: Option<(usize, u8, f32)>,
    pub hyph_after: Vec<u32>,
    pub bidi_levels: Vec<u8>,
    // ...
}
```

```
Document Model (Paragraph)
  │
  ▼
wordcraft_fonts::word::resolve() ──> [StyleRun]
  │
  ▼
ClKind & Cluster [crates/layout/src/para.rs:52]()
  │
  ▼
Line & LineEnd [crates/layout/src/para.rs:53]()
  │
  ▼
ParaLayout [crates/layout/src/para.rs:48-97]()
```

Sources: [crates/layout/src/para.rs:48-97]()

---

## 2. Paragraph Layout Environment and Builder

The paragraph layout process is coordinated by `layout_para` and configured via `ParaEnv` [crates/layout/src/para.rs:41-45](). `ParaEnv` supplies context such as column widths, numbering labels, field contexts, hidden text visibility, table cell character property overrides, and text exclusions (floating objects).

```mermaid
graph TD
  A["ParaEnv"] --> B["layout_para"]
  B --> C["ResolvedChar"]
  C --> D["wordcraft_fonts::word::resolve"]
  D --> E["StyleRun Cache"]
  E --> F["Cluster Array Generation"]
  F --> G["ParaLayout Output"]

  classDef default font-family:monospace;
```
*Figure 1: Natural Language Space to Code Entity Space for Paragraph Building (`layout_para`).*

Sources: [crates/layout/src/para.rs:41-45]()

---

## 3. Font Resolution and Word-Processor Metrics

Typography sizing and line heights use specialized word-processor metrics via `wordcraft-fonts` (`crates/fonts/src/word.rs`) [crates/fonts/src/word.rs:1-4](). Because traditional word processors calculate single line spacing using Windows OS/2 `usWinAscent`/`usWinDescent` metrics (falling back to `hhea` values with line gaps), WordCraft replicates this behavior to ensure document layout parity with Microsoft Word [crates/fonts/src/word.rs:118-145]().

### Font Resolution and Substitutions
When a requested font family is unavailable on the host system, the resolver traverses a prioritized fallback list [crates/fonts/src/word.rs:24-58](). Symbol and Wingdings font characters mapped to private-use code points (`U+F000` range) are translated using `symbol_font_char` [crates/fonts/src/word.rs:90-116]().

```mermaid
graph TD
  A["RequestedFontFamily"] --> B["FontDb::has_family"]
  B -- "Found" --> C["LoadFace"]
  B -- "Missing" --> D["substitutes Lookup"]
  D --> E["FallbackFamily Selection"]
  C --> F["Resolved Struct"]
  E --> F

  classDef default font-family:monospace;
```
*Figure 2: Font Fallback and Resolution Pipeline.*

Sources: [crates/fonts/src/word.rs:24-88](), [crates/fonts/src/word.rs:118-145]()

---

## 4. Line Breaking, Hyphenation Zones, and Drop Caps

Line breaking uses a first-fit greedy algorithm adapted for word processing [crates/layout/src/para.rs:1-2](). 

### Drop Caps and Exclusions
Paragraphs containing drop caps compute character clusters at the paragraph start that span multiple lines (`drop_cap` configuration in `ParaLayout`) [crates/layout/src/para.rs:67-69](). Text wrapping handles floating object obstacles through `Exclusion` boundaries, which define rectangular coordinate regions that modify available line left/right margins dynamically [crates/layout/src/para.rs:37]().

### Hyphenation
Soft hyphens (`SOFT_HYPHEN`) and auto-hyphenation indices are stored within `hyph_after` arrays on the `ParaLayout` structure, enabling the line breaker to evaluate valid hyphenation zones when lines exceed column boundaries [crates/layout/src/para.rs:70-71]().

Sources: [crates/layout/src/para.rs:1-2](), [crates/layout/src/para.rs:37](), [crates/layout/src/para.rs:67-71]()

---

## 5. Advanced Typography: Autospace, Numerals, Bidi, and Tabs

WordCraft implements complex text layout features to match Word's rendering requirements across writing systems.

### Automatic Spacing (`auto_space`)
Automatic space between Asian text and Latin text or digits (`w:autoSpaceDE`, `w:autoSpaceDN`) inserts a quarter-em space dynamically [crates/layout/src/para.rs:95](). These spacing adjustments are recorded in `ParaLayout::auto_space` and take zero room at the end of a justified line [crates/layout/src/para.rs:95]().

```mermaid
graph TD
  A["DocumentText"] --> B["layout_para"]
  B --> C["Check autoSpaceDE/DN"]
  C -- "Asian beside Latin/Digit" --> D["Insert Quarter-Em Advance"]
  D --> E["Record in ParaLayout.auto_space"]
  E --> F["Line Breaking & Justification"]

  classDef default font-family:monospace;
```
*Figure 3: Natural Language Space to Code Entity Space for Automatic Spacing (`auto_space`).*

Sources: [crates/layout/src/para.rs:95](), [crates/layout/src/tests/autospace.rs:1-139]()

### Numeral Display Modes
The layout engine supports `NumeralMode` (`Arabic`, `Hindi`, `Context`, `System`), allowing digits to be displayed as Western (`0-9`) or Eastern Arabic-Indic (`٠-٩`) without modifying underlying document byte content [crates/layout/src/lib.rs:100-163]().

Sources: [crates/layout/src/lib.rs:100-163](), [crates/layout/src/tests/numeral.rs:1-154]()

### Bidirectional Layout and Tab Stops
Bidi embedding levels are computed per-byte via UAX #9 and stored in `ParaLayout::bidi_levels` [crates/layout/src/para.rs:74](). Positional tabs (`ptabs`) are handled via explicit tab clusters specifying alignment, base, and leaders [crates/layout/src/para.rs:84]().

Sources: [crates/layout/src/para.rs:74](), [crates/layout/src/para.rs:84]()

---

# Page: Table Layout

# Table Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/engine/examples/export_bench.rs](crates/engine/examples/export_bench.rs)
- [crates/layout/src/boxes.rs](crates/layout/src/boxes.rs)
- [crates/layout/src/cache.rs](crates/layout/src/cache.rs)
- [crates/layout/src/ctx.rs](crates/layout/src/ctx.rs)
- [crates/layout/src/flow.rs](crates/layout/src/flow.rs)
- [crates/layout/src/headers.rs](crates/layout/src/headers.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/layout/src/notes.rs](crates/layout/src/notes.rs)
- [crates/layout/src/page.rs](crates/layout/src/page.rs)
- [crates/layout/src/para.rs](crates/layout/src/para.rs)
- [crates/layout/src/pass.rs](crates/layout/src/pass.rs)
- [crates/layout/src/table.rs](crates/layout/src/table.rs)
- [crates/layout/src/table_flow.rs](crates/layout/src/table_flow.rs)
- [crates/layout/src/tests.rs](crates/layout/src/tests.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/layout-parity.md](docs/layout-parity.md)

</details>



The table layout subsystem is responsible for transforming document `Table` data structures into positioned visual elements (`Placed::Cell`, borders, fills, and text lines) that conform to column widths, explicit or automatic row heights, cell merges, and page boundaries. It is implemented primarily in `[crates/layout/src/table.rs:1-160]()` and `[crates/layout/src/lib.rs:41-41]()`, and integrated with the core pagination engine via `[crates/layout/src/table_flow.rs:1-1]()`.

---

## 1. Table Layout Architecture and Pipeline

When the document layout engine encounters a table block, it delegates sizing and positioning to `layout_table`. This function executes a multi-pass process: parsing grid templates, computing proportional or absolute column widths, measuring cell contents via nested layout functions, applying style sheets, and assembling row layouts (`RowLayout`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace[""Natural Language Space — Table Formatting Pipeline""]
        DocModel[""Document Table Model & Properties""]
        StyleEngine[""Table Styles & Conditional Formatting""]
        PageConstraints[""Page Width & Available Column Space""]
    end

    subgraph CodeEntitySpace[""Code Entity Space — Layout Subsystem""]
        DocModel -->|Table Struct| LayoutTable[""crates/layout/src/table.rs:layout_table""]
        StyleEngine -->|TableStyleProps| LayoutTable
        PageConstraints -->|avail f32| LayoutTable
        
        LayoutTable --> GridCalc[""grid_cols and column width calculation""]
        GridCalc --> CellLoop[""Cell Iteration & measure_para""]
        CellLoop --> VMergeCheck[""Vertical Merge Resolution (VMerge)""]
        VMergeCheck --> RowHeight[""Row Height Evaluation (HeightRule)""]
        RowHeight --> TableLayoutStruct[""Returns TableLayout Struct""]
    end

    TableLayoutStruct --> PlacedOutput[""Placed::Cell and Placed::Rule Items""]
```
*Sources: [crates/layout/src/table.rs:1-160](), [crates/layout/src/lib.rs:41-43]*

---

## 2. Column Widths and Sizing Logic

Column widths are calculated dynamically based on the table's grid definition (`t.grid`) and available width (`avail`). The system provides helper functions such as `measure_table_columns` and `autofit_widths` exposed at the crate root (`[crates/layout/src/lib.rs:41-41]()`).

The sizing calculation handles core constraints:
1. **Grid Column Counting**: `grid_cols` evaluates the number of grid columns across table rows `[crates/layout/src/table.rs:89-94]()`.
2. **Natural Length Assessment**: `natural_length` computes the line length needed for cell content without wrapping `[crates/layout/src/table.rs:98-122]()`.
3. **Cell Margins and Width Propagation**: `cell_margins` resolves default and cell-specific padding (`[crates/layout/src/table.rs:138-142]()`).

```mermaid
sequenceDiagram
    autonumber
    participant Engine as Ctx (crates/layout/src/lib.rs)
    participant TblLayout as layout_table (crates/layout/src/table.rs)
    participant BoxLay as layout_box (crates/layout/src/boxes.rs)

    Engine->>TblLayout: layout_table(ctx, story, t, path, avail, depth)
    TblLayout->>TblLayout: Inspect t.grid via grid_cols and compute column widths
    TblLayout->>TblLayout: Apply alignment and table indent
    loop For each row in t.rows
        loop For each cell in row.cells
            TblLayout->>TblLayout: Determine cell width, cell margins via cell_margins()
            TblLayout->>BoxLay: layout_box(ctx, story, &cell.blocks, ...)
            BoxLay-->>TblLayout: Returns cell items and content metrics
        end
        TblLayout->>TblLayout: Resolve row height constraints and cell alignments
    end
    TblLayout-->>Engine: Returns TableLayout containing RowLayouts
```
*Sources: [crates/layout/src/table.rs:89-142](), [crates/layout/src/lib.rs:41-43]*

---

## 3. Cell Merging, Shading, and Borders

Cells participate in vertical merging (`VMerge::Restart` and `VMerge::Continue`) and horizontal spanning (`cell.span()`). 

- **Vertical Merging**: Covered cells omit item generation during row sizing, allowing upper cells to span vertically.
- **Borders and Shading**: Effective borders are synthesized from cell-level properties, table-level defaults, and table styles (`table_style`, `default_margins`) `[crates/layout/src/table.rs:125-132]()`.

*Sources: [crates/layout/src/table.rs:125-142]*

---

## 4. Row Height Rules and Splitting

Rows are structured as `RowLayout` instances containing cell layout partitions (`CellPart`) and positioning coordinates (`[crates/layout/src/table.rs:17-45]()`). 
- **Height Rules**: `HeightRule` properties govern whether a row height is `Exact`, `AtLeast`, or flexible.
- **Pagination**: The `table_flow` module handles pagination boundaries, allowing rows to be pushed or split across pages while retaining header rows and border bands.

*Sources: [crates/layout/src/table.rs:17-45](), [crates/layout/src/lib.rs:53-53]*

---

# Page: Fonts, Shaping and Proofing

# Fonts, Shaping and Proofing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/options.rs](crates/engine/src/cmd/options.rs)
- [crates/engine/src/cmd/review/changes.rs](crates/engine/src/cmd/review/changes.rs)
- [crates/engine/src/cmd/review/comments.rs](crates/engine/src/cmd/review/comments.rs)
- [crates/engine/src/cmd/review/proofing.rs](crates/engine/src/cmd/review/proofing.rs)
- [crates/engine/src/cmd/review/tests.rs](crates/engine/src/cmd/review/tests.rs)
- [crates/fonts/Cargo.toml](crates/fonts/Cargo.toml)
- [crates/fonts/src/color.rs](crates/fonts/src/color.rs)
- [crates/fonts/src/fontdb.rs](crates/fonts/src/fontdb.rs)
- [crates/fonts/src/fontdb/catalog.rs](crates/fonts/src/fontdb/catalog.rs)
- [crates/fonts/src/fontdb/face.rs](crates/fonts/src/fontdb/face.rs)
- [crates/fonts/src/fontdb/fallback.rs](crates/fonts/src/fontdb/fallback.rs)
- [crates/fonts/src/fontdb/fallback_data.rs](crates/fonts/src/fontdb/fallback_data.rs)
- [crates/fonts/src/fontdb/lookup.rs](crates/fonts/src/fontdb/lookup.rs)
- [crates/fonts/src/fontdb/names.rs](crates/fonts/src/fontdb/names.rs)
- [crates/fonts/src/fontdb/tests.rs](crates/fonts/src/fontdb/tests.rs)
- [crates/fonts/src/fontdb/tests/sysfonts.rs](crates/fonts/src/fontdb/tests/sysfonts.rs)
- [crates/fonts/src/fontdb/user.rs](crates/fonts/src/fontdb/user.rs)
- [crates/fonts/src/fontdb/user/tests.rs](crates/fonts/src/fontdb/user/tests.rs)
- [crates/fonts/src/lib.rs](crates/fonts/src/lib.rs)
- [crates/fonts/src/math.rs](crates/fonts/src/math.rs)
- [crates/fonts/src/script.rs](crates/fonts/src/script.rs)
- [crates/fonts/src/ui_fallback.rs](crates/fonts/src/ui_fallback.rs)
- [crates/fonts/src/word.rs](crates/fonts/src/word.rs)
- [crates/fonts/tests/system_fonts.rs](crates/fonts/tests/system_fonts.rs)
- [crates/render/src/color_glyph.rs](crates/render/src/color_glyph.rs)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/control/doc_tests.rs](crates/ui-egui/src/control/doc_tests.rs)
- [crates/ui-egui/src/proofing_pane.rs](crates/ui-egui/src/proofing_pane.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [docs/spelling-review.md](docs/spelling-review.md)

</details>



## Purpose and Scope
This page details the implementation of typography, text shaping, font metrics resolution, spell checking, and hyphenation pipelines within WordCraft. It covers two primary crates: `wordcraft-fonts`, which manages font resolution, metric-compatible substitutes, vertical line metrics, symbol encoding mappings, user font additions via `FontDb`, and OpenType text shaping via HarfRust; and `wordcraft-proof`, which implements spelling verification, inflections, user dictionaries, deflate-compressed front-coded hyphenation dictionaries, Liang TeX hyphenation patterns, and integration with the proofing task pane.

---

## 1. Font Resolution, Fallback and Metrics (`wordcraft-fonts`)

WordCraft processes proprietary and open document fonts through a robust resolution system implemented in `crates/fonts/src/fontdb.rs` and `crates/fonts/src/word.rs`. When a document requests a font family that is not present on the host system, `wordcraft-fonts` maps the request to a metric-compatible open font substitute (such as Carlito for Calibri, Caladea for Cambria, or Liberation fonts for Arial and Times New Roman).

The process-wide `FontDb` struct manages bundled OFL fonts, user-installed fonts, and system font fallback directories [crates/fonts/src/fontdb.rs:43-127](). Font family lookup and substitution are driven by `word::resolve`, which evaluates fallback chains (`word::substitutes`) for CJK, Arabic, Hebrew, Thai, Khmer, and standard Western scripts [crates/fonts/src/word.rs:14-50]().

Diagram title: Font Resolution and Substitution Pipeline
```mermaid
graph TD
    Req["RequestedFamilyAndStyle"] --> Resolve["word::resolve()"]
    Resolve --> Check{"FontDb::has_family()"}
    Check -- "Available" --> Exact["Direct FaceMatch"]
    Check -- "Missing" --> Subs["word::substitutes()"]
    Subs --> Ranked["RankedSubstitutes (Carlito/Liberation/etc)"]
    Ranked --> DbGet["FontDb::face()"]
    Exact --> Final["word::Resolved struct"]
    DbGet --> Final
```
**Sources:** `crates/fonts/src/fontdb.rs:43-127`, `crates/fonts/src/word.rs:14-50`

### User Font Management
Users can dynamically add font files at runtime via `FontDb::install_font` or by placing files in the application's font directory [crates/fonts/src/fontdb/user.rs:1-112](). Input files (TTF, OTF, TTC, OTC, WOFF, WOFF2) are validated against size constraints, unwrapped if compressed, and parsed to ensure character map integrity without replacing existing fallback metrics [crates/fonts/src/fontdb/user.rs:22-143]().

**Sources:** `crates/fonts/src/fontdb/user.rs:1-143`

### Line Metrics and Symbol Fonts
Line spacing calculations align with Microsoft Word's rendering engine. `word::line_metrics` extracts Windows OS/2 `usWinAscent` and `usWinDescent` metrics [crates/fonts/src/word.rs:121-145](). For symbol and wingdings fonts stored using private-use-area codepoints starting at `U+F000`, `word::symbol_font_char` maps encoded characters to their standard Unicode equivalents [crates/fonts/src/word.rs:94-116]().

**Sources:** `crates/fonts/src/word.rs:94-145`

---

## 2. OpenType Shaping and Text Processing (`wordcraft-fonts`)

Once a font face is resolved, text strings are converted into positioned glyphs using HarfRust integrated through `wordcraft-fonts` [crates/fonts/src/lib.rs:1-25](). Shaping is style-agnostic, outputting `ShapedGlyph` collections containing glyph IDs, cluster offsets, and advance widths [crates/fonts/src/lib.rs:104-113]().

Bidi text handling splits strings into maximum runs of uniform direction using `direction_runs`, identifying right-to-left scripts via `is_rtl` [crates/fonts/src/lib.rs:134-168]().

Diagram title: Text Shaping and Direction Run Code Mapping
```mermaid
graph TD
    TextString["RawParagraphRunText"] --> BidiCheck{"is_rtl() Check"}
    BidiCheck -- "No" --> ShapeDir["shape_dir() LTR"]
    BidiCheck -- "Yes" --> DirRuns["direction_runs()"]
    DirRuns --> LoopRuns["ShapeEachDirectionRun"]
    LoopRuns --> HarfRust["harfrust::ShaperInstance"]
    HarfRust --> ShapedOut["Vec<ShapedGlyph>"]
    ShapeDir --> ShapedOut
```
**Sources:** `crates/fonts/src/lib.rs:1-168`

---

## 3. Spelling Dictionaries, Verification and Proofing UI (`wordcraft-proof`)

The proofing subsystem provides offline spelling and grammar diagnostics, managed by engine commands (`crates/engine/src/cmd/review/proofing.rs`) and exposed through the proofing task pane (`crates/ui-egui/src/proofing_pane.rs`). Spelling verification validates tokens against vocabulary lists and grammatical inflections [crates/engine/src/cmd/review/proofing.rs:45-78]().

The task pane manages the active issue via `SpellingForm`, supporting suggestion application, Ignore Once, Ignore All, and personal dictionary additions [crates/ui-egui/src/proofing_pane.rs:11-90]().

Diagram title: Proofing Task Pane Command Dispatch Flow
```mermaid
graph TD
    UserAction["TaskPaneUserAction"] --> SpellingForm["SpellingForm::act()"]
    SpellingForm --> CheckCurrent{"SpellingForm::current()"}
    CheckCurrent -- "Valid" --> RunCmd["app.run(command, params)"]
    CheckCurrent -- "Stale" --> ErrorMsg["Set Stale Message"]
    RunCmd --> NextIssue["SpellingForm::next()"]
    NextIssue --> EngineCmd["review.spelling command"]
    EngineCmd --> ParaIssues["para_issues()"]
```
**Sources:** `crates/ui-egui/src/proofing_pane.rs:11-90`, `crates/engine/src/cmd/review/proofing.rs:45-133`, `docs/spelling-review.md:1-35`

---

## 4. Hyphenation Engine, Dictionaries and Patterns (`wordcraft-proof`)

Word layout hyphenation relies on a three-tier lookup hierarchy:
1. **Exception Dictionary**: Bundled US English dictionary (`assets/hyphenation/en-us.dic`) containing exceptional word breaks.
2. **Liang Patterns**: TeX-style hyphenation patterns (`assets/hyphenation/en-us.pat`) applied when a word is missing from the exception dictionary.
3. **Heuristics**: Fallback syllable splitting rules.

* **Exception Dictionary Data (`crates/proof/src/dict.rs`)**: Stored on disk as a deflate-compressed byte stream prefixed with `DCHYPH1\n`, front-coded against preceding entries.
* **Liang Patterns Data (`crates/proof/src/patterns.rs`)**: Parsed from TeX pattern files mapping character sequences to integer confidence weights using an optimized `FxMap`.

**Sources:** `crates/proof/src/dict.rs:9-103`, `crates/proof/src/patterns.rs:15-129`

---

# Page: Hit Testing and Display Lists

# Hit Testing and Display Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/connector.rs](crates/doc/src/connector.rs)
- [crates/docx/src/read/story/vml.rs](crates/docx/src/read/story/vml.rs)
- [crates/docx/src/write/story/object.rs](crates/docx/src/write/story/object.rs)
- [crates/docx/tests/it/fixtures.rs](crates/docx/tests/it/fixtures.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/formats/Cargo.toml](crates/formats/Cargo.toml)
- [crates/layout/Cargo.toml](crates/layout/Cargo.toml)
- [crates/layout/src/contour.rs](crates/layout/src/contour.rs)
- [crates/layout/src/display/lines.rs](crates/layout/src/display/lines.rs)
- [crates/layout/src/display/objects.rs](crates/layout/src/display/objects.rs)
- [crates/layout/src/display/objects/fill_alpha_tests.rs](crates/layout/src/display/objects/fill_alpha_tests.rs)
- [crates/layout/src/display/paint.rs](crates/layout/src/display/paint.rs)
- [crates/layout/src/floats.rs](crates/layout/src/floats.rs)
- [crates/layout/src/hit.rs](crates/layout/src/hit.rs)
- [crates/layout/src/para/paragraph.rs](crates/layout/src/para/paragraph.rs)
- [crates/layout/src/placed.rs](crates/layout/src/placed.rs)
- [crates/layout/src/tests/shape_alpha.rs](crates/layout/src/tests/shape_alpha.rs)
- [crates/layout/src/textbox.rs](crates/layout/src/textbox.rs)
- [crates/pdf/Cargo.toml](crates/pdf/Cargo.toml)
- [crates/pdf/src/fill_alpha_tests.rs](crates/pdf/src/fill_alpha_tests.rs)
- [crates/render/src/fill_alpha_tests.rs](crates/render/src/fill_alpha_tests.rs)

</details>



This page documents the layout subsystem responsible for two-way coordinate mapping and rendering abstraction in WordCraft: translating abstract document structures and computed page layouts into primitive draw commands (`display`), and conversely, mapping mouse and UI coordinates back to exact document positions (`hit.rs`). These systems are consumed directly by raster renderers, PDF exporters, UI canvas event handlers, and automation agents.

---

## 1. Display List Primitives and Object Rendering

The layout subsystem provides an intermediate rendering representation that decouples pagination output from specific output backends. Computed page structures and objects (`Placed::Object`, shapes, graphics, and text boxes) are flattened into a sequence of render-agnostic primitives.

### Stroke, Vector Shapes, and Draw Primitives

Vector shapes, freeforms, and graphical elements are handled via structures like `ShapeLook` and processed into backend-agnostic vector or raster instructions [crates/layout/src/display/objects.rs:93-102](). 

* `Draw::Shape`: Preset vector outlines (`ShapeKind`), fills, strokes, line widths, visual effects, corner radii, dash patterns, and line caps [crates/layout/src/display/objects.rs:16-26]().
* `Draw::Path`: Custom path segments (`PathSeg`), fills, and strokes scaled to page coordinates [crates/layout/src/display/objects.rs:27-37]().
* `Draw::Ink`: Freeform ink strokes with color, width, and transparency alpha [crates/layout/src/display/objects.rs:135-145]().
* `Draw::Image`: Raster images with source media keys, cropping parameters, and alternative text [crates/layout/src/display/objects.rs:39-41]().

Sources:
- `crates/layout/src/display/objects.rs`
- `crates/doc/src/connector.rs`

---

## 2. Page Display and Object Rendering Pipeline

The page rendering routine processes structural items (`Placed`) from the page layout and converts them into ordered `Draw` commands, taking into account graphics scaling, rotations (`Spin`), and text box layouts.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["DocumentPageLayout"] --> B["PageHeaderAndFooterElements"]
        A --> C["BodyContentAndPlacedItems"]
    end
    subgraph CodeEntitySpace
        D["graphic_draws(doc, g, rect, alpha)"] --> E["shape_draws(rect, look, opts, out)"]
        E --> F["page_segs(segs, map)"]
        F --> G["Draw::Shape"]
        F --> H["Draw::Path"]
        F --> I["Draw::Ink"]
    end
    B --> D
    C --> D

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Pipeline mapping document objects and graphics to backend-agnostic `Draw` primitives.*

Sources:
- `crates/layout/src/display/objects.rs`
- `crates/layout/src/display/lines.rs`

---

## 3. Hit Testing and Caret Geometry (`hit.rs`)

Hit testing resolves raw screen or page coordinates `(x, y)` back to precise document positions (`Pos`), enabling mouse selection, caret placement, and contextual editing operations.

### Line and Object Hit Resolution

* `Caret`: Represents caret geometry on a page as a bar from `(x, top)` to `(x + width, top + height)`, supporting upright carets and turned text directions [crates/layout/src/hit.rs:16-23]().
* `LineHit`: Encapsulates a resolved paragraph line positioned in absolute page coordinates, linking back to its `StoryRef`, `Path`, and `ParaLayout` [crates/layout/src/hit.rs:48-59]().
* `ObjectHit`: Represents a placed picture, shape, or text box with rotation/spin, bounds, and unspinning utilities [crates/layout/src/hit.rs:62-75]().
* `ObjectIndex`: Caches object positions by document position to accelerate page-hinted lookups [crates/layout/src/hit.rs:79-88]().

Coordinate lookups query page items and text boxes via helper routines such as `text_at` and `all_objects` to determine the active story and offset [crates/layout/src/hit.rs:136-173]().

Sources:
- `crates/layout/src/hit.rs`

---

## 4. Caret Geometry and Vertical Navigation

Caret rendering and vertical navigation rely on mapping character offsets to structural bounding boxes on specific pages.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["DocumentCaretPositionPos"] --> B["PageIndexAndOffsetHint"]
        C["MouseCoordinatesXY"] --> D["TargetPageAndStory"]
    end
    subgraph CodeEntitySpace
        B --> E["DocLayout::caret_on(pos, page_hint)"]
        E --> F["DocLayout::pieces(story, path, page_hint)"]
        F --> G["ParaLayout::line_of(pos.off)"]
        G --> H["ParaLayout::x_of(li, pos.off)"]
        H --> I["CaretStruct"]
        
        D --> J["DocLayout::hit(page, x, y, story)"]
        J --> K["text_at(p, index, x, y)"]
        K --> L["ParaLayout::off_at_x(...)"]
        L --> M["ResolvedPos"]
    end

    classDef default stroke:#000,fill:#physema;
```
*Figure 2: Two-way mapping between document positions (`Pos`), carets, and viewport coordinates.*

Sources:
- `crates/layout/src/hit.rs`

---

## 5. Floating Objects, Contours, and Textboxes

Floating objects, text wrap contours, and linked text boxes interact directly with the layout and hit-testing engines to govern text flow and boundary exclusion.

* `Contour`: Computes Tight and Through wrapping outlines around floating objects based on polygonal geometry or alpha transparency grids [crates/layout/src/contour.rs:19-30](). It provides `Contour::occupied` to determine which horizontal bands are blocked by the float [crates/layout/src/contour.rs:79-133]().
* `Chains`: Manages linked text box chains where text flows sequentially from one shape ID to the next [crates/layout/src/textbox.rs:20-28]().
* `box_items` and `fitted_height`: Compute inner text layouts, vertical alignments, and auto-fit heights for shapes serving as text boxes [crates/layout/src/textbox.rs:100-142]().
* `float_rect`: Calculates floating object positions relative to page margins, columns, or anchor points [crates/layout/src/floats.rs:63-105]().

Sources:
- `crates/layout/src/contour.rs`
- `crates/layout/src/floats.rs`
- `crates/layout/src/textbox.rs`

---

# Page: Editing Engine

# Editing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/table.rs](crates/doc/src/table.rs)
- [crates/engine/src/cmd/column.rs](crates/engine/src/cmd/column.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/table.rs](crates/engine/src/cmd/table.rs)
- [crates/engine/src/io.rs](crates/engine/src/io.rs)
- [crates/engine/src/io_ext.rs](crates/engine/src/io_ext.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)

</details>



The `wordcraft-engine` crate serves as the central operational layer of WordCraft, managing editing sessions, command execution, undo/redo history, state coordination, and file persistence. It connects external frontends—such as the egui desktop app, web interface, CLI, and MCP servers—with the core document model (`wordcraft-doc`) and layout engine (`wordcraft-layout`) [crates/engine/src/lib.rs:1-6](). 

Everything in the editing environment is modeled as a command, ensuring that user actions, macro recordings, scriptable CLI invocations, and agent tools share an identical execution path [crates/engine/src/lib.rs:3-6](). For deep technical details, refer to the child pages below:
- [Session, Selection and Undo History](#4.1) — Session struct, ViewState, Selection, snapshots/checkpointing, macro recording, protection, layout caching.
- [Command Catalog and Dispatch](#4.2) — Command specs, ids, shortcuts, catalog.rs, cmd/mod dispatch, hostile-params safety and test harness.
- [File I/O and Sample Documents](#4.3) — engine io.rs/io_ext.rs load & save paths, format dispatch, file access roots, sample document generator, file/view commands.
- [Language Packs, Recovery and Printing](#4.4) — proof.packs catalog/download backends and consent model, autosave/crash recovery store, print pipeline across engine, UI and native spoolers.

Diagram: Session Command Dispatch Pipeline
```mermaid
graph TD
    UI["Frontend / egui / MCP"] -->|Calls run()| Sess["Session [crates/engine/src/session.rs:48-134]"]
    Sess --> Reg["Registry [crates/engine/src/lib.rs:141-173]"]
    Reg --> Spec["CommandSpec [crates/engine/src/lib.rs:97-111]"]
    Spec --> Doc["Document [crates/doc]"]
    Sess --> Cache["LayoutCache [crates/layout]"]
```
*Sources: [crates/engine/src/session.rs:48-134](), [crates/engine/src/lib.rs:97-173]()*

---

## Session, Selection and Undo History

The editing session is encapsulated by the `Session` struct, which maintains the active `Document`, cursor `Selection`, view configuration (`ViewState`), clipboard buffers, and layout caches [crates/engine/src/session.rs:48-116](). Selections track an anchor and a focus position to define a range or a collapsed caret [crates/engine/src/session.rs:33-33](). 

Undo and redo histories are managed via internal checkpoint structures (`Undo`) up to a maximum depth defined by `UNDO_LIST_MAX` [crates/engine/src/session.rs:33-33](). Continuous typing is coalesced automatically, while dragging actions utilize delta joining to optimize memory overhead [crates/engine/src/session.rs:98-117](). 

For full implementation details on view states, checkpoint mechanics, layout caching, and macro recording, see [Session, Selection and Undo History](#4.1).

*Sources: [crates/engine/src/session.rs:33-117]()*

---

## Command Catalog and Dispatch

The engine operates on a strict design tenet: **Everything is a command** [crates/engine/src/lib.rs:3-6](). Every user-facing action is defined as a `CommandSpec` possessing a stable string ID (e.g., `format.bold`, `insert.table`), a human-readable label, ribbon or menu categorization, portable keyboard shortcuts, and parameter schemas [crates/engine/src/lib.rs:97-111](). 

Command lookup and dispatch are coordinated by the `Registry` structure [crates/engine/src/lib.rs:141-173](). The `p` utility submodule provides robust, safe parameter extraction helpers (such as `p::str`, `p::f32`, and `p::req_str`) to guard against malformed payload inputs from control channels or AI agents [crates/engine/src/lib.rs:175-189]().

Diagram: Command Parsing and Execution Path
```mermaid
graph TD
    Input["JSON / Shortcut / UI Action"] --> Dispatch["Session::run()"]
    Dispatch --> RegLook["Registry::get() [crates/engine/src/lib.rs:154-156]"]
    RegLook --> SpecRun["CommandSpec::run [crates/engine/src/lib.rs:110]"]
    SpecRun --> ParamExt["p::req_str / p::f32 [crates/engine/src/lib.rs:181-188]"]
    ParamExt --> Mutate["Modify Document / State"]
```
*Sources: [crates/engine/src/lib.rs:110-188]*

For details on individual command modules, shortcut bindings, parameter safety wrappers, and testing harnesses, see [Command Catalog and Dispatch](#4.2).

*Sources: [crates/engine/src/lib.rs:3-189]()*

---

## File I/O and Sample Documents

File loading and serialization are managed within the engine's I/O modules (`io.rs` and `io_ext.rs`), handling format dispatching across WordprocessingML (DOCX), legacy formats (`wordcraft-docbin`), plain text, and layout inspection dumps [crates/engine/src/io.rs:9-34](), [crates/engine/src/io_ext.rs:7-44](). The engine also embeds a sample document generator (`sample.rs`) capable of instantiating rich, multi-section pre-styled documents with tables, callouts, and images to facilitate immediate testing and user onboarding [crates/engine/src/lib.rs:24-24]().

Diagram: Format Dispatch and I/O Routing
```mermaid
graph TD
    Load["open_bytes() [crates/engine/src/io.rs:146-148]"] --> Ext["ext_of() [crates/engine/src/io.rs:42-45]"]
    Ext --> Docx["wordcraft_docx [crates/engine/src/io_ext.rs:9]"]
    Ext --> DocBin["wordcraft_docbin [crates/engine/src/io_ext.rs:10]"]
    Ext --> Formats["wordcraft_formats [crates/engine/src/io_ext.rs:14]"]
    Docx --> Doc["Document [crates/doc]"]
    DocBin --> Doc
    Formats --> Doc
```
*Sources: [crates/engine/src/io.rs:42-148](), [crates/engine/src/io_ext.rs:7-21]()*

For comprehensive coverage of load/save pipelines, format auto-detection, sample generation routines, and file-related commands, see [File I/O and Sample Documents](#4.3).

*Sources: [crates/engine/src/io.rs:9-34](), [crates/engine/src/io_ext.rs:7-44]()*

---

## Language Packs, Recovery and Printing

The engine coordinates localized proofing catalogs, download backends, and consent models via `wordcraft-proof` integration (`packs.rs`) [crates/engine/src/lib.rs:19-19](). Crash resilience and autosave states are managed through the recovery store (`recovery.rs`) [crates/engine/src/lib.rs:22-22](), ensuring that uncommitted editing increments are periodically checkpointed to disk. Furthermore, the print pipeline (`print.rs`) bridges core layout output across the engine, UI rendering, and native spoolers [crates/engine/src/lib.rs:21-21]().

For details on proofing dictionaries, consent flows, crash recovery routines, and print pipelines, see [Language Packs, Recovery and Printing](#4.4).

*Sources: [crates/engine/src/lib.rs:19-22]()*

---

# Page: Session, Selection and Undo History

# Session, Selection and Undo History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/control.rs](crates/doc/src/control.rs)
- [crates/doc/src/edit.rs](crates/doc/src/edit.rs)
- [crates/doc/src/edit/tests.rs](crates/doc/src/edit/tests.rs)
- [crates/doc/src/table.rs](crates/doc/src/table.rs)
- [crates/doc/src/tests.rs](crates/doc/src/tests.rs)
- [crates/docx/src/read/chunk.rs](crates/docx/src/read/chunk.rs)
- [crates/docx/tests/it/alt_chunks.rs](crates/docx/tests/it/alt_chunks.rs)
- [crates/engine/src/cmd/column.rs](crates/engine/src/cmd/column.rs)
- [crates/engine/src/cmd/controls.rs](crates/engine/src/cmd/controls.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/protect.rs](crates/engine/src/cmd/protect.rs)
- [crates/engine/src/cmd/protect/tests.rs](crates/engine/src/cmd/protect/tests.rs)
- [crates/engine/src/cmd/table.rs](crates/engine/src/cmd/table.rs)
- [crates/engine/src/io.rs](crates/engine/src/io.rs)
- [crates/engine/src/io_ext.rs](crates/engine/src/io_ext.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/src/session/layout.rs](crates/engine/src/session/layout.rs)
- [crates/engine/src/session/snapshot.rs](crates/engine/src/session/snapshot.rs)
- [crates/engine/src/snapshot.rs](crates/engine/src/snapshot.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/ui-egui/src/app.rs](crates/ui-egui/src/app.rs)
- [crates/ui-egui/src/app/fonts.rs](crates/ui-egui/src/app/fonts.rs)
- [crates/ui-egui/src/app/frame.rs](crates/ui-egui/src/app/frame.rs)
- [crates/ui-egui/src/app/input.rs](crates/ui-egui/src/app/input.rs)
- [crates/ui-egui/src/dialogs/dialogs_refs/sources.rs](crates/ui-egui/src/dialogs/dialogs_refs/sources.rs)
- [crates/ui-egui/src/windows.rs](crates/ui-egui/src/windows.rs)

</details>



The `wordcraft-engine` crate manages the central editing session state, user selections, command dispatches, macro recording, document protection, and undo/redo histories. The primary structure governing this lifecycle is the `Session` struct defined in `crates/engine/src/session.rs`.

---

## 1. The `Session` Struct and Core State

The `Session` struct aggregates the live document model, caret/selection pointers, view configurations, clipboards, find/replace states, layout structures, and command history stacks [crates/engine/src/session.rs:48-134]().

Key fields include:
- `doc`: The active document model (`Document`) [crates/engine/src/session.rs:49]().
- `sel`: The current text selection (`Selection`) [crates/engine/src/session.rs:50]().
- `view`: Presentation properties (`ViewState`) [crates/engine/src/session.rs:51]().
- `pending`: Unapplied character formatting picked when the caret is collapsed, applied to the next typed characters [crates/engine/src/session.rs:53]().
- `clipboard` and `clipboard_text`: Internal fragment clipboard and plain-text mirror [crates/engine/src/session.rs:66-70]().
- `history` and `redo`: Stacks containing prior document and selection states for undo and redo operations [crates/engine/src/session.rs:96-101]().
- `protect_facts`: Cached evaluation of document editing and formatting restrictions [crates/engine/src/session.rs:131-132]().

Diagram: Session Architecture (Natural Language to Code Entity Space)
```mermaid
graph TD
    Session["Session struct (crates/engine/src/session.rs:48)"] --> Document["Document model (crates/engine/src/session.rs:49)"]
    Session --> Selection["Selection state (crates/engine/src/session.rs:50)"]
    Session --> ViewState["ViewState config (crates/engine/src/session.rs:51)"]
    Session --> UndoHistory["Undo/Redo stacks (crates/engine/src/session.rs:96)"]
    Session --> ProtectFacts["Protect Facts (crates/engine/src/session.rs:131)"]

    Sources: crates/engine/src/session.rs:48-134
```

Sources: `crates/engine/src/session.rs:48-134`

---

## 2. Selection Model

Selections are represented by `Selection` (re-exported from `doc_state` in `crates/engine/src/session.rs:33`), consisting of an `anchor` (where the selection started) and a `focus` (where the active caret resides). Both are positioned using `Pos` structures identifying block offsets or story paths [crates/doc/src/edit.rs:136-138]().

Methods on `Selection`:
- `Selection::is_collapsed()`: Returns `true` if the anchor equals the focus.
- `Selection::ordered()`: Normalizes selection boundaries into document order.

Sources: `crates/engine/src/session.rs:33`, `crates/doc/src/edit.rs:136-138`

---

## 3. ViewState Configuration

The `ViewState` struct holds UI-level settings modified by the ribbon's View tab, status bar, and accessibility controls [crates/engine/src/session.rs:42](). It manages zoom levels, `ViewMode` (Print, Web, Outline), read mode, focus mode, non-printing character marks, rulers, gridlines, side navigation panes, comment panes, multi-page layouts, and dark mode preferences.

Sources: `crates/engine/src/session.rs:42`

---

## 4. Undo/Redo Architecture and Checkpointing

Mutating editing operations record state changes into private `Undo` structures containing snapshots of document states and prior selections [crates/engine/src/session.rs:34](). The undo and redo stacks (`history` and `redo`) store `Arc<Undo>` elements to allow cheap snapshotting and state rollback [crates/engine/src/session.rs:96-101]().

### Typing Coalescing and Command Joining
To prevent every keystroke from generating an individual undo step, sequential typing operations are coalesced [crates/engine/src/session.rs:103-117]().
- `typing_open` tracks whether an active typing session is in progress [crates/engine/src/session.rs:103]().
- `join_next` forces the next mutating command to join the existing undo step (utilized across mouse drag frames) [crates/engine/src/session.rs:105]().
- Undo depth is capped by `UNDO_LIST_MAX` [crates/engine/src/session.rs:33]().

Diagram: Undo/Redo Dispatch and State Flow (Natural Language to Code Entity Space)
```mermaid
sequenceDiagram
    participant User as User / UI
    participant Session as Session (crates/engine/src/session.rs:48)
    participant UndoStack as Undo History (crates/engine/src/session.rs:96)
    participant Command as Command Dispatch (crates/engine/src/cmd/edit.rs:42)

    User->>Command: Dispatch edit.undo
    Command->>Session: s.undo()
    Session->>UndoStack: Pop last Arc<Undo> state
    UndoStack-->>Session: Restore Document & Selection
    Session-->>Command: Return updated sel_result(s)
    Command-->>User: Command result JSON

    Sources: crates/engine/src/session.rs:96-101, crates/engine/src/cmd/edit.rs:42-48
```

Sources: `crates/engine/src/session.rs:33`, `crates/engine/src/session.rs:96-117`, `crates/engine/src/cmd/edit.rs:42-48`

---

## 5. Layout Caching and Performance

Performance during rendering and hit-testing is maintained through layout caching mechanisms. The layout crate provides `LayoutCache` and `DocLayout` [crates/engine/src/session.rs:9]() to avoid full document pagination passes on minor edits by caching structural line breaks and layout geometries.

Sources: `crates/engine/src/session.rs:9`

---

## 6. Protection and Restrict Editing

Document protection rules (Restrict Editing, Review tab) are enforced directly within `Session::run` and evaluated against `protect_facts` [crates/engine/src/session.rs:131-132](). Commands violating protection policies or locked style restrictions are intercepted and rejected with `CmdError::Disabled` or rolled back if edits occur outside permitted exception regions (`w:permStart`) [crates/engine/src/cmd/protect.rs:1-8]().

Sources: `crates/engine/src/session.rs:131-132`, `crates/engine/src/cmd/protect.rs:1-8`

---

# Page: Command Catalog and Dispatch

# Command Catalog and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/table.rs](crates/doc/src/table.rs)
- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/engine/src/cmd/column.rs](crates/engine/src/cmd/column.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/table.rs](crates/engine/src/cmd/table.rs)
- [crates/engine/src/io.rs](crates/engine/src/io.rs)
- [crates/engine/src/io_ext.rs](crates/engine/src/io_ext.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [docs/parity-checklist.md](docs/parity-checklist.md)

</details>



## Purpose and Scope

The `wordcraft-engine` crate implements a command-driven editing architecture where every user action—from typing characters to updating a table of contents—is represented as a command executed against a session state. This section covers the command catalog structure (`crates/engine/src/catalog.rs`), the dispatch mechanism housed in `crates/engine/src/lib.rs` and `crates/engine/src/cmd/mod.rs`, command parameter safety, and test harnesses verifying command integrity across 150+ distinct operations.

For specific command modules, see the child pages:
- [Text, Paragraph and Format Commands](#4.2.1) — edit/caret/text/para/format/page/view command modules, typing tests, autoformat, paste, column selection.
- [References, Review and Tools Commands](#4.2.2) — TOC, footnotes/endnotes, captions, cross-references, index, field updates, table formulas; review/tracked changes; tools, citations, mailings, speech.
- [Tables, Objects and Drawing Commands](#4.2.3) — Table structure/resize/mouse/draw commands, insert and objects commands, shapes, ink, charts and WordArt plumbing.

---

## 1. Command Registry, Specifications, and Catalog

The command subsystem aggregates discrete functional domains into a unified command registry via `cmd::registry()` [crates/engine/src/lib.rs:141-173](). Each command domain (e.g., text editing, paragraph formatting, references, review tools) exposes a `specs()` function returning a vector of `CommandSpec` structures. 

The word-processor feature catalog in `crates/engine/src/catalog.rs` maps incumbent ribbon and menu command feature names to internal command IDs, which are compared against the live registry via `cargo xtask parity` to generate feature parity metrics [crates/engine/src/catalog.rs:1-12](). Each `CommandSpec` encapsulates metadata including a unique string identifier (e.g., `"file.open"`), a user-facing label, ribbon placement path, default keyboard shortcuts, and expected JSON parameter schemas [crates/engine/src/lib.rs:96-138]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1[""Insert Table of Contents""]
        NL2[""Apply Bold Formatting""]
        NL3[""Open Document""]
    end

    subgraph "CodeEntitySpace"
        Cat[""catalog.rs CATALOG""]
        Reg[""Registry::new()""]
        RefSpecs[""references::specs()""]
        FmtSpecs[""format::specs()""]
        FileSpecs[""file::specs()""]
        SpecToc[""CommandSpec: references.toc""]
        SpecBold[""CommandSpec: format.bold""]
        SpecOpen[""CommandSpec: file.open""]
    end

    NL1 --> Cat
    NL2 --> Cat
    NL3 --> Cat
    
    Cat --> Reg
    Reg --> RefSpecs
    Reg --> FmtSpecs
    Reg --> FileSpecs
    RefSpecs --> SpecToc
    FmtSpecs --> SpecBold
    FileSpecs --> SpecOpen
```
*Figure 1: Bridging natural language catalog entries to `CommandSpec` definitions within the engine registry.*

Sources: `crates/engine/src/catalog.rs:1-12](), `crates/engine/src/lib.rs:96-173]()

---

## 2. Command Dispatch and Execution Flow

When an action is triggered, the engine receives a command identifier and a JSON `serde_json::Value` payload. The dispatcher resolves the command spec through the `Registry`, validates parameters using helper utilities in module `p` [crates/engine/src/lib.rs:175-189](), and applies transactional changes to the active `Session` and `Document`.

```mermaid
graph TD
    Call[""Session::run(id, params)""] --> Lookup[""Registry::get(id)""]
    Lookup --> CheckSpec[""CommandSpec handler""]
    CheckSpec --> ParseParams[""p::req_str / p::f32""]
    ParseParams --> MutateDoc[""Document Mutation / Session State Update""]
    MutateDoc --> Res[""CmdResult (Value)""]
    
    subgraph "crates/engine/src/lib.rs"
        Call
        Lookup
        CheckSpec
        Res
    end
```
*Figure 2: Execution lifecycle of a command passing through `Session::run` and registry lookups.*

Common utilities provided across command handlers include selection management, coordinate parsing, and revision generation, ensuring that all frontends (desktop, web, CLI, and MCP) invoke identical execution pipelines [crates/engine/src/lib.rs:1-12]().

Sources: `crates/engine/src/lib.rs:1-189]()

---

## 3. Child Pages Overview

As an architectural parent page, `crates/engine/src/cmd/` delegates specific command group implementations to designated child modules:

- **Text, Paragraph and Format Commands ([Text, Paragraph and Format Commands](#4.2.1))**: Details text insertion, caret movement, block manipulation, paragraph indent/spacing settings, character styling (bold, italic, fonts), and design layout overrides.
- **References, Review and Tools Commands ([References, Review and Tools Commands](#4.2.2))**: Covers table of contents generation and updating, footnotes and endnotes, captions, field updates, tracked changes, citations, and auxiliary tools.
- **Tables, Objects and Drawing Commands ([Tables, Objects and Drawing Commands](#4.2.3))**: Outlines table structure manipulation, cell merging/splitting, sizing, drawing tools, shape rendering, and embedded object plumbing.

For granular parameter specifications, implementation functions, and domain behaviours, consult the linked child sections.

Sources: `crates/engine/src/lib.rs:96-138]()

---

## 4. Hostile-Params Safety and Test Harness

The engine features rigorous test suites [crates/engine/src/tests.rs:131-152]() that ensure command safety against malformed parameters, unexpected states, and duplicate identifier collisions. 

Key validation rules enforced by the test harness include:
- **Uniqueness**: All registered commands must possess distinct string IDs, with the total catalog exceeding 150 commands verified by `every_command_has_unique_id` [crates/engine/src/tests.rs:131-139]().
- **Shortcut Disambiguation**: Keyboard shortcuts must map to single commands without unintended shadowing, checked via `every_shortcut_runs_one_command` [crates/engine/src/tests.rs:141-152]().
- **Parameter Bounds**: Input parameters are strictly validated and clamped (e.g., undo depth limits, column block bounds, table cell counts) to prevent memory exhaustion or panics from hostile input [crates/engine/src/cmd/edit.rs:12-28]().

Sources: `crates/engine/src/tests.rs:131-152](), `crates/engine/src/cmd/edit.rs:12-28]()

---

# Page: Text, Paragraph and Format Commands

# Text, Paragraph and Format Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/engine/src/cmd/caret.rs](crates/engine/src/cmd/caret.rs)
- [crates/engine/src/cmd/find_pattern.rs](crates/engine/src/cmd/find_pattern.rs)
- [crates/engine/src/cmd/format.rs](crates/engine/src/cmd/format.rs)
- [crates/engine/src/cmd/outline.rs](crates/engine/src/cmd/outline.rs)
- [crates/engine/src/cmd/page.rs](crates/engine/src/cmd/page.rs)
- [crates/engine/src/cmd/page/tests.rs](crates/engine/src/cmd/page/tests.rs)
- [crates/engine/src/cmd/para.rs](crates/engine/src/cmd/para.rs)
- [crates/engine/src/cmd/paste.rs](crates/engine/src/cmd/paste.rs)
- [crates/engine/src/cmd/review.rs](crates/engine/src/cmd/review.rs)
- [crates/engine/src/cmd/table_draw.rs](crates/engine/src/cmd/table_draw.rs)
- [crates/engine/src/cmd/table_mouse.rs](crates/engine/src/cmd/table_mouse.rs)
- [crates/engine/src/cmd/table_mouse/tests.rs](crates/engine/src/cmd/table_mouse/tests.rs)
- [crates/engine/src/cmd/table_resize.rs](crates/engine/src/cmd/table_resize.rs)
- [crates/engine/src/cmd/table_resize/tests.rs](crates/engine/src/cmd/table_resize/tests.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)
- [crates/engine/src/cmd/text/autoformat.rs](crates/engine/src/cmd/text/autoformat.rs)
- [crates/engine/src/cmd/text/delete.rs](crates/engine/src/cmd/text/delete.rs)
- [crates/engine/src/cmd/text/enter_tab.rs](crates/engine/src/cmd/text/enter_tab.rs)
- [crates/engine/src/cmd/text/unicode.rs](crates/engine/src/cmd/text/unicode.rs)
- [crates/engine/src/cmd/tools.rs](crates/engine/src/cmd/tools.rs)
- [crates/engine/src/cmd/view.rs](crates/engine/src/cmd/view.rs)
- [crates/engine/src/tests/typing.rs](crates/engine/src/tests/typing.rs)
- [crates/ui-egui/src/ruler_tabs.rs](crates/ui-egui/src/ruler_tabs.rs)
- [crates/ui-egui/src/table_mouse.rs](crates/ui-egui/src/table_mouse.rs)
- [crates/ui-egui/src/table_mouse/tests.rs](crates/ui-egui/src/table_mouse/tests.rs)
- [crates/ui-egui/src/table_resize.rs](crates/ui-egui/src/table_resize.rs)
- [crates/ui-egui/src/table_resize/tests.rs](crates/ui-egui/src/table_resize/tests.rs)
- [crates/ui-egui/src/table_ruler.rs](crates/ui-egui/src/table_ruler.rs)
- [docs/typing-parity.md](docs/typing-parity.md)

</details>



## Purpose and Scope
This page details the command registry modules under `crates/engine/src/cmd/` that handle core user actions: caret navigation and selection (`caret.rs`), text typing and deletion (`text.rs`), character formatting (`format.rs`), paragraph formatting and lists (`para.rs`), page-level layout setup (`page.rs`), and view settings (`view.rs`). These modules define `CommandSpec` instances mapping keyboard shortcuts, ribbon actions, and control protocol requests to document mutations within the editing engine session.

Sources: `crates/engine/src/cmd/caret.rs:1-73`, `crates/engine/src/cmd/text.rs:23-59`, `crates/engine/src/cmd/format.rs:17-124`, `crates/engine/src/cmd/para.rs:29-30`, `crates/engine/src/cmd/page.rs:13-92`, `crates/engine/src/cmd/view.rs:16-116`

---

## 1. Caret Movement and Navigation (`caret.rs`)
Navigation and selection mechanics reside in `crates/engine/src/cmd/caret.rs`. Commands modify the session's `Selection` state (`s.sel`), support extending selections via the `extend` parameter, and leverage layout information for vertical and bidirectional movement.

Key specifications like `caret.left`, `caret.right`, `caret.wordLeft`, `caret.wordRight`, and line/paragraph jumps are defined in `crates/engine/src/cmd/caret.rs:12-58`. The helper function `mv` [crates/engine/src/cmd/caret.rs:88-95]() handles general movement by clearing horizontal goal caches (`s.goal_x`) and updating the session selection. Vertical movement uses `vert` to query layout line coordinates, while bidirectional paragraphs rely on `visual_lr` [crates/engine/src/cmd/caret.rs:127-143]() to step across visual clusters.

```mermaid
graph TD
    "NaturalLanguage" -->|"Mod+Left / Alt+Left"| caretWordLeft["caret.wordLeft"]
    "NaturalLanguage" -->|"Up / Down"| caretVert["caret.up / caret.down"]
    caretWordLeft -->|Calls| wordLeftFunc["caret::word_left()"]
    caretVert -->|Calls| vertFunc["caret::vert()"]
    wordLeftFunc -->|Updates| SessionSelection["Session.sel"]
    vertFunc -->|Updates| SessionSelection
```
*Figure 1: Natural Language Navigation Mapping to Code Entities*
Sources: `crates/engine/src/cmd/caret.rs:12-58`, `crates/engine/src/cmd/caret.rs:88-95`, `crates/engine/src/cmd/caret.rs:127-143`

Sources: `crates/engine/src/cmd/caret.rs:1-496`

---

## 2. Text Input, Typing Parity, and AutoFormat (`text.rs`)
Text-entry commands, breaks, symbols, and deletion primitives are managed by `crates/engine/src/cmd/text.rs`. The module registers specifications such as `text.insert`, `text.newParagraph`, `text.lineBreak`, `text.pageBreak`, `text.tab`, `text.backspace`, and unicode/symbol insertion commands [crates/engine/src/cmd/text.rs:23-59]().

Typing behaviour is rigorously tested against Microsoft Word parity standards in `crates/engine/src/tests/typing.rs:1-175` and documented in `docs/typing-parity.md:1-37`. For instance, typing `=rand()` or `=lorem()` at the end of a paragraph expands into sample text blocks upon pressing Enter [crates/engine/src/tests/typing.rs:57-89](). AutoFormat rules automatically format quotes, dashes, and lists as characters are streamed through `text.insert`.

```mermaid
graph TD
    "NaturalLanguage" -->|"Keypress / text.insert"| textInsert["text::insert()"]
    textInsert -->|Checks AutoFormat| autoformatSub["autoformat::insert"]
    autoformatSub -->|Mutates Story| DocMut["Document::insert_text()"]
    DocMut -->|Updates| SessionState["Session"]
```
*Figure 2: Text Insertion and AutoFormat Pipeline*
Sources: `crates/engine/src/cmd/text.rs:23-30`, `crates/engine/src/tests/typing.rs:57-89`

Sources: `crates/engine/src/cmd/text.rs:1-60`, `crates/engine/src/tests/typing.rs:1-3713`, `docs/typing-parity.md:1-37`

---

## 3. Character Formatting Commands (`format.rs`)
Character-level font styling, sizing, weight, color, and text effects are governed by `crates/engine/src/cmd/format.rs`. 

Commands such as `format.bold`, `format.italic`, and `format.strikethrough` invoke toggle utilities [crates/engine/src/cmd/format.rs:19-32]() to mutate `CharProps` layers. Specialized shortcuts like `format.highlight` handle highlighter toggles, checking complete target scopes even across mixed selections (`#4085`) as outlined in `docs/typing-parity.md:11-26`.

```mermaid
graph TD
    "NaturalLanguage" -->|"Mod+B (Bold)"| formatBold["format.bold"]
    formatBold -->|Invokes| toggleHelper["toggle()"]
    toggleHelper -->|Resolves Range| charProps["CharProps"]
    charProps -->|Updates| DocumentState["Session.doc"]
```
*Figure 3: Character Formatting Execution Flow*
Sources: `crates/engine/src/cmd/format.rs:17-45`, `docs/typing-parity.md:11-26`

Sources: `crates/engine/src/cmd/format.rs:1-1025`, `docs/typing-parity.md:1-37`

---

## 4. Paragraph Formatting, Lists, and Styles (`para.rs`)
Paragraph layout settings, indentation, alignment, line spacing, outline levels, and numbering lists are implemented in `crates/engine/src/cmd/para.rs`.

Key command specifications include:
- Alignment commands (`para.alignLeft`, `para.alignCenter`, `para.alignRight`, `para.justify`, `para.distribute`) mapping directly to `Align` variants [crates/engine/src/cmd/para.rs:31-35]().
- Indentation adjustments (`para.indent`, `para.outdent`, `para.hangingIndent`) [crates/engine/src/cmd/para.rs:56-74]().
- Line and paragraph spacing configuration (`para.lineSpacing`, `para.spacing`) [crates/engine/src/cmd/para.rs:91-118]().
- Style management and list hierarchy controls in submodules `styles.rs`, `lists.rs`, and `outline.rs`.

Sources: `crates/engine/src/cmd/para.rs:1-266`

---

## 5. Page Setup, Layout, and View Commands (`page.rs`, `view.rs`)
Page geometry and display options are managed by `crates/engine/src/cmd/page.rs` and `crates/engine/src/cmd/view.rs`.

- `page.rs` handles margins, page size, orientation, multi-column sections, breaks, line numbering, and document grids via `SectionProps` mutations [crates/engine/src/cmd/page.rs:13-92]().
- `view.rs` configures viewport representations such as `view.printLayout`, `view.draft`, `view.outline`, zoom controls, rulers, gridlines, and navigation panes [crates/engine/src/cmd/view.rs:16-116]().

Sources: `crates/engine/src/cmd/page.rs:1-770`, `crates/engine/src/cmd/view.rs:1-319`

---

# Page: References, Review and Tools Commands

# References, Review and Tools Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/collate.rs](crates/doc/src/collate.rs)
- [crates/doc/src/locale_number.rs](crates/doc/src/locale_number.rs)
- [crates/engine/src/cmd/citations.rs](crates/engine/src/cmd/citations.rs)
- [crates/engine/src/cmd/citations/cross_refs.rs](crates/engine/src/cmd/citations/cross_refs.rs)
- [crates/engine/src/cmd/citations/generated.rs](crates/engine/src/cmd/citations/generated.rs)
- [crates/engine/src/cmd/citations/tests.rs](crates/engine/src/cmd/citations/tests.rs)
- [crates/engine/src/cmd/fields.rs](crates/engine/src/cmd/fields.rs)
- [crates/engine/src/cmd/index.rs](crates/engine/src/cmd/index.rs)
- [crates/engine/src/cmd/insert/header_footer.rs](crates/engine/src/cmd/insert/header_footer.rs)
- [crates/engine/src/cmd/insert/items.rs](crates/engine/src/cmd/insert/items.rs)
- [crates/engine/src/cmd/insert/links.rs](crates/engine/src/cmd/insert/links.rs)
- [crates/engine/src/cmd/insert/objects.rs](crates/engine/src/cmd/insert/objects.rs)
- [crates/engine/src/cmd/mailings.rs](crates/engine/src/cmd/mailings.rs)
- [crates/engine/src/cmd/mailings/filter.rs](crates/engine/src/cmd/mailings/filter.rs)
- [crates/engine/src/cmd/mailings/labels.rs](crates/engine/src/cmd/mailings/labels.rs)
- [crates/engine/src/cmd/mailings/merge.rs](crates/engine/src/cmd/mailings/merge.rs)
- [crates/engine/src/cmd/mailings/recipients.rs](crates/engine/src/cmd/mailings/recipients.rs)
- [crates/engine/src/cmd/mailings/tests.rs](crates/engine/src/cmd/mailings/tests.rs)
- [crates/engine/src/cmd/options.rs](crates/engine/src/cmd/options.rs)
- [crates/engine/src/cmd/references.rs](crates/engine/src/cmd/references.rs)
- [crates/engine/src/cmd/references/fields.rs](crates/engine/src/cmd/references/fields.rs)
- [crates/engine/src/cmd/references/notes.rs](crates/engine/src/cmd/references/notes.rs)
- [crates/engine/src/cmd/references/properties.rs](crates/engine/src/cmd/references/properties.rs)
- [crates/engine/src/cmd/references/toc.rs](crates/engine/src/cmd/references/toc.rs)
- [crates/engine/src/cmd/review/changes.rs](crates/engine/src/cmd/review/changes.rs)
- [crates/engine/src/cmd/review/comments.rs](crates/engine/src/cmd/review/comments.rs)
- [crates/engine/src/cmd/review/proofing.rs](crates/engine/src/cmd/review/proofing.rs)
- [crates/engine/src/cmd/review/tests.rs](crates/engine/src/cmd/review/tests.rs)
- [crates/engine/src/cmd/speech.rs](crates/engine/src/cmd/speech.rs)
- [crates/engine/src/cmd/table_formula.rs](crates/engine/src/cmd/table_formula.rs)
- [crates/engine/src/cmd/tools/actions.rs](crates/engine/src/cmd/tools/actions.rs)
- [crates/engine/src/cmd/tools/autocorrect.rs](crates/engine/src/cmd/tools/autocorrect.rs)
- [crates/engine/src/cmd/tools/compare.rs](crates/engine/src/cmd/tools/compare.rs)
- [crates/engine/src/cmd/tools/inspect.rs](crates/engine/src/cmd/tools/inspect.rs)
- [crates/engine/src/cmd/tools/specs.rs](crates/engine/src/cmd/tools/specs.rs)
- [crates/engine/src/cmd/tools/tests.rs](crates/engine/src/cmd/tools/tests.rs)
- [crates/engine/src/cmd/tools/typing.rs](crates/engine/src/cmd/tools/typing.rs)
- [crates/engine/src/cmd/user_templates.rs](crates/engine/src/cmd/user_templates.rs)
- [crates/engine/src/speech.rs](crates/engine/src/speech.rs)
- [crates/engine/src/speech/tests.rs](crates/engine/src/speech/tests.rs)
- [crates/layout/src/fields.rs](crates/layout/src/fields.rs)
- [crates/ui-egui/src/proofing_pane.rs](crates/ui-egui/src/proofing_pane.rs)
- [docs/spelling-review.md](docs/spelling-review.md)

</details>



## Purpose and Scope

This page documents the technical implementation of advanced command modules in `wordcraft-engine`: **References** (`crates/engine/src/cmd/references.rs`), **Citations and Bibliography** (`crates/engine/src/cmd/citations.rs`), **Mailings** (`crates/engine/src/cmd/mailings.rs`), **Fields** (`crates/engine/src/cmd/fields.rs`), **Table Formulas** (`crates/engine/src/cmd/table_formula.rs`), **Review and Proofing** (`crates/engine/src/cmd/review/proofing.rs`), **Speech / Read Aloud** (`crates/engine/src/speech.rs`), and **Options/Tools** (`crates/engine/src/cmd/options.rs`). These systems handle structured document elements, automated fields, citations, mail merges, collaborative review workflows, spelling/grammar verification, and auxiliary productivity tools.

---

## 1. References, Citations, and Field Commands

The references subsystem manages structured metadata, automated tables, footnotes, endnotes, cross-references, and bibliographic citations [crates/engine/src/cmd/references.rs:1-99](), [crates/engine/src/cmd/citations.rs:1-95]().

### Table of Contents, Footnotes, and Fields
- **Table of Contents (`references.toc`)**: Scans document paragraphs for heading styles or custom outline levels via `headings()`, inserting an `InlineObject::Field` instruction [crates/engine/src/cmd/references.rs:25-49]().
- **Footnotes & Endnotes (`references.footnote`, `references.endnote`)**: Creates secondary document parts (`PartKind::Footnote` / `PartKind::Endnote`) and positions note markers within the active story [crates/engine/src/cmd/references.rs:50-56]().
- **Field Codes (`fields.rs`)**: Manages field instructions (`FieldCode`), code-to-result toggling (`fields.toggleCode`), locking (`fields.lock`), and unlinking (`fields.unlink`) [crates/engine/src/cmd/fields.rs:1-44]().
- **Table Formulas (`table_formula.rs`)**: Evaluates spreadsheet-like formulas inside table cells (`=SUM(ABOVE)`, `=B2:B4`), supporting arithmetic operations and `F9` update field re-evaluation [crates/engine/src/cmd/table_formula.rs:1-106]().

### Diagram: Natural Language Space to Code Entity Space — References & Fields
```mermaid
graph TD
    User["User Action / UI Ribbon Tab"] -->| "References > Table of Contents" | CmdToc["engine::cmd::references::specs()"]
    User -->| "Insert Citation" | CmdCite["engine::cmd::citations::specs()"]
    User -->| "F9 Update Fields" | CmdFields["engine::cmd::fields::specs()"]

    CmdToc -->| "calls" | FnInsertToc["toc::insert_toc()"]
    CmdCite -->| "calls" | FnCitation["sources::citation()"]
    CmdFields -->| "calls" | FnUpdateFields["fields::update_fields_in()"]

    FnInsertToc -->| "mutates" | DocModel["wordcraft_doc::Document"]
    FnCitation -->| "adds" | BibStruct["wordcraft_doc::Source"]
    FnUpdateFields -->| "evaluates" | LayoutFields["wordcraft_layout::fields::FieldCtx"]

    subsystem1["Natural Language Command Space"]
    subsystem2["Code Entity Space: crates/engine/src/cmd/"]
```
*Sources: [crates/engine/src/cmd/references.rs:29-99](), [crates/engine/src/cmd/citations.rs:33-95](), [crates/engine/src/cmd/fields.rs:20-44]()*

---

## 2. Mailings and Merge Commands

The mailings subsystem (`crates/engine/src/cmd/mailings.rs`) handles mail merge workflows, recipient list filtering, envelope and label creation, and placeholder replacement [crates/engine/src/cmd/mailings.rs:1-126]().

### Core Components
- **`MergeState`**: Session-level data structure tracking headers, filtered/sorted recipient rows (`rows`), raw file source (`source`), rules, and preview pointers [crates/engine/src/cmd/mailings.rs:32-47]().
- **Recipients & Data Sources**: `mailings.recipients` parses CSV, TSV, or spreadsheet workbooks (`.xlsx`, `.ods`) into structured records [crates/engine/src/cmd/mailings.rs:74-76]().
- **Filtering & Sorting**: `mailings.filterRecipients` and `mailings.sortRecipients` apply rule-based criteria (`FilterRule`, `SortKey`) to active merge records [crates/engine/src/cmd/mailings.rs:100-122]().

Sources: [crates/engine/src/cmd/mailings.rs:1-126]()

---

## 3. Review, Proofing, and Speech (Read Aloud) Commands

The review and proofing modules provide spell check, grammar checking, tracked changes, and text-to-speech synchronization [crates/engine/src/cmd/review/proofing.rs:1-148](), [crates/speech.rs:1-147](), [crates/ui-egui/src/proofing_pane.rs:1-155]().

### Spelling and Grammar Task Pane
- **`SpellingForm`**: UI state container in `wordcraft-ui-egui` holding issue metadata, context snippets, and active selections [crates/ui-egui/src/proofing_pane.rs:11-47]().
- **Proofing Engine (`proofing.rs`)**: `next_issue` and `issue_at` scan paragraph text runs against `wordcraft-proof` dictionaries, supporting point lookups and exact-range selection preservation [crates/engine/src/cmd/review/proofing.rs:57-107]().

### Read Aloud (`speech.rs`)
- **`Utterance` Queue**: Splits document stories into a sentence queue (`sentences()`), skipping citation/bibliography range fields (`is_citation_code()`) to ensure consistent speech flow across styles [crates/speech.rs:48-87]().
- **Worker Thread Integration**: Manages text-to-speech subprocesses (`say`, `espeak`, PowerShell synthesis) on a dedicated thread with speed and language adjustments [crates/speech.rs:15-19]().

### Diagram: Natural Language Space to Code Entity Space — Proofing & Speech
```mermaid
graph TD
    User["User Action / F7 Keypress"] -->| "Review > Spelling & Grammar" | CmdReview["engine::cmd::review::proofing::next_issue()"]
    User -->| "Read Aloud Command" | CmdSpeech["engine::speech::sentences()"]

    CmdReview -->| "scans paragraph" | FnParaIssues["proofing::para_issues()"]
    FnParaIssues -->| "queries" | WordcraftProof["wordcraft_proof::paragraph_issues()"]

    CmdSpeech -->| "extracts text" | FnSentences["speech::sentences()"]
    FnSentences -->| "filters citations" | FnIsCite["speech::is_citation_code()"]

    WordcraftProof -->| "returns issues" | UiProofPane["ui_egui::proofing_pane::SpellingForm"]
    FnSentences -->| "pushes utterances" | SpeechWorker["speech worker thread"]

    subsystem1["Natural Language / UI Interaction Space"]
    subsystem2["Code Entity Space: crates/engine/src/ & crates/ui-egui/"]
```
*Sources: [crates/engine/src/cmd/review/proofing.rs:45-107](), [crates/speech.rs:48-87](), [crates/ui-egui/src/proofing_pane.rs:11-47]()*

---

## 4. Options and Productivity Tools

The options module (`crates/engine/src/cmd/options.rs`) exposes programmatic and UI-driven access to application preferences [crates/engine/src/cmd/options.rs:1-125]().

### Preferences Management (`file.options`)
- **Panes**: Organizes settings into categorical panes (`PANES`: general, display, proofing, save, language, accessibility, advanced, agents) [crates/engine/src/cmd/options.rs:9-10]().
- **Author & Units**: Manages author metadata, initials (`MAX_INITIALS_CHARS`), measurement unit scaling (`wordcraft_geom::Unit`), and regional locale tags [crates/engine/src/cmd/options.rs:88-117]().
- **Custom Dictionaries**: Validates and appends custom words (`words_param`) up to `MAX_WORD_CHARS` length limits [crates/engine/src/cmd/options.rs:63-79]().

Sources: [crates/engine/src/cmd/options.rs:1-125]()

---

# Page: Tables, Objects and Drawing Commands

# Tables, Objects and Drawing Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/caret.rs](crates/engine/src/cmd/caret.rs)
- [crates/engine/src/cmd/draw.rs](crates/engine/src/cmd/draw.rs)
- [crates/engine/src/cmd/draw/tests.rs](crates/engine/src/cmd/draw/tests.rs)
- [crates/engine/src/cmd/find_pattern.rs](crates/engine/src/cmd/find_pattern.rs)
- [crates/engine/src/cmd/ink_shape.rs](crates/engine/src/cmd/ink_shape.rs)
- [crates/engine/src/cmd/ink_shape/tests.rs](crates/engine/src/cmd/ink_shape/tests.rs)
- [crates/engine/src/cmd/insert.rs](crates/engine/src/cmd/insert.rs)
- [crates/engine/src/cmd/objects.rs](crates/engine/src/cmd/objects.rs)
- [crates/engine/src/cmd/outline.rs](crates/engine/src/cmd/outline.rs)
- [crates/engine/src/cmd/table/cells.rs](crates/engine/src/cmd/table/cells.rs)
- [crates/engine/src/cmd/table/clear.rs](crates/engine/src/cmd/table/clear.rs)
- [crates/engine/src/cmd/table/convert.rs](crates/engine/src/cmd/table/convert.rs)
- [crates/engine/src/cmd/table/layout.rs](crates/engine/src/cmd/table/layout.rs)
- [crates/engine/src/cmd/table/select.rs](crates/engine/src/cmd/table/select.rs)
- [crates/engine/src/cmd/table/structure.rs](crates/engine/src/cmd/table/structure.rs)
- [crates/engine/src/cmd/table_draw.rs](crates/engine/src/cmd/table_draw.rs)
- [crates/engine/src/cmd/table_mouse.rs](crates/engine/src/cmd/table_mouse.rs)
- [crates/engine/src/cmd/table_mouse/tests.rs](crates/engine/src/cmd/table_mouse/tests.rs)
- [crates/engine/src/cmd/table_resize.rs](crates/engine/src/cmd/table_resize.rs)
- [crates/engine/src/cmd/table_resize/tests.rs](crates/engine/src/cmd/table_resize/tests.rs)
- [crates/ui-egui/src/frame.rs](crates/ui-egui/src/frame.rs)
- [crates/ui-egui/src/objects.rs](crates/ui-egui/src/objects.rs)
- [crates/ui-egui/src/objects/tests.rs](crates/ui-egui/src/objects/tests.rs)
- [crates/ui-egui/src/ruler_tabs.rs](crates/ui-egui/src/ruler_tabs.rs)
- [crates/ui-egui/src/table_mouse.rs](crates/ui-egui/src/table_mouse.rs)
- [crates/ui-egui/src/table_mouse/tests.rs](crates/ui-egui/src/table_mouse/tests.rs)
- [crates/ui-egui/src/table_resize.rs](crates/ui-egui/src/table_resize.rs)
- [crates/ui-egui/src/table_resize/tests.rs](crates/ui-egui/src/table_resize/tests.rs)
- [crates/ui-egui/src/table_ruler.rs](crates/ui-egui/src/table_ruler.rs)

</details>



## Purpose and Scope
This page details the technical implementation, data structures, and command dispatch plumbing for tables, embedded objects, shapes, drawing commands, ink strokes, charts, and WordArt within the WordCraft architecture. It covers crates `wordcraft-engine` (command processing, table plans, object arrangement, draw states) and `wordcraft-ui-egui` (canvas interaction, mouse dragging, resize handles, and UI rendering hooks).

---

## 1. Table Structure, Resize, Mouse and Draw Plumbing

Table layout and manipulation span engine command specs and UI canvas event handlers. The engine computes structural changes, column/row resize plans, and selection bounds, while the UI converts raw pointer movements into command payloads.

### Table Resize Engine Mechanics
Table resizing behavior is centralized in `[crates/engine/src/cmd/table_resize.rs:1-148]()`. When a user drags a border or the bottom-right resize handle, the engine evaluates a `ResizeTarget` structure which contains the drawn grid lines (`cols`), drawn rows (`rows`), and the specific `Edge` being manipulated:

* `Edge::Column(usize)`: Repositions a vertical grid line, governed by a `Share` strategy (`Share::Neighbour`, `Share::LeftOnly`, or `Share::Proportional`) (`[crates/engine/src/cmd/table_resize.rs:38-67]()`).
* `Edge::Row(usize)`: Adjusts the minimum height or height rule of a specific row (`[crates/engine/src/cmd/table_resize.rs:43]()`).
* `Edge::Corner`: Scales all columns and rows proportionally from the bottom-right handle (`[crates/engine/src/cmd/table_resize.rs:44]()`).

The `Plan` struct computes the delta adjustments for cell widths, row heights, and table indents before committing an undoable command step (`[crates/engine/src/cmd/table_resize.rs:98-111]()`).

### Table Mouse Interactions and Selections
Interactive table features—such as column selection bars above columns, row selection bars left of rows, cell border detection, insert buttons (`+` triggers), and floating table move handles—are handled in `[crates/engine/src/cmd/table_mouse.rs:1-131]()`. 

The core coordinate mapping classifies hits into a `Spot` enum:
* `Spot::Column(usize)`
* `Spot::Row(usize)`
* `Spot::Cell(usize, usize)`
* `Spot::InsertRow(usize)` / `Spot::InsertColumn(usize)`
* `Spot::Handle` (for moving tables as floating objects)

### UI Table Interactivity and Dragging
The UI integration layer (`[crates/ui-egui/src/table_resize.rs:1-150]()` and `[crates/ui-egui/src/table_mouse.rs:1-145]()`) manages live cursor updates, dashed preview rendering during drags, and conversion of screen coordinates to page coordinates using `page_scale()` (`[crates/ui-egui/src/table_resize.rs:78-82]()`). Releasing the pointer dispatches `table.resizeDrag`, `table.selectAt`, `table.insertAt`, or `table.moveDrag` commands.

```mermaid
title "Natural Language Space to Code Entity Space: Table Mouse & Resize Pipeline"
graph TD
  UserGesture["User Drags Table Border / Handle"] --> UIEguiTableResize["crates/ui-egui/src/table_resize.rs: pointer()"]
  UIEguiTableResize --> EngineResizeTarget["crates/engine/src/cmd/table_resize.rs: resize_target()"]
  EngineResizeTarget --> ComputePlan["ResizeTarget::plan(dx, dy, Share) -> Plan"]
  ComputePlan --> RunEngineCommand["WordApp::run_keeper_view('table.resizeDrag', params)"]
  
  UserClickSpot["User Clicks Selection/Insert Spot"] --> UIEguiTableMouse["crates/ui-egui/src/table_mouse.rs: pointer()"]
  UIEguiTableMouse --> EngineTableMouseTarget["crates/engine/src/cmd/table_mouse.rs: target_at()"]
  EngineTableMouseTarget --> DispatchCmd["WordApp::run_keeper_view('table.selectAt' | 'table.insertAt')"]
```
*Sources: `[crates/engine/src/cmd/table_resize.rs:1-148]`, `[crates/engine/src/cmd/table_mouse.rs:1-131]`, `[crates/ui-egui/src/table_resize.rs:1-150]`, `[crates/ui-egui/src/table_mouse.rs:1-145]()`*

---

## 2. Insert Commands and Object Management

The Insert tab and object manipulation commands handle the creation, embedding, and arrangement of graphics, shapes, pictures, icons, text boxes, and hyperlinks.

### Insert Command Specifications
Command specifications for the Insert tab are defined in `[crates/engine/src/cmd/insert.rs:1-102]`:
* `insert.table`: Creates a table given rows, columns, and an optional style (`[crates/engine/src/cmd/insert.rs:41]()`).
* `insert.picture`: Embeds bitmap data or paths with sizing and alt text (`[crates/engine/src/cmd/insert.rs:42]()`).
* `insert.icon`: Injects vector icons from the internal library (`[crates/engine/src/cmd/insert.rs:43-44]()`).
* `insert.shape`: Instantiates drawing shapes (`rectangle`, `ellipse`, `connector`, etc.) with styling parameters (`[crates/engine/src/cmd/insert.rs:45-46]()`).
* `insert.textBox`: Inserts a floating or inline text frame, validated against nesting restrictions (`[crates/engine/src/cmd/insert.rs:47-53]()`).
* `insert.link` / `insert.bookmark`: Manages cross-references and URL hyperlinks (`[crates/engine/src/cmd/insert.rs:54-65]()`).

### Object Selection and Canvas Manipulation
Object-level adjustments (formatting, arrangement, grouping, and coordinate bounds) are implemented in `[crates/engine/src/cmd/objects.rs:1-43]()`. 

On the UI canvas side (`[crates/ui-egui/src/objects.rs:1-145]()`), `ObjectDrag` tracks active dragging operations for floating elements:
* Moving shapes snaps them to alignment guides (`[crates/ui-egui/src/objects.rs:18]`).
* Connectors track endpoint glues (`[crates/ui-egui/src/objects.rs:20-21]`).
* Charts and SmartArt objects are restricted to `size_only` operations to prevent raw geometric distortion where models are absent (`[crates/ui-egui/src/objects.rs:130-143]()`).

```mermaid
title "Natural Language Space to Code Entity Space: Object Commands & Canvas Interaction Flow"
graph TD
  InsertCmd["Insert Command Request (insert.shape / insert.picture)"] --> EngineInsert["crates/engine/src/cmd/insert.rs: specs()"]
  EngineInsert --> DocStore["wordcraft_doc Document Model Storage"]
  
  CanvasClick["User Clicks Canvas Object"] --> UIEguiObjects["crates/ui-egui/src/objects.rs: selected()"]
  UIEguiObjects --> EngineObjectSelection["crates/engine/src/cmd/objects.rs: object_selection()"]
  
  DragGesture["Drag Resize / Move Handle"] --> ObjectDragStruct["crates/ui-egui/src/objects.rs: ObjectDrag"]
  ObjectDragStruct --> ArrangeCommands["crates/engine/src/cmd/objects.rs (arrange / bounds / rotation)"]
```
*Sources: `[crates/engine/src/cmd/insert.rs:1-102]`, `[crates/engine/src/cmd/objects.rs:1-44]`, `[crates/ui-egui/src/objects.rs:1-145]()`*

---

## 3. Drawing, Shapes, Ink, Charts and WordArt Plumbing

The drawing and ink subsystems allow freeform annotations, shape recognition, lasso selections, and rich graphical embeds.

### Draw Modes and Pen Settings
Ink and drawing functionality are anchored in `[crates/engine/src/cmd/draw.rs:1-182]()`. The session tracks `DrawState`, containing:
* `DrawMode`: Toggles between `Select`, `Lasso`, `Eraser`, and `Pen(InkTool)` (`[crates/engine/src/cmd/draw.rs:30-42]()`).
* `PenSettings`: Configures RGB color and line width in points for pens, pencils, and highlighters (`[crates/engine/src/cmd/draw.rs:55-67]()`).
* `CustomPen`: Gallery persistence for user-created pens (`[crates/engine/src/cmd/draw.rs:71-78]()`).
* `LassoSelection`: Tracks strokes and drawings enclosed by lasso selection paths (`[crates/engine/src/cmd/draw.rs:123-128]()`).

### Ink-to-Shape and Recognition Plumbing
Freeform strokes (`Freeform`) can be converted into standard geometric shapes (`ShapeKind`) through the recognizer module (`[crates/engine/src/cmd/draw.rs:25]()`). Strokes are evaluated for geometric signatures (rectangles, ellipses, triangles, arrows) and replaced via atomic undoable document operations.

### Charts and WordArt Plumbing
Charts and WordArt are represented inside the document model via specialized graphic attributes (`InlineObject::Graphic { graphic, .. }`). As defined in layout interaction checks (`[crates/ui-egui/src/objects.rs:137-143]()`), these complex objects support sizing handles and container updates, delegating full rendering and serialization to downstream OPC and rendering pipelines.

```mermaid
title "Ink and Drawing Architecture Flow"
graph TD
  DrawTabInput["Draw Tab / Ink Tool Selection"] --> DrawStateUpdate["crates/engine/src/cmd/draw.rs: DrawState"]
  DrawStateUpdate --> ActiveModeCheck{DrawMode}
  
  ActiveModeCheck -->|Pen| RecordStroke["Append Freeform Stroke to Paragraph Anchor"]
  ActiveModeCheck -->|Eraser| EraseStroke["Remove Hit Ink Strokes"]
  ActiveModeCheck -->|Lasso| LassoSelect["Populate LassoSelection Items"]
  
  LassoSelect --> InkToShapeConvert["cmd::ink_shape: recognise() -> ShapeKind"]
  InkToShapeConvert --> DocumentCommit["Commit Document Mutation (Undoable Step)"]
```
*Sources: `[crates/engine/src/cmd/draw.rs:1-182]`, `[crates/ui-egui/src/objects.rs:130-143]()`*

---

# Page: File I/O and Sample Documents

# File I/O and Sample Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/wordcraft-cli/src/automation_args.rs](apps/wordcraft-cli/src/automation_args.rs)
- [crates/doc/src/table.rs](crates/doc/src/table.rs)
- [crates/engine/src/cmd/column.rs](crates/engine/src/cmd/column.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/table.rs](crates/engine/src/cmd/table.rs)
- [crates/engine/src/file_access.rs](crates/engine/src/file_access.rs)
- [crates/engine/src/io.rs](crates/engine/src/io.rs)
- [crates/engine/src/io_ext.rs](crates/engine/src/io_ext.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/mcp/tests/automation_roots.rs](crates/mcp/tests/automation_roots.rs)

</details>



The file I/O, persistence, and sample document subsystems (`crates/engine/src/io.rs`, `crates/engine/src/io_ext.rs`, `crates/engine/src/sample.rs`, and `crates/engine/src/file_access.rs`), combined with the Backstage command catalog (`crates/engine/src/cmd/file.rs`), manage document loading, multi-format import/export dispatch, password-protected package handling, automation root confinement, and built-in template initialization.

---

## 1. Format Dispatch and I/O Infrastructure

The I/O engine coordinates parsing and serialization of document byte streams. Extension-based dispatch relies on constant extension lists (`OPEN_EXTS` and `SAVE_EXTS`) to route requests to native handlers or external format crates via `io_ext` [crates/engine/src/io.rs:9-33]().

### Extension Arrays and Dispatch Routines

Supported extension lists restrict valid paths during open and save commands:
* `OPEN_EXTS`: `docx`, `docm`, `dotx`, `dotm`, `doc`, `dot`, `txt`, `md`, `markdown`, `html`, `htm`, `mht`, `mhtml`, `rtf`, `odt`, `tex`, `latex`, `ltx`, `xml`, `wcraft.json`, `json` [crates/engine/src/io.rs:9-31]()
* `SAVE_EXTS`: `docx`, `docm`, `dotx`, `dotm`, `pdf`, `txt`, `md`, `html`, `rtf`, `odt`, `tex`, `png`, `json`, `xml` [crates/engine/src/io.rs:33]()

The function `open_bytes_with` inspects the extension, handles encrypted packages (such as Word 97-2003 OLE compound files or AES-encrypted Standard/Agile OPC packages), and delegates to specific format readers [crates/engine/src/io.rs:150-172](). Alternative formats (such as ODT, RTF, HTML, Markdown) are imported via `io_ext::open`, which normalizes picture widths and builds a layout-ready `Document` [crates/engine/src/io_ext.rs:7-21]().

Diagram: Format Dispatch & Open Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        UserOpen["User Open File Request"] --> OpenBytesWith["io::open_bytes_with()"]
        OpenBytesWith --> CheckBinary["wordcraft_docbin::read_with_password()"]
        OpenBytesWith --> CheckDocx["wordcraft_docx::read_docx()"]
        OpenBytesWith --> CheckXml["wordcraft_docx::read_xml()"]
        OpenBytesWith --> CheckExt["io_ext::open()"]
        CheckExt --> FormatImport["wordcraft_formats::import_on()"]
        FormatImport --> FitPictures["io::fit_pictures()"]
    end
```
Sources: `crates/engine/src/io.rs`, `crates/engine/src/io_ext.rs`

### Export Options and Serialization

`ExportOptions` configures how non-native copies are written (including markup comments, Word 2003 XML vs. Flat OPC XML modes, and numeral rendering modes) [crates/engine/src/io.rs:53-66](). Saving to specialized formats or rendering page previews to PNG is delegated through `io_ext::save` and `io_ext::render_png` [crates/engine/src/io_ext.rs:23-54]().

Sources: `crates/engine/src/io.rs`, `crates/engine/src/io_ext.rs`

---

## 2. File Access Roots and Confinement

Automation agents and CLI tool executions can be strictly confined to authorized directories via `AutomationRoots` (`crates/engine/src/file_access.rs`) [crates/engine/src/file_access.rs:1-38]().

### Confinement Mechanics

* **Read and Write Authority**: `AutomationRoots` maintains separate optional read and write root directories resolved against symbolic links [crates/engine/src/file_access.rs:38-65]().
* **Path Validation**: `AutomationRoots::check` ensures every path read or written falls strictly within the respective resolved root components, preventing path traversal attacks (`..` escapes, symlink bypasses) [crates/engine/src/file_access.rs:90-116]().
* **Thread and Process Scopes**: Roots can be enforced process-wide via `confine_process` or scoped to individual execution threads via `confine` and `unconfined` [crates/engine/src/file_access.rs:136-161]().

Diagram: File Access Confinement Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        AgentRequest["Agent File Command Request"] --> CheckRead["AutomationRoots::check()"]
        CheckRead --> ResolvePath["file_access::resolve()"]
        ResolvePath --> InsideCheck["file_access::inside()"]
        InsideCheck -->|Valid| AllowAccess["Proceed with File I/O"]
        InsideCheck -->|Violated| RefuseAccess["Return Error: Outside Root"]
    end
```
Sources: `crates/engine/src/file_access.rs`

---

## 3. Sample Document Generators

The sample module (`crates/engine/src/sample.rs`) programmatically provisions template documents and showcase assets without requiring external file dependencies.

* **Sample Showcase Document**: Constructs *The Open Studio Handbook*, featuring rich typography, headings, bulleted/numbered lists, and styled grid tables [crates/engine/src/sample.rs:30-134]().
* **Correspondence & Templates**: Generates block-style business letters, resumes, and reports invoked via file creation commands [crates/engine/src/sample.rs:137-142](), [crates/engine/src/cmd/file.rs:80-86]().

Sources: `crates/engine/src/sample.rs`, `crates/engine/src/cmd/file.rs`

---

## 4. File Commands and Backstage View

File tab and Backstage view interactions are implemented in `crates/engine/src/cmd/file.rs` [crates/engine/src/cmd/file.rs:1-86]().

### Command Catalog Specifications

| Command ID | Label | Group | Parameters / Behavior |
| :--- | :--- | :--- | :--- |
| `file.new` | New | File | `{"template"?: "blank\|sample\|letter\|resume\|report"}` [crates/engine/src/cmd/file.rs:89]() |
| `file.open` | Open | File | `{"path": string, "data"?: base64, "password"?: string}` [crates/engine/src/cmd/file.rs:90-93]() |
| `file.save` | Save | File | `{"path"?: string, "password"?: string, "markup"?: bool, "format"?: string}` [crates/engine/src/cmd/file.rs:94-97]() |
| `file.saveAs` | Save As | File | `{"path": string, "password"?: string, "markup"?: bool, "format"?: string}` [crates/engine/src/cmd/file.rs:98]() |
| `file.encrypt` | Encrypt with Password | File › Info › Protect Document | `{"password": string \| null}` [crates/engine/src/cmd/file.rs:101-103]() |
| `file.exportPdf` | Export PDF | File › Export | `{"path": string, "markup"?: bool}` [crates/engine/src/cmd/file.rs:104-117]() |
| `file.rename` | Rename Document | File › Info | `{"name": string}` [crates/engine/src/cmd/file.rs:88]() |

### Core Command Handlers

* `rename`: Validates document names (stripping unsafe path characters and preserving existing file extensions) and updates `Session::path` [crates/engine/src/cmd/file.rs:43-80]().
* `set_author`: Normalizes author names by trimming control characters and enforcing character length limits (`MAX_AUTHOR_CHARS`), ensuring comments and tracked changes carry valid metadata [crates/engine/src/cmd/file.rs:15-40]().

Sources: `crates/engine/src/cmd/file.rs`

---

# Page: Language Packs, Recovery and Printing

# Language Packs, Recovery and Printing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/wordcraft-cli/src/main.rs](apps/wordcraft-cli/src/main.rs)
- [apps/wordcraft/src/print.rs](apps/wordcraft/src/print.rs)
- [crates/engine/src/cmd/packs.rs](crates/engine/src/cmd/packs.rs)
- [crates/engine/src/packs.rs](crates/engine/src/packs.rs)
- [crates/engine/src/packs/store.rs](crates/engine/src/packs/store.rs)
- [crates/engine/src/print.rs](crates/engine/src/print.rs)
- [crates/engine/src/recovery.rs](crates/engine/src/recovery.rs)
- [crates/engine/src/recovery/desktop.rs](crates/engine/src/recovery/desktop.rs)
- [crates/engine/src/recovery/desktop/tests.rs](crates/engine/src/recovery/desktop/tests.rs)
- [crates/ui-egui/examples/ui_shot.rs](crates/ui-egui/examples/ui_shot.rs)
- [crates/ui-egui/src/language_packs.rs](crates/ui-egui/src/language_packs.rs)
- [crates/ui-egui/src/options.rs](crates/ui-egui/src/options.rs)
- [crates/ui-egui/src/print_page.rs](crates/ui-egui/src/print_page.rs)
- [crates/ui-egui/src/printing.rs](crates/ui-egui/src/printing.rs)
- [crates/ui-egui/tests/it/native_print.rs](crates/ui-egui/tests/it/native_print.rs)
- [docs/hardware-parity.md](docs/hardware-parity.md)
- [docs/localization-parity.md](docs/localization-parity.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/recovery.md](docs/recovery.md)
- [docs/spelling-dictionaries.md](docs/spelling-dictionaries.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose and Scope
This document specifies the technical architecture of WordCraft's language pack management system (`proof.packs`), the autosave and crash recovery store (`crates/engine/src/recovery/desktop.rs`), and the cross-platform printing pipeline (`crates/ui-egui/src/printing.rs`, `crates/engine/src/print.rs`). These subsystems coordinate background synchronization, durable file persistence, and physical/virtual output spooled through `craft-print`.

Sources: `crates/engine/src/packs.rs`, `crates/engine/src/recovery/desktop.rs`, `docs/hardware-parity.md`

---

## 1. Language Packs Architecture and Consent Model

Language packs provide dynamic spelling dictionaries and hyphenation patterns beyond the built-in English assets. The subsystem is partitioned into an engine-agnostic library (`crates/engine/src/packs.rs`) and a font-store storage backend (`crates/engine/src/packs/store.rs`) interfacing with `craft-font-store`.

### Catalog and Backend Abstraction
The `Backend` trait defines the interface for fetching indexes, downloading packages, and enumerating installed packs [crates/engine/src/packs.rs:99-123](). 

```rust
pub trait Backend: Send + Sync {
    fn index(&self) -> Result<Vec<Pack>, String>;
    fn fetch_index(&self, cancel: &Cancel) -> Result<Vec<Pack>, String>;
    fn network_on(&self) -> bool;
    fn enable_network(&self) -> Result<(), String>;
    fn install(&self, pack: &Pack, cancel: &Cancel, progress: &mut dyn FnMut(u64, u64)) -> Result<(), String>;
    fn remove(&self, locale: &str) -> Result<(), String>;
    fn packs_dir(&self) -> Option<PathBuf>;
    // ...
}
```

The concrete implementation `FontStoreBackend` integrates with `craft-font-store` using a pinned index manifest (`PACK_INDEX`) validated via SHA-256 [crates/engine/src/packs/store.rs:16-104](). The pinned index points to releases such as `language-packs-2` (75 packs) hosted on the upstream repository [crates/engine/src/packs/store.rs:16-19]().

### Consent Model and Security Boundaries
Network activity is strictly gated by a single consent flag managed by the font store [crates/engine/src/packs.rs:1-10](). 
- **User-initiated actions**: Clicking "Install", "Show available languages", or "Refresh" in `File › Options › Language` calls `Backend::enable_network()` [crates/engine/src/packs.rs:106-108]().
- **Agent/Automation isolation**: Automation interfaces (MCP, CLI, and control channels) cannot turn downloading on [crates/engine/src/packs.rs:9-10](). If an agent invokes `proof.installPack` while downloading is disabled, the engine returns an error (`downloading is turned off`) [crates/engine/src/cmd/packs.rs:133-134]().
- **Command Catalog**: The engine exposes `proof.packs`, `proof.installPack`, and `proof.removePack` via `crates/engine/src/cmd/packs.rs` [crates/engine/src/cmd/packs.rs:11-24]().

Diagram: Language Packs Natural Language Space to Code Entity Space

```mermaid
graph TD
    UI["File Options Language UI"] -->|Click Install| Cmd["proof.installPack"]
    Agent["MCP / CLI Agent"] -->|Call Tool| Cmd
    Cmd -->|Invokes| PKey["crates::engine::packs::start_install"]
    PKey -->|Validates| Store["crates::engine::packs::store::FontStoreBackend"]
    Store -->|Checks Network Flag| NetCheck["Backend::network_on()"]
    NetCheck -->|Allowed| FontStore["craft_font_store::FontStore"]
    FontStore -->|Verify & Unpack| Disk["language-packs/<locale>/"]
    
    classDef default stroke:#000,fill:#fff;
```
Sources: `crates/engine/src/packs.rs`, `crates/engine/src/packs/store.rs`, `crates/engine/src/cmd/packs.rs`

---

## 2. Autosave and Crash Recovery Store

The crash recovery subsystem (`crates/engine/src/recovery/desktop.rs`) runs a background snapshotting loop to protect active editing sessions against abrupt terminations.

### Store Geometry and Limits
Snapshots are persisted under a secure private directory (`private_dir`) with strict Unix file permissions (`0o700` for directories, `0o600` for files) [crates/engine/src/recovery/desktop.rs:60-84](). Key constants governing the recovery store include:
- `INTERVAL`: 10 seconds between auto-snapshot checks [crates/engine/src/recovery/desktop.rs:11]().
- `MAX_BYTES`: 256 MiB upper bound per recovery file [crates/engine/src/recovery/desktop.rs:12]().
- `MAX_RECORDS`: 128 distinct session records maximum [crates/engine/src/recovery/desktop.rs:13]().
- `MAX_FILES`: 16 generational snapshots per record [crates/engine/src/recovery/desktop.rs:14]().
- `DISK_BUDGET`: 2 GiB aggregate disk budget [crates/engine/src/recovery/desktop.rs:15]().

### Snapshot Serialization and Advisory Locking
A `Snapshot` struct serializes document models alongside session metadata using `serde` [crates/engine/src/recovery/desktop.rs:19-26]():

```rust
#[derive(Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub(crate) struct Snapshot {
    version: u32,
    pub info: RecoveryInfo,
    generation: u64,
    pub document: Document,
}
```

To prevent concurrent modifications or simultaneous recoveries by orphan processes, the store utilizes advisory file locks (`owner.lock`) with retry loops (`LOCK_RETRIES = 10`, spaced 10ms apart) [crates/engine/src/recovery/desktop.rs:17-171](). 

Sources: `crates/engine/src/recovery/desktop.rs`

---

## 3. Print Pipeline across Engine, UI, and Native Spoolers

WordCraft's print pipeline translates the paged layout into physical or virtual print jobs via `craft-print` integration [docs/hardware-parity.md:35]().

### Pipeline Architecture
The rendering pipeline flows from the layout engine through egui presentation components down to operating system spoolers.

Diagram: Print Pipeline Architecture

```mermaid
graph TD
    Doc["wordcraft_doc::Document"] -->|layout()| PageBld["wordcraft_engine::PageBuilder"]
    PageBld -->|Display List & Pages| EnginePrint["crates::engine::print"]
    EnginePrint -->|Render PDF Stream| EguiPrint["crates::ui-egui::printing.rs"]
    EguiPrint -->|User Dialog Selections| Spooler["craft_print::PrinterSpooler"]
    Spooler -->|CUPS / WinSpool / PrintDlg| Physical["Physical Printer / PDF Export"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `docs/hardware-parity.md`, `crates/ui-egui/src/printing.rs`, `crates/engine/src/print.rs`

### Spooling Capabilities and Scale-to-Paper
Desktop printing supports direct printer discovery, copy counts, collation, duplex configuration, grayscale filtering, and scale-to-paper transformations [docs/hardware-parity.md:15](). 
- **Scale-to-Paper**: When scale-to-paper is configured (e.g., scaling arbitrary layouts to Letter or A4), `ui.print` or `file.printPdf` projects each layout page onto the target dimensions while rotating paper orientation to match [docs/hardware-parity.md:31]().
- **Link Annotations**: PDFs transmitted to physical printers omit interactive link annotations because local spoolers cannot map hyperlink bounding boxes to physical paper margins; however, exports generated via `file.printPdf` retain links [docs/hardware-parity.md:15]().

Sources: `docs/hardware-parity.md`, `crates/ui-egui/src/printing.rs`

---

# Page: File Formats and Rendering Output

# File Formats and Rendering Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/Cargo.toml](crates/doc/Cargo.toml)
- [crates/doc/src/encoding.rs](crates/doc/src/encoding.rs)
- [crates/doc/src/zip_guard.rs](crates/doc/src/zip_guard.rs)
- [crates/docx/src/lib.rs](crates/docx/src/lib.rs)
- [crates/docx/src/package.rs](crates/docx/src/package.rs)
- [crates/formats/src/html.rs](crates/formats/src/html.rs)
- [crates/formats/src/latex.rs](crates/formats/src/latex.rs)
- [crates/formats/src/lib.rs](crates/formats/src/lib.rs)
- [crates/formats/src/markdown.rs](crates/formats/src/markdown.rs)
- [crates/formats/src/model.rs](crates/formats/src/model.rs)
- [crates/formats/src/odt.rs](crates/formats/src/odt.rs)
- [crates/formats/src/odt/import.rs](crates/formats/src/odt/import.rs)
- [crates/formats/src/rtf.rs](crates/formats/src/rtf.rs)
- [crates/formats/src/sheet.rs](crates/formats/src/sheet.rs)
- [crates/formats/src/tests.rs](crates/formats/src/tests.rs)

</details>



This page provides an overview of how WordCraft handles document persistence, external file format conversions, rasterization, and vector PDF exports. The system leverages dedicated crates to serialize internal structures into ECMA-376 OOXML (`wordcraft-docx`) [crates/docx/src/lib.rs:1-38](), convert lightweight/legacy representations via `wordcraft-formats` [crates/formats/src/lib.rs:1-81](), handle binary legacy formats, and render or export final pages.

As a parent page, this section offers a high-level architectural view. For deep technical details, refer to the child pages.

---

## 5.1 DOCX Writer

The DOCX writer serializes an in-memory `wordcraft_doc::Document` into a valid Office Open XML (OOXML) package conforming to ECMA-376 / ISO/IEC 29500 WordprocessingML [crates/docx/src/lib.rs:1-38](). The serialization workflow builds an Open Packaging Conventions (OPC) container, manages part relationships (`PartRels`), flattens story structures, serializes fields, tracked revisions, Table of Contents Structured Document Tags (SDTs), embedded media assets, and bibliographies [crates/docx/src/package.rs:18-51]().

For details, see [DOCX Writer](#5.1).

Sources: `crates/docx/src/lib.rs:1-38`, `crates/docx/src/package.rs:18-51` [crates/docx/src/lib.rs:1-38](), [crates/docx/src/package.rs:18-51]()

---

## 5.2 DOCX Reader and XML Utilities

The DOCX reader parses WordprocessingML packages, transforming compressed archives into `wordcraft_doc::Document` structures [crates/docx/src/lib.rs:1-7](). It incorporates robust XML parsing strategies via `quick-xml` coupled with safety constraints on element nesting, decompressed size limits, and zip entry ceilings to prevent panics on malformed files. It also handles password-protected packages, unit conversions, and Flat OPC / Word 2003 XML documents [crates/docx/src/lib.rs:29-55]().

For details, see [DOCX Reader and XML Utilities](#5.2).

Sources: `crates/docx/src/lib.rs:29-55` [crates/docx/src/lib.rs:29-55]()

---

## 5.3 Other Formats (HTML, Markdown, RTF, ODT, LaTeX, TXT)

WordCraft supports bidirectional import and export for a rich set of alternative text and markup formats through the `wordcraft-formats` crate [crates/formats/src/lib.rs:1-81](). Every format maps through a common flow model (`model::Flow`) [crates/formats/src/model.rs:1-4], translating native syntax trees to and from core document abstractions (`Document`) via `model::to_doc` and `model::from_doc` [crates/formats/src/model.rs:1-29]. Spreadsheet files (`.xlsx`, `.xls`, `.ods`) are also parsed as mail-merge recipient lists [crates/formats/src/sheet.rs:1-44].

For details, see [Other Formats (HTML, Markdown, RTF, ODT, LaTeX, TXT)](#5.3).

Sources: `crates/formats/src/lib.rs:1-81`, `crates/formats/src/model.rs:1-29`, `crates/formats/src/sheet.rs:1-44` [crates/formats/src/lib.rs:1-81](), [crates/formats/src/model.rs:1-29](), [crates/formats/src/sheet.rs:1-44]()

---

## 5.4 Raster Rendering and PDF Export

Visual output splits into interactive rasterization and high-fidelity vector distribution. The `wordcraft-render` engine consumes display lists from the layout pipeline, rendering pages into pixel buffers utilizing `vello_cpu`. Concurrently, the vector PDF export pipeline targets high-quality document preservation, tags, glyph mapping, and navigation.

For details, see [Raster Rendering and PDF Export](#5.4).

Sources: `crates/formats/src/lib.rs:35-81` [crates/formats/src/lib.rs:35-81]()

---

## 5.5 Legacy Binary Formats: .doc and Metafiles

WordCraft provides specialized parsers for legacy binary inputs. The `wordcraft-docbin` module reads legacy Word `.doc` files (unpacking the FIB, piece tables, SPRMs, OfficeArt, and styles), while `wordcraft-metafile` parses and renders Windows Metafiles (`.wmf`) and Enhanced Metafiles (`.emf`).

For details, see [Legacy Binary Formats: .doc and Metafiles](#5.5).

Sources: `crates/docx/src/lib.rs:1-38` [crates/docx/src/lib.rs:1-38]()

---

## Architecture and Code Entity Mapping

The following diagrams bridge the natural language concepts of file serialization, format conversions, and rendering backends to their concrete code entities within the workspace.

### Diagram 1: Package Read/Write and Flow Conversions

```mermaid
graph TD
    subgraph "Natural Language Space"
        DocxRead["DOCX Package Reader"]
        DocxWrite["DOCX Package Writer"]
        FormatImport["Alternative Format Importer"]
    end

    subgraph "Code Entity Space"
        ReadFn["wordcraft_docx::read"]
        WriteFn["wordcraft_docx::write"]
        ImportFn["wordcraft_formats::import"]
        ExportFn["wordcraft_formats::export"]
        DocStruct["wordcraft_doc::Document"]
        FlowModel["wordcraft_formats::model::Flow"]
    end

    DocxRead --> ReadFn
    DocxWrite --> WriteFn
    FormatImport --> ImportFn

    ReadFn --> DocStruct
    WriteFn --> DocStruct
    ImportFn --> FlowModel
    FlowModel --> DocStruct
    DocStruct --> ExportFn
```
Sources: `crates/docx/src/lib.rs:33-38`, `crates/formats/src/lib.rs:35-81` [crates/docx/src/lib.rs:33-38](), [crates/formats/src/lib.rs:35-81]()

### Diagram 2: Spreadsheet and Render Operations

```mermaid
graph TD
    subgraph "Natural Language Space"
        SheetReader["Mail-Merge Sheet Reader"]
        PageRasterizer["Rasterizer Engine"]
    end

    subgraph "Code Entity Space"
        SheetExt["wordcraft_formats::sheet::read_rows"]
        SheetDetect["wordcraft_formats::sheet::detect"]
        RenderPage["wordcraft_render::render_page"]
        RenderRegion["wordcraft_render::render_region"]
        DocStruct["wordcraft_doc::Document"]
    end

    SheetReader --> SheetDetect
    SheetReader --> SheetExt
    PageRasterizer --> RenderPage
    PageRasterizer --> RenderRegion
    
    SheetExt --> DocStruct
```
Sources: `crates/formats/src/sheet.rs:96-146` [crates/formats/src/sheet.rs:96-146]()

---

# Page: DOCX Writer

# DOCX Writer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/chart.rs](crates/doc/src/chart.rs)
- [crates/docx/src/bibliography.rs](crates/docx/src/bibliography.rs)
- [crates/docx/src/chart_spec.rs](crates/docx/src/chart_spec.rs)
- [crates/docx/src/fonts.rs](crates/docx/src/fonts.rs)
- [crates/docx/src/read/embed.rs](crates/docx/src/read/embed.rs)
- [crates/docx/src/read/story/drawing.rs](crates/docx/src/read/story/drawing.rs)
- [crates/docx/src/test_log.rs](crates/docx/src/test_log.rs)
- [crates/docx/src/write.rs](crates/docx/src/write.rs)
- [crates/docx/src/write/bibliography.rs](crates/docx/src/write/bibliography.rs)
- [crates/docx/src/write/embed.rs](crates/docx/src/write/embed.rs)
- [crates/docx/src/write/parts.rs](crates/docx/src/write/parts.rs)
- [crates/docx/src/write/settings.rs](crates/docx/src/write/settings.rs)
- [crates/docx/src/write/story/blocks.rs](crates/docx/src/write/story/blocks.rs)
- [crates/docx/src/write/story/drawing.rs](crates/docx/src/write/story/drawing.rs)
- [crates/docx/src/write/story/field.rs](crates/docx/src/write/story/field.rs)
- [crates/docx/src/write/story/para.rs](crates/docx/src/write/story/para.rs)
- [crates/docx/src/write/story/section.rs](crates/docx/src/write/story/section.rs)
- [crates/docx/src/write/story/toc.rs](crates/docx/src/write/story/toc.rs)
- [crates/docx/src/write/styles.rs](crates/docx/src/write/styles.rs)
- [crates/docx/src/xml.rs](crates/docx/src/xml.rs)
- [crates/docx/tests/it/comment_save_cost.rs](crates/docx/tests/it/comment_save_cost.rs)
- [crates/docx/tests/it/glossary.rs](crates/docx/tests/it/glossary.rs)
- [crates/docx/tests/it/passthrough.rs](crates/docx/tests/it/passthrough.rs)
- [crates/docx/tests/it/roundtrip.rs](crates/docx/tests/it/roundtrip.rs)
- [crates/engine/src/cmd/citations/render.rs](crates/engine/src/cmd/citations/render.rs)
- [crates/engine/src/cmd/citations/sources.rs](crates/engine/src/cmd/citations/sources.rs)
- [crates/engine/src/cmd/citations/styles.rs](crates/engine/src/cmd/citations/styles.rs)

</details>



## Purpose and Scope

This page details the implementation of the DOCX writing engine in the `wordcraft-docx` crate (`crates/docx/src/write/`). The DOCX writer translates WordCraft's internal [`Document`] model into a valid Open Packaging Conventions (OPC) `.docx` archive (which is a ZIP container holding XML parts and binary media files).

The scope covers OPC packaging structures, relationship management (`PartRels`), story serialization (body, headers, footers, notes, and comments), fields, revisions, Table of Contents (TOC) Structured Document Tags (SDTs), and media asset handling.

Sources: [`crates/docx/src/write/mod.rs:1-15`]()

---

## OPC Packaging and Relationship Management (`PartRels`)

An OPC package is structured as a collection of XML parts and resources tied together by relationships. The writer coordinates this using the `PartRels` struct and the top-level `Writer` context.

### Relationship Mapping (`PartRels`)

The `PartRels` struct manages intra-package and external relationships for any given part. It tracks a list of relationships and provides a deduplication index to ensure identical relationship targets and types share the same relationship identifier (`rIdN`).

```rust
pub struct PartRels {
    list: Vec<(String, String, String, bool)>,
    index: HashMap<(String, String, bool), String>,
}
```

When a relationship is added via `PartRels::add`, the writer checks the `index` map. If the target already exists for that type, its existing `rId` is returned. Otherwise, a new identifier of the form `rId{N}` is generated.

```mermaid
graph TD
    A["Call PartRels::add(kind, target, external)"] --> B{{"Lookup in PartRels::index"}};
    B -- "Found" --> C["Return existing 'rIdN'"];
    B -- "Not Found" --> D["Generate 'rIdN'"];
    D --> E["Push to PartRels::list"];
    E --> F["Insert into index"];
    F --> G["Serialize to XML: <Relationship Id='rIdN' Type='...' Target='...'/>"];
```
**Figure 1: PartRels Relationship Resolution**

Sources: [`crates/docx/src/write/mod.rs:16-51`]()

---

## Story Serialization and Block Architecture

The serialization entry point is `wordcraft_docx::write`, which initializes the `Writer` context and builds the main document parts: the core document body, styles, numbering, header/footer parts, notes (footnotes and endnotes), and comments.

### The `Writer` Context

The `Writer` struct maintains state across the serialization process, including media mappings, bookmark tables, revision counters, footnote/endnote tracking, and layout states like open TOC fields.

```rust
pub(crate) struct Writer<'d> {
    doc: &'d Document,
    media_files: BTreeMap<String, String>,
    bookmarks: HashMap<String, u32>,
    next_rev_id: u32,
    docpr: u32,
    z: u32,
    footnotes: Vec<u32>,
    endnotes: Vec<u32>,
    hf: Vec<(u32, String, bool)>,
    para_ids: HashMap<usize, String>,
    pending_mark: Option<&'static str>,
    current_note: Option<(bool, u32)>,
    toc_hold_end: bool,
    toc_end_here: bool,
    used_media: std::collections::BTreeSet<String>,
}
```

Sources: [`crates/docx/src/write/mod.rs:53-78`]()

### Block and Paragraph Processing

Blocks (paragraphs and tables) are processed sequentially via `Writer::blocks`. When serializing paragraphs (`Writer::para`), special structures like drop caps are automatically split into a framed paragraph containing the initial character, followed by the remaining text run.

```mermaid
graph TD
    A["Writer::blocks"] --> B{"Iterate over Blocks"};
    B -- "Block::Para" --> C["Writer::para"];
    C --> C1["Handle Drop Caps"];
    C --> C2["Apply Paragraph Properties (pPr)"];
    C --> C3["Process Inline Run Pieces"];
    B -- "Block::Table" --> D["Writer::table"];
    D --> D1["Handle Cell Properties"];
    D --> D2["Handle Row Properties"];
    D --> D3["Manage Merge Flags"];
```
**Figure 2: Writer::blocks to WordprocessingML Pipeline**

Sources: [`crates/docx/src/write/story/blocks.rs:28-82`]()

---

## Fields, Revisions, and TOC SDTs

WordprocessingML represents dynamic elements—such as page numbers, hyperlinks, and tables of contents—using field characters (`<w:fldChar>`) and Structured Document Tags (`<w:sdt>`).

### Table of Contents (TOC) SDTs

The writer identifies TOC spans using `toc_span` during block iteration. When a TOC region is encountered, the writer emits the standard Word TOC Structured Document Tag container (`TOC_SDT_OPEN`), allowing Microsoft Word and other compatible processors to regenerate the index entries dynamically.

```rust
        let toc = if top { toc_span(bl) } else { None };
        let mut toc_field_open = false;
        for (i, b) in bl.iter().enumerate() {
            if let Some((start, end)) = toc {
                if i == start {
                    w.raw(TOC_SDT_OPEN);
                    self.toc_hold_end = true;
                }
                self.toc_end_here = toc_field_open && i == end;
            }
            // ...
```
[`crates/docx/src/write/story/blocks.rs:33-57`]()

Sources: [`crates/docx/src/write/story/toc.rs:1-15`]()

### Run Pieces and Special Characters

Paragraph runs are flattened into discrete `Piece` enums during `Writer::para_content`. These pieces handle special document entities such as tabs, manual line breaks (`<w:br/>`), non-breaking hyphens, soft hyphens, and embedded inline objects.

```rust
enum Piece<'a> {
    Text(String),
    Tab,
    Br(Option<&'static str>),
    NbHyphen,
    SoftHyphen,
    Obj(&'a InlineObject),
}
```
[`crates/docx/src/write/story/para.rs:17-25`]()

Sources: [`crates/docx/src/write/story/para.rs:17-25`]()

---

## Embeds and Media Handling

The `EmbedWriter` struct in `crates/docx/src/write/embed.rs` is responsible for managing embedded objects like charts, SmartArt diagrams, native ink, and OLE objects. It ensures that these objects, along with their associated parts (e.g., chart data, embedded workbooks), are correctly written back into the DOCX package.

### `EmbedWriter` Structure and Lifecycle

The `EmbedWriter` is initialized with the document's `passthrough` data, which contains previously unmodelled parts from a DOCX read operation. It tracks part names already in use (`taken`), manages renaming for duplicate parts (`next`, `first`), and enforces budget limits for copied parts and markup to prevent excessive file size.

```rust
pub(crate) struct EmbedWriter<'d> {
    manifest: EmbeddedManifest,
    passthrough: &'d BTreeMap<String, Arc<Vec<u8>>>,
    /// Part names in use (lower case): this writer's own, and parts written so far.
    taken: HashSet<String>,
    /// Next suffix to try when renaming a part.
    next: HashMap<String, u32>,
    /// Original part name → name written, for parts written by an object's first copy.
    first: HashMap<String, String>,
    /// Budget left for copies.
    copy_bytes: u64,
    /// Budget left for kept markup.
    markup_bytes: u64,
    /// Parts to write: (name, bytes, content type, relationships).
    pub parts: Vec<(String, Vec<u8>, String, PartRels)>,
    /// Leave out the main document's kept glossary (it's written from the model instead).
    pub drop_glossary: bool,
    /// Kept parts written with these bytes instead of their own (see [`Self::scrub_glossary`]).
    scrubbed: HashMap<String, Vec<u8>>,
    /// A chart past the chart limits has been written (and the loss logged, once per save).
    chart_cut: bool,
}
```
[`crates/docx/src/write/embed.rs:33-54`]()

The `EmbedWriter::new` function initializes the `taken` set with standard DOCX part names and any VBA project parts to avoid conflicts. [`crates/docx/src/write/embed.rs:56-88`]() It also reserves names for bibliography parts if sources are present. [`crates/docx/src/write/embed.rs:78-80`]()

### Handling Embedded Objects

When writing an embedded object, the `EmbedWriter` ensures that its associated parts are copied and renamed if necessary. This allows multiple copies of an object within WordCraft to remain independent in the generated DOCX. Budget limits (`MAX_COPY_BYTES`, `MAX_MARKUP_BYTES`) are applied to prevent excessive duplication of large parts. [`crates/docx/src/write/embed.rs:23-26`]()

The `EmbedWriter::alloc` method handles the allocation of unique part names, ensuring that generated names do not conflict with reserved names or existing parts. [`crates/docx/src/write/embed.rs:129-152`]()

### Media Files and Font Tables

Media files (images, videos, audio) are reserved using `EmbedWriter::reserve_media` to prevent name collisions. [`crates/docx/src/write/embed.rs:113-116`]()

Font tables, which can embed font files, are handled by `EmbedWriter::font_table`. This function copies the font table and its related font parts, adding a relationship to the main document. [`crates/docx/src/write/embed.rs:104-110`]() The `embedded_fonts` function in `crates/docx/src/fonts.rs` is responsible for de-obfuscating and extracting embedded font data from the `passthrough` parts. [`crates/docx/src/fonts.rs:37-39`]()

```mermaid
graph TD
    A["Document Model"] --> B["Writer Context"];
    B --> C["EmbedWriter::new"];
    C --> D["Initialize 'taken' set (standard parts, VBA, bibliography)"];
    D --> E["Process InlineObject::Graphic or InlineObject::Image"];
    E --> F["EmbedWriter::copy_tree (for complex embeds)"];
    E --> G["EmbedWriter::alloc (for unique part names)"];
    G --> H["Add (name, bytes, content type, PartRels) to EmbedWriter::parts"];
    B --> I["EmbedWriter::font_table"];
    I --> J["Copy font table and embedded font parts"];
    B --> K["EmbedWriter::reserve_media"];
    K --> L["Add media file names to 'taken' set"];
    H & J & L --> M["Final DOCX Package (ZIP)"];
```
**Figure 3: EmbedWriter Data Flow**

Sources:
- [`crates/docx/src/write/embed.rs:1-153`]()
- [`crates/docx/src/read/embed.rs:1-154`]()
- [`crates/docx/src/fonts.rs:1-161`]()
- [`crates/docx/src/write/story/drawing.rs:1-148`]()
- [`crates/docx/src/read/story/drawing.rs:1-123`]()

---

## Bibliography

WordCraft supports reading and writing bibliography data, which is stored in a custom XML part (`b:Sources`).

### Bibliography Data Model

The `Document` model stores bibliography entries as a `Vec<Source>`. Each `Source` contains fields like `tag`, `kind`, `author`, `title`, `year`, etc. [`crates/engine/src/cmd/citations/sources.rs:40-54`]()

### Writing Bibliography XML

The `bibliography_xml` function in `crates/docx/src/write/bibliography.rs` serializes the `Document`'s sources into the `b:Sources` XML part. [`crates/docx/src/write/bibliography.rs:108-119`]()

Key aspects of bibliography serialization:
- **Style Selection**: The `bib_style` function determines the active bibliography style (e.g., APA, MLA) and generates a corresponding XSL filename. [`crates/docx/src/write/bibliography.rs:55-59`]()
- **Source Type Mapping**: `to_source_type` maps WordCraft's internal source kinds (e.g., "book", "journal") to the Open XML `b:SourceType` values (e.g., "Book", "JournalArticle"). [`crates/docx/src/write/bibliography.rs:3-25`]()
- **Author/Editor Handling**: `write_name_list` processes author and editor strings, splitting them into `b:Last`, `b:First`, and `b:Middle` elements. Corporate authors are handled separately under `b:Corporate`. [`crates/docx/src/write/bibliography.rs:61-85`]()
- **Date Parsing**: `split_accessed_date` attempts to parse various date formats for `b:Accessed` fields. [`crates/docx/src/write/bibliography.rs:87-106`]()

```mermaid
graph TD
    A["Document::sources (Vec<Source>)"] --> B["bibliography_xml(doc)"];
    B --> C["Determine bib_style (e.g., APA)"];
    B --> D["Open <b:Sources> element"];
    D --> E{"For each Source in Document::sources"};
    E --> F["Write <b:Tag>"];
    E --> G["Map Source::kind to <b:SourceType>"];
    E --> H["Handle Author/Editor (write_name_list, corporate)"];
    E --> I["Write other fields (Title, Year, City, Publisher, etc.)"];
    E --> J["Handle Accessed Date (split_accessed_date)"];
    J --> K["Close <b:Source>"];
    K --> L["Close <b:Sources>"];
    L --> M["Output: customxml/item1.xml (b:Sources)"];
```
**Figure 4: Bibliography Serialization Flow**

Sources:
- [`crates/docx/src/write/bibliography.rs:1-216`]()
- [`crates/engine/src/cmd/citations/sources.rs:1-143`]()
- [`crates/engine/src/cmd/citations/render.rs:1-163`]()

---

## Passthrough Fidelity

The DOCX writer aims for high fidelity, meaning it attempts to preserve unmodelled parts of a DOCX document when writing it back out. This is crucial for features WordCraft doesn't explicitly support but should not discard.

### Unmodelled Parts

The `Reader` (from `crates/docx/src/read/embed.rs`) identifies and stores unmodelled parts in `Document::passthrough`. These include:
- Custom XML stores (excluding bibliography, which is modelled). [`crates/docx/src/read/embed.rs:113-139`]()
- Parts related to web settings, styles with effects, add-in task panes, thumbnails, and glossaries. [`crates/docx/src/read/embed.rs:141-154`]()
- Embedded objects and their related parts (charts, diagrams, OLE objects). [`crates/docx/src/read/embed.rs:1-10`]()

The `EmbedWriter` is then responsible for writing these `passthrough` parts back into the new DOCX package, preserving their original content and relationships. [`crates/docx/src/write/embed.rs:33-54`]()

### Glossary Handling

The glossary document (containing building blocks, Quick Parts, AutoText) is a special case. If it's unchanged, it's kept byte-for-byte. If edited, it's written from the `Document::glossary` model. [`crates/docx/tests/it/glossary.rs:1-4`]() The `EmbedWriter` has a `drop_glossary` flag to control this behavior. [`crates/docx/src/write/embed.rs:49`]()

### XML Structure Preservation

The `crates/docx/src/xml.rs` module provides utilities for reading and writing XML, ensuring that namespaces are canonicalized and attributes are handled correctly, especially for relationship attributes (`r:id`, `o:relid`). [`crates/docx/src/xml.rs:1-145`]() This helps maintain the structural integrity of unmodelled XML parts.

Sources:
- [`crates/docx/src/read/embed.rs:1-154`]()
- [`crates/docx/src/write/embed.rs:1-153`]()
- [`crates/docx/tests/it/passthrough.rs:1-87`]()
- [`crates/docx/tests/it/glossary.rs:1-125`]()
- [`crates/docx/src/xml.rs:1-145`]()
- [`crates/docx/tests/it/roundtrip.rs:1-170`]()

---

# Page: DOCX Reader and XML Utilities

# DOCX Reader and XML Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/props.rs](crates/doc/src/props.rs)
- [crates/doc/src/resolve.rs](crates/doc/src/resolve.rs)
- [crates/docx/src/crypt.rs](crates/docx/src/crypt.rs)
- [crates/docx/src/crypt/tests.rs](crates/docx/src/crypt/tests.rs)
- [crates/docx/src/flat.rs](crates/docx/src/flat.rs)
- [crates/docx/src/read.rs](crates/docx/src/read.rs)
- [crates/docx/src/read/chart.rs](crates/docx/src/read/chart.rs)
- [crates/docx/src/read/chart/canvas.rs](crates/docx/src/read/chart/canvas.rs)
- [crates/docx/src/read/chart/format.rs](crates/docx/src/read/chart/format.rs)
- [crates/docx/src/read/chart/model.rs](crates/docx/src/read/chart/model.rs)
- [crates/docx/src/read/chart/parse.rs](crates/docx/src/read/chart/parse.rs)
- [crates/docx/src/read/chart/plot.rs](crates/docx/src/read/chart/plot.rs)
- [crates/docx/src/read/chart/polar.rs](crates/docx/src/read/chart/polar.rs)
- [crates/docx/src/read/chart/tests.rs](crates/docx/src/read/chart/tests.rs)
- [crates/docx/src/read/drawing_color.rs](crates/docx/src/read/drawing_color.rs)
- [crates/docx/src/read/meta.rs](crates/docx/src/read/meta.rs)
- [crates/docx/src/read/parts.rs](crates/docx/src/read/parts.rs)
- [crates/docx/src/read/props.rs](crates/docx/src/read/props.rs)
- [crates/docx/src/read/shape_style.rs](crates/docx/src/read/shape_style.rs)
- [crates/docx/src/read/story/blocks.rs](crates/docx/src/read/story/blocks.rs)
- [crates/docx/src/read/story/fields.rs](crates/docx/src/read/story/fields.rs)
- [crates/docx/src/read/story/runs.rs](crates/docx/src/read/story/runs.rs)
- [crates/docx/src/read/styles.rs](crates/docx/src/read/styles.rs)
- [crates/docx/src/read/toc.rs](crates/docx/src/read/toc.rs)
- [crates/docx/src/wordml2003.rs](crates/docx/src/wordml2003.rs)
- [crates/docx/src/write/props.rs](crates/docx/src/write/props.rs)
- [crates/docx/tests/it/heading_levels.rs](crates/docx/tests/it/heading_levels.rs)
- [crates/docx/tests/it/main.rs](crates/docx/tests/it/main.rs)
- [crates/docx/tests/it/malformed.rs](crates/docx/tests/it/malformed.rs)
- [crates/docx/tests/it/note_comments.rs](crates/docx/tests/it/note_comments.rs)
- [crates/docx/tests/it/undefined_style.rs](crates/docx/tests/it/undefined_style.rs)

</details>



## Purpose and Scope
This page details the implementation of `wordcraft-docx` parsing mechanisms, focusing on WordprocessingML part ingestion, XML tree normalization, unit conversions, property readers (`w:rPr`, `w:pPr`), story parsing, and malformed-input robustness.

Sources: `[crates/docx/src/read.rs:1-16]()`, `[crates/docx/src/xml.rs:1-20]()`

---

## 1. XML Helpers and Namespace Canonicalization
The XML parsing layer sits on top of `quick-xml` (`[crates/docx/src/xml.rs:1-15]()`) and provides a bounded, memory-safe tree representation (`El`, `Node`). To isolate the document model from producer-specific namespace prefixes (e.g., `w`, `w14`, `a`, `v`), the reader maps incoming namespace URIs to canonical prefixes defined in `NAMESPACES` and `STRICT` (`[crates/docx/src/xml.rs:19-58]()`).

```mermaid
graph TD
    A["RawBytes"] --> B["NsReader"]
    B --> C["prefix_for_uri"]
    C --> D["ElNodeBuilder"]
    D --> E["CanonicalElTree"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: XML Ingestion Pipeline (Natural Language to Code Space)*
Sources: `[crates/docx/src/xml.rs:59-80]()`

The core element structure `El` provides methods for attribute lookup with fallback, child filtering, and bounded deep text accumulation (`[crates/docx/src/xml.rs:75-161]()`):

* `El::attr`: Retrieves an attribute by canonical name, falling back to local name matching if producers omit prefixes `[crates/docx/src/xml.rs:85-94]()`.
* `El::deep_text`: Recursively extracts text while checking `MAX_DEPTH` bounds (`[crates/docx/src/xml.rs:122-138]()`).
* `MAX_DEPTH` (256) and `MAX_ELEMENTS` (8,000,000) protect the engine against stack exhaustion and memory exhaustion attacks (`[crates/docx/src/xml.rs:13-16]()`).

Sources: `[crates/docx/src/xml.rs:68-177]()`

---

## 2. Lenient Units Conversion and Measure Parsing
OOXML documents frequently contain malformed measurements, varying unit specifiers (`in`, `cm`, `mm`, `pt`, `pc`, `pi`, `px`, `emu`), or raw numbers. The `units` module provides lenient parsers returning points (`f32`) clamped to `MAX_LEN_PT` (14,400.0 points, representing 200 inches) (`[crates/docx/src/units.rs:5-35]()`).

| Function | Input Context | Return Type | Fallback / Error Handling |
| :--- | :--- | :--- | :--- |
| `measure(s, per_pt)` | Universal length string (`1in`, `12pt`, etc.) | `Option<f32>` | Returns `None` on non-finite values or unknown suffixes (`[crates/docx/src/units.rs:11-35]()`). |
| `int(s)` | Decimal or integer string | `Option<i64>` | Rounds decimals, clamps to `i64` range (`[crates/docx/src/units.rs:37-48]()`). |
| `u32_of(s)` | Unsigned integer attribute | `Option<u32>` | Clamps negative integers to `0` (`[crates/docx/src/units.rs:50-52]()`). |
| `tw(e, attr)` | Twips element attribute | `Option<f32>` | Multiplies scale by `20.0` factor (`[crates/docx/src/units.rs:54-57]()`). |
| `on_off(e)` | `ST_OnOff` element (`w:val`) | `bool` | Absent `w:val` defaults to `true`; `0`, `false`, `off` evaluate to `false` (`[crates/docx/src/units.rs:59-65]()`). |

Sources: `[crates/docx/src/units.rs:1-86]()`

---

## 3. DOCX Reading Pipeline and Package Dispatch
The entry point `read` opens the OPC package via `Package::open`, reads root relationships to locate the main document part (`word/document.xml`), and iteratively invokes parsers for secondary parts (themes, styles, numbering, settings, footnotes, endnotes, comments) (`[crates/docx/src/read.rs:128-160]()`).

```mermaid
graph TD
    A["Package::open"] --> B["pkg.rels"]
    B --> C["Reader::read"]
    C --> D["read_styles"]
    C --> E["read_numbering"]
    C --> F["read_notes"]
    C --> G["read_comments"]
    C --> H["read_blocks"]
    H --> I["Document"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Package Parsing Flow (`wordcraft-docx`) (Code Entity Space)*
Sources: `[crates/docx/src/read.rs:128-160]()`

Secondary parts utilize a lenient error wrapper (`lenient`), ensuring that corrupt footnotes or styles log warnings instead of failing the entire document load (`[crates/docx/src/read.rs:74-78]()`).

Sources: `[crates/docx/src/read.rs:1-160]()`

---

## 4. Story Reader, Blocks, and Field State
The story reader (`[crates/docx/src/read/story/mod.rs:1-186]`) traverses container elements (`w:body`, `w:hdr`, `w:tc`, `w:txbxContent`) and maps them into block elements (`Block::Para`, `Block::Table`).

### Paragraph Construction (`PB`)
The builder struct `PB` aggregates text runs, tracking property equality to merge consecutive runs with identical styles (`[crates/docx/src/read/story/mod.rs:63-88]()`). Text cleaning (`clean_text`) strips control characters below `0x20` while preserving tabs and replacing newlines with spaces (`[crates/docx/src/read/story/mod.rs:90-103]()`).

### Field State Management
Fields (`w:fldChar`, `w:instrText`) can span complex structures and paragraphs. `StoryCtx` maintains field parsing states, tracking instruction phases (`Phase::Instr` vs `Phase::Result`) and nesting depths (`MAX_FIELD_DEPTH`) (`[crates/docx/src/read/story/mod.rs:42-60]()`).

Sources: `[crates/docx/src/read/story/mod.rs:1-186]()`

---

## 5. Property Readers (`rPr`, `pPr`, Tables, Sections)
Property conversion is implemented in `[crates/docx/src/read/props.rs:1-141]()` using `PropCtx` for theme font resolution and style alias mapping (`[crates/docx/src/read/props.rs:43-66]()`).

### Character Properties (`w:rPr`)
`PropCtx::rpr` iterates over child elements of `w:rPr` to construct `CharProps` (`[crates/docx/src/read/props.rs:33-94]()`):
* Font resolution checks `w:ascii`, `w:hAnsi`, theme equivalents via `theme_font`, and fallback fields (`[crates/docx/src/read/props.rs:38-46]()`).
* Boolean toggles (`w:b`, `w:i`, `w:caps`, `w:strike`, etc.) are parsed via `on_off` (`[crates/docx/src/read/props.rs:47-59]()`).
* Color values support auto colors and hex parsing (`[crates/docx/src/read/props.rs:60-66]()`).

### Paragraph Properties (`w:pPr`)
`PropCtx::ppr` parses paragraph settings into `ParaProps` and paragraph-mark character properties (`[crates/docx/src/read/props.rs:96-137]()`):
* Indentation, spacing (`w:spacing`), tab stops (`w:tabs`), and borders (`w:pBdr`) are extracted with clamping.
* Numbering references (`w:numPr`) map `w:numId` and `w:ilvl` to `NumRef` (`[crates/docx/src/read/props.rs:116-122]()`).

Sources: `[crates/docx/src/read/props.rs:1-141]()`

---

## 6. Flat WordML 2003 and Crypto-Protected Packages

### Flat WordML 2003
The `flat` module handles Word XML Document files, which are single XML files containing the entire OPC package or a WordprocessingML 2003 document (`[crates/docx/src/flat.rs:1-11]()`). The `sniff_xml` function identifies the XML kind by checking the root element and its namespace (`[crates/docx/src/flat.rs:54-75]()`). For Flat OPC, `unpack` extracts parts from `pkg:part` elements, handling `pkg:xmlData` (inline XML) and `pkg:binaryData` (base64-encoded bytes) (`[crates/docx/src/flat.rs:118-133]()`).

```mermaid
graph TD
    A["Input Bytes"] --> B{{"sniff_xml(bytes)"}}
    B -- "XmlKind::FlatOpc" --> C["unpack(bytes)"]
    B -- "XmlKind::WordMl2003" --> D["wordml2003::read(bytes)"]
    B -- "XmlKind::Other" --> E["DocxError::NotWord"]
    C --> F["Package"]
    D --> F
    F --> G["read_opened(pkg, chunks)"]
    G --> H["Document"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Flat XML Document Processing Flow*
Sources: `[crates/docx/src/flat.rs:54-75]()`, `[crates/docx/src/flat.rs:78-80]()`, `[crates/docx/src/wordml2003.rs:1-10]()`

### Crypto-Protected Packages
The `crypt` module handles password-protected Word documents using ECMA-376 agile encryption (`[crates/docx/src/crypt.rs:1-19]()`). The `is_encrypted` function checks if a file is an OLE compound file with `EncryptionInfo` and `EncryptedPackage` streams (`[crates/docx/src/crypt.rs:76-84]()`). The `decrypt` function takes the encrypted bytes and an optional password, returning the decrypted zip package (`[crates/docx/src/crypt.rs:89-125]()`). It supports both agile and older standard encryption methods. Robustness checks include capping spin counts (`MAX_SPIN_COUNT`) and stream sizes (`MAX_INFO`), and wiping sensitive data from memory (`Zeroizing`) (`[crates/docx/src/crypt.rs:35-40]()`).

Sources: `[crates/docx/src/crypt.rs:1-125]()`, `[crates/docx/src/crypt/tests.rs:1-134]()`

---

## 7. Chart and Shape Readers

### Chart Reader
The `chart` module parses `c:chartSpace` elements into `GraphicItem`s (`[crates/docx/src/read/chart.rs:1-7]()`). It supports various chart types (bar, column, line, area, pie, doughnut, scatter, radar) and renders placeholders for unsupported types (`[crates/docx/src/read/chart.rs:78-86]()`). Key constants like `MAX_SERIES`, `MAX_POINTS`, and `MAX_CELLS` bound the parsing of potentially hostile chart data (`[crates/docx/src/read/chart.rs:42-47]()`).

Sources: `[crates/docx/src/read/chart.rs:1-164]()`

### Shape Reader
The `shape_style` module determines how Word shapes (`wps:wsp`) are rendered, including their preset geometry, fill, and outline (`[crates/docx/src/read/shape_style.rs:1-3]()`). `preset_kind` maps DrawingML preset geometries to `ShapeKind` (`[crates/docx/src/read/shape_style.rs:22-51]()`), while `vml_preset_kind` handles legacy VML shapes (`[crates/docx/src/read/shape_style.rs:57-111]()`). `ShapePaint` captures the fill, stroke, and stroke width (`[crates/docx/src/read/shape_style.rs:114-122]()`).

Sources: `[crates/docx/src/read/shape_style.rs:1-158]()`

---

## 8. Malformed-Input Robustness and Test Harness
The test suite in `[crates/docx/tests/it/malformed.rs:1-153]()` validates that hostile or corrupted inputs never panic.

*   **Random Bytes & Empty Input:** `read(&[])` and random byte buffers return `Err(DocxError::Zip(_))` or `Err(DocxError::Xml(_))` (`[crates/docx/tests/it/malformed.rs:31-38]()`).
*   **Truncated ZIP & Flipped Bytes:** Systematic truncation and bit-flipping across valid DOCX archives are handled safely without out-of-bounds panics (`[crates/docx/tests/it/malformed.rs:41-53]()`).
*   **Broken Secondary Parts:** Corrupted style or comment parts are ignored gracefully, allowing the main document body to render (`[crates/docx/tests/it/malformed.rs:124-139]()`).
*   **Depth Limit Protection:** Excessively nested `w:sdt` structures trigger `DocxError::Limit(_)` rather than stack overflows (`[crates/docx/tests/it/malformed.rs:91-97]()`).

Sources: `[crates/docx/tests/it/malformed.rs:1-153]()`

---

# Page: Other Formats (HTML, Markdown, RTF, ODT, LaTeX, TXT)

# Other Formats (HTML, Markdown, RTF, ODT, LaTeX, TXT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/cfb_guard.rs](crates/doc/src/cfb_guard.rs)
- [crates/doc/src/encoding.rs](crates/doc/src/encoding.rs)
- [crates/formats/src/html.rs](crates/formats/src/html.rs)
- [crates/formats/src/html/builder.rs](crates/formats/src/html/builder.rs)
- [crates/formats/src/html/css.rs](crates/formats/src/html/css.rs)
- [crates/formats/src/html/entity.rs](crates/formats/src/html/entity.rs)
- [crates/formats/src/html/export.rs](crates/formats/src/html/export.rs)
- [crates/formats/src/html/import.rs](crates/formats/src/html/import.rs)
- [crates/formats/src/html/lexer.rs](crates/formats/src/html/lexer.rs)
- [crates/formats/src/html/math_ruby.rs](crates/formats/src/html/math_ruby.rs)
- [crates/formats/src/html/tests.rs](crates/formats/src/html/tests.rs)
- [crates/formats/src/latex.rs](crates/formats/src/latex.rs)
- [crates/formats/src/latex/export.rs](crates/formats/src/latex/export.rs)
- [crates/formats/src/latex/lex.rs](crates/formats/src/latex/lex.rs)
- [crates/formats/src/latex/limits.rs](crates/formats/src/latex/limits.rs)
- [crates/formats/src/latex/math.rs](crates/formats/src/latex/math.rs)
- [crates/formats/src/latex/parser.rs](crates/formats/src/latex/parser.rs)
- [crates/formats/src/latex/table.rs](crates/formats/src/latex/table.rs)
- [crates/formats/src/latex/tests.rs](crates/formats/src/latex/tests.rs)
- [crates/formats/src/latex/units.rs](crates/formats/src/latex/units.rs)
- [crates/formats/src/markdown.rs](crates/formats/src/markdown.rs)
- [crates/formats/src/markdown/blocks.rs](crates/formats/src/markdown/blocks.rs)
- [crates/formats/src/markdown/export.rs](crates/formats/src/markdown/export.rs)
- [crates/formats/src/markdown/inlines.rs](crates/formats/src/markdown/inlines.rs)
- [crates/formats/src/markdown/tests.rs](crates/formats/src/markdown/tests.rs)
- [crates/formats/src/model.rs](crates/formats/src/model.rs)
- [crates/formats/src/model/color.rs](crates/formats/src/model/color.rs)
- [crates/formats/src/model/from_doc.rs](crates/formats/src/model/from_doc.rs)
- [crates/formats/src/model/media.rs](crates/formats/src/model/media.rs)
- [crates/formats/src/model/to_doc.rs](crates/formats/src/model/to_doc.rs)
- [crates/formats/src/model/types.rs](crates/formats/src/model/types.rs)
- [crates/formats/src/odt.rs](crates/formats/src/odt.rs)
- [crates/formats/src/rtf.rs](crates/formats/src/rtf.rs)
- [crates/formats/src/rtf/date.rs](crates/formats/src/rtf/date.rs)
- [crates/formats/src/rtf/export.rs](crates/formats/src/rtf/export.rs)
- [crates/formats/src/rtf/parse.rs](crates/formats/src/rtf/parse.rs)
- [crates/formats/src/rtf/reader.rs](crates/formats/src/rtf/reader.rs)
- [crates/formats/src/rtf/state.rs](crates/formats/src/rtf/state.rs)
- [crates/formats/src/rtf/styles.rs](crates/formats/src/rtf/styles.rs)
- [crates/formats/src/rtf/tests.rs](crates/formats/src/rtf/tests.rs)
- [crates/formats/src/rtf/text.rs](crates/formats/src/rtf/text.rs)
- [crates/formats/src/rtf/word.rs](crates/formats/src/rtf/word.rs)
- [crates/formats/src/sheet/xls.rs](crates/formats/src/sheet/xls.rs)
- [crates/formats/src/tests.rs](crates/formats/src/tests.rs)

</details>



## Purpose and Scope

The `wordcraft-formats` crate (`crates/formats/`) provides robust, lenient import and export engines for non-DOCX document formats: plain text (`.txt`), Markdown (`.md`), HTML (`.html`, `.htm`), Rich Text Format (`.rtf`), OpenDocument Text (`.odt`), and LaTeX (`.tex`).

To avoid implementing direct $N \times M$ format-to-format converters, the crate standardizes conversion through a common intermediate flow model (`crates/formats/src/model.rs`). All foreign parsers ingest bytes or text and emit this intermediate flow representation, which is subsequently lowered into the canonical `wordcraft_doc::Document`. Conversely, exporters lift a `Document` into the flow model and serialize it to the target format. All parsers are engineered to withstand malformed or hostile input by enforcing depth limits and size caps.

Sources: `crates/formats/src/lib.rs:1-16`, `crates/formats/src/model.rs:1-22`

---

## 1. The Intermediate Flow Model (`wordcraft-formats` Model)

The core data structures defining the intermediate representation reside in `crates/formats/src/model.rs`. The flow model decouples format syntax from document semantics.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["External Document Stream"]
    end
    subgraph "CodeEntitySpace"
      B["crates/formats/src/lib.rs::import()"] --> C["crates/formats/src/model.rs::Flow"]
      C --> D["crates/formats/src/model.rs::to_doc()"]
      D --> E["wordcraft_doc::Document"]
    end
    A --> B

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```

*Figure 1: High-level data flow mapping raw streams through format-specific parsers to the intermediate `Flow` model and `Document`.*

Sources: `crates/formats/src/model.rs:1-110`, `crates/formats/src/lib.rs:23-38`

### Key Model Structures

*   **`Flow`**: Contains a vector of `FBlock` items and a `Meta` struct. [crates/formats/src/model/types.rs:100-101]()
*   **`FBlock`**: Dispatches between paragraph blocks (`Para`) and table blocks (`FTable`). [crates/formats/src/model/types.rs:118-121]()
*   **`Para`**: Represents a paragraph annotated with a `Kind` (Normal, Heading, Title, Quote, Code, Rule), list membership (`ListInfo`), alignment (`Align`), page breaks, and inline sequences (`Inline`). [crates/formats/src/model/types.rs:130-139]()
*   **`Inline`**: Formatted text spans (`Inline::Text(String, Fmt)`), embedded images (`Inline::Image(Img)`), bookmark anchors (`Inline::Anchor(String)`), figures (`Inline::Figure(String)`), equations (`Inline::Equation`), and ruby annotations (`Inline::Ruby`). [crates/formats/src/model/types.rs:141-150]()
*   **`Fmt`**: Character formatting container supporting bold, italic, underline, strike, code spans, superscript/subscript, links, RGB text colors, font sizes, font families, and background highlighting. [crates/formats/src/model/types.rs:24-40]()
*   **`FTable` & `Cell`**: Matrices of cells supporting colspan, rowspan, vertical merges (`covered`), headers, shading, and nested blocks. [crates/formats/src/model/types.rs:152-183]()

Sources: `crates/formats/src/model.rs:1-183`, `crates/formats/src/model/types.rs:24-183`

---

## 2. Format Dispatch and Crate Entry Points

The crate exposes a unified API via `crates/formats/src/lib.rs`. The `EXTENSIONS` array defines the recognized file extensions.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
      X1["crates/formats/src/lib.rs::import()"] --> X2{"ext match"}
      X2 -->|"txt|text"| X3["crates/formats/src/txt.rs::import()"]
      X2 -->|"md|markdown"| X4["crates/formats/src/markdown.rs::import()"]
      X2 -->|"html|htm|xhtml"| X5["crates/formats/src/html.rs::import()"]
      X2 -->|"rtf"| X6["crates/formats/src/rtf.rs::import()"]
      X2 -->|"odt"| X7["crates/formats/src/odt.rs::import()"]
      X2 -->|"tex|latex"| X9["crates/formats/src/latex.rs::import()"]
      X3 --> X8["wordcraft_doc::Document::ensure_nonempty()"]
      X4 --> X8
      X5 --> X8
      X6 --> X8
      X7 --> X8
      X9 --> X8
    end

    style X1 fill:none,stroke:#000,stroke-width:1px
    style X2 fill:none,stroke:#000,stroke-width:1px
    style X3 fill:none,stroke:#000,stroke-width:1px
    style X4 fill:none,stroke:#000,stroke-width:1px
    style X5 fill:none,stroke:#000,stroke-width:1px
    style X6 fill:none,stroke:#000,stroke-width:1px
    style X7 fill:none,stroke:#000,stroke-width:1px
    style X8 fill:none,stroke:#000,stroke-width:1px
    style X9 fill:none,stroke:#000,stroke-width:1px
```

*Figure 2: Dispatch flow inside `crates/formats/src/lib.rs` delegating incoming buffers to specific format modules.*

| Extension | Importer Function | Exporter Function | Notes |
| :--- | :--- | :--- | :--- |
| `txt`, `text` | `txt::import(bytes)` | `txt::export(doc)` | UTF-8/UTF-16/CP1252 decoding, CRLF output |
| `md`, `markdown` | `markdown::import(&text)` | `markdown::export(doc)` | CommonMark subset + GFM tables/strikethrough |
| `html`, `htm` | `html::import(&text)` | `html::export(doc)` | Tolerant tag-soup reader, semantic HTML output |
| `rtf` | `rtf::import(bytes)` | `rtf::export(doc)` | Group/destination parser, font/color tables |
| `odt` | `odt::import(bytes)` | `odt::export(doc)` | ODF 1.3 Zip container with `content.xml` |
| `tex`, `latex` | `latex::import(&text)` | `latex::export(doc)` | LaTeX 2ε subset, math support |

Sources: `crates/formats/src/lib.rs:20-51`

---

## 3. Plain Text and Markdown Importers/Exporters

### Plain Text (`txt.rs`)
*   **Decoding (`crates/formats/src/txt.rs::decode`)**: Inspects byte streams for UTF-8 BOM (`0xEF, 0xBB, 0xBF`), UTF-16 LE/BE BOMs, or sniffs zero-byte distributions before falling back to Windows-1252 via `crates/formats/src/txt.rs::cp1252`. [crates/formats/src/txt.rs:31-57]()
*   **Import (`crates/formats/src/txt.rs::import`)**: Normalizes line endings (`\r\n` and `\r` to `\n`), filters out control characters except tabs, newlines, and form feeds, and wraps the result in `Document::from_text()`. [crates/formats/src/txt.rs:59-65]()
*   **Export (`crates/formats/src/txt.rs::export`)**: Walks the intermediate flow blocks, prepends list markers with tabs via `ListCounter::label()`, formats table rows with tab-separated cells, and outputs CRLF-terminated lines. [crates/formats/src/txt.rs:67-110]()

### Markdown (`markdown.rs`)
*   **Import (`crates/formats/src/markdown.rs::import`)**: Strips UTF-8 BOMs, splits lines while expanding leading tabs to 4-space stops (`crates/formats/src/markdown/blocks.rs::expand_tabs`), and invokes `parse_blocks()` to build an intermediate `Flow` model. [crates/formats/src/markdown/blocks.rs:41-65]()
*   **Supported Syntax**: Handles ATX headings (`#` through `######`), setext headings, block quotes (`Quote` style), fenced and indented code blocks, thematic breaks, nested bullet/ordered lists, GFM pipe tables with alignment specifiers (`crates/formats/src/markdown/blocks.rs::delimiter_row`), emphasis/strong formatting, strikethrough (`~~strike~~`), code spans, and inline/image links. [crates/formats/src/markdown.rs:1-11]()
*   **Export (`crates/formats/src/markdown.rs::export`)**: Writes the same constructs; pictures become `![alt](media-name)` placeholders. [crates/formats/src/markdown.rs:10]()

Sources: `crates/formats/src/txt.rs:1-110`, `crates/formats/src/markdown.rs:1-38`, `crates/formats/src/markdown/blocks.rs:41-65`

---

## 4. HTML Importer and Exporter (`html.rs`)

### HTML Import (`html.rs`)
The HTML importer is a tolerant tag-soup reader rather than a strict DOM parser (`crates/formats/src/html.rs`). It pairs a custom tokenizer (`crates/formats/src/html/lexer.rs`) with a stack of open elements (`MAX_STACK = 256` in `crates/formats/src/html/builder.rs`) that handles implicit closing rules for block elements (`p`, `li`, `tr`, `td`/`th`, and headings).
*   **Entity Decoding (`crates/formats/src/html/entity.rs::decode_entity` & `unescape`)**: Translates named entities (`&amp;`, `&nbsp;`, `&copy;`, etc.) and numeric entities (`&#38;`, `#x26`) into Unicode strings, falling back to Windows-1252 for control ranges. [crates/formats/src/html/entity.rs:27-158]()
*   **Element Recognition**: Understands structural tags (`p`, `div`, `h1`-`h6`, `blockquote`, `pre`), formatting tags (`b`/`strong`, `i`/`em`, `u`, `s`/`del`, `sup`/`sub`, `code`), lists (`ul`/`ol`/`li`), tables (`table`/`tr`/`td`/`th` with `colspan`/`rowspan`), and inline images (`img` with `data:` URIs). Inline CSS properties (`color`, `background-color`, `font-weight`, `font-style`, `font-size`, `font-family`, `text-decoration`, `text-align`) are parsed directly into `Fmt` and `Para` attributes. [crates/formats/src/html.rs:3-10]()
*   **CSS Handling**: CSS comes from `style` attributes and from `style` elements' rules with simple selectors (`p`, `.note`, `p.note`), applied in cascade order (specificity, then source order, then the `style` attribute). [crates/formats/src/html.rs:11-13]()

### HTML Export (`html.rs`)
*   **Export (`crates/formats/src/html.rs::export`)**: Serializes the `Document` into clean semantic HTML with inline CSS styles. Embedded pictures are converted into `data:` URIs. Ruby annotations are exported as `<ruby>`. [crates/formats/src/html.rs:16-17]()

Sources: `crates/formats/src/html.rs:1-17`, `crates/formats/src/html/builder.rs:9`, `crates/formats/src/html/entity.rs:27-158`

---

## 5. RTF, ODT, and LaTeX Importers/Exporters

### Rich Text Format (`rtf.rs`)
*   **Export (`crates/formats/src/rtf.rs`)**: Builds font and color tables (`crates/formats/src/rtf/export.rs::Tables`), generates stylesheet definitions for headings, titles, quotes, and code, and serializes paragraphs with alignment and character formatting (`\b`, `\i`, `\ul`, `\strike`, `\super`, `\sub`, `\fs`, `\cf`). Hyperlinks are emitted as `HYPERLINK` fields, and pictures are embedded using `\pngblip` or `\jpegblip`. [crates/formats/src/rtf.rs:1-9]()
*   **Import (`crates/formats/src/rtf.rs`)**: Implements a tolerant RTF group and destination parser (`crates/formats/src/rtf/state.rs::MAX_GROUPS = 512`, `crates/formats/src/rtf/state.rs::MAX_PICT = 64 MB`). Unknown destinations marked with `\*` are skipped. It extracts Unicode points (`\uN`), Windows-1252 hex escapes (`\'hh`), formatting directives, lists (`\ls`/`\ilvl`), bookmarks, and tables. It handles various code pages (`\ansicpg`, `\mac`, `\pc`, `\pca`, `\fcharset`, `\cpg`). [crates/formats/src/rtf.rs:10-19]()

### OpenDocument Text (`odt.rs`)
*   **Export (`crates/formats/src/odt.rs`)**: Packages documents into ODF 1.3 compliant Zip archives containing:
    1.  `mimetype` (stored uncompressed as the first entry).
    2.  `META-INF/manifest.xml`.
    3.  `content.xml` (containing paragraphs, `text:h` headings, automatic text/paragraph styles, lists, tables with spans, and pictures stored under `Pictures/`).
    4.  `styles.xml` (default styles and page layout geometry).
    5.  `meta.xml`.
    [crates/formats/src/odt.rs:1-9]()
*   **Import (`crates/formats/src/odt.rs`)**: Unzips and parses `content.xml` and `styles.xml` using `quick_xml` (`crates/formats/src/odt/limits.rs::MAX_ENTRY = 256 MB`, `crates/formats/src/odt/limits.rs::MAX_XML_DEPTH = 512`), resolving style inheritance and automatic styles. It reads tracked changes (ODF 1.3 Part 3 §5.5) mapping them to `Document::revisions`. [crates/formats/src/odt.rs:10-18]()

### LaTeX (`latex.rs`)
*   **Export (`crates/formats/src/latex.rs`)**: Writes a standalone LaTeX 2ε `article` that compiles with pdfLaTeX, XeLaTeX or LuaLaTeX. It uses common packages (`fontenc`, `ulem`, `xcolor`, `multirow`, `amsmath`, `hyperref`). Headings become unnumbered sectioning commands, lists `itemize`/`enumerate`, tables `tabular`, equations `$…$` / `\[…\]`, and character formatting the matching text commands. Pictures are replaced by their alternative text. [crates/formats/src/latex.rs:1-8]()
*   **Import (`crates/formats/src/latex.rs`)**: Reads a subset of LaTeX including `\title`/`\author`, sectioning commands, paragraphs, lists, `quote`, `center`/`flush…`, `verbatim`-like environments, `tabular` (with `\multicolumn`/`\multirow`), inline and display math, text formatting, colors, links, accents, and special characters. It is not a TeX engine; macros are not expanded. Unknown commands are dropped, but their braced arguments are kept as text. Group and environment nesting is depth-limited, and input size is capped (`crates/formats/src/latex/limits.rs::MAX_NEST`, `crates/formats/src/latex/limits.rs::MAX_SOURCE`). [crates/formats/src/latex.rs:10-19]()

Sources: `crates/formats/src/rtf.rs:1-26`, `crates/formats/src/odt.rs:1-26`, `crates/formats/src/latex.rs:1-44`, `crates/formats/src/rtf/export.rs`, `crates/formats/src/rtf/state.rs`, `crates/formats/src/odt/limits.rs`, `crates/formats/src/latex/limits.rs`

---

# Page: Raster Rendering and PDF Export

# Raster Rendering and PDF Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/layout/src/display.rs](crates/layout/src/display.rs)
- [crates/pdf/src/export.rs](crates/pdf/src/export.rs)
- [crates/pdf/src/exporter.rs](crates/pdf/src/exporter.rs)
- [crates/pdf/src/exporter/draw.rs](crates/pdf/src/exporter/draw.rs)
- [crates/pdf/src/exporter/nav.rs](crates/pdf/src/exporter/nav.rs)
- [crates/pdf/src/exporter/text.rs](crates/pdf/src/exporter/text.rs)
- [crates/pdf/src/glyphs.rs](crates/pdf/src/glyphs.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/metadata.rs](crates/pdf/src/metadata.rs)
- [crates/pdf/src/options.rs](crates/pdf/src/options.rs)
- [crates/pdf/src/paint.rs](crates/pdf/src/paint.rs)
- [crates/pdf/src/picture.rs](crates/pdf/src/picture.rs)
- [crates/pdf/src/tags.rs](crates/pdf/src/tags.rs)
- [crates/pdf/src/tests.rs](crates/pdf/src/tests.rs)
- [crates/render/src/cache_tests.rs](crates/render/src/cache_tests.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/media.rs](crates/render/src/media.rs)
- [crates/render/src/tests.rs](crates/render/src/tests.rs)
- [crates/render/src/tests/color_glyphs.rs](crates/render/src/tests/color_glyphs.rs)

</details>



## Purpose and Scope

This page covers the implementation details of visual output generation in WordCraft, specifically page rasterization via `wordcraft-render` using `vello_cpu` [crates/render/src/lib.rs:1-2]() and PDF document export via `wordcraft-pdf` using `krilla` [crates/pdf/src/lib.rs:1-2](). These subsystems take layout trees (`DocLayout`, `Page`) and convert them into interactive rasters, UI textures, or standards-compliant vector PDF documents with embedded fonts, text extraction, tags, and interactive links.

Sources: `crates/render/src/lib.rs:1-2`(), `crates/pdf/src/lib.rs:1-2`()

---

## 1. Raster Rendering (`wordcraft-render`)

The `wordcraft-render` crate provides CPU-based vector and raster rendering for pages using `vello_cpu` [crates/render/src/lib.rs:1-2](). It translates display primitives produced by the layout engine into pixel buffers (`Rendered`).

### Key Structures and Functions

- `Rendered`: Represents a premultiplied RGBA8 row-major image buffer [crates/render/src/lib.rs:48-51](). It provides conversion methods to straight RGBA [crates/render/src/lib.rs:54-66](), PNG (`to_png`) [crates/render/src/lib.rs:76-91](), JPEG (`to_jpeg`) [crates/render/src/lib.rs:93-113](), and direct pixel sampling (`pixel`) [crates/render/src/lib.rs:115-127](). The `encodable` method checks if the pixel data fits within `wordcraft_geom::MAX_RASTER_PIXELS` [crates/render/src/lib.rs:70-74]().
- `RenderOptions`: Configures display options, paper color, and formatting mark colors [crates/render/src/lib.rs:156-168](). It includes `text_darkening` for font smoothing and `dark` mode for lightness inversion [crates/render/src/lib.rs:163-168]().
- `render_page()`: Computes pixel dimensions based on a scaling factor (clamped to `MAX_SIDE` = 16,000 pixels) and delegates to `render_region()` [crates/render/src/lib.rs:166-171](). `MAX_SIDE` is defined as 16,000 [crates/render/src/lib.rs:43]().
- `render_region()`: Instantiates a `vello_cpu::RenderContext` with multi-threading configured via `default_threads()` and executes the drawing commands [crates/render/src/lib.rs:174-177](). `default_threads` provides a platform-specific default for worker threads [crates/render/src/lib.rs:30-39]().
- `decode_pixmap()` and `pixmap_for()`: Handle image caching and decoding for embedded document media [crates/render/src/media.rs:69-75](). The `MediaCache` struct manages decoded media with an approximate byte budget and entry limit [crates/render/src/media.rs:13-16, 4-9](). `decode_pixmap_within` allows specifying an explicit RGBA byte budget for decoding [crates/render/src/media.rs:78-105]().
- `set_paint` and `set_paint_inked`: Functions to apply `Paint` objects to the `RenderContext`, handling solid colors, linear, and radial gradients, with an optional `ink` function for dark mode adjustments [crates/render/src/lib.rs:131-148]().

### Media Caching

The `wordcraft-render` crate employs two `MediaCache` instances: one for images (`images()`) and one for vector graphics (`vectors()`) [crates/render/src/media.rs:52-59](). These caches store decoded media (pixmaps for images, `Vector` objects for metafiles) to avoid redundant decoding. Each cache has a byte budget (`CACHE_BYTES`) and an entry limit (`CACHE_ENTRIES`) [crates/render/src/media.rs:4-9](). When the budget or entry cap is hit, the cache is cleared [crates/render/src/media.rs:39-42](). Entries in the cache hold a `Weak` reference to the source bytes to ensure the source can be freed with the document [crates/render/src/media.rs:19]().

#### Media Cache Diagram
```mermaid
graph TD
    subgraph "wordcraft-render"
        MediaCache["MediaCache<T>"]
        Entry["Entry<T>"]
        ImagesCache["images() (Mutex<MediaCache<Option<Arc<Pixmap>>>>)"]
        VectorsCache["vectors() (Mutex<MediaCache<Option<Arc<Vector>>>>)"]
    end

    Document["wordcraft_doc::Document"] -->| "media: HashMap<String, Vec<u8>>" | MediaKey["Media Key (String)"]
    MediaKey -->| "src: Arc<Vec<u8>>" | Entry
    Entry -->| "val: T (Pixmap or Vector)" | ImagesCache
    Entry -->| "val: T (Pixmap or Vector)" | VectorsCache

    MediaCache -- "get(key, src)" -->| "Option<T>" | RenderProcess["Rendering Process"]
    MediaCache -- "insert(key, src, val, size)" -->| "Updates cache" | RenderProcess

    style MediaCache fill:#ace,stroke:#333,stroke-width:2px
    style Entry fill:#ace,stroke:#333,stroke-width:2px
    style ImagesCache fill:#ace,stroke:#333,stroke-width:2px
    style VectorsCache fill:#ace,stroke:#333,stroke-width:2px
```
Sources: `crates/render/src/media.rs:1-60`(), `crates/render/src/cache_tests.rs:1-52`()

### Rendering Data Flow Diagram

The diagram below maps the natural language concept of page rasterization to the underlying code entities in `wordcraft-render` and `vello_cpu`.

```mermaid
graph TD
    DocumentSpace["Document and Layout Model"] -->| "Page & DisplayList" | DisplayFn["wordcraft_layout::display::page_display"]
    DisplayFn -->| "Draw Primitives (Draw enum)" | RenderRegion["wordcraft_render::render_region"]
    RenderRegion -->| "RenderOptions, MediaCache" | VelloCtx["vello_cpu::RenderContext"]
    VelloCtx -->| "Pixmap Rasterization" | RenderedObj["wordcraft_render::Rendered"]
    RenderedObj -->| "to_png / to_jpeg" | OutputBytes["Encoded Image Bytes"]
```

Sources: `crates/render/src/lib.rs:1-177`(), `crates/layout/src/display.rs:36-132`()

---

## 2. PDF Export (`wordcraft-pdf`)

The `wordcraft-pdf` crate manages document export to PDF using the `krilla` library [crates/pdf/src/lib.rs:1-2](). It processes layout trees and writes pages containing real text (with embedded subsetted fonts and Unicode character maps), vector graphics, raster images, outline hierarchies, and tagged PDF structure trees [crates/pdf/src/lib.rs:3-17]().

### Key Structures and Functions

- `PdfError`: Error enumeration covering layout validation, missing pages, and write failures [crates/pdf/src/options.rs:10-20]().
- `PdfOptions`: Configuration structure controlling page ranges, metadata overrides, tagged PDF generation (`tagged`), tracked changes markup (`include_markup`), and content stream compression (`compress`) [crates/pdf/src/options.rs:23-40]().
- `export()`: Entry point that runs document pagination using `layout()` and delegates to `export_layout_inner()` [crates/pdf/src/export.rs:13-18]().
- `export_layout()`: Public entry point to export an already existing `DocLayout` [crates/pdf/src/export.rs:21-22]().
- `export_layout_inner()`: Handles the core export logic, including page selection, font embedding fallback (retrying with outlined glyphs if subsetting fails), and iterating through pages to render content [crates/pdf/src/export.rs:26-51]().
- `Exporter`: A central struct holding the document, layout, options, and various caches (fonts, images, vectors, CMaps) and state for the PDF generation process, including tags, links, and bookmarks [crates/pdf/src/exporter.rs:18-43]().
    - `font()`: Retrieves or embeds a font, falling back to outlining glyphs if `krilla` cannot subset it [crates/pdf/src/exporter.rs:46-70]().
    - `cmap()`: Provides a character map for a given font face, used for Unicode text extraction [crates/pdf/src/exporter.rs:72-83]().
    - `vector()`: Parses and caches metafile pictures (WMF/EMF) [crates/pdf/src/exporter.rs:85-102]().
    - `image()`: Loads and caches raster images [crates/pdf/src/exporter.rs:104-113]().
    - `tagged()`: Wraps drawing operations in PDF marked-content sections for accessibility and structure, handling `Artifact`, `Para`, and `Figure` roles [crates/pdf/src/exporter.rs:117-145]().
    - `draw()`: Dispatches `wordcraft_layout::display::Draw` primitives to the `krilla::Surface`, handling glyphs, fills, lines, images, shapes, ink strokes, and paths [crates/pdf/src/exporter/draw.rs:7-130]().
    - `glyphs()`: Renders glyph runs, applying synthetic bold/italic, handling text scaling, and mapping glyphs to Unicode for text extraction [crates/pdf/src/exporter/text.rs:81-158](). It uses `map_text` to align glyphs with their corresponding text ranges [crates/pdf/src/exporter/text.rs:19-79]().
    - `link_rect()`: Creates PDF link annotations for hyperlinks [crates/pdf/src/exporter/text.rs:160-161]().
    - `outline()`: Builds the PDF document outline (table of contents) from document headings [crates/pdf/src/exporter/nav.rs:10-11]().
    - `tag_tree()`: Constructs the PDF logical structure tree for accessibility [crates/pdf/src/tags.rs:10-11]().
- `Fit`: Describes how a layout page maps onto its PDF page, considering markup areas and paper scaling [crates/pdf/src/export.rs:141-162]().

### Glyph Handling and Text Extraction

The PDF exporter ensures text is selectable, searchable, and extractable.
- `glyph_id()`: Converts WordCraft's 32-bit glyph IDs to `krilla`'s 16-bit `GlyphId`, mapping oversized IDs to `.notdef` (glyph 0) [crates/pdf/src/glyphs.rs:8-10]().
- `glyph_outlines()`: Generates `krilla::Path` objects from font outlines for glyphs that cannot be embedded or subsetted [crates/pdf/src/glyphs.rs:13-24]().
- `left_to_right()`: Determines if a glyph run is already in left-to-right visual order, which is important for PDF text extractors [crates/pdf/src/glyphs.rs:27-31]().
- `split_clusters()`: Divides text ranges for glyph clusters, ensuring correct character mapping for ligatures and marks [crates/pdf/src/glyphs.rs:39-80]().
- `visual_order()`: Arranges glyphs in visual order, handling right-to-left text and clusters, to aid text extraction [crates/pdf/src/glyphs.rs:88-123]().
- `baseline()`: Calculates the common baseline for a run of glyphs [crates/pdf/src/glyphs.rs:125-137]().

### PDF Export Data Flow Diagram

The diagram below bridges the PDF export high-level requirements to the specific functions and modules in `wordcraft-pdf` and `krilla`.

```mermaid
graph TD
    InputDoc["wordcraft_doc::Document"] -->| "layout()" | DocLayout["wordcraft_layout::DocLayout"]
    DocLayout -->| "export_layout_inner()" | Exporter["wordcraft_pdf::Exporter"]

    subgraph "Exporter Initialization"
        Exporter -- "doc, lay, opts" --> ExporterState["Exporter State (caches, tags, links)"]
        ExporterState -- "font()" --> FontCache["fonts: HashMap<u32, (FaceRef, Option<Font>)>"]
        ExporterState -- "cmap()" --> CMapCache["cmaps: HashMap<u32, Arc<HashMap<u32, char>>>"]
        ExporterState -- "vector()" --> VectorCache["vectors: HashMap<String, Option<Arc<Vector>>>"]
        ExporterState -- "image()" --> ImageCache["images: HashMap<String, Option<Image>>"]
        ExporterState -- "bookmarks" --> BookmarkCache["bookmarks: OnceCell<HashMap<String, Pos>>"]
    end

    Exporter -- "outline()" --> OutlineBuilder["krilla::outline::Outline"]
    Exporter -- "tag_tree()" --> TagTreeBuilder["krilla::tagging::TagTree"]
    Exporter -- "metadata()" --> MetadataBuilder["krilla::write::Metadata"]

    Exporter -- "Iterate pages" --> PageProcessing["For each Page in DocLayout"]
    PageProcessing -->| "Fit::of()" | PageFit["Page Fit (scaling, offset)"]
    PageProcessing -->| "start_page_with()" | KrillaPage["krilla::page::Page"]
    KrillaPage -->| "surface()" | KrillaSurface["krilla::surface::Surface"]

    KrillaSurface -->| "draw(Draw)" | DrawDispatcher["Exporter::draw()"]
    DrawDispatcher -->| "Draw::Glyphs" | GlyphRenderer["Exporter::glyphs()"]
    GlyphRenderer -->| "map_text(), split_clusters(), visual_order()" | TextExtraction["Text Extraction Logic"]
    DrawDispatcher -->| "Draw::Image" | ImageRenderer["Exporter::image()"]
    DrawDispatcher -->| "Draw::Shape, Draw::Path" | ShapePathRenderer["krilla::geom::PathBuilder"]
    DrawDispatcher -->| "Draw::Ink" | InkRenderer["krilla::geom::PathBuilder"]

    DrawDispatcher -->| "tagged(Role, alt, ...)" | TaggedContent["krilla::tagging::ContentTag"]
    GlyphRenderer -->| "link_rect()" | LinkAnnotation["krilla::annotation::LinkAnnotation"]

    KrillaPage -->| "add_annotation()" | AnnotationAdder["Add Links to Page"]
    KrillaPage -->| "finish()" | PageFinished["Page Content Stream"]

    PageFinished -->| "writer.finish()" | PdfBytes["Result<Vec<u8>, PdfError>"]

    style Exporter fill:#ace,stroke:#333,stroke-width:2px
    style ExporterState fill:#ace,stroke:#333,stroke-width:2px
    style FontCache fill:#ace,stroke:#333,stroke-width:2px
    style CMapCache fill:#ace,stroke:#333,stroke-width:2px
    style VectorCache fill:#ace,stroke:#333,stroke-width:2px
    style ImageCache fill:#ace,stroke:#333,stroke-width:2px
    style BookmarkCache fill:#ace,stroke:#333,stroke-width:2px
    style OutlineBuilder fill:#ace,stroke:#333,stroke-width:2px
    style TagTreeBuilder fill:#ace,stroke:#333,stroke-width:2px
    style MetadataBuilder fill:#ace,stroke:#333,stroke-width:2px
    style PageProcessing fill:#ace,stroke:#333,stroke-width:2px
    style PageFit fill:#ace,stroke:#333,stroke-width:2px
    style KrillaPage fill:#ace,stroke:#333,stroke-width:2px
    style KrillaSurface fill:#ace,stroke:#333,stroke-width:2px
    style DrawDispatcher fill:#ace,stroke:#333,stroke-width:2px
    style GlyphRenderer fill:#ace,stroke:#333,stroke-width:2px
    style TextExtraction fill:#ace,stroke:#333,stroke-width:2px
    style ImageRenderer fill:#ace,stroke:#333,stroke-width:2px
    style ShapePathRenderer fill:#ace,stroke:#333,stroke-width:2px
    style InkRenderer fill:#ace,stroke:#333,stroke-width:2px
    style TaggedContent fill:#ace,stroke:#333,stroke-width:2px
    style LinkAnnotation fill:#ace,stroke:#333,stroke-width:2px
    style AnnotationAdder fill:#ace,stroke:#333,stroke-width:2px
    style PageFinished fill:#ace,stroke:#333,stroke-width:2px
```

Sources: `crates/pdf/src/lib.rs:1-143`(), `crates/pdf/src/export.rs:1-171`(), `crates/pdf/src/exporter.rs:1-154`(), `crates/pdf/src/exporter/draw.rs:1-130`(), `crates/pdf/src/exporter/text.rs:1-161`(), `crates/pdf/src/glyphs.rs:1-139`(), `crates/pdf/src/options.rs:10-40`(), `crates/pdf/src/exporter/nav.rs:10-11`(), `crates/pdf/src/tags.rs:10-11`()

---

# Page: Legacy Binary Formats: .doc and Metafiles

# Legacy Binary Formats: .doc and Metafiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/cjk_numbers.rs](crates/doc/src/cjk_numbers.rs)
- [crates/docbin/src/drawing.rs](crates/docbin/src/drawing.rs)
- [crates/docbin/src/fmt.rs](crates/docbin/src/fmt.rs)
- [crates/docbin/src/lib.rs](crates/docbin/src/lib.rs)
- [crates/docbin/src/media.rs](crates/docbin/src/media.rs)
- [crates/docbin/src/notes.rs](crates/docbin/src/notes.rs)
- [crates/docbin/src/officeart.rs](crates/docbin/src/officeart.rs)
- [crates/docbin/src/piece.rs](crates/docbin/src/piece.rs)
- [crates/docbin/src/sections.rs](crates/docbin/src/sections.rs)
- [crates/docbin/src/sprm.rs](crates/docbin/src/sprm.rs)
- [crates/docbin/src/stsh.rs](crates/docbin/src/stsh.rs)
- [crates/docbin/src/table.rs](crates/docbin/src/table.rs)
- [crates/docbin/src/tests.rs](crates/docbin/src/tests.rs)
- [crates/docbin/src/tests/drawing.rs](crates/docbin/src/tests/drawing.rs)
- [crates/metafile/Cargo.toml](crates/metafile/Cargo.toml)
- [crates/metafile/src/bytes.rs](crates/metafile/src/bytes.rs)
- [crates/metafile/src/canvas.rs](crates/metafile/src/canvas.rs)
- [crates/metafile/src/dib.rs](crates/metafile/src/dib.rs)
- [crates/metafile/src/emf.rs](crates/metafile/src/emf.rs)
- [crates/metafile/src/geom.rs](crates/metafile/src/geom.rs)
- [crates/metafile/src/lib.rs](crates/metafile/src/lib.rs)
- [crates/metafile/src/place.rs](crates/metafile/src/place.rs)
- [crates/metafile/src/tests.rs](crates/metafile/src/tests.rs)
- [crates/metafile/src/wmf.rs](crates/metafile/src/wmf.rs)
- [xtask/src/layers.rs](xtask/src/layers.rs)

</details>



This page details the implementation of the `wordcraft-docbin` and `wordcraft-metafile` crates. `wordcraft-docbin` is responsible for reading and parsing the legacy Microsoft Word `.doc` binary file format (Word 97-2003), converting its internal structures like the File Information Block (FIB), piece table, Storage Property Revisions (SPRM), OfficeArt drawings, styles, and notes into WordCraft's internal document model. `wordcraft-metafile` handles the parsing and rendering of Windows Metafiles (WMF) and Enhanced Metafiles (EMF), which are often embedded within `.doc` files.

## `wordcraft-docbin`: .doc Reader

The `wordcraft-docbin` crate provides a clean-room implementation for reading `.doc` files, adhering to the Microsoft Open Specifications ([MS-DOC]). It is designed to be lenient, skipping unknown structures and falling back to defaults for bad numbers, while also being bounded to prevent resource exhaustion from hostile inputs.

Sources: [crates/docbin/src/lib.rs:1-8]()

### Core Components and Data Flow

The `.doc` parsing process involves several key steps and components:

1.  **Compound File Binary (CFB) Container Parsing**: A `.doc` file is a CFB container. The reader first extracts the necessary streams, primarily "WordDocument" and "0Table" (or "1Table").
2.  **File Information Block (FIB) Parsing**: The FIB is the central data structure in a `.doc` file, containing pointers to other critical structures and document properties.
3.  **Piece Table Construction**: The piece table describes how the document's text is laid out, referencing chunks of text within the "WordDocument" stream.
4.  **Property Revision (SPRM) Application**: SPRMs are instructions that apply formatting and other properties to text, paragraphs, and tables. These are interpreted and applied to the document model.
5.  **OfficeArt and Media Handling**: Embedded drawings and images (OfficeArt) are extracted and converted into WordCraft's media representation.
6.  **Style Sheet Resolution**: Styles defined within the `.doc` are parsed and resolved to apply consistent formatting.
7.  **Notes and Sections**: Footnotes, endnotes, and section properties are extracted.

The overall process is initiated by the `read` function, which takes a byte slice representing the `.doc` file and returns a `wordcraft_doc::Document`.

Sources: [crates/docbin/src/lib.rs:3-8](), [crates/docbin/src/lib.rs:27-38]()

### `Docbin` Architecture

The `wordcraft-docbin` crate is structured into several modules, each handling a specific aspect of the `.doc` format:

*   `crypt`: Handles decryption of password-protected documents.
*   `drawing`: Manages floating shapes and pictures, including their anchors and text box stories.
*   `fib`: Parses the File Information Block.
*   `fkp`: Deals with File Piece Table (FKP) structures.
*   `fmt`: Interprets SPRMs and resolves style chains.
*   `list`: Handles list numbering definitions.
*   `media`: Manages inline pictures and the shared store for all document media.
*   `metadata`: Extracts document metadata.
*   `notes`: Parses footnotes and endnotes.
*   `officeart`: Processes OfficeArt (Escher) drawing records.
*   `piece`: Constructs and uses the piece table.
*   `sections`: Extracts section properties.
*   `sprm`: Decodes Storage Property Revisions.
*   `stsh`: Handles style sheet definitions.
*   `table`: Parses table structures and properties.

Sources: [crates/docbin/src/lib.rs:11-25]()

#### Diagram: `wordcraft-docbin` Module Dependencies

```mermaid
graph TD
    A[crates/docbin/src/lib.rs] --> B(fib)
    A --> C(piece)
    A --> D(sprm)
    A --> E(fmt)
    A --> F(officeart)
    A --> G(media)
    A --> H(drawing)
    A --> I(stsh)
    A --> J(notes)
    A --> K(sections)
    A --> L(table)
    A --> M(crypt)
    A --> N(fkp)
    A --> O(list)
    A --> P(metadata)

    E --> D
    E --> I
    G --> F
    H --> G
    H --> F
    L --> D
    L --> E
```

Sources: [crates/docbin/src/lib.rs:11-25]()

### Key Data Structures and Implementation Details

#### File Information Block (FIB)

The FIB is the entry point to most document data. The `fib` module is responsible for parsing this complex structure. The `FibSpec` struct in tests demonstrates the configurable parts of a minimal FIB.

Sources: [crates/docbin/src/tests.rs:29-39]()

#### Piece Table

The `piece` module is crucial for reconstructing the document's text. The piece table maps character positions (CPs) to file offsets (`fc`) within the "WordDocument" stream. It also indicates whether text is compressed (Windows-1252) or uncompressed (UTF-16LE). The `plcpcd` function in tests illustrates how a piece table is constructed.

Sources: [crates/docbin/src/tests.rs:84-104]()

#### Storage Property Revisions (SPRM)

The `sprm` module decodes SPRMs, which are byte sequences that specify formatting changes. The `fmt` module then applies these SPRMs to `CharProps` and `ParaProps` structs. For example, `C_BOLD` (0x0835) and `P_JC` (0x2461) are SPRM opcodes for character bolding and paragraph justification, respectively. The `decode` function in `table.rs` shows how SPRMs are processed for table properties.

Sources: [crates/docbin/src/fmt.rs:12-28](), [crates/docbin/src/fmt.rs:30-60](), [crates/docbin/src/table.rs:111-112]()

#### OfficeArt and Media

The `officeart` module parses Escher drawing records, which define shapes, pictures, and their properties. The `media` module manages the storage and retrieval of these embedded images. Images are identified by their location (`fc_pic` for inline images, or BLIP store index for floating images) and are deduplicated. A budget (`MAX_MEDIA_BYTES`, `MAX_DECODE_WORK`) is enforced to prevent excessive memory usage during image decoding.

The `Rec` struct represents a generic OfficeArt record, and `record` function parses its header. `children` helps traverse container records.

Sources: [crates/docbin/src/officeart.rs:54-58](), [crates/docbin/src/officeart.rs:63-72](), [crates/docbin/src/media.rs:16-23](), [crates/docbin/src/media.rs:43-64]()

#### Diagram: OfficeArt and Media Processing

```mermaid
graph TD
    A[WordDocument Stream] --> B{fc_pic}
    B --> C[media::Pictures::get()]
    C --> D{Locate PICF}
    D --> E[officeart::fbse_record()]
    E --> F[officeart::blip()]
    F --> G[metafile::parse()]
    G --> H[media::Pictures::insert()]
    H --> I[wordcraft_doc::Document::media]
    J[0Table Stream] --> K{OfficeArtContent}
    K --> L[officeart::children()]
    L --> M[officeart::fbse_blip()]
    M --> G
    N[drawing::anchors()] --> C
    N --> O[drawing::textbox_stories()]
    O --> P[wordcraft_doc::Document::parts]
```

Sources: [crates/docbin/src/media.rs:99-102](), [crates/docbin/src/media.rs:157-168](), [crates/docbin/src/officeart.rs:157-168](), [crates/docbin/src/drawing.rs:74-81](), [crates/docbin/src/drawing.rs:45-60]()

#### Styles and Numbering

The `stsh` module parses the style sheet information, including character and paragraph styles. The `fmt` module uses this information to resolve the final properties applied to runs and paragraphs. List numbering is handled by the `list` module.

Sources: [crates/docbin/src/fmt.rs:195-196]()

#### Tables

The `table` module processes table-specific SPRMs and assembles cells into `wordcraft_doc::table::Table` blocks. It handles properties like row height, cell merging, and borders. The `RowInfo` struct captures the table context from a paragraph mark's PAPX.

Sources: [crates/docbin/src/table.rs:53-82](), [crates/docbin/src/table.rs:111-112]()

### Error Handling and Safety Limits

The `wordcraft-docbin` crate implements robust error handling and safety limits to prevent crashes or excessive resource consumption when dealing with malformed or hostile `.doc` files.

*   `DocbinError`: An enum defining various parsing errors, including `Container`, `NotWord`, `PasswordRequired`, `WrongPassword`, `Encryption`, `Limit`, and `Malformed`.
*   `MAX_STREAM`, `MAX_PARTS`, `MAX_TOTAL_CHARS`, `MAX_WORK`: Constants defining limits on stream sizes, header/footer parts, total characters, and repeated work (e.g., processing complex properties).
*   `Work` struct: Tracks the `MAX_WORK` budget and logs when certain operations are skipped due to budget exhaustion.
*   `officeart::MAX_DEPTH`, `officeart::MAX_RECORDS`, `officeart::MAX_BSE`, `officeart::MAX_DRAWINGS`, `officeart::MAX_METAFILE`, `officeart::MAX_DIB_SIDE`: Limits specific to OfficeArt parsing to prevent deep recursion or large allocations.

Sources: [crates/docbin/src/lib.rs:147-171](), [crates/docbin/src/lib.rs:44-57](), [crates/docbin/src/lib.rs:88-129](), [crates/docbin/src/officeart.rs:16-27]()

## `wordcraft-metafile`: EMF/WMF Parsing and Rendering

The `wordcraft-metafile` crate is responsible for parsing and rendering Windows Metafiles (WMF) and Enhanced Metafiles (EMF). These formats are commonly used to embed vector graphics in `.doc` files. The crate converts metafile records into a series of drawing primitives that can be rendered by WordCraft's rendering engine.

Sources: [crates/metafile/src/lib.rs]()

### Core Components and Data Flow

1.  **Metafile Detection**: The `is_metafile` function checks if a given byte buffer is a WMF or EMF.
2.  **Parsing**: The `parse` function dispatches to either the WMF or EMF parser based on the format.
3.  **Record Interpretation**: Both WMF and EMF consist of a sequence of records. The parsers interpret these records, which define drawing operations (e.g., drawing lines, rectangles, text, bitmaps).
4.  **Canvas State Management**: A `Canvas` struct maintains the graphics device context (DC) state, including mapping modes, transforms, selected pens, brushes, and fonts.
5.  **Primitive Conversion**: Metafile drawing operations are converted into WordCraft's internal `Item` enum, which includes `Path`, `Bitmap`, and `Text`.
6.  **Placement and Transformation**: The `place` module handles fitting the parsed metafile items into a target rectangle, applying cropping and scaling.

Sources: [crates/metafile/src/lib.rs:1-2](), [crates/metafile/src/lib.rs:10-11](), [crates/metafile/src/canvas.rs:1-4](), [crates/metafile/src/place.rs:109-112]()

### `metafile` Architecture

The `wordcraft-metafile` crate is structured as follows:

*   `bytes`: Utility functions for reading little-endian data.
*   `canvas`: Manages the drawing state (pens, brushes, transforms) and converts metafile records into raw drawing primitives.
*   `dib`: Handles Device-Independent Bitmaps (DIBs).
*   `emf`: Specific parser for Enhanced Metafiles.
*   `geom`: Geometric primitives and transformations.
*   `lib.rs`: Main entry point, metafile detection, and overall parsing logic.
*   `place`: Handles the placement and transformation of metafile items onto a target surface.
*   `wmf`: Specific parser for Windows Metafiles.

Sources: [crates/metafile/src/bytes.rs](), [crates/metafile/src/canvas.rs](), [crates/metafile/src/dib.rs](), [crates/metafile/src/emf.rs](), [crates/metafile/src/geom.rs](), [crates/metafile/src/lib.rs](), [crates/metafile/src/place.rs](), [crates/metafile/src/wmf.rs]()

#### Diagram: `wordcraft-metafile` Module Dependencies

```mermaid
graph TD
    A[crates/metafile/src/lib.rs] --> B(emf)
    A --> C(wmf)
    A --> D(canvas)
    A --> E(place)
    B --> D
    B --> F(bytes)
    B --> G(dib)
    C --> D
    C --> F
    C --> G
    D --> F
    D --> H(geom)
    E --> H
```

Sources: [crates/metafile/src/lib.rs:1-2](), [crates/metafile/src/emf.rs](), [crates/metafile/src/wmf.rs](), [crates/metafile/src/canvas.rs](), [crates/metafile/src/place.rs](), [crates/metafile/src/bytes.rs](), [crates/metafile/src/dib.rs](), [crates/metafile/src/geom.rs]()

### Key Data Structures and Implementation Details

#### `Canvas`

The `Canvas` struct is central to metafile parsing. It simulates a GDI device context, managing the current mapping mode (`MM_TEXT`, `MM_ISOTROPIC`, etc.), window and viewport extents, world transform (`Xform`), and selected GDI objects (pens, brushes, fonts). It provides methods like `device` to transform logical coordinates to device coordinates.

Sources: [crates/metafile/src/canvas.rs:101-110](), [crates/metafile/src/canvas.rs:126-131]()

#### `Item` and `PlacedItem`

The `Item` enum represents the raw drawing primitives extracted from the metafile (Path, Bitmap, Text). The `place` module then converts these into `PlacedItem`s, which are transformed and cropped to fit a target rectangle, ready for rendering. `PlacedItem::Path` contains a `kurbo::BezPath`, `PlacedItem::Bitmap` references the original bitmap and its target rectangle, and `PlacedItem::Text` contains the text run and its transformation matrix.

Sources: [crates/metafile/src/lib.rs:18-21](), [crates/metafile/src/place.rs:35-44]()

#### `Picture`

The `Picture` struct in `lib.rs` encapsulates the parsed metafile, holding its dimensions and a vector of `Item`s. It provides the `fit` method to calculate the affine transform needed to fit the picture into a given rectangle with optional cropping, and the `place` method to apply this transform to its items.

Sources: [crates/metafile/src/lib.rs:16-17](), [crates/metafile/src/place.rs:117-124](), [crates/metafile/src/place.rs:130-140]()

#### Metafile Record Parsing

Both `emf.rs` and `wmf.rs` contain functions to parse their respective record types. For example, `wrec` and `erec` in `tests.rs` demonstrate the structure of WMF and EMF records, respectively. These parsers read record types, lengths, and parameters, updating the `Canvas` state or generating `Item`s.

Sources: [crates/metafile/src/tests.rs:23-34](), [crates/metafile/src/tests.rs:66-75]()

### Safety Limits

Similar to `wordcraft-docbin`, `wordcraft-metafile` employs safety limits to prevent resource exhaustion:

*   `MAX_BYTES`, `MAX_ITEMS`, `MAX_OBJECTS`, `MAX_PATH_OPS`, `MAX_STACK`: Constants limiting the total bytes processed, number of drawing items, GDI objects, path operations, and DC stack depth.
*   `MAX_BITMAP_SIDE`: Limits the maximum side length of a bitmap that renderers will draw.
*   `MAX_COORD`: Coordinates beyond this value are considered "far off any page" and are ignored.

Sources: [crates/metafile/src/lib.rs:13-14](), [crates/metafile/src/canvas.rs:3](), [crates/metafile/src/place.rs:9-11]()

## Crate Layering

Both `wordcraft-docbin` and `wordcraft-metafile` are classified as Layer 2 crates within the WordCraft architecture. This means they can depend on Layer 0 and Layer 1 crates, but not on higher layers. This layering helps maintain a clear separation of concerns and prevents circular dependencies.

Sources: [xtask/src/layers.rs:43-44]()

```mermaid
graph TD
    L0[Layer 0: geom, control-key]
    L1[Layer 1: doc, fonts, metafile]
    L2[Layer 2: docx, docbin, formats]
    L3[Layer 3: render, pdf]
    L4[Layer 4: engine]
    L5[Layer 5: mcp, zotero]
    L6[Layer 6: ui-egui]

    L0 --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> L6

    subgraph wordcraft-docbin
        docbin_crate[docbin]
    end

    subgraph wordcraft-metafile
        metafile_crate[metafile]
    end

    L1 --> metafile_crate
    L1 --> docbin_crate
```

Sources: [xtask/src/layers.rs:35-50]()

---

# Page: User Interface (egui)

# User Interface (egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/wordcraft/src/file_dialogs.rs](apps/wordcraft/src/file_dialogs.rs)
- [crates/ui-egui/src/backstage.rs](crates/ui-egui/src/backstage.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/file_dialogs.rs](crates/ui-egui/src/file_dialogs.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/ribbon.rs](crates/ui-egui/src/ribbon.rs)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



## Purpose and Scope

The `wordcraft-ui-egui` crate serves as WordCraft's primary graphical front end [crates/ui-egui/Cargo.toml:6](). It delivers a Microsoft Word-style desktop and web interface comprising a title bar, Quick Access Toolbar, ribbon tabs, rulers, a page canvas, side panes, status bar, Backstage view, dialog modals, and localization support [crates/ui-egui/src/lib.rs:1-3](). 

The frontend acts as a thin presentation layer over `wordcraft-engine`, translating user interactions and programmatic control requests into command executions (`WordApp::run`) [crates/ui-egui/src/lib.rs:4-5](). 

```mermaid
graph TD
    UI["wordcraft-ui-egui"] --> |"Injects Services & UiState"| WA["WordApp"]
    WA --> |"Drives Session State"| SE["wordcraft-engine::Session"]
    SE --> |"Mutates Document"| DOC["wordcraft-doc"]
    WA --> |"Commands via Control API"| CR["ControlRequest"]
    
    subgraph "Code Entity Space"
        WA
        SE
        DOC
        CR
    end
```
*Sources: [crates/ui-egui/src/lib.rs:88-117](), [crates/ui-egui/src/control.rs:20-31]()*

---

## 6.1 WordApp State and Frame Loop

The core state of the egui application is encapsulated within `WordApp` [crates/ui-egui/src/app.rs:100](), which holds the document `Session` [crates/ui-egui/src/lib.rs:88](), persistent `UiState` [crates/ui-egui/src/lib.rs:143](), injected platform `Services` [crates/ui-egui/src/lib.rs:115](), canvas rendering structures [crates/ui-egui/src/canvas.rs:91-146](), and autosave metadata [crates/ui-egui/src/lib.rs:116](). 

The application frame loop processes events, tracks geometry changes through `window_geometry` [crates/ui-egui/src/window_geometry.rs:1-8](), updates recent file lists, and dispatches UI lifecycle hooks like `WordApp::logic` and `WordApp::ui` [crates/ui-egui/src/app.rs:100-447]().

```mermaid
graph TD
    Main["eframe::App::logic"] --> |"Calls logic"| WA_Logic["WordApp::logic"]
    WA_Logic --> |"Tracks Geometry"| WG["window_geometry::track"]
    Main_UI["eframe::App::ui"] --> |"Renders frame"| WA_UI["WordApp::ui"]
    Exit["eframe::App::on_exit"] --> |"Persists prefs"| Save["save_prefs"]

    subgraph "Code Entity Space"
        Main
        WA_Logic
        WG
        WA_UI
        Exit
        Save
    end
```
*Sources: [crates/ui-egui/src/app.rs:100-447](), [crates/ui-egui/src/window_geometry.rs:1-8]*

For deep technical details on service injection, state serialization, window geometry tracking, and the background autosave inbox, see [WordApp State and Frame Loop](#6.1).

*Sources: [crates/ui-egui/src/app.rs:100-447](), [crates/ui-egui/src/lib.rs:88-183](), [crates/ui-egui/src/window_geometry.rs:1-8]()*

---

## 6.2 Document Canvas

The document canvas, defined in `crates/ui-egui/src/canvas.rs`, is responsible for rendering document pages on a grey background [crates/ui-egui/src/canvas.rs:1-2](). It uses cached page textures or full-resolution tiles for very tall pages. On top of this, `egui` draws the caret, selection, rulers, and handles mouse editing [crates/ui-egui/src/canvas.rs:2-3](). The `CanvasState` struct manages textures, tiles, page content fingerprints, scroll behavior, caret visibility, and various drag states [crates/ui-egui/src/canvas.rs:91-146]().

For details on page geometry mapping, rendering display lists, and event handling within the view area, see [Document Canvas](#6.2).

*Sources: [crates/ui-egui/src/canvas.rs:1-146]()*

---

## 6.3 Chrome: Ribbon, Panes, Backstage and Dialogs

The UI chrome encompasses the application's surrounding elements. The `ribbon` module [crates/ui-egui/src/ribbon.rs:1]() draws the tab strip and each tab's groups, with controls running commands by ID [crates/ui-egui/src/ribbon.rs:1](). The `backstage` module [crates/ui-egui/src/backstage.rs:1]() handles the File tab, including Home/New, Open, Info, Save As, Print, Export, Close, Options, and About pages [crates/ui-egui/src/backstage.rs:10-22](). Dialogs, defined in `crates/ui-egui/src/dialogs.rs`, cover various functionalities like Font, Paragraph, Find & Replace, Insert Table, Page Setup, and more, all ending by running a command [crates/ui-egui/src/dialogs.rs:1-7]().

For details on widget layouts, dialog routing, theme definitions, and credits generation, see [Chrome: Ribbon, Panes, Backstage and Dialogs](#6.3).

*Sources: [crates/ui-egui/src/ribbon.rs:1-79](), [crates/ui-egui/src/backstage.rs:1-60](), [crates/ui-egui/src/dialogs.rs:1-60]()*

---

## 6.4 Internationalization

WordCraft provides multi-language support through an internal string translation system (`tl!` macro and `i18n::t`) [crates/ui-egui/src/lib.rs:18-22](). The `i18n` module [crates/ui-egui/src/i18n.rs:1]() manages the translation catalog, which is built from TSV files [crates/ui-egui/src/i18n.rs:1-100](). This system allows for localization of UI strings, ensuring the application can be presented in different languages.

For details on catalog handling, translation fallback mechanisms, and localization testing harnesses, see [Internationalization](#6.4).

*Sources: [crates/ui-egui/src/lib.rs:18-22](), [crates/ui-egui/src/i18n.rs:1-100]()*

---

# Page: WordApp State and Frame Loop

# WordApp State and Frame Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/wordcraft/Cargo.toml](apps/wordcraft/Cargo.toml)
- [apps/wordcraft/src/apple_events.rs](apps/wordcraft/src/apple_events.rs)
- [apps/wordcraft/src/graphics.rs](apps/wordcraft/src/graphics.rs)
- [apps/wordcraft/src/main.rs](apps/wordcraft/src/main.rs)
- [crates/engine/src/session/documents.rs](crates/engine/src/session/documents.rs)
- [crates/engine/src/session/layout.rs](crates/engine/src/session/layout.rs)
- [crates/engine/src/session/snapshot.rs](crates/engine/src/session/snapshot.rs)
- [crates/engine/src/snapshot.rs](crates/engine/src/snapshot.rs)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/app.rs](crates/ui-egui/src/app.rs)
- [crates/ui-egui/src/app/commands.rs](crates/ui-egui/src/app/commands.rs)
- [crates/ui-egui/src/app/files.rs](crates/ui-egui/src/app/files.rs)
- [crates/ui-egui/src/app/fonts.rs](crates/ui-egui/src/app/fonts.rs)
- [crates/ui-egui/src/app/frame.rs](crates/ui-egui/src/app/frame.rs)
- [crates/ui-egui/src/app/input.rs](crates/ui-egui/src/app/input.rs)
- [crates/ui-egui/src/canvas/tests.rs](crates/ui-egui/src/canvas/tests.rs)
- [crates/ui-egui/src/clock.rs](crates/ui-egui/src/clock.rs)
- [crates/ui-egui/src/dialogs/dialogs_refs/sources.rs](crates/ui-egui/src/dialogs/dialogs_refs/sources.rs)
- [crates/ui-egui/src/documents.rs](crates/ui-egui/src/documents.rs)
- [crates/ui-egui/src/services.rs](crates/ui-egui/src/services.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [crates/ui-egui/src/tests.rs](crates/ui-egui/src/tests.rs)
- [crates/ui-egui/src/window_ui.rs](crates/ui-egui/src/window_ui.rs)
- [crates/ui-egui/src/windows.rs](crates/ui-egui/src/windows.rs)
- [crates/ui-egui/src/wordart_menus.rs](crates/ui-egui/src/wordart_menus.rs)

</details>



## Purpose and Scope
This page details the implementation of `WordApp`, the primary egui-based frontend controller for WordCraft (`wordcraft-ui-egui`), and its integration with the host desktop application (`apps/wordcraft`). It covers application state containers (`WordApp` and `UiState`), platform service injection, window geometry tracking and persistence, the asynchronous inbox, autosave mechanics, and the per-frame event/logic loop.

Sources: `crates/ui-egui/src/lib.rs:1-120`(), `apps/wordcraft/src/main.rs:1-43`()

---

## Core State Structures (`WordApp` and `UiState`)

The frontend application state is split into two primary structures: `WordApp`, which holds runtime frame counters, command channels, and active dialog states; and `UiState`, a serializable struct capturing user preferences, ribbon/backstage visibility, recent files, and window layout configuration.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AppRoot["Application Container"] --> UserPrefs["Persistent User Preferences"]
        AppRoot --> ActiveSession["Document Editing Session"]
        AppRoot --> CanvasMgr["Canvas and Rendering State"]
        AppRoot --> WindowManagement["Multi-Document Window Management"]
    end
    subgraph "Code Entity Space"
        AppRoot --> WordAppStruct["WordApp (crates/ui-egui/src/app.rs)"]
        UserPrefs --> UiStateStruct["UiState (crates/ui-egui/src/state.rs)"]
        ActiveSession --> SessionStruct["Session (wordcraft-engine/src/session.rs)"]
        CanvasMgr --> CanvasStateStruct["CanvasState (crates/ui-egui/src/canvas.rs)"]
        WindowManagement --> WindowsStruct["Windows (crates/ui-egui/src/windows.rs)"]
    end
```
*Figure 1: Mapping of high-level application state concepts to core code entities.*

Sources: `crates/ui-egui/src/app.rs:1-120`(), `crates/ui-egui/src/state.rs:1-92`(), `crates/ui-egui/src/windows.rs:1-93`(), `crates/engine/src/session.rs:1-100`()

### `WordApp` Runtime Fields
The `WordApp` struct manages the integration between the document engine (`Session`), user interface state (`UiState`), injected platform callbacks (`Services`), and control communication channels:
- `session`: The underlying document editing model and command registry (`Session`) [crates/ui-egui/src/app.rs:100]().
- `ui`: The active user interface preferences (`UiState`) [crates/ui-egui/src/app.rs:101]().
- `services`: Host-provided callback hooks (`Services`) [crates/ui-egui/src/app.rs:102]().
- `canvas`: Viewport canvas tracking state, zooming, and pan offsets (`CanvasState`) [crates/ui-egui/src/app.rs:103]().
- `dialog`: Optional active modal or dialog view (`Option<Dialog>`) [crates/ui-egui/src/app.rs:104]().
- `control_rx`: Optional receiver channel for control-protocol and automation requests (`Receiver<ControlRequest>`) [crates/ui-egui/src/app.rs:105]().
- `frame_ms` / `quit_requested`: Performance metrics and execution lifecycle flags [crates/ui-egui/src/app.rs:118-119]().
- `windows`: Manages multiple native windows, each potentially showing a different document [crates/ui-egui/src/app.rs:106]().

Sources: `crates/ui-egui/src/app.rs:94-120`()

### `UiState` Persistence Schema
`UiState` derives `Serialize` and `Deserialize` using camelCase JSON representation, allowing state to be persisted across launches [crates/ui-egui/src/state.rs:1-86]():
- Ribbon state (`tab`, `backstage`, `backstage_page`, `ribbon_collapsed`) [crates/ui-egui/src/state.rs:10-13]().
- Navigation and theme settings (`dark`, `nav_tab`, `show_discord`, `language`) [crates/ui-egui/src/state.rs:14-17]().
- Author attribution (`author`) and recent file paths (`recent`) [crates/ui-egui/src/state.rs:18-19]().
- Desktop window geometry (`window`) [crates/ui-egui/src/state.rs:20]().

Sources: `crates/ui-egui/src/state.rs:1-92`()

---

## Services Injection and Platform Handlers

To decouple platform-specific file dialogues and OS-level operations from the pure-logic UI crate, `Services` provides a container of closure hooks injected by the host entry point.

```mermaid
graph TD
    subgraph "Natural Language Space"
        OpenDialog["Open File Dialog"] --> PickOpen["pick_open callback"]
        SaveDialog["Save File Dialog"] --> PickSave["pick_save callback"]
        BrowserDownload["Web Browser Download"] --> Download["download callback"]
        AsyncInbox["Asynchronous File Drop"] --> InboxQueue["Inbox Queue"]
        Autosave["Autosave Trigger"] --> AutosaveCallback["on_autosave callback"]
    end
    subgraph "Code Entity Space"
        PickOpen --> ServicesOpen["Services.pick_open"]
        PickSave --> ServicesSave["Services.pick_save"]
        Download --> ServicesDownload["Services.download"]
        InboxQueue --> ServicesInbox["Services.inbox"]
        AutosaveCallback --> ServicesAutosave["Services.on_autosave"]
    end
```
*Figure 2: Platform service injection mapping.*

Sources: `crates/ui-egui/src/services.rs:1-54`(), `apps/wordcraft/src/main.rs:104-120`()

The desktop implementation configures standard `rfd::FileDialog` handlers for document selection, picture insertion, and file saving [apps/wordcraft/Cargo.toml:77-80](), while web targets utilize asynchronous blob delivery hooks (`open_async`, `download`, and `inbox`) [crates/ui-egui/src/services.rs:45-51](). The `on_autosave` callback is used to trigger platform-specific autosave mechanisms [crates/ui-egui/src/services.rs:39]().

Sources: `crates/ui-egui/src/services.rs:38-54`(), `apps/wordcraft/Cargo.toml:77-80`()

---

## Window Geometry Tracking and Persistence

The desktop application preserves window position, dimensions, and maximized status across sessions via `WindowGeometry` [crates/ui-egui/src/window_geometry.rs:1-6]() and preferences serialization in `main.rs` [apps/wordcraft/src/main.rs:45-102]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        WindowResize["Window Resize or Move"] --> TrackGeom["Track Viewport Metrics"]
        SanityCheck["Sanitize Dimensions"] --> ClampSize["Clamp to Screen Bounds"]
        MonitorChange["External Monitor Removal"] --> RescuePos["Rescue Offscreen Position"]
        MaximizeRequest["Maximize Window"] --> MaximizeCmd["Maximize Command"]
    end
    subgraph "Code Entity Space"
        TrackGeom --> FuncTrack["WindowGeometry::track"]
        SanityCheck --> FuncSanitized["WindowGeometry::sanitized"]
        RescuePos --> FuncRescue["take_rescue"]
        MaximizeCmd --> FuncMaximize["maximize_after_open"]
    end
```
*Figure 3: Window geometry tracking state machine.*

Sources: `crates/ui-egui/src/window_geometry.rs:31-92`(), `apps/wordcraft/src/main.rs:45-102`()

### Key Functions
- `WindowGeometry::track(...)`: Evaluates viewport info (`egui::ViewportInfo`) against the current window state, ignoring minimized or full-screen interruptions to preserve the last un-maximized layout [crates/ui-egui/src/window_geometry.rs:35-51]().
- `WindowGeometry::sanitized()`: Validates that dimensions are finite, positive, and bounded within `MIN_SIZE` and `MAX_SIZE` (16,384 x 16,384 points), filtering out corrupt coordinate inputs [crates/ui-egui/src/window_geometry.rs:55-64]().
- `take_rescue(...)`: Detects monitor disconnection by comparing saved monitor dimensions with the current active display, centering the window on the primary display if it would otherwise open off-screen [apps/wordcraft/src/main.rs:79-81]().
- `maximize_after_open()`: Returns a `ViewportCommand::Maximize` if the window should be maximized after opening, typically for newly opened windows [apps/wordcraft/src/main.rs:78]().

Sources: `crates/ui-egui/src/window_geometry.rs:35-91`(), `apps/wordcraft/src/main.rs:78-81`()

---

## Inbox, Autosave, and Frame Loop Execution

The frame loop is governed by the `eframe::App` trait implementation in `apps/wordcraft/src/main.rs`, which delegates execution to `WordApp::logic` and tracks viewport updates [apps/wordcraft/src/main.rs:22-33]().

### Frame Processing and Viewport Tracking
During each frame iteration:
1. `WordApp::logic(ctx)` executes UI state updates, command dispatch, canvas redrawing, and control-server message processing [apps/wordcraft/src/main.rs:55]().
2. Viewport metrics are polled via `WindowGeometry::track` to record current window bounds [apps/wordcraft/src/main.rs:75]().
3. If window rescue is required due to monitor changes, `take_rescue` shifts the window outer position via `egui::ViewportCommand::OuterPosition` [apps/wordcraft/src/main.rs:79-81]().
4. If a window should be maximized after opening, `maximize_after_open` sends the `egui::ViewportCommand::Maximize` command [apps/wordcraft/src/main.rs:78]().
5. The `raw_input_hook` method records the native window state before `WordApp` processes input, ensuring `logic` always has the most up-to-date window geometry [apps/wordcraft/src/main.rs:107-114]().
6. Upon application exit (`on_exit`), user preferences and window geometry are serialized to `ui.json` in the platform-specific configuration directory (`Library/Application Support/WordCraft` on macOS, `APPDATA/WordCraft` on Windows, or `XDG_CONFIG_HOME` on Linux) [apps/wordcraft/src/main.rs:119-126]().

Sources: `apps/wordcraft/src/main.rs:22-43`(), `apps/wordcraft/src/main.rs:45-102`(), `crates/ui-egui/src/window_geometry.rs:35-91`(), `apps/wordcraft/src/main.rs:107-114`(), `apps/wordcraft/src/main.rs:119-126`()

### Multi-Document Windows
WordCraft supports multiple native windows, each capable of displaying a different document [crates/ui-egui/src/windows.rs:1-9](). The `Windows` struct manages these windows, tracking their IDs, associated documents, and UI states [crates/ui-egui/src/windows.rs:66-93]().

- `WordApp::logic` performs app-wide work once per frame, then `WordApp::ui` draws each window in turn [crates/ui-egui/src/windows.rs:9-12]().
- When a document becomes active, if no window shows it, a new window is opened. If a window already shows it, that window is brought to the front [crates/ui-egui/src/windows.rs:15-18]().
- `WordApp::sync_document` handles switching the active document within a window, parking the previous document's state and restoring the new one's [crates/ui-egui/src/documents.rs:45-89](). This includes autosave paths and comment drafts [crates/ui-egui/src/documents.rs:17-22]().
- Closing a window that is one of several showing the same document leaves the document open. Closing the last window for a document closes the document [crates/ui-egui/src/windows.rs:27-28]().

Sources: `crates/ui-egui/src/windows.rs:1-93`(), `crates/ui-egui/src/documents.rs:1-370`()

---

# Page: Document Canvas

# Document Canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/wordcraft/src/file_dialogs.rs](apps/wordcraft/src/file_dialogs.rs)
- [crates/ui-egui/src/backstage.rs](crates/ui-egui/src/backstage.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/canvas/balloons.rs](crates/ui-egui/src/canvas/balloons.rs)
- [crates/ui-egui/src/canvas/context_menu.rs](crates/ui-egui/src/canvas/context_menu.rs)
- [crates/ui-egui/src/canvas/cursor.rs](crates/ui-egui/src/canvas/cursor.rs)
- [crates/ui-egui/src/canvas/geometry.rs](crates/ui-egui/src/canvas/geometry.rs)
- [crates/ui-egui/src/canvas/input.rs](crates/ui-egui/src/canvas/input.rs)
- [crates/ui-egui/src/canvas/links.rs](crates/ui-egui/src/canvas/links.rs)
- [crates/ui-egui/src/canvas/margins.rs](crates/ui-egui/src/canvas/margins.rs)
- [crates/ui-egui/src/canvas/navigation.rs](crates/ui-egui/src/canvas/navigation.rs)
- [crates/ui-egui/src/canvas/pages.rs](crates/ui-egui/src/canvas/pages.rs)
- [crates/ui-egui/src/canvas/reading.rs](crates/ui-egui/src/canvas/reading.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/file_dialogs.rs](crates/ui-egui/src/file_dialogs.rs)
- [crates/ui-egui/src/keys.rs](crates/ui-egui/src/keys.rs)
- [crates/ui-egui/src/keys/alt_code.rs](crates/ui-egui/src/keys/alt_code.rs)
- [crates/ui-egui/src/keys/canvas.rs](crates/ui-egui/src/keys/canvas.rs)
- [crates/ui-egui/src/keys/ime.rs](crates/ui-egui/src/keys/ime.rs)
- [crates/ui-egui/src/keys/shortcuts.rs](crates/ui-egui/src/keys/shortcuts.rs)
- [crates/ui-egui/src/keys/tests.rs](crates/ui-egui/src/keys/tests.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/panes.rs](crates/ui-egui/src/panes.rs)
- [crates/ui-egui/src/ribbon.rs](crates/ui-egui/src/ribbon.rs)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



The document canvas serves as the primary visual workspace in the `wordcraft-ui-egui` frontend [crates/ui-egui/src/lib.rs:30](). It renders paginated documents against a neutral background, manages texture caching for performance optimization, handles mouse and keyboard input for direct document editing, and overlays interactive elements such as carets, text selections, rulers, and comment balloons.

Sources: `crates/ui-egui/src/lib.rs:30`

---

## Page Geometry and Scaling

The canvas computes spatial positioning for every page in content space (points), dynamically adjusting based on zoom levels, view modes, and fit settings [crates/ui-egui/src/canvas.rs:41]().

The scaling factor is anchored by the standard typographic conversion constant `PX_PER_PT` (96 pixels per inch divided by 72 points per inch) [crates/ui-egui/src/canvas.rs:79](). The `geometry` function evaluates available screen space and calculates individual page bounding rectangles (`Rect`) arranged in single or multi-column grids [crates/ui-egui/src/canvas.rs:41]().

```mermaid
graph TD
    A["WordApp"] --> B["geometry"]
    B --> C["DocLayout"]
    B --> D["ViewState"]
    D --> E["Zoom / Fit Mode"]
    E --> F["Geometry Struct"]
    F --> G["Page Rectangles"]
    F --> H["Content Width & Scale"]

    sub: "Sources: crates/ui-egui/src/canvas.rs:41, crates/ui-egui/src/canvas.rs:79"
```

Sources: `crates/ui-egui/src/canvas.rs:41`, `crates/ui-egui/src/canvas.rs:79`

---

## Texture Caching and Page Fingerprinting

To prevent costly re-rasterization on every UI frame, the canvas caches rendered page textures in `CanvasState` (`textures: HashMap<usize, (u64, TextureHandle)>`) [crates/ui-egui/src/canvas.rs:91]().

Each page's content is reduced to a unique hash via `page_key` [crates/ui-egui/src/canvas.rs:62](), which incorporates scale, view options (`screen_render_options` [crates/ui-egui/src/canvas.rs:61]()), header/footer editing context, page background properties, watermarks, dimensions, and layout primitives (`Placed::Lines`, `Placed::Fill`, `Placed::Rule`, `Placed::Image`, `Placed::Shape`). A texture is only re-rendered when its fingerprint changes.

```mermaid
graph TD
    A["WordApp Session"] --> B["page_key"]
    B --> C["Scale & View Options (screen_render_options)"]
    B --> D["Page Dimensions & Items"]
    B --> E["Media & Watermark"]
    C --> F["Hash Fingerprint u64"]
    D --> F
    E --> F
    F --> G{"Cache Match?"}
    G -- Yes --> H["Reuse TextureHandle"]
    G -- No --> I["Re-render Page Texture"]

    sub: `crates/ui-egui/src/canvas.rs:61`, `crates/ui-egui/src/canvas.rs:62`, `crates/ui-egui/src/canvas.rs:91`
```

Sources: `crates/ui-egui/src/canvas.rs:61`, `crates/ui-egui/src/canvas.rs:62`, `crates/ui-egui/src/canvas.rs:91`

---

## Mouse Handling, Selection, and Carets

Direct manipulation of the document occurs through mouse and keyboard events processed inside the canvas UI loop. The `mouse` function in `crates/ui-egui/src/canvas/input.rs` is the entry point for pointer input handling [crates/ui-egui/src/canvas/input.rs:96-114]().

- **Selection**: Managed by the `Selection` struct, allowing collapsed carets or extended text ranges. The `UnitDrag` struct [crates/ui-egui/src/canvas/input.rs:20-26]() tracks drag-selection state, including the unit of selection (e.g., "document") and the number of clicks [crates/ui-egui/src/canvas/input.rs:20-26](). `hold_document_selection` [crates/ui-egui/src/canvas/input.rs:31-35]() is used to manage whole-document selections.
- **Caret Blink & Scrolling**: The `CanvasState` tracks `caret_visible_since` [crates/ui-egui/src/canvas.rs:119]() for blinking and `scroll_to_caret` [crates/ui-egui/src/canvas.rs:100]() to ensure the active cursor remains visible within the viewport.
- **Dragging**: Mouse drag gestures update selection ranges dynamically, interacting with coordinate transformations via `pos_from_screen` [crates/ui-egui/src/canvas.rs:37](). The `dragging` field in `CanvasState` [crates/ui-egui/src/canvas.rs:122]() indicates an active drag-selection. Auto-scrolling during drag-selection is handled by `edge_scroll` [crates/ui-egui/src/canvas/input.rs:64-77]() and `clamped_scroll` [crates/ui-egui/src/canvas/input.rs:80-82]().
- **IME Preedit**: Input Method Editor (IME) handling is managed by the `ime` module [crates/ui-egui/src/keys/ime.rs](). The `observe_ime` function [crates/ui-egui/src/keys/ime.rs]() processes IME events, and `ImeEditOutcome` [crates/ui-egui/src/keys/tests.rs:4-6]() classifies the result of IME edits.

Sources: `crates/ui-egui/src/canvas.rs:37`, `crates/ui-egui/src/canvas.rs:100`, `crates/ui-egui/src/canvas.rs:119`, `crates/ui-egui/src/canvas.rs:122`, `crates/ui-egui/src/canvas/input.rs:20-26`, `crates/ui-egui/src/canvas/input.rs:31-35`, `crates/ui-egui/src/canvas/input.rs:64-77`, `crates/ui-egui/src/canvas/input.rs:80-82`, `crates/ui-egui/src/canvas/input.rs:96-114`, `crates/ui-egui/src/keys/ime.rs`, `crates/ui-egui/src/keys/tests.rs:4-6`

---

## Rulers and Comment Balloons

The canvas renders contextual layout UI overlays around the primary document body:

- **Rulers**: Horizontal and vertical rulers are enabled conditionally based on view preferences (`view.ruler`, `ViewMode::Print`, and not in read mode) [crates/ui-egui/src/canvas.rs:72](). They use fixed dimensional thickness constants such as `RULER` (22 points) [crates/ui-egui/src/canvas.rs:84]().
- **Comment Balloons**: When markup display is active (`show_markup`), the layout computes a dedicated margin width via `markup_width` [crates/ui-egui/src/canvas.rs:41]() (e.g., 216 points) beside each page to accommodate comment balloons without overlapping body text. The `balloons` module [crates/ui-egui/src/canvas/balloons.rs]() handles their rendering and interaction, including `select_balloon` and `deselect_balloon` [crates/ui-egui/src/canvas.rs:33]().

Sources: `crates/ui-egui/src/canvas.rs:33`, `crates/ui-egui/src/canvas.rs:41`, `crates/ui-egui/src/canvas.rs:72`, `crates/ui-egui/src/canvas.rs:84`, `crates/ui-egui/src/canvas/balloons.rs`

---

## Links and Context Menus

The canvas supports interactive elements like hyperlinks and context-sensitive menus.

- **Links**: The `links` module [crates/ui-egui/src/canvas/links.rs]() manages the detection and interaction with hyperlinks within the document. Functions like `is_followable_link` [crates/ui-egui/src/canvas/links.rs]() determine if a link can be activated. The `open_url` field in `CanvasState` [crates/ui-egui/src/canvas.rs:137]() stores a URL to be opened.
- **Context Menus**: The `context_menu` module [crates/ui-egui/src/canvas/context_menu.rs]() provides context-sensitive menus. The `context_menu` function [crates/ui-egui/src/canvas.rs:34]() is responsible for displaying these menus based on the current selection or hovered element.

Sources: `crates/ui-egui/src/canvas.rs:34`, `crates/ui-egui/src/canvas.rs:137`, `crates/ui-egui/src/canvas/links.rs`

---

# Page: Chrome: Ribbon, Panes, Backstage and Dialogs

# Chrome: Ribbon, Panes, Backstage and Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/fonts/Cargo.toml](crates/fonts/Cargo.toml)
- [crates/fonts/src/fontdb.rs](crates/fonts/src/fontdb.rs)
- [crates/fonts/src/fontdb/user.rs](crates/fonts/src/fontdb/user.rs)
- [crates/fonts/src/fontdb/user/tests.rs](crates/fonts/src/fontdb/user/tests.rs)
- [crates/fonts/src/lib.rs](crates/fonts/src/lib.rs)
- [crates/fonts/src/math.rs](crates/fonts/src/math.rs)
- [crates/fonts/src/ui_fallback.rs](crates/fonts/src/ui_fallback.rs)
- [crates/fonts/src/word.rs](crates/fonts/src/word.rs)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/dialogs/bookmarks.rs](crates/ui-egui/src/dialogs/bookmarks.rs)
- [crates/ui-egui/src/dialogs/chrome.rs](crates/ui-egui/src/dialogs/chrome.rs)
- [crates/ui-egui/src/dialogs/dialogs_insert.rs](crates/ui-egui/src/dialogs/dialogs_insert.rs)
- [crates/ui-egui/src/dialogs/dialogs_insert/columns.rs](crates/ui-egui/src/dialogs/dialogs_insert/columns.rs)
- [crates/ui-egui/src/dialogs/dialogs_insert/field.rs](crates/ui-egui/src/dialogs/dialogs_insert/field.rs)
- [crates/ui-egui/src/dialogs/dialogs_insert/symbol.rs](crates/ui-egui/src/dialogs/dialogs_insert/symbol.rs)
- [crates/ui-egui/src/dialogs/dialogs_insert/tests.rs](crates/ui-egui/src/dialogs/dialogs_insert/tests.rs)
- [crates/ui-egui/src/dialogs/dialogs_refs.rs](crates/ui-egui/src/dialogs/dialogs_refs.rs)
- [crates/ui-egui/src/dialogs/dialogs_refs/caption.rs](crates/ui-egui/src/dialogs/dialogs_refs/caption.rs)
- [crates/ui-egui/src/dialogs/dialogs_refs/common.rs](crates/ui-egui/src/dialogs/dialogs_refs/common.rs)
- [crates/ui-egui/src/dialogs/dialogs_refs/cross_ref.rs](crates/ui-egui/src/dialogs/dialogs_refs/cross_ref.rs)
- [crates/ui-egui/src/dialogs/dialogs_refs/index.rs](crates/ui-egui/src/dialogs/dialogs_refs/index.rs)
- [crates/ui-egui/src/dialogs/dialogs_refs/shell.rs](crates/ui-egui/src/dialogs/dialogs_refs/shell.rs)
- [crates/ui-egui/src/dialogs/dialogs_refs/tests.rs](crates/ui-egui/src/dialogs/dialogs_refs/tests.rs)
- [crates/ui-egui/src/dialogs/dialogs_refs/toc.rs](crates/ui-egui/src/dialogs/dialogs_refs/toc.rs)
- [crates/ui-egui/src/dialogs/dispatch.rs](crates/ui-egui/src/dialogs/dispatch.rs)
- [crates/ui-egui/src/dialogs/find.rs](crates/ui-egui/src/dialogs/find.rs)
- [crates/ui-egui/src/dialogs/font.rs](crates/ui-egui/src/dialogs/font.rs)
- [crates/ui-egui/src/dialogs/mailings.rs](crates/ui-egui/src/dialogs/mailings.rs)
- [crates/ui-egui/src/dialogs/page_setup.rs](crates/ui-egui/src/dialogs/page_setup.rs)
- [crates/ui-egui/src/dialogs/paragraph.rs](crates/ui-egui/src/dialogs/paragraph.rs)
- [crates/ui-egui/src/dialogs/styles.rs](crates/ui-egui/src/dialogs/styles.rs)
- [crates/ui-egui/src/dialogs/tests.rs](crates/ui-egui/src/dialogs/tests.rs)
- [crates/ui-egui/src/equation_tab.rs](crates/ui-egui/src/equation_tab.rs)
- [crates/ui-egui/src/file_browser.rs](crates/ui-egui/src/file_browser.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/keytips.rs](crates/ui-egui/src/keytips.rs)
- [crates/ui-egui/src/keytips/tests.rs](crates/ui-egui/src/keytips/tests.rs)
- [crates/ui-egui/src/mini_toolbar.rs](crates/ui-egui/src/mini_toolbar.rs)
- [crates/ui-egui/src/mini_toolbar/tests.rs](crates/ui-egui/src/mini_toolbar/tests.rs)
- [crates/ui-egui/src/previews.rs](crates/ui-egui/src/previews.rs)
- [crates/ui-egui/src/ribbon/arrange.rs](crates/ui-egui/src/ribbon/arrange.rs)
- [crates/ui-egui/src/ribbon/charts.rs](crates/ui-egui/src/ribbon/charts.rs)
- [crates/ui-egui/src/ribbon/common.rs](crates/ui-egui/src/ribbon/common.rs)
- [crates/ui-egui/src/ribbon/design.rs](crates/ui-egui/src/ribbon/design.rs)
- [crates/ui-egui/src/ribbon/draw.rs](crates/ui-egui/src/ribbon/draw.rs)
- [crates/ui-egui/src/ribbon/home.rs](crates/ui-egui/src/ribbon/home.rs)
- [crates/ui-egui/src/ribbon/insert.rs](crates/ui-egui/src/ribbon/insert.rs)
- [crates/ui-egui/src/ribbon/language.rs](crates/ui-egui/src/ribbon/language.rs)
- [crates/ui-egui/src/ribbon/layout.rs](crates/ui-egui/src/ribbon/layout.rs)
- [crates/ui-egui/src/ribbon/mailings.rs](crates/ui-egui/src/ribbon/mailings.rs)
- [crates/ui-egui/src/ribbon/picture.rs](crates/ui-egui/src/ribbon/picture.rs)
- [crates/ui-egui/src/ribbon/table.rs](crates/ui-egui/src/ribbon/table.rs)
- [crates/ui-egui/src/ribbon/tests.rs](crates/ui-egui/src/ribbon/tests.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [crates/ui-egui/src/updates_ui.rs](crates/ui-egui/src/updates_ui.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)
- [crates/ui-egui/src/window_geometry.rs](crates/ui-egui/src/window_geometry.rs)

</details>





## Purpose and Scope
This page documents the user interface chrome implementation within the `wordcraft-ui-egui` crate. It covers the top-level application shell, including the window title bar, Quick Access Toolbar (QAT), ribbon tab strip, ribbon groups, reusable ribbon widgets, side panes, the backstage file view, modal dialogs, rasterized preview generation, UI theming tokens, and baked-in contributor credits. Every UI action ultimately translates to a command executed against the session layer.

Sources: `crates/ui-egui/src/chrome.rs:1-25()`, `crates/ui-egui/src/ribbon.rs:1-15()`

---

## 1. Title Bar and Window Chrome
The window chrome is rendered via `crates/ui-egui/src/chrome.rs:title_bar`. It manages the top window boundary, supporting integrated window dragging on platforms like macOS (`crates/ui-egui/src/chrome.rs:28-37()`), an AutoSave toggle switch (`crates/ui-egui/src/chrome.rs:46-66()`), Quick Access Toolbar buttons (`crates/ui-egui/src/chrome.rs:68-73()`), author initials indicator (`crates/ui-egui/src/chrome.rs:77-81()`), Discord community link (`crates/ui-egui/src/chrome.rs:83-107()`), and the "Tell me" command/help search bar (`crates/ui-egui/src/chrome.rs:109-122()`).

```mermaid
graph TD
    TitleBar["crates/ui-egui/src/chrome.rs:title_bar"] --> Drag["Window Drag / Resize"]
    TitleBar --> AutoSave["AutoSave Toggle"]
    TitleBar --> QAT["Quick Access Toolbar (crates/ui-egui/src/chrome.rs:qat_button)"]
    TitleBar --> Author["Author / Account Badge"]
    TitleBar --> Search["Search / Tell Me Box"]
    QAT --> RunCmd["WordApp::run"]
```
Sources: `crates/ui-egui/src/chrome.rs:25-129()`

---

## 2. Ribbon Tabs, Groups, and Widgets
The ribbon (`crates/ui-egui/src/ribbon.rs`) provides the primary tool command interface. It parses standard tabs (`File`, `Home`, `Insert`, `Draw`, `Design`, `Layout`, `References`, `Mailings`, `Review`, `View`, `Help`) as well as contextual table tabs (`Table Design`, `Table Layout`) when selection enters a table cell (`crates/ui-egui/src/ribbon.rs:12-29()`).

The command widgets (`crates/ui-egui/src/widgets.rs`) translate user interactions into command dispatches:
- `big`: Large 32px icon buttons with multi-line labels (`crates/ui-egui/src/widgets.rs:73-97()`).
- `small`: Compact 16px icon buttons with optional labels and toggle states (`crates/ui-egui/src/widgets.rs:100-118()`).
- `split`: Dual-action buttons containing a direct command execution target and a dropdown menu trigger (`crates/ui-egui/src/widgets.rs:121-152()`).
- `menu_button`: Ribbon menu containers (`crates/ui-egui/src/widgets.rs:155-169()`).

```mermaid
graph TD
    Ribbon["crates/ui-egui/src/ribbon.rs:show"] --> TabStrip["Tab Strip Selection"]
    TabStrip --> StandardTabs["Standard Tabs: Home, Insert, etc."]
    TabStrip --> ContextualTabs["Contextual Tabs: Table Design/Layout"]
    StandardTabs --> Widgets["crates/ui-egui/src/widgets.rs"]
    ContextualTabs --> Widgets
    Widgets --> Big["widgets::big"]
    Widgets --> Small["widgets::small"]
    Widgets --> Split["widgets::split"]
    Big --> AppRun["WordApp::run(id, params)"]
    Small --> AppRun
    Split --> AppRun
```
Sources: `crates/ui-egui/src/ribbon.rs:1-121()`, `crates/ui-egui/src/widgets.rs:1-169()`

---

## 3. Side Panes
Side panes (`crates/ui-egui/src/panes.rs`) are rendered as resizable layout panels on the left or right edges of the central canvas area. 
- **Navigation Pane (`nav`)**: Supports document outline extraction based on heading styles (`outline_level`), page jump targets, and search result highlights (`crates/ui-egui/src/panes.rs:49-139()`).
- **Styles Pane (`styles`)**: Displays style sheet resolution state and style modification triggers (`crates/ui-egui/src/panes.rs:141-153()`).
- **Comments Pane (`comments`)**: Manages editorial annotations (`crates/ui-egui/src/panes.rs:26-32()`).

Sources: `crates/ui-egui/src/panes.rs:1-153()`

---

## 4. Backstage View (File Tab)
The Backstage view (`crates/ui-egui/src/backstage.rs`) occupies the full application window when the File tab is active. It is structured around a navigation sidebar (`crates/ui-egui/src/backstage.rs:23-84()`) and a content panel (`crates/ui-egui/src/backstage.rs:85-94()`) supporting views such as `home`, `new`, `open`, `info`, `save`, `saveAs`, `print`, `export`, and `options`. Template tiles (`crates/ui-egui/src/backstage.rs:102-140()`) use real engine layout and rasterization previews to render selectable document templates.

```mermaid
graph TD
    Backstage["crates/ui-egui/src/backstage.rs:show"] --> Sidebar["Left Nav: Home, New, Open, Info, Save, Print, Export, Options"]
    Backstage --> ContentArea["Central ScrollArea"]
    ContentArea --> NewPage["new_page / template_tile"]
    NewPage --> RenderPreview["wordcraft_render::render_page"]
    Sidebar --> SaveAction["file.save / save_as_dialog"]
```
Sources: `crates/ui-egui/src/backstage.rs:1-140()`

---

## 5. Dialog System
Dialogs (`crates/ui-egui/src/dialogs.rs`) encapsulate modal parameter collection for complex edits. The `Dialog` enum defines variants for typography (`Font`), paragraph rules (`Paragraph`), search/replace (`Find`), document navigation (`Goto`), table insertion (`InsertTable`), page settings (`PageSetup`), web links (`Link`), bookmarks (`Bookmark`), statistics (`WordCount`), zoom levels (`Zoom`), watermarks (`Watermark`), styles (`NewStyle`, `ModifyStyle`), command palette search (`Commands`), and attribution credits (`About`). Every dialog executes an underlying engine command upon confirmation, ensuring parity with headless agents.

```mermaid
graph TD
    DialogEnum["crates/ui-egui/src/dialogs.rs:Dialog"] --> FontDlg["Font Dialog"]
    DialogEnum --> ParaDlg["Paragraph Dialog"]
    DialogEnum --> FindDlg["Find & Replace Dialog"]
    DialogEnum --> PageDlg["Page Setup Dialog"]
    DialogEnum --> AboutDlg["About Dialog (Tabs 0-2)"]
    FontDlg --> CmdExecute["Session Command Dispatch"]
    ParaDlg --> CmdExecute
    FindDlg --> CmdExecute
    PageDlg --> CmdExecute
```
Sources: `crates/ui-egui/src/dialogs.rs:1-127()`

---

## 6. Previews, Icons, and Theming
- **Previews (`crates/ui-egui/src/previews.rs`)**: Renders micro-documents via `wordcraft_layout` and rasterizes them using `wordcraft_render` to cache UI texture handles for font families, style sets, and template tiles. Frame budgets limit concurrent rasterization overhead (`crates/ui-egui/src/previews.rs:15-118()`). The `MathAtlas` struct manages packing equation pictures into shared textures to optimize rendering performance and avoid issues with many small textures (`crates/ui-egui/src/previews.rs:32-153()`).
- **Icons (`crates/ui-egui/src/icons.rs`)**: WordCraft's icons are drawn in code using the `Pen` struct, which provides drawing primitives like lines, circles, and rectangles. Icons are designed on a 20x20 grid and support two colors: a primary line color and an accent color (`crates/ui-egui/src/icons.rs:1-93()`).
- **Theming (`crates/ui-egui/src/theme.rs`)**: Defines color tokens in `Tokens` (`light` and `dark` variants) and embeds standard user interface fonts such as Inter and JetBrains Mono (`crates/ui-egui/src/theme.rs:1-155()`). The `Appearance` enum (`crates/ui-egui/src/theme.rs:14-67()`) allows users to select between Light, Dark, or System themes, while `InterfaceSize` (`crates/ui-egui/src/theme.rs:91-130()`) controls the UI scaling factor.

```mermaid
graph TD
    Previews["crates/ui-egui/src/previews.rs:Previews"] --> Snippet["snippet_blocks()"]
    Snippet --> Layout["wordcraft_layout::layout()"]
    Layout --> Render["wordcraft_render::render_area()"]
    Render --> Texture["egui::TextureHandle"]
    Previews --> MathAtlas["crates/ui-egui/src/previews.rs:MathAtlas"]
    MathAtlas --> AtlasPage["crates/ui-egui/src/previews.rs:AtlasPage"]
    Icons["crates/ui-egui/src/icons.rs:paint"] --> Pen["crates/ui-egui/src/icons.rs:Pen"]
    Pen --> DrawingPrimitives["line(), circle(), rect(), text()"]
    Tokens["crates/ui-egui/src/theme.rs:Tokens"] --> UIComponents["UI Shell Widgets & Panes"]
    Appearance["crates/ui-egui/src/theme.rs:Appearance"] --> ThemeSelection["Light/Dark/System"]
    InterfaceSize["crates/ui-egui/src/theme.rs:InterfaceSize"] --> UIScaling["Zoom Factor"]
```
Sources: `crates/ui-egui/src/previews.rs:1-166()`, `crates/ui-egui/src/theme.rs:1-162()`, `crates/ui-egui/src/icons.rs:1-1711()`

---

## 7. Credits and Attribution Architecture
The About window credits system (`crates/ui-egui/src/credits.rs`) processes contribution metrics compiled from `contributors/contributors.json` via a build script (`crates/ui-egui/build.rs`). It supports sorting contributors by PR count, commit volume, line deltas, and commit dates, alongside AI model citations.

```mermaid
graph TD
    JSON["contributors/contributors.json"] --> BuildRs["crates/ui-egui/build.rs"]
    BuildRs --> CreditsRs["OUT_DIR/credits.rs"]
    CreditsRs --> CreditsStruct["crates/ui-egui/src/credits.rs:Contributor / Model"]
    CreditsStruct --> AboutDlg["Dialog::About UI View"]
```
Sources: `crates/ui-egui/src/credits.rs:1-400()`, `docs/contributors.md:1-56()`

---

## 8. File Browser
The file browser (`crates/ui-egui/src/file_browser.rs`) provides a native-like interface for opening and saving documents. It handles file system interactions, including listing directories and files, and managing file paths. This component is crucial for document persistence and user interaction with the file system.

Sources: `crates/ui-egui/src/file_browser.rs`

---

## 9. Updates UI
The updates UI (`crates/ui-egui/src/updates_ui.rs`) manages software updates. It includes functionality for checking for new versions, displaying update results, and prompting the user for actions like installing updates or restarting the application. This system runs in the background and can also be triggered manually. On non-WASM targets, it uses the `craft_update` crate for update logic.

```mermaid
graph TD
    WordApp["crates/ui-egui/src/WordApp"] --> UpdatesRuntime["crates/ui-egui/src/updates_ui.rs:Runtime"]
    UpdatesRuntime --> Updater["craft_update::updater::Updater"]
    UpdatesRuntime --> CheckResultDialog["craft_update::dialog::CheckResultDialog"]
    Updater -- "check_now(ctx)" --> UpdateCheck["Check for new version"]
    Updater -- "check_at_start(ctx)" --> StartupCheck["Background check on startup"]
    CheckResultDialog -- "show(ctx, status)" --> UpdatePrompt["Display update status/actions"]
    UpdatePrompt -- "Action::OpenUrl" --> Browser["Open URL"]
    UpdatePrompt -- "Action::Close" --> AppClose["Close Application"]
    UpdatesRuntime -- "manual_window_open" --> ManualWindow["Manual Updates Window"]
    ManualWindow -- "status_message (WASM)" --> WebStatus["Display status on Web"]
```
Sources: `crates/ui-egui/src/updates_ui.rs:1-135()`

---

## 10. Keytips
Keytips (`crates/ui-egui/src/keytips.rs`) provide keyboard-driven navigation and command execution, similar to Microsoft Office. Pressing the `Alt` key activates keytips, displaying letter badges over ribbon tabs and then over commands within a selected tab. Numbered badges are used for the Quick Access Toolbar. Keytips also support legacy menu key sequences.

```mermaid
graph TD
    InputEvent["Keyboard Input (Alt, F10)"] --> KeytipPhase["crates/ui-egui/src/keytips.rs:Phase"]
    KeytipPhase -- "Phase::Tabs" --> TabBadges["Display letter badges on tabs"]
    KeytipPhase -- "Phase::Commands" --> CommandBadges["Display letter/number badges on commands"]
    KeytipPhase -- "Phase::Legacy" --> LegacyHint["Display hint for legacy sequences"]
    KeytipPhase -- "Phase::Backstage" --> BackstageBadges["Display badges in Backstage"]
    TabBadges --> TabLetter["crates/ui-egui/src/keytips.rs:tab_letter"]
    CommandBadges --> Target["crates/ui-egui/src/keytips.rs:Target"]
    Target -- "run(app)" --> CommandDispatch["WordApp::run(id, params)"]
    LegacyHint --> LegacyKey["crates/ui-egui/src/keytips.rs:legacy_key"]
    LegacyKey --> CommandDispatch
```
Sources: `crates/ui-egui/src/keytips.rs:1-185()`

---

## 11. Mini Toolbar
The mini toolbar (`crates/ui-egui/src/mini_toolbar.rs`) is a floating, translucent bar that appears over a non-collapsed text selection, offering frequently used formatting controls. Its behavior mirrors Word's, including its trigger (selection, not caret), positioning (above, clamped to viewport, flipping below if needed), and dismissal rules. It is hidden when modal dialogs, the Backstage, or keytips are active.

```mermaid
graph TD
    SelectionChange["Text Selection"] --> VisibleAnchor["crates/ui-egui/src/mini_toolbar.rs:visible_anchor"]
    VisibleAnchor -- "Some(Rect)" --> AnchorRect["crates/ui-egui/src/mini_toolbar.rs:anchor_rect"]
    AnchorRect -- "Some(Rect)" --> ShowMiniToolbar["Render Mini Toolbar"]
    ShowMiniToolbar --> FormattingControls["Font, Size, Bold, Italic, Underline, Alignment"]
    WordApp["crates/ui-egui/src/WordApp"] --> VisibleCheck["crates/ui-egui/src/mini_toolbar.rs:visible"]
    VisibleCheck -- "false" --> HideMiniToolbar["Hide Mini Toolbar"]
    VisibleCheck -- "true" --> ShowMiniToolbar
    FormattingControls --> CommandDispatch["WordApp::run(id, params)"]
```
Sources: `crates/ui-egui/src/mini_toolbar.rs:1-142()`

---

## 12. Font Management
The `FontDb` (`crates/fonts/src/fontdb.rs`) is a process-wide font database that manages bundled, user-added, and system fonts. It handles font loading, caching of glyph outlines, and fallback mechanisms for characters not covered by the primary font. User fonts can be added at runtime and are stored persistently (`crates/fonts/src/fontdb/user.rs`). The `word` module (`crates/fonts/src/word.rs`) provides word-processor specific font resolution, including metric-compatible substitutes for common proprietary fonts and Word-style line metrics.

```mermaid
graph TD
    FontDb["crates/fonts/src/fontdb.rs:FontDb"] --> BundledFonts["BUNDLED"]
    FontDb --> UserFonts["crates/fonts/src/fontdb/user.rs:UserFonts"]
    FontDb --> SystemFonts["System Font Catalog"]
    FontDb --> FallbackCache["FallbackCache"]
    UserFonts -- "add_font(bytes)" --> DecodeFontFile["crates/fonts/src/fontdb/user.rs:decode_font_file"]
    DecodeFontFile -- "Ok(bytes)" --> MakeFace["crates/fonts/src/fontdb.rs:make_face"]
    MakeFace --> AddFace["Add to FontDb::faces"]
    FontDb --> WordResolution["crates/fonts/src/word.rs:Resolved"]
    WordResolution --> Substitutes["crates/fonts/src/word.rs:substitutes"]
    WordResolution --> SynthBoldItalic["Synthesize Bold/Italic"]
```
Sources: `crates/fonts/src/fontdb.rs:1-142()`, `crates/fonts/src/fontdb/user.rs:1-168()`, `crates/fonts/src/word.rs:1-120()`, `crates/fonts/src/lib.rs:1-168()`

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [README.md](README.md)
- [apps/wordcraft-cli/src/main.rs](apps/wordcraft-cli/src/main.rs)
- [contributors/people.toml](contributors/people.toml)
- [crates/engine/src/cmd/packs.rs](crates/engine/src/cmd/packs.rs)
- [crates/engine/src/packs.rs](crates/engine/src/packs.rs)
- [crates/engine/src/packs/store.rs](crates/engine/src/packs/store.rs)
- [crates/ui-egui/examples/ui_shot.rs](crates/ui-egui/examples/ui_shot.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/i18n/audit.rs](crates/ui-egui/src/i18n/audit.rs)
- [crates/ui-egui/src/i18n/tests.rs](crates/ui-egui/src/i18n/tests.rs)
- [crates/ui-egui/src/language_packs.rs](crates/ui-egui/src/language_packs.rs)
- [crates/ui-egui/src/options.rs](crates/ui-egui/src/options.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/localization-parity.md](docs/localization-parity.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/spelling-dictionaries.md](docs/spelling-dictionaries.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose and Scope

Internationalization (i18n) within the `wordcraft-ui-egui` frontend provides localized user interface text without modifying core document models, control channels, CLI interfaces, or agent protocols [crates/ui-egui/src/i18n/mod.rs:1-5](). Command identifiers, document text, file names, the control channel, and the MCP server strictly process English lookup keys, ensuring automated scripts and AI agents remain unaffected [crates/ui-egui/src/i18n/mod.rs:3-5](). The i18n infrastructure uses Tab-Separated Value (TSV) catalogs, thread-local language context, dynamic fallback mechanisms, and operating system locale detection [crates/ui-egui/src/i18n/mod.rs:1-168, crates/ui-egui/src/i18n/tests.rs:1-75]().

Sources: `[crates/ui-egui/src/i18n/mod.rs:1-168]`, `[crates/ui-egui/src/i18n/tests.rs:1-75]`

---

## Translation Catalog and TSV Tables

Interface catalogs are stored as plain TSV files (e.g., `zh-hans.tsv`, `zh-hant.tsv`, `ja.tsv`) embedded via `include_str!` into the binary [crates/ui-egui/src/i18n/mod.rs:53-56](). Each entry consists of three columns separated by a single tab: an optional context, the exact English source string, and the target language translation [crates/ui-egui/src/i18n/zh-hans.tsv:1-6]().

WordCraft enforces clean-room translation rules: all translations must be derived from the plain contextual meaning of the English UI labels within general computing vocabulary, prohibiting consultation or copying of Microsoft Word or other third-party product localizations [crates/ui-egui/src/i18n/mod.rs:14-16, crates/ui-egui/src/i18n/zh-hans.tsv:9-11](). Technical product, format, and technology names (such as WordCraft, PDF, Markdown, MCP) remain unlocalized in Latin script [crates/ui-egui/src/i18n/zh-hans.tsv:12]().

```mermaid
graph TD
    A["EnglishSourceCode"] -->|"String Literal Key"| B["Catalog::parse"]
    C["locales/<locale>/wordcraft.tsv"] -->|"include_str!"| B
    C["locales/<locale>/common.tsv"] -->|"include_str!"| B
    B -->|"Parsed Entries"| D["OnceLock<Catalog>"]
    D -->|"LangInfo::catalog"| E["Lookup API (t!, tr, fmt)"]
```
*Figure 1: Natural Language Space to Code Entity Space translation loading pipeline.*

Sources: `[crates/ui-egui/src/i18n/mod.rs:14-69]`, `[crates/ui-egui/src/i18n/zh-hans.tsv:1-13]`

---

## Lookup API and Runtime Resolution

The localization subsystem exposes types and functions to map English lookup keys to translated UI strings at runtime [crates/ui-egui/src/i18n/mod.rs:21-25](). The static registry `LANGUAGES` defines supported languages, mapping BCP 47 lowercase codes (e.g., `ja`, `zh-hans`) to `LangInfo` structures containing lazy-initialized `OnceLock<Catalog>` instances [crates/ui-egui/src/i18n/mod.rs:36-57]().

When a catalog is accessed, `LangInfo::catalog()` parses the TSV source via `Catalog::parse`, emitting non-fatal warnings for malformed entries so coverage can degrade gracefully to English [crates/ui-egui/src/i18n/mod.rs:60-68, crates/ui-egui/src/i18n/tests.rs:86-93]().

The primary types and helper APIs include:
* `Lang`: A lightweight copy handle representing a supported language entry [crates/ui-egui/src/i18n/mod.rs:71-73]().
* `Lang::from_code(code)`: Resolves a language handle from an exact ASCII-case-insensitive string code [crates/ui-egui/src/i18n/mod.rs:105-107]().
* `tr(lang, text)`: Translates a given English string in a specified language [crates/ui-egui/src/i18n/mod.rs:22]().
* `fmt(template, args)`: Interpolates `{name}` placeholders within translated strings, supporting translator reordering without reinterpreting raw values [crates/ui-egui/src/i18n/mod.rs:24, crates/ui-egui/src/i18n/tests.rs:78-83]().

```mermaid
graph TD
    UserPreference["User Preference (e.g., 'ja', 'auto')"] --> from_pref["Lang::from_pref(pref_code)"]
    from_pref --> Lang_from_code["Lang::from_code(code)"]
    Lang_from_code -- "Match Found" --> LangHandle["Lang Handle"]
    Lang_from_code -- "Unknown / AUTO" --> system_lang["system_lang()"]
    LangHandle --> Lang_catalog["Lang::catalog()"]
    system_lang --> Lang_catalog
    Lang_catalog --> OnceLock_Catalog["OnceLock<Catalog>"]
    OnceLock_Catalog --> Catalog_plain["Catalog::plain(key)"]
    Catalog_plain --> TranslatedString["Translated String Output"]
    system_lang -- "Fallback to English" --> TranslatedString
```
*Figure 2: Natural Language Space preference resolution to Code Entity Space catalog lookup.*

Sources: `[crates/ui-egui/src/i18n/mod.rs:28-123]`, `[crates/ui-egui/src/i18n/tests.rs:78-84]`

---

## System Language Detection and Preferences

The `language` configuration setting defaults to `auto` (`AUTO`), instructing the UI to track the operating system display language when a corresponding catalog exists, falling back to English otherwise [crates/ui-egui/src/i18n/mod.rs:7-9, 34](). Users may also explicitly select an interface language through File ▸ Options [crates/ui-egui/src/i18n/mod.rs:9](). The `ui.language` control protocol command allows programmatic setting of the interface language [docs/control-protocol.md:57]().

Locale tag resolution follows a specificity hierarchy implemented by `candidates()`:
1. Strips encoding and modifier suffixes (e.g., `.UTF-8`, `@euro`) and normalizes separators [crates/ui-egui/src/i18n/mod.rs:136]().
2. Generates fallback tag prefixes from most specific to least specific (e.g., `zh-Hant-TW` → `zh-hant-tw`, `zh-hant`, `zh`) [crates/ui-egui/src/i18n/mod.rs:140-142]().
3. Injects regional script mappings for unscripted Chinese locales (e.g., assigning `zh-CN` to `zh-hans` and `zh-TW` to `zh-hant`) [crates/ui-egui/src/i18n/mod.rs:143-147]().

`lang_from_tag()` evaluates candidate codes against registered catalogs, while `first_supported()` iterates through ordered system preferred languages to select the highest-priority match [crates/ui-egui/src/i18n/mod.rs:153-165](). `normalize_pref()` validates user input against `AUTO` or registered codes, returning `None` for unrecognized strings [crates/ui-egui/src/i18n/mod.rs:127-132]().

Sources: `[crates/ui-egui/src/i18n/mod.rs:125-168]`, `[crates/ui-egui/src/i18n/tests.rs:11-37]`, `[docs/control-protocol.md:57]`

---

## Localization Parity and Language Packs

WordCraft aims for localization parity with Microsoft Word, tracking progress in `docs/localization-parity.md` [docs/localization-parity.md:1-3](). As of the latest review, WordCraft supports 27 interface languages, with catalogs containing 2,061–2,674 entries each [docs/localization-parity.md:24-25](). A missing translation falls back to English and does not fail tests or builds [docs/localization-parity.md:26]().

Language packs provide spelling dictionaries and hyphenation patterns for languages beyond the embedded English [crates/engine/src/packs.rs:1-3](). These packs are downloaded and verified by the font store and read by `craft-proof` [crates/engine/src/packs.rs:3-4](). The process is managed through the `proof.packs`, `proof.installPack`, and `proof.removePack` commands, accessible via the UI (File › Options › Language) or agents (MCP) [crates/engine/src/packs.rs:6-7, docs/spelling-dictionaries.md:36-47]().

The `Backend` trait defines the interface for pack management, with `FontStoreBackend` implementing it for desktop applications [crates/engine/src/packs.rs:99-122, crates/engine/src/packs/store.rs:1-10](). The web version does not support language packs [docs/spelling-dictionaries.md:48]().

```mermaid
graph TD
    UserAction["User Action (e.g., 'Install' button)"] --> enable_network["Backend::enable_network()"]
    enable_network -- "Network Enabled" --> fetch_index["Backend::fetch_index()"]
    fetch_index --> PackList["List of available Packs"]
    PackList --> install_pack["Backend::install(pack)"]
    install_pack -- "Downloads & Verifies" --> packs_dir["<font store>/language-packs/"]
    packs_dir --> craft_proof["craft-proof (spelling, hyphenation)"]
    AgentCommand["Agent Command (e.g., proof.installPack)"] --> install_pack
    AgentCommand -- "Requires network_on()" --> install_pack
    WordApp["WordApp"] --> options_page["File > Options > Language"]
    options_page --> language_packs_ui["Language Packs UI"]
    language_packs_ui --> Backend_interface["Backend (Arc<dyn Backend>)"]
    Backend_interface --> index_generation["INDEX_GENERATION"]
    Backend_interface --> set_backend["set_backend()"]
    set_backend --> wordcraft_proof_set_packs_dir["wordcraft_proof::packs::set_packs_dir()"]
```
*Figure 3: Language Pack Management Flow.*

Sources: `[docs/localization-parity.md:1-39]`, `[crates/engine/src/packs.rs:1-167]`, `[docs/spelling-dictionaries.md:1-98]`, `[crates/engine/src/cmd/packs.rs:1-10]`, `[crates/ui-egui/src/language_packs.rs:1-10]`, `[crates/ui-egui/src/options.rs:1-165]`

---

## Testing and Catalog Integrity

Comprehensive test suites in `crates/ui-egui/src/i18n/tests.rs` validate locale mapping, preference fallback, thread-local language settings, placeholder parity, and command completeness [crates/ui-egui/src/i18n/tests.rs:1-149]().

Key validation rules enforced by test suites include:
* **Catalog Parsing Robustness**: `malformed_catalog_lines_are_skipped_not_fatal()` verifies that malformed TSV lines or missing tabs generate non-fatal errors while preserving valid entries [crates/ui-egui/src/i18n/tests.rs:86-93]().
* **Placeholder Integrity**: `bundled_catalogs_are_well_formed()` asserts that all translation entries retain identical `{name}` placeholders compared to their English source strings and forbids literal three-dot ellipsis sequences (`...`) in favor of unicode ellipsis (`…`) [crates/ui-egui/src/i18n/tests.rs:97-111]().
* **Command Translation Coverage**: `every_tab_and_command_is_translated()` ensures every ribbon tab, table design/layout label, and registered command description has a valid translation across all bundled non-English languages, preventing fallback to English in menus or command search dialogs [crates/ui-egui/src/i18n/tests.rs:115-133]().
* **UI Command Persistence**: `the_language_setting_is_a_ui_command_and_persists()` exercises executing the `ui.language` command, verifying state mutation, JSON response formatting, and serialization persistence via `UiState` [crates/ui-egui/src/i18n/tests.rs:135-149]().

The `cargo xtask i18n-report` command, part of `cargo xtask ci`, generates a report listing missing interface strings per language, ensuring comprehensive coverage [docs/localization-parity.md:27-29]().

Sources: `[crates/ui-egui/src/i18n/tests.rs:1-149]`, `[docs/localization-parity.md:27-29]`, `[xtask/src/main.rs:1-10]`

---

# Page: Automation Interfaces

# Automation Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [README.md](README.md)
- [apps/wordcraft-cli/tests/documents.rs](apps/wordcraft-cli/tests/documents.rs)
- [contributors/people.toml](contributors/people.toml)
- [crates/mcp/src/backend.rs](crates/mcp/src/backend.rs)
- [crates/mcp/src/lib.rs](crates/mcp/src/lib.rs)
- [crates/mcp/src/server.rs](crates/mcp/src/server.rs)
- [crates/mcp/src/tests.rs](crates/mcp/src/tests.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/i18n/audit.rs](crates/ui-egui/src/i18n/audit.rs)
- [crates/ui-egui/src/i18n/tests.rs](crates/ui-egui/src/i18n/tests.rs)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



## Purpose and Scope
This page provides a high-level overview of WordCraft's headless and agent-facing entrypoints, designed for automation, scripting, and AI agent integration. WordCraft exposes its complete command catalog through multiple non-interactive interfaces, enabling remote control, headless file conversion, Model Context Protocol (MCP) server integration, and in-browser execution via WebAssembly.

For deep technical details, refer to the respective child pages:
- [Control Protocol and Control Server](#7.1)
- [CLI and MCP Server](#7.2)
- [Web (WASM) Application](#7.3)

---

## 7.1 Control Protocol and Control Server
The control server operates as a loopback JSON-lines TCP server, accepting one request per line and returning one reply per line [docs/control-protocol.md:8-11]. This mechanism allows external processes and test harnesses to drive the application state, inject synthetic `egui` events, capture screenshots, and query feature parity [crates/ui-egui/src/control.rs:4-15]. The server listens on `127.0.0.1` only and requires a control key for authorization, which is written to a file in the settings directory upon startup [docs/control-protocol.md:3-4, 19-22].

```mermaid
graph TD
    Client["AI Agent / Test Harness"] -->|"JSON-Lines TCP (127.0.0.1:port)"| TcpListener["TcpListener (control_server.rs)"]
    TcpListener -->|"Authenticated Request (control_key)"| ControlRequest["ControlRequest (control.rs)"]
    ControlRequest -->|Method: "engine.execute"| EngineExecute["WordApp::run (engine.execute)"]
    ControlRequest -->|Method: "ui.click"| UiClick["WordApp::ui (egui events)"]
    ControlRequest -->|Method: "ui.screenshot"| UiScreenshot["screenshots::save_screenshot"]
    EngineExecute --> Session["wordcraft_engine::Session"]
    UiClick --> EguiContext["egui::Context"]
    UiScreenshot --> EguiContext
    Session --> Document["wordcraft_doc::Document"]

    subclass[Code Entity Space]
    class TcpListener,ControlRequest,EngineExecute,UiClick,UiScreenshot,Session,Document,EguiContext internal-code
```
*Diagram 1: Control Server Request Flow from TCP stream ingestion to `egui` context repaint.*

For details, see [Control Protocol and Control Server](#7.1).

Sources:
- [docs/control-protocol.md:3-22]()
- [crates/ui-egui/src/control.rs:4-15]()

---

## 7.2 CLI and MCP Server
WordCraft packages headless automation tools including `wordcraft-cli` and `wordcraft-mcp`. The `wordcraft-cli` provides subcommands for document conversion, text extraction, structural inspection, and rendering [crates/mcp/src/tools.rs:133-135] [crates/mcp/src/tools.rs:139-144]. The `wordcraft-mcp` server implements the Model Context Protocol (MCP), a JSON-RPC 2.0 interface over standard I/O, allowing AI agents to interact with WordCraft's functionality [crates/mcp/src/server.rs:1-3]. It supports two backends: `Headless` for in-process sessions without a UI, and `Remote` for connecting to a running WordCraft app via its control channel [crates/mcp/src/lib.rs:8-10]. This enables agents to perform actions like typing text, executing commands, inspecting document structure, and rendering pages [crates/mcp/src/tools.rs:76-80] [crates/mcp/src/tools.rs:115-120] [crates/mcp/src/tools.rs:133-135].

```mermaid
graph TD
    Agent["LLM Agent"] -->|"JSON-RPC (stdin/stdout)"| MCP_Server["mcp::Server"]
    User["User / Script"] -->|"wordcraft-cli subcommands"| CLI_App["apps/wordcraft-cli"]

    MCP_Server -->|Backend: "Headless"| Headless_Backend["mcp::Headless"]
    MCP_Server -->|Backend: "Remote"| Remote_Backend["mcp::backend::Remote"]

    Headless_Backend --> Session["wordcraft_engine::Session"]
    Remote_Backend --> ControlProtocol["Control Protocol (TCP)"]

    CLI_App -->|Subcommand: "convert"| Formats["wordcraft-formats"]
    CLI_App -->|Subcommand: "inspect"| Session
    CLI_App -->|Subcommand: "render"| Session

    Session --> Document["wordcraft_doc::Document"]

    subclass[Code Entity Space]
    class MCP_Server,Headless_Backend,Remote_Backend,Session,CLI_App,Formats,Document,ControlProtocol internal-code
```
*Diagram 2: Agent and User CLI Entrypoints mapped to the shared document engine.*

For details, see [CLI and MCP Server](#7.2).

Sources:
- [crates/mcp/src/server.rs:1-3]()
- [crates/mcp/src/lib.rs:8-10]()
- [crates/mcp/src/tools.rs:76-80]()
- [crates/mcp/src/tools.rs:115-120]()
- [crates/mcp/src/tools.rs:133-135]()
- [crates/mcp/src/tools.rs:139-144]()

---

## 7.3 Web (WASM) Application
The web build compiles core layout and engine crates into WebAssembly via Trunk, targeting browser environments without requiring server-side rendering [README.md:23]. The `apps/wordcraft-web/src/web.rs` module provides platform services that bridge browser APIs (such as local storage, file pickers, and clipboard access) with the shared `egui` rendering frontend. This ensures feature parity between native desktop instances and browser-based deployments, allowing WordCraft to run natively in the browser [README.md:29].

For details, see [Web (WASM) Application](#7.3).

Sources:
- [README.md:23]()
- [README.md:29]()

---

# Page: Control Protocol and Control Server

# Control Protocol and Control Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [README.md](README.md)
- [apps/wordcraft/src/control_server.rs](apps/wordcraft/src/control_server.rs)
- [apps/wordcraft/src/logging.rs](apps/wordcraft/src/logging.rs)
- [apps/wordcraft/src/logging/tests.rs](apps/wordcraft/src/logging/tests.rs)
- [contributors/people.toml](contributors/people.toml)
- [crates/docbin/src/metadata.rs](crates/docbin/src/metadata.rs)
- [crates/docbin/src/tests/metadata.rs](crates/docbin/src/tests/metadata.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/i18n/audit.rs](crates/ui-egui/src/i18n/audit.rs)
- [crates/ui-egui/src/i18n/tests.rs](crates/ui-egui/src/i18n/tests.rs)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



## Purpose and Scope

The control protocol and control server provide a headless, programmatic communication channel into a running instance of WordCraft. This mechanism enables automated testing, AI agent integration via Model Context Protocol (MCP) wrappers, and remote control workflows. The control server runs as a loopback TCP listener on `127.0.0.1`, reading and writing JSON-lines messages where each line represents a standalone request or response object.

Sources: `apps/wordcraft/src/logging.rs:1-10]()`, `apps/wordcraft/src/control_server.rs:1-3]()`, `docs/control-protocol.md:1-12]()`

---

## Control Server Architecture and Data Flow

When the desktop application is launched with the `--control <port>` argument or via the `WORDCRAFT_CONTROL_PORT` environment variable, `control_server::start` [apps/wordcraft/src/control_server.rs:39-75]() binds a `TcpListener` to `127.0.0.1` and spawns a background thread. Incoming TCP streams spawn individual worker threads that parse incoming newline-delimited JSON strings, wrap them into `ControlRequest` structs, and send them across a multi-producer single-consumer (`mpsc`) channel to the main egui UI thread.

```mermaid
graph TD
    subgraph "External Client"
        Client["Client / MCP Server"]
    end

    subgraph "Control Server Thread"
        TcpListener["TcpListener::bind (127.0.0.1:port)\napps/wordcraft/src/control_server.rs:40"]
        TcpStream["TcpStream / serve()\napps/wordcraft/src/control_server.rs:112"]
        KeyFile["KeyFile (control-key.<instance>)\napps/wordcraft/src/control_server.rs:25"]
    end

    subgraph "Main egui Thread"
        MpscRx["mpsc::Receiver<ControlRequest>\napps/wordcraft/src/control_server.rs:107"]
        WordApp["WordApp::logic()\ncrates/ui-egui/src/i18n/audit.rs:52"]
        ControlHandle["control::handle()\ncrates/ui-egui/src/control.rs:34"]
    end

    Client -->|"JSON-lines TCP"| TcpStream
    TcpListener -- "Accepts connections" --> TcpStream
    TcpStream -- "Reads JSON-lines" --> TcpStream
    TcpStream -- "Sends ControlRequest" --> MpscRx
    MpscRx -- "Received by WordApp" --> WordApp
    WordApp -- "Dispatches to handler" --> ControlHandle
    ControlHandle -- "Sends JSON reply" --> TcpStream
    TcpStream -- "Writes JSON-lines Reply" --> Client
    TcpListener -- "Writes key to" --> KeyFile
    Client -- "Reads key from" --> KeyFile

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
The `KeyFile` [apps/wordcraft/src/control_server.rs:25-34]() is crucial for authentication. A random key is generated by `random_key` [apps/wordcraft/src/control_server.rs:78-82]() and written to a file in the settings directory. This key is then used by clients to authenticate their requests. The `keys_match` [apps/wordcraft/src/control_server.rs:101-104]() function performs a constant-time comparison to prevent timing attacks.

Sources: `apps/wordcraft/src/control_server.rs:1-11]()`, `apps/wordcraft/src/control_server.rs:25-34]()`, `apps/wordcraft/src/control_server.rs:39-75]()`, `apps/wordcraft/src/control_server.rs:78-82]()`, `apps/wordcraft/src/control_server.rs:101-104]()`, `apps/wordcraft/src/control_server.rs:106-115]()`, `crates/ui-egui/src/control.rs:42-46]()`, `crates/ui-egui/src/i18n/audit.rs:52-53]()`

---

## Request Methods and Execution

Requests received by the control server follow a JSON schema specifying an `id`, a `method`, and optional `params`. The method dispatcher maps these names to engine commands, structural inspections, or UI state queries.

### Supported Method Categories

| Method Category | Target Methods | Description |
| :--- | :--- | :--- |
| **Engine Execution** | `engine.execute`, `command`, `*` (arbitrary command id) | Executes any registered command (engine or `ui.*`) with parameters. |
| **Command Discovery** | `engine.commands` | Enumerates every command ID, label, location, shortcut, and enablement state. |
| **Inspection** | `document.inspect`, `ui.inspect` | Inspects internal document blocks, stories, sections, UI preferences, view state, and performance metrics. |
| **Pointer Injection** | `ui.click`, `ui.clickText`, `ui.move`, `ui.drag` | Simulates mouse and pointer input at screen coordinates or relative page coordinates. |
| **Keyboard Injection** | `ui.key`, `ui.text` | Feeds virtual key presses and text input streams through the egui event queue. |
| **Capture & Output** | `ui.screenshot`, `ui.render` | Generates window-level or page-level PNG outputs. |
| **Parity & Status** | `ui.parity` | Reports feature-catalog completion parity metrics. |

```mermaid
graph TD
    subgraph "Request Routing Space"
        Req["ControlRequest\ncrates/ui-egui/src/control.rs:42"] --> MatchMethod{Method Match?}
    end

    MatchMethod -- "engine.execute" --> Exec["WordApp::run()\ncrates/ui-egui/src/i18n/tests.rs:146"]
    MatchMethod -- "engine.commands" --> Cmds["Session::registry\ndocs/control-protocol.md:58"]
    MatchMethod -- "document.inspect" --> DocInsp["Session::run(document.inspect)\ndocs/control-protocol.md:59"]
    MatchMethod -- "ui.inspect" --> UIInsp["control::inspect()\ncrates/ui-egui/src/control.rs:34"]
    MatchMethod -- "ui.parity" --> Parity["catalog::parity()\ndocs/control-protocol.md:175"]
    MatchMethod -- "ui.click / ui.move / ui.drag" --> Pointer["click_events()\ncrates/ui-egui/src/control.rs:82"]
    MatchMethod -- "ui.key / ui.text" --> Keyboard["egui::Event Injection\ncrates/ui-egui/src/control.rs:11"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: `crates/ui-egui/src/control.rs:42-46]()`, `crates/ui-egui/src/control.rs:82-156]()`, `crates/ui-egui/src/i18n/tests.rs:146-146]()`, `docs/control-protocol.md:14-63]()`

---

## Synthetic egui Events and Pointer Injection

To drive the user interface programmatically without opening physical hardware input channels, the control protocol injects synthetic events directly into the `WordApp` instance's event buffer (`WordApp::synthetic`).

When methods like `ui.click`, `ui.clickText`, `ui.move`, or `ui.drag` are handled, `click_events` [crates/ui-egui/src/control.rs:82-156]() constructs `egui::Event::PointerMoved` and `egui::Event::PointerButton` elements.

```rust
fn click_events(app: &mut WordApp, pos: egui::Pos2, button: egui::PointerButton, count: u64, m: egui::Modifiers) {
    app.synthetic.push(egui::Event::PointerMoved(pos));
    for _ in 0..count.clamp(1, 3) {
        app.synthetic.push(egui::Event::PointerButton { pos, button, pressed: true, modifiers: m });
        app.synthetic.push(egui::Event::PointerButton { pos, button, pressed: false, modifiers: m });
    }
}
```
[crates/ui-egui/src/control.rs:82-88]()

Similarly, coordinate translation handles relative page positions via `ui.clickText`, converting page-local coordinates to absolute window coordinates before generating pointer events.

Sources: `crates/ui-egui/src/control.rs:82-156]()`, `crates/ui-egui/src/i18n/audit.rs:69-71]()`

---

## Screenshots and Rasterization

The control protocol supports visual validation and headless testing through capture commands:
- `ui.screenshot`: Captures the current window state as a PNG.
- `ui.render`: Renders a specific document page via the underlying rendering engine (`wordcraft-render`) at a specified scale and writes it to disk or returns it as an outcome.

These operations are managed via the `Outcome::Screenshot` return variant in `control.rs` [crates/ui-egui/src/control.rs:34]() (specifically `screenshots::save_screenshot` [crates/ui-egui/src/control.rs:35]()), allowing automated integration pipelines to verify layout and typographic exactness. The `CaptureGeometry` [crates/ui-egui/src/control.rs:78-78]() struct and associated functions in `screenshots.rs` [crates/ui-egui/src/control.rs:30]() manage the details of image capture, including size validation and memory budgeting.

Sources: `crates/ui-egui/src/control.rs:30-35]()`, `crates/ui-egui/src/control.rs:78-78]()`, `docs/control-protocol.md:27-28]()`

---

## Parity Reporting

The `ui.parity` control method evaluates the completion status of WordCraft's feature command catalog against a baseline feature set. By querying `wordcraft_engine::catalog::parity`, the control server returns structured metrics regarding implemented ribbon commands, dialog handlers, and editing features.

```rust
"ui.parity" => ok(wordcraft_engine::catalog::parity(&app.session.registry))
```
[docs/control-protocol.md:175]()

This endpoint serves automated dashboards and contributor tooling to track clean-room implementation progress against Microsoft Word specifications.

Sources: `docs/control-protocol.md:175]()`

---

# Page: CLI and MCP Server

# CLI and MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/wordcraft-cli/src/automation_args.rs](apps/wordcraft-cli/src/automation_args.rs)
- [apps/wordcraft-cli/src/main.rs](apps/wordcraft-cli/src/main.rs)
- [apps/wordcraft-cli/tests/documents.rs](apps/wordcraft-cli/tests/documents.rs)
- [crates/engine/src/cmd/packs.rs](crates/engine/src/cmd/packs.rs)
- [crates/engine/src/file_access.rs](crates/engine/src/file_access.rs)
- [crates/engine/src/packs.rs](crates/engine/src/packs.rs)
- [crates/engine/src/packs/store.rs](crates/engine/src/packs/store.rs)
- [crates/mcp/src/backend.rs](crates/mcp/src/backend.rs)
- [crates/mcp/src/lib.rs](crates/mcp/src/lib.rs)
- [crates/mcp/src/server.rs](crates/mcp/src/server.rs)
- [crates/mcp/src/tests.rs](crates/mcp/src/tests.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)
- [crates/mcp/tests/automation_roots.rs](crates/mcp/tests/automation_roots.rs)
- [crates/ui-egui/examples/ui_shot.rs](crates/ui-egui/examples/ui_shot.rs)
- [crates/ui-egui/src/language_packs.rs](crates/ui-egui/src/language_packs.rs)
- [crates/ui-egui/src/options.rs](crates/ui-egui/src/options.rs)
- [docs/localization-parity.md](docs/localization-parity.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/spelling-dictionaries.md](docs/spelling-dictionaries.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose and Scope
This page details the implementation of WordCraft's headless and agent-facing automation interfaces: the `wordcraft-cli` command-line utility and the `wordcraft-mcp` Model Context Protocol (MCP) server. These components enable batch file conversions, programmatic document inspection, headless command execution, and real-time AI agent integration either through an in-process headless session or via TCP loopback bridging to a running desktop application instance.

Sources: `[apps/wordcraft-cli/src/main.rs:1-24]()`, `[crates/mcp/src/lib.rs:1-5]()`

---

## 1. CLI Subcommands and Implementation (`wordcraft-cli`)

The `wordcraft-cli` binary serves as the primary entry point for command-line operations, scripting, and headless diagnostics. It interacts directly with `wordcraft_engine::Session` and `wordcraft_mcp`.

The available subcommands defined in `USAGE` (`[apps/wordcraft-cli/src/main.rs:17-70]()`) include:
- `convert <in> <out>`: Converts documents between supported formats (docx, doc [read], pdf, odt, rtf, html, md, tex, txt, json, png, xml).
- `info <file>`: Outputs document metadata (pages, words, paragraphs, properties) as JSON.
- `text <file>`: Extracts plain text from the document body story.
- `inspect <file>`: Serializes internal document structure as JSON.
- `render <file> <out.png>`: Renders a specified page to a PNG image using configurable scaling.
- `run`: Executes arbitrary command IDs with JSON parameters sequentially in a headless session.
- `commands`: Lists every registered command with metadata, location, and shortcuts.
- `parity`: Outputs feature-catalog parity reports in JSON or Markdown.
- `mcp`: Launches the MCP JSON-RPC 2.0 server over `stdio`.
- `zotero`: Runs Zotero-specific commands on a document, interacting with a running Zotero instance.

### Command Parsing and Execution Flow

```mermaid
graph TD
  A["CLI Entry Point main"] --> B["Match subcommand arg"]
  B -->|"convert"| C["open path"]
  B -->|"text"| D["Session doc plain_text"]
  B -->|"run"| E["Session new with template"]
  E --> F["Loop --cmd and dispatch Session run"]
  F --> G["Optional --save / exportPng"]
  B -->|"mcp"| H["Initialize wordcraft_mcp Server"]
  B -->|"zotero"| J["Zotero Bridge (see 7.2.1)"]

  subgraph CodeEntitySpace
    C
    D
    E
    F
    G
    H
    J
  end
```
*Figure 1: CLI execution architecture bridging natural language subcommands to `wordcraft-cli` and `wordcraft-engine` code entities.*

Sources: `[apps/wordcraft-cli/src/main.rs:1-112]()`, `[apps/wordcraft-cli/src/main.rs:73-74]()`

---

## 2. Model Context Protocol (MCP) Server and Tools (`wordcraft-mcp`)

The `wordcraft-mcp` crate implements the Model Context Protocol over JSON-RPC 2.0 via standard input/output. It exposes WordCraft's entire command catalog and inspection pipelines as structured tools that AI agents can invoke.

### Tool Result Structures

Results returned by tools are encapsulated in `ToolResult`, which supports text snippets, JSON payloads, error statuses, and base64-encoded PNG images (`[crates/mcp/src/tools.rs:15-40]()`).

```rust
pub struct ToolResult {
    pub content: Vec<Value>,
    pub is_error: bool,
}
```

### Tool Definitions

The `tool_definitions()` function (`[crates/mcp/src/tools.rs:66-147]()`) registers tools with schemas and read-only hints (`readOnlyHint`). Key tools include:
- `list_commands`: Lists commands with optional query filters (`[crates/mcp/src/tools.rs:68-74]()`).
- `execute`: Runs a command by ID with parameters (`[crates/mcp/src/tools.rs:75-81]()`).
- `batch`: Executes an array of commands sequentially (`[crates/mcp/src/tools.rs:82-91]()`).
- `new_document` / `open_document` / `save_document`: Document lifecycle management (`[crates/mcp/src/tools.rs:92-112]()`).
- `type_text` / `select_text` / `get_text`: Document editing and content extraction (`[crates/mcp/src/tools.rs:113-131]()`).
- `inspect_document` / `render_page`: Layout and rendering diagnostics (`[crates/mcp/src/tools.rs:132-143]()`).
- `list_documents`: Lists currently open documents (`[crates/mcp/src/tools.rs:144-147]()`).

### MCP Server and Backend Integration

```mermaid
graph TD
  A["AI Agent Stdio JSON-RPC"] --> B["wordcraft_mcp::Server"]
  B --> C["crates/mcp/src/tools.rs call_tool"]
  C --> D{"Backend Trait implementation"}
  D -->|"Headless"| E["wordcraft_mcp::Headless Session"]
  D -->|"Remote"| F["wordcraft_mcp::Remote TcpStream"]
  F --> G["Desktop App Control Port"]

  subgraph CodeEntitySpace
    B
    C
    D
    E
    F
    G
  end
```
*Figure 2: MCP server dispatch and dual backend architecture linking `wordcraft-mcp` components.*

Sources: `[crates/mcp/src/tools.rs:1-147]()`, `[crates/mcp/src/server.rs:1-10]()`, `[crates/mcp/src/backend.rs:1-108]()`

---

## 3. Backend Abstractions: Headless vs. Remote Control

The `Backend` trait (`[crates/mcp/src/backend.rs:11-18]()`) abstracts execution targets for the MCP server:

```rust
pub trait Backend {
    fn call(&mut self, method: &str, params: Value) -> Result<Value, String>;
    fn has_ui(&self) -> bool;
    fn describe(&self) -> String;
}
```

### Headless Backend
`Headless` (`[crates/mcp/src/lib.rs:21-64]()`) maintains an in-process `Session`. It executes engine commands, inspects documents, and directly rasterizes pages using `wordcraft_render::render_page` when `ui.render` or `render.page` is invoked (`[crates/mcp/src/lib.rs:43-53]()`). UI-specific methods like `ui.screenshot` or `ui.click` return an error explaining that the desktop app must be attached (`[crates/mcp/src/lib.rs:54]()`).

### Remote Backend
`Remote` (`[crates/mcp/src/backend.rs:21-107]()`) connects to a running WordCraft desktop instance over a loopback TCP port (e.g., `127.0.0.1:7981`). It serializes method calls into JSON-lines messages (`[crates/mcp/src/backend.rs:80]()`), manages reconnection logic with timeouts (`[crates/mcp/src/backend.rs:42-55]()`), and forwards UI-bound interactions such as clicks, key presses, and window screenshots directly to the desktop event loop.

Sources: `[crates/mcp/src/backend.rs:1-108]()`, `[crates/mcp/src/lib.rs:1-64]()`

---

## 4. Automation Root Confinement for AI Agents

The `wordcraft-cli mcp` command supports `--automation-read-root` and `--automation-write-root` flags to confine the file system access of AI agents (`[apps/wordcraft-cli/src/main.rs:47-53]()`). These flags are crucial for security and preventing unintended modifications by automated processes.

```mermaid
graph TD
    A["AI Agent"] --> B["wordcraft-cli mcp"]
    B -- "Reads from" --> C["--automation-read-root DIR"]
    B -- "Writes to" --> D["--automation-write-root DIR"]
    C -- "Allowed operations" --> E["file.open, insert.picture, mailings.recipients, etc."]
    D -- "Allowed operations" --> F["file.save, file.exportPdf, font.add, proof.installPack, etc."]
    E -- "Path validation" --> G["Is path within read root?"]
    F -- "Path validation" --> H["Is path within write root?"]
    G -- "No" --> I["Error: 'automation path rejected'"]
    H -- "No" --> I
    style I fill:#fcc,stroke:#333,stroke-width:2px
```
*Figure 3: Automation Root Confinement Flow.*

### Read Root (`--automation-read-root`)
This root restricts all file read operations. Commands like `open_document`, `file.newFromTemplate`, `insert.textFromFile`, `insert.object`, `insert.picture`, `mailings.recipients`, and `review.compare` are confined to this directory (`[docs/mcp.md:67-75]()`). Even pictures referenced by an opened HTML file must reside within this root (`[docs/mcp.md:75-77]()`).

### Write Root (`--automation-write-root`)
This root restricts all file write operations. Commands such as `save_document`, `file.save`, `file.saveAs`, `file.rename`, `file.exportPdf`, `file.exportPng`, `file.printPdf`, `file.saveTemplate`, and `mailings.finish` are confined to this directory (`[docs/mcp.md:78-82]()`). Additionally, `font.add`, `font.remove`, `proof.installPack`, and `proof.removePack` are restricted if they modify folders outside the write root (`[docs/mcp.md:82-85]()`).

### Confinement Rules
- **Separation**: Read and write access are distinct. Providing only a read root means nothing can be written to disk (`[docs/mcp.md:86-87]()`).
- **Absolute Paths and Symlinks**: Paths are made absolute against the server's working directory, and symlinks are followed. A symlink leading outside a root is rejected (`[docs/mcp.md:88-92]()`).
- **Error Handling**: Rejected paths result in a tool error, allowing the agent to correct its request (`[docs/mcp.md:94-95]()`).
- **Existing Folders**: Roots must be existing folders; a missing root causes the server to error (`[docs/mcp.md:96-97]()`).
- **Headless Only**: These flags apply only to the headless MCP server. Using them with `--connect` (to a desktop app) is an error, as the desktop app itself is not confined (`[docs/mcp.md:100-102]()`).

Sources: `[apps/wordcraft-cli/src/main.rs:47-53]()`, `[docs/mcp.md:54-112]()`, `[crates/engine/src/file_access.rs:1-100]()`, `[crates/mcp/tests/automation_roots.rs:1-100]()`

---

## 5. Language Packs and Proofing for Agents

AI agents can interact with language packs for spelling and hyphenation through MCP commands. These commands are defined in `crates/engine/src/cmd/packs.rs` and exposed via the `proof.packs`, `proof.installPack`, and `proof.removePack` tools (`[crates/engine/src/cmd/packs.rs:13-23]()`).

### Language Pack Management
- `proof.packs`: Lists available and installed language packs, their sizes, licenses, and installation status (`[crates/engine/src/cmd/packs.rs:13-15]()`). It can also refresh the index of available packs (`[crates/engine/src/cmd/packs.rs:37-41]()`).
- `proof.installPack`: Downloads, verifies, and installs a specified language pack (`[crates/engine/src/cmd/packs.rs:16-19]()`).
- `proof.removePack`: Removes an installed language pack (`[crates/engine/src/cmd/packs.rs:20-23]()`).

### Backend and Consent Model
The `wordcraft_engine::packs` module handles the core logic for language packs (`[crates/engine/src/packs.rs:1-14]()`). The `Backend` trait (`[crates/engine/src/packs.rs:99-123]()`) abstracts where packs come from, with `FontStoreBackend` (`[crates/engine/src/packs/store.rs:21-32]()`) being the primary implementation for desktop and CLI.

A key aspect is the consent model: agents (CLI, MCP, control channel) can only install packs if downloading is already enabled by a human user in the desktop application (`[crates/engine/src/packs.rs:8-10]()`, `[crates/engine/src/cmd/packs.rs:3-4]()`). The `enable_network` method on the `Backend` is only callable from a user action in the UI (`[crates/engine/src/packs.rs:107-108]()`, `[crates/ui-egui/src/language_packs.rs:5-7]()`).

```mermaid
graph TD
    A["AI Agent (MCP/CLI)"] --> B["proof.installPack {locale}"]
    B --> C{"packs::backend().network_on()?"}
    C -- "No" --> D["Error: 'downloading is turned off'"]
    C -- "Yes" --> E["packs::start_install(locale)"]
    E --> F["FontStoreBackend::install()"]
    F --> G["craft_font_store::install_language_pack()"]
    G --> H["Language Pack installed"]
    style D fill:#fcc,stroke:#333,stroke-width:2px
```
*Figure 4: Language Pack Installation Flow for AI Agents.*

For details on language pack installation and available languages, see `docs/spelling-dictionaries.md` and `docs/localization-parity.md`.

Sources: `[crates/engine/src/packs.rs:1-167]()`, `[crates/engine/src/cmd/packs.rs:1-139]()`, `[crates/engine/src/packs/store.rs:1-104]()`, `[docs/mcp.md:45-47]()`, `[docs/spelling-dictionaries.md:19-47]()`, `[docs/localization-parity.md:24-39]()`, `[crates/ui-egui/src/language_packs.rs:1-173]()`

---

## 6. Zotero Citation Bridge

The `wordcraft-cli zotero` subcommand provides an interface for interacting with a running Zotero instance to manage citations and bibliographies within WordCraft documents.

For details, see [Zotero Citation Bridge](#7.2.1).

Sources: `[apps/wordcraft-cli/src/main.rs:54-58]()`

---

# Page: Zotero Citation Bridge

# Zotero Citation Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/collate.rs](crates/doc/src/collate.rs)
- [crates/doc/src/fields.rs](crates/doc/src/fields.rs)
- [crates/doc/src/locale_number.rs](crates/doc/src/locale_number.rs)
- [crates/engine/src/cmd/citations.rs](crates/engine/src/cmd/citations.rs)
- [crates/engine/src/cmd/index.rs](crates/engine/src/cmd/index.rs)
- [crates/zotero/src/bridge.rs](crates/zotero/src/bridge.rs)
- [crates/zotero/src/client.rs](crates/zotero/src/client.rs)
- [crates/zotero/src/fields.rs](crates/zotero/src/fields.rs)
- [crates/zotero/src/lib.rs](crates/zotero/src/lib.rs)
- [crates/zotero/src/peer.rs](crates/zotero/src/peer.rs)
- [crates/zotero/src/rich.rs](crates/zotero/src/rich.rs)
- [crates/zotero/src/tests.rs](crates/zotero/src/tests.rs)
- [crates/zotero/src/tests/limits.rs](crates/zotero/src/tests/limits.rs)
- [docs/zotero.md](docs/zotero.md)

</details>



This page details the integration of WordCraft with Zotero, focusing on the `wordcraft-zotero` crate. It covers the peer-to-peer protocol, the mapping of rich-text fields, limitations of the integration, and the testing workflow. The goal is to allow WordCraft documents to be seamlessly edited in Zotero, similar to how Zotero interacts with Microsoft Word.

## Zotero Protocol and Peer Communication

The `wordcraft-zotero` crate implements Zotero's word-processor wire protocol, which operates over TCP on port `127.0.0.1:23116` [crates/zotero/src/lib.rs:2-3](). WordCraft acts as a client, initiating commands to Zotero, and then as a server, responding to Zotero's subsequent calls to manipulate the document.

The communication flow begins with WordCraft sending an integration command (e.g., `addEditCitation`, `addEditBibliography`, `refresh`) [crates/zotero/src/client.rs:18-31](). Zotero then displays its own dialogs and interacts with WordCraft by sending calls like `Document_insertField` and `Field_setText` [crates/zotero/src/lib.rs:6-7](). The session concludes when Zotero sends a `Document_complete` call or closes the connection [crates/zotero/src/client.rs:118-130]().

### Security Checks

A critical aspect of the `wordcraft-zotero` integration is ensuring that only the legitimate Zotero application can interact with the document. Zotero's protocol lacks a handshake mechanism to verify the identity of the peer [crates/zotero/src/peer.rs:1-2](). To mitigate this, WordCraft implements several security checks:

1.  **Loopback Address Enforcement**: WordCraft only connects to loopback addresses (e.g., `127.0.0.1`), refusing any other IP address [crates/zotero/src/peer.rs:21-26](). This ensures that communication is restricted to the local machine.
2.  **Linux-Specific User Check**: On Linux and Android, WordCraft inspects the kernel's socket tables (`/proc/net/tcp`, `/proc/net/tcp6`) to verify that the program listening on the Zotero port belongs to the same user as WordCraft [crates/zotero/src/peer.rs:39-46](). If the listener is owned by a different user, the connection is refused. This prevents other users on a shared system from manipulating the document.
3.  **Unreadable Socket Tables**: If the socket tables cannot be read (e.g., due to sandbox restrictions or I/O errors), the connection is refused [crates/zotero/src/peer.rs:69-70]().

On Windows, macOS, and BSDs, the same-user check is not performed due to the absence of readily accessible socket tables without using `unsafe` code [crates/zotero/src/peer.rs:50-53](). In these cases, only the loopback address rule applies.

```mermaid
graph TD
    subgraph "WordCraft Application"
        WC_UI[UI Thread: `ui.zotero.*` Commands]
        WC_Zotero_Thread[Zotero Integration Thread]
        WC_Session[Engine Session (`wordcraft_engine::Session`)]
        WC_Bridge[Zotero Bridge (`crates/zotero/src/bridge.rs`)]
        WC_Peer[Peer Security (`crates/zotero/src/peer.rs`)]
        WC_Client[Client Logic (`crates/zotero/src/client.rs`)]
    end

    subgraph "Zotero Desktop Application"
        Zotero_UI[Zotero UI Dialogs]
        Zotero_Protocol[Zotero Wire Protocol Implementation]
    end

    WC_UI -- "Initiate Zotero Command (e.g., `ui.zotero.addEditCitation`)" --> WC_Zotero_Thread
    WC_Zotero_Thread -- "Call `client::run_command`" --> WC_Client
    WC_Client -- "1. `peer::check_addr` (Loopback check)" --> WC_Peer
    WC_Client -- "2. `TcpStream::connect_timeout`" --> Zotero_Protocol
    WC_Client -- "3. `peer::check` (Linux user check)" --> WC_Peer
    WC_Client -- "Send Command Frame (`wire::command_payload`)" --> Zotero_Protocol
    Zotero_Protocol -- "Display Dialogs, Generate Calls" --> Zotero_UI
    Zotero_Protocol -- "Send Call Frames (e.g., `Document_insertField`)" --> WC_Client
    WC_Client -- "Receive Call Frame, Call `bridge::handle`" --> WC_Bridge
    WC_Bridge -- "Manipulate `Session`" --> WC_Session
    WC_Bridge -- "Return Reply Value" --> WC_Client
    WC_Client -- "Send Reply Frame" --> Zotero_Protocol
    Zotero_Protocol -- "Receive Reply, Continue/Complete" --> Zotero_UI
    Zotero_Protocol -- "Send `Document_complete` or Close Connection" --> WC_Client
    WC_Client -- "Return `Outcome`" --> WC_Zotero_Thread
    WC_Zotero_Thread -- "Update UI/Status" --> WC_UI

    style WC_UI fill:#ace,stroke:#333,stroke-width:2px
    style WC_Zotero_Thread fill:#ace,stroke:#333,stroke-width:2px
    style WC_Session fill:#ace,stroke:#333,stroke-width:2px
    style WC_Bridge fill:#ace,stroke:#333,stroke-width:2px
    style WC_Peer fill:#ace,stroke:#333,stroke-width:2px
    style WC_Client fill:#ace,stroke:#333,stroke-width:2px
    style Zotero_UI fill:#f9f,stroke:#333,stroke-width:2px
    style Zotero_Protocol fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram 1: Zotero Integration Protocol Flow**
Sources: [crates/zotero/src/lib.rs:2-7](), [crates/zotero/src/peer.rs:1-26](), [crates/zotero/src/peer.rs:39-53](), [crates/zotero/src/peer.rs:69-70](), [crates/zotero/src/client.rs:18-31](), [crates/zotero/src/client.rs:118-130]()

## Rich-Text Field Mapping

WordCraft stores citations and bibliographies in a way that is compatible with Zotero's Word plugin. This allows documents to be edited interchangeably between WordCraft and Microsoft Word [docs/zotero.md:49-56]().

### Citation and Bibliography Fields

Citations are stored as range fields with the instruction `ADDIN ZOTERO_ITEM CSL_CITATION {…}`. Bibliographies are stored as `ADDIN ZOTERO_BIBL {…} CSL_BIBLIOGRAPHY` [crates/zotero/src/lib.rs:10-12](). Document preferences are saved in custom document properties named `ZOTERO_PREF_1` through `ZOTERO_PREF_n` [crates/zotero/src/lib.rs:12-13]().

The `crates/zotero/src/fields.rs` module is responsible for managing these Zotero-specific fields within the `wordcraft_doc::Document` structure. It provides functions to list existing Zotero fields and to parse their instruction codes.

### Rich Text Conversion

When Zotero sends rich text (either RTF or HTML) for citation or bibliography entries, WordCraft converts it into its internal document model. The `crates/zotero/src/rich.rs` module handles this conversion.

The `rich::fragment` function [crates/zotero/src/rich.rs:89-111]() takes the raw text, a boolean indicating if it's rich text, and a base `CharProps` for styling.
- If the text is RTF (`{\rtf ...}`), it attempts to import it using `wordcraft_formats::rtf::import` [crates/zotero/src/rich.rs:91-94]().
- If it's HTML (`<...`), it uses `wordcraft_formats::html::import` [crates/zotero/src/rich.rs:99-100]().
- Otherwise, it treats the text as plain text [crates/zotero/src/rich.rs:101-103]().

The `rich::from_doc` function [crates/zotero/src/rich.rs:46-75]() processes the imported document, applying character formatting (italic, bold, underline, etc.) on top of the base properties. It limits the number of paragraphs to `MAX_PARAS` (100,000) and formatting runs to `MAX_RUNS` (1,000,000) to prevent excessive memory usage [crates/zotero/src/rich.rs:10-12](). Objects within the rich text are dropped during this conversion [crates/zotero/src/rich.rs:46-75]().

```mermaid
graph TD
    Zotero_RTF_HTML[Zotero Rich Text (RTF/HTML)] -- "Sent via `Field_setText`" --> WC_Bridge_Handle[Bridge::handle (`crates/zotero/src/bridge.rs`)]
    WC_Bridge_Handle -- "Calls `rich::fragment`" --> Rich_Fragment[rich::fragment (`crates/zotero/src/rich.rs`)]

    subgraph "Rich Text Processing"
        Rich_Fragment -- "Detects RTF (`{\rtf`)?" --> RTF_Import[wordcraft_formats::rtf::import]
        Rich_Fragment -- "Detects HTML (`<`)?" --> HTML_Import[wordcraft_formats::html::import]
        Rich_Fragment -- "Otherwise" --> Plain_Text_Processing[rich::plain]

        RTF_Import -- "Creates `wordcraft_doc::Document`" --> From_Doc[rich::from_doc]
        HTML_Import -- "Creates `wordcraft_doc::Document`" --> From_Doc
        Plain_Text_Processing -- "Creates `Vec<Paragraph>`" --> Rich_Fragment_Output

        From_Doc -- "Iterates `Document` blocks" --> Process_Paragraphs[Process Paragraphs]
        Process_Paragraphs -- "Applies `style_props`" --> Apply_CharProps[Apply Character Properties (bold, italic, underline, etc.)]
        Apply_CharProps -- "Limits `MAX_PARAS`, `MAX_RUNS`" --> Rich_Fragment_Output[Fragment (`wordcraft_doc::edit::Fragment`)]
    end

    Rich_Fragment_Output -- "Inserts into `Session`" --> WC_Session[Engine Session (`wordcraft_engine::Session`)]

    style Zotero_RTF_HTML fill:#f9f,stroke:#333,stroke-width:2px
    style WC_Bridge_Handle fill:#ace,stroke:#333,stroke-width:2px
    style Rich_Fragment fill:#ace,stroke:#333,stroke-width:2px
    style RTF_Import fill:#ace,stroke:#333,stroke-width:2px
    style HTML_Import fill:#ace,stroke:#333,stroke-width:2px
    style Plain_Text_Processing fill:#ace,stroke:#333,stroke-width:2px
    style From_Doc fill:#ace,stroke:#333,stroke-width:2px
    style Process_Paragraphs fill:#ace,stroke:#333,stroke-width:2px
    style Apply_CharProps fill:#ace,stroke:#333,stroke-width:2px
    style Rich_Fragment_Output fill:#ace,stroke:#333,stroke-width:2px
    style WC_Session fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram 2: Rich Text Field Mapping Process**
Sources: [crates/zotero/src/bridge.rs](), [crates/zotero/src/rich.rs:10-12](), [crates/zotero/src/rich.rs:46-75](), [crates/zotero/src/rich.rs:89-111]()

## Limits and Tests

### Limitations

The Zotero integration has a few known limitations [docs/zotero.md:58-63]():
-   Zotero's "Bookmarks" field type is not supported.
-   Zotero's document transfer (Export/Import Document) is not needed and not supported.
-   The web version of WordCraft cannot reach Zotero because browsers restrict socket access.

### Testing

The `crates/zotero/src/tests.rs` module contains unit tests for the Zotero integration.
The `Z` struct [crates/zotero/src/tests.rs:19-23]() provides a convenient wrapper for a `Bridge` and `Session` to simulate Zotero interactions.
Tests cover scenarios such as:
-   Adding citations and bibliographies [crates/zotero/src/tests.rs:67-101](), including rich text formatting and undo functionality.
-   Ensuring citations survive DOCX round-trips and are re-discoverable by Zotero [crates/zotero/src/tests.rs:103-123]().
-   Verifying that bibliographies correctly span paragraphs and apply styles [crates/zotero/src/tests.rs:125-153]().
-   The `crates/zotero/src/tests/limits.rs` module specifically tests the `MAX_PARAS` and `MAX_RUNS` limits during rich text conversion.

### Undo/Redo Integration

Each Zotero command (e.g., `addEditCitation`, `refresh`) is treated as a single undo step in WordCraft. The `Bridge::begin_edit` function [crates/zotero/src/bridge.rs:172-176]() creates an undo checkpoint labeled "Zotero" at the start of a transaction. This ensures that all changes made by Zotero during a single interaction can be undone or redone as a cohesive unit [crates/zotero/src/tests.rs:96-100]().

## `docs/zotero.md` Workflow

The `docs/zotero.md` file serves as user-facing documentation for the Zotero integration. It outlines the available commands, their functionality, and how they map to the Zotero tab in the WordCraft ribbon [docs/zotero.md:1-6]().

### Commands

The document lists the following Zotero-related commands:
-   `ui.zotero.addEditCitation`: Adds or edits a citation.
-   `ui.zotero.addEditBibliography`: Adds or edits the bibliography.
-   `ui.zotero.refresh`: Updates all citations and the bibliography.
-   `ui.zotero.setDocPrefs`: Sets citation style, language, and note type.
-   `ui.zotero.removeCodes`: Unlinks citations, keeping text but removing Zotero's codes.
-   `ui.zotero.addNote`: Inserts a Zotero note.
-   `ui.zotero.status`: Provides status information about the Zotero connection.
-   `ui.zotero.answer`: Allows answering questions posed by Zotero dialogs.

These commands are executed in the app and can also be bridged via the control channel or MCP [docs/zotero.md:22-23](). The `wordcraft-cli zotero` subcommand allows running Zotero commands from the terminal [docs/zotero.md:29-31]().

### Word Compatibility

The documentation emphasizes Word compatibility, stating that citations are stored using Word's Zotero plugin format, allowing documents to be edited in both WordCraft and Word [docs/zotero.md:49-56]().

### Security Details

The `docs/zotero.md` also includes a detailed explanation of the security measures implemented to prevent unauthorized access to the document via the Zotero port, mirroring the technical details in `crates/zotero/src/peer.rs` [docs/zotero.md:65-87]().

Sources: [docs/zotero.md:1-6](), [docs/zotero.md:10-20](), [docs/zotero.md:22-23](), [docs/zotero.md:29-31](), [docs/zotero.md:49-56](), [docs/zotero.md:65-87]()

---

# Page: Web (WASM) Application

# Web (WASM) Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/wordcraft-web/Cargo.toml](apps/wordcraft-web/Cargo.toml)
- [apps/wordcraft-web/src/host.rs](apps/wordcraft-web/src/host.rs)
- [apps/wordcraft-web/src/main.rs](apps/wordcraft-web/src/main.rs)
- [apps/wordcraft-web/src/prefs.rs](apps/wordcraft-web/src/prefs.rs)
- [apps/wordcraft-web/src/save_fallback.rs](apps/wordcraft-web/src/save_fallback.rs)
- [apps/wordcraft-web/src/web.rs](apps/wordcraft-web/src/web.rs)
- [crates/ui-egui/src/app/control.rs](crates/ui-egui/src/app/control.rs)
- [crates/ui-egui/src/app/pictures.rs](crates/ui-egui/src/app/pictures.rs)
- [crates/ui-egui/src/app/prefs.rs](crates/ui-egui/src/app/prefs.rs)

</details>



## Purpose and Scope
This section details the web frontend implementation in `apps/wordcraft-web`, which compiles the core `wordcraft-ui-egui` and `wordcraft-engine` crates to WebAssembly via `eframe` and Trunk [apps/wordcraft-web/src/main.rs:1-10](), [apps/wordcraft-web/Cargo.toml:1-31](). It covers the browser bootstrap sequence, platform services integration (`web.rs`) for asynchronous file picking, drag-and-drop ingestion, blob downloads, and hosting requirements including MIME types, caching headers, and iframe integration.

Sources: `apps/wordcraft-web/src/main.rs`, `apps/wordcraft-web/Cargo.toml`, `apps/wordcraft-web/src/web.rs`

---

## 1. Build Pipeline and Workspace Integration
The web application is packaged using [Trunk](https://trunkrs.dev/), configured via `apps/wordcraft-web/Trunk.toml` [apps/wordcraft-web/Trunk.toml:1-10](). The build output is directed to `../../dist/web`, with a public URL prefix of `./` to support relative asset loading [apps/wordcraft-web/Trunk.toml:1-10]().

The HTML shell [apps/wordcraft-web/index.html:1-19]() embeds the WebAssembly binary through Trunk directives:
- `data-bin="wordcraft-web"` specifies the cargo package binary.
- `data-wasm-opt="z"` enables size optimization during compilation.
- `data-weak-refs` optimizes JavaScript interop.

```html
<link data-trunk rel="rust" data-bin="wordcraft-web" data-wasm-opt="z" data-weak-refs />
```

Conditional compilation in `apps/wordcraft-web/Cargo.toml` restricts web-specific dependencies (`wasm-bindgen`, `web-sys`, `js-sys`, `rfd`, and `eframe` with `wgpu` and `accesskit` features) to the `wasm32-unknown-unknown` target [apps/wordcraft-web/Cargo.toml:1-31]().

Sources: `apps/wordcraft-web/Trunk.toml`, `apps/wordcraft-web/index.html`, `apps/wordcraft-web/Cargo.toml`

---

## 2. Browser Bootstrap and Execution Flow

```mermaid
title "Browser Startup and Shell Architecture"
graph TD
    Main[main::main] -->|target_arch == wasm32| WebStart[web::start]
    WebStart --> InitLogger[eframe::WebLogger::init]
    WebStart --> GetCanvas[web_sys::window -> document -> get_element_by_id "wordcraft_canvas"]
    GetCanvas --> CheckHostParam[query_param("host") == "parent"]
    CheckHostParam -- "true" --> CreateBridge[crate::host::Bridge::new]
    CheckHostParam -- "false" --> GuardUnload[guard_unload]
    WebStart --> StartRunner[eframe::WebRunner::new().start]
    StartRunner --> CreateApp[Box::new(move |cc| ...)]
    CreateApp --> LoadFonts[font_store::load_all]
    CreateApp --> ListenPastedPictures[listen_for_pasted_pictures]
    CreateApp --> GetSystemRegion[wordcraft_ui_egui::i18n::system_region]
    CreateApp --> InitDocument[wordcraft_engine::sample::sample_document OR blank_document]
    CreateApp --> InitSession[Session::new]
    CreateApp --> InitServices[web::services]
    InitServices --> ConnectBridge[app_bridge.connect]
    CreateApp --> BuildWordApp[WordApp::new]
    CreateApp --> SetPastedService[app.services.pasted = Some(pasted)]
    CreateApp --> DisableAutosave[app.autosave = false]
    CreateApp --> StoredPrefs[stored_prefs]
    CreateApp --> RestorePrefs[crate::prefs::restore]
    CreateApp --> HandleAuthorParam[query_param("author")]
    HandleAuthorParam --> SetAuthor[crate::host::Bridge::set_author]
    StartRunner --> PostReady[bridge.post_ready]
    StartRunner --> RemoveLoading[document.get_element_by_id(LOADING_ID).remove]
```

The entry point `main()` in `apps/wordcraft-web/src/main.rs` branches on target architecture [apps/wordcraft-web/src/main.rs:26-34](). When compiled for `wasm32`, it invokes `web::start()` [apps/wordcraft-web/src/main.rs:28-29]().

As defined in `apps/wordcraft-web/src/web.rs`, `web::start()` performs the following initialization steps:
1. Initializes `eframe::WebLogger` [apps/wordcraft-web/src/web.rs:21]().
2. Locates the HTML canvas element identified by `wordcraft_canvas` [apps/wordcraft-web/src/web.rs:26-30]().
3. Checks for the `?host=parent` query parameter to determine if the application is embedded within an iframe and should communicate with a parent host [apps/wordcraft-web/src/web.rs:32-33](). If so, a `crate::host::Bridge` is created.
4. If not in host mode, `guard_unload` is set up to warn users about unsaved changes before leaving the page [apps/wordcraft-web/src/web.rs:37-41]().
5. Configures `eframe::WebOptions`, checking URL query parameters (`?webgl`) to optionally force the WebGL2 backend over WebGPU [apps/wordcraft-web/src/web.rs:42-47]().
6. Starts `eframe::WebRunner`, instantiating `WebShell` wrapped around `WordApp` [apps/wordcraft-web/src/web.rs:48-104](). Inside this closure:
    - Fonts from previous visits are loaded [apps/wordcraft-web/src/web.rs:56-57]().
    - Listeners for pasted pictures are set up [apps/wordcraft-web/src/web.rs:59-61]().
    - The system region is determined for new documents [apps/wordcraft-web/src/web.rs:64-65]().
    - A sample document is loaded if `?sample` is present, otherwise a blank document is created [apps/wordcraft-web/src/web.rs:66-68]().
    - A `Session` is initialized with the document and system region [apps/wordcraft-web/src/web.rs:69-71]().
    - Browser-specific `Services` are created and connected to the `host::Bridge` if active [apps/wordcraft-web/src/web.rs:72-75]().
    - A `WordApp` instance is created [apps/wordcraft-web/src/web.rs:76]().
    - Pasted picture handling is configured [apps/wordcraft-web/src/web.rs:78]().
    - Autosave is disabled for the web version [apps/wordcraft-web/src/web.rs:79]().
    - User preferences are restored from `localStorage` [apps/wordcraft-web/src/web.rs:81-82]().
    - If in host mode and an `?author` parameter is present, the author is set for the session [apps/wordcraft-web/src/web.rs:96-102]().
7. After the runner starts, if a host bridge exists, it posts a `wordcraft:ready` message or `wordcraft:failed` on error [apps/wordcraft-web/src/web.rs:108-113]().
8. The loading element is removed or updated with an error message [apps/wordcraft-web/src/web.rs:114-119]().

Sources: `apps/wordcraft-web/src/main.rs`, `apps/wordcraft-web/src/web.rs`

---

## 3. Platform Services and Event Handling

```mermaid
title "Web Platform Services and Data Flow"
graph TD
    BrowserWindow[web_sys::Window]
    BrowserDocument[web_sys::Document]
    LocalStorage[web_sys::Storage "localStorage"]

    subgraph WebAppInitialization
        web_start[web::start()]
        eframe_WebRunner[eframe::WebRunner::new().start()]
        WordAppInstance[WordApp]
        WebShellInstance[WebShell]
    end

    subgraph Services
        ServicesStruct[wordcraft_ui_egui::Services]
        Inbox[wordcraft_ui_egui::Inbox]
        AsyncSaves[wordcraft_ui_egui::async_saves::AsyncSaves]
    end

    subgraph HostBridge (Optional)
        HostBridgeStruct[crate::host::Bridge]
        ParentWindow[web_sys::Window "parent"]
    end

    web_start --> eframe_WebRunner
    eframe_WebRunner --> WordAppInstance
    eframe_WebRunner --> WebShellInstance
    eframe_WebRunner --> ServicesStruct

    %% File Loading
    BrowserWindow -- "drag-and-drop event" --> WebShellInstance
    WebShellInstance -- "process dropped files" --> Inbox
    ServicesStruct -- "open_async (rfd::AsyncFileDialog)" --> Inbox
    HostBridgeStruct -- "wordcraft:open message" --> Inbox

    %% File Saving
    WordAppInstance -- "save/export action" --> ServicesStruct
    ServicesStruct -- "download (web::download)" --> BrowserWindow
    ServicesStruct -- "host_save (host::Bridge::post_save)" --> HostBridgeStruct
    HostBridgeStruct -- "wordcraft:save message" --> ParentWindow

    %% Preferences
    WebShellInstance -- "stored_prefs (web::local_storage)" --> LocalStorage
    LocalStorage -- "read/write JSON" --> PrefsSync[crate::prefs::PrefsSync]
    PrefsSync -- "apply_prefs (WordApp::apply_prefs)" --> WordAppInstance

    %% Unsaved Changes Guard
    WebShellInstance -- "dirty state" --> AsyncSaves
    AsyncSaves -- "guard_unload (web::guard_unload)" --> BrowserWindow
    ServicesStruct -- "on_dirty (host::Bridge::send)" --> HostBridgeStruct

    %% Pasted Pictures
    BrowserWindow -- "paste event" --> listen_for_pasted_pictures[web::listen_for_pasted_pictures]
    listen_for_pasted_pictures --> PastedInbox[wordcraft_ui_egui::Inbox "pasted"]
    PastedInbox --> WordAppInstance -- "drain_pasted" --> WordAppInstance
```

Because browsers cannot perform synchronous file I/O or direct native window operations, `apps/wordcraft-web/src/web.rs` implements browser-specific platform services injected into `wordcraft_ui_egui::Services` [apps/wordcraft-web/src/web.rs:72]().

### File Drops and Asynchronous Ingestion
The `WebShell` struct wraps the `WordApp` and manages browser-specific interactions [apps/wordcraft-web/src/web.rs:133-138](). It receives dropped files via `eframe`'s input system. The `eframe::WebRunner::start` closure sets up `listen_for_pasted_pictures` [apps/wordcraft-web/src/web.rs:59-61]() and configures the `Services` instance.

### File Dialogs and Saving
The `Services` struct is configured with web-specific implementations [apps/wordcraft-web/src/web.rs:72]():
- **`open_async`**: Uses `rfd::AsyncFileDialog` to prompt the user for documents or pictures. The picked file's bytes are read asynchronously and pushed into the `Inbox` [apps/wordcraft-web/src/web.rs:72]().
- **`download`**: The `web::download` function handles file downloads. It generates a browser `Blob` from byte slices, creates a temporary object URL via `web_sys::Url`, simulates a click on a hidden `HtmlAnchorElement`, and schedules URL revocation after 10 seconds [apps/wordcraft-web/src/web.rs:153-166]().
- **`host_save`**: If the application is running in host mode (`?host=parent`), this service is set to `host::Bridge::post_save`, which sends the file data to the parent window via `postMessage` instead of downloading it [apps/wordcraft-web/src/host.rs:71]().
- **`async_saves`**: This is set to `None` in host mode because the parent handles save outcomes [apps/wordcraft-web/src/host.rs:76]().

### Preferences Fallback
User preferences, which are typically stored in `ui.json` on desktop, are managed in `localStorage` for the web application [apps/wordcraft-web/src/prefs.rs:1-5]().
- `web::stored_prefs()` retrieves the JSON string from `localStorage` using the key `wordcraft.ui` [apps/wordcraft-web/src/web.rs:142-149](), [apps/wordcraft-web/src/prefs.rs:10]().
- `crate::prefs::restore()` applies these stored preferences to the `WordApp`'s `UiState` [apps/wordcraft-web/src/web.rs:82](), [apps/wordcraft-web/src/prefs.rs:16-22]().
- `crate::prefs::PrefsSync` tracks changes to preferences and writes them back to `localStorage` when they differ from the last stored state [apps/wordcraft-web/src/prefs.rs:26-67](). This ensures preferences persist across visits.

### Unsaved Changes Guard
The `guard_unload` function in `web.rs` registers an event listener for `beforeunload` [apps/wordcraft-web/src/web.rs:168-187](). If there are unsaved changes (tracked by `Rc<Cell<bool>> dirty` and `AsyncSaves`), the browser will prompt the user before they navigate away. In host mode, this guard is not set, as the parent page is responsible for guarding against unsaved changes [apps/wordcraft-web/src/web.rs:37-41]().

### Host Integration (`?host=parent`)
When the `?host=parent` query parameter is present, `crate::host::Bridge` is initialized [apps/wordcraft-web/src/web.rs:32-33](). This bridge enables communication with a same-origin parent iframe via `postMessage` [apps/wordcraft-web/src/host.rs:1-24]().
- **`wordcraft:ready`**: Sent to the parent when the app is running [apps/wordcraft-web/src/host.rs:94-96]().
- **`wordcraft:open`**: Received from the parent to open a document [apps/wordcraft-web/src/host.rs:118-139]().
- **`wordcraft:save`**: Sent to the parent when a file is saved or exported [apps/wordcraft-web/src/host.rs:103-116]().
- **`wordcraft:dirty`**: Sent to the parent when unsaved changes appear or disappear [apps/wordcraft-web/src/host.rs:78-82]().
- **`wordcraft:failed`**: Sent if the app fails to start [apps/wordcraft-web/src/host.rs:99-101]().
- The `?author=` query parameter can be used to set the session's author for comments and tracked changes [apps/wordcraft-web/src/web.rs:96-102](), [apps/wordcraft-web/src/host.rs:86-91]().

Sources: `apps/wordcraft-web/src/web.rs`, `apps/wordcraft-web/src/prefs.rs`, `apps/wordcraft-web/src/host.rs`, `apps/wordcraft-web/src/save_fallback.rs`, `crates/ui-egui/src/app/prefs.rs`, `crates/ui-egui/src/app/pictures.rs`, `crates/ui-egui/src/app/control.rs`

---

## 4. Hosting, Headers, and Deployment Configuration

WordCraft web builds require specific server configurations for optimal performance, correct MIME typing, and secure context features [packaging/web/README.md:1-88]().

### Required Server Settings
- **MIME Types**: `.wasm` files must be served with the `application/wasm` MIME type; `.js` files as `text/javascript` [packaging/web/README.md:24-26]().
- **Compression**: Enabling gzip or Brotli compression for `.wasm`, `.js`, and `.html` reduces transfer sizes from ~13 MB to ~5 MB [packaging/web/README.md:27-29]().
- **Caching**: Hashed assets (`.wasm`, `.js`) should use aggressive caching headers (`Cache-Control: public, max-age=31536000, immutable`), while `index.html` must use `no-cache` [packaging/web/README.md:30-31]().
- **HTTPS & Secure Contexts**: WebGPU and clipboard APIs require a secure context (`https://` or `http://localhost`). Non-secure HTTP contexts automatically fall back to WebGL2 [packaging/web/README.md:32-33]().

### Static Headers Configuration
Netlify and Cloudflare Pages header rules are provided in `packaging/web/_headers` [packaging/web/_headers:1-13]():

```text
/*.wasm
  Content-Type: application/wasm
  Cache-Control: public, max-age=31536000, immutable

/*.js
  Cache-Control: public, max-age=31536000, immutable

/index.html
  Cache-Control: no-cache
```

### Iframe Embedding
WordCraft can be embedded via `<iframe>` [packaging/web/README.md:53-75]():
- Required attributes include `allow="fullscreen; clipboard-read; clipboard-write"` [packaging/web/README.md:60]().
- Sandboxed iframes require at least `sandbox="allow-scripts allow-same-origin allow-downloads allow-popups"` to maintain local storage state and permit file exports [packaging/web/README.md:70-73]().

### Renderer Override Query Flags
URL query parameters alter runtime rendering behavior [packaging/web/README.md:76-88]():
- `?webgl`: Forces the WebGL2 backend [packaging/web/README.md:84](). This is handled in `web::start` by modifying `eframe::WebOptions` [apps/wordcraft-web/src/web.rs:42-47]().
- `?cpu`: Forces the CPU canvas path [packaging/web/README.md:85]().
- `?sample`: Initializes the application with the built-in sample document instead of a blank canvas [apps/wordcraft-web/src/web.rs:66-68]().

Sources: `packaging/web/README.md`, `packaging/web/_headers`, `apps/wordcraft-web/src/web.rs`

---

# Page: Build Tooling, Packaging and Release

# Build Tooling, Packaging and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [SECURITY.md](SECURITY.md)
- [apps/wordcraft-cli/src/main.rs](apps/wordcraft-cli/src/main.rs)
- [crates/engine/src/cmd/packs.rs](crates/engine/src/cmd/packs.rs)
- [crates/engine/src/packs.rs](crates/engine/src/packs.rs)
- [crates/engine/src/packs/store.rs](crates/engine/src/packs/store.rs)
- [crates/fonts/build.rs](crates/fonts/build.rs)
- [crates/ui-egui/examples/ui_shot.rs](crates/ui-egui/examples/ui_shot.rs)
- [crates/ui-egui/src/language_packs.rs](crates/ui-egui/src/language_packs.rs)
- [crates/ui-egui/src/options.rs](crates/ui-egui/src/options.rs)
- [docs/localization-parity.md](docs/localization-parity.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/spelling-dictionaries.md](docs/spelling-dictionaries.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



This page provides an overview of the build machinery, developer task automation (`cargo xtask`), Continuous Integration (CI) workflows, platform-specific packaging pipelines, and runtime diagnostic configurations for WordCraft.

WordCraft manages its multi-crate workspace through custom pure-Rust xtask subcommands [xtask/src/main.rs:1-58](), automated GitHub Actions release orchestration [.github/workflows/release.yml:1-37](), and comprehensive cross-platform bundling scripts.

---

## 8.1 xtask Developer Tasks

The workspace utilizes a pure-Rust task runner via `cargo xtask` to enforce code quality, manage dependencies, verify layer constraints, and handle version bumping [xtask/src/main.rs:1-30](). The `xtask` crate depends only on `std` and `serde_json`, invoking external commands like `cargo` and `git` when required [xtask/src/main.rs:1-4]().

Key subcommands include:
- `cargo xtask ci`: Runs formatting checks (`cargo fmt`), strict clippy lints (`cargo clippy -DWarnings`), the full test suite, and asset/layer validations [xtask/src/main.rs:30-32]().
- `cargo xtask layers`: Verifies crate dependency layering rules against workspace metadata [xtask/src/main.rs:22,101-132]().
- `cargo xtask parity`: Recomputes feature-parity documentation in `docs/parity-checklist.md` [xtask/src/main.rs:36,57]().
- `cargo xtask ico`: Packs square PNG icons into Windows `.ico` files [xtask/src/main.rs:40,58]().
- `cargo xtask i18n-report`: Performs an interface audit, reporting missing translations per language [xtask/src/main.rs:26-27,53]().
- `cargo xtask language`: Manages embedded language data based on `CRAFT_PROOF_EMBED` [xtask/src/main.rs:28-29,54]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["xtask CLI Dispatch"]
        CI["CI Validation Pipeline"]
        Layers["Layer Boundary Enforcement"]
        Ico["Icon Packer"]
        I18nReport["I18n Report"]
        LanguageData["Language Data Embedding"]
    end

    subgraph "CodeEntitySpace"
        Main["xtask/src/main.rs:main()"]
        CmdCi["xtask/src/main.rs:cmd_ci()"]
        CmdLayers["xtask/src/main.rs:cmd_layers()"]
        IcoRun["xtask/src/ico.rs:run()"]
        CmdI18nReport["xtask/src/main.rs:cmd_i18n_report()"]
        CmdLanguage["xtask/src/main.rs:cmd_language()"]
    end

    CLI --> Main
    CI --> CmdCi
    Layers --> CmdLayers
    Ico --> IcoRun
    I18nReport --> CmdI18nReport
    LanguageData --> CmdLanguage
```
*Figure 8.1: Mapping xtask user-facing tasks to code execution paths.*

For details on all subcommands, see [xtask Developer Tasks](#8.1).

Sources: `xtask/src/main.rs`, `xtask/src/parity.rs`, `xtask/src/ico.rs`

---

## 8.2 CI Workflows

Continuous integration and automated delivery are driven by GitHub Actions. The primary release workflow triggers on pushes to the `release` branch or via manual `workflow_dispatch` inputs [.github/workflows/release.yml:4-11](). It delegates building, signing, and notarization to specialized runners using secrets configured in the repository [.github/workflows/release.yml:34-48]().

The release pipeline uses a reusable workflow from `storytold/craft-common-actions/.github/workflows/release.yml@main` [.github/workflows/release.yml:26-27](). This workflow handles platform-specific builds for macOS, Windows, Linux, and WebAssembly targets. Other CI workflows include `ci.yml` for general checks, `freebsd.yml` for FreeBSD builds and tests [.github/workflows/freebsd.yml:1-31](), and `windows-arm64.yml` for Windows ARM64 specific builds.

```mermaid
graph TD
    subgraph "GitHub Actions"
        ReleaseWorkflow[".github/workflows/release.yml"]
        CIWorkflow[".github/workflows/ci.yml"]
        FreeBSDWorkflow[".github/workflows/freebsd.yml"]
        WinARM64Workflow["windows-arm64.yml"]
    end

    subgraph "Reusable Workflows"
        CommonRelease["storytold/craft-common-actions/.github/workflows/release.yml"]
        CommonFreeBSD["storytold/craft-common-actions/.github/workflows/freebsd.yml"]
    end

    ReleaseWorkflow --> CommonRelease
    FreeBSDWorkflow --> CommonFreeBSD
    CIWorkflow
    WinARM64Workflow
```
*Figure 8.2: Overview of GitHub Actions CI workflows.*

For details, see [CI Workflows](#8.2).

Sources: `.github/workflows/release.yml`, `.github/workflows/ci.yml`, `.github/workflows/freebsd.yml`

---

## 8.3 Platform Packaging

WordCraft packages native desktop installers, bundles, and static web distributions. The release workflow orchestrates these packaging steps.

- **macOS:** Produces a universal `WordCraft.app` bundle wrapped in a `.dmg` image, signed with Developer ID certificates, and notarized through Apple services [.github/workflows/release.yml:34-39]().
- **Windows:** Compiles MSI installers via WiX and signs executables using Azure Trusted Signing [.github/workflows/release.yml:40-48]().
- **Linux:** Generates `.AppImage`, `.flatpak` bundles, `.deb`, `.rpm`, and tarballs.
- **Web:** Compiles a static distribution containing HTML, WebAssembly modules, and glue assets.

For details, see [Platform Packaging](#8.3).

Sources: `.github/workflows/release.yml`

---

## 8.4 Assets, Licensing and Attribution

The `assets/` directory holds core application icons, default embedded fonts, and localization assets required at compile-time and runtime. Compliance with open-source licenses is strictly maintained via `ATTRIBUTION.md`, which records attributions for every external font, image, or dataset included in the binary distributions. The `cargo xtask assets` subcommand parses these files to guarantee that all embedded resources are properly accounted for [xtask/src/main.rs:20,48]().

Language packs, which include spelling dictionaries and hyphenation patterns, are managed by the `wordcraft-engine::packs` module [crates/engine/src/packs.rs:1-14](). These packs are downloaded and verified by the font store (`craft-font-store`) and stored in `language-packs/` [crates/engine/src/packs.rs:3-4](). The `proof.packs`, `proof.installPack`, and `proof.removePack` commands allow agents and scripts to manage these packs [crates/engine/src/cmd/packs.rs:11-24](). The `PACK_INDEX` constant in `crates/engine/src/packs/store.rs` defines the trusted index for language packs [crates/engine/src/packs/store.rs:16-19]().

For details, see [Assets, Licensing and Attribution](#8.4).

Sources: `xtask/src/main.rs`, `crates/engine/src/packs.rs`, `crates/engine/src/cmd/packs.rs`, `crates/engine/src/packs/store.rs`, `docs/spelling-dictionaries.md`, `docs/localization-parity.md`

---

## 8.5 Diagnostics: Logging and Graphics Backends

Runtime diagnostics are managed through robust logging infrastructure (`AppLogger`), rotating log handlers, and a redacting panic hook designed to strip sensitive document content from crash reports. Additionally, graphics acceleration supports dynamic backend selection targeting `wgpu`, allowing developers and end-users to override rendering primitives via the `WGPU_BACKEND` environment variable.

For details, see [Diagnostics: Logging and Graphics Backends](#8.5).

Sources: *None*

---

# Page: xtask Developer Tasks

# xtask Developer Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [apps/wordcraft-cli/src/main.rs](apps/wordcraft-cli/src/main.rs)
- [clippy.toml](clippy.toml)
- [crates/engine/src/cmd/packs.rs](crates/engine/src/cmd/packs.rs)
- [crates/engine/src/packs.rs](crates/engine/src/packs.rs)
- [crates/engine/src/packs/store.rs](crates/engine/src/packs/store.rs)
- [crates/metafile/Cargo.toml](crates/metafile/Cargo.toml)
- [crates/metafile/src/bytes.rs](crates/metafile/src/bytes.rs)
- [crates/metafile/src/canvas.rs](crates/metafile/src/canvas.rs)
- [crates/metafile/src/dib.rs](crates/metafile/src/dib.rs)
- [crates/metafile/src/emf.rs](crates/metafile/src/emf.rs)
- [crates/metafile/src/geom.rs](crates/metafile/src/geom.rs)
- [crates/metafile/src/lib.rs](crates/metafile/src/lib.rs)
- [crates/metafile/src/place.rs](crates/metafile/src/place.rs)
- [crates/metafile/src/tests.rs](crates/metafile/src/tests.rs)
- [crates/metafile/src/wmf.rs](crates/metafile/src/wmf.rs)
- [crates/ui-egui/examples/ui_shot.rs](crates/ui-egui/examples/ui_shot.rs)
- [crates/ui-egui/src/language_packs.rs](crates/ui-egui/src/language_packs.rs)
- [crates/ui-egui/src/options.rs](crates/ui-egui/src/options.rs)
- [docs/localization-parity.md](docs/localization-parity.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/spelling-dictionaries.md](docs/spelling-dictionaries.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/src/layers.rs](xtask/src/layers.rs)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



The purpose of this page is to document the implementation and operation of the `xtask` workspace automation tooling in WordCraft. The `xtask` crate serves as a pure-Rust task runner (`cargo xtask <command>`) responsible for enforcing architectural layering, verifying asset attributions, generating feature parity reports, checking WebAssembly targets, packing Windows icon files, and orchestrating continuous integration (CI) workflows [xtask/src/main.rs:1-4]().

---

## Workspace Tooling Architecture and Subcommands

The `cargo xtask` binary is implemented as a workspace member that avoids external scripting dependencies (such as Bash or Python) by utilizing standard Rust and invoking external tools (`cargo`, `git`) via `std::process::Command` [xtask/src/main.rs:1-4](). The central dispatcher parses command-line arguments to execute specific developer and CI subcommands [xtask/src/main.rs:32-58]().

| Subcommand | Description | Implementation Module |
| :--- | :--- | :--- |
| `assets` | Verifies that all non-code assets have corresponding entries in `ATTRIBUTION.md` [xtask/src/main.rs:20]() | `xtask/src/assets.rs` [xtask/src/main.rs:6]() |
| `layers` | Enforces dependency layering rules between workspace crates [xtask/src/main.rs:21]() | `xtask/src/layers.rs` [xtask/src/main.rs:8]() |
| `wasm` | Runs `cargo check` for `wasm32-unknown-unknown` on safety-critical crates [xtask/src/main.rs:22]() | `xtask/src/main.rs` [xtask/src/main.rs:134-149]() |
| `ci` | Executes the complete validation pipeline (`fmt`, `clippy`, `test`, `assets`, `layers`, `wasm`) [xtask/src/main.rs:23]() | `xtask/src/main.rs` [xtask/src/main.rs:151-183]() |
| `corpus` | Manages test corpora and fetches external test fixtures like PngSuite [xtask/src/main.rs:24-25]() | `xtask/src/main.rs` [xtask/src/main.rs:40]() |
| `stats` | Counts test cases and lines of code per crate [xtask/src/main.rs:26]() | `xtask/src/stats.rs` [xtask/src/main.rs:10]() |
| `parity` | Recomputes the feature-parity summary in `docs/parity.md` [xtask/src/main.rs:27]() | `xtask/src/parity.rs` [xtask/src/main.rs:9]() |
| `ico` | Packs square PNGs into a Windows `.ico` bundle [xtask/src/main.rs:28-29]() | `xtask/src/ico.rs` [xtask/src/main.rs:7]() |
| `version` | Manages workspace crate version bumping [xtask/src/main.rs:44]() | `xtask/src/version.rs` [xtask/src/main.rs:11]() |
| `i18n-report` | Reports missing interface strings per language catalog [xtask/src/main.rs:30]() | `xtask/src/i18n.rs` [xtask/src/main.rs:12]() |

Sources: [xtask/src/main.rs:1-58](), [xtask/src/assets.rs:1-41](), [xtask/src/layers.rs:1-54](), [xtask/src/parity.rs:1-22](), [xtask/src/ico.rs:1-57]()

---

## Crate Layering Enforcement (`cargo xtask layers`)

To maintain architectural integrity as outlined in the WordCraft design specifications, the `layers` subcommand inspects workspace dependencies and asserts that crates only depend on strictly lower layers [xtask/src/layers.rs:1-5]().

### Classification and Rules
Crates are categorized into layers ranging from Layer 0 (foundational geometry and math) up to Layer 6 (UI integrations), alongside standalone crates, test toolkits, and exempt binaries [xtask/src/layers.rs:9-20](). The classification table maps short crate names to architectural classes [xtask/src/layers.rs:35-54]().

```mermaid
graph TD
    CargoMetadata["cargo metadata"] --> ExtractDeps["layers::from_metadata"]
    ExtractDeps --> ClassifyCrates["layers::classify"]
    ClassifyCrates --> CheckRules["layers::check"]
    CheckRules --> ViolateReport["Violation Enum"]

    subgraph "Code Entity Space"
      CargoMetadata
      ExtractDeps
      ClassifyCrates
      CheckRules
      ViolateReport
    end

    subgraph "Natural Language Space"
      A["Workspace Metadata Inspection"] --> B["Dependency Graph Building"]
      B --> C["Layer Boundary Validation"]
      C --> D["Violation Reporting"]
    end
```
*Diagram: Bridging architectural layering concepts to `xtask/src/layers.rs` functions.*

The layering rule engine (`xtask/src/layers.rs`) detects several types of violations defined in the `Violation` enum [xtask/src/layers.rs:115-121]():
- **Unregistered**: A workspace crate is missing from `TABLE` [xtask/src/layers.rs:116]().
- **Upward**: A crate depends on a higher or equal layer without explicit intra-layer allowance [xtask/src/layers.rs:117]().
- **StandaloneHasWorkspaceDep**: A `Standalone` crate depends on other workspace crates [xtask/src/layers.rs:118]().
- **TestkitAsNormalDep**: `wordcraft-testkit` is used as a normal dependency rather than a dev-dependency [xtask/src/layers.rs:119]().
- **UiBelowL6**: A crate below Layer 6 depends on UI frameworks such as `egui` or `winit` [xtask/src/layers.rs:120]().

Sources: [xtask/src/layers.rs:1-187]()

---

## Asset Verification and Attribution (`cargo xtask assets`)

The `assets` subcommand guarantees compliance with the project's asset licensing policy by ensuring every binary asset, icon, font, image, and test fixture is explicitly attributed in `ATTRIBUTION.md` [xtask/src/assets.rs:1-5]().

### Asset Scanning Flow
1. Queries Git via `git ls-files --cached --others --exclude-standard` to obtain all tracked and untracked non-ignored files [xtask/src/assets.rs:27-32]().
2. Filters paths using `is_asset()`, which matches specific asset extensions (`png`, `ttf`, `woff2`, `ico`, `docx`, etc.) or directories (`assets/`, `docs/images/`, `examples/`) [xtask/src/assets.rs:10-19]().
3. Inspects `ATTRIBUTION.md` to verify that each asset path is present inside backticks (`` `path` ``) [xtask/src/assets.rs:22-24]().
4. Fails the build if any unattributed assets are discovered [xtask/src/assets.rs:34-40]().

```mermaid
graph TD
    GitFiles["git ls-files"] --> FilterAssets["xtask::assets::is_asset"]
    FilterAssets --> ReadAttribution["std::fs::read_to_string ATTRIBUTION.md"]
    ReadAttribution --> CheckMissing["xtask::assets::missing"]
    CheckMissing --> ReportStatus["Result OK or Error"]

    subgraph "Code Entities"
      GitFiles
      FilterAssets
      ReadAttribution
      CheckMissing
      ReportStatus
    end

    subgraph "Natural Language Space"
      F["File Discovery"] --> G["Asset Extension Filtering"]
      G --> H["Attribution Ledger Verification"]
      H --> I["Policy Enforcement"]
    end
```
*Diagram: Bridging asset governance policies to functions in `xtask/src/assets.rs`.*

Sources: [xtask/src/assets.rs:1-41]()

---

## Feature Parity and Documentation Generation (`cargo xtask parity`)

The `parity` subcommand automatically updates `docs/parity.md` by querying the live command registry from `wordcraft-cli` [xtask/src/parity.rs:1-6]().

- Invokes `cargo run -p wordcraft-cli -- parity --markdown` [xtask/src/parity.rs:7-10]().
- Captures the generated Markdown output representing feature coverage against the word-processor feature catalog [xtask/src/parity.rs:11-14]().
- Writes the contents directly to `docs/parity.md` and logs summary metrics to standard output [xtask/src/parity.rs:15-22]().

The `parity` subcommand is crucial for maintaining the `docs/target-app-parity.md` and `docs/localization-parity.md` documents, which track WordCraft's progress against Microsoft Word. For instance, `docs/target-app-parity.md` details the ribbon/menu catalog coverage, feature breadth, and depth, all measured by `cargo xtask parity` [docs/target-app-parity.md:18](). Similarly, `docs/localization-parity.md` mentions `cargo xtask i18n-report`, which is part of `cargo xtask ci`, for reporting missing interface strings [docs/localization-parity.md:27]().

Sources: [xtask/src/parity.rs:1-22](), [apps/wordcraft-cli/src/main.rs:45](), [docs/target-app-parity.md:18](), [docs/localization-parity.md:27]()

---

## Icon Packing and Windows ICO Utility (`cargo xtask ico`)

The `ico` subcommand packs multiple square PNG images into a standard Windows `.ico` container file [xtask/src/ico.rs:1-5]().

### Implementation Details
- **`png_size`**: Parses the PNG signature and `IHDR` chunk to extract image width and height without full decoding [xtask/src/ico.rs:9-17]().
- **`pack`**: Constructs the ICO directory header and payload offsets [xtask/src/ico.rs:20-46](). Per the ICO specification, 256 px dimensions are encoded as `0` in the directory entry [xtask/src/ico.rs:34]().
- **`run`**: Reads input PNG paths from command-line arguments, executes `pack()`, and writes the output file [xtask/src/ico.rs:48-57]().

Sources: [xtask/src/ico.rs:1-57]()

---

## Internationalization Report (`cargo xtask i18n-report`)

The `i18n-report` subcommand, part of the `cargo xtask ci` pipeline, generates a report of missing interface strings for each language catalog [docs/localization-parity.md:27](). This helps ensure comprehensive localization.

The report is generated by invoking `cargo run -p wordcraft-cli -- i18n-report` [xtask/src/main.rs:181](). This command leverages the `wordcraft-cli` to access the internationalization data and identify untranslated strings. The output lists, per language, the interface strings its catalog lacks, including ribbon tabs, command labels, ribbon locations, File › Home greetings, disabled-control reasons, and the equation gallery [docs/localization-parity.md:27-30]().

Sources: [docs/localization-parity.md:27-30](), [xtask/src/main.rs:181]()

---

## Continuous Integration Orchestration (`cargo xtask ci`)

The `ci` subcommand executes the complete quality assurance pipeline sequentially, stopping at the first failing step [xtask/src/main.rs:23](), [xtask/src/main.rs:151-183]():

1. **`fmt`**: `cargo fmt --all -- --check` [xtask/src/main.rs:155-160]()
2. **`clippy`**: `cargo clippy --workspace --all-targets -- -D warnings` [xtask/src/main.rs:163-169]()
3. **`test`**: `cargo test --workspace` [xtask/src/main.rs:171-177]()
4. **`assets`**: `xtask::assets::run()` [xtask/src/assets.rs:26-41](), [xtask/src/main.rs:178]()
5. **`layers`**: `xtask::cmd_layers()` [xtask/src/layers.rs:146-187](), [xtask/src/main.rs:179]()
6. **`wasm`**: `xtask::cmd_wasm()` checking `wasm32-unknown-unknown` compatibility for L0–L5 crates and the egui shell [xtask/src/main.rs:119-149](), [xtask/src/main.rs:180]()
7. **`i18n-report`**: `xtask::cmd_i18n_report()` to check for missing translations [xtask/src/main.rs:181]()

Sources: [xtask/src/main.rs:119-183](), [xtask/src/assets.rs:26-41](), [xtask/src/layers.rs:146-187]()

---

# Page: CI Workflows

# CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/printing.yml](.github/workflows/printing.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [NOTICE](NOTICE)
- [SECURITY.md](SECURITY.md)
- [clippy.toml](clippy.toml)
- [crates/fonts/build.rs](crates/fonts/build.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/localization-tr.md](docs/localization-tr.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/shared-pdf.md](docs/shared-pdf.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



## Purpose and Scope

This wiki page details the continuous integration (CI) and release automation workflows for WordCraft, implemented via GitHub Actions. It covers static packaging validation (`packaging-lint.yml`), cross-platform release orchestration and code signing (`release.yml`), Windows on ARM native runner testing (`windows-arm64.yml`), FreeBSD testing (`freebsd.yml`), printing workflow (`printing.yml`), and static analysis configurations for shell scripts (`.shellcheckrc`).

---

## Packaging Lint Workflow

The packaging lint pipeline provides rapid static validation for release configurations, workflow files, shell scripts, PowerShell scripts, desktop metadata, and installer descriptors without requiring a full Rust compilation.

### Key Validation Checks
* **Workflow Syntax:** Verified using `actionlint` [.github/workflows/packaging-lint.yml:24-35]() against GitHub Actions schema specifications.
* **Shell Scripts:** Validated using `shellcheck` across all scripts in the `packaging/` directory [.github/workflows/packaging-lint.yml:37]().
* **PowerShell Scripts:** Parsed via the PowerShell Language Parser (`[System.Management.Automation.Language.Parser]::ParseFile`) to catch syntax errors in Windows packaging scripts [.github/workflows/packaging-lint.yml:39-46]().
* **XML Schema Validation:** Uses `xmllint` to verify WiX installer definitions (`packaging/windows/wordcraft.wxs`), macOS property lists (`packaging/macos/*.plist*`), and Linux metadata files [.github/workflows/packaging-lint.yml:47]().
* **WiX Guardrails:** Enforces that icon identifiers end in `.ico` or `.exe` and scans `wordcraft.wxs` to prevent reuse of installer `UpgradeCode` or component GUIDs belonging to sibling Craft applications [.github/workflows/packaging-lint.yml:47]().
* **Linux Desktop & AppStream Metadata:** Validates `.desktop` files using `desktop-file-validate` and validates AppStream metainfo files using `appstreamcli validate` [.github/workflows/packaging-lint.yml:47]().
* **Flatpak Manifest Consistency:** Executes an embedded Python script to assert structural consistency between `ai.storyteller.wordcraft.yml` and `ai.storyteller.wordcraft.bundle.yml` [.github/workflows/packaging-lint.yml:47]().

```mermaid
graph TD
    Trigger["Push / PR / Dispatch"] --> LintJob["lint (ubuntu-latest)"]
    LintJob --> ActionLint["actionlint"]
    LintJob --> ShellCheck["shellcheck packaging/*.sh"]
    LintJob --> PowerShell["PowerShell AST Parser"]
    LintJob --> XmlLint["xmllint (wxs, plist, xml)"]
    LintJob --> WiXGuard["WiX GUID & Icon Checks"]
    LintJob --> AppStream["desktop-file-validate & appstreamcli"]
    LintJob --> FlatpakPython["Flatpak Manifest Python Assertions"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Title: Packaging Lint Validation Pipeline*

Sources: [.github/workflows/packaging-lint.yml:1-47]()

---

## Release Pipeline and Signing Environment

The release pipeline (`release.yml`) automates the compilation, code signing, notarization, and publication of release artifacts when pushes occur on the `release` branch or via `workflow_dispatch` [.github/workflows/release.yml:1-11](). The `release` job itself is a reusable workflow from `storytold/craft-common-actions/.github/workflows/release.yml@main` [.github/workflows/release.yml:27]().

### Pipeline Jobs
The `release` job orchestrates the entire release process, including:
*   **Version Handling**: It can use a version override from `workflow_dispatch` inputs or default to `Cargo.toml` [.github/workflows/release.yml:8-11]().
*   **Font Dependencies**: Specifies `craft-fonts` at a particular commit `b076417b5880bd4154bd22f00695b1d28c6bea83` for web builds [.github/workflows/release.yml:31-32]().
*   **Code Signing**: Utilizes a comprehensive set of secrets for Apple and Windows code signing, including certificates, passwords, Apple ID, team ID, and Azure signing credentials [.github/workflows/release.yml:35-48](). These secrets are restricted to the GitHub `release` environment. Missing secrets trigger fallback mechanisms that emit warnings but produce unsigned builds, ensuring forks can successfully execute builds [docs/releasing.md:21-23]().

```mermaid
graph TD
    Trigger["Push to 'release' branch / workflow_dispatch"] --> ReleaseJob["release (reusable workflow)"]
    ReleaseJob --> VersionInput["Version Override (inputs.version)"]
    ReleaseJob --> AppName["app-name: wordcraft"]
    ReleaseJob --> AppTitle["app-title: WordCraft"]
    ReleaseJob --> CraftFontsRef["craft-fonts-ref: b076417b5880bd4154bd22f00695b1d28c6bea83"]
    ReleaseJob --> WebCraftFonts["web-craft-fonts: true"]

    subgraph SigningSecrets
        AppleCert["APPLE_CERTIFICATE"]
        AppleCertPass["APPLE_CERTIFICATE_PASSWORD"]
        KeychainPass["KEYCHAIN_PASSWORD"]
        AppleID["APPLE_ID"]
        ApplePass["APPLE_PASSWORD"]
        AppleTeamID["APPLE_TEAM_ID"]
        WindowsCert["WINDOWS_CERTIFICATE"]
        WindowsCertPass["WINDOWS_CERTIFICATE_PASSWORD"]
        AzureTenantID["AZURE_TENANT_ID"]
        AzureClientID["AZURE_CLIENT_ID"]
        AzureClientSecret["AZURE_CLIENT_SECRET"]
        AzureSigningEndpoint["AZURE_SIGNING_ENDPOINT"]
        AzureSigningAccount["AZURE_SIGNING_ACCOUNT"]
        AzureCertProfile["AZURE_CERT_PROFILE"]
    end

    ReleaseJob --> SigningSecrets

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Title: Release Workflow Job Architecture*

Sources: [.github/workflows/release.yml:1-48](), [docs/releasing.md:1-28]()

---

## Windows ARM64 Integration Testing Workflow

The Windows ARM64 workflow (`windows-arm64.yml`) verifies native execution on Windows on ARM hardware [.github/workflows/windows-arm64.yml:1-5](). This workflow runs nightly, on pushes to `release`, and on pull requests that modify `windows-arm64.yml` or `packaging/windows/**` [.github/workflows/windows-arm64.yml:9-18](). It uses a reusable workflow from `storytold/craft-common-actions/.github/workflows/windows-arm64.yml@main` [.github/workflows/windows-arm64.yml:30]().

### Pipeline Structure
The reusable workflow handles the following:
*   **Cross-Compilation**: Compiles WordCraft for `aarch64-pc-windows-msvc` on an x64 runner.
*   **MSI Packaging**: Packages the output into an MSI installer.
*   **Native Installation and Verification**: Installs the MSI on a Windows 11 ARM64 runner, verifies the installed binaries are ARM64, runs the CLI natively, and uninstalls.

```mermaid
graph TD
    Trigger["Nightly / Push to 'release' / PR to packaging/windows"] --> WindowsARM64Job["windows-arm64 (reusable workflow)"]
    WindowsARM64Job --> AppName["app-name: wordcraft"]
    WindowsARM64Job --> AppDir["app-dir: WordCraft"]
    WindowsARM64Job --> InstallPath["install-relative-path: Programs/ArtCraft/WordCraft"]
    WindowsARM64Job --> InstallScope["install-scope: perUser"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Title: Windows ARM64 Cross-Compilation and Execution Data Flow*

Sources: [.github/workflows/windows-arm64.yml:1-35]()

---

## FreeBSD Build and Test Workflow

The FreeBSD workflow (`freebsd.yml`) builds and tests the entire workspace on FreeBSD, running inside a FreeBSD VM on a Linux runner, as GitHub Actions does not natively support FreeBSD runners [.github/workflows/freebsd.yml:1-3](). This workflow runs nightly, on pushes to `release`, and on pull requests that modify `freebsd.yml` or `packaging/env.sh` [.github/workflows/freebsd.yml:9-17](). It uses a reusable workflow from `storytold/craft-common-actions/.github/workflows/freebsd.yml@main` [.github/workflows/freebsd.yml:29]().

### Pipeline Structure
The reusable workflow handles the following:
*   **Environment Setup**: Sets up a FreeBSD VM on a Linux runner.
*   **Font Dependencies**: Checks out `craft-fonts` at a specific commit `b076417b5880bd4154bd22f00695b1d28c6bea83` [.github/workflows/freebsd.yml:31]().
*   **Build and Test**: Compiles and runs tests for the WordCraft workspace within the FreeBSD environment. GPU tests are skipped if the VM lacks a graphics adapter [.github/workflows/freebsd.yml:1-3]().

```mermaid
graph TD
    Trigger["Nightly / Push to 'release' / PR to freebsd.yml or packaging/env.sh"] --> FreeBSDJob["freebsd (reusable workflow)"]
    FreeBSDJob --> CraftFontsRef["craft-fonts-ref: b076417b5880bd4154bd22f00695b1d28c6bea83"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Title: FreeBSD Build and Test Workflow*

Sources: [.github/workflows/freebsd.yml:1-31]()

---

## Printing Workflow

The Printing workflow (`printing.yml`) exercises the native print host and all UI tests across different operating systems. It runs on pull requests and pushes to `main` when relevant files change, and can also be triggered manually via `workflow_dispatch` [.github/workflows/printing.yml:4-23]().

### Pipeline Structure
The workflow defines a `native` job that runs on `ubuntu-24.04`, `windows-latest`, and `macos-latest` [.github/workflows/printing.yml:33-38]().
*   **Checkout**: Checks out the WordCraft repository [.github/workflows/printing.yml:46-48]().
*   **Craft-i18n Checkout**: Checks out `craft-i18n` at the commit specified in `craft-i18n.rev` to ensure consistent internationalization data for tests [.github/workflows/printing.yml:51-53]().
*   **Craft-fonts Checkout**: Checks out `craft-fonts` at commit `b076417b5880bd4154bd22f00695b1d28c6bea83` to provide necessary fonts for UI tests, especially for CJK interface languages [.github/workflows/printing.yml:57-60]().
*   **Environment Setup**: Sets `CRAFT_FONTS_DIR` and `CRAFT_FONTS_REQUIRED` environment variables for the build [.github/workflows/printing.yml:62-66]().
*   **Linux Dependencies**: Installs necessary build and software-rendering dependencies for Linux runners [.github/workflows/printing.yml:68-74]().
*   **Rust Toolchain**: Installs the stable Rust toolchain with `rustfmt`, `clippy`, and `wasm32-unknown-unknown` target [.github/workflows/printing.yml:76-79]().
*   **Cache**: Uses `Swatinem/rust-cache` to speed up builds [.github/workflows/printing.yml:81-83]().
*   **Formatting**: Runs `cargo fmt --all -- --check` to ensure code formatting compliance [.github/workflows/printing.yml:85-86]().
*   **Clippy**: Runs `cargo clippy` for `wordcraft` and `wordcraft-ui-egui` crates with `-D warnings` to enforce strict linting rules [.github/workflows/printing.yml:88-89]().
*   **Native Tests**: Executes `cargo test` for `wordcraft` and `wordcraft-ui-egui` crates [.github/workflows/printing.yml:91-92]().
*   **Browser Compatibility**: On Linux, checks `wordcraft-web` for `wasm32-unknown-unknown` target compatibility [.github/workflows/printing.yml:94-95]().

```mermaid
graph TD
    Trigger["PR / Push to 'main' / workflow_dispatch"] --> NativeJob["native (matrix: ubuntu, windows, macos)"]

    NativeJob --> CheckoutRepo["actions/checkout"]
    NativeJob --> CheckoutI18n["checkout-craft-i18n"]
    NativeJob --> CheckoutFonts["checkout-craft-fonts@b076417b5880bd4154bd22f00695b1d28c6bea83"]
    NativeJob --> SetFontEnv["Set CRAFT_FONTS_DIR/REQUIRED"]

    subgraph LinuxSpecific[Linux Only]
        LinuxSpecific --> InstallDeps["apt-get install (pkg-config, libxkbcommon-dev, etc.)"]
    end

    NativeJob --> RustToolchain["dtolnay/rust-toolchain (stable, rustfmt, clippy, wasm32)"]
    NativeJob --> RustCache["Swatinem/rust-cache"]
    NativeJob --> Formatting["cargo fmt --check"]
    NativeJob --> Clippy["cargo clippy -p wordcraft -p wordcraft-ui-egui"]
    NativeJob --> NativeTests["cargo test -p wordcraft -p wordcraft-ui-egui"]
    NativeJob --> BrowserCompat["cargo check -p wordcraft-web --target wasm32-unknown-unknown (Linux only)"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Title: Printing Workflow Execution Flow*

Sources: [.github/workflows/printing.yml:1-95]()

---

## Shellcheck Configuration and Script Quality

Shell scripts across the repository are governed by `.shellcheckrc` [:.shellcheckrc:1-4](), which establishes workspace-wide rules for static script analysis.

### Configuration Directives
* `source-path=SCRIPTDIR`: Instructs `shellcheck` to resolve sourced helper scripts relative to the directory of the script currently being analyzed.
* `external-sources=true`: Permits analysis tools to follow dynamic or external source references such as `packaging/env.sh`.

```mermaid
graph TD
    ShellScript["packaging/*.sh"] --> ShellCheckTool["shellcheck Linter"]
    ShellCheckConfig[".shellcheckrc"] -->|Defines source-path & external-sources| ShellCheckTool
    ShellCheckTool --> Output["Lint Pass / Error Report"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Title: Shell Script Linting Integration*

Sources: [.shellcheckrc:1-3]()

---

# Page: Platform Packaging

# Platform Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [craft-i18n.rev](craft-i18n.rev)
- [packaging/env.sh](packaging/env.sh)
- [packaging/linux/flatpak-bundle.sh](packaging/linux/flatpak-bundle.sh)
- [packaging/linux/flatpak-oci.sh](packaging/linux/flatpak-oci.sh)
- [packaging/linux/flatpak/ai.storyteller.wordcraft.bundle.yml](packaging/linux/flatpak/ai.storyteller.wordcraft.bundle.yml)
- [packaging/linux/flatpak/ai.storyteller.wordcraft.yml](packaging/linux/flatpak/ai.storyteller.wordcraft.yml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/macos/dmg/README.md](packaging/macos/dmg/README.md)
- [packaging/macos/dmg/background.svg](packaging/macos/dmg/background.svg)
- [packaging/macos/dmg/background.tiff](packaging/macos/dmg/background.tiff)
- [packaging/macos/dmg/dmg-layout.DS_Store](packaging/macos/dmg/dmg-layout.DS_Store)
- [packaging/macos/dmg/generate.py](packaging/macos/dmg/generate.py)
- [packaging/macos/import-cert.sh](packaging/macos/import-cert.sh)
- [packaging/macos/package.sh](packaging/macos/package.sh)
- [packaging/web/package.sh](packaging/web/package.sh)
- [packaging/windows/INSTALLATION.md](packaging/windows/INSTALLATION.md)
- [packaging/windows/check-install-policy.ps1](packaging/windows/check-install-policy.ps1)
- [packaging/windows/install-policy.json](packaging/windows/install-policy.json)
- [packaging/windows/install-policy.wxi](packaging/windows/install-policy.wxi)
- [packaging/windows/package.ps1](packaging/windows/package.ps1)
- [packaging/windows/sign.ps1](packaging/windows/sign.ps1)
- [packaging/windows/test-install-policy.ps1](packaging/windows/test-install-policy.ps1)
- [packaging/windows/test-packaging-script.ps1](packaging/windows/test-packaging-script.ps1)
- [packaging/windows/wordcraft.wxs](packaging/windows/wordcraft.wxs)

</details>





This page details the multi-platform packaging, signing, notarization, and distribution pipeline for WordCraft. It covers scripts and manifests used to turn compiled Rust binaries and web assets into production-ready release artifacts across macOS, Windows, Linux, and web browsers.

Sources: `packaging/macos/package.sh:1-29`, `packaging/windows/package.ps1:1-21`, `packaging/linux/package.sh:1-15`, `packaging/web/package.sh:1-10` [()]

---

## 1. Packaging Architecture and Cross-Platform Matrix

WordCraft targets desktop, server/CLI, and browser environments. Release automation orchestrates platform-specific packaging scripts located in the `packaging/` directory.

| Platform | Target Architectures | Formats Produced | Packaging Engine / Tool |
| :--- | :--- | :--- | :--- |
| **macOS** | `universal`, `aarch64`, `x86_64` | `.dmg`, CLI `.zip` | `package.sh`, `hdiutil`, `codesign`, `notarytool` [packaging/macos/package.sh:1-159]() |
| **Windows** | `x64`, `x86`, `arm64` | `.msi`, Portable `.zip` | `package.ps1`, WiX v5 (`wix`), `signtool` [packaging/windows/package.ps1:1-131]() |
| **Linux** | `x86_64`, `aarch64` | `.AppImage`, `.deb`, `.rpm`, `.tar.gz`, `.flatpak` | `package.sh`, `nfpm`, `appimagetool`, `flatpak-builder` [packaging/linux/package.sh:1-140](), [packaging/linux/flatpak-bundle.sh:1-72]() |
| **Web** | `wasm32-unknown-unknown` | Static site `.zip` | `package.sh`, `Trunk` [packaging/web/package.sh:1-39]() |

```mermaid
graph TD
    Root["Workspace Root"] --> Mac["packaging/macos/package.sh"]
    Root --> Win["packaging/windows/package.ps1"]
    Root --> Lin["packaging/linux/package.sh"]
    Root --> Web["packaging/web/package.sh"]

    Mac --> DMG["WordCraft.app & .dmg"]
    Win --> MSI["WiX MSI Installer"]
    Lin --> AppImg["AppImage & deb/rpm/flatpak"]
    Web --> WebZip["WASM Static ZIP"]
  
    subCode1["package.sh"] -.-> Mac
    subCode2["package.ps1"] -.-> Win
    subCode3["package.sh"] -.-> Lin
    subCode4["package.sh"] -.-> Web
```
*Figure 1: Platform packaging script dispatch from repository root.*

Sources: `packaging/macos/package.sh:1-45`, `packaging/windows/package.ps1:1-13`, `packaging/linux/package.sh:1-10`, `packaging/web/package.sh:1-8` [()]

---

## 2. macOS App Bundle, DMG, and Notarization

The macOS packaging script `packaging/macos/package.sh` builds universal or architecture-specific binaries, structures `WordCraft.app`, signs with hardened runtimes, builds a drag-and-drop DMG, and notarizes the artifacts.

### 2.1. App Bundle Assembly and Signing

The script builds `wordcraft` and `wordcraft-cli`, combining binaries via `lipo` when targeting `universal` builds [packaging/macos/package.sh:57-71](). It constructs the `WordCraft.app` directory structure [packaging/macos/package.sh:100-112]():

- `Contents/MacOS/WordCraft`: Main executable.
- `Contents/Resources/WordCraft.icns`: App icon [packaging/macos/package.sh:105]().
- `Contents/Info.plist`: Generated from `Info.plist.in` injecting version metadata and document types [packaging/macos/package.sh:108-111](), [packaging/macos/Info.plist.in:1-71]().
- `Contents/PkgInfo`: Standard `APPL????` signature [packaging/macos/package.sh:112]().

Code signing uses the hardened runtime (`--options runtime`) with empty entitlements (`entitlements.plist`) because WordCraft is pure Rust and executes no dynamic or unsigned code [packaging/macos/package.sh:116-118](), [packaging/macos/entitlements.plist:1-9]().

```mermaid
sequenceDiagram
    participant Bash as package.sh
    participant Cargo as cargo build
    participant Bundle as WordCraft.app
    participant Sign as codesign
    participant Notary as notarytool

    Bash->>Cargo: Build release binaries (aarch64/x86_64)
    Cargo-->Bash: Compiled binaries
    Bash->>Bundle: Assemble Contents/MacOS and Resources
    Bash->>Sign: codesign --options runtime --entitlements entitlements.plist
    Note over Sign: Inner executable signed first, then bundle
    alt Notarization Enabled
        Bash->>Notary: submit DMG/App zip for notarization
        Notary--<Bash: Accepted status
        Bash->>Sign: xcrun stapler staple
    end
```
*Figure 2: macOS build, bundle assembly, and notarization pipeline.*

Sources: `packaging/macos/package.sh:57-126`, `packaging/macos/Info.plist.in:1-72`, `packaging/macos/entitlements.plist:1-10` [()]

### 2.2. DMG Layout Generation

DMG creation bypasses mounted device flakiness by using `hdiutil makehybrid` and `hdiutil convert` [packaging/macos/package.sh:139-144](). The background image and Finder window properties (`.DS_Store`) are deterministically generated by `packaging/macos/dmg/generate.py` using `resvg` and `PIL` [packaging/macos/dmg/generate.py:38-148](). This script embeds a fixed creation date and 16-color quantized TIFF background to ensure reproducible build outputs [packaging/macos/dmg/generate.py:31-61]().

Sources: `packaging/macos/package.sh:128-152`, `packaging/macos/dmg/generate.py:1-158` [()]

---

## 3. Windows WiX MSI and Portable ZIP Packaging

Windows release packaging is driven by `packaging/windows/package.ps1` [packaging/windows/package.ps1:1-131](). 

### 3.1. Compilation and PE Header Validation

The script forces static linking of the C runtime (`+crt-static`) via Cargo environment variables so neither the installer nor the portable ZIP requires the Visual C++ redistributable [packaging/windows/package.ps1:58-66](). 

Before packaging, `Get-PeHeader` inspects the Portable Executable (PE) headers of `wordcraft.exe` and `wordcraft-cli.exe` to verify:
1. **Machine COFF header**: Matches the target architecture (`0x8664` for x64, `0x14C` for x86, `0xAA64` for ARM64) [packaging/windows/package.ps1:74-82]().
2. **Subsystem**: `wordcraft.exe` must have subsystem `2` (Windows GUI, preventing console window spawning), while `wordcraft-cli.exe` must have subsystem `3` (Console) [packaging/windows/package.ps1:74-85]().

```mermaid
graph TD
    Binaries["Compiled .exe files"] --> Check["Get-PeHeader validation"]
    Check --> Mach{"Machine ID matches Arch?"}
    Mach -- No --> Fail1[Throw Build Error]
    Mach -- Yes --> Sub{"Subsystem check"}
    Sub --> GUI["wordcraft.exe -> Subsystem 2 (GUI)"]
    Sub --> CLI["wordcraft-cli.exe -> Subsystem 3 (Console)"]
    GUI --> Wix["WiX v5 MSI Build (wordcraft.wxs)"]
    CLI --> Zip["Portable ZIP Compression"]
```
*Figure 3: PE Header validation workflow in `package.ps1`.*

Sources: `packaging/windows/package.ps1:58-91` [()]

### 3.2. WiX v5 MSI and Code Signing

MSI installers are compiled using WiX v5 (`wix build`) referencing `packaging/windows/wordcraft.wxs` with product versions extracted from `Cargo.toml` [packaging/windows/package.ps1:94-99](). Code signing for both executables and the resulting MSI is delegated to `packaging/windows/sign.ps1` using Windows `signtool.exe` if signing credentials are provided [packaging/windows/package.ps1:91-102]().

The WiX configuration in `packaging/windows/wordcraft.wxs` defines the installer's behavior:
- **Upgrade Code**: `075497F9-E861-45D0-9C7F-A74F8C34E6BA` ensures proper upgrades and prevents side-by-side installations of the same product [packaging/windows/wordcraft.wxs:6]().
- **UI**: Uses `WixUI_Minimal` for welcome, license, progress, and finish pages. The license text is generated from `LICENSE-MIT` and `LICENSE-APACHE` [packaging/windows/package.ps1:116-131](), [packaging/windows/wordcraft.wxs:25]().
- **Launch on Finish**: The finish page offers to launch WordCraft, implemented via `WixShellExec` [packaging/windows/wordcraft.wxs:26-33]().
- **Installation Directory**: Defaults to `ProgramFiles6432Folder\ArtCraft\WordCraft` for machine-wide installs and `LocalAppDataFolder\Programs\ArtCraft\WordCraft` for per-user installs [packaging/windows/wordcraft.wxs:35-38](), [packaging/windows/install-policy.wxi:33-40]().
- **File Associations**: Registers `ProgId`s for various document types (`.docx`, `.docm`, `.dotx`, `.dotm`, `.rtf`, `.odt`, `.md`, `.txt`) and sets `Capabilities` for WordCraft to appear in "Default apps" settings [packaging/windows/wordcraft.wxs:70-149](). This allows WordCraft to show in "Open with" menus but does not automatically take over file types.
- **Registry Entries**: Creates `HKMU\Software\Microsoft\Windows\CurrentVersion\App Paths\wordcraft.exe` and `HKMU\Software\WordCraft` for installation path and application registration [packaging/windows/wordcraft.wxs:66-67]().

### 3.3. Installation Policy and Testing

The installation policy is defined in `packaging/windows/install-policy.json` and enforced by `packaging/windows/check-install-policy.ps1` [packaging/windows/check-install-policy.ps1:1-123](). This PowerShell script uses Windows Installer's safe session (`OpenPackage` option 1) to verify the compiled MSI's behavior without actually installing it. It checks:
- **Scope**: Ensures new packages default to per-user dual-scope context (`ALLUSERS='2'`, `MSIINSTALLPERUSER='1'`) [packaging/windows/check-install-policy.ps1:81-83]().
- **Upgrade Identity**: Verifies the `UpgradeCode` matches the policy [packaging/windows/check-install-policy.ps1:84]().
- **Installation Folders**: Confirms the app installs under the `ArtCraft` suite folder within `ProgramFilesFolder` or `ProgramFiles64Folder` [packaging/windows/check-install-policy.ps1:86-96]().
- **Duplicate Installation Guards**: Checks conditions (`CRAFT_USER_DIR`, `CRAFT_MACHINE_DIR`) that prevent installing a per-user copy if a machine-wide copy exists, and vice-versa [packaging/windows/check-install-policy.ps1:97-118]().

The `packaging-lint` GitHub Action includes a job `windows-install-policy` that runs `test-install-policy.ps1` to build non-executable MSI metadata fixtures and then validates them against the policy using `check-install-policy.ps1` [packaging/windows/test-install-policy.ps1:1-55](), [.github/workflows/packaging-lint.yml:25-47]().

```mermaid
graph TD
    PolicyJSON["install-policy.json"] --> CheckPolicy["check-install-policy.ps1"]
    TestPolicy["test-install-policy.ps1"] --> BuildMSI["wix build (metadata-only)"]
    BuildMSI --> CheckPolicy
    CheckPolicy --> Pass["Policy checks passed"]
    CheckPolicy --> Fail["Policy checks failed"]

    subgraph Windows Installer Policy Enforcement
        CheckPolicy
    end
```
*Figure 4: Windows Installer Policy Validation.*

Sources: `packaging/windows/package.ps1:93-131`, `packaging/windows/wordcraft.wxs:1-150`, `packaging/windows/install-policy.wxi:1-72`, `packaging/windows/check-install-policy.ps1:1-123`, `packaging/windows/test-install-policy.ps1:1-55`, `.github/workflows/packaging-lint.yml:25-47` [()]

---

## 4. Linux FHS Staging, AppImage, and Flatpak

Linux packaging builds an FHS-compliant directory hierarchy, producing `.tar.gz`, `.deb`, `.rpm`, `.AppImage`, and `.flatpak` distributions [packaging/linux/package.sh:1-140](), [packaging/linux/flatpak-bundle.sh:1-72]().

### 4.1. FHS Tree Staging and AppImage Generation

The `package.sh` script stages binaries, desktop files, MIME XML definitions, MetaInfo XML, and hicolor icons into `$STAGE/usr/` [packaging/linux/package.sh:52-65](). It validates desktop files and appstream metainfo if validators are present [packaging/linux/package.sh:66-71]().

AppImages are compiled using `appimagetool` [packaging/linux/package.sh:105-135](). The script embeds update information (`UPDATE_INFO`) pointing to GitHub releases (`gh-releases-zsync`) and generates a delta-update `.zsync` file if `zsyncmake` is available [packaging/linux/package.sh:124-135]().

```mermaid
sequenceDiagram
    participant Script as package.sh
    participant Stage as FHS Stage (/usr)
    participant Tool as appimagetool
    participant Dist as Output Directory

    Script->>Stage: Install binaries, desktop, icons, metainfo
    Script->>Tool: Invoke appimagetool on AppDir
    Note over Tool: Embeds static runtime & AppRun symlink
    Tool->>Dist: Write wordcraft-<version>-linux-<arch>.AppImage
    Tool->>Dist: Write .zsync delta update file
```
*Figure 5: Linux FHS tree staging and AppImage generation.*

Sources: `packaging/linux/package.sh:52-136` [()]

### 4.2. Debian/RPM Packaging with `nfpm` and Flatpak Bundles

- **Debian / RPM**: Generated using `nfpm` via `nfpm.yaml` configuration utilizing the staged FHS tree [packaging/linux/package.sh:84-93]().
- **Flatpak**: Flatpak distributions are provided via two manifests:
  - `packaging/linux/flatpak/ai.storyteller.wordcraft.yml`: From-source Flathub manifest with vendored cargo sources [packaging/linux/flatpak/ai.storyteller.wordcraft.yml:1-67](). This manifest uses `CARGO_NET_OFFLINE: 'true'` and `CRAFT_I18N_DIR` to ensure an offline build with embedded translations [packaging/linux/flatpak/ai.storyteller.wordcraft.yml:98-102]().
  - `packaging/linux/flatpak/ai.storyteller.wordcraft.bundle.yml`: Single-file release bundle manifest repackaging the pre-built Linux tarball [packaging/linux/flatpak/ai.storyteller.wordcraft.bundle.yml:1-50](). This manifest is used for GitHub release bundles and avoids recompiling Rust within `flatpak-builder` [packaging/linux/flatpak/ai.storyteller.wordcraft.bundle.yml:3-10]().
  - `flatpak-bundle.sh`: Automation script to build, install, and smoke-test Flatpak bundles locally [packaging/linux/flatpak-bundle.sh:1-72]().

Both Flatpak manifests configure sandbox permissions (`finish-args`) including Wayland/X11 display sockets, DRI GPU access for `wgpu`, and document portal file system permissions. They also grant access to CUPS sockets and Avahi for printing functionality [packaging/linux/flatpak/ai.storyteller.wordcraft.yml:20-35](), [packaging/linux/flatpak/ai.storyteller.wordcraft.bundle.yml:19-45](). A `cups-client` module is included to provide `lpstat`, `lp`, and `lpoptions` tools, statically linked against `libcups` [packaging/linux/flatpak/ai.storyteller.wordcraft.yml:50-93](), [packaging/linux/flatpak/ai.storyteller.wordcraft.bundle.yml:52-95]().

```mermaid
graph TD
    Tarball["wordcraft-<version>-linux-<arch>.tar.gz"] --> FlatpakBundleScript["flatpak-bundle.sh"]
    FlatpakBundleScript --> FlatpakManifest["ai.storyteller.wordcraft.bundle.yml"]
    FlatpakManifest --> FlatpakBuilder["flatpak-builder"]
    FlatpakBuilder --> FlatpakRepo["Flatpak Repository"]
    FlatpakRepo --> FlatpakBundle["wordcraft-<version>-linux-<arch>.flatpak"]
    FlatpakBundleScript --> TestInstall["flatpak install --user"]
    TestInstall --> SmokeTest["flatpak run --command=wordcraft-cli"]

    subgraph Flatpak Build Process
        FlatpakBundleScript
        FlatpakManifest
        FlatpakBuilder
        FlatpakRepo
        FlatpakBundle
        TestInstall
        SmokeTest
    end
```
*Figure 6: Flatpak Bundle Generation and Testing.*

Sources: `packaging/linux/package.sh:83-93()`, `packaging/linux/flatpak/ai.storyteller.wordcraft.yml:1-126()`, `packaging/linux/flatpak/ai.storyteller.wordcraft.bundle.yml:1-110()`, `packaging/linux/flatpak-bundle.sh:1-81()` [()]

---

## 5. Web Packaging (WASM)

The web frontend (`apps/wordcraft-web`) is packaged by `packaging/web/package.sh` [packaging/web/package.sh:1-39]().

The script verifies that Trunk has compiled the WebAssembly application into `dist/web/` [packaging/web/package.sh:14-20](). It checks `index.html` to ensure all asset paths are relative (`./`), preventing breakage when hosted under sub-paths [packaging/web/package.sh:21-25](). It bundles the compiled static site along with sample server configuration files (`_headers`, `.htaccess`) and documentation into `wordcraft-web-<version>.zip` [packaging/web/package.sh:27-39]().

Sources: `packaging/web/package.sh:1-40` [()]

---

# Page: Assets, Licensing and Attribution

# Assets, Licensing and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/printing.yml](.github/workflows/printing.yml)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [contributors/people.toml](contributors/people.toml)
- [crates/ui-egui/build.rs](crates/ui-egui/build.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/credits.rs](crates/ui-egui/src/credits.rs)
- [crates/ui-egui/src/i18n/audit.rs](crates/ui-egui/src/i18n/audit.rs)
- [crates/ui-egui/src/i18n/tests.rs](crates/ui-egui/src/i18n/tests.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/contributors.md](docs/contributors.md)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/localization-tr.md](docs/localization-tr.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/shared-pdf.md](docs/shared-pdf.md)

</details>



## Purpose and Scope
This page details the organization, licensing constraints, attribution policies, and verification mechanisms for all non-code assets within the WordCraft repository. This includes application icons, typography fonts, hyphenation data, packaging graphics, and generated-in-code UI primitives. Strict compliance with these policies is programmatically enforced by build automation tools.

Sources: [ATTRIBUTION.md:1-6](), [NOTICE:1-14]()

---

## 1. Asset Tree Layout and Inventory

WordCraft segregates non-code resources into two primary directories: `assets/` for core application resources (fonts, icons, hyphenation patterns) and `packaging/` for platform-specific distribution artwork.

| Directory / Path | Sub-components | Description |
|---|---|---|
| `assets/fonts/` | `Inter-*.ttf`, `JetBrainsMono-*.ttf`, `OFL-*.txt` | Open-source typefaces and SIL OFL 1.1 license texts [ATTRIBUTION.md:29-35]() |
| `assets/hyphenation/` | `en-us.pat`, `en-us.dic` | Liang hyphenation rules and Moby Hyphenator II word lists [NOTICE:23-25]() |
| `assets/app-icon/` | `wordcraft.svg`, `.ico`, `.icns`, `hicolor/` | Scalable vector graphic app icons and rasterized variants [ATTRIBUTION.md:13-28]() |
| `packaging/macos/dmg/` | `background.svg`, `background.tiff`, `generate.py` | macOS DMG window layout artwork and generation script [ATTRIBUTION.md:14-15]() |

### Asset Architecture and Entity Mapping
The following diagram maps the logical asset domains to their concrete filesystem entities and code modules.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Application Typography"] --> B["Hyphenation and Proofing"]
        C["Platform Icons and Branding"] --> D["DMG Installation Artwork"]
    end

    subgraph "Code Entity Space"
        E["assets/fonts/Inter-Regular.ttf"]
        F["assets/hyphenation/en-us.dic"]
        G["assets/app-icon/wordcraft.svg"]
        H["packaging/macos/dmg/background.svg"]
        I["crates/ui-egui/src/icons.rs"]
    end

    A --> E
    B --> F
    C --> G
    C --> I
    D --> H

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [ATTRIBUTION.md:9-35](), [NOTICE:23-25]()

---

## 2. Licensing Policy and NOTICE Compliance

WordCraft enforces strict licensing hygiene across all binary distributions and source control artifacts.

### Mandatory Policies
1. **No Proprietary Assets:** The repository contains **no Microsoft, Adobe, Avid, or Autodesk** iconography, images, templates, themes, clip art, or proprietary fonts [ATTRIBUTION.md:5]().
2. **Open Licenses Only:** Every asset must be original work, public domain/CC0, or distributed under an OSI-approved or open-content license (such as SIL OFL 1.1) [ATTRIBUTION.md:3]().
3. **Brand Restrictions:** ArtCraft brand files located in `docs/brand/` are proprietary trademarks used under `docs/brand/LICENSE-brand.txt` and are excluded from open-source distribution licenses [NOTICE:6-8]().

### License Distribution Summary
*   **Code & Generated UI:** Licensed under the MIT License or Apache License, Version 2.0 (dual-licensed) [NOTICE:1-4]().
*   **Fonts:** Source Sans 3, Source Serif 4, Inter, and JetBrains Mono are licensed under the SIL Open Font License 1.1 [NOTICE:15-17]().
*   **Hyphenation Data:** `assets/hyphenation/en-us.dic` is derived from Grady Ward's Moby Hyphenator II (Public Domain, Project Gutenberg eBook #3204) [NOTICE:23-25](). The hyphenation patterns (`language-data/en-us/hyphenation.pat`) were trained from it and are released as CC0-1.0 [NOTICE:25](). Other hyphenation patterns (e.g., Polish, Portuguese) are under MIT or BSD 3-Clause licenses [NOTICE:90-113]().
*   **Spelling Dictionaries:** English spelling dictionaries are from SCOWL rel-2026.02.25 Hunspell dictionaries, bundled unmodified, with their upstream notices included [NOTICE:26-89]().

Sources: [ATTRIBUTION.md:1-6](), [NOTICE:1-113]()

---

## 3. Asset Verification Task

To prevent drift between actual repository contents and legal attributions, WordCraft features a validation routine integrated into the development workflow via `cargo xtask` [ATTRIBUTION.md:3]().

### Verification Data Flow
The asset verification task parses `ATTRIBUTION.md`, scans the filesystem for tracked non-code assets, and asserts that every file has an explicit table entry. This task is part of the continuous integration (`cargo xtask ci`) [docs/architecture.md:62]().

```mermaid
graph TD
    subgraph "Verification Pipeline"
        J["cargo xtask ci"] --> K["cargo xtask assets"]
        K --> L["Scan ATTRIBUTION.md Table"]
        K --> M["Scan assets/ and packaging/ Trees"]
        L & M --> N{"Files Match Table?"}
        N -- "Yes" --> O["Exit Code 0: Success"]
        N -- "No" --> P["Exit Code 1: Missing Asset Attribution Error"]
    end

    style J fill:#fff,stroke:#000,stroke-width:1px
    style K fill:#fff,stroke:#000,stroke-width:1px
    style L fill:#fff,stroke:#000,stroke-width:1px
    style M fill:#fff,stroke:#000,stroke-width:1px
    style N fill:#fff,stroke:#000,stroke-width:1px
    style O fill:#fff,stroke:#000,stroke-width:1px
    style P fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [ATTRIBUTION.md:3](), [docs/architecture.md:62]()

---

## 4. Generated-in-Code Art and Assets

Certain graphical elements and templates do not require static file entries in `ATTRIBUTION.md` because they are procedurally generated within the codebase:

*   **UI Icons:** The complete vector icon set rendered in the user interface is programmatically defined in `crates/ui-egui/src/icons.rs` [ATTRIBUTION.md:7]().
*   **Sample Documents:** Built-in document templates and initializers reside in `crates/engine/src/sample.rs` [ATTRIBUTION.md:7]().
*   **Themes and Design Palettes:** Color systems, table structures, and style previews are defined dynamically in `crates/engine/src/cmd/design.rs` [ATTRIBUTION.md:7]().
*   **Contributors List:** The list of contributors displayed in the About window is generated from `contributors/people.toml` and GitHub data [contributors/people.toml:1-15](), [docs/contributors.md:1-10]().

Sources: [ATTRIBUTION.md:7](), [contributors/people.toml:1-15](), [docs/contributors.md:1-10]()

---

# Page: Diagnostics: Logging and Graphics Backends

# Diagnostics: Logging and Graphics Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/wordcraft/Cargo.toml](apps/wordcraft/Cargo.toml)
- [apps/wordcraft/src/control_server.rs](apps/wordcraft/src/control_server.rs)
- [apps/wordcraft/src/graphics.rs](apps/wordcraft/src/graphics.rs)
- [apps/wordcraft/src/logging.rs](apps/wordcraft/src/logging.rs)
- [apps/wordcraft/src/logging/tests.rs](apps/wordcraft/src/logging/tests.rs)
- [apps/wordcraft/src/main.rs](apps/wordcraft/src/main.rs)
- [apps/wordcraft/src/print.rs](apps/wordcraft/src/print.rs)
- [crates/docbin/src/metadata.rs](crates/docbin/src/metadata.rs)
- [crates/docbin/src/tests/metadata.rs](crates/docbin/src/tests/metadata.rs)
- [crates/engine/src/print.rs](crates/engine/src/print.rs)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/print_page.rs](crates/ui-egui/src/print_page.rs)
- [crates/ui-egui/src/printing.rs](crates/ui-egui/src/printing.rs)
- [crates/ui-egui/tests/it/native_print.rs](crates/ui-egui/tests/it/native_print.rs)
- [docs/hardware-parity.md](docs/hardware-parity.md)

</details>





This page covers the diagnostic subsystems of the WordCraft desktop application, focusing on the logging infrastructure (`AppLogger`, log rotation, and the redacting panic hook) as well as graphics backend selection via `wgpu` and the `WGPU_BACKEND` environment variable override [apps/wordcraft/src/logging.rs:1-23](), [apps/wordcraft/src/graphics.rs:1-16]().

---

## 1. Desktop App Logger and Rotation

Without an active logger, diagnostic messages such as unreadable `.docx` parts, omitted PDF fonts, or encoding errors would be lost, particularly when launched from a desktop environment without an attached terminal [apps/wordcraft/src/logging.rs:1-9](). The desktop application writes logs to `<settings dir>/logs/wordcraft.log`, maintaining a rotating history of previous runs [apps/wordcraft/src/logging.rs:5-9]().

### Log Rotation and File Sinking

Log files are rotated upon startup via `logging::rotate` [apps/wordcraft/src/logging.rs:136-144](). The active log file (`wordcraft.log`) is shifted to `wordcraft.1.log`, and `wordcraft.1.log` is shifted to `wordcraft.2.log` (determined by `KEEP = 2`), dropping older files [apps/wordcraft/src/logging.rs:33-35](), [apps/wordcraft/src/logging.rs:138-143](). 

To prevent runaway disk consumption, the log file enforces a maximum size constraint (`MAX_FILE_BYTES = 16 * 1024 * 1024`) [apps/wordcraft/src/logging.rs:36-37](). Log records generated before the settings directory is resolved are buffered in a memory vector (`MAX_PENDING = 512`) and flushed once the file sink is attached [apps/wordcraft/src/logging.rs:16-18](), [apps/wordcraft/src/logging.rs:38-39]().

### Filtering and Directives

The logging filter parses `RUST_LOG`-style directives using `Filter::parse` [apps/wordcraft/src/logging.rs:43-71](). If `RUST_LOG` is unset or empty, the built-in default filter `DEFAULT_FILTER` (`"warn,wordcraft*=info"`) is applied, setting default errors/warnings while ensuring WordCraft internal crates log at `info` level [apps/wordcraft/src/logging.rs:40-41]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        AppStart["Application Startup"]
        LogMessage["Log Message Emitted"]
        RotationCheck["Log Rotation Check"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Main["main.rs"] -->|Calls| Rotate["logging::rotate()"]
        Rotate -->|Renames/Creates| LogFile["wordcraft.log"]
        LogMessage -->|Captured by| SinkStruct["logging::Sink"]
        SinkStruct -->|Buffers if uninitialized| PendingQueue["Sink::pending (MAX_PENDING)"]
        SinkStruct -->|Writes to| LogFile
        FilterParse["logging::Filter::parse()"] -->|Applies| DefaultFilter["DEFAULT_FILTER"]
    end

    AppStart --> Main
    RotationCheck --> Rotate
    LogMessage --> SinkStruct

    style Main fill:#fff,stroke:#000,stroke-width:1px
    style Rotate fill:#fff,stroke:#000,stroke-width:1px
    style LogFile fill:#fff,stroke:#000,stroke-width:1px
    style SinkStruct fill:#fff,stroke:#000,stroke-width:1px
    style PendingQueue fill:#fff,stroke:#000,stroke-width:1px
    style FilterParse fill:#fff,stroke:#000,stroke-width:1px
    style DefaultFilter fill:#fff,stroke:#000,stroke-width:1px
```

Title: Logging Data Flow and Rotation Architecture
Sources: [apps/wordcraft/src/logging.rs:1-144]()

---

## 2. Redacting Panic Hook

The logging module installs a custom panic hook via `install_panic_hook` to capture unhandled panics—whether intercepted by execution guards or reaching the top-level thread boundary [apps/wordcraft/src/logging.rs:21-23](). 

To protect user privacy and avoid leaking document content into crash logs, the panic formatter redacts any text enclosed within backticks (` ` `) in the panic message, as backtick-delimited slices frequently contain snippets of user-authored text [apps/wordcraft/src/logging.rs:21-23]().

Sources: [apps/wordcraft/src/logging.rs:21-23]()

---

## 3. Graphics Backend Selection and WGPU_BACKEND Override

On Windows systems, initializing `wgpu` with default settings (`PRIMARY | GL`) can trigger immediate driver crashes inside proprietary OpenGL modules (such as AMD's `atio6axx.dll`) prior to adapter selection or Rust error-handling execution [apps/wordcraft/src/graphics.rs:8-13](). 

### Window Graphics Configuration

To circumvent driver-level initialization faults, `graphics::configure` intercepts the `NativeOptions` structure before `eframe` or `wgpu` initializes any rendering context [apps/wordcraft/src/graphics.rs:1-16](). 

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        AppBoot["Native App Boot"]
        BackendOverride["Environment Override WGPU_BACKEND"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Boot["main.rs"] -->|Passes NativeOptions| Configure["graphics::configure()"]
        Configure -->|Inspects WgpuSetup| WgpuSetupMatch["WgpuSetup::CreateNew"]
        WgpuSetupMatch -->|Checks override| BackendCheck["backend_override.unwrap_or(Backends::DX12)"]
        BackendOverride -->|Provides value to| BackendCheck
        BackendCheck -->|Sets backends on| InstanceDesc["instance_descriptor.backends"]
    end

    AppBoot --> Boot
    BackendOverride --> Configure

    style Boot fill:#fff,stroke:#000,stroke-width:1px
    style Configure fill:#fff,stroke:#000,stroke-width:1px
    style WgpuSetupMatch fill:#fff,stroke:#000,stroke-width:1px
    style BackendCheck fill:#fff,stroke:#000,stroke-width:1px
    style InstanceDesc fill:#fff,stroke:#000,stroke-width:1px
```

Title: Graphics Backend Selection and WGPU Override Flow
Sources: [apps/wordcraft/src/graphics.rs:1-47]()

By default on Windows, backend selection is restricted strictly to DirectX 12 (`Backends::DX12`) unless an explicit override (such as `WGPU_BACKEND` via `Backends::from_env()`) specifies alternative backends [apps/wordcraft/src/graphics.rs:7-14]().

### DirectX 12 Compiler Selection

The `dx12_compiler` function determines the DirectX 12 shader compiler to use. By default, it selects FXC (`d3dcompiler_47.dll`), which is part of Windows. This default is chosen because `wgpu`'s default (`Auto`) often uses DXC, which can lead to compilation failures if `dxcompiler.dll` and `dxil.dll` are not correctly paired and signed, causing the application to exit before the first frame [apps/wordcraft/src/graphics.rs:94-108](). The `WGPU_DX12_COMPILER` environment variable can override this selection [apps/wordcraft/src/graphics.rs:94-108]().

### Hardware Parity Notes

The `docs/hardware-parity.md` document provides a detailed overview of hardware compatibility and parity with Microsoft Word. Specifically concerning GPU rendering, WordCraft uses `wgpu` with `vello_cpu` rasterizer for pixel-aligned text [docs/hardware-parity.md:16]().

On Windows, DirectX 12 is the default graphics backend. If DirectX 12 lacks a GPU driver or on 32-bit systems, it falls back to OpenGL [docs/hardware-parity.md:16](). A known issue is a startup crash on Intel UHD graphics [docs/hardware-parity.md:16](). The `graphics::choose_backends` function implements this fallback logic:
- If `WGPU_BACKEND` is set, it takes precedence [apps/wordcraft/src/graphics.rs:64-65]().
- On 32-bit Windows, only OpenGL is used due to DirectX 12 pipeline creation issues [apps/wordcraft/src/graphics.rs:67-68]().
- If DirectX 12 is available and offers a usable hardware GPU, DirectX 12 is preferred [apps/wordcraft/src/graphics.rs:70-72]().
- If DirectX 12 only offers WARP (software rasterizer), both DirectX 12 and OpenGL are enabled, with `wgpu` preferring any hardware GPU [apps/wordcraft/src/graphics.rs:73-75]().
- If no DirectX 12 adapter is found or only unusable GPUs are present, OpenGL is used exclusively [apps/wordcraft/src/graphics.rs:76-79]().

On macOS, `wgpu`'s indirect-call validation compute shaders can cause crashes on older Intel Macs. WordCraft skips this validation on such systems, as it does not use indirect draws or dispatches [apps/wordcraft/src/graphics.rs:18-21](). This behavior can be overridden by `WGPU_VALIDATION_INDIRECT_CALL=1` [apps/wordcraft/src/graphics.rs:31]().

Sources: [apps/wordcraft/src/graphics.rs:1-128](), [docs/hardware-parity.md:1-39]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [apps/wordcraft/src/file_dialogs.rs](apps/wordcraft/src/file_dialogs.rs)
- [crates/doc/src/cjk_numbers.rs](crates/doc/src/cjk_numbers.rs)
- [crates/doc/src/table.rs](crates/doc/src/table.rs)
- [crates/docbin/src/drawing.rs](crates/docbin/src/drawing.rs)
- [crates/docbin/src/fmt.rs](crates/docbin/src/fmt.rs)
- [crates/docbin/src/lib.rs](crates/docbin/src/lib.rs)
- [crates/docbin/src/media.rs](crates/docbin/src/media.rs)
- [crates/docbin/src/notes.rs](crates/docbin/src/notes.rs)
- [crates/docbin/src/officeart.rs](crates/docbin/src/officeart.rs)
- [crates/docbin/src/piece.rs](crates/docbin/src/piece.rs)
- [crates/docbin/src/sections.rs](crates/docbin/src/sections.rs)
- [crates/docbin/src/sprm.rs](crates/docbin/src/sprm.rs)
- [crates/docbin/src/stsh.rs](crates/docbin/src/stsh.rs)
- [crates/docbin/src/table.rs](crates/docbin/src/table.rs)
- [crates/docbin/src/tests.rs](crates/docbin/src/tests.rs)
- [crates/docbin/src/tests/drawing.rs](crates/docbin/src/tests/drawing.rs)
- [crates/engine/src/cmd/column.rs](crates/engine/src/cmd/column.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/table.rs](crates/engine/src/cmd/table.rs)
- [crates/engine/src/io.rs](crates/engine/src/io.rs)
- [crates/engine/src/io_ext.rs](crates/engine/src/io_ext.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/layout/src/para.rs](crates/layout/src/para.rs)
- [crates/layout/src/table.rs](crates/layout/src/table.rs)
- [crates/layout/src/tests.rs](crates/layout/src/tests.rs)
- [crates/ui-egui/src/backstage.rs](crates/ui-egui/src/backstage.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/file_dialogs.rs](crates/ui-egui/src/file_dialogs.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/ribbon.rs](crates/ui-egui/src/ribbon.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/layout-parity.md](docs/layout-parity.md)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



## Purpose and Scope
This page provides technical definitions and codebase pointers for architectural terms, data structures, formatting models, UI components, and automation protocols used throughout the WordCraft codebase.

Sources: [crates/doc/src/lib.rs:1-50](), [crates/ui-egui/src/lib.rs:30-75]()

---

## Document Model and Addressing

### Story
A distinct text container within a document model. WordCraft supports multiple story kinds including the main body, headers, footers, footnotes, endnotes, and comments.
- **Code Entity:** `wordcraft_doc::StoryRef`
- **File Pointer:** [crates/doc/src/lib.rs:35-35]()

### Path
A hierarchical addressing vector (`Vec<usize>`) identifying the exact location of a block, table cell, or paragraph within a `Story`.
- **Code Entity:** `wordcraft_doc::Path`
- **File Pointer:** [crates/doc/src/lib.rs:35-35]()

### Placed
An enum representing a visual layout primitive positioned on a rendered page (such as lines of text, background fills, border rules, images, shapes, or table cell hit-test areas).
- **Code Entity:** `wordcraft_layout::Placed`
- **File Pointer:** [crates/layout/src/lib.rs:77-77]()

### NoteKind
An enumeration distinguishing footnote notes from endnote notes during document parsing and serialization.
- **Code Entity:** `wordcraft_doc::para::NoteKind`
- **File Pointer:** [crates/layout/src/para.rs:9-9]()

### SDT
Structured Document Tag (content control), used in WordprocessingML to encapsulate special regions such as Tables of Contents or drop-down metadata fields.
- **Code Entity:** `wordcraft_ui_egui::content_controls`
- **File Pointer:** [crates/ui-egui/src/lib.rs:34-34]()

### SEQ
Sequence field instruction (`PAGE`, `NUMPAGES`, `SEQ`) evaluated during pagination to inject dynamic numbering into headers, footers, or captions.
- **Code Entity:** `wordcraft_layout::fields`
- **File Pointer:** [crates/layout/src/lib.rs:38-38]()

### Flow
A general term for the process of text and content layout, particularly in the context of pagination and how content flows across pages and columns.
- **Code Entity:** `wordcraft_layout::flow`
- **File Pointer:** [crates/layout/src/lib.rs:47-47]()

### Diagram: Document Model Entity Mapping
```mermaid
graph TD
    "Document" [Document] -->|Contains| "StoryRef" [StoryRef]
    "StoryRef" -->|Addresses| "Path" [Path]
    "Path" -->|ResolvesTo| "Block" [Block]
    "Block" -->|Pagination| "Placed" [Placed]
```
Sources: [crates/doc/src/lib.rs:1-50](), [crates/layout/src/lib.rs:55-100]()

---

## Layout and Typography Engine

### PageBuilder
The pagination engine responsible for breaking document blocks into physical pages, calculating column distributions, and managing headers, footers, and page breaks. This is implicitly handled by the `layout` function and its sub-modules like `page`, `flow`, and `pass`.
- **Code Entity:** `wordcraft_layout::layout` function and related modules
- **File Pointer:** [crates/layout/src/lib.rs:47-51]()

### LayoutCache
A memoization cache storing paragraph layout results (`ParaLayout`) indexed by paragraph revision IDs, widths, and styling parameters to avoid redundant text shaping and line breaking.
- **Code Entity:** `wordcraft_layout::LayoutCache`
- **File Pointer:** [crates/layout/src/lib.rs:58-58]()

### Cluster
A typographic text cluster or ligature grouping unit utilized during font shaping and text line breaking calculations. It represents a sequence of glyphs that form a single logical unit.
- **Code Entity:** `wordcraft_layout::para::Cluster`
- **File Pointer:** [crates/layout/src/para.rs:40-40]()

### Exclusion
A bounding rectangle on a page that text flow must wrap around or avoid, such as floating images or sidebars.
- **Code Entity:** `wordcraft_layout::para::Exclusion`
- **File Pointer:** [crates/layout/src/para.rs:37-37]()

Sources: [crates/layout/src/lib.rs:165-228](), [crates/layout/src/para.rs:1-50]()

---

## Editing Engine, Commands and State

### Session
The central editing coordinator holding the active `Document`, `Selection`, undo/redo histories, view states, clipboard fragments, and macro recording state.
- **Code Entity:** `wordcraft_engine::Session`
- **File Pointer:** [crates/engine/src/lib.rs:88-88]()

### Checkpoint
An internal undo snapshot (`Undo`) recording document state and selection bounds for rollback operations. This is part of the `Session`'s undo/redo mechanism.
- **Code Entity:** `wordcraft_engine::session::Undo` (conceptual, part of session state)
- **File Pointer:** [crates/engine/src/session.rs:105-157]()

### CmdSpec
A metadata descriptor for executable commands (containing command ID, human-readable label, UI location, keyboard shortcut, and enablement predicate).
- **Code Entity:** `wordcraft_engine::cmd::CmdSpec`
- **File Pointer:** [crates/engine/src/cmd/mod.rs:1-50]()

### parity
A feature tracking and test verification system measuring command catalog coverage against standard word processor specifications. This is often referenced in documentation like `docs/gaps.md`, `docs/layout-parity.md`, `docs/file-format-parity.md`, and `docs/ui-parity.md`.
- **Code Entity:** Not a direct code entity, but a concept documented in `docs/`
- **File Pointer:** [docs/gaps.md:1-4](), [docs/layout-parity.md:1-2](), [docs/file-format-parity.md:1-2](), [docs/ui-parity.md:1-4]()

### Diagram: Editing Session & Command Execution
```mermaid
graph TD
    "WordApp" [WordApp] -->|Delegates| "Session" [Session]
    "Session" -->|Mutates| "Document" [Document]
    "Session" -->|Records| "UndoHistory" [Undo History]
    "CmdSpec" [CmdSpec] -->|DispatchedBy| "CommandRegistry" [Command Registry]
    "CommandRegistry" --> "Session.run()"
```
Sources: [crates/engine/src/session.rs:105-157](), [crates/engine/src/cmd/mod.rs:1-50](), [crates/ui-egui/src/lib.rs:4-5]()

---

## File Formats and Interoperability

### PartRels
Relationship mapping structure managing links between OPC package parts (e.g., connecting the main document part to header parts, footer parts, or embedded media via `rId` identifiers).
- **Code Entity:** `wordcraft_docx::package::PartRels`
- **File Pointer:** `crates/docx/src/package/mod.rs` (internal to docx crate)

### OPC
Open Packaging Conventions, the underlying ZIP-based container architecture utilized by `.docx` and OpenXML document formats.
- **Code Entity:** `wordcraft_docx::package`
- **File Pointer:** `crates/docx/src/package/mod.rs`

### WML
WordprocessingML, the primary XML grammar namespace utilized inside DOCX documents for paragraphs, runs, and properties.
- **Code Entity:** `wordcraft_docx::xml` (internal XML utilities)
- **File Pointer:** `crates/docx/src/xml.rs`

### DrawingML
The XML drawing and shape specification vocabulary used within Office Open XML for vector graphics, shapes, and inline/floating pictures.
- **Code Entity:** `wordcraft_doc::para::ShapeKind` (represents drawing objects)
- **File Pointer:** `crates/doc/src/para.rs`

### AltChunk
An element in WordprocessingML (`w:altChunk`) that allows embedding content from external files (like HTML or other DOCX files) into a document.
- **Code Entity:** Handled during DOCX reading.
- **File Pointer:** `crates/docx/src/read/story.rs` (parsing logic)

### docbin/FIB
File Information Block (FIB) is a core data structure in the legacy Microsoft Word `.doc` binary file format, containing essential metadata and pointers to other parts of the document.
- **Code Entity:** `wordcraft_docbin::fib`
- **File Pointer:** [crates/docbin/src/lib.rs:1-50]()

### SPRM
Storage Property Modifier (SPRM) is a compact instruction used in `.doc` files to apply formatting properties to text, paragraphs, or tables.
- **Code Entity:** `wordcraft_docbin::sprm`
- **File Pointer:** [crates/docbin/src/sprm.rs:1-50]()

### metafile
A generic term for vector image formats like Windows Metafile (WMF) and Enhanced Metafile (EMF), often embedded in legacy `.doc` files. `wordcraft-metafile` crate handles their parsing and rendering.
- **Code Entity:** `wordcraft_metafile` crate
- **File Pointer:** `crates/metafile/src/lib.rs`

Sources: `crates/docx/src/package/mod.rs`, `crates/docx/src/xml.rs`, `crates/doc/src/para.rs`, [crates/docbin/src/lib.rs:1-50](), [crates/docbin/src/sprm.rs:1-50]()

---

## User Interface and App State

### Backstage
The full-screen file menu management interface providing access to open, save, print, export, and preferences views (File tab).
- **Code Entity:** `wordcraft_ui_egui::backstage`
- **File Pointer:** [crates/ui-egui/src/lib.rs:29-29]()

### Ribbon
The tabbed command bar interface housing home, insert, layout, references, review, and view controls.
- **Code Entity:** `wordcraft_ui_egui::ribbon`
- **File Pointer:** [crates/ui-egui/src/lib.rs:67-67]()

### KeyTips
Keyboard shortcuts (e.g., pressing `Alt` then `H` for the Home tab) that appear as small labels over ribbon elements, allowing keyboard navigation of the UI.
- **Code Entity:** `wordcraft_ui_egui::keytips`
- **File Pointer:** [crates/ui-egui/src/lib.rs:54-54]()

### Services
Platform abstraction callbacks injected by the host environment for handling native file pickers, open/save dialogues, and web file downloads.
- **Code Entity:** `wordcraft_ui_egui::Services`
- **File Pointer:** [crates/ui-egui/src/lib.rs:115-115]()

### UiState
Persistent user interface preferences (such as window geometry, ribbon collapse state, dark mode, recent files list, and interface language) serialized to disk.
- **Code Entity:** `wordcraft_ui_egui::UiState`
- **File Pointer:** [crates/ui-egui/src/lib.rs:143-183]()

### Inbox
An asynchronous thread-safe queue (`Arc<Mutex<Vec<(String, Vec<u8>)>>>`) used on the web platform to deliver files dropped or picked asynchronously into the application.
- **Code Entity:** `wordcraft_ui_egui::Inbox`
- **File Pointer:** [crates/ui-egui/src/lib.rs:115-115]()

### language pack
A collection of linguistic resources (dictionaries, hyphenation patterns, UI translations) for a specific language, managed by the `wordcraft-proof` crate and integrated into the UI.
- **Code Entity:** `wordcraft_ui_egui::language_packs`
- **File Pointer:** [crates/ui-egui/src/lib.rs:55-55]()

### Diagram: UI State and Services Flow
```mermaid
graph TD
    "HostEnvironment" --> "Services"
    "Services" --> "WordApp"
    "WordApp" --> "UiState"
    "UiState" -- "Persists To" --> "ui.json"
    "WordApp" --> "Inbox"
    "Inbox" -- "Receives Files" --> "WebPlatform"
    "WordApp" --> "Ribbon"
    "WordApp" --> "Backstage"
    "Ribbon" -- "Uses" --> "KeyTips"
```
Sources: [crates/ui-egui/src/lib.rs:29-67](), [crates/ui-egui/src/lib.rs:115-115](), [crates/ui-egui/src/lib.rs:143-183]()

---

## Automation, Tooling and Build Pipelines

### MCP
Model Context Protocol server interface providing agent-accessible tools and document inspection resources for AI integration.
- **Code Entity:** `wordcraft_mcp` crate
- **File Pointer:** `apps/wordcraft-mcp/src/main.rs`

### control protocol
A loopback JSON-lines TCP control protocol enabling headless automation, programmatic command execution, synthetic UI event injection, and automated screenshot generation.
- **Code Entity:** `wordcraft_ui_egui::control`
- **File Pointer:** [crates/ui-egui/src/lib.rs:35-35]()

### xtask
A Cargo-based workspace automation tool managing CI workflows, asset verification, layer enforcement checks, statistics generation, and version bumping.
- **Code Entity:** `xtask` workspace member
- **File Pointer:** `xtask/src/main.rs`

### nfpm
Native packaging configuration tool used in release pipelines to build Linux `.deb` and `.rpm` distribution packages.
- **Code Entity:** Packaging scripts under `xtask`
- **File Pointer:** `xtask/src/main.rs` (packaging related tasks)

### Trunk
The web application bundler and build tool used for compiling and packaging the WASM web frontend (`apps/wordcraft-web`).
- **Code Entity:** Web build pipeline configuration
- **File Pointer:** `apps/wordcraft-web/Cargo.toml`

Sources: [crates/ui-egui/src/lib.rs:35-35](), `xtask/src/main.rs`, `apps/wordcraft-mcp/src/main.rs`, `apps/wordcraft-web/Cargo.toml`