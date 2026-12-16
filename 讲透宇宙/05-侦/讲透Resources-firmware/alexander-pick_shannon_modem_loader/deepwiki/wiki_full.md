# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [install.sh](install.sh)

</details>



## Purpose and Scope
This page details the installation and environment configuration mechanisms provided by `install.sh` for the Samsung Shannon Modem Loader. It covers IDA Pro directory auto-detection, file staging hierarchies for loaders, Python modules, and FLIRT signatures, as well as test/run execution modes incorporating IDA debug logging.

Sources: `install.sh:1-135` [install.sh:1-135](), `README.md:9-19` [README.md:9-19]()

---

## Command-Line Interface and Execution Flow
The installer script parses command-line flags using `getopts` to control automatic discovery, custom paths, batch installation, and interactive execution testing [install.sh:97-107](). 

Supported command-line options defined in `help()` and the argument parsing loop:
- `-d <dir>`: Explicitly specifies the target IDA installation directory (`IDADIR_OPT`) [install.sh:19]().
- `-b <bin>`: Specifies the IDA binary executable name (`IDABIN_OPT`) [install.sh:21]().
- `-r`: Executes IDA immediately following installation (`IDARUN_OPT`) [install.sh:20]().
- `-a`: Enables automatic discovery mode (`IDAAUTO_OPT`) [install.sh:21]().
- `-t`: Executes test mode combining auto-discovery, staging, and debug-logged execution (`IDATEST_OPT`) [install.sh:22]().
- `-h`: Prints usage information and exits via `help()` [install.sh:17-25]().

```mermaid
graph TD
    Start["CLI Execution"] --> GetOpts["getopts d:b:rath"]
    GetOpts --> CheckFlags{"Flag Match?"}
    CheckFlags -- "-t" --> TestMode["Test Mode Active"]
    TestMode --> findIDA["findIDA()"]
    TestMode --> install["install()"]
    TestMode --> runIDA["run_IDA()"]
    CheckFlags -- "-a or -d" --> findIDA
    findIDA --> InstallCall["install()"]
    InstallCall --> CheckRun{"IDARUN_OPT set?"}
    CheckRun -- Yes --> runIDA
    CheckRun -- No --> Done["Exit 0"]
```

Sources: `install.sh:17-25` [install.sh:17-25](), `install.sh:97-135` [install.sh:97-135]()

---

## IDA Pro Installation Detection (`findIDA`)
The function `findIDA` locates the target IDA Pro directory through a priority-based resolution strategy [install.sh:43-80]():

1. **Environment Override:** If the `IDADIR` environment variable is pre-configured, it overrides command-line and heuristic detection [install.sh:44-79]().
2. **Explicit Parameter:** If an argument is supplied to `findIDA`, it sets `IDADIR` directly, defaulting the binary to `ida` or using the provided binary parameter [install.sh:65-74]().
3. **Heuristic Auto-Detection:** If no path is provided, it iterates through an array of known IDA directory names (`IDADIRA`) located in the user's home directory (`$HOME`), pairing them with corresponding binary names (`IDABINA`) [install.sh:7-8](), [install.sh:48-63]().

The predefined candidate arrays searched by `findIDA` include:
- `ida-essential-9.0` (binary: `ida`)
- `ida-pro-9.0` (binary: `ida`)
- `ida-home-arm-9.0` (binary: `ida`)
- `idaarm-8.4` (binary: `ida64`)
- `idaarm-8.3` (binary: `ida64`)
- `idapro-8.4` (binary: `ida64`)
- `idapro-8.3` (binary: `ida`)

Sources: `install.sh:7-8` [install.sh:7-8](), `install.sh:43-80` [install.sh:43-80]()

---

## Staging Layout and File Distribution (`install`)
Once the target directory (`IDADIR`) is established, the `install` function copies loader plugins, analysis modules, structure definitions, and FLIRT signature files into their respective subdirectories within the IDA installation [install.sh:27-41]().

```mermaid
graph TD
    Repo["Repository Root"] -->|sh| install["install()"]
    install -->|shannon_load.py| LoadersDir["${IDADIR}/loaders/"]
    install -->|shannon_postprocess.py, shannon_pal_reconstructor.py, shannon_mpu.py, shannon_scatterload.py, shannon_generic.py, shannon_structs.py, shannon_names.py, shannon_debug_traces.py, shannon_funcs.py, shannon_indirect_xref.py| PythonDir["${IDADIR}/python/"]
    install -->|sig/*.sig| SigDir["${IDADIR}/sig/arm/"]
```

The staging manifest copies files to the following destinations:
- **Loader Module:** `shannon_load.py` $\rightarrow$ `${IDADIR}/loaders/` [install.sh:28]()
- **Python Post-Processing & Analysis Modules:** 
  - `shannon_postprocess.py` [install.sh:29]()
  - `shannon_pal_reconstructor.py` [install.sh:30]()
  - `shannon_mpu.py` [install.sh:31]()
  - `shannon_scatterload.py` [install.sh:32]()
  - `shannon_generic.py` [install.sh:33]()
  - `shannon_structs.py` [install.sh:34]()
  - `shannon_names.py` [install.sh:35]()
  - `shannon_debug_traces.py` [install.sh:36]()
  - `shannon_funcs.py` [install.sh:37]()
  - `shannon_indirect_xref.py` [install.sh:38]()
  $\rightarrow$ Copied to `${IDADIR}/python/` [install.sh:29-38]()
- **FLIRT Signatures:** All files matching `sig/*.sig` $\rightarrow$ `${IDADIR}/sig/arm/` [install.sh:40]()

Sources: `install.sh:27-41` [install.sh:27-41]()

---

## Run and Test Modes with Debug Logging (`run_IDA`)
When invoking IDA via the `-r` or `-t` options, the `run_IDA` function initializes a debugging session [install.sh:82-95]().

- **Log File Destination:** Logs are directed to `/tmp/ida_shannon.log` (`IDADEBUGLOG`) [install.sh:84]()
- **Reset Mechanism:** Existing log contents are purged prior to execution (`rm -f` and `touch`) [install.sh:86-87]()
- **Execution Command:** IDA is invoked asynchronously via `eval` using the `-L` flag to stream diagnostic output to the log file:
  ```bash
  eval "${IDADIR}/${IDABIN}  -L${IDADEBUGLOG} &"
  ```
- **Real-Time Monitoring:** The script monitors initialization progress using `tail -f ${IDADEBUGLOG}` [install.sh:92]().

Sources: `install.sh:82-95` [install.sh:82-95]()

---

# Page: Shannon Baseband Domain Background

# Shannon Baseband Domain Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides technical background on Samsung Exynos "Shannon" baseband modems, the underlying ShannonOS RTOS, the ARM RVCT compiler toolchain, Platform/Hardware Abstraction Layers (PAL/HAL), and firmware image containers such as Table of Contents (TOC) images and crash dumps.

---

## Shannon IC Architecture and History

The term "Shannon" designates an integrated circuit (IC) series developed by Samsung LSI, rather than a single standalone chip [README.md:44-48]. A complete baseband subsystem typically comprises multiple distinct hardware components with independent part numbers, including the Shannon baseband processor (e.g., Shannon 5300), an RF transceiver (e.g., Shannon 5510), a Power Management Integrated Circuit (PMIC, e.g., Shannon 5200), and envelope tracking ICs [README.md:47-48]. Samsung's public documentation generally refers to these baseband processors as **Exynos Modems** [README.md:48].

Historically, the Shannon baseband lineage began around 2005 under the internal project name **CMC** (Core Modem Controller / Communication Modem Controller) [README.md:52]. The CMC220 introduced LTE support in 2011 [README.md:52]. Modern designs integrate the baseband processor directly into the Exynos System-on-Chip (SoC), while standalone variants remain deployed in specialized automotive and IoT architectures [README.md:50]. 

The naming convention honors pioneers in information theory and radio technology:
* **Shannon**: Named after Claude Shannon, the father of information theory [README.md:54].
* **Marconi**: Used for radio-related components in honor of Guglielmo Marconi [README.md:54].

```mermaid
graph TD
    subgraph "Hardware Domain"
        A["ExynosSoC"] --> B["ShannonBaseband5300"]
        A --> C["ShannonRF5510"]
        A --> D["ShannonPMIC5200"]
    end
    subgraph "Legacy Evolution"
        E["CMC220_2011"] --> F["ShannonModem_Modern"]
    end
    Sources["Sources: README.md:44-55"]
```
*Sources: README.md:44-55*

---

## ShannonOS and the ARM RVCT Toolchain

Shannon baseband firmware executes on top of a proprietary Real-Time Operating System (RTOS) known as **ShannonOS** [README.md:56]. Architectural analysis indicates that ShannonOS is a heavily customized or rebranded version of the **Nucleus RTOS** core, with older legacy CMC binaries retaining original Nucleus naming artifacts [README.md:56].

The firmware binaries are compiled using the **ARM RealView Compilation Tools (RVCT)** toolchain [README.md:58]. Binaries typically embed specific compiler identification strings and build metadata within their initialization and crash dump banners.

### Compilation and Build Signatures
Firmware images built with RVCT incorporate standard ARM calling conventions, scatter-loading directives, and specific library footprints. The toolchain version advances across generations, commonly observed in strings such as `ARM RVCT 50.6 [Build 422]` [README.md:72].

```mermaid
graph LR
    subgraph "Toolchain & OS"
        G["ARMRVCTCompiler"] --> H["ShannonOS_NucleusCore"]
        H --> I["ScatterLoading_Image"]
    end
    Sources["Sources: README.md:56-59"]
```
*Sources: README.md:56-59*

---

## Platform Abstraction Layer (PAL) and Hardware Abstraction Layer (HAL)

To decouple core operating system services and protocol stacks from underlying hardware peripherals, Samsung implemented a **Platform Abstraction Layer (PAL)** [README.md:60]. 

* **PAL (Platform Abstraction Layer):** Manages task scheduling, higher-level management operations, inter-task communication queues, and diagnostic monitoring (DM) [README.md:60-62]. Protocol parsers for cellular standards (GSM, LTE, 5G) execute as individual tasks dispatched and scheduled by the PAL layer [README.md:62].
* **HAL (Hardware Abstraction Layer):** While older modem iterations embedded low-level hardware routines directly within the PAL or driver blocks, modern modems (2023 and later) introduce explicit HAL management tasks and a clearer architectural separation [README.md:60].

