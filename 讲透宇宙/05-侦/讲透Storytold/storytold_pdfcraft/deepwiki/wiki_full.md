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
- [crates/fonts/README.md](crates/fonts/README.md)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/js_ui.rs](crates/ui-egui/src/js_ui.rs)
- [crates/ui-egui/tests/control.rs](crates/ui-egui/tests/control.rs)
- [crates/ui-egui/tests/ui.rs](crates/ui-egui/tests/ui.rs)
- [crates/ui-egui/tests/viewer.rs](crates/ui-egui/tests/viewer.rs)

</details>



PdfCraft is an open-source, clean-room reimplementation of Adobe Acrobat Pro, built from the ground up in pure Rust [README.md:11-14](). It provides a local-first workbench to read, organize, combine, split, edit, secure, and sign PDFs across macOS, Windows, Linux, FreeBSD, and the web via WebAssembly without requiring cloud accounts or telemetry [README.md:14-23]().

This page provides a high-level overview of PdfCraft's architecture, crate layering, and execution entrypoints. For deeper technical details, consult the child pages:
- **[Workspace Layout & Build](#1.1)** — Cargo workspace members, crate dependency layering rules, profiles, vendored patches (`hayro`/`lopdf`), and MSRV [Cargo.toml:1-91]().
- **[Roadmap & Acrobat Feature Parity](#1.2)** — Milestones M0–M14, parity tracking schema (`parity/acrobat-features.toml`), tiers, areas, and xtask parity checks [ROADMAP.md:1-79]().
- **[Contribution Rules & Asset Governance](#1.3)** — Clean-room policies, `no-unsafe`/`no-panic` rules, `ATTRIBUTION.toml` asset tracking, and licensing rules [AGENTS.md:1-89]().

---

## Architecture and Entrypoints

PdfCraft supports multiple non-GUI and GUI entrypoints sharing a common underlying core engine [CLAUDE.md:37-40](). The architecture is structured around strict layering rules where lower-level parsing, cryptography, and geometry crates are completely independent of UI frameworks like `egui` or `eframe` [CLAUDE.md:23]().

```mermaid
graph TD
    subgraph "Entrypoint Binaries (Code Entity Space)"
        A1["apps/pdfcraft (PdfCraftApp)"]
        A2["apps/pdfcraft-cli (Cli / Script Runner)"]
        A3["crates/automation (AutomationRunner)"]
    end

    subgraph "Frontend & Control Channel (Code Entity Space)"
        B1["crates/ui-egui (PdfCraftApp / DocView)"]
        B2["crates/ui-egui/src/control.rs (ControlPlugin / ControlClient)"]
    end

    subgraph "Engine & Core Stack (Code Entity Space)"
        C1["crates/engine (PdfSession / CommandRegistry)"]
        C2["crates/cos (Document / Object Model)"]
        C3["crates/crypt (Security Handler)"]
    end

    A1 --> B1
    B1 --> B2
    B1 --> C1
    A2 --> C1
    A3 --> C1
    C1 --> C2
    C1 --> C3
```
*Diagram 1: System-to-code mapping connecting high-level entrypoints and user interfaces to core engine and parsing entities.*

Sources: `Cargo.toml:1-43()`, `crates/ui-egui/src/control.rs:1-35()`, `CLAUDE.md:23-40()`

### Application Entrypoints
- **Desktop GUI (`apps/pdfcraft`)**: The primary native desktop application built using `eframe` and `egui`, managing multi-document tabs, side panels, and document canvases [Cargo.toml:5()__, `crates/ui-egui/src/chrome.rs:9-64()`].
- **CLI & Script Runner (`apps/pdfcraft-cli`)**: Headless execution interface used for running automation scripts, testing engine behavior, and providing the opt-in Model Context Protocol (MCP) server over standard input/output [CLAUDE.md:37-39]().
- **UI Automation & Control Channel (`crates/ui-egui/src/control.rs`)**: An opt-in JSON-RPC loopback server and plugin mechanism utilizing `AccessKit` tree structures to let automated agents inspect widgets, click, type, execute commands, and capture screenshots [crates/ui-egui/src/control.rs:1-31]().

---

## Crate Layering & Dependency Hierarchy

The codebase is organized as a Cargo workspace containing modular library crates under `crates/`, binary targets under `apps/`, and developer utility extensions under `xtask/` [Cargo.toml:1-5](). 

```mermaid
graph TD
    subgraph "Workspace Root (Cargo.toml)"
        W1["crates/* (Feature & Core Crates)"]
        W2["apps/* (pdfcraft, pdfcraft-cli)"]
        W3["xtask (Developer Tooling)"]
    end

    subgraph "Core Crate Dependencies"
        D1["pdfcraft-cos (crates/cos)"]
        D2["pdfcraft-crypt (crates/crypt)"]
        D3["pdfcraft-filters (crates/filters)"]
        D4["pdfcraft-geom (crates/geom)"]
    end

    subgraph "Engine & Application"
        E1["pdfcraft-engine (crates/engine)"]
        E2["pdfcraft-ui-egui (crates/ui-egui)"]
    end

    W1 --> D1
    W1 --> D2
    W1 --> D3
    E1 --> D1
    E2 --> E1
```
*Diagram 2: Crate dependency layering showing foundational COS and utility libraries feeding into the engine façade and UI frontend.*

Sources: `Cargo.toml:1-43()`, `CLAUDE.md:23()`

---

## Summary of Child Sections

### 1.1 Workspace Layout & Build
For details on Cargo workspace configuration, member crates, profile optimizations (`opt-level` settings), vendored and patched third-party dependencies (`hayro` and `lopdf` under `vendor/`), and the Minimum Supported Rust Version (MSRV 1.90), see [Workspace Layout & Build](#1.1) [Cargo.toml:1-91]().

### 1.2 Roadmap & Acrobat Feature Parity
For details on milestones M0–M14 targeting Adobe Acrobat Pro offline feature parity, effort-weighted assessments, feature tracking schemas (`parity/acrobat-features.toml`), and `cargo xtask parity` validation, see [Roadmap & Acrobat Feature Parity](#1.2) [ROADMAP.md:1-79]().

### 1.3 Contribution Rules & Asset Governance
For details on the clean-room policy, strict `no-unsafe` (`unsafe_code = "forbid"`) and `no-panic` rules, asset verification procedures, `ATTRIBUTION.toml` asset manifests, and brand guidelines, see [Contribution Rules & Asset Governance](#1.3) [CLAUDE.md:14-36](), [AGENTS.md:1-89]().

---

# Page: Workspace Layout & Build

# Workspace Layout & Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/fonts/README.md](crates/fonts/README.md)

</details>



## Purpose and Scope
This page defines the structural organization of the PdfCraft codebase, detailing the Cargo workspace topology, dependency layering rules between crates, compilation profiles, vendored third-party patches (`hayro` and `lopdf`), and the Minimum Supported Rust Version (MSRV). It establishes the architectural boundaries that ensure clean separation between low-level PDF primitives, engine business logic, and UI frameworks.

---

## Cargo Workspace Structure & Members
The codebase is structured as a Cargo workspace with resolver version `3` (`[Cargo.toml:1-2]()`). Workspace members encompass all core library crates (`crates/*`), application binaries (`apps/*`), and development automation utilities (`xtask`), while excluding the local vendored dependency directory (`vendor`) (`[Cargo.toml:3-4]`).

The workspace defines a set of shared workspace-level package metadata and dependency shortcuts (`[workspace.package]` and `[workspace.dependencies]`) to enforce version synchronization across all internal crates (`[Cargo.toml:7-43]()`).

```mermaid
graph TD
    Root[Workspace Root Cargo.toml] --> Crates[crates/* Library Crates]
    Root --> Apps[apps/* Binary Applications]
    Root --> Xtask[xtask Development Tooling]
    Root -. excluded .-> Vendor[vendor/ Patched Crates]
    
    Crates --> COS[pdfcraft-cos]
    Crates --> Engine[pdfcraft-engine]
    Crates --> UI[pdfcraft-ui-egui]
    
    Apps --> PDFCraftApp[apps/pdfcraft]
    Apps --> CLIApp[apps/pdfcraft-cli]
```
Sources: `[Cargo.toml:1-6]()`

---

## Crate Dependency Layering Rules
To maintain modularity and prevent circular dependencies or UI coupling in low-level layers, PdfCraft enforces strict layering rules:

1. **Standalone Core:** Low-level foundational crates (`pdfcraft-cos`, `pdfcraft-filters`, `pdfcraft-crypt`, `pdfcraft-geom`) operate completely independently of UI frameworks.
2. **UI Isolation:** No crate below layer 7 (such as the engine, model, or core parsers) may depend on GUI frameworks like `egui`, `winit`, `eframe`, or file dialog utilities like `rfd` (`[CLAUDE.md:23]()`).
3. **Engine Façade:** The `pdfcraft-engine` crate acts as the central orchestrator, consuming feature-level library crates (`pdfcraft-organize`, `pdfcraft-annot`, `pdfcraft-forms`, `pdfcraft-edit`, `pdfcraft-redact`, etc.) and exposing sessions, document models, and the command catalog (`[crates/engine/Cargo.toml:11-32]()`).

```mermaid
graph TD
    subgraph "Layer 8: Applications"
        AppBin[apps/pdfcraft]
        CLIBin[apps/pdfcraft-cli]
    end
    subgraph "Layer 7: User Interface"
        UIEgui[pdfcraft-ui-egui]
    end
    subgraph "Layer 6: Engine Façade"
        Engine[pdfcraft-engine]
    end
    subgraph "Layers 2-5: Feature Crates"
        Organize[pdfcraft-organize]
        Annot[pdfcraft-annot]
        Forms[pdfcraft-forms]
        Edit[pdfcraft-edit]
    end
    subgraph "Layer 1: Core Stack & COS"
        COS[pdfcraft-cos]
        Filters[pdfcraft-filters]
        Crypt[pdfcraft-crypt]
        Geom[pdfcraft-geom]
    end

    AppBin --> UIEgui
    AppBin --> Engine
    CLIBin --> Engine
    UIEgui --> Engine
    Engine --> Organize
    Engine --> Annot
    Engine --> Forms
    Engine --> Edit
    Organize --> COS
    Annot --> COS
    Forms --> COS
    Edit --> COS
    COS --> Filters
    COS --> Crypt
    COS --> Geom
```
Sources: `[CLAUDE.md:23]()`, `[Cargo.toml:14-43]()`, `[crates/engine/Cargo.toml:11-32]()`

---

## Build Profiles & Compiler Configurations
The workspace configures explicit compilation profiles and lints in the root `Cargo.toml`:

- **Compiler Lints:** `unsafe_code` is globally forbidden (`unsafe_code = "forbid"`), ensuring memory safety across the entire workspace (`[Cargo.toml:68-69]()`). Clippy warnings such as `dbg_macro` and `todo` are configured as build warnings (`[Cargo.toml:71-73]()`).
- **Development Profile:** The development profile sets `opt-level = 1` for workspace crates and forces `opt-level = 2` for external dependencies (`[profile.dev.package."*"]`) to maintain acceptable execution speeds during debugging (`[Cargo.toml:75-79]()`).
- **Release Profile:** Release builds enable thin LTO (`lto = "thin"`) and single codegen units (`codegen-units = 1`) to optimize binary size and runtime performance (`[profile.release:81-84]()`).

Sources: `[Cargo.toml:68-84]()`

---

## Vendored Patches (`hayro` & `lopdf`)
PdfCraft vendors and patches specific third-party PDF ecosystem crates locally under the `vendor/` directory (`[Cargo.toml:85-91]()`). These patches fix bugs, add compatibility enhancements, or adapt parsing behavior for upstream crates (`hayro`, `hayro-interpret`, `hayro-syntax`, `hayro-jbig2`, and `lopdf`) with the intent of pushing fixes upstream.

```mermaid
graph LR
    CargoConfig["Cargo.toml [patch.crates-io]"] --> Hayro["vendor/hayro"]
    CargoConfig --> HayroSyntax["vendor/hayro-syntax"]
    CargoConfig --> HayroInterpret["vendor/hayro-interpret"]
    CargoConfig --> HayroJbig2["vendor/hayro-jbig2"]
    CargoConfig --> Lopdf["vendor/lopdf"]
    
    Hayro --> WorkspaceBuild["Compilation Dependency Graph"]
    HayroSyntax --> WorkspaceBuild
    HayroInterpret --> WorkspaceBuild
    HayroJbig2 --> WorkspaceBuild
    Lopdf --> WorkspaceBuild
```
Sources: `[Cargo.toml:85-91]()`

---

## Minimum Supported Rust Version (MSRV) & Edition
- **Edition:** The workspace adheres to Rust Edition `2024` (`[Cargo.toml:9]()`).
- **MSRV:** The Minimum Supported Rust Version is set to `1.90` (`[Cargo.toml:11]()`). Building the workspace requires a toolchain satisfying or exceeding this version.

Sources: `[Cargo.toml:9-11]()`

---

# Page: Roadmap & Acrobat Feature Parity

# Roadmap & Acrobat Feature Parity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/js_ui.rs](crates/ui-egui/src/js_ui.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/tests/control.rs](crates/ui-egui/tests/control.rs)
- [crates/ui-egui/tests/ui.rs](crates/ui-egui/tests/ui.rs)
- [crates/ui-egui/tests/viewer.rs](crates/ui-egui/tests/viewer.rs)
- [parity/acrobat-features.toml](parity/acrobat-features.toml)
- [xtask/src/fuzz.rs](xtask/src/fuzz.rs)
- [xtask/src/gates.rs](xtask/src/gates.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/parity.rs](xtask/src/parity.rs)
- [xtask/src/version.rs](xtask/src/version.rs)

</details>



## Purpose and Scope
This document details PdfCraft’s roadmap toward offline feature parity with Adobe Acrobat Pro, covering milestones `M0` through `M14`. It defines the schema and taxonomy used in `parity/acrobat-features.toml`, outlines the criteria for feature tiers, structural areas, test evidence linkage, and explains how `cargo xtask parity` automates validation against the engine's command and tool registries.

Sources: [parity/acrobat-features.toml:1-10](), [ROADMAP.md:1-10]()

---

## Milestones and Current Progress

PdfCraft targets the complete offline feature set of Acrobat Pro across 15 distinct development milestones (`M0` through `M14`), intentionally excluding cloud-only services (such as Adobe Document Cloud storage, Adobe Sign cloud workflows, and Adobe AI Assistant). 

As measured by `cargo xtask parity`, the workspace tracks over 800 discrete feature units [ROADMAP.md:1-24](). Effort-weighted parity sits at approximately 30–35%, while raw feature counts indicate over 50% overall completion (with P0 must-haves nearing 90%) [ROADMAP.md:1-25]().

### Milestone Long Poles & Technical Bottlenecks
The remaining engineering effort concentrates heavily on foundational and high-complexity subsystems:
* **M2 (Own Renderer):** Replacing the bootstrap `hayro` engine with the native `model` crate, custom font layout engine, and DisplayList devices [ROADMAP.md:35, 77]().
* **M7 (Text & Image Editing):** Moving beyond added annotations/watermarks to robust editing of existing text blocks, font subsetting, and line reflow [ROADMAP.md:35, 62]().
* **M10 (OCR & Export):** Expanding searchable image recognition beyond Latin scripts and building full Office/Excel conversion pipelines [ROADMAP.md:35, 67]().
* **M6 (JavaScript Engine):** Expanding Acrobat JavaScript object model fidelity inside the interpreter [ROADMAP.md:35, 55]().
* **M11 (Preflight & Standards):** Implementing complete PDF/A, PDF/X, and PDF/UA preflight validation suites [ROADMAP.md:35, 66]().
* **M12 (XFA & Compare):** Supporting XML Forms Architecture (XFA) and advanced document visual comparison engines [ROADMAP.md:35, 59, 67]().

Sources: [ROADMAP.md:1-79]()

---

## Parity Schema (`parity/acrobat-features.toml`)

The central source of truth for tracking Acrobat Pro parity is stored in `parity/acrobat-features.toml`. This file defines the global schema version, valid completion statuses, priority tiers, and functional areas [parity/acrobat-features.toml:1-11]().

### Schema Metadata Definition
The root `[schema]` block establishes the validation grammar consumed by task runners [parity/acrobat-features.toml:6-11]():
* `version`: Schema revision number (currently `1`) [parity/acrobat-features.toml:7]().
* `statuses`: Allowed implementation states: `["planned", "partial", "shipped", "na"]` [parity/acrobat-features.toml:8]().
* `tiers`: Priority classifications: `["P0", "P1", "P2", "P3", "N/A"]` [parity/acrobat-features.toml:9]().
* `areas`: Functional domain mapping (e.g., Core `A`, View `B`, Edit `C`, Organize `D`, Comment `E`, Form `F`, Protect `G`, Sign `H`, OCR `I`, Create `J`, Optimize `K`, Print `L`, A11y `M`, Misc `N`) [parity/acrobat-features.toml:10]().

### Feature Item Structure
Every tracked feature entry maps to a `[[feature]]` table containing metadata, associated engine commands, automation tools, and rigorous test evidence pointers [parity/acrobat-features.toml:16-27](). For example, opening a PDF file is defined as a core P0 feature tied to command registrations and UI test suites [parity/acrobat-features.toml:16-26]():

```toml
[[feature]]
id = "core.open-pdf"
title = "Open PDF files"
area = "A"
tier = "P0"
milestone = "M1"
status = "shipped"
commands = ["file.open"]
tools = ["doc_open"]
evidence = [
    "crates/automation/tests/automation.rs::open_inspect_render_and_find",
    "crates/ui-egui/tests/ui.rs::opening_a_pdf_shows_comments_and_bookmarks"
]
notes = "File ▸ Open, command line, and OS file associations."
```

Sources: [parity/acrobat-features.toml:1-183]()

---

## Tiers, Areas, and Evidence Validation

To qualify as `shipped`, a feature must be functional in the application and backed by at least one explicit automated test citation under the `evidence` field [parity/acrobat-features.toml:3](). 

### Priority Tiers
* **P0:** Absolute must-haves for the 1.0 release (parsers, encryption handling, basic viewing, core annotators, essential form filling) [ROADMAP.md:19]().
* **P1:** Important professional workflow features (advanced search, bookmark tree editing, batch processing, digital signatures) [ROADMAP.md:20]().
* **P2:** Specialized enterprise workflows and niche authoring tools [ROADMAP.md:21]().
* **P3:** Edge-case compatibility features [ROADMAP.md:22]().

### Evidence Linkage Architecture
The test evidence string format expects a direct path to the test module or function (e.g., `crates/cos/src/document.rs::damaged_xref_is_reconstructed`) [parity/acrobat-features.toml:37](). This ensures that refactoring code immediately highlights broken or orphaned parity mappings during continuous integration checks.

Sources: [parity/acrobat-features.toml:1-183](), [ROADMAP.md:1-24]()

---

## Xtask Parity Checks & Validation Pipeline

Developer automation is handled via `cargo xtask parity`, registered in the workspace task runner [xtask/src/main.rs:27](). 

### Validation Pipeline Diagram

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    sub5 -->|"Defines features"| A["parity/acrobat-features.toml"]
    sub6 -->|"Implements logic"| B["crates/engine/src/commands.rs"]
    sub6 -->|"Implements automation"| C["crates/automation/src/tools.rs"]
    sub6 -->|"Provides test proofs"| D["crates/ui-egui/tests/ui.rs"]
    
    A -->|"Parsed by"| E["xtask/src/parity.rs"]
    B -->|"Checked against"| E
    C -->|"Checked against"| E
    D -->|"Verified via path lookup"| E
    
    E -->|"Reports coverage"| F["Terminal & CI Gate"]
```
Sources: [xtask/src/main.rs:27](), [parity/acrobat-features.toml:1-10]()

### Execution Flow and Registry Verification
When invoked, `cargo xtask parity` performs the following checks:
1. **Schema Compliance:** Validates that all status flags, tier names, and area keys conform strictly to the `[schema]` declaration [parity/acrobat-features.toml:6-10]().
2. **Command Registry Integrity:** Ensures strings listed in `commands = [...]` accurately reference registered actions in the engine command catalog [parity/acrobat-features.toml:5]().
3. **Tool Catalog Cross-Reference:** Verifies that items in `tools = [...]` match valid automation tool definitions [parity/acrobat-features.toml:5]().
4. **Evidence File Path Resolution:** Checks that file paths cited in the `evidence` array physically exist within the workspace repository.

### Component Mapping Architecture

```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub2["CodeEntitySpace"]
    
    sub1 -->|"Acrobat Feature Definition"| F1["CoreOpenPdf"]
    sub2 -->|"Engine Command Registry"| F2["crate::commands::FileOpenCmd"]
    sub2 -->|"Automation Tool Schema"| F3["crate::tools::DocOpenTool"]
    sub2 -->|"Test Suite Verification"| F4["crate::tests::open_inspect_render_and_find"]
    
    F1 -.->|"Maps via TOML id"| F2
    F1 -.->|"Maps via tools array"| F3
    F1 -.->|"Maps via evidence array"| F4
```
Sources: [parity/acrobat-features.toml:16-26](), [xtask/src/main.rs:27]()

---

# Page: Contribution Rules & Asset Governance

# Contribution Rules & Asset Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [ATTRIBUTION.toml](ATTRIBUTION.toml)
- [CLAUDE.md](CLAUDE.md)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [crates/fonts/README.md](crates/fonts/README.md)
- [crates/ui-egui/src/icon_data.rs](crates/ui-egui/src/icon_data.rs)
- [docs/brand/LICENSE-brand.txt](docs/brand/LICENSE-brand.txt)
- [docs/brand/artcraft-logo-white.png](docs/brand/artcraft-logo-white.png)
- [docs/brand/artcraft-logo-white.svg](docs/brand/artcraft-logo-white.svg)
- [docs/brand/artcraft-logo.png](docs/brand/artcraft-logo.png)
- [docs/brand/artcraft-logo.svg](docs/brand/artcraft-logo.svg)
- [docs/brand/artcraft-mark-black.png](docs/brand/artcraft-mark-black.png)
- [docs/brand/artcraft-mark-black.svg](docs/brand/artcraft-mark-black.svg)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



## Purpose and Scope

This page outlines the foundational governance policies for contributions to PdfCraft. It details the clean-room implementation constraints, strict compiler and safety rules (`unsafe_code = "forbid"`, no-panic guarantees), asset tracking via `ATTRIBUTION.toml`, permissible software licensing, and brand asset restrictions [CLAUDE.md:14-35](), [AGENTS.md:1-88]().

---

## Clean-Room Policy & Reverse Engineering Governance

PdfCraft is built as an independent, clean-room reimplementation of Adobe Acrobat Pro functionality in pure Rust [CLAUDE.md:1](). To maintain legal and architectural integrity, strict black-box principles govern how features are understood and implemented:

- **No Proprietary Inspection:** Contributors and automated agents are strictly prohibited from reading, disassembling, or copying any file or logic inside an Adobe product installation bundle [CLAUDE.md:17-19](), [AGENTS.md:87-88](). Accessing internal directories such as `Contents/Resources/JavaScripts/` is explicitly banned [CLAUDE.md:18]().
- **Permissible References:** Behaviour must be derived exclusively from public specifications (ISO 32000-2, the Arlington data model), public documentation, and clean-room black-box observation notes stored locally [CLAUDE.md:19]().
- **External Oracles:** GPL or AGPL codebases (such as MuPDF, Ghostscript, Poppler, veraPDF, or DSS) cannot be linked or copied; they may only be invoked as separate, external oracle processes during testing [CLAUDE.md:20]().

```mermaid
graph TD
    sub5["External Specifications"] -->|ISO-32000-2| sub6["PdfCraft Engine"]
    sub3["Black-Box Observation"] -->|plan/acrobat/| sub6
    sub1["Adobe Bundles"] -.->|Forbidden| sub2["Codebase"]
    sub3 -.->|Synthetic Fixtures Only| sub6
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [CLAUDE.md:17-21](), [AGENTS.md:87-88]()*

---

## Reliability & Safety Rules: No-Unsafe & No-Panic

Because PdfCraft processes untrusted input streams (PDF files, JavaScript snippets, MCP payloads, configuration settings, and user keystrokes), stability is prioritized above feature velocity [CLAUDE.md:25]().

### Compiler-Enforced Safety
- **Forbid Unsafe Code:** The codebase enforces `#![forbid(unsafe_code)]` across all crates [CLAUDE.md:31]().
- **Error Propagation:** All fallible operations must return a crate-specific `Result` enum and propagate errors using the `?` operator or lenient fallbacks rather than terminating [CLAUDE.md:25]().

### Runtime Safety Directives
- **Panic Prohibition:** Functions must not invoke `unwrap()`, `expect()`, `panic!()`, `unreachable!()`, or `todo!()` unless provably infallible, accompanied by an explanatory comment [CLAUDE.md:26]().
- **Bounds and Indexing:** Direct array indexing or slicing using input-derived numeric offsets is forbidden; collections must use checked access methods (`get`), and strings must be sliced exclusively at valid UTF-8 character boundaries [CLAUDE.md:27]().
- **Arithmetic & Allocations:** Input-derived numeric operations must use checked or saturating arithmetic, guard against division by zero and NaN/infinity casts, cap input-sized allocations, and bound recursion using depth limits or visited sets [CLAUDE.md:28-29]().
- **Concurrency:** Multi-threaded modules must handle lock poisoning gracefully [CLAUDE.md:30](). Every crash discovery requires an accompanying synthetic regression test [CLAUDE.md:32]().

```mermaid
graph TD
    sub7["UntrustedInput"] --> sub8["EngineParser"]
    sub8 -->|CheckedArithmetic| sub9["SafeOperations"]
    sub8 -->|ResultPropagation| sub10["ErrorRecovery"]
    sub9 -->|ForbidUnsafe| sub11["CleanBuild"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [CLAUDE.md:25-32]()*

---

## Asset Tracking & Provenance via `ATTRIBUTION.toml`

Every non-code asset included, shipped, embedded, generated, or displayed must be strictly cataloged [AGENTS.md:9-17](). The single source of truth for provenance, licenses, and file integrity is `ATTRIBUTION.toml` [AGENTS.md:53]().

### Asset Categories in `ATTRIBUTION.toml`
- `[[asset]]`: Files committed or vendored directly in the repository; validated by SHA-256 hash matching [ATTRIBUTION.toml:4]().
- `[[bundled]]`: Files compiled into the binary via Cargo dependencies, matched against `Cargo.lock` versions [ATTRIBUTION.toml:5]().
- `[[fetched]]`: Files retrieved dynamically at build time by task runners, pinned via SHA-256 [ATTRIBUTION.toml:6]().
- `[[build_input]]`: Optional external build inputs (such as the shared `craft-fonts` repository accessed via `CRAFT_FONTS_DIR`) [ATTRIBUTION.toml:7-8]().

### Verification Pipeline
The task runner manages asset compilation and validation:
- `cargo xtask assets --write` automatically regenerates `ATTRIBUTION.md` from `ATTRIBUTION.toml` [ATTRIBUTION.md:3]().
- `cargo xtask assets` acts as a quality gate (enforced inside `cargo xtask ci`), failing if any asset lacks provenance, fails hash verification, uses an unapproved license, or lists Adobe as an author [AGENTS.md:61-66]().

```mermaid
graph TD
    sub12["ATTRIBUTION.toml"] -->|cargo-xtask-assets-write| sub13["ATTRIBUTION.md"]
    sub12 -->|cargo-xtask-assets| sub14["CI-Gate-Validation"]
    sub14 -->|Hash-Match-Check| sub15["BuildPipeline"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [ATTRIBUTION.toml:1-12](), [AGENTS.md:51-68](), [ATTRIBUTION.md:3]*

---

## Licensing & Brand Governance

### Code and Data Licensing
- **Codebase License:** Source code is dual-licensed under the MIT License or the Apache License, Version 2.0 (`LICENSE-MIT`, `LICENSE-APACHE`) [NOTICE:3-4]().
- **Third-Party Allowlist:** Licenses for bundled or fetched assets are restricted to open-source or permissive terms (ISC, MIT, BSD-2-Clause, BSD-3-Clause, OFL-1.1, CC0-1.0, CC-BY-4.0) [AGENTS.md:34-38]().
- **Adobe Data Exception:** The only allowed Adobe-authored materials are non-visual technical data required for core PDF compatibility: bundled CMap resources (BSD-3-Clause) and standard-14 font metrics/encoding tables embedded in the parser stack [AGENTS.md:26-29](). Visual assets or fonts from Adobe products are strictly prohibited [AGENTS.md:19-23]().

### Brand Asset Restrictions
- **ArtCraft Marks:** The ArtCraft name, wordmark, and logos stored under `docs/brand/` are proprietary trademarks of the ArtCraft Team and are **not** open source [README.md:74](), [docs/brand/LICENSE-brand.txt:1-5]().
- **Usage Limits:** They carry the manifest identifier `LicenseRef-Storyteller-Trademark` and may only be used unmodified within official copies or builds of PdfCraft to attribute the project [AGENTS.md:40](), [docs/brand/LICENSE-brand.txt:8-16]().
- **Fork Requirements:** Forks and modified community distributions must remove or replace the ArtCraft brand assets and rename the application away from ArtCraft [README.md:74](), [docs/brand/LICENSE-brand.txt:30-36]().

```mermaid
graph TD
    sub16["RepositoryFiles"] -->|CodeFiles| sub17["MIT-OR-Apache-2.0"]
    sub16 -->|BrandAssets| sub18["LICENSE-brand.txt"]
    sub16 -->|ThirdPartyIcons| sub19["ISC-OFL-Permissive"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:74](), [AGENTS.md:34-40](), [docs/brand/LICENSE-brand.txt:1-42]()*

---

# Page: PDF Core Stack

# PDF Core Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/content/src/lib.rs](crates/content/src/lib.rs)
- [crates/cos/src/document.rs](crates/cos/src/document.rs)
- [crates/cos/src/lib.rs](crates/cos/src/lib.rs)
- [crates/cos/src/writer.rs](crates/cos/src/writer.rs)
- [crates/cos/tests/writer.rs](crates/cos/tests/writer.rs)
- [crates/export/src/lib.rs](crates/export/src/lib.rs)
- [crates/export/src/zip.rs](crates/export/src/zip.rs)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/ocr/src/lib.rs](crates/ocr/src/lib.rs)
- [crates/preflight/src/lib.rs](crates/preflight/src/lib.rs)

</details>



The PDF Core Stack forms the low-level foundation of PdfCraft, implementing the fundamental data structures, parsing algorithms, and specifications defined in ISO 32000-2. These layers handle the raw byte representation of PDF files, turning them into structured object graphs, decoding compressed or encrypted streams, computing text and page geometry, and parsing content streams. Higher-level document feature crates depend directly on this stack.

---

## 2.1 COS Object Layer & Parsing

The COS (Carousel Object System) layer, housed in `pdfcraft-cos`, provides the core document and object model (`Document`, `Object`, `Dict`, `Stream`, `ObjRef`) [crates/cos/src/document.rs:88-112, crates/cos/src/lib.rs:21]. It features a tolerant parser that recovers from damaged cross-reference chains and syntax errors, populating a repair log (`Document::open`) [crates/cos/src/document.rs:156-172]. Edits are maintained in a copy-on-write overlay, providing cheap snapshots for undo/redo workflows without modifying original file bytes [crates/cos/src/document.rs:1-7, crates/cos/src/document.rs:88-96].

For details, see [COS Object Layer & Parsing](#2.1).

Sources: [crates/cos/src/document.rs:1-173](), [crates/cos/src/lib.rs:1-46]()

---

## 2.2 Filters & Encryption

PDF streams are frequently encoded using compression filters (Flate, LZW, ASCIIHex, ASCII85, RunLength) and secured via encryption handlers. The stack delegates stream decoding to `pdfcraft-filters` (inclusive of fuzz targets) and manages standard security handlers (RC4 and AES implementations) via `pdfcraft-crypt`, integrated directly into document loading and serialization pipelines [crates/cos/src/lib.rs:23-24].

For details, see [Filters & Encryption](#2.2).

Sources: [crates/cos/src/lib.rs:1-46]()

---

## 2.3 Fonts & Text Metrics

Text rendering and layout rely on `pdfcraft-fonts`, which manages standard 14 Type 1 font metrics, WinAnsi and custom encodings, character substitution tables, and font embedding structures. It also incorporates script handling and optional build inputs (`craft-fonts`) to ensure consistent glyph layout and subsetting during content generation.

For details, see [Fonts & Text Metrics](#2.3).

Sources: [crates/ocr/src/lib.rs:15-15]()

---

## 2.4 Rendering & Text Extraction

Built on top of the COS and content stream layers, `pdfcraft-content` parses page content streams into structured operator lists while preserving source spans [crates/content/src/lib.rs:1-26]. The `pdfcraft-model` crate projects typed views over the PDF object graph (such as resolving inherited page attributes like `/MediaBox`, `/CropBox`, and `/Rotate`) [crates/model/src/lib.rs:1-104], while rendering pipelines and text extraction rely heavily on vendored rendering engines (`hayro`).

For details, see [Rendering & Text Extraction](#2.4).

Sources: [crates/content/src/lib.rs:1-142](), [crates/model/src/lib.rs:1-104]()

---

## 2.5 Vendored Dependencies (hayro, lopdf)

PdfCraft vendors specific external libraries under `vendor/` to apply critical local patches—particularly fixes for stack overflows on cyclic page trees, performance enhancements in `hayro-interpret`, `hayro-syntax`, and `hayro-jbig2`, and compatibility adjustments in `lopdf`. These patches are maintained locally to ensure stability and deterministic execution.

For details, see [Vendored Dependencies (hayro, lopdf)](#2.5).

Sources: [crates/cos/tests/writer.rs:136-141]()

---

## Core Stack Architecture and Code Entities

The following diagram bridges natural language concepts of the core stack to their concrete implementation crates and data structures in the codebase.

Title: "Core Stack Entity Mapping"
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["COS Object Model"]
        B["Content Stream Parsing"]
        C["Page & Geometry Model"]
        D["Encryption & Filters"]
    end

    subgraph CodeSpace["Code Entity Space"]
        E["pdfcraft_cos::Document" --- crates/cos/src/document.rs:88]
        F["pdfcraft_content::Op" --- crates/content/src/lib.rs:17]
        G["pdfcraft_model::Page" --- crates/model/src/lib.rs:12]
        H["pdfcraft_crypt::SecurityHandler" --- crates/cos/src/document.rs:102]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [crates/cos/src/document.rs:88-112](), [crates/content/src/lib.rs:15-26](), [crates/model/src/lib.rs:11-16]()

---

## Document Mutation and Saving Flow

Title: "Incremental and Full Save Execution Path"
```mermaid
graph TD
    I["Document::open" --- crates/cos/src/document.rs:158] --> J["Document Mutated in Overlay" --- crates/cos/src/document.rs:96]
    J --> K{"Full Save Required?" --- crates/cos/src/document.rs:108}
    K -->|Yes| L["pdfcraft_cos::writer::write_full" --- crates/cos/src/writer.rs:179]
    K -->|No| M["pdfcraft_cos::writer::write_incremental" --- crates/cos/src/writer.rs:175]
    L --> N["Garbage-Collected Output Bytes" --- crates/cos/src/writer.rs:6-7]
    M --> O["Appended Incremental Bytes" --- crates/cos/src/writer.rs:4-5]
```
Sources: [crates/cos/src/document.rs:88-112](), [crates/cos/src/writer.rs:1-180]()

---

# Page: COS Object Layer & Parsing

# COS Object Layer & Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/content/src/lib.rs](crates/content/src/lib.rs)
- [crates/cos/src/document.rs](crates/cos/src/document.rs)
- [crates/cos/src/lib.rs](crates/cos/src/lib.rs)
- [crates/cos/src/parser.rs](crates/cos/src/parser.rs)
- [crates/cos/src/writer.rs](crates/cos/src/writer.rs)
- [crates/cos/tests/writer.rs](crates/cos/tests/writer.rs)
- [crates/export/src/lib.rs](crates/export/src/lib.rs)
- [crates/export/src/zip.rs](crates/export/src/zip.rs)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/ocr/src/lib.rs](crates/ocr/src/lib.rs)
- [crates/preflight/src/lib.rs](crates/preflight/src/lib.rs)

</details>



## Purpose and Scope
`pdfcraft-cos` forms the low-level PDF object layer (Layer 1) of PdfCraft. It implements the core COS (Carousel Object System) document and object model, a robust tolerant parser capable of handling real-world file damage, a cross-reference (xref) subsystem supporting classic tables and compressed streams, and dual writing pathways for incremental updates and full garbage-collected rewrites. In PdfCraft's architecture, the PDF object graph serves directly as the foundational document model.

Sources: `[crates/cos/src/lib.rs:1-11]()`

---

## Document Model & Copy-on-Write Overlay

The `Document` struct manages lazy object loading, thread-local re-entrancy tracking, and a copy-on-write overlay map (`overlay`) that records edits without modifying the underlying immutable byte buffer (`data`). Because `Document` is cheap to `Clone` (sharing underlying `Arc` allocations for raw bytes, cross-reference entries, and caches), background threads and undo/redo snapshot systems can safely hold document snapshots while the main UI thread continues editing.

### Key Data Structures
* `Document`: Holds the shared source bytes (`Arc<Vec<u8>>`), xref entries (`BTreeMap<u32, XrefEntry>>`), document trailer dictionary, revision history, and the copy-on-write `overlay`.
* `XrefEntry`: Categorizes object locations into `Free`, `InFile` (byte offset), or `InStream` (object stream index).
* `Slot`: Represents an overlay entry state (`Set` or `Freed`).
* `LoadGuard`: A thread-local recursion guard preventing infinite loops during malformed object stream or length resolutions.

```mermaid
graph TD
    subgraph "Document Code Space"
        Document[Document] --> Data[Arc<Vec<u8>> data]
        Document --> Entries[Arc<BTreeMap<u32, XrefEntry>> entries]
        Document --> Overlay[BTreeMap<u32, Slot> overlay]
        Document --> Cache[Arc<Mutex<HashMap<u32, Arc<Object>>>> cache]
        Document --> ObjStms[Arc<Mutex<HashMap<u32, Arc<ObjStm>>>> objstms]
        
        XrefEntry[XrefEntry enum] --> Free[Free next_generation]
        XrefEntry --> InFile[InFile offset generation]
        XrefEntry --> InStream[InStream stream index]

        Slot[Slot enum] --> SlotSet[Set u16 Arc<Object>]
        Slot --> SlotFreed[Freed u16]
    end
```
Sources: `[crates/cos/src/document.rs:1-112]()`

---

## Tolerant Parser & Lexer

The parser operates directly on byte slices without allocating buffers for skipped regions. It is engineered to withstand real-world PDF corruption by avoiding panics (strict bounds checking) and recovering gracefully from malformed syntax (e.g., junk inside arrays or unterminated structures).

### Lexer & Parsing Mechanics
* `Lexer`: A cursor over document bytes (`data`, `pos`) responsible for whitespace/comment skipping, keyword matching (`eat_keyword`), and regular token reading.
* Depth Limiting: `MAX_DEPTH` (128) bounds recursive dictionary/array nesting to prevent stack overflow attacks.
* Thread-Local Loading: `LOADING` and `LENGTHS` thread-local variables track active indirect length evaluations to resolve cyclic stream dependencies safely.

```mermaid
graph TD
    subgraph "Parser Code Space"
        Input[Bytes Slice] --> LexerInit[Lexer::new]
        LexerInit --> SkipWS[Lexer::skip_ws]
        SkipWS --> InspectByte{Peek Byte}
        
        InspectByte -->|Name b'/'| ParseName[Lexer::name_body]
        InspectByte -->|String b'(' or b'<'| ParseString[literal_string / hex_string]
        InspectByte -->|Dict b'<<'| ParseDict[Lexer::dict_body]
        InspectByte -->|Array b'['| ParseArray[Array Iteration & Tolerant Skip]
        InspectByte -->|Number/Ref| ParseNum[number_or_ref]
        
        ParseArray -->|Err on Item| TolerateJunk[Skip Byte & Continue]
    end
```
Sources: `[crates/cos/src/document.rs:15-55]`, `[crates/cos/src/parser.rs:1-150]()`

---

## Cross-Reference Handling & Object Streams

PDF files track object locations using cross-reference tables or compressed cross-reference streams. `pdfcraft-cos` parses both formats, recording revisions and enabling transparent resolution of objects packed inside compressed object streams (`ObjStm`).

### Cross-Reference Types
* Classic Xref Tables: Plain-text offset listings per object number.
* Xref Streams (PDF 1.5+): Compact binary streams encoding object locations.
* Object Streams (`ObjStm`): Containers packing multiple non-stream objects into a single compressed stream object, reducing file footprint.

| Structure | Role / Representation | Code Reference |
| --- | --- | --- |
| `Revision` | Tracks `xref_offset` and whether the section is a stream. | `[crates/cos/src/document.rs:65-71]()` |
| `XrefEntry` | Distinguishes `Free`, `InFile`, and `InStream` object storage. | `[crates/cos/src/document.rs:58-62]()` |
| `ObjStm` | Caches uncompressed object index and byte offsets within a stream. | `[crates/cos/src/document.rs:74-78]()` |

Sources: `[crates/cos/src/document.rs:58-96]`, `[crates/cos/src/writer.rs:156-168]()`

---

## Serialization & Incremental/Full Writers

Document persistence is handled by the serialization and writing engine, supporting both incremental updates and full garbage-collected rewrites.

### Writing Pathways
* `write_incremental`: Appends newly edited/added objects to the end of the file, writes a new cross-reference section/stream containing a `/Prev` pointer, and leaves original bytes completely untouched. This preserves existing digital signatures.
* `write_full`: Performs a "Save As" operation. It traverses all objects reachable from the document root/trailer, renumbers them densely, strips unreferenced objects (garbage collection), and optionally packs non-stream objects into compressed object streams according to `SaveOptions`.
* `serialize`: Deterministically converts COS `Object` instances (Null, Bool, Int, Real, String, Name, Array, Dict, Stream, Ref) into valid PDF byte sequences.

```mermaid
graph TD
    subgraph "Writing & Serialization Data Flow"
        Doc[Document State] --> CheckSave{Save Mode}
        
        CheckSave -->|Incremental| Incr[writer::write_incremental]
        CheckSave -->|Full / GC| Full[writer::write_full]
        
        Incr --> AppendBytes[Append Modified Objects to File Bytes]
        AppendBytes --> AppendXref[Append New Xref Section / Stream with Prev]
        
        Full --> TraverseReachable[Collect Objects Reachable from Trailer]
        TraverseReachable --> Renumber[Dense Renumbering & GC]
        Renumber --> PackObjStm{SaveOptions::object_streams}
        PackObjStm -->|Enabled| CompressStms[Pack into ObjStm & XRef Stream]
        PackObjStm -->|Disabled| ClassicTable[Write Classic Xref Table]
        
        CompressStms --> SerializeAll[writer::serialize]
        ClassicTable --> SerializeAll
    end
```
Sources: `[crates/cos/src/writer.rs:1-180]()`, `[crates/cos/tests/writer.rs:1-88]()`

---

# Page: Filters & Encryption

# Filters & Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/a11y/src/alt.rs](crates/a11y/src/alt.rs)
- [crates/crypt/src/aes_cbc.rs](crates/crypt/src/aes_cbc.rs)
- [crates/crypt/src/lib.rs](crates/crypt/src/lib.rs)
- [crates/filters/src/flate.rs](crates/filters/src/flate.rs)
- [crates/filters/src/lib.rs](crates/filters/src/lib.rs)
- [crates/js/src/lib.rs](crates/js/src/lib.rs)
- [crates/js/src/tests.rs](crates/js/src/tests.rs)
- [crates/optimize/src/images.rs](crates/optimize/src/images.rs)
- [xtask/src/fuzz.rs](xtask/src/fuzz.rs)
- [xtask/src/gates.rs](xtask/src/gates.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/parity.rs](xtask/src/parity.rs)
- [xtask/src/version.rs](xtask/src/version.rs)

</details>



## Purpose & Scope

This page documents the low-level data transformation and security layers of PdfCraft, implemented across two standalone crates: `pdfcraft-filters` (`L0`) and `pdfcraft-crypt` (`L0`). 

`pdfcraft-filters` provides ISO 32000-2 §7.4 stream decoders and encoders with built-in decompression-bomb protection, tolerant error recovery, and predictor support. `pdfcraft-crypt` implements the PDF Standard Security Handler (ISO 32000-2 §7.6) supporting Revisions 2 through 6 (RC4-40, RC4-128, AES-128, and AES-256), handling authentication, permission enforcement, and object-level key derivation. Additionally, this page covers the mutation fuzzing harness in `xtask/src/fuzz.rs` used to test robustness against malformed streams and encrypted inputs.

Sources: `[crates/filters/src/lib.rs:1-15](), [crates/crypt/src/lib.rs:1-14](), [xtask/src/fuzz.rs:1-20]()`

---

## Stream Codecs (`pdfcraft-filters`)

The `pdfcraft-filters` crate operates as a zero-unsafe (`#[forbid(unsafe_code)]`), standalone library (`L0`) responsible for decoding and encoding PDF content streams and embedded files.

### Filter Categories and Dispatch

PDF streams specify transformation chains via the `/Filter` entry (and optional `/DecodeParms`). The `Filter` enum classifies filters into decodable general-purpose algorithms and unported proprietary image or crypt codecs (`[crates/filters/src/lib.rs:25-88]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Filter Dispatcher"] --> B["General-Purpose Codecs"]
        A --> C["Image & Crypt Codecs"]
    end
    subgraph "Code Entity Space"
        B --> D["flate::decode(crates/filters/src/flate.rs)"]
        B --> E["lzw::decode"]
        B --> F["asciihex::decode"]
        B --> G["ascii85::decode"]
        B --> H["runlength::decode"]
        C --> I["Filter::Unsupported (crates/filters/src/lib.rs)"]
    end
```
Sources: `[crates/filters/src/lib.rs:25-88](), [crates/filters/src/flate.rs:24-34]()`

### FlateDecode & Robustness Quirk Handling

`FlateDecode` wraps zlib (RFC 1950) and raw deflate (RFC 1951) streams (`[crates/filters/src/flate.rs:1-34]()`). Real-world PDF producers frequently omit or corrupt the trailing Adler-32 checksum, or omit the 2-byte zlib header entirely. The decoder (`flate::decode`) implements fallback logic:
1. Validates the RFC 1950 header (`CM = 8`, `CINFO <= 7`, FCHECK rule) (`[crates/filters/src/flate.rs:18-22]()`).
2. Attempts raw inflate on the payload after the zlib header (`[crates/filters/src/flate.rs:27]()`).
3. Falls back to treating the entire input as raw deflate if the header verification was a false positive (`[crates/filters/src/flate.rs:29]()`).
4. Ignores trailing garbage after the deflate stream end (`[crates/filters/src/flate.rs:105-108]()`).

Sources: `[crates/filters/src/flate.rs:1-108]()`

### Decompression-Bomb Defense & Tolerant Decoding

To prevent memory exhaustion attacks (zip bombs), every decompression function accepts a `max_output` byte limit (`[crates/filters/src/lib.rs:141-151]()`, `[crates/filters/src/flate.rs:36-67]()`). If output size exceeds `max`, a `FilterError::LimitExceeded` is returned (`[crates/filters/src/lib.rs:113-114](), [crates/filters/src/flate.rs:52-54]()`).

Tolerant decoding (`decode_tolerant`) captures partial outputs on corruption errors (`FilterError::Corrupt`), allowing downstream parsers to recover partial page contents or corrupted streams in accordance with standard PDF reader resilience expectations (`[crates/filters/src/lib.rs:149-170]()`).

Sources: `[crates/filters/src/lib.rs:110-170](), [crates/filters/src/flate.rs:36-67]()`

---

## Security Handler & Cryptography (`pdfcraft-crypt`)

The `pdfcraft-crypt` crate implements the PDF Standard Security Handler (ISO 32000-2 §7.6) completely independently of the COS object model (`[crates/crypt/src/lib.rs:1-14]()`).

### Security Handler Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Security Handler"] --> B["Password Authentication"]
        A --> C["Key Derivation"]
        A --> D["Stream / String Decryption"]
    end
    subgraph "Code Entity Space"
        B --> E["SecurityHandler::open(crates/crypt/src/lib.rs)"]
        C --> F["owner_key_r4 / user_key_r4 / key_r6"]
        D --> G["aes_cbc_decrypt (crates/crypt/src/aes_cbc.rs)"]
        D --> H["rc4 (crates/crypt/src/rc4.rs)"]
    end
```
Sources: `[crates/crypt/src/lib.rs:1-25](), [crates/crypt/src/aes_cbc.rs:1-5]()`

### Authentication & Revision Support

`SecurityHandler::open` processes the `/Encrypt` dictionary and trailer `/ID` (`[crates/crypt/src/lib.rs:136-177]()`):
- **Revision 2 & 3:** 40-bit to 128-bit RC4 encryption.
- **Revision 4:** Crypt filters (`/CF`, `/CFM`) supporting `Identity`, `V2` (RC4), and `AESV2` (AES-128-CBC) (`[crates/crypt/src/lib.rs:42-53, 152-163]()`).
- **Revision 5 & 6:** AES-256 (PDF 2.0) using SHA-256, SHA-384, and SHA-512 derivations with SASL password normalization (`[crates/crypt/src/lib.rs:164-173]()`).

Owners are authenticated first (falling back to user password authentication) (`[crates/crypt/src/lib.rs:146-173]()`). For Revisions 2–4, successful owner authentication recovers the underlying user password via `recovered_user_password()` (`[crates/crypt/src/lib.rs:183-188]()`).

Sources: `[crates/crypt/src/lib.rs:136-198]()`

### AES-CBC Tolerance

`aes_cbc_decrypt` and `aes_cbc_encrypt` handle AES cipher block chaining (`[crates/crypt/src/aes_cbc.rs:1-89]()`). In accordance with viewer behavior, decryption is tolerant: trailing partial blocks are ignored, and invalid PKCS#5 padding leaves data unpadded rather than raising a hard error (`[crates/crypt/src/aes_cbc.rs:3-5, 82-88]()`).

Sources: `[crates/crypt/src/aes_cbc.rs:1-89]()`

---

## Fuzzing & Robustness Infrastructure (`xtask/src/fuzz.rs`)

The workspace includes a custom mutation fuzzer (`cargo xtask fuzz`) designed to test parser, filter, and encryption robustness (`[xtask/src/fuzz.rs:1-20]()`).

### Mutation Engine & Execution Flow

The fuzzer utilizes a deterministic `xorshift64*` RNG (`[xtask/src/fuzz.rs:35-49]()`) to mutate synthetic and corpus PDF seeds (`[xtask/src/fuzz.rs:88-141, 149-172]()`). Mutations include bit flips, token splicing (`[xtask/src/fuzz.rs:53-86]()`), chunk deletion/duplication, and internal stream body corruption (`[xtask/src/fuzz.rs:128-137]()`).

Each mutated file is written to `fuzz-out/work/` and executed in a child process running `pdfcraft-cli check-one <file> --edit` with a strict timeout (`[xtask/src/fuzz.rs:3-12]()`). The check process exercises:
- Document opening and COS object parsing.
- Stream decoding through `pdfcraft-filters`.
- Document rendering and text extraction.
- Incremental and full save cycles (`[xtask/src/fuzz.rs:6-7]()`).

Crashes (panics outside safety nets, aborts, stack overflows, signals) are minimized and stored in `fuzz-out/findings/` with JSON diagnostic metadata (`[xtask/src/fuzz.rs:9-12]()`).

Sources: `[xtask/src/fuzz.rs:1-172]()`

---

# Page: Fonts & Text Metrics

# Fonts & Text Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [crates/fonts/Cargo.toml](crates/fonts/Cargo.toml)
- [crates/fonts/README.md](crates/fonts/README.md)
- [crates/fonts/src/encodings.rs](crates/fonts/src/encodings.rs)
- [crates/fonts/src/lib.rs](crates/fonts/src/lib.rs)
- [crates/fonts/src/pdf.rs](crates/fonts/src/pdf.rs)
- [crates/fonts/src/script.rs](crates/fonts/src/script.rs)
- [crates/ui-egui/src/fill_sign.rs](crates/ui-egui/src/fill_sign.rs)
- [crates/ui-egui/tests/fill_sign.rs](crates/ui-egui/tests/fill_sign.rs)

</details>



## Purpose and Scope

This page covers the technical implementation of **`pdfcraft-fonts`** (`pdfcraft-fonts`), the Layer L2 crate responsible for font metrics, single-byte text encodings, text wrapping, and glyph outline generation [crates/fonts/src/lib.rs:1-12](), [crates/fonts/README.md:1-4](). It details how PdfCraft manages fallback typography for generated appearance streams (such as annotations and form fields), processes WinAnsi and standard PDF encodings, handles typed script signatures via `skrifa` [crates/fonts/src/script.rs:1-8](), parses embedded PDF font dictionaries and CMaps [crates/fonts/src/pdf.rs:1-7](), and integrates the optional `craft-fonts` build input for Japanese typography [crates/fonts/README.md:14-26]().

---

## 1. Crate Architecture & Module Layout

The `pdfcraft-fonts` crate is structured into discrete modules handling standalone approximations, character encodings, script rendering, and complex PDF font parsing. 

```mermaid
graph TD
  subcode["Code Entity Space: pdfcraft-fonts"]
    Lib["crates/fonts/src/lib.rs<br/>helvetica_width, wrap, win_ansi, literal"]
    Encodings["crates/fonts/src/encodings.rs<br/>WIN_ANSI, MAC_ROMAN, STANDARD, NAMES"]
    Script["crates/fonts/src/script.rs<br/>japanese_glyph, script_outline, skrifa"]
    PdfMetrics["crates/fonts/src/pdf.rs<br/>Metrics, parse_cmap, unicode_map"]
    Craft["crates/fonts/src/craft.rs<br/>CRAFT_FONTS, CraftFont, document_japanese_font"]
  end

  Lib --> Encodings
  Script --> Craft
  PdfMetrics --> Lib

  classDef default stroke:#333,stroke-width:2px;
```
*Figure 1: Architectural layering of `pdfcraft-fonts` modules.*

Sources: [crates/fonts/src/lib.rs:8-13](), [crates/fonts/src/encodings.rs:1-36](), [crates/fonts/src/script.rs:1-6](), [crates/fonts/src/pdf.rs:1-10]()

---

## 2. Metric Approximations and Text Wrapping

For generated appearance streams where full vendor metric files are unavailable or unnecessary (such as form field defaults and comment boxes), PdfCraft uses character-class approximations of Helvetica/Arial proportions [crates/fonts/README.md:7-9]().

The function `helvetica_width` computes the approximate advance of string `s` at a given point `size` [crates/fonts/src/lib.rs:16-35]():

```rust
pub fn helvetica_width(s: &str, size: f64) -> f64 {
    let units: f64 = s
        .chars()
        .map(|c| match c {
            ' ' | 'i' | 'j' | 'l' | '\'' | '!' | '|' | '.' | ',' | ':' | ';' | 'I' => 260.0,
            'f' | 't' | 'r' | '(' | ')' | '[' | ']' | '/' | '-' | '"' => 333.0,
            'm' => 833.0,
            'w' => 722.0,
            'M' => 833.0,
            'W' => 944.0,
            'J' | 'c' | 'k' | 's' | 'v' | 'x' | 'y' | 'z' => 500.0,
            '0'..='9' | 'a'..='z' | '$' | '#' | '?' | '_' => 556.0,
            'A'..='Z' => 680.0,
            '@' => 1015.0,
            _ if c.is_whitespace() => 260.0,
            _ => 584.0,
        })
        .sum();
    units * size / 1000.0
}
```

Greedy line breaking (`wrap`) utilizes `helvetica_width` to split paragraphs on newlines and wrap words within a specified point `width` [crates/fonts/src/lib.rs:39-62](). Words longer than the line constraint are forcefully split by character [crates/fonts/src/lib.rs:52-57]().

Sources: [crates/fonts/src/lib.rs:16-62](), [crates/fonts/README.md:7-10]()

---

## 3. Encodings and WinAnsi Support

PDF generation requires mapping Unicode code points into specific byte representations. PdfCraft implements WinAnsiEncoding (ISO 32000-2 Annex D) via `win_ansi`, which converts unmappable characters to `?` [crates/fonts/src/lib.rs:64-86]().

```rust
pub fn win_ansi(s: &str) -> Vec<u8> {
    s.chars()
        .map(|c| match c {
            '\u{20}'..='\u{7e}' => c as u8,
            '\u{a0}'..='\u{ff}' => c as u32 as u8,
            '€' => 0x80,
            '‚' => 0x82,
            '„' => 0x84,
            '…' => 0x85,
            '‘' => 0x91,
            '’' => 0x92,
            '“' => 0x93,
            '”' => 0x94,
            '•' => 0x95,
            '–' => 0x96,
            '—' => 0x97,
            '™' => 0x99,
            '\t' => b' ',
            _ => b'?',
        })
        .collect()
}
```

The `encodings.rs` module provides static lookup tables for `WIN_ANSI`, `MAC_ROMAN`, `STANDARD` encodings, and a glyph name mapping table `NAMES` linking standard PDF glyph names to Unicode code points [crates/fonts/src/encodings.rs:1-173](). To embed binary sequences safely into PDF content streams, `literal` formats byte arrays into literal strings `(...)` with proper delimiter escaping [crates/fonts/src/lib.rs:88-102]().

Sources: [crates/fonts/src/lib.rs:64-102](), [crates/fonts/src/encodings.rs:1-173](), [crates/fonts/README.md:11-12]()

---

## 4. Script Handling and Outline Extraction

Interactive features like Fill & Sign require rendering user-drawn signatures or typed script text into vector paths. PdfCraft integrates the `skrifa` crate to parse TrueType font structures and extract bounded outlines [crates/fonts/src/script.rs:1-7]().

```mermaid
graph TD
  subcode["Code Entity Space: Script & Glyph Rendering"]
    InputText["text: &str"] --> CheckLimit["MAX_SIGNATURE_CHARS: 256"]
    CheckLimit --> FontRefEval["FontRef::new(FONT)<br/>crates/fonts/src/script.rs:174"]
    FontRefEval --> CharmapEval["font.charmap().map(ch)"]
    CharmapEval --> OutlineGet["font.outline_glyphs().get(gid)"]
    OutlineGet --> Pen["Flatten::new(scale)<br/>impl OutlinePen"]
    Pen --> GlyphDraw["glyph.draw(..., &mut pen)"]
    GlyphDraw --> ResultStruct["ScriptOutline / GlyphOutline"]
  end

  classDef default stroke:#333,stroke-width:2px;
```
*Figure 2: Data flow for converting character sequences into bounded `ScriptOutline` vectors.*

The flattening pen (`Flatten`) converts quadratic and cubic Bézier segments into sequences of line points up to a hard safety limit (`max_points = 262_144` for script outlines, `4096` for individual Japanese glyphs) to protect against malformed font payloads [crates/fonts/src/script.rs:50-125](), [crates/fonts/src/script.rs:184]().

Sources: [crates/fonts/src/script.rs:1-187]()

---

## 5. Optional Build Input: `craft-fonts`

Font assets such as Japanese OpenType faces are excluded from the main repository due to size and licensing policies, residing instead in the external repository `storytold/craft-fonts` [CLAUDE.md:16](), [AGENTS.md:71-72]().

```mermaid
graph TD
  subcode["Code Entity Space: craft-fonts Integration"]
    BuildScript["crates/fonts/build.rs"] --> CheckEnv["CRAFT_FONTS_DIR environment variable"]
    CheckEnv -->|Present| EmbedFonts["Embeds Shippori Mincho & BIZ UDPGothic bytes"]
    CheckEnv -->|Absent| EmptyConst["CRAFT_FONTS = empty slice"]
    EmbedFonts --> DocumentFont["document_japanese_font()"]
    EmbedFonts --> UiFonts["ui_japanese_fonts()"]
    EmptyConst --> NoFontErr["GlyphError::NoFont"]
  end

  classDef default stroke:#333,stroke-width:2px;
```
*Figure 3: Conditional embedding of optional `craft-fonts` assets during compilation.*

When `CRAFT_FONTS_DIR=<checkout>` is specified at compile time, `build.rs` embeds the font binaries into `CRAFT_FONTS` [crates/fonts/README.md:14-17](). If absent, `japanese_glyph` returns `GlyphError::NoFont`, allowing the editor to fail gracefully with a descriptive notification [crates/fonts/README.md:17-22]().

Sources: [crates/fonts/README.md:14-26](), [CLAUDE.md:16](), [AGENTS.md:71-73]()

---

## 6. PDF Font Embedding & Metrics Parsing

Content editing, text extraction, and redaction require parsing existing font dictionaries within a PDF document object model (`pdfcraft-cos`) [crates/fonts/src/pdf.rs:1-10](). 

The `Metrics` struct extracts code maps, width arrays, bounding information, and styling flags from font descriptors [crates/fonts/src/pdf.rs:29-59]():

```rust
pub struct Metrics {
    codes: Codes,
    first: u32,
    widths: Vec<f64>,
    cid_widths: HashMap<u32, f64>,
    cid_ranges: Vec<(u32, u32, f64)>,
    cid_map: Vec<(u32, u32, u32)>,
    default: f64,
    std14: Option<Std14>,
    pub scale: f64,
    pub ascent: f64,
    pub descent: f64,
    pub composite: bool,
    unicode: HashMap<u32, String>,
    pub base_font: String,
    pub subset: bool,
    pub bold: bool,
    pub italic: bool,
    code_len: usize,
}
```

Embedded CMap streams (`parse_cmap`) extract code space ranges (`begincodespacerange`) and character ID mappings (`begincidrange`, `begincidchar`) to resolve text encodings for composite fonts [crates/fonts/src/pdf.rs:92-136](). Helper methods also automatically detect bold and italic stylistic variants from `/BaseFont` strings and descriptor flags [crates/fonts/src/pdf.rs:83-90](), [crates/fonts/src/pdf.rs:167-170]().

Sources: [crates/fonts/src/pdf.rs:1-186]()

---

# Page: Rendering & Text Extraction

# Rendering & Text Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/render/src/inspect.rs](crates/render/src/inspect.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/raster.rs](crates/render/src/raster.rs)
- [crates/render/src/text.rs](crates/render/src/text.rs)
- [crates/ui-egui/tests/xfa.rs](crates/ui-egui/tests/xfa.rs)
- [vendor/README.md](vendor/README.md)
- [vendor/hayro-syntax/src/filter/lzw_flate.rs](vendor/hayro-syntax/src/filter/lzw_flate.rs)
- [vendor/hayro-syntax/src/object/stream.rs](vendor/hayro-syntax/src/object/stream.rs)
- [vendor/hayro/src/renderer.rs](vendor/hayro/src/renderer.rs)

</details>



The `pdfcraft-render` crate provides page rasterization, document metadata and structure inspection, and reading-order text extraction. It serves as the bridge between raw PDF document bytes and the user interface (`pdfcraft-ui-egui`) or automation layers. Per architectural design (ADR-0004), rasterization is currently bootstrapped via the `hayro` crate (`hayro-interpret` and `vello_cpu`), while document inspection relies on `lopdf`. These underlying bootstrap engines are isolated behind the public API of `pdfcraft-render` so that future internal migrations remain transparent to the rest of the workspace [crates/render/src/lib.rs:1-8]().

---

## Architecture & Public Facade

The crate is organized into three primary internal modules exposed through a unified public API:
- `raster`: Background worker pool and thread-safe page rendering (`RenderPool`, `RenderRequest`, `RenderedPage`) [crates/render/src/raster.rs:1-10, crates/render/src/lib.rs:11-23]().
- `inspect`: Tolerant document and page structural inspection (`DocInfo`, `PageInfo`, `Annotation`, `Field`, `Layer`, `Xfa`) [crates/render/src/inspect.rs:1-6, crates/render/src/lib.rs:15-18]().
- `text`: Glyph extraction, baseline clustering, and text search (`PageText`, `TextGlyph`) [crates/render/src/text.rs:1-10, crates/render/src/lib.rs:13-22]().

Errors encountered during document loading or parsing are encapsulated in `OpenError` [crates/render/src/lib.rs:24-35]().

```
Sources: crates/render/src/lib.rs:1-36, crates/render/src/raster.rs:1-10, crates/render/src/inspect.rs:1-6, crates/render/src/text.rs:1-10
```

---

## Rasterization Pipeline & Thread Pool

Page rendering is managed by `RenderPool`, which owns background worker threads. Each worker parses the shared document bytes lazily and maintains an isolated render cache [crates/render/src/raster.rs:3-5]().

### Configuration & Requests
- `RenderConfig`: Stores document-level rendering settings, including user/owner passwords (`RenderConfig::password`), optional content group (OCG) layer visibility overrides (`RenderConfig::layers`), and comment visibility toggles (`RenderConfig::hide_comments`) [crates/render/src/raster.rs:41-55]().
- `RenderRequest`: Specifies the target page index, `RequestKind` (`Pixels` or `Text`), optional `Tile` coordinates for tiled rendering, pixel scale (`scale`), and a monotonic `tag` to drop stale frames (e.g., after a zoom event) [crates/render/src/raster.rs:63-91]().
- Limits: `MAX_SIDE` (8,192 pixels) and `MAX_PIXELS` (64 million pixels) bound output frame allocations against extreme zoom levels or malformed inputs [crates/render/src/raster.rs:57-60, 107-116]().

### Robustness & Panic Containment
Every page render execution is wrapped in `std::panic::catch_unwind` using `AssertUnwindSafe` [crates/render/src/raster.rs:7-9, 127-139](). If a malformed or adversarial PDF triggers a panic within the upstream renderer, `render_page` catches the unwind, returns a `RenderedPage` with `error` populated, and allows the worker thread to rebuild its parser and cache state without poisoning the application [crates/render/src/raster.rs:7-9, 93-105, 127-139]().

Diagram: Raster Pipeline Execution & Worker Boundaries
```mermaid
graph TD
    UI["PdfCraftApp (pdfcraft-ui-egui)"] -->|"RenderRequest"| RP["RenderPool (raster.rs)"]
    RP -->|"Channel Send"| W["Worker Thread"]
    W -->|"catch_unwind"| RPAG["render_page (raster.rs)"]
    RPAG -->|"Lazy Parse"| PDF["hayro::hayro_syntax::Pdf"]
    PDF -->|Render / Text| HRES["hayro Renderer / text::extract_page"]
    HRES -->|"RenderedPage / Error"| UI
    
    subgraph "Natural Language Space to Code Entity Space"
        UI -->|"User Zoom/Pan"| RP
        W -->|"Fault Isolation"| RPAG
    end
```
Sources: crates/render/src/raster.rs:1-162, crates/render/src/lib.rs:1-36

---

## Document Inspection Engine

The `inspect` module provides structural metadata for panels and workspace tools without demanding full pixel rasterization [crates/render/src/inspect.rs:1-5](). Inspection is strictly *tolerant*: if `lopdf` encounters a syntax error while inspecting structural objects on a file that `hayro` can successfully render, the inspection panels remain empty while preserving detailed warning messages in `DocInfo::warnings` [crates/render/src/inspect.rs:4-5, 51]().

### Key Structures
- `DocInfo`: Aggregates document-level metadata (`title`, `author`, `pdf_version`, `file_size`, `encrypted`, `tagged`, `has_javascript`), along with collections of `PageInfo`, `OutlineItem`, `Annotation`, `Field`, `Link`, `Layer`, `FontInfo`, and `Attachment` [crates/render/src/inspect.rs:28-52]().
- `Xfa`: Identifies forms containing XML Forms Architecture payloads (`Xfa::Static` vs `Xfa::Dynamic`), ensuring users are notified when data resides in XFA streams rather than standard interactive fields [crates/render/src/inspect.rs:41-42, 54-63]() (tested in `crates/ui-egui/tests/xfa.rs:1-82` [crates/ui-egui/tests/xfa.rs:1-81]()).
- `PageInfo`: Stores dimensions, 1-based page `label` strings, `crop` boxes, and `rotation` values (0, 90, 180, 270 degrees) [crates/render/src/inspect.rs:66-76](). It provides coordinate mapping functions between view space and PDF user space (`PageInfo::view_to_user`, `PageInfo::user_to_view`, `PageInfo::view_rect_to_quad`) [crates/render/src/inspect.rs:78-117]().
- `Annotation`: Tracks interactive annotations (`subtype`, `author`, `contents`, `name`, `in_reply_to`, `rect`, `color`, `state`, `quads`, `locked`, `intent`) supporting threaded replies and review states [crates/render/src/inspect.rs:143-172]().

```
Sources: crates/render/src/inspect.rs:1-199, crates/ui-egui/tests/xfa.rs:1-82
```

---

## Reading-Order Text Extraction

Text extraction is handled by `text.rs`, which implements a custom hayro `Device` intercepting glyph drawing operations [crates/render/src/text.rs:1-16](). 

### Data Structures & Algorithms
- `TextGlyph`: Encapsulates a decoded string fragment and its bounding box `rect` in page view space (points, origin top-left, y-down) [crates/render/src/text.rs:18-24]().
- `PageText`: Stores extracted glyphs, baseline clustering mapping (`line_of`), and word boundary indicators (`space_before`) [crates/render/src/text.rs:26-34]().
- Text Reconstruction & Search: `PageText::text_of` and `PageText::plain_text` reconstruct human-readable content with correct whitespace and line breaks [crates/render/src/text.rs:36-61](). Case-insensitive and case-sensitive substring/whole-word search queries are supported via `PageText::find` and `PageText::find_opts` [crates/render/src/text.rs:63-102]().
- Selection & Highlighting: `PageText::nearest` maps a view-space coordinate (e.g. mouse cursor) to the nearest glyph index with vertical line preference weighting [crates/render/src/text.rs:122-148](). `PageText::line_rects` aggregates glyph bounding boxes into per-line highlight rectangles [crates/render/src/text.rs:150-164]().

Diagram: Text Extraction & Search Flow
```mermaid
graph TD
    PDFDoc["hayro::hayro_syntax::Pdf"] -->|"interpret_page"| Dev["text::extract_page (text.rs)"]
    Dev -->|"Glyph Stream & Unicode"| PT["PageText (text.rs)"]
    PT -->|"baseline clustering"| Lines["line_of / space_before"]
    PT -->|"PageText::find / find_opts"| Search["Substring & Word Search"]
    PT -->|"PageText::nearest"| Sel["Selection Anchor"]
    PT -->|"PageText::line_rects"| High["Highlight Rectangles"]

    subgraph "Natural Language Space to Code Entity Space"
        Dev -->|"Glyph Extraction"| PT
        Search -->|"Range Indices"| UI["UI Viewport"]
    end
```
Sources: crates/render/src/text.rs:1-164, crates/render/src/lib.rs:1-36

---

## Vendored Dependencies & Upstream Integration

To maintain stability and enforce strict security boundaries against malformed or malicious PDF documents, `pdfcraft` carries audited local patches for specific upstream dependencies under the `vendor/` directory [vendor/README.md:1-7](). 

Key patches relevant to rendering and inspection include:
- `hayro-interpret`: Added interpreters settings (`InterpreterSettings::ocg_overrides`, `hide_comments`), font fallback limits, CID width range checks, soft-mask fixes, and depth/nesting execution caps (`MAX_PAINT_NESTING`, `MAX_NESTED_PAINTS`) to prevent infinite recursion and stack overflows [vendor/README.md:10]().
- `hayro`: Implemented tile rendering offsets (`RenderSettings::{x_offset, y_offset}`), image dimension guards (`MAX_IMAGE_PIXELS`), tiling cell scaling constraints, and stroke width expansion limits [vendor/README.md:12]().
- `hayro-jbig2`: Enforced per-bitmap pixel bounds and symbol dictionary pixel count caps [vendor/README.md:13]().
- `hayro-syntax`: Added page-tree cycle guards, CCITT size checks, Flate/LZW predictor row bounds validation, and inline-image end-of-data (`EI`) scan limits [vendor/README.md:15]().
- `lopdf`: Added predictor row length checks to prevent buffer overflow attacks during document inspection [vendor/README.md:14]().

```
Sources: vendor/README.md:1-18
```

---

# Page: Vendored Dependencies (hayro, lopdf)

# Vendored Dependencies (hayro, lopdf)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/render/src/raster.rs](crates/render/src/raster.rs)
- [vendor/README.md](vendor/README.md)
- [vendor/hayro-interpret/Cargo.toml](vendor/hayro-interpret/Cargo.toml)
- [vendor/hayro-interpret/src/context.rs](vendor/hayro-interpret/src/context.rs)
- [vendor/hayro-interpret/src/font/blob.rs](vendor/hayro-interpret/src/font/blob.rs)
- [vendor/hayro-interpret/src/font/cid.rs](vendor/hayro-interpret/src/font/cid.rs)
- [vendor/hayro-interpret/src/font/type3.rs](vendor/hayro-interpret/src/font/type3.rs)
- [vendor/hayro-interpret/src/lib.rs](vendor/hayro-interpret/src/lib.rs)
- [vendor/hayro-interpret/src/pattern.rs](vendor/hayro-interpret/src/pattern.rs)
- [vendor/hayro-interpret/src/x_object.rs](vendor/hayro-interpret/src/x_object.rs)
- [vendor/hayro-syntax/src/content/mod.rs](vendor/hayro-syntax/src/content/mod.rs)
- [vendor/hayro-syntax/src/filter/ccitt.rs](vendor/hayro-syntax/src/filter/ccitt.rs)
- [vendor/hayro-syntax/src/filter/lzw_flate.rs](vendor/hayro-syntax/src/filter/lzw_flate.rs)
- [vendor/hayro-syntax/src/filter/mod.rs](vendor/hayro-syntax/src/filter/mod.rs)
- [vendor/hayro-syntax/src/object/stream.rs](vendor/hayro-syntax/src/object/stream.rs)
- [vendor/hayro/src/renderer.rs](vendor/hayro/src/renderer.rs)

</details>



## Purpose and Scope
This page details the rationale, architecture, and maintenance strategy for the external libraries vendored into the `vendor/` directory of PdfCraft. PdfCraft carries minimal, carefully audited patches against permissively licensed upstream dependencies (`hayro`, `hayro-interpret`, `hayro-syntax`, `hayro-jbig2`, and `lopdf`) to fix critical security vulnerabilities, prevent denial-of-service vectors discovered during fuzzing, and handle edge cases in PDF rendering and inspection. Copyleft code is strictly prohibited per workspace governance `[vendor/README.md:1-6]()`.

---

## 1. Why `vendor/` Exists

PdfCraft maintains local source copies of selected upstream crates for two primary architectural reasons:
1. **Bootstrap Phase & Inspection:** `hayro` serves as the bootstrap rasterizer and `lopdf` as the bootstrap object inspector during early development milestones, pending full implementation of PdfCraft's native rendering and object stacks (`pdfcraft-cos`, `pdfcraft-render`) `[vendor/README.md:17-17]()`.
2. **Security & Robustness Patching:** Upstream libraries occasionally lack defenses against malformed or maliciously crafted PDFs (fuzzer inputs) that trigger exponential backtracking, unbounded heap allocations, or stack overflows. Vendoring enables rapid, localized hardening without waiting for upstream release cycles. Every patch is explicitly marked with `PdfCraft patch:`, accompanied by regression tests, and targeted for upstream contribution `[vendor/README.md:1-6]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Security Concepts"]
        A["Fuzzed Infinite Loops"]
        B["Unbounded Heap Allocations"]
        C["Stack Overflow Recursion"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["vendor/hayro-syntax/src/content/mod.rs::MAX_EI_CANDIDATES"]
        E["vendor/hayro/src/renderer.rs::MAX_IMAGE_PIXELS"]
        F["vendor/hayro-interpret/src/context.rs::take_nested_paint"]
    end

    A --> D
    B --> E
    C --> F
```
*Sources: [vendor/README.md:1-6](), [vendor/hayro/src/renderer.rs:24-86](), [vendor/hayro-interpret/src/context.rs:20-50](), [vendor/hayro-syntax/src/content/mod.rs:94-110]()^*

---

## 2. Inventory of Vendored Crates

The workspace vendors five upstream crates under the Apache-2.0 or MIT licenses:

| Crate | Version | License | Primary Purpose in PdfCraft |
| :--- | :--- | :--- | :--- |
| `hayro` | 0.7.1 | Apache-2.0 OR MIT | High-level PDF rendering engine coordinator |
| `hayro-interpret` | 0.7.0 | Apache-2.0 OR MIT | Content stream interpretation and graphics state machine |
| `hayro-syntax` | 0.7.2 | Apache-2.0 OR MIT | Lexing, tokenization, stream filtering, and object model |
| `hayro-jbig2` | 0.3.0 | Apache-2.0 OR MIT | JBIG2 bi-level image decoding |
| `lopdf` | 0.45.0 | MIT | PDF object graph mutation and low-level inspection |

*Sources: [vendor/README.md:8-16]()^*

---

## 3. Detailed Breakdown of Local Patches

### `hayro` Patches
1. **Tile Rendering Support:** Added `RenderSettings::{x_offset, y_offset}` to allow rasterizing individual tiles of large pages without rendering the entire surface `[vendor/README.md:12-12]()`.
2. **Image Dimension Bounds:** Bounded decoded images to `MAX_IMAGE_PIXELS` ($2^{28}$ pixels) to prevent resampling memory exhaustion `[vendor/hayro/src/renderer.rs:24-25]`, `[vendor/README.md:12-12]()`.
3. **Tiling Cell Scaling:** Clamps tiling pattern cell pixmaps to safe dimensions regardless of extreme `/XStep` or `/YStep` values `[vendor/README.md:12-12]()`.
4. **Stroke Width Limiting:** Clamps stroke widths to $4 \times (\text{canvas width} + \text{canvas height})$ device pixels to prevent runaway path expansion geometry `[vendor/hayro/src/renderer.rs:80-86]`, `[vendor/README.md:12-12]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Tile & Stroke Processing"]
        G["Tile-based Rendering"]
        H["Stroke Expansion Control"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        I["vendor/hayro/src/renderer.rs::Renderer::set_stroke_properties"]
        J["vendor/hayro/src/renderer.rs::MAX_IMAGE_PIXELS"]
    end

    G --> J
    H --> I
```
*Sources: [vendor/hayro/src/renderer.rs:24-86](), [vendor/README.md:12-12]()^*

### `hayro-interpret` Patches
1. **Widget Appearance States:** Selects `/AP /N` appearance states via `/AS` and honours the `/NoView` annotation flag `[vendor/README.md:10-10]()`.
2. **Type3 Unicode Fallback:** Falls back to `/Encoding` glyph names and printable ASCII when a Type3 font lacks a `/ToUnicode` map `[vendor/hayro-interpret/src/font/type3.rs:98-116]`, `[vendor/README.md:10-10]()`.
3. **Layer Visibility Overrides:** Implements `InterpreterSettings::ocg_overrides` to support interactive layer toggles in the UI viewer `[vendor/hayro-interpret/src/context.rs:125-128]`, `[vendor/README.md:10-10]()`.
4. **Recursion & Paint Budgeting:** Enforces `MAX_PAINT_NESTING` (depth 16) and `MAX_NESTED_PAINTS` (50,000 budget per page) to terminate self-referencing Type3 glyphs and tiling patterns `[vendor/hayro-interpret/src/context.rs:20-50]`, `[vendor/README.md:10-10]()`.
5. **Comment Hiding:** Implements `InterpreterSettings::hide_comments` to omit markup annotations while retaining interactive widgets and links `[vendor/README.md:10-10]()`.

### `hayro-syntax` Patches
1. **Page-Tree Cycle Guard:** Added visited-set tracking and depth checks in `resolve_pages` to prevent stack overflow on circular `/Kids` object graphs `[vendor/README.md:15-15]()`.
2. **CCITT & Flate Stream Guards:** Refuses CCITT fax images exceeding $2^{20}$ columns or $2^{28}$ pixels, and enforces saturating `usize` arithmetic for Flate/LZW predictor row widths `[vendor/hayro-syntax/src/filter/mod.rs:135-142]`, `[vendor/README.md:15-15]()`.
3. **Inline Image `EI` Bounding:** Limits inline image end-of-data lookahead to `MAX_EI_CANDIDATES` (256) and `MAX_EI_LOOKAHEAD_STEPS` (256) to ensure linear parsing time `[vendor/hayro-syntax/src/content/mod.rs:94-110]`, `[vendor/README.md:15-15]()`.

```mermaid
sequenceDiagram
    participant Stream as Stream::decoded_image
    participant Filter as Filter::apply
    participant Flate as lzw_flate::flate::decode
    participant CCITT as ccitt::decode

    Stream->>Filter: apply filters and params
    alt FlateDecode / LzwDecode
        Filter->>Flate: decode(data, params)
        Note over Flate: Saturating predictor widths & fallback
    else CcittFaxDecode
        Filter->>CCITT: decode(data, params, image_params)
        Note over CCITT: ccitt_size_ok() guards allocation
    end
```
*Sources: [vendor/hayro-syntax/src/object/stream.rs:166-192](), [vendor/hayro-syntax/src/filter/mod.rs:83-132](), [vendor/hayro-syntax/src/filter/lzw_flate.rs:13-45](), [vendor/hayro-syntax/src/filter/ccitt.rs:11-40]()^*

### `hayro-jbig2` & `lopdf` Patches
- **`hayro-jbig2`: ** Bounded bitmaps, page bitmaps, halftone grids, and grayscale images to $2^{28}$ pixels maximum, and symbol dictionaries to $2^{26}$ symbol pixels `[vendor/README.md:13-13]()`.
- **`lopdf`: ** Refuses PNG predictor rows longer than available data before buffer allocation, using saturating arithmetic `[vendor/README.md:14-14]()`.

---

## 4. How to Update Vendored Dependencies

Because vendored crates are local copies under version control, updates must be performed deliberately to preserve security patches:

1. **Review Upstream Changes:** Inspect upstream repositories for bugfixes or new releases.
2. **Merge Upstream Code:** Replace the relevant source directory under `vendor/` with the updated upstream release.
3. **Reapply Patches:** Re-apply PdfCraft-specific modifications (marked with `PdfCraft patch:` in source files and cataloged in `vendor/README.md`).
4. **Run Verification Gates:** Execute the test suite and fuzz harnesses via `cargo xtask gates` to ensure all regression tests pass and no denial-of-service vulnerabilities regress `[vendor/README.md:1-6]()`.

*Sources: [vendor/README.md:1-6]()^*

---

# Page: Engine & Document Model

# Engine & Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)

</details>



The `pdfcraft-engine` crate acts as the single architectural façade (`pdfcraft-engine`) that all frontends—including desktop UIs, CLI runners, and automation agents—interact with [crates/engine/src/lib.rs:1-12](). Frontends never touch low-level parsing, rendering, or editing crates directly [crates/engine/src/lib.rs:3-4](). It manages open document sessions, state mutations via an explicit `Edit` enum, transactional undo/redo stacks, and flexible saving routines.

Sources: `crates/engine/src/lib.rs:1-12`

```mermaid
graph TD
    UI["pdfcraft-ui-egui"] -->|"Calls Façade"| Engine["pdfcraft-engine"]
    CLI["pdfcraft-cli"] -->|"Calls Façade"| Engine
    MCP["pdfcraft-automation"] -->|"Calls Façade"| Engine
    Engine -->|"Manages"| Session["Session struct"]
    Session -->|"Holds"| Doc["pdfcraft_cos::Document"]
    Session -->|"Tracks"| Undo["Undo/Redo Stack"]
```
Sources: `crates/engine/src/lib.rs:1-12`, `crates/automation/src/lib.rs:1-11`

---

## 3.1. Session, Edits and Undo/Redo

The engine maintains open documents within a `Session`, identifying each open instance using a stable `DocId` [crates/engine/src/lib.rs:109-110](). Modifications are expressed through the `Edit` enum, which encapsulates operations such as page reordering, text replacement, and annotation manipulation [crates/engine/src/tests.rs:60-90](). Edits run on a cloned object graph; upon success, the previous state is pushed onto an in-memory undo stack (`MAX_UNDO = 100`) that shares unchanged underlying data efficiently [crates/engine/src/lib.rs:6-8,113](). Changes also update a `Scope` (`Full`, `Comments`, or `Form`) determining what parts of the document view must be re-inspected [crates/engine/src/lib.rs:125-133]().

For details, see [Session, Edits and Undo/Redo](#3.1).

```mermaid
graph TD
    Apply["Session::apply(DocId, Edit)"] --> Clone["Clone Document State"]
    Clone --> Mutate["Run Edit on Clone"]
    Mutate -->|Success| PushUndo["Push Old State to Undo Stack"]
    Mutate -->|Success| MarkDirty["Mark Document Dirty"]
    Mutate -->|Failure| Discard["Discard Clone (No Change)"]
```
Sources: `crates/engine/src/lib.rs:6-11`, `crates/engine/src/tests.rs:60-102`

Sources: `crates/engine/src/lib.rs:6-11`, `crates/engine/src/tests.rs:60-102`

---

## 3.2. Saving: Incremental, Full and Optimize

Document persistence is handled via incremental appends or full rewrites [crates/engine/src/lib.rs:9-11](). After every edit, the working file is generated using an incremental write (`write_incremental`) which appends a new revision to the original file bytes, ensuring what the user views matches what will be saved [crates/engine/src/lib.rs:9-11,105](). Full saves perform garbage collection and object compaction, reducing file size when many pages or objects have been deleted [crates/engine/src/tests.rs:141-149]().

For details, see [Saving: Incremental, Full and Optimize](#3.2).

```mermaid
graph TD
    Save["Session::save_bytes(DocId)"] --> Inc["pdfcraft_cos::write_incremental"]
    Inc --> Append["Append New Revision to Working Bytes"]
    Append --> Rebase["Rebase Working State"]
    
    FullSave["Session::save_full_bytes(DocId)"] --> GC["Full Rewrite & Garbage Collection"]
    GC --> Smaller["Return Compacted PDF Bytes"]
```
Sources: `crates/engine/src/lib.rs:9-11,105`, `crates/engine/src/tests.rs:105-149`

Sources: `crates/engine/src/lib.rs:9-11,105`, `crates/engine/src/tests.rs:105-149`

---

## 3.3. Command Registry & Tool Catalog

The engine exposes a command and tool infrastructure via modules such as `commands` and `catalog` [crates/engine/src/lib.rs:16-17](). This subsystem registers user-facing capabilities, mapping tool identifiers and specifications (`CommandSpec`) alongside enablement logic, keyboard shortcuts, and prerequisite conditions (`Needs`) [crates/automation/src/lib.rs:136-150](). These specifications drive both UI menus and headless tool execution uniformly.

For details, see [Command Registry & Tool Catalog](#3.3).

```mermaid
graph TD
    Registry["COMMANDS Registry"] --> Spec["CommandSpec"]
    Spec --> Needs["Prerequisite Needs Check"]
    Spec --> Shortcut["Shortcut & Label Mapping"]
    Registry --> Catalog["TOOL_GROUPS Catalog"]
    Catalog --> Availability["Availability & Execution"]
```
Sources: `crates/engine/src/lib.rs:16-17`, `crates/automation/src/lib.rs:136-150`

Sources: `crates/engine/src/lib.rs:16-17`, `crates/automation/src/lib.rs:136-150`

---

## 3.4. Engine Services: JS, Links, Actions, Compare, OCR

Engine-side modules wrap domain-specific libraries to deliver higher-level document intelligence and processing. These include `js` for executing Acrobat-compatible JavaScript [crates/engine/src/lib.rs:20](), `links` and `actions` for handling interactive hyperlink targets and trigger events [crates/engine/src/lib.rs:15,21](), `compare` for document diffing [crates/engine/src/lib.rs:18](), and `ocr` for optical character recognition pipelines [crates/engine/src/lib.rs:22]().

For details, see [Engine Services: JS, Links, Actions, Compare, OCR](#3.4).

```mermaid
graph TD
    EngineServices["pdfcraft-engine modules"] --> JS["js: Acrobat JS Interpreter"]
    EngineServices --> Links["links & actions: Interactive URIs"]
    EngineServices --> Compare["compare: Diff Engine"]
    EngineServices --> OCR["ocr: Text Recognition Pipeline"]
```
Sources: `crates/engine/src/lib.rs:15,18,20-22`

Sources: `crates/engine/src/lib.rs:15,18,20-22`

---

# Page: Session, Edits and Undo/Redo

# Session, Edits and Undo/Redo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/ui-egui/tests/recovery.rs](crates/ui-egui/tests/recovery.rs)

</details>



## Purpose and Scope

This document specifies the session management, edit execution model, scope determination, undo/redo stack behavior, security key handling, and crash recovery integration in `pdfcraft-engine`. The engine serves as the façade that frontends (such as `pdfcraft-ui-egui`, `pdfcraft-cli`, and `pdfcraft-automation`) interact with, ensuring that low-level COS parsing, rendering, and modification are encapsulated behind a clean transactional boundary [crates/engine/src/lib.rs:1-12]().

Sources: `crates/engine/src/lib.rs:1-12`

---

## 1. Session Lifecycle and `DocId` Management

A session tracks multiple open documents simultaneously. Each open document within a `Session` is assigned a stable, unique identifier represented by `DocId` [crates/engine/src/lib.rs:108-110](). 

The session lifecycle involves:
- **Opening:** Ingesting raw bytes or paths, validating passwords via `Keys`, and parsing the COS object graph.
- **Tracking:** Maintaining working file bytes produced via incremental writes, along with undo/redo stacks and dirty state flags.
- **Closing:** Releasing resources and clearing associated state or autosave markers.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SessionStruct["Session"] -->|"generates/tracks"| DocIdStruct["DocId(pub u64)"]
        SessionStruct -->|"opens via"| OpenMethod["Session::open"]
        SessionStruct -->|"applies edits"| ApplyMethod["Session::apply"]
        SessionStruct -->|"queries doc"| GetMethod["Session::get"]
    end
    subgraph "Natural Language Space"
        SessionStruct -.->|"Manages open documents & edit history"| DocIdStruct
    end
```
*Diagram 1: Session to DocId relationship and core session management methods.*

Sources: `crates/engine/src/lib.rs:108-110`, `crates/engine/src/tests.rs:33-37`

---

## 2. The `Edit` Enum and Scope Determination

Edits performed on a document are encapsulated within variants of the `Edit` enum (or executed in batches). Because different modifications affect different parts of the UI and rendering caches, the engine determines an edit's `Scope` to optimize what data needs to be rebuilt [crates/engine/src/lib.rs:125-133]().

The `Scope` enum classifies edits into three tiers:
- `Scope::Full`: Re-inspects the entire document or complex structural layouts [crates/engine/src/lib.rs:126-128]().
- `Scope::Comments`: Re-reads only the comment list from the object graph [crates/engine/src/lib.rs:129-130]().
- `Scope::Form`: Rebuilds only form field values and their associated widget appearances [crates/engine/src/lib.rs:131-133]().

The helper function `scope_of(edit: &Edit) -> Scope` evaluates the specific variant [crates/engine/src/lib.rs:144-160](), while `uses_scripts(edit: &Edit) -> bool` detects edits that trigger JavaScript evaluation [crates/engine/src/lib.rs:135-142]().

Sources: `crates/engine/src/lib.rs:125-160`

---

## 3. Undo/Redo Engine and Snapshot Stack

Each document state maintains an undo and redo history restricted by a depth limit defined by `MAX_UNDO` [crates/engine/src/lib.rs:113](). 

When an edit is successfully applied via `Session::apply`:
1. The edit runs on a cloned object graph overlay (`pdfcraft_cos::Document`) [crates/engine/src/lib.rs:6-11]().
2. Unchanged data is shared across snapshots via copy-on-write references, making snapshotting memory-efficient [crates/engine/src/lib.rs:6-8, 113]().
3. The previous state is pushed onto the undo stack, and the redo stack is cleared [crates/engine/src/tests.rs:86-88]().
4. An incremental write produces the *working file* bytes, ensuring the displayed view matches exactly what a subsequent save operation will write [crates/engine/src/lib.rs:8-11]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Apply["Session::apply"] -->|"pushes old state"| UndoStack["Undo Stack (max MAX_UNDO)"]
        Apply -->|"clears"| RedoStack["Redo Stack"]
        UndoCall["Session::undo"] -->|"moves state to"| RedoStack
        RedoCall["Session::redo"] -->|"moves state to"| UndoStack
        WorkingBytes["Working File Bytes"] -->|"incremental write"| RenderEngine["pdfcraft_render"]
    end
    subgraph "Natural Language Space"
        UndoStack -.->|"Restores previous document snapshots"| WorkingBytes
    end
```
*Diagram 2: Undo/Redo stack transitions and working file update flow.*

Sources: `crates/engine/src/lib.rs:6-11, 113`, `crates/engine/src/tests.rs:73-90`

---

## 4. Permission Checks and Security Guards

Documents protected by passwords maintain security contexts via the `Keys` struct [crates/engine/src/lib.rs:116-122](). 

The `Keys` structure tracks:
- `render`: The user password used by the renderer and inspector to open working files [crates/engine/src/lib.rs:118-119]().
- `reopen`: The strongest known password (such as the owner password) used by the editor when re-opening saved files [crates/engine/src/lib.rs:120-122]().

Permission checks prevent unauthorized edits or metadata extraction depending on user access rights configured during document decryption.

Sources: `crates/engine/src/lib.rs:116-122`

---

## 5. Crash Recovery and Autosave Integration

Frontend applications (such as `pdfcraft-ui-egui`) integrate with the engine's session model through autosave mechanics and crash recovery stores (`RecoveryStore`) [crates/ui-egui/tests/recovery.rs:36-40]().

If a session terminates unexpectedly without a clean quit, dirty document revisions are preserved in the recovery directory. Upon subsequent startup, the application queries the recovery store, offering users options to recover unsaved changes, discard drafts, or clear stale snapshots [crates/ui-egui/tests/recovery.rs:73-100](). Saving a document or closing a tab cleanly removes the corresponding recovery entry [crates/ui-egui/tests/recovery.rs:103-124]().

Sources: `crates/ui-egui/tests/recovery.rs:36-124`

---

# Page: Saving: Incremental, Full and Optimize

# Saving: Incremental, Full and Optimize

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/optimize/Cargo.toml](crates/optimize/Cargo.toml)
- [crates/optimize/src/audit.rs](crates/optimize/src/audit.rs)
- [crates/optimize/src/lib.rs](crates/optimize/src/lib.rs)
- [crates/optimize/src/links.rs](crates/optimize/src/links.rs)
- [crates/optimize/tests/optimize.rs](crates/optimize/tests/optimize.rs)
- [crates/ui-egui/src/optimize_ui.rs](crates/ui-egui/src/optimize_ui.rs)

</details>



This page details the saving mechanisms, full garbage-collected rewrites, optimization framework, and space auditing features within the `pdfcraft-engine` and `pdfcraft-optimize` crates. These subsystems ensure fast responsiveness via incremental append saves, reduction of file size through image resampling and object pruning, and transparent diagnostics via space auditing.

Sources: `[crates/engine/src/lib.rs:1-12](), [crates/optimize/src/lib.rs:1-17]()`

## Incremental Append Saves and Document Sessions

Document editing inside `pdfcraft-engine` relies on a copy-on-write overlay model where each edit runs on a cloned object graph, pushing previous states onto an undo stack. When a user requests a save, PdfCraft defaults to an incremental append save using `pdfcraft_cos::write_incremental`. 

This mechanism appends only the modified or newly added objects and a new cross-reference (xref) table pointing back to previous revisions, preserving the original file bytes completely. Key data flow steps during incremental saving include:
1. Stamping metadata updates (such as modification dates like `/ModDate`).
2. Appending new/modified object streams and indirect objects.
3. Writing a new xref section and trailer pointing to the previous `startxref`.
4. Rebasing the session state so subsequent saves append only subsequent edits.

```mermaid
graph TD
    subcode["Code Entity Space: Incremental Save & Session"]
        Session["Session [crates/engine/src/lib.rs:80-88]"]
        Doc["Document [crates/engine/src/lib.rs:6-11]"]
        WriteInc["write_incremental [crates/engine/src/lib.rs:105-105]"]
        TestSave["save_is_incremental_stamps_mod_date_and_rebases [crates/engine/src/tests.rs:105-126]"]
        Session --> Doc
        Doc --> WriteInc
        Session --> TestSave
    end
```
Title: Incremental Save Architecture

Sources: `[crates/engine/src/lib.rs:6-12](), [crates/engine/src/lib.rs:105-105](), [crates/engine/src/tests.rs:105-126]()`

## Full Rewrite and Garbage Collection

When documents undergo extensive edits (such as mass page deletions or heavy content restructuring), incremental appends accumulate dead objects and stale revisions. The engine provides full rewrites via `pdfcraft_cos::write_full`, performing garbage collection (GC) by traversing the active object graph starting from the document root.

Only reachable objects are serialized into a fresh, linear PDF file structure. Unreachable or deleted objects are stripped out entirely, leading to significant file size reductions, as validated by test suites confirming full saves produce smaller binaries after deletions.

Sources: `[crates/engine/src/tests.rs:141-149](), [crates/optimize/tests/optimize.rs:105-122]()`

## Optimization Engine & Settings

The `pdfcraft-optimize` crate implements Acrobat-equivalent file size reduction and advanced optimization workflows. The core entrypoint is the `optimize` function, which mutates a `Document` in-place according to user-configured `Settings` and populates an execution `Report`.

The optimization pipeline covers:
- **Image optimization:** Downsampling and recompression via `ImageSettings` and `Compression` (JPEG quality tiers or Flate/ZIP).
- **Object discarding:** Stripping embedded page thumbnails, alternate images, document tags (`StructTreeRoot`), and embedded print settings.
- **Stream cleanup:** Flate-compressing unencoded streams and removing invalid links or unreferenced named destinations.

```mermaid
graph TD
    subcode["Code Entity Space: Optimization & Audit Engine"]
        OptFn["optimize [crates/optimize/src/lib.rs:120-120]"]
        SettingsStruct["Settings [crates/optimize/src/lib.rs:66-80]"]
        ReportStruct["Report [crates/optimize/src/lib.rs:100-117]"]
        AuditFn["audit_space [crates/optimize/src/audit.rs:163-163]"]
        SpaceCat["SpaceCategory [crates/optimize/src/audit.rs:13-30]"]
        OptUi["OptimizeDraft [crates/ui-egui/src/optimize_ui.rs:19-27]"]
        
        OptUi --> SettingsStruct
        SettingsStruct --> OptFn
        OptFn --> ReportStruct
        OptFn --> AuditFn
        AuditFn --> SpaceCat
    end
```
Title: Optimization and Audit Code Entities

Sources: `[crates/optimize/src/lib.rs:66-120](), [crates/optimize/src/audit.rs:13-30](), [crates/optimize/src/audit.rs:163-163](), [crates/ui-egui/src/optimize_ui.rs:19-27]()`

## Space Audit & Usage Analysis

To provide visibility into file composition (similar to Acrobat's "Audit space usage…"), `pdfcraft-optimize` provides `audit_space`. 

The audit process works by:
1. Sizing every object as it would be serialized (dictionary plus stream data).
2. Traversing references and claiming objects for specific categories in priority order (`SpaceCategory`).
3. Classifying unreached or structural elements under `SpaceCategory::DocumentOverhead`.
4. Returning a vector of `SpaceUse` structs detailing absolute byte counts and percentage shares.

Categories span `Images`, `ContentStreams`, `Fonts`, `XObjectForms`, `StructureInfo`, `Bookmarks`, `Thumbnails`, `Comments`, `Forms`, `NamedDestinations`, `ColorSpaces`, `Shadings`, `Patterns`, `ExtendedGraphicsStates`, `EmbeddedFiles`, and `DocumentOverhead`.

Sources: `[crates/optimize/src/audit.rs:1-72](), [crates/optimize/src/audit.rs:153-228]()`

## Image and Link Optimization Mechanics

Image optimization relies on calculating effective resolutions where images are drawn on pages across form XObjects (`effective_resolutions`). If an image's effective PPI exceeds `above_ppi`, it is resampled using bicubic interpolation down to `target_ppi`. A replacement occurs only if the newly encoded stream is smaller than the original.

Concurrently, the clean-up module (`pdfcraft_optimize::links`) inspects page annotations and document outlines, removing invalid links (`remove_invalid`) whose destination pages or named destinations do not exist, and pruning unreferenced named destinations from name trees.

Sources: `[crates/optimize/src/lib.rs:1-16](), [crates/optimize/tests/optimize.rs:78-122](), [crates/optimize/src/links.rs:1-92]()`

---

# Page: Command Registry & Tool Catalog

# Command Registry & Tool Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/ui-egui/src/commands.rs](crates/ui-egui/src/commands.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/tests/commands.rs](crates/ui-egui/tests/commands.rs)

</details>



This section covers the centralized command registry and tool inventory architecture in `pdfcraft-engine` and its consumer integration in `pdfcraft-ui-egui`. In PdfCraft's architecture, "everything is a command" (`crates/engine/src/commands.rs:1-7`): menus, keyboard shortcuts, the `⌘K` command palette [crates/engine/src/commands.rs:168], and headless automation share a single canonical specification table.

Sources: `crates/engine/src/commands.rs:1-10`

---

## 1. Command Specification and Registry (`COMMANDS`)

Every user-facing action or automated task is defined as a `CommandSpec` entry within the global `COMMANDS` registry slice (`crates/engine/src/commands.rs:102-147`). 

```rust
#[derive(Clone, Copy, Debug)]
pub struct CommandSpec {
    pub id: &'static str,
    pub label: &'static str,
    pub menu: Option<&'static str>,
    pub shortcut: Option<Shortcut>,
    pub needs: Needs,
    pub in_text: bool,
    pub icon: &'static str,
}
```

The registry helpers `c()` and `ct()` allow concise static construction of command items [crates/engine/src/commands.rs:115-136], designating whether a shortcut remains active while text fields have focus (`in_text` flag). 

Sources: `crates/engine/src/commands.rs:101-147`

---

## 2. Preconditions and Enablement (`Needs`)

Commands declare their execution preconditions via the `Needs` enum (`crates/engine/src/commands.rs:14-45`). The frontend or automation harness queries `commands::is_enabled()` to determine if a command can run given the current document session state.

```rust
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Needs {
    Nothing,
    Document,
    Assembly,
    Modification,
    Annotate,
    FillForms,
    HasComments,
    HasFields,
    HasRedactions,
    Marks(crate::MarkKind),
    Security,
    ProtectedSecurity,
    Undo,
    Redo,
}
```

When a user triggers a disabled command, the frontend catches the failure via `PdfCraftApp::execute_unguarded` and extracts a contextual explanation (e.g., `"Nothing to undo"`, `"Open a document first"`, or permissions restrictions) [crates/ui-egui/src/commands.rs:34-65].

Sources: `crates/engine/src/commands.rs:14-45`, `crates/ui-egui/src/commands.rs:32-66`

---

## 3. Cross-Platform Keyboard Shortcuts (`Shortcut`)

Keyboard shortcuts are represented by the `Shortcut` struct (`crates/engine/src/commands.rs:48-56`), which abstracts platform-specific modifier keys (e.g., `⌘` on macOS vs. `Ctrl` on Windows/Linux).

```rust
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Shortcut {
    pub command: bool,
    pub shift: bool,
    pub mac_ctrl: bool,
    pub key: &'static str,
}
```

The `Shortcut::label()` function formats shortcut strings for menus according to host conventions (`⇧⌘S` vs `Ctrl+Shift+S`) [crates/engine/src/commands.rs:68-93], while `modifier_count()` sorts shortcuts by specificity during event routing [crates/engine/src/commands.rs:96-98].

Sources: `crates/engine/src/commands.rs:47-99`

---

## 4. The Tool Catalog (`TOOL_GROUPS`)

The tool catalog mirrors Acrobat Pro's "All tools" information architecture as structured data (`crates/engine/src/catalog.rs:1-9`). UIs construct side panels, tool grids, and the search palette directly from `TOOL_GROUPS` without hardcoded UI logic [crates/engine/src/catalog.rs:3-6].

```rust
#[derive(Clone, Copy, Debug)]
pub struct ToolGroup {
    pub id: &'static str,
    pub label: &'static str,
    pub icon: &'static str,
    pub hue: [u8; 3],
    pub badge: Option<&'static str>,
    pub availability: Availability,
    pub sections: &'static [ToolSection],
}
```

Each tool item maps its action directly to a command identifier defined in the `COMMANDS` registry [crates/engine/src/catalog.rs:22-27]. The `Availability` enum tracks whether a feature is `Ready`, `Planned(&str)` for a future milestone, or relies on a pluggable `Provider` [crates/engine/src/catalog.rs:11-20].

Sources: `crates/engine/src/catalog.rs:1-46`

---

## 5. Command Execution Data Flow

User actions from menus, keyboard shortcuts, the `⌘K` palette, or automated test harnesses flow through a unified dispatch loop managed by `PdfCraftApp::execute` [crates/ui-egui/src/commands.rs:22-30]. The system wraps execution in a panic guard (`pdfcraft_engine::guard`) to protect open sessions from unexpected faults [crates/ui-egui/src/commands.rs:23-29].

```mermaid
title "Natural Language Space to Code Entity Space: Command Dispatch Flow"
graph TD
    UserAction["User Action / Shortcut / Palette"] --> AppExec["PdfCraftApp::execute(id: &str)" [crates:ui-egui/src/commands.rs:22]]
    AppExec --> Guard{"pdfcraft_engine::guard()" [crates:engine/src/lib.rs]}
    
    Guard -->|Panic / Error| CatchErr["Report Error Notification" [crates:ui-egui/src/commands.rs:26]]
    Guard -->|Success| Unguarded["PdfCraftApp::execute_unguarded()" [crates:ui-egui/src/commands.rs:32]]
    
    Unguarded --> LookupSpec["commands::command(id)" [crates:engine/src/commands.rs]]
    LookupSpec --> CheckEnabled["commands::is_enabled(spec, session)" [crates:ui-egui/src/commands.rs:13]]
    
    CheckEnabled -->|Disabled| ShowWhy["Display Contextual Toast" [crates:ui-egui/src/commands.rs:35]]
    CheckEnabled -->|Enabled| MatchId{"Match Command ID"}
    
    MatchId -->|file.open| OpenDlg["PdfCraftApp::open_dialog()" [crates:ui-egui/src/commands.rs:70]]
    MatchId -->|file.save| SaveAct["PdfCraftApp::save_active()" [crates:ui-egui/src/commands.rs:72]]
    MatchId -->|edit.undo| UndoAct["PdfCraftApp::undo()" [crates:ui-egui/src/commands.rs:111]]
    MatchId -->|Edit Enum| ApplyEdit["PdfCraftApp::apply_edit(Edit)" [crates:ui-egui/src/commands.rs:92]]
```

Sources: `crates/ui-egui/src/commands.rs:22-135`, `crates/engine/src/commands.rs:1-10`

---

## 6. Tool Catalog Structural Hierarchy

The relationship between tool groups, sections, individual tool items, and their underlying command bindings is structured as a static inventory tree.

```mermaid
title "Natural Language Space to Code Entity Space: Tool Catalog Inventory Hierarchy"
graph LR
    Catalog["TOOL_GROUPS" [crates:engine/src/catalog.rs:61]] --> Group["ToolGroup" [crates:engine/src/catalog.rs:36]]
    Group --> Sections["ToolSection" [crates:engine/src/catalog.rs:30]]
    Sections --> Items["ToolItem" [crates:engine/src/catalog.rs:21]]
    
    Items --> ItemLabel["label: &'static str" [crates:engine/src/catalog.rs:23]]
    Items --> ItemCmd["command: &'static str" [crates:engine/src/catalog.rs:25]]
    Items --> ItemAvail["availability: Availability" [crates:engine/src/catalog.rs:26]]
    
    ItemCmd --> Reg["COMMANDS Registry" [crates:engine/src/commands.rs:147]]
    Reg --> Spec["CommandSpec" [crates:engine/src/commands.rs:102]]
    Spec --> NeedsEval["Needs / is_enabled()" [crates:engine/src/commands.rs:14]]
```

Sources: `crates/engine/src/catalog.rs:21-46`, `crates/engine/src/commands.rs:14-147`

---

# Page: Engine Services: JS, Links, Actions, Compare, OCR

# Engine Services: JS, Links, Actions, Compare, OCR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/actions.rs](crates/engine/src/actions.rs)
- [crates/engine/src/compare.rs](crates/engine/src/compare.rs)
- [crates/engine/src/js.rs](crates/engine/src/js.rs)
- [crates/engine/src/links.rs](crates/engine/src/links.rs)
- [crates/engine/src/ocr.rs](crates/engine/src/ocr.rs)
- [crates/ui-egui/src/actions_ui.rs](crates/ui-egui/src/actions_ui.rs)
- [crates/ui-egui/tests/document_links.rs](crates/ui-egui/tests/document_links.rs)

</details>



### Purpose and Scope
This section covers the engine-side wrapper services located in `pdfcraft-engine` that integrate specialized downstream feature crates (`pdfcraft-js`, `pdfcraft-compare`, `pdfcraft-ocr`, `pdfcraft-forms`) into the unified session, edit, and undo/redo model. These modules handle Acrobat JavaScript interpretation, strict link sanitization, optical character recognition (OCR) job orchestration, document text and visual comparison, and automated action batch wizards.

Sources: `[crates/engine/src/js.rs:1-12](), [crates/engine/src/links.rs:1-42](), [crates/engine/src/compare.rs:1-17](), [crates/engine/src/ocr.rs:1-7](), [crates/engine/src/actions.rs:1-4]()`

---

## 3.4.1 JavaScript Integration (`crates/engine/src/js.rs`)
The JavaScript engine wraps `pdfcraft-js` to execute form-level field scripts and document-level scripts (`[crates/engine/src/js.rs:1-8]()`). 

- **`JsRunner`**: Implements the `pdfcraft_forms::Scripts` trait, enabling form mutation hooks to execute JavaScript logic during value changes or event triggers (`[crates/engine/src/js.rs:105-117]`, `[crates/engine/src/js.rs:131-149]()`).
- **`JsOutput`**: Aggregates runtime side effects requested by scripts, including UI alerts (`alerts`), console logs (`console`), navigation/viewer requests (`requests`), and execution errors (`errors`) (`[crates/engine/src/js.rs:15-22]()`).
- **Field State Mapping**: Translates native `pdfcraft_forms::Field` objects into `pdfcraft_js::FieldState` structs (`[crates/engine/src/js.rs:71-84]()`), tracking properties such as value, default, read-only status, required status, display flags (`display`), and character limits.
- **Diff Computation**: Analyzes changes between pre-execution field states and post-execution field states to produce a list of `FieldChange` records (`[crates/engine/src/js.rs:87-102]()`).

Sources: `[crates/engine/src/js.rs:1-162]()`

---

## 3.4.2 Link Security and Validation (`crates/engine/src/links.rs`)
To protect users from malicious PDFs attempting arbitrary command execution or local file leaks, all document-specified links and URIs pass through a stringent validation gate (`[crates/engine/src/links.rs:34-42]`, `[crates/engine/src/links.rs:78-81]()`).

- **Scheme Allowlist**: Only `https`, `http`, and `mailto` schemes are permitted via `DOCUMENT_SCHEMES` (`[crates/engine/src/links.rs:37]()`). Dangerous schemes such as `file:`, `javascript:`, `data:`, or `smb:` are rejected.
- **Hidden Character Detection**: The `hides_text()` function scans for invisible bidi overrides, zero-width spaces, and control characters designed to obfuscate true destinations (`[crates/engine/src/js.rs]`, `[crates/engine/src/links.rs:70-76]()`).
- **Length Caps**: URIs exceeding `MAX_DOCUMENT_URL` (2048 characters) are refused to prevent buffer bloat or hidden tail payloads (`[crates/engine/src/links.rs:39-41]`, `[crates/engine/src/links.rs:86-89]()`).
- **Host Extraction**: `host()` and `authority()` parse web addresses defensively, stripping credentials (`user:password@`) to ensure domains match visual confirmation prompts (`[crates/engine/src/links.rs:118-139]()`).

Sources: `[crates/engine/src/links.rs:1-154]()`

---

## 3.4.3 Document Comparison Engine (`crates/engine/src/compare.rs`)
The comparison service evaluates text and visual layouts across two open document instances (`[crates/engine/src/compare.rs:1-3]`).

- **Text Extraction & Word Diffing**: `Document::words()` extracts every word in reading order with its bounding box (`[crates/engine/src/compare.rs:31-43]()`). `Session::compare()` runs `pdfcraft_compare::compare` to compute insertions, deletions, and replacements (`[crates/engine/src/compare.rs:45-51]()`).
- **Visual Compare**: `Session::compare_visual()` renders both documents at a target DPI and invokes `pdfcraft_compare::visual_regions` to identify pixel-level discrepancy bounding boxes transformed back into user space (`[crates/engine/src/compare.rs:53-82]()`).
- **Report Generation & Markup**: `Session::compare_report()` compiles a standalone PDF report (`[crates/engine/src/compare.rs:84-89]()`), while `Session::mark_differences()` injects color-coded text markup annotations (blue for replacement, green for insertion, red for deletion) directly into the newer document as an undoable batch edit (`[crates/engine/src/compare.rs:91-123]()`).

Sources: `[crates/engine/src/compare.rs:1-154]()`

---

## 3.4.4 OCR Pipeline (`crates/engine/src/ocr.rs`)
The Optical Character Recognition service delegates recognition to `pdfcraft_ocr` while handling page rendering and document modification asynchronously (`[crates/engine/src/ocr.rs:1-7]()`).

- **`OcrSettings`**: Configures downsample/render resolution (`dpi`), target language (`language`), and whether to bypass pages containing existing text (`skip_text_pages`) (`[crates/engine/src/ocr.rs:16-32]()`).
- **`OcrJob`**: Decouples document references from the session to allow background worker execution via `OcrJob::run()` (`[crates/engine/src/ocr.rs:66-76]`, `[crates/engine/src/ocr.rs:81-125]()`). It dynamically computes native image scaling factors to avoid blurry upscaling (`[crates/engine/src/ocr.rs:99-103]()`).
- **Text Layer Application**: `Session::apply_ocr()` converts recognized `PlacedWord` structures into an undoable `Edit::AddOcrText` batch transaction (`[crates/engine/src/ocr.rs:153-162]()`).

Sources: `[crates/engine/src/ocr.rs:1-163]()`

---

## 3.4.5 Action Wizard & Batch Processing (`crates/engine/src/actions.rs`)
Acrobat-style guided actions are represented as named sequences of execution steps (`[crates/engine/src/actions.rs:1-3]`, `[crates/engine/src/actions.rs:114-122]()`).

- **`Step` Enum**: Defines discrete workflow operations including `RecognizeText`, `ReduceFileSize`, `RemoveHiddenInformation`, `Sanitize`, `FlattenComments`, `AddWatermark`, `AddHeader`, `AddFooter`, `SetTitle`, `DetectFormFields`, and `RunJavaScript` (`[crates/engine/src/actions.rs:9-33]()`).
- **Built-in Actions**: Pre-configured pipelines such as *"Prepare for Distribution"*, *"Optimize Scanned Documents"*, and *"Sanitize Documents"* are provided via `builtin()` (`[crates/engine/src/actions.rs:124-138]()`).
- **Batch Execution**: `PdfCraftApp::run_action_on()` spawns background threads to iterate over multi-file collections, executing step modifications sequentially and handling output saving or downloading (`[crates/ui-egui/src/actions_ui.rs:41-92]()`).

Sources: `[crates/engine/src/actions.rs:1-169]`, `[crates/ui-egui/src/actions_ui.rs:31-150]()`

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (JavaScript & Links)
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Acrobat JS Field Script"] --> B["Link URI / Button Action"]
    end

    subgraph "Code Entity Space"
        C["crates/engine/src/js.rs::JsRunner"] --> D["pdfcraft_js::run"]
        D --> E["crates/engine/src/js.rs::JsOutput"]
        B --> F["crates/engine/src/links.rs::document_url"]
        F --> G["crates/engine/src/links.rs::BlockedLink"]
        F --> H["crates/engine/src/links.rs::host"]
    end

    A --> C
    B --> F

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[crates/engine/src/js.rs:105-149]`, `[crates/engine/src/links.rs:34-139]()`

### Diagram 2: Natural Language Space to Code Entity Space (Compare & OCR)
```mermaid
graph TD
    subgraph "Natural Language Space"
        W["Word & Visual Document Comparison"] --> O["Scan & OCR Text Recognition"]
    end

    subgraph "Code Entity Space"
        W --> X["crates/engine/src/compare.rs::Session::compare"]
        W --> Y["crates/engine/src/compare.rs::Session::mark_differences"]
        O --> Z["crates/engine/src/ocr.rs::Session::ocr_job"]
        Z --> AA["crates/engine/src/ocr.rs::OcrJob::run"]
        AA --> AB["crates/engine/src/ocr.rs::Session::apply_ocr"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[crates/engine/src/compare.rs:45-123]`, `[crates/engine/src/ocr.rs:66-162]()`

---

# Page: Document Feature Crates

# Document Feature Crates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [crates/fonts/README.md](crates/fonts/README.md)

</details>



This section provides a high-level architectural overview of the feature-level crates in the `PdfCraft` workspace. Built on top of the low-level PDF core stack (`pdfcraft-cos`, `pdfcraft-filters`, `pdfcraft-crypt`, `pdfcraft-fonts`) and orchestrated through the `pdfcraft-engine` façade, these domain-specific crates implement the specialized functionality required for a professional-grade PDF workbench [README.md:11-15] [CLAUDE.md:23-24]. 

As parent pages, the subsections below introduce each feature crate's core responsibilities and link to detailed child pages for deeper technical specifications.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Core Document Engine"] --> B["Page Operations & Creation"]
        A --> C["Annotations & Forms"]
        A --> D["Editing, Security & Signatures"]
        A --> E["Export, Preflight & JS"]
    end

    subgraph "Code Entity Space"
        F["pdfcraft-engine"] --> G["pdfcraft-organize / pdfcraft-create"]
        F --> H["pdfcraft-annot / pdfcraft-forms"]
        F --> I["pdfcraft-edit / pdfcraft-redact / pdfcraft-sign"]
        F --> J["pdfcraft-export / pdfcraft-compare / pdfcraft-js"]
    end

    Sources: [CLAUDE.md:1-45](), [README.md:11-15]()
```

---

## 4.1 Page Organization & Creation

The `pdfcraft-organize` crate handles document structure manipulation, including page reordering, splitting, merging, outline management, page labeling, deduplication, and multi-view configurations. Working in tandem with `pdfcraft-create`, it provides the underlying routines to generate new documents, extract specific pages, and reconstruct the page tree hierarchy without violating underlying COS object integrity [CLAUDE.md:23-24].

For details, see [Page Organization & Creation](#4.1).

Sources: [CLAUDE.md:23-24](), [README.md:11-15]()

---

## 4.2 Annotations & Comments

The `pdfcraft-annot` crate manages comment builders, dynamic appearance stream generation, interactive link annotations, and automation comment bridges. It ensures standards-compliant interchange via XFDF and FDF formats, allowing markup layers to remain distinct from underlying page content streams [crates/fonts/README.md:1-4].

For details, see [Annotations & Comments](#4.2).

Sources: [crates/fonts/README.md:1-4](), [README.md:38-42]()

---

## 4.3 Forms & Field Authoring

The `pdfcraft-forms` crate implements interactive field models, authoring tools, appearance generation, field detection heuristics, and interactive action handlers. It manages AcroForm field hierarchies and AF (Associated Files) format requirements, enabling dynamic form creation and flattening [README.md:55-55].

For details, see [Forms & Field Authoring](#4.3).

Sources: [README.md:55-55]()

---

## 4.4 Content Editing & Page Marks

The `pdfcraft-edit` crate provides text line and block rewriting capabilities, Type3 font fallbacks for missing glyph metrics, image manipulation, and arbitrary content injection. It also controls structural page marks, including headers, footers, watermarks, and background layers [crates/fonts/README.md:1-24].

For details, see [Content Editing & Page Marks](#4.4).

Sources: [crates/fonts/README.md:1-24]()

---

## 4.5 Redaction, Security & Signatures

The `pdfcraft-redact` crate handles content interpretation, tag sanitization, and permanent redaction burns. Complementing it, `pdfcraft-sign` handles cryptographic wrappers including DER, X.509, PKCS#12, OS keychain integration, and PAdES-compliant digital signing and validation workflows [CLAUDE.md:23-31].

For details, see [Redaction, Security & Signatures](#4.5).

Sources: [CLAUDE.md:23-31]()

---

## 4.6 Export, Printing, Preflight, OCR & Accessibility

The `pdfcraft-export` crate coordinates file format conversions, archive packaging (ZIP), print spooling integrations, preflight compliance checks, Optical Character Recognition (OCR) pipelines, and accessibility (a11y) structure generation, including Tagged PDF tree construction and alternative text reporting [README.md:16-16].

For details, see [Export, Printing, Preflight, OCR & Accessibility](#4.6).

Sources: [README.md:16-16]()

---

## 4.7 Document Comparison & JavaScript

The `pdfcraft-compare` crate implements visual and text diff engines along with their interactive UI integrations. The `pdfcraft-js` crate embeds an Acrobat-compatible JavaScript interpreter capable of executing document-level scripts, field calculation scripts, and interactive event handlers [CLAUDE.md:18-20].

For details, see [Document Comparison & JavaScript](#4.7).

Sources: [CLAUDE.md:18-20]()

---

```mermaid
graph TB
    subgraph "Feature Crate Interoperability"
        O["pdfcraft-organize"] --> E["pdfcraft-engine"]
        A["pdfcraft-annot"] --> E
        F["pdfcraft-forms"] --> E
        Ed["pdfcraft-edit"] --> E
        R["pdfcraft-redact & pdfcraft-sign"] --> E
        Ex["pdfcraft-export"] --> E
        C["pdfcraft-compare & pdfcraft-js"] --> E
    end

    Sources: [CLAUDE.md:23-24]()
```

---

# Page: Page Organization & Creation

# Page Organization & Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/icons/bookmark-plus.svg](assets/icons/bookmark-plus.svg)
- [crates/cos/src/object.rs](crates/cos/src/object.rs)
- [crates/create/Cargo.toml](crates/create/Cargo.toml)
- [crates/create/src/extract.rs](crates/create/src/extract.rs)
- [crates/create/src/lib.rs](crates/create/src/lib.rs)
- [crates/create/src/tests.rs](crates/create/src/tests.rs)
- [crates/engine/src/export.rs](crates/engine/src/export.rs)
- [crates/organize/src/dedupe.rs](crates/organize/src/dedupe.rs)
- [crates/organize/src/import.rs](crates/organize/src/import.rs)
- [crates/organize/src/labels.rs](crates/organize/src/labels.rs)
- [crates/organize/src/lib.rs](crates/organize/src/lib.rs)
- [crates/organize/src/outline.rs](crates/organize/src/outline.rs)
- [crates/organize/src/tests.rs](crates/organize/src/tests.rs)
- [crates/organize/src/view.rs](crates/organize/src/view.rs)
- [crates/ui-egui/src/create_ui.rs](crates/ui-egui/src/create_ui.rs)
- [crates/ui-egui/src/export_ui.rs](crates/ui-egui/src/export_ui.rs)
- [crates/ui-egui/tests/create.rs](crates/ui-egui/tests/create.rs)
- [crates/ui-egui/tests/export.rs](crates/ui-egui/tests/export.rs)

</details>



### Purpose and Scope
This page details the implementation of document page structures, page-level operations, document merging/splitting, outlines (bookmarks), page labels, initial views, deduplication (`pdfcraft-organize`), document creation from scratch or images/text, and asset extraction (`pdfcraft-create`). These crates comprise Layer 4 of the PdfCraft crate hierarchy, operating directly on `pdfcraft_cos::Document` instances using copy-on-write semantics.

Sources: `crates/organize/src/lib.rs:1-12`, `crates/create/src/lib.rs:1-2`

---

### 1. Page-Tree Structuring & Manipulation (`pdfcraft-organize`)
PDF documents organize pages via a hierarchical tree of `/Pages` and `/Page` nodes where attributes like `/Resources`, `/MediaBox`, `/CropBox`, and `/Rotate` can be inherited from ancestor nodes (ISO 32000-2 §7.7.3.4). `pdfcraft-organize` implements a flattening strategy prior to restructuring: inheritable attributes are explicitly pushed down to individual leaf pages, and the tree is rebuilt as a single flat `/Pages` node.

```mermaid
graph TD
    sub5[""Natural Language Space: Page Tree Flattening & Walker""]
    sub5 --> A[""Source Hierarchical /Pages Tree""]
    A --> B[""Walk & Inherit Attributes: crates/organize/src/lib.rs:walk()""]
    B --> C[""Extract Inheritable Array: crates/organize/src/lib.rs:INHERITABLE""]
    C --> D[""Rebuild Flat Page Tree: crates/organize/src/lib.rs:rebuild()""]
    D --> E[""Flat Single /Pages Node with Explicit Attributes""]
```
Sources: `crates/organize/src/lib.rs:6-10`, `crates/organize/src/lib.rs:48-131`

The core traversal function `walk` resolves the document root via `pages_root` and iterates through the tree tracking accumulated parent attributes `[crates/organize/src/lib.rs:56-94]()`. When pages are rotated via `rotate_pages` or deleted via `delete_pages`, the flattened structure ensures that inheritable metrics remain intact on surviving pages before rebuilding `[crates/organize/src/lib.rs:141-168]()`.

Sources: `crates/organize/src/lib.rs:56-168`

---

### 2. Document Importing, Splitting & Merging
Merging, splitting, and page extraction rely on deep-copying selected pages along with their transitive dependencies (content streams, resources, fonts, images, and annotations) while renumbering object references into the destination document `[crates/organize/src/import.rs:1-19]`.

```mermaid
graph TD
    sub6[""Natural Language Space: Deep-Copy & Rewiring Engine""]
    sub6 --> F[""Source Page Selection""]
    F --> G[""Reserve Target ID: crates/organize/src/import.rs:Copier::copy_ref()""]
    G --> H[""Copy Values & Dictionaries: crates/organize/src/import.rs:Copier::copy_value()""]
    H --> I[""Filter Skip Keys: crates/organize/src/import.rs:SKIP_ON_PAGE""]
    I --> J[""Fix Annotations & Mapped Destinations: crates/organize/src/import.rs:Copier::fix_annotations()""]
    J --> K[""Register Top-Level Fields & OCGs in Destination""]
```
Sources: `crates/organize/src/import.rs:1-19`, `crates/organize/src/import.rs:31-153`

The `Copier` struct handles reference translation via an internal map `HashMap<ObjRef, ObjRef>` `[crates/organize/src/import.rs:31-42]`. It explicitly avoids following upward traversal keys defined in `SKIP_ON_PAGE` (such as `/Parent`, `/B`, `/StructParents`) to prevent dragging in unrelated components from the source document `[crates/organize/src/import.rs:26-28]`. Annotations and GoTo destinations are remapped using `map_dest` so that cross-page links point correctly to the new page offsets `[crates/organize/src/import.rs:105-153]`.

Sources: `crates/organize/src/import.rs:20-153`

---

### 3. Bookmarks, Labels, Views & Deduplication
Bookmarks (document outlines, ISO 32000-2 §12.3.3) are manipulated via path indices (`[crates/organize/src/outline.rs:1-10]`). The engine provides surgical link rewiring (`/First`, `/Last`, `/Prev`, `/Next`, `/Parent`) and recomputes `/Count` fields recursively `[crates/organize/src/outline.rs:135-170]`.

Page labels use a number tree of ranges (`[crates/organize/src/labels.rs:1-7]`). `page_label_ranges` parses `/PageLabels` dictionaries into ordered `LabelRange` structs containing start pages, `LabelStyle` (`Decimal`, `UpperRoman`, `LowerRoman`, `UpperAlpha`, `LowerAlpha`, `None`), prefixes, and starting numbers `[crates/organize/src/labels.rs:98-154]`.

Document view preferences (`InitialView`) are managed in `crates/organize/src/view.rs` to control window layout, page mode, and display document title flags `[crates/organize/src/lib.rs:30]`. Resource deduplication is handled by `dedupe_resources` to optimize page size by sharing identical resource dictionaries `[crates/organize/src/lib.rs:24]`.

Sources: `crates/organize/src/outline.rs:1-170`, `crates/organize/src/labels.rs:1-196`, `crates/organize/src/lib.rs:21-30`

---

### 4. Document Creation & Asset Extraction (`pdfcraft-create`)
`pdfcraft-create` supports generating blank documents (`blank`), embedding images with resolution-aware dimensions, and parsing plain text files into paginated streams `[crates/create/src/lib.rs:1-71]`.

```rust
// Core blank document creation signature in pdfcraft-create
pub fn blank(width: f64, height: f64, pages: usize) -> Result<Document, CreateError>
```
Sources: `crates/create/src/lib.rs:59-71`

Images (JPEG, PNG, GIF, BMP, TIFF, and JPEG 2000) are embedded as XObjects. JPX streams and JPEGs are embedded directly with appropriate filters (`/JPXDecode`, `/DCTDecode`), while raster images are normalized into PDF XObject dictionaries with calculated points derived from pixels and DPI metrics `[crates/create/src/lib.rs:123-160]`.

Asset extraction (`crates/create/src/extract.rs`) traverses page resources to extract images (`extract_images`, `image_file`), automatically separating JPEGs for raw export (`.jpg`) while decoding other image types and soft masks into PNG assets `[crates/create/src/extract.rs:1-65]`.

Sources: `crates/create/src/lib.rs:59-160`, `crates/create/src/extract.rs:1-122`

---

# Page: Annotations & Comments

# Annotations & Comments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clippy.toml](clippy.toml)
- [crates/annot/src/appearance.rs](crates/annot/src/appearance.rs)
- [crates/annot/src/lib.rs](crates/annot/src/lib.rs)
- [crates/annot/src/links.rs](crates/annot/src/links.rs)
- [crates/annot/src/tests.rs](crates/annot/src/tests.rs)
- [crates/automation/src/comments.rs](crates/automation/src/comments.rs)
- [crates/automation/src/links.rs](crates/automation/src/links.rs)
- [crates/xfdf/src/lib.rs](crates/xfdf/src/lib.rs)
- [crates/xfdf/src/tests.rs](crates/xfdf/src/tests.rs)

</details>



## Purpose and Scope
This page details the implementation of annotations, comments, links, automation bridges, and data interchange within the `pdfcraft` ecosystem. The core logic resides in `pdfcraft-annot` (ISO 32000-2 §12.5), supported by `pdfcraft-automation` for scripting/tool routing, and `pdfcraft-xfdf` for XFDF/FDF/CSV interchange.

Sources: `crates/annot/src/lib.rs:1-14`, `crates/xfdf/src/lib.rs:1-11`

---

## 1. Comment & Markup Architecture (`pdfcraft-annot`)

The `pdfcraft-annot` crate manages comment primitives, which are indexed via `(page, index)` mappings corresponding to their position in a page's `/Annots` array [crates/annot/src/lib.rs:8-10]. Inline annotation dictionaries are promoted to indirect objects when mutated or replied to, ensuring valid reference targets [crates/annot/src/lib.rs:10-11].

### Core Data Structures
* `Markup`: Enumerates text markup types (`Highlight`, `Underline`, `StrikeOut`, `Squiggly`) mapping to ISO Subtypes [crates/annot/src/lib.rs:43-61].
* `NoteIcon`: Standard text-annotation icon names (§12.5.6.4, Table 175) including `Comment`, `Note`, `Help`, `Insert`, `Key`, `NewParagraph`, `Paragraph` [crates/annot/src/lib.rs:63-92].
* `FillMark`: Fill & Sign marks (`Check`, `Cross`, `Dot`, `Line`) [crates/annot/src/lib.rs:94-122].
* `StampKind`: Palette of standard business, sign-here, and dynamic stamps [crates/annot/src/lib.rs:124-152].

```mermaid
graph TD
    subcode["Code Entity Space"]
    Doc["pdfcraft_cos::Document"] --> Annots["Page /Annots Array"]
    Annots --> Dict["Inline / Indirect Annotation Dict"]
    Dict --> Subtype["Subtype /Text, /Square, /Highlight"]
    Dict --> AP["/AP /N Appearance Stream"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `crates/annot/src/lib.rs:8-14`, `crates/annot/src/lib.rs:43-152`*

---

## 2. Appearance Streams & Rendering Logic

The `pdfcraft-annot::appearance` module generates normal appearance streams (`/AP /N`) directly from annotation dictionaries, allowing fresh creation and restyling to share a unified code path [crates/annot/src/appearance.rs:1-5].

### Key Functions
* `arrow_size(w: f64) -> f64`: Computes arrowhead dimensions based on line width `w` [crates/annot/src/appearance.rs:20-22].
* `cloud_path(pts: &[(f64, f64)], r: f64) -> String`: Constructs a closed cloudy outline by generating half-circle bumps along polygon edges [crates/annot/src/appearance.rs:48-77].
* `parse_da(d: &Dict) -> (Rgb, f64)`: Parses the default appearance (`/DA`) string for text boxes, extracting text color and font size [crates/annot/src/appearance.rs:126-154].

```mermaid
graph TD
    AnnotDict["Annotation Dictionary"] --> BuildApp["pdfcraft_annot::appearance::build"]
    BuildApp --> ShapeCheck{{"Determine Shape Type"}}
    ShapeCheck -->|Line| LinePath["Generate Line & /LE Arrowheads"]
    ShapeCheck -->|Cloud| CloudPath["crates/annot/appearance::cloud_path"]
    ShapeCheck -->|TextMarkup| ExtGState["Apply /ExtGState Multiply Mode"]
    LinePath --> Stream["Object::Stream (/AP /N)"]
    CloudPath --> Stream
    ExtGState --> Stream

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `crates/annot/src/appearance.rs:1-77`, `crates/annot/src/appearance.rs:126-170`*

---

## 3. Links & Action Subsystem

Link annotations (§12.5.6.5) are handled in `pdfcraft-annot::links` [crates/annot/src/links.rs:1-3]. They encapsulate interactive rectangles with target navigation actions and visual highlight behaviors.

### Structs and Enums
* `LinkAction`: Enum supporting internal page navigation (`Page`), external URLs (`Uri`), and fallback opaque handlers (`Other`) [crates/annot/src/links.rs:9-16].
* `LinkStyle`: Configuration for border visibility, RGB color, line width, dashing, underlining, and click highlight styles [crates/annot/src/links.rs:18-30].
* `Highlight`: Click feedback behaviors (`None`, `Invert`, `Outline`, `Inset`) mapping to PDF `/H` codes (`N`, `I`, `O`, `P`) [crates/annot/src/links.rs:32-60].

Sources: `crates/annot/src/links.rs:1-60`

---

## 4. Automation Comments & Links Bridge

The `pdfcraft-automation` crate exposes comment and link tools to the automation engine, translating coordinate spaces between view-space (top-left origin, y-down) and PDF user-space [crates/automation/src/comments.rs:1-5, crates/automation/src/links.rs:1-3].

```mermaid
graph TD
    subcode["Code Entity Space"]
    AutomationRunner["pdfcraft_automation::Automation"] --> CommentAdd["comment_add() / link_add()"]
    CommentAdd --> CoordTrans["to_user() / view_to_user()"]
    CoordTrans --> EngineEdit["pdfcraft_engine::Edit"]
    EngineEdit --> CosMutate["pdfcraft_cos::Document Mutation"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

### Key Operations
* `comment_list`: Aggregates threaded annotations, filtering root comments from replies via `/InReplyTo` links and determining review status [crates/automation/src/comments.rs:101-137].
* `comment_add`: Supports shape creation (highlights, sticky notes, ink strokes, bounding boxes) and text-based finding via `page_texts` [crates/automation/src/comments.rs:139-155].
* `links_from_urls`: Scans document text streams using session parsers to auto-detect unlinked web addresses and batch-add link annotations [crates/automation/src/links.rs:116-126].

Sources: `crates/automation/src/comments.rs:1-137`, `crates/automation/src/links.rs:116-134`

---

## 5. XFDF & FDF Data Interchange

The `pdfcraft-xfdf` crate implements comment and form data exchange conforming to ISO 19444-1 (XFDF) and ISO 32000-2 §12.7.8 (FDF) [crates/xfdf/src/lib.rs:1-11].

```mermaid
graph TD
    subcode["Code Entity Space"]
    ImportEntry["pdfcraft_xfdf::import()"] --> FormatDetect{{"Detect Format"}}
    FormatDetect -->|XFDF| ParseXml["Parse XML Elements"]
    FormatDetect -->|FDF| ParsePdf["Parse FDF Dictionary Syntax"]
    FormatDetect -->|CSV| ParseCsv["Parse Tab/Comma Values"]
    ParseXml --> MergeAnnot["Merge /NM Conflicts & Apply to Document"]
    ParsePdf --> MergeAnnot
    ParseCsv --> FormCheck["Validate & Recalculate Field Values"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

### Interchange Mechanics
* `export_xfdf`: Serializes all document comments (including reply threads) and form fields into XML structures [crates/xfdf/src/lib.rs:169-196].
* `import`: Reconciles incoming comments by matching their unique name (`/NM`) properties to prevent duplication during re-import cycles, while piping form field values through validation rules [crates/xfdf/src/lib.rs:9-11].
* `Format`: Enum defining supported interchange targets (`Xfdf`, `Fdf`, `Xml`, `Csv`, `Txt`) [crates/xfdf/src/lib.rs:35-43].

Sources: `crates/xfdf/src/lib.rs:1-65`, `crates/xfdf/src/lib.rs:169-196`

---

# Page: Forms & Field Authoring

# Forms & Field Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/forms.rs](crates/automation/src/forms.rs)
- [crates/forms/src/actions.rs](crates/forms/src/actions.rs)
- [crates/forms/src/af.rs](crates/forms/src/af.rs)
- [crates/forms/src/appearance.rs](crates/forms/src/appearance.rs)
- [crates/forms/src/author.rs](crates/forms/src/author.rs)
- [crates/forms/src/detect.rs](crates/forms/src/detect.rs)
- [crates/forms/src/lib.rs](crates/forms/src/lib.rs)
- [crates/forms/src/tests.rs](crates/forms/src/tests.rs)
- [crates/ui-egui/src/forms_ui.rs](crates/ui-egui/src/forms_ui.rs)
- [crates/ui-egui/src/prepare.rs](crates/ui-egui/src/prepare.rs)
- [crates/ui-egui/tests/buttons.rs](crates/ui-egui/tests/buttons.rs)
- [crates/ui-egui/tests/forms.rs](crates/ui-egui/tests/forms.rs)
- [crates/ui-egui/tests/prepare.rs](crates/ui-egui/tests/prepare.rs)

</details>



### Purpose and Scope
This page documents the architecture and implementation of `pdfcraft-forms` (and its integration with `pdfcraft-ui-egui` and `pdfcraft-automation`), providing local-first, clean-room interactive forms support conforming to ISO 32000-2 §12.7. It covers terminal field models, hierarchical attribute inheritance, runtime value mutation, appearance stream generation (`/DA`, `/MK`, `/BS`), native AcroForm evaluation (`AF` functions without a JS engine), automatic field detection, authoring APIs, and user interface workflows.

Sources: `[crates/forms/src/lib.rs:1-13]()`, `[crates/ui-egui/src/prepare.rs:1-7]()`

---

## 1. Field Models & AcroForm Hierarchy

The interactive form architecture flattens the PDF interactive form dictionary hierarchy into terminal [`Field`] instances, tracking all associated [`Widget`] annotations across pages. Inherited attributes (`/FT`, `/Ff`, `/V`, `/DV`, `/DA`, `/Q`, `/MaxLen`) are resolved during document loading.

```mermaid
graph TD
    sub:Doc["Document [pdfcraft_cos::Document]"] -->|resolve root| Cat["Catalog Dict"]
    Cat -->|"/AcroForm"| Acro["AcroForm Dict"]
    Acro -->|"/Fields"| Tree["Field Tree (Node / Terminal)"]
    Tree -->|flatten| Term["Field struct [crates/forms/src/lib.rs]"]
    Term -->|contains| W1["Widget 1 [Widget]"]
    Term -->|contains| W2["Widget 2 [Widget]"]
    W1 -->|page index & rect| Page0["Page 0 Annotations"]
```
*Figure 1: Field Tree Flattening and Attribute Inheritance mapping PDF objects to `pdfcraft-forms` data structures.*

Sources: `[crates/forms/src/lib.rs:51-171]()`, `[crates/ui-egui/src/forms_ui.rs:47-128]()`

### Core Data Structures
- [`FieldKind`]: Enumerates supported field types including `Text`, `CheckBox`, `Radio`, `PushButton`, `Combo`, `List`, and `Signature` [crates/forms/src/lib.rs:52-60]().
- [`Widget`]: Represents a visual annotation instance on a page containing object references (`obj`), page index (`page`), bounding box (`rect`), state (`state`, `on_state`), tab position, and flags (`locked`, `hidden`) [crates/forms/src/lib.rs:87-104]().
- [`Field`]: Represents a terminal form node holding fully qualified names (`name`), object reference, kind, current `value` (`Vec<String>`), `default` values, `flags`, `max_len`, `options`, default appearance string (`da`), quadding, tooltips, widgets, actions, and button handlers [crates/forms/src/lib.rs:107-131]().
- [`FieldValue`]: Input payload enum used when mutating fields (`Text`, `Check`, `Radio`, `Choice`) [crates/forms/src/lib.rs:162-171]().

Sources: `[crates/forms/src/lib.rs:51-171]()`

---

## 2. Form Authoring & Modification

Form authoring is handled via `pdfcraft-forms::author`, exposing primitives to create, modify, duplicate, and delete fields (`NewField`, `FieldProps`, `Look`). 

```mermaid
graph TD
    UIAction["User Action / Tool [pdfcraft-ui-egui]"] -->|Edit::AddField| Engine["pdfcraft-engine session"]
    Engine -->|ensure_form| AcroForm["ensure_form [crates/forms/src/author.rs]"]
    AcroForm -->|Add Font /Helv| DR["/DR Resource Dict"]
    AcroForm -->|Create Field Dict| FieldObj["COS Object Dict"]
    FieldObj -->|Generate Appearance| AppStream["appearance::generate"]
    AppStream -->|Update Widget AP| DocMut["Document Update"]
```
*Figure 2: Form Authoring Pipeline mapping UI tools to COS document mutations.*

### Key Authoring Functions
- [`ensure_form`]: Validates or creates the document's `/AcroForm` root dictionary and populates standard resource fonts (`/Helv`, `/TiRo`, `/Cour`) in `/DR` [crates/forms/src/author.rs:105-146]().
- [`NewField`]: Specifies field categories to insert (`Text`, `Date`, `CheckBox`, `Radio`, `Combo`, `List`, `Button`, `Image`, `Signature`) [crates/forms/src/author.rs:14-42]().
- [`FieldProps`]: Struct representing editable properties in the Properties dialog (`name`, `tooltip`, `read_only`, `required`, `multiline`, `max_len`, `options`, `font_size`, `rect`, `look`, `format`, `validate`, `calculate`, `flags`, `quadding`, `default_value`, `locked`, `actions`, `check_style`) [crates/forms/src/author.rs:61-94]().

Sources: `[crates/forms/src/author.rs:1-146]()`

---

## 3. Appearance Stream Generation

Text, choice, and button widgets require explicit appearance streams (`/AP`) so PDF viewers can render them correctly without recalculating layouts.

- [`appearance::parse_da`]: Parses default appearance strings (`/DA`) to extract font resource names, font sizes (`0 Tf` for auto-sizing), and color operators (`g`, `rg`, `k`) [crates/forms/src/appearance.rs:31-54]().
- **Frame & Layout**: Computes background fills (`/MK` `/BG`), border styles (`/BS` or `/Border`), stroke colors (`/MK` `/BC`), and border styles including Beveled (`B`), Inset (`I`), Dashed (`D`), and Underline (`U`) [crates/forms/src/appearance.rs:105-168]().
- **Text Wrapping**: Multiline fields utilize font metrics from `pdfcraft-fonts` (`helvetica_width`) to wrap text lines inside the widget rectangle within a `/Tx BMC ... EMC` marked-content block [crates/forms/src/appearance.rs:1-11]().

Sources: `[crates/forms/src/appearance.rs:1-168]()`

---

## 4. Field Formatting, Validation & Calculation (`af`)

Real-world forms often embed JavaScript calls to Acrobat's standard form field (AF) helper functions. `pdfcraft-forms::af` provides a native execution engine for these functions without requiring a full JavaScript interpreter.

```mermaid
graph TD
    ScriptStr["Field Action Script String"] -->|pdfcraft-forms::af| Parser["Script Parser /_MAX_NESTING"]
    Parser -->|Match Pattern| AFNum["AFNumber_Format / AFDate_FormatEx"]
    Parser -->|Match Pattern| AFRange["AFRange_Validate"]
    Parser -->|Match Pattern| AFCalc["AFSimple_Calculate / Notation"]
    AFNum --> NativeRun["Native Rust Execution Pipeline"]
    AFRange --> NativeRun
    AFCalc --> NativeRun
```
*Figure 3: AcroForm AF Script Parsing and Native Execution Architecture.*

### AF Constructs
- [`Format`]: Native format handlers (`None`, `Number`, `Percent`, `Date`, `Time`, `Special`, `Mask`) [crates/forms/src/af.rs:15-31]().
- [`Validate`]: Validation rules such as numeric range checks (`AFRange_Validate`) [crates/forms/src/af.rs:34-40]().
- [`Calculate`]: Calculation operations including simple arithmetic (`AFSimple_Calculate` with `Sum`, `Product`, `Average`, `Minimum`, `Maximum`) and simplified field notation (`Notation`) [crates/forms/src/af.rs:75-84]().

Sources: `[crates/forms/src/af.rs:1-111]()`

---

## 5. Field Actions & Triggers

Interactive buttons and fields support actions executed upon specific user triggers (`/A` or `/AA`).

- [`Trigger`]: Events such as mouse-up (`/U`), mouse-enter, mouse-exit, focus, and blur.
- [`FieldAction`]: Supported actions include `ResetForm`, `Named` navigation (e.g., `NextPage`), `Hide` (toggling widget visibility), and `JavaScript` execution (falling back to `pdfcraft-js` when required).

Sources: `[crates/forms/src/lib.rs:24]`, `[crates/ui-egui/tests/buttons.rs:1-134]()`

---

## 6. Automatic Field Detection

`pdfcraft-forms::detect` scans a page's content stream for visual drawing primitives (`re`, straight horizontal line rules) and text words to automatically propose form field locations and auto-name them based on nearby labels.

- [`page_shapes`]: Extracts stroked/filled rectangles and horizontal rules from page content operations [crates/detect.rs:43-117]().
- [`Candidate`]: Proposes field boundaries and infers field type (`Text`, `CheckBox`) and field name from adjacent label tokens [crates/detect.rs:29-40]().

Sources: `[crates/forms/src/detect.rs:1-181]()`

---

## 7. UI & Automation Integration

Interactive form workflows are surfaced in the desktop frontend (`pdfcraft-ui-egui`) and headless automation harness (`pdfcraft-automation`).

- **Form Preparation UI**: `pdfcraft_ui_egui::prepare` provides the "Prepare Form" mode where users select field tools (`FieldTool`), drag or click to place fields, move/resize via screen handles, and configure properties [crates/ui-egui/src/prepare.rs:21-136]().
- **Form Filling UI**: `pdfcraft_ui_egui::forms_ui` handles runtime form filling, in-place text editing, checkbox toggling, date picker calendars, and button click routing [crates/ui-egui/src/forms_ui.rs:1-157]().
- **Headless Automation**: `pdfcraft_automation::forms` exposes JSON-RPC / CLI tools to list fields, fill values in batches with a single undo step, clear forms, and author field properties [crates/automation/src/forms.rs:1-126]().

Sources: `[crates/ui-egui/src/prepare.rs:21-136]`, `[crates/ui-egui/src/forms_ui.rs:1-157]`, `[crates/automation/src/forms.rs:1-126]()`

---

# Page: Content Editing & Page Marks

# Content Editing & Page Marks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/content.rs](crates/automation/src/content.rs)
- [crates/edit/src/added.rs](crates/edit/src/added.rs)
- [crates/edit/src/images.rs](crates/edit/src/images.rs)
- [crates/edit/src/lib.rs](crates/edit/src/lib.rs)
- [crates/edit/src/tests.rs](crates/edit/src/tests.rs)
- [crates/edit/src/text.rs](crates/edit/src/text.rs)
- [crates/ui-egui/src/edit_text_ui.rs](crates/ui-egui/src/edit_text_ui.rs)
- [crates/ui-egui/src/marks_ui.rs](crates/ui-egui/src/marks_ui.rs)
- [crates/ui-egui/tests/editing.rs](crates/ui-egui/tests/editing.rs)
- [crates/ui-egui/tests/marks.rs](crates/ui-egui/tests/marks.rs)

</details>



## Purpose and Scope

The `pdfcraft-edit` crate (along with its frontend bindings in `pdfcraft-ui-egui` and automation layers in `pdfcraft-automation`) provides mechanisms for modifying existing PDF page contents. This includes in-place text line and paragraph block rewriting, font fallback handling, image manipulation (moving, resizing, rotating, and replacing XObjects), adding dynamic page marks (Headers, Footers, Watermarks, and Backgrounds with token expansion like Bates numbering), and user-added content layers. 

Sources: `crates/edit/src/lib.rs:1-16` [crates/edit/src/lib.rs](), `crates/edit/src/text.rs:1-12` [crates/edit/src/text.rs]()

---

## Text Line & Block Rewriting

Text editing in PdfCraft operates at the level of individual text lines (`TextLine`) and grouped paragraphs (`TextBlock`) parsed from content streams. 

### Architecture and Data Flow

When a user selects text on a page, `pdfcraft-edit` extracts runs of text-showing operators inside a `BT ... ET` block sharing a common baseline. Replacing a line rewrites only the specific content stream by locating the operators via `splice()` and emitting new text-showing primitives while preserving positioning operators (`Td`, `T*`, etc.) so subsequent lines maintain their vertical and horizontal offsets.

```mermaid
graph TD
    subcode["NaturalLanguageSpace: Text Editing & Rewriting"]
    UserText["User Text Input"] --> EditEng["pdfcraft_engine::Edit / TextBlock"]
    EditEng --> TextMod["pdfcraft_edit::TextLine"]
    TextMod --> SpliceOp["crates/edit/src/text.rs:splice()"]
    SpliceOp --> StreamWrite["COS Object Stream Serializer"]

    Sources: "Sources: crates/edit/src/text.rs:23-45, crates/edit/src/text.rs:176-189"
```
Sources: `crates/edit/src/text.rs:23-45` [crates/edit/src/text.rs](), `crates/edit/src/text.rs:176-189` [crates/edit/src/text.rs]()

### Font Substitution & Type3 Fallback

When rewriting text, PdfCraft checks whether the font mapped to the line contains the required character codes and glyph definitions. If every character has a glyph in the original font, it is reused. Otherwise, the text is set in standard Helvetica (`WinAnsi` encoding) added to page resources as `/PCHelv`, and the edit result flags that a font substitution occurred.

Sources: `crates/edit/src/text.rs:1-12` [crates/edit/src/text.rs](), `crates/edit/src/lib.rs:13-14` [crates/edit/src/lib.rs]()

---

## Page Marks (Headers, Footers, Watermarks & Backgrounds)

Page marks implement standard publishing layout features corresponding to Acrobat's "Add Header and Footer", "Watermark", and "Background" capabilities.

### Storage and Artifact Tagging

Marks are stored as discrete content streams appended to (or, for backgrounds and behind-content watermarks, prepended to) the page's `/Contents` array. To ensure PDF viewers and screen readers ignore them during normal text selection, they are wrapped in marked-content artifacts (§14.8.2.2):
`/Artifact <</Type /Pagination /Subtype /Header /PCMark /HeaderFooter>> BDC ... EMC`

The `/PCMark` dictionary key tracks the mark type, allowing updates or removals without decompressing the entire page content stream.

Sources: `crates/edit/src/lib.rs:1-16` [crates/edit/src/lib.rs](), `crates/edit/src/tests.rs:71-120` [crates/edit/src/tests.rs]()

### Token Expansion and Bates Numbering

Header and footer strings support token expansion for page counts, dates, and Bates numbers (`<<Bates Number#6#100#ABC#-X>>`).

```mermaid
graph TD
    subcode["NaturalLanguageSpace: Page Mark Generation"]
    TokenInput["HeaderFooter.text template string"] --> ExpandFn["expand() function"]
    ExpandFn --> BatesGen["Bates Number Generator"]
    ExpandFn --> DateFmt["Date Formatter"]
    BatesGen --> StreamOut["Page Mark Content Stream"]
    DateFmt --> StreamOut

    Sources: "Sources: crates/edit/src/lib.rs:50-67, crates/edit/src/tests.rs:58-66"
```
Sources: `crates/edit/src/lib.rs:50-67` [crates/edit/src/lib.rs](), `crates/edit/src/tests.rs:58-66` [crates/edit/src/tests.rs]()

---

## Content Additions & Image Management

Users can add floating text boxes and images over existing pages via `AddedText` and `AddedImage` structures bundled inside the `Content` enum.

### Image Transformations & XObjects

Existing page images (`PageImage`) are identified by scanning drawing operations (`Do`) and resolved against page `/XObject` dictionaries. Transformations such as scaling, rotation, and cropping are computed via user-space matrix operations (`matrix()` in `AddedImage` and `turn_about_centre()` / `rect_to_rect()` in `images.rs`).

```mermaid
graph TD
    subcode["NaturalLanguageSpace: Image Manipulation & Content Pipeline"]
    UserAction["UI Drag/Resize/Rotate"] --> ImgChange["pdfcraft_edit::images::ImageChange"]
    ImgChange --> MatrixComp["Matrix Transformation (cm/Q)"]
    MatrixComp --> StreamRew["Stream Splice & Object Update"]
    StreamRew --> DocSave["pdfcraft_cos::Document Incremental Save"]

    Sources: "Sources: crates/edit/src/images.rs:13-100, crates/edit/src/images.rs:103-156"
```
Sources: `crates/edit/src/images.rs:13-100` [crates/edit/src/images.rs](), `crates/edit/src/images.rs:103-156` [crates/edit/src/images.rs](), `crates/edit/src/added.rs:115-154` [crates/edit/src/added.rs]()

---

## UI Integration & Automation

Frontend workflows in `pdfcraft-ui-egui` expose these editing primitives through interactive overlay controls and dialog states:

* **Text Editing UI (`edit_text_ui.rs`)**: Manages `LineEditor` states, rendering bounding boxes over paragraphs, capturing live text modifications, and applying style changes through `extras_panel()`.
* **Marks Dialogs (`marks_ui.rs`)**: Manages `MarksDraft` structures, page range subset filtering (`PageRange`), and schematic page preview rendering.
* **Automation Bridge (`crates/automation/src/content.rs`)**: Exposes JSON-RPC tool handlers (`content_list`, `page_add_text`, `page_add_image`, `content_update`) converting normalized top-left coordinates into PDF display space coordinates.

Sources: `crates/ui-egui/src/edit_text_ui.rs:15-40` [crates/ui-egui/src/edit_text_ui.rs](), `crates/ui-egui/src/marks_ui.rs:19-70` [crates/ui-egui/src/marks_ui.rs](), `crates/automation/src/content.rs:68-130` [crates/automation/src/content.rs]()

---

# Page: Redaction, Security & Signatures

# Redaction, Security & Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/redact.rs](crates/automation/src/redact.rs)
- [crates/automation/src/signing.rs](crates/automation/src/signing.rs)
- [crates/redact/README.md](crates/redact/README.md)
- [crates/redact/src/interp.rs](crates/redact/src/interp.rs)
- [crates/redact/src/lib.rs](crates/redact/src/lib.rs)
- [crates/redact/src/tags.rs](crates/redact/src/tags.rs)
- [crates/redact/src/tests.rs](crates/redact/src/tests.rs)
- [crates/sign/Cargo.toml](crates/sign/Cargo.toml)
- [crates/sign/src/der.rs](crates/sign/src/der.rs)
- [crates/sign/src/keychain.rs](crates/sign/src/keychain.rs)
- [crates/sign/src/keys.rs](crates/sign/src/keys.rs)
- [crates/sign/src/lib.rs](crates/sign/src/lib.rs)
- [crates/sign/src/pdf.rs](crates/sign/src/pdf.rs)
- [crates/sign/src/pkcs12.rs](crates/sign/src/pkcs12.rs)
- [crates/sign/src/x509.rs](crates/sign/src/x509.rs)
- [crates/sign/tests/crypto.rs](crates/sign/tests/crypto.rs)
- [crates/sign/tests/data/README.md](crates/sign/tests/data/README.md)
- [crates/sign/tests/pdf.rs](crates/sign/tests/pdf.rs)
- [crates/ui-egui/src/redact_ui.rs](crates/ui-egui/src/redact_ui.rs)
- [crates/ui-egui/src/sign_ui.rs](crates/ui-egui/src/sign_ui.rs)
- [crates/ui-egui/tests/signing.rs](crates/ui-egui/tests/signing.rs)

</details>



This page documents the architecture and implementation of redaction, security, and digital signatures in PdfCraft, implemented primarily across `pdfcraft-redact` and `pdfcraft-sign`. These components provide local-first, clean-room equivalents to Acrobat Pro’s security, permanent content removal, and PAdES-compliant digital signing features.

---

## 1. Redaction Architecture & Execution (`pdfcraft-redact`)

Redaction in PdfCraft (Layer L4) is a multi-phase process that transforms vector graphics, raster images, and text streams to permanently remove sensitive content, replacing marks with colored boxes and optional overlay texts [crates/redact/src/lib.rs:1-14]().

### 1.1 Redaction Marks & Lifecycle
Content is marked for redaction via Redact annotations (`/Subtype /Redact`, ISO 32000-2 §12.5.6.23) created via `pdfcraft-annot` or automation tools [crates/redact/src/lib.rs:3-5](). 
* The `marks` function parses a document page-by-page, extracting quadpoints (`/QuadPoints`) or bounding rectangles (`/Rect`), fill colors (`/IC`), and overlay configurations [crates/redact/src/lib.rs:131-168]().
* The overlay look is parsed from the default appearance string (`/DA`), alignment (`/Q`), and repetition flags (`/Repeat`) [crates/redact/src/lib.rs:64-91]().

Sources: [crates/redact/src/lib.rs:1-168]()

### 1.2 Content Interpreter & Verification Pass
The core redaction execution relies on a stateful content stream interpreter (`pdfcraft-redact::interp`) [crates/redact/src/interp.rs:1-19](). It tracks the transformation matrix (CTM) stack, text state (fonts, sizes, spacing, scaling, rise, leading), and text matrices to map every glyph, image, and path into user space coordinates [crates/redact/src/interp.rs:38-48]().

1. **Text Glyphs:** Glyphs whose bounding boxes overlap a redaction region are excised from `Tj`, `TJ`, `'`, and `"` operators, replaced with relative horizontal displacements in `TJ` arrays so surrounding text maintains its exact layout [crates/redact/src/interp.rs:6-8]().
2. **Images:** Fully covered inline/XObject images have their draw operator (`Do`) removed. Partly covered XObject images have their obscured pixels cleared (or are re-encoded if codec properties permit) [crates/redact/src/interp.rs:8-11]().
3. **Vectors & Shadings:** Fully covered paths are removed; partly covered paths are clipped [crates/redact/src/interp.rs:11-13]().
4. **Form XObjects:** Rewritten recursively using copy-on-write semantics so shared pages remain unaffected [crates/redact/src/interp.rs:13-15]().
5. **Verification Pass (`Mode::Verify`):** A strict post-execution pass re-reads every redacted page. If any residue glyph or inline image remains under a redaction zone, the entire transaction fails-closed (`RedactError::Residue`), ensuring data is never partially redacted [crates/redact/src/lib.rs:12-14](), [crates/redact/src/interp.rs:31-35]().

Sources: [crates/redact/src/lib.rs:1-14](), [crates/redact/src/interp.rs:1-59]()

### Diagram: Redaction Flow from Natural Language to Code Entity Space
This diagram maps user-facing redaction commands and operations to their backing code entities.

```mermaid
graph TD
  UserCommand[""User Marks / Applies Redaction""] --> AutomationLayer[""Automation: redact_apply()""]
  AutomationLayer --> LibApply[""pdfcraft_redact::apply()""]
  LibApply --> InterpProcess[""pdfcraft_redact::interp::process()""]
  
  subgraph CodeSpace[""Code Entity Space""]
    InterpProcess --> ScopeCheck[""Scope::hits() / Scope::covered()""]
    ScopeCheck --> TextRewrite[""Text / TJ operator excision""]
    ScopeCheck --> ImageClear[""image::clear_pixels()""]
    ScopeCheck --> VerifyMode[""Mode::Verify (Fail-Closed Check)""]
  end

  VerifyError[""RedactError::Residue""] -.-> VerifyMode
  VerifyMode --> ReportGen[""pdfcraft_redact::Report""]
```
Sources: [crates/redact/src/lib.rs:1-14](), [crates/redact/src/interp.rs:1-59](), [crates/automation/src/redact.rs:87-101]()

---

## 2. Cryptographic Primitives & DER Stack (`pdfcraft-sign`)

The `pdfcraft-sign` crate provides a zero-heavy, pure-Rust cryptographic stack augmented with platform-specific optimizations (such as `aws-lc-rs` for native RSA private key operations under ADR-0009) [crates/sign/src/lib.rs:1-6](), [crates/sign/src/keys.rs:1-6]().

### 2.1 DER Reader/Writer (`pdfcraft-sign::der`)
ITU-T X.690 DER decoding and encoding are handled via a lightweight `Tlv` (Tag-Length-Value) structure [crates/sign/der.rs:1-5]().
* `Tlv::parse` borrows from input slices and retains the raw byte encoding (`raw`), allowing signature verifications to occur over the exact byte sequences signed without re-serialization artifacts [crates/sign/src/der.rs:39-47]().
* Built-in helpers support parsing OIDs (`oid`), integers (`u64`, `uint_bytes`), bit strings (`bits`), multi-format text strings (`text`), and UTC/Generalized times (`Time`) [crates/sign/src/der.rs:105-173]().

Sources: [crates/sign/src/der.rs:1-186]()

### 2.2 X.509 Certificates (`pdfcraft-sign::x509`)
X.509 certificates (RFC 5280) are parsed into strongly-typed `Certificate` and `Name` models [crates/sign/src/x509.rs:1-3]().
* Distinguished names (`Name`) preserve raw DER byte representations (`raw`) for exact issuer-to-subject chain matching [crates/sign/src/x509.rs:15-20]().
* Certificate attributes, basic constraints (`is_ca`), key usages (`key_usage`), and subject key identifiers are extracted during parsing [crates/sign/src/x509.rs:125-178]().

Sources: [crates/sign/src/x509.rs:1-178]()

### 2.3 Keys, Digests & Signing Schemes (`pdfcraft-sign::keys`)
* **Digests:** Supported algorithms include SHA-1, SHA-256, SHA-384, and SHA-512 wrapped in `DigestAlg` [crates/sign/src/keys.rs:31-38]().
* **Public & Private Keys:** Parsed from `SubjectPublicKeyInfo` structures supporting RSA, P-256, and P-384 curves (`PublicKey`) [crates/sign/src/keys.rs:133-160]().
* **Schemes:** Supports RSASSA-PKCS1-v1_5, RSASSA-PSS, and ECDSA with RFC 6979 deterministic nonces [crates/sign/src/keys.rs:92-98]().

Sources: [crates/sign/src/keys.rs:1-169]()

### Diagram: Cryptographic Validation & Parsing Flow
```mermaid
graph TD
  RawBytes[""Raw DER Certificate/CMS Bytes""] --> TlvParse[""der::Tlv::parse_all()""]
  TlvParse --> CertParse[""x509::Certificate::parse()""]
  
  subgraph CryptoStack[""Code Entity Space: sign module""]
    CertParse --> SpkiExtract[""keys::PublicKey::from_spki()""]
    SpkiExtract --> SigVerify[""DigestAlg & Scheme verification""]
    SigVerify --> ChainCheck[""TrustStore / Validation Pass""]
  end

  ChainCheck --> SignatureStatus[""SignatureStatus::Valid / Unknown / Invalid""]
```
Sources: [crates/sign/src/der.rs:51-81](), [crates/sign/src/x509.rs:125-128](), [crates/sign/src/keys.rs:141-160]()

---

## 3. Digital IDs & Keystores (PKCS#12 & Keychain)

### 3.1 PKCS#12 Digital IDs (`pdfcraft-sign::pkcs12`)
Digital ID files (`.p12` / `.pfx`, RFC 7292) used by Acrobat and OpenSSL are fully supported for reading and writing [crates/sign/src/pkcs12.rs:1-8]().
* **Decryption:** Supports PBES2 (PBKDF2 with HMAC-SHA variants, AES-CBC, 3DES-CBC) and legacy PKCS#12 PBE schemes [crates/sign/src/pkcs12.rs:3-5]().
* **Derivation:** Implements the PKCS#12 KDF (`pkcs12_kdf`) and PBKDF2 parameters [crates/sign/src/pkcs12.rs:61-100]().
* **DigitalId struct:** Encapsulates the extracted `PrivateKey`, main `Certificate`, optional certificate chain (`chain`), and `friendly_name` [crates/sign/src/pkcs12.rs:41-50]().

Sources: [crates/sign/src/pkcs12.rs:1-50]()

### 3.2 Platform Keychains (`pdfcraft-sign::keychain`)
On macOS targets (`#[cfg(target_os = "macos")]`), signing identities can be resolved directly from the system Keychain using reference strings (`keychain:`) [crates/ui-egui/src/sign_ui.rs:165-171]().

Sources: [crates/sign/src/keychain.rs:1-1](), [crates/ui-egui/src/sign_ui.rs:165-171]()

---

## 4. PAdES Signing and Document Validation

### 4.1 Signature Fields & Incremental Saves (`pdfcraft-sign::pdf`)
Signing a document injects or populates a signature dictionary (`/Sig`) and creates an incremental save (`write_incremental`) that appends the new signature bytes without invalidating prior document revisions (ISO 32000-2 §12.8, ETSI EN 319 142 PAdES B-B) [crates/sign/src/lib.rs:1-6]().
* `pdf::sign` constructs the CMS detached signature (`ETSI.CAdES.detached`), calculating byte-range byte hashes over the document with the signature placeholder zeroed out.
* `pdf::validate` checks document integrity, modification history, and signer certificate chains against a `TrustStore`.

Sources: [crates/sign/src/lib.rs:1-24]()

### 4.2 UI Workflows & Interaction (`pdfcraft-ui-egui::sign_ui`)
The egui interface provides a complete tool suite for digital signatures:
* **Interactive Dragging:** Users can drag signature rectangles directly onto document pages (`page_input`) or select pre-existing empty signature fields [crates/ui-egui/src/sign_ui.rs:125-158]().
* **SignDraft State Machine:** Guides users through choosing an existing Digital ID or configuring a new one (`SignStep::Choose`, `SignStep::Configure`, `SignStep::SignAs`) [crates/ui-egui/src/sign_ui.rs:26-34](), [crates/ui-egui/src/sign_ui.rs:76-93]().
* **NewIdDraft:** Supports generating self-signed RSA or P-256 certificates with customizable distinguished name attributes and password protection [crates/ui-egui/src/sign_ui.rs:40-73]().

Sources: [crates/ui-egui/src/sign_ui.rs:1-112]()

---

# Page: Export, Printing, Preflight, OCR & Accessibility

# Export, Printing, Preflight, OCR & Accessibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/a11y/src/lib.rs](crates/a11y/src/lib.rs)
- [crates/a11y/src/structure.rs](crates/a11y/src/structure.rs)
- [crates/a11y/src/tests.rs](crates/a11y/src/tests.rs)
- [crates/automation/src/a11y.rs](crates/automation/src/a11y.rs)
- [crates/automation/src/printing.rs](crates/automation/src/printing.rs)
- [crates/content/src/lib.rs](crates/content/src/lib.rs)
- [crates/cos/src/lib.rs](crates/cos/src/lib.rs)
- [crates/export/src/lib.rs](crates/export/src/lib.rs)
- [crates/export/src/zip.rs](crates/export/src/zip.rs)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/ocr/src/lib.rs](crates/ocr/src/lib.rs)
- [crates/preflight/src/lib.rs](crates/preflight/src/lib.rs)
- [crates/print/README.md](crates/print/README.md)
- [crates/print/src/lib.rs](crates/print/src/lib.rs)
- [crates/print/src/spool.rs](crates/print/src/spool.rs)
- [crates/print/src/tests.rs](crates/print/src/tests.rs)
- [crates/ui-egui/src/a11y_ui.rs](crates/ui-egui/src/a11y_ui.rs)
- [crates/ui-egui/src/print_ui.rs](crates/ui-egui/src/print_ui.rs)
- [crates/ui-egui/tests/print.rs](crates/ui-egui/tests/print.rs)

</details>



This section covers the L4 feature crates in PdfCraft responsible for document interchange, physical output formatting, optical character recognition, accessibility structure management, and preflight compliance auditing (`pdfcraft-export`, `pdfcraft-print`, `pdfcraft-ocr`, `pdfcraft-a11y`, and `pdfcraft-preflight`). These subsystems bridge raw PDF content streams with external formats, hardware devices, assistive technologies, and document validation standards.

---

## 1. Document Export Pipeline (`pdfcraft-export`)

The `pdfcraft-export` crate converts rendered and structured PDF pages into flowing document formats like Word, HTML, and RTF. Rather than translating low-level graphic operators directly, the engine reduces each page into a high-level representation comprising paragraphs, sizes, bounding boxes, images, and detected tables [`crates/export/src/lib.rs:1-62`]().

### Core Data Structures & Flow
- [`Block`](`crates/export/src/lib.rs:16-24`) represents a text paragraph with its user-space rectangle `[x0, y0, x1, y1]`, font size, and style flags (`bold`, `italic`).
- [`Image`](`crates/export/src/lib.rs:28-33`) holds encoded payload bytes (`ext: "png" | "jpg"`) and positioning rectangles.
- [`Table`](`crates/export/src/lib.rs:57-61`) and [`Cell`](`crates/export/src/lib.rs:46-52`) capture tabular layouts by clustering short cell blocks along vertical and horizontal coordinates [`crates/export/src/lib.rs:111-170`]().
- [`Zip`](`crates/export/src/zip.rs:25-31`) provides an in-memory zip archive builder (supporting DEFLATE and STORE methods) used when packaging Office-compatible export formats [`crates/export/src/zip.rs:1-89`]().

```mermaid
graph TD
    PDFDoc["Document Object Model"] --> EngineReduction["Page Reduction Engine"]
    EngineReduction --> PageStruct["Page struct (crates/export/src/lib.rs)"]
    PageStruct --> BlockItems["Block Vec (Paragraphs)"]
    PageStruct --> ImageItems["Image Vec (Raster Assets)"]
    PageStruct --> TableDetection["tables() & is_cell_like()"]
    TableDetection --> TableStruct["Table Struct"]
    BlockItems --> Writers["Flowing Document Writers (HTML/RTF/Word)"]
    TableStruct --> Writers
    ImageItems --> Writers
    Writers --> ZipBuilder["Zip Struct (crates/export/src/zip.rs)"]
    ZipBuilder --> OutputPackage["Exported Archive"]

    sub5["Code Entity Space"]
    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class PageStruct,ZipBuilder,TableStruct code
```
*Diagram 1: Export pipeline bridging document model to archive writers.*
Sources: `crates/export/src/lib.rs:1-178`, `crates/export/src/zip.rs:25-89`

---

## 2. Printing & Spooling (`pdfcraft-print`)

The `pdfcraft-print` crate manages page imposition and hardware handoff, matching Adobe Acrobat's print dialog capabilities. It lays out selected pages onto printable physical sheets (`Sheet`, `Placement`) and interfaces with system print spoolers [`crates/print/src/lib.rs:1-193`]().

### Layout Engine & Imposition Modes
- [`Layout`](`crates/print/src/lib.rs:87-106`) defines sizing strategies:
  - [`SizeMode`](`crates/print/src/lib.rs:51-58`): `Fit`, `Actual`, `Shrink`, or `Custom(f64)` scale percentages.
  - `Multiple`: Grid layout (`cols` × `rows`), supporting [`PageOrder`](`crates/print/src/lib.rs:61-69`) variants like `Horizontal`, `Vertical`, and `CutStack` (for single-sided pile cutting).
  - `Booklet`: Saddle-stitched spreads with configurable binding edges [`crates/print/src/lib.rs:79-84`]().
  - `Poster`: Tile scaling with configurable overlaps and cut marks.
- [`Settings`](`crates/print/src/lib.rs:146-155`) encapsulates target pages, standard paper definitions [`PAPERS`](`crates/print/src/lib.rs:163-171`), and orientation [`Orientation`](`crates/print/src/lib.rs:43-48`).

### Spooler Integration
- [`spool::Job`](`crates/print/src/spool.rs:21-30`) controls copies, collation, duplexing [`Duplex`](`crates/print/src/spool.rs:13-19`), and grayscale flags.
- [`spool::submit`](`crates/print/src/spool.rs:99-121`) queries CUPS via `lpstat` and dispatches print jobs via the `lp` command line utility on Unix systems [`crates/print/src/spool.rs:38-82`]().

```mermaid
graph TD
    PrintUI["PrintDraft (crates/ui-egui/src/print_ui.rs)"] --> SettingsObj["print::Settings (crates/print/src/lib.rs)"]
    SettingsObj --> ImpositionEngine["impose() & layout()"]
    ImpositionEngine --> SheetStruct["Sheet & Placement Structs"]
    SheetStruct --> PrintReadyPDF["Garbage-Collected PDF Bytes"]
    PrintReadyPDF --> SpoolJob["spool::Job (crates/print/src/spool.rs)"]
    SpoolJob --> CUPSInterface["lp / lpstat Subsystem"]

    sub6["Code Entity Space"]
    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class SettingsObj,SheetStruct,SpoolJob code
```
*Diagram 2: Printing and spooling data flow.*
Sources: `crates/print/src/lib.rs:1-217`, `crates/print/src/spool.rs:7-121`, `crates/ui-egui/src/print_ui.rs:27-133`

---

## 3. OCR Engine & Searchable PDFs (`pdfcraft-ocr`)

The `pdfcraft-ocr` crate integrates the `ocrs` text recognition library with `rten` neural network models to extract text from rasterized page content [`crates/ocr/src/lib.rs:1-11`]().

### Recognition Pipeline
- [`Models`](`crates/ocr/src/lib.rs:37-41`) locates detection (`text-detection.rten`) and recognition (`text-recognition.rten`) weights via environment variables (`PDFCRAFT_MODELS`), resource paths, or workspace asset folders [`crates/ocr/src/lib.rs:52-68`]().
- [`Ocr::recognize`](`crates/ocr/src/lib.rs:113-145`) processes image byte buffers (RGBA/RGB/Gray), detects text lines, and extracts bounding boxes into [`Line`](`crates/ocr/src/lib.rs:79-83`) and [`Word`](`crates/ocr/src/lib.rs:72-76`) structures.
- [`PlacedWord`](`crates/ocr/src/lib.rs:151-156`) maps pixel coordinates back into PDF user space, enabling the generation of invisible text layers (rendering mode 3) [`crates/ocr/src/lib.rs:1-10`]().

```mermaid
graph TD
    RawImage["Raster Page Pixels"] --> OcrEngine["Ocr::recognize() (crates/ocr/src/lib.rs)"]
    OcrEngine --> RtenModel["rten Neural Models (.rten)"]
    RtenModel --> WordResults["Word & Line Structs"]
    WordResults --> PlacedWordStruct["PlacedWord::place()"]
    PlacedWordStruct --> UserSpaceText["Invisible Text Content Stream (Mode 3)"]
    UserSpaceText --> SearchablePDF["Searchable PDF Document"]

    sub7["Code Entity Space"]
    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class OcrEngine,PlacedWordStruct code
```
*Diagram 3: OCR text recognition and user-space placement pipeline.*
Sources: `crates/ocr/src/lib.rs:37-168`

---

## 4. Accessibility, Structure Trees & Alt Text (`pdfcraft-a11y`)

The `pdfcraft-a11y` crate parses PDF logical structure trees (ISO 32000-2 §14.7–14.8) to audit compliance against universal accessibility rules and manage alternative text attributes [`crates/a11y/src/structure.rs:1-120`]().

### Structure & Rule Verification
- [`Tree`](`crates/a11y/src/structure.rs:96-102`) reads the `/StructTreeRoot`, resolving role maps and element hierarchies into indexed vectors of [`Elem`](`crates/a11y/src/structure.rs:79-93`) nodes [`crates/a11y/src/structure.rs:105-120`]().
- [`Rule`](`crates/a11y/src/lib.rs`) checks categories such as alternate text (`FiguresAltText`, `OtherElementsAltText`), table formatting (`TableRows`, `TableHeaders`), list tags, and heading hierarchies [`crates/a11y/src/structure.rs:166-205`]().
- Interactive remediation tools (exposed via automation and UI) update alternate text or mark figures decorative using [`Edit::SetAltText`](`crates/automation/src/a11y.rs:130`) and [`Edit::MarkDecorative`](`crates/automation/src/a11y.rs:128`) commands [`crates/automation/src/a11y.rs:105-135`]().

```mermaid
graph TD
    PDFRoot["PDF Catalog /StructTreeRoot"] --> TreeReader["Tree::read() (crates/a11y/src/structure.rs)"]
    TreeReader --> ElemNodes["Elem Struct Hierarchy"]
    ElemNodes --> RuleVerifier["Tree::rule() (Rule Evaluation)"]
    RuleVerifier --> FindingStruct["Finding Structs (Passed/Failed/Manual)"]
    FindingStruct --> ReportGen["report_json() / report_html()"]
    ReportGen --> Remediation["Automation / GUI Alt-Text Fixes"]
    Remediation --> EngineEdit["Edit::SetAltText / Edit::MarkDecorative"]

    sub8["Code Entity Space"]
    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class TreeReader,ElemNodes,RuleVerifier,EngineEdit code
```
*Diagram 4: Accessibility structure evaluation and remediation flow.*
Sources: `crates/a11y/src/structure.rs:79-205`, `crates/automation/src/a11y.rs:29-136`

---

## 5. Preflight Checks & Validation (`pdfcraft-preflight`)

The `pdfcraft-preflight` subsystem validates documents against professional print and archival specifications (such as PDF/X and PDF/A standards). It inspects color spaces, font embedding requirements, missing bounding boxes, transparency flattenings, and structural integrity constraints before production handoff.

---

Sources:
- `crates/export/src/lib.rs:1-178`
- `crates/export/src/zip.rs:25-89`
- `crates/print/src/lib.rs:1-217`
- `crates/print/src/spool.rs:7-121`
- `crates/ocr/src/lib.rs:37-168`
- `crates/a11y/src/structure.rs:79-205`
- `crates/automation/src/a11y.rs:29-136`

---

# Page: Document Comparison & JavaScript

# Document Comparison & JavaScript

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/a11y/src/alt.rs](crates/a11y/src/alt.rs)
- [crates/compare/src/lib.rs](crates/compare/src/lib.rs)
- [crates/filters/src/flate.rs](crates/filters/src/flate.rs)
- [crates/filters/src/lib.rs](crates/filters/src/lib.rs)
- [crates/js/src/lib.rs](crates/js/src/lib.rs)
- [crates/js/src/tests.rs](crates/js/src/tests.rs)
- [crates/optimize/src/images.rs](crates/optimize/src/images.rs)
- [crates/ui-egui/src/compare_ui.rs](crates/ui-egui/src/compare_ui.rs)
- [crates/ui-egui/tests/compare.rs](crates/ui-egui/tests/compare.rs)
- [crates/ui-egui/tests/javascript.rs](crates/ui-egui/tests/javascript.rs)

</details>



This page details the implementation of document comparison and Acrobat-compatible JavaScript interpretation within PdfCraft. Specifically, it covers the `pdfcraft-compare` crate for word-level document diffing, its integration into the `pdfcraft-ui-egui` frontend, and the `pdfcraft-js` crate which embeds the Boa JavaScript engine to execute form validation, calculation, keystroke scripts, and document-level actions inside a hardened sandbox.

---

## 1. Diff Engine (`pdfcraft-compare`)

The `pdfcraft-compare` crate extracts words in reading order from two documents and computes their differences. Rather than relying on simple line-by-line diffs, it uses Myers' $O((N+M)\cdot D)$ diff algorithm combined with a prefix/suffix optimization and Patience diff anchors for long text bodies.

### Algorithm & Data Structures
Words are represented by the `Word` struct, capturing their text string, 0-based page number, and user-space bounding box `[f64; 4]` [crates/compare/src/lib.rs:11-18](). 

The diff pipeline operates as follows:
1. **Common Prefix/Suffix Stripping**: Matching words at the start and end of the word sequences `a` and `b` are stripped and marked as `Op::Equal` [crates/compare/src/lib.rs:90-93]().
2. **Patience Anchors**: For segments longer than `DIRECT` (3,000 words), `anchors()` computes unique words appearing exactly once in both sides to find Longest Increasing Subsequence (LIS) alignment points, breaking the problem into smaller sub-problems [crates/compare/src/lib.rs:84-156]().
3. **Myers Diff**: Core edit scripts (`Op::Equal`, `Op::Delete`, `Op::Insert`) are computed on the remaining segments [crates/compare/src/lib.rs:158-197]().
4. **Change Grouping**: Raw edit operations are grouped into `Change` items possessing an old `Side` and new `Side`, recording merged line rectangles for highlighting [crates/compare/src/lib.rs:38-55]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Two PDF Documents"] --> B["Word Extraction in Reading Order"]
        B --> C["Word Sequences a and b"]
    end
    subgraph CodeSpace["Code Entity Space"]
        C --> D["fn diff(a: &[u64], b: &[u64], out: &mut Vec<Op>, depth: usize)"]
        D --> E["fn anchors(a: &[u64], b: &[u64])"]
        D --> F["fn myers(a: &[u64], b: &[u64]) -> Vec<Op>"]
        F --> G["Comparison struct containing Vec<Change>"]
    end
```

Sources: [crates/compare/src/lib.rs:11-197]()

---

## 2. Document Comparison UI & Reporting

The GUI integration within `pdfcraft-ui-egui` exposes the compare workflow through a dialog and a dedicated `RightPanel::Compare` panel [crates/ui-egui/src/compare_ui.rs:13-84]().

### UI Workflow
1. **Comparison Setup**: The user selects an open older document and a newer document via the Compare Files modal body (`compare_ui::body`) [crates/ui-egui/src/compare_ui.rs:38-77]().
2. **Execution**: `PdfCraftApp::run_compare` invokes session comparison methods, calculating both text-level `Comparison` results and visual pixel/layout differences [crates/ui-egui/src/compare_ui.rs:141-160]().
3. **Panel Display**: `compare_ui::panel` enumerates individual changes categorized by `Kind` (`Replaced`, `Inserted`, `Deleted`) and visual differences, allowing users to jump to highlights, mark changes as comments, or generate a PDF report [crates/ui-egui/src/compare_ui.rs:80-137]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        UI["Compare Files Dialog"] --> Run["Run Comparison"]
        Run --> Panel["Compare Side Panel & Highlights"]
        Panel --> Action["Mark as Comments / Export Report"]
    end
    subgraph CodeSpace["Code Entity Space"]
        UI --> Body["pdfcraft_ui_egui::compare_ui::body"]
        Run --> EngineCompare["PdfCraftApp::run_compare"]
        Panel --> PanelFn["pdfcraft_ui_egui::compare_ui::panel"]
        Action --> Mark["views[i].compare_marks & session.info.annotations"]
    end
```

Sources: [crates/ui-egui/src/compare_ui.rs:1-160](), [crates/ui-egui/tests/compare.rs:10-41]()

---

## 3. Acrobat JavaScript Architecture (`pdfcraft-js`)

The `pdfcraft-js` crate embeds the `boa` JavaScript engine to support form-level and document-level scripts [crates/js/src/lib.rs:1-22](). It exposes a sandbox providing a subset of the *JavaScript for Acrobat API Reference*.

### Sandbox Security & Limits
To prevent infinite loops, stack overflows from deep recursion, or resource exhaustion, execution is strictly bounded by `Limits` (loop iterations and recursion depth) [crates/js/src/lib.rs:182-187]() and features no host-system access (no `require`, network, or file I/O) [crates/js/src/tests.rs:144-150]().

| Object / Namespace | Exposed Properties & Methods |
| :--- | :--- |
| `event` | `value`, `change`, `willCommit`, `rc`, `name`, `type`, `target`, `targetName` [crates/js/src/lib.rs:8-12]() |
| `this` (Document) | `getField`, `numFields`, `getNthFieldName`, `numPages`, `pageNum`, `documentFileName`, `info`, `resetForm`, `calculateNow`, `print`, `submitForm`, `mailDoc` [crates/js/src/lib.rs:9-12]() |
| Field Objects | `name`, `type`, `value`, `valueAsString`, `defaultValue`, `readonly`, `required`, `display`, `hidden`, `numItems`, `getItemAt`, `currentValueIndices`, `isBoxChecked`, `checkThisBox`, `exportValues`, `charLimit`, `textColor`, `fillColor`, `setFocus` [crates/js/src/lib.rs:12-15]() |
| `app`, `util`, `console` | `app.alert`, `app.beep`, `app.response`, `app.launchURL`, `util.printf`, `util.printd`, `util.printx`, `console.println`, `console.show`, `console.clear` [crates/js/src/lib.rs:16-18]() |

Sources: [crates/js/src/lib.rs:1-187]()

---

## 4. Script Execution & Test Integration

Scripts execute against a given `Event`, `DocInfo`, and collection of `FieldState` objects. Side effects, modified fields, print requests, and console logs are returned in an `Outcome` struct [crates/js/src/lib.rs:163-179]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        Script["JavaScript Input Code"] --> Sandbox["Boa Engine Sandbox"]
        Sandbox --> EventContext["Event & Form Field Context"]
        EventContext --> ActionOutcome["Outcome & Requested Actions"]
    end
    subgraph CodeSpace["Code Entity Space"]
        Script --> RunFn["pdfcraft_js::run(...)"]
        Sandbox --> BoaCtx["boa_engine::Context"]
        EventContext --> FieldStateStruct["FieldState & Event structs"]
        ActionOutcome --> OutcomeStruct["Outcome struct & Request enum"]
    end
```

### Testing JavaScript via `egui_kittest`
Integration tests in `crates/ui-egui/tests/javascript.rs` verify interactive JavaScript execution, such as button scripts triggering field updates, interactive console input, and document-level script persistence [crates/ui-egui/tests/javascript.rs:1-135]().

Sources: [crates/js/src/tests.rs:1-169](), [crates/ui-egui/tests/javascript.rs:1-135]()

---

# Page: Desktop UI (pdfcraft-ui-egui)

# Desktop UI (pdfcraft-ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/js_ui.rs](crates/ui-egui/src/js_ui.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/tests/control.rs](crates/ui-egui/tests/control.rs)
- [crates/ui-egui/tests/ui.rs](crates/ui-egui/tests/ui.rs)
- [crates/ui-egui/tests/viewer.rs](crates/ui-egui/tests/viewer.rs)
- [parity/acrobat-features.toml](parity/acrobat-features.toml)

</details>



## Purpose and Scope

The `pdfcraft-ui-egui` crate provides the desktop graphical user interface for PdfCraft, implemented using `egui` and `eframe` [crates/ui-egui/src/lib.rs:1-7](). It acts as the L7 presentation layer of the application shell, coordinating window chrome, interactive document canvas rendering, side panels, modal dialogs, and specialized tool interfaces. All underlying document parsing, modification, and state management are delegated to `pdfcraft-engine`, while `pdfcraft-ui-egui` focuses exclusively on layout grammar, user inputs, and visual presentation [crates/ui-egui/src/lib.rs:1-7]().

Sources: `crates/ui-egui/src/lib.rs:1-7]()`

---

## Architecture Overview

The desktop UI architecture revolves around the central `PdfCraftApp` struct, which manages active document sessions (`DocId`), viewports (`DocView`), workspace modes (`Mode`), floating quick-action tools (`QuickTool`), and panels.

```mermaid
graph TD
    subgraph "Presentation Layer (pdfcraft-ui-egui)"
        App["PdfCraftApp\n(crates/ui-egui/src/lib.rs)"] --> Chrome["Window Chrome & Mode Bar\n(crates/ui-egui/src/chrome.rs)"]
        App --> Canvas["Document Canvas DocView\n(crates/ui-egui/src/canvas.rs)"]
        App --> Panels["Side Panels & Dialogs\n(crates/ui-egui/src/panels.rs)"]
        App --> Control["ControlPlugin & ControlClient\n(crates/ui-egui/src/control.rs)"]
    end

    subgraph "Engine Layer (pdfcraft-engine)"
        App --> Session["Session & DocId Management"]
        App --> Edit["Edit Operations & Undo/Redo"]
    end

    App -.->|"Renders via"| Egui["egui / eframe Context"]

    style App fill:none,stroke:#000,stroke-width:2px
    style Session fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: High-level component architecture of `pdfcraft-ui-egui` linking app state structures to the `pdfcraft-engine` backend.*

Sources: `crates/ui-egui/src/lib.rs:73-164](), [crates/ui-egui/src/canvas.rs:85-163](), [crates/ui-egui/src/control.rs:105-168]()`

---

## 5.1 Application Shell & Window Chrome

For details, see [Application Shell & Window Chrome](#5.1).

The application shell maintains top-level window layout rules aligned with professional PDF suites [parity/acrobat-features.toml:1-10](). It handles `PdfCraftApp` state initialization, workspace `Mode` transitions (`AllTools`, `Read`, `Edit`, `Convert`, `Sign`), the tab strip (`tab_strip`), mode bar (`mode_bar`), window persistence, and file ingestion [crates/ui-egui/src/lib.rs:81-104](), [crates/ui-egui/src/chrome.rs:9-135]().

Sources: `crates/ui-egui/src/lib.rs:81-104](), [crates/ui-egui/src/chrome.rs:9-135]()`

---

## 5.2 Document Canvas & Viewing

For details, see [Document Canvas & Viewing](#5.2).

The document viewing subsystem is driven by `DocView`, managing page layouts (`Continuous`, `TwoUp`, `Single`), zoom levels, fit modes (`Fit::Width`, `Fit::Page`, `Fit::Height`), text selection, find/search integration (`Find`), marquee zoom, snapshots, and view navigation history [crates/ui-egui/src/canvas.rs:35-163](). Page images are requested asynchronously from the engine's render pool [crates/ui-egui/src/canvas.rs:1-6]().

Sources: `crates/ui-egui/src/canvas.rs:35-163]()`

---

## 5.3 Panels, Dialogs & Theming

For details, see [Panels, Dialogs & Theming](#5.3).

Side panels and modal dialogs provide access to secondary document metadata, bookmarks, layers, digital signatures, and accessibility check results. The UI supports light and dark themes through design tokens (`Tokens`), icon sets, and internationalization utilities [crates/ui-egui/src/lib.rs:107-232](), [crates/ui-egui/src/chrome.rs:46-54]().

Sources: `crates/ui-egui/src/lib.rs:107-232](), [crates/ui-egui/src/chrome.rs:46-54]()`

---

## 5.4 Tool UIs

For details, see [Tool UIs](#5.4).

Specialized interactive tools are exposed via floating quick-action toolbars and dedicated UI modules [crates/ui-egui/src/lib.rs:1-7], [crates/ui-egui/src/lib.rs:132-164](). These cover comment management, form authoring (`prepare`), fill and sign workflows, redaction markup, content editing, stamps, OCR execution, document optimization, and exporting.

Sources: `crates/ui-egui/src/lib.rs:1-7](), [crates/ui-egui/src/lib.rs:132-164]()`

---

## 5.5 Control Channel & UI Automation

For details, see [Control Channel & UI Automation](#5.5).

To facilitate headless testing and AI agent automation, `pdfcraft-ui-egui` includes an opt-in control channel plugin (`ControlPlugin`) and client (`ControlClient`) [crates/ui-egui/src/control.rs:1-31](). It captures AccessKit widget hierarchies, exposes a JSON-RPC loopback server for querying app state (`ui.state`), inspecting nodes (`ui.inspect`), synthesizing mouse/keyboard interactions (`ui.click`, `ui.type`, `ui.drag`), and capturing screenshots (`ui.screenshot`) [crates/ui-egui/src/control.rs:14-31]().

```mermaid
graph TD
    Client["ControlClient\n(crates/ui-egui/src/control.rs)"] -->|"Send JSON-RPC Request"| Loopback["Loopback Transport Server"]
    Loopback -->|"Queue Request"| ControlApp["Control Struct in PdfCraftApp\n(crates/ui-egui/src/control.rs)"]
    ControlApp -->|"Inject Input Events"| Plugin["ControlPlugin input_hook\n(crates/ui-egui/src/control.rs)"]
    Plugin -->|"Capture Widget Tree"| AccessKit["AccessKit Tree Update\n(output_hook)"]
    AccessKit -->|"Return State / Screenshot"| Client

    style Client fill:none,stroke:#000,stroke-width:1px
    style ControlApp fill:none,stroke:#000,stroke-width:2px
    style Plugin fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Control channel event loop integrating `ControlClient`, `ControlPlugin`, and AccessKit widget introspection.*

Sources: `crates/ui-egui/src/control.rs:1-168](), [crates/ui-egui/tests/control.rs:1-64]()`

---

# Page: Application Shell & Window Chrome

# Application Shell & Network Chrome

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/files.rs](crates/ui-egui/src/files.rs)
- [crates/ui-egui/src/js_ui.rs](crates/ui-egui/src/js_ui.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/updates.rs](crates/ui-egui/src/updates.rs)
- [crates/ui-egui/tests/control.rs](crates/ui-egui/tests/control.rs)
- [crates/ui-egui/tests/ui.rs](crates/ui-egui/tests/ui.rs)
- [crates/ui-egui/tests/updates.rs](crates/ui-egui/tests/updates.rs)
- [crates/ui-egui/tests/viewer.rs](crates/ui-egui/tests/viewer.rs)
- [parity/acrobat-features.toml](parity/acrobat-features.toml)

</details>



## Purpose and Scope
This page details the application shell and window chrome architecture implemented in `pdfcraft-ui-egui`. It covers the core application state container (`PdfCraftApp`), high-level workspace modes (`Mode`), layout grammar components (`tab_strip`, `mode_bar`, and panel rails), state persistence, asynchronous multi-document file ingestion (`FilePurpose`), and update mechanisms (`updates.rs`).

Sources: `[crates/ui-egui/src/lib.rs:1-80]`, `[crates/ui-egui/src/chrome.rs:1-8]`

---

## 1. PdfCraftApp State & Workspace Modes

The `PdfCraftApp` struct acts as the primary state container and controller for the egui frontend. It maintains session data (`pdfcraft_engine::Session`), active document views (`DocView`), open dialog states (`Dialog`), quick-action tool selections (`QuickTool`), and layout parameters (`LeftPanel`, `RightPanel`).

To mirror the workflow paradigms of professional document software, PdfCraft organizes its tool surface into top-level workspace modes managed by the `Mode` enum:

```rust
pub enum Mode {
    AllTools,
    Read,
    Edit,
    Convert,
    Sign,
}
```

- `AllTools`: Displays the complete catalog of tools without context filtering.
- `Read`: Optimizes the interface for navigation, text searching, and annotation viewing.
- `Edit`: Exposes content manipulation tools, page organization, and form field creation.
- `Convert`: Focuses on export, optimization, and document transformation tasks.
- `Sign`: Restricts toolsets to certificate management, signing areas, and security handlers.

### Diagram: Shell Architecture & Code Entity Mapping

Title: PdfCraftApp Component Layout

```mermaid
graph TD
    App["PdfCraftApp (crates/ui-egui/src/lib.rs)"] --> TabStrip["tab_strip (crates/ui-egui/src/chrome.rs)"]
    App --> ModeBar["mode_bar (crates/ui-egui/src/chrome.rs)"]
    App --> LeftPanelState["LeftPanel / Tool Select"]
    App --> Canvas["DocView (crates/ui-egui/src/canvas.rs)"]
    App --> RightRail["RightPanel Rail (Comments, Bookmarks, Pages)"]
    
    TabStrip --> ActiveTabs["Document Tabs & Close Actions"]
    ModeBar --> WorkspaceMode["Mode (AllTools, Read, Edit, Convert, Sign)"]
    Canvas --> RenderPool["pdfcraft-render Pipeline"]
```

Sources: `[crates/ui-egui/src/lib.rs:73-104]`, `[crates/ui-egui/src/chrome.rs:9-64]`, `[crates/ui-egui/src/chrome.rs:106-135]`

---

## 2. Window Chrome Components (`tab_strip`, `mode_bar`, `right_rail`)

The window chrome is partitioned into distinct layout regions following plan specifications:

### Tab Strip (`tab_strip`)
Defined in `crates/ui-egui/src/chrome.rs`, the top tab strip handles open documents, dirty state indicators (unsaved change dots), active document switching, and window dragging behaviors. On macOS, it accommodates the integrated title bar offset.
- **Implementation:** Iterates over `app.views`, rendering tabs with close actions and dirty state markers. It also includes global controls such as theme toggling (`ThemeKind`), shortcut references, and community links.

### Mode Bar (`mode_bar`)
Situated immediately below the tab strip, the mode bar provides access to the global application menu, active `Mode` selectors, and document-level quick utilities (e.g., `print.dialog`, `file.save`, and document properties).

### Right Rail & Panel Infrastructure
The side panels and right rail manage secondary views such as comments, bookmarks, page thumbnails, form fields, layers, and accessibility checkers via the `RightPanel` enum.

### Diagram: Chrome Event Dispatch Flow

Title: UI Chrome Interaction & Command Routing

```mermaid
sequenceDiagram
    participant User as User / Test Harness
    participant TabStrip as tab_strip (chrome.rs)
    participant ModeBar as mode_bar (chrome.rs)
    participant App as PdfCraftApp (lib.rs)
    participant Engine as pdfcraft_engine

    User->>TabStrip: Click Tab / Close Tab / Open File
    TabStrip->>App: request_close_tab(index) or open_dialog()
    User->>ModeBar: Select Mode or Execute Command
    ModeBar->>App: select_mode(mode) / run_command(id)
    App->>Engine: Mutate Session / Apply Edit
    Engine-->>App: Updated Document State
    App->>App: Repaint Context Frame
```

Sources: `[crates/ui-egui/src/chrome.rs:9-135]`, `[crates/ui-egui/src/lib.rs:107-130]`

---

## 3. Persistence and State Restoration

`PdfCraftApp` supports state serialization and restoration to preserve user preferences (such as theme selection, window metrics, and recent settings) across application launches.

- **Persistence API:** `persist()` serializes application settings into JSON format, while `restore(&str)` loads state parameters defensively, ensuring malformed or legacy payloads are rejected without crashing (`[crates/ui-egui/tests/ui.rs:159-170]()`).
- **Defensive Parsing:** The deserializer recovers gracefully from unexpected keys or invalid data types by falling back to safe default values.

Sources: `[crates/ui-egui/tests/ui.rs:159-170]`, `[crates/ui-egui/src/lib.rs:65-70]`

---

## 4. File Ingestion & Multi-Document Operations

File ingestion handles single or batch file loading for operations such as combining, page insertion, page replacement, and batch OCR scanning.

### File Purposes (`FilePurpose`)
```rust
pub enum FilePurpose {
    Combine,
    InsertPages,
    ReplacePages,
    Ocr,
}
```

### Asynchronous File Picking
To prevent UI thread blocking—which causes hangs on desktop platforms like macOS and panics in WebAssembly targets—file dialogs are asynchronous (`[crates/ui-egui/src/files.rs:118-165]()`).
- **Desktop:** Utilizes `rfd::AsyncFileDialog` coupled with native path handling (`use_paths`).
- **Web (`wasm32`):** Leverages `wasm_bindgen_futures::spawn_local` to push picked files into a shared thread-safe queue (`Requests`).
- **Ingestion Dispatch:** The main application loop polls pending file requests each frame and delegates them to `use_files()`, which routes payloads based on the respective `FilePurpose` (`[crates/ui-egui/src/files.rs:168-183]`).

Sources: `[crates/ui-egui/src/files.rs:12-183]`

---

## 5. Update Checking & External Integrations

Update checking (`pdfcraft-ui-egui::updates`) provides a non-intrusive mechanism to query upstream releases from GitHub without automatic downloads or background daemons (`[crates/ui-egui/src/updates.rs:1-108]()`).

- **Version Comparison:** `is_newer(latest, current)` parses semantic version tags (stripping `v` prefixes and pre-release/build suffixes) to evaluate updates (`[crates/ui-egui/src/updates.rs:31-46]()`).
- **Background Execution:** `check_for_updates()` spawns a blocking thread query via `UpdateSource` channels on desktop targets, updating the `Check` state machine upon completion without stalling the egui render loop (`[crates/ui-egui/src/updates.rs:65-108]()`).

Sources: `[crates/ui-egui/src/updates.rs:1-179]`

---

# Page: Document Canvas & Viewing

# Document Canvas & Viewing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/autoscroll.rs](crates/ui-egui/src/autoscroll.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/search_ui.rs](crates/ui-egui/src/search_ui.rs)
- [crates/ui-egui/src/zoom_snap.rs](crates/ui-egui/src/zoom_snap.rs)
- [crates/ui-egui/tests/view.rs](crates/ui-egui/tests/view.rs)
- [parity/acrobat-features.toml](parity/acrobat-features.toml)

</details>



## Purpose & Scope
This page details the implementation of the document viewing canvas and interactive view controls within the `pdfcraft-ui-egui` crate (`crates/ui-egui/src/lib.rs` [crates/ui-egui/src/lib.rs:1-79]()). It covers the core `DocView` structure, page layouts (`Continuous`, `TwoUp`, `Single`), zoom calculations, fit modes, Marquee Zoom, Snapshots, view history navigation, Linux middle-button autoscrolling (`AutoScroll`), and text selection/search integration.

---

## 1. DocView State and Page Layout Engine

The central controller for document visualization is `DocView` (`crates/ui-egui/src/canvas.rs:85-163]`). It manages session document bindings (`DocId`), zoom ratios, rotation angles, active page pointers, and layout modes.

```mermaid
graph TD
    sub52["PdfCraftApp"] -->|owns| dv["DocView (crates/ui-egui/src/canvas.rs)"]
    dv --> pl["PageLayout (Continuous, TwoUp, Single)"]
    dv --> ft["Fit (Width, Page, Height, None)"]
    dv --> fn["Find (Find struct)"]
    dv --> asc["AutoScroll (crates/ui-egui/src/autoscroll.rs)"]
    dv --> rpool["RenderPool (pdfcraft-render)"]
```
*Figure 5.2.1: Mapping from high-level viewing concepts to `pdfcraft-ui-egui` code entities.*

### Layout Grammars
`DocView` supports three layout modes defined by `PageLayout` (`crates/ui-egui/src/canvas.rs:44-48`):
- **`Continuous`**: Stacks all document pages vertically in a single column with uniform vertical gaps (`GAP`) and margins (`MARGIN`) [crates/ui-egui/src/canvas.rs:18-21, 85-89]().
- **`TwoUp`**: Places pages side-by-side, optionally supporting a cover page (`cover: bool`) where page 1 is displayed independently [crates/ui-egui/src/canvas.rs:97-98]().
- **`Single`**: Renders exactly one page at a time based on `DocView::current` [crates/ui-egui/src/canvas.rs:47, 85-92]().

Sources: `crates/ui-egui/src/canvas.rs`, `crates/ui-egui/src/lib.rs`

---

## 2. Zoom, Snap, Marquee Zoom & Snapshots

Zoom levels and scaling are governed by `Fit` modes (`Width`, `Page`, `Height`, `None`) and free-form zoom multipliers (`zoom: f32`) (`crates/ui-egui/src/canvas.rs:36-42, 87`).

### Marquee Zoom and Snapshots
The `zoom_snap.rs` module implements interactive drag gestures:
- **Marquee Zoom**: Dragging a rectangle over a page zooms the viewport to fit that exact bounding box, or performs a step-zoom around a single click coordinate (`crates/ui-egui/src/zoom_snap.rs:14-45`()).
- **Snapshots**: Captures a specified rectangular region of a page at high device-pixel scale factors, copies the resulting image buffer to the system clipboard via `arboard`, and stores it in `PdfCraftApp::last_snapshot` (`crates/ui-egui/src/zoom_snap.rs:113-141`()).

```mermaid
graph TD
    input["User Pointer Drag"] --> tool{QuickTool Match}
    tool -->|MarqueeZoom| mzoom["DocView::zoom_to_rect or zoom_at"]
    tool -->|Snapshot| snap["PdfCraftApp::snapshot"]
    snap --> render["PageRenderer::render"]
    snap --> board["arboard::Clipboard"]
```
*Figure 5.2.2: Data flow during marquee gestures and snapshot generation.*

Sources: `crates/ui-egui/src/zoom_snap.rs`, `crates/ui-egui/src/canvas.rs`

---

## 3. View History, Navigation, & Autoscroll

### Navigation and Jump History
`DocView` maintains explicit back and forward stacks (`back: Vec<usize>`, `forward: Vec<usize>`) to track visited pages during internal link traversal or search hops (`crates/ui-egui/src/canvas.rs:99-101`).
- **`goto`**: Pending navigation targets specifying a destination page and fractional vertical offset (`goto: Option<(usize, f32)>`) [crates/ui-egui/src/canvas.rs:103]().
- **`flash`**: Provides visual feedback by outlining an annotation or target area temporarily (`flash: Option<(usize, [f32; 4], f64)>`) [crates/ui-egui/src/canvas.rs:105]().

### Linux Middle-Button Autoscroll (`AutoScroll`)
The `AutoScroll` controller (`crates/ui-egui/src/autoscroll.rs:13-20`) implements Linux-style middle-click autoscrolling:
- Activated via middle-button press within the unobstructed viewport (`AutoScroll::update`) [crates/ui-egui/src/autoscroll.rs:39-60]().
- Computes non-linear scroll velocities based on radial displacement from the activation anchor using an exponential curve (`scroll_delta`) [crates/ui-egui/src/autoscroll.rs:100-151]().
- Renders an origin indicator widget (`AutoScroll::paint`) and captures input exclusivity until explicitly cancelled via `Escape` or secondary clicks [crates/ui-egui/src/autoscroll.rs:71-136]().

Sources: `crates/ui-egui/src/autoscroll.rs`, `crates/ui-egui/src/canvas.rs`

---

## 4. Selection, Search, and Advanced Search

### Text Selection and Glyph Tracking
Text selections are managed via the `Selection` structure, tracking page indices and reading-order glyph range indices (`anchor` to `head`) (`crates/ui-egui/src/canvas.rs:68-78`). Background worker threads extract text layers into `PageText` instances stored in `DocView::texts` (`crates/ui-egui/src/canvas.rs:119`).

### Search and Advanced Search Panel
The `Find` struct (`crates/ui-egui/src/canvas.rs:52-64`) handles search queries, case-sensitivity flags, whole-word matching rules, and match index vectors `(page, glyph range)`. 
- The Advanced Search panel (`crates/ui-egui/src/search_ui.rs:13-91`) renders paginated search results with contextual snippets (`CONTEXT = 36` glyphs on either side of a match), highlighting matches and allowing immediate navigation via `view.go_to_match(i)` [crates/ui-egui/src/search_ui.rs:10-89]().

Sources: `crates/ui-egui/src/canvas.rs`, `crates/ui-egui/src/search_ui.rs`

---

# Page: Panels, Dialogs & Theming

# Panels, Dialogs & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [ATTRIBUTION.toml](ATTRIBUTION.toml)
- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/i18n.rs](crates/ui-egui/src/i18n.rs)
- [crates/ui-egui/src/icon_data.rs](crates/ui-egui/src/icon_data.rs)
- [crates/ui-egui/src/panels.rs](crates/ui-egui/src/panels.rs)
- [crates/ui-egui/src/pickers.rs](crates/ui-egui/src/pickers.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [crates/ui-egui/tests/identity.rs](crates/ui-egui/tests/identity.rs)
- [crates/ui-egui/tests/pickers.rs](crates/ui-egui/tests/pickers.rs)
- [docs/localization.md](docs/localization.md)

</details>



## Purpose & Scope
This page details the UI chrome layout, contextual side panels, modal dialog state machines, draft state management, asynchronous native file pickers, design token themes, embedded icon registries, and localization (`i18n`) subsystems implemented within the `pdfcraft-ui-egui` and `pdfcraft-engine` crates.

---

## 1. Left and Right Side Panels & Tool Catalogue

The user interface layout organizes functionality into a main document canvas flanked by collapsible panels. The left-hand panel hosts the tool catalogue, driven directly by engine-level data structures rather than hardcoded UI elements `[crates/ui-egui/src/panels.rs:1-3]`, `[crates/engine/src/catalog.rs:1-6]`.

The tool catalogue defines structured metadata via `ToolGroup`, `ToolSection`, and `ToolItem` structs, annotated with implementation statuses (`Availability::Ready`, `Availability::Planned`, or `Availability::Provider`) `[crates/engine/src/catalog.rs:11-45]`. The left panel renders either the root "All tools" list or an active tool sub-panel depending on `app.left` state `[crates/ui-egui/src/panels.rs:17-34]`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & UI View"]
        A["All Tools Menu View"] --> B["Selected Tool Group (e.g., Export, Fill & Sign)"]
        B --> C["Individual Tool Item Execution"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["crates/ui-egui/src/panels.rs::left_panel"] --> E["crates/engine/src/catalog.rs::TOOL_GROUPS"]
        E --> F["crates/engine/src/catalog.rs::ToolGroup"]
        F --> G["crates/engine/src/catalog.rs::ToolItem"]
    end

    A -.-> D
    B -.-> E
    C -.-> G
```
*Sources: `crates/ui-egui/src/panels.rs:1-35()`, `crates/engine/src/catalog.rs:11-45()`*

### Side Panel Architecture
- **Left Panel (`left_panel`)**: Renders tool navigation, group sections, badges for new features, and fallback hints for planned milestones `[crates/ui-egui/src/panels.rs:17-109]`. Specific tools such as stamps or form previews instantiate specialized UI subsections `[crates/ui-egui/src/panels.rs:128-145]`.
- **Right-Hand Panels**: Manages auxiliary document inspectors including Comments, Bookmarks, Pages, Fields, Layers, and Attachments `[crates/ui-egui/src/panels.rs:1-2]`.

*Sources: `crates/ui-egui/src/panels.rs:1-157()`, `crates/engine/src/catalog.rs:1-45()`*

---

## 2. Modal Dialog State Machine & Drafts

Modal dialogs operate via an application-level state machine `[crates/ui-egui/src/dialogs.rs:1-21]`. The primary coordinator function `show(app: &mut PdfCraftApp, ctx: &egui::Context)` inspects `app.dialog` and evaluates prompts such as password entry, save confirmations, link edits, and software updates `[crates/ui-egui/src/dialogs.rs:12-21]`.

### Draft State Separation
To prevent mutating live document models before user confirmation, modal dialogs maintain transient draft buffers:
- `app.props_draft`: Holds temporary edits to document metadata (Title, Author, Subject, Keywords) and initial view parameters `[crates/ui-egui/src/dialogs.rs:18-29]`.
- `app.view_draft`: Captures magnification, page layout, and navigation preferences before explicit commit actions `[crates/ui-egui/src/dialogs.rs:18-29]`.

When a dialog like `Dialog::Properties` opens, metadata fields are seeded from the active document instance if modifications are permitted `[crates/ui-egui/src/dialogs.rs:22-29]`.

*Sources: `crates/ui-egui/src/dialogs.rs:1-69()`*

---

## 3. Asynchronous Native File Pickers

Native file dialogs in `pdfcraft-ui-egui` use an asynchronous execution model to prevent blocking the main rendering loop or triggering platform event panics `[crates/ui-egui/src/pickers.rs:1-10]`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["User Action & OS Dialog"]
        A["User Clicks File Open or Insert"] --> B["Native OS File Selection Window"]
        B --> C["User Selects File Paths or Cancels"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["crates/ui-egui/src/pickers.rs::PdfCraftApp::pick"] --> E["crates/ui-egui/src/pickers.rs::Pickers::spawn"]
        E --> F["rfd::AsyncFileDialog"]
        F --> G["std::thread::Builder::spawn"]
        G --> H["crates/ui-egui/src/pickers.rs::PdfCraftApp::process_picked"]
    end

    A -.-> D
    B -.-> F
    C -.-> H
```
*Sources: `crates/ui-egui/src/pickers.rs:1-136()`*

### Implementation & Thread Safety
- **`Pickers` State Machine**: Tracks active picker state via an atomic boolean `showing` and queues completed selections in `done` protected by a `Mutex` `[crates/ui-egui/src/pickers.rs:41-46]`.
- **Worker Isolation**: `Pickers::spawn` launches a background worker thread (`file-picker`) executing `pollster::block_on(pick)` to await user interaction without stalling egui frames `[crates/ui-egui/src/pickers.rs:57-76]`.
- **Frame Synchronization**: Worker completion triggers `ctx.request_repaint()`. On subsequent frames, `PdfCraftApp::process_picked` drains the completed results queue and dispatches open or import actions `[crates/ui-egui/src/pickers.rs:71-74]`, `[crates/ui-egui/src/pickers.rs:121-136]`.

*Sources: `crates/ui-egui/src/pickers.rs:1-178()`*

---

## 4. Theming & Design Tokens

The styling framework adheres to a design system utilizing neutral shell chrome, white/dark document canvas areas, and a distinct blue accent color `[crates/ui-egui/src/theme.rs:1-3]`. 

### `Tokens` and `ThemeKind`
The `Tokens` struct defines explicit `Color32` attributes for title bars, chrome, panels, pasteboards, card wrappers, borders, text hierarchies, and accent states `[crates/ui-egui/src/theme.rs:15-42]`. 
- `ThemeKind::Light`: Configures high-visibility bright panels with dark typography `[crates/ui-egui/src/theme.rs:47-70]`.
- `ThemeKind::Dark`: Configures dark-mode surfaces while keeping document page rendering areas consistently white `[crates/ui-egui/src/theme.rs:71-95]`.

### Typography & Font Installation
`install_fonts` configures font definitions containing **Inter** (Regular, Medium, SemiBold) and **JetBrains Mono** for monospaced contexts `[crates/ui-egui/src/theme.rs:107-124]`. Optional fallback stacks include Japanese font faces (such as BIZ UDPGothic) provided by `pdfcraft-fonts` when compiling with the `craft-fonts` build input `[crates/ui-egui/src/theme.rs:111-132]`.

*Sources: `crates/ui-egui/src/theme.rs:1-160()`*

---

## 5. Icons & Asset Governance

UI icons derive from the Lucide icon set licensed under the ISC license `[crates/ui-egui/src/icon_data.rs:1-2]`, `[ATTRIBUTION.toml:13-23]`.
- **Static Embedding**: Raw SVG byte arrays are embedded at compile time inside `crates/ui-egui/src/icon_data.rs` via `include_bytes!` `[crates/ui-egui/src/icon_data.rs:4-100]`.
- **Asset Traceability**: Every icon asset must be documented in `ATTRIBUTION.toml` with its respective SHA-256 hash, author attribution, and license details `[ATTRIBUTION.toml:1-23]`. These entries are validated by cargo xtask routines `[ATTRIBUTION.toml:2-3]`.

*Sources: `crates/ui-egui/src/icon_data.rs:1-100()`, `ATTRIBUTION.toml:1-56()`*

---

## 6. Localization (`i18n`)

Interface localization supports multi-language rendering while maintaining stable command identifiers, internal document strings, and file paths `[crates/ui-egui/src/i18n.rs:1-3]`.

### Localization Mechanics
- **`Language` Enum**: Supports English (`En`) and Japanese (`Ja`) targets with fallback handling `[crates/ui-egui/src/i18n.rs:4-28]`.
- **Translation Lookup**: `Language::tr(text)` checks translation tables (e.g., `JAPANESE`) for matching English phrase keys and returns localized strings, defaulting safely back to English if untranslated `[crates/ui-egui/src/i18n.rs:30-38]`, `[crates/ui-egui/src/i18n.rs:40-90]`.

```rust
// Example translation lookup structure in crates/ui-egui/src/i18n.rs
pub fn tr(self, text: &str) -> &str {
    if self == Self::Ja
        && let Some((_, japanese)) = JAPAN_TABLE.iter().find(|(english, _)| *english == text)
    {
        return japanese;
    }
    text
}
```
*( conceptual representation based on `[crates/ui-egui/src/i18n.rs:30-38]()` )*

*Sources: `crates/ui-egui/src/i18n.rs:1-124()`*

---

# Page: Tool UIs

# Tool UIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/combine_ui.rs](crates/ui-egui/src/combine_ui.rs)
- [crates/ui-egui/src/comment_props.rs](crates/ui-egui/src/comment_props.rs)
- [crates/ui-egui/src/comments.rs](crates/ui-egui/src/comments.rs)
- [crates/ui-egui/src/comments_panel.rs](crates/ui-egui/src/comments_panel.rs)
- [crates/ui-egui/src/content_ui.rs](crates/ui-egui/src/content_ui.rs)
- [crates/ui-egui/src/editing.rs](crates/ui-egui/src/editing.rs)
- [crates/ui-egui/src/ocr_ui.rs](crates/ui-egui/src/ocr_ui.rs)
- [crates/ui-egui/src/stamps_ui.rs](crates/ui-egui/src/stamps_ui.rs)
- [crates/ui-egui/tests/bookmarks.rs](crates/ui-egui/tests/bookmarks.rs)
- [crates/ui-egui/tests/comments.rs](crates/ui-egui/tests/comments.rs)
- [crates/ui-egui/tests/content.rs](crates/ui-egui/tests/content.rs)
- [crates/ui-egui/tests/ocr.rs](crates/ui-egui/tests/ocr.rs)

</details>



## Purpose and Scope

The `pdfcraft-ui-egui` crate provides per-tool user interface modules that expose the core editing, markup, form authoring, analysis, and file manipulation engines of `pdfcraft` to the `egui` and `eframe` desktop application shell. Each tool module bridges user gestures, dialog inputs, and canvas interactions into atomic `pdfcraft_engine::Edit` commands or session-level operations, ensuring that all modifications are fully tracked for undo/redo history.

This page documents the internal architecture, data structures, event dispatch loops, and UI state machines for the primary tool categories: comments and markup, content editing, stamps, scan & OCR, combine/organize, and the edit application pipeline.

---

## 1. Commenting & Markup Tools

Commenting and markup features mirror Adobe Acrobat’s commenting toolsets, providing sticky notes, text boxes, markup highlights, freehand drawing, geometric shapes, and threaded review controls.

### Implementation and Data Structures

Tools are classified under the [`CommentTool`] enum, which partitions tools into three flyout groups matching Acrobat's toolbar layout: Comment ▸, Highlight ▸, and Draw ▸ [crates/ui-egui/src/comments.rs:26-64].

```rust
pub enum CommentTool {
    Note, TextBox, Highlight, Underline, StrikeOut, Squiggly,
    Ink, Line, Arrow, Rectangle, Oval, Polygon, PolyLine,
    Cloud, Callout, Caret, ReplaceText, Attach, Eraser,
}
```

When a user interacts with the document canvas using an active `CommentTool`, mouse drag gestures or point clicks generate view-level preview states. Upon completion, these translate directly into [`Edit::AddAnnotation`] or related engine edits [crates/ui-egui/src/editing.rs:52-57].

The comments panel (`crates/ui-egui/src/comments_panel.rs`) maintains document-wide annotation thread trees, supporting search queries, status replies (e.g., *Accepted*, *Rejected*, *Cancelled*, *Completed*, *Marked*), and author filtering [crates/ui-egui/src/comments_panel.rs:92-168]. 

Detailed property manipulation is handled via the [`PropsDraft`] structure inside the Comment Properties dialog, mapping appearance properties (colour, opacity, line width, note icon) and metadata changes to `Edit::StyleAnnotation` and `Edit::SetAnnotationInfo` commands [crates/ui-egui/src/comment_props.rs:19-114].

```mermaid
graph TD
    UserAction["User Gesture"] -->|Select Tool| CommentToolEnum["CommentTool"]
    CommentToolEnum -->|Canvas Interaction| CanvasView["DocView"]
    CanvasView -->|Generate Edit| EngineEdit["Edit::AddAnnotation"]
    EngineEdit -->|Apply| SessionMgr["pdfcraft_engine::Session"]
    SessionMgr -->|Update Info| DocInfoStruct["DocInfo"]
    DocInfoStruct -->|Render List| CommentsPanel["comments_panel::show"]

    subcode ["Code Entities"]
    style subcode fill:none,stroke:none
    classDef codeStyle font-family:monospace;
    class CommentToolEnum,CanvasView,EngineEdit,SessionMgr,DocInfoStruct,CommentsPanel codeStyle
```
*Diagram 1: Comment tool interaction and data flow mapping user gestures to engine edits.*

**Sources:**
- `crates/ui-egui/src/comments.rs`: `[26-64]()`
- `crates/ui-egui/src/comments_panel.rs`: `[98-168]()`
- `crates/ui-egui/src/comment_props.rs`: `[19-114]()`
- `crates/ui-egui/tests/comments.rs`: `[101-173]()`

---

## 2. Content Editing & Page Additions

The `pdfcraft-ui-egui::content_ui` module implements the **Edit a PDF ▸ Add content** toolset, enabling direct text typing onto pages, image insertion, item selection, boundary transformation (moving, proportional resizing), and format styling [crates/ui-egui/src/content_ui.rs:1-5].

### Text Drafts and Page Input Handling

New or retyped text is buffered locally in a [`TextDraft`] struct before being committed to the engine as an `Edit::UpdateContent` or addition command [crates/ui-egui/src/content_ui.rs:17-27]:

```rust
pub struct TextDraft {
    pub page: usize,
    pub index: Option<usize>,
    pub rect: [f64; 4],
    pub text: String,
    pub style: AddedText,
    pub focus: bool,
}
```

The core interaction loop occurs in [`page_input`], which evaluates pointer hover states, bounds hits against existing `Added` content items, and handles grab handle dragging for move and resize operations [crates/ui-egui/src/content_ui.rs:101-141]. Images maintain aspect ratios during corner scaling via clamped delta calculations [crates/ui-egui/src/content_ui.rs:72-96].

```mermaid
graph TD
    Input["Pointer Event"] --> PageInput["content_ui::page_input"]
    PageInput -->|Hit Test| ItemCheck{Selected Item?}
    ItemCheck -->|Dragging Corner| Resize["dragged() with Keep Aspect"]
    ItemCheck -->|Dragging Body| Move["Translate Rect"]
    Resize --> GenEdit["Edit::UpdateContent"]
    Move --> GenEdit
    GenEdit --> AppApply["PdfCraftApp::apply_edit"]

    subcode ["Code Entities"]
    style subcode fill:none,stroke:none
    classDef codeStyle font-family:monospace;
    class PageInput,Resize,Move,GenEdit,AppApply codeStyle
```
*Diagram 2: Content item manipulation data flow.*

**Sources:**
- `crates/ui-egui/src/content_ui.rs`: `[1-169]()`
- `crates/ui-egui/tests/content.rs`: `[67-156]()`

---

## 3. Stamps, Bookmarks, and Forms

Specialized document feature UI modules handle complex artifact creation and navigational structures:

- **Custom Stamps (`stamps_ui.rs`)**: Manages the user's custom stamp library stored in application settings. The [`CustomStamp`] struct serializes stamp payloads (images or PDF page snapshots) via base64 encoding [crates/ui-egui/src/stamps_ui.rs:15-42]. The [`StampDraft`] captures metadata (category, display name, source file) during the creation dialog workflow [crates/ui-egui/src/stamps_ui.rs:45-51].
- **Bookmarks Panel (`bookmarks.rs`)**: Renders document outlines (`OutlineItem` trees) with inline editing, drag-and-drop hierarchy adjustment (indent/outdent), and keyboard shortcut triggers (`Cmd+B` for new bookmarks) [crates/ui-egui/tests/bookmarks.rs:43-98].
- **Prepare Form & Fill & Sign**: Integrates form field authoring, detection, and signature workflows, writing properties back into underlying AcroForm field dictionaries via engine services.

**Sources:**
- `crates/ui-egui/src/stamps_ui.rs`: `[1-166]()`
- `crates/ui-egui/tests/bookmarks.rs`: `[1-156]()`

---

## 4. OCR, Combine, and Export Workflows

Batch operations and analysis tools run asynchronous background jobs to keep the egui render loop responsive.

### Text Recognition (`ocr_ui.rs`)

The **Scan & OCR** dialog collects user preferences via [`OcrDraft`], including page scope (`OcrPages`), target language, output mode, and downsample resolution (`dpi`) [crates/ui-egui/src/ocr_ui.rs:15-37]:

```rust
pub struct OcrDraft {
    pub pages: OcrPages,
    pub from: usize,
    pub to: usize,
    pub language: String,
    pub dpi: u32,
}
```

When initiated via [`PdfCraftApp::start_ocr`], a background worker thread executes the OCR job pipeline using `pdfcraft_engine::ocr`, updating shared [`OcrProgress`] state mutexes for status bars and toast notifications upon completion [crates/ui-egui/src/ocr_ui.rs:39-175].

### File Combination (`combine_ui.rs`)

The **Combine files** dialog maintains a vector of [`CombineFile`] structs, tracking file paths, arc-wrapped byte buffers, page counts, and custom page range filters (e.g., `"1-3, 6"`) [crates/ui-egui/src/combine_ui.rs:11-18]. Staged files are passed to `Session::combine_ranges` to produce a single unsaved document tab [crates/ui-egui/src/combine_ui.rs:93-120].

**Sources:**
- `crates/ui-egui/src/ocr_ui.rs`: `[1-175]()`
- `crates/ui-egui/tests/ocr.rs`: `[19-65]()`
- `crates/ui-egui/src/combine_ui.rs`: `[1-120]()`

---

## 5. State Management, Undo/Redo & Edit Pipeline

All UI tools unify their output by generating [`Edit`] variants. These edits flow through [`PdfCraftApp::apply_edit`], which interfaces directly with the underlying session manager [crates/ui-egui/src/editing.rs:30-73].

```mermaid
graph TD
    ToolUI["Tool UI Module"] -->|Queues Edit| PendingEdit["DocView.pending_edit"]
    PendingEdit -->|Processed in Frame| ProcessEdits["PdfCraftApp::process_pending_edits"]
    ProcessEdits -->|Calls| ApplyEdit["PdfCraftApp::apply_edit"]
    ApplyEdit -->|Mutates Session| SessionApply["Session::apply(id, edit)"]
    SessionApply -->|Updates Raster| ViewChanged["DocView::document_changed / page_changed"]
    SessionApply -->|Triggers JS| JSHandle["PdfCraftApp::handle_js"]

    subcode ["Code Entities"]
    style subcode fill:none,stroke:none
    classDef codeStyle font-family:monospace;
    class ToolUI,PendingEdit,ProcessEdits,ApplyEdit,SessionApply,ViewChanged,JSHandle codeStyle
```
*Diagram 3: Edit execution and state synchronization pipeline.*

### Key Execution Responsibilities
1. **Validation & Application**: `apply_edit` attempts to apply the edit to the active document via `Session::apply` [crates/ui-egui/src/editing.rs:30-34].
2. **View Invalidated**: If successful, view cache layers are selectively invalidated (`page_changed` for single-page comments, `document_changed` for structural document edits) [crates/ui-egui/src/editing.rs:38-42].
3. **Selection Maintenance**: Post-edit hooks automatically update annotation selection indices or organized page selections [crates/ui-egui/src/editing.rs:44-60].
4. **JavaScript Handlers**: JavaScript outputs resulting from form calculations or interactive actions are captured and dispatched via `handle_js` [crates/ui-egui/src/editing.rs:64-65].

**Sources:**
- `crates/ui-egui/src/editing.rs`: `[1-156]()`

---

# Page: Control Channel & UI Automation

# Control Channel & UI Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/js_ui.rs](crates/ui-egui/src/js_ui.rs)
- [crates/ui-egui/tests/accessibility.rs](crates/ui-egui/tests/accessibility.rs)
- [crates/ui-egui/tests/control.rs](crates/ui-egui/tests/control.rs)
- [crates/ui-egui/tests/perf.rs](crates/ui-egui/tests/perf.rs)
- [crates/ui-egui/tests/ui.rs](crates/ui-egui/tests/ui.rs)
- [crates/ui-egui/tests/viewer.rs](crates/ui-egui/tests/viewer.rs)

</details>



## Purpose & Scope

Section 5.5 covers the UI control channel (M3.9) and UI automation framework implemented in `pdfcraft-ui-egui`. This subsystem allows external agents and test suites to inspect the running application state, traverse the AccessKit widget tree, inject programmatic input events (clicks, drags, keyboard input, commands), capture window screenshots, and execute headless tests via `egui_kittest` harnesses without requiring a physical display server.

---

## 1. ControlPlugin & State Sharing Architecture

The control architecture bridges the asynchronous request channel with synchronous `egui` execution loops. It relies on `ControlPlugin`, an egui plugin structure that hooks into frame rendering passes to update accessibility nodes and inject queued raw input events [crates/ui-egui/src/control.rs:93-132]().

The primary components are:
- `ControlClient`: Cloned by test runners or external JSON-RPC transport threads to send requests asynchronously [crates/ui-egui/src/control.rs:73-90]().
- `ControlRequest`: Wraps incoming JSON-RPC methods, parameters, and a one-shot response channel (`Sender<Reply>`) [crates/ui-egui/src/control.rs:66-70]().
- `Shared`: A thread-safe structure (`Arc<Mutex<Shared>>`) containing the AccessKit node map, root ID, focus state, and an injection queue (`VecDeque<Vec<egui::Event>>`) [crates/ui-egui/src/control.rs:93-102]().
- `ControlPlugin`: Implements `egui::Plugin`, overriding `input_hook` to prepend injected events to `egui::RawInput` and `output_hook` to capture AccessKit updates [crates/ui-egui/src/control.rs:105-132]().

```mermaid
graph TD
    subgraph "External Space"
      Client["ControlClient<br/>crates/ui-egui/src/control.rs:73"]
    end

    subgraph "Synchronization Boundary"
      Req["ControlRequest<br/>crates/ui-egui/src/control.rs:66"]
      SharedState["Shared<br/>crates/ui-egui/src/control.rs:93"]
    end

    subgraph "egui Application Loop"
      Plugin["ControlPlugin<br/>crates/ui-egui/src/control.rs:105"]
      App["PdfCraftApp<br/>crates/ui-egui/src/PdfCraftApp"]
    end

    Client -->|"send(method, params)"| Req
    Req -->|"enqueue"| SharedState
    Plugin -->|"input_hook (inject events)"| App
    App -->|"output_hook (capture AccessKit)"| Plugin
    Plugin -->|"update nodes/focus"| SharedState

    classDef default stroke:#000,fill:#fff;
```

Sources: `crates/ui-egui/src/control.rs:1-168`

---

## 2. AccessKit Widget Tree & Inspection API

PdfCraft integrates AccessKit to maintain a structured representation of the user interface for both screen readers and automated agents. During every frame's output phase, `output_hook` extracts platform output updates and serializes the widget hierarchy into a queryable node map [crates/ui-egui/src/control.rs:124-132]().

Widgets explicitly declare their accessibility traits using `egui::WidgetInfo` [crates/ui-egui/src/chrome.rs:72](). The control channel exposes this tree through introspection methods:
- `ui.state`: Returns high-level application state including open documents, active tabs, current page, zoom level, view modes, and error states [crates/ui-egui/src/control.rs:15-16]().
- `ui.inspect`: Queries widgets in tree order, returning identifiers, roles, labels, values, screen bounding rectangles (`rect`), enabled status, and toggled/selected states [crates/ui-egui/src/control.rs:17-18]().

```mermaid
graph TD
    subgraph "Code Entities"
      FullOutput["egui::FullOutput<br/>crates/ui-egui/src/control.rs:124"]
      AccessKitUpdate["accesskit_update<br/>crates/ui-egui/src/control.rs:127"]
      SharedNodes["Shared.nodes<br/>crates/ui-egui/src/control.rs:95"]
      InspectMethod["ui.inspect handler<br/>crates/ui-egui/src/control.rs:17"]
    end

    FullOutput -->|"extracts"| AccessKitUpdate
    AccessKitUpdate -->|"clones nodes & root"| SharedNodes
    SharedNodes -->|"queries widget tree"| InspectMethod

    classDef default stroke:#000,fill:#fff;
```

Sources: `crates/ui-egui/src/control.rs:93-132`, `crates/ui-egui/src/chrome.rs:66-104`

---

## 3. Loopback Server, Transport & Security Policy

To prevent arbitrary local processes from inspecting or driving the application, the control channel operates under strict security invariants:
- **Opt-in Activation**: The control server is completely dormant unless explicitly initialized via command-line arguments (e.g., `--control <file>`) or attached programmatically in test suites [crates/ui-egui/src/control.rs:3-5]().
- **Loopback-Only Binding**: The underlying JSON-RPC loopback server listens exclusively on local loopback interfaces (`127.0.0.1`) over an ephemeral random port [crates/ui-egui/src/control.rs:4-5]().
- **Token Authentication**: Upon startup, a cryptographically random access token is generated and written to the designated control file. Any connecting client must present this token before any JSON-RPC methods are accepted [crates/ui-egui/src/control.rs:4-5]().

Sources: `crates/ui-egui/src/control.rs:1-45`

---

## 4. Input Injection & Command Execution

Automation agents drive the application by issuing JSON-RPC requests that translate directly into egui input events or engine commands [crates/ui-egui/src/control.rs:19-29]().

Supported automation primitives include:
- `ui.click`: Dispatches pointer actions targeting specific widget IDs, labels, or exact window coordinates (`{x, y}`) with configurable mouse buttons (`primary`, `secondary`, `middle`) [crates/ui-egui/src/control.rs:19-20]().
- `ui.move`: Updates pointer coordinates without triggering button states, supporting latched gestures such as middle-click autoscroll [crates/ui-egui/src/control.rs:21]().
- `ui.drag`: Performs compound press-move-release sequences across coordinate pairs (`from` to `to`) with optional interpolation steps and modifier keys, avoiding tool collision conflicts [crates/ui-egui/src/control.rs:22-23]().
- `ui.type` / `ui.key`: Injects text streams or discrete key codes with modifiers into the currently focused widget [crates/ui-egui/src/control.rs:24]().
- `ui.command`: Executes registered menu and toolbar commands directly via the command registry (e.g., `file.save`, `print.dialog`) [crates/ui-egui/src/control.rs:25]().
- `ui.screenshot`: Captures a base64-encoded PNG image of the rendering canvas or an optional cropped region [crates/ui-egui/src/control.rs:30]().

Input events are batched and consumed by `ControlPlugin::input_hook`, ensuring they are processed synchronously at the precise start of an egui frame [crates/ui-egui/src/control.rs:98-122]().

Sources: `crates/ui-egui/src/control.rs:14-31`, `crates/ui-egui/src/control.rs:114-122`

---

## 5. Testing with egui_kittest Harnesses

Headless UI validation and automated integration tests rely heavily on `egui_kittest::Harness` combined with `ControlClient` [crates/ui-egui/tests/control.rs:6-52](). Tests execute against the real application state (`PdfCraftApp`) without spawning an actual operating system window.

### Harness Initialization & Test Execution Flow

```mermaid
graph TD
    subgraph "Test Harness Setup"
      HarnessBuilder["Harness::builder()<br/>crates/ui-egui/tests/control.rs:43"]
      App["PdfCraftApp::new()<br/>crates/ui-egui/tests/control.rs:44"]
      AttachControl["app.attach_control()<br/>crates/ui-egui/tests/control.rs:45"]
      HarnessRun["h.run_steps(4)<br/>crates/ui-egui/tests/control.rs:49"]
    end

    subgraph "Test Interaction Loop"
      ClientCall["call(h, client, method, params)<br/>crates/ui-egui/tests/control.rs:55"]
      Step["h.step()<br/>crates/ui-egui/tests/control.rs:58"]
      TryRecv["rx.try_recv()<br/>crates/ui-egui/tests/control.rs:59"]
    end

    HarnessBuilder -->|"build_eframe"| App
    App -->|"attaches"| AttachControl
    AttachControl -->|"initializes"| HarnessRun
    HarnessRun --> ClientCall
    ClientCall --> Step
    Step --> TryRecv
    TryRecv -->|"pending"| Step
    TryRecv -->|"replied"| Assert["Assert state"]

    classDef default stroke:#000,fill:#fff;
```

Test helper functions such as `call` and `ok` dispatch requests through the `ControlClient` and step the kittest harness until a reply is received or a 30-frame timeout is reached [crates/ui-egui/tests/control.rs:55-68](). This pattern is used extensively to test complex behaviors like middle-click autoscrolling dead zones, panel toggles, find indexing, and accessibility checking workflows [crates/ui-egui/tests/control.rs:80-143, crates/ui-egui/tests/accessibility.rs:34-88]().

Additionally, performance budget tests (`crates/ui-egui/tests/perf.rs`) use the harness to measure frame-time execution during continuous document scrolling across 500-page fixtures, enforcing strict adherence to 60 FPS performance thresholds [crates/ui-egui/tests/perf.rs:94-138]().

Sources: `crates/ui-egui/tests/control.rs:1-143`, `crates/ui-egui/tests/ui.rs:1-182`, `crates/ui-egui/tests/accessibility.rs:1-88`, `crates/ui-egui/tests/perf.rs:1-139`

---

# Page: Headless Automation & Apps

# Headless Automation & Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/pdfcraft-cli/src/main.rs](apps/pdfcraft-cli/src/main.rs)
- [apps/pdfcraft-cli/tests/run_root.rs](apps/pdfcraft-cli/tests/run_root.rs)
- [apps/pdfcraft-cli/tests/text.rs](apps/pdfcraft-cli/tests/text.rs)
- [crates/automation/README.md](crates/automation/README.md)

</details>



## Purpose & Scope

This page provides a high-level overview of the non-GUI entrypoints in PdfCraft. These components allow agents, scripts, command-line users, and external clients to interact with the rendering, engine, and organizing layers without requiring an interactive egui window [crates/automation/README.md:1-6](), [apps/pdfcraft-cli/src/main.rs:1-19](). 

The headless architecture centers on `pdfcraft-automation`, which exposes a structured tool table over the core engine [crates/automation/README.md:1-3](). This table powers both the `pdfcraft-cli` runner and the opt-in Model Context Protocol (MCP) server [crates/automation/README.md:3-33](), [apps/pdfcraft-cli/src/main.rs:14-16]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Agent["AI Agent / User Script"]
        CLICommand["CLI Subcommand & Script File"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AutomationStruct["pdfcraft_automation::Automation"]
        ToolRegistry["pdfcraft_automation::tools() -> Vec<ToolDef>"]
        CliMain["apps/pdfcraft-cli/src/main.rs:main()"]
        McpServer["pdfcraft_automation::mcp::McpServer"]
    end

    Agent -->|"JSON-RPC / Stdio"| McpServer
    CLICommand -->|"Invocation"| CliMain
    CliMain -->|"Drives"| AutomationStruct
    McpServer -->|"Wraps"| AutomationStruct
    AutomationStruct -->|"Exposes"| ToolRegistry

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Bridging agent interactions and command-line entrypoints to core automation structs.*
Sources: [crates/automation/README.md:1-16](), [apps/pdfcraft-cli/src/main.rs:44-79]()

---

## 6.1 Automation Tool Surface

The automation tool surface provides a uniform, JSON-serializable tool table over the PdfCraft engine [crates/automation/README.md:1-6](). Tools are defined as `ToolDef` entries containing schemas, descriptions, read-only/destructive hints, and mappings to underlying command registry IDs [crates/automation/README.md:14-22](). 

Path security and sandboxing are enforced centrally: when a root directory is configured via `Automation::with_root` or the CLI `--root` flag, all file system operations are strictly confined within that boundary [crates/automation/README.md:11](), [apps/pdfcraft-cli/src/main.rs:24-25](). Any attempts to escape via relative traversal or absolute paths outside the root are rejected uniformly [crates/automation/README.md:27]().

For detailed information on tool schemas, argument validation, command mappings, and path sandboxing, see [Automation Tool Surface](#6.1).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ScriptCall["Step Execution / CLI Run"]
        SandboxCheck["Path Confinement Check"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AutomationCall["pdfcraft_automation::Automation::call"]
        PathResolver["pdfcraft_automation::Automation::write_output"]
        RunTest["apps/pdfcraft-cli/tests/run_root.rs"]
    end

    ScriptCall -->|"Calls"| AutomationCall
    AutomationCall -->|"Validates Path"| PathResolver
    PathResolver -->|"Tested by"| RunTest

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Execution flow and path confinement linking script commands to sandbox security code.*
Sources: [crates/automation/README.md:11-13]()

Sources: [crates/automation/README.md:1-40](), [apps/pdfcraft-cli/tests/run_root.rs:1-92]()

---

## 6.2 MCP Server

PdfCraft includes an opt-in Model Context Protocol (MCP) server that exposes document inspection tools, resources, and prompts over standard input and output [crates/automation/README.md:29-34](). It communicates using newline-delimited JSON-RPC 2.0 and remains inactive unless explicitly launched [crates/automation/README.md:15-31]().

Open documents are exposed read-only as MCP resources (such as JSON summaries, extracted text, and rendered page images at configurable DPI), allowing AI assistants to inspect document structures and inspect visual output securely [crates/automation/README.md:33]().

For detailed information on JSON-RPC method handlers, resource URI templates, and client configurations, see [MCP Server](#6.2).

Sources: [crates/automation/README.md:1-34]()

---

## 6.3 CLI and Application Binaries

The `pdfcraft-cli` binary provides direct command-line access to core operations such as document inspection, rendering, text extraction, editing, combination, splitting, and test validation harnesses [apps/pdfcraft-cli/src/main.rs:1-33](). It also acts as the runner for automation JSON scripts and the MCP server [apps/pdfcraft-cli/src/main.rs:14-16]().

In addition to the CLI, the repository builds desktop application binaries (`apps/pdfcraft`) and WebAssembly targets (`pdfcraft-web`), supporting multi-platform deployments from a shared engine stack.

For detailed information on CLI verbs, script execution options, and target packaging, see [CLI and Application Binaries](#6.3).

Sources: [apps/pdfcraft-cli/src/main.rs:1-79](), [apps/pdfcraft-cli/tests/text.rs:1-59]()

---

# Page: Automation Tool Surface

# Automation Tool Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/automation/src/tools.rs](crates/automation/src/tools.rs)
- [crates/automation/tests/automation.rs](crates/automation/tests/automation.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)

</details>



## Purpose and Scope
This page documents the headless automation layer of PdfCraft (`pdfcraft-automation`), which provides an L7 agent control surface [crates/automation/src/lib.rs:1-3] over the engine session model. It acts as the underlying driver for the Model Context Protocol (MCP) server [crates/automation/src/lib.rs:6], the CLI run verbs [crates/automation/src/lib.rs:6], and UI testing harnesses. The automation surface guarantees that all tools are fully described via JSON schemas [crates/automation/src/tools.rs:15], execute within strict path security sandboxes [crates/automation/src/lib.rs:10], and cleanly map to engine commands [crates/automation/src/tools.rs:3-4].

---

## 1. Automation Runner Architecture
The core driver is the `Automation` struct [crates/automation/src/lib.rs:81-88], which wraps an engine `Session` [crates/automation/src/lib.rs:82], manages optional root directory boundaries [crates/automation/src/lib.rs:83], and caches derived assets such as synchronous `PageRenderer` instances [crates/automation/src/lib.rs:85] and extracted `PageText` caches [crates/automation/src/lib.rs:87].

```mermaid
graph TD
    A["User / Agent Input"] --> B["Automation::call"]
    B --> C["tools::find & check_args"]
    C --> D["Session"]
    D --> E["pdfcraft_cos::Document"]
    B --> F["Automation::renderers"]
    B --> G["Automation::texts"]
    
    style B fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for runner execution.*

**Sources:** `crates/automation/src/lib.rs:81-171`, `crates/automation/tests/automation.rs:48-60`

---

## 2. Tool Schema System
Every automation tool is represented by a `ToolDef` struct [crates/automation/src/tools.rs:10-23] defined in the tool catalog (`tools()`) [crates/automation/src/tools.rs:107]. Tool definitions include stability flags, schema declarations, and linkages to engine menu commands [crates/automation/src/tools.rs:21].

### `ToolDef` Properties
* `name`: Stable `[a-z_]` identifier for tool invocation [crates/automation/src/tools.rs:12].
* `title`: Human-readable display title [crates/automation/src/tools.rs:13].
* `description`: Purpose statement for LLM agent instruction contexts [crates/automation/src/tools.py:14].
* `input_schema`: JSON Schema (Draft 2020-12 subset) constraining the arguments object [crates/automation/src/tools.rs:15-16].
* `read_only`: Boolean flag indicating if the call modifies documents or files [crates/automation/src/tools.rs:17-18].
* `destructive`: Boolean flag indicating if content deletion or file overwrites occur [crates/automation/src/tools.rs:19-20].
* `command`: Optional registry command ID (`&'static str`) that the tool automates [crates/automation/src/tools.rs:21-22].

```rust
pub struct ToolDef {
    pub name: &'static str,
    pub title: &'static str,
    pub description: &'static str,
    pub input_schema: Value,
    pub read_only: bool,
    pub destructive: bool,
    pub command: Option<&'static str>,
}
```
*(Reference: `crates/automation/src/tools.rs:10-23`)*

**Sources:** `crates/automation/src/tools.rs:1-144`, `crates/automation/tests/automation.rs:67-94`

---

## 3. Command Mapping & Execution Flow
Tool dispatch occurs through `Automation::call()` [crates/automation/src/lib.rs:136], which verifies argument structures against schema rules [crates/automation/src/lib.rs:143] before executing corresponding engine logic or state changes.

```mermaid
graph TD
    A["Automation::call"] --> B["tools::find"]
    B --> C["tools::check_args"]
    C --> D{"Tool Match"}
    D -->|"doc_open"| E["Automation::doc_open"]
    D -->|"doc_save"| F["Automation::doc_save"]
    D -->|"page_render"| G["Automation::page_render"]
    D -->|"text_extract"| H["Automation::text_extract"]

    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Control flow bridging tool names to internal implementation functions.*

**Sources:** `crates/automation/src/lib.rs:136-171`, `crates/automation/src/tools.rs:107-144`

---

## 4. Sandbox Roots & Path Security
To prevent arbitrary file access during automation sessions, `Automation` supports an optional root path configuration via `Automation::with_root()` [crates/automation/src/lib.rs:102-109]. 

When a root is set:
1. The path is canonicalized to ensure it represents a valid directory [crates/automation/src/lib.rs:103-106].
2. Relative paths read or written by tools are restricted to resolve within this root boundary [crates/automation/src/lib.rs:11].
3. Outputs are written atomically using `write_atomic()` to avoid partial writes [crates/automation/src/lib.rs:128].
4. If no root is specified, relative paths resolve against the current working directory, and special outputs such as `/dev/stdout` remain functional [crates/automation/src/lib.rs:129-130].

**Sources:** `crates/automation/src/lib.rs:102-133`, `crates/automation/tests/automation.rs:38-50`

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/mcp.rs](crates/automation/src/mcp.rs)
- [crates/automation/src/tools.rs](crates/automation/src/tools.rs)
- [crates/automation/tests/automation.rs](crates/automation/tests/automation.rs)

</details>



## Purpose and Scope

The Model Context Protocol (MCP) server integration within PdfCraft provides a standard, secure mechanism for Large Language Models and AI agents to interact with open PDF documents programmatically. Implemented inside the `pdfcraft-automation` crate (`[crates/automation/src/mcp.rs:1-147]()`), the MCP server operates strictly as an opt-in local utility invoked via `pdfcraft-cli mcp`. It uses newline-delimited JSON-RPC 2.0 over standard input and output (`stdin`/`stdout`), opening no network ports. 

The server exposes PdfCraft's full automation tool surface (`[crates/automation/src/tools.rs:10-144]()`), read-only document resources, and resource templates, enabling AI assistants to inspect, query, render, and edit PDFs safely under user control.

Sources: `[crates/automation/src/mcp.rs:1-147]()`, `[crates/automation/src/tools.rs:10-144]()`

---

## Architecture & Transport Protocol

The `McpServer` struct wraps an `Automation` instance (`[crates/automation/src/mcp.rs:34-46]`) and processes line-oriented input streams (`[crates/automation/src/mcp.rs:47-60]()`). 

```mermaid
graph TD
    subgraph "Natural Language Space (AI Client)"
        A["Agent prompt"] -->|JSON-RPC over stdio| B["McpServer::serve"]
    end

    subgraph "Code Entity Space"
        B -->|Line parsing| C["McpServer::handle_line"]
        C -->|JSON extraction| D["McpServer::handle"]
        D -->|Method routing| E["McpServer::dispatch"]
        E -->|Tool execution| F["Automation::call"]
        E -->|Resource query| G["McpServer::read_resource"]
    end

    Sources: ["crates/automation/src/mcp.rs:34-118"]
```

### Protocol Handling and Lifecycle
1. **Initialization**: The server speaks protocol revisions managed by `PROTOCOL_VERSIONS` (newest first, e.g., `"2025-06-18"`, `"2025-03-26"`, `"2024-11-05"`) (`[crates/automation/src/mcp.rs:21-22]`, `[crates/automation/src/mcp.rs:88-98]()`).
2. **Message Dispatch**: Incoming JSON-RPC payloads are parsed using `McpServer::handle_line` and routed via `McpServer::dispatch` (`[crates/automation/src/mcp.rs:63-87]()`). Notifications (messages lacking an `id`) return no responses (`[crates/automation/src/mcp.rs:71-85]()`).
3. **Error Management**: Standard JSON-RPC error codes are returned for protocol violations (`PARSE_ERROR: -32700`, `INVALID_REQUEST: -32600`, `METHOD_NOT_FOUND: -32601`, `INVALID_PARAMS: -32602`), while tool execution faults report `isError: true` inside the result payload so agents can parse and recover from tool errors (`[crates/automation/src/mcp.rs:24-27]`, `[crates/automation/src/mcp.rs:104-108]()`).

Sources: `[crates/automation/src/mcp.rs:21-118]()`

---

## Tools Exposure & Validation

Tools are registered via `tools()` (`[crates/automation/src/tools.rs:107-144]()`), providing descriptions and JSON schemas (Draft 2020-12 subset) for arguments. Each `ToolDef` specifies metadata indicating whether an operation is read-only or destructive (`[crates/automation/src/tools.rs:10-23]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Agent requests tool call"] -->|tools/call JSON-RPC| I["McpServer::dispatch"]
    end

    subgraph "Code Entity Space"
        I -->|Lookup tool schema| J["tools() function"]
        J -->|Validate & execute| K["Automation::call"]
        K -->|Return Content| L["call_result() helper"]
    end

    Sources: ["crates/automation/src/mcp.rs:99-109", "crates/automation/src/tools.rs:107-144"]
```

### Tool Definitions & Safety Checks
- **Names & Schemas**: Tool names must use only `[a-z_]` to comply with MCP client requirements (`[crates/automation/src/tools.rs:1-5]()`, `[crates/automation/tests/automation.rs:67-83]()`).
- **Destructive Tagging**: File-writing operations (e.g., `doc_export_data`, `accessibility_report`, `image_save`) are explicitly marked as non-read-only and potentially destructive (`[crates/automation/tests/automation.rs:87-94]()`).
- **Command Mapping**: Tools optionally link back to engine registry command IDs via `command`, allowing `command_list` to inform agents which menu action corresponds to a given tool (`[crates/automation/src/tools.rs:10-23]`, `[crates/automation/src/tools.rs:107-144]()`).

Sources: `[crates/automation/src/tools.rs:10-144]`, `[crates/automation/tests/automation.rs:67-94]()`

---

## Resources and URI Templates

The MCP server exposes open documents read-only as resources through the custom `pdfcraft://` URI scheme (`[crates/automation/src/mcp.rs:1-13]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        M["Agent reads resource URI"] -->|resources/read| N["McpServer::read_resource"]
    end

    subgraph "Code Entity Space"
        N -->|Parse URI| O["parse_uri() function"]
        O -->|Match pattern| P["Resource enum variants"]
        P -->|Info/Text/Image| Q["Automation data fetch"]
    end

    Sources: ["crates/automation/src/mcp.rs:112-143"]
```

### Resource Schemas and Parsing
URIs are parsed using `parse_uri` (`[crates/automation/src/mcp.rs:130-143]()`) into the `Resource` enum (`[crates/automation/src/mcp.rs:122-128]()`):
- `pdfcraft://doc/{doc}/info`: Document metadata and structure as JSON (`[crates/automation/src/mcp.rs:124]()`).
- `pdfcraft://doc/{doc}/text`: Full extracted text of the document (`[crates/automation/src/mcp.rs:125]()`).
- `pdfcraft://doc/{doc}/page/{page}/text`: Extracted text for a specific page (`[crates/automation/src/mcp.rs:126]()`).
- `pdfcraft://doc/{doc}/page/{page}/image`: Rendered PNG image of a page, accepting an optional `?dpi=` query parameter (1–600) (`[crates/automation/src/mcp.rs:127]`, `[crates/automation/src/mcp.rs:133]()`).

Sources: `[crates/automation/src/mcp.rs:112-143]()`

---

## Client Configuration

Because the server communicates entirely over `stdin`/`stdout`, users configure their Model Context Protocol clients (such as Claude Desktop or custom agents) to spawn `pdfcraft-cli mcp` as a subprocess. 

Example client configuration fragment:
```json
{
  "mcpServers": {
    "pdfcraft": {
      "command": "pdfcraft-cli",
      "args": ["mcp"]
    }
  }
}
```

Upon startup, the server provides built-in prompt instructions (`INSTRUCTIONS`) advising agents to open files using `doc_open`, inspect properties or extract text, perform undoable edits, and utilize document resources (`[crates/automation/src/mcp.rs:29-32]()`).

Sources: `[crates/automation/src/mcp.rs:29-32]()`

---

# Page: CLI and Application Binaries

# CLI and Application Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/pdfcraft-cli/src/main.rs](apps/pdfcraft-cli/src/main.rs)
- [apps/pdfcraft-cli/tests/run_root.rs](apps/pdfcraft-cli/tests/run_root.rs)
- [apps/pdfcraft-cli/tests/text.rs](apps/pdfcraft-cli/tests/text.rs)
- [apps/pdfcraft/src/main.rs](apps/pdfcraft/src/main.rs)
- [crates/automation/README.md](crates/automation/README.md)
- [packaging/.shellcheckrc](packaging/.shellcheckrc)
- [packaging/linux/nfpm.yaml](packaging/linux/nfpm.yaml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/linux/postinst.sh](packaging/linux/postinst.sh)
- [packaging/web/README.md](packaging/web/README.md)

</details>



## Purpose and Scope
This section details the entrypoint binaries and distribution targets of the PdfCraft ecosystem: the headless command-line interface (`pdfcraft-cli`), the desktop graphical application (`apps/pdfcraft`), and the browser-targeted WebAssembly build (`pdfcraft-web`). It describes their command routing, execution lifecycles, sandboxing mechanisms, and deployment packaging.

Sources: `apps/pdfcraft-cli/src/main.rs:1-35()`, `apps/pdfcraft/src/main.rs:1-20()`, `packaging/web/README.md:1-15()`

---

## 1. `pdfcraft-cli`: Headless Verbs and Script Runner

The `pdfcraft-cli` binary provides a non-interactive, headless command-line interface for inspecting, rendering, manipulating, and automating PDF documents. It enforces strict lints against unwraps and panics (`apps/pdfcraft-cli/src/main.rs:34-34()`).

Execution begins in `main()`, which collects command-line arguments and dispatches them to verb handlers based on the first positional argument (`apps/pdfcraft-cli/src/main.rs:44-71()`). Supported subcommands include:
- `info`: Outputs document summary metrics as JSON (`apps/pdfcraft-cli/src/main.rs:48()`, `apps/pdfcraft-cli/src/main.rs:106-125()`).
- `render`: Renders a specific page to an image format (`apps/pdfcraft-cli/src/main.rs:49()`).
- `text`: Extracts text from document pages, separating pages with form feeds (`apps/pdfcraft-cli/src/main.rs:50()`, `apps/pdfcraft-cli/src/main.rs:127-144()`).
- `edit`, `combine`, `extract`, `split`: Structural document manipulation verbs (`apps/pdfcraft-cli/src/main.rs:51-54()`).
- `check`: Robustness validation runner that processes files and directories in isolated child processes (`apps/pdfcraft-cli/src/main.rs:30-32()`, `apps/pdfcraft-cli/src/main.rs:55()`).
- `tools` and `run`: Exposes the headless tool table (`pdfcraft-automation`) for single tool execution or script execution via JSON files (`apps/pdfcraft-cli/src/main.rs:13-15()`, `apps/pdfcraft-cli/src/main.rs:57-58()`).
- `mcp`: Launches the Model Context Protocol JSON-RPC server over stdio when compiled with the `mcp` feature (`apps/pdfcraft-cli/src/main.rs:16()`, `apps/pdfcraft-cli/src/main.rs:60-61()`).
- `ui`: Drives a running GUI instance via the control channel (`apps/pdfcraft-cli/src/main.rs:17-18()`).

```mermaid
graph TD
    CLI["CLI Entrypoint\n[apps/pdfcraft-cli/src/main.rs:44]"] --> MatchArgs["Match Verb\n[apps/pdfcraft-cli/src/main.rs:47]"]
    MatchArgs -->|info| InfoFn["info()\n[apps/pdfcraft-cli/src/main.rs:106]"]
    MatchArgs -->|text| TextFn["text()\n[apps/pdfcraft-cli/src/main.rs:127]"]
    MatchArgs -->|run| RunFn["run()\n[apps/pdfcraft-cli/src/main.rs:58]"]
    MatchArgs -->|mcp| McpFn["mcp()\n[apps/pdfcraft-cli/src/main.rs:60]"]
    RunFn --> AutomationEngine["pdfcraft-automation\n[crates/automation/README.md:3]"]
    McpFn --> AutomationEngine
```
*Figure 1: CLI command dispatch architecture mapping natural language operations to Rust functions.*

Sources: `apps/pdfcraft-cli/src/main.rs:1-79()`, `crates/automation/README.md:1-16()`

---

## 2. Path Security and Sandbox Roots

When running automation scripts or tool chains via `pdfcraft-cli run --script steps.json --root DIR`, path safety is strictly enforced (`apps/pdfcraft-cli/src/main.rs:14-25()`). 

Every path argument passed to a tool or step (including output destinations) must resolve strictly inside the designated root directory (`crates/automation/README.md:27()`). 
- Relative paths resolve within the root directory rather than the current working directory (`apps/pdfcraft-cli/tests/run_root.rs:70-73()`).
- Path traversal attempts containing `..` or symbolic links pointing outside the root are intercepted and refused (`crates/automation/README.md:27()`, `apps/pdfcraft-cli/tests/run_root.rs:46-54()`).
- Platform-specific path escapes—such as Windows network shares (`\\host\share`), raw device paths (`\\.\`), or alternate drive letters—are blocked unconditionally without external network queries (`crates/automation/README.md:27()`, `apps/pdfcraft-cli/tests/run_root.rs:47-54()`).

```mermaid
graph TD
    InputPath["Input Path Argument"] --> ResolvePath["Resolve Relative/Absolute"]
    ResolvePath --> CheckRoot{"Inside --root DIR?"}
    CheckRoot -->|No| Refuse["Refusal Error\n'is outside allowed directory'"]
    CheckRoot -->|Yes| CheckTraversal{"Contains Symlink/.. Escape?"}
    CheckTraversal -->|Yes| Refuse
    CheckTraversal -->|No| Execute["Execute Tool Operation"]
```
*Figure 2: Sandbox evaluation pipeline for path security during headless execution.*

Sources: `crates/automation/README.md:27()`, `apps/pdfcraft-cli/tests/run_root.rs:1-92()`

---

## 3. `apps/pdfcraft`: Desktop GUI Binary

The desktop graphical interface binary (`apps/pdfcraft`) initializes the `PdfCraftApp` window shell (`apps/pdfcraft/src/main.rs:20()`). 

### Startup & Lifecycle
1. **Panic Hooks:** Installs a global panic hook that captures stack traces and logs diagnostic output (`apps/pdfcraft/src/main.rs:66-72()`).
2. **Argument Parsing:** Consumes CLI flags (such as `--version`, `--control`, window states, and view options) along with positional file arguments (`apps/pdfcraft/src/main.rs:73-90()`).
3. **Legacy Migration:** Executes `migrate_legacy_folders()` to safely move historical configuration and cache data from the former project name (*PrintCraft*) to *PdfCraft* (`apps/pdfcraft/src/main.rs:39-61()`).
4. **Window Configuration:** Configures the `eframe` native options, viewports, Wayland application ID (`ai.storyteller.pdfcraft`), and platform icons (`apps/pdfcraft/src/main.rs:27-34()`, `apps/pdfcraft/src/main.rs:92-110()`).
5. **Control Channel Attachment:** If `--control <file>` is specified, attaches a loopback server connection to allow programmatic driving of the live GUI via `pdfcraft-cli ui` (`apps/pdfcraft/src/main.rs:133-138()`).

Sources: `apps/pdfcraft/src/main.rs:1-138()`

---

## 4. `pdfcraft-web`: WASM Target

The WebAssembly build (`pdfcraft-web`) packages PdfCraft into a client-side web application requiring no server-side execution runtime (`packaging/web/README.md:1-13()`).

### Distribution Layout & Web Hosting
The release package contains:
- `index.html`: Static entry page loading assets via relative paths (`packaging/web/README.md:8()`).
- `pdfcraft-web-<hash>.js`: Generated `wasm-bindgen` ES module glue (`packaging/web/README.md:9()`).
- `pdfcraft-web-<hash>_bg.wasm`: Compiled core application binary (`packaging/web/README.md:10()`).

### Server Requirements and Fallbacks
- **MIME Types:** `.wasm` files must be served strictly as `application/wasm` to allow browser stream-compilation (`packaging/web/README.md:24-26()`).
- **Renderer Selection:** Uses WebGPU by default, with automatic fallbacks to WebGL2 or the CPU canvas path controlled via URL query flags (`?webgl` or `?cpu`) (`packaging/web/README.md:78-85()`).

Sources: `packaging/web/README.md:1-90()`

---

# Page: Build, Test, Packaging & Release

# Build, Test, Packaging & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [crates/automation/Cargo.toml](crates/automation/Cargo.toml)
- [deny.toml](deny.toml)

</details>



This section provides a high-level overview of the developer tooling, continuous integration pipelines, multi-platform packaging, and testing strategies that govern the PdfCraft codebase. PdfCraft relies heavily on `cargo xtask` orchestration, strict dependency linting via `cargo-deny`, GitHub Actions workflows, and multi-layered testing regimes.

---

## 7.1 xtask Developer Tooling

The developer workflow in PdfCraft is unified under a custom `xtask` binary crate. Instead of relying on sprawling shell scripts, all meta-tasks—such as running CI gates, fuzzing targets, validating workspace layering, managing feature parity manifests, and generating demo assets—are executed via `cargo xtask` subcommands [/.github/workflows/ci.yml:73-77]().

For details on individual task implementations, argument schemas, and asset generation pipelines, see [xtask Developer Tooling](#7.1).

**Sources:**
- `/.github/workflows/ci.yml`: 73-77

---

## 7.2 CI Pipelines & Lint Gates

Continuous integration is driven by GitHub Actions workflows located in `[/.github/workflows/ci.yml]().` The CI pipeline enforces rigorous code quality gates across Linux, macOS, and Windows. This includes formatting checks (`cargo fmt`), strict linting (`cargo clippy`), architectural layering validation (`cargo xtask layers`), asset consistency checks (`cargo xtask assets`), and dependency license audits via `[deny.toml]()`.

```mermaid
workflow "CIPipeline" {
    title "CI Pipeline and Lint Gates Architecture"
    direction TD
    githubActions [.github/workflows/ci.yml] -->|Triggers| matrixJob [test (ubuntu/macos/windows)]
    matrixJob -->|Runs| cargoFmt [cargo_fmt]
    matrixJob -->|Runs| cargoClippy [cargo_clippy]
    matrixJob -->|Runs| cargoTest [cargo_test]
    matrixJob -->|Runs| xtaskLayers [cargo_xtask_layers]
    githubActions -->|Audits Dependencies| cargoDeny [deny.toml]
}
```

For details on workflow triggers, `clippy.toml` / `deny.toml` policies, and packaging lint rules, see [CI Pipelines & Lint Gates](#7.2).

**Sources:**
- `/.github/workflows/ci.yml`: 1-127
- `[deny.toml]`: 1-51

---

## 7.3 Packaging & Releases

PdfCraft builds native desktop packages, web targets, and headless binaries across diverse platforms. Distribution channels include Windows MSI/WiX installers and ARM64 packages, macOS application bundles, Linux `nfpm` and Flatpak packages, FreeBSD targets, and a WebAssembly (`wasm32-unknown-unknown`) web package [/.github/workflows/ci.yml:83-96](). 

The release workflow automates version stamping, cryptographic signing integration, and binary artifact publishing alongside comprehensive documentation builds.

For details on distribution formats, build scripts, and release choreography, see [Packaging & Releases](#7.3).

**Sources:**
- `/.github/workflows/ci.yml`: 83-96

---

## 7.4 Testing Strategy

Testing in PdfCraft spans multiple execution contexts to ensure high resilience and correctness:
- **Unit Tests:** Embedded within individual core and feature crates.
- **UI Tests:** Driven by `ui-egui` `kittest` suites for component and rendering verification.
- **Automation Integration Tests:** Headless control channel checks via `pdfcraft-automation` [crates/automation/Cargo.toml:1-26]().
- **Fuzzing & Corpus Tests:** Scheduled fuzz targets fed by the `pdf.js` corpus [/.github/workflows/ci.yml:106-126]().
- **Performance & Sign Tests:** Specialized test data suites for digital signature verification and rendering benchmarks.

```mermaid
flowchart TD
    sub1["TestingStrategies"] -->|UnitLevel| sub2["InCrateUnitTests"]
    sub1 -->|GUILevel| sub3["EguiKittestSuites"]
    sub1 -->|HeadlessLevel| sub4["AutomationIntegrationTests"]
    sub1 -->|StressLevel| sub5["FuzzCorporaAndMutation"]
    sub4 -->|VerifiesEngine| pdfcraftEngine["pdfcraft-engine"]
    sub5 -->|RunsViaCI| ciWorkflow[".github/workflows/ci.yml"]
```

For details on test harnesses, fuzz corpora configurations, and performance suites, see [Testing Strategy](#7.4).

**Sources:**
- `/.github/workflows/ci.yml`: 20-71, 106-126
- `/crates/automation/Cargo.toml`: 1-27

---

# Page: xtask Developer Tooling

# xtask Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/demo/showcase.html](assets/demo/showcase.html)
- [xtask/src/assets.rs](xtask/src/assets.rs)
- [xtask/src/demo_pdf/mod.rs](xtask/src/demo_pdf/mod.rs)
- [xtask/src/demo_pdf/postprocess.rs](xtask/src/demo_pdf/postprocess.rs)
- [xtask/src/fuzz.rs](xtask/src/fuzz.rs)
- [xtask/src/gates.rs](xtask/src/gates.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/parity.rs](xtask/src/parity.rs)
- [xtask/src/version.rs](xtask/src/version.rs)

</details>



## Purpose and Scope

The `xtask` workspace automation tool, located in `xtask/`, coordinates project maintenance tasks, quality gates, fuzzing campaigns, versioning operations, asset governance, parity validations, and demo PDF generation for PdfCraft [xtask/src/main.rs:1-32](). Built as a standard cargo xtask binary, it runs on stable Rust and depends entirely on workspace-local scripts and dependencies without modifying Cargo's core compilation pipeline.

---

## 1. xtask Architecture & Subcommand Entrypoint

The xtask binary entry point parses command-line arguments and dispatches execution to dedicated modules via the `COMMANDS` static registry [xtask/src/main.rs:17-32](). Each subcommand maps to a Rust function accepting a slice of string arguments and returning an `anyhow::Result<()>`.

```mermaid
graph TD
    A["main() [xtask/src/main.rs:39-61]"] --> B{"Command Match"}
    B -->|"version"| C["version_cmd [xtask/src/version.rs:78-112]"]
    B -->|"layers"| D["gates::layers [xtask/src/gates.rs:49-72]"]
    B -->|"ci"| E["gates::ci [xtask/src/gates.rs:97-118]"]
    B -->|"assets"| F["assets::run [xtask/src/assets.rs:150-178]"]
    B -->|"fuzz"| G["fuzz::run [xtask/src/fuzz.rs:1-17]"]
    B -->|"parity"| H["parity::run [xtask/src/parity.rs:160-172]"]
    B -->|"demo-pdf"| I["demo_pdf::run [xtask/src/demo_pdf/mod.rs:22-88]"]
    
    subclass A,C,D,E,F,G,H,I code-node;
```
*Figure 1: xtask Subcommand Execution Dispatch Flow.*

Sources: `[xtask/src/main.rs:17-61]`, `[xtask/src/version.rs:78-112]`, `[xtask/src/gates.rs:49-118]`, `[xtask/src/assets.rs:150-178]`, `[xtask/src/parity.rs:160-172]`, `[xtask/src/demo_pdf/mod.rs:22-88]()`.

---

## 2. Quality Gates & CI Bundle

Quality gates enforce architectural layering, target compilation validity, dependency licensing restrictions, version synchronization, and asset compliance [xtask/src/gates.rs:1-138], [xtask/src/assets.rs:1-178], [xtask/src/version.rs:1-112].

### Layering, WASM Targets, and CI
* **Layering Enforcement**: `cargo xtask layers` queries workspace metadata and verifies that crate dependencies adhere to the layering architecture rules defined in architectural specs [xtask/src/gates.rs:41-72].
* **WASM Checks**: `cargo xtask wasm` runs `cargo check --target wasm32-unknown-unknown` across all non-GUI crates to prevent regressions in WebAssembly targets [xtask/src/gates.rs:74-95].
* **CI Suite**: `cargo xtask ci` executes formatting checks, clippy diagnostics with warnings denied, workspace unit tests, layer validations, WASM target checks, asset policies, cargo-deny audits, and feature parity evaluations sequentially [xtask/src/gates.rs:97-118].

Sources: `[xtask/src/gates.rs:41-118]()`.

### Version Management
The version single source of truth resides in the root `Cargo.toml` under `[workspace.package]` [xtask/src/version.rs:1-5]. `cargo xtask version set X.Y.Z[-pre]` performs atomic updates to the root manifest, stages changes in `target/`, rotates `Cargo.lock` workspace entries via `cargo update --workspace`, and validates semver compliance [xtask/src/version.rs:41-112].

```mermaid
graph TD
    A["cargo xtask version set X.Y.Z [xtask/src/version.rs:78-112]"] --> B["version::validate [xtask/src/version.rs:41-57]"]
    B --> C["version::replace [xtask/src/version.rs:19-38]"]
    C --> D["Write target/Cargo.toml.xtask-version [xtask/src/version.rs:90-93]"]
    D --> E["Rename to Cargo.toml [xtask/src/version.rs:93]"]
    E --> F["cargo update --workspace [xtask/src/version.rs:95-106]"]
```
*Figure 2: Workspace Version Update Data Flow.*

Sources: `[xtask/src/version.rs:1-112]()`.

### Asset Governance & Policy Enforcement
`cargo xtask assets` validates repository assets against `ATTRIBUTION.toml` [xtask/src/assets.rs:1-178]. It verifies:
* Every binary asset file contains a matching SHA-256 hash entry [xtask/src/assets.rs:5-11].
* Declared licenses map to approved SPDX identifiers in `ALLOWED_LICENCES` [xtask/src/assets.rs:23-36].
* Adobe-authored technical data files are restricted to the approved closed list `ADOBE_DATA_ALLOWED` [xtask/src/assets.rs:38-44].
* `ATTRIBUTION.md` matches programmatically rendered documentation; `--write` regenerates it [xtask/src/assets.rs:150-163].

Sources: `[xtask/src/assets.rs:1-178]()`.

---

## 3. Mutation Fuzzing Engine

`cargo xtask fuzz` runs a deterministic mutation fuzzer on stable Rust [xtask/src/fuzz.rs:1-20]. It operates on synthetic fallback seeds and optional `corpus/` test files [xtask/src/fuzz.rs:3-7].

```mermaid
graph TD
    A["Synthetic Seeds & Corpus [xtask/src/fuzz.rs:3-7, 149-172]"] --> B["Mutation Engine xorshift64* [xtask/src/fuzz.rs:36-141]"]
    B --> C["Write fuzz-out/work/ [xtask/src/fuzz.rs:7-11]"]
    C --> D["Spawn pdfcraft-cli check-one [xtask/src/fuzz.rs:7]"]
    D --> E{"Process Result"}
    E -->|Crash / Panic| F["Minimize & Save to fuzz-out/findings/ [xtask/src/fuzz.rs:9-11]"]
    E -->|Timeout| G["Log Hang [xtask/src/fuzz.rs:9-11]"]
    E -->|Success| B
```
*Figure 3: Mutation Fuzzing Loop Architecture.*

### Fuzzing Loop Behavior
1. **Mutation**: Selects random mutation strategies (byte flips, syntax token splicing, chunk deletion/duplication, numeric boundary injection, stream body corruption) using an `xorshift64*` RNG [xtask/src/fuzz.rs:36-141].
2. **Execution**: Spawns `pdfcraft-cli check-one <file> --edit` as a child process with a strict timeout [xtask/src/fuzz.rs:7].
3. **Analysis**: Classifies child process termination signals or panics outside safety nets as **crashes**, and execution overruns as **hangs** [xtask/src/fuzz.rs:9-11]. Minimizes failing test cases and stores artifacts in `fuzz-out/findings/` [xtask/src/fuzz.rs:9-11].

Sources: `[xtask/src/fuzz.rs:1-172]()`.

---

## 4. Feature Parity Validation

`cargo xtask parity` parses `parity/acrobat-features.toml` to measure development milestones and feature completeness against Adobe Acrobat capabilities [xtask/src/parity.rs:1-172].

### Validation Checks
* **Schema Enforcement**: Ensures unique feature IDs (`area.kebab-name`), valid area classifications (`A` through `N`), supported tiers (`P0`–`P3`, `N/A`), and milestones (`M0`–`M14`) [xtask/src/parity.rs:110-134].
* **Command & Tool Reachability**: Confirms that every command string declared under `shipped` or `partial` features exists in the engine registry (`crates/engine/src/commands.rs`) and every tool exists in the automation table (`crates/automation/src/tools.rs`) [xtask/src/parity.rs:134-141].
* **Test Evidence Verification**: Validates that features marked `shipped` cite test paths containing the referenced test function definition [xtask/src/parity.rs:142-155].

Sources: `[xtask/src/parity.rs:1-172]()`.

---

## 5. Demo PDF & Asset Pipeline

`cargo xtask demo-pdf` compiles the PdfCraft showcase document by orchestrating headless browser rendering and low-level PDF manipulation [xtask/src/demo_pdf/mod.rs:1-88].

```mermaid
graph TD
    A["assets/demo/showcase.html [xtask/src/demo_pdf/mod.rs:55-62]"] --> B["Rasterize Mandelbrot PNG [xtask/src/demo_pdf/mod.rs:51-53]"]
    B --> C["Headless Chrome Print PDF [xtask/src/demo_pdf/mod.rs:64-67]"]
    C --> D["lopdf Post-Processing [xtask/src/demo_pdf/mod.rs:69-77]"]
    D --> E["Marker Links to Annotations [xtask/src/demo_pdf/postprocess.rs:47-87]"]
    E --> F["Append AcroForm & Outlines [xtask/src/demo_pdf/postprocess.rs:109-130]"]
    F --> G["Font Verification vs ATTRIBUTION.toml [xtask/src/demo_pdf/mod.rs:73-76]"]
    G --> H["Output dist/demo/pdfcraft-showcase.pdf [xtask/src/demo_pdf/mod.rs:39]"]
```
*Figure 4: Demo PDF Generation Pipeline.*

### Processing Steps
1. **HTML Preparation**: Injects procedural PNG textures and base64 assets into `assets/demo/showcase.html` [xtask/src/demo_pdf/mod.rs:51-62].
2. **Headless Printing**: Invokes headless Google Chrome or Chromium to generate raw page layouts and vector text streams [xtask/src/demo_pdf/mod.rs:64-67].
3. **lopdf Enhancement**: Loads the intermediate PDF into `lopdf::Document`, converts marker links (`https://mark.pdfcraft.invalid/`) into interactive annotations, appends AcroForm interactive fields, and constructs outline structures [xtask/src/demo_pdf/postprocess.rs:33-165].
4. **Font Policy Enforcement**: Scans all embedded fonts to ensure compliance with permissible OFL font lists specified in `ATTRIBUTION.toml` [xtask/src/demo_pdf/mod.rs:73-76].

Sources: `[xtask/src/demo_pdf/mod.rs:1-88]`, `[xtask/src/demo_pdf/postprocess.rs:33-165]()`.

---

# Page: CI Pipelines & Lint Gates

# CI Pipelines & Lint Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [clippy.toml](clippy.toml)
- [crates/automation/Cargo.toml](crates/automation/Cargo.toml)
- [crates/xfdf/src/lib.rs](crates/xfdf/src/lib.rs)
- [crates/xfdf/src/tests.rs](crates/xfdf/src/tests.rs)
- [deny.toml](deny.toml)

</details>



## Purpose & Scope
This page details the continuous integration (CI) workflows, policy configurations (`clippy.toml`, `deny.toml`), packaging lint rules, and repository metadata governance (`.gitattributes`) governing the `pdfcraft` codebase. These gates enforce strict code quality, vulnerability scanning, license compliance, layering invariants, and cross-platform compilation reliability.

---

## 1. GitHub Actions Workflows & Execution Flow

The primary continuous integration pipeline is defined in `.github/workflows/ci.yml`. It runs automatically on pushes to `main`, pull requests, manual dispatches, and nightly schedules [`.github/workflows/ci.yml:3-10`].

The workflow concurrency group cancels in-progress builds for the same ref to conserve compute resources [`.github/workflows/ci.yml:15-18`]. The pipeline coordinates four core jobs: `test`, `wasm`, `deny`, and `fuzz`.

### CI Pipeline Architecture

```mermaid
graph TD
  subgraph NaturalLanguageSpace["CI Pipeline Workflows"]
    Workflow["GitHub Actions CI Pipeline"] --> JobTest["Test Matrix Job"]
    Workflow --> JobWasm["WASM Check Job"]
    Workflow --> JobDeny["Dependency Audit Job"]
    Workflow --> JobFuzz["Fuzzing Scheduled Job"]
  end

  subgraph CodeEntitySpace["Code & Configuration Files"]
    JobTest --> CIYmlTest["ci.yml:20"]
    JobWasm --> CIYmlWasm["ci.yml:83"]
    JobDeny --> CIYmlDeny["ci.yml:97"]
    JobFuzz --> CIYmlFuzz["ci.yml:106"]
    
    CIYmlTest --> StepClippy["cargo clippy (.github/workflows/ci.yml:58)"]
    CIYmlTest --> StepLayers["cargo xtask layers (.github/workflows/ci.yml:72)"]
    CIYmlTest --> StepAssets["cargo xtask assets (.github/workflows/ci.yml:75)"]
    CIYmlWasm --> StepWasm["cargo xtask wasm (.github/workflows/ci.yml:95)"]
    CIYmlDeny --> StepDeny["cargo-deny-action (.github/workflows/ci.yml:102)"]
  end
```
Sources: `.github/workflows/ci.yml:1-127`

### Test Job Matrix & Steps
The `test` job runs across a matrix of operating systems: `ubuntu-latest`, `macos-latest`, and `windows-latest` [`.github/workflows/ci.yml:20-26`]. 
* **Linux Environment**: Installs system dependencies required for `egui`, `winit`, and `rfd` (`libxkbcommon-dev`, `libwayland-dev`, `libx11-dev`, `libxrandr-dev`, `libxi-dev`, `libgl1-mesa-dev`, and `libgtk-3-dev`) [`.github/workflows/ci.yml:40-46`].
* **Optional Asset Checkout**: On Linux, checks out the `storytold/craft-fonts` repository into `craft-fonts` to run Japanese font layout and rendering tests [`.github/workflows/ci.yml:32-39`, `65-70`].
* **Code Formatting & Linting**: Executes `cargo fmt --all -- --check` [`.github/workflows/ci.yml:54-56`] and `cargo clippy --workspace --all-targets -- -D warnings` [`.github/workflows/ci.yml:58-59`].
* **Workspace Testing**: Runs `cargo test --workspace`, with `CRAFT_FONTS_DIR` and `CRAFT_FONTS_REQUIRED="1"` set on Linux [`.github/workflows/ci.yml:61-70`].
* **Custom Xtask Gates**: Executes `cargo xtask layers` to verify crate dependency layering [`.github/workflows/ci.yml:72-74`] and `cargo xtask assets` to validate licenses and asset attributions [`.github/workflows/ci.yml:75-77`].
* **Feature Flags**: Verifies that `pdfcraft-cli` builds successfully without the default MCP server feature (`cargo check -p pdfcraft-cli --no-default-features`) [`.github/workflows/ci.yml:79-82`].

### Additional Jobs
* **wasm**: Checks library compilation for the `wasm32-unknown-unknown` target via `cargo xtask wasm` [`.github/workflows/ci.yml:83-96`].
* **deny**: Runs Embark Studios' `cargo-deny-action` to check licenses, sources, and advisory databases [`.github/workflows/ci.yml:97-105`].
* **fuzz**: Triggered on schedules or manual dispatches, fetches the `pdf.js` corpus and runs `cargo xtask fuzz` for 15 minutes, uploading artifacts on completion [`.github/workflows/ci.yml:106-127`].

Sources: `.github/workflows/ci.yml:1-127`

---

## 2. Linter Policies & Workspace Configurations

Static analysis and dependency compliance are controlled via workspace-level configuration files (`clippy.toml` and `deny.toml`).

### Clippy Configuration (`clippy.toml`)
To maintain strict safety standards across production code while allowing ergonomic testing patterns, `clippy.toml` explicitly enables unwrap, expect, panic, and indexing in test targets:

```toml
allow-unwrap-in-tests = true
allow-expect-in-tests = true
allow-panic-in-tests = true
allow-indexing-slicing-in-tests = true
```
Sources: `clippy.toml:1-5`

Production code enforces strict linting via crate-level attributes (e.g., `#![deny(clippy::unwrap_used, clippy::expect_used, clippy::panic, clippy::unimplemented, clippy::todo, clippy::unreachable)]`) as seen in crates like `pdfcraft-xfdf` [crates/xfdf/src/lib.rs:12].

### Dependency & License Policy (`deny.toml`)
The `cargo-deny` configuration enforces strict dependency governance:
* **Graph Settings**: Evaluates all workspace features (`all-features = true`) [deny.toml:5-6].
* **License Allowlist**: Permits only permissive open-source licenses with a confidence threshold of 0.9 (`MIT`, `MIT-0`, `Apache-2.0`, `Apache-2.0 WITH LLVM-exception`, `BSD-2-Clause`, `BSD-3-Clause`, `ISC`, `Zlib`, `Unicode-3.0`, `BSL-1.0`, `CC0-1.0`) [deny.toml:8-23]. Copyleft licenses (GPL, AGPL, LGPL) are prohibited.
* **Bans & Sources**: Disallows wildcard dependencies and unknown registries/gits [deny.toml:27-34].
* **Advisory Exceptions**: Ignores specific advisories with documented architectural justifications (e.g., `RUSTSEC-2023-0071` for the `rsa` crate, which is restricted to signature verification or native aws-lc-rs paths under ADR-0009) [deny.toml:36-44].
* **Font License Exceptions**: Grants exceptions for `epaint_default_fonts` (`OFL-1.1`, `Ubuntu-font-1.0`) [deny.toml:46-50].

### Policy Enforcement Architecture

```mermaid
graph TD
  subgraph NaturalLanguageSpace["Policy Governance"]
    LintPolicies["Lint & Policy Enforcement"] --> ClippyConfig["Clippy Rules"]
    LintPolicies --> DenyConfig["Cargo-Deny Policies"]
  end

  subgraph CodeEntitySpace["Configuration Files & Code"]
    ClippyConfig --> ClippyToml["clippy.toml (clippy.toml:1)"]
    ClippyToml --> TestAllow["Allow Unwraps in Tests (clippy.toml:1)"]
    
    DenyConfig --> DenyToml["deny.toml (deny.toml:1)"]
    DenyToml --> LicAllow["Permissive Licenses (deny.toml:10)"]
    DenyToml --> AdvIgnore["Advisory Exceptions (deny.toml:38)"]
  end
```
Sources: `clippy.toml:1-5`, `deny.toml:1-50`

---

## 3. Binary Invariant Governance & Git Attributes

To guarantee deterministic builds across operating systems (especially Windows checkouts where `core.autocrlf` can corrupt line endings), repository binary integrity is enforced via `.gitattributes`.

```gitattributes
# Every checkout is byte-identical to the repository: no line-ending conversion, ever.
* -text

# Not text at all: no textual diffs or merges either.
*.pdf binary
*.p12 binary
*.pfb binary
*.ttf binary
*.icc binary
*.icns binary
*.ico binary
*.png binary
*.brotli binary
```

By enforcing `* -text` globally, signed PDFs, certificate files (`.p12`), font binaries (`.pfb`, `.ttf`), and asset files maintain byte-identical hashes required by `cargo xtask assets` and cryptographic signature verifications [`.gitattributes:1-16`].

Sources: `.gitattributes:1-16`

---

## 4. Custom Xtask Lints & Workspace Validation Gates

Beyond standard Cargo lints, `pdfcraft` integrates specialized validation gates into `cargo xtask`:
* **Layering Gates**: Checked via `cargo xtask layers` [`.github/workflows/ci.yml:72`], ensuring that lower-level core crates (COS, filters, crypto) never depend on higher-level feature or UI crates.
* **Asset Governance**: Checked via `cargo xtask assets` [`.github/workflows/ci.yml:75`], verifying that asset attribution records in `ATTRIBUTION.toml` match file checksums.
* **WASM Compatibility**: Checked via `cargo xtask wasm` [`.github/workflows/ci.yml:95`], ensuring library crates compile cleanly for `wasm32-unknown-unknown`.

Sources: `.github/workflows/ci.yml:72-96`

---

# Page: Packaging & Releases

# Packaging & Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [.gitignore](.gitignore)
- [docs/releasing.md](docs/releasing.md)
- [packaging/.shellcheckrc](packaging/.shellcheckrc)
- [packaging/env.sh](packaging/env.sh)
- [packaging/freebsd/package.sh](packaging/freebsd/package.sh)
- [packaging/linux/nfpm.yaml](packaging/linux/nfpm.yaml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/linux/postinst.sh](packaging/linux/postinst.sh)
- [packaging/macos/Info.plist.in](packaging/macos/Info.plist.in)
- [packaging/macos/package.sh](packaging/macos/package.sh)
- [packaging/web/README.md](packaging/web/README.md)
- [packaging/windows/installer-ui.wxs](packaging/windows/installer-ui.wxs)
- [packaging/windows/package.ps1](packaging/windows/package.ps1)
- [packaging/windows/pdfcraft.wxs](packaging/windows/pdfcraft.wxs)
- [packaging/windows/test-msi.ps1](packaging/windows/test-msi.ps1)

</details>



## Purpose and Scope
This page details the multi-platform packaging, release coordination, code signing, notarization, and static validation pipelines for PdfCraft. The system builds production artifacts for Windows (MSI and portable zip across x64, x86, and ARM64), macOS (universal binary bundles, signed and notarized DMGs), Linux (`.deb`, `.rpm`, AppImage, and Flatpak via `nfpm`), FreeBSD (`.tar.gz`), and Web (WASM static site). All release processes are orchestrated through GitHub Actions workflows driven by version bumps and push triggers on the `release` branch.

Sources: [docs/releasing.md:1-51](), [.github/workflows/release.yml:1-12]()

---

## 1. Release Workflow & Coordination

Releasing PdfCraft is managed via the `release` Git branch and `.github/workflows/release.yml` [docs/releasing.md:3-6](). Version identification is centralized at `[workspace.package] version` in the root `Cargo.toml` and read by `packaging/env.sh` [packaging/env.sh:15-28](). 

The release pipeline executes the following stages:
1. **Version Resolution**: The `version` job parses the workspace version, validates semantic versioning rules, records the UTC build date, and sets the commit SHA (`PDFCRAFT_BUILD_SHA`) [.github/workflows/release.yml:35-61]().
2. **Matrix Build Jobs**: Parallel jobs (`macos`, `windows`, `linux`) check out the pinned `craft-fonts` dependency repository to embed Japanese fonts into the binaries, compile the workspace under the `release` profile, sign binaries/installers where secrets are available, and upload artifacts [.github/workflows/release.yml:63-176]().
3. **Draft Release Creation**: Upon successful completion, a draft GitHub Release named `PdfCraft v<version>` is generated or updated with all compiled artifacts and a `SHA256SUMS.txt` manifest [docs/releasing.md:3-6]().

```mermaid
graph TD
    subgraph "CI & Release Coordination"
      A["GitPushToRelease"/.github/workflows/release.yml] --> B["JobVersionResolve"/.github/workflows/release.yml]
      B --> C["JobMacOS"/.github/workflows/release.yml]
      B --> D["JobWindows"/.github/workflows/release.yml]
      B --> E["JobLinux"/.github/workflows/release.yml]
    end
    subgraph "Artifact Assembly Scripts"
      C --> F["ScriptMacOSPackage"/packaging/macos/package.sh]
      D --> G["ScriptWindowsPackage"/packaging/windows/package.ps1]
      E --> H["ScriptLinuxPackage"/packaging/linux/package.sh]
    end
    F --> I["Artifacts"/'dist/release/*']
    G --> I
    H --> I

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
*Figure 1: Release Pipeline Execution Flow mapping orchestration triggers to target packaging scripts.*

Sources: [.github/workflows/release.yml:1-176](), [docs/releasing.md:1-38](), [packaging/env.sh:1-41]()

---

## 2. Windows Packaging (MSI & Portable)

Windows releases produce per-machine `.msi` installers and `-portable.zip` archives for `x64`, `x86`, and `arm64` architectures [docs/releasing.md:44-46](). Packaging is executed by `packaging/windows/package.ps1` [packaging/windows/package.ps1:1-25]().

### Compilation & PE Validation
Binaries are compiled with static C runtime linkage (`-C target-feature=+crt-static`) to eliminate dependency on the Visual C++ Redistributable [packaging/windows/package.ps1:59-62](). Prior to packaging, Portable Executable (PE) headers are inspected via `Get-PeHeader` to ensure target machine architecture matching (e.g., `0x8664` for x64, `0xAA64` for ARM64) and correct subsystem assignment: `pdfcraft.exe` must use the Windows GUI subsystem (`2`, preventing a console flash) and `pdfcraft-cli.exe` must use the console subsystem (`3`) [packaging/windows/package.ps1:70-85]().

### WiX v5 Installer Architecture
The installer is defined in WiX v5 (`packaging/windows/pdfcraft.wxs`) and `packaging/windows/installer-ui.wxs` [packaging/windows/pdfcraft.wxs:1-12](). It installs into `Program Files\PdfCraft` per-machine with major upgrades configured for same-version replacement [packaging/windows/pdfcraft.wxs:18-25]().

```mermaid
graph TD
    subgraph "Windows Packaging Flow"
      A["ScriptPackageWindows"/packaging/windows/package.ps1] --> B["CargoBuild"/pdfcraft & pdfcraft-cli]
      B --> C["VerifyPEHeaders"/Get-PeHeader]
      C --> D["WixBuild"/packaging/windows/pdfcraft.wxs]
      D --> E["TestMsiDatabase"/packaging/windows/test-msi.ps1]
      E --> F["SignMsi"/packaging/windows/sign.ps1]
    end
    subgraph "Registry & File Associations"
      D --> G["AppPathsRegistry"/Software/Microsoft/Windows/CurrentVersion/AppPaths]
      D --> H["ProgIDRegistry"/Software/Classes/PdfCraft.Document]
      D --> I["FileAssociations"/Software/PdfCraft/Capabilities]
    end

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
*Figure 2: Windows MSI compilation, validation, and registry association architecture.*

### File Associations & Integration
To register PdfCraft as a PDF handler without forcibly hijacking existing defaults, the MSI creates a custom ProgID (`PdfCraft.Document`), configures `OpenWithProgids` for `.pdf`, registers `Applications\pdfcraft.exe` under `App Paths`, and publishes capabilities under `RegisteredApplications` [packaging/windows/pdfcraft.wxs:57-76](). Shortcuts are implemented as plain links to `pdfcraft.exe` rather than advertised MSI shortcuts to ensure compatibility with Windows file handler invocation [packaging/windows/pdfcraft.wxs:79-95]().

Sources: [packaging/windows/package.ps1:1-131](), [packaging/windows/pdfcraft.wxs:1-102](), [packaging/windows/installer-ui.wxs:1-103](), [.github/workflows/windows-arm64.yml:1-132]()

---

## 3. macOS Bundle & Universal Binaries

macOS distribution uses `packaging/macos/package.sh` to construct `PdfCraft.app` from `packaging/macos/Info.plist.in` [docs/releasing.md:67-71]().

### Bundle Structure and Ingestion
* **Universal Binary**: Compiles both `aarch64-apple-darwin` and `x86_64-apple-darwin` targets and binds them using `lipo` [docs/releasing.md:67]().
* **Document Types**: Declares `.pdf` support under `CFBundleDocumentTypes` with `LSHandlerRank` set to `Alternate`, offering PdfCraft under "Open With" without overriding the system default viewer [packaging/macos/Info.plist.in:48-69](). File opening events are received by `apps/pdfcraft/src/apple_events.rs` [packaging/macos/Info.plist.in:52]().
* **Metadata**: Injects `PdfCraftVersion`, `PdfCraftBuildCommit` (`@BUILD_SHA@`), and minimum deployment target `11.0` (Big Sur) into `Info.plist` [packaging/macos/Info.plist.in:27-38]().

### Signing and Notarization
The signing workflow imports certificates into a temporary keychain, applies the hardened runtime with secure timestamps to executables and the `.app` bundle, packages the bundle into a drag-to-Applications DMG, submits the archive via `xcrun notarytool submit --wait`, staples the ticket, and validates results using `codesign`, `stapler`, and `spctl` [docs/releasing.md:73-78]().

Sources: [packaging/macos/Info.plist.in:1-72](), [docs/releasing.md:65-86]()

---

## 4. Linux Packaging & Flatpak

Linux distribution relies on `nfpm` for `.deb` and `.rpm` packaging, alongside AppImage and generic `.tar.gz` archives [docs/releasing.md:47-48]().

### nfpm Configuration
`packaging/linux/nfpm.yaml` defines metadata, maintainer info, and architecture mappings [packaging/linux/nfpm.yaml:1-23](). 
* **Dynamic Dependencies**: Because binaries link only `libc` (`glibc >= 2.35`) and `libgcc_s` directly, windowing libraries (`libxkbcommon0`) and graphics runtimes (`libvulkan1`, `libegl1`, `mesa-vulkan-drivers`) are declared as explicit `depends` or `recommends` rather than ELF `NEEDED` dependencies [packaging/linux/nfpm.yaml:24-54]().
* **Staging**: Binaries and desktop files (`ai.storyteller.pdfcraft.desktop`, AppStream metadata `ai.storyteller.pdfcraft.metainfo.xml`) are staged into `/usr/bin` and `/usr/share/` [packaging/linux/nfpm.yaml:56-65]().

Sources: [packaging/linux/nfpm.yaml:1-69]()

---

## 5. FreeBSD & Web Packaging

### FreeBSD Integration
FreeBSD builds are verified inside a virtual machine managed by `vmactions/freebsd-vm` on GitHub-hosted Linux runners [.github/workflows/freebsd.yml:1-32](). The build workflow installs dependencies via `pkg` (including GTK, X11, Wayland, and Vulkan loaders), compiles the workspace, executes the test suite, and runs `packaging/freebsd/package.sh` to package binaries and desktop integrations into a `.tar.gz` archive [.github/workflows/freebsd.yml:40-52]().

### Web Packaging (WASM)
The web target (`pdfcraft-web-<version>.zip`) provides a client-side static site containing `index.html`, `wasm-bindgen` glue JS, and the compiled `.wasm` binary [packaging/web/README.md:1-10]().
* **Server Requirements**: Requires correct MIME type configuration (`application/wasm` for `.wasm`, `text/javascript` for `.js`), Brotli/Gzip compression, and immutable cache headers for hashed assets [packaging/web/README.md:22-31]().
* **Renderer Fallback**: Uses `wgpu`, defaulting to WebGPU and falling back to WebGL2 or CPU rendering paths controlled via URL query flags (`?webgl`, `?cpu`) [packaging/web/README.md:78-86]().

Sources: [.github/workflows/freebsd.yml:1-52](), [packaging/web/README.md:1-89]()

---

## 6. Packaging Validation & Lint Gates

Static checks for release pipelines are enforced by `.github/workflows/packaging-lint.yml` to catch configuration drift before execution [.github/workflows/packaging-lint.yml:1-3]().

The lint suite validates:
* **Workflow Syntax**: Uses `actionlint` to check GitHub Actions YAML definitions [.github/workflows/packaging-lint.yml:31-35]().
* **Shell Scripts**: Executes `shellcheck` across all packaging shell scripts [.github/workflows/packaging-lint.yml:36-37]().
* **PowerShell Parsing**: Parses Windows PowerShell packaging scripts using the .NET `System.Management.Automation.Language.Parser` [.github/workflows/packaging-lint.yml:38-46]().
* **XML & Metadata Integrity**: Validates WiX manifests (`.wxs`), property lists (`.plist`), and AppStream metadata (`.xml`) using `xmllint` and `appstreamcli` [,.github/workflows/packaging-lint.yml:47-56]().
* **Icon ID Requirements**: Ensures Windows Installer icon IDs terminate in `.ico` or `.exe` to prevent blank shortcut icons [.github/workflows/packaging-lint.yml:50-53]().

Sources: [.github/workflows/packaging-lint.yml:1-57]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/tools.rs](crates/automation/src/tools.rs)
- [crates/automation/tests/automation.rs](crates/automation/tests/automation.rs)
- [crates/sign/tests/data/ec-legacy.p12](crates/sign/tests/data/ec-legacy.p12)
- [crates/ui-egui/tests/commands.rs](crates/ui-egui/tests/commands.rs)
- [crates/ui-egui/tests/perf.rs](crates/ui-egui/tests/perf.rs)

</details>



### Purpose and Scope

This page defines the testing methodology, harness configurations, and validation suites across the `pdfcraft` workspace. PdfCraft employs a multi-layered testing strategy designed to guarantee strict adherence to PDF specifications, regression-free GUI behavior under `egui`, robust headless automation via the Model Context Protocol (MCP) and CLI, cryptographic validity of digital signatures, and strict per-frame rendering performance budgets.

Sources: `crates/automation/tests/automation.rs:1-148()`, `crates/ui-egui/tests/commands.rs:1-165()`, `crates/ui-egui/tests/perf.rs:1-139()`

---

## 1. In-Crate Unit Tests & Fixtures

Each workspace crate houses localized unit tests verifying its internal data structures, parsers, and codecs. To avoid external filesystem dependencies during test execution, crates utilize programmatic PDF generators (`fixture()`) that build compliant low-level PDF byte streams on the fly.

For example, integration and automation test suites construct synthetic multi-page documents via `fixture(n)` [crates/automation/tests/automation.rs:11-36()]:

```rust
fn fixture(n: usize) -> Vec<u8> {
    let mut objs: Vec<Vec<u8>> = vec![b"<< /Type /Catalog /Pages 2 0 R >>".to_vec()];
    let kids: Vec<String> = (0..n).map(|i| format!("{} 0 R", 4 + 2 * i)).collect();
    objs.push(format!("<< /Type /Pages /Kids [{}] /Count {n} /MediaBox [0 0 200 300] >>", kids.join(" ")).into_bytes());
    // ...
}
```

These programmatic fixtures allow testing of page extraction, text search, incremental saves, and structural mutation without shipping binary assets inside the repository.

Sources: `crates/automation/tests/automation.rs:11-36()`, `crates/ui-egui/tests/commands.rs:10-33()`

---

## 2. GUI UI-Egui Kittest Suites

The desktop frontend (`pdfcraft-ui-egui`) is tested headlessly using the `egui_kittest` crate. This framework instantiates an `egui::Context` and `PdfCraftApp` inside a virtual harness, allowing tests to simulate mouse clicks, keyboard shortcuts, menu navigation, and command palette queries without an active OS window server.

### Command Registry Validation

The command test suite (`crates/ui-egui/tests/commands.rs`) validates that every entry in `COMMANDS` is fully implemented, correctly disabled when prerequisites are missing, and accessible via keyboard shortcuts or the command palette.

```mermaid
graph TD
    subgraph "Test Suite Execution Space"
        A[commands::every_registered_command_is_implemented] --> B[PdfCraftApp::new]
        B --> C[PdfCraftApp::open_bytes]
        C --> D[PdfCraftApp::execute]
    end
    subgraph "Engine & UI Code Entities"
        E[pdfcraft_engine::commands::COMMANDS] -->|Specifies ID/Needs| D
        F[pdfcraft_ui_egui::PdfCraftApp] -->|Dispatches Action| D
        G[egui_kittest::Harness] -->|Drives Window Steps| B
    end
    D -->|Asserts Success| H[Result: Implemented]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Control flow bridging the `commands.rs` test harness to `PdfCraftApp` and the `COMMANDS` registry.*

Sources: `crates/ui-egui/tests/commands.rs:1-165()`

| Test Function | Target Code Entities | Purpose |
| :--- | :--- | :--- |
| `every_registered_command_is_implemented` | `pdfcraft_engine::commands::COMMANDS`, `PdfCraftApp::execute` [crates/ui-egui/tests/commands.rs:65-131()] | Asserts that every command spec has a functional executor implementation and doesn't panic. |
| `disabled_commands_explain_themselves` | `PdfCraftApp::toast`, `PdfCraftApp::execute` [crates/ui-egui/tests/commands.rs:134-142()] | Verifies that unexecutable actions generate explanatory UI toasts (e.g. "Open a document first"). |
| `shortcuts_run_registered_commands` | `egui_kittest::Harness`, `Dialog::Properties` [crates/ui-egui/tests/commands.rs:145-160()] | Simulates shortcut modifier combinations (e.g. `Cmd+D`) to open native dialogs or palettes. |

Sources: `crates/ui-egui/tests/commands.rs:65-160()`

---

## 3. Automation & Integration Tests

Headless automation, tool specifications, and MCP server endpoints are integration-tested in `crates/automation/tests/automation.rs`. These tests spin up an `Automation` runner initialized with a temporary working directory and a fixed system clock (`Automation::new().with_root(dir).with_clock(...)`) [crates/automation/tests/automation.rs:48-50()].

```mermaid
graph TD
    subgraph "Test Runner Space"
        A[crates/automation/tests/automation.rs] -->|Calls tool| B[Automation::call]
    end
    subgraph "Automation & Tool Entities"
        B -->|Dispatches| C[pdfcraft_automation::Automation]
        C -->|Looks up schema| D[pdfcraft_automation::tools::tools]
        D -->|Returns| E[ToolDef]
        C -->|Executes command| F[pdfcraft_engine::commands]
    end
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Data flow between the automation test harness, `Automation` dispatcher, and `ToolDef` schema definitions.*

### Tool Schema & Metadata Assertions

`tool_table_is_well_formed()` verifies that all registered tools adhere strictly to MCP naming constraints (`[a-z_]`), define valid JSON Schema 2020-12 input objects, and maintain mutually exclusive flags for `read_only` and `destructive` operations [crates/automation/tests/automation.rs:67-83()].

Sources: `crates/automation/tests/automation.rs:1-148()`, `crates/automation/src/tools.rs:1-104()`

---

## 4. Signature Testing & Cryptographic Test Data

Digital signature verification and cryptographic workflows (`pdfcraft-sign`) are tested against known-valid and known-invalid test vectors. 

- **Test Artifacts**: PKCS#12 containers such as `crates/sign/tests/data/ec-legacy.p12` provide legacy elliptic curve and RSA signing identities [crates/sign/tests/data/ec-legacy.p12:1-10()].
- **Validation Scope**: Tests assert successful chain verification, timestamp token extraction, and detection of signature tampering (incremental updates that invalidate previous byte-range integrity checks).

Sources: `crates/sign/tests/data/ec-legacy.p12:1-10()`

---

## 5. Fuzz Corpora & Security Testing

To prevent buffer overruns and malformed input crashes in the core stack, PdfCraft maintains fuzz targets across parsers and filter decoders:

- **`pdfcraft-cos` Parser Fuzzing**: Feeds arbitrary byte streams into the tolerant COS object parser to ensure unexpected tokens or recursive dictionary structures return clean `Result::Err` values rather than panicking.
- **`pdfcraft-filters` Fuzzing**: Exercises Flate, LZW, ASCIIHex, ASCII85, and RunLength stream filters with mutated payloads to verify bounds safety and prevent integer overflows.

Sources: `crates/automation/tests/automation.rs:1-36()`

---

## 6. Performance & Frame-Budget Tests

UI rendering latency is governed by automated performance suites in `crates/ui-egui/tests/perf.rs`. These tests ensure that UI interactions on large documents (e.g., 500 pages) maintain high responsiveness.

### Frame-Time Budgeting

- **Threshold**: The UI event-loop frame budget is constrained to `BUDGET` (40 ms per frame in debug/CI configurations, translating to well below 16.6 ms in release mode) [crates/ui-egui/tests/perf.rs:36()].
- **Environment Check**: `overloaded()` inspects system load averages (`/proc/loadavg` or `sysctl vm.loadavg`) to skip performance assertions if the host machine is overcommitted, avoiding false-positive CI regressions [crates/ui-egui/tests/perf.rs:10-29()].
- **Measurement Loop**: `best_average()` executes timed rounds, isolating the minimum average frame duration across multiple iterations to discount OS scheduling jitter [crates/ui-egui/tests/perf.rs:41-59()].

```rust
#[test]
fn scrolling_a_500_page_document_stays_within_the_frame_budget() {
    if overloaded() { return; }
    let _turn = SERIAL.lock().unwrap_or_else(std::sync::PoisonError::into_inner);
    let bytes = big(500);
    // ...
    let avg = best_average("scroll", 200, |f| {
        h.state_mut().views[0].goto = Some(((f * 5) / 2 % 500, 0.3));
        h.step();
    });
    assert!(avg < BUDGET, "average frame {avg:?}");
}
```

Sources: `crates/ui-egui/tests/perf.rs:1-139()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/automation/src/tools.rs](crates/automation/src/tools.rs)
- [crates/automation/tests/automation.rs](crates/automation/tests/automation.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/fonts/README.md](crates/fonts/README.md)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [parity/acrobat-features.toml](parity/acrobat-features.toml)

</details>



This page defines technical, architectural, and PDF-specific terms used throughout the PdfCraft codebase, linking each term to its implementation code pointers, data structures, and functional roles across the workspace crates.

---

## 1. Core PDF and Object Model Terms

### COS (Carousel Object System / Container Object Structure)
The foundational PDF object model implemented in `pdfcraft-cos`. It models the raw syntax trees and object graph of a PDF document (booleans, numbers, strings, names, arrays, dictionaries, streams, and indirect objects).
- Code pointers: `crates/cos/src/document.rs:1-50` [crates/cos/src/document.rs:1-50]()

### xref (Cross-Reference Table / Stream)
The indexing mechanism in a PDF file that maps indirect object numbers to their exact byte offsets within the file or within compressed object streams. PdfCraft includes tolerant parsers to reconstruct damaged xref tables and handle hybrid xref entries (`/XRefStm`).
- Code pointers: `parity/acrobat-features.toml:65-87` [parity/acrobat-features.toml:65-87](), `crates/cos/src/document.rs:51-100` [crates/cos/src/document.rs:51-100]()

### Incremental Save
A modification strategy where changes to a PDF document are appended to the end of the existing file as a new revision, accompanied by a new cross-reference section and trailer pointing to the `/Prev` revision. This preserves the original file bytes and keeps cryptographic signatures valid.
- Code pointers: `crates/engine/src/tests.rs:105-126` [crates/engine/src/tests.rs:105-126](), `crates/cos/tests/writer.rs:1-30` [crates/cos/tests/writer.rs:1-30]()

### Sources: Core PDF & COS
- `parity/acrobat-features.toml:65-87` [parity/acrobat-features.toml:65-87]()
- `crates/cos/src/document.rs:1-100` [crates/cos/src/document.rs:1-100]()
- `crates/engine/src/tests.rs:105-126` [crates/engine/src/tests.rs:105-126]()

---

## 2. Engine and Architecture Terms

### Scope
An internal enumeration in the engine façade that dictates how aggressively view data and caches must be invalidated and rebuilt following an edit operation (`Scope::Full`, `Scope::Comments`, `Scope::Form`).
- Code pointers: `crates/engine/src/lib.rs:125-133` [crates/engine/src/lib.rs:125-133]()

### DocView
The UI canvas state holder in `pdfcraft-ui-egui` responsible for managing page layouts, zoom levels, pan offsets, selection ranges, find bars, render scheduling, and tool interactions for a specific open document.
- Code pointers: `crates/ui-egui/src/canvas.rs:85-162` [crates/ui-egui/src/canvas.rs:85-162]()

### QuickTool
The enumeration representing tools available on the vertical floating quick-action bar within the application shell (e.g., select, hand, comment, crop, fill, redact, stamp, link, sign area).
- Code pointers: `crates/ui-egui/src/lib.rs:133-164` [crates/ui-egui/src/lib.rs:133-164]()

### MarkKind
An engine-level classification enum representing page mark operations such as headers, footers, watermarks, and backgrounds.
- Code pointers: `crates/ui-egui/src/lib.rs:178-179` [crates/ui-egui/src/lib.rs:178-179](), `crates/engine/src/lib.rs:32-33` [crates/engine/src/lib.rs:32-33]()

```mermaid
graph TD
    A["Session"] --> B["DocId"]
    B --> C["Scope"]
    C -->|"Scope::Full"| D["Reinspect Whole Document"]
    C -->|"Scope::Comments"| E["Reread Comment List"]
    C -->|"Scope::Form"| F["Reread Form Fields"]
    G["DocView"] --> H["PageLayout"]
    G --> I["QuickTool"]
    
    subclass A,B,C,D,E,F EngineSpace;
    subclass G,H,I UiSpace;
```
*Figure 1: Bridge from Engine Session state (`Session`, `DocId`, `Scope`) to UI Canvas (`DocView`, `QuickTool`).*

### Sources: Engine & Architecture
- `crates/engine/src/lib.rs:30-133` [crates/engine/src/lib.rs:30-133]()
- `crates/ui-egui/src/lib.rs:133-179` [crates/ui-egui/src/lib.rs:133-179]()
- `crates/ui-egui/src/canvas.rs:85-162` [crates/ui-egui/src/canvas.rs:85-162]()

---

## 3. Interchange, Standards, and Security Terms

### XFDF (XML Forms Data Format)
An XML-based representation of PDF form data and annotations used for data interchange, import/export, and spreadsheet merging.
- Code pointers: `crates/engine/src/lib.rs:91-98` [crates/engine/src/lib.rs:91-98]()

### PAdES (PDF Advanced Electronic Signatures)
A standard set of extensions to digital signatures in PDF documents (ETSI TS 102 778) supported by `pdfcraft-sign` for long-term validation and cryptographic signing compliance.
- Code pointers: `crates/engine/src/lib.rs:89-90` [crates/engine/src/lib.rs:89-90]()

### Preflight (pdfa)
Document validation and compliance checking against archival standards (such as PDF/A) and structural constraints handled by `pdfcraft-preflight` and exposed via engine services.
- Code pointers: `crates/engine/src/lib.rs:84-85` [crates/engine/src/lib.rs:84-85]()

### Sources: Interchange, Standards & Security
- `crates/engine/src/lib.rs:84-98` [crates/engine/src/lib.rs:84-98]()

---

## 4. Automation, Testing, and Dependency Terms

### AccessKit Control Channel
The UI automation and control plugin system (`pdfcraft_ui_egui::control`) that exposes a JSON-RPC loopback server and AccessKit widget tree interface for headless testing, script execution (`pdfcraft-cli run`), and programmatic UI integration via `egui_kittest`.
- Code pointers: `CLAUDE.md:43-43` [CLAUDE.md:43-43](), `crates/ui-egui/src/lib.rs:20-20` [crates/ui-egui/src/lib.rs:20-20]()

### hayro
A vendored PDF syntax interpretation and rendering library dependency used within the rendering pipeline before full native display list device cutover.
- Code pointers: `CLAUDE.md:46-47` [CLAUDE.md:46-47]()

### craft-fonts
An external, optional build input repository (`storytold/craft-fonts`) supplying font binaries (such as Shippori Mincho and BIZ UDPGothic) via the `CRAFT_FONTS_DIR` environment variable for UI fallbacks and Type 3 font generation.
- Code pointers: `CLAUDE.md:16-16` [CLAUDE.md:16-16](), `crates/fonts/README.md:14-23` [crates/fonts/README.md:14-23]()

### Parity Tiers
Classification markers (`P0`, `P1`, `P2`, `P3`) defined in `parity/acrobat-features.toml` to prioritize feature implementation tracking against Adobe Acrobat Pro capability sets.
- Code pointers: `parity/acrobat-features.toml:6-10` [parity/acrobat-features.toml:6-10]()

```mermaid
graph TD
    A["parity/acrobat-features.toml"] -->|"Defines Tiers"| B["TierP0"]
    A -->|"Defines Tiers"| C["TierP1"]
    D["AutomationRunner"] -->|"Executes"| E["crates/automation/src/tools.rs"]
    E -->|"Drives"| F["pdfcraft_engine::Session"]
    F -->|"Renders via"| G["hayro"]
    H["crates/fonts/README.md"] -->|"Injects"| I["CRAFT_FONTS_DIR"]

    subclass A,B,C ParityConfig;
    subclass D,E,F AutomationEngineSpace;
    subclass G,H,I BuildAndVendorSpace;
```
*Figure 2: Mapping from Parity and Automation Configurations to Engine and Vendored Subsystems.*

### Sources: Automation, Testing & Dependencies
- `CLAUDE.md:16-47` [CLAUDE.md:16-47]()
- `parity/acrobat-features.toml:6-10` [parity/acrobat-features.toml:6-10]()
- `crates/ui-egui/src/lib.rs:20-20` [crates/ui-egui/src/lib.rs:20-20]()
- `crates/fonts/README.md:1-29` [crates/fonts/README.md:1-28]()