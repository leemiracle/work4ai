# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [apps/figcraft-web/index.html](apps/figcraft-web/index.html)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/live.rs](crates/engine/src/live.rs)
- [crates/format/Cargo.toml](crates/format/Cargo.toml)
- [crates/ui-egui/src/live.rs](crates/ui-egui/src/live.rs)
- [docs/collab-protocol.md](docs/collab-protocol.md)
- [docs/collaboration-parity.md](docs/collaboration-parity.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/server.md](docs/server.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)

</details>



FigCraft is a clean-room, open-source, pure-Rust reimplementation of the Figma design workflow, operating natively across macOS, Windows, Linux, FreeBSD, and modern web browsers via WebAssembly [`README.md:1-20`]. It provides end-to-end vector editing, auto layout, component variants, styles, variables, prototyping, and Dev Mode, while remaining fully drivable programmatically through a CLI, a local JSON control channel, and an MCP server [`ROADMAP.md:46-48`, `docs/mcp.md:1-6`]. 

The codebase is structured as a Cargo workspace containing core domain libraries (`crates/`), application shells (`apps/`), packaging scripts (`packaging/`), and task automation infrastructure (`xtask`) [`Cargo.toml:1-6`].

```mermaid
graph TD
    Root["Cargo Workspace Root [Cargo.toml:1-6]"] --> Crates["Core Crates [Cargo.toml:16-34]"]
    Root --> Apps["Applications [Cargo.toml:3]"]
    Root --> Xtask["Build Automation [xtask]"]

    Crates --> Engine["figcraft-engine [crates/engine/src/lib.rs:1-58]"]
    Crates --> Doc["figcraft-doc [Cargo.toml:19]"]
    Crates --> UI["figcraft-ui-egui [Cargo.toml:30]"]
    Crates --> Render["figcraft-render [Cargo.toml:23]"]

    Apps --> FigApp["apps/figcraft [Cargo.toml:3]"]
    Apps --> CLI["apps/figcraft-cli [docs/mcp.md:8]"]
    Apps --> Server["apps/figcraft-server [docs/server.md:1]"]

    Xtask --> TaskRun["xtask binary [Cargo.toml:3]"]
```
Sources: [`Cargo.toml:1-34]`, [`crates/engine/src/lib.rs:1-58]`, [`docs/mcp.md:8]`, [`docs/server.md:1`]()

## Workspace Layout & Architecture

The workspace isolates concerns cleanly across independent crates, ensuring that UI components, geometric calculations, file format interop, rendering pipelines, and collaboration logic remain modular. Every user action in the application—whether initiated from the `egui` frontend, the CLI, or an AI agent via Model Context Protocol—flows through the central engine command execution pipeline [`crates/engine/src/lib.rs:1-8`, `docs/mcp.md:1-6`].

```mermaid
graph TD
    Frontend["egui Frontend Shell [Cargo.toml:30]"] -->|Commands| Engine["Engine Core [crates/engine/src/lib.rs:3-5]"]
    CLI["CLI / MCP Server [docs/mcp.md:5]"] -->|Commands| Engine
    Network["Collab Net [crates/collab-net]"] -->|Remote Batches| Engine

    Engine -->|Mutates Document| DocModel["Document Model [Cargo.toml:19]"]
    DocModel --> LayoutEngine["Layout & Constraints [Cargo.toml:20]"]
    DocModel --> RenderPipeline["Raster Renderer [Cargo.toml:23]"]
```
Sources: [`crates/engine/src/lib.rs:1-58]`, [`docs/mcp.md:1-10]`, [`Cargo.toml:16-34`]()

The workspace layout consists of:
- **`crates/`**: Core domain libraries including geometry (`geom`), color management (`color`), scene graph (`doc`), layout calculation (`layout`), text shaping (`text`), boolean path operations (`pathops`), rendering (`render`), SVG/PDF export (`svg`, `pdf`), file format interop (`format`), tool handling (`tools`), real-time sync (`collab`, `collab-net`), the core editing engine (`engine`), the egui UI shell (`ui-egui`), MCP protocol support (`mcp`), and WebAssembly plugins (`plugin`) [`Cargo.toml:16-34`].
- **`apps/`**: Standalone runnable packages including the main desktop/web application (`apps/figcraft`), the headless CLI tool (`apps/figcraft-cli`), and the multi-tenant real-time collaboration server (`apps/figcraft-server`) [`Cargo.toml:3`, `docs/server.md:1-8`].
- **`packaging/`**: Platform-specific packaging scripts, MSI configurations, AppImage definitions, Flatpak manifests, and system service deployment examples [`docs/releasing.md:73-82`].
- **`xtask/`**: Cargo xtask runner handling version bumping, release checks, icon generation, and parity checklist validations [`docs/releasing.md:28-34`, `docs/target-app-parity.md:15-18`].

Sources: [`Cargo.toml:1-34]`, [`docs/server.md:1-8]`, [`docs/releasing.md:28-82`], [`docs/target-app-parity.md:15-18`]()

---

## Child Pages & Detailed Guides

For deeper technical specifications and subsystem documentation, consult the following child pages:

- **Workspace & Build Configuration (#1.1)** — Detailed documentation on Cargo workspace member configuration, strict workspace lint policies (forbidding `unsafe_code`, `unwrap_used`, `expect_used`, `panic`), release and web-release optimization profiles, `xtask` tooling, and repository workflow conventions defined in `AGENTS.md` [`Cargo.toml:81-118`, `docs/releasing.md:28-34`].
- **Roadmap & Parity Tracking (#1.2)** — Comprehensive breakdown of parity assessment documents (`target-app-parity.md`, `gaps.md`, `ui-parity.md`, `components-parity.md`, `parity-checklist.md`), driving feature implementation and alpha/beta release gates [`ROADMAP.md:1-50`, `docs/target-app-parity.md:1-13`].

Sources: [`Cargo.toml:81-118]`, [`ROADMAP.md:1-50]`, [`docs/target-app-parity.md:1-13`], [`docs/releasing.md:28-34`]()

---

# Page: Workspace & Build Configuration

# Workspace & Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/figcraft-web/index.html](apps/figcraft-web/index.html)
- [assets/app-icon/LICENSE.txt](assets/app-icon/LICENSE.txt)
- [assets/app-icon/figcraft-1024.png](assets/app-icon/figcraft-1024.png)
- [assets/app-icon/figcraft.svg](assets/app-icon/figcraft.svg)
- [assets/app-icon/hicolor/scalable/apps/ai.storyteller.figcraft.svg](assets/app-icon/hicolor/scalable/apps/ai.storyteller.figcraft.svg)
- [crates/format/Cargo.toml](crates/format/Cargo.toml)
- [docs/releasing.md](docs/releasing.md)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



### Purpose and Scope
This page details the Cargo workspace layout, build profiles, custom task automation (`xtask`), and repository conventions governing the FigCraft codebase. It outlines how source crates are organized under the workspace root, how compiler and linter policies enforce strict correctness and memory safety, how browser builds are tuned via the `web-release` profile, and how CI quality gates are executed through programmatic task runners.

Sources: [`Cargo.toml`](), [`xtask/src/main.rs`]()

---

## 1. Workspace Layout & Member Organization

The FigCraft codebase is structured as a Cargo workspace with resolver version `3` [Cargo.toml:1-2](). Workspace members include all core crates under `crates/*`, the application binaries under `apps/*`, and the project task runner under `xtask` [Cargo.toml:3](). The `plugins` directory is explicitly excluded from the primary workspace as it compiles independently for WebAssembly target specifications [Cargo.toml:4-5]().

```mermaid
graph TD
    subkey["Workspace Root: Cargo.toml"]
    sub1["crates/* (Geom, Doc, Engine, UI)"] --> ws["Cargo Workspace"]
    sub2["apps/* (figcraft, figcraft-cli, figcraft-web, server)"] --> ws
    sub3["xtask (xtask/src/main.rs)"] --> ws
    plugins["plugins (Excluded, Wasm32 SDK)"] -.->|Independent WS| ws

    classDef default stroke:#000,fill:#fff;
```
*Figure 1.1: Cargo workspace member hierarchy mapping physical directory structures to workspace membership.*

Sources: [`Cargo.toml`]()

The workspace defines a unified set of dependencies under `[workspace.dependencies]` [Cargo.toml:15-34](), ensuring consistent version pinning across all internal crates (`figcraft-geom`, `figcraft-doc`, `figcraft-engine`, `figcraft-ui-egui`, etc.). The project targets Rust edition `2024` with a minimum supported rust-version (MSRV) of `1.95` [Cargo.toml:8-12]().

Sources: [`Cargo.toml`]()

---

## 2. Lint Policy & Compiler Guardrails

To prevent undefined behavior, memory corruption, and runtime panics, FigCraft enforces strict compiler warnings and clippy lints at the workspace level [`Cargo.toml`](()). 

- **Unsafe Code Forbidden**: `unsafe_code = "forbid"` is set globally for all workspace members [`Cargo.toml:81-82`]().
- **Panic & Unwrap Denials**: Production code is prohibited from panicking or executing unchecked unwraps via clippy deny lints [`Cargo.toml:91-97`]():
  - `unwrap_used = "deny"` [`Cargo.toml:91`]()
  - `expect_used = "deny"` [`Cargo.toml:92`]()
  - `panic = "deny"` [`Cargo.toml:93`]()
  - `todo = "deny"` [`Cargo.toml:94`]()
  - `unimplemented = "deny"` [`Cargo.toml:95`]()
  - `unreachable = "deny"` [`Cargo.toml:96`]()

Sources: [`Cargo.toml`]()

---

## 3. Build Profiles & Web Optimization

FigCraft configures three primary build profiles in `Cargo.toml` to balance development speed, native performance, and browser bundle size limits:

1. **Development Profile (`[profile.dev]`)**: Sets `opt-level = 1` with dependencies optimized at `opt-level = 2` to maintain interactive framerates during local debugging [`Cargo.toml:98-102`]().
2. **Release Profile (`[profile.release]`)**: Configures `lto = "thin"` and `codegen-units = 4` for optimized native distribution builds [`Cargo.toml:104-107`]().
3. **Web Release Profile (`[profile.web-release]`)**: Tailored specifically for the browser Wasm target (`apps/figcraft-web/index.html`) to satisfy Cloudflare's 25 MiB file size limits [`Cargo.toml:108-118`]():
   - `opt-level = "s"` [Cargo.toml:113]()
   - `lto = "fat"` [Cargo.toml:114]()
   - `codegen-units = 1` [Cargo.toml:115]()
   - `strip = true` [Cargo.toml:117]()
   - `panic = "abort"` [Cargo.toml:118]()

```mermaid
graph TD
    subgraph BuildProfiles["Workspace Build Profiles"]
    Dev["profile.dev (opt-level: 1/2)"]
    Release["profile.release (lto: thin)"]
    WebRelease["profile.web-release (opt-level: s, lto: fat, strip: true)"]
    end

    Trunk["Trunk Build / apps/figcraft-web"] -->|Uses data-cargo-profile| WebRelease
    CLI["Native Binaries / figcraft-cli"] --> Release
    Local["Local Iteration"] --> Dev

    classDef default stroke:#000,fill:#fff;
```
*Figure 1.2: Build profile routing between native targets, development runs, and browser Wasm packaging.*

Sources: [`Cargo.toml`]() [, `apps/figcraft-web/index.html`]()

---

## 4. Xtask Tooling & Continuous Integration

Project automation is managed via `xtask`, implemented in `xtask/src/main.rs` and invoked via `cargo xtask <task>` [`xtask/src/main.rs:1-15`](). 

```mermaid
graph LR
    User["cargo xtask ci"] --> Main["xtask::main()"]
    Main --> CI["ci()"]
    CI --> Fmt["cargo fmt --check"]
    CI --> Clippy["cargo clippy --workspace -D warnings"]
    CI --> Test["cargo test --workspace"]
    CI --> Layers["layers::check()"]
    CI --> Assets["assets()"]
    CI --> Wasm["wasm()"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1.3: Execution path of the `cargo xtask ci` quality gate.*

Sources: [`xtask/src/main.rs`]()

The task runner defines the following validation workflows:
- `ci`: Executes formatting checks, workspace clippy lints, test suites, layer dependency validation, asset attribution compliance, and WebAssembly compilation checks [`xtask/src/main.rs:55-62`]().
- `layers`: Enforces architectural layering rules from core geometric primitives (L0) up to application shells (L6) [`xtask/src/main.rs:39`]() [, `AGENTS.md:79-81`]().
- `assets`: Verifies that every asset under `assets/`, `docs/brand/`, and `docs/images/` possesses an explicit row inside `ATTRIBUTION.md` [`xtask/src/main.rs:139-167`]() [, `ATTRIBUTION.md:1-5`]().
- `wasm`: Validates Wasm compatibility for core crates (`figcraft-collab`, `figcraft-collab-net`, `figcraft-engine`, `figcraft-ui-egui`, `figcraft-web`) and compiles plugin examples [`xtask/src/main.rs:64-80`]() [, `xtask/src/main.rs:82-120`]().

Sources: [`xtask/src/main.rs`]() [, `AGENTS.md`]() [, `ATTRIBUTION.md`]()

---

## 5. Repository Conventions & Governance

Repository conventions are specified in `AGENTS.md` and `CLAUDE.md`, establishing non-negotiable guidelines for engineering contributions [`AGENTS.md:1-5`]():
- **Clean-Room Standard**: Features and behaviors are derived strictly from public documentation and black-box observation using synthetic documents. Inspection of proprietary application bundles or network payloads is prohibited [`AGENTS.md:26-32`]().
- **Asset Provenance**: Third-party proprietary product iconography or traced UI assets are forbidden. All assets must be original works, OSI open-source, or public domain, and explicitly documented in `ATTRIBUTION.md` [`AGENTS.md:34-46`]().
- **Command-Driven Architecture**: User-visible actions flow through commands registered in `crates/engine/src/cmd/*` (`spec!`), ensuring uniform execution across UI menus, shortcuts, the CLI, and the Model Context Protocol (MCP) server [`AGENTS.md:73-76`]().

Sources: [`AGENTS.md`]() [, `CLAUDE.md`]()

---

# Page: Roadmap & Parity Tracking

# Roadmap & Parity Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/format/src/fig/assets_tests.rs](crates/format/src/fig/assets_tests.rs)
- [crates/format/src/fig/export.rs](crates/format/src/fig/export.rs)
- [crates/format/src/fig/map.rs](crates/format/src/fig/map.rs)
- [crates/format/src/rest/mod.rs](crates/format/src/rest/mod.rs)
- [crates/ui-egui/src/i18n.rs](crates/ui-egui/src/i18n.rs)
- [crates/ui-egui/src/i18n_tests.rs](crates/ui-egui/src/i18n_tests.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/localization-parity.md](docs/localization-parity.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/prototyping-parity.md](docs/prototyping-parity.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)
- [docs/translating.md](docs/translating.md)

</details>



## Purpose and Scope

This page documents the technical framework, measurement methodologies, and milestone progression gates that drive the development of FigCraft. FigCraft is a clean-room, open-source, pure-Rust reimplementation of the Figma design workflow. Development is tightly coupled with a comprehensive suite of parity and roadmap tracking documents (`ROADMAP.md`, `docs/target-app-parity.md`, `docs/gaps.md`, and domain-specific parity checklists) that quantify feature completeness, file format fidelity, UI/UX polish, and stability against the target reference application (Figma Design desktop app 126.10.7) [ROADMAP.md:1-10](), [docs/target-app-parity.md:1-12]().

Sources: `ROADMAP.md:1-10`, `docs/target-app-parity.md:1-12`

---

## Parity Tracking Framework & Documentation Suite

Development tasks and prioritization are continuously driven by a set of markdown documents maintained directly in the repository. These files separate high-level roadmap targets from actionable engineering gaps and precise menu checks:

* **`ROADMAP.md`**: Provides a high-level overview of the current release stage (e.g., Alpha), aggregate headline metrics, audience readiness percentages, and estimated engineering hours remaining [ROADMAP.md:1-50]().
* **`docs/target-app-parity.md`**: The authoritative assessment document detailing rubric weights, dimension scoring, and measurement methodologies across 16 core editor areas and secondary domains [docs/target-app-parity.md:1-54]().
* **`docs/gaps.md`**: A ranked list of known shortfalls against Figma, ordered by how severely they impede real-world design work. Agents and contributors pull tasks directly from the top of this list [docs/gaps.md:1-13]().
* **`docs/parity-checklist.md`**: Tracks measured menu/command breadth via automated validation executed through `cargo xtask parity` [docs/target-app-parity.md:14-18]().
* **Domain Checklists**: Granular evaluations covering user interfaces (`ui-parity.md`), file formats (`file-format-parity.md`), hardware rendering (`hardware-parity.md`), auto layout (`auto-layout-parity.md`), components (`components-parity.md`), prototyping (`prototyping-parity.md`), Dev Mode (`dev-mode-parity.md`), and collaboration (`collaboration-parity.md`) [docs/target-app-parity.md:7-12]().

Sources: `ROADMAP.md:1-50`, `docs/target-app-parity.md:1-54`, `docs/gaps.md:1-13`

---

## Quantitative Metrics & Audience Readiness

Parity tracking relies on both automated checks and weighted estimations across distinct user personas. Calibration is derived from historical repository metrics (averaging ~1 agent-hour per 1,000 added lines, 1–2.5 hours per feature pull request, and ~7 hours per polish depth point) [ROADMAP.md:32-34]().

### Headline Metrics

| Metric | Value | Measurement Method / Source |
| :--- | :--- | :--- |
| **Menu/Command Breadth** | **100%** (211 / 211 items) | Measured automatically via `cargo xtask parity` [ROADMAP.md:16]() |
| **Feature Breadth** | **~85%** (Core editor ~94%) | Estimated via area rubric in `docs/target-app-parity.md` [ROADMAP.md:17]() |
| **Ready for Real Work** | **~53%** | Additive weighted sum over dimension table [ROADMAP.md:18]() |
| **Essentials User Readiness** | **~59%** | Core features weighted with launch/stability/discoverability discounts [ROADMAP.md:19]() |
| **Mainstream Practitioner** | **~50%** | Weekly workflow areas weighted with interaction and file exchange discounts [ROADMAP.md:20]() |

Sources: `ROADMAP.md:12-23`, `docs/target-app-parity.md:14-51`

---

## Release Gates & Milestone Progression

Progression from Alpha to Beta and ultimately Full Parity is governed by strict functional gates documented in `docs/roadmap.md` [docs/roadmap.md:23-44]().

### The Alpha Gate

The alpha stage requires that every daily core workflow operates end-to-end using FigCraft's native `.figcraft` document container format [docs/roadmap.md:25-36](). Specifically:
1. **Design Screens**: Frames, shapes, vectors, text, auto layout, and styles function via `crates/engine` and `crates/ui-egui` [docs/roadmap.md:31]().
2. **Design Systems**: Components, variants, properties, variables, and modes operate correctly under stress tests (`crates/format/src/components_scale_tests.rs`, `library_tests.rs`) [docs/roadmap.md:32]().
3. **Prototyping & Presentation**: Interactions, flows, overlays, and smart animate execute successfully (`crates/engine/src/proto_run.rs`) [docs/roadmap.md:33]().
4. **Developer Handoff**: Dev Mode inspection, code generation, and measurements are functional (`crates/engine/src/devinspect.rs`) [docs/roadmap.md:34]().

Review functionality and `.fig` interchange represent active beta gaps but do not block alpha certification since native workflows are fully self-contained [docs/roadmap.md:38-43]().

### Milestone Architecture Diagram

The following diagram bridges natural language roadmap milestones and validation gates to their corresponding codebase entities and execution modules:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G1["Alpha Gate Design Screens"]
        G2["Design Systems & Libraries"]
        G3["Prototyping & Present Mode"]
        G4["File Interchange & .fig Import"]
    end

    subgraph "CodeEntitySpace"
        E1["crates/engine/src/tools.rs"]
        E2["crates/engine/src/components.rs"]
        E3["crates/engine/src/style_vars.rs"]
        P1["crates/engine/src/proto_run.rs"]
        F1["crates/format/src/fig/map.rs"]
        F2["crates/format/src/rest/mod.rs"]
    end

    G1 --> E1
    G2 --> E2
    G2 --> E3
    G3 --> P1
    G4 --> F1
    G4 --> F2
```

Sources: `docs/roadmap.md:23-58`, `ROADMAP.md:44-51`

---

## File Format & Interoperability Parity Drivers

File format support serves as a critical driver for migration and ecosystem parity. FigCraft implements native archival, REST JSON ingestion, and best-effort `.fig` decoding/encoding [docs/file-format-parity.md:9-24]().

The interchange pipeline maps binary Kiwi-encoded structures from `.fig` archives into REST-compatible structures which are subsequently normalized by the core engine session [crates/format/src/fig/map.rs:1-51](), [crates/format/src/rest/mod.rs:1-19]().

### File Interchange Mapping Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FL1[".fig Archive Input"]
        FL2["REST API JSON Payload"]
        FL3[".figcraft Native Archive"]
    end

    subgraph "CodeEntitySpace"
        M1["crates/format/src/fig/map.rs::to_rest"]
        M2["crates/format/src/fig/export.rs"]
        R1["crates/format/src/rest/mod.rs::import_with"]
        N1["crates/doc/src/document.rs"]
        S1["crates/engine/src/lib.rs::Session::execute"]
    end

    FL1 --> M1
    M1 --> R1
    FL2 --> R1
    FL3 --> N1
    R1 --> N1
    N1 --> S1
    S1 --> M2
```

Sources: `docs/file-format-parity.md:9-25`, `crates/format/src/fig/map.rs:1-51`, `crates/format/src/rest/mod.rs:1-20`, `crates/format/src/fig/export.rs:1-16`

---

# Page: Engine Core

# Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/cmd/view.rs](crates/engine/src/cmd/view.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/ui-egui/src/shortcuts.rs](crates/ui-egui/src/shortcuts.rs)
- [docs/mcp.md](docs/mcp.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)

</details>



## Purpose and Scope

The `crates/engine` crate forms the central business logic and orchestration layer of FigCraft. It provides a unified command pipeline where every user-visible action—whether driven by the egui frontend, the CLI, a JSON control channel, or an AI agent via MCP—passes through `Session::execute` [crates/engine/src/lib.rs:3-5](). This design ensures that all interactions are scriptable, deterministic, and journaled into a unified undo/redo history [crates/engine/src/lib.rs:5-7](). 

This page serves as a high-level overview of the engine's core subsystems. For detailed technical implementations, refer to the individual child pages linked below.

Sources:
- `crates/engine/src/lib.rs:1-10`

---

## Architecture Overview

```mermaid
graph TD
    UI["egui Frontend / UI Shell"] -->|Session::execute| S["Session (crates/engine)"]
    CLI["CLI / Control IPC"] -->|Session::execute| S
    MCP["MCP Server Agent"] -->|Session::execute| S
    
    subgraph EngineCore["Engine Core (crates/engine)"]
        S --> CS["Command Registry (cmd/mod.rs)"]
        CS --> |"CommandSpec"| R["Per-Domain Handlers"]
        S --> H["History & Rollback Guards"]
        S --> N["Normalization Pass"]
        S --> T["Tools & Pointer Routing"]
    end
    
    R --> DOC["Document State (figcraft_doc)"]
    H --> DOC
    N --> DOC
```
*Diagram 1: Natural Language / Control Space to Engine Code Entities.*

Sources:
- `crates/engine/src/lib.rs:3-7`
- `crates/engine/src/cmd/mod.rs:34-43`

---

## 2.1. Session, History & Normalization

The `Session` struct manages the active document state (`DocState`), viewport configuration (`ViewState`), selection sets, and the command history stack (`History`) [crates/engine/src/lib.rs:111-164](). Transactional execution wraps commands with rollback guards, ensuring that invalid parameter sets or internal panics automatically restore the document to its prior state without corruption [crates/engine/src/lib.rs:72-93](). 

The normalization pass runs after edits to reconcile structural invariants, such as auto-layout constraints, component variant bindings, and vector network topology. Branching and version metadata are managed alongside the history timeline.

For full implementation details, see [Session, History & Normalization](#2.1).

Sources:
- `crates/engine/src/lib.rs:72-164`
- `crates/engine/src/tests.rs:28-41`

---

## 2.2. Command Registry

The command registry collects all system capabilities into static `CommandSpec` definitions [crates/engine/src/cmd/mod.rs:34-43](). Each command specifies a stable identifier string (e.g., `node.create`, `align.left`, `layout.add`), a user-facing label, parameter documentation, a history flag indicating whether it creates an undo step, and a handler function (`RunFn`) [crates/engine/src/cmd/mod.rs:32-43](). 

Domain-specific spec modules (such as `create`, `edit`, `layout`, `text`, `styles`, and `component`) register their capabilities centrally through `registry()` [crates/engine/src/cmd/mod.rs:3-23,67-118](). This architecture ensures strict catalog parity with host menu structures and clean keymap bindings [crates/engine/src/catalog.rs:1-12].

For full implementation details, see [Command Registry](#2.2).

Sources:
- `crates/engine/src/cmd/mod.rs:1-128`
- `crates/engine/src/catalog.rs:1-12`

---

## 2.3. Tools, Gestures & Snapping

Pointer interactions, drag operations, and canvas tools are driven by the `ToolId` and `PointerEvent` routing mechanisms [crates/engine/src/lib.rs:63](). The engine maintains a gesture state machine that interprets mouse and touch input into discrete editing actions, such as marquee selection, direct manipulation handles, and shape drawing. 

Snapping engines compute alignment guides, smart spacing distances, and coordinate grid snapping against sibling layers and frames to assist precise spatial placement.

For full implementation details, see [Tools, Gestures & Snapping](#2.3).

Sources:
- `crates/engine/src/lib.rs:55-63`

---

## 2.4. Vector Editing

Vector editing operations handle low-level geometry manipulation, including vector networks, pen and pencil path creation, vertex smoothing, and point snapping. The subsystem also integrates path boolean operations (union, subtraction, intersection, exclusion) to combine complex shapes dynamically within the document model.

For full implementation details, see [Vector Editing](#2.4).

Sources:
- `crates/engine/src/lib.rs:14,47,56`

---

## 2.5. Templates & Playground

The engine provides built-in document templates covering common layouts (mobile screens, dashboards, presentation slides) alongside synthetic design systems and a component playground [crates/engine/src/lib.rs:40,51,52](). These modules allow agents and users to bootstrap new documents and test component variant behaviors within a controlled environment.

For full implementation details, see [Templates & Playground](#2.5).

Sources:
- `crates/engine/src/lib.rs:40,51,52`

---

```mermaid
graph LR
    P["Pointer / UI Event"] --> TR["PointerEvent (tools)"]
    TR --> GS["Gesture State Machine"]
    GS --> CMD["Engine Command (Session::execute)"]
    CMD --> VE["Vector Editing (vectoredit)"]
    CMD --> AL["Auto Layout (layout)"]
    CMD --> CP["Components (components)"]
    VE --> DOC["Document Model"]
    AL --> DOC
    CP --> DOC
```
*Diagram 2: Interaction routing from user gesture space to engine document transformations.*

Sources:
- `crates/engine/src/lib.rs:3-7,55-56`

---

# Page: Session, History & Normalization

# Session, History & Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [apps/figcraft-cli/src/files.rs](apps/figcraft-cli/src/files.rs)
- [crates/collab/src/change.rs](crates/collab/src/change.rs)
- [crates/collab/src/lib.rs](crates/collab/src/lib.rs)
- [crates/collab/src/merge.rs](crates/collab/src/merge.rs)
- [crates/collab/src/merge_list_tests.rs](crates/collab/src/merge_list_tests.rs)
- [crates/engine/src/branch_tests.rs](crates/engine/src/branch_tests.rs)
- [crates/engine/src/branch_versions_tests.rs](crates/engine/src/branch_versions_tests.rs)
- [crates/engine/src/branches.rs](crates/engine/src/branches.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/history_behaviour_tests.rs](crates/engine/src/history_behaviour_tests.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/format/src/branch_tests.rs](crates/format/src/branch_tests.rs)
- [crates/format/src/lib.rs](crates/format/src/lib.rs)
- [crates/ui-egui/src/branch_ui.rs](crates/ui-egui/src/branch_ui.rs)
- [crates/ui-egui/src/versions.rs](crates/ui-egui/src/versions.rs)
- [docs/mcp.md](docs/mcp.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)

</details>



## Purpose and Scope

This page covers the core engine architecture of FigCraft implemented in `crates/engine`, `crates/format`, and `crates/collab`. It details how document states are managed across tabs and windows via `Session`, `DocState`, and `ViewState`, how commands are executed transactionally with automated rollback guards, how the undo/redo journaling mechanism works, the role of the normalization pass in maintaining document consistency, and how the file-format level branch and version history systems operate.

---

## 1. Session, DocState, and ViewState

The execution runtime of FigCraft is anchored around `Session`, which maintains the active document slots (`DocState`), open tabs, view properties (`ViewState`), and history stacks. 

- **`Session`**: The top-level coordinator for document editing, command routing via `Session::execute`, pointer tool events, and multi-tab management.
- **`DocState`**: Represents an open file or document slot, wrapping an `Arc<Document>`, its file path, undo/redo `History`, selection state, active page, and associated branches or version previews [crates/engine/src/lib.rs:111-125]().
- **`ViewState`**: Stores viewport configuration parameters such as canvas centre coordinates (`cx`, `cy`), zoom scale (`zoom`), viewport bounds (`vw`, `vh`), pixel grids, layout grids, rulers, outline mode toggles, snapping flags (`snap_geometry`, `snap_objects`, `snap_pixel`), and soft-proofing options (`proof_srgb`) [crates/engine/src/lib.rs:127-164]().

### Natural Language Space to Code Entity Space: Session Architecture

```mermaid
graph TD
    subgraph Natural Language Space
        A["User Action / UI Event"] --> B["Command Execution Pipeline"]
        B --> C["Active Document Tab"]
        C --> D["Canvas Viewport & Zoom"]
        C --> E["Undo / Redo History"]
    end

    subgraph Code Entity Space
        A --> F["Session::execute(cmd, params) [crates/engine/src/lib.rs]"]
        F --> G["DocState [crates/engine/src/lib.rs]"]
        G --> H["Document [crates/doc/src/lib.rs]"]
        G --> I["ViewState [crates/engine/src/lib.rs]"]
        G --> J["History [crates/engine/src/lib.rs]"]
    end

    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
```

Sources: `[crates/engine/src/lib.rs:111-195]()`

---

## 2. Transactional Execution & Rollback Guards

Every user-visible or programmatic action in FigCraft—whether invoked via egui UI panels, CLI subcommands, control channel JSON-RPC, or the Model Context Protocol (MCP) server—flows through a uniform command execution pipeline [crates/engine/src/lib.rs:3-5]().

When a command is invoked via `Session::execute`:
1. The command spec is located using `find_command` or the command registry [crates/engine/src/lib.rs:59]() (`crates/engine/src/cmd/`).
2. A transactional checkpoint of the current document (`Arc<Document>`) and selection state is captured.
3. The command handler mutates the document.
4. A normalization pass runs to recompute derived structures (such as auto layout bounding boxes and variable bindings).
5. If a panic or an unrecoverable `EngineError` occurs during execution, the rollback guard catches the failure, restores the pre-execution document state from the checkpoint, and returns an `EngineError::Internal` or specialized error variant [crates/engine/src/lib.rs:90-92]().

### Engine Error Handling

The engine defines a structured error enum `EngineError` covering unknown commands, disabled operations, parameter validation failures, missing nodes, and internal panics [crates/engine/src/lib.rs:72-93]().

| Error Variant | Description |
|---|---|
| `EngineError::UnknownCommand(String)` | Command identifier not found in registry. |
| `EngineError::Disabled(String, String)` | Command is currently invalid or disabled in the UI context. |
| `EngineError::BadParams { cmd, msg }` | Parameter parsing or validation failed. |
| `EngineError::NoDocument` | Operation requires an open document tab, but none exists. |
| `EngineError::NoNode(NodeId)` | Referenced node ID does not exist in the document graph. |
| `EngineError::Internal { cmd, msg }` | Command panicked; document automatically rolled back. |

Sources: `[crates/engine/src/lib.rs:72-105]()`

---

## 3. Undo/Redo & History Mechanics

Undo and redo operations operate at command granularity. Each completed user action appends a `HistoryEntry` to the active document's `History` stack [crates/engine/src/lib.rs:110-125]().

- **`HistoryEntry`**: Contains a human-readable action label (`String`), a snapshot of the document (`Arc<Document>`), the active selection vector (`Vec<NodeId>`), and the active page ID (`NodeId`) [crates/engine/src/lib.rs:111-117]().
- **`History`**: Maintains an `undo` vector, a `redo` vector, and a configured maximum limit [crates/engine/src/lib.rs:119-125](). When an undo operation is triggered, the current state is pushed to `redo`, and the top entry of `undo` is restored. Pointer tool gestures and text editing transactions journal intermediate states appropriately to ensure seamless history navigation.

Sources: `[crates/engine/src/lib.rs:110-125]()`

---

## 4. The Normalization Pass

Following any mutation (or when synchronizing remote collaboration changes via `figcraft_collab`), FigCraft executes a normalization pass over the affected nodes.

The normalization mechanism implements the `Recompute` trait (`crates/collab/src/lib.rs`) [crates/collab/src/lib.rs:114-117]() to:
- Recompute auto layout positions, frame dimensions (`Fixed`, `Hug`, `Fill`), and flex/grid flows.
- Resolve component instance overrides against their main master components.
- Propagate variable bindings and mode values across affected elements.
- Validate node hierarchies, clip paths, mask relationships, and constraint bounds.

Sources: `[crates/collab/src/lib.rs:110-125]()`, `[docs/mcp.md:76-113]()`

---

## 5. Branches and Versions

FigCraft supports file versioning and branching natively within the `.figcraft` archive format (`crates/format`) and engine state (`crates/engine/src/branches.rs`, `crates/ui-egui/src/versions.rs`).

- **Versions**: Named snapshots of the document stored with timestamps, author descriptions, and automated checkpoint metadata (`Version`) [crates/format/src/lib.rs:74-86]().
- **Branches**: Isolated copies of the document created to experiment with changes separately. Each branch maintains its own head document, base document (the main document state when branched or updated), and independent version history [crates/format/src/lib.rs:146-161]().
- **Merging & Review**: Using `figcraft_collab::merge`, the engine compares branch modifications against the main file since the common base, detects property and structural conflicts, and supports three-way merge resolution (`branch.review`, `branch.updateFromMain`, `branch.merge`) [crates/engine/src/branches.rs:46-73]().

### Natural Language Space to Code Entity Space: Version & Branch Hierarchy

```mermaid
graph TD
    subgraph Natural Language Space
        A["User opens Version History Panel"] --> B["Save Named Version Snapshot"]
        A --> C["Create & Open Feature Branch"]
        C --> D["Review Conflicts & Merge Back to Main"]
    end

    subgraph Code Entity Space
        A --> E["VersionUi [crates/ui-egui/src/versions.rs]"]
        B --> F["Version [crates/format/src/lib.rs]"]
        C --> G["Branch [crates/format/src/lib.rs]"]
        D --> H["merge::plan [crates/collab/src/merge.rs]"]
        D --> I["branch::combine [crates/engine/src/branches.rs]"]
    end

    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```

Sources: `[crates/format/src/lib.rs:74-161](), [crates/engine/src/branches.rs:27-74](), [crates/ui-egui/src/versions.rs:18-48]()`

---

# Page: Command Registry

# Command Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/engine/src/cmd/arrange.rs](crates/engine/src/cmd/arrange.rs)
- [crates/engine/src/cmd/create.rs](crates/engine/src/cmd/create.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/cmd/structure.rs](crates/engine/src/cmd/structure.rs)
- [crates/engine/src/cmd/view.rs](crates/engine/src/cmd/view.rs)
- [crates/engine/src/convert_container_tests.rs](crates/engine/src/convert_container_tests.rs)
- [crates/engine/src/dark_page_text_tests.rs](crates/engine/src/dark_page_text_tests.rs)
- [crates/engine/src/keymap.rs](crates/engine/src/keymap.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/theme_pages_tests.rs](crates/engine/src/theme_pages_tests.rs)
- [crates/ui-egui/src/shortcuts.rs](crates/ui-egui/src/shortcuts.rs)

</details>



## Purpose and Scope
The Command Registry (`crates/engine/src/cmd`) serves as the central dispatch hub for all transactional actions in FigCraft. It provides a unified data structure (`CommandSpec`) for defining engine operations, aggregates commands from dozens of per-domain modules via a thread-safe singleton registry, and bridges user interfaces, keyboard shortcuts, local IPC control protocols, and Model Context Protocol (MCP) tool invocations directly to executable Rust code.

Sources: `[crates/engine/src/cmd/mod.rs:1-33]()`

---

## CommandSpec and Execution Model

Every engine capability in FigCraft is encapsulated within a `CommandSpec` instance. The specification defines metadata used by UI panels, menu bars, keymap binders, and automation agents, alongside a strongly-typed execution callback (`RunFn`).

```rust
pub type RunFn = fn(&mut Session, &Value) -> Result<Value>;

pub struct CommandSpec {
    pub id: &'static str,
    pub label: &'static str,
    pub params: &'static str,
    pub history: bool,
    pub run: RunFn,
}
```

The fields serve distinct technical roles:
- `id`: A stable, namespaced string identifier (e.g., `"node.create"`, `"edit.undo"`, `"view.zoomIn"`).
- `label`: Human-readable description displayed in menus and command palettes.
- `params`: JSON schema documentation string utilized by MCP agents and debugging utilities (`[crates/engine/src/cmd/mod.rs:34-43]()`).
- `history`: A boolean flag indicating whether the command modifies document state and should push an undo step onto the active `Session` history stack (`[crates/engine/src/cmd/mod.rs:40-41]()`).
- `run`: Function pointer of type `RunFn` taking a mutable reference to `Session` and a borrowed `serde_json::Value` parameter payload, returning `Result<Value>` (`[crates/engine/src/cmd/mod.rs:32()`]).

Definitions are streamlined using the `spec!` macro (`[crates/engine/src/cmd/mod.rs:54-60]()`):
```rust
#[macro_export]
macro_rules! spec {
    ($id:expr, $label:expr, $params:expr, $hist:expr, $run:expr) => {
        $crate::cmd::CommandSpec { id: $id, label: $label, params: $params, history: $hist, run: $run }
    };
}
```

Sources: `[crates/engine/src/cmd/mod.rs:32-60]()`

---

## Registry Initialization and Lookup

Commands are collected into a private `Registry` container holding both a flat `Vec<CommandSpec>` list and a `HashMap<&'static str, usize>` index for $O(1)$ lookups by command ID (`[crates/engine/src/cmd/mod.rs:62-65]()`). 

The registry is instantiated exactly once using a thread-safe `std::sync::OnceLock` inside the private `registry()` function (`[crates/engine/src/cmd/mod.rs:67-68]()`). During initialization, spec lists from all domain modules and subsystems are appended sequentially, and duplicate IDs trigger a warning log (`[crates/engine/src/cmd/mod.rs:70-118]()`).

Public accessors expose views into the registry:
- `all_commands() -> &'static [CommandSpec]`: Returns a slice of all registered commands (`[crates/engine/src/cmd/mod.rs:120-122]()`).
- `find_command(id: &str) -> Option<&'static CommandSpec>`: Resolves a command specification by its string ID (`[crates/engine/src/cmd/mod.rs:124-127]()`).

```mermaid
title "Command Registry Resolution Flow"
graph TD
    UI["ui_egui::shortcuts::run_binding"] -->|Invoke ID e.g. 'view.zoomIn'| FC["figcraft_engine::cmd::find_command"]
    MCP["mcp_server"] -->|Execute Tool Request| FC
    CLI["figcraft_cli"] -->|Run Subcommand| FC
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        FC -->|Query HashMap Index| Reg["Registry OnceLock"]
        Reg -->|Return &'static CommandSpec| Spec["CommandSpec"]
        Spec -->|Execute RunFn| RunCb["RunFn(&mut Session, &Value)"]
        RunCb -->|Mutate state| Sess["Session"]
    end
```
Sources: `[crates/engine/src/cmd/mod.rs:62-127]()`, `[crates/ui-egui/src/shortcuts.rs:136-154]()`

---

## Per-Domain Spec Modules

The command namespace is modularized into discrete subdomain files under `crates/engine/src/cmd/` and engine feature crates. Each domain module implements a `specs()` function returning `Vec<CommandSpec>` (`[crates/engine/src/cmd/mod.rs:1-24]()`).

```mermaid
title "Domain Module Aggregation Architecture"
graph LR
    subgraph DomainModules ["Domain Modules (Code Entity Space)"]
        DM1["create::specs()"]
        DM2["edit::specs()"]
        DM3["view::specs()"]
        DM4["layout::specs()"]
        DM5["component::specs()"]
        DM6["vectoredit::specs()"]
    end

    DM1 -->|Vec<CommandSpec>| RegInit["registry() OnceLock init"]
    DM2 -->|Vec<CommandSpec>| RegInit
    DM3 -->|Vec<CommandSpec>| RegInit
    DM4 -->|Vec<CommandSpec>| RegInit
    DM5 -->|Vec<CommandSpec>| RegInit
    DM6 -->|Vec<CommandSpec>| RegInit

    RegInit --> RegistryStore["Registry Struct (Vec + HashMap Index)"]
```

The primary domain modules include:
- `create`: Layer creation (`node.create`, `frame.create`, primitive shape specs) (`[crates/engine/src/cmd/create.rs:51-99]()`).
- `edit`: Undo/redo, clipboard operations, selection management (`edit.undo`, `edit.copy`, `select.set`) (`[crates/engine/src/cmd/edit.rs:13-136]()`).
- `view`: Zooming, panning, viewport flags, pixel preview (`view.zoomIn`, `view.pan`) (`[crates/engine/src/cmd/view.rs:176-183]()`).
- `structure`: Grouping, frames, masks, boolean operations, auto layout attachment (`object.group`, `layout.add`, `bool.union`) (`[crates/engine/src/cmd/structure.rs:13-107]()`).
- Additional modules cover `arrange`, `comment`, `component`, `file`, `image`, `library`, `lists`, `page`, `props`, `proto`, `section`, `styles`, `text`, `variables`, `view`, and plugins/collaboration features.

Sources: `[crates/engine/src/cmd/mod.rs:3-24](), [crates/engine/src/cmd/create.rs:51-99](), [crates/engine/src/cmd/edit.rs:13-136](), [crates/engine/src/cmd/view.rs:176-183](), [crates/engine/src/cmd/structure.rs:13-107]()`

---

## Catalog Parity and Menu Integration

To verify feature parity against reference design tool menus, FigCraft maintains a declarative menu tree in `crates/engine/src/catalog.rs`. Each `MenuItem` associates a menu path and label with a stable FigCraft command ID (`[crates/engine/src/catalog.rs:1-17]()`).

```rust
pub struct MenuItem {
    pub menu: &'static str,
    pub label: &'static str,
    pub id: &'static str,
}
```

`CommandSpec` provides convenience methods (`menu()` and `shortcut()`) that query `crate::catalog` to link execution specs back to UI presentation and menu checkmarks (`[crates/engine/src/cmd/mod.rs:45-52]()`):

```rust
impl CommandSpec {
    pub fn menu(&self) -> Option<&'static str> {
        crate::catalog::MENU.iter().find(|m| m.id == self.id).map(|m| m.menu)
    }
    pub fn shortcut(&self) -> Option<&'static str> {
        crate::catalog::shortcut(self.id)
    }
}
```

Development parity is measured automatically via `cargo xtask parity`, which compares registered command coverage against the incumbent catalog definitions (`[crates/engine/src/catalog.rs:1-3]()`).

Sources: `[crates/engine/src/cmd/mod.rs:45-52](), [crates/engine/src/catalog.rs:1-17]()`

---

## Keymap Integration

Keyboard shortcuts are mapped to command IDs via `crates/engine/src/keymap.rs`. The `Binding` struct defines cross-platform shortcuts (Mac vs. Windows/Linux) and contextual activation scope (`Canvas`, `Text`, or `Both`) (`[crates/engine/src/keymap.rs:78-102]()`).

```rust
pub struct Binding {
    pub group: Group,
    pub id: &'static str,
    label: &'static str,
    pub mac: &'static [&'static str],
    pub other: &'static [&'static str],
    pub context: Context,
}
```

The frontend event loop (`crates/ui-egui/src/shortcuts.rs`) captures raw egui keyboard events, normalizes modifiers and physical keys via `shortcuts::lookup()`, and dispatches matching bindings to `run_binding()`, which translates specialized shortcut actions or invokes standard command execution via `crates::menus::invoke()` (`[crates/ui-egui/src/shortcuts.rs:56-62](), [crates/ui-egui/src/shortcuts.rs:136-154]()`).

Sources: `[crates/engine/src/keymap.rs:78-102](), [crates/ui-egui/src/shortcuts.rs:56-62](), [crates/ui-egui/src/shortcuts.rs:136-154]()`

---

# Page: Tools, Gestures & Snapping

# Tools, Gestures & Snapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/page.rs](crates/engine/src/cmd/page.rs)
- [crates/engine/src/distance.rs](crates/engine/src/distance.rs)
- [crates/engine/src/double_click_tests.rs](crates/engine/src/double_click_tests.rs)
- [crates/engine/src/guides.rs](crates/engine/src/guides.rs)
- [crates/engine/src/rotated_guides_tests.rs](crates/engine/src/rotated_guides_tests.rs)
- [crates/engine/src/snap.rs](crates/engine/src/snap.rs)
- [crates/engine/src/tools.rs](crates/engine/src/tools.rs)
- [crates/engine/src/vectoredit/point_snap.rs](crates/engine/src/vectoredit/point_snap.rs)
- [crates/engine/src/vectoredit/transform.rs](crates/engine/src/vectoredit/transform.rs)
- [crates/ui-egui/src/guides.rs](crates/ui-egui/src/guides.rs)
- [docs/cli.md](docs/cli.md)
- [docs/parity-checklist.md](docs/parity-checklist.md)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



## Purpose and Scope
This page details the implementation of canvas interaction tools, pointer event routing, gesture state machines, overlay rendering, and snapping/guides/distance calculations within `crates/engine` and `crates/ui-egui`. In FigCraft, user input or agent commands feed page-coordinate `PointerEvent` structures into active tools, converting raw gestures into transactional document edits (yielding precisely one undo step per gesture) while publishing real-time overlay hints (such as marquee bounds, snap guide lines, distance metrics, and cursors) [crates/engine/src/tools.rs:1-3]().

---

## 1. Tool Registry & `ToolId`

The engine defines an exhaustive set of interaction tools via the `ToolId` enum [crates/engine/src/tools.rs:21-42](). Each tool maps to specific keyboard shortcuts derived from keymap definitions [crates/engine/src/tools.rs:113-120](), default click dimensions [crates/engine/src/tools.rs:123-129](), and shape-drawing predicates [crates/engine/src/tools.rs:131-144]().

| Tool Category | `ToolId` Variants | Key Characteristics |
|---|---|---|
| **Navigation & Selection** | `Move`, `Scale`, `Hand` | Selection, canvas translation, and uniform/non-uniform transform handling. |
| **Containers** | `Frame`, `Section`, `Slice` | Layout boundaries and export slicing [crates/engine/src/tools.rs:27-29](). |
| **Primitives & Shapes** | `Rectangle`, `Line`, `Arrow`, `Ellipse`, `Polygon`, `Star` | Geometric vector generation with preset click sizes [crates/engine/src/tools.rs:30-35](). |
| **Vector Editing** | `Pen`, `Pencil`, `ShapeBuilder` | Freehand drawing, vector network node manipulation, boolean combination operations [crates/engine/src/tools.rs:36-41](). |
| **Annotation & Utility** | `Text`, `Comment`, `Eyedropper` | Typography editing, collaborative markers, and color sampling [crates/engine/src/tools.rs:38-40](). |

### Diagram: Tool Routing Architecture (Natural Language to Code Space)
```mermaid
graph TD
    UserUI["UI Pointer Action / Keymap"] -->|Feed Event| SessionRoute["Session::pointer"]
    SessionRoute -->|Match Active Tool| ToolDispatch["ToolId::from_id"]
    ToolDispatch -->|Dispatch Event| ToolLogic["crates/engine/src/tools.rs"]
    ToolLogic -->|Execute Transaction| CommandPipe["crates/engine/src/cmd/"]
    CommandPipe -->|State Mutation| DocState["figcraft_doc::Document"]
```
*Sources: `crates/engine/src/tools.rs:21-120`*, `docs/ui-parity.md:18-24`

---

## 2. Pointer Event Routing & Gesture State Machine

Raw pointer interactions are encapsulated in `PointerEvent` and `PointerKind` structures [crates/engine/src/tools.rs:147-175](). Events transmit page coordinates (`x`, `y`), logical screen pixels (`sx`, `sy`), modifier states (`shift`, `alt`, `cmd`, `ctrl`), zoom ratios, and pressure metrics [crates/engine/src/tools.rs:159-175]().

### Drag Slop and Double-Click Filtering
Interactions enforce drag thresholds (`DRAG_SLOP_PX`) in screen coordinates to distinguish between crisp clicks, text selections, and drag-to-move gestures [crates/engine/src/tools.rs:177-180](). Double-clicks follow a precise multi-phase sequence (Press $\rightarrow$ Release $\rightarrow$ Press $\rightarrow$ DoubleClick) which traverses group hierarchies to unlock inner targets or spawn text-editing sessions without shifting node bounds [crates/engine/src/double_click_tests.rs:37-75]().

```rust
/// The pointer is still within DRAG_SLOP_PX of where it was pressed.
fn within_slop(ev: &PointerEvent, start: Point) -> bool {
    (ev.p() - start).hypot() * ev.zoom.max(1e-6) < DRAG_SLOP_PX
}
```
*Sources: `crates/engine/src/tools.rs:177-180`*, `crates/engine/src/double_click_tests.rs:1-45`

---

## 3. Snapping Engine & Smart Guides

Snapping behavior during dragging, resizing, or vector editing is governed by `Targets` and `Guide` collections [crates/engine/src/snap.rs:15-54](). 

### Target Gathering Pipeline
When a gesture begins, `Targets::gather` collects snap lines from sibling bounding boxes, parent frames, layout grid columns, and ruler guides [crates/engine/src/snap.rs:63-68](). Rotated contexts are evaluated in local snap spaces via affine transformations [crates/engine/src/snap.rs:48-54]().

### Diagram: Snap and Guide Evaluation Pipeline
```mermaid
graph TD
    GestureStart["Pointer Down / Drag Start"] -->|Call| TargetsGather["Targets::gather"]
    TargetsGather -->|Extract Spans| Siblings["Sibling Bounding Boxes"]
    TargetsGather -->|Extract Layout Grids| Grids["figcraft_layout::grid_snap_lines_in"]
    TargetsGather -->|Extract Ruler Guides| Guides["Node::guides"]
    Siblings & Grids & Guides -->|Populate| SnapTargets["Targets struct (xs, ys, boxes)"]
    SnapTargets -->|Evaluate Spans| SnapRect["Targets::snap_rect"]
    SnapRect -->|Return Deltas & Guides| CanvasOverlay["Canvas Overlay Render"]
```
*Sources: `crates/engine/src/snap.rs:63-156`*, `crates/ui-egui/src/guides.rs:62-117`

### Vector Point Snapping
Vector networks utilize specialized point snapping (`crates/engine/src/vectoredit/point_snap.rs`) to align individual vertices and segment midpoints to other paths, layout bounds, or the pixel grid [crates/engine/src/vectoredit/point_snap.rs:1-5](). Holding `Cmd`/`Ctrl` temporarily suppresses object snapping [crates/engine/src/vectoredit/point_snap.rs:98-102]().

```rust
pub(crate) fn snap(
    t: &Targets,
    pts: &[Point],
    grab: Option<Point>,
    zoom: f64,
    (objects, pixel): (bool, bool),
    lock: Option<bool>,
) -> (Vec2, Vec<Guide>)
```
*Sources: `crates/engine/src/vectoredit/point_snap.rs:108-140`*

---

## 4. Distance Measurement & Overlays

Alt-key modifiers during pointer hovers or layer dragging trigger real-time distance calculation (`crates/engine/src/distance.rs`) [crates/engine/src/distance.rs:1-13]().

### Measurement Modes
- **Box-to-Box**: Computes gaps, overlapping edges, or nested inner offsets with precise decimal formatting (`distance::label`) [crates/engine/src/distance.rs:31-127]().
- **Guide-to-Box**: Measures distances from active ruler guides to the nearest bounding box edges [crates/engine/src/distance.rs:128-147]().
- **Extension Lines**: Automatically injects dashed extension helper lines where distance spans pass beside external elements [crates/engine/src/distance.rs:44-49]().

```rust
/// A distance as shown on a label: up to two decimals, no trailing zeros.
pub fn label(d: f64) -> String {
    let v = (d.abs() * 100.0).round() / 100.0;
    if v.fract() == 0.0 && v < 1e15 { format!("{}", v as i64) } else { format!("{v}") }
}
```
*Sources: `crates/engine/src/distance.rs:31-35`*

---

## 5. Vector Edit Transform Box

When editing vector networks with multiple points selected, a dedicated transformation box wraps the selection (`crates/engine/src/vectoredit/transform.rs`) [crates/engine/src/vectoredit/transform.rs:1-6]().

### Key Structures
- `PointBox`: Represents the local frame, bounds (`width`, `height`), and associated vertex indices [crates/engine/src/vectoredit/transform.rs:23-30]().
- `BoxHit`: Classifies pointer interactions against transform box handles (scaling corners/edges) or rotation zones [crates/engine/src/vectoredit/transform.rs:79-85]().
- `transform_points`: Maps modified vertices through affine matrix updates and triggers network re-fitting [crates/engine/src/vectoredit/transform.rs:116-122]().

```rust
#[derive(Clone, Debug, PartialEq)]
pub struct PointBox {
    pub frame: Affine,
    pub width: f64,
    pub height: f64,
    pub points: Vec<usize>,
}
```
*Sources: `crates/engine/src/vectoredit/transform.rs:23-30`*, `crates/engine/src/vectoredit/transform.rs:116-122`

---

# Page: Vector Editing

# Vector Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/geometry.rs](crates/doc/src/geometry.rs)
- [crates/engine/src/vectoredit.rs](crates/engine/src/vectoredit.rs)
- [crates/engine/src/vectoredit/ops.rs](crates/engine/src/vectoredit/ops.rs)
- [crates/engine/src/vectoredit/pointer.rs](crates/engine/src/vectoredit/pointer.rs)
- [crates/engine/src/vectoredit/tests.rs](crates/engine/src/vectoredit/tests.rs)
- [crates/pathops/src/lib.rs](crates/pathops/src/lib.rs)
- [crates/ui-egui/src/vector_panel.rs](crates/ui-egui/src/vector_panel.rs)

</details>



The vector editing subsystem handles vector networks, pen/pencil drawing, point and segment manipulation, point snapping, and boolean path operations (`pathops`). It allows users to enter a dedicated vector edit mode where shapes can be modified at the vertex and Bezier handle level.

---

## 1. Vector Networks & Edit Mode Architecture

Entering edit mode on any vector layer or converted shape loads a [`VectorEdit`]([crates/engine/src/vectoredit.rs:99]()) state structure into the active [`Session`]([crates/engine/src/vectoredit.rs:173]()). Vertex coordinates are kept in node-local space. After each transactional modification, the node is re-fitted so its bounding box wraps the network correctly.

```mermaid
graph TD
    A["PointerEvent / Command"] --> B["Session / Gesture Machine"]
    B --> C["vectoredit::pointer::VGesture"]
    C --> D["vectoredit::ops (Pure Network Functions)"]
    D --> E["VectorNetwork (Node-Local)"]
    E --> F["Re-fit Node Bounding Box"]
    
    subgraph "Path & Boolean Subsystems"
    G["pathops (crates/pathops)"] --> H["linesweeper sweep-line topology"]
    H --> I["Boolean / Simplify / Strokes"]
    end
```
*Sources: [crates/engine/src/vectoredit.rs:1-149](), [crates/engine/src/vectoredit/pointer.rs:18-100](), [crates/pathops/src/lib.rs:1-97]()*

---

## 2. Vector Editing Tools (`VTool`)

Vector edit mode provides a dedicated toolbar with specialized tools for network manipulation. The [`VTool`]([crates/engine/src/vectoredit.rs:38]()) enum defines the available interaction modes:

| Tool | ID (`id()`) | Shortcut | Description |
| :--- | :--- | :--- | :--- |
| **Move** | `"move"` | `V` | Select, move, and transform points, segments, or Bezier handles. |
| **Pen** | `"pen"` | `P` | Draw connected path segments, add points, branch, and close paths. |
| **Bend** | `"bend"` | `Cmd` | Pull out symmetric handles or sharpen smooth vertices; Cmd-drag on segments. |
| **Paint** | `"paint"` | `Shift+B` | Paint bucket tool to fill or unfill closed vector regions. |
| **Lasso** | `"lasso"` | `Q` | Freehand lasso selection of points and segments. |
| **Cut** | `"cut"` | `X` | Cut segments or split network topologies. |
| **Eraser** | `"eraser"` | `Shift+E` | Erase geometry along brush strokes. |
| **Width** | `"width"` | `Shift+W` | Variable width profile manipulation along strokes. |

*Sources: [crates/engine/src/vectoredit.rs:38-93]()*

---

## 3. Operations (`vectoredit::ops`)

The `vectoredit::ops` module provides pure functions operating directly on [`VectorNetwork`]([crates/engine/src/vectoredit/ops.rs:5]()). These functions handle geometry modifications before session-level clamping and bounding box updates occur.

```mermaid
classDiagram
    class VectorEdit {
        +NodeId id
        +Vec~usize~ vertices
        +Vec~usize~ segments
        +Vec~(usize, bool)~ handles
        +Vec~EditPart~ others
        +VTool tool
        +Option~usize~ anchor
        +clamp(net)
        +activate(id)
    }

    class ops {
        +move_vertices(net, idx, d)
        +transform_vertices(net, idx, m)
        +set_handle(net, seg, start, rel, independent)
        +move_handles(net, hs, d, independent)
        +set_mirroring(net, verts, mode)
        +make_smooth(net, vi, d)
    }

    VectorEdit --> ops : "Invokes via Session execute/gestures"
```
*Sources: [crates/engine/src/vectoredit.rs:99-194](), [crates/engine/src/vectoredit/ops.rs:1-164]()*

---

## 4. Point Snapping and Guide Targets

During dragging operations in vector edit mode, points snap to alignment targets, grid lines, and other vertices via the pointer gesture sub-system.
- **`point_snap.rs`**: Manages grab offsets, whole-pixel rounding for snap targets, and active guides.
- **`PointSnap` struct**: Tracks initial page positions and matches pointer locations against active canvas targets (`Targets`).

*Sources: [crates/engine/src/vectoredit.rs:1-10](), [crates/engine/src/vectoredit/pointer.rs:104-112]()*

---

## 5. Boolean Operations (`pathops`)

The `crates/pathops` crate handles path composition, simplification, stroke outlining, and boolean operations using a sweep-line topology algorithm via `linesweeper`.

```mermaid
graph LR
    A["BezPath Inputs"] --> B["pathops::boolean / boolean_ops"]
    B --> C["pathops::closed (Close Open Subpaths)"]
    C --> D["linesweeper::binary_op (Union, Subtract, Intersect, Xor)"]
    D --> E["Simplified BezPath Output"]
```
*Sources: [crates/pathops/src/lib.rs:1-114]()*

### Key Functions in `pathops`
- [`boolean(paths, op)`]([crates/pathops/src/lib.rs:95]()): Applies a boolean operation (Union, Subtract, Intersect, Exclude) across an ordered slice of paths.
- [`boolean_ops(operands)`]([crates/pathops/src/lib.rs:102]()): Folds bottom-to-top operands carrying individual boolean operations.
- [`simplify(path)`]([crates/pathops/src/lib.rs:78]()): Normalizes winding numbers (non-zero) into even-odd contours.
- [`faces(paths)`]([crates/pathops/src/lib.rs:184]()): Splits the plane along path outlines into unique arrangement faces covered by specific input combinations.

*Sources: [crates/pathops/src/lib.rs:62-191]()*

---

## Sources
- [crates/engine/src/vectoredit.rs]()
- [crates/engine/src/vectoredit/pointer.rs]()
- [crates/engine/src/vectoredit/ops.rs]()
- [crates/engine/src/vectoredit/tests.rs]()
- [crates/pathops/src/lib.rs]()
- [crates/ui-egui/src/vector_panel.rs]()
- [crates/doc/src/geometry.rs]()

---

# Page: Templates & Playground

# Templates & Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/playground.rs](crates/engine/src/playground.rs)
- [crates/engine/src/playground_tests.rs](crates/engine/src/playground_tests.rs)
- [crates/engine/src/templates/dashboard.rs](crates/engine/src/templates/dashboard.rs)
- [crates/engine/src/templates/design_system.rs](crates/engine/src/templates/design_system.rs)
- [crates/engine/src/templates/glyphs.rs](crates/engine/src/templates/glyphs.rs)
- [crates/engine/src/templates/icon_set.rs](crates/engine/src/templates/icon_set.rs)
- [crates/engine/src/templates/kit.rs](crates/engine/src/templates/kit.rs)
- [crates/engine/src/templates/landing.rs](crates/engine/src/templates/landing.rs)
- [crates/engine/src/templates/mobile.rs](crates/engine/src/templates/mobile.rs)
- [crates/engine/src/templates/mod.rs](crates/engine/src/templates/mod.rs)
- [crates/engine/src/templates_tests.rs](crates/engine/src/templates_tests.rs)
- [crates/ui-egui/src/dev_mode.rs](crates/ui-egui/src/dev_mode.rs)

</details>



## Purpose and Scope

This leaf page details FigCraft's built-in document templates subsystem and the interactive component playground. These systems enable users to initialize new projects from deterministically constructed starter documents (spanning mobile apps, dashboards, design systems, landing pages, and presentation slides) and inspect/test component variants, text properties, and boolean states in an isolated sandbox without altering the underlying document history or selection.

Sources: `[crates/engine/src/templates/mod.rs:1-10]`, `[crates/engine/src/playground.rs:1-5]`

---

## Architecture of Built-in Templates

Starter templates do not ship as static binary blob files; instead, they are programmatically constructed by executing core engine command sequences inside an ephemeral session runner [`crates/engine/src/templates/kit.rs:1-37`](). 

### The Template and Kit Abstractions

The template registry defines metadata and compilation hooks using the `Template` struct, categorized by project type via the `Kind` enum [`crates/engine/src/templates/mod.rs:30-70`](). The `Kit` wrapper maintains a throwaway `Session` instance, resolving style names, managing nodes, auto-layout parameters, and hierarchical scopes [`crates/engine/src/templates/kit.rs:28-52`]().

```mermaid
graph TD
    A["TemplateRegistry"] -->|"find(id)"| B["Template"]
    B -->|"Template::build"| C["Kit::new"]
    C -->|"Kit::run"| D["Session"]
    D -->|"execute(cmd, params)"| E["Document"]
    E -->|"Kit::finish"| F["FinalizedDocument"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Template building (`Template` -> `kit::Kit` -> `Session` -> `Document`).*

Sources: `[crates/engine/src/templates/mod.rs:30-154]`, `[crates/engine/src/templates/kit.rs:28-52]`

### Template Execution Commands

The engine exposes public commands for interacting with the template registry via the command dispatcher [`[crates/engine/src/templates/mod.rs:180-197]()`]:

| Command Name | Description | Parameters | Return Structure |
| :--- | :--- | :--- | :--- |
| `template.list` | Returns all available starter templates. | `{}` | Array of `{id, name, description, kind, size}` |
| `file.newFromTemplate` | Instantiates a new workspace document from a template ID. | `{template, name?}` | `{index, template}` (or `{templates}` list if omitted) |

Sources: `[crates/engine/src/templates/mod.rs:180-197]`

---

## Synthetic Kits & Template Catalog

FigCraft includes eight built-in starter templates, each testing and demonstrating distinct rendering and structural capabilities of the engine.

| Template ID | Name | Kind | Primary Features Demonstrated |
| :--- | :--- | :--- | :--- |
| `mobile-app` | Mobile app | `Kind::App` | Multi-screen flow, component sets, variants, prototype links [`[crates/engine/src/templates/mobile.rs:1-44]()`] |
| `landing-page` | Landing page | `Kind::Website` | Responsive auto-layout, max-width constraints, adaptive rows [`[crates/engine/src/templates/landing.rs:24-54]()`] |
| `dashboard` | Dashboard | `Kind::App` | Grid auto-layout (`gridColumns`, `gridRows`), vector charts [`[crates/engine/src/templates/dashboard.rs:48-66]()`] |
| `design-system` | Design system starter | `Kind::Kit` | Color/text styles, Theme variables with Light/Dark modes [`[crates/engine/src/templates/design_system.rs:45-65]()`] |
| `wireframe-kit` | Wireframe kit | `Kind::Kit` | Greyscale component sets for early sketching |
| `social-posts` | Social post sizes | `Kind::Media` | Multiple artboard frames and dimensions |
| `slides` | Presentation slides | `Kind::Media` | 1920×1080 frames, presentation ordering |
| `icon-set` | Icon set starter | `Kind::Kit` | 24px icon components, keylines, scale previews [`[crates/engine/src/templates/icon_set.rs:19-29]()`] |

### Icon Primitives & Glyphs
The `glyphs` module provides original vector path outlines defined on a 24px grid with 2px round strokes, consumed by both the icon set template and general UI placeholders [`crates/engine/src/templates/glyphs.rs:1-8`]().

Sources: `[crates/engine/src/templates/mod.rs:72-137]`, `[crates/engine/src/templates/kit.rs:1-158]`, `[crates/engine/src/templates/glyphs.rs:1-8]`

---

## Component Playground Implementation

The component playground allows users to test component variants, boolean flags, text overrides, and instance swaps without modifying the active document or polluting the undo/redo stack [`crates/engine/src/playground.rs:1-12`]().

```mermaid
graph TD
    A["UserAction: Inspect Panel"] -->|"component.playground"| B["playground::specs"]
    B -->|"component_of(doc, target)"| C["Component/Instance Lookup"]
    C -->|"playground::build"| D["Session::with_document"]
    D -->|"instance.create"| E["Ephemeral Copy Instance"]
    E -->|"instance.setProperties"| F["Apply Property Overrides"]
    F -->|"codegen::code_for & export_bytes"| G["Return {properties, code, preview}"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for the Component Playground execution flow.*

### Ephemeral Document Construction
The `build` function clones the active document into a throwaway session, spawns an isolated instance of the target component off-screen (`x: 1e6, y: 1e6`), applies property mutations via `instance.setProperties`, and returns the modified copy along with the target node reference [`crates/engine/src/playground.rs:27-43`]().

### UI Integration
In the egui frontend shell (`ui-egui`), the Inspect tab embeds playground state via the `Playground` and `DevUi` structs [`crates/ui-egui/src/dev_mode.rs:86-118`](). It dynamically renders property controls, serializes state to JSON, and displays real-time code generation outputs (`CodeLang::React`, `SwiftUI`, `Compose`, `HTML`, `CSS`) [`crates/engine/src/playground.rs:51-84`]().

Sources: `[crates/engine/src/playground.rs:1-84]`, `[crates/ui-egui/src/dev_mode.rs:86-118]`

---

## Testing, Verification & Serialization

Both templates and the playground are rigorously verified by automated test suites.

### Template Determinism & Serialization Tests
`crates/engine/src/templates_tests.rs` ensures that:
1. Every template compiles into a valid, lint-free document (`doc.validate()`) deterministically (`json_of(&doc) == json_of(&built(t.id))`) [`crates/engine/src/templates_tests.rs:29-47`]().
2. Documents serialize and deserialize losslessly via `figcraft_format` (`save_bytes` / `load_bytes`) [`crates/engine/src/templates_tests.rs:92-100`]().
3. Export engines successfully render frames to PNG, SVG, and PDF formats [`crates/engine/src/templates_tests.rs:103-120`]().

### Playground Isolation Tests
`crates/engine/src/playground_tests.rs` verifies that executing `component.playground` leaves the active document, selection state, and undo history completely untouched [`crates/engine/src/playground_tests.rs:54-82`]().

Sources: `[crates/engine/src/templates_tests.rs:1-138]`, `[crates/engine/src/playground_tests.rs:1-136]`

---

# Page: Document Model & Layout

# Document Model & Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/doc/src/props.rs](crates/doc/src/props.rs)
- [crates/engine/src/cmd/props.rs](crates/engine/src/cmd/props.rs)
- [crates/engine/src/codegen.rs](crates/engine/src/codegen.rs)
- [crates/engine/src/devinspect.rs](crates/engine/src/devinspect.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/format/src/rest/props.rs](crates/format/src/rest/props.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)

</details>



The Document Model & Layout subsystem forms the structural and geometric core of FigCraft, implemented primarily across `crates/doc`, `crates/layout`, and parts of `crates/engine`. A design file is represented as a pure data model centered around a `Document` struct which maintains hierarchical trees of `Node`s [crates/doc/src/lib.rs:153-159](). Derived geometry, layout calculations (including Figma-style auto layout and grid tracks), text handling, and design system primitives (components, styles, and variables) build upon this foundation.

This page provides a high-level overview of the scene graph, property management, and layout pipelines. For detailed specifications, refer to the respective child pages:
- [Nodes & Properties](#3.1)
- [Auto Layout & Constraints](#3.2)
- [Text Engine](#3.3)
- [Components, Styles & Variables](#3.4)

---

## Document Scene Graph Architecture

The following diagram bridges the natural language concept of the design document structure to the concrete code entities defined in `crates/doc`.

Title: Document Scene Graph Mapping

```mermaid
graph TD
    Document["Document"] -->|holds pages| PageList["pages: Vec<NodeId>"]
    Document -->|stores nodes| NodeMap["nodes: imbl::OrdMap<NodeId, Arc<Node>>"]
    NodeMap -->|contains| NodeStruct["Node"]
    NodeStruct -->|has kind| NodeKindEnum["NodeKind"]
    NodeKindEnum -->|variant| Frame["NodeKind::Frame"]
    NodeKindEnum -->|variant| Text["NodeKind::Text(TextData)"]
    NodeKindEnum -->|variant| Vector["NodeKind::Vector(VectorNetwork)"]
    NodeKindEnum -->|variant| Component["NodeKind::Component"]
    NodeKindEnum -->|variant| Instance["NodeKind::Instance"]
    NodeStruct -->|has layout| ChildLayout["ChildLayout struct"]
    NodeStruct -->|has props| StrokeProps["StrokeProps struct"]
```

Sources: [crates/doc/src/lib.rs:153-196](), [crates/doc/src/node.rs:66-126](), [crates/doc/src/props.rs:71-91]()

---

## 3.1 Nodes & Properties

Nodes are the fundamental building blocks of a document, identified globally via stable `NodeId` identifiers [crates/doc/src/lib.rs:44-47](). Every node shares a unified set of common properties—such as transform matrices, bounding box dimensions (`width`, `height`), opacity, visibility, blend modes, and stroke configurations—while specialized behaviors are encapsulated within the `NodeKind` enum (e.g., `Rectangle`, `Ellipse`, `Text`, `Component`, `Instance`, `BooleanOp`) [crates/doc/src/node.rs:66-126](). Properties are modified transactionally through command interpreters and inspected into structured JSON representations for agents and user interfaces [crates/engine/src/inspect.rs:9-22]().

The property application pipeline handles strokes (`StrokeProps`), fill paints, effects (like shadows and blurs), masking semantics (`MaskType`), and constraints [crates/doc/src/node.rs:135-146](), [crates/doc/src/props.rs:71-91](). For a thorough breakdown of node variants, property definition schemas (`PropDef`), and the property application workflow, see [Nodes & Properties](#3.1).

Sources: [crates/doc/src/node.rs:36-126](), [crates/doc/src/props.rs:71-91](), [crates/engine/src/inspect.rs:9-112]()

---

## 3.2 Auto Layout & Constraints

Layout derivation in FigCraft is handled by `crates/layout`, which implements Figma-style auto layout models [crates/layout/src/lib.rs:1-14](). Frames can act as flex containers (stacking children horizontally or vertically with wrapping, gaps, and padding) or grid containers with track definitions. Sizing behaviors are categorized into `Fixed`, `Hug` (sizing to fit content), and `Fill` (sharing available container space) [crates/layout/src/lib.rs:1-12]().

The layout engine executes top-down and bottom-up passes across pages via functions like `layout_page` and `layout_frame`, ensuring sizing coherence (`coherent_sizing`) and constraint application for absolute or un-flowed children [crates/layout/src/lib.rs:120-152](). 

The following diagram associates the layout execution concepts with their corresponding functions in `crates/layout`.

Title: Auto Layout Pipeline Mapping

```mermaid
graph TD
    PagePass["layout_page(doc, page, measure)"] -->|traverses subtree| Subtree["doc.subtree(page)"]
    Subtree -->|invokes per frame| FramePass["layout_frame(doc, id, measure)"]
    FramePass -->|filters children| FlowChildren["flow_children(doc, frame)"]
    FramePass -->|measures text| MeasureTrait["Measure trait"]
    FramePass -->|validates bounds| ClampSize["clamp_size()"]
    FramePass -->|reconciles rules| CoherentSizing["coherent_sizing(doc, id)"]
```

Sources: [crates/layout/src/lib.rs:17-34](), [crates/layout/src/lib.rs:120-152]()

For detailed specifications on layout algorithms, track definitions, and constraint handling, see [Auto Layout & Constraints](#3.2).

---

## 3.3 Text Engine

The text subsystem handles font discovery, text shaping, multi-line paragraph layout, metrics calculation, and auto-sizing behaviors (`TextAutoResize`) [crates/layout/src/lib.rs:17-20](). Text nodes store their payload as `TextData` within the `NodeKind::Text` variant [crates/doc/src/node.rs:105]().

The text engine integrates closely with the layout crate via the `Measure` trait, allowing containers to query natural text bounds and baseline offsets dynamically without coupling layout logic directly to font parsing dependencies [crates/layout/src/lib.rs:24-34](). For further details on typography metrics, text editing sessions, and IME integration, see [Text Engine](#3.3).

Sources: [crates/doc/src/node.rs:105](), [crates/layout/src/lib.rs:24-34]()

---

## 3.4 Components, Styles & Variables

FigCraft supports sophisticated design systems through components, instances, property definitions (`PropDef`), local styles, and design tokens/variables [crates/doc/src/node.rs:36-63](). Instances maintain bindings back to their main components while preserving structural and property overrides [crates/doc/src/node.rs:119-124]().

Variables and modes allow tokens to adapt dynamically across themes, while team libraries manage assets shared across documents. For complete documentation on component instantiation, style resolution, and variable binding, see [Components, Styles & Variables](#3.4).

Sources: [crates/doc/src/node.rs:36-63](), [crates/doc/src/node.rs:109-124]()

---

# Page: Nodes & Properties

# Nodes & Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/doc/src/props.rs](crates/doc/src/props.rs)
- [crates/doc/src/tests.rs](crates/doc/src/tests.rs)
- [crates/engine/src/cmd/props.rs](crates/engine/src/cmd/props.rs)
- [crates/engine/src/codegen.rs](crates/engine/src/codegen.rs)
- [crates/engine/src/devinspect.rs](crates/engine/src/devinspect.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/engine/src/selection_behaviour_tests.rs](crates/engine/src/selection_behaviour_tests.rs)
- [crates/engine/src/transform_behaviour_tests.rs](crates/engine/src/transform_behaviour_tests.rs)
- [crates/format/src/rest/props.rs](crates/format/src/rest/props.rs)
- [crates/geom/src/tests.rs](crates/geom/src/tests.rs)
- [crates/geom/src/transform.rs](crates/geom/src/transform.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)

</details>



## Purpose & Scope
This page details the document node model, structural and styling property definitions, and the mutation/application pipeline in FigCraft (`crates/doc`, `crates/engine`). It covers the core `Node` and `NodeKind` abstractions, paint and stroke configurations (`StrokeProps`, `Brush`), masking semantics (`MaskType`), constraint rules, and the property execution pipeline driven by `node.set` and REST/MCP deserialization.

---

## 1. Node Architecture & `NodeKind`

The foundational scene graph unit in FigCraft is defined in `crates/doc/src/node.rs`. Every object in a document is a `Node` containing common scene graph properties (transforms, fills, strokes, opacity, blend modes, child lists, and layout parameters) paired with a specific `NodeKind` enum variant that determines its concrete behavior and type-specific fields.

```mermaid
graph TD
    Document["Document"] --> Page["NodeKind::Page"]
    Page --> Container["NodeKind::Frame / Group / Section"]
    Container --> Leaf["NodeKind::Rectangle / Ellipse / Text / Vector"]
    Container --> ComponentInstance["NodeKind::Component / Instance"]

    sub-class["crates/doc/src/node.rs"]
    style Document fill:none
```
*Sources: [crates/doc/src/node.rs:1-126]()*

The `NodeKind` enumeration defines all possible element types within a document hierarchy:
* **Containers & Layout**: `Page`, `Frame`, `Group`, `Section`, `Component`, `ComponentSet`, `Instance`, `Slice`.
* **Primitives & Paths**: `Rectangle`, `Ellipse`, `Polygon`, `Star`, `Line`, `Vector`.
* **Specialized**: `Text`, `BooleanOp`.

Every node tracks its parent-child relationships, world and local transforms (`Affine`), bounding boxes, and hierarchical sizing metrics via `ChildLayout`.

*Sources: [crates/doc/src/node.rs:65-126](), [crates/doc/src/tests.rs:17-44]*

---

## 2. Property Structures (`StrokeProps`, `Brush`, & `Masks`)

Nodes manage complex styling data via dedicated property structs housed in `crates/doc/src/props.rs`:

### Stroke Configuration (`StrokeProps`)
Strokes support alignment (`Inside`, `Center`, `Outside`), individual side weights for rectangles/frames (`sides`), custom line caps/joins, dashes, and advanced path rendering features like variable width profiles and procedural brushes.
* **`StrokeProps`**: Defines `weight`, `align`, `sides`, `cap_start`, `cap_end`, `join`, `miter_limit`, `dashes`, `width_profile`, and `brush`.
* **`Brush`**: Allows strokes to be drawn using predefined presets (`figcraft_pathops::brush::PRESETS`) with randomized spacing, size jitter, rotation jitter, and scatter parameters.

```mermaid
graph TD
    Node["Node"] --> StrokeProps["StrokeProps"]
    StrokeProps --> StrokeAlign["Inside / Center / Outside"]
    StrokeProps --> StrokeCap["Cap / Join / Dashes"]
    StrokeProps --> Brush["Brush Preset & Scatter"]
    StrokeProps --> WidthProfile["WidthProfile (Taper/Wedge)"]

    sub-prop["crates/doc/src/props.rs"]
    style Node fill:none
```
*Sources: [crates/doc/src/props.rs:72-115](), [crates/doc/src/props.rs:143-183]*

### Masking Semantics (`MaskType`)
Layers can act as masks over subsequent sibling layers using the `isMask` property and a configurable `MaskType`:
* **`Alpha`**: Uses the mask's rendered alpha channel (supports gradients, soft edges, and opacity).
* **`Vector`**: Uses the solid outline geometry of the mask, ignoring fills and transparency.
* **`Luminance`**: Uses pixel brightness where white reveals and black conceals.

*Sources: [crates/doc/src/node.rs:135-167]()*

---

## 3. Property Application Pipeline (`node.set` & Coercion)

Modifications to node properties are orchestrated via the command and property engine (`crates/engine/src/cmd/props.rs`). When commands like `node.set` or MCP tools update properties, incoming JSON payloads pass through normalization and coercion pipelines.

```mermaid
graph TD
    JSON["Client JSON / MCP Payload"] --> Snake["snake() Key Normalization"]
    Snake --> Parser["Type Dispatchers (sizing, line_height, four)"]
    Parser --> Command["Session execute node.set"]
    Command --> Document["Document Mutation"]

    sub-pipeline["crates/engine/src/cmd/props.rs"]
    style JSON fill:none
```
*Sources: [crates/engine/src/cmd/props.rs:1-84]*

### Key Transformation and Coercion Helpers
* **`snake()`**: Converts camelCase keys (commonly used in API requests and UI panels) into snake_case format expected by internal serde models, preserving special type tags like `type` or `kind`.
* **`enum_of()`**: Flexible string-to-enum parser that normalizes camelCase, snake_case, and spaced variants (e.g., `"fill container"` or `"FILL"` maps to `Sizing::Fill`).
* **`sizing()`**, **`line_height()`**, **`letter_spacing()`**: Coerce untyped JSON values into strict domain enums, supporting pixel values, percentages, and keyword presets (`auto`, `fixed`, `hug`, `fill`).

*Sources: [crates/engine/src/cmd/props.rs:33-110]*

---

## 4. Serialization, Inspection & Code Generation

FigCraft provides deep introspection capabilities to allow external agents and UI panels to inspect node states and export code without generating screenshots.

### Document Inspection (`node_json`)
The inspection engine serializes a node and its children up to a specified depth into a consolidated JSON tree containing world bounds, computed auto-layout cells, active styles, local transforms, and effect arrays.
* **`crates/engine/src/inspect.rs`**: Assembles properties into standard camelCase outputs for inspection panels.
* **`crates/engine/src/devinspect.rs`**: Groups properties for developer handoff (Layout, Typography, Fills, Strokes, Effects) and aggregates design assets.
* **`crates/engine/src/codegen.rs`**: Translates node trees into target languages (CSS, HTML, React, SwiftUI, Compose) via `inspect.code`.

```mermaid
graph TD
    NodeId["NodeId"] --> Inspect["inspect::node_json()"]
    NodeId --> DevInspect["devinspect::assets()"]
    NodeId --> CodeGen["codegen::code_for()"]
    Inspect --> JSONOutput["Structured JSON State"]
    DevInspect --> AssetList["Exportable Assets"]
    CodeGen --> CodeOutput["Target Code (CSS/React/SwiftUI)"]

    sub-inspection["crates/engine/src/inspect.rs"]
    style NodeId fill:none
```
*Sources: [crates/engine/src/inspect.rs:9-29](), [crates/engine/src/devinspect.rs:103-137](), [crates/engine/src/codegen.rs:135-141]*

---

# Page: Auto Layout & Constraints

# Auto Layout & Constraints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/doc/src/props.rs](crates/doc/src/props.rs)
- [crates/engine/src/al_content_align_tests.rs](crates/engine/src/al_content_align_tests.rs)
- [crates/engine/src/al_nesting_tests.rs](crates/engine/src/al_nesting_tests.rs)
- [crates/engine/src/cmd/props.rs](crates/engine/src/cmd/props.rs)
- [crates/engine/src/codegen.rs](crates/engine/src/codegen.rs)
- [crates/engine/src/devinspect.rs](crates/engine/src/devinspect.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/format/src/rest/props.rs](crates/format/src/rest/props.rs)
- [crates/layout/src/behaviour_tests.rs](crates/layout/src/behaviour_tests.rs)
- [crates/layout/src/content_align_tests.rs](crates/layout/src/content_align_tests.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/layout/src/nested_tests.rs](crates/layout/src/nested_tests.rs)
- [crates/layout/src/tests.rs](crates/layout/src/tests.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)

</details>



## Purpose and Scope
This page details the implementation of FigCraft's document layout engine located in `crates/layout` and its integration with the document model (`crates/doc`) and command execution pipeline (`crates/engine`). The subsystem implements Figma-compatible layout behaviors, including flex-based horizontal/vertical arrangements, grid structures, sizing rules (`Fixed`, `Hug`, `Fill`), content alignment, wrapped-line distribution, and traditional constraint-based positioning.

---

## 1. Architecture & Layout Pipeline (`layout_page` / `layout_frame`)

The layout engine executes a multi-pass layout traversal over the scene graph. The primary entry point for a full document page layout is `layout_page`, which retrieves the page subtree and processes frames from bottom to top (children before parents) to guarantee that inner containers determine their sizing requirements before outer containers compute their final flows `[crates/layout/src/lib.rs:120-127]()`.

For targeted updates, `layout_up` traverses from a modified node up through its ancestors, recalculating auto layout frames along the ancestral chain `[crates/layout/src/lib.rs:130-138]()`. Text measurement is entirely decoupled via the `Measure` trait, allowing the layout crate to compute sizing metrics without depending directly on font and shaping modules `[crates/layout/src/lib.rs:24-34]()`.

```mermaid
graph TD
    sub5["Natural Language Space: Layout Engine Execution"]
    A["layout_page"] --> B["doc.subtree"]
    B --> C["layout_frame"]
    C --> D["Measure::text_height"]
    C --> E["coherent_sizing"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Code Entity Space bridging layout execution workflow (`layout_page` to `layout_frame`).*

Sources: `[crates/layout/src/lib.rs:24-138]()`

---

## 2. Layout Modes & Sizing (Fixed / Hug / Fill)

Containers operate under different modes defined by `LayoutMode` (Horizontal, Vertical, or Grid) `[crates/layout/src/behaviour_tests.rs:14-15]()`. Child layers and containers declare their sizing policy via the `Sizing` enum:
- `Sizing::Fixed`: Maintains an explicit width or height independent of content or container dimensions `[crates/engine/src/cmd/props.rs:88]()`.
- `Sizing::Hug`: Adapts container dimensions to tightly fit the bounding box of its contents `[crates/engine/src/cmd/props.rs:89]()`.
- `Sizing::Fill`: Stretches the layer to fill available free space along the axis within container constraints `[crates/engine/src/cmd/props.rs:90]()`.

The function `coherent_sizing` enforces consistency rules—for instance, ensuring that `Fill` sizing is only applied to elements embedded inside an active auto layout flow on a non-hugging axis, falling back to `Fixed` otherwise `[crates/layout/src/lib.rs:146-152]()`.

```mermaid
graph TD
    sub6["Natural Language Space: Sizing Evaluation Logic"]
    S1["coherent_sizing"] --> S2{"In Auto Layout Flow?"}
    S2 -- Yes --> S3{"Axis Hugged?"}
    S3 -- No --> S4["Allow Sizing::Fill"]
    S3 -- Yes --> S5["Fallback to Sizing::Fixed"]
    S2 -- No --> S5
    
    style S1 fill:#fff,stroke:#000,stroke-width:1px
    style S4 fill:#fff,stroke:#000,stroke-width:1px
    style S5 fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Code Entity Space bridging sizing coherence logic (`coherent_sizing`).*

Sources: `[crates/layout/src/lib.rs:146-152]`, `[crates/engine/src/cmd/props.rs:86-93]()`

---

## 3. Content Alignment & Spacing

Auto layout frames support comprehensive alignment parameters:
- **Main Axis Alignment (`MainAlign`)**: Controls distribution along the flow direction (`Min`, `Center`, `Max`, `SpaceBetween`) `[crates/layout/src/behaviour_tests.rs:46]()`.
- **Cross Axis Alignment (`CrossAlign`)**: Controls perpendicular alignment (`Min`, `Center`, `Max`, `Baseline`) `[crates/layout/src/behaviour_tests.rs:48]()`.
- **Content Alignment (`ContentAlign`)**: Manages distribution of wrapped lines or columns (`Auto`, `SpaceBetween`, `SpaceAround`, `SpaceEvenly`) when wrapping is enabled `[crates/engine/src/cmd/props.rs:18-19]`, `[crates/layout/src/content_align_tests.rs:8-9]()`.

Padding (`padding: [f64; 4]`) and spacing (`gap`, `cross_gap`) are factored into bounding calculations prior to distributing children `[crates/layout/src/behaviour_tests.rs:24-28]()`.

Sources: `[crates/engine/src/cmd/props.rs:18-21]`, `[crates/layout/src/content_align_tests.rs:1-79]()`

---

## 4. Constraints & Absolute Positioning

Layers marked with `child_layout.absolute = true` bypass the auto layout flow and remain unaffected by flex/grid distribution calculations `[crates/layout/src/lib.rs:141-144]`, `[crates/layout/src/behaviour_tests.rs:157]()`. Instead, standard frames utilize `Constraints` (`HConstraint` and `VConstraint`) to dynamically scale and reposition child nodes when the parent container is resized `[crates/doc/src/props.rs]`, `[crates/layout/src/behaviour_tests.rs:160-161]()`.

Sources: `[crates/layout/src/lib.rs:141-144]`, `[crates/doc/src/props.rs:1-15]`, `[crates/layout/src/behaviour_tests.rs:157-161]()`

---

## 5. Property Mapping & Serialization

Document layout properties are exposed to editing surfaces and agent instructions via property keys handled by `node.set` in `crates/engine/src/cmd/props.rs` `[crates/engine/src/cmd/props.rs:14-31]()`:
- `layout`: Accepts `null`, `"horizontal"`, `"vertical"`, `"grid"`, or configuration maps `[crates/engine/src/cmd/props.rs:18]()`.
- `sizingH` / `sizingV`: Accepts `"fixed"`, `"hug"`, or `"fill"` `[crates/engine/src/cmd/props.rs:21]()`.
- `constraints`: Defines horizontal and vertical constraint mappings `[crates/engine/src/cmd/props.rs:22]()`.

REST JSON export/import pipelines map these structures via `crates/format/src/rest/props.rs`, translating property enums such as `StrokeAlign`, `Sizing`, and `LayoutMode` into schema-compliant JSON payloads `[crates/format/src/rest/props.rs:1-10]()`.

Sources: `[crates/engine/src/cmd/props.rs:14-31]`, `[crates/format/src/rest/props.rs:1-12]()`

---

# Page: Text Engine

# Text Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/text.rs](crates/doc/src/text.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)
- [crates/engine/src/frame_label_tests.rs](crates/engine/src/frame_label_tests.rs)
- [crates/engine/src/text_metrics_local_tests.rs](crates/engine/src/text_metrics_local_tests.rs)
- [crates/engine/src/textedit.rs](crates/engine/src/textedit.rs)
- [crates/pathops/Cargo.toml](crates/pathops/Cargo.toml)
- [crates/render/src/fx.rs](crates/render/src/fx.rs)
- [crates/render/src/rtl_list_tests.rs](crates/render/src/rtl_list_tests.rs)
- [crates/text/Cargo.toml](crates/text/Cargo.toml)
- [crates/text/src/behaviour_tests.rs](crates/text/src/behaviour_tests.rs)
- [crates/text/src/fontdb.rs](crates/text/src/fontdb.rs)
- [crates/text/src/layout.rs](crates/text/src/layout.rs)
- [crates/text/src/lib.rs](crates/text/src/lib.rs)
- [crates/text/src/list_tests.rs](crates/text/src/list_tests.rs)
- [crates/text/src/metrics_tests.rs](crates/text/src/metrics_tests.rs)
- [crates/text/src/rtl_list_tests.rs](crates/text/src/rtl_list_tests.rs)
- [crates/text/src/tests.rs](crates/text/src/tests.rs)

</details>



## Purpose and Scope
The Text Engine (`crates/text` and text-related logic in `crates/engine` and `crates/doc`) handles all typographic operations within FigCraft. This includes embedded and system font management via `skrifa` and `harfrust`, text shaping, bidirectional layout, line breaking, metrics resolution (such as line height and letter spacing), caching mechanisms, on-canvas text editing sessions, list formatting, and IME pre-edit composition.

Sources: `[crates/text/src/lib.rs:1-12]()`, `[crates/text/Cargo.toml:1-18]()`

---

## 1. Font Database & Typography

The font database (`FontDb`) aggregates built-in assets from the optional `craft-fonts` build input with system-discovered fonts. Each loaded face is encapsulated in the `Face` struct, which tracks variation axes, named instances, character maps, and metrics (`upem`, ascent, descent, line gap, cap height, x height).

```mermaid
graph TD
    sub0["Font Input Sources"] -->|Embed| sub1["CRAFT_FONTS"]
    sub0 -->|Scan| sub2["system_fonts"]
    sub1 --> sub3["Face struct"]
    sub2 --> sub3
    sub3 --> sub4["FontDb"]
    
    classDef default stroke:#000,fill:none;
```
*Diagram 1: Font Database & Face Resolution Flow linking conceptual font sources to `Face` and `FontDb` code entities.*

Sources: `[crates/text/src/fontdb.rs:1-118]()`

---

## 2. Text Shaping, Layout & Caching

The layout engine converts `TextData` structures into positioned glyphs, line metadata, and decoration bounding boxes (`Decoration`). It integrates HarfBuzz/HarfRust for text shaping and `unicode-bidi` for paragraph-level bidirectional reordering.

```mermaid
graph TD
    TextInput["TextData Document Node"] -->|fingerprint| CacheLookup["LayoutCache lookup"]
    CacheLookup -->|Miss| ShapePass["harfrust shaping & bidi"]
    ShapePass --> LineBreak["breaks and wrapping"]
    LineBreak --> BuildLayout["TextLayout output"]
    BuildLayout --> CacheStore["LayoutCache store"]
    CacheLookup -->|Hit| ReturnCached["Arc<TextLayout>"]

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Text Layout Pipeline linking `TextData` inputs through cache layers and shaping algorithms to `TextLayout` and `Glyph` code entities.*

Layout outputs are cached globally via `LayoutCache` using a lightweight fingerprint mechanism combined with full structural equality checks.

Sources: `[crates/text/src/lib.rs:25-107]`, `[crates/text/src/layout.rs:1-180]()`

---

## 3. Metrics, Line Height & Auto-Size

Text metrics adhere strictly to design tool specifications. Line heights can be specified as `Auto`, whole pixel amounts, or percentages via `LineHeight`. Letter spacing operates exclusively between adjacent glyphs on a per-gap basis.

- **`LineHeight` Resolution**: `LineHeight::resolve` calculates the total line height in pixels based on the font size and natural metrics ratio. Whole pixel clamping rules apply (`whole_px`).
- **`TextAutoResize` Modes**: 
  - `WidthAndHeight`: Auto width/height where paragraphs form single un-wrapped lines.
  - `Height`: Fixed width with vertical height expansion.
  - `None`: Fixed bounding box.
  - `Truncate`: Fixed bounding box with overflow truncation.

Sources: `[crates/doc/src/text.rs:6-186]`, `[crates/text/src/lib.rs:109-144]()`, `[crates/text/src/layout.rs:183-198]()`

---

## 4. Text Editing Sessions & IME

On-canvas text editing is managed via interactive sessions anchored in the engine state. When editing starts, a single session transaction is opened. Edits modify the underlying `TextData` structure and trigger a `normalize` pass.

- **Session Initialization**: `textedit::begin` registers a `TextEdit` state containing the active node ID, caret position, and anchor selection.
- **Insertion and Normalization**: `textedit::insert` normalizes line endings (`\r\n`, `\r` to `\n`), strips unauthorized control characters, and handles list initiation shortcuts (e.g., typing `- `, `* `, or `1. ` at paragraph starts).
- **Undo Integration**: An editing session commits as a single undo step when editing concludes via `textedit::end`. Empty newly created text boxes are automatically removed and purged from history.

Sources: `[crates/engine/src/textedit.rs:1-80]`, `[crates/engine/src/cmd/text.rs:1-61]()`

---

# Page: Components, Styles & Variables

# Components, Styles & Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/collab/src/entry_ids_tests.rs](crates/collab/src/entry_ids_tests.rs)
- [crates/doc/src/colors_tests.rs](crates/doc/src/colors_tests.rs)
- [crates/doc/src/ids_tests.rs](crates/doc/src/ids_tests.rs)
- [crates/doc/src/styles.rs](crates/doc/src/styles.rs)
- [crates/engine/src/cmd/component.rs](crates/engine/src/cmd/component.rs)
- [crates/engine/src/cmd/library.rs](crates/engine/src/cmd/library.rs)
- [crates/engine/src/cmd/lists.rs](crates/engine/src/cmd/lists.rs)
- [crates/engine/src/cmd/styles.rs](crates/engine/src/cmd/styles.rs)
- [crates/engine/src/cmd/variables.rs](crates/engine/src/cmd/variables.rs)
- [crates/engine/src/components.rs](crates/engine/src/components.rs)
- [crates/engine/src/components_tests.rs](crates/engine/src/components_tests.rs)
- [crates/engine/src/drop.rs](crates/engine/src/drop.rs)
- [crates/engine/src/hide_publishing_tests.rs](crates/engine/src/hide_publishing_tests.rs)
- [crates/engine/src/library.rs](crates/engine/src/library.rs)
- [crates/engine/src/synthetic_ds.rs](crates/engine/src/synthetic_ds.rs)
- [crates/engine/src/variable_tests.rs](crates/engine/src/variable_tests.rs)
- [crates/ui-egui/locales/en.toml](crates/ui-egui/locales/en.toml)
- [crates/ui-egui/locales/es.toml](crates/ui-egui/locales/es.toml)
- [crates/ui-egui/src/assets_panel.rs](crates/ui-egui/src/assets_panel.rs)
- [crates/ui-egui/src/component_panel.rs](crates/ui-egui/src/component_panel.rs)
- [crates/ui-egui/src/section_panel.rs](crates/ui-egui/src/section_panel.rs)
- [crates/ui-egui/src/style_picker.rs](crates/ui-egui/src/style_picker.rs)
- [crates/ui-egui/src/style_picker_tests.rs](crates/ui-egui/src/style_picker_tests.rs)
- [crates/ui-egui/src/typography.rs](crates/ui-egui/src/typography.rs)
- [docs/components-parity.md](docs/components-parity.md)

</details>



## Purpose and Scope
This section details the implementation of design systems architecture within FigCraft (`crates/engine` and `crates/doc`). It covers the component-instance hierarchy, variant sets, property definitions, fine-grained override preservation rules, local and library-backed styles (paint, text, effect, grid), variable collections, multi-mode binding systems, and team library publishing/synchronization.

Sources:
- `crates/engine/src/components.rs` [1-32]()
- `crates/engine/src/library.rs` [1-13]()
- `docs/components-parity.md` [1-44]()

---

## Component, Instance & Variant Architecture
Components act as masters from which instances inherit layers, styles, and structural layouts. When an instance is created via `instance.create`, its child nodes mirror the main component's nodes, tracking their origin via `source` pointers [crates/engine/src/components.rs:3-5]().

Component sets group multiple variants using key-value pair identifiers (e.g., `Type=Primary, State=Hover`). Component properties (`PropDef`) support booleans, text strings, instance swaps, and slots [crates/engine/src/components.rs:6-10]().

```mermaid
graph TD
    subcode ["Natural Language & Code Mapping"]
        MainComp["Main Component Node"]:::node -->|NodeKind::Component| CodeComp["NodeKind::Component { props, description }"]
        Instance["Design Instance"]:::node -->|NodeKind::Instance| CodeInst["NodeKind::Instance { component, props }"]
        VariantSet["Component Set"]:::node -->|NodeKind::ComponentSet| CodeSet["NodeKind::ComponentSet { description }"]
        Slot["Auto Layout Slot"]:::node -->|prop_refs['slot']| CodeSlot["NodeKind::Frame with SLOT property"]
    end

    classDef node fill:none,stroke:none;
```
Sources:
- `crates/engine/src/components.rs` [33-135]()
- `crates/engine/src/cmd/component.rs` [40-152]()

---

## Override Preservation and Structural Rules
When a main component changes, instances synchronize while preserving local customizations. Customizations are tracked via explicit override groups (`OVERRIDE_GROUPS`), including `fills`, `strokes`, `effects`, `opacity`, `visible`, `name`, `corners`, `characters`, `textStyle`, `padding`, `gap`, `alignment`, `grids`, `exports`, `interactions`, `component`, `props`, and `slot` [crates/engine/src/components.rs:41-65]().

Instances forbid structural alterations (adding, removing, or reordering layers internally) outside of designated **slots**. A slot is a frame within a main component bound to a slot property (`prop_refs["slot"]`), allowing instances to host unique contents while retaining master behaviors [crates/engine/src/components.rs:25-31]().

```mermaid
sequenceDiagram
    participant Editor as "Session / Engine"
    participant Main as "Main Component"
    participant Inst as "Instance Copy"

    Editor->>Main: "node.set (modify background fill)"
    Main->>Inst: "Sync pass triggers rebuild"
    Note over Inst: "Check overrides (fills)"
    alt Group 'fills' Overridden Locally
        Inst->>Inst: "Preserve local fill override"
    else No Local Override
        Inst->>Inst: "Update fill from Main component"
    end
```
Sources:
- `crates/engine/src/components.rs` [1-169]()
- `crates/engine/src/components_tests.rs` [58-138]()

---

## Styles, Folders & Bindings
FigCraft manages styles for paints, text attributes, effects, and layout grids via `Style` and `StyleKind` structures [crates/engine/src/cmd/styles.rs:1-12](). 

Styles support folder hierarchies delimited by slashes (e.g., `Brand/Blog`) managed through `style.move` and `style.renameFolder` [crates/engine/src/cmd/styles.rs:59-71](). Variables can be bound directly to style properties via `style.bind` (e.g., binding a color variable to a paint style's color stop) [crates/engine/src/cmd/styles.rs:51-56](). When a style is edited, all nodes referencing that style update dynamically, while unlinking a style preserves the computed local values [crates/engine/src/cmd/styles.rs:72-100]().

Sources:
- `crates/engine/src/cmd/styles.rs` [1-111]()
- `crates/ui-egui/src/style_picker.rs` [1-50]()

---

## Variables, Collections and Modes
Design tokens and dynamic parameters are maintained through `Collection` instances containing lists of `Mode` definitions and typed variables (`Color`, `Number`, `String`, `Boolean`) [crates/engine/src/cmd/variables.rs:1-30]().

```mermaid
graph TD
    subcode ["Variable Resolution System"]
        Coll["Collection (CollectionId)"]:::node -->|contains| ModeList["Modes (Light, Dark, etc.)"]:::node
        Coll -->|contains| VarDef["VariableDefinition (Color/Number/String/Boolean)"]:::node
        VarDef -->|resolves via| ActiveMode["Active Session Mode Context"]:::node
        ActiveMode -->|binds to property| NodeProp["Node Property Field (e.g. width, fill, opacity)"]:::node
    end

    classDef node fill:none,stroke:none;
```
Values can be overridden per mode using commands like `variable.set` with a specified mode parameter [crates/engine/src/variable_tests.rs:21-26](). Scopes govern where variables appear in UI pickers, and deleting collections safely unbinds dependent layers without wiping their resolved values [docs/components-parity.md:64-68]().

Sources:
- `crates/engine/src/cmd/variables.rs` [1-100]()
- `crates/engine/src/variable_tests.rs` [1-84]()

---

## Team Libraries & Publishing
Files can be published as local libraries (`crates/engine/src/library.rs`). Publishing compiles a snapshot of selected components, component sets, styles, and variable collections along with their transitive dependencies (`closure`) [crates/engine/src/library.rs:113-135]().

Assets, styles, and variables imported from libraries are treated as read-only (`READ_ONLY`) within consuming files [crates/engine/src/library.rs:25-35](). Background refresh checks coordinate updates, allowing teams to pull newer library versions while preserving local overrides and supporting library swapping [docs/components-parity.md:45-55]().

Sources:
- `crates/engine/src/library.rs` [1-151]()
- `crates/ui-egui/src/assets_panel.rs` [1-53]()

---

# Page: Rendering & Export

# Rendering & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/format/src/fig/assets_tests.rs](crates/format/src/fig/assets_tests.rs)
- [crates/format/src/fig/export.rs](crates/format/src/fig/export.rs)
- [crates/format/src/fig/map.rs](crates/format/src/fig/map.rs)
- [crates/format/src/rest/mod.rs](crates/format/src/rest/mod.rs)
- [crates/pdf/src/draw.rs](crates/pdf/src/draw.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/raster.rs](crates/pdf/src/raster.rs)
- [crates/render/src/backdrop.rs](crates/render/src/backdrop.rs)
- [crates/render/src/draw.rs](crates/render/src/draw.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/shadow.rs](crates/render/src/shadow.rs)
- [crates/svg/src/lib.rs](crates/svg/src/lib.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)

</details>



The Rendering & Export subsystem is responsible for translating the document scene graph into visual pixels on screen via CPU-driven rasterization, serializing vector graphics to standard interchange formats (SVG, PDF), and persisting documents into native archive formats (`.figcraft`, `.fig`, and REST JSON). 

All rendering pipelines are engineered to run identically across desktop platforms, web assemblies, and headless test suites by avoiding platform-specific GPU APIs in core layout rendering.

Sources: [crates/render/src/lib.rs:1-5](), [crates/svg/src/lib.rs:1-18](), [crates/pdf/src/lib.rs:1-34]()

---

## Architecture to Code Entity Mapping

The following diagram bridges the high-level rendering and export concepts to their underlying Rust module and function implementations across the workspace.

Title: "Rendering and Export Architecture Mapping"
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        ViewRender["Interactive Canvas View"]
        PDFExport["PDF Document Generation"]
        SVGExport["Vector SVG Output"]
        FigImport["Figma .fig Parsing"]
    end

    subgraph CodeSpace["Code Entity Space"]
        RenderView["crates/render::render_view\n[crates/render/src/lib.rs:101-114]"]
        ExportPDF["crates/pdf::export_pdf\n[crates/pdf/src/lib.rs:83-86]"]
        SvgModule["crates/svg\n[crates/svg/src/lib.rs:1-22]"]
        FormatMod["crates/format::rest::try_import\n[crates/format/src/rest/mod.rs:109-111]"]
    end

    ViewRender --> RenderView
    PDFExport --> ExportPDF
    SVGExport --> SvgModule
    FigImport --> FormatMod
```
Sources: [crates/render/src/lib.rs:101-114](), [crates/pdf/src/lib.rs:83-86](), [crates/svg/src/lib.rs:1-22](), [crates/format/src/rest/mod.rs:109-111]()

---

## 4.1 Raster Renderer

The raster renderer resides in `crates/render` and utilizes `tiny-skia` to rasterize document trees into premultiplied RGBA pixmaps. It handles draw pipelines, complex paint styles (solid, linear, radial, angular, and image fills), shadows, backdrop blurs, and color management entirely on the CPU. 

The primary entry point for drawing viewport regions is `render_view`, which accepts a `Document`, a page `NodeId`, a `View` descriptor (origin and scale), and rendering `Options` [crates/render/src/lib.rs:31-40, 101-114].

For details, see [Raster Renderer](#4.1).

Sources: [crates/render/src/lib.rs:1-114]()

---

## 4.2 Render Performance: LOD, Bands & Retained Scene

To maintain high frame rates during interactive panning and zooming, the rendering subsystem implements Level-of-Detail (LOD) approximations, parallel horizontal banding via Rayon, and a retained scene cache (`Retained`, `Work`) managed on a dedicated UI worker thread. Banding divides large viewport renders into overlapping horizontal strips to parallelize CPU utilization without introducing visual artifacts at band boundaries.

For details, see [Render Performance: LOD, Bands & Retained Scene](#4.2).

Sources: [crates/render/src/lib.rs:100-158](), [crates/render/src/retained.rs]()

---

## 4.3 SVG & PDF Backends

Vector export pipelines are split across `crates/svg` and `crates/pdf`. The SVG backend produces compliant SVG markup using `SvgOptions`, retaining vector paths where possible while embedding raster fallbacks for complex filters like glass, progressive blur, or noise. The PDF backend uses `krilla` to generate precise page-vector descriptions while embedding true subset fonts for searchable text and handling multi-page layouts and print configurations.

For details, see [SVG & PDF Backends](#4.3).

Sources: [crates/svg/src/lib.rs:38-54](), [crates/pdf/src/lib.rs:44-63]()

---

## File Format & Serialization Flow

Title: "Document Serialization and Interchange Data Flow"
```mermaid
graph TD
    subgraph Inputs["Interchange Inputs"]
        FigFile[".fig Archive File"]
        RestJSON["REST API JSON"]
    end

    subgraph Formats["crates/format Module"]
        KiwiParser["crates/format/src/fig/map.rs\n[crates/format/src/map.rs:30-51]"]
        RestImporter["crates/format/src/rest\n[crates/format/src/rest/mod.rs:133-136]"]
    end

    subgraph Native["Native Storage"]
        NativeArchive["crates/format (.figcraft)\n[docs/file-format-parity.md:23]"]
    end

    subgraph DocumentModel["Engine Core"]
        Doc["figcraft_doc::Document"]
    end

    FigFile --> KiwiParser --> Doc
    RestJSON --> RestImporter --> Doc
    Doc --> NativeArchive
```
Sources: [crates/format/src/fig/map.rs:30-51](), [crates/format/src/rest/mod.rs:133-136](), [docs/file-format-parity.md:20-24]()

---

## 4.4 File Formats: .figcraft, .fig and REST JSON

Document persistence and round-tripping are handled by `crates/format`. The native `.figcraft` format is an uncompressed or zipped archive containing `document.json` and associated media assets, optimized for fast streaming and recovery [docs/file-format-parity.md:23]. Interoperability with Figma ecosystem files is achieved via a best-effort Kiwi binary decoder for `.fig` files [crates/format/src/fig/map.rs:30-51] and standard REST API JSON ingestion [crates/format/src/rest/mod.rs:1-15].

For details, see [File Formats: .figcraft, .fig and REST JSON](#4.4).

Sources: [crates/format/src/fig/map.rs:30-51](), [crates/format/src/rest/mod.rs:1-15](), [docs/file-format-parity.md:20-25]()

---

# Page: Raster Renderer

# Raster Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/src/lib.rs](crates/color/src/lib.rs)
- [crates/color/src/tests.rs](crates/color/src/tests.rs)
- [crates/pdf/src/draw.rs](crates/pdf/src/draw.rs)
- [crates/pdf/src/group_effects_tests.rs](crates/pdf/src/group_effects_tests.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/raster.rs](crates/pdf/src/raster.rs)
- [crates/render/Cargo.toml](crates/render/Cargo.toml)
- [crates/render/src/backdrop.rs](crates/render/src/backdrop.rs)
- [crates/render/src/draw.rs](crates/render/src/draw.rs)
- [crates/render/src/group_effects_tests.rs](crates/render/src/group_effects_tests.rs)
- [crates/render/src/images.rs](crates/render/src/images.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/paint.rs](crates/render/src/paint.rs)
- [crates/render/src/shadow.rs](crates/render/src/shadow.rs)
- [crates/render/src/tests.rs](crates/render/src/tests.rs)
- [crates/svg/src/group_effects_tests.rs](crates/svg/src/group_effects_tests.rs)
- [crates/svg/src/lib.rs](crates/svg/src/lib.rs)

</details>



## Purpose and Scope

The `render` crate (`crates/render`) provides a clean-room, platform-agnostic CPU rendering engine for FigCraft using `tiny-skia` [crates/render/src/lib.rs:1-6](). It is responsible for rasterizing documents, pages, and individual nodes into premultiplied RGBA pixmaps (`Pixmap`) for the canvas display, UI thumbnail previews, and exports. Because everything runs on the CPU, rendering behavior is bit-for-bit identical across desktop, test suites, and web browsers (`wasm32`).

---

## Architecture & Core Data Structures

Rendering operations are configured using two primary structures: [`View`](), which defines the viewport rectangle, scaling factor, and pixel dimensions [crates/render/src/lib.rs:32-40](), and [`Options`](), which configures backgrounds, outline modes, layer skipping, solo isolation views, and level-of-detail (LOD) previews [crates/render/src/lib.rs:63-80]().

```mermaid
graph TD
    subgraph "Input Domain"
      Doc["Document"]
      Page["NodeId (Page)"]
      V["View"]
      O["Options"]
    end

    subgraph "crates/render/src/lib.rs"
      RV["render_view"]
      RB["render_bands"]
      RVS["render_view_single"]
    end

    subgraph "crates/render/src/draw.rs"
      Ctx["Ctx struct"]
    end

    subgraph "Output"
      Pixmap["tiny_skia::Pixmap"]
    end

    Doc --> RV
    Page --> RV
    V --> RV
    O --> RV
    RV -->|Multi-threaded| RB
    RV -->|Single-threaded| RVS
    RB --> RVS
    RVS --> Ctx
    Ctx --> Pixmap

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [crates/render/src/lib.rs:31-80](), [crates/render/src/lib.rs:100-161](), [crates/render/src/draw.rs:17-36]()*

### Parallel Banding & View Rendering
On non-wasm32 targets, [`render_view`] splits large viewports into horizontal bands processed in parallel via Rayon [crates/render/src/lib.rs:100-112](). 

[`render_bands`] calculates overlap heights dynamically based on the maximum backdrop blur radius present in the document (`backdrop_reach`) [crates/render/src/lib.rs:93-98]() to ensure background blurs never clip artifacts at band boundaries [crates/render/src/lib.rs:121-158](). If a blur exceeds the band height, it gracefully falls back to single-threaded execution via [`render_view_single`] [crates/render/src/lib.rs:117-120]().

Sources: [crates/render/src/lib.rs:31-161]()

---

## Scene Recursion & Draw Pipeline

Scene graph traversal and recursive node rendering are managed in `crates/render/src/draw.rs`. The [`Ctx`] structure passes rendering context down the node tree, tracking scale, outline settings, skipped nodes, animation time, and active backdrop isolation surfaces (`Under`) [crates/render/src/draw.rs:17-36]().

Vector shapes are converted from Kurbo paths (`BezPath`) into `tiny-skia` paths using [`ts_path`] [crates/render/src/draw.rs:44-57](). Fills are applied sequentially via [`fill_with`], handling standard blend modes as well as special composite modes like `PlusDarker` [crates/render/src/draw.rs:59-79]().

```mermaid
graph TD
    subgraph "crates/render/src/draw.rs"
      Bez["BezPath (Kurbo)"] --> TSP["ts_path"]
      TSP --> TSPath["tiny_skia::Path"]
      Node["Node & NodeKind"] --> SA["stroke_area"]
      SA --> TSPath
      TSPath --> FW["fill_with"]
      FW --> Prep["prepare_at (Paints)"]
      Prep --> Comp["composite (Blend Modes)"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [crates/render/src/draw.rs:44-79](), [crates/render/src/draw.rs:100-108]()*

Complex strokes (such as inside/outside alignments or per-side rectangle borders) are computed and cached via [`stroke_area`] to avoid redundant path calculations [crates/render/src/draw.rs:100-147]().

Sources: [crates/render/src/draw.rs:1-149]()

---

## Paint Processing & Color Management

Paints (fills and strokes) are compiled into shaders or patterns using functions in `crates/render/src/paint.rs` [crates/render/src/paint.rs:1-76]().

### Paint Preparation
The [`prepare`] and [`prepare_at`] functions inspect [`PaintKind`] and map them to tiny-skia abstractions [crates/render/src/paint.rs:97-102]():
- **Solid Colors**: Mapped to `Shader::SolidColor` [crates/render/src/paint.rs:108-111]().
- **Gradients**: Linear, radial, and angular gradients map directly to tiny-skia shader types [crates/render/src/paint.rs:115-122](). Diamond gradients are dynamically generated into a 256×256 pixmap and wrapped in a [`Prepared::Pattern`] [crates/render/src/paint.rs:123-134]().
- **Images & Patterns**: Decoded image bytes are retrieved via `crates/render/src/images` and transformed [crates/render/src/paint.rs:138-145](). Tiled image scales utilize `SpreadMode::Repeat` [crates/render/src/paint.rs:146-148]().

### Color Management
Colors are represented as non-premultiplied sRGB floats via `figcraft_color::Color` [crates/color/src/lib.rs:19-28]() and managed alongside document color profiles (`ColorProfile`) to support accurate sRGB and Display P3 color spaces.

Sources: [crates/render/src/paint.rs:1-148](), [crates/color/src/lib.rs:1-28]()

---

## Shadows and Spread Processing

Shadow effects (drop shadows and inner shadows) are processed in `crates/render/src/shadow.rs` [crates/render/src/shadow.rs:1-10]().

### Spread and Silhouette Computation
The spread property expands or contracts shadow outlines [crates/render/src/shadow.rs:1-4](). [`silhouette`] extracts visible fill outlines and stroke areas for node types that support exact vector-based shadow casting [crates/render/src/shadow.rs:31-69](). 

When `spread != 0`, [`spread_alpha`] constructs shadow hulls by stroking path outlines with mitered joins and applying fill or clear operations [crates/render/src/shadow.rs:111-136](). Caching mechanisms (`band_cache`) memoize stroke bands to optimize performance during zooming and panning [crates/render/src/shadow.rs:72-103]().

Sources: [crates/render/src/shadow.rs:1-136]()

---

## Backdrop Blur and Glass

Background blurs and frosted glass effects require sampling what has already been drawn *behind* a given layer on the active rendering surface [crates/render/src/backdrop.rs:1-11]().

```mermaid
graph TD
    subgraph "crates/render/src/backdrop.rs"
      UnderStruct["Under (Surface Stack)"] --> CopyRect["copy_rect"]
      CopyRect --> Onto["onto (Composite over Under)"]
      Onto --> ApplyBlur["blur::apply (BackgroundBlur)"]
      ApplyBlur --> FinalFx["effects (Blurs & Glass Pixmap)"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [crates/render/src/backdrop.rs:23-94](), [crates/render/src/backdrop.rs:128-138]()*

### The Surface Stack (`Under`)
As the renderer descends through nested groups, clipping frames, and isolated layers, an [`Under`] linked list tracks parent surfaces, transformation origins, opacity, blend modes, and clipping masks [crates/render/src/backdrop.rs:23-38](). 

The [`backdrop`] function extracts the exact pixel region beneath a node [crates/render/src/backdrop.rs:65-68](), merging it recursively through [`onto`] [crates/render/src/backdrop.rs:78-94](). The resulting buffer is then processed by [`effects`] to apply background blurring or glass refractions before the node's own content is drawn [crates/render/src/backdrop.rs:128-138]().

Sources: [crates/render/src/backdrop.rs:1-138]()

---

# Page: Render Performance: LOD, Bands & Retained Scene

# Render Performance: LOD, Bands & Retained Scene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/gesture_preview_tests.rs](crates/engine/src/gesture_preview_tests.rs)
- [crates/engine/src/retained_walk_tests.rs](crates/engine/src/retained_walk_tests.rs)
- [crates/render/src/band_tests.rs](crates/render/src/band_tests.rs)
- [crates/render/src/lod.rs](crates/render/src/lod.rs)
- [crates/render/src/lod_tests.rs](crates/render/src/lod_tests.rs)
- [crates/render/src/retained.rs](crates/render/src/retained.rs)
- [crates/render/src/retained_edit_tests.rs](crates/render/src/retained_edit_tests.rs)
- [crates/render/src/retained_tests.rs](crates/render/src/retained_tests.rs)
- [crates/ui-egui/src/canvas_drag_tests.rs](crates/ui-egui/src/canvas_drag_tests.rs)
- [crates/ui-egui/src/render_worker.rs](crates/ui-egui/src/render_worker.rs)

</details>



## Purpose and Scope

This page documents the performance optimizations implemented in the `figcraft_render` crate and the `ui-egui` frontend shell. These systems ensure that canvas interaction remains responsive (targeting 60 FPS during pans, zooms, and interactive drags) even when rendering documents containing tens of thousands of layers. Specifically, this page covers Level-of-Detail (LOD) approximations, parallel strip banding, retained scene delta caching, and the dedicated UI render worker thread.

Sources: [`crates/render/src/lod.rs:1-16`](), [`crates/render/src/retained.rs:1-8`](), [`crates/ui-egui/src/render_worker.rs:1-6`]().

---

## Level-of-Detail (LOD) Subsystem

When zooming out beyond specific thresholds, precise path rendering, stroke evaluation, and glyph shaping become computationally redundant because sub-pixel details are imperceptible to the user. The LOD subsystem (implemented in `crates/render/src/lod.rs`) introduces fast approximation passes when `Options::lod` is enabled.

### Thresholds and Heuristics

The engine enforces several spatial and dimensional boundaries to switch between exact rendering and approximations:
- **`MAX_SCALE` (`0.5`)**: Views zoomed out further than $0.5$ device pixels per unit utilize LOD [crates/render/src/lod.rs:24-26](). Closer views and exports always render exact details [crates/render/src/lod.rs:13-15]().
- **`TINY_PX` (`2.0`)**: Subtrees whose total bounded region paints into fewer than $2.0$ device pixels each way are *splatted* [crates/render/src/lod.rs:5-7, 27-28](). Splatting aggregates visible layer paints into an average color weighted by bounding coverage (box filter), bypassing vector path tessellation and effect calculation.
- **`GREEK_PX` (`4.0`)**: Text nodes whose largest font size multiplied by the current scale falls below $4.0$ device pixels are *greeked* [crates/render/src/lod.rs:8-10, 29-30](). Greeking replaces character glyph runs with a solid horizontal bar (`BAR_HEIGHT`, `LINE_BAR`) approximating text ink density (`TEXT_INK`) [crates/render/src/lod.rs:31-37]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["Options::lod"] --> B["render::lod::MAX_SCALE"]
    B --> C["lod::splattable"]
    B --> D["lod::greeked"]
    C --> E["Splat (Box Filter)"]
    D --> F["Greeked Text Bar"]
    
    style A fill:#none,stroke:#000
    style B fill:#none,stroke:#000
    style C fill:#none,stroke:#000
    style D fill:#none,stroke:#000
    style E fill:#none,stroke:#000
    style F fill:#none,stroke:#000
```
*Figure 1: LOD Decision Flow and Code Mapping*

Sources: [`crates/render/src/lod.rs:1-43`](), [`crates/render/src/lod_tests.rs:1-129`]().

---

## Retained Scene Caching & Patching

To avoid full re-rasterization during minor pans and local node transformations, `figcraft_render` implements a retained frame cache via the `Retained` structure (`crates/render/src/retained.rs`). 

### The `Work` Pipeline

When `Retained::render()` is invoked, it evaluates structural, document, font, and view parameters against the cached `Frame` [crates/render/src/retained.rs:142-168](). It returns a `Work` enum indicating the execution path taken:
- `Work::Reused`: No modifications occurred; the previous image is presented directly [crates/render/src/retained.rs:18-21]().
- `Work::Partial`: Minor modifications (such as canvas pans uncovering margin strips or isolated node edits) triggered localized patch rendering [crates/render/src/retained.rs:22-26]().
- `Work::Full`: Structural changes, zoom modifications, color profile migrations, or layout recalculations forced a complete view re-render [crates/render/src/retained.rs:27-29]().

### Pixel Snapping and Sensitive Areas

Views are snapped to whole device pixels (`snap()`) to ensure that pans translate by exact integer pixel offsets [crates/render/src/retained.rs:89-104](). Edits inside complex hierarchies are evaluated against sensitive regions (`sensitive()`), which track elements dependent on global backdrops or layer bounds (such as `EffectKind::BackgroundBlur` and pattern fill sources) [crates/render/src/retained.rs:69-82]().

Sources: [`crates/render/src/retained.rs:1-171`](), [`crates/render/src/retained_tests.rs:1-115`]().

---

## Parallel Rendering Bands

For complex scenes without wide-reaching backdrop dependencies, the renderer can split views into parallel execution bands. Banded rendering distributes row ranges across worker threads. 

### Avoiding Band Artifacts

Effects that inspect neighboring pixels outside a band's direct row boundary—such as inner shadows (`EffectKind::InnerShadow`) and backdrop blurs (`EffectKind::BackgroundBlur`)—introduce potential visual seams. `figcraft_render` restricts banding or pads sampling regions to ensure that band edges do not exhibit rasterization artifacts or color discrepancies compared to single-piece rendering (`render_view_single`) [crates/render/src/band_tests.rs:1-92]().

```mermaid
graph TD
    subband ["Banded Pipeline Space"]
    A["ViewRegion"] --> B["render_bands"]
    B --> C["BandPartition"]
    C --> D1["ThreadWorker_RowBand1"]
    C --> D2["ThreadWorker_RowBand2"]
    D1 --> E["StitchAndCompose"]
    D2 --> E
    E --> F["PixmapOutput"]

    style A fill:#none,stroke:#000
    style B fill:#none,stroke:#000
    style C fill:#none,stroke:#000
    style D1 fill:#none,stroke:#000
    style D2 fill:#none,stroke:#000
    style E fill:#none,stroke:#000
    style F fill:#none,stroke:#000
```
*Figure 2: Parallel Band Partitioning Architecture*

Sources: [`crates/render/src/band_tests.rs:1-128`]().

---

## UI Render Worker Thread

On desktop platforms, canvas rendering executes on a dedicated background thread to prevent blocking the `egui` UI message loop. This is orchestrated by the `Worker` structure in `crates/ui-egui/src/render_worker.rs`.

### Job Queueing and Newest-Wins Strategy

When user interactions (such as rapid drags or continuous panning) produce multiple rendering requests per second, the worker thread drops intermediate outdated jobs in favor of the newest submission (`try_recv` draining loop) [crates/ui-egui/src/render_worker.rs:109-112]().

```mermaid
graph TD
    subworker ["Worker Thread Architecture"]
    A["UiState::update"] -->| "Submit Job" | B["Worker::submit"]
    B --> C["std::sync::mpsc::Sender"]
    C --> D["figcraft-render Thread"]
    D -->| "Drain Older Jobs" | E["Retained::render"]
    E --> F["screen_image"]
    F -->| "Send Done" | G["Worker::poll"]
    G --> H["egui::TextureManager"]

    style A fill:#none,stroke:#000
    style B fill:#none,stroke:#000
    style C fill:#none,stroke:#000
    style D fill:#none,stroke:#000
    style E fill:#none,stroke:#000
    style F fill:#none,stroke:#000
    style G fill:#none,stroke:#000
    style H fill:#none,stroke:#000
```
*Figure 3: Asynchronous Render Worker Data Flow*

### Platform Conditional Compilation

- **Desktop (`not(target_arch = "wasm32")`)**: Spawns a dedicated thread named `"figcraft-render"` utilizing `std::sync::mpsc` channels and atomic sequence tracking (`finished: Arc<AtomicU64>`) [crates/render/src/render_worker.rs:86-130](). Panic handling ensures poisoned retained states are cleared via `retained.clear()` [crates/render/src/render_worker.rs:113-121]().
- **Web (`target_arch = "wasm32")`**: Falls back to an inline synchronous model holding a `pending: Option<Job>` queue processed directly during frame polling due to single-threaded WebAssembly constraints [crates/render/src/render_worker.rs:158-179]().

Sources: [`crates/ui-egui/src/render_worker.rs:1-185`](), [`crates/ui-egui/src/canvas_drag_tests.rs:1-61`]().

---

# Page: SVG & PDF Backends

# SVG & PDF Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pdf/src/draw.rs](crates/pdf/src/draw.rs)
- [crates/pdf/src/group_effects_tests.rs](crates/pdf/src/group_effects_tests.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/raster.rs](crates/pdf/src/raster.rs)
- [crates/render/src/backdrop.rs](crates/render/src/backdrop.rs)
- [crates/render/src/draw.rs](crates/render/src/draw.rs)
- [crates/render/src/group_effects_tests.rs](crates/render/src/group_effects_tests.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/shadow.rs](crates/render/src/shadow.rs)
- [crates/svg/src/group_effects_tests.rs](crates/svg/src/group_effects_tests.rs)
- [crates/svg/src/lib.rs](crates/svg/src/lib.rs)

</details>



## Purpose and Scope
This page details the vector export implementations located in `crates/svg` and `crates/pdf`. It explains how FigCraft converts internal scene graph nodes, styles, text, and effects into standard SVG markup and PDF streams using `krilla`. It also covers rasterized fallback mechanisms, handling of complex paint types (such as angular/diamond gradients), effect groups, and shadow/backdrop compositing.

---

## 1. Architecture & Export Pipeline Overview

The export system translates a `Document` node hierarchy into either Scalable Vector Graphics (SVG) or Portable Document Format (PDF). Both backends mirror the rendering pipeline found in `crates/render`, preserving vector geometry where possible and falling back to embedded raster images (`tiny-skia` pixmaps) for complex effects like background blurs, layer blurs, noise, and textures.

```mermaid
graph TD
    Doc["Document"] --> SvgExport["export_svg(doc, nodes, opts)"]
    Doc --> PdfExport["export_groups(doc, groups, opts)"]
    
    SvgExport --> WStruct["W struct (crates/svg/src/lib.rs)"]
    WStruct --> SvgMarkup["SVG String Output"]
    
    PdfExport --> ExporterStruct["Exporter struct (crates/pdf/src/draw.rs)"]
    ExporterStruct --> KrillaSurface["krilla::surface::Surface"]
    KrillaSurface --> PdfBytes["PDF Byte Vector"]

    subgraph Fallbacks
        RasterFall["tiny-skia / Raster Renderer"] --> SvgExport
        RasterFall --> PdfExport
    end
```
*Sources: `crates/svg/src/lib.rs:38-54`, `crates/pdf/src/lib.rs:83-132`*

---

## 2. SVG Export (`crates/svg`)

The SVG export backend is orchestrated by the `W` helper struct, which maintains document context, coordinate transformation matrices (`Affine`), and unique identifier tracking (`used_ids`) [crates/svg/src/lib.rs:56-74]().

### Key Mechanisms
* **Shape Paths**: Vector shapes are serialized into `<path>` elements using `path_d()`, which iterates over `BezPath` elements (`MoveTo`, `LineTo`, `QuadTo`, `CurveTo`, `ClosePath`) and formats coordinates with fixed precision [crates/svg/src/lib.rs:90-111]().
* **Strokes & Alignment**: Uniform strokes can be simplified into native SVG `stroke` attributes when `simplify_stroke` is enabled in `SvgOptions` [crates/svg/src/lib.rs:38-48](); otherwise, strokes are converted to filled outlines to preserve `Inside` and `Outside` stroke alignments.
* **Gradients & Paints**: Solid fills and linear/radial gradients map directly to SVG gradient defs. Angular and diamond gradients fall back to their first color or a raster pattern.
* **Embedded Effects & Backdrops**: Features that SVG filters cannot fully express—such as noise grains, background blurs, and glass effects—are rendered via `crates/render` views and embedded as base64-encoded PNG data URIs [crates/svg/src/lib.rs:12-16]().

```mermaid
graph TD
    NodeEval["Node Evaluation"] --> HasExact{"Vector Match?"}
    HasExact -- Yes --> NativeSvg["Native SVG Elements <path>, <rect>"]
    HasExact -- No --> RasterFallback["Embedded Raster Image (<image> data URI)"]
    
    NativeSvg --> SvgOutput["W output string"]
    RasterFallback --> SvgOutput
```
*Sources: `crates/svg/src/lib.rs:1-17`, `crates/svg/src/lib.rs:56-116`*

---

## 3. PDF Export (`crates/pdf`)

The PDF backend translates nodes into PDF surface operations using the `krilla` PDF generation library. The core traversal is managed by the `Exporter` struct in `crates/pdf/src/draw.rs` [crates/pdf/src/draw.rs:25-42]().

### Vector Retention and Fallbacks
* **Vector Geometry**: Shapes, booleans, vector networks, and frames use outlines generated by `node_outline` [crates/pdf/src/lib.rs:6-7]().
* **Strokes**: Strokes utilize `stroke_area` to guarantee exact per-side weights, dashes, arrow caps, and alignments [crates/pdf/src/lib.rs:8-10]().
* **Text & Fonts**: Real text is mapped to embedded subset fonts with glyph-by-glyph positioning from `crates/text`. If font embedding fails or glyphs lack source characters, the exporter automatically retries the entire export with outlined text [crates/pdf/src/lib.rs:14-18, 125-131]().
* **Print Settings**: Supports crop/bleed marks, `MediaBox`/`BleedBox`/`TrimBox` configuration, and CMYK color conversion via `PrintSettings` [crates/pdf/src/lib.rs:31-33, 44-57]().

```mermaid
graph TD
    PdfInput["export_groups(doc, groups, opts)"] --> CheckBounds["Validate Export Bounds"]
    CheckBounds --> RunWrite["write(doc, &pages, opts)"]
    RunWrite --> EmbedFonts{"Font Embedding Success?"}
    EmbedFonts -- Yes --> FinalPdf["Return PDF Byte Stream"]
    EmbedFonts -- No --> RetryOutline["Retry with outline_text = true"]
    RetryOutline --> FinalPdf
```
*Sources: `crates/pdf/src/lib.rs:83-132`, `crates/pdf/src/draw.rs:25-42`*

---

## 4. Effect Groups & Rasterized Fallbacks

When rendering complex effects on groups or nodes that lack an explicit independent outline (such as arbitrary `Group` nodes), both backends rely on the rendering engine's silhouette and backdrop logic [crates/render/src/shadow.rs:31-69, crates/render/src/backdrop.rs:65-94].

### Handling Group Effects
1. **Background Blurs & Glass**: Because groups do not form a single geometric path, background blurs evaluate what lies beneath the combined bounding box of all member layers using `backdrop_pixels` [crates/pdf/src/raster.rs:122-127].
2. **Shadows**: Drop shadows and inner shadows are computed via `Exporter::shadows()`, which builds a `Caster` and evaluates silhouette covers to render shadow bitmaps that are placed above or below vector content [crates/pdf/src/raster.rs:130-158, crates/render/src/shadow.rs:148-267].
3. **Whole-Node Rasterization**: Effects like layer blur, noise, and texture trigger `raster_node`, rendering the entire subtree into a pixmap surface before placement [crates/pdf/src/raster.rs:102-111].

```mermaid
graph TD
    NodeEffect["Node with Effects / Group"] --> CheckType{"Has Direct Silhouette?"}
    CheckType -- Yes --> VectorPath["Export Vector Path + SVG Filter / Krilla Effect"]
    CheckType -- No --> RenderFallback["Render Subtree via crates/render (raster_node)"]
    RenderFallback --> PlaceRaster["Place Raster Image (Raster struct) into Exporter Surface"]
```
*Sources: `crates/pdf/src/raster.rs:26-158`, `crates/render/src/backdrop.rs:114-138`, `crates/render/src/shadow.rs:31-69`*

---

# Page: File Formats: .figcraft, .fig and REST JSON

# File Formats: .figcraft, .fig and REST JSON

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/fig_export_assets_tests.rs](crates/engine/src/fig_export_assets_tests.rs)
- [crates/format/src/fig/assets_tests.rs](crates/format/src/fig/assets_tests.rs)
- [crates/format/src/fig/export.rs](crates/format/src/fig/export.rs)
- [crates/format/src/fig/export_tests.rs](crates/format/src/fig/export_tests.rs)
- [crates/format/src/fig/interop_tests.rs](crates/format/src/fig/interop_tests.rs)
- [crates/format/src/fig/kiwi.rs](crates/format/src/fig/kiwi.rs)
- [crates/format/src/fig/map.rs](crates/format/src/fig/map.rs)
- [crates/format/src/fig/mod.rs](crates/format/src/fig/mod.rs)
- [crates/format/src/fig/network.rs](crates/format/src/fig/network.rs)
- [crates/format/src/fig/tail_tests.rs](crates/format/src/fig/tail_tests.rs)
- [crates/format/src/fig/tests.rs](crates/format/src/fig/tests.rs)
- [crates/format/src/large_tests.rs](crates/format/src/large_tests.rs)
- [crates/format/src/library.rs](crates/format/src/library.rs)
- [crates/format/src/rest/mod.rs](crates/format/src/rest/mod.rs)
- [crates/format/src/rest/tests.rs](crates/format/src/rest/tests.rs)
- [crates/format/src/rest/text.rs](crates/format/src/rest/text.rs)
- [crates/format/src/rest/variables.rs](crates/format/src/rest/variables.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)

</details>



## Purpose and Scope

This section covers the serialization, deserialization, and interoperability pipelines implemented in the formatting crate (`crates/format`). It details the native archive format (`.figcraft`), the binary Kiwi-based Figma `.fig` import/export engine (`crates/format/src/fig`), the public REST API JSON parser (`crates/format/src/rest`), library asset management, and known parity gaps.

Sources: `crates/format/src/fig/mod.rs:1-14`, `docs/file-format-parity.md:1-25`

---

## Native Archive Format (`.figcraft`)

The native FigCraft document format (`.figcraft`) is structured as a standard ZIP archive containing a primary `document.json` stream along with an associated `images/` directory for binary assets (`docs/file-format-parity.md:23`). 

- **Streaming JSON**: The document root state is serialized to and deserialized from `document.json`, achieving high throughput (e.g., saving or loading 50,000 layers in under 0.2 seconds) (`docs/file-format-parity.md:23`).
- **Asset Storage**: Embedded assets (such as PNG, JPEG, and TIFF images) are stored by their cryptographic hashes within the `images/` folder inside the ZIP container.
- **Backward Compatibility**: Older `.figcraft` archives are fully supported through migration and normalization passes executed during document loading (`docs/file-format-parity.md:23`).

Sources: `docs/file-format-parity.md:23`, `crates/large_tests.rs:1-1`

---

## Kiwi-Based `.fig` Import and Export

Figma's native `.fig` file format is a ZIP archive containing `canvas.fig`, `meta.json`, an optional thumbnail, and binary assets under `images/` (`crates/format/src/fig/export.rs:4-8`, `crates/format/src/fig/mod.rs:1-13`). 

### Archive Structure & Decoding

`canvas.fig` begins with a 12-header block (`fig-` magic bytes, version number, and length-prefixed compressed chunks) (`crates/format/src/fig/mod.rs:4-9`, `crates/format/src/fig/mod.rs:142-150`). Each file embeds its own binary schema using the Kiwi format specification (`crates/format/src/fig/export.rs:6-7`, `crates/format/src/fig/kiwi.rs:1-6`).

```mermaid
graph TD
    FigFile["".fig Archive (crates/format/src/fig/mod.rs)] --> Extract["Archive::open (crates/format/src/fig/mod.rs:106-117)"]
    Extract --> Canvas["canvas.fig (crates/format/src/fig/mod.rs:111)"]
    Canvas --> Decode["decode_canvas (crates/format/src/fig/mod.rs:131-139)"]
    Decode --> Kiwi["Schema::decode (crates/format/src/fig/kiwi.rs:1-7)"]
    Kiwi --> Msg["Message Decoding (crates/format/src/fig/mod.rs:62-63)"]
    Msg --> Map["map::to_rest (crates/format/src/fig/map.rs:30-51)"]
    Map --> RestImport["rest::import (crates/format/src/rest/mod.rs:133-135)"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `.fig` import architecture.*

Sources: `crates/format/src/fig/mod.rs:4-70`, `crates/format/src/fig/kiwi.rs:1-15`, `crates/format/src/fig/map.rs:30-51`

### Experimental Export

The export pipeline (`crates/format/src/fig/export.rs:1-15`) constructs the inverse mapping of the `.fig` structure, packaging node hierarchies, vector networks, auto-layout constraints, styles, and variables into a compliant ZIP structure.

Sources: `crates/format/src/fig/export.rs:1-16`, `crates/format/src/fig/export_tests.rs:1-10`

---

## REST JSON Mapping & Importer

FigCraft implements a complete importer for Figma's public REST API file JSON (`GET /v1/files/:key`) and node response structures (`crates/format/src/rest/mod.rs:1-15`).

### Importer Pipeline

```mermaid
graph TD
    Input["REST API JSON Payload (crates/format/src/rest/mod.rs:115)"] --> Check["try_import_with (crates/format/src/rest/mod.rs:115-129)"]
    Check --> Validate["is_rest_json (crates/format/src/rest/mod.rs:76-78)"]
    Validate --> Import["import_with (crates/format/src/rest/mod.rs:140-155)"]
    Import --> Vars["variables::source (crates/format/src/rest/variables.rs:26-28)"]
    Vars --> DocBuild["Ctx::variables (crates/format/src/rest/variables.rs:122-150)"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for REST JSON parsing and variable collection loading.*

- **Validation**: `is_rest_json` confirms the presence of document hierarchies or node maps (`crates/format/src/rest/mod.rs:76-78`).
- **Local Variables Integration**: `variables::source` extracts local variable collections, supporting aliases, color/number/string/boolean types, and scope rules (`crates/format/src/rest/variables.rs:26-56`).
- **Image Resolution**: An [`ImageResolver`] closure resolves `imageRef` entries to raw binary payloads without performing network requests (`crates/format/src/rest/mod.rs:67-73`).

Sources: `crates/format/src/rest/mod.rs:1-155`, `crates/format/src/rest/variables.rs:26-114`

---

## Library Files & Parity Gaps

### Library Management

FigCraft supports publishing and consuming local library files (`.figcraft`), enabling shared component assets, styles, and variable collections with override preservation (`docs/file-format-parity.md:24`, `crates/format/src/library.rs:1-1`).

### Active Parity Gaps

According to parity tracking documentation, full file format compatibility stands at approximately 60% (`docs/file-format-parity.md:9`). Key shortfalls include:
1. **Real-World `.fig` Verification**: Best-effort import and experimental export are verified via self-roundtrips and synthetic test fixtures, but broader testing against complex external `.fig` files remains a beta blocker (`docs/gaps.md:17`, `docs/file-format-parity.md:20`).
2. **Unsupported Media Formats**: HEIC images and video fills (MP4, MOV, WebM) lack native pure-Rust decoders (`docs/file-format-parity.md:34,37`).

Sources: `docs/gaps.md:15-39`, `docs/file-format-parity.md:9-38`, `crates/format/src/library.rs:1-1`

---

# Page: Desktop & Web UI (ui-egui)

# Desktop & Web UI (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



The `crates/ui-egui` crate provides the graphical user interface shell for FigCraft, implemented using the `egui` immediate-mode GUI framework. It acts as a thin presentation layer over [`figcraft_engine::Session`], translating user interactions into engine commands and rendering state read from the document model and view controllers [crates/ui-egui/src/lib.rs:1-5]().

The frontend architecture is modular, separating concerns like canvas interactions, property panels, asset explorers, prototyping players, and platform integration services.

```mermaid
graph TD
    sub:App[""apps/figcraft (Host App)""] -->|""impls""| Tr[Services]
    sub:UI[""crates/ui-egui (Frontend Shell)""] -->|""contains""| FA[""FigApp""]
    sub:UI -->|""renders""| CS[""canvas::show""]
    sub:UI -->|""controls""| RP[""right panel / inspector""]
    FA -->|""drives""| SES[""figcraft_engine::Session""]
    CS -->|""submits jobs""| WK[""render_worker::Worker""]
```
*Sources: [crates/ui-egui/src/lib.rs:1-202](), [crates/ui-egui/src/canvas.rs:147-170]()*

Below is an overview of the subsystem components and their corresponding child pages.

---

## 5.1. Application Shell & Canvas

The core application state is managed within `FigApp`, which handles the active document session, window management, and UI layout states (`UiState`). Platform integration is abstracted through the [`Services`] trait, allowing desktop and web host applications to supply system file pickers, clipboard interaction, URL opening, and emergency crash recovery [crates/ui-egui/src/lib.rs:161-202]().

The central workspace view is handled by the canvas module (`crates/ui-egui/src/canvas.rs`), which maps screen coordinates to document page coordinates, manages zoom and pan transformations, dispatches pointer events to the engine tools, and renders overlays, selection boxes, alignment guides, and text editing preedits [crates/ui-egui/src/canvas.rs:1-145]().

For detailed implementation specifics, see [Application Shell & Canvas](#5.1).

```mermaid
graph TD
    FA[""FigApp""] -->|""delegates pointer""| CE[""pointer_event""]
    CE -->|""routes to tools""| EN[""figcraft_engine""]
    FA -->|""coordinates view""| CS[""canvas::show""]
    CS -->|""requests render""| RW[""render_worker::Worker""]
    RW -->|""textures""| CS
```
*Sources: [crates/ui-egui/src/lib.rs:3-5](), [crates/ui-egui/src/canvas.rs:115-180]()*, [crates/ui-egui/src/control.rs:1-26]()*

---

## 5.2. Inspector & Property Panels

The right-hand property sidebar (`right_panel`) dynamically adapts to the current document selection or tool mode, exposing sections for layout parameters, styling, fills, strokes, and variables [crates/ui-egui/src/lib.rs:48](). It leverages a robust widget library supporting expression evaluation in number fields (`field_math`), advanced color and style pickers, and layout constraints [crates/ui-egui/src/lib.rs:24,35,53,59]().

For detailed property panel breakdowns, see [Inspector & Property Panels](#5.2).

```mermaid
graph TD
    RP[""right::show""] --> LP[""layout_panel::show""]
    RP --> VP[""variables_panel::show""]
    RP --> SP[""style_picker::show""]
    LP --> FM[""field_math (Evaluation)""]
```
*Sources: [crates/ui-egui/src/lib.rs:35,48,53,59]() *

---

## 5.3. Layers, Assets, Menus & Dialogs

Document hierarchy and component assets are organized in navigation sidebars. The layer tree supports drag-and-drop reordering, keyboard navigation, and inline renaming [crates/ui-egui/src/lib.rs:34,36](). Asset and component browsers simplify reuse across projects [crates/ui-egui/src/lib.rs:9,16](). A comprehensive menu bar, modal dialog infrastructure, and shortcut handler coordinate global application commands [crates/ui-egui/src/lib.rs:22,40,51]().

For details on layer trees and dialog flows, see [Layers, Assets, Menus & Dialogs](#5.3).

```mermaid
graph TD
    UI[""FigApp UI""] --> L[""layers::show""]
    UI --> A[""assets_panel::show""]
    UI --> M[""menus::show""]
    UI --> D[""dialogs::show""]
    L --> LD[""list_drag::handle""]
```
*Sources: [crates/ui-egui/src/lib.rs:9,22,34,36,40,51]() *

---

## 5.4. Prototyping, Presentation & Dev Mode

FigCraft includes specialized UI modes for interactive prototyping and developer handoff. The prototyping subsystem handles screen transitions, interactive connections, gamepad inputs, and presentation views (`present`, `proto_canvas`) [crates/ui-egui/src/lib.rs:43-46](). Developer mode (`dev_mode`, `dev_compare`) provides inspection tools, CSS/code generation, and comment tracking [crates/ui-egui/src/lib.rs:20,21,15]().

For prototyping and inspection tools, see [Prototyping, Presentation & Dev Mode](#5.4).

```mermaid
graph TD
    Mode[""FigApp Mode Selection""] -->|""Present""| PR[""present::show""]
    Mode -->|""DevMode""| DM[""dev_mode::show""]
    Mode -->|""Prototype""| PE[""proto_editor::show""]
    PR --> PC[""proto_canvas::show""]
```
*Sources: [crates/ui-egui/src/lib.rs:20,21,43-46]() *

---

## 5.5. Theming, Icons & Localization

The user interface maintains a consistent visual identity using a custom procedural icon system (`icons::Icon`) rendered dynamically on a 16×16 grid without third-party asset dependencies [crates/ui-egui/src/icons.rs:1-7](). Theme management supports high-contrast and light/dark modes (`theme`), alongside localization catalogs (`i18n`) and CJK typography handling [crates/ui-egui/src/lib.rs:13,32,55]().

For design tokens, icons, and i18n workflows, see [Theming, Icons & Localization](#5.5).

```mermaid
graph TD
    UI[""egui::Ui""] --> IC[""icons::Icon::draw""]
    UI --> TH[""theme::Tokens""]
    UI --> I8[""i18n::tr""]
    IC --> Grid[""16x16 Pixel Grid""]
```
*Sources: [crates/ui-egui/src/icons.rs:1-7](), [crates/ui-egui/src/lib.rs:13,32,55]() *

---

# Page: Application Shell & Canvas

# Application Shell & Canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/gap_handle_tests.rs](crates/ui-egui/src/gap_handle_tests.rs)
- [crates/ui-egui/src/handles.rs](crates/ui-egui/src/handles.rs)
- [crates/ui-egui/src/home_tests.rs](crates/ui-egui/src/home_tests.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/idle_tests.rs](crates/ui-egui/src/idle_tests.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/tabs.rs](crates/ui-egui/src/tabs.rs)
- [crates/ui-egui/src/toolbar.rs](crates/ui-egui/src/toolbar.rs)
- [docs/auto-layout-parity.md](docs/auto-layout-parity.md)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



## Purpose and Scope
This page documents the architecture and implementation of the FigCraft egui frontend shell (`crates/ui-egui`), focusing on the application wrapper (`FigApp`), global UI state, platform abstraction (`Services`), canvas rendering and coordinate transforms, event routing, zoom/pan navigation, on-canvas overlays/handles/guides, the floating toolbar, the desktop tab strip, and the home screen. 

The egui frontend is architected as a thin, reactive shell over `figcraft_engine::Session` [crates/ui-egui/src/lib.rs:3-5](). Panels read engine state and dispatch commands through the session, while the canvas forwards pointer events to engine tools and renders scene layers and interactive overlays [crates/ui-egui/src/lib.rs:3-5]().

---

## Application Shell: `FigApp`, `UiState` & `Services`

The root application structure is anchored by `FigApp` (defined in `crates/ui-egui`), which coordinates multiple open documents, window management, modal dialogs, and UI views. Platform-specific capabilities—such as file pickers, clipboard manipulation, URL launching, preferences persistence, and gamepad input—are abstracted behind the `Services` trait [crates/ui-egui/src/lib.rs:162-202]().

```mermaid
graph TD
    sub51_figapp["FigApp"]
    sub51_services["Services Trait"]
    sub51_noservices["NoServices"]
    sub51_session["figcraft_engine::Session"]
    sub51_canvas["CanvasState"]
    
    sub51_figapp -->|"owns"| sub51_session
    sub51_figapp -->|"owns"| sub51_canvas
    sub51_figapp -->|"delegates to"| sub51_services
    sub51_noservices -.->|"implements"| sub51_services
```
*Sources: `crates/ui-egui/src/lib.rs:152-207`*

Key components of the application shell include:
- **`Services`**: Trait providing hooks for `pick_open`, `pick_save`, `pick_folder`, clipboard operations (`clipboard_set_text`, `clipboard_get_image`), URL opening, motion preferences (`reduce_motion`), emergency crash saves (`emergency_save`), preference checkpoints (`save_prefs`), and controller inputs (`gamepad_held`) [crates/ui-egui/src/lib.rs:162-202]().
- **`NoServices`**: A complete no-op implementation of `Services` utilized during automated headless testing and CLI screenshot generation [crates/ui-egui/src/lib.rs:204-206]().
- **Tab Types**: `RightTab` (`Design`, `Prototype`, `Inspect`) [crates/ui-egui/src/lib.rs:208-213]() and `LeftTab` (`File`, `Assets`) [crates/ui-egui/src/lib.rs:215-220]() managing sidebar panel contents.
- **TitleBar Styles**: `Native`, `Custom` (frameless window with custom UI chrome), and `Inset` (macOS traffic lights embedded in the tab strip) [crates/ui-egui/src/lib.rs:221-231]().

Sources: `crates/ui-egui/src/lib.rs:1-247`

---

## Canvas Rendering & Coordinate Spaces

The canvas (`crates/ui-egui/src/canvas.rs`) manages viewport transformations, sub-pixel texture allocation, IME pre-edit composition views, and background render worker polling.

```mermaid
graph TD
    sub51_to_screen["FigApp::to_screen(x, y)"] -->|"View::page_to_screen"| sub51_pos2["egui::Pos2"]
    sub51_to_page["FigApp::to_page(Pos2)"] -->|"View::screen_to_page"| sub51_point["figcraft_geom::Point"]
    sub51_worker["Worker::poll()"] -->|"TextureHandle::set"| sub51_canvas_tex["Canvas Texture"]
```
*Sources: `crates/ui-egui/src/canvas.rs:115-180`*

### Coordinate Transformations
The canvas provides bi-directional mapping between page coordinate space and egui screen space using view parameters stored in `figcraft_engine` [crates/ui-egui/src/canvas.rs:115-126]().
- `to_screen(x, y)`: Converts document page coordinates into screen-space `Pos2` relative to the canvas layout rectangle [crates/ui-egui/src/canvas.rs:117-121]().
- `to_page(p)`: Converts screen-space `Pos2` back into document `Point` instances accounting for current zoom and pan offsets [crates/ui-egui/src/canvas.rs:122-126]().

### Render Worker Integration
Canvas rendering is offloaded to a background thread pool via `Worker` and `Job` structures [crates/ui-egui/src/canvas.rs:147-180](). Every frame, `request_render` submits current view bounds and outline extras to the render pipeline [crates/ui-egui/src/canvas.rs:169](). Completed jobs are polled via `worker.poll()` and uploaded to an egui `TextureHandle` using either `NEAREST` filtering for pixel previews or `LINEAR` filtering for standard zoom levels [crates/ui-egui/src/canvas.rs:172-180]().

Sources: `crates/ui-egui/src/canvas.rs:1-180`

---

## Pointer Events, Zoom, Pan & Input Routing

Pointer interactions over the canvas are captured via egui's interaction responses (`Sense::click_and_drag`) and translated into engine-native `PointerEvent` structures [crates/ui-egui/src/canvas.rs:147]().

- **Pointer Events**: Encapsulate pointer kinds (`PointerKind`), page/screen coordinates, zoom levels, stylus pressure (`pressure`), and modifier states (`shift`, `alt`, `cmd`, `ctrl`) [crates/ui-egui/src/canvas.rs:129-145]().
- **Navigation Gestures**:
  - **Space-Pan**: Holding the spacebar engages canvas panning via mouse drag (`space_pan`) [crates/ui-egui/src/canvas.rs:25]().
  - **Middle-Pan**: Middle-click dragging pans the view (`middle_pan`) [crates/ui-egui/src/canvas.rs:26]().
  - **Zoom Tool**: Holding `Z` or interacting with zoom shortcuts scales the viewport around the pointer or selection bounds (`zoom_tool`, `zoom_drag`) [crates/ui-egui/src/canvas.rs:27-29]().

Sources: `crates/ui-egui/src/canvas.rs:1-58`, `crates/ui-egui/src/canvas.rs:129-166`

---

## Overlays, Handles & Guides

Above the base canvas layer, specialized tool overlays and direct-manipulation handles render interactive affordances for complex properties (`crates/ui-egui/src/handles.rs`).

- **Gradient Handles**: When a gradient fill or stroke is selected in the color picker, interactive handles appear on the canvas allowing users to drag the start (`0`), end (`1`), width (`2`), and color stops along the gradient vector [crates/ui-egui/src/handles.rs:1-22](). Selected stops can be deleted using `Delete` or `Backspace` (`remove_selected_stop`) [crates/ui-egui/src/handles.rs:123-135]().
- **Image Crop Handles**: Progressive cropping overlays map unit-box corner and edge handles (`Crop`) back to source image dimensions [crates/ui-egui/src/handles.rs:29-30]().
- **Progressive Blur Handles**: Start and end points for progressive blur effects render as draggable world handles [crates/ui-egui/src/handles.rs:27-28]().
- **Auto Layout Padding & Gap Handles**: Padding edges and layout gap bands (`Gap`, `Padding`) render live distance badges. Dragging an automatic gap handle converts it into a fixed gap value starting from its computed position [crates/ui-egui/src/handles.rs:23-26]().

Sources: `crates/ui-egui/src/handles.rs:1-161`, `docs/auto-layout-parity.md`

---

## Toolbar & Tabs

### Floating Toolbar (`crates/ui-egui/src/toolbar.rs`)
The floating bottom toolbar (UI3 layout) organizes tools into logical groups with flyout menus, comment toggles, action palette triggers, and mode switchers [crates/ui-egui/src/toolbar.rs:1-78]().
- **Tool Groups**: Move tools (`Move`, `Hand`, `Scale`), Frame tools (`Frame`, `Section`, `Slice`), Shape tools (`Rectangle`, `Line`, `Arrow`, `Ellipse`, `Polygon`, `Star`), Drawing tools (`Pen`, `Pencil`, `ShapeBuilder`), Text, and Comments [crates/ui-egui/src/toolbar.rs:21-51]().
- **Mode Switcher**: Toggles between Draw, Design, Prototype, and Inspect (Code) views [crates/ui-egui/src/toolbar.rs:148-155]().

### Desktop Tab Strip (`crates/ui-egui/src/tabs.rs`)
The desktop tab strip manages open files, quick home switching, and window titlebar integration for frameless windows [crates/ui-egui/src/tabs.rs:1-16]().
- **Tab Dragging & Detaching**: Dragging a tab outside the strip bounds or invoking "Open in new window" spawns a separate OS viewport window via multi-viewport support (`embed_viewports`) [crates/ui-egui/src/tabs.rs:51-80]().
- **Live Session Marks**: Tabs display badges indicating online status or active live collaboration sessions [crates/ui-egui/src/tabs.rs:57-111]().

Sources: `crates/ui-egui/src/toolbar.rs:1-158`, `crates/ui-egui/src/tabs.rs:1-136`

---

## Home Screen & Idle Throttling

The home screen provides template galleries, recent file lists, and getting-started guides (`crates/ui-egui/src/home.rs`). 

- **Templates Grid**: Renders selectable template cards with theme-cached thumbnails (`cached_thumbnails`) [crates/ui-egui/src/home_tests.rs:1-92](). Selecting a template initializes a new untitled document session without disk backing [crates/ui-egui/src/home_tests.rs:85-107]().
- **Idle Repaint Throttling (`crates/ui-egui/src/idle_tests.rs`)**: To minimize CPU and GPU utilization, idle windows draw no frames once animations and background workers settle [crates/ui-egui/src/idle_tests.rs:1-4](). Repaint requests are throttled unless awakened by background job completion, control requests (`ControlRequest`), or imminent autosave deadlines (`AUTOSAVE_SECS`) [crates/ui-egui/src/lib.rs:234]().

Sources: `crates/ui-egui/src/home_tests.rs:1-157`, `crates/ui-egui/src/idle_tests.rs:1-161`, `crates/ui-egui/src/lib.rs:234`

---

# Page: Inspector & Property Panels

# Inspector & Property Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/colorpicker.rs](crates/ui-egui/src/colorpicker.rs)
- [crates/ui-egui/src/field_math.rs](crates/ui-egui/src/field_math.rs)
- [crates/ui-egui/src/field_tests.rs](crates/ui-egui/src/field_tests.rs)
- [crates/ui-egui/src/layout_panel.rs](crates/ui-egui/src/layout_panel.rs)
- [crates/ui-egui/src/right.rs](crates/ui-egui/src/right.rs)
- [crates/ui-egui/src/scale_panel.rs](crates/ui-egui/src/scale_panel.rs)
- [crates/ui-egui/src/variable_ui.rs](crates/ui-egui/src/variable_ui.rs)
- [crates/ui-egui/src/variables_panel.rs](crates/ui-egui/src/variables_panel.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)

</details>



## Purpose and Scope

This page documents the implementation of the Inspector and property panels within the `ui-egui` frontend crate (`crates/ui-egui/`). The Inspector handles right-side panel layout (`right_panel`), interactive control widgets, mathematical text evaluation in number fields (`field_math`), document layout properties (`layout_panel`), design system variables (`variables_panel`, `variable_ui`), and color/style selection workflows (`colorpicker`). All updates flow through `FigApp` state commands executed against the engine session [crates/ui-egui/src/right.rs:25-39]().

---

## 1. Right Panel Architecture & Tabs (`right_panel`)

The right sidebar is managed by `crate::right::right_panel`, which renders the top operational bar (sharing options, presentation triggers, active collaborator avatars) followed by tab headers switching between `RightTab::Design` and `RightTab::Prototype` [crates/ui-egui/src/right.rs:81-135](). 

Properties modification methods are attached directly to `FigApp`, allowing batch updates via `FigApp::set_props` or undo-safe scrub interactions via `FigApp::field` and `FigApp::field_of` [crates/ui-egui/src/right.rs:25-79]().

```mermaid
title "Natural Language to Code Space: Inspector & Command Pipeline"
graph TD
    UserAction["User Interaction (Scrub/Type)"] --> FigAppField["FigApp::field_of(...)"]
    FigAppField --> SessionExec["Session::execute(...)"]
    SessionExec --> CommandRegistry["Command Registry ('node.set')"]
    CommandRegistry --> DocState["Document State Mutation"]

    subgraph "ui-egui/src/right.rs"
        FigAppField
    end
    subgraph "engine"
        SessionExec
        CommandRegistry
    end
    subgraph "doc"
        DocState
    end
```

### Key Functions and Structs
* `FigApp::set_props`: Dispatches batch property updates using the `"node.set"` command [crates/ui-egui/src/right.rs:27-32]().
* `FigApp::field`: Handles single or batched numeric field updates with live preview transactions [crates/ui-egui/src/right.rs:34-40]().
* `FigApp::field_of`: Computes relative property changes across heterogeneous multi-layer selections [crates/ui-egui/src/right.rs:42-61]().
* `right_panel`: Main entry point rendering top-bar sharing, presentation triggers, and design/prototype tabs [crates/ui-egui/src/right.rs:81-135]().

Sources: `crates/ui-egui/src/right.rs`

---

## 2. Widgets Library & Field Engine (`widgets.rs`, `field_math.rs`)

Figma-style compact controls are defined in `crates/ui-egui/src/widgets.rs` and paired with parser logic in `crates/ui-egui/src/field_math.rs`. Number fields support direct entry, arithmetic evaluation (`10+5`, `*2`), percentage conversions, and label-dragging (scrubbing) with modifier keys (`Shift` for $10\times$ speed, `Alt` for $0.1\times$ fine adjustment) [crates/ui-egui/src/widgets.rs:77-101](), [crates/ui-egui/src/field_math.rs:1-25]().

### Number Field Architecture
* `Lead`: Specifies field labeling style (`Text`, `Icon`, `None`, `Named`) used for accessibility and UI presentation [crates/ui-egui/src/widgets.rs:18-38]().
* `FieldEdit`: Represents completion states (`Set(f64)` on focus loss or Enter) versus live interactions (`Scrub(f64, bool)`) [crates/ui-egui/src/widgets.rs:41-46]().
* `Rel`: Encodes relative modifications (`Add`, `Mul`, `Div`) applied against individual node values in mixed selections [crates/ui-egui/src/field_math.rs:8-12]().
* `parse`: Evaluates input text into `Typed` expressions (either raw values or relative transforms), handling decimal formatting, operator precedence, and unit stripping [crates/ui-egui/src/field_math.rs:118-145]().

Sources: `crates/ui-egui/src/widgets.rs`, `crates/ui-egui/src/field_math.rs`, `crates/ui-egui/src/field_tests.rs`

---

## 3. Layout & Scale Panels (`layout_panel.rs`, `scale_panel.rs`)

The layout section manages auto layout directions, wrapping, sizing modes (`Fixed`, `Hug`, `Fill`), content clipping, and grid properties [crates/ui-egui/src/layout_panel.rs:1-76](). When the Scale tool is active, `scale_panel::section` replaces position controls with scaling transformations [crates/ui-egui/src/scale_panel.rs:16-51]().

### Layout Sub-Components
* `direction`: Configures `LayoutMode` (`Vertical`, `Horizontal`, `Grid`) and wrapping states [crates/ui-egui/src/layout_panel.rs:79-100]().
* `dimensions`: Manages width and height constraints via `number_field_mixed` [crates/ui-egui/src/layout_panel.rs:149-159]().
* `scale_about`: Computes factor-based bounding box scaling around a specified 9-point anchor grid (`tool.scaleAnchor`) [crates/ui-egui/src/scale_panel.rs:52-59]().

Sources: `crates/ui-egui/src/layout_panel.rs`, `crates/ui-egui/src/scale_panel.rs`

---

## 4. Variables & Library Binding (`variables_panel.rs`, `variable_ui.rs`)

Variables and design tokens are configured via `variables_panel.rs` (the global management window) and `variable_ui.rs` (inline bindings within property fields) [crates/ui-egui/src/variables_panel.rs:1-8](), [crates/ui-egui/src/variable_ui.rs:1-7]().

### Key Mechanisms
* `groups`: Organizes local variables and remote library collections by type and scope [crates/ui-egui/src/variable_ui.rs:85-103]().
* `mode_rows`: Resolves multi-mode collections across local scopes and published libraries [crates/ui-egui/src/variable_ui.rs:124-148]().
* `bind`: Dispatches variable bindings to document nodes via `"variable.bind"` or `"library.bindVariable"` commands [crates/ui-egui/src/variable_ui.rs:67-72]().

Sources: `crates/ui-egui/src/variables_panel.rs`, `crates/ui-egui/src/variable_ui.rs`

---

## 5. Color and Style Pickers (`colorpicker.rs`)

The color picker popover supports multiple editing targets, ranging from page backgrounds and node fills/strokes to text character ranges and plugin fields [crates/ui-egui/src/colorpicker.rs:1-55]().

```mermaid
title "Code Entity Space: PickerTarget Routing"
graph TD
    PickerTarget["PickerTarget Enum"] --> PageBg["PageBackground"]
    PickerTarget --> PaintTarget["Paint { fills, index, ids }"]
    PickerTarget --> EffectTarget["Effect { ids, index, secondary }"]
    PickerTarget --> TextRangeTarget["TextRange { id, start, end }"]
    PickerTarget --> VarTarget["Variable { id, mode }"]
    PickerTarget --> StyleTarget["Style { id, index }"]
    PickerTarget --> PluginTarget["PluginField { plugin, control, pending }"]

    subgraph "crates/ui-egui/src/colorpicker.rs"
        PickerTarget
        PageBg
        PaintTarget
        EffectTarget
        TextRangeTarget
        VarTarget
        StyleTarget
        PluginTarget
    end
```

### Write and Preview Pipeline
* `current_paint`: Resolves the active paint representation from the current target context [crates/ui-egui/src/colorpicker.rs:72-106]().
* `write`: Executes command updates (`"fill.set"`, `"stroke.set"`, `"variable.set"`, etc.) and manages recent color swatch memory [crates/ui-egui/src/colorpicker.rs:109-162]().

Sources: `crates/ui-egui/src/colorpicker.rs`

---

# Page: Layers, Assets, Menus & Dialogs

# Layers, Assets, Menus & Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/library.rs](crates/engine/src/cmd/library.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/cmd/variables.rs](crates/engine/src/cmd/variables.rs)
- [crates/engine/src/cmd/view.rs](crates/engine/src/cmd/view.rs)
- [crates/engine/src/hide_publishing_tests.rs](crates/engine/src/hide_publishing_tests.rs)
- [crates/engine/src/library.rs](crates/engine/src/library.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/ui-egui/src/assets_panel.rs](crates/ui-egui/src/assets_panel.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/layers.rs](crates/ui-egui/src/layers.rs)
- [crates/ui-egui/src/layers_drag_tests.rs](crates/ui-egui/src/layers_drag_tests.rs)
- [crates/ui-egui/src/layers_keys_tests.rs](crates/ui-egui/src/layers_keys_tests.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/shortcuts.rs](crates/ui-egui/src/shortcuts.rs)

</details>



## Purpose and Scope
This page covers the technical implementation of FigCraft's desktop and web frontend panels (`crates/ui-egui`), focusing on the left-hand navigation rail and layer tree, the assets and component library panel, the main menu bar / command catalog mapping, modal/floating dialogs, and the shortcut handling system.

---

## 1. Layer Tree & Drag-and-Drop Interaction

The left panel of the application shell provides a slim icon rail (`rail`) containing the main menu logo, file tab, assets tab, and variables tab, alongside a hierarchical layer tree (`left_panel`) [crates/ui-egui/src/layers.rs:78-140](). 

### Node Iconography and Structural Display
Each node in the document scene graph is rendered in the layer tree with a specific icon determined by its `NodeKind` and active boolean operation states [crates/ui-egui/src/layers.rs:28-75](). The function `node_icon` inspects the node properties—such as whether a frame acts as an auto layout container (`LayoutMode::Vertical`, `LayoutMode::Horizontal`, or `LayoutMode::Grid`), a component, an instance, a boolean operation operand, or a vector network—and returns an appropriate `Icon` [crates/ui-egui/src/layers.rs:28-75]().

### Drag-and-Drop and Spring-Loaded Folders
Dragging rows within the layers panel allows users to reorder layers or reparent them into frames, groups, or auto layout slots [crates/ui-egui/src/layers_drag_tests.rs:1-3](). Tested via headless egui harnesses (`layers_drag_tests.rs`), the drag-and-drop system enforces structural invariants:
* **Spring-Loaded Open:** Hovering over a collapsed frame row for a sustained duration (e.g., 60 frames) automatically triggers expansion (`app.ui.expanded.insert(frame)`) so layers can be dropped inside [crates/ui-egui/src/layers_drag_tests.rs:100-114]().
* **Self-Containment Prevention:** A node cannot be dropped into its own descendant tree [crates/ui-egui/src/layers_drag_tests.rs:117-126]().
* **Cross-Page Moves:** Dragging a layer row onto another page item in the page list reparents the node to the target page [crates/ui-egui/src/layers_drag_tests.rs:136-162]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        A["layers::left_panel()"] --> B["layers_drag_tests::Ui"]
        B --> C["PointerMoved / Drag Event"]
        C --> D["Document Node Hierarchy Update"]
    end
```
*Sources: [crates/ui-egui/src/layers.rs:1-159](), [crates/ui-egui/src/layers_drag_tests.rs:1-162]()*

---

## 2. Assets & Component Panels

The **Assets tab** manages local components, component sets, styles, and external library linkages [crates/ui-egui/src/assets_panel.rs:1-13](). 

### Thumbnail Caching and Performance
To keep thousands of assets responsive, the panel employs lazy rendering:
* Only tiles currently intersecting the viewport are laid out [crates/ui-egui/src/assets_panel.rs:13-13]().
* Thumbnails are rendered incrementally (at most `THUMBS_PER_FRAME` per render pass) and cached in a texture map (`Thumbs`) [crates/ui-egui/src/assets_panel.rs:36-147]().
* Thumbnail staleness is checked by comparing shared Arc pointers of layer subtrees (`same_layers`) rather than deep-cloning or inspecting properties every frame [crates/ui-egui/src/assets_panel.rs:38-185]().

### Library Closures and Publishing
Engine-level library handling (`crates/engine/src/library.rs`) calculates transitive dependency closures for asset publishing [crates/engine/src/library.rs:123-135](). When an asset root is published, `closure()` walks all used component instances, slot definitions, and preferred instance swaps, ensuring that dependent styles and variables are bundled into the library snapshot [crates/engine/src/library.rs:83-135](). Assets prefixed with `.` or `_` are kept hidden from publishing by default unless explicitly toggled [crates/ui-egui/src/assets_panel.rs:69](), [crates/engine/src/library.rs:44-47]().

*Sources: [crates/engine/src/library.rs:1-151](), [crates/ui-egui/src/assets_panel.rs:1-185]*

---

## 3. Menu Bar, Context Menus & Command Catalog

FigCraft maps its command structure directly against an incumbent menu catalog [crates/engine/src/catalog.rs:1-6](). 

### Command Architecture
Every command in the system is defined by a `CommandSpec` structure containing a stable string ID, a human-readable label, agent parameter documentation, a history flag indicating whether execution pushes an undo step, and a function pointer `RunFn` [crates/engine/src/cmd/mod.rs:34-43]().

```rust
pub type RunFn = fn(&mut Session, &Value) -> Result<Value>;

pub struct CommandSpec {
    pub id: &'static str,
    pub label: &'static str,
    pub params: &'static str,
    pub history: bool,
    pub run: RunFn,
}
```
*Sources: [crates/engine/src/cmd/mod.rs:32-43]()*

### Command Registry Initialization
Domain-specific modules (`create`, `edit`, `layout`, `view`, `library`, etc.) expose `specs()`, which are aggregated into a global, thread-safe, one-time initialization registry (`Registry` via `OnceLock`) [crates/engine/src/cmd/mod.rs:1-118](). Fast lookups by ID are supported via an internal `HashMap` index [crates/engine/src/cmd/mod.rs:62-127]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        A["cmd::all_commands()"] --> B["cmd::mod::registry()"]
        B --> C["OnceLock Registry Initialization"]
        C --> D["Per-domain specs: create::specs(), edit::specs(), view::specs(), library::specs()"]
        D --> E["cmd::find_command(id: &str)"]
        E --> F["CommandSpec RunFn Execution"]
    end
```
*Sources: [crates/engine/src/cmd/mod.rs:1-127](), [crates/engine/src/catalog.rs:1-21]*

### UI Invocation and Clipboard Interop
UI menu actions (`crates/ui-egui/src/menus.rs`) handle platform-specific services such as clipboard image read/writes, SVG exports, and text creation before falling back to engine command execution via `app.run()` [crates/ui-egui/src/menus.rs:36-145]().

| Menu System Component | Source File | Responsibilities |
| :--- | :--- | :--- |
| **Catalog Tree** | `crates/engine/src/catalog.rs` | Defines menu hierarchies (`MENU`), submenus, separators (`SEP`), and parity bindings. |
| **Command Registry** | `crates/engine/src/cmd/mod.rs` | Centralizes command definitions, parameter docs, and `RunFn` dispatch. |
| **Menu Handlers** | `crates/ui-egui/src/menus.rs` | Implements UI-native commands (e.g., file dialogs, system clipboard PNG/SVG export). |

*Sources: [crates/engine/src/catalog.rs:1-309](), [crates/engine/src/cmd/mod.rs:1-132](), [crates/ui-egui/src/menus.rs:1-145]*

---

## 4. Dialogs & Preferences

Modal and floating windows (such as *Preferences*, *About FigCraft*, *Find and Replace*, and export previews) are managed inside `crates/ui-egui/src/dialogs.rs` [crates/ui-egui/src/dialogs.rs:1-31]().

### Dialog Lifecycle and Key Handling
Floating windows utilize egui's window builders configured with fixed sizing and panel color tokens [crates/ui-egui/src/dialogs.rs:24-30](). 
* **Escape Key Dismissal:** Pressing `Escape` consumes the key event and closes the topmost active non-menu dialog (`color_profile`, `find`, `batch_rename`, `confirm_close`, `export_preview`, `shortcuts_panel`, `preferences`, `about`) without unintentionally deselecting canvas objects [crates/ui-egui/src/dialogs.rs:104-125]().

*Sources: [crates/ui-egui/src/dialogs.rs:1-162]*

---

## 5. Shortcut Handling & Keymap Integration

Keyboard shortcuts are mapped through `figcraft_engine::keymap` and integrated into the egui event loop by `crates/ui-egui/src/shortcuts.rs` [crates/ui-egui/src/shortcuts.rs:1-8]().

### Platform Detection and Modifier Normalization
Platform bindings distinguish between macOS (`Platform::Mac`) and Windows/Linux (`Platform::Other`) [crates/ui-egui/src/shortcuts.rs:16-26](). The function `platform()` caches the operating system variant from egui's context or falls back to compile-time build configuration [crates/ui-egui/src/shortcuts.rs:20-30](). Modifier mapping translates egui's modifier state (`Modifiers`) into engine-agnostic `keymap::Mods` structure, ensuring command (`cmd`), control (`ctrl`), shift (`shift`), and alt (`alt`) keys are evaluated accurately across layout configurations [crates/ui-egui/src/shortcuts.rs:33-35]().

### Shortcut Dispatch Loop
During each frame, `shortcuts::handle()` checks whether text input or panel fields currently own the keyboard [crates/ui-egui/src/shortcuts.rs:97-102](). If unhandled, keyboard events route through text editing handlers or invoke specific command bindings via `run_binding()` [crates/ui-egui/src/shortcuts.rs:107-154](). Special shortcut overrides—such as terminating pen vector paths with `Delete`, creating placeholder shapes with `Enter`, or escaping out of active tool states—are intercepted prior to menu execution [crates/ui-egui/src/shortcuts.rs:136-154]().

*Sources: [crates/ui-egui/src/shortcuts.rs:1-173]*

---

# Page: Prototyping, Presentation & Dev Mode

# Prototyping, Presentation & Dev Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/comments.rs](crates/doc/src/comments.rs)
- [crates/doc/src/proto.rs](crates/doc/src/proto.rs)
- [crates/engine/src/cmd/comment.rs](crates/engine/src/cmd/comment.rs)
- [crates/engine/src/cmd/proto.rs](crates/engine/src/cmd/proto.rs)
- [crates/engine/src/playground.rs](crates/engine/src/playground.rs)
- [crates/engine/src/playground_tests.rs](crates/engine/src/playground_tests.rs)
- [crates/engine/src/proto_run.rs](crates/engine/src/proto_run.rs)
- [crates/format/src/rest/proto.rs](crates/format/src/rest/proto.rs)
- [crates/format/src/rest/proto_variable_tests.rs](crates/format/src/rest/proto_variable_tests.rs)
- [crates/ui-egui/src/comments.rs](crates/ui-egui/src/comments.rs)
- [crates/ui-egui/src/dev_mode.rs](crates/ui-egui/src/dev_mode.rs)
- [crates/ui-egui/src/present.rs](crates/ui-egui/src/present.rs)
- [crates/ui-egui/src/present_behaviour_tests.rs](crates/ui-egui/src/present_behaviour_tests.rs)
- [crates/ui-egui/src/proto_panel.rs](crates/ui-egui/src/proto_panel.rs)

</details>



## Purpose and Scope
This section covers the architecture and implementation of FigCraft's interactive prototyping engine, presentation runner, developer inspection/code generation suite, and commenting system. These subsystems span `crates/doc/src/proto.rs`, `crates/engine/src/cmd/proto.rs`, `crates/engine/src/proto_run.rs`, `crates/ui-egui/src/present.rs`, `crates/ui-egui/src/proto_panel.rs`, `crates/ui-egui/src/dev_mode.rs`, `crates/engine/src/playground.rs`, and `crates/ui-egui/src/comments.rs`.

---

## 1. Prototype Data Model & Command Pipeline
Prototyping data is rooted in document-level definitions and node-level interactions. Each node can possess a vector of `Interaction` items, tracking user `Trigger` variants (such as `OnClick`, `OnDrag`, `AfterDelay`, `KeyPress`) mapped to arrays of `Action` objects (such as `Navigate`, `Back`, `SetVariable`, `OpenOverlay`, `Conditional`) [crates/doc/src/proto.rs:17-36]().

Transitions and easing functions govern state changes between frames. Easing support includes standard curves (`Linear`, `EaseIn`, `EaseOut`) as well as parameterized cubic beziers and physical springs [crates/doc/src/proto.rs:175-207]().

Command handlers for mutation and runtime control are registered in `crates/engine/src/cmd/proto.rs`, supporting operations like `proto.interaction.add`, `proto.flow.add`, and `proto.present` [crates/engine/src/cmd/proto.rs:11-133](). File import/export serialization and REST schema translation occur via `crates/format/src/rest/proto.rs` [crates/format/src/rest/proto.rs:1-44]().

```mermaid
graph TD
    UserAction["User Interaction"] --> EngineCore["figcraft_engine::cmd::proto"]
    EngineCore --> DocProto["figcraft_doc::proto::Interaction"]
    DocProto --> TriggerMatch["Trigger & Action Evaluation"]
    TriggerMatch --> RestExport["figcraft_format::rest::proto"]
    
    subclassEngine EngineCore,DocProto,TriggerMatch codeEntity;
```
*Diagram 1: Prototype Command and Data Flow.*

Sources: `crates/doc/src/proto.rs:1-207()`, `crates/engine/src/cmd/proto.rs:1-133()`, `crates/format/src/rest/proto.rs:1-44()`

---

## 2. Prototype Runtime Execution (`proto_run`)
The execution sandbox implemented in `crates/engine/src/proto_run.rs` processes prototype mechanics on an isolated clone of the document state. This guarantees that user interactions, variable evaluations, conditional block selections, and scroll offsets do not pollute the primary design document [crates/engine/src/proto_run.rs:1-12]().

Key functions include:
- `set_variable`: Evaluates expressions or literal assignments against active variable scopes and updates bindings via `apply_bindings` [crates/engine/src/proto_run.rs:47-62]().
- `set_mode`: Switches variable collection modes across page-level frames and updates styles [crates/engine/src/proto_run.rs:67-87]().
- `branch`: Evaluates conditional block structures (`ConditionalBlock`) based on current runtime variables [crates/engine/src/proto_run.rs:91-93]().
- `play_interactions`: Evaluates interactive component rules, merging instance-level interactions with main component roots [crates/engine/src/proto_run.rs:120-142]().

```mermaid
graph TD
    ProtoPlayer["figv_present::player"] --> RunModule["figcraft_engine::proto_run"]
    RunModule --> EvalVar["proto_run::set_variable"]
    RunModule --> EvalBranch["proto_run::branch"]
    RunModule --> PlayComp["proto_run::play_interactions"]
    EvalVar --> Bindings["figcraft_engine::cmd::styles::apply_bindings"]

    subclassCode RunModule,EvalVar,EvalBranch,PlayComp codeEntity;
```
*Diagram 2: Runtime Execution Mapping to Engine Subsystems.*

Sources: `crates/engine/src/proto_run.rs:1-142()`

---

## 3. Presentation Mode & Prototype Player
The presentation layer supports both a full-window presentation view (`show`) and a floating preview pane (`show_pane`), both utilizing the shared `player` loop [crates/ui-egui/src/present.rs:1-20](). 

The state machine manages history traversal (`Visit`), active overlays (`OverlayState`), rendered texture caches (`FrameTex`), ongoing animations (`Anim`), scrolling targets (`Scroller`), and momentum physics (`Fling`) [crates/ui-egui/src/present.rs:53-121](). Scaling strategies are controlled via `PresentScale` (`Fit`, `FitWidth`, `Fill`, `Actual`) [crates/ui-egui/src/present.rs:136-172]().

```mermaid
graph TD
    UiApp["figcraft_ui_egui::FigApp"] --> PresentModule["figcraft_ui_egui::present::show"]
    PresentModule --> PlayerLoop["figcraft_ui_egui::present::player"]
    PlayerLoop --> AnimState["figcraft_ui_egui::present::Anim"]
    PlayerLoop --> TextureRender["figcraft_render::render_node"]
    TextureRender --> DisplayTexture["egui::TextureHandle"]
    
    subclassCode PresentModule,PlayerLoop,AnimState codeEntity;
```
*Diagram 3: Presentation Rendering Pipeline.*

Sources: `crates/ui-egui/src/present.rs:1-172()`

---

## 4. Dev Mode, Code Generation & Component Playground
Developer Mode tools in `crates/ui-egui/src/dev_mode.rs` provide canvas annotations, ready-for-dev frame status tracking, and language-specific code generation [crates/ui-egui/src/dev_mode.rs:1-100](). 

The **Component Playground** (`crates/engine/src/playground.rs`) permits testing component variants with distinct property assignments without mutating the active document [crates/engine/src/playground.rs:1-43](). The command `component.playground` generates a temporary isolated workspace instance, applies specified variant properties, renders a preview image, and executes code generation routines (`CodeLang`) [crates/engine/src/playground.rs:51-84]().

```mermaid
graph TD
    InspectTab["figcraft_ui_egui::dev_mode::draw"] --> PlaygroundModule["figcraft_engine::playground"]
    PlaygroundModule --> BuildCopy["playground::build"]
    BuildCopy --> SessionExec["figcraft_engine::Session::execute"]
    SessionExec --> CodeGen["figcraft_engine::codegen::code_for"]
    CodeGen --> OutputResult["serde_json::Value"]

    subclassCode PlaygroundModule,BuildCopy,SessionExec,CodeGen codeEntity;
```
*Diagram 4: Component Playground and Code Generation Workflow.*

Sources: `crates/ui-egui/src/dev_mode.rs:1-100()`, `crates/engine/src/playground.rs:1-84()`

---

## 5. Comments & Canvas Pins
The commenting infrastructure (`crates/ui-egui/src/comments.rs` and `crates/engine/src/cmd/comment.rs`) maintains canvas-pinned collaboration threads with support for filtering, sorting, emoji reactions, and `@mention` resolution [crates/ui-egui/src/comments.rs:1-66]().

Comments are organized through `CommentUi` state tracking open threads, draft creation positions, text editing buffers, and picker indices [crates/ui-egui/src/comments.rs:33-66](). Querying and filtering logic is handled by `crate::cmd::comment::Query`, supporting status filters (`Filter::Open`, `Resolved`, `Mine`, `Unread`) and sorting modes (`Sort::Date`, `Sort::Page`) [crates/engine/src/cmd/comment.rs:39-137](). When layers shift or undergo deletion, `follow_anchors` ensures pin persistence across document revision cycles [crates/engine/src/cmd/comment.rs:190-194]().

```mermaid
graph TD
    CommentUI["figcraft_ui_egui::comments::CommentUi"] --> CommentQuery["figcraft_engine::cmd::comment::query"]
    CommentQuery --> FilterLogic["comment::Filter::keeps"]
    CommentQuery --> SortLogic["comment::Sort"]
    CommentUI --> PinState["Pin Drag & Mention Picker"]
    CommentUI --> CommandExec["Session::execute comment.*"]

    subclassCode CommentUI,CommentQuery,FilterLogic,SortLogic codeEntity;
```
*Diagram 5: Comment Management and Query Architecture.*

Sources: `crates/ui-egui/src/comments.rs:1-66()`, `crates/engine/src/cmd/comment.rs:1-194()`

---

# Page: Theming, Icons & Localization

# Theming, Icons & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/figcraft/src/main.rs](apps/figcraft/src/main.rs)
- [crates/ui-egui/build.rs](crates/ui-egui/build.rs)
- [crates/ui-egui/locales/de.toml](crates/ui-egui/locales/de.toml)
- [crates/ui-egui/locales/en.toml](crates/ui-egui/locales/en.toml)
- [crates/ui-egui/locales/es-419.toml](crates/ui-egui/locales/es-419.toml)
- [crates/ui-egui/locales/es.toml](crates/ui-egui/locales/es.toml)
- [crates/ui-egui/locales/fr.toml](crates/ui-egui/locales/fr.toml)
- [crates/ui-egui/locales/ja.toml](crates/ui-egui/locales/ja.toml)
- [crates/ui-egui/locales/ko.toml](crates/ui-egui/locales/ko.toml)
- [crates/ui-egui/locales/pt-BR.toml](crates/ui-egui/locales/pt-BR.toml)
- [crates/ui-egui/locales/zh-Hans.toml](crates/ui-egui/locales/zh-Hans.toml)
- [crates/ui-egui/src/cjk.rs](crates/ui-egui/src/cjk.rs)
- [crates/ui-egui/src/home.rs](crates/ui-egui/src/home.rs)
- [crates/ui-egui/src/i18n.rs](crates/ui-egui/src/i18n.rs)
- [crates/ui-egui/src/i18n_tests.rs](crates/ui-egui/src/i18n_tests.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [docs/components-parity.md](docs/components-parity.md)
- [docs/localization-parity.md](docs/localization-parity.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/translating.md](docs/translating.md)

</details>



## Purpose and Scope

This page details the implementation of the UI visual layer, asset generation, internationalization (i18n), and typography handling within the `crates/ui-egui` crate and its supporting modules. This includes the theme engine (`[crates/ui-egui/src/theme.rs]()`), procedural icon generation, CJK (Chinese, Japanese, Korean) typography and punctuation rules (`[crates/ui-egui/src/cjk.rs]()`), the localization lookup infrastructure (`[crates/ui-egui/src/i18n.rs]()`), and translation verification tests (`[crates/ui-egui/src/i18n_tests.rs]()`).

Sources: `[crates/ui-egui/src/theme.rs](), [crates/ui-egui/src/cjk.rs](), [crates/ui-egui/src/i18n.rs](), [crates/ui-egui/src/i18n_tests.rs]()`

---

## Theme Engine & Styling

The theme engine governs the visual presentation of the egui-based application shell, panels, and canvas chrome. It configures color palettes, typography scales, spacing tokens, and widget interactive states.

- **Palette Definition**: Defines light and dark variants matching design tool ergonomics, ensuring high contrast for canvas bounding boxes, toolbars, and inspector inputs.
- **Style Injection**: Overrides default `egui::Style` and `egui::Visuals` parameters during application bootstrap to enforce consistent padding, corner radii, and stroke widths across panels.

```mermaid
Title: "Theme Application Data Flow"
flowchart TD
    subcode ["Code Entity Space"]
        A["crates/ui-egui/src/theme.rs"] -->|Configures| B["egui::Visuals"]
        B -->|Injects Palette| C["egui::Style"]
        C -->|Styles Widgets| D["FigApp UI Shell"]
    end
    sublang ["Natural Language Space"]
        N1["Design System Tokens"] -->|Maps to| A
        N2["Dark/Light Mode Preference"] -->|Selects| B
    end
```

Sources: `[crates/ui-egui/src/theme.rs]()`

---

## Procedural Icon System

FigCraft avoids external raster or SVG asset dependencies for UI icons by utilizing a procedural icon system. Icons are rendered dynamically using `egui::Painter` primitive commands (lines, paths, rects, circles).

- **Resolution Independence**: Procedural rendering allows icons to scale smoothly across high-DPI (Retina) displays without pixelation.
- **State Responsiveness**: Icon strokes, fills, and opacities adapt dynamically based on widget interaction states (hovered, active, disabled, selected) queried from the immediate-mode context.

```mermaid
Title: "Procedural Icon Execution Path"
flowchart TD
    subcode ["Code Entity Space"]
        E1["Widget State Request"] --> E2["egui::Painter Primitive Calls"]
        E2 --> E3["Vector Path Tessellation"]
        E3 --> E4["GPU Vertex Buffer"]
    end
    sublang ["Natural Language Space"]
        L1["User Interaction State"] --> E1
        L2["Crisp UI Glyph"] --> E4
    end
```

Sources: `[crates/ui-egui/src/main.rs]()`

---

## CJK Handling & Typography

Layout and rendering of East Asian scripts (Chinese, Japanese, Korean) require specialized handling for line breaking, punctuation sizing, font fallback sequences, and half-width/full-width conversion.

- **Punctuation Compression**: Full-width punctuation marks (`（）：，、。`) are handled according to CJK typographic conventions to avoid excessive whitespace tracking [crates/ui-egui/locales/zh-Hans.toml:1-6]().
- **Font Fallback Management**: System font scanning indexes available CJK typefaces, registering them into the text layout engine to prevent missing glyph fallback blocks [crates/apps/figcraft/src/main.rs:112-118]().
- **Spacing Rules**: Enforces specific spacing heuristics between Latin and CJK character classes [crates/ui-egui/locales/zh-Hans.toml:1-6]().

```mermaid
Title: "CJK Typography Pipeline"
flowchart TD
    subcode ["Code Entity Space"]
        C1["crates/ui-egui/src/cjk.rs"] --> C2["figcraft_text Font Database"]
        C2 --> C3["Text Shaping Engine"]
        C3 --> C4["egui Text Layout Pass"]
    end
    sublang ["Natural Language Space"]
        N1["Raw Unicode Text"] --> C1
        N2["Localized CJK Glyphs"] --> C4
    end
```

Sources: `[crates/ui-egui/src/cjk.rs](), [crates/apps/figcraft/src/main.rs:112-118](), [crates/ui-egui/locales/zh-Hans.toml:1-6]()`

---

## i18n Helpers & Locale Catalogs

Localization is structured around TOML-based translation catalogs located in `crates/ui-egui/locales/`. 

- **Lookup Functions**: The `[crates/ui-egui/src/i18n.rs]()` module exposes helper functions:
  - `tr("...")`: Standard static string lookup.
  - `trf(...)`: Formatted string lookup with placeholder substitution (e.g., `{name}`, `{n}`).
  - `trn(...)`: Plural-aware string selection based on numeric counts (`one`, `other`).
  - `tr_noop(...)`: Marks strings for extraction without immediate translation.
- **Catalog Structure**: Each locale (such as `en.toml`, `es.toml`, `zh-Hans.toml`, `ja.toml`, `ko.toml`, `fr.toml`, `de.toml`, `pt-BR.toml`) contains metadata and a `[ui]` table mapping English source strings to localized strings or plural rules [crates/ui-egui/locales/en.toml:1-137](), [crates/ui-egui/locales/es.toml:1-127]().

```mermaid
Title: "Localization Lookup Data Flow"
flowchart TD
    subcode ["Code Entity Space"]
        F1["trf(\"Hello {name}\", ...)"] --> F2["crates/ui-egui/src/i18n.rs"]
        F2 --> F3["Active Locale TOML Catalog"]
        F3 --> F4["Placeholder Interpolation"]
        F4 --> F5["Rendered UI String"]
    end
    sublang ["Natural Language Space"]
        S1["Source Key String"] --> F1
        S2["Translated & Formatted Text"] --> F5
    end
```

Sources: `[crates/ui-egui/src/i18n.rs](), [crates/ui-egui/locales/en.toml:1-137](), [crates/ui-egui/locales/es.toml:1-127]()`

---

## Translation Workflow & Validation

To maintain catalog integrity and prevent missing translation keys at runtime, FigCraft uses an automated verification test suite implemented in `[crates/ui-egui/src/i18n_tests.rs]().`

- **Key Parity Enforcement**: `used_keys()` extracts all string literals passed to `tr`, `trf`, `trn`, and `tr_noop` across source files, comparing them against keys present in `en.toml` [crates/ui-egui/src/i18n_tests.rs:153-166]().
- **Dynamic Label Inclusion**: `dynamic_labels()` gathers enumerations from engine modules (such as `ToolId`, blend modes, and menu structures) that are translated dynamically at runtime, ensuring they are accounted for in validation checks [crates/ui-egui/src/i18n_tests.rs:130-141]().
- **Completeness Gates**: The `COMPLETE` constant designates strict target languages (e.g., Spanish `es`) that must provide full translation coverage before passing release checks [crates/ui-egui/src/i18n_tests.rs:8-10]().

```mermaid
Title: "Translation Verification Workflow"
flowchart TD
    subcode ["Code Entity Space"]
        T1["used_keys()"] --> T3["I18n Test Suite"]
        T2["dynamic_labels()"] --> T3
        T3 --> T4["cargo test -p figcraft-ui-egui i18n"]
        T4 -->|Validates| T5["TOML Catalogs"]
    end
    sublang ["Natural Language Space"]
        L1["Source Code String Literals"] --> T1
        L2["Engine Enums & Menus"] --> T2
        L3["Missing Key Report"] --> T4
    end
```

Sources: `[crates/ui-egui/src/i18n_tests.rs:1-219]()`

---

# Page: Collaboration & Server

# Collaboration & Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/engine/src/live.rs](crates/engine/src/live.rs)
- [crates/ui-egui/src/live.rs](crates/ui-egui/src/live.rs)
- [docs/collab-protocol.md](docs/collab-protocol.md)
- [docs/collaboration-parity.md](docs/collaboration-parity.md)
- [docs/server.md](docs/server.md)

</details>



## Purpose and Scope
FigCraft provides a local-first design environment with optional real-time multiplayer and state synchronization capabilities. The collaboration subsystem coordinates multi-user editing, ephemeral presence, real-time sync, and standalone server hosting without requiring a central account registry. 

This page serves as a high-level overview of the collaboration and server architecture. For deeper technical specifics, refer to the child pages:
- Collab Protocol & CRDT Semantics (`#6.1`)
- Networking: collab-net & Live Sessions (`#6.2`)
- figcraft-server (`#6.3`)
- Online Sharing & Account Features (`#6.4`)

Sources: `[docs/collab-protocol.md:1-27]()`, `[crates/engine/src/live.rs:1-39]()`

---

## 6.1 Collab Protocol & CRDT Semantics

The collaboration protocol relies on state-based changes, property-level last-writer-wins (LWW) resolution, change batches, fractional indexing, and client-server state coordination. Rather than replaying arbitrary commands, clients transmit deterministic state changes ("property P of object O is now V") ordered by a central server authority `[docs/collab-protocol.md:29-60]`. Undo operations are strictly per-user, isolating local edit histories from remote modifications `[crates/engine/src/live.rs:10-18]`.

For detailed information on the diff/merge mechanics, change batch structures, client/server state machines, fractional indexing, and conflict resolution policies, see [Collab Protocol & CRDT Semantics](#6.1).

```mermaid
graph TD
    NLCollab["RealTimeMultiplayer"]
    NLProtocol["CRDTAndStateSync"]
    CodeProtocol["docs/collab-protocol.md"]
    CodeEngineLive["crates/engine/src/live.rs"]
    
    NLCollab --> CodeEngineLive
    NLProtocol --> CodeProtocol
```
Sources: `[docs/collab-protocol.md:1-60]`, `[crates/engine/src/live.rs:1-19]()`

---

## 6.2 Networking: collab-net & Live Sessions

Networking and session orchestration are managed through the `collab-net` library and engine integration points `[crates/engine/src/live.rs:1-8]`. The engine maintains user presence structures (`Presence`, `Peer`), connection statuses (`Status`), and role definitions (`Role::Host`, `Role::Guest`) via `[crates/engine/src/live.rs:89-140]`. The UI layer implements presence visualization, remote cursor gliding, participant avatars, spotlight modes, and cursor chat (`[crates/ui-egui/src/live.rs:1-15]()`).

For details on session hubs, join codes, guest link routing, rate limiting, and the `LiveLink` trait integration, see [Networking: collab-net & Live Sessions](#6.2).

```mermaid
graph TD
    NLSessions["LiveSessionsAndPresence"]
    NLNetwork["CollabNetTransport"]
    CodeLiveEngine["crates/engine/src/live.rs"]
    CodeLiveUi["crates/ui-egui/src/live.rs"]
    
    NLSessions --> CodeLiveEngine
    NLNetwork --> CodeLiveUi
```
Sources: `[crates/engine/src/live.rs:1-156]`, `[crates/ui-egui/src/live.rs:1-35]()`

---

## 6.3 figcraft-server

The standalone server application (`apps/figcraft-server`) handles document persistence, log compaction, share link management, and abuse limiting (`[docs/server.md:1-16]()`). Files published to the server are stored as snapshots combined with an append-only change log, ensuring confirmed modifications survive server restarts (`[docs/server.md:3-8]()`). Access is managed using share links (edit/view) and owner tokens without requiring user accounts (`[docs/server.md:9-15]()`).

For configuration parameters, deployment guides, server storage internals, and hardening scripts, see [figcraft-server](#6.3).

```mermaid
graph TD
    NLServer["StandaloneFigcraftServer"]
    NLPersistence["DiskPersistenceAndCompaction"]
    CodeServerDocs["docs/server.md"]
    
    NLServer --> CodeServerDocs
    NLPersistence --> CodeServerDocs
```
Sources: `[docs/server.md:1-47]()`

---

## 6.4 Online Sharing & Account Features

Online sharing features bridge desktop editing with cloud or self-hosted server publication. Users can publish documents directly from the application interface (`File ▸ Publish to server…`), manage access links via the Share popover, and recover unsaved work or online files through the Home screen's online documents view (`[docs/server.md:48-73]`, `[crates/ui-egui/src/live.rs:1-115]()`).

For detailed UI workflows, sharing permissions, and recovery semantics, see [Online Sharing & Account Features](#6.4).

Sources: `[docs/server.md:48-95]`, `[crates/ui-egui/src/live.rs:77-128]()`

---

# Page: Collab Protocol & CRDT Semantics

# Collab Protocol & CRDT Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/figcraft-cli/src/files.rs](apps/figcraft-cli/src/files.rs)
- [crates/collab-net/src/guest.rs](crates/collab-net/src/guest.rs)
- [crates/collab-net/src/join.rs](crates/collab-net/src/join.rs)
- [crates/collab-net/src/link.rs](crates/collab-net/src/link.rs)
- [crates/collab/src/change.rs](crates/collab/src/change.rs)
- [crates/collab/src/client.rs](crates/collab/src/client.rs)
- [crates/collab/src/diff_tests.rs](crates/collab/src/diff_tests.rs)
- [crates/collab/src/lib.rs](crates/collab/src/lib.rs)
- [crates/collab/src/merge_list_tests.rs](crates/collab/src/merge_list_tests.rs)
- [crates/collab/src/merge_tests.rs](crates/collab/src/merge_tests.rs)
- [crates/collab/src/message.rs](crates/collab/src/message.rs)
- [crates/collab/src/server.rs](crates/collab/src/server.rs)
- [crates/collab/src/sim_tests.rs](crates/collab/src/sim_tests.rs)
- [crates/engine/src/branch_versions_tests.rs](crates/engine/src/branch_versions_tests.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/live.rs](crates/engine/src/live.rs)
- [crates/format/src/lib.rs](crates/format/src/lib.rs)
- [crates/ui-egui/src/live.rs](crates/ui-egui/src/live.rs)
- [crates/ui-egui/src/versions.rs](crates/ui-egui/src/versions.rs)
- [docs/collab-protocol.md](docs/collab-protocol.md)
- [docs/collaboration-parity.md](docs/collaboration-parity.md)
- [docs/server.md](docs/server.md)

</details>



This page documents the real-time collaboration architecture and synchronization semantics of FigCraft, implemented primarily in `crates/collab` and `crates/collab-net`, and exposed through the engine layer in `crates/engine/src/live.rs`.

---

## 1. Design Rationale & Protocol Overview

FigCraft adopts a state-based synchronization model with a central ordering authority rather than operational transformation (OT) or general-purpose peer-to-peer CRDTs. 

- **WebSockets**: Long-lived, bidirectional, ordered streams (`tungstenite`) provide transport over `wss://` [docs/collab-protocol.md:31-48]().
- **Central Authority**: A session server (or a desktop instance acting as a host) assigns a monotonic sequence number to every accepted batch, resolving conflicts deterministically via Last-Writer-Wins (LWW) in server order [docs/collab-protocol.md:31-36]().
- **State-Based Diffing**: Commands execute locally on the issuing client. The resulting difference (`Diff`) between document states is computed and broadcast as a batch of property-level changes [docs/collab-protocol.md:55-60]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        ClientNode["figcraft_collab::Client"]
        ServerNode["figcraft_collab::Server"]
        ReplicaNode["figcraft_collab::Replica"]
        DiffNode["figcraft_collab::diff"]
    end

    subgraph "Natural Language Space"
        ClientApp["Client App / Editor"] -->|Issues Command| DiffNode
        DiffNode -->|Produces Change Batch| ClientNode
        ClientNode -->|Sends Binary Message| ServerNode
        ServerNode -->|Assigns Sequence # & Rebroadcasts| ReplicaNode
    end

    ClientNode -.-> ClientApp
    ServerNode -.-> ServerNode

    style ClientNode fill:#fff,stroke:#333,stroke-width:1px
    style ServerNode fill:#fff,stroke:#333,stroke-width:1px
    style ReplicaNode fill:#fff,stroke:#333,stroke-width:1px
    style DiffNode fill:#fff,stroke:#333,stroke-width:1px
```

*Sources: [docs/collab-protocol.md:31-64](), [crates/collab/src/lib.rs:1-22]*

---

## 2. Identifiers & ID Spaces

To prevent collision during concurrent object creation across multiple clients without central coordination, FigCraft partitions ID spaces using high and low bits:

- **Client ID**: Assigned by the server upon join as a 32-bit integer. Server counters start above any client ID space already used by node IDs in the file [docs/collab-protocol.md:69-73]().
- **Node IDs**: Formed via `client_id << 32 | counter`, handled by `Document::alloc_id` [docs/collab-protocol.md:74-78]().
- **Document-Level IDs**: Styles (`S:<n>`), variables (`VariableID:<n>`), collections (`VariableCollectionId:<n>`), modes, and comment threads are allocated similarly from the client's ID space to prevent concurrent creation overwrites [docs/collab-protocol.md:84-90]().

```mermaid
graph LR
    IdAllocation["Document::alloc_id"] --> BitShift["client_id << 32 | counter"]
    BitShift --> UniqueNodeId["Unique NodeId Across Replicas"]

    style IdAllocation fill:#fff,stroke:#333,stroke-width:1px
    style BitShift fill:#fff,stroke:#333,stroke-width:1px
    style UniqueNodeId fill:#fff,stroke:#333,stroke-width:1px
```

*Sources: [docs/collab-protocol.md:65-94]()*

---

## 3. Diffing, Changes & Batches

When a local command mutates a `Document`, `crates/collab/src/diff.rs` computes a `Diff` containing granular `Change` descriptors targeting specific properties, entries, or node structures.

- **`Target` & `Prop`**: Identifies whether a change modifies node properties, text runs, transform matrices, or collection maps [crates/collab/src/change.rs:1-40]().
- **`Replica`**: Encapsulates the synced document state and fractional indices (`frac`) for ordering lists (such as layer child order) [crates/collab/src/lib.rs:6-10]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        DocBefore["figcraft_doc::Document"]
        DocAfter["figcraft_doc::Document"]
        DiffFn["figcraft_collab::diff"]
        BatchStruct["figcraft_collab::change::Change"]
        ReplicaApply["figcraft_collab::Replica::apply"]
    end

    subgraph "Natural Language Space"
        DocBefore -->|Modified by Command| DocAfter
        DocBefore --> DiffFn
        DocAfter --> DiffFn
        DiffFn -->|Outputs| BatchStruct
        BatchStruct -->|Applied via| ReplicaApply
    end

    style DocBefore fill:#fff,stroke:#333,stroke-width:1px
    style DocAfter fill:#fff,stroke:#333,stroke-width:1px
    style DiffFn fill:#fff,stroke:#333,stroke-width:1px
    style BatchStruct fill:#fff,stroke:#333,stroke-width:1px
    style ReplicaApply fill:#fff,stroke:#333,stroke-width:1px
```

*Sources: [crates/collab/src/lib.rs:6-10](), [crates/collab/src/diff.rs:1-30](), [crates/collab/src/change.rs:1-40]*

---

## 4. Last-Writer-Wins (LWW) & Server Ordering

The `Server` (`crates/collab/src/server.rs`) acts as the single source of truth for message sequencing:
1. Receives client change batches.
2. Assigns a monotonically increasing sequence number via its `Journal`.
3. Validates that referenced nodes exist and that ID allocation rules are respected [docs/collab-protocol.md:31-36]().
4. Rebroadcasts the ordered batch to all connected clients.
5. Conflicts on individual properties are resolved via Last-Writer-Wins based on server sequence order [docs/collab-protocol.md:52-54]().

*Sources: [crates/collab/src/server.rs:1-47](), [docs/collab-protocol.md:31-54]*

---

## 5. Client/Server State Machines & Reconnection

Clients maintain an optimistic local state while queueing or transmitting changes. The connection lifecycle is managed across `crates/collab-net/src/guest.rs` and `crates/engine/src/live.rs`.

- **Status Machine**: Tracked via `Status` (`Off`, `Connecting`, `Live`, `Reconnecting`, `Failed`) [crates/engine/src/live.rs:90-104]().
- **Reconnection & Catch-Up**: If a WebSocket drops, `Guest` attempts reconnection with exponential backoff. The server dispatches missed batches or a full state snapshot if the client falls outside the log window [crates/collab/src/lib.rs:16-17](), [crates/collab-net/src/guest.rs:1-10]().

*Sources: [crates/engine/src/live.rs:90-132](), [crates/collab-net/src/guest.rs:1-87](), [crates/collab/src/lib.rs:16-17]*

---

## 6. Per-User Undo & Branch Merging

Collaboration history separates personal actions from global events:
- **Per-User Undo**: `Client` records local user steps in an independent undo stack (`Client::undo`). Undoing rolls back only the user's non-conflicting local modifications without overwriting concurrent remote changes made by others [crates/collab/src/client.rs:1-41](), [crates/engine/src/live.rs:13-18]().
- **3-Way Merge (`crates/collab/src/merge.rs`)**: Used for branch workflows, comparing a branch against its base document state to identify conflicting property modifications or structural deletions [crates/collab/src/lib.rs:18-19](), [crates/format/src/lib.rs:133-161]().

*Sources: [crates/collab/src/client.rs:1-41](), [crates/collab/src/merge.rs:1-30](), [crates/engine/src/live.rs:13-18](), [crates/format/src/lib.rs:133-161]*

---

# Page: Networking: collab-net & Live Sessions

# Networking: collab-net & Live Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/figcraft-server/src/abuse.rs](apps/figcraft-server/src/abuse.rs)
- [apps/figcraft-server/src/codes_tests.rs](apps/figcraft-server/src/codes_tests.rs)
- [apps/figcraft-server/src/lib.rs](apps/figcraft-server/src/lib.rs)
- [apps/figcraft-server/src/store.rs](apps/figcraft-server/src/store.rs)
- [crates/collab-net/src/code_tests.rs](crates/collab-net/src/code_tests.rs)
- [crates/collab-net/src/hub.rs](crates/collab-net/src/hub.rs)
- [crates/collab-net/src/lib.rs](crates/collab-net/src/lib.rs)
- [crates/collab-net/src/manage.rs](crates/collab-net/src/manage.rs)
- [crates/collab-net/src/net.rs](crates/collab-net/src/net.rs)
- [crates/collab-net/src/queue_tests.rs](crates/collab-net/src/queue_tests.rs)
- [crates/collab-net/src/sessions.rs](crates/collab-net/src/sessions.rs)
- [crates/collab-net/src/sessions_tests.rs](crates/collab-net/src/sessions_tests.rs)
- [crates/collab-net/src/web.rs](crates/collab-net/src/web.rs)
- [crates/engine/src/live_share_tests.rs](crates/engine/src/live_share_tests.rs)
- [packaging/server/install.sh](packaging/server/install.sh)

</details>



## Purpose and Scope
This page details the networking architecture of FigCraft, implemented primarily in the `collab-net` crate and the `figcraft-server` application [apps/figcraft-server/src/lib.rs:1-10](). It covers the multi-threaded WebSocket hub model [crates/collab-net/src/hub.rs:1-23](), transport layer primitives (`Duplex`, `Meter`, `Readers`) [crates/collab-net/src/net.rs:1-58](), client-side web and native adapters implementing the `LiveLink` trait [crates/collab-net/src/web.rs:143-171](), share link generation, join codes, and anti-abuse flow control [apps/figcraft-server/src/abuse.rs:1-14]().

---

## 1. Hub Architecture and Message Routing

The networking hub serves one file (when hosted locally by the desktop application) or many files concurrently (when running inside `figcraft-server`) [crates/collab-net/src/hub.rs:1-10](). It operates via a dedicated hub thread that owns a collaboration core `Server` instance per open file, paired with a WebSocket listener [crates/collab-net/src/hub.rs:1-3]().

Connections are split into separate reader and writer threads (`Duplex`) communicating over raw TCP or TLS [crates/collab-net/src/net.rs:1-8](). Write operations acquire a single connection lock to prevent frame interleaving [crates/collab-net/src/net.rs:5-8]().

```mermaid
graph TD
    subcode["Collab-Net Hub Entities"]
    TcpListener["TcpListener (crates/collab-net/src/hub.rs)"] -->|Accepts| TcpStream["TcpStream"]
    TcpStream -->|Split| DuplexRead["Duplex (Read)"]
    TcpStream -->|Split| DuplexWrite["Duplex (Write)"]
    DuplexRead -->|Reader Thread| HubThread["Hub Thread (Server per file)"]
    HubThread -->|Writes via Queue| DuplexWrite
    HubThread -->|Calls| BackendImpl["Backend trait (apps/figcraft-server/src/store.rs)"]
```
*Sources: [crates/collab-net/src/hub.rs:1-23](), [crates/collab-net/src/net.rs:1-45]()*

The hub abstracts persistence and access control behind the `Backend` trait [crates/collab-net/src/hub.rs:118-120]():

```rust
pub trait Backend: Send + 'static {
    fn admit(&mut self, file: &str, token: &str) -> Result<Admission, String>;
    fn open(&mut self, file: &str) -> Result<Server, String>;
    fn changed(&mut self, _file: &str, _server: &mut Server) {}
    fn flush(&mut self) -> Vec<String> { Vec::new() }
    fn room(&mut self, _file: &str, _server: &Server, _bytes: usize) -> Result<(), String> { Ok(()) }
    fn idle(&mut self, _file: &str, _server: &mut Server) -> bool { false }
    fn stop(&mut self, _open: Vec<(&str, &mut Server)>) {}
}
```
*Sources: [crates/collab-net/src/hub.rs:120-150]()*

---

## 2. Platform Transport and `LiveLink` Trait

The engine interacts with networking through the `LiveLink` trait, allowing the engine state machine to remain platform-agnostic while supporting native multi-threading and single-threaded WASM environments.

For native targets, `NetLink` manages background guest/host loops. For browser builds (`crates/collab-net/src/web.rs`), the transport is bound to browser WebSocket APIs (`web-sys`) using a thread-local table of active sessions (`GUESTS`) [crates/collab-net/src/web.rs:58-61]().

```mermaid
graph TD
    subcode["Wasm and Native Transport Entities"]
    Engine["Session (crates/engine/src/lib.rs)"] -->|Calls| LiveTrait["LiveLink trait (crates/engine/src/live.rs)"]
    LiveTrait -.->|Native Impl| NetLinkNative["NetLink (crates/collab-net/src/link.rs)"]
    LiveTrait -.->|Browser Impl| NetLinkWasm["NetLink (crates/collab-net/src/web.rs)"]
    NetLinkWasm -->|Uses Thread-Local Table| GUESTS["GUESTS map (crates/collab-net/src/web.rs)"]
    GUESTS -->|Drives Timer| Driver["Driver<BrowserSocket> (crates/collab-net/src/driver.rs)"]
    Driver -->|WebSocket API| BrowserSocket["BrowserSocket (crates/collab-net/src/web.rs)"]
```
*Sources: [crates/collab-net/src/web.rs:37-75](), [crates/collab-net/src/lib.rs:1-15]*

---

## 3. Sessions, Join Codes & Guest Links

Clients join live sessions via structured URLs (`figcraft://join?server=...&file=...&token=...`) or short numeric/alphanumeric join codes [crates/collab-net/src/manage.rs:84-98](). 

The `Sessions` collection multiplexes multiple active document rooms within a single app instance, routing incoming events into per-document mailboxes (`Inbox`) and waking the egui event loop via registered wakers [crates/collab-net/src/sessions_tests.rs:19-45]().

| Action | Function / RPC | Description |
| :--- | :--- | :--- |
| **Request Execution** | `manage::request` | Sends administrative commands (`Admin`) using a server key [crates/collab-net/src/manage.rs:24-43](). |
| **Hosting Query** | `manage::hosting` | Fetches session metadata using an owner token [crates/collab-net/src/manage.rs:50-82](). |
| **Code Resolution** | `manage::resolve` | Maps a human-readable join code to a target file ID and secret token [crates/collab-net/src/manage.rs:84-98](). |
| **Link Rotation** | `manage::share` | Revokes old share links and provisions new `Edit` / `View` permissions [crates/collab-net/src/manage.rs:105-142](). |

*Sources: [crates/collab-net/src/manage.rs:24-142](), [crates/collab-net/src/sessions_tests.rs:19-45]*

---

## 4. Network Limits, Queueing & Flow Control

To protect servers from denial-of-service vectors and memory exhaustion, `collab-net` enforces strict per-address limits and reader/writer buffer budgeting [crates/collab-net/src/net.rs:107-121]().

### Flow Control Mechanisms
* **`Meter` and `Readers`**: Track half-read message bytes across individual connections and aggregated IP subnets (`ip_key`) [crates/collab-net/src/net.rs:60-121](). If the total system buffer allocation (`max_all`) or per-block limits (`max_block`) are exceeded, the hub automatically invokes `Readers::shed_biggest`, forcibly shutting down the connection holding the largest unprocessed buffer [crates/collab-net/src/net.rs:79-94]().
* **Abuse Rate Limiting**: `apps/figcraft-server/src/abuse.rs` implements token buckets (`Bucket`) for distinct actions (`Action::Connect`, `Action::Publish`, `Action::Message`, `Action::Presence`, `Action::Download`, `Action::Code`) [apps/figcraft-server/src/abuse.rs:56-69](). IPv6 addresses are grouped by `/48`, `/56`, and `/64` blocks to prevent proxy tunnel amplification attacks [apps/figcraft-server/src/abuse.rs:1-8]().
* **Join Code Lockouts**: Repeated incorrect join code attempts trigger temporary IP lockouts (`CODE_LOCKOUT`, `WRONG_CODES`) [apps/figcraft-server/src/abuse.rs:37-44]().

```mermaid
graph TD
    subcode["Abuse Mitigation and Metering Entities"]
    IncomingData["Incoming Socket Data"] -->|Evaluates| Meter["Meter struct (crates/collab-net/src/net.rs)"]
    Meter -->|Tracks Buffer Usage| ReadersRegistry["Readers struct (crates/collab-net/src/net.rs)"]
    ReadersRegistry -->|Exceeds Budget| Shed["Readers::shed_biggest() (crates/collab-net/src/net.rs)"]
    
    ClientAction["Client Request / Action"] -->|Checked by| AbuseEngine["Abuse struct (apps/figcraft-server/src/abuse.rs)"]
    AbuseEngine -->|Token Bucket Check| Bucket["Bucket struct (crates/collab-net/src/net.rs)"]
    AbuseEngine -->|Too Many Wrong Codes| Lockout["Code Lockout / Rate Limiting (apps/figcraft-server/src/abuse.rs)"]
```
*Sources: [crates/collab-net/src/net.rs:60-170](), [apps/figcraft-server/src/abuse.rs:1-143]*

---

# Page: figcraft-server

# figcraft-server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [apps/figcraft-server/Cargo.toml](apps/figcraft-server/Cargo.toml)
- [apps/figcraft-server/src/abuse.rs](apps/figcraft-server/src/abuse.rs)
- [apps/figcraft-server/src/config.rs](apps/figcraft-server/src/config.rs)
- [apps/figcraft-server/src/directory.rs](apps/figcraft-server/src/directory.rs)
- [apps/figcraft-server/src/directory_tests.rs](apps/figcraft-server/src/directory_tests.rs)
- [apps/figcraft-server/src/disk.rs](apps/figcraft-server/src/disk.rs)
- [apps/figcraft-server/src/hardening_tests.rs](apps/figcraft-server/src/hardening_tests.rs)
- [apps/figcraft-server/src/lib.rs](apps/figcraft-server/src/lib.rs)
- [apps/figcraft-server/src/store.rs](apps/figcraft-server/src/store.rs)
- [apps/figcraft-server/src/test_util.rs](apps/figcraft-server/src/test_util.rs)
- [crates/collab-net/src/hub.rs](crates/collab-net/src/hub.rs)
- [crates/collab-net/src/limits.rs](crates/collab-net/src/limits.rs)
- [crates/collab-net/src/net.rs](crates/collab-net/src/net.rs)
- [crates/collab-net/src/queue_tests.rs](crates/collab-net/src/queue_tests.rs)
- [packaging/server/install.sh](packaging/server/install.sh)

</details>



## Purpose and Scope

`figcraft-server` is the standalone real-time collaboration server for FigCraft. It implements multi-file management, persistent storage via snapshots and append-only journals, share-link authorization, public/private publishing controls, abuse mitigation (token bucket rate limiting), plugin directory hosting, and robust resource exhaustion defenses. It leverages the multi-tenant real-time collaboration hub provided by `figcraft-collab-net` [apps/figcraft-server/src/lib.rs:1-10].

---

## 1. Configuration Architecture (`Config`)

The server configuration is loaded hierarchically: built-in defaults are overridden by a TOML configuration file (`--config server.toml`), which can be further overridden by command-line flags [apps/figcraft-server/src/config.rs:1-2]. 

The primary configuration settings are structured within the `Config` struct, which governs listening sockets, data paths, memory caps, compaction thresholds, and public hosting rules [apps/figcraft-server/src/config.rs:17-72]. Defaults are tailored for safe local development (`127.0.0.1:47900`), while production servers configure public exposure, reverse proxies, and anti-abuse properties [apps/figcraft-server/src/config.rs:74-104].

```rust
// Configuration loading entry point
pub fn load(path: &Path) -> Result<Config, String>
```
*Cited from [apps/figcraft-server/src/config.rs:107-111]().*

Validation rules check for required security parameters when public publishing (`open_publish = true`) is enabled, such as validating `operator_contact` and ensuring `trusted_proxy` is specified when behind reverse proxies like Caddy or Nginx [apps/figcraft-server/src/config.rs:136-154].

Sources:
- [apps/figcraft-server/src/config.rs:1-302]()

---

## 2. Store & Disk Persistence (`Store`, `disk`)

The server maintains state in a structured data directory managed by the `Store` struct [apps/figcraft-server/src/store.rs:1-18]. The persistence layout on disk follows a strict hierarchy:

```text
<data>/LOCK                    held while a server uses it
<data>/server.json             where the running server listens
<data>/server.key              the server key for administrative file ops
<data>/files/<id>/meta.json    metadata (name, created, updated, sequence number)
<data>/files/<id>/links.json   share links and access permissions
<data>/files/<id>/snapshot.bin binary session state at last compaction
<data>/files/<id>/log.bin      append-only journal of changes since snapshot
<data>/files/<id>/library.bin  published team library archive (.figcraft)
<data>/files/<id>/usage.json   cross-file library usage reports
<data>/plugins/                plugin directory
<data>/blocked.json            operator-blocked IP addresses
<data>/reports.json            abuse reports submitted by clients
```
*Cited from [apps/figcraft-server/src/store.rs:1-18]().*

### Store Backend Implementation

`Store` implements the `Backend` trait defined in the networking hub [crates/collab-net/src/hub.rs:120-150]. This bridges persistent disk storage with real-time in-memory `Server` instances [apps/figcraft-server/src/store.rs:39-46].

Title: Store to Hub Backend Integration
```mermaid
graph TD
    "Hosting"["Hosting crates/collab-net/src/hub.rs"] -->|"serves via"| "Backend"["Backend crates/collab-net/src/hub.rs"]
    "Store"["Store apps/figcraft-server/src/store.rs"] -.->|"implements"| "Backend"
    "Store" -->|"manages"| "Server"["Server figcraft_collab::Server"]
    "Store" -->|"persists via"| "disk"["disk apps/figcraft-server/src/disk.rs"]
    
    subgraph "Code Space"
    "Store"
    "Backend"
    "Hosting"
    "Server"
    "disk"
    end
```
Sources:
- [apps/figcraft-server/src/store.rs:1-1482]()
- [crates/collab-net/src/hub.rs:120-150]()

---

## 3. Abuse Mitigation & Rate Limiting (`Abuse`, `net`)

To protect against resource exhaustion and denial-of-service attacks, `figcraft-server` applies multi-layered rate limiting and block-based address aggregation [apps/figcraft-server/src/abuse.rs:1-14].

### Token Bucket Rate Limiting

The `Abuse` tracker maintains sliding token buckets per address block using `ip_blocks()` (IPv4 addresses, or IPv6 `/64`, `/56`, and `/48` blocks) [apps/figcraft-server/src/abuse.rs:1-4]. This prevents VPN/tunnel endpoints from circumventing limits by rotating addresses within the same subnet.

```rust
pub struct Abuse {
    cfg: AbuseConfig,
    table: HashMap<Block, Address>,
    publishes: Bucket,
    wrong_codes: Bucket,
}
```
*Cited from [apps/figcraft-server/src/abuse.rs:88-95]().*

### Transport-Level Backpressure (`Meter`)

In addition to application-level throttling, `figcraft-collab-net` uses `Meter` and `Readers` to track half-read message sizes and queued bytes across sockets [crates/collab-net/src/net.rs:112-121]. If global memory consumption for incoming or outgoing buffers exceeds thresholds, the system sheds the biggest consumer connection [crates/collab-net/src/net.rs:79-94].

Title: Abuse and Metering Architecture
```mermaid
graph TD
    "ClientSocket"["TcpStream"] -->|"reads bytes"| "Duplex"["Duplex crates/collab-net/src/net.rs"]
    "Duplex" -->|"tracks allocation"| "Meter"["Meter crates/collab-net/src/net.rs"]
    "Meter" -->|"queries policy"| "Abuse"["Abuse apps/figcraft-server/src/abuse.rs"]
    "Abuse" -->|"enforces limits"| "Config"["Config apps/figcraft-server/src/config.rs"]
    
    subgraph "Code Space"
    "Duplex"
    "Meter"
    "Abuse"
    "Config"
    end
```
Sources:
- [apps/figcraft-server/src/abuse.rs:1-227]()
- [crates/collab-net/src/net.rs:60-173]()

---

## 4. Plugin Directory (`directory`)

The server hosts a verified plugin directory under `<data>/plugins/` [apps/figcraft-server/src/store.rs:15]. Plugin bundles are validated against strict structural and safety requirements using `figcraft-plugin` before being accepted into the directory [apps/figcraft-server/Cargo.toml:24-25]. The directory enforces storage caps (`max_plugins`, `max_plugin_mb`, `max_plugins_mb`) to prevent disk exhaustion [apps/figcraft-server/src/config.rs:42-47].

Sources:
- [apps/figcraft-server/src/directory.rs:1-298]()
- [apps/figcraft-server/src/config.rs:42-47]()

---

## 5. Security Hardening & Threat Analysis (`hardening_tests`)

`figcraft-server` includes an extensive test suite (`hardening_tests.rs`) that directly validates mitigations against security review findings:

| Identifier | Threat Vector | Mitigation Strategy & Code Validation |
| :--- | :--- | :--- |
| **H1** | Zip-bomb library archives | Enforces strict maximum file and uncompressed size bounds during library ingestion (`publish_library`) [apps/figcraft-server/src/hardening_tests.rs:124-141]. |
| **H2** | Slow reader queue exhaustion | Capped output queues and disconnect mechanisms for clients failing to read data [apps/figcraft-server/src/hardening_tests.rs:145-152]. |
| **H3** | Unbounded log growth & disk write failures | Automatic log compaction and `min_free_bytes` disk space checks [apps/figcraft-server/src/store.rs:73-77, 115-118]. |
| **M1** | Request amplification / file rewriting | Batched durability flushes via `Backend::flush` [crates/collab-net/src/hub.rs:134-136]. |
| **M2** | Oversized messages and busy hub | WebSocket frame limits (`max_message_size`) and in-flight request limits [crates/collab-net/src/net.rs:24-26, crates/collab-net/src/limits.rs:46-48]. |
| **M3** | IPv6 block flooding & resource hogging | `/64`, `/56`, and `/48` subnet aggregation in `Abuse` tracking [apps/figcraft-server/src/abuse.rs:1-4]. |
| **M4** | Revoked link connections | Immediate session disconnection upon link revocation in `Admin` handlers [crates/collab-net/src/hub.rs:72-80]. |
| **L6** | Data directory permissions | Strict directory file system permissions established at startup [apps/figcraft-server/src/hardening_tests.rs:1-7]. |
| **L7** | Download rate abuse | Token bucket rate limiting on team library and plugin binary downloads (`DOWNLOAD_RATE`) [apps/figcraft-server/src/store.rs:98-100]. |

Sources:
- [apps/figcraft-server/src/hardening_tests.rs:1-787]()

---

## 6. Deployment & System Integration (`install.sh`)

Production deployments on Debian or Ubuntu are automated via `packaging/server/install.sh` [packaging/server/install.sh:1-15]. The deployment script handles:
1. **Dependency management**: Installing `curl`, `ca-certificates`, `tar`, `caddy`, and `ufw` [packaging/server/install.sh:132-134].
2. **Build isolation**: Compiling `figcraft-server` from release archives or source trees as an unprivileged user with swap allocation [packaging/server/install.sh:7-13].
3. **Reverse Proxy Configuration**: Automatically integrating with Caddy to provide automatic TLS certification for the configured domain [packaging/server/install.sh:65-77].
4. **Service Management**: Installing and enabling systemd service units and firewall rules [packaging/server/install.sh:11-13].

Sources:
- [packaging/server/install.sh:1-414]()

---

# Page: Online Sharing & Account Features

# Online Sharing & Account Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/figcraft/src/recovery.rs](apps/figcraft/src/recovery.rs)
- [apps/figcraft/src/recovery_online_tests.rs](apps/figcraft/src/recovery_online_tests.rs)
- [crates/engine/src/online.rs](crates/engine/src/online.rs)
- [crates/engine/src/online_tests.rs](crates/engine/src/online_tests.rs)
- [crates/ui-egui/src/online.rs](crates/ui-egui/src/online.rs)
- [docs/online-sharing-terms.md](docs/online-sharing-terms.md)

</details>



## Purpose and Scope
This page details the technical architecture of FigCraft's online sharing capabilities, user interface panels for managing cloud-hosted documents, engine-level recordkeeping of remote assets and owner credentials, and robust crash recovery mechanisms for both local and online workspaces. It also documents the operational terms and privacy considerations associated with public collaboration servers (`collab.craftapps.dev`).

---

## 1. Online Mode UI & Home Section
The online user interface is managed via the Home screen's Online section (`crates/ui-egui/src/online.rs`). It tracks documents published or shared remotely from the local machine (`collab.files`). 

### State Management & Background Polling
UI-only state is encapsulated in the `OnlineUi` struct, tracking layout frames, rename states, and removal confirmation dialogs (`crates/ui-egui/src/online.rs:30-38`). Network operations are handled asynchronously in the background so that the UI thread does not block:
- `refresh()` queries servers once when the section becomes active if cached records exist (`crates/ui-egui/src/online.rs:58-62`).
- `manage()` executes administrative requests like renaming or unsharing via the `collab.manageFile` service channel (`crates/ui-egui/src/online.rs:66-72`).
- `open()` re-opens an online record as its owner using `collab.openFile` (`crates/ui-egui/src/online.rs:75-82`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserClicksOnlineTab["User opens Home Online section"] --> AppTriggersRefresh["App requests server status refresh"]
        UserManagesFile["User renames or removes file"] --> AppCallsManage["App invokes background management action"]
    end

    subgraph "Code Entity Space"
        AppTriggersRefresh --> RefreshFn["refresh(app: &mut FigApp, ctx: &egui::Context) crates/ui-egui/src/online.rs:58"]
        UserManagesFile --> ManageFn["manage(app, ctx, f, action, extra, done) crates/ui-egui/src/online.rs:66"]
        RefreshFn --> OnlineUiState["OnlineUi struct crates/ui-egui/src/online.rs:30"]
        ManageFn --> CollabManage["collab.manageFile service call"]
    end
```
*Sources: `crates/ui-egui/src/online.rs:30-82`*

---

## 2. Engine Online State & Preferences
The engine tracks remote files independently from local document storage by persisting metadata inside user preferences (`crates/engine/src/online.rs:1-15`).

### The `OnlineFile` Structure and Security
Each file owned by the user is recorded as an `OnlineFile` struct (`crates/engine/src/online.rs:46-70`). Sensitive credentials—specifically the `owner` token—are handled with strict privacy constraints:
- Stored exclusively in local preferences (`Prefs::online_files`), never inside the document structure.
- Excluded from `Debug` formatting implementations (`crates/engine/src/online.rs:72-82`).
- Omitted from command execution results, which only return boolean flags like `hasOwnerToken: true`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PublishFile["Publish or share file online"] --> StoreOwnerToken["Store owner password locally in preferences"]
        QueryStatus["List online documents"] --> FilterStaleFiles["Verify file existence against remote server"]
    end

    subgraph "Code Entity Space"
        PublishFile --> OnlineFileStruct["OnlineFile struct crates/engine/src/online.rs:46"]
        StoreOwnerToken --> PrefsOnlineFiles["Prefs::online_files field"]
        QueryStatus --> FileStateEnum["FileState Enum crates/engine/src/online.rs:33"]
        FilterStaleFiles --> CleanMethod["OnlineFile::clean() crates/engine/src/online.rs:145"]
    end
```
*Sources: `crates/engine/src/online.rs:1-164`*

### Server Address Canonicalization
To prevent duplicate entries and handle proxy endpoints cleanly, server addresses are normalized using helper utilities:
- `plain_server()` strips query parameters (`crates/engine/src/online.rs:113-115`).
- `same_server()` compares endpoints accounting for default ports, case-insensitivity, and trailing slashes (`crates/engine/src/online.rs:118-126`).
- `server_host()` extracts domain hostnames for UI presentation (`crates/engine/src/online.rs:128-132`).

*Sources: `crates/engine/src/online.rs:113-132`*

---

## 3. Recovery & Unsaved Work Integration
To mitigate data loss from sudden crashes, forced quits, or power cuts, the desktop application maintains automatic background recovery copies (`apps/figcraft/src/recovery.rs:1-18`).

### Recovery Tick and Sidecar Notes
Every `INTERVAL` seconds (10.0 seconds), modified documents are written atomically to `Recovery/<pid>/<uid>.figcraft` within the configuration directory (`apps/figcraft/src/recovery.rs:28-50, 123-149`). 

For documents associated with online files, a sidecar note (`<uid>.online`) is written containing the server address, file ID, and last known synchronization sequence (`apps/figcraft/src/recovery.rs:9-17`). Tokens are deliberately excluded from these recovery notes.

```
Recovery Directory Layout:
├── <pid>/
│   ├── lock
│   ├── <uid>.figcraft
│   └── <uid>.online
```

Upon application startup, orphan directories whose lock files are free are claimed by the recovery subsystem (`apps/figcraft/src/recovery.rs:40-77`). Online files are re-joined as their owner (`collab.recoverFile`), keeping the recovery copy active until the outcome is reconciled with the remote server via `Recovery::settle()` (`apps/figcraft/src/recovery.rs:101-120`).

*Sources: `apps/figcraft/src/recovery.rs:1-149`, `apps/figcraft/src/recovery_online_tests.rs:1-169`*

---

## 4. Sharing Terms, Privacy & Security
When utilizing public collaboration services such as `collab.craftapps.dev` via the **Share ▸ Online** action, specific service parameters apply (`docs/online-sharing-terms.md:1-11`):

- **Experimental Preview Status:** Offered free and without uptime guarantees or relied-upon backups. Files are retained until explicitly removed or until inactive for **30 days** (`docs/online-sharing-terms.md:18-31`).
- **Data Collection Policy:** Stored data includes the file payload, active participant display names/cursors (retained only during active connection), hashed share links/join codes, and IP addresses used strictly for rate-limiting and abuse mitigation. No user accounts, tracking cookies, or advertising telemetry are used (`docs/online-sharing-terms.md:32-39`).
- **Encryption Limitations:** Connections are secured via Transport Layer Security (TLS), but files are stored unencrypted at rest on the server. Confidential or sensitive material should not be hosted on public instances (`docs/online-sharing-terms.md:41-46`).
- **Access Control:** Possession of an edit/view link or code constitutes full authorization. Invoking "Stop Sharing" immediately revokes active tokens and disconnects remote peers (`docs/online-sharing-terms.md:48-52`).

*Sources: `docs/online-sharing-terms.md:1-86`*

---

# Page: Automation Interfaces

# Automation Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/tools.rs](crates/engine/src/tools.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [docs/cli.md](docs/cli.md)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/parity-checklist.md](docs/parity-checklist.md)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



## Purpose and Scope

This page provides an architectural overview of FigCraft's automation interfaces, which enable programmatic control, headless execution, agent integration, and extensible sandboxing. FigCraft exposes several entry points for automated workflows, ranging from command-line file conversion to real-time localhost JSON inter-process communication (IPC), Model Context Protocol (MCP) servers, and WebAssembly-based plugin runtimes. 

For deep technical details, see the child pages:
- [figcraft-cli](#7.1) — CLI subcommands (`info`, `export`, `convert`, `render`, `run`, `mcp`, `perf`), file handling, and performance profiling.
- [Control Protocol](#7.2) — Localhost JSON IPC (`ControlRequest`/`ControlReply`, drain and handle loops, `ui.*` and `engine.execute` methods, and viewport screenshots).
- [MCP Server & Tooling](#7.3) — `crates/mcp` tool definitions, property normalization, agent workflows, and attaching to a running desktop app instance.
- [Plugin System](#7.4) — `wasmi` sandbox integration, plugin SDK, example plugins, directory browsing UI, and server hosting.

---

## Automation Architecture Overview

FigCraft decouples document mutation and rendering from its frontend shells (`ui-egui`) and native binaries (`apps/figcraft`, `figcraft-cli`), allowing identical core commands to be driven interactively by users or programmatically by scripts, agents, and local sockets.

```mermaid
graph TD
    CLI[""figcraft-cli""_docs/cli.md] -->|Headless Commands| Engine[""figcraft_engine::Session""_crates/ui-egui/src/lib.rs]
    Agent[""MCP Agent""_docs/control-protocol.md] -->|Stdio / Socket| MCP[""crates/mcp""_docs/cli.md]
    MCP --> Engine
    App[""apps/figcraft""_docs/control-protocol.md] -->|Localhost IPC| ControlServer[""apps/figcraft/src/control_server.rs""_docs/control-protocol.md]
    ControlServer -->|Drain Queue| UI[""crates/ui-egui/src/control.rs""_crates/ui-egui/src/control.rs]
    UI --> Engine
    Plugin[""wasmi Plugin SDK""_crates/ui-egui/src/lib.rs] -->|Sandbox API| Engine
```

Sources: `docs/cli.md`, `docs/control-protocol.md`, `crates/ui-egui/src/lib.rs`, `crates/ui-egui/src/control.rs`

---

## CLI & Headless Execution

The `figcraft-cli` binary provides full headless access to FigCraft's engine, enabling document inspection, multi-format export, batch format conversion, rendering, automated command script execution (`run`), and performance profiling. It initializes font databases identically to the desktop application, supporting system fonts or headless mode restrictions (`--no-system-fonts`) for deterministic outputs in CI environments (`[docs/cli.md:1-22]`).

For details on CLI subcommands, script execution parsing, and performance profiling, see [figcraft-cli](#7.1).

Sources: `docs/cli.md`

---

## Control Protocol & Localhost IPC

The desktop application can run a localhost TCP listener (`127.0.0.1:<port>`) using newline-delimited JSON payloads (`[docs/control-protocol.md:1-22]`). Incoming requests are parsed into `ControlRequest` structures, queued, and dispatched on the UI thread during frame processing via `crates/ui-egui/src/control.rs` (`[crates/ui-egui/src/control.rs:1-111]`). This ensures that replies accurately reflect active UI states, canvas geometry, and window layouts.

```mermaid
sequenceDiagram
    participant Client as "External Process"
    participant Server as "control_server.rs"
    participant UI as "crates/ui-egui/src/control.rs"
    participant Engine as "figcraft_engine::Session"

    Client->>Server: "Newline-delimited JSON ControlRequest"
    Server->>UI: "Queue request on app.control_queue"
    Note over UI: "Frame start: drain queue"
    UI->>Engine: "Execute engine.execute / ui.inspect"
    Engine-->>UI: "Result / Value"
    UI-->>Server: "ControlReply (ok / error)"
    Server-->>Client: "JSON Reply Line"
```

Sources: `docs/control-protocol.md`, `crates/ui-egui/src/control.rs`

For details on window targeting, specific IPC methods (`engine.execute`, `document.inspect`, `ui.inspect`, `ui.screenshot`), and timeout handling, see [Control Protocol](#7.2).

---

## MCP Server & Tooling

The Model Context Protocol (MCP) server integration (`crates/mcp`) maps natural language agent instructions and structured tool calls directly onto FigCraft's engine commands and property normalization pipelines. Agents can inspect document trees, create nodes, modify styles, apply auto-layout constraints, and execute workflows either headlessly or by attaching to a running desktop instance via `--control PORT` (`[docs/cli.md:128-132]`).

For details on MCP toolsets, property normalization heuristics, and agent attachment workflows, see [MCP Server & Tooling](#7.3).

Sources: `docs/cli.md`, `docs/control-protocol.md`

---

## Plugin System & Sandbox

FigCraft embeds the `wasmi` WebAssembly interpreter to host third-party and built-in plugins in a strict security sandbox (`[crates/ui-egui/src/lib.rs:42]`). Plugins interact with open documents exclusively through the FigCraft Plugin SDK, which exposes controlled APIs for layer manipulation, asset management, and custom UI panels. The frontend provides directory browsing UI (`crates/ui-egui/src/plugins_ui.rs`) to load, manage, and execute plugins.

For details on the wasmi sandbox setup, plugin SDK bindings, sample plugins, and hosting servers, see [Plugin System](#7.4).

Sources: `crates/ui-egui/src/lib.rs`

---

# Page: figcraft-cli

# figcraft-cli

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/figcraft-cli/src/main.rs](apps/figcraft-cli/src/main.rs)
- [apps/figcraft-cli/src/perf.rs](apps/figcraft-cli/src/perf.rs)
- [apps/figcraft-cli/tests/fonts.rs](apps/figcraft-cli/tests/fonts.rs)
- [crates/engine/src/components_scale_tests.rs](crates/engine/src/components_scale_tests.rs)
- [crates/engine/src/tools.rs](crates/engine/src/tools.rs)
- [crates/text/src/fontdb_tests.rs](crates/text/src/fontdb_tests.rs)
- [docs/cli.md](docs/cli.md)
- [docs/parity-checklist.md](docs/parity-checklist.md)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



## Purpose and Scope

The `figcraft-cli` crate (`apps/figcraft-cli`) provides a command-line interface for headless operations on FigCraft documents. It allows users and automation agents to inspect, export, convert, render, and script design files, serve the Model Context Protocol (MCP) over standard I/O, publish plugins, and run synthetic performance benchmarks without spawning a graphical window.

Sources: [apps/figcraft-cli/src/main.rs:1-45](), [docs/cli.md:1-8]()

---

## Command Routing and Execution Architecture

The CLI binary entry point is located in `apps/figcraft-cli/src/main.rs`. It parses command-line arguments, configures global font scanning preferences, and dispatches execution to specific subcommand handlers.

Global flags such as `--no-system-fonts` (or the environment variable `FIGCRAFT_NO_SYSTEM_FONTS=1`) determine whether system fonts are scanned on-demand via `figcraft_text::scan_system_fonts_on_demand()` or restricted to built-in fonts [apps/figcraft-cli/src/main.rs:79-85](), ensuring deterministic visual output across different build machines and CI environments [docs/cli.md:9-16]().

### Diagram: CLI Subcommand Dispatch

```mermaid
graph TD
    A["main"] --> B["run(argv)"]
    B --> C{Parse Subcommand}
    C -->|"info"| D["files::info"]
    C -->|"export"| E["files::export"]
    C -->|"convert"| F["files::convert"]
    C -->|"render"| G["files::render"]
    C -->|"run"| H["files::run_script"]
    C -->|"commands"| I["commands"]
    C -->|"mcp"| J["mcp"]
    C -->|"plugin publish"| K["publish_plugin"]
    C -->|"perf"| L["perf::run"]
```

Sources: [apps/figcraft-cli/src/main.rs:47-152](), [docs/cli.md:23-132]()

---

## Subcommands & File Handling

The CLI handles multiple file formats including native `.figcraft` archives, REST API JSON mappings, Kiwi-based `.fig` files (best-effort import), vector `.svg` documents, and raster image layers [apps/figcraft-cli/src/main.rs:35-44](), [docs/cli.md:30-35]()].

### Supported Subcommand Reference

| Subcommand | Arguments & Options | Description |
|---|---|---|
| `info` | `<file> [--json]` | Inspects pages, node counts, top-level frames, styles, variables, and image counts [docs/cli.md:25-42](). |
| `export` | `<file> -o <out> [--format ...] [--scale N] [--page NAME] [--node ID|NAME] [--bleed ...] [--crop-marks] [--bleed-marks] [--cmyk]` | Exports frames or nodes into images, SVG, PDF (with print options like bleed, crop marks, and DeviceCMYK conversion), or experimental `.fig` archives [docs/cli.md:44-74](). |
| `convert` | `<in> <out>` | Converts documents between supported formats based on file extension [docs/cli.md:76-83](). |
| `render` | `<file> -o <out.png> [--scale N] [--page NAME]` | Renders the whole page with background as a raster image (PNG, JPG, WebP) [docs/cli.md:84-87](). |
| `run` | `<script.json|script.jsonl> [--in <file>] [--out <file>]` | Executes JSON command scripts in a headless `Session`, outputting JSON result lines per step [docs/cli.md:89-122](). |
| `commands` | `[--json] [--filter TEXT]` | Lists registered engine commands, labels, shortcuts, undo flags, and parameter docs [docs/cli.md:123-126](). |
| `mcp` | `[--attach PORT]` | Serves the Model Context Protocol over stdio, optionally attaching to a running GUI application via control port [docs/cli.md:128-132](). |
| `plugin publish` | `<folder> --server ws://host:port/` | Sends a plugin package to a `figcraft-server` plugin directory [apps/figcraft-cli/src/main.rs:42-44](). |

### Diagram: Document Conversion & Export Data Flow

```mermaid
graph TD
    subcol["Input File (.figcraft, .json, .fig, .svg, Raster)"] --> parse["File Loader / Parser"]
    parse --> norm["Session & Normalization Engine"]
    norm --> subcmd{Subcommand Action}
    subcmd -->|info| info_out["Stdout Metadata / JSON"]
    subcmd -->|export| exp_pipe["Raster / SVG / PDF / Fig Backends"]
    subcmd -->|render| ren_pipe["render_view Engine"]
    subcmd -->|run| run_pipe["Session.execute() Loop"]
    exp_pipe --> disk["Target Directory / File Output"]
    ren_pipe --> disk
```

Sources: [apps/figcraft-cli/src/main.rs:16-45](), [docs/cli.md:23-122]()

---

## Performance Profiling (`figcraft-cli perf`)

The `perf` subcommand benchmarks hot paths using synthetic large documents generated by `figcraft_engine::synthetic` [apps/figcraft-cli/src/perf.rs:1-6](). It measures document building, normalization, serialization, loading, viewport rendering at various zoom levels (with and without level-of-detail optimizations), retained scene cache invalidations during panning and layer manipulation, and pointer hit-testing latency [apps/figcraft-cli/src/perf.rs:94-200]().

### Key Functions in Profiling Module

- `measure(table: &mut Table, col: usize, layers: usize) -> CliResult<()>`: Orchestrates benchmarking sweeps across document sizes [apps/figcraft-cli/src/perf.rs:94-156]().
- `render(doc: &Document, page: NodeId, v: &ViewState, opts: &figcraft_render::Options) -> bool`: Executes single-frame viewport rendering [apps/figcraft-cli/src/perf.rs:58-62]().
- `retained(r: &mut figcraft_render::Retained, doc: &std::sync::Arc<Document>, page: NodeId, v: &ViewState, dx: f64) -> bool`: Benchmarks incremental retained scene re-renders during panning or edits [apps/figcraft-cli/src/perf.rs:64-70]().

Sources: [apps/figcraft-cli/src/perf.rs:1-156]()

---

# Page: Control Protocol

# Control Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



## Purpose and Scope

This page documents the Control Protocol (Section 7.2 of the FigCraft architecture), a localhost JSON-based Inter-Process Communication (IPC) mechanism [docs/control-protocol.md:1-23](). It enables external automation clients, test suites, CLI tools (`figcraft-cli`), and Model Context Protocol (MCP) servers to programmatically control a running FigCraft desktop instance, query document and UI state, execute engine commands, and capture window or document screenshots [docs/control-protocol.md:1-4, crates/ui-egui/src/control.rs:1-26]().

---

## Transport and Wire Protocol

The control server binds exclusively to the loopback address (`127.0.0.1:<port>`) [docs/control-protocol.md:10](). Communication uses **newline-delimited JSON** over TCP [docs/control-protocol.md:10-17](). Each incoming connection transmits one JSON request object per line, and the server returns one reply line per request in strict sequential order [docs/control-protocol.md:10-17]().

Requests are queued and dispatched on the main UI thread at the beginning of each frame [docs/control-protocol.md:19-20](). This guarantees that replies reflect real, post-layout UI states [docs/control-protocol.md:19-20](). If the UI thread fails to service a request within 60 seconds, a timeout error is returned [docs/control-protocol.md:20-21](). Malformed lines that fail JSON deserialization return an explicit parsing error [docs/control-protocol.md:21-23]().

```mermaid
graph TD
    Client["Client Script / CLI"] -->|"Newline-delimited JSON"| Socket["ControlServer (127.0.0.1:port)"]
    Socket -->|"Push ControlRequest"| Queue["app.control_queue"]
    Queue -->|"drain()"| UIThread["FigApp UI Thread"]
    UIThread -->|"handle()"| Engine["figcraft_engine::Session"]
    UIThread -->|"ControlReply"| Socket
    Socket -->|"JSON Response Line"| Client
```
*Figure 1: Control protocol data flow from external client through TCP loopback to the `FigApp` UI thread.*

Sources: `docs/control-protocol.md:1-23`, `crates/ui-egui/src/control.rs:1-26`

---

## Data Structures: Request and Reply

The core Rust types defining the control protocol are implemented in `crates/ui-egui/src/control.rs` and re-exported by `crates/ui-egui/src/lib.rs` [crates/ui-egui/src/lib.rs:159]().

### `ControlRequest` and `ControlReply`

- `ControlRequest`: Contains the unique request identifier (`id`), method name (`method`), parameter payload (`params`), and a one-shot channel sender (`reply`) for dispatching the asynchronous response [crates/ui-egui/src/control.rs:40-45]().
- `ControlReply`: Encapsulates the request ID and a `Result<serde_json::Value, String>` indicating success or failure [crates/ui-egui/src/control.rs:35-38]().

```rust
pub struct ControlReply {
    pub id: Value,
    pub result: Result<Value, String>,
}

pub struct ControlRequest {
    pub id: Value,
    pub method: String,
    pub params: Value,
    pub reply: std::sync::mpsc::Sender<ControlReply>,
}
```
*Code reference:* `crates/ui-egui/src/control.rs:35-45`

Sources: `crates/ui-egui/src/lib.rs:159`, `crates/ui-egui/src/control.rs:35-45`

---

## Frame Drain and Multi-Window Routing

At the start of every frame, `drain` processes all queued control requests [crates/ui-egui/src/control.rs:65-88](). Because FigCraft supports multi-window environments on desktop platforms, requests can target specific window instances [docs/control-protocol.md:27-32]().

```mermaid
graph TD
    DrainFunc["drain(app, ctx)"] -->|"Take control_queue"| CheckTarget["Extract window parameter"]
    CheckTarget -->|"Target matches current window"| RouteHandle["handle(app, ctx, method, params)"]
    CheckTarget -->|"Target is another window"| RequestRepaint["ctx.request_repaint_of(viewport)"]
    RouteHandle -->|"Send ControlReply"| ReplySender["mpsc::Sender<ControlReply>"]
```
*Figure 2: Window routing logic within the `drain` function.*

### Window Targeting Logic
1. Every request method accepts an optional `window` parameter corresponding to an identifier from `window.list` (where `0` represents the primary window) [docs/control-protocol.md:27-32]().
2. If the `window` parameter is omitted, the request targets the window most recently brought to the foreground [docs/control-protocol.md:30-32]().
3. If a request targets a background window, `drain` re-queues the request and requests a repaint for that specific viewport [crates/ui-egui/src/control.rs:90-96]().

Sources: `docs/control-protocol.md:27-32`, `crates/ui-egui/src/control.rs:65-126`

---

## Core Methods

The control protocol supports numerous namespaces covering engine execution, document inspection, and UI simulation [crates/ui-egui/src/control.rs:1-24]().

### `engine.execute`
Executes any registered engine command (such as `shape.rectangle`, `node.set`, or batch operations) [docs/control-protocol.md:36-47](). Programmatically invoked commands bypass all dialog popups; any blocked dialog requests are automatically dropped [docs/control-protocol.md:38-40](). Creation commands return an object containing the new node identifier (`{"id": N}`) [docs/control-protocol.md:39-44]().

### Document and Node Introspection
- `document.inspect`: Returns the active document's metadata, page hierarchy up to a specified depth, selection state, styles, and variable counts [docs/control-protocol.md:53-58]().
- `node.get`: Fetches properties for a specific layer ID, including geometry, auto-layout settings, constraints, bound variables, and developer handoff annotations [docs/control-protocol.md:60-72]().

### UI State and Simulation (`ui.*`)
- `ui.inspect`: Reports current panel layout dimensions, active tool overlays, cursor states, frame rendering timings (`frameMs`, `renderMs`), and prototyping state [docs/control-protocol.md:74-100]().
- `ui.input`: Injects raw pointer events, key combinations, text input, modifier holds, or gamepad triggers into the application event loop [crates/ui-egui/src/control.rs:12-16]().
- `ui.set`: Modifies UI configuration states such as active tabs, themes, and inspector focus regions [crates/ui-egui/src/control.rs:18]().

Sources: `docs/control-protocol.md:34-100`, `crates/ui-egui/src/control.rs:1-18`

---

## Screenshot Pipeline

Capturing visual output via `ui.screenshot` requires asynchronous coordination with egui's rendering pipeline because frame buffers reside on the GPU [docs/control-protocol.md:19-20](), `crates/ui-egui/src/control.rs:112-115]().

```mermaid
graph TD
    ControlReq["ui.screenshot request"] -->|"Push PendingShot"| PendingList["pending(ctx) mutex"]
    PendingList -->|"Send ViewportCommand::Screenshot"| EguiViewport["egui Viewport"]
    EguiViewport -->|"Deliver Event::Screenshot"| DrainPoll["drain() event loop"]
    DrainPoll -->|"Match viewport_id"| SaveImage["save_color_image(img, path)"]
    SaveImage -->|"Send success reply"| ClientReply["ControlReply (ok: true)"]
```
*Figure 3: Asynchronous screenshot capture and delivery workflow.*

### Implementation Details (`PendingShot`)
1. When `ui.screenshot` is received, a `PendingShot` struct is registered in the context temporary storage (`pending_shots`), recording the target file path, request ID, one-shot sender, timestamp, and viewport ID [crates/ui-egui/src/control.rs:48-63]().
2. `drain` issues an egui viewport command: `ctx.send_viewport_cmd(egui::ViewportCommand::Screenshot(...))` [crates/ui-egui/src/control.rs:105]().
3. When the window delivers `egui::Event::Screenshot`, `drain` intercepts the color image, serializes it to disk via `image::RgbaImage`, and fulfills the pending reply channel [crates/ui-egui/src/control.rs:69-87]().
4. If a screenshot request exceeds `SHOT_TIMEOUT` (60 seconds) without delivery (e.g., if the target window is minimized or hidden), it expires and returns an error [crates/ui-egui/src/control.rs:58-60, 115-122]().

Sources: `crates/ui-egui/src/control.rs:48-136`

---

# Page: MCP Server & Tooling

# MCP Server & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/doc/src/props.rs](crates/doc/src/props.rs)
- [crates/engine/src/cmd/props.rs](crates/engine/src/cmd/props.rs)
- [crates/engine/src/codegen.rs](crates/engine/src/codegen.rs)
- [crates/engine/src/devinspect.rs](crates/engine/src/devinspect.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/format/src/rest/props.rs](crates/format/src/rest/props.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)
- [docs/mcp.md](docs/mcp.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)

</details>



The Model Context Protocol (MCP) server integration in FigCraft provides external AI agents with programmatic access to design creation, layer manipulation, menu commands, document inspection, and visual rendering feedback. This page documents the architecture of `crates/mcp`, the property normalization and parsing pipelines, agent workflows, and the mechanism for attaching MCP sessions to a running FigCraft application instance.

Sources: `docs/mcp.md:1-25`, `crates/engine/src/lib.rs:1-9`

---

## 1. MCP Transport & Operation Modes

The MCP server resides in `crates/mcp` (`figcraft-mcp`) and communicates via newline-delimited JSON-RPC 2.0 over standard input/output (`stdio`). It supports MCP protocol specifications (`2025-06-18`, with fallback compatibility for `2025-03-26` and `2024-11-05` clients) [docs/mcp.md:1-6]. 

The CLI provides two primary operational modes:
1. **Headless Mode (`figcraft-cli mcp`)**: Instantiates an in-process engine session containing an initial untitled document. Rendering is performed via the CPU raster pipeline without a graphical window [docs/mcp.md:10-14].
2. **Attached Mode (`figcraft-cli mcp --attach <port>`)**: Connects to a running FigCraft application instance over its local control channel (`figcraft --control <port>`), allowing users to observe and interact with agent-driven changes live [docs/mcp.md:10-15].

```mermaid
graph TD
    subgraph Natural Language Space
        A["Agent Prompt"] --> B["LLM Client Tools"]
    end
    subgraph Code Entity Space
        B --> C["figcraft-cli mcp (crates/mcp)"]
        C --> D{{"Execution Mode"}}
        D -->|Headless| E["Session (crates/engine)"]
        D -->|Attached| F["Control Channel (127.0.0.1:port)"]
        E --> G["CPU Renderer / Document Model"]
        F --> H["Running FigApp Instance (ui-egui)"]
    end
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
Sources: `docs/mcp.md:1-25`

---

## 2. Command Pipeline & Execution

Every action performed via the MCP server maps directly to the unified FigCraft command registry. The MCP tools translate agent tool calls into JSON parameters and route them through `Session::execute` [crates/engine/src/lib.rs:1-7]. 

Because the MCP server shares the command infrastructure with the CLI, control channel, and `ui-egui` frontend, every agent modification is transactional, fully journaled into the undo/redo history, and subjected to identical validation rules [crates/engine/src/lib.rs:1-7].

```mermaid
graph TD
    MCPServer["crates/mcp tool handler"] -->|JSON Params| SessionExec["Session::execute (crates/engine)"]
    SessionExec --> CommandLookup["find_command / all_commands (crates/engine/src/cmd)"]
    CommandLookup --> CommandSpec["CommandSpec Execution"]
    CommandSpec --> DocUpdate["Document State Update (figcraft_doc)"]
    DocUpdate --> History["History Journal (HistoryEntry)"]
    
    style MCPServer fill:none,stroke:#000,stroke-width:1px
    style SessionExec fill:none,stroke:#000,stroke-width:1px
    style CommandLookup fill:none,stroke:#000,stroke-width:1px
    style CommandSpec fill:none,stroke:#000,stroke-width:1px
    style DocUpdate fill:none,stroke:#000,stroke-width:1px
    style History fill:none,stroke:#000,stroke-width:1px
```
Sources: `crates/engine/src/lib.rs:1-7`, `crates/engine/src/cmd/props.rs:1-14`

---

## 3. Property Normalization & Parsing

Agent inputs and external REST/JSON payloads frequently use camelCase keys, human-readable strings, or flexible numeric formats. `crates/engine/src/cmd/props.rs` and `crates/format/src/rest/props.rs` provide comprehensive normalization layers to convert these inputs into strongly typed Rust enums and structures.

Key normalization functions in `crates/engine/src/cmd/props.rs`:
- `snake(v: &Value) -> Value`: Converts camelCase object keys recursively into snake_case while preserving paint and effect type tags [crates/engine/src/cmd/props.rs:33-57].
- `enum_of<T>(v: &Value) -> Option<T>`: Accepts camelCase, snake_case, upper-case, and spaced variants, normalizing them for serde deserialization [crates/engine/src/cmd/props.rs:59-84].
- `sizing(v: &Value) -> Option<Sizing>`: Maps strings such as `"fixed"`, `"hug"`, `"fill"`, or `"stretch"` to `Sizing` variants [crates/engine/src/cmd/props.rs:86-93].
- `line_height(v: &Value)` and `letter_spacing(v: &Value)`: Handle percentage strings, pixel floats, and explicit JSON metric objects [crates/engine/src/cmd/props.rs:95-110].

```mermaid
graph TD
    RawInput["Raw Agent JSON (camelCase / Strings)"] --> SnakeFilter["snake() (crates/engine/src/cmd/props.rs)"]
    SnakeFilter --> Deserializer["serde_json Deserialization"]
    Deserializer --> EnumNorm["enum_of() / sizing() Helpers"]
    EnumNorm --> TypedProps["Typed Engine Properties (figcraft_doc)"]
    
    style RawInput fill:none,stroke:#000,stroke-width:1px
    style SnakeFilter fill:none,stroke:#000,stroke-width:1px
    style Deserializer fill:none,stroke:#000,stroke-width:1px
    style EnumNorm fill:none,stroke:#000,stroke-width:1px
    style TypedProps fill:none,stroke:#000,stroke-width:1px
```
Sources: `crates/engine/src/cmd/props.rs:33-110`, `crates/format/src/rest/props.rs:1-115`

---

## 4. Agent Workflows & Conventions

Agents interacting with FigCraft via MCP must adhere to specific document and coordinate model conventions [docs/mcp.md:63-120]:
- **Coordinate Space**: Page units are 1 unit = 1 pixel at 100% zoom, with $x$ increasing right and $y$ increasing down [docs/mcp.md:63-65].
- **Relative Positioning**: `create_node` and `set_properties` interpret `x` and `y` relative to the parent frame (or page if top-level). Groups do not establish a distinct coordinate space [docs/mcp.md:66-69].
- **Auto Layout Rules**: Children of auto layout containers are positioned by layout engines rather than absolute `x`/`y` coordinates. Sizing properties (`sizingH`/`sizingV`) support `fixed`, `hug`, and `fill` constraints subject to parent layout rules [docs/mcp.md:76-84].
- **Inspection**: Agents verify layout and property correctness via `inspect_document` and related inspection utilities rather than relying solely on visual screenshots [crates/engine/src/inspect.rs:1-15].

Sources: `docs/mcp.md:63-120`, `crates/engine/src/inspect.rs:1-20`

---

## 5. Attaching to a Running App

When running in attached mode (`figcraft-cli mcp --attach <port>`), the MCP server bridges external agent requests to a live FigCraft instance running on the local machine (`127.0.0.1`) [docs/mcp.md:10-16]. 

The live application opens a control socket when launched with `--control <port>`. The attached MCP server serializes incoming MCP tool calls into Control Protocol requests (`ControlRequest`), transmitting them over the local TCP/IPC channel, and relays the `ControlReply` back to the MCP client [docs/mcp.md:10-15]. This enables real-time collaborative inspection and live design manipulation where user interface panels reflect agent operations instantaneously.

Sources: `docs/mcp.md:10-25`

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/library_server.rs](crates/engine/src/library_server.rs)
- [crates/engine/src/plugin_directory_tests.rs](crates/engine/src/plugin_directory_tests.rs)
- [crates/engine/src/plugins.rs](crates/engine/src/plugins.rs)
- [crates/ui-egui/src/plugins_browse_tests.rs](crates/ui-egui/src/plugins_browse_tests.rs)
- [crates/ui-egui/src/plugins_ui.rs](crates/ui-egui/src/plugins_ui.rs)
- [docs/plugins.md](docs/plugins.md)

</details>



The purpose and scope of section 7.4 is the FigCraft plugin subsystem, which provides a sandboxed WebAssembly execution environment via `wasmi` (`crates/engine/src/plugins.rs` []), a plugin Software Development Kit (SDK), example plugins, the plugin directory browsing UI (`crates/ui-egui/src/plugins_ui.rs` []), and server-hosted plugin distribution.

## WebAssembly Sandbox & Policy Enforcement

FigCraft plugins are WebAssembly modules accompanied by a JSON manifest (`docs/plugins.md` []). They interact with the document exclusively through FigCraft commands—the exact same command pipeline used by menus, the CLI, the control protocol, and the MCP server (`crates/engine/src/plugins.rs` []). 

### Security & Resource Quotas
- **No WASM System Interface (WASI):** Plugins lack access to the file system, network socket interfaces, system clocks, or random number generators (`docs/plugins.md` []).
- **Execution Budget & Memory Cap:** Modules run within `wasmi`, a pure-Rust WebAssembly interpreter (no JIT compilation), bound by an strict instruction budget (fuel) and memory cap. Infinite loops or runaway allocations abort execution without destabilizing the host application (`docs/plugins.md` []).
- **Command Denylisting & Permissions:** The `EngineHost` proxy enforces strict security gates. Destructive or administrative capabilities (such as file operations, multi-document access, historical version mutations, undo state management, dialog triggers, and nested batching) are globally denied via the `DENIED` prefix array (`crates/engine/src/plugins.rs` []). Read-only exceptions are explicitly whitelisted via `ALLOWED` (`crates/engine/src/plugins.rs` []).

```
+-----------------------------------------------------------------+
|                       Natural Language                          |
|  "Plugins ▸ Development ▸ Import plugin from manifest..."       |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                     Code Entity Space                           |
|  crates/ui-egui/src/plugins_ui.rs: import_dialog()              |
|  crates/engine/src/plugins.rs: Session::execute()               |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                   wasm / wasmi Sandbox Space                    |
|  figcraft_plugin::Instance execution under fuel/memory limits   |
|  crates/engine/src/plugins.rs: EngineHost::call()               |
+-----------------------------------------------------------------+
```
*Sources: `docs/plugins.md`, `crates/engine/src/plugins.rs`, `crates/ui-egui/src/plugins_ui.rs`*

## Transactional Undo Semantics

Execution safety extends to document undo states. Every plugin execution pass—whether invoked via a menu action, panel callback, or widget interaction—represents exactly **one atomic step** in the document undo history (`docs/plugins.md`, `crates/engine/src/plugins.rs` []). 

If a plugin handler returns an error, traps, panics, or exhausts its execution fuel/memory quota, the entire engine state (document nodes, current selection, and active page) rolls back completely to its pre-execution snapshot (`docs/plugins.md` []).

## Plugin API Evolution (API 2 & API 3)

FigCraft supports incremental plugin interaction models:

- **API 2 (Panels & Settings):** A plugin can spawn a floating companion panel during runtime (`docs/plugins.md` []). FigCraft renders fields (text, number, checkboxes, drop-downs, color pickers) utilizing native egui widgets (`crates/ui-egui/src/plugins_ui.rs` []). State is preserved in memory between callbacks as long as the panel remains open.
- **API 3 (Canvas Widgets):** Plugins can project custom layers onto the canvas as unified structural items (`docs/plugins.md`, `crates/engine/src/plugins.rs` []). The internal child layers of a widget are locked, and user interactions dispatch targeted events back to the sandboxed WebAssembly module.

```
+-------------------------------------------------------------------+
|                        Natural Language                           |
|  "Plugins ▸ Manage plugins... Browse tab"                         |
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                      Code Entity Space                            |
|  crates/ui-egui/src/plugins_ui.rs: PluginsTab::Browse             |
|  crates/engine/src/library_server.rs: is_server_link()            |
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                    Network & Storage Space                        |
|  crates/engine/src/plugin_directory_tests.rs: Link::plugins()     |
|  figcraft_collab::message::PluginReq / PluginReply                |
+-------------------------------------------------------------------+
```
*Sources: `docs/plugins.md`, `crates/engine/src/plugins.rs`, `crates/ui-egui/src/plugins_ui.rs`, `crates/engine/src/plugin_directory_tests.rs`*

## Plugin Directory Browsing UI & Server Hosting

Teams can deploy a private `figcraft-server` instance acting as a plugin registry (`docs/plugins.md` []). 

### Installation & Security Flow
1. **Directory Discovery:** Users browse available packages under `Plugins ▸ Manage plugins ▸ Browse` (`docs/plugins.md`, `crates/ui-egui/src/plugins_ui.rs` []). 
2. **Cryptographic Validation:** When a user selects a plugin, the client requests the package bundle over network transports (`crates/engine/src/plugin_directory_tests.rs` []). FigCraft verifies SHA-256 hashes against the signed metadata entry before writing to disk.
3. **Preferences Persistance:** Installed entries are saved in user preferences immediately (`docs/plugins.md`, `crates/ui-egui/src/plugins_browse_tests.rs` []), ensuring no configuration is lost upon unexpected termination.

```
+----------------------------------------------------------------------------------+
|                            FigCraft Plugin System Architecture                   |
|                                                                                  |
|  +-----------------------+      CLI / IPC      +------------------------------+  |
|  |    figcraft-cli       | ------------------> |                              |  |
|  +-----------------------+                     |                              |  |
|                                                |      crates/engine           |  |
|  +-----------------------+   ui-egui Menu      |      Session Core            |  |
|  |     ui-egui Shell     | ------------------> |                              |  |
|  +-----------------------+                     |  - plugins::Runtime          |  |
|                                                |  - plugins::EngineHost       |  |
|  +-----------------------+   MCP Commands      |  - plugins::refusal()        |  |
|  |       MCP Server      | ------------------> |                              |  |
|  +-----------------------+                     |                              |  |
|                                                +------------------------------+  |
|                                                               |                  |
|                                                        WASM sandbox              |
|                                                        execution                 |
|                                                               v                  |
|                                                +------------------------------+  |
|                                                |     wasmi Interpreter        |  |
|                                                |  (Fuel/Memory Budgets)       |  |
|                                                +------------------------------+  |
+----------------------------------------------------------------------------------+
```
*Sources: `docs/plugins.md`, `crates/engine/src/plugins.rs`, `crates/ui-egui/src/plugins_ui.rs`*

---

```
Sources:
- docs/plugins.md
- crates/engine/src/plugins.rs
- crates/ui-egui/src/plugins_ui.rs
- crates/ui-egui/src/plugins_browse_tests.rs
- crates/engine/src/library_server.rs
- crates/engine/src/plugin_directory_tests.rs
```

---

# Page: Platform, Packaging & CI

# Platform, Packaging & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/figcraft-web/index.html](apps/figcraft-web/index.html)
- [crates/format/Cargo.toml](crates/format/Cargo.toml)
- [docs/releasing.md](docs/releasing.md)
- [packaging/server/Caddyfile](packaging/server/Caddyfile)
- [packaging/server/figcraft-backup.service](packaging/server/figcraft-backup.service)
- [packaging/server/nginx.conf](packaging/server/nginx.conf)
- [packaging/server/package.sh](packaging/server/package.sh)

</details>



## Purpose and Scope
This page provides a high-level overview of FigCraft's platform targets, release packaging pipelines, version management via `xtask`, and continuous integration workflows. FigCraft compiles across desktop operating systems (macOS, Windows, Linux, FreeBSD) as well as the browser via WebAssembly, alongside a standalone backend collaboration server (`figcraft-server`). 

For deep technical dives into specific sub-topics, refer to the child pages:
- Desktop & Web App Targets: See [Desktop & Web App Targets](#8.1).
- Packaging & Release Automation: See [Packaging & Release Automation](#8.2).
- Testing Strategy: See [Testing Strategy](#8.3).

Sources: `[docs/releasing.md:1-12]()`, `[Cargo.toml:1-6]()`

---

## 8.1 Desktop & Web App Targets
FigCraft maintains native desktop binaries alongside a browser-targeted WebAssembly client (`apps/figcraft-web`). The native desktop application shell handles local window management, GPU-accelerated rendering, system recovery, and native menu bars. The web application leverages a Trunk-based bootstrap (`apps/figcraft-web/index.html`) using the specialized `web-release` cargo profile configured for size optimization and `panic = "abort"`.

For detailed information on app services, WebAssembly bootstrap integration, and hardware/platform parity considerations, see [Desktop & Web App Targets](#8.1).

```mermaid
graph TD
    sub5["Browser Target"]
    sub6["Native Desktop Target"]
    
    sub5 -->|"apps/figcraft-web/index.html"| A[figcraft_web]
    sub6 -->|"apps/figcraft"| B[figcraft]
    
    A -->|"Trunk & wasm32-unknown-unknown"| C[WasmRuntime]
    B -->|"eframe & winit"| D[NativeShell]
    
    C --> E[CanvasRenderer]
    D --> E
```
*Figure 1: Application Targets and Rendering Bootstrap.*

Sources: `[apps/figcraft-web/index.html:1-23]`, `[Cargo.toml:111-118]()`

---

## 8.2 Packaging & Release Automation
Release automation is driven by GitHub Actions workflows (`.github/workflows/release.yml`) triggered upon pushing to the `release` branch or via manual dispatch. Versioning is centrally managed via `Cargo.toml` and queried or updated programmatically using `cargo run -p xtask -- version`. Packaging scripts under `packaging/` assemble OS-specific artifacts—such as DMG installers for macOS, MSI/portable zips for Windows, AppImages/deb/rpm/flatpak for Linux, and tarballs for FreeBSD. 

The standalone collaboration server (`figcraft-server`) is packaged separately via headless scripts (`packaging/server/package.sh`), including deployment assets like systemd units, Caddyfile, and nginx configurations.

For a comprehensive walkthrough of packaging scripts, macOS signing and notarization steps, server installation, and release workflows, see [Packaging & Release Automation](#8.2).

```mermaid
graph TD
    CI[GitHubWorkflowRelease] -->|"version job"| V[version_resolver]
    CI -->|"macos job"| M[package_macos_script]
    CI -->|"windows job"| W[package_windows_script]
    CI -->|"server job"| S[package_server_script]
    
    M -->|"packaging/macos/package.sh"| DMG[FigCraft.app.dmg]
    W -->|"packaging/windows/package.ps1"| MSI[figcraft.msi]
    S -->|"packaging/server/package.sh"| TAR[figcraft-server.tar.gz]
```
*Figure 2: Release Automation Pipeline and Artifact Generation.*

Sources: `[docs/releasing.md:28-82]`, `[.github/workflows/release.yml:43-142]`, `[packaging/server/package.sh:1-49]()`

---

## 8.3 Testing Strategy
To maintain functional parity with Figma and ensure rigorous reliability, FigCraft relies on multi-layered test suites spanning its workspace crates. These include behavior-driven unit tests, parity sweeps comparing engine output against expected vectors, fuzz-style command sequences, and interop tests verifying correct import and export of `.fig`, `.figcraft`, and REST JSON formats.

For detailed documentation on behavior test suites, parity verification pipelines, snapshot comparisons, and fuzz testing rules, see [Testing Strategy](#8.3).

```mermaid
graph TD
    TestRunner[TestRunner] -->|"Unit Tests"| C1[crates/engine]
    TestRunner -->|"Parity Sweeps"| C2[crates/doc]
    TestRunner -->|"Format Interop"| C3[crates/format]
    TestRunner -->|"Fuzz Command Sweeps"| C4[crates/pathops]
```
*Figure 3: Multi-Crate Testing Strategy Architecture.*

Sources: `[Cargo.toml:1-35]`, `[crates/format/Cargo.toml:1-20]()`

---

# Page: Desktop & Web App Targets

# Desktop & Web App Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/figcraft-web/index.html](apps/figcraft-web/index.html)
- [apps/figcraft/src/recovery.rs](apps/figcraft/src/recovery.rs)
- [apps/figcraft/src/recovery_online_tests.rs](apps/figcraft/src/recovery_online_tests.rs)
- [apps/figcraft/src/services.rs](apps/figcraft/src/services.rs)
- [assets/app-icon/figcraft.ico](assets/app-icon/figcraft.ico)
- [assets/app-icon/hicolor/128x128/apps/ai.storyteller.figcraft.png](assets/app-icon/hicolor/128x128/apps/ai.storyteller.figcraft.png)
- [assets/app-icon/hicolor/16x16/apps/ai.storyteller.figcraft.png](assets/app-icon/hicolor/16x16/apps/ai.storyteller.figcraft.png)
- [assets/app-icon/hicolor/256x256/apps/ai.storyteller.figcraft.png](assets/app-icon/hicolor/256x256/apps/ai.storyteller.figcraft.png)
- [crates/engine/src/online.rs](crates/engine/src/online.rs)
- [crates/engine/src/online_tests.rs](crates/engine/src/online_tests.rs)
- [crates/format/Cargo.toml](crates/format/Cargo.toml)
- [docs/hardware-parity.md](docs/hardware-parity.md)
- [docs/releasing.md](docs/releasing.md)
- [packaging/linux/package.sh](packaging/linux/package.sh)

</details>



This page details the implementation of FigCraft's desktop application target (`apps/figcraft`), its WebAssembly browser bootstrap (`apps/figcraft-web`), native system integration services, panic/crash recovery subsystems, and platform/hardware parity characteristics.

---

## 1. Desktop Services & Application Shell (`apps/figcraft`)

The desktop application shell implements platform-agnostic UI abstractions by providing a concrete implementation of the `Services` trait defined in `figcraft-ui-egui` [apps/figcraft/src/services.rs:8](). The primary structure managing desktop state, clipboard, platform config paths, and system monitoring is `Desktop` [apps/figcraft/src/services.rs:11-22]().

### Configuration and File System Routing
The configuration directory is determined based on the host operating system (`config_dir()`) [apps/figcraft/src/services.rs:24-32]():
- **macOS**: `~/Library/Application Support/FigCraft`
- **Windows**: `%APPDATA%\FigCraft`
- **Linux/Unix**: `$XDG_CONFIG_HOME/FigCraft` or `~/.config/FigCraft`

Preferences and recent file lists are serialized into `state.json` [apps/figcraft/src/services.rs:135]() within this directory. To avoid corruption during application crashes, state writes utilize atomic file replacement via a temporary file rename (`write_prefs`) [apps/figcraft/src/services.rs:145-153]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["Desktop::load_from() \n apps/figcraft/src/services.rs:40"] --> B["config_dir() \n apps/figcraft/src/services.rs:24"]
    B --> C["state.json \n apps/figcraft/src/services.rs:135"]
    A --> D["system_language() \n apps/figcraft/src/services.rs:63"]
    A --> E["system_reduce_motion() \n apps/figcraft/src/services.rs:98"]
    A --> F["arboard::Clipboard \n apps/figcraft/src/services.rs:12"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Title: Desktop Service Initialization and Native Bindings*

Sources: [apps/figcraft/src/services.rs:11-164]()

---

## 2. Crash Recovery & Persistence Subsystem

To protect user work against unexpected terminations, power loss, or application crashes, Figcraft runs a background recovery subsystem (`apps/figcraft/src/recovery.rs`) that serializes unsaved documents periodically.

### Recovery Mechanics
- **Interval**: Background copies occur at most every `INTERVAL` (10.0 seconds) for documents with pending changes [apps/figcraft/src/recovery.rs:29]().
- **Process Isolation**: Each running instance acquires a lock file inside a PID-named subdirectory under the recovery root (`Recovery/<pid>/<uid>.figcraft`) [apps/figcraft/src/recovery.rs:71-76]().
- **Startup Audit**: When the application boots, leftover recovery directories whose locks are free (indicating an ungraceful shutdown) are reloaded as unsaved recovery documents [apps/figcraft/src/recovery.rs:3-7]().
- **Online File Integration**: Online collaboration files write companion `.online` metadata notes, allowing sessions to re-establish client connections and reconcile unconfirmed state upon restart [apps/figcraft/src/recovery.rs:9-17]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["Recovery::start() \n apps/figcraft/src/recovery.rs:71"] --> B["File::create(lock) \n apps/figcraft/src/recovery.rs:74"]
    A --> C["Recovery::tick() \n apps/figcraft/src/recovery.rs:87"]
    C --> D["needs_copy() \n apps/figcraft/src/recovery.rs:91"]
    D --> E["Recovery::write() \n apps/figcraft/src/recovery.rs:123"]
    E --> F["write_atomic() \n apps/figcraft/src/recovery.rs:146"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Title: Recovery Execution Flow and Atomic Persistence*

Sources: [apps/figcraft/src/recovery.rs:1-150]()

---

## 3. WebAssembly Bootstrap (`apps/figcraft-web`)

The browser target compiles the engine and UI shell into WebAssembly via `apps/figcraft-web`. The bootstrap loader relies on a clean HTML shell (`apps/figcraft-web/index.html`) that configures the canvas rendering context and loads the WASM bundle.

### Build Profile & Optimization
Browser assets are optimized using Cargo's `web-release` profile [Cargo.toml:108-118]():
- **Optimization Level**: `opt-level = "s"` (optimized for binary size to satisfy hosting provider limits).
- **Link-Time Optimization**: `lto = "fat"` with a single codegen unit (`codegen-units = 1`).
- **Stripping & Aborting**: Symbol stripping (`strip = true`) and panic abort semantics (`panic = "abort"`).
- **Trunk Configuration**: The entry point is driven by Trunk directives specifying bulk memory, sign-extension, reference types, and multi-value WASM instructions [apps/figcraft-web/index.html:7]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["index.html \n apps/figcraft-web/index.html:7"] --> B["Cargo Profile [profile.web-release] \n Cargo.toml:111"]
    B --> C["opt-level = 's' \n Cargo.toml:113"]
    B --> D["lto = 'fat' \n Cargo.toml:114"]
    B --> E["wasm-opt flags \n apps/figcraft-web/index.html:7"]
    E --> F["figcraft_canvas \n apps/figcraft-web/index.html:20"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Title: WebAssembly Build Pipeline and DOM Bootstrap*

Sources: [Cargo.toml:108-118](), [apps/figcraft-web/index.html:1-23]()

---

## 4. Hardware & Platform Parity Notes

FigCraft bridges native performance across operating systems and hardware configurations, maintaining parity with Figma Design where architectural differences allow.

### Core Architecture Parities
| Feature | Figma | FigCraft Target | Implementation Notes |
| :--- | :--- | :--- | :--- |
| **Canvas Rendering** | GPU (WebGL / WebGPU) | CPU (`tiny-skia`) / `wgpu` | Banded across CPU cores, retained scene caching, level-of-detail rendering below 50% zoom [docs/hardware-parity.md:15-16]() |
| **Color Management** | Wide-gamut Display P3 | sRGB Surface / P3 Export | Colors stored in P3; sRGB presentation via eframe/egui-wgpu 0.36 surfaces with soft-proofing gamut warnings [docs/hardware-parity.md:18]() |
| **Multi-Window Support** | Native per-file windows | Desktop multi-window tabs | Detachable tabs, independent window rendering loops, shared state and clipboard [docs/hardware-parity.md:21]() |
| **Input Devices** | Tablet pen pressure | Windows & Browser Stylus | Pressure-sensitive stroke width scaling via Winit pointer events and browser pointer forces [docs/hardware-parity.md:20]() |

Sources: [docs/hardware-parity.md:1-48]()

---

# Page: Packaging & Release Automation

# Packaging & Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [assets/app-icon/README.md](assets/app-icon/README.md)
- [assets/app-icon/hicolor/32x32/apps/ai.storyteller.figcraft.png](assets/app-icon/hicolor/32x32/apps/ai.storyteller.figcraft.png)
- [assets/app-icon/hicolor/48x48/apps/ai.storyteller.figcraft.png](assets/app-icon/hicolor/48x48/apps/ai.storyteller.figcraft.png)
- [assets/app-icon/hicolor/512x512/apps/ai.storyteller.figcraft.png](assets/app-icon/hicolor/512x512/apps/ai.storyteller.figcraft.png)
- [assets/app-icon/hicolor/64x64/apps/ai.storyteller.figcraft.png](assets/app-icon/hicolor/64x64/apps/ai.storyteller.figcraft.png)
- [contributors/contributors.json](contributors/contributors.json)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/credits.rs](crates/ui-egui/src/credits.rs)
- [crates/ui-egui/src/credits_tests.rs](crates/ui-egui/src/credits_tests.rs)
- [docs/contributors.md](docs/contributors.md)
- [packaging/env.sh](packaging/env.sh)
- [packaging/macos/package.sh](packaging/macos/package.sh)
- [packaging/macos/verify.sh](packaging/macos/verify.sh)
- [packaging/server/Caddyfile](packaging/server/Caddyfile)
- [packaging/server/figcraft-backup.service](packaging/server/figcraft-backup.service)
- [packaging/server/nginx.conf](packaging/server/nginx.conf)
- [packaging/server/package.sh](packaging/server/package.sh)
- [xtask/src/icon.rs](xtask/src/icon.rs)

</details>



## Purpose & Scope

This page documents the packaging, versioning, asset generation, signing, notarization, and continuous deployment workflows for FigCraft. It covers the shell scripts located in the `packaging/` directory, the workspace administration tasks driven by `xtask`, icon rasterization pipelines, macOS signing/verification protocols, server deployment helpers (`nginx` configuration and systemd backup units), and the GitHub Actions release orchestration pipeline.

---

## 1. Version Management & xtask Tooling

FigCraft enforces a single source of truth for workspace versioning: the `[workspace.package]` version declared in the root `Cargo.toml`. Packaging scripts and CI tasks resolve this version dynamically without duplicating metadata across crate manifests.

The shared environment script `packaging/env.sh` implements `workspace_version()` using `awk` to extract the package version string directly from the root workspace configuration [packaging/env.sh:20-27](). This value is exported as `VERSION` and can be overridden via environment variables (`FIGCRAFT_VERSION`) or CLI flags during release dry-runs [packaging/env.sh:29-34]().

```mermaid
graph TD
    sub5["Cargo.toml"] -->|Parse Workspace Version| sub6["workspace_version()"]
    sub6 -->|Export VERSION| sub7["packaging/env.sh"]
    sub7 -->|Drive Build Matrix| sub8["packaging/macos/package.sh"]
    
    style sub5 fill:#fff,stroke:#333,stroke-width:2px
    style sub6 fill:#fff,stroke:#333,stroke-width:2px
    style sub7 fill:#fff,stroke:#333,stroke-width:2px
    style sub8 fill:#fff,stroke:#333,stroke-width:2px
```

*Diagram: Version Resolution Data Flow from `Cargo.toml` through `packaging/env.sh` to packaging targets.*

Sources: `packaging/env.sh`, `.github/workflows/release.yml` [packaging/env.sh:20-57](), [.github/workflows/release.yml:43-70]().

---

## 2. Asset Pipeline & App Icon Generation

App icons are generated procedurally via `xtask` (`xtask/src/icon.rs`) from a canonical vector master (`assets/app-icon/figcraft.svg`) [xtask/src/icon.rs:1-4](). The icon assets are committed directly to the repository so that standard compilation and packaging workflows do not require external rasterization tools on end-user machines.

The `generate()` function in `xtask/src/icon.rs` reads the master SVG, applies platform-specific viewbox padding (`MAC_VIEW_BOX` for Apple's grid versus standard full-bleed viewboxes for Windows and Linux) [xtask/src/icon.rs:9-35](), and invokes the `resvg` command-line utility to output multi-resolution PNGs, a custom compressed Windows `.ico` file containing multiple embedded sizes [xtask/src/icon.rs:40-70](), and Freedesktop `hicolor` theme directory structures [xtask/src/icon.rs:42-46]().

```mermaid
graph TD
    sub1["assets/app-icon/figcraft.svg"] -->|Read Master SVG| sub2["xtask::icon::generate()"]
    sub2 -->|Invoke resvg CLI| sub3["resvg render()"]
    sub3 -->|Rasterize| sub4["figcraft-<size>.png"]
    sub3 -->|Rasterize| sub5["figcraft.ico"]
    sub3 -->|Rasterize| sub6["hicolor/<size>/apps/"]
    
    style sub1 fill:#fff,stroke:#333,stroke-width:2px
    style sub2 fill:#fff,stroke:#333,stroke-width:2px
    style sub3 fill:#fff,stroke:#333,stroke-width:2px
    style sub4 fill:#fff,stroke:#333,stroke-width:2px
    style sub5 fill:#fff,stroke:#333,stroke-width:2px
    style sub6 fill:#fff,stroke:#333,stroke-width:2px
```

*Diagram: Asset Pipeline Architecture inside `xtask/src/icon.rs` invoking `resvg` for multi-platform icons.*

Sources: `xtask/src/icon.rs`, `assets/app-icon/README.md` [xtask/src/icon.rs:1-77](), [assets/app-icon/README.md:1-41]().

---

## 3. macOS Packaging, Signing & Notarization Workflow

The macOS packaging pipeline (`packaging/macos/package.sh`) compiles universal binaries (supporting both `aarch64-apple-darwin` and `x86_64-apple-darwin`), constructs the `FigCraft.app` bundle structure, injects property lists, signs code using the hardened runtime with specific entitlements, submits archives for Apple Notarization, staples tickets, and packages the result into a compressed drag-to-Applications `.dmg`.

### Key Script Stages
1. **Compilation & Universal Binaries**: Builds release targets using Cargo and combines architecture-specific binaries using `lipo -create` [packaging/macos/package.sh:58-71]().
2. **App Bundle Construction**: Assembles `FigCraft.app/Contents/MacOS/FigCraft`, copies `.icns` bundle icons derived from `iconutil`, and writes `Info.plist` substitutions [packaging/macos/package.sh:112-127]().
3. **Inside-Out Signing**: Signs nested components first (`--options runtime --entitlements packaging/macos/entitlements.plist`), followed by the outer bundle structure [packaging/macos/package.sh:129-133]().
4. **Notarization & Stapling**: When Apple developer credentials are available, archives the bundle into a zip, submits it via `xcrun notarytool`, waits for acceptance, staples the ticket to the app and DMG, and validates execution via `spctl` [packaging/macos/package.sh:83-141]().

Verification of macOS assets is handled independently by `packaging/macos/verify.sh`, which unpacks distributions, inspects `codesign` flags (verifying hardened runtime flags, Developer ID authority, and secure timestamps), and queries Gatekeeper status [packaging/macos/verify.sh:85-136]().

Sources: `packaging/macos/package.sh`, `packaging/macos/verify.sh` [packaging/macos/package.sh:1-160](), [packaging/macos/verify.sh:1-153]().

---

## 4. GitHub Actions Release Pipeline

Continuous release automation is defined in `.github/workflows/release.yml`. Triggered by pushes to the `release` branch or manual `workflow_dispatch` events, the pipeline executes concurrent jobs across Linux, macOS, and Windows runners [.github/workflows/release.yml:9-20]().

| Job Name | Target Runner | Description |
| :--- | :--- | :--- |
| `version` | `ubuntu-latest` | Resolves workspace version and sets up step outputs [.github/workflows/release.yml:43-51]() |
| `macos` | `macos-15-xlarge` | Builds universal binaries, signs, notarizes, and verifies [.github/workflows/release.yml:71-128]() |
| `windows` | `windows-latest` | Compiles across x64, x86, and ARM64 targets, creates installers via WiX [.github/workflows/release.yml:129-167]() |

The release workflow uses restricted GitHub environments (`release`) to secure signing certificates and Apple credentials, while maintaining support for unprivileged dry runs where missing secrets gracefully fallback to unsigned local binaries [.github/workflows/release.yml:4-8]().

Sources: `.github/workflows/release.yml` [.github/workflows/release.yml:1-167]().

---

## 5. Server Installation & Infrastructure Packaging

For self-hosted or cloud deployments of `figcraft-server`, packaging helpers include systemd service definitions, nightly backup routines, and reverse proxy configurations.

### Nginx Integration
The server reverse proxy configuration (`packaging/server/nginx.conf`) manages WebSocket connection upgrades and timeout configurations required for real-time collaboration protocols [packaging/server/nginx.conf:6-42](). It maps incoming client upgrade headers and sets proxy read/send timeouts to accommodate heartbeat pings [packaging/server/nginx.conf:38-40]().

```mermaid
graph TD
    sub1["Client App"] -->|HTTPS / WSS| sub2["Nginx Proxy (nginx.conf)"]
    sub2 -->|WebSocket Upgrade| sub3["figcraft-server (127.0.0.1:47900)"]
    sub3 -->|State Sync / CRDT| sub1
    
    style sub1 fill:#fff,stroke:#333,stroke-width:2px
    style sub2 fill:#fff,stroke:#333,stroke-width:2px
    style sub3 fill:#fff,stroke:#333,stroke-width:2px
```

*Diagram: Request routing and WebSocket upgrade flow between clients, Nginx (`packaging/server/nginx.conf`), and `figcraft-server`.*

### Automated Backups
Nightly data preservation is managed by `packaging/server/figcraft-backup.service`. Implemented as a systemd `oneshot` task, it verifies available disk space (requiring at least twice the storage volume of the server data directory), temporarily stops `figcraft-server` for a clean point-in-time snapshot, creates a compressed tarball in `/var/backups/figcraft-server/`, prunes archives older than 7 days, and safely restarts the service using a `trap` guarantee [packaging/server/figcraft-backup.service:10-20]().

Sources: `packaging/server/nginx.conf`, `packaging/server/figcraft-backup.service` [packaging/server/nginx.conf:1-42](), [packaging/server/figcraft-backup.service:1-20]().

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/collab/src/diff_tests.rs](crates/collab/src/diff_tests.rs)
- [crates/collab/src/merge_tests.rs](crates/collab/src/merge_tests.rs)
- [crates/collab/src/sim_tests.rs](crates/collab/src/sim_tests.rs)
- [crates/doc/src/tests.rs](crates/doc/src/tests.rs)
- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/cmd/view.rs](crates/engine/src/cmd/view.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/format/src/fig/interop_tests.rs](crates/format/src/fig/interop_tests.rs)
- [crates/format/src/fig/kiwi.rs](crates/format/src/fig/kiwi.rs)
- [crates/format/src/fig/mod.rs](crates/format/src/fig/mod.rs)
- [crates/format/src/fig/tests.rs](crates/format/src/fig/tests.rs)
- [crates/ui-egui/src/shortcuts.rs](crates/ui-egui/src/shortcuts.rs)

</details>



## Purpose and Scope
This page details the testing infrastructure and verification methodologies employed across the FigCraft workspace. FigCraft utilizes a multi-layered testing strategy encompassing deterministic unit tests within core crates (`crates/doc`, `crates/engine`), command-driven behavioral integration tests, menu parity validation suites (`cargo xtask parity`), random fuzz-style simulation loops for distributed CRDT convergence (`crates/collab`), and binary interoperability snapshot tests for `.fig` archives (`crates/format`).

---

## 1. Behaviour Test Suites Across Crates
Core business logic and document mutation semantics are verified through extensive unit and integration test suites embedded directly within domain crates. The engine test suite (`crates/engine/src/tests.rs`) exercises end-to-end command execution pipelines, history tracking, transactional rollbacks, and complex structural relationships such as components, variants, and auto layout.

For example, document creation, selection side effects, and atomic undo/redo operations are validated via `create_select_undo_redo` [crates/engine/src/tests.rs:14-25](). Transactional error rollbacks—ensuring invalid property updates leave document state unmodified—are tested in `node_set_and_errors_roll_back` [crates/engine/src/tests.rs:28-41](). Similarly, low-level document constraints, spatial transforms, and cyclic parent checks are verified in document-level tests (`crates/doc/src/tests.rs`) such as `reparent_keeps_world_position_and_rejects_cycles` [crates/doc/src/tests.rs:29-44]() and hit-testing routines [crates/doc/src/tests.rs:113-126]().

```mermaid
graph TD
    subgraph "Engine Test Space"
    S["Session::new()"] --> E["Session::execute()"]
    E --> C["CommandSpec::run"]
    C --> D["Document"]
    D --> U["Session::undo()"]
    U --> R["RollbackVerification"]
    end
```
*Figure 1: Engine test execution and transactional rollback loop.*

Sources: `crates/engine/src/tests.rs:1-149](), `crates/doc/src/tests.rs:1-150]()

---

## 2. Parity Sweeps & Command Registry
To measure feature completeness and alignment with reference tool capabilities, FigCraft maintains a declarative command registry (`crates/engine/src/cmd/mod.rs`) and an incumbent menu catalog (`crates/engine/src/catalog.rs`). 

Each functional domain module exposes a `specs()` collection, which are aggregated once via `OnceLock` into a unified lookup structure inside `registry()` [crates/engine/src/cmd/mod.rs:67-118](). Each command is encapsulated in a `CommandSpec` struct containing its unique identifier string (`id`), user-facing label (`label`), parameter documentation (`params`), history tracking flag (`history`), and executable function pointer (`run`) [crates/engine/src/cmd/mod.rs:35-43]().

Menu paths and shortcut bindings are mapped through `crates/engine/src/catalog.rs`, where items are organized via the `MenuItem` structure [crates/engine/src/catalog.rs:7-11]() and macro definitions (`m!`) [crates/engine/src/catalog.rs:13-17](). Development tooling (`cargo xtask parity`) cross-references registered command IDs against the catalog to compute coverage metrics.

```mermaid
graph TD
    subgraph "Command & Parity Architecture"
    CR["cmd::registry()"] --> L["Vec<CommandSpec>"]
    L --> AC["cmd::all_commands()"]
    AC --> FC["cmd::find_command(id)"]
    CAT["catalog::MENU"] --> PAR["xtask parity Sweep"]
    FC -.-> PAR
    end
```
*Figure 2: Command registry aggregation and parity sweep workflow.*

Sources: `crates/engine/src/cmd/mod.rs:1-132](), `crates/engine/src/catalog.rs:1-145]()

---

## 3. Fuzz-style Command Sweeps & Convergence Simulations
Real-time multiplayer synchronization and CRDT conflict resolution are validated using discrete-event simulation frameworks located in `crates/collab/src/sim_tests.rs`. The test harnesses construct a multi-client topology over simulated networks with randomized packet delivery delays and drop rates.

The simulation loop (`Sim`) drives synthetic concurrent edits via `random_edit` [crates/collab/src/sim_tests.rs:44-125](), exercising node creation, reparenting, reordering, styling, and structural deletion across multiple clients. After randomized execution rounds, `sim.settle()` processes queued network messages [crates/collab/src/sim_tests.rs:139](), and `sim.converged()` asserts that all client replicas reach identical states [crates/collab/src/sim_tests.rs:140-143](). Furthermore, derived property consistency is verified using custom `Recompute` implementations (such as `Width` [crates/collab/src/sim_tests.rs:13-27]()) in tests like `derived_data_is_repaired_after_concurrent_edits` [crates/collab/src/sim_tests.rs:156-164]().

```mermaid
graph TD
    subgraph "Collab Simulation Space"
    SIM["Sim::new()"] --> RNG["Rng::new(seed)"]
    RNG --> ED["random_edit()"]
    ED --> CLI["Client Replicas"]
    CLI --> NET["Sim::step() / Network Latency"]
    NET --> SET["Sim::settle()"]
    SET --> CONV["Sim::converged()"]
    end
```
*Figure 3: Multi-client convergence simulation workflow.*

Sources: `crates/collab/src/sim_tests.rs:1-173]()

---

## 4. Snapshot and Interop Tests (`.fig` / Kiwi)
File format compatibility and parser robustness are verified via snapshot and interop tests (`crates/format/src/fig/interop_tests.rs` and `crates/format/src/fig/tests.rs`). Because `.fig` archives rely on the Kiwi binary schema format [crates/format/src/fig/kiwi.rs:1-8](), serialization and deserialization layers are subjected to strict schema parsing checks, boundary validations, and structural node mapping verifications [crates/format/src/fig/mod.rs:59-70]().

Interoperability suites construct reference documents in-memory (`sample()` [crates/format/src/fig/interop_tests.rs:13-39]()), export them to binary `.fig` archives via `export()` [crates/format/src/fig/interop_tests.rs:43](), and decode the resulting archive structure through `Archive::open()` [crates/format/src/fig/interop_tests.rs:44]() and `decode_canvas()` [crates/format/src/fig/interop_tests.rs:45](). Tests assert that exported properties—such as document color profiles, page opacity, layer geometry outlines, and winding rules—adhere precisely to expected binary schema field layouts [crates/format/src/fig/interop_tests.rs:69-136]().

To protect against malformed inputs or denial-of-service vulnerabilities, the generic Kiwi decoder (`crates/format/src/fig/kiwi.rs`) implements hard caps on recursion depth (`MAX_DEPTH = 64`), total decoded values (`MAX_VALUES = 20_000_000`), and definition counts (`MAX_DEFS = 10_000`), all of which are covered by decoder bounds tests [crates/format/src/fig/kiwi.rs:11-17]().

```mermaid
graph TD
    subgraph "Interop Test Pipeline"
    DOC["Document sample()"] --> EXP["fig::export()"]
    EXP --> ARC["Archive::open()"]
    ARC --> DEC["decode_canvas()"]
    DEC --> SCH["Schema::decode_message()"]
    SCH --> CHK["Assertion Checks"]
    end
```
*Figure 4: File format interop test and binary decoding pipeline.*

Sources: `crates/format/src/fig/mod.rs:1-70](), `crates/format/src/fig/kiwi.rs:1-142](), `crates/format/src/fig/interop_tests.rs:1-155]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/doc/src/props.rs](crates/doc/src/props.rs)
- [crates/engine/src/cmd/props.rs](crates/engine/src/cmd/props.rs)
- [crates/engine/src/codegen.rs](crates/engine/src/codegen.rs)
- [crates/engine/src/devinspect.rs](crates/engine/src/devinspect.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/live.rs](crates/engine/src/live.rs)
- [crates/format/src/fig/assets_tests.rs](crates/format/src/fig/assets_tests.rs)
- [crates/format/src/fig/export.rs](crates/format/src/fig/export.rs)
- [crates/format/src/fig/map.rs](crates/format/src/fig/map.rs)
- [crates/format/src/rest/mod.rs](crates/format/src/rest/mod.rs)
- [crates/format/src/rest/props.rs](crates/format/src/rest/props.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)
- [crates/ui-egui/src/live.rs](crates/ui-egui/src/live.rs)
- [docs/collab-protocol.md](docs/collab-protocol.md)
- [docs/collaboration-parity.md](docs/collaboration-parity.md)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/server.md](docs/server.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)

</details>



## Purpose and Scope

This wiki page provides full technical definitions for FigCraft-specific terms across its pure-Rust architecture. Each term includes architectural roles, data flow patterns, and direct code pointers into the codebase at `https://github.com/storytold/figcraft`. 

---

## 1. Engine Core & Execution

### Session
The central coordination state machine holding the active `Document`, undo/redo `History`, `ViewState`, and selected nodes [crates/engine/src/lib.rs:110-125](). All user actions, UI interactions, API calls, and MCP requests execute transactions through `Session::execute`.
* **Sources:** [crates/engine/src/lib.rs:1-125]()

### CommandSpec
A declarative specification struct defining a stable command identifier (e.g., `node.create`, `align.left`), parameters schema, validation rules, and execution handler [crates/engine/src/lib.rs:59](). Commands are retrieved via registry functions `all_commands()` and `find_command()` [crates/engine/src/lib.rs:59]().
* **Sources:** [crates/engine/src/lib.rs:59]()

### Normalize
A post-execution transformation pass applied to a document state to ensure invariants hold (e.g., auto layout constraints, bounding box rects, non-overlapping indices, and hierarchy integrity). Normalization runs automatically within transaction commit boundaries.
* **Sources:** [crates/engine/src/lib.rs:1-7]()

### Overlay
A transient UI layer or modal construct rendered above the canvas (such as context menus, popovers, or prototyping overlay screens). In prototyping, overlays specify positioning behavior (`OverlayPosition`) relative to trigger elements [crates/format/src/fig/export.rs:25]().
* **Sources:** [crates/format/src/fig/export.rs:25](), [crates/engine/src/lib.rs:1-55]()

### Drag Slop
A minimum pixel displacement threshold applied to pointer event handlers to distinguish between a simple click/selection and an intentional drag gesture, preventing accidental micro-drags during canvas interactions.
* **Sources:** [crates/engine/src/lib.rs:55-64]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Action"] --> B["Command Dispatch"]
        B --> C["Transaction Execution"]
        C --> D["State Normalization"]
    end
    subgraph "Code Entity Space"
        A1["PointerEvent / UI Action"] --> B1["Session::execute"]
        B1 --> C1["CommandSpec handlers in crates/engine/src/cmd/"]
        C1 --> D1["Document::normalize / HistoryEntry commit"]
    end
    A --> A1
    B --> B1
    C --> C1
    D --> D1
```
*Sources:* [crates/engine/src/lib.rs:1-125](), [crates/engine/src/lib.rs:59]()

---

## 2. Document Model & Layout

### Node Changes
The core change-tracking unit used in `.fig` binary formats and synchronization logs [crates/format/src/fig/export.rs:8](). A node change records a layer's `guid`, parent relationship, sibling position index (`parentIndex`), and specific property updates [crates/format/src/fig/export.rs:8](), [crates/format/src/fig/map.rs:5]().
* **Sources:** [crates/format/src/fig/export.rs:8](), [crates/format/src/fig/map.rs:1-10]()

### Auto Layout
A flexbox and grid-based layout engine implemented in `crates/layout` and managed via `AutoLayout` structs [crates/format/src/fig/export.rs:28](). It automatically computes child positions and dimensions based on padding, gap rules, alignment (`mainAlign`, `crossAlign`), and wrapping policies [docs/mcp.md:76-105]().
* **Sources:** [docs/mcp.md:76-105](), [crates/format/src/fig/export.rs:28]()

### Hug / Fill
Layout sizing modes (`Sizing::Hug` and `Sizing::Fill`) governing how auto layout frames and children resize along constraints [docs/mcp.md:78-82](). `Hug` sizes an element to fit its content dimensions, while `Fill` causes a child to stretch and share available parent space proportionally (similar to CSS flexbox flex-grow) [docs/mcp.md:78-82]().
* **Sources:** [docs/mcp.md:78-82]()

### Vector Network
An advanced vector editing model that supersedes traditional paths by storing vertices, segments, and face loops explicitly rather than a single ordered bezier sequence [README.md:103](), [crates/format/src/fig/export.rs:47](). This allows multi-directional branching, per-point corner radii, and non-destructive boolean join operations.
* **Sources:** [README.md:103](), [crates/format/src/fig/export.rs:47-50]()

### Variable Binding
The mapping mechanism connecting node properties (such as fill colors, stroke widths, corner radii, or text content) to dynamic variables defined in document collections [crates/format/src/fig/assets_tests.rs:44-102](). Bindings are stored in the `bound` map on `Node` [crates/format/src/fig/assets_tests.rs:78-102]().
* **Sources:** [crates/format/src/fig/assets_tests.rs:44-102]()

### Extended Collections
A variables feature supporting multiple variable collections, hierarchical overrides, scopes, and mode resolution (e.g., Light vs. Dark theme modes across variable values) [ROADMAP.md:5](), [crates/format/src/fig/assets_tests.rs:48-52]().
* **Sources:** [ROADMAP.md:5](), [crates/format/src/fig/assets_tests.rs:48-52]()

---

## 3. File Formats & Serialization

### Kiwi
A binary schema serialization format used by Figma's `.fig` file format [crates/format/src/fig/export.rs:2](). FigCraft includes a generic Kiwi decoder/encoder (`crates/format/src/fig/kiwi.rs`) that parses raw-deflate chunks, schema definitions, and binary node messages [crates/format/src/fig/export.rs:2-8]().
* **Sources:** [crates/format/src/fig/export.rs:2-8]()

### Parity
The quantitative and qualitative measure of feature completeness, menu equivalence (211/211 commands), and rendering accuracy compared to Figma Design [ROADMAP.md:16](), [docs/target-app-parity.md:18](). Tracked via automated checklists (`cargo xtask parity`) and parity documentation suites [docs/target-app-parity.md:1-10]().
* **Sources:** [ROADMAP.md:16](), [docs/target-app-parity.md:1-10]()

### Xtask
A Cargo workspace utility pattern implemented in workspace tooling to execute custom automation tasks (such as running parity checks, benchmarking, building web assets, or packaging releases) via `cargo xtask` [ROADMAP.md:16](), [Cargo.toml]().
* **Sources:** [ROADMAP.md:16](), [Cargo.toml]()

### Web-Release
A specialized build profile and packaging target configuration optimized for compiling the FigCraft engine and egui frontend to WebAssembly (`figcraft-web`), managing asset embedding and DOM bootstrap [ROADMAP.md:8](), [docs/mcp.md:24]().
* **Sources:** [ROADMAP.md:8](), [docs/mcp.md:24]()

---

## 4. Collaboration, State & Sync

### Join Code
A short, human-readable alphanumeric string (e.g., `K7M-2QX-9TD`) representing a secure reference to a specific file share link on `figcraft-server` [docs/server.md:74-83](). Typing a join code resolves the underlying token without exposing raw URL links [docs/server.md:97-101]().
* **Sources:** [docs/server.md:74-101]()

### Owner Token
A cryptographic authorization token granted upon publishing a file to a public `figcraft-server` instance [docs/server.md:14](), [docs/server.md:68](). It allows the file's creator to manage, update, share, or remove the document across sessions without requiring user accounts [docs/server.md:68-71]().
* **Sources:** [docs/server.md:14](), [docs/server.md:68-71]()

### Spotlight
A real-time collaboration feature that forces a spectator's canvas viewport to lock onto and follow another active participant's camera movement and selection during a live session [ROADMAP.md:5]().
* **Sources:** [ROADMAP.md:5](), [crates/engine/src/live.rs:1-36]()

### Cursor Chat
A live presence feature allowing collaborating users to type short transient chat messages attached directly to their moving cursors on the shared canvas [ROADMAP.md:5]().
* **Sources:** [ROADMAP.md:5](), [crates/ui-egui/src/live.rs:1-30]()

### LiveLink
A core UI and network trait responsible for binding real-time presence indicators, connection state management, user avatar rendering, and multi-user cursor tracking into the egui shell [README.md](), [crates/ui-egui/src/live.rs]() (or related collab modules).
* **Sources:** [README.md](), [crates/ui-egui/src/live.rs]()

### Fractional Indexing
A CRDT sequence-ordering algorithm used to insert items into lists (such as layer trees or ordered children) without reindexing adjacent elements, allowing conflict-free concurrent insertions.
* **Sources:** [ROADMAP.md:1-5](), [crates/engine/src/collab.rs:1-25]()

### LWW (Last-Write-Wins)
A conflict-resolution strategy where concurrent conflicting updates to a single property or scalar field are ordered deterministically using lamport timestamps or wall-clock arrival times.
* **Sources:** [ROADMAP.md:1-5](), [crates/engine/src/collab.rs:1-25]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Join Code Entry"] --> B["Owner Token Validation"]
        B --> C["Live Collaboration Session"]
        C --> D["Conflict Resolution LWW"]
    end
    subgraph "Code Entity Space"
        A1["collab::join_with_code"] --> B1["Server token lookup in figcraft-server"]
        B1 --> C1["LiveLink trait / collab-net Hub"]
        C1 --> D1["Fractional Indexing & LWW merge batches"]
    end
    A --> A1
    B --> B1
    C --> C1
    D --> D1
```
*Sources:* [docs/server.md:68-101](), [crates/engine/src/collab.rs:1-25]()

---

## 5. Rendering, Performance & Automation

### Retained Scene
An internal caching architecture in the render engine where document geometry, paints, and layout structures are pre-compiled into persistent display lists or GPU-friendly primitives, avoiding full re-evaluations during unchanged frame renders [ROADMAP.md:68-70]().
* **Sources:** [README.md:68-70](), [crates/engine/src/lib.rs:1-55]()

### LOD (Level-of-Detail)
A rendering optimization technique where complex vector hierarchies, fine text strokes, or shadow effects are dynamically simplified or omitted when the canvas zoom level drops below specific thresholds.
* **Sources:** [ROADMAP.md:1-10](), [crates/engine/src/lib.rs:1-55]()

### MCP (Model Context Protocol)
An integration server implemented in `crates/mcp` (`figcraft-mcp`) communicating over newline-delimited JSON-RPC 2.0 via stdio [docs/mcp.md:1-8](). It exposes tools for AI agents to inspect document structures, execute commands, and render PNG previews [docs/mcp.md:3-5]().
* **Sources:** [docs/mcp.md:1-8]()

### Control Protocol
A local JSON IPC control channel (`--control <port>`) listening on `127.0.0.1` that permits external clients or the CLI to drive a running FigCraft desktop instance programmatically in real-time [docs/mcp.md:13-15]().
* **Sources:** [docs/mcp.md:13-15](), [crates/engine/src/lib.rs:1-60]()