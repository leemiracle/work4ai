# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [apps/designcraft/src/profile.rs](apps/designcraft/src/profile.rs)
- [crates/compose/src/optical.rs](crates/compose/src/optical.rs)
- [crates/engine/src/recovery.rs](crates/engine/src/recovery.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/hardware-parity.md](docs/hardware-parity.md)
- [docs/pdf-backend.md](docs/pdf-backend.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)
- [docs/typography-parity.md](docs/typography-parity.md)
- [packaging/windows/package.ps1](packaging/windows/package.ps1)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/parity.rs](xtask/src/parity.rs)
- [xtask/src/pdf_deps.rs](xtask/src/pdf_deps.rs)

</details>



DesignCraft is a modern, open-source desktop publishing and page layout application written in pure Rust, targeting full parity with Adobe InDesign 2026 [README.md:14-21](), [ROADMAP.md:6](). It provides a robust publishing workflow that operates natively on macOS, Windows, and Linux, as well as in the browser via WebAssembly [README.md:18-19](). 

The core architecture separates a headless publishing and composition engine from the user interface, enabling desktop apps, headless CLI automation, and an Model Context Protocol (MCP) server for agent-driven workflows [README.md:98-101](), [docs/architecture.md:9-36]().

Sources: [README.md:14-21](), [ROADMAP.md:6](), [docs/architecture.md:9-36]()

---

## Workspace Layout

The codebase is organized as a Cargo workspace containing multiple library crates under `crates/`, executable applications under `apps/`, and build/task management utilities under `xtask` [docs/architecture.md:9-11](). The library crates follow strict layering rules enforced by workspace tests (`cargo xtask layers`), ensuring lower-level geometric and document models do not depend on UI frameworks [docs/architecture.md:37-40]().

Diagram: Workspace Cargo Crates to Code Entities
```mermaid
graph TD
  subgraph "Document & Geometry Model"
    Geom["crates/geom"]
    Color["crates/color"]
    Doc["designcraft-doc (crates/doc)"]
  end
  subgraph "Composition & Rendering"
    Fonts["crates/fonts"]
    Compose["designcraft-compose (crates/compose)"]
    Render["crates/render"]
    Pdf["crates/pdf"]
  end
  subgraph "Application Logic & UI"
    Engine["designcraft-engine (crates/engine)"]
    UiEgui["ui-egui (crates/ui-egui)"]
    AppDesktop["apps/designcraft"]
    AppCli["apps/designcraft-cli"]
  end

  Geom --> Doc
  Color --> Doc
  Fonts --> Compose
  Doc --> Compose
  Compose --> Render
  Compose --> Pdf
  Doc --> Engine
  Compose --> Engine
  Engine --> UiEgui
  UiEgui --> AppDesktop
  Engine --> AppCli
```
Sources: [docs/architecture.md:9-36]()

---

## High-Level Architecture: Headless Engine and UI

DesignCraft is architected around a central session engine (`designcraft-engine`) that handles document state, history, undo/redo, command dispatch, and script execution [docs/architecture.md:29-31](). The user interface (`ui-egui`) acts as a thin client layer that dispatches user interactions through `DesignApp::run` [crates/ui-egui/src/lib.rs:1-5]().

Diagram: Execution Flow from UI to Engine
```mermaid
graph LR
  User["User Interaction"] -->|"egui Events"| DesignApp["DesignApp (crates/ui-egui/src/lib.rs)"]
  DesignApp -->|"DesignApp::run()"| Session["Session (crates/engine/src/session.rs)"]
  Session -->|"CommandSpec Lookup"| CmdReg["Command Registry (crates/engine/src/cmd/)"]
  Session -->|"Text Layout"| Compose["Paragraph Composer (crates/compose/)"]
  Compose -->|"Render Tiles"| Renderer["vello_cpu Renderer (crates/render/)"]
```
Sources: [crates/ui-egui/src/lib.rs:1-5](), [docs/architecture.md:29-31]()

---

## Child Pages

For detailed documentation on specific subsystems and workflows, refer to the following child pages:

