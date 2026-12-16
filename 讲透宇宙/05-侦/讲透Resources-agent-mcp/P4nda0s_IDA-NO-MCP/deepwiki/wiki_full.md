# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to **IDA NO MCP**, explaining what the system is, its purpose, and its architectural design. IDA NO MCP is a **dual-track** project providing a bridge between IDA Pro's reverse engineering environment and modern AI-powered development tools (e.g., Cursor, Claude Code).

The system addresses the limitations of traditional Model Context Protocol (MCP) implementations—which can be complex, laggy, and prone to memory exhaustion—by adopting a "Text-Native" philosophy. It exports binary analysis data into structured, plain-text formats that AI IDEs can naturally index and analyze.

**Sources:** [README.md:5-30](), [README_EN.md:3-15]()

## What is IDA NO MCP

IDA NO MCP is a data extraction suite consisting of two primary implementations: a **Python Plugin** for interactive use and a **Rust Binary** for high-performance, large-scale exports.

| Feature | Python Plugin (`oldpython/INP.py`) | Rust Binary (`inp`) |
| :--- | :--- | :--- |
| **Form Factor** | IDA Script/Plugin (`.py`) | Standalone Executable |
| **Trigger** | GUI (`Ctrl-Shift-E`) or `idat` | CLI (Terminal) |
| **Best For** | Small/Medium files, interactive RE | 100MB+ binaries, batch processing |
| **Performance** | ~112 functions/sec | **~133–159 functions/sec** |
| **Memory** | High (in-process) | **Optimized (O(1) streaming)** |
| **Key Advantage** | No context switching | Bypasses IDA auto-analysis lag |

**Sources:** [README.md:21-30](), [README.md:46-55]()

## System Architecture Overview

The following diagram maps the high-level components of both implementations to the IDA environment and the final AI IDE consumption layer.

### Bridge from Natural Language to Code Entity Space: System Components

```mermaid
graph TB
    subgraph "Input Layer"
        Binary["Binary / IDB"]
    end

    subgraph "IDA Pro Environment"
        IDASDK["IDA SDK / Hex-Rays API"]
        IDB[("IDA Database")]
    end

    subgraph "Extraction Engines"
        subgraph "Python Track (oldpython/INP.py)"
            PY_Plugin["ExportForAIPlugin"]
            PY_Pipeline["_ExportPipeline"]
            PY_FuncJob["_FuncExportJob"]
        end

        subgraph "Rust Track (src/)"
            RS_Main["src/main.rs (Pipeline)"]
            RS_Discover["src/func_discover.rs"]
            RS_Decompile["src/decompile.rs"]
            RS_Writers["src/writers.rs"]
        end
    end

    subgraph "Output (export-for-ai/)"
        C_Files["decompiled.c / decompile/*.c"]
        Meta["strings.txt, imports.txt, exports.txt"]
        Graph["callgraph.txt / function_index.txt"]
        Agents["AGENTS.md (AI Navigation)"]
    end

    Binary --> IDB
    IDB --> IDASDK
    IDASDK --> PY_Plugin
    IDASDK --> RS_Main
    
    PY_Plugin --> PY_Pipeline
    PY_Pipeline --> PY_FuncJob
    
    RS_Main --> RS_Discover
    RS_Discover --> RS_Decompile
    RS_Decompile --> RS_Writers
    
    PY_FuncJob --> C_Files
    RS_Writers --> C_Files
    RS_Writers --> Agents
    RS_Writers --> Meta
    RS_Writers --> Graph
```

**Sources:** [README.md:21-30](), [oldpython/INP.py:286-310](), [src/main.rs:1-50]()

## Core Capabilities

The system produces five distinct categories of output, optimized for different analysis scenarios and file sizes.

### Data Flow and Entity Mapping

```mermaid
graph LR
    subgraph "Data Extraction (Rust Entities)"
        Discovery["func_discover::discover_all"]
        Decomp["decompile::run_decompile_pass"]
        Metadata["metadata::run_all"]
        CallGraph["callgraph::export_callgraph"]
        Hexdump["hexdump::export_memory"]
    end

    subgraph "Output Artifacts"
        List["function_list.txt"]
        Source["decompiled.c (Consolidated)"]
        Legacy["decompile/ (Legacy)"]
        Symbols["strings.txt / imports.txt"]
        Guide["AGENTS.md"]
    end

    Discovery --> List
    Decomp --> Source
    Decomp --> Legacy
    Metadata --> Symbols
    CallGraph --> Guide
    Hexdump --> Guide
```

**Sources:** [src/main.rs:91](), [README.md:181-196]()

### Export Modes

To handle varying binary sizes, the system implements three export modes:

1.  **Legacy Mode**: Generates one `.c` or `.asm` file per function. Ideal for small binaries where per-file granularity is preferred.
2.  **Consolidated Mode**: Appends all decompiled code into a single `decompiled.c` file using a streaming approach. This prevents memory explosions (O(1) memory) and file system overhead for large binaries (e.g., Unity, Go).
3.  **Auto Mode**: Automatically switches between Legacy and Consolidated based on the `LARGE_BINARY_FUNC_THRESHOLD` (default: 20,000 functions).

**Sources:** [README.md:158-176](), [oldpython/INP.py:165-185](), [src/config.rs:12-25]()

## Key Architectural Characteristics

### Streaming and Memory Efficiency
Unlike previous tools that accumulate metadata in RAM (leading to 100GB+ usage on large binaries), IDA NO MCP uses a producer-consumer model. The Rust implementation utilizes `rayon` for parallel decompilation and `BufWriter` for streaming output to disk.
**Sources:** [README.md:168-174](), [src/decompile.rs:24-40]()

### Smart Fallback Mechanism
If the Hex-Rays decompiler fails for a specific function, the system automatically falls back to generating a disassembly (`.asm`) file. All failures are logged in `decompile_failed.txt` or `disassembly_fallback.txt`.
**Sources:** [oldpython/INP.py:102-116](), [src/decompile.rs:106-125]()

### AI Navigation (AGENTS.md)
Every export includes an `AGENTS.md` file. This file acts as a "map" for AI agents (like Claude Code or Cursor), explaining the directory structure and providing entry points for analysis so the AI doesn't have to "guess" the layout.
**Sources:** [README.md:189](), [src/agents_md.rs:6-20]()

### BFS Call Graph Sampling
For large binaries, full call graph generation is computationally expensive. The system uses a Breadth-First Search (BFS) sampling strategy from entry points and exports, limited by `LARGE_CALLGRAPH_BFS_HOPS`, to provide a relevant sub-graph for AI context.
**Sources:** [README.md:188](), [oldpython/INP.py:220-240](), [src/callgraph.rs:15-35]()

## Integration with AI IDEs

The exported data is designed to be opened directly in an AI IDE. 
- **Indexing**: AI tools index the `.c` and `.txt` files for instant retrieval.
- **Context Slicing**: Metadata headers in each function (name, address, callers, callees) allow the AI to understand relationships.
- **Enhanced Context**: Users are encouraged to add supplemental directories like `apk/` (source), `docs/` (notes), and `codes/` (scripts) to the export root to provide a complete analysis environment.

**Sources:** [README_EN.md:11-15](), [README.md:37-45]()

---

# Page: Design Philosophy and Core Concepts

# Design Philosophy and Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/config.rs](src/config.rs)

</details>



## Purpose and Scope

This document explains the fundamental design philosophy behind IDA NO MCP, the problems it addresses, and the core concepts that guide its implementation. It covers:

- The central tenet: "Text, Source Code, Shell are LLM native languages"
- Problems with traditional IDA MCP (Model Context Protocol) approaches
- Design goals: Simple, Fast, Intelligent, Low Cost
- The file-based export strategy and its advantages
- The "Dual-Track" architecture (Python Plugin vs. Rust Binary)
- Export modes (Auto, Legacy, Consolidated) and handling large binaries

