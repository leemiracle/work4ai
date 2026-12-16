# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a quick start guide for using binbloom to analyze firmware images. It covers basic installation, essential command-line usage patterns, and common analysis workflows. For detailed technical information about specific analysis algorithms, see [Base Address Discovery](#2.2), [UDS Database Analysis](#2.3), and [Endianness Detection](#2.4). For complete command-line reference, see [Command Line Interface](#2.1).

## Installation and Setup

### Prerequisites

binbloom requires a Unix-like environment with standard development tools. The build system uses autotools for cross-platform compatibility.

### Build Process

Clone the repository and build from source:

```console
git clone https://github.com/quarkslab/binbloom.git
cd binbloom
autoreconf -i
./configure
make
sudo make install
```

The build system is configured through [configure.ac]() and [Makefile.am](), which handle platform-specific compilation settings and dependency management.

### Verification

Verify the installation by running:

```console
binbloom --help
```

This should display the command-line usage information managed by the argument parsing system in [src/binbloom.c]().

Sources: [README.md:13-29](), [configure.ac](), [Makefile.am]()

## Basic Usage Workflows

### User Decision Flow

```mermaid
flowchart TD
    A["Start Analysis"] --> B{"Know firmware architecture?"}
    B -->|"No"| C["Use default 32-bit<br/>binbloom firmware.bin"]
    B -->|"Yes"| D{"32-bit or 64-bit?"}
    D -->|"32-bit"| C
    D -->|"64-bit"| E["binbloom -a 64 firmware.bin"]
    
    C --> F{"Endianness detection reliable?"}
    E --> F
    F -->|"Yes"| G["Review base address candidates"]
    F -->|"No"| H["Force endianness<br/>binbloom -e be/le firmware.bin"]
    H --> G
    
    G --> I{"Need UDS database analysis?"}
    I -->|"No"| J["Complete base address analysis"]
    I -->|"Yes"| K{"Know base address?"}
    K -->|"Yes"| L["binbloom -b 0xADDRESS firmware.bin"]
    K -->|"No"| M["Determine base address first"]
    M --> L
    L --> N["Review UDS database candidates"]
    
    J --> O["Analysis Complete"]
    N --> O
```

This workflow represents the primary analysis paths implemented in the main processing functions within [src/binbloom.c]().

Sources: [README.md:31-148]()

### Command-Line Options to System Components

```mermaid
flowchart LR
    subgraph "CLI_Options" ["Command-Line Options"]
        A1["-a 32/64<br/>Architecture"]
        A2["-e be/le<br/>Endianness"]
        A3["-b ADDRESS<br/>Base Address"]
        A4["-t THREADS<br/>Threading"]
        A5["-d<br/>Deep Search"]
        A6["-v<br/>Verbosity"]
    end
    
    subgraph "Core_Functions" ["Core Analysis Functions"]
        B1["find_base_address()"]
        B2["detect_endianness()"]
        B3["find_coherent_data()"]
        B4["index_poi()"]
        B5["parallel_processing"]
        B6["progress_bar()"]
    end
    
    subgraph "Support_Systems" ["Supporting Components"]
        C1["addrtree functions"]
        C2["entropy calculation"]
        C3["read_pointer helpers"]
        C4["thread management"]
    end
    
    A1 --> B1
    A1 --> B3
    A2 --> B2
    A2 --> B1
    A3 --> B3
    A4 --> B5
    A5 --> B1
    A6 --> B6
    
    B1 --> C1
    B1 --> C2
    B2 --> C2
    B3 --> C3
    B5 --> C4
```

This diagram maps command-line options to their corresponding implementation functions in the binbloom codebase, primarily located in [src/binbloom.c]() and [src/helpers.c]().

Sources: [src/binbloom.c](), [src/helpers.c](), [README.md:137-148]()

## Essential Usage Patterns

### Default Firmware Analysis

```console
binbloom firmware.bin
```

This performs automatic endianness detection and base address discovery using 32-bit architecture assumptions. The analysis pipeline processes through:

| Processing Stage | Function | Output |
|-----------------|----------|---------|
| File reading | File I/O routines | Binary data loaded |
| Endianness detection | `detect_endianness()` | LE/BE determination |
| String indexing | `index_poi()` | Text string catalog |
| Address candidate generation | `find_base_address()` | Candidate list |
| Scoring and ranking | Address tree processing | Ranked results |

Example output:
```console
[i] 32-bit architecture selected.
[i] File read (20480 bytes)
[i] Endianness is LE                                
[i] 6 strings indexed                                    
[i] Found 3 base addresses to test                    
[i] Base address seems to be 0x60000000 (not sure)
```

Sources: [README.md:35-51]()

### Architecture-Specific Analysis

For 64-bit firmware analysis:

```console
binbloom -a 64 firmware.bin
```

This modifies pointer size assumptions throughout the analysis pipeline, affecting address calculation in functions like `read_pointer()` and candidate scoring algorithms.

Sources: [README.md:60-84]()

### Endianness Override

When automatic endianness detection fails:

```console
binbloom -e be firmware.bin
```

This bypasses the `detect_endianness()` function and forces big-endian interpretation throughout the analysis pipeline, affecting all pointer reads and address calculations.

Sources: [README.md:86-111]()

### UDS Database Detection

For automotive ECU firmware with known base address:

```console
binbloom -a 32 -e be -b 0x0 firmware.bin
```

This activates the UDS database analysis mode through `find_coherent_data()`, which searches for structured arrays of UDS command identifiers and generates C structure definitions.

Example output:
```console
Most probable UDS DB is located at @000ee8c8, found 7 different UDS RID
Identified structure:
struct {
    code *p_field_0;
    code *p_field_1;
    uint32_t dw_2;
}
```

Sources: [README.md:114-136]()

## Performance and Advanced Options

### Multi-threading

```console
binbloom -t 8 firmware.bin
```

Enables parallel processing for base address candidate evaluation using the threading infrastructure in [src/helpers.c]().

### Deep Search Mode

```console
binbloom -d firmware.bin
```

Activates experimental exhaustive search algorithms for edge cases where standard heuristics fail.

### Verbose Output

```console
binbloom -v firmware.bin
```

Increases diagnostic output through the progress reporting system implemented in [src/helpers.c]().

Sources: [README.md:137-148]()

## Output Interpretation

### Base Address Results

The scoring system outputs candidates with confidence scores in parentheses. Higher scores indicate greater likelihood of correct base address identification.

### UDS Database Results

UDS analysis provides memory addresses of potential database structures along with inferred C structure definitions for use in disassemblers.

### Progress Indicators

Real-time progress feedback shows analysis stages including string indexing, candidate generation, and scoring phases.

Sources: [README.md:47-51](), [README.md:125-135]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [man/binbloom.1](man/binbloom.1)
- [src/binbloom.c](src/binbloom.c)

</details>



This document provides a high-level technical overview of the binbloom firmware analysis system architecture, including the main components, data flow patterns, and core processing pipelines. It covers the overall system organization and how the various subsystems interact to perform firmware analysis.