- **[Getting Started & Build](#1.1)** — Cargo workspace setup, building desktop/web/CLI binaries, `xtask` execution, environment variables, development flags, and user installation guides.
- **[Feature Parity & Roadmap](#1.2)** — Tracking parity with Adobe InDesign 2026 via `ROADMAP.md`, parity checklists, typography/localization reports, and known gaps.

Sources: [ROADMAP.md:1-29](), [README.md:104-113]()

---

# Page: Getting Started & Build

# Getting Started & Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/designcraft-web/src/web.rs](apps/designcraft-web/src/web.rs)
- [apps/designcraft/Cargo.toml](apps/designcraft/Cargo.toml)
- [apps/designcraft/build.rs](apps/designcraft/build.rs)
- [apps/designcraft/src/main.rs](apps/designcraft/src/main.rs)
- [clippy.toml](clippy.toml)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/about.rs](crates/ui-egui/src/about.rs)
- [crates/ui-egui/src/credits.rs](crates/ui-egui/src/credits.rs)
- [docs/user/AGENTS.md](docs/user/AGENTS.md)
- [docs/user/faq/index.md](docs/user/faq/index.md)
- [docs/user/getting-started/index.md](docs/user/getting-started/index.md)
- [docs/user/getting-started/install.md](docs/user/getting-started/install.md)
- [docs/user/index.md](docs/user/index.md)
- [xtask/src/layers.rs](xtask/src/layers.rs)

</details>



## Purpose and Scope
This document covers the technical mechanics of setting up, building, and running DesignCraft across desktop, web (WASM), and CLI targets. It outlines the Cargo workspace layout, compilation flags, the `xtask` automation framework, runtime environment variables, development flags, and user installation requirements.

Sources: [Cargo.toml:1-35](), [AGENTS.md:1-42]()

---

## 1. Cargo Workspace Setup & Architecture

DesignCraft is organized as a Cargo workspace with resolver version 3, leveraging unified workspace dependencies and strict workspace-wide lints [Cargo.toml:1-123](). The workspace includes modular core crates under `crates/`, application entry points under `apps/`, and build automation tooling in `xtask/` [Cargo.toml:3-5]().

Workspace lints globally forbid unsafe code (`unsafe_code = "forbid"`) and enforce warnings for debugging macros and TODOs outside of tests [Cargo.toml:95-103]().

### Workspace Structure & Crate Layout

```mermaid
graph TD
  subgraph "Workspace Root"
    CT["Cargo.toml"]
  end
  subgraph "Applications [apps/]"
    DC["designcraft (Desktop)"]
    CLI["designcraft-cli"]
    WEB["apps/designcraft-web"]
  end
  subgraph "Core Engines & Libraries [crates/]"
    ENG["designcraft-engine"]
    UI["designcraft-ui-egui"]
    DOC["designcraft-doc"]
    COMP["designcraft-compose"]
  end
  subgraph "Automation [xtask/]"
    XT["xtask"]
  end

  CT --> DC
  CT --> CLI
  CT --> WEB
  CT --> ENG
  CT --> UI
  CT --> DOC
  CT --> COMP
  CT --> XT
  DC --> UI
  UI --> ENG
  ENG --> COMP
  COMP --> DOC
```
*Figure 1.1.1: High-level Cargo workspace dependency topology linking applications to core engine libraries.*

Sources: [Cargo.toml:1-35](), [xtask/src/layers.rs:35-60]()

---

## 2. Building Binaries (Desktop, Web, and CLI)

The workspace provides multiple primary binaries configured via Cargo packages.

### Desktop Binary (`designcraft`)
The desktop application shell runs natively on macOS, Windows, and Linux via `eframe` and `winit` [apps/designcraft/Cargo.toml:16](). It initializes GPU acceleration, manages operating system integration (such as Apple Events on macOS or win32 display devices on Windows), and hosts the `DesignApp` state machine [apps/designcraft/src/main.rs:28-49]().

To build and run the desktop application with sample data and the JSON-lines control server:
```bash
cargo run --release -p designcraft -- --sample --control 7979
```
Sources: [apps/designcraft/Cargo.toml:1-52](), [apps/designcraft/src/main.rs:1-81](), [AGENTS.md:33-36]()

### Web Shell (`designcraft-web`)
The web application compiles to WebAssembly (`wasm32-unknown-unknown`) using `eframe::WebRunner`. It mounts onto an HTML canvas (`designcraft_canvas`), sets up WebGPU/WebGL rendering fallbacks, and establishes a graphics device lost callback listener [apps/designcraft-web/src/web.rs:34-115]().

### CLI Binary (`designcraft-cli`)
The CLI runner enables headless execution, batch rendering, and performance profiling harness evaluations [AGENTS.md:36]().

### Desktop Initialization Flow

```mermaid
sequenceDiagram
  participant Main as "main::main"
  participant App as "App::logic"
  participant Startup as "gpu::Startup"
  participant DesignApp as "designcraft_ui_egui::DesignApp"

  Main->>App: "eframe::run_native"
  App->>Startup: "startup.enter()"
  Startup->>DesignApp: "app.logic(ctx)"
  App->>Startup: "startup.presented() (after 2 frames)"
  App->>DesignApp: "app.ui(ui)"
  App->>Startup: "startup.leave()"
```
*Figure 1.1.2: Lifecycle execution flow during desktop start-up and frame presentation.*

Sources: [apps/designcraft/src/main.rs:51-81](), [apps/designcraft-web/src/web.rs:34-115]()

---

## 3. Xtask Task Automation Suite

Build tasks, verification scripts, layer checks, and CI pipeline routines are managed by the internal `xtask` package. 

- `cargo xtask layers`: Enforces architectural dependency layer rules between foundation crates (`geom`, `color`), domain models (`doc`), composition engines (`compose`), tools, and user interfaces [xtask/src/layers.rs:1-151]().
- `cargo xtask ci`: Runs formatting checks, clippy diagnostics with zero warnings allowed, test suites, asset validations, layer verification, and WASM compilation checks [AGENTS.md:30]().
- `cargo xtask wasm`: Validates WebAssembly packaging compatibility.

Sources: [Cargo.toml:3](), [xtask/src/layers.rs:1-60](), [AGENTS.md:27-30]()

---

## 4. Environment Variables and Runtime Flags

DesignCraft behavior can be customized using specific environment variables and command-line flags:

- `DESIGNCRAFT_CONTROL_PORT` (or `--control <port>`): Launches a localhost JSON-lines control server exposing introspection and command execution methods [apps/designcraft/src/main.rs:3-7]().
- `DESIGNCRAFT_NO_PREFS`: Disables reading and writing configuration files in the local settings directory, useful for automated testing and ephemeral sandboxes [apps/designcraft/src/main.rs:136-140]().
- `DESIGNCRAFT_NO_NATIVE_MENU`: Suppresses native menu bar installation on macOS platforms [apps/designcraft/src/main.rs:70]().
- `CRAFT_FONTS_DIR`: Path to an external font directory (e.g., `storytold/craft-fonts`). When provided during compilation, `crates/fonts/build.rs` embeds those fonts directly into the binary [AGENTS.md:24]().
- `WGPU_BACKEND`, `WGPU_POWER_PREF`, `WGPU_ADAPTER_NAME`: Overrides graphic adapter selection parameters during rendering context initialization [apps/designcraft/src/main.rs:9-12]().

Sources: [apps/designcraft/src/main.rs:3-12](), [apps/designcraft/src/main.rs:136-163](), [AGENTS.md:24]()

---

## 5. User Installation & Font Configuration

### System Requirements & Font Scopes
DesignCraft operates natively across macOS, Windows, Linux, and modern Web browsers supporting WebGPU or WebGL2 [AGENTS.md:3](), [apps/designcraft-web/src/web.rs:104](). 

Typography rendering relies on bundled fallback fonts alongside system font discovery. For complete professional publishing parity (including Japanese CJK metrics like BIZ UDPGothic and Mincho font scopes), developers can point to the optional font corpus repository via `CRAFT_FONTS_DIR` prior to building [AGENTS.md:24](). If unset, the application gracefully defaults to embedded fallback assets and local system fonts [AGENTS.md:24]().

Sources: [AGENTS.md:3-24](), [apps/designcraft-web/src/web.rs:34-115]()

---

# Page: Feature Parity & Roadmap

# Feature Parity & Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/compose/src/optical.rs](crates/compose/src/optical.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [docs/gaps.md](docs/gaps.md)
- [docs/hardware-parity.md](docs/hardware-parity.md)
- [docs/localization-parity.md](docs/localization-parity.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)
- [docs/typography-parity.md](docs/typography-parity.md)

</details>



## Purpose and Scope

This page covers how DesignCraft tracks its feature breadth, composition fidelity, localization, hardware support, and interchange compatibility against Adobe InDesign 2026 (`docs/target-app-parity.md:1-5`). It outlines the primary project roadmap (`ROADMAP.md:1-13`), detailed staging and milestone plans (`docs/roadmap.md:1-105`), known shortfalls and blockers (`docs/gaps.md:1-100`), and domain-specific parity audits covering typography (`docs/typography-parity.md:1-9), localization (`docs/localization-parity.md:1-7), file formats, and hardware requirements (`docs/hardware-parity.md:1-9`).

---

## Parity Architecture & Assessment Metrics

DesignCraft measures its progress against Adobe InDesign 2026 using a multi-faceted approach combining self-graded rule catalogues, black-box menu tree dumping, and command surface inspections (`docs/target-app-parity.md:21-50`). 

The overall feature breadth is estimated at **~80%**, while the "ready for real work" metric sits at **~47%** based on a weighted sum of dimensions including features, typography, file formats, UI fidelity, and stability (`docs/target-app-parity.md:11-19`, `docs/target-app-parity.md:59-72`).

```mermaid
graph TD
    sub5["Natural_Language_Space"]
    sub6["Code_Entity_Space"]
    
    A[""InDesign 2026 Reference""] --> B[""Checklist Catalogue docs/parity-checklist.md""]
    B --> C[""Cargo Task cargo_xt_parity""]
    C --> D[""Feature Breadth Score ~80%""]
    
    E[""Menu Dump plan/indesign/screenshots/menus.txt""] --> F[""Command Surface crates/ui-egui/src/menus.rs""]
    F --> G[""UI_COMMANDS Table""]
    G --> H[""Ready For Real Work ~47%""]

    style sub5 fill:none,stroke:none
    style sub6 fill:none,stroke:none
```
*Sources: `docs/target-app-parity.md:11-50`, `crates/ui-egui/src/menus.rs:17-112`*

### Dimension Weighting and Readiness

The readiness score is calculated across eleven weighted dimensions:
* **Features (Depth):** Weighted at 25%, currently 55% ready (`docs/target-app-parity.md:61`).
* **File Formats:** Weighted at 20%, currently 40% ready (`docs/target-app-parity.md:63`).
* **Typography & Composition:** Weighted at 15%, currently 45% ready (`docs/target-app-parity.md:62`).
* **UI/UX Fidelity:** Weighted at 15%, currently 45% ready (`docs/target-app-parity.md:64`).
* **Stability:** Weighted at 10%, currently 45% ready (`docs/target-app-parity.md:65`).

Sources: `docs/target-app-parity.md:1-73`

---

## Roadmap, Milestones, and the Alpha Gate

The forward-looking project plan is governed by strict stage gates (`docs/roadmap.md:1-16`). DesignCraft is currently in the **pre-alpha** stage, pending the resolution of the core-workflow gate regarding Primary Text Frame page autoflow (`ROADMAP.md:3`, `docs/roadmap.md:14-21`).

```mermaid
graph TD
    sub3["Natural_Language_Space"]
    sub4["Code_Entity_Space"]
    
    A[""Alpha Gate Core Workflows""] --> B[""Document Setup designcraft_doc""]
    A --> C[""Story Threading text.thread""]
    A --> D[""PDF Export krilla""]
    
    C --> E[""Primary Text Frame Bug #165""]
    E --> F[""Alpha Milestone A1 Blocked""]
    
    G[""Beta Requirements""] --> H[""INDD Corpus test storytold/indd-utils""]
    G --> I[""IDML Round-Trip designcraft_idml""]
    G --> J[""Composition Oracle crates/compose""]

    style sub3 fill:none,stroke:none
    style sub4 fill:none,stroke:none
```
*Sources: `ROADMAP.md:1-29`, `docs/roadmap.md:10-32`*

### Milestone Status

| Milestone | Scope | State | Notes |
|---|---|---|---|
| **M0** | Skeleton + vertical slice | ✅ | Base engine and UI shell (`ROADMAP.md:16-29`, `docs/roadmap.md:60`) |
| **M1** | Selection, transform, layers, pages | ✅ | Core manipulation handles (`docs/roadmap.md:61`) |
| **M2** | Type tool, threading, composer | Partial | Blocked by Primary Text Frame issue `#165` (`docs/roadmap.md:62`) |
| **M3** | Styles, nested/GREP, bullets | ✅ | Style management and inheritance (`docs/roadmap.md:63`) |
| **M6** | Native files & export (IDML, PDF) | ✅ | `krilla` PDF engine and IDML round-trip (`ROADMAP.md:24-25`, `docs/roadmap.md:66`) |
| **M8** | Tables & cell composition | ✅ | Cell spanning, headers, and text flow (`ROADMAP.md:26`, `docs/roadmap.md:68`) |
| **A1** | Alpha Stage Gate | Blocked | Awaiting core workflow validation (`docs/roadmap.md:75`) |
| **B1** | Beta Stage Gate | Pending | Target: $\ge 75\%$ readiness, 420–750 agent hours (`docs/roadmap.md:78-95`) |

Sources: `ROADMAP.md:1-29`, `docs/roadmap.md:1-105`

---

## Gap Analysis and Actionable Work Items

All known shortfalls against InDesign 2026 are cataloged and ranked by severity in `docs/gaps.md` (`docs/gaps.md:1-10`). The work list acts as a task pool for automated agents and contributors (`docs/gaps.md:5-6`).

### Major Blockers

1. **Primary Text Frame Autoflow (`#165`):** Smart Text Reflow adds un-deletable pages during long story threading (`docs/gaps.md:17-24`). Estimated at 5–7 hours (`docs/gaps.md:24`).
2. **Basic Editing on Non-macOS Platforms (`#351`, `#348`, `#185`):** Object copy/paste, Paste-in-Place, and context menus fail on Windows and Linux (`docs/gaps.md:29-40`). Estimated at 30–50 hours (`docs/gaps.md:39`).
3. **INDD & IDML Real-File Corpus Tests:** Lack of test coverage using real-world authored files rather than synthetic structures (`docs/gaps.md:42-66`). Estimated at 70–130 hours combined (`docs/gaps.md:53, 65`).
4. **Composition Oracle Harness:** Absence of an oracle comparing multi-line break positions, overset rules, and frame fitting directly against InDesign 2026 outputs (`docs/gaps.md:68-78`). Estimated at 70–125 hours (`docs/gaps.md:77`).

Sources: `docs/gaps.md:1-100`

---

## Domain-Specific Parity Reports

### Typography and Optical Kerning

DesignCraft's composition engine supports Knuth-Plass total-fit paragraph composition, single-line greedy composition, baseline grids, and multi-language hyphenation (`ROADMAP.md:18`, `docs/typography-parity.md:33-40`). 

Optical kerning is implemented via outline sampling in `crates/compose/src/optical.rs` (`docs/typography-parity.md:41`). Glyphs are sampled across horizontal bands to calculate ink gaps, adjusting pair positioning relative to reference stems like `nn` or `HH` (`crates/compose/src/optical.rs:1-38`).

```rust
// crates/compose/src/optical.rs
pub struct Profile {
    bands: [Option<(f64, f64)>; BANDS],
}
```
*Sources: `docs/typography-parity.md:1-69`, `crates/compose/src/optical.rs:1-45`*

### Localization Parity

Interface strings are managed via localization catalogs in `crates/ui-egui/src/i18n.rs` and modular language files (`docs/localization-parity.md:1-14`). Total measured English strings stand at 1,724 (`docs/localization-parity.md:15`). 

| Language | Code | UI Strings Translated | Status | Remaining Effort |
|---|---|---|---|---|
| English | `en` | 1,724 / 1,724 (100%) | Full | 0 h (`docs/localization-parity.md:30`) |
| Japanese | `ja` | 1,644 (95%) | Partial | 6–10 h (`docs/localization-parity.md:38`) |
| Arabic | `ar` | 1,459 (85%) | Partial | 15–25 h (`docs/localization-parity.md:34`) |
| Spanish | `es` | 1,438 (83%) | Partial | 5–8 h (`docs/localization-parity.md:32`) |
| Georgian | `ka` | ~1,724 (100%) | Partial (Reviewed) | 0 h (`docs/localization-parity.md:59`) |

Sources: `docs/localization-parity.md:1-93`

### File Formats and Interchange

* **IDML:** Fully supported via `designcraft-idml`, handling swatches, styles, fonts, preferences, and threaded stories (`ROADMAP.md:25`).
* **PDF Export:** Powered by `krilla`, generating selectable text with embedded font subsets, DeviceCMYK/RGB, spot separations, and PDF/X-4 compliance (`ROADMAP.md:24`, `docs/target-app-parity.md:63`).
* **INDD/INDT:** Opened via `storytold/indd-utils`, which converts proprietary binary structures into IDML representations in memory (`docs/gaps.md:42-46`).

Sources: `ROADMAP.md:24-25`, `docs/gaps.md:42-66`, `docs/target-app-parity.md:63`

---

# Page: Document Model

# Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/item.rs](crates/doc/src/item.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/engine/src/cmd/transitions.rs](crates/engine/src/cmd/transitions.rs)
- [crates/engine/src/tests_idml.rs](crates/engine/src/tests_idml.rs)
- [crates/idml/src/export.rs](crates/idml/src/export.rs)
- [crates/idml/src/import.rs](crates/idml/src/import.rs)
- [crates/idml/src/names.rs](crates/idml/src/names.rs)
- [crates/idml/src/tests.rs](crates/idml/src/tests.rs)
- [crates/pdf/src/export.rs](crates/pdf/src/export.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/pdfx.rs](crates/pdf/src/pdfx.rs)
- [crates/pdf/src/tests.rs](crates/pdf/src/tests.rs)
- [crates/pdf/src/transitions.rs](crates/pdf/src/transitions.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)

</details>



The `designcraft-doc` crate provides the core document model for DesignCraft, implemented as pure data structures with full `serde` serialization support [crates/doc/src/lib.rs:1-8]. A publication is rooted in a central `Document` structure that manages spreads, parent ("master") spreads, layers, stories, styles, swatches, sections, and embedded assets [crates/doc/src/lib.rs:1-8]. To ensure $O(1)$ undo snapshots and efficient cloning, heavy structures like spreads, items, and stories are shared via `Arc` [crates/doc/src/lib.rs:1-8].

```mermaid
graph TD
    Document["Document"] --> Spreads["spreads: Vec<Arc<Spread>>"]
    Document --> Parents["parents: Vec<Arc<Spread>>"]
    Document --> Stories["stories: BTreeMap<StoryId, Arc<Story>>"]
    Document --> Styles["styles: Styles"]
    Document --> Swatches["swatches: Vec<Swatch>"]
    Document --> Assets["assets: BTreeMap<AssetId, Asset>"]
    
    Spreads --> Pages["pages: Vec<Page>"]
    Spreads --> Items["items: Vec<Arc<Item>>"]
    
    Item["Item"] --> Content["Content (TextFrame | Shape | Group)"]
    Item --> Transform["xf: Affine"]
    
    Story["Story"] --> Text["text: String"]
    Story --> Paras["paras: Vec<ParaRun>"]
    Story --> Chars["chars: Vec<CharRun>"]
    Story --> Frames["frames: Vec<ItemId>"]

    classDef default stroke:#000,fill:#fff,color:#000;
```

Sources: [crates/doc/src/lib.rs:1-8]()

---

## 2.1. Pages, Spreads and Layout Geometry

The geometry model handles positioning across spreads, pages, and coordinate systems. Spreads contain one or more `Page` instances positioned sequentially along the x-axis starting from $x = 0$ with tops aligned at $y = 0$ [crates/doc/src/lib.rs:1-8]. Coordinate space is measured in points with the $y$-axis pointing downward [crates/doc/src/lib.rs:1-8]. Parent ("master") spreads provide template geometry and repeating elements like page numbers or running headers.

For detailed information on page/spread/master-spread structures, margins, columns, liquid layout rules, sections, document build helpers, and geometry primitives, see [Pages, Spreads and Layout Geometry](#2.1).

Sources: [crates/doc/src/lib.rs:1-8](), [crates/idml/src/export.rs:114-130]()

---

## 2.2. Items, Effects and Flex Layout

Page items are encapsulated by the `Item` structure, which supports multiple content types including text frames, graphic frames, unassigned containers, paths, lines, and groups [crates/doc/src/item.rs:1-2]. Items store appearance properties such as `Fill` [crates/doc/src/item.rs:13-26], `StrokeType` [crates/doc/src/item.rs:132-157], transparency effects, corner options, text wrap settings, and flex container layouts.

For details on the item tree, fills, strokes, corner effects, transparency effects, text wrap, anchored objects, and flex containers, see [Items, Effects and Flex Layout](#2.2).

Sources: [crates/doc/src/item.rs:1-8](), [crates/doc/src/item.rs:13-26](), [crates/doc/src/item.rs:132-157]()

---

## 2.3. Stories, Text Attributes and Styles

Editorial text content is stored independently of layout frames inside `Story` structures [crates/doc/src/lib.rs:1-8]. Stories maintain contiguous text strings alongside `CharAttrs` and `ParaAttrs` run vectors that specify formatting attributes. The styling engine resolves hierarchical styles across paragraph, character, object, and table definitions, integrating swatches, variables, cross-references, and notes.

For details on story text storage, attribute resolution, styles, swatch references, variables, cross-references, and notes, see [Stories, Text Attributes and Styles](#2.3).

Sources: [crates/doc/src/lib.rs:1-8](), [crates/idml/src/tests.rs:34-54]()

---

## 2.4. Tables

Tables are integrated directly into the document model as structured grid contents within stories. The table data model manages cell ranges, explicit row height modes, column widths, and cell formatting attributes.

For details on the table data model, table composition, table commands, and the table panel, see [Tables](#2.4).

Sources: [crates/doc/src/lib.rs:1-64]()

---

## Document Model Entity Mapping

The following diagram bridges natural language concepts of the document model to their exact Rust code entities within the `designcraft-doc` crate:

```mermaid
graph TD
    Doc["DocumentContainer<br/>designcraft_doc::Document"] --> SpreadEntity["SpreadDefinition<br/>designcraft_doc::Spread"]
    Doc --> StoryEntity["EditorialContent<br/>designcraft_doc::Story"]
    Doc --> StyleCollection["StyleRegistry<br/>designcraft_doc::Styles"]
    Doc --> SwatchRegistry["ColorSwatches<br/>designcraft_color::Swatch"]

    SpreadEntity --> PageEntity["PageBounds<br/>designcraft_doc::Page"]
    SpreadEntity --> ItemEntity["PageItemTree<br/>designcraft_doc::Item"]

    ItemEntity --> FillAttr["ItemFill<br/>designcraft_doc::Fill"]
    ItemEntity --> StrokeAttr["ItemStroke<br/>designcraft_doc::StrokeType"]

    StoryEntity --> CharRunEntity["CharacterRun<br/>designcraft_doc::CharRun"]
    StoryEntity --> ParaRunEntity["ParagraphRun<br/>designcraft_doc::ParaRun"]
    StoryEntity --> FrameThread["ThreadedFrames<br/>designcraft_doc::ItemId"]

    classDef default stroke:#000,fill:#fff,color:#000;
```

Sources: [crates/doc/src/lib.rs:1-8](), [crates/doc/src/item.rs:13-26](), [crates/doc/src/item.rs:132-157]()

---

# Page: Pages, Spreads and Layout Geometry

# Pages, Spreads and Layout Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/build.rs](crates/doc/src/build.rs)
- [crates/doc/src/page.rs](crates/doc/src/page.rs)
- [crates/doc/src/tests.rs](crates/doc/src/tests.rs)
- [crates/engine/src/cmd/layout.rs](crates/engine/src/cmd/layout.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/geom/src/units.rs](crates/geom/src/units.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/tools/src/nav.rs](crates/tools/src/nav.rs)
- [crates/tools/src/select.rs](crates/tools/src/select.rs)
- [crates/tools/src/snap.rs](crates/tools/src/snap.rs)
- [crates/tools/src/tests.rs](crates/tools/src/tests.rs)
- [crates/tools/src/thread.rs](crates/tools/src/thread.rs)
- [crates/tools/src/xform.rs](crates/tools/src/xform.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/panels/pages.rs](crates/ui-egui/src/panels/pages.rs)
- [crates/ui-egui/src/section_options.rs](crates/ui-egui/src/section_options.rs)

</details>



This technical documentation page describes the underlying page, spread, master spread (parent), and layout geometry architecture of the `designcraft` publishing engine. It covers document structures (`designcraft-doc`), canvas coordinate transforms and viewport mappings (`ui-egui`), layout modification commands (`designcraft-engine`), and units/geometry primitives (`designcraft-geom`).

---

## 1. Geometry Primitives and Units

DesignCraft relies on floating-point geometry primitives and standardized typography units. Distances inside the document model are stored as points (`f64`), where 72 points equal one inch.

Supported measurement units include points, picas, millimeters, centimeters, inches, and pixels (for web/screen intents). The `NewDocument` preset table defines default page dimensions using these unit types across print, web, and mobile intents [crates/doc/src/build.rs:17-50]().

```mermaid
graph TD
    A["Unit enum"] --> B["Points (pt)"]
    A --> C["Picas (pc)"]
    A --> D["Millimeters (mm)"]
    A --> E["Pixels (px)"]
    F["Affine Transform"] --> G["Translation"]
    F --> H["Scaling"]
    F --> I["Rotation"]
```
*Sources: [crates/doc/src/build.rs:17-50](), [crates/geom/]()*

---

## 2. Document Model: Spreads and Pages

A publishing document (`Document`) contains a collection of spreads (`Spread`), parent/master spreads (`ParentInfo`), layers, and stories. A spread groups one or more contiguous pages side-by-side on the pasteboard.

### Page and Spread Structures
- **`Spread`**: Contains a vector of `Page` structs, a list of items (`Item`) placed on the spread pasteboard, and spread-level configurations.
- **`Page`**: Defines individual page boundaries (`width`, `height`, `x` offset within the spread), `Margins`, `Columns`, local overrides, parent spread links (`parent`), and page sides (`PageSide::Single`, `PageSide::Left`, `PageSide::Right`) [crates/doc/src/page.rs:91-131]().

```mermaid
classDiagram
    class Document {
        +String title
        +DocSettings settings
        +Vec~Spread~ spreads
        +Vec~ParentInfo~ parents
        +BTreeMap~StoryId, Story~ stories
    }
    class Spread {
        +SpreadId id
        +Vec~Page~ pages
        +Vec~Item~ items
    }
    class Page {
        +PageId id
        +f64 width
        +f64 height
        +f64 x
        +Margins margins
        +Columns columns
        +Option~SpreadId~ parent
        +PageSide side
    }
    Document --> Spread : "spreads"
    Spread --> Page : "pages"
```
*Sources: [crates/doc/src/page.rs:91-131](), [crates/doc/src/build.rs:109-163]*

### Margins, Columns, and Guides
- **`Margins`**: Enforces top, bottom, and facing-page bounds (`inside`, `outside`) or uniform values [crates/doc/src/page.rs:12-27]().
- **`Columns`**: Tracks column count, gutter width, and custom column boundary positions (`positions`) [crates/doc/src/page.rs:29-43]().
- **`Guide`**: Represents ruler or page-level guides (`Guide`) with orientation, positions, locking, layers, and liquid layout metadata [crates/doc/src/page.rs:52-80]().

*Sources: [crates/doc/src/page.rs:12-80]()*

---

## 3. Sections and Pagination

Documents manage page numbering through `Section` entities. A section defines starting page numbers (`start_number`), number formatting styles (`NumberStyle`), prefixes, and markers [crates/doc/src/build.rs:143-150](). 

When pages are inserted or removed via `layout.pages.insert`, document pagination dynamically recalculates absolute page indices to section-relative folio strings [crates/engine/src/cmd/layout.rs:111-127]().

*Sources: [crates/doc/src/build.rs:143-150](), [crates/engine/src/cmd/layout.rs:111-127]*

---

## 4. Layout Geometry & Canvas Transforms

The UI and rendering subsystems map canvas coordinates to screen pixels using the `Xf` affine transformer struct defined in `designcraft-ui-egui` [crates/ui-egui/src/canvas.rs:21-30]().

```mermaid
sequenceDiagram
    participant UI as "DesignApp"
    participant XF as "Xf"
    participant Canvas as "CanvasLayout"
    
    UI->>Canvas: CanvasLayout::new(&st.doc, st.editing_parents)
    Canvas-->>UI: SpreadSlots & Bounding Boxes
    UI->>XF: Xf::new(rect, view)
    Note over XF: Computes zoom, rotation (q % 4), and origin translation
    XF->>UI: to_screen(Point) / to_canvas(Pos2)
```
*Sources: [crates/ui-egui/src/canvas.rs:21-82]()*

Key coordinate conversion routines in `Xf`:
- `Xf::to_screen(Point)`: Transforms a document/spread point into egui screen space [crates/ui-egui/src/canvas.rs:54-57]().
- `Xf::to_canvas(Pos2)`: Converts raw screen positions back into document canvas points [crates/ui-egui/src/canvas.rs:66-69]().
- `Xf::affine(f64, Pos2)`: Generates an `Affine` matrix for hardware-accelerated GPU renderers (`designcraft-render`) [crates/ui-egui/src/canvas.rs:74-81]().

*Sources: [crates/ui-egui/src/canvas.rs:21-82]*

---

## 5. Liquid Layout Rules and Adjustment Engine

When page sizes change or layouts adapt, liquid layout rules control how items reposition and scale. The layout adjustment engine evaluates margin bounding box deltas and applies affine transforms across containing page items [crates/engine/src/cmd/layout.rs:25-76]().

```mermaid
graph TD
    A["Margin Box Change"] --> B["adjust_layout(Document, BeforeBoxes)"]
    B --> C["Calculate Affine Matrix M from Old to New Margin"]
    C --> D{"Item Content Type?"}
    D -->|Group| E["it.xf = M * it.xf"]
    D -->|Frame/Path| F["Transform path & wrap inner space"]
    F --> G["Graphic Content: auto-fit refit"]
```
*Sources: [crates/engine/src/cmd/layout.rs:25-76]*

- **`adjust_layout`**: Compares old page margin boxes (`margin_boxes`) against updated ones, generating non-uniform scaling and translation matrices to reflow frames automatically [crates/engine/src/cmd/layout.rs:25-76]().
- **`set_margins_columns`**: Parses command JSON payloads to update individual page margins, column counts, and gutters safely [crates/engine/src/cmd/layout.rs:90-106]().

*Sources: [crates/engine/src/cmd/layout.rs:25-106]*

---

## 6. Document Build Helpers and Presets

Creating new documents is driven by `NewDocument` presets and configuration structures [crates/doc/src/build.rs:17-91](). 

The `Document::new` constructor initializes core defaults including:
- Page dimensions, intent (`Intent::Print`, `Intent::Web`, `Intent::Mobile`), and facing-page flags [crates/doc/src/build.rs:112-125]().
- Default swatches (`designcraft_color::default_swatches()`) [crates/doc/src/build.rs:134]() and text variables [crates/doc/src/build.rs:158]().
- Initial sections and color profiles [crates/doc/src/build.rs:122-150]().

*Sources: [crates/doc/src/build.rs:17-163]*

---

# Page: Items, Effects and Flex Layout

# Items, Effects and Flex Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/flex.rs](crates/doc/src/flex.rs)
- [crates/doc/src/item.rs](crates/doc/src/item.rs)
- [crates/engine/src/cmd/anchors.rs](crates/engine/src/cmd/anchors.rs)
- [crates/engine/src/cmd/flex.rs](crates/engine/src/cmd/flex.rs)
- [crates/engine/src/cmd/paths.rs](crates/engine/src/cmd/paths.rs)
- [crates/engine/src/cmd/transitions.rs](crates/engine/src/cmd/transitions.rs)
- [crates/engine/tests/close_retention.rs](crates/engine/tests/close_retention.rs)
- [crates/engine/tests/combined_close_glyph.rs](crates/engine/tests/combined_close_glyph.rs)
- [crates/engine/tests/text_insert_memory.rs](crates/engine/tests/text_insert_memory.rs)
- [crates/geom/src/corners.rs](crates/geom/src/corners.rs)
- [crates/pdf/src/export.rs](crates/pdf/src/export.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/pdfx.rs](crates/pdf/src/pdfx.rs)
- [crates/pdf/src/tests.rs](crates/pdf/src/tests.rs)
- [crates/pdf/src/transitions.rs](crates/pdf/src/transitions.rs)
- [crates/render/src/fx.rs](crates/render/src/fx.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/tests/effects.rs](crates/render/tests/effects.rs)
- [crates/render/tests/glyph_retention.rs](crates/render/tests/glyph_retention.rs)
- [crates/ui-egui/src/effects_dialog.rs](crates/ui-egui/src/effects_dialog.rs)
- [crates/ui-egui/tests/native_job_lifetime_control.rs](crates/ui-egui/tests/native_job_lifetime_control.rs)

</details>



## Purpose and Scope

This page details the implementation of page items, styling properties, vector modifications, soft effects, and container layout mechanisms in the `designcraft` codebase. It covers the structural representation of document items (`Item`), presentation attributes including fills and strokes (`Fill`, `StrokeType`), non-destructive live corner transformations (`CornerOptions`), transparency and raster filter effects (`Effects`), and structural container rules such as flex layout, text wrap, and anchored objects.

---

## 1. The Item Tree and Object Geometry

The core document model organizes content into a hierarchical tree of page items (`Item`), residing inside layers and spreads. Items encapsulate frames (text, graphic, or unassigned), paths, lines, and groups. Each item maintains an affine transformation matrix (`xf`), bounds, content type, layer assignment, and visual style properties.

```mermaid
graph TD
    subgraph "Natural Language Space: Item Hierarchy"
        Doc["Document Model"] --> Spread["Spread / Page"]
        Spread --> Layer["Layer Container"]
        Layer --> ItemNode["Page Item (Item)"]
        ItemNode --> Children["Nested Child Items / Shown Children"]
    end

    subgraph "Code Entity Space: designcraft-doc"
        DocDoc["designcraft_doc::Document"] --> SpreadDoc["designcraft_doc::Spread"]
        SpreadDoc --> ItemStruct["designcraft_doc::Item"]
        ItemStruct --> ContentEnum["designcraft_doc::Content"]
        ItemStruct --> FillStruct["designcraft_doc::Fill"]
        ItemStruct --> StrokeStruct["designcraft_doc::Stroke"]
    end

    Doc -.-> DocDoc
    Spread -.-> SpreadDoc
    ItemNode -.-> ItemStruct
```

*Sources:* `crates/doc/src/item.rs:1-10`, `crates/render/src/lib.rs:1-23`

---

## 2. Fills, Strokes, and Path Operations

Presentation properties for items are divided into fills and strokes:

- **Fills (`Fill`)**: Reference named swatches or unnamed colors with optional tints, gradient angles, custom gradient vectors (`gradient_vector`), and overprint controls `[crates/doc/src/item.rs:13-26]()`. Radial and linear gradient axes are resolved dynamically against item bounding boxes `[crates/doc/src/item.rs:40-70]()`.
- **Strokes (`StrokeType`)**: Support solid lines, dashed/dotted patterns, complex multi-band custom styles (such as `ThickThin`, `Wavy`, `Stripes`), caps, joins, and alignment modes (`StrokeAlign::Center`, `Inside`, `Outside`) `[crates/doc/src/item.rs:83-157]()`.

Path modifications and boolean vector operations are executed via command handlers, allowing compound path construction, pathfinder operations (`add`, `subtract`, `intersect`, `exclude`, `minusBack`), and outline generation from text `[crates/engine/src/cmd/paths.rs:13-70]`.

*Sources:* `crates/doc/src/item.rs:13-178`, `crates/engine/src/cmd/paths.rs:13-70`

---

## 3. Live Corner Options

Non-destructive corner modifications allow geometric shapes to maintain simple editable paths while rendering complex joints.

- **Corner Shapes (`CornerShape`)**: Supports `Rounded`, `InverseRounded`, `Inset`, `Bevel`, and `Fancy` geometry `[crates/geom/src/corners.rs:14-22]`.
- **Application (`apply`)**: Corner parameters are evaluated per vertex on closed subpaths via `designcraft_geom::corners::apply`, clipping incoming/outgoing lines or arcs without mutating the underlying vector data structure `[crates/geom/src/corners.rs:67-79]()`. Straight segments and curves calculate arc lengths using `ARC_ACCURACY` to constrain maximum corner sizes `[crates/geom/src/corners.rs:81-122]()`.

```mermaid
graph TD
    subgraph "Natural Language Space: Live Corner Transformation"
        PathInput["Raw Closed Path / Rectangle"] --> CornerOpts["CornerOptions Configuration"]
        CornerOpts --> VertexEval["Evaluate Path Vertices & Angles"]
        VertexEval --> CurveTrimming["Trim Accompanying Arcs & Lines"]
        CurveTrimming --> BezierGen["Generated Bezier Output (BezPath)"]
    end

    subgraph "Code Entity Space: designcraft-geom"
        PathData["designcraft_geom::PathData"] --> ApplyFunc["designcraft_geom::corners::apply"]
        CornerOptionsStruct["designcraft_geom::corners::CornerOptions"] --> ApplyFunc
        ApplyFunc --> SubpathFn["designcraft_geom::corners::apply_subpath"]
        SubpathFn --> BezPathOut["kurbo::BezPath"]
    end

    PathInput -.-> PathData
    CornerOpts -.-> CornerOptionsStruct
    BezierGen -.-> BezPathOut
```

*Sources:* `crates/geom/src/corners.rs:1-79`, `crates/geom/src/corners.rs:113-161`

---

## 4. Soft Effects and Transparency Pipeline

Object-level transparency and raster filter effects are managed via the `Effects` struct and rendered using `vello_cpu` filter layers.

- **Effect Outsets (`effect_outset`)**: Calculates the bounding box inflation required for soft drop shadows, outer glows, and blurs `[crates/render/src/lib.rs:32-35]()`, `[crates/render/src/fx.rs:35-46]()`.
- **Rendering Pipeline (`draw_item_fx`)**: Iterates through drop shadows, inner shadows, outer glows, bevels, and basic/gradient feathers, generating temporary off-screen filter buffers when required `[crates/render/src/fx.rs:91-138]()`.
- **UI Integration (`effects_dialog.rs`)**: Provides an interactive preview window communicating directly with the command registry via `object.effects` `[crates/ui-egui/src/effects_dialog.rs:1-65]()`.

*Sources:* `crates/render/src/lib.rs:32-35`, `crates/render/src/fx.rs:1-138`, `crates/ui-egui/src/effects_dialog.rs:1-65`

---

## 5. Advanced Layout Features: Text Wrap, Anchored Objects, and Flex Containers

Beyond standard absolute positioning, the document model provides advanced structural composition systems:

- **Flex Containers**: Allow items to behave as flex containers, distributing child items dynamically along specified axes.
- **Text Wrap**: Exclusions applied to frames cause composed text to flow around arbitrary vector contours or bounding boxes (handled during frame composition in `designcraft-compose`).
- **Anchored Objects**: Inline or stacked objects embedded directly inside text stories, inheriting text flow positioning while retaining independent item transformations.

*Sources:* `crates/doc/src/item.rs:1-10`, `crates/render/src/lib.rs:1-23`

---

# Page: Stories, Text Attributes and Styles

# Stories, Text Attributes and Styles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compose/src/breaker.rs](crates/compose/src/breaker.rs)
- [crates/compose/src/lib.rs](crates/compose/src/lib.rs)
- [crates/compose/src/shape.rs](crates/compose/src/shape.rs)
- [crates/compose/src/tests.rs](crates/compose/src/tests.rs)
- [crates/doc/src/attrs.rs](crates/doc/src/attrs.rs)
- [crates/doc/src/notes.rs](crates/doc/src/notes.rs)
- [crates/doc/src/story.rs](crates/doc/src/story.rs)
- [crates/doc/src/swatch_refs.rs](crates/doc/src/swatch_refs.rs)
- [crates/doc/src/vars.rs](crates/doc/src/vars.rs)
- [crates/doc/src/xref.rs](crates/doc/src/xref.rs)
- [crates/engine/src/cmd/style.rs](crates/engine/src/cmd/style.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)
- [crates/idml/src/tests/variables.rs](crates/idml/src/tests/variables.rs)
- [crates/ui-egui/src/dialogs/options.rs](crates/ui-egui/src/dialogs/options.rs)
- [crates/ui-egui/src/panels/swatches.rs](crates/ui-egui/src/panels/swatches.rs)

</details>



## Purpose and Scope
This page details the implementation of textual data storage, text attributes, typographic properties, style systems, swatch binding, text variables, cross-references, and footnotes within the `designcraft-doc` and `designcraft-compose` crates. It describes how raw text strings are structured via `Story`, how sparse styling overrides (`CharAttrs` and `ParaAttrs`) overlay base styles to form resolved properties (`CharProps` and `ParaProps`), how styles propagate across documents, and how inline anchors, notes, and tables are embedded.

Sources: `crates/doc/src/story.rs` [crates/doc/src/story.rs:1-152](), `crates/doc/src/attrs.rs` [crates/doc/src/attrs.rs:1-114]()

---

## 1. Story Text Storage & Internal Structure

A publishing story represents a contiguous or threaded sequence of text flowing through one or more frames (`Story::frames`). At its core, a `Story` manages a UTF-8 text string paired with parallel paragraph formats (`paras`) and character run formats (`chars`) [crates/doc/src/story.rs:114-120]().

- **`text`**: The raw `String` containing text content intermixed with special codepoints representing formatting breaks, layout hooks, and inline objects.
- **`paras`**: A `Vec<ParaFormat>` containing one paragraph descriptor per paragraph [crates/doc/src/story.rs:67-79](). Paragraphs are demarcated by `\n` characters. The final paragraph lacks a trailing separator.
- **`chars`**: A `Vec<CharRun>` representing sequential character styling ranges that together span exactly `text.len()` bytes [crates/doc/src/story.rs:106-110]().

```mermaid
graph TD
    Story[DocStory] --> Text["text: String"]
    Story --> Paras["paras: Vec<ParaFormat>"]
    Story --> Chars["chars: Vec<CharRun>"]
    Story --> Frames["frames: Vec<ItemId>"]
    Paras --> ParaFmt["ParaFormat { style, para: ParaAttrs, chars, table }"]
    Chars --> CharRun["CharRun { len, format: CharFormat { style, over: CharAttrs } }"]

    sub-title["Natural Language Space to Code Entity Space: Story Layout"]
    style Story fill:none,stroke:#000
    style Text fill:none,stroke:#000
    style Paras fill:none,stroke:#000
    style Chars fill:none,stroke:#000
```
*Figure 1: Relationship between raw story text, paragraph layouts (`ParaFormat`), and character runs (`CharRun`).*

Sources: `crates/doc/src/story.rs` [crates/doc/src/story.rs:1-152]()

### Special Codepoints
Special characters act as inline markers for layout objects, page properties, and footnotes:
- **`PAGE_NUMBER`** (`\u{E000}`): Dynamic page number expansion [crates/doc/src/story.rs:27-27]().
- **`FOOTNOTE_REF`** (`\u{E00A}`): Reference marker linked to `Story::notes` [crates/doc/src/notes.rs:22-22]().
- **`ANCHOR_MARK`** (`\u{E00B}`): Text anchor destination for hyperlinks and cross-references [crates/doc/src/xref.rs:20-20]().
- **`XREF_MARK`** (`\u{E00C}`): Cross-reference source block [crates/doc/src/xref.rs:22-22]().
- **`TABLE_ANCHOR`** (`\u{E009}`): Paragraph-level anchor referencing inline tables in `Story::tables` [crates/doc/src/story.rs:37-37]().

Sources: `crates/doc/src/story.rs` [crates/doc/src/story.rs:27-40](), `crates/doc/src/notes.rs` [crates/doc/src/notes.rs:22-22](), `crates/doc/src/xref.rs` [crates/doc/src/xref.rs:19-22]()

---

## 2. Text Attributes: Sparse Attrs & Resolved Props

Text formatting relies on a dual structure generated via the `attr_set!` macro (`crates/doc/src/attrs.rs`) [crates/doc/src/attrs.rs:1-4]:
1. **Sparse Attributes (`CharAttrs` / `ParaAttrs`)**: Fields are encapsulated in `Option<T>`. Unset fields evaluate to `None`, indicating inheritance from parent styles or defaults [crates/doc/src/attrs.rs:23-28]().
2. **Resolved Properties (`CharProps` / `ParaProps`)**: Fully resolved concrete values used directly by the composition engine (`designcraft-compose`) [crates/doc/src/attrs.rs:30-41]().

```mermaid
graph TD
    SparseAttrs["CharAttrs / ParaAttrs (Option<T>)"] -->|"merge(&other)"| InheritedAttrs["Merged Sparse Attrs"]
    InheritedAttrs -->|"Base Style Resolution"| ResolvedProps["CharProps / ParaProps (Concrete T)"]
    ResolvedProps -->|"designcraft_compose"| LayoutEngine["Glyph Placement & Line Breaking"]

    sub-title["Natural Language Space to Code Entity Space: Attribute Resolution Pipeline"]
    style SparseAttrs fill:none,stroke:#000
    style InheritedAttrs fill:none,stroke:#000
    style ResolvedProps fill:none,stroke:#000
    style LayoutEngine fill:none,stroke:#000
```
*Figure 2: Pipeline from sparse local overrides to resolved layout properties.*

Key methods provided by `attr_set!` include:
- `merge(&mut self, other: &Self)`: Overlays fields set in `other` onto `self` [crates/doc/src/attrs.rs:43-47]().
- `retain_differences(&mut self, base: &Prop)`: Strips local override fields that match the base style values [crates/doc/src/attrs.rs:55-58]().
- `diff_from(&self, base: &Prop) -> Self`: Computes explicit deltas against a base configuration [crates/doc/src/attrs.rs:81-85]().

Sources: `crates/doc/src/attrs.rs` [crates/doc/src/attrs.rs:1-114]()

---

## 3. Style Hierarchies

Styles are categorized into distinct document collections:
- **Paragraph Styles**: Composite descriptors containing paragraph geometry rules (`ParaAttrs`) and base character properties (`CharAttrs`) [crates/doc/src/story.rs:67-79]().
- **Character Styles**: Pure character formatting overrides (`CharAttrs`) [crates/doc/src/story.rs:90-102]().
- **Object Styles**: Fill, stroke, corner effect, and text frame properties applied to container frames (`crates/doc/src/item.rs`) [crates/doc/src/swatch_refs.rs:181-191]().
- **Table & Cell Styles**: Grid geometry, alternating row fills, and stroke maps for tables (`crates/doc/src/table.rs`) [crates/doc/src/swatch_refs.rs:192-208]().

When executing style redefinition commands (e.g., `style.paragraph.redefine`), the engine captures selection properties, updates the master style definition in `Document::styles`, and strips redundant local overrides from the source paragraphs [crates/engine/src/cmd/style.rs:22-47]().

Sources: `crates/engine/src/cmd/style.rs` [crates/engine/src/cmd/style.rs:22-100](), `crates/doc/src/story.rs` [crates/doc/src/story.rs:67-102]()

---

## 4. Swatch References & Integrity

Colors and gradients are managed via named swatches stored within the document container. Because styles, paragraph borders, text runs, rules, table cells, and page item effects refer to swatches by string names, renaming a swatch requires cascading updates across the entire document model [crates/doc/src/swatch_refs.rs:1-150]().

The `Document::rename_swatch_refs` method traverses all model components to maintain referential integrity:

```mermaid
graph TD
    DocRename["Document::rename_swatch_refs(from, to)"] --> Swatches["Swatches & Tints"]
    DocRename --> ColorGroups["Color Groups & Inks"]
    DocRename --> Styles["Paragraph, Character, Object, Cell Styles"]
    DocRename --> Stories["Stories (Text Fills, Strokes, Underlines, Kenten, Ruby)"]
    DocRename --> Tables["Tables & Cell Strokes"]
    DocRename --> Footnotes["Footnotes & Endnotes Rules"]

    sub-title["Natural Language Space to Code Entity Space: Swatch Reference Renaming"]
    style DocRename fill:none,stroke:#000
    style Swatches fill:none,stroke:#000
    style ColorGroups fill:none,stroke:#000
    style Styles fill:none,stroke:#000
    style Stories fill:none,stroke:#000
    style Tables fill:none,stroke:#000
    style Footnotes fill:none,stroke:#000
```
*Figure 3: Scope of reference updates during a swatch rename operation.*

Sources: `crates/doc/src/swatch_refs.rs` [crates/doc/src/swatch_refs.rs:1-230]()

---

## 5. Variables, Cross-References and Notes

### Text Variables
Dynamic text elements (such as running headers, creation dates, page counts, and custom metadata variables) are resolved at composition time via handlers defined in `crates/compose/src/vars.rs`.

### Cross-References & Text Anchors
Cross-references use `XREF_MARK` characters paired with `CrossRef` structures pointing to target `TextAnchor` identifiers (`ANCHOR_MARK`) [crates/doc/src/xref.rs:1-40](). 
- The `xref::expand` function evaluates formatting definitions (e.g., `<fullPara />`, `<pageNum />`) against actual destination properties (`XrefValues`) during composition [crates/doc/src/xref.rs:46-82]().
- Unlike traditional desktop publishing packages that require manual update passes, references are continuously synchronized during layout [crates/doc/src/xref.rs:1-7]().

### Footnotes & Endnotes
Footnote references (`FOOTNOTE_REF`) embed independent frameless `Story` instances stored within `Story::notes` [crates/doc/src/notes.rs:1-36]().
- Numbering styles, restart rules (`NoteRestart`), placement constraints, and divider line formatting are governed by document-wide `FootnoteOptions` [crates/doc/src/notes.rs:38-106]().
- Footnote paragraphs are composed dynamically within the bottom flow region of the column containing their reference mark.

Sources: `crates/doc/src/xref.rs` [crates/doc/src/xref.rs:1-122](), `crates/doc/src/notes.rs` [crates/doc/src/notes.rs:1-129]()

---

# Page: Tables

# Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compose/src/table.rs](crates/compose/src/table.rs)
- [crates/doc/src/styles.rs](crates/doc/src/styles.rs)
- [crates/doc/src/table.rs](crates/doc/src/table.rs)
- [crates/engine/src/cmd/table.rs](crates/engine/src/cmd/table.rs)
- [crates/engine/src/tests_table.rs](crates/engine/src/tests_table.rs)
- [crates/ui-egui/src/panels/table.rs](crates/ui-egui/src/panels/table.rs)

</details>



Tables in DesignCraft provide structured grid layouts embedded directly within text stories via a special `TABLE_ANCHOR` character [crates/doc/src/table.rs:3-5](). Each cell contains an independent frameless story [crates/doc/src/table.rs:7-9]() that is composed into the cell's bounding box [crates/compose/src/table.rs:3-6](). This page details the data model, composition pipeline, command execution semantics, and user interface panel for tables.

---

## 1. Table Data Model and Storage

A table is anchored to a single paragraph within a parent `Story`. The paragraph format's table field references the table ID within `Story::tables` [crates/doc/src/table.rs:3-5](). Deleting the anchor character removes the table from the document model [crates/doc/src/table.rs:3-5]().

The grid consists of rows and columns stored in row-major order [crates/doc/src/table.rs:7-9](). 
- `Row`: Defines height, row height mode (`RowHeightMode::AtLeast` or `RowHeightMode::Exactly`), and row kind (`RowKind::Header`, `Body`, or `Footer`) [crates/doc/src/table.rs:19-35]().
- `Column`: Defines column width [crates/doc/src/table.rs:51-55]().
- `Cell`: Contains row and col span, a nested `Story` for its text content, fill swatch, fill tint, cell insets `[top, left, bottom, right]`, vertical justification, first baseline offset options, text rotation, and individual cell edge strokes (`CellStroke`) [crates/doc/src/table.rs:172-209]().

```mermaid
graph TD
    ParentStory["Story (Parent Text)"] -->|TABLE_ANCHOR| TableAnchor["Paragraph ParaFormat"]
    TableAnchor -->|TableId| TableObj["Table Struct"]
    TableObj --> Rows["Vec<Row>"]
    TableObj --> Cols["Vec<Column>"]
    TableObj --> Cells["Vec<Cell> (Row-Major)"]
    Cells --> CellItem["Cell Struct"]
    CellItem --> CellText["Story (Frameless Cell Content)"]
    CellItem --> CellStrokes["[CellStroke; 4]"]
```
*Diagram 1: Data Model Mapping to Code Entities*

Sources: [crates/doc/src/table.rs:1-209]()

---

## 2. Table Composition Engine

The composition engine (`designcraft-compose`) handles table layout during text flow [crates/compose/src/table.rs:1-7](). Tables are laid out at their anchor paragraph position [crates/compose/src/table.rs:1-7]().

### Layout Flow and Splitting

When `place_table` executes, column widths are scaled down to fit the text column [crates/compose/src/table.rs:3-4, 166-177](). Each cell story is composed independently via `compose_cell`, applying cell insets and baseline constraints [crates/compose/src/table.rs:3-4, 124-161](). 
- **Row Heights**: A row's height is determined by the maximum height of its single-row cells or its fixed height [crates/compose/src/table.rs:3-6]().
- **Pagination & Spanning**: Rows that exceed the bottom of the current frame or column continue into subsequent frames/columns, repeating header and footer rows [crates/compose/src/table.rs:3-6](). Rows joined by row spans are atomic and never split across column boundaries [crates/compose/src/table.rs:3-6]().

```mermaid
graph TD
    AnchorPoint["place_table()"] --> ScaleCols["Scale Column Widths to Fit Frame"]
    ScaleCols --> LoopCells["Iterate Cells in Table"]
    LoopCells --> ComposeCell["compose_cell() -> CellLayout"]
    ComposeCell --> ComputeRowHeights["Determine Max Row Height"]
    ComputeRowHeights --> FitCheck{"Fits Current Column?"}
    FitCheck -->|Yes| EmitFrag["Emit TableFrag & PlacedCells"]
    FitCheck -->|No| BreakFrag["Split Fragment & Repeat Header/Footer Rows"]
```
*Diagram 2: Composition Pipeline Code Flow*

Sources: [crates/compose/src/table.rs:1-177]()

---

## 3. Table Commands and Session API

Table editing commands are registered in `crates/engine/src/cmd/table.rs` [crates/engine/src/cmd/table.rs:1-24](). Commands target the table at the current text selection caret, selected cells, or an explicitly provided `{story, table}` coordinate pair [crates/engine/src/cmd/table.rs:4-7]().

### Command Registry Groups

- **Cell Styles**: `style.cell.create`, `style.cell.apply`, `style.cell.edit` manage cell appearance definitions [crates/engine/src/cmd/table.rs:26-83]().
- **Table Styles**: `style.table.create`, `style.table.apply`, `style.table.edit` manage overarching table styling [crates/engine/src/cmd/table.rs:26-83]().
- **Structure Commands**: 
  - `table.insert`: Creates a new table at the text insertion point [crates/engine/src/cmd/table.rs:87-95]().
  - `table.convertFromText` / `table.convertToText`: Conversions between delimited text structures and grid cells [crates/engine/src/cmd/table.rs:97-113]().
  - `table.insertRow`, `table.insertColumn`, `table.deleteRow`, `table.deleteColumn`: Grid mutation commands [crates/engine/src/cmd/table.rs:115-178]().

Sources: [crates/engine/src/cmd/table.rs:1-178]()

---

## 4. The Table Panel UI

The user interface panel located at `crates/ui-egui/src/panels/table.rs` provides interactive access to table properties via `egui` [crates/ui-egui/src/panels/table.rs:1-11]().

### Panel Components

- **Context Detection**: If the user cursor is outside a table, the panel displays a prompt to create one [crates/ui-egui/src/panels/table.rs:11-23]().
- **Grid Controls**: Provides inputs to adjust row and column counts, row height modes (`AtLeast` vs `Exactly`), column widths, and cell insets [crates/ui-egui/src/panels/table.rs:97-136]().
- **Style Assignment**: Dropdowns allow applying existing table and cell styles or creating new styles from current selections [crates/ui-egui/src/panels/table.rs:63-96]().
- **Row/Column Movement**: Buttons execute `table.moveRow` and `table.moveColumn` commands via the session dispatch runner [crates/ui-egui/src/panels/table.rs:31-61]().

Sources: [crates/ui-egui/src/panels/table.rs:1-136]()

---

# Page: Composition & Typography Engine

# Composition & Typography Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compose/src/breaker.rs](crates/compose/src/breaker.rs)
- [crates/compose/src/lib.rs](crates/compose/src/lib.rs)
- [crates/compose/src/shape.rs](crates/compose/src/shape.rs)
- [crates/compose/src/tests.rs](crates/compose/src/tests.rs)
- [crates/doc/src/attrs.rs](crates/doc/src/attrs.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)

</details>



The `designcraft-compose` crate (`crates/compose/src/lib.rs`) is the core layout and typography engine for the DesignCraft publishing platform. Its primary responsibility is transforming raw document stories—collections of text, runs, paragraphs, and anchored objects—into fully styled, shaped, line-broken, and positioned glyph structures mapped across threaded text frames, columns, and pages. 

As a parent page, this document provides a high-level architectural overview of the composition pipeline and data models. For comprehensive technical details on specific sub-domains, refer to the child pages:
- [Text Shaping and Fonts](#3.1)
- [Line Breaking and Frame Composition](#3.2)
- [CJK and Bidirectional Typography](#3.3)

---

## 3.1 The Composition Pipeline

When a document story changes or is initially rendered, the high-level entry point `compose_story` coordinates style resolution, shaping, line breaking, frame placement, and overset calculations [crates/compose/src/lib.rs:3-9]. 

The pipeline bridges high-level semantic text representation in Natural Language Space to concrete coordinate-space layout entities in Code Entity Space.

### Pipeline Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Story Text & Styles"]
    end

    subgraph "Code Entity Space"
        A --> B["compose_story() / crates/compose/src/lib.rs"]
        B --> C["Style Resolution"]
        C --> D["shape::shape_para() / crates/compose/src/shape.rs"]
        D --> E["breaker::KnuthPlass / crates/compose/src/breaker.rs"]
        E --> F["Frame & Column Placement"]
        F --> G["ComposedStory / PlacedGlyph"]
    end
```
Sources: `crates/compose/src/lib.rs:1-9`, `crates/compose/src/shape.rs:1-10`, `crates/compose/src/breaker.rs:1-5`

---

## 3.2 Text Shaping, Styles, and Fonts

Text shaping converts unicode code points into positioned glyph runs with appropriate OpenType features, optical kerning, and fallback handling. 

The composition engine maintains distinct style attribution models:
- **`RunStyle`**: Shared visual attributes such as fill/stroke swatches, tints, weights, underlining/strikethroughs, skew, warichu configurations, and kenten settings [crates/compose/src/lib.rs:58-107].
- **`Glyph`**: The pre-break shaped glyph container carrying font face references, raw advancements, scaling parameters (`sx`, `sy`), ascents/descents, and CJK/bidi structural flags [crates/compose/src/shape.rs:13-82].
- **`PlacedGlyph`**: The final positioned output entity containing absolute inner-frame coordinates (`x`), relative baseline offsets (`y`), advancement values, and visibility flags [crates/compose/src/lib.rs:139-165].

For deep dives into `shape_para`, word caching, OpenType feature application, and font database scopes (`FontDb`), see [Text Shaping and Fonts](#3.1).

### Core Typographic Entities

```mermaid
classDiagram
    class RunStyle {
        +String fill
        +f32 fill_tint
        +bool underline
        +bool strikethrough
        +f64 size
        +Option<KentenMark> kenten_mark
        +Option<Shatai> shatai
    }

    class Glyph {
        +FaceRef face
        +u32 gid
        +f64 adv
        +f64 size
        +u32 style
        +bool upright
    }

    class PlacedGlyph {
        +char rendered_char
        +f64 x
        +f64 y
        +f64 adv
        +u32 style
        +bool visible
    }

    RunStyle <-- Glyph : references
    Glyph --> PlacedGlyph : transforms into
```
Sources: `crates/compose/src/lib.rs:58-165`, `crates/compose/src/shape.rs:13-82`

---

## 3.3 Line Breaking and Frame Distribution

Once paragraphs are shaped into linear sequences of glyphs and spaces, the breaking subsystem determines optimal line boundaries and distributes them across columns and threaded text frames.

- **Paragraph Breakers**: Supports both Knuth-Plass total-fit paragraph optimization and single-line greedy breakers [crates/compose/src/breaker.rs:1-4].
- **H&J Tiers (Hyphenation & Justification)**: Prioritizes elastic material across tiers—word spaces first, then letter spacing, followed by glyph horizontal scaling—using cost functions defined in `tiered_ratio` [crates/compose/src/breaker.rs:6-128].
- **Frame Threading & Overset**: Flows text across linked frames, computing geometry constraints, baseline grids, and overset conditions [crates/compose/src/lib.rs:3-9].

For further details on Knuth-Plass parameters, H&J tiers, exclusions, text wrap contour modes, baseline grids, and footnotes/endnotes composition, see [Line Breaking and Frame Composition](#3.2).

Sources: `crates/compose/src/lib.rs:1-9`, `crates/compose/src/breaker.rs:1-166`

---

## 3.4 CJK, Ruby, and Bidirectional Typography

DesignCraft provides robust support for East Asian typographic conventions and complex scripts:
- **Mojikumi & Kinsoku**: Spacing rules between punctuation, kana, and ideographs, alongside line-start/line-end character restriction handling.
- **Advanced Annotation**: Vertical-in-horizontal (`tate-chu-yoko`), Ruby annotations, Warichu stacked lines, Kenten emphasis marks, Shatai scaling, and Jidori justification [crates/compose/src/lib.rs:13-33].
- **Bidirectional Support**: RTL script layout and bidi level ordering integrated directly into the shaping pipeline.

For detailed explanations of layout modules (`mojikumi`, `kenten`, `ruby`, `warichu`, `shatai`), grid composition, and RTL text handling, see [CJK and Bidirectional Typography](#3.3).

Sources: `crates/compose/src/lib.rs:13-34`

---

# Page: Text Shaping and Fonts

# Text Shaping and Fonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compose/src/breaker.rs](crates/compose/src/breaker.rs)
- [crates/compose/src/grid.rs](crates/compose/src/grid.rs)
- [crates/compose/src/lib.rs](crates/compose/src/lib.rs)
- [crates/compose/src/shape.rs](crates/compose/src/shape.rs)
- [crates/compose/src/shatai.rs](crates/compose/src/shatai.rs)
- [crates/compose/src/tests.rs](crates/compose/src/tests.rs)
- [crates/doc/src/attrs.rs](crates/doc/src/attrs.rs)
- [crates/doc/src/cjk_settings.rs](crates/doc/src/cjk_settings.rs)
- [crates/doc/src/otf.rs](crates/doc/src/otf.rs)
- [crates/engine/src/cmd/fonts.rs](crates/engine/src/cmd/fonts.rs)
- [crates/engine/src/cmd/preflight.rs](crates/engine/src/cmd/preflight.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)
- [crates/fonts/src/features.rs](crates/fonts/src/features.rs)
- [crates/fonts/src/fontdb.rs](crates/fonts/src/fontdb.rs)
- [crates/fonts/src/kind.rs](crates/fonts/src/kind.rs)
- [crates/fonts/src/lib.rs](crates/fonts/src/lib.rs)
- [crates/fonts/src/tests_sysfonts.rs](crates/fonts/src/tests_sysfonts.rs)
- [crates/fonts/src/tests_vertical.rs](crates/fonts/src/tests_vertical.rs)
- [crates/fonts/src/vertical.rs](crates/fonts/src/vertical.rs)
- [crates/ui-egui/src/panels/typography.rs](crates/ui-egui/src/panels/typography.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)

</details>



This page documents the text shaping, font management, and glyph database subsystems in DesignCraft. It covers how raw document story text is converted into styled, shaped, and positioned glyph runs via `designcraft-compose` and `designcraft-fonts`, utilizing HarfBuzz-backed shaper engines (`harfrust`), Skrifa outline tools, and OpenType feature pipelines.

---

## 1. Font Database and Scopes (`FontDb`, System & Document Fonts)

The `designcraft-fonts` crate manages all available typography through `FontDb` [crates/fonts/src/fontdb.rs:1-140](). Fonts are loaded from four distinct scopes tracked by `FontSource` [crates/fonts/src/fontdb.rs:50-60]().

### Font Sources and Scopes
* **Bundled (`FontSource::Bundled`)**: Open Font License (OFL) fonts compiled directly into the binary (e.g., Source Sans 3, Source Serif 4, Inter, JetBrainsMono) [crates/fonts/src/fontdb.rs:26-40]().
* **Memory (`FontSource::Memory`)**: In-memory font blobs injected dynamically [crates/fonts/src/fontdb.rs:54]().
* **Installed (`FontSource::Installed`)**: System-level and user-level font installation folders discovered lazily or on reload [crates/fonts/src/fontdb.rs:56]().
* **Document (`FontSource::Document`)**: Fonts bundled alongside a document inside its `Document Fonts` folder [crates/fonts/src/fontdb.rs:58-74]().

To prevent untrusted files from exhausting host memory during document loading, `Document Fonts` parsing enforces strict file and byte limits (`MAX_DOCUMENT_FONT_FILES`, `MAX_DOCUMENT_FONT_BYTES`, `MAX_DOCUMENT_FONTS_TOTAL`) [crates/fonts/src/fontdb.rs:77-80]().

Diagram: Font Resolution Architecture (Natural Language to Code Entity Space)

```mermaid
graph TD
    A["SystemFontsFolder"] -->|ScansPath| B["FontDb::with_font_dirs"]
    C["DocumentFontsFolder"] -->|LoadsScoped| D["FontDb::load_document_fonts"]
    B --> E["FontFace"]
    D --> E
    E --> F["FaceRef::of"]
    F --> G["ScopedFonts"]
    
    subgraph "FontDb Crate Layer"
    B
    D
    E
    F
    G
    end
```
Sources: [crates/fonts/src/fontdb.rs:50-90](), [crates/fonts/src/tests_sysfonts.rs:108-135]()

---

## 2. Paragraph Shaping (`shape_para` and Glyph Models)

Story text flows through style resolution into paragraph shaping. The style resolution system relies on macro-generated sparse attributes (`CharAttrs`) and fully resolved properties (`CharProps`) [crates/doc/src/attrs.rs:1-35]().

### Shaping Flow
1. **Direction and Script Partitioning**: `direction_runs` inspects Unicode bidi classes and scripts to split strings into distinct directional slices [crates/fonts/src/lib.rs:119-144]().
2. **Glyph Generation**: `shape` invokes the HarfBuzz-based shaper (`harfrust`), returning unscaled glyph IDs, cluster metadata, and raw font-unit advances (`ShapedGlyph`) [crates/fonts/src/lib.rs:69-87]().
3. **Paragraph Structuring**: `ShapedPara` bundles the resulting `Glyph` sequence alongside its source byte range [crates/compose/src/shape.rs:107-112]().

Each `Glyph` holds scale factors (`sx`, `sy`), bounding metrics (ascent, cap-height, x-height), spacing parameters, and OpenType flags [crates/compose/src/shape.rs:13-82]().

```mermaid
graph TD
    A["StoryText"] --> B["direction_runs"]
    B --> C["shape"]
    C --> D["ShapedGlyph"]
    D --> E["Glyph"]
    E --> F["ShapedPara"]
    
    subgraph "designcraft-compose & fonts"
    B
    C
    D
    E
    F
    end
```
Sources: [crates/compose/src/shape.rs:1-112](), [crates/fonts/src/lib.rs:69-144]()

---

## 3. OpenType Features and Optical Kerning

OpenType features are parsed from strings (e.g., `+liga`, `-kern`, `ss01`) using `feature()` into `harfrust::Feature` structs applied during the shaping pass [crates/fonts/src/lib.rs:100-110]().

### Optical Kerning and Spacing Tiers
Paragraph formatting parameters and spacing constraints (`Spacing`) determine the elastic behavior of glyphs during composition [crates/compose/src/breaker.rs:26-55](). Justification material is prioritized across three discrete tiers:
1. **Word Spaces**: Adjusted first within `word_min` to `word_max` boundaries [crates/compose/src/breaker.rs:9-95]().
2. **Letter Tracking**: Uniformly applied via `letter_min` and `letter_max` fraction settings [crates/compose/src/breaker.rs:32-35]().
3. **Glyph Horizontal Scaling**: Applied as a last resort via `glyph_min` and `glyph_max` scales [crates/compose/src/breaker.rs:36-39]().

The `tiered_ratio` function computes penalties and feasibility checks for line-fitting adjustments [crates/compose/src/breaker.rs:135-158]().

Sources: [crates/fonts/src/lib.rs:100-110](), [crates/compose/src/breaker.rs:26-158]()

---

## 4. Word Cache and Composition Caching

To optimize interactive editing performance, shaped and composed stories are managed through a thread-safe composition cache (`Cache`). 

When fonts are reloaded via the user menu (`font.reload`), the composition cache is explicitly flushed and invalidated to prevent stale metrics or missing glyph representations from persisting on screen [crates/engine/src/cmd/fonts.rs:43-51]().

Sources: [crates/engine/src/cmd/fonts.rs:40-51](), [crates/compose/src/cache.rs:1-50]()

---

## 5. Placed Glyph Runs and Metrics

Once line breaking and frame placement are completed, `PlacedGlyph` structs represent finalized, absolute coordinates in frame inner space [crates/compose/src/lib.rs:9-165]().

### PlacedGlyph Structure
* `rendered_char`: The character drawn, including substituted or generated symbols [crates/compose/src/lib.rs:142]().
* `face`: A lightweight `FaceRef` handle referencing the backing font face [crates/compose/src/lib.rs:143]() [crates/fonts/src/fontdb.rs:145-148]().
* `x`, `y`, `adv`: Absolute inner-space horizontal placement and relative baseline offsets [crates/compose/src/lib.rs:144-146]().
* `style`: Index into the composed story's `RunStyle` table, which holds stroke, fill, tint, underlining rules (`Rule`), and ruby/warichu specs [crates/compose/src/lib.rs:57-149]().

Preflight routines scan `PlacedGlyph` collections to catch missing font glyphs (identifiable by `gid == 0` or placeholder status) before print export or PDF generation [crates/engine/src/cmd/preflight.rs:46-75]().

Sources: [crates/compose/src/lib.rs:57-165](), [crates/engine/src/cmd/preflight.rs:46-75]()

---

# Page: Line Breaking and Frame Composition

# Line Breaking and Frame Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compose/src/breaker.rs](crates/compose/src/breaker.rs)
- [crates/compose/src/cache.rs](crates/compose/src/cache.rs)
- [crates/compose/src/lib.rs](crates/compose/src/lib.rs)
- [crates/compose/src/notes.rs](crates/compose/src/notes.rs)
- [crates/compose/src/overlay.rs](crates/compose/src/overlay.rs)
- [crates/compose/src/shape.rs](crates/compose/src/shape.rs)
- [crates/compose/src/tests.rs](crates/compose/src/tests.rs)
- [crates/doc/src/attrs.rs](crates/doc/src/attrs.rs)
- [crates/engine/src/autosize.rs](crates/engine/src/autosize.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)
- [crates/engine/src/cmd/variables.rs](crates/engine/src/cmd/variables.rs)
- [crates/engine/src/tests_autosize.rs](crates/engine/src/tests_autosize.rs)

</details>



## Purpose & Scope
This page details the text composition engine inside `designcraft-compose`, specifically how shaped paragraph glyphs are transformed into formatted lines, distributed across threaded frames, wrapped around exclusions, cached for performance, and supplemented by footnotes/endnotes. 

Sources: `crates/compose/src/lib.rs:1-12`

---

## 1. Line Breaking Engines: Knuth-Plass and Greedy
The composition engine provides two distinct line-breaking strategies within `crates/compose/src/breaker.rs`:
- **Knuth-Plass Total Fit**: Used for standard paragraph composition, evaluating total paragraph demerits across line breaks to optimize spacing consistency and avoid hyphenation cascades.
- **Greedy First Fit**: Used for single-line inputs or unconstrained text runs where global optimization is unnecessary.

```mermaid
graph TD
    subcode["crates/compose/src/breaker.rs"]
    subcode_lib["crates/compose/src/lib.rs"]
    
    ParagraphInput["ParagraphGlyphs"] --> BreakerSelector["BreakerChoice"]
    BreakerSelector -->|Paragraph| KnuthPlass["KnuthPlassTotalFit"]
    BreakerSelector -->|SingleLine| Greedy["GreedyFirstFit"]
    KnuthPlass --> LineBreaks["Vec<Break>"]
    Greedy --> LineBreaks
    LineBreaks --> FrameComposer["compose_story"]

    style ParagraphInput fill:none
    style BreakerSelector fill:none
    style KnuthPlass fill:none
    style Greedy fill:none
    style LineBreaks fill:none
    style FrameComposer fill:none
```
*Figure 1: Line breaking engine dispatch mapping natural paragraph flow into line breaks.*

Sources: `crates/compose/src/breaker.rs:1-10`, `crates/compose/src/lib.rs:3-8`

---

## 2. H&J Tiers and Elastic Material
Justification and Hyphenation (H&J) rely on *prioritized elastic material* configured via `Spacing` parameters in `crates/compose/src/breaker.rs`. When expanding or compressing a line to match its measure, the composer consumes elastic space in a strict priority order:
1. **Word Spaces**: Scaled between `word_min` and `word_max`.
2. **Letter Spaces**: Distributed uniformly between glyphs using `letter_min` to `letter_max`.
3. **Glyph Scaling**: Horizontal scaling factor ranging from `glyph_min` to `glyph_max`.

Each tier carries a relative cost defined by `TIER_COST`, evaluated through `tiered_ratio`:

```rust
pub const TIER_COST: [f64; 3] = [1.0, 0.75, 1.0];
```

If adjustment requirements exceed all three tiers, word spaces expand unboundedly, yielding an H&J overflow demerit.

```mermaid
graph TD
    subcode["crates/compose/src/breaker.rs"]
    
    TargetMeasure["TargetLineMeasure"] --> TierCheck["tiered_ratio"]
    TierCheck --> Tier1["Tier 0: Word Spaces (TIER_COST = 1.0)"]
    TierCheck --> Tier2["Tier 1: Letter Spacing (TIER_COST = 0.75)"]
    TierCheck --> Tier3["Tier 2: Glyph Scaling (TIER_COST = 1.0)"]
    Tier1 --> Feasible["Valid Layout Line"]
    Tier2 --> Feasible
    Tier3 --> Feasible
    TierCheck -->|Overflow| Overflow["Unbounded Word Space Stretch"]

    style TargetMeasure fill:none
    style TierCheck fill:none
    style Tier1 fill:none
    style Tier2 fill:none
    style Tier3 fill:none
    style Feasible fill:none
    style Overflow fill:none
```
*Figure 2: H&J priority tiers and elastic material consumption hierarchy.*

Sources: `crates/compose/src/breaker.rs:6-158`

---

## 3. Exclusions and Text Wrap
Text flowing through frames must respect obstacle items on the page spread. Contour wrapping, bounding box wrapping, and adjacent story exclusion areas are computed dynamically. 

During line placement, the available horizontal measure for each line is clipped against intersecting wrap regions obtained via neighbour extraction (`crates/compose/src/wrap.rs`). If a wrap shape intersects a text frame, the line breaker adjusts `x0` and `x1` per baseline.

Sources: `crates/compose/src/tests.rs:16-16`, `crates/compose/src/cache.rs:109-119`

---

## 4. Threaded Frame Placement and Overset
Stories flow sequentially through a linked list of text frames (`Document::thread`). The function `compose_story` processes frames in thread order:
- Text is distributed across columns and frames, respecting first-baseline offsets, leading, space before/after paragraphs, and baseline grids.
- If text exceeds the capacity of the final threaded frame, an **overset** condition is triggered.
- Overset status and position are exposed via `ComposedStory::is_overset()` and `overset_at`.

```rust
#[test]
fn small_frame_oversets() {
    let (d, sid, _) = doc_with(LOREM, Rect::new(0.0, 0.0, 200.0, 40.0), ParaAttrs::default());
    let cs = compose_story(&d, sid, &ComposeOptions::default());
    assert!(cs.is_overset());
}
```

Sources: `crates/compose/src/tests.rs:95-102`, `crates/compose/src/tests.rs:105-118`

---

## 5. Composition Cache
To maintain interactive frame-rate performance, layout outputs are managed by `Cache` in `crates/compose/src/cache.rs`.

```mermaid
graph TD
    subcode["crates/compose/src/cache.rs"]
    
    DocumentModel["Document"] --> SigGen["doc_signature & sections_hash"]
    SigGen --> CacheLookup["Cache::get_on"]
    CacheLookup -->|Hit| ReturnCached["Arc<ComposedStory>"]
    CacheLookup -->|Miss| FreshCompose["compose_story"]
    FreshCompose --> StoreCache["Cache Map Insertion"]
    StoreCache --> ReturnCached

    style DocumentModel fill:none
    style SigGen fill:none
    style CacheLookup fill:none
    style ReturnCached fill:none
    style FreshCompose fill:none
    style StoreCache fill:none
```
*Figure 3: Composition cache validation and signature verification data flow.*

An entry remains valid only while underlying allocation pointers and revisions remain unchanged across:
- The story `Arc` and its revision counter (`st.rev`).
- The styles container `Arc`.
- Frame items and wrapping objects on intersecting spreads.

Sources: `crates/compose/src/cache.rs:1-58`, `crates/compose/src/cache.rs:61-85`

---

## 6. Footnotes and Endnotes Composition
Footnote layout is coordinated by `Notes` in `crates/compose/src/notes.rs`. 
- When a line containing footnote reference characters (`FOOTNOTE_REF`) is composed, each referenced footnote is rendered at the target column width.
- The host column's available height is reduced by the footnote's height plus required vertical spacing.
- Footnotes are stacked at the base of the column or shared across columns when `span_columns` is enabled.

```rust
/// Height of footnotes stacked baseline to baseline, from the top of the footnote area to the
/// last footnote's descent.
fn stack_height<'a>(notes: impl IntoIterator<Item = &'a NoteMetrics>, space_between: f64) -> f64 { ... }
```

Sources: `crates/compose/src/notes.rs:1-16`, `crates/compose/src/notes.rs:49-63`, `crates/compose/src/notes.rs:65-98`

---

# Page: CJK and Bidirectional Typography

# CJK and Bidirectional Typography

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compose/src/mojikumi.rs](crates/compose/src/mojikumi.rs)
- [crates/compose/src/ruby.rs](crates/compose/src/ruby.rs)
- [crates/doc/src/mojikumi.rs](crates/doc/src/mojikumi.rs)
- [crates/ui-egui/src/dialogs/style_cjk.rs](crates/ui-egui/src/dialogs/style_cjk.rs)
- [crates/ui-egui/src/rtl.rs](crates/ui-egui/src/rtl.rs)
- [docs/cjk.md](docs/cjk.md)
- [docs/mojikumi.md](docs/mojikumi.md)

</details>



## Purpose and Scope

This page documents the technical implementation of East Asian (CJK) typesetting—including Mojikumi, Kinsoku, Tate-chu-yoko, Kenten, Ruby, Warichu, Shatai, Jidori, grid composition—and Bidirectional (RTL/Arabic) typography within the DesignCraft layout and composition engine. The engine targets Adobe InDesign 2026 parity, adhering to W3C standards (JLREQ, CLREQ, KLREQ), JIS X 4051, and OpenType vertical/horizontal substitution and metrics specifications.

---

## 1. Mojikumi and Character Spacing

Mojikumi governs spacing rules between punctuation, ideographs, and Latin text classes. In DesignCraft, Mojikumi tables are parsed and validated in `designcraft-doc` and executed during line composition in `designcraft-compose`.

```mermaid
graph TD
    subgraph Natural Language Space
        A["MojikumiTable Preset"] --> B["Character Class Mapping"]
        B --> C["Aki Spacing Rules"]
    end
    subgraph Code Entity Space
        D["crates/doc/src/mojikumi.rs::Rules::resolve"] --> E["crates/compose/src/mojikumi.rs::apply"]
        E --> F["crates/compose/src/mojikumi.rs::distribute"]
    end
    A --> D
    B --> E
    C --> F
```
*Diagram 1: Mapping Mojikumi natural language definitions to resolution and application code structures.*

Sources: `docs/cjk.md` [docs/cjk.md:1-53](), `crates/doc/src/mojikumi.rs` [crates/doc/src/mojikumi.rs:1-76](), `crates/compose/src/mojikumi.rs` [crates/compose/src/mojikumi.rs:1-120]()

The resolution of Mojikumi tables handles base presets (such as `LineEndHalfEm`, `LineEndOneEm`, and `Chinese`) and applies custom row overrides in document order.

- **Class Resolution**: `crates/doc/src/mojikumi.rs` resolves table names via `Rules::resolve` [crates/doc/src/mojikumi.rs:40-76]().
- **Boundary Spacing**: `crates/compose/src/mojikumi.rs` computes cluster widths and applies spacing adjustments using `apply` and `edges` [crates/compose/src/mojikumi.rs:43-137]().
- **Priority Distribution**: `distribute` consumes spacing across continuous gaps in priority order (0 through 10), supporting discrete endpoints [crates/compose/src/mojikumi.rs:139-168]().

Sources: `crates/doc/src/mojikumi.rs` [crates/doc/src/mojikumi.rs:34-143](), `crates/compose/src/mojikumi.rs` [crates/compose/src/mojikumi.rs:43-168]()

---

## 2. Ruby, Kenten, Tate-Chu-Yoko and Shatai

Specialized East Asian inline text ornamentation and transformations are handled during character shaping and layout annotation.

- **Ruby Layout & Overhang**: Ruby annotations (group or per-character jukugo ruby) are shaped via `ruby::shape_ruby` [crates/compose/src/ruby.rs:75-136]() in `crates/compose/src/ruby.rs`. The engine calculates overhang onto neighbouring characters and parent spacing adjustments according to JLReq §3.3 [crates/compose/src/ruby.rs:1-9]().
- **Tate-chu-yoko**: Horizontal-in-vertical composition automatically groups short digit runs (and optional Latin letters) to fit within a single vertical em slot [crates/compose/src/ruby.rs:97-124]().
- **Kenten & Shatai**: Emphasis marks (Kenten) and proportional scaling/slanting (Shatai) modify glyph geometry and rendering matrices through dedicated style attributes (`type.kenten`, `type.shatai`) [docs/cjk.md:45-46]().

Sources: `docs/cjk.md` [docs/cjk.md:43-46](), `crates/compose/src/ruby.rs` [crates/compose/src/ruby.rs:1-136]()

---

## 3. Bidirectional Typography and RTL/Arabic Support

Bidirectional text handling and Arabic script shaping are implemented primarily for user interface labels, chrome, and read-only text elements within the `ui-egui` crate (`crates/ui-egui/src/rtl.rs`).

```mermaid
graph TD
    subgraph Natural Language Space
        A["Logical RTL String"] --> B["Unicode Bidi Analysis"]
        B --> C["Visual Run Reordering"]
        C --> D["Arabic Glyph Joining"]
    end
    subgraph Code Entity Space
        E["crates/ui-egui/src/rtl.rs::has_rtl"] --> F["crates/ui-egui/src/rtl.rs::visual_line"]
        F --> G["crates/ui-egui/src/rtl.rs::widget"]
    end
    A --> E
    B --> F
    C --> F
    D --> G
```
*Diagram 2: Bridging bidirectional natural language text flow to egui layout and visual run reordering code entities.*

Sources: `crates/ui-egui/src/rtl.rs` [crates/ui-egui/src/rtl.rs:1-147]()

- **Directional Detection**: `has_rtl` uses `unicode_bidi::BidiInfo` to determine if a string contains right-to-left or Arabic shaping requirements [crates/ui-egui/src/rtl.rs:32-34]().
- **Visual Line Reordering**: `visual_line` segments text into directional runs via `BidiInfo::visual_runs`, reversing section ordering for RTL runs while preserving the logical string structure for accessibility [crates/ui-egui/src/rtl.rs:94-147]().
- **Isolation**: `isolate` inserts directional formatting controls (such as `\u{2068}` and `\u{2069}`) to embed user-provided names within LTR UI chrome without disrupting reading order [crates/ui-egui/src/rtl.rs:69-73]().

Sources: `crates/ui-egui/src/rtl.rs` [crates/ui-egui/src/rtl.rs:1-147]()

---

## 4. CJK Style UI Dialog Integration

Paragraph and Character Style Options dialogs expose CJK configuration panels when CJK features are enabled [crates/ui-egui/src/dialogs/style_cjk.rs:1-7]().

- **Section Registry**: `SECTIONS` defines the order of CJK dialog panes including Auto Tate-chu-yoko, Tate-chu-yoko, Ruby Placement, Ruby Font, Ruby Color, Kenten, Shatai, Japanese Composition, Grid, and Warichu Settings [crates/ui-egui/src/dialogs/style_cjk.rs:30-43]().
- **Dispatch Logic**: `section_ui` routes rendering and interaction to specific subsection builders based on style attributes and paragraph context [crates/ui-egui/src/dialogs/style_cjk.rs:87-113]().

Sources: `crates/ui-egui/src/dialogs/style_cjk.rs` [crates/ui-egui/src/dialogs/style_cjk.rs:1-113]()

---

# Page: Engine & Command System

# Engine & Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/cmd/object.rs](crates/engine/src/cmd/object.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tooling.rs](crates/engine/src/tooling.rs)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



The `designcraft-engine` crate serves as the headless core and execution coordinator for DesignCraft. Every user-visible action, script execution, or automation request is modeled as a structured command with a stable identifier (e.g., `frame.create`, `file.open`, `transform.move`) and JSON-encoded parameters [crates/engine/src/lib.rs:3-6](). The engine manages active document states (`DocState`), undo/redo transactional histories, file access guards, and pointer/keyboard interaction hosting via the tools subsystem.

For detailed breakdowns of command families, state management, and tooling, refer to the child pages:
- [Session, Commands and Undo](#4.1)
- [Object, Path and Transform Commands](#4.2)
- [Text and Editorial Commands](#4.3)
- [File, Links and Data Merge](#4.4)
- [Tools and Interaction Model](#4.5)

---

## 4.1. Session, Commands and Undo

The `Session` struct manages open documents (`DocState`), global preferences (`Prefs`), tool states, and the active command registry [crates/engine/src/lib.rs:88-187](). Commands are registered via `CommandSpec` definitions containing metadata, menu locations, keyboard shortcuts, enablement guards (`Enabled`), and execution handlers (`Run`) [crates/engine/src/cmd/mod.rs:78-90]().

Transactional edits follow a preview/commit lifecycle. Gesture handlers and interactive tools generate ephemeral preview states that can be committed or rolled back without polluting the persistent undo history. When document mutations occur, the engine records state transitions into `History` with bounded undo/redo stacks [crates/engine/src/lib.rs:71-75]().

```mermaid
graph TD
    UI["User Interface / CLI / MCP"] -->|"Session::execute(id, params)"| Session["Session struct (crates/engine/src/lib.rs)"]
    Session -->|"Lookup"| Registry["CommandSpec Registry (crates/engine/src/cmd/mod.rs)"]
    Registry -->|"Validation"| Guards["Enabled Guards (has_doc, has_selection)"]
    Guards -->|"Execution"| Mutator["DocState Edit Transaction"]
    Mutator -->|"Bump Revision"| Cache["Cache Invalidation & History Record"]

    style Session fill:#fff,stroke:#000,stroke-width:2px
    style Registry fill:#fff,stroke:#000,stroke-width:2px
    style Mutator fill:#fff,stroke:#000,stroke-width:2px
```

For details, see [Session, Commands and Undo](#4.1).

Sources: `crates/engine/src/lib.rs:88-187`, `crates/engine/src/cmd/mod.rs:78-90`

---

## 4.2. Object, Path and Transform Commands

Object-level manipulations—such as frame creation, scaling, rotation, shearing, alignment, live corners, and pathfinder operations—are dispatched through comprehensive command suites [crates/engine/src/cmd/object.rs:1-144](). Selection targets are resolved dynamically via selection utilities or explicit ID parameters [crates/engine/src/cmd/object.rs:46-48]().

Transformations support reference-point anchors (`ref?: 0..8`) and coordinate transformations relative to spreads or pasteboards [crates/engine/src/cmd/object.rs:64-67](). Content-level transforms can be targeted independently from container frames, allowing operators to manipulate nested images or text without altering bounding frame geometries [crates/engine/src/cmd/object.rs:141-143]().

For details, see [Object, Path and Transform Commands](#4.2).

Sources: `crates/engine/src/cmd/object.rs:1-144`

---

## 4.3. Text and Editorial Commands

Text and editorial interactions handle cursor navigation, text insertions, deletions, find-and-change operations, footnotes, endnotes, conditional text, and story editor integration. Caret positions and text selections are tracked within `Selection` structures, bridging high-level editorial edits to the composition and typography engine.

Find-and-change workflows enforce strict domain boundaries [crates/engine/src/cmd/find.rs:20-20](), while style override tracking ensures local formatting can be independently cleared or synced against paragraph and character style hierarchies.

For details, see [Text and Editorial Commands](#4.3).

Sources: `crates/engine/src/cmd/mod.rs:20-20`

---

## 4.4. File, Links and Data Merge

Document lifecycle operations—including file creation (`file.new`), opening (`file.open`), saving (`file.save`), recovery management, asset placement, and document packaging—are centralized in file command specs [crates/engine/src/cmd/file.rs:13-93](). 

Interchange formats such as IDML packages and native `.designcraft` JSON files are processed alongside external font scopes (`FontScope`) [crates/engine/src/lib.rs:115-120]() and linked resource managers. Data merge capabilities drive template population across multiple data records.

```mermaid
graph TD
    FileCmd["file.* Commands (crates/engine/src/cmd/file.rs)"] -->|"Document Presets"| DocBuild["designcraft_doc::build"]
    FileCmd -->|"Open / Save"| IO["Engine IO & Recovery Handlers"]
    FileCmd -->|"Font Loading"| Fonts["FontScope & designcraft_fonts"]
    FileCmd -->|"Interchange"| IDML["IDML Package Parser / Exporter"]

    style FileCmd fill:#fff,stroke:#000,stroke-width:2px
    style IO fill:#fff,stroke:#000,stroke-width:2px
    style Fonts fill:#fff,stroke:#000,stroke-width:2px
```

For details, see [File, Links and Data Merge](#4.4).

Sources: `crates/engine/src/cmd/file.rs:13-93`, `crates/engine/src/lib.rs:115-120`

---

## 4.5. Tools and Interaction Model

Interactive tools (Selection, Direct Selection, Pen, Pencil, Text, Zoom, Hand, Place Gun) implement the tool interaction model via the `Tool` trait [crates/engine/src/tooling.rs:1-7](). Pointer events (`PointerEvent`) and modifier keys are dispatched by `Session` through the active tool or temporary modal overrides [crates/engine/src/tooling.rs:115-156]().

Tools evaluate canvas contexts via `ToolContext` [crates/engine/src/tooling.rs:94-113](), returning action sequences that are translated into recorded engine commands. Snapping engines and smart guides coordinate real-time alignment and geometry snapping during pointer drags [docs/ui-parity.md:36-36].

For details, see [Tools and Interaction Model](#4.5).

Sources: `crates/engine/src/tooling.rs:1-179`, `docs/ui-parity.md:36-36`

---

# Page: Session, Commands and Undo

# Session, Commands and Undo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/inspect.rs](crates/engine/src/cmd/inspect.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/cmd/object.rs](crates/engine/src/cmd/object.rs)
- [crates/engine/src/cmd/prefs.rs](crates/engine/src/cmd/prefs.rs)
- [crates/engine/src/cmd/scripts.rs](crates/engine/src/cmd/scripts.rs)
- [crates/engine/src/guard.rs](crates/engine/src/guard.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tooling.rs](crates/engine/src/tooling.rs)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



### Purpose and Scope
This page details the core engine architecture of `designcraft-engine`, which serves as the headless publishing engine backing the desktop UI, CLI, control protocols, and Model Context Protocol (MCP) agents. It covers the `CommandSpec` registry, command dispatch via `Session::execute`, edit transactions and document state (`DocState`), the undo/redo and live interaction preview lifecycle, global preferences and document settings, panic safety guards (`guarded`), crash recovery, and inspection/scripting hooks.

Sources: `[crates/engine/src/lib.rs:1-182](), [crates/engine/src/cmd/mod.rs:1-207]()`

---

## The Command Specification Registry

All user-visible actions, menu items, tool gestures, and programmatic commands in DesignCraft resolve to stable string identifiers (e.g., `frame.create`, `file.new`, `edit.undo`) through the command registry. Each command is defined by a `CommandSpec` struct containing its metadata, menu placement, keyboard shortcut, parameter schema description, enabled guard function, and execution handler (`Run`).

```rust
pub type Run = fn(&mut Session, &Value) -> Result<Value>;
pub type Enabled = fn(&Session) -> std::result::Result<(), String>;

pub struct CommandSpec {
    pub id: &'static str,
    pub label: &'static str,
    pub menu: &'static [&'static str],
    pub shortcut: Option<&'static str>,
    pub params: &'static str,
    pub enabled: Enabled,
    pub run: Run,
    pub journal: bool,
    pub undoable: bool,
}
```

Commands are registered during initialization via `command_specs()`, aggregating specifications from functional modules such as `file::specs()`, `object::specs()`, `text::specs()`, and `prefs::specs()`. Convenience macros (`cmd!`, `query`, `noundo`) simplify defining standard, read-only query, or non-undoable command specifications.

Diagram: Command Registry Mapping
```mermaid
graph TD
    UserAction["User Action / UI Menu Item / MCP Request"] --> SessionExecute["Session::execute(id, params)"]
    SessionExecute --> FindCmd["find_command(id) -> &CommandSpec"]
    FindCmd --> CheckEnabled["(spec.enabled)(&Session) -> Result<(), String>"]
    CheckEnabled --> RunCmd["(spec.run)(&mut Session, &Value) -> Result<Value>"]
    RunCmd --> ObjectCmd["crates/engine/src/cmd/object.rs"]
    RunCmd --> FileCmd["crates/engine/src/cmd/file.rs"]
    RunCmd --> PrefsCmd["crates/engine/src/cmd/prefs.rs"]

    subgraph "Natural Language Space"
        UserAction
    end
    subgraph "Code Entity Space"
        SessionExecute
        FindCmd
        CheckEnabled
        RunCmd
        ObjectCmd
        FileCmd
        PrefsCmd
    end
```

Sources: `[crates/engine/src/cmd/mod.rs:75-207]()`

---

## Session Execution and Edit Transactions

The `Session` struct manages open documents, active selection states, document history, global preferences (`Prefs`), and tool contexts. Multiple documents can be open simultaneously, represented as `DocState` instances.

```rust
pub struct DocState {
    pub doc: Arc<Document>,
    pub selection: Selection,
    pub history: History,
    pub path: Option<String>,
    pub revision: u64,
    pub saved_revision: u64,
    pub saved_doc: Arc<Document>,
    pub active_layer: LayerId,
    pub interaction: Option<Interaction>,
    pub editing_parents: bool,
    pub uid: u64,
    pub(crate) recovery_entries: Vec<(std::path::PathBuf, u64)>,
    pub preview_stash: Option<Arc<Document>>,
    pub preview_record: Option<u32>,
    pub fonts: Option<Arc<FontScope>>,
}
```

When a command executes, `Session::execute` looks up the command spec, checks if it is enabled, wraps execution in a panic isolation guard (`guarded`), and updates the document revision counter (`DocState::bump_revision`) upon successful mutation.

Diagram: Session Execution and Transaction Flow
```mermaid
graph TD
    Execute["Session::execute(&mut self, id, params)"] --> GuardCheck["self.guarded(id, f)"]
    GuardCheck --> CheckAllowed["(spec.enabled)(&self)"]
    CheckAllowed --> RunSpec["(spec.run)(self, params)"]
    RunSpec --> MutateState["Session::edit(|d, sel| ... )"]
    MutateState --> BumpRev["DocState::bump_revision()"]
    MutateState --> RecordHistory["History::push / Undo step recorded"]

    subgraph "Code Entity Space"
        Execute
        GuardCheck
        CheckAllowed
        RunSpec
        MutateState
        BumpRev
        RecordHistory
    end
```

Sources: `[crates/engine/src/lib.rs:63-182](), [crates/engine/src/guard.rs:35-70]()`

---

## Undo/Redo and Interaction Preview/Commit Lifecycle

Document modifications record undo steps in `History`, which maintains `undo` and `redo` vectors of `HistoryEntry` up to a configured limit (defaulting to 1,000 steps).

```rust
#[derive(Clone, Debug)]
pub struct HistoryEntry {
    pub label: String,
    pub doc: Arc<Document>,
    pub selection: Selection,
}

#[derive(Clone, Debug, Default)]
pub struct History {
    pub undo: Vec<HistoryEntry>,
    pub redo: Vec<HistoryEntry>,
    pub limit: usize,
}
```

For continuous pointer interactions (e.g., dragging an object handle, scrubbing a numeric field), the engine uses an `Interaction` struct rather than flooding the undo stack with intermediate states. 

```rust
#[derive(Clone, Debug)]
pub struct Interaction {
    pub label: String,
    pub doc: Arc<Document>,
    pub selection: Selection,
    pub preview: Option<(String, Value)>,
    pub revision: u64,
}
```

The interaction records the starting document snapshot and revision. Preview updates mutate the active document transiently without pushing to `history.undo`. Releasing the pointer or confirming the action commits the final state as a single undo entry, while cancelling restores the initial snapshot and revision.

Sources: `[crates/engine/src/lib.rs:63-113]()`

---

## Preferences and Engine State

Preferences are split into two categories:
1. **Application Preferences (`Prefs`)**: Kept by the `Session` and managed via `prefs.set`, controlling UI behaviors, recent files, polygon defaults, autocorrect, and font scopes.
2. **Document Settings (`DocumentSettings`)**: Kept within each `Document` and managed via `document.preferences`, controlling units, keyboard increments, baseline grids, pasteboard dimensions, and ruler origins.

The `prefs::specs()` module implements merging logic (`merge`) to safely update nested preference structures from JSON payload objects while rejecting unknown keys.

Sources: `[crates/engine/src/cmd/prefs.rs:1-112]()`

---

## Safety Guards, File Access, and Panic Recovery

To fulfill robust desktop application standards, `Session::guarded` wraps every command execution in `std::panic::catch_unwind` using `AssertUnwindSafe`.

```rust
impl Session {
    pub(crate) fn guarded(&mut self, id: &str, f: impl FnOnce(&mut Session) -> Result<Value>) -> Result<Value> {
        let docs = self.docs.clone();
        let active = self.active;
        let journal = self.journal.len();
        let in_undo_step = self.in_undo_step;
        match catch_unwind(AssertUnwindSafe(|| f(self))) {
            Ok(r) => r,
            Err(payload) => {
                let msg = panic_message(payload.as_ref());
                self.docs = docs;
                self.active = active;
                self.journal.truncate(journal);
                if let Some(st) = self.active_mut() {
                    st.interaction = None;
                    st.bump_revision();
                }
                if let Some(dir) = self.recovery_dir.clone()
                    && let Err(e) = crate::recovery::save(self, &dir)
                {
                    log::error!("crash recovery save after `{id}` failed: {e}");
                }
                self.in_undo_step = in_undo_step;
                Err(EngineError::Internal(id.to_string(), msg))
            }
        }
    }
}
```

If a command panics, the guard catches the panic, rolls back document states and history to pre-command snapshots, triggers an emergency crash recovery backup if a recovery directory is configured, and returns an `EngineError::Internal` without crashing the application host.

Sources: `[crates/engine/src/guard.rs:1-70]()`

---

## Inspection, Tool Hosting, and Scripting Hooks

### Inspection (`document.inspect`)
The `document.inspect` query command returns a comprehensive JSON snapshot of the active document, including pages, spreads, item trees, stories (with overset status), styles, swatches, selection state, and active layer info.

### Tool Hosting (`tooling.rs`)
Pointer gestures and keyboard events from the egui canvas are routed through `Session::pointer` and `Session::tool_key`, interfacing with the `designcraft-tools` crate via `ToolContext`. Temporary tool borrowing (e.g., holding `Cmd` to temporarily borrow the selection tool) is managed transparently without losing tool state.

### Scripting (`script.run`)
The `script.run` command executes multi-line command scripts (JSON lines or arrays) as a single atomic undo step. Intermediate results can be referenced using `$N.path` syntax. If any step fails, the script execution rolls back the successful prefix changes and history entries to prevent stranded edits.

Diagram: Script Execution and Inspection Data Flow
```mermaid
graph TD
    ScriptCall["Script / Agent Request ('script.run')"] --> ParseScript["crate::script::parse(text)"]
    ParseScript --> RunSteps["Session::run_script(&steps)"]
    RunSteps --> ExecStep["Session::execute(id, params)"]
    ExecStep --> InspectQuery["document.inspect -> serde_json::Value"]
    InspectQuery --> ItemJson["inspect::item_json(&Item) -> Value"]

    subgraph "Natural Language Space"
        ScriptCall
    end
    subgraph "Code Entity Space"
        ParseScript
        RunSteps
        ExecStep
        InspectQuery
        ItemJson
    end
```

Sources: `[crates/engine/src/cmd/inspect.rs:74-122](), [crates/engine/src/cmd/scripts.rs:10-38](), [crates/engine/src/tooling.rs:1-179]()`

---

# Page: Object, Path and Transform Commands

# Object, Path and Transform Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/src/ase.rs](crates/color/src/ase.rs)
- [crates/color/src/gradient.rs](crates/color/src/gradient.rs)
- [crates/color/src/lib.rs](crates/color/src/lib.rs)
- [crates/doc/src/edit.rs](crates/doc/src/edit.rs)
- [crates/doc/src/slice.rs](crates/doc/src/slice.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/guides.rs](crates/engine/src/cmd/guides.rs)
- [crates/engine/src/cmd/liquid.rs](crates/engine/src/cmd/liquid.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/cmd/object.rs](crates/engine/src/cmd/object.rs)
- [crates/engine/src/cmd/path_type.rs](crates/engine/src/cmd/path_type.rs)
- [crates/geom/Cargo.toml](crates/geom/Cargo.toml)
- [crates/geom/src/edit_path.rs](crates/geom/src/edit_path.rs)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/geom/src/path.rs](crates/geom/src/path.rs)
- [crates/geom/src/pathfinder.rs](crates/geom/src/pathfinder.rs)
- [crates/geom/src/qr.rs](crates/geom/src/qr.rs)
- [crates/geom/src/warp.rs](crates/geom/src/warp.rs)
- [crates/pdf/tests/gradient_color_spaces.rs](crates/pdf/tests/gradient_color_spaces.rs)
- [crates/render/tests/gradient_inks.rs](crates/render/tests/gradient_inks.rs)

</details>



## Purpose and Scope

This page documents the technical implementation of object creation, geometric transformations, path management (including Type on a Path), guide configurations, liquid layout rules, and edit/clipboard workflows within `designcraft-engine` and `designcraft-doc`. These commands populate the command registry (`CommandSpec` definitions) and interact directly with the underlying document state (`Document`, `Item`, `Spread`, and `Story` structures).

---

## 1. Object Creation and Geometry Operations

Object-level commands control frame generation, line placement, swatch color validations, and tree traversal. The command specs for objects are registered via `crates/engine/src/cmd/object.rs:29-144` and dispatched through session transactions.

When an object command executes, it resolves target items using document inspection helpers. Items are organized hierarchically within spread item trees or nested groups [crates/doc/src/edit.rs:15-36](). The method `Document::find` resolves an `ItemId` to an `ItemLoc` containing spread references and recursive path indices [crates/doc/src/edit.rs:137-145]().

Color properties assigned to objects (such as fills and strokes) require validation against the document's swatch palette. The utility function `known_swatch` checks if a swatch name exists in `Document::swatches` and emits descriptive remediation hints if an unknown or misspelled swatch is referenced [crates/engine/src/cmd/object.rs:20-27]().

```mermaid
graph TD
    "ClientCommand" -->|JSONParams| "Session::execute"
    "Session::execute" -->|CommandSpec| "object::specs"
    "object::specs" -->|HasDoc/HasSelection Guard| "Session::edit"
    "Session::edit" -->|DocumentMut| "Document::find"
    "Document::find" -->|ItemLoc| "ItemTree"
    
    sub5["Code Entity Space"]
    sub5 --> "designcraft_engine::Session"
    sub5 --> "designcraft_doc::Document"
    sub5 --> "designcraft_doc::Item"
```
*Diagram 1: Object command data flow mapping external control payloads to internal document mutations.*

Sources: `crates/engine/src/cmd/object.rs:20-144](), [crates/doc/src/edit.rs:15-145]()`

---

## 2. Transform Engine and Coordinate Spaces

Geometric transformations modify object matrices (`Affine`), boundaries, and scaling behaviors. The transform suite includes translation (`transform.move`), scaling (`transform.scale`), rotation (`transform.rotate`), shearing (`transform.shear`), and reflection (`transform.flip`) [crates/engine/src/cmd/object.rs:42-143]().

Calculations rely heavily on document points (1/72 inch, y-down) and coordinate frames defined in `crates/geom/src/lib.rs` [crates/geom/src/lib.rs:1-8](). Transformations can be applied relative to specific reference points on a selection bounding box. The helper `reference_point` computes the 9 standard InDesign reference handles (row-major from top-left to bottom-right) given a `Rect` [crates/geom/src/lib.rs:70-75]().

Key transform behaviors include:
- **`transform.scale`**: Non-uniform scaling (`sx`, `sy`) around the bounding box center [crates/engine/src/cmd/object.rs:68-84](). Stroke scaling is governed by user preferences (`Session::prefs.scale_strokes`) [crates/engine/src/cmd/object.rs:74]().
- **`transform.again`**: Repeats the previous transformation sequence or individual operation [crates/engine/src/cmd/object.rs:86-93]().
- **`transform.clear`**: Strips rotation, shear, and scale while preserving the object's center point [crates/engine/src/cmd/object.rs:95-102]().

Sources: `crates/engine/src/cmd/object.rs:42-143](), [crates/geom/src/lib.rs:1-76]()`

---

## 3. Path Type and Specialized Path Operations

Type on a Path functionality allows text to flow along arbitrary curves, lines, and shape outlines (`crates/engine/src/cmd/path_type.rs:1-31`). 

When `type.onPath` executes, it verifies that the target item is unassigned (`Content::Unassigned`), allocates a new `StoryId`, initializes a `Story` with associated text formatting, and wraps the path parameters inside `TextFrameOptions::path` (`PathType`) [crates/engine/src/cmd/path_type.rs:37-69](). 

Path alignment and bounds checking utilize `PathWarp` from the geometry kernel to measure arc lengths along `BezPath` segments [crates/engine/src/cmd/path_type.rs:88-109](). Options such as start/end offsets, flipping, and baseline/ascender/descender alignment are manipulated via `type.pathOptions` [crates/engine/src/cmd/path_type.rs:21-29]().

Sources: `crates/engine/src/cmd/path_type.rs:1-128]()`

---

## 4. Guides and Liquid Layout Commands

### Ruler Guides
Guide commands (`guide.add`, `guide.move`, `guide.delete`, `layout.createGuides`) manage layout alignment lines stored directly on spread pages [crates/engine/src/cmd/guides.rs:17-62](). Guides support horizontal, vertical, or dual-axis (`both`) insertion modes, tracking whether they are page-local or spread-spanning (`spreadGuide`) [crates/engine/src/cmd/guides.rs:24](). `layout.createGuides` generates grid subdivisions up to safety limits (`MAX_GUIDE_DIVISIONS`, `MAX_GUIDES_CREATED`) [crates/engine/src/cmd/guides.rs:13-15, 54-61]().

### Liquid Layout
Liquid Layout rules control how page contents reflow when dimensions change (e.g., via `liquid.pageRule`) [crates/engine/src/cmd/liquid.rs:1-145](). The rules include `Off`, `Scale`, `ReCenter`, `GuideBased`, `ObjectBased`, and `ControlledByParent` [crates/engine/src/cmd/liquid.rs:37-58]().

```mermaid
graph TD
    "PageResizeEvent" --> "liquid::apply"
    "liquid::apply" --> "effective_rule"
    "effective_rule" -->|"LiquidRule::Scale"| "ScaleTransform"
    "effective_rule" -->|"LiquidRule::ObjectBased"| "ObjectAxisPinning"
    "effective_rule" -->|"LiquidRule::GuideBased"| "GuideIntersection"
    "ObjectAxisPinning" --> "target"
    "GuideIntersection" --> "target"
    
    sub6["Code Entity Space"]
    sub6 --> "designcraft_engine::cmd::liquid::apply"
    sub6 --> "designcraft_doc::LiquidRule"
    sub6 --> "designcraft_geom::Rect"
```
*Diagram 2: Liquid layout evaluation lifecycle processing structural scaling rules.*

The resolution engine evaluates page inheritance through `effective_rule`, resolving parent-spread bindings or falling back when controls are delegated [crates/engine/src/cmd/liquid.rs:111-124]().

Sources: `crates/engine/src/cmd/guides.rs:1-149](), [crates/engine/src/cmd/liquid.rs:1-145]()`

---

## 5. Edit, Clipboard and Story Slicing Operations

Clipboard behaviors and editorial data transfers are implemented across `crates/engine/src/cmd/edit.rs` and `crates/doc/src/slice.rs`.

### Text Slicing and Copy-Paste
- **`Story::extract`**: Copies a character range from a source story, preserving paragraph formats, character run runs, table references, and anchored notes (`notes`, `endnotes`, `editorial`, `anchors`, `xrefs`, `index_refs`, `objects`) [crates/doc/src/slice.rs:16-61](). Private-use range markers (`\u{E000}`–`\u{E1FF}`) are filtered out or mapped to prevent parsing collisions [crates/engine/src/cmd/edit.rs:31-33, 88-94]().
- **`Story::insert_story`**: Inserts an extracted story slice into a destination story at a specified character offset, adjusting paragraph bounds, re-allocating note identifiers, and re-attaching nested tables [crates/doc/src/slice.rs:66-145]().

Clipboard actions check availability via `has_clip` and dispatch formatting-preserving paste operations through `paste_text` [crates/engine/src/cmd/edit.rs:17-86](). Non-text objects copied to the clipboard are anchored into active text frames when pasted inside text contexts [crates/engine/src/cmd/edit.rs:52-68]().

Sources: `crates/engine/src/cmd/edit.rs:1-127](), [crates/doc/src/slice.rs:1-145]()`

---

# Page: Text and Editorial Commands

# Text and Editorial Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compose/src/breaker.rs](crates/compose/src/breaker.rs)
- [crates/compose/src/lib.rs](crates/compose/src/lib.rs)
- [crates/compose/src/shape.rs](crates/compose/src/shape.rs)
- [crates/compose/src/tests.rs](crates/compose/src/tests.rs)
- [crates/doc/src/attrs.rs](crates/doc/src/attrs.rs)
- [crates/doc/src/endnotes.rs](crates/doc/src/endnotes.rs)
- [crates/engine/src/cmd/editorial.rs](crates/engine/src/cmd/editorial.rs)
- [crates/engine/src/cmd/endnotes.rs](crates/engine/src/cmd/endnotes.rs)
- [crates/engine/src/cmd/find.rs](crates/engine/src/cmd/find.rs)
- [crates/engine/src/cmd/notes.rs](crates/engine/src/cmd/notes.rs)
- [crates/engine/src/cmd/tabs.rs](crates/engine/src/cmd/tabs.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)
- [crates/ui-egui/src/story_editor.rs](crates/ui-egui/src/story_editor.rs)

</details>



## Purpose and Scope

This document specifies the text editing, find-change, tab management, editorial note/footnote/endnote command families, and the Story Editor integration within the DesignCraft engine and user interface. These command implementations reside primarily in `crates/engine/src/cmd/text.rs`, `crates/engine/src/cmd/find.rs`, `crates/engine/src/cmd/tabs.rs`, `crates/engine/src/cmd/notes.rs`, `crates/engine/src/cmd/editorial.rs`, and are surfaced in `crates/ui-egui/src/story_editor.rs`.

---

## 1. Text Caret, Selection, and Insertion Commands

The text command set manages user interaction with stories via typing, cursor movement, and structural text modifications. Command specifications are defined in `crates/engine/src/cmd/text.rs` [crates/engine/src/cmd/text.rs:1-86] and dispatched through the `Session` execution loop.

### Command Specifications and Dispatch
The engine exposes non-undoable inspection/selection commands (`text.placeCaret`, `text.extendTo`, `text.selectWord`, `text.selectAt`, `text.selectSentence`, `text.selectParagraph`, `text.selectStory`, `text.move`, `text.exitToFrame`) and undoable editing commands (`text.insert`, `text.delete`, `story.setText`, `story.replaceRange`) [crates/engine/src/cmd/text.rs:12-127].

```mermaid
graph TD
    UserAction["User Interaction (Type Tool)"] --> SessionExec["Session::execute()"]
    SessionExec --> CheckCmd{{"Command Type"}}
    CheckCmd -->|"noundo (Selection/Caret)"| TextSelect["crates/engine/src/cmd/text.rs: place() / select_at()"]
    CheckCmd -->|"undoable (Type/Delete)"| TextEdit["crates/engine/src/cmd/text.rs: insert() / delete()"]
    TextSelect --> UpdateSel["Document.selection updated"]
    TextEdit --> MutateStory["Story text & format mutation"]
    MutateStory --> BumpRev["Document revision bumped"]
```
Sources: `crates/engine/src/cmd/text.rs:1-127`

---

## 2. Find/Change and GREP Subsystem

The Find/Change engine handles plain text and regular expression (GREP) searches with InDesign-compatible metacharacters across documents, stories, or selections.

### Implementation Structure
* **File:** `crates/engine/src/cmd/find.rs` [crates/engine/src/cmd/find.rs:1-173] and `crates/compose/src/grep.rs`
* **Commands:** `find.find`, `find.change`, `find.next`, `find.objects`, `find.changeObjects` [crates/engine/src/cmd/find.rs:17-76]
* **Metacharacters:** [`metachars`](,,) translates InDesign search tokens (e.g., `^p` to `\n`, `^t` to `\t`, `^#` to `\u{E000}`) [crates/engine/src/cmd/find.rs:80-97].
* **Domain & Context:** Scoping is managed by `Domain` (`Document`, `Story`, `Selection`, `Explicit`) and stored transiently in `FindContext` [crates/engine/src/cmd/find.rs:111-173].

```mermaid
graph TD
    UIReq["Find/Change Dialog Request"] --> ParseParams["crates/engine/src/cmd/find.rs: build()"]
    ParseParams --> TranslateMeta["crates/engine/src/cmd/find.rs: metachars()"]
    TranslateMeta --> CompileGrep["designcraft_compose::grep::Grep / GrepOptions"]
    CompileGrep --> ExecuteSearch["FindContext match iteration"]
    ExecuteSearch --> ReturnMatches["JSON Array [{story, start, end, text}]"]
```
Sources: `crates/engine/src/cmd/find.rs:1-173`, `crates/compose/src/grep.rs`

---

## 3. Tab Stop Management

Paragraph-level tab stops are edited and stored via commands under `type.tabs.*`. Positions are measured in points from the left edge of the text column.

### Constants and Operations
* **Files:** `crates/engine/src/cmd/tabs.rs` [crates/engine/src/cmd/tabs.rs:1-173]
* **Bounds & Constraints:** `MAX_TABS` (`designcraft_doc::MAX_TAB_STOPS`), `MAX_POSITION` (`designcraft_doc::MAX_TAB_POSITION`), `MAX_LEADER` (`designcraft_doc::MAX_TAB_LEADER`), `SAME` (`designcraft_doc::SAME_TAB_POSITION`) [crates/engine/src/cmd/tabs.rs:14-22].
* **Commands:** `type.tabs.get`, `type.tabs.add`, `type.tabs.move`, `type.tabs.change`, `type.tabs.remove`, `type.tabs.clear`, `type.tabs.repeat` [crates/engine/src/cmd/tabs.rs:26-91].
* **List Functions:** `add`, `move_to`, `change`, `remove`, `repeat`, `sort`, `clamp_position` [crates/engine/src/cmd/tabs.rs:98-173].

Sources: `crates/engine/src/cmd/tabs.rs:1-173`

---

## 4. Notes, Footnotes, and Endnotes

Editorial notes, footnotes, and endnotes provide non-printing annotations and dynamically numbered reference systems.

### Editorial Notes and Footnotes Architecture
* **Files:** `crates/engine/src/cmd/editorial.rs` [crates/engine/src/cmd/editorial.rs:1-97], `crates/engine/src/cmd/notes.rs` [crates/engine/src/cmd/notes.rs:1-160], `crates/doc/src/endnotes.rs` [crates/doc/src/endnotes.rs:1-199].
* **Markers:** 
  * `NOTE_MARK` (`\u{E010}`) anchors editorial notes in `Story::editorial` [crates/doc/src/endnotes.rs:23-32].
  * `ENDNOTE_REF` (`\u{E00F}`) anchors endnotes in `Story::endnotes` [crates/doc/src/endnotes.rs:19-20].
* **Commands:** 
  * Editorial: `note.new`, `note.edit`, `note.delete`, `note.convertToText`, `note.list` [crates/engine/src/cmd/editorial.rs:13-95].
  * Footnotes: `footnote.insert`, `footnote.options`, `footnote.list`, `footnote.setText`, `footnote.delete`, `footnote.goToReference` [crates/engine/src/cmd/notes.rs:11-41].

```mermaid
graph TD
    UserEditorial["User Request (Note/Footnote Action)"] --> EngineCmd["crates/engine/src/cmd/editorial.rs or notes.rs"]
    EngineCmd --> ModifyStory["Story::insert_with() / insert_note()"]
    ModifyStory --> MarkerInsert["Insert special marker character (NOTE_MARK / ENDNOTE_REF)"]
    MarkerInsert --> DocModelUpdate["Update EditorialNote / Footnote collection"]
    DocModelUpdate --> ComposeStage["designcraft_compose layout processing"]
```
Sources: `crates/engine/src/cmd/editorial.rs:1-97`, `crates/engine/src/cmd/notes.rs:1-160`, `crates/doc/src/endnotes.rs:1-199`

---

## 5. Story Editor Integration

The Story Editor (`Edit › Edit in Story Editor`, `Cmd+Y`) presents stories as plain text with a left-hand column displaying paragraph style names and real-time overset indicators.

### Implementation and Data Flow
* **File:** `crates/ui-egui/src/story_editor.rs` [crates/ui-egui/src/story_editor.rs:1-182]
* **Structures:** `Target` binds a document UID and `StoryId` [crates/ui-egui/src/story_editor.rs:16-20].
* **Layout and Diffing:** 
  * `show()` draws an `egui::TextEdit` multiline widget alongside a style column aligned using layout rows derived from `paragraph_start_offsets()` [crates/ui-egui/src/story_editor.rs:29-85].
  * Changes are detected via minimal range byte-diffing (`pre` and `suf`) and submitted to the engine via `story.replaceRange` [crates/ui-egui/src/story_editor.rs:74-107].

Sources: `crates/ui-egui/src/story_editor.rs:1-182`

---

# Page: File, Links and Data Merge

# File, Links and Data Merge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/assets.rs](crates/doc/src/assets.rs)
- [crates/engine/src/cmd/book.rs](crates/engine/src/cmd/book.rs)
- [crates/engine/src/cmd/book/safety_tests.rs](crates/engine/src/cmd/book/safety_tests.rs)
- [crates/engine/src/cmd/datamerge/fill.rs](crates/engine/src/cmd/datamerge/fill.rs)
- [crates/engine/src/cmd/datamerge/mod.rs](crates/engine/src/cmd/datamerge/mod.rs)
- [crates/engine/src/cmd/datamerge/parse.rs](crates/engine/src/cmd/datamerge/parse.rs)
- [crates/engine/src/cmd/datamerge/tests.rs](crates/engine/src/cmd/datamerge/tests.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/interchange.rs](crates/engine/src/cmd/interchange.rs)
- [crates/engine/src/cmd/library.rs](crates/engine/src/cmd/library.rs)
- [crates/engine/src/cmd/links.rs](crates/engine/src/cmd/links.rs)
- [crates/engine/src/cmd/mathexpr.rs](crates/engine/src/cmd/mathexpr.rs)
- [crates/engine/src/cmd/media.rs](crates/engine/src/cmd/media.rs)
- [crates/engine/src/cmd/package.rs](crates/engine/src/cmd/package.rs)
- [crates/engine/src/cmd/place_text.rs](crates/engine/src/cmd/place_text.rs)
- [crates/engine/src/cmd/thread.rs](crates/engine/src/cmd/thread.rs)
- [crates/engine/src/cmd/xml.rs](crates/engine/src/cmd/xml.rs)
- [crates/engine/src/io.rs](crates/engine/src/io.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests_roots.rs](crates/engine/src/tests_roots.rs)
- [crates/engine/src/tooling.rs](crates/engine/src/tooling.rs)
- [crates/engine/tests/save_state_atomicity.rs](crates/engine/tests/save_state_atomicity.rs)
- [crates/format/src/lib.rs](crates/format/src/lib.rs)
- [crates/idml/src/tests/assets.rs](crates/idml/src/tests/assets.rs)
- [docs/ui-parity.md](docs/ui-parity.md)
- [packaging/windows/README.md](packaging/windows/README.md)
- [packaging/windows/installer-ui.wxs](packaging/windows/installer-ui.wxs)

</details>



## Purpose and Scope

This page covers the technical architecture and command implementations for file operations (`file.new`, `file.open`, `file.save`, `file.place`), document presets, crash recovery, packaging (`file.package`), multi-document books (`Book`), asset libraries, link management (`links.*`), placed text import (`place_text.rs`), and data merge (`data.*`). These features are hosted within `designcraft-engine` and `designcraft-format`, bridging user-facing commands with underlying document mutations and persistence models.

Sources: `crates/engine/src/cmd/file.rs:1-93`, `crates/format/src/lib.rs:1-39`

---

## 1. File Operations & Native Serialization

Document sessions are managed by `Session` and `DocState` [crates/engine/src/lib.rs:88-113](). The native `.designcraft` format is structured as a ZIP archive containing a MIME type, metadata, layout structure (`document.json`), embedded assets under `assets/`, and an optional preview image (`preview.png`) [crates/format/src/lib.rs:1-11]().

### Command Specs and Lifecycle
File manipulation commands are registered via `crates/engine/src/cmd/file.rs:specs` [crates/engine/src/cmd/file.rs:13-93](). Opening a file parses either a native `.designcraft` archive or an IDML/InDesign package, loading associated document fonts into a `FontScope` [crates/engine/src/lib.rs:115-134]().

```mermaid
graph TD
    subgraph "Command Space"
    A["file.open"] --> B["crate::io::read_file"]
    C["file.save"] --> D["designcraft_format::save"]
    end
    subgraph "Format Engine"
    D --> E["zip::ZipWriter"]
    E --> F["document.json"]
    E --> G["assets/*"]
    end
    A --> H["DocState::new"]
    H --> I["FontScope"]
    
    style A fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style H fill:none,stroke:none
```
*Figure 4.4.1: File open/save data flow bridging command handlers to zip packaging.*

Sources: `crates/engine/src/cmd/file.rs:41-56`, `crates/format/src/lib.rs:57-113`, `crates/engine/src/lib.rs:88-134`

---

## 2. Document Presets, Recovery & Packaging

### Document Presets
Built-in presets (`PRESETS`) and user-saved presets are queried through `file.presets` and manipulated via `file.savePreset` and `file.deletePreset` [crates/engine/src/cmd/file.rs:19-40](). Saved presets are stored within session `Prefs`.

### Crash Recovery
The recovery subsystem tracks unsaved changes on a timer. The command specs `file.recovery.list`, `file.recovery.save`, and `file.recovery.open` serialize active dirty documents into a dedicated recovery directory [crates/engine/src/cmd/file.rs:68-80]().

### Packaging (`file.package`)
The packaging module gathers a document and all dependent files (placed graphics and fonts) into a target directory [crates/engine/src/cmd/package.rs:1-22](). It validates output directories against security constraints using `OutputRoot` to prevent redirected or path-traversal exploits [crates/engine/src/cmd/package.rs:73-97]().

```mermaid
graph TD
    subgraph "Packaging Pipeline"
    Z["file.package"] --> O["OutputRoot::new"]
    O --> D["ensure_real_directory"]
    D --> W["OutputRoot::write"]
    W --> F["Copy Placed Assets"]
    W --> F2["Copy Document Fonts"]
    end
    
    style Z fill:none,stroke:none
    style O fill:none,stroke:none
    style D fill:none,stroke:none
    style W fill:none,stroke:none
```
*Figure 4.4.2: Packaging execution flow enforcing strict path safety.*

Sources: `crates/engine/src/cmd/file.rs:19-40,68-80`, `crates/engine/src/cmd/package.rs:73-126`

---

## 3. Books & Libraries

### Books (`Book`)
A book is an ordered sequence of document paths with continuous page numbering and style synchronization, serialized as `.dcbook` [crates/engine/src/cmd/book.rs:1-18](). Chapter operations use `ChapterBatch` to stage modifications safely inside a temporary directory before atomic file replacement [crates/engine/src/cmd/book.rs:70-125](). Closed native chapters are validated via `writable_chapter` prior to batch processing [crates/engine/src/cmd/book.rs:130-149]().

Sources: `crates/engine/src/cmd/book.rs:1-149`

---

## 4. Link Management

Placed graphics and linked text files are tracked by `crates/engine/src/cmd/links.rs` [crates/engine/src/cmd/links.rs:1-13](). 

### Status Resolution
Each linked asset retains its source path and computes status dynamically against the file system (`ok`, `modified`, `missing`, `embedded`) [crates/engine/src/cmd/links.rs:27-33](). Text file links calculate an FNV-1a hash (`fnv_hex`) and compare story hashes (`story_hash`) to detect external modifications or layout edits [crates/engine/src/cmd/links.rs:107-116]().

```mermaid
graph TD
    subgraph "Link Management Engine"
    L["links.list"] --> S["DocState::doc"]
    S --> F["links::list"]
    F --> C1["Check Asset File Timestamp/Size"]
    F --> C2["Check Text File Hash"]
    C2 --> R["Return Status: ok|modified|missing|embedded"]
    end

    style L fill:none,stroke:none
    style S fill:none,stroke:none
    style F fill:none,stroke:none
    style R fill:none,stroke:none
```
*Figure 4.4.3: Link verification pipeline.*

Sources: `crates/engine/src/cmd/links.rs:1-33,107-116`

---

## 5. Placed Text Import

Text files (plain text, Word, RTF) are imported into active stories or frames via `place_text.rs` [crates/engine/src/cmd/place_text.rs:1-4](). 

### Style Conflict Resolution
When imported styles collide with existing document definitions, `Conflict` rules (`UseExisting`, `Redefine`, `AutoRename`) govern behavior [crates/engine/src/cmd/place_text.rs:17-44]() via `map_styles` and `add_styles` [crates/engine/src/cmd/place_text.rs:48-127](). Text file links maintain original import configurations to support subsequent `links.update` re-imports [crates/engine/src/cmd/place_text.rs:149-174]().

Sources: `crates/engine/src/cmd/place_text.rs:1-174`

---

## 6. Data Merge

Data merge functionality allows populating template documents with structured data sources (CSV, tab-delimited files, or sheets) [crates/engine/src/cmd/datamerge/mod.rs:1-5]().

### Commands and Data Flow
- `data.source.select`: Reads and parses a data source table, extracting fields and records [crates/engine/src/cmd/datamerge/mod.rs:38-46]().
- `data.placeholder.add`: Inserts dynamic field placeholders into text or image frames [crates/engine/src/cmd/datamerge/mod.rs:59-66]().
- `data.preview`: Populates the template with a specific record index for session-only inspection without mutating the base document [crates/engine/src/cmd/datamerge/mod.rs:77]().
- `data.merge`: Generates a new merged document by iterating over selected records and stamping template layouts [crates/engine/src/cmd/datamerge/mod.rs:80-87]().

```mermaid
graph TD
    subgraph "Data Merge Pipeline"
    DS["data.source.select"] --> PARSE["parse::table_from_bytes"]
    PARSE --> SRC["DataSource (Fields & Rows)"]
    SRC --> ADD["data.placeholder.add"]
    ADD --> PREV["data.preview (Session Stash)"]
    PREV --> MERGE["data.merge"]
    MERGE --> OUT["New Merged Document"]
    end

    style DS fill:none,stroke:none
    style PARSE fill:none,stroke:none
    style SRC fill:none,stroke:none
    style MERGE fill:none,stroke:none
    style OUT fill:none,stroke:none
```
*Figure 4.4.4: Data merge execution sequence from source parsing to document generation.*

Sources: `crates/engine/src/cmd/datamerge/mod.rs:38-87`

---

# Page: Tools and Interaction Model

# Tools and Interaction Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/page.rs](crates/doc/src/page.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/geom/src/freehand.rs](crates/geom/src/freehand.rs)
- [crates/tools/src/anchors.rs](crates/tools/src/anchors.rs)
- [crates/tools/src/frame.rs](crates/tools/src/frame.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/tools/src/nav.rs](crates/tools/src/nav.rs)
- [crates/tools/src/pen.rs](crates/tools/src/pen.rs)
- [crates/tools/src/pencil.rs](crates/tools/src/pencil.rs)
- [crates/tools/src/select.rs](crates/tools/src/select.rs)
- [crates/tools/src/snap.rs](crates/tools/src/snap.rs)
- [crates/tools/src/tests.rs](crates/tools/src/tests.rs)
- [crates/tools/src/text.rs](crates/tools/src/text.rs)
- [crates/tools/src/thread.rs](crates/tools/src/thread.rs)
- [crates/tools/src/xform.rs](crates/tools/src/xform.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/cursors.rs](crates/ui-egui/src/cursors.rs)

</details>



This page documents the interactive architecture of `designcraft`, detailing how mouse, keyboard, and stylus events are translated into declarative `Action` instructions by tool implementations, managed via `ToolContext`, and executed transactionally by the engine. It covers specific tool behaviors (selection, transformation, navigation, framing, vector drawing, and text editing), alongside the geometric snapping and smart guide system.

---

## 1. The `Tool` Trait, `ToolContext`, and `Action` Architecture

The `designcraft-tools` crate operates under a strict separation between UI input handling and document mutation. Tools *never* mutate the document directly; instead, they inspect the read-only `ToolContext` and emit `Action` enums which are evaluated and executed by the engine `Session` [crates/tools/src/lib.rs:1-6](), [crates/tools/src/lib.rs:210-223]().

### Core Structs and Enums
- **`PointerEvent`**: Captures pointer interactions (`PointerKind::Down`, `Drag`, `Up`, `Move`, `DoubleClick`), canvas coordinates, modifier states (`Mods`), and click-counts `clicks` [crates/tools/src/lib.rs:53-74]().
- **`ToolContext`**: Read-only reference structure provided to tools containing references to the `Document`, active `Selection`, composition `Cache`, `CanvasLayout`, zoom scale, target layer, and `SnapView` settings [crates/tools/src/lib.rs:210-223]().
- **`Action`**: The instruction set returned by tool event handlers, including transaction lifecycle markers (`Begin`, `Preview`, `Commit`, `Cancel`), immediate executions (`Exec`), dialog requests (`Dialog`), and view modifications (`View`) [crates/tools/src/lib.rs:111-126]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["PointerEvent"] -->|"Tool::pointer"| B["Action::Begin"]
    B -->|"Session::execute"| C["Snapshot Document"]
    C -->|"Action::Preview"| D["Reapply Command"]
    D -->|"Action::Commit"| E["Record Undo Step"]
    end
    subcode2 ["Natural Language Space"]
    F["User Mouse Drag"] -->|"Translates to"| A
    end
```
**Sources:** `crates/tools/src/lib.rs:1-126`, `crates/tools/src/lib.rs:210-223`, `crates/engine/src/tests.rs:121-136`

---

## 2. Selection and Direct Selection Tools (`select.rs`)

The Selection tool (`V`) and Direct Selection tool (`A`) handle object picking, bounding-box manipulation, marquee selection, live-corner adjustments, and path-type bracket editing [crates/tools/src/select.rs:1-18]().

### Drag Modes and Sub-States
The selection interaction state machine (`Drag` enum) tracks multiple gestures [crates/tools/src/select.rs:27-94]():
- `Pending`: Initial press waiting for a drag threshold.
- `Move`: Translating selected items across spreads, supporting `Alt` for duplication.
- `Resize`: Bounding box resizing using one of 8 handles. Holding `Shift` constrains proportions; `Alt` scales from center.
- `ContentResize`: Resizing placed graphics inside frames independently of the frame boundary [crates/tools/src/select.rs:49-56]().
- `Marquee`: Multi-select bounding box created by dragging on empty canvas space [crates/tools/src/select.rs:62-65]().
- `Corner`: Dragging live-corner widgets on rectangle frames to manipulate radius attributes [crates/tools/src/select.rs:73-77]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    PE["PointerEvent::Down"] --> SA["select::anchor_at"]
    PE --> PT["path_type_of"]
    SA --> D1["Drag::Corner"]
    PT --> D2["Drag::Bracket"]
    PE --> D3["Drag::Marquee"]
    D1 --> AC["Action::Preview"]
    D2 --> AC
    D3 --> AC
    end
```
**Sources:** `crates/tools/src/select.rs:1-138`

---

## 3. Creation, Frame, and Pen Tools (`frame.rs`, `pen.rs`, `pencil.rs`)

### Frame and Shape Tools
The frame tools (`rectangleFrame`, `ellipseFrame`, `polygonFrame`, and unassigned shapes) create layout containers by dragging [crates/tools/src/frame.rs:1-51](). Dragging dynamically calculates bounding rectangles via `drag_rect` and applies snapping constraints through `snapped_drag_rect` [crates/tools/src/frame.rs:56-91]().

### Pen and Freehand Tools
The `PenTool` (`P`) builds Bézier paths anchor-by-anchor [crates/tools/src/pen.rs:1-5]().
- Clicking places corner points; dragging creates smooth anchor points with calculated direction handles [crates/tools/src/pen.rs:1-5]().
- Closing a path occurs when clicking within tolerance of the active subpath's initial anchor [crates/tools/src/pen.rs:90-97]().
- Open path continuation detects endpoints via `endpoint_at` to resume path construction [crates/tools/src/pen.rs:38-68]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    P["PenTool::pointer"] --> H["PenTool::hover_at"]
    H -->|Hover::Close| CL["Close Subpath"]
    H -->|Hover::Place| PL["Action::Preview frame.create"]
    H -->|Hover::Continue| CN["PenTool::continue_from"]
    H -->|Hover::Delete| DL["Delete Anchor Point"]
    end
```
**Sources:** `crates/tools/src/frame.rs:1-105`, `crates/tools/src/pen.rs:1-112`

---

## 4. Transformation and Navigation Tools (`xform.rs`, `nav.rs`)

### Transform Tools (`XformTool`)
The Rotate (`R`), Scale (`S`), and Shear (`O`) tools process relative vector offsets from selection centers [crates/tools/src/xform.rs:1-12](). During rotation drags, `crate::snap::folded_rotation` checks rotational snappability against document items to provide snap feedback angles [crates/tools/src/xform.rs:87-116]().

### Navigation Tools (`HandTool`, `ZoomTool`, `PlaceGun`)
- **`HandTool` (`H`)**: Pans the canvas view using pixel deltas multiplied by zoom or triggers Power Zoom via `Alt`-press [crates/tools/src/nav.rs:8-42]().
- **`ZoomTool` (`Z`)**: Provides scrubby zoom (horizontal drag scaling logarithmically) or discrete clicks centered on the cursor position [crates/tools/src/nav.rs:58-97]().
- **`PlaceGun`**: Manages placed assets and text imports, allowing drop placement into empty frames or bounding box drawing [crates/tools/src/nav.rs:111-150]().

**Sources:** `crates/tools/src/xform.rs:1-142`, `crates/tools/src/nav.rs:1-170`

---

## 5. Editorial and Text Interaction (`text.rs`, `thread.rs`)

The Type tool (`T`) manages text insertion, range selections, IME compositions, and table row/column sizing [crates/tools/src/text.rs:1-9]().

### Table Border Resizing
Table row and column borders are hit-tested via `border_at`, resolving composition frame geometry to invoke `table.resizeBorder` previews [crates/tools/src/text.rs:63-122]().

### IME Preedit Handling
Input Method Editor (IME) text inputs generate `Preedit` structures, rendering uncommitted composition text as an in-line preview before finalizing via `text.insert` [crates/tools/src/text.rs:19-25]().

**Sources:** `crates/tools/src/text.rs:1-123`

---

## 6. Snapping, Smart Guides, and Constraints (`snap.rs`)

The `snap` module coordinates all alignment feedback across tools via `SnapRequest` and `SnapView` definitions [crates/tools/src/snap.rs:1-56]().

### Snapping Passes
1. **Axis Separation**: Evaluates X and Y axes independently, respecting locked flags (`x_edges`, `y_edges`) [crates/tools/src/snap.rs:67-70]().
2. **Tolerance Calculation**: Converts screen pixel zones (`zone_px`) into document coordinate tolerances using `zone_tol` and `ToolContext::tol` [crates/tools/src/snap.rs:156-164]().
3. **Overlay Generation**: Produces alignment guides (`Overlay::Guide`), spacing indicators (`Overlay::Gap`), and dimension annotations (`Overlay::Measure`) [crates/tools/src/snap.rs:1-10], [crates/tools/src/snap.rs:121-150]().

**Sources:** `crates/tools/src/snap.rs:1-179`

---

# Page: User Interface (egui)

# User Interface (egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/dock.rs](crates/ui-egui/src/dock.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/object_control.rs](crates/ui-egui/src/object_control.rs)
- [crates/ui-egui/src/panels/interactive.rs](crates/ui-egui/src/panels/interactive.rs)
- [crates/ui-egui/src/toolbar.rs](crates/ui-egui/src/toolbar.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)

</details>



The `ui-egui` crate provides DesignCraft's desktop and web graphical user interface, built using the `egui` immediate-mode GUI framework [crates/ui-egui/src/lib.rs:1-7](). It establishes an Adobe InDesign-parity visual environment [ROADMAP.md:21-22] that interfaces directly with `designcraft-engine` [crates/ui-egui/src/lib.rs:1-5] via session state and command dispatch.

Sources: `crates/ui-egui/src/lib.rs:1-88`, `ROADMAP.md:21-22`

---

## Architecture Overview

The interface architecture connects user actions and input events to the core session state, routing view changes through `DesignApp` and executing edits via command registrations.

Diagram: UI Component Architecture
```mermaid
graph TD
    UI["DesignApp (crates/ui-egui/src/lib.rs)"] --> C["Chrome & Application Bar (crates/ui-egui/src/chrome.rs)"]
    UI --> M["Menus & Shortcuts (crates/ui-egui/src/menus.rs)"]
    UI --> T["Tools Panel (crates/ui-egui/src/toolbar.rs)"]
    UI --> D["Dock & Panels (crates/ui-egui/src/dock.rs)"]
    UI --> Dialogs["Dialog Manager (crates/ui-egui/src/dialogs.rs)"]
    UI --> Canvas["Canvas Renderer (crates/ui-egui/src/canvas.rs)"]
    UI --> Session["designcraft_engine::Session"]
```
Sources: `crates/ui-egui/src/lib.rs:1-44`, `crates/ui-egui/src/menus.rs:1-25`, `crates/ui-egui/src/chrome.rs:1-5`

---

## 5.1 Application Shell, Menus and Workspaces

The application shell establishes the primary window chrome, native-style menu bars, command lookup tables (`UI_COMMANDS` and `MENUS`), and docking panel states. The application bar coordinates document tabs, quick search, and global window states. 

For full details on command routing, toolbar widgets, and layout persistence, see [Application Shell, Menus and Workspaces](#5.1).

Sources: `crates/ui-egui/src/menus.rs:1-25`, `crates/ui-egui/src/chrome.rs:1-25`, `crates/ui-egui/src/lib.rs:102-129`

---

## 5.2 Canvas Rendering and View

The canvas handles viewport navigation, scale transformations (`Xf`), spread slots, pasteboard bounds, overscan calculations, and async render coordination. It translates user pan and zoom requests into spatial transformations while utilizing background workers for tile updates and damage patching.

For details on viewport management, transform math, and render synchronization, see [Canvas Rendering and View](#5.2).

Sources: `crates/ui-egui/src/lib.rs:27-27`

---

## 5.3 Panels and Task Bar

Panels provide specialized controls for document objects, styles, swatches, layers, and typography. The right dock supports both expanded tabbed panels and collapsed icon strips with flyout behaviors [crates/ui-egui/src/dock.rs:1-51], while the contextual task bar adjusts options dynamically based on selection state.

For details on panel layouts, specific inspectors, and interactive widgets, see [Panels and Task Bar](#5.3).

Sources: `crates/ui-egui/src/dock.rs:1-59`, `crates/ui-egui/src/object_control.rs:1-12`

---

## 5.4 Dialogs

Modal and non-modal dialogs use a unified `Dialog` structure where input fields are mapped to JSON representations [crates/ui-egui/src/dialogs.rs:1-3]. This design allows both interactive user edits and automated command channel manipulation (`ui.dialog.set` and `ui.dialog.confirm`). Measurement fields support unit parsing and arithmetic calculations.

Diagram: Dialog Execution Flow
```mermaid
graph TD
    Trigger["UserAction or Command"] --> NewDialog["Dialog::new (crates/ui-egui/src/dialogs.rs)"]
    NewDialog --> FieldMap["Dialog.fields: Map<String, Value>"]
    FieldMap --> UIEdit["egui Render Loop & Input"]
    UIEdit --> Confirm["Confirm / Submit"]
    Confirm --> EngineRun["Session::execute / App::run"]
```
Sources: `crates/ui-egui/src/dialogs.rs:1-88`

For details on specific dialog schemas, setup wizards, and field bindings, see [Dialogs](#5.4).

Sources: `crates/ui-egui/src/dialogs.rs:1-131`

---

## 5.5 Localization (i18n)

Localization manages interface strings through static translation tables and per-language modules. It provides fallback handling when keys are missing and supports dynamic switching of application menus, dialog titles, and panel headings.

For details on adding languages and translation table formats, see [Localization (i18n)](#5.5).

Sources: `crates/ui-egui/src/i18n.rs`

---

# Page: Application Shell, Menus and Workspaces

# Application Shell, Menus and Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [apps/designcraft/src/native_menu.rs](apps/designcraft/src/native_menu.rs)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/dock.rs](crates/ui-egui/src/dock.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/object_control.rs](crates/ui-egui/src/object_control.rs)
- [crates/ui-egui/src/panel_docking.rs](crates/ui-egui/src/panel_docking.rs)
- [crates/ui-egui/src/panel_docking_tests.rs](crates/ui-egui/src/panel_docking_tests.rs)
- [crates/ui-egui/src/panels/interactive.rs](crates/ui-egui/src/panels/interactive.rs)
- [crates/ui-egui/src/toolbar.rs](crates/ui-egui/src/toolbar.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)

</details>



This page documents the UI architecture of the `designcraft-ui-egui` crate, focusing on the application shell, menu definitions, command routing (`run_ui`), UI chrome, custom vector icon sets, InDesign-style widgets, panel docking, saved workspaces, and native platform menu integration.

---

## 1. Command Dispatch and Menu Architecture (`UI_COMMANDS`)

DesignCraft’s user interface is thin; almost all user actions are funneled through `DesignApp::run`, which checks whether a command is a UI/view-only command or dispatches it down to the engine session. Menu structures and command metadata are centralized in `crates/ui-egui/src/menus.rs` via the `UI_COMMANDS` array and native menu trees.

```mermaid
graph TD
    UserAction["User Action / Shortcut / Search"] -->|Dispatches| DesignAppRun["DesignApp::run"]
    DesignAppRun -->|UI Command ID| UICommandDispatch["crates/ui-egui/src/menus.rs"]
    DesignAppRun -->|Engine Command ID| EngineSession["designcraft-engine Session"]
    UICommandDispatch -->|Modifies State| UiStateStruct["crates/ui-egui/src/lib.rs"]

    subclassDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class DesignAppRun,UICommandDispatch,UiStateStruct code;
```
*Diagram 1: Command dispatch flow connecting natural language user actions to engine and UI code entities.*

Sources: `crates/ui-egui/src/menus.rs:1-112`, `crates/ui-egui/src/lib.rs:1-50`

---

## 2. Application Shell, Chrome, and Toolbars

The application shell orchestrates the main window layout using an InDesign 2026-inspired visual hierarchy. It comprises the top application bar (housing menus, recent file lists, quick-apply, and command search), document tabs, the left Tools panel, and the right panel dock.

### Application Bar & Search
The application bar contains a live search field implemented in `crates/ui-egui/src/chrome.rs`. This search field (`search_field`) filters through UI command labels dynamically in the current interface language, supporting keyboard navigation (`↑`/`↓`, `Enter`, `Escape`) to execute commands directly.

### Tools Panel
The left-hand Tools panel (`crates/ui-egui/src/toolbar.rs`) organizes drawing and editing tools into logical groups (`TOOL_GROUPS`), supporting tool flyouts via long-press interactions, double-column toggles (`SPLIT_IN_TWO_COLUMNS`), and direct double-click bindings to tool settings dialogs.

### Right Dock
The right dock (`crates/ui-egui/src/dock.rs`) manages collapsed icon columns and expanded panel stacks (Properties, Pages, Layers). Panels can be torn out, tabbed, or stacked dynamically.

```mermaid
graph TD
    MainShell["App Shell Container"] --> AppChrome["Application Bar & Search\ncraters/ui-egui/src/chrome.rs"]
    MainShell --> ToolPanel["Tools Panel & Flyouts\ncraters/ui-egui/src/toolbar.rs"]
    MainShell --> RightDock["Expanded & Collapsed Dock\ncraters/ui-egui/src/dock.rs"]
    MainShell --> DocumentCanvas["Canvas & Viewport\ncrates/ui-egui/src/canvas.rs"]
    
    subclassDef file fill:#f9f,stroke:#333,stroke-width:1px;
    class AppChrome,ToolPanel,RightDock,DocumentCanvas file;
```
*Diagram 2: Application shell layout hierarchy linking structural UI components to their defining source files.*

Sources: `crates/ui-egui/src/chrome.rs:1-120`, `crates/ui-egui/src/toolbar.rs:1-123`, `crates/ui-egui/src/dock.rs:1-127`

---

## 3. Icon System and InDesign-Style Widgets

DesignCraft avoids external raster icon assets by rendering original vector graphics programmatically on a 20×20 grid (`crates/ui-egui/src/icons.rs`). 

```rust
// Example icon painting signature in crates/ui-egui/src/icons.rs
pub fn paint(p: &Painter, r: Rect, name: &str, c: Color32)
```

### Precision Numeric Fields (`NumField`)
To match Adobe InDesign's precise measurements, UI input fields are implemented as 21 pt tall controls (`crates/ui-egui/src/widgets.rs`). The `NumField` component handles:
- **Measures & Units**: Translating points across units (`Unit::Points`, `Unit::Picas`, `Unit::Inches`, `Unit::Millimeters`, etc.).
- **Arithmetic Parsing**: Supporting inline calculations (e.g., `12+3`, `50%*2`) via `NumKind::parse`.
- **Spinner Segments**: Optional 18 pt spinner segments (`SEG_W`) on the left of values for step increments.

Sources: `crates/ui-egui/src/icons.rs:1-80`, `crates/ui-egui/src/widgets.rs:1-138`

---

## 4. Docking, Panel Management, and Saved Workspaces

Workspace layouts and panel dock states are serialized into `SavedWorkspace` structs (`crates/ui-egui/src/lib.rs`). Shared panel docking logic leverages the `craft_ui::docking` layout engine (`crates/ui-egui/src/panel_docking.rs`), ensuring atomic moves, splits, tab reordering, and floating window management.

```rust
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SavedWorkspace {
    pub name: String,
    pub control_bar: bool,
    pub task_bar: bool,
    pub task_bar_pin: Option<[f32; 2]>,
    pub tools_double_column: bool,
    pub dock_tab: String,
    pub dock_expanded: bool,
    pub open_panel: Option<String>,
    pub floating: Vec<(String, [f32; 2])>,
    pub docking: Option<craft_ui::docking::Layout<String>>,
    pub docking_hidden: std::collections::BTreeMap<String, craft_ui::docking::Location<String>>,
    pub icon_groups: Option<Vec<Vec<String>>>,
    pub keep_panels: bool,
    pub hidden_menu_items: Option<Vec<String>>,
}
```

When users invoke workspace transitions (e.g., switching between "Essentials" and custom layouts), `panel_docking` validates the target layout tree against circular dependencies and orphaned panel IDs before committing the state to `UiState`.

Sources: `crates/ui-egui/src/lib.rs:100-130`, `crates/ui-egui/src/panel_docking.rs:1-163`

---

## 5. Native Menu Bar Integration

On macOS hosts, DesignCraft bypasses egui-drawn window menus in favor of a native system menu bar (`apps/designcraft/src/native_menu.rs`) using the `muda` crate. 

The `NativeMenu` struct maps the application's menu tree directly to AppKit system menus:
- **Event Polling**: Menu events received through `MenuEvent::receiver()` wake the egui render loop via `Context::request_repaint`.
- **Dynamic Refreshing**: Recent file lists (`refresh_recent`), interface language changes, and CJK feature flags trigger structural updates to the native menu tree.
- **Shortcuts**: Native accelerators are registered for menu items, while modifier-less shortcuts remain active in the canvas window.

Sources: `apps/designcraft/src/native_menu.rs:1-153`

---

# Page: Canvas Rendering and View

# Canvas Rendering and View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/page.rs](crates/doc/src/page.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/render/src/damage.rs](crates/render/src/damage.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/tools/src/nav.rs](crates/tools/src/nav.rs)
- [crates/tools/src/select.rs](crates/tools/src/select.rs)
- [crates/tools/src/snap.rs](crates/tools/src/snap.rs)
- [crates/tools/src/tests.rs](crates/tools/src/tests.rs)
- [crates/tools/src/thread.rs](crates/tools/src/thread.rs)
- [crates/tools/src/xform.rs](crates/tools/src/xform.rs)
- [crates/ui-egui/examples/ui_shot.rs](crates/ui-egui/examples/ui_shot.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/parent_canvas_tests.rs](crates/ui-egui/src/parent_canvas_tests.rs)

</details>



## Purpose and Scope
This page covers the technical architecture of the document canvas within the `designcraft-ui-egui` and `designcraft-tools` crates. It details the coordinate transformation engine (`Xf`), spread slots and pasteboard layout, view requests, navigation tools, incremental damage patching (`designcraft-render`), and asynchronous rendering workflows.

---

## Coordinate Systems and Transforms (`Xf`)
The canvas maps document points (measured in points, where 1 pt = 1/72 inch) to screen coordinates (pixels, modified by scale factors and rotation). The core transformation logic is managed by the `Xf` struct defined in `crates/ui-egui/src/canvas.rs`.

### The `Xf` Struct
The `Xf` struct stores the viewport layout parameters:
- `min`: The top-left position of the unrotated view rectangle (`egui::Pos2`) [crates/ui-egui/src/canvas.rs:21-30]().
- `origin`: The top-left origin point in document canvas coordinates (`designcraft_geom::Point`) [crates/ui-egui/src/canvas.rs:21-30]().
- `zoom`: The current scaling factor (`f64`) [crates/ui-egui/src/canvas.rs:21-30]().
- `rot`: Quarter turns clockwise about the viewport center (`u8`) [crates/ui-egui/src/canvas.rs:21-30]().
- `pivot`: The center point around which rotations occur (`egui::Pos2`) [crates/ui-egui/src/canvas.rs:21-30]().

Key methods on `Xf`:
- `Xf::to_screen(p: Point) -> Pos2`: Converts a canvas coordinate point to screen space, factoring in zoom, origin offset, and rotational quarter turns [crates/ui-egui/src/canvas.rs:54-57]().
- `Xf::to_canvas(p: Pos2) -> Point`: Inverts screen coordinates back into document space [crates/ui-egui/src/canvas.rs:66-69]().
- `Xf::affine(ppp: f64, area_min: Pos2) -> Affine`: Produces a combined Vello-compatible affine transformation matrix (`designcraft_geom::Affine`) for hardware-accelerated vector rendering [crates/ui-egui/src/canvas.rs:74-82]().

```mermaid
graph TD
    subcode["Coordinate Space Conversion"]
    DocCoord["Document Point (Point)"] -->|Xf::to_screen| ScreenCoord["Screen Position (Pos2)"]
    ScreenCoord -->|Xf::unrotate| Unrotated["Unrotated Screen Space"]
    Unrotated -->|Xf::to_canvas| DocCoord2["Document Point (Point)"]
    DocCoord -->|Xf::affine| VelloMatrix["Affine Matrix (Vello)"]

    style DocCoord fill:#fff,stroke:#333,stroke-width:2px
    style ScreenCoord fill:#fff,stroke:#333,stroke-width:2px
    style VelloMatrix fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `crates/ui-egui/src/canvas.rs:20-82`

---

## Spread Slots and Pasteboard Layout
Spreads are positioned across an infinite canvas via `CanvasLayout` and `SpreadSlot` (`crates/tools/src/layout.rs`) [crates/tools/src/lib.rs:35](). 
- The **pasteboard** is the grey working area surrounding spreads where objects can be temporarily staged.
- **Spread slots** (`SpreadSlot`) allocate bounding rectangles for document spreads and parent (master) spreads, calculating local transforms relative to the global document layout.
- `fit(app, rect, what)` and `fit_bounds(app, rect, b)` compute target zoom and origin offsets to fit specific elements (e.g., `"page"`, `"all"`, `"selection"`) within the viewport rectangle [crates/ui-egui/src/canvas.rs:88-133]().

```mermaid
graph TD
    sublayout["Canvas Layout Architecture"]
    CanvasLayout["CanvasLayout"] -->|Contains| SpreadSlots["Vec<SpreadSlot>"]
    SpreadSlots -->|Maps| SpreadRef["SpreadRef (Doc / Parent)"]
    SpreadRef -->|Computes Bounds| SlotBounds["Rect (Canvas Space)"]
    SlotBounds -->|Fitted via| FitBounds["fit_bounds() / fit()"]
    FitBounds -->|Updates| ViewState["View (zoom, origin)"]

    style CanvasLayout fill:#fff,stroke:#333,stroke-width:2px
    style SpreadSlots fill:#fff,stroke:#333,stroke-width:2px
    style FitBounds fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `crates/ui-egui/src/canvas.rs:88-148`, `crates/tools/src/lib.rs:35`

---

## View Requests and Navigation Tools
Navigation across the canvas is driven by actions emitted by tools like `HandTool` and `ZoomTool` (`crates/tools/src/nav.rs`), which return `Action::View` commands containing JSON payloads [crates/tools/src/nav.rs:1-107]().

### View Action Payloads
- **Pan**: `{"pan": [dx, dy]}` shifts the view origin based on screen delta [crates/tools/src/nav.rs:41]().
- **Zoom**: `{"zoomAt": [x, y], "factor": f}` scales the zoom around a specific canvas point [crates/tools/src/nav.rs:88]().
- **Power Zoom**: `{"powerZoom": "start" | "move" | "end", "at": [x, y]}` triggers an overview zoom mode where dragging a rect navigates instantly across large spreads [crates/tools/src/nav.rs:25-35]().

Sources: `crates/tools/src/nav.rs:1-107`, `crates/tools/src/lib.rs:113-126`

---

## Damage Patching and Invalidation
To prevent full-window repaints during heavy edits (such as typing in a text frame), DesignCraft uses incremental damage tracking implemented in `crates/render/src/damage.rs` [crates/render/src/damage.rs:1-136]().

### The Damage Algorithm
- `damage(old: &Document, new: &Document) -> Option<Vec<(SpreadRef, Rect)>>`: Compares document states and returns a list of modified bounding boxes per spread [crates/render/src/damage.rs:15-18]().
- `damage_with(old, new, cache)` leverages composition caches (`designcraft_compose::Cache`) to identify precisely which text frames had their layout affected, restricting repaints to localized regions [crates/render/src/damage.rs:19-24]().
- **Conservative Fallback**: Global changes (e.g., changes to swatches, styles, layers, document settings, or variables) return `None`, forcing a full re-render [crates/render/src/damage.rs:4-6, 25-38]().

```mermaid
graph TD
    subdamage["Damage Patching Lifecycle"]
    OldDoc["Document (old)"] -->|Compared With| DiffEngine["damage_with()"]
    NewDoc["Document (new)"] -->|Compared With| DiffEngine
    Cache["Cache (Compose Cache)"] -->|Inspects Frame Changes| DiffEngine
    DiffEngine -->|Global Change Detected?| Fallback["Returns None (Full Repaint)"]
    DiffEngine -->|Localized Changes| RegionList["Returns Option<Vec<(SpreadRef, Rect)>>"]
    RegionList -->|Repaints Only Damaged Rects| Renderer["Vello CPU/GPU Renderer"]

    style DiffEngine fill:#fff,stroke:#333,stroke-width:2px
    style RegionList fill:#fff,stroke:#333,stroke-width:2px
    style Renderer fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `crates/render/src/damage.rs:1-136`

---

## Cursors and Pointer Handling
User interactions are processed through `PointerEvent`, capturing raw coordinates, modifier keys (`Mods`), and click cadence (`PointerKind`) [crates/tools/src/lib.rs:38-92]().

- **Pointer Events**: `PointerKind` supports `Down`, `Drag`, `Up`, `Move`, and `DoubleClick` [crates/tools/src/lib.rs:53-61]().
- **Modifier Keys**: `Mods` tracks `shift`, `alt`, `cmd`, `ctrl`, and `space` states [crates/tools/src/lib.rs:38-51]().
- **Tool Dispatch**: Tools evaluate `PointerEvent` objects within a `ToolContext` and emit `Action` enumerations (`Begin`, `Preview`, `Commit`, `Cancel`, `Exec`, `Dialog`, `SwitchTool`, `View`, `Handled`) [crates/tools/src/lib.rs:113-126, 209-223]().

Sources: `crates/tools/src/lib.rs:38-126`, `crates/tools/src/lib.rs:209-223`

---

# Page: Panels and Task Bar

# Panels and Task Bar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/style.rs](crates/engine/src/cmd/style.rs)
- [crates/ui-egui/src/panels/font_menu.rs](crates/ui-egui/src/panels/font_menu.rs)
- [crates/ui-egui/src/panels/glyphs.rs](crates/ui-egui/src/panels/glyphs.rs)
- [crates/ui-egui/src/panels/layers.rs](crates/ui-egui/src/panels/layers.rs)
- [crates/ui-egui/src/panels/library.rs](crates/ui-egui/src/panels/library.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/properties.rs](crates/ui-egui/src/panels/properties.rs)
- [crates/ui-egui/src/panels/styles.rs](crates/ui-egui/src/panels/styles.rs)
- [crates/ui-egui/src/panels/swatches.rs](crates/ui-egui/src/panels/swatches.rs)
- [crates/ui-egui/src/taskbar.rs](crates/ui-egui/src/taskbar.rs)

</details>



## Purpose and Scope
This page details the implementation of the UI panels and contextual task bar within the `ui-egui` crate of DesignCraft. It covers the context-sensitive properties panel, floating HUD contextual task bar, document management panels (swatches, layers, pages, styles), typography tools (font menu, glyphs), and asset repositories (library, book).

---

## 1. Properties Panel Architecture
The Properties panel is context-sensitive, structured around an InDesign-parity selection-type band followed by collapsible sections tailored to the current selection state.

Selection state is evaluated via `sel_info` in `crates/ui-egui/src/panels/mod.rs:120`, returning a `SelInfo` summary struct containing geometry, opacity, strokes, fills, text wrap attributes, and corner configurations.

```rust
pub struct SelInfo {
    pub page_rect: Rect,
    pub count: usize,
    pub fill: String,
    pub stroke: String,
    pub stroke_weight: f64,
    pub stroke_align: StrokeAlign,
    pub opacity: f64,
    pub shadow: bool,
    pub wrap: &'static str,
    pub columns: Option<u32>,
    pub kind: &'static str,
    pub is_graphic: bool,
    pub is_text: bool,
    pub stroke_kind: String,
    pub corner: (CornerShape, f64),
    pub locked: bool,
}
```
*(Cited from `crates/ui-egui/src/panels/mod.rs:33-60`)*

The main dispatch function `show` inspects the active session state (`DesignApp`), rendering text attributes if text is selected, page settings if the page tool is active with no items selected, or transformation, appearance, alignment, and flex layout sections for geometric shapes and frames.

```mermaid
graph TD
    A["DesignApp"] --> B["panels::properties::show"]
    B --> C{Selection State}
    C -->|Has Text Selection| D["text_style_section / character_section / paragraph_section"]
    C -->|Page Tool & No Selection| E["page_sections"]
    C -->|No Selection| F["document_sections"]
    C -->|Object Selection| G["transform_section / appearance_section / align_row / flex_section"]
```
*Figure 1: Properties Panel Selection Routing to Code Entities.*

Sources: `crates/ui-egui/src/panels/properties.rs:78-160`, `crates/ui-egui/src/panels/mod.rs:33-60`

---

## 2. Contextual Task Bar
The Contextual Task Bar is a floating 36 pt HUD rendered immediately below the selection or at a user-pinned coordinate, implemented in `crates/ui-egui/src/taskbar.rs:1-12`.

```mermaid
graph TD
    A["taskbar::show"] --> B{Task Bar Enabled?}
    B -->|Yes| C["Compute Bounding Box & Canvas Clamp"]
    C -->|Pinned?| D["Use pinned offset inside canvas"]
    C -->|Unpinned?| E["Position below selection or above if clipped"]
    E --> F["Render egui::Area with Frame & Drag Grip"]
    F --> G{Selection Type}
    G -->|Text Active| H["text_controls"]
    G -->|Object Active| I["object_controls"]
```
*Figure 2: Contextual Task Bar Layout and Pinning Lifecycle.*

The bar features a drag grip (`window.taskBarPin`) which dynamically persists screen placement relative to the active canvas pane (`crates/ui-egui/src/taskbar.rs:66-73`). Content switches between text frame options (such as auto-sizing) and object operations based on `SelInfo` state (`crates/ui-egui/src/taskbar.rs:77-84`).

Sources: `crates/ui-egui/src/taskbar.rs:1-87`

---

## 3. Swatches and Styles Panels
Swatches and character/paragraph styles provide centralized document resource management.

### Swatches
Managed in `crates/ui-egui/src/panels/swatches.rs:10`, the swatches panel displays document colors, gradients, and color groups. It integrates with `color_target` to determine whether fill or stroke modifications target selected text or geometric objects (`crates/ui-egui/src/panels/mod.rs:72-81`). Spot ink options and process conversions are driven through `ink.options` commands (`crates/ui-egui/src/panels/swatches.rs:105-127`).

### Styles
Paragraph and character styles are rendered via `list` in `crates/ui-egui/src/panels/styles.rs:9`. The interface displays style hierarchies grouped by folder structures, tracking local overrides indicated by a `+` suffix (`crates/ui-egui/src/panels/styles.rs:19-57`). Style redefinition maps changes back to the engine via commands such as `style.paragraph.redefine` and `style.character.redefine` (`crates/engine/src/cmd/style.rs:30`).

Sources: `crates/ui-egui/src/panels/swatches.rs:10-127`, `crates/ui-egui/src/panels/styles.rs:9-98`, `crates/engine/src/cmd/style.rs:22-47`

---

## 4. Layers, Pages, and Hierarchy Panels
The Layers panel (`crates/ui-egui/src/panels/layers.rs:1`) constructs a hierarchical tree of spreads, layers, groups, and items.

- **Visibility & Locking**: Each item row supports visibility (`eye`) and edit protection (`lock`) toggles handled by `eye_lock` (`crates/ui-egui/src/panels/layers.rs:61-90`).
- **Drag and Drop**: Reordering layers, restacking objects within groups, or moving items between layers is governed by `drop_target` computations (`crates/ui-egui/src/panels/layers.rs:167-175`).

Sources: `crates/ui-egui/src/panels/layers.rs:1-175`

---

## 5. Typography and Utility Panels: Fonts, Glyphs, and Library
Specialized panels manage font selection, character insertion, and component reuse.

### Font Menu
Implemented in `crates/ui-egui/src/panels/font_menu.rs:1`, the font menu provides search filtering, classification scoping via `designcraft_fonts::ScopedFonts`, preview sizing, and recently used caching (`crates/ui-egui/src/panels/font_menu.rs:39-146`).

### Glyphs Panel
The glyphs panel renders character grids using texture generation helpers (`designcraft_render::glyphs::glyph_grid`), scaling across maximum GPU texture limits and supporting direct Unicode lookups (`crates/ui-egui/src/panels/glyphs.rs:22-133`).

### Object Library and Content Conveyor
Managed in `crates/ui-egui/src/panels/library.rs:9`, this panel controls the Content Collector conveyor (`app.session.conveyor`), external `.dclib` archives via `library.open`, and library item persistence (`crates/ui-egui/src/panels/library.rs:9-85`).

Sources: `crates/ui-egui/src/panels/font_menu.rs:1-146`, `crates/ui-egui/src/panels/glyphs.rs:22-133`, `crates/ui-egui/src/panels/library.rs:9-85`

---

# Page: Dialogs

# Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/doc/src/tests.rs](crates/doc/src/tests.rs)
- [crates/engine/src/cmd/paths.rs](crates/engine/src/cmd/paths.rs)
- [crates/render/src/fx.rs](crates/render/src/fx.rs)
- [crates/render/tests/effects.rs](crates/render/tests/effects.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/effects_dialog.rs](crates/ui-egui/src/effects_dialog.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/new_document.rs](crates/ui-egui/src/new_document.rs)
- [crates/ui-egui/src/section_options.rs](crates/ui-egui/src/section_options.rs)

</details>



## Purpose and Scope

This section covers the modal dialog architecture within the DesignCraft user interface (`designcraft-ui-egui`), specifically how modal windows maintain state via JSON field maps, parse measurements across different typographic units, and integrate with the engine command channel. It details core dialog implementations including New Document, Document Setup, Margins & Columns, Object Effects, Preferences, and Section Options.

Sources: `crates/ui-egui/src/dialogs.rs:1-24` [crates/ui-egui/src/dialogs.rs:1-24]()

---

## 1. The `Dialog` Struct and Field Map Architecture

DesignCraft modal dialogs are driven by the `Dialog` struct, which decouples UI presentation from programmatic execution by storing all form fields inside a strongly-typed JSON map (`serde_json::Map<String, Value>`). This structure allows the automation control channel to modify settings (`ui.dialog.set`) and confirm actions (`ui.dialog.confirm`) exactly as an interactive user would.

```rust
pub struct Dialog {
    pub id: String,
    pub fields: Map<String, Value>,
    #[serde(skip)]
    pub unit: Unit,
}
```

When a dialog is instantiated via `Dialog::new(id, params)`, default parameters are merged based on the dialog identifier (`newDocument`, `qrCode`, `insertTable`, `findChange`, `pdfExport`, etc.).

```
Title: Dialog Initialization and State Flow
[Natural Language Space: User Action] --> [Code Entity Space: Dialog::new]
[Natural Language Space: Control Channel JSON] --> [Code Entity Space: Dialog::new]
[Code Entity Space: Dialog::new] --> [Code Entity Space: fields (serde_json::Map)]
[Code Entity Space: fields (serde_json::Map)] --> [Code Entity Space: set_field() / pt() / m()]
[Code Entity Space: set_field() / pt() / m()] --> [Code Entity Space: confirm() / app.run()]
```

Sources: `crates/ui-egui/src/dialogs.rs:16-88` [crates/ui-egui/src/dialogs.rs:16-88](), `crates/ui-egui/src/dialogs.rs:89-131` [crates/ui-egui/src/dialogs.rs:89-131]()

---

## 2. Measurement Parsing and Unit Handling

Measurement fields in dialogs support relative or absolute units (points, picas, inches, millimeters, centimeters, ciceros, agates, pixels). The `Dialog` struct maintains a document-level `Unit` instance which dictates how bare numbers are interpreted. Helper methods on `Dialog` handle coercion:

- `Dialog::m(&self, k: &str) -> Option<f64>`: Parses measurements using document units via `parse_measure`.
- `Dialog::pt(&self, k: &str) -> Option<f64>`: Forces parsing relative to `Unit::Points`.
- `Dialog::n(&self, k: &str) -> Option<f64>`: Parses generic numeric inputs.
- `Dialog::b(&self, k: &str) -> bool`: Extracts boolean flags.

```rust
    fn m(&self, k: &str) -> Option<f64> {
        match self.fields.get(k) {
            Some(Value::Number(n)) => n.as_f64(),
            Some(Value::String(s)) => parse_measure(s, self.unit).ok(),
            _ => None,
        }
    }
```

Sources: `crates/ui-egui/src/dialogs.rs:106-130` [crates/ui-egui/src/dialogs.rs:106-130](), `crates/ui-egui/src/new_document.rs:75-86` [crates/ui-egui/src/new_document.rs:75-86]()

---

## 3. Key Modal Dialogs and Implementations

### New Document
The **New Document** dialog (`File > New > Document`) mimics Adobe InDesign's layout, supporting preset categories (Recent, Saved, Print, Web, Mobile) and custom geometry configuration (`crates/ui-egui/src/new_document.rs`). 

- `fields_for(nd: &NewDocument)` serializes dimensions, page counts, facing pages, primary text frame flags, columns, gutters, margins, bleeds, and slugs.
- `params(d: &Dialog)` translates the active JSON field map into `file.new` command parameters.

```
Title: New Document Command Mapping
[Natural Language Space: New Document Window] --> [Code Entity Space: new_document::defaults]
[Code Entity Space: new_document::defaults] --> [Code Entity Space: Dialog::new]
[Code Entity Space: Dialog::new] --> [Code Entity Space: new_document::params]
[Code Entity Space: new_document::params] --> [Code Entity Space: Session::run("file.new")]
```

Sources: `crates/ui-egui/src/new_document.rs:1-68` [crates/ui-egui/src/new_document.rs:1-68](), `crates/ui-egui/src/new_document.rs:96-122` [crates/ui-egui/src/new_document.rs:96-122]()

### Object Effects
The **Effects** dialog (`Object > Effects`) consolidates transparency, drop shadows, inner shadows, outer glows, glows, bevels, satins, basic/directional feathers, and gradient feathers into a single modal interface (`crates/ui-egui/src/effects_dialog.rs`).

- `open(app, page)` extracts selected item properties and populates the effects JSON state.
- `preview(app, d)` hooks into the session interaction lifecycle via `app.session.begin_interaction` and `app.session.preview` to render soft effects in real time without committing undo history until confirmed.
- `confirm(app, d)` finalizes the edit step via `object.effects`.

Sources: `crates/ui-egui/src/effects_dialog.rs:1-65` [crates/ui-egui/src/effects_dialog.rs:1-65](), `crates/ui-egui/src/effects_dialog.rs:118-153` [crates/ui-egui/src/effects_dialog.rs:118-153]()

### Numbering & Section Options
The **Numbering & Section Options** dialog (`Layout > Numbering & Section Options`) configures document sections, page prefixes, numbering styles (Arabic, Roman, Letters, etc.), and chapter numbering parameters (`crates/ui-egui/src/section_options.rs`).

- `open(app)` reads active spread indexes and document metadata to construct initial fields.
- `confirm(app, d)` compiles section boundaries and chapter parameters into `layout.numberingOptions` command payloads.

Sources: `crates/ui-egui/src/section_options.rs:1-56` [crates/ui-egui/src/section_options.rs:1-56](), `crates/ui-egui/src/section_options.rs:65-81` [crates/ui-egui/src/section_options.rs:65-81]()

---

## 4. Summary Table of Dialog Command Dispatch

| Dialog Name | Command ID / Identifier | Handler Module | Description |
| :--- | :--- | :--- | :--- |
| **New Document** | `app.newDocumentDialog` (`file.new`) | `new_document.rs` | Preset selection, geometry, margins, columns, bleed, slug. |
| **Effects** | `effects.dialog` (`object.effects`) | `effects_dialog.rs` | Drop shadows, glows, feathers, transparency blend modes. |
| **Section Options** | `layout.numberingOptions` | `section_options.rs` | Page numbering ranges, style prefixes, chapter source. |
| **PDF Export** | `app.pdfExport` (`file.exportPdf`) | `lib.rs` (`PdfExportSettings`) | General settings, compression, marks, bleeds, standard. |
| **Insert Table** | `app.insertTableDialog` (`table.insert`) | `dialogs.rs` | Rows, columns, header/footer configuration. |

Sources: `crates/ui-egui/src/menus.rs:18-112` [crates/ui-egui/src/menus.rs:18-112](), `crates/ui-egui/src/dialogs.rs:27-57` [crates/ui-egui/src/dialogs.rs:27-57]()

---

# Page: Localization (i18n)

# Localization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/i18n.rs](crates/ui-egui/src/i18n.rs)
- [crates/ui-egui/src/i18n/ar.rs](crates/ui-egui/src/i18n/ar.rs)
- [crates/ui-egui/src/i18n/cs.rs](crates/ui-egui/src/i18n/cs.rs)
- [crates/ui-egui/src/i18n/de.rs](crates/ui-egui/src/i18n/de.rs)
- [crates/ui-egui/src/i18n/fr.rs](crates/ui-egui/src/i18n/fr.rs)
- [crates/ui-egui/src/i18n/it.rs](crates/ui-egui/src/i18n/it.rs)
- [crates/ui-egui/src/i18n/ja.rs](crates/ui-egui/src/i18n/ja.rs)
- [crates/ui-egui/src/i18n/ka.rs](crates/ui-egui/src/i18n/ka.rs)
- [crates/ui-egui/src/i18n/pl.rs](crates/ui-egui/src/i18n/pl.rs)
- [crates/ui-egui/src/i18n/pt_br.rs](crates/ui-egui/src/i18n/pt_br.rs)
- [crates/ui-egui/src/i18n/ru.rs](crates/ui-egui/src/i18n/ru.rs)
- [crates/ui-egui/src/i18n/uk.rs](crates/ui-egui/src/i18n/uk.rs)
- [docs/localization-parity.md](docs/localization-parity.md)

</details>



## Purpose and Scope

The localization system in `designcraft` provides interface translation support for menus, dialogs, panel titles, and common user actions, exposed via **Preferences › General › Interface Language** [crates/ui-egui/src/i18n:1-3](). Untranslated strings gracefully fall back to English [crates/ui-egui/src/i18n:1-3](). The localization implementation resides entirely within the `ui-egui` crate under `crates/ui-egui/src/i18n.rs` [crates/ui-egui/src/i18n:1-] and its language-specific submodules [crates/ui-egui/src/i18n:7-17]().

Sources: [crates/ui-egui/src/i18n:1-17]()

---

## Core Data Structures: `LANGUAGES` and Static Translation Slices

The translation infrastructure relies on static array slices defined in `crates/ui-egui/src/i18n.rs` [crates/ui-egui/src/i18n:20-38]():

1. **`LANGUAGES`**: A compile-time constant slice of tuples `[(&str, &str)]` mapping locale identifiers (e.g., `"de"`, `"fr"`, `"ja"`) to their native language display names [crates/ui-egui/src/i18n:19-35](). An empty string `""` designates English as the default locale [crates/ui-egui/src/i18n:21]().
2. **`TABLE`**: A multi-language lookup table (`[(&str, [&str; 5])]`) mapping English source strings to fixed-size arrays of translations for core high-frequency languages (German, French, Spanish, Japanese, and Simplified Chinese) [crates/ui-egui/src/i18n:37-38]().

| Code | Native Name | Module / Storage |
| :--- | :--- | :--- |
| `""` | English | Default source strings |
| `"de"` | Deutsch | `crates/ui-egui/src/i18n/de.rs` [crates/ui-egui/src/i18n:9]() |
| `"fr"` | Français | `crates/ui-egui/src/i18n/fr.rs` [crates/ui-egui/src/i18n:10]() |
| `"es"` | Español | Shared `TABLE` slice [crates/ui-egui/src/i18n:24]() |
| `"ja"` | 日本語 | `crates/ui-egui/src/i18n/ja.rs` [crates/ui-egui/src/i18n:12]() |
| `"zh"` | 简体中文 | Shared `TABLE` slice [crates/ui-egui/src/i18n:26]() |
| `"ar"` | العربية | `crates/ui-egui/src/i18n/ar.rs` [crates/ui-egui/src/i18n:7]() |
| `"pt-br"` | Português (Brasil) | `crates/ui-egui/src/i18n/pt_br.rs` [crates/ui-egui/src/i18n:15]() |
| `"it"` | Italiano | `crates/ui-egui/src/i18n/it.rs` [crates/ui-egui/src/i18n:11]() |
| `"uk"` | Українська | `crates/ui-egui/src/i18n/uk.rs` [crates/ui-egui/src/i18n:17]() |
| `"ru"` | Русский | `crates/ui-egui/src/i18n/ru.rs` [crates/ui-egui/src/i18n:16]() |
| `"cs"` | Čeština | `crates/ui-egui/src/i18n/cs.rs` [crates/ui-egui/src/i18n:8]() |
| `"pl"` | Polski | `crates/ui-egui/src/i18n/pl.rs` [crates/ui-egui/src/i18n:14]() |
| `"ka"` | ქართული | `crates/ui-egui/src/i18n/ka.rs` [crates/ui-egui/src/i18n:13]() |

Sources: [crates/ui-egui/src/i18n:19-38]()

---

## Per-Language Modules

Beyond the shared `TABLE` array, comprehensive translations for individual locales are segregated into dedicated submodules under `crates/ui-egui/src/i18n/` [crates/ui-egui/src/i18n:7-17](). Each submodule declares a `pub(super) const TABLE: &[(&str, &str)]` mapping English key strings to target language string slices.

For example, the Italian module (`crates/ui-egui/src/i18n/it.rs`) provides desktop-publishing specific mappings [crates/ui-egui/src/i18n/it.rs:1-3]():

```rust
pub(super) const TABLE: &[(&str, &str)] = &[
    ("File", "File"),
    ("Edit", "Modifica"),
    ("Layout", "Layout"),
    ("Type", "Testo"),
    ("Object", "Oggetto"),
    ("Table", "Tabella"),
    // ...
];
```

Sources: [crates/ui-egui/src/i18n:7-17](), [crates/ui-egui/src/i18n/it.rs:1-10]()

---

## Translation Lookup and Fallback Behaviour

When the UI requests a translation for a string key under a specific active locale code, the resolution follows a strict fallback hierarchy:

```mermaid
graph TD
    Start["UIStringRequest"] --> CheckLang{ActiveLocale == English?}
    CheckLang -- Yes --> ReturnEnglish["Return Source String"]
    CheckLang -- No --> CheckModule{Per-Language Module Exists?}
    CheckModule -- Yes --> LookupModule["Query crates/ui-egui/src/i18n/[lang].rs TABLE"]
    LookupModule --> FoundInModule{Key Found?}
    FoundInModule -- Yes --> ReturnTranslation["Return Translated String"]
    FoundInModule -- No --> CheckShared{Check Shared TABLE Slice}
    CheckModule -- No --> CheckShared
    CheckShared --> FoundInShared{Key Found?}
    FoundInShared -- Yes --> ReturnShared["Return Shared Array Element"]
    FoundInShared -- No --> FallbackEnglish["Fallback to English Source"]
```
Sources: [crates/ui-egui/src/i18n:1-3](), [crates/ui-egui/src/i18n/it.rs:1-3]()

---

## Natural Language Space to Code Entity Space: Translation Architecture

The following diagram bridges natural language interface requirements to their corresponding Rust module and data structures within `designcraft`:

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    NL_DE["German UI Menu ('Datei')"]
    NL_IT["Italian UI Menu ('Modifica')"]
    NL_EN["English Fallback ('File')"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    C_I18N["crates/ui-egui/src/i18n.rs"]
    C_LANG["LANGUAGES const slice"]
    C_DE["crates/ui-egui/src/i18n/de.rs TABLE"]
    C_IT["crates/ui-egui/src/i18n/it.rs TABLE"]
    end

    NL_DE --> C_DE
    NL_IT --> C_IT
    NL_EN --> C_I18N
    C_I18N --> C_LANG
    C_DE -.-> C_I18N
    C_IT -.-> C_I18N
```
Sources: [crates/ui-egui/src/i18n:20-38](), [crates/ui-egui/src/i18n/it.rs:3-10](), [crates/ui-egui/src/i18n/de.rs:5-15]()

---

## Adding a New Language

Adding a new interface language to `designcraft` involves registering the language code, creating its translation module, and wiring it into the `ui-egui` crate structure.

```mermaid
graph TD
    Step1["1. Add locale tuple to LANGUAGES in crates/ui-egui/src/i18n.rs"] --> Step2["2. Declare module statement (mod [code];) in crates/ui-egui/src/i18n.rs"]
    Step2 --> Step3["3. Create file crates/ui-egui/src/i18n/[code].rs"]
    Step3 --> Step4["4. Define pub(super) const TABLE: &[(&str, &str)] mapping source strings"]
    Step4 --> Step5["5. Compile and test via cargo build -p ui-egui"]
```
Sources: [crates/ui-egui/src/i18n:7-35](), [crates/ui-egui/src/i18n/it.rs:3-10]()

---

# Page: Rendering, Color and Images

# Rendering, Color and Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/item.rs](crates/doc/src/item.rs)
- [crates/engine/src/cmd/transitions.rs](crates/engine/src/cmd/transitions.rs)
- [crates/pdf/src/export.rs](crates/pdf/src/export.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/pdfx.rs](crates/pdf/src/pdfx.rs)
- [crates/pdf/src/tests.rs](crates/pdf/src/tests.rs)
- [crates/pdf/src/transitions.rs](crates/pdf/src/transitions.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)

</details>



The rendering, color, and image pipeline in DesignCraft transforms abstract document models, composed text, and external graphic assets into high-fidelity on-screen raster views and prepress-ready print exports. Rendering tasks are partitioned between interactive rasterization using `vello_cpu` [crates/render/src/lib.rs:1-8]() and vector-based publishing via the PDF export subsystem [crates/pdf/src/lib.rs:1-5]().

This parent page provides a high-level overview of the rendering and color architecture. For comprehensive implementation details, see the respective child pages:
- **Raster Renderer**: For `vello_cpu` integration, `RenderOptions`, display quality modes, and separations preview, see [Raster Renderer](#6.1).
- **Color Management**: For swatches, gradients, ICC/CMS pipelines, and ink management, see [Color Management](#6.2).
- **Image and Graphic Import**: For raster decoding, EPS/PSD handling, and PDF bounding boxes, see [Image and Graphic Import](#6.3).

---

## Pipeline Architecture

DesignCraft separates non-printing UI chrome (such as guides, frame edges, and selection handles) from document content rendering. The renderer consumes spreads, placements, and view transforms to produce premultiplied RGBA buffers [crates/render/src/lib.rs:1-8]().

```mermaid
graph TD
    subgraph "Document Model Space"
        Document["Document"] --> Spreads["Spread"]
        Spreads --> Items["Item (Fill, Stroke, Text)"]
    end

    subgraph "Rasterization & Export Pipeline"
        Items --> RenderOpts["RenderOptions (crates/render/src/lib.rs)"]
        RenderOpts --> VelloCPU["vello_cpu Renderer"]
        VelloCPU --> Rendered["Rendered (RGBA Pixels)"]
        
        Items --> PdfOpts["PdfOptions (crates/pdf/src/lib.rs)"]
        PdfOpts --> KrillaWriter["krilla Backend"]
        KrillaWriter --> PdfBytes["PDF Export Output"]
    end

    style Document fill:#f9f,stroke:#333,stroke-width:2px
    style VelloCPU fill:#f9f,stroke:#333,stroke-width:2px
    style KrillaWriter fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [crates/render/src/lib.rs:1-23](), [crates/pdf/src/lib.rs:1-43]()*

---

## 6.1 Raster Renderer

The rasterization engine targets real-time viewport drawing and thumbnail generation. It manages display quality toggles, background overrides, and debugging highlights (such as overset text or missing fonts) using the `RenderOptions` configuration struct [crates/render/src/lib.rs:119-163]().

For deeper information on render passes, blend spaces, separation previews, and test suites, see [Raster Renderer](#6.1).

*Sources: [crates/render/src/lib.rs:119-163]()*

---

## 6.2 Color Management

DesignCraft utilizes a robust color and swatch model supporting spot colors, process colors, tints, and gradients [crates/doc/src/item.rs:13-81](). Fills and strokes reference document swatches rather than raw anonymous values, ensuring consistent color reproduction across screens and print devices.

```mermaid
graph TD
    subgraph "Color & Fill Entities"
        Fill["Fill (crates/doc/src/item.rs)"] --> SwatchRef["Swatch Name String"]
        Fill --> Tint["Tint Multiplier (f32)"]
        Fill --> Gradient["GradientSpec (Angle / Vector)"]
        
        SwatchValue["SwatchValue"] --> ColorType["ColorType (Process / Spot)"]
        SwatchValue --> ColorModel["Color (CMYK / RGB / Gray)"]
    end

    style Fill fill:#f9f,stroke:#333,stroke-width:2px
    style SwatchValue fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [crates/doc/src/item.rs:13-81]()*

For details on ICC profiles, ASE imports, ink managers, and rich black handling, see [Color Management](#6.2).

---

## 6.3 Image and Graphic Import

The graphics pipeline handles ingestion of external raster and vector assets. Placed images maintain bounding box constraints, clipping paths, and color profile translations. PDF and EPS assets are parsed to extract bounding geometries and vector fallback representations.

For details on raster decoding, EPS/PSD parsing, and PDF bounds computation, see [Image and Graphic Import](#6.3).

---

# Page: Raster Renderer

# Raster Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/item.rs](crates/doc/src/item.rs)
- [crates/engine/src/cmd/transitions.rs](crates/engine/src/cmd/transitions.rs)
- [crates/engine/tests/pdf_backend.rs](crates/engine/tests/pdf_backend.rs)
- [crates/pdf/src/export.rs](crates/pdf/src/export.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/pdfx.rs](crates/pdf/src/pdfx.rs)
- [crates/pdf/src/tests.rs](crates/pdf/src/tests.rs)
- [crates/pdf/src/transitions.rs](crates/pdf/src/transitions.rs)
- [crates/render/Cargo.toml](crates/render/Cargo.toml)
- [crates/render/src/blendspace.rs](crates/render/src/blendspace.rs)
- [crates/render/src/glyphs.rs](crates/render/src/glyphs.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/tests/golden/drop-shadow-spread.png](crates/render/tests/golden/drop-shadow-spread.png)
- [crates/render/tests/golden/drop-shadow-text.png](crates/render/tests/golden/drop-shadow-text.png)
- [crates/render/tests/golden/drop-shadow.png](crates/render/tests/golden/drop-shadow.png)
- [crates/render/tests/golden/feather.png](crates/render/tests/golden/feather.png)
- [crates/render/tests/golden/inner-shadow.png](crates/render/tests/golden/inner-shadow.png)
- [crates/render/tests/golden/outer-glow.png](crates/render/tests/golden/outer-glow.png)

</details>



The `designcraft-render` crate [crates/render/Cargo.toml:2]() provides the rendering pipeline for DesignCraft, translating document spreads, pages, frames, composed text, and images into premultiplied RGBA pixel buffers using `vello_cpu` [crates/render/src/lib.rs:1](). The renderer focuses strictly on document content, while non-printing chrome (guides, frame edges, selection handles) is rendered separately as crisp vector overlays by the UI layer [crates/render/src/lib.rs:3-5]().

---

## 1. Architecture and the `vello_cpu` Engine

The core rendering primitive is [`Rendered`](), which stores raster data as row-major premultiplied RGBA8 pixels along with pixel dimensions [crates/render/src/lib.rs:52-57](). It provides helper routines to convert to straight-alpha RGBA [crates/render/src/lib.rs:60-71](), encode to PNG [crates/render/src/lib.rs:73-87](), or export to JPEG [crates/render/src/lib.rs:88-104]().

To safeguard against integer overflows in `vello_cpu` (which handles dimension sizes internally via `u16` and aligns them to 4-pixel tiles and 128-pixel depth buckets), the renderer imposes strict dimension bounds [crates/render/src/lib.rs:43-46]():
* `MAX_SIDE`: `u16::MAX as u32 + 1 - 512` (the largest side length of a raster canvas) [crates/render/src/lib.rs:46]().
* `MAX_PAGE_PIXELS`: `1 << 29` (restricting maximum page rasters to 2 GiB of RGBA data) [crates/render/src/lib.rs:48-49]().

```mermaid
graph TD
    sub5["SpreadRef / Document"] -->|Document Model| sub1["designcraft-render"]
    sub1 -->|Rasterization Engine| sub2["vello_cpu::RenderContext"]
    sub2 -->|Pixmap Operations| sub3["Rendered Struct"]
    sub3 -->|Output Streams| sub4["PNG / JPEG / RGBA8 Pixels"]

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```
*Diagram 1: High-level rendering flow from document models to pixel rasters.*

Sources: `crates/render/src/lib.rs:1-116`

---

## 2. RenderOptions and View Configuration

What the renderer draws and how visual overlays or color modes are applied is controlled by [`RenderOptions`]() [crates/render/src/lib.rs:118-120](). This structure configures screen view attributes, export preferences, and editorial markup flags.

Key configuration fields in [`RenderOptions`]():
* `background`: Optional canvas background color as premultiplied RGBA8 [crates/render/src/lib.rs:121-122]().
* `paper`: Boolean flag controlling whether pages are filled with their paper color [crates/render/src/lib.rs:123-124]().
* `printing_only`: Skips non-printing items and layers for preview or export modes [crates/render/src/lib.rs:125-126]().
* `hidden`: List of item identifiers [`ItemId`]() to omit during live drag operations [crates/render/src/lib.rs:127-128]().
* `greek_below_px`: Threshold below which text is rendered as grey bounding bars ("greeking") [crates/render/src/lib.rs:129-130]().
* `highlight_missing_fonts`: Renders a pink highlight behind text set using uninstalled fonts [crates/render/src/lib.rs:133-134]().
* `highlight_hj`, `highlight_keeps`, `highlight_custom_tracking`: Composition quality debugging flags highlighting word-spacing limit violations or explicit tracking/kerning adjustments [crates/render/src/lib.rs:135-140]().
* `plate`: Separations preview plate selector [crates/render/src/lib.rs:148-151]().

Sources: `crates/render/src/lib.rs:118-163`

---

## 3. Display Quality and Performance Modes

To balance interactivity with visual fidelity, the renderer supports multiple display performance tiers, caching view states via [`CachedView`]() [crates/render/src/blendspace.rs:21-31](). [`CachedView`] stores references to the active document snapshot, color settings, view affine transforms, and render options, bounded by a memory limit (`MAX_BYTES`) of 64 MiB [crates/render/src/blendspace.rs:21-32]().

The `matches` function validates whether an existing cached image can be reused across frame updates by comparing document pointer identities and option states [crates/render/src/blendspace.rs:34-52]().

Sources: `crates/render/src/blendspace.rs:21-79`

---

## 4. Blend Space and CMYK Transparency

DesignCraft implements advanced professional printing color behavior via CMYK transparency simulation, separating rendering pipelines into RGB, CMYK, and Proof modes [crates/render/src/blendspace.rs:159-165]().

The function `uses_cmyk` evaluates whether a visible spread requires and can utilize the ink-channel pipeline [crates/render/src/blendspace.rs:167-169](). Separable PDF blend functions operate directly on ink complements, rendering C/M/Y complements into an RGB target and K into a secondary raster while maintaining isolated transparency groups and drop shadows [crates/render/src/blendspace.rs:1-8]().

```mermaid
graph TD
    sub1["Document Settings"] -->|BlendSpace::Cmyk| sub2["uses_cmyk"]
    sub2 -->|Pipeline::Cmyk| sub3["Two-Pass Renderer"]
    sub3 -->|Pass 1| sub4["CMY Complements in RGB"]
    sub3 -->|Pass 2| sub5["K-Plate Raster"]
    sub4 --> sub6["Ink Conversion & Paper Composite"]
    sub5 --> sub6
    sub2 -->|Fallback| sub7["Pipeline::Rgb / Proof"]

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```
*Diagram 2: CMYK transparency simulation pathway managed in `blendspace.rs`.*

Sources: `crates/render/src/blendspace.rs:1-184`

---

## 5. Separations Preview

The separations preview mode is driven by the `plate` field in [`RenderOptions`](), allowing users to inspect individual process plates [crates/render/src/lib.rs:148-151](). 
* `plate` values `0` through `3` isolate individual ink channels (Cyan, Magenta, Yellow, Black) rendered as grey ink coverage maps based on native CMYK values or color-managed conversions [crates/render/src/lib.rs:148-150]().
* A `plate` value of `4` activates the internal CMYK blend space visualization, displaying Cyan, Magenta, and Yellow coverage mapped to the Red, Green, and Blue channels respectively [crates/render/src/lib.rs:150-151]().

Sources: `crates/render/src/lib.rs:148-151`

---

## 6. Glyph Rendering and UI Helpers

The `designcraft-render::glyphs` module provides dedicated rasterization utilities for user interface panels, such as the Glyphs panel grid and font family pickers [crates/render/src/glyphs.rs:1-3]().

Key functions include:
* [`glyph_grid`](`crates/render/src/glyphs.rs`): Renders a slice of characters for a given font family and style into a paginated grid of square cells, scaling glyphs to the font's em square [crates/render/src/glyphs.rs:11-46]().
* [`text_line`](`crates/render/src/glyphs.rs`): Renders a single-line text string into a fixed-height pixmap to populate font preview dropdown menus [crates/render/src/glyphs.rs:48-80]().

Sources: `crates/render/src/glyphs.rs:1-80`

---

## 7. Golden Image and Regression Testing

To ensure precise visual parity across modifications to the layout engine and rasterizer, `designcraft-render` relies on automated golden image tests [crates/render/tests/golden/drop-shadow-text.png](). Snapshot test fixtures store expected PNG render outputs for complex effects such as drop shadows [crates/render/tests/golden/drop-shadow.png](), inner shadows [crates/render/tests/golden/inner-shadow.png](), outer glows [crates/render/tests/golden/outer-glow.png](), and feathering [crates/render/tests/golden/feather.png](). These tests catch regressions by comparing pixel-level diffs against established baseline assets.

Sources: `crates/render/tests/golden/drop-shadow-text.png`, `crates/render/tests/golden/feather.png`

---

# Page: Color Management

# Color Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/Cargo.toml](crates/color/Cargo.toml)
- [crates/color/src/ase.rs](crates/color/src/ase.rs)
- [crates/color/src/cms/icc.rs](crates/color/src/cms/icc.rs)
- [crates/color/src/cms/icc_out.rs](crates/color/src/cms/icc_out.rs)
- [crates/color/src/cms/mod.rs](crates/color/src/cms/mod.rs)
- [crates/color/src/cms/tests.rs](crates/color/src/cms/tests.rs)
- [crates/color/src/gradient.rs](crates/color/src/gradient.rs)
- [crates/color/src/lib.rs](crates/color/src/lib.rs)
- [crates/geom/Cargo.toml](crates/geom/Cargo.toml)
- [crates/geom/src/edit_path.rs](crates/geom/src/edit_path.rs)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/geom/src/path.rs](crates/geom/src/path.rs)
- [crates/geom/src/pathfinder.rs](crates/geom/src/pathfinder.rs)
- [crates/geom/src/qr.rs](crates/geom/src/qr.rs)
- [crates/images/src/colour.rs](crates/images/src/colour.rs)
- [crates/images/src/colour/tests.rs](crates/images/src/colour/tests.rs)
- [crates/images/src/psd.rs](crates/images/src/psd.rs)
- [crates/pdf/tests/gradient_color_spaces.rs](crates/pdf/tests/gradient_color_spaces.rs)
- [crates/render/tests/gradient_inks.rs](crates/render/tests/gradient_inks.rs)

</details>



## Purpose and Scope

The Color Management subsystem governs color fidelity, swatch definitions, gradient interpolations, Adobe Swatch Exchange (`.ase`) interchange, ICC profile-based color transformations, and prepress ink behaviors across DesignCraft. It is primarily implemented in the `designcraft-color` crate and integrated into raster rendering pipelines via `designcraft-images`. The subsystem ensures that authoring color models (RGB, CMYK, Gray) remain un-drifted during editing while providing precise transformations for screen preview, soft-proofing, gamut checking, and prepress PDF output.

---

## 1. Swatches and Color Representation

Colors are stored in their native authoring models to prevent round-trip drift during document editing. The core `Color` enum supports RGB, CMYK, and Gray spaces with component values normalized to the `0.0..=1.0` range [crates/color/src/lib.rs:21-28]().

```mermaid
graph TD
    subgraph ColorModels["Authoring Color Space"]
        A["Color::Rgb"] -->|to_rgb| D["Display RGB [f32; 3]"]
        B["Color::Cmyk"] -->|to_cmyk_managed| E["Working CMYK [f32; 4]"]
        C["Color::Gray"] -->|to_rgb| D
    end
    subgraph SwatchStorage["Swatch Registry"]
        F["Swatch"] -->|SwatchValue::Color| A
        F -->|SwatchValue::Gradient| G["Gradient"]
        F -->|SwatchValue::Paper| A
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Swatch and color representation mapping to authoring models.*

Sources: `[crates/color/src/lib.rs:21-34]()`, `[crates/color/src/swatch.rs:1-20]()`

Swatches wrap these colors or gradients into named document assets via `Swatch` and `SwatchValue`, distinguishing between process colors and spot colors using `ColorType` [crates/color/src/lib.rs:17](). Named swatches handle special entries such as `[Paper]` and `[Black]` [crates/color/src/ase.rs:182]().

Sources: `[crates/color/src/lib.rs:15-18]()`, `[crates/color/src/ase.rs:175-183]()`

---

## 2. Gradients and Stop Interpolation

Gradients are defined using `Gradient`, which encapsulates a `GradientKind` (`Linear`, `Radial`, or `Freeform`) and a vector of `GradientStop` elements [crates/color/src/gradient.rs:8-50](). Each stop contains an offset, a `Color`, an opacity, and a diamond `midpoint` (ranging from `0.13` to `0.87`, defaulting to `0.5`) [crates/color/src/gradient.rs:27-37]().

The `Gradient::sample` function evaluates color and opacity at any parameter `t` along the gradient span, accounting for non-linear midpoints by mapping through piecewise linear segments [crates/color/src/gradient.rs:67-90](). For renderers lacking native midpoint support, `Gradient::expanded_stops` generates explicit intermediate stops [crates/color/src/gradient.rs:91-105](). Furthermore, `Gradient::display_stops` inserts multi-step interpolation samples across non-homogeneous color spaces (e.g., mixing CMYK and RGB stops) to preserve ink blending behaviors [crates/color/src/gradient.rs:106-125]().

Sources: `[crates/color/src/gradient.rs:8-125]()`

---

## 3. ASE Import and Export

Interchange with Adobe applications is supported through Adobe Swatch Exchange (`.ase`) file parsing and serialization [crates/color/src/ase.rs:1-3](). 

The `ase::read` function processes big-endian binary streams prefixed with the `ASEF` signature [crates/color/src/ase.rs:64-68](). It skips group start and end markers, flattens hierarchies, and parses individual color blocks into `Swatch` items [crates/color/src/ase.rs:76-117](). Color components are validated for finiteness, converted to internal `Color` variants, and marked as `ColorType::Spot` or `ColorType::Process` based on block metadata [crates/color/src/ase.rs:93-117](). Conversely, `ase::write` constructs valid binary ASEF payloads from slice collections of swatches [crates/color/src/ase.rs:123-159]().

```mermaid
graph TD
    subgraph ASEPipeline["ASE Interchange Pipeline"]
        A["Raw .ase Bytes"] -->|ase::read| B["ASEF Header Check"]
        B -->|Flatten Blocks| C["Parse Color Model (CMYK/RGB/Lab/Gray)"]
        C -->|Validate finiteness| D["Construct Swatch Vector"]
        E["Swatch Slice"] -->|ase::write| F["Serialize Big-Endian Blocks"]
        F -->|Emit Bytes| G["Output .ase Stream"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: ASE import and export data flow.*

Sources: `[crates/color/src/ase.rs:1-159]()`

---

## 4. ICC / CMS Pipeline

Color management operates via process-wide or local `Cms` instances initialized from `ColorSettings` [crates/color/src/cms/mod.rs:10-143](). Built-in profiles include sRGB, Adobe RGB (1998), Display P3, ProPhoto RGB, and the default prepress CMYK space Coated FOGRA39 (`COATED_FOGRA39`), alongside a parametric press model (`GENERIC_CMYK`) and an uncalibrated fallback (`DEVICE_CMYK`) [crates/color/src/cms/mod.rs:30-40]().

```mermaid
graph TD
    subgraph CodeEntitySpace["CMS Subsystem Architecture"]
        CS["ColorSettings"] -->|Cms::new| CMS["Cms struct"]
        CMS -->|rgb_space| IP_RGB["IccProfile (RGB Working Space)"]
        CMS -->|cmyk_space| IP_CMYK["IccProfile (CMYK Working Space)"]
        IP_RGB -->|craft_cms::Transform| XF1["Display / Lab Transforms"]
        IP_CMYK -->|craft_cms::Transform| XF2["Separation / Proof Transforms"]
        C["Color struct"] -->|to_rgb| CMS
        C -->|to_cmyk_managed| CMS
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Natural language to code entity bridge for the CMS pipeline.*

Sources: `[crates/color/src/cms/mod.rs:125-187]`, `[crates/color/src/cms/icc.rs:28-36]()`

The `IccProfile` struct wraps parsed `craft_cms::Profile` instances, lazily caching conversion transforms for all four rendering intents (`Intent::Perceptual`, `Intent::RelativeColorimetric`, `Intent::Saturation`, `Intent::AbsoluteColorimetric`) with or without black-point compensation (BPC) [crates/color/src/cms/icc.rs:11-46](). Gamut checking leverages $\Delta E_{2000}$ distance calculations against working spaces to flag unprintable colors [crates/color/src/cms/mod.rs:26-43]().

Sources: `[crates/color/src/cms/mod.rs:30-94]`, `[crates/color/src/cms/icc.rs:11-148]()`

---

## 5. Ink Manager and Rich Black

Prepress ink handling relies on the CMYK working space pipeline to manage total ink limits (e.g., 330% for Coated FOGRA39) and Gray Component Replacement (GCR) [crates/color/src/cms/tests.rs:94-105](). When converting RGB or Lab neutrals to CMYK via `Cms::srgb_to_cmyk`, the separation engine routes excess density through the black ($K$) plate while keeping color spreads balanced [crates/color/src/cms/tests.rs:130-135](). Rich black generation parameters ensure that deep black fills incorporate secondary cyan, magenta, and yellow ink values without exceeding press saturation thresholds [crates/color/src/cms/tests.rs:100-103]().

Sources: `[crates/color/src/cms/tests.rs:94-135]()`

---

## 6. Placed Raster CMS Integration

Placed raster images (JPEG, PNG, TIFF, WebP, PSD/PSB) pass through an image color management pipeline implemented in `designcraft-images` (`crates/images/src/colour.rs`) [crates/images/src/colour.rs:1-10]().

```mermaid
graph TD
    subgraph RasterPipeline["Raster Color Management Pipeline"]
        R["Pixels Enum (Rgb, Gray, Cmyk)"] -->|to_display_rgba| CheckEmb["Check Embedded ICC Profile"]
        CheckEmb -->|Valid Profile Found| Tr1["Transform via craft_cms cached"]
        CheckEmb -->|No Profile / CMYK| Tr2["Transform via DisplayColour working_cmyk"]
        Tr1 --> Out["Display-ready RgbaImage"]
        Tr2 --> Out
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 4: Code entity bridge for raster image color management.*

Sources: `[crates/images/src/colour.rs:28-88]`, `[crates/images/src/psd.rs:84-180]()`

The `DisplayColour` struct holds working CMYK profiles and `TransformOptions` configured from active document settings [crates/images/src/colour.rs:39-60](). The `to_display_rgba` function inspects embedded ICC byte chunks; if valid, it applies a cached color transform via `craft_cms` [crates/images/src/colour.rs:64-122](). Otherwise, CMYK rasters are converted using the active working CMYK space, while unprofiled RGB rasters bypass conversion or map directly to display sRGB [crates/images/src/colour.rs:64-88]().

Sources: `[crates/images/src/colour.rs:1-122]`, `[crates/images/src/psd.rs:84-180]()`

---

# Page: Image and Graphic Import

# Image and Graphic Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/Cargo.toml](crates/color/Cargo.toml)
- [crates/color/src/cms/icc.rs](crates/color/src/cms/icc.rs)
- [crates/color/src/cms/icc_out.rs](crates/color/src/cms/icc_out.rs)
- [crates/color/src/cms/mod.rs](crates/color/src/cms/mod.rs)
- [crates/color/src/cms/tests.rs](crates/color/src/cms/tests.rs)
- [crates/engine/src/file_access.rs](crates/engine/src/file_access.rs)
- [crates/engine/src/tests_file_guard.rs](crates/engine/src/tests_file_guard.rs)
- [crates/fonts/src/testing.rs](crates/fonts/src/testing.rs)
- [crates/fonts/src/tests_docfonts.rs](crates/fonts/src/tests_docfonts.rs)
- [crates/images/Cargo.toml](crates/images/Cargo.toml)
- [crates/images/src/colour.rs](crates/images/src/colour.rs)
- [crates/images/src/colour/tests.rs](crates/images/src/colour/tests.rs)
- [crates/images/src/eps.rs](crates/images/src/eps.rs)
- [crates/images/src/lib.rs](crates/images/src/lib.rs)
- [crates/images/src/psd.rs](crates/images/src/psd.rs)
- [crates/render/src/pdf_bounds.rs](crates/render/src/pdf_bounds.rs)

</details>



## Purpose and Scope

The `designcraft-images` crate (`crates/images/`) manages placed graphics within DesignDesign. It provides format sniffing, size extraction, raster decoding, specialized handling for Photoshop (PSD/PSB) and PostScript (EPS) files, SVG parsing/rasterization via `usvg`/`resvg`, and non-rasterized boundary calculations for placed PDF pages [crates/images/src/lib.rs:1-18](). 

---

## Format Sniffing and Raster Decoding

Graphics are ingested and categorized through format detection helpers that inspect file header magic bytes (`%PDF`, `8BPS`, EPS markers, or XML/SVG declarations) before routing them to the appropriate decoder.

* **Raster Formats:** PNG, JPEG, GIF, WebP, TIFF, and BMP are decoded via the `image` crate, backed by high-performance decoders like `zune-jpeg` [crates/images/Cargo.toml:14-20]().
* **Vector Formats:** SVGs are parsed using `usvg` with integrated bundled fonts and document font scopes, and rasterized via `resvg` for screen views while maintaining full vector definitions for PDF export [crates/images/src/lib.rs:1-4]().
* **MIME Resolution:** The `mime` function evaluates magic bytes to assign appropriate standard MIME types [crates/images/src/lib.rs:39-61]().

```mermaid
graph TD
    Bytes["Input Bytes &[u8]"] --> Sniff{{"Format Sniffer"}}
    Sniff -->|"%PDF"| PDF["Application/PDF"]
    Sniff -->| "8BPS"| PSD["Image/Vnd.Adobe.Photoshop"]
    Sniff -->|"%!PS-Adobe / EPSF"| EPS["Application/Postscript"]
    Sniff -->|"<svg>"| SVG["Image/Svg+xml"]
    Sniff -->|"Magic Bytes"| ImageCrate["image::guess_format()"]
    ImageCrate --> PNG["PNG / JPEG / WebP / TIFF / BMP"]

    style Bytes fill:none,stroke:#000,stroke-width:2px
    style Sniff fill:none,stroke:#000,stroke-width:2px
```

Sources: `crates/images/src/lib.rs:22-61`, `crates/images/Cargo.toml:14-20`

---

## EPS and Photoshop (PSD/PSB) Handling

### PostScript (EPS) Support
Because DesignCraft does not embed a full PostScript interpreter, placed EPS files are handled via proxies [crates/images/src/eps.rs:1-4](). 
* **Bounding Boxes:** `bounding_box` scans DSC comments (such as `%%HiResBoundingBox:` and `%%BoundingBox:`, including trailer lookups) to establish precise dimensions in points [crates/images/src/eps.rs:27-62]().
* **Proxies:** `eps_proxy` checks for an embedded TIFF preview. If absent, it renders vector-like stand-ins (such as QR-code rectangles) or falls back to a styled placeholder box [crates/images/src/eps.rs:134-144]().

### Photoshop (PSD/PSB) Decoding
Photoshop documents and large document formats (.psb) are decoded using the merged composite image data section specified in the PSD header [crates/images/src/psd.rs:1-4]().
* **Color Modes:** Supports Bitmap, Grayscale, Indexed, RGB, CMYK, and Lab color spaces [crates/images/src/psd.rs:43-51]().
* **Composite Extraction:** `decode` parses channels, un-mattes transparent composites against white backgrounds when necessary, and converts device-specific values (such as inverted CMYK or Lab) into straight RGBA8 pixels for display [crates/images/src/psd.rs:84-125]().

```mermaid
graph TD
    PSDBytes["PSD / PSB Bytes"] --> ParseHeader["psd::decode() Header Parser"]
    ParseHeader --> ModeCheck{{"Color Mode"}}
    ModeCheck -->|RGB| RGBConv["Direct RGBA Mapping"]
    ModeCheck -->|CMYK| CMYKConv["Invert & Convert Inks"]
    ModeCheck -->|Lab| LabConv["lab_to_srgb() Conversion"]
    ModeCheck -->|Indexed| PaletteMap["Palette Lookup Table"]
    
    RGBConv --> FinalRGBA["image::RgbaImage Output"]
    CMYKConv --> FinalRGBA
    LabConv --> FinalRGBA
    PaletteMap --> FinalRGBA

    style PSDBytes fill:none,stroke:#000,stroke-width:2px
    style ParseHeader fill:none,stroke:#000,stroke-width:2px
```

Sources: `crates/images/src/eps.rs:1-62`, `crates/images/src/eps.rs:134-144`, `crates/images/src/psd.rs:1-125`

---

## Placed PDF Content Bounds

To efficiently measure a placed PDF page without rasterizing its contents, DesignCraft interprets the PDF's drawing operations using `craft_pdf` [crates/render/src/pdf_bounds.rs:1-4]().

* **Non-Rasterizing Measurement:** The `page_content_bounds` function opens the PDF slice, inspects the target page dimensions, and runs an interpreter pass using a custom `Bounds` device [crates/render/src/pdf_bounds.rs:14-32]().
* **Clip and Path Accumulation:** The `Bounds` struct implements the `Device` trait, accumulating the bounding boxes of paths, glyphs, and images while respecting active clip paths and transparency groups [crates/render/src/pdf_bounds.rs:35-85]().

```mermaid
graph TD
    PDFInput["PDF Slice Bytes"] --> OpenPDF["craft_pdf::open_slice()"]
    OpenPDF --> GetPage["Get Page & Dimensions"]
    GetPage --> InitInterp["InterpreterCache & Context"]
    InitInterp --> RunBounds["interpret_page(p, &mut ctx, &mut dev)"]
    RunBounds --> DevDevice["struct Bounds : Device"]
    DevDevice --> Accumulate["Accumulate Clipped Path/Glyph/Image Bounding Boxes"]
    Accumulate --> CalcFrac["Return Normalized [x0, y0, x1, y1] Fractions"]

    style PDFInput fill:none,stroke:#000,stroke-width:2px
    style RunBounds fill:none,stroke:#000,stroke-width:2px
    style DevDevice fill:none,stroke:#000,stroke-width:2px
```

Sources: `crates/render/src/pdf_bounds.rs:1-85`

---

## Color Conversion and CMS Integration

Imported images that require color transformation rely on the color management subsystem (`designcraft-color` and `craft-cms`) [crates/images/Cargo.toml:12-18]().
* **Working Spaces:** Profiles like sRGB, Adobe RGB (1998), Display P3, ProPhoto RGB, and the default CMYK working space (`COATED_FOGRA39`) are integrated via `IccProfile` [crates/color/src/cms/mod.rs:30-41]().
* **Rendering Intents:** Conversions support Perceptual, Relative Colorimetric, Saturation, and Absolute Colorimetric intents with optional black-point compensation (BPC) [crates/color/src/cms/mod.rs:48-54]().

Sources: `crates/images/Cargo.toml:12-18`, `crates/color/src/cms/mod.rs:30-54`, `crates/color/src/cms/icc.rs:28-37`

---

# Page: Import, Export and Interchange

# Import, Export and Interchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/engine/src/cmd/export.rs](crates/engine/src/cmd/export.rs)
- [crates/engine/src/tests_idml.rs](crates/engine/src/tests_idml.rs)
- [crates/epub/src/lib.rs](crates/epub/src/lib.rs)
- [crates/epub/tests/export_tag_styles.rs](crates/epub/tests/export_tag_styles.rs)
- [crates/idml/src/export.rs](crates/idml/src/export.rs)
- [crates/idml/src/import.rs](crates/idml/src/import.rs)
- [crates/idml/src/names.rs](crates/idml/src/names.rs)
- [crates/idml/src/tests.rs](crates/idml/src/tests.rs)

</details>



DesignCraft provides robust interchange and publishing pipelines that support round-trip file compatibility with Adobe InDesign via IDML packages [crates/idml/src/import.rs:44-51](), layout output as professional PDFs [crates/engine/src/cmd/export.rs:12-14](), reflowable and fixed-layout EPUBs, HTML documents, PowerPoint presentations [crates/engine/src/cmd/export.rs:15-31](), and rich text imports from external office formats. 

The interchange architecture centers around pure data structures in `designcraft-doc` [crates/doc/src/lib.rs:1-5]() serialized into domain-specific serialization modules and crates (`designcraft-idml`, `designcraft-pdf`, `designcraft-epub`, and `textimport`).

Spread and Document Interchange Architecture
```mermaid
graph TD
    A["InDesign IDML Package"] --> B["designcraft-idml::import_idml()"]
    B --> C["designcraft-doc::Document"]
    C --> D["designcraft-idml::export_idml()"]
    C --> E["designcraft-pdf::export_pdf()"]
    C --> F["designcraft-epub::export_epub()"]
    C --> G["designcraft-engine::export_pptx()"]
    
    subgraph "Natural Language Space"
        H["IDML Package Import & Export"]
        I["Publishing & Digital Output"]
    end
    
    subgraph "Code Entity Space"
        B
        D
        E
        F
        G
        C
    end
```
Sources: `crates/idml/src/import.rs:44-51]`, `crates/idml/src/export.rs:44-46]`, `crates/engine/src/cmd/export.rs:10-36]`

---

## 7.1 IDML Interchange

The IDML subsystem manages package unpacking, safety bounds checking [crates/idml/src/import.rs:143-147](), XML parsing of `designmap.xml` [crates/idml/src/import.rs:81-85](), mapping of spreads, master spreads, stories, typography styles, color swatches [crates/idml/src/import.rs:61-127](), and name table translation [crates/idml/src/names.rs:1-8](). Round-trip fidelity is verified through comprehensive test suites such as `magazine_round_trips_through_idml` [crates/engine/src/tests_idml.rs:25-92]().

For deep technical details on package safety limits, part mappings, and test fixtures, see [IDML Interchange](#7.1).

Sources: `crates/idml/src/import.rs:44-147]`, `crates/idml/src/names.rs:1-8]`, `crates/engine/src/tests_idml.rs:25-92]`

---

## 7.2 PDF Export and Printing

PDF generation is driven by command specifications like `file.exportPdf` [crates/engine/src/cmd/export.rs:12-14]() and `file.printBooklet` [crates/engine/src/cmd/export.rs:23-25](). It handles color spaces, transparency flattening, vector font subsetting, bleed and crop marks, and booklet imposition.

For complete documentation on PDF/X-4 compliance, sheet geometries, and print commands, see [PDF Export and Printing](#7.2).

Sources: `crates/engine/src/cmd/export.rs:10-57]`, `crates/pdf/`

---

## 7.3 EPUB, HTML and PPTX Export

Digital publishing targets include reflowable and fixed-layout EPUB 3 generation [crates/epub/src/lib.rs:1-8](), self-contained HTML exports with inline styles [crates/engine/src/cmd/export.rs:26-28](), and PowerPoint (`PPTX`) presentation generation mapping document pages to editable slides, shapes, and tables [crates/engine/src/cmd/export.rs:29-31]().

For details on reading order resolution, CSS tag mapping [crates/epub/tests/export_tag_styles.rs:1-148](), and export options, see [EPUB, HTML and PPTX Export](#7.3).

Sources: `crates/epub/src/lib.rs:1-8]`, `crates/engine/src/cmd/export.rs:15-34]`, `crates/epub/tests/export_tag_styles.rs:1-148]`

---

## 7.4 Text Import (DOCX, RTF, XLSX, Tagged)

The `textimport` crate provides parsers for external document formats including Microsoft Word (`DOCX`), Rich Text Format (`RTF`), spreadsheets (`XLSX`), and Adobe Tagged Text. It handles hierarchical numbering, XML/DTD schema handling, and text stream conversion into native story structures.

For specifics on parser implementations and native document format mappings, see [Text Import (DOCX, RTF, XLSX, Tagged)](#7.4).

Sources: `crates/engine/src/cmd/export.rs:32-34]`, `crates/doc/src/lib.rs:1-40]`

---

# Page: IDML Interchange

# IDML Interchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/engine/src/tests_idml.rs](crates/engine/src/tests_idml.rs)
- [crates/idml/src/export.rs](crates/idml/src/export.rs)
- [crates/idml/src/import.rs](crates/idml/src/import.rs)
- [crates/idml/src/lib.rs](crates/idml/src/lib.rs)
- [crates/idml/src/names.rs](crates/idml/src/names.rs)
- [crates/idml/src/tests.rs](crates/idml/src/tests.rs)
- [crates/idml/src/tests/object_styles.rs](crates/idml/src/tests/object_styles.rs)

</details>



Purpose and scope: This section covers the InDesign Markup Language (IDML) interchange subsystem located in `crates/idml/`, providing clean-room round-trip import and export capabilities between DesignCraft documents (`Document`) and IDML ZIP packages. It handles packaging constraints, `designmap.xml` parsing, structural mappings for spreads, stories, and styles, name translation tables, and robust validation fixtures.

Sources: `crates/idml/src/lib.rs:1-47`(), `crates/idml/src/import.rs:1-51`()

## IDML Import and Export Pipeline

The IDML module exposes high-level entry points for conversion. [`import_idml`](../../crates/idml/src/import.rs:44-46)() consumes raw ZIP archive bytes and produces a fully resolved `Document`. For custom asset resolvers, [`import_idml_with`](../../crates/idml/src/import.rs:49-51)() accepts a link reader callback. Symmetrically, [`export_idml`](../../crates/idml/src/export.rs:44-46)() serializes a `Document` into an IDML ZIP byte vector.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawIDMLPackageZip"] --> B["UncompressedMimetypeCheck"]
        B --> C["DesignmapRootParsing"]
        C --> D["PartExtractionAndResolution"]
        D --> E["ResolvedDesignCraftDocument"]
    end
    subgraph "CodeEntitySpace"
        A --> F["crates/idml/src/import.rs:import_idml"]
        F --> G["crates/idml/src/import.rs:import_idml_report_with_previews"]
        G --> H["crates/idml/src/import.rs:Importer::run"]
        H --> I["crates/doc/src/lib.rs:Document"]
    end
```

