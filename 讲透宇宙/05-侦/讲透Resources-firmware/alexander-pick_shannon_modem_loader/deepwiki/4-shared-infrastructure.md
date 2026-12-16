<!-- source: DeepWiki mcp.deepwiki.com · repo alexander-pick/shannon_modem_loader · page 4 Shared Infrastructure · fetched 2026-11-16 -->

# Shared Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_funcs.py](shannon_funcs.py)
- [shannon_generic.py](shannon_generic.py)
- [shannon_structs.py](shannon_structs.py)

</details>



The Shared Infrastructure layer provides core utility routines, data structures, and compatibility wrappers used across all firmware loading and heuristic analysis modules. By centralizing operations such as sparse segment creation, reference resolution, baseband structure definitions, and function boundary detection, this layer decouples IDA Pro SDK specifics from high-level baseband parsing logic.

Sources: [shannon_generic.py:1-307](), [shannon_structs.py:1-227](), [shannon_funcs.py:1-245]()

---

## 4.1 Generic Helpers and Function Metrics

The generic utility layer handles fundamental database operations, memory segment provisioning, string creation, reference resolution, and function metric profiling. Defined primarily in `shannon_generic.py`, these routines abstract IDA Pro API interactions for tasks like sparse memory allocation (`add_memory_segment`) [shannon_generic.py:28-74]() and long string scanning (`create_long_strings`) [shannon_generic.py:143-157](). 

Additionally, `get_metric` provides a lightweight heuristic profiling system [shannon_generic.py:174-216]() that extracts control flow characteristics—such as loop counts, branch targets, and instruction types—to fingerprint heavily optimized real-time baseband functions.

For details, see [Generic Helpers and Function Metrics](#4.1).

```mermaid
graph TD
    sub5["shannon_generic.py"]
    sub5 -->|SegmentProv| A["add_memory_segment"]
    sub5 -->|StringScan| B["create_long_strings"]
    sub5 -->|RefResolve| C["resolve_ref"]
    sub5 -->|Profile| D["get_metric"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.1: Generic Utility Module Architecture (`shannon_generic.py`)*

Sources: [shannon_generic.py:28-216]()

---

## 4.2 Structure Definitions and IDA SDK Compatibility

Baseband-specific data layouts—including ARM scatter-loading descriptors (`scatter`), debug trace entries (`dbg_trace`), MPU configuration regions (`mpu_region`), and ShannonOS task control blocks (`task_struct`)—are defined in `shannon_structs.py`. 

Because the codebase supports both legacy IDA SDK versions (< 9.0 using `ida_struct`) and modern IDA 9.0+ type information APIs (`ida_typeinf`), this module implements compatibility wrappers (`get_struct`, `get_member_by_name`, `get_offset_by_name`, `get_max_offset`) to ensure uniform structure field access across different IDA environments.

For details, see [Structure Definitions and IDA SDK Compatibility](#4.2).

```mermaid
graph TD
    sub6["shannon_structs.py"]
    sub6 -->|Layouts| E["add_scatter_struct"]
    sub6 -->|Layouts| F["add_dbt_struct"]
    sub6 -->|Layouts| G["add_mpu_region_struct"]
    sub6 -->|Layouts| H["add_task_struct"]
    sub6 -->|Compatibility| I["get_struct"]
    sub6 -->|Compatibility| J["get_offset_by_name"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.2: Structure Definitions and Compatibility Wrappers (`shannon_structs.py`)*

Sources: [shannon_structs.py:17-186]()

---

## 4.3 Function Naming Utilities

Function boundary detection, deduplication, and mangling helpers are implemented in `shannon_funcs.py`. In modern Shannon firmware images, compiler optimizations and stack protection mechanisms often confuse IDA Pro's auto-analysis engine, causing non-returning tail calls to error handlers (`stack_err`) to merge or misalign function boundaries. 

The `shannon_funcs` module provides routines like `function_find_boundaries`, `function_find_tail`, and `function_find_name` to correctly locate prologues, compute exact function limits, and prevent naming collisions.

For details, see [Function Naming Utilities](#4.3).

```mermaid
graph TD
    sub7["shannon_funcs.py"]
    sub7 -->|BoundaryDetection| K["function_find_boundaries"]
    sub7 -->|TailScan| L["function_find_tail"]
    sub7 -->|Deduplication| M["function_find_name"]
    sub7 -->|Cleanup| N["scan_main"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.3: Function Analysis and Naming Infrastructure (`shannon_funcs.py`)*

Sources: [shannon_funcs.py:22-176]()

---

## Shared Infrastructure Integration Flow

The following diagram illustrates how analysis modules interact with the shared utility layers during firmware database initialization and reconstruction.

```mermaid
graph TD
    AnalysisModule["Firmware Analysis Modules"] -->|Calls| shannon_generic.py
    AnalysisModule -->|Calls| shannon_structs.py
    AnalysisModule -->|Calls| shannon_funcs.py
    
    shannon_generic.py -->|Uses| add_memory_segment["add_memory_segment"]
    shannon_generic.py -->|Uses| resolve_ref["resolve_ref"]
    
    shannon_structs.py -->|Uses| add_scatter_struct["add_scatter_struct"]
    shannon_structs.py -->|Uses| get_struct["get_struct"]
    
    shannon_funcs.py -->|Uses| function_find_boundaries["function_find_boundaries"]
    shannon_funcs.py -->|Uses| function_find_name["function_find_name"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.4: Infrastructure Integration Flow across Analysis Modules*

Sources: [shannon_generic.py:28-110](), [shannon_structs.py:17-124](), [shannon_funcs.py:34-172]()

---

