<!-- source: DeepWiki mcp.deepwiki.com · repo P4nda0s/IDA-NO-MCP · page 10 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.toml.dev.example](Cargo.toml.dev.example)
- [build.rs](build.rs)

</details>



## Purpose and Scope

This document provides technical guidance for developers who want to understand, modify, or contribute to the IDA NO MCP project. The project has evolved from a single Python script into a dual-implementation system featuring a high-performance Rust binary (`inp`) and the original Python plugin (`INP.py`).

This page serves as a high-level entry point for developers. It covers the repository organization, the build system, and how to set up a local development environment. For detailed technical references on specific components, see the child pages linked below.

---

## Repository Structure and Code Organization

The repository is organized to support both the legacy Python implementation and the modern Rust implementation. The Rust codebase is modularized for performance and maintainability, while the Python script remains a single-file portable solution.

### Repository Layout

```text
IDA-NO-MCP/
├── src/                # Rust implementation source code
│   ├── main.rs         # Orchestration and CLI entry point
│   ├── decompile.rs    # Hex-Rays integration and decompilation logic
│   └── ...             # Sub-modules (discovery, metadata, writers, etc.)
├── oldpython/          # Original Python plugin implementation
│   └── INP.py          # Portable single-file script
├── .github/            # CI/CD workflows for multi-platform builds
├── Cargo.toml          # Rust package manifest
├── build.rs            # Build-time linkage configuration for idalib
└── .gitignore          # Version control exclusions for IDA artifacts
```

For a detailed breakdown of the file structure, module responsibilities, and version control patterns, see [Repository Structure and Code Organization](#10.1).

**Sources:** [.gitignore:1-29](), [build.rs:1-6]()

---

## Development Architecture

The project bridges the gap between IDA Pro's internal database and LLM-native formats. The development focus is on maintaining a high-performance pipeline that avoids memory explosions while handling large binaries.

### Code Entity Relationship

The following diagram maps how the core development components interact to produce the AI-ready export:

```mermaid
graph TD
    subgraph "Development Space"
        Cargo["Cargo.toml"]
        BuildRS["build.rs"]
        LocalSDK["idalib (Local/Crates.io)"]
    end

    subgraph "Rust Code Entities (src/)"
        Main["main.rs (Orchestrator)"]
        Decompile["decompile.rs (Engine)"]
        Writers["writers.rs (I/O)"]
    end

    subgraph "External Dependencies"
        IDADIR["IDA SDK / Binaries"]
    end

    Cargo -->|defines| LocalSDK
    BuildRS -->|links| IDADIR
    Main --> Decompile
    Decompile --> Writers
    Writers -->|output| ExportDir["export-for-ai/"]
```

**Sources:** [Cargo.toml.dev.example:1-17](), [build.rs:1-6]()

---

## Local Development Setup

Developing for IDA NO MCP requires access to the IDA SDK and appropriate linkage. The Rust implementation relies on `idalib`, which interfaces directly with IDA's native libraries.

### idalib Linkage and Environment

The build process is managed by `build.rs`, which uses `idalib-build` to configure linkage against `libida` or `libidalib` [build.rs:1-6](). Developers must set the `IDADIR` environment variable to point to their IDA Pro installation directory.

### Working with Local idalib

For developers who need to modify the underlying `idalib` bindings or work around specific IDA API bugs, the project provides a template for local path overrides. By using `Cargo.toml.dev.example`, you can switch from crates.io dependencies to a local checkout of the `idalib` workspace [Cargo.toml.dev.example:1-17]().

For step-by-step setup instructions and SDK detection details, see [Local idalib Development Setup](#10.2).

**Sources:** [Cargo.toml.dev.example:1-17](), [build.rs:1-6]()

---

## Contribution Guidelines

### Code Style and Standards
*   **Rust:** Follow standard `rustfmt` conventions. Performance-critical sections (like decompilation loops) should prioritize memory efficiency and O(1) streaming.
*   **Python:** The `oldpython/INP.py` script should remain dependency-free and compatible with standard IDA Python environments.
*   **Documentation:** Any change to export formats must be reflected in the `AGENTS.md` generation logic to ensure AI tools can still navigate the output.

### Version Control
The `.gitignore` is configured to prevent accidental commits of massive IDA database artifacts (`.i64`, `.idb`, etc.) and the generated `export_for_ai/` directories [.gitignore:13-24]().

---

## Child Pages

*   **[Repository Structure and Code Organization](#10.1)**: Deep dive into the `src/` modules, `oldpython/` layout, and CI workflow configurations.
*   **[Local idalib Development Setup](#10.2)**: Technical guide for configuring the Rust environment, handling `IDADIR`, and using local `idalib` paths.

---

