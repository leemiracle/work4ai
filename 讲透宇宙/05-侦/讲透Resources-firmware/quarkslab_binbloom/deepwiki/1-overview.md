<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/binbloom · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [man/binbloom.1](man/binbloom.1)
- [src/binbloom.c](src/binbloom.c)

</details>



This document provides a comprehensive overview of the binbloom firmware analysis system, a tool designed to automatically analyze raw binary firmware files and extract structural information through statistical analysis and heuristics.

Binbloom's primary purpose is to solve the "cold start" problem in firmware reverse engineering by automatically determining key characteristics of unknown firmware binaries, including their loading addresses, endianness, and the presence of automotive UDS (Unified Diagnostic Services) databases. For detailed information about the command-line interface and usage patterns, see [Command Line Interface](#2.1). For build system configuration, see [Build System](#4.1).

## Core Capabilities

Binbloom provides three main analysis capabilities:

| Feature | Description | Primary Function |
|---------|-------------|------------------|
| **Base Address Discovery** | Determines firmware loading address through pointer analysis | `find_base_address()` |
| **Endianness Detection** | Automatically detects byte order using statistical methods | `detect_endianness()` |
| **UDS Database Analysis** | Identifies automotive diagnostic service structures | `identify_uds()` |

The tool operates on raw binary firmware files without requiring prior knowledge of the target system's architecture or memory layout, making it particularly valuable for analyzing embedded systems and automotive ECU firmware.

Sources: [src/binbloom.c:1-100](), [README.md:1-20]()

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        FW["Raw Firmware File"]
        CLI["Command Line Arguments<br/>-a arch, -e endian, -b base"]
        FUNC["Functions File<br/>Optional symbol list"]
    end
    
    subgraph "Core Analysis Engine"
        MAIN["binbloom.c<br/>main() entry point"]
        ENTROPY["memory_analyze()<br/>Region classification"]
        ENDIAN["detect_endianness()<br/>Statistical byte order analysis"]
        BASE["find_base_address()<br/>Pointer-based discovery"]
        COHERENT["find_coherent_data()<br/>UDS structure analysis"]
    end
    
    subgraph "Supporting Systems"
        ADDRTREE["addrtree.c<br/>Address candidate storage"]
        HELPERS["helpers.c<br/>Utility functions"]
        POI["poi.h<br/>Point of Interest management"]
        PROGRESS["progress_bar()<br/>User feedback"]
    end
    
    subgraph "Output Generation"
        RESULTS["Base Address Candidates<br/>Confidence scores"]
        UDS["UDS Database Location<br/>Structure definitions"]
        STRUCTS["C Structure Declarations<br/>Reverse engineering aid"]
    end
    
    FW --> MAIN
    CLI --> MAIN
    FUNC --> MAIN
    
    MAIN --> ENTROPY
    MAIN --> ENDIAN
    MAIN --> BASE
    MAIN --> COHERENT
    
    BASE --> ADDRTREE
    BASE --> HELPERS
    BASE --> POI
    BASE --> PROGRESS
    
    COHERENT --> POI
    COHERENT --> HELPERS
    
    BASE --> RESULTS
    COHERENT --> UDS
    COHERENT --> STRUCTS
```

The system follows a pipeline architecture where input processing feeds into specialized analysis engines, supported by utility systems for data management and user interaction.

Sources: [src/binbloom.c:99-175](), [src/addrtree.h](), [src/helpers.h](), [src/poi.h]()

## Analysis Pipeline Flow

```mermaid
graph TD
    START["Binary Input"] --> CHECK_SIZE{"Size >= pointer_size?"}
    CHECK_SIZE -->|No| ERROR["Error: File too small"]
    CHECK_SIZE -->|Yes| LOAD["fread() content into memory"]
    
    LOAD --> ENTROPY_ANALYSIS["memory_analyze()<br/>Classify code/data regions"]
    ENTROPY_ANALYSIS --> ENDIAN_CHECK{"Endianness known?"}
    
    ENDIAN_CHECK -->|No| DETECT_ENDIAN["detect_endianness()<br/>Statistical MSB analysis"]
    ENDIAN_CHECK -->|Yes| MODE_CHECK{"Base address known?"}
    DETECT_ENDIAN --> MODE_CHECK
    
    MODE_CHECK -->|No| POI_INDEX["index_poi()<br/>Find strings and arrays"]
    MODE_CHECK -->|Yes| COHERENT_MODE["find_coherent_data()<br/>UDS analysis mode"]
    
    POI_INDEX --> FUNC_INDEX["index_functions()<br/>Detect function pointers"]
    FUNC_INDEX --> CANDIDATES["compute_candidates()<br/>Generate address candidates"]
    
    CANDIDATES --> PARALLEL["parallel_refine_candidates()<br/>Multi-threaded scoring"]
    PARALLEL --> RANK["qsort() by score"]
    RANK --> RESULTS["Display ranked candidates"]
    
    COHERENT_MODE --> STRING_INDEX["index_poi_strings()"]
    STRING_INDEX --> PTR_INDEX["index_poi_pointers()"]
    PTR_INDEX --> ARRAY_INDEX["index_poi_pointer_arrays()"]
    ARRAY_INDEX --> STRUCT_INDEX["index_poi_structure_arrays()"]
    STRUCT_INDEX --> UDS_ID["identify_uds()"]
    UDS_ID --> UDS_OUTPUT["Display UDS database location"]
