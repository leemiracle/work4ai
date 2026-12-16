<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/pdfcraft · page 1 Overview · fetched 2026-11-16 -->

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

