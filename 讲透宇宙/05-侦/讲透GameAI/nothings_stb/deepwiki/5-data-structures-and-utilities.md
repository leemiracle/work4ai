<!-- source: DeepWiki mcp.deepwiki.com · repo nothings/stb · page 5 Data Structures and Utilities · fetched 2026-11-12 -->

# Data Structures and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_connected_components.h
- stb_ds.h
- stb_dxt.h
- stb_sprintf.h
- tests/grid_reachability.c

</details>



This document covers the general-purpose data structures and utility functions provided by the STB libraries. These include powerful dynamic arrays, hash maps, string formatting, parsing tools, and mathematical utilities that form a foundation for efficient programming in C/C++.

## Overview

The Data Structures and Utilities section provides several single-header libraries that implement commonly needed programming tools with performance and simplicity in mind. These utilities solve frequent programming challenges with minimal dependencies and easy integration.

### System Mapping: Code Entities to Utilities
The following diagram maps high-level utility requirements to the specific code entities and files that implement them.

Title: Data Structures and Utilities Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        dyn_array["Dynamic Arrays"]
        h_map["Hash Maps"]
        str_fmt["String Formatting"]
        mem_leak["Memory Leak Detection"]
        grid_reach["Grid Reachability"]
        int_div["Integer Division"]
    end

    subgraph "Code Entity Space"
        stb_ds_h["stb_ds.h"]
        stb_sprintf_h["stb_sprintf.h"]
        stb_leakcheck_h["stb_leakcheck.h"]
        stb_conn_h["stb_connected_components.h"]
        stb_divide_h["stb_divide.h"]

        stb_ds_h -.-> arrput["arrput() / arrlen()"]
        stb_ds_h -.-> hmput["hmput() / hmget()"]
        stb_sprintf_h -.-> stbsp_sprintf["stbsp_sprintf()"]
        stb_sprintf_h -.-> stbsp_vsprintfcb["stbsp_vsprintfcb()"]
        stb_conn_h -.-> stbcc_init_grid["stbcc_init_grid()"]
        stb_divide_h -.-> stb_div_eucl["stb_div_eucl()"]
    end

    dyn_array --> stb_ds_h
    h_map --> stb_ds_h
    str_fmt --> stb_sprintf_h
    mem_leak --> stb_leakcheck_h
    grid_reach --> stb_conn_h
    int_div --> stb_divide_h
```
Sources: [stb_ds.h:1-21](), [stb_sprintf.h:63-84](), [stb_connected_components.h:1-8]()

---

## Dynamic Arrays and Hash Maps (stb_ds.h)

`stb_ds.h` provides typesafe dynamic arrays and hash maps for C and C++. It uses a unique "pointer-header" design where metadata (length, capacity) is stored in a hidden header before the memory address returned to the user [stb_ds.h:3-4]().

- **Dynamic Arrays**: Uses macros like `arrput` to append items and `arrlen` to retrieve counts [stb_ds.h:81-100]().
- **Hash Maps**: Supports structure-based maps with any key type using `hmput`/`hmget` [stb_ds.h:150-153]().
- **String Hash Maps**: Optimized for `char*` keys with an optional string arena for memory efficiency [stb_ds.h:151-153]().

For details, see [Dynamic Arrays and Hash Maps (stb_ds)](#5.1).

Sources: [stb_ds.h:1-21](), [stb_ds.h:69-148](), [stb_ds.h:149-174]()

---

## String Formatting (stb_sprintf.h)

`stb_sprintf.h` is a high-performance, small-footprint replacement for the standard C runtime `sprintf` family. It is significantly faster than standard CRT implementations—often by 4x to 10x for integers and floats [stb_sprintf.h:38-48]().

- **Precision**: Uses "double-double" (105-bit) precision for float-to-ASCII conversion to ensure round-trip perfection [stb_sprintf.h:88-91]().
- **Streaming**: Provides `stbsp_vsprintfcb`, a callback-based formatter that allows processing output in chunks without a massive destination buffer [stb_sprintf.h:75-82]().
- **Extensions**: Includes non-standard features like `%$` for SI metric suffixes (e.g., "1.0 k") and binary output via `%b` [stb_sprintf.h:107-122]().

For details, see [String Formatting (stb_sprintf)](#5.2).

Sources: [stb_sprintf.h:32-62](), [stb_sprintf.h:63-84](), [stb_sprintf.h:107-122]()

---

## Memory and Grid Management

This section covers specialized utilities for memory debugging, grid analysis, and mathematical consistency.

### Memory Leak Checking
`stb_leakcheck.h` provides simple wrappers for `malloc` and `free` to track allocations and detect leaks. Use `stb_leakcheck_dumpmem` to output un-freed blocks.

### Grid Connectivity
`stb_connected_components.h` implements a union-find based algorithm for reachability on 2D grids [stb_connected_components.h:58-72](). It is optimized for dynamic updates, allowing squares to be toggled between "open" and "solid" via `stbcc_update_grid` while maintaining component IDs efficiently [stb_connected_components.h:111-116]().

Title: Grid Connectivity Data Flow
```mermaid
graph LR
    subgraph "stb_connected_components.h"
        map["Input Map<br>(unsigned char*)"] --> init["stbcc_init_grid()"]
        init --> clusters["Cluster Partitioning<br>(sqrt N x sqrt N)"]
        clusters --> clumps["Local Clumps<br>(Intra-cluster Union-Find)"]
        clumps --> global["Global Connectivity<br>(Inter-cluster Union-Find)"]
        
        update["stbcc_update_grid()"] --> clusters
        query["stbcc_query_grid_node_connection()"] -.-> global
    end
```
Sources: [stb_connected_components.h:58-82](), [stb_connected_components.h:103-116]()

### Integer Division
`stb_divide.h` provides mathematically consistent integer division modes (Truncate, Floor, and Euclidean) that behave predictably with negative numbers.

For details, see [Memory and Grid Management](#5.3).

Sources: [stb_connected_components.h:1-25](), [tests/grid_reachability.c:151-182]()

---

