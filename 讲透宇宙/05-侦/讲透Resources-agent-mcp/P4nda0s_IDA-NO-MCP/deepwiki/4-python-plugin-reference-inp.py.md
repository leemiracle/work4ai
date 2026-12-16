<!-- source: DeepWiki mcp.deepwiki.com · repo P4nda0s/IDA-NO-MCP · page 4 Python Plugin Reference (INP.py) · fetched 2026-11-16 -->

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

