<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/ida-pro-mcp · page 4 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive high-level reference for all API functions exposed by the `ida-pro-mcp` server. Each function is registered via the `@tool` decorator and accessible through the Model Context Protocol (MCP). The API is organized into functional modules, each implementing a cohesive set of operations.

For architectural details about how these APIs are implemented, see [Core Components](#3). For guidance on adding new functions, see [Adding New Functionality](#5.4).

---

## API Module Organization

The following diagram maps the logical API categories to their actual implementation modules and key function names. The system exposes a large set of tools and resource endpoints [src/ida_pro_mcp/ida_mcp/api_resources.py:36-36]().

### API Functional Areas

```mermaid
graph TB
    subgraph Infrastructure["Infrastructure (rpc.py, sync.py, utils.py)"]
        tool["@tool decorator<br/>rpc.py:82-98"]
        idasync["@idasync decorator<br/>sync.py:121-145"]
        unsafe["@unsafe decorator<br/>rpc.py:148-159"]
        types["TypedDict definitions<br/>utils.py:49-220"]
    end
    
    subgraph CoreAPI["api_core.py"]
        idb_meta["idb_meta()"]
        lookup_funcs["lookup_funcs()"]
        list_funcs["list_funcs()"]
        list_globals["list_globals()"]
        imports["_collect_imports()"]
        strings["_get_strings_cache()"]
    end
    
    subgraph AnalysisAPI["api_analysis.py & api_survey.py"]
        decompile["decompile_function_safe()"]
        disasm["get_assembly_lines()"]
        xrefs_to["get_all_xrefs()"]
        callees["get_callees()"]
        survey["survey_binary()"]
        find_bytes["find_bytes()"]
    end
    
    subgraph MemoryAPI["api_memory.py"]
        get_bytes["get_bytes()"]
        patch["patch()"]
    end
    
    subgraph TypesAPI["api_types.py"]
        structs["structs()"]
        apply_types["apply_types()"]
    end
    
    subgraph ModifyAPI["api_modify.py"]
        set_comments["set_comments()"]
        patch_asm["patch_asm()"]
        rename["rename()"]
    end
    
    subgraph DebugAPI["api_debug.py (@unsafe)"]
        dbg_regs["dbg_regs()"]
        dbg_start["dbg_start()"]
    end
    
    subgraph PythonAPI["api_python.py (@unsafe)"]
        py_eval["py_eval()"]
    end
    
    subgraph SigMakerAPI["api_sigmaker.py"]
        sigmaker["sigmaker tools"]
    end
    
    subgraph ResourcesAPI["api_resources.py"]
        resource_handlers["URI patterns<br/>ida://idb/*<br/>ida://function/*"]
    end
    
    tool --> CoreAPI
    tool --> AnalysisAPI
    tool --> MemoryAPI
    tool --> TypesAPI
    tool --> ModifyAPI
    tool --> DebugAPI
    tool --> PythonAPI
    tool --> SigMakerAPI
    
    idasync --> CoreAPI
    idasync --> AnalysisAPI
    idasync --> MemoryAPI
    idasync --> TypesAPI
    idasync --> ModifyAPI
    
    unsafe --> DebugAPI
    unsafe --> PythonAPI
```

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:82-159](), [src/ida_pro_mcp/ida_mcp/sync.py:121-145](), [src/ida_pro_mcp/ida_mcp/utils.py:49-220](), [src/ida_pro_mcp/ida_mcp/api_resources.py:36-36](), [src/ida_pro_mcp/ida_mcp/__init__.py:23-41]()

---

## Detailed API Documentation

The API reference is divided into specialized child pages. Each page provides function signatures, parameter descriptions, and return type schemas.

### 4.1 [API Overview and Structure](#4.1)
Covers the foundational patterns used across all modules:
*   **Decorator System:** How `@tool`, `@idasync`, and `@unsafe` interact to provide thread-safe, discoverable RPC endpoints [src/ida_pro_mcp/ida_mcp/rpc.py:82-159]().
*   **Batch Processing:** Pattern for accepting multiple inputs (e.g., `RenameBatch`) to minimize RPC round-trips [src/ida_pro_mcp/ida_mcp/utils.py:137-158]().
*   **Type System:** Extensive use of `TypedDict` for strict API contracts, such as `MemoryRead`, `RenameBatch`, and `EntityQuery` [src/ida_pro_mcp/ida_mcp/utils.py:49-218]().
*   **Error Handling:** The `IDAError` hierarchy for reporting IDA-specific failures [src/ida_pro_mcp/ida_mcp/utils.py:31-31]().

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:82-159](), [src/ida_pro_mcp/ida_mcp/utils.py:31-218]()

### 4.2 [Core IDB Operations](#4.2)
Documented in `api_core.py`:
*   **Metadata:** `idb_meta` for binary information, architecture, and server health.
*   **Enumeration:** Generic entity queries via `list_entities` for functions, globals, imports, and strings [src/ida_pro_mcp/ida_mcp/utils.py:203-218]().
*   **Fast Access:** The `fast_str` caching subsystem for high-performance string lookups.