For detailed usage instructions and command-line options, see [Getting Started](#1.1). For implementation details of specific algorithms and components, see the Core Application section ([2](#2)) and Supporting Components section ([3](#3)).

## System Overview

Binbloom is organized around two primary analysis modes, each implemented as distinct processing pipelines that share common infrastructure. The system is designed as a command-line tool that processes raw firmware files through a series of analysis stages.

### Core Architecture Pattern

```mermaid
graph TB
    subgraph "Entry Point"
        main["main()"]
    end
    
    subgraph "Command Processing"
        cli["Command Line Parser<br/>getopt_long()"]
        config["Configuration Globals<br/>g_target_arch<br/>g_target_endian<br/>g_nb_threads"]
    end
    
    subgraph "Analysis Dispatch"
        dispatcher{"Base Address<br/>Known?"}
        ba_mode["find_base_address()"]
        cd_mode["find_coherent_data()"]
    end
    
    subgraph "Shared Infrastructure"
        memory["Memory Analysis<br/>memory_analyze()"]
        poi_sys["POI System<br/>poi_t structures"]
        addrtree["Address Trees<br/>addrtree_node_t"]
        progress["Progress Reporting<br/>progress_bar()"]
    end
    
    main --> cli
    cli --> config
    config --> dispatcher
    dispatcher -->|"No (-b not provided)"| ba_mode
    dispatcher -->|"Yes (-b provided)"| cd_mode
    ba_mode --> memory
    cd_mode --> memory
    ba_mode --> poi_sys
    cd_mode --> poi_sys
    ba_mode --> addrtree
    ba_mode --> progress
    cd_mode --> progress
```

**System Architecture Overview**
Sources: [src/binbloom.c:1937-2150](), [src/binbloom.c:2135-2142]()

## Primary Processing Modes

The system implements two distinct analysis modes that share common infrastructure but follow different processing paths.

### Base Address Discovery Pipeline

```mermaid
graph TD
    subgraph "Input Processing"
        file_read["File Reading<br/>fopen(), fread()"]
        content["gp_content<br/>g_content_size"]
    end
    
    subgraph "Analysis Phases"
        entropy["Memory Analysis<br/>memory_analyze()"]
        endian["Endianness Detection<br/>detect_endianness()"]
        poi_index["POI Indexing<br/>index_poi()"]
        functions["Function Discovery<br/>index_functions()"]
        candidates["Candidate Generation<br/>compute_candidates()"]
    end
    
    subgraph "Parallel Processing"
        thread_mgmt["Thread Management<br/>pthread_create()"]
        refine["Candidate Refinement<br/>parallel_refine_candidates()"]
        scoring["Score Calculation<br/>score_entry_t"]
    end
    
    subgraph "Output Generation"
        results["Base Address Results<br/>g_bm_address<br/>g_max_address"]
    end
    
    file_read --> content
    content --> entropy
    entropy --> endian
    endian --> poi_index
    poi_index --> functions
    functions --> candidates
    candidates --> thread_mgmt
    thread_mgmt --> refine
    refine --> scoring
    scoring --> results
```

**Base Address Discovery Flow**
Sources: [src/binbloom.c:1632-1728](), [src/binbloom.c:1100-1419](), [src/binbloom.c:999-1091]()

### Coherent Data Analysis Pipeline

```mermaid
graph TD
    subgraph "Known Base Address Input"
        base_addr["u64_base_address<br/>from -b option"]
        file_load["File Loading<br/>find_coherent_data()"]
    end
    
    subgraph "POI Analysis Stages"
        strings["String Indexing<br/>index_poi_strings()"]
        pointers["Pointer Indexing<br/>index_poi_pointers()"]
        filtering["Pointer Classification<br/>POI_STRING_POINTER<br/>POI_FUNCTION_POINTER"]
        arrays["Array Detection<br/>index_poi_pointer_arrays()"]
    end
    
    subgraph "Structure Analysis"
        struct_detect["Structure Detection<br/>index_poi_structure_arrays()"]
        uds_search["UDS Database Search<br/>identify_uds()"]
        signature["Structure Signatures<br/>structure_create_signature()"]
    end
    
    subgraph "Output Formats"
        struct_decl["C Structure Declarations<br/>structure_disp_declaration()"]
        uds_results["UDS Database Location<br/>RID Analysis"]
    end
    
    base_addr --> file_load
    file_load --> strings
    strings --> pointers
    pointers --> filtering
    filtering --> arrays
    arrays --> struct_detect
    struct_detect --> uds_search
    uds_search --> signature
    signature --> struct_decl
    uds_search --> uds_results
```

**Coherent Data Analysis Flow**
Sources: [src/binbloom.c:1737-1899](), [src/binbloom.c:639-739](), [src/binbloom.c:467-599]()

## Core Data Structures

The system is built around several key data structures that maintain state throughout the analysis process.

| Structure | Purpose | Key Fields | Usage Context |
|-----------|---------|------------|---------------|
| `poi_t` | Point of Interest tracking | `offset`, `count`, `type`, `p_next` | All analysis modes |
| `addrtree_node_t` | Address tree for candidate management | `subs[]`, `votes` | Base address discovery |
| `base_address_candidate` | Candidate scoring | `address`, `votes`, `nb_pointers` | Candidate evaluation |
| `score_entry_t` | Final scoring results | `base_address`, `score`, `has_valid_array` | Result ranking |
| `parallel_params_t` | Thread synchronization | `p_scores`, `p_poi_list`, `lock` | Parallel processing |

Sources: [src/binbloom.c:24-51](), [src/addrtree.h](), [src/poi.h]()

## Component Interaction Patterns

### Global State Management

```mermaid
graph LR
    subgraph "Architecture Configuration"
        arch["g_target_arch<br/>ARCH_32/ARCH_64"]
        endian["g_target_endian<br/>ENDIAN_LE/ENDIAN_BE"]
        alignment["g_mem_alignment<br/>g_mem_alignment_mask"]
    end
    
    subgraph "Content Management"
        content["gp_content<br/>Raw firmware data"]
        size["g_content_size<br/>File size in bytes"]
        chunk["g_chunk_size<br/>Progress tracking"]
    end
    
    subgraph "Analysis State"
        poi_list["g_poi_list<br/>Master POI list"]
        candidates["g_candidates<br/>Address tree root"]
        symbols["g_symbols_list<br/>External symbols"]
    end
    
    subgraph "Threading Control"
        threads["g_nb_threads<br/>Thread count"]
        mutex["deep_lock<br/>pthread_mutex_t"]
        processed["g_bm_processed<br/>Progress counter"]
    end
    
    arch --> content
    endian --> content
    content --> poi_list
    poi_list --> candidates
    threads --> mutex
    mutex --> processed
```

**Global State Architecture**
Sources: [src/binbloom.c:53-96](), [src/binbloom.c:1944-1946]()

### Memory Region Integration

The system integrates with a memory region analysis subsystem that classifies firmware sections based on entropy and content patterns.

```mermaid
graph TB
    subgraph "Memory Analysis Integration"
        entry["memory_analyze()<br/>Entry point"]
        regions["Memory Region Types<br/>REGION_CODE<br/>REGION_INIT_DATA<br/>REGION_UNINIT_DATA"]
        queries["Region Queries<br/>memory_get_type()"]
    end
    
    subgraph "POI Classification Impact"
        ptr_analysis["Pointer Analysis<br/>index_poi_pointers()"]
        type_assign["Type Assignment<br/>POI_FUNCTION_POINTER<br/>POI_DATA_POINTER"]
        validation["Pointer Validation<br/>Based on target regions"]
    end
    
    entry --> regions
    regions --> queries
    queries --> ptr_analysis
    ptr_analysis --> type_assign
    type_assign --> validation
```

**Memory Region Integration**
Sources: [src/binbloom.c:1678](), [src/binbloom.c:1793](), [src/binbloom.c:210-236]()

## Processing Control Flow

### Thread Management Architecture

```mermaid
graph TD
    subgraph "Thread Initialization"
        thread_calc["Thread Count Calculation<br/>z = g_bm_kept / g_nb_threads"]
        param_setup["Parameter Setup<br/>parallel_params_t allocation"]
        data_partition["Data Partitioning<br/>start/count assignment"]
    end
    
    subgraph "Parallel Execution"
        thread_create["pthread_create()<br/>parallel_refine_candidates"]
        work_distribution["Work Distribution<br/>Candidate ranges"]
        progress_sync["Progress Synchronization<br/>pthread_mutex_lock()"]
    end
    
    subgraph "Result Aggregation"
        thread_join["pthread_join()<br/>Wait for completion"]
        score_merge["Score Aggregation<br/>p_scores array"]
        result_sort["Result Sorting<br/>score_compare_func()"]
    end
    
    thread_calc --> param_setup
    param_setup --> data_partition
    data_partition --> thread_create
    thread_create --> work_distribution
    work_distribution --> progress_sync
    progress_sync --> thread_join
    thread_join --> score_merge
    score_merge --> result_sort
```

**Thread Management Flow**
Sources: [src/binbloom.c:1269-1319](), [src/binbloom.c:1082-1084](), [src/binbloom.c:963-970]()

## Error Handling and Resource Management

The system employs a pattern of resource allocation followed by cleanup, with error handling at key points in the processing pipeline.

| Resource Type | Allocation Pattern | Cleanup Pattern | Error Handling |
|---------------|-------------------|-----------------|----------------|
| File handles | `fopen()` at analysis start | `fclose()` implicit | NULL check with error message |
| Memory buffers | `malloc()` for content/structures | `free()` at function end | NULL check with graceful exit |
| Thread resources | `pthread_create()` in loops | `pthread_join()` before exit | No explicit error handling |
| Address trees | `addrtree_node_alloc()` | `addrtree_node_free()` | Memory pressure filtering |

Sources: [src/binbloom.c:1642-1647](), [src/binbloom.c:1666-1670](), [src/binbloom.c:1314-1318](), [src/binbloom.c:1617-1618]()

This architecture provides a flexible foundation for firmware analysis while maintaining clear separation between discovery algorithms and supporting infrastructure.

---

# Page: Core Application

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

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [man/binbloom.1](man/binbloom.1)
- [src/binbloom.c](src/binbloom.c)

</details>



This document provides a complete reference for binbloom's command-line interface, covering all available options, arguments, and usage patterns. The CLI serves as the primary entry point for firmware analysis, controlling both base address discovery and UDS database analysis modes.

For information about the core analysis algorithms triggered by these options, see [Base Address Discovery](#2.2) and [UDS Database Analysis](#2.3).

## Overview

The binbloom command-line interface follows standard Unix conventions and provides extensive configurability for firmware analysis tasks. The tool operates in two primary modes: automatic base address discovery (default) and known base address analysis (when `-b` is specified).

## Command Syntax

```
binbloom [OPTIONS] <firmware-file>
```

**Required Arguments:**
- `<firmware-file>`: Path to the raw binary firmware file to analyze

**Option Categories:**
- Architecture specification (`-a`, `-e`, `-m`)
- Analysis mode selection (`-b`, `-d`, `-f`)
- Performance tuning (`-t`)
- Output control (`-v`, `-h`)

Sources: [man/binbloom.1:8-17](), [README.md:35-37]()

## Option Reference

| Option | Long Form | Argument | Description |
|--------|-----------|----------|-------------|
| `-a` | `--arch` | `32\|64` | Target architecture (32-bit or 64-bit) |
| `-b` | `--base` | `address` | Known base address (enables UDS mode) |
| `-e` | `--endian` | `le\|be` | Target endianness (little/big endian) |
| `-m` | `--align` | `alignment` | Base address alignment (default: 0x1000) |
| `-d` | `--deep` | none | Enable deep search mode |
| `-f` | `--functions` | `file` | External functions file for analysis |
| `-t` | `--threads` | `count` | Number of processing threads |
| `-v` | `--verbose` | none | Increase verbosity (repeatable) |
| `-h` | `--help` | none | Display help information |

Sources: [man/binbloom.1:30-70]()

### Architecture Options

**`-a, --arch <32|64>`**
Specifies the target architecture's pointer size. This affects:
- Pointer reading and interpretation algorithms
- Memory layout analysis
- Base address candidate generation

Default: 32-bit if not specified

**`-e, --endian <le|be>`**
Forces specific endianness instead of auto-detection. Useful for:
- Small firmware files where auto-detection fails
- Cases where heuristics produce incorrect results
- Overriding detected endianness for validation

**`-m, --align <alignment>`**
Sets memory alignment for base address candidates. Common values:
- `0x1000` (default) - 4KB alignment
- `0x10000` - 64KB alignment
- `0x100` - 256-byte alignment

Sources: [man/binbloom.1:32-46](), [src/binbloom.c:70-72]()

### Analysis Mode Options

**`-b, --base <address>`**
Switches from base address discovery to UDS database analysis mode. When provided:
- Skips base address detection algorithms
- Enables structure analysis and UDS identification
- Performs coherent data analysis using known base

**`-d, --deep`**
Enables comprehensive candidate evaluation without filtering heuristics:
- Tests all potential base addresses
- Increases computation time significantly
- Recommended with multiple threads (`-t`)

**`-f, --functions <file>`**
Provides known function addresses to improve base address detection:
- File format: one hex address per line
- Enhances pointer analysis accuracy
- Particularly useful for architectures with sparse text strings

Sources: [man/binbloom.1:36-61](), [src/binbloom.c:92-93]()

### Performance Options

**`-t, --threads <count>`**
Enables parallel processing for candidate evaluation:
- Recommended value: CPU cores minus 1
- Particularly beneficial with deep search mode
- Default: 1 (single-threaded)

**`-v, --verbose`**
Controls output verbosity levels:
- Single `-v`: Basic progress information
- Multiple `-v`: Detailed analysis steps
- Maps to internal log levels in `g_verbose`

Sources: [man/binbloom.1:63-70](), [src/binbloom.c:88-91]()

## CLI Option Processing Flow

```mermaid
graph TD
    A["main()"] --> B["getopt() parsing"]
    B --> C["g_target_arch"]
    B --> D["g_target_endian"] 
    B --> E["g_mem_alignment"]
    B --> F["g_deepmode"]
    B --> G["g_nb_threads"]
    B --> H["g_verbose"]
    B --> I["psz_functions_file"]
    
    C --> J{"Base address provided?"}
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J -->|No| K["find_base_address()"]
    J -->|Yes| L["find_coherent_data()"]
    
    K --> M["index_poi()"]
    K --> N["compute_candidates()"]
    
    L --> O["index_poi_strings()"]
    L --> P["index_poi_pointers()"]
    L --> Q["identify_uds()"]
```

Sources: [src/binbloom.c:22-93]()

## Global Variable Mapping

```mermaid
graph LR
    subgraph "CLI Options"
        A["-a arch"]
        B["-e endian"]
        C["-m align"]
        D["-d deep"]
        E["-t threads"]
        F["-v verbose"]
        G["-f functions"]
        H["-b base"]
    end
    
    subgraph "Global Variables"
        I["g_target_arch"]
        J["g_target_endian"]
        K["g_mem_alignment"]
        L["g_deepmode"]
        M["g_nb_threads"]
        N["g_verbose"]
        O["psz_functions_file"]
        P["g_symbols_list"]
    end
    
    subgraph "Processing Functions"
        Q["find_base_address()"]
        R["find_coherent_data()"]
        S["detect_endianness()"]
        T["parallel_refine_candidates()"]
    end
    
    A --> I
    B --> J
    C --> K
    D --> L
    E --> M
    F --> N
    G --> O --> P
    H --> R
    
    I --> Q
    I --> R
    J --> Q
    J --> R
    K --> Q
    L --> Q
    M --> T
    N --> Q
    N --> R
    P --> Q
```

Sources: [src/binbloom.c:54-93]()

## Usage Patterns

### Basic Base Address Discovery

```bash
# 32-bit firmware with auto-detection
binbloom firmware.bin

# 64-bit firmware with forced endianness
binbloom -a 64 -e le firmware.bin
```

### Performance Optimization

```bash
# Multi-threaded analysis
binbloom -t 8 firmware.bin

# Deep search with threading
binbloom -d -t 8 firmware.bin
```

### UDS Database Analysis

```bash
# Known base address analysis
binbloom -a 32 -e be -b 0x60000000 firmware.bin

# With external function symbols
binbloom -f functions.txt -b 0x10000 firmware.bin
```

### Troubleshooting

```bash
# Maximum verbosity for debugging
binbloom -v -v -v firmware.bin

# Force specific alignment
binbloom -m 0x10000 firmware.bin
```

Sources: [README.md:35-147](), [man/binbloom.1:72-94]()

## Option Validation and Constraints

The command-line parser enforces several validation rules:

**Architecture Values:**
- Must be exactly `32` or `64`
- Affects pointer size calculations throughout analysis

**Endianness Values:**
- Must be `le` (little-endian) or `be` (big-endian)
- Case-sensitive validation

**Address Format:**
- Accepts hexadecimal values (with or without `0x` prefix)
- Must fit within architecture address space

**Thread Count:**
- Positive integer values only
- Practical maximum limited by system CPU cores

**Alignment Values:**
- Must be power-of-2 values
- Affects memory candidate generation efficiency

Sources: [src/binbloom.c:54-93](), [man/binbloom.1:30-70]()

---

# Page: Base Address Discovery

# Base Address Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [man/binbloom.1](man/binbloom.1)
- [src/binbloom.c](src/binbloom.c)

</details>



This document covers the base address discovery algorithm, which is the core functionality of binbloom for determining the loading address of unknown firmware files. The system analyzes Points of Interest (POI) within firmware to identify potential base addresses through heuristic analysis and statistical scoring.

For information about UDS database analysis that occurs after base address discovery, see [UDS Database Analysis](#2.3). For endianness detection details, see [Endianness Detection](#2.4).

## Purpose and Algorithm Overview

The base address discovery system attempts to determine the memory address where firmware is loaded during execution. It accomplishes this by:

1. **Point of Interest Analysis**: Identifying strings, arrays, and potential pointers within the firmware
2. **Candidate Generation**: Finding memory addresses that could serve as valid base addresses based on pointer relationships
3. **Parallel Scoring**: Using multi-threaded processing to evaluate candidates based on pointer validity and coherence
4. **Statistical Ranking**: Applying scoring algorithms to rank candidates by likelihood

The algorithm operates on the principle that valid pointers in firmware will reference other identifiable data structures when the correct base address is applied.

Sources: [src/binbloom.c:1632-1728](), [src/binbloom.c:1100-1419]()

## Core Data Structures

The base address discovery system uses several key data structures to manage candidates and scoring:

```mermaid
graph TB
    subgraph "Candidate Management"
        BAC["base_address_candidate"]
        SE["score_entry_t"]
        PP["parallel_params_t"]
    end
    
    subgraph "Address Storage"
        AT["addrtree_node_t"]
        POI["poi_t"]
    end
    
    subgraph "Global State"
        GC["g_candidates"]
        GPL["g_poi_list"]
        GBAC["gp_ba_candidates"]
    end
    
    BAC --> |"stores in"| GBAC
    SE --> |"computed by"| PP
    PP --> |"references"| BAC
    PP --> |"references"| POI
    AT --> |"manages"| GC
    POI --> |"linked to"| GPL
    
    BAC --> |"address: uint64_t<br/>votes: int<br/>nb_pointers: int"| BAC
    SE --> |"base_address: uint64_t<br/>votes: int<br/>score: unsigned int<br/>has_valid_array: int"| SE
```

**Key Data Structures:**

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `base_address_candidate` | Stores potential base addresses with vote counts | `address`, `votes`, `nb_pointers` |
| `score_entry_t` | Holds scored candidates with analysis results | `base_address`, `score`, `has_valid_array` |
| `parallel_params_t` | Parameters for multi-threaded candidate evaluation | `p_scores`, `p_poi_list`, `arch`, `endian` |

Sources: [src/binbloom.c:24-51](), [src/binbloom.c:60-86]()

## Base Address Discovery Process Flow

```mermaid
graph TD
    START["find_base_address()"] --> READ["Read Firmware File"]
    READ --> ENTROPY["memory_analyze()<br/>Entropy Analysis"]
    ENTROPY --> ENDIAN{"Endianness<br/>Known?"}
    
    ENDIAN --> |"No"| DETECT["detect_endianness()"]
    ENDIAN --> |"Yes"| POI_INDEX
    DETECT --> POI_INDEX["index_poi()<br/>Index Points of Interest"]
    
    POI_INDEX --> FUNC_INDEX["index_functions()<br/>Index Function Arrays"]
    FUNC_INDEX --> CANDIDATES["compute_candidates()<br/>Generate Base Address Candidates"]
    
    CANDIDATES --> FILTER["addrtree_filter()<br/>Memory Management"]
    FILTER --> VOTE["addrtree_browse()<br/>find_best_match()"]
    VOTE --> SORT["qsort()<br/>candidate_compare_func()"]
    
    SORT --> PARALLEL["Multi-threaded<br/>parallel_refine_candidates()"]
    PARALLEL --> SCORE["Score Calculation<br/>Pointer Analysis"]
    SCORE --> RANK["Final Ranking<br/>score_compare_func()"]
    RANK --> OUTPUT["Display Results"]
```

**Process Steps:**

1. **File Processing**: Read firmware and analyze memory regions
2. **Endianness Detection**: Determine byte order if unknown
3. **POI Indexing**: Identify strings, arrays, and potential functions
4. **Candidate Generation**: Find addresses that could be valid base addresses
5. **Voting System**: Count votes for each candidate based on pointer references
6. **Parallel Refinement**: Use multiple threads to score candidates
7. **Final Ranking**: Sort by composite scores and present results

Sources: [src/binbloom.c:1632-1728](), [src/binbloom.c:1100-1419]()

## Candidate Generation Algorithm

The core candidate generation occurs in `compute_candidates()`, which analyzes relationships between Points of Interest:

```mermaid
graph LR
    subgraph "POI Analysis"
        STRINGS["String POIs<br/>POI_STRING"]
        ARRAYS["Array POIs<br/>POI_ARRAY"] 
        FUNCTIONS["Function POIs<br/>POI_FUNCTION"]
    end
    
    subgraph "Pointer Analysis"
        READ_PTR["read_pointer()<br/>Extract Values"]
        ALIGN_CHECK["is_ptr_aligned()<br/>Alignment Validation"]
        ASCII_CHECK["is_ascii_ptr()<br/>ASCII Filter"]
    end
    
    subgraph "Candidate Registration"
        DELTA_CALC["Delta Calculation<br/>v - poi.offset"]
        FREESPACE["Address Space<br/>Validation"]
        REGISTER["addrtree_register_address()<br/>Store Candidate"]
    end
    
    STRINGS --> READ_PTR
    ARRAYS --> READ_PTR
    FUNCTIONS --> READ_PTR
    
    READ_PTR --> ALIGN_CHECK
    ALIGN_CHECK --> ASCII_CHECK
    ASCII_CHECK --> DELTA_CALC
    DELTA_CALC --> FREESPACE
    FREESPACE --> REGISTER
```

**Candidate Generation Logic:**

- **Pointer Extraction**: Read potential pointer values using architecture-specific size
- **Alignment Validation**: Ensure pointers meet architecture alignment requirements
- **ASCII Filtering**: Exclude values that appear to be ASCII text rather than addresses
- **Delta Calculation**: Compute potential base address as `pointer_value - poi_offset`
- **Address Space Validation**: Verify calculated base address provides sufficient memory space

Sources: [src/binbloom.c:1132-1186](), [src/binbloom.c:1140-1170]()

## Multi-threaded Candidate Scoring

The system uses parallel processing to evaluate large numbers of base address candidates efficiently:

```mermaid
graph TB
    subgraph "Thread Management"
        MAIN["Main Thread<br/>compute_candidates()"]
        T1["Thread 1<br/>parallel_refine_candidates()"]
        T2["Thread 2<br/>parallel_refine_candidates()"]
        TN["Thread N<br/>parallel_refine_candidates()"]
    end
    
    subgraph "Shared Resources"
        SCORES["p_scores[]<br/>Score Array"]
        MUTEX["deep_lock<br/>pthread_mutex_t"]
        PROGRESS["g_bm_processed<br/>Progress Counter"]
    end
    
    subgraph "Per-Thread Data"
        PARAMS1["parallel_params_t<br/>Thread 1 Parameters"]
        PARAMS2["parallel_params_t<br/>Thread 2 Parameters"]
        PARAMSN["parallel_params_t<br/>Thread N Parameters"]
    end
    
    MAIN --> |"pthread_create()"| T1
    MAIN --> |"pthread_create()"| T2
    MAIN --> |"pthread_create()"| TN
    
    T1 --> |"writes to"| SCORES
    T2 --> |"writes to"| SCORES
    TN --> |"writes to"| SCORES
    
    T1 --> |"locks"| MUTEX
    T2 --> |"locks"| MUTEX
    TN --> |"locks"| MUTEX
    
    PARAMS1 --> T1
    PARAMS2 --> T2
    PARAMSN --> TN
```

**Threading Implementation:**

- **Work Distribution**: Candidates divided among threads by index ranges
- **Shared State**: Score array and progress counters protected by mutex
- **Thread Parameters**: Each thread receives architecture, endianness, and data references
- **Synchronization**: `pthread_mutex_t` ensures thread-safe progress updates

Sources: [src/binbloom.c:1264-1326](), [src/binbloom.c:999-1091](), [src/binbloom.c:95-96]()

## Candidate Scoring Algorithm

Each candidate is evaluated through a comprehensive scoring system that considers multiple factors:

```mermaid
graph TD
    subgraph "Scoring Components"
        VOTES["Initial Votes<br/>POI Reference Count"]
        POINTERS["Pointer Analysis<br/>index_poi_pointers()"]
        ARRAYS["Array Validation<br/>Valid Pointer Arrays"]
    end
    
    subgraph "Score Calculation"
        BASE_SCORE["Base Score<br/>poi_count(pointers) * votes"]
        ARRAY_MULT["Array Multiplier<br/>array_score"]
        FINAL["Final Score<br/>base * votes * array_mult"]
    end
    
    subgraph "Validation Flags"
        VALID_ARRAY["has_valid_array<br/>30% valid array pointers"]
        CONFIDENCE["Confidence Level<br/>Statistical Analysis"]
    end
    
    VOTES --> BASE_SCORE
    POINTERS --> BASE_SCORE
    ARRAYS --> ARRAY_MULT
    
    BASE_SCORE --> FINAL
    ARRAY_MULT --> FINAL
    
    ARRAYS --> VALID_ARRAY
    FINAL --> CONFIDENCE
```

**Scoring Factors:**

1. **Initial Votes**: Count of POI references supporting this base address
2. **Pointer Density**: Number of valid pointers found when applying this base address
3. **Array Coherence**: Presence of arrays with high percentage of valid pointers
4. **Statistical Weight**: Composite score combining all factors

**Score Formula:**
```
final_score = pointer_count × initial_votes × array_score
```

Sources: [src/binbloom.c:1021-1075](), [src/binbloom.c:1026-1060]()

## Memory Management and Optimization

The system includes sophisticated memory management to handle large firmware files:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Address Tree Filtering** | Prevent memory exhaustion | `addrtree_filter()` removes low-vote candidates |
| **Chunk-based Processing** | Progress tracking optimization | Process data in calculated chunk sizes |
| **Candidate Limiting** | Computational efficiency | Limit candidates to top 30 for deep analysis |
| **Memory Monitoring** | Resource management | Check `MAX_MEM_AMOUNT` threshold |

```mermaid
graph LR
    subgraph "Memory Pressure Detection"
        SIZE_CHECK["addrtree_get_memsize()"]
        THRESHOLD["MAX_MEM_AMOUNT<br/>Limit Check"]
    end
    
    subgraph "Memory Reduction"
        MAX_VOTE["addrtree_max_vote()"]
        FILTER["addrtree_filter()<br/>Remove Low Votes"]
    end
    
    subgraph "Candidate Management"
        VOTE_CALC["Vote Threshold<br/>max_votes/2"]
        KEEP_COUNT["Candidate Retention<br/>g_bm_kept"]
    end
    
    SIZE_CHECK --> THRESHOLD
    THRESHOLD --> |"Exceeds"| MAX_VOTE
    MAX_VOTE --> VOTE_CALC
    VOTE_CALC --> FILTER
    FILTER --> KEEP_COUNT
```

Sources: [src/binbloom.c:1171-1181](), [src/binbloom.c:1226-1250]()

## Integration with Other Components

The base address discovery system integrates with several other binbloom components:

```mermaid
graph TB
    subgraph "Input Processing"
        CLI["Command Line Interface<br/>main()"]
        FILE_IO["File Reading<br/>fopen/fread"]
        ENTROPY["Memory Analysis<br/>memory_analyze()"]
    end
    
    subgraph "Core Analysis"
        BASE_DISC["Base Address Discovery<br/>find_base_address()"]
        ENDIAN_DET["Endianness Detection<br/>detect_endianness()"]
        POI_SYS["POI Analysis<br/>index_poi()"]
    end
    
    subgraph "Supporting Systems"
        ADDR_TREE["Address Tree<br/>addrtree functions"]
        HELPERS["Helper Utilities<br/>read_pointer()"]
        PROGRESS["Progress Reporting<br/>progress_bar()"]
    end
    
    CLI --> BASE_DISC
    FILE_IO --> BASE_DISC
    ENTROPY --> BASE_DISC
    
    BASE_DISC --> ENDIAN_DET
    BASE_DISC --> POI_SYS
    BASE_DISC --> ADDR_TREE
    BASE_DISC --> HELPERS
    BASE_DISC --> PROGRESS
```

**Component Dependencies:**

- **Address Tree**: Efficient storage and filtering of candidate addresses
- **POI System**: Identification of strings, arrays, and functions for analysis
- **Helper Utilities**: Architecture-specific pointer reading and validation
- **Progress Reporting**: User feedback during long-running analysis
- **Memory Analysis**: Entropy-based region classification

Sources: [src/binbloom.c:1937-2150](), [src/binbloom.c:10-16]()

---

# Page: UDS Database Analysis

# UDS Database Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [man/binbloom.1](man/binbloom.1)
- [src/binbloom.c](src/binbloom.c)

</details>



## Purpose and Scope

The UDS Database Analysis system identifies Unified Diagnostic Services (UDS) databases within automotive firmware files when a base address is known. This analysis is triggered when binbloom is invoked with the `-b` (base address) option, shifting the tool from base address discovery mode to coherent data analysis mode.

This system searches for structured arrays containing valid UDS Request Identifiers (RIDs) and generates C structure declarations for identified databases. For base address discovery functionality, see [Base Address Discovery](#2.2). For general point of interest classification, see [Point of Interest Analysis](#2.5).

## UDS Detection Pipeline

The UDS analysis follows a multi-stage pipeline that builds upon point of interest detection to identify structured automotive diagnostic databases:

```mermaid
graph TD
    A["find_coherent_data()"] --> B["memory_analyze()"]
    B --> C["index_poi_strings()"]
    C --> D["index_poi_pointers()"]
    D --> E["Filter String Pointers"]
    E --> F["Filter Function/Data Pointers"]
    F --> G["index_poi_pointer_arrays()"]
    G --> H["index_poi_structure_arrays()"]
    H --> I["identify_uds()"]
    I --> J["Output UDS Database Location"]
    I --> K["structure_disp_declaration()"]
    
    style A fill:#ffcccc
    style I fill:#ffcccc
```

**UDS Analysis Pipeline**

The pipeline begins when `find_coherent_data()` is called with a known base address, proceeding through memory analysis, point of interest indexing, structure detection, and finally UDS database identification.

Sources: [src/binbloom.c:1737-1899]()

## Structure Array Detection

UDS databases are identified by first locating arrays of structures with consistent patterns. The `index_poi_structure_arrays()` function implements a pattern-matching algorithm that searches for repetitive structure layouts:

```mermaid
graph LR
    A["POI Pointers List"] --> B["Pattern Analysis Loop"]
    B --> C["Test Structure Sizes<br/>2 to MAX_STRUCT_MEMBERS"]
    C --> D["Count Consecutive Matches"]
    D --> E["Keep Best Pattern<br/>opt_count > 3"]
    E --> F["structure_create_signature()"]
    F --> G["poi_add_structure_array()"]
    
    H["Structure Signature"] --> I["Field Type Classification<br/>POI_STRING_POINTER<br/>POI_FUNCTION_POINTER<br/>POI_GENERIC_POINTER"]
```

**Structure Array Detection Algorithm**

The algorithm tests different structure member counts and identifies the pattern that produces the longest chain of consecutive matches. Structures with more than 3 consecutive instances and at least 2 members are considered valid candidates.

Sources: [src/binbloom.c:467-599](), [src/binbloom.c:385-456]()

## UDS RID Validation

The core UDS detection logic relies on validating Request Identifier (RID) values found within structure arrays. The `is_valid_uds_rid()` function contains hardcoded automotive diagnostic service identifiers:

```mermaid
graph TD
    A["UDS RID Validation"] --> B["Core Services<br/>0x10, 0x11, 0x14, 0x19"]
    A --> C["Security Services<br/>0x27-0x29"]
    A --> D["Diagnostic Services<br/>0x3E"]
    A --> E["Response Services<br/>0x83-0x87"]
    A --> F["Data Services<br/>0x22-0x24, 0x2A, 0x2C"]
    A --> G["Control Services<br/>0x2E, 0x2F, 0x31"]
    A --> H["Routine Services<br/>0x34-0x38"]
    
    I["identify_uds()"] --> J["Scan Structure Members"]
    J --> K["Count Valid RIDs"]
    K --> L["Track Longest Sequence"]
    L --> M["best_udsdb_size"]
```

**UDS RID Categories and Detection Logic**

The validation covers standard automotive diagnostic services including session control, security access, communication control, and data transmission services.

Sources: [src/binbloom.c:608-626](), [src/binbloom.c:639-739]()

## UDS Database Identification

The `identify_uds()` function scans identified structure arrays to locate the member offset containing the highest concentration of valid UDS RIDs:

```mermaid
graph LR
    A["Structure Array"] --> B["Scan Member Offsets<br/>0 to nb_members"]
    B --> C["Test Each Array Item"]
    C --> D["Validate RID at Offset"]
    D --> E["Track Unique RIDs<br/>udsdb[256]"]
    E --> F["Update Best Match<br/>best_udsdb_size"]
    F --> G["Output Database Location"]
    
    H["Structure Signature"] --> I["Generate C Declaration<br/>structure_disp_declaration()"]
    I --> J["Field Type Mapping<br/>char *psz_field_N<br/>void *p_field_N<br/>code *p_field_N"]
```

**UDS Database Location and Structure Generation**

The algorithm identifies the structure member offset with the most diverse set of valid UDS RIDs and generates corresponding C structure declarations with appropriate field types.

Sources: [src/binbloom.c:639-739](), [src/binbloom.c:329-373]()

## Structure Declaration Generation

The system generates C structure declarations for identified UDS databases using the `structure_disp_declaration()` function, which maps POI types to appropriate C data types:

| POI Type | C Declaration | Purpose |
|----------|---------------|---------|
| `POI_STRING_POINTER` | `char *psz_field_N` | String pointer fields |
| `POI_FUNCTION_POINTER` | `code *p_field_N` | Function pointer fields |
| `POI_GENERIC_POINTER` | `void *p_field_N` | Generic pointer fields |
| `POI_DATA_POINTER` | `data *p_field_N` | Data pointer fields |
| `POI_UNINIT_DATA_POINTER` | `var *p_field_N` | Variable pointer fields |
| Default | `uint32_t/uint64_t field_N` | Architecture-sized integers |

The field naming follows a consistent pattern with typed prefixes (`psz_` for strings, `p_` for pointers) to aid in reverse engineering efforts.

Sources: [src/binbloom.c:329-373]()

## Integration with Command Line Interface

UDS analysis is activated through the command line interface when the `-b` (base address) option is provided. This triggers the coherent data analysis path instead of base address discovery:

```mermaid
graph TD
    A["main()"] --> B["Parse -b Option"]
    B --> C["base_address != DEFAULT_BASE_ADDRESS"]
    C --> D["find_coherent_data()"]
    D --> E["UDS Analysis Pipeline"]
    
    F["find_base_address()"] --> G["Base Address Discovery"]
    
    C --> F
    
    H["Command Line Options"] --> I["-a arch<br/>-e endian<br/>-b base_address"]
    I --> J["g_target_arch<br/>g_target_endian<br/>base_address"]
```

**Command Line Integration for UDS Analysis**

The presence of a base address parameter switches binbloom from discovery mode to analysis mode, enabling the UDS detection pipeline.

Sources: [src/binbloom.c:1937-2150](), [src/binbloom.c:2135-2139]()

## Output Format and Results

UDS database identification produces structured output including database location, RID count, and C structure definitions. The output format varies by architecture:

For 64-bit architectures:
```c
Most probable UDS DB is located at @0x1234567890abcdef, found N different UDS RID
Identified structure:
struct {
    uint64_t field_0;
    char *psz_field_1;
    code *p_field_2;
}
```

For 32-bit architectures, addresses are displayed in 8-digit hexadecimal format with corresponding `uint32_t` field types.

The system provides confidence metrics based on the number of unique RID values discovered and the consistency of the structure pattern across array elements.

Sources: [src/binbloom.c:715-738]()

---

# Page: Endianness Detection

# Endianness Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [man/binbloom.1](man/binbloom.1)
- [src/binbloom.c](src/binbloom.c)

</details>



## Purpose and Scope

The endianness detection system automatically determines the byte order (little-endian or big-endian) of firmware binaries when this information is not explicitly provided. This capability is essential for correct interpretation of multi-byte values, particularly pointers, during firmware analysis. For information about base address discovery that follows endianness detection, see [Base Address Discovery](#2.2). For details about the command-line interface that controls endianness settings, see [Command Line Interface](#2.1).

The endianness detection algorithm uses statistical analysis of potential pointer values to determine which byte order interpretation produces more coherent memory address patterns. This automated detection enables binbloom to analyze firmware files without requiring prior knowledge of the target architecture's endianness.

## Algorithm Overview

The endianness detection process operates by extracting potential pointer values from the firmware using both little-endian and big-endian interpretations, then analyzing the distribution of most significant bytes (MSBs) to determine which interpretation produces more clustered address patterns.

```mermaid
flowchart TD
    A["firmware_content"] --> B["extract_le_values()"]
    A --> C["extract_be_values()"]
    
    B --> D["le_candidates_tree"]
    C --> E["be_candidates_tree"]
    
    D --> F["analyze_msb_patterns()"]
    E --> G["analyze_msb_patterns()"]
    
    F --> H["max_le_count"]
    G --> I["max_be_count"]
    
    H --> J{"compare_counts"}
    I --> J
    
    J -->|"max_be > max_le"| K["ENDIAN_BE"]
    J -->|"max_le >= max_be"| L["ENDIAN_LE"]
    
    K --> M["set_pointer_base_be"]
    L --> N["set_pointer_base_le"]
```

Sources: [src/binbloom.c:1443-1622]()

## Core Detection Function

The main endianness detection logic is implemented in the `detect_endianness` function, which returns an `endianness_t` value and sets pointer base and mask parameters.

### Function Signature and Parameters

```c
endianness_t detect_endianness(uint64_t *u64_pointer_base, uint64_t *u64_pointer_mask)
```

The function takes two output parameters:
- `u64_pointer_base`: Set to the detected pointer base address pattern
- `u64_pointer_mask`: Set to the appropriate mask for the detected endianness

Sources: [src/binbloom.c:1443-1444]()

### Statistical Analysis Process

The algorithm performs statistical analysis by building address trees for both endianness interpretations and comparing the clustering of most significant bytes.

```mermaid
flowchart TD
    A["firmware_scan"] --> B["read_pointer(ENDIAN_LE)"]
    A --> C["read_pointer(ENDIAN_BE)"]
    
    B --> D["filter_alignment"]
    C --> E["filter_alignment"]
    
    D --> F["addrtree_register_address(le_tree)"]
    E --> G["addrtree_register_address(be_tree)"]
    
    F --> H["periodic_memory_cleanup"]
    G --> I["periodic_memory_cleanup"]
    
    H --> J["compute_msb_distribution"]
    I --> K["compute_msb_distribution"]
    
    J --> L["max_le_votes"]
    K --> M["max_be_votes"]
    
    L --> N["endianness_decision"]
    M --> N
```

Sources: [src/binbloom.c:1465-1499]()

## Memory Management and Optimization

The detection algorithm includes sophisticated memory management to handle large firmware files without excessive memory consumption.

### Address Tree Management

The system uses `addrtree_node_t` structures to efficiently store and count address patterns while managing memory usage through periodic filtering.

```mermaid
graph TB
    A["p_candidates_le"] --> B["addrtree_node_alloc()"]
    C["p_candidates_be"] --> D["addrtree_node_alloc()"]
    
    B --> E["register_masked_addresses"]
    D --> F["register_masked_addresses"]
    
    E --> G["periodic_cleanup_check"]
    F --> H["periodic_cleanup_check"]
    
    G --> I["addrtree_max_vote()"]
    H --> J["addrtree_max_vote()"]
    
    I --> K["addrtree_filter(max/2)"]
    J --> L["addrtree_filter(max/2)"]
    
    K --> M["memory_size_reduction"]
    L --> N["memory_size_reduction"]
```

Sources: [src/binbloom.c:1466-1496]()

### Chunk-Based Processing

The algorithm processes firmware in chunks to provide progress feedback and optimize memory usage patterns.

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `chunk_size` | `g_content_size / 100` | Progress bar updates |
| `cleanup_interval` | `0x10000` iterations | Memory tree filtering |
| `filter_threshold` | `max_votes / 2` | Address tree pruning |

Sources: [src/binbloom.c:1456-1459](), [src/binbloom.c:1488-1496]()

## MSB Pattern Analysis

The core insight of the algorithm is that correct endianness interpretation will produce more clustered most significant byte patterns in valid pointer addresses.

### Architecture-Specific Processing

The analysis adapts to different target architectures by adjusting the MSB extraction process.

```mermaid
flowchart TD
    A["address_tree_roots"] --> B{"g_target_arch"}
    
    B -->|"ARCH_32"| C["skip_first_4_bytes"]
    B -->|"ARCH_64"| D["use_full_tree"]
    
    C --> E["p_candidates_le_adjusted"]
    D --> F["p_candidates_le_original"]
    
    E --> G["extract_msb_bytes(2)"]
    F --> H["extract_msb_bytes(4)"]
    
    G --> I["compute_pattern_votes"]
    H --> J["compute_pattern_votes"]
    
    I --> K["determine_strongest_pattern"]
    J --> L["determine_strongest_pattern"]
```

Sources: [src/binbloom.c:1511-1518]()

### Pattern Extraction Logic

The algorithm extracts the most significant bytes by traversing the address tree structure and finding the byte values with the highest vote counts.

```c
// MSB extraction for each endianness
for (i = 0; i < get_arch_pointer_size(g_target_arch)/2; i++) {
    // Find byte with maximum votes at this level
    for (j = 0; j < 256; j++) {
        if (p_zap->subs[j] != NULL) {
            m = addrtree_max_vote(p_zap->subs[j]);
            if (m > n) {
                msb_le = j;  // or msb_be for BE processing
                n = m;
            }
        }
    }
    // Build up the pointer base pattern
    le_ptr_base = (le_ptr_base << 8) | msb_le;
    p_zap = p_zap->subs[msb_le];
}
```

Sources: [src/binbloom.c:1544-1587]()

## Integration with Base Address Discovery

The endianness detection function is called early in the base address discovery process and its results determine how subsequent pointer analysis is performed.

### Calling Context

```mermaid
sequenceDiagram
    participant M as main()
    participant F as find_base_address()
    participant D as detect_endianness()
    participant C as compute_candidates()
    
    M->>F: firmware_filename
    F->>F: memory_analyze()
    
    alt g_target_endian == ENDIAN_UNKNOWN
        F->>D: detect_endianness(&g_ptr_base, &g_ptr_mask)
        D-->>F: detected_endianness
    else
        F->>F: use_provided_endianness
    end
    
    F->>F: set g_target_endian
    F->>C: index_poi() and compute_candidates()
    C-->>F: base_address_candidates
```

Sources: [src/binbloom.c:1688-1692](), [src/binbloom.c:1680-1697]()

### Global State Management

The detection results are stored in global variables that influence subsequent analysis phases.

| Global Variable | Type | Purpose |
|----------------|------|---------|
| `g_target_endian` | `endianness_t` | Selected endianness for analysis |
| `g_ptr_base` | `uint64_t` | Detected pointer base pattern |
| `g_ptr_mask` | `uint64_t` | Mask for pointer validation |

Sources: [src/binbloom.c:55](), [src/binbloom.c:67-68]()

## Error Handling and Fallbacks

The system includes robust error handling for cases where endianness cannot be reliably determined.

### Detection Confidence

The algorithm provides implicit confidence indication through the vote count differential between little-endian and big-endian interpretations.

```mermaid
graph TD
    A["max_le_count"] --> C{"confidence_check"}
    B["max_be_count"] --> C
    
    C -->|"significant_difference"| D["HIGH_CONFIDENCE"]
    C -->|"marginal_difference"| E["LOW_CONFIDENCE"]
    
    D --> F["proceed_with_detection"]
    E --> G["use_detected_but_warn"]
    
    F --> H["normal_processing"]
    G --> I["cautious_processing"]
```

### Fallback Behavior

When endianness cannot be determined, the system reports the failure and terminates the analysis process.

```c
if (g_target_endian != ENDIAN_UNKNOWN) {
    printf("[i] Endianness is %s\r\n", (g_target_endian==ENDIAN_LE)?"LE":"BE");
    // Continue with analysis
} else {
    printf("[!] Unable to detect endianness :X\r\n");
    // Terminate analysis
}
```

Sources: [src/binbloom.c:1694-1720]()

---

# Page: Point of Interest Analysis

# Point of Interest Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [man/binbloom.1](man/binbloom.1)
- [src/binbloom.c](src/binbloom.c)

</details>



Point of Interest (POI) Analysis is the core data classification system in binbloom that identifies and categorizes meaningful data structures within firmware binaries. This system detects strings, pointers, arrays, and complex structures to enable base address discovery and UDS database identification.

For base address discovery algorithms that utilize POI analysis results, see [Base Address Discovery](#2.2). For UDS-specific structure analysis, see [UDS Database Analysis](#2.3).

## Overview and Architecture

The POI analysis system operates through a multi-stage pipeline that progressively identifies and classifies data structures of increasing complexity. The system uses heuristics based on target architecture characteristics, endianness, and memory layout patterns to distinguish between code, data, and structural elements.

### POI Classification System

```mermaid
graph TB
    subgraph "POI Types"
        A[POI_STRING] --> B["Text Strings"]
        C[POI_FUNCTION_POINTER] --> D["Code Pointers"]
        E[POI_GENERIC_POINTER] --> F["Data Pointers"]
        G[POI_ARRAY] --> H["Value Arrays"]
        I[POI_ARRAY_POINTER] --> J["Pointer Arrays"]
        K[POI_STRING_POINTER] --> L["String Pointers"]
        M[POI_DATA_POINTER] --> N["Initialized Data"]
        O[POI_UNINIT_DATA_POINTER] --> P["Uninitialized Data"]
        Q[POI_STRUCTURE_POINTER] --> R["Structure Pointers"]
        S[POI_POINTER_POINTER] --> T["Indirect Pointers"]
    end
    
    subgraph "Analysis Pipeline"
        U["index_poi_strings()"] --> A
        V["index_poi_pointers()"] --> C
        V --> E
        W["index_poi()"] --> G
        X["index_poi_pointer_arrays()"] --> I
        Y["index_poi_structure_arrays()"] --> Q
    end
    
    U --> V
    V --> W
    W --> X
    X --> Y
```

Sources: [src/binbloom.c:119-174](), [src/binbloom.c:183-241](), [src/binbloom.c:833-899]()

## String Detection and Indexing

The string detection system identifies printable ASCII text sequences within the firmware binary. This forms the foundation for pointer analysis since strings are common targets for pointer references.

### String Indexing Algorithm

The `index_poi_strings()` function scans the firmware content byte-by-byte to identify sequences of printable ASCII characters that meet minimum length requirements.

```mermaid
graph LR
    A["Binary Content"] --> B["Byte Scanner"]
    B --> C{"isprint(byte)?"}
    C -->|Yes| D["Increment Counter"]
    C -->|No| E{"Length >= MIN_SIZE?"}
    D --> F["Continue String"]
    E -->|Yes| G["Add POI_STRING"]
    E -->|No| H["Discard Sequence"]
    F --> I["Next Byte"]
    G --> I
    H --> I
    I --> B
```

**Key Parameters:**
- `STR_MIN_SIZE`: Minimum string length threshold
- Progress tracking via `g_chunk_size` for user feedback
- Offset and length tracking for each identified string

Sources: [src/binbloom.c:119-174]()

## Pointer Analysis and Classification

The pointer analysis system identifies potential memory references and classifies them based on their target memory regions and architectural constraints.

### Pointer Detection Logic

```mermaid
graph TD
    A["Read Pointer Value"] --> B{"Aligned?"}
    B -->|No| C["Skip"]
    B -->|Yes| D{"ASCII Pointer?"}
    D -->|Yes| C
    D -->|No| E{"Valid Range?"}
    E -->|No| C
    E -->|Yes| F["Determine Target Type"]
    F --> G{"REGION_CODE?"}
    F --> H{"REGION_INIT_DATA?"}
    F --> I{"REGION_UNINIT_DATA?"}
    G -->|Yes| J["POI_FUNCTION_POINTER"]
    H -->|Yes| K["POI_DATA_POINTER"]
    I -->|Yes| L["POI_UNINIT_DATA_POINTER"]
    F --> M["POI_GENERIC_POINTER"]
```

**Classification Criteria:**
- **Function Pointers**: Point to code regions (`REGION_CODE`)
- **Data Pointers**: Point to initialized data (`REGION_INIT_DATA`)
- **Variable Pointers**: Point to uninitialized data (`REGION_UNINIT_DATA`)
- **Generic Pointers**: Valid address range but unknown target type

Sources: [src/binbloom.c:183-241](), [src/binbloom.c:1824-1862]()

### Symbol-Based Pointer Resolution

When a functions file is provided via the `-f` option, the system can resolve pointers to known function addresses:

```mermaid
graph LR
    A["Pointer Value"] --> B["Check Symbol List"]
    B --> C{"Matches Function?"}
    C -->|Yes| D["POI_FUNCTION_POINTER"]
    C -->|No| E["Standard Classification"]
```

Sources: [src/binbloom.c:196-209]()

## Array Detection Systems

The POI analysis includes two distinct array detection mechanisms for identifying different types of repetitive data structures.

### Value Array Detection

The `index_poi()` function identifies arrays of similar consecutive values by detecting sequences where adjacent values differ by less than a threshold.

```mermaid
graph TD
    A["Start Scan"] --> B["Read Value"]
    B --> C{"In Array?"}
    C -->|No| D{"Valid Value?"}
    C -->|Yes| E{"Delta < 0x1000?"}
    D -->|Yes| F["Start Array"]
    D -->|No| G["Next Position"]
    E -->|Yes| H["Continue Array"]
    E -->|No| I{"Count > 8?"}
    F --> H
    H --> J["Increment Count"]
    I -->|Yes| K["Add POI_ARRAY"]
    I -->|No| L["Discard"]
    J --> M["Next Position"]
    K --> M
    L --> M
    M --> B
```

**Detection Parameters:**
- Maximum delta between consecutive values: `0x1000`
- Minimum array length: `8` elements
- Excludes null and all-ones values

Sources: [src/binbloom.c:848-899]()

### Pointer Array Detection

The `index_poi_pointer_arrays()` function identifies arrays of consecutive pointers of the same type.

**Algorithm:**
1. Iterate through identified pointers in sequence
2. Check for consecutive offsets separated by pointer size
3. Verify pointer types match
4. Require minimum 4 consecutive pointers for array classification

Sources: [src/binbloom.c:253-320]()

## Structure Array Analysis

The structure array analysis system identifies repeating data structures by detecting patterns in pointer placement and creating structural signatures.

### Structure Detection Algorithm

```mermaid
graph TD
    A["Pointer List"] --> B["For Each Pointer"]
    B --> C["Test Structure Sizes"]
    C --> D["Count Consecutive Matches"]
    D --> E{"Pattern Length?"}
    E -->|< 4| F["Next Pointer"]
    E -->|>= 4| G["Create Signature"]
    G --> H["Register Structure Array"]
    H --> I["Update Min Offset"]
    F --> J["Next Structure Size"]
    J --> C
    I --> F
```

**Structure Signature Creation:**

The `structure_create_signature()` function analyzes each structure member to determine its type:

```mermaid
graph LR
    A["Structure Member"] --> B["Read Value"]
    B --> C{"Points to Pointer?"}
    B --> D{"Points to String?"}
    B --> E{"Special Value?"}
    C -->|Yes| F["POI_POINTER_POINTER"]
    D -->|Yes| G["POI_STRING_POINTER"]
    E -->|Yes| H["POI_NULLPTR_OR_VALUE"]
    C -->|No| I["Member is Pointer?"]
    I -->|Yes| J["Use Pointer Type"]
    I -->|No| K["POI_UNKNOWN"]
```

**Special Values:**
- `0x00000000`: Null pointer
- `0xFFFFFFFF`: 32-bit all-ones
- `0xFFFFFFFFFFFFFFFF`: 64-bit all-ones

Sources: [src/binbloom.c:467-599](), [src/binbloom.c:385-456]()

### Structure Declaration Generation

The system can generate C-style structure declarations based on identified signatures:

| POI Type | C Declaration |
|----------|---------------|
| `POI_STRING_POINTER` | `char *psz_field_N;` |
| `POI_FUNCTION_POINTER` | `code *p_field_N;` |
| `POI_DATA_POINTER` | `data *p_field_N;` |
| `POI_GENERIC_POINTER` | `void *p_field_N;` |
| `POI_UNINIT_DATA_POINTER` | `var *p_field_N;` |
| Unknown | `uint32_t/uint64_t field_N;` |

Sources: [src/binbloom.c:329-373]()

## Integration with Analysis Pipeline

The POI analysis system integrates with other binbloom components through well-defined interfaces:

### Base Address Discovery Integration

```mermaid
graph LR
    A["POI Analysis"] --> B["compute_candidates()"]
    B --> C["Address Tree Building"]
    C --> D["parallel_refine_candidates()"]
    D --> E["Score Calculation"]
    E --> F["Best Match Selection"]
```

**Scoring Factors:**
- Number of valid pointers found
- Presence of valid pointer arrays
- Cross-references between POI types
- Architectural alignment requirements

Sources: [src/binbloom.c:1100-1419](), [src/binbloom.c:999-1091]()

### UDS Database Detection Integration

The structure arrays identified by POI analysis serve as input for UDS database detection:

```mermaid
graph TD
    A["Structure Arrays"] --> B["identify_uds()"]
    B --> C["Scan Structure Members"]
    C --> D{"Valid UDS RID?"}
    D -->|Yes| E["Build RID Database"]
    D -->|No| F["Next Member"]
    E --> G["Find Longest Sequence"]
    G --> H["Report UDS Database"]
```

Sources: [src/binbloom.c:639-739]()

## Performance and Memory Management

The POI analysis system includes several optimizations for handling large firmware files:

**Progress Tracking:**
- Chunk-based progress updates via `g_chunk_size`
- Real-time feedback through `progress_bar()` calls

**Memory Optimization:**
- Address tree filtering when memory usage exceeds `MAX_MEM_AMOUNT`
- Lazy evaluation of structure signatures
- Efficient linked list management for POI storage

**Parallel Processing:**
- Multi-threaded candidate refinement
- Thread-safe POI list operations
- Configurable thread count via `-t` option

Sources: [src/binbloom.c:102-110](), [src/binbloom.c:1172-1181](), [src/binbloom.c:1264-1312]()

---

# Page: Supporting Components

# Supporting Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.ac](configure.ac)
- [src/addrtree.c](src/addrtree.c)
- [src/helpers.c](src/helpers.c)
- [src/helpers.h](src/helpers.h)

</details>



This page documents the utility libraries and supporting data structures that provide foundational capabilities to the binbloom firmware analysis tool. These components handle low-level operations including data processing, candidate address storage, user interface feedback, and cross-platform compatibility.

For information about the main analysis algorithms that use these components, see [Core Application](#2). For build system details, see [Build System](#4.1).

## Overview

The supporting components consist of three main subsystems that work together to enable binbloom's core functionality:

```mermaid
graph TB
    subgraph "Core Application Layer"
        A[binbloom_main]
        B[find_base_address]
        C[find_coherent_data]
    end
    
    subgraph "Supporting Components"
        D[helpers_utilities]
        E[addrtree_system]
        F[progress_reporting]
        G[cross_platform_layer]
    end
    
    subgraph "System Dependencies"
        H[libm]
        I[libpthread]
        J[terminal_interface]
    end
    
    A --> D
    B --> D
    B --> E
    C --> D
    C --> E
    A --> F
    B --> F
    C --> F
    D --> G
    F --> G
    
    D --> H
    F --> I
    F --> J
    E --> H
    
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
```

**Supporting Components Architecture**

*Sources: [src/helpers.c:1-224](), [src/addrtree.c:1-278](), [configure.ac:9-11]()*

## Helper Utilities Subsystem

The helper utilities provide essential data processing functions used throughout binbloom's analysis algorithms. These functions handle binary data manipulation, statistical analysis, and architecture-specific operations.

### Data Processing Functions

| Function | Purpose | Architecture Support |
|----------|---------|---------------------|
| `read_pointer` | Read pointer values from binary data | 32-bit and 64-bit |
| `is_ascii_ptr` | Check if address contains ASCII characters | 32-bit and 64-bit |
| `get_arch_pointer_size` | Get pointer size for architecture | 32-bit and 64-bit |
| `entropy` | Calculate Shannon entropy of data | Architecture-independent |

```mermaid
graph LR
    subgraph "Binary Data Input"
        A[firmware_content]
        B[offset_position]
        C[arch_type]
        D[endianness_type]
    end
    
    subgraph "Helper Functions"
        E[read_pointer]
        F[is_ascii_ptr]
        G[get_arch_pointer_size]
        H[entropy]
        I[makehist]
    end
    
    subgraph "Analysis Output"
        J[pointer_values]
        K[ascii_classification]
        L[statistical_measures]
    end
    
    A --> E
    B --> E
    C --> E
    C --> F
    C --> G
    D --> E
    E --> J
    F --> K
    H --> L
    I --> H
    
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

**Helper Functions Data Flow**

The `read_pointer` function [src/helpers.c:60-87]() handles both 32-bit and 64-bit architectures with proper endianness conversion using the `BSWAP32` and `BSWAP64` macros. The `is_ascii_ptr` function [src/helpers.c:13-37]() validates whether pointer values contain only printable ASCII characters, which is useful for identifying string tables and data structures.

*Sources: [src/helpers.c:60-87](), [src/helpers.c:13-37](), [src/helpers.c:46-49]()*

### Statistical Analysis Functions

The entropy calculation system provides statistical measures for analyzing data randomness and structure:

```mermaid
graph TB
    subgraph "Entropy Calculation Pipeline"
        A[input_data]
        B[makehist]
        C[histogram_256]
        D[lookup_table]
        E[entropy]
        F[shannon_entropy_result]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
```

**Shannon Entropy Calculation System**

The `makehist` function [src/helpers.c:98-111]() builds a histogram of byte frequencies, while `entropy` [src/helpers.c:119-153]() computes the Shannon entropy using the formula H = -Σ(p_i * log2(p_i)). The result is normalized by dividing by 8.0 to provide a measure between 0 and 1.

*Sources: [src/helpers.c:98-111](), [src/helpers.c:119-153]()*

## Address Tree Management Subsystem

The address tree system provides an efficient data structure for storing and analyzing candidate base addresses discovered during firmware analysis. It uses a tree structure where each level represents one byte of the address.

### Address Tree Structure

```mermaid
graph TB
    subgraph "Address Tree Node Structure"
        A[addrtree_node_t]
        B[leaf_flag]
        C[votes_count]
        D[nb_nodes_count]
        E[subs_array_256]
    end
    
    subgraph "Core Operations"
        F[addrtree_node_alloc]
        G[addrtree_register_address]
        H[addrtree_filter]
        I[addrtree_browse]
        J[addrtree_node_free]
    end
    
    subgraph "Statistics Functions"
        K[addrtree_max_vote]
        L[addrtree_sum_vote]
        M[addrtree_avg_vote]
        N[addrtree_count_nodes]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    F --> A
    G --> A
    H --> A
    I --> A
    J --> A
    A --> K
    A --> L
    A --> M
    A --> N
    
    style A fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
```

**Address Tree Component Structure**

Each `addrtree_node_t` contains a `subs` array with 256 pointers representing possible byte values [src/addrtree.c:18-19](). The `votes` field tracks how many times an address path has been seen, enabling statistical confidence scoring.

*Sources: [src/addrtree.c:8-24](), [src/addrtree.c:59-84]()*

### Address Registration and Filtering

The address tree supports efficient registration and filtering operations:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Registration | `addrtree_register_address` | Add candidate addresses to tree |
| Filtering | `addrtree_filter` | Remove low-confidence candidates |
| Statistics | `addrtree_max_vote`, `addrtree_sum_vote` | Calculate vote statistics |
| Traversal | `addrtree_browse` | Walk tree with callback function |

The `addrtree_register_address` function [src/addrtree.c:59-84]() processes addresses byte by byte from most significant to least significant, creating tree paths and incrementing vote counts for existing paths. The `addrtree_filter` function [src/addrtree.c:165-210]() removes nodes below a specified vote threshold to eliminate low-confidence candidates.

*Sources: [src/addrtree.c:59-84](), [src/addrtree.c:165-210]()*

## Progress Reporting and UI Subsystem

The progress reporting system provides thread-safe user interface feedback during long-running analysis operations. It includes terminal size detection and adaptive progress bar rendering.

### Progress Bar Implementation

```mermaid
graph LR
    subgraph "Progress System Components"
        A[progress_bar]
        B[progress_bar_done]
        C[io_lock_mutex]
        D[terminal_detection]
    end
    
    subgraph "Terminal Interface"
        E[TIOCGWINSZ]
        F[winsize_struct]
        G[stdout_output]
    end
    
    subgraph "Thread Safety"
        H[pthread_mutex_lock]
        I[pthread_mutex_unlock]
        J[PTHREAD_MUTEX_INITIALIZER]
    end
    
    A --> C
    A --> D
    A --> E
    B --> C
    C --> H
    C --> I
    C --> J
    D --> F
    A --> G
    B --> G
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

**Progress Reporting System Architecture**

The `progress_bar` function [src/helpers.c:163-198]() uses `ioctl(STDOUT_FILENO, TIOCGWINSZ, &w)` to detect terminal dimensions and adapts the progress bar width accordingly. When terminal width is less than 40 characters, it displays a compact format without the visual bar.

The global `io_lock` mutex [src/helpers.c:3]() ensures thread-safe output when multiple analysis threads are running in parallel. The `progress_bar_done` function [src/helpers.c:205-223]() clears the progress bar by overwriting the entire line with spaces.

*Sources: [src/helpers.c:163-198](), [src/helpers.c:205-223](), [src/helpers.c:3]()*

## Cross-Platform Compatibility Layer

The helpers header provides extensive cross-platform support for byte swapping operations and endianness detection across different operating systems and architectures.

### Byte Swapping Macros

The system detects available byte swapping implementations at compile time and provides unified `BSWAP32` and `BSWAP64` macros:

| Platform | Header | Macros |
|----------|--------|--------|
| Linux (GNU) | `byteswap.h` | `bswap_32`, `bswap_64` |
| OS X | `libkern/OSByteOrder.h` | `OSSwapInt32`, `OSSwapInt64` |
| FreeBSD | `sys/endian.h` | `bswap32`, `bswap64` |
| Solaris | `sys/byteorder.h` | `BSWAP_32`, `BSWAP_64` |
| Fallback | Manual implementation | Bit shifting operations |

The fallback implementation [src/helpers.h:77-88]() provides portable byte swapping using bit shifting and masking operations when platform-specific functions are unavailable.

*Sources: [src/helpers.h:47-91](), [configure.ac:14]()*

### Build System Integration

The autotools configuration detects platform capabilities and generates appropriate preprocessor definitions:

```mermaid
graph TB
    subgraph "Configure Detection"
        A[configure_ac]
        B[AC_CHECK_HEADERS]
        C[platform_headers]
    end
    
    subgraph "Generated Config"
        D[config_h]
        E[HAVE_BYTESWAP_H]
        F[HAVE_SYS_ENDIAN_H]
        G[HAVE_MACHINE_ENDIAN_H]
    end
    
    subgraph "Compile Time Selection"
        H[ifdef_blocks]
        I[BSWAP32_macro]
        J[BSWAP64_macro]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    E --> H
    F --> H
    G --> H
    H --> I
    H --> J
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
```

**Cross-Platform Build Configuration**

The `configure.ac` script [configure.ac:14]() checks for platform-specific headers including `byteswap.h`, `sys/endian.h`, `machine/endian.h`, `sys/byteorder.h`, and `sys/isa_defs.h`. These checks generate `HAVE_*` preprocessor definitions that control compilation of the appropriate byte swapping implementations.

*Sources: [configure.ac:14](), [src/helpers.h:47-91]()*

---

# Page: Helper Utilities

# Helper Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.ac](configure.ac)
- [src/helpers.c](src/helpers.c)
- [src/helpers.h](src/helpers.h)

</details>



This document covers the helper utility functions and cross-platform compatibility layer that provide foundational support services to the binbloom analysis engine. The helper utilities handle data processing, statistical analysis, user interface components, and platform abstraction.

For information about the core analysis algorithms that use these utilities, see [Core Application](#2). For details about the build system that enables cross-platform compilation, see [Build System](#4.1).

## Purpose and Scope

The helper utilities provide essential support functions for:
- Cross-platform byte order handling and data type operations
- Statistical analysis including entropy calculation and histogram generation  
- Pointer reading and architecture-specific data processing
- Thread-safe progress reporting and user interface components
- ASCII validation and data classification utilities

These utilities are designed to be platform-agnostic and support both 32-bit and 64-bit architectures with big-endian and little-endian byte orders.

## Cross-Platform Compatibility System

The helper utilities implement a comprehensive cross-platform compatibility layer that abstracts platform differences in byte ordering and system headers.

### Byte Order Handling

The system provides unified byte-swapping macros that work across different operating systems and architectures:

```mermaid
graph TB
    subgraph "Platform Detection"
        A[autotools_configure] --> B["HAVE_BYTESWAP_H"]
        A --> C["HAVE_LIBKERN_OSBYTEORDER_H"] 
        A --> D["HAVE_SYS_ENDIAN_H"]
        A --> E["HAVE_SYS_BYTEORDER_H"]
    end
    
    subgraph "Macro Resolution"
        B --> F["bswap_32/bswap_64"]
        C --> G["OSSwapInt32/OSSwapInt64"]
        D --> H["bswap32/bswap64"]
        E --> I["BSWAP_32/BSWAP_64"]
        J["fallback"] --> K["manual_bit_shifting"]
    end
    
    subgraph "Unified Interface"
        F --> L["BSWAP32"]
        G --> L
        H --> L  
        I --> L
        K --> L
        F --> M["BSWAP64"]
        G --> M
        H --> M
        I --> M
        K --> M
    end
    
    subgraph "Usage"
        L --> N["read_pointer"]
        M --> N
    end
```

The byte-swapping implementation automatically detects the available platform-specific functions and provides fallback implementations when native functions are not available.

**Sources:** [src/helpers.h:47-91](), [configure.ac:14]()

### System Header Management

The compatibility layer conditionally includes platform-specific headers based on autotools detection:

| Platform | Headers | Purpose |
|----------|---------|---------|
| Linux | `byteswap.h` | GNU byte-swapping functions |
| macOS | `libkern/OSByteOrder.h` | OS X byte order utilities |
| FreeBSD | `sys/endian.h` | BSD endianness definitions |
| Solaris | `sys/byteorder.h`, `sys/isa_defs.h` | Solaris byte order macros |

**Sources:** [src/helpers.h:48-58](), [configure.ac:14]()

## Data Processing Utilities

The helper utilities provide essential data processing functions for firmware analysis.

### Pointer Reading and Architecture Support

The `read_pointer()` function handles architecture-specific pointer reading with endianness conversion:

```mermaid
graph LR
    subgraph "Input Parameters"
        A["arch_t_arch"]
        B["endianness_t_endian"] 
        C["unsigned_char_content"]
        D["unsigned_int_offset"]
    end
    
    subgraph "Architecture Handling"
        E["ARCH_32"] --> F["read_32bit_value"]
        G["ARCH_64"] --> H["read_64bit_value"]
    end
    
    subgraph "Endianness Processing"
        F --> I["ENDIAN_BE_check"]
        H --> I
        I --> J["BSWAP32"]
        I --> K["BSWAP64"] 
        I --> L["no_conversion"]
    end
    
    subgraph "Output"
        J --> M["uint64_t_result"]
        K --> M
        L --> M
    end
    
    A --> E
    A --> G
    B --> I
    C --> F
    C --> H
    D --> F
    D --> H
```

The function supports both 32-bit and 64-bit architectures and automatically handles byte-order conversion based on the target endianness.

**Sources:** [src/helpers.c:60-87]()

### ASCII Validation

The `is_ascii_ptr()` function validates whether a pointer value contains only printable ASCII characters:

- Checks each byte of the pointer value (4 bytes for 32-bit, 8 bytes for 64-bit)
- Validates that all bytes fall within the printable ASCII range (0x20-0x7F)
- Returns 1 if all bytes are valid ASCII, 0 otherwise

**Sources:** [src/helpers.c:13-37]()

## Statistical Analysis Functions

The helper utilities provide statistical analysis capabilities essential for firmware analysis.

### Entropy Calculation

The entropy calculation system consists of two main components:

```mermaid
graph TB
    subgraph "Data Input"
        A["unsigned_char_data"] 
        B["int_size"]
    end
    
    subgraph "Histogram Generation"
        C["makehist_function"]
        D["wherechar_lookup_table"]
        E["hist_frequency_array"]
        F["histlen_unique_count"]
    end
    
    subgraph "Shannon Entropy"
        G["entropy_function"]
        H["probability_calculation"]
        I["log2_computation"]
        J["entropy_normalization"]
    end
    
    subgraph "Output"
        K["normalized_entropy_value"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    A --> G
    B --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

#### Histogram Generation (`makehist`)

The `makehist()` function creates a frequency histogram of byte values:
- Uses a lookup table to track unique byte values
- Builds a compressed histogram containing only observed values
- Returns the count of unique byte values in the data

#### Shannon Entropy (`entropy`) 

The `entropy()` function calculates normalized Shannon entropy:
- Computes probability distribution from histogram data
- Applies Shannon entropy formula: H = -Σ(p * log₂(p))
- Normalizes result by dividing by 8.0 to get entropy per bit

**Sources:** [src/helpers.c:98-153]()

## User Interface Components

The helper utilities provide thread-safe user interface components for progress reporting and terminal interaction.

### Progress Bar System

The progress bar implementation adapts to terminal width and provides real-time feedback:

```mermaid
graph TB
    subgraph "Terminal Detection"
        A["ioctl_TIOCGWINSZ"]
        B["winsize_structure"]
        C["terminal_width_check"]
    end
    
    subgraph "Progress Calculation"
        D["current_value"]
        E["max_value"] 
        F["percentage_calculation"]
        G["bar_position_calculation"]
    end
    
    subgraph "Display Modes"
        H["full_progress_bar"] 
        I["compact_percentage"]
        J["width_threshold_40"]
    end
    
    subgraph "Thread Safety"
        K["pthread_mutex_lock"]
        L["output_operations"]
        M["pthread_mutex_unlock"]
    end
    
    A --> B
    B --> C
    C --> J
    D --> F
    E --> F
    F --> G
    J --> H
    J --> I
    H --> K
    I --> K
    K --> L
    L --> M
```

#### Adaptive Display

The progress bar adapts its display based on terminal width:
- **Wide terminals (≥40 characters)**: Shows full progress bar with description, visual bar, and percentage
- **Narrow terminals (<40 characters)**: Shows compact format with description and percentage only

#### Thread Safety

Progress reporting uses a global mutex (`io_lock`) to ensure thread-safe output in multi-threaded analysis scenarios.

**Sources:** [src/helpers.c:163-223](), [src/helpers.c:3]()

## Thread Safety Mechanisms

The helper utilities implement thread safety for shared resources, particularly output operations.

### Global I/O Lock

A global `pthread_mutex_t io_lock` provides synchronization for output operations:
- Initialized as `PTHREAD_MUTEX_INITIALIZER` for static initialization
- Used by progress bar functions to prevent garbled output in multi-threaded contexts
- Ensures atomic output operations across concurrent analysis threads

### Thread-Safe Output Pattern

The standard pattern for thread-safe output operations:
1. Acquire lock with `pthread_mutex_lock(&io_lock)`
2. Perform output operations (`printf`, `fflush`)  
3. Release lock with `pthread_mutex_unlock(&io_lock)`

This pattern ensures that progress updates and other output remain coherent when multiple analysis threads are running concurrently.

**Sources:** [src/helpers.c:3](), [src/helpers.c:175-189](), [src/helpers.c:214-222]()

## Function Reference

### Core Utility Functions

| Function | Purpose | Parameters | Return |
|----------|---------|------------|--------|
| `get_arch_pointer_size` | Get pointer size for architecture | `arch_t arch` | `int` (4 or 8) |
| `read_pointer` | Read pointer with endianness handling | `arch_t`, `endianness_t`, `unsigned char*`, `unsigned int` | `uint64_t` |
| `is_ascii_ptr` | Check if pointer contains ASCII | `uint64_t address`, `arch_t arch` | `int` (0 or 1) |

### Statistical Functions

| Function | Purpose | Parameters | Return |
|----------|---------|------------|--------|
| `makehist` | Generate byte frequency histogram | `unsigned char*`, `unsigned int*`, `int` | `int` (unique count) |
| `entropy` | Calculate Shannon entropy | `unsigned char*`, `int` | `double` (normalized) |

### User Interface Functions

| Function | Purpose | Parameters | Return |
|----------|---------|------------|--------|
| `progress_bar` | Display/update progress bar | `uint64_t current`, `uint64_t max`, `char* desc` | `void` |
| `progress_bar_done` | Clear progress bar | None | `void` |

**Sources:** [src/helpers.h:94-100](), [src/helpers.c:46-49]()

---

# Page: Address Tree Management

# Address Tree Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/addrtree.c](src/addrtree.c)

</details>



## Purpose and Scope

The Address Tree Management system provides a specialized data structure for efficiently storing and analyzing candidate memory addresses during firmware analysis. This component serves as a foundational building block for binbloom's base address discovery algorithms, enabling fast insertion, filtering, and statistical analysis of large numbers of potential base addresses.

For information about how the address tree integrates with the broader analysis pipeline, see [Base Address Discovery](#2.2). For details on the helper utilities that support address tree operations, see [Helper Utilities](#3.1).

## Data Structure Overview

The address tree is implemented as a 256-ary tree where each level represents one byte of a 64-bit address. This design enables efficient storage and retrieval of addresses while supporting vote-based scoring for candidate addresses.

### Address Tree Node Structure

```mermaid
graph TB
    subgraph "addrtree_node_t Structure"
        A["addrtree_node_t"] --> B["leaf: int<br/>Indicates if node is terminal"]
        A --> C["votes: int<br/>Vote count for this address"]
        A --> D["nb_nodes: int<br/>Total nodes in subtree"]
        A --> E["subs[256]: node*<br/>Pointers to child nodes"]
    end
    
    subgraph "Tree Organization"
        F["64-bit Address<br/>0x12345678ABCDEF00"] --> G["Byte 0: 0x12"]
        F --> H["Byte 1: 0x34"]
        F --> I["Byte 2: 0x56"]
        F --> J["..."]
        F --> K["Byte 7: 0x00"]
        
        G --> L["subs[0x12]"]
        H --> M["subs[0x34]"]
        I --> N["subs[0x56]"]
        J --> O["..."]
        K --> P["Leaf Node<br/>votes++"]
    end
```

**Address Tree Data Structure Organization**

The tree stores addresses by decomposing them into individual bytes and creating a path through the tree. Each byte value (0-255) corresponds to an array index in the `subs` array, allowing for direct indexing without hash collisions.

Sources: [src/addrtree.c:8-24](), [src/addrtree.c:59-84]()

## Core Operations

The address tree system provides several key operations for managing candidate addresses and computing statistical metrics.

```mermaid
graph LR
    subgraph "Address Management"
        A["addrtree_node_alloc"] --> B["Initialize new node<br/>leaf=1, votes=1, nb_nodes=0"]
        C["addrtree_register_address"] --> D["Traverse tree by bytes<br/>Create nodes as needed"]
        D --> E["Increment votes at leaf"]
        F["addrtree_node_free"] --> G["Recursive cleanup<br/>Free all subnodes"]
    end
    
    subgraph "Statistical Analysis"
        H["addrtree_max_vote"] --> I["Find highest vote count<br/>Recursive traversal"]
        J["addrtree_sum_vote"] --> K["Sum all leaf votes<br/>Statistical aggregation"]
        L["addrtree_avg_vote"] --> M["Calculate vote average<br/>sum/count ratio"]
        N["addrtree_count_nodes"] --> O["Count leaf nodes<br/>Tree size metric"]
    end
    
    subgraph "Tree Maintenance"
        P["addrtree_filter"] --> Q["Remove low-vote nodes<br/>Threshold-based pruning"]
        R["addrtree_browse"] --> S["Traverse with callback<br/>Custom processing"]
        T["addrtree_get_memsize"] --> U["Calculate memory usage<br/>Performance monitoring"]
    end
```

**Address Tree Function Relationships**

Sources: [src/addrtree.c:8-51](), [src/addrtree.c:92-156](), [src/addrtree.c:165-278]()

## Memory Management and Node Allocation

| Function | Purpose | Key Behavior |
|----------|---------|--------------|
| `addrtree_node_alloc` | Allocate new tree node | Initializes as leaf with 1 vote, zeroes all 256 sub-pointers |
| `addrtree_node_free` | Recursive node deallocation | Traverses entire subtree before freeing parent node |
| `addrtree_get_memsize` | Calculate memory footprint | Returns `nb_nodes * sizeof(addrtree_node_t)` |

The allocation strategy ensures that new nodes start as leaves with an initial vote count of 1. When addresses are registered that require extending a path through the tree, intermediate nodes are converted from leaves to internal nodes by setting `leaf = 0`.

Sources: [src/addrtree.c:8-24](), [src/addrtree.c:32-51](), [src/addrtree.c:244-248]()

## Address Registration and Vote Tracking

The `addrtree_register_address` function implements the core logic for inserting addresses into the tree:

1. **Byte Extraction**: The 64-bit address is processed from most significant to least significant byte using bit shifting: `(u64_address >> i) & 0xff`
2. **Path Traversal**: Each byte value indexes into the current node's `subs` array
3. **Node Creation**: Missing intermediate nodes are allocated as needed
4. **Vote Increment**: When reaching an existing leaf, the vote count is incremented
5. **Tree Maintenance**: The root node's `nb_nodes` counter tracks total tree size

```mermaid
graph TD
    A["addrtree_register_address<br/>(root, 0x12345678ABCDEF00)"] --> B["Extract byte 0x12<br/>(bits 63-56)"]
    B --> C{"root->subs[0x12]<br/>exists?"}
    C -->|No| D["Allocate new node<br/>Set root->leaf = 0"]
    C -->|Yes| E["Follow existing path"]
    D --> F["Extract byte 0x34<br/>(bits 55-48)"]
    E --> F
    F --> G["Continue for all 8 bytes"]
    G --> H["Reach leaf node"]
    H --> I["Increment votes++"]
```

**Address Registration Process Flow**

Sources: [src/addrtree.c:59-84]()

## Tree Analysis and Filtering

The address tree supports sophisticated analysis operations for candidate address evaluation:

### Statistical Functions

| Function | Return Type | Purpose |
|----------|-------------|---------|
| `addrtree_max_vote` | `int` | Finds the highest vote count in any leaf node |
| `addrtree_sum_vote` | `int` | Sums vote counts across all leaf nodes |
| `addrtree_avg_vote` | `double` | Calculates average votes per node |
| `addrtree_count_nodes` | `int` | Counts total number of leaf nodes |

### Filtering and Pruning

The `addrtree_filter` function removes nodes with vote counts below a specified threshold. This operation:

- Recursively traverses the tree from leaves upward
- Removes leaf nodes with `votes < votes_threshold`
- Converts internal nodes back to leaves when all children are removed
- Maintains tree structural integrity during pruning

Sources: [src/addrtree.c:92-156](), [src/addrtree.c:165-210](), [src/addrtree.c:218-235]()

## Tree Traversal and Callback Processing

The `addrtree_browse` function provides a flexible mechanism for processing tree contents using the visitor pattern:

```mermaid
graph LR
    A["addrtree_browse<br/>(node, callback, base_addr)"] --> B{"node->leaf<br/>== 1?"}
    B -->|Yes| C["callback(base_addr, votes)<br/>Process leaf data"]
    B -->|No| D["For each subs[k] != NULL"]
    D --> E["Recursive call<br/>(subs[k], callback, (base_addr<<8)|k)"]
    E --> F["Reconstruct full address<br/>by bit shifting"]
```

**Tree Traversal with Callback Pattern**

The callback mechanism allows custom processing of leaf nodes while the traversal logic reconstructs the original 64-bit addresses by bit-shifting the accumulated byte values.

Sources: [src/addrtree.c:258-278]()

## Integration with Binbloom Analysis Pipeline

The address tree system serves as a crucial component in binbloom's candidate management subsystem, particularly during base address discovery. The tree's vote-based scoring mechanism enables:

- **Candidate Accumulation**: Multiple potential base addresses can be registered and scored
- **Statistical Analysis**: Vote distributions help identify the most promising candidates
- **Memory Efficiency**: The tree structure avoids duplicate storage of similar addresses
- **Threshold Filtering**: Low-confidence candidates can be pruned to focus analysis

The `FAddressTreeCallback` function pointer type enables integration with various analysis algorithms that need to process discovered address candidates.

Sources: [src/addrtree.c:258-278]()

---

# Page: Progress Reporting and UI

# Progress Reporting and UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.ac](configure.ac)
- [src/helpers.c](src/helpers.c)
- [src/helpers.h](src/helpers.h)

</details>



This document covers the user interface components in binbloom, specifically the progress reporting system and thread-safe output mechanisms. These components provide real-time feedback during firmware analysis operations and ensure consistent output in multi-threaded environments.

For information about the main analysis workflows that utilize these UI components, see [Core Application](#2). For details about the helper utilities that support these UI functions, see [Helper Utilities](#3.1).

## Overview

The progress reporting and UI system in binbloom consists of thread-safe output mechanisms and terminal-aware progress bars that provide real-time feedback during analysis operations. The system is designed to work seamlessly with binbloom's multi-threaded architecture while adapting to different terminal environments.

```mermaid
graph TB
    subgraph "UI Components"
        A[progress_bar]
        B[progress_bar_done]
        C[io_lock]
    end
    
    subgraph "Terminal Interface"
        D[TIOCGWINSZ]
        E[stdout]
        F[fflush]
    end
    
    subgraph "Threading Support"
        G[pthread_mutex_lock]
        H[pthread_mutex_unlock]
        I[PTHREAD_MUTEX_INITIALIZER]
    end
    
    subgraph "Analysis Operations"
        J["Base Address Discovery"]
        K["UDS Database Analysis"]
        L["Multi-threaded Processing"]
    end
    
    A --> D
    A --> E
    A --> G
    A --> H
    B --> E
    B --> G
    B --> H
    C --> I
    J --> A
    J --> B
    K --> A
    K --> B
    L --> C
```

**UI Component Architecture**

Sources: [src/helpers.c:163-223](), [src/helpers.h:99-100]()

## Thread-Safe Output Management

The UI system implements thread-safe output using a global mutex to prevent output corruption when multiple analysis threads attempt to display progress information simultaneously.

| Component | Type | Purpose |
|-----------|------|---------|
| `io_lock` | `pthread_mutex_t` | Global mutex for thread-safe output operations |
| `pthread_mutex_lock` | Function | Acquire exclusive access to output stream |
| `pthread_mutex_unlock` | Function | Release output stream access |

```mermaid
sequenceDiagram
    participant T1 as "Analysis Thread 1"
    participant T2 as "Analysis Thread 2"
    participant M as "io_lock Mutex"
    participant O as "stdout"
    
    T1->>M: pthread_mutex_lock(&io_lock)
    T1->>O: printf progress information
    T2->>M: pthread_mutex_lock(&io_lock) [blocked]
    T1->>O: fflush(stdout)
    T1->>M: pthread_mutex_unlock(&io_lock)
    M->>T2: lock acquired
    T2->>O: printf progress information
    T2->>O: fflush(stdout)
    T2->>M: pthread_mutex_unlock(&io_lock)
```

**Thread-Safe Output Sequence**

The mutex is initialized statically using `PTHREAD_MUTEX_INITIALIZER` and protects all output operations within the `progress_bar()` and `progress_bar_done()` functions.

Sources: [src/helpers.c:3](), [src/helpers.c:175](), [src/helpers.c:189](), [src/helpers.c:214](), [src/helpers.c:222]()

## Terminal-Aware Progress Bars

The progress bar system dynamically adapts to the terminal width and provides visual feedback with percentage completion. The implementation uses terminal control sequences to update progress in place.

### Progress Bar Display Logic

```mermaid
flowchart TD
    A["progress_bar(current, max, desc)"] --> B["ioctl(STDOUT_FILENO, TIOCGWINSZ, &w)"]
    B --> C["Calculate percent = (current*100)/max"]
    C --> D{"w.ws_col >= 40?"}
    
    D -->|Yes| E["Display full progress bar"]
    D -->|No| F["Display compact format"]
    
    E --> G["printf description (30 chars)"]
    G --> H["printf opening bracket"]
    H --> I["Calculate bar position"]
    I --> J["Draw progress characters"]
    J --> K["printf closing bracket + percentage"]
    
    F --> L["printf compact: desc + percentage"]
    
    K --> M["fflush(stdout)"]
    L --> M
```

**Progress Bar Display Decision Flow**

### Progress Bar Format Variations

| Terminal Width | Format | Example |
|----------------|--------|---------|
| ≥ 40 columns | Full bar | `Analyzing base addresses    [========    ] 67%` |
| < 40 columns | Compact | `Analyzing base addresses [67%]` |

The progress bar automatically calculates the bar width based on available terminal space: `bar_width = terminal_width - 40` characters.

Sources: [src/helpers.c:163-198](), [src/helpers.c:168-180](), [src/helpers.c:192-196]()

## Progress Bar Lifecycle

The progress reporting system follows a specific lifecycle during analysis operations:

```mermaid
stateDiagram-v2
    [*] --> Initialized: "Analysis starts"
    Initialized --> Updating: "progress_bar() called"
    Updating --> Updating: "Repeated calls with current/max"
    Updating --> Clearing: "Analysis complete"
    Clearing --> [*]: "progress_bar_done() called"
    
    state Updating {
        [*] --> AcquireLock: "pthread_mutex_lock"
        AcquireLock --> CheckTerminal: "ioctl TIOCGWINSZ"
        CheckTerminal --> RenderBar: "printf progress"
        RenderBar --> FlushOutput: "fflush stdout"
        FlushOutput --> ReleaseLock: "pthread_mutex_unlock"
        ReleaseLock --> [*]
    }
    
    state Clearing {
        [*] --> AcquireLock2: "pthread_mutex_lock"
        AcquireLock2 --> ClearLine: "printf spaces"
        ClearLine --> ResetCursor: "printf \\r"
        ResetCursor --> FlushOutput2: "fflush stdout"
        FlushOutput2 --> ReleaseLock2: "pthread_mutex_unlock"
        ReleaseLock2 --> [*]
    }
```

**Progress Bar State Machine**

The `progress_bar_done()` function clears the progress display by overwriting the current line with spaces and resetting the cursor position. This ensures clean output when analysis completes.

Sources: [src/helpers.c:205-223](), [src/helpers.c:215-221]()

## Integration with Analysis Workflows

The progress reporting system integrates with binbloom's main analysis operations to provide real-time feedback during long-running processes:

### Usage Pattern in Analysis Operations

```mermaid
graph LR
    subgraph "Base Address Discovery"
        A1["Initialize candidate list"]
        A2["progress_bar(0, total_candidates, desc)"]
        A3["For each candidate"]
        A4["progress_bar(current, total, desc)"]
        A5["progress_bar_done()"]
    end
    
    subgraph "UDS Database Analysis"
        B1["Load UDS structures"]
        B2["progress_bar(0, total_structures, desc)"]
        B3["Analyze each structure"]
        B4["progress_bar(current, total, desc)"]
        B5["progress_bar_done()"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> A3
    A3 --> A5
    
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B3
    B3 --> B5
```

**Progress Reporting Integration Pattern**

The progress bar functions are called from various analysis functions throughout the codebase, typically in loops that process large datasets or perform time-intensive operations.

## Build System Dependencies

The UI system requires specific system capabilities that are checked during the build configuration:

| Dependency | Purpose | Configure Check |
|------------|---------|-----------------|
| `pthread` library | Thread synchronization | `AC_CHECK_LIB([pthread], [pthread_create])` |
| `sys/ioctl.h` header | Terminal size detection | `AC_CHECK_HEADERS([sys/ioctl.h])` |
| `unistd.h` header | STDOUT_FILENO constant | `AC_CHECK_HEADERS([unistd.h])` |

These dependencies ensure the progress reporting system can function correctly across different Unix-like platforms.

Sources: [configure.ac:11](), [configure.ac:14](), [src/helpers.h:39-40]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [src/Makefile.am](src/Makefile.am)

</details>



This document provides essential information for developers working on the binbloom firmware analysis tool. It covers the build system, source code organization, and development workflows necessary to contribute to or extend the project.

For detailed build system configuration and compilation processes, see [Build System](#4.1). For comprehensive source code structure and module relationships, see [Source Code Organization](#4.2).

## Development Environment Overview

Binbloom is implemented in C and uses the GNU Autotools build system for cross-platform compatibility. The project follows a traditional Unix/Linux development model with separate source and build directories, man page documentation, and standard Makefile targets.

The codebase is structured as a single executable with modular components for different analysis functions. Development requires familiarity with C programming, firmware analysis concepts, and basic autotools configuration.

## Project Structure

The binbloom project follows a standard autotools directory layout with clear separation between build configuration, source code, and documentation:

```mermaid
graph TD
    subgraph "Root Directory"
        A["Makefile.am"]
        B["configure.ac"] 
        C["README.md"]
        D["LICENSE"]
    end
    
    subgraph "Source Directory"
        E["src/Makefile.am"]
        F["src/binbloom.c"]
        G["src/helpers.c"]
        H["src/addrtree.c"]
        I["src/arch.c"]
        J["src/functions.c"]
        K["src/log.c"]
        L["src/memregion.c"]
        M["src/poi.c"]
    end
    
    subgraph "Documentation"
        N["man/binbloom.1"]
    end
    
    A -->|"SUBDIRS = src"| E
    A -->|"man_MANS"| N
    E -->|"binbloom_SOURCES"| F
    E -->|"binbloom_SOURCES"| G
    E -->|"binbloom_SOURCES"| H
    E -->|"binbloom_SOURCES"| I
    E -->|"binbloom_SOURCES"| J
    E -->|"binbloom_SOURCES"| K
    E -->|"binbloom_SOURCES"| L
    E -->|"binbloom_SOURCES"| M
```

Sources: [Makefile.am:1-2](), [src/Makefile.am:1-2]()

## Build System Architecture

The build system uses GNU Autotools with a two-level Makefile structure. The root level coordinates subdirectories and documentation installation, while the source level handles compilation of the main executable.

Build System Component Dependencies:

```mermaid
graph LR
    subgraph "Build Configuration"
        A["configure.ac"]
        B["Makefile.am"] 
        C["src/Makefile.am"]
    end
    
    subgraph "Build Targets"
        D["binbloom executable"]
        E["man/binbloom.1 installation"]
    end
    
    subgraph "Source Compilation Units"
        F["addrtree.c"]
        G["arch.c"] 
        H["binbloom.c"]
        I["functions.c"]
        J["helpers.c"]
        K["log.c"]
        L["memregion.c"]
        M["poi.c"]
    end
    
    A --> B
    B --> C
    B --> E
    C --> D
    F --> D
    G --> D
    H --> D
    I --> D
    J --> D
    K --> D
    L --> D
    M --> D
```

Sources: [Makefile.am:1-2](), [src/Makefile.am:1-2]()

The root `Makefile.am` defines two primary build targets: the `src` subdirectory for compilation and the `man/binbloom.1` manual page for installation. The source-level makefile consolidates all C source files into a single `binbloom` executable using the `binbloom_SOURCES` variable.

## Development Workflow

### Building from Source

The standard autotools workflow applies:

1. **Configuration**: Run `./configure` to generate Makefiles and detect system dependencies
2. **Compilation**: Execute `make` to build the `binbloom` executable 
3. **Installation**: Use `make install` to install the binary and man page system-wide

### Source File Organization

The modular design separates concerns across different compilation units:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `binbloom.c` | Main program entry point and analysis orchestration | Command-line parsing, analysis mode selection |
| `helpers.c` | Utility functions and cross-platform compatibility | Data processing, entropy calculation |
| `addrtree.c` | Address tree data structure for candidate management | Tree operations, address storage |
| `arch.c` | Architecture-specific detection and handling | 32-bit/64-bit support, endianness |
| `functions.c` | Function address parsing and symbol management | Symbol table processing |
| `log.c` | Logging and output management | Progress reporting, verbosity control |
| `memregion.c` | Memory region analysis and classification | Code/data region detection |
| `poi.c` | Point-of-interest identification and analysis | String detection, pointer analysis |

### Adding New Features

When extending binbloom functionality:

1. **Identify the appropriate module** based on the feature's purpose
2. **Add new functions** to the relevant `.c` file following existing naming conventions
3. **Update the corresponding header file** if external interfaces are required
4. **Maintain the single-executable architecture** - avoid introducing additional build targets unless absolutely necessary

### Code Integration Patterns

The codebase follows several key patterns that new development should maintain:

- **Centralized main loop**: All analysis coordination occurs in `binbloom.c`
- **Utility-first design**: Common operations are abstracted into `helpers.c` functions
- **Data structure encapsulation**: Complex data management (like address trees) is isolated in dedicated modules
- **Platform abstraction**: Architecture-specific code is contained within `arch.c`

Sources: [src/Makefile.am:2]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [src/Makefile.am](src/Makefile.am)
- [src/helpers.c](src/helpers.c)
- [src/helpers.h](src/helpers.h)

</details>



This document covers the autotools-based build configuration, dependency management, and compilation process for binbloom. The build system handles cross-platform compatibility, library detection, and the creation of the main `binbloom` executable and associated documentation.

For information about the organization of source code files and modules, see [Source Code Organization](#4.2).

## Build System Architecture

binbloom uses GNU autotools (autoconf and automake) to provide a portable build system that works across different Unix-like platforms. The build configuration consists of three main components that define the compilation process and handle platform-specific requirements.

### Build Configuration Structure

```mermaid
graph TD
    subgraph "Build Configuration Files"
        A["configure.ac"] 
        B["Makefile.am"]
        C["src/Makefile.am"]
    end
    
    subgraph "Generated Files"
        D["configure script"]
        E["Makefile"]
        F["src/Makefile"]
        G["config.h"]
    end
    
    subgraph "Build Output"
        H["binbloom executable"]
        I["man/binbloom.1 installation"]
    end
    
    A --> D
    A --> G
    B --> E
    C --> F
    D --> E
    D --> F
    E --> I
    F --> H
```

Sources: [configure.ac:1-29](), [Makefile.am:1-2](), [src/Makefile.am:1-2]()

The build system follows standard autotools conventions where `configure.ac` defines feature detection and platform compatibility checks, while the `Makefile.am` files specify build targets and source dependencies.

## Dependencies and Library Requirements

The build system automatically detects and validates the presence of required libraries and system features through autoconf macros.

### Core Dependencies

| Dependency | Purpose | Detection Method |
|------------|---------|------------------|
| `libm` | Mathematical functions (`log2`) | `AC_CHECK_LIB([m], [log2])` |
| `libpthread` | Multi-threading support | `AC_CHECK_LIB([pthread], [pthread_create])` |
| C compiler | Code compilation | `AC_PROG_CC` |

### System Headers and Platform Support

```mermaid
graph LR
    subgraph "Platform Detection"
        A["configure.ac checks"]
    end
    
    subgraph "Standard Headers"
        B["stdint.h"]
        C["stdlib.h"] 
        D["string.h"]
        E["sys/ioctl.h"]
        F["unistd.h"]
    end
    
    subgraph "Platform-Specific Headers"
        G["byteswap.h - GNU/Linux"]
        H["sys/endian.h - FreeBSD"]
        I["machine/endian.h - macOS"]
        J["sys/byteorder.h - Solaris"]
        K["sys/isa_defs.h - Solaris"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
```

Sources: [configure.ac:14](), [src/helpers.h:48-58]()

The build system performs comprehensive header detection to support endianness operations across different platforms, with each platform providing byteswap functionality through different header files.

## Cross-Platform Compatibility Layer

binbloom includes extensive cross-platform support for endianness detection and byte-swapping operations, which is critical for firmware analysis across different target architectures.

### Byteswap Implementation Strategy

The build system detects platform-specific byteswap implementations and provides fallback macros when native implementations are unavailable:

```mermaid
graph TD
    subgraph "Platform Detection Flow"
        A["HAVE_BYTESWAP_H"] --> B["bswap_32/bswap_64 - GNU"]
        C["HAVE_LIBKERN_OSBYTEORDER_H"] --> D["OSSwapInt32/OSSwapInt64 - macOS"]
        E["bswap32 defined"] --> F["bswap32/bswap64 - FreeBSD"]
        G["BSWAP_32 defined"] --> H["BSWAP_32/BSWAP_64 - Solaris"]
        I["None available"] --> J["Manual bit-shifting macros"]
    end
    
    subgraph "Unified Interface"
        K["BSWAP32(x)"]
        L["BSWAP64(x)"]
    end
    
    B --> K
    D --> K
    F --> K
    H --> K
    J --> K
    B --> L
    D --> L
    F --> L
    H --> L
    J --> L
```

Sources: [src/helpers.h:60-91](), [configure.ac:14]()

The compatibility layer in `helpers.h` provides platform-agnostic `BSWAP32` and `BSWAP64` macros that work consistently across all supported platforms, with manual implementations as fallbacks.

## Build Configuration Process

The autotools build process follows a standard three-step procedure that generates platform-specific build files and compiles the software.

### Configuration and Compilation Flow

```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "configure script"
    participant M as "make"
    participant CC as "C Compiler"
    
    U ->> C: "./configure"
    C ->> C: "Check libraries (libm, libpthread)"
    C ->> C: "Check headers (platform-specific)"
    C ->> C: "Check types (uint32_t, uint64_t, uint8_t)"
    C ->> C: "Check functions (memset, strtol, malloc)"
    C ->> U: "Generate Makefile and config.h"
    
    U ->> M: "make"
    M ->> CC: "Compile addrtree.c"
    M ->> CC: "Compile arch.c"
    M ->> CC: "Compile binbloom.c"
    M ->> CC: "Compile functions.c"
    M ->> CC: "Compile helpers.c"
    M ->> CC: "Compile log.c"
    M ->> CC: "Compile memregion.c"
    M ->> CC: "Compile poi.c"
    M ->> CC: "Link binbloom executable"
    M ->> U: "binbloom ready"
```

Sources: [configure.ac:6-25](), [src/Makefile.am:1-2]()

The configuration step validates all dependencies and creates platform-specific definitions in `config.h`, while the compilation step builds all source modules and links them into the final executable.

## Build Targets and Source Organization

The build system defines a simple but effective structure for compiling the binbloom tool and installing its documentation.

### Build Target Structure

| Target | Location | Sources | Purpose |
|--------|----------|---------|---------|
| `binbloom` | `src/` | 8 C source files | Main executable |
| `man/binbloom.1` | `man/` | Manual page | Documentation installation |

### Source Module Dependencies

```mermaid
graph TB
    subgraph "Build Target: binbloom"
        A["addrtree.c"]
        B["arch.c"] 
        C["binbloom.c"]
        D["functions.c"]
        E["helpers.c"]
        F["log.c"]
        G["memregion.c"]
        H["poi.c"]
    end
    
    subgraph "Generated Output"
        I["binbloom executable"]
    end
    
    subgraph "Documentation"
        J["man/binbloom.1"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
    
    J --> K["Installation target"]
```

Sources: [src/Makefile.am:2](), [Makefile.am:2]()

The modular source organization allows the build system to compile each component independently before linking them into the final `binbloom` executable, while the top-level Makefile handles installation of the manual page documentation.

---

# Page: Source Code Organization

# Source Code Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Makefile.am](src/Makefile.am)

</details>



This document provides an overview of the binbloom source code structure, explaining how the codebase is organized into modules and the relationships between different components. It covers the physical organization of source files, their functional roles, and how they interact to implement the firmware analysis capabilities.

For information about the build configuration and compilation process, see [Build System](#4.1). For details about the overall system architecture from a functional perspective, see [System Architecture](#1.2).

## Source File Structure

The binbloom codebase is organized into a focused set of C source files, each with specific responsibilities in the firmware analysis pipeline. The following table shows the core source files and their primary functions:

| Source File | Primary Purpose | Key Components |
|-------------|----------------|----------------|
| `binbloom.c` | Main program entry point and orchestration | Command-line parsing, analysis coordination, output formatting |
| `helpers.c` | Cross-platform utilities and data processing | Entropy calculation, endianness detection, file I/O helpers |
| `addrtree.c` | Address candidate storage and management | Binary tree operations for address tracking |
| `arch.c` | Architecture-specific analysis functions | 32/64-bit detection, pointer size handling |
| `functions.c` | Function symbol processing | Known function address management |
| `log.c` | Logging and progress reporting | Thread-safe output, progress bars |
| `memregion.c` | Memory region analysis | Code vs data region classification |
| `poi.c` | Point of Interest detection and analysis | String detection, pointer analysis, structure identification |

**Sources:** [src/Makefile.am:1-2]()

## Module Dependency Structure

```mermaid
graph TB
    subgraph "Entry Point"
        binbloom_c["binbloom.c<br/>Main Program"]
    end
    
    subgraph "Core Analysis Modules"
        arch_c["arch.c<br/>Architecture Detection"]
        poi_c["poi.c<br/>POI Analysis"]
        memregion_c["memregion.c<br/>Memory Regions"]
        functions_c["functions.c<br/>Function Symbols"]
    end
    
    subgraph "Support Infrastructure"
        helpers_c["helpers.c<br/>Utilities & Algorithms"]
        addrtree_c["addrtree.c<br/>Address Storage"]
        log_c["log.c<br/>Output & Progress"]
    end
    
    binbloom_c --> arch_c
    binbloom_c --> poi_c
    binbloom_c --> memregion_c
    binbloom_c --> functions_c
    binbloom_c --> helpers_c
    binbloom_c --> log_c
    
    arch_c --> helpers_c
    poi_c --> helpers_c
    poi_c --> addrtree_c
    memregion_c --> helpers_c
    functions_c --> helpers_c
    
    arch_c --> log_c
    poi_c --> log_c
    memregion_c --> log_c
```

This diagram shows the dependency relationships between source modules. The `binbloom.c` main program coordinates all analysis modules, which in turn depend on the support infrastructure for common operations.

**Sources:** [src/Makefile.am:1-2]()

## Core Component Relationships

```mermaid
graph LR
    subgraph "Main Control Flow"
        main_func["main()<br/>binbloom.c"]
        find_base_address["find_base_address()<br/>binbloom.c"]
        find_coherent_data["find_coherent_data()<br/>binbloom.c"]
    end
    
    subgraph "Analysis Functions"
        detect_endianness["detect_endianness()<br/>helpers.c"]
        entropy_func["entropy()<br/>helpers.c"]
        index_poi["index_poi()<br/>poi.c"]
        detect_arch["detect_architecture()<br/>arch.c"]
    end
    
    subgraph "Data Management"
        addrtree_functions["addrtree_*()<br/>addrtree.c"]
        read_pointer["read_pointer_*()<br/>helpers.c"]
        memregion_functions["memregion_*()<br/>memregion.c"]
    end
    
    subgraph "Output System"
        progress_bar["progress_bar()<br/>log.c"]
        log_functions["log_*()<br/>log.c"]
    end
    
    main_func --> find_base_address
    main_func --> find_coherent_data
    
    find_base_address --> detect_endianness
    find_base_address --> index_poi
    find_base_address --> detect_arch
    find_coherent_data --> detect_endianness
    find_coherent_data --> index_poi
    
    index_poi --> entropy_func
    index_poi --> addrtree_functions
    index_poi --> read_pointer
    
    find_base_address --> memregion_functions
    find_coherent_data --> memregion_functions
    
    find_base_address --> progress_bar
    find_coherent_data --> progress_bar
    index_poi --> log_functions
```

This diagram illustrates the key function relationships and call patterns within the binbloom codebase, showing how the main control functions orchestrate the various analysis components.

**Sources:** [src/Makefile.am:1-2]()

## Functional Module Organization

### Core Analysis Layer
The core analysis functionality is implemented across several specialized modules:

- **`binbloom.c`**: Contains the main analysis algorithms `find_base_address()` and `find_coherent_data()`, which implement the two primary analysis modes
- **`poi.c`**: Implements the Point of Interest detection system with functions like `index_poi()` for classifying and scoring potential code/data structures
- **`arch.c`**: Provides architecture detection capabilities including 32/64-bit determination and pointer size handling
- **`memregion.c`**: Handles memory region classification to distinguish between code and data sections

### Utility and Infrastructure Layer
Supporting modules provide common functionality used throughout the analysis:

- **`helpers.c`**: Contains cross-platform utilities including `entropy()` calculation, `detect_endianness()`, and various `read_pointer_*()` functions for data extraction
- **`addrtree.c`**: Implements a binary tree data structure for efficient storage and retrieval of candidate addresses during analysis
- **`log.c`**: Provides thread-safe logging and progress reporting including `progress_bar()` functionality for user feedback
- **`functions.c`**: Manages known function symbol information when provided by the user

### Data Flow Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        firmware_file["Firmware Binary File"]
        command_args["Command Line Arguments"]
        functions_file["Functions File (Optional)"]
    end
    
    subgraph "binbloom.c Processing"
        parse_args["Argument Parsing"]
        mode_selection["Analysis Mode Selection"]
        base_discovery["find_base_address()"]
        coherent_analysis["find_coherent_data()"]
    end
    
    subgraph "Analysis Pipeline"
        arch_detect["Architecture Detection<br/>arch.c"]
        endian_detect["Endianness Detection<br/>helpers.c"]
        poi_analysis["POI Classification<br/>poi.c"]
        region_analysis["Memory Region Analysis<br/>memregion.c"]
    end
    
    subgraph "Data Storage"
        addrtree_storage["Address Tree Storage<br/>addrtree.c"]
        progress_tracking["Progress Reporting<br/>log.c"]
    end
    
    subgraph "Output Generation"
        console_output["Console Results"]
        structure_defs["C Structure Definitions"]
        confidence_scores["Confidence Metrics"]
    end
    
    firmware_file --> parse_args
    command_args --> parse_args
    functions_file --> parse_args
    
    parse_args --> mode_selection
    mode_selection --> base_discovery
    mode_selection --> coherent_analysis
    
    base_discovery --> arch_detect
    base_discovery --> endian_detect
    base_discovery --> poi_analysis
    coherent_analysis --> arch_detect
    coherent_analysis --> endian_detect
    coherent_analysis --> poi_analysis
    
    poi_analysis --> region_analysis
    poi_analysis --> addrtree_storage
    arch_detect --> progress_tracking
    endian_detect --> progress_tracking
    poi_analysis --> progress_tracking
    
    base_discovery --> console_output
    base_discovery --> confidence_scores
    coherent_analysis --> console_output
    coherent_analysis --> structure_defs
```

This diagram shows how data flows through the different modules, from initial input processing through analysis to final output generation.

**Sources:** [src/Makefile.am:1-2]()

The modular organization allows for clear separation of concerns while maintaining efficient data flow between components. Each module has well-defined responsibilities and interfaces, making the codebase maintainable and extensible for future firmware analysis capabilities.

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the legal framework governing the use, distribution, and modification of the binbloom firmware analysis tool. It explains the licensing terms, copyright information, user rights and obligations, and contribution requirements.

For information about building and distributing binbloom, see [Build System](#4.1). For development guidelines and contribution processes, see [Development Guide](#4).

## License Overview

Binbloom is distributed under the Apache License, Version 2.0, a permissive open source license that allows broad usage while requiring attribution and license preservation.

| License Aspect | Details |
|----------------|---------|
| **License Type** | Apache License 2.0 |
| **Version Date** | January 2004 |
| **License File** | [LICENSE:1-203]() |
| **Copyright Holders** | G. Heilles (2020), Quarkslab (2020) |
| **License URL** | http://www.apache.org/licenses/ |

The Apache License 2.0 is a widely-adopted permissive license that provides significant freedom for both commercial and non-commercial use while establishing clear terms for attribution and liability.

### License Compliance Workflow

```mermaid
graph TD
    A["User Obtains binbloom"] --> B{"Usage Type?"}
    B -->|"Direct Use"| C["No Additional Requirements"]
    B -->|"Distribution"| D["Include LICENSE File"]
    B -->|"Modification"| E["Mark Changed Files"]
    B -->|"Derivative Work"| F["Multiple Requirements"]
    
    D --> G["Preserve Copyright Notices"]
    E --> G
    F --> G
    F --> H["Include NOTICE File if Present"]
    F --> I["Retain Attribution Notices"]
    
    G --> J["Distribution Complete"]
    H --> J
    I --> J
    
    C --> K["Usage Complete"]
    J --> K
```

**License Compliance Process for Different Usage Scenarios**

Sources: [LICENSE:89-128]()

## Copyright Information

The binbloom project is owned by multiple copyright holders as specified in the license appendix:

```mermaid
graph LR
    subgraph "Copyright Holders"
        A["G. Heilles"]
        B["Quarkslab"]
    end
    
    subgraph "Copyright Year"
        C["2020"]
    end
    
    subgraph "Licensed Work"
        D["binbloom Source Code"]
        E["binbloom Documentation"]
        F["binbloom Build System"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
```

**Copyright Ownership Structure**

The copyright notice appears in the license appendix at [LICENSE:189-191]() and establishes joint ownership between the individual contributor G. Heilles and the organization Quarkslab, both holding 2020 copyrights.

Sources: [LICENSE:189-191]()

## Rights Granted to Users

The Apache License 2.0 grants users comprehensive rights for using, modifying, and distributing binbloom:

### Copyright License Rights

| Right | Scope | Restrictions |
|-------|-------|-------------|
| **Reproduce** | Make copies of the work | Must include license |
| **Prepare Derivative Works** | Create modified versions | Must mark changes |
| **Publicly Display** | Show the work publicly | Must preserve attribution |
| **Publicly Perform** | Execute the work publicly | Must preserve attribution |
| **Sublicense** | Grant rights to others | Cannot modify license terms |
| **Distribute** | Share with others | Must include license and notices |

### Patent License Rights

The license includes an explicit patent grant covering any patent claims necessarily infringed by using binbloom, with termination provisions for patent litigation.

```mermaid
graph TD
    A["Patent License Grant"] --> B["Perpetual Rights"]
    A --> C["Worldwide Scope"]
    A --> D["Non-exclusive"]
    A --> E["No-charge"]
    A --> F["Royalty-free"]
    A --> G["Irrevocable*"]
    
    G --> H["*Except Patent Litigation"]
    H --> I["License Terminates if User"]
    I --> J["Sues Over Patent Infringement"]
    
    B --> K["Full Patent Protection"]
    C --> K
    D --> K
    E --> K
    F --> K
```

**Patent License Rights and Termination Conditions**

Sources: [LICENSE:66-87]()

## Obligations and Restrictions

Users must comply with specific obligations when redistributing or modifying binbloom:

### Distribution Requirements

When redistributing binbloom or derivative works, users must:

1. **Include License**: Provide a copy of the Apache License 2.0 [LICENSE:94-95]()
2. **Mark Modifications**: Add prominent notices to any modified files [LICENSE:97-98]()
3. **Preserve Notices**: Retain all copyright, patent, trademark, and attribution notices [LICENSE:100-103]()
4. **Include NOTICE File**: If present, distribute any NOTICE file with attribution information [LICENSE:106-121]()

### Trademark Restrictions

The license explicitly restricts use of licensor trademarks:

```mermaid
graph LR
    A["Apache License"] --> B["Does NOT Grant"]
    B --> C["Trade Names"]
    B --> D["Trademarks"]
    B --> E["Service Marks"]
    B --> F["Product Names"]
    
    G["Exception"] --> H["Reasonable Use for"]
    H --> I["Describing Origin"]
    H --> J["NOTICE File Content"]
```

**Trademark Usage Restrictions**

Sources: [LICENSE:138-141]()

## Contributing Code

The Apache License establishes clear terms for code contributions to binbloom:

### Contribution License Terms

```mermaid
graph TD
    A["Contributor Submits Code"] --> B{"Explicit License Statement?"}
    B -->|"No"| C["Automatic Apache 2.0 License"]
    B -->|"Yes"| D["Use Specified Terms"]
    
    C --> E["Same Terms as Original Work"]
    C --> F["No Additional Conditions"]
    
    E --> G["Contribution Incorporated"]
    F --> G
    D --> G
    
    G --> H["Contributor Becomes"]
    H --> I["Subject to License Terms"]
    I --> J["Grants Rights to All Users"]
```

**Contribution Licensing Process**

All contributions submitted to binbloom are automatically licensed under Apache 2.0 unless explicitly stated otherwise, as defined in [LICENSE:130-136](). This ensures consistent licensing across all project components.

### Contributor Obligations

Contributors automatically grant the same comprehensive rights (copyright and patent licenses) to all users that they received, creating a consistent legal framework for the entire codebase.

Sources: [LICENSE:130-136](), [LICENSE:62-64]()

## Warranty and Liability Disclaimers

The Apache License includes comprehensive disclaimers protecting contributors from legal liability:

### Warranty Disclaimer

| Disclaimer Type | Coverage |
|----------------|----------|
| **Express Warranties** | None provided |
| **Implied Warranties** | None provided |
| **Title** | No guarantee of ownership |
| **Non-infringement** | No patent/copyright guarantees |
| **Merchantability** | No fitness for sale guarantees |
| **Fitness for Purpose** | No suitability guarantees |

### Liability Limitations

```mermaid
graph TD
    A["Liability Limitation"] --> B["No Contributor Liable"]
    B --> C["For Any Damages"]
    
    C --> D["Direct Damages"]
    C --> E["Indirect Damages"]
    C --> F["Special Damages"]
    C --> G["Incidental Damages"]
    C --> H["Consequential Damages"]
    
    I["Examples Include"] --> J["Loss of Goodwill"]
    I --> K["Work Stoppage"]
    I --> L["Computer Failure"]
    I --> M["Commercial Losses"]
    
    D --> N["User Assumes All Risk"]
    E --> N
    F --> N
    G --> N
    H --> N
```

**Comprehensive Liability Protection for Contributors**

The license places full responsibility for determining appropriate use and assuming associated risks on the user, as specified in [LICENSE:143-163]().

### Risk Allocation

Users are solely responsible for:
- Determining appropriateness of use or redistribution
- Assuming all risks associated with exercising license permissions
- Any damages resulting from use or inability to use binbloom

Sources: [LICENSE:143-163]()

## License File Location and Access

The complete license text is maintained in the project root directory as `LICENSE` and must be preserved in all distributions. The license file contains the full Apache License 2.0 text plus the specific copyright notices for binbloom.

For the complete legal text and all terms and conditions, refer to [LICENSE:1-203]().

Sources: [LICENSE:1-203]()