<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/diaphora · page 6 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codecut/cc_base.py](codecut/cc_base.py)
- [codecut/cc_main.py](codecut/cc_main.py)
- [doc/examples/hooks/debug_helper.py](doc/examples/hooks/debug_helper.py)
- [doc/examples/hooks/hooks_example1.py](doc/examples/hooks/hooks_example1.py)
- [doc/examples/hooks/hooks_example2.py](doc/examples/hooks/hooks_example2.py)
- [extras/README.md](extras/README.md)
- [jkutils/IDAMagicStrings.py](jkutils/IDAMagicStrings.py)
- [scripts/patch_diff_vulns.py](scripts/patch_diff_vulns.py)

</details>



This document provides a high-level overview of specialized functionality and extension mechanisms in Diaphora. These features allow for deep customization of the export/diffing pipeline, automated vulnerability detection during patch analysis, and the reconstruction of high-level source information from stripped binaries.

## Hooks System

The hooks system allows users to customize Diaphora's behavior without modifying the core codebase. By defining a class and registering it in a `HOOKS` export, users can intercept the lifecycle of both the export and diffing processes.

### Hook Lifecycle and Integration

The following diagram illustrates how custom hooks (e.g., `CMyHooks` or `CDebuggingHelper`) bridge the gap between Diaphora's internal execution and user-defined logic.

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        Filter["'Only export syscalls'"]
        Normalize["'Standardize build strings'"]
        Log["'Monitor export progress'"]
    end

    subgraph "Code Entity Space (diaphora_ida.py / diaphora.py)"
        direction TB
        ExportFunc["CIDABinDiff.read_function()"]
        Heuristics["CBinDiff.apply_heuristics()"]
        MatchLoop["CBinDiff.diff()"]
    end

    subgraph "Hook Implementation (scripts/hooks/)"
        HookClass["CMyHooks / CDebuggingHelper"]
        BExport["before_export_function()"]
        AExport["after_export_function()"]
        OMatch["on_match()"]
    end

    Filter -.-> BExport
    Normalize -.-> AExport
    Log -.-> HookClass

    ExportFunc --> BExport
    BExport --> ExportFunc
    ExportFunc --> AExport
    AExport --> ExportFunc
    MatchLoop --> OMatch
    OMatch --> MatchLoop
```
Sources: [doc/examples/hooks/hooks_example1.py:25-70](), [doc/examples/hooks/hooks_example2.py:11-109](), [doc/examples/hooks/debug_helper.py:11-49]()

For details, see [Hooks System](#6.1).

## Patch Analysis

Diaphora includes specialized logic for vulnerability research, specifically targeting the identification of security fixes in patches. This is primarily handled by the `CVulnerabilityPatches` class.

### Detection Mechanisms
The system performs analysis at three levels:
*   **Pseudocode Patterns**: Uses the `PATTERNS` list (containing strings like `cpy`, `alloc`, `ProbeForRead`) to find "unsafe" function usage [scripts/patch_diff_vulns.py:18-28]().
*   **Size Check Detection**: The `search_for_added_size_check` method identifies new `if` statements containing comparison operators from the `COMPARISONS` list [scripts/patch_diff_vulns.py:109-123]().
*   **Assembly Signedness**: Detects changes between signed and unsigned branch instructions (e.g., `jl` to `jb`) using the `SIGNED_UNSIGNED_LIST` [scripts/patch_diff_vulns.py:43-53]().

Results are aggregated into `CVulnSearchResults` and presented in a dedicated UI chooser [scripts/patch_diff_vulns.py:33-41]().

For details, see [Patch Analysis](#6.2).

## CodeCut and Module Boundaries

CodeCut is an integrated toolset designed to identify object file or module boundaries within a single monolithic binary. This is particularly useful for analyzing static libraries or firmware.

### Boundary Identification Workflow

```mermaid
graph LR
    subgraph "Binary Entities"
        Functions["Functions (ea)"]
        Xrefs["Xrefs / Callgraph"]
    end

    subgraph "CodeCut Engine (codecut/)"
        LFA["lfa.analyze()"]
        MaxCut["maxcut.analyze()"]
        Naming["modnaming.guess_module_names()"]
    end

    subgraph "Output Artifacts"
        CSV["_cc_results.csv"]
        GV["_mod_graph.gv"]
        MAP["_map.map"]
    end

    Functions --> LFA
    Xrefs --> MaxCut
    LFA --> MaxCut
    MaxCut --> Naming
    Naming --> CSV
    Naming --> GV
    Naming --> MAP
```
Sources: [codecut/cc_main.py:32-57](), [codecut/cc_base.py:65-165]()

CodeCut utilizes **LFA (Local Function Affinity)** and **MaxCut** algorithms to group functions into logical modules, outputting results in formats suitable for spreadsheet analysis or Graphviz visualization [codecut/cc_main.py:42-55]().

For details, see [CodeCut and Module Boundaries](#6.3).

## Magic Strings (IDA Magic Strings)

The `IDAMagicStrings.py` plugin (also known as IMS) leverages debugging strings and metadata to recover high-level context.

*   **Source Extraction**: Uses `SOURCE_FILES_REGEXP` to find file paths (e.g., `.c`, `.cpp`, `.rs`) within the binary's string table [jkutils/IDAMagicStrings.py:59-69]().
*   **Function Name Guessing**: If `nltk` is available, it uses Natural Language Toolkit to tokenize and tag strings to guess function names [jkutils/IDAMagicStrings.py:39-47](), [jkutils/IDAMagicStrings.py:93-108]().
*   **Language Detection**: Maps file extensions to programming languages (e.g., `.go` to Golang, `.ml` to OCaml) [jkutils/IDAMagicStrings.py:61-68]().

For details, see [Magic Strings](#6.4).

---