Sources: [src/ida_pro_mcp/ida_mcp/api_core.py:1-100](), [src/ida_pro_mcp/ida_mcp/utils.py:203-218]()

### 4.3 [Analysis and Disassembly](#4.3)
Documented in `api_analysis.py` and `api_survey.py`:
*   **Code Generation:** `decompile` (leveraging Hex-Rays) and `disasm` for assembly listings.
*   **Navigation:** Cross-references (`xrefs`), callers, and callees for control flow mapping.
*   **Binary Triage:** The `survey_binary` tool in `api_survey.py` for rapid initial analysis of unknown binaries.

Sources: [src/ida_pro_mcp/ida_mcp/api_analysis.py:1-150](), [src/ida_pro_mcp/ida_mcp/api_survey.py:1-100]()

### 4.4 [Memory and Modification](#4.4)
Covers database mutation and memory access:
*   **Memory:** `api_memory.py` for reading/writing raw bytes, integers, and strings via `MemoryRead` and `MemoryPatch` [src/ida_pro_mcp/ida_mcp/utils.py:50-62]().
*   **Modification:** `api_modify.py` for `rename` operations, `set_comments`, and `patch_asm` [src/ida_pro_mcp/ida_mcp/utils.py:82-112]().
*   **Stack:** `api_stack.py` for stack frame variable management via `StackRename` [src/ida_pro_mcp/ida_mcp/utils.py:129-135]().
*   **Composite:** `api_composite.py` for aggregated analysis tasks.

Sources: [src/ida_pro_mcp/ida_mcp/api_memory.py:1-100](), [src/ida_pro_mcp/ida_mcp/api_modify.py:1-100](), [src/ida_pro_mcp/ida_mcp/api_stack.py:1-100](), [src/ida_pro_mcp/ida_mcp/utils.py:50-135]()

### 4.5 [Debugging Operations](#4.5)
Documented in `api_debug.py`:
*   **Execution Control:** Tools for debugger control, breakpoints, and stepping.
*   **State Inspection:** Accessing registers, memory inspection, and call stacks.
*   **Safety:** These operations are marked `@unsafe` as they can modify the state of the debugged process [src/ida_pro_mcp/ida_mcp/rpc.py:148-159]().

Sources: [src/ida_pro_mcp/ida_mcp/api_debug.py:1-100](), [src/ida_pro_mcp/ida_mcp/rpc.py:148-159]()

### 4.6 [Python Execution and Resources](#4.6)
Covers advanced integration:
*   **Scripting:** `api_python.py` for arbitrary IDAPython code execution via `py_eval`.
*   **Resources:** `api_resources.py` implementing URI-based resource endpoints (e.g., `ida://idb/functions`) for direct context retrieval [src/ida_pro_mcp/ida_mcp/api_resources.py:36-36]().
*   **Types:** `api_types.py` for C-style type management, struct queries, and type inference.

Sources: [src/ida_pro_mcp/ida_mcp/api_python.py:1-100](), [src/ida_pro_mcp/ida_mcp/api_resources.py:1-100](), [src/ida_pro_mcp/ida_mcp/api_types.py:1-100]()

### 4.7 [Signature Generation (SigMaker)](#4.7)
Covers signature generation tools:
*   **Byte Signatures:** `api_sigmaker.py` and `_sigmaker.py` utilities for generating unique byte patterns from function disassembly.
*   **Uniqueness Search:** Finding collisions and ensuring signature distinctness across the database.

Sources: [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:1-100](), [src/ida_pro_mcp/ida_mcp/_sigmaker.py:1-100]()

---

## Bridge: Natural Language to Code Entities

The following diagrams associate common reverse engineering tasks (Natural Language Space) with the specific code entities (Code Entity Space) that perform them.

### Task: Binary Exploration

```mermaid
graph LR
    subgraph Tasks["Natural Language Space"]
        T1["'What is this file?'"]
        T2["'Where is the main logic?'"]
        T3["'Find all occurrences of admin'"]
    end

    subgraph Entities["Code Entity Space"]
        E1["idb_meta()<br/>api_core.py"]
        E2["survey_binary()<br/>api_survey.py"]
        E3["_get_strings_cache()<br/>api_core.py"]
    end

    T1 --> E1
    T2 --> E2
    T3 --> E3
```

Sources: [src/ida_pro_mcp/ida_mcp/api_core.py:1-100](), [src/ida_pro_mcp/ida_mcp/api_survey.py:1-100]()

### Task: Code Analysis & Modification

```mermaid
graph LR
    subgraph Tasks["Natural Language Space"]
        T4["'Show me the C code'"]
        T5["'Rename this to parse_config'"]
        T6["'Who calls this function?'"]
    end

    subgraph Entities["Code Entity Space"]
        E4["decompile_function_safe()<br/>api_analysis.py"]
        E5["RenameBatch<br/>utils.py"]
        E6["get_callers()<br/>api_analysis.py"]
    end

    T4 --> E4
    T5 --> E5
    T6 --> E6
```

Sources: [src/ida_pro_mcp/ida_mcp/utils.py:107-154](), [src/ida_pro_mcp/ida_mcp/api_analysis.py:1-150]()

---