```

This pipeline demonstrates the two primary execution paths: automatic base address discovery and known-base-address UDS analysis.

Sources: [src/binbloom.c:1632-1728](), [src/binbloom.c:1737-1890]()

## Key Data Structures and Analysis Components

```mermaid
graph LR
    subgraph "Point of Interest System"
        POI_T["poi_t<br/>Linked list node"]
        POI_TYPES["POI Types:<br/>STRING, FUNCTION_POINTER,<br/>ARRAY_POINTER, STRUCTURE"]
        POI_FUNCS["poi_add(), poi_count(),<br/>poi_list_free()"]
    end
    
    subgraph "Address Tree Management"
        ADDRTREE["addrtree_node_t<br/>256-way tree structure"]
        TREE_OPS["addrtree_register_address()<br/>addrtree_browse()<br/>addrtree_filter()"]
        VOTING["Vote counting system<br/>Candidate ranking"]
    end
    
    subgraph "Parallel Processing"
        PARAMS["parallel_params_t<br/>Thread parameters"]
        SCORES["score_entry_t<br/>Candidate scoring"]
        MUTEX["pthread_mutex_t<br/>Thread synchronization"]
    end
    
    subgraph "Analysis Results"
        CANDIDATES["base_address_candidate<br/>Address + vote count"]
        UDS_STRUCT["Structure signatures<br/>Member type classification"]
        CONFIDENCE["Confidence scoring<br/>Statistical validation"]
    end
    
    POI_T --> POI_TYPES
    POI_T --> POI_FUNCS
    
    ADDRTREE --> TREE_OPS
    TREE_OPS --> VOTING
    
    PARAMS --> SCORES
    SCORES --> MUTEX
    
    VOTING --> CANDIDATES
    POI_TYPES --> UDS_STRUCT
    SCORES --> CONFIDENCE
```

The system uses sophisticated data structures for managing analysis candidates and results, with the address tree providing memory-efficient storage for thousands of potential base addresses.

Sources: [src/binbloom.c:24-51](), [src/addrtree.h](), [src/poi.h]()

## Statistical Analysis Methods

Binbloom employs several statistical techniques for firmware analysis:

### Endianness Detection Algorithm

The `detect_endianness()` function uses a frequency analysis approach:

1. **MSB Extraction**: Reads values as both little-endian and big-endian, extracting most significant bytes using masks computed from firmware size
2. **Tree-based Counting**: Uses `addrtree_node_t` structures to count occurrences of different MSB patterns without excessive memory usage  
3. **Comparative Analysis**: Compares maximum vote counts between LE and BE interpretations to determine correct byte order

### Base Address Discovery Heuristics

The base address discovery process in `compute_candidates()` implements:

1. **Pointer Alignment Validation**: Uses `is_ptr_aligned()` to verify pointer alignment requirements
2. **ASCII Filtering**: Employs `is_ascii_ptr()` to exclude values that appear to be ASCII text rather than addresses
3. **Memory Region Analysis**: Validates that computed addresses fall within reasonable memory ranges for the target architecture
4. **Parallel Scoring**: Distributes candidate evaluation across multiple threads using `parallel_refine_candidates()`

### UDS Database Identification

The `identify_uds()` function searches for automotive diagnostic structures by:

1. **RID Validation**: Uses `is_valid_uds_rid()` to check for valid UDS Request IDs (0x10, 0x11, 0x14, 0x19, etc.)
2. **Sequential Pattern Matching**: Identifies arrays of structures containing UDS command sequences
3. **Structure Signature Generation**: Creates type signatures using `structure_create_signature()` for reverse engineering assistance

Sources: [src/binbloom.c:1443-1622](), [src/binbloom.c:608-740](), [src/binbloom.c:999-1091]()

---

