<!-- source: DeepWiki mcp.deepwiki.com · repo P4nda0s/IDA-NO-MCP · page 3 Getting Started · fetched 2026-11-16 -->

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