Sources: `crates/idml/src/import.rs:44-127`(), `crates/idml/src/export.rs:44-53`()

## Package ZIP Safety Limits

To protect the headless engine and UI against malicious or malformed archives (zip bombs or excessive memory exhaustion), import routines enforce strict safety bounds when reading package parts.

- `MAX_ENTRIES` (100,000 entries): Limits the maximum number of files processed within the ZIP archive [../../crates/idml/src/import.rs:143-143]().
- `MAX_PART_BYTES` (512 MiB): Restricts the maximum expanded byte size of any single package part [../../crates/idml/src/import.rs:144-145]().
- `MAX_TOTAL_BYTES` (2 GiB): Bounds the cumulative uncompressed size across all parts read from a single package [../../crates/idml/src/import.rs:146-147]().

Sources: `crates/idml/src/import.rs:142-147`()

## Designmap and Packaging Structure

An IDML package consists of an uncompressed `mimetype` file declaring `application/vnd.adobe.indesign-idml-package`, followed by `designmap.xml` [../../crates/idml/src/lib.rs:4-7](). 

The `Importer` parses `designmap.xml` [../../crates/idml/src/import.rs:81-85]() and flattens package inclusions denoted by `idPkg:*` tags (such as `idPkg:Graphic`, `idPkg:Styles`, `idPkg:Preferences`, `idPkg:MasterSpread`, `idPkg:Spread`, and `idPkg:Story`) [../../crates/idml/src/import.rs:87-101](). Missing non-critical linked parts generate warnings in `Imported::warnings` rather than failing outright [../../crates/idml/src/import.rs:53-60]().

