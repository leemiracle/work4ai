<!-- source: DeepWiki mcp.deepwiki.com · repo alexander-pick/shannon_modem_loader · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [shannon_mpu.py](shannon_mpu.py)
- [shannon_pal_reconstructor.py](shannon_pal_reconstructor.py)
- [shannon_structs.py](shannon_structs.py)

</details>



## Purpose and Scope
This page provides precise technical definitions for domain-specific terminology, Samsung Shannon baseband architecture concepts, ARM toolchain artifacts, and internal codebase symbols used across the `shannon_modem_loader` project. Each entry links its conceptual definition directly to the relevant implementation files, structures, and helper functions within the repository.

Sources: [README.md:1-77]()

---

## Core Domain and Codebase Terminology

### TOC (Table of Contents)
The header structure located at the beginning of Samsung Shannon firmware images (e.g., `modem.bin`). It defines the offsets, sizes, execution addresses, and execution flags for individual firmware components (`BOOT`, `MAIN`, `VSS`, `NV`). 
- **Implementation:** Parsed during the initial loader phase to dynamically instantiate memory segments [README.md:25-30]().

Sources: [README.md:25-30]()

### PAL (Platform Abstraction Layer)
The abstraction layer sitting above ShannonOS that manages operating system services, task scheduling, queues, and message passing (`pal_MsgSendTo`, `pal_QueInit`).
- **Implementation:** Reconstructed via heuristics in `shannon_pal_reconstructor.py` (`find_pal_msg_funcs` [shannon_pal_reconstructor.py:93-145](), `get_PALTskTm_ref` [shannon_pal_reconstructor.py:23-29]()).

Sources: [shannon_pal_reconstructor.py:23-145](), [README.md:60-63]()

### MPU (Memory Protection Unit) & MMU
Hardware units configuring memory access permissions, caching policies (TEX, C, B), and execution boundaries (XN). 
- **Implementation:** Reconstructed by locating `hw_Init` via `find_hw_init()` [shannon_mpu.py:32-98]() and parsing region descriptor tables into `mpu_region` structures [shannon_structs.py:148-173](). CP15 system coprocessor calls (`MRC`/`MCR`) are annotated via `comment_mcr_mrc()` [shannon_mpu.py:100-206]().

Sources: [shannon_mpu.py:32-206](), [shannon_structs.py:148-173]()

### CP15
The ARM system control coprocessor used to configure system features, caches, memory protection, and translation tables via `MRC` and `MCR` instructions.
- **Implementation:** Instruction operands are evaluated and commented in `comment_mcr_mrc()` [shannon_mpu.py:100-206]() to identify accesses to registers such as SCTLR (`c1c`), TTBR (`c2c`), and identification registers (`c0c`).

Sources: [shannon_mpu.py:100-206]()

### Scatterload
An ARM linker mechanism that describes how execution regions are loaded into memory from an image file at boot time, including zero-initialization (`ZI`) and copy regions.
- **Implementation:** Represented by the `scatter` structure definition (`src`, `dst`, `size`, `op`) in `shannon_structs.py` [shannon_structs.py:111-124](). Used during firmware reconstruction to parse memory initialization tables and perform LZ77-like decompression [README.md:37-38]().

Sources: [README.md:37-38](), [shannon_structs.py:111-124]()

### DBT (Debug Trace)
Embedded logging and trace infrastructure entries containing metadata pointers to format strings, source file names, line numbers, channels, and parameter counts.
- **Implementation:** Defined via the `dbg_trace` structure in `shannon_structs.py` (`add_dbt_struct`) [shannon_structs.py:126-146](), used to restore and reference debug trace records across binaries [README.md:31]().

Sources: [README.md:31](), [shannon_structs.py:126-146]()

### RVCT (RealView Compilation Tools)
The ARM proprietary compiler toolchain (`ARM RVCT 50.6`) used to build ShannonOS firmware images.
- **Implementation:** Firmware binaries compiled with RVCT are identified via signature fingerprinting modules to apply the correct FLIRT signature libraries [README.md:58-72]().

Sources: [README.md:58-72]()

### Cookie Monster
A colloquial term for stack-error detection and validation routines present in Samsung Shannon firmware crash-handling and memory protection mechanisms.
- **Implementation:** Integrated into post-processing checks during IDB finalization hooks [README.md:29-35]().

Sources: [README.md:29-35]()

### ShannonOS
The proprietary Real-Time Operating System (RTOS) used by Samsung Shannon baseband processors, historically derived or rebranded from a Nucleus RTOS core.
- **Implementation:** Target OS for task structures (`task_struct`), messaging queues, and PAL initialization routines [README.md:56-62](), [shannon_structs.py:175-186]().

Sources: [README.md:56-62](), [shannon_structs.py:175-186]()

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (Baseband Domain)
This diagram maps high-level baseband domain concepts (Natural Language Space) directly to their implementing Python modules and functions within the codebase (Code Entity Space).

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Platform Abstraction Layer (PAL)"]
        B["Memory Protection Unit (MPU)"]
        C["Debug Trace (DBT)"]
        D["ARM Scatter Loading"]
    end

    subgraph CodeSpace["Code Entity Space"]
        E["shannon_pal_reconstructor.py:find_pal_msg_funcs"]
        F["shannon_mpu.py:find_hw_init"]
        G["shannon_structs.py:add_dbt_struct"]
        H["shannon_structs.py:add_scatter_struct"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```

Sources: [shannon_pal_reconstructor.py:93-145](), [shannon_mpu.py:32-98](), [shannon_structs.py:111-146]()

### Diagram 2: Natural Language Space to Code Entity Space (Data Structures)
This diagram bridges domain structure descriptions to their respective IDA structure builder functions in `shannon_structs.py`.

```mermaid
graph TD
    subgraph DomainSpace["Domain Structure Concepts"]
        T1["Task Descriptor Table"]
        T2["MPU Region Descriptor"]
        T3["Scatter Region Definition"]
        T4["Debug Trace Record"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        S1["shannon_structs.py:add_task_struct"]
        S2["shannon_structs.py:add_mpu_region_struct"]
        S3["shannon_structs.py:add_scatter_struct"]
        S4["shannon_structs.py:add_dbt_struct"]
    end

    T1 --> S1
    T2 --> S2
    T3 --> S3
    T4 --> S4
```

Sources: [shannon_structs.py:111-186]()