<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/gridcraft · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)

</details>



GridCraft is a high-performance, clean-room reimplementation of Microsoft Excel built entirely in Rust [README.md:13-19](). Designed for speed, safety, and agent-driven workflows, it runs natively across macOS, Windows, Linux, and FreeBSD, as well as in the browser via WebAssembly [README.md:17-18](). 

This page serves as the high-level parent reference for the GridCraft codebase architecture, workspace organization, and core capabilities. Detailed technical information is delegated to the child pages linked throughout.

---

## Workspace Layout & Architecture Overview

The GridCraft repository is structured as a Cargo workspace containing modular core libraries, UI components, application binaries, and build automation tasks [Cargo.toml:1-4](). The codebase is partitioned into strict dependency tiers (L0 through L7) to maintain clear boundaries between data models, calculation logic, file parsing, and frontends.

```mermaid
graph TD
    subgraph "L7 Application & Interfaces"
        A1["gridcraft (Desktop App)"]:::node
        A2["gridcraft-web (Wasm App)"]:::node
        A3["gridcraft-cli (CLI Tool)"]:::node
        A4["gridcraft-mcp (MCP Server)"]:::node
    end
    subgraph "L3-L6 Engine & UI"
        B1["gridcraft-ui-egui"]:::node
        B2["gridcraft-engine"]:::node
        B3["gridcraft-xlsx"]:::node
        B4["gridcraft-pdf"]:::node
        B5["gridcraft-chart"]:::node
    end
    subgraph "L0-L2 Core & Calc"
        C1["gridcraft-core"]:::node
        C2["gridcraft-numfmt"]:::node
        C3["gridcraft-formula"]:::node
        C4["gridcraft-functions"]:::node
        C5["gridcraft-model"]:::node
        C6["gridcraft-calc"]:::node
    end
    
    A1 --> B1
    A1 --> B2
    A2 --> B1
    A3 --> B2
    A4 --> B2
    B1 --> B2
    B2 --> C5
    B2 --> C6
    B3 --> C5
    B4 --> C5
    B5 --> C5
    C6 --> C5
    C5 --> C3
    C5 --> C4
    C4 --> C3
    C3 --> C1
    C2 --> C1

    classDef node stroke:#000,stroke-width:1px;
```
*Figure 1: Workspace dependency topology illustrating crate relationships from L0 core primitives to L7 applications.*

Sources: `Cargo.toml:1-27`

For a thorough breakdown of the L0-L7 dependency tiers and boundary enforcement via `cargo xtask layers`, see [Crate Layering Architecture](#1.3).

---

## Key Capabilities

GridCraft provides a broad feature set designed to match and exceed traditional spreadsheet workflows while remaining fully extensible by automated agents [ROADMAP.md:3-5]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NS1["Excel Compatibility"]:::node
        NS2["Copy-on-Write Workbook"]:::node
        NS3["Agent-Native Control Channel"]:::node
    end
    subgraph "CodeEntitySpace"
        CE1["crates/xlsx"]:::node
        CE2["crates/model"]:::node
        CE3["crates/mcp & crates/engine"]:::node
    end
    
    NS1 --> CE1
    NS2 --> CE2
    NS3 --> CE3

    classDef node stroke:#000,stroke-width:1px;
```
*Mapping natural language feature descriptions to underlying code entities.*

Sources: `Cargo.toml:15-26`, `README.md:79-96`

Key capabilities include:
- **Comprehensive Formula Engine:** A dependency-graph calculation engine supporting dynamic arrays (`#SPILL!`), 500+ worksheet functions, and advanced lambdas (`LET`, `LAMBDA`, `MAP`, `REDUCE`, `SCAN`, `BYROW`, `BYCOL`, `MAKEARRAY`) [ROADMAP.md:68-73]().
- **Native XLSX & Round-Tripping:** Full fidelity reading and writing of styles, themes, formulas, conditional formatting, tables, charts, pivot tables, and print settings [README.md:84-86]().
- **Copy-on-Write (CoW) Workbook Model:** Efficient memory utilization and near-zero cost undo snapshots powered by structural sharing in `crates/model` [README.md:91-92]().
- **Agent-Native Architecture:** Every action (ribbon click, menu item, keystroke) is expressed as a formal command executable via the CLI, JSON control channel, or Model Context Protocol (`crates/mcp`) [README.md:93-94]().

---

## Build System & Getting Started

GridCraft targets Rust edition 2024 with a minimum supported Rust version (MSRV) of `1.90` [Cargo.toml:7-10](). The workspace includes development and release profiles with optimized settings for compilation speed and runtime performance [Cargo.toml:56-66]().

To build and run the native desktop shell or open sample workbooks, use Cargo [README.md:101-103]():
```sh
cargo run --release -p gridcraft                              # desktop app
cargo run --release -p gridcraft -- --sample sales            # open a sample
cargo run --release -p gridcraft -- book.xlsx                 # open a workbook
```

Sources: `Cargo.toml:1-67`, `README.md:100-103`

For detailed instructions on building web (Wasm/Trunk), desktop, and CLI targets, workspace configuration, lints, and dependency pinning, see [Getting Started & Build System](#1.1).

---

## Contributing & Project Conventions

Development within the GridCraft codebase adheres to strict engineering guidelines:
- **No-Panic Policy:** Unsafe code blocks are forbidden (`forbid(unsafe_code)`) [Cargo.toml:47-48](), and library crates avoid panics in favor of robust error handling (`thiserror`).
- **Clean-Room Design:** Re-implementations of spreadsheet specifications are written from functional requirements without proprietary reference code.
- **Command-Centric Design:** All UI interactions and headless mutations route through centralized command specs and sessions in `crates/engine`.

Sources: `Cargo.toml:47-48`, `README.md:13-19`

For complete guidelines on attribution requirements, coding conventions, and developer workflows, see [Contributing & Project Conventions](#1.2).

---

## Related Child Pages

- [Getting Started & Build System](#1.1)
- [Contributing & Project Conventions](#1.2)
- [Crate Layering Architecture](#1.3)

---

