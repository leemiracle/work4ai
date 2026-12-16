<!-- source: DeepWiki mcp.deepwiki.com · repo ATRAPSLLC/dotscope · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [dotscope-cli/Cargo.toml](dotscope-cli/Cargo.toml)
- [dotscope-cli/LICENSE](dotscope-cli/LICENSE)
- [dotscope-cli/NOTICE](dotscope-cli/NOTICE)
- [dotscope/Cargo.toml](dotscope/Cargo.toml)
- [dotscope/LICENSE](dotscope/LICENSE)
- [dotscope/NOTICE](dotscope/NOTICE)
- [dotscope/src/lib.rs](dotscope/src/lib.rs)

</details>



`dotscope` is a high-performance, cross-platform Rust workspace designed for parsing, statically analyzing, modifying, emulating, and deobfuscating .NET and ECMA-335 PE assemblies without requiring Windows or the .NET runtime [README.md:9](), [Cargo.toml:1-4](). This page provides a high-level architectural map of the workspace and links to detailed child pages.

Sources: [README.md:9](), [Cargo.toml:1-4]()

---

## High-Level Architecture Map

The `dotscope` workspace is divided into a core library crate (`dotscope`) and a command-line interface crate (`dotscope-cli`) [Cargo.toml:1-5](). The core library is structured around several modular subsystems that handle everything from raw binary parsing to high-level symbolic execution and assembly rewriting [dotscope/src/lib.rs:59-71]().

```mermaid
graph TD
    CLI["dotscope-cli (dotscope-cli/src/main.rs)"] --> Core[dotscope Library Workspace]
    
    subgraph Core[dotscope Library Layers]
        PE["PE & Metadata Layer (dotscope::metadata)"] --> Analysis["Static Analysis & SSA (dotscope::analysis)"]
        Analysis --> Compiler["Compiler & Code Generation (dotscope::compiler)"]
        Compiler --> Writer["Assembly Modification & PE Writer (dotscope::assembly)"]
        
        Analysis -.-> Emulation["CIL Emulation Engine (dotscope::emulation)"]
        Emulation -.-> Deobfuscation["Deobfuscation Framework (dotscope::deobfuscation)"]
        Deobfuscation --> Writer
    end

    Sources: [Cargo.toml:1-5](), [dotscope/src/lib.rs:59-71]()
```

Sources: [Cargo.toml:1-5](), [dotscope/src/lib.rs:59-71]()

---

## 1.1. Getting Started and Workspace Layout

The workspace contains two main crates: `dotscope` (the core reverse-engineering and manipulation library) and `dotscope-cli` (the command-line interface tool) [Cargo.toml:1-5](). The core library exposes several Cargo features (`emulation`, `compiler`, `x86`, `z3`, `deobfuscation`, `smart-rename`, `legacy-crypto`) that gate heavy analysis components [dotscope/Cargo.toml:94-135](). 

For detailed information on crate organization, build profiles, MSRV (`1.95`), prelude imports, and public API surface, see [Getting Started and Workspace Layout](#1.1).

Sources: [Cargo.toml:1-5](), [dotscope/Cargo.toml:94-135](), [Cargo.toml:6-8]()

---

## 1.2. Core Entrypoints: CilAssemblyView, CilObject, CilAssembly

`dotscope` provides three primary abstraction tiers for interacting with .NET assemblies, depending on whether the use case requires raw structural access, resolved semantic graphs, or mutable rebuilding [README.md:43-112](), [README.md:153-185]().

```mermaid
graph LR
    File["PE File / Bytes"] --> View["CilAssemblyView (Raw View)"]
    View --> Object["CilObject (Resolved Object Graph)"]
    View --> Assembly["CilAssembly (Mutable Assembly)"]
    Project["ProjectLoader"] --> Multi["Multi-Assembly Project Graph"]

    Sources: [README.md:43-112](), [README.md:153-185]()
```

- **`CilAssemblyView`**: Memory-mapped, zero-copy raw view over metadata heaps and tables [README.md:43-61]().
- **`CilObject`**: Fully resolved object graph providing high-level type, method, and signature inspection [README.md:65-88]().
- **`CilAssembly`**: Mutable assembly wrapper supporting method injection, heap additions, and PE regeneration [README.md:90-148]().
- **`ProjectLoader`**: Automated multi-assembly dependency solver for complex workspaces [README.md:153-185]().

For details on when to use each entrypoint and how to construct project graphs, see [Core Entrypoints: CilAssemblyView, CilObject, CilAssembly](#1.2).

Sources: [README.md:43-185]()

---

## Child Pages

- **[Getting Started and Workspace Layout](#1.1)** — Crate layout, Cargo features, MSRV, build profiles, and public prelude.
- **[Core Entrypoints: CilAssemblyView, CilObject, CilAssembly](#1.2)** — The three abstraction tiers, project loader, and usage guides.

---

