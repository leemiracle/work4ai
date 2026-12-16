<!-- source: DeepWiki mcp.deepwiki.com · repo mooncat-greenpy/Ghidra_GolangAnalyzerExtension · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java)
- [GolangAnalyzerExtension/src/main/resources/golang.mv.db](GolangAnalyzerExtension/src/main/resources/golang.mv.db)
- [README.md](README.md)
- [img/demo.gif](img/demo.gif)
- [img/demo.png](img/demo.png)

</details>



This page introduces the **GolangAnalyzerExtension** repository: its purpose, capabilities, supported targets, and installation process. For architectural details and component interactions, see [Architecture and Components](#2). For the step-by-step analysis pipeline, see [Core Analysis Pipeline](#3).

---

## What It Is

GolangAnalyzerExtension is a [Ghidra](https://ghidra-sre.org/) plugin that automates reverse-engineering tasks specific to Go (Golang) binaries. It extends Ghidra's standard analysis by parsing Go runtime metadata structures (`pclntab`/`pcheader`) that are embedded in every compiled Go binary, using them to recover function names, argument types, source locations, and data types that would otherwise be invisible in a stripped binary.

The current release version is `1.2.5-beta1`, as declared in [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:27]().

---

## Supported Go Versions

The extension supports binaries compiled with Go **1.6 through 1.25**. Internally, the `PcHeader` parser recognizes four distinct `pclntab` magic-byte formats corresponding to Go 1.2, 1.16, 1.18, and 1.20 pclntab layout changes, as defined in [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java:10-18]().

| PcHeader Magic (LE) | Covers Go versions |
|---|---|
| `0xFFFFFFFB` | 1.2 – 1.15 |
| `0xFFFFFFFA` | 1.16 – 1.17 |
| `0xFFFFFFF0` | 1.18 – 1.19 |
| `0xFFFFFFF1` | 1.20 – 1.25 |

---

## Features

The following capabilities are provided. Each corresponds to a configurable option in `AnalyzerOption` ([GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java:1-135]()):

| Option Label | Default | Description |
|---|---|---|
| `1-1 Rename functions` | ✅ enabled | Renames Ghidra functions using names recovered from `pclntab` |
| `1-2 Correct arguments` | ✅ enabled | Corrects function parameter types using Go calling convention |
| `1-3 Add function comments` | ✅ enabled | Adds plate comments with source file name and line number |
| `1-4 Disassemble functions` | ❌ disabled | Forces disassembly of code ranges covered by `functab` entries |
| `2-1 Add data types` | ✅ enabled | Registers Go-specific data types in Ghidra's Data Type Manager |
| `3-1 Search strings` | ✅ enabled | Locates Go string structs, adds labels and sets string data types |
| `4-1 PcHeader Address` | *(empty)* | Manually specify `pclntab` address if auto-detection fails |
| `4-2 Golang version` | *(empty)* | Override the Go version used for analysis |
| `5 Guess function names` | ❌ disabled | Probabilistic name recovery via BSim + call-pattern matching |
| `5-1 Confidence of the guess` | `MEDIUM` | Minimum confidence threshold for applying guessed names |
| `6-1 Use debug mode` | ❌ disabled | Enables verbose logging to Ghidra's message log |

---

## High-Level Component Map

**Diagram: Major subsystems and their relationships**

```mermaid
graph TD
    subgraph "Ghidra Extension (Runtime)"
        A["GolangAnalyzerExtensionAnalyzer\n(AbstractAnalyzer subclass)"]
        B["AnalyzerOption\n(configuration store)"]
        C["GolangBinary\n(binary abstraction)"]
        D["PcHeader\n(pclntab parser)"]
        E["FunctionModifier\n(function metadata applicator)"]
        F["StructureManager\n(data type registration)"]
        G["StringExtractor\n(Go string search)"]
        H["FuncNameGuesser\n(probabilistic naming)"]
    end

    subgraph "Guessing Subsystem"
        I["GolangBsim\n(BSim similarity queries)"]
        J["CallingFuncNameResource\n(call pattern lookup)"]
        K["GuessedFuncNames\n(result accumulator)"]
    end

    subgraph "Bundled Resources"
        L["golang.mv.db\n(BSim H2 database)"]
        M["calling_func_name/*.txt\n(per-version call data)"]
        N["common_calling_func.txt\n(cross-version patterns)"]
    end

    A --> B
    A --> C
    A --> E
    A --> F
    A --> G
    A --> H

    C --> D

    H --> I
    H --> J
    H --> K

    I --> L
    J --> M
    J --> N
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:1-117](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java:1-135]()

---

## Analysis Entry Point

When Ghidra triggers analysis, the `added()` method of `GolangAnalyzerExtensionAnalyzer` runs the following sequence:

**Diagram: `added()` execution sequence (class-level)**

```mermaid
flowchart TD
    A["GolangAnalyzerExtensionAnalyzer.added()"]
    B["Read AnalyzerOption"]
    C{"pcheader_addr_str\nempty?"}
    D["GolangBinary(program, go_version, monitor)"]
    E["GolangBinary(program, addr, go_version, monitor)"]
    F["service.store_binary(go_bin)"]
    G["StructureManager.modify()"]
    H["FunctionModifier.modify()"]
    I{"string option\nenabled?"}
    J["StringExtractor.modify()"]
    K{"guess_func\nenabled?"}
    L["FuncNameGuesser.guess()"]
    M["FuncNameGuesser.rename_func_for_guess()"]
    Z["return true"]

    A --> B --> C
    C -- yes --> D
    C -- no --> E
    D --> F
    E --> F
    F --> G --> H --> I
    I -- yes --> J --> K
    I -- no --> K
    K -- yes --> L --> M --> Z
    K -- no --> Z
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:64-116]()

---

## Installation

1. Download the latest release ZIP from the repository.
2. In Ghidra, go to **File → Install Extensions… → Add extension** and select the ZIP file.
3. Check the `GolangAnalyzerExtension` checkbox to enable it.
4. Restart Ghidra.
5. Open a Go binary and run analysis. The analyzer is enabled by default (`getDefaultEnablement` returns `true`) and runs at `LOW_PRIORITY` after standard analyzers have completed ([GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:30-37]()).

No additional configuration is required for basic use. Optional features such as function name guessing and manual `pclntab` address specification are available through Ghidra's **Analysis Options** panel before or during analysis.

---

## Related Pages

| Topic | Page |
|---|---|
| Full component architecture and subsystem diagram | [Architecture and Components](#2) |
| Sequential pipeline from `pclntab` to renamed functions | [Core Analysis Pipeline](#3) |
| `GolangAnalyzerExtensionAnalyzer` and `AnalyzerOption` in depth | [Analyzer Entry Point and Configuration](#3.1) |
| `GolangBinary` and `PcHeader` parsing | [Go Binary Parsing](#3.2) |
| Function renaming, argument correction, and comments | [Function Analysis and Modification](#3.3) |
| Probabilistic name recovery subsystem | [Function Name Guessing](#4) |
| Offline resource generation tools | [Resource Generation Tools](#5) |

---

