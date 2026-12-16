<!-- source: DeepWiki mcp.deepwiki.com · repo bl4ckr0ss3/knife · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/lib.rs](src/lib.rs)
- [src/mcp.rs](src/mcp.rs)
- [src/model.rs](src/model.rs)

</details>



`knife` (also referred to as `reknife` in its `crates.io` package name [README.md:52]()) is a static-only reverse engineering toolkit designed for analyzing PE, ELF, and Mach-O binary formats. It provides capabilities for parsing, triage, disassembly, and security auditing of these binaries without ever executing the target [README.md:7-8](). The toolkit aims to consolidate multiple reverse engineering tasks into a single, cohesive binary, focusing on identifying vulnerabilities and providing detailed insights into binary behavior.

The high-level architecture of `knife` involves several key components:
1.  **Binary Format Layer**: This layer is responsible for parsing raw binary files (PE, ELF, Mach-O) into a format-neutral `Binary` model [src/model.rs:1-2]().
2.  **Analysis Engine**: This core component performs recursive-descent disassembly, function recovery, control-flow and call graph construction, decompilation into a typed intermediate representation (IR), and various security analyses.
3.  **API Facade**: A presentation-neutral API provides a consistent interface for querying and interacting with the analysis results.
4.  **Front Ends**: These are the user-facing interfaces, including a Command-Line Interface (CLI), a Terminal User Interface (TUI) workstation, and a Model Context Protocol (MCP) server for programmatic access.

The repository is organized into several modules, each handling a specific aspect of the toolkit [src/lib.rs:6-20]().

## Getting Started and Build Configuration

To begin using `knife`, you can install it via `cargo install reknife` from `crates.io`, `cargo binstall reknife` for a prebuilt binary, or directly from the Git repository [README.md:51-59](). The project leverages several key dependencies for its functionality, including `goblin` for binary parsing, `iced-x86` for disassembly, `ratatui` for the TUI, and `clap` for command-line argument parsing.

