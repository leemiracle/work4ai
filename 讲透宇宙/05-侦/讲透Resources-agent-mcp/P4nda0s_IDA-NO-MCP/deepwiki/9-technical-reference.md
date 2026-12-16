<!-- source: DeepWiki mcp.deepwiki.com · repo P4nda0s/IDA-NO-MCP · page 9 Technical Reference · fetched 2026-11-16 -->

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

