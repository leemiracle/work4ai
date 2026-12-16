<!-- source: DeepWiki mcp.deepwiki.com · repo orhun/binsider · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [cliff.toml](cliff.toml)
- [website/src/components/Video.astro](website/src/components/Video.astro)

</details>



**Binsider** is a terminal-based "Swiss army knife for reverse engineers" designed for analyzing ELF (Executable and Linkable Format) binary files. It provides comprehensive analysis capabilities including static analysis, dynamic analysis, string extraction, and hexdump functionality, all within a user-friendly Terminal User Interface (TUI) [README.md:9-35]().

This document provides a high-level overview of Binsider's architecture, features, and components. For detailed installation instructions, see [Installation Guide](#1.2). For usage information, see [Usage Guide](#1.3).

## Purpose and Core Functionality

Binsider integrates the functionality of several standard Unix utilities into a single, cohesive TUI application:

*   **General Analysis**: Retrieves file metadata, ownership, and permissions (similar to `stat(1)`) and identifies linked shared libraries (similar to `ldd(1)`) [README.md:66-72]().
*   **Static Analysis**: Analyzes the ELF layout, including sections, segments, symbols, and relocations [README.md:74-80]().
*   **Dynamic Analysis**: Traces system calls, signals, and execution flow (similar to `strace(1)`) [README.md:82-88]().
*   **String Extraction**: Discovers URLs, passwords, and sensitive information within the binary (similar to `strings(1)`) [README.md:90-96]().
*   **Hexdump**: Provides a structured dashboard for analyzing raw binary content [README.md:98-104]().

Sources: [README.md:34-104](), [Cargo.toml:2-11]()

## System Architecture

Binsider follows a layered architecture that separates the user interface from the analysis engine and data structures.

### High-Level Component Interaction
The diagram below maps system components to their primary implementation files.

```mermaid
graph TD
    subgraph "User Interface Layer (ratatui)"
        TUI["Tui (src/tui/mod.rs)"]
        State["State (src/tui/state.rs)"]
        EventHandler["EventHandler (src/tui/event.rs)"]
        UIWidgets["UI Rendering (src/tui/ui.rs)"]
    end
    
    subgraph "Analysis Core"
        Analyzer["Analyzer (src/app.rs)"]
        ElfParser["ELF Parser (src/elf/mod.rs)"]
        Hexdump["Hexdump (via heh)"]
        Tracer["Tracer (src/tracer.rs)"]
    end
    
    subgraph "Data Layer"
        FileInfo["FileInfo (src/file.rs)"]
        ElfStruct["Elf (src/elf/mod.rs)"]
    end

    User -->|"Interacts"| TUI
    TUI -->|"Renders"| UIWidgets
    TUI -->|"Updates"| State
    EventHandler -->|"Dispatches Events"| State
    State -->|"Orchestrates"| Analyzer
    
    Analyzer -->|"Parses"| ElfParser
    Analyzer -->|"Traces"| Tracer
    Analyzer -->|"Reads Metadata"| FileInfo
    ElfParser -->|"Populates"| ElfStruct
```
Sources: [Cargo.toml:26-52](), [README.md:35](), [CHANGELOG.md:49-50]()

### Data Flow and Analysis Pipeline

The following diagram illustrates how a binary file is processed and represented in the `State` entity.

```mermaid
flowchart LR
    Binary["Binary File"] --> FileInfo["FileInfo (src/file.rs)"]
    FileInfo --> Analyzer["Analyzer (src/app.rs)"]
    
    subgraph "Analysis Engines"
        Analyzer --> Elf["Elf (src/elf/mod.rs)"]
        Analyzer --> Strings["rust-strings"]
        Analyzer --> Ldd["lddtree"]
        Analyzer --> Trace["Tracer (src/tracer.rs)"]
    end
    
    Elf --> State["State (src/tui/state.rs)"]
    Strings --> State
    Ldd --> State
    Trace --> State
    
    State --> TUI["Tui (src/tui/mod.rs)"]
    TUI --> UI["Terminal Display"]
```
Sources: [Cargo.toml:26-52](), [README.md:35-104]()

## Core Components

### Terminal User Interface (TUI)
Built on the `ratatui` library, the TUI provides an interactive, tab-based interface. It handles complex layouts, including a logo animation and a detail popup for in-depth inspection.
*   **For details, see [Architecture Overview](#1.1)**.

### Analyzer System
The `Analyzer` struct in `src/app.rs` is the central coordinator. It manages the lifecycle of analysis tasks, including asynchronous string extraction and conditional system call tracing.
*   **For details, see [Architecture Overview](#1.1)**.

### ELF Parsing
Binsider includes a custom ELF parsing module that decomposes binaries into readable structures such as `FileHeaders`, `ProgramHeaders`, `SectionHeaders`, and `Symbols`.
*   **For details, see [Architecture Overview](#1.1)**.

### Dynamic Analysis (Tracer)
When the `dynamic-analysis` feature is enabled (default), Binsider utilizes the `lurk-cli` crate and `ptrace` via `nix` to monitor program execution.
*   **For details, see [Usage Guide](#1.3)**.

## Technology Stack

Binsider is implemented in Rust (MSRV 1.88.0) and utilizes the following key dependencies:

| Category | Library | Purpose |
| :--- | :--- | :--- |
| **TUI** | `ratatui` | Terminal rendering engine [Cargo.toml:27]() |
| **CLI** | `clap` | Command-line argument parsing [Cargo.toml:28]() |
| **ELF** | `elf` | Core ELF structure parsing [Cargo.toml:30]() |
| **Hex** | `heh` | Terminal hexdump viewer [Cargo.toml:32]() |
| **Tracing** | `lurk-cli` | Dynamic analysis / syscall tracing [Cargo.toml:37]() |
| **Strings** | `rust-strings` | Printable string extraction [Cargo.toml:31]() |
| **Deps** | `lddtree` | Shared library dependency trees [Cargo.toml:50]() |

Sources: [Cargo.toml:13-52]()

---

