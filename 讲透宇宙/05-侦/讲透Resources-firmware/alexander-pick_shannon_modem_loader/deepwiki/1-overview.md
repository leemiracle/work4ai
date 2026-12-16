<!-- source: DeepWiki mcp.deepwiki.com · repo alexander-pick/shannon_modem_loader · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [shannon_load.py](shannon_load.py)
- [shannon_postprocess.py](shannon_postprocess.py)

</details>



The Samsung Shannon Modem Loader is a specialized IDA Pro and IDA Home plugin designed to load, parse, and reverse-engineer Samsung Exynos baseband firmware images (`modem.bin`) [README.md:1-5](). The codebase automates the tedious aspects of baseband analysis—such as Table of Contents (TOC) parsing, segment creation [shannon_load.py:149-205](), ARM RVCT compiler fingerprinting [shannon_postprocess.py:58-107](), MPU/MMU reconstruction [shannon_postprocess.py:29](), scatter loading decompression [shannon_postprocess.py:30](), and Platform Abstraction Layer (PAL) task recovery [shannon_postprocess.py:27]().

```mermaid
graph TD
    A["modem.bin"] --> B["accept_file\nshannon_load.py"]
    B --> C["load_file\nshannon_load.py"]
    C --> D["IDB Initialization & Auto Analysis"]
    D --> E["idb_finalize_hooks_t\nshannon_postprocess.py"]
    E --> F["Post-Processing Analysis Pipeline"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: High-level architectural flow from raw firmware binary to post-processed database.*

Sources: `shannon_load.py:59-205`, `shannon_postprocess.py:162-196`

---

## 1.1. Installation and Setup

The loader package includes an automated installation script (`install.sh`) that detects local IDA Pro installations across multiple operating systems, stages the core loader script (`shannon_load.py`), Python support modules, and FLIRT signature libraries (`sig/`) into the appropriate IDA user directories [README.md:10-19](). The installer supports flexible configuration modes including command-line path specification (`-d`), automated detection (`-a`), execution (`-r`), and combined test modes (`-t`) with logging enabled.

For detailed instructions on configuring your environment, staging files, and running test suites with debug logging, see [Installation and Setup](#1.1).

Sources: `README.md:9-24`

---

## 1.2. Shannon Baseband Domain Background

Samsung Shannon baseband processors (historically derived from CMC architectures and integrated into Exynos SoCs or standalone modem chips) run **ShannonOS**, a real-time operating system closely related to Nucleus RTOS [README.md:44-58](). Firmware images are compiled using the ARM RVCT toolchain [README.md:58]() and organized around a Table of Contents (TOC) header structure containing segments such as `BOOT`, `MAIN`, `VSS`, and `NV` [shannon_load.py:153-196](). A Platform Abstraction Layer (PAL) manages tasks, queues, and low-level hardware interactions [README.md:60-62]().

```mermaid
graph TD
    subgraph "Firmware Image"
        TOC["TOC Header\nshannon_load.py"]
        BOOT["BOOT Segment"]
        MAIN["MAIN Segment"]
        NV["NV/VSS Segments"]
    end
    subgraph "Execution Domain"
        OS["ShannonOS / Nucleus"]
        PAL["Platform Abstraction Layer\nshannon_pal_reconstructor.py"]
        MPU["MPU / MMU Maps\nshannon_mpu.py"]
        TASKS["PAL Tasks & Queues"]
    end
    TOC --> BOOT
    TOC --> MAIN
    TOC --> NV
    MAIN --> OS
    OS --> PAL
    PAL --> MPU
    PAL --> TASKS

    style TOC fill:none,stroke:#000,stroke-width:2px
    style PAL fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Domain architecture connecting raw TOC firmware images to ShannonOS and PAL abstractions.*

Sources: `shannon_load.py:149-205`, `shannon_postprocess.py:27-30`, `README.md:44-76`

For an in-depth exploration of baseband history, ShannonOS internals, crash dump layouts, and RVCT compilation traits, see [Shannon Baseband Domain Background](#1.2).

Sources: `README.md:44-76`, `shannon_load.py:1-205`

---

## 1.3. Analysis Pipeline and Standalone Execution

The architecture operates in two primary phases: an initial loading phase executed by `accept_file` and `load_file` in `shannon_load.py`, followed by an extensive post-processing phase orchestrated via IDA's `idb_finalize_hooks_t` and `auto_empty_finally` callback in `shannon_postprocess.py` [shannon_load.py:59-205](), [shannon_postprocess.py:162-196](). Once IDA completes its initial auto-analysis, the post-processor systematically restores debug traces (`make_dbt_refs`), demangles C++ and supplementary service symbols (`restore_cpp_names`, `restore_ss_names`), unpacks compressed scatterload regions, reconstructs MPU/MMU memory maps, and identifies PAL tasks.

For a comprehensive walkthrough of the end-to-end execution order, module invocation sequences, and standalone testing workflows (`SHANNON_WORKFLOW`), see [Analysis Pipeline and Standalone Execution](#1.3).

Sources: `shannon_load.py:59-205`, `shannon_postprocess.py:35-346`

---

