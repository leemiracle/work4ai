<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/hbc-decomp-cli/src/commands/write_cmd.rs](crates/hbc-decomp-cli/src/commands/write_cmd.rs)
- [crates/hbc-decomp-cli/src/tui/gitdiff.rs](crates/hbc-decomp-cli/src/tui/gitdiff.rs)
- [crates/hbc-decomp-mcp/Cargo.toml](crates/hbc-decomp-mcp/Cargo.toml)
- [crates/hbc-decomp/Cargo.toml](crates/hbc-decomp/Cargo.toml)
- [mcp-config.example.json](mcp-config.example.json)
- [readme_banner.png](readme_banner.png)

</details>



`hermes-decomp` is a comprehensive toolkit for reverse-engineering **Hermes bytecode** (`.hbc`), the specialized JavaScript execution format used by the Hermes engine in React Native applications. It supports bytecode versions from **HBC 40 to 99** [README.md:5-6]().

The project provides a high-performance Rust library for decompilation and analysis, a feature-rich CLI for manual investigation, and a Model Context Protocol (MCP) server for integrating decompiler capabilities into AI-assisted workflows.

## System Architecture

The project is organized as a Cargo workspace containing three primary crates [Cargo.toml:1-7]():

*   **`hbc-decomp`**: The core library implementing the decompilation pipeline, IR generation, analysis passes, and bytecode modification logic [crates/hbc-decomp/Cargo.toml:2-6]().
*   **`hbc-decomp-cli`**: The primary user interface, providing a command-line tool and an interactive Terminal User Interface (TUI) for exploring `.hbc` files [README.md:31-40]().
*   **`hbc-decomp-mcp`**: A server implementation that exposes decompiler tools to AI assistants via the Model Context Protocol [crates/hbc-decomp-mcp/Cargo.toml:2-6]().

### Component Interaction Diagram

The following diagram illustrates how the different crates interact and the flow from raw bytecode to high-level representations.

**System Component Flow**
```mermaid
graph TD
    subgraph "Workspace"
        CLI["hbc-decomp-cli (Binary)"]
        MCP["hbc-decomp-mcp (Binary)"]
        LIB["hbc-decomp (Library)"]
    end

    HBC[".hbc File"] --> LIB
    LIB -->|"Lifts to IR"| IR["Intermediate Representation"]
    IR -->|"Transformation Pipeline"| JS["JavaScript Output"]
    IR -->|"Assembly Path"| HASM["HASM (Hermes Assembly)"]

    LIB -.->|"Used by"| CLI
    LIB -.->|"Used by"| MCP
    
    CLI -->|"Commands: decompile, tui, xref"| LIB
    MCP -->|"Tools: decompile_function, list_modules"| LIB
```
**Sources:** [Cargo.toml:1-7](), [crates/hbc-decomp-mcp/Cargo.toml:14-14](), [README.md:46-53]()

## Key Capabilities

The toolkit is divided into two primary functional paths: the **Read/Analyze Path** and the **Write Path**.

### Read and Analyze Path
The decompiler uses a multi-stage pipeline to recover JavaScript source code. For large bundles, it utilizes an on-disk cache (`.hdcache`) to speed up subsequent analysis sessions [README.md:59-59]().
*   **Decompilation**: Full-bundle or function-level recovery of JavaScript.
*   **Analysis**: Cross-references (`xref`), call graph generation, and closure/environment analysis [README.md:51-51]().
*   **TUI**: An interactive explorer for navigating disassembly, decompilation, and module structures side-by-side [README.md:38-38]().

### Write Path (Bytecode Modification)
The toolkit supports direct modification of bytecode without requiring the original source code. Note that these tools patch the bytecode or assembly directly; they do **not** recompile modified JavaScript back into bytecode [README.md:60-60]().
*   **HASM**: A textual assembly format for Hermes bytecode [crates/hbc-decomp-cli/src/commands/write_cmd.rs:120-121]().
*   **Patching**: Support for patching strings, replacing function bodies, and injecting stubs (e.g., `LogEntry` or `NopPad`) [crates/hbc-decomp-cli/src/commands/write_cmd.rs:209-213]().

### Code Entity Mapping
This diagram bridges high-level features to the specific internal modules and functions that handle them.

**Feature to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["Decompile Function"]
        S2["Patch String"]
        S3["Generate Frida Hooks"]
        S4["Assemble HASM"]
    end

    subgraph "Code Entity Space"
        E1["hbc_decomp::PipelineContext"]
        E2["hbc_decomp::patch_string_by_id"]
        E3["hbc_decomp::generate_frida_for_file"]
        E4["hbc_decomp::parse_hasm_with_context"]
    end

    S1 --- E1
    S2 --- E2
    S3 --- E3
    S4 --- E4
```
**Sources:** [crates/hbc-decomp-cli/src/commands/write_cmd.rs:5-9](), [crates/hbc-decomp-cli/src/commands/write_cmd.rs:120-121](), [crates/hbc-decomp-cli/src/commands/write_cmd.rs:166-166]()

## Getting Started

To begin using `hermes-decomp`, you can either download pre-built binaries for your platform or build the workspace from source using Cargo.

*   **Installation**: Binaries are available for Linux, macOS, and Windows [README.md:9-15]().
*   **Building**: Requires Rust 1.70+. Run `cargo build --release` to produce the `hermes-decomp` and `hermes-mcp` binaries [README.md:23-29]().

For detailed instructions on installation, building, and a quick-start guide to common commands, see **[Getting Started: Installation and Quick Start](#1.1)**.

## Workspace Layout

The project follows a standard Rust workspace structure. Understanding the boundaries between the library and the consumer crates is essential for contributors.

*   **`crates/hbc-decomp`**: Contains the logic for `BytecodeFile` parsing, `IRBuilder`, and the transformation passes.
*   **`crates/hbc-decomp-cli`**: Contains CLI argument parsing, TUI implementation, and command dispatchers.
*   **`crates/hbc-decomp-mcp`**: Implements the Model Context Protocol handlers and session management for AI integration.

For a detailed breakdown of the crates and their internal module structures, see **[Workspace Structure and Crates](#1.2)**.

## Contributing

Contributions are welcome via Pull Requests. It is recommended to open an issue first to discuss proposed changes [CONTRIBUTING.md:5-9](). Ensure that all tests pass across the workspace before submission [CONTRIBUTING.md:14-15]().

**Sources:** [README.md:73-75](), [CONTRIBUTING.md:1-21]()

---

