<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · page 1 Overview · fetched 2026-11-16 -->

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