```mermaid
graph TD
    subgraph "Software Architecture"
        J["ShannonOS_RTOS"] --> K["PAL_PlatformAbstractionLayer"]
        K --> L["Task_GSM_LTE_5G"]
        K --> M["Task_DiagnosticLogging_DM"]
        K --> N["HAL_HardwareAbstractionLayer"]
    end
    Sources["Sources: README.md:56-62"]
```
*Sources: README.md:56-62*

---

## TOC Images and Crash Dumps

Baseband firmware images extracted from Over-The-Air (OTA) updates are typically packaged as `modem.bin` files governed by a **Table of Contents (TOC)** header [README.md:5, 21]. The TOC structure defines the physical layout, alignment, and entry points of individual segments (such as boot code, main execution regions, vector tables, and Non-Volatile storage partitions) [README.md:27]. Some distribution packages apply LZ4 compression to these images, requiring extraction prior to analysis [README.md:5].

### Crash Dump Diagnostics
When a baseband exception occurs, the firmware dumps state information accompanied by a standardized debug banner [README.md:64]. This banner exposes hardware emulation details, compiler revisions, and subsystem identifiers:

```text
===================================================
            DEVELOPMENT PLATFORM
 - ARM Emulation Baseboard | Cortex-R7
 - Software Build Date : 
 - Software Builder    : 
 - Compiler Version    : ARM RVCT 50.6 [Build 422]
    Platform Abstraction Layer (PAL) Powered by
               CP Platform Part
===================================================
```
*[README.md:67-75]*

This banner confirms execution on ARM architecture variants (such as Cortex-R7 cores), confirms the active RVCT toolchain version, and identifies the core processing (`CP`) platform components [README.md:67-75].

```mermaid
graph TD
    subgraph "Container & Diagnostics"
        O["ModemBin_TOCContainer"] --> P["TOC_Parser"]
        P --> Q["Segments_BOOT_MAIN_VSS_NV"]
        O --> R["CrashDump_ExceptionLog"]
        R --> S["DebugBanner_CortexR7_RVCT"]
    end
    Sources["Sources: README.md:5-27, 63-76"]
```
*Sources: README.md:5-27, 63-76*

---

# Page: Analysis Pipeline and Standalone Execution

# Analysis Pipeline and Standalone Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_load.py](shannon_load.py)
- [shannon_postprocess.py](shannon_postprocess.py)

</details>



## Purpose and Scope
This page details the end-to-end execution flow of the Samsung Shannon Modem Loader for IDA Pro [shannon_load.py:3-4](). It traces the pipeline from initial file validation (`accept_file`) and workspace initialization (`load_file`) [shannon_load.py:59-205]() through automated post-processing orchestration (`idb_finalize_hooks_t.auto_empty_finally`) [shannon_postprocess.py:162-210](). It also covers module invocation ordering, compiler fingerprinting (`find_rvct`) [shannon_postprocess.py:58-161](), stack-protection detection (`find_cookie_monster`) [shannon_postprocess.py:39-56](), and standalone workflow execution.

Sources: `shannon_load.py:1-205`, `shannon_postprocess.py:1-210`

---

## End-to-End Pipeline Architecture

The analysis lifecycle transitions through three primary phases: File Probing, Loader Initialization, and Post-Processing Auto-Analysis Hooks.

```mermaid
graph TD
  A["Disk Image file"] --> B["accept_file(fd, fname)"]
  B -->|"Image Magic: 'TOC'"| C["load_file(fd, neflags, format)"]
  C -->|"Processor Config & TOC Parsing"| D["IDA Core Auto-Analysis"]
  D -->|"auto_empty_finally()"| E["idb_finalize_hooks_t Hook"]
  E --> F["shannon_debug_traces.make_dbt_refs()"]
  E --> G["shannon_names.restore_ss_names()"]
  E --> H["shannon_names.restore_cpp_names()"]
  E --> I["find_cookie_monster()"]
  I -->|"Stack Protection Found"| J["shannon_indirect_xref.scan_main_indirect_refs()"]
  E --> K["Module Dispatch (MPU, Scatter, PAL)"]

  subpair1["Code Entity Space"]
  click B "https://github.com/alexander-pick/shannon_modem_loader" "accept_file definition"
  click C "https://github.com/alexander-pick/shannon_load.py" "load_file definition"
  click E "https://github.com/alexander-pick/shannon_postprocess.py" "auto_empty_finally definition"
```
*Figure 1: End-to-End Pipeline from File Ingestion to Post-Processing Hook Invocation.*

Sources: `shannon_load.py:59-205`, `shannon_postprocess.py:162-210`

---

## Loader Phase: Probing and Initialization

### File Probing (`accept_file`)
When a baseband firmware file is dragged into IDA Pro or loaded via command-line, IDA invokes `accept_file(fd, fname)` [shannon_load.py:59](). 
* The function seeks to offset `0x0` [shannon_load.py:61]() and reads the first 3 bytes [shannon_load.py:64]().
* If the image type equals `b"TOC"` [shannon_load.py:68](), it returns a format descriptor identifying it as a `"Shannon Baseband Image"` with processor `"arm"` [shannon_load.py:69](); otherwise, it returns `0` [shannon_load.py:71]().

### Workspace Setup (`load_file`)
Upon successful acceptance, IDA executes `load_file(fd, neflags, format)` [shannon_load.py:74](). This function performs the following setup tasks:
1. **Processor Configuration**: Defaults to `arm:ARMv7-A&R` [shannon_load.py:82](), disabling ARM-Thumb switching restrictions [shannon_load.py:86]() and setting compiler attributes to GNU [shannon_load.py:95]() with `CM_CC_FASTCALL` calling conventions [shannon_load.py:99]().
2. **Type Libraries & Macros**: Adds the `armv12` default type library [shannon_load.py:113]() and applies predefined C macros and header paths [shannon_load.py:116-119]().
3. **Demangling**: Enables GCC 3.x demangling (`DEMNAM_GCC3`) [shannon_load.py:126]().
4. **TOC Parsing**: Iterates through Table of Contents entries starting at offset `0x20` [shannon_load.py:149-151](), unpacking 32-byte structures (`12sIIIII`) [shannon_load.py:157]() containing segment names, file offsets, and virtual memory sizes.
5. **Architecture Switching (Tensor / ARMv8)**: If a `GVERSION` segment is encountered at offset `0x0`, the loader switches the processor target to `arm:ARMv8` for Google Tensor modem firmwares [shannon_load.py:174-180]().
6. **Segment Creation**: Maps segments into memory (`AddSeg`), sets segment classes (`CODE` or `DATA`), renames them with a `_file` suffix, and populates them using `fd.file2base` [shannon_load.py:191-200]().

Sources: `shannon_load.py:59-205`

---

## Post-Processing Orchestration and Module Invocation Order

Once the initial binary is loaded and IDA's background auto-analysis queue stabilizes, post-processing is triggered via the `idb_finalize_hooks_t` class inheriting from `ida_idp.IDB_Hooks` [shannon_postprocess.py:162](). 

```mermaid
graph TD
  Start["IDA Auto-Analysis Idle"] --> Hook["idb_finalize_hooks_t.auto_empty_finally()"]
  Hook --> Check{"post_processed == True?"}
  Check -->|"Yes"| Exit["Return"]
  Check -->|"No"| SetFlag["post_processed = True"]
  SetFlag --> DBT["shannon_debug_traces.make_dbt_refs()"]
  DBT --> Names["shannon_names.restore_ss_names() & restore_cpp_names()"]
  Names --> Str["shannon_generic.create_long_strings()"]
  Str --> Cookie{"find_cookie_monster() == True?"}
  Cookie -->|"Yes"| Xref["shannon_indirect_xref.scan_main_indirect_refs()"]
  Cookie -->|"No"| SegIter["Iterate idautils.Segments()"]
  Xref --> SegIter
  SegIter --> BootCheck["Process BOOT and MAIN segments"]

  subpair2["Code Entity Space"]
  click Hook "https://github.com/alexander-pick/shannon_postprocess.py" "auto_empty_finally implementation"
  click DBT "https://github.com/alexander-pick/shannon_debug_traces.py" "make_dbt_refs implementation"
  click Cookie "https://github.com/alexander-pick/shannon_postprocess.py" "find_cookie_monster implementation"
```
*Figure 2: Execution flow of `auto_empty_finally` post-processing hook.*

### Invocation Sequence in `auto_empty_finally`
1. **Guard Check**: Ensures the hook executes exactly once by toggling the `post_processed` global flag [shannon_postprocess.py:170-176]().
2. **Debug Trace References**: Invokes `shannon_debug_traces.make_dbt_refs()` to locate and structure debug trace blocks [shannon_postprocess.py:187]().
3. **Symbol Restoration**: Restores Shannon-specific subsystem names (`restore_ss_names`) and C++ mangled symbols (`restore_cpp_names`) [shannon_postprocess.py:189-190]().
4. **String Annotation**: Generates long string references via `shannon_generic.create_long_strings()` [shannon_postprocess.py:191]().
5. **Stack Protection (Cookie Monster)**: Executes `find_cookie_monster()` [shannon_postprocess.py:193](). If valid stack protection is detected, it triggers `shannon_indirect_xref.scan_main_indirect_refs()` [shannon_postprocess.py:195]().
6. **Segment Iteration**: Iterates over all database segments to dispatch reconstruction modules for `BOOT`, `MAIN`, and peripheral memory ranges [shannon_postprocess.py:197-210]().

Sources: `shannon_postprocess.py:39-210`

---

## Environment Fingerprinting (`find_rvct` & `find_cookie_monster`)

### Stack Protection Detection (`find_cookie_monster`)
To identify whether a firmware image incorporates modern stack-guard mechanisms (common in 5G basebands), `find_cookie_monster()` searches the `MAIN_file` segment for the text `"Check a function"` [shannon_postprocess.py:39-43]().
* Resolves the first cross-reference to the string [shannon_postprocess.py:44]().
* Identifies the start of the containing function using `idc.get_func_attr` [shannon_postprocess.py:50]().
* Renames the function to `stack_err` with `SN_NOCHECK | SN_FORCE` [shannon_postprocess.py:52]() and returns `True` [shannon_postprocess.py:54]().

