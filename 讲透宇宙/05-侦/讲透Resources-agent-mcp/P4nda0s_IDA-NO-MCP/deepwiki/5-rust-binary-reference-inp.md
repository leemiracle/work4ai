<!-- source: DeepWiki mcp.deepwiki.com · repo P4nda0s/IDA-NO-MCP · page 5 Rust Binary Reference (inp) · fetched 2026-11-16 -->

# Rust Binary Reference (inp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [src/main.rs](src/main.rs)

</details>



The `inp` binary is a high-performance Rust implementation of the IDA NO MCP export pipeline. Powered by `idalib` (Rust bindings for the IDA SDK), it provides a standalone CLI tool for extracting semantic information from IDA databases (`.idb`/`.i64`) into AI-ready text formats.

Compared to the Python plugin, the Rust binary offers superior performance through native execution and a producer-consumer threading model for I/O, making it the preferred choice for large-scale binary analysis and CI/CD pipelines.

### Architecture Overview

The `inp` binary follows a multi-phase orchestration pipeline managed in `src/main.rs`. It leverages `idalib` to interface with the IDA kernel and Hex-Rays decompiler while offloading heavy I/O operations to a dedicated writer thread.

#### System Entity Map
The following diagram bridges the high-level pipeline phases to their respective code modules and primary functions.

**Pipeline Orchestration Map**
```mermaid
graph TD
    subgraph "CLI & Orchestration"
        Main["main() [src/main.rs]"]
        Config["Cli / ExportMode [src/config.rs]"]
    end

    subgraph "Discovery & Analysis"
        Discovery["discover_all() [src/func_discover.rs]"]
        Metadata["run_all() [src/metadata.rs]"]
    end

    subgraph "Decompilation Engine"
        Engine["run_decompile_pass() [src/decompile.rs]"]
        Writer["Writer [src/writers.rs]"]
    end

    subgraph "Auxiliary Exports"
        CG["export_callgraph() [src/callgraph.rs]"]
        Hex["export_memory() [src/hexdump.rs]"]
        Agents["write_agents_md() [src/agents_md.rs]"]
    end

    Main --> Config
    Main --> Discovery
    Main --> Metadata
    Main --> Engine
    Engine --> Writer
    Main --> CG
    Main --> Hex
    Main --> Agents
```
**Sources:** [src/main.rs:6-14](), [src/main.rs:24-91]()

---

### Main Pipeline and Configuration
The entry point handles CLI argument parsing via `clap` and orchestrates the sequence of export phases. A critical responsibility of this module is determining the `ExportMode` (Legacy vs. Consolidated) based on the binary size and user input.

For details, see [Main Pipeline and Configuration (#5.1)](#).

**Sources:** [src/main.rs:24-42](), [src/config.rs:1-30]()

---

### Function Discovery and Classification
Before decompilation begins, `inp` performs a discovery pass to categorize every function in the IDB. This phase identifies library functions, thunks, and user code to determine which functions require Hex-Rays decompilation and which should be skipped or downgraded to disassembly.

For details, see [Function Discovery and Classification (#5.2)](#).

**Sources:** [src/func_discover.rs:25-50](), [src/func_discover.rs:78-105]()

---

### Decompilation Engine and Writer
The decompilation engine is the most resource-intensive part of the pipeline. It uses a hybrid approach:
1.  **Producer (Main Thread):** Drives the IDA kernel to decompile functions or generate disassembly fallbacks.
2.  **Consumer (Writer Thread):** Receives `DecResult` objects and handles streaming I/O to disk, ensuring that slow disk writes do not bottleneck the IDA analysis.

For details, see [Decompilation Engine and Writer (#5.3)](#).

**Sources:** [src/decompile.rs:32-60](), [src/writers.rs:34-55]()

---

### Metadata, Call Graph, and Memory Export
Beyond source code, `inp` extracts the structural and environmental data of the binary:
*   **Metadata:** Strings, Imports, and Exports extracted via `idalib`.
*   **Call Graph:** A sampled BFS traversal of the function call hierarchy to provide context for AI models.
*   **Memory Hexdump:** A structured hex/ASCII dump of data segments (primarily for Legacy mode).

For details, see [Metadata, Call Graph, and Memory Export (#5.4)](#).

**Sources:** [src/metadata.rs:13-25](), [src/callgraph.rs:18-40](), [src/hexdump.rs:10-28]()

---

### Path Resolution and AGENTS.md Generation
The final stage involves resolving output paths—handling cases where the IDB directory might be read-only (e.g., on network shares)—and generating the `AGENTS.md` file. This file serves as the entry point for AI agents, describing the exported contents and how to navigate them.

For details, see [Path Resolution and AGENTS.md Generation (#5.5)](#).

**Sources:** [src/paths.rs:12-35](), [src/agents_md.rs:10-30]()

---

### Module Relationship Diagram
This diagram illustrates how data flows between the Rust modules during a typical execution.

**Data Flow Architecture**
```mermaid
flowchart LR
    IDB[("IDA Database (.idb/.i64)")]
    
    subgraph "Core Logic"
        FD["func_discover.rs"]
        DE["decompile.rs"]
        MD["metadata.rs"]
    end
    
    subgraph "I/O Layer"
        WR["writers.rs"]
        PH["paths.rs"]
    end
    
    IDB --> FD
    IDB --> MD
    FD -- "DiscoveredFunc List" --> DE
    DE -- "DecResult" --> WR
    PH -- "Base Dir" --> WR
    WR -- "Filesystem" --> Output["/export-for-ai/"]
```
**Sources:** [src/main.rs:47-81](), [src/decompile.rs:32-35]()

---

