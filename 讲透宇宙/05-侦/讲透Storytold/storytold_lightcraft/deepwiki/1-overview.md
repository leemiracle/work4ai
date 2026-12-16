<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/lightcraft · page 1 Overview · fetched 2026-11-16 -->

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