Sources: `crates/idml/src/import.rs:75-108`(), `crates/idml/src/lib.rs:4-7`()

## Spreads, Stories, Styles, and Name Tables

IDML and DesignCraft diverge in coordinate origins and style identifiers. Spreads are mapped between IDML spine/center coordinates and DesignCraft's top-left spread space via transform matrices and page bounding boxes [../../crates/idml/src/lib.rs:9-15]().

Style names and identifiers are normalized using name tables in `crates/idml/src/names.rs`. Special characters (`%`, `:`) are percent-escaped/unescaped (`escape_id`, `unescape_id`) [../../crates/idml/src/names.rs:122-127](), and built-in styles (e.g., `[No Paragraph Style]`, `[None]`) are mapped to their corresponding IDML representation (`$ID/[No paragraph style]`, `$ID/[None]`) [../../crates/idml/src/names.rs:139-146]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        J["IDMLStyleOrResourceName"] --> K["PercentEscapingAndBuiltinLookup"]
        K --> L["DesignCraftStyleModel"]
    end
    subgraph "CodeEntitySpace"
        J --> M["crates/idml/src/names.rs:style_name_in"]
        M --> N["crates/idml/src/names.rs:escape_id"]
        N --> O["crates/doc/src/styles.rs"]
    end
```

Sources: `crates/idml/src/lib.rs:9-25`(), `crates/idml/src/names.rs:1-161`()

## Test Fixtures and Round-Trip Verification

Interchange correctness is enforced via comprehensive test suites. `crates/idml/src/tests.rs` implements synthetic ZIP builders and miniature document parsing tests [../../crates/idml/src/tests.rs:21-32](). Integration regression tests in `crates/engine/src/tests_idml.rs` execute round-trips over complex sample documents (such as sample magazines), asserting invariant preservation across page counts, story text ordering, character/paragraph formats, frame geometry, and embedded assets [../../crates/idml/src/tests_idml.rs:26-92]().

Sources: `crates/idml/src/tests.rs:1-32`(), `crates/engine/src/tests_idml.rs:26-92`()

---

# Page: PDF Export and Printing

# PDF Export and Printing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/designcraft-web/Cargo.toml](apps/designcraft-web/Cargo.toml)
- [apps/designcraft-web/src/browser_policy.rs](apps/designcraft-web/src/browser_policy.rs)
- [apps/designcraft-web/src/graphics.rs](apps/designcraft-web/src/graphics.rs)
- [apps/designcraft-web/src/main.rs](apps/designcraft-web/src/main.rs)
- [crates/doc/src/item.rs](crates/doc/src/item.rs)
- [crates/engine/src/cmd/print.rs](crates/engine/src/cmd/print.rs)
- [crates/engine/src/cmd/transitions.rs](crates/engine/src/cmd/transitions.rs)
- [crates/engine/tests/browser_print.rs](crates/engine/tests/browser_print.rs)
- [crates/pdf/Cargo.toml](crates/pdf/Cargo.toml)
- [crates/pdf/src/export.rs](crates/pdf/src/export.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/marks.rs](crates/pdf/src/marks.rs)
- [crates/pdf/src/pdfx.rs](crates/pdf/src/pdfx.rs)
- [crates/pdf/src/rtl_tests.rs](crates/pdf/src/rtl_tests.rs)
- [crates/pdf/src/tests.rs](crates/pdf/src/tests.rs)
- [crates/pdf/src/text.rs](crates/pdf/src/text.rs)
- [crates/pdf/src/transitions.rs](crates/pdf/src/transitions.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/text.rs](crates/render/src/text.rs)

</details>



The `designcraft-pdf` crate provides high-fidelity print and document export capabilities for DesignCraft, translating internal document models (`designcraft_doc::Document`) and composition structures (`designcraft_compose::Cache`) into standard-compliant PDF files. It utilizes the `craft-pdf` backend crate (wrapping `krilla`) for low-level PDF serialization, supporting professional prepress features including vector text with embedded font subsets, device CMYK and spot color separations, bleed, printer's marks, PDF/X-4, and PDF/A-2b compliance.

Sources: `crates/pdf/src/lib.rs:1-30]`, `crates/pdf/src/export.rs:1-29]()`

---

## 1. Export Architecture and Data Flow

The primary entry point for document export is `export_pdf` and its companion `export_pdf_with_report`, which return raw bytes or an `ExportReport` containing non-fatal warnings [crates/pdf/src/export.rs:27-135](). The exporter walks document spreads and items, mirroring the screen renderer's traversal strategy (`designcraft-render`) [crates/pdf/src/export.rs:1]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Doc["Document Model"]
        Cache["Composition Cache"]
        Opts["PDF Options"]
    end

    subgraph "Code Entity Space"
        EP["export_pdf()crates/pdf/src/export.rs"] --> EWR["export_pdf_with_report_inner()crates/pdf/src/export.rs"]
        EWR --> Sh["sheets()crates/pdf/src/export.rs"]
        Sh --> SheetStruct["SheetStructcrates/pdf/src/export.rs"]
        EWR --> W["krilla::Writer"]
        W --> Exp["Exporter structcrates/pdf/src/export.rs"]
        Exp --> Out["Vec<u8> PDF bytes"]
    end

    Doc --> EP
    Cache --> EP
    Opts --> EP

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Doc,Cache,Opts,EP,EWR,Sh,SheetStruct,W,Exp,Out default;
```

