<!-- source: DeepWiki mcp.deepwiki.com · repo alexander-pick/shannon_modem_loader · page 3 Firmware Reconstruction Modules · fetched 2026-11-16 -->

# Firmware Reconstruction Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_mpu.py](shannon_mpu.py)
- [shannon_pal_reconstructor.py](shannon_pal_reconstructor.py)
- [shannon_scatterload.py](shannon_scatterload.py)

</details>



## Purpose and Scope

The firmware reconstruction phase executes heuristic analysis modules to rebuild high-level structures, memory protection maps, task management tables, and symbol namespaces from raw Shannon baseband binary images. Because Samsung Shannon firmware lacks standard debugging symbols or rich metadata headers in many sections, these modules apply pattern matching, control-flow metrics, and structural profiling to lift raw machine code into structured IDA databases.

As a parent page, this section provides a high-level overview of the reconstruction pipeline and links to dedicated child pages for deep technical mechanics.

For detailed analysis, refer to the child pages:
- [MPU/MMU Reconstruction](#3.1)
- [Scatter Loading and Decompression](#3.2)
- [PAL Reconstruction](#3.3)
- [Symbol and Debug Trace Recovery](#3.4)

```mermaid
graph TD
    sub5["Firmware Reconstruction Pipeline"]
    sub5 -->|"[shannon_mpu.py:32-62]"| MPU["find_hw_init & MPU Parsing"]
    sub5 -->|"[shannon_scatterload.py:23-37]"| SCT["process_scatterload & Decompression"]
    sub5 -->|"[shannon_pal_reconstructor.py:93-145]"| PAL["find_pal_msg_funcs & Task Tables"]
    sub5 -->|"[shannon_modem_loader.py]"| SYM["Symbol & DBT Recovery"]

    style sub5 fill:none,stroke:#000,stroke-width:2px
    style MPU fill:none,stroke:#000,stroke-width:1px
    style SCT fill:none,stroke:#000,stroke-width:1px
    style PAL fill:none,stroke:#000,stroke-width:1px
    style SYM fill:none,stroke:#000,stroke-width:1px
```
Sources: `shannon_mpu.py:32-62`, `shannon_scatterload.py:23-37`, `shannon_pal_reconstructor.py:93-145`

---

## 3.1 MPU/MMU Reconstruction

The MPU and MMU reconstruction module locates hardware initialization routines and analyzes memory protection configurations. By searching for specific initialization strings such as `"Invalid warm boot"`, the module identifies `find_hw_init` (`[shannon_mpu.py:32-62]()`) and traces branch targets to discover Memory Protection Unit (MPU) setup functions. 

Additionally, the module inspects ARM coprocessor instructions via `comment_mcr_mrc` (`[shannon_mpu.py:100-205]()`) to annotate system control registers, translation table base registers (`TTBR0`/`TTBR1`), and feature identification registers (`MIDR`, `CTR`, `MMFR0`).

For a comprehensive walkthrough of MPU segment parsing, MMU candidate validation, and CP15 MCR/MRC annotation, see [MPU/MMU Reconstruction](#3.1).

Sources: `shannon_mpu.py:32-62`, `shannon_mpu.py:100-205`

---

## 3.2 Scatter Loading and Decompression

Shannon firmware utilizes scatter loading tables to copy, zero-initialize, or decompress segments from ROM/flash storage into execution memory during early boot. The scatter loading module begins its walk from the reset vector, resolving `process_scatterload` (`[shannon_scatterload.py:23-37]`) to locate the master scatter table pointer.

Once the scatter table is discovered via `create_scatter_tbl` (`[shannon_scatterload.py:54-102]`), the module evaluates individual entry handlers and classifies them into `scatterload_zeroinit`, `scatterload_copy`, `scatterload_decompress`, or `scatterload_null` using control-flow metrics (`[shannon_scatterload.py:105-195]`).

For details on reset-vector walking, handler classification, LZ77 decompression routines, and byte patching, see [Scatter Loading and Decompression](#3.2).

Sources: `shannon_scatterload.py:23-37`, `shannon_scatterload.py:54-102`, `shannon_scatterload.py:105-195`

---

## 3.3 PAL Reconstruction

The Platform Abstraction Layer (PAL) reconstruction module maps out ShannonOS task structures, message queues, and inter-task communication primitives. By searching for strings like `"PAL_MSG_MAX_ENTITY_COUNT"` or `"QUEUE_NAME"`, `find_pal_msg_funcs` (`[shannon_pal_reconstructor.py:93-145]`) identifies messaging entry points and navigates backward to locate `pal_MsgInit` and `pal_QueInit` (`[shannon_pal_reconstructor.py:148-185]`).

The module then aligns task tables using `find_struct_start` (`[shannon_pal_reconstructor.py:46-87]`) and populates `task_struct` layouts across generic, 5G, and Pixel firmware variants.

```mermaid
graph TD
    sub6["PAL Reconstruction Flow"]
    sub6 -->|"Search string"| A["find_pal_msg_funcs [shannon_pal_reconstructor.py:93-145]"]
    A -->|"Locate init"| B["find_pal_msg_init [shannon_pal_reconstructor.py:148-185]"]
    B -->|"Scan offsets"| C["find_struct_start [shannon_pal_reconstructor.py:46-87]"]
    C -->|"Apply layout"| D["task_struct & Task Tables"]

    style sub6 fill:none,stroke:#000,stroke-width:2px
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
Sources: `shannon_pal_reconstructor.py:46-87`, `shannon_pal_reconstructor.py:93-145`, `shannon_pal_reconstructor.py:148-185`

For details on task descriptor tables and task parsing, see [PAL Reconstruction](#3.3).

---

## 3.4 Symbol and Debug Trace Recovery

Symbol and Debug Trace (DBT) recovery handles the reconstruction of mangled C++ symbols, subsystem name tables, and crash debugging traces. Utilizing heuristics implemented in helper utilities, the recovery engine restores subsystem strings (`restore_ss_names`) and C++ symbols (`restore_cpp_names`), establishes references for debug trace blocks, and performs indirect cross-reference scanning to link unreferenced functions back into the call graph.

For full implementation details on name restoration heuristics, debug trace reference creation, and cross-reference scanning, see [Symbol and Debug Trace Recovery](#3.4).

Sources: `shannon_modem_loader.py`

---

