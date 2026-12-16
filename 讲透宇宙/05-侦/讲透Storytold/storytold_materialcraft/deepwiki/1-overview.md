<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/materialcraft · page 1 Overview · fetched 2026-11-16 -->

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