Sources: `crates/pdf/src/export.rs:27-161]`, `crates/pdf/src/lib.rs:40-43]()`

---

## 2. Sheets, Bleed, and Printer's Marks

Output pages are structured into `Sheet` units that encapsulate trim boxes, bleed boxes, media boxes, and label identifiers [crates/pdf/src/export.rs:31-39](). 

The layout engine calculates sheet dimensions through `sheets()`, adjusting for document bleed settings (`DocSettings::bleed`) and printer's marks [crates/pdf/src/export.rs:80-125](). When `Marks` are enabled, the media box is expanded beyond the bleed box to accommodate crop marks, bleed marks, and page-information slug areas rendered in the `[Registration]` color space (`/Separation /All`) [crates/pdf/src/export.rs:116-121](), [crates/pdf/src/tests.rs:130-146]().

| Box Type | Description | Code Mapping |
| :--- | :--- | :--- |
| `TrimBox` | The exact boundary of the finished page | `Sheet::trim` [crates/pdf/src/export.rs:34]() |
| `BleedBox` | Page boundary plus document bleed | `Sheet::bleed` [crates/pdf/src/export.rs:35]() |
| `MediaBox` | Physical sheet size including printer's marks | `Sheet::media` [crates/pdf/src/export.rs:36]() |