For detailed installation instructions, information on `Cargo.toml` packages, binaries, features, and basic usage examples, see [Getting Started and Build Configuration](#1.1).

Sources:
- [README.md:51-59]()

## Release History and Roadmap

The `CHANGELOG.md` file documents the release history of `knife`, detailing new features, improvements, and bug fixes across different versions. Notable milestones include enhanced ELF structure inspection, improved pseudocode generation for x86/x64 arithmetic, PDB symbol loading for PE binaries, and advanced TUI features like split comparison and file exploration [CHANGELOG.md:3-111]().

The project's roadmap and design documents, such as the "terminal workstation plan" and "eqnedt32 case study," are located in the `docs/` directory. These documents outline future development plans and provide in-depth analysis of specific reverse engineering challenges.

For a comprehensive overview of the release history, how the `CHANGELOG` is organized, and details on the project's roadmap, see [Release History and Roadmap](#1.2).

Sources:
- [CHANGELOG.md:3-111]()

## High-Level Architecture

`knife` processes binary files through a pipeline that transforms raw bytes into actionable insights. This process can be visualized as a series of layers, starting from binary format parsing and culminating in various user-facing interfaces.

### Architecture Diagram

```mermaid
graph TD
    subgraph "Binary Formats"
        PE[PE]
        ELF[ELF]
        MachO[MachO]
        Archive[Archive]
    end

    subgraph "Binary Format Layer (src/formats)"
        RawFiles[Raw Files] --> Parser[PE/ELF/Mach-O Parsers]
        Parser --> Model[src/model::Binary]
    end

    subgraph "Analysis Engine (src/analysis)"
        Model --> Disassembly[Disassembly & Function Recovery]
        Disassembly --> Graphs[CFG & Call Graphs]
        Graphs --> Decompiler[Decompiler (Typed IR)]
        Decompiler --> SecurityAnalysis[Security Analysis]
    end

    subgraph "API Facade (src/api)"
        SecurityAnalysis --> API[src/api Facade Modules]
        Decompiler --> API
        Graphs --> API
        Disassembly --> API
        Model --> API
    end

    subgraph "Front Ends"
        API --> CLI[src/main.rs::Cli]
        API --> TUI[src/tui::App (ratatui)]
        API --> MCP[src/mcp.rs::Server (JSON-RPC)]
    end

    style PE fill:#f9f,stroke:#333,stroke-width:2px
    style ELF fill:#f9f,stroke:#333,stroke-width:2px
    style MachO fill:#f9f,stroke:#333,stroke-width:2px
    style Archive fill:#f9f,stroke:#333,stroke-width:2px
    style RawFiles fill:#f9f,stroke:#333,stroke-width:2px
    style Parser fill:#f9f,stroke:#333,stroke-width:2px
    style Model fill:#f9f,stroke:#333,stroke-width:2px
    style Disassembly fill:#f9f,stroke:#333,stroke-width:2px
    style Graphs fill:#f9f,stroke:#333,stroke-width:2px
    style Decompiler fill:#f9f,stroke:#333,stroke-width:2px
    style SecurityAnalysis fill:#f9f,stroke:#333,stroke-width:2px
    style API fill:#f9f,stroke:#333,stroke-width:2px
    style CLI fill:#f9f,stroke:#333,stroke-width:2px
    style TUI fill:#f9f,stroke:#333,stroke-width:2px
    style MCP fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Knife High-Level Architecture
Sources:
- [src/lib.rs:6-20]()
- [src/model.rs:1-2]()
- [src/mcp.rs:1-55]()
- [README.md:7-8]()

### Core Components and Their Roles

The `knife` codebase is structured into several modules, each contributing to the overall functionality:

*   **`formats`**: This module handles the parsing of different binary file formats (PE, ELF, Mach-O) and converts them into a unified `Binary` model [src/model.rs:175-208](). This model is format-neutral, allowing downstream analysis to operate consistently regardless of the original file type.
*   **`analysis`**: The heart of the reverse engineering process. It performs recursive-descent disassembly, constructs control-flow graphs (CFGs) and call graphs, and implements the decompiler and various security analyses.
*   **`api`**: This module provides a stable, presentation-neutral facade over the analysis engine. It defines query types and ensures a consistent contract for all front ends.
*   **`mcp`**: Implements the Model Context Protocol, a JSON-RPC 2.0 server over stdio, enabling programmatic interaction with the `knife` engine [src/mcp.rs:1-4](). This is particularly useful for integration with automated agents.
*   **`tui`**: Contains the logic for the Terminal User Interface, providing an interactive workstation for reverse engineering [README.md:69-111]().
*   **`tools`**: A shared catalog of tools that can be invoked by various front ends.
*   **`workspace`**: Manages the session state and persistent annotations, including the analysis cache and database [README.md:106-109]().

### Module-to-Component Mapping

```mermaid
graph TD
    subgraph "Codebase Modules (src/)"
        A[src/formats]
        B[src/analysis]
        C[src/api]
        D[src/mcp]
        E[src/tui]
        F[src/tools]
        G[src/workspace]
        H[src/model]
        I[src/db]
        J[src/output]
        K[src/address]
        L[src/listing]
        M[src/windows]
    end

    subgraph "High-Level Components"
        P1[Binary Format Layer]
        P2[Analysis Engine]
        P3[API Facade]
        P4[Front Ends]
        P5[Workspace & Database]
    end

    A --> P1
    H --> P1
    B --> P2
    C --> P3
    D --> P4
    E --> P4
    F --> P4
    G --> P5
    I --> P5
    J --> P3
    K --> P2
    L --> P2
    M --> P1
```
Title: Codebase Modules to High-Level Components
Sources:
- [src/lib.rs:6-20]()
- [src/model.rs:1-2]()
- [src/mcp.rs:1-4]()
- [README.md:69-111]()
- [README.md:106-109]()

## Repository Layout

The `knife` repository is structured to separate core logic from front-end implementations and documentation.

*   **`src/`**: Contains the main Rust source code, organized into modules as described above.
*   **`assets/`**: Holds demo assets, such as `demo.gif` and `demo.mp4`, used in the `README.md` [README.md:16-18]().
*   **`docs/`**: Contains design documents and other project-related documentation, such as the "terminal workstation plan" [README.md:110-111]().
*   **`tests/`**: Houses integration and unit tests for various components.
*   **`CHANGELOG.md`**: Details the release history and notable changes [CHANGELOG.md:1]().
*   **`README.md`**: Provides a general overview, installation instructions, and basic usage examples [README.md:1]().

## Child Pages

This page provides a high-level overview. For more detailed information on specific aspects of `knife`, please refer to the following child pages:

*   **[Getting Started and Build Configuration](#1.1)**: Covers installation, build process, dependencies, and basic usage.
*   **[Release History and Roadmap](#1.2)**: Details the project's evolution, significant features, and future plans.

---

