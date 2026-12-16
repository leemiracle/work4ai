# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [assets/sbs/functions.sbs](assets/sbs/functions.sbs)
- [crates/engine/src/function_graph_target.rs](crates/engine/src/function_graph_target.rs)
- [crates/formats/examples/standard_function_library/convert.rs](crates/formats/examples/standard_function_library/convert.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)
- [packaging/linux/flatpak-oci.sh](packaging/linux/flatpak-oci.sh)

</details>



MaterialCraft is an open-source, node-based procedural material authoring tool built entirely in Rust [README.md:17-23](). It allows users to construct procedural materials using primitives and functions connected in a node graph, visualize them in real time across 2D textures and 3D models, and export texture maps for external game engines and renderers [README.md:21-23](). The application runs natively on macOS, Windows, Linux, and FreeBSD, as well as in web browsers via WebAssembly [README.md:22-23]().

The repository is structured as a Cargo workspace containing modular crates organized into strict architectural layers (L0 to L5) alongside entrypoint applications [docs/architecture.md:5-31]().

### Layered Architecture

MaterialCraft enforces strict dependency boundaries across crates using automated layer rules verified by `cargo xtask layers` [docs/architecture.md:5-7](). Lower layers provide foundational data structures, image planes, and geometric primitives, while upper layers implement evaluation engines, serialization formats, rendering pipelines, automation servers, and the `egui`-based user interface [docs/architecture.md:10-31]().

```mermaid
graph TD
    subgraph "Natural Language Space: Architectural Layers"
        L5[""UI Shell (egui)""] --> L4[""Automation & RPC (MCP)""]
        L4 --> L3[""Engine, Render & Session""]
        L3 --> L2[""Evaluation & File Formats""]
        L2 --> L1[""Node Library & Operations""]
        L1 --> L0[""Core Model, Image & Geometry""]
    end
```
Sources: [docs/architecture.md:9-31]()

```mermaid
graph TD
    subgraph "Code Entity Space: Workspace Crates & Binaries"
        UI[""materialcraft-ui-egui (crates/ui-egui)""] --> ENG[""materialcraft-engine (crates/engine)""]
        UI --> REN[""materialcraft-render (crates/render)""]
        AUT[""materialcraft-automation (crates/automation)""] --> ENG
        ENG --> EVAL[""materialcraft-eval (crates/eval)""]
        ENG --> FMT[""materialcraft-formats (crates/formats)""]
        EVAL --> NOD[""materialcraft-nodes (crates/nodes)""]
        NOD --> COR[""materialcraft-core (crates/core)""]
        NOD --> IMG[""materialcraft-image (crates/image)""]
        NOD --> GEO[""materialcraft-geom (crates/geom)""]
        APP[""materialcraft (apps/materialcraft)""] --> UI
        CLI[""materialcraft-cli (apps/materialcraft-cli)""] --> AUT
        WEB[""apps/materialcraft-web""] --> UI
    end
```
Sources: [Cargo.toml:3-35](), [docs/architecture.md:9-31]()

---

## 1.1. Workspace Layout and Build

The workspace consists of multiple library crates located under `crates/`, application binaries under `apps/`, and an automation/build utility crate under `xtask/` [Cargo.toml:3-18](). Third-party dependencies are pinned globally, with specific external crates patched for `egui` integration [Cargo.toml:37-116](). Build profiles and layer verification tasks are orchestrated through cargo extensions [Cargo.toml:132-160]().

