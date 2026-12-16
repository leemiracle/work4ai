<!-- source: DeepWiki mcp.deepwiki.com · repo alexander-pick/shannon_modem_loader · page 2 Firmware Loading · fetched 2026-11-16 -->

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

