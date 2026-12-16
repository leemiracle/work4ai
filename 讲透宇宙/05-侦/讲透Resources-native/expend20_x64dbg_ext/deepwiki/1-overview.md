<!-- source: DeepWiki mcp.deepwiki.com · repo expend20/x64dbg_ext · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [pngs/Screenshot1.png](pngs/Screenshot1.png)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

`x64dbg_ext` is a Rust dynamic library plugin (`ext.dp64`) designed to extend `x64dbg` with advanced debugging capabilities inspired by modern debugging frameworks like GEF and `pwndbg` [README.md:1-6](). It introduces recursive memory dereferencing (telescope), CPU emulation via Unicorn to trace execution paths, and comprehensive context printing (`[README.md:1-19]`). 

As a parent page, this document provides a high-level architectural summary of the plugin. Detailed instructions and reference materials are maintained in the child pages:
- For build and installation instructions, see [Getting Started: Build and Install](#1.1).
- For command usage and syntax details, see [User Commands Reference](#1.2).

---

## Architectural Overview

The plugin operates as an FFI bridge between Rust and the native x64dbg SDK (`x64dbg_sdk_sys`). During initialization (`pluginit`) and setup (`plugsetup`), it registers custom debugger commands and callbacks (`[src/lib.rs:21-52]()`). When executed, these commands invoke specialized analysis engines built on top of robust third-party crates like `iced-x86` for disassembly and `unicorn-engine` for CPU emulation (`[Cargo.toml:12-13]()`).

### System Architecture

```mermaid
graph TD
    subgraph "x64dbg Environment"
        A["x64dbg GUI / Core"] -->|Loads| B["ext.dp64 (x64dbg_ext.dll)"]
    end

    subgraph "Plugin Entry & Lifecycle"
        B --> C["pluginit / plugsetup [src/lib.rs:21-34]()"]
        C -->|Registers Commands| D["cb_telescope / cb_unicorn / cb_context [src/lib.rs:35-45]()"]
        C -->|Registers Callbacks| E["cb_stepped [src/lib.rs:47-51]()"]
    end

    subgraph "Analysis Engines"
        D -->|Telescope Engine| F["Recursive Memory Dereferencing [src/lib.rs:96]()"]
        D -->|Unicorn Engine| G["CPU Emulation & Tracing [src/lib.rs:131]()"]
        E -->|Context Engine| H["print_context [src/lib.rs:55]()"]
    end

    Sources: [src/lib.rs:21-55]() [Cargo.toml:12-13]()
```

---

## Command Registration and Control Flow

The plugin translates native x64dbg command invocations into Rust function handlers via the FFI layer. The main command dispatcher parses argument vectors (`argc`, `argsv`) and routes them to the appropriate subsystem:
- `telescope` / `tele`: Recursively resolves pointers, symbols, modules, and strings.
- `unicorn` / `uni`: Emulates code execution from a given address.
- `context` / `ctx`: Prints a unified view comprising register states, stack telescope output, and emulated instruction traces.

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Concept"
        NL1["Plugin Initialization"]
        NL2["Telescope Command"]
        NL3["Unicorn Emulation"]
        NL4["Step Callback"]
    end

    subgraph "Code Entity Space"
        CE1["pluginit() [src/lib.rs:21]()"]
        CE2["cb_telescope() [src/lib.rs:58]()"]
        CE3["cb_unicorn() [src/lib.rs:100]()"]
        CE4["cb_stepped() [src/lib.rs:54]()"]
    end

    NL1 ==> CE1
    NL2 ==> CE2
    NL3 ==> CE3
    NL4 ==> CE4

    Sources: [src/lib.rs:21-100]()
```

---

## Child Pages

- [Getting Started: Build and Install](#1.1) — Details the Rust toolchain requirements (`1.64+`), `LIBCLANG_PATH` configuration for `bindgen`, release builds, and the `PluginDevHelper` symbolic link workflow (`[README.md:24-47]()`).
- [User Commands Reference](#1.2) — Documents argument parsing, command usage, and HTML log window output for `telescope`, `unicorn`, and `context` (`[README.md:12-22]`, `[src/lib.rs:58-138]()`).

Sources: [README.md:1-47]() [src/lib.rs:21-138]()

---

