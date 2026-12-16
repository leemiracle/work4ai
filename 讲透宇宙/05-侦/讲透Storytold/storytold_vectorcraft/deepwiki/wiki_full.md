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

# Page: Getting Started & Development Workflow

# Getting Started & Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [apps/vectorcraft-cli/src/perf.rs](apps/vectorcraft-cli/src/perf.rs)
- [apps/vectorcraft-cli/tests/cli.rs](apps/vectorcraft-cli/tests/cli.rs)
- [apps/vectorcraft-cli/tests/mcp_e2e.rs](apps/vectorcraft-cli/tests/mcp_e2e.rs)
- [apps/vectorcraft/build.rs](apps/vectorcraft/build.rs)
- [clippy.toml](clippy.toml)
- [docs/development.md](docs/development.md)
- [docs/releasing.md](docs/releasing.md)
- [xtask/src/assets.rs](xtask/src/assets.rs)
- [xtask/src/brands.rs](xtask/src/brands.rs)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



This page details the setup, build procedures, development workflows, testing gates, and strict coding policies (including the zero-panic mandate and clean-room constraints) for VectorCraft. It covers building and running the native desktop app, the command-line interface (`vectorcraft-cli`), and the WebAssembly web client, along with workspace maintenance via `cargo xtask`.

---

## 1. Purpose and Scope

VectorCraft is a clean-room, open-source, Rust-native vector illustration application targeting Adobe Illustrator parity. It operates across macOS, Windows, Linux, FreeBSD, and modern web browsers via WebAssembly [README.md:14-19](). Development relies heavily on strict workspace tooling (`cargo xtask`), automated quality gates, and uncompromising reliability rules (banning panics in shipped code) [AGENTS.md:29-42]().

Sources: [README.md:14-19](), [AGENTS.md:29-42]()

---

## 2. Building and Running Applications

VectorCraft provides three main application entry points housed in the `apps/` directory:
1. **Desktop Host (`vectorcraft`)**: Built on `eframe` and `egui`, supporting native menus, windows, preference persistence, and optional control server integration.
2. **CLI & Automation Host (`vectorcraft-cli`)**: Supports headless execution, command scripting (`run`), MCP (Model Context Protocol) servers over stdio, and performance benchmarking [apps/vectorcraft-cli/tests/cli.rs:17-84]().
3. **Web Client (`vectorcraft-web`)**: Compiles to `wasm32-unknown-unknown` and uses `trunk` for asset management and serving [docs/development.md:3-13]().

### Building and Running the Desktop App
To run the desktop application natively in release mode with control server options enabled:
```sh
cargo run --release -p vectorcraft -- --control 7979
```
On Windows, the build script embeds the native application icon and version resource metadata (`VERSIONINFO`) into `vectorcraft.exe` [apps/vectorcraft/build.rs:1-29]().

### Building and Running the CLI
The CLI supports batch command execution, inspection, and MCP transport protocols:
```sh
cargo run --release -p vectorcraft-cli -- run --cmd file.new --params '{"width":800,"height":600}'
```

### Building and Running the Web App (WASM)
The web build targets WebAssembly and utilizes `wgpu` (WebGPU / WebGL2 fallback) [docs/development.md:3-5]().
```sh
rustup target add wasm32-unknown-unknown
cargo install trunk --locked
cd apps/vectorcraft-web
trunk build --release              # Writes files to dist/web
trunk serve --release              # Starts dev server on http://127.0.0.1:8766
```

```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub6 ["Code Entity Space"]
    
    sub5_1["Desktop Application"] --> code1["apps/vectorcraft"]
    sub5_2["CLI & Automation"] --> code2["apps/vectorcraft-cli"]
    sub5_3["Web Assembly App"] --> code3["apps/vectorcraft-web"]
    
    code1 --> code4["eframe / native host"]
    code2 --> code5["vectorcraft_engine::Session"]
    code3 --> code6["trunk build & wasm-bindgen"]
    
    sub5_1 --- sub5
    sub5_2 --- sub5
    sub5_3 --- sub5
    code1 --- sub6
    code2 --- sub6
    code3 --- sub6
```
*Figure 1: Bridging application deployment concepts to workspace packages (`apps/*`).*

Sources: [README.md:14-19](), [docs/development.md:3-25](), [apps/vectorcraft/build.rs:1-29](), [apps/vectorcraft-cli/tests/cli.rs:17-84]()

---

## 3. Workspace Automation via `cargo xtask`

All cross-cutting workspace maintenance tasks are driven by the `xtask` package located at `xtask/src/main.rs`. Rather than relying on shell scripts or external orchestrators, xtask commands are written in pure Rust using `std::process` [xtask/src/main.rs:1-4]().

### Common Xtask Subcommands
* `cargo xtask layers`: Verifies crate dependency layering against `plan/architecture.md §3` [xtask/src/main.rs:23,101-133]().
* `cargo xtask assets`: Scans workspace files to ensure every non-code asset has an attribution entry in `ASSETS.md` [xtask/src/assets.rs:1-62]().
* `cargo xtask brands`: Enforces that user-visible strings, command catalogs, and packaging metadata do not contain competing vendor names (unless marked with `brand-ok`) [xtask/src/brands.rs:1-65]().
* `cargo xtask wasm`: Verifies compilation of all L0–L5 crates and the egui shell for `wasm32-unknown-unknown` [xtask/src/main.rs:24,135-165]().
* `cargo xtask ci`: Executes the complete quality gate sequence (`fmt`, `clippy`, `test`, `assets`, `brands`, `layers`, `wasm`) [xtask/src/main.rs:25,167-176]().
* `cargo xtask version`: Queries or updates workspace version metadata in root `Cargo.toml` [xtask/src/main.rs:46]().

```mermaid
graph TD
    sub3 ["Natural Language Space"]
    sub4 ["Code Entity Space"]
    
    sub3_1["Layer Validation"] --> code_layers["xtask::cmd_layers()"]
    sub3_2["Asset Attribution Check"] --> code_assets["xtask::assets::run()"]
    sub3_3["Brand Compliance Lint"] --> code_brands["xtask::brands::run()"]
    sub3_4["WASM Compatibility Check"] --> code_wasm["xtask::cmd_wasm()"]
    sub3_5["Continuous Integration Gate"] --> code_ci["xtask::cmd_ci()"]
    
    code_layers --> file_layers["xtask/src/layers.rs"]
    code_assets --> file_assets["xtask/src/assets.rs"]
    code_brands --> file_brands["xtask/src/brands.rs"]
    code_wasm --> file_main["xtask/src/main.rs"]
    code_ci --> file_main
    
    sub3_1 --- sub3
    sub3_2 --- sub3
    sub3_3 --- sub3
    sub3_4 --- sub3
    sub3_5 --- sub3
    file_layers --- sub4
    file_assets --- sub4
    file_brands --- sub4
    file_main --- sub4
```
*Figure 2: Mapping xtask operations to underlying source modules.*

Sources: [xtask/src/main.rs:1-176](), [xtask/src/assets.rs:1-62](), [xtask/src/brands.rs:1-65]()

---

## 4. Coding Rules: Zero-Panic & Clean-Room Policies

VectorCraft enforces strict non-negotiable coding standards across the codebase [AGENTS.md:14-43]().

### Zero-Panic Mandate
To prevent loss of unsaved user work, panics in production code are strictly forbidden [AGENTS.md:29-35](). Workspace clippy lints ban the following items outside of test modules:
* `unwrap()`
* `expect()`
* `panic!()`
* `unreachable!()`
* `todo!()`
* `unimplemented!()`

Fallible operations must return `Result` or `Option`, propagating errors cleanly via `?` or handling them explicitly [AGENTS.md:30-31](). 

As a final defense line, `vectorcraft_engine::guard` intercepts panics at entry points (such as command execution, tool event loops, MCP requests, and UI frames), rolls back the document state, and reports an internal engine error rather than terminating [AGENTS.md:35]().

### Clean-Room Constraint
The codebase is a strict clean-room reimplementation. Developers must never read, disassemble, or copy code, artwork, presets, or UI assets from proprietary bundles like Adobe Illustrator [AGENTS.md:15](). All features are derived from public documentation and black-box behavioral observation [AGENTS.md:15]().

Sources: [AGENTS.md:14-43](), [.github/pull_request_template.md:9-17]()

---

## 5. Typography and Optional Fonts (`CRAFT_FONTS_DIR`)

Font files are excluded from the repository. Shared styling fonts live in the external repository [storytold/craft-fonts](https://github.com/storytold/craft-fonts) [AGENTS.md:25](), [docs/development.md:27-32]().

* **Embedding via Build Script**: `crates/text/build.rs` reads `fonts/manifest.txt` from the path supplied by the environment variable `CRAFT_FONTS_DIR` and embeds them into `vectorcraft_text::CRAFT_FONTS` [AGENTS.md:25](), [docs/development.md:44-49]().
* **Web Build Constraints**: Web builds embed only `BIZ UDPGothic Regular` to stay well beneath static host file size limits [docs/development.md:50-52]().
* **CI Integration**: Release workflows and CI pipelines check out `craft-fonts` at a pinned reference commit and execute with `CRAFT_FONTS_REQUIRED=1` [docs/development.md:57-59]().

Sources: [AGENTS.md:25](), [docs/development.md:27-60]()

---

## 6. Testing Gates and Performance Budgets

Quality gates are validated prior to every commit using comprehensive test suites and automated performance benchmarks [AGENTS.md:42]().

* **Performance Budgets**: The CLI provides a performance benchmarking utility (`vectorcraft-cli perf`) which measures rendering, hit testing, file serialization, and Pathfinder booleans against strict time budgets [apps/vectorcraft-cli/src/perf.rs:1-164]().
* **Integration and Fuzz Testing**: Automated tests validate protocol correctness (`apps/vectorcraft-cli/tests/cli.rs`) and import resilience via fuzzing suites [apps/vectorcraft-cli/tests/cli.rs:1-98](), [AGENTS.md:36]().

Sources: [AGENTS.md:36,42](), [apps/vectorcraft-cli/src/perf.rs:1-164](), [apps/vectorcraft-cli/tests/cli.rs:1-98]()

---

# Page: Crate Layering Architecture

# Crate Layering Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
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
- [xtask/src/layers.rs](xtask/src/layers.rs)

</details>



## Purpose and Scope
This document defines the crate layering architecture of VectorCraft. The codebase is organized into a strict 7-layer workspace hierarchy to enforce clean separation of concerns, prevent circular dependencies, and maintain strict modularity between pure geometry, document models, engines, UI frontends, and automation interfaces. Dependency flow is strictly unidirectional: crates in higher layers may depend on crates in lower layers, but lower layers are prohibited from referencing higher layers. Architecture violations are automatically detected and blocked by the `xtask` harness.

Sources: [`Cargo.toml:1-5](), [`Cargo.toml:13-36]()

---

## The 7-Layer Workspace Model
VectorCraft organizes its workspace crates (`Cargo.toml`) into distinct architectural tiers. The workspace layout maps domain responsibilities from raw mathematical primitives up to application hosts and automation layers.

```mermaid
graph TD
    subgraph "Layer 6: UI, MCP & Plugins"
        L6_UI["vectorcraft-ui-egui"]
        L6_MCP["vectorcraft-mcp"]
        L6_PL["vectorcraft-plugins"]
    end

    subgraph "Layer 5: Engine"
        L5_ENG["vectorcraft-engine"]
    end

    subgraph "Layer 4: Tools"
        L4_TL["vectorcraft-tools"]
    end

    subgraph "Layer 3: Rendering & Formats"
        L3_REN["vectorcraft-render"]
        L3_SVG["vectorcraft-svg"]
        L3_PDF["vectorcraft-pdf"]
        L3_FMT["vectorcraft-format"]
    end

    subgraph "Layer 2: Typography & Effects"
        L2_TXT["vectorcraft-text"]
        L2_FX["vectorcraft-effects"]
    end

    subgraph "Layer 1: Document & Geometry Utils"
        L1_DOC["vectorcraft-doc"]
        L1_POP["vectorcraft-pathops"]
        L1_BR["vectorcraft-brush"]
    end

    subgraph "Layer 0: Foundation"
        L0_GM["vectorcraft-geom"]
        L0_CL["vectorcraft-color"]
    end

    L6_UI --> L5_ENG
    L6_MCP --> L5_ENG
    L5_ENG --> L4_TL
    L4_TL --> L3_REN
    L3_REN --> L2_TXT
    L2_TXT --> L1_DOC
    L1_DOC --> L0_GM
```

### Layer Breakdown Table

| Layer | Tier Name | Crates Included | Primary Responsibility |
| :--- | :--- | :--- | :--- |
| **Layer 0** | Foundation | `vectorcraft-geom`, `vectorcraft-color` | Basic geometric primitives (`Affine`, `Point`, `Rect`, `BezPath`) and color spaces (`Color`, `Paint`). |
| **Layer 1** | Document & Core Utils | `vectorcraft-doc`, `vectorcraft-pathops`, `vectorcraft-brush` | Pure data document model (`Document`, `Node`, `Selection`), boolean path operations, and brush engines. |
| **Layer 2** | Typography & Effects | `vectorcraft-text`, `vectorcraft-effects` | OpenType font shaping, text layout, and live effect baking/reshaping. |
| **Layer 3** | Render & Formats | `vectorcraft-render`, `vectorcraft-svg`, `vectorcraft-pdf`, `vectorcraft-format` | Rasterization pipeline (`vello_cpu`), SVG import/export (`usvg`), PDF generation (`krilla`), and interchange encoders. |
| **Layer 4** | Interactive Tools | `vectorcraft-tools` | Pointer event state machines, interactive action generation (`Action`), and tool settings (`[crates/tools/src/lib.rs:1-10]()`). |
| **Layer 5** | Engine & Command System | `vectorcraft-engine` | Session lifecycle (`Session`), undo/redo history, command registry, and execution pipeline (`[crates/engine/src/tooling.rs:1-10]()`). |
| **Layer 6** | UI, MCP & Plugins | `vectorcraft-ui-egui`, `vectorcraft-mcp`, `vectorcraft-plugins` | `egui` presentation frontend (`[crates/ui-egui/src/lib.rs:1-50]`), Model Context Protocol (MCP) server, and WebAssembly plugin host. |

Sources: [`Cargo.toml:13-36](), [`crates/tools/src/lib.rs:1-10](), [`crates/engine/src/tooling.rs:1-10](), [`crates/ui-egui/src/lib.rs:1-50]()

---

## Intra-Layer Ordering and `UI_CRATES` Restrictions

Within individual layers, dependencies are governed by `INTRA_LAYER_ORDER` rules defined in the xtask automation configuration. Crates residing in the same layer cannot form circular dependencies. Furthermore, strict boundary restrictions apply to user interface (UI) components:

1. **`UI_CRATES` Isolation**: Crates categorized under UI (`vectorcraft-ui-egui`) or execution presentation layers cannot be imported by lower-level geometric, document, or rendering engines (`vectorcraft-doc`, `vectorcraft-engine`). This ensures headless operation, automated testing, and MCP agent execution are completely decoupled from `egui` or windowing frameworks.
2. **Command Delegation**: Lower layers communicate requests upward solely through abstract enums (`Action`, `UiRequest`) rather than direct function calls into frontend UI modules (`[crates/engine/src/tooling.rs:45-53]()`).

```mermaid
sequenceDiagram
    participant User as "User/MCP Client"
    participant UI as "vectorcraft-ui-egui"
    participant Engine as "vectorcraft-engine"
    participant Tools as "vectorcraft-tools"

    User->>UI: "PointerEvent / Key Press"
    UI->>Engine: "Session::pointer(ev, view)"
    Engine->>Tools: "Tool::pointer(cx, ev)"
    Tools-->>Engine: "Vec<Action> (Begin, Preview, Commit)"
    Engine->>Engine: "Execute Command / Update History"
    Engine-->>UI: "Result<Vec<UiRequest>>"
    UI->>UI: "Render Canvas Overlay & Chrome"
```

Sources: [`Cargo.toml:13-36](), [`crates/engine/src/tooling.rs:45-53](), [`crates/ui-egui/src/lib.rs:1-50]()

---

## Enforcement via `xtask/src/layers.rs`

Layering rules are programmatically enforced via cargo xtask automation commands. The module `xtask/src/layers.rs` parses the workspace dependency tree and validates each crate's `Cargo.toml` against the predefined layering rules.

### Validation Checks Performed by `xtask/src/layers.rs`:
* **Downward-Only Dependency Graph**: Verifies that no crate at Layer $N$ depends upon a crate at Layer $N+1$ or higher.
* **Intra-Layer Cycle Detection**: Ensures no circular references exist among sibling crates within the same layer index.
* **UI Contamination Guard**: Scans dependency graphs of core math, geometry, and engine crates (`vectorcraft-geom` through `vectorcraft-engine`) to guarantee zero references to UI frameworks (`egui`, `eframe`, or `vectorcraft-ui-egui`).

Running the enforcement gate is integrated into the CI pipeline:
```bash
cargo xtask layers
```
If a dependency violation is detected, `xtask` outputs the offending edge in the dependency tree and terminates with a non-zero exit code.

Sources: [`Cargo.toml:1-36]()

---

# Page: Applications (desktop, CLI, web)

# Applications (desktop, CLI, web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/vectorcraft-cli/src/main.rs](apps/vectorcraft-cli/src/main.rs)
- [apps/vectorcraft-web/Cargo.toml](apps/vectorcraft-web/Cargo.toml)
- [apps/vectorcraft-web/src/web.rs](apps/vectorcraft-web/src/web.rs)
- [apps/vectorcraft/Cargo.toml](apps/vectorcraft/Cargo.toml)
- [apps/vectorcraft/src/main.rs](apps/vectorcraft/src/main.rs)
- [apps/vectorcraft/src/native_menu.rs](apps/vectorcraft/src/native_menu.rs)
- [crates/engine/src/cmd/place/mod.rs](crates/engine/src/cmd/place/mod.rs)
- [crates/engine/src/cmd/views.rs](crates/engine/src/cmd/views.rs)
- [crates/engine/src/tests_place.rs](crates/engine/src/tests_place.rs)
- [crates/engine/src/tests_transparencygrid.rs](crates/engine/src/tests_transparencygrid.rs)
- [crates/mcp/Cargo.toml](crates/mcp/Cargo.toml)
- [crates/mcp/src/lib.rs](crates/mcp/src/lib.rs)
- [crates/mcp/src/logging.rs](crates/mcp/src/logging.rs)
- [crates/mcp/src/prompts.rs](crates/mcp/src/prompts.rs)
- [crates/mcp/src/resources.rs](crates/mcp/src/resources.rs)
- [crates/mcp/src/server.rs](crates/mcp/src/server.rs)
- [crates/mcp/src/tests_place.rs](crates/mcp/src/tests_place.rs)
- [crates/mcp/src/tests_protocol.rs](crates/mcp/src/tests_protocol.rs)
- [crates/mcp/tests/protocol_props.rs](crates/mcp/tests/protocol_props.rs)
- [crates/ui-egui/src/dialogs/place.rs](crates/ui-egui/src/dialogs/place.rs)
- [crates/ui-egui/src/place.rs](crates/ui-egui/src/place.rs)
- [crates/ui-egui/src/tests_place.rs](crates/ui-egui/src/tests_place.rs)
- [crates/ui-egui/src/tests_transparencygrid.rs](crates/ui-egui/src/tests_transparencygrid.rs)
- [xtask/src/layers.rs](xtask/src/layers.rs)

</details>



## Purpose and Scope

This page documents the L7 application tier and packaging wrappers of the VectorCraft workspace, located under the `apps/` directory [Cargo.toml:3](). It covers the native desktop application host (`apps/vectorcraft`), the command-line interface and automation wrapper (`apps/vectorcraft-cli`), and the browser WebAssembly target (`apps/vectorcraft-web`). These binaries are exempt from the strict L0–L6 core dependency layering rules [xtask/src/layers.rs:18], acting as orchestrators that bind core rendering, document models, editing engines, and user interfaces into deployable targets.

Sources: `Cargo.toml`, `xtask/src/layers.rs`

---

## Desktop Application Host (`apps/vectorcraft`)

The desktop host is built around `eframe` [apps/vectorcraft/Cargo.toml:15]() (winit/egui integration) and embeds the `vectorcraft-ui-egui` crate [apps/vectorcraft/Cargo.toml:14](). The application state is driven by the `App` struct implementing `eframe::App` [apps/vectorcraft/src/main.rs:21-23]().

### Lifecycle and Main Loop

The `logic()` method updates the application state, manages macOS native menus if active [apps/vectorcraft/src/main.rs:25-33](), routes frame updates via `VectorcraftApp::logic()` [apps/vectorcraft/src/main.rs:34](), tracks window size/position [apps/vectorcraft/src/main.rs:35](), and handles quit signals [apps/vectorcraft/src/main.rs:36-38]().

```mermaid
graph TD
    A["eframe::App::logic"] --> B["native_menu::NativeMenu::poll"]
    A --> C["VectorcraftApp::logic"]
    A --> D["window::track"]
    C --> E{"ui.status == quit"}
    E -- "Yes" --> F["ViewportCommand::Close"]
    E -- "No" --> G["ContinueFrame"]
```
Sources: `apps/vectorcraft/src/main.rs`

### Services and Preferences

Desktop-specific integration services are injected into the UI layer via `Services` [apps/vectorcraft/src/main.rs:176-179]() (`apps/vectorcraft/src/main.rs`), handling native file pickers (`rfd::FileDialog`) [apps/vectorcraft/src/main.rs:132-139](), atomic file writes (`fileio::write_atomic`) [apps/vectorcraft/src/main.rs:126](), clipboard synchronization (`arboard`) [apps/vectorcraft/Cargo.toml:22](), and folder revelation (`reveal`) [apps/vectorcraft/src/main.rs:142-169]().

User preferences are serialized to JSON and stored in platform-specific configuration directories (`~/Library/Application Support/VectorCraft` on macOS, `%APPDATA%\VectorCraft` on Windows, and `$XDG_CONFIG_HOME/vectorcraft` or `~/.config/vectorcraft` on Linux) [apps/vectorcraft/src/main.rs:66-90](). A legacy fallback checks for former project names (`DrawCraft`) to preserve settings during transitions [apps/vectorcraft/src/main.rs:74-76](). Preferences can be bypassed entirely using the `VECTORCRAFT_NO_PREFS` environment variable [apps/vectorcraft/src/main.rs:93-95]().

Sources: `apps/vectorcraft/src/main.rs`, `apps/vectorcraft/Cargo.toml`

### Native Menus on macOS

On macOS targets, `apps/vectorcraft/src/native_menu.rs` constructs a native system menu bar via the `muda` crate [apps/vectorcraft/Cargo.toml:32](), mirroring the in-window menu hierarchy defined in `vectorcraft_ui_egui::menus` [apps/vectorcraft/src/native_menu.rs:52](). 

The `NativeMenu` struct polls menu events periodically, translates them into command dispatches (`menus::invoke`) [apps/vectorcraft/src/native_menu.rs:77-81](), synchronizes command enablement states (`menus::enabled`) [apps/vectorcraft/src/native_menu.rs:101](), updates check marks [apps/vectorcraft/src/native_menu.rs:131](), and dynamically updates labels (such as dynamic undo/redo descriptions) [apps/vectorcraft/src/native_menu.rs:105-127]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    NS1["MacOSNativeMenuBar"]
    NS2["MenuEventReceiver"]
    NS3["CommandDispatcher"]
    end
    subgraph "CodeEntitySpace"
    CE1["native_menu::NativeMenu"]
    CE2["muda::MenuEvent::receiver"]
    CE3["vectorcraft_ui_egui::menus::invoke"]
    CE4["vectorcraft_ui_egui::menus::enabled"]
    end
    NS1 --> CE1
    NS2 --> CE2
    NS3 --> CE3
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
```
Sources: `apps/vectorcraft/src/native_menu.rs`, `apps/vectorcraft/Cargo.toml`

---

## Command Line Interface (`vectorcraft-cli`)

The `vectorcraft-cli` binary provides headless batch processing, performance benchmarking, document conversion, and a Model Context Protocol (MCP) server integration [apps/vectorcraft-cli/src/main.rs:52-84]().

### Subcommand Router

The CLI entry point parses command-line arguments and routes them to specific handlers [apps/vectorcraft-cli/src/main.rs:92-111]():
- `mcp`: Launches the Model Context Protocol server over stdio [apps/vectorcraft-cli/src/main.rs:121-153]().
- `run`: Executes a batch of engine commands on an optional input file and writes out exports [apps/vectorcraft-cli/src/main.rs:60-63]().
- `commands`: Dumps the full engine command catalogue as JSON [apps/vectorcraft-cli/src/main.rs:65-66]().
- `convert`: Translates input files between supported vector/raster formats [apps/vectorcraft-cli/src/main.rs:68-72]().
- `info`: Prints document metrics (title, color mode, artboards, object counts, fonts) as JSON [apps/vectorcraft-cli/src/main.rs:74-75]().
- `bench`: Measures rendering frame times (warm) across single-threaded and multi-threaded paths [apps/vectorcraft-cli/src/main.rs:77-79]().
- `perf`: Executes automated assertions against performance budgets [apps/vectorcraft-cli/src/main.rs:81-83]().

To prevent panics from broken pipes when output is piped into utilities like `head`, `vectorcraft-cli` defines custom printing macros (`out!` and `outln!`) that quietly exit with status code `0` on `ErrorKind::BrokenPipe` [apps/vectorcraft-cli/src/main.rs:17-35, 42-50]().

Sources: `apps/vectorcraft-cli/src/main.rs`

### MCP Integration

The `mcp` subcommand initializes `vectorcraft_mcp::Server` using either a `Remote` backend (connecting over TCP JSON-lines to a running desktop host instance via `--control <addr>`) or a `Headless` backend (hosting an in-process `vectorcraft_engine::Session`) [apps/vectorcraft-cli/src/main.rs:121-153, crates/mcp/src/lib.rs:7-12]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    NL1["CLICommandInput"]
    NL2["MCPServerProtocol"]
    NL3["RemoteOrHeadlessBackend"]
    end
    subgraph "CodeEntitySpace"
    CE1["vectorcraft_cli::main::mcp"]
    CE2["vectorcraft_mcp::Server"]
    CE3["vectorcraft_mcp::Backend"]
    CE4["vectorcraft_mcp::Remote"]
    CE5["vectorcraft_mcp::Headless"]
    end
    NL1 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    CE3 --> CE5
```
Sources: `apps/vectorcraft-cli/src/main.rs`, `crates/mcp/src/lib.rs`

---

## WebAssembly Build (`vectorcraft-web`)

The `vectorcraft-web` crate targets the `wasm32-unknown-unknown` architecture, compiling the vector illustration engine and UI frontend into a WebAssembly module. It interfaces with the browser DOM via `eframe` and `wasm-bindgen`, exposing an in-browser vector graphics workspace without requiring native installation. Document state management and canvas rendering run entirely within the web worker / browser rendering thread context provided by the Vello CPU rasterizer and egui canvas shell.

Sources: `apps/vectorcraft-web/Cargo.toml`, `Cargo.toml`

---

# Page: Document Model & Geometry

# Document Model & Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/src/lib.rs](crates/color/src/lib.rs)
- [crates/doc/src/appearance.rs](crates/doc/src/appearance.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)

</details>



## Purpose and Scope

This section provides a high-level overview of the pure-data and geometry layers in VectorCraft (`vectorcraft-doc`, `vectorcraft-geom`, `vectorcraft-color`, and `vectorcraft-pathops`). These core crates define the foundational data structures for persistent document trees, graphical objects, color management, path boolean operations, typography, and live distortion effects. 

Because this is a parent overview page, deep technical implementations are deferred to the child pages. Each sub-topic below introduces a key architectural component, its high-level role, and a link to its dedicated deep-dive page.

```mermaid
graph TD
  subgraph "Natural Language Space"
    Doc["Persistent Document Tree"]
    Col["Color Spaces & Swatches"]
    Geo["Geometry & Boolean Paths"]
    Txt["Typography & Text Layouts"]
    FX["Live Effects & Strokes"]
  end
  subgraph "Code Entity Space"
    C_Doc["crates/vectorcraft-doc"]
    C_Col["crates/vectorcraft-color"]
    C_Geo["crates/vectorcraft-geom & pathops"]
    C_Txt["crates/vectorcraft-text"]
    C_FX["crates/vectorcraft-effects"]
  end
  Doc --> C_Doc
  Col --> C_Col
  Geo --> C_Geo
  Txt --> C_Txt
  FX --> C_FX
```
*Sources: [crates/doc/src/lib.rs:1-89](), [crates/color/src/lib.rs:1-24]()*

---

## 2.1 Document Tree, Nodes and Appearance

VectorCraft documents are modeled as persistent trees where child nodes are wrapped in `Arc<Node>`, allowing for cheap, copy-on-write (CoW) updates [crates/doc/src/lib.rs:1-5](). Edits traverse through `Document::node_mut`, cloning only the nodes along the path from the root to the edited node, which provides an efficient undo history mechanism [crates/doc/src/lib.rs:3-5](). Nodes encompass artboards, layers, groups, paths, live shapes, and text objects identified by stable `NodeId` values [crates/doc/src/node.rs:14-17]().

The appearance stack manages multiple fills and strokes per object, each carrying distinct opacity, blend modes, and stroke alignments (`StrokeAlign::Center`, `StrokeAlign::Inside`, `StrokeAlign::Outside`) [crates/doc/src/appearance.rs:24-29](). Hit testing, isolation modes, and clipping nests are resolved over this tree structure.

For full technical details, see [Document Tree, Nodes and Appearance](#2.1).

*Sources: [crates/doc/src/lib.rs:1-5](), [crates/doc/src/node.rs:14-17](), [crates/doc/src/appearance.rs:24-29]()*

---

## 2.2 Color, Swatches and Color Management

The `vectorcraft-color` crate handles color models, gamuts, profiles, and swatches [crates/color/src/lib.rs:1-16](). Colors maintain their authoring space (`Color::Rgb`, `Color::Cmyk`, `Color::Gray`, and device-independent CIE `Color::Lab`) to prevent quantization drift during roundtripping [crates/color/src/lib.rs:25-50](). 

Swatches support spot, global, and tint variants organized within `SwatchGroup` collections [crates/doc/src/lib.rs:86-88](). Color management services (CMS) coordinate ICC profiles, soft-proofing, and out-of-gamut warnings for prepress workflows [crates/color/src/lib.rs:102-113]().

For full technical details, see [Color, Swatches and Color Management](#2.2).

*Sources: [crates/color/src/lib.rs:1-50](), [crates/color/src/lib.rs:102-113](), [crates/doc/src/lib.rs:86-88]()*

---

## 2.3 Path Operations & Geometry Utilities

Vector operations and spatial primitives are handled by `vectorcraft-geom` and `vectorcraft-pathops`. This subsystem provides robust geometric primitives (points, rects, oriented boxes, and bezier paths) alongside projective transforms [crates/doc/src/lib.rs:84](). 

Path operations include boolean combinations (union, intersection, difference, exclusion), contour offsetting, planar graph extraction, and automatic shape recognition. These utilities operate entirely on pure data structures without direct rendering side-effects.

For full technical details, see [Path Operations & Geometry Utilities](#2.3).

*Sources: [crates/doc/src/lib.rs:84]()*

---

## 2.4 Text and Typography

Typography within VectorCraft is divided between the `vectorcraft-text` crate—which manages low-level font databases, shaping, glyph metrics, and OpenType feature extraction—and the document text model [crates/doc/src/lib.rs:79-82](). 

Documents represent text via `TextObject` structures containing character runs, paragraph styles, text wrapping boundaries, and path text effects [crates/doc/src/lib.rs:79-82](). Type commands allow interactive layout modification, vertical text formatting, and glyph substitution tracking.

For full technical details, see [Text and Typography](#2.4).

*Sources: [crates/doc/src/lib.rs:79-82]()*

---

## 2.5 Live Effects, Distortion and Stroke Geometry

Live effects and distortions are managed by the `vectorcraft-effects` crate and integrated into object appearance stacks [crates/render/src/lib.rs:36](). This includes live filters (raster effects, blurs, shadows, glows), shape-preserving envelopes and blends, width profile generators, stroke expansion routines, custom dash patterns, and arrowheads [crates/doc/src/appearance.rs:31-101]().

These effects can remain live for non-destructive editing or be explicitly baked down into underlying path geometry via `expand_live` routines [crates/render/src/lib.rs:34]().

For full technical details, see [Live Effects, Distortion and Stroke Geometry](#2.5).

*Sources: [crates/doc/src/appearance.rs:31-101](), [crates/render/src/lib.rs:34-36]()*

---

## Data Pipeline Architecture

```mermaid
graph TD
  subgraph "Document Layer"
    DocRoot["Document Struct"]
    ArcNode["Arc<Node> Tree"]
    NodeKind["NodeKind (Path, Text, Group, Shape)"]
  end
  subgraph "Data & Geometry"
    ColDef["Color (Rgb, Cmyk, Lab)"]
    GeoPrim["BezPath & Affine Transforms"]
    EffStack["Appearance & Effects Stack"]
  end
  subgraph "Rendering Core"
    RenderOpts["RenderOptions"]
    RendererAPI["Renderer / vello_cpu"]
  end
  
  DocRoot --> ArcNode
  ArcNode --> NodeKind
  NodeKind --> ColDef
  NodeKind --> GeoPrim
  NodeKind --> EffStack
  EffStack --> RenderOpts
  RenderOpts --> RendererAPI
```
*Sources: [crates/doc/src/lib.rs:1-39](), [crates/color/src/lib.rs:25-50](), [crates/render/src/lib.rs:68-100]()*

---

# Page: Document Tree, Nodes and Appearance

# Document Tree, Nodes and Appearance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/appearance.rs](crates/doc/src/appearance.rs)
- [crates/doc/src/hit.rs](crates/doc/src/hit.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/engine/src/cmd/appearance.rs](crates/engine/src/cmd/appearance.rs)
- [crates/engine/src/cmd/layer.rs](crates/engine/src/cmd/layer.rs)
- [crates/engine/src/tests_appearance.rs](crates/engine/src/tests_appearance.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/ui-egui/src/panels/appearance.rs](crates/ui-egui/src/panels/appearance.rs)
- [crates/ui-egui/src/panels/layers.rs](crates/ui-egui/src/panels/layers.rs)
- [crates/ui-egui/src/panels/tests_appearance.rs](crates/ui-egui/src/panels/tests_appearance.rs)

</details>



## Purpose and Scope
This section documents the foundational pure-data representation of VectorCraft vector illustrations: the persistent copy-on-write `Arc` node tree, the `Node` and `NodeKind` taxonomy, artboards, layer structures, the appearance stack (fills, strokes, and effects), and hit-testing routines. All document state resides in pure data structures (`crates/doc/`) allowing for decoupled manipulation, undo snapshots, and multi-threaded or CPU-based rasterization.

Sources: `crates/doc/src/lib.rs:1-6`, `crates/doc/src/node.rs:1-15`, `crates/doc/src/appearance.rs:1-3`

---

## Document and Copy-on-Write Arc Tree Architecture

The document model is centered around the `Document` struct, where the node hierarchy is stored using thread-safe reference-counted pointers (`std::sync::Arc<Node>`). Edits operate through `Document::node_mut()`, which performs path-copying (clone-on-write) only for nodes residing on the path from the root to the edited node. Keeping prior `Document` instances acts as a cheap, persistent undo/redo snapshot mechanism.

```mermaid
graph TD
    sub5["Document struct"]
    sub5 -->|root| NodeA["Arc<Node> root"]
    NodeA -->|children| NodeB["Arc<Node> Layer 1"]
    NodeA -->|children| NodeC["Arc<Node> Layer 2 (Shared)"]
    NodeB -->|children| NodeD["Arc<Node> Path Object"]
    
    style sub5 fill:none,stroke:none
    style NodeA fill:none,stroke:none
    style NodeB fill:none,stroke:none
    style NodeC fill:none,stroke:none
    style NodeD fill:none,stroke:none
```
*Diagram 1: Copy-on-Write Tree Architecture mapping `Document` root pointers to immutable `Arc<Node>` hierarchies.*

Sources: `crates/doc/src/lib.rs:1-5`, `crates/doc/src/node.rs:3-5`

---

## Node Model and NodeKinds

Every object in VectorCraft is represented by a `Node` containing a stable `NodeId`, a `NodeKind` variant, geometric bounds, an `Appearance` stack, and basic metadata (visibility, lock state, name).

### NodeId and NodeKind Taxonomy
- `NodeId`: A stable, per-document 64-bit identifier (`crates/doc/src/node.rs:14-17`) that is never reused during a document's lifecycle.
- `NodeKind`: Defines the object type:
  - `Path`: Geometric vector paths with `PathData` and `FillRule` (`crates/doc/src/node.rs:149-159`).
  - `Compound`: Compound paths sharing fill rules (`crates/doc/src/node.rs:160-166`).
  - `Group` / `Layer`: Container nodes that hold child node vectors.
  - `Text`: Rich text objects containing `TextRun` and formatting styles (`crates/doc/src/lib.rs:79-82`).
  - `Image`: Raster image bindings (`crates/doc/src/lib.rs:67`).
  - `Blend`, `Envelope`, `Repeat`, `Mesh`: Advanced procedural live objects.

### Live Shapes and Scaling
Live shapes (`LiveShape`) such as rectangles, ellipses, and polygons maintain parametric properties (e.g., corner radii) and regenerate paths dynamically until converted to plain paths (`crates/doc/src/node.rs:72-102`). Transform scaling behavior is governed by the `Scaling` struct, which controls whether stroke weights, live corner radii, and effect distances scale with affine matrix transformations (`crates/doc/src/node.rs:168-178`).

Sources: `crates/doc/src/node.rs:14-178`, `crates/doc/src/lib.rs:79-82`

---

## Artboards and Layers

Documents contain one or more `Artboard` records defining export boundaries and viewports. Layers are structural containers at the root level of the document tree, identified by `NodeKind::Layer`.

### Layer Properties
- **Visibility and Locking**: Controlled via boolean flags on `Node` (`crates/doc/src/hit.rs:63`).
- **Template Layers**: Marked with `template: true`, causing renderers to dim or omit them during exports (`crates/render/src/lib.rs:79,88`).
- **Layer Colors**: Each layer is assigned a highlight color selected from `LAYER_COLORS` (a preset array of 27 distinct RGB definitions) or a custom RGB value for UI selection outlines (`crates/doc/src/node.rs:26-61`).

Sources: `crates/doc/src/node.rs:26-70`, `crates/doc/src/hit.rs:60-81`, `crates/render/src/lib.rs:79-88`

---

## Appearance Stack

The appearance model (`Appearance`) allows objects to maintain an ordered stack of multiple fill layers (`FillLayer`) and stroke layers (`StrokeLayer`), each possessing individual blend modes, opacities, and localized live effects.

### Fills, Strokes, and Attributes
- **Stroke Alignment**: Strokes can be aligned to `Center`, `Inside`, or `Outside` of the path contour (`crates/doc/src/appearance.rs:24-29`).
- **Dashes and Arrowheads**: `Dash` specifies repeating dash patterns with offset and corner alignment rules (`crates/doc/src/appearance.rs:31-54`). `Arrowhead` catalogs terminal markers (`crates/doc/src/appearance.rs:57-101`) positioned via `ArrowAlign` (`crates/doc/src/appearance.rs:197-204`).
- **Variable-Width Profiles**: `WidthProfile` dynamically adjusts stroke thickness along normalized path parameters (`crates/doc/src/appearance.rs:207`).

Item targeting and manipulation commands (`appearance.addFill`, `appearance.addStroke`, `appearance.setItem`) interact with specific indices within the appearance stack (`crates/engine/src/cmd/appearance.rs:32-130`).

Sources: `crates/doc/src/appearance.rs:1-207`, `crates/engine/src/cmd/appearance.rs:32-130`

---

## Hit Testing

Hit testing resolves screen or document space coordinates (`Point`) to the topmost selectable or editable `Hit` object by traversing the layer and node trees in reverse paint order.

```mermaid
graph TD
    sub2["hit_test function"]
    sub2 -->|Iterate layers reverse| LayerCheck["Check Layer Visibility & Lock"]
    LayerCheck -->|Valid| HitChildren["hit_children recursion"]
    HitChildren -->|Traverse children reverse| BoundsCheck["c.reach_bounds() check"]
    BoundsCheck -->|Inside bounds| LeafHit["hit_leaf / hit_stroke"]
    LeafHit -->|Match found| ReturnHit["Return Some(Hit)"]
    
    style sub2 fill:none,stroke:none
    style LayerCheck fill:none,stroke:none
    style HitChildren fill:none,stroke:none
    style BoundsCheck fill:none,stroke:none
    style LeafHit fill:none,stroke:none
    style ReturnHit fill:none,stroke:none
```
*Diagram 2: Hit Testing Data Flow and Culling Pipeline across document nodes.*

### Hit Testing Pipeline Functions
- `vectorcraft_doc::hit::hit_test`: Entry point that filters visible/unlocked layers and delegates child inspection (`crates/doc/src/hit.rs:60-81`).
- `hit_children`: Recursively inspects group members, clip boundaries, and isolated edit scopes (`crates/doc/src/hit.rs:98-135`).
- `hit_leaf` / `hit_stroke`: Evaluates vector path fill inclusions (`fill_contains`) and stroke distance bounds (`stroke_contains`) within tolerance (`opt.tol`) (`crates/doc/src/hit.rs:140-170`).

Sources: `crates/doc/src/hit.rs:1-171`, `crates/render/src/lib.rs:41-43`

---

# Page: Color, Swatches and Color Management

# Color, Swatches and Color Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/src/cms/icc.rs](crates/color/src/cms/icc.rs)
- [crates/color/src/cms/mod.rs](crates/color/src/cms/mod.rs)
- [crates/color/src/cms/tests.rs](crates/color/src/cms/tests.rs)
- [crates/color/src/harmony.rs](crates/color/src/harmony.rs)
- [crates/color/src/libraries.rs](crates/color/src/libraries.rs)
- [crates/color/src/recolor.rs](crates/color/src/recolor.rs)
- [crates/color/src/swatch.rs](crates/color/src/swatch.rs)
- [crates/doc/src/swatches.rs](crates/doc/src/swatches.rs)
- [crates/engine/src/cmd/colorcmds.rs](crates/engine/src/cmd/colorcmds.rs)
- [crates/engine/src/cmd/colormgmt.rs](crates/engine/src/cmd/colormgmt.rs)
- [crates/engine/src/cmd/recolor.rs](crates/engine/src/cmd/recolor.rs)
- [crates/engine/src/cmd/swatch.rs](crates/engine/src/cmd/swatch.rs)
- [crates/engine/src/cmd/swatchlib.rs](crates/engine/src/cmd/swatchlib.rs)
- [crates/engine/src/tests_colormgmt.rs](crates/engine/src/tests_colormgmt.rs)
- [crates/engine/src/tests_recolor.rs](crates/engine/src/tests_recolor.rs)
- [crates/engine/src/tests_swatchcmds.rs](crates/engine/src/tests_swatchcmds.rs)
- [crates/engine/src/tests_swatches.rs](crates/engine/src/tests_swatches.rs)
- [crates/engine/src/tests_swatchlib.rs](crates/engine/src/tests_swatchlib.rs)
- [crates/render/src/proof.rs](crates/render/src/proof.rs)
- [crates/ui-egui/src/dialogs/swatch_options.rs](crates/ui-egui/src/dialogs/swatch_options.rs)
- [crates/ui-egui/src/panels/color_guide.rs](crates/ui-egui/src/panels/color_guide.rs)
- [crates/ui-egui/src/panels/library_panel.rs](crates/ui-egui/src/panels/library_panel.rs)
- [crates/ui-egui/src/panels/swatches.rs](crates/ui-egui/src/panels/swatches.rs)
- [crates/ui-egui/src/tests_recolor.rs](crates/ui-egui/src/tests_recolor.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)

</details>



This leaf page details the implementation of the color subsystem (`vectorcraft-color`), the swatch and color group models (`vectorcraft-doc::swatches`), color harmonization and recoloring engines (`vectorcraft-color::harmony`, `vectorcraft-color::recolor`), and color management services (ICC profiles, CMS integration, gamut warnings, and soft proofing in `vectorcraft-render::proof`).

---

## 1. Color Representation and Spaces (`vectorcraft-color`)

The foundational color type is defined in the color crate, supporting multiple color models simultaneously (`Color::Rgb`, `Color::Cmyk`, `Color::Gray`, `Color::Lab`) [crates/engine/src/tests_colormgmt.rs:57-61](). Gradients and patterns are encapsulated alongside solid colors via the `Paint` enum [crates/ui-egui/src/widgets.rs:4]().

### Core Color Entities and Conversions
Colors are normalized internally or mapped through the Color Management System (`vectorcraft_color::cms`) when converting between color modes (e.g., RGB to CMYK) [crates/engine/src/tests_colormgmt.rs:50-66]().

```mermaid
graph TD
    subcode["Color Subsystem Code Entities"]
    ColorEnum["vectorcraft_color::Color"] --> RgbVar["Color::Rgb {r, g, b}"]
    ColorEnum --> CmykVar["Color::Cmyk {c, m, y, k}"]
    ColorEnum --> GrayVar["Color::Gray {k}"]
    ColorEnum --> LabVar["Color::Lab {l, a, b}"]
    
    PaintEnum["vectorcraft_color::Paint"] --> SolidPaint["Paint::Solid {color, swatch, tint}"]
    PaintEnum --> GradientPaint["Paint::Gradient(Gradient)"]
    PaintEnum --> PatternPaint["Paint::Pattern {pattern, ..}"]

    CMSModule["vectorcraft_color::cms"] --> ActiveSettings["cms::active_settings()"]
    CMSModule --> ColorConv["cms::convert(&Color, Model, Intent)"]
```
*Sources: `crates/ui-egui/src/widgets.rs:4-4`, `crates/color/src/cms/mod.rs`, `crates/engine/src/tests_colormgmt.rs:50-66`*

---

## 2. Swatch Models, Spots, Globals, and Tints

Swatches provide reusable paint definitions stored at the document level (`Document::swatches` and `Document::swatch_groups`) [crates/doc/src/swatches.rs:18-24]().

### Swatch Types and State
Swatches can be:
- **Global Solid Swatches**: Linked to art objects via `Paint::Solid.swatch` and `tint` [crates/doc/src/swatches.rs:4-8]().
- **Spot Colors**: Marked with `Swatch::spot = true`, printing on a distinct separation plate [crates/engine/src/tests_swatches.rs:51-66](). Spot colors are always global [crates/engine/src/cmd/swatch.rs:20].
- **Tint Swatches**: Swatches whose paint links to a base global or spot swatch at a specific percentage (e.g., `"Brand 40%"`) [crates/engine/src/cmd/swatch.rs:20, crates/doc/src/swatches.rs:5-8]().
- **Special Swatches**: `[None]` and `[Registration]`. The `[Registration]` swatch prints on every ink plate and cannot be edited or deleted [crates/engine/src/cmd/swatch.rs:58].

### Swatch Link Updates
When a global swatch is modified via `swatch.edit`, linked paints across all nodes, symbols, and pattern tiles are synchronously updated using `Document::map_solid_paints` [crates/engine/src/cmd/swatch.rs:45-52, crates/doc/src/swatches.rs:116-133]().

```mermaid
graph TD
    subcode["Swatch and Document Code Mapping"]
    Doc["vectorcraft_doc::Document"] --> SwatchesList["Document::swatches (Vec<Swatch>)"]
    Doc --> SwatchGroups["Document::swatch_groups (Vec<SwatchGroup>)"]
    
    SwatchStruct["vectorcraft_color::Swatch"] --> SwatchFields["{name, paint, global, spot}"]
    
    CommandEngine["vectorcraft_engine::cmd::swatch"] --> EditCmd["swatch.edit"]
    CommandEngine --> NewCmd["swatch.new"]
    
    EditCmd --> MapPaints["Document::map_solid_paints()"]
    MapPaints --> NodeUpdate["Rewrites Appearance Items & Gradients"]
```
*Sources: `crates/doc/src/swatches.rs:18-133`, `crates/engine/src/cmd/swatch.rs:13-52`*

---

## 3. Color Harmonies, Libraries, and Recolor

### Color Guides & Harmonies
The `vectorcraft-color::harmony` module generates rule-based palettes via `Guide::new(base, rule, opts)` [crates/ui-egui/src/panels/color_guide.rs:65](). Supported rules include complementary, analogous, monochromatic, and tetradic variations [crates/engine/src/cmd/colorcmds.rs:112-120]. Palettes can be filtered and snapped to specific swatch libraries using `Guide::limited(&palette)` [crates/ui-egui/src/panels/color_guide.rs:75-78].

### Swatch Libraries
External and built-in libraries are managed by `vectorcraft_color::libraries` and `vectorcraft_engine::cmd::swatchlib::Libraries` [crates/engine/src/cmd/swatchlib.rs:82-88]. Libraries support formats such as `.vcswatches` (JSON) and `.gpl` (GIMP palette) [crates/engine/src/cmd/swatchlib.rs:63, 117].

### Recolor Artwork
The recoloring system (`vectorcraft-color::recolor`, exposed via `recolor.*` and `edit.colors.*`) clusters selection colors using $k$-means clustering in Lab space weighted by frequency [crates/engine/src/cmd/recolor.rs:1-45]. 

```mermaid
graph TD
    subcode["Recolor & Harmony Code Entities"]
    Selection["Document.selection.objects"] --> UsedColors["recolor::used_colors()"]
    UsedColors --> Cluster["recolor::cluster() (Lab k-means)"]
    Cluster --> RowMapping["recolor::RowMap"]
    
    RowMapping --> RecolorApply["recolor.apply command"]
    RecolorApply --> ColorVisitor["recolor::ColorVisitor"]
    ColorVisitor --> NodeRecolor["recolor_node() on Paths, Text, Meshes"]
```
*Sources: `crates/engine/src/cmd/recolor.rs:58-109`, `crates/engine/src/cmd/colorcmds.rs:1-17`*

---

## 4. Color Management (CMS) and Soft Proofing

### ICC Profiles and Color Settings
Process-wide color settings (`ColorSettings`) manage working profiles for RGB and CMYK, rendering intents (`Intent`), and black point compensation (`bpc`) [crates/engine/src/cmd/colormgmt.rs:13-34]. Documents may also embed specific profile tags via `Document::color_profiles` [crates/engine/src/cmd/colormgmt.rs:5-8].

### Gamut Checks and Soft Proofing
Gamut checking evaluates whether document or selection colors fall outside the printable range of the active CMYK profile using `color.gamutCheck` [crates/engine/src/cmd/colormgmt.rs:72-78, crates/engine/src/tests_colormgmt.rs:118-131]. Soft proofing (`vectorcraft_render::proof`) simulates paper color, ink restrictions, or color blindness profiles (e.g., protanopia, deuteranopia) during rasterization [crates/engine/src/cmd/colormgmt.rs:81-88].

```mermaid
graph TD
    subcode["CMS and Soft Proofing Code Architecture"]
    CMSModule["vectorcraft_color::cms"] --> ColorSettings["cms::ColorSettings"]
    ColorSettings --> ActiveSettings["cms::active_settings()"]
    
    ProofModule["vectorcraft_render::proof"] --> ProofSetup["proof::ProofSetup"]
    ProofModule --> ProofView["proof::view (Process-wide state)"]
    
    Renderer["vectorcraft_render::Renderer"] --> RenderOpts["RenderOptions"]
    RenderOpts --> ApplyProof["Applies ProofTarget & Gamut Warnings"]
```
*Sources: `crates/color/src/cms/mod.rs`, `crates/render/src/proof.rs`, `crates/engine/src/cmd/colormgmt.rs:1-128`*

---

# Page: Path Operations & Geometry Utilities

# Path Operations & Geometry Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/perspective.rs](crates/doc/src/perspective.rs)
- [crates/effects/src/distort.rs](crates/effects/src/distort.rs)
- [crates/effects/src/stylize.rs](crates/effects/src/stylize.rs)
- [crates/engine/src/cmd/buildcmds.rs](crates/engine/src/cmd/buildcmds.rs)
- [crates/engine/src/cmd/path.rs](crates/engine/src/cmd/path.rs)
- [crates/engine/src/tests_build.rs](crates/engine/src/tests_build.rs)
- [crates/geom/src/path.rs](crates/geom/src/path.rs)
- [crates/geom/src/projective.rs](crates/geom/src/projective.rs)
- [crates/pathops/README.md](crates/pathops/README.md)
- [crates/pathops/src/boolean.rs](crates/pathops/src/boolean.rs)
- [crates/pathops/src/lib.rs](crates/pathops/src/lib.rs)
- [crates/pathops/src/offset.rs](crates/pathops/src/offset.rs)
- [crates/pathops/src/pathfinder.rs](crates/pathops/src/pathfinder.rs)
- [crates/pathops/src/planar.rs](crates/pathops/src/planar.rs)
- [crates/pathops/tests/common/mod.rs](crates/pathops/tests/common/mod.rs)
- [crates/pathops/tests/prop_pathops.rs](crates/pathops/tests/prop_pathops.rs)
- [crates/pathops/tests/props.rs](crates/pathops/tests/props.rs)
- [crates/pathops/tests/regressions.rs](crates/pathops/tests/regressions.rs)
- [crates/testkit/src/raster.rs](crates/testkit/src/raster.rs)
- [crates/testkit/src/strategies.rs](crates/testkit/src/strategies.rs)
- [crates/tools/src/builder.rs](crates/tools/src/builder.rs)
- [crates/trace/src/quantize.rs](crates/trace/src/quantize.rs)

</details>



### Purpose and Scope

This page documents the geometric foundation and path manipulation engine of VectorCraft, spanning two primary workspaces: `vectorcraft-pathops` (crates/pathops/) and `vectorcraft-geom` (crates/geom/). These crates supply curve-preserving boolean operations (Pathfinder), shape builder topologies, live paint planar graphs, offset paths, outline stroke generation, geometric primitives, editable Bézier path models (`PathData`, `SubPath`, `Anchor`), and 3×3 projective homographies for the perspective grid subsystem.

---

## 1. Curve-Preserving Boolean Operations & Pathfinder

The `vectorcraft-pathops` crate implements boolean operations and Pathfinder routines using the robust sweep-line topology engine (`linesweeper`) [crates/pathops/src/boolean.rs:1-6](). Unlike flattening boolean engines, it operates directly on cubic Bézier curves, refitting split curve segments post-intersection to preserve anchor counts and smoothness.

### Boolean Operators
Binary boolean operations are expressed via the `BoolOp` enum [crates/pathops/src/boolean.rs:22-32]():
* `BoolOp::Union` ($A \cup B$) [crates/pathops/src/boolean.rs:24]()
* `BoolOp::Intersect` ($A \cap B$) [crates/pathops/src/boolean.rs:27]()
* `BoolOp::Difference` ($A - B$) [crates/pathops/src/boolean.rs:28]()
* `BoolOp::Xor` ($A \oplus B$) [crates/pathops/src/boolean.rs:31]()

The evaluation function `BoolOp::apply` evaluates inside/outside flags [crates/pathops/src/boolean.rs:36-43](), while `fill_bezpath` closes open subpaths implicitly [crates/pathops/src/boolean.rs:105-120]() consistent with vector illustration standards. A default curve-refit precision (`DEFAULT_PRECISION`) of `0.01` document points is used to control re-joining tolerances [crates/pathops/src/boolean.rs:17-19]().

### Pathfinder Panel Operations
Ten Pathfinder operations are defined under `PathfinderOp` in `crates/pathops/src/pathfinder.rs:27-51` [crates/pathops/src/pathfinder.rs:27-51]():
* **Shape Modes**: `Unite`, `MinusFront`, `Intersect`, `Exclude`, `MinusBack` [crates/pathops/src/pathfinder.rs:31-50]()
* **Pathfinder Filters**: `Divide`, `Trim`, `Merge`, `Crop`, `Outline` [crates/pathops/src/pathfinder.rs:38-48]()

Each shape object retains a `key` (`u64`) corresponding to its paint attributes, ensuring output shapes inherit styling properties from the correct source shapes [crates/pathops/src/pathfinder.rs:13-19]().

```mermaid
graph TD
    InputShapes["Vec<Shape>"] --> Arr[Arrangement::new]
    Arr --> Tidy["Tidy::free(DEFAULT_PRECISION)"]
    Tidy --> OpEval{PathfinderOp}
    OpEval -->|Unite| Un[unite_all]
    OpEval -->|Divide| Div[regions_of]
    OpEval -->|Trim| Tr[contours by topmost mask]
    OpEval -->|Intersect| Int[contours matching all masks]
    Un --> OutShape["Vec<Shape>"]
    Div --> OutShape
    Tr --> OutShape
    Int --> OutShape
```
*Sources: [crates/pathops/src/boolean.rs:16-44](), [crates/pathops/src/pathfinder.rs:27-146]()*

---

## 2. Offset Paths and Outline Stroke

Stroke expansion and offset path generation are implemented in `crates/pathops/src/offset.rs` [crates/pathops/src/offset.rs:1-12]() by leveraging Kurbo's stroker [crates/pathops/src/offset.rs:15-18]() combined with winding number arrangements to clean up self-intersections.

* `outline_stroke(...)`: Converts an object's stroke into a filled compound path with self-intersections removed [crates/pathops/src/offset.rs:45-50]().
* `offset_path(path, delta, join, miter_limit)`: Expands ($\delta > 0$) or insets ($\delta < 0$) closed and open paths [crates/pathops/src/offset.rs:76-110](). Spurious inner or outer contours generated by inner-offset loop inversions are filtered out using internal deep-point distance checks (`deep_point`) [crates/pathops/src/offset.rs:97-109]().

*Sources: [crates/pathops/src/offset.rs:15-110]*

---

## 3. Planar Arrangements, Shape Builder & Live Paint

Shape Builder and Live Paint features utilize planar graph face extraction over overlapping shape collections (`vectorcraft-pathops::planar`, `vectorcraft-tools::builder`) [crates/tools/src/builder.rs:1-11]().

### Live Paint Group Structure
Live Paint groups require no custom node structures; they are standard groups identified by a name starting with `Live Paint` (`LIVE_PAINT_PREFIX`) [crates/tools/src/builder.rs:6-11]() [crates/engine/src/cmd/buildcmds.rs:4-7](). 
1. **Sources Group**: A hidden child group named `Live Paint Sources` containing the original geometry [crates/tools/src/builder.rs:6-8]() [crates/engine/src/cmd/buildcmds.rs:6]().
2. **Faces**: Closed fill-only paths named `Face` [crates/tools/src/builder.rs:9]() [crates/engine/src/cmd/buildcmds.rs:6]().
3. **Edges**: Open stroke-only paths named `Edge` [crates/tools/src/builder.rs:9-10]() [crates/engine/src/cmd/buildcmds.rs:6-7]().

```mermaid
graph TD
    LPGroup["NodeKind::Group (Live Paint Group)"] --> Sources["Node: Live Paint Sources (Hidden)"]
    LPGroup --> Face1["Node: Face (Fill)"]
    LPGroup --> Face2["Node: Face (Fill)"]
    LPGroup --> Edge1["Node: Edge (Stroke)"]
    Sources --> OrigPath1["Original Path A"]
    Sources --> OrigPath2["Original Path B"]
```
*Sources: [crates/tools/src/builder.rs:6-11](), [crates/engine/src/cmd/buildcmds.rs:4-7]*

---

## 4. Geometric Primitives and Editable Path Model

The `vectorcraft-geom` crate provides core shapes, hit testing, and the anchor-based editable path representation [crates/geom/src/path.rs:1-3]().

### PathData, SubPath, and Anchor
Paths are modeled as collections of subpaths containing anchor points [crates/geom/src/path.rs:1-3]().
* `Anchor`: Contains anchor position `p`, incoming handle `h_in`, outgoing handle `h_out`, and an `AnchorKind` (`Corner` or `Smooth`) [crates/geom/src/path.rs:18-39](). Handles equal to `p` indicate no active handle [crates/geom/src/path.rs:27-28]().
* `FillRule`: Supports `NonZero` (default for compound illustrations) and `EvenOdd` [crates/geom/src/path.rs:8-15]().

```mermaid
classDiagram
    class PathData {
        +Vec[SubPath] subpaths
        +bounds() Option[Rect]
        +to_bezpath() BezPath
    }
    class SubPath {
        +Vec[Anchor] anchors
        +bool closed
    }
    class Anchor {
        +Point p
        +Point h_in
        +Point h_out
        +AnchorKind kind
        +set_handle(out, pos, independent)
        +reversed() Anchor
    }
    class AnchorKind {
        <<enumeration>>
        Corner
        Smooth
    }
    PathData --> SubPath : contains
    SubPath --> Anchor : contains
    Anchor --> AnchorKind : kind
```
*Sources: [crates/geom/src/path.rs:8-39]()*

---

## 5. Projective Transforms and Perspective Grid

To support perspective drawing, `vectorcraft-geom::projective` provides 3×3 homographies (`Homography`), while `vectorcraft-doc::perspective` manages object attachments [crates/geom/src/projective.rs:1-11]() [crates/doc/src/perspective.rs:1-5]().

### Homography Matrix and Attachments
* `Homography`: Represents a 3×3 row-major projective transformation matrix acting on homogeneous coordinates $(x, y, 1)$ [crates/geom/src/projective.rs:9-11](). Supports application with horizon clipping check (`w > 0`), inversion, composition (`then_after`), and affine derivative approximation (`affine_at`) [crates/geom/src/projective.rs:44-115]().
* `PerspectiveAttachment`: Stored on document nodes to place objects onto perspective planes (`left`, `right`, `ground`) with specified depth and projection matrices [crates/doc/src/perspective.rs:12-32](). Type and symbol instances utilize homography projection to render flat art in correct perspective [crates/doc/src/perspective.rs:23-27]().

```mermaid
graph LR
    DocNode["Node (Text / SymbolInstance)"] --> Attach["PerspectiveAttachment"]
    Attach --> Hom["Homography (3x3 Matrix)"]
    Hom --> Proj["Projected Bounding Box / Render Output"]
```
*Sources: [crates/geom/src/projective.rs:9-53](), [crates/doc/src/perspective.rs:12-59]()*

---

# Page: Text and Typography

# Text and Typography

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/text.rs](crates/doc/src/text.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/fonts.rs](crates/engine/src/cmd/fonts.rs)
- [crates/engine/src/cmd/textedit.rs](crates/engine/src/cmd/textedit.rs)
- [crates/engine/src/cmd/textwrap.rs](crates/engine/src/cmd/textwrap.rs)
- [crates/engine/src/cmd/typecmd.rs](crates/engine/src/cmd/typecmd.rs)
- [crates/engine/src/tests_fontlist.rs](crates/engine/src/tests_fontlist.rs)
- [crates/engine/src/tests_textedit.rs](crates/engine/src/tests_textedit.rs)
- [crates/pdf/src/import_text.rs](crates/pdf/src/import_text.rs)
- [crates/pdf/src/tests_import_fidelity.rs](crates/pdf/src/tests_import_fidelity.rs)
- [crates/text/src/features.rs](crates/text/src/features.rs)
- [crates/text/src/fontdb.rs](crates/text/src/fontdb.rs)
- [crates/text/src/layout.rs](crates/text/src/layout.rs)
- [crates/text/src/lib.rs](crates/text/src/lib.rs)
- [crates/text/src/shape.rs](crates/text/src/shape.rs)
- [crates/text/src/tests_sysfonts.rs](crates/text/src/tests_sysfonts.rs)
- [crates/text/src/tests_vertical.rs](crates/text/src/tests_vertical.rs)
- [crates/tools/src/text.rs](crates/tools/src/text.rs)
- [crates/tools/src/text_tests.rs](crates/tools/src/text_tests.rs)
- [crates/ui-egui/src/tests_fonts.rs](crates/ui-egui/src/tests_fonts.rs)
- [crates/ui-egui/src/ui_fonts.rs](crates/ui-egui/src/ui_fonts.rs)

</details>



This page documents the text and typography architecture of VectorCraft, spanning the `crates/text` rendering and composition engine [crates/text/src/lib.rs:1-28](), the document text model in `crates/doc` [crates/doc/src/text.rs:1-1](), and the editing command pipeline and tools in `vectorcraft-engine` and `crates/tools` [crates/tools/src/text.rs:1-18]().

---

## 1. Font Database, Discovery, and Resolution

The font subsystem is managed process-wide by `FontDb`, which catalogs bundled OpenType/TrueType fonts (OFL-licensed Source Sans 3, Inter, JetBrainsMono, Source Serif 4) and scans system font directories [crates/text/src/fontdb.rs:1-29,162-171]().

### Core Structs and Types
- `FontDb`: Process-wide store holding `FontFace` instances, PostScript name maps, aliases, and outline caches [crates/text/src/fontdb.rs:162-172]().
- `FontFace`: Represents a single loaded font face, exposing metrics (upem, ascent, descent, cap height, x-height), character maps, advance widths, and embedding permission flags (`fs_type`) [crates/text/src/fontdb.rs:37-144]().
- `FALLBACK_FAMILY`: Defined as `"Source Sans 3"`, acting as the default stand-in for missing font families [crates/text/src/fontdb.rs:16-17]().

```mermaid
graph TD
  A["FontDb::global()"] --> B["FontFace"]
  B --> C["skrifa::FontRef"]
  B --> D["harfrust::FontRef"]
  B --> E["Outline Cache / BezPath"]
  
  subgraph "Font Sources"
    F["Bundled OFL Fonts (assets/fonts/)"] --> A
    G["System Font Directories"] --> A
  end

  Sources: crates/text/src/fontdb.rs:1-172, crates/text/src/lib.rs:1-28
```

Sources: [crates/text/src/fontdb.rs:1-172](), [crates/text/src/lib.rs:1-28]()

---

## 2. Text Shaping and OpenType Features

Shaping translates sequences of Unicode code points into positioned glyphs (`SGlyph`) via HarfBuzz integration (`harfrust`) and `skrifa` metrics [crates/text/src/layout.rs:36-50]().

### OpenType and Vertical Typography
- `OtFeatures`: Controls standard and custom OpenType tags (e.g., `"dlig"`, `"-liga"`, vertical writing flags) [crates/doc/src/text.rs:57-60](), [crates/text/src/lib.rs:57]().
- Vertical text handling applies `tate_chu_yoko` (horizontal-in-vertical text blocks) and column/baseline adjustments where glyphs stand upright or rotate relative to the vertical line grid [crates/text/src/layout.rs:39-50]().

Sources: [crates/text/src/layout.rs:1-100](), [crates/doc/src/text.rs:57-60]()

---

## 3. Layout and Line Breaking

Layout engine routines (`layout` and `layout_with`) process `TextObject` structures into physical text-space glyph outlines, lines, and hit-testing structures [crates/text/src/layout.rs:102-156]().

### Layout Structures
- `TextLayout`: Holds positioned glyphs, line metadata (`LineInfo`), bounding rectangles (`bounds`), overflow indicators, and layout frame geometries (`frames`) [crates/text/src/lib.rs:127-145]().
- `PositionedGlyph`: Maps a source string range and run index to a transformed outline (`BezPath`), origin, advance width, baseline angle, and affine transformation matrix (`xf`) [crates/text/src/lib.rs:75-101]().
- `LineInfo`: Tracks line baseline offsets, left/right horizontal extents (`x0`, `x1`), ascents, descents, and character byte ranges [crates/text/src/lib.rs:103-125]().

```mermaid
graph TD
  A["TextObject (Model)"] --> B["vectorcraft_text::layout()"]
  B --> C["TextLayout"]
  C --> D["PositionedGlyph"]
  C --> E["LineInfo"]
  C --> F["BezPath Outlines"]
  
  subgraph Natural Language Space
    U["User Document / Text Model"]
  end
  
  U --> A

  Sources: crates/text/src/lib.rs:75-145, crates/text/src/layout.rs:102-156
```

Sources: [crates/text/src/lib.rs:75-145](), [crates/text/src/layout.rs:102-156]()

---

## 4. Document Text Model and Attributes

The pure-data document model for text is defined in `crates/doc/src/text.rs`, separating stylistic representation from geometry and shaping [crates/doc/src/text.rs:1-1]().

### Key Model Components
- `CharStyle`: Represents character attributes handled by the Character panel (font family, style, size, leading, tracking, kerning, baseline shift, horizontal/vertical scale, fill/stroke paint, overprint settings, and OpenType feature overrides) [crates/doc/src/text.rs:21-86]().
- `CharPosition`: Handles superscript and subscript sizing and baseline shifts derived from document script metrics [crates/doc/src/text.rs:109-135]().
- `Justify`: Enumerates paragraph alignment configurations (Left, Center, Right, JustifyLeft, JustifyCenter, JustifyRight, JustifyAll) [crates/doc/src/text.rs:10-19]().

Sources: [crates/doc/src/text.rs:1-194]()

---

## 5. Engine Commands and Interactive Tools

Editing operations and interactive tool behaviors are split between engine command handlers (`vectorcraft-engine`) and client-side tool event state machines (`crates/tools`) [crates/engine/src/cmd/typecmd.rs:1-83](), [crates/tools/src/text.rs:1-78]().

### Command Registry Integration
- `type.createOutlines`: Converts selected text objects into compound path groups [crates/engine/src/cmd/typecmd.rs:29-36]().
- `text.setText`, `text.setStyle`: Panel and script setters for text content and rich character spans [crates/engine/src/cmd/typecmd.rs:38-81]().
- `text.fonts`, `text.replaceFont`: Find Font dialog support and font substitution tracking [crates/engine/src/cmd/fonts.rs:15-60]().

### TypeTool State Machine
- `TypeTool`: Manages text editing state, caret/selection anchors, local typing sessions (`Typing`), and Input Method Editor (IME) pre-edits (`Preedit`) [crates/tools/src/text.rs:55-78]().
- Coalesces sequential typing actions into single undo steps (`Action::Begin("Typing")` and `Action::Commit`) [crates/tools/src/text.rs:132-136,166-170]().

```mermaid
graph TD
  A["PointerEvent / ToolKey"] --> B["TypeTool"]
  B --> C["TypeTool::text_input() / Key()"]
  C --> D["Action::Begin('Typing')"]
  C --> E["Action::Preview('text.editRange')"]
  E --> F["Session Snapshot"]
  B --> G["TypeTool::commit()"]
  G --> H["Action::Commit (Undo History)"]

  subgraph Code Entity Space
    B
    C
    D
    E
    G
  end

  Sources: crates/tools/src/text.rs:1-170, crates/engine/src/tests_textedit.rs:100-120
```

Sources: [crates/tools/src/text.rs:1-170](), [crates/engine/src/cmd/typecmd.rs:1-83](), [crates/engine/src/tests_textedit.rs:100-120]()

---

# Page: Live Effects, Distortion and Stroke Geometry

# Live Effects, Distortion and Stroke Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/brush/src/colorize.rs](crates/brush/src/colorize.rs)
- [crates/brush/src/lib.rs](crates/brush/src/lib.rs)
- [crates/doc/src/blend.rs](crates/doc/src/blend.rs)
- [crates/doc/src/live.rs](crates/doc/src/live.rs)
- [crates/effects/src/bake.rs](crates/effects/src/bake.rs)
- [crates/effects/src/group.rs](crates/effects/src/group.rs)
- [crates/effects/src/lib.rs](crates/effects/src/lib.rs)
- [crates/effects/src/reshape.rs](crates/effects/src/reshape.rs)
- [crates/effects/src/stroke.rs](crates/effects/src/stroke.rs)
- [crates/effects/src/stroke/arrow.rs](crates/effects/src/stroke/arrow.rs)
- [crates/effects/src/stroke/dash.rs](crates/effects/src/stroke/dash.rs)
- [crates/effects/src/stroke/tests.rs](crates/effects/src/stroke/tests.rs)
- [crates/effects/src/stroke/tests_fit.rs](crates/effects/src/stroke/tests_fit.rs)
- [crates/effects/src/stroke/width.rs](crates/effects/src/stroke/width.rs)
- [crates/engine/src/cmd/effectcmd.rs](crates/engine/src/cmd/effectcmd.rs)
- [crates/engine/src/cmd/expand.rs](crates/engine/src/cmd/expand.rs)
- [crates/engine/src/cmd/live.rs](crates/engine/src/cmd/live.rs)
- [crates/engine/src/cmd/rasterfx.rs](crates/engine/src/cmd/rasterfx.rs)
- [crates/engine/src/cmd/stroke.rs](crates/engine/src/cmd/stroke.rs)
- [crates/engine/src/tests_blendfidelity.rs](crates/engine/src/tests_blendfidelity.rs)
- [crates/engine/src/tests_dashalign.rs](crates/engine/src/tests_dashalign.rs)
- [crates/engine/src/tests_envelope.rs](crates/engine/src/tests_envelope.rs)
- [crates/engine/src/tests_envelope_edit.rs](crates/engine/src/tests_envelope_edit.rs)
- [crates/engine/src/tests_outlinestroke.rs](crates/engine/src/tests_outlinestroke.rs)
- [crates/engine/src/tests_strokegeom.rs](crates/engine/src/tests_strokegeom.rs)
- [crates/pdf/src/tests_dashalign.rs](crates/pdf/src/tests_dashalign.rs)
- [crates/pdf/src/tests_stroke.rs](crates/pdf/src/tests_stroke.rs)
- [crates/render/src/brush_fx.rs](crates/render/src/brush_fx.rs)
- [crates/render/src/fx.rs](crates/render/src/fx.rs)
- [crates/render/src/live.rs](crates/render/src/live.rs)
- [crates/render/src/pattern.rs](crates/render/src/pattern.rs)
- [crates/render/tests/dash_align.rs](crates/render/tests/dash_align.rs)
- [crates/render/tests/stroke_geometry.rs](crates/render/tests/stroke_geometry.rs)
- [crates/svg/tests/dash_align.rs](crates/svg/tests/dash_align.rs)
- [crates/tools/src/meshedit.rs](crates/tools/src/meshedit.rs)
- [crates/ui-egui/src/dialogs/envelope.rs](crates/ui-egui/src/dialogs/envelope.rs)
- [crates/ui-egui/src/panels/stroke.rs](crates/ui-egui/src/panels/stroke.rs)

</details>



This page details the implementation of live effects, geometric distortions, live blends, envelopes, and advanced stroke geometry in VectorCraft. These capabilities are primarily housed in the `vectorcraft-effects` (`crates/effects/`), `vectorcraft-doc` (`crates/doc/src/live.rs`), and `vectorcraft-engine` (`crates/engine/src/cmd/`) crates, bridging pure-data geometric models with high-fidelity rendering and export pipelines.

---

## 1. Effect Catalog and Appearance Integration

Live effects are stored within an object's appearance stack as `Effect` records containing an identifier, a parameter map, and a visibility flag `[crates/effects/src/lib.rs:1-3]()`. The `vectorcraft-effects` crate exposes an effect catalog via `EffectInfo` structures that define menu hierarchies, dialog defaults, and parameter classification (such as distance parameters scaled by "Scale Strokes & Effects") `[crates/effects/src/lib.rs:68-85]()`.

Effects are categorized into:
- **Geometry Effects**: Modify underlying vector paths prior to rendering or export (e.g., `distort.roughen`, `path.offsetPath`, `stylize.roundCorners`, `warp.arc`) `[crates/effects/src/lib.rs:6-10]()`.
- **Raster Effects**: Described by `RasterFx` and rendered via `vello_cpu` filter layers (e.g., `stylize.dropShadow`, `blur.gaussian`, `stylize.feather`) `[crates/effects/src/lib.rs:8-14]()`.
- **Color Adjustments**: Modify object fill/stroke color mappings dynamically (`[crates/effects/src/lib.rs:24-27]()`, `[crates/effects/src/adjust.rs]`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    DocNode["vectorcraft_doc::Node"] --> AppStack["vectorcraft_doc::Appearance"]
    AppStack --> EffectList["Vec<vectorcraft_doc::Effect>"]
    EffectList --> CatalogMatch["vectorcraft_effects::effect_catalog"]
    CatalogMatch --> GeoEval["vectorcraft_effects::apply_geometry"]
    CatalogMatch --> RastEval["vectorcraft_render::fx::raster_effects"]
    end
```
*Sources: `crates/effects/src/lib.rs:1-30](), [crates/render/src/fx.rs:1-25]()`*

---

## 2. Geometry Baking and Reshaping

Because vector formats (like SVG and PDF) and system clipboards do not natively support Illustrator-style live effects or object-level adjustments, VectorCraft utilizes a baking subsystem (`[crates/effects/src/bake.rs]()`). 

When exporting or expanding appearance:
1. `needs_bake(n: &Node)` determines whether a node requires geometric expansion or color mapping `[crates/effects/src/bake.rs:41-50]().
2. `bake_node(d: &mut Document, n: &Node)` evaluates color adjustments, crop marks, and container appearances (`evaluate_container`) `[crates/effects/src/bake.rs:81-123]()`.
3. Non-path leaf objects (type, images, symbol instances) are converted to outline paths via `reshape` (`[crates/effects/src/reshape.rs]`, `[crates/effects/src/bake.rs:95-103]()`).

```mermaid
graph TD
    NodeEntry["bake_node(d, n)"] --> CheckBake["needs_bake(n)"]
    CheckBake -->|True| CheckType{Node Type}
    CheckType -->|Adjustment| ApplyAdj["adjust_in_document"]
    CheckType -->|CropMarks| ApplyMarks["crop_marks_art"]
    CheckType -->|Type/Symbol| DoReshape["reshape(n)"]
    CheckType -->|Container/Path| EvalCont["evaluate_container"]
    CheckType -->|Leaf Geometry| BakeLeaf["bake_leaf"]
    CheckBake -->|False| ReturnSelf["Return None (Unchanged)"]
```
*Sources: `crates/effects/src/bake.rs:41-123]()`*

---

## 3. Live Blends and Envelopes

Live objects such as blends, envelope distortions, and gradient meshes are stored as live nodes (`NodeKind::Blend`, `NodeKind::Envelope`, `NodeKind::Mesh`) in `vectorcraft-doc` and evaluated dynamically `[crates/doc/src/live.rs:1-16]()`.

### Blends
`BlendSpec` manages step spacing (`SmoothColor`, `Steps`, `Distance`), orientation (`AlignToPage`, `AlignToPath`), optional spline paths (`PathData`), and key object anchor indices (`starts`) `[crates/doc/src/live.rs:42-81]()`.

### Envelopes
`EnvelopeKind` supports three distortion modes (`[crates/doc/src/live.rs:102-129]()`):
1. **Warp**: One of 15 preset warp styles (`arc`, `bulge`, `flag`, `fish`, etc.) controlled by `bend`, `h`, `v`, and `horizontal` parameters.
2. **Mesh**: A `(rows+1) × (cols+1)` point grid with optional cubic Bézier handles (`handles`) mapped via Coons patch interpolation.
3. **TopObject**: Maps content bounding box coordinates onto a target path's outline.

`EnvelopeOptions` configures raster anti-aliasing, shape preservation (`PreserveShape::ClippingMask` or `Transparency`), and whether appearance attributes (strokes, gradients, patterns) are distorted prior to warping `[crates/doc/src/live.rs:159-173]()`.

```yaml
Sources:
  - crates/doc/src/live.rs:40-173
  - crates/render/src/live.rs:1-55
```

---

## 4. Advanced Stroke Geometry, Dashes and Profiles

The stroke geometry module (`crates/effects/src/stroke/`) provides a unified pipeline for the canvas renderer, exporters, and the `Outline Stroke` command (`[crates/effects/src/stroke.rs:1-13]()`).

```mermaid
graph TD
    subcode["Stroke Pipeline Code Entities"]
    StrokeInput["StrokeLayer & BezPath"] --> Pieces["vectorcraft_effects::stroke::stroke_pieces"]
    Pieces --> DashEval["vectorcraft_effects::stroke::dash"]
    DashEval -->|Zero-Length| DotGen["vectorcraft_effects::stroke::dot_outline"]
    DashEval -->|Non-Zero| PathDashes["kurbo::stroke"]
    Pieces --> WidthEval["vectorcraft_effects::stroke::width_outline"]
    DotGen --> Combine["Line Outline Combination"]
    PathDashes --> Combine
    WidthEval --> Combine
    Combine --> FinalShape["Filled BezPath Outline"]
    end
```
*Sources: `crates/effects/src/stroke.rs:1-122](), [crates/effects/src/stroke/dash.rs](), [crates/effects/src/stroke/width.rs]()`*

### Key Stroke Components
- **`stroke_pieces`**: Trims the centre line under arrowheads and returns start/end `Arrow` structures (`[crates/effects/src/stroke.rs:36-51]()`).
- **`dash` & `dot_outline`**: Computes exact or corner-fitted dash patterns. Zero-length dashes yield `Dot` elements that are transformed into round, projecting, or square caps via `dot_outline` (`[crates/effects/src/stroke/dash.rs]`, `[crates/effects/src/stroke.rs:100-112]()`).
- **`width_outline`**: Applies variable-width profiles (such as `lens`, `taperStart`, `wave`, or custom saved profiles) across path spans (`[crates/effects/src/stroke/width.rs]`).
- **`aligned_width`**: Manages inside/outside stroke alignment by doubling stroke weights on closed paths and clipping appropriately (`[crates/effects/src/stroke.rs:60-65]()`).

```yaml
Sources:
  - crates/effects/src/stroke.rs:1-122
  - crates/effects/src/stroke/tests.rs:1-115
```

---

## 5. Command Layer and Renderer Integration

Command handlers drive the engine state changes, invoking underlying evaluation routines:
- **Effects**: `crates/engine/src/cmd/effectcmd.rs` defines commands like `effect.apply`, `effect.remove`, `effect.setParams`, and `effect.expandAppearance` `[crates/engine/src/cmd/effectcmd.rs:19-84]()`.
- **Strokes**: `crates/engine/src/cmd/stroke.rs` handles `stroke.set`, `stroke.setAdvanced`, and variable width profile management (`stroke.widthProfile.add`, `stroke.widthProfile.list`) `[crates/engine/src/cmd/stroke.rs:14-70]()`.
- **Live Objects**: `crates/engine/src/cmd/live.rs` handles blend creation/options (`object.blend.*`) and envelope workflows (`object.envelope.*`) `[crates/engine/src/cmd/live.rs:23-146]()`.
- **Renderer Cache**: `vectorcraft-render` uses `LiveCache` to cache expanded live nodes and tessellated gradient mesh quads across frames (`[crates/render/src/live.rs:27-44]()`).

```yaml
Sources:
  - crates/engine/src/cmd/effectcmd.rs:1-118
  - crates/engine/src/cmd/stroke.rs:1-115
  - crates/render/src/live.rs:25-118
```

---

# Page: Engine and Command System

# Engine and Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/ui-egui/src/dialogs/mod.rs](crates/ui-egui/src/dialogs/mod.rs)
- [crates/ui-egui/src/io.rs](crates/ui-egui/src/io.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/mcp.md](docs/mcp.md)

</details>



The `vectorcraft-engine` crate serves as the core orchestration layer for VectorCraft [crates/engine/src/lib.rs:1-7](). It provides the centralized execution engine that drives user interfaces, command-line tools, Model Context Protocol (MCP) servers, and control protocol connections [crates/engine/src/lib.rs:3-6](). Every user-facing mutation or query flows through a unified session state (`Session`) and a global command registry [crates/engine/src/lib.rs:3-6]().

---

## 3.1. Session, History and Execution Pipeline

The execution pipeline governs document state management, transaction isolation, undo/redo history tracking, and panic recovery [crates/engine/src/lib.rs:46-48](). At the center of this pipeline is `DocState`, which tracks the active copy-on-write document tree (`Arc<Document>`), active selection, revisions, and active editing layers [crates/engine/src/lib.rs:91-141]().

Command execution is guarded by robust error handling and panic protection (`run_guarded`), ensuring that if an internal command bug triggers a panic, the document state automatically rolls back to its pre-execution snapshot [crates/engine/src/lib.rs:46-48](). Interactive drags and slider modifications utilize `Interaction` previews, allowing real-time canvas updates without committing permanent history entries until the gesture concludes.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["UserActionOrAgentCommand"] --> B["CommandDispatch"]
    end
    subgraph Code_Entity_Space ["Code Entity Space"]
        B --> C["Session::execute"]
        C --> D["run_guarded"]
        D --> E["DocState"]
        E --> F["History::undo"]
    end
    style Natural_Language_Space fill:none,stroke:none
    style Code_Entity_Space fill:none,stroke:none
```
> **Figure 3.1**: Command execution mapping from user actions through `Session::execute` and `run_guarded` into `DocState` updates.

For deep technical details on session management, transaction wrappers, journal recording, and the inspection API, see [Session, History and Execution Pipeline](#3.1).

Sources: `crates/engine/src/lib.rs:1-141]()`

---

## 3.2. Command Registry and Specs

VectorCraft implements a declarative command system where every action—from file operations to appearance modifications—is represented by a stable string ID (e.g., `object.group`, `shape.rectangle`) paired with JSON-formatted parameters [crates/engine/src/lib.rs:3-6](), [crates/engine/src/cmd/mod.rs:90-104]().

Each action is defined via `CommandSpec`, which encapsulates human-readable labels, menu paths, default keyboard shortcuts, parameter documentation, enablement predicates (`Enabled`), and execution callbacks (`Run`) [crates/engine/src/cmd/mod.rs:90-104](). The global command inventory aggregates modules across the entire engine layer and exposes metadata for UI command palettes, context menus, and automation protocols [crates/engine/src/cmd/mod.rs:171-214]().

For details on parameter parsing helpers, enablement predicates, menu command binding, and `command.batch`, see [Command Registry and Specs](#3.2).

Sources: `crates/engine/src/cmd/mod.rs:90-214]()`

---

## 3.3. Editing Command Families

Commands are partitioned into distinct functional modules under `crates/engine/src/cmd/` [crates/engine/src/cmd/mod.rs:3-78](). These families separate domain-specific logic such as object manipulation, path operations, styling, raster effects, and preferences management [crates/engine/src/cmd/mod.rs:175-214]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        SL["SelectAndEditCommands"] --> CM["CommandModuleRegistry"]
    end
    subgraph Code_Entity_Space ["Code Entity Space"]
        CM --> OM["cmd::object::specs"]
        CM --> SM["cmd::select::specs"]
        CM --> AP["cmd::appearance::specs"]
        CM --> FL["cmd::flatten::specs"]
    end
    style Natural_Language_Space fill:none,stroke:none
    style Code_Entity_Space fill:none,stroke:none
```
> **Figure 3.2**: Modular command decomposition linking logical editing domains to concrete submodule specification functions.

For detailed breakdowns of object, selection, edit, clipboard, paint, gradient, appearance, style, flatten, slices, overprint, and preference command modules, see [Editing Command Families](#3.3).

Sources: `crates/engine/src/cmd/mod.rs:1-78]()`

---

## 3.4. Interactive Tools

The `vectorcraft-tools` crate provides the interactive pointer and gesture handling layer [crates/engine/src/lib.rs:21-30](). Tools implement state machines that interpret raw mouse, tablet, and keyboard events into structured `Action` transactions [crates/engine/src/lib.rs:3-6]().

Tools interact directly with the engine session to generate live previews during drag gestures, reducing pointer overhead and unifying tool behavior across the desktop application, web assembly build, and automation pipelines [crates/engine/src/lib.rs:3-6]().

For details on the `Tool` trait, pointer event state machines, transaction models, and specific tools (selection, direct selection, text, transform, distort, liquify, puppet, eyedropper, wand, and guides), see [Interactive Tools](#3.4).

Sources: `crates/engine/src/lib.rs:21-30]()`

---

# Page: Session, History and Execution Pipeline

# Session, History and Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/graph.rs](crates/doc/src/graph.rs)
- [crates/engine/src/cmd/fileio/batch.rs](crates/engine/src/cmd/fileio/batch.rs)
- [crates/engine/src/cmd/graph.rs](crates/engine/src/cmd/graph.rs)
- [crates/engine/src/cmd/newdoc.rs](crates/engine/src/cmd/newdoc.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_eyedropper.rs](crates/engine/src/tests_eyedropper.rs)
- [crates/engine/src/tests_journal.rs](crates/engine/src/tests_journal.rs)
- [crates/engine/tests/color_settings.rs](crates/engine/tests/color_settings.rs)
- [crates/geom/src/recognize.rs](crates/geom/src/recognize.rs)
- [crates/mcp/src/headless.rs](crates/mcp/src/headless.rs)
- [crates/mcp/src/tests.rs](crates/mcp/src/tests.rs)
- [crates/testkit/src/fixtures.rs](crates/testkit/src/fixtures.rs)
- [crates/tools/src/extra.rs](crates/tools/src/extra.rs)
- [crates/ui-egui/src/dialogs/mod.rs](crates/ui-egui/src/dialogs/mod.rs)
- [crates/ui-egui/src/io.rs](crates/ui-egui/src/io.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/mcp.md](docs/mcp.md)

</details>



## Purpose and Scope
This page details the core orchestration architecture of `vectorcraft-engine`, focusing on how user gestures, control protocol directives, and MCP requests flow through `Session::execute`, how mutations are isolated and guarded via panic recovery, how live tool interactions and previews manage temporary state, and how immutable copy-on-write history snapshots, revision counters, and command journals enable robust undo/redo and deterministic replay.

Sources: `crates/engine/src/lib.rs:1-164]`, `crates/engine/src/inspect.rs:1-96]()`

---

## Execution Pipeline & `Session::execute`

The entry point for every state-changing operation or query in VectorCraft is `Session::execute` (and related façade methods), which coordinates command lookup, validation, execution, and history recording. Whether invoked from the egui frontend (`crates/ui-egui`), the CLI (`vectorcraft-cli`), the TCP control protocol (`crates/vectorcraft/src/control_server.rs`), or the MCP server (`crates/mcp`), commands are normalized into string IDs and JSON parameter payloads.

```mermaid
graph TD
    A["UserInputOrMCP"] --> B["ControlProtocolServer"]
    B --> C["Session::execute"]
    C --> D["CommandRegistryLookup"]
    D --> E["GuardAndPanicRecovery"]
    E --> F["DocStateMutation"]
    F --> G["RevisionAndHistory"]

    subgraph "Code Entity Space"
    C
    D
    E
    F
    G
    end
```
*Figure 1: Execution Pipeline mapping external callers to `Session::execute` and `DocState` updates.*

Sources: `crates/engine/src/lib.rs:1-50]`, `crates/mcp/src/headless.rs:115-125]()`

---

## Panic Recovery and Safety (`run_guarded`)

To prevent internal engine bugs or malformed command execution from corrupting an active illustration session, command execution is protected by a safety barrier (`vectorcraft_engine::guard`). 

When a command panics, the engine intercepts the panic, discards the mutated draft state, rolls back the `DocState` to the exact immutable snapshot present before the command started, and returns an `EngineError::Internal` variant containing the command name and panic message.

| Error Variant | Condition | Remediation |
|---|---|---|
| `EngineError::UnknownCommand` | Command ID does not match registry | Check command list |
| `EngineError::Disabled` | Command enablement predicate fails | Check selection/tool state |
| `EngineError::BadParams` | JSON parameters fail validation | Correct parameter schema |
| `EngineError::Internal` | Command handler panicked | Document rolled back; report bug |

Sources: `crates/engine/src/lib.rs:32-49]`, `crates/engine/src/tests.rs:31-36]()`

---

## State Mutation (`Session::edit`), Interactions, and Previews

Editing operations do not mutate documents in place. Instead, documents are managed via copy-on-write structures (`Arc<Document>`) stored within `DocState` [crates/engine/src/lib.rs:90-103](). 

During interactive mouse or pointer drags (e.g., drawing shapes, moving objects, scaling vectors), tools initiate an `Interaction` state holding a preview snapshot:

```mermaid
graph TD
    A["ToolPointerDown"] --> B["Interaction::Begin"]
    B --> C["Interaction::Preview"]
    C --> D{"CommitOrCancel"}
    D -->|Commit| E["PushToHistoryAndClearInteraction"]
    D -->|Cancel| F["RestoreActiveLayerAndIsolation"]

    subgraph "Code Entity Space"
    B
    C
    E
    F
    end
```
*Figure 2: Interaction Lifecycle mapping user gestures to preview states and transaction commits.*

* `Interaction`: Holds an active label, copy-on-write document snapshot (`Arc<Document>`), selection, active layer (`NodeId`), isolation container, and an optional preview command string and parameters [crates/engine/src/lib.rs:75-88]().
* Previews apply temporary transforms or geometry modifications without pushing undo frames until a `PointerKind::Up` or `Action::Commit` event finalizes the transaction.

Sources: `crates/engine/src/lib.rs:75-141]`, `crates/tools/src/extra.rs:57-106]()`

---

## Undo History, Revisions, and Journal

Each open document tracks its own history stack, revision counter, and command journal:
* **`History`**: Contains `undo` and `redo` vectors containing `HistoryEntry` items (label, document `Arc<Document>`, and `Selection`), subject to a configurable depth limit (default 500) [crates/engine/src/lib.rs:59-73]().
* **`revision`**: A `u64` counter incremented on any document structural change, selection update, or view-only modification. UIs and headless renderers poll this counter to determine when to invalidate caches or re-render canvases [crates/engine/src/lib.rs:97-100]().
* **Journaling**: Executed commands are recorded into `Session::journal` alongside their parameters. Time-dependent or clock-derived values (such as creation dates or file modification timestamps) are captured on initial execution and stripped or explicitly stored so that replaying the journal yields deterministic output [crates/engine/src/tests_journal.rs:1-37]().

Sources: `crates/engine/src/lib.rs:59-141]`, `crates/engine/src/tests_journal.rs:1-137]()`

---

## Inspection API

The engine provides an inspection subsystem (`vectorcraft_engine::inspect`) designed to serialize rich document structures into compact, agent-friendly JSON view-models [crates/engine/src/inspect.rs:1-13]().

* **`node_summary`**: Generates a compact JSON summary for any node, including its `NodeId`, display name, kind label, visibility, lock status, bounding box, opacity, rotation angle, fill/stroke paints, stroke options (caps, joins, dash patterns, widths), and recursive child nodes [crates/engine/src/inspect.rs:16-66]().
* **`inspect::document`**: Produces a top-level summary of the active document, including title, file path, dirty flag, monotonic `revision`, color mode, artboards, layer hierarchy, current layer, isolation container, selection objects, bounding boxes, undo/redo history descriptions, active tool, and default paint settings [crates/engine/src/inspect.rs:68-96]().

Sources: `crates/engine/src/inspect.rs:1-152]()`

---

# Page: Command Registry and Specs

# Command Registry and Specs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/docmenu.rs](crates/engine/src/cmd/docmenu.rs)
- [crates/engine/src/cmd/fileio/tests_pdfcolor.rs](crates/engine/src/cmd/fileio/tests_pdfcolor.rs)
- [crates/engine/src/cmd/menucmds.rs](crates/engine/src/cmd/menucmds.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/cmd/typemenu.rs](crates/engine/src/cmd/typemenu.rs)
- [crates/engine/src/tests_clipboard.rs](crates/engine/src/tests_clipboard.rs)
- [crates/pdf/src/import_color.rs](crates/pdf/src/import_color.rs)
- [crates/pdf/src/tests_import_color.rs](crates/pdf/src/tests_import_color.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [crates/ui-egui/src/tests_clipboard.rs](crates/ui-egui/src/tests_clipboard.rs)

</details>



This section details the command system architecture in `vectorcraft-engine`, focusing on `CommandSpec`, `CommandInfo`, enablement predicates, registry aggregation, parameter parsing conventions, and how commands bridge user interfaces, control channels, and engine modifications.

---

## 1. Command Metadata and Structures

Every command within VectorCraft is defined by a `CommandSpec` structure that pairs human and machine-readable metadata with an execution closure (`Run`) and an enablement predicate (`Enabled`). Serializable metadata is exposed via `CommandInfo` for inspection APIs, the command palette, and UI bindings.

The core command structures are defined in `[crates/engine/src/cmd/mod.rs:79-132]()`:

*   `Run`: A function pointer type signature `fn(&mut Session, &Value) -> Result<Value>` representing command execution taking session state and JSON parameters.
*   `Enabled`: A function pointer type signature `fn(&Session) -> std::result::Result<(), String>` returning `Ok(())` when executable or an error string explaining why it is disabled.
*   `CommandSpec`: Contains the command `id`, human-readable `label`, `menu` path nesting, default keyboard `shortcut`, parameter description string (`params`), `enabled` function, `run` function, and a boolean `journal` flag determining if the execution is recorded in the undo/redo history.
*   `CommandInfo`: A serializable projection of `CommandSpec` containing `id`, `label`, `menu`, `shortcut`, `params`, `enabled` (boolean), and an optional `disabled_reason` string.

```mermaid
graph TD
    subcode["crates/engine/src/cmd/mod.rs"]
    CS["CommandSpec"] --> |"info(&Session)"| CI["CommandInfo"]
    CS --> |"enabled(&Session)"| EP["Enabled Predicate"]
    CS --> |"run(&mut Session, &Value)"| EX["Engine Mutation"]
    CI --> JSON["JSON Serialization (MCP / UI)"]
```
*Sources: [crates/engine/src/cmd/mod.rs:79-132]()*

---

## 2. Enablement Predicates

Enablement predicates validate whether the current `Session` state allows a given command to execute. When a command is queried via `CommandSpec::info()`, the predicate runs and populates `disabled_reason` if it fails.

Standard predicates provided in `[crates/engine/src/cmd/mod.rs:136-160]()` include:
*   `always`: Unconditionally returns `Ok(())`.
*   `has_doc`: Verifies an active document exists via `Session::active()`.
*   `has_selection`: Ensures the active document has one or more objects selected.
*   `has_multi`: Requires at least two objects selected for operations like grouping or pathfinder blends.
*   `can_undo` / `can_redo`: Inspects the active document's history stacks.
*   `has_clipboard`: Verifies that a document is open and the clipboard is non-empty.

```mermaid
graph TD
    SessionState["Session State"] --> CheckDoc["has_doc()"]
    SessionState --> CheckSel["has_selection()"]
    CheckDoc --> |"Active Doc Present"| OkDoc["Ok(())"]
    CheckDoc --> |"None"| ErrDoc["Err('no document open')"]
    CheckSel --> |"Selection > 0"| OkSel["Ok(())"]
    CheckSel --> |"Empty"| ErrSel["Err('nothing selected')"]
```
*Sources: [crates/engine/src/cmd/mod.rs:136-160]()*

---

## 3. The `cmd!` Macro and Registry Aggregation

Commands are registered across specialized submodules under `[crates/engine/src/cmd/mod.rs:3-77]()` (e.g., `object.rs`, `edit.rs`, `clipboard.rs`, `recolor.rs`, `fileio.rs`, `menucmds.rs`, etc.). 

The `cmd!` macro simplifies command declaration by automatically setting up `CommandSpec` instances with `journal: true` or `journal: false` (via the `query` specifier) `[crates/engine/src/cmd/mod.rs:161-169]()`.

All subcommand vectors are aggregated into a unified registry via `command_specs()`, which initializes a static `OnceLock<Vec<CommandSpec>>` `[crates/engine/src/cmd/mod.rs:171-214]`:

```mermaid
graph TD
    CSpecs["command_specs() OnceLock"] --> Edit["edit::specs()"]
    CSpecs --> Clip["clipboard::specs()"]
    CSpecs --> Object["object::specs()"]
    CSpecs --> MenuCmds["menucmds::specs()"]
    CSpecs --> TypeMenu["typemenu::specs()"]
    CSpecs --> Registry["Global SPECS Vector"]
```
*Sources: [crates/engine/src/cmd/mod.rs:161-214]()*

---

## 4. Parameter Parsing and Execution Data Flow

Commands receive parameters as `serde_json::Value` objects. Submodules implement helper extractors to parse required and optional values (e.g., coordinate offsets, flags, strings, enum selectors).

For instance, menu and type long-tail commands such as `object.transformEach` or `type.changeCase` unpack JSON parameters, apply transformations through `Session::edit` or direct document mutations, and return structured JSON results `[crates/engine/src/cmd/menucmds.rs:37-156]`, `[crates/engine/src/cmd/typemenu.rs:12-105]()`.

```mermaid
graph TD
    Client["Client / MCP / UI Event"] --> |"Session::execute(id, params)"| Engine["Session"]
    Engine --> |"Lookup Spec"| Spec["CommandSpec"]
    Spec --> |"Run Enabled Predicate"| Pred["Enabled()"]
    Pred --> |"Ok"| Run["Run(Session, Value)"]
    Run --> |"Mutate Document / State"| Doc["DocState / History"]
    Run --> |"Return Result"| Client
```
*Sources: [crates/engine/src/cmd/mod.rs:79-132](), [crates/engine/src/cmd/menucmds.rs:37-156]()*

---

## Sources & Citations
- Command metadata and execution types: `[crates/engine/src/cmd/mod.rs:79-132]()`
- Enablement predicates: `[crates/engine/src/cmd/mod.rs:136-160]()`
- Command macro and registry collection: `[crates/engine/src/cmd/mod.rs:161-214]()`
- Menu and transform command specs: `[crates/engine/src/cmd/menucmds.rs:37-156]()`
- Type and edit command specs: `[crates/engine/src/cmd/typemenu.rs:12-105]()`

---

# Page: Editing Command Families

# Editing Command Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/src/gradient.rs](crates/color/src/gradient.rs)
- [crates/engine/src/cmd/clipboard.rs](crates/engine/src/cmd/clipboard.rs)
- [crates/engine/src/cmd/create.rs](crates/engine/src/cmd/create.rs)
- [crates/engine/src/cmd/draw2.rs](crates/engine/src/cmd/draw2.rs)
- [crates/engine/src/cmd/flatten.rs](crates/engine/src/cmd/flatten.rs)
- [crates/engine/src/cmd/freeform.rs](crates/engine/src/cmd/freeform.rs)
- [crates/engine/src/cmd/gradient.rs](crates/engine/src/cmd/gradient.rs)
- [crates/engine/src/cmd/newart.rs](crates/engine/src/cmd/newart.rs)
- [crates/engine/src/cmd/object.rs](crates/engine/src/cmd/object.rs)
- [crates/engine/src/cmd/overprint.rs](crates/engine/src/cmd/overprint.rs)
- [crates/engine/src/cmd/paint.rs](crates/engine/src/cmd/paint.rs)
- [crates/engine/src/cmd/pathops.rs](crates/engine/src/cmd/pathops.rs)
- [crates/engine/src/cmd/prefscmds.rs](crates/engine/src/cmd/prefscmds.rs)
- [crates/engine/src/cmd/select.rs](crates/engine/src/cmd/select.rs)
- [crates/engine/src/cmd/slices.rs](crates/engine/src/cmd/slices.rs)
- [crates/engine/src/cmd/style.rs](crates/engine/src/cmd/style.rs)
- [crates/engine/src/tests_expand.rs](crates/engine/src/tests_expand.rs)
- [crates/engine/src/tests_flatpreview.rs](crates/engine/src/tests_flatpreview.rs)
- [crates/engine/src/tests_flatten.rs](crates/engine/src/tests_flatten.rs)
- [crates/engine/src/tests_freeform.rs](crates/engine/src/tests_freeform.rs)
- [crates/engine/src/tests_gradient.rs](crates/engine/src/tests_gradient.rs)
- [crates/engine/src/tests_objexpand.rs](crates/engine/src/tests_objexpand.rs)
- [crates/engine/src/tests_overprint.rs](crates/engine/src/tests_overprint.rs)
- [crates/engine/src/tests_paintproxy.rs](crates/engine/src/tests_paintproxy.rs)
- [crates/engine/src/tests_slices.rs](crates/engine/src/tests_slices.rs)
- [crates/engine/src/tests_stylelib.rs](crates/engine/src/tests_stylelib.rs)
- [crates/engine/src/tests_stylepanel.rs](crates/engine/src/tests_stylepanel.rs)
- [crates/engine/src/tests_styles.rs](crates/engine/src/tests_styles.rs)
- [crates/engine/src/tests_typearea.rs](crates/engine/src/tests_typearea.rs)
- [crates/render/src/ink.rs](crates/render/src/ink.rs)
- [crates/tools/src/direct.rs](crates/tools/src/direct.rs)
- [crates/tools/src/draw2.rs](crates/tools/src/draw2.rs)
- [crates/tools/src/params.rs](crates/tools/src/params.rs)
- [crates/tools/src/select.rs](crates/tools/src/select.rs)
- [crates/tools/src/slice.rs](crates/tools/src/slice.rs)
- [crates/tools/src/xform/freeform.rs](crates/tools/src/xform/freeform.rs)
- [crates/tools/src/xform/gradient.rs](crates/tools/src/xform/gradient.rs)
- [crates/ui-egui/src/dialogs/command.rs](crates/ui-egui/src/dialogs/command.rs)
- [crates/ui-egui/src/dialogs/gradient_stop.rs](crates/ui-egui/src/dialogs/gradient_stop.rs)
- [crates/ui-egui/src/dialogs/graphic_style_options.rs](crates/ui-egui/src/dialogs/graphic_style_options.rs)
- [crates/ui-egui/src/panels/color.rs](crates/ui-egui/src/panels/color.rs)
- [crates/ui-egui/src/panels/flattener_preview.rs](crates/ui-egui/src/panels/flattener_preview.rs)
- [crates/ui-egui/src/panels/gradient.rs](crates/ui-egui/src/panels/gradient.rs)
- [crates/ui-egui/src/panels/graphic_styles.rs](crates/ui-egui/src/panels/graphic_styles.rs)
- [crates/ui-egui/src/tests_overprint.rs](crates/ui-egui/src/tests_overprint.rs)
- [crates/ui-egui/src/tests_slices.rs](crates/ui-egui/src/tests_slices.rs)

</details>



This leaf page details the implementation, data flow, and architecture of the editing command modules inside `vectorcraft-engine` and its associated tool suites. These command families govern object manipulation, selections, path operations, paint and gradient configurations, transparency flattening, styles, slices, overprint settings, and preferences.

---

## 1. Object, Selection, and Direct Editing Command Modules

The object and selection command families handle affine transformations, stacking order (arrangement), grouping, compound paths, clipping masks, isolation modes, and node-level interactions. Commands are defined declaratively via spec vectors in `crates/engine/src/cmd/object.rs` and dispatched through the engine session pipeline.

The selection state and tools (`crates/tools/src/select.rs` and `crates/tools/src/direct.rs`) convert pointer interactions into transaction actions (`Action::Exec`, `Action::Begin`) that map directly to command executions like `object.transform`, `object.move`, and `select.set`.

Diagram: Object Command to Engine Execution Space
```mermaid
graph TD
    UI["UI or Tool Action"] -->|"Action::Exec"| Engine["Session::execute"]
    Engine -->|"object.transform"| ObjTransform["crates/engine/src/cmd/object.rs:transform()"]
    Engine -->|"object.arrange"| ObjArrange["crates/engine/src/cmd/object.rs:arrange()"]
    Engine -->|"object.clippingMask.make"| ObjClip["crates/engine/src/cmd/object.rs:clip_make()"]
    ObjTransform -->|"CoW Tree Mutation"| Doc["vectorcraft_doc::Document"]
    ObjArrange -->|"Node Index Reordering"| Doc
    ObjClip -->|"NodeKind::ClipGroup"| Doc
```
Sources: `crates/engine/src/cmd/object.rs:1-146]`, `crates/tools/src/select.rs:96-123]`, `crates/tools/src/direct.rs:74-110]()`

Key implementation details for object commands:
- **Transforms**: `object.transform` applies an affine transformation matrix to selected node roots or explicit `ids` via `crates/engine/src/cmd/object.rs:23-26]`. It handles scaling options (`scaleStrokes`, `scaleCorners`) and reflows area type bounding box dimensions (`is_area_type`).
- **Arrangement**: Stacking order commands (`object.arrange.bringToFront`, `bringForward`, `sendBackward`, `sendToBack`) mutate node indices inside parent layers through `arrange()` [crates/engine/src/cmd/object.rs:74-89]().
- **Clipping & Compounds**: `object.clippingMask.make` constructs a `NodeKind::ClipGroup` where the topmost selected path, compound path, or text node clips subsequent siblings [crates/engine/src/cmd/object.rs:100-107]().

Sources: `crates/engine/src/cmd/object.rs:1-146]`, `crates/tools/src/select.rs:1-165]()`

---

## 2. Paint, Gradient, and Appearance Command Families

The paint subsystem manages fill and stroke properties, active proxy toggling, recent color tracking, and gradient models. Commands are implemented in `crates/engine/src/cmd/paint.rs` and `crates/engine/src/cmd/gradient.rs`, interacting closely with color definitions in `vectorcraft-color` (`crates/color/src/gradient.rs`) and user interface panels (`crates/ui-egui/src/panels/color.rs`, `crates/ui-egui/src/panels/gradient.rs`).

Diagram: Gradient Parameter Resolution to Engine Pipeline
```mermaid
graph TD
    Panel["Gradient Panel crates/ui-egui/src/panels/gradient.rs"] -->|"edit()"| LiveRun["live_run()"]
    LiveRun -->|"paint.editGradient"| EngineCmd["crates/engine/src/cmd/gradient.rs:edit_gradient()"]
    EngineCmd -->|"link_stops()"| SwatchRes["swatch_solid()"]
    SwatchRes -->|"GradientPaint"| DocState["DocState Node Mutator"]
    Tool["Gradient Tool crates/tools/src/xform/gradient.rs"] -->|"Annotator Drag"| EngineCmd
```
Sources: `crates/engine/src/cmd/gradient.rs:18-46]`, `crates/ui-egui/src/panels/gradient.rs:106-111]`, `crates/color/src/gradient.rs:74-85]()`

Key implementation details for paint and gradient commands:
- **Proxies & Fills**: `paint.setFill` and `paint.setStroke` accept rich JSON structures defining solid colors, tints, global/spot swatches, or gradients [crates/engine/src/cmd/paint.rs:14-22](). The active proxy is tracked by `Session::fill_active` [crates/engine/src/cmd/paint.rs:45-55]().
- **Gradient Stops & Vector**: `paint.editGradient` and `paint.setGradientGeom` modify stop arrays, angle, aspect ratio, and focal points [crates/engine/src/cmd/gradient.rs:18-35](). `gradient.selectStop` maintains the active stop selection state (`Session::selected_stop`) shared between panels and the Gradient tool annotator [crates/engine/src/cmd/gradient.rs:37-46,92-99]().
- **Color Models**: `crates/ui-egui/src/panels/color.rs` manages conversion routines between Grayscale, RGB, HSB, CMYK, Web Safe RGB, and CIE Lab spaces via `components()` and `from_components()` [crates/ui-egui/src/panels/color.rs:101-142]().

Sources: `crates/engine/src/cmd/paint.rs:1-70]`, `crates/engine/src/cmd/gradient.rs:1-55]`, `crates/color/src/gradient.rs:1-85]`, `crates/ui-egui/src/panels/color.rs:1-124]()`

---

## 3. Path Operations, Pathfinder, and Transparency Flattening

VectorCraft exposes advanced path manipulation and transparency flattening routines via `crates/engine/src/cmd/pathops.rs` and `crates/engine/src/cmd/flatten.rs`. These modules leverage `vectorcraft-pathops` and `vectorcraft-render` to compute boolean set operations, path offsets, stroke outlines, and planar subdivisions.

Key components:
- **Pathfinder Operations**: `object.pathfinder.*` commands (`Unite`, `Intersect`, `Exclude`, `Divide`, `Trim`, `Merge`, `Crop`, `Outline`, `MinusBack`) execute topological operations on selected objects ordered back-to-front [crates/engine/src/cmd/pathops.rs:20-110]().
- **Path Utilities**: `object.path.offsetPath` generates offset curves using specified join styles and miter limits [crates/engine/src/cmd/pathops.rs:120-127](). `object.path.simplify` reduces anchor point counts based on tolerance and corner angle thresholds [crates/engine/src/cmd/pathops.rs:129-136]().
- **Transparency Flattening**: `object.flattenTransparency` processes complex transparent node graphs into opaque vector regions and rasterized fallback images [crates/engine/src/cmd/flatten.rs:43-51](). Flattening options are defined by `FlattenOptions`, supporting raster/vector balance controls (`balance`), line art PPI, and gradient resolution settings [crates/engine/src/cmd/flatten.rs:110-150](). `flattener.preview` simulates the flattening output without mutating the document [crates/engine/src/cmd/flatten.rs:98-106]().

Sources: `crates/engine/src/cmd/pathops.rs:1-166]`, `crates/engine/src/cmd/flatten.rs:41-118]()`

---

## 4. Preferences, Style, Slices, and Overprint Modules

The preference system and auxiliary metadata command modules are housed in `crates/engine/src/cmd/prefscmds.rs`, alongside modules for graphic styles (`style.rs`), slices (`slices.rs`), and overprint controls (`overprint.rs`).

- **Preferences Architecture**: `PREF_SPECS` serves as the single source of truth for global configuration flags [crates/engine/src/cmd/prefscmds.rs:1-51](). Preferences are categorized across domains like General, Selection, Type, Units, Guides, and Performance [crates/engine/src/cmd/prefscmds.rs:53-70](). Value types (`PrefKind`) include booleans, constrained numeric ranges, localized lengths (`PrefKind::Length`), choices, colors, and raw text [crates/engine/src/cmd/prefscmds.rs:13-40](). Commands `prefs.get`, `prefs.set`, `prefs.reset`, and `prefs.list` interface directly with the session's `Prefs` struct.
- **Graphic Styles & Slices**: The style module manages appearance attribute bundles applied to objects, while `slices.rs` defines web export slice grids and interactive slice division commands.
- **Overprint Controls**: `overprint.rs` handles spot color plate separations and overprint attribute flags for prepress workflows.

Sources: `crates/engine/src/cmd/prefscmds.rs:1-112]()`

---

# Page: Interactive Tools

# Interactive Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/doc/src/puppet.rs](crates/doc/src/puppet.rs)
- [crates/engine/src/cmd/distortcmds.rs](crates/engine/src/cmd/distortcmds.rs)
- [crates/engine/src/cmd/wand.rs](crates/engine/src/cmd/wand.rs)
- [crates/engine/src/cmd/xform.rs](crates/engine/src/cmd/xform.rs)
- [crates/engine/src/tests_gradpanel.rs](crates/engine/src/tests_gradpanel.rs)
- [crates/engine/src/tests_liquify.rs](crates/engine/src/tests_liquify.rs)
- [crates/engine/src/tests_puppetwarp.rs](crates/engine/src/tests_puppetwarp.rs)
- [crates/engine/src/tests_xform.rs](crates/engine/src/tests_xform.rs)
- [crates/engine/src/tooling.rs](crates/engine/src/tooling.rs)
- [crates/engine/tests/command_sweep.rs](crates/engine/tests/command_sweep.rs)
- [crates/mcp/src/tests_liquify.rs](crates/mcp/src/tests_liquify.rs)
- [crates/tools/src/distort.rs](crates/tools/src/distort.rs)
- [crates/tools/src/distort/arap.rs](crates/tools/src/distort/arap.rs)
- [crates/tools/src/distort/liquify.rs](crates/tools/src/distort/liquify.rs)
- [crates/tools/src/distort/perspective.rs](crates/tools/src/distort/perspective.rs)
- [crates/tools/src/distort/puppet.rs](crates/tools/src/distort/puppet.rs)
- [crates/tools/src/draw2/family.rs](crates/tools/src/draw2/family.rs)
- [crates/tools/src/guides.rs](crates/tools/src/guides.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/tools/src/xform.rs](crates/tools/src/xform.rs)
- [crates/tools/src/xform/artboard.rs](crates/tools/src/xform/artboard.rs)
- [crates/tools/src/xform/eyedropper.rs](crates/tools/src/xform/eyedropper.rs)
- [crates/tools/src/xform/free.rs](crates/tools/src/xform/free.rs)
- [crates/tools/src/xform/measure.rs](crates/tools/src/xform/measure.rs)
- [crates/tools/src/xform/transform.rs](crates/tools/src/xform/transform.rs)
- [crates/tools/src/xform/wand.rs](crates/tools/src/xform/wand.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/i18n/zh-hant.tsv](crates/ui-egui/src/i18n/zh-hant.tsv)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/panels/image_trace.rs](crates/ui-egui/src/panels/image_trace.rs)
- [crates/ui-egui/src/panels/magic_wand.rs](crates/ui-egui/src/panels/magic_wand.rs)
- [crates/ui-egui/src/panels/properties.rs](crates/ui-egui/src/panels/properties.rs)
- [crates/ui-egui/src/panels/transform.rs](crates/ui-egui/src/panels/transform.rs)

</details>



This page details the architecture and implementation of VectorCraft's interactive tools subsystem (`crates/tools`) and its hosting engine layer (`crates/engine/src/tooling.rs`). Interactive tools translate raw pointer and keyboard events from the frontend canvas (`crates/ui-egui/src/canvas.rs`) into high-level declarative `Action` transactions, maintaining zero direct document mutation inside tools themselves.

---

## Purpose and Scope

The `vectorcraft-tools` crate provides the stateless-to-stateful bridge between user gestures and engine commands. Tools never modify documents directly; instead, they consume `PointerEvent` and `ToolKey` inputs within a `ToolContext` and emit `Action` enums. The engine (`vectorcraft-engine`) executes these actions, managing snapshotting, previews, and undo commits.

Sources: [crates/tools/src/lib.rs:1-8](), [crates/engine/src/tooling.rs:1-7]()

---

## Natural Language to Code Entity Space: Tool Execution Pipeline

This diagram bridges natural language concepts (pointer gestures, tool objects) to the exact Rust code entities that implement them across the UI, engine, and tools crates.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        CanvasDrag["Canvas Pointer Drag"] --> ToolLogic["Active Tool Interaction"]
        ToolLogic --> ActionEmit["Declarative Transaction"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CanvasFile["crates/ui-egui/src/canvas.rs: Xf & show()"] --> PointerEventStruct["crates/tools/src/lib.rs: PointerEvent"]
        PointerEventStruct --> SessionPointer["crates/engine/src/tooling.rs: Session::pointer()"]
        SessionPointer --> ToolTrait["crates/tools/src/lib.rs: trait Tool"]
        ToolTrait --> ActionEnum["crates/tools/src/lib.rs: enum Action"]
        ActionEnum --> EngineApply["crates/engine/src/session.rs: apply_actions()"]
    end

    CanvasDrag -.-> CanvasFile
    ToolLogic -.-> ToolTrait
    ActionEmit -.-> ActionEnum
```

Sources: [crates/ui-egui/src/canvas.rs:16-61](), [crates/tools/src/lib.rs:73-148](), [crates/engine/src/tooling.rs:164-177]()

---

## 1. The `Tool` Trait and Action Transaction Model

Every interactive tool implements the `Tool` trait, managing internal gesture state while producing an `Action` stream.

```mermaid
graph LR
    Begin["Action::Begin(label)"] --> Preview["Action::Preview(cmd, params)"]
    Preview --> Preview
    Preview --> Commit["Action::Commit"]
    Preview --> Cancel["Action::Cancel"]
```

### Key Components

* **`Tool` Trait**: Defines handlers for pointer interactions (`pointer`), key presses (`key`), tick updates (`tick`), and activation/deactivation (`activate`, `deactivate`).
* **`Action` Transaction Model**:
  * `Action::Begin(String)`: Snapshots the document state and sets the undo label [crates/tools/src/lib.rs:133]().
  * `Action::Preview(String, Value)`: Re-applies a command on top of the snapshot, replacing any preceding preview for live visual feedback [crates/tools/src/lib.rs:135]().
  * `Action::Commit`: Records the final preview as a single atomic undo step [crates/tools/src/lib.rs:137]().
  * `Action::Cancel`: Discards the preview and restores the snapshot [crates/tools/src/lib.rs:138]().
  * `Action::Exec(String, Value)`: Executes an immediate command outside the preview transaction [crates/tools/src/lib.rs:141]().

Sources: [crates/tools/src/lib.rs:130-148](), [crates/engine/src/tooling.rs:60-68]()

---

## 2. Pointer Event State Machines and Canvas Routing

Pointer events originate in `crates/ui-egui/src/canvas.rs`, where the screen-to-document coordinate transformer (`Xf`) converts screen positions (`egui::Pos2`) into document points (`vectorcraft_geom::Point`).

```mermaid
graph TD
    ScreenInput["egui Canvas Interaction"] --> XfTransform["crates/ui-egui/src/canvas.rs: Xf::to_doc()"]
    XfTransform --> BuildPointer["PointerEvent { kind, pos, mods, pressure }"]
    BuildPointer --> EngineSession["crates/engine/src/tooling.rs: Session::pointer()"]
    EngineSession --> CatchPanic["crates/engine/src/guard.rs: catch_panic()"]
    CatchPanic --> ActiveTool["Tool::pointer(cx, ev)"]
    ActiveTool --> ReturnActions["Vec<Action>"]
    ReturnActions --> ApplyActions["Session::apply_actions()"]
```

### Coordinate Mapping & Session Hosting

* **`Xf` Struct**: Handles affine transformations between screen pixels and document coordinates, accounting for zoom, rotation, and viewport centering [crates/ui-egui/src/canvas.rs:16-61]().
* **Panic Recovery**: `Session::with_tool_cx` wraps tool execution in a `catch_panic` safety net, automatically resetting misbehaving tools to prevent UI lockups [crates/engine/src/tooling.rs:110-156]().

Sources: [crates/ui-egui/src/canvas.rs:16-61](), [crates/engine/src/tooling.rs:110-178]()

---

## 3. Tool Families and Implementations

The `crates/tools` workspace contains specialized tool modules mirroring professional vector illustration workflows:

| Tool Module | File Path | Primary Responsibilities |
| :--- | :--- | :--- |
| **Selection / Direct** | `crates/tools/src/select.rs`, `crates/tools/src/direct.rs` | Bounding box manipulation, anchor point/handle dragging, multi-selection. |
| **Text** | `crates/tools/src/text.rs` | Text frame creation, inline editing cursor, baseline shifts. |
| **Transform / Artboard** | `crates/tools/src/xform/` | Free transform, scale/rotate/reflect gestures, artboard resizing. |
| **Distortion Family** | `crates/tools/src/distort/` | Width tool (`width.rs`), Liquify brushes (`liquify.rs`), Puppet Warp (`puppet.rs`), Perspective Grid/Selection (`perspective.rs`). |
| **Eyedropper & Wand** | `crates/tools/src/xform/eyedropper.rs`, `crates/tools/src/xform/wand.rs` | Color sampling, appearance copying, magic wand tolerance matching. |
| **Guides & Measure** | `crates/tools/src/guides.rs` | Ruler guides, smart guide snapping, measurement lines. |

Sources: [crates/tools/src/lib.rs:10-33](), [crates/tools/src/distort.rs:1-42]()

---

## 4. Specialized Geometry Kernels

Several interactive tools require heavy computational geometry kernels shared between the tool preview overlays and the engine command dispatchers:

* **Liquify Engine**: Implements deterministic brush deformation of anchors and handles with adaptive subdivision (`crates/tools/src/distort/liquify.rs`) [crates/tools/src/distort:7-8]().
* **As-Rigid-As-Possible (ARAP) Mesh Warping**: Used by Puppet Warp, solving mesh deformations via a banded Cholesky solver (`crates/tools/src/distort/arap.rs`) [crates/tools/src/distort:8-10]().
* **Perspective Homographies**: Manages 1-, 2-, and 3-point perspective grid projections, coordinate mapping, and plane attachments (`crates/tools/src/distort/perspective.rs`) [crates/tools/src/distort/perspective.rs:1-17]().

Sources: [crates/tools/src/distort.rs:5-12]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/appearance.rs](crates/doc/src/appearance.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)

</details>



## Purpose and Scope

The rendering pipeline subsystem (`vectorcraft-render`) is responsible for translating VectorCraft’s pure-data vector document model (`vectorcraft_doc::Document`) into high-fidelity, premultiplied RGBA pixel buffers [crates/render/src/lib.rs:1-8](). The rendering backend is built around `vello_cpu`, utilizing SIMD-accelerated sparse strip rasterization to handle complex vector graphics, appearance stacks, text outlines, and raster effects efficiently [crates/render/src/lib.rs:3-7](). 

This is a parent page providing a high-level architectural overview of how documents become pixels. For implementation details, algorithm specifics, and sub-systems, refer to the child pages:
- [Renderer Internals and Caching](#4.1)
- [Raster Effects, Patterns and Freeform Gradients](#4.2)

---

## Architectural Overview

The rendering process starts with an immutable persistent document tree (`vectorcraft_doc::Document`) and a set of viewing parameters (`vectorcraft_render::RenderOptions`). The renderer applies view transformations to map document coordinates to output pixels, culls objects outside the visible bounds using `painted_bounds`, and evaluates nested appearance stacks (multiple fills and strokes, blend modes, opacity masks, and dash patterns) [crates/render/src/lib.rs:3-43]().

```mermaid
graph TD
    Doc["vectorcraft_doc::Document"] --> Renderer["vectorcraft_render::Renderer"]
    Opts["vectorcraft_render::RenderOptions"] --> Renderer
    Renderer --> Cull["vectorcraft_render::painted_bounds"]
    Cull --> Raster["vello_cpu::Pixmap"]
    Raster --> Output["vectorcraft_render::Rendered"]

    subsch "Natural Language to Code Entity Space"
    style Doc fill:none
    style Renderer fill:none
    style Opts fill:none
    style Cull fill:none
    style Raster fill:none
    style Output fill:none
```
Sources: [crates/render/src/lib.rs:1-43](), [crates/doc/src/lib.rs:1-5]()

---

## Configuration and Sizing Bounds

Views and exports are configured via the `RenderOptions` struct, which controls parameters such as wireframe outlines, pasteboard backgrounds, artboard rendering, template dimming, overprint previews, and edge anti-aliasing modes [crates/render/src/lib.rs:68-100](). 

To prevent memory exhaustion and overflow panics in the CPU rasterizer, the rendering engine enforces strict raster dimension limits (`MAX_RASTER_SIDE` and `MAX_RASTER_PIXELS`) through the `raster_size` validation function [crates/render/src/lib.rs:46-66](). Edges can be rendered using different anti-aliasing strategies defined by the `AntiAlias` enum [crates/render/src/lib.rs:102-145]().

```mermaid
graph TD
    Region["vectorcraft_geom::Rect"] --> Check["vectorcraft_render::raster_size"]
    Check --> MaxSide["vectorcraft_render::MAX_RASTER_SIDE"]
    Check --> MaxPx["vectorcraft_render::MAX_RASTER_PIXELS"]
    Check --> Options["vectorcraft_render::RenderOptions"]
    Options --> AA["vectorcraft_render::AntiAlias"]

    subsch "Options and Sizing Controls"
    style Region fill:none
    style Check fill:none
    style MaxSide fill:none
    style MaxPx fill:none
    style Options fill:none
    style AA fill:none
```
Sources: [crates/render/src/lib.rs:46-145]()

---

## Child Pages

For deeper technical details, algorithms, and specialized rendering subsystems, consult the following child pages:

1. **[Renderer Internals and Caching](#4.1)** — Covers the public renderer API, `RenderOptions` configuration, `vello_cpu` rasterization integration, `PtrMap` caching mechanisms, clipping groups, thumbnail generation, ink separation plates, and performance benchmarks.
2. **[Raster Effects, Patterns and Freeform Gradients](#4.2)** — Covers live raster effects (`render/fx.rs`), pattern tiling engines (`render/pattern.rs`), freeform gradient mesh interpolation (`render/freeform.rs`), soft-proofing, color profiles, and raster encoders.

---

# Page: Renderer Internals and Caching

# Renderer Internals and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/appearance.rs](crates/doc/src/appearance.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/pdf/src/tests.rs](crates/pdf/src/tests.rs)
- [crates/render/Cargo.toml](crates/render/Cargo.toml)
- [crates/render/examples/bench.rs](crates/render/examples/bench.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/tests.rs](crates/render/src/tests.rs)

</details>



The renderer subsystem transforms VectorCraft vector documents into premultiplied RGBA pixel buffers [crates/render/src/lib.rs:1-6](). Built around the `vello_cpu` SIMD-accelerated rasterization backend [crates/render/src/lib.rs:3](), the renderer evaluates appearance stacks, culls out-of-bounds nodes, handles clipping groups, gradients, text glyph outlines, and ink separations.

---

## 1. Renderer API and Configuration

The primary control surfaces for rendering are the `Renderer` engine, the `RenderOptions` configuration structure, and safety check utilities for image dimensions [crates/render/src/lib.rs:52-100]().

### RenderOptions Specifications

The `RenderOptions` struct configures how a document view is rasterized [crates/render/src/lib.rs:69-100]():
- `outline`: Forces a wireframe view (1 px black paths, no paint) [crates/render/src/lib.rs:71-72]().
- `background`: Sets the pasteboard background color as premultiplied RGBA8 (`None` for transparent) [crates/render/src/lib.rs:73-74]().
- `artboards`: Draws artboards as white screen-view rectangles [crates/render/src/lib.rs:75-76]().
- `hidden`: A vector of `NodeId` elements excluded from rendering (e.g., active drag previews) [crates/render/src/lib.rs:77-78]().
- `proof`: Optional soft-proofing and color separation configurations [crates/render/src/lib.rs:81-82]().
- `anti_alias`: Specifies edge-smoothing strategies via the `AntiAlias` enum [crates/render/src/lib.rs:98]().

```mermaid
graph TD
    A["RenderOptions"] --> B["AntiAlias::None"]
    A --> C["AntiAlias::Art"]
    A --> D["AntiAlias::Type"]
    A --> E["ProofSetup"]
    A --> F["NodeId Hidden List"]
    
    sub: "Code Entities"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```
Sources: `[crates/render/src/lib.rs:69-114]()`

### Raster Size Limits & Safety

To prevent out-of-memory errors and integer overflows in the CPU rasterizer, exports enforce hard bounds on output canvas sizes [crates/render/src/lib.rs:46-53](). The maximum raster side is bound to `u16::MAX` limits (`32,768` pixels) and total pixel count cannot exceed `1 << 28` (~268 megapixels / 1 GiB of RGBA pixels) [crates/render/src/lib.rs:46-49]().

| Constant | Value | Description |
| :--- | :--- | :--- |
| `MAX_RASTER_SIDE` | `32_768` | Max pixels per side for region rasterization [crates/render/src/lib.rs:47]() |
| `MAX_RASTER_PIXELS` | `268_435_456` (`1 << 28`) | Max total pixel footprint for a single render target [crates/render/src/lib.rs:49]() |

The `raster_size` function validates dimensions before allocation:
```rust
pub fn raster_size(region: Rect, scale: f64) -> Result<(u32, u32), String>
```
[crates/render/src/lib.rs:54-56]()

Sources: `[crates/render/src/lib.rs:41-66]()`

---

## 2. Rasterization Backend and View Culling

VectorCraft relies on `vello_cpu` for sparse-strip, multithreaded SIMD rasterization [crates/render/src/lib.rs:3](). Before geometry is passed to the rasterizer, the rendering engine traverses the document node tree to evaluate culling boundaries via `painted_bounds` [crates/render/src/lib.rs:41-43]().

```mermaid
graph TD
    Doc["Document Tree"] --> Bounds["painted_bounds(Node)"]
    Bounds --> Cull{"In Viewport?"}
    Cull -- "No" --> Skip["Culled (Skip Node)"]
    Cull -- "Yes" --> Vello["vello_cpu Rasterizer"]
    Vello --> Pixels["Rendered Pixels (RGBA8)"]
    
    sub: "Code Entities"
    style Doc fill:none
    style Bounds fill:none
    style Cull fill:none
    style Skip fill:none
    style Vello fill:none
    style Pixels fill:none
```
Sources: `[crates/render/src/lib.rs:41-43](), [crates/render/examples/bench.rs:60-76]()`

### Bounding and Stats Tracking
The renderer tracks performance metrics during frame execution, notably counting how many objects were drawn versus culled [crates/render/examples/bench.rs:70-75](). Objects that fall outside the current affine view transform or are marked invisible (`node.visible = false`) are short-circuited [crates/render/src/tests.rs:132-145]().

Sources: `[crates/render/src/lib.rs:41-43](), [crates/render/examples/bench.rs:1-77]()`

---

## 3. Appearance Stacks and Geometry Operations

Each document node contains an `Appearance` property stack that defines ordered arrays of fills, strokes, opacity layers, blend modes, and stroke alignments (`StrokeAlign::Center`, `StrokeAlign::Inside`, `StrokeAlign::Outside`) [crates/doc/src/lib.rs:54-58](), [crates/doc/src/appearance.rs:24-29]().

- **Strokes and Dashes**: Complex dash arrays and alignment parameters are expanded during rendering [crates/doc/src/appearance.rs:31-54](). Dashes validate pattern finiteness and positivity via `Dash::is_dashed` [crates/doc/src/appearance.rs:46-48]().
- **Blend Modes**: Compositing utilizes `vello_cpu::peniko` blend modes and mix operations (e.g., `BlendMode::Multiply`) [crates/render/src/lib.rs:26](), [crates/render/src/tests.rs:89-98]().

Sources: `[crates/doc/src/appearance.rs:1-54](), [crates/render/src/lib.rs:1-38]()`

---

## 4. Caching and Performance Architecture

Performance optimization in the rendering pipeline depends on avoiding redundant traversals of immutable, copy-on-write `Arc<Node>` hierarchies [crates/doc/src/lib.rs:1-5](). 

- **Dirty Traversal**: Because document trees are persistent and edits duplicate only paths from root to edited node [crates/doc/src/lib.rs:3-5](), unchanging subtrees maintain structural sharing.
- **Micro-benchmarking**: Synthetic benchmarks (`crates/render/examples/bench.rs`) measure rendering throughput across varied view scales (`fit`, `zoom`, `thumb`), providing automated verification of raster performance under heavy node counts (e.g., 20,000+ vector paths and text objects) [crates/render/examples/bench.rs:17-76]().

Sources: `[crates/doc/src/lib.rs:1-6](), [crates/render/examples/bench.rs:1-77]()`

---

## 5. Specialized Views, Proofing, and Thumbnails

The renderer supports multiple non-standard diagnostic and output views through configuration flags in `RenderOptions` [crates/render/src/lib.rs:69-100]():

- **Trim View (`trim: true`)**: Clips all output strictly to artboard boundaries, omitting pasteboard elements [crates/render/src/lib.rs:85-86]().
- **Mask View (`mask_view: Some(NodeId)`)**: Isolates and displays a specific object's opacity mask directly as a greyscale coverage map (white = opaque, black = transparent) [crates/render/src/lib.rs:93-96]().
- **Overprint Preview (`overprint_preview: true`)**: Simulates ink overprinting behavior for prepress validation [crates/render/src/lib.rs:84]().
- **Template Skipping (`skip_templates: true`)**: Excludes template guide layers from exported outputs and thumbnails [crates/render/src/lib.rs:87-88]().

Sources: `[crates/render/src/lib.rs:69-100]()`

---

## 6. Ink Separations and Proofing Pipeline

Color proofing and plate separations are managed via the `proof` module (`pub mod proof`) [crates/render/src/lib.rs:18](). When configured via `RenderOptions::proof`, the rasterizer evaluates spot, global, and tint color plates independently to emulate printing separations before physical plate creation [crates/render/src/lib.rs:81-82]().

Sources: `[crates/render/src/lib.rs:1-19]()`

---

# Page: Raster Effects, Patterns and Freeform Gradients

# Raster Effects, Patterns and Freeform Gradients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/src/freeform.rs](crates/color/src/freeform.rs)
- [crates/effects/src/bake.rs](crates/effects/src/bake.rs)
- [crates/effects/src/group.rs](crates/effects/src/group.rs)
- [crates/effects/src/lib.rs](crates/effects/src/lib.rs)
- [crates/effects/src/reshape.rs](crates/effects/src/reshape.rs)
- [crates/engine/src/cmd/effectcmd.rs](crates/engine/src/cmd/effectcmd.rs)
- [crates/engine/src/cmd/maskedit.rs](crates/engine/src/cmd/maskedit.rs)
- [crates/engine/src/cmd/opacitymask.rs](crates/engine/src/cmd/opacitymask.rs)
- [crates/engine/src/cmd/rasterfx.rs](crates/engine/src/cmd/rasterfx.rs)
- [crates/engine/src/tests_knockout.rs](crates/engine/src/tests_knockout.rs)
- [crates/engine/src/tests_opacitymask.rs](crates/engine/src/tests_opacitymask.rs)
- [crates/render/src/encode/mod.rs](crates/render/src/encode/mod.rs)
- [crates/render/src/freeform.rs](crates/render/src/freeform.rs)
- [crates/render/src/fx.rs](crates/render/src/fx.rs)
- [crates/render/src/live.rs](crates/render/src/live.rs)
- [crates/render/src/paint.rs](crates/render/src/paint.rs)
- [crates/render/src/pattern.rs](crates/render/src/pattern.rs)
- [crates/render/src/tests_knockout.rs](crates/render/src/tests_knockout.rs)
- [crates/ui-egui/src/dialogs/png_options.rs](crates/ui-egui/src/dialogs/png_options.rs)
- [crates/ui-egui/src/dialogs/tiff_bmp_tga.rs](crates/ui-egui/src/dialogs/tiff_bmp_tga.rs)
- [crates/ui-egui/src/panels/transparency.rs](crates/ui-egui/src/panels/transparency.rs)

</details>



## Purpose and Scope
This page details the implementation of live raster effects, pattern tiling systems, freeform gradient mesh tessellation, paint resolution management, raster encoders, and soft-proofing workflows within the `vectorcraft-render` and `vectorcraft-effects` crates.

Sources: `[crates/effects/src/lib.rs:1-30]`, `[crates/render/src/fx.rs:1-22]`

---

## 1. Live Effects Implementation (`render/fx.rs` & `effects`)

VectorCraft separates live effects into geometry modifiers and raster filters. Geometry effects rewrite paths prior to rendering, while raster effects (Drop Shadow, Gaussian Blur, Feather, Inner/Outer Glow) rely on raster filter layers.

Because `vello_cpu` filter layers operate strictly in single-threaded contexts, the multithreaded renderer processes each filter layer offscreen on the calling thread. The layer is cropped to its reach and composited back with the corresponding blend mode and opacity.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Drop Shadow Effect"] --> B["Compute Silhouette"]
        B --> C["Offscreen Render Layer"]
        C --> D["Composite Below Object"]
    end
    subgraph "Code Entity Space"
        E["crates/render/fx.rs:has_fx"] --> F["crates/effects/src/lib.rs:raster_effects"]
        F --> G["vello_common::filter_effects::Filter"]
        G --> H["Renderer::with_filters"]
    end
    A -.-> E
    C -.-> G
    D -.-> H
```
*Figure 1: Bridge from Live Effect concepts to `vectorcraft-render` and `vectorcraft-effects` entities.*

Sources: `[crates/effects/src/lib.rs:1-30]`, `[crates/render/src/fx.rs:1-34]`

### Geometry vs. Raster Effects Evaluation
* **Geometry Effects**: Evaluated via `apply_geometry` in stack order [`crates/effects/src/lib.rs:1-10]()` to modify `BezPath` primitives [`[crates/render/src/fx.rs:100-109]()`].
* **Raster Effects**: Described by `RasterFx` and outsets, dictating the bounding inflation bounds (`visual_bounds` and `cull_bounds`) to account for shadows or glows extending past vector silhouettes [`[crates/render/src/fx.rs:120-156]()`].
* **Baking**: For exporters (SVG, PDF) and clipboard operations lacking live effect engines, `bake_appearance` evaluates geometry effects and produces explicit path data or embedded images [`[crates/effects/src/bake.rs:1-14]()`].

Sources: `[crates/effects/src/lib.rs:1-30]`, `[crates/render/src/fx.rs:1-156]`, `[crates/effects/src/bake.rs:1-50]`

---

## 2. Pattern Tiling Pipeline (`render/pattern.rs`)

Pattern fills are rendered as repeating images through super-tiles defined by `PatternDef::period` [`[crates/render/src/pattern.rs:1-12]()`].

```mermaid
graph TD
    subgraph "Code Entity Space"
        PT["crates/render/pattern.rs:set_pattern_paint"] --> RS["crates/render/pattern.rs:raster_scale"]
        RS --> TR["crates/render/pattern.rs:rasterize"]
        TR --> TC["ThreadLocal CACHE PatternCache"]
        TC --> PM["vello_cpu::Pixmap"]
    end
```
*Figure 2: Pattern Tiling and Caching Flow.*

### Tiling Caching & Rasterization
1. **Scale Selection**: `raster_scale` computes a power-of-two device scale capped by `MAX_TILE_PX` (2048 pixels) to minimize frequent re-rasterizations during zooming [`[crates/render/pattern.rs:27-62]()`].
2. **Thread-Local Cache**: `PatternCache` stores tile pixmaps per ink plane (`Ink`) and pattern name, invalidated when art definitions change [`[crates/render/pattern.rs:30-49]()`].
3. **Execution**: `set_pattern_paint` sets up an `ImageSampler` with `Extend::Repeat` and updates the paint transform [`[crates/render/pattern.rs:124-171]()`].

Sources: `[crates/render/src/pattern.rs:1-179]`

---

## 3. Freeform Gradients and Meshes (`render/live.rs`)

Gradient meshes (`GradientMesh`) are handled via tessellation because raster backends lack native mesh shading.

* **Tessellation**: Meshes are broken down into solid-colour quadrilateral sub-patches (`MeshQuad`) [`[crates/render/src/live.rs:7-10]()`].
* **Patch Density Level**: `mesh_level` calculates subdivision counts based on on-screen patch sizing, clamping between 2 and 32 subdivisions per patch [`[crates/render/src/live.rs:76-80]()`].
* **Seam Prevention**: Quads are inflated by half a device pixel along edges to guarantee overlapping boundaries and eliminate antialiasing seams [`[crates/render/src/live.rs:7-10]()`].
* **Caching**: Evaluated live structures and mesh quads are cached via `LiveCache` using `Arc` identity tracking [`[crates/render/src/live.rs:26-44]()`].

Sources: `[crates/render/src/live.rs:1-161]`

---

## 4. Paint Resolution and Raster Settings (`rasterfx.rs`, `png_options.rs`)

Document raster effect properties govern the resolution, color model, and padding margins for exported rasterization passes and PDF effects.

### Raster Settings Configuration (`rasterfx.rs`)
The command `document.rasterEffectsSettings` updates global document parameters:
* **Resolution**: Configured via PPI values (`1.0` to `2400.0`, or presets like `72` screen, `150` medium, `300` high) [`[crates/engine/src/cmd/rasterfx.rs:58-72]()`].
* **Color Model**: Supports document inheritance, RGB, CMYK, Grayscale, and Bitmap modes [`[crates/engine/src/cmd/rasterfx.rs:75-86]()`].
* **Padding (`addAround`)**: Controls extra pixel bounding room around vector content up to `MAX_ADD_AROUND` (`1000` pt) [`[crates/engine/src/cmd/rasterfx.rs:88-91]()`].

Sources: `[crates/engine/src/cmd/rasterfx.rs:1-149]`, `[crates/ui-egui/src/dialogs/png_options.rs:1-141]`

---

## 5. Raster Encoders and Soft-Proofing

Raster export options (PNG, JPEG, WebP, GIF, TIFF, BMP, Targa, and PSD) are driven through UI specifications and format-specific encoder settings [`[crates/ui-egui/src/dialogs/png_options.rs:1-107]()`].

* **Background Options**: Handled as transparent, white, or black fills (`BACKGROUNDS`) [`[crates/ui-egui/src/dialogs/png_options.rs:27-38]()`].
* **Palettes & Quantization**: GIF and PNG-8 exports utilize color reduction strategies, dither profiles (`PaletteOptions`), and matte configurations [`[crates/ui-egui/src/dialogs/png_options.rs:91-102]()`].

Sources: `[crates/ui-egui/src/dialogs/png_options.rs:1-141]`

---

# Page: File Formats: Import and Export

# File Formats: Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/fileio/encode.rs](crates/engine/src/cmd/fileio/encode.rs)
- [crates/engine/src/cmd/fileio/export.rs](crates/engine/src/cmd/fileio/export.rs)
- [crates/engine/src/cmd/fileio/mod.rs](crates/engine/src/cmd/fileio/mod.rs)
- [crates/engine/src/cmd/fileio/tests.rs](crates/engine/src/cmd/fileio/tests.rs)
- [crates/engine/src/tests_file.rs](crates/engine/src/tests_file.rs)
- [crates/mcp/src/tests_fileio.rs](crates/mcp/src/tests_fileio.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)

</details>



The file I/O subsystem governs all data ingestion, serialization, saving, and exporting across desktop, web, CLI, and MCP interfaces in VectorCraft. Centered around `crates/engine/src/cmd/fileio/mod.rs`, the subsystem manages format detection, typed option parsing, atomic writes, and batched export jobs [crates/engine/src/cmd/fileio/mod.rs:1-41]().

---

## Architecture and Format Pipelines

The subsystem translates external file bytes into internal document structures via `document.open` [crates/engine/src/cmd/fileio/mod.rs:77-84]() and serializes or exports active documents via `document.serialize` and `document.export` [crates/engine/src/cmd/fileio/mod.rs:86-93]() and `crates/engine/src/cmd/fileio/export.rs:16-54](). 

### Diagram: Import Pipeline Mapping (Natural Language to Code Entity Space)
```mermaid
graph TD
    A["User Open Request"] --> B["document.open Command"]
    B --> C["load::open (crates/engine/src/cmd/fileio/load.rs)"]
    C --> D["Format Detection (detect)"]
    D --> E["Native VectorCraft File (native_file)"]
    D --> F["SVG Document (import_svg)"]
    D --> G["PDF / AI Document (page_document)"]
    D --> H["Raster Image (raster_image)"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `crates/engine/src/cmd/fileio/mod.rs:42-70`, `crates/engine/src/cmd/fileio/load.rs:1-60`*

### Diagram: Export Pipeline Mapping (Natural Language to Code Entity Space)
```mermaid
graph TD
    A["Export / Serialize Request"] --> B["document.export or document.serialize"]
    B --> C["export::serialize / export (crates/engine/src/cmd/fileio/export.rs)"]
    C --> D["Select Source Document (export_source)"]
    D --> E["Encode All Formats (encode_all)"]
    E --> F["Format Specific Encoders (crates/engine/src/cmd/fileio/encode.rs)"]
    F --> G["Atomic File Writes / Return Base64"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `crates/engine/src/cmd/fileio/export.rs:1-55`, `crates/engine/src/cmd/fileio/encode.rs:1-85`*

---

## 5.1. fileio Command Layer and Export Encoding

The command layer manages native save and load routines, format tables (`FORMATS`), Export for Screens (`document.exportForScreens`), and multi-format serialization. Options are parsed into typed structures like `ArtboardPick` and `RasterOptions` to govern bounds, resolutions, and output scales.

For details, see [fileio Command Layer and Export Encoding](#5.1).

*Sources: `crates/engine/src/cmd/fileio/mod.rs:1-70`, `crates/engine/src/cmd/fileio/encode.rs:20-150`*

---

## 5.2. SVG Import/Export

VectorCraft relies on `vectorcraft-svg` for robust Scalable Vector Graphics workflows. This includes usvg-based import processing, handling CSS styling layers, preserving text fidelity, configuring profiles, and conducting automated roundtrip tests.

For details, see [SVG Import/Export](#5.2).

*Sources: `crates/engine/src/cmd/fileio/load.rs:45-55`, `crates/engine/src/cmd/fileio/svg.rs:1-20`*

---

## 5.3. PDF Subsystem

PDF and Illustrator compatibility (`.pdf`, `.ai`, `.ait`) is implemented via the `krilla` rendering and document engine. The subsystem handles settings, standard profiles, encryption, printer's marks, bleed boxes, layers, and interactive form structures.

For details, see [PDF Subsystem](#5.3).

*Sources: `crates/engine/src/cmd/fileio/pdf.rs:1-30`, `crates/engine/src/cmd/fileio/pdfimport.rs:1-35`*

---

## 5.4. Other Formats: EPS, DXF/CAD, Metafiles, Trace

Interoperability with legacy or specialized vector formats includes PostScript/EPS interpreters, DXF CAD file importers, Windows Metafile (EMF/WMF) scene interpreters, and bitmap trace-to-vector utilities.

For details, see [Other Formats: EPS, DXF/CAD, Metafiles, Trace](#5.4).

*Sources: `crates/engine/src/cmd/fileio/eps.rs:1-20`, `crates/engine/src/cmd/fileio/dxf.rs:1-20`, `crates/engine/src/cmd/fileio/metafile.rs:1-20`*

---

## 5.5. Printing and Prepress

Prepress operations control physical output through print commands, ink separations, color plate generation, overprint attributes, flattener presets for complex transparencies, and professional printer marks.

For details, see [Printing and Prepress](#5.5).

*Sources: `crates/engine/src/cmd/fileio/save.rs:30-65`*

---

# Page: fileio Command Layer and Export Encoding

# fileio Command Layer and Export Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/fileio/encode.rs](crates/engine/src/cmd/fileio/encode.rs)
- [crates/engine/src/cmd/fileio/export.rs](crates/engine/src/cmd/fileio/export.rs)
- [crates/engine/src/cmd/fileio/load.rs](crates/engine/src/cmd/fileio/load.rs)
- [crates/engine/src/cmd/fileio/mod.rs](crates/engine/src/cmd/fileio/mod.rs)
- [crates/engine/src/cmd/fileio/native.rs](crates/engine/src/cmd/fileio/native.rs)
- [crates/engine/src/cmd/fileio/save.rs](crates/engine/src/cmd/fileio/save.rs)
- [crates/engine/src/cmd/fileio/screens.rs](crates/engine/src/cmd/fileio/screens.rs)
- [crates/engine/src/cmd/fileio/tests.rs](crates/engine/src/cmd/fileio/tests.rs)
- [crates/engine/src/cmd/fileio/tests_screens.rs](crates/engine/src/cmd/fileio/tests_screens.rs)
- [crates/engine/src/tests_file.rs](crates/engine/src/tests_file.rs)
- [crates/engine/src/tests_save.rs](crates/engine/src/tests_save.rs)
- [crates/engine/tests/import_fuzz.rs](crates/engine/tests/import_fuzz.rs)
- [crates/format/src/lib.rs](crates/format/src/lib.rs)
- [crates/mcp/src/tests_fileio.rs](crates/mcp/src/tests_fileio.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)
- [crates/ui-egui/src/dialogs/tests_screens.rs](crates/ui-egui/src/dialogs/tests_screens.rs)
- [crates/ui-egui/src/tests_save.rs](crates/ui-egui/src/tests_save.rs)

</details>



## Purpose and Scope

This document specifies the internal architecture of the `fileio` subsystem within `vectorcraft-engine` (`crates/engine/src/cmd/fileio/`) and its integration with native serialization (`crates/format/`), export encoding (`crates/engine/src/cmd/fileio/encode.rs`), screens export (`crates/engine/src/cmd/fileio/screens.rs`), and robustness testing (`crates/engine/tests/import_fuzz.rs`). The `fileio` layer exposes command handlers for document opening, serialization, exporting, and native storage across all frontends (desktop, web, CLI, and MCP).

Sources: `crates/engine/src/cmd/fileio/mod.rs:1-41()`, `crates/format/src/lib.rs:1-28()`

---

## Command Layer Architecture

The command layer exposes atomic engine operations mapped to JSON-RPC specs. The core command entry points are registered in `vectorcraft-engine` and handled through `fileio` modules:

| Command ID | Handler Function | Description |
| :--- | :--- | :--- |
| `document.open` | `load::open` | Opens any readable format (native, SVG, PDF, AI, DXF, raster images, metafiles) [crates/engine/src/cmd/fileio/mod.rs:76-84]() |
| `document.serialize` | `export::serialize` | Serializes active document to text/base64 payload given a format [crates/engine/src/cmd/fileio/mod.rs:85-93]() |
| `document.export` | `export::export` | Exports document to disk given target path and format [crates/engine/src/cmd/fileio/export.rs:46-54]() |
| `document.exportForScreens` | `screens::export` | Batch exports artboards/assets across scale and format matrices [crates/engine/src/cmd/fileio/screens.rs:1-6()` |

```mermaid
graph TD
    Client["Client Request"] --> Engine["Session::execute"]
    Engine --> Dispatch{"Command ID"}
    Dispatch -->|"document.open"| Open["load::open\ncrate::fileio::load"]
    Dispatch -->|"document.serialize"| Serialize["export::serialize\ncrate::fileio::export"]
    Dispatch -->|"document.export"| Export["export::export\ncrate::fileio::export"]
    Dispatch -->|"document.exportForScreens"| Screens["screens::export\ncrate::fileio::screens"]
    Open --> Detect["load::detect\ncrate::fileio::load"]
    Serialize --> Encode["encode::encode_all\ncrate::fileio::encode"]
    Export --> Encode
    Screens --> Encode
```
*Figure 1: File I/O Command Execution and Dispatch Pipeline.*

Sources: `crates/engine/src/cmd/fileio/mod.rs:74-93()`, `crates/engine/src/cmd/fileio/load.rs:49-80()`

---

## Format & Encoded Structs

Export encoding translates internal document nodes into target file payloads via `Encoded` and `ArtboardPick`.

### ArtboardPick and RasterOptions

`ArtboardPick` resolves artboard selections based on user-supplied parameters (`range`, `artboards`, or `artboard`) [crates/engine/src/cmd/fileio/encode.rs:28-34](). `RasterOptions` deserializes configuration for bitmap output formats (PNG, JPEG, WebP, TGA, TIFF, BMP) [crates/engine/src/cmd/fileio/encode.rs:142-150]().

```rust
pub struct ArtboardPick {
    pub artboard: Option<usize>,
    pub artboards: Option<Vec<usize>>,
    pub range: Option<String>,
}
```
*Reference: `crates/engine/src/cmd/fileio/encode.rs:28-34`*

### Encoded Output Payload

The `Encoded` struct aggregates raw byte buffers per artboard, linked asset dependencies, and warning logs generated during transformation:

```rust
pub struct Encoded {
    pub files: Vec<(Option<usize>, Vec<u8>)>,
    pub linked: Vec<vectorcraft_svg::LinkedImage>,
    pub maps: Vec<imagemap::Map>,
    pub warnings: Vec<String>,
    pub joiner: Option<&'static str>,
}
```
*Reference: `crates/engine/src/cmd/fileio/encode.rs:69-81`*

Sources: `crates/engine/src/cmd/fileio/encode.rs:28-81()`, `crates/engine/src/cmd/fileio/encode.rs:142-150()`

---

## Native Save/Load Subsystem

Native `.vectorcraft` (and legacy `.drawcraft`) files utilize gzip-compressed or uncompressed UTF-8 JSON structures (`crates/format/src/lib.rs:1-12()`).

```mermaid
graph TD
    Doc["Document Model\nvectorcraft_doc::Document"] --> SaveOpt["SaveOptions\nvectorcraft_format::SaveOptions"]
    SaveOpt --> VersionCheck["SaveOptions::check()\nVERSION = 3"]
    VersionCheck --> SerializeJSON["serde_json::to_string"]
    SerializeJSON --> Compress{"compress == true?"}
    Compress -->|Yes| Gzip["Gzip Encode (flate2)"]
    Compress -->|No| Plain["Raw JSON Bytes"]
    Gzip --> WriteAtomic["write_atomic()\nTemporary file rename"]
    Plain --> WriteAtomic
```
*Figure 2: Native Document Serialization and Atomic Write Pipeline.*

### Save Options & Versioning

`SaveOptions` manages serialization attributes including pretty-printing, gzip compression, schema versioning, embedded previews, embedded ICC profiles (`ICC_MIME`), and optional PDF compatibility [crates/format/src/lib.rs:109-124]().

```rust
pub struct SaveOptions {
    pub pretty: bool,
    pub compress: bool,
    pub version: u32,
    pub preview: Option<Vec<u8>>,
    pub include_linked: bool,
    pub profiles: BTreeMap<String, Vec<u8>>,
    pub pdf: Option<Vec<u8>>,
}
```
*Reference: `crates/format/src/lib.rs:109-124`*

Sources: `crates/format/src/lib.rs:1-124()`, `crates/engine/src/cmd/fileio/native.rs:1-50()`

---

## Export for Screens Subsystem

`document.exportForScreens` coordinates multi-resolution batch exports (`crates/engine/src/cmd/fileio/screens.rs:1-6()`). The engine parses target scaling definitions via `ScreenSize`:

```rust
pub enum ScreenSize {
    Scale(f64),
    Ppi(f64),
    Width(f64),
    Height(f64),
}
```
*Reference: `crates/engine/src/cmd/fileio/screens.rs:24-33`*

Preset configurations such as `"mobile"` and `"density"` populate format rows automatically [crates/engine/src/cmd/fileio/screens.rs:118-135](). Files are written hierarchically into sub-folders corresponding to their scale factor (e.g., `1x`, `2x`, `hdpi`) using `write_encoded` or `write_file`.

Sources: `crates/engine/src/cmd/fileio/screens.rs:1-135()`

---

## Robustness and Fuzz Testing

To guarantee that untrusted inputs (garbled byte sequences, truncated SVG/PDF structures, malformed DXF files, or corrupted swatch libraries) never panic the application, the test suite implements extensive property-based fuzz tests (`crates/engine/tests/import_fuzz.rs:1-10()`).

```rust
fn survive(what: &str, import: impl FnOnce() -> Option<Document>) -> Result<(), TestCaseError> {
    let r = catch_quiet(|| {
        if let Some(d) = import() {
            let mut r = vectorcraft_render::Renderer::new();
            if let Some(ab) = d.artboards.first() {
                let scale = (256.0 / ab.rect.width().max(ab.rect.height()).max(1.0)).min(1.0);
                if vectorcraft_render::raster_size(ab.rect, scale).is_ok() {
                    let _ = r.render_region(&d, ab.rect, scale, true).to_png();
                }
            }
            let _ = vectorcraft_svg::export(&d, &vectorcraft_svg::ExportOptions::default());
            let _ = vectorcraft_engine::export_pdf(&d, &vectorcraft_pdf::PdfOptions::default());
            let _ = vectorcraft_format::save_file(&d);
        }
    });
    r.map_err(|msg| TestCaseError::fail(format!("{what}: panicked: {msg}")))
}
```
*Reference: `crates/engine/tests/import_fuzz.rs:28-45`*

If an input document is successfully parsed or recovered, `survive` forces an end-to-end execution path through rendering (`Renderer::render_region`), SVG export (`vectorcraft_svg::export`), PDF export (`vectorcraft_engine::export_pdf`), and native serialization (`vectorcraft_format::save_file`).

Sources: `crates/engine/tests/import_fuzz.rs:1-45()`

---

# Page: SVG Import/Export

# SVG Import/Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/css.rs](crates/engine/src/cmd/css.rs)
- [crates/engine/src/cmd/fileio/svg.rs](crates/engine/src/cmd/fileio/svg.rs)
- [crates/engine/src/cmd/fileio/tests_svg.rs](crates/engine/src/cmd/fileio/tests_svg.rs)
- [crates/engine/src/cmd/fileio/tests_svgimport.rs](crates/engine/src/cmd/fileio/tests_svgimport.rs)
- [crates/engine/src/tests_css.rs](crates/engine/src/tests_css.rs)
- [crates/svg/Cargo.toml](crates/svg/Cargo.toml)
- [crates/svg/src/css.rs](crates/svg/src/css.rs)
- [crates/svg/src/export.rs](crates/svg/src/export.rs)
- [crates/svg/src/import.rs](crates/svg/src/import.rs)
- [crates/svg/src/import/css.rs](crates/svg/src/import/css.rs)
- [crates/svg/src/import/files.rs](crates/svg/src/import/files.rs)
- [crates/svg/src/import/spread.rs](crates/svg/src/import/spread.rs)
- [crates/svg/src/import/text.rs](crates/svg/src/import/text.rs)
- [crates/svg/src/import/vector_effect.rs](crates/svg/src/import/vector_effect.rs)
- [crates/svg/src/lib.rs](crates/svg/src/lib.rs)
- [crates/svg/tests/css_rules.rs](crates/svg/tests/css_rules.rs)
- [crates/svg/tests/font_weights.rs](crates/svg/tests/font_weights.rs)
- [crates/svg/tests/import_details.rs](crates/svg/tests/import_details.rs)
- [crates/svg/tests/import_text.rs](crates/svg/tests/import_text.rs)
- [crates/svg/tests/non_scaling_stroke.rs](crates/svg/tests/non_scaling_stroke.rs)
- [crates/svg/tests/roundtrip.rs](crates/svg/tests/roundtrip.rs)
- [crates/svg/tests/text_paint_order.rs](crates/svg/tests/text_paint_order.rs)
- [crates/ui-egui/src/dialogs/svg_options.rs](crates/ui-egui/src/dialogs/svg_options.rs)
- [crates/ui-egui/src/tests_svg.rs](crates/ui-egui/src/tests_svg.rs)

</details>



## Purpose and Scope
The `vectorcraft-svg` crate (`crates/svg/`) provides robust SVG 1.1 and SVG Tiny 1.2 import and export pipelines for VectorCraft. It handles custom serialization options, multiple styling profiles (`Styling`), object ID generation strategies (`ObjectIds`), CSS rule extraction, text fidelity via a dedicated XML-based text prepass for `usvg`, and specialized handling of vector primitives, gradients, masks, filters, and native editing metadata embedding (`preserveEditing`).

---

## SVG Export Pipeline and Options

The export system converts the internal document tree (`Document`) into standard-compliant SVG text output (`Output`). 

### Key Export Flow
1. **Live Effects Baking**: Prior to writing, live geometry effects (such as `Roughen`, `Warp`, `Offset Path`, or live `Pathfinder`) are evaluated and baked into concrete paths using `vectorcraft_effects::bake_document()` [crates/svg/src/export.rs:25-27]().
2. **ID Strategy Application**: Depending on `ObjectIds`, names and IDs are assigned. For `ObjectIds::Unique`, a two-pass write generates a content hash via `fnv1a` to produce unique prefixed IDs (`u{hash}-`) across the entire file [crates/svg/src/export.rs:28-36]().
3. **Serialization Generation**: The custom `Writer` struct visits layers, artboards, definitions (`<defs>`), styles, and body elements, outputting attributes, inline styles, or internal CSS classes based on the requested `Styling` mode [crates/svg/src/export.rs:38-152]().

```mermaid
graph TD
    subcode["Export Execution Flow"]
    Doc["vectorcraft_doc::Document"] --> Bake["vectorcraft_effects::bake_document"]
    Bake --> OptCheck["ObjectIds::Unique Check"]
    OptCheck -->|Unique| HashPass["fnv1a Content Hash Generation"]
    HashPass --> Write["Writer::write (svg/src/export.rs)"]
    OptCheck -->|Standard| Write
    Write --> OutputGen["vectorcraft_svg::Output"]

    classDef default stroke:#000,fill:none;
```
*Sources: [crates/svg/src/export.rs:24-36](), [crates/svg/src/lib.rs:1-15]*

### Export Options Configuration
Export behavior is controlled by `ExportOptions` (exposed to the command engine via `crates/engine/src/cmd/fileio/svg.rs` and the UI via `crates/ui-egui/src/dialogs/svg_options.rs`). Key parameters include:
* **`styling`**: Choices include `PresentationAttributes`, `InlineStyle`, `StyleEntities` (using DOCTYPE entity declarations), and `InternalCss` (classes inside `<style>`) [crates/svg/src/lib.rs:92-108]().
* **`objectIds`**: Controls ID generation via `ObjectIds::LayerNames`, `ObjectIds::Minimal`, or `ObjectIds::Unique` [crates/svg/src/lib.rs:114-120]() [crates/svg/src/export.rs:28-36]().
* **`preserveEditing`**: Embeds the native VectorCraft binary serialization inside an SVG `<metadata>` block for lossless roundtrip [crates/svg/src/export.rs:141-143]() [crates/engine/src/cmd/fileio/tests_svg.rs:132-137]().

*Sources: [crates/svg/src/export.rs:1-36](), [crates/svg/src/lib.rs:92-120](), [crates/ui-egui/src/dialogs/svg_options.rs:73-80](), [crates/engine/src/cmd/fileio/svg.rs:14-99]*

---

## SVG Import Pipeline and Text Prepass

Importing SVG documents relies on `usvg` combined with a pre-processing XML pass (`text::prepare`) to maintain text fidelity.

### Import Data Flow
1. **XML Pre-pass**: `text::prepare()` analyzes `<text>`, `<tspan>`, and `<textPath>` elements using `roxmltree` [crates/svg/src/import.rs:30-37]() [crates/svg/src/import/text.rs:1-18](). It replaces text nodes with placeholder `<g>` marker rectangles so that `usvg` preserves their z-order, clip paths, masks, filters, and `<use>` instances [crates/svg/src/import/text.rs:1-11]().
2. **`usvg` Parsing**: The cleaned SVG string is parsed into an `usvg::Tree` utilizing root unit calculation (`RootUnits::of`) to properly map physical units (`in`, `cm`, `mm`, `pt`) and viewport scales [crates/svg/src/import.rs:33-47]().
3. **Document Construction**: The `Importer` converts the normalized `usvg` nodes into VectorCraft `Node` trees, mapping layers, paths, groups, clips, masks, and resolving the placeholder text nodes back into live `TextObject` structures [crates/svg/src/import.rs:52-123]() [crates/svg/src/import/text.rs:139-162]().

```mermaid
graph TD
    subcode["Import Processing Pipeline"]
    RawSVG["Raw SVG String"] --> Prepass["text::prepare (import/text.rs)"]
    Prepass --> CleanSVG["Sanitized XML Source"]
    CleanSVG --> ParseXML["roxmltree::Document::parse"]
    ParseXML --> RootUnits["RootUnits::of (Calculation)"]
    RootUnits --> UsvgTree["usvg::Tree::from_str"]
    UsvgTree --> Importer["Importer struct (import.rs)"]
    Importer --> DocBuild["vectorcraft_doc::Document"]

    classDef default stroke:#000,fill:none;
```
*Sources: [crates/svg/src/import.rs:30-123](), [crates/svg/src/import/text.rs:1-18]*

*Sources: [crates/svg/src/import.rs:1-123](), [crates/svg/src/import/text.rs:1-162]*

---

## CSS Handling and Typography

The `crates/svg/src/css.rs` module manages CSS serialization for SVG style attributes/sheets as well as the CSS properties panel interface (`css_rules`) [crates/svg/src/css.rs:1-16]().

### Typography and Font Properties
* **Font Descriptors**: `font_descriptor()` extracts font weight (clamped to 100–900 integer values or standard CSS names like `bold`) and italic state from `CharStyle` [crates/svg/src/css.rs:67-72]() [crates/svg/tests/font_weights.rs:43-62]().
* **Font Properties & Spacing**: `font_props()` and `type_props()` generate rules for `font-family`, `font-size`, `letter-spacing`, `font-kerning`, `text-decoration`, and `font-feature-settings` [crates/svg/src/css.rs:77-124]().
* **Units**: `CssUnits` supports outputting lengths in pixels (`px`), points (`pt`), millimeters (`mm`), centimeters (`cm`), or inches (`in`) [crates/svg/src/css.rs:141-176]().

*Sources: [crates/svg/src/css.rs:1-176](), [crates/svg/tests/font_weights.rs:1-79]*

---

## Roundtrip Testing and Quality Gates

Comprehensive integration tests in `crates/svg/tests/roundtrip.rs` and related test modules ensure structural, geometrical, and stylistic fidelity across export and import passes.

### Notable Test Suites
* **`rect_roundtrip_bounds_and_colours`**: Validates shape boundaries, hex fill/stroke colors, and stroke width precision [crates/svg/tests/roundtrip.rs:51-63]().
* **`clip_group_roundtrip` & `compound_evenodd_roundtrip`**: Verifies complex clip paths and even-odd compound path structures are perfectly preserved [crates/svg/tests/roundtrip.rs:118-158]().
* **`font_weights`**: Tests numeric CSS font weights (e.g., 300 for Light, 600 for Semibold) and roundtrip font face recovery [crates/svg/tests/font_weights.rs:1-78]().
* **`text_paint_order`**: Ensures `paint-order="stroke"` attributes correctly translate to underlying stroke layers rendered beneath text characters [crates/svg/tests/text_paint_order.rs:1-96]().

*Sources: [crates/svg/tests/roundtrip.rs:1-159](), [crates/svg/tests/font_weights.rs:1-78](), [crates/svg/tests/text_paint_order.rs:1-97]*

---

# Page: PDF Subsystem

# PDF Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/marks.rs](crates/doc/src/marks.rs)
- [crates/engine/src/cmd/fileio/pdf.rs](crates/engine/src/cmd/fileio/pdf.rs)
- [crates/engine/src/cmd/fileio/pdfimport.rs](crates/engine/src/cmd/fileio/pdfimport.rs)
- [crates/engine/src/cmd/fileio/tests_pdf.rs](crates/engine/src/cmd/fileio/tests_pdf.rs)
- [crates/engine/src/cmd/fileio/tests_pdffidelity.rs](crates/engine/src/cmd/fileio/tests_pdffidelity.rs)
- [crates/engine/src/cmd/fileio/tests_pdfimport.rs](crates/engine/src/cmd/fileio/tests_pdfimport.rs)
- [crates/engine/src/cmd/fileio/tests_pdflayers.rs](crates/engine/src/cmd/fileio/tests_pdflayers.rs)
- [crates/engine/src/cmd/fileio/tests_pdfoutput.rs](crates/engine/src/cmd/fileio/tests_pdfoutput.rs)
- [crates/engine/src/tests_pdfmarks.rs](crates/engine/src/tests_pdfmarks.rs)
- [crates/pdf/Cargo.toml](crates/pdf/Cargo.toml)
- [crates/pdf/src/encrypt.rs](crates/pdf/src/encrypt.rs)
- [crates/pdf/src/export.rs](crates/pdf/src/export.rs)
- [crates/pdf/src/forms.rs](crates/pdf/src/forms.rs)
- [crates/pdf/src/import.rs](crates/pdf/src/import.rs)
- [crates/pdf/src/import_scan.rs](crates/pdf/src/import_scan.rs)
- [crates/pdf/src/lab_spot.rs](crates/pdf/src/lab_spot.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/marks.rs](crates/pdf/src/marks.rs)
- [crates/pdf/src/pages.rs](crates/pdf/src/pages.rs)
- [crates/pdf/src/patch.rs](crates/pdf/src/patch.rs)
- [crates/pdf/src/settings.rs](crates/pdf/src/settings.rs)
- [crates/pdf/src/tests_import_layers.rs](crates/pdf/src/tests_import_layers.rs)
- [crates/pdf/src/tests_import_options.rs](crates/pdf/src/tests_import_options.rs)
- [crates/pdf/src/tests_layers.rs](crates/pdf/src/tests_layers.rs)
- [crates/pdf/src/tests_marks.rs](crates/pdf/src/tests_marks.rs)
- [crates/pdf/src/tests_realtext.rs](crates/pdf/src/tests_realtext.rs)
- [crates/pdf/src/tests_settings.rs](crates/pdf/src/tests_settings.rs)
- [crates/testkit/src/pdf.rs](crates/testkit/src/pdf.rs)
- [crates/ui-egui/src/dialogs/save_pdf.rs](crates/ui-egui/src/dialogs/save_pdf.rs)
- [crates/ui-egui/src/tests_pdfoutput.rs](crates/ui-egui/src/tests_pdfoutput.rs)

</details>



### Purpose and Scope

The PDF subsystem in VectorCraft provides robust, standards-compliant import and export of PDF and Adobe Illustrator (`.ai`) files. It bridges the internal vector document model (`Document`, `Node`, `Artboard`) with external PDF specifications using `krilla` for PDF generation and `hayro-interpret` for PDF parsing. The subsystem handles complex graphic features such as vector paths, strokes, fills, gradients, pattern swatches, typography, transparency groups, optional content groups (layers), spot colors, printer's marks, bleed boxes, encryption, and archival/prepress standards (PDF/A and PDF/X).

Sources: `crates/pdf/src/lib.rs:1-41`(), `crates/pdf/src/export.rs:1-35`(), `crates/pdf/src/import.rs:1-40`()

---

## 1. PDF Export Pipeline and `krilla` Integration

The export engine translates a VectorCraft `Document` into a multi-page PDF where each artboard becomes a separate page. The primary entry point is `export` and `export_with_report`, which coordinate the serialization pipeline [crates/pdf/src/export.rs:33-100]().

```mermaid
graph TD
    subgraph NaturalSpace ["Natural Language Space"]
        Doc["VectorCraft Document"]
        Settings["Save PDF Options"]
    end

    subgraph CodeSpace ["Code Entity Space"]
        ExportFunc["vectorcraft_pdf::export_with_report"]
        Bake["vectorcraft_effects::bake_document"]
        PagesFn["vectorcraft_pdf::export::pages"]
        WriterStruct["vectorcraft_pdf::export::Writer"]
        ExporterStruct["vectorcraft_pdf::export::Exporter"]
        KrillaDoc["krilla::Document"]
    end

    Doc --> ExportFunc
    Settings --> ExportFunc
    ExportFunc --> Bake
    Bake --> PagesFn
    PagesFn --> WriterStruct
    WriterStruct --> ExporterStruct
    ExporterStruct --> KrillaDoc

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: High-level mapping from document structures to `krilla` document construction.*

Sources: `crates/pdf/src/export.rs:33-100]()`, `crates/pdf/src/lib.rs:79-94`()

The export execution flow follows these key steps:
1. **Effect Baking**: Live geometry effects are evaluated and baked via `vectorcraft_effects::bake_document(doc)` [crates/pdf/src/export.rs:43-44]().
2. **Artboard & Page Resolution**: `pages()` maps selected artboard indices to `PageBoxes`, accounting for media boxes, bleed boxes, and trim boxes [crates/pdf/src/export.rs:102-115]().
3. **Writer Initialization**: A `Writer` is instantiated with metadata, document configuration, and output intent [crates/pdf/src/export.rs:50](). If `preserve_editing` is enabled, the native `.vectorcraft` document bytes are embedded as an associated file [crates/pdf/src/export.rs:53-55]().
4. **Drawing Sheets**: An `Exporter` walks the document nodes mirroring the rendering tree, mapping paths, text outlines, images, and transparency groups onto `krilla` surfaces [crates/pdf/src/export.rs:60-91]().

Sources: `crates/pdf/src/export.rs:39-99]()`

---

## 2. Settings, Standards, and Validation (`PdfSettings`)

The `PdfSettings` struct represents the complete configuration model for PDF generation, corresponding directly to the options available in the Save PDF dialog [crates/pdf/src/lib.rs:16-18](), `crates/pdf/src/settings.rs:1-516`().

```mermaid
graph TD
    subgraph NaturalSpace ["Natural Language Space"]
        UI["Save PDF Dialog"]
        UserPreset["PDF Presets"]
    end

    subgraph CodeSpace ["Code Entity Space"]
        SettingsStruct["vectorcraft_pdf::PdfSettings"]
        StandardEnum["vectorcraft_pdf::Standard"]
        CompatEnum["vectorcraft_pdf::Compatibility"]
        CheckFn["PdfSettings::check"]
        WarningsFn["PdfSettings::warnings"]
    end

    UI --> SettingsStruct
    UserPreset --> SettingsStruct
    SettingsStruct --> CheckFn
    SettingsStruct --> WarningsFn
    StandardEnum --> CheckFn
    CompatEnum --> CheckFn

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Validation and settings resolution architecture.*

### Supported Standards and Compatibility
- **`Standard`**: Governs compliance profiles (`None`, `PdfA2b`, `PdfX1a`, `PdfX3`, `PdfX4`) [crates/pdf/src/settings.rs:60-69](). Each standard enforces specific PDF version constraints via `Standard::allows()` and `Standard::version()` [crates/pdf/src/settings.rs:70-92]().
- **`Compatibility`**: Controls the PDF header version (`1.3` through `2.0`) [crates/pdf/src/settings.rs:94-105](). `Compatibility::has_layers()` determines whether optional content groups (layers) can be written [crates/pdf/src/settings.rs:107-112]().
- **Validation**: `PdfSettings::check()` validates settings constraints (e.g., ensuring PDF/A or PDF/X standards do not conflict with password encryption or unsupported compatibility versions) [crates/pdf/src/settings.rs:53-132]().
- **Warnings**: `PdfSettings::warnings()` generates non-fatal warnings for features requested that are either approximated or not yet applied by the writer [crates/pdf/src/settings.rs:143-150]().

Sources: `crates/pdf/src/settings.rs:1-132]()`, `crates/pdf/src/tests_settings.rs:53-116()`

---

## 3. Encryption and Security Subsystem

PDF security and password protection are implemented in `crates/pdf/src/encrypt.rs` [crates/pdf/src/encrypt.rs:1-44](). The subsystem supports encryption algorithms mapped to the target PDF compatibility version via `Encryption` [crates/pdf/src/encrypt.rs:24-44]().

| Compatibility Version | Encryption Algorithm | Standard Security Handler Revision |
|-----------------------|---------------------|-----------------------------------|
| PDF 1.3               | 40-bit RC4          | Revision 2 [crates/pdf/src/encrypt.rs:37-48]() |
| PDF 1.4 – 1.5         | 128-bit RC4         | Revision 3 / 4 [crates/pdf/src/encrypt.rs:39-52]() |
| PDF 1.6               | 128-bit AES         | Revision 4 [crates/pdf/src/encrypt.rs:40-52]() |
| PDF 1.7 – 2.0         | 256-bit AES         | Revision 6 [crates/pdf/src/encrypt.rs:41-54]() |

### Security Settings and Permissions
`SecuritySettings` defines user/owner passwords and access permissions (printing, document changes, content copying, screen reader access) [crates/pdf/src/encrypt.rs:62-102](). `SecuritySettings::check()` prohibits encryption when strict archival/prepress standards (`Standard::PdfA2b`, `Standard::PdfX1a`, etc.) are active [crates/pdf/src/encrypt.rs:106-132]().

Sources: `crates/pdf/src/encrypt.rs:24-132]()`

---

## 4. PDF Import Pipeline and `hayro-interpret` Integration

The import subsystem parses PDF and `.ai` files into VectorCraft `Document` instances using `hayro-interpret` [crates/pdf/src/import.rs:1-40]().

```mermaid
graph TD
    Bytes["PDF Bytes"] --> Open["vectorcraft_pdf::pages::open"]
    Open --> Scan["vectorcraft_pdf::import_scan::scan_page"]
    Scan --> Interpret["hayro_interpret::interpret_page"]
    Interpret --> Builder["vectorcraft_pdf::import::Builder"]
    Builder --> Doc["vectorcraft_doc::Document"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Data flow for PDF import conversion.*

### Key Import Mechanics
- **Optional Content Groups (OCGs)**: When `ImportOptions::layers` is true, PDF layers are converted into VectorCraft document layers, respecting visibility, print state, and lock properties [crates/pdf/src/import.rs:53-68]().
- **Text Handling**: `TextAs` controls whether text is imported as native editable point type (`TextAs::Text`) or converted into glyph outline paths (`TextAs::Outlines`) [crates/pdf/src/lib.rs:131-139](), [crates/pdf/src/import.rs:29-30]().
- **Color & Swatches**: Color spaces (CMYK, Gray, RGB) and spot inks (`Separation`, `DeviceN`) are mapped to VectorCraft swatch groups and tint values [crates/pdf/src/import.rs:22]().

Sources: `crates/pdf/src/lib.rs:23-34](), [crates/pdf/src/import.rs:50-151]()`

---

## 5. Command Layer and UI Integration

The PDF subsystem integrates into the engine command dispatcher and the egui user interface through dedicated command modules and dialog specs.

- **Commands**: `document.exportPdf`, `document.pdfInfo`, and `document.pdfSettings` manage PDF export execution and parameter inspection [crates/engine/src/cmd/fileio/pdf.rs:18-111](), [crates/engine/src/cmd/fileio/pdfimport.rs:135-153]().
- **Save PDF Dialog**: Implemented in `crates/ui-egui/src/dialogs/save_pdf.rs`, the dialog provides form bindings across General, Compression, Marks and Bleeds, Output, Advanced, Security, and Summary sections [crates/ui-egui/src/dialogs/save_pdf.rs:1-50](). It supports preset management via `pdf.preset.save` and `pdf.preset.list`.

Sources: `crates/engine/src/cmd/fileio/pdf.rs:1-111](), [crates/ui-egui/src/dialogs/save_pdf.rs:1-92]()`

---

# Page: Other Formats: EPS, DXF/CAD, Metafiles, Trace

# Other Formats: EPS, DXF/CAD, Metafiles, Trace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cad/src/import.rs](crates/cad/src/import.rs)
- [crates/cad/src/import/build.rs](crates/cad/src/import/build.rs)
- [crates/cad/src/import/curve.rs](crates/cad/src/import/curve.rs)
- [crates/cad/src/import/entity.rs](crates/cad/src/import/entity.rs)
- [crates/cad/src/import/reader.rs](crates/cad/src/import/reader.rs)
- [crates/cad/src/import/tests.rs](crates/cad/src/import/tests.rs)
- [crates/cad/src/import/text.rs](crates/cad/src/import/text.rs)
- [crates/cad/src/scene.rs](crates/cad/src/scene.rs)
- [crates/effects/src/live.rs](crates/effects/src/live.rs)
- [crates/engine/src/cmd/fileio/dxf.rs](crates/engine/src/cmd/fileio/dxf.rs)
- [crates/engine/src/cmd/fileio/dxfimport.rs](crates/engine/src/cmd/fileio/dxfimport.rs)
- [crates/engine/src/cmd/fileio/eps.rs](crates/engine/src/cmd/fileio/eps.rs)
- [crates/engine/src/cmd/wand.rs](crates/engine/src/cmd/wand.rs)
- [crates/engine/src/tests_printps.rs](crates/engine/src/tests_printps.rs)
- [crates/eps/src/import/data.rs](crates/eps/src/import/data.rs)
- [crates/eps/src/import/graphics.rs](crates/eps/src/import/graphics.rs)
- [crates/eps/src/import/interp.rs](crates/eps/src/import/interp.rs)
- [crates/eps/src/import/mod.rs](crates/eps/src/import/mod.rs)
- [crates/eps/src/import/obj.rs](crates/eps/src/import/obj.rs)
- [crates/eps/src/import/tests.rs](crates/eps/src/import/tests.rs)
- [crates/eps/src/import/text.rs](crates/eps/src/import/text.rs)
- [crates/eps/src/lib.rs](crates/eps/src/lib.rs)
- [crates/eps/src/print/mod.rs](crates/eps/src/print/mod.rs)
- [crates/eps/src/print/tests.rs](crates/eps/src/print/tests.rs)
- [crates/eps/src/scene.rs](crates/eps/src/scene.rs)
- [crates/eps/src/tiff.rs](crates/eps/src/tiff.rs)
- [crates/metafile/src/scene.rs](crates/metafile/src/scene.rs)
- [crates/tools/src/xform/wand.rs](crates/tools/src/xform/wand.rs)
- [crates/ui-egui/src/panels/image_trace.rs](crates/ui-egui/src/panels/image_trace.rs)
- [crates/ui-egui/src/panels/magic_wand.rs](crates/ui-egui/src/panels/magic_wand.rs)

</details>



This page details the implementation, data flow, and architectural components responsible for handling alternative file formats and raster vectorization within VectorCraft. This encompasses the clean-room PostScript/EPS interpreter and printing subsystem (`crates/eps`), the DXF/CAD vector importer (`crates/cad`), metafile support (EMF/WMF scenes in `crates/metafile`), and the image trace vectorization pipeline (`crates/ui-egui` and related engine hooks).

---

## 1. EPS Import and PostScript Engine

VectorCraft includes a clean-room PostScript and Encapsulated PostScript (EPS) interpreter located in `crates/eps`. Rather than relying on an external C library (such as Ghostscript), the interpreter parses DSC (Document Structuring Conventions) comments, evaluates operators on an operand and dictionary stack, manages a graphics state (`GState`), and converts drawing instructions directly into document nodes (`Out`).

```mermaid
graph TD
    A["File Bytes"] --> B["Dsc::read crates/eps/src/import/mod.rs:75-112"]
    B --> C["Interp::new crates/eps/src/import/interp.rs:71-113"]
    C --> D["Interp::run crates/eps/src/import/interp.rs:116-124"]
    D --> E["Graphics Operations GState crates/eps/src/import/graphics.rs:90-138"]
    E --> F["Out::push crates/eps/src/import/graphics.rs:194-197"]
    F --> G["Imported Document crates/eps/src/import/mod.rs:48-55"]
    
    subgraph Fallback ["Preview Fallback"]
        A -.-> H["palette_rgba / tiff crates/eps/src/tiff.rs:107-161"]
        H -.-> G
    end
```
*Sources: `[crates/eps/src/import/mod.rs:48-165]()`, `[crates/eps/src/import/interp.rs:32-124]`, `[crates/eps/src/import/graphics.rs:90-197]`, `[crates/eps/src/tiff.rs:107-161]()`*

### Core Components and Data Flow

*   **`Dsc` (Document Structuring Conventions):** Scans the initial and trailing portions of the byte stream to extract `%%BoundingBox` or `%%HiResBoundingBox` values and page counts (`[crates/eps/src/import/mod.rs:57-112]()`).
*   **`Interp`:** Maintains the operand stack (`stack`), dictionary stacks (`dicts`), font directories (`fonts`), and resource instances (`[crates/eps/src/import/interp.rs:32-113]()`). It enforces safety bounds such as `MAX_OPS`, `MAX_STACK`, and `MAX_MEMORY` to prevent infinite loops or memory exhaustion.
*   **`GState` & `Out`:** Tracks the current transformation matrix (`ctm`), color space, path construction, clipping stacks, and linewidth parameters (`[crates/eps/src/import/graphics.rs:90-163]()`). Drawn paths are accumulated into `Out`, mapping PostScript coordinates to VectorCraft document space (`[crates/eps/src/import/mod.rs:137-138]()`).
*   **Preview Fallback:** If the PostScript program fails to execute or contains unknown unsupported operators, the interpreter falls back to decoding embedded TIFF previews (`[crates/eps/src/import/mod.rs:150-153]`, `[crates/eps/src/tiff.rs:107-161]()`).

Sources: `[crates/eps/src/import/mod.rs:48-165]`, `[crates/eps/src/import/interp.rs:32-113]`, `[crates/eps/src/import/graphics.rs:90-163]`, `[crates/eps/src/tiff.rs:107-161]()`

---

## 2. CAD / DXF Importer

The `crates/cad` crate implements a robust DXF (Drawing Interchange Format) importer that translates CAD entities (lines, arcs, circles, polylines, text, and block inserts) into VectorCraft paths and layers (`[crates/cad/src/import/entity.rs:1-12]`, `[crates/cad/src/import/build.rs:1-5]`).

```mermaid
graph TD
    A["DXF Byte Stream"] --> B["Drawing::layout_records crates/cad/src/import/build.rs:124"]
    B --> C["Converter::items crates/cad/src/import/entity.rs:182-187"]
    C --> D["Build::run crates/cad/src/import/build.rs:123-149"]
    D --> E["Resolve Props layer/color/lineweight crates/cad/src/import/entity.rs:69-106"]
    E --> F["Document Layers & Artboards crates/cad/src/import/build.rs:130-137"]
```
*Sources: `[crates/cad/src/import/entity.rs:69-187]()`, `[crates/cad/src/import/build.rs:123-149]()`*

### Processing Entities and Properties

*   **`Props` & Styling:** Resolves layer assignment, true colors (group 420 or ACI paper colors via `aci_paper`), lineweights (`Lw`), linetypes, and opacity (`[crates/cad/src/import/entity.rs:27-106]()`).
*   **`Converter`:** Parses raw group codes (`Pair`, `Record`) into geometric primitives and tracks skipped or unsupported entities (such as 3D polygon meshes or complex hatch patterns) with user-facing warnings (`[crates/cad/src/import/entity.rs:109-202]()`).
*   柏 **`Build`:** Computes spatial positioning, scaling factors (`insunits_points`), and fits drawings onto artboards based on `ImportOptions` (`[crates/cad/src/import/build.rs:66-149]()`).

Sources: `[crates/cad/src/import/entity.rs:69-187]`, `[crates/cad/src/import/build.rs:66-149]()`

---

## 3. Metafiles (EMF/WMF Scenes)

VectorCraft handles Windows Metafile (WMF) and Enhanced Metafile (EMF) vector scene formats via `crates/metafile/src/scene.rs`. 

```mermaid
graph TD
    A["Metafile Stream"] --> B["metafile::scene::parse crates/metafile/src/scene.rs"]
    B --> C["Record Enumeration WMF/EMF GDI Commands"]
    C --> D["Path & Brush Construction Vector Nodes"]
    D --> E["Document Insertion vectorcraft_doc::Document"]
```
*Sources: `[crates/metafile/src/scene.rs:1-50]()`*

### Implementation Highlights
*   Translates GDI (Graphics Device Interface) record structures (such as `ExtCreatePen`, `Polygon`, `PolyPolyline`, and `ExtTextOut`) into native vector paths and shape descriptors.
*   Maps coordinate spaces and mapping modes (e.g., `MM_ANISOTROPIC`, `MM_ISOTROPIC`) into VectorCraft's affine transformation pipeline.

Sources: `[crates/metafile/src/scene.rs:1-50]()`

---

## 4. Trace / Raster Vectorization

Raster vectorization (Image Trace) allows users to convert pixel-based raster images into editable vector paths. The subsystem spans the UI panel state (`crates/ui-egui/src/panels/image_trace.rs`), the tool interaction layer (`crates/tools`), and core engine commands.

```mermaid
graph TD
    A["Image Trace Panel crates/ui-egui/src/panels/image_trace.rs:15-23"] -->|TraceUi Params| B["engine command: imageTrace.make"]
    B --> C["Vectorization Algorithm Tracing Engine"]
    C --> D["NodeKind::Path / Compound Paths"]
    D --> E["VectorCraft Document Tree"]
    
    subgraph Selection ["Magic Wand & Lasso Tools"]
        F["MagicWandTool crates/tools/src/xform/wand.rs:18-46"] -->|select.magicWand| G["Engine Selection Matcher"]
        H["LassoTool crates/tools/src/xform/wand.rs:67-160"] -->|select.anchorsMany| G
    end
```
*Sources: `[crates/ui-egui/src/panels/image_trace.rs:15-47]()`, `[crates/tools/src/xform/wand.rs:18-46]()`, `[crates/tools/src/xform/wand.rs:67-160]()`*

### Trace Panel & Parameters
*   **`TraceUi`:** Stores preset configurations, color counts, grayscale/black-and-white modes, thresholds, and advanced fidelity options (path fitting, corner precision, noise reduction) (`[crates/ui-egui/src/panels/image_trace.rs:15-23]()`).
*   **Command Bridge:** Slider adjustments and preset selections trigger `imageTrace.presets` and `imageTrace.make` commands, updating the selected `Image Trace` object in the document session (`[crates/ui-egui/src/panels/image_trace.rs:25-47]()`).

Sources: `[crates/ui-egui/src/panels/image_trace.rs:15-47]`, `[crates/tools/src/xform/wand.rs:18-160]()`

---

# Page: Printing and Prepress

# Printing and Prepress

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/overprint.rs](crates/doc/src/overprint.rs)
- [crates/engine/src/cmd/flatten.rs](crates/engine/src/cmd/flatten.rs)
- [crates/engine/src/cmd/overprint.rs](crates/engine/src/cmd/overprint.rs)
- [crates/engine/src/cmd/print.rs](crates/engine/src/cmd/print.rs)
- [crates/engine/src/cmd/printadvanced.rs](crates/engine/src/cmd/printadvanced.rs)
- [crates/engine/src/tests_expand.rs](crates/engine/src/tests_expand.rs)
- [crates/engine/src/tests_flatpreview.rs](crates/engine/src/tests_flatpreview.rs)
- [crates/engine/src/tests_flatten.rs](crates/engine/src/tests_flatten.rs)
- [crates/engine/src/tests_objexpand.rs](crates/engine/src/tests_objexpand.rs)
- [crates/engine/src/tests_overprint.rs](crates/engine/src/tests_overprint.rs)
- [crates/engine/src/tests_printadvanced.rs](crates/engine/src/tests_printadvanced.rs)
- [crates/engine/src/tests_stylelib.rs](crates/engine/src/tests_stylelib.rs)
- [crates/pdf/src/print/mod.rs](crates/pdf/src/print/mod.rs)
- [crates/pdf/src/print/plates.rs](crates/pdf/src/print/plates.rs)
- [crates/pdf/src/print/settings.rs](crates/pdf/src/print/settings.rs)
- [crates/pdf/src/tests_printadvanced.rs](crates/pdf/src/tests_printadvanced.rs)
- [crates/render/src/ink.rs](crates/render/src/ink.rs)
- [crates/ui-egui/src/dialogs/print.rs](crates/ui-egui/src/dialogs/print.rs)
- [crates/ui-egui/src/panels/flattener_preview.rs](crates/ui-egui/src/panels/flattener_preview.rs)
- [crates/ui-egui/src/tests_overprint.rs](crates/ui-egui/src/tests_overprint.rs)

</details>



## Purpose and Scope

This section covers the technical implementation of printing, color separations, prepress configuration, overprinting rules, and transparency flattening in VectorCraft. The printing subsystem bridges the document model (`vectorcraft_doc`) and rendering/export pipelines (`vectorcraft_render`, `vectorcraft_pdf`, `vectorcraft_eps`) to generate print-ready outputs, physical page layouts, ink plates, and transparency-flattened geometries.

Sources: `[crates/engine/src/cmd/print.rs:1-47]()`, `[crates/pdf/src/print/mod.rs:1-26]()`

---

## 1. Print Commands and Execution Pipeline

Print operations are driven by engine commands registered in `vectorcraft_engine`, which coordinate print settings, previews, and job serialization.

- `print.setup`: Stores and updates `PrintSettings` persistence structures inside the active `Document::print_setup` field [crates/engine/src/cmd/print.rs:20-27]().
- `print.preview`: Computes page layouts, tile grids, and separation inks without executing physical file input/output [crates/engine/src/cmd/print.rs:28-36]().
- `file.print`: Generates a print-ready PDF stream or a PostScript file with DSC comments, page breakdowns, and plate configurations [crates/engine/src/cmd/print.rs:37-46]().

```mermaid
graph TD
    subcode["Command Execution Space"]
    Session["Session::execute"] --> SetupCmd["print::setup (crates/engine/src/cmd/print.rs)"]
    Session --> PreviewCmd["print::preview (crates/engine/src/cmd/print.rs)"]
    Session --> PrintCmd["file.print (crates/engine/src/cmd/print.rs)"]
    
    SetupCmd --> DocSetup["Document::print_setup"]
    PreviewCmd --> PdfPreview["vectorcraft_pdf::preview"]
    PrintCmd --> PdfPrint["vectorcraft_pdf::print"]
```
Sources: `[crates/engine/src/cmd/print.rs:17-46]()`, `[crates/pdf/src/print/mod.rs:107-120]()`

---

## 2. Print Settings and Layout Engine

Print options are modeled by the `PrintSettings` struct, which covers general page rules, media sizing, orientation, layer filtering, positioning, scaling, and tiling [crates/pdf/src/print/settings.rs:178-204]().

### Key Configuration Structs
- `PrintArtboards`: Controls whether all artboards, a specified range (`range`), or ignored artboards (`ignore`) are printed [crates/pdf/src/print/settings.rs:12-20]().
- `Media`: Defines standard paper dimensions (Letter, Legal, Tabloid, A3, A4, A5, B4, B5) or custom sizes [crates/pdf/src/print/settings.rs:22-36]().
- `PrintLayers`: Filters which layers print (`VisiblePrintable`, `Visible`, `All`) while automatically suppressing template layers [crates/pdf/src/print/settings.rs:78-86]().
- `PrintScaling`: Manages document scaling (`None`, `Fit`, `Custom`, `TileFull`, `TileImageable`) [crates/pdf/src/print/settings.rs:120-133]().

```mermaid
graph LR
    subcode["Print Settings Architecture"]
    PrintSettings["PrintSettings (crates/pdf/src/print/settings.rs)"] --> General["General: copies, collate, media, orientation"]
    PrintSettings --> Marks["Marks & Bleed: trim, registration, colorBars"]
    PrintSettings --> Output["Output: composite vs separations, emulsion"]
    PrintSettings --> Advanced["Advanced: overprints, printAsBitmap, flattenerPreset"]
```
Sources: `[crates/pdf/src/print/settings.rs:1-204]()`, `[crates/pdf/src/print/mod.rs:1-26]()`

---

## 3. Color Separations, Plates, and Inks

For professional prepress work, VectorCraft supports CMYK ink separation and individual plate generation [crates/pdf/src/print/mod.rs:12-15](). 

- **Ink Planes**: In CMYK documents with transparency, rendering occurs across separate ink planes (`Ink::Cmy` and `Ink::K`) using `vectorcraft_color::blend::cmyk_planes` [crates/render/src/ink.rs:1-15]().
- **Separation Mode**: When `OutputMode::Separations` is active, the PDF writer generates individual grey pages for each ink plate (Cyan, Magenta, Yellow, Black, and registered spot swatches) [crates/pdf/src/print/mod.rs:142-146]().
- **Ink Lookup Tables**: `InkLut` provides quadrilinear interpolation across a 17⁴ table to map working CMYK values through the active color management profile (`Cms`) [crates/render/src/ink.rs:126-171]().

Sources: `[crates/render/src/ink.rs:1-179]()`, `[crates/pdf/src/print/settings.rs:141-148]()`

---

## 4. Overprint Management and Overprint Black

Overprinting prevents trapping issues by instructing output devices to print vector elements over underlying inks instead of knocking them out [crates/doc/src/overprint.rs:1-4]().

- **Per-Element Overprint**: Individual fills and strokes (including text character runs) carry `overprint` flags [crates/doc/src/overprint.rs:1-3]().
- **Overprint Black**: `OverprintBlack` automates the application or removal of overprinting on black fills and strokes based on a minimum K threshold (`min_k`), rich black inclusion (`rich`), and spot ink linkage (`spot`) [crates/doc/src/overprint.rs:28-46]().
- **Composite Simulation**: `multiply_overprints()` and `clear_overprints()` adjust node blending trees in memory to simulate overprint behavior during composite rendering or export [crates/doc/src/overprint.rs:100-118]().

```mermaid
graph TD
    subcode["Overprint Processing Pipeline"]
    SetOverprint["object.setOverprint (crates/engine/src/cmd/overprint.rs)"] --> ApplyFlags["OverprintBlack::apply / Node appearance items"]
    ApplyFlags --> CompositeCheck{Output Mode}
    CompositeCheck -->|Composite: Simulate| MultiplySim["multiply_overprints() (crates/doc/src/overprint.rs)"]
    CompositeCheck -->|Separations| NativeOp["Preserve Native Overprint Flags (/OP, /op)"]
```
Sources: `[crates/doc/src/overprint.rs:1-118]`, `[crates/engine/src/cmd/overprint.rs:1-38]()`

---

## 5. Transparency Flattener and Presets

When target devices or file formats do not support live transparency, the transparency flattener divides overlapping transparent art into opaque vector regions and rasterized image fallback chunks [crates/engine/src/cmd/flatten.rs:1-22]().

- **Commands**: `object.flattenTransparency`, `flattener.presets.list`, `flattener.presets.save`, `flattener.presets.delete`, `flattener.presets.import`, `flattener.presets.export`, and `flattener.preview` [crates/engine/src/cmd/flatten.rs:41-106]().
- **FlattenOptions**: Controls raster/vector balance (`balance` 0–100), line art resolution (`line_art_ppi`), gradient resolution (`gradient_ppi`), text/stroke outlining (`text_to_outlines`, `strokes_to_outlines`), and complex region clipping (`clip_complex_regions`) [crates/engine/src/cmd/flatten.rs:110-145]().
- **Flattener Preview Panel**: `flattener_preview::refresh` computes a non-destructive analysis report (`FlattenReport`) to highlight affected regions (such as rasterized regions, transparent objects, and outlined strokes) within the UI [crates/ui-egui/src/panels/flattener_preview.rs:1-135]().

Sources: `[crates/engine/src/cmd/flatten.rs:1-145]()`, `[crates/ui-egui/src/panels/flattener_preview.rs:1-149]()`

---

## 6. Printer Marks and Bleed Management

Prepress export and print pipelines support professional printer marks configured via `MarkSettings` and `BleedSettings` [crates/pdf/src/print/mod.rs:10-11]().

- **Mark Types**: Trim marks, registration targets, color control bars, and page information metadata (including tile indicators and ink names) [crates/engine/src/cmd/print.rs:24]().
- **Page Boxes**: Layout calculators establish accurate `MediaBox`, `TrimBox`, `BleedBox`, and `ArtBox` structures in generated PDF output streams to guide physical cutting and binding processes [crates/pdf/src/print/mod.rs:48-50]().

Sources: `[crates/pdf/src/print/mod.rs:10-26]`, `[crates/engine/src/cmd/print.rs:20-27]()`

---

# Page: User Interface (ui-egui)

# User Interface (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/tooling.rs](crates/engine/src/tooling.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/i18n/zh-hant.tsv](crates/ui-egui/src/i18n/zh-hant.tsv)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/properties.rs](crates/ui-egui/src/panels/properties.rs)
- [crates/ui-egui/src/panels/transform.rs](crates/ui-egui/src/panels/transform.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)

</details>



## Purpose and Scope

The `ui-egui` crate provides VectorCraft's immediate-mode graphical user interface, built on top of `egui` and `eframe`. It serves as the primary frontend for desktop and web hosts, translating user input (pointer events, keyboard shortcuts, menu clicks, panel sliders, and dialog forms) into structured commands dispatched to `vectorcraft-engine` [crates/ui-egui/src/lib.rs:1-5](). 

As a parent page, this document outlines the high-level architecture of the user interface frontend, including the application loop, document canvas, panel registry, dialog framework, menu system, and localization assets. For detailed technical implementations, refer to the child pages linked below.

- [App Shell, State and Canvas](#6.1) — Lifecycle, view persistence, canvas rendering, and screen-document coordinate transformations (`Xf`) [crates/ui-egui/src/canvas.rs:17-61]().
- [Panels and Widgets](#6.2) — Icon panel dispatch, properties, transform panels, and shared widgets [crates/ui-egui/src/panels/mod.rs:65-107]().
- [Dialogs Framework](#6.3) — JSON-backed dialog state and form field bindings [crates/ui-egui/src/state.rs:183-190]().
- [Menus, Toolbar, Shortcuts and Workspaces](#6.4) — Application bar, menu structure, workspace switcher, and native menu bridges [crates/ui-egui/src/chrome.rs:18-106]().
- [Localization and Assets](#6.5) — Internationalization TSV catalogs and embedded asset management [crates/ui-egui/src/i18n/zh-hant.tsv:1-19]().

Sources: `crates/ui-egui/src/lib.rs:1-5`, `crates/ui-egui/src/canvas.rs:17-61`, `crates/ui-egui/src/panels/mod.rs:65-107`, `crates/ui-egui/src/state.rs:183-190`, `crates/ui-egui/src/chrome.rs:18-106`, `crates/ui-egui/src/i18n/zh-hant.tsv:1-19`

---

## Architecture and Command Flow

The UI layer remains deliberately thin: all document modifications and state queries flow through `VectorcraftApp::run`, which bridges frontend interactions with the core `Session` and command registry [crates/ui-egui/src/lib.rs:3-5](). 

```mermaid
graph TD
    UI["VectorcraftApp (ui-egui)"] -->|AppRun/Command| Engine["Session (vectorcraft-engine)"]
    Canvas["canvas.rs"] -->|PointerEvent| Tools["crates/tools"]
    Tools -->|Action::Preview/Commit| Engine
    Panels["panels/mod.rs"] -->|ui.run| Engine
    Engine -->|DocState/Revision| UI

    sub5["Code Entity Mapping"]
    UIClass["VectorcraftApp"]
    SessionClass["vectorcraft_engine::Session"]
    CanvasMod["vectorcraft_egui::canvas"]
    
    style UI fill:none,stroke:#333,stroke-width:2px
    style Engine fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: High-level command and event routing from UI components to the engine session.*

Sources: `crates/ui-egui/src/lib.rs:1-5`, `crates/ui-egui/src/canvas.rs:1-12`, `crates/ui-egui/src/panels/mod.rs:1-5`

---

## 6.1 App Shell, State and Canvas

The application shell manages the main window frame, platform services integration (`Services`), background worker threads, and recovery stores [crates/ui-egui/src/lib.rs:161-204](). 

The document canvas handles pointer routing, rulers, and view transformations (`Xf`) converting between screen points (`Pos2`) and document coordinates (`Point`) [crates/ui-egui/src/canvas.rs:1-61](). It supports zooming, panning, rotation, and artboard fitting [crates/ui-egui/src/canvas.rs:120-148]().

For detailed mechanics, see [App Shell, State and Canvas](#6.1).

Sources: `crates/ui-egui/src/lib.rs:161-204`, `crates/ui-egui/src/canvas.rs:1-148`

---

## 6.2 Panels and Widgets

VectorCraft features a rich set of dockable and floating panels modeled after Illustrator's Essentials workspace. Panels such as `swatches`, `color`, `stroke`, `transparency`, `appearance`, `transform`, and `layers` are registered centrally and dispatched dynamically via `show_icon_panel` [crates/ui-egui/src/panels/mod.rs:65-107]().

The Properties panel (`properties.rs`) and Transform panel (`transform.rs`) adapt contextually based on the active selection (e.g., paths, text frames, or images) [crates/ui-egui/src/panels/properties.rs:12-80]().

For detailed mechanics, see [Panels and Widgets](#6.2).

Sources: `crates/ui-egui/src/panels/mod.rs:65-107`, `crates/ui-egui/src/panels/properties.rs:12-80`, `crates/ui-egui/src/panels/transform.rs:24-138`

---

## 6.3 Dialogs Framework

Modal dialogs utilize a JSON-backed state model (`Dialog`) containing a kind identifier and a map of string-valued fields [crates/ui-egui/src/state.rs:183-190](). This uniform binding representation allows automated control channels and test scripts to inspect and drive dialog forms without fragile UI scraping.

For detailed mechanics, see [Dialogs Framework](#6.3).

Sources: `crates/ui-egui/src/state.rs:183-190`

---

## 6.4 Menus, Toolbar, Shortcuts and Workspaces

Window chrome is partitioned into several functional areas:
- **Application Bar**: Houses the brand mark, Home button, main menu bar or native menu integration, Discord link, command palette search, and workspace switcher [crates/ui-egui/src/chrome.rs:18-106]().
- **Control Bar**: Context-sensitive top bar exposing quick attributes, alignment helpers, and live parameters based on the current selection [crates/ui-egui/src/chrome.rs:109-129]().
- **Toolbar & Workspaces**: Manages active tools, shortcut mappings, and layout presets.

For detailed mechanics, see [Menus, Toolbar, Shortcuts and Workspaces](#6.4).

Sources: `crates/ui-egui/src/chrome.rs:18-129`

---

## 6.5 Localization and Assets

The interface supports localized string lookups via TSV translation catalogs (e.g., Traditional Chinese `zh-hant.tsv`) using the `tl!` macro [crates/ui-egui/src/lib.rs:8-14, crates/ui-egui/src/i18n/zh-hant.tsv:1-19](). Icon vector data, fonts, and branding assets are embedded directly into the binary or loaded from the `assets/` directory.

For detailed mechanics, see [Localization and Assets](#6.5).

Sources: `crates/ui-egui/src/lib.rs:8-14`, `crates/ui-egui/src/i18n/zh-hant.tsv:1-19`

---

# Page: App Shell, State and Canvas

# App Shell, State and Canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/tooling.rs](crates/engine/src/tooling.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/cursors.rs](crates/ui-egui/src/cursors.rs)
- [crates/ui-egui/src/dock.rs](crates/ui-egui/src/dock.rs)
- [crates/ui-egui/src/i18n/zh-hant.tsv](crates/ui-egui/src/i18n/zh-hant.tsv)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/palette.rs](crates/ui-egui/src/palette.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/properties.rs](crates/ui-egui/src/panels/properties.rs)
- [crates/ui-egui/src/panels/transform.rs](crates/ui-egui/src/panels/transform.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)

</details>



This page covers the architectural design and implementation of the VectorCraft UI frontend (`ui-egui`), focusing on the `VectorcraftApp` lifecycle, the command routing model, UI state serialization (`UiState`, `View`, `ViewFlags`), canvas rendering coordinates (`Xf`), window chrome, the docking/panel layout system, cursors, and the command palette.

---

## 1. VectorcraftApp Lifecycle and run() Router

The `VectorcraftApp` struct coordinates the egui-based user interface and delegates all state mutation to `vectorcraft_engine::Session`. Every user action (whether initiated from menus, shortcuts, tool interactions, or the command palette) is dispatched through a central routing mechanism `VectorcraftApp::run`.

```mermaid
graph TD
    UI["User Interaction"] -->|Calls| AppRun["VectorcraftApp::run"]
    AppRun -->|UI Commands| UIModule["ui:* / view:*"]
    AppRun -->|Engine Commands| Session["Session::execute"]
    Session -->|Updates Document| DocState["DocState / CoW Tree"]
    
    subgraph "Code Entity Space"
        AppRun
        Session
        DocState
    end

    subgraph "Natural Language Space"
        UI
        UIModule
    end
```
*Diagram 1: Request routing flow bridging natural user actions to internal engine and UI routines.*

Sources: `[crates/ui-egui/src/lib.rs:1-5]`, `[crates/engine/src/cmd/mod.rs:91-132]()`

---

## 2. UiState, View, and ViewFlags Persistence

The visual workspace configuration is decoupled from the document model through state structs located in `crates/ui-egui/src/state.rs`. These structs derive `Serialize` and `Deserialize` to support session persistence and automated driving over the control channel.

- **`View`**: Manages camera parameters for individual documents, including `zoom`, `center` (`Point`), `rotation` (in degrees), and active `artboard` index [crates/ui-egui/src/state.rs:10-24](). Preset zoom stops are enumerated in `ZOOM_STOPS` [crates/ui-egui/src/state.rs:49-52]().
- **`ViewFlags`**: Booleans governing on-canvas overlays and snapping behaviors, such as `rulers`, `grid`, `guides`, `smart_guides`, `bounding_box`, `outline`, `pixel_preview`, `trim_view`, and `corner_widgets` [crates/ui-egui/src/state.rs:132-156]().
- **`UiState`**: Holds application-wide layout flags, workspace names, open modal dialogs, and palette queries.

```mermaid
graph TD
    UiState["UiState"] --> View["View (Zoom, Center, Rotation)"]
    UiState --> ViewFlags["ViewFlags (Rulers, Guides, Outline)"]
    UiState --> DockTab["DockTab (Properties, Layers, Libraries)"]
    UiState --> Dialog["Dialog (Kind, JSON Fields)"]

    subgraph "Code Entity Space"
        UiState
        View
        ViewFlags
        DockTab
        Dialog
    end
```
*Diagram 2: Component hierarchy of user interface state models.*

Sources: `[crates/ui-egui/src/state.rs:10-190]()`

---

## 3. Canvas Rendering and Xf Coordinate Transformations

The document canvas renders vector data onto the screen through the `Xf` transform struct (`crates/ui-egui/src/canvas.rs`). `Xf` maintains the mapping between screen pixels (`egui::Pos2`, `egui::Rect`) and document units (`vectorcraft_geom::Point`, `vectorcraft_geom::Rect`).

### Key Coordinate Transformation Functions
- `Xf::to_screen(p: Point) -> Pos2`: Projects document-space points into screen coordinates, accounting for zoom, rotation, and view center offset [crates/ui-egui/src/canvas.rs:30-35]().
- `Xf::to_doc(p: Pos2) -> Point`: Inverts screen coordinates back into document space [crates/ui-egui/src/canvas.rs:36-42]().
- `Xf::affine() -> Affine`: Generates a composite `vectorcraft_geom::Affine` transformation matrix representing the view camera [crates/ui-egui/src/canvas.rs:57-60]().

Sources: `[crates/ui-egui/src/canvas.rs:17-61]()`

---

## 4. Chrome and Layout Structure

The application shell window chrome is implemented in `crates/ui-egui/src/chrome.rs`. It manages distinct horizontal panel regions:

1. **Application Bar (`app_bar`)**: Houses the brand mark, Home button, native or custom menu bars, Discord links, command search, and the workspace switcher dropdown [crates/ui-egui/src/chrome.rs:18-106]().
2. **Control Bar (`control_bar`)**: A context-sensitive top bar that adjusts its contents dynamically depending on the active selection state (e.g., path attributes, text parameters, or alignment shortcuts) [crates/ui-egui/src/chrome.rs:109-129]().
3. **Status Bar**: Renders coordinate readouts, zoom level selectors, and background task progress.

Sources: `[crates/ui-egui/src/chrome.rs:1-129]()`

---

## 5. Dock and Icon Panel System

The right-side dock structure (`crates/ui-egui/src/dock.rs`) mimics professional desktop vector graphic suites by dividing the side real estate into an expanded panel tab group and a collapsed icon column.

- **Expanded Tabs**: Supports switching between `Properties`, `Layers`, and `Libraries` via `DockTab` [crates/ui-egui/src/dock.rs:28-44]().
- **Icon Column**: Renders categorized icon buttons (`ICON_PANEL_GROUPS`) that trigger floating panel popups (`floating_panel`) when clicked [crates/ui-egui/src/dock.rs:60-124]().
- **Panel Dispatcher**: `panels::show_icon_panel` maps string identifiers (e.g., `"swatches"`, `"stroke"`, `"appearance"`, `"transform"`) to their respective egui UI rendering modules [crates/ui-egui/src/panels/mod.rs:65-107]().

Sources: `[crates/ui-egui/src/dock.rs:1-124]`, `[crates/ui-egui/src/panels/mod.rs:65-152]()`

---

## 6. Cursors and Palette

- **Cursors (`crates/ui-egui/src/cursors.rs`)**: Translates tool state machine requests (`vectorcraft_tools::Cursor`) into egui cursor icons (e.g., crosshairs, arrows, rotation handles, eyedroppers).
- **Command Palette (`crates/ui-egui/src/palette.rs`)**: Implements an Illustrator-style quick launcher (`Cmd+K` / search bar) that indexes all registered commands and menu items for rapid execution.

Sources: `[crates/ui-egui/src/lib.rs:22-31]`, `[crates/ui-egui/src/chrome.rs:71-96]()`

---

# Page: Panels and Widgets

# Panels and Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/src/gradient.rs](crates/color/src/gradient.rs)
- [crates/doc/src/swatches.rs](crates/doc/src/swatches.rs)
- [crates/engine/src/cmd/appearance.rs](crates/engine/src/cmd/appearance.rs)
- [crates/engine/src/cmd/docinfo.rs](crates/engine/src/cmd/docinfo.rs)
- [crates/engine/src/cmd/gradient.rs](crates/engine/src/cmd/gradient.rs)
- [crates/engine/src/cmd/layer.rs](crates/engine/src/cmd/layer.rs)
- [crates/engine/src/cmd/links.rs](crates/engine/src/cmd/links.rs)
- [crates/engine/src/cmd/maskedit.rs](crates/engine/src/cmd/maskedit.rs)
- [crates/engine/src/cmd/opacitymask.rs](crates/engine/src/cmd/opacitymask.rs)
- [crates/engine/src/cmd/package.rs](crates/engine/src/cmd/package.rs)
- [crates/engine/src/cmd/paint.rs](crates/engine/src/cmd/paint.rs)
- [crates/engine/src/cmd/swatch.rs](crates/engine/src/cmd/swatch.rs)
- [crates/engine/src/tests_appearance.rs](crates/engine/src/tests_appearance.rs)
- [crates/engine/src/tests_gradient.rs](crates/engine/src/tests_gradient.rs)
- [crates/engine/src/tests_knockout.rs](crates/engine/src/tests_knockout.rs)
- [crates/engine/src/tests_opacitymask.rs](crates/engine/src/tests_opacitymask.rs)
- [crates/engine/src/tests_package.rs](crates/engine/src/tests_package.rs)
- [crates/engine/src/tests_paintproxy.rs](crates/engine/src/tests_paintproxy.rs)
- [crates/engine/src/tests_swatches.rs](crates/engine/src/tests_swatches.rs)
- [crates/render/src/tests_knockout.rs](crates/render/src/tests_knockout.rs)
- [crates/tools/src/params.rs](crates/tools/src/params.rs)
- [crates/tools/src/xform/gradient.rs](crates/tools/src/xform/gradient.rs)
- [crates/ui-egui/src/dialogs/gradient_stop.rs](crates/ui-egui/src/dialogs/gradient_stop.rs)
- [crates/ui-egui/src/dialogs/package.rs](crates/ui-egui/src/dialogs/package.rs)
- [crates/ui-egui/src/dialogs/swatch_options.rs](crates/ui-egui/src/dialogs/swatch_options.rs)
- [crates/ui-egui/src/dialogs/tests_package.rs](crates/ui-egui/src/dialogs/tests_package.rs)
- [crates/ui-egui/src/find_font.rs](crates/ui-egui/src/find_font.rs)
- [crates/ui-egui/src/panels/appearance.rs](crates/ui-egui/src/panels/appearance.rs)
- [crates/ui-egui/src/panels/attributes.rs](crates/ui-egui/src/panels/attributes.rs)
- [crates/ui-egui/src/panels/character.rs](crates/ui-egui/src/panels/character.rs)
- [crates/ui-egui/src/panels/color.rs](crates/ui-egui/src/panels/color.rs)
- [crates/ui-egui/src/panels/color_themes.rs](crates/ui-egui/src/panels/color_themes.rs)
- [crates/ui-egui/src/panels/doc_info.rs](crates/ui-egui/src/panels/doc_info.rs)
- [crates/ui-egui/src/panels/glyphs.rs](crates/ui-egui/src/panels/glyphs.rs)
- [crates/ui-egui/src/panels/gradient.rs](crates/ui-egui/src/panels/gradient.rs)
- [crates/ui-egui/src/panels/layers.rs](crates/ui-egui/src/panels/layers.rs)
- [crates/ui-egui/src/panels/pattern_options.rs](crates/ui-egui/src/panels/pattern_options.rs)
- [crates/ui-egui/src/panels/separations.rs](crates/ui-egui/src/panels/separations.rs)
- [crates/ui-egui/src/panels/swatches.rs](crates/ui-egui/src/panels/swatches.rs)
- [crates/ui-egui/src/panels/tests_appearance.rs](crates/ui-egui/src/panels/tests_appearance.rs)
- [crates/ui-egui/src/panels/transparency.rs](crates/ui-egui/src/panels/transparency.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)
- [crates/ui-egui/src/workspaces.rs](crates/ui-egui/src/workspaces.rs)

</details>



This page covers the implementation of the `ui-egui` frontend panel system, shared widget library, and real-time preview mechanisms (`live_run`) within VectorCraft. It details how vector illustration tooling panels—such as Swatches, Color, Gradient, Stroke, Layers, Appearance, Transparency, Character, Glyphs, and Document Info—interact with the underlying session commands and geometry engines.

Sources: [crates/ui-egui/src/widgets.rs:1-157](), [crates/ui-egui/src/panels/swatches.rs:1-57]()

---

## 1. Shared UI Widgets Architecture

The `ui-egui` crate provides a suite of shared widgets engineered to emulate professional vector illustration interfaces. All styling parameters, background fills, and borders derive dynamically from theme tokens managed by `Tokens` [crates/ui-egui/src/widgets.rs:8]().

### Key Widget Functions
* **`icon_button`**: Allocates exact sizing [crates/ui-egui/src/widgets.rs:13] with state-dependent background fills (`t.tool_active`, `t.hover`) [crates/ui-egui/src/widgets.rs:14-20] and vectors drawn via `icons::paint` [crates/ui-egui/src/widgets.rs:23].
* **`num_field`**: A recessed numeric entry widget [crates/ui-egui/src/widgets.rs:103] supporting unit suffixes (e.g., pt, mm, in) and inline arithmetic expression evaluation. It handles focus retention and multi-character string buffers via temporary egui data storage [crates/ui-egui/src/widgets.rs:105-138].
* **`flat_button`**, **`primary_button`**, **`secondary_button`**: Standardized buttons providing pill-shaped call-to-actions, borders, and hover states using theme token geometry [crates/ui-egui/src/widgets.rs:28-71].

```mermaid
graph TD
    UI["egui::Ui"] --> W["vectorcraft_ui_egui::widgets"]
    W --> IB["icon_button(ui, icon, tip, selected, size)"]
    W --> NF["num_field(ui, id, value, unit, width)"]
    W --> PB["primary_button(ui, text)"]
    IB --> TK["Tokens::get(ui.ctx())"]
    NF --> TK
    PB --> TK
```
Sources: [crates/ui-egui/src/widgets.rs:1-138]()

---

## 2. Panel Registry and Live Execution Architecture

Panels maintain local state through egui's temporary data storage layer and communicate mutations to the core engine via `Session::execute` or live preview helpers (`live_run`). 

```mermaid
graph TD
    Panel["PanelImplementation"] -->|User Action| LR["live_run(app, label, cmd, params, phase)"]
    LR -->|Intermediate Phase| ENG["Session::execute(cmd, params)"]
    ENG -->|Updates DocState| DS["DocState"]
    DS -->|Re-render| REN["vectorcraft-render"]
```
Sources: [crates/ui-egui/src/panels/gradient.rs:107-111](), [crates/ui-egui/src/panels/appearance.rs:21-25]()

---

## 3. Core Vector Panels

### Swatches Panel
The Swatches panel (`crates/ui-egui/src/panels/swatches.rs`) manages color swatches, gradients, patterns, and color groups [crates/ui-egui/src/panels/swatches.rs:1-6]. It supports multiple view modes (`View::SmallThumb`, `View::MediumThumb`, `View::LargeThumb`, `View::SmallList`, `View::LargeList`) [crates/ui-egui/src/panels/swatches.rs:26-34] and filtering predicates (`Kind::All`, `Kind::Color`, `Kind::Gradient`, `Kind::Pattern`, `Kind::Groups`) [crates/ui-egui/src/panels/swatches.rs:61-68]. Swatches can be dragged to reorder or dropped onto active fill/stroke proxies.

Sources: [crates/ui-egui/src/panels/swatches.rs:1-88]()

### Color Panel
The Color panel (`crates/ui-egui/src/panels/color.rs`) provides dynamic sliders for Grayscale, RGB, HSB, CMYK, Web Safe RGB, and Lab color spaces [crates/ui-egui/src/panels/color.rs:23-32]. It maps underlying components [crates/ui-egui/src/panels/color.rs:101-124] to interactive gradient tracks [crates/ui-egui/src/panels/color.rs:157-165] and handles tint modes for global/spot swatches.

Sources: [crates/ui-egui/src/panels/color.rs:1-124]()

### Gradient Panel and Gradient Math
The Gradient panel (`crates/ui-egui/src/panels/gradient.rs`) coordinates linear, radial, and freeform gradient editing [crates/ui-egui/src/panels/gradient.rs:1-19]. Stops and midpoints are manipulated along a normalized unit ramp (`GradientStop`) [crates/color/src/gradient.rs:35-50].

```rust
pub struct GradientStop {
    pub offset: f32,
    pub color: Color,
    pub opacity: f32,
    pub midpoint: f32,
    pub swatch: Option<String>,
    pub tint: f32,
}
```
Sources: [crates/color/src/gradient.rs:34-50](), [crates/ui-egui/src/panels/gradient.rs:1-25]()

### Appearance Panel
The Appearance panel (`crates/ui-egui/src/panels/appearance.rs`) displays the complete stack of fills, strokes, opacity settings, and live effects for selected nodes [crates/ui-egui/src/panels/appearance.rs:1-13]. It handles item targeting (`appearance.setActiveItem`) [crates/ui-egui/src/cmd/appearance.rs:125-130] and reordering stack items across group/layer content boundaries [crates/ui-egui/src/panels/appearance.rs:9-13].

Sources: [crates/ui-egui/src/panels/appearance.rs:1-45](), [crates/engine/src/cmd/appearance.rs:1-130]()

### Layers Panel
The Layers panel (`crates/ui-egui/src/panels/layers.rs`) renders the hierarchical node tree with visibility toggles, lock columns, layer color bars, and target circles [crates/ui-egui/src/panels/layers.rs:1-8]. Dragging target circles transfers appearance attributes between objects, and dropping them onto the trash icon clears styling [crates/ui-egui/src/panels/layers.rs:5-8].

Sources: [crates/ui-egui/src/panels/layers.rs:1-97]()

---

## 4. Supporting Panels

* **Transparency Panel**: Manages object/item opacity, blend modes (`BlendMode`), isolation, and knockouts [crates/engine/src/cmd/paint.rs:61-68].
* **Stroke Panel**: Controls line weight, miter limits, caps, joins, dashed profiles, and width profiles.
* **Character & Glyphs Panels**: Handle text typography attributes, font databases, OpenType features, and glyph insertion.
* **Document Info Panel**: Summarizes document metrics, font usage, and color plate counts [crates/engine/src/tests_swatches.rs:64-75].

Sources: [crates/engine/src/cmd/paint.rs:61-68](), [crates/engine/src/tests_swatches.rs:64-75]()

---

# Page: Dialogs Framework

# Dialogs Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/perspgrid.rs](crates/engine/src/cmd/perspgrid.rs)
- [crates/engine/src/tests_perspgrid.rs](crates/engine/src/tests_perspgrid.rs)
- [crates/tools/src/distort/perspective/define.rs](crates/tools/src/distort/perspective/define.rs)
- [crates/ui-egui/src/dialogs/confirm.rs](crates/ui-egui/src/dialogs/confirm.rs)
- [crates/ui-egui/src/dialogs/effect.rs](crates/ui-egui/src/dialogs/effect.rs)
- [crates/ui-egui/src/dialogs/export_for_screens.rs](crates/ui-egui/src/dialogs/export_for_screens.rs)
- [crates/ui-egui/src/dialogs/flatten.rs](crates/ui-egui/src/dialogs/flatten.rs)
- [crates/ui-egui/src/dialogs/form.rs](crates/ui-egui/src/dialogs/form.rs)
- [crates/ui-egui/src/dialogs/new_document.rs](crates/ui-egui/src/dialogs/new_document.rs)
- [crates/ui-egui/src/dialogs/office_export.rs](crates/ui-egui/src/dialogs/office_export.rs)
- [crates/ui-egui/src/dialogs/perspective_grid.rs](crates/ui-egui/src/dialogs/perspective_grid.rs)
- [crates/ui-egui/src/dialogs/perspective_presets.rs](crates/ui-egui/src/dialogs/perspective_presets.rs)
- [crates/ui-egui/src/dialogs/plugin.rs](crates/ui-egui/src/dialogs/plugin.rs)
- [crates/ui-egui/src/dialogs/recolor.rs](crates/ui-egui/src/dialogs/recolor.rs)
- [crates/ui-egui/src/dialogs/save_options.rs](crates/ui-egui/src/dialogs/save_options.rs)
- [crates/ui-egui/src/dialogs/tests.rs](crates/ui-egui/src/dialogs/tests.rs)
- [crates/ui-egui/src/dialogs/tests_perspective.rs](crates/ui-egui/src/dialogs/tests_perspective.rs)
- [crates/ui-egui/src/dialogs/tools.rs](crates/ui-egui/src/dialogs/tools.rs)
- [crates/ui-egui/src/shortcut_editor.rs](crates/ui-egui/src/shortcut_editor.rs)
- [crates/ui-egui/src/tests_labels.rs](crates/ui-egui/src/tests_labels.rs)

</details>



## Purpose and Scope
The Dialogs Framework within `crates/ui-egui/src/dialogs/` provides a decoupled, JSON-backed dialog architecture for VectorCraft. It manages modal and modeless user prompts, tool configuration dialogs, effect inspectors, export controllers, and document setup wizards. The framework binds user interface widgets directly to strongly-typed engine command parameters via dynamic key-value storage (`serde_json::Value`), supporting real-time interaction previews, undo stack integration, and headless testing.

---

## 1. Architecture & Registry (`registry!` Macro and `DialogSpec`)

The dialog system resolves string-based dialog identifiers (kinds) to concrete rendering logic, headings, confirmations, and window properties via a declarative registration macro pattern. Each dialog is defined by a `DialogSpec` structure that dictates its title generation, body layout function, confirmation handler, and live-preview capabilities [crates/ui-egui/src/dialogs/tests.rs:37-57]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Recolor Artwork Dialog"]
        B["Flatten Transparency Dialog"]
        C["Export For Screens Dialog"]
        D["New Document Wizard"]
    end

    subgraph "Code Entity Space"
        E["DialogKind enum"]
        F["DialogSpec struct\ncrates/ui-egui/src/dialogs/recolor.rs"]
        G["Dialog struct\ncrates/ui-egui/src/state.rs"]
        H["form.rs helpers\ncrates/ui-egui/src/dialogs/form.rs"]
    end

    A -->|"Maps to"| E
    B -->|"Uses SPEC"| F
    C -->|"Drives"| G
    D -->|"Renders via"| H
```
*Figure 1: Bridging dialog kinds from user interaction definitions to internal Rust structures.*

Sources: `crates/ui-egui/src/dialogs/tests.rs:37-57](), [crates/ui-egui/src/dialogs/form.rs:1-10`()

---

## 2. JSON-Backed Dialog State & Field Bindings (`form.rs`)

Dialog state is stored inside the `Dialog` struct via a `serde_json::Map<String, Value>` collection (`d.fields`). The `crates/ui-egui/src/dialogs/form.rs` module provides helper functions to bind these JSON values directly to `egui` form elements [crates/ui-egui/src/dialogs/form.rs:1-124]():

*   `field` / `field_w`: Labelled single-line text inputs synchronized with string values.
*   `length` / `length_field`: Distance inputs supporting unit conversion (points, inches, millimeters, etc.) parsed against document units [crates/ui-egui/src/dialogs/form.rs:27-42]().
*   `check`: Boolean checkboxes linked to JSON booleans [crates/ui-egui/src/dialogs/form.rs:101-107]().
*   `choice`: Dropdown menu builders selecting from string choices [crates/ui-egui/src/dialogs/form.rs:111-120]().
*   `grid`: Automatic generation of parameter tables for arbitrary command structures [crates/ui-egui/src/dialogs/form.rs:124-139]().

```mermaid
graph TD
    subgraph "UI Input Space"
        UI_Input["egui::TextEdit / Number Field"]
    end

    subgraph "Framework Translation"
        Form_RS["form.rs helpers\ncrates/ui-egui/src/dialogs/form.rs"]
        Dialog_State["Dialog.fields\nserde_json::Map<String, Value>"]
    end

    subgraph "Engine Space"
        Command_Exec["Session::execute / App::run"]
    end

    UI_Input -->|"Emits change"| Form_RS
    Form_RS -->|"Mutates entry"| Dialog_State
    Dialog_State -->|"Serializes params"| Command_Exec
```
*Figure 2: Data flow from user adjustments through JSON field mapping to engine command execution.*

Sources: `crates/ui-egui/src/dialogs/form.rs:1-144`()

---

## 3. Notable Dialog Implementations

### Recolor Artwork
Managed by `crates/ui-egui/src/dialogs/recolor.rs`, the Recolor Artwork dialog provides color reduction, harmonic color wheel manipulation, and library limiting. It separates functionality into an *Assign* tab (listing color conversion rows) and an *Edit* tab (hue/saturation wheels and brightness controls) [crates/ui-egui/src/dialogs/recolor.rs:1-19](). It invokes engine commands such as `recolor.reduce` and `recolor.apply` with live interactive previews [crates/ui-egui/src/dialogs/recolor.rs:1-49]().

### Flatten Transparency
Implemented in `crates/ui-egui/src/dialogs/flatten.rs`, this dialog handles vector/raster balance, line art PPI, gradient PPI, and text outline conversion settings [crates/ui-egui/src/dialogs/flatten.rs:1-12](). It supports flattener preset loading/saving via `flattener.presets.save` and commits actions through `object.flattenTransparency` [crates/ui-egui/src/dialogs/flatten.rs:1-153]().

### Export for Screens
`crates/ui-egui/src/dialogs/export_for_screens.rs` provides dual tabs for Artboard and Asset export [crates/ui-egui/src/dialogs/export_for_screens.rs:1-14](). It manages artboard pick ranges, scaling multipliers (`2x`, `100w`, `72ppi`), file naming prefixes, output directory selection, and nested format-specific options (PNG, JPEG, WebP, SVG, PDF) [crates/ui-egui/src/dialogs/export_for_screens.rs:1-134]().

### Effect Dialogs & The `EXISTS` Check
`crates/ui-egui/src/dialogs/effect.rs` renders live parameter controls for effects defined in `vectorcraft-effects` or loaded plug-ins [crates/ui-egui/src/dialogs/effect.rs:1-135](). If an effect is already applied to an object, it triggers the `effectExists` modal (`EXISTS_SPEC`), prompting the user to either update the existing effect or append a new instance [crates/ui-egui/src/dialogs/effect.rs:34-88]().

### Perspective Grid
`crates/ui-egui/src/dialogs/perspective_grid.rs` handles 1, 2, and 3-point perspective grid definitions [crates/ui-egui/src/dialogs/perspective_grid.rs:1-60](). It configures vanishing points, horizon heights, scaling ratios, and plane colors, allowing presets to be saved and recalled via `perspective.presets.save` [crates/ui-egui/src/dialogs/perspective_grid.rs:1-150]().

### Save Options & Tool Click Popups
*   `crates/ui-egui/src/dialogs/save_options.rs` maps file format options (`SAVE_FORMATS`) dynamically before disk serialization, supporting artboard separation range queries [crates/ui-egui/src/dialogs/save_options.rs:1-110]().
*   `crates/ui-egui/src/dialogs/tools.rs` maps tool interaction events (e.g., clicking with shape, star, polygon, or graph tools) to appropriate dialog parameters and initial sizing fields [crates/ui-egui/src/dialogs/tools.rs:1-83]().

Sources: `crates/ui-egui/src/dialogs/recolor.rs:1-144](), [crates/ui-egui/src/dialogs/flatten.rs:1-153](), [crates/ui-egui/src/dialogs/export_for_screens.rs:1-134](), [crates/ui-egui/src/dialogs/effect.rs:1-135](), [crates/ui-egui/src/dialogs/perspective_grid.rs:1-150](), [crates/ui-egui/src/dialogs/save_options.rs:1-110](), [crates/ui-egui/src/dialogs/tools.rs:1-83`()

---

## 4. Headless Testing Framework

Dialog behavior, keyboard navigation (such as pressing `Enter` to confirm), and state persistence are verified using headless test harnesses in `crates/ui-egui/src/dialogs/tests.rs` [crates/ui-egui/src/dialogs/tests.rs:1-161](). The test suite simulates raw UI input events via `egui::RawInput`, instantiates mock sessions, executes command bindings, and validates undo transaction histories without requiring a live OS window [crates/ui-egui/src/dialogs/tests.rs:14-161]().

Sources: `crates/ui-egui/src/dialogs/tests.rs:1-161`()

---

# Page: Menus, Toolbar, Shortcuts and Workspaces

# Menus, Toolbar, Shortcuts and Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/vectorcraft/src/native_menu.rs](apps/vectorcraft/src/native_menu.rs)
- [crates/engine/src/cmd/views.rs](crates/engine/src/cmd/views.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests_transparencygrid.rs](crates/engine/src/tests_transparencygrid.rs)
- [crates/ui-egui/src/dialogs/mod.rs](crates/ui-egui/src/dialogs/mod.rs)
- [crates/ui-egui/src/io.rs](crates/ui-egui/src/io.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/shortcuts.rs](crates/ui-egui/src/shortcuts.rs)
- [crates/ui-egui/src/tests_transparencygrid.rs](crates/ui-egui/src/tests_transparencygrid.rs)
- [crates/ui-egui/src/toolbar.rs](crates/ui-egui/src/toolbar.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/mcp.md](docs/mcp.md)

</details>



This page documents the user interface control structures of VectorCraft (`ui-egui`), focusing on the menu hierarchy, UI-level command definitions, the categorized toolbar, keyboard shortcut parsing and editing, workspaces, and the native macOS menu bridge (`muda`). 

---

## 1. Menu Structure and UI Commands (`UI_COMMANDS` & `run_ui_command`)

The menu bar implements an Adobe Illustrator-inspired menu tree structure defined declaratively in `crates/ui-egui/src/menus.rs`. The application exposes both engine commands and UI-level helper commands via the `UI_COMMANDS` constant array.

### The `Item` Enum and Menu Tree
The menu hierarchy is built using an `Item` enum that handles commands, submenus, separators, todo placeholders for unimplemented features, and section headers `[crates/ui-egui/src/menus.rs:18-28]`:

```rust
#[derive(Clone, Debug)]
pub enum Item {
    /// (label, command id, params)
    Cmd(&'static str, &'static str, Value),
    /// Not implemented yet: (label, shortcut)
    Todo(&'static str, &'static str),
    Sub(&'static str, Vec<Item>),
    Sep,
    /// Section header (disabled label, e.g. "Vector Effects").
    Header(&'static str),
}
```

Helper functions `c`, `cp`, `todo`, `todos`, and `sub` simplify the construction of menu nodes `[crates/ui-egui/src/menus.rs:30-44]`.

### UI-Level Commands (`UI_COMMANDS`)
Unlike engine-internal commands (`object.group`, `shape.rectangle`), UI-level commands manage view options, window toggles, recent files, and application state (`file.open`, `file.save`, `edit.preferences`, `shortcuts.set`, `app.language`) `[crates/ui-egui/src/menus.rs:52-133]`.

| Command ID | Label | Default Shortcut | Parameter Schema / Description |
|---|---|---|---|
| `app.language` | Interface Language | `""` | `{lang: auto\|<code>}` - persists via `interfaceLanguage` preference. |
| `file.open` | Open… | `Cmd+O` | `{path?}` |
| `file.save` | Save | `Cmd+S` | `{path?, format?, options?, svg?: {...}}` |
| `file.exportForScreens` | Export for Screens… | `Cmd+Alt+E` | Opens export-for-screens modal dialog workflow. |
| `edit.preferences` | Preferences… | `Cmd+K` | `{category?}` - interfaces with `prefs.get` / `prefs.set`. |
| `edit.keyboardShortcuts` | Keyboard Shortcuts… | `Cmd+Alt+Shift+K` | Opens the shortcut manager window. |

### Diagram: Command Invocation Bridge (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language / User Action Space"]
        MenuClick["Menu Bar Click: File > Save"]
        ShortcutPress["Key Chord Press: Cmd + S"]
        MCPCall["MCP Tool Call: vectorcraft://command/file.save"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        NativeBridge["apps/vectorcraft/src/native_menu.rs: poll()"]
        UiMenus["crates/ui-egui/src/menus.rs: invoke()"]
        AppRun["crates/ui-egui/src/lib.rs: VectorcraftApp::run()"]
        EngineExec["crates/engine/src/lib.rs: Session::execute()"]
    end

    MenuClick --> NativeBridge
    ShortcutPress --> UiMenus
    MCPCall --> EngineExec
    NativeBridge --> UiMenus
    UiMenus --> AppRun
    AppRun --> EngineExec
```
*Sources: [apps/vectorcraft/src/native_menu.rs:76-82](), [crates/ui-egui/src/menus.rs:1-6](), [crates/engine/src/lib.rs:1-6]()*

---

## 2. Toolbar Architecture and Layouts

The Tools panel resides in `crates/ui-egui/src/toolbar.rs`. It models Illustrator 2026's categorized single-column or double-column toolbar layout.

### Layout Constants and Categories
The toolbar defines tool groupings through the `BASIC` constant array, sorting tools into semantic categories: `Select`, `Shapes`, `Draw`, `Modify`, `Type`, `Navigate`, and `Color` `[crates/ui-egui/src/toolbar.rs:17-49]`:

```rust
pub const BASIC: &[(&str, &[&[&str]])] = &[
    ("Select", &[&["selection"], &["directSelection", "groupSelection"], &["lasso", "magicWand"]]),
    ("Shapes", &[&["rectangle", "roundedRectangle", "star", "lineSegment", "arc", "spiral", "rectangularGrid", "polarGrid", "flare"], ...]),
    ("Draw", &[&["pencil", "smooth", "pathEraser", "join"], ...]),
    ("Modify", &[&["width", "warp", "twirl", ...], ...]),
    ("Type", &[&["areaType", "typeOnPath", ...], ...]),
    ("Navigate", &[&["zoom"], &["hand", "printTiling"], &["rotateView"]]),
    ("Color", &[&["gradient", "mesh"], &["eyedropper", "measure"]]),
];
```

### Toolbar Rendering & Flyouts
The toolbar supports single-column (`WIDTH = 48.0`) and double-column (`76.0`) modes, toggled via the chevron header widget `[crates/ui-egui/src/toolbar.rs:13-88]`:
- **Flyouts**: Long-pressing a tool button opens a flyout menu exposing secondary tool slots (e.g., clicking and holding the Rectangle tool reveals Ellipse, Polygon, and Star tools).
- **Tool Persistence**: `remember(app, id)` tracks the active tool per slot so that selecting a secondary tool updates the primary visible slot icon `[crates/ui-egui/src/toolbar.rs:68-74]`.

Sources: `[crates/ui-egui/src/toolbar.rs:1-569]()`

---

## 3. Keyboard Shortcut Mapping and Editor

Keyboard shortcuts are managed in `crates/ui-egui/src/shortcuts.rs`. The subsystem translates string representations (e.g., `"Cmd+Shift+]"` or `"Cmd+=="`) into `egui::KeyboardShortcut` structs.

### Parsing Chords
The `parse` function handles modifier extraction (`Cmd`, `Shift`, `Alt`, `Ctrl`) and symbol mapping (brackets, slashes, mathematical signs) `[crates/ui-egui/src/shortcuts.rs:13-45]`:

```rust
pub fn parse(s: &str) -> Option<KeyboardShortcut> {
    if s.is_empty() { return None; }
    let (mods_part, key_part) = ...;
    // Maps "Cmd", "Shift", "Alt", "Ctrl" to egui::Modifiers
    // Maps special keys like "[", "]", "=", "-", "Delete" to egui::Key
    Some(KeyboardShortcut::new(m, key))
}
```

### Shortcut Resolution and Collision Detection
- `all_shortcuts()` aggregates command specs from the engine, UI command mappings, and panel toggle shortcuts (`window.panel`), sorting them by specificity (number of modifiers) to prevent shortcut collisions like `Cmd+Z` overriding `Cmd+Shift+Z` `[crates/ui-egui/src/shortcuts.rs:49-71]`.
- `consume()` handles key events while accommodating keyboard layout variations (e.g., mapping `+` and `=` keys uniformly) `[crates/ui-egui/src/shortcuts.rs:77-79]`.
- `PasteChord` monitors paste key events to differentiate between text entry pastes and vector binary/PDF drop events `[crates/ui-egui/src/shortcuts.rs:96-130]`.

Sources: `[crates/ui-egui/src/shortcuts.rs:1-524]()`

---

## 4. Workspaces and UI State Persistence

Workspaces control the arrangement and visibility of panels, toolbars, and dock tabs (`DockTab`, `ICON_PANELS`). 
- Panel state and window layouts are serialized via `UiState` persistence [crates/ui-egui/src/state.rs].
- Users can save custom workspace arrangements, reset to factory defaults via `"window.workspace.reset"`, or load predefined layouts (Essentials, Painting, Typography).

Sources: `[crates/ui-egui/src/menus.rs:117-117]`, `[crates/ui-egui/src/state.rs:1-1]`

---

## 5. Native Menu Bridge (`muda`)

On macOS, VectorCraft replaces or supplements the egui in-window menu bar with the native system menu bar via the `muda` crate, providing integration consistent with native desktop applications `[apps/vectorcraft/src/native_menu.rs:1-5]`.

### NativeMenu Implementation
The `NativeMenu` struct manages menu initialization, event polling, and state synchronization `[apps/vectorcraft/src/native_menu.rs:21-33]`:

```rust
pub struct NativeMenu {
    _menu: Menu,
    items: HashMap<String, (String, Value, Handle, String)>,
    last_refresh: f64,
    generation: u64,
    slots: usize,
    plugins: u64,
    language: Lang,
}
```

### Polling and Dynamic Updates
The `poll()` method runs continuously in the app lifecycle loop to process native menu clicks, check enablement states, update dynamic labels (e.g., `"Undo Move"`), and rebuild the menu when preferences, shortcuts, workspaces, or active documents change `[apps/vectorcraft/src/native_menu.rs:76-136]`:

```rust
pub fn poll(&mut self, app: &mut VectorcraftApp) {
    while let Ok(ev) = MenuEvent::receiver().try_recv() {
        if let Some((cmd, params, _, _)) = self.items.get(ev.id.as_ref()) {
            let p = if params.is_null() { serde_json::json!({}) } else { params.clone() };
            menus::invoke(app, cmd, p);
        }
    }
    // Periodic refresh check (~250ms interval)
    ...
}
```

### Diagram: Native Menu Bridge Architecture (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Operating System / UI Space"]
        OSMenu["macOS NSMenu Bar"]
        MenuItemClick["User Clicks Menu Item"]
    end

    subgraph CodeEntitySpace ["Rust Application Code Entities"]
        MudaReceiver["muda::MenuEvent::receiver()"]
        NativePoll["apps/vectorcraft/src/native_menu.rs: NativeMenu::poll()"]
        MenuInvoke["crates/ui-egui/src/menus.rs: invoke()"]
        CommandDispatcher["crates/ui-egui/src/lib.rs: VectorcraftApp::run()"]
    end

    OSMenu --> MenuItemClick
    MenuItemClick --> MudaReceiver
    MudaReceiver --> NativePoll
    NativePoll --> MenuInvoke
    MenuInvoke --> CommandDispatcher
```
*Sources: [apps/vectorcraft/src/native_menu.rs:76-81](), [crates/ui-egui/src/menus.rs:1-6]()*

Sources: `[apps/vectorcraft/src/native_menu.rs:1-182]()`

---

# Page: Localization and Assets

# Localization and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ASSETS.md](ASSETS.md)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)
- [NOTICE](NOTICE)
- [crates/ui-egui/src/dialogs/save_options.rs](crates/ui-egui/src/dialogs/save_options.rs)
- [crates/ui-egui/src/i18n/cs.tsv](crates/ui-egui/src/i18n/cs.tsv)
- [crates/ui-egui/src/i18n/ja.tsv](crates/ui-egui/src/i18n/ja.tsv)
- [crates/ui-egui/src/i18n/mod.rs](crates/ui-egui/src/i18n/mod.rs)
- [crates/ui-egui/src/i18n/tests.rs](crates/ui-egui/src/i18n/tests.rs)
- [crates/ui-egui/src/icon_data.rs](crates/ui-egui/src/icon_data.rs)
- [crates/ui-egui/src/shortcut_editor.rs](crates/ui-egui/src/shortcut_editor.rs)
- [crates/ui-egui/src/tests_labels.rs](crates/ui-egui/src/tests_labels.rs)
- [docs/brand/LICENSE-brand.txt](docs/brand/LICENSE-brand.txt)

</details>



This page details VectorCraft's internationalization (i18n) subsystem, TSV localization catalogs, lookup mechanisms, label testing frameworks, icon data registries, asset directory layout, and strict licensing/attribution policies governed by `ASSETS.md`.

---

## 1. Internationalization (i18n) Architecture and TSV Catalogs

VectorCraft's UI localization is designed to keep core command identifiers, control channels, CLI interfaces, and MCP protocols strictly English-based, while presenting localized strings to human users in the egui frontend. Core UI strings in source code serve as default lookup keys. At render time, a per-language TSV catalog maps these keys to translated display text.

Supported languages are registered statically in `crates/ui-egui/src/i18n/mod.rs` via the `LANGUAGES` array [crates/ui-egui/src/i18n/mod.rs:63-80]`. Each language is represented by a `LangInfo` struct:

```rust
pub struct LangInfo {
    pub code: &'static str,
    pub name: &'static str,
    pub source: &'static str,
    pub plural: fn(u64) -> usize,
    pub complete_menus: bool,
    catalog: OnceLock<Catalog>,
}
```
*Sources: `crates/ui-egui/src/i18n/mod.rs` [crates/ui-egui/src/i18n/mod.rs:30-43]*

The current language registry includes:
- **`en`**: English (built-in fallback source language) [crates/ui-egui/src/i18n/mod.rs:64]
- **`ja`**: Japanese (`include_str!("ja.tsv")`) [crates/ui-egui/src/i18n/mod.rs:67]
- **`cs`**: Czech (`include_str!("cs.tsv")`) [crates/ui-egui/src/i18n/mod.rs:69]
- **`zh-hant`**: Traditional Chinese (`include_str!("zh-hant.tsv")`) [crates/ui-egui/src/i18n/mod.rs:72-80]

### TSV Catalog Format
Catalog files (`*.tsv`) use tab-separated values with the following column structure:
```text
context <TAB> source <TAB> translation
```
- **Empty context**: Plain UI strings [crates/ui-egui/src/i18n/cs.tsv:2].
- **`@id` context**: Command-ID-keyed strings used by menu items to ensure translations survive English text rewording [crates/ui-egui/src/i18n/cs.tsv:2].
- **`@plural` context**: Plural-aware entries supporting pipe-delimited forms (`one|other` or `one|few|other`) [crates/ui-egui/src/i18n/cs.tsv:2].

Sources: `crates/ui-egui/src/i18n/mod.rs` [crates/ui-egui/src/i18n/mod.rs:1-80], `crates/ui-egui/src/i18n/cs.tsv` [crates/ui-egui/src/i18n/cs.tsv:1-11].

---

## 2. Localization Lookup Flow & Resolution Pipeline

When the application starts or user preferences change, the system resolves the active language. If the `interfaceLanguage` preference is set to `auto` or an unknown code, VectorCraft probes the operating system locale using `candidates()` and `lang_from_tag()` [crates/ui-egui/src/i18n/mod.rs:145-169].

```mermaid
graph TD
    OSLocale["OSLocaleTag(e.g., 'zh_TW.UTF-8')"] --> Candidates["ui_egui::i18n::candidates()"]
    Candidates --> Normalize["Normalize & Split Base Parts"]
    Normalize --> LangMap["ui_egui::i18n::lang_from_tag()"]
    LangReg["ui_egui::i18n::LANGUAGES"] --> LangMap
    LangMap --> ActiveLang["ui_egui::i18n::Lang"]
    ActiveLang --> LazyParse["ui_egui::i18n::LangInfo::catalog()"]
    LazyParse --> CatalogParse["ui_egui::i18n::catalog::Catalog::parse()"]
    CatalogParse --> TSVData["TSV Catalog Source(e.g., zh-hant.tsv)"]
```
*Sources: `crates/ui-egui/src/i18n/mod.rs` [crates/ui-egui/src/i18n/mod.rs:143-169]*

Lookup functions provided by the i18n module include:
- `t()` / `tl!` macro: Standard plain string lookup for the active UI language.
- `tr(lang, text)`: Explicit language string lookup.
- `tr_ctx(lang, context, text)`: Contextual string lookup for homographs.
- `tr_id(lang, id, fallback)`: Command-ID lookup with English fallback.
- `trn(lang, n, singular, plural)`: Plural-aware formatting with `{n}` replacement.
- `fmt(text, args)`: Placeholder interpolation supporting translator reordering [crates/ui-egui/src/i18n/mod.rs:15-22].

Sources: `crates/ui-egui/src/i18n/mod.rs` [crates/ui-egui/src/i18n/mod.rs:1-22].

---

## 3. Label Tests & Catalog Consistency

To prevent missing translations, corrupted placeholders, or broken command bindings, VectorCraft enforces strict test gates in `crates/ui-egui/src/i18n/tests.rs` and `crates/ui-egui/src/tests_labels.rs`.

```mermaid
graph TD
    TestRunner["Cargo Test Suite"] --> CatalogTest["ui_egui::i18n::tests::bundled_catalogs_are_consistent"]
    TestRunner --> LabelTest["ui_egui::tests_labels::painted_text"]
    CatalogTest --> ParseEntries["ui_egui::i18n::catalog::parse_entries()"]
    ParseEntries --> CheckDupes["Validate Unique (Context, Source) Pairs"]
    ParseEntries --> CheckPlaceholders["Match Placeholders Between Source & Translation"]
    ParseEntries --> CheckCmdID["Validate @id Against UI_COMMANDS & command_specs()"]
    LabelTest --> HeadlessFrame["egui Context Headless Frame Run"]
    HeadlessFrame --> ShapeCollect["Collect Painted Text Shapes"]
```
*Sources: `crates/ui-egui/src/i18n/tests.rs` [crates/ui-egui/src/i18n/tests.rs:115-150], `crates/ui-egui/src/tests_labels.rs` [crates/ui-egui/src/tests_labels.rs:18-44]*

Key validation rules checked during testing:
1. **Placeholder parity**: Source and target strings must contain identical placeholder tokens (e.g., `{n}`, `{name}`) [crates/ui-egui/src/i18n/tests.rs:136-140].
2. **Command ID validity**: Every `@id` tag in TSV catalogs must correspond to an active command in `UI_COMMANDS` or `command_specs()` [crates/ui-egui/src/i18n/tests.rs:144-148].
3. **Ellipsis consistency**: Plain strings ending with an ellipsis (`…`) must retain the ellipsis in translation [crates/ui-egui/src/i18n/tests.rs:141-143].
4. **Neutral feature wording**: `tests_labels.rs` verifies that UI elements avoid proprietary product names and maintain descriptive feature terminology (e.g., stroke profiles, legacy clipboard options) [crates/ui-egui/src/tests_labels.rs:1-120].

Sources: `crates/ui-egui/src/i18n/tests.rs` [crates/ui-egui/src/i18n/tests.rs:1-151], `crates/ui-egui/src/tests_labels.rs` [crates/ui-egui/src/tests_labels.rs:1-120].

---

## 4. Icon Data and Icon Subsystem

Icons rendered in panels, toolbars, and dialogs are embedded directly into the binary at compile time via `crates/ui-egui/src/icon_data.rs`. The `ICONS` static slice maps string identifiers to raw SVG byte arrays using `include_bytes!` [crates/ui-egui/src/icon_data.rs:4-89].

- **Lucide Icons**: General-purpose UI icons (ISC licensed, with upstream Feather derivations under MIT) [NOTICE:15].
- **VectorCraft Native Icons (`dc-*`)**: Custom vector tool icons, alignment glyphs, and specialized UI indicators drawn specifically for VectorCraft [crates/ui-egui/src/icon_data.rs:32-89].

Sources: `crates/ui-egui/src/icon_data.rs` [crates/ui-egui/src/icon_data.rs:1-89], `NOTICE` [NOTICE:10-15].

---

## 5. Assets Directory, Fonts, and Attribution Policy

VectorCraft enforces a strict non-code asset management and licensing policy documented in `ASSETS.md` [ASSETS.md:1-5].

```mermaid
graph TD
    BuildInput["Optional CRAFT_FONTS_DIR Environment Variable"] --> FontInclusion["Embed Japanese Fonts: BIZ UDPGothic, Shippori Mincho"]
    BundledAssets["assets/ Directory"] --> AppIcons["assets/app-icon/ (Engraved Dragon App Icon)"]
    BundledAssets --> UI denne Fonts["assets/fonts/ (Source Sans 3, Inter, JetBrains Mono)"]
    BundledAssets --> IconSVGs["assets/icons/*.svg (Lucide + dc-*)"]
    AppIcons --> AttribCheck["cargo xtask assets / cargo xtask ci Validation Gate"]
    UI Fonts --> AttribCheck
    IconSVGs --> AttribCheck
    AttribCheck --> ASSETS_MD["ASSETS.md Attribution Table & NOTICE File"]
```
*Sources: `ASSETS.md` [ASSETS.md:1-37], `NOTICE` [NOTICE:1-37]*

### Policy Highlights
1. **Clean-room Compliance**: VectorCraft contains **no Adobe iconography, images, artwork, presets, swatch/brush/symbol/pattern libraries, or ICC profiles** [ASSETS.md:5].
2. **Automated CI Validation**: `cargo xtask assets` (integrated into `cargo xtask ci`) verifies that every non-code asset present in the repository is exhaustively documented in `ASSETS.md` [ASSETS.md:3].
3. **Font Sourcing & `CRAFT_FONTS_DIR`**: Standard Latin UI and document fonts (Source Sans 3, Source Serif 4, Inter, JetBrains Mono) are bundled under the SIL Open Font License 1.1 [NOTICE:16-18]. Japanese typography for official releases is injected optionally via `CRAFT_FONTS_DIR` referencing the `storytold/craft-fonts` repository [ASSETS.md:9-11].
4. **Brand Assets**: Logos and wordmarks in `docs/brand/` are proprietary trademarks of the ArtCraft Team and are governed separately under `docs/brand/LICENSE-brand.txt` [NOTICE:6-8, docs/brand/LICENSE-brand.txt:1-43].

Sources: `ASSETS.md` [ASSETS.md:1-37], `NOTICE` [NOTICE:1-37], `docs/brand/LICENSE-brand.txt` [docs/brand/LICENSE-brand.txt:1-43].

---

# Page: Automation Interfaces

# Automation Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/ui-egui/src/dialogs/mod.rs](crates/ui-egui/src/dialogs/mod.rs)
- [crates/ui-egui/src/io.rs](crates/ui-egui/src/io.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/mcp.md](docs/mcp.md)

</details>



The automation and programmatic control subsystem of VectorCraft enables external AI agents, CLI scripts, automation harnesses, and WebAssembly extensions to interact with the application [docs/mcp.md:3-5](), [docs/control-protocol.md:3-15](). It exposes engine functions, UI actions, document inspection trees, and plug-in hosts through standardized protocols [docs/mcp.md:42-51](), [docs/control-protocol.md:16-32]().

---

## 7.1. MCP Server

For details, see [MCP Server](#7.1).

`vectorcraft-cli mcp` implements a Model Context Protocol server over stdio using newline-delimited JSON-RPC 2.0 [docs/mcp.md:3-5](). The server operates via two distinct backends managed by `vectorcraft-cli`:
- **Remote Backend**: Connects to a running GUI instance via `--connect 127.0.0.1:<port>`, forwarding tool invocations over the live control protocol so operators can observe real-time canvas updates [docs/mcp.md:9-11]().
- **Headless Backend**: Instantiates an in-process engine session (`vectorcraft_engine::Session`) paired with a CPU rasterizer, allowing agents to execute tools, inspect data models, and export assets without a visible window [docs/mcp.md:9-13]().

The MCP server exposes tool definitions, resource templates (`vectorcraft://document`, `vectorcraft://object/{id}`), predefined prompt workflows, and structured logging capabilities [docs/mcp.md:42-51]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentPromptRequests"] --> B["MCPProtocolClient"]
    end
    subgraph "CodeEntitySpace"
        B --> C["vectorcraft_cli::mcp"]
        C --> D{"BackendSelection"}
        D -->|"vectorcraft-cli mcp --connect"| E["vectorcraft_app::control_server"]
        D -->|"vectorcraft-cli mcp --headless"| F["vectorcraft_engine::Session"]
        E --> G["vectorcraft_engine::Session::execute"]
        F --> G
    end
```
Sources: [docs/mcp.md:3-15](), [docs/mcp.md:42-51](), [crates/engine/src/lib.rs:1-50]()

---

## 7.2. Control Protocol

For details, see [Control Protocol](#7.2).

When launched with `--control <port>`, VectorCraft opens a loopback TCP JSON-lines server [docs/control-protocol.md:3-4](). Each incoming line represents a single JSON-RPC style request (`{"id": 1, "method": "...", "params": {...}}`), mapping directly to engine execution, inspection APIs, pointer input simulation, and dialog manipulation [docs/control-protocol.md:3-37]().

Key methods supported by the control protocol include:
- `engine.execute`: Runs arbitrary engine and UI commands through `vectorcraft_engine::Session::execute` [docs/control-protocol.md:16-18]()
- `document.inspect`: Returns the layer hierarchy, node selection, and undo history state [docs/control-protocol.md:20]()
- `ui.inspect`: Reports active tools, UI view properties, window dimensions, and performance metrics [docs/control-protocol.md:21]()
- `ui.pointer`: Synthesizes precise mouse events (down, drag, up, move) against tool state machines [docs/control-protocol.md:25]()
- `ui.dialog.*`: Populates form fields and confirms modal dialogs programmatically [docs/control-protocol.md:28]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["ExternalAutomationScript"] --> I["TCPJSONLinesClient"]
    end
    subgraph "CodeEntitySpace"
        I --> J["vectorcraft_app::control_server"]
        J --> K["vectorcraft_engine::Session::execute"]
        J --> L["vectorcraft_app::VectorcraftApp::run"]
        J --> M["vectorcraft_app::state::UiState"]
    end
```
Sources: [docs/control-protocol.md:3-37](), [crates/engine/src/lib.rs:1-50](), [crates/ui-egui/src/menus.rs:1-6]()

---

## 7.3. Plugins

For details, see [Plugins](#7.3).

The plugin architecture (`crates/plugins`) provides a WebAssembly host API enabling third-party modules to extend VectorCraft capabilities [crates/ui-egui/src/io.rs:20-28](). Loaded via `plugin.install` or drop-in file opening operations [crates/ui-egui/src/io.rs:20-28](), plugins integrate seamlessly into the command registry, custom tool loops, and dialog binding frameworks (`crates/ui-egui/src/dialogs/mod.rs`) [crates/ui-egui/src/dialogs/mod.rs:51]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N["UserPluginLoadRequest"] --> O["FileOpenDialogOrDrop"]
    end
    subgraph "CodeEntitySpace"
        O --> P["vectorcraft_ui::io::open_bytes"]
        P --> Q["vectorcraft_engine::cmd::plugin::EXTS"]
        Q --> R["vectorcraft_engine::cmd::plugin::install"]
        R --> S["vectorcraft_plugins::HostApi"]
    end
```
Sources: [crates/ui-egui/src/io.rs:20-87](), [crates/ui-egui/src/dialogs/mod.rs:51-129]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/vectorcraft-cli/src/main.rs](apps/vectorcraft-cli/src/main.rs)
- [crates/doc/src/graph.rs](crates/doc/src/graph.rs)
- [crates/engine/src/cmd/fileio/encode.rs](crates/engine/src/cmd/fileio/encode.rs)
- [crates/engine/src/cmd/fileio/export.rs](crates/engine/src/cmd/fileio/export.rs)
- [crates/engine/src/cmd/fileio/mod.rs](crates/engine/src/cmd/fileio/mod.rs)
- [crates/engine/src/cmd/fileio/tests.rs](crates/engine/src/cmd/fileio/tests.rs)
- [crates/engine/src/cmd/graph.rs](crates/engine/src/cmd/graph.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_eyedropper.rs](crates/engine/src/tests_eyedropper.rs)
- [crates/engine/src/tests_file.rs](crates/engine/src/tests_file.rs)
- [crates/engine/tests/color_settings.rs](crates/engine/tests/color_settings.rs)
- [crates/geom/src/recognize.rs](crates/geom/src/recognize.rs)
- [crates/mcp/src/headless.rs](crates/mcp/src/headless.rs)
- [crates/mcp/src/lib.rs](crates/mcp/src/lib.rs)
- [crates/mcp/src/logging.rs](crates/mcp/src/logging.rs)
- [crates/mcp/src/prompts.rs](crates/mcp/src/prompts.rs)
- [crates/mcp/src/resources.rs](crates/mcp/src/resources.rs)
- [crates/mcp/src/server.rs](crates/mcp/src/server.rs)
- [crates/mcp/src/tests.rs](crates/mcp/src/tests.rs)
- [crates/mcp/src/tests_fileio.rs](crates/mcp/src/tests_fileio.rs)
- [crates/mcp/src/tests_protocol.rs](crates/mcp/src/tests_protocol.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)
- [crates/mcp/tests/protocol_props.rs](crates/mcp/tests/protocol_props.rs)
- [crates/tools/src/extra.rs](crates/tools/src/extra.rs)

</details>



## Purpose and Scope

The `vectorcraft-mcp` crate provides a Model Context Protocol (MCP) server implementation for programmatic control of VectorCraft. It enables AI agents, automated scripts, and external tools to query document state, execute editing commands, manage tools, and perform file I/O operations via JSON-RPC over standard input/output (`stdio`).

Sources: [crates/mcp/src/tools.rs:1-822](), [apps/vectorcraft-cli/src/main.rs:1-153]()

---

## 1. JSON-RPC Protocol & Stdio Framing

The MCP server operates via line-delimited JSON-RPC 2.0 messages over `stdio`. The `Server` struct manages client handshakes, method routing, and protocol compliance (such as error code formatting for parse errors `-32700` and unknown methods `-32601`).

```mermaid
graph TD
    subgraph "Transport Layer"
    A["Stdin Stream"] -->|Buffered Line| B["Server::handle_line"]
    B -->|JSON Reply| C["Stdout Stream"]
    end

    subgraph "Server Control Flow"
    B --> D{{"JSON-RPC Method?"}}
    D -->|"initialize"| E["Protocol Version Negotiation"]
    D -->|"tools/list"| F["tool_definitions()"]
    D -->|"tools/call"| G["Backend Execution"]
    D -->|"ping"| H["Empty Result"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: JSON-RPC message framing and method dispatch through `Server`.*

Sources: [crates/mcp/src/tests.rs:38-86](), [apps/vectorcraft-cli/src/main.rs:150-153]()

---

## 2. Remote vs Headless Backends

The MCP server abstracts execution behind the `Backend` trait, supporting two primary deployment models:

- **Headless Backend (`Headless`)**: Embeds an in-process engine `Session` alongside a CPU `Renderer`. This mode is self-contained and does not require a running desktop GUI instance.
- **Remote Backend (`Remote`)**: Connects over TCP JSON-lines to an active desktop application instance running a control server (typically started via `vectorcraft --control 7979` or `DEFAULT_ADDR`).

```mermaid
graph TD
    subgraph "CLI Entrypoint"
    A["vectorcraft-cli mcp"] --> B{{"Backend Selection"}}
    end

    subgraph "Backend Implementations"
    B -->|"--headless"| C["Headless::with_document()"]
    B -->|"--connect ADDR"| D["Remote::connect(ADDR)"]
    B -->|"Default"| E{"TCP Ping Default Addr?"}
    E -->|Success| D
    E -->|Failure| C
    end

    subgraph "Underlying Engine"
    C --> F["Session + Renderer"]
    D --> G["TCP Stream Control Protocol"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Resolution flow between `Headless` and `Remote` backends inside `vectorcraft-cli`.*

Sources: [crates/mcp/src/headless.rs:11-145](), [apps/vectorcraft-cli/src/main.rs:121-145]()

---

## 3. Tool Definitions and Execution

MCP tools are cataloged via `tool_definitions()`, returning JSON Schema descriptions for input parameters and read-only hints. Execution results are wrapped in `ToolResult` structures containing content blocks and an `is_error` flag.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Agent Request: Draw a Rectangle"] --> B["Tool: draw_shape"]
    end

    subgraph "Code Entity Space"
    B --> C["tools::tool_definitions()"]
    C --> D["Headless::exec()"]
    D --> E["Session::execute()"]
    E --> F["vectorcraft_engine::cmd::fileio / shape"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: Mapping high-level agent tool calls to engine command execution functions.*

### Core Tools Table

| Tool Name | Read-Only | Description |
| :--- | :---: | :--- |
| `list_commands` | Yes | Lists available engine commands matching optional filters. |
| `run_command` | No | Executes arbitrary engine commands with JSON parameter payloads. |
| `inspect_document` | Yes | Returns artboard configuration, layer hierarchy, selection, and history. |
| `inspect_ui` | No | Returns UI state, active tool, panel layouts, and viewport settings (desktop only). |
| `select_tool` | No | Switches active tools (e.g., `selection`, `pen`, `rectangle`). |
| `pointer_gesture` | No | Simulates pointer event sequences (down, drag, up, move) in document coordinates. |

Sources: [crates/mcp/src/tools.rs:1-152](), [crates/mcp/src/headless.rs:115-125](), [crates/engine/src/inspect.rs:68-96]()

---

## 4. Resources, Prompts, and Logging

- **Resources (`resources.rs`)**: Exposes readable document files, templates, and metadata structures via URI endpoints.
- **Prompts (`prompts.rs`)**: Provides structured system prompts and task templates optimized for LLM agents interacting with vector graphics.
- **Logging (`logging.rs`)**: Integrates with the standard `log` facade through `logging::install()`, piping engine events and debug messages back through MCP logging notification channels when requested by the client via `logging/setLevel`.

Sources: [apps/vectorcraft-cli/src/main.rs:147-149](), [crates/mcp/src/tests.rs:81-84]()

---

## 5. Protocol and End-to-End Tests

The MCP test suite validates protocol conformance, JSON-RPC framing errors, and headless end-to-end workflows.

- `crates/mcp/src/tests.rs` verifies framing parsing rules, method initialization handshake negotiation, and JSON schema validity across all defined tools.
- `crates/mcp/src/tests_fileio.rs` exercises file opening across all supported formats (PDF, AI, SVG, templates), native saving, and export behavior parity between remote sockets and headless sessions.

Sources: [crates/mcp/src/tests.rs:38-170](), [crates/mcp/src/tests_fileio.rs:30-147]()

---

# Page: Control Protocol

# Control Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/dialogs/mod.rs](crates/ui-egui/src/dialogs/mod.rs)
- [crates/ui-egui/src/io.rs](crates/ui-egui/src/io.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/mcp.md](docs/mcp.md)

</details>



## Purpose and Scope

The control protocol provides a TCP JSON-lines interface enabling external processes, automated testing harnesses, and Model Context Protocol (MCP) remote backends to programmatically drive, inspect, and automate a running VectorCraft application instance. Initiated via the `--control <port>` command-line flag, the protocol exposes the entire command registry, document state, UI state, pointer event stream, and dialog machinery over a local loopback socket.

Sources: [docs/mcp.md:7-13](), [docs/control-protocol.md:1-15](), [crates/ui-egui/src/control.rs:1-24]()

---

## Transport Layer and Server Architecture

The control server binds exclusively to loopback (`127.0.0.1:<port>`) to prevent remote network exposure. It processes newline-delimited JSON-RPC style objects where each line represents a distinct request. 

### Server Security and Connection Limits
* **Strict Line Parsing:** Every incoming line must be a valid JSON object containing a string `method` field. `id` and `params` are optional [docs/control-protocol.md:6-7].
* **Rejection Criteria:** Non-JSON input, JSON arrays, primitive numbers, objects missing the `method` field, invalid UTF-8, or lines exceeding 4 MiB trigger an immediate error reply (`{"ok": false, "error": "… closing the connection"}`) followed by a forced TCP connection closure [docs/control-protocol.md:7-10].
* **HTTP Smuggling Defense:** Standard HTTP request lines (such as cross-origin `fetch` attempts from web pages) fail validation immediately and drop the socket [docs/control-protocol.md:10-12].
* **Concurrency Cap:** A maximum of 16 simultaneous connections are served. Excess connections receive an immediate error line and closure [docs/control-protocol.md:12-14].

Sources: [docs/control-protocol.md:3-15]()

---

## Request/Response Schema and Message Routing

Requests are dispatched to `crate::control::handle` within the egui frontend loop. Each request follows a standard JSON object structure, and responses preserve correlation via the `id` field.

```mermaid
graph TD
    Client["TCP Client"] -->|"JSON Line"| Server["control_server.rs"]
    Server -->|"ControlRequest"| Handler["control::handle()"]
    Handler -->|"engine.execute"| AppRun["VectorcraftApp::run()"]
    Handler -->|"ui.pointer"| ToolExec["vectorcraft_tools::PointerEvent"]
    Handler -->|"document.inspect"| Inspect["inspect::*"]
    AppRun -->|"Outcome::Done"| Client
    ToolExec -->|"Outcome::Done"| Client
    Inspect -->|"Outcome::Done"| Client
```
*Figure 1: Control Protocol Routing & Execution Pipeline.*

Sources: [docs/control-protocol.md:3-5](), [crates/ui-egui/src/control.rs:33-46](), [crates/ui-egui/src/control.rs:107-139]()

---

## Core Method Categories

The control protocol supports a comprehensive set of inspection and execution methods implemented across `crates/ui-egui/src/control.rs` and the engine layers:

| Method Category | Methods | Description |
|---|---|---|
| **Engine Execution** | `engine.execute`, `ui.menu.invoke`, `command` | Executes any registered engine command or UI menu action with JSON parameters [crates/ui-egui/src/control.rs:111-116]. |
| **Command Discovery** | `engine.commands` | Enumerates all engine and UI commands, including descriptions, shortcuts, and enablement states [crates/ui-egui/src/control.rs:66-72, 117]. |
| **Inspection** | `document.inspect`, `ui.inspect` | Returns document summaries, layer trees, tool configurations, canvas geometry, and background task statuses [crates/ui-egui/src/control.rs:74-89, 118-119]. |
| **Menu & Context** | `ui.menu.list`, `ui.contextMenu.list` | Flattens the application menu tree and current selection context menu paths [crates/ui-egui/src/control.rs:120-121]. |
| **Tool Control** | `ui.tool.select`, `ui.tool.list` | Selects active drawing/editing tools and lists available tool groups [crates/ui-egui/src/control.rs:122-123]. |
| **Pointer Simulation** | `ui.pointer` | Feeds synthetic `PointerEvent` sequences (`down`, `drag`, `up`, `move`, `doubleclick`) directly into active tools [crates/ui-egui/src/control.rs:124-139]. |
| **Dialog Driving** | `ui.dialog.set`, `ui.dialog.confirm`, `ui.dialog.cancel` | Populates and commits modal dialog form fields bound in `UiState::dialog` [crates/ui-egui/src/dialogs/mod.rs:1-8, docs/control-protocol.md:28]. |
| **Headless Rendering** | `ui.screenshot`, `ui.render` | Captures window frame buffers or renders active artboards to PNG files [docs/control-protocol.md:29-30]. |

Sources: [docs/control-protocol.md:16-37](), [crates/ui-egui/src/control.rs:66-139](), [crates/ui-egui/src/dialogs/mod.rs:1-8]()

---

## Dialog Driving and Tool Interaction Flow

Modal dialogs and complex interactions (such as gradient stops or perspective grid manipulation) interact with the control protocol via `UiState` and command specs. 

```mermaid
graph TD
    Req["ui.dialog.set / confirm"] -->|"params"| State["UiState::dialog"]
    State -->|"DialogSpec::body"| Form["form::grid()"]
    Form -->|"DialogSpec::confirm"| Exec["DialogResult"]
    Exec -->|"Session::execute"| Engine["vectorcraft_engine"]
    PointerReq["ui.pointer"] -->|"PointerEvent"| ToolState["vectorcraft_tools::Tool"]
    ToolState -->|"Action Transaction"| Engine
```
*Figure 2: Dialog and Pointer State Machine Mapping.*

Sources: [docs/control-protocol.md:28-34](), [crates/ui-egui/src/control.rs:124-139](), [crates/ui-egui/src/dialogs/mod.rs:100-156]()

---

# Page: Plugins

# Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/ui-egui/src/dialogs/confirm.rs](crates/ui-egui/src/dialogs/confirm.rs)
- [crates/ui-egui/src/dialogs/effect.rs](crates/ui-egui/src/dialogs/effect.rs)
- [crates/ui-egui/src/dialogs/export_for_screens.rs](crates/ui-egui/src/dialogs/export_for_screens.rs)
- [crates/ui-egui/src/dialogs/flatten.rs](crates/ui-egui/src/dialogs/flatten.rs)
- [crates/ui-egui/src/dialogs/form.rs](crates/ui-egui/src/dialogs/form.rs)
- [crates/ui-egui/src/dialogs/new_document.rs](crates/ui-egui/src/dialogs/new_document.rs)
- [crates/ui-egui/src/dialogs/office_export.rs](crates/ui-egui/src/dialogs/office_export.rs)
- [crates/ui-egui/src/dialogs/plugin.rs](crates/ui-egui/src/dialogs/plugin.rs)
- [crates/ui-egui/src/dialogs/recolor.rs](crates/ui-egui/src/dialogs/recolor.rs)
- [crates/ui-egui/src/dialogs/tests.rs](crates/ui-egui/src/dialogs/tests.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)

</details>



The `crates/plugins` subsystem provides the plugin host API, WebAssembly runtime execution environment, example plugins, and user interface dialog integration for VectorCraft [crates/ui-egui/src/dialogs/plugin.rs:1-10](). This architecture allows third-party extensions to register custom object filters, live effects, and parameter-driven dialog workflows while maintaining clean-room isolation and transactional safety.

---

## 1. Plugin Architecture and Manifests

Plugins are loaded as WebAssembly modules that declare their metadata, execution kind, and parameter schemas through a manifest structure [crates/ui-egui/src/dialogs/plugin.rs:10-12](). 

The registry manages two primary plugin categories defined by `Kind`:
- **Object Filters**: Executed via the `Object › Plugins` menu, mapping to actions such as `plugin.dialog` and `plugin.run` [crates/ui-egui/src/dialogs/plugin.rs:36-52]().
- **Live Effects**: Integrated into the `Effect › Plugins` submenu, invoking either direct application or parameter dialogs via `effect.dialog` [crates/ui-egui/src/dialogs/plugin.rs:56-65]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ObjectPluginsMenu"] --> B["OpenPluginDialog"]
        C["EffectPluginsMenu"] --> D["ConfigureLiveEffect"]
    end
    subgraph "CodeEntitySpace"
        E["crates/ui-egui/src/dialogs/plugin.rs:object_menu"] --> F["crates/ui-egui/src/dialogs/plugin.rs:open"]
        G["crates/ui-egui/src/dialogs/effect.rs:open"] --> H["vectorcraft_plugins::effect::installed"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
```
*Sources: [crates/ui-egui/src/dialogs/plugin.rs:36-86](), [crates/ui-egui/src/dialogs/effect.rs:56-92]()*

Sources: [crates/ui-egui/src/dialogs/plugin.rs:10-86](), [crates/ui-egui/src/dialogs/effect.rs:56-92]()

---

## 2. Plugin Dialog Integration

When an object filter or effect plugin specifies runtime parameters, the UI layer generates a dynamic dialog container [crates/ui-egui/src/dialogs/plugin.rs:5-8](). 

The dialog lifecycle is managed by `Dialog` state structures [crates/ui-egui/src/dialogs/plugin.rs:69-86]() containing schema field bindings [crates/ui-egui/src/dialogs/form.rs:149-156]() and live preview capabilities [crates/ui-egui/src/dialogs/plugin.rs:101-103]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        I["UserSelectsPlugin"] --> J["ParametricDialogRender"]
        J --> K["LivePreviewExecution"]
        K --> L["CommitUndoTransaction"]
    end
    subgraph "CodeEntitySpace"
        M["crates/ui-egui/src/dialogs/plugin.rs:open"] --> N["crates/ui-egui/src/dialogs/form.rs:schema_fields"]
        N --> O["crates/ui-egui/src/dialogs/form.rs:preview"]
        O --> P["crates/ui-egui/src/dialogs/plugin.rs:confirm"]
    end
    I --> M
    J --> N
    K --> O
    L --> P
```
*Sources: [crates/ui-egui/src/dialogs/plugin.rs:67-108](), [crates/ui-egui/src/dialogs/form.rs:149-156]()*

Sources: [crates/ui-egui/src/dialogs/plugin.rs:67-108](), [crates/ui-egui/src/dialogs/form.rs:149-156]()

---

## 3. Execution Pipeline and Command Dispatch

Plugin actions interface with the core engine through registered command specifications [crates/engine/src/cmd/mod.rs:51](). Depending on whether the plugin exposes a parameter schema, the host either triggers immediate execution via `plugin.run` or opens the dialog handler `plugin.dialog` [crates/ui-egui/src/dialogs/plugin.rs:67-79]().

| Command / API | Role | Target Module |
| :--- | :--- | :--- |
| `plugin.dialog` | Opens parameterized filter dialogs | [crates/ui-egui/src/dialogs/plugin.rs:69-86]() |
| `plugin.run` | Executes object filters with parameters | [crates/ui-egui/src/dialogs/plugin.rs:21]() |
| `plugin.reload` | Reloads installed WebAssembly modules | [crates/ui-egui/src/dialogs/plugin.rs:49]() |
| `effect.dialog` | Configures live-effect plug-ins | [crates/ui-egui/src/dialogs/effect.rs:56-92]() |

Sources: [crates/ui-egui/src/dialogs/plugin.rs:21-86](), [crates/ui-egui/src/dialogs/effect.rs:56-92](), [crates/engine/src/cmd/mod.rs:51]()

---

# Page: Build, Testing and Release

# Build, Testing and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/development.md](docs/development.md)
- [docs/releasing.md](docs/releasing.md)
- [xtask/src/brands.rs](xtask/src/brands.rs)

</details>



This section provides an overview of the quality gates, continuous integration (CI) pipelines, automation tasks, and cross-platform packaging for VectorCraft. VectorCraft relies on rigorous automated verification, strict no-panic safety checks [AGENTS.md:29-36](), a dedicated task runner [xtask/src/brands.rs:1-65](), and automated packaging for desktop and web targets [docs/releasing.md:3-52]().

As a parent page, this document outlines the high-level architecture of the build and release subsystems. For deep technical details, refer to the following child pages:
- [Testing Strategy](#8.1) — Covers inline `tests_*.rs` modules, integration tests, property tests, testkit fixtures, raster comparison, fuzz testing, and command sweeps.
- [xtask Automation](#8.2) — Covers workspace task automation subcommands (`layers`, `brands`, `assets`, `bundle`, `version`, `ci`).
- [CI Workflows and Packaging](#8.3) — Covers GitHub Actions workflows (`release.yml`, freebsd, windows-arm64, packaging-lint) and packaging scripts under `packaging/` for macOS, Windows MSI, Linux, FreeBSD, and WebAssembly.

---

## 8.1. Testing Strategy

VectorCraft enforces robust test coverage and automated validation across all crates, ensuring correctness for geometry, document mutations, rendering pipelines, and data serialization. The test architecture spans unit tests, integration suites, property-based testing, fuzz harnesses, and deterministic raster comparisons.

For comprehensive details on inline modules, test oracles, and fuzzing harnesses, see [Testing Strategy](#8.1).

Sources:
- `AGENTS.md:29-36`

---

## 8.2. xtask Automation

Workspace automation is driven through `cargo xtask`, a custom task runner implemented in `xtask/` that manages layering rules, brand compliance checks, asset attribution, version management, and full CI validation [AGENTS.md:24-42](). 

### Architecture to Code Mapping: xtask Subcommands

```mermaid
graph TD
  User["Developer / CI"] -->|Run Command| CargoXtask["cargo xtask entrypoint"]
  CargoXtask -->|Layers Check| LayersMod["xtask::layers"]
  CargoXtask -->|Brand Lint| BrandsMod["xtask::brands"]
  CargoXtask -->|Asset Validation| AssetsMod["xtask::assets"]
  CargoXtask -->|Version Management| VersionMod["xtask::version"]
  CargoXtask -->|CI Pipeline Orchestration| CIMod["xtask::ci"]

  classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class CargoXtask,LayersMod,BrandsMod,AssetsMod,VersionMod,CIMod default;
```

For detailed specifications on individual xtask subcommands and enforcement logic, see [xtask Automation](#8.2).

Sources:
- `AGENTS.md:24-42`
- `xtask/src/brands.rs:1-65`

---

## 8.3. CI Workflows and Packaging

Releases and automated checks are driven by GitHub Actions workflows alongside platform-specific packaging scripts in `packaging/` [docs/releasing.md:3-52](). Every push to the `release` branch compiles native binaries across macOS, Windows, Linux, and FreeBSD, along with a WebAssembly build for browser deployment [docs/releasing.md:3-52]().

### Release and Packaging Pipeline Architecture

```mermaid
graph TD
  GitHubRelease["Release Branch Push"] --> ReleaseWorkflow[".github/workflows/release.yml"]
  
  ReleaseWorkflow --> MacOSBuild["packaging/macos/package.sh"]
  ReleaseWorkflow --> WinBuild["packaging/windows/package.ps1"]
  ReleaseWorkflow --> LinuxBuild["packaging/linux/package.sh"]
  ReleaseWorkflow --> WebBuild["apps/vectorcraft-web (Trunk)"]

  MacOSBuild --> DMG["vectorcraft-<v>-macos-universal.dmg"]
  WinBuild --> MSI["vectorcraft-<v>-windows-x64.msi"]
  LinuxBuild --> AppImage["vectorcraft-<v>-linux-x86_64.AppImage"]
  WebBuild --> WebZip["vectorcraft-web-<v>.zip"]

  classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class GitHubRelease,ReleaseWorkflow,MacOSBuild,WinBuild,LinuxBuild,WebBuild,DMG,MSI,AppImage,WebZip default;
```

For full details on workflow triggers, signing procedures, notarization, and platform installers, see [CI Workflows and Packaging](#8.3).

Sources:
- `docs/releasing.md:3-52`
- `docs/development.md:1-26`

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/graph.rs](crates/doc/src/graph.rs)
- [crates/engine/src/cmd/distortcmds.rs](crates/engine/src/cmd/distortcmds.rs)
- [crates/engine/src/cmd/fileio/load.rs](crates/engine/src/cmd/fileio/load.rs)
- [crates/engine/src/cmd/fileio/native.rs](crates/engine/src/cmd/fileio/native.rs)
- [crates/engine/src/cmd/fileio/save.rs](crates/engine/src/cmd/fileio/save.rs)
- [crates/engine/src/cmd/graph.rs](crates/engine/src/cmd/graph.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_eyedropper.rs](crates/engine/src/tests_eyedropper.rs)
- [crates/engine/tests/color_settings.rs](crates/engine/tests/color_settings.rs)
- [crates/engine/tests/command_sweep.rs](crates/engine/tests/command_sweep.rs)
- [crates/engine/tests/import_fuzz.rs](crates/engine/tests/import_fuzz.rs)
- [crates/format/src/lib.rs](crates/format/src/lib.rs)
- [crates/geom/src/recognize.rs](crates/geom/src/recognize.rs)
- [crates/mcp/src/headless.rs](crates/mcp/src/headless.rs)
- [crates/mcp/src/tests.rs](crates/mcp/src/tests.rs)
- [crates/pathops/src/pathfinder.rs](crates/pathops/src/pathfinder.rs)
- [crates/pathops/tests/common/mod.rs](crates/pathops/tests/common/mod.rs)
- [crates/pathops/tests/prop_pathops.rs](crates/pathops/tests/prop_pathops.rs)
- [crates/pathops/tests/props.rs](crates/pathops/tests/props.rs)
- [crates/pathops/tests/regressions.rs](crates/pathops/tests/regressions.rs)
- [crates/testkit/src/strategies.rs](crates/testkit/src/strategies.rs)
- [crates/tools/src/distort.rs](crates/tools/src/distort.rs)
- [crates/tools/src/distort/perspective.rs](crates/tools/src/distort/perspective.rs)
- [crates/tools/src/extra.rs](crates/tools/src/extra.rs)

</details>



## Purpose and Scope
The VectorCraft testing strategy enforces strict robustness, correctness, and regression prevention across its 7-layer architecture. Because the application requires clean-room reliability and zero panics under malformed inputs (`AGENTS.md › Robustness`), the testing apparatus spans inline unit tests, comprehensive command sweeps, property-based import fuzzing, and raster/state invariant comparisons managed by `vectorcraft-testkit`.

Sources: `[crates/engine/tests/import_fuzz.rs:1-12]()`, `[crates/engine/tests/command_sweep.rs:1-10]()`

---

## Inline and Component Unit Tests
Core domain logic, geometry kernels, path operations, and engine commands contain inline `mod tests` and `tests_*.rs` modules. These test discrete functions in isolation. For instance, `crates/engine/src/tests.rs` exercises session initialization, shape creation (`rect`), undo/redo history stacks, grouping/ungrouping, layer locking, and fill/stroke transformations. Similarly, crates like `vectorcraft-tools` (`crates/tools/src/distort.rs`) contain component-level tests verifying tool lookup and node distortion mappings.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["Session::new()" ] --> B["Session::execute()" ]
    B --> C["vectorcraft_engine::tests::create_and_undo_redo" ]
    B --> D["vectorcraft_engine::tests::group_ungroup" ]
    E["distort::create()" ] --> F["vectorcraft_tools::distort::tests::create_covers_all_distort_tools" ]

    Sources: ["crates/engine/src/tests.rs:1-28](), ["crates/engine/src/tests.rs:38-52](), ["crates/tools/src/distort.rs:144-162]()
```
Sources: `[crates/engine/src/tests.rs:1-160]()`, `[crates/tools/src/distort.rs:136-176]()`

---

## Command Sweep and Invariant Checking
The integration test suite includes an exhaustive command sweep (`crates/engine/tests/command_sweep.rs`) that evaluates every registered command against multiple document fixture states (`Fixture::ALL`). 

The command sweep verifies that:
1. Every command spec returned by `command_specs()` is well-formed with unique identifiers and valid documentation [crates/engine/tests/command_sweep.rs:36-51]().
2. Calling every command with empty parameters (`{}`) in every fixture state returns an `Ok` or `Err` result without panicking [crates/engine/tests/command_sweep.rs:54-64]().
3. No command leaves an active interaction open [crates/engine/tests/command_sweep.rs:27-29]().
4. Fuzzed "junk" parameters generated by `junk_params()` and `structured_junk()` do not corrupt document trees or cause unhandled exceptions [crates/engine/tests/command_sweep.rs:143-180]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    NL1["Every Registered Command"] --> NL2["Junk Parameter Fuzzing"]
    NL2 --> NL3["Tree & State Invariant Checks"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    CE1["command_specs()"] --> CE2["probe(Fixture, id, params)"]
    CE2 --> CE3["catch_quiet()"]
    CE3 --> CE4["check_session(&s)"]
    end

    Sources: ["crates/engine/tests/command_sweep.rs:21-33](), ["crates/engine/tests/command_sweep.rs:36-51](), ["crates/engine/tests/command_sweep.rs:143-173]()
```
Sources: `[crates/engine/tests/command_sweep.rs:1-180]()`

---

## Property Testing and Import Fuzzing
To guarantee that untrusted or damaged files never crash the application, VectorCraft employs `proptest` suites such as `crates/engine/tests/import_fuzz.rs`. This test suite generates mutated, truncated, and hostile inputs for SVG attributes, PDF streams, DXF structures, and swatch/style libraries.

The `survive` helper function uses `vectorcraft_testkit::catch_quiet` to catch potential panics while attempting to import, render via `vectorcraft_render::Renderer`, export to SVG/PDF, and save through `vectorcraft_format::save_file`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    A["Untrusted / Hostile Input Stream"] --> B["Proptest Strategy Generator"]
    B --> C["Safe Import & Panic Guard"]
    C --> D["Render, Export & Roundtrip Verification"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    E["arb_svg_attr() / arb_num()"] --> F["survive(what, import)"]
    F --> G["vectorcraft_testkit::catch_quiet()"]
    G --> H["vectorcraft_render::Renderer::render_region()"]
    end

    Sources: ["crates/engine/tests/import_fuzz.rs:13-26](), ["crates/engine/tests/import_fuzz.rs:29-45](), ["crates/engine/tests/import_fuzz.rs:80-117]()
```
Sources: `[crates/engine/tests/import_fuzz.rs:1-117]()`

---

## Testkit Fixtures, Invariants, and Raster Comparison
The `vectorcraft-testkit` crate supplies rich predefined sessions (e.g., `rich_session`) and validation utilities (`check_session`, `check_all`) to ensure document model integrity. Integration tests across crates use these fixtures to test complex workflows such as MCP server framing [crates/mcp/src/tests.rs:39-66](), tool schema validation [crates/mcp/src/tests.rs:100-141](), and headless end-to-end command execution [crates/mcp/src/tests.rs:145-170]().

Sources: `[crates/engine/tests/import_fuzz.rs:16-18]`, `[crates/mcp/src/tests.rs:1-170]()`

---

# Page: xtask Automation

# xtask Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/development.md](docs/development.md)
- [docs/releasing.md](docs/releasing.md)
- [xtask/src/assets.rs](xtask/src/assets.rs)
- [xtask/src/brands.rs](xtask/src/brands.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/version.rs](xtask/src/version.rs)

</details>



## Purpose and Scope

The `xtask` workspace tooling package (`xtask/`) coordinates build tasks, packaging, and quality gates for VectorCraft via Cargo custom subcommands (`cargo xtask <command>`) [xtask/src/main.rs:1-32](). Built entirely in pure Rust using `std` and `serde_json`, it invokes external tools (`cargo`, `git`, `tar`, `curl`) deterministically through `std::process::Command` [xtask/src/main.rs:1-5]() without handwritten shell scripts. This page details the implementation, validation logic, and code structures backing `xtask` subcommands including `layers`, `brands`, `assets`, `bundle`, `version`, and `ci`.

Sources: `xtask/src/main.rs:1-32`

---

## Workspace Tooling Architecture and Command Dispatch

The entry point for all workspace tasks is `fn main() -> ExitCode` in `xtask/src/main.rs` [xtask/src/main.rs:34-61](). Arguments are parsed from standard environment parameters, matching subcommand tokens to respective modules and executing functions [xtask/src/main.rs:35-53]().

```mermaid
graph TD
    User["UserInvocation"] --> Main["xtask::main() [xtask/src/main.rs:34]"]
    Main --> Match{"Command Match"}
    Match -->|"assets"| Assets["assets::run() [xtask/src/assets.rs:52]"]
    Match -->|"brands"| Brands["brands::run() [xtask/src/brands.rs:52]"]
    Match -->|"layers"| Layers["cmd_layers() [xtask/src/main.rs:101]"]
    Match -->|"wasm"| Wasm["cmd_wasm() [xtask/src/main.rs:150]"]
    Match -->|"ci"| CI["cmd_ci() [xtask/src/main.rs:167]"]
    Match -->|"version"| Version["version::run() [xtask/src/version.rs:78]"]
    Match -->|"bundle"| Bundle["bundle::run() [xtask/src/bundle.rs]"]
    Match -->|"ico"| ICO["ico::run() [xtask/src/ico.rs]"]
    Match -->|"stats"| Stats["stats::run() [xtask/src/stats.rs]"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for command dispatch in `xtask/src/main.rs`.*

Helper utilities provide access to workspace metadata [xtask/src/main.rs:93-99](), repository file inventories via `git ls-files` [xtask/src/main.rs:68-79](), and cargo command builder wrappers [xtask/src/main.rs:81-85]().

Sources: `xtask/src/main.rs:34-99`

---

## Crate Layering Enforcement (`layers`)

The `layers` subcommand enforces workspace architectural boundaries defined in `plan/architecture.md §3` [xtask/src/main.rs:101-133](). By parsing workspace metadata obtained via `cargo metadata --format-version 1 --no-deps` [xtask/src/main.rs:93-99](), `xtask/src/layers.rs` validates that lower-level crates do not depend on higher-level workspace members or prohibited graphical frontends (such as egui/eframe/winit/rfd).

```mermaid
graph TD
    Meta["CargoMetadata [xtask/src/main.rs:93]"] --> ParseLayers["layers::from_metadata() [xtask/src/layers.rs]"]
    ParseLayers --> InspectDeps["layers::check() [xtask/src/layers.rs]"]
    InspectDeps --> Violations{"Violations Found?"}
    Violations -->|"Yes"| ErrExit["Return Err(layering violation count) [xtask/src/main.rs:127]"]
    Violations -->|"No"| Success["Print OK and Exit SUCCESS [xtask/src/main.rs:123]"]
```
*Figure 2: Data flow and validation pipeline for the `cargo xtask layers` quality gate.*

`cmd_layers()` classifies workspace crates, inspects dependency vectors (distinguishing normal, dev, and build dependencies), formats the architectural layout table, and returns a failure exit code if violations exist [xtask/src/main.rs:101-133]().

Sources: `xtask/src/main.rs:93-133`, `xtask/src/layers.rs`

---

## Brand Compliance Scanning (`brands`)

The `brands` subcommand (`xtask/src/brands.rs`) scans user-visible text to ensure compliance with product naming rules (prohibiting references to third-party proprietary products or companies like Adobe, Illustrator, Photoshop, Pantone, etc., unless marked with a legacy exception comment `brand-ok`) [xtask/src/brands.rs:1-37]().

```mermaid
graph TD
    RepoFiles["repo_files() [xtask/src/main.rs:68]"] --> ScanBrands["brands::scan() [xtask/src/brands.rs:68]"]
    ScanBrands --> KindCheck{"kind_of(path)"}
    KindCheck -->|"Rust Source"| RustScan["scan_rust() [xtask/src/brands.rs:120]"]
    KindCheck -->|"Cargo Manifest"| ManifestScan["scan_lines() [xtask/src/brands.rs:110]"]
    KindCheck -->|"Text / Packaging"| TextScan["scan_lines() [xtask/src/brands.rs:110]"]
    RustScan --> CheckAllow{"Contains brand-ok?"}
    ManifestScan --> CheckAllow
    TextScan --> CheckAllow
    CheckAllow -->|"No"| TermMatch["terms_in() DENY list [xtask/src/brands.rs:135]"]
    TermMatch --> HitRecord["Collect Hit Struct [xtask/src/brands.rs:42]"]
    HitRecord --> ReportError["brands::run() returns Err [xtask/src/brands.rs:52]"]
```
*Figure 3: Natural Language Space to Code Entity Space mapping for brand validation logic.*

`scan_rust()` parses Rust source files while ignoring test modules (`#[cfg(test)]`, `tests/`, `benches/`, and files ending in `_tests.rs` or `tests.rs`) and evaluates string literals for whole-word matches against the `DENY` constant array [xtask/src/brands.rs:18-33, 103-144]().

Sources: `xtask/src/brands.rs:1-144`

---

## Asset Attribution Enforcement (`assets`)

The `assets` subcommand (`xtask/src/assets.rs`) ensures that every binary asset, font, image, icon, or test fixture present in the repository is explicitly attributed within `ASSETS.md` [xtask/src/assets.rs:1-62]().

`is_asset()` evaluates whether a file path falls under monitored directories (`assets/`, `docs/images/`, `examples/`) or matches recognized asset extensions (such as `.png`, `.svg`, `.ttf`, `.vectorcraft`, `.icc`, etc.) [xtask/src/assets.rs:9-45](). `missing()` verifies that each detected asset path appears wrapped in backticks (e.g., `` `path` ``) inside `ASSETS.md` [xtask/src/assets.rs:47-50]().

Sources: `xtask/src/assets.rs:1-62`

---

## Single Source Version Management (`version`)

The `version` subcommand (`xtask/src/version.rs`) manages the workspace version stored in the root `Cargo.toml` under `[workspace.package]` [xtask/src/version.rs:1-16]().

Key functions provided by `xtask/src/version.rs`:
* `read(manifest: &str) -> Result<String, String>`: Extracts the workspace version string [xtask/src/version.rs:9-16]().
* `replace(manifest: &str, new: &str) -> Result<String, String>`: Safely replaces the version line while preserving byte-for-byte formatting and line endings (LF or CRLF) [xtask/src/version.rs:18-38]().
* `validate(v: &str) -> Result<(), String>`: Enforces SemVer rules (MAJOR.MINOR.PATCH with optional pre-release tags) [xtask/src/version.rs:40-57]().
* `run(root: &Path, args: &[&str]) -> Result<(), String>`: Executes version queries or atomic updates (writing to `target/Cargo.toml.xtask-version` before atomic rename) followed by refreshing `Cargo.lock` entries [xtask/src/version.rs:78-107]().

Sources: `xtask/src/version.rs:1-107`

---

## CI Pipeline and Auxiliary Subcommands

The `ci` subcommand (`cmd_ci()` in `xtask/src/main.rs`) executes a sequence of quality gate steps, aborting on the first failure [xtask/src/main.rs:167-253]().

```mermaid
graph TD
    CIEntry["cargo xtask ci [xtask/src/main.rs:167]"] --> StepFmt["fmt --all -- --check"]
    StepFmt --> StepClippy["clippy -D warnings"]
    StepClippy --> StepTest["cargo test --workspace"]
    StepTest --> StepAssets["cargo xtask assets"]
    StepAssets --> StepBrands["cargo xtask brands"]
    StepBrands --> StepLayers["cargo xtask layers"]
    StepLayers --> StepWasm["cargo xtask wasm"]
    StepWasm --> CISuccess["All Quality Gates Passed"]
```
*Figure 4: Execution sequence of the `cargo xtask ci` pipeline.*

Additional auxiliary subcommands implemented in `xtask/` include:
* `wasm`: Checks that L0–L5 crates and `ui-egui` compile cleanly for the `wasm32-unknown-unknown` target [xtask/src/main.rs:135-165]().
* `bundle`: Assembles `dist/VectorCraft.app` on macOS embedding app icons from `assets/app-icon/vectorcraft.icns` [xtask/src/bundle.rs]().
* `ico`: Packs multiple PNG icons into a Windows `.ico` file [xtask/src/ico.rs]().
* `stats`: Counts tests and lines of code per crate with optional exact harness queries [xtask/src/stats.rs]().
* `corpus`: Manages test corpora locations and downloads optional suites like PngSuite [xtask/src/main.rs:43]().

Sources: `xtask/src/main.rs:43, 135-254`, `xtask/src/bundle.rs`, `xtask/src/ico.rs`, `xtask/src/stats.rs`

---

# Page: CI Workflows and Packaging

# CI Workflows and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [.gitignore](.gitignore)
- [crates/text/build.rs](crates/text/build.rs)
- [packaging/.shellcheckrc](packaging/.shellcheckrc)
- [packaging/env.sh](packaging/env.sh)
- [packaging/freebsd/package.sh](packaging/freebsd/package.sh)
- [packaging/linux/ai.storyteller.vectorcraft.desktop](packaging/linux/ai.storyteller.vectorcraft.desktop)
- [packaging/linux/ai.storyteller.vectorcraft.metainfo.xml.in](packaging/linux/ai.storyteller.vectorcraft.metainfo.xml.in)
- [packaging/linux/ai.storyteller.vectorcraft.mime.xml](packaging/linux/ai.storyteller.vectorcraft.mime.xml)
- [packaging/linux/flatpak/ai.storyteller.vectorcraft.yml](packaging/linux/flatpak/ai.storyteller.vectorcraft.yml)
- [packaging/linux/nfpm.yaml](packaging/linux/nfpm.yaml)
- [packaging/macos/Info.plist.in](packaging/macos/Info.plist.in)
- [packaging/web/README.md](packaging/web/README.md)
- [packaging/windows/package.ps1](packaging/windows/package.ps1)
- [packaging/windows/vectorcraft.wxs](packaging/windows/vectorcraft.wxs)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/src/bundle.rs](xtask/src/bundle.rs)

</details>



## Purpose and Scope
This page documents the continuous integration (CI) automation pipelines, GitHub Actions workflows, xtask bundling tasks, and multi-platform packaging configurations for VectorCraft. It details how source code from workspace crates (`apps/vectorcraft`, `vectorcraft-cli`, etc.) is compiled, verified across diverse host operating systems (including FreeBSD and Windows ARM64), statically analyzed by lint suites, and assembled into production-grade installers and packages for macOS, Windows, Linux, FreeBSD, and the Web.

---

## 1. GitHub Actions CI Workflows

VectorCraft relies on specialized GitHub Actions workflows to govern pull requests, pushes to release branches, and cross-platform compilation verification.

### Release Pipeline (`release.yml`)
The release workflow triggers on pushes to the `release` branch or manual dispatch inputs [.github/workflows/release.yml:9-18] (`workflow_dispatch`). It executes within a restricted GitHub Actions environment (`release`) that stores code-signing certificates and secrets [.github/workflows/release.yml:38]. 

The pipeline consists of:
1. **Version Resolution (`version` job)**: Reads target versions from `Cargo.toml` via `packaging/env.sh` or optional input overrides, validating semantic version constraints [.github/workflows/release.yml:45-54].
2. **macOS Universal Build**: Compiles targets for `aarch64-apple-darwin` and `x86_64-apple-darwin`, signs entitlements, and notarizes the application bundle [.github/workflows/release.yml:63-102].
3. **Windows Architecture Matrix**: Compiles for `x86_64-pc-windows-msvc`, `i686-pc-windows-msvc`, and cross-compiles `aarch64-pc-windows-msvc` using MSI generation scripts [.github/workflows/release.yml:113-165].
4. **Linux Distribution Matrix**: Assembles binary packages requiring `glibc >= 2.35` [.github/workflows/release.yml:173-176].

Sources: [.github/workflows/release.yml:1-176]()

### FreeBSD VM Execution (`freebsd.yml`)
Because GitHub does not natively provide FreeBSD runner infrastructure, the project utilizes the `vmactions/freebsd-vm` action [.github/workflows/freebsd.yml:41]. This job spins up a FreeBSD 14 virtual machine inside an Ubuntu runner container to compile workspace targets and run tests [.github/workflows/freebsd.yml:27-61]. It configures build dependencies using `pkg install` (including `libxkbcommon`, `wayland`, `vulkan-loader`, and `gtk3`) and sets the `CRAFT_FONTS_DIR` environment variable to link required test typography assets [.github/workflows/freebsd.yml:50-60]. A separate packaging job verifies tarball generation and layout compliance [.github/workflows/freebsd.yml:62-105].

Sources: [.github/workflows/freebsd.yml:1-104]()

### Windows ARM64 Verification (`windows-arm64.yml`)
Windows ARM64 binaries are cross-compiled on standard `windows-latest` x64 runners and packaged into an MSI installer [.github/workflows/windows-arm64.yml:34-59]. The workflow then downloads the generated artifact onto a hosted `windows-11-arm` runner (`install` job) to execute real-world validation:
- Installs the MSI package via `msiexec.exe /i` [.|.github/workflows/windows-arm64.yml:71-76].
- Inspects portable PE headers to verify that installed binaries target the `0xAA64` (ARM64) machine architecture [.|.github/workflows/windows-arm64.yml:79-85].
- Executes `vectorcraft-cli.exe --version` natively to verify process execution [.|.github/workflows/windows-arm64.yml:87-91].
- Uninstalls the MSI cleanly to ensure no orphaned files remain in `Program Files` [.|.github/workflows/windows-arm64.yml:92-95].

Sources: [.github/workflows/windows-arm64.yml:1-95]()

### Packaging Linting Gate (`packaging-lint.yml`)
To catch configuration drift without spending compute resources on Rust cargo builds, the `packaging-lint.yml` workflow runs static checks on PRs touching workflows or packaging scripts [.github/workflows/packaging-lint.yml:1-12]. It runs:
- `actionlint` to validate GitHub workflow syntax [.github/workflows/packaging-lint.yml:31-35].
- `shellcheck` across all shell scripts [.github/workflows/packaging-lint.yml:36-37].
- PowerShell script abstract syntax tree (AST) validation [.github/workflows/packaging-lint.yml:38-46].
- `xmllint` and `appstreamcli` to validate desktop entries, AppStream metadata, and macOS Property List (`.plist`) files [.github/workflows/packaging-lint.yml:47-57].

Sources: [.github/workflows/packaging-lint.yml:1-57]()

```mermaid
graph TD
    Trigger["Push to release / PR"] --> Lint["packaging-lint.yml"]
    Trigger --> Ver["version job release.yml"]
    Ver --> Mac["macos job (Universal)"]
    Ver --> Win["windows job (x64, x86, arm64)"]
    Ver --> Lin["linux job (glibc >= 2.35)"]
    Ver --> FBSD["freebsd.yml (VM runner)"]
    Ver --> WinARM["windows-arm64.yml (ARM runner test)"]
    
    Mac --> Artifacts["dist/release/ Archives"]
    Win --> Artifacts
    Lin --> Artifacts
    FBSD --> Artifacts
    WinARM --> Artifacts

    subcode1[".github/workflows/release.yml"]
    subcode2[".github/workflows/freebsd.yml"]
    subcode3[".github/workflows/windows-arm64.yml"]
    subcode4[".github/workflows/packaging-lint.yml"]
```
*Figure 1: Overview of CI workflow routing and validation dependencies.*

Sources: [.github/workflows/release.yml:1-176](), [.github/workflows/freebsd.yml:1-104](), [.github/workflows/windows-arm64.yml:1-95](), [.github/workflows/packaging-lint.yml:1-57]()

---

## 2. Desktop Platform Packaging Subsystems

Each target platform possesses dedicated packaging scripts and manifests that translate compiled release binaries into deployable artifacts.

### Windows MSI & Portable Packages (`packaging/windows/`)
Windows packaging is coordinated by `packaging/windows/package.ps1` and structured via the WiX Toolset v5 manifest `packaging/windows/vectorcraft.wxs` [packaging/windows/vectorcraft.wxs:3-5, packaging/windows/package.ps1:1-21].

- **Static CRT Linking**: Cargo builds inject `target-feature=+crt-static` flags into the target profile, linking the C runtime statically so that neither the MSI nor the portable zip requires installing the Visual C++ Redistributable [packaging/windows/package.ps1:59-62].
- **PE Header Verification**: `package.ps1` reads compiled Portable Executable headers via `Get-PeHeader` to guarantee that machine types (`0x8664`, `0x14C`, or `0xAA64`) match the requested architecture and that subsystem bits distinguish between GUI (`vectorcraft.exe`, subsystem `2`) and Console (`vectorcraft-cli.exe`, subsystem `3`) [packaging/windows/package.ps1:74-85].
- **WiX Installer Specs**: The MSI file (`vectorcraft.wxs`) performs a per-machine installation into `ProgramFiles6432Folder`, registers Start Menu shortcuts, and creates an `App Paths` registry key (`HKLM\Software\Microsoft\Windows\CurrentVersion\App Paths\vectorcraft.exe`) so users can launch the application directly from the Windows Run dialog [packaging/windows/vectorcraft.wxs:11-52].

Sources: [packaging/windows/vectorcraft.wxs:1-59](), [packaging/windows/package.ps1:1-131]()

### macOS Universal Bundle & App Format (`xtask/src/bundle.rs`, `packaging/macos/`)
macOS packaging wraps compiled binaries into standard Apple `.app` application bundles [xtask/src/bundle.rs:1-4]. 

- **App Structure**: `cargo xtask bundle` constructs `dist/VectorCraft.app/Contents` containing `MacOS/VectorCraft`, `MacOS/vectorcraft-cli`, and `Resources/VectorCraft.icns` [xtask/src/bundle.rs:17-23].
- **Property List (`Info.plist.in`)**: Defines bundle metadata, minimum deployment targets (`LSMinimumSystemVersion` set to `11.0` for Big Sur/Metal support), and Uniform Type Identifiers (`UTExportedTypeDeclarations`) registering custom file types such as `.vectorcraft` and legacy `.drawcraft` extensions [packaging/macos/Info.plist.in:13-72].

Sources: [xtask/src/bundle.rs:1-96](), [packaging/macos/Info.plist.in:1-73]()

### Linux DEB/RPM via NFPM (`packaging/linux/`)
Linux packages are structured via `packaging/linux/nfpm.yaml`, which integrates with `nfpm` to generate `.deb` and `.rpm` files [packaging/linux/nfpm.yaml:1-12]. 

- **Dynamic Dependencies**: Because binaries link only `glibc` and `libgcc_s` directly, lower-level display server and GPU libraries (such as `libxkbcommon0`, `libvulkan1`, and EGL drivers) are declared as package dependencies or recommendations rather than strict ELF `NEEDED` records [packaging/linux/nfpm.yaml:25-44].
- **File Hierarchy**: Binaries are installed into `/usr/bin/vectorcraft` and `/usr/bin/vectorcraft-cli`, while desktop files, MIME XML definitions, and metainfo markup are mapped into `/usr/share/` paths [packaging/linux/nfpm.yaml:57-67].

Sources: [packaging/linux/nfpm.yaml:1-70]()

### FreeBSD Tarball Layout (`packaging/freebsd/`)
The FreeBSD packaging script (`packaging/freebsd/package.sh`) compiles the binaries and stages a hierarchical `/usr/local`-style directory structure before compressing it into a release tarball [packaging/freebsd/package.sh:1-10].

```
vectorcraft-<version>-freebsd-<arch>/
├── bin/
│   ├── vectorcraft
│   └── vectorcraft-cli
└── share/
    ├── applications/ai.storyteller.vectorcraft.desktop
    ├── icons/hicolor/
    ├── metainfo/ai.storyteller.vectorcraft.metainfo.xml
    ├── mime/packages/ai.storyteller.vectorcraft.xml
    └── doc/vectorcraft/
        ├── NOTICE
        └── OFL-*.txt
```

Sources: [packaging/freebsd/package.sh:1-70]()

```mermaid
graph TB
    subgraph "Build Inputs"
        Crates["Workspace Crates (apps/, crates/)"]
    end

    Crates --> WinBuild["packaging/windows/package.ps1<br/>(Static CRT + PE Validation)"]
    Crates --> MacBuild["xtask/src/bundle.rs<br/>(VectorCraft.app & Info.plist)"]
    Crates --> LinBuild["packaging/linux/nfpm.yaml<br/>(DEB/RPM Metadata)"]
    Crates --> FbsdBuild["packaging/freebsd/package.sh<br/>(/usr/local Tarball Structure)"]

    WinBuild --> WinOut["vectorcraft-windows-*.msi<br/>vectorcraft-windows-*-portable.zip"]
    MacBuild --> MacOut["dist/VectorCraft.app"]
    LinBuild --> LinOut["vectorcraft_*.deb<br/>vectorcraft-*.rpm"]
    FbsdBuild --> FbsdOut["vectorcraft-*-freebsd-*.tar.gz"]

    subcode1["packaging/windows/package.ps1"]
    subcode2["xtask/src/bundle.rs"]
    subcode3["packaging/linux/nfpm.yaml"]
    subcode4["packaging/freebsd/package.sh"]
```
*Figure 2: Multi-platform packaging transformation pathways.*

Sources: [packaging/windows/package.ps1:1-131](), [xtask/src/bundle.rs:1-96](), [packaging/linux/nfpm.yaml:1-70](), [packaging/freebsd/package.sh:1-70]()

---

## 3. Web Distribution & WASM Hosting

VectorCraft compiles to WebAssembly (`vectorcraft-web`) via `Trunk` for static browser deployment [packaging/web/README.md:1-4].

### Static Hosting Requirements
The release bundle `vectorcraft-web-<version>.zip` contains no server-side logic and can be hosted on any static file server, CDN bucket, or cloud storage container [packaging/web/README.md:3-13]. 

| Setting / Rule | Requirement | Reason |
| :--- | :--- | :--- |
| **MIME Type** | `application/wasm` for `.wasm` files [packaging/web/README.md:24] | Browsers refuse to stream-compile WebAssembly payloads under incorrect MIME types. |
| **Compression** | Gzip or Brotli precompression enabled [packaging/web/README.md:27] | Reduces download size from ~13 MB to ~5 MB. |
| **Caching** | `Cache-Control: public, max-age=31536000, immutable` for hashed files [packaging/web/README.md:30] | Content hashes allow aggressive client-side caching. |
| **Secure Context** | HTTPS or `http://localhost` [packaging/web/README.md:32] | Required for WebGPU capabilities and clipboard API interactions. |

Sources: [packaging/web/README.md:1-52]()

### Renderer Selection and Fallback Flags
By default, the web client initializes using **WebGPU** when supported by the browser runtime, automatically falling back to **WebGL2** [packaging/web/README.md:78-79]. Users or embedders can override renderer selection using URL query parameters:
- `?webgl`: Forces the WebGL2 backend in the event of browser driver faults [packaging/web/README.md:84].
- `?cpu`: Forces the software CPU canvas rendering fallback path [packaging/web/README.md:85].

Sources: [packaging/web/README.md:76-89]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [crates/doc/src/appearance.rs](crates/doc/src/appearance.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/engine/src/cmd/fileio/pdf.rs](crates/engine/src/cmd/fileio/pdf.rs)
- [crates/engine/src/cmd/fileio/tests_pdf.rs](crates/engine/src/cmd/fileio/tests_pdf.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/pdf/src/encrypt.rs](crates/pdf/src/encrypt.rs)
- [crates/pdf/src/export.rs](crates/pdf/src/export.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/patch.rs](crates/pdf/src/patch.rs)
- [crates/pdf/src/settings.rs](crates/pdf/src/settings.rs)
- [crates/pdf/src/tests_settings.rs](crates/pdf/src/tests_settings.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/ui-egui/src/dialogs/mod.rs](crates/ui-egui/src/dialogs/mod.rs)
- [crates/ui-egui/src/dialogs/save_pdf.rs](crates/ui-egui/src/dialogs/save_pdf.rs)
- [crates/ui-egui/src/io.rs](crates/ui-egui/src/io.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/development.md](docs/development.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/releasing.md](docs/releasing.md)
- [xtask/src/brands.rs](xtask/src/brands.rs)

</details>



## Purpose and Scope

This page provides full technical definitions of VectorCraft-specific architectural, geometric, rendering, and domain-specific terms. Each entry includes code pointers to the underlying Rust types, functions, and files that implement the concept, bridging natural language descriptions with concrete code entities.

---

## 1. Engine and Document State Core

### Session
The top-level execution context for the vector engine, managing active documents, global preferences, clipboard contents, and system state.
* **Code Pointer**: `crates/engine/src/lib.rs` (Session struct)
* **Implementation**: Acts as the central dispatcher for [`Session::execute`](crates/engine/src/lib.rs:1-5) which handles both engine and UI commands uniformly across the desktop app, CLI, and MCP server.

### DocState
Per-document editing state container wrapping the persistent document tree, selection set, undo history stack, revision counter, and view flags.
* **Code Pointer**: `crates/engine/src/lib.rs` (`DocState` struct, lines 90-141)
* **Implementation**: Maintains `doc` (`Arc<Document>`), `selection` (`Selection`), `history` (`History`), `revision` (`u64`), and active isolation containers.

### Interaction
An in-progress pointer drag or gesture session snapshot where live previews are applied without committing permanent undo steps until completion.
* **Code Pointer**: `crates/engine/src/lib.rs` (`Interaction` struct, lines 75-88)
* **Implementation**: Stores the intermediate document state, selection, and an optional preview pair (`preview: Option<(String, Value)>`) used to render feedback during tool drags.

### revision
A monotonic integer counter incremented on every structural, selection, or view-only modification within a `DocState`.
* **Code Pointer**: `crates/engine/src/lib.rs` (`DocState::revision`, line 99)
* **Implementation**: Used by UI components and state checkers to determine when to re-render or poll updates, distinct from a dirty flag (`DocState::is_dirty`).

### CoW node tree
A persistent, immutable data structure representing the document tree where children are wrapped in `Arc<Node>`, utilizing Copy-on-Write semantics.
* **Code Pointer**: `crates/doc/src/lib.rs` (lines 1-5), `crates/doc/src/node.rs`
* **Implementation**: Edits traverse through `Document::node_mut`, cloning only nodes on the path from the root to the edited node, making undo snapshots exceptionally cheap.

### Action transaction
A single atomic sequence of edits encapsulated by command execution or tool event loops that results in a single history undo entry.
* **Code Pointer**: `crates/engine/src/lib.rs` (`HistoryEntry`, lines 59-65)

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["User Gesture / Drag"] --> B["Atomic Undo Step"]
  end
  subgraph "Code Entity Space"
    C["vectorcraft_tools::Tool"] --> D["crates/engine/src/lib.rs:Session::execute"]
    D --> E["crates/engine/src/lib.rs:HistoryEntry"]
  end
```
* **Sources**: `crates/engine/src/lib.rs:59-141`, `crates/doc/src/lib.rs:1-5`, `crates/doc/src/node.rs`

---

## 2. Commands and Architecture

### CommandSpec
The immutable metadata and execution handle for every user-visible or programmatic action in VectorCraft.
* **Code Pointer**: `crates/engine/src/cmd/mod.rs` (`CommandSpec` struct, lines 91-104)
* **Implementation**: Defines stable IDs (e.g., `object.group`), menu paths, default keyboard shortcuts, parameter schemas, enablement predicates (`Enabled`), and run functions (`Run`).

### layer rules
Workspace layering constraints enforced across the 7-layer workspace model to prevent illegal cross-crate dependency violations.
* **Code Pointer**: `xtask/src/layers.rs`
* **Implementation**: Validates dependency directions (e.g., UI crates cannot be imported by engine or core crates) using automated lint checks via `cargo xtask layers`.

### brand-ok
Quality assurance and asset compliance checks ensuring logos, iconography, and visual branding adhere to project design standards.
* **Code Pointer**: `xtask/src/brands.rs`
* **Implementation**: Automated task suite verifying asset integrity and brand guideline adherence during continuous integration builds.

### clean-room
An independent, clean-room reimplementation strategy where all functionality is written from scratch in pure Rust without referencing proprietary source code or reverse-engineered binaries.
* **Code Pointer**: `README.md` (lines 11-15)
* **Implementation**: Ensures safe licensing (MIT OR Apache-2.0) and memory-safe SIMD vector rendering primitives.

```mermaid
graph TD
  subgraph "Natural Language Space"
    F["Clean-Room Design"] --> G["Workspace Layer Enforcement"]
  end
  subgraph "Code Entity Space"
    H["README.md"] --> I["xtask/src/layers.rs"]
    I --> J["xtask/src/brands.rs"]
  end
```
* **Sources**: `crates/engine/src/cmd/mod.rs:91-104`, `xtask/src/layers.rs`, `xtask/src/brands.rs`, `README.md:11-15`

---

## 3. Geometry, Layout, and Artboards

### artboard
A bounded rectangular region within a document serving as the primary canvas area for composition, export, and printing.
* **Code Pointer**: `crates/doc/src/setup.rs`, `crates/pdf/src/export.rs` (lines 105-115)
* **Implementation**: Documents contain an array of artboards (`doc.artboards`), each defining its own coordinate region and dimensions.

### pasteboard
The infinite working surface surrounding and supporting artboards where unassigned or transient artwork can be placed.
* **Code Pointer**: `crates/render/src/lib.rs` (RenderOptions background, lines 70-74)
* **Implementation**: Managed by the view renderer, rendered optionally with custom background color fillings or transparent space.

### bleed / TrimBox / MediaBox
Prepress geometry boundaries defining ink extensions past the final trim size, final page cuts, and physical media bounds.
* **Code Pointer**: `crates/pdf/src/export.rs` (`PageBoxes`, lines 28-29, 70-89)
* **Implementation**: Calculated via `PdfSettings::bleed_of` and translated into `krilla` export specifications for PDF/Print standards.

### Xf
Abbreviation for transformation matrices (`Affine` transforms) mapping document space coordinates to screen or export pixels.
* **Code Pointer**: `crates/geom/` (Affine implementation), `crates/engine/src/lib.rs` (`Affine` import, line 20)
* **Implementation**: Applied during rendering traversals and hit-testing routines to convert client viewports.

### isolation mode
A focused editing state where a specific container object, group, or layer is isolated, greying out and locking all other elements outside the isolation path.
* **Code Pointer**: `crates/engine/src/lib.rs` (`DocState::isolation`, line 106)
* **Implementation**: Alters tree traversal scopes during rendering and user event routing to constrain pointer operations to sub-nodes.
* **Sources**: `crates/doc/src/setup.rs`, `crates/pdf/src/export.rs:28-115`, `crates/render/src/lib.rs:70-74`, `crates/engine/src/lib.rs:20-106`

---

## 4. Appearance, Strokes, and Effects

### appearance stack
An ordered collection of multiple fill layers, stroke layers, and live effects attached to a single object node.
* **Code Pointer**: `crates/doc/src/appearance.rs` (`Appearance` struct, lines 8-84)
* **Implementation**: Allows non-destructive stacking of visual attributes (such as multiple dropshadows, strokes, and tints) evaluated sequentially during rendering.

### knockout group
A compositing group where child objects knock out (erase) underlying opacity within the same group before blending with the backdrop.
* **Code Pointer**: `crates/doc/src/node.rs` (`Knockout` enum, line 65)
* **Implementation**: Evaluated during PDF export and CPU rasterization to handle advanced transparency group interactions.

### opacity mask
A grayscale raster or vector mask defining transparency gradients where white represents total opacity and black represents transparency.
* **Code Pointer**: `crates/doc/src/node.rs` (`OpacityMask`, line 68), `crates/render/src/lib.rs` (`RenderOptions::mask_view`, line 94)
* **Implementation**: Rendered via isolated pass blending to apply complex feathered cuts and luminance-based masking to nodes.

### width profile
A taper curve applied along the length of a stroke path to vary its width dynamically from start to end.
* **Code Pointer**: `crates/doc/src/appearance.rs` (`WidthProfile`, line 57), `crates/doc/src/profiles.rs`
* **Implementation**: Processed by `vectorcraft_render` during stroke outline generation to expand variable-width paths into closed bezier fills.

### flattener preset
Configuration settings that dictate how complex vector transparency, overlapping text, and live effects are converted into flat paths and rasters for legacy or output constraints.
* **Code Pointer**: `crates/ui-egui/src/dialogs/flattener_presets.rs`, `crates/engine/src/cmd/flatten.rs`
* **Implementation**: Manages conversion profiles balancing vector fidelity against rasterization complexity.

### preserve editing
An option during PDF export that embeds the native `.vectorcraft` document payload directly into the PDF container.
* **Code Pointer**: `crates/pdf/src/export.rs` (lines 51-58)
* **Implementation**: Allows documents exported to PDF to be reopened in VectorCraft with full layers, groups, and live effects intact.
* **Sources**: `crates/doc/src/appearance.rs:8-84`, `crates/doc/src/node.rs:65-68`, `crates/render/src/lib.rs:94`, `crates/pdf/src/export.rs:51-58`, `crates/engine/src/cmd/flatten.rs`

---

## 5. Color and Prepress

### spot / global / tint swatch
Specialized color definitions in the swatch library: spot colors represent custom physical inks, global colors update all linked objects when modified, and tints represent percentage variations of base process/spot swatches.
* **Code Pointer**: `crates/doc/src/swatches.rs`, `crates/color/`
* **Implementation**: Managed within the document swatch table and resolved during color space transformations and separations generation.

### color group
A logical grouping or folder of related swatches used for harmonization, recoloring workflows, and theme management.
* **Code Pointer**: `crates/doc/src/swatches.rs` (`SwatchGroup` struct, line 87)
* **Implementation**: Serialized within the document model to organize palettes for tools like the Recolor Artwork dialog.

### registration
A special non-printing or universal printing ink color used for printer target marks and alignment guides that prints on all separation plates simultaneously.
* **Code Pointer**: `crates/doc/src/inks.rs`
* **Implementation**: Handled specially during PDF/Print export generation to ensure crop marks appear on every ink plate.

### ink planes
Color separation channels (Cyan, Magenta, Yellow, Black, plus spot plates) generated during prepress flattening and separations preview.
* **Code Pointer**: `crates/render/src/ink.rs` (`Ink` struct, line 30), `crates/doc/src/inks.rs`
* **Implementation**: Evaluated by the separations panel and print exporter to visualize individual ink plate densities and overprinting behavior.
* **Sources**: `crates/doc/src/swatches.rs`, `crates/doc/src/inks.rs`, `crates/render/src/ink.rs:30`

---

## 6. User Interface, Interactive, and Automation

### MCP (Model Context Protocol)
A JSON-RPC 2.0 protocol server running over stdio enabling AI agents to inspect document hierarchies, execute commands, and run workflow prompts.
* **Code Pointer**: `docs/mcp.md` (lines 1-134), `vectorcraft-cli mcp`
* **Implementation**: Provides two backends (Remote via control socket or Headless in-process engine) exposing 25 tools, resources, and prompt templates.

### control protocol
A loopback TCP JSON-lines server (`--control <port>`) allowing external processes to drive the application UI, execute commands, and inspect state live.
* **Code Pointer**: `docs/control-protocol.md` (lines 1-37), `apps/vectorcraft/src/control_server.rs`
* **Implementation**: Accepts one JSON request per line, routing methods like `engine.execute`, `ui.pointer`, and `document.inspect` directly to the running application shell.

### live_run
A UI preview pattern where widget adjustments (such as slider drags in panels) execute temporary session interactions so sliders provide live rendering feedback without bloating the undo stack.
* **Code Pointer**: `crates/ui-egui/src/panels/mod.rs` (lines 1-5), `crates/ui-egui/src/widgets/`
* **Implementation**: Routes values through session interaction buffers until the user releases the control, committing a single history entry.

### PanelDrag
An egui interaction state governing drag-and-drop operations within panels, such as reordering layers or dragging swatches onto objects.
* **Code Pointer**: `crates/ui-egui/src/panels/layers.rs`, `crates/ui-egui/src/panels/swatches.rs`
* **Implementation**: Intercepts pointer payloads to modify document trees or apply appearance styles via direct drag interaction.
* **Sources**: `docs/mcp.md:1-134`, `docs/control-protocol.md:1-37`, `crates/ui-egui/src/panels/mod.rs:1-5`