<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [apps/effectcraft/Cargo.toml](apps/effectcraft/Cargo.toml)
- [apps/effectcraft/src/launch_guard.rs](apps/effectcraft/src/launch_guard.rs)
- [apps/effectcraft/src/main.rs](apps/effectcraft/src/main.rs)
- [apps/effectcraft/src/window.rs](apps/effectcraft/src/window.rs)
- [crates/engine/src/commands/vpe.rs](crates/engine/src/commands/vpe.rs)
- [docs/architecture.md](docs/architecture.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



EffectCraft is an open-source, pure-Rust motion graphics and visual effects compositor designed as a clean-room reimplementation of Adobe After Effects [README.md:11-15](). It provides a robust, session-driven core that powers multiple frontends—including a native desktop application, a command-line tool, a WebAssembly browser target, and an MCP automation server [docs/architecture.md:3-5](). 

Sources: `README.md:11-15`, `docs/architecture.md:3-5`

---

## High-Level Architecture and Frontends

The architecture separates the rendering and document engine from user interface concerns [docs/architecture.md:3-5](). The core engine maintains the project state, command registry, and undo history, remaining completely decoupled from specific presentation layers [docs/architecture.md:3-5](). Multiple frontends—such as `effectcraft` (desktop GUI), `effectcraft-cli` (command-line operations), `effectcraft-web` (browser runtime), and `automation` (MCP server)—all drive the underlying `Session` through uniform command execution paths [docs/architecture.md:46-48]().

```mermaid
graph TD
    subgraph "Frontends (L5-L6)"
        Desktop["apps/effectcraft (Desktop App)"]
        CLI["apps/effectcraft-cli (CLI Tool)"]
        Web["apps/effectcraft-web (Wasm App)"]
        MCP["crates/automation (MCP Server)"]
    end

    subgraph "Host & Engine Layer (L4)"
        Host["crates/host"]
        Engine["crates/engine (Session & Commands)"]
    end

    subgraph "Core Rendering & Project (L0-L3)"
        Render["crates/render"]
        Project["crates/project"]
        Gpu["crates/gpu"]
    end

    Desktop --> Host
    CLI --> Engine
    Web --> Host
    MCP --> Engine
    Host --> Engine
    Engine --> Project
    Engine --> Render
    Render --> Gpu
```
*Figure 1: High-level architectural data flow from frontends down to the engine and rendering layers.*

Sources: `docs/architecture.md:3-48`, `xtask/src/main.rs:55-60`

---

## Layered Crate Stack (L0–L6)

The workspace is organized into a strict downward-only dependency hierarchy spanning layers L0 through L6 [docs/architecture.md:9-12](). Lower layers contain foundational math, time models, and pure codecs, while upper layers handle project logic, rendering, scripting, and application frontends [docs/architecture.md:14-49](). Dependency rules are programmatically enforced by `cargo xtask layers` to prevent upward or unauthorized cross-layer leakage [xtask/src/main.rs:123-153]().

```mermaid
graph TD
    subgraph "L6: Applications"
        App["apps/effectcraft"]
        CLIApp["apps/effectcraft-cli"]
        WebApp["apps/effectcraft-web"]
    end

    subgraph "L5: UI & Automation"
        UI["crates/ui-egui"]
        Auto["crates/automation"]
    end

    subgraph "L4: Engine & Host"
        Host["crates/host"]
        Engine["crates/engine"]
        Script["crates/script"]
    end

    subgraph "L3: Pipeline & Media"
        Render["crates/render"]
        GPU["crates/gpu"]
        Media["crates/media"]
        Expr["crates/expr"]
    end

    subgraph "L2: Domain Models & Text"
        Project["crates/project"]
        Effects["crates/effects"]
        Text["crates/text"]
    end

    subgraph "L1: Primitives & Raster"
        Raster["crates/raster"]
        Keyframe["crates/keyframe"]
        Path["crates/path"]
    end

    subgraph "L0: Foundations"
        Time["crates/time"]
        Geom["crates/geom"]
        Color["crates/color"]
    end

    App --> UI
    UI --> Host
    Host --> Engine
    Engine --> Render
    Render --> Project
    Project --> Raster
    Raster --> Time
```
*Figure 2: Crate layering structure from foundational L0 math crates up to L6 frontends.*

Sources: `docs/architecture.md:9-49`, `xtask/src/main.rs:22-60`, `xtask/src/main.rs:123-153`

---

## Repository Layout and Sub-topics

The repository houses workspace members split across `crates/*` and `apps/*`, governed by `Cargo.toml` [Cargo.toml:1-5](). The `xtask` crate provides various automation tasks for development and CI [xtask/src/main.rs:1-13]().

For detailed information on specific subsystems and workflows, consult the following child pages:

- **[Getting Started & Development Workflow](#1.1)** — Building and running the desktop app, CLI, and web targets; utilizing `cargo xtask` automation tasks (layers, wasm, web, assets, ci); adhering to contributor conventions from `AGENTS.md` and `CONTRIBUTING.md`; and reviewing clippy/lint configurations.
- **[Workspace Layering & Crate Map](#1.2)** — Enumerating every workspace crate by layer, dependency rules enforced by `xtask layers`, `UI_ONLY` / `SAME_LAYER` whitelists, and detailed crate mapping.
- **[Feature Parity and Roadmap](#1.3)** — Tracking After Effects feature parity, remaining gaps, and project milestones via `docs/parity.md`, `docs/gaps.md`, and `ROADMAP.md`.

Sources: `Cargo.toml:1-5`, `xtask/src/main.rs:1-13`, `README.md:11-27`

---

