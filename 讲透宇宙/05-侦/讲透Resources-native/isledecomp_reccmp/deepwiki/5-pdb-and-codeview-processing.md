<!-- source: DeepWiki mcp.deepwiki.com · repo isledecomp/reccmp · page 5 PDB and CodeView Processing · fetched 2026-11-16 -->

# PDB and CodeView Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/intro.md](docs/intro.md)
- [reccmp/cvdump/analysis.py](reccmp/cvdump/analysis.py)
- [reccmp/cvdump/parser.py](reccmp/cvdump/parser.py)
- [reccmp/cvdump/runner.py](reccmp/cvdump/runner.py)
- [reccmp/tools/cvdump.py](reccmp/tools/cvdump.py)
- [setup.cfg](setup.cfg)
- [tests/test_compare_ingest_cvdump.py](tests/test_compare_ingest_cvdump.py)
- [tests/test_cvdump_lines.py](tests/test_cvdump_lines.py)
- [tests/test_cvdump_sections.py](tests/test_cvdump_sections.py)

</details>



The `reccmp` toolset relies on the extraction of rich debug information from Program Database (PDB) files to perform accurate binary comparisons. This process is centered around `cvdump.exe`, a Microsoft utility that dumps CodeView records into a textual format, which is then parsed and analyzed by `reccmp` [reccmp/cvdump/runner.py:53-104]().

This system bridges the gap between raw binary addresses and the high-level semantic constructs (functions, classes, variables) used in C++ source code.

## System Architecture

The processing pipeline follows a linear flow from the PDB file to a structured collection of "nodes" representing binary entities.

### CodeView Processing Flow
The following diagram illustrates how `reccmp` transforms PDB data into internal models.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PDB["PDB File (Debug Symbols)"]
        CV_TXT["CodeView Text Dump"]
    end

    subgraph "Code Entity Space"
        Runner["Cvdump Runner reccmp/cvdump/runner.py"]
        Parser["CvdumpParser reccmp/cvdump/parser.py"]
        Types["CvdumpTypesParser reccmp/cvdump/types.py"]
        Symbols["CvdumpSymbolsParser reccmp/cvdump/symbols.py"]
        Analysis["CvdumpAnalysis reccmp/cvdump/analysis.py"]
        Nodes["CvdumpNode Objects"]
    end

    PDB --> Runner
    Runner -- "invokes cvdump.exe" --> CV_TXT
    CV_TXT --> Parser
    Parser --> Types
    Parser --> Symbols
    Parser --> Analysis
    Analysis --> Nodes
```
Sources: [reccmp/cvdump/runner.py:95-104](), [reccmp/cvdump/parser.py:112-125](), [reccmp/cvdump/analysis.py:140-151]()

## Cvdump Execution and Parsing

The `Cvdump` class manages the execution of the bundled `cvdump.exe` utility [reccmp/cvdump/runner.py:53-56](). On Linux systems, it automatically prefixes the command with `wine` to ensure compatibility [reccmp/cvdump/runner.py:90-93]().

The utility is invoked with specific `DumpOpt` flags to extract different sections of the PDB:
*   `LINES`: Maps virtual addresses to source code line numbers [reccmp/cvdump/parser.py:134-153]().
*   `SYMBOLS`: Detailed information on functions, local variables, and stack frames [reccmp/cvdump/parser.py:124]().
*   `GLOBALS`: Global and static variable definitions [reccmp/cvdump/parser.py:169-182]().
*   `PUBLICS`: Mangled names for exported symbols, vtables, and string constants [reccmp/cvdump/parser.py:154-167]().
*   `TYPES`: Type definitions (classes, structs, enums) used for data comparison [reccmp/cvdump/parser.py:123]().

For details on the execution environment and section-specific regex patterns, see [Cvdump Runner and Parser](#5.1).

Sources: [reccmp/cvdump/runner.py:12-30](), [reccmp/cvdump/parser.py:112-128]()

## Type Reconstruction

A critical component of the PDB processing is the `CvdumpTypesParser`. This parser processes the `TYPES` section to reconstruct the C++ type hierarchy [reccmp/cvdump/parser.py:123](). It handles complex CodeView leaves such as classes, structures, and field lists to determine the memory layout of objects.

This information is vital for `reccmp-datacmp`, as it allows the tool to unpack raw binary data into human-readable fields based on the original struct definitions.

For details on type reconstruction and scalar mapping, see [CodeView Type System](#5.2).

Sources: [reccmp/cvdump/parser.py:123]()

## Symbol Collation and Analysis

The `CvdumpAnalysis` class acts as the final aggregator [reccmp/cvdump/analysis.py:140-142](). It takes the disparate information from the parser (addresses from `PUBLICS`, sizes from `SECTION CONTRIBUTIONS`, and names from `SYMBOLS`) and merges them into `CvdumpNode` objects [reccmp/cvdump/analysis.py:51-78]().

### Entity Classification
`CvdumpAnalysis` uses name heuristics and section data to classify entities into `EntityType` enums:
*   **Functions**: Identified via mangled names containing parameter info [reccmp/cvdump/analysis.py:112-118]().
*   **Vtables**: Detected via the `??_7` prefix in decorated names [reccmp/cvdump/analysis.py:86-89]().
*   **Strings**: Identified via `??_C@_0` (ASCII) or `??_C@_1` (Wide) prefixes [reccmp/cvdump/analysis.py:97-101]().
*   **Floats**: Identified via `__real@` prefixes, where the size is often encoded in the symbol name (e.g., `__real@4` for 4-byte floats) [reccmp/cvdump/analysis.py:103-110]().

### Symbol-to-Node Mapping
This diagram shows how different CodeView record types are associated with internal `reccmp` entities.

```mermaid
graph LR
    subgraph "CodeView Records"
        S_GPROC32["S_GPROC32 (Function)"]
        S_GDATA32["S_GDATA32 (Global)"]
        S_PUB32["S_PUB32 (Public Symbol)"]
    end

    subgraph "reccmp Analysis"
        Node["CvdumpNode reccmp/cvdump/analysis.py"]
        E_FUNC["EntityType.FUNCTION"]
        E_DATA["EntityType.DATA"]
        E_VTABLE["EntityType.VTABLE"]
    end

    S_GPROC32 --> Node
    S_GDATA32 --> Node
    S_PUB32 --> Node

    Node --> E_FUNC
    Node --> E_DATA
    Node --> E_VTABLE
```
Sources: [reccmp/cvdump/analysis.py:51-118](), [reccmp/cvdump/parser.py:80-89]()

## Child Pages
*   [Cvdump Runner and Parser](#5.1) — Detailed look at `cvdump.exe` invocation, Wine integration, and the regex-based parsing of PDB sections.
*   [CodeView Type System](#5.2) — Deep dive into the reconstruction of C++ types and the handling of forward references in CodeView.

Sources: [reccmp/cvdump/runner.py:53-104](), [reccmp/cvdump/analysis.py:140-151]()

---