For details, see [Workspace Layout and Build](#1.1).

Sources: [Cargo.toml:1-117](), [docs/architecture.md:5-7]()

---

## 1.2. Applications and Entrypoints

MaterialCraft provides distinct binary entrypoints for different operational environments: the primary desktop application (`apps/materialcraft`), a headless command-line interface and automation server (`apps/materialcraft-cli`), and a browser target compiled via Trunk (`apps/materialcraft-web`) [Cargo.toml:14-16](), [docs/architecture.md:30](). Each entrypoint initializes logging, manages startup failure handling, and configures the appropriate execution event loop.

For details, see [Applications and Entrypoints](#1.2).

Sources: [Cargo.toml:14-16](), [docs/architecture.md:30]()

---

## 1.3. Contributing and Project Conventions

Development guidelines, coding style enforcement, and pull review standards are maintained via repository documentation rules and continuous integration checks [README.md:33](). Contributors must adhere to strict layering boundaries, test snapshot protocols, and roadmap specifications.

For details, see [Contributing and Project Conventions](#1.3).

Sources: [README.md:33](), [docs/architecture.md:5-7]()

---

# Page: Workspace Layout and Build

# Workspace Layout and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/house-rules.yml](.github/workflows/house-rules.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_STYLE.md](CODE_STYLE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [assets/sbs/functions.sbs](assets/sbs/functions.sbs)
- [crates/engine/src/function_graph_target.rs](crates/engine/src/function_graph_target.rs)
- [crates/formats/examples/standard_function_library/convert.rs](crates/formats/examples/standard_function_library/convert.rs)
- [docs/helpful-pr-review-guidelines.md](docs/helpful-pr-review-guidelines.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose and Scope
This section details the Cargo workspace organization, member crates, dependency layering rules enforced by `cargo xtask`, build optimization profiles, external crate patches, and automated workspace tooling tasks. MaterialCraft is written strictly in Rust with a modular layered architecture, targeting native desktop platforms and WebAssembly without using webview or JS shells [AGENTS.md:54-61]().

Sources: [Cargo.toml:1-35](), [AGENTS.md:54-61]()

---

## Cargo Workspace Members
The workspace is managed under a Cargo workspace resolver [Cargo.toml:1-35]() containing twelve internal member crates and two standalone application binaries, alongside an `xtask` workspace utility crate.

| Crate Path | Package Name | Layer / Role |
| :--- | :--- | :--- |
| `crates/core` | `materialcraft-core` | L0: Base document model, parameters, types |
| `crates/image` | `materialcraft-image` | L1: Copy-on-write image planes and buffers |
| `crates/geom` | `materialcraft-geom` | L1: Meshes, BVH, and geometry utilities |
| `crates/nodes` | `materialcraft-nodes` | L2: Node catalog, atomic nodes, and operations |
| `crates/eval` | `materialcraft-eval` | L2: Cooking pipeline and topological execution |
| `crates/formats` | `materialcraft-formats` | L2: `.sbs` and archive parsing/serialization |
| `crates/engine` | `materialcraft-engine` | L3: Session state, undo/redo, command registry |
| `crates/render` | `materialcraft-render` | L4: CPU ray tracing renderer and BVH |
| `crates/automation` | `materialcraft-automation` | L4: Headless automation and control channels |
| `crates/ui-egui` | `materialcraft-ui-egui` | L5: egui app shell, canvas, and panels |
| `apps/materialcraft` | `materialcraft` | App: Native desktop binary (eframe/wgpu) |
| `apps/materialcraft-cli` | `materialcraft-cli` | App: Headless command line interface |
| `apps/materialcraft-web` | `materialcraft-web` | App: WebAssembly trunk entrypoint |
| `xtask` | `xtask` | Tooling: Workspace verification and packaging |

Sources: [Cargo.toml:1-35]()

---

## Crate Layering Rules and `cargo xtask layers`
To prevent circular dependencies and maintain architectural boundaries, MaterialCraft enforces strict layering rules across workspace crates. These rules are validated by the `cargo xtask layers` command [xtask/src/main.rs:79-109](), which inspects `cargo metadata --no-deps` [xtask/src/main.rs:70-77]() against defined layering tiers (`xtask/src/layers.rs`).

### Crate Layer Architecture
```mermaid
graph TD
  subgraph "L5: App & Shell"
    UI["materialcraft-ui-egui"]
    App["materialcraft (binary)"]
  end

  subgraph "L4: Services"
    Render["materialcraft-render"]
    Automation["materialcraft-automation"]
  end

  subgraph "L3: Engine"
    Engine["materialcraft-engine"]
  end

  subgraph "L2: Domain Logic"
    Nodes["materialcraft-nodes"]
    Eval["materialcraft-eval"]
    Formats["materialcraft-formats"]
  end

  subgraph "L1: Primitives"
    Image["materialcraft-image"]
    Geom["materialcraft-geom"]
  end

  subgraph "L0: Foundations"
    Core["materialcraft-core"]
  end

  UI --> Engine
  Render --> Eval
  Automation --> Engine
  Engine --> Nodes
  Engine --> Eval
  Engine --> Formats
  Nodes --> Image
  Nodes --> Geom
  Eval --> Nodes
  Image --> Core
  Geom --> Core
```
Sources: [xtask/src/main.rs:79-109](), [xtask/src/main.rs:70-77]()

---

## Build Profiles and Optimizations
Custom Cargo profiles are configured in `Cargo.toml` to balance compilation speed, binary size, and pixel-crunching execution performance for heavy image cooking and ray tracing loops [Cargo.toml:132-160]().

*   `[profile.dev]`: Sets `opt-level = 1` for workspace crates while forcing dependencies (`[profile.dev.package."*"]`) to `opt-level = 2` to maintain interactive egui and rendering speeds during debugging [Cargo.toml:129-134]().
*   `[profile.release]`: Enables thin LTO (`lto = "thin"`) and single codegen units (`codegen-units = 1`) [Cargo.toml:135-138]().
*   `[profile.verify]`: Inherits from `release` but sets `lto = false` and `codegen-units = 16` to optimize CI test compilation time [Cargo.toml:141-144]().
*   `[profile.wasm-release]`: Optimized for WebAssembly deployment using `opt-level = "s"`, fat LTO, and explicit optimization overrides targeting `materialcraft-image` and `materialcraft-nodes` at `opt-level = 3` for performance-critical pixel calculations [Cargo.toml:146-160]().

Sources: [Cargo.toml:132-160]()

---

## Patched Dependencies and Vendor Integration
MaterialCraft relies on specialized forks of `egui` and `winit` maintained under the `storytold` organization, alongside vendored dependencies where upstream releases lag behind framework requirements [Cargo.toml:103-116]().

### Dependency Patch Structure
```mermaid
graph TD
  CargoToml["Cargo.toml"] --> PatchIo["[patch.crates-io]"]
  PatchIo --> Egui["egui, eframe, epaint (storytold/egui)"]
  PatchIo --> Winit["winit (storytold/winit)"]
  PatchIo --> Kittest["egui_kittest (storytold/egui)"]
  
  CargoToml --> Vendor["vendor/"]
  Vendor --> Phosphor["egui-phosphor (local path dependency)"]
```
Sources: [Cargo.toml:103-116]()

---

## Xtask Automation Tasks
Workspace operations, code formatting checks, layer validation, version management, and icon generation are driven via the `xtask` binary [xtask/src/main.rs:12-25]().

### CI Pipeline Flow
```mermaid
graph TD
  Start["cargo xtask ci"] --> Step1["cargo fmt --all -- --check"]
  Step1 --> Step2["cargo xtask layers"]
  Step2 --> Step3["cargo clippy --workspace --all-targets"]
  Step3 --> Step4["cargo test --workspace"]
  Step4 --> Step5["cargo xtask wasm"]
  Step5 --> Success["ExitCode::SUCCESS"]

  Step1 -.->|Failure| Fail["ExitCode::FAILURE"]
  Step2 -.->|Failure| Fail
  Step3 -.->|Failure| Fail
  Step4 -.->|Failure| Fail
  Step5 -.->|Failure| Fail
```

Available commands implemented in `xtask/src/main.rs`:
*   `cargo xtask layers`: Validates inter-crate dependencies against `layers::TABLE` [xtask/src/main.rs:79-109]().
*   `cargo xtask wasm`: Sequentially runs `cargo check --target wasm32-unknown-unknown` across core WASM-compatible packages (`WASM_PACKAGES`) [xtask/src/main.rs:112-145]().
*   `cargo xtask ci`: Executes formatting, layer checks, clippy lints, workspace tests, and WASM checks in sequence [xtask/src/main.rs:147-175]().
*   `cargo xtask version`: Manages and updates workspace version strings across `Cargo.toml` and `Cargo.lock` [xtask/src/main.rs:19-20]().
*   `cargo xtask ico` / `icns`: Compiles multi-resolution PNG assets into platform icon containers [xtask/src/main.rs:21-24]().

Sources: [xtask/src/main.rs:12-175]()

---

# Page: Applications and Entrypoints

# Applications and Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/materialcraft-cli/src/main.rs](apps/materialcraft-cli/src/main.rs)
- [apps/materialcraft-web/Cargo.toml](apps/materialcraft-web/Cargo.toml)
- [apps/materialcraft-web/Trunk.toml](apps/materialcraft-web/Trunk.toml)
- [apps/materialcraft-web/src/main.rs](apps/materialcraft-web/src/main.rs)
- [apps/materialcraft-web/src/web.rs](apps/materialcraft-web/src/web.rs)
- [apps/materialcraft/Cargo.toml](apps/materialcraft/Cargo.toml)
- [apps/materialcraft/src/main.rs](apps/materialcraft/src/main.rs)
- [apps/materialcraft/src/start_failure.rs](apps/materialcraft/src/start_failure.rs)
- [crates/core/src/value.rs](crates/core/src/value.rs)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/graph/canvas_tests.rs](crates/ui-egui/src/graph/canvas_tests.rs)
- [crates/ui-egui/src/i18n/ar.rs](crates/ui-egui/src/i18n/ar.rs)

</details>



## Purpose and Scope
This page documents the application binaries and entrypoints defined in the `apps/` directory of the MaterialCraft codebase. MaterialCraft provides three distinct application frontends built on top of the L0–L5 crate architecture:
1. **`apps/materialcraft`**: The primary desktop binary using `eframe` and `egui`, integrating the interactive editor UI (`materialcraft-ui-egui`) and an optional automation control server.
2. **`apps/materialcraft-cli`**: A headless command-line interface for batch processing, scripting, inspection, rendering, and serving automation protocols (MCP and JSON-lines RPC) without opening a window.
3. **`apps/materialcraft-web`**: A WebAssembly target packaged via Trunk that runs the exact same egui shell inside modern web browsers with WebGPU or WebGL2 backends.

---

## Desktop Binary (`apps/materialcraft`)

The desktop application entrypoint is located in `apps/materialcraft/src/main.rs`. It handles command-line argument parsing, session initialization, window frame decoration, eframe lifecycle management, and startup error reporting.

### Command-Line Arguments and Startup
The `parse_args()` function parses command-line flags provided to the desktop binary [apps/materialcraft/src/main.rs:36-60](). Supported arguments include:
* `--version` or `-V`: Prints the build version metadata and exits [apps/materialcraft/src/main.rs:41-44]().
* `--help` or `-h`: Prints usage information and exits [apps/materialcraft/src/main.rs:45-48]().
* `--control <port>`: Starts an asynchronous TCP control server listening on the specified port [apps/materialcraft/src/main.rs:49-52]().
* `--empty`: Ignored flag preserved for backward compatibility with older automation scripts [apps/materialcraft/src/main.rs:53-54]().
* `<package.sbs>`: Optional positional path to an SBS package file to open on startup via `initial_session()` [apps/materialcraft/src/main.rs:55]().

### Session and Persistence Configuration
If a file path is passed, `initial_session()` invokes `materialcraft_engine::file_cmds::open_file` to load the package into a newly created `Session` [apps/materialcraft/src/main.rs:62-71](). 

For scripted runs or test harnesses, setting the `MATERIALCRAFT_NO_PREFS` environment variable redirects the eframe persistence path to a temporary RON file, preventing the app from reading or overwriting user preferences and window layout state [apps/materialcraft/src/main.rs:113-115]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["main()"] --> B["parse_args()"]
    B --> C["initial_session()"]
    C --> D["materialcraft_engine::file_cmds::open_file()"]
    A --> E["craft_window::Choice::probe()"]
    A --> F["eframe::run_native()"]
    F --> G["MaterialCraftApp::new()"]
    G --> H["control_server::start()"]
    F -.->|Error| I["start_failure::report()"]
    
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
*Diagram 1: Desktop Application Startup and Entrypoint Flow (`apps/materialcraft/src/main.rs`)*

Sources: [apps/materialcraft/src/main.rs:36-143]()

---

## Startup Failure Handling (`apps/materialcraft/src/start_failure.rs`)

When `eframe::run_native()` fails to initialize a valid graphics surface or encounters an application creation fault, MaterialCraft intercepts the error to prevent silent exits [apps/materialcraft/src/main.rs:137-142]().

The `start_failure` module formats error strings and triggers a native message dialog using `rfd::MessageDialog` [apps/materialcraft/src/start_failure.rs:17-31](). 

* **`AppCreation` Errors**: Failures during app creation (such as failing to bind a control server port or write configuration files) report an initialization error directly without blaming graphics drivers [apps/materialcraft/src/start_failure.rs:19-20]() & [apps/materialcraft/src/start_failure.rs:46-51]().
* **Window/Graphics Errors**: Failures in WGPU or surface format allocation report a window/graphics error and recommend updating the graphics driver [apps/materialcraft/src/start_failure.rs:20-23]() & [apps/materialcraft/src/start_failure.rs:38-44]().

Sources: [apps/materialcraft/src/start_failure.rs:1-52]()

---

## Headless CLI (`apps/materialcraft-cli`)

`apps/materialcraft-cli` provides a command-line interface for automation, inspection, and headless cooking [apps/materialcraft-cli/src/main.rs:1-48](). It never instantiates an egui window or graphics context.

### Subcommands and Operations
The CLI dispatches operations via a structured command table (`SUBCOMMANDS`) [apps/materialcraft-cli/src/main.rs:51-63]():
* `info`: Prints graphs, nodes, outputs, and cook results as JSON [apps/materialcraft-cli/src/main.rs:16-17]().
* `commands`: Lists available engine command definitions [apps/materialcraft-cli/src/main.rs:18-19]().
* `nodes`: Lists the node catalog with ports and parameters [apps/materialcraft-cli/src/main.rs:20-21]().
* `run`: Executes a single engine command ID with optional JSON parameters [apps/materialcraft-cli/src/main.rs:22-23]().
* `batch`: Executes an array of steps or a structured JSON automation script [apps/materialcraft-cli/src/main.rs:24-25]().
* `new`: Creates a new package from a template (empty, pbr, atomics) [apps/materialcraft-cli/src/main.rs:26-27]().
* `cook`: Evaluates a graph and outputs per-node execution timings and diagnostics [apps/materialcraft-cli/src/main.rs:28-29]().
* `export`: Evaluates outputs at full size and writes image files (`.png`, `.exr`, `.hdr`, etc.) [apps/materialcraft-cli/src/main.rs:30-32]().
* `render`: Renders 3D material previews on standard test shapes or 2D node outputs to PNG [apps/materialcraft-cli/src/main.rs:33-38]().
* `mcp`: Serves the Model Context Protocol over stdio or bridges to a running desktop app instance [apps/materialcraft-cli/src/main.rs:39-42]().
* `serve`: Runs a JSON-lines RPC control channel over stdio or a TCP port with token authorization [apps/materialcraft-cli/src/main.rs:43-44]().

Packages are loaded via `open()` which wraps `Headless` initialized with `Filesystem::TrustedLocal` [apps/materialcraft-cli/src/main.rs:121-127]().

Sources: [apps/materialcraft-cli/src/main.rs:1-137]()

---

## Web Binary (`apps/materialcraft-web`)

The browser target is implemented in `apps/materialcraft-web` and configured via `Trunk.toml` [apps/materialcraft-web/Trunk.toml:1-10]() and `Cargo.toml` [apps/materialcraft-web/Cargo.toml:1-27]().

### Initialization Flow and DOM Interop
The WASM entrypoint (`apps/materialcraft-web/src/web.rs`) locates the target HTML canvas element (`materialcraft_canvas`), initializes logging, and intercepts keyboard shortcuts before they trigger browser defaults [apps/materialcraft-web/src/web.rs:13-37]() & [apps/materialcraft-web/src/web.rs:89-106]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["web::start()"] --> B["web_sys::window()"]
    B --> C["document.get_element_by_id(CANVAS_ID)"]
    C --> D["run(canvas).async"]
    D --> E["step(0.5, 'Preparing a new package…')"]
    E --> F["materialcraft_engine::new_session()"]
    F --> G["step(0.8, 'Starting the renderer…')"]
    G --> H["eframe::WebRunner::start()"]
    H --> I["MaterialCraftApp::new()"]
    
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
*Diagram 2: Web Assembly Initialization and DOM Interop (`apps/materialcraft-web/src/web.rs`)*

### Backend Selection and Shortcut Capture
* **Backend Selection**: By default, `eframe` selects WebGPU. If the URL query parameter `?webgl` is present, backend configuration forces `eframe::wgpu::Backends::GL` to fallback to WebGL2 [apps/materialcraft-web/src/web.rs:45-49]().
* **Preview Size Constraint**: To maintain high framerates on single-threaded browser execution, preview sizes are automatically clamped between `128` and `256` [apps/materialcraft-web/src/web.rs:56-57]().
* **Shortcut Interception**: `capture_app_shortcuts()` attaches a capturing keydown event listener to prevent browser actions on application hotkeys (`Ctrl+S`, `Ctrl+O`, `Ctrl+D`, `F5`, etc.) while preserving text editing and clipboard functions [apps/materialcraft-web/src/web.rs:89-106]().

Sources: [apps/materialcraft-web/src/web.rs:1-110](), [apps/materialcraft-web/src/main.rs:1-41]()

---

# Page: Contributing and Project Conventions

# Contributing and Project Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/house-rules.yml](.github/workflows/house-rules.yml)
- [AGENTS.md](AGENTS.md)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_STYLE.md](CODE_STYLE.md)
- [ROADMAP.md](ROADMAP.md)
- [crates/ui-egui/src/state/windows.rs](crates/ui-egui/src/state/windows.rs)
- [crates/ui-egui/src/unsaved.rs](crates/ui-egui/src/unsaved.rs)
- [crates/ui-egui/src/web_files/package_save.rs](crates/ui-egui/src/web_files/package_save.rs)
- [crates/ui-egui/src/web_files/package_save.test.rs](crates/ui-egui/src/web_files/package_save.test.rs)
- [crates/ui-egui/tests/snapshot/library.rs](crates/ui-egui/tests/snapshot/library.rs)
- [docs/gaps.md](docs/gaps.md)
- [docs/helpful-pr-review-guidelines.md](docs/helpful-pr-review-guidelines.md)
- [docs/roadmap.md](docs/roadmap.md)

</details>



This page details the project governance, coding style rules, pull request review standards, roadmap tracking, gap assessments, and attribution requirements for MaterialCraft (`materialcraft-*` crates).

---

## AGENTS.md and CLAUDE.md Governance

MaterialCraft enforces strict house rules for all contributors and automated agents. These rules ensure high code quality, memory safety, clean-room development, and zero-crash policies in non-test Rust code [AGENTS.md:1-52].

### Core House Rules & Rust Deny Lints
1. **Never Crash**: Non-test code must not panic and has no `unsafe` blocks unless explicitly authorized. Production crate roots copy strict lint deny attributes: `clippy::unwrap_used`, `clippy::expect_used`, `clippy::panic`, `clippy::unimplemented`, `clippy::todo`, and `clippy::unreachable` [AGENTS.md:27]. Every crash fix requires an accompanying regression test [AGENTS.md:27].
2. **Clean-Room Implementation**: Learn exclusively from observed behavior and public specifications. Never copy code, assets, strings, or artwork from proprietary products [AGENTS.md:28].
3. **Time and Dates**: All time calculations must route through `chrono` rather than hand-rolled calendar conversion [AGENTS.md:31].
4. **License Allowlist**: Dependencies and bundled assets are restricted to SPDX identifiers in the approved allowlist (`ISC`, `MIT`, `BSD-2-Clause`, `BSD-3-Clause`, `Apache-2.0`, `OFL-1.1`, `Ubuntu-font-1.0`, `Bitstream-Vera`, `CC0-1.0`, `CC-BY-4.0`, `CC-BY-SA-4.0`, `LicenseRef-Public-Domain`) [AGENTS.md:34-52].

```mermaid
graph TD
    "Contributor/Agent PR" -->|"AGENTS.md Rules"| "House Rules Check"
    "House Rules Check" -->|"Rust Lints"| "clippy::unwrap_used"
    "House Rules Check" -->|"Rust Lints"| "clippy::panic"
    "House Rules Check" -->|"License Allowlist"| "SPDX Validation"
    "House Rules Check" -->|"workflow_dispatch"| ".github/workflows/house-rules.yml"
```
Sources: `AGENTS.md:1-52`, `.github/workflows/house-rules.yml:1-29`

---

## Code Style Conventions (`CODE_STYLE.md`)

MaterialCraft maintains consistent formatting and naming conventions across all crates in the workspace.

- **Naming**: Follow standard Rust naming conventions (`snake_case` for functions, variables, fields, and modules; `UpperCamelCase` for types and traits; `SCREAMING_SNAKE_CASE` for constants and statics) [CODE_STYLE.md:6-11]. Short local names (`i`, `x`, `y`, `w`, `h`, `T`) are permitted in clear local scopes [CODE_STYLE.md:19-20].
- **Magic Numbers**: Non-obvious limits, thresholds, sizes, and tuning coefficients must be assigned to descriptive named constants with units rather than inline literals [CODE_STYLE.md:22-30].
- **Formatting**: Mechanical formatting is delegated entirely to `cargo fmt` and `rustfmt.toml` [CODE_STYLE.md:37-40]. Separate logical steps with a single blank line [CODE_STYLE.md:41-44].
- **Source Organization**: Each struct or enum should inhabit its own source file named in `snake_case` (e.g., `mesh_curvature_settings.rs` for `MeshCurvatureSettings`) with its implementation located beside it [CODE_STYLE.md:55-58].

Sources: `CODE_STYLE.md:1-78`

---

## PR Review Guidelines and Workflow

Pull request reviews follow standardized criteria defined in `docs/helpful-pr-review-guidelines.md` [docs/helpful-pr-review-guidelines.md:1-70]:

1. **Review Scope**: Compare diffs against base branches, review affected methods and callers, and avoid unnecessary diffs when code meets standards [docs/helpful-pr-review-guidelines.md:5-15].
2. **Correctness**: Verify fixes against actual definitions and call sites, reproduce behavior locally, and ensure regression tests fail before the fix and pass afterward [docs/helpful-pr-review-guidelines.md:17-26].
3. **Optimization & Simplicity**: Prefer the smallest complete solution, keep control flow direct, and measure runtime/memory trade-offs before introducing caching or parallelism [docs/helpful-pr-review-guidelines.md:27-38].
4. **Push Safety**: Default to no pushes. Push operations require explicit instructions, specific remote URLs, destination refs, and standalone execution [docs/helpful-pr-review-guidelines.md:61-70].

Sources: `docs/helpful-pr-review-guidelines.md:1-70`

---

## Roadmap, Gaps, and Parity Tracking

Project milestones and feature shortfalls are tracked via `ROADMAP.md` and `docs/gaps.md` [docs/gaps.md:1-58]. The gap list ranks missing features (such as node library breadth, GPU 3D view integration, mesh bakers, and function loops) to achieve full parity with professional node-based material authoring tools [docs/gaps.md:36-50].

```mermaid
graph TD
    "docs/gaps.md" -->|"Gap 1: Node Library Breadth"| "crates/nodes"
    "docs/gaps.md" -->|"Gap 2: GPU 3D View & Tessellation"| "crates/render"
    "docs/gaps.md" -->|"Gap 5: Function Loops & Reusable Functions"| "materialcraft_engine"
    "docs/gaps.md" -->|"Gap 9: UI Minimap & Tabs"| "crates/ui-egui"
```
Sources: `docs/gaps.md:38-50`

---

## Asset Attribution Policy (`ATTRIBUTION.md`)

Every bundled non-code asset (icons, textures, fonts, HDRI environments) must be recorded in `ATTRIBUTION.md` in the exact same change that introduces it [ATTRIBUTION.md:1-8].

- **Icons & Branding**: App icons (`assets/app-icon/materialcraft.svg`, `.png`, `.ico`, `.icns`) are original artwork licensed under `MIT OR Apache-2.0` [ATTRIBUTION.md:12-19].
- **HDRI Environments**: Poly Haven EXR environments (`assets/hdr/*.exr`) are licensed under `CC0-1.0` [ATTRIBUTION.md:20-23].
- **Third-Party Dependencies**: Compiled assets such as Phosphor Icons via `egui-phosphor` retain their respective upstream licenses [ATTRIBUTION.md:40-44].

Sources: `ATTRIBUTION.md:1-44`

---

# Page: Core Document Model

# Core Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/graph.rs](crates/core/src/graph.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/package.rs](crates/core/src/package.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/engine/src/material_cmds.rs](crates/engine/src/material_cmds.rs)
- [crates/engine/src/node_cmds.rs](crates/engine/src/node_cmds.rs)
- [crates/eval/src/lib.rs](crates/eval/src/lib.rs)
- [crates/formats/Cargo.toml](crates/formats/Cargo.toml)
- [crates/formats/src/lib.rs](crates/formats/src/lib.rs)
- [crates/formats/src/mesh.rs](crates/formats/src/mesh.rs)

</details>



## Purpose and Scope

The Core Document Model (L0 data model) defines the foundational data structures for procedural material authoring in `materialcraft-core`. It manages the hierarchical containers of packages, graphs, nodes, connections, parameter typing, and canvas annotations that drive evaluation and rendering workflows.

Sources: `crates/core/src/lib.rs:1-89`

---

### Document Structure Hierarchy

```mermaid
graph TD
    Pkg["Package (crates/core/src/package.rs:7)"] -->|contains| Grp["Graph (crates/core/src/graph.rs:11)"]
    Grp -->|contains| Nd["Node (crates/core/src/node.rs)"]
    Grp -->|contains| Conn["Connection (crates/core/src/connection.rs)"]
    Grp -->|contains| Frm["Frame (crates/core/src/frame.rs)"]
```

Sources: `crates/core/src/package.rs:7-25`, `crates/core/src/graph.rs:11-61`

---

## 2.1 Packages, Graphs and Nodes

A `Package` acts as the root container holding a collection of `Graph` instances, folder hierarchies, embedded resources, and cached package dependencies (`crates/core/src/package.rs:7-25`). Each `Graph` encapsulates a node-based procedural network comprising `Node` structs, directed `Connection` edges, and layout structural elements such as `Frame` regions (`crates/core/src/graph.rs:11-61`).

For detailed specifications on package storage, graph folders, instance resolution, and document paths, see [Packages, Graphs and Nodes](#2.1).

Sources: `crates/core/src/package.rs:7-25`, `crates/core/src/graph.rs:11-61`

---

## 2.2 Parameters, Values and Exposed Inputs

Nodes and graphs expose configurable properties through strongly-typed `Value` enums and `ExposedParameter` descriptors (`crates/core/src/value.rs`, `crates/core/src/exposed_parameter.rs`). Nodes maintain base parameters (`BaseParameters`) that control output resolution, pixel formats, random seeds, and tiling inheritance (`crates/core/src/base_parameters.rs`), while presets (`Preset`) store named sets of parameter overrides (`crates/core/src/preset.rs`).

---

### Parameter and Evaluation Mapping

```mermaid
graph TD
    Exp["ExposedParameter (crates/core/src/exposed_parameter.rs)"] -->|definesDefault| Val["Value (crates/core/src/value.rs)"]
    Base["BaseParameters (crates/core/src/base_parameters.rs)"] -->|configures| Nd["Node (crates/core/src/node.rs)"]
    Pst["Preset (crates/core/src/preset.rs)"] -->|overrides| Val
```

Sources: `crates/core/src/lib.rs:44-85`, `crates/core/src/graph.rs:11-61`

For details on value types, parameter editors, exposed inputs, and preset management, see [Parameters, Values and Exposed Inputs](#2.2).

Sources: `crates/core/src/lib.rs:44-85`

---

## 2.3 Function Graphs and Pattern Graphs

The L0 data model extends beyond static material graphs to support reusable subroutines and procedural pattern generators via `FunctionGraph` and `PatternGraph` models (`crates/core/src/function_graph.rs`, `crates/core/src/pattern_graph.rs`). These structures handle parameter function compilation, instance scoping (`FunctionGraphTarget`), and canvas visual metadata (`CanvasAnnotations`).

For details on function compilation, symbol resolution, FX-Map pattern graphs, and canvas comment annotations, see [Function Graphs and Pattern Graphs](#2.3).

Sources: `crates/core/src/lib.rs:18-39`

---

# Page: Packages, Graphs and Nodes

# Packages, Graphs and Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/function_node.rs](crates/core/src/function_node.rs)
- [crates/core/src/graph.rs](crates/core/src/graph.rs)
- [crates/core/src/graph_instance.rs](crates/core/src/graph_instance.rs)
- [crates/core/src/graph_port.rs](crates/core/src/graph_port.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/node.rs](crates/core/src/node.rs)
- [crates/core/src/package.rs](crates/core/src/package.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/engine/src/document_path.rs](crates/engine/src/document_path.rs)
- [crates/engine/src/folder_path.rs](crates/engine/src/folder_path.rs)
- [crates/engine/src/material_cmds.rs](crates/engine/src/material_cmds.rs)
- [crates/engine/src/node_cmds.rs](crates/engine/src/node_cmds.rs)
- [crates/eval/src/lib.rs](crates/eval/src/lib.rs)
- [crates/formats/Cargo.toml](crates/formats/Cargo.toml)
- [crates/formats/src/lib.rs](crates/formats/src/lib.rs)
- [crates/formats/src/mesh.rs](crates/formats/src/mesh.rs)
- [crates/formats/tests/explorer_folders.rs](crates/formats/tests/explorer_folders.rs)

</details>



This page details the L0 core data model of MaterialCraft, focusing on how packages, graphs, nodes, connections, frames, folders, and path resolvers are structured and manipulated within the codebase.

---

## 1. Package Model and File Layout

A package (`Package`) represents a complete authoring unit (corresponding to Substance `.sbs` files). It contains a collection of graphs, explicitly declared folder hierarchies, descriptions, embedded or linked resources, and runtime dependency lookups.

The package definition is housed in `crates/core/src/package.rs`:

```rust
pub struct Package {
    pub name: String,
    pub graphs: Vec<Graph>,
    pub folders: Vec<String>,
    pub folder_descriptions: std::collections::BTreeMap<String, String>,
    pub resources: Vec<Resource>,
    pub dependencies: std::collections::BTreeMap<String, std::sync::Arc<Package>>,
    pub version: u32,
}
```

Key behaviors provided by `Package` include:
*   `folder_paths()`: Computes the complete set of nested virtual folders, starting from the reserved root `"Resources"`, across graphs, explicit folders, and resource entries (`[crates/core/src/package.rs:44-60]()`).
*   `graph_by_name()`: Resolves a graph by its fully qualified SBS path (`folder/name`) or unique local name (`[crates/core/src/package.rs:70-76]()`).
*   `instance_graph()`: Resolves a graph instance node to its target graph within the local package or its external dependencies (`[crates/core/src/package.rs:89-95]()`).

### Diagram: Package to Code Entities Mapping

```mermaid
classDiagram
    direction TB
    class Package {
        +String name
        +Vec~Graph~ graphs
        +Vec~String~ folders
        +BTreeMap folder_descriptions
        +Vec~Resource~ resources
        +BTreeMap dependencies
        +u32 version
        +folder_paths() BTreeSet
        +graph_by_name() Option
        +instance_graph() Option
    }
    class Graph {
        +String name
        +String folder
        +Vec~Node~ nodes
        +Vec~Connection~ connections
        +alloc_id() u64
        +connect() Result
    }
    class Resource {
        +String name
        +String folder
    }
    Package "1" *-- "*" Graph : contains
    Package "1" *-- "*" Resource : contains

    style Package fill:none,stroke:#000,stroke-width:2px
    style Graph fill:none,stroke:#000,stroke-width:2px
    style Resource fill:none,stroke:#000,stroke-width:2px
```

Sources: `crates/core/src/package.rs:7-25()`, `crates/core/src/graph.rs:9-61()`

---

## 2. Graph Model and Instance Structure

The `Graph` struct defines either a material graph or a function graph. It manages nodes, wires (connections), canvas frames, comments, execution dimensions, parameters, and exposed input maps.

Defined in `crates/core/src/graph.rs`:

```rust
pub struct Graph {
    pub name: String,
    pub folder: String,
    pub function: Option<crate::FunctionGraph>,
    pub function_type: u32,
    pub nodes: Vec<Node>,
    pub connections: Vec<Connection>,
    pub frames: Vec<Frame>,
    pub size: [u32; 2],
    pub format: OutputFormat,
    pub seed: i32,
    pub exposed: Vec<ExposedParameter>,
    pub inputs: BTreeMap<String, Value>,
    pub presets: Vec<Preset>,
    pub next_id: u64,
    // ...
}
```

Important mechanics of `Graph`:
*   **ID Allocation**: `alloc_id()` increments `next_id` safely to assign unique identifiers to new nodes, frames, comments, or pins (`[crates/core/src/graph.rs:149-153]()`).
*   **Cycle Detection**: `connect()` validates that connecting two nodes does not introduce a directed cycle using reachability checks (`[crates/core/src/graph.rs:176-181]()`).
*   **Sub-graph Traversal**: Helper iterators such as `functions()`, `functions_mut()`, `instances()`, and `instances_mut()` traverse nested function graphs and sub-graph instance nodes recursively (`[crates/core/src/graph.rs:107-143]()`).

Sources: `crates/core/src/graph.rs:9-61()`, `crates/core/src/graph.rs:107-181()`

---

## 3. Nodes, Connections, and Frames

Graphs are populated by collections of `Node`, `Connection`, and `Frame` primitives.

*   **Node**: Represents an atomic operator, generator, or sub-graph instance. It tracks its position (`pos`), definition key (`def`), parameters (`params`), internal function bindings, and unique identifier (`NodeId`).
*   **Connection**: Represents a directed wire connecting an output port on a source node to an input port on a target node (`from`, `from_port`, `to`, `to_port`).
*   **Frame**: Visual grouping box on the canvas that encompasses sets of nodes with a shared label and color theme.

### Diagram: Core Graph Elements

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NodeEntity["Node Operator"]
        WireEntity["Connection Wire"]
        GroupFrame["Canvas Frame Group"]
    end

    subgraph CodeSpace["Code Entity Space"]
        NodeStruct["Node struct (crates/core/src/node.rs)"]
        ConnStruct["Connection struct (crates/core/src/connection.rs)"]
        FrameStruct["Frame struct (crates/core/src/frame.rs)"]
    end

    NodeEntity --> NodeStruct
    WireEntity --> ConnStruct
    GroupFrame --> FrameStruct

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeSpace fill:none,stroke:#000,stroke-width:1px
```

Sources: `crates/core/src/lib.rs:53-72()`, `crates/core/src/graph.rs:9-61()`

---

## 4. Folders and Document Paths

MaterialCraft uses strict validation routines to manage virtual folders within packages and resolve file system or URI-based document paths across desktop and web (`wasm32`) environments.

### Folder Validation
Folder paths are validated using rules enforced in `crates/engine/src/folder_path.rs`:
*   Folder names cannot exceed 256 bytes, contain path separators (`/`, `\`), control characters, or be equal to `.` or `..` (`[crates/engine/src/folder_path.rs:4-10]()`).
*   Total path lengths are bounded to 4096 bytes and a maximum depth of 64 levels (`[crates/engine/src/folder_path.rs:12-15]()`).
*   The root `"Resources"` folder is reserved for assets and managed specially (`[crates/engine/src/folder_path.rs:42-44]()`).

### Document Paths
Path normalization, relative resolution, and absolute lookups are implemented in `crates/engine/src/document_path.rs`:
*   `normalize()`: Canonicalizes absolute or relative paths, handling platform-specific separators (`[crates/engine/src/document_path.rs:1-35]()`).
*   `resolve()`: Resolves a target reference against an owner document path or `sbs://` virtual library scheme (`[crates/engine/src/document_path.rs:37-49]()`).
*   `relative()`: Computes relative paths between documents for portable file references (`[crates/engine/src/document_path.rs:51-70]()`).

### Diagram: Path and Folder Validation Pipeline

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        InputPath["User Folder Path String"]
        DocRef["Document Reference"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ValidateFn["folder_path::validate()"]
        JoinFn["folder_path::join()"]
        NormalizeFn["document_path::normalize()"]
        ResolveFn["document_path::resolve()"]
    end

    InputPath --> ValidateFn
    InputPath --> JoinFn
    DocRef --> NormalizeFn
    DocRef --> ResolveFn

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeSpace fill:none,stroke:#000,stroke-width:1px
```

Sources: `crates/engine/src/folder_path.rs:1-96()`, `crates/engine/src/document_path.rs:1-70()`

---

# Page: Parameters, Values and Exposed Inputs

# Parameters, Values and Exposed Inputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/base_parameter.rs](crates/core/src/base_parameter.rs)
- [crates/core/src/base_parameters.rs](crates/core/src/base_parameters.rs)
- [crates/core/src/exposed_parameter.rs](crates/core/src/exposed_parameter.rs)
- [crates/core/src/parameter_editor.rs](crates/core/src/parameter_editor.rs)
- [crates/engine/src/exposed_input_commands.rs](crates/engine/src/exposed_input_commands.rs)
- [crates/engine/src/linked_packages.rs](crates/engine/src/linked_packages.rs)
- [crates/engine/tests/it/linked_instances.rs](crates/engine/tests/it/linked_instances.rs)
- [crates/eval/src/prepared_graph.rs](crates/eval/src/prepared_graph.rs)
- [crates/eval/src/tests.rs](crates/eval/src/tests.rs)
- [crates/nodes/src/parameter.rs](crates/nodes/src/parameter.rs)
- [crates/nodes/src/parameter.test.rs](crates/nodes/src/parameter.test.rs)
- [crates/nodes/src/parameter_descriptor.rs](crates/nodes/src/parameter_descriptor.rs)
- [crates/ui-egui/src/property/input.rs](crates/ui-egui/src/property/input.rs)
- [crates/ui-egui/src/property/node.rs](crates/ui-egui/src/property/node.rs)

</details>



## Purpose and Scope
This page details the L0 data models and evaluation mechanisms for values, node parameters, base parameters, parameter descriptors, and graph-level exposed inputs in MaterialCraft. It covers how scalar and vector types are represented, clamped, edited in the user interface via egui, and exposed as graph-level inputs for sub-graphs and package composition.

Sources: `crates/core/src/base_parameters.rs()`, `crates/nodes/src/parameter.rs()`, `crates/nodes/src/parameter_descriptor.rs()`

---

## 1. Value Representation and Type System
MaterialCraft evaluates and stores parameters as dynamic `Value` variants. Values are strongly typed and support coercion, json mapping, and serialization.

### Core Value Variants
The underlying `Value` enum accommodates scalars, vectors, colors, enumerations, text strings, and embedded functions:
* **Scalars**: `Value::Float(f32)`, `Value::Int(i32)`, `Value::Bool(bool)`
* **Vectors**: `Value::Float2([f32; 2])`, `Value::Float3([f32; 3])`, `Value::Float4([f32; 4])`, `Value::Int2([i32; 2])`, etc.
* **Colors & Enums**: `Value::Color([f32; 4])`, `Value::Enum(u32)`
* **Complex/Data**: `Value::Text(String)`, `Value::Function(Box<FunctionGraph>)`

### Clamping and Resolution
Parameters defined on node catalogs are resolved against overrides using `resolve_params` and bounds-checked using `clamp_params` [crates/nodes/src/parameter.rs:13-72](). Hard limits extend past soft slider bounds by a constant `HARD_SPAN = 16.0` factor [crates/nodes/src/parameter.rs:5-6]() to allow multi-turn rotations and extended scales. Non-finite values (such as `NaN` or infinite values) fall back to parameter defaults [crates/nodes/src/parameter.rs:9-11]().

```mermaid
graph TD
    A["CatalogDefinition"] --> B["resolve_params"]
    C["UserOverrides"] --> B
    B --> D["clamp_params"]
    D -->|CheckFiniteAndBounds| E["ResolvedParameterMap"]

    sub: "Sources: crates/nodes/src/parameter.rs"
```
Sources: `crates/nodes/src/parameter.rs()`

---

## 2. Base Parameters and Inheritance
Every node in a graph possesses a set of common metadata parameters known as **Base Parameters**, defined by `BaseParameters` [crates/core/src/base_parameters.rs:9-28](). These govern execution resolution, format, seed offsets, pixel scaling, tiling, and pixel aspect ratios.

### Base Parameter Properties
* `size_mode` and `size`: Controls absolute log2 sizing or relative sizing (`SizeMode::RelativeToInput`, `SizeMode::Absolute`) [crates/core/src/base_parameters.rs:10-12]()
* `format` and `format_mode`: Specifies output buffer bit-depth and inheritance via `ParameterInheritance` [crates/core/src/base_parameters.rs:13-14]()
* `seed` and `seed_mode`: Random seed offsets for procedural generators [crates/core/src/base_parameters.rs:16-17]()
* `pixel_size`: Physical scaling vector [crates/core/src/base_parameters.rs:18-19]()
* `tiling`: Horizontal and vertical wrap behavior (`[bool; 2]`) [crates/core/src/base_parameters.rs:22-23]()
* `pixel_ratio`: Procedural aspect ratio stretching [crates/core/src/base_parameters.rs:25-26]()
* `functions`: Map of `BaseParameter` to `FunctionGraph` for driven base properties [crates/core/src/base_parameters.rs:20-21]()

Base parameters are edited via specialized UI controls in the property panel [crates/ui-egui/src/property/node.rs:78-125](), which allow toggling axis linkage for dimensions [crates/ui-egui/src/property/node.rs:127-139]() and regenerating random seeds [crates/ui-egui/src/property/node.rs:117-120]().

Sources: `crates/core/src/base_parameters.rs()`, `crates/ui-egui/src/property/node.rs()`

---

## 3. Parameter Descriptors and Editors
To decouple parameter metadata from rendering UI, `ParameterDescriptor` [crates/nodes/src/parameter_descriptor.rs:5-13]() provides unified descriptions for both node-specific parameters and base parameters.

### Descriptor Generation and Widgets
`ParameterDescriptor::for_node` resolves metadata for standard nodes, custom functions, and graph instances [crates/nodes/src/parameter_descriptor.rs:37-90](). The presentation format of these values in the UI panel is dictated by the `ParameterEditor` enum [crates/core/src/parameter_editor.rs:5-14]():
* `ParameterEditor::Slider`: Clamped numeric sliders with step sizes.
* `ParameterEditor::Input`: Direct text/numeric entry fields via `numeric_fields` [crates/crates/ui-egui/src/property/input.rs:74-86]().
* `ParameterEditor::Color`: Swatch color pickers [crates/ui-egui/src/property/input.rs:23-35]().
* `ParameterEditor::Dropdown`: ComboBox options for `Value::Enum` [crates/ui-egui/src/property/input.rs:44-54]().
* `ParameterEditor::Toggle`: Boolean checkboxes [crates/ui-egui/src/property/input.rs:43]().

```mermaid
graph TD
    A["NodeSelection"] --> B["ParameterDescriptor::for_node"]
    B --> C["ParameterEditor::choices"]
    C --> D["input_editor"]
    D -->|Slider| E["egui::Slider"]
    D -->|Input| F["egui::DragValue"]
    D -->|Color| G["color_swatch"]
    D -->|Dropdown| H["combo"]

    sub: "Sources: crates/nodes/src/parameter_descriptor.rs, crates/ui-egui/src/property/input.rs"
```
Sources: `crates/nodes/src/parameter_descriptor.rs()`, `crates/core/src/parameter_editor.rs()`, `crates/ui-egui/src/property/input.rs()`

---

## 4. Exposed Parameters and Graph Inputs
Graphs can expose internal node parameters as public inputs of the graph itself. This mechanism powers reusable sub-materials, graph instances, and portable material packaging.

### Exposed Parameter Architecture
An `ExposedParameter` struct specifies an identifier, label, group, description, default value, limits, and preferred editor type. When a parameter is exposed via command execution (`graph.exposed.add`), a data bridge links the graph interface input to a node parameter or inner function graph [crates/engine/src/exposed_input_commands.rs:37-50]().

### Linked Package Interface Synchronization
When packages reference other files via graph instances (`graph_instance`), `linked_packages.rs` scans source graphs to synchronize input and output interfaces automatically [crates/engine/src/linked_packages.rs:29-101](). Defaults are updated to mirror exposed parameters, ensuring cross-package updates propagate cleanly without discarding user connections [crates/engine/src/linked_packages.rs:59-78]().

```mermaid
graph TD
    sub: "NaturalLanguageSpace"
    NL_Expose["Expose Parameter UI Action"] --> NL_Command["Execute Command graph.exposed.add"]
    NL_Instance["Linked Package Instance Update"] --> NL_Refresh["Refresh Linked Package Interfaces"]

    sub: "CodeEntitySpace"
    NL_Command --> CE_Add["exposed_input_commands::add"]
    CE_Add --> CE_Struct["ExposedParameter Push"]
    NL_Refresh --> CE_Interfaces["linked_packages::interfaces"]
    CE_Interfaces --> CE_Source["Package Dependencies Lookup"]

    sub: "Sources: crates/engine/src/exposed_input_commands.rs, crates/engine/src/linked_packages.rs"
```
Sources: `crates/core/src/exposed_parameter.rs()`, `crates/engine/src/exposed_input_commands.rs()`, `crates/engine/src/linked_packages.rs()`

---

# Page: Function Graphs and Pattern Graphs

# Function Graphs and Pattern Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [assets/sbs/functions.sbs](assets/sbs/functions.sbs)
- [crates/core/src/canvas_annotations.rs](crates/core/src/canvas_annotations.rs)
- [crates/core/src/function_graph.rs](crates/core/src/function_graph.rs)
- [crates/core/src/pattern_graph.rs](crates/core/src/pattern_graph.rs)
- [crates/engine/src/annotation_commands.rs](crates/engine/src/annotation_commands.rs)
- [crates/engine/src/annotation_selection.rs](crates/engine/src/annotation_selection.rs)
- [crates/engine/src/annotation_target.rs](crates/engine/src/annotation_target.rs)
- [crates/engine/src/comment_commands.rs](crates/engine/src/comment_commands.rs)
- [crates/engine/src/connection_commands.rs](crates/engine/src/connection_commands.rs)
- [crates/engine/src/function_graph_target.rs](crates/engine/src/function_graph_target.rs)
- [crates/formats/examples/standard_function_library/convert.rs](crates/formats/examples/standard_function_library/convert.rs)
- [crates/formats/src/sbs/function_graph.rs](crates/formats/src/sbs/function_graph.rs)
- [crates/formats/src/sbs/mod.rs](crates/formats/src/sbs/mod.rs)
- [crates/nodes/src/function/compile.rs](crates/nodes/src/function/compile.rs)
- [crates/nodes/src/function/output.rs](crates/nodes/src/function/output.rs)

</details>



## Purpose and Scope
This page details the implementation of procedural sub-graphs within MaterialCraft: **Function Graphs** (`FunctionGraph`), **Function Graph Target Scopes** (`FunctionGraphTarget`), **FX-Map Pattern Graphs** (`PatternGraph`), compilation and instance resolution pipelines, and canvas annotations. These models allow nodes to dynamically calculate parameters, generate procedural layouts, and encapsulate reusable logic.

---

## 1. The FunctionGraph Model

A `FunctionGraph` represents a directed acyclic graph (DAG) of mathematical and logical operations used to compute dynamic parameter values, color transformations, or procedural coordinates.

### Core Data Structures
The primary structures governing function graphs are defined in core and format crates:
* `FunctionGraph`: Contains graph annotations, a vector of `FunctionNode` elements, and an optional root output node ID `[crates/core/src/function_graph.rs:8-14]`.
* `FunctionNode`: Represents a single operation (e.g., `add`, `mul`, `const_float1`, or an `instance` call) with connection lists, positional metadata, and an optional custom type code `[crates/formats/src/sbs/function_graph.rs:66-81]`.

The graph enforces strict validation limits during parsing: a maximum of 4,096 nodes per function graph, recursion depth limits during compilation, and identifier uniqueness checks `[crates/formats/src/sbs/function_graph.rs:17-24]`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    FG["FunctionGraph (crates/core/src/function_graph.rs)"] --> FN["FunctionNode (crates/core/src/function_graph.rs)"]
    FG --> AN["CanvasAnnotations (crates/core/src/canvas_annotations.rs)"]
    FN --> FONT["Operation & Inputs (crates/formats/src/sbs/function_graph.rs)"]
    end
```

Sources: `crates/core/src/function_graph.rs`, `crates/formats/src/sbs/function_graph.rs`

---

## 2. FunctionGraphTarget Scopes

When editing or resolving function graphs via the engine, `FunctionGraphTarget` provides an enumeration of context scopes where function graphs can be attached or evaluated `[crates/engine/src/function_graph_target.rs:5-27]`.

### Target Scopes
* `Graph`: The main package-level function graph.
* `Parameter`: A standard node input parameter bound to a function.
* `Dynamic`: A dynamic parameter slot on a node (`node.functions`).
* `Base`: A base parameter function on a node (`node.base.functions`).
* `Pattern`: A function graph owned by an FX-Map pattern graph node parameter.

The `current()` and `replace()` methods on `FunctionGraphTarget` query and mutate the active function graph within a session `[crates/engine/src/function_graph_target.rs:39-94]`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    FGT["FunctionGraphTarget (crates/engine/src/function_graph.rs)"] -->|"Graph"| G["Package FunctionGraph"]
    FGT -->|"Parameter"| P["Node Input Parameter Value"]
    FGT -->|"Dynamic"| D["Node Dynamic Functions Map"]
    FGT -->|"Base"| B["Node Base Parameter Functions"]
    FGT -->|"Pattern"| PT["FX-Map Pattern Graph Node"]
    end
```

Sources: `crates/engine/src/function_graph_target.rs`

---

## 3. FX-Map Pattern Graphs (`PatternGraph`)

FX-Map pattern graphs (`PatternGraph`) provide iterative and spatial pattern generation capabilities (such as brick grids, scatter distributions, or quadrant recursions). Pattern nodes contain their own internal parameters and can nest function graphs (`FunctionGraphTarget::Pattern`) to compute translation, scaling, rotation, and color shifts per pattern iteration `[crates/engine/src/function_graph_target.rs:22-26]`.

Sources: `crates/core/src/pattern_graph.rs`, `crates/engine/src/function_graph_target.rs`

---

## 4. Function Compilation and Instance Resolution

Function graphs are compiled into flat evaluation bytecode (`Program` and `Instruction`) before execution `[crates/nodes/src/function/compile.rs:5-7]`.

### Compilation Pipeline
1. **Resolution**: `resolve_instances` links external graph references and populates default inputs across package dependencies `[crates/formats/examples/standard_function_library/convert.rs:24]`.
2. **Nesting & Limits**: `compile_nested` recurses up to 8 levels deep, tracking total node counts against a shared budget of 4,096 nodes to prevent stack overflows and resource exhaustion `[crates/nodes/src/function/compile.rs:10-13]`.
3. **Cycle Detection**: An `active` set tracks visited nodes during DFS traversal, immediately returning an error upon detecting circular dependencies `[crates/nodes/src/function/compile.rs:23-63]`.
4. **Instruction Emission**: Validated nodes translate into sequential `Instruction` entries specifying purity, type codes, and input indices `[crates/nodes/src/function/compile.rs:93-98]`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    C["compile (crates/nodes/src/function/compile.rs)"] --> CN["compile_nested (crates/nodes/src/function/compile.rs)"]
    CN --> RI["resolve_instances (crates/formats/examples/standard_function_library/convert.rs)"]
    CN --> INS["Instruction Emission (crates/nodes/src/function/compile.rs)"]
    end
```

Sources: `crates/nodes/src/function/compile.rs`, `crates/formats/examples/standard_function_library/convert.rs`

---

## 5. Canvas Annotations

Both function graphs and main material graphs support embedded canvas annotations via `CanvasAnnotations` `[crates/core/src/function_graph.rs:8-10]`. These include UI layout frames, comment blocks, and pins that persist with the document model without affecting graph evaluation logic.

Sources: `crates/core/src/function_graph.rs`, `crates/core/src/canvas_annotations.rs`

---

# Page: Node Library and Evaluation

# Node Library and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/graph.rs](crates/core/src/graph.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/engine/src/material_cmds.rs](crates/engine/src/material_cmds.rs)
- [crates/engine/src/node_cmds.rs](crates/engine/src/node_cmds.rs)
- [crates/eval/src/lib.rs](crates/eval/src/lib.rs)
- [crates/nodes/src/catalog.rs](crates/nodes/src/catalog.rs)
- [crates/nodes/src/lib.rs](crates/nodes/src/lib.rs)
- [crates/nodes/src/ops.rs](crates/nodes/src/ops.rs)
- [crates/nodes/tests/distance.rs](crates/nodes/tests/distance.rs)

</details>



The Node Library and Evaluation module handles the definition, cataloging, and execution of procedural material graphs in MaterialCraft. It bridges user-authored node structures with high-performance execution routines, image processing primitives, content-addressed caching, and topological evaluation pipelines. 

For complete technical details, see the child pages:
- [Node Catalog and Operations](#3.1)
- [Cooking Pipeline](#3.2)
- [Caching and Cache Keys](#3.3)
- [Image and Geometry Primitives](#3.4)

Sources: [crates/nodes/src/lib.rs:1-40](), [crates/eval/src/lib.rs:1-46]()

---

## 3.1. Node Catalog and Operations

The `crates/nodes` crate defines the comprehensive library of node types available in MaterialCraft. This includes atomic node definitions, mathematical and geometric image operations, function nodes, pattern nodes, and validation warnings. Nodes are registered via a global catalog providing metadata, parameter definitions, port definitions, and execution closures (`Cook`).

Shared image operations such as Gaussian blurs and Euclidean distance transforms are implemented using parallelized algorithms (`rayon`) to maximize throughput on multi-core CPUs [crates/nodes/src/ops.rs:11-92](). For instance, Gaussian filtering uses selectable sampled kernels or multi-pass box approximations, while distance fields use exact linear-time transforms [crates/nodes/src/ops.rs:11-146]().

```mermaid
graph TD
    subgraph "Natural Language Space: Node System"
      NodeCatalog["Node Catalog"]
      AtomicNodes["Atomic Nodes"]
      ImageOperations["Image Operations"]
    end
    subgraph "Code Entity Space: crates/nodes"
      CatalogFn["catalog::catalog()"]
      FindFn["catalog::find()"]
      GaussianOp["ops::gaussian()"]
      DistanceOp["ops::distance_sq()"]
      NodeDef["NodeDefinition"]
    end
    NodeCatalog --> CatalogFn
    NodeCatalog --> FindFn
    AtomicNodes --> NodeDef
    ImageOperations --> GaussianOp
    ImageOperations --> DistanceOp
```
Sources: [crates/nodes/src/lib.rs:4-38](), [crates/nodes/src/catalog.rs:5-24](), [crates/nodes/src/ops.rs:11-146]()

For details, see [Node Catalog and Operations](#3.1).

---

## 3.2. Cooking Pipeline

The `crates/eval` crate implements the evaluation engine ("cooking pipeline") that transforms declarative package graphs into concrete image and data outputs. The pipeline performs topological sorting and dependency analysis to execute nodes in correct evaluation order, propagating values and images through `CookContext` instances.

Graph execution is initiated via `materialcraft_eval::cook`, which evaluates prepared graphs and resolves node outputs, intermediate results, and cache dependencies [crates/eval/src/lib.rs:27-30]().

```mermaid
graph TD
    subgraph "Natural Language Space: Evaluation Engine"
      CookingPipeline["Cooking Pipeline"]
      TopologicalExecution["Topological Execution"]
      GraphExecution["Graph Execution"]
    end
    subgraph "Code Entity Space: crates/eval"
      CookFn["eval::graph_execution::cook"]
      CookCtx["nodes::CookContext"]
      PreparedGraph["eval::prepared_graph::PreparedGraph"]
      NodeResult["eval::node_result::NodeResult"]
    end
    CookingPipeline --> CookFn
    TopologicalExecution --> PreparedGraph
    GraphExecution --> CookCtx
    CookFn --> NodeResult
```
Sources: [crates/eval/src/lib.rs:27-35](), [crates/nodes/src/lib.rs:25]()

For details, see [Cooking Pipeline](#3.2).

---

## 3.3. Caching and Cache Keys

To prevent redundant execution of expensive procedural sub-graphs, the evaluation engine uses a content-addressed Least Recently Used (LRU) cache (`Cache`). Cache keys (`cache_key`) are constructed deterministically from node definitions, input parameters, connection topologies, and dependency hashes. 

When a graph or node is evaluated, the engine checks the cache for an existing `Cooked` result matching the current key before invoking execution callbacks [crates/eval/src/lib.rs:27-28]().

```mermaid
graph TD
    subgraph "Natural Language Space: Caching Subsystem"
      ContentAddressedCache["Content-Addressed LRU Cache"]
      CacheKeyGeneration["Cache Key Construction"]
      InvalidationLogic["Invalidation and Resolution"]
    end
    subgraph "Code Entity Space: crates/eval"
      CacheStruct["eval::cache::Cache"]
      CacheKeyFn["eval::cache_key"]
      CookedStruct["eval::cooked::Cooked"]
    end
    ContentAddressedCache --> CacheStruct
    CacheKeyGeneration --> CacheKeyFn
    InvalidationLogic --> CookedStruct
```
Sources: [crates/eval/src/lib.rs:4-5](), [crates/eval/src/cache.rs](), [crates/eval/src/cache_key.rs]()

For details, see [Caching and Cache Keys](#3.3).

---

## 3.4. Image and Geometry Primitives

Low-level primitives supporting the node library and render pipelines reside in dedicated core crates. `materialcraft_image` provides copy-on-write image planes supporting single-channel grayscale (`Kind::Gray`) and multi-channel color/normal formats with efficient pixel accessors. `materialcraft-geom` provides mesh structures, Bounding Volume Hierarchies (BVH), and camera models used by downstream rendering and spatial sampling nodes [crates/nodes/src/lib.rs:36]().

Sources: [crates/nodes/src/lib.rs:36](), [crates/eval/src/lib.rs:22-23]()

For details, see [Image and Geometry Primitives](#3.4).

---

# Page: Node Catalog and Operations

# Node Catalog and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [crates/engine/src/function_edit.rs](crates/engine/src/function_edit.rs)
- [crates/engine/src/function_info_commands.rs](crates/engine/src/function_info_commands.rs)
- [crates/formats/src/dds_image.rs](crates/formats/src/dds_image.rs)
- [crates/formats/src/image.rs](crates/formats/src/image.rs)
- [crates/geom/src/mesh.rs](crates/geom/src/mesh.rs)
- [crates/nodes/src/atomic/text.rs](crates/nodes/src/atomic/text.rs)
- [crates/nodes/src/catalog.rs](crates/nodes/src/catalog.rs)
- [crates/nodes/src/function/mod.rs](crates/nodes/src/function/mod.rs)
- [crates/nodes/src/function/warnings.rs](crates/nodes/src/function/warnings.rs)
- [crates/nodes/src/lib.rs](crates/nodes/src/lib.rs)
- [crates/nodes/src/ops.rs](crates/nodes/src/ops.rs)
- [crates/nodes/tests/distance.rs](crates/nodes/tests/distance.rs)
- [crates/ui-egui/src/function/node_canvas.rs](crates/ui-egui/src/function/node_canvas.rs)
- [crates/ui-egui/src/function/panel.rs](crates/ui-egui/src/function/panel.rs)
- [crates/ui-egui/src/graph/context_menu.rs](crates/ui-egui/src/graph/context_menu.rs)
- [docs/testing-ci.md](docs/testing-ci.md)

</details>



## Purpose and Scope

The `crates/nodes` library provides the catalog of procedural nodes, atomic evaluation functions, shared image processing operations, function subgraphs, pattern node processors (FX-Map), and parameter validation routines for MaterialCraft [crates/nodes/src/lib.rs:1-40](). This page details the internal organization of node definitions, lookup mechanics, core algorithmic operations (such as Gaussian filtering and exact distance transforms), function compilation units, and diagnostic warnings.

Sources: `crates/nodes/src/lib.rs:1-41`

---

## 1. Catalog and Lookup Mechanics

Node definitions are organized into a static, lazily-initialized library catalog. The `catalog()` function returns a slice of all available [`NodeDefinition`](../../crates/nodes/src/node_definition.rs) instances registered in the system [crates/nodes/src/catalog.rs:5-8]().

### Key Functions
* `catalog()`: Returns `&'static [NodeDefinition]` initialized via `std::sync::OnceLock` from atomic definitions [crates/nodes/src/catalog.rs:5-8]().
* `find(id: &str)`: Locates a specific node definition by its string identifier [crates/nodes/src/catalog.rs:10-12]().
* `categories()`: Groups registered nodes into a display hierarchy represented as `(&'static str, Vec<&'static str>)` tuples categorized by library category [crates/nodes/src/catalog.rs:14-24]().

Title: "Catalog Lookup and Entity Mapping"
```mermaid
graph TD
  A["Client Request"] --> B["catalog::find(id)"]
  B --> C["catalog() OnceLock"]
  C --> D["atomic::defs()"]
  D --> E["NodeDefinition Registry"]
  E --> F["Cook Function Pointer (Cook)"]
  
  style A fill:#none,stroke:#333,stroke-width:2px
  style F fill:#none,stroke:#333,stroke-width:2px
```
Sources: `crates/nodes/src/catalog.rs:1-25`, `crates/nodes/src/lib.rs:24-38`

---

## 2. Atomic Nodes and Execution Context

Atomic nodes represent the leaf procedural generation and filtering primitives (e.g., shapes, noises, blenders, text renderers). Each atomic node is built using the internal [`node()`](../../crates/nodes/src/node_definition_builder.rs) helper, configuring ports, parameters, and a evaluation callback [crates/nodes/src/lib.rs:28]().

### Evaluation Signatures
The cooking engine evaluates nodes through the `Cook` function signature, which takes an immutable [`CookContext`] and returns a `CookResult`:

```rust
pub type CookResult = Result<Vec<materialcraft_image::Image>, String>;
pub type Cook = fn(&CookContext<'_>) -> CookResult;
```
[crates/nodes/src/lib.rs:36-37]()

The `CookContext` exposes input buffers, parameter values, resolution dimensions (`w`, `h`), and random seeds required by the node's evaluation logic. For instance, the text generation node layouts single-stroke font glyphs into capsule segments before rasterizing them [crates/nodes/src/atomic/text.rs:132-170]().

Sources: `crates/nodes/src/lib.rs:1-41`, `crates/nodes/src/atomic/text.rs:1-178`

---

## 3. Image Operations and Shared Algorithms (`ops.rs`)

The `ops` module implements core spatial and color processing routines reused across multiple procedural node implementations.

### Gaussian Blur
The `gaussian` routine applies standard deviation filtering (`sigma`). For small sigmas, it samples a direct kernel; for large sigmas, it executes three running-sum box passes to approximate Gaussian distribution in $O(1)$ complexity per pixel [crates/nodes/src/ops.rs:11-36]().
* `gaussian(img: &Image, sigma: f32, tile: bool) -> Image` [crates/nodes/src/ops.rs:11]()
* `convolve_1d(...)` [crates/nodes/src/ops.rs:38]()
* `box_1d(...)` [crates/nodes/src/ops.rs:54]()

### Exact Distance Transform
The module provides exact Euclidean distance transforms using the Felzenszwalb–Huttenlocher algorithm, supporting linear-time squared distance computations with optional periodic wrapping (tiling) [crates/nodes/src/ops.rs:95-98]().
* `distance_sq(w: u32, h: u32, inside: impl Fn(usize) -> bool + Sync, tile: bool) -> Vec<f32>` [crates/nodes/src/ops.rs:96-98]()
* `distance_sq_with_sites(...) -> (Vec<f32>, Vec<usize>)` [crates/nodes/src/ops.rs:102-104]()
* `edt_1d<const SITES: bool>(f: &[f32]) -> (Vec<f32>, Vec<usize>)` [crates/nodes/src/ops.rs:108-146]()

Title: "Image Operations Execution Pipeline"
```mermaid
graph TD
  A["Image Input"] --> B{Sigma Size}
  B -->|Small Sigma < 3.0| C["Direct Kernel Convolve: convolve_1d"]
  B -->|Large Sigma >= 3.0| D["Three-Pass Box Filter: box_1d"]
  C --> E["Blurred Image Output"]
  D --> E
  
  F["Mask Buffer"] --> G["Felzenszwalb-Huttenlocher EDT: distance_transform"]
  G --> H["edt_1d Horizontal/Vertical Passes"]
  H --> I["Squared Distance Field Output"]

  style A fill:#none,stroke:#333,stroke-width:2px
  style E fill:#none,stroke:#333,stroke-width:2px
  style F fill:#none,stroke:#333,stroke-width:2px
  style I fill:#none,stroke:#333,stroke-width:2px
```
Sources: `crates/nodes/src/ops.rs:1-168`

---

## 4. Function Operations and Compilation

The `function` module handles native function primitives, expression evaluation graphs, and pixel processor compilation [crates/nodes/src/function/mod.rs:1-25](). 

### Key Modules and Subcomponents
* `compile`: Compiles function graph structures into bytecode `Program` representations [crates/nodes/src/function/compile.rs]() (re-exported as `compile::compile`) [crates/nodes/src/function/mod.rs:27]().
* `Program`: Represents executable instruction sets for function blocks [crates/nodes/src/function/program.rs]() (re-exported as `Program`) [crates/nodes/src/function/mod.rs:36]().
* `pixel_processor`: Evaluates pixel-level procedural transformations using compiled function programs [crates/nodes/src/function/processor.rs]() (internal function `pixel_processor`) [crates/nodes/src/function/mod.rs:35]().
* `resolve_instances`: Resolves embedded instances and parameter scopes within function graphs [crates/nodes/src/function/resolve_instances.rs]() (re-exported as `resolve_instances`) [crates/nodes/src/function/mod.rs:37]().

Sources: `crates/nodes/src/function/mod.rs:1-43`

---

## 5. Pattern Nodes (FX-Map)

Pattern nodes implement advanced scatter, repetition, and distribution generators (similar to Substance FX-Maps). They operate on spatial iterator domains, allowing sub-graphs to be instantiated iteratively across coordinates, grids, or random points according to pattern layout parameters defined in the `pattern` submodule [crates/nodes/src/lib.rs:8]().

Sources: `crates/nodes/src/lib.rs:1-10`

---

## 6. Warnings and Validation

The node library incorporates diagnostic validation mechanisms to catch graph misconfigurations, missing resource references, invalid parameter bounds, or unsupported inputs prior to execution. Warnings are gathered per-node during inspection phases and surfaced to the UI graph canvas and property panels.

Sources: `crates/nodes/src/lib.rs:1-41`, `crates/nodes/src/function/warnings.rs`

---

# Page: Cooking Pipeline

# Cooking Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/graph.rs](crates/core/src/graph.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/engine/src/material_cmds.rs](crates/engine/src/material_cmds.rs)
- [crates/engine/src/node_cmds.rs](crates/engine/src/node_cmds.rs)
- [crates/eval/src/graph_instance.rs](crates/eval/src/graph_instance.rs)
- [crates/eval/src/lib.rs](crates/eval/src/lib.rs)
- [crates/eval/src/node_execution.rs](crates/eval/src/node_execution.rs)
- [crates/eval/src/options.rs](crates/eval/src/options.rs)

</details>



The `materialcraft_eval` crate provides the evaluation and execution engine for node-based procedural material authoring. It compiles packages and graphs into execution plans, topologically sorts node dependencies, handles parameter inheritance and base parameter resolution, recursively executes nested subgraphs and graph instances, and manages content-addressed caching for real-time interactive previews and headless material generation.

Sources: [crates/eval/src/lib.rs:1-46](), [crates/eval/src/options.rs:1-51]()

---

## 1. Evaluation Options and Context Configuration

The execution pipeline is configured via the `Options` struct, which defines the evaluation environment, recursion depth bounds, parent overrides, resource loading hooks, and cancellation flags.

```rust
pub struct Options<'a> {
    pub environment: materialcraft_core::EvaluationEnvironment,
    pub parent_tiling: Option<[bool; 2]>,
    pub parent_pixel_ratio: Option<i32>,
    pub parent_base: Option<crate::ResolvedBaseParameters>,
    pub max_size: Option<u32>,
    pub only: Option<Vec<NodeId>>,
    pub inputs: BTreeMap<String, Image>,
    pub overrides: BTreeMap<String, Value>,
    pub resource: &'a crate::ResourceDecoder<'a>,
    pub cancel: Option<&'a AtomicBool>,
    pub depth: u32,
    pub graph_stack: Vec<usize>,
    pub registry: Option<&'a materialcraft_core::Package>,
    pub resource_root: Option<&'a crate::ResourceDecoder<'a>>,
}
```

Key configuration aspects include:
- **Depth Limits**: Prevents runaway recursion when graphs reference themselves or nest excessively via `MAX_DEPTH` (set to `8`) [crates/eval/src/lib.rs:43] and `graph_stack` tracking [crates/eval/src/options.rs:25-26].
- **Resource Resolution**: The `resource` decoder closure fetches package-local or external bitmap resources by name [crates/eval/src/options.rs:20-21].
- **Target Filtering**: The `only` field allows partial graph evaluation, restricting execution to specific target node IDs and their upstream dependencies [crates/eval/src/options.rs:14-15].

Sources: [crates/eval/src/options.rs:1-51]()

---

## 2. Prepared Graphs and Topological Execution

When a graph is submitted for cooking via `cook`, the engine constructs a execution schedule. Nodes are evaluated in topological order so that all input dependencies are fully processed before dependent consumer nodes execute.

Diagram: Cooking Pipeline Data Flow
```mermaid
graph TD
    A["Package"] --> B["cook"]
    C["Options"] --> B
    B --> D["PreparedGraph"]
    D --> E["TopologicalSort"]
    E --> F["cook_node"]
    F --> G["Cache"]
    F --> H["Cooked"]
```
Sources: [crates/eval/src/lib.rs:27-30](), [crates/eval/src/node_execution.rs:27-36]()

---

## 3. Node Execution and Base Parameter Resolution

The core evaluation loop resides in `cook_node`, which processes individual nodes within a prepared graph [crates/eval/src/node_execution.rs:27-36]. 

### Execution Steps
1. **Input Port Gathering**: Incoming connections are resolved to collect preceding `NodeOutput` buffers or scalar/vector values [crates/eval/src/node_execution.rs:40-82]. Type checking ensures expected pin types match incoming outputs [crates/eval/src/node_execution.rs:63-71].
2. **Base Parameter Evaluation**: Base parameters (such as output size, format, pixel ratio, tiling, and random seed) are evaluated and inherited via `ResolvedBaseParameters` [crates/eval/src/node_execution.rs:84-88].
3. **Parameter Resolution**: Node-specific parameters are resolved against environment variables, random seeds, and dimensions [crates/eval/src/node_execution.rs:120-123].
4. **Cache Lookup**: A content hash (`key`) is computed from the node definition, parameters, dimensions, seed, tiling, input keys, and resource dependencies [crates/eval/src/node_execution.rs:141-152]. If a valid entry exists in the thread-safe `Cache`, results are returned immediately without re-execution [crates/eval/src/node_execution.rs:153-156].
5. **Evaluation / Dispatch**: If a cache miss occurs, the node operation executes. Special node types such as `graph_instance` delegate to `cook_instance` [crates/eval/src/graph_instance.rs:39-51], while pixel/value processors and atomic graph operations execute their respective shader/CPU kernels.

Diagram: Node Execution and Caching Flow
```mermaid
graph TD
    A["cook_node"] --> B["GatherInputs"]
    B --> C["ResolveBaseParameters"]
    C --> D["ComputeCacheKey"]
    D --> E{CacheHit?}
    E -- Yes --> F["ReturnCachedOutputs"]
    E -- No --> G["ExecuteNodeOp"]
    G --> H["StoreInCache"]
    H --> I["ReturnNodeResult"]
```
Sources: [crates/eval/src/node_execution.rs:27-156](), [crates/eval/src/graph_instance.rs:39-51]()

---

## 4. Graph Instances and Subgraph Recursion

When evaluating graph instance nodes (`graph_instance`), the pipeline resolves the target sub-graph within the current package or an external dependency registry [crates/eval/src/graph_instance.rs:5-16]. 

`cook_instance` performs the following validation and execution steps:
- Checks recursion depth against `MAX_DEPTH` [crates/eval/src/graph_instance.rs:52-54].
- Detects circular graph references using `graph_stack` [crates/eval/src/graph_instance.rs:58-60].
- Instantiates a child `Options` context with overridden parameters and input image mappings [crates/eval/src/graph_instance.rs:72-87].
- Recursively invokes `cook` on the target sub-graph [crates/eval/src/graph_instance.rs:88].
- Resizes and returns the resulting output buffers to the parent graph [crates/eval/src/graph_instance.rs:95-110].

Sources: [crates/eval/src/graph_instance.rs:1-111]()

---

## 5. Outputs and Material Export Integration

Upon completion of graph execution, the `Cooked` struct holds results for all evaluated nodes. The engine provides helper functions like `outputs` to collect designated terminal outputs mapped to standard material component usages (e.g., base color, roughness, normal, metallic) [crates/eval/src/lib.rs:30].

These cooked outputs are consumed by export routines such as `material_bytes`, which encodes image buffers into portable `.mcmat` material archives containing component maps, exposed parameters, and source SBS descriptors [crates/engine/src/material_cmds.rs:58-116].

Sources: [crates/eval/src/lib.rs:27-35](), [crates/engine/src/material_cmds.rs:58-116]()

---

# Page: Caching and Cache Keys

# Caching and Cache Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/linked_packages.rs](crates/engine/src/linked_packages.rs)
- [crates/engine/tests/it/exposed_inputs.rs](crates/engine/tests/it/exposed_inputs.rs)
- [crates/engine/tests/it/function_instances.rs](crates/engine/tests/it/function_instances.rs)
- [crates/engine/tests/it/linked_instances.rs](crates/engine/tests/it/linked_instances.rs)
- [crates/engine/tests/it/main.rs](crates/engine/tests/it/main.rs)
- [crates/eval/src/cache_key.rs](crates/eval/src/cache_key.rs)
- [crates/eval/src/graph_execution.rs](crates/eval/src/graph_execution.rs)
- [crates/eval/src/prepared_graph.rs](crates/eval/src/prepared_graph.rs)
- [crates/eval/src/tests.rs](crates/eval/src/tests.rs)
- [crates/nodes/src/function/resolve_instances.rs](crates/nodes/src/function/resolve_instances.rs)
- [crates/nodes/src/parameter_descriptor.rs](crates/nodes/src/parameter_descriptor.rs)
- [crates/ui-egui/src/property/input.rs](crates/ui-egui/src/property/input.rs)
- [crates/ui-egui/src/property/node.rs](crates/ui-egui/src/property/node.rs)

</details>



## Purpose and Scope

This page documents the evaluation caching infrastructure implemented in `materialcraft` (`crates/eval`), focusing on the content-addressed LRU cache, cache key generation algorithms, invalidation strategies, and subgraph/instance resolution. The caching subsystem avoids redundant computations during graph modifications by hashing graph topologies, parameter state, variables, and input assets.

Sources: [crates/eval/src/cache_key.rs:1-134](), [crates/eval/src/graph_execution.rs:10-57]()

---

## 1. Content-Addressed LRU Cache and Data Structures

The evaluation engine uses a content-addressed cache structure centered around the `Cache` struct and helper fingerprinting utilities. Rather than relying solely on object identity, outputs are indexed by content hashes derived from node parameters, referenced package trees, input image buffers, and ambient evaluation variables.

- **Image Fingerprinting**: The `image_key` function computes a content hash for input or intermediate `Image` buffers (`[crates/eval/src/cache_key.rs:8-35]()`). It checks an internal weak-reference input fingerprint table (`input_hashes`) to bypass full-buffer hashing when pointer addresses and shapes match (`[crates/eval/src/cache_key.rs:11-19]()`). If missing, it iterates over all pixel bits using `DefaultHasher` (`[crates/eval/src/cache_key.rs:20-25]()`).
- **LRU and Cleanup**: When `input_hashes` exceeds 128 entries, stale entries with zero strong counts are pruned, or the cache is cleared if capacity remains saturated (`[crates/eval/src/cache_key.rs:27-32]()`).

### Diagram: Cache Key & Content-Addressing Architecture
```mermaid
graph TD
    Image["Image Data (Arc<Vec<f32>>)"] --> ImageKey["image_key(i: &Image, cache: &Mutex<Cache>)"]
    ImageKey --> CheckTable{"input_hashes lookup"}
    CheckTable -- "Hit (Weak ptr match)" --> ReturnKey["Return Cached u64 Key"]
    CheckTable -- "Miss" --> ComputeHash["DefaultHasher pixel iteration"]
    ComputeHash --> StoreCache["Insert into input_hashes (max 128)"]
    StoreCache --> ReturnKey

    style Image fill:#fff,stroke:#000,stroke-width:1px
    style ImageKey fill:#fff,stroke:#000,stroke-width:1px
    style CheckTable fill:#fff,stroke:#000,stroke-width:1px
    style ReturnKey fill:#fff,stroke:#000,stroke-width:1px
    style ComputeHash fill:#fff,stroke:#000,stroke-width:1px
    style StoreCache fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [crates/eval/src/cache_key.rs:8-35]()

---

## 2. Cache Key Construction Algorithms

Cache keys depend on three primary hashing vectors: graph tree structures, node variable bindings, and generic hashable types.

- **`graph_tree_hash_with_registry`**: Recursively traverses a graph and its subgraph instances or package dependencies, serializing graph definitions to JSON strings and hashing resource content hashes (`[crates/eval/src/cache_key.rs:48-85]()`). This guarantees that modifications to any transitive graph dependency alter the root graph's tree hash.
- **`variable_key`**: Computes hashes for parameter values and expression graphs (such as `FunctionGraph` or `PatternGraph`), evaluating variables like `$tiling`, `$time`, and node input names (`[crates/eval/src/cache_key.rs:87-134]()`).
- **`hash_of`**: Generic helper wrapping `DefaultHasher` for arbitrary hashable items (`[crates/eval/src/cache_key.rs:37-41]()`).

### Diagram: Graph Tree and Variable Hashing
```mermaid
graph TD
    Pkg["Package & Graph Index"] --> TreeHash["graph_tree_hash_with_registry(...)"]
    TreeHash --> HashGraph["Serialize graph & hash resources"]
    TreeHash --> CheckInstances["Inspect graph_instance & functions"]
    CheckInstances --> RecurseDeps["Traverse dependencies & subgraphs"]
    
    Node["Node Parameters & Variables"] --> VarKey["variable_key(...)"]
    VarKey --> EvalFunctions["Traverse Value::Function / PatternGraph"]
    VarKey --> ExtractNames["Extract $variables & input_value names"]
    ExtractNames --> HashHasher["DefaultHasher finalize"]

    style Pkg fill:#fff,stroke:#000,stroke-width:1px
    style TreeHash fill:#fff,stroke:#000,stroke-width:1px
    style HashGraph fill:#fff,stroke:#000,stroke-width:1px
    style CheckInstances fill:#fff,stroke:#000,stroke-width:1px
    style RecurseDeps fill:#fff,stroke:#000,stroke-width:1px
    style Node fill:#fff,stroke:#000,stroke-width:1px
    style VarKey fill:#fff,stroke:#000,stroke-width:1px
    style EvalFunctions fill:#fff,stroke:#000,stroke-width:1px
    style ExtractNames fill:#fff,stroke:#000,stroke-width:1px
    style HashHasher fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [crates/eval/src/cache_key.rs:37-134]()

---

## 3. Invalidation and Instance Resolution

Cache invalidation occurs across document edits, linked package updates, and graph cooking cycles.

- **Selective Invalidation**: Integration tests demonstrate that editing a node (e.g., `blur` intensity) invalidates the modified node and its downstream dependents while leaving upstream nodes (e.g., `uniform` noise) cached (`[crates/eval/src/tests.rs:28-43]()`).
- **Linked Packages and Epochs**: When external linked packages change, `refresh_links_from` traverses dependency trees, increments `cook_epoch`, and marks sessions dirty (`[crates/engine/src/linked_packages.rs:103-155]()`).
- **Function Instance Resolution**: `resolve_instances` recursively checks function graph boundaries, expands nodes with bounded depth limits (8 levels, 4096 nodes), and maps parameter ports before evaluation (`[crates/nodes/src/function/resolve_instances.rs:1-80]()`).

Sources: [crates/eval/src/tests.rs:28-43](), [crates/engine/src/linked_packages.rs:103-155](), [crates/nodes/src/function/resolve_instances.rs:1-80]()

---

## 4. Evaluation Integration and Data Flow

During graph execution (`cook` in `crates/eval/src/graph_execution.rs`), the engine prepares execution contexts and coordinates with the cache.

1. **Options & Inputs**: Input image overrides and graph resources are bound (`[crates/eval/src/graph_execution.rs:16-30]()`).
2. **PreparedGraph Construction**: `PreparedGraph::new` resolves topological execution order and port connections (`[crates/eval/src/graph_execution.rs:32]`, [crates/eval/src/prepared_graph.rs:14-28]()).
3. **Variable Injection**: Exposed parameters and system variables (`$time`, `$uvtile`, `$normalformat`, `$physicalsize`) are inserted into the variable map (`[crates/eval/src/graph_execution.rs:35-44]()`).
4. **Node Evaluation & Caching**: Iterating through the topological order, `cook_node` evaluates each node using the `Mutex<Cache>`, returning cached outputs on cache hits (`[crates/eval/src/graph_execution.rs:45-54]()`, [crates/eval/src/tests.rs:35-37]()).

Sources: [crates/eval/src/graph_execution.rs:10-57](), [crates/eval/src/prepared_graph.rs:14-28](), [crates/eval/src/tests.rs:35-37]()

---

# Page: Image and Geometry Primitives

# Image and Geometry Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [crates/core/src/package.rs](crates/core/src/package.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/engine/src/graph_cmds.rs](crates/engine/src/graph_cmds.rs)
- [crates/engine/src/graph_cmds.test.rs](crates/engine/src/graph_cmds.test.rs)
- [crates/formats/Cargo.toml](crates/formats/Cargo.toml)
- [crates/formats/src/dds_image.rs](crates/formats/src/dds_image.rs)
- [crates/formats/src/image.rs](crates/formats/src/image.rs)
- [crates/formats/src/lib.rs](crates/formats/src/lib.rs)
- [crates/formats/src/mesh.rs](crates/formats/src/mesh.rs)
- [crates/geom/src/mesh.rs](crates/geom/src/mesh.rs)
- [crates/image/src/lib.rs](crates/image/src/lib.rs)
- [crates/nodes/src/atomic/text.rs](crates/nodes/src/atomic/text.rs)
- [crates/ui-egui/src/property/parameter.rs](crates/ui-egui/src/property/parameter.rs)
- [docs/testing-ci.md](docs/testing-ci.md)

</details>



The purpose and scope of this section cover the internal representation and manipulation of image buffers and geometric meshes within MaterialCraft. Specifically, this encompasses the copy-on-write image plane model in `crates/image` (`[crates/image/src/lib.rs:1-45]()`), the triangle mesh and attribute structures in `crates/geom` (`[crates/geom/src/mesh.rs:1-43]()`), and the format loaders that ingest external asset files into these core primitives (`[crates/formats/src/mesh.rs:1-122]()`, `[crates/formats/src/image.rs:1-56]()`).

---

## 1. Copy-on-Write Image Planes (`crates/image`)

MaterialCraft utilizes a shared, copy-on-write image representation in `materialcraft-image` to ensure that cached node outputs can be passed around without redundant memory allocations or copies (`[crates/image/src/lib.rs:1-7]()`).

### Data Structures

An [`Image`] consists of dimensions `w` and `h`, a pixel format [`Kind`] (either grayscale or RGBA), and a reference-counted vector of single-precision floating-point values (`[crates/image/src/lib.rs:38-45]()`). 

```rust
// Conceptual representation of Image and Kind
pub enum Kind {
    Gray, // 1 channel
    Color, // 4 channels (RGBA)
}

pub struct Image {
    pub w: u32,
    pub h: u32,
    pub kind: Kind,
    pub data: Arc<Vec<f32>>,
}
```

Equality comparisons on [`Image`] leverage pointer equality (`Arc::ptr_eq`) alongside value equality to optimize cache lookup validation (`[crates/image/src/lib.rs:47-51]()`).

### Parallel Generation and Sampling

Image mutation and generation routines use `rayon` to execute operations in parallel across image rows (`[crates/image/src/lib.rs:12-88]()`). Filtering and sampling functions—such as bilinear sampling (`Image::sample`) and nearest-neighbor sampling (`Image::sample_nearest`)—operate on normalized coordinate spaces with configurable edge tiling or clamping semantics (`[crates/image/src/lib.rs:58-62]`, `[crates/image/src/lib.rs:135-179]()`).

```mermaid
graph TD
    subgraph "Code Entity Space: materialcraft-image"
        A["Image"] --> B["Kind::Gray"]
        A --> C["Kind::Color"]
        A --> D["Arc<Vec<f32>>"]
        E["Image::generate"] -->|Parallel Rows| F["rayon::prelude"]
        G["Image::sample"] -->|Bilinear Interpolation| H["Image::get"]
    end
```
*Sources: [crates/image/src/lib.rs:12-88](), [crates/image/src/lib.rs:135-179]()*

Sources: `[crates/image/src/lib.rs:1-194]()`

---

## 2. Geometry Primitives and Meshes (`crates/geom`)

The `materialcraft-geom` crate provides structural definitions for triangle meshes used by the 3D viewport and rendering subsystems (`[crates/geom/src/mesh.rs:1-43]()`).

### Mesh Layout and Submeshes

A [`Mesh`] stores parallel vertex attribute vectors in world space, conforming to the glTF coordinate convention (origin top-level, V downward) (`[crates/geom/src/mesh.rs:29-43]()`):
* `positions`: Vertex coordinates as `Vec3` (`[crates/geom/src/mesh.rs:32]()`).
* `normals`: Surface normals as `Vec3` (`[crates/geom/src/mesh.rs:33]()`).
* `tangents`: Tangent vectors as `Vec4` (`xyz` tangent, `w` bitangent sign) (`[crates/geom/src/mesh.rs:34-35]()`).
* `uvs`: Texture coordinates as `Vec2` (`[crates/geom/src/mesh.rs:36]()`).
* `colors`: Optional RGBA vertex colors (`[crates/geom/src/mesh.rs:37-38]()`).
* `indices`: Triangle index buffer (`[crates/geom/src/mesh.rs:39]()`).
* `submeshes`: Contiguous index ranges mapped to specific material indices (`[crates/geom/src/mesh.rs:7-15]`, `[crates/geom/src/mesh.rs:41]()`).

### Attribute Generation and Validation

The engine automatically calculates or repairs missing mesh attributes during asset ingestion:
* **Validation**: [`Mesh::validate`] checks that attribute lengths match the position count, index counts are multiples of 3, indices are within bounds, and values are finite (`[crates/geom/src/mesh.rs:88-121]()`).
* **Normals**: [`Mesh::compute_normals`] generates area-weighted smooth normals over the index buffer (`[crates/geom/src/mesh.rs:123-137]()`).
* **Tangents**: [`Mesh::compute_tangents`] invokes `mikktspace` to generate tangent spaces, falling back to simple triangle tangents if generation fails or degenerate geometries are encountered (`[crates/geom/src/mesh.rs:139-160]()`).

```mermaid
graph TD
    subgraph "Code Entity Space: materialcraft-geom"
        M["Mesh"] --> P["positions: Vec<Vec3>"]
        M --> N["normals: Vec<Vec3>"]
        M --> T["tangents: Vec<Vec4>"]
        M --> U["uvs: Vec<Vec2>"]
        M --> I["indices: Vec<u32>"]
        M --> S["submeshes: Vec<SubMesh>"]
        
        M --> VFn["Mesh::validate"]
        M --> CNFn["Mesh::compute_normals"]
        M --> CTFn["Mesh::compute_tangents"]
    end
```
*Sources: [crates/geom/src/mesh.rs:30-43](), [crates/geom/src/mesh.rs:88-160]()*

Sources: `[crates/geom/src/mesh.rs:1-165]()`

---

## 3. Asset Ingestion and Format Decoders (`crates/formats`)

The `materialcraft-formats` crate bridges external file representations with the core `Image` and `Mesh` structures, implementing safety checks and normalization pipelines (`[crates/formats/src/mesh.rs:1-140]`, `[crates/formats/src/image.rs:1-56]()`).

### Mesh Loading and Normalization

[`load_mesh`] accepts Wavefront OBJ, glTF, and GLB files (`[crates/formats/src/mesh.rs:10-140]()`). 
1. **Safety Bounding**: Input parsing is bounded by `MAX_VERTICES` and `MAX_TRIANGLES` to prevent resource exhaustion attacks (`[crates/formats/src/mesh.rs:13-73]()`).
2. **Attribute Repair**: If a mesh lacks usable UVs, a box projection (`box_uvs`) is applied (`[crates/formats/src/mesh.rs:129-132]()`).
3. **Normalization**: The mesh is normalized to fit a unit sphere at the origin (`[crates/formats/src/mesh.rs:133]()`).
4. **Finalization**: Missing normals and tangents are computed before validation (`[crates/formats/src/mesh.rs:134-139]()`).

### Image Decoders

Image files (including PNG, JPEG, EXR, HDR, and SVG via `crate::svg::decode`) are decoded into linear float images via [`decode`] (`[crates/formats/src/image.rs:7-56]()`). Specialized decoders such as [`crate::dds_image::decode`] handle DirectDraw Surface compression containers and surface views (`[crates/formats/src/dds_image.rs:4-24]()`). 8-bit sRGB color planes are automatically linearized upon ingestion unless explicitly flagged otherwise (`[crates/formats/src/image.rs:48-55]()`).

Sources: `[crates/formats/src/mesh.rs:1-161]`, `[crates/formats/src/lib.rs:1-54]`, `[crates/formats/src/image.rs:1-127]`, `[crates/formats/src/dds_image.rs:1-24]()`

---

# Page: Engine and Session

# Engine and Session

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/engine/src/file_cmds.rs](crates/engine/src/file_cmds.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/tests/session.rs](crates/engine/tests/session.rs)
- [crates/ui-egui/src/explorer.rs](crates/ui-egui/src/explorer.rs)

</details>



## Purpose and Scope

The L3 Engine layer (`crates/engine`) orchestrates material authoring sessions, handling user intent dispatch, document modification tracking, undo/redo history through snapshots, file serialization, and output exports. It bridges the core data model (`crates/core`) and evaluation engine (`crates/eval`) with user interfaces, headless RPC runners, and AI agent control protocols. 

For detailed information on specific subsystems, consult the child pages:
- [Session State and Undo](#4.1)
- [Command Registry](#4.2)
- [File, Export and Linked Packages](#4.3)

Sources: `crates/engine/src/lib.rs:1-142` [crates/engine/src/lib.rs:1-141]()

---

## Session State and Undo

The central state container is the `Session` struct (`crates/engine/src/session.rs`), which maintains the active `Package`, graph navigation indices, node selections, 2D/3D viewport parameters, undo snapshots, and evaluation caches. Mutating operations are wrapped in transaction boundaries via `Session::edit` or `Session::edit_merged`, creating `Snapshot` instances to support transactional undo and redo tracking.

```mermaid
graph TD
    subcode["Natural Language Space"]
        UserUndo["User Undo/Redo Request"]
        Transaction["Edit Transaction"]
    end
    subentity["Code Entity Space"]
        Session["Session struct (crates/engine/src/session.rs)"]
        History["DocumentHistory (crates/engine/src/document_history.rs)"]
        Snapshot["Snapshot struct (crates/engine/src/snapshot.rs)"]
        Pkg["Package struct (crates/core)"]
    end

    UserUndo -->|"triggers"| History
    Transaction -->|"captures"| Snapshot
    Snapshot -->|"restores state into"| Pkg
    History -->|"manages stack of"| Snapshot
    Session -->|"contains"| History
    Session -->|"contains"| Pkg

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Title: Session State Entity Relationships*

Changes to graph topologies increment `Session::dirty` and invalidate the evaluation epochs (`Session::cook_epoch`), triggering background or synchronous re-cooks. Multiple open documents are managed within a document collection inside the session context.

For details, see [Session State and Undo](#4.1).

Sources: `crates/engine/src/session.rs:118-168` [crates/engine/src/session.rs:118-168](), `crates/engine/src/lib.rs:1-142` [crates/engine/src/lib.rs:1-141]()

---

## Command Registry

Every user-visible action, CLI invocation, network RPC, and MCP tool call is defined as a `CommandSpec` in the command registry (`crates/engine/src/commands.rs`). Commands encapsulate metadata (menus, keyboard shortcuts, parameter descriptions), a permission check (`enabled`), and an execution closure (`run`).

```mermaid
graph TD
    subcode["Natural Language Space"]
        UI["Egui UI Action / Shortcut"]
        CLI["CLI / MCP Tool Request"]
    end
    subentity["Code Entity Space"]
        Registry["command_specs() (crates/engine/src/commands.rs)"]
        Spec["CommandSpec struct"]
        Execute["execute() function"]
        Inspect["inspect::session() (crates/engine/src/inspect.rs)"]
    end

    UI -->|"invokes by ID"| Execute
    CLI -->|"invokes by ID"| Execute
    Execute -->|"looks up"| Registry
    Registry -->|"contains"| Spec
    Spec -->|"validates & runs"| SessionState["Session State"]
    Execute -->|"queries state via"| Inspect

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Title: Command Dispatch Architecture*

Commands span across graph editing, node manipulation, wire routing, material parameter adjustments, viewport configurations, folder hierarchies, resource imports, annotations, and package management. State inspections can be retrieved at any point via `inspect::session`, providing agents and UI panels with a complete JSON representation of the session state.

For details, see [Command Registry](#4.2).

Sources: `crates/engine/src/commands.rs:12-23` [crates/engine/src/commands.rs:12-23](), `crates/engine/src/commands.rs:100-112` [crates/engine/src/commands.rs:100-112](), `crates/engine/src/inspect.rs:7-98` [crates/engine/src/inspect.rs:7-98]()

---

## File, Export and Linked Packages

File IO and packaging operations are implemented in `crates/engine/src/file_cmds.rs`. This module handles opening and saving Substance Archive (`.sbs`) files alongside adjacent resources, as well as standalone MaterialCraft project archives (`.mcraft`).

The export pipeline cooks graphs at requested resolutions and color spaces (sRGB, linear, or raw), outputting bitmap formats like PNG, JPEG, TGA, BMP, WebP, EXR, or HDR. Furthermore, the engine manages linked package sources and asset dependencies, resolving external node libraries and embedded resources during evaluation.

For details, see [File, Export and Linked Packages](#4.3).

Sources: `crates/engine/src/file_cmds.rs:13-58` [crates/engine/src/file_cmds.rs:13-58](), `crates/engine/tests/session.rs:26-70` [crates/engine/tests/session.rs:26-70]()

---

# Page: Session State and Undo

# Session State and Undo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/document_history_commands.rs](crates/engine/src/document_history_commands.rs)
- [crates/engine/src/edit_cmds.rs](crates/engine/src/edit_cmds.rs)
- [crates/engine/src/file_cmds.rs](crates/engine/src/file_cmds.rs)
- [crates/engine/src/open_document.rs](crates/engine/src/open_document.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/src/session.test.rs](crates/engine/src/session.test.rs)
- [crates/engine/tests/it/open_documents.rs](crates/engine/tests/it/open_documents.rs)
- [crates/engine/tests/session.rs](crates/engine/tests/session.rs)
- [crates/ui-egui/src/graph/frames.rs](crates/ui-egui/src/graph/frames.rs)
- [crates/ui-egui/src/graph/review_tests.rs](crates/ui-egui/src/graph/review_tests.rs)
- [crates/ui-egui/src/unsaved.test.rs](crates/ui-egui/src/unsaved.test.rs)

</details>



## Purpose and Scope

This page covers the engine-level session management in MaterialCraft (`crates/engine`), focusing on the `Session` struct, transactional edits (`edit`, `edit_merged`, `group`), snapshotting, the undo-redo document history stack, multiple open documents (`OpenDocument`), and execution synchronization via dirty flags and cook epochs.

Sources: `crates/engine/src/session.rs:1-175`, `crates/engine/src/open_document.rs:1-137`

---

## The Session Structure

The primary state container for the application is `Session`, defined in `crates/engine/src/session.rs`. It encapsulates the active document package, evaluation environment, navigation state, view configurations, clipboards, and cache handles.

The `Session` struct maintains several key fields:
- `pkg`: The active `Package` being edited (`materialcraft_core::Package`) [crates/engine/src/session.rs:128]().
- `graph`: The index of the active graph within `pkg.graphs` [crates/engine/src/session.rs:132]().
- `selection`: A vector of selected `NodeId` elements on the current canvas [crates/engine/src/session.rs:133]().
- `view2d` and `view3d`: Configuration structs controlling 2D texture inspection parameters and 3D viewport rendering properties (such as environment maps, camera orbits, tiling, and exposure) [crates/engine/src/session.rs:18-113, 136-137]().
- `history`: The document history stack (`DocumentHistory`) tracking undo and redo states [crates/engine/src/session.rs:165]().
- `dirty` and `cook_epoch`: Flags and sequence numbers managing graph re-evaluation triggers and worker cache invalidation [crates/engine/src/session.rs:156-158]().

Title: Session State Data Flow and Code Entities
```mermaid
graph TD
    subcode ["Natural Language Space"]
        S1["Active Package & Graphs"] --> S2["Edit Transactions"]
        S2 --> S3["Undo-Redo Stack"]
        S3 --> S4["Multiple Open Documents"]
    end
    subcode ["Code Entity Space"]
        CE1["materialcraft_engine::Session"] --> CE2["materialcraft_core::Package"]
        CE2 --> CE3["materialcraft_engine::OpenDocument"]
        CE3 --> CE4["materialcraft_engine::DocumentHistory"]
        CE4 --> CE5["materialcraft_engine::snapshot::Snapshot"]
    end
    S1 -.-> CE1
    S2 -.-> CE4
    S3 -.-> CE5
    S4 -.-> CE3
```
Sources: `crates/engine/src/session.rs:118-168`, `crates/engine/src/open_document.rs:1-21`

---

## Snapshots and Edit Operations

Mutations to the document package are performed transactionally through helper methods on `Session` and `OpenDocument` to ensure atomicity and automatic history recording.

- `edit(label, closure)`: Captures a `Snapshot` of the current state, executes the closure mutating the package, and records the snapshot in the history stack if successful. If the closure returns an `Err`, the session state is rolled back to the pre-edited snapshot [crates/engine/src/open_document.rs:50-62]().
- `edit_merged(key, label, closure)`: Similar to `edit`, but successive calls sharing the same string `key` overwrite the most recent undo step rather than appending a new one. This is used for continuous operations like slider drags [crates/engine/src/session.test.rs:30-48]().
- `group(label, closure)` / `begin_group` / `end_group`: Bundles multiple distinct edit commands into a single undo entry. If any nested edit fails or the group fails, all intermediate edits within the group are reverted atomically [crates/engine/src/session.test.rs:71-126]().

Title: "Transaction and Snapshot Flow"
```mermaid
graph TD
    Call["Session::edit or edit_merged"] --> Snapshot["OpenDocument::snapshot"]
    Snapshot --> Mutate["Closure execution: fn(&mut Package)"]
    Mutate --> Check{Error?}
    Check -->|Err| Restore["OpenDocument::restore (Rollback)"]
    Check -->|Ok| Record["DocumentHistory::record"]
    Record --> Modified["Set modified = true, dirty = true"]
```
Sources: `crates/engine/src/open_document.rs:24-63`, `crates/engine/src/session.test.rs:30-126`

---

## Undo-Redo System and Document History

The undo-redo stack is driven by `DocumentHistory` and exposed via standard editing commands (`edit.undo`, `edit.redo`) defined in `crates/engine/src/document_history_commands.rs`.

- When `edit.undo` is dispatched, the session pops the current state into the redo stack and restores the previous `Snapshot` [crates/engine/src/document_history_commands.rs:45-49]().
- The number of retained history steps is bounded by `HistoryPrefs::undo_limit` (defaulting to a configurable range between 1 and 10,000 steps) [crates/engine/src/document_history_commands.rs:34-43]().
- Document history actions can target background open documents without requiring activation, via the `document` parameter in command payloads [crates/engine/src/document_history_commands.rs:16-21, 45-54]().

Sources: `crates/engine/src/document_history_commands.rs:1-119`, `crates/engine/src/session.test.rs:155-181`

---

## Open Documents and Multi-Document Context

MaterialCraft supports opening multiple SBS or `.mcraft` packages simultaneously. While one document is active in the `Session`, background open documents are stored in `Session::documents` as `OpenDocument` instances (`crates/engine/src/open_document.rs`) [crates/engine/src/session.rs:124]().

An `OpenDocument` retains its own package, path, graph pointer, selection state, modification flags, and history stack [crates/engine/src/open_document.rs:5-21]. Switching documents via `package.activate` invokes `OpenDocument::exchange`, which swaps the active session fields with the target document storage [crates/engine/src/open_document.rs:106-137]().

Sources: `crates/engine/src/open_document.rs:1-137`, `crates/engine/tests/it/open_documents.rs:1-137`

---

## Dirty Flags and Cook Epochs

To optimize graph evaluation and prevent stale background cache publications, the session manages two synchronization markers:

- `dirty`: A boolean flag set whenever graph topology or node parameters change, indicating that the active graph requires a re-cook before rendering [crates/engine/src/session.rs:155-156]().
- `cook_epoch`: A monotonically increasing 64-bit integer (`u64`) incremented during document switches or cache clears. Background cooker worker threads attach the active `cook_epoch` to their results; if the session's epoch advances while a background cook is running, the stale output is discarded [crates/engine/src/session.rs:157-158](), [crates/engine/src/open_document.rs:130-136]().

Sources: `crates/engine/src/session.rs:146-160`, `crates/engine/src/open_document.rs:130-136`

---

# Page: Command Registry

# Command Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/graph.rs](crates/core/src/graph.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/engine/src/explorer_clipboard_commands.rs](crates/engine/src/explorer_clipboard_commands.rs)
- [crates/engine/src/folder_commands.rs](crates/engine/src/folder_commands.rs)
- [crates/engine/src/graph_cmds.rs](crates/engine/src/graph_cmds.rs)
- [crates/engine/src/graph_cmds.test.rs](crates/engine/src/graph_cmds.test.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/material_cmds.rs](crates/engine/src/material_cmds.rs)
- [crates/engine/src/node_cmds.rs](crates/engine/src/node_cmds.rs)
- [crates/engine/src/node_library_commands.rs](crates/engine/src/node_library_commands.rs)
- [crates/engine/src/package_commands.rs](crates/engine/src/package_commands.rs)
- [crates/engine/src/resource_commands.rs](crates/engine/src/resource_commands.rs)
- [crates/eval/src/lib.rs](crates/eval/src/lib.rs)
- [crates/image/src/lib.rs](crates/image/src/lib.rs)
- [crates/ui-egui/src/explorer.rs](crates/ui-egui/src/explorer.rs)
- [crates/ui-egui/src/explorer/explorer_tree.rs](crates/ui-egui/src/explorer/explorer_tree.rs)
- [crates/ui-egui/src/property/parameter.rs](crates/ui-egui/src/property/parameter.rs)
- [crates/ui-egui/tests/snapshot/explorer.rs](crates/ui-egui/tests/snapshot/explorer.rs)

</details>



## Purpose and Scope

The Command Registry functions as the unified dispatch and specification layer for MaterialCraft. Every user-visible action, UI button click, keyboard shortcut, CLI invocation, network control channel message, and Model Context Protocol (MCP) tool call resolves to a stable command ID registered in the engine [crates/engine/src/commands.rs:1-24](). This page details the command specification structure, execution flow, core domain command sets (graph, node, wire, material, view, folder, resource, annotation, and package commands), and programmatic session inspection.

Sources: `[crates/engine/src/commands.rs:1-24](), [crates/engine/src/lib.rs:50-93]()`

---

## Command Specifications and Registration

Commands are declared using the `CommandSpec` struct and aggregated via a centralized lazy initialization block in `command_specs()` [crates/engine/src/commands.rs:12-23](), [crates/engine/src/lib.rs:50-93](). 

### Structure of `CommandSpec`

Each command definition provides metadata for both human UI rendering and automated agent discovery:
- `id`: Unique dot-notation string identifier (e.g., `"graph.node.add"`, `"file.exportMaterial"`).
- `label`: Human-readable description.
- `menu`: Menu category placement slice (e.g., `["File"]`).
- `shortcut`: Optional egui keybinding string (e.g., `"Shift+D"`).
- `params`: JSON parameter schema description string.
- `enabled`: Predicate function evaluating whether the command can run given the current `Session` state.
- `run`: Execution closure taking a mutable reference to `Session` and a JSON value object, returning a `Result<serde_json::Value>`.

```rust
pub struct CommandSpec {
    pub id: &'static str,
    pub label: &'static str,
    pub menu: &'static [&'static str],
    pub shortcut: Option<&'static str>,
    pub params: &'static str,
    pub enabled: Enabled,
    pub run: Run,
}
```

Sources: `[crates/engine/src/commands.rs:12-23](), [crates/engine/src/lib.rs:50-93]()`

---

## Command Dispatch and Execution Flow

When a command is invoked from the UI, CLI, or control socket, the engine routes the call through `materialcraft_engine::commands::execute` [crates/engine/src/commands.rs:100-112](). 

Title: Command Dispatch Architecture

```mermaid
graph TD
    UI["ui-egui::MaterialCraftApp"] -->|invoke| Exec["commands::execute(s, id, params)"]
    CLI["materialcraft-cli / MCP"] -->|execute| Exec
    Exec --> Find["commands::find(id) -> Option<&CommandSpec>"]
    Find -->|Found| Check["(spec.enabled)(s) -> Result<(), String>"]
    Check -->|Ok| Run["(spec.run)(s, params) -> Result<Value>"]
    Run --> Clean["Clear stale selections / annotations"]
    Clean --> Out["Return Result<Value, EngineError>"]
    Check -->|Err| ErrOut["Return EngineError::Disabled"]
    Find -->|None| Unknown["Return EngineError::UnknownCommand"]
```

Sources: `[crates/engine/src/commands.rs:100-112]()`

---

## Domain Command Categories

Commands are grouped into distinct modules across the codebase and aggregated into the global registry [crates/engine/src/lib.rs:50-93](). 

### Graph Commands
Graph management commands (`graph.*`) handle navigation, layout configuration, random seed assignment, and cooking actions [crates/engine/src/graph_cmds.rs:1-60]().
- `graph.open`: Switches the active graph index in session state and resets related viewport/selection context [crates/engine/src/graph_cmds.rs:74-83]().
- `graph.delete`: Removes a graph from the active package and updates active indices [crates/engine/src/graph_cmds.rs:85-103]().
- `graph.size`: Configures output dimensions in pixels or powers of two (`log2`) [crates/engine/src/graph_cmds.rs:119-134]().
- `graph.seed`: Updates the random generation seed for procedural node operations [crates/engine/src/graph_cmds.rs:16-23]().
- `graph.cook`: Forces re-evaluation of the graph or cache targets [crates/engine/src/graph_cmds.rs:25-33]().

Sources: `[crates/engine/src/graph_cmds.rs:10-60]()`

### Node Commands
Node operations (`graph.node.*`) manage node lifecycle, positioning, parametrization, and base inheritance settings [crates/engine/src/node_cmds.rs:1-46]().
- `graph.node.add`: Instantiates a node definition from the catalog, validates parameters, and optionally wires input ports [crates/engine/src/node_cmds.rs:15-23]().
- `graph.node.move`: Translates or repositions selected nodes with optional grid snapping [crates/engine/src/node_cmds.rs:24-24]().
- `graph.node.rename`: Updates node labels [crates/engine/src/node_cmds.rs:25-25]().
- `graph.node.disable`: Toggles node bypassing during evaluation [crates/engine/src/node_cmds.rs:26-26]().
- `graph.node.param`: Sets typed parameter values (scalars, vectors, colors, enums) [crates/engine/src/node_cmds.rs:27-35]().
- `graph.node.base`: Configures per-node override/inheritance settings for resolution, format, and tiling [crates/engine/src/node_cmds.rs:36-44]().

Sources: `[crates/engine/src/node_cmds.rs:13-46]()`

### Material and Export Commands
Material operations (`file.*`, `graph.input.*`) bridge procedural graphs with portable material formats and external tools [crates/engine/src/material_cmds.rs:22-53]().
- `file.exportMaterial`: Cooks a graph and packages it into a portable `.mcmat` archive containing maps, exposed parameters, and source SBS descriptors [crates/engine/src/material_cmds.rs:24-32]().
- `file.sendToTextureCraft`: Exports a portable material directly into TextureCraft's local library directory [crates/engine/src/material_cmds.rs:34-41]().
- `graph.input.bind` / `graph.input.unbind`: Associates bitmap resources or image files with input nodes (`input_color`, `input_grayscale`) [crates/engine/src/material_cmds.rs:43-51]().

Sources: `[crates/engine/src/material_cmds.rs:22-53]()`

---

## Session Inspection (`session.inspect`)

For headless automation, testing, and agent reasoning without GUI screenshots, `materialcraft_engine::inspect::session` generates a comprehensive JSON snapshot of the entire session state [crates/engine/src/inspect.rs:1-98]().

Title: Inspection Data Aggregation

```mermaid
graph TD
    Req["inspect::session(session, requested_graph)"] --> Doc["session.inspect_documents()"]
    Req --> Pkg["Package metadata, folders, warnings, resources"]
    Req --> Graphs["Graph summaries & active graph nodes"]
    Req --> Cooked["Cooked node execution metrics (ms, errors, values, mean)"]
    Req --> Sel["Selection, view2d, view3d, camera settings"]
    Req --> History["Undo/redo stack & log history"]
    Doc --> JSON["serde_json::Value (Complete Session Payload)"]
    Pkg --> JSON
    Graphs --> JSON
    Cooked --> JSON
    Sel --> JSON
    History --> JSON
```

Sources: `[crates/engine/src/inspect.rs:7-98]()`

---

# Page: File, Export and Linked Packages

# File, Export and Linked Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/server/parameter/export_params.rs](crates/automation/src/server/parameter/export_params.rs)
- [crates/engine/src/color_space.rs](crates/engine/src/color_space.rs)
- [crates/engine/src/export_request.rs](crates/engine/src/export_request.rs)
- [crates/engine/src/export_size.rs](crates/engine/src/export_size.rs)
- [crates/engine/src/file_cmds.rs](crates/engine/src/file_cmds.rs)
- [crates/engine/src/linked_files.rs](crates/engine/src/linked_files.rs)
- [crates/engine/src/linked_resource.rs](crates/engine/src/linked_resource.rs)
- [crates/engine/src/node_library.rs](crates/engine/src/node_library.rs)
- [crates/engine/src/node_library.test.rs](crates/engine/src/node_library.test.rs)
- [crates/engine/src/package_file_commands.rs](crates/engine/src/package_file_commands.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/tests/it/export_names.rs](crates/engine/tests/it/export_names.rs)
- [crates/engine/tests/it/node_library.rs](crates/engine/tests/it/node_library.rs)
- [crates/engine/tests/package_resources.rs](crates/engine/tests/package_resources.rs)
- [crates/engine/tests/session.rs](crates/engine/tests/session.rs)
- [crates/formats/src/project.rs](crates/formats/src/project.rs)
- [crates/formats/src/project/project_files.rs](crates/formats/src/project/project_files.rs)
- [crates/formats/src/sbs/embedded.rs](crates/formats/src/sbs/embedded.rs)
- [crates/formats/src/sbs/library.rs](crates/formats/src/sbs/library.rs)
- [crates/formats/src/sbs/library_layout.rs](crates/formats/src/sbs/library_layout.rs)
- [crates/formats/tests/project_packages.rs](crates/formats/tests/project_packages.rs)
- [crates/ui-egui/src/library.test.rs](crates/ui-egui/src/library.test.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)

</details>



## Purpose and Scope

This page details the L3 engine file handling layer, export pipeline, linked resources, packages, and the node library architecture in MaterialCraft. It covers file command specifications (`file.new`, `file.open`, `file.save`, `file.export`), export parameter parsing, size/color-space constraints, secure archive resolution, and the discovery of bundled/disk-based Substance (`.sbs`) libraries.

Sources: `crates/engine/src/file_cmds.rs:1-58`, `crates/formats/src/project.rs:1-83`, `crates/formats/sbs/library.rs:1-47`

---

## 1. File Commands and Session Lifecycle

File commands are defined in `crates/engine/src/file_cmds.rs` via `specs()`, mapping JSON RPC-style command descriptors (`file.new`, `file.newPackage`, `file.open`, `file.save`, `file.saveAs`, `file.export`, `file.importBitmap`) to internal engine handlers [crates/engine/src/file_cmds.rs:13-58].

When a package is opened or reloaded, `replace_package` resets session views, clears decoded image caches, resets document history, and updates package dependencies [crates/engine/src/file_cmds.rs:111-130].

```mermaid
graph TD
    subcode["Code Entity Space"]
    FC["crates/engine/src/file_cmds.rs:file_cmds::specs"] -->|Dispatches| NG["crates/engine/src/file_cmds.rs::new_graph"]
    FC -->|Dispatches| OP["crates/engine/src/file_cmds.rs::open"]
    FC -->|Dispatches| SV["crates/engine/src/file_cmds.rs::save"]
    FC -->|Dispatches| EX["crates/engine/src/file_cmds.rs::export"]
    OP -->|Calls| OB["crates/engine/src/file_cmds.rs::open_bytes_linked"]
    OB -->|Replaces State| RP["crates/engine/src/file_cmds.rs::replace_package"]
    RP -->|Updates| SES["crates/engine/src/session.rs::Session"]
```

**Figure 1**: File command routing from specification registry to session state replacement.

Sources: `crates/engine/src/file_cmds.rs:13-130`, `crates/engine/src/session.rs:118-168`

---

## 2. Export Pipeline: Requests, Sizes, and Color Spaces

The `file.export` command cooks the active graph and writes its outputs to disk [crates/engine/src/file_cmds.rs:37-44]. Parameters govern file formats (`png`, `jpg`, `tga`, `bmp`, `webp`, `exr`, `hdr`), naming patterns, bit depths (`8`, `16`, `32`), and target sizing [crates/engine/src/file_cmds.rs:41].

Sizing rules clamp dimensions to powers of two between `16` and `8192` [crates/engine/tests/session.rs:94-123]. Passing `0` or `null` uses the native graph dimensions while preserving proportions [crates/engine/tests/session.rs:108-110]. 

Color spaces default to sRGB for color output types (base color, emissive, specular) and raw/linear for data maps (normal, roughness, metallic, height, ambient occlusion, opacity) [docs/file-format-parity.md:34-35].

Sources: `crates/engine/src/file_cmds.rs:37-44`, `crates/engine/tests/session.rs:94-123`, `docs/file-format-parity.md:34-36`

---

## 3. Linked Packages, Archives, and Resources

MaterialCraft reads and writes both `.sbs` package collections and `.mcraft` ZIP archives (`crates/formats/src/project.rs`) [docs/file-format-parity.md:14-16]. 

### Archive Security Limits
To prevent denial-of-service via malformed or malicious files, archives enforce strict resource constraints during unzipping:
* `MAX_ENTRIES`: `100,000` maximum members per archive [crates/formats/src/project.rs:17].
* `MAX_ENTRY_BYTES`: `256 MiB` per uncompressed file entry [crates/formats/src/project.rs:18].
* `MAX_TOTAL_BYTES`: `1 GiB` aggregate expansion limit across all archive members [crates/formats/src/project.rs:22].

### Path Resolution
Linked assets and dependencies are resolved securely to prevent absolute path traversal or escaping the archive/resource root [crates/formats/src/project.rs:62-82, crates/engine/src/linked_resource.rs:7-47]. The `linked_resource::reader` closure checks path components, enforces the `MAX_LINKED_RESOURCE` cap (`256 MiB`), and maps `sbs://` portable library aliases [crates/engine/src/linked_resource.rs:3-47].

```mermaid
graph TD
    subcode["Code Entity Space"]
    LR["crates/engine/src/linked_resource.rs::reader"] -->|Checks Prefix| SBS{"Reference starts with sbs:// ?"}
    SBS -->|Yes| SLB["crates/formats/src/sbs::library::read"]
    SBS -->|No| FS["crates/engine/src/linked_resource.rs (Filesystem Check)"]
    FS -->|Validates Path & Size| CAN["std::fs::canonicalize & take(MAX_LINKED_RESOURCE)"]
    CAN -->|Returns Bytes| RES["Option<Vec<u8>>"]
```

**Figure 2**: Linked resource reader data flow for local files and `sbs://` library aliases.

Sources: `crates/formats/src/project.rs:14-82`, `crates/engine/src/linked_resource.rs:3-47`

---

## 4. Node Library and Layouts

The node library indexes built-in atomic nodes, function operations, FX-Map operators, and external Substance library files (`sbs://`) [crates/formats/src/sbs/library.rs:1-111, crates/engine/tests/it/node_library.rs:18-38].

### Discovery and Scanning
* `library::root()` checks the `MATERIALCRAFT_SBS_DIR` environment variable, adjacent `assets/sbs` directories relative to the executable, and cargo manifest paths [crates/formats/src/sbs/library.rs:50-64].
* `library::files()` scans directories up to `MAX_DEPTH` (6) and limits entries to `MAX_FILES` (2048), ignoring hidden files and resource directories [crates/formats/src/sbs/library.rs:93-135].
* When disk assets are absent, `library::read()` falls back to bundled binaries such as `functions.sbs` (`library::BUNDLED`) [crates/formats/src/sbs/library.rs:66-91].

### Layout Parsing
`library_layout::read_layout()` parses XML structures from `.sbs` files to extract GUI objects (comments, frames) and spatial layouts without executing the cooking engine [crates/formats/src/sbs/library_layout.rs:1-96]. Bounding boxes classify nodes into library categories such as texture generators, filters, and math functions [crates/formats/src/sbs/library_layout.rs:63-96].

Sources: `crates/formats/src/sbs/library.rs:1-155`, `crates/formats/src/sbs/library_layout.rs:1-96`, `crates/engine/tests/it/node_library.rs:18-38`

---

# Page: File Formats

# File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/package.rs](crates/core/src/package.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/formats/Cargo.toml](crates/formats/Cargo.toml)
- [crates/formats/src/file.rs](crates/formats/src/file.rs)
- [crates/formats/src/lib.rs](crates/formats/src/lib.rs)
- [crates/formats/src/mesh.rs](crates/formats/src/mesh.rs)

</details>



## Purpose and Scope
The `materialcraft-formats` crate (`crates/formats/Cargo.toml`) provides serialization, deserialization, and asset import/export pipelines for MaterialCraft. This encompasses native procedural package files, project archives, portable material definitions, texture codecs, vector graphics, and 3D mesh loaders. 

As a parent page, this section outlines the high-level architecture of file handling within the engine. For granular implementation details, refer to the following child pages:
- [SBS Reader and Writer](#5.1) — Substance XML parsing, serialization, and package layout.
- [Projects, Archives and Portable Materials](#5.2) — `.mcraft` project archives and `.mcmat` portable material bundles.
- [Bitmaps, Vectors and Meshes](#5.3) — Image and DDS codecs, vector import, and mesh validation/processing.

Sources:
- `crates/formats/Cargo.toml` [crates/formats/Cargo.toml:1-28]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Package File (.sbs)"]
        B["Project Archive (.mcraft)"]
        C["Portable Material (.mcmat)"]
        D["Mesh Asset (.obj/.gltf)"]
    end

    subgraph "Code Entity Space"
        E["crate::sbs"]
        F["crate::project"]
        G["crate::material"]
        H["crate::mesh::load_mesh"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
*Figure 1: Mapping high-level file formats to their corresponding parsing modules in `crates/formats`.*

Sources:
- `crates/formats/src/lib.rs` [crates/formats/src/lib.rs:4-8]()
- `crates/formats/src/mesh.rs` [crates/formats/src/mesh.rs:115-140]()

---

## 5.1 SBS Reader and Writer
Native procedural material graphs are stored in package files using the `.sbs` extension (`crates/core/src/package.rs`). The SBS format captures node graphs, graph parameters, folder taxonomies, resource bindings, and dependencies. 

The reader and writer components handle XML mapping, validation, and warning accumulation during round-trip serialization. For detailed parsing strategies, format parity specs, and embedded resource management, see [SBS Reader and Writer](#5.1).

Sources:
- `crates/core/src/package.rs` [crates/core/src/package.rs:1-25]()

---

## 5.2 Projects, Archives and Portable Materials
MaterialCraft manages multi-file workspaces through the `.mcraft` project archive format, which bundles package definitions alongside workspace configurations and linked assets. Atomic file operations (`write_atomic`) ensure safe writes via temporary staging and renaming (`crates/formats/src/file.rs`).

For cross-project distribution, `.mcmat` portable material files encapsulate fully resolved graphs and baked parameters. For details on archive structures, resource linking, and export packaging, see [Projects, Archives and Portable Materials](#5.2).

Sources:
- `crates/formats/src/file.rs` [crates/formats/src/file.rs:17-46]()

---

## 5.3 Bitmaps, Vectors and Meshes
Asset ingestion supports a wide array of external formats. Bitmaps and DirectDraw Surfaces (`.dds`, `.png`, `.exr`, etc.) are decoded via `crates/image`, while SVG files provide scalable vector assets. 

3D meshes (`.obj`, `.glb`, `.gltf`) are ingested via `load_mesh`, enforcing strict bounds on vertex and triangle counts (`MAX_TRIANGLES = 4_000_000`), validating finite numeric ranges, and generating fallback UVs, normals, and tangents when absent (`crates/formats/src/mesh.rs`). For complete codec specifications and mesh normalization workflows, see [Bitmaps, Vectors and Meshes](#5.3).

Sources:
- `crates/formats/src/lib.rs` [crates/formats/src/lib.rs:28-51]()
- `crates/formats/src/mesh.rs` [crates/formats/src/mesh.rs:10-140]()

```mermaid
graph TD
    subgraph "Input Formats"
        I1["BITMAP_EXTENSIONS"]
        I2["VECTOR_EXTENSIONS"]
        I3["MESH_EXTENSIONS"]
    end

    subgraph "Validation & Processing"
        V1["crate::image::decode"]
        V2["resvg"]
        V3["crate::mesh::load_mesh"]
        V4["crate::mesh::check_vertex_bound"]
    end

    I1 --> V1
    I2 --> V2
    I3 --> V3
    V3 --> V4
```
*Figure 2: Asset ingestion and validation flow across image, vector, and geometry pipelines.*

Sources:
- `crates/formats/src/lib.rs` [crates/formats/src/lib.rs:28-51]()
- `crates/formats/src/mesh.rs` [crates/formats/src/mesh.rs:115-140]()

---

# Page: SBS Reader and Writer

# SBS Reader and Writer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/node_library.rs](crates/engine/src/node_library.rs)
- [crates/engine/src/node_library.test.rs](crates/engine/src/node_library.test.rs)
- [crates/engine/tests/it/node_library.rs](crates/engine/tests/it/node_library.rs)
- [crates/formats/src/sbs/constant.rs](crates/formats/src/sbs/constant.rs)
- [crates/formats/src/sbs/library.rs](crates/formats/src/sbs/library.rs)
- [crates/formats/src/sbs/library_layout.rs](crates/formats/src/sbs/library_layout.rs)
- [crates/formats/src/sbs/read.rs](crates/formats/src/sbs/read.rs)
- [crates/formats/src/sbs/sbs_reader.rs](crates/formats/src/sbs/sbs_reader.rs)
- [crates/formats/src/sbs/sbs_writer.rs](crates/formats/src/sbs/sbs_writer.rs)
- [crates/formats/src/sbs/tests.rs](crates/formats/src/sbs/tests.rs)
- [crates/formats/src/sbs/warnings.rs](crates/formats/src/sbs/warnings.rs)
- [crates/ui-egui/src/library.test.rs](crates/ui-egui/src/library.test.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)

</details>



The `materialcraft-formats` crate provides a clean-room parser and serializer for Substance `.sbs` XML files, serving as MaterialCraft's primary project format `[docs/file-format-parity.md:13-16]()`. This document details the implementation of SBS parsing, serialization, constant bounds, error/warning handling, embedded binary assets, library layout parsing, and format parity.

---

## Format Overview and Parity

Substance packages (`.sbs`) are XML documents structured with a root `<package>` element `[crates/formats/src/sbs/read.rs:22-25]()`, containing dependency declarations, resource files, and node graphs. MaterialCraft implements lossless round-tripping for supported node types, parameters, exposed inputs, frames, and embedded resources.

| Feature / Element | Read Support | Write Support | Fidelity / Notes |
|-------------------|--------------|---------------|-----------------|
| `.sbs` Package XML | Yes | Yes | Lossless for files saved by MaterialCraft; guarded by content schema versions. |
| Atomic Filters & Graphs | Yes | Yes | Unsupported nodes become placeholders preserving raw SBS data `[docs/file-format-parity.md:20]()`. |
| Embedded Bitmaps | Yes | Yes | Decoded from base64 `<binembedded>` or external files. |
| Canvas Annotations (Frames/Comments) | Yes | Yes | Preserves position, dimensions, titles, and descriptions. |
| Function Graphs | Partial | Partial | Parameter functions and component expressions are parsed and compiled. |

Sources: `[docs/file-format-parity.md:1-35](), [crates/formats/src/sbs/read.rs:22-25]()`

---

## Constants and Security Bounds

To protect against malformed or maliciously crafted inputs, the SBS reader enforces rigid defensive limits on file sizes, XML depth, node counts, and wire allocations `[crates/formats/src/sbs/constant.rs:1-21]`:

- `MAX_SBS_BYTES`: Limits raw file reads to `256 MiB` `[crates/formats/src/sbs/constant.rs:14]()`.
- `MAX_XML_NODES`: Caps `roxmltree` DOM parsing to `8,000,000` nodes `[crates/formats/src/sbs/constant.rs:1]()`.
- `MAX_GRAPHS`: Restricts package graph structures to `4,096` graphs `[crates/formats/src/sbs/constant.rs:3]()`.
- `MAX_NODES`: Caps individual graph nodes at `100,000` `[crates/formats/src/sbs/constant.rs:5]()`.
- `MAX_WIRES`: Limits connections across all graphs to `1,000,000` `[crates/formats/src/sbs/constant.rs:16-17]()`.
- `MAX_WARNINGS`: Caps warning reports at `600` unique messages before aggregation `[crates/formats/src/sbs/constant.rs:11]()`.

Sources: `[crates/formats/src/sbs/constant.rs:1-21]()`

---

## Parsing Architecture and Data Flow

The entry point for parsing `.sbs` payloads is `read_sbs`, which validates byte limits, sniffs headers, parses UTF-8 strings, and initializes `roxmltree::Document` `[crates/formats/src/sbs/read.rs:14-25]()`. The parsing process invokes `SbsReader` to iterate through package elements, resolving dependency declarations, folder hierarchies, resources, and graph nodes.

```mermaid
graph TD
    A["read_sbs(bytes, name, linked)"] --> B["roxmltree::Document::parse_with_options"]
    B --> C["Verify root <package> element"]
    C --> D["SbsReader::collect_items()"]
    D --> E["read_resource() (Bitmaps/SVGs)"]
    D --> F["Graph Element Extraction"]
    F --> G["SbsReader::read_graph()"]
    G --> H["report_placeholders()"]
    H --> I["SbsRead { pkg, warnings }"]
```
*Figure 5.1.1: SBS Parsing Data Flow across parsing functions.*

Sources: `[crates/formats/src/sbs/read.rs:14-80](), [crates/formats/src/sbs/sbs_reader.rs:34-138]()`

---

## Embedded Resources and External References

Resources such as bitmaps and SVG files can be stored directly within SBS files via Base64-encoded strings (`<binembedded>`) or linked via external paths (`<externalcopy>` or `filepath`) `[crates/formats/src/sbs/sbs_reader.rs:81-100]()`.

```mermaid
graph TD
    J["SbsReader::read_resource()"] --> K{"Has <binembedded>?"}
    K -- "Yes" --> L["decode_embedded()"]
    K -- "No" --> M["Check <externalcopy> / filepath"]
    M --> N["Invoke linked() closure"]
    L --> O["Resource::new() -> Package.resources"]
    N -- "Found" --> O
    N -- "Not Found" --> P["Add warning & create empty placeholder resource"]
```
*Figure 5.1.2: Resource resolution strategy in `SbsReader`.*

Sources: `[crates/formats/src/sbs/sbs_reader.rs:81-138]()`

---

## Library Layout and Alias Resolution (`sbs://`)

MaterialCraft supports reading library layouts from special SBS files (such as `functions.sbs`) using `read_layout`. This inspects commentary frames (`GUIObjects`) and bounds to automatically categorize nodes for the application UI without executing a full graph cook `[crates/formats/src/sbs/library_layout.rs:1-21]()`.

Library paths are referenced via the `sbs://` URI scheme `[crates/formats/src/sbs/library.rs:4-15]`:
- `relative_path(uri)`: Strips `sbs://` prefixes and guards against path traversal attacks (`..`, absolute paths, null bytes, or unsupported characters) `[crates/formats/src/sbs/library.rs:4-15]()`.
- `resolve(owner, reference)`: Computes relative package dependencies securely within the library root `[crates/formats/src/sbs/library.rs:18-47]()`.

```mermaid
graph TD
    Q["library::read(uri)"] --> R["relative_path(uri)"]
    R --> S{"Target Environment"}
    S -- "Native (Disk)" --> T["Check MATERIALCRAFT_SBS_DIR or assets/sbs"]
    T --> U["Canonicalize & Validate Bounds"]
    U --> V["std::fs::read()"]
    S -- "WASM / Fallback" --> W["Match BUNDLED / include_bytes!()"]
```
*Figure 5.1.3: Library asset resolution flow.*

Sources: `[crates/formats/src/sbs/library.rs:4-88](), [crates/formats/src/sbs/library_layout.rs:1-96]()`

---

## Warnings Management

The `Warnings` subsystem collects non-fatal parsing and serialization diagnostics, deduplicating recurring messages and maintaining item counts `[crates/formats/src/sbs/warnings.rs:4-37]()`. Once `MAX_WARNINGS` is exceeded, subsequent unique messages are dropped while retaining an overflow counter `[crates/formats/src/sbs/warnings.rs:19-22]()`.

```rust
// Example warning collection usage pattern
let mut warnings = Warnings::default();
warnings.add("missing node definition `custom_filter`");
let finalized: Vec<String> = warnings.finish();
```
*Sources: `[crates/formats/src/sbs/warnings.rs:4-37]()`*

---

## Sources

- `[docs/file-format-parity.md:1-36]()`
- `[crates/formats/src/sbs/constant.rs:1-21]()`
- `[crates/formats/src/sbs/read.rs:14-103]()`
- `[crates/formats/src/sbs/sbs_reader.rs:34-138]()`
- `[crates/formats/src/sbs/library.rs:4-88]()`
- `[crates/formats/src/sbs/library_layout.rs:1-96]()`
- `[crates/formats/src/sbs/warnings.rs:4-37]()`

---

# Page: Projects, Archives and Portable Materials

# Projects, Archives and Portable Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/graph.rs](crates/core/src/graph.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/engine/src/linked_files.rs](crates/engine/src/linked_files.rs)
- [crates/engine/src/linked_resource.rs](crates/engine/src/linked_resource.rs)
- [crates/engine/src/material_cmds.rs](crates/engine/src/material_cmds.rs)
- [crates/engine/src/node_cmds.rs](crates/engine/src/node_cmds.rs)
- [crates/engine/src/package_file_commands.rs](crates/engine/src/package_file_commands.rs)
- [crates/engine/tests/package_resources.rs](crates/engine/tests/package_resources.rs)
- [crates/eval/src/lib.rs](crates/eval/src/lib.rs)
- [crates/formats/src/project.rs](crates/formats/src/project.rs)
- [crates/formats/src/project/project_files.rs](crates/formats/src/project/project_files.rs)
- [crates/formats/src/sbs/embedded.rs](crates/formats/src/sbs/embedded.rs)
- [crates/formats/tests/project_packages.rs](crates/formats/tests/project_packages.rs)

</details>



## Purpose and Scope
This page documents the implementation of MaterialCraft's project file handling, `.mcraft` archive packaging, resource linking, and `.mcmat` portable material exports. It outlines how projects are serialized into zipped or raw SBS-based structures, how assets and package dependencies are securely resolved, and how materials are exported for use in external engines like TextureCraft.

Sources: [crates/formats/src/project.rs:1-42](), [crates/engine/src/material_cmds.rs:57-116](), [crates/formats/src/project/project_files.rs:11-12.32]()

---

## 1. Project Archives (`.mcraft`) and Project Files
MaterialCraft handles projects either as standalone SBS XML files with sidecar asset folders or self-contained `.mcraft` archives. An `.mcraft` file is a standard ZIP archive containing a root `package.sbs` file alongside an asset directory structure [crates/formats/src/project.rs:14-15, crates/formats/tests/project_packages.rs:35-56].

### Archive Layout and Validation
When reading an archive via `project::read`, strict validation guards against zip-slip vulnerabilities, memory exhaustion, and malformed structures [crates/formats/src/project.rs:84-123]:
- **Entry Count & Size Caps:** Limited to a maximum of `100,000` entries, with individual members capped at `256 MiB` and a total uncompressed size limit of `1 GiB` [crates/formats/src/project.rs:16-22].
- **Path Traversal Protection:** Absolute paths, drive letters, null bytes, and parent directory traversal (`..`) are disallowed via `resolve()` [crates/formats/src/project.rs:63-82].
- **Root Validation:** Exactly one `.sbs` entry must exist at the root of the archive [crates/formats/src/project.rs:120-123].

```mermaid
graph TD
    A["RawBytes"] --> B["is_archive()"]
    B -->|ZipArchive::new| C["Validate Entry Count & Size"]
    C -->|Sanitize Paths| D["Extract Root package.sbs"]
    D --> E["Resolve Package Dependencies"]
    E --> F["Reconstruct Package Graph"]

    sub5["Sources"]
    sub5 -.->|"[crates/formats/src/project.rs:28-160]()"| A
```
Sources: [crates/formats/src/project.rs:28-160]()

---

## 2. Resource Linking and Asset Management
Packages reference external resources (such as bitmaps, SVGs, and meshes) via path identifiers. During serialization, `ProjectFiles::build` processes and collects all package dependencies and binary assets [crates/formats/src/project/project_files.rs:18-64].

### Content-Addressed Asset Storage
Resources are stored using content hashes to prevent naming collisions or overwriting modified sibling assets [crates/formats/src/project/project_files.rs:93-94]:
- Asset files are placed into `resources/{stem}-{hash:016x}.{extension}` [crates/formats/src/project/project_files.rs:94].
- Binary asset payloads (`ResourceBytes`) are stripped from the inline SBS XML and written into the target folder structure [crates/formats/src/project/project_files.rs:104-108].
- Linked resource loaders enforce the `MAX_LINKED_RESOURCE` limit (`256 MiB`) to prevent denial-of-service through overly large sidecar files [crates/engine/src/linked_resource.rs:3-4].

```mermaid
graph TD
    A["Package Struct"] --> B["ProjectFiles::build()"]
    B --> C["Extract References & Dependencies"]
    C --> D["Hash Resource Bytes"]
    D --> E["Generate Safe Path: resources/stem-hash.ext"]
    E --> F["ZipWriter / Directory Export"]

    sub6["Sources"]
    sub6 -.->|"[crates/formats/src/project/project_files.rs:18-126]()"| A
```
Sources: [crates/formats/src/project/project_files.rs:18-126](), [crates/engine/src/linked_resource.rs:3-47]()

---

## 3. Portable Materials (`.mcmat`)
To exchange fully evaluated or parameter-driven materials with external engines like TextureCraft, MaterialCraft exports `.mcmat` files via `material_bytes` [crates/engine/src/material_cmds.rs:57-116].

### Export Data Flow
1. **Resolution & Cooking:** The target graph is cloned, resized if an override is provided, and cooked using `materialcraft_eval::cook` [crates/engine/src/material_cmds.rs:58-71].
2. **Channel Extraction:** Rendered outputs matching `ComponentUsage` identifiers (e.g., base color, roughness, normal) are encoded into PNG textures (8-bit sRGB or 16-bit linear) [crates/engine/src/material_cmds.rs:75-85].
3. **Manifest Construction:** A JSON manifest (`Manifest`) is generated containing metadata, map paths, exposed parameters with default values, image input bindings, and presets [crates/engine/src/material_cmds.rs:96-112].
4. **Archiving:** The final `.mcmat` package bundles the manifest, generated textures, and the source SBS document [crates/engine/src/material_cmds.rs:114-115].

```mermaid
graph TD
    A["Session & Graph Index"] --> B["material_bytes()"]
    B --> C["materialcraft_eval::cook()"]
    C --> D["Extract ComponentUsage Maps"]
    D --> E["Encode Textures PNG"]
    E --> F["Build Manifest & Presets"]
    F --> G["Write .mcmat Archive"]

    sub7["Sources"]
    sub7 -.->|"[crates/engine/src/material_cmds.rs:58-116]()"| A
```
Sources: [crates/engine/src/material_cmds.rs:58-116]()

---

## Summary of File Formats

| Format | Extension | Purpose | Key Constraints |
| :--- | :--- | :--- | :--- |
| **MaterialCraft Archive** | `.mcraft` | Self-contained project container | ZIP format, single root `.sbs`, `1 GiB` total size limit [crates/formats/src/project.rs:14-22, 120-123] |
| **Substance XML** | `.sbs` | Native node graph document schema | Parsed via clean-room XML reader/writer [crates/formats/src/project.rs:1-6] |
| **Portable Material** | `.mcmat` | Rendered material interchange package | Contains map files, source SBS, and exposed input manifest [crates/engine/src/material_cmds.rs:57-116] |

Sources: [crates/formats/src/project.rs:14-22](), [crates/engine/src/material_cmds.rs:57-116]()

---

# Page: Bitmaps, Vectors and Meshes

# Bitmaps, Vectors and Meshes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [crates/core/src/package.rs](crates/core/src/package.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/formats/Cargo.toml](crates/formats/Cargo.toml)
- [crates/formats/src/dds_image.rs](crates/formats/src/dds_image.rs)
- [crates/formats/src/image.rs](crates/formats/src/image.rs)
- [crates/formats/src/lib.rs](crates/formats/src/lib.rs)
- [crates/formats/src/mesh.rs](crates/formats/src/mesh.rs)
- [crates/geom/src/mesh.rs](crates/geom/src/mesh.rs)
- [crates/nodes/src/atomic/text.rs](crates/nodes/src/atomic/text.rs)
- [docs/testing-ci.md](docs/testing-ci.md)

</details>



### Purpose and Scope
This page details the implementation of asset codecs and geometric ingestion pipelines within the MaterialCraft ecosystem. Specifically, it covers the decoding and encoding of bitmap formats (including DirectDraw Surface files via the `dds` crate), SVG vector graphic imports, 3D mesh loading from OBJ and glTF/GLB files, security bounds and validation, and programmatic generation of surface attributes such as box UVs, smooth normals, and MikkTSpace tangents. These responsibilities are primarily split across `materialcraft-formats` (`crates/formats/`) and `materialcraft-geom` (`crates/geom/`).

Sources: `crates/formats/src/lib.rs:1-54`, `crates/formats/src/mesh.rs:1-140`, `crates/geom/src/mesh.rs:1-48`

---

## Bitmap and DDS Codecs

Bitmap assets are ingested via `materialcraft-formats` and transformed into internal float-based `Image` structures (`materialcraft_image::Image`). The `decode` function handles file type detection, parsing limits, and color space transformations.

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        A["ImageBytesInput"] --> B["crates/formats/src/image.rs:decode"]
        B --> C{"CheckFormat"}
        C -- "DDS Header" --> D["crates/formats/src/dds_image.rs:decode"]
        C -- "SVG Tag" --> E["crates/formats/src/svg.rs:decode"]
        C -- "Standard Bitmap" --> F["image::ImageReader"]
        D --> G["ImageStructOutput"]
        E --> G
        F --> G
    end
```
*Diagram 1: Bitmap Decoding Dispatch Pipeline*

Sources: `crates/formats/src/image.rs:7-56`, `crates/formats/src/dds_image.rs:4-24`

### Decoding Policies and Color Space Conversion
When decoding standard bitmaps (PNG, JPEG, TIFF, WebP, etc.), `decode` enforces strict size limits up to `MAX_SIDE` pixels and applies safe memory limits [crates/formats/src/image.rs:16-36](). 
* **Grayscale images** (`image::ColorType::L8`, `L16`, etc.) are converted into single-channel `Kind::Gray` float buffers normalized to `0.0..=1.0` [crates/formats/src/image.rs:39-45]().
* **Color images** are converted to `Rgba32F`. If `linear` is set to `false`, 8-bit sRGB color channels are converted to linear color space using `srgb_to_linear` [crates/formats/src/image.rs:47-55]().
* **DirectDraw Surface (DDS)** files starting with `DDS ` are routed to `crates/formats/src/dds_image.rs`, which decodes surfaces into `RGBA_F32` views using the `dds` crate, automatically linearizing non-float precision buffers when required [crates/formats/src/dds_image.rs:4-24]().

Sources: `crates/formats/src/image.rs:7-56`, `crates/formats/src/dds_image.rs:4-24`

---

## Vector Import

Vector graphics (restricted to Scalable Vector Graphics) are declared via extension constants and decoded directly to rasterized images or internal vector representations.

* Supported vector file extensions are defined in `VECTOR_EXTENSIONS` (`["svg"]`) [crates/formats/src/lib.rs:30-31]().
* When the image decoder encounters input containing `<svg`, it delegates execution to the SVG decoder backend powered by `resvg` [crates/formats/src/image.rs:12-14]().

Sources: `crates/formats/src/lib.rs:1-54`, `crates/formats/src/image.rs:7-15`, `crates/formats/src/svg.rs:1-1`

---

## Mesh Loading, Bounds, and Limits

Mesh ingestion supports Wavefront OBJ and glTF/GLB files via `load_mesh` [crates/formats/src/mesh.rs:10-122](). To prevent denial-of-service vectors or memory exhaustion from maliciously crafted files, incoming files undergo rigorous pre-allocation bounds checking.

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        H["RawMeshBytes"] --> I["crates/formats/src/mesh.rs:load_mesh"]
        I --> J{"ExtensionMatch"}
        J -- ".obj" --> K["crates/formats/src/mesh.rs:check_obj_vertex_bound"]
        J -- ".gltf/.glb" --> L["gltf::import"]
        K --> M["toby::load_obj_buf"]
        M --> N["crates/formats/src/mesh.rs:finish"]
        L --> N
        N --> O["materialcraft_geom::Mesh"]
    end
```
*Diagram 2: Mesh Loading and Security Validation Flow*

Sources: `crates/formats/src/mesh.rs:10-150`

### Security Bounds and OBJ Pre-Parsing
* **Triangle and Vertex Caps**: Meshes are hard-capped at `MAX_TRIANGLES` (4,000,000 in formats, up to 20,000,000 in geom) and `MAX_VERTICES` [crates/formats/src/mesh.rs:13-17](), [crates/geom/src/mesh.rs:45-46]().
* **OBJ Vertex Bound Verification**: `check_obj_vertex_bound` scans raw byte lines using `split_whitespace` before allocating parser structures. It tracks counts for `v`, `vt`, `vn`, and face corners (`f`, `l`) to reject oversized assets prior to heap allocation [crates/formats/src/mesh.rs:31-73]().
* **Finite Attribute Check**: `finish` rejects any mesh containing non-finite (NaN or infinite) positions, normals, or UV coordinates [crates/formats/src/mesh.rs:100-113]().

Sources: `crates/formats/src/mesh.rs:10-140`, `crates/geom/src/mesh.rs:45-48`

---

## Geometry Processing, UVs, and Tangents

Once raw geometric data is loaded, `load_mesh` and `Mesh` methods normalize and complete the geometry for the rendering and ray-tracing pipelines [crates/formats/src/mesh.rs:116-140]().

### Attribute Verification and UV Generation
* **Validation**: `Mesh::validate` checks that position, normal, UV, and tangent attribute arrays maintain equal lengths, that indices are valid multiples of 3, and that all indices fall within vertex bounds [crates/geom/src/mesh.rs:88-121]().
* **Automatic UV Fallback**: If a mesh lacks usable UVs (e.g., empty UV vector or duplicate constant coordinates), `box_uvs` generates box-projected texture coordinates so materials tile correctly across the surface [crates/formats/src/mesh.rs:129-132]().
* **Normalization**: Meshes are uniformly scaled and translated via `normalize_to(1.0)` to fit a unit sphere centered at the origin [crates/formats/src/mesh.rs:133]().

### Normal and Tangent Computation
* **Normals**: Area-weighted smooth vertex normals are computed over the index buffer via `compute_normals` if missing [crates/geom/src/mesh.rs:123-137]().
* **Tangents**: Tangents are generated using the `mikktspace` crate (`compute_tangents`). If MikkTSpace generation fails or triangles are degenerate, it falls back to `simple_tangents`. Resulting tangents are orthonormalized against the vertex normals [crates/geom/src/mesh.rs:139-160]().

Sources: `crates/formats/src/mesh.rs:116-140`, `crates/geom/src/mesh.rs:88-165`

---

# Page: Rendering and Previews

# Rendering and Previews

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/view_cmds.rs](crates/engine/src/view_cmds.rs)
- [crates/engine/src/wire_cmds.rs](crates/engine/src/wire_cmds.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/preview.rs](crates/render/src/preview.rs)
- [crates/ui-egui/src/view3d.rs](crates/ui-egui/src/view3d.rs)
- [docs/wires-and-alpha.md](docs/wires-and-alpha.md)

</details>



The rendering and preview subsystem of MaterialCraft provides interactive visual feedback for materials through both a CPU ray tracing renderer and dedicated 2D/3D viewports. Because the primary renderer (`crates/render`) is implemented entirely on the CPU without requiring GPU graphics APIs, the desktop application, command-line interface, MCP server, and web assembly builds all render identical pixels [crates/render/src/lib.rs:3-5]().

For detailed technical specifications, consult the child pages:
- [CPU Ray Tracing Renderer](#6.1)
- [3D Viewport](#6.2)
- [2D Viewport](#6.3)

---

## 6.1. CPU Ray Tracing Renderer

The CPU ray tracing pipeline (`crates/render`) transforms compiled material maps into shaded imagery using a built-in mesh scene, a Content-Addressed BVH acceleration structure, and image-based lighting (IBL) [crates/render/src/preview.rs:1-5](). It computes GGX microfacet specular and Lambertian diffuse shading under an environment map, applies exposure adjustments, and performs ACES tone mapping [crates/render/src/preview.rs:1-5](). Additionally, height maps can displace actual mesh geometry using configurable tessellation and relief depth settings via `Scene::with_relief` [crates/render/src/preview.rs:140-149]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    MapStruct["Maps struct<br/>crates/render/src/preview.rs:20-29"] --> SceneBuild["Scene::with_relief<br/>crates/render/src/preview.rs:140-149"]
    SceneBuild --> BvhStructure["Bvh struct<br/>crates/render/src/preview.rs:58-64"]
    BvhStructure --> RayTracer["preview::render / render_cancellable<br/>crates/render/src/lib.rs:17"]
    RayTracer --> Tonemap["ACES Tonemapping & IBL<br/>crates/render/src/preview.rs:1-5"]
```

For complete implementation details on BVH traversal, shader evaluations, relief displacement, and cancellation tokens, see [CPU Ray Tracing Renderer](#6.1).

**Sources:** `crates/render/src/lib.rs:1-18`, `crates/render/src/preview.rs:1-150`

---

## 6.2. 3D Viewport

The 3D viewport (`crates/ui-egui/src/view3d.rs`) manages the interactive presentation of materials mapped onto built-in or custom 3D geometries (such as rounded cubes, spheres, and cylinders) [crates/ui-egui/src/view3d.rs:1-12, crates/engine/src/view_cmds.rs:11-19]. It employs dynamic resolution scaling during camera movement (rendering at reduced pixel counts and ray counts via `MOVE_LEVELS`) and automatically settles into full supersampled quality on a background worker thread once camera interaction pauses [crates/ui-egui/src/view3d.rs:1-10, 31-36]. 

State management and parameter modifications are driven by session commands such as `view.3d` and `view.3d.loadMesh`, handling properties like camera yaw, pitch, distance, environment maps, normal map Y-axis flipping, and transparency alpha blending [crates/engine/src/view_cmds.rs:27-36, docs/wires-and-alpha.md:87-116].

```mermaid
graph TD
    subcode["Code Entity Space"]
    CmdView3d["view.3d command<br/>crates/engine/src/view_cmds.rs:27-35"] --> SessionState["Session.view3d<br/>crates/engine/src/view_cmds.rs:89-166"]
    SessionState --> ViewState["View3dState struct<br/>crates/ui-egui/src/view3d.rs:56-83"]
    ViewState --> BackgroundJob["Job & ReliefJob threads<br/>crates/ui-egui/src/view3d.rs:101-116"]
    BackgroundJob --> TextureUpdate["TextureHandle<br/>crates/ui-egui/src/view3d.rs:64"]
```

For further details regarding UI state tracking, camera preference clamping, asynchronous relief building, and transparency rendering, see [3D Viewport](#6.2).

**Sources:** `crates/ui-egui/src/view3d.rs:1-126`, `crates/engine/src/view_cmds.rs:24-174`, `docs/wires-and-alpha.md:87-120`

---

## 6.3. 2D Viewport

The 2D viewport (`crates/ui-egui/src/view2d.rs`) provides texture inspection, channel isolation (RGBA, R, G, B, A), histogram generation, and tiling validation checks for individual node outputs [crates/engine/src/view_cmds.rs:26, 63-87]. Controlled via the `view.2d` command, it caches textures for efficient rendering and supports direct image export functionalities [crates/engine/src/view_cmds.rs:26].

For details on texture caching strategies, channel mask extraction, and auxiliary inspection tools, see [2D Viewport](#6.3).

**Sources:** `crates/engine/src/view_cmds.rs:24-87`

---

# Page: CPU Ray Tracing Renderer

# CPU Ray Tracing Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/hdr/LICENSE.txt](assets/hdr/LICENSE.txt)
- [assets/hdr/brown_photostudio_02_1k.exr](assets/hdr/brown_photostudio_02_1k.exr)
- [assets/hdr/metro_noord_1k.exr](assets/hdr/metro_noord_1k.exr)
- [assets/hdr/monochrome_studio_02_1k.exr](assets/hdr/monochrome_studio_02_1k.exr)
- [assets/hdr/spiaggia_di_mondello_1k.exr](assets/hdr/spiaggia_di_mondello_1k.exr)
- [crates/automation/src/budgets.rs](crates/automation/src/budgets.rs)
- [crates/engine/src/samples.rs](crates/engine/src/samples.rs)
- [crates/engine/src/view_cmds.rs](crates/engine/src/view_cmds.rs)
- [crates/engine/src/wire_cmds.rs](crates/engine/src/wire_cmds.rs)
- [crates/render/src/ibl.rs](crates/render/src/ibl.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/preview.rs](crates/render/src/preview.rs)
- [crates/ui-egui/src/view3d.rs](crates/ui-egui/src/view3d.rs)
- [docs/wires-and-alpha.md](docs/wires-and-alpha.md)

</details>



This page documents the implementation of the CPU-based ray tracing renderer located in `crates/render`, which translates material maps and 3D geometries into shaded preview images without requiring a GPU [crates/render/src/lib.rs:1-17]().

---

## 1. Architecture and Renderer Overview

The rendering subsystem operates independently of graphics APIs, enabling headless rendering, desktop execution via `ui-egui`, CLI exports, and web assembly builds through a unified CPU ray tracing pipeline [crates/render/src/lib.rs:1-5](). 

The module layout consists of:
- `preview.rs`: Core ray generation, intersection queries against BVH, material evaluation, and shading [crates/render/src/preview.rs:1-5]().
- `ibl.rs`: Image-based lighting via spherical harmonics (SH) and prefiltered environment maps [crates/render/src/preview.rs:16-16]().
- `displacement.rs` / `relief.rs`: Real geometric displacement and height mapping utilities [crates/render/src/lib.rs:12-15]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MaterialMaps"] --> B["ReliefDisplacement"]
        B --> C["SceneBVHIntersection"]
        C --> D["GGXShadingAndIBL"]
        D --> E["ACESTonemapping"]
    end
    subgraph "CodeEntitySpace"
        F["Maps::from_usages"] --> G["Scene::displaced"]
        G --> H["Bvh::new"]
        H --> I["preview::render_cancellable"]
        I --> J["linear_to_srgb"]
    end
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
*Figure 1: Conceptual rendering pipeline mapped to underlying code entities.*

Sources: `[crates/render/src/lib.rs:1-17](), [crates/render/src/preview.rs:1-55]()`

---

## 2. Scene Construction and Bounding Volume Hierarchy

Scenes encapsulate a triangle mesh, its acceleration structure, bounding radius, and geometric center [crates/render/src/preview.rs:57-64]().

The `Scene` struct is initialized via `Scene::new`, which validates and computes missing normals and tangents before building a bounding volume hierarchy (`Bvh`) [crates/render/src/preview.rs:67-79]().

```rust
pub struct Scene {
    pub mesh: Arc<Mesh>,
    pub bvh: Arc<Bvh>,
    pub radius: f32,
    pub center: Vec3,
}
```
*Code reference:* `[crates/render/src/preview.rs:57-64]()`

Built-in geometric primitives (such as cubes, cylinders, planes, spheres, and material balls) are generated through `Scene::builtin` [crates/render/src/preview.rs:82-84]().

Sources: `[crates/render/src/preview.rs:57-84]()`

---

## 3. Relief Displacement and Mesh Subdivision

Real geometric displacement is computed when a height map and depth scale are supplied [crates/render/src/preview.rs:140-150](). 

The method `Scene::displaced` performs the following steps:
1. **Subdivision**: Iteratively subdivides the base mesh until the triangle count approaches `max_triangles` [crates/render/src/preview.rs:88-94]().
2. **Height Filtering**: Resamples the height map (clamped to a maximum resolution of 512x512) to prevent sub-pixel high-frequency details from disrupting the silhouette [crates/render/src/preview.rs:96-98]().
3. **Vertex Offsetting**: Samples gray values at UV coordinates, offsetting vertices along their interpolated normals according to depth and level parameters [crates/render/src/preview.rs:102-136]().
4. **Relief Shading**: If no normal map is bound (`shade_relief` enabled), face normals are recomputed on the displaced geometry to represent the relief accurately [crates/render/src/preview.rs:114-131]().

```rust
pub fn with_relief(&self, maps: &Maps, relief: Relief, tiling: f32, max_triangles: usize) -> Option<Scene>
```
*Code reference:* `[crates/render/src/preview.rs:140-150]()`

Sources: `[crates/render/src/preview.rs:85-150]()`

---

## 4. Shading Model: GGX/Lambert, IBL, and Material Maps

The renderer evaluates material properties using input channels gathered via `Maps::from_usages` [crates/render/src/preview.rs:33-55]().

Supported material channels mapped in `Maps` include:
- `base_color`
- `normal` (supporting both OpenGL and DirectX conventions)
- `roughness`
- `metallic`
- `height`
- `ao` (Ambient Occlusion)
- `emissive`
- `opacity` (used for alpha-tested or layered transparency composites) [crates/render/src/preview.rs:19-29]()

Lighting calculation combines microfacet GGX specular distribution with Lambertian diffuse shading under image-based lighting (IBL) environments (spherical harmonic diffuse irradiance and prefiltered specular environment maps) [crates/render/src/preview.rs:1-5]() [crates/render/src/preview.rs:16-16]().

Sources: `[crates/render/src/preview.rs:1-55]()`

---

## 5. Tone Mapping, Exposure, and Cancellable Rendering

Once color accumulation finishes per pixel, exposure adjustments and ACES tone mapping are applied to convert linear HDR values into display-ready sRGB colors [crates/render/src/preview.rs:1-5]() [crates/render/src/preview.rs:13-13]().

The renderer exposes `render_cancellable`, allowing long-running multi-sample passes or high-resolution background jobs to terminate immediately when input parameters change or views close [crates/render/src/lib.rs:17-17]().

Sources: `[crates/render/src/lib.rs:1-17](), [crates/render/src/preview.rs:1-5]()`

---

## 6. Viewport Integration and Asynchronous Jobs

The 3D user interface (`View3dState`) drives the renderer asynchronously to maintain responsiveness during camera movement [crates/ui-egui/src/view3d.rs:56-83]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        A["View3dState"] -->|Spawns worker| B["Job"]
        B -->|Checks cancellation| C["AtomicBool"]
        A -->|Builds relief mesh| D["ReliefJob"]
        D -->|Invokes| E["Scene::with_relief"]
    end
    subgraph "NaturalLanguageSpace"
        F["InteractiveOrbitAndPan"] -->|Triggers settle timeout| G["FullQualityBackgroundRender"]
    end
    F -.-> A
    G -.-> B
```
*Figure 2: Interaction between UI state management, background render jobs, and geometry relief generation.*

During camera motion, lower-resolution preview levels (`MOVE_LEVELS`) are rendered within strict millisecond frame budgets (`MOVE_BUDGET_MS`) [crates/ui-egui/src/view3d.rs:31-51](). Once the view rests for longer than `SETTLE` (0.15 seconds), a worker thread dispatches a full-quality frame job (`Job`) [crates/ui-egui/src/view3d.rs:6-8](). Dropping a `Job` automatically signals its cancellation flag (`AtomicBool`) [crates/ui-egui/src/view3d.rs:100-113]().

Sources: `[crates/ui-egui/src/view3d.rs:1-113]()`

---

# Page: 3D Viewport

# 3D Viewport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/tests/view_settings.rs](crates/automation/tests/view_settings.rs)
- [crates/engine/src/view_cmds.rs](crates/engine/src/view_cmds.rs)
- [crates/engine/src/wire_cmds.rs](crates/engine/src/wire_cmds.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/preview.rs](crates/render/src/preview.rs)
- [crates/ui-egui/src/view3d.rs](crates/ui-egui/src/view3d.rs)
- [docs/wires-and-alpha.md](docs/wires-and-alpha.md)

</details>



## Purpose and Scope

The 3D Viewport component provides an interactive 3D preview of procedural materials mapped onto geometric primitives or custom meshes. Implemented across `crates/ui-egui/src/view3d.rs` and `crates/render/src/preview.rs`, the viewport operates entirely on CPU-based path tracing and GGX microfacet shading (`crates/render/src/preview.rs`), allowing identical visual output across desktop apps, CLI tools, MCP servers, and WASM web builds without hardware GPU dependencies. This page covers UI state management, asynchronous rendering jobs, camera preferences, view commands, mesh loading, displacement/relief mapping, and alpha transparency rendering.

Sources:
- `crates/ui-egui/src/view3d.rs` [crates/ui-egui/src/view3d.rs:1-12]()
- `crates/render/src/preview.rs` [crates/render/src/preview.rs:1-5]()

---

## Viewport UI State and Asynchronous Job Management

The egui integration manages interactive preview updates through `View3dState` (`crates/ui-egui/src/view3d.rs`). To ensure the user interface remains responsive during navigation (orbiting, panning, zooming), rendering is split into low-resolution, low-ray-count interactive moving frames and high-quality settled frames.

### Adaptive Resolution & Budgets

When the camera or viewport size changes, the renderer scales down resolution and ray counts based on performance budgets defined in `crates/ui-egui/src/view3d.rs`:
- **`SETTLE`**: A 150ms rest duration (`0.15` seconds) after which a full-quality frame is triggered (`crates/ui-egui/src/view3d.rs:28-29`).
- **`MOVE_LEVELS`**: Four progression levels combining scale factors and rays per pixel `[(0.5, 1), (0.5, 2), (0.75, 2), (1.0, 2)]` (`crates/ui-egui/src/view3d.rs:33`).
- **`MOVE_BUDGET_MS`**: A 32.0 millisecond frame budget (`crates/ui-egui/src/view3d.rs:35`). If rendering exceeds this threshold, `next_move_level` steps down the resolution tier.

### Asynchronous Worker Jobs

Full-quality frames and relief generation execute on background worker threads via `Job` and `ReliefJob` structs (`crates/ui-egui/src/view3d.rs:56-83`, `crates/ui-egui/src/view3d.rs:100-113`). Dropping an active `Job` sets an `AtomicBool` cancellation flag, signaling the worker thread to abort redundant computations when the user moves the camera again.

```mermaid
graph TD
    UI["MaterialCraftApp"] -->|Changes Camera/Size| State["View3dState"]
    State -->|Settle Timer Expired| CheckJob{"Job Active?"}
    CheckJob -->|Yes| DropJob["Drop Active Job"]:::code
    DropJob -->|Triggers Drop| Cancel["AtomicBool cancel.store(true)"]:::code
    CheckJob -->|No / Dropped| Spawn["Spawn Worker Thread (Job)"]:::code
    Spawn -->|Sends Frame| Recv["Receiver<Option<Frame>>"]:::code
    Recv -->|Updates Texture| Tex["TextureHandle"]:::code

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
```
Sources:
- `crates/ui-egui/src/view3d.rs` [crates/ui-egui/src/view3d.rs:28-113]()

---

## Scene Architecture and Mesh Displacement

The rendering backend (`materialcraft-render`) represents geometry through the `Scene` and `Maps` structures (`crates/render/src/preview.rs:19-64`). 

### Maps and Material Channels

`Maps` aggregates optional texture planes corresponding to PBR material channels (`crates/render/src/preview.rs:19-29`):
- `base_color`
- `normal`
- `roughness`
- `metallic`
- `height`
- `ao`
- `emissive`
- `opacity`

These maps are populated via `Maps::from_usages`, mapping semantic string identifiers (e.g., `baseColor`, `normal`) to image planes (`crates/render/src/preview.rs:33-54`).

### Relief Displacement

Height outputs modify physical mesh geometry through `Scene::with_relief` and `Scene::displaced` (`crates/render/src/preview.rs:86-150`):
- **Subdivision**: Meshes are recursively subdivided until their triangle count approaches `VIEW_TRIANGLES` (`500_000`) or web constraints (`120_000`) (`crates/ui-egui/src/view3d.rs:54`, `crates/render/src/preview.rs:92-94`).
- **Normal Recalculation**: When no normal map is bound (`maps.normal.is_none()`), `shade_relief` evaluates surface face gradients directly from the displaced geometry to shadow fine features (`crates/render/src/preview.rs:114-131`).

```mermaid
graph TD
    SceneStruct["Scene::with_relief"]:::code -->|Checks Height Map| HasHeight{Height Map Exists?}
    HasHeight -->|No| ReturnNone["Return None (Base Mesh)"]:::code
    HasHeight -->|Yes| Subdivide["Mesh::subdivided"]:::code
    Subdivide -->|Sample Height & Tiling| Offset["Compute Vertex Normal Offsets"]:::code
    Offset -->|Apply Displacement| DisplacedMesh["Scene::new(mesh)"]:::code

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
```
Sources:
- `crates/render/src/preview.rs` [crates/render/src/preview.rs:19-150]()
- `crates/ui-egui/src/view3d.rs` [crates/ui-egui/src/view3d.rs:52-55]()

---

## View Commands and Configuration

Session state parameters for the 3D viewport are manipulated through command dispatches defined in `crates/engine/src/view_cmds.rs`.

### Built-in Scenes and Environments

- **Scenes**: Cube, Cylinder, Plane, Sphere, Mat ball (`material_ball`), Rounded cube (`rounded_cube`), Torus, and Custom (`custom`) (`crates/engine/src/view_cmds.rs:11-19`).
- **Environments**: Studio, Sunset, Overcast, Night (`crates/engine/src/view_cmds.rs:22`).

### Command Specifications

| Command | Description | Parameter Schema | Handler Function |
|---|---|---|---|
| `view.3d` | Modifies 3D view settings (camera, lighting, rendering flags) | `{scene?, tiling?, yaw?, pitch?, distance?, target?, environment?, envRotation?, exposure?, heightScale?, heightLevel?, normalYFlip?, axis?, grid?, transparency?, alphaView?}` | `view3d` (`crates/engine/src/view_cmds.rs:89`) |
| `view.3d.loadMesh` | Loads an external OBJ, glTF, or GLB mesh into the `custom` scene slot | `{path}` | `load_mesh` (`crates/engine/src/view_cmds.rs:169`) |
| `view.3d.reset` | Resets 3D viewport settings to default values | `{}` | Inline closure (`crates/engine/src/view_cmds.rs:37`) |

State validation occurs upfront in `view3d` to ensure rejected parameters (such as invalid environment IDs or out-of-bounds targets) leave existing scene settings intact (`crates/engine/src/view_cmds.rs:89-166`). This behavior is validated by regression tests (`crates/automation/tests/view_settings.rs:5-16`).

Sources:
- `crates/engine/src/view_cmds.rs` [crates/engine/src/view_cmds.rs:1-174]()
- `crates/automation/tests/view_settings.rs` [crates/automation/tests/view_settings.rs:1-16]()

---

## Alpha, Transparency, and Normal Mapping

### Alpha Source Hierarchy

Alpha and transparency are derived using the following resolution order (`docs/wires-and-alpha.md:102-105`):
1. The texture bound to the **Opacity** material usage (evaluated as grayscale).
2. The alpha channel of the **Base color** texture output.
3. Fully opaque fallback (`1.0`).

### Transparency Compositing

When transparency is enabled (`transparency: true`), camera rays composite up to 8 intersecting transparent layers front-to-back (`color * alpha`), accumulating background environment or solid backdrops (`docs/wires-and-alpha.md:106-112`). Back faces observed through transparent gaps are shaded facing the viewer.

### Normal Mapping Orientation

The viewport supports both OpenGL and DirectX normal map conventions. Toggling **Display ▸ Flip normal map Y (DirectX)** or passing `view.3d {"normalYFlip": true}` inverts the Green (Y) channel during vector decoding (`crates/engine/src/view_cmds.rs:150-152`, `docs/wires-and-alpha.md:89-93`).

Sources:
- `docs/wires-and-alpha.md` [docs/wires-and-alpha.md:87-120]()
- `crates/engine/src/view_cmds.rs` [crates/engine/src/view_cmds.rs:150-152]()

---

## Component Architecture

```mermaid
graph TD
    UIEvt["View3dState (ui-egui)"]:::code -->|Runs Command| CmdReg["view_cmds::view3d (engine)"]:::code
    CmdReg -->|Updates Session| Sess["Session State (engine)"]:::code
    Sess -->|Extracts Maps & Relief| Render["materialcraft-render"]:::code
    Render -->|Executes Raycast| Preview["preview::render"]:::code
    Preview -->|Produces Frame| FrameStruct["Frame (RGBA8)"]:::code
    FrameStruct -->|Texture Upload| TextureHandle["egui::TextureHandle"]:::code

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
```

Sources:
- `crates/ui-egui/src/view3d.rs` [crates/ui-egui/src/view3d.rs:56-84]()
- `crates/engine/src/view_cmds.rs` [crates/engine/src/view_cmds.rs:89-166]()
- `crates/render/src/preview.rs` [crates/render/src/preview.rs:1-55]()

---

# Page: 2D Viewport

# 2D Viewport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/levels_editor.rs](crates/ui-egui/src/levels_editor.rs)
- [crates/ui-egui/src/view2d.rs](crates/ui-egui/src/view2d.rs)
- [crates/ui-egui/tests/snapshot.rs](crates/ui-egui/tests/snapshot.rs)
- [docs/images/materialcraft-levels-editor.png](docs/images/materialcraft-levels-editor.png)
- [docs/levels-editor.md](docs/levels-editor.md)

</details>



## Purpose and Scope

The 2D Viewport subsystem—implemented in `crates/ui-egui/src/view2d.rs`—provides detailed visual inspection of individual node outputs within MaterialCraft [crates/ui-egui/src/view2d.rs:1-3](). It functions as a high-fidelity image viewer featuring pan and zoom controls, channel isolation (RGBA and individual channels), interactive 3×3 tiling verification, real-time pixel-value readouts, color histograms, and image export capabilities.

Sources: `crates/ui-egui/src/view2d.rs:1-3`

---

## State Model and Data Structures

The 2D viewport's internal UI and caching state are managed by the `View2dState` structure [crates/ui-egui/src/view2d.rs:13-20](). This structure resides within the application's UI state and tracks GPU texture handles, raw pixel buffers for screen grabbing, and computed frequency histograms.

```rust
pub struct View2dState {
    tex: Option<(u64, TextureHandle)>,
    /// The last shown image (RGBA8, for `view.screenshot`).
    pub shown: Option<(u32, u32, Vec<u8>)>,
    /// Per-channel histograms of `shown` (R, G, B; one channel for gray), keyed like `tex`.
    histogram: Option<(u64, Vec<[u32; BINS]>)>,
}
```

- `tex`: Stores a cache key alongside the `egui::TextureHandle` to avoid redundant uploads to the GPU.
- `shown`: Retains the uncompressed RGBA8 byte buffer along with dimensions `(u32, u32, Vec<u8>)` used for screenshot exports and pixel reading.
- `histogram`: Caches bin counts partitioned across channels (`BINS = 64`) to render frequency data efficiently.

```mermaid
graph TD
    A[MaterialCraftApp] --> B[View2dState]
    B --> C["Option<(u64, TextureHandle)> tex"]
    B --> D["Option<(u32, u32, Vec<u8>)> shown"]
    B --> E["Option<(u64, Vec<[u32; 64]>)> histogram"]
```
*Figure 1: `View2dState` code entity composition mapping.*

Sources: `crates/ui-egui/src/view2d.rs:13-20`

---

## Texture Caching and Cache Key Derivation

To prevent continuous re-uploading of textures during frame redraws, `view2d.rs` computes a unique content-addressable cache `key` on every evaluation cycle [crates/ui-egui/src/view2d.rs:95-102]().

The key combines:
1. The cooked result node key from `app.session.cooked.nodes`.
2. The context input's maximum supported texture side (`max_texture_side`) rotated into high bits.
3. Image dimensions `img.w` and `img.h`.
4. Current viewport port index and active channel selector hash.

If the derived `key` differs from the cached key stored in `app.view2d.tex`, the engine extracts pixels via `rgba8`, rescales them if they exceed the GPU texture limit, and loads a new texture into the egui context [crates/ui-egui/src/view2d.rs:103-115]().

```mermaid
sequenceDiagram
    participant App as MaterialCraftApp
    participant S2D as View2dState
    participant Ctx as egui::Context

    App->>S2D: check active node output & cook key
    S2D->>S2D: compute hash key (node key, dim, channel, limit)
    alt Key Mismatch / Missing Texture
        S2D->>S2D: rgba8() conversion & limit clamp
        S2D->>Ctx: load_texture("view2d", ColorImage, NEAREST)
        Ctx-->>S2D: TextureHandle
        S2D-->>App: update view2d.tex & view2d.shown
    end
```
*Figure 2: Texture evaluation and cache validation flow inside `show` [crates/ui-egui/src/view2d.rs:95-115]().*

Sources: `crates/ui-egui/src/view2d.rs:95-115`

---

## Channel Isolation and RGBA Processing

The helper function `rgba8` maps underlying `Image` types to standard 8-bit RGBA display buffers while applying isolation filters [crates/ui-egui/src/view2d.rs:40-53]().

```rust
fn rgba8(img: &Image, channel: &str) -> Vec<u8> {
    let base = img.to_rgba8_display();
    let pick = match channel {
        "r" => Some(0),
        "g" => Some(1),
        "b" => Some(2),
        "a" => Some(3),
        _ => None,
    };
    match pick {
        Some(k) if img.kind == Kind::Color => base.chunks(4).flat_map(|p| [p[k], p[k], p[k], 255]).collect(),
        _ => base,
    }
}
```

- When `channel` is set to `"r"`, `"g"`, `"b"`, or `"a"`, color images are mapped such that the isolated channel is replicated across all RGB components with maximum alpha (`255`), converting the view to a grayscale representation of that specific channel.
- When `channel` is `"rgba"`, the unmodified 32-bit `base` buffer is returned.

Sources: `crates/ui-egui/src/view2d.rs:40-53`

---

## Histograms and Tiling Checks

### Histograms
The viewport computes frequency distributions over displayed 8-bit channels using the `histogram` function [crates/ui-egui/src/view2d.rs:25-33](). It divides channel data into 64 bins (`BINS = 64`), incrementing bin counts for every pixel chunk processed. This supports exposure and tonal distribution checks directly in the UI panel.

### Tiling Verification
The 2D view features a 3×3 tiling check toggle (`view2d.tiled`) [crates/ui-egui/src/view2d.rs:68-71]() managed via command dispatch (`app.run("view.2d", json!({"tiled": t}))`). When enabled, the rendering loop scales the fit calculation by a factor of `3.0`, repeating texture sampling across a 3×3 grid to verify seamless procedural texture boundary wrapping [crates/ui-egui/src/view2d.rs:124-125]().

Sources: `crates/ui-egui/src/view2d.rs:22-33`, `crates/ui-egui/src/view2d.rs:68-71`, `crates/ui-egui/src/view2d.rs:124-125`

---

## Image Export

On non-wasm platforms (`#[cfg(not(target_arch = "wasm32"))]`), users can export the current image buffer directly from the viewport toolbar using the `save_image` routine [crates/ui-egui/src/view2d.rs:82-85](). This function pulls the active `shown` buffer from `View2dState` and prompts native file dialogs to serialize the pixel data into standard image formats (PNG/EXR).

Sources: `crates/ui-egui/src/view2d.rs:82-85`

---

# Page: User Interface (ui-egui)

# User Interface (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/graph/input.rs](crates/ui-egui/src/graph/input.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/material_craft_app.rs](crates/ui-egui/src/material_craft_app.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/web_files.rs](crates/ui-egui/src/web_files.rs)
- [crates/ui-egui/src/windows.rs](crates/ui-egui/src/windows.rs)

</details>



## Overview and Purpose

The `crates/ui-egui` crate serves as the primary immediate-mode graphical user interface shell for MaterialCraft, implemented on top of `egui` and `eframe`. It bridges the underlying session state (`materialcraft_engine::Session`) and procedural material authoring model into a full-featured desktop and web application [crates/ui-egui/src/material_craft_app.rs:9-67](). 

The UI architecture manages application state via `MaterialCraftApp` and `UiState`, coordinates background workers, delegates rendering views (2D viewports, 3D viewports, graph canvases, and function/pattern editors), and handles command execution across input channels.

This is a parent page providing a high-level architectural overview. Detailed implementations are documented in the following child pages:
- [App Shell, Menus and Windows](#7.1) — `MaterialCraftApp`, `UiState`, docking, menus, modality, dialogs, toolbar, widgets, theme, updates UI, and unsaved prompts.
- [Graph Canvas Editor](#7.2) — Node canvas rendering, input/drag interaction, node cards, search/add-node menu, context menus, navigation, and frames.
- [Function and Pattern Editors](#7.3) — Function graph editor canvas, library drag, search, geometry/rendering, and FX-Map pattern editor.
- [Explorer, Library and Property Panels](#7.4) — Explorer tree, context menus, clipboard, node/function library browsers, and property panels for nodes, graphs, and inputs.
- [Background Cooking and Platform File IO](#7.5) — Cooker worker threads, cancellation, panic guards, native vs. wasm file dialogs, drag-drop inbox, and zip downloads.
- [Localization and Fonts](#7.6) — i18n modules, language switching tests, font loading, and localization parity documentation.

Sources: [crates/ui-egui/src/lib.rs:1-64](), [crates/ui-egui/src/material_craft_app.rs:9-67]()

---

## UI Architecture and Component Overview

The egui shell is organized into modular subsystems handling state management, command dispatch, canvas interaction, and viewports. The central application struct `MaterialCraftApp` holds the active `Session`, `UiState`, cooker worker handles, camera controllers, and editor states [crates/ui-egui/src/material_craft_app.rs:9-67]().

### System Component to Code Entity Mapping

The following diagram bridges natural language concepts of the user interface shell to their respective code entities and modules within `crates/ui-egui`.

```mermaid
graph TD
    App[""MaterialCraftApp shell""] --> State[""UiState configuration""]
    App --> Session[""materialcraft_engine::Session""]
    App --> Cooker[""cook::Cooker background worker""]
    App --> GraphView[""graph::GraphView canvas state""]
    
    subgraph "Shell and Windows"
        App --> Windows[""windows::show dialogs and prefs""]
        App --> Menus[""menus::CATALOG command definitions""]
        App --> Toolbar[""toolbar actions""]
    end

    subgraph "Editors and Viewports"
        GraphView --> Canvas[""graph::input node dragging and wires""]
        App --> Func[""function::FunctionEditor""]
        App --> Patt[""pattern::PatternEditor""]
        App --> View3D[""view3d::View3dState""]
        App --> View2D[""view2d::View2dState""]
    end

    subgraph "Platform IO"
        App --> WebFiles[""web_files::INBOX file polling""]
        App --> NativeDialogs[""native_dialogs::Dialogs""]
    end
```
Sources: [crates/ui-egui/src/material_craft_app.rs:9-67](), [crates/ui-egui/src/windows.rs:78-105](), [crates/ui-egui/src/menus.rs:88-136](), [crates/ui-egui/src/web_files.rs:44-52]()

---

## Sub-Topic Summary and Child Page Links

### 7.1 App Shell, Menus and Windows
The application shell initializes through `MaterialCraftApp::new` or `MaterialCraftApp::headless`, establishing the `egui` context, theme styling, and window layouts [crates/ui-egui/src/material_craft_app.rs:70-135](). Modals, dialogs (such as New Graph, Preferences, Shortcuts, and About), and menus are registered via unified command identifiers and menu catalogs [crates/ui-egui/src/windows.rs:78-117](), [crates/ui-egui/src/menus.rs:1-136]().
For details, see [App Shell, Menus and Windows](#7.1).

Sources: [crates/ui-egui/src/material_craft_app.rs:70-135](), [crates/ui-egui/src/windows.rs:78-117](), [crates/ui-egui/src/menus.rs:1-136]()

### 7.2 Graph Canvas Editor
The graph canvas editor manages node card placement, wire connections, zooming/panning camera transformations (`GraphCamera`), and interaction gestures (`GraphDrag`) [crates/ui-egui/src/graph/input.rs:14-110](). It processes user input for creating reroute dots, selecting node boxes, managing frames, and invoking context menus.
For details, see [Graph Canvas Editor](#7.2).

Sources: [crates/ui-egui/src/graph/input.rs:14-110]()

### 7.3 Function and Pattern Editors
Specialized graph editors embedded within or opened from the main canvas handle procedural function graphs and FX-Map pattern graphs. These editors support node library drag-and-drop operations, custom parameter binding, and real-time canvas preview rendering.
For details, see [Function and Pattern Editors](#7.3).

Sources: [crates/ui-egui/src/material_craft_app.rs:22-24]()

### 7.4 Explorer, Library and Property Panels
Sidebar and panel components include the package explorer tree, node and function library browsers, clipboard handlers, and property inspectors for nodes, graphs, folders, and exposed inputs. These panels interface directly with engine command dispatches to modify document state.
For details, see [Explorer, Library and Property Panels](#7.4).

Sources: [crates/ui-egui/src/material_craft_app.rs:25-30](), [crates/ui-egui/src/menus.rs:28-85]()

### 7.5 Background Cooking and Platform File IO
Background execution relies on worker threads driven by `cook::Cooker` to update node thumbnails and evaluate graphs asynchronously without blocking the UI thread. Platform file input/output is handled via native dialogs on desktop platforms and thread-safe inbox buffers (`INBOX`) for browser-based WASM file picking and drag-and-drop actions [crates/ui-egui/src/web_files.rs:44-52]().
For details, see [Background Cooking and Platform File IO](#7.5).

Sources: [crates/ui-egui/src/material_craft_app.rs:15-17](), [crates/ui-egui/src/web_files.rs:44-52]()

### 7.6 Localization and Fonts
Localization modules support multi-language strings through helper translation functions like `tr()`, alongside language-switching test suites and fallback font management (e.g., Arabic font support) configured in `UiFonts` [crates/ui-egui/src/material_craft_app.rs:63-63](), [crates/ui-egui/src/windows.rs:13-13]().
For details, see [Localization and Fonts](#7.6).

Sources: [crates/ui-egui/src/material_craft_app.rs:63-63](), [crates/ui-egui/src/windows.rs:13-13]()

---

## Event and Command Dispatch Flow

User actions in the UI shell (such as menu selections, shortcut triggers, or graph manipulations) are translated into string-keyed command requests processed by the engine session.

```mermaid
sequenceDiagram
    participant User as "User Interaction"
    participant App as "MaterialCraftApp"
    participant Keymap as "craft_keymap::egui::Dispatcher"
    participant Engine as "materialcraft_engine::Session"

    User->>Keymap: "Key press or Menu click"
    Keymap->>App: "Dispatches command id e.g. file.save"
    App->>Engine: "Execute command with JSON parameters"
    Engine-->>App: "Updates session / package state"
    App->>App: "Requests UI repaint and triggers Cooker"
```
Sources: [crates/ui-egui/src/material_craft_app.rs:9-67](), [crates/ui-egui/src/windows.rs:162-169]()

---

# Page: App Shell, Menus and Windows

# App Shell, Menus and Windows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/graph/add_node_menu.rs](crates/ui-egui/src/graph/add_node_menu.rs)
- [crates/ui-egui/src/graph/input.rs](crates/ui-egui/src/graph/input.rs)
- [crates/ui-egui/src/graph/modality_tests.rs](crates/ui-egui/src/graph/modality_tests.rs)
- [crates/ui-egui/src/graph/search.rs](crates/ui-egui/src/graph/search.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/material_craft_app.rs](crates/ui-egui/src/material_craft_app.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/shell/modality.rs](crates/ui-egui/src/shell/modality.rs)
- [crates/ui-egui/src/shell/modality.test.rs](crates/ui-egui/src/shell/modality.test.rs)
- [crates/ui-egui/src/state/ui_state.rs](crates/ui-egui/src/state/ui_state.rs)
- [crates/ui-egui/src/toolbar.rs](crates/ui-egui/src/toolbar.rs)
- [crates/ui-egui/src/updates_ui.rs](crates/ui-egui/src/updates_ui.rs)
- [crates/ui-egui/src/web_files.rs](crates/ui-egui/src/web_files.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)
- [crates/ui-egui/src/windows.rs](crates/ui-egui/src/windows.rs)
- [crates/ui-egui/src/windows.test.rs](crates/ui-egui/src/windows.test.rs)

</details>



This page covers the user interface architecture of MaterialCraft within the `crates/ui-egui` crate. It details the primary application struct `MaterialCraftApp`, state management via `UiState`, the menu and shortcut subsystem, command modality and blocking, modal dialogs, toolbar components, styling tokens, and unsaved prompt guards.

---

## 1. `MaterialCraftApp` and `UiState` Architecture

The core application runtime is hosted by `MaterialCraftApp`, defined in `crates/ui-egui/src/material_craft_app.rs`. It bridges the L3 engine session (`materialcraft_engine::Session`) with the `eframe` / `egui` immediate-mode rendering loop. 

`MaterialCraftApp` maintains background workers, view states for 2D/3D viewports, input control queues for headless/automation tests, and command keymaps. Window configurations, preferences, and panel docking layouts persist separately via `UiState`.

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["MaterialCraftApp"] --> B["Session (materialcraft_engine::Session)"]
    A --> C["UiState (crates/ui-egui/src/state/ui_state.rs)"]
    A --> D["Cooker (crates/ui-egui/src/cook.rs)"]
    A --> E["Keymap & Dispatcher (craft_keymap)"]
    C --> F["Windows (state::Windows)"]
    C --> G["Preferences (state::Preferences)"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 1: MaterialCraftApp and UiState Component Mapping*

Sources: `crates/ui-egui/src/material_craft_app.rs:9-67`, `crates/ui-egui/src/lib.rs:61`

---

## 2. Layout, Docking and Panels

The user interface layout organizes toolbars, explorers, node graphs, and 2D/3D preview viewports around central docking structures. 

- **Main Toolbar (`main_toolbar`)**: Renders top-level actions (New, Open, Save, Undo, Redo, Export) with live enablement states governed by the command registry and current modality. Defined in `crates/ui-egui/src/toolbar.rs:10-37`.
- **Status Bar (`status_bar`)**: Displays background cooking indicators, execution duration (`app.session.cooked.ms`), preview resolution, cache footprint, and crate version info. Defined in `crates/ui-egui/src/toolbar.rs:39-70`.
- **Docking and Panels**: Layout management coordinates panels for the Node Graph, Explorer tree, Properties panel, and 2D/3D Viewports.

```mermaid
graph TD
    subcode["Layout Architecture"]
    TP["Top Panel: main_toolbar (crates/ui-egui/src/toolbar.rs)"] --> CE["Central Egui Context / Docking"]
    CE --> NW["Node Graph Canvas / Viewports"]
    CE --> BP["Bottom Panel: status_bar (crates/ui-egui/src/toolbar.rs)"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Shell Layout Hierarchy*

Sources: `crates/ui-egui/src/toolbar.rs:10-70`, `crates/ui-egui/src/lib.rs:7`

---

## 3. Menus, Actions and Keymaps

MaterialCraft implements a unified menu catalog and shortcut dispatch system (`crates/ui-egui/src/menus.rs`). Commands are addressed via string identifiers (e.g., `"file.open"`, `"edit.undo"`, `"graph.cook"`).

- **Menu Hierarchy**: Top-level menus are declared in `TOP` (`["File", "Edit", "Tools", "Windows", "Help"]`), with sub-menus and leaf items populated via `CATALOG` [crates/ui-egui/src/menus.rs:26-136]().
- **Explorer Context Menus**: Context-sensitive menus for packages (`EXPLORER_PACKAGE`), folders (`EXPLORER_FOLDER`), and graphs (`EXPLORER_GRAPH`) bridge explorer node selection to engine commands.

Sources: `crates/ui-egui/src/menus.rs:1-136`

---

## 4. Modality, Dialogs, and Window Management

Input governance and modal blocking are managed by `Modality` and `Blocker` in `crates/ui-egui/src/shell/modality.rs`. 

When a modal dialog, file picker, or unsaved-changes prompt is active, `Modality::capture` intercepts user actions, restricting event propagation and disabling background commands unless explicitly whitelisted (such as file dialog rescue bindings).

```mermaid
graph TD
    subcode["Modality Evaluation Flow"]
    MC["Modality::capture(app, ctx)"] --> OBP["open_blocker(app)"]
    OBP -->|Unsaved Prompt / Dialog / Update| BLK["Modality::Blocked(Blocker)"]
    OBP -->|None| MCHK["ctx.memory(top_modal_layer)"]
    MCHK -->|Present| BLK_MOD["Modality::Blocked(Blocker::Modal)"]
    MCHK -->|Absent| DCHK["app.dialogs.is_open()"]
    DCHK -->|True| BLK_FILE["Modality::Blocked(Blocker::FileDialog)"]
    DCHK -->|False| FREE["Modality::Free"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 3: Modality and Blocker Resolution Logic*

- **Dialog Window Dispatch**: Windows such as New Graph, Preferences, About, Shortcuts, and Export are rendered via helper wrappers like `modal` in `crates/ui-egui/src/windows.rs:107-117`.
- **Template Previews**: The New Graph dialog utilizes asynchronous background generation (`TemplatePreviews`) to render template thumbnails on first open.

Sources: `crates/ui-egui/src/shell/modality.rs:1-101`, `crates/ui-egui/src/windows.rs:17-117`

---

## 5. Widgets, Theme, and Updates UI

Custom UI elements in `crates/ui-egui/src/widgets.rs` provide compact sliders, labelled inputs, accessibility metadata (`egui::Role`), and drag-and-drop payload management.

- **Design Tokens**: The `Tokens` structure (`crates/ui-egui/src/theme.rs`) manages styling, theme brightness, accent colors, and surface chromes.
- **Updates UI**: Desktop builds integrate background release checks and prompt update dialogs (`crates/ui-egui/src/updates_ui.rs`), guarded by input blocking states.

Sources: `crates/ui-egui/src/widgets.rs:1-113`, `crates/ui-egui/src/lib.rs:43`

---

## 6. Unsaved Prompts and File Action Guards

State hygiene during file operations and window closure is enforced by unsaved prompts and inbox file dispatchers (`crates/ui-egui/src/web_files.rs`).

- **Inbox Polling**: Platform-agnostic file drops and web file uploads queue into `INBOX`, which processes items during frame entry (`crates/ui-egui/src/web_files.rs:43-52`).
- **Guarded Transitions**: Open and quit actions check `app.ui.windows.unsaved`, triggering prompt dialogs if the session has uncommitted modifications (`app.session.modified`).

Sources: `crates/ui-egui/src/web_files.rs:43-80`, `crates/ui-egui/src/windows.test.rs:85-110`

---

# Page: Graph Canvas Editor

# Graph Canvas Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/function_edit.rs](crates/engine/src/function_edit.rs)
- [crates/engine/src/function_info_commands.rs](crates/engine/src/function_info_commands.rs)
- [crates/nodes/src/function/mod.rs](crates/nodes/src/function/mod.rs)
- [crates/nodes/src/function/warnings.rs](crates/nodes/src/function/warnings.rs)
- [crates/ui-egui/src/function/function_drag.rs](crates/ui-egui/src/function/function_drag.rs)
- [crates/ui-egui/src/function/input.rs](crates/ui-egui/src/function/input.rs)
- [crates/ui-egui/src/function/node_canvas.rs](crates/ui-egui/src/function/node_canvas.rs)
- [crates/ui-egui/src/function/panel.rs](crates/ui-egui/src/function/panel.rs)
- [crates/ui-egui/src/graph/canvas.rs](crates/ui-egui/src/graph/canvas.rs)
- [crates/ui-egui/src/graph/context_menu.rs](crates/ui-egui/src/graph/context_menu.rs)
- [crates/ui-egui/src/graph/graph_drag.rs](crates/ui-egui/src/graph/graph_drag.rs)
- [crates/ui-egui/src/graph/graph_view.rs](crates/ui-egui/src/graph/graph_view.rs)
- [crates/ui-egui/src/graph/interaction_tests.rs](crates/ui-egui/src/graph/interaction_tests.rs)
- [crates/ui-egui/src/graph/mod.rs](crates/ui-egui/src/graph/mod.rs)
- [crates/ui-egui/src/graph/navigation.rs](crates/ui-egui/src/graph/navigation.rs)
- [crates/ui-egui/src/graph/node_card.rs](crates/ui-egui/src/graph/node_card.rs)
- [crates/ui-egui/src/graph/subgraph_navigation.rs](crates/ui-egui/src/graph/subgraph_navigation.rs)
- [crates/ui-egui/src/property/mod.rs](crates/ui-egui/src/property/mod.rs)

</details>



The Graph Canvas Editor (section 7.2) is the primary interactive surface of MaterialCraft's L3 UI layer (`crates/ui-egui`). It provides node-based procedural material authoring by rendering graphs, managing node cards, processing user input gestures (panning, zooming, box selection, dragging), wiring ports, triggering context menus, executing node searches, and supporting viewport framing and navigation pins.

---

## 1. Canvas Rendering and Layout Pipeline

The graph panel rendering pipeline is driven by `crates/ui-egui/src/graph/canvas.rs`, which orchestrates frame updates, layout calculations, and drawing commands for background grids, nodes, ports, and connecting wires [crates/ui-egui/src/graph/canvas.rs:16-49]().

When `canvas()` executes, it computes the available screen rectangle (`Rect`), synchronizes the camera transform (`GraphCamera`), paints the background color (`0x2b, 0x2d, 0x31`), renders the background grid, and lays out every node in the active graph [crates/ui-egui/src/graph/canvas.rs:51-69]().

```mermaid
graph TD
    "MaterialCraftApp" -->|"calls show()"| CanvasRust["crates/ui-egui/src/graph/canvas.rs"]
    CanvasRust -->|"allocates rect & syncs camera"| GraphCamera["crates/ui-egui/src/graph/graph_camera.rs"]
    CanvasRust -->|"evaluates ports & connections"| EngineEval["materialcraft_engine::eval"]
    CanvasRust -->|"computes NodeLayout & ports"| NodeLayout["crates/ui-egui/src/graph/node_layout.rs"]
    NodeLayout -->|"renders node cards"| NodeCard["crates/ui-egui/src/graph/node_card.rs"]
    CanvasRust -->|"renders bezier wires"| WireGeom["crates/ui-egui/src/graph/wire_geometry.rs"]
```
*Sources: `crates/ui-egui/src/graph/canvas.rs:16-153`, `crates/ui-egui/src/graph/node_card.rs:1-62`*

Each node's screen bounding box and port positions are compiled into layout structures (`NodeLayout`) during the frame pass, caching hit-test regions for subsequent mouse interactions [crates/ui-egui/src/graph/canvas.rs:84-130]().

---

## 2. Input, Dragging, and Gestures

User manipulation of the graph canvas is state-driven via the `GraphDrag` enum, which captures active drag interactions such as moving node selections, drawing wires, box-selecting nodes, panning the camera, or manipulating annotation frames and navigation pins [crates/ui-egui/src/graph/graph_drag.rs:1-41]().

```mermaid
graph TD
    UserAction["User Mouse/Key Input"] --> CanvasInput["crates/ui-egui/src/graph/canvas.rs"]
    CanvasInput --> MatchDrag{"Match GraphDrag"}
    MatchDrag -->|"GraphDrag::Nodes"| MoveNodes["Translate node positions with grid snap"]
    MatchDrag -->|"GraphDrag::Wire"| DrawWire["Render active Bezier curve to pointer"]
    MatchDrag -->|"GraphDrag::Box"| BoxSelect["Paint selection rectangle & select nodes"]
    MatchDrag -->|"GraphDrag::Pan"| PanCamera["Update GraphCamera pan offset"]
    MatchDrag -->|"GraphDrag::Frame"| ResizeFrame["Modify frame/comment/pin bounds"]
```
*Sources: `crates/ui-egui/src/graph/graph_drag.rs:1-41`, `crates/ui-egui/src/graph/canvas.rs:77-80`*

When dragging wires (`GraphDrag::Wire`), bezier curves are evaluated dynamically between source output ports and the current pointer position until dropped onto a valid target input port or empty canvas space (triggering the node search menu) [crates/ui-egui/src/function/input.rs:80-138]().

---

## 3. Node Cards and Visual Styling

Node cards are rendered using geometry definitions in `crates/ui-egui/src/graph/node_card.rs`. Each standard node card consists of a header row (displaying the node title and category color), an optional preview thumbnail area, and vertically stacked input/output ports [crates/ui-egui/src/graph/node_card.rs:1-44]().

- **Width & Dimensions**: Standard node width is fixed at `100.0` points, with header height at `18.0` and footer height at `14.0` [crates/ui-egui/src/graph/node_card.rs:1-5]().
- **Dot Nodes**: Special routing nodes (`def == "dot"`) are rendered as circular control points (`DOT_RADIUS = 7.0`) with enlarged grab areas (`DOT_MIN_GRAB = 16.0`) to remain easily selectable when zoomed out [crates/ui-egui/src/graph/node_card.rs:7-25]().
- **Port Positioning**: Ports are spaced evenly across the node body using `PORT_GAP = 18.0` [crates/ui-egui/src/graph/node_card.rs:6-36]().

*Sources: `crates/ui-egui/src/graph/node_card.rs:1-62`, `crates/ui-egui/src/graph/canvas.rs:93`*

---

## 4. Context Menus and Add-Node Actions

Right-clicking on the canvas or selecting items opens the context menu implemented in `crates/ui-egui/src/graph/context_menu.rs` [crates/ui-egui/src/graph/context_menu.rs:1-7]().

The context menu provides options to:
- Add new nodes from the global node catalog (`materialcraft_engine::nodes::catalog()`) [crates/ui-egui/src/graph/context_menu.rs:33,64-70]().
- Add annotations such as comments, frames, and navigation pins [crates/ui-egui/src/graph/context_menu.rs:34-36]().
- Add reroute dot nodes [crates/ui-egui/src/graph/context_menu.rs:37]().
- Inspect and assign 3D preview parameters or inspect 2D output textures [crates/ui-egui/src/graph/context_menu.rs:41-48]().
- Manage node thumbnails and file operations [crates/ui-egui/src/graph/context_menu.rs:49-51]().

*Sources: `crates/ui-egui/src/graph/context_menu.rs:1-116`*

---

## 5. Navigation, Framing, and Viewport Control

The graph canvas supports automatic framing, viewpoint centering, and pin navigation through utility functions defined in `crates/ui-egui/src/graph/navigation.rs` [crates/ui-egui/src/graph/navigation.rs:1-53]().

- `view_center(app)` calculates the world-space coordinate corresponding to the center of the viewport window [crates/ui-egui/src/graph/navigation.rs:6-10]().
- `add_entry_in_view(app, id)` spawns library entries (comments, frames, pins, or graph instances) at the center of the view [crates/ui-egui/src/graph/navigation.rs:12-16]().
- `add_node_near_selection(app, def)` appends a new node adjacent to the last selected node and automatically wires it when compatible [crates/ui-egui/src/graph/navigation.rs:18-31]().
- `frame(app, view, only_selection)` computes the bounding union of all active nodes and frames the viewport camera around them [crates/ui-egui/src/graph/navigation.rs:33-53]().

*Sources: `crates/ui-egui/src/graph/navigation.rs:1-53`*

---

# Page: Function and Pattern Editors

# Function and Pattern Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/formats/tests/function_library.rs](crates/formats/tests/function_library.rs)
- [crates/ui-egui/src/function/context_menu.rs](crates/ui-egui/src/function/context_menu.rs)
- [crates/ui-egui/src/function/function_editor.rs](crates/ui-egui/src/function/function_editor.rs)
- [crates/ui-egui/src/function/function_library_drag.rs](crates/ui-egui/src/function/function_library_drag.rs)
- [crates/ui-egui/src/function/geometry.rs](crates/ui-egui/src/function/geometry.rs)
- [crates/ui-egui/src/function/mod.rs](crates/ui-egui/src/function/mod.rs)
- [crates/ui-egui/src/function/render.rs](crates/ui-egui/src/function/render.rs)
- [crates/ui-egui/src/graph/editor_actions.rs](crates/ui-egui/src/graph/editor_actions.rs)
- [crates/ui-egui/src/graph/instance_context_menu.rs](crates/ui-egui/src/graph/instance_context_menu.rs)
- [crates/ui-egui/src/pattern/canvas.rs](crates/ui-egui/src/pattern/canvas.rs)
- [crates/ui-egui/src/pattern/context_menu.rs](crates/ui-egui/src/pattern/context_menu.rs)
- [crates/ui-egui/src/pattern/input.rs](crates/ui-egui/src/pattern/input.rs)
- [crates/ui-egui/src/pattern/pattern_editor.rs](crates/ui-egui/src/pattern/pattern_editor.rs)
- [crates/ui-egui/tests/snapshot/function_instances.rs](crates/ui-egui/tests/snapshot/function_instances.rs)
- [crates/ui-egui/tests/snapshot/function_library.rs](crates/ui-egui/tests/snapshot/function_library.rs)

</details>



## Purpose and Scope

This page details the implementation of the specialized node graph editors within the MaterialCraft `ui-egui` crate: the **Function Graph Editor** (`crates/ui-egui/src/function/`) and the **FX-Map Pattern Editor** (`crates/ui-egui/src/pattern/`). These editors provide visual canvas abstractions for authoring procedural logic, mathematical transformation trees, color operations, pixel processors, and recursive FX-Map pattern structures. 

Sources: `[crates/ui-egui/src/function/function_editor.rs:1-60]`, `[crates/ui-egui/src/pattern/canvas.rs:1-57]()`

---

## 1. Function Graph Editor Architecture and State Model

The function graph editor is driven by the `FunctionEditor` struct, which maintains the viewport state (pan, zoom), current selection vectors, selected wires, target scopes, and active search states.

```mermaid
graph TD
    subcode["Code Entity Space"]
        FE["FunctionEditor"] --> Target["FunctionGraphTarget"]
        FE --> Render["crates/ui-egui/src/function/render.rs"]
        FE --> CMenu["crates/ui-egui/src/function/context_menu.rs"]
        Render --> Canvas["FunctionCanvas"]
    end
    subnat["Natural Language Space"]
        UserAction["User pans, zooms, and edits nodes"] --> FE
        ContextInvocation["Right-click context menu actions"] --> CMenu
    end
```
*Diagram 1: Function Editor Data Flow and Code Entity Mapping.*

Sources: `[crates/ui-egui/src/function/function_editor.rs:9-25]`, `[crates/ui-egui/src/function/render.rs:9-35]()`

The `FunctionEditor` struct links an active package graph index with a precise `FunctionGraphTarget`. State mutations are routed through the session command dispatcher via `FunctionEdit` payloads (e.g., adding nodes, setting output nodes, linking wires).

```rust
pub struct FunctionEditor {
    pub node: Option<NodeId>,
    pub graph: usize,
    pub(crate) selection: Vec<u32>,
    pub(crate) selected_wires: Vec<crate::graph::WireRef>,
    pub(crate) inspected_node: Option<u32>,
    pub target: FunctionTarget,
    pub(super) pan: Vec2,
    pub(super) zoom: f32,
    pub(super) drag: Option<FunctionDrag>,
    pub(super) menu_at: Pos2,
    pub(crate) framed: bool,
    pub(super) open_reference: Option<u32>,
    pub(crate) search: Option<super::search::FunctionSearch>,
}
```

Sources: `[crates/ui-egui/src/function/function_editor.rs:9-24]()`

---

## 2. Target Scopes and Subgraph Contexts

Function graphs can exist at multiple levels within the document model. The `FunctionGraphTarget` enum differentiates between top-level standalone function graphs, parameter functions, dynamic parameter expressions, base parameters, and nested parameter FX-Map patterns.

`FunctionEditor::command_target` resolves the editor's target state into a backend-executable `FunctionGraphTarget` used by engine evaluation and modification passes:

```rust
pub(crate) fn command_target(&self) -> Option<materialcraft_engine::FunctionGraphTarget> {
    use materialcraft_engine::FunctionGraphTarget;
    Some(match &self.target {
        FunctionTarget::Graph => FunctionGraphTarget::Graph,
        FunctionTarget::Parameter(parameter) => FunctionGraphTarget::Parameter { node: self.node?, parameter: parameter.clone() },
        FunctionTarget::Dynamic(parameter) => FunctionGraphTarget::Dynamic { node: self.node?, parameter: parameter.clone() },
        FunctionTarget::Base(parameter) => FunctionGraphTarget::Base { node: self.node?, parameter: *parameter },
        FunctionTarget::Pattern { node, parameter } => FunctionGraphTarget::Pattern { owner: self.node?, node: *node, parameter: parameter.clone() },
    })
}
```

Sources: `[crates/ui-egui/src/function/function_editor.rs:70-79]()`

---

## 3. Node Library Drag-and-Drop and Search

Users can populate function canvases by dragging items from the node/function library or by invoking search popups (via `Space`, `Tab`, double-clicking, or dropping wires onto empty canvas space). 

When dragging SBS function instances or native math operators into a function or processor canvas, the application instantiates the corresponding graph reference or atomic operation:

```mermaid
sequenceDiagram
    participant User as User / Library
    participant Drag as LibraryDrag / DnD
    participant Editor as FunctionEditor
    participant Engine as materialcraft_engine
    User->>Drag: Drag function/node item
    Drag->>Editor: Drop payload onto canvas bounds
    Editor->>Engine: Invoke graph.function.edit (Add)
    Engine->>Editor: Return new node ID & update selection
```
*Diagram 2: Drag and Drop Integration Workflow.*

Sources: `[crates/ui-egui/tests/snapshot/function_library.rs:4-17]`, `[crates/ui-egui/src/function/context_menu.rs:85-88]()`

---

## 4. Geometry, Layout, and Node Rendering

The canvas rendering pass (`crates/ui-egui/src/function/render.rs`) allocates canvas bounds, scales coordinates according to the `GraphCamera` zoom/pan transforms, and draws cubic bezier wires for node input/output linkages.

Nodes are rendered as cards using category-based color coding. Input and output ports expose distinct hit zones for wiring interactions:

```rust
pub(super) fn category_color(category: &str) -> Color32 {
    match category {
        "Constant" => Color32::from_rgb(0x5c, 0x62, 0x6e),
        "Variables" => Color32::from_rgb(0x6d, 0x52, 0xb5),
        "Samplers" => Color32::from_rgb(0xa8, 0x3c, 0x34),
        "Vector" | "Cast" => Color32::from_rgb(0x3a, 0x66, 0xb0),
        "Operator" => Color32::from_rgb(0x3b, 0x7f, 0x4c),
        "Logical" | "Comparison" | "Control" => Color32::from_rgb(0xb3, 0x5a, 0x2c),
        _ => Color32::from_rgb(0x1e, 0x8a, 0xa0),
    }
}
```

Sources: `[crates/ui-egui/src/function/geometry.rs:6-16]`, `[crates/ui-egui/src/function/render.rs:9-40]()`

---

## 5. FX-Map Pattern Editor (`crates/ui-egui/src/pattern/`)

The FX-Map pattern editor provides a dedicated node canvas for authoring pattern graphs (`PatternEditor`, `PatternCanvas`) used in complex procedural distribution nodes.

```mermaid
graph TD
    subcode["Code Entity Space"]
        PE["PatternEditor"] --> CanvasModule["crates/ui-egui/src/pattern/canvas.rs"]
        PE --> InputModule["crates/ui-egui/src/pattern/input.rs"]
        PE --> CMenuModule["crates/ui-egui/src/pattern/context_menu.rs"]
        CanvasModule --> PatternCanvas["PatternCanvas Struct"]
    end
    subnat["Natural Language Space"]
        FXMapUser["User edits FX-Map pattern graph"] --> PE
        NodeConnection["Wire connection / parent-child mapping"] --> InputModule
    end
```
*Diagram 3: FX-Map Pattern Editor Architecture.*

Sources: `[crates/ui-egui/src/pattern/canvas.rs:1-56]`, `[crates/ui-egui/src/pattern/input.rs:1-128]()`

### Pattern Canvas Interaction Loop

The `PatternCanvas` layout and event handling loop processes selection boxes, node dragging, wire connections, root node designation, and annotation frames:

1. **Bounds Allocation & Auto-Framing**: Allocates exact UI size and recalculates fit boundaries if `framed` is false or `frame_all` is triggered (`[crates/ui-egui/src/pattern/canvas.rs:58-87]()`).
2. **Wire Rendering**: Iterates through node children slots, calculating Cubic Bezier segments between parent outputs and child inputs (`[crates/ui-egui/src/pattern/canvas.rs:105-124]()`).
3. **Event Handling**: `crates/ui-egui/src/pattern/input.rs` processes panning (`PatternDrag::Pan`), node movement (`PatternDrag::Nodes`), marquee selection boxes (`PatternDrag::Box`), and wire connection edits (`PatternEdit::Connect`, `PatternEdit::Disconnect`) (`[crates/ui-egui/src/pattern/input.rs:8-99]()`).

Sources: `[crates/ui-egui/src/pattern/canvas.rs:58-124]`, `[crates/ui-egui/src/pattern/input.rs:8-99]()`

---

## 6. Context Menus and Command Integration

Both editors provide context-sensitive popup menus for quick node insertion, comment and frame annotations, clipboard operations, reference inspection, and subgraph creation:

* **Function Context Menu**: Located at `[crates/ui-egui/src/function/context_menu.rs:1-127]()`, it exposes actions such as "Copy info to clipboard", "Open reference", "Set as output node", "Create graph from selection", and adding dot/navigation pins.
* **Pattern Context Menu**: Located at `[crates/ui-egui/src/pattern/context_menu.rs:1-51]()`, it exposes pattern-specific operations including "Add node" filtered by `PatternNodeKind::ALL`, "Set as root", and wire swapping.

Sources: `[crates/ui-egui/src/function/context_menu.rs:7-51]`, `[crates/ui-egui/src/pattern/context_menu.rs:6-51]()`

---

# Page: Explorer, Library and Property Panels

# Explorer, Library and Property Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/engine/src/explorer_clipboard_commands.rs](crates/engine/src/explorer_clipboard_commands.rs)
- [crates/engine/src/folder_commands.rs](crates/engine/src/folder_commands.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/package_commands.rs](crates/engine/src/package_commands.rs)
- [crates/engine/src/resource_commands.rs](crates/engine/src/resource_commands.rs)
- [crates/formats/tests/bitmap_imports.rs](crates/formats/tests/bitmap_imports.rs)
- [crates/ui-egui/src/explorer.rs](crates/ui-egui/src/explorer.rs)
- [crates/ui-egui/src/explorer/actions.rs](crates/ui-egui/src/explorer/actions.rs)
- [crates/ui-egui/src/explorer/context_menu.rs](crates/ui-egui/src/explorer/context_menu.rs)
- [crates/ui-egui/src/explorer/explorer_target.rs](crates/ui-egui/src/explorer/explorer_target.rs)
- [crates/ui-egui/src/explorer/explorer_tree.rs](crates/ui-egui/src/explorer/explorer_tree.rs)
- [crates/ui-egui/src/function/canvas.rs](crates/ui-egui/src/function/canvas.rs)
- [crates/ui-egui/src/function/library.rs](crates/ui-egui/src/function/library.rs)
- [crates/ui-egui/src/graph/toolbar.rs](crates/ui-egui/src/graph/toolbar.rs)
- [crates/ui-egui/src/library.rs](crates/ui-egui/src/library.rs)
- [crates/ui-egui/src/property/graph.rs](crates/ui-egui/src/property/graph.rs)
- [crates/ui-egui/tests/snapshot/explorer.rs](crates/ui-egui/tests/snapshot/explorer.rs)
- [docs/atomic-workflow.md](docs/atomic-workflow.md)

</details>



## Purpose and Scope
This page details the implementation of the three primary non-canvas UI panels in MaterialCraft: the **Explorer Tree**, the **Library Browsers**, and the **Property Panels**. Built on top of `egui` within `crates/ui-egui` [crates/ui-egui/src/explorer.rs:1-22]() and engine commands in `crates/engine` [crates/engine/src/lib.rs:1-100](), these panels manage package hierarchies, component asset selection, library search/catalogs, and real-time parameter inspection/editing for nodes, graphs, and inputs.

---

## 1. Explorer Tree and Navigation

The package explorer renders the hierarchical tree of open documents, folders, graphs, embedded resources, and ports. It is managed by `ExplorerTree` and `ExplorerState` in `crates/ui-egui/src/explorer/`.

```mermaid
graph TD
    subcode["Code Entity Space"]
    ET["ExplorerTree (crates/ui-egui/src/explorer/explorer_tree.rs)"]
    ES["ExplorerState (crates/ui-egui/src/explorer/explorer_state.rs)"]
    EX["explorer::show (crates/ui-egui/src/explorer.rs)"]
    TC["ExplorerTarget (crates/ui-egui/src/explorer/explorer_target.rs)"]
    CMD["session.run (crates/engine/src/commands.rs)"]

    EX -->|Instantiates| ET
    ET -->|Reads/Mutates| ES
    ET -->|Identifies rows via| TC
    ET -->|Dispatches via| CMD
```
*Figure 1: Explorer UI Component Layout to Code Entities.*

Sources: `[crates/ui-egui/src/explorer.rs:21-60]()`, `[crates/ui-egui/src/explorer/explorer_tree.rs:12-21]()`

The `ExplorerTree` struct iterates over all open packages in the `Session` via `session.open_packages()` [crates/ui-egui/src/explorer.rs:56-58](). Each package node displays its file path, modification status (`*`), and expand/collapse states. 

Nested items are processed recursively by `ExplorerTree::level()` [crates/ui-egui/src/explorer/explorer_tree.rs:61-83]`:
- **Folders**: Filtered by folder path paths using `Package::folder_paths()` [crates/ui-egui/src/explorer/explorer_tree.rs:67]().
- **Resources**: Files located under the implicit or explicit `Resources` directory [crates/ui-egui/src/explorer/explorer_tree.rs:84-90]().
- **Graphs & Ports**: Material and function graphs, along with their exposed input/output pins, rendered as sub-items [crates/ui-egui/src/explorer/explorer_tree.rs:91-132]().

Keyboard shortcuts are handled by `explorer::shortcuts()` [crates/ui-egui/src/explorer.rs:120-139]():
- `Enter`: Opens the selected graph (`graph.open`) [crates/ui-egui/src/explorer.rs:127]().
- `F2`: Initiates inline renaming (`graph.rename` or `folder.rename`) [crates/ui-egui/src/explorer.rs:127-131]().
- `Delete`: Removes the selected graph or folder (`graph.delete` or `folder.remove`) [crates/ui-egui/src/explorer.rs:127-131]().

Sources: `[crates/ui-egui/src/explorer.rs:21-139]`, `[crates/ui-egui/src/explorer/explorer_tree.rs:24-132]`

---

## 2. Context Menus and Clipboard Actions

Context menus and clipboard operations allow structure duplication, subtree extraction, and cross-package moving.

```mermaid
sequenceDiagram
    participant User as User (UI)
    participant Menu as context_menu.rs
    participant Cmd as explorer_clipboard_commands.rs
    participant Sess as Session

    User->>Menu: Right-click ExplorerTarget
    Menu->>Cmd: invoke("explorer.copy", {graph, folder})
    Cmd->>Sess: Store snapshot in session.explorer_clipboard
    User->>Menu: Right-click destination folder
    Menu->>Cmd: invoke("explorer.paste", {folder})
    Cmd->>Sess: Duplicate graphs/folders with unique names & remap refs
```
*Figure 2: Explorer Clipboard Copy/Paste Lifecycle.*

Sources: `[crates/ui-egui/src/explorer/context_menu.rs:54-86]()`, `[crates/engine/src/explorer_clipboard_commands.rs:28-156]()`

### Context Menu Dispatch
`crates/ui-egui/src/explorer/context_menu.rs` maps `ExplorerTarget` variants (`Package`, `Folder`, `Graph`, `Resource`, `Node`) to context menu rows (`ExplorerRow`) [crates/ui-egui/src/explorer/context_menu.rs:54-86](). Actions check their enabled status using `ExplorerMenuState` before execution [crates/ui-egui/src/explorer/context_menu.rs:25-51]().

### Explorer Clipboard
The clipboard structure `ExplorerClipboard` holds the source package snapshot, document ID, file path, and optional selection filters (`graph` index or `folder` path) [crates/engine/src/explorer_clipboard_commands.rs:46-48]().
- **Copy (`explorer.copy`)**: Clones the specified graph or folder tree into `session.explorer_clipboard` [crates/engine/src/explorer_clipboard_commands.rs:28-49]().
- **Paste (`explorer.paste`)**: Integrates the clipboard's subgraph into the target package, ensuring name uniqueness via `folder_path::unique()` and remapping internal graph instance references [crates/engine/src/explorer_clipboard_commands.rs:51-143]().

Sources: `[crates/ui-egui/src/explorer/context_menu.rs:1-86]()`, `[crates/engine/src/explorer_clipboard_commands.rs:1-223]()`

---

## 3. Library Browsers (Nodes, Functions, FX-Map)

The library panel provides a searchable catalog of atomic nodes, function nodes, FX-Map patterns, and PBR materials. It supports both a category tree layout and a grid/list tile view.

```mermaid
graph TD
    subcode["Code Entity Space"]
    LIB["library::show (crates/ui-egui/src/library.rs)"]
    NL["NodeLibrary (crates/engine/src/node_library.rs)"]
    ENT["LibraryEntry (crates/engine/src/node_library.rs)"]
    FLT["filter_menu (crates/ui-egui/src/library.rs)"]
    CANV["LibraryCanvas (crates/engine/src/node_library.rs)"]

    LIB -->|Queries categories via| NL
    LIB -->|Fetches entries via| ENT
    LIB -->|Filters based on active target| CANV
    LIB -->|Applies filters via| FLT
```
*Figure 3: Library Browser Component Relationships.*

Sources: `[crates/ui-egui/src/library.rs:93-139]()`, `[crates/engine/src/node_library.rs:1-19]()`

### Data Structures & Categorization
- `NodeLibrary`: Maintains the registry of available node definitions, parsed categories, and fallback behaviors [crates/engine/src/node_library.rs:1-19]().
- `LibraryEntry` / `LibraryItem`: Represents individual nodes or assets with metadata like tags, input/output counts, and descriptions [crates/engine/src/node_library.rs:1-19]().
- `LibraryTarget`: Determines whether the browser is operating in `Material`, `Function`, or `Pattern` mode (`LibraryCanvas`) [crates/ui-egui/src/library.rs:95-104]().

### Interaction & Drag-and-Drop
Users can filter items using the search bar or toggle items into `@favorites` (`app.ui.library_favorites`) [crates/ui-egui/src/library.rs:97-117](). Dragging a library entry onto the graph canvas instantiates the node at the drop coordinates via engine commands (e.g., `graph.resource.add` or node creation commands) [crates/engine/src/resource_commands.rs:31-76]().

Sources: `[crates/ui-egui/src/library.rs:1-469]()`, `[crates/engine/src/node_library.rs:1-50]()`

---

## 4. Property Panels (Nodes, Graphs, Inputs)

The property panel inspects and modifies properties of currently selected graph nodes, background graph settings, or exposed package inputs.

```mermaid
graph TD
    subcode["Code Entity Space"]
    PROP["properties::show (crates/ui-egui/src/property/graph.rs)"]
    INS["inspect::session (crates/engine/src/inspect.rs)"]
    DRAFT["GraphPropertyDraft (crates/ui-egui/src/property/graph.rs)"]
    CMD["session.run (crates/engine/src/commands.rs)"]

    PROP -->|Reads session state via| INS
    PROP -->|Buffers edits via| DRAFT
    DRAFT -->|Commits mutations via| CMD
```
*Figure 4: Property Panel Data Flow.*

Sources: `[crates/engine/src/inspect.rs:7-68]()`, `[crates/ui-egui/src/explorer.rs:67-97]()`

### Inspection Model
The inspection payload is generated by `inspect::session()` [crates/engine/src/inspect.rs:7-68](), which extracts graph metadata, node definitions, instance parameters, and cooking diagnostics (such as mean, size, execution time `ms`, and evaluation errors) [crates/engine/src/inspect.rs:11-38]().

### Property Drafts & Commit Cycle
To prevent transaction spam during continuous slider adjustments or text input, property editors use draft buffers (e.g., `GraphPropertyDraft` [crates/ui-egui/src/explorer.rs:67]()):
1. **Drafting**: User changes a parameter value in the UI; the draft buffer caches the change locally.
2. **Committing**: When focus is lost or editing finishes, `GraphPropertyDraft::commit(app)` issues a discrete engine command (e.g., `node.param.set` or `graph.property.set`) to record an undoable history state [crates/ui-egui/src/explorer.rs:67]().

Sources: `[crates/engine/src/inspect.rs:1-98]()`, `[crates/ui-egui/src/property/graph.rs:1-50]()`

---

# Page: Background Cooking and Platform File IO

# Background Cooking and Platform File IO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/cook.rs](crates/ui-egui/src/cook.rs)
- [crates/ui-egui/src/cook.test.rs](crates/ui-egui/src/cook.test.rs)
- [crates/ui-egui/src/cook_cancellation.test.rs](crates/ui-egui/src/cook_cancellation.test.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/native_dialogs.rs](crates/ui-egui/src/native_dialogs.rs)
- [crates/ui-egui/src/native_dialogs.test.rs](crates/ui-egui/src/native_dialogs.test.rs)
- [crates/ui-egui/src/state/windows.rs](crates/ui-egui/src/state/windows.rs)
- [crates/ui-egui/src/unsaved.rs](crates/ui-egui/src/unsaved.rs)
- [crates/ui-egui/src/web_files.rs](crates/ui-egui/src/web_files.rs)
- [crates/ui-egui/src/web_files/package_save.rs](crates/ui-egui/src/web_files/package_save.rs)
- [crates/ui-egui/src/web_files/package_save.test.rs](crates/ui-egui/src/web_files/package_save.test.rs)
- [crates/ui-egui/src/windows.rs](crates/ui-egui/src/windows.rs)

</details>



This page documents the background evaluation architecture (`Cooker`, worker threads, epoch tracking, cancellation, and panic guards) and platform-agnostic file input/output systems (native vs. WASM file dialogs, drag-drop inbox, and transport ZIP archiving).

---

## 1. Background Cooking Architecture & Worker Threads

To maintain a responsive UI during procedural graph evaluation, MaterialCraft offloads expensive material evaluations to a background worker thread. The state of the background cooker is managed by the `Cooker` struct defined in `crates/ui-egui/src/cook.rs` [crates/ui-egui/src/cook.rs:54-64]().

The core components of the background cooking loop are:
- `Cooker::busy()`: Checks whether a background worker is currently active by inspecting `Cooker::rx` [crates/ui-egui/src/cook.rs:67-70]().
- `cook::drive()`: Called every frame from the UI event loop to poll completion channels, handle cancellations, and propagate results or failures to `MaterialCraftApp` [crates/ui-egui/src/cook.rs:73-131]().
- `cook::start()`: Serializes package data and settings, creating a dedicated OS thread `"materialcraft-cook"` to run `PreviewCook::run` [crates/ui-egui/src/cook.rs:133-168]().

```mermaid
graph TD
    subgraph "UI Thread Space"
        A["MaterialCraftApp"] -->|calls every frame| B["cook::drive"]
        B -->|checks session.dirty| C["cook::start"]
        B -->|polls Receiver| D["Receiver<Result<PreviewCook, String>>"]
    end
    subgraph "Worker Thread Space"
        C -->|spawns| E["std::thread::Builder::spawn"]
        E -->|runs| F["PreviewCook::run"]
        F -->|monitors| G["AtomicBool thread_flag"]
    end
    D -->|delivers result| H["Session::accept_preview"]
    style A stroke:#000,stroke-width:2px
    style E stroke:#000,stroke-width:2px
```
*Sources: `crates/ui-egui/src/cook.rs:54-168`*

---

## 2. Cancellation, Epoch Tracking, and Rapid Edits

When parameters are adjusted rapidly, multiple edit events can occur before a background cook completes. MaterialCraft prevents worker buildup and redundant evaluations using epoch tracking and atomic cancellation flags.

- **Cook Epochs**: `Session::cook_epoch` increments on graph modifications. When a worker finishes, `cook::drive()` verifies that `app.cooker.epoch == app.session.cook_epoch` before accepting results, dropping stale updates [crates/ui-egui/src/cook.rs:86-95]().
- **Cooperative Cancellation**: Non-wasm targets allocate an `AtomicBool` cancel flag shared with the worker thread via `Options::cancel` [crates/ui-egui/src/cook.rs:58-59, 145-152](). When new modifications render the current cook dirty, `cook::drive()` sets the flag (`flag.store(true, ...)`), prompting the evaluation engine to abort between node evaluations [crates/ui-egui/src/cook.rs:100-106]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["MaterialCraftApp"] -->|session modified| B["Session::cook_epoch incremented"]
        B -->|triggers| C["cook::start"]
        C -->|allocates| D["AtomicBool flag"]
        E["cook::drive"] -->|detects dirty during active cook| F["AtomicBool::store(true)"]
        F -->|aborts execution in| G["PreviewCook::run"]
        G -->|returns partial/cancelled| H["PreviewCook::cancelled()"]
    end
    style A stroke:#000,stroke-width:2px
    style G stroke:#000,stroke-width:2px
```
*Sources: `crates/ui-egui/src/cook.rs:58-106`, `crates/ui-egui/src/cook_cancellation.test.rs:22-35`*

---

## 3. Panic Safety and Worker Failure Handling

Because procedural node graphs execute custom evaluation logic that may encounter malformed states or edge cases, panic guards prevent background errors from crashing the main application thread.

- `cook::guard()`: Wraps closures in `std::panic::catch_unwind` combined with `AssertUnwindSafe` [crates/ui-egui/src/cook.rs:14-23](). Captured panics (whether string references or custom payloads) are converted into structured `Result::Err` values containing descriptive error messages.
- `execute_guarded()`: Applies panic guarding specifically to engine command dispatch [crates/ui-egui/src/cook.rs:25-28]().
- `report_failure()`: If a cook thread panics or disconnects unexpectedly, `report_failure` injects error descriptors into every node of the active graph and pushes an error toast to the UI shell [crates/ui-egui/src/cook.rs:32-52, 114-124]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["cook::guard"] -->|calls| B["std::panic::catch_unwind"]
        B -->|catches panic| C["downcast_ref::<&str> / String"]
        C -->|converts to| D["Err(format!(internal error))"]
        E["report_failure"] -->|populates| F["NodeResult::error"]
        E -->|triggers| G["MaterialCraftApp::toast"]
    end
    style A stroke:#000,stroke-width:2px
    style E stroke:#000,stroke-width:2px
```
*Sources: `crates/ui-egui/src/cook.rs:14-52, 114-124`*

---

## 4. Platform File Dialogs: Native Desktop vs. Web/WASM

File operations adapt to the underlying compilation target, providing native OS dialogs on desktop builds and browser-based file pickers under WebAssembly.

- **Desktop Target**: Uses `craft_dialogs::FileDialog` wrappers inside `crates/ui-egui/src/native_dialogs.rs` to invoke OS-native open and save dialogs asynchronously [crates/ui-egui/src/web_files.rs:107-114]().
- **WASM Target**: Relies on browser file upload and download APIs managed via `crates/ui-egui/src/web_files.rs` and `web_files/package_save.rs`, routing selected file streams through internal thread-safe inboxes [crates/ui-egui/src/web_files.rs:115-119]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Opens File Dialog"] --> B{"Compilation Target"}
    end
    subgraph "Code Entity Space"
        B -->|#[cfg(not(target_arch = "wasm32"))]| C["craft_dialogs::FileDialog"]
        B -->|#[cfg(target_arch = "wasm32")]| D["web::pick_mesh / web_files::load"]
        C -->|returns path| E["file_cmds::open_path"]
        D -->|returns bytes| F["web_files::load_now"]
    end
    style C stroke:#000,stroke-width:2px
    style D stroke:#000,stroke-width:2px
```
*Sources: `crates/ui-egui/src/web_files.rs:107-136`*

---

## 5. Drag-Drop Inbox and Web Drop Pipeline

When files are dragged and dropped onto the application window, the event handling system routes them based on file extension and application state.

- **`INBOX` Buffer**: In web and test environments, incoming file drops deposit data into a thread-safe static mutex inbox: `static INBOX: Mutex<Vec<(String, Vec<u8>, Pick)>>` [crates/ui-egui/src/web_files.rs:44]().
- **Polling & Application**: `web_files::poll()` is invoked once per frame to drain the `INBOX` and dispatch payloads via `apply_pick()` [crates/ui-egui/src/web_files.rs:47-52]().
- **Type Resolution**: `Pick::dropped()` inspects file extensions against known mesh extensions (`mesh::MESH_EXTENSIONS`) or image extensions (`IMAGE_EXTENSIONS`), directing them to mesh loaders, bitmap importers, or package openers [crates/ui-egui/src/web_files.rs:31-41]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["egui::DroppedFileHandle"] -->|extracted by| B["web_files::dropped"]
        B -->|pushes tuple to| C["web_files::INBOX (Mutex)"]
        D["MaterialCraftApp frame tick"] -->|calls| E["web_files::poll"]
        E -->|drains inbox into| F["web_files::apply_pick"]
        F -->|routes by Pick enum| G["import_resource_bytes / mesh / load_now"]
    end
    style C stroke:#000,stroke-width:2px
    style E stroke:#000,stroke-width:2px
```
*Sources: `crates/ui-egui/src/web_files.rs:31-80`*

---

## 6. ZIP Packaging, Downloads, and Browser State Management

Under WebAssembly, direct filesystem access is unavailable, so saving packages requires bundling XML data and external resources into a transport container.

- **`PackageSave`**: Manages browser save dialog state, tracking document IDs, archive preferences (`.sbs` vs `.mcraft`), and pending actions [crates/ui-egui/src/web_files/package_save.rs:7-14]().
- **ZIP Bundling**: `file_cmds::save_files_at()` gathers package contents and dependencies, compressing them into a transport ZIP archive via `files.zip()` before triggering browser downloads [crates/ui-egui/src/web_files/package_save.rs:90-98]().
- **Unsaved Work Guarding**: Integrates with `crates/ui-egui/src/unsaved.rs` to ensure pending downloads complete before closing documents or quitting browser sessions [crates/ui-egui/src/web_files/package_save.rs:34-46]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["PackageSave::save_then"] -->|calls| B["file_cmds::save_files_at"]
        B -->|generates file map| C["file_cmds::Files::zip"]
        C -->|produces bytes| D["PackageSave::download closure"]
        D -->|triggers browser download| E["MaterialCraftApp::toast"]
    end
    style A stroke:#000,stroke-width:2px
    style C stroke:#000,stroke-width:2px
```
*Sources: `crates/ui-egui/src/web_files/package_save.rs:34-114`*

---

# Page: Localization and Fonts

# Localization and Fonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/materialcraft/Cargo.toml](apps/materialcraft/Cargo.toml)
- [apps/materialcraft/src/main.rs](apps/materialcraft/src/main.rs)
- [apps/materialcraft/src/start_failure.rs](apps/materialcraft/src/start_failure.rs)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/fonts.rs](crates/ui-egui/src/fonts.rs)
- [crates/ui-egui/src/graph/canvas_tests.rs](crates/ui-egui/src/graph/canvas_tests.rs)
- [crates/ui-egui/src/i18n.rs](crates/ui-egui/src/i18n.rs)
- [crates/ui-egui/src/i18n/ar.rs](crates/ui-egui/src/i18n/ar.rs)
- [crates/ui-egui/tests/language_switching.rs](crates/ui-egui/tests/language_switching.rs)
- [docs/localization-parity.md](docs/localization-parity.md)

</details>



## Purpose and Scope

Section 7.6 covers the internationalization (i18n) modules, runtime language switching, Right-to-Left (RTL) layout resolution, dynamic font fallback management for non-Latin scripts (specifically Arabic), and localization parity documentation within `materialcraft-ui-egui`.

Sources: `crates/ui-egui/src/i18n.rs:1-50`, `crates/ui-egui/src/fonts.rs:1-50`, `docs/localization-parity.md:1-14`

---

## Internationalization Architecture (`i18n.rs`)

The i18n subsystem relies on static English keys where English acts as the source language (`crates/ui-egui/src/i18n.rs:1-5`). Missing translations fall back to the source string. 

### Core Structures and Functions

- `Language`: Struct defining the BCP 47 code, native name, English fallback name, and translation table `[(&'static str, &'static str)]` [crates/ui-egui/src/i18n.rs:13-22].
- `LANGUAGES`: Static array registering supported languages (`"en"` and `"ar"`) [crates/ui-egui/src/i18n.rs:26-28].
- `MAPS`: Array of `OnceLock<HashMap>` instances caching translation pairs upon first access [crates/ui-egui/src/i18n.rs:29].
- `set_language(code: &str)`: Updates the active language index stored in `CURRENT` using `AtomicUsize` [crates/ui-egui/src/i18n.rs:33-35].
- `tr(text: &str) -> &str`: Translates a given English literal based on the current active language map [crates/ui-egui/src/i18n.rs:53-60].
- `trf(template: &str, args: &[(&str, &dyn Display)]) -> String`: Formats templates containing `{name}` placeholders with dynamic values after translating the base template string [crates/ui-egui/src/i18n.rs:69-89].
- `n_(text: &'static str) -> &'static str`: Marker function (analogous to `gettext`'s `N_`) for static strings needing translation at their render site [crates/ui-egui/src/i18n.rs:64-66].

```mermaid
graph TD
    A["tr(text)"] --> B["CURRENT.load()"]
    B --> C["MAPS.get_or_init()"]
    C --> D{"Found in Hash Map?"}
    D -- Yes --> E["Return Translated &str"]
    D -- No --> F["Return Original English &str"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
Sources: `crates/ui-egui/src/i18n.rs:1-89`

---

## Translation Catalogs (`ar.rs`)

The Arabic localization table is defined in `crates/ui-egui/src/i18n/ar.rs` and integrated into the global `LANGUAGES` register [crates/ui-egui/src/i18n.rs:26-28].

- `ar::TABLE`: A static slice of key-value string tuples mapping English UI strings to Arabic equivalents [crates/ui-egui/src/i18n/ar.rs:1-3].
- Unit tests validate that `ar::TABLE` contains no duplicate keys and that all `{name}` placeholders match precisely between source strings and their Arabic translations [crates/ui-egui/src/i18n.rs:123-139].

Sources: `crates/ui-egui/src/i18n/ar.rs:1-3`, `crates/ui-egui/src/i18n.rs:123-139`

---

## Font Fallback Management (`fonts.rs`)

Because `egui`'s default built-in fonts lack glyphs for non-Latin scripts, `UiFonts` inspects the host operating system to locate and load appropriate fallback fonts [crates/ui-egui/src/fonts.rs:1-8].

### Platform-Specific Font Discovery

`system_files()` returns candidate font file paths and collection indices per platform [crates/ui-egui/src/fonts.rs:13-39]:
- **Windows**: `segoeui.ttf`, `tahoma.ttf`, `arial.ttf` within `WINDIR\Fonts` [crates/ui-egui/src/fonts.rs:17-20].
- **macOS**: `SFArabic.ttf`, `GeezaPro.ttc`, `Arial Unicode.ttf` under `/System/Library/Fonts/` [crates/ui-egui/src/fonts.rs:21-24].
- **Linux**: Noto Sans Arabic (`NotoSansArabic-Regular.ttf`) and DejaVu Sans (`DejaVuSans.ttf`) in standard font directories [crates/ui-egui/src/fonts.rs:26-37].

### Font Injection Logic

`UiFonts::update` checks if Arabic text or the preferences dialog requires the fallback font [crates/ui-egui/src/fonts.rs:50-54]. If needed, it loads the font bytes, appends them to `FontFamily::Proportional` and `FontFamily::Monospace`, and updates the `egui::Context` font definitions [crates/ui-egui/src/fonts.rs:55-63].

```mermaid
graph TD
    A["UiFonts::update"] --> B{"language == ar OR prefs_open?"}
    B -- Yes --> C["UiFonts::load_arabic"]
    C --> D["system_files() search"]
    D --> E["FontData::from_owned()"]
    E --> F["Insert into font_definitions"]
    F --> G["ctx.set_fonts(defs)"]
    B -- No --> H["Return early"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
Sources: `crates/ui-egui/src/fonts.rs:1-92`

---

## Testing and Localization Parity

### Language Switching Tests

Process-global language switching is isolated and tested in `crates/ui-egui/tests/language_switching.rs` [crates/ui-egui/tests/language_switching.rs:1-5]. The tests verify:
- Language code toggling (`set_language`, `current`) [crates/ui-egui/tests/language_switching.rs:6-18].
- Correct translation output for standard UI strings like `"Properties"`, `"Preferences"`, and `"New graph"` [crates/ui-egui/tests/language_switching.rs:8,13-15].
- Right-to-Left status verification (`is_rtl()`) [crates/ui-egui/tests/language_switching.rs:9,18].
- Live interpolation template validation (`trf`) [crates/ui-egui/tests/language_switching.rs:29-31].
- Fallback behavior for unknown strings [crates/ui-egui/tests/language_switching.rs:33-34].

### Localization Parity Matrix

The localization status per language is tracked in `docs/localization-parity.md`:

| Language | Code | Status | Notes |
|---|---|---|---|
| English | `en` | Complete | Source language [docs/localization-parity.md:10]() |
| Arabic | `ar` | Complete | Full UI translation table (`crates/ui-egui/src/i18n/ar.rs`), system font fallbacks, live language picker [docs/localization-parity.md:11]() |
| French, German, Spanish, Portuguese, Italian | `fr`, `de`, `es`, `pt-br`, `it` | Not started | Planned with shared `craft-i18n` catalogs [docs/localization-parity.md:12]() |
| Japanese, Chinese, Korean | `ja`, `zh-hans`, `ko` | Not started | Requires CJK font faces (`CRAFT_FONTS_DIR`) [docs/localization-parity.md:13]() |

Sources: `crates/ui-egui/tests/language_switching.rs:1-39`, `docs/localization-parity.md:1-14`

---

# Page: Automation and Control

# Automation and Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)

</details>



## Purpose and Scope
This page provides a high-level overview of the automation and control infrastructure in MaterialCraft (Layer 4), which enables external agents, CLI scripts, and remote clients to programmatically drive the engine, execute commands, inspect states, and render outputs without human UI intervention [docs/architecture.md:27-27](), [docs/target-app-parity.md:40-42](). 

MaterialCraft exposes its entire capability set uniformly across three distinct automation channels: Model Context Protocol (MCP) servers, JSON-lines RPC over stdio or TCP, and the desktop app's live control channel [docs/control-protocol.md:5-13]().

### Control Channels Overview

```mermaid
graph TD
    sub5["NaturalLanguageAgent"] -->|"MCPToolCall"| sub6["materialcraft-cli mcp"]
    sub1["ExternalProcess"] -->|"JSONLinesRPC"| sub2["materialcraft-cli serve"]
    sub3["GUIAutomationClient"] -->|"TCPControlChannel"| sub4["materialcraft --control"]
    sub6 --> sub7["CommandRegistry"]
    sub2 --> sub7
    sub4 --> sub7
    sub7 --> sub8["SessionEngine"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
**Sources:** `docs/control-protocol.md:5-23]`, `docs/architecture.md:27-31]`

---

## 8.1 MCP Server
The Model Context Protocol (MCP) server integration allows large language models and AI agents to interact directly with MaterialCraft through standardized tool definitions [docs/control-protocol.md:7-9](), [docs/architecture.md:27-27](). Powered by the `rmcp` crate, the MCP server translates high-level prompts into typed parameter schemas and dispatches them to an active session [docs/control-protocol.md:7-9]().

For details, see [MCP Server](#8.1).

**Sources:** `docs/control-protocol.md:7-9]`, `docs/architecture.md:27-27]`

---

## 8.2 JSON-lines RPC and Control Channel
MaterialCraft supports streaming remote procedure calls using newline-delimited JSON over standard input/output (`materialcraft-cli serve`) or TCP sockets (`materialcraft --control <port>`) [docs/control-protocol.md:10-16](). Connections are secured using token authentication via environment variables or restricted temporary token files [docs/control-protocol.md:14-20]().

For details, see [JSON-lines RPC and Control Channel](#8.2).

**Sources:** `docs/control-protocol.md:10-24]`, `docs/architecture.md:27-27]`

---

## 8.3 Headless Sessions, Sandboxing and Budgets
Automation tasks often run headlessly without a graphical context. The engine manages sandboxed workspace write roots, execution step budgets, and security constraints to ensure untrusted scripts cannot access unauthorized host resources [docs/control-protocol.md:7-9](), [docs/architecture.md:27-27]().

For details, see [Headless Sessions, Sandboxing and Budgets](#8.3).

**Sources:** `docs/control-protocol.md:7-9]`, `docs/architecture.md:27-27]`

---

### Session and Sandbox Execution Pipeline

```mermaid
graph TD
    sub9["AutomationRequest"] -->|"parse"| sub10["ControlProtocolHandler"]
    sub10 -->|"enforceSandbox"| sub11["WorkspaceSandboxRoot"]
    sub11 -->|"executeCommand"| sub12["SessionState"]
    sub12 -->|"cook"| sub13["EvalCookerPipeline"]
    sub13 -->|"writeOutputs"| sub14["TargetExportDir"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
**Sources:** `docs/control-protocol.md:5-23]`, `docs/architecture.md:33-47]`

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/server/material_craft_mcp.rs](crates/automation/src/server/material_craft_mcp.rs)
- [crates/automation/src/server/parameter/input_params.rs](crates/automation/src/server/parameter/input_params.rs)
- [crates/ui-egui/src/docking.rs](crates/ui-egui/src/docking.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)

</details>



## Purpose and Scope

The Model Context Protocol (MCP) server implementation for MaterialCraft resides in layer L4 automation (`docs/architecture.md:27-27`). Built upon the `rmcp` Rust SDK, `MaterialCraftMcp` exposes engine capabilities, document inspection, state modification, and synthetic user interface control as standardized MCP tools [crates/automation/src/server/material_craft_mcp.rs:5-22](). 

Agents can operate MaterialCraft via two distinct architectural pathways:
1. **Headless Mode**: An in-process `Headless` session operating under strict workspace sandboxing (`--read-root` and `--write-root`) [docs/control-protocol.md:7-9]().
2. **Bridged Mode**: Interfacing with a live running desktop application instance via a secure local control channel (`--bridge <port>`) [docs/control-protocol.md:7-9]().

Sources: `docs/architecture.md:27-27`, `docs/control-protocol.md:5-9`, `crates/automation/src/server/material_craft_mcp.rs:5-22`

---

## Backend Routing and `MaterialCraftMcp` Structure

The core server struct `MaterialCraftMcp` manages a thread-safe reference to a `Backend` abstraction and an `rmcp::handler::server::router::tool::ToolRouter` [crates/automation/src/server/material_craft_mcp.rs:18-22](). 

```text
Title: "MCP Backend Architecture and Routing"

graph TD
    Client["MCP Client"] -->|"stdio / JSON-RPC"| Mcp["MaterialCraftMcp\ncrates/automation/src/server/material_craft_mcp.rs"]
    Mcp --> Router["ToolRouter<Self>\ncrates/automation/src/server/material_craft_mcp.rs"]
    Router --> BackendDispatch["MaterialCraftMcp::call()\ncrates/automation/src/server/material_craft_mcp.rs"]
    
    BackendDispatch -->|Backend::Headless| HeadlessExec["Headless Session\nHeadless::handle()\ncrates/automation/src/server/material_craft_mcp.rs"]
    BackendDispatch -->|Backend::Bridge| BridgeExec["Bridge Client\nBridgeClient::call()\ncrates/automation/src/BridgeClient"]
    
    HeadlessExec --> SessionMut["Session::edit\ncrates/3d/engine"]
    BridgeExec --> ControlChan["App Control Channel\nmaterialcraft --control <port>\ndocs/control-protocol.md"]
```

The `Backend` enum determines how control methods are executed. When initialized via `MaterialCraftMcp::headless`, incoming calls run inside a `tokio::task::spawn_blocking` closure using `Headless::handle`, catching snapshot edits safely even if internal locks experience poisoning [crates/automation/src/server/material_craft_mcp.rs:64-66,88-96](). When initialized via `MaterialCraftMcp::bridge`, methods are forwarded to `BridgeClient`, enforcing strict checks on file system tool limitations (e.g., direct path-based operations like `package.save` are restricted or redirected to UI menu commands) [crates/automation/src/server/material_craft_mcp.rs:68-70,97-110]().

Sources: `crates/automation/src/server/material_craft_mcp.rs:18-110`, `docs/control-protocol.md:5-23`

---

## Tool Definitions and Parameter Schemas

Tools are exposed through `rmcp` macro attributes (`#[tool_router]` and `#[tool]`) [crates/automation/src/server/material_craft_mcp.rs:129-132](). Each tool wraps engine commands or inspection routines, translating results into standardized text or image `CallToolResult` blocks [crates/automation/src/server/material_craft_mcp.rs:24-40]().

```text
Title: "Natural Language to Code Entity Space: Tool Mapping"

graph LR
    NL1["Inspect Session State"] --> Code1["MaterialCraftMcp::session_inspect()\ncrates/automation/src/server/material_craft_mcp.rs"]
    NL2["Run Engine Command"] --> Code2["MaterialCraftMcp::command_run()\ncrates/automation/src/server/material_craft_mcp.rs"]
    NL3["Execute Command Batch"] --> Code3["MaterialCraftMcp::command_batch()\ncrates/automation/src/server/material_craft_mcp.rs"]
    NL4["Synthesize UI Events"] --> Code4["InputParams\ncrates/automation/src/server/parameter/input_params.rs"]
    
    Code1 --> Engine1["Session::inspect()\ncrates/3d/engine"]
    Code2 --> Engine2["authorize_command() / Session::edit\ncrates/automation/src/workspace"]
    Code3 --> Engine3["batch_reply()\ncrates/automation/src/headless"]
    Code4 --> Engine4["ui.input method handler\ndocs/control-protocol.md"]
```

Complex parameters implement the `JsonSchema` trait via the `schemars` crate. For example, `InputParams` provides custom schema generation for synthetic UI event arrays to prevent LLM client compatibility issues (such as rejecting boolean schemas in raw `Vec<Value>` properties) [crates/automation/src/server/parameter/input_params.rs:1-17]().

Key tool categories include:
- **Session & Discovery**: `session_inspect`, `command_list` [crates/automation/src/server/material_craft_mcp.rs:131-140]()
- **Command Execution**: `command_run`, `command_batch` [crates/automation/src/server/material_craft_mcp.rs:142-152]()
- **File & Export Operations**: `package_open`, `package_save`, `bitmap_import`, `outputs_export`, `material_export` [docs/control-protocol.md:38-41]()
- **Rendering & Inspection**: `render`, `ui_inspect` [docs/control-protocol.md:42-43]()

Sources: `crates/automation/src/server/material_craft_mcp.rs:129-369`, `crates/automation/src/server/parameter/input_params.rs:1-17`, `docs/control-protocol.md:31-50`

---

## Bridging and Control Channel Security

When connecting `materialcraft-cli mcp` to a running application instance via `--bridge <port>`, authentication and security are governed by a temporary control token protocol [docs/control-protocol.md:14-23]().

```text
Title: "Control Token Bridging and Authentication Flow"

graph TD
    App["MaterialCraft Desktop App\nmaterialcraft --control <port>"] -->|Writes 256-bit token| TokenFile["<temp>/materialcraft-control-<port>.token\nmode 0600 on Unix"]
    CLI["materialcraft-cli mcp --bridge <port>"] -->|Reads token file| AuthReq["Authentication Request\n{\"method\":\"auth\",\"params\":{\"token\":\"…\"}}\ndocs/control-protocol.md"]
    TokenFile --> AuthReq
    AuthReq -->|Valid within 10s| Connected["Control Channel Active\nUp to 16 concurrent connections\ndocs/control-protocol.md"]
    AuthReq -->|Invalid / Symlink / Malformed| Closed["Connection Closed\n拒绝连接"]
```

The control server binds to `127.0.0.1:<port>` and serves up to 16 simultaneous connections [docs/control-protocol.md:11-22](). The initial message over the TCP socket must be an authentication payload containing the token acquired from either `MATERIALCRAFT_CONTROL_TOKEN` environment variable or the local OS temporary file [docs/control-protocol.md:14-16](). Clients validate that the token file is a regular file, owned by the current user, and lacks group or world permissions before establishing the bridge [docs/control-protocol.md:17-20]().

Sources: `docs/control-protocol.md:11-24`, `crates/automation/src/server/material_craft_mcp.rs:83-125`

---

# Page: JSON-lines RPC and Control Channel

# JSON-lines RPC and Control Channel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/materialcraft/src/control_server.rs](apps/materialcraft/src/control_server.rs)
- [apps/materialcraft/src/control_server.test.rs](apps/materialcraft/src/control_server.test.rs)
- [crates/automation/Cargo.toml](crates/automation/Cargo.toml)
- [crates/automation/src/rpc.rs](crates/automation/src/rpc.rs)
- [crates/automation/src/security.rs](crates/automation/src/security.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/cook.rs](crates/ui-egui/src/cook.rs)
- [crates/ui-egui/src/cook.test.rs](crates/ui-egui/src/cook.test.rs)
- [crates/ui-egui/src/cook_cancellation.test.rs](crates/ui-egui/src/cook_cancellation.test.rs)

</details>



## Purpose and Scope

This page documents the JSON-lines remote procedure call (RPC) system and the control channel used by automation agents to interact with MaterialCraft. MaterialCraft exposes two primary automation interfaces backed by this schema: the running desktop application control server (`materialcraft --control <port>`) and the headless automation server (`materialcraft-cli serve`). Both use line-delimited JSON payloads over loopback TCP sockets or standard I/O, sharing request framing, token authentication protocols, and schema designs.

Sources: [apps/materialcraft/src/control_server.rs:1-7](), [crates/automation/src/rpc.rs:1-14]()

---

## 1. Transports and Connection Management

The control channel architecture handles incoming TCP connections, enforces connection limits, and routes requests to either the main UI thread (when controlling the desktop app) or the background automation engine (when running headless).

```mermaid
graph TD
    Client[""TCPClient""] -->|connection| Listener[""TcpListener""]
    Listener -->|accept| Limiter[""ConnectionLimiter""]
    Limiter -->|permit granted| Worker[""materialcraft-control-client""]
    Worker -->|auth check| Auth[""AuthDeadline""]
    Auth -->|valid token| Stream[""serve""]
    Stream -->|ControlRequest| Channel[""std::sync::mpsc::channel""]
    Channel -->|poll| UI[""MaterialCraftApp""]

    subgraph "apps/materialcraft/src/control_server.rs"
        Listener
        Limiter
        Worker
        Auth
        Stream
    end

    subgraph "crates/ui-egui/src/control.rs"
        Channel
        UI
    end
```
*Figure 1: Control channel connection establishment and message routing from TCP socket to UI thread.*

Sources: [apps/materialcraft/src/control_server.rs:32-88](), [crates/automation/src/security.rs:18-23]()

---

## 2. Token Authentication and Security

To prevent unauthorized local processes from executing commands or extracting window screenshots against a running control port, connections require immediate token authentication.

### Token Discovery and Generation
When a control server binds to a loopback port, it evaluates token sources in the following precedence:
1. The `MATERIALCRAFT_CONTROL_TOKEN` environment variable (`TOKEN_ENV`).
2. A randomly generated 256-bit hex token written to a temporary file via `server_token` in `crates/automation/src/security.rs:66-77`.

On Unix systems, generated token files are placed at `token_file(port)` [crates/automation/src/security.rs:28-30]() and restricted with owner-only permissions (`0o600`) and strict symbolic link verification via `read_token_file` [crates/automation/src/security.rs:98-121]() to prevent cross-user token theft.

### Handshake and Framing
Clients must send an `auth` message within `AUTH_TIMEOUT` (10 seconds) [crates/automation/src/security.rs:22-23] as their first request:
```json
{"method": "auth", "params": {"token": "..."}}
```
Token comparison uses constant-time byte folding via `token_matches` [crates/automation/src/security.rs:129-132]() to mitigate timing attacks. Requests are bounded to `MAX_REQUEST_BYTES` (8 MiB) using `read_bounded_line` [crates/automation/src/security.rs:16-17, 141-157]() to prevent memory exhaustion attacks.

Sources: [apps/materialcraft/src/control_server.rs:23-25](), [crates/automation/src/security.rs:14-132]()

---

## 3. Request and Response Schema

All messages follow a JSON-lines format where each line represents a single JSON object.

### Request Schema
```json
{
  "id": 1,
  "method": "command.run",
  "params": {
    "id": "graph.node.add",
    "params": {"def": "uniform"}
  }
}
```
- `id`: An optional request identifier (integer, string, or `null`) echoed back in the response.
- `method`: A dot-separated namespaced string representing the action.
- `params`: An object containing method-specific parameters.

### Response Schema
Success response:
```json
{
  "id": 1,
  "ok": true,
  "result": {...}
}
```
Error response:
```json
{
  "id": 1,
  "ok": false,
  "error": "error message"
}
```

Sources: [crates/automation/src/rpc.rs:107-126](), [apps/materialcraft/src/control_server.rs:91-96]()

---

## 4. Method Catalog

The control channel implements two method sets depending on whether it drives the headless engine or the running egui application.

### Core Engine and Automation Methods (`materialcraft-cli serve`)
Implemented in `Headless::handle` [crates/automation/src/rpc.rs:61-104]():
- `ping`: Returns `"pong"`.
- `methods`: Returns the list of supported methods (`METHODS`) [crates/automation/src/rpc.rs:15-28].
- `session.inspect`: Serializes package, graphs, nodes, wires, parameters, and cook results.
- `command.list`: Lists available engine commands matching an optional `filter`.
- `command.run`: Executes an engine command programmatically.
- `command.batch`: Executes an array of command steps atomically up to `MAX_BATCH_STEPS` [crates/automation/src/security.rs:24-25].
- `package.open` / `package.save`: File I/O for `.mcraft` packages.
- `outputs.export` / `material.export`: Export nodes and texture outputs.
- `render`: Renders a headless PNG preview using `RenderOptions` [crates/automation/src/rpc.rs:80-97].

### UI and Desktop Control Methods (`materialcraft --control`)
When controlling the live application, additional UI automation methods are available:
- `ui.inspect`: Inspects panel state, window layout, graph camera matrices, and screen-space bounding boxes of nodes and ports.
- `ui.menu.list` / `ui.menu.invoke {id}`: Lists or activates menu items respecting active modal dialog states (`Modality::allows`) [crates/ui-egui/src/control.rs:10-12].
- `ui.set`: Merges configuration fields into `UiState` [crates/ui-egui/src/control.rs:13].
- `ui.input {events}`: Injects synthetic pointer moves, button clicks, scrolling, and key events via `parse_events` [crates/ui-egui/src/control.rs:14, 142-161].
- `ui.screenshot` / `view.screenshot`: Captures base64-encoded PNG snapshots of the entire window or specific viewports [crates/ui-egui/src/control.rs:15-16].

Sources: [crates/automation/src/rpc.rs:15-104](), [crates/ui-egui/src/control.rs:1-17]()

---

## 5. UI Thread Polling and Event Flow

When the desktop control server receives a valid request, it wraps it in a `ControlRequest` struct containing a one-shot channel `Sender<Value>` and pushes it into the application's control receiver queue.

```mermaid
graph TD
    ClientReq[""TCP Client Request""] -->|json line| ControlServer[""control_server::serve""]
    ControlServer -->|ControlRequest| MpscChan[""std::sync::mpsc::channel""]
    MpscChan -->|poll| PollFn[""control::poll""]
    PollFn -->|dispatch| HandleFn[""control::handle""]
    HandleFn -->|ui.screenshot| ScreenQ[""pending_screenshots""]
    ScreenQ -->|request_screenshots| EguiPass[""egui::ViewportCommand::Screenshot""]
    EguiPass -->|PNG encoded| Reply[""Sender::send""]
    Reply -->|response line| ControlServer

    subgraph "apps/materialcraft"
        ControlServer
    end

    subgraph "crates/ui-egui"
        MpscChan
        PollFn
        HandleFn
        ScreenQ
        EguiPass
        Reply
    end
```
*Figure 2: Data flow and execution path for asynchronous control requests processed during the egui frame loop.*

### Polling Implementation
The UI thread polls incoming requests at the beginning of each frame in `control::poll` [crates/ui-egui/src/control.rs:54-68]. 

If a request specifies `ui.screenshot`, it is deferred to the viewport rendering pass via `request_screenshots` [crates/ui-egui/src/control.rs:58-62, 71-89] where `egui::ScreenshotCallback` captures the frame framebuffer, encodes it to PNG using `encode_png` [crates/ui-egui/src/control.rs:91-96], and sends the base64-encoded payload back through the reply channel. Synthetic input events are fed into egui's input queue via `feed_input` during `eframe::App::raw_input_hook` [crates/ui-egui/src/control.rs:99-103].

Sources: [crates/ui-egui/src/control.rs:54-103](), [apps/materialcraft/src/control_server.rs:153-157]()

---

# Page: Headless Sessions, Sandboxing and Budgets

# Headless Sessions, Sandboxing and Budgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/headless.rs](crates/automation/src/headless.rs)
- [crates/automation/src/headless.test.rs](crates/automation/src/headless.test.rs)
- [crates/automation/src/workspace.rs](crates/automation/src/workspace.rs)
- [crates/automation/tests/normal_maps.rs](crates/automation/tests/normal_maps.rs)
- [crates/automation/tests/package_files.rs](crates/automation/tests/package_files.rs)

</details>



The headless backend provides a synchronous, UI-free execution environment via `Headless` in `crates/automation/src/headless.rs`. It encapsulates a material engine `Session`, filesystem capabilities, and optional render scenes, serving as the common execution driver for the Model Context Protocol (MCP) server, JSON-lines RPC `serve` mode, and automation CLI [crates/automation/src/headless.rs:1-1].

---

## 1. Headless Session Architecture

The central coordinator is the `Headless` struct, defined in `crates/automation/src/headless.rs`. It manages the active engine `Session`, file access boundaries via `Filesystem`, and cached rendering context [crates/automation/src/headless.rs:20-25].

```mermaid
graph TD
    A["Headless"] --> B["Session"]
    A --> C["Filesystem"]
    A --> D["Scene"]
    A --> E["Lighting"]
    B --> F["materialcraft_engine"]
    C --> G["AuthorizedWorkspace"]
    C --> H["Filesystem::TrustedLocal"]
    C --> I["Filesystem::Denied"]

    sub5["Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram: Core state of the `Headless` runtime.*
Sources: `crates/automation/src/headless.rs:20-25`

### Command Execution and Batching
Commands are dispatched to the inner session via `Headless::command_run`. If the filesystem mode is untrusted, `Headless` validates the command against security policies using `authorize_command` before invoking `materialcraft_engine::commands::execute_request` [crates/automation/src/headless.rs:100-105]. 

The `Headless::batch` function processes an array of step objects sequentially, returning intermediate results or halting on the first error index [crates/automation/src/headless.rs:108-118].

```mermaid
sequenceDiagram
    participant Caller
    participant Headless as Headless
    participant Workspace as AuthorizedWorkspace
    participant Session as Session

    Caller->>Headless: command_run(id, params)
    alt Untrusted Session
        Headless->>Workspace: authorize_command(id, params)
    end
    Headless->>Session: execute_request(&mut session, id, &params)
    Session-->>Headless: Result<Value, Error>
    Headless-->>Caller: Result<Value, AutomationError>
```
*Diagram: Command execution flow through `Headless::command_run`.*
Sources: `crates/automation/src/headless.rs:100-105`, `crates/automation/src/workspace.rs`

Sources:
- `crates/automation/src/headless.rs:20-25`
- `crates/automation/src/headless.rs:100-118`

---

## 2. Capability-Based Sandboxing and Filesystem Security

File access for automation clients is governed by capability-based security using `cap_std`. The `AuthorizedWorkspace` struct maintains separate read and write directory capabilities (`Option<Arc<Dir>>`), failing closed if an authority is missing [crates/automation/src/workspace.rs:16-21].

### Filesystem Modes
The `Filesystem` enum determines how paths are resolved:
- `Filesystem::Denied`: Rejects all file read and write requests [crates/automation/src/headless.rs:30-30, 75-75].
- `Filesystem::TrustedLocal`: Direct host access with size constraints [crates/automation/src/headless.rs:31-31, 76-76].
- `Filesystem::Workspace(AuthorizedWorkspace)`: Capability-restricted directory access [crates/automation/src/workspace.rs:17-21].

### Path Validation
Before any disk I/O occurs within a workspace, `relative_path` validates untrusted path inputs. It rejects absolute paths, backslashes, parent directory traversal (`..`), empty components, control characters, trailing dots or spaces, and reserved Windows device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`-`COM9`, `LPT1`-`LPT9`) [crates/automation/src/workspace.rs:127-154].

```mermaid
graph TD
    A["relative_path(raw)"] --> B{"Check Empty/Backslash/Absolute"}
    B -->|Invalid| C["Reject Path"]
    B -->|Valid| D{"Check Components / .. / ."}
    D -->|Invalid| C
    D -->|Valid| E{"Check Reserved Device Names"}
    E -->|Matches CON/NUL/etc| C
    E -->|Clean| F["Return PathBuf"]

    sub5["Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram: Path validation checks in `relative_path`.*
Sources: `crates/automation/src/workspace.rs:127-154`

Sources:
- `crates/automation/src/workspace.rs:16-154`
- `crates/automation/src/headless.rs:28-88`

---

## 3. Resource Budgets and Limits

To prevent denial-of-service vulnerabilities via resource exhaustion, headless sessions enforce strict upper bounds on memory allocations and file sizes during automation tasks:

- **Read Size Limit (`MAX_READ_BYTES`)**: Capped at `2 * 1024 * 1024 * 1024` bytes (2 GiB) per read operation to prevent multi-gigabyte allocations from hostile files [crates/automation/src/workspace.rs:13-14].
- **Material Export Size Limit**: Capped at `MAX_EXPORTED_MATERIAL_BYTES` set to 256 MiB [crates/automation/src/headless.rs:18-18].
- **Local Render and PNG Sides**: Bounded by constants like `MAX_LOCAL_RENDER_SIDE` and `MAX_PNG_SIDE` defined in `crates/automation/src/budgets.rs` [crates/automation/src/headless.rs:13-13].

Sources:
- `crates/automation/src/workspace.rs:13-14`
- `crates/automation/src/headless.rs:13-18`

---

## 4. Automation Tests and Integration

Headless session behaviors are verified via integration and unit tests located in `crates/automation/src/headless.test.rs` and `crates/automation/tests/package_files.rs`.

### Key Test Scenarios
- **Trusted Read Boundaries**: Verifies that `read_file` enforces file existence, regular file checks, and size bounds under `Filesystem::TrustedLocal` [crates/automation/src/headless.test.rs:6-26].
- **Undo History Isolation**: Confirms that separate parameter update requests generate distinct undo history records (`Set parameter`) rather than merging unexpectedly [crates/automation/src/headless.test.rs:28-37].
- **Reopening Relative Paths**: Ensures that reopening `.sbs` or `.mcraft` packages via `Headless::open` preserves existing edits and correctly activates document instances [crates/automation/tests/package_files.rs:5-47].

Sources:
- `crates/automation/src/headless.test.rs:1-38`
- `crates/automation/tests/package_files.rs:1-87`

---

# Page: Testing, Build and Release

# Testing, Build and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [crates/ui-egui/src/view2d.rs](crates/ui-egui/src/view2d.rs)
- [crates/ui-egui/tests/snapshot.rs](crates/ui-egui/tests/snapshot.rs)
- [docs/releasing.md](docs/releasing.md)
- [packaging/linux/flatpak-oci.sh](packaging/linux/flatpak-oci.sh)

</details>



This page provides a high-level overview of the quality assurance, cross-platform packaging, and distribution pipelines for MaterialCraft. The system relies on automated UI testing via `egui_kittest` harnesses, multi-platform packaging scripts, and GitHub Actions-driven releases orchestrated through workspace tooling.

For deep technical details, see the child pages:
- [Test Strategy and Snapshot Testing](#9.1)
- [Packaging per Platform](#9.2)
- [Release Process](#9.3)

Sources: [README.md:27-35](), [docs/releasing.md:1-5]()

---

## 9.1 Test Strategy and Snapshot Testing

MaterialCraft utilizes a multi-layered testing strategy encompassing unit tests, engine integration tests, and visual snapshot testing for the user interface. The UI snapshot harness is built on `egui_kittest`, simulating user inputs, pointer actions, and frame stepping to verify rendering outcomes and interaction correctness without manual intervention [crates/ui-egui/tests/snapshot.rs:37-52](). 

Continuous integration workflows handle cross-platform test execution, while code quality and static analysis are enforced via external scanners like SonarCloud [README.md:33](). For details on test harnesses, test suites, and CI pipeline topologies, see [Test Strategy and Snapshot Testing](#9.1).

Sources: [crates/ui-egui/tests/snapshot.rs:37-94](), [README.md:33]()

---

## 9.2 Packaging per Platform

The distribution pipeline targets multiple operating systems and environments, building native desktop packages as well as web builds. Platform-specific packaging logic—such as AppImage, Flatpak, and OCI container layout generation for Linux [packaging/linux/flatpak-oci.sh:1-66](), MSI/ZIP bundles for Windows, DMG bundles for macOS, FreeBSD archives, and WebAssembly packages via Trunk—is encapsulated under the `packaging/` directory [docs/releasing.md:97-109]().

Each packaging script performs smoke tests, verifying that binary entrypoints like `materialcraft` and `materialcraft-cli` execute correctly and report their version strings [docs/releasing.md:110-115](). For complete instructions on platform-specific packaging parameters, icons, and signing setups, see [Packaging per Platform](#9.2).

Sources: [docs/releasing.md:97-115](), [packaging/linux/flatpak-oci.sh:1-39]()

---

## 9.3 Release Process

Releases are managed through workspace versioning commands (`cargo xtask version`) [docs/releasing.md:43-46](), explicit branch promotion to the `release` branch [docs/releasing.md:53-58](), and automated GitHub Actions workflows defined in `.github/workflows/release.yml` [.github/workflows/release.yml:1-11]() [docs/releasing.md:3-4](). 

The release pipeline handles code signing, platform notarization (such as Apple `notarytool` integration and Windows Azure Trusted Signing) [docs/releasing.md:28-31](), artifact creation, and publication of draft GitHub Releases. For step-by-step release manager checklists and secret configurations, see [Release Process](#9.3).

Sources: [.github/workflows/release.yml:1-54](), [docs/releasing.md:3-65]()

---

### Pipeline and Distribution Architecture

```mermaid
graph TD
    subgraph "Workspace & QA"
        A[CargoWorkspace] -->|cargo xtask| B[MaterialCraftApp]
        B -->|egui_kittest Harness| C[snapshot.rs]
    end
    
    subgraph "CI & Release Pipelines"
        D[release.yml] -->|Build & Test| E[Platform Packaging Scripts]
        E -->|packaging/linux/flatpak-oci.sh| F[Flatpak/OCI Container]
        E -->|packaging/macos/package.sh| G[macOS DMG & CLI Zip]
        E -->|packaging/windows/package.ps1| H[Windows MSI & Portable]
    end

    C -.->|Validates UI State| D
    
    classDef default stroke:#000,fill:#fff;
```
Sources: [.github/workflows/release.yml:1-54](), [crates/ui-egui/tests/snapshot.rs:37-52](), [packaging/linux/flatpak-oci.sh:1-40](), [docs/releasing.md:97-109]()

---

# Page: Test Strategy and Snapshot Testing

# Test Strategy and Snapshot Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/sonarcloud.yml](.github/workflows/sonarcloud.yml)
- [crates/engine/tests/it/atomics.rs](crates/engine/tests/it/atomics.rs)
- [crates/engine/tests/it/delete_relink.rs](crates/engine/tests/it/delete_relink.rs)
- [crates/engine/tests/it/function_graph.rs](crates/engine/tests/it/function_graph.rs)
- [crates/engine/tests/it/function_math.rs](crates/engine/tests/it/function_math.rs)
- [crates/engine/tests/it/function_output.rs](crates/engine/tests/it/function_output.rs)
- [crates/formats/src/dds_image.rs](crates/formats/src/dds_image.rs)
- [crates/formats/src/image.rs](crates/formats/src/image.rs)
- [crates/geom/src/mesh.rs](crates/geom/src/mesh.rs)
- [crates/nodes/src/atomic/text.rs](crates/nodes/src/atomic/text.rs)
- [crates/ui-egui/src/material_craft_app.test.rs](crates/ui-egui/src/material_craft_app.test.rs)
- [crates/ui-egui/src/view2d.rs](crates/ui-egui/src/view2d.rs)
- [crates/ui-egui/tests/it/clipboard_shortcuts.rs](crates/ui-egui/tests/it/clipboard_shortcuts.rs)
- [crates/ui-egui/tests/it/main.rs](crates/ui-egui/tests/it/main.rs)
- [crates/ui-egui/tests/snapshot.rs](crates/ui-egui/tests/snapshot.rs)
- [docs/testing-ci.md](docs/testing-ci.md)

</details>



## Purpose and Scope
This page details the testing infrastructure, snapshot suites, engine/UI integration tests, Continuous Integration (CI) workflows, and static analysis configurations for MaterialCraft. The testing strategy combines headless unit tests, `egui_kittest`-driven UI simulations, visual snapshot regression testing, workspace-wide integration tests, and automated quality gates executed via GitHub Actions and SonarCloud.

Sources: `docs/testing-ci.md:1-54()`, `crates/ui-egui/tests/snapshot.rs:1-34()`

---

## 1. Test Harness and `egui_kittest` Integration

UI tests and visual snapshots rely on `egui_kittest` to drive `MaterialCraftApp` instances in a controlled, headless or offscreen GPU environment. The core test harness builder configures window size, scale factor (`pixels_per_point`), and a custom render step function that executes app updates and drawing phases.

```mermaid
graph TD
    subgraph "Natural Language Space: Test Execution & Harness"
        A["Test Script Request"] --> B["Harness Builder"]
    end
    subgraph "Code Entity Space: Harness & App Entities"
        B --> C["Harness<'static, MaterialCraftApp>"]
        C --> D["MaterialCraftApp::headless"]
        C --> E["Harness::builder()"]
        E --> F["Harness::with_size"]
        E --> G["Harness::wgpu()"]
        C --> H["settle(h: &mut Harness, frames: usize)"]
        H --> I["h.step()"]
    end
    C --> J["egui_kittest::Harness"]
```
*Diagram 1: Bridging harness configuration concepts to `egui_kittest` and `MaterialCraftApp` code entities.*

Sources: `crates/ui-egui/tests/snapshot.rs:37-60()`, `crates/ui-egui/tests/it/clipboard_shortcuts.rs:1-27()`

The harness initialization helper configures a wgpu-backed or pure software context depending on whether visual pixel regression is requested:

```rust
fn harness(app: MaterialCraftApp, w: f32, h: f32) -> Harness<'static, MaterialCraftApp> {
    Harness::builder().with_size(vec2(w, h)).with_pixels_per_point(1.0).wgpu().build_ui_state(
        |ui, app: &mut MaterialCraftApp| {
            app.step(&ui.ctx().clone());
            app.draw(ui);
        },
        app,
    )
}
```

To allow asynchronous background tasks (such as node graph cooking, texture uploads, and shader precompilation) to complete before asserting UI states or rendering snapshots, tests invoke the `settle` loop:

```rust
fn settle(h: &mut Harness<'static, MaterialCraftApp>, frames: usize) {
    for _ in 0..frames {
        h.step();
        std::thread::sleep(Duration::from_millis(25));
    }
}
```

Sources: `crates/ui-egui/tests/snapshot.rs:34-60()`

---

## 2. Snapshot Suites and Visual Regression Testing

Visual regression tests are organized under `crates/ui-egui/tests/snapshot/` and integrated through `crates/ui-egui/tests/snapshot.rs`. These tests simulate complex user workflows—such as dragging nodes between packages, editing parameters, interacting with menus, and opening embedded graphs—and compare or save output frames.

```mermaid
graph TD
    subgraph "Natural Language Space: Snapshot Pipeline"
        A["Workflow Execution"] --> B["Settle Background Tasks"]
        B --> C["Render Frame Buffer"]
        C --> D["Save Artifact (.png)"]
    end
    subgraph "Code Entity Space: Snapshot Implementation"
        A --> E["explorer_drags_a_linked_graph_between_open_packages"]
        B --> F["settle(&mut harness, frames)"]
        C --> G["h.render()"]
        D --> H["save(&mut harness, dir, name)"]
        H --> I["img.save(dir.join(...))"]
    end
```
*Diagram 2: Flow of visual regression test execution from user flow simulation to PNG artifact generation.*

Sources: `crates/ui-egui/tests/snapshot.rs:62-153()`

Because pixel-based snapshot suites require an active GPU context or compatible headless wgpu setup, tests that render frames are marked with `#[ignore]` attributes specifying that they require an offscreen GPU and must be invoked explicitly:

```rust
#[test]
#[ignore = "requires an offscreen GPU; run explicitly with --ignored"]
fn explorer_drags_a_linked_graph_between_open_packages() {
    // ...
}
```

Sources: `crates/ui-egui/tests/snapshot.rs:96-98()`, `crates/ui-egui/tests/it/clipboard_shortcuts.rs:172-181()`

---

## 3. Engine and UI Integration Tests

To minimize compilation overhead across large dependency trees, integration tests for both the engine and UI crates share a single test executable (`it`) per crate rather than compiling separate binaries for every test file.

| Test Category | Path / Module | Execution Command Example | Purpose |
| :--- | :--- | :--- | :--- |
| **Engine Integration** | `crates/engine/tests/it/` | `cargo test -p materialcraft-engine --test it graph_edit::` | Tests core document model, cooking, and commands. |
| **UI Integration** | `crates/ui-egui/tests/it/` | `cargo test -p materialcraft-ui-egui --test it` | Tests UI shortcuts, dialogs, clipboard events, and panels. |
| **Snapshot Suite** | `crates/ui-egui/tests/snapshot.rs` | `cargo test -p materialcraft-ui-egui --test snapshot -- --ignored` | Renders and validates complex UI visual states. |

Sources: `docs/testing-ci.md:1-13()`, `crates/ui-egui/tests/it/main.rs:1-17()`

For optimized local verification without paying the penalty of cross-crate LTO, developers use the custom `verify` Cargo profile defined in the workspace:

```sh
cargo test --workspace --profile verify
```

The `verify` profile inherits release optimizations while restricting codegen units to 16 and disabling full LTO, preserving thin LTO within individual crates.

Sources: `docs/testing-ci.md:15-39()`

---

## 4. CI Workflows and Quality Gates

Automated quality gates are enforced on every push and pull request through GitHub Actions workflows. The main CI configuration (`.github/workflows/ci.yml`) delegates core validation to the shared reusable workflow located in `storytold/craft-common-actions`.

```mermaid
graph TD
    subgraph "Natural Language Space: CI Workflow Orchestration"
        A["Pull Request / Push to main"] --> B["GitHub Actions Runner"]
        B --> C["Execute cargo xtask ci"]
    end
    subgraph "Code Entity Space: Workflow & Gate Entities"
        B --> D[".github/workflows/ci.yml"]
        D --> E["uses: storytold/craft-common-actions/.github/workflows/gate.yml@main"]
        C --> F["cargo test --workspace"]
        C --> G["cargo xtask layers"]
    end
```
*Diagram 3: Mapping of CI trigger events to shared workflow and task runner code entities.*

Sources: `.github/workflows/ci.yml:1-32()`, `docs/testing-ci.md:48-54()`

The validation pipeline enforces checks in a strict sequence to reject structural and formatting errors early:
1. **Layering validation** (`cargo xtask layers`) — Ensures L0–L5 crate dependency boundaries are respected.
2. **Formatting & Clippy** — Enforces code style guidelines and lint cleanliness.
3. **Workspace Tests & Doctests** — Executes `cargo test` across all workspace members (excluding nextest-specific wrappers).
4. **Wasm Checks** — Verifies isolated WebAssembly compilation targets.

Sources: `docs/testing-ci.md:48-54()`

---

## 5. SonarCloud Analysis

Static code quality analysis and security vulnerability scanning are integrated via the SonarCloud GitHub Actions workflow.

```yaml
name: SonarCloud

on:
  push:
    branches: [main]
  pull_request:
    types: [opened, synchronize, reopened]
```

The workflow runs asynchronously on pull requests and pushes to `main`, pulling inherited secrets to publish coverage reports and code smell metrics to the SonarCloud dashboard.

Sources: `.github/workflows/sonarcloud.yml:1-20()`

---

# Page: Packaging per Platform

# Packaging per Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/tests/flatpak_updates.rs](crates/ui-egui/tests/flatpak_updates.rs)
- [packaging/env.sh](packaging/env.sh)
- [packaging/freebsd/package.sh](packaging/freebsd/package.sh)
- [packaging/icons.sh](packaging/icons.sh)
- [packaging/linux/AppRun](packaging/linux/AppRun)
- [packaging/linux/apprun-test.sh](packaging/linux/apprun-test.sh)
- [packaging/linux/flatpak-bundle.sh](packaging/linux/flatpak-bundle.sh)
- [packaging/linux/flatpak/ai.storyteller.MaterialCraft.bundle.yml](packaging/linux/flatpak/ai.storyteller.MaterialCraft.bundle.yml)
- [packaging/linux/flatpak/ai.storyteller.MaterialCraft.yml](packaging/linux/flatpak/ai.storyteller.MaterialCraft.yml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/linux/postinst.sh](packaging/linux/postinst.sh)
- [packaging/macos/import-cert.sh](packaging/macos/import-cert.sh)
- [packaging/macos/package.sh](packaging/macos/package.sh)
- [packaging/macos/verify.sh](packaging/macos/verify.sh)
- [packaging/web/package.sh](packaging/web/package.sh)

</details>



The purpose and scope of this section cover the cross-platform distribution pipelines, release bundling scripts, signing, notarization, and asset management for MaterialCraft. The build scripts orchestrate compilation via Cargo, staging of Filesystem Hierarchy Standard (FHS) or platform-specific bundles (`.AppImage`, `.flatpak`, `.dmg`, `.deb`, `.rpm`, `.zip`), code signing, security validation, and web compilation via Trunk.

Sources: `packaging/env.sh:1-12`, `packaging/linux/package.sh:1-16`, `packaging/macos/package.sh:1-15`

---

## 1. Environment Setup and Shared Utilities

All packaging entrypoints source `packaging/env.sh` to initialize global configuration variables (`ROOT`, `VERSION`, `DIST`, `CARGO_TARGET_DIR`, build SHA, and UTC build date) [packaging/env.sh:12-41()]. The version string is dynamically extracted from `[workspace.package] version` in the root `Cargo.toml` using `workspace_version()` [packaging/env.sh:15-28()].

Shared helper functions include `warn()` for cross-platform stderr or GitHub Actions annotation logging, and `copy_docs()` which packages licensing files, notices, and embedded font attribution notices [packaging/env.sh:43-59()].

```mermaid
title "Packaging Environment Flow"
graph TD
    A["EnvScript[packaging/env.sh]"] --> B["ReadCargo[workspace_version]"]
    B --> C["SetVars[VERSION, DIST, ROOT]"]
    C --> D["ExportEnv[CARGO_TARGET_DIR, SHA, DATE]"]
    D --> E["CopyDocs[copy_docs]"]
```
Sources: `packaging/env.sh:1-60`

---

## 2. Linux Distribution Pipeline

Linux packaging supports multiple distribution formats via `packaging/linux/package.sh`, including FHS tarballs, `.deb`, `.rpm`, and AppImages [packaging/linux/package.sh:1-137()]. 

### FHS Staging and Validation
Binaries for `materialcraft` and `materialcraft-cli` are built in release mode with `--locked`, stripped of symbol tables where appropriate, and staged into an FHS tree (`/usr/bin`, `/usr/share/applications`, `/usr/share/mime/packages`, `/usr/share/metainfo`, and `/usr/share/icons`) [packaging/linux/package.sh:45-66()]. Optional validations are performed using `desktop-file-validate` and `appstreamcli validate` [packaging/linux/package.sh:67-72()].

### AppImages and Desktop Integration (`AppRun`)
AppImages are generated using `appimagetool` with embedded update information (`gh-releases-zsync`) [packaging/linux/package.sh:112-137()]. The custom `AppRun` script handles desktop integration dynamically: it installs or updates the host `.desktop` entry and icons into `$XDG_DATA_HOME` on launch so that Wayland compositors map the window `app_id` correctly, while remaining fully idempotent and fallback-safe against unwritable home directories [packaging/linux/apprun-test.sh:1-99()].

### Flatpak Bundles and OCI Export
Flatpak distribution uses two manifests:
1. `ai.storyteller.MaterialCraft.yml` for source-based builds (Flathub submission with vendored cargo sources via `flatpak-cargo-generator.py`) [packaging/linux/flatpak/ai.storyteller.MaterialCraft.yml:1-70()].
2. `ai.storyteller.MaterialCraft.bundle.yml` for single-file release bundles (`.flatpak`) that repackage prebuilt release tarballs for rapid artifact generation [packaging/linux/flatpak/ai.storyteller.MaterialCraft.bundle.yml:1-53()].

Integration tests in `crates/ui-egui/tests/flatpak_updates.rs` verify that sandbox finish arguments match across both manifests, checking required capabilities such as `--share=network`, `--talk-name=org.freedesktop.Flatpak`, and read-only version mounts [crates/ui-egui/tests/flatpak_updates.rs:1-28()].

```mermaid
title "Linux Packaging & AppRun Flow"
CodeEntitySpace -->|Invokes| B["PackageScript[packaging/linux/package.sh]"]
B -->|Builds| C["CargoBinary[materialcraft, materialcraft-cli]"]
C -->|Stages FHS| D["FHSTree[/usr/bin, /usr/share]"]
D -->|Bundles via AppImageTool| E["AppImage[.AppImage/.zsync]"]
D -->|Bundles via FlatpakBuilder| F["FlatpakBundle[.flatpak]"]
G["AppRun[packaging/linux/AppRun]"] -->|Writes Desktop Entry| H["XDGDataHome[$XDG_DATA_HOME/applications]"]
```
Sources: `packaging/linux/package.sh:1-137`, `packaging/linux/flatpak-bundle.sh:1-94`, `packaging/linux/flatpak/ai.storyteller.MaterialCraft.yml:1-70`, `packaging/linux/flatpak/ai.storyteller.MaterialCraft.bundle.yml:1-53`, `packaging/linux/apprun-test.sh:1-99`, `crates/ui-egui/tests/flatpak_updates.rs:1-28`

---

## 3. macOS Signing, Notarization, and Verification

macOS packaging (`packaging/macos/package.sh`) handles universal or architecture-specific binary compilation (`aarch64-apple-darwin`, `x86_64-apple-darwin`), fat-binary creation via `lipo`, application bundle assembly (`MaterialCraft.app`), DMG disk image creation, and headless CLI zip archives [packaging/macos/package.sh:1-157()].

### Certificate Importing and Signing
In CI environments, `packaging/macos/import-cert.sh` decodes base64-encoded `.p12` certificates into a temporary keychain, sets key partitions, and exports `MACOS_SIGN_IDENTITY` and `MACOS_KEYCHAIN` [packaging/macos/import-cert.sh:1-51()]. 

During packaging, code is signed inside-out: nested executables and frameworks are signed prior to the outer application bundle using the hardened runtime (`--options runtime`), secure timestamps, and custom entitlements (`entitlements.plist`) [packaging/macos/package.sh:114-118()].

### Notarization and Verification
When Apple Developer credentials (`APPLE_ID`, `APPLE_PASSWORD`, `APPLE_TEAM_ID`) are present, artifacts are submitted via `xcrun notarytool submit`, stapled with `xcrun stapler staple`, and validated via `spctl` assessment [packaging/macos/package.sh:83-98(), 120-126(), 142-147()]. 

The `packaging/macos/verify.sh` script tests signed artifacts identically to user download behavior, checking Mach-O arch slices, hardened runtime flags, Developer ID authorities, secure timestamps, and Gatekeeper assessment states [packaging/macos/verify.sh:1-150()].

```mermaid
title "macOS Packaging and Signing Pipeline"
CodeEntitySpace -->|Runs| A["PackageScript[packaging/macos/package.sh]"]
A -->|Compiles Target Slices| B["FatBinary[lipo -create]"]
B -->|Assembles Bundle| C["AppBundle[MaterialCraft.app]"]
C -->|Inner/Outer Signing| D["CodeSign[codesign --options runtime]"]
D -->|Notarization Service| E["NotaryTool[xcrun notarytool submit]"]
E -->|Ticket Stapling| F["Stapler[xcrun stapler staple]"]
F -->|Verification Suite| G["VerifyScript[packaging/macos/verify.sh]"]
```
Sources: `packaging/macos/package.sh:1-157`, `packaging/macos/verify.sh:1-150`, `packaging/macos/import-cert.sh:1-51`

---

## 4. FreeBSD and Windows Packaging

### FreeBSD Packaging
FreeBSD builds (`packaging/freebsd/package.sh`) construct a `/usr/local`-style directory tree containing binaries, freedesktop desktop entries, MIME XML database files, metainfo XML, and documentation [packaging/freebsd/package.sh:1-111()]. It supports a `--dry-run` flag that stages trees from stub binaries to validate layout correctness on non-FreeBSD operating systems [packaging/freebsd/package.sh:22-26(), 67-76()].

### Windows Packaging
Windows distributions pack the compiled release binaries (`materialcraft.exe`, `materialcraft-cli.exe`), DLL dependencies, and application assets into zip archives or installer structures matching standard Windows layout conventions.

Sources: `packaging/freebsd/package.sh:1-111`

---

## 5. Web Packaging and Wasm Budgets

Browser packaging (`packaging/web/package.sh`) drives Trunk to compile the `materialcraft-web` crate targeting `wasm32-unknown-unknown` [packaging/web/package.sh:1-17()].

### Validation and Size Gates
The script verifies that generated HTML assets do not contain root-absolute URLs (ensuring correct operation under arbitrary sub-path prefixes) [packaging/web/package.sh:21-25()]. 

To prevent regressions that breach CDN or cloud hosting limits (such as Cloudflare Pages/Workers' 25 MiB single-file limit), an explicit size gate enforces a maximum WebAssembly binary size threshold of 24 MiB (`MAX_WASM_BYTES`), failing the build if exceeded [packaging/web/package.sh:27-41()]. Sample server configuration files (`_headers`, `.htaccess`, and hosting documentation) are bundled alongside the site artifacts into `materialcraft-web-<version>.zip` [packaging/web/package.sh:49-56()].

```mermaid
title "Web Packaging Pipeline"
CodeEntitySpace -->|Trunk Build| A["Trunk[apps/materialcraft-web]"]
A -->|Output Site| B["SiteDir[dist/web]"]
B -->|Checks Relative Paths| C["URLValidation[grep -Eq src|href]"]
C -->|Enforces File Limits| D["SizeGate[max 24 MiB .wasm check]"]
D -->|Bundles Assets| E["WebArchive[materialcraft-web-<version>.zip]"]
```
Sources: `packaging/web/package.sh:1-57`

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [docs/releasing.md](docs/releasing.md)
- [packaging/linux/flatpak-oci.sh](packaging/linux/flatpak-oci.sh)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



The release infrastructure of MaterialCraft manages versioning, branch promotion, automated signing, and multi-platform packaging for desktop (macOS, Windows, Linux, FreeBSD) and web targets. It relies on a combination of workspace automation tasks (`xtask`), workflow definitions in GitHub Actions, and reusable actions provided by the ArtCraft organization.

## Workspace Versioning via `xtask`

Version management for MaterialCraft is driven by the workspace-level utility binary implemented in `xtask`. The entrypoint `xtask/src/main.rs` defines the `version` command and dispatches it to workspace metadata handlers [xtask/src/main.rs:19]().

The workspace version is kept as a single source of truth within the root `Cargo.toml` under `[workspace.package]`. To inspect or update the version prior to a release, maintainers execute cargo xtask commands:

```sh
cargo xtask version                 # prints the current version
cargo xtask version set 0.2.0       # or 0.2.0-rc.1 for a pre-release
```

Execution of `cargo xtask version set` rewrites the workspace version entry in the root `Cargo.toml` and updates `Cargo.lock` [docs/releasing.md:48](). 

```mermaid
graph TD
  "Developer" -->|"cargo xtask version set"| XT["xtask/src/main.rs"]
  XT -->|"updates version"| CT["Cargo.toml"]
  XT -->|"refreshes"| CL["Cargo.lock"]
```
*Sources: [.github/workflows/release.yml:38](), [xtask/src/main.rs:19](), [docs/releasing.md:48]()感恩*

## Release Branch Promotion and Workflow Triggers

Releases are executed by promoting code from the development branch (`main`) to the designated `release` branch. Pushing or fast-forwarding the `release` branch activates the release pipeline defined in `.github/workflows/release.yml` [.github/workflows/release.yml:8]().

The workflow supports three trigger vectors:
1. **Scheduled Dry Runs**: A nightly cron job (`12 2 * * *`) runs a release dry run on `main` to catch release-only compilation or packaging regressions early [.github/workflows/release.yml:6-7]().
2. **Branch Promotion**: Pushes to the `release` branch initiate full production builds, code signing, and draft release generation [.github/workflows/release.yml:8-9]().
3. **Workflow Dispatch**: Manual dispatches permit version overrides or test builds via input parameters [.github/workflows/release.yml:10-15]().

```mermaid
graph TD
  M["main branch"] -->|"nightly cron or manual push"| R["release branch"]
  R -->|"triggers"| GHW[".github/workflows/release.yml"]
  GHW -->|"uses"| CCA["storytold/craft-common-actions/.github/workflows/release.yml@main"]
```
*Sources: [.github/workflows/release.yml:3-15](), [docs/releasing.md:53-58]()*

## GitHub Actions Release Architecture

The core release workflow [.github/workflows/release.yml]() uses the organization-wide reusable workflow template located at `storytold/craft-common-actions/.github/workflows/release.yml@main` [.github/workflows/release.yml:31](). 

The job configuration explicitly scopes permissions to require `contents: write` and `packages: write` [.github/workflows/release.yml:27-29](). Concurrency groups are established to prevent overlapping runs on the same reference [github/workflows/release.yml:21-24]().

| Parameter / Input | Value | Description |
|---|---|---|
| `app-name` | `materialcraft` | Slug identifier for the application binaries |
| `app-title` | `MaterialCraft` | Human-readable title for release assets |
| `craft-fonts-ref` | `3d9ab3a132ed0eff457e424226a435a901da30d3` | Reference commit hash for bundled typography |
| `web-craft-fonts` | `true` | Enables font embedding for WebAssembly targets |

*Sources: [.github/workflows/release.yml:31-38]() *

## Signing Secrets and Environment Protection

Production releases require cryptographic signing and notarization credentials. To protect these materials, GitHub Actions restricts them to the protected `release` environment, which requires deployment branch rules limiting execution strictly to the `release` branch [docs/releasing.md:14-19]().

Secrets are injected into platform-specific packaging jobs via environment variables:
* **macOS Notarization & Signing**: `APPLE_CERTIFICATE`, `APPLE_CERTIFICATE_PASSWORD`, `KEYCHAIN_PASSWORD`, `APPLE_ID`, `APPLE_PASSWORD`, `APPLE_TEAM_ID` [.github/workflows/release.yml:40-45]()
* **Windows Code Signing**: Azure Trusted Signing credentials (`AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET`, `AZURE_SIGNING_ENDPOINT`, `AZURE_SIGNING_ACCOUNT`, `AZURE_CERT_PROFILE`) or legacy `.pfx` files (`WINDOWS_CERTIFICATE`, `WINDOWS_CERTIFICATE_PASSWORD`) [.github/workflows/release.yml:46-53]()
* **Linux Packages**: `LINUX_SIGNING_KEY` [.github/workflows/release.yml:54]()

*Sources: [.github/workflows/release.yml:40-54](), [docs/releasing.md:19-32]() *

## Artifact Publication and Packaging Scripts

The release process compiles and packages binaries into `dist/release/` [docs/releasing.md:99]() utilizing scripts located in the `packaging/` directory. Each desktop build bundles both the interactive GUI binary (`materialcraft`) and the automation CLI (`materialcraft-cli`) [docs/releasing.md:110]().

Container and OCI layouts for Linux distributions are handled by packaging scripts such as `packaging/linux/flatpak-oci.sh`, which invokes `flatpak-bundle.sh` and pushes OCI artifacts to the GitHub Container Registry (GHCR) using `skopeo` [packaging/linux/flatpak-oci.sh:39-57]().

```mermaid
graph LR
  PS["packaging/linux/flatpak-oci.sh"] -->|"calls"| FB["packaging/linux/flatpak-bundle.sh"]
  FB -->|"generates layout"| OCI["dist/materialcraft-version-linux-arch-oci"]
  OCI -->|"skopeo copy"| GHCR["ghcr.io/storytold/materialcraft"]
```
*Sources: [packaging/linux/flatpak-oci.sh:39-65](), [docs/releasing.md:99-108]() *

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/graph.rs](crates/core/src/graph.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/engine/src/file_cmds.rs](crates/engine/src/file_cmds.rs)
- [crates/engine/src/material_cmds.rs](crates/engine/src/material_cmds.rs)
- [crates/engine/src/node_cmds.rs](crates/engine/src/node_cmds.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/src/view_cmds.rs](crates/engine/src/view_cmds.rs)
- [crates/engine/src/wire_cmds.rs](crates/engine/src/wire_cmds.rs)
- [crates/engine/tests/session.rs](crates/engine/tests/session.rs)
- [crates/eval/src/lib.rs](crates/eval/src/lib.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/preview.rs](crates/render/src/preview.rs)
- [crates/ui-egui/src/view3d.rs](crates/ui-egui/src/view3d.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)
- [docs/wires-and-alpha.md](docs/wires-and-alpha.md)

</details>



This page provides technical definitions and code pointers for core terms, data structures, evaluation concepts, and architectural patterns specific to MaterialCraft.

## Architectural and Workspace Terms

### Layers L0–L5
MaterialCraft is organized into a strict layered Cargo workspace crate architecture enforced by `cargo xtask layers` (`docs/architecture.md:5`). Lower layers cannot depend on higher layers, and everything below the UI (`ui-egui`) is pure Rust compatible with `wasm32-unknown-unknown` (`docs/architecture.md:6`).
* **L0 (`core`, `image`, `geom`)**: Document data models (`Package`, `Graph`, `Node`), copy-on-write image planes (`Image`), and 3D geometry primitives and BVH (`docs/architecture.md:10-14`).
* **L1 (`nodes`)**: Atomic node definitions, function operations, and pattern generators (`docs/architecture.md:15`).
* **L2 (`eval`, `formats`)**: Topological graph evaluation engine (`cook`), caching, and serialization codecs for `.sbs`, `.mcraft`, and `.mcmat` (`docs/architecture.md:17-21`).
* **L3 (`engine`, `render`)**: Session state management, undo history, command dispatch, and CPU ray-tracing renderer (`docs/architecture.md:22-26`).
* **L4 (`automation`)**: MCP server, JSON-lines RPC transport, and workspace sandboxing (`docs/architecture.md:27`).
* **L5 (`ui-egui`)**: The egui shell, graph canvas editors, and panel layout (`docs/architecture.md:28-29`).

Sources: `docs/architecture.md:5-31`

---

## Evaluation and Cooking Engine

### Cook / `cook`
The pure evaluation function that processes a graph from its topological inputs to generate computed `Image` outputs for each node (`docs/architecture.md:33-37`). Executed via `materialcraft_eval::cook` (`crates/eval/src/lib.rs:29`).

### `CookContext`
The runtime context structure passed into node evaluation functions (`fn(&CookContext) -> Result<Vec<Image>, String>`). It carries the output image size, evaluation seed, tiling configuration, input images by port index, resolved parameters, resource decoders, and exposed graph values (`docs/architecture.md:35-37`).

### Cooker / Background Cooking
The asynchronous worker thread architecture in the desktop UI (`crates/ui-egui/src/cook.rs`) that executes cooks on a package snapshot so the main egui UI thread remains responsive, drawing the last known cached results until fresh frames land (`docs/architecture.md:65-66`).

### Harness / Settle
* **Test Harness**: Automated UI testing infrastructure driven by `egui_kittest` (`docs/target-app-parity.md:36`).
* **View Settle (`SETTLE`)**: A timing threshold (e.g., `SETTLE = 0.15` seconds) where camera movement or window resize events must rest before triggering an expensive background full-quality 3D render job (`crates/ui-egui/src/view3d.rs:28-29`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    A["Graph Cook"] --> B["View Settle Delay"]
    B --> C["Background Cooker"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    D["materialcraft_eval::cook"] --> E["crates/eval/src/graph_execution.rs"]
    F["View3dState::busy()"] --> G["crates/ui-egui/src/view3d.rs:87-90"]
    H["Cache"] --> I["materialcraft_eval::Cache"]
    end

    A -.-> D
    B -.-> F
    C -.-> H
```
Sources: `docs/architecture.md:33-66`, `crates/eval/src/lib.rs:29`, `crates/ui-egui/src/view3d.rs:28-29`

---

## Document Model and Session Management

### `Session`
The central state container for an active editing context, housing open documents, active graphs, view states (`View2d`, `View3d`), undo history, and the shared evaluation cache (`crates/engine/src/session.rs:118-168`).

### `Snapshot`
A serializable representation of package structural state captured before edits occur, utilized by `DocumentHistory` to implement undo and redo transaction boundaries (`crates/engine/src/snapshot.rs`, `crates/engine/src/session.rs:165`).

### Base Parameters vs. Exposed Parameters
* **Base Parameters**: Internal configuration values defined directly on a node definition (e.g., blur intensity, levels low/high) (`crates/engine/tests/session.rs:29-33`).
* **Exposed Parameters (`ExposedParameter`)**: Graph-level public inputs that can be bound to arbitrary node parameters across the graph, enabling reusable materials and presets (`docs/architecture.md:10`, `crates/engine/tests/session.rs:65-67`).

### ComponentUsage
Identifiers defining the material channel semantics of graph outputs (e.g., `baseColor`, `normal`, `roughness`, `metallic`, `height`, `ao`, `emissive`, `opacity`) used when packing portable materials (`crates/core/src/lib.rs`, `crates/engine/src/material_cmds.rs:6`).

### Dot Reroute
A lightweight structural node type (`dot`) used on the graph canvas to route bezier connection wires cleanly around obstacles without introducing evaluation overhead (`docs/target-app-parity.md:28`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    A["Active Session"] --> B["Snapshot Undo"]
    C["Exposed Inputs"] --> D["Node Base Parameters"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    E["materialcraft_engine::Session"] --> F["crates/engine/src/session.rs:118-168"]
    G["materialcraft_engine::Snapshot"] --> H["crates/engine/src/snapshot.rs"]
    I["ExposedParameter"] --> J["crates/core/src/lib.rs"]
    end

    A -.-> E
    B -.-> G
    C -.-> I
```
Sources: `crates/engine/src/session.rs:118-168`, `crates/engine/tests/session.rs:29-67`, `crates/core/src/lib.rs`

---

## Graphs, Functions, and Patterns

### FX-Map
An advanced atomic pattern generation node supporting grid, quadtree, and scatter modes with per-instance pseudo-randomness and nested pattern generators (`docs/target-app-parity.md:29`).

### FunctionGraphTarget
The execution scope target identifying the calling context (e.g., pixel processor vs. standard function graph) when evaluating function graphs and variable lookups (`docs/control-protocol.md:88`, `docs/architecture.md:48-50`).

Sources: `docs/architecture.md:48-50`, `docs/control-protocol.md:88`, `docs/target-app-parity.md:29`

---

## File Formats

### `.sbs`
Substance XML/text package format representing graphs, nodes, connections, and exposed parameters, parsed and serialized by `materialcraft_formats::sbs` (`docs/architecture.md:20`, `crates/engine/src/material_cmds.rs:114`).

### `.mcraft`
The native MaterialCraft project container archive (a ZIP structure) bundling package data and embedded binary resources (bitmaps) (`docs/architecture.md:20`, `docs/target-app-parity.md:35`).

### `.mcmat`
A portable compiled material file export containing baked texture maps (`maps/*.png`), exposed parameters, presets, input manifests, and source package blobs designed for consumption by TextureCraft (`docs/target-app-parity.md:35`, `crates/engine/src/material_cmds.rs:58-116`).

Sources: `docs/architecture.md:20`, `docs/target-app-parity.md:35`, `crates/engine/src/material_cmds.rs:58-116`

---

## Rendering, Geometry, and UI

### Relief Displacement
A rendering technique where the graph's `height` output map subdivides and displaces actual mesh geometry vertices along their normals in the 3D preview viewport (`crates/render/src/preview.rs:87-137`).

### BVH (Bounding Volume Hierarchy)
A spatial acceleration structure built over triangle meshes (`Bvh::new`) to enable high-performance ray casting and intersection tests in the CPU ray tracing renderer (`crates/render/src/preview.rs:67-74`, `crates/geom`).

### Modality
UI execution states where active popups, prompt dialogs, file pickers, or unsaved-changes alerts block background menu actions and command dispatch (`docs/control-protocol.md:44`).

### INBOX
The workspace drag-and-drop ingestion mechanism for importing external assets, bitmaps, and archives directly into the application canvas (`docs/architecture.md:29`).

Sources: `docs/architecture.md:29`, `docs/control-protocol.md:44`, `crates/render/src/preview.rs:67-137`

---

## Automation and Control

### MCP (Model Context Protocol)
An rmcp-based automation server layer (`materialcraft-cli mcp`) exposing engine commands and parameter schemas to external agent drivers (`docs/control-protocol.md:7-9`, `docs/architecture.md:27`).

### Control Token
A security token (`MATERIALCRAFT_CONTROL_TOKEN` or generated via `<temp>/materialcraft-control-<port>.token` with `0600` permissions) required to authenticate TCP/JSON-lines control channel connections on `--control <port>` (`docs/control-protocol.md:14-19`).

Sources: `docs/control-protocol.md:7-23`, `docs/architecture.md:27`