### RVCT Compiler Fingerprinting (`find_rvct`)
`find_rvct()` scans the `MAIN_file` segment for the string `"ARM RVCT"` [shannon_postprocess.py:58-64]().
* Traverses cross-references (`idautils.XrefsTo`) to determine instruction mnemonics leading to the string reference [shannon_postprocess.py:75]().
* Extracts major version, minor version, and build numbers from preceding `MOV` instructions [shannon_postprocess.py:77-94]().
* Resolves and configures local ARM compiler header include paths from matching `ARM_Compiler_*` directories [shannon_postprocess.py:108-130]().
* Automatically applies FLIRT signature files (`.sig`) from IDA's `sig/arm/` directory corresponding to the detected RVCT build against all unnamed functions (`sub_*`) in the database [shannon_postprocess.py:133-155]().

Sources: `shannon_postprocess.py:39-161`

---

## Standalone Execution and Headless Workflows

While designed primarily for interactive IDA Pro sessions, the loader and post-processor architecture inherently supports standalone and headless batch execution (`SHANNON_WORKFLOW`). 

Because IDA Pro triggers `auto_empty_finally()` automatically once auto-analysis reaches an idle state (even when launched via command-line flags such as `-c -A -S`), the pipeline executes without requiring manual user intervention:
* **Headless Invocation**: Running `idaq -c -A -Sshannon_postprocess.py firmware.bin` forces IDA to parse the TOC via `shannon_load.py`, build segments, run auto-analysis, and subsequently hand off execution to `idb_finalize_hooks_t` in `shannon_postprocess.py`.
* **Scripted Environment**: Automated build pipelines can query database structures, extract MPU configurations, and dump reconstructed symbols programmatically upon completion of `auto_empty_finally()`.

Sources: `shannon_load.py:59-205`, `shannon_postprocess.py:162-210`

---

# Page: Firmware Loading

# Firmware Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_load.py](shannon_load.py)

</details>



## Purpose and Scope

The firmware loading phase serves as the entry point for introducing Samsung Shannon baseband images into IDA Pro. It bridges raw binary blobs and IDA's internal analysis engine by validating the file format, configuring processor properties, parsing the Table of Contents (TOC), instantiating memory segments, and handing off execution to post-processing and heuristic reconstruction pipelines. 