Sources: `crates/pdf/src/export.rs:31-130]`, `crates/pdf/src/lib.rs:69-95]()`

---

## 3. Vector Text, Shaping, and Font Subsetting

Text rendering in `designcraft-pdf` preserves vector fidelity and searchability by emitting real text rather than rasterized outlines. Handled primarily in `crates/pdf/src/text.rs()`, composed glyph runs are broken down into styled runs and serialized with embedded font subsets and `ToUnicode` mapping [crates/pdf/src/text.rs:1-14]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Composed["Composed Story & Glyphs"]
    end

    subgraph "Code Entity Space"
        FT["FrameTextcrates/pdf/src/text.rs"] --> Run["run_end()crates/pdf/src/text.rs"]
        Run --> SameRun["same_run()crates/pdf/src/text.rs"]
        SameRun --> Split["split_clusters()crates/pdf/src/text.rs"]
        Split --> Clust["cluster_chars()crates/pdf/src/text.rs"]
        Clust --> KrillaGlyph["krilla::text::KrillaGlyph"]
    end

    Composed --> FT

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Composed,FT,Run,SameRun,Split,Clust,KrillaGlyph default;
```

Glyphs are grouped into contiguous runs using `same_run()` when sharing face, style, and scale attributes [crates/pdf/src/text.rs:71-80](). Complex scripts and clusters (such as pointed Hebrew or Arabic) are validated via `split_clusters()` and `cluster_chars()` to ensure correct reading order and character mapping in PDF viewers [crates/pdf/src/text.rs:96-150]().

Sources: `crates/pdf/src/text.rs:1-151]`, `crates/pdf/src/rtl_tests.rs:1-137]()`

---

## 4. PDF Standards: PDF/X-4 and PDF/A

The PDF exporter supports multiple output compliance profiles through the `Standard` enum [crates/pdf/src/lib.rs:44-67]():
- `Standard::None`: Standard PDF 1.7 output.
- `Standard::PdfX4`: PDF/X-4 conformance (PDF 1.6, trim/bleed boxes, output intents, and XMP identifiers) [crates/pdf/src/lib.rs:50-51](), [crates/pdf/src/pdfx.rs:1-137]().
- `Standard::PdfA2b`: PDF/A-2b archival compliance validated via `krilla` [crates/pdf/src/lib.rs:52-53](), [crates/pdf/src/export.rs:140-144]().

When exporting with `Standard::PdfX4`, `make_pdfx4()` appends an incremental update to the serialized PDF stream, embedding the working CMYK ICC profile (`output_intent`), adding `/OutputIntents` catalog entries, and inserting required XMP metadata fields (`pdfxid:GTS_PDFXVersion`) [crates/pdf/src/pdfx.rs:30-137](). Additionally, transparency groups defaulting to DeviceRGB blending spaces are rewritten in-place to DeviceCMYK to comply with printing prepress rules [crates/pdf/src/pdfx.rs:139-146]().

Sources: `crates/pdf/src/lib.rs:44-67]`, `crates/pdf/src/pdfx.rs:1-146]`, `crates/pdf/src/export.rs:140-146]()`

---

## 5. Booklets, Merge, and Page Transitions

In addition to standard page exports, `designcraft-pdf` provides utility modules for document imposition and interchange:
- **Booklets**: `export_booklet()` and `booklet_pairs()` compute signatures and page pairings for saddle-stitch or perfect-bound booklet printing [crates/pdf/src/lib.rs:40]().
- **Merging**: `merge_pdfs()` combines multiple PDF byte streams into a unified document.
- **Transitions**: `add_transitions()`, `add_blend_space()`, and `add_catalog_entries()` inject interactive presentation transitions, custom blend spaces, and catalog dictionaries [crates/pdf/src/lib.rs:41-42](), [crates/pdf/src/transitions.rs:1]() (see `crates/pdf/src/transitions.rs`).

Sources: `crates/pdf/src/lib.rs:37-43]`, `crates/pdf/src/transitions.rs:1()`

---

## 6. Print Commands and Spooler Integration

Printing functionality is exposed through the engine command system (`file.print` and `file.printers`) defined in `crates/engine/src/cmd/print.rs` [crates/engine/src/cmd/print.rs:12-25](). 

The `file.print` command compiles document pages using `export_pdf` (with appropriate PDF boxes via `with_pdf_boxes`), builds platform-specific spool commands through the `craft-print` crate (supporting CUPS on Unix and PowerShell / Windows spool APIs), and submits the job to the system print queue [crates/engine/src/cmd/print.rs:34-69](). A `dryRun` parameter allows verification of export bytes and CLI spool commands without physical submission [crates/engine/src/cmd/print.rs:20-67]().

Sources: `crates/engine/src/cmd/print.rs:1-123]`

---

# Page: EPUB, HTML and PPTX Export

# EPUB, HTML and PPTX Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/export.rs](crates/engine/src/cmd/export.rs)
- [crates/engine/tests/export_page_input.rs](crates/engine/tests/export_page_input.rs)
- [crates/epub/src/lib.rs](crates/epub/src/lib.rs)
- [crates/epub/tests/export_tag_styles.rs](crates/epub/tests/export_tag_styles.rs)
- [crates/epub/tests/grouped_reading_order.rs](crates/epub/tests/grouped_reading_order.rs)
- [crates/pptx/Cargo.toml](crates/pptx/Cargo.toml)
- [crates/pptx/src/fonts.rs](crates/pptx/src/fonts.rs)
- [crates/pptx/src/lib.rs](crates/pptx/src/lib.rs)
- [crates/pptx/src/tests.rs](crates/pptx/src/tests.rs)

</details>



This page details the implementation of reflowable and fixed-layout EPUB 3 generation, self-contained HTML export, PowerPoint (`PPTX`) export, and the underlying command surface exposed by `designcraft-engine`. These export routines transform the internal document model (`designcraft-doc`) and composition engine outputs into standard interchange and publishing formats.

---

## 1. EPUB 3 and HTML Generation Architecture (`designcraft-epub`)

The `designcraft-epub` crate handles the conversion of document stories, layout items, and typographic styles into valid XHTML 5, EPUB 3 package structures (`content.opf`, `toc.xhtml`), and unified CSS stylesheets. 

### Options and Metadata
Export configuration is encapsulated in `EpubOptions` and `HtmlOptions`, which specify publication metadata (title, author, language, stable `urn:uuid` identifiers) and embedded asset scopes [crates/epub/src/lib.rs:23-41](). If an identifier is omitted, a stable version-5-style UUID is derived from the book title and document creation timestamp to ensure determinism across exports [crates/epub/src/lib.rs:147-155]().

### Tag Styles and CSS Mapping
Paragraph styles and character styles map to CSS selectors using either default slugified class names (`p.<slug>`, `span.<slug>`) or custom markup mapped via `ExportTag` specifications [crates/epub/tests/export_tag_styles.rs:40-44](). The exporter computes relative font sizing (`em`), weights via `css_weight_style`, and text alignment properties [crates/epub/src/lib.rs:88-109](), [crates/epub/tests/export_tag_styles.rs:85-89]().

### Reading Order Determination
Stories and graphic assets are ordered into an export reading sequence using spatial sorting (page order, then top-to-bottom, left-to-right of their primary frame) [crates/epub/src/lib.rs:3-6]() and explicit `Article` structural groupings [crates/epub/tests/grouped_reading_order.rs:138-148](). Nested groups, item rotations, and threaded text frames are flattened and resolved before sequence emission [crates/epub/tests/grouped_reading_order.rs:82-136]().

```mermaid
graph TD
    DocumentModel["designcraft_doc::Document"] --> ReadingOrder["designcraft_epub::reading_order"]
    ReadingOrder --> Blocks["Vec<Block::Story | Block::Image>"]
    Blocks --> XhtmlGen["XHTML & CSS Generator"]
    XhtmlGen --> EpubZip["EPUB 3 Package (.zip)"]
    XhtmlGen --> HtmlOutput["Self-contained HTML"]
    
    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
