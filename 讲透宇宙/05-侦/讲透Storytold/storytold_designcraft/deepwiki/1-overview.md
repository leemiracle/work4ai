<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/designcraft · page 1 Overview · fetched 2026-11-16 -->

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