For implementation details of the export script, see [Python Plugin Reference (INP.py)](#4). For performance and memory details, see [Performance and Memory Architecture](#2.2).

---

## The Core Philosophy: LLM Native Languages

IDA NO MCP is built on a fundamental insight about how modern AI systems work:

**Text, Source Code, and Shell are LLM native languages.**

Large Language Models are fundamentally text-processing systems trained on massive corpora of human-readable text. These formats require no translation, no protocol wrapping, and no custom serialization. An LLM can directly process, understand, and reason about them with maximum efficiency.

```mermaid
graph TB
    subgraph "LLM_Native_Space"
        NaturalLang["Natural Language<br/>Documentation, articles, books"]
        SourceCode["Source Code<br/>C, Python, JavaScript, etc."]
        ShellScripts["Shell Scripts<br/>Bash, PowerShell, command lines"]
        StructuredText["Structured Text<br/>JSON, XML, YAML, CSV"]
    end
    
    subgraph "Traditional_IDA_MCP_Approach"
        CustomProto["Custom MCP Protocol"]
        JSONWrapping["JSON-RPC Wrapping"]
        ServerClient["Client-Server Architecture"]
        APILayer["API Translation Layer"]
    end
    
    subgraph "IDA_NO_MCP_Approach"
        CCode["Decompiled C Files"]
        PlainText["Plain Text Tables"]
        HexDump["Hexdump Format"]
        FileSystem["Standard File System"]
    end
    
    NaturalLang -->|"Direct Processing"| CCode
    SourceCode -->|"Direct Processing"| CCode
    ShellScripts -->|"Direct Processing"| PlainText
    StructuredText -->|"Direct Processing"| HexDump
    
    CustomProto -->|"Requires Translation"| APILayer
    JSONWrapping -->|"Adds Overhead"| APILayer
    ServerClient -->|"Introduces Latency"| APILayer
```

**Diagram: LLM Native Languages vs Custom Protocols**

This philosophy leads to a critical strategic decision: **export data in formats that LLMs already understand perfectly**, rather than building elaborate integration layers that add complexity without adding value.

**Sources:** [README.md:13-17](), [README_EN.md:11-15]()

---

## Problems with Traditional IDA MCP Integration

Traditional Model Context Protocol (MCP) approaches to IDA-AI integration suffer from four fundamental problems:

1.  **Complex Protocols**: Require custom servers, JSON-RPC wrapping, and state management.
2.  **Verbose Interaction**: Multiple round-trips and pagination for simple queries slow down the process.
3.  **Laggy Performance**: IDA's single-threaded nature means real-time API queries introduce significant latency.
4.  **Configuration Overhead**: Port management, firewall rules, and version compatibility create friction.

IDA NO MCP eliminates these by using a **Zero-Configuration, Zero-Protocol** approach. By pre-exporting data, AI IDEs (like Cursor or Claude Code) can index the entire codebase locally, enabling instant search and cross-referencing without hitting the IDA API.

**Sources:** [README.md:5-11](), [README_EN.md:5-9]()

---

## Dual-Track Architecture: Python vs. Rust

IDA NO MCP is a **dual-track** project. The two implementations are complementary, not replacements for one another.

| Implementation | Format | Primary Use Case | Constraint |
| :--- | :--- | :--- | :--- |
| **Python Plugin** (`INP.py`) | IDA Plugin (`.py`) | Small/Medium files, GUI interaction (`Ctrl-Shift-E`) | Can hang IDA on 100MB+ binaries |
| **Rust Binary** (`inp`) | Standalone CLI | **Large files**, batch processing, CI/CD | Runs outside IDA process |

### The "Large Binary" Problem
Large binaries (e.g., Unity frameworks, Go binaries) cause two main issues:
1.  **Memory Explosion**: Traditional exports that store function indices in memory can consume 140GB+ RAM on millions of functions.
2.  **Analysis Deadlock**: IDA's auto-analysis can take 15+ minutes on large files. The Rust binary provides a `--skip-analysis` flag to bypass this.

**Sources:** [README.md:21-30](), [src/config.rs:101-104]()

---

## Export Modes: Legacy vs. Consolidated

To solve the "Token Explosion" and "Memory Explosion" problems, the system introduces three export modes defined in `ExportMode` [src/config.rs:11-19]().

### 1. Legacy Mode
*   **Behavior**: Each function is exported as an individual `.c` or `.asm` file.
*   **Index**: Generates a `function_index.txt` with full caller/callee addresses.
*   **Best for**: Small to medium binaries where per-function granularity is preferred.

### 2. Consolidated Mode
*   **Behavior**: All decompiled code is appended to a single `decompiled.c` file using stream-writing to maintain O(1) memory.
*   **Call Graph**: Uses a sampled BFS approach from entry points to avoid CPU-heavy full graph traversal.
*   **Optimizations**: Skips `memory/` hexdumps and filters short strings to save tokens.

### 3. Auto Mode (Default)
Automatically switches from `Legacy` to `Consolidated` when the function count exceeds the `LARGE_BINARY_FUNC_THRESHOLD` (default: 20,000) [src/config.rs:55-56]().

For a deep dive into these modes, see [Export Modes: Legacy vs Consolidated](#2.1).

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        DF["DiscoveredFunc [src/func_discover.rs]"]
        EM["ExportMode [src/config.rs]"]
        THR["LARGE_BINARY_FUNC_THRESHOLD"]
    end

    subgraph "Logic_Flow"
        Count["Count Functions"]
        Check{"Count > Threshold?"}
        Legacy["Legacy Mode: Multi-file"]
        Consolidated["Consolidated Mode: Single-file"]
    end

    DF --> Count
    Count --> Check
    THR --> Check
    Check -- No --> Legacy
    Check -- Yes --> Consolidated
    EM --> Check
```

**Diagram: Mode Selection Logic**

**Sources:** [README.md:158-166](), [src/config.rs:11-42]()

---

## Performance and Memory Goals

The system is designed for high-throughput reverse engineering. The Rust implementation demonstrates significant performance gains over the Python version:

*   **Throughput**: 133–159 functions per second.
*   **Memory Management**: Uses a producer-consumer threading model and aggressive cache clearing to prevent IDA's internal decompiler cache from exhausting system RAM.
*   **Streaming I/O**: Both implementations prioritize `append` operations and `BufWriter` strategies to keep memory usage constant regardless of binary size.

For details on the threading model and cache strategies, see [Performance and Memory Architecture](#2.2).

**Sources:** [README.md:46-55](), [src/config.rs:78-84]()

---

## System Design Principles

### Zero Configuration
The Python script `INP.py` is self-contained. It requires no `pip install` or external environment variables. It interacts directly with `ida_hexrays`, `ida_funcs`, and `ida_nalt` [README.md:125-135]().

### Intelligent Context
The system generates an `AGENTS.md` file in every export directory. This serves as an "AI Navigation Guide," telling models like Claude or GPT exactly how the directory is structured and where to find symbols, helping them "self-onboard" to the reversed project [README.md:189]().

### Fast Discovery
Functions are classified into `FuncKind` (Decompile, SkipLib, etc.) early in the pipeline [src/func_discover.rs]. The system uses a `MAX_FUNC_SIZE_FOR_DECOMPILE` (16KB) and `MAX_FUNC_INSN_COUNT` (3000) to bail out of expensive decompilation for pathological functions, falling back to disassembly instead [src/config.rs:58-63]().

**Sources:** [README.md:10-11](), [src/config.rs:53-74]()

---

# Page: Export Modes: Legacy vs Consolidated

# Export Modes: Legacy vs Consolidated

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/config.rs](src/config.rs)
- [src/writers.rs](src/writers.rs)

</details>



This page provides a deep dive into the three export modes supported by IDA NO MCP: `auto`, `legacy`, and `consolidated`. These modes were designed to address the "large binary problem," where exporting tens of thousands of functions individually leads to memory exhaustion and makes the data difficult for AI models to consume.

## Overview of Export Modes

The system switches between two primary physical layouts based on the complexity of the binary being analyzed. The goal is to maintain $O(1)$ memory growth relative to the number of functions while providing the most useful context for AI tools like Cursor or Claude Code [README.md:158-167]().

| Mode | Trigger Condition | Primary Output Artifacts | Memory Strategy |
| :--- | :--- | :--- | :--- |
| **Legacy** | `func_count` ≤ 20,000 | `decompile/` (many `.c`), `function_index.txt` | Per-function files, full caller/callee metadata in index. |
| **Consolidated** | `func_count` > 20,000 | `decompiled.c` (single file), `callgraph.txt` | Streaming append to single file, BFS sampled callgraph. |
| **Auto** | Default | Dynamically resolves to Legacy or Consolidated. | Heuristic-based selection. |

### The `LARGE_BINARY_FUNC_THRESHOLD` Heuristic
The transition between modes is governed by the `LARGE_BINARY_FUNC_THRESHOLD`, which is set to **20,000 functions** [src/config.rs:55-56](). In the Rust implementation, the `ExportMode::resolve` function takes the initial user choice and the total function count to determine the final execution strategy [src/config.rs:31-42]().

### Data Flow: From Decompiler to Disk
The following diagram illustrates how the `Writer` entity in the Rust binary handles data depending on the resolved mode.

**Diagram: Mode-Based Writing Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User selects Export Mode"]
        B["Binary size/Function count"]
    end

    subgraph "Code Entity Space"
        C["src/config.rs: ExportMode::resolve"]
        D["src/writers.rs: Writer::run"]
        E["src/writers.rs: run_legacy"]
        F["src/writers.rs: run_consolidated"]
        G["BufWriter (decompiled.c)"]
        H["BufWriter (decompile/XX.c)"]
    end

    A --> C
    B --> C
    C --> D
    D -- "if Legacy" --> E
    D -- "if Consolidated" --> F
    F --> G
    E --> H
```
**Sources:** [src/config.rs:11-42](), [src/writers.rs:24-40]()

---

## Legacy Mode: High Granularity
Legacy mode is intended for small to medium-sized binaries. It prioritizes granularity, creating a distinct file for every function.

*   **Implementation**: The `run_legacy` function iterates over decompilation results (`DecResult`), creating a new file for each address (e.g., `401000.c`) inside the `decompile/` or `disassembly/` subdirectories [src/writers.rs:89-110]().
*   **Metadata**: It generates a `function_index.txt` which includes the relative path to the source file, allowing AI agents to locate specific logic quickly [src/writers.rs:136-145]().
*   **Trade-offs**: 
    *   **Pros**: Excellent for "slicing" context; AI can easily read only the functions it needs.
    *   **Cons**: Massive overhead on file systems when dealing with 50k+ functions; slower indexing for AI tools.

**Sources:** [src/writers.rs:89-156](), [README.md:165]()

---

## Consolidated Mode: Scalability & Performance
Consolidated mode was introduced to prevent the "140GB RAM explosion" observed in earlier versions when processing binaries with millions of functions [README.md:160-168]().

### Streaming Append Strategy
Unlike traditional exporters that might buffer the entire decompilation in memory, the `run_consolidated` function uses a `BufWriter` to stream every function into a single `decompiled.c` file [src/writers.rs:42-52]().

1.  **Header Injection**: For every function, a metadata block containing the name, address, and export type is written as a C comment [src/writers.rs:159-175]().
2.  **Memory Efficiency**: By using `OpenOptions::new().append(true)`, the system maintains a constant memory footprint regardless of whether it is processing the 1st or the 1,000,000th function [src/writers.rs:46-51]().
3.  **Short String Filtering**: To reduce token waste, strings shorter than `LARGE_STRING_MIN_LEN` (default: 4) are discarded [src/config.rs:72-73]().

### Sampled Call Graph
In large binaries, generating a full caller/callee map for every function is a CPU bottleneck. Consolidated mode switches to a BFS-sampled callgraph:
*   **Hops**: It performs a Breadth-First Search starting from entry points and exports, limited to `LARGE_CALLGRAPH_BFS_HOPS` (default: 3) [src/config.rs:68-69]().
*   **Node Limit**: The graph is capped at `LARGE_CALLGRAPH_MAX_NODES` (default: 5000) to ensure the output remains digestible for LLMs [src/config.rs:70-71]().

**Sources:** [src/writers.rs:42-86](), [src/config.rs:68-73](), [README.md:168-176]()

---

## Technical Comparison

The following table associates system behaviors with the specific code constants and functions that implement them.

| Feature | Legacy Code Entity | Consolidated Code Entity | Rationale |
| :--- | :--- | :--- | :--- |
| **File Output** | `run_legacy` [src/writers.rs:89]() | `run_consolidated` [src/writers.rs:42]() | File I/O vs. Streaming. |
| **Index Format** | `function_index.txt` | `function_list.txt` | Index contains paths; List is flat. |
| **Call Graph** | Full `callers`/`callees` per header | `callgraph.txt` (BFS) | Avoid $O(N^2)$ edge explosion. |
| **Memory Limit** | `DECOMPILE_CACHE_CLEAR_LEGACY` | `DECOMPILE_CACHE_CLEAR_CONSOLIDATED` | Consolidated flushes cache 5x more often [src/config.rs:82-84](). |

**Diagram: Entity Association for Mode Execution**
```mermaid
classDiagram
    class ExportMode {
        <<enumeration>>
        Auto
        Legacy
        Consolidated
        resolve(func_count)
    }
    class Writer {
        run(rx, mode)
        run_legacy(rx)
        run_consolidated(rx)
    }
    class DecResult {
        start_ea: u64
        name: String
        body: String
        export_type: ExportType
    }

    ExportMode ..> Writer : "Determines execution path"
    Writer "1" *-- "many" DecResult : "Consumes via mpsc::Receiver"
    Writer --> BufWriter : "Uses for O(1) streaming"
```
**Sources:** [src/config.rs:11-19](), [src/writers.rs:24-39](), [src/decompile.rs:22-30]()

---

# Page: Performance and Memory Architecture

# Performance and Memory Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/callgraph.rs](src/callgraph.rs)
- [src/decompile.rs](src/decompile.rs)
- [src/writers.rs](src/writers.rs)

</details>



The IDA NO MCP system is engineered to handle binary analysis at scale, moving away from the memory-intensive patterns of traditional IDA plugins. By adopting an **O(1) memory streaming approach** and a **decoupled producer-consumer threading model**, the system successfully processes binaries with millions of functions without the linear memory growth that typically leads to crashes on large targets.

## Streaming Architecture and O(1) Memory Goal

The core architectural shift in IDA NO MCP is the transition from "Collect-then-Write" to "Stream-on-Discovery." In legacy implementations, metadata for every function (callers, callees, names, addresses) was often stored in large dictionaries (e.g., `addr_to_info`) before being serialized to disk [README.md:168-170](). On binaries with over 20,000 functions, this resulted in memory consumption exceeding 140GB [README.md:160-160]().

The new architecture maintains a near-constant memory footprint by:
1.  **Streaming Append Writes**: In `consolidated` mode, the system opens a single file handle for `decompiled.c` and appends function bodies as they are decompiled, immediately freeing the string buffer [src/writers.rs:42-86]().
2.  **Flat Metadata**: Instead of building a complex in-memory graph, the system streams a `function_list.txt` or `function_index.txt` line-by-line [src/writers.rs:68-75]().
3.  **Chunked Memory Dumps**: Segment exports are processed in 1MB shards rather than loading entire segments into memory [README.md:196-196]().

### Data Flow: Producer-Consumer Model

The Rust implementation (`inp`) utilizes a multi-threaded pipeline to ensure that the IDA main thread (which is execution-restricted) is never blocked by disk I/O.

**Pipeline Synchronization Diagram**
```mermaid
graph TD
    subgraph "Main Thread (IDA/idalib)"
        A["run_decompile_pass"] -- "iterates" --> B["decompile_one"]
        B -- "Hex-Rays API" --> C["cfunc_t::pseudocode()"]
        C -- "DecResult" --> D["mpsc::channel (tx)"]
    end

    subgraph "Writer Thread"
        D -- "rx.iter()" --> E["Writer::run"]
        E -- "BufWriter" --> F["decompiled.c"]
        E -- "BufWriter" --> G["function_list.txt"]
    end

    [src/decompile.rs:64-74] --> D
    [src/writers.rs:34-39] --> E
```
*Sources: [src/decompile.rs:64-74](), [src/writers.rs:34-39]()*

## Threading and Safety

The Rust binary (`inp`) respects the threading constraints of `libidalib`. On macOS, IDA API calls must remain on the main thread due to Cocoa/NSApplication requirements [src/decompile.rs:3-8]().

| Entity | Role | Thread | Resource |
| :--- | :--- | :--- | :--- |
| `run_decompile_pass` | Orchestrator | Main | IDB Reference |
| `decompile_one` | Decompiler Driver | Main | Hex-Rays Engine |
| `mpsc::channel` | Data Bridge | Cross | `DecResult` DTOs |
| `Writer::run` | Disk Serializer | Worker | File System / BufWriter |

**Sources:** [src/decompile.rs:27-33](), [src/decompile.rs:64-74](), [src/writers.rs:24-31]()

## BFS Call Graph Sampling

On large binaries, generating a full cross-reference graph is an $O(F \cdot degree)$ operation that sinks CPU performance. IDA NO MCP replaces this with a **Sampled BFS** approach [src/callgraph.rs:3-7]().

The system identifies "Root" functions (publicly named exports or entry points) and performs a Breadth-First Search up to `LARGE_CALLGRAPH_BFS_HOPS` (defaulting to 3) [src/callgraph.rs:59-79](). This provides the AI with a navigable "skeleton" of the program's entry logic without the overhead of traversing the entire binary [src/callgraph.rs:6-7]().

**Call Graph Extraction Logic**
```mermaid
graph LR
    subgraph "src/callgraph.rs"
        Roots["Roots (Public Names)"] --> BFS["BFS Traversal"]
        BFS -- "hop < 3" --> Callees["callees_of()"]
        Callees -- "XRefQuery::ALL" --> Filter["is_code()"]
        Filter --> Edge["Stream to callgraph.txt"]
    end
    
    subgraph "Guard Rails"
        Limit["LARGE_CALLGRAPH_MAX_NODES"]
        Patho["Pathological Function Guard (>4096 xrefs)"]
    end

    BFS -.-> Limit
    Callees -.-> Patho
```
*Sources: [src/callgraph.rs:17-23](), [src/callgraph.rs:43-45](), [src/callgraph.rs:79-82]()*

## Large Binary Optimizations

To avoid "Token Explosions" and "Memory Explosions," the system applies several strategies when the function count exceeds `LARGE_BINARY_FUNC_THRESHOLD` (20,000 functions) [README.md:164-166]():

1.  **Consolidated Mode**: Switches from thousands of small `.c` files to a single `decompiled.c`. This is significantly more efficient for AI IDEs like Cursor or Claude Code to index [README.md:19-19](), [README.md:166-166]().
2.  **String Filtering**: In large binaries, short strings are often noise. The system applies `LARGE_STRING_MIN_LEN` to filter the `strings.txt` output [README.md:174-176]().
3.  **Memory Dump Suppression**: The `memory/` directory is skipped by default in `consolidated` mode, as raw hex dumps provide low value relative to their high token cost in large binaries [README.md:173-173]().
4.  **Instruction Guard**: Functions exceeding `MAX_FUNC_SIZE_FOR_DECOMPILE` are automatically diverted to `disassembly_fallback` to prevent Hex-Rays from hanging the process [src/decompile.rs:137-140](), [src/decompile.rs:170-179]().

## Cache and Recovery Strategies

The writer implementation uses `BufWriter` to batch disk writes, typically at 64KB increments [src/writers.rs:10-12](). This provides a balance between I/O performance and crash resilience.
*   **Progress Tracking**: The `function_list.txt` is flushed frequently so that if a process is killed, the user can see exactly where the export stopped [src/writers.rs:83-85]().
*   **Forced Re-export**: The `--force` flag in the Rust binary allows bypassing existing metadata to perform a clean sweep of the IDB [README.md:121-121]().

**Sources:** [README.md:160-177](), [src/callgraph.rs:1-120](), [src/decompile.rs:1-130](), [src/writers.rs:1-155]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This page provides high-level instructions for setting up and running **IDA NO MCP**. As a dual-track project, it offers both a Python plugin for interactive GUI use and a Rust-based standalone binary for high-performance batch processing and large binary handling.

For deep technical details on each implementation, refer to the child pages:
*   [Using the Python Plugin (INP.py)](#3.1)
*   [Using the Rust Binary (inp)](#3.2)

---

## Prerequisites

Regardless of the version used, the system requires an installed version of **IDA Pro** (v9.x recommended for Rust) and optionally the **Hex-Rays Decompiler**.

| Requirement | Python Plugin (`INP.py`) | Rust Binary (`inp`) |
| :--- | :--- | :--- |
| **IDA Pro** | Required (GUI or `idat`) | Required (Runtime dependency) |
| **Hex-Rays** | Optional (Graceful fallback) | Optional (Graceful fallback) |
| **Environment** | IDA Python (Built-in) | `IDADIR`, `LIBCLANG_PATH` (Build-time) |
| **OS Support** | Windows, Linux, macOS | Native build required per platform |

**Sources:** [README.md:58-75](), [README_EN.md:48-50]()

---

## Architecture Overview

IDA NO MCP bridges the gap between IDA's internal database and AI-native text environments. The following diagram illustrates how the two implementations relate to the IDA ecosystem and the final output.

### System Interaction Diagram
```mermaid
graph TD
    subgraph "IDA Environment"
        IDB[".i64 / .idb Database"]
        IDA_CORE["IDA Core Engine"]
        HEXRAYS["Hex-Rays Decompiler"]
    end

    subgraph "IDA NO MCP Implementations"
        PY_PLUG["Python Plugin: INP.py"]
        RS_BIN["Rust Binary: inp"]
    end

    subgraph "Output Space"
        EXPORT_DIR["export-for-ai/"]
        AGENTS_MD["AGENTS.md (Navigation)"]
        DECOMP_C["decompiled.c / decompile/*.c"]
        META["strings.txt, imports.txt, etc."]
    end

    IDB --> IDA_CORE
    IDA_CORE --> PY_PLUG
    IDA_CORE --> RS_BIN
    HEXRAYS -.-> PY_PLUG
    HEXRAYS -.-> RS_BIN

    PY_PLUG --> EXPORT_DIR
    RS_BIN --> EXPORT_DIR

    EXPORT_DIR --> AGENTS_MD
    EXPORT_DIR --> DECOMP_C
    EXPORT_DIR --> META

    style PY_PLUG stroke-dasharray: 5 5
    style RS_BIN stroke-dasharray: 5 5
```
**Sources:** [README.md:21-30](), [README_EN.md:13-15]()

---

## Implementation Selection

Choose the implementation based on your specific use case:

### 1. Python Plugin (`INP.py`)
Best for **small to medium binaries** and active analysis sessions within the IDA GUI.
*   **Trigger:** `Ctrl-Shift-E` or `Edit -> Plugins -> Export for AI`.
*   **Headless:** Supports batch processing via `idat -S`.
*   **Constraint:** May cause IDA to hang on binaries with 100MB+ or 20k+ functions due to single-threaded GUI limitations.
*   **Details:** See [Using the Python Plugin (INP.py)](#3.1).

**Sources:** [README.md:25-27](), [README.md:127-136]()

### 2. Rust Binary (`inp`)
Best for **large binaries, automation, and CI/CD pipelines**.
*   **Performance:** ~20% faster throughput than Python (approx. 150 functions/sec).
*   **Stability:** Runs outside the IDA process, preventing GUI lockups.
*   **Feature:** Includes `--skip-analysis` to bypass time-consuming initial IDA auto-analysis on massive files.
*   **Details:** See [Using the Rust Binary (inp)](#3.2).

**Sources:** [README.md:28-30](), [README.md:46-54](), [README.md:110-111]()

---

## Common Export Logic

Both implementations share the same core logic for handling large binaries and organizing data for AI consumption.

### Export Modes Mapping
The system automatically transitions between `legacy` and `consolidated` modes based on the `LARGE_BINARY_FUNC_THRESHOLD` (default 20,000 functions).

| Logic Entity | Code Implementation | Purpose |
| :--- | :--- | :--- |
| `auto` Mode | `ExportMode::Auto` | Heuristic selection based on function count. |
| `legacy` Mode | `run_legacy` / `_FuncExportJob` | Per-function files; high granularity. |
| `consolidated` Mode | `run_consolidated` | Single `decompiled.c`; constant memory usage. |
| `AGENTS.md` | `write_agents_md` | AI-readable documentation of the export. |

**Sources:** [README.md:158-166](), [src/main.rs:1-50](), [oldpython/INP.py:176-177]()

### Natural Language to Code Entity Space
This diagram maps high-level user goals to the specific code entities responsible for execution.

```mermaid
graph LR
    subgraph "User Goal (Natural Language)"
        START["'I want to export this IDB'"]
        BIG["'This file is too huge'"]
        SPEED["'I need it faster'"]
    end

    subgraph "Code Entity Space"
        PLUGIN["ExportForAIPlugin (INP.py)"]
        SKIP_A["--skip-analysis (src/config.rs)"]
        CONSOL["run_consolidated (src/writers.rs)"]
        THREAD["rayon / ThreadPoolExecutor"]
    end

    START --> PLUGIN
    BIG --> SKIP_A
    BIG --> CONSOL
    SPEED --> THREAD
```
**Sources:** [README.md:107-121](), [src/config.rs:5-25](), [oldpython/INP.py:286-300]()

---

# Page: Using the Python Plugin (INP.py)

# Using the Python Plugin (INP.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [oldpython/INP.py](oldpython/INP.py)

</details>



The `INP.py` script is the primary Python-based implementation of the IDA NO MCP export pipeline. It provides a non-blocking, GUI-integrated experience for exporting IDA Pro database (IDB) metadata and decompiled code into an AI-ready format. It is designed to handle large binaries by implementing a throttled, timer-driven execution model that prevents IDA's UI from freezing during long-running exports.

## Installation and GUI Integration

The plugin can be installed by placing the script into the IDA plugins directory. Once installed, it registers itself as a standard IDA plugin that can be triggered via the menu or a hotkey.

*   **Windows**: `%APPDATA%\Hex-Rays\IDA Pro\plugins\` [[oldpython/INP.py:23-23]()]
*   **Linux/macOS**: `~/.idapro/plugins/` [[oldpython/INP.py:24-24]()]
*   **Hotkey**: `Ctrl-Shift-E` [[oldpython/INP.py:28-28]()]
*   **Menu Path**: `Edit` -> `Plugins` -> `Export for AI` [[oldpython/INP.py:29-29]()]

### Headless and Batch Mode
`INP.py` supports execution in headless environments using the IDA executable (`idat` or `ida`) with the `-S` flag. When executed this way, the script detects the absence of a GUI and runs the export synchronously.

**Example Command:**
```bash
idat64 -A -S"/path/to/INP.py" my_binary.i64
```
*Source: [oldpython/INP.py:1186-1200]()*

## Configuration Constants

The behavior of the plugin is controlled by a set of constants defined at the top of the file. These parameters allow users to tune performance and safety thresholds based on their hardware and the complexity of the target binary.

| Constant | Default Value | Description |
| :--- | :--- | :--- |
| `WORKER_COUNT` | `CPU_COUNT - 1` | Number of threads for parallel I/O operations. [[oldpython/INP.py:31-31]()] |
| `MAX_FUNC_SIZE_FOR_DECOMPILE` | `16 KB` | Threshold to skip Hex-Rays and fallback to disassembly for massive functions. [[oldpython/INP.py:35-35]()] |
| `MAX_FUNC_INSN_COUNT` | `3000` | Instruction count limit to prevent decompiler hangs, especially in Go binaries. [[oldpython/INP.py:36-36]()] |
| `DECOMPILE_TIME_LIMIT` | `15s` | Timeout per function before adding it to the `.decompile_blacklist`. [[oldpython/INP.py:37-37]()] |
| `LARGE_BINARY_FUNC_THRESHOLD` | `20,000` | Function count limit that triggers `consolidated` mode in `auto` setting. [[oldpython/INP.py:49-49]()] |

*Source: [oldpython/INP.py:31-67]()*

## Execution Flow and Data Architecture

The plugin utilizes a state-machine approach managed by the `_ExportPipeline` class. This class handles the transition between different export phases (Metadata, Functions, Call Graph, Memory) and ensures that the IDA main thread remains responsive.

### Bridge: GUI to Internal Pipeline
The following diagram illustrates how user actions or CLI invocations map to the internal execution logic.

**GUI/CLI to Pipeline Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User presses Ctrl-Shift-E"]
        B["User runs idat -S INP.py"]
    end

    subgraph "Code Entity Space"
        A --> C["ExportForAIPlugmod.run()"]
        B --> D["__main__ CLI entry"]
        
        C --> E["do_export()"]
        D --> F["do_export_sync()"]
        
        E --> G["_ExportPipeline class"]
        F --> G
        
        G --> H["_on_timer_tick()"]
        G --> I["_FuncExportJob"]
    end
```
*Sources: [oldpython/INP.py:1080-1110](), [oldpython/INP.py:1186-1200](), [oldpython/INP.py:843-850]()*

### Export Pipeline Phases
The export process is divided into discrete steps to manage memory and provide progress updates to the user.

1.  **Initialization**: The plugin determines the `EXPORT_MODE` (Legacy vs. Consolidated) based on the function count [[oldpython/INP.py:169-179]()].
2.  **Metadata Export**: `export_strings()`, `export_imports()`, and `export_exports()` are called to generate initial text artifacts [[oldpython/INP.py:880-885]()].
3.  **Function Processing**: The pipeline iterates through all functions. For each, it creates a `_FuncExportJob`. If a function is too large or blacklisted, it falls back to `ida_lines` for disassembly [[oldpython/INP.py:465-480]()].
4.  **Memory Hexdump**: The `export_memory()` function iterates through segments and writes 1MB chunks to the `memory/` directory [[oldpython/INP.py:726-735]()].
5.  **Finalization**: Generates `AGENTS.md` and displays a summary dialog using `ida_kernwin.info()` [[oldpython/INP.py:970-985]()].

**Pipeline State Transitions**
```mermaid
stateDiagram-v2
    [*] --> PHASE_INIT: do_export()
    PHASE_INIT --> PHASE_METADATA: Collect function list
    PHASE_METADATA --> PHASE_FUNCS: export_strings/imports/exports
    PHASE_FUNCS --> PHASE_CALLGRAPH: Process _FuncExportJob batch
    PHASE_CALLGRAPH --> PHASE_MEMORY: export_callgraph()
    PHASE_MEMORY --> PHASE_DONE: export_memory()
    PHASE_DONE --> [*]: show_stats()
```
*Sources: [oldpython/INP.py:865-980]()*

## Key Implementation Details

### Non-Blocking Timer Logic
In GUI mode, the plugin uses `ida_kernwin.register_timer`. Every tick (controlled by `LARGE_BATCH_PER_TICK`), it processes a slice of functions. This prevents the IDA "Application Not Responding" state during long exports of binaries with 50,000+ functions.
*Source: [oldpython/INP.py:910-930]()*

### The _FuncExportJob Class
This class encapsulates the logic for a single function's export. It attempts to use `ida_hexrays.decompile()`. If the decompiler returns `None` or takes longer than `DECOMPILE_TIME_LIMIT`, it records the failure and switches to a disassembly fallback.
*Source: [oldpython/INP.py:380-450]()*

### Memory Management
To avoid memory exhaustion, the plugin explicitly calls `gc.collect()` and clears Hex-Rays caches using `DECOMPILE_CACHE_CLEAR_CONSOLIDATED` intervals [[oldpython/INP.py:58-59]()]. It also utilizes a `ThreadPoolExecutor` for writing files to disk, offloading I/O latency from the IDA main thread [[oldpython/INP.py:31-32]()].

| Function | File:Line | Role |
| :--- | :--- | :--- |
| `_resolve_export_mode` | `INP.py:169` | Decides between single file or multi-file output. |
| `get_callers` / `get_callees` | `INP.py:200-225` | Extracts Xrefs to build the context headers for AI. |
| `ensure_dir` | `INP.py:148` | Validates directory writability and handles unmounted drives. |
| `export_memory` | `INP.py:726` | Implements the 1MB sharding logic for memory dumps. |

*Sources: [oldpython/INP.py:169-179](), [oldpython/INP.py:200-225](), [oldpython/INP.py:148-167](), [oldpython/INP.py:726-760]()*

---

# Page: Using the Rust Binary (inp)

# Using the Rust Binary (inp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [build.rs](build.rs)

</details>



The Rust implementation of IDA NO MCP, referred to as the `inp` binary, is a standalone command-line tool designed for high-performance, batch-oriented, or large-scale binary exports [README.md:21-28](). Unlike the Python plugin which runs inside the IDA process, the Rust binary interfaces with IDA via `idalib`, allowing it to bypass GUI-related performance bottlenecks and manage memory more efficiently during the analysis of massive binaries [README.md:27-30]().

### Environmental Setup and Prerequisites

Building and running the `inp` binary requires a local installation of IDA Pro 9.x, as the binary links against proprietary IDA libraries (`libida`, `libidalib`) that are not redistributable [README.md:60-63]().

#### 1. Environment Variables
Before building or running, you must define the `IDADIR` variable to point to your IDA installation directory. This allows the build system to locate the necessary SDK headers and libraries [build.rs:1-4]().

| Platform | Variable | Example Value |
| :--- | :--- | :--- |
| **macOS** | `IDADIR` | `"/Applications/IDA Professional 9.3.app/Contents/MacOS"` |
| **Linux** | `IDADIR` | `"/home/user/idapro-9.3"` |
| **Windows** | `$env:IDADIR` | `"C:\Program Files\IDA Professional 9.3"` |

#### 2. Dynamic Linker Path
To run the compiled binary, the OS dynamic linker must be able to find IDA's shared libraries at runtime [README.md:103-105]().
*   **macOS**: `export DYLD_LIBRARY_PATH="$IDADIR"`
*   **Linux**: `export LD_LIBRARY_PATH="$IDADIR"`
*   **Windows**: Ensure `$IDADIR` is in your `%PATH%`.

Sources: [README.md:76-82](), [README.md:103-105](), [build.rs:1-6]()

---

### Building the Binary

The project uses `cargo` and `idalib-build` to configure linkage against the IDA SDK [Cargo.toml:17-19]().

1.  **Install LLVM/Clang**: Required by `bindgen` to process IDA headers [README.md:60-61]().
    *   **macOS**: `export LIBCLANG_PATH="/Library/Developer/CommandLineTools/usr/lib"`
    *   **Linux**: `sudo apt-get install libclang-dev`
2.  **Compile**:
    ```bash
    cargo build --release
    ```
    The resulting binary will be located at `target/release/inp` (or `inp.exe` on Windows) [README.md:83-85]().

Sources: [README.md:60-85](), [Cargo.toml:1-23](), [.github/workflows/release.yml:68-92]()

---

### Command Line Interface (CLI)

The `inp` binary uses `clap` for argument parsing [Cargo.toml:13](). It accepts a path to a binary file or an existing IDA database (`.i64`).

#### CLI Flags and Options
| Flag | Description |
| :--- | :--- |
| `<INPUT>` | Path to the binary or `.i64` database to process. |
| `-o`, `--output` | Output directory. Defaults to `<input>_export_for_ai`. [README.md:118]() |
| `--mode` | Export mode: `auto` (default), `legacy`, or `consolidated`. [README.md:119]() |
| `-a`, `--skip-analysis` | Skips IDA's initial auto-analysis. **Mandatory for large binaries** to prevent 15+ minute hangs. [README.md:120]() |
| `--force` | Forces re-export even if the output directory exists. [README.md:121]() |

#### Execution Logic Diagram
The following diagram illustrates how the `inp` binary initializes the IDA environment and processes the input.

**Binary Execution Flow**
```mermaid
graph TD
    Start["main()"] --> InitIDALib["idalib::prepare()"]
    InitIDALib --> ParseArgs["clap: Parse CLI Args"]
    ParseArgs --> ResolveMode["Config::resolve_mode()"]
    ResolveMode --> OpenIDB["idalib::IDB::open()"]
    OpenIDB --> SkipCheck{"--skip-analysis?"}
    SkipCheck -- "Yes" --> Pipeline["Run Export Pipeline"]
    SkipCheck -- "No" --> WaitAnalysis["wait_for_analysis()"]
    WaitAnalysis --> Pipeline
    Pipeline --> Finish["Exit"]

    subgraph "Export Pipeline"
        P1["func_discover::discover_all()"]
        P2["metadata::run_all()"]
        P3["decompile::run_decompile_pass()"]
        P4["agents_md::write_agents_md()"]
        P1 --> P2 --> P3 --> P4
    end
```
Sources: [README.md:107-121](), [Cargo.toml:11-15]()

---

### Implementation Detail: Data Flow

The Rust binary implements a producer-consumer style pipeline to maximize throughput while maintaining a constant memory footprint.

#### Data Flow and Entity Mapping
This diagram maps the high-level stages of the Rust binary to the specific code entities responsible for them.

**System to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Discovery["Function Discovery"]
        Strings["String Extraction"]
        Logic["Decompilation"]
        Writing["File Writing"]
    end

    subgraph "Code Entity Space (inp)"
        FD["src/func_discover.rs: discover_all()"]
        MD["src/metadata.rs: export_strings()"]
        DC["src/decompile.rs: run_decompile_pass()"]
        WR["src/writers.rs: Writer trait"]
    end

    Discovery -.-> FD
    Strings -.-> MD
    Logic -.-> DC
    Writing -.-> WR

    FD -- "Vec<DiscoveredFunc>" --> DC
    DC -- "DecResult" --> WR
```

#### Key Components
1.  **Function Discovery (`src/func_discover.rs`)**: Iterates through the IDB to identify functions, filtering out library code (`FUNC_LIB`) and thunks (`FUNC_THUNK`) [README.md:192]().
2.  **Decompilation Engine (`src/decompile.rs`)**: Orchestrates the Hex-Rays decompiler. If decompilation fails, it triggers a `disassembly_fallback` to ensure the AI still receives functional context [README.md:185]().
3.  **Writers (`src/writers.rs`)**: Handles the actual I/O. In `consolidated` mode, it uses a `BufWriter` to append decompiled code to a single `decompiled.c` file, avoiding the overhead of thousands of small file handles [README.md:170-171]().

Sources: [README.md:158-176](), [README.md:181-196]()

---

### Platform-Specific Notes

The binary behavior and requirements vary slightly across operating systems due to how `idalib` interfaces with the host's IDA installation.

| Platform | Linkage Method | Runtime Requirement |
| :--- | :--- | :--- |
| **macOS** | Mach-O rpath | Requires `DYLD_LIBRARY_PATH` or IDA installed in standard path. [README.md:104]() |
| **Linux** | ELF rpath | Requires `LD_LIBRARY_PATH` to point to IDA's `.so` files. [README.md:105]() |
| **Windows** | PE Import Table | Requires IDA's `.dll` files to be in the system PATH or same directory. [README.md:96]() |

> [!IMPORTANT]
> **Cross-Compilation Warning**: You cannot cross-compile the binary (e.g., building a Windows `.exe` on macOS). The build process requires native access to the IDA SDK and libraries of the target platform to successfully link and generate the `bindgen` bindings [README.md:62-63]().

Sources: [README.md:60-65](), [README.md:91-98](), [.github/workflows/release.yml:3-18]()

---

# Page: Python Plugin Reference (INP.py)

# Python Plugin Reference (INP.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oldpython/INP.py](oldpython/INP.py)

</details>



This document provides comprehensive technical documentation of the `INP.py` script, the Python-based implementation of the IDA NO MCP system. It serves as a self-contained data extraction engine that transforms IDA's internal database into AI-consumable text artifacts.

For detailed information about specific subsystems:
- **Main Execution Flow and Plugin Architecture**: Document the `ExportForAIPlugin`/`ExportForAIPlugmod` entry points, the non-blocking timer-driven `_ExportPipeline`, phase management, and the standalone `__main__` CLI mode. See [Main Execution Flow and Plugin Architecture](#4.1).
- **Function Decompilation Export**: Detail the `_FuncExportJob` system, Hex-Rays integration, `DECOMP_NO_WAIT` flag, crash blacklist, disassembly fallback, and parallel I/O. See [Function Decompilation Export](#4.2).
- **String, Symbol, and Pointer Export**: Document `export_strings()`, `export_imports()`, `export_exports()`, and `export_pointers()` functions. See [String, Symbol, and Pointer Export](#4.3).
- **Memory Dump and Call Graph Export**: Explain `export_memory()` (segment iteration, 1MB chunking) and `export_callgraph()` (BFS sampling). See [Memory Dump and Call Graph Export](#4.4).
- **Utility Functions and Helpers**: Document helper functions like `get_idb_directory()`, `ensure_dir()`, and `AGENTS.md` generation. See [Utility Functions and Helpers](#4.5).

---

## Script Overview

The `INP.py` script is a high-performance exporter that uses a non-blocking, timer-driven architecture to avoid freezing the IDA UI. It supports two primary modes: **Legacy** (per-function files) and **Consolidated** (single large source file), automatically switching based on binary size [oldpython/INP.py:40-49]().

| Property | Value |
|----------|-------|
| **File Location** | `oldpython/INP.py` |
| **Execution Model** | Plugin (UI) or Script (Headless) |
| **Concurrency** | `ThreadPoolExecutor` for I/O [oldpython/INP.py:26](), Timer for UI |
| **Default Mode** | `auto` (switches at 20,000 functions) [oldpython/INP.py:49]() |

**Sources:** [oldpython/INP.py:1-60]()

---

## Architecture and Data Flow

The architecture bridges the gap between IDA's internal representation and the AI-ready text files. It utilizes a producer-consumer model for decompilation and a sequential pipeline for metadata.

### Natural Language to Code Entity Mapping

This diagram maps high-level system requirements to specific Python classes and functions within `INP.py`.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        UI["Non-blocking UI"]
        DECOMP["Safe Decompilation"]
        STRINGS["String Extraction"]
        MEM["Memory Dumping"]
    end

    subgraph "Code Entity Space (INP.py)"
        Pipeline["_ExportPipeline (Timer-driven)"]
        Job["_FuncExportJob"]
        FuncStrings["export_strings()"]
        FuncMem["export_memory()"]
        HexRays["ida_hexrays.decompile()"]
    end

    UI --> Pipeline
    DECOMP --> Job
    Job --> HexRays
    STRINGS --> FuncStrings
    MEM --> FuncMem
```
**Sources:** [oldpython/INP.py:286-1180]()

### System Component Interaction

The following diagram illustrates how the core components interact during a typical export run.

```mermaid
graph LR
    subgraph "IDA API"
        IDA_Core["IDA Core / IDB"]
        HexRays_Plugin["Hex-Rays Decompiler"]
    end

    subgraph "INP.py Logic"
        Entry["ExportForAIPlugin"]
        Pipeline["_ExportPipeline"]
        Worker["ThreadPoolExecutor"]
    end

    subgraph "File System"
        AgentsMD["AGENTS.md"]
        DecompC["decompiled.c"]
        MetaFiles["strings.txt / imports.txt"]
    end

    Entry -->|"starts"| Pipeline
    Pipeline -->|"queries"| IDA_Core
    Pipeline -->|"triggers"| HexRays_Plugin
    Pipeline -->|"offloads I/O"| Worker
    Worker -->|"writes"| DecompC
    Pipeline -->|"generates"| AgentsMD
    Pipeline -->|"writes"| MetaFiles
```
**Sources:** [oldpython/INP.py:30-32](), [oldpython/INP.py:730-800](), [oldpython/INP.py:1000-1150]()

---

## Key Configuration Constants

The script behavior is governed by several tunable constants at the top of the file:

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_FUNC_SIZE_FOR_DECOMPILE` | `16 * 1024` | Skip decompilation for functions > 16KB to prevent crashes [oldpython/INP.py:35]() |
| `MAX_FUNC_INSN_COUNT` | `3000` | Skip decompilation for functions with > 3000 instructions [oldpython/INP.py:36]() |
| `DECOMPILE_TIME_LIMIT` | `15` | Timeout in seconds for a single function [oldpython/INP.py:37]() |
| `LARGE_BINARY_FUNC_THRESHOLD` | `20000` | Threshold to switch to `consolidated` mode [oldpython/INP.py:49]() |
| `WORKER_COUNT` | `CPU - 1` | Parallel threads for writing files [oldpython/INP.py:31]() |

**Sources:** [oldpython/INP.py:31-58]()

---

## Core Component Summary

### Pipeline Management
The `_ExportPipeline` class manages the state machine of the export process. It iterates through phases (Strings, Imports, Exports, Memory, Callgraph, Decompile) using an `ida_kernwin.register_timer` to keep the IDA UI responsive [oldpython/INP.py:730-980]().

### Function Decompilation
The `_FuncExportJob` handles the actual interaction with `ida_hexrays.decompile()`. It implements safety checks, such as checking against a `.decompile_blacklist` file to avoid re-crashing on known problematic functions [oldpython/INP.py:340-450]().

### Memory and Symbols
Functions like `export_memory()` and `export_strings()` perform direct iteration over IDA's segments and string sub-systems. `export_memory()` shards output into 1MB chunks to keep file sizes manageable for AI context windows [oldpython/INP.py:640-720]().

### Output Generation
The script concludes by generating an `AGENTS.md` file, which acts as a "ReadMe" for AI agents, explaining the directory structure and how to navigate the exported data [oldpython/INP.py:1020-1080]().

**Sources:** [oldpython/INP.py:340-1080]()

---

# Page: Main Execution Flow and Plugin Architecture

# Main Execution Flow and Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oldpython/INP.py](oldpython/INP.py)

</details>



## Purpose and Scope

This page documents the main execution flow and architectural design of the `INP.py` script. It covers the dual-mode entry points (UI Plugin vs. Standalone CLI), the non-blocking timer-driven pipeline used for long-running exports, and the phase management system that coordinates metadata extraction and decompilation.

---

## Plugin Architecture and Entry Points

`INP.py` is designed to function both as a standard IDA Pro plugin and as a standalone script for headless/batch processing.

### UI Plugin Mode (`ExportForAIPlugin`)
The script implements the `ida_idaapi.plugin_t` interface via the `ExportForAIPlugin` class [INP.py:1260-1288]().
- **Trigger**: Activated via the `run()` method, typically bound to the hotkey `Ctrl-Shift-E` [INP.py:1278]().
- **Architecture**: In IDA 7.0+, it utilizes `ida_idaapi.plugmod_t` (via `ExportForAIPlugmod`) to maintain state across invocations [INP.py:1242-1258]().
- **Execution**: The `run()` method invokes `do_export(mode=EXPORT_MODE_AUTO)`, which launches the non-blocking asynchronous pipeline [INP.py:1257]().

### Standalone CLI Mode (`__main__`)
The script supports direct execution via IDA's command line (e.g., `idat -S` or pasting into the console) [INP.py:1291-1306]().
- **Logic**: If `__name__ == "__main__"`, it checks if the script was invoked with arguments (simulating CLI flags).
- **Execution**: It calls `do_export_sync()`, a blocking version of the pipeline suitable for batch scripts where the process should exit only after completion [INP.py:1298]().

**Sources:** [oldpython/INP.py:1242-1288](), [oldpython/INP.py:1291-1306]()

---

## The Export Pipeline (`_ExportPipeline`)

The core of the plugin is the `_ExportPipeline` class [oldpython/INP.py:1085-1215](). This class manages the state machine for the export process, ensuring that IDA's UI remains responsive during long-running decompilation tasks.

### Phase Management
The pipeline progresses through four distinct phases defined in the `PHASE_*` constants:
1. **`PHASE_INIT`**: Resolves the export mode (Legacy vs. Consolidated) and creates the directory structure [oldpython/INP.py:1120-1135]().
2. **`PHASE_METADATA`**: Synchronously exports strings, imports, exports, and memory dumps [oldpython/INP.py:1137-1147]().
3. **`PHASE_DECOMPILE`**: The primary asynchronous phase where functions are decompiled in batches [oldpython/INP.py:1149-1165]().
4. **`PHASE_FINALIZE`**: Generates the `AGENTS.md` guide and cleans up resources [oldpython/INP.py:1167-1175]().

### Non-Blocking Execution via Timer
To prevent IDA from freezing, the pipeline uses `ida_kernwin.register_timer` [oldpython/INP.py:1115]().
- **Mechanism**: The `_on_tick()` callback is fired every 50ms [oldpython/INP.py:1177-1199]().
- **Batching**: In the decompilation phase, it processes `LARGE_BATCH_PER_TICK` (default: 8) functions per tick [oldpython/INP.py:53]().
- **Thread Safety**: While decompilation occurs in the main thread (required by Hex-Rays), I/O operations are offloaded to a `ThreadPoolExecutor` [oldpython/INP.py:26](), [oldpython/INP.py:31]().

**Sources:** [oldpython/INP.py:1085-1115](), [oldpython/INP.py:1120-1175](), [oldpython/INP.py:1177-1199]()

---

## Data Flow and Logic Bridge

The following diagrams map the high-level system concepts to the specific code entities that implement them.

### UI to Pipeline Transition
This diagram shows how a user interaction triggers the internal state machine.

```mermaid
flowchart TD
    User["User presses Ctrl-Shift-E"] --> Plugin["ExportForAIPlugin.run()"]
    Plugin --> DoExport["do_export(mode)"]
    DoExport --> PipelineInit["_ExportPipeline.__init__"]
    PipelineInit --> Timer["ida_kernwin.register_timer(50, _on_tick)"]
    
    subgraph "Internal Pipeline Loop (_on_tick)"
        Tick["_on_tick()"] --> PhaseSwitch{"Check self.phase"}
        PhaseSwitch -->|PHASE_INIT| P1["_run_init_phase()"]
        PhaseSwitch -->|PHASE_METADATA| P2["_run_metadata_phase()"]
        PhaseSwitch -->|PHASE_DECOMPILE| P3["_run_decompile_phase()"]
        PhaseSwitch -->|PHASE_FINALIZE| P4["_run_finalize_phase()"]
    end
    
    P4 --> Unreg["unregister_timer()"]
```
**Sources:** [oldpython/INP.py:1085-1115](), [oldpython/INP.py:1177-1200](), [oldpython/INP.py:1278]()

### Export Mode Resolution Logic
The system automatically decides between "Legacy" (many files) and "Consolidated" (one big file) based on binary size.

```mermaid
flowchart TD
    Start["do_export(mode='auto')"] --> Count["Get total functions: len(list(idautils.Functions()))"]
    Count --> Threshold{"Count > LARGE_BINARY_FUNC_THRESHOLD (20,000)?"}
    Threshold -->|Yes| ModeC["Set mode = EXPORT_MODE_CONSOLIDATED"]
    Threshold -->|No| ModeL["Set mode = EXPORT_MODE_LEGACY"]
    ModeC --> Pipe["Initialize _ExportPipeline(mode)"]
    ModeL --> Pipe
```
**Sources:** [oldpython/INP.py:49](), [oldpython/INP.py:169-179](), [oldpython/INP.py:1222-1235]()

---

## Key Functions and Implementation Details

### `do_export` vs `do_export_sync`
- **`do_export(mode)`**: The standard entry point for UI usage. It instantiates the pipeline and starts the timer. It returns immediately, allowing the user to continue using IDA while the export runs in the background [oldpython/INP.py:1222-1229]().
- **`do_export_sync(mode)`**: Used for CLI/Headless mode. It runs a manual `while` loop that calls the pipeline's `_on_tick()` method repeatedly until the phase reaches `PHASE_DONE`. This ensures the script doesn't terminate before the export finishes [oldpython/INP.py:1231-1240]().

### Pipeline State Summary Table

| State Variable | Purpose | Reference |
| :--- | :--- | :--- |
| `self.phase` | Tracks current execution stage (Init, Metadata, Decompile, Finalize) | [INP.py:1093]() |
| `self.mode` | Stores the resolved `legacy` or `consolidated` mode | [INP.py:1094]() |
| `self.funcs` | List of all function effective addresses (`ea`) to process | [INP.py:1096]() |
| `self.idx` | Pointer to the current function in `self.funcs` being decompiled | [INP.py:1097]() |
| `self.executor` | `ThreadPoolExecutor` for parallel file writing | [INP.py:1100]() |
| `self.stats` | Dictionary tracking success, skips, and failures | [INP.py:1104]() |

### Memory Management during Flow
To prevent memory exhaustion during massive exports, the flow includes explicit cache clearing:
- **`clear_undo_buffer()`**: Called periodically to trigger Python garbage collection [oldpython/INP.py:182-188]().
- **Hex-Rays Cache**: The pipeline monitors `self.idx` and calls `ida_hexrays.clear_cached_cfuncs()` every `DECOMPILE_CACHE_CLEAR_CONSOLIDATED` (100) or `DECOMPILE_CACHE_CLEAR_LEGACY` (500) functions to release decompiler memory [oldpython/INP.py:54-58](), [oldpython/INP.py:650-655]().

**Sources:** [oldpython/INP.py:54-58](), [oldpython/INP.py:1085-1108](), [oldpython/INP.py:1222-1240]()

---

# Page: Function Decompilation Export

# Function Decompilation Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oldpython/INP.py](oldpython/INP.py)

</details>



This document details the function decompilation export system implemented via the `_FuncExportJob` and `_ExportPipeline` classes. This component is responsible for transforming binary assembly code into human-readable C pseudocode or disassembly, managing Hex-Rays integration, handling parallel I/O, and ensuring stability through crash blacklisting and complexity thresholds.

## System Overview

The decompilation system utilizes a producer-consumer model to manage the high computational cost of Hex-Rays decompilation. It iterates through all functions, applying heuristics to decide between decompilation and disassembly fallback, and streams the results to disk.

```mermaid
graph TB
    subgraph "Execution Orchestration [_ExportPipeline]"
        Timer["UI Timer Tick"]
        Batch["Process Batch (LARGE_BATCH_PER_TICK)"]
        Job["_FuncExportJob.run()"]
    end

    subgraph "Decision Logic [FuncExportJob]"
        CheckBlacklist{"In Blacklist?"}
        CheckSize{"Size < MAX_FUNC_SIZE?"}
        CheckInsn{"Insn < MAX_FUNC_INSN_COUNT?"}
        TryDecomp["ida_hexrays.decompile()"]
        Fallback["Disassembly Fallback"]
    end

    subgraph "Output Pipeline"
        IO_Pool["ThreadPoolExecutor (WORKER_COUNT)"]
        Writer["Disk Write (.c / .asm)"]
        Index["Streaming function_index.txt"]
    end

    Timer --> Batch
    Batch --> Job
    Job --> CheckBlacklist
    CheckBlacklist -->|"No"| CheckSize
    CheckSize -->|"Yes"| CheckInsn
    CheckInsn -->|"Yes"| TryDecomp
    TryDecomp -->|"Success"| IO_Pool
    TryDecomp -->|"Timeout/Fail"| Fallback
    CheckSize -->|"No"| Fallback
    CheckInsn -->|"No"| Fallback
    Fallback --> IO_Pool
    IO_Pool --> Writer
    IO_Pool --> Index
```

**Sources:** [oldpython/INP.py:31-67](), [oldpython/INP.py:557-640](), [oldpython/INP.py:840-910]()

## Hex-Rays Integration and Safety Flags

The system integrates with Hex-Rays using specific flags to ensure IDA remains responsive and handles modern binary features.

### Decompilation Flags
The system defines `DECOMPILE_FLAGS_BASE` and `DECOMPILE_FLAGS_NOCACHE` using constants retrieved from `ida_hexrays`.
- `DECOMP_NO_WAIT` (0x1): Crucial for macOS stability; it prevents the decompiler from showing an internal wait box which can trigger nested event loops and cause deadlocks [oldpython/INP.py:61-65]().
- `DECOMP_NO_CACHE` (0x4): Used when re-exporting after patches to ensure fresh pseudocode [oldpython/INP.py:62-66]().

### Complexity Guards
To prevent Hex-Rays from hanging on pathological functions (common in obfuscated code or Go binaries), three thresholds are enforced:
1. **Size Limit**: Functions exceeding `MAX_FUNC_SIZE_FOR_DECOMPILE` (16KB) are skipped [oldpython/INP.py:35]().
2. **Instruction Count**: Functions exceeding `MAX_FUNC_INSN_COUNT` (3000 instructions) trigger fallback [oldpython/INP.py:36]().
3. **Time Limit**: Individual decompilation attempts are wrapped in a timer. If they exceed `DECOMPILE_TIME_LIMIT` (15s), the function is added to a persistent blacklist [oldpython/INP.py:37]().

**Sources:** [oldpython/INP.py:34-67](), [oldpython/INP.py:586-600]()

## The Crash Blacklist System

Decompilation can occasionally cause IDA to crash. To prevent repeated crashes on the same IDB, the system implements a persistent blacklist.

| Component | Entity | Role |
|-----------|--------|------|
| Blacklist File | `.decompile_blacklist` | A hidden file in the export directory storing addresses of "poison" functions [oldpython/INP.py:465](). |
| Blacklist Manager | `_FuncExportJob.is_blacklisted()` | Checks if a `func_ea` exists in the local set before attempting decompilation [oldpython/INP.py:581-584](). |
| Persistence | `_FuncExportJob.mark_blacklisted()` | Appends a failing address to the file so subsequent runs skip it immediately [oldpython/INP.py:575-579](). |

**Sources:** [oldpython/INP.py:465-470](), [oldpython/INP.py:575-584]()

## Parallel I/O and Streaming

To minimize the impact of disk latency, especially in `legacy` mode where thousands of small files are created, the system uses a `ThreadPoolExecutor`.

### ThreadPoolExecutor Integration
The script initializes a global worker pool based on `os.cpu_count()` [oldpython/INP.py:31](). While decompilation itself must happen on the main thread (IDA API requirement), the formatting and writing of the resulting text are offloaded to `self.executor.submit(self._write_result, ...)` [oldpython/INP.py:633-637]().

### Index Streaming
In `consolidated` mode, the system maintains a `function_index.txt`. To keep memory usage O(1), this file is opened in append mode and flushed periodically, recording the metadata of every function as it is processed [oldpython/INP.py:516-525](), [oldpython/INP.py:627-631]().

**Sources:** [oldpython/INP.py:31-32](), [oldpython/INP.py:620-640]()

## Cache Management

Hex-Rays maintains an internal cache of `cfunc_t` objects. In large binaries, this cache can consume gigabytes of RAM.

The `_ExportPipeline` implements a strategy to clear this cache based on the export mode:
- **Legacy Mode**: Clears every 500 functions (`DECOMPILE_CACHE_CLEAR_LEGACY`) [oldpython/INP.py:57]().
- **Consolidated Mode**: Clears every 100 functions (`DECOMPILE_CACHE_CLEAR_CONSOLIDATED`) [oldpython/INP.py:58]().

The clearing is performed by calling `ida_hexrays.clear_cached_cfuncs()` followed by Python's `gc.collect()` to ensure the underlying memory is returned to the OS [oldpython/INP.py:902-909]().

**Sources:** [oldpython/INP.py:54-58](), [oldpython/INP.py:900-910]()

## Disassembly Fallback

When a function cannot be decompiled (due to complexity, lack of Hex-Rays, or blacklist), the system falls back to generating a structured disassembly view.

```mermaid
graph LR
    Start["_generate_disasm(func_ea)"]
    Iter["idautils.Heads(start, end)"]
    GetLine["ida_lines.generate_disasm_line()"]
    Clean["ida_lines.tag_remove()"]
    Meta["Add Metadata Header"]
    Result["Return .asm content"]

    Start --> Iter
    Iter --> GetLine
    GetLine --> Clean
    Clean --> Meta
    Meta --> Result
```

The fallback ensures that the AI context always has *some* representation of the logic, even if the high-level C code is unavailable. The generated `.asm` files include the same caller/callee metadata headers as the `.c` files to maintain graph integrity [oldpython/INP.py:642-675]().

**Sources:** [oldpython/INP.py:642-675]()

---

# Page: String, Symbol, and Pointer Export

# String, Symbol, and Pointer Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oldpython/INP.py](oldpython/INP.py)

</details>



This page documents the metadata extraction subsystem in `INP.py`. It details the functions responsible for exporting strings, import/export tables, and raw pointer cross-references. These functions provide the foundational context that AI models use to identify external dependencies, constants, and data flow patterns within the binary.

## System Overview

The metadata export system consists of four primary functions that query the IDA database (`idb`) to produce structured text files. These operations are typically executed early in the export pipeline as they are lightweight and do not require the Hex-Rays decompiler.

```mermaid
graph TB
    subgraph "IDA Database (idb)"
        StringsTable["Strings Table<br/>(idautils.Strings)"]
        ImportTable["Import Table<br/>(ida_nalt)"]
        ExportTable["Export Table<br/>(ida_entry)"]
        Pointers["Data Segments<br/>(ida_bytes)"]
    end
    
    subgraph "INP.py Extraction Functions"
        export_strings["export_strings()<br/>Lines 357-393"]
        export_imports["export_imports()<br/>Lines 395-422"]
        export_exports["export_exports()<br/>Lines 424-446"]
        export_pointers["export_pointers()<br/>Lines 448-482"]
    end
    
    subgraph "Output Artifacts"
        strings_txt["strings.txt"]
        imports_txt["imports.txt"]
        exports_txt["exports.txt"]
        pointers_txt["pointers.txt"]
    end
    
    StringsTable --> export_strings
    ImportTable --> export_imports
    ExportTable --> export_exports
    Pointers --> export_pointers
    
    export_strings --> strings_txt
    export_imports --> imports_txt
    export_exports --> exports_txt
    export_pointers --> pointers_txt
```

**Diagram: Metadata Export Data Flow**

Sources: [oldpython/INP.py:357-482]()

---

## String Export (`export_strings`)

The `export_strings()` function extracts all identified string literals. In `consolidated` mode, it applies a length filter to reduce noise and token consumption.

### String Type Handling
The script maps IDA internal string types to human-readable labels:

| `strtype` Constant | Label | Encoding |
| :--- | :--- | :--- |
| `ida_nalt.STRTYPE_C_16` | `UTF-16` | 2-byte Unicode |
| `ida_nalt.STRTYPE_C_32` | `UTF-32` | 4-byte Unicode |
| Default | `ASCII` | Standard C-String |

Sources: [oldpython/INP.py:373-377]()

### Implementation Details
The function iterates over the `idautils.Strings()` object. It performs newline escaping (`\n` to `\\n`) to ensure each entry occupies exactly one line in the output file, maintaining a strict pipe-delimited format.

- **Output Format**: `address | length | type | string`
- **Filtering**: In `consolidated` mode, strings shorter than `LARGE_STRING_MIN_LEN` (default: 4) are skipped. [oldpython/INP.py:52](), [oldpython/INP.py:370-371]()

Sources: [oldpython/INP.py:357-393]()

---

## Symbol Export (Imports & Exports)

These functions catalog the binary's external interface. Both use a colon-delimited format: `address:name`.

### Imports (`export_imports`)
Enumerates external dependencies by iterating through modules and using a callback to capture function names and addresses.
1. Calls `ida_nalt.get_import_module_qty()` to get the number of linked libraries. [oldpython/INP.py:406]()
2. Uses `ida_nalt.enum_import_names(i, imp_cb)` to process every function within a module. [oldpython/INP.py:414]()
3. **Ordinal Fallback**: If a function lacks a name, it is recorded as `ordinal_N`. [oldpython/INP.py:410-413]()

### Exports (`export_exports`)
Enumerates public symbols exposed by the binary.
1. Iterates from `0` to `ida_entry.get_entry_qty()`. [oldpython/INP.py:433]()
2. Retrieves the entry ordinal and maps it to a name via `ida_entry.get_entry_name(ordinal)`. [oldpython/INP.py:435-438]()
3. Maps the ordinal to an effective address (EA) via `ida_entry.get_entry(ordinal)`. [oldpython/INP.py:437]()

Sources: [oldpython/INP.py:395-446]()

---

## Pointer Export (`export_pointers`)

The `export_pointers()` function performs a raw scan of data segments to identify potential memory addresses (pointers). This is critical for AI models to understand global data structures and jump tables that might not be explicitly referenced in code.

```mermaid
graph TD
    subgraph "Pointer Scanning Logic"
        Iterate["Iterate all segments<br/>(ida_segment.getseg)"]
        IsData["Check if segment is Data<br/>(SEG_DATA / SEG_BSS)"]
        Scan["Scan 4/8 byte chunks<br/>(ida_bytes.get_64bit/32bit)"]
        Validate["Validate Pointer<br/>(ida_bytes.is_loaded)"]
        Write["Write to pointers.txt"]
    end
    
    Iterate --> IsData
    IsData -- "Yes" --> Scan
    Scan --> Validate
    Validate -- "Valid EA" --> Write
```

**Diagram: Raw Pointer Scanning Logic**

### Scanning Mechanism
- **Architecture Awareness**: The script detects if the binary is 64-bit using `ida_ida.inf_is_64bit()` to determine the pointer size (8 bytes vs 4 bytes). [oldpython/INP.py:456]()
- **Segment Filtering**: Only segments marked as `SEG_DATA` or `SEG_BSS` are scanned to avoid redundant processing of code segments. [oldpython/INP.py:461-463]()
- **Validation**: Every extracted value is checked using `ida_bytes.is_loaded(ptr_val)`. If the value points to a valid loaded memory address, it is recorded as a pointer. [oldpython/INP.py:474-475]()

Sources: [oldpython/INP.py:448-482]()

---

## Integration with Export Pipeline

These metadata functions are orchestrated by the `_ExportPipeline` class. They are executed synchronously at the start of the export process to ensure that context is available before the potentially long-running decompilation phase begins.

```python
# Execution order in _ExportPipeline._run_export
self.export_strings(self.export_dir)  # [oldpython/INP.py:1027]()
self.export_imports(self.export_dir)  # [oldpython/INP.py:1028]()
self.export_exports(self.export_dir)  # [oldpython/INP.py:1029]()
self.export_pointers(self.export_dir) # [oldpython/INP.py:1030]()
```

Sources: [oldpython/INP.py:1023-1030]()

---

# Page: Memory Dump and Call Graph Export

# Memory Dump and Call Graph Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oldpython/INP.py](oldpython/INP.py)

</details>



## Purpose and Scope

This document provides technical documentation for the memory dump and call graph export systems in `INP.py`. The `export_memory()` function extracts raw binary data from memory segments into 1MB chunks for AI analysis [oldpython/INP.py:202-284](). The `export_callgraph()` function generates a structural representation of function relationships, employing BFS sampling for large binaries to manage context window constraints [oldpython/INP.py:1016-1076]().

---

## Memory Dump Export (`export_memory`)

The `export_memory()` function iterates through all memory segments in the IDA database and outputs them as hexdump-formatted text files.

### Segment Iteration and Chunking

The system processes segments sequentially using `ida_segment` APIs [oldpython/INP.py:213-216](). To prevent file size explosion, it implements a 1MB chunking strategy [oldpython/INP.py:207]().

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Chunk Size** | `1 * 1024 * 1024` (1MB) | [oldpython/INP.py:207]() |
| **Bytes Per Line** | 16 bytes | [oldpython/INP.py:208]() |
| **Address Format** | 16-digit uppercase hex (64-bit) | [oldpython/INP.py:274]() |
| **ASCII Range** | `0x20` to `0x7E` (printable) | [oldpython/INP.py:269-270]() |

### Memory Export Data Flow

```mermaid
graph TD
    subgraph "IDA Database"
        Segs["ida_segment.get_segm_qty()"]
        Bytes["ida_bytes.get_byte(addr)"]
    end

    subgraph "export_memory(export_dir)"
        LoopSeg["Segment Loop"]
        ChunkCalc["chunk_end = min(curr + 1MB, seg_end)"]
        HexFmt["Hexdump Formatter"]
    end

    subgraph "Filesystem"
        MemDir["memory/ directory"]
        ChunkFile["{START}--{END}.txt"]
    end

    Segs --> LoopSeg
    LoopSeg --> ChunkCalc
    ChunkCalc --> Bytes
    Bytes --> HexFmt
    HexFmt --> ChunkFile
    MemDir --> ChunkFile
```
**Sources:** [oldpython/INP.py:202-284]()

### Filename Conventions
Files are stored in the `memory/` subdirectory of the export path. Filenames use the pattern `{START_ADDRESS:08X}--{END_ADDRESS:08X}.txt`, ensuring lexicographical sorting matches memory order [oldpython/INP.py:205](), [oldpython/INP.py:229]().

---

## Call Graph Export (`export_callgraph`)

The `export_callgraph()` function generates a cross-reference map of the binary. Its behavior changes based on the `EXPORT_MODE` to handle the "Large Binary Problem."

### BFS Sampling for Large Binaries
In `consolidated` mode (triggered when function count exceeds `LARGE_BINARY_FUNC_THRESHOLD`), the call graph is pruned using a Breadth-First Search (BFS) starting from entry points and exports [oldpython/INP.py:1027-1033]().

- **Hops**: Limited by `LARGE_CALLGRAPH_BFS_HOPS` (default: 3) [oldpython/INP.py:50]().
- **Node Limit**: Limited by `LARGE_CALLGRAPH_MAX_NODES` (default: 5000) [oldpython/INP.py:51]().

### Call Graph Implementation Logic

```mermaid
flowchart TD
    Start["export_callgraph(export_dir, mode)"] --> ModeCheck{"Mode == Consolidated?"}
    
    ModeCheck -- "Yes (Large Binary)" --> BFS["BFS from Entry/Exports<br/>Hops: LARGE_CALLGRAPH_BFS_HOPS"]
    ModeCheck -- "No (Legacy)" --> Full["Process All Functions"]
    
    BFS --> Iterate["Iterate Selected Functions"]
    Full --> Iterate
    
    Iterate --> GetRefs["get_callers() / get_callees()"]
    GetRefs --> Format["Format: func_name | callers | callees"]
    Format --> Write["Write to callgraph.txt"]
    
    subgraph "Cross Reference Logic"
        direction LR
        C1["idautils.XrefsTo"] --> R1["get_callers()"]
        C2["idautils.Heads / XrefsFrom"] --> R2["get_callees()"]
    end
```
**Sources:** [oldpython/INP.py:1016-1076](), [oldpython/INP.py:200-225]()

### Key Functions
- **`get_callers(func_ea)`**: Uses `idautils.XrefsTo` to find all code references to a function [oldpython/INP.py:200-209]().
- **`get_callees(func_ea)`**: Uses `idautils.Heads` and `idautils.XrefsFrom` with `fl_CF`/`fl_CN` flags to find outgoing calls [oldpython/INP.py:211-225]().

---

## Summary of Filename Conventions

The export process uses specific naming conventions to organize the AI-ready data.

| Export Type | Directory | Filename Pattern | Description |
| :--- | :--- | :--- | :--- |
| **Memory** | `memory/` | `{ADDR}--{ADDR}.txt` | 1MB hexdump chunks [oldpython/INP.py:229]() |
| **Call Graph** | Root | `callgraph.txt` | Pipe-delimited relationship map [oldpython/INP.py:1018]() |
| **Functions** | `decompile/` | `{name}_{addr}.c` | Individual source files (Legacy mode) [oldpython/INP.py:688]() |
| **Functions** | Root | `decompiled.c` | Consolidated source (Consolidated mode) [oldpython/INP.py:904]() |
| **Metadata** | Root | `function_list.txt` | Index for consolidated mode [oldpython/INP.py:898]() |

**Sources:** [oldpython/INP.py:229](), [oldpython/INP.py:688](), [oldpython/INP.py:898-904](), [oldpython/INP.py:1018]()

---

# Page: Utility Functions and Helpers

# Utility Functions and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oldpython/INP.py](oldpython/INP.py)

</details>



This page documents the utility functions and helper routines in `INP.py` that support the main export operations. These functions provide essential services including filesystem path resolution, directory management, call graph analysis, and data formatting.

**Scope**: This page covers the helper functions defined in [oldpython/INP.py:69-230]() that are invoked by the primary export functions but do not directly perform export operations themselves.

---

## Overview of Utility Functions

The `INP.py` script includes several utility functions that provide core infrastructure for the export process. Note that many functions were updated in recent versions to handle IDA 9.x compatibility (e.g., removal of Undo APIs) and robust path resolution for unmounted drives.

| Function | Lines | Primary Purpose | Used By |
|----------|-------|-----------------|---------|
| `get_idb_directory()` | [oldpython/INP.py:121-125]() | Resolve IDB file location (validated writable) | `_ExportPipeline` initialization |
| `ensure_dir(path)` | [oldpython/INP.py:148-166]() | Create directories with TOCTOU protection | All export functions |
| `get_callers(func_ea)` | [oldpython/INP.py:200-209]() | Find functions that call target | `_FuncExportJob` |
| `get_callees(func_ea)` | [oldpython/INP.py:211-226]() | Find functions called by target | `_FuncExportJob` |
| `format_address_list(addr_list)` | [oldpython/INP.py:228-230]() | Format addresses as hex strings | `_FuncExportJob` |
| `_resolve_export_mode(mode, count)`| [oldpython/INP.py:169-179]() | Determine Legacy vs Consolidated mode | `_ExportPipeline.do_export` |

**Sources**: [oldpython/INP.py:69-230]()

---

## Utility Function Dependencies

```mermaid
graph TB
    subgraph "Utility Functions"
        get_idb_directory["get_idb_directory()"]
        ensure_dir["ensure_dir(path)"]
        get_callers["get_callers(func_ea)"]
        get_callees["get_callees(func_ea)"]
        format_address_list["format_address_list(addr_list)"]
        resolve_mode["_resolve_export_mode(mode, count)"]
    end
    
    subgraph "Main Export Components"
        Pipeline["_ExportPipeline"]
        FuncJob["_FuncExportJob"]
        Strings["export_strings()"]
        Memory["export_memory()"]
    end
    
    subgraph "IDA Python APIs"
        ida_nalt["ida_nalt"]
        ida_loader["ida_loader"]
        idautils["idautils"]
        ida_funcs["ida_funcs"]
        ida_xref["ida_xref"]
        ida_bytes["ida_bytes"]
    end
    
    Pipeline -->|"calls"| get_idb_directory
    Pipeline -->|"calls"| ensure_dir
    Pipeline -->|"calls"| resolve_mode
    
    FuncJob -->|"calls"| get_callers
    FuncJob -->|"calls"| get_callees
    FuncJob -->|"calls"| format_address_list
    
    Strings -->|"calls"| ensure_dir
    Memory -->|"calls"| ensure_dir
    
    get_idb_directory -->|"uses"| ida_nalt
    get_idb_directory -->|"uses"| ida_loader
    
    get_callers -->|"uses"| idautils
    get_callers -->|"uses"| ida_bytes
    get_callers -->|"uses"| ida_funcs
    
    get_callees -->|"uses"| ida_funcs
    get_callees -->|"uses"| idautils
    get_callees -->|"uses"| ida_bytes
    get_callees -->|"uses"| ida_xref
```

**Sources**: [oldpython/INP.py:74-230](), [oldpython/INP.py:463-520](), [oldpython/INP.py:770-820]()

---

## Filesystem and Path Resolution

### Robust Path Handling
The plugin implements a prioritized fallback chain for path resolution to handle edge cases like unmounted network drives (e.g., `G:\` errors on Windows).

1. **`_is_writable_dir(path)`**: Validates if a directory exists and is actually writable using `os.access(path, os.W_OK)` [oldpython/INP.py:86-99]().
2. **`_pick_writable_base_dir(candidates)`**: Iterates through candidate paths, returning the first writable one, falling back to `os.getcwd()` [oldpython/INP.py:112-118]().
3. **`get_idb_directory()`**: Attempts to find the IDB location via `ida_nalt.get_input_file_path()` or `ida_loader.PATH_TYPE_IDB`, then validates writability [oldpython/INP.py:121-125]().

### ensure_dir()
The `ensure_dir()` function [oldpython/INP.py:148-166]() is a defensive utility that:
- Uses `exist_ok=True` to avoid TOCTOU (Time-of-Check to Time-of-Use) race conditions [oldpython/INP.py:158]().
- Performs a post-creation writability check [oldpython/INP.py:164]().
- Provides clear error messages if a drive is unmounted [oldpython/INP.py:161-163]().

**Sources**: [oldpython/INP.py:86-166]()

---

## Call Graph Analysis Utilities

### get_callers()
Identifies all functions that invoke a target address by analyzing incoming cross-references.

1. **Iteration**: Uses `idautils.XrefsTo(func_ea, 0)` [oldpython/INP.py:203]().
2. **Validation**: Checks if the reference originates from code via `ida_bytes.is_code()` [oldpython/INP.py:204]().
3. **Resolution**: Resolves the address to a function object using `ida_funcs.get_func()` [oldpython/INP.py:205]().
4. **Deduplication**: Returns a sorted list of unique function start addresses [oldpython/INP.py:208]().

### get_callees()
Identifies all functions invoked by the target function.

1. **Range Scanning**: Iterates through all instruction "heads" within the function boundaries [oldpython/INP.py:218]().
2. **Reference Filtering**: Looks for `XrefsFrom` the instruction [oldpython/INP.py:220]().
3. **Call Type Check**: Filters for `fl_CF` (Far Call) or `fl_CN` (Near Call) [oldpython/INP.py:221]().

**Sources**: [oldpython/INP.py:200-226]()

---

## AGENTS.md and Export Modes

### _resolve_export_mode()
This helper determines whether the export should use `legacy` (per-function files) or `consolidated` (single `decompiled.c`) mode based on the `LARGE_BINARY_FUNC_THRESHOLD` (default 20,000) [oldpython/INP.py:49]().

- **Input**: User preference (`auto`, `legacy`, `consolidated`) and total function count.
- **Logic**: If `auto` and count > threshold, returns `consolidated` [oldpython/INP.py:177-178]().

### AGENTS.md Generation
While not a single function, the `AGENTS.md` file is generated at the end of the pipeline to serve as a navigation guide for LLMs. It includes:
- **Project Metadata**: Binary name and export mode.
- **Navigation Instructions**: How to use `function_index.txt` or `decompiled.c`.
- **Context Hints**: Guidance on reading the `memory/` and `metadata/` directories.

**Sources**: [oldpython/INP.py:43-58](), [oldpython/INP.py:169-179]()

---

## Data Formatting

### format_address_list()
Converts a list of integer addresses into a human-readable comma-separated string of hexadecimal values.

```python
def format_address_list(addr_list):
    """格式化地址列表为逗号分隔的十六进制字符串"""
    return ", ".join([hex(addr) for addr in addr_list])
```
[oldpython/INP.py:228-230]()

This is used by `_FuncExportJob` to populate the metadata headers in exported C/ASM files, allowing AI agents to follow the call graph via text search.

**Sources**: [oldpython/INP.py:228-230]()

---

## Performance and Memory Helpers

### clear_undo_buffer()
In IDA 9.x, the traditional undo APIs were removed. This function now primarily triggers `gc.collect()` to force Python garbage collection, helping to manage memory during large exports [oldpython/INP.py:182-188]().

### Cache Management
The plugin uses `DECOMPILE_CACHE_CLEAR_LEGACY` (500) and `DECOMPILE_CACHE_CLEAR_CONSOLIDATED` (100) to determine how frequently to clear the Hex-Rays decompiler cache. Frequent clearing in consolidated mode prevents the `~130KB/func` cache from causing memory exhaustion [oldpython/INP.py:54-58]().

**Sources**: [oldpython/INP.py:54-58](), [oldpython/INP.py:182-188]()

---

# Page: Rust Binary Reference (inp)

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

# Page: Main Pipeline and Configuration

# Main Pipeline and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.rs](src/config.rs)
- [src/main.rs](src/main.rs)

</details>



This page documents the orchestration logic and configuration management of the Rust-based `inp` binary. The system is designed to transform complex binary analysis data into a format optimized for Large Language Models (LLMs), managing the transition from raw IDA Pro databases to structured text artifacts.

## Execution Pipeline Orchestration

The `src/main.rs` file serves as the central orchestrator, managing the lifecycle of the export process. It utilizes `idalib` to interface with the IDA Pro kernel and coordinates several specialized modules to perform data extraction in a specific sequence.

### Data Flow and Phase Sequence

The pipeline follows a linear progression to ensure that metadata is available before heavy decompilation begins, and that summary files (like `AGENTS.md`) are generated last to include final statistics.

1.  **Initialization**: Parses CLI arguments and resolves the output directory `[src/main.rs:25-34]()`.
2.  **IDB Loading**: Opens the target binary or `.i64` file. The `skip_analysis` flag can be used to bypass IDA's auto-analysis for extremely large binaries `[src/main.rs:38-42]()`.
3.  **Function Discovery**: Scans the database to identify all functions and categorize them as decompile candidates or library code `[src/main.rs:47-49]()`.
4.  **Mode Resolution**: Determines whether to use `Legacy` or `Consolidated` mode based on the function count and user input `[src/main.rs:50-57]()`.
5.  **Phase 1: Metadata**: Extracts strings, imports, and exports `[src/main.rs:62-62]()`.
6.  **Phase 2: Decompilation**: The primary workload phase. It uses a producer-consumer model where the main thread drives the IDA decompiler and a `Writer` thread handles I/O `[src/main.rs:65-66]()`.
7.  **Phase 3: Callgraph**: Generates a BFS-sampled callgraph of the binary `[src/main.rs:69-71]()`.
8.  **Phase 4: Hexdump**: (Legacy mode only) Performs a segmented memory dump `[src/main.rs:74-78]()`.
9.  **Phase 5: Documentation**: Generates `AGENTS.md` to provide context for AI agents `[src/main.rs:81-81]()`.

### Pipeline Architecture Diagram

The following diagram maps the high-level phases to their corresponding code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["Command Line Interface"]
        Discovery["Function Discovery"]
        Meta["Metadata Extraction"]
        Decomp["Decompilation Pass"]
        Graph["Callgraph Sampling"]
        Final["AI Documentation"]
    end

    subgraph "Code Entity Space (src/)"
        main["main.rs"]
        config["config.rs: Cli"]
        discover["func_discover.rs: discover_all"]
        metadata["metadata.rs: run_all"]
        decompile["decompile.rs: run_decompile_pass"]
        callgraph["callgraph.rs: export_callgraph"]
        agents["agents_md.rs: write_agents_md"]
    end

    CLI --> main
    main --> config
    main --> discover
    main --> metadata
    main --> decompile
    main --> callgraph
    main --> agents
```

**Sources:** `[src/main.rs:24-91]()`, `[src/config.rs:87-109]()`

## Configuration and Tunable Thresholds

Configuration is managed via the `Cli` struct in `src/config.rs`, which uses `clap` for argument parsing. The system also defines several internal constants that govern performance and behavior, particularly for large binaries.

### Export Modes

The `ExportMode` enum defines how the output is structured `[src/config.rs:12-19]()`.

| Mode | Description | Trigger Logic |
| :--- | :--- | :--- |
| `Legacy` | One `.c` file per function. Best for small/medium binaries. | `func_count` <= 20,000 |
| `Consolidated` | Single `decompiled.c`. Optimized for AI IDE indexing (e.g., Cursor). | `func_count` > 20,000 |
| `Auto` | Default. Automatically switches between Legacy and Consolidated. | `resolve()` method `[src/config.rs:31-42]()` |

### Tunable Thresholds

These constants in `src/config.rs` are critical for maintaining stability and preventing memory exhaustion during the export of large binaries.

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `LARGE_BINARY_FUNC_THRESHOLD` | 20,000 | Threshold for switching from `Legacy` to `Consolidated` mode `[src/config.rs:56-56]()`. |
| `MAX_FUNC_SIZE_FOR_DECOMPILE` | 16 KiB | Maximum function size (in bytes) allowed for Hex-Rays; falls back to disassembly if exceeded `[src/config.rs:60-60]()`. |
| `MAX_FUNC_INSN_COUNT` | 3,000 | Instruction count limit to prevent decompiler hangs `[src/config.rs:63-63]()`. |
| `LARGE_CALLGRAPH_BFS_HOPS` | 3 | Max depth for callgraph traversal in large binaries `[src/config.rs:69-69]()`. |
| `LARGE_CALLGRAPH_MAX_NODES` | 5,000 | Maximum nodes to include in the callgraph output `[src/config.rs:71-71]()`. |
| `DECOMPILE_TIME_LIMIT_SECS` | 15 | Threshold for logging slow decompilation attempts `[src/config.rs:66-66]()`. |

### CLI Parameters

The `Cli` struct defines the following user-facing options `[src/config.rs:87-109]()`:
- `input`: Path to the binary or IDB.
- `--output` (`-o`): Custom output directory.
- `--mode` (`-m`): Force `legacy` or `consolidated`.
- `--skip-analysis` (`-a`): Disables IDA's auto-analysis (useful for binaries where analysis never terminates).
- `--force`: Overwrites existing output directories.

**Sources:** `[src/config.rs:11-109]()`, `[src/main.rs:38-42]()`

## Implementation Details: resolve() Logic

The `resolve` function is a key component of the "Smart Export" philosophy. It allows the tool to adapt its output format to the scale of the target binary, ensuring that AI tools can ingest the data without hitting file-system or context-window limits.

```mermaid
graph TD
    Start["ExportMode::resolve(self, func_count)"]
    IsAuto{"Is Mode Auto?"}
    CheckCount{"func_count > 20000?"}
    RetConsolidated["Return Consolidated"]
    RetLegacy["Return Legacy"]
    RetSelf["Return Original Mode"]

    Start --> IsAuto
    IsAuto -- "Yes" --> CheckCount
    IsAuto -- "No" --> RetSelf
    CheckCount -- "Yes" --> RetConsolidated
    CheckCount -- "No" --> RetLegacy
```

**Sources:** `[src/config.rs:31-42]()`

---

# Page: Function Discovery and Classification

# Function Discovery and Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.rs](src/config.rs)
- [src/func_discover.rs](src/func_discover.rs)

</details>



The function discovery phase is the first major stage in the `inp` Rust binary pipeline. Its purpose is to enumerate all functions within the loaded IDB (IDA Database) and classify them based on their suitability for decompilation or disassembly. This phase ensures that the tool behaves consistently with the original Python implementation while optimizing for speed and handling large binaries where full auto-analysis might be disabled.

Sources: [src/func_discover.rs:1-15]()

## Core Data Structures

Discovery relies on two primary types to represent the state of a function before it is sent to the decompilation engine.

### `FuncKind` Enum
This enum classifies functions into two broad categories to determine if they should be processed or ignored.
*   **`Decompile`**: A normal function that is a candidate for Hex-Rays decompilation.
*   **`SkipLib`**: A function identified as a library function (e.g., standard library code). These are skipped to reduce noise in the AI context.

Sources: [src/func_discover.rs:22-28]()

### `DiscoveredFunc` Struct
This struct stores the metadata for a single function identified during the walk of the IDB.

| Field | Type | Description |
| :--- | :--- | :--- |
| `start_ea` | `u64` | The effective start address of the function. |
| `end_ea` | `u64` | The effective end address of the function. |
| `name` | `String` | The symbol name or a generated name (e.g., `sub_XXXX`). |
| `kind` | `FuncKind` | The classification (Decompile vs SkipLib). |
| `needs_disasm_fallback` | `bool` | Flag indicating if the function should bypass Hex-Rays and go straight to disassembly. |

Sources: [src/func_discover.rs:31-39]()

## Discovery Logic (`discover_all`)

The `discover_all()` function iterates through the IDA function table. It uses a `HashSet` to deduplicate functions by their start address, ensuring that even in complex IDBs, each function is only processed once.

### Logic Flow: Natural Language to Code Entity
The following diagram illustrates how IDA-specific entities are transformed into internal `DiscoveredFunc` objects.

**Diagram: Function Discovery Mapping**
```mermaid
graph TD
    subgraph "IDA Database (idalib Space)"
        IDB["IDB Object"]
        IDB_FUNCS["idb.functions() Iterator"]
        FUNC_FLAGS["idalib::func::FunctionFlags"]
    end

    subgraph "Logic (src/func_discover.rs)"
        DISC_ALL["discover_all()"]
        INSN_GUARD["insn_count_exceeds()"]
        DEDUPE["HashSet&lt;u64&gt; (seen)"]
    end

    subgraph "Result (Code Entity Space)"
        DF["DiscoveredFunc"]
        FK["FuncKind"]
    end

    IDB --> IDB_FUNCS
    IDB_FUNCS --> DISC_ALL
    DISC_ALL --> DEDUPE
    DISC_ALL --> FUNC_FLAGS
    DISC_ALL --> INSN_GUARD
    
    FUNC_FLAGS -- "contains(LIB)" --> FK
    INSN_GUARD -- "count > MAX_FUNC_INSN_COUNT" --> DF
    DEDUPE -- "Unique Address" --> DF
```
Sources: [src/func_discover.rs:51-96]()

### Classification Rules
1.  **Library Functions**: If `func.flags()` contains `idalib::func::FunctionFlags::LIB`, the function is marked as `SkipLib`. This matches the Python `FUNC_LIB` behavior. [src/func_discover.rs:72-77]()
2.  **Thunks**: Unlike some exporters, `IDA-NO-MCP` deliberately does **not** skip `FUNC_THUNK`. This is because thunks in languages like Go (e.g., syscall wrappers) often contain meaningful pseudocode that is valuable for AI analysis. [src/func_discover.rs:68-71]()
3.  **Fallback Check**: A function is marked with `needs_disasm_fallback = true` if:
    *   Its raw byte size exceeds `MAX_FUNC_SIZE_FOR_DECOMPILE` (default 16 KiB). [src/func_discover.rs:80-83]()
    *   The instruction count exceeds `MAX_FUNC_INSN_COUNT` (default 3000). [src/func_discover.rs:83-84]()

## Instruction Count Guard

To prevent "pathological" functions (extremely large or obfuscated code) from hanging the discovery process, `insn_count_exceeds()` performs a capped scan.

**Diagram: Bounded Instruction Scanning**
```mermaid
graph LR
    subgraph "Scanning Process"
        START["ea = start"]
        NEXT["idb.next_head_with(ea, end)"]
        COUNT["count += 1"]
        CHECK{"count > 3000?"}
        RET_TRUE["Return True (Fallback)"]
        RET_FALSE["Return False (Decompile)"]
    end

    START --> NEXT
    NEXT --> COUNT
    COUNT --> CHECK
    CHECK -- "Yes" --> RET_TRUE
    CHECK -- "No" --> NEXT
    NEXT -- "ea >= end" --> RET_FALSE
```

The function uses `idb.next_head_with` to jump between instruction heads rather than iterating every byte, and it returns immediately once the `MAX_FUNC_INSN_COUNT` threshold is hit. This ensures discovery remains $O(N \times \text{threshold})$ where $N$ is the number of functions, rather than $O(\text{total bytes})$.

Sources: [src/func_discover.rs:100-114](), [src/config.rs:63-63]()

## Usage in the Pipeline

After `discover_all` returns a sorted vector of `DiscoveredFunc`, the main pipeline uses `count_decompile_candidates` to provide progress metrics to the user. This filtered count excludes `SkipLib` entries, providing an accurate estimate of the work remaining for the Hex-Rays engine.

Sources: [src/func_discover.rs:117-119]()

---

# Page: Decompilation Engine and Writer

# Decompilation Engine and Writer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompile.rs](src/decompile.rs)
- [src/writers.rs](src/writers.rs)

</details>



The decompilation engine and writer subsystem in the Rust `inp` binary is responsible for the high-performance extraction of pseudocode and disassembly from the IDA database. It utilizes a producer-consumer threading model to decouple heavy IDA API calls from disk I/O, ensuring that the main thread remains responsive for Hex-Rays processing while streaming results to the filesystem in either **Consolidated** or **Legacy** formats.

## Decompilation Pipeline Architecture

The engine operates on a single-producer, single-consumer model using an asynchronous channel. This architecture is specifically designed to satisfy the main-thread affinity requirements of `libidalib` (especially on macOS) while maximizing throughput.

### Threading Model and Data Flow
1.  **Main Thread (Producer):** Iterates through `DiscoveredFunc` objects, invokes the Hex-Rays decompiler via `idalib`, and generates `DecResult` DTOs [src/decompile.rs:64-88]().
2.  **Writer Thread (Consumer):** Runs a `Writer` instance that waits for `DecResult` objects over an `mpsc` channel and performs all file I/O operations [src/decompile.rs:72-74]().
3.  **Synchronization:** The main thread drops the sender (`tx`) upon completion, signaling the writer thread to flush buffers and exit [src/decompile.rs:122-124]().

### Pipeline Entity Relationship
The following diagram maps the logical pipeline stages to the specific code entities in `src/decompile.rs` and `src/writers.rs`.

**Decompilation Data Flow**
```mermaid
graph TD
    subgraph "Main Thread (Producer)"
        A["run_decompile_pass"] --> B["decompile_one"]
        B --> C["idalib::IDB::decompile"]
        C -- "Success" --> D["DecResult (Decompile)"]
        C -- "Failure/Too Large" --> E["disassembly_fallback"]
        E --> F["DecResult (Fallback)"]
    end

    D & F --> G{{"mpsc::channel"}}

    subgraph "Writer Thread (Consumer)"
        G --> H["Writer::run"]
        H --> I["run_consolidated"]
        H --> J["run_legacy"]
        I & J --> K["BufWriter"]
        K --> L[("Filesystem")]
    end
```
Sources: [src/decompile.rs:64-130](), [src/writers.rs:34-39]()

## Decompilation Logic (`src/decompile.rs`)

The core logic resides in `run_decompile_pass`, which orchestrates the transformation of a list of `DiscoveredFunc` into disk artifacts.

### Key Functions
*   **`run_decompile_pass`**: The entry point that initializes the `mpsc` channel, spawns the writer thread, and manages the main loop [src/decompile.rs:64-74]().
*   **`decompile_one`**: Attempts to decompile a single function. It checks if the decompiler is available and if the function was previously flagged for fallback (e.g., due to size limits like `MAX_FUNC_SIZE_FOR_DECOMPILE`) [src/decompile.rs:133-141]().
*   **`disassembly_fallback`**: Invoked when decompilation is impossible or skipped. Because `idalib` does not currently expose full instruction mnemonic rendering, it generates a hex-window view (16 bytes per line) of the function's bytes, capped at 5000 lines [src/decompile.rs:189-200]().

### DecResult DTO
Every processed function is encapsulated in a `DecResult` struct before being sent to the writer:
| Field | Type | Description |
| :--- | :--- | :--- |
| `start_ea` | `u64` | Effective address of the function [src/decompile.rs:28](). |
| `name` | `String` | Function name [src/decompile.rs:29](). |
| `body` | `String` | Pseudocode or hex-disassembly text [src/decompile.rs:30](). |
| `export_type` | `ExportType` | `Decompile` or `DisassemblyFallback` [src/decompile.rs:31](). |
| `fallback_reason`| `Option<String>`| Why decompilation was skipped (if applicable) [src/decompile.rs:32](). |

Sources: [src/decompile.rs:27-33](), [src/decompile.rs:133-180]()

## Output Writers (`src/writers.rs`)

The `Writer` struct handles the physical layout of the exported data. It supports two primary modes to accommodate different AI context window strategies.

### Writer Strategy Comparison
The writer utilizes `BufWriter` for all operations to minimize system calls. Files are flushed only after the channel is exhausted or at critical boundaries [src/writers.rs:83-84]().

| Feature | Consolidated Mode (`run_consolidated`) | Legacy Mode (`run_legacy`) |
| :--- | :--- | :--- |
| **Output File(s)** | Single `decompiled.c` [src/writers.rs:43]() | One `.c` or `.asm` per function [src/writers.rs:109]() |
| **Index File** | `function_list.txt` [src/writers.rs:44]() | `function_index.txt` [src/writers.rs:95]() |
| **I/O Pattern** | Append-only streaming [src/writers.rs:48]() | Multiple file creation/truncation [src/writers.rs:114]() |
| **Best For** | Large Context LLMs (Claude 3.5/o1) | RAG / Small Context Window tools |

### Metadata Headers
Both modes use `write_func_header` to prepend a standardized comment block to every function. This ensures that even in a consolidated file, AI models can identify function boundaries and metadata [src/writers.rs:159-175]().

**Metadata Header Format:**
```c
/*
 * func-name: <name>
 * func-address: 0x<addr>
 * export-type: <decompile|disassembly-fallback>
 * callers: none
 * callees: none
 * fallback-reason: <reason>
 */
```
*Note: `callers` and `callees` are placeholders in this layer; the actual call graph is exported separately by `src/callgraph.rs` to avoid redundant IDA API calls during the decompile pass.* [src/writers.rs:165-168]().

### Writer Implementation Mapping
This diagram shows how the `Writer` methods interact with the filesystem based on the `ExportMode`.

**Writer Logic and Filesystem Impact**
```mermaid
graph LR
    subgraph "Writer::run"
        M["mode: ExportMode"] -->|Consolidated| RC["run_consolidated"]
        M -->|Legacy/Auto| RL["run_legacy"]
    end

    subgraph "Consolidated Output"
        RC --> DC["decompiled.c"]
        RC --> FL["function_list.txt"]
    end

    subgraph "Legacy Output"
        RL --> DDIR["/decompile/*.c"]
        RL --> ADIR["/disassembly/*.asm"]
        RL --> FI["function_index.txt"]
    end

    RC & RL -.-> WH["write_func_header"]
    WH -.->|"Prepend Metadata"| DC & DDIR & ADIR
```
Sources: [src/writers.rs:34-39](), [src/writers.rs:41-86](), [src/writers.rs:89-155]()

## Statistics and Error Handling

The system tracks progress using the `DecompStats` struct, which is updated by both the producer and the writer [src/decompile.rs:51-57]().

*   **Producer Stats:** Tracks how many functions were attempted, skipped (lib/extern), or failed at the API level [src/decompile.rs:81-104]().
*   **Writer Stats:** Tracks "disk-truth"—how many functions actually landed on the filesystem. This is the authoritative count returned at the end of the pass [src/decompile.rs:125-128]().
*   **Time Limits:** If a single function takes longer than `DECOMPILE_TIME_LIMIT_SECS`, a warning is emitted to `stderr`, though the process continues [src/decompile.rs:145-150]().

Sources: [src/decompile.rs:51-57](), [src/decompile.rs:125-130](), [src/decompile.rs:145-150]()

---

# Page: Metadata, Call Graph, and Memory Export

# Metadata, Call Graph, and Memory Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/callgraph.rs](src/callgraph.rs)
- [src/hexdump.rs](src/hexdump.rs)
- [src/metadata.rs](src/metadata.rs)

</details>



This section documents the auxiliary data extraction modules of the Rust `inp` binary. While the primary goal of IDA NO MCP is function decompilation, these modules provide the necessary context—symbols, strings, relationships, and raw data—that allow an AI to navigate and understand the binary's global structure. All modules are designed with an O(1) memory footprint, streaming data directly to disk via `BufWriter` to handle large binaries without memory exhaustion [src/metadata.rs:3-5]().

## Metadata Extraction (`src/metadata.rs`)

The `metadata` module handles the extraction of strings, imports, and exports. It is orchestrated by `run_all`, which applies conditional filtering based on whether the export is in **Consolidated** or **Legacy** mode [src/metadata.rs:101-115]().

### String Export
The `export_strings` function iterates through the IDB string table. In **Consolidated** mode, it applies a `LARGE_STRING_MIN_LEN` filter to exclude short, low-entropy strings that would otherwise bloat the AI context [src/metadata.rs:28-31](). Newlines and carriage returns are escaped to maintain a single-line-per-entry format [src/metadata.rs:32-33]().

### Exports and `idalib` Bug Workarounds
The `export_exports` function avoids using `idb.entries()` due to a known bug in `idalib 0.9` where the entry iterator contains an off-by-one error that leads to an infinite loop [src/metadata.rs:42-45](). Instead, the implementation walks all names in the database and filters for those marked as `public`, which serves as a reliable proxy for exported symbols [src/metadata.rs:54-59]().

### Import Classification
Since `idalib` does not expose a direct `enum_import_names` equivalent, `export_imports` implements a segment-based classification strategy. It identifies segments named `.got`, `__got`, `extern`, or `.idata`, and treats any named address within those ranges as an import [src/metadata.rs:68-85]().

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **String Filtering** | `LARGE_STRING_MIN_LEN` (Consolidated mode) | [src/metadata.rs:29-31]() |
| **Export Discovery** | Walk `idb.names()` for `is_public()` | [src/metadata.rs:54-59]() |
| **Import Discovery** | Segment name matching (`.got`, `extern`, etc.) | [src/metadata.rs:78-85]() |
| **Streaming** | `BufWriter` for O(1) memory usage | [src/metadata.rs:4-5]() |

**Sources:** [src/metadata.rs:1-115](), [src/config.rs:14-14]()

## Call Graph Sampling (`src/callgraph.rs`)

Full call graph generation is computationally expensive for large binaries ($O(F \cdot degree)$). The `callgraph.rs` module implements a **Sampled BFS Traversal** to provide a navigable skeleton without the overhead of a complete graph [src/callgraph.rs:3-7]().

### BFS Traversal Logic
The `export_callgraph` function performs the following steps:
1. **Root Discovery**: Identifies entry points by finding all public names that resolve to a function [src/callgraph.rs:59-68]().
2. **BFS Expansion**: Traverses the graph starting from these roots up to `LARGE_CALLGRAPH_BFS_HOPS` (default 3) [src/callgraph.rs:79-83]().
3. **Node Capping**: Stops expansion if `LARGE_CALLGRAPH_MAX_NODES` (default 5000) is reached to prevent performance degradation [src/callgraph.rs:80-81]().

### Edge Discovery and Guards
The `callees_of` function identifies outgoing edges by walking the instruction heads of a function and querying code cross-references (`XRefQuery::ALL`) [src/callgraph.rs:23-38]().
* **Pathological Function Guard**: If a function contains more than 4096 outgoing edges (common in large switch-case dispatchers), the walk is truncated to prevent a CPU sink [src/callgraph.rs:43-45]().

### Call Graph Data Flow
```mermaid
graph TD
    subgraph "src/callgraph.rs"
        Roots["Roots (Public Names)"] --> BFS["BFS Queue (frontier)"]
        BFS --> Process["pop_front()"]
        Process --> Callees["callees_of()"]
        Callees --> XRefs["idb.first_xref_from()"]
        XRefs --> Filter["is_code()?"]
        Filter --> Resolve["idb.function_at()"]
        Resolve --> Edge["Store (Caller -> Callee)"]
        Edge --> NextFrontier["next_frontier"]
        NextFrontier -- "If hop < LARGE_CALLGRAPH_BFS_HOPS" --> BFS
    end
    
    Edge --> Output["callgraph.txt"]
```
**Sources:** [src/callgraph.rs:1-129](), [src/config.rs:17-17]()

## Memory Hexdump (`src/hexdump.rs`)

The `hexdump` module provides a raw view of the binary's data segments. This is primarily for **Legacy** mode parity; it is skipped in **Consolidated** mode because raw hex is high-token-cost and low-value for most LLM analysis [src/hexdump.rs:3-5]().

### Sharding and Streaming
To prevent creating massive individual files that could crash text editors or AI indexers, the memory export is sharded into **1MB chunks** [src/hexdump.rs:14-14]().
* **Directory Structure**: Files are stored in a `memory/` subdirectory [src/hexdump.rs:19-20]().
* **Naming Convention**: Files are named by their address range, e.g., `00400000--00500000.txt` [src/hexdump.rs:30-31]().

### Implementation of `write_chunk`
The `write_chunk` function iterates through a specific address range 16 bytes at a time [src/hexdump.rs:49-50](). It uses `idb.get_bytes()` to retrieve raw data and formats it into a standard `Address | Hex | ASCII` layout [src/hexdump.rs:51-65]().

### Hexdump Entity Mapping
```mermaid
graph LR
    subgraph "src/hexdump.rs"
        ExpMem["export_memory()"] --> SegWalk["idb.segments()"]
        SegWalk --> Chunking["1MB Chunks"]
        Chunking --> WriteChunk["write_chunk()"]
        WriteChunk --> GetBytes["idb.get_bytes()"]
        GetBytes --> Format["Hex + ASCII Formatting"]
    end

    subgraph "Output Files"
        Format --> F1["memory/ADDR--ADDR.txt"]
    end
```
**Sources:** [src/hexdump.rs:1-71]()

## Summary of Export Artifacts

| File | Module | Description |
| :--- | :--- | :--- |
| `strings.txt` | `metadata.rs` | Unique strings found in the binary. |
| `imports.txt` | `metadata.rs` | Best-effort list of external symbols. |
| `exports.txt` | `metadata.rs` | Publicly named entry points. |
| `callgraph.txt` | `callgraph.rs` | Sampled caller-callee relationships. |
| `memory/*.txt` | `hexdump.rs` | 1MB-sharded hexdumps of all segments. |

**Sources:** [src/metadata.rs:18-73](), [src/callgraph.rs:52-54](), [src/hexdump.rs:19-31]()

---

# Page: Path Resolution and AGENTS.md Generation

# Path Resolution and AGENTS.md Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agents_md.rs](src/agents_md.rs)
- [src/paths.rs](src/paths.rs)

</details>



This section documents the mechanisms used by the Rust `inp` binary to ensure robust output directory selection and the generation of AI-native navigation guides. These components solve common stability issues found in IDA Pro environments, such as unmounted network drives, and provide the entry point for AI models to understand the exported data.

## Path Resolution and Writability

The path resolution logic in `src/paths.rs` is designed to prevent crashes caused by unreachable file systems. This is a common failure mode when an IDB is opened from a removable drive (e.g., a USB stick or network mount) that is no longer available.

### Implementation Details
The system implements a "fallback chain" for directory selection. It prioritizes the directory containing the input binary but validates writability before committing to it. If the primary path is invalid or read-only, it falls back to the Current Working Directory (CWD).

| Function | Responsibility | Implementation Detail |
| :--- | :--- | :--- |
| `is_writable_dir` | Validates path existence and writability. | Performs a "cheap probe" by creating and immediately deleting a file named `.inp_write_probe` [src/paths.rs:17-34](). |
| `pick_writable_base_dir` | Iterates through a list of `Option<PathBuf>`. | Returns the first candidate that passes `is_writable_dir`, or defaults to `.` [src/paths.rs:37-44](). |
| `default_export_dir` | Constructs the standard `<stem>_export_for_ai` path. | Resolves the parent directory of the input file and passes it to the fallback chain [src/paths.rs:51-62](). |
| `ensure_dir` | Finalizes directory creation. | Uses `fs::create_dir_all` and provides human-readable error messages if OS-level errors (like WinError 3) occur [src/paths.rs:66-86](). |

### Path Resolution Logic Flow
This diagram illustrates how `src/paths.rs` resolves the final export location.

**Title: Path Selection Fallback Strategy**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Input File Path"]
        Fallback["Fallback to CWD"]
        Error["Human Readable Error"]
    end

    subgraph "Code Entity Space (src/paths.rs)"
        DED["default_export_dir()"]
        PWBD["pick_writable_base_dir()"]
        IWD["is_writable_dir()"]
        ED["ensure_dir()"]
        Probe[".inp_write_probe"]
    end

    Input --> DED
    DED --> PWBD
    PWBD --> IWD
    IWD -- "File::create(Probe)" --> Result{Success?}
    Result -- "No" --> Fallback
    Result -- "Yes" --> ED
    ED -- "fs::create_dir_all" --> FinalPath["Final Export Path"]
    ED -- "Failure" --> Error
```
**Sources:** [src/paths.rs:17-86]()

---

## AGENTS.md Generation

The `AGENTS.md` file is a specialized navigation guide generated at the end of the export process. Its purpose is to provide immediate context to LLM-based agents (like Cursor, Claude Code, or GitHub Copilot) so they can navigate the export directory without expensive re-indexing or manual exploration.

### Mode-Conditional Documentation
The content of `AGENTS.md` changes dynamically based on the `ExportMode` used during the run.

*   **Consolidated Mode:** The guide emphasizes searching for `func-address: 0xADDR` within the single `decompiled.c` file and notes that raw `memory/` shards are skipped [src/agents_md.rs:43-47]().
*   **Legacy Mode:** The guide directs the agent to the `decompile/` and `disassembly/` directories for per-function files [src/agents_md.rs:29-32]().

### Metadata Header Specification
`write_agents_md` explicitly documents the structure of the metadata headers found at the top of exported functions. This allows the AI to understand that it can find caller/callee information and addresses directly within the source code comments [src/agents_md.rs:39-39]().

### AGENTS.md Data Flow
This diagram shows how system configuration and export results are transformed into the AI navigation guide.

**Title: AGENTS.md Construction Flow**
```mermaid
graph LR
    subgraph "Input Data"
        Mode["ExportMode (Enum)"]
        Count["func_count (usize)"]
        OutDir["out_dir (PathBuf)"]
    end

    subgraph "src/agents_md.rs"
        WAM["write_agents_md()"]
        StringBuf["String::with_capacity(2048)"]
    end

    subgraph "Output Artifact"
        AMD["AGENTS.md"]
    end

    Mode --> WAM
    Count --> WAM
    OutDir --> WAM
    WAM --> StringBuf
    StringBuf -- "fs::write" --> AMD
    
    subgraph "Content Sections"
        Header["# IDA Export for AI"]
        Layout["## Directory layout"]
        Workflow["## Suggested workflow"]
    end
    
    StringBuf --> Header
    StringBuf --> Layout
    StringBuf --> Workflow
```
**Sources:** [src/agents_md.rs:15-51]()

### Export Mode Differences in AGENTS.md
The following table describes how `AGENTS.md` describes the layout based on the `consolidated` flag [src/agents_md.rs:17-17]().

| Feature | Consolidated Mode (`true`) | Legacy Mode (`false`) |
| :--- | :--- | :--- |
| **Primary Code File** | `decompiled.c` (All-in-one) | `decompile/*.c` (Per-function) |
| **Index File** | `function_list.txt` | `function_index.txt` |
| **Memory Dumps** | Skipped | `memory/` (1MB shards) |
| **Navigation** | Search via `func-address` | File system navigation |

**Sources:** [src/agents_md.rs:26-47]()

---

# Page: Output Directory Structure

# Output Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/agents_md.rs](src/agents_md.rs)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the directory structure and file artifacts generated by the IDA NO MCP export system. It describes the organization, naming conventions, and purpose of each output component within the `export-for-ai/` directory (or the user-specified output path). The system supports two primary layouts: **Legacy** (per-function files) and **Consolidated** (single-file code export), optimized for different binary sizes and AI context windows [README.md:158-166]().

For detailed documentation of specific file formats and contents:
- **[Decompiled Code Files](#6.1)**: Detailed documentation of `decompile/` (.c files), `decompiled.c`, `disassembly/` fallback, and metadata headers.
- **[Metadata and Symbol Files](#6.2)**: Document the format of `strings.txt`, `imports.txt`, `exports.txt`, `callgraph.txt`, and index files.
- **[Memory Hexdump Files and AGENTS.md](#6.3)**: Explain the `memory/` subdirectory, hexdump formats, and the AI navigation guide.

---

## Export Directory Overview

The export root is determined by the input filename or the `-o` flag in the Rust binary [README.md:118](). In the Python plugin, it defaults to a folder named `<idb_name>_export_for_ai` in the IDB directory [INP.py:300-302]().

### Layout Selection
The structure changes significantly based on the **Export Mode** [README.md:162-166]():
- **Legacy Mode**: Best for small binaries (<20k functions). Creates thousands of small files.
- **Consolidated Mode**: Best for large binaries. Merges all code into `decompiled.c` and uses sampled call graphs to save memory and tokens.

```mermaid
graph TB
    Input["Binary / IDB"]
    ExportRoot["export_for_ai/ (Root)"]
    
    Input -->|"Export Mode Selection"| ExportRoot
    
    ExportRoot --> Shared["Shared Artifacts"]
    Shared --> Strings["strings.txt"]
    Shared --> Imports["imports.txt"]
    Shared --> Exports["exports.txt"]
    Shared --> Agents["AGENTS.md (AI Guide)"]
    
    ExportRoot --> Legacy["Legacy Layout"]
    Legacy --> DecompileDir["decompile/ (*.c)"]
    Legacy --> DisasmDir["disassembly/ (*.asm)"]
    Legacy --> Index["function_index.txt"]
    Legacy --> MemDir["memory/ (Hexdumps)"]
    
    ExportRoot --> Cons["Consolidated Layout"]
    Cons --> SingleC["decompiled.c (All Code)"]
    Cons --> FuncList["function_list.txt"]
    Cons --> CallGraph["callgraph.txt (Sampled)"]
```
**Sources:** [README.md:158-166](), [src/agents_md.rs:26-38]()

---

## Directory Layout Comparison

The following table compares the two layouts and their specific artifacts:

| Path | Mode | Purpose | Source Reference |
|------|------|---------|------------------|
| `AGENTS.md` | Both | **AI Navigation Guide**: Instructions for the LLM. | [src/agents_md.rs:15-51]() |
| `decompiled.c` | Cons. | Single file containing all decompiled functions. | [README.md:183]() |
| `decompile/` | Legacy | Directory containing one `.c` file per function. | [README.md:184]() |
| `disassembly/` | Legacy | Directory containing `.asm` for decompilation fallbacks. | [README.md:185]() |
| `function_list.txt`| Cons. | Flat list of addresses, names, and types. | [README.md:186]() |
| `function_index.txt`| Legacy | Detailed index with full caller/callee addresses. | [README.md:187]() |
| `callgraph.txt` | Cons. | Sampled BFS sub-graph from entry/export points. | [README.md:188]() |
| `memory/` | Legacy | 1MB hex chunks of binary segments. | [README.md:196]() |
| `strings.txt` | Both | Extracted strings (filtered by length in Cons. mode). | [README.md:193]() |

**Sources:** [README.md:181-197](), [src/agents_md.rs:26-38]()

---

## Mapping Code Entities to Files

This diagram shows how internal IDA entities and Rust/Python structures map to the resulting file system artifacts.

```mermaid
graph LR
    subgraph "IDA Internal Space"
        IFunc["ida_funcs (Functions)"]
        IStr["idautils.Strings"]
        IImp["ida_nalt.imports"]
        ISeg["ida_segment (Segments)"]
    end

    subgraph "Code Processing (Rust/Python)"
        Job["_FuncExportJob / DecResult"]
        CG["CallGraph BFS Sampler"]
        Mem["Memory Chunking (1MB)"]
    end

    subgraph "File System (Output)"
        CFile["decompile/0xADDR.c"]
        SingleC["decompiled.c"]
        CGFile["callgraph.txt"]
        MemFile["memory/ADDR--ADDR.txt"]
    end

    IFunc --> Job
    Job -->|"Legacy"| CFile
    Job -->|"Consolidated"| SingleC
    
    IFunc --> CG
    CG --> CGFile
    
    ISeg --> Mem
    Mem --> MemFile
```
**Sources:** [INP.py:58-117](), [src/decompile.rs:18-40](), [src/callgraph.rs:15-30](), [src/hexdump.rs:35-50]()

---

## File Naming Conventions

The export system uses consistent patterns to allow AI models to "guess" file locations or cross-reference addresses.

### Function-Based Naming (Legacy)
- **Pattern**: `decompile/{hex_address}.c` or `disassembly/{hex_address}.asm`
- **Example**: `decompile/0x401000.c`
- **Logic**: Uses `hex(func_ea)` in Python [INP.py:91]() or formatted hex in Rust to ensure uniqueness.

### Memory Chunk Naming
- **Pattern**: `memory/{start_address}--{end_address}.txt`
- **Example**: `memory/00400000--00500000.txt`
- **Logic**: Segments are split into 1MB chunks to prevent single large files from crashing AI IDE indexers [INP.py:207](), [src/hexdump.rs:45]().

### Metadata Headers
Every code file (or entry in `decompiled.c`) starts with a standardized block to provide context to the LLM:
```c
/*
 * func-name: main
 * func-address: 0x401000
 * export-type: decompile
 * callers: 0x400500, 0x400600
 * callees: 0x402000
 */
```
**Sources:** [README_EN.md:52-62](), [src/agents_md.rs:39]()

---

## The AI Navigation Guide (`AGENTS.md`)

At the end of every export, the system generates `AGENTS.md`. This file acts as a "README" specifically for the AI Agent (e.g., Cursor, Claude Code) [src/agents_md.rs:4-5]().

It includes:
1. **Export Metadata**: Mode used and total function count [src/agents_md.rs:22-25]().
2. **Directory Map**: Explanation of what is in each folder [src/agents_md.rs:27-38]().
3. **Suggested Workflow**: Step-by-step instructions for the AI on how to start analyzing the binary (e.g., "Read `imports.txt` first") [src/agents_md.rs:40-44]().

For details on how the AI uses this file, see **[Memory Hexdump Files and AGENTS.md](#6.3)**.

**Sources:** [src/agents_md.rs:1-51]()

---

# Page: Decompiled Code Files

# Decompiled Code Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/agents_md.rs](src/agents_md.rs)
- [src/writers.rs](src/writers.rs)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the decompiled code artifacts generated by IDA NO MCP. Depending on the binary size and selected mode, these files represent the highest semantic value output of the system, containing human-readable C pseudocode (via Hex-Rays) or assembly fallback, enriched with metadata headers for AI navigation.

The system supports two primary layouts:
1.  **Legacy Mode**: Individual `.c` or `.asm` files per function, suitable for small to medium binaries.
2.  **Consolidated Mode**: A single, streaming `decompiled.c` file containing all functions, designed to prevent memory and token explosions on large binaries.

**Sources:** [README.md:158-166](), [src/writers.rs:3-8]()

---

## Output Layouts and File Organization

### Legacy Mode Layout
In Legacy mode (default for < 20,000 functions), code is partitioned into subdirectories:

| Path | Content |
| :--- | :--- |
| `decompile/` | One `.c` file per successfully decompiled function, named `0xADDR.c`. |
| `disassembly/` | One `.asm` file per function where decompilation failed but disassembly succeeded. |
| `function_index.txt` | A streaming index mapping addresses to file paths and basic metadata. |

**Sources:** [src/writers.rs:89-95](), [oldpython/INP.py:60-61]()

### Consolidated Mode Layout
In Consolidated mode (default for > 20,000 functions), code is streamed into a single file to maintain $O(1)$ memory usage and $O(N)$ file handles (where $N=1$):

| Path | Content |
| :--- | :--- |
| `decompiled.c` | A single file containing all functions (C and ASM fallback) appended sequentially. |
| `function_list.txt` | A simplified index optimized for large-scale grepping. |

**Sources:** [src/writers.rs:41-44](), [README.md:168-175]()

---

## Metadata Headers

Every function exported, whether in a standalone file or the consolidated blob, is preceded by a standardized metadata header. This header allows AI models to resolve symbols, addresses, and call relationships without full binary context.

### Header Specification
The header is a C-style block comment generated by `write_func_header` in the Rust implementation and inline in the Python implementation.

```c
/*
 * func-name: sub_401000
 * func-address: 0x401000
 * export-type: decompile | disassembly-fallback
 * callers: none   (see callgraph.txt)
 * callees: none   (see callgraph.txt)
 * fallback-reason: [Optional reason for decompilation failure]
 */
```

| Field | Description | Source |
| :--- | :--- | :--- |
| `func-name` | The IDA-assigned or user-defined function name. | [src/writers.rs:161]() |
| `func-address` | The entry point address in lowercase hex (e.g., `0x401000`). | [src/writers.rs:163]() |
| `export-type` | Indicates if the body is `decompile` or `disassembly-fallback`. | [src/writers.rs:164]() |
| `callers`/`callees` | In Legacy mode, these may contain comma-separated addresses. In Consolidated, they default to `none` to save tokens, deferring to `callgraph.txt`. | [src/writers.rs:167-168]() |

**Sources:** [src/writers.rs:158-175](), [oldpython/INP.py:82-89](), [src/agents_md.rs:39-39]()

---

## Decompilation and Fallback Logic

### The Decompilation Pipeline
The system attempts to extract C pseudocode using the Hex-Rays decompiler. If this fails (e.g., due to complex control flow or lack of a decompiler license for that architecture), it falls back to disassembly.

```mermaid
graph TD
    Start["Function Discovery"] --> Kind{"Check FuncKind"}
    Kind -- "SkipLib/Thunk" --> Skip["decompile_skipped.txt"]
    Kind -- "Decompile" --> TryDec["ida_hexrays.decompile()"]
    
    TryDec -- "Success" --> WriteC["Write .c / decompiled.c"]
    TryDec -- "Failure" --> TryAsm["Disassembly Fallback"]
    
    TryAsm -- "Success" --> WriteAsm["Write .asm / decompiled.c"]
    TryAsm -- "Failure" --> Fail["decompile_failed.txt"]
    
    subgraph "Metadata Header Generation"
        WriteC
        WriteAsm
    end
```

**Sources:** [src/decompile.rs:22-22](), [oldpython/INP.py:72-77](), [src/writers.rs:105-108]()

### Disassembly Fallback
When decompilation fails, the system generates a `.asm` body. In the Rust implementation, this is triggered if `ida_hexrays::decompile` returns an error or if the function is explicitly marked as needing fallback during discovery.

**Sources:** [src/decompile.rs:125-148](), [oldpython/INP.py:102-104]()

---

## Indexing Files

### function_index.txt (Legacy)
Used in legacy mode to provide a machine-readable map of the `decompile/` and `disassembly/` directories.
- **Format**: `Address | Name | Type | Relative Path | Callers | Callees | Fallback Reason`
- **Implementation**: Written using `BufWriter` to ensure O(1) memory during export.

**Sources:** [src/writers.rs:95-100](), [src/writers.rs:137-145]()

### function_list.txt (Consolidated)
A condensed version for large binaries where path information is redundant (since all code is in `decompiled.c`).
- **Format**: `Address | Name | Type | Fallback Reason`
- **Implementation**: Optimized for quick scanning by AI agents to locate function offsets within the consolidated file.

**Sources:** [src/writers.rs:44-44](), [src/writers.rs:68-75]()

---

## Implementation Details: Rust `Writer`

The Rust `Writer` struct handles the physical I/O on a dedicated thread, receiving `DecResult` objects over a channel from the decompiler loop.

```mermaid
sequenceDiagram
    participant Main as Decompile Loop
    participant Chan as mpsc::Channel
    participant W as Writer Thread
    participant FS as File System

    Main->>Chan: send(DecResult)
    Chan->>W: recv()
    
    alt Mode == Consolidated
        W->>FS: Append to decompiled.c
        W->>FS: Append to function_list.txt
    else Mode == Legacy
        W->>FS: Create decompile/0xADDR.c
        W->>FS: Append to function_index.txt
    end
    
    Note over W: BufWriter flushes every ~64KB
```

### O(1) Memory Strategy
Unlike traditional IDA plugins that might build a full list of functions in memory before writing, `IDA-NO-MCP` uses `BufWriter` and `OpenOptions::append(true)`. This ensures that even with 2,000,000 functions, the memory footprint remains constant regardless of the output size.

**Sources:** [src/writers.rs:3-12](), [src/writers.rs:46-58](), [src/writers.rs:96-100]()

---

## AI Navigation Guide (AGENTS.md)

At the end of every export, the system generates `AGENTS.md`. This file serves as a "ReadMe" for AI agents (like Cursor or Claude Code), explaining the directory structure and how to use the metadata headers to navigate the code.

**Key instructions provided to the AI:**
1.  **Global Picture**: Start with `imports.txt`, `exports.txt`, and `strings.txt`.
2.  **Entry Points**: Locate starting functions in `exports.txt`.
3.  **Navigation**: Jump to specific logic by searching for `func-address: 0xADDR` within `decompiled.c` or the `decompile/` directory.

**Sources:** [src/agents_md.rs:15-51](), [README.md:189-189]()

---

# Page: Metadata and Symbol Files

# Metadata and Symbol Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/callgraph.rs](src/callgraph.rs)
- [src/metadata.rs](src/metadata.rs)

</details>



## Purpose and Scope

This document describes the metadata and symbol files generated by both the Python plugin (`INP.py`) and the Rust binary (`inp`). These artifacts—`strings.txt`, `imports.txt`, `exports.txt`, `callgraph.txt`, and `function_list.txt`/`function_index.txt`—capture the symbolic and structural skeleton of a binary. They provide the essential cross-referencing context that allows AI models to understand library dependencies, string usage, and function reachability.

For documentation on decompiled code, see [6.1 Decompiled Code Files](). For memory hexdumps, see [6.3 Memory Hexdump Files and AGENTS.md]().

---

## Overview: Metadata Generation

The system extracts symbolic information using either the IDA Python APIs or the `idalib` Rust bindings. While the Python plugin focuses on a comprehensive dump for smaller binaries, the Rust implementation introduces optimized sampling and streaming for large-scale binaries.

### Data Flow and Architecture

```mermaid
graph TB
    subgraph "Data Sources (IDA Pro)"
        Strings["String Window / idautils.Strings"]
        Names["Name List / idb.names"]
        Xrefs["Code Xrefs / idb.first_xref_from"]
    end
    
    subgraph "Processing Logic"
        M_Rust["src/metadata.rs"]
        CG_Rust["src/callgraph.rs"]
        P_Py["oldpython/INP.py"]
    end
    
    subgraph "Symbol Artifacts"
        S_TXT["strings.txt"]
        I_TXT["imports.txt"]
        E_TXT["exports.txt"]
        CG_TXT["callgraph.txt"]
    end
    
    Strings --> M_Rust
    Names --> M_Rust
    Xrefs --> CG_Rust
    
    M_Rust --> S_TXT
    M_Rust --> I_TXT
    M_Rust --> E_TXT
    CG_Rust --> CG_TXT
    
    P_Py --> S_TXT
    P_Py --> I_TXT
    P_Py --> E_TXT
```

**Sources:** [src/metadata.rs:1-115](), [src/callgraph.rs:1-120](), [oldpython/INP.py:118-200]()

---

## strings.txt

The `strings.txt` file contains all string literals extracted from the binary. In **consolidated mode** (used for large binaries), the system applies a length filter to reduce noise and token usage.

### Format Specification
The file uses a pipe-delimited format (`|`):
`address | length | string` (Rust/Consolidated)
`address | length | type | string` (Python/Legacy)

| Field | Description | Example |
| :--- | :--- | :--- |
| **address** | Hexadecimal memory address | `401000` |
| **length** | Character/Byte count | `12` |
| **type** | Encoding (Python only): ASCII, UTF-16, UTF-32 | `ASCII` |
| **string** | Escaped content (`\n` and `\r` replaced) | `Hello\nWorld` |

### Implementation Details
- **Filtering:** In Rust, `LARGE_STRING_MIN_LEN` (default 0, but configurable) is applied when `consolidated` is true [src/metadata.rs:16-35]().
- **Escaping:** Newlines and carriage returns are replaced to ensure a single-line-per-entry format [src/metadata.rs:32-33](), [oldpython/INP.py:141]().

**Sources:** [src/metadata.rs:17-38](), [oldpython/INP.py:118-148]()

---

## imports.txt and exports.txt

These files map addresses to symbolic names for external dependencies and public entry points.

### Format
Both files use a colon-delimited format: `address:name`.

### Identification Strategy
- **Exports:** The Rust implementation identifies exports by iterating through `idb.names()` and selecting entries where `nm.is_public()` is true [src/metadata.rs:54-59](). The Python version uses `ida_entry.get_entry_qty()` [oldpython/INP.py:188-197]().
- **Imports:** Rust classifies imports by segment name. Any named address within segments containing `extern`, `.got`, `__got`, or `.idata` is treated as an import [src/metadata.rs:75-86](). Python uses `ida_nalt.enum_import_names` [oldpython/INP.py:160-173]().

**Sources:** [src/metadata.rs:46-98](), [oldpython/INP.py:150-200]()

---

## callgraph.txt (Consolidated Mode Only)

For large binaries, generating a full caller/callee index for every function is computationally expensive. `callgraph.txt` provides a **sampled skeleton** of the program's control flow.

### BFS Sampling Logic
The Rust binary performs a Breadth-First Search (BFS) starting from public entry points (roots):
1. **Roots:** Publicly named functions [src/callgraph.rs:59-68]().
2. **Hops:** Limited by `LARGE_CALLGRAPH_BFS_HOPS` [src/callgraph.rs:79]().
3. **Nodes:** Capped by `LARGE_CALLGRAPH_MAX_NODES` to prevent memory exhaustion [src/callgraph.rs:80]().
4. **Edges:** Collected by walking function instructions and resolving code cross-references (xrefs) [src/callgraph.rs:23-48]().

### File Format
```text
# Roots: 10 | Hops: 3 | Nodes: 150 | Edges: 400
# Format: caller_addr -> callee_addr
401000 | main -> 402500 | sub_402500
```

**Sources:** [src/callgraph.rs:1-120](), [src/config.rs:10-15]()

---

## Function List and Index

Depending on the export mode, a summary of all discovered functions is generated to serve as a primary lookup table for AI agents.

### function_list.txt (Consolidated)
A single-line-per-function summary used in consolidated mode.
- **Format:** `address | name | type | fallback_reason`
- **Purpose:** Fast lookup in a single large `decompiled.c` file.

### function_index.txt (Legacy)
A detailed index used when functions are exported to individual files.
- **Content:** Includes `callers:` and `callees:` address lists for every function.
- **Streaming:** Both implementations stream this file to disk to maintain $O(1)$ memory usage relative to the number of functions [oldpython/INP.py:280-305]().

**Sources:** [src/writers.rs:50-90](), [oldpython/INP.py:270-310]()

---

## Parsing Strategies for AI Tools

To effectively use these files in an AI context (e.g., Cursor, Claude Code), the following parsing logic is recommended:

### Logic Association Diagram

```mermaid
graph TD
    subgraph "Natural Language Query"
        UserQ["'Find where the string /etc/passwd is used'"]
    end
    
    subgraph "Code Entity Space"
        S_Parser["Parse strings.txt -> Find Address 0x40A0"]
        X_Parser["Search decompiled.c for 0x40A0"]
        CG_Parser["Check callgraph.txt for reachability from main"]
    end
    
    UserQ --> S_Parser
    S_Parser --> X_Parser
    X_Parser --> CG_Parser
```

### Parsing Implementation (Pseudocode)
- **Pipe-Delimited:** Split by ` | ` and trim whitespace. Note that addresses are typically in Hex without the `0x` prefix in the Rust output for brevity.
- **Colon-Delimited:** Split by the first occurrence of `:`.
- **Comments:** Always ignore lines starting with `#`.

**Sources:** [src/metadata.rs:21-25](), [src/callgraph.rs:111-112]()

---

# Page: Memory Hexdump Files and AGENTS.md

# Memory Hexdump Files and AGENTS.md

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/agents_md.rs](src/agents_md.rs)
- [src/hexdump.rs](src/hexdump.rs)

</details>



## Purpose and Scope

This document describes the memory hexdump files and the `AGENTS.md` navigation guide generated by both the Python plugin (`INP.py`) and the Rust binary (`inp`). These artifacts provide raw binary context and a structural map for AI agents (like Cursor or Claude Code) to navigate the exported codebase without manual exploration.

For large binaries, the system employs a "Consolidated Mode" which skips the `memory/` subdirectory to prevent token and memory explosion [README.md:168-173]().

---

## Memory Hexdump Files

Memory hexdump files contain raw binary data extracted from IDA Pro's segments, formatted as human-readable text.

### Directory Structure and Chunking
Memory files are exported to the `memory/` subdirectory. To maintain O(1) memory usage and avoid overwhelming AI context windows, segments are split into **1MB chunks** [src/hexdump.rs:5-14](), [oldpython/INP.py:207]().

```
export-for-ai/
└── memory/
    ├── 00000000--00100000.txt  # 1MB chunk
    ├── 00100000--0018A000.txt  # Partial chunk at segment end
    └── ...
```

### Filename Convention
Filenames encode the address range using 8-digit hexadecimal values [src/hexdump.rs:30](), [oldpython/INP.py:229]():
`{START_ADDR:08X}--{END_ADDR:08X}.txt`

### Hexdump Format
Each file includes a header and lines representing 16 bytes of memory.

**Line Format:**
`{ADDRESS:016X} | {HEX_BYTES} | {ASCII}`

- **Address**: 64-bit hex address.
- **Hex Bytes**: Space-separated hex values, with an extra space after the 8th byte for readability [oldpython/INP.py:260-262]().
- **ASCII**: Printable characters (`0x20-0x7E`) or `.` for others [src/hexdump.rs:61-64]().

**Sources:** [src/hexdump.rs:1-71](), [oldpython/INP.py:202-284]()

---

## AGENTS.md Navigation Guide

`AGENTS.md` is a critical metadata file generated at the end of every export. Its purpose is to provide an immediate "map" for AI models to understand the directory layout and suggested workflows [src/agents_md.rs:1-5]().

### Content and Structure
The file is dynamically generated based on the chosen `ExportMode` [src/agents_md.rs:15-17]().

| Section | Description |
| :--- | :--- |
| **Export Mode** | Indicates if the export is `legacy` or `consolidated` [src/agents_md.rs:22-25](). |
| **Directory Layout** | A table mapping paths (e.g., `decompiled.c`, `callgraph.txt`) to their contents [src/agents_md.rs:26-38](). |
| **Metadata Header** | An example of the C-comment header found in decompiled files [src/agents_md.rs:39](). |
| **Suggested Workflow** | Step-by-step instructions for the AI to find entry points and trace calls [src/agents_md.rs:40-47](). |

**Sources:** [src/agents_md.rs:1-51](), [README.md:189]()

---

## Implementation Diagrams

### Memory Export Data Flow
This diagram illustrates how raw bytes move from the IDA database to sharded text files.

```mermaid
graph TD
    subgraph "IDA Database (IDB)"
        Segments["idb.segments()"]
        RawBytes["idb.get_bytes()"]
    end

    subgraph "hexdump.rs / INP.py Logic"
        Iter["Segment Iterator"]
        Chunker["1MB Chunk Logic<br/>(CHUNK = 1024*1024)"]
        Formatter["Hexdump Formatter<br/>(Address | Hex | ASCII)"]
    end

    subgraph "Filesystem"
        MemDir["/memory/ directory"]
        TxtFiles["00400000--00500000.txt"]
    end

    Segments --> Iter
    Iter --> Chunker
    Chunker --> RawBytes
    RawBytes --> Formatter
    Formatter --> TxtFiles
    TxtFiles -.-> MemDir
```
**Sources:** [src/hexdump.rs:18-39](), [oldpython/INP.py:213-230]()

### AGENTS.md Generation Logic
This diagram shows how the system state influences the generated AI guide.

```mermaid
graph LR
    subgraph "System State"
        Mode["ExportMode (Legacy/Consolidated)"]
        Count["Total Function Count"]
    end

    subgraph "agents_md.rs :: write_agents_md"
        Builder["String Builder<br/>(2048 chars capacity)"]
        Logic{"Is Consolidated?"}
    end

    subgraph "Output Artifact"
        AMD["AGENTS.md"]
    end

    Mode --> Builder
    Count --> Builder
    Mode --> Logic
    Logic -- "Yes" --> B1["Add 'memory/ skipped' note"]
    Logic -- "No" --> B2["Add 'memory/' to layout table"]
    B1 --> AMD
    B2 --> AMD
    Builder --> AMD
```
**Sources:** [src/agents_md.rs:12-51]()

---

## Comparison of Modes

The presence of memory files and the content of `AGENTS.md` change significantly between modes to optimize for performance and token usage.

| Feature | Legacy Mode | Consolidated Mode |
| :--- | :--- | :--- |
| **Memory Files** | Generated in `memory/` [src/hexdump.rs:1](). | **Skipped** (Too large for AI) [README.md:173](). |
| **AGENTS.md Content** | Points to `decompile/` and `function_index.txt` [src/agents_md.rs:29-32](). | Points to `decompiled.c` and `callgraph.txt` [src/agents_md.rs:28-33](). |
| **AI Navigation** | AI searches individual files. | AI searches `func-address: 0xADDR` within one file [src/agents_md.rs:43](). |

**Sources:** [README.md:160-166](), [src/agents_md.rs:15-51]()

---

# Page: AI Integration Guide

# AI Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/agents_md.rs](src/agents_md.rs)

</details>



## Purpose and Scope

This document explains how to use IDA NO MCP exports with AI-powered IDEs (such as **Cursor**) and command-line agents (such as **Claude Code**). The core philosophy of this project is that **Text, Source Code, and Shell are LLM native languages** [README.md:15-15](). By exporting IDA's complex internal database into standardized text formats, we enable AI tools to leverage their native indexing, parallel processing, and semantic search capabilities for reverse engineering.

For details on tool-specific workflows, see [Using with AI IDEs](#7.1). For information on enriching the AI's knowledge base with external files, see [Context Enhancement](#7.2).

---

## AI IDE Workspace Architecture

The system is designed for zero-configuration integration. Once an export is performed via the Python plugin or Rust binary, the resulting directory structure is optimized for AI consumption.

### Workspace Directory Structure

The export process creates an `export-for-ai/` directory. Depending on the `ExportMode` (Legacy vs. Consolidated), the internal layout adjusts to balance detail with token efficiency [README.md:162-166]().

```
{IDB_directory}/
├── export-for-ai/          # Primary exports
│   ├── AGENTS.md           # AI Navigation Guide (Auto-generated)
│   ├── decompiled.c        # Consolidated code (Consolidated mode)
│   ├── decompile/          # Per-function .c files (Legacy mode)
│   ├── callgraph.txt       # Sampled BFS call graph
│   ├── strings.txt         # Address-indexed strings
│   ├── imports.txt         # External dependencies
│   └── exports.txt         # Public interfaces
├── apk/                    # Optional: Android decompilation
├── docs/                   # Optional: Analysis notes
└── codes/                  # Optional: Scripts and exploits
```

**Opening the Workspace**: In any AI IDE, open the **IDB directory** (the parent of `export-for-ai/`) as the workspace root. This allows the AI to index the primary exports alongside your own notes and scripts [README_EN.md:98-107]().

Sources: [README.md:158-189](), [src/agents_md.rs:26-38](), [README_EN.md:98-107]()

---

## Bridging Natural Language to Code Entity Space

The following diagrams illustrate how the AI bridges your natural language queries to specific code entities within the IDA NO MCP export structure.

### Diagram 1: Entity Mapping
This diagram shows how system-level concepts are mapped to specific file entities generated by the `ExportPipeline` (Python) or `src/main.rs` (Rust).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q1["'What does this function do?'"]
        Q2["'Where is this string used?'"]
        Q3["'What are the entry points?'"]
    end

    subgraph "Code Entity Space"
        subgraph "Logic & Control Flow"
            C1["decompile/*.c"]
            C2["decompiled.c"]
            C3["callgraph.txt"]
        end
        subgraph "Data & Symbols"
            D1["strings.txt"]
            D2["imports.txt"]
            D3["exports.txt"]
        end
    end

    Q1 --> C1
    Q1 --> C2
    Q2 --> D1
    Q3 --> D3
    C1 -.->|"func-address header"| C3
    D1 -.->|"address reference"| C2
```
Sources: [src/agents_md.rs:26-35](), [README_EN.md:50-62]()

### Diagram 2: Context Resolution Flow
This diagram tracks how an AI agent resolves a complex query by traversing the metadata headers defined in `src/agents_md.rs` and the export files.

```mermaid
sequenceDiagram
    participant User as "Reverse Engineer"
    participant Agent as "AI Agent (Cursor/Claude)"
    participant Meta as "AGENTS.md & Metadata Headers"
    participant Code as "decompiled.c / decompile/"
    participant Graph as "callgraph.txt"

    User->>Agent: "Trace the authentication flow starting from the 'login' export"
    Agent->>Meta: Read AGENTS.md for layout
    Agent->>Code: Search for 'login' in exports.txt / decompiled.c
    Code-->>Agent: Found sub_401000 at 0x401000
    Agent->>Graph: Look up 0x401000 in callgraph.txt
    Graph-->>Agent: Returns BFS Sampled Neighbors
    Agent->>Code: Retrieve logic for callees (sub_402000, etc.)
    Agent-->>User: "Flow: login -> sub_402000 (SHA256) -> sub_403000 (DB Check)"
```
Sources: [src/agents_md.rs:39-47](), [README.md:181-195]()

---

## AI Navigation via AGENTS.md

A critical component of the integration is the `AGENTS.md` file, generated by `src/agents_md.rs`. This file serves as a "system prompt" for the AI IDE, explaining the export layout so the model doesn't have to "guess" the directory structure [src/agents_md.rs:1-5]().

### Metadata Headers
Every exported function (in both Legacy and Consolidated modes) includes a metadata header. This allows the AI to perform O(1) lookups of related functions without needing to re-parse the entire call graph [src/agents_md.rs:39-39]().

```c
/*
 * func-name: sub_401000
 * func-address: 0x401000
 * export-type: decompile | disassembly-fallback
 * callers: none   (see callgraph.txt)
 * callees: none   (see callgraph.txt)
 * fallback-reason: ...   (only on fallback)
 */
```
Sources: [src/agents_md.rs:39-39](), [README_EN.md:52-62]()

---

## Best Practices for AI Analysis

### 1. Leverage Export Modes
- **Legacy Mode**: Best for small-to-medium binaries where you want the AI IDE to use its own file-level indexing for every function [README.md:165-165]().
- **Consolidated Mode**: Essential for large binaries (>20,000 functions). It uses a single `decompiled.c` to prevent "token explosion" and IDE lag [README.md:166-166]().

### 2. The "Living Documentation" Loop
As you analyze, create files in the `docs/` and `codes/` directories.
- **docs/**: Store your high-level findings here. The AI will index these and use them to maintain consistency in naming and logic across sessions [README_EN.md:101-105]().
- **codes/**: Save Frida scripts or PoC exploits here. The AI can then use these as templates for generating new scripts [README_EN.md:101-105]().

### 3. Workflow for Large Binaries
For binaries exceeding 100MB, use the Rust binary `inp` with the `--skip-analysis` flag [README.md:110-111](). This bypasses IDA's lengthy auto-analysis, allowing the AI to start working on the decompiled code immediately.

Sources: [README.md:110-111](), [README.md:160-176](), [README_EN.md:98-107]()

---

## Sub-Topics

### [Using with AI IDEs](#7.1)
Detailed instructions for setting up **Cursor** and **Claude Code**, including how to use the `@Codebase` feature and the `AGENTS.md` auto-start context.

### [Context Enhancement](#7.2)
Guidelines on how to structure the `apk/`, `docs/`, and `codes/` directories to provide the AI model with a multi-layered view of the target (e.g., correlating Smali code with native C functions).

---

# Page: Using with AI IDEs

# Using with AI IDEs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/agents_md.rs](src/agents_md.rs)

</details>



## Purpose and Scope

This document provides specific instructions for using IDA NO MCP exported data with AI-powered IDEs (Cursor, Claude Code, Windsurf, etc.). It explains how these tools leverage the exported directory structure through indexing, parallel processing, and function slicing. It also details the `AGENTS.md` auto-start mechanism which allows AI agents to understand the export layout without manual instruction.

For information about the exported directory structure itself, see [Output Directory Structure](#6). For guidance on adding optional context directories, see [Context Enhancement](#7.2).

---

## The AGENTS.md Auto-Start Context

Every export, whether performed by the Python plugin or the Rust binary, generates an `AGENTS.md` file in the root of the export directory [src/agents_md.rs:14-16](). This file acts as a "README" for LLMs, explaining the layout, metadata formats, and suggested analysis workflows [src/agents_md.rs:20-47]().

### Data Flow: From Export to AI Context

```mermaid
graph TD
    subgraph "IDA NO MCP Export"
        INP["INP.py / inp binary"]
        AM["AGENTS.md"]
        DC["decompiled.c / decompile/*.c"]
        FL["function_list.txt / function_index.txt"]
        CG["callgraph.txt"]
    end

    subgraph "AI IDE (Cursor / Claude Code)"
        Indexer["Indexing Engine"]
        Context["LLM Context Window"]
        SystemPrompt["System Prompt / .cursorrules"]
    end

    INP --> AM
    INP --> DC
    INP --> FL
    INP --> CG

    AM -- "Auto-read on startup" --> Context
    DC -- "Indexed for semantic search" --> Indexer
    FL -- "Lookup table" --> Indexer
    CG -- "BFS Skeleton" --> Indexer

    Indexer --> Context
    SystemPrompt -.-> Context
```

**Diagram: Data Flow into AI IDE Context**

Sources: [src/agents_md.rs:1-5](), [src/agents_md.rs:20-39](), [README.md:188-189]()

---

## AI IDE Optimization Mechanisms

IDA NO MCP is designed to exploit the native strengths of modern AI IDEs: **Text, Source Code, and Shell** [README.md:15-15]().

### 1. Parallel Indexing and Semantic Search
By exporting functions as individual `.c` files (Legacy mode) or a single structured `.c` file with clear metadata headers (Consolidated mode), AI IDEs can efficiently index the code [README.md:18-19](). 
- **Legacy Mode**: The IDE indexes thousands of small files in parallel.
- **Consolidated Mode**: The IDE treats `decompiled.c` as a single source file, using the `/* func-name: ... */` headers to slice the file into logical symbols [src/agents_md.rs:39-39]().

### 2. Function Slicing and Token Management
When dealing with "Mega-Functions" (functions exceeding the `LARGE_BINARY_FUNC_THRESHOLD`), the tool provides structured output that allows the AI to "slice" its attention [README.md:160-166]().
- The `callgraph.txt` provides a sampled BFS skeleton of the program [src/callgraph.rs:13-15](), allowing the AI to understand high-level flow without loading every single function into the context window.
- The `function_list.txt` (Consolidated) or `function_index.txt` (Legacy) serves as a map for the AI to locate specific addresses without scanning raw bytes [src/agents_md.rs:31-32]().

### 3. "Natural Language" to "Code Entity" Mapping

The following diagram illustrates how the system bridges high-level analysis requirements to specific code entities exported by the tool.

```mermaid
graph LR
    subgraph "Natural Language Space (AI)"
        Q1["'Trace the entry point'"]
        Q2["'Find crypto strings'"]
        Q3["'Analyze sub_401234'"]
    end

    subgraph "Code Entity Space (Exported Files)"
        EXP["exports.txt"]
        STR["strings.txt"]
        DEC["decompiled.c / decompile/"]
        CG["callgraph.txt"]
    end

    Q1 --> EXP
    Q1 --> CG
    Q2 --> STR
    Q3 --> DEC
    
    EXP -- "Contains" --> addr["Address: 0x401000"]
    STR -- "Contains" --> sval["'AES_Encrypt'"]
    DEC -- "Contains" --> body["C Source Code"]
```

**Diagram: NL Space to Code Entity Mapping**

Sources: [src/agents_md.rs:40-44](), [README.md:181-195]()

---

## Suggested Analysis Workflows

Based on the `AGENTS.md` generated by the tool, the following workflows are recommended for AI IDEs [src/agents_md.rs:40-44]():

### Workflow A: The "Global Picture" (Bottom-Up)
1. **Query**: "Summarize the external dependencies and interesting strings in this binary."
2. **AI Action**: The AI reads `imports.txt`, `exports.txt`, and `strings.txt` [src/agents_md.rs:41-41]().
3. **Outcome**: Identification of crypto libraries, network protocols, or hardcoded keys.

### Workflow B: Entry Point Trace (Top-Down)
1. **Query**: "Start from the main exports and trace the execution flow to the first network call."
2. **AI Action**: The AI locates entry points in `exports.txt` and uses `callgraph.txt` to follow the BFS-sampled edges [src/agents_md.rs:42-44]().
3. **Outcome**: A high-level map of the program's logic.

### Workflow C: Deep Dive Analysis
1. **Query**: "Explain the logic of the function at 0x401234 and check for buffer overflows."
2. **AI Action**: The AI searches for `func-address: 0x401234` within `decompiled.c` (Consolidated) or opens `decompile/sub_401234.c` (Legacy) [src/agents_md.rs:43-43]().
3. **Outcome**: Detailed code audit of a specific component.

---

## Platform Specifics

### Cursor / Windsurf
- **Indexing**: Ensure the export directory is within the project root. Cursor will automatically index the `.c` and `.txt` files.
- **Context**: Use the `@` symbol to reference `AGENTS.md` or `callgraph.txt` explicitly if the AI seems "lost".

### Claude Code
- **Startup**: Claude Code will typically read `AGENTS.md` immediately upon being pointed at the directory.
- **Tools**: Claude Code can use its shell tools to `grep` through `function_list.txt` or `strings.txt` for specific patterns [README.md:19-19]().

### Implementation Reference
| Feature | Python Implementation (`INP.py`) | Rust Implementation (`inp`) |
| :--- | :--- | :--- |
| **AGENTS.md** | `format_agents_md()` | `src/agents_md.rs` |
| **Call Graph** | `export_callgraph()` | `src/callgraph.rs` |
| **Consolidated Output** | `_ExportPipeline` (append mode) | `src/writers.rs` (`run_consolidated`) |

Sources: [oldpython/INP.py:650-680](), [src/agents_md.rs:15-51](), [src/writers.rs:45-70]()

---

# Page: Context Enhancement

# Context Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



## Purpose and Scope

This document describes the optional context enhancement capabilities of IDA NO MCP, specifically the use of supplementary directories (`apk/`, `docs/`, `codes/`) that can be added to the IDB workspace alongside the core exports. These directories enable reverse engineers to provide additional materials that AI models leverage for comprehensive binary analysis.

By placing these directories in the same workspace as the `export-for-ai/` output, AI IDEs (like Cursor or Claude Code) can index high-level source code, documentation, and scripts to bridge the gap between raw decompilation and human-level understanding.

**Sources:** [README.md:13-19](), [README_EN.md:98-107]()

---

## Context Enhancement Architecture

The IDA NO MCP system generates a baseline export in the `export-for-ai/` directory. The architecture encourages a "workspace" approach where supplementary materials are placed directly in the IDB directory. AI IDEs naturally index these sibling directories, allowing the LLM to cross-reference native code with higher-level context.

### Directory Layout

```mermaid
graph TB
    IDBDir["IDB Directory<br/>(e.g., /path/to/binary.idb)"]
    
    subgraph CoreExports["Core Exports (Generated by INP.py / inp binary)"]
        ExportRoot["export-for-ai/"]
        Decompile["decompile/ or decompiled.c"]
        Memory["memory/"]
        Strings["strings.txt"]
        Agents["AGENTS.md"]
    end
    
    subgraph OptionalContext["Optional Context (User-Managed)"]
        APKDir["apk/"]
        DocsDir["docs/"]
        CodesDir["codes/"]
    end
    
    IDBDir --> ExportRoot
    ExportRoot --> Decompile
    ExportRoot --> Memory
    ExportRoot --> Strings
    ExportRoot --> Agents
    
    IDBDir --> APKDir
    IDBDir --> DocsDir
    IDBDir --> CodesDir
    
    APKDir -.->|"Supplements"| Decompile
    DocsDir -.->|"Annotates"| ExportRoot
    CodesDir -.->|"Extends"| ExportRoot
```

**Diagram: Enhanced Workspace Structure**

The optional directories exist as siblings to `export-for-ai/`. This ensures that:
- Core exports remain clean and can be regenerated via `INP.py` or the `inp` Rust binary without overwriting manual notes [README.md:118-121]().
- AI IDE indexing captures both generated artifacts and curated research materials.
- The `AGENTS.md` file acts as a root navigator for the AI to understand this layout [README.md:189-189]().

**Sources:** [README.md:181-196](), [README_EN.md:98-107]()

---

## The `apk/` Directory

### Purpose

The `apk/` directory holds decompiled Android application code. This provides high-level Java/Kotlin source code that complements IDA's native `.so` (shared object) analysis.

### Typical Content

| Content Type | Description | Recommended Tools |
|--------------|-------------|-------------------|
| Java/Kotlin source | Decompiled application logic | APKLab, JADX |
| AndroidManifest.xml | App structure and permissions | APKLab |
| Resources (res/) | UI strings and layouts | APKLab |

### Integration Example

When analyzing an Android JNI library:
1. **Java Layer** (`apk/`): AI sees `public native String sign(byte[] data);`.
2. **Native Layer** (`export-for-ai/`): AI sees `Java_com_example_app_NativeLib_sign` in `decompiled.c` or `decompile/` [README.md:183-184]().
3. **Correlation**: The AI can explain how the Java frontend prepares data before passing it to the obfuscated native backend.

**Sources:** [README_EN.md:103-103]()

---

## The `docs/` Directory

### Purpose

The `docs/` directory stores human-written notes, analysis reports, and protocol specifications. This creates a knowledge base that the AI references to avoid "hallucinating" logic that has already been verified by the researcher.

### Recommended Content

| Document Type | Purpose | Format |
|---------------|---------|--------|
| Analysis notes | Record findings and TODOs | Markdown (.md) |
| Protocol specs | Documented network/file formats | Markdown |
| Memory layouts | C-style struct definitions | C headers or .md |

### Content Evolution Pattern

```mermaid
graph LR
    subgraph Initial["Initial Export"]
        Export1["export-for-ai/"]
        Docs1["docs/ (empty)"]
    end
    
    subgraph Analysis["Active Analysis"]
        Export2["export-for-ai/"]
        Docs2["docs/crypto_notes.md<br/>docs/api_endpoints.md"]
    end
    
    subgraph DeepDive["Deep Dive"]
        Export3["export-for-ai/"]
        Docs3["docs/crypto_notes.md<br/>docs/structs.h<br/>docs/re_report.md"]
    end
    
    Initial ==> Analysis
    Analysis ==> DeepDive
```

**Diagram: Documentation Growth Over Analysis Lifecycle**

**Sources:** [README_EN.md:104-104]()

---

## The `codes/` Directory

### Purpose

The `codes/` directory contains executable scripts developed during analysis. These artifacts serve as concrete examples of how the binary's logic is exercised.

### Typical Content

| Script Type | Purpose | Example |
|-------------|---------|---------|
| Decryptors | Re-implementing reversed logic | `decrypt_config.py` |
| Frida scripts | Dynamic instrumentation | `hook_api.js` |
| Exploits | Proof-of-concept code | `poc_overflow.py` |

### Code-Centric Analysis Pattern

```mermaid
graph TB
    [AI_Agent] --> [codes_dir]
    [AI_Agent] --> [export_dir]
    
    subgraph "Natural Language Space"
        [docs/notes.md] -- "describes" --> [Logic]
    end
    
    subgraph "Code Entity Space"
        [codes/decrypt.py] -- "implements" --> [sub_401000]
        [export-for-ai/decompile/sub_401000.c] -- "defines" --> [sub_401000]
    end
    
    [Logic] -.-> [sub_401000]
```

**Diagram: Bridging Natural Language and Code Entities**

By seeing a working `decrypt.py` in `codes/`, the AI understands the mathematical intent of the complex bitwise operations in the `sub_401000.c` file exported by the plugin [README_EN.md:52-62]().

**Sources:** [README_EN.md:105-105]()

---

## AI Model Context Integration

### Context Window Composition

Modern AI models with large context windows (e.g., Claude 3.5, GPT-4o) can ingest the entire workspace. The `AGENTS.md` file, generated by both the Python and Rust implementations, serves as the entry point for the AI to understand how to use these directories [README.md:189-189]().

### Query Resolution Examples

| User Query | Context Sources Utilized |
|------------|-------------------------|
| "How does the app sign requests?" | `apk/` (Java callsite) + `export-for-ai/` (Native implementation) |
| "Decode this memory blob" | `export-for-ai/memory/` + `codes/decrypt.py` |
| "What is the purpose of sub_1234?" | `export-for-ai/decompile/sub_1234.c` + `docs/analysis_notes.md` |

### Best Practices

1.  **Markdown First**: Use `.md` for documentation in `docs/` as LLMs handle markdown structure better than plain text.
2.  **Small Chunks**: If a script in `codes/` is very large, break it down so the AI can index specific modules.
3.  **Address References**: Always include the hex address (e.g., `0x401000`) in your notes in `docs/`. This allows the AI to link your note to the specific file in `export-for-ai/decompile/sub_401000.c` [README_EN.md:55-55]().

**Sources:** [README.md:15-19](), [README_EN.md:98-107]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Cargo.toml](Cargo.toml)
- [build.rs](build.rs)

</details>



This page provides a high-level overview of the Rust build system for the `inp` binary, its dependency on the `idalib` ecosystem, and the automated multi-platform CI/CD pipelines used for validation and releases.

The `inp` project uses a standard Rust toolchain managed by Cargo, but requires specific environment configurations to link against the proprietary IDA Pro SDK and libraries.

## Cargo Configuration and idalib Linkage

The build system is centered around `Cargo.toml` and a specialized `build.rs` script that handles the complexities of linking against IDA Pro's shared libraries.

*   **Dependencies**: The project relies on `idalib` for IDA Pro bindings, `clap` for CLI argument parsing, `rayon` for parallel processing, and `anyhow` for error handling [.Cargo.toml:11-15]().
*   **Linkage**: The `build.rs` script calls `idalib_build::configure_linkage()` [.build.rs:3-6](). This requires the `IDADIR` environment variable to be set, pointing to the IDA Pro installation directory containing the `libida` and `libidalib` binaries [.build.rs:1-2]().
*   **Optimization**: The release profile is tuned for performance with `opt-level = 3` and `lto = "thin"` to ensure efficient processing of large binaries [.Cargo.toml:20-24]().
*   **Local Development**: For developers working on the `idalib` bindings themselves, the project supports a path-dependency override pattern via `Cargo.toml.dev.example` [.Cargo.toml:8-10]().

For detailed configuration steps and linkage requirements, see [Cargo Configuration and idalib Linkage](#8.1).

### Build System Architecture

The following diagram illustrates the relationship between the Rust build process, environment variables, and external IDA dependencies.

**Figure 1: Rust Build and Linkage Flow**
```mermaid
graph TD
    subgraph "Local Environment"
        ENV["IDADIR Env Var"]
        SDK["IDA SDK / Libs"]
    end

    subgraph "Rust Build System"
        BRS["build.rs"]
        IB["idalib-build"]
        CARGO["Cargo.toml"]
    end

    subgraph "Output"
        BIN["inp binary"]
    end

    ENV --> BRS
    SDK --> IB
    IB --> BRS
    CARGO --> BIN
    BRS --> BIN
    
    style BIN stroke-width:4px
```
Sources: [.build.rs:1-6](), [.Cargo.toml:1-24]()

## Multi-Platform Release Workflow

The project utilizes GitHub Actions to automate the build process across macOS, Linux, and Windows. This ensures cross-platform compatibility and catches regression issues early.

*   **Matrix Builds**: The CI pipeline builds for `aarch64-apple-darwin` (M1/M2), `x86_64-apple-darwin` (Intel Mac), `x86_64-unknown-linux-gnu`, and `x86_64-pc-windows-msvc` [.github/workflows/release.yml:38-100]().
*   **Platform Dependencies**: Linux builds require `libclang-dev` [.github/workflows/release.yml:71](), while Windows builds utilize the `install-llvm-action` to provide the necessary `bindgen` environment [.github/workflows/release.yml:86-92]().
*   **SDK Stubs**: Because the CI runners do not have a licensed IDA Pro installation, the build links against SDK stubs. This allows the binary to be compiled and validated for CI, though the resulting artifacts require a local IDA installation to run [.github/workflows/release.yml:3-18]().
*   **Artifacts**: Successful builds are uploaded as GitHub Action artifacts, following a standard naming convention like `inp-x86_64-apple-darwin` [.github/workflows/release.yml:56-61]().

For details on the CI configuration and artifact management, see [Multi-Platform Release Workflow](#8.2).

### CI/CD Pipeline Logic

This diagram maps the GitHub Actions workflow to the specific build requirements of each operating system.

**Figure 2: CI Pipeline Entity Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions: release.yml"
        direction TB
        MAC["job: build-macos"]
        LINUX["job: build-linux"]
        WIN["job: build-windows"]
    end

    subgraph "Build Requirements"
        CLANG["libclang-dev"]
        LLVM["LLVM/Clang (bindgen)"]
        SDK_STUB["idalib SDK Stubs"]
    end

    LINUX --> CLANG
    WIN --> LLVM
    MAC --> SDK_STUB
    LINUX --> SDK_STUB
    WIN --> SDK_STUB

    subgraph "Artifacts"
        BIN_MAC["inp-aarch64-apple-darwin"]
        BIN_LINUX["inp-x86_64-unknown-linux-gnu"]
        BIN_WIN["inp-x86_64-pc-windows-msvc.exe"]
    end

    MAC --> BIN_MAC
    LINUX --> BIN_LINUX
    WIN --> BIN_WIN
```
Sources: [.github/workflows/release.yml:38-100]()

## Related Pages
- [Cargo Configuration and idalib Linkage](#8.1)
- [Multi-Platform Release Workflow](#8.2)
- [Local idalib Development Setup](#10.2)

---

# Page: Cargo Configuration and idalib Linkage

# Cargo Configuration and idalib Linkage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [Cargo.toml.dev.example](Cargo.toml.dev.example)
- [build.rs](build.rs)

</details>



This page documents the build system and dependency management for the Rust implementation of IDA NO MCP (`inp`). The project leverages `idalib` to interface with the IDA Pro SDK, requiring specific environment configurations and build-time linkage settings to function correctly across different platforms.

## Dependency Management

The project relies on a small set of high-performance libraries to handle CLI parsing, parallel execution, and IDA Pro integration.

| Dependency | Version | Role |
|:---|:---|:---|
| `idalib` | `0.9` | High-level Rust bindings for the IDA Pro SDK. |
| `idalib-build` | `0.9` | Build-time helper for locating and linking IDA libraries. |
| `clap` | `4` | Command-line argument parsing with `derive` features. |
| `rayon` | `1` | Data-parallelism library used for multi-threaded decompilation. |
| `anyhow` | `1` | Flexible error handling for the application pipeline. |

**Sources:**
- [Cargo.toml:11-18]()

## Build Script and Linkage

The Rust binary must link against IDA's native libraries (e.g., `libida.so`, `libida.dylib`, or `ida.lib`). This is managed by `build.rs` using the `idalib-build` crate.

### The `configure_linkage` Process
The `main` function in `build.rs` calls `idalib_build::configure_linkage()` [build.rs:4-4](). This function performs the following tasks at compile time:
1.  **Environment Variable Lookup**: It searches for the `IDADIR` environment variable, which must point to the directory containing the IDA Pro executables (`ida` or `idat`).
2.  **Library Path Resolution**: Based on the target OS, it identifies the correct library files within the `IDADIR`.
3.  **Cargo Instructions**: It emits `cargo:rustc-link-search` and `cargo:rustc-link-lib` instructions to the Rust compiler to ensure the binary is correctly linked against the IDA SDK.

### Build Logic Flow
The following diagram illustrates how the build system resolves dependencies and prepares the binary for linkage.

**Build Linkage Data Flow**
```mermaid
graph TD
    subgraph "Environment"
        ENV_IDADIR["IDADIR Variable"]
    end

    subgraph "Build Phase (build.rs)"
        BRS["build.rs main()"]
        CL["idalib_build::configure_linkage()"]
    end

    subgraph "Compiler (rustc)"
        LNK["Linker"]
        BIN["inp Binary"]
    end

    ENV_IDADIR -->|Provides path to IDA SDK| BRS
    BRS --> CL
    CL -->|Emits link-search paths| LNK
    LNK --> BIN
```
**Sources:**
- [build.rs:1-6]()

## Release Profile Optimizations

To ensure the fastest possible export of large binaries, the `Cargo.toml` specifies aggressive optimizations for the `release` profile.

*   **`opt-level = 3`**: Enables all optimizations for speed [Cargo.toml:21-21]().
*   **`lto = "thin"`**: Enables Thin Link-Time Optimization, reducing binary size and improving performance across crate boundaries without the massive compile-time overhead of full LTO [Cargo.toml:22-22]().
*   **`codegen-units = 1`**: Restricts the compiler to a single code generation unit. While this slows down compilation, it allows for better global optimization by the compiler [Cargo.toml:23-23]().

**Sources:**
- [Cargo.toml:20-23]()

## Local Development and idalib Overrides

The default `Cargo.toml` is configured to fetch `idalib` from `crates.io`, which is ideal for CI/CD and standard users [Cargo.toml:8-12](). However, for developers modifying the `idalib` bindings themselves or using an unreleased version of the SDK, a local override pattern is provided.

### Cargo.toml.dev.example
The repository includes a `Cargo.toml.dev.example` file. This file demonstrates how to switch from registry-based dependencies to local path-based dependencies [Cargo.toml.dev.example:1-17]().

**Entity Mapping: Registry vs. Local Path**
```mermaid
graph LR
    subgraph "Standard Setup (Cargo.toml)"
        REG_IDA["idalib = '0.9'"]
        REG_BUILD["idalib-build = '0.9'"]
    end

    subgraph "Dev Setup (Cargo.toml.dev.example)"
        LOC_IDA["idalib = { path = '.../idalib' }"]
        LOC_BUILD["idalib-build = { path = '.../idalib-build' }"]
    end

    REG_IDA -.->|Fetched from| CratesIO["crates.io"]
    LOC_IDA -.->|Linked to| LocalDisk["Local Filesystem"]
```

To use local dependencies:
1. Copy `Cargo.toml.dev.example` dependency lines.
2. Replace the `[dependencies]` and `[build-dependencies]` sections in the active `Cargo.toml` [Cargo.toml.dev.example:5-9]().
3. Update the `path` values to reflect the absolute path of the local `idalib` workspace [Cargo.toml.dev.example:11-17]().

**Sources:**
- [Cargo.toml:8-10]()
- [Cargo.toml.dev.example:1-17]()

---

# Page: Multi-Platform Release Workflow

# Multi-Platform Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)

</details>



The `IDA-NO-MCP` project utilizes a GitHub Actions-based CI/CD pipeline to automate the compilation and distribution of the Rust-based `inp` binary across major operating systems. Due to the project's dependency on `idalib`, which interfaces with commercial IDA Pro SDKs, the workflow is specifically designed to handle platform-specific linking requirements and SDK stub compilation.

## Workflow Purpose and Scope

The release workflow, defined in `.github/workflows/release.yml`, serves two primary functions:
1.  **Validation**: It ensures the codebase compiles cleanly on macOS (Intel/ARM), Linux, and Windows, catching platform-specific API regressions or `bindgen` issues `[.github/workflows/release.yml:17-18]()`.
2.  **Artifact Distribution**: It produces release-ready binaries for all supported platforms, though these binaries require a local IDA Pro installation to run, as the commercial `libida` libraries are not redistributable `[.github/workflows/release.yml:4-9]()`.

### Linkage Architecture

The binary links against `libida`/`libidalib`. During CI, where a licensed IDA Pro installation is absent, the build system links against **SDK stubs**. While this allows the binary to compile, the resulting artifacts will crash if executed on a machine without a valid IDA installation where `IDADIR` is correctly configured `[.github/workflows/release.yml:6-9]()`.

## Workflow Implementation

The workflow is triggered on pushes to `main`, new version tags (`v*`), pull requests, or manual dispatch `[.github/workflows/release.yml:25-31]()`.

### Build Matrix: macOS
The macOS build utilizes a strategy matrix to support both Apple Silicon (M1/M2/M3) and legacy Intel-based Macs.

| Target Architecture | Runner OS | Artifact Name |
|:---|:---|:---|
| `aarch64-apple-darwin` | `macos-14` | `inp-aarch64-apple-darwin` |
| `x86_64-apple-darwin` | `macos-13` | `inp-x86_64-apple-darwin` |

Sources: `[.github/workflows/release.yml:38-47]()`, `[.github/workflows/release.yml:59-60]()`

### Linux Build Environment
The Linux build runs on `ubuntu-latest`. Because `idalib` relies on `bindgen` to interface with C++ headers, the workflow explicitly installs `libclang-dev` as a system dependency `[.github/workflows/release.yml:68-71]()`.

*   **Target**: `x86_64-unknown-linux-gnu`
*   **Artifact**: `inp-x86_64-unknown-linux-gnu` `[.github/workflows/release.yml:77-78]()`

### Windows Build Environment
The Windows build runs on `windows-latest` and requires specific LLVM configuration for the MSVC toolchain. The workflow uses `KyleMayes/install-llvm-action` to provide the necessary Clang environment for `bindgen` `[.github/workflows/release.yml:86-89]()`.

*   **Key Step**: The `LIBCLANG_PATH` environment variable is dynamically set by locating the `clang` binary to ensure the Rust compiler can find the LLVM libraries during the build phase `[.github/workflows/release.yml:90-92]()`.
*   **Target**: `x86_64-pc-windows-msvc`
*   **Artifact**: `inp-x86_64-pc-windows-msvc` `[.github/workflows/release.yml:98-99]()`

## CI Data Flow and Artifacts

The following diagram illustrates how the CI pipeline transforms source code into platform-specific artifacts while managing external dependencies.

**CI Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Trigger Space"
        A["push / tag / dispatch"] --> B["release.yml"]
    end

    subgraph "Job: build-macos"
        M1["macos-14 (ARM)"] -- "cargo build" --> R1["inp (aarch64)"]
        M2["macos-13 (Intel)"] -- "cargo build" --> R2["inp (x86_64)"]
    end

    subgraph "Job: build-linux"
        L1["ubuntu-latest"] --> LC["apt install libclang-dev"]
        LC -- "cargo build" --> R3["inp (linux)"]
    end

    subgraph "Job: build-windows"
        W1["windows-latest"] --> LL["Install LLVM v20"]
        LL --> ENV["Set LIBCLANG_PATH"]
        ENV -- "cargo build" --> R4["inp.exe (windows)"]
    end

    R1 & R2 & R3 & R4 --> U["actions/upload-artifact"]
```
Sources: `[.github/workflows/release.yml:20-100]()`

## Binary Execution and IDADIR

Although the CI produces artifacts, they are functionally "shells" until paired with a local IDA installation. The `idalib` build process (managed via `build.rs` in the Rust crate) looks for the `IDADIR` environment variable to locate the real shared libraries `[.github/workflows/release.yml:13-15]()`.

### Artifact Naming Conventions
Artifacts are named following the target triple convention to avoid ambiguity in multi-platform environments:
*   `inp-aarch64-apple-darwin` `[.github/workflows/release.yml:59]()`
*   `inp-x86_64-apple-darwin` `[.github/workflows/release.yml:59]()`
*   `inp-x86_64-unknown-linux-gnu` `[.github/workflows/release.yml:77]()`
*   `inp-x86_64-pc-windows-msvc` `[.github/workflows/release.yml:98]()`

## Repository Protection
To prevent accidental bloat and ensure the CI remains clean, the `.gitignore` file explicitly excludes build artifacts and IDA-generated temporary files:
*   `/target/`: Excludes all Rust compilation output `[.gitignore:7]()`.
*   `*.i64`, `*.idb`, `*.nam`, `*.til`: Excludes IDA database files that can reach gigabyte sizes `[.gitignore:14-20]()`.
*   `*_export_for_ai/`: Prevents local export results from being committed to the repository `[.gitignore:24]()`.

**Workflow to Code Entity Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions Context"
        WFLOW["release.yml"]
        MATRIX["strategy/matrix"]
    end

    subgraph "Rust Build Context"
        CB["cargo build --release"]
        BGEN["bindgen (LLVM/Clang)"]
        LINK["configure_linkage()"]
    end

    subgraph "Environment Variables"
        ID["IDADIR"]
        LCP["LIBCLANG_PATH"]
    end

    WFLOW --> MATRIX
    MATRIX --> CB
    CB --> BGEN
    BGEN -.-> LCP
    CB --> LINK
    LINK -.-> ID
```
Sources: `[.github/workflows/release.yml:1-100]()`, `[.gitignore:1-29]()`

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oldpython/INP.py](oldpython/INP.py)
- [src/decompile.rs](src/decompile.rs)
- [src/metadata.rs](src/metadata.rs)

</details>



This document provides advanced technical documentation for developers and power users who need to understand the internal implementation details of IDA NO MCP. It covers IDA Python API dependencies, the `idalib` Rust integration, error handling strategies, performance characteristics, and technical constraints.

For specific sub-topics, see [IDA Python API Dependencies](#9.1) and [Error Handling and Logging](#9.2).

---

## API Dependencies and Integration

IDA NO MCP supports two primary execution environments: the Python plugin (`INP.py`) and the Rust standalone binary (`inp`). Both rely on IDA Pro's internal engines but interface with them through different abstraction layers.

### IDA Python API (INP.py)

The Python implementation depends on the standard `ida_*` modules provided by IDA Pro. It uses a defensive initialization pattern to handle environments where the Hex-Rays decompiler may be missing.

| Module | Purpose | Role in Pipeline |
|--------|---------|------------------|
| `ida_hexrays` | Decompiler interface | Core decompilation [INP.py:8-10]() |
| `ida_funcs` | Function metadata | Discovery and classification [INP.py:11]() |
| `ida_nalt` | Database metadata | Path and import resolution [INP.py:12]() |
| `ida_bytes` | Byte-level access | Memory dumping and flag checks [INP.py:15]() |
| `idautils` | Iteration utilities | Cross-reference and head walking [INP.py:17]() |
| `ida_kernwin` | UI/Timer integration | Non-blocking UI execution [INP.py:20]() |

### Rust idalib Bindings (inp)

The Rust binary uses `idalib` to interface with IDA's shared libraries (`libida`). This allows for high-performance, headless execution outside of the IDA GUI.

*   **Thread Affinity**: IDA's core is generally not thread-safe. The Rust implementation enforces a producer-consumer model where all IDA API calls (decompilation, metadata extraction) stay on the main thread, while file I/O is offloaded to a background `Writer` thread [src/decompile.rs:3-13]().
*   **Known Issues**: `idalib 0.9` has a known bug in the `entries()` iterator that causes an infinite loop. The Rust implementation works around this by walking the `names()` iterator and filtering for public symbols instead [src/metadata.rs:42-45]().

**Sources:** [INP.py:7-24](), [src/decompile.rs:3-13](), [src/metadata.rs:42-45]()

---

## System Architecture

The following diagram bridges the "Natural Language Space" of system requirements to the "Code Entity Space" of the two implementations.

### Implementation Mapping

```mermaid
graph TD
    subgraph "Logic Layer"
        ModeRes["Mode Resolution<br/>(Auto/Legacy/Consolidated)"]
        Batch["Batch Processing<br/>(Timer Ticks / Main Loop)"]
        Limits["Safety Limits<br/>(Size/Insn Thresholds)"]
    end

    subgraph "Python Entity Space (INP.py)"
        PY_Res["_resolve_export_mode()<br/>[INP.py:169-179]"]
        PY_Pipe["_ExportPipeline<br/>[INP.py:788-826]"]
        PY_Lim["MAX_FUNC_SIZE_FOR_DECOMPILE<br/>[INP.py:35-37]"]
    end

    subgraph "Rust Entity Space (inp)"
        RS_Res["ExportMode::resolve()<br/>[src/config.rs]"]
        RS_Pipe["run_decompile_pass()<br/>[src/decompile.rs:64-130]"]
        RS_Lim["insn_count_exceeds()<br/>[src/func_discover.rs:125-135]"]
    end

    ModeRes --> PY_Res
    ModeRes --> RS_Res
    Batch --> PY_Pipe
    Batch --> RS_Pipe
    Limits --> PY_Lim
    Limits --> RS_Lim
```

**Sources:** [INP.py:35-37](), [INP.py:169-179](), [INP.py:788-826](), [src/decompile.rs:64-130](), [src/func_discover.rs:119]()

---

## Error Handling and Robustness

Both implementations are designed for "Graceful Degradation." If a specific component (like the decompiler) fails, the system attempts to provide the next best artifact (like disassembly).

### Error Strategy Matrix

| Failure Point | Python Strategy (`INP.py`) | Rust Strategy (`inp`) |
|---------------|---------------------------|-----------------------|
| **Hex-Rays Missing** | Skip decompilation, log warning [INP.py:9-10]() | Fallback to `disassembly_fallback` [src/decompile.rs:138-179]() |
| **Function Too Large** | Skip to prevent IDA hang [INP.py:35-36]() | Classified as `needs_disasm_fallback` [src/func_discover.rs:107-113]() |
| **Decompile Crash** | Catch Exception, log to `failed_funcs` [INP.py:756-760]() | `DecResult` with `fallback_reason` [src/decompile.rs:27-33]() |
| **I/O Error** | `OSError` with drive context [INP.py:159-165]() | `anyhow::Result` propagation [src/writers.rs:43-55]() |

### Decompilation Fallback Flow

```mermaid
flowchart TD
    Start["Start Function Export"] --> IsLib{"Is Library/Thunk?<br/>[src/func_discover.rs:83]"}
    IsLib -->|Yes| Skip["Skip Function"]
    IsLib -->|No| SizeCheck{"Exceeds Limits?<br/>[INP.py:35]"}
    
    SizeCheck -->|Yes| Disasm["Disassembly Fallback<br/>(ASM Output)"]
    SizeCheck -->|No| Decomp["Hex-Rays Decompile<br/>(C Output)"]
    
    Decomp --> Success{"Success?"}
    Success -->|No| Disasm
    Success -->|Yes| Final["Write to Output"]
    Disasm --> Final
```

**Sources:** [INP.py:35-37](), [INP.py:756-760](), [src/decompile.rs:27-33](), [src/func_discover.rs:83-113]()

---

## Performance and Resource Management

### Memory Streaming (O(1))
To handle large binaries (100MB+), the system avoids loading the entire export into RAM.
*   **Python**: Uses `ThreadPoolExecutor` for parallel I/O and clears the Hex-Rays `cfunc_t` cache periodically [INP.py:54-58]().
*   **Rust**: Uses `BufWriter` for all metadata and a dedicated writer thread that drops function bodies immediately after writing to disk [src/decompile.rs:9-10]().

### Large Binary Heuristics
When the function count exceeds `LARGE_BINARY_FUNC_THRESHOLD` (default 20,000), the system automatically switches to `consolidated` mode [INP.py:49-50](). This prevents the OS from struggling with hundreds of thousands of small files and reduces the token overhead for AI indexing.

### Performance Tunables
*   **`WORKER_COUNT`**: Parallel threads for I/O [INP.py:31]().
*   **`DECOMPILE_CACHE_CLEAR`**: Frequency of memory reclamation [INP.py:57-58]().
*   **`LARGE_CALLGRAPH_BFS_HOPS`**: Depth of call graph exploration for large binaries [INP.py:50]().

**Sources:** [INP.py:31](), [INP.py:49-58](), [src/decompile.rs:9-10](), [src/writers.rs:12-20]()

---

## Child Pages

*   [IDA Python API Dependencies](#9.1) — Detailed module breakdown and `idalib` bug workarounds.
*   [Error Handling and Logging](#9.2) — Deep dive into blacklist management and diagnostic logs.

---

# Page: IDA Python API Dependencies

# IDA Python API Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oldpython/INP.py](oldpython/INP.py)
- [src/func_discover.rs](src/func_discover.rs)
- [src/metadata.rs](src/metadata.rs)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for all IDA Python API modules used by `INP.py`. It catalogs each module's purpose, the specific API functions called, and their roles in the export process. This page focuses on the Python API layer; for information about output format specifications, see [6. Output Directory Structure](); for script architecture and execution flow, see [4.1 Main Execution Flow and Plugin Architecture]().

**Sources:** [oldpython/INP.py:1-334]()

---

## Dependency Overview

`INP.py` depends exclusively on IDA Pro's built-in Python API modules. No external Python packages (e.g., via `pip`) are required. The script imports standard IDA Python modules plus one conditionally-imported module for decompilation:

| Module | Import Type | Purpose | Criticality |
|--------|-------------|---------|-------------|
| `ida_hexrays` | Standard | Function decompilation | Optional (gracefully degrades) |
| `ida_funcs` | Standard | Function boundary and metadata queries | Required |
| `ida_nalt` | Standard | Database metadata, paths, string types | Required |
| `ida_xref` | Standard | Cross-reference analysis (callers/callees) | Required |
| `ida_segment` | Standard | Memory segment enumeration | Required |
| `ida_bytes` | Standard | Raw byte reading and flag checks | Required |
| `ida_entry` | Standard | Export table queries | Required |
| `idautils` | Standard | High-level iteration utilities | Required |
| `ida_lines` | Standard | C pseudocode line formatting | Required |
| `ida_auto` | Standard | Analysis status checks | Required |
| `ida_kernwin` | Standard | GUI interaction and timers | Required |
| `ida_loader` | Dynamic | Fallback path resolution | Conditional |

**Sources:** [oldpython/INP.py:7-24]()

---

## Module Dependency Graph

```mermaid
graph TB
    subgraph "INP.py Script Functions"
        main["_ExportPipeline"]
        export_decompiled["_FuncExportJob"]
        export_strings["export_strings()"]
        export_imports["export_imports()"]
        export_exports["export_exports()"]
        export_memory["export_memory()"]
        get_callers["get_callers()"]
        get_callees["get_callees()"]
        get_idb_dir["get_idb_directory()"]
    end
    
    subgraph "IDA Python API Modules"
        ida_hexrays["ida_hexrays"]
        ida_funcs["ida_funcs"]
        ida_nalt["ida_nalt"]
        ida_xref["ida_xref"]
        ida_segment["ida_segment"]
        ida_bytes["ida_bytes"]
        ida_entry["ida_entry"]
        idautils["idautils"]
        ida_kernwin["ida_kernwin"]
        ida_loader["ida_loader"]
    end
    
    main --> ida_kernwin
    main --> get_idb_dir
    
    export_decompiled --> ida_hexrays
    export_decompiled --> idautils
    export_decompiled --> get_callers
    export_decompiled --> get_callees
    
    get_callers --> idautils
    get_callers --> ida_bytes
    get_callers --> ida_funcs
    
    get_callees --> ida_funcs
    get_callees --> idautils
    get_callees --> ida_xref
    get_callees --> ida_bytes
    
    export_strings --> idautils
    export_strings --> ida_nalt
    
    export_imports --> ida_nalt
    
    export_exports --> ida_entry
    
    export_memory --> ida_segment
    export_memory --> ida_bytes
    
    get_idb_dir --> ida_nalt
    get_idb_dir -.-> ida_loader
    
    style ida_hexrays stroke-dasharray: 5 5
```

**Diagram: Module-to-Function Dependency Mapping**

This diagram shows which `INP.py` functions depend on which IDA Python modules. The dashed border around `ida_hexrays` indicates its optional nature—the script continues execution if this module is unavailable.

**Sources:** [oldpython/INP.py:7-24](), [oldpython/INP.py:200-225](), [oldpython/INP.py:700-750]()

---

## Core API Modules

### ida_hexrays - Decompiler Interface

**Purpose:** Provides access to the Hex-Rays decompiler plugin for converting assembly to C pseudocode.

**Criticality:** Optional. If unavailable, the script falls back to disassembly.

**API Functions Used:**

| Function | Usage Location | Purpose |
|----------|----------------|---------|
| `decompile(func_ea, flags)` | [oldpython/INP.py:785]() | Decompile function at address |
| `DECOMP_NO_WAIT` | [oldpython/INP.py:63]() | Constant: Disable waiting dialogs |
| `DECOMP_NO_CACHE` | [oldpython/INP.py:64]() | Constant: Bypass decompiler cache |

**Usage Pattern:**
The script defines `DECOMPILE_FLAGS_BASE` using `DECOMP_NO_WAIT` to prevent the UI from locking up during batch processing [oldpython/INP.py:65](). It attempts to decompile each function, catching exceptions if Hex-Rays fails [oldpython/INP.py:785-795]().

**Sources:** [oldpython/INP.py:63-66](), [oldpython/INP.py:785-795]()

---

### ida_funcs - Function Metadata

**Purpose:** Queries function boundaries and retrieves function objects.

**API Functions Used:**

| Function | Usage Location | Purpose |
|----------|----------------|---------|
| `get_func(ea)` | [oldpython/INP.py:205](), [oldpython/INP.py:214]() | Get function object containing address `ea` |

**Usage Context:**
In `get_callers()` and `get_callees()`, `ida_funcs.get_func()` is used to resolve raw addresses to function start addresses, ensuring cross-references are mapped to their containing functions [oldpython/INP.py:205-207](), [oldpython/INP.py:222-224]().

**Sources:** [oldpython/INP.py:205](), [oldpython/INP.py:214](), [oldpython/INP.py:222]()

---

### ida_nalt - Database Metadata and Strings

**Purpose:** Accesses database paths, import tables, and string types.

**API Functions Used:**

| Function | Usage Location | Purpose |
|----------|----------------|---------|
| `get_input_file_path()` | [oldpython/INP.py:76]() | Retrieve original binary file path |
| `get_import_module_qty()` | [oldpython/INP.py:464]() | Get count of imported modules |
| `enum_import_names(i, callback)` | [oldpython/INP.py:477]() | Enumerate imports from module `i` |

**Sources:** [oldpython/INP.py:76](), [oldpython/INP.py:464](), [oldpython/INP.py:477]()

---

### ida_bytes - Raw Memory and Flag Analysis

**Purpose:** Reads raw bytes and checks address properties (is_code, is_strlit).

**API Functions Used:**

| Function | Usage Location | Purpose |
|----------|----------------|---------|
| `is_code(flags)` | [oldpython/INP.py:204](), [oldpython/INP.py:219]() | Verify address contains executable code |
| `get_full_flags(ea)` | [oldpython/INP.py:204](), [oldpython/INP.py:219]() | Retrieve internal IDA flags for an address |
| `get_byte(ea)` | [oldpython/INP.py:616]() | Read a single byte from the database |

**Sources:** [oldpython/INP.py:204](), [oldpython/INP.py:219](), [oldpython/INP.py:616]()

---

### idautils - Iteration Utilities

**Purpose:** Provides iterators for functions, strings, and cross-references.

**API Functions Used:**

| Function | Usage Location | Purpose |
|----------|----------------|---------|
| `XrefsTo(ea, flags)` | [oldpython/INP.py:203]() | Iterate incoming references |
| `XrefsFrom(ea, flags)` | [oldpython/INP.py:220]() | Iterate outgoing references |
| `Heads(start, end)` | [oldpython/INP.py:218]() | Iterate instruction starts in a range |
| `Strings()` | [oldpython/INP.py:421]() | Iterate all strings in the IDB |

**Sources:** [oldpython/INP.py:203](), [oldpython/INP.py:218](), [oldpython/INP.py:220](), [oldpython/INP.py:421]()

---

## Rust idalib Bindings and Known Bugs

The Rust implementation (`inp`) uses `idalib` to interface with the IDA SDK. While it mirrors the Python logic, it encounters specific limitations in the `idalib` 0.9 bindings.

### The Entry Iterator Infinite Loop
A critical bug exists in `idalib` 0.9's `idb.entries()` implementation. The underlying iterator fails to advance the index correctly on successful retrieval, resulting in an infinite loop.

**Workaround in `src/metadata.rs`:**
Instead of using `idb.entries()`, the Rust implementation walks `idb.names()` and filters for public symbols to identify exports [src/metadata.rs:42-59]().

### Import Enumeration Strategy
`idalib` does not expose `enum_import_names`. The Rust binary classifies imports by scanning for named addresses within segments labeled `extern`, `.got`, `__got`, or `.idata` [src/metadata.rs:75-85]().

### Pathological Function Guard
During function discovery, the Rust implementation implements an instruction count guard (`insn_count_exceeds`) using `idb.next_head_with()`. This prevents discovery from hanging on extremely large or malformed functions by capping the scan at `MAX_FUNC_INSN_COUNT` [src/func_discover.rs:98-114]().

```mermaid
graph TD
    subgraph "Rust Entity Space"
        Discovery["src/func_discover.rs"]
        Metadata["src/metadata.rs"]
        Decompile["src/decompile.rs"]
    end

    subgraph "idalib / SDK Entity Space"
        idb_funcs["idb.functions()"]
        idb_names["idb.names()"]
        idb_heads["idb.next_head_with()"]
        hexrays["idalib::hexrays"]
    end

    Discovery -- "enumerate" --> idb_funcs
    Discovery -- "guard scan" --> idb_heads
    Metadata -- "workaround entries" --> idb_names
    Decompile -- "pseudocode" --> hexrays
```

**Diagram: Rust Binary to idalib Mapping**

**Sources:** [src/func_discover.rs:51-96](), [src/func_discover.rs:98-114](), [src/metadata.rs:42-62](), [src/metadata.rs:68-98]()

---

# Page: Error Handling and Logging

# Error Handling and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oldpython/INP.py](oldpython/INP.py)
- [src/decompile.rs](src/decompile.rs)
- [src/writers.rs](src/writers.rs)

</details>



## Purpose and Scope

This document describes the error handling strategies and logging mechanisms implemented in both the Python plugin (`INP.py`) and the Rust binary (`inp`). It covers how the system handles decompiler failures, manages crash-prone functions via blacklists, implements disassembly fallbacks, and tracks export statistics.

For details on the core execution pipelines, see [Main Execution Flow and Plugin Architecture](4.1) and [Main Pipeline and Configuration](5.1).

## Error Handling Philosophy

Both implementations follow a **fail-safe, continue-on-error** strategy. Binary analysis frequently encounters edge cases—such as obfuscated code, corrupted functions, or decompiler timeouts—that should not halt the entire export process.

| Implementation | Primary Strategy | Error Visibility |
| :--- | :--- | :--- |
| **Python (INP.py)** | Timer-driven batching with `try-except` isolation. | `decompile_failed.txt`, `decompile_skipped.txt`. |
| **Rust (inp)** | Threaded producer-consumer with `Result` propagation. | `disassembly_fallback.txt`, `DecompStats` console output. |

Sources: [oldpython/INP.py:31-67](), [src/decompile.rs:1-13]()

## Graceful Degradation and Fallbacks

### Hex-Rays Availability
If the Hex-Rays decompiler is missing or unlicensed, both versions degrade gracefully to disassembly-only mode rather than crashing.
- **Python**: Checks `ida_hexrays` import and sets `has_hexrays` flag [oldpython/INP.py:7-10]().
- **Rust**: Checks `idb.decompiler_available()` and sets `decompiler_ok` [src/decompile.rs:79-80]().

### Disassembly Fallback System
When a function cannot be decompiled, the system generates a disassembly view to ensure the AI still has context for that address.

```mermaid
flowchart TD
    Start["Decompile Function"]
    CheckSize{"Too Large/Complex?"}
    TryDec["Invoke Hex-Rays"]
    DecSuccess{"Success?"}
    
    Fallback["Disassembly Fallback"]
    WriteC["Write .c (Decompiled)"]
    WriteAsm["Write .asm (Disassembly)"]
    LogFail["Log to decompile_failed.txt / disassembly_fallback.txt"]

    Start --> CheckSize
    CheckSize -- "Yes (Size > Threshold)" --> Fallback
    CheckSize -- "No" --> TryDec
    TryDec -- "Yes" --> WriteC
    TryDec -- "No / Timeout" --> Fallback
    Fallback --> WriteAsm
    Fallback --> LogFail
```
**Diagram: Decompilation Fallback Logic**

Sources: [oldpython/INP.py:35-37](), [src/decompile.rs:133-180]()

## Crash Prevention and Blacklisting

To prevent IDA from hanging or crashing on "pathological" functions, the system employs several guards:

### 1. Static Thresholds
Functions exceeding specific limits are automatically diverted to disassembly:
- **Max Bytes**: `MAX_FUNC_SIZE_FOR_DECOMPILE` (Default: 16KB) [oldpython/INP.py:35](), [src/config.rs:18]().
- **Max Instructions**: `MAX_FUNC_INSN_COUNT` (Default: 3000) [oldpython/INP.py:36](), [src/func_discover.rs:114]().

### 2. Timeouts and Blacklists (Python Only)
The Python implementation tracks decompilation time per function. If a function exceeds `DECOMPILE_TIME_LIMIT` (15s), it is added to a persistent `.decompile_blacklist` file in the IDB directory [oldpython/INP.py:37](). Subsequent runs will skip these functions to ensure stability.

Sources: [oldpython/INP.py:34-37](), [src/decompile.rs:145-150]()

## Logging and Statistics

### Export Statistics (`DecompStats`)
The Rust implementation uses a `DecompStats` struct to track the health of the export process in real-time.

| Field | Description |
| :--- | :--- |
| `exported` | Successfully decompiled functions. |
| `fallback` | Functions that fell back to disassembly (size/failure). |
| `skipped` | Library or thunk functions skipped by configuration. |
| `failed` | Functions where both decompilation and disassembly failed. |

Sources: [src/decompile.rs:51-57](), [src/decompile.rs:106-120]()

### Log Artifacts
The following files are generated in the export directory to provide audit trails for errors:

| File | Implementation | Content |
| :--- | :--- | :--- |
| `decompile_failed.txt` | Python | List of addresses and specific Hex-Rays error strings. |
| `decompile_skipped.txt` | Python | List of functions skipped due to blacklist or size. |
| `disassembly_fallback.txt` | Rust | List of functions that used disassembly and why (e.g., "timeout"). |

Sources: [oldpython/INP.py:111-116](), [src/writers.rs:68-75](), [src/writers.rs:137-145]()

## Implementation Detail: Threaded Error Handling (Rust)

In the Rust `inp` binary, error handling is split between the **Main Thread** (IDA API calls) and the **Writer Thread** (Disk I/O).

```mermaid
sequenceDiagram
    participant M as Main Thread (IDA)
    participant C as Channel (mpsc)
    participant W as Writer Thread (Disk)

    M->>M: decompile_one(func)
    alt Success
        M->>C: DecResult { body: "code..." }
    else Failure
        M->>M: disassembly_fallback()
        M->>C: DecResult { body: "asm...", fallback_reason: "..." }
    end
    
    C->>W: Receive DecResult
    W->>W: write_func_header()
    alt IO Error
        W->>W: eprintln!("[inp] IO error")
        W->>W: stats.failed += 1
    else IO Success
        W->>W: stats.exported += 1
    end
```
**Diagram: Threaded Error Propagation (Rust `src/decompile.rs` and `src/writers.rs`)**

Sources: [src/decompile.rs:64-130](), [src/writers.rs:104-155]()

## Troubleshooting Tips

1. **Decompiler Unavailable**: Ensure Hex-Rays is active. In Rust, check if `idalib` can find the decompiler plugin in your `IDADIR`.
2. **Missing Functions**: Check `decompile_skipped.txt` (Python) or the console summary (Rust). The function might have exceeded `MAX_FUNC_SIZE_FOR_DECOMPILE`.
3. **Persistent Crashes**: If a specific function crashes IDA, add its address to `.decompile_blacklist` (Python) or increase the threshold for `needs_disasm_fallback` (Rust).
4. **I/O Errors**: Ensure the export directory is writable. The system attempts to pick a writable base dir, falling back to the current working directory if the IDB path is read-only (e.g., on a network drive) [oldpython/INP.py:112-118](), [src/paths.rs:25-40]().

Sources: [oldpython/INP.py:121-145](), [src/paths.rs:1-50]()

---

# Page: Development and Contributing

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

# Page: Repository Structure and Code Organization

# Repository Structure and Code Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.toml](Cargo.toml)

</details>



This page provides a technical overview of the **IDA NO MCP** repository layout. The project is organized to support two distinct implementation paths: a high-performance Rust binary (`inp`) and a portable Python plugin (`INP.py`). The structure reflects a design philosophy that prioritizes speed, low memory overhead, and AI-native output formats.

## 1. Top-Level Directory Layout

The repository is divided into the modern Rust implementation, the legacy/portable Python implementation, and the automation infrastructure required for multi-platform builds.

| Path | Description |
| :--- | :--- |
| `src/` | The core Rust source code for the `inp` binary. |
| `oldpython/` | Contains the `INP.py` standalone IDA Pro plugin. |
| `.github/workflows/` | CI/CD pipelines for building and releasing binaries for Windows, Linux, and macOS. |
| `Cargo.toml` | Project manifest defining dependencies like `idalib`, `clap`, and `rayon`. |
| `build.rs` | Custom build script for handling IDA SDK linkage. |
| `.gitignore` | Patterns to exclude heavy binary artifacts and generated AI exports. |

**Sources:**
- [.gitignore:1-29]()
- [Cargo.toml:1-23]()

---

## 2. Rust Implementation (`src/`)

The Rust implementation is the primary focus for performance-critical tasks. It utilizes `idalib` to interface with the IDA Pro kernel and `rayon` for parallelizing decompilation tasks.

### 2.1. Code Entity Space Mapping
The following diagram illustrates how high-level system components map to specific Rust modules and functions.

**System Architecture to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CLI Orchestration"]
        B["Function Discovery"]
        C["Decompilation Engine"]
        D["Symbol/Metadata Export"]
        E["Memory Dump"]
    end

    subgraph "Code Entity Space"
        A --> A1["src/main.rs"]
        A --> A2["src/config.rs"]
        B --> B1["src/func_discover.rs: discover_all()"]
        C --> C1["src/decompile.rs: run_decompile_pass()"]
        C --> C2["src/writers.rs: Writer trait"]
        D --> D1["src/metadata.rs: run_all()"]
        E --> E1["src/hexdump.rs: export_memory()"]
    end
```

### 2.2. Module Responsibilities
- **`src/main.rs`**: The entry point that orchestrates the execution pipeline (Discovery → Metadata → Decompile → Callgraph → Hexdump → AGENTS.md).
- **`src/config.rs`**: Defines the `Config` struct using `clap` for command-line argument parsing.
- **`src/decompile.rs`**: Implements the parallel decompilation logic and disassembly fallback.
- **`src/writers.rs`**: Manages the I/O strategies for `Legacy` (per-function files) and `Consolidated` (single file) export modes.
- **`src/metadata.rs`**: Extracts strings, imports, and exports from the IDB.

**Sources:**
- [Cargo.toml:11-15]() (Dependencies used across modules)

---

## 3. Python Plugin (`oldpython/`)

The `oldpython/` directory contains `INP.py`, a single-file plugin that provides a GUI-integrated experience within IDA Pro. While it lacks the raw speed of the Rust binary, it offers high portability and ease of installation for users who do not wish to manage external binaries.

- **Architecture**: It uses a non-blocking, timer-driven pipeline to prevent IDA's UI from freezing during long exports.
- **Entry Points**: Implements `ida_idaapi.plugin_t` for standard IDA plugin loading.

---

## 4. Build System and Dependency Management

The project uses `Cargo` for dependency management and a custom `build.rs` to ensure the IDA SDK is correctly linked.

### 4.1. Cargo Configuration
The `Cargo.toml` file defines specific optimization profiles to ensure the exporter remains fast even on massive binaries.

| Feature | Implementation | Purpose |
| :--- | :--- | :--- |
| **Optimization** | `opt-level = 3` | Maximizes execution speed for decompilation loops. [[Cargo.toml:21-21]()] |
| **Link Time Opt** | `lto = "thin"` | Reduces binary size and improves cross-crate performance. [[Cargo.toml:22-22]()] |
| **Parallelism** | `rayon` | Used for multi-threaded decompilation. [[Cargo.toml:15-15]()] |
| **IDA Interface** | `idalib` | Rust bindings for the IDA Pro SDK. [[Cargo.toml:12-12]()] |

### 4.2. Build Script (`build.rs`)
The `build.rs` script utilizes `idalib-build` to locate the IDA installation directory and link against the necessary system libraries (e.g., `libida.so`, `ida.lib`).

**Sources:**
- [Cargo.toml:1-23]()

---

## 5. Artifact and Data Flow

The `.gitignore` file defines the boundaries of the repository, ensuring that temporary IDA artifacts and the resulting large AI exports do not enter version control.

**Data Flow and Exclusion Boundaries**
```mermaid
graph LR
    subgraph "Input Artifacts (Ignored)"
        IDB["*.idb / *.i64"]
        TIL["*.til"]
    end

    subgraph "Process (inp / INP.py)"
        CORE["Analysis Engine"]
    end

    subgraph "Output Artifacts (Ignored)"
        DIR["*_export_for_ai/"]
        ASM["*.asm"]
    end

    IDB --> CORE
    TIL --> CORE
    CORE --> DIR
    CORE --> ASM
```

### 5.1. Git Exclusion Patterns
- **IDA Artifacts**: Patterns like `*.i64`, `*.idb`, and `*.nam` are ignored as they are often gigabytes in size. [[.gitignore:13-22]()]
- **Export Directories**: The pattern `*_export_for_ai/` ensures that the generated source code and metadata files for AI consumption remain local to the user's machine. [[.gitignore:23-24]()]
- **Build Artifacts**: Standard Rust `/target/` and `Cargo.lock` (though the latter is sometimes kept for binary stability). [[.gitignore:5-7]()]

**Sources:**
- [.gitignore:5-24]()

---

# Page: Local idalib Development Setup

# Local idalib Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml.dev.example](Cargo.toml.dev.example)
- [build.rs](build.rs)

</details>



This page provides a guide for developers who need to modify `idalib` itself or test changes within the `IDA-NO-MCP` Rust binary (`inp`) using a local version of the SDK bindings. While the standard build process uses `crates.io` dependencies, local development requires redirecting the build system to a local workspace.

## Overview of Development Workflow

The `IDA-NO-MCP` Rust implementation relies on `idalib` for its core IDA Pro interactions. During standard usage, `Cargo.toml` fetches `idalib` from the Rust package registry [Cargo.toml:3-4](). However, when debugging low-level issues—such as the entry iterator infinite loop or SDK linkage errors—developers must switch to path-based dependencies.

The development environment is governed by two primary mechanisms:
1.  **Dependency Overrides**: Using a template to point Cargo to local source code.
2.  **Linkage Configuration**: Using `build.rs` and `idalib-build` to locate the IDA SDK and shared libraries via the `IDADIR` environment variable.

## Local Dependency Configuration

To switch from the registry version of `idalib` to a local version, the repository provides a template file: `Cargo.toml.dev.example`.

### The `Cargo.toml.dev.example` Pattern
The `Cargo.toml.dev.example` file contains specific `[dependencies]` and `[build-dependencies]` blocks that use the `path` attribute instead of version strings [Cargo.toml.dev.example:10-17]().

| Dependency | Purpose | Local Path Reference |
| :--- | :--- | :--- |
| `idalib` | Core bindings to IDA Pro API | `idalib/idalib` [Cargo.toml.dev.example:11]() |
| `idalib-build` | Build-time linkage helper | `idalib/idalib-build` [Cargo.toml.dev.example:17]() |

### Setup Steps
1.  Locate your local checkout of the `idalib` workspace.
2.  Open `Cargo.toml` in the `IDA-NO-MCP` root.
3.  Replace the `idalib = "0.9"` line with the path to your local `idalib` crate [Cargo.toml.dev.example:11]().
4.  Replace the `idalib-build` dependency in the `[build-dependencies]` section with the path to your local `idalib-build` crate [Cargo.toml.dev.example:17]().

**Sources:**
- [Cargo.toml.dev.example:1-17]()

## SDK Detection and Linkage

The linkage between the Rust binary and the IDA shared libraries (`libida.so`, `libida.dylib`, or `ida.lib`) is handled by `build.rs` during the compilation phase.

### Linkage Execution Flow
The `build.rs` script delegates the complexity of finding IDA installations to `idalib_build::configure_linkage()` [build.rs:4-4]().

**Linkage Logic Diagram**
"Linkage Resolution Process"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Developer sets Environment"]
        B["Cargo Build Trigger"]
        C["IDA Installation Directory"]
    end

    subgraph "Code Entity Space"
        A --> ENV["IDADIR Variable"]
        B --> BRS["build.rs:main()"]
        ENV --> CL["idalib_build::configure_linkage()"]
        BRS --> CL
        CL --> LINK["rustc-link-lib=ida"]
    end

    style ENV stroke-dasharray: 5 5
    style CL stroke-width: 2px
```

### Key Components
*   **`IDADIR` Environment Variable**: This must point to the directory containing the `ida` or `idat` executables [build.rs:2-2](). `idalib-build` uses this path to locate the necessary library files for the linker.
*   **`idalib-build`**: A specialized build-dependency that abstracts platform-specific library naming and search paths [Cargo.toml.dev.example:17]().

**Sources:**
- [build.rs:1-6]()
- [Cargo.toml.dev.example:16-17]()

## Workspace Structure and Data Flow

When developing locally, the interaction between the `inp` binary and the `idalib` workspace follows a structured path. The `idalib` project is typically organized as a workspace containing the high-level wrapper and the low-level build utility.

**Local Development Data Flow**
"Local Workspace Interaction"
```mermaid
graph LR
    subgraph "IDA-NO-MCP Project"
        MAIN["src/main.rs"]
        CONFIG["Cargo.toml (Modified)"]
        BUILD["build.rs"]
    end

    subgraph "Local idalib Workspace"
        LIB["idalib/src/lib.rs"]
        BUILD_HELPER["idalib-build/src/lib.rs"]
    end

    subgraph "External System"
        IDA_SDK["IDA SDK / libida"]
    end

    CONFIG -- "path dependency" --> LIB
    BUILD -- "calls" --> BUILD_HELPER
    BUILD_HELPER -- "locates via IDADIR" --> IDA_SDK
    MAIN -- "uses symbols" --> LIB
```

### Implementation Details
*   **Dependency Resolution**: Cargo resolves the `idalib` crate by looking at the absolute path provided in the modified `Cargo.toml` [Cargo.toml.dev.example:11]().
*   **Feature Parity**: Ensure that local dependencies like `clap`, `anyhow`, and `rayon` match the versions expected by the local `idalib` version to avoid duplicate crate versions in the dependency graph [Cargo.toml.dev.example:12-14]().

**Sources:**
- [Cargo.toml.dev.example:8-14]()
- [build.rs:3-6]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oldpython/INP.py](oldpython/INP.py)
- [src/agents_md.rs](src/agents_md.rs)
- [src/callgraph.rs](src/callgraph.rs)
- [src/config.rs](src/config.rs)
- [src/decompile.rs](src/decompile.rs)
- [src/func_discover.rs](src/func_discover.rs)
- [src/metadata.rs](src/metadata.rs)
- [src/paths.rs](src/paths.rs)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used in the **IDA NO MCP** project. It serves as a reference for onboarding engineers to understand the internal logic, architecture, and specific heuristics used to optimize IDA Pro exports for AI consumption.

---

## Core System Terms

### Consolidated Mode
A high-performance export strategy designed for large binaries (typically >20,000 functions). Instead of creating thousands of individual files, it streams all decompiled code into a single `decompiled.c` file using an append-only strategy to maintain $O(1)$ memory usage. It also employs BFS-sampled call graphs and string length filtering to reduce the token footprint for AI models.
*   **Implementation**: `src/writers.rs` [src/writers.rs:60-95](), `oldpython/INP.py` [oldpython/INP.py:160-176]()
*   **Key Files**: `decompiled.c`, `function_list.txt`, `callgraph.txt`.

### Legacy Mode
 The traditional export strategy where every successfully decompiled function is saved to its own `.c` file in a `decompile/` subdirectory. This mode is recommended for smaller binaries where the overhead of many small files does not impact AI indexing performance or system stability.
*   **Implementation**: `src/writers.rs` [src/writers.rs:36-58](), `oldpython/INP.py` [oldpython/INP.py:41-41]()
*   **Key Files**: `decompile/*.c`, `disassembly/*.asm`, `function_index.txt`.

### Disassembly Fallback
A mechanism to ensure analysis continues even when the Hex-Rays decompiler fails or is intentionally skipped (e.g., for functions exceeding size limits). The system generates a text-based representation of the function's instructions.
*   **Implementation (Python)**: `oldpython/INP.py` [oldpython/INP.py:185-185]()
*   **Implementation (Rust)**: `src/decompile.rs` [src/decompile.rs:189-210]()

### AGENTS.md
A markdown-based "navigation guide" generated at the root of every export directory. It contains metadata about the export (mode, function count) and instructions for AI agents (like Cursor or Claude Code) on how to navigate the exported artifacts.
*   **Implementation**: `src/agents_md.rs` [src/agents_md.rs:15-51](), `oldpython/INP.py` [oldpython/INP.py:189-189]()

---

## Technical Concepts & Heuristics

### LARGE_BINARY_FUNC_THRESHOLD
A heuristic constant (default: 20,000) used by the `auto` mode to decide between `Legacy` and `Consolidated` layouts. When the function count in the IDB exceeds this value, the system switches to `Consolidated` to prevent memory exhaustion and file system lag.
*   **Source**: `src/config.rs` [src/config.rs:56-56](), `oldpython/INP.py` [oldpython/INP.py:49-49]()

### BFS Call Graph Sampling
On large binaries, generating a full caller/callee cross-reference table is computationally expensive. In `Consolidated` mode, the system performs a Breadth-First Search (BFS) starting from entry points and exports, limited by `LARGE_CALLGRAPH_BFS_HOPS` (default: 3) and `LARGE_CALLGRAPH_MAX_NODES` (default: 5,000).
*   **Implementation**: `src/callgraph.rs` [src/callgraph.rs:51-120](), `oldpython/INP.py` [oldpython/INP.py:50-51]()

### Decompile Size Guard
A safety check that prevents Hex-Rays from attempting to decompile functions that are likely to cause a crash or extreme slowdown. This is controlled by `MAX_FUNC_SIZE_FOR_DECOMPILE` (bytes) and `MAX_FUNC_INSN_COUNT` (instruction count).
*   **Source**: `src/config.rs` [src/config.rs:58-63](), `oldpython/INP.py` [oldpython/INP.py:35-36]()

### Writable Base Dir Fallback
A robustness feature that prevents crashes when the original binary resides on an unmounted or read-only drive (e.g., a disconnected USB or network share). The system probes the input directory for writability and falls back to the Current Working Directory (CWD) if necessary.
*   **Implementation**: `src/paths.rs` [src/paths.rs:37-44](), `oldpython/INP.py` [oldpython/INP.py:112-119]()

---

## Data Flow Diagrams

### Natural Language to Code: Export Pipeline Logic
This diagram maps high-level user intents to the specific code entities responsible for the decision-making and execution flow.

```mermaid
graph TD
    UserIntent["User starts export (CLI or GUI)"] --> Config["Cli Struct / EXPORT_MODES"]
    Config --> ModeResolve["ExportMode::resolve() / _resolve_export_mode()"]
    
    subgraph "Logic Space"
        ModeResolve -- "count > THRESHOLD" --> Cons["Consolidated Mode"]
        ModeResolve -- "count <= THRESHOLD" --> Leg["Legacy Mode"]
    end
    
    Cons --> Writer["writers::Writer::run() / _ExportPipeline"]
    Leg --> Writer
    
    Writer --> Discovery["func_discover::discover_all() / idautils.Functions()"]
    Discovery --> DecompileLoop["run_decompile_pass() / _FuncExportJob"]
    
    DecompileLoop --> HexRays["idb.decompile() / ida_hexrays.decompile()"]
    DecompileLoop -- "Fail/Too Big" --> Fallback["disassembly_fallback()"]
```
**Sources**: [src/config.rs:11-42](), [oldpython/INP.py:169-179](), [src/decompile.rs:64-130](), [src/func_discover.rs:51-96]()

### Code Entity to Data Artifacts
This diagram shows how specific Rust modules/Python functions map to the physical files generated in the `export-for-ai/` directory.

```mermaid
graph LR
    subgraph "Code Entities"
        MD["src/metadata.rs / run_all()"]
        CG["src/callgraph.rs / export_callgraph()"]
        DW["src/writers.rs / Writer"]
        AG["src/agents_md.rs / write_agents_md()"]
    end

    subgraph "Output Files"
        MD --> F1["strings.txt"]
        MD --> F2["imports.txt"]
        MD --> F3["exports.txt"]
        CG --> F4["callgraph.txt"]
        DW --> F5["decompiled.c (Consolidated)"]
        DW --> F6["decompile/*.c (Legacy)"]
        AG --> F7["AGENTS.md"]
    end
```
**Sources**: [src/metadata.rs:101-115](), [src/callgraph.rs:51-54](), [src/writers.rs:60-70](), [src/agents_md.rs:15-16]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| `idb` | The active IDA Database instance provided by `idalib` (Rust) or `ida_idaapi` (Python). | [src/main.rs:35](), [oldpython/INP.py:21]() |
| `ea` | Effective Address. A standard IDA term for a memory address in the binary. | [src/callgraph.rs:25](), [oldpython/INP.py:200]() |
| `FUNC_LIB` | A flag indicating a function is identified as a library function (e.g., via FLIRT). These are skipped. | [src/func_discover.rs:72-74](), [oldpython/INP.py:322]() |
| `DECOMP_NO_WAIT` | A flag passed to the Hex-Rays decompiler to prevent UI blocking/deadlocks, especially on macOS. | [oldpython/INP.py:61-65]() |
| `BufWriter` | A buffered writer used in the Rust implementation to ensure efficient streaming to disk without memory spikes. | [src/writers.rs:64](), [src/metadata.rs:19]() |
| `mpsc` | Multi-producer, single-consumer channel used in Rust to decouple decompilation (main thread) from disk I/O (writer thread). | [src/decompile.rs:70-74]() |
| `idalib` | The Rust bindings for the IDA SDK used by the standalone binary. | [README.md:65-75]() |
| `skip-analysis` | A flag to open the IDB without running IDA's auto-analysis, crucial for huge binaries that would otherwise hang. | [src/config.rs:103-104](), [README.md:110-111]() |

**Sources**: [src/main.rs](), [oldpython/INP.py](), [src/config.rs](), [src/decompile.rs](), [src/func_discover.rs](), [src/writers.rs](), [src/metadata.rs](), [README.md]()