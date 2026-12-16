<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/binbloom · page 2 Core Application · fetched 2026-11-16 -->

# Core Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [man/binbloom.1](man/binbloom.1)
- [src/binbloom.c](src/binbloom.c)

</details>



The Core Application encompasses the main binbloom program and its primary analysis engines. This document covers the overall architecture, processing modes, key data structures, and analysis workflows that coordinate the firmware analysis process.

For specific details about command-line options and usage patterns, see [Command Line Interface](#2.1). For deep technical details about individual analysis algorithms, see [Base Address Discovery](#2.2), [UDS Database Analysis](#2.3), [Endianness Detection](#2.4), and [Point of Interest Analysis](#2.5).

## Processing Modes and Entry Points

The core application operates in two primary modes based on whether a base address is provided by the user. The `main()` function orchestrates command-line processing and delegates to the appropriate analysis pipeline.

### Processing Mode Selection

```mermaid
graph TD
    A["main()"] --> B{"Base Address Provided?"}
    B -->|No| C["find_base_address()"]
    B -->|Yes| D["find_coherent_data()"]
    
    C --> E["index_poi()"]
    C --> F["detect_endianness()"]
    C --> G["compute_candidates()"]
    
    D --> H["index_poi_strings()"]
    D --> I["index_poi_pointers()"]
    D --> J["index_poi_structure_arrays()"]
    D --> K["identify_uds()"]
    
    E --> G
    F --> G
    G --> L["parallel_refine_candidates()"]
    
    H --> I
    I --> J
    J --> K
```

**Sources:** [src/binbloom.c:1937-2150](), [src/binbloom.c:1632-1728](), [src/binbloom.c:1737-1899]()

## Key Data Structures

The core application uses several critical data structures to manage candidates, scores, and analysis parameters throughout the processing pipeline.

### Core Data Structures

```mermaid
graph LR
    subgraph "Candidate Management"
        A["base_address_candidate"] --> B["address: uint64_t"]
        A --> C["votes: int"] 
        A --> D["nb_pointers: int"]
    end
    
    subgraph "Scoring System"
        E["score_entry_t"] --> F["base_address: uint64_t"]
        E --> G["votes: int"]
        E --> H["score: unsigned int"]
        E --> I["has_valid_array: int"]
    end
    
    subgraph "Parallel Processing"
        J["parallel_params_t"] --> K["p_scores: score_entry_t*"]
        J --> L["p_poi_list: poi_t*"]
        J --> M["p_candidates: addrtree_node_t*"]
        J --> N["arch: arch_t"]
        J --> O["endian: endianness_t"]
    end
    
    A -.-> E
    E -.-> J
```

**Sources:** [src/binbloom.c:25-29](), [src/binbloom.c:32-37](), [src/binbloom.c:40-51]()

## Global State Management

The application maintains critical global state that coordinates analysis across different subsystems and threads.

| Global Variable | Type | Purpose |
|-----------------|------|---------|
| `g_target_arch` | `arch_t` | Target architecture (32-bit or 64-bit) |
| `g_target_endian` | `endianness_t` | Target endianness (LE/BE/UNKNOWN) |
| `gp_content` | `unsigned char*` | Firmware file content in memory |
| `g_content_size` | `unsigned int` | Size of firmware content |
| `g_poi_list` | `poi_t` | Main point of interest list |
| `g_candidates` | `addrtree_node_t*` | Address tree of base address candidates |
| `g_mem_alignment` | `uint64_t` | Memory alignment for candidates (default: 0x1000) |

**Sources:** [src/binbloom.c:54-84]()

## Analysis Pipeline Architecture

The core application implements two distinct analysis pipelines that share common infrastructure but serve different purposes.

### Base Address Discovery Pipeline

```mermaid
graph TD
    A["find_base_address()"] --> B["File Loading & Validation"]
    B --> C["memory_analyze()"]
    C --> D{"Endianness Known?"}
    D -->|No| E["detect_endianness()"]
    D -->|Yes| F["index_poi()"]
    E --> F
    F --> G["index_functions()"]
    G --> H["addrtree_node_alloc()"]
    H --> I["compute_candidates()"]
    I --> J["parallel_refine_candidates()"]
    J --> K["Candidate Scoring & Ranking"]
    K --> L["Best Address Selection"]
```

**Sources:** [src/binbloom.c:1632-1728](), [src/binbloom.c:1100-1419]()

### UDS Database Analysis Pipeline

```mermaid
graph TD
    A["find_coherent_data()"] --> B["File Loading & Validation"]
    B --> C["memory_analyze()"]
    C --> D["index_poi_strings()"]
    D --> E["index_poi_pointers()"]
    E --> F["Pointer Classification"]
    F --> G["index_poi_pointer_arrays()"]
    G --> H["poi_add_unique_sorted()"]
    H --> I["index_poi_structure_arrays()"]
    I --> J["identify_uds()"]
    J --> K["structure_disp_declaration()"]
```

**Sources:** [src/binbloom.c:1737-1899](), [src/binbloom.c:639-739]()

## Parallel Processing Architecture

The core application implements sophisticated multi-threading for computationally intensive candidate analysis using the `parallel_refine_candidates()` function.

### Threading Model

```mermaid
graph TD
    A["compute_candidates()"] --> B["Allocate Thread Parameters"]
    B --> C["pthread_create() x g_nb_threads"]
    C --> D["parallel_refine_candidates()"]
    D --> E["Candidate Assessment"]
    E --> F["Array Validation"]
    F --> G["Pointer Counting"]
    G --> H["Score Computation"]
    H --> I["pthread_mutex_lock()"]
    I --> J["Update Global State"]
    J --> K["pthread_mutex_unlock()"]
    K --> L["pthread_join()"]
    L --> M["Result Aggregation"]
```

**Sources:** [src/binbloom.c:999-1091](), [src/binbloom.c:1260-1326]()

## Command Line Processing and Configuration

The `main()` function implements comprehensive command-line processing using `getopt_long()` to configure analysis parameters.

### Configuration Flow

```mermaid
graph LR
    A["main()"] --> B["getopt_long()"]
    B --> C["Architecture Selection"]
    B --> D["Endianness Selection"] 
    B --> E["Threading Configuration"]
    B --> F["Base Address Override"]
    B --> G["Deep Search Mode"]
    
    C --> H["g_target_arch"]
    D --> I["g_target_endian"]
    E --> J["g_nb_threads"]
    F --> K["base_address"]
    G --> L["g_deepmode"]
    
    H --> M["Pipeline Selection"]
    I --> M
    J --> M
    K --> M
    L --> M
```

**Sources:** [src/binbloom.c:1937-2150](), [src/binbloom.c:1948-1979]()

## Point of Interest Management

The core application coordinates multiple POI analysis subsystems through a unified interface that feeds into both processing pipelines.

### POI Analysis Coordination

```mermaid
graph TD
    A["index_poi()"] --> B["index_poi_strings()"]
    A --> C["Array Value Detection"]
    
    B --> D["String Classification"]
    C --> E["Value Array Detection"]
    
    D --> F["poi_add()"]
    E --> F
    
    F --> G["poi_t Global List"]
    
    H["index_poi_pointers()"] --> I["Pointer Validation"]
    I --> J["Function Pointer Detection"]
    I --> K["Data Pointer Detection"]
    
    J --> F
    K --> F
    
    L["index_poi_structure_arrays()"] --> M["Structure Pattern Detection"]
    M --> N["poi_add_structure_array()"]
    N --> G
```

**Sources:** [src/binbloom.c:833-899](), [src/binbloom.c:119-174](), [src/binbloom.c:183-240](), [src/binbloom.c:467-599]()

## Error Handling and Resource Management

The core application implements defensive programming practices with comprehensive error checking and resource cleanup.

| Resource Type | Management Function | Cleanup Location |
|---------------|-------------------|------------------|
| File Handles | `fopen()` / `fclose()` | [src/binbloom.c:1642-1647]() |
| Memory Allocation | `malloc()` / `free()` | [src/binbloom.c:1666-1671]() |
| Thread Resources | `pthread_create()` / `pthread_join()` | [src/binbloom.c:1306-1318]() |
| Address Trees | `addrtree_node_alloc()` / `addrtree_node_free()` | [src/binbloom.c:1617-1618]() |
| POI Lists | `poi_init()` / `poi_list_free()` | [src/binbloom.c:1087]() |

**Sources:** [src/binbloom.c:1632-1728](), [src/binbloom.c:1737-1899](), [src/binbloom.c:999-1091]()

---