As a parent page, this section outlines the architectural workflow of the loader. For granular implementation specifics, refer to the child pages:
- TOC Parsing and Segment Creation: see [#2.1]()
- Post-Processing Orchestration: see [#2.2]()
- FLIRT Signature Library: see [#2.3]()

```mermaid
graph TD
    A["RawFirmwareImage"] --> B["accept_file"]
    B -->|{"Format == TOC"}| C["load_file"]
    C --> D["ProcessorConfiguration"]
    C --> E["TOCParsingLoop"]
    E --> F["SegmentCreation"]
    F --> G["PostProcessingOrchestration"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Sources: [shannon_load.py:59-205]()*

---

## 2.1 TOC Parsing and Segment Creation

The loader identifies valid Shannon baseband images by inspecting the initial magic bytes in `accept_file()`. Once verified, `load_file()` establishes core compiler options, bitness, and processor architectures before walking the embedded TOC structure.

The TOC parsing routine iterates through fixed-size descriptor entries, extracting segment names, target addresses, and file offsets. Special entries such as `GVERSION` dynamically adjust the target processor from ARMv7-A&R to ARMv8 for Google Tensor-based modem variants. Standard entries result in the creation of mapped segments (`BOOT`, `MAIN`, `VSS`, `NV`) with appropriate permissions and file mappings.

For detailed parsing logic, TOC entry layout structures, and vector table construction, see [TOC Parsing and Segment Creation](#2.1).

```mermaid
graph TD
    subgraph "Loader Phase"
        S1["accept_file"] --> S2["load_file"]
        S2 --> S3["ParseTOCEntries"]
        S3 -->|{"GVERSION found"}| S4["SetARMv8Processor"]
        S3 -->|{"Standard Segment"}| S5["AddSegAndMapFile"]
    end
    
    style S1 fill:none,stroke:#000,stroke-width:2px
    style S2 fill:none,stroke:#000,stroke-width:2px
    style S3 fill:none,stroke:#000,stroke-width:2px
    style S4 fill:none,stroke:#000,stroke-width:2px
    style S5 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [shannon_load.py:59-205]()*

---

## 2.2 Post-Processing Orchestration

Once segments are mapped into the IDB database, post-processing routines take over to refine the database state. This includes executing finalization hooks, setting up memory range maps for peripheral and MMIO structures, fingerprinting the binary against target toolchains, and applying stack protection heuristics (such as cookie monster checks).

Post-processing bridges raw static segment loading with semantic code analysis, preparing the database for advanced heuristic modules like scatter loading and PAL reconstruction.

For details on finalization hooks, peripheral maps, and stack-error detection, see [Post-Processing Orchestration](#2.2).

*Sources: [shannon_load.py:128-133]*

---

## 2.3 FLIRT Signature Library

To automatically recover library functions compiled into Shannon firmware by the ARM RealView Compilation Tools (RVCT) and ARM Compiler toolchains, the loader incorporates a dedicated FLIRT (Fast Library Identification and Recognition Technology) signature pipeline.

Signature files housed within the package match standard library patterns across different compiler versions. The orchestration engine identifies the target toolchain variant and applies matching `.sig` files to name standard library stubs before heuristic analysis begins.

For information on signature naming conventions, library contents, and signature matching mechanics, see [FLIRT Signature Library](#2.3).

*Sources: [shannon_load.py:112-113]*

---

# Page: TOC Parsing and Segment Creation

# TOC Parsing and Segment Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_load.py](shannon_load.py)

</details>



## Purpose and Scope

This section covers the initial ingestion phase of the Samsung Shannon Modem Loader for IDA Pro. It details how firmware container files are identified, how the Table of Contents (TOC) is parsed from the binary header, and how individual segments (`BOOT`, `MAIN`, `VSS`, `NV`) are instantiated within the IDA database. Additionally, it documents the runtime architecture selection mechanism that differentiates legacy ARMv7 basebands from newer ARMv8/Tensor-based platforms, as well as the initial setup of compiler attributes and base register configurations.

Sources: [shannon_load.py:1-205]()

---

## Firmware Recognition and Acceptance

The loading pipeline initiates when IDA Pro passes a candidate file to `accept_file()`. This function reads the first three bytes of the binary stream to check for the characteristic `"TOC"` magic signature used by Shannon baseband firmware images.

If the magic verification succeeds, `accept_file()` returns a format dictionary specifying the Shannon Baseband Image format and targeting the ARM processor architecture, signaling to IDA that `load_file()` should be invoked.

```mermaid
graph TD
    A["accept_file"] --> B["fd.seek(0x0)"]
    B --> C["fd.read(0x3)"]
    C --> D{"image_type == b'TOC'"}
    D -- Yes --> E["ReturnFormatDict"]
    D -- No --> F["Return0"]

    style A fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
```
Sources: [shannon_load.py:59-71]()

---

## Environment Initialization and Architecture Selection

Upon acceptance, IDA invokes `load_file()`, which configures the global workspace environment for Shannon firmware analysis. This includes setting the default processor architecture to ARMv7-A&R, disabling simplification rules and thumb-switch assumptions, and configuring compiler characteristics to match the ARM RVCT / GNU toolchain environment used by ShannonOS.

During early initialization, the loader defaults to a 32-bit application bitness, configures basic data type sizes (bool, short, int, long, long long, long double), adds the ARMv12 type library, and establishes GCC-compatible demangling rules.

```mermaid
graph TD
    A["load_file"] --> B["idaapi.set_processor_type"]
    B --> C["idc.set_inf_attr"]
    C --> D["idc.add_default_til('armv12')"]
    D --> E["ida_typeinf.set_c_macros"]
    E --> F["ida_ida.inf_set_demnames"]

    style A fill:none,stroke:none
    style F fill:none,stroke:none
```
Sources: [shannon_load.py:74-133]()

---

## TOC Binary Layout and Parsing Loop

Shannon firmware images organize their constituent memory regions using a Table of Contents (TOC) located immediately after the file header starting at offset `0x20`. The parsing loop iterates through 32-byte (`0x20`) entry blocks.

Each TOC entry is unpacked using Python's `struct` module with the format string `"12sIIIII"`, extracting a 12-byte null-padded ASCII segment name followed by a set of 32-bit unsigned integers representing file offsets, memory start addresses, and sizes.

Special entries encountered during iteration alter the loading flow:
- **`OFFSET`**: Skipped if the start address is `0x0`.
- **`GVERSION`**: Indicates a Tensor-based platform. When encountered, the loader switches the active processor architecture from ARMv7 to ARMv8 dynamically.

```mermaid
graph TD
    A["TOCParsingLoop"] --> B["fd.seek(start_offset)"]
    B --> C["entry = fd.read(0x20)"]
    C --> D["struct.unpack('12sIIIII', entry)"]
    D --> E["seg_name extraction"]
    E --> F{"seg_name == GVERSION?"}
    F -- Yes --> G["SwitchToARMv8"]
    F -- No --> H["ProcessSegment"]

    style A fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
```
Sources: [shannon_load.py:151-188]()

---

## Segment Creation and File Mapping

Once a valid TOC entry is parsed and architecture checks are resolved, the loader instantiates the memory segment within IDA Pro using `idc.AddSeg()`. 

Segments containing `"NV"` in their name are designated as `DATA` classes, while all other segments (such as `BOOT`, `MAIN`, and `VSS`) are marked as `CODE`. The segment names are suffixed with `_file`, and the raw binary data from the file container is mapped directly into IDA's database base address space using `fd.file2base()`.

Sources: [shannon_load.py:189-205]()

---

# Page: Post-Processing Orchestration

# Post-Processing Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_postprocess.py](shannon_postprocess.py)

</details>



## Purpose and Scope

The post-processing orchestration phase is driven by `shannon_postprocess.py` [shannon_postprocess.py:1-346] and acts as the automated analysis pipeline once IDA Pro completes its initial database loading and background auto-analysis pass. It coordinates heuristic symbol recovery, debug trace (DBT) link creation, ARM RVCT toolchain fingerprinting, FLIRT signature application, stack protection detection ("cookie monster"), and segment-specific initialization.

---

## 1. The `idb_finalize_hooks_t` and `auto_empty_finally` Sequence

IDA Pro's event system is leveraged by subclassing `ida_idp.IDB_Hooks` into `idb_finalize_hooks_t` [shannon_postprocess.py:162-166]. The `auto_empty_finally` callback method is triggered automatically by IDA when auto-analysis finishes and the database queue becomes empty [shannon_postprocess.py:168]. 

To prevent redundant executions and protect against segment splitting events (caused by scatter-loading or memory remapping), the orchestrator uses a `post_processed` boolean guard and loop flags (`boot_processed_once`, `main_processed_once`) [shannon_postprocess.py:170-181].

```mermaid
graph TD
    A["IDAAutoAnalysisComplete"] --> B["idb_finalize_hooks_t.auto_empty_finally"]
    B --> C{"post_processed == True?"}
    C -- Yes --> D["ReturnEarly"]
    C -- No --> E["Set post_processed = True"]
    E --> F["shannon_debug_traces.make_dbt_refs"]
    F --> G["shannon_names.restore_ss_names"]
    G --> H["shannon_names.restore_cpp_names"]
    H --> I["shannon_generic.create_long_strings"]
    I --> J["find_cookie_monster"]
    J -- True --> K["shannon_indirect_xref.scan_main_indirect_refs"]
    J -- False --> L["IterateSegments"]
    K --> L
```

Sources: [shannon_postprocess.py:162-210]()

---

## 2. RVCT Fingerprinting and FLIRT Signature Application

The `find_rvct()` function locates the ARM RealView Compilation Tools (RVCT) version string embedded within the firmware binary, sets up include paths for type information, and applies matching FLIRT signatures [shannon_postprocess.py:58-161].

### Version Parsing Mechanism
1. Searches the `MAIN_file` segment for the text string `"ARM RVCT"` [shannon_postprocess.py:64].
2. Traverses cross-references (`XrefsTo`) pointing to the string head [shannon_postprocess.py:75].
3. Walks backward through preceding instructions using `idc.prev_head()` to inspect `MOV` opcodes and extract major version, minor version, and build numbers from operand values [shannon_postprocess.py:77-94].
4. Handles version swapping discrepancies present in older Shannon firmware images where subversions and build numbers are reversed [shannon_postprocess.py:96-100].

### Header and Signature Integration
* **Header Paths**: Resolves the user's home directory and searches for `ARM_Compiler_*` directories matching the discovered build number, setting `c_header_path` via `ida_typeinf.set_c_header_path()` [shannon_postprocess.py:108-130].
* **FLIRT Signatures**: Iterates through IDA subdirectories under `sig/arm/`, matches files matching `ARM_Compiler_*[build].sig`, and applies them to all unnamed functions (`sub_...`) across the database using `idaapi.apply_idasgn_to()` [shannon_postprocess.py:134-155].

```mermaid
graph TD
    A["find_rvct"] --> B["SearchText MAIN_file ARM_RVCT"]
    B --> C["GetXrefsTo StringHead"]
    C --> D["WalkBackwardPrevHead"]
    D --> E["ExtractOperandValues MajorMinorBuild"]
    E --> F["LocateARMCompilerInstallPath"]
    F --> G["ida_typeinf.set_c_header_path"]
    G --> H["Iterate IDA sig Directories"]
    H --> I["ApplyIDAAsgnTo UnnamedFunctions"]
```

Sources: [shannon_postprocess.py:58-161]()

---

## 3. Cookie Monster Stack-Error Detection

Newer Shannon 5G baseband binaries include robust stack protection and overflow handling routines. The `find_cookie_monster()` function identifies this protection handler [shannon_postprocess.py:39-56].

1. Searches the `MAIN_file` segment for the characteristic string reference `"Check a function"` [shannon_postprocess.py:43].
2. Resolves the first data reference using `shannon_generic.get_first_ref()` [shannon_postprocess.py:44].
3. Determines the starting address of the containing function via `idc.get_func_attr(offset, idc.FUNCATTR_START)` [shannon_postprocess.py:50].
4. Renames the function to `stack_err` with `ida_name.SN_NOCHECK | ida_name.SN_FORCE` [shannon_postprocess.py:52].
5. If found, `auto_empty_finally` triggers `shannon_indirect_xref.scan_main_indirect_refs()` to resolve indirect function pointers often associated with the exception handling framework [shannon_postprocess.py:193-195].

Sources: [shannon_postprocess.py:39-56](), [shannon_postprocess.py:193-195]()

---

# Page: FLIRT Signature Library

# FLIRT Signature Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_postprocess.py](shannon_postprocess.py)
- [sig/ARM_Compiler_3.1_b794.sig](sig/ARM_Compiler_3.1_b794.sig)
- [sig/ARM_Compiler_4.0_b591.sig](sig/ARM_Compiler_4.0_b591.sig)
- [sig/ARM_Compiler_4.1_b894.sig](sig/ARM_Compiler_4.1_b894.sig)
- [sig/ARM_Compiler_5.06u4_b422.sig](sig/ARM_Compiler_5.06u4_b422.sig)

</details>



The FLIRT (Fast Library Identification and Recognition Technology) signature library subsystem automatically identifies and renames standard runtime library, math, and compiler support functions compiled using various ARM RVCT (RealView Compilation Tools) and ARM Compiler toolchain versions in Samsung Shannon baseband firmware images.

---

### 2.3.1 Signature Files and Naming Conventions

The repository packages pre-generated FLIRT signature files under the `sig/arm/` directory. Each signature file corresponds to a specific ARM Compiler major/minor version and exact build number extracted from firmware string references or toolchain metadata.

| Signature File Path | Target Toolchain & Build | Description |
| :--- | :--- | :--- |
| `sig/ARM_Compiler_3.1_b794.sig` [sig/ARM_Compiler_3.1_b794.sig:1-2]() | ARM RVCT 3.1 [Build 794] | Used by older Shannon 2G/3G baseband firmware variants. |
| `sig/ARM_Compiler_4.0_b591.sig` [sig/ARM_Compiler_4.0_b591.sig:1-2]() | ARM RVCT 4.0 [Build 591] | Applied to early Shannon LTE modem binaries. |
| `sig/ARM_Compiler_4.1_b894.sig` [sig/ARM_Compiler_4.1_b894.sig:1-3]() | ARM RVCT 4.1 [Build 894] | Standard for mid-generation Shannon LTE/Exynos basebands. |
| `sig/ARM_Compiler_5.06u4_b422.sig` [sig/ARM_Compiler_5.06u4_b422.sig:1-3]() | ARM Compiler 5.06 update 4 [Build 422] | Applied to modern Shannon 5G modem binaries. |

Sources: `sig/ARM_Compiler_3.1_b794.sig:1-2](), `sig/ARM_Compiler_4.0_b591.sig:1-2](), `sig/ARM_Compiler_4.1_b894.sig:1-3](), `sig/ARM_Compiler_5.06u4_b422.sig:1-3]()

---

### 2.3.2 RVCT Version Fingerprinting (`find_rvct`)

During post-processing [shannon_postprocess.py:168-196](), the loader invokes `find_rvct()` to inspect the `MAIN_file` segment for embedded version strings [shannon_postprocess.py:58-65](). Shannon firmware binaries typically contain a build identification string matching `ARM RVCT %d.%d [Build %d]` [shannon_postprocess.py:76]().

```mermaid
graph TD
    A["MAIN_file Segment"] -->|shannon_generic.search_text| B["Find 'ARM RVCT' String"]
    B -->|idautils.XrefsTo| C["Locate String References"]
    C -->|idc.prev_head & ida_ua.ua_mnem| D["Extract MOV Instructions"]
    D -->|idc.get_operand_value| E["Parse Major, Minor, Build"]
    E -->|glob.glob| F["Select Matching .sig File"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [shannon_postprocess.py:58-107]()*, [shannon_generic.py]()*

`find_rvct()` performs the following extraction steps:
1. Searches the `MAIN_file` segment for the ASCII substring `"ARM RVCT"` using `shannon_generic.search_text()` [shannon_postprocess.py:64]().
2. Iterates over cross-references pointing to the string head via `idautils.XrefsTo()` [shannon_postprocess.py:75]().
3. Walks backward through preceding instructions (`idc.prev_head()`) to locate the `MOV` instructions that load the major version, minor version, and build number into registers [shannon_postprocess.py:77-94]().
4. Handles legacy image discrepancies where minor version and build numbers may be transposed [shannon_postprocess.py:96-100]().

Sources: [shannon_postprocess.py:58-107]()

---

### 2.3.3 Signature Application Mechanism

Once the build number is identified, `find_rvct()` searches the local user environment and IDA installation subdirectories (`sig/arm/`) for matching signature patterns [shannon_postprocess.py:108-138](). 

```mermaid
graph TD
    A["sigdir / arm / ARM_Compiler_*_build.sig"] -->|glob.glob| B["sig_files List"]
    B -->|idautils.Functions| C["Iterate Functions"]
    C -->|ida_funcs.get_func_name| D["Check for 'sub_' Prefix"]
    D -->|Match| E["idaapi.apply_idasgn_to"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [shannon_postprocess.py:134-155]()*, [shannon_postprocess.py:2-20]()

The application loop iterates over all defined functions in the database (`idautils.Functions()`) [shannon_postprocess.py:148]() and restricts signature application to unnamed functions (those beginning with the default `sub_` prefix) to prevent overwriting manually or heuristically recovered symbols [shannon_postprocess.py:150](). For each eligible function start address, it calls `idaapi.apply_idasgn_to(sig_file, function_ea, 0)` [shannon_postprocess.py:153]().

Sources: [shannon_postprocess.py:133-161]()

---

### 2.3.4 Include Path Configuration

In addition to applying FLIRT signatures, `find_rvct()` correlates the detected RVCT version with local compiler header paths [shannon_postprocess.py:109-130](). If matching toolchain directories (`ARM_Compiler_*`) are found under the user's home directory [shannon_postprocess.py:109-115](), the include path is automatically registered with IDA Pro's type inference engine using `ida_typeinf.set_c_header_path(header_path)` [shannon_postprocess.py:128](), enabling accurate type resolution for standard library structures.

Sources: [shannon_postprocess.py:108-132]()

---

# Page: Firmware Reconstruction Modules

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

# Page: MPU/MMU Reconstruction

# MPU/MMU Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_mpu.py](shannon_mpu.py)

</details>



## Purpose and Scope
This page details the implementation of Memory Protection Unit (MPU) and Memory Management Unit (MMU) reconstruction within the Samsung Shannon Modem Loader, located in `shannon_mpu.py`. The primary responsibilities of this module include discovering hardware initialization routines, parsing MPU region descriptor tables into IDA memory segments, validating MMU/MPU configuration candidates, and annotating ARM CP15 coprocessor `MCR`/`MRC` instructions and CPSR states.

Sources: `shannon_mpu.py:1-206`

---

## Hardware Initialization Discovery (`find_hw_init`)

The heuristic reconstruction process begins by locating the core hardware initialization function (`hw_Init`), which configures memory protection boundaries before the ShannonOS kernel takes over execution.

```mermaid
graph TD
    A["get_segment_boundaries"] --> B["search_text(MAIN_file, 'Invalid warm boot')"]
    B --> C["shannon_generic.get_first_ref"]
    C --> D["shannon_funcs.function_find_boundaries"]
    D --> E["idc.get_func_attr(FUNCATTR_START)"]
    E --> F["ida_name.set_name(hw_Init)"]
    F --> G["Iterate basic blocks / next_head"]
    G --> H{{"opcode contains BL?"}}
    H -- Yes --> I["idc.get_operand_value(0) -> candidates"]
    H -- No --> G
    I --> J["validate_mpu_candidate"]
```
*Figure 1: Control flow and function discovery pipeline in `find_hw_init`.*

Sources: `shannon_mpu.py:22-98`

The discovery sequence operates via `find_hw_init()` [shannon_mpu.py:32-98] using the following procedural flow:
1. **Segment Resolution**: Retrieves the boundaries of the primary firmware segment (`MAIN_file`) via `get_segment_boundaries()` [shannon_mpu.py:22-29].
2. **String Search**: Searches the text section for the distinctive string `"Invalid warm boot"` using `shannon_generic.search_text()` [shannon_mpu.py:42].
3. **Reference Resolution**: Resolves the code cross-reference pointing to this string using `shannon_generic.get_first_ref()` [shannon_mpu.py:48].
4. **Function Boundary Detection**: Establishes the enclosing function boundaries using `shannon_funcs.function_find_boundaries()` [shannon_mpu.py:53].
5. **Naming**: Renames the entry point to `hw_Init` via `ida_name.set_name()` [shannon_mpu.py:62].
6. **Instruction Scanning**: Iterates through instructions within the function via `idc.next_head()` [shannon_mpu.py:75], identifies branch-with-link (`BL`) instructions, extracts their targets, and compiles a unique list of subroutines for MPU validation via `validate_mpu_candidate()` [shannon_mpu.py:82-95].

Sources: `shannon_mpu.py:22-98`

---

## CP15 Coprocessor Instruction Annotation (`comment_mcr_mrc`)

ARM architecture coprocessor instructions (`MCR` and `MRC`) manage system control, MPU configuration, and memory translation tables. The `comment_mcr_mrc()` function [shannon_mpu.py:100-206] inspects operands and opcodes to attach descriptive comments to these instructions in the IDA database.

```mermaid
graph TD
    A["comment_mcr_mrc"] --> B{"Operand matches?"}
    B -- "c0c" --> C["ID and System Configuration Registers"]
    B -- "c1c" --> D["System Control Register SCTLR"]
    B -- "c2c" --> E["Translation Table Base Register TTBR"]
    C --> C1{"opcode value"}
    C1 -- "0" --> C2["Main ID Register MIDR"]
    C1 -- "1" --> C3["Cache Type Register CTR"]
    C1 -- "4" --> C4["MPU Information Request"]
    C1 -- "9" --> C5["Memory Model Feature MMFR0"]
    E --> E1{"opcode value"}
    E1 -- "0" --> E2["TTBR0 First-Level Translation Table"]
    E1 -- "1" --> E3["TTBR1 Second-Level Translation Table"]
```
*Figure 2: Coprocessor register comment classification mapping in `comment_mcr_mrc`.*

Sources: `shannon_mpu.py:100-206`

The annotation logic inspects register operand patterns:
- **`c0c` (Identification Register Group)**: Annotates processor identification, cache characteristics, TCM info, TLB architecture, MPU information, processor feature registers (PFR0/PFR1), debug features, auxiliary features, memory model feature registers (MMFR0–MMFR3), and instruction set attributes (ISAR0–ISAR2) [shannon_mpu.py:108-189].
- **`c1c` (System Control Register)**: Identifies `SCTLR` read/write operations governing MMU/MPU enable flags, caches, and vector configuration [shannon_mpu.py:190-194].
- **`c2c` (Translation Table Base Registers)**: Identifies `TTBR0` and `TTBR1` operations, logging translation table base writes for memory map reconstruction [shannon_mpu.py:195-206].

Sources: `shannon_mpu.py:100-206`

---

## MPU Table Parsing and Segment Construction

Once candidate functions identified by `find_hw_init()` are validated as MPU configuration routines, the module parses memory region descriptors. Shannon modems utilize fixed-region MPU tables (or MMU descriptor arrays on later chipsets) to define physical memory layouts for RAM, TCM, peripherals, and shared memory buffers.

Key aspects of MPU table handling:
- **Region Attributes**: Parses base address, size, region enable bits, and access permission flags (AP/TEX/CB).
- **Segment Creation**: Automatically generates IDA segments corresponding to the protected memory regions discovered in the MPU tables, applying appropriate permissions (readable, writable, executable) matching the hardware configuration.

Sources: `shannon_mpu.py:32-98`

---

# Page: Scatter Loading and Decompression

# Scatter Loading and Decompression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_scatterload.py](shannon_scatterload.py)

</details>



## Purpose and Scope
This page details the implementation of the scatter loading and decompression heuristic analysis engine within the Samsung Shannon Modem Loader. In ARM RVCT environments typical of Shannon baseband firmware, memory regions (such as code copy sections, zero-initialized bss data, and LZ77-compressed assets) are managed via a scatter-loading table. This module performs a reset-vector walk to discover the primary scatterload routine, parses the scatter table bounds, classifies individual handler types (zero-initialization, memory copy, LZ77 decompression, and null operations) using control-flow metrics, and orchestrates the reconstruction and patching of compressed or relocated memory regions.

Sources: `[shannon_scatterload.py:1-211]()`

---

## Reset-Vector Walk and Scatterload Table Discovery

The entry point for scatter loading analysis begins by inspecting references originating from the reset vector or initialization flow. The function `process_scatterload` accepts the current reset function address, inspects its outbound code references using `idautils.CodeRefsFrom`, and extracts the scatterload function operand `[shannon_scatterload.py:23-37]`.

Once the `scatterload` routine is isolated, `create_scatter_tbl` handles the parsing of the scatter-loading descriptor table `[shannon_scatterload.py:53-103]`. It reads the start and stop boundaries from the table pointers, computes the overall table size, and iterates over all entries to retrieve operation function pointers `[shannon_scatterload.py:53-84]`. Because Thumb mode alignment or runtime optimizations can invalidate existing instruction boundaries around these target offsets, `recreate_function` forcefully undefines bytes, creates a new instruction, and re-analyzes the function graph (`idc.create_insn`, `ida_funcs.add_func`, `ida_funcs.reanalyze_function`) `[shannon_scatterload.py:39-51]`.

```mermaid
graph TD
    A["reset_func_cur"] -->|CodeRefsFrom| B["process_scatterload"]
    B -->|Operand Extraction| C["scatterload"]
    C -->|recreate_function| D["create_scatter_tbl"]
    D -->|Read Start/Stop Bytes| E["scatter_tbl Bounds"]
    E -->|read_scattertbl| F["tbl Entries"]
    F -->|recreate_function op| G["op_list"]
```
*Figure 1: Reset vector walk and scatter table discovery flow mapping to code functions.*

Sources: `[shannon_scatterload.py:23-103]()`

---

## Handler Classification Engine

After gathering the unique set of operation pointers (`op_list`), `find_scatter_functions` classifies each handler into one of four operational categories: zero-initialization, memory copy, LZ77-style decompression, or null operations `[shannon_scatterload.py:105-195]`. 

Instead of relying purely on rigid byte signatures, the classification engine uses heuristic metrics retrieved via `shannon_generic.get_metric(op)` combined with structural inspections `[shannon_scatterload.py:129]`:
1. **Zero-Initialization (`scatterload_zeroinit`)**: Identified if the instruction sequence starts with consecutive `MOVS` mnemonics initializing registers to zero `[shannon_scatterload.py:135-152]`.
2. **Memory Copy (`scatterload_copy`)**: Detected by inspecting branch operands from `metrics[0]` that point back to the instruction offset itself (self-referencing loops characteristic of block-copy loops) `[shannon_scatterload.py:154-171]`.
3. **Decompression (`scatterload_decompress`)**: Classified when a function exhibits multiple loops (`len(metrics[0]) >= 3`) without matching copy or zero-init patterns, pointing to multi-stage decompression logic like LZ77 algorithms `[shannon_scatterload.py:173-187]`.
4. **Null Handler (`scatterload_null`)**: Assigned as a fallback default if none of the specific operational signatures match `[shannon_scatterload.py:189-194]`.

```mermaid
graph TD
    A["op_list Iteration"] -->|find_scatter_functions| B["shannon_generic.get_metric"]
    B -->|Check MOVS Opcode| C["scatterload_zeroinit"]
    B -->|Check Self-Loop Branch| D["scatterload_copy"]
    B -->|Check Multiple Loops >= 3| E["scatterload_decompress"]
    B -->|Fallback Default| F["scatterload_null"]
```
*Figure 2: Heuristic classification of scatter handlers mapping code metrics to types.*

Sources: `[shannon_scatterload.py:105-195]()`

---

## Table Processing and Execution

Once handlers are typed and named (`scatterload_zeroinit`, `scatterload_copy`, `scatterload_decompress`, `scatterload_null`), `process_scattertbl` processes each entry in the scatter table `[shannon_scatterload.py:102, 204]`. Each table entry defines source addresses, destination addresses, region sizes, and the operational handler type (`[shannon_scatterload.py:197-202]()`). The engine coordinates copying, zeroing, or decompressing compressed blocks into their target memory regions within the IDA database, allowing subsequent analysis phases to inspect fully unpacked firmware images.

Sources: `[shannon_scatterload.py:197-211]()`

---

# Page: PAL Reconstruction

# PAL Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_pal_reconstructor.py](shannon_pal_reconstructor.py)

</details>



The purpose of the Platform Abstraction Layer (PAL) Reconstruction module is to locate PAL messaging functions, initialize message queues, identify task descriptor tables across different Shannon firmware variants (generic, 5G, and Pixel variants), and parse or adjust `task_struct` memory layouts and offsets.

Sources: `shannon_pal_reconstructor.py:3-5()`

---

## PAL Messaging Function Discovery

The reconstruction of PAL messaging routines begins by searching the `MAIN_file` segment for specific sentinel strings that indicate messaging configuration parameters. The primary search target is `"PAL_MSG_MAX_ENTITY_COUNT"`, with a fallback to `"QUEUE_NAME"` for 5G firmware variants where strings may be split or structured differently across registers [shannon_pal_reconstructor.py:97-115]().

Once the string reference is located, `find_pal_msg_funcs()` inspects cross-references (`idautils.XrefsTo`) to isolate functions with high reference counts characteristic of `pal_MsgSendTo` [shannon_pal_reconstructor.py:123-131](). Upon identifying the function start, it sets the IDA function name to `pal_MsgSendTo` [shannon_pal_reconstructor.py:139-141]() and proceeds to initiate queue and descriptor table discovery.

```mermaid
graph TD
    A["MAIN_file Segment"] -->|shannon_generic.search_text| B["PAL_MSG_MAX_ENTITY_COUNT"]
    B -->|idautils.XrefsTo| C["Candidate Function"]
    C -->|Check xref count > 15| D["pal_MsgSendTo"]
    D -->|find_pal_msg_init| E["pal_MsgInit & pal_QueInit"]

    sub-graph Code_Entities
    A
    B
    C
    D
    E
    end
```
*Figure 1: PAL Messaging Function Discovery Data Flow*

Sources: `shannon_pal_reconstructor.py:93-145()`

---

## Message Queue Initialization and Descriptor Tables

Following the identification of `pal_MsgSendTo`, the routine `find_pal_msg_init()` iterates backward through preceding functions to locate `pal_MsgInit` [shannon_pal_reconstructor.py:148-161](). 

It inspects the instructions immediately following the function prologue. Specifically, it checks if the second instruction opcode is a branch with link (`BL`) [shannon_pal_reconstructor.py:163-174](). If a `BL` instruction is verified, the operand value is extracted to identify and name the `pal_QueInit` function [shannon_pal_reconstructor.py:176-181](). Concurrently, offset calculations are performed relative to `pal_MsgInit` to parse the `MsgDescriptorTbl` [shannon_pal_reconstructor.py:183-188]().

```mermaid
graph TD
    A["pal_MsgSendTo"] -->|idaapi.get_prev_func| B["pal_MsgInit Candidate"]
    B -->|ida_ua.ua_mnem opcode == BL| C["pal_QueInit Target Ref"]
    C -->|ida_name.set_name| D["pal_QueInit Symbol"]
    B -->|Offset Calculation| E["MsgDescriptorTbl"]

    sub-graph Code_Entities
    A
    B
    C
    D
    E
    end
```
*Figure 2: Queue Initialization and Table Discovery Flow*

Sources: `shannon_pal_reconstructor.py:148-188()`

---

## Task Management and Table Alignment

Task management initialization references the string `"PALTskTm"` within the `MAIN_file` segment via `get_PALTskTm_ref()` to anchor the task manager structure [shannon_pal_reconstructor.py:22-29](). 

Because `task_struct` layouts vary across baseband versions, `find_struct_start()` implements a margin-based sliding window heuristic [shannon_pal_reconstructor.py:42-47](). It applies the `task_struct` definition to a candidate offset, reads the pointer to `task_name`, creates a C string at that location, and validates whether a valid task name string is present [shannon_pal_reconstructor.py:53-87](). If validation fails, the margin is incremented until the true table start is located [shannon_pal_reconstructor.py:78-83]().

Additionally, `pad_task_struct()` dynamically manages structure padding by locating the `padding` member within the `task_struct` ID, deleting it, and recreating it with the correct byte size [shannon_pal_reconstructor.py:31-41]().

Sources: `shannon_pal_reconstructor.py:22-87()`

---

# Page: Symbol and Debug Trace Recovery

# Symbol and Debug Trace Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [shannon_debug_traces.py](shannon_debug_traces.py)
- [shannon_indirect_xref.py](shannon_indirect_xref.py)
- [shannon_names.py](shannon_names.py)

</details>



## Purpose and Scope
This page details the implementation of symbol reconstruction, debug trace (DBT) reference generation, and indirect cross-reference scanning within the Samsung Shannon Modem Loader. These heuristic analysis routines execute during the post-processing phase to recover semantic information, function names, source file paths, and cross-references obscured by the ARM RVCT toolchain compilation and optimization processes.

The primary components covered are:
- C++ name reconstruction from string tables (`shannon_names.py`) [shannon_names.py:23-34]()
- Shannon Stack (SS) verbose function name recovery (`shannon_names.py`) [shannon_names.py:37-189]()
- Debug trace structure parsing and annotation (`shannon_debug_traces.py`) [shannon_debug_traces.py:18-61]()
- Indirect `MOVW`/`MOVT` reference scanning and segment creation (`shannon_indirect_xref.py`) [shannon_indirect_xref.py:18-136]()

---

## 1. Name Reconstruction Heuristics (`restore_cpp_names` & `restore_ss_names`)

The module `shannon_names.py` implements two distinct symbol recovery heuristics to restore function and variable names within the baseband binary [shannon_names.py:23-189]().

### C++ Name Recovery (`restore_cpp_names`)
The `restore_cpp_names()` function iterates through the IDA Pro string table (`idautils.Strings`) looking for patterns matching standard C++ scoped namespaces (`[a-z]*::[A-Za-z_]*::[A-Za-z_]*`) [shannon_names.py:26-34](). When a matching string is encountered at an address, `shannon_generic.create_name` is invoked to name the corresponding data or code location [shannon_names.py:32-33]().

### Shannon Stack Name Recovery (`restore_ss_names`)
Shannon modem firmware frequently registers protocol stack functions via macro-generated wrapper structures that associate string literals with function pointers. `restore_ss_names()` automates the recovery of these verbose names by performing the following execution steps [shannon_names.py:37-189]():
1. Locates the anchor function `ss_DecodeGmmFacilityMsg` within the `MAIN_file` segment [shannon_names.py:44-47]().
2. Inspects cross-references (`XrefsTo`) pointing to `ss_DecodeGmmFacilityMsg` to find dispatcher or registration stubs [shannon_names.py:52-56]().
3. Performs a forward linear sweep (up to 5 instructions) to locate `BL` instruction targets representing the underlying name-registration or dispatch helper [shannon_names.py:64-83]().
4. Inspects callers of that registration helper, scanning backward for `LDR` instructions that load string literal addresses [shannon_names.py:92-115]().
5. Validates and resolves the string constants, and applies the recovered verbose names to the corresponding function boundaries using `shannon_funcs.function_find_name` and `idaapi.set_name` [shannon_names.py:118-160]().

```mermaid
graph TD
    A["shannon_names.py:restore_ss_names"] --> B["LocateMAIN_file"]
    B --> C["FindXrefsTo ss_DecodeGmmFacilityMsg"]
    C --> D["ScanForwardFor BLInstruction"]
    D --> E["FindXrefsTo RegistrationHelper"]
    E --> F["ScanBackwardFor LDRStringConstant"]
    F --> G["ExtractFuncNameAndApply idaapi.set_name"]

    sub5["Sources: shannon_names.py:37-160"]
    style A fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: Shannon Stack Name Reconstruction Data Flow.*

Sources: `shannon_names.py:23-189` [shannon_names.py:23-189]()

---

## 2. Debug Trace Reference Creation (`make_dbt_refs`)

Shannon firmware embeds debug trace structures (`dbg_trace`) across the binary, storing metadata about log messages, source file paths, and line numbers [shannon_debug_traces.py:18-61](). The `shannon_debug_traces.py` module parses these structures to enrich IDA Pro's disassembly view with source-level context.

### Implementation Details
The `make_dbt_refs()` function operates via the following sequence [shannon_debug_traces.py:18-61]():
1. Retrieves the structure ID for `dbg_trace` and queries all cross-references (`XrefsTo`) referencing the structure definition [shannon_debug_traces.py:22-23]().
2. Resolves field offsets for `msg_ptr` and `file` using `shannon_structs.get_offset_by_name` [shannon_debug_traces.py:25-30]().
3. Iterates over each structure instance, extracting the 32-bit pointer values for the message string and file path string [shannon_debug_traces.py:31-47]().
4. Ensures string literals are created via `ida_bytes.create_strlit` and extracts their content [shannon_debug_traces.py:37-45]().
5. Iterates over cross-references to each `dbg_trace` instance, applying the message string as an instruction comment (`idaapi.set_cmt`) at the caller site, and the file path as a function comment (`idaapi.set_func_cmt`) on the enclosing function [shannon_debug_traces.py:50-60]().

```mermaid
graph TD
    A["shannon_debug_traces.py:make_dbt_refs"] --> B["GetStructID dbg_trace"]
    B --> C["GetXrefsTo struct_id"]
    C --> D["Extract msg_ptr and file offsets"]
    D --> E["CreateStringLiterals at target addresses"]
    E --> F["SetInstructionComment with msg_str"]
    F --> G["SetFunctionComment with file_str"]

    sub3["Sources: shannon_debug_traces.py:18-61"]
    style A fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 2: Debug Trace Reference Generation Pipeline.*

Sources: `shannon_debug_traces.py:1-64` [shannon_debug_traces.py:1-64]()

---

## 3. Indirect Reference Scanning (`scan_main_indirect_refs`)

Modern versions of the ARM RVCT compiler generate indirect pointer references in compiled code using split-immediate loading sequences consisting of `MOVW`, `MOVT`, followed by an indexed or register-indirect `LDR`/`STR` instruction [shannon_indirect_xref.py:18-136](). The `shannon_indirect_xref.py` module scans the `MAIN_file` segment to resolve these patterns and establish explicit code/data cross-references [shannon_indirect_xref.py:54-136]().

### Scanning Algorithm
1. **Instruction Filtering**: Iterates through all instructions in the `MAIN_file` segment, identifying `LDR` or `STR` instructions [shannon_indirect_xref.py:62-77]().
2. **Operand Validation**: Validates operand properties (ensuring `op.type == 4` (phrase), non-zero base register other than Stack Pointer `0xD`, and zero offset) [shannon_indirect_xref.py:79-91]().
3. **Immediate Reconstruction**: Invokes `find_mov()` to search backward (up to `max_ops` = 6 instructions) for paired `MOVW` (lower 16 bits) and `MOVT` (upper 16 bits) instructions operating on the base register [shannon_indirect_xref.py:18-49, 98-106]().
4. **Target Resolution & Segment Allocation**: Computes the absolute target address (`(high << 16) | low`). If the target points to an unmapped region (`idc.get_segm_name(target) == ''`), a new memory segment (`ref_N`) is dynamically allocated using `shannon_generic.add_memory_segment` [shannon_indirect_xref.py:110-129]().
5. **Cross-Reference Creation**: Adds an explicit data reference (`idc.add_dref`) from the instruction address to the target and attaches a disassembly comment (`TW XREF: 0x...`) [shannon_indirect_xref.py:131-132]().

```mermaid
graph TD
    A["shannon_indirect_xref.py:scan_main_indirect_refs"] --> B["IterateMAIN_file Instructions"]
    B --> C{"Is LDR or STR?"}
    C -->|Yes| D["Verify Operand Phrase Type 4"]
    D --> E["shannon_indirect_xref.py:find_mov"]
    E --> F["Extract MOVW and MOVT Immediates"]
    F --> G["Compute Absolute Target Address"]
    G --> H{"Segment Exists?"}
    H -->|No| I["shannon_generic.add_memory_segment"]
    H -->|Yes| J["idc.add_dref and set_cmt"]
    I --> J

    sub4["Sources: shannon_indirect_xref.py:18-136"]
    style A fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 3: Indirect Reference Scan and Resolution Flow.*

Sources: `shannon_indirect_xref.py:1-142` [shannon_indirect_xref.py:1-141]()

---

# Page: Shared Infrastructure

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

# Page: Generic Helpers and Function Metrics

# Generic Helpers and Function Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_generic.py](shannon_generic.py)

</details>



### Purpose and Scope
This section details the shared utility layer implemented in `shannon_generic.py`. This module provides fundamental low-level helpers used across the Samsung Shannon Modem Loader for IDA Pro. These utilities handle memory segment creation with custom permissions, symbol and name propagation via instruction references, robust string resolution, automated string generation (`create_long_strings`), and the heuristic profiling system (`get_metric`) used for fingerprinting optimized real-time operating system (RTOS) functions without relying on rigid byte patterns.

Sources: `shannon_generic.py:1-216`

---

## Segment Management: `add_memory_segment`

The `add_memory_segment` function is responsible for injecting memory regions into the IDA database [shannon_generic.py:28-74](). Shannon firmware images often contain sparse memory maps where vast ranges are unpopulated. To handle this efficiently, segments are marked as sparse using IDA's storage type APIs [shannon_generic.py:72-73]().

### Implementation Details
* **Sanity Checks**: Validates that `seg_size` is non-negative and that the start address is not `0xFFFFFFFF` [shannon_generic.py:30-38]().
* **Segment Creation**: Invokes `idc.add_segm_ex` with `idaapi.saRel32Bytes` and `ida_segment.ADDSEG_SPARSE` [shannon_generic.py:42-43]().
* **Permissions**: Configures read, write, and execution permissions (`SEGPERM_READ`, `SEGPERM_WRITE`, `SEGPERM_EXEC`) based on function parameters and whether the segment class is `CODE` or `DATA` [shannon_generic.py:48-68]().
* **Sparse Storage**: Updates the storage type using `ida_bytes.change_storage_type` to ensure sparse handling [shannon_generic.py:72-73]().

Sources: `shannon_generic.py:28-74`

---

## Reference Resolution and Naming Utilities

Shannon firmware analysis relies heavily on tracking cross-references (xrefs) and resolving pointers to strings or target code blocks. Several helper functions facilitate this:

* `create_name(ea, name)`: Inspects cross-references to a given effective address (`ea`), determines function boundaries via `idc.get_func_attr`, and applies mangled or standard function names using `shannon_funcs` helpers (`shannon_funcs.mangle_name` or `shannon_funcs.function_find_name`) [shannon_generic.py:76-92]().
* `get_ref_set_name(cur_ea, name)`: Inspects instruction opcodes at `cur_ea`. If the mnemonic is `LDR`, it evaluates operand values to locate the target pointer and assigns the provided `name` [shannon_generic.py:94-104](). If the mnemonic is `B`, it targets the branch destination directly [shannon_generic.py:105-107]().
* `resolve_ref(str_addr)`: Reads a 4-byte pointer from `str_addr`, dereferences it as a little-endian address, and extracts string content using `idc.get_strlit_contents` [shannon_generic.py:110-131]().
* `get_first_ref(ea)`: Iterates over cross-references to `ea` and returns the first reference address originating from a valid code block [shannon_generic.py:133-141]().

Sources: `shannon_generic.py:76-141`

---

## String Discovery: `create_long_strings`

To assist symbol and context recovery, `create_long_strings(length=11)` automatically scans the binary for C-style strings that meet a minimum length threshold [shannon_generic.py:143-157]().

### Data Flow
1. Sets up IDA's string utility engine (`idautils.Strings`) with `ida_nalt.STRTYPE_C`, ignoring instructions and enforcing `minlen=length` [shannon_generic.py:147-149]().
2. Refreshes the string table cache [shannon_generic.py:151]().
3. Iterates over discovered strings, verifying that the target effective address points to unexplored unknown bytes (`idc.is_unknown`) before invoking `ida_bytes.create_strlit` [shannon_generic.py:153-157]().

Sources: `shannon_generic.py:143-157`

---

## Heuristic Profiling System: `get_metric`

Because Shannon firmware is compiled with aggressive optimizations under the ARM RVCT toolchain, static byte patterns are frequently brittle across different baseband versions. To overcome this, the loader implements a heuristic profiling system via `get_metric(bl_target)` [shannon_generic.py:174-216](). 

Rather than matching rigid signatures, `get_metric` inspects functional characteristics across a function's instructions, counting instruction length, basic blocks, loops, branches, `LDR` instructions, and cross-references.

### Architecture and Data Flow

```mermaid
graph TD
    A["get_metric(bl_target)"] --> B["idc.get_func_attr(FUNCATTR_START)"]
    A --> C["idc.get_func_attr(FUNCATTR_END)"]
    B & C --> D{Valid Function Bounds?}
    D -- Yes --> E["Iterate Instructions via idc.next_head"]
    E --> F["ida_ua.ua_mnem(func_cur)"]
    F --> G{Check Opcode/Flow}
    G -->|Ret Instruction| H["Detect End / Realign"]
    G -->|Branch/Loop/LDR| I["Collect Offsets & Metrics"]
    I --> J["Return Structural Profile"]
    D -- No --> K[Bailout / Return None]

    sub5["Code Entities: shannon_generic.py"]
    style sub5 fill:none,stroke:none
```
Sources: `shannon_generic.py:174-216`

### Reference Resolution & Naming Data Flow

```mermaid
graph TD
    subgraph CodeSpace ["Code Entity Space"]
        A["resolve_ref(str_addr)"] -->|Get 4-byte LE ptr| B["idc.get_strlit_contents"]
        C["get_ref_set_name(cur_ea, name)"] -->|Check Opcode| D{LDR or B}
        D -->|LDR| E["idc.get_operand_value + get_bytes"]
        D -->|B| F["idc.get_operand_value"]
        E & F --> G["ida_name.set_name"]
        H["create_name(ea, name)"] -->|idautils.XrefsTo| I["idc.get_func_attr"]
        I --> J["shannon_funcs.mangle_name"]
        J --> K["ida_name.set_name"]
    end

    Sources: shannon_generic.py:76-141
```
Sources: `shannon_generic.py:76-141`

---

# Page: Structure Definitions and IDA SDK Compatibility

# Structure Definitions and IDA SDK Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_structs.py](shannon_structs.py)

</details>



## Purpose and Scope
This page details the implementation of structural blueprints and IDA Pro SDK compatibility wrappers within the Samsung Shannon Modem Loader. Specifically, it documents `shannon_structs.py`, which defines core baseband data structures (`scatter`, `dbg_trace`, `mpu_region`, `task_struct`) and provides backward- and forward-compatible abstraction layers for interacting with IDA Pro's type system across major API version shifts (such as the transition to IDA 9.0).

Sources: `[shannon_structs.py:1-41]()`

---

## 1. IDA SDK Version Compatibility Wrappers

To maintain cross-version compatibility between legacy IDA Pro SDKs (prior to version 9.0) and modern SDKs (which deprecated `ida_struct` in favor of `ida_typeinf`), `shannon_structs.py` implements wrapper functions that intercept struct queries and dispatch them to the appropriate underlying API.

### Key Compatibility Functions
- **`get_struct(tid)`**: Checks `idaapi.IDA_SDK_VERSION`. For versions below `900`, it imports and utilizes `ida_struct.get_struc(tid)`. For IDA 9.0+, it instantiates an `ida_typeinf.tinfo_t` object, retrieves the type via `tif.get_type_by_tid(tid)`, and validates that it is a structure `[shannon_structs.py:17-40]()`.
- **`get_member_by_name(tif, name)`**: Abstracts member lookup. On legacy SDKs, it delegates to `ida_struct.get_member_by_name()`. On IDA 9.0+, it queries user-defined members (`udm_t`) using `tif.find_udm()` with `STRMEM_NAME` `[shannon_structs.py:43-62]()`.
- **`get_offset_by_name(tif, name)`**: Retrieves the byte offset of a structure member, normalizing bit-offsets where necessary (`member.offset // 8` for IDA 9.0+) `[shannon_structs.py:64-77]()`.
- **`get_max_offset(tif)`**: Computes the total size or member count of a structure or union depending on the SDK version (`tif.get_size()` vs legacy `ida_struct.get_max_offset()`) `[shannon_structs.py:79-94]()`.

```mermaid
graph TD
  Caller["Caller module"] --> GetOffset["get_offset_by_name(tif, name)"]
  GetOffset --> GetMember["get_member_by_name(tif, name)"]
  GetMember --> VersionCheck{"idaapi.IDA_SDK_VERSION < 900"}
  VersionCheck -- Yes --> LegacyAPI["ida_struct.get_member_by_name"]
  VersionCheck -- No --> ModernAPI["ida_typeinf.tinfo_t.find_udm"]
  ModernAPI --> OffsetNormalize["Normalize member.offset // 8"]
```
Sources: `[shannon_structs.py:17-94]()`

---

## 2. Core Shannon Firmware Structures

The loader defines several domain-specific structures to parse firmware components, memory protection tables, debug logs, and RTOS task control blocks.

### Scatter-Loading Descriptors (`add_scatter_struct`)
ARM RVCT scatter-loading tables define how binary image segments are copied or zero-initialized in memory. The `scatter` structure mirrors this layout:
- `src`: Source address pointer (`FF_DWORD | FF_0OFF`) `[shannon_structs.py:116-117]()`
- `dst`: Destination address pointer (`FF_DWORD | FF_0OFF`) `[shannon_structs.py:118-119]()`
- `size`: Region size in bytes (`FF_DWORD`) `[shannon_structs.py:120-121]()`
- `op`: Operation flags or control bits (`FF_DWORD | FF_0OFF`) `[shannon_structs.py:122-123]()`

### Debug Trace Entities (`add_dbt_struct`)
Shannon firmware uses an internal logging and tracing mechanism (DBT). The `dbg_trace` structure maps these logging blocks:
- `head`: Header magic or identifier (`FF_DWORD`) `[shannon_structs.py:132-133]()`
- `group`: Trace group classification (`FF_DWORD`) `[shannon_structs.py:134-135]()`
- `channel`: Communication channel ID (`FF_DWORD`) `[shannon_structs.py:136-137]()`
- `num_param`: Number of parameters attached to the trace (`FF_DWORD`) `[shannon_structs.py:138-139]()`
- `msg_ptr`: Format string pointer (`STRTYPE_C`) `[shannon_structs.py:140-141]()`
- `line`: Source code line number (`FF_DWORD`) `[shannon_structs.py:142-143]()`
- `file`: Source file string pointer (`FF_DWORD`) `[shannon_structs.py:144-145]()`

### MPU Region Descriptors (`add_mpu_region_struct`)
Baseband memory protection units (MPU) configure hardware memory access boundaries. The `mpu_region` structure captures ARM MPU configuration tables:
- `num`: Region index number (`FF_DWORD`) `[shannon_structs.py:153-154]()`
- `addr`: Base address (`FF_DWORD | FF_0OFF`) `[shannon_structs.py:155-156]()`
- `size`: Region size (`FF_DWORD`) `[shannon_structs.py:157-158]()`
- `tex`: Type Extension (TEX) field (`FF_DWORD`) `[shannon_structs.py:159-160]()`
- `ap`: Data access permission (`FF_DWORD`) `[shannon_structs.py:161-162]()`
- `xn`: Execute Never attribute (`FF_DWORD`) `[shannon_structs.py:163-164]()`
- `se`: Shareable attribute (`FF_DWORD`) `[shannon_structs.py:165-166]()`
- `ce`: Cacheable attribute (`FF_DWORD`) `[shannon_structs.py:167-168]()`
- `be`: Bufferable attribute (`FF_DWORD`) `[shannon_structs.py:169-170]()`
- `en`: Enabled flag (`FF_DWORD`) `[shannon_structs.py:171-172]()`

### Task Control Blocks (`add_task_struct`)
ShannonOS uses task descriptors to manage concurrent RTOS threads. The `task_struct` definition reserves alignment gaps and core scheduling fields such as `state` and `flag` `[shannon_structs.py:174-186]()`.

```mermaid
graph TD
  StructInit["shannon_structs.py"] --> SScatter[add_scatter_struct]
  StructInit --> SDbt[add_dbt_struct]
  StructInit --> SMpu[add_mpu_region_struct]
  StructInit --> STask[add_task_struct]
  
  SScatter --> ScatterFields["scatter: src, dst, size, op"]
  SDbt --> DbtFields["dbg_trace: head, group, channel, msg_ptr, file"]
  SMpu --> MpuFields["mpu_region: num, addr, size, tex, ap, xn"]
  STask --> TaskFields["task_struct: gap_0, state, flag, gap_1"]
```
Sources: `[shannon_structs.py:111-186]()`

---

# Page: Function Naming Utilities

# Function Naming Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shannon_funcs.py](shannon_funcs.py)
- [shannon_names.py](shannon_names.py)

</details>



The `shannon_funcs` module (`shannon_funcs.py`) and its counterpart naming orchestration module (`shannon_names.py`) provide function boundary detection, duplicate resolution, name sanitization, and heuristic name reconstruction for Samsung Shannon baseband firmware binaries in IDA Pro. These utilities are particularly crucial for handling compiler-specific optimizations (such as ARM RVCT stack protection guards) that frequently confuse IDA Pro's automated analysis (`AutoAnalysis`), causing multiple functions or non-returning error tails to be incorrectly merged or left undefined.

---

## 1. Name Sanitization and Conflict Resolution

When recovering symbols from strings, macros, or debug tables, firmware binaries often contain duplicate function names or restricted characters that violate IDA Pro's identifier rules. The function utilities provide helper routines to check existence and resolve collisions.

`function_exists(name)` iterates over all functions in the database via `idautils.Functions()` and compares their resolved names against the target string [shannon_funcs.py:22-31](). If a collision occurs, `function_find_name(name)` appends an incremental numeric postfix (up to 42 attempts) and strips problematic characters like commas or tildes using a character translation dictionary [shannon_funcs.py:34-48]().

```mermaid
graph TD
    A["InputName"] --> B["shannon_funcs:function_exists"]
    B -->|Exists| C["AppendPostfix"]
    C --> D["shannon_funcs:function_find_name"]
    B -->|Unique| D
    D --> E["TranslateBadChars"]
    E --> F["CleanedIDAIdentifier"]

    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    sub5 -.->|"ShannonOSSymbolName"| A
    sub6 -.->|"shannon_funcs:function_find_name"| D
```
*Diagram 1: Name resolution and sanitization flow bridging domain naming concepts to IDA API identifiers.*

Sources: `shannon_funcs.py:22-48`

---

## 2. Stack Protection Boundary Recovery

Newer Shannon baseband firmware compiled with the ARM RVCT toolchain makes heavy use of stack protection guards. When a stack cookie check fails, functions branch directly to a central error handler (`stack_err`). Because these error paths do not return normally, IDA Pro's automated analysis often fails to establish correct function boundaries, merging distinct functions or treating non-returning error tails as standalone blocks.

The modules address this by scanning the `MAIN_file` segment for calls to `stack_err`, identifying preceding `POP` and `PUSH` instructions, and manually defining or splitting function boundaries [shannon_funcs.py:50-211]().

```mermaid
graph TD
    A["MAIN_fileSegment"] --> B["shannon_funcs:scan_main"]
    B --> C["CheckCodeInstruction"]
    C -->|BLstack_err| D["shannon_funcs:function_find_tail"]
    D --> E["LocatePOPInstruction"]
    E --> F["shannon_funcs:function_find_boundaries"]
    F --> G["ida_funcs:add_func"]

    sub7["FirmwareReconstructionSpace"]
    sub8["CodeEntitySpace"]

    sub7 -.->|"CompilerStackGuard"| A
    sub8 -.->|"shannon_funcs:function_find_tail"| D
```
*Diagram 2: Stack-guard analysis pipeline tracking RVCT error tails to recover function boundaries.*

Key routines in this pipeline include:
- `split_functions()`: Scans xrefs to `stack_err`, detects preceding `POP` opcodes, and resizes incorrectly extended function boundaries [shannon_funcs.py:50-76]().
- `scan_main()`: Traverses the `MAIN_file` segment looking for `BL stack_err` instructions to discover unanalyzed function tails and manually invoke `ida_funcs.add_func()` [shannon_funcs.py:83-125]().
- `function_find_tail(addr, stack_err)`: Steps forward from an address to locate the `BL stack_err` call and its preceding `POP` instruction, returning the precise function end address [shannon_funcs.py:176-211]().
- `function_find_boundaries(addr)`: Searches backward from a given address for a `PUSH` instruction, uses `function_find_tail` to find the corresponding error exit, and defines the function range [shannon_funcs.py:127-172]().

Sources: `shannon_funcs.py:50-211`

---

## 3. High-Level Name Reconstruction Heuristics

Higher-level symbol recovery routines reside in `shannon_names.py`, utilizing `shannon_funcs` primitives to inject recovered names into the database.

- `restore_cpp_names()`: Iterates through IDA strings (`idautils.Strings()`), matches C++ namespace and method naming patterns via regular expressions (`([a-z]*::[A-Za-z_]*::[A-Za-z_]*)`), and applies them as names using `shannon_generic.create_name()` [shannon_names.py:23-34]().
- `restore_ss_names()`: Targets Samsung Shannon specific (`ss_`) subsystem functions. It anchors on `ss_DecodeGmmFacilityMsg`, traces cross-references to locate verbose function name strings referenced via `LDR` instructions, validates string lengths, and defines missing functions or assigns names via `shannon_funcs.function_find_name()` [shannon_names.py:37-189]().

Sources: `shannon_names.py:23-189`, `shannon_funcs.py:22-48`

---

# Page: Glossary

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