```
*Sources: `crates/epub/src/lib.rs:1-6`, `crates/epub/tests/grouped_reading_order.rs:126-136`*

---

## 2. PowerPoint Export (`designcraft-pptx`)

The `designcraft-pptx` crate converts document pages into native, editable Microsoft PowerPoint presentations. Every page maps to a presentation slide containing native vector shapes, pictures, tables, and text boxes [crates/pptx/src/lib.rs:1-5]().

### Geometric Mapping and Line Breaks
Vector frames map to PowerPoint preset shapes (rectangles, ellipses) or custom geometry paths along with their fills, strokes, and opacity attributes [crates/pptx/src/tests.rs:101-124](). Text frames support two primary line break strategies via `LineBreaks`:
1. `LineBreaks::Keep`: Preserves DesignCraft's precise composition (line breaks, tracking, justified word spacing, and percentage leading). Each composed line terminates in an explicit line break `<a:br>` [crates/pptx/src/lib.rs:38-43](), [crates/pptx/tests/src/tests.rs:127-144]().
2. `LineBreaks::Reflow`: Writes a single text container per frame utilizing native PowerPoint columns, permitting host application text reflow [crates/pptx/src/lib.rs:44-47]() [crates/pptx/src/tests.rs:147-157]().

### Font Embedding and EOT Conversion
The font manager (`Fonts`) tracks used font faces, extracts legacy family naming equivalents, and converts TrueType/OpenType font buffers into Embedded OpenType (`EOT`) format for packaging [crates/pptx/src/fonts.rs:44-85](), [crates/pptx/src/fonts.rs:169-175](). Faces with restricted OS/2 `fsType` licence bits or non-TrueType outlines (such as CFF or variable instances) are skipped and reported as warnings [crates/pptx/src/fonts.rs:76-81](), [crates/pptx/src/fonts.rs:158-166]().

```mermaid
graph TD
    Doc["designcraft_doc::Document"] --> Exporter["slide::Exporter"]
    Cache["designcraft_compose::Cache"] --> Exporter
    Exporter --> SlideGen["slide::slide()"]
    SlideGen --> FontManager["fonts::Fonts"]
    FontManager --> EotConverter["fonts::eot()"]
    EotConverter --> PptxPkg["package::write()"]
    
    sub4["Code Entities"]
    style sub4 fill:none,stroke:none
```
*Sources: `crates/pptx/src/lib.rs:84-130`, `crates/pptx/src/fonts.rs:44-85`*

---

## 3. Export Command Surface and Engine Integration

Export commands are registered within `designcraft-engine` under `crates/engine/src/cmd/export.rs` [crates/engine/src/cmd/export.rs:10-36](). These commands execute without modifying session undo stacks (`noundo`) and support both file path writing and base64-encoded JSON payload returns for headless/WASM environments [crates/engine/src/cmd/export.rs:12-34]().

### Supported Export Commands
* `file.exportPdf`: Renders page ranges, bleed marks, transparency flattening, and vector PDF streams [crates/engine/src/cmd/export.rs:12-14]().
* `file.exportEpub` / `file.exportFixedEpub`: Packages reflowable or fixed-layout EPUB files with metadata and embedded asset warnings [crates/engine/src/cmd/export.rs:15-22]().
* `file.exportHtml`: Exports single-file, self-contained HTML with inline styles and base64-encoded assets [crates/engine/src/cmd/export.rs:26-28]().
* `file.exportPptx`: Generates PPTX slide decks from document page selections [crates/engine/src/cmd/export.rs:29-31]().
* `file.printBooklet`: Imposes document spreads into saddle-stitch or consecutive printer signature layouts [crates/engine/src/cmd/export.rs:23-25](), [crates/engine/src/cmd/export.rs:38-57]().

```mermaid
sequenceDiagram
    participant UI as egui / CLI Client
    participant Engine as Session::execute
    participant Cmd as export::specs()
    participant Exporter as designcraft_epub / designcraft_pptx
    
    UI->>Engine: "file.exportEpub" / "file.exportPptx" (params)
    Engine->>Cmd: Dispatch to handler function
    Cmd->>Exporter: export_epub() / export_pptx()
    Exporter-->>Cmd: ExportReport / Bytes / Warnings
    Cmd-->>Engine: JSON Result {path, bytes, warnings}
    Engine-->>UI: Response Payload
```
*Sources: `crates/engine/src/cmd/export.rs:10-57`, `crates/pptx/src/lib.rs:84-130`*

---

# Page: Text Import (DOCX, RTF, XLSX, Tagged)

# Text Import (DOCX, RTF, XLSX, Tagged)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributors/people.toml](contributors/people.toml)
- [crates/doc/src/assets.rs](crates/doc/src/assets.rs)
- [crates/engine/src/cmd/links.rs](crates/engine/src/cmd/links.rs)
- [crates/engine/src/cmd/mathexpr.rs](crates/engine/src/cmd/mathexpr.rs)
- [crates/engine/src/cmd/media.rs](crates/engine/src/cmd/media.rs)
- [crates/engine/src/cmd/place_text.rs](crates/engine/src/cmd/place_text.rs)
- [crates/engine/src/cmd/thread.rs](crates/engine/src/cmd/thread.rs)
- [crates/engine/src/dtd.rs](crates/engine/src/dtd.rs)
- [crates/format/src/lib.rs](crates/format/src/lib.rs)
- [crates/idml/src/tests/assets.rs](crates/idml/src/tests/assets.rs)
- [crates/idml/src/xml.rs](crates/idml/src/xml.rs)
- [crates/textimport/src/docx.rs](crates/textimport/src/docx.rs)
- [crates/textimport/src/docx_numbering.rs](crates/textimport/src/docx_numbering.rs)
- [crates/textimport/src/lib.rs](crates/textimport/src/lib.rs)
- [crates/textimport/src/rtf.rs](crates/textimport/src/rtf.rs)
- [crates/textimport/src/tagged.rs](crates/textimport/src/tagged.rs)
- [crates/textimport/src/xlsx.rs](crates/textimport/src/xlsx.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)

</details>



## 1. Purpose and Scope

The text import subsystem handles the ingestion of external file formats—Word documents (`.docx`), Rich Text Format (`.rtf`), Excel workbooks (`.xlsx`), InDesign Tagged Text, and plain text/Markdown—converting them into internal [`Story`] representations with paragraph attributes, character styling, tables, and hierarchical numbering. It resides primarily in the `designcraft-textimport` crate (`crates/textimport/`) [crates/textimport/src/lib.rs:1-125](), coordinates with layout placement commands in `crates/engine/src/cmd/place_text.rs` [crates/engine/src/cmd/place_text.rs:1-174](), and interacts with native archiving via `designcraft-format` (`crates/format/`) [crates/format/src/lib.rs:1-113]().

Sources: `crates/textimport/src/lib.rs:1-125`, `crates/engine/src/cmd/place_text.rs:1-174`, `crates/format/src/lib.rs:1-113`

---

## 2. Architecture of the Text Import Subsystem (`designcraft-textimport`)

The entry point for text ingestion is `designcraft_textimport::import(name, bytes)` [crates/textimport/src/lib.rs:100-118](), which inspects file extensions or sniffs magic bytes (such as PK zip headers or RTF header tokens) to route data to the appropriate format parser. The parser returns an [`Imported`] struct containing a [`Story`], discovered paragraph and character styles (`ImportedStyle`), and parsing warnings.

Diagram: Text Format Dispatch Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TD
    A["UserActionPlaceText"] --> B["SessionExecuteFilePlace"]
    B --> C["TextImportDispatch[designcraft_textimport::import]"]
    C --> D["ExcelParser[designcraft_textimport::xlsx::import]"]
    C --> E["WordParser[designcraft_textimport::docx::import]"]
    C --> F["RtfParser[designcraft_textimport::rtf::import]"]
    C --> G["TaggedParser[designcraft_textimport::tagged::import]"]
    C --> H["PlainTextFallback[designcraft_textimport::plain]"]
    D --> I["ImportedStory[designcraft_textimport::Imported]"]
    E --> I
    F --> I
    G --> I
    H --> I
```
Sources: `crates/textimport/src/lib.rs:93-118`

---

## 3. DOCX and XML/DTD Handling

Word documents are Office Open XML zip containers (`.docx`). The parser in `crates/textimport/src/docx.rs` extracts parts using a zip archive reader with strict safety limits (`PART_LIMIT` capped at 64 MiB uncompressed) [crates/textimport/src/docx.rs:142-162]() to protect against zip bomb attacks.

XML parsing is performed via `quick-xml`, building a minimal local-name element tree (`El`) while defending against deep recursion (`MAX_DEPTH` set to 256 levels) [crates/textimport/src/docx.rs:14-65](). Numbering definitions (`numbering.xml`) are parsed via `crates/textimport/src/docx_numbering.rs` to map hierarchical list counters, levels, and bullet configurations to internal [`ListCounter`] and [`ListType`] structures.

Diagram: DOCX Ingestion and Element Tree Construction

```mermaid
graph TD
    A["ZipArchiveBytes"] --> B["PartExtractor[docx::part]"]
    B --> C["XmlReader[quick_xml::Reader]"]
    C --> D["ElementStack[docx::parse]"]
    D --> E["RecursionGuard[MAX_DEPTH=256]"]
    E --> F["ElementTree[docx::El]"]
    F --> G["NumberingResolver[docx_numbering::Numbering]"]
    G --> H["StoryBuilder[Story]"]
```
Sources: `crates/textimport/src/docx.rs:14-162`, `crates/textimport/src/docx_numbering.rs:1-120`

---

## 4. RTF and Tagged Text Parsers

### RTF Import
The RTF parser (`crates/textimport/src/rtf.rs`) processes character streams using a state stack (`State`) that tracks formatting properties like bold, italic, underline, strikethrough, and font size [crates/textimport/src/rtf.rs:9-41](). Non-body text destinations (such as `fonttbl`, `colortbl`, `stylesheet`, `info`, `pict`, and ignorable groups starting with `\*\dest`) are skipped using the `SKIP` list [crates/textimport/src/rtf.rs:43-63](). Hex-encoded bytes (`\'hh`) are translated via Windows-1252, and Unicode escape sequences (`\uN`) combined with UTF-16 surrogate handling via `Utf16Units` construct multi-byte characters [crates/textimport/src/rtf.rs:73-134]().

### Tagged Text Import & Export
InDesign Tagged Text uses markup tags such as `<ParaStyle:Name>` and `<CharStyle:Name>` embedded within ASCII, UTF-8, or UTF-16 files (detected via byte-order marks or headers like `<ASCII-WIN>`) [crates/textimport/src/tagged.rs:1-94](). The parser decodes markup tokens, maps entity references and hexadecimal code units (`<0xXXXX>`), and builds run-level formatting structures [crates/textimport/src/tagged.rs:96-170](). Conversely, `tagged::tagged_text` serializes a document story back into Tagged Text format [crates/textimport/src/tagged.rs:29-72]().

Sources: `crates/textimport/src/rtf.rs:9-181`, `crates/textimport/src/tagged.rs:1-170`, `crates/textimport/src/lib.rs:32-57`

---

## 5. XLSX Tabular Import & Data Merge

Spreadsheet import (`crates/textimport/src/xlsx.rs`) extracts tabular data from `.xlsx` files [crates/textimport/src/xlsx.rs:1-158](). The worksheet relationships in `xl/_rels/workbook.xml.rels` and `xl/workbook.xml` resolve the primary worksheet target [crates/textimport/src/xlsx.rs:24-36](). Cell values (`value`) resolve shared strings (`xl/sharedStrings.xml`), inline strings, booleans, and cached formula results [crates/textimport/src/xlsx.rs:38-72](). 

Numeric precision is preserved via the `general` number formatting helper, which mimics Excel's General display rules (capping significant digits to avoid floating-point artifacts like `0.30000000000000004`) [crates/textimport/src/xlsx.rs:74-92](). For Data Merge operations, `xlsx::records` extracts a row-column grid of cached cell text while enforcing safety caps (`DATA_MERGE_MAX_ROWS = 100_000`, `DATA_MERGE_MAX_COLS = 200`) [crates/textimport/src/xlsx.rs:94-158](), [crates/textimport/src/lib.rs:18-28]().

Sources: `crates/textimport/src/xlsx.rs:1-158`, `crates/textimport/src/lib.rs:18-28`

---

## 6. Placement, Style Conflicts, and Link Management

When imported text is placed via `file.place` or linked via `crates/engine/src/cmd/place_text.rs`, style conflicts between the imported styles and document-defined styles are resolved using the `Conflict` enum [crates/textimport/src/lib.rs:1-35]():
* `UseExisting`: Retains the document's definition.
* `Redefine`: Replaces the document's definition with the imported style.
* `AutoRename`: Imports conflicting styles under generated unique names (e.g., `Name_wrd_1`) [crates/textimport/src/lib.rs:52-67]().

Linked text files maintain a [`TextFileLink`] record on the story containing file size, hash, modification time, and style maps, allowing users to update or relink content via `links.update` and `links.relink` [crates/engine/src/cmd/links.rs:1-155](), [crates/engine/src/cmd/place_text.rs:146-174]().

Diagram: Placement and Style Resolution Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TD
    A["UserCommandFilePlace"] --> B["ConflictResolver[place_text::Conflict]"]
    B --> C["StyleMapper[place_text::map_styles]"]
    C --> D["StyleInjector[place_text::add_styles]"]
    D --> E["StoryFiller[place_text::fill]"]
    E --> F["TextFileLinker[place_text::text_link]"]
    F --> G["DocumentUpdate[Session::edit]"]
```
Sources: `crates/engine/src/cmd/place_text.rs:17-174`, `crates/engine/src/cmd/links.rs:1-155`

---

## 7. Native Document Format (`designcraft-format`)

The native `.designcraft` file format (`crates/format/src/lib.rs`) is a Zip archive containing [crates/format/src/lib.rs:1-11]`:
* `mimetype`: Uncompressed file containing `application/vnd.designcraft+zip`.
* `document.json`: Serialized [`Document`] structure formatted as pretty JSON.
* `assets/<id>.<ext>`: Compacted placed asset binaries (images, embedded files) referenced by the document [crates/format/src/lib.rs:100-110]().
* `meta.json`: Format version (`VERSION = 3`) and generator metadata [crates/format/src/lib.rs:26-92]().
* `preview.png`: Optional thumbnail preview of the first page [crates/format/src/lib.rs:93-96]().

Sources: `crates/format/src/lib.rs:1-113`

---

# Page: Applications, Automation and Packaging

# Applications, Automation and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/designcraft-web/src/web.rs](apps/designcraft-web/src/web.rs)
- [apps/designcraft/Cargo.toml](apps/designcraft/Cargo.toml)
- [apps/designcraft/src/main.rs](apps/designcraft/src/main.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)

</details>



## Purpose and Scope
This page provides a high-level overview of the binary applications, automation interfaces, packaging scripts, and development workflows that support the DesignCraft desktop and web publishing system. DesignCraft provides an InDesign-parity publishing engine implemented in Rust, exposed via native desktop shells (`apps/designcraft`), a WebAssembly browser shell (`apps/designcraft-web`), and a command-line interface (`designcraft-cli`), supported by automation protocols like JSON-lines control servers and Model Context Protocol (MCP) servers.

