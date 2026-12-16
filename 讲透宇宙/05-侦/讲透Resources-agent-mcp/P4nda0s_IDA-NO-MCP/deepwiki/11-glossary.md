<!-- source: DeepWiki mcp.deepwiki.com · repo P4nda0s/IDA-NO-MCP · page 11 Glossary · fetched 2026-11-16 -->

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