<!-- source: DeepWiki mcp.deepwiki.com · repo P4nda0s/IDA-NO-MCP · page 1 Overview · fetched 2026-11-16 -->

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