For comprehensive technical details, see the child pages:
- [Desktop and Web Shells](#8.1)
- [CLI, Control Protocol and MCP](#8.2)
- [Packaging, CI and Assets](#8.3)
- [Testing and Contribution Workflow](#8.4)

Sources: `Cargo.toml` [Cargo.toml:1-5](), `apps/designcraft/src/main.rs` [apps/designcraft/src/main.rs:1-30]()

---

## 8.1 Desktop and Web Shells
The native desktop shell (`apps/designcraft`) manages the main execution loop via `eframe` and `winit`, implementing GPU backend fallback selection, error logging, and exit preservation. The `App` struct coordinates window states, frame counts, and platform-specific window events [apps/designcraft/src/main.rs:31-50](). On exit, `preserve_documents_on_exit` ensures dirty documents are saved or queued for recovery [apps/designcraft/src/main.rs:118-136]().

The web shell (`apps/designcraft-web`) compiles the core engine to WebAssembly, initializing a browser canvas (`designcraft_canvas`), monitoring WebGPU/WebGL device loss callbacks, and providing fallback graphics error dialogs.

```mermaid
graph TD
    subgraph NaturalLanguage["Application Shell Layer"]
        DesktopApp["Desktop App Main Loop"]
        WebShell["WASM Web Browser Shell"]
    end
    subgraph CodeEntitySpace["Code Entities"]
        App["App struct\napps/designcraft/src/main.rs:31"]
        DesignApp["DesignApp\ncrated/ui-egui"]
        GraphicsState["GraphicsState\napps/designcraft-web/src/web.rs:48"]
        WebShellRunner["WebShell\napps/designcraft-web/src/web.rs:79"]
    end
    DesktopApp --> App
    App --> DesignApp
    WebShell --> WebShellRunner
    WebShellRunner --> GraphicsState
```
*Figure 1: Desktop and Web Shell component mapping to code entities.*

For details, see [Desktop and Web Shells](#8.1).

Sources: `apps/designcraft/src/main.rs` [apps/designcraft/src/main.rs:31-136](), `apps/designcraft-web/src/web.rs` [apps/designcraft-web/src/web.rs:34-82]()

---

## 8.2 CLI, Control Protocol and MCP
Automation and headless interaction are driven by `designcraft-cli`, which hosts batch operations, document conversions, and performance harnesses. The desktop and CLI binaries expose a localhost JSON-lines control server protocol for external inspection and script execution (e.g., `ui.inspect`) [apps/designcraft/src/main.rs:3-8](). Furthermore, the `designcraft-mcp` crate implements a Model Context Protocol server, enabling AI agent automation and programmatic document manipulation.

```mermaid
graph TD
    subgraph NaturalLanguage["Automation Interfaces"]
        CLI["CLI Command Runner"]
        ControlServer["JSON-Lines Control Server"]
        MCPServer["MCP Tool Server for Agents"]
    end
    subgraph CodeEntitySpace["Engine Boundaries"]
        Session["Session\ndesigncraft_engine::Session"]
        CommandExec["Session::execute\ndesigncraft_engine"]
        MCPRegistry["designcraft-mcp\ncrates/mcp"]
    end
    CLI --> Session
    ControlServer --> CommandExec
    MCPServer --> MCPRegistry
    MCPRegistry --> Session
```
*Figure 2: Automation interfaces bridging to the core engine session.*

For details, see [CLI, Control Protocol and MCP](#8.2).

Sources: `apps/designcraft/src/main.rs` [apps/designcraft/src/main.rs:1-8](), `Cargo.toml` [Cargo.toml:1-40]()

---

## 8.3 Packaging, CI and Assets
Distribution across macOS, Windows, Linux, FreeBSD, and WebAssembly is managed via scripts in the `packaging/` directory and automated through GitHub Actions workflows. Binaries are bundled with required static assets including fonts, hyphenation dictionaries, icon sets, and ICC color profiles. Licensing, software bills of materials (SBOM), and third-party attribution are assembled during this phase.

For details, see [Packaging, CI and Assets](#8.3).

Sources: `Cargo.toml` [Cargo.toml:1-12]()

---

## 8.4 Testing and Contribution Workflow
DesignCraft enforces strict code quality and consistency across its workspace crates. Testing infrastructure includes unit tests, integration tests, golden/snapshot image comparisons (`egui_kittest`), and `xtask` parity checks. Contributor guidelines are documented in workspace policy files (`AGENTS.md`, `CLAUDE.md`), and compiler warnings/clippy lints are heavily enforced in `Cargo.toml`.

For details, see [Testing and Contribution Workflow](#8.4).

Sources: `Cargo.toml` [Cargo.toml:95-103]()

---

# Page: Desktop and Web Shells

# Desktop and Web Shells

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [apps/designcraft-web/Cargo.toml](apps/designcraft-web/Cargo.toml)
- [apps/designcraft-web/src/browser_policy.rs](apps/designcraft-web/src/browser_policy.rs)
- [apps/designcraft-web/src/graphics.rs](apps/designcraft-web/src/graphics.rs)
- [apps/designcraft-web/src/main.rs](apps/designcraft-web/src/main.rs)
- [apps/designcraft-web/src/web.rs](apps/designcraft-web/src/web.rs)
- [apps/designcraft/Cargo.toml](apps/designcraft/Cargo.toml)
- [apps/designcraft/src/gpu.rs](apps/designcraft/src/gpu.rs)
- [apps/designcraft/src/gpu/backend.rs](apps/designcraft/src/gpu/backend.rs)
- [apps/designcraft/src/main.rs](apps/designcraft/src/main.rs)
- [apps/designcraft/src/profile.rs](apps/designcraft/src/profile.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/engine/src/cmd/print.rs](crates/engine/src/cmd/print.rs)
- [crates/engine/src/recovery.rs](crates/engine/src/recovery.rs)
- [crates/engine/tests/browser_print.rs](crates/engine/tests/browser_print.rs)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [packaging/windows/package.ps1](packaging/windows/package.ps1)

</details>



This page covers the architectural implementation of DesignCraft's application shells: the native desktop runner (`apps/designcraft`), GPU backend fallback and automatic crash recovery mechanisms, platform-specific integrations (such as macOS Apple Events), and the WebAssembly browser shell (`apps/designcraft-web`) including browser policy management and graphics error overlays.

---

## 1. Desktop Application Main Loop & Lifecycle

The desktop application entry point initializes the `DesignApp` container inside an `eframe` window context. The primary application structure is managed by the `App` struct in `apps/designcraft/src/main.rs`, which implements the `eframe::App` trait to bridge native window events with the core engine's `Session` [apps/designcraft/src/main.rs:31-105]().

### Core Loop Execution
The main loop processes frames via `logic` and `ui` hooks:
- **`logic`**: Manages start-up verification (`gpu::Startup`), processes pending Apple Events on macOS, ticks frame counters to evaluate successful initialization phases (`gpu::STARTUP_FRAMES`), and triggers uncaptured error logging post-startup [apps/designcraft/src/main.rs:51-81]().
- **`ui`**: Delegates rendering down to `DesignApp::ui`, clears marked text buffers for IME tracking on macOS, and synchronizes window mobility flags [apps/designcraft/src/main.rs:82-95]().
- **`on_exit`**: Ensures orderly termination by calling `preserve_documents_on_exit` and executing `save_prefs` [apps/designcraft/src/main.rs:96-104]().

```mermaid
graph TD
    subcode["Code Entity Space: apps/designcraft/src/main.rs"]
        AppStruct["App struct"] -->|wraps| DesignAppRef["DesignApp"]
        DesignAppRef -->|holds| SessionInst["Session"]
        AppStruct -->|governed by| StartupCtrl["gpu::Startup"]
        
        EframeTrait["eframe::App"] -->|calls logic()| LogicStep["Startup check & frame counting"]
        EframeTrait -->|calls ui()| UiStep["DesignApp::ui()"]
        EframeTrait -->|calls on_exit()| ExitStep["preserve_documents_on_exit() & save_prefs()"]
    end

    Sources["Sources: apps/designcraft/src/main.rs:31-105"]
```

Sources: `apps/designcraft/src/main.rs:31-105()`

---

## 2. GPU Backend Selection & Fallback

Graphics driver instabilities (particularly across hybrid-graphics Windows hardware and multiple Vulkan implementations) require robust backend fallback handling managed in `apps/designcraft/src/gpu/backend.rs` [apps/designcraft/src/gpu/backend.rs:1-25]().

### Backend Strategy & Recovery Flow
DesignCraft supports DirectX 12, Vulkan, Metal, and OpenGL via `Backend` [apps/designcraft/src/gpu/backend.rs:35-43](). Platform candidates are ordered by stability preference [apps/designcraft/src/gpu/backend.rs:95-103]():
- **Windows**: DirectX 12 (`Backend::Dx12`), OpenGL (`Backend::Gl`), Vulkan (`Backend::Vulkan`).
- **macOS**: Metal (`Backend::Metal`).
- **Linux**: Vulkan (`Backend::Vulkan`), OpenGL (`Backend::Gl`).

A startup record (`gpu.json`) is written before window creation [apps/designcraft/src/gpu/backend.rs:105-127](). If a crash or fault prevents presentation before `STARTUP_FRAMES`, the active backend is appended to `Record::failed`, forcing a fallback rotation on subsequent launches [apps/designcraft/src/gpu/backend.rs:135-155]().

```mermaid
graph TD
    subcode["Code Entity Space: apps/designcraft/src/gpu/backend.rs"]
        ChooseFn["gpu::backend::choose()"] --> CandidateEval["candidates() slice traversal"]
        CandidateEval --> CheckRecord["Record { trying, failed, version }"]
        CheckRecord -->|Unfinished or Failed| RotateBackend["Select next valid Backend"]
        RotateBackend --> WriteRecord["Persist gpu.json state"]
    end

    Sources["Sources: apps/designcraft/src/gpu/backend.rs:35-155"]
```

Sources: `apps/designcraft/src/gpu/backend.rs:35-155()`

---

## 3. Crash Recovery & Profile Management

DesignCraft implements automatic background session recovery, serializing unsaved modifications into isolated recovery paths [crates/engine/src/recovery.rs:1-22]().

### Recovery Isolation & Portable Mode
- **Process Isolation**: Each running instance establishes an exclusive lock under a dedicated run directory (`run-<pid>-<n>`), avoiding file collisions when multiple instances execute simultaneously [crates/engine/src/recovery.rs:65-124]().
- **Portable Configuration**: Portable installs are governed by `apps/designcraft/src/profile.rs`, where the presence of a `portable.txt` marker forces configuration, logs, and recovery outputs to reside locally inside `DesignCraftData` next to the binary rather than standard platform paths (`%APPDATA%`, `Library/Application Support`) [apps/designcraft/src/profile.rs:6-60]().

```mermaid
graph TD
    subcode["Code Entity Space: crates/engine/src/recovery.rs & apps/designcraft/src/profile.rs"]
        ProfileCheck["profile::config_dir()"] --> PortableEval["portable_dir() check"]
        PortableEval -->|Found portable.txt| LocalData["DesignCraftData folder"]
        PortableEval -->|Standard| PlatformDefault["OS Application Support / XDG config"]
        
        RecoveryInit["recovery::run_dir()"] --> MakeRunFolder["Create run-<pid>-<n>"]
        MakeRunFolder --> AcquireLock["new_lock() & try_lock()"]
        AcquireLock --> WriteRecoveryFiles["<uid>.designcraft & <uid>.json"]
    end

    Sources["Sources: crates/engine/src/recovery.rs:32-145, apps/designcraft/src/profile.rs:11-85"]
```

Sources: `crates/engine/src/recovery.rs:32-145()`, `apps/designcraft/src/profile.rs:11-85()`

---

## 4. Web Shell & Browser Policy

The browser implementation (`apps/designcraft-web`) compiles the rendering loop and document engine to WebAssembly via `eframe` and `wasm-bindgen`.

### Initialization and Graphics Error Handling
The web entry point initializes in `apps/designcraft-web/src/web.rs`:
- **Canvas Binding**: Locates `#designcraft_canvas`, configuring optional WebGL or WebGPU pipelines based on query string flags (e.g., `?webgl`) [apps/designcraft-web/src/web.rs:34-58]().
- **Device Loss Monitoring**: Hooks into `wgpu` device loss callbacks via `set_device_lost_callback` to intercept graphic context drops, immediately surfacing a DOM-level modal alert (`#designcraft_graphics_error`) to preserve user data before reloading [apps/designcraft-web/src/web.rs:60-127]().
- **Error Overlay Creation**: `create_error_panel` programmatically constructs a fallback UI dialog with `role="alertdialog"` to maintain user notification capabilities even when WebGPU context rendering fails [apps/designcraft-web/src/web.rs:128-146]().

```mermaid
graph TD
    subcode["Code Entity Space: apps/designcraft-web/src/web.rs"]
        StartFn["web::start()"] --> CreatePanel["create_error_panel()"]
        CreatePanel --> BindCanvas["Get HtmlCanvasElement"]
        BindCanvas --> EframeRunner["eframe::WebRunner::start()"]
        EframeRunner -->|Device Lost Callback| GraphicsFailed["graphics_failed()"]
        GraphicsFailed --> ShowOverlay["Display #designcraft_graphics_error DOM element"]
    end

    Sources["Sources: apps/designcraft-web/src/web.rs:34-146"]
```

Sources: `apps/designcraft-web/src/web.rs:34-146()`

---

# Page: CLI, Control Protocol and MCP

# CLI, Control Protocol and MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/designcraft-cli/src/automation_args.rs](apps/designcraft-cli/src/automation_args.rs)
- [apps/designcraft-cli/src/main.rs](apps/designcraft-cli/src/main.rs)
- [apps/designcraft-cli/src/perf.rs](apps/designcraft-cli/src/perf.rs)
- [apps/designcraft-cli/tests/cli.rs](apps/designcraft-cli/tests/cli.rs)
- [crates/engine/src/cmd/parent_delete_tests.rs](crates/engine/src/cmd/parent_delete_tests.rs)
- [crates/engine/src/sample.rs](crates/engine/src/sample.rs)
- [crates/engine/src/script.rs](crates/engine/src/script.rs)
- [crates/mcp/src/backend.rs](crates/mcp/src/backend.rs)
- [crates/mcp/src/headless.rs](crates/mcp/src/headless.rs)
- [crates/mcp/src/tests.rs](crates/mcp/src/tests.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)
- [crates/mcp/tests/automation_roots.rs](crates/mcp/tests/automation_roots.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [docs/agents.md](docs/agents.md)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/mcp.md](docs/mcp.md)

</details>



## Purpose and Scope
This section covers the automation, scripting, and remote-control surfaces of DesignCraft: the `designcraft-cli` command-line tool, the JSON-lines TCP control protocol for driving running desktop instances, the `designcraft-mcp` tool server for AI agents (Claude, etc.), the command scripting engine with variable interpolation (`$N.path`), and security confinement using automation file access roots.

Sources: `apps/designcraft-cli/src/main.rs:1-43`, `docs/mcp.md:1-7`, `docs/agents.md:1-11`

---

## 1. The `designcraft-cli` Executable and Performance Harness

The `designcraft-cli` binary (`apps/designcraft-cli/src/main.rs:1-112`) serves as the primary headless driver and automation gateway for DesignCraft. It parses arguments to execute single commands (`run`), list commands (`commands`), describe parameter schemas (`describe`), run multi-step scripts (`script`), issue remote calls to a running GUI application (`app`), run MCP sessions (`mcp`), measure synthetic stress profiles (`perf`), benchmark documents (`bench`), and validate PDF/X-4 conformance (`validate-pdf`).

### Performance and Benchmark Harness
The performance harness (`apps/designcraft-cli/src/perf.rs:1-215`) constructs a synthetic stress document consisting of hundreds of pages, threaded text frames, million-character stories, procedural gradients, and placed raster assets (`apps/designcraft-cli/src/perf.rs:142-215`). Wall-clock measurements are gathered across multiple runs to enforce performance budgets defined in the architectural specifications.

Diagram: CLI Command Dispatch and Execution Flow

```mermaid
graph TD
    subcode["Code Entity Space"]
    CLI["cli::main() apps/designcraft-cli/src/main.rs:98"] --> MatchArg["args.first() apps/designcraft-cli/src/main.rs:100"]
    MatchArg -->|run| RunFn["run(&args[1..]) apps/designcraft-cli/src/main.rs:105"]
    MatchArg -->|script| ScriptFn["script::run() crates/engine/src/script.rs"]
    MatchArg -->|mcp| McpFn["designcraft_mcp::Server::serve() crates/mcp/src/tests.rs:93"]
    MatchArg -->|perf| PerfFn["perf::synthetic() apps/designcraft-cli/src/perf.rs:159"]
    MatchArg -->|app| AppFn["Remote::call() crates/mcp/src/backend.rs:100"]
    RunFn --> SessionExec["Session::execute() crates/engine/src/Session"]
    AppFn --> ControlServer["control_server.rs / control.rs handle() crates/ui-egui/src/control.rs:141"]
```
Sources: `apps/designcraft-cli/src/main.rs:1-112`, `apps/designcraft-cli/src/perf.rs:1-215`, `docs/agents.md:1-11`

---

## 2. JSON-Lines Control Server Protocol

When the desktop application is launched with `--control <port>` (or `DESIGNCRAFT_CONTROL_PORT`), an in-process control server listens on `127.0.0.1` (`docs/control-protocol.md:3-4`). It speaks a JSON-lines protocol where each line represents a JSON request object and returns a JSON response object (`docs/control-protocol.md:3-4`). 

The request handling logic resides in `crates/ui-egui/src/control.rs:141-156`, routing methods such as:
- `engine.execute` and `ui.menu.invoke`: executing engine and UI commands [crates/ui-egui/src/control.rs:153-156]
- `document.inspect`: returning a comprehensive JSON summary of pages, spreads, items, stories, and selection [crates/ui-egui/src/control.rs:73-98]
- `ui.pointer`, `ui.key`, `ui.text`, `ui.ime`: synthetic user input injection [crates/ui-egui/src/control.rs:10-14]
- `ui.render`: headless rendering of active artboards to PNG [crates/ui-egui/src/control.rs:20]

Connections are guarded against cross-origin web abuse by strictly enforcing JSON object formatting, line length limits (4 MiB), and dropping non-conforming streams immediately (`docs/control-protocol.md:18-26`).

Diagram: Control Protocol Request Dispatch Architecture

```mermaid
graph TD
    subcode["Code Entity Space"]
    TCPStream["TcpStream::accept() docs/control-protocol.md:3"] --> ControlHandler["control::handle() crates/ui-egui/src/control.rs:141"]
    ControlHandler --> RequestRouter["handle_request() crates/ui-egui/src/control.rs:149"]
    RequestRouter -->|engine.execute| SessionExec["Session::execute() crates/engine/src/Session"]
    RequestRouter -->|document.inspect| InspectFn["control::inspect() crates/ui-egui/src/control.rs:73"]
    RequestRouter -->|ui.render| RenderFn["Renderer::render() crates/mcp/src/headless.rs:14"]
    RequestRouter -->|ui.pointer| PointerFn["Session::pointer() crates/mcp/src/headless.rs:140"]
```
Sources: `crates/ui-egui/src/control.rs:1-156`, `docs/control-protocol.md:1-54`

---

## 3. Model Context Protocol (MCP) Tool Server

The `designcraft-mcp` crate exposes DesignCraft as a Model Context Protocol server over stdio (`docs/mcp.md:3-6`). It translates MCP tool calls into either headless operations (`Headless` backend running `Session` and `Renderer`) or remote operations (`Remote` backend talking over TCP to `DESIGNCRAFT_CONTROL_PORT`) [crates/mcp/src/backend.rs:27-130, crates/mcp/src/headless.rs:15-19].

### Tool Definitions and Results
Tool definitions are declared in `crates/mcp/src/tools.rs:83-155` (`tool_definitions`), defining JSON Schemas for tools like `list_commands`, `execute`, `batch`, `inspect_document`, `get_story`, `render_page`, and pointer/keyboard automation. Tool results wrap either standard text or base64-encoded PNG image blocks alongside text metadata (`crates/mcp/src/tools.rs:9-36`).

Sources: `docs/mcp.md:1-140`, `crates/mcp/src/tools.rs:1-155`, `crates/mcp/src/headless.rs:1-19`, `crates/mcp/src/backend.rs:27-130`

---

## 4. Scripting, Variable Interpolation and Automation Roots

Scripts execute sequences of commands where later steps can reference results from earlier steps using `$N.path` or `${N.path}` syntax (`apps/designcraft-cli/src/main.rs:45-76`, `docs/agents.md:21-30`). `$last` references the immediately preceding step's result, and `$$` escapes a literal dollar sign (`docs/agents.md:25-28`).

### Automation File Access Confinement
When running headless MCP servers or automated CLI jobs, file access can be strictly confined using `--automation-read-root` and `--automation-write-root` flags (`docs/mcp.md:87-120`). 
- Every file read (`open_document`, `place_image`, `data.source.select`, etc.) must resolve within the designated **read root** (`docs/mcp.md:101-109`).
- Every file write (`save_document`, `export_png`, `file.exportPdf`, etc.) must resolve within the designated **write root** (`docs/mcp.md:110-117`).
- Symlinks, path escapes (`..`), and sibling prefix collisions are programmatically evaluated and rejected via `AutomationRoots` checks (`crates/mcp/tests/automation_roots.rs:1-129`).

Sources: `apps/designcraft-cli/src/main.rs:45-76`, `docs/agents.md:21-48`, `docs/mcp.md:87-140`, `crates/mcp/tests/automation_roots.rs:1-129`

---

# Page: Packaging, CI and Assets

# Packaging, CI and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [ASSETS.md](ASSETS.md)
- [NOTICE](NOTICE)
- [apps/designcraft/src/apple_events.rs](apps/designcraft/src/apple_events.rs)
- [crates/compose/Cargo.toml](crates/compose/Cargo.toml)
- [crates/compose/src/hyphen/mod.rs](crates/compose/src/hyphen/mod.rs)
- [crates/render/tests/placed_pdf.rs](crates/render/tests/placed_pdf.rs)
- [packaging/env.sh](packaging/env.sh)
- [packaging/freebsd/package.sh](packaging/freebsd/package.sh)
- [packaging/linux/ai.storyteller.designcraft.desktop](packaging/linux/ai.storyteller.designcraft.desktop)
- [packaging/linux/ai.storyteller.designcraft.mime.xml](packaging/linux/ai.storyteller.designcraft.mime.xml)
- [packaging/linux/flatpak-bundle.sh](packaging/linux/flatpak-bundle.sh)
- [packaging/linux/flatpak/ai.storyteller.designcraft.bundle.yml](packaging/linux/flatpak/ai.storyteller.designcraft.bundle.yml)
- [packaging/linux/flatpak/ai.storyteller.designcraft.yml](packaging/linux/flatpak/ai.storyteller.designcraft.yml)
- [packaging/linux/nfpm.yaml](packaging/linux/nfpm.yaml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/macos/Info.plist.in](packaging/macos/Info.plist.in)
- [packaging/macos/dmg/README.md](packaging/macos/dmg/README.md)
- [packaging/macos/dmg/background.svg](packaging/macos/dmg/background.svg)
- [packaging/macos/dmg/background.tiff](packaging/macos/dmg/background.tiff)
- [packaging/macos/dmg/dmg-layout.DS_Store](packaging/macos/dmg/dmg-layout.DS_Store)
- [packaging/macos/dmg/generate.py](packaging/macos/dmg/generate.py)
- [packaging/macos/package.sh](packaging/macos/package.sh)
- [packaging/windows/designcraft.wxs](packaging/windows/designcraft.wxs)
- [packaging/windows/sign.ps1](packaging/windows/sign.ps1)

</details>



## Purpose and Scope
This page documents the packaging infrastructure, continuous integration (CI) workflows, and bundled asset management for DesignCraft. It covers target distribution formats across macOS, Windows, Linux, FreeBSD, and Web platforms, automated release pipelines via GitHub Actions, and the strict asset attribution and licensing policies governed by `ASSETS.md` and `NOTICE`.

Sources: [.github/workflows/release.yml:1-43](), [ASSETS.md:1-36](), [NOTICE:1-92]()

---

## 1. Packaging Scripts and Platform Targets

DesignCraft provides platform-specific packaging scripts within the `packaging/` directory to build, stage, sign, and bundle release binaries alongside necessary resources into production-ready artifacts.

### Linux Packaging Pipeline
The Linux distribution pipeline is driven by `packaging/linux/package.sh` and `packaging/linux/nfpm.yaml`. It builds release binaries for `designcraft` and `designcraft-cli`, stages an FHS-compliant directory hierarchy (`/usr/bin`, `/usr/share/applications`, `/usr/share/metainfo`, `/usr/share/icons`), and delegates multi-format package generation (`.deb`, `.rpm`, `.pkg.tar.zst`, and AppImage) to `nfpm`.

```mermaid
graph TD
    A["package.sh"] --> B["cargo build --release"]
    B --> C["Stage FHS Tree (STAGE=/usr)"]
    C --> D["nfpm package (deb/rpm/arch)"]
    C --> E["appimagetool (AppImage)"]
    D --> F["Dist Artifacts (.deb, .rpm, .pkg.tar.zst)"]
    E --> G["Dist Artifact (.AppImage)"]

    subcode ["Code Entities"]
    style A stroke:#000,fill:#fff
    style D stroke:#000,fill:#fff
    style E stroke:#000,fill:#fff
    end
```
Sources: [packaging/linux/package.sh:1-137](), [packaging/linux/nfpm.yaml:1-95]()

### macOS Packaging Pipeline
For macOS, `packaging/macos/package.sh` compiles universal binaries (`aarch64-apple-darwin` and `x86_64-apple-darwin`), combines them via `lipo`, constructs `DesignCraft.app`, applies hardened runtime code-signing (`codesign`), notarizes through `xcrun notarytool`, staples the ticket, and packages the result into a compressed DMG with custom volume layout configuration (`packaging/macos/dmg/`).

```mermaid
graph TD
    A["package.sh"] --> B["cargo build --target aarch64/x86_64"]
    B --> C["lipo -create Universal Binary"]
    C --> D["Assemble DesignCraft.app"]
    D --> E["codesign --options runtime"]
    E --> F["xcrun notarytool submit"]
    F --> G["xcrun stapler staple"]
    G --> H["hdiutil create DMG"]

    subcode ["Code Entities"]
    style A stroke:#000,fill:#fff
    style C stroke:#000,fill:#fff
    style E stroke:#000,fill:#fff
    style H stroke:#000,fill:#fff
    end
```
Sources: [packaging/macos/package.sh:1-155]()

Sources: [packaging/linux/package.sh:1-137](), [packaging/linux/nfpm.yaml:1-95](), [packaging/macos/package.sh:1-155]()

---

## 2. CI/CD Workflows and GitHub Actions

Automated validation, testing, and distribution are orchestrated using GitHub Actions workflows located in `.github/workflows/`.

### Release Orchestration
The primary release pipeline is defined in `.github/workflows/release.yml`. It leverages reusable workflows hosted by the organization (`storytold/craft-common-actions/.github/workflows/release.yml@main`) to handle cross-platform builds, environment secrets injection for macOS certificate signing (`APPLE_CERTIFICATE`), Windows Authenticode signing (`WINDOWS_CERTIFICATE`), and Azure trusted signing endpoints.

```mermaid
graph TD
    A["workflow_dispatch / push: release"] --> B[".github/workflows/release.yml"]
    B --> C["storytold/craft-common-actions"]
    C --> D["macOS Notarization & Signing"]
    C --> E["Windows Sign & MSI Build"]
    C --> F["Linux NFPM & AppImage"]

    subcode ["Code Entities"]
    style B stroke:#000,fill:#fff
    style C stroke:#000,fill:#fff
    end
```
Sources: [.github/workflows/release.yml:1-43]()

### Platform-Specific CI Checks
In addition to the main release pipeline, dedicated workflows ensure regression-free compilation across targets:
* **FreeBSD**: `.github/workflows/freebsd.yml` spawns a FreeBSD virtual machine on Linux infrastructure to test workspace compilation [`.github/workflows/freebsd.yml:1-30]()`.
* **Windows ARM64**: `.github/workflows/windows-arm64.yml` cross-compiles and validates installer deployment on Windows ARM64 runners [`.github/workflows/windows-arm64.yml:1-36]()`.
* **Packaging Lint**: `.github/workflows/packaging-lint.yml` performs fast syntax validation on workflow definitions, packaging shell scripts, and AppStream metadata [`.github/workflows/packaging-lint.yml:1-24]()`.

Sources: [.github/workflows/release.yml:1-43](), [.github/workflows/freebsd.yml:1-29](), [.github/workflows/windows-arm64.yml:1-35](), [.github/workflows/packaging-lint.yml:1-23]()

---

## 3. Bundled Assets and Attribution

DesignCraft enforces a strict compliance policy regarding non-code assets. As outlined in `ASSETS.md` and `NOTICE`, the application contains no proprietary Adobe artwork or assets. All bundled fonts, hyphenation lists, color profiles, and UI elements are original creations or open-source components with explicit licensing disclosures.

### Asset Inventory and Licensing
| Asset Path | Description | Source / Author | License |
| --- | --- | --- | --- |
| `assets/fonts/Inter-*.ttf` | UI & Body Typeface | Rasmus Andersson / The Inter Project | OFL-1.1 (`assets/fonts/OFL-Inter.txt`) [ASSETS.md:20-22]() |
| `assets/fonts/Source*.ttf` | Editorial Typefaces | Adobe / Paul D. Hunt & Frank Grießhammer | OFL-1.1 (`assets/fonts/OFL-Source*.txt`) [ASSETS.md:28-36]() |
| `assets/hyphenation/en-us.dic` | US English Word List (~165k words) | Moby Hyphenator II / Grady Ward | Public Domain / Project Gutenberg #3204 [ASSETS.md:17]() |
| `assets/hyphenation/en-us.pat` | Liang Hyphenation Patterns | Trained by DesignCraft contributors via `patgen` | CC0-1.0 [ASSETS.md:18]() |
| `assets/icc/sRGB-v2-magic.icc` | Compact sRGB ICC v2.1 Profile | Clinton Ingram (`Compact-ICC-Profiles`) | CC0-1.0 [ASSETS.md:19]() |

Sources: [ASSETS.md:1-36](), [NOTICE:1-92]()

### Hyphenation Engine Data Loading
Text composition relies on compiled hyphenation dictionaries and Liang patterns initialized lazily via `OnceLock` structures in `crates/compose/src/hyphen/mod.rs`:

```rust
static EN_US_DIC: &[u8] = include_bytes!("../../../../assets/hyphenation/en-us.dic");
static EN_US_PAT: &str = include_str!("../../../../assets/hyphenation/en-us.pat");
```

`Dictionary::en_us()` and `Patterns::en_us()` parse and cache these embedded byte slices upon first invocation, feeding fallback rules and tokenization pipelines for paragraph formatting.

```mermaid
graph TD
    A["crates/compose/src/hyphen/mod.rs"] --> B["Dictionary::en_us() (OnceLock)"]
    A --> C["Patterns::en_us() (OnceLock)"]
    B --> D["assets/hyphenation/en-us.dic"]
    C --> E["assets/hyphenation/en-us.pat"]

    subcode ["Code Entities"]
    style A stroke:#000,fill:#fff
    style B stroke:#000,fill:#fff
    style C stroke:#000,fill:#fff
    end
```
Sources: [crates/compose/src/hyphen/mod.rs:24-54]()

Sources: [ASSETS.md:1-36](), [NOTICE:1-92](), [crates/compose/src/hyphen/mod.rs:24-54]()

---

# Page: Testing and Contribution Workflow

# Testing and Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [apps/designcraft/build.rs](apps/designcraft/build.rs)
- [clippy.toml](clippy.toml)
- [crates/engine/tests/text_decorations.rs](crates/engine/tests/text_decorations.rs)
- [crates/idml/src/tests/decorations.rs](crates/idml/src/tests/decorations.rs)
- [crates/ui-egui/src/about.rs](crates/ui-egui/src/about.rs)
- [crates/ui-egui/src/credits.rs](crates/ui-egui/src/credits.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/pdf-backend.md](docs/pdf-backend.md)
- [docs/user/AGENTS.md](docs/user/AGENTS.md)
- [docs/user/faq/index.md](docs/user/faq/index.md)
- [docs/user/faq/supported-systems.md](docs/user/faq/supported-systems.md)
- [docs/user/guides/create-a-document.md](docs/user/guides/create-a-document.md)
- [docs/user/guides/export-a-pdf.md](docs/user/guides/export-a-pdf.md)
- [docs/user/guides/open-a-file.md](docs/user/guides/open-a-file.md)
- [docs/user/guides/place-images-and-text.md](docs/user/guides/place-images-and-text.md)
- [docs/user/troubleshooting/app-closes-at-start.md](docs/user/troubleshooting/app-closes-at-start.md)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/parity.rs](xtask/src/parity.rs)
- [xtask/src/pdf_deps.rs](xtask/src/pdf_deps.rs)

</details>



## Purpose and Scope

This page documents the quality assurance infrastructure, continuous integration tasks, testing patterns, static analysis configuration, and contributor guidelines for DesignCraft. The workflow spans workspace-wide verification via `cargo xtask` [xtask/src/main.rs:1-32] [xtask/src/main.rs:154-181], visual regression and golden snapshot tests [crates/engine/tests/text_decorations.rs:1-125], strict Clippy lints and safety rules [AGENTS.md:11-20], automated parity checks [xtask/src/main.rs:29], and agent/contributor governance defined in `AGENTS.md` [AGENTS.md:1-46] and `docs/user/AGENTS.md` [docs/user/AGENTS.md:1-63].

---

## 1. Workspace Testing and Layering Infrastructure (`cargo xtask`)

Workspace automation is centralized in the `xtask` crate [xtask/src/main.rs:1-4], invoked via standard Cargo commands (`cargo xtask <command>`) [xtask/src/main.rs:1-32]. The `xtask` binary coordinates asset auditing, layer dependency enforcement, WASM compatibility checks, PDF backend dependency verification, and full continuous integration suites [xtask/src/main.rs:17-32].

The continuous integration gate `cmd_ci` executes a sequence of validation steps, halting at the first failure [xtask/src/main.rs:154-181]:
1. Formatting check (`cargo fmt --all -- --check`) [xtask/src/main.rs:157-164].
2. PDF dependency verification (`pdf_deps::run`) [xtask/src/main.rs:165] [xtask/src/pdf_deps.rs:17-30].
3. Workspace Clippy audit (`cargo clippy --workspace --all-targets -- -D warnings`) [xtask/src/main.rs:167-173].
4. Full workspace test suite (`cargo test --workspace`) [xtask/src/main.rs:175-181].
5. Asset attribution checks (`xtask::assets`) [xtask/src/main.rs:21] [xtask/src/main.rs:38].
6. Layering rule enforcement (`xtask::layers`) [xtask/src/main.rs:22] [xtask/src/main.rs:88-120].
7. WASM target checks (`xtask::wasm`) [xtask/src/main.rs:24] [xtask/src/wasm_set].

### xtask Verification Pipeline

```mermaid
graph TD
    subgraph "xtask::main [xtask/src/main.rs:34-61]"
        A["cargo xtask ci [xtask/src/main.rs:42]"] --> B["cargo fmt [xtask/src/main.rs:157]"]
        A --> C["pdf_deps::run [xtask/src/pdf_deps.rs:17]"]
        A --> D["cargo clippy [xtask/src/main.rs:167]"]
        A --> E["cargo test [xtask/src/main.rs:175]"]
        A --> F["assets::run [xtask/src/main.rs:38]"]
        A --> G["cmd_layers [xtask/src/main.rs:88]"]
        A --> H["cmd_wasm [xtask/src/main.rs:137]"]
    end
    subgraph "Validation Results"
        B --> I["ExitCode::SUCCESS / FAILURE [xtask/src/main.rs:54-60]"]
        C --> I
        D --> I
        E --> I
        F --> I
        G --> I
        H --> I
    end
```

**Sources:** [xtask/src/main.rs:1-61] [xtask/src/pdf_deps.rs:17-30]

---

## 2. Golden, Snapshot and Regression Testing

Complex composition, typography, and rendering mechanics are validated using synthetic golden and regression tests. These tests execute end-to-end document creation, paragraph formatting, text shaping, multi-threaded CPU rasterization, and PDF export to guarantee pixel-identical parity between screen rendering and vector output.

For example, `crates/engine/tests/text_decorations.rs` constructs synthetic overlapping styled text runs with varying underline weights, offsets, and fill colors [crates/engine/tests/text_decorations.rs:9-45]. It evaluates paint order stability across cache hits [crates/engine/tests/text_decorations.rs:47-57], compares raster pipeline output against headless PDF rendering via `hayro` [crates/engine/tests/text_decorations.rs:59-74], and asserts correct layering of underlines and strikethroughs [crates/engine/tests/text_decorations.rs:120-130].

### Golden Test Execution and Validation Flow

```mermaid
graph TD
    subgraph "Test Harness [crates/engine/tests/text_decorations.rs]"
        A["document [crates/engine/tests/text_decorations.rs:9]"] --> B["compose_story [crates/engine/tests/text_decorations.rs:95]"]
        B --> C["Renderer::render [crates/engine/tests/text_decorations.rs:53]"]
        B --> D["export_pdf [crates/engine/tests/text_decorations.rs:60]"]
        C --> E["Raster Pixel Buffer [crates/engine/tests/text_decorations.rs:53]"]
        D --> F["PDF Rendered Image [crates/engine/tests/text_decorations.rs:61]"]
        E --> G["check_paint_order [crates/engine/tests/text_decorations.rs:86]"]
        F --> G
        G --> H["Pixel Assertions [crates/engine/tests/text_decorations.rs:105-117]"]
    end
```

**Sources:** [crates/engine/tests/text_decorations.rs:1-150]

---

## 3. Compiler Lints and Quality Gates

DesignCraft enforces strict Rust linting rules to guarantee document safety and eliminate undefined behavior. Non-test code forbids panics, unsafe blocks, and unwrap/expect operations.

### Clippy and Panic Configuration
- **Unsafe Code:** Workspace-wide `unsafe_code = "forbid"` policy [docs/architecture.md:13].
- **Clippy Rules:** Clean crates deny `clippy::unwrap_used`, `clippy::expect_used`, `clippy::panic`, `clippy::unimplemented`, `clippy::todo`, and `clippy::unreachable` [AGENTS.md:19].
- **Test Exceptions:** `clippy.toml` explicitly permits unwrap, expect, panic, and indexing operations within test targets [clippy.toml:1-5]:
  ```toml
  allow-unwrap-in-tests = true
  allow-expect-in-tests = true
  allow-panic-in-tests = true
  allow-indexing-slicing-in-tests = true
  ```
  [clippy.toml:1-5]

---

## 4. Contributor Guidance and Agent Protocols (`AGENTS.md`)

Autonomous agents and human contributors adhere to the directives established in `AGENTS.md` and `CLAUDE.md` [AGENTS.md:1-46] [CLAUDE.md:1-42]. Key non-negotiables include:

1. **Never Crash:** Document integrity outranks feature work. Zero panics in non-test code; hostile inputs must be handled gracefully via `Result<T, E>` and bounds checking [AGENTS.md:11-20].
2. **Clean-Room Protocol:** Adobe InDesign may be observed black-box, but reverse-engineering binaries, copying proprietary UI assets, artwork, presets, or GPL/LGPL code is strictly prohibited [AGENTS.md:22].
3. **Asset Attribution:** All assets must be original or CC0/redistributable and cataloged in `ASSETS.md`, enforced by `cargo xtask assets` [AGENTS.md:23].
4. **Font Separation:** Fonts reside in `storytold/craft-fonts` and are embedded conditionally via build scripts (`crates/fonts/build.rs`) when `CRAFT_FONTS_DIR` is set [AGENTS.md:24].
5. **Command Architecture:** Every user-visible action is modeled as a `CommandSpec` in `crates/engine/src/cmd/*`, ensuring complete parity across the UI, CLI, and Model Context Protocol (MCP) server [AGENTS.md:26].
6. **Layering Enforcement:** Crate dependencies flow strictly from L0 to L7 as verified by `cargo xtask layers` [AGENTS.md:27].

---

## 5. User Documentation Workflow (`docs/user/`)

User-facing documentation under `docs/user/` follows specific editorial rules and frontmatter requirements [docs/user/AGENTS.md:1-63]. 

### Documentation Rules
- **Target Audience:** Written for artists and designers, not developers [docs/user/AGENTS.md:8-11].
- **Structure:** One question or problem per page, leading with the answer in the first two lines, followed by numbered steps [docs/user/AGENTS.md:13-16].
- **UI Label Precision:** UI elements must be named exactly as displayed in the application in **bold** [docs/user/AGENTS.md:22].
- **Frontmatter Validation:** Markdown pages require valid YAML frontmatter specifying `title`, `description`, optional `order`, and `verified` release tags [docs/user/AGENTS.md:27-37].
- **Automated Validation:** Documentation PRs are audited using the validation script in `storytold/artcraft-services` [docs/user/AGENTS.md:52-56].

**Sources:** [AGENTS.md:1-46] [CLAUDE.md:1-42] [xtask/src/main.rs:1-61] [clippy.toml:1-5] [crates/engine/tests/text_decorations.rs:1-150] [docs/user/AGENTS.md:1-63]

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/compose/src/breaker.rs](crates/compose/src/breaker.rs)
- [crates/compose/src/lib.rs](crates/compose/src/lib.rs)
- [crates/compose/src/shape.rs](crates/compose/src/shape.rs)
- [crates/compose/src/tests.rs](crates/compose/src/tests.rs)
- [crates/doc/src/attrs.rs](crates/doc/src/attrs.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/page.rs](crates/doc/src/page.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_idml.rs](crates/engine/src/tests_idml.rs)
- [crates/engine/src/tooling.rs](crates/engine/src/tooling.rs)
- [crates/idml/src/export.rs](crates/idml/src/export.rs)
- [crates/idml/src/import.rs](crates/idml/src/import.rs)
- [crates/idml/src/names.rs](crates/idml/src/names.rs)
- [crates/idml/src/tests.rs](crates/idml/src/tests.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/tools/src/nav.rs](crates/tools/src/nav.rs)
- [crates/tools/src/select.rs](crates/tools/src/select.rs)
- [crates/tools/src/snap.rs](crates/tools/src/snap.rs)
- [crates/tools/src/tests.rs](crates/tools/src/tests.rs)
- [crates/tools/src/thread.rs](crates/tools/src/thread.rs)
- [crates/tools/src/xform.rs](crates/tools/src/xform.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



This page provides technical definitions for Desktop Publishing (DTP) concepts and codebase-specific terms implemented across the `designcraft` workspace. Each entry outlines its functional role, architectural context, and exact code pointers.

---

## 1. DTP Layout & Geometry Terms

* **Overset**: A state where a threaded text story contains more text than can fit within its allocated frame chain. The composition engine calculates overset boundaries using [`crates/compose/src/tests.rs:98-98`] to flag text truncation.
* **Spread**: A collection of one or more facing or non-facing pages treated as a single layout canvas in `designcraft-doc` (`Spread` struct defined in `crates/idml/src/export.rs:114-129`).
* **Pasteboard**: The infinite gray canvas surrounding spreads where unplaced items, bleed guides, and temporary working objects reside, rendered via `crates/ui-egui/src/canvas.rs:1-3`.
* **Slot (`SpreadSlot`)**: A layout wrapper (`SpreadSlot`) mapping spread coordinates to absolute UI canvas positions during interactive rendering (`crates/ui-egui/src/canvas.rs:8-8`).
* **Place Gun**: The interaction state where loaded content (images or text files) is attached to the cursor waiting to be placed into a frame via `app.placeDialog` (`crates/ui-egui/src/menus.rs:22-22`).
* **Primary Text Frame**: A master-spread text frame option automatically mirrored onto new document pages. Configured during document creation via `crates/engine/src/cmd/file.rs:16-16`.
* **Smart Text Reflow**: The automatic addition or removal of pages during typing or overset conditions, dependent on master spread rules.
* **Liquid Layout**: Rules applied to pages (`Scale`, `Reenter`, `Object-based`) that automatically resize or reposition objects when page dimensions change.
* **Flex Layout**: Container model supporting dynamic box spacing and item distribution inside frames (`crates/doc/src/lib.rs`).
* **Content Grabber**: The central circular overlay handle appearing inside image frames, allowing direct manipulation and scaling of the placed graphic independently of its bounding container.
* **Live Corners**: Interactive corner adjustment handles supporting rounded, inverse-rounded, bevel, or inset options (`crates/geom/src/corners.rs`, cited in `ROADMAP.md:6-6`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    NL1["Overset Detection"] --> C1["crates/compose/src/tests.rs:98"]
    NL2["Spread Model"] --> C2["crates/idml/src/export.rs:114"]
    NL3["Pasteboard & Slots"] --> C3["crates/ui-egui/src/canvas.rs:8"]
    NL4["Primary Text Frame"] --> C4["crates/engine/src/cmd/file.rs:16"]
    
    subgraph NaturalLanguage["Natural Language Space"]
        NL1
        NL2
        NL3
        NL4
    end
    subgraph CodeSpace["Code Entity Space"]
        C1
        C2
        C3
        C4
    end
```
**Sources:** `ROADMAP.md:6-6`, `crates/ui-egui/src/canvas.rs:1-11`, `crates/idml/src/export.rs:114-129`, `crates/engine/src/cmd/file.rs:15-17`.

---

## 2. Typography, H&J & CJK Terms

* **Mojikumi**: CJK typesetting spacing system defining standard em-box ratios for punctuation and ideographs.
* **Kinsoku**: Line-breaking rules restricting specific characters from appearing at the start or end of a line (e.g., no opening punctuation at line ends).
* **Tate-chu-yoko**: Horizontal-in-vertical text run formatting used within vertical CJK text columns (`RunStyle::tcy` in `crates/compose/src/lib.rs:158-158`).
* **Kenten**: Emphasis marks (dots or dashes) placed alongside CJK glyphs (`RunStyle::kenten_mark` in `crates/compose/src/lib.rs:104-104`).
* **Warichu**: Two-line nested micro-text blocks set inside a single line em space (`RunStyle::warichu` in `crates/compose/src/lib.rs:93-93`).
* **Shatai**: Scaling transform applied to glyph contours along the baseline axis (`RunStyle::shatai` in `crates/compose/src/lib.rs:106-106`).
* **Jidori**: Character-distribution spacing rule spreading a fixed number of characters evenly across a specified linear span.
* **H&J (Hyphenation & Justification)**: Engine subsystem combining dictionary hyphenation (`crates/compose/src/hyphen.rs`) and Knuth-Plass / greedy line-breaking algorithms (`crates/compose/src/breaker.rs`).
* **Optical Kerning**: Automatic adjustment of spacing between glyph pairs calculated directly from outline vector geometry rather than font metrics tables (`ROADMAP.md:6-6`).
* **Font Scope**: Separation between document-embedded fonts and system-installed fonts managed by `FontDb` and `ScopedFonts` (`crates/compose/src/lib.rs:44-44`).

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_TCY["Tate-chu-yoko"]
        NL_WAR["Warichu"]
        NL_KEN["Kenten"]
        NL_SHA["Shatai"]
    end
    subgraph CodeSpace["Code Entity Space"]
        C_TCY["RunStyle::tcy (crates/compose/src/lib.rs:158)"]
        C_WAR["RunStyle::warichu (crates/compose/src/lib.rs:93)"]
        C_KEN["RunStyle::kenten_mark (crates/compose/src/lib.rs:104)"]
        C_SHA["RunStyle::shatai (crates/compose/src/lib.rs:106)"]
    end
    NL_TCY --> C_TCY
    NL_WAR --> C_WAR
    NL_KEN --> C_KEN
    NL_SHA --> C_SHA
```
**Sources:** `ROADMAP.md:6-6`, `crates/compose/src/lib.rs:44-165`.

---

## 3. Interchange, Color & Rendering Terms

* **IDML (InDesign Markup Language)**: ZIP-based package format consisting of XML parts used for round-trip document interchange (`crates/idml/src/import.rs:44-46`, `crates/idml/src/export.rs:44-46`).
* **Designmap (`designmap.xml`)**: The root orchestration manifest of an IDML package defining part relationships, spread lists, and structural ordering (`crates/idml/src/import.rs:81-85`).
* **Swatch / Tint**: Named color entries (`Swatch`) and percentage-based brightness variations (`Tint`) managed in color palettes (`crates/idml/src/import.rs:75-80`).
* **Separations**: Color plate preview mode breaking rendered output down into Cyan, Magenta, Yellow, Black, and custom spot plates.
* **Blend Space**: Color space configuration (`DeviceRGB` or `DeviceCMYK`) utilized during transparency blending and compositing.
* **PDF/X-4**: ISO standard for graphic content exchange supporting live transparency, layer structures, and ICC-based color management (`crates/ui-egui/src/lib.rs:149-149`).
* **Overscan**: The rendering padding buffer around the visible canvas viewport used to prevent pop-in during fast panning.
* **Damage Patch**: Canvas invalidation tracking mechanism ensuring only modified screen regions trigger re-rasterization.

**Sources:** `crates/idml/src/import.rs:44-85`, `crates/idml/src/export.rs:44-46`, `crates/ui-egui/src/lib.rs:143-163`.

---

## 4. Engine & Interaction Architecture Terms

* **Quick Apply**: Command-palette popup (`⌘Return`) used for searching and executing style applications and menu commands (`crates/ui-egui/src/menus.rs:81-81`).
* **Action**: Enum representing UI gestures or intent triggers mapped across input handlers (`crates/ui-egui/src/lib.rs`).
* **Session**: The stateful engine container managing active documents, undo/redo stacks, preferences, and transaction boundaries (`crates/engine/src/lib.rs`).
* **CommandSpec**: Declarative metadata record defining a command's ID, human-readable label, shortcut, parameter schema, and execution handler (`crates/engine/src/cmd/text.rs:13-13`).

**Sources:** `crates/ui-egui/src/menus.rs:81-81`, `crates/engine/src/cmd/text.rs:12-76`.