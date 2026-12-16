# Page: Overview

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

# Page: Architecture and Components

# Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java)
- [GolangAnalyzerExtension/src/main/resources/golang.mv.db](GolangAnalyzerExtension/src/main/resources/golang.mv.db)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java)
- [GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt](GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt)
- [README.md](README.md)
- [img/demo.gif](img/demo.gif)
- [img/demo.png](img/demo.png)
- [scripts/AddGolangProgramToH2BSimDatabaseScript.java](scripts/AddGolangProgramToH2BSimDatabaseScript.java)
- [scripts/dump_calling_func.py](scripts/dump_calling_func.py)
- [scripts/extract.sh](scripts/extract.sh)
- [scripts/golang.mv.db](scripts/golang.mv.db)
- [scripts/make_common_calling_func.py](scripts/make_common_calling_func.py)

</details>



This page provides a high-level map of every major subsystem in the GolangAnalyzerExtension repository, their roles, and how they interconnect. It is intended as a navigation guide before reading more detailed documentation.

- For step-by-step analysis flow, see [Core Analysis Pipeline](#3)
- For the function name guessing subsystem in depth, see [Function Name Guessing](#4)
- For the offline resource toolchain, see [Resource Generation Tools](#5)

---

## Overview of Subsystems

The repository is split into two distinct operational contexts:

| Context | Purpose | Lives In |
|---|---|---|
| **Ghidra Extension (Runtime)** | Analyzes Go binaries inside Ghidra | `GolangAnalyzerExtension/src/main/java/` |
| **Resource Generation (Offline)** | Produces bundled data files consumed at analysis time | `scripts/` |

The runtime extension reads three bundled resource files that are pre-built by the offline toolchain and shipped with the plugin.

---

## Top-Level Component Map

**Top-Level Component Map**

```mermaid
graph TD
    subgraph "Ghidra Extension (Runtime)"
        A["GolangAnalyzerExtensionAnalyzer\n(added() entry point)"]
        B["AnalyzerOption\n(configuration)"]
        C["GolangBinary\n(binary abstraction)"]
        D["PcHeader\n(pclntab parser)"]
        E["StructureManager\n(data types)"]
        F["FunctionModifier\n(function iteration)"]
        G["StringExtractor\n(string search)"]
        H["FuncNameGuesser\n(guessing orchestrator)"]

        subgraph "Function Analysis"
            F1["GolangFunction\n(base class)"]
            F2["GolangFunctionX86"]
            F3["GolangFunctionArm"]
            F4["GolangFunctionPpc"]
            F5["GolangFunctionRiscv"]
            F6["FuncInfo\n(functab entry)"]
            F7["FileLine\n(source map)"]
        end

        subgraph "Name Guessing"
            H1["GolangBsim\n(BSim queries)"]
            H2["CallingFuncNameResource\n(call pattern lookup)"]
            H3["CommonCallingFuncNameFile\n(common patterns)"]
            H4["GuessedFuncNames\n(result accumulator)"]
            H5["GuessedConfidence\n(priority enum)"]
        end
    end

    subgraph "Bundled Resources"
        R1["golang.mv.db\n(BSim H2 database)"]
        R2["calling_func_name/*.txt\n(per-version call data)"]
        R3["common_calling_func.txt\n(cross-version patterns)"]
    end

    subgraph "Offline Tools"
        T1["extract.sh\n(pipeline orchestrator)"]
        T2["dump_calling_func.py\n(call graph dumper)"]
        T3["AddGolangProgramToH2BSimDatabaseScript.java\n(BSim DB builder)"]
        T4["make_common_calling_func.py\n(pattern consolidator)"]
        T5["build.sh + install.sh\n(Go compiler provisioning)"]
    end

    A --> B
    A --> C
    A --> E
    A --> F
    A --> G
    A --> H
    C --> D
    F --> F1
    F --> F6
    F1 --> F2
    F1 --> F3
    F1 --> F4
    F1 --> F5
    F1 --> F7
    H --> H1
    H --> H2
    H --> H4
    H2 --> H3
    H4 --> H5
    H1 --> R1
    H2 --> R2
    H3 --> R3
    T1 --> T2
    T1 --> T3
    T1 --> T4
    T5 --> T1
    T3 --> R1
    T4 --> R3
    T2 --> R2
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:1-117](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:1-50](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:31-84]()

---

## Runtime Components

### Analyzer Entry Point and Configuration

| Class | File | Role |
|---|---|---|
| `GolangAnalyzerExtensionAnalyzer` | `golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java` | `AbstractAnalyzer` subclass; Ghidra calls `added()` |
| `AnalyzerOption` | `golanganalyzerextension/AnalyzerOption.java` | Holds and registers all user-facing options |

`GolangAnalyzerExtensionAnalyzer` is the single entry point Ghidra invokes. Its `added()` method [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:64-116]() instantiates all other subsystems in sequence and gates them behind options flags.

`AnalyzerOption` defines every configurable behavior. Each option maps to a getter method:

| Option Constant | Getter | Default | Purpose |
|---|---|---|---|
| `1-1 Rename functions` | `get_rename()` | `true` | Rename functions from pclntab |
| `1-2 Correct arguments` | `get_param()` | `true` | Fix parameter types |
| `1-3 Add function comments` | `get_comment()` | `true` | Add file/line pre-comments |
| `1-4 Disassemble functions` | `get_disasm()` | `false` | Force disassembly |
| `2-1 Add data types` | `get_datatype()` | `true` | Populate Data Type Manager |
| `3-1 Search strings` | `get_string()` | `true` | Locate Go string structs |
| `4-1 PcHeader Address` | `get_pcheader_addr_str()` | `""` | Override PcHeader location |
| `4-2 Golang version` | `get_go_version()` | `""` | Override Go version |
| `5 Guess function names` | `get_guess_func()` | `false` | Enable name guessing |
| `5-1 Confidence of the guess` | `get_guess_confidence_func()` | `MEDIUM` | Confidence threshold for applying guesses |
| `6-1 Use debug mode` | `get_debugmode()` | `false` | Enable logging |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java:1-135]()

---

### Binary Parsing Layer

| Class | File | Role |
|---|---|---|
| `GolangBinary` | `gobinary/GolangBinary.java` | Central binary accessor; holds program, memory, version |
| `PcHeader` | `gobinary/PcHeader.java` | Locates and parses the pclntab magic header |
| `FuncInfo` | `gobinary/FuncInfo.java` | Parses a single functab entry |

`PcHeader` searches memory for four version-specific magic byte sequences to identify the pclntab structure. The magic bytes map to the internal `GO_VERSION` enum:

| Magic (little-endian) | `GO_VERSION` enum | Go range |
|---|---|---|
| `0xfbffffff` | `GO_12` | go1.2–go1.15 |
| `0xfaffffff` | `GO_116` | go1.16–go1.17 |
| `0xf0ffffff` | `GO_118` | go1.18–go1.19 |
| `0xf1ffffff` | `GO_120` | go1.20+ |

`GolangBinary` wraps the Ghidra `Program` and exposes helpers for reading memory values (`get_address_value`), creating/finding functions, and managing data types. It also persists analysis results via a `DBRecord` (schemas `SCHEMA_V0` and `SCHEMA_V1`) [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java:162-258]().

`FuncInfo` parses one entry from the functab, extracting: function address, name offset, argument size, `pcsp` offset, `pcfile` offset, `pcln` offset, and `cu` offset. Its inner class `FuncInfoTab` holds the three pointers: `func_addr`, `info_addr`, `next_func_addr` [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java:11-38]().

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java:1-264](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java:1-195](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java:69-149]()

---

### Function Analysis Layer

| Class | File | Role |
|---|---|---|
| `FunctionModifier` | `golanganalyzerextension/FunctionModifier.java` | Iterates functab and applies all modifications |
| `GolangFunction` | `function/GolangFunction.java` | Base class; param/return analysis, file/line mapping |
| `GolangFunctionX86` | `function/GolangFunctionX86.java` | x86/x86-64 register argument logic |
| `GolangFunctionArm` | `function/GolangFunctionArm.java` | ARM/ARM64 register argument logic |
| `GolangFunctionPpc` | `function/GolangFunctionPpc.java` | PowerPC register argument logic |
| `GolangFunctionRiscv` | `function/GolangFunctionRiscv.java` | RISC-V register argument logic |
| `FileLine` | `function/FileLine.java` | Source file + line number record |

`FunctionModifier` performs three initialization steps in its constructor [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:41-72]():
1. `init_file_name_list()` — reads the file name table from the pcheader.
2. `init_functions()` — iterates all functab entries, creates `FuncInfo` and `GolangFunction` objects.
3. `init_hardcode_functions()` — handles `runtime.duffcopy` / `runtime.duffzero` patterns.

`GolangFunction.create_function()` dispatches to the correct ISA subclass based on `go_bin.is_x86()`, `is_arm()`, `is_ppc()`, `is_riscv()` [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:120-132]().

**Function Modification Flow**

```mermaid
flowchart TD
    FM["FunctionModifier.modify()"]
    RN["rename_func()\nfunc.setName()"]
    PA["modify_func_param()\nfunc.updateFunction()"]
    PC["add_func_info_comment()\nPLATE_COMMENT"]
    FL["add_file_line_comment()\nPRE_COMMENT per offset"]

    FM --> RN
    FM --> PA
    FM --> PC
    FM --> FL

    GF["GolangFunction\ninit_func()"]
    FN["init_func_name()\nread name string"]
    FM2["init_file_line_map()\nparse pcln table"]
    AS["init_args_size()\nread arg_size field"]
    RA["init_regs_arg()\ncheck_inst_reg_arg()"]
    PP["init_params_var()\nbuild Parameter list"]

    GF --> FN
    GF --> FM2
    GF --> AS
    GF --> RA
    GF --> PP

    FM --> GF
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:79-265](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:510-591]()

---

### Function Name Guessing Layer

The guessing subsystem is optional (controlled by `get_guess_func()`) and operates entirely after the main analysis pass. It uses three complementary strategies to assign names to functions in stripped binaries.

| Class | File | Role |
|---|---|---|
| `FuncNameGuesser` | `guess/FuncNameGuesser.java` | Top-level orchestrator |
| `GolangBsim` | `guess/GolangBsim.java` | BSim similarity query engine |
| `CallingFuncNameResource` | `guess/CallingFuncNameResource.java` | File/line and placement matching |
| `CommonCallingFuncNameFile` | `guess/CommonCallingFuncNameFile.java` | Loads `common_calling_func.txt` |
| `CallingFuncInfo` | `guess/CallingFuncNameResource.java` | One record: addr, name, file_line, pre, post, calling |
| `GuessedFuncNames` | `guess/GuessedFuncNames.java` | Accumulator: `Address → GuessedName` |
| `GuessedName` | `guess/GuessedName.java` | A single guess: addr, name, confidence |
| `GuessedConfidence` | `guess/GuessedConfidence.java` | Five-level enum |

**GuessedConfidence Levels**

| Ordinal | Name | Source |
|---|---|---|
| 0 | `VERY_LOW` | — |
| 1 | `LOW` | BSim match, placement |
| 2 | `MEDIUM` | Gap-fill (`collect_func_name_by_placement`) |
| 3 | `HIGH` | File/line match |
| 4 | `VERY_HIGH` | Entry point (`_rt0_*`) |

Higher ordinal wins when two guesses compete for the same address. Equal ordinal also overwrites (see `put()` in `GuessedFuncNames`).

**Guessing Pipeline Data Flow**

```mermaid
flowchart LR
    subgraph "FuncNameGuesser.guess()"
        G0["Initialize\nGuessedFuncNames"]
        G1["GolangBsim.guess()\nguess_golang_version()\nguess_function_names()"]
        G2["Entry point\nguessed_names_holder.put()\nVERY_HIGH"]
        G3["CallingFuncNameResource\nguess_func_name_by_file_line()\nHIGH"]
        G4["guess_calling_func()\nanalyze_calling_func()"]
        G5["get_func_name_by_placement()\nLOW"]
        G6["collect_func_name_by_placement() x5\nMEDIUM"]
        G7["rename_func_for_guess()\napply above threshold"]
    end

    DB["golang.mv.db"]
    CFN["calling_func_name/\nos_arch_ver.txt"]
    CCF["common_calling_func.txt"]

    DB --> G1
    CFN --> G3
    CCF --> G3
    G0 --> G1 --> G2 --> G3 --> G4 --> G5 --> G6 --> G7
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:65-83](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:214-231]()

---

### Supporting Components

| Class | File | Role |
|---|---|---|
| `StructureManager` | `golanganalyzerextension/StructureManager.java` | Applies Go-specific data types to the Data Type Manager |
| `StringExtractor` | `golanganalyzerextension/string/StringExtractor.java` | Locates Go string structs and labels them |
| `GolangAnalyzerExtensionService` | `service/GolangAnalyzerExtensionService.java` | Ghidra service interface for cross-plugin data sharing |
| `Logger` | `log/Logger.java` | Delegates to Ghidra `MessageLog`; gated by debug mode |

---

## Bundled Resources

Three resource files are packaged inside the extension JAR and consumed at runtime. They are placed in `GolangAnalyzerExtension/src/main/resources/` during the build process.

| File | Location | Consumer | Content |
|---|---|---|---|
| `golang.mv.db` | `src/main/resources/golang.mv.db` | `GolangBsim` | H2 BSim database of Go stdlib function signatures |
| `calling_func_name/<os>_<arch>_<ver>.txt` | `src/main/resources/calling_func_name/` | `CallingFuncNameResource` | Per-function call lists, keyed by OS/arch/version |
| `common_calling_func.txt` | `src/main/resources/common_calling_func.txt` | `CommonCallingFuncNameFile` | Cross-version common prefix/suffix call patterns |

The format of a `calling_func_name` line (pipe-delimited):
```
<hex_addr>|<func_name>|<file:line>|<called_1>|<called_2>|...
```

Example from test data [GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt:1-6]():
```
403000|runtime.rt0_go|runtime/asm_amd64.s:30|runtime.settls|runtime.abort|runtime.check|...
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:59-69](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:43-51]()

---

## Offline Resource Generation Toolchain

The scripts in `scripts/` are used once (or when Go versions are updated) to regenerate the bundled resources. They are not part of the Ghidra extension itself.

**Offline Toolchain Pipeline**

```mermaid
flowchart TD
    BS["build.sh + install.sh\nprovision Go toolchains\ncompile sample.go"]
    BIN["Go binaries\n(per OS/arch/version)"]
    EX["extract.sh\norchestrates headless Ghidra"]
    DMP["dump_calling_func.py\ncaptures call graph per function\nwrites os_arch_version.txt"]
    ADD["AddGolangProgramToH2BSimDatabaseScript.java\nGenSignatures + InsertRequest\npopulates golang.mv.db"]
    MCC["make_common_calling_func.py\nlongest_common_prefix()\nlongest_common_suffix()\nwrite common_calling_func.txt"]
    RES["GolangAnalyzerExtension/\nsrc/main/resources/"]

    BS --> BIN
    BIN --> EX
    EX --> DMP
    EX --> ADD
    DMP --> MCC
    ADD --> RES
    MCC --> RES
    DMP --> RES
```

**Script responsibilities:**

| Script | Key Action |
|---|---|
| `install.sh` | Downloads each Go toolchain via `golang.org/dl` |
| `build.sh` | Compiles `sample.go` per `(GOOS, GOARCH, version)` with `-trimpath -ldflags` |
| `extract.sh` | For each binary: runs `dump_calling_func.py` then `AddGolangProgramToH2BSimDatabaseScript.java` via Ghidra headless |
| `dump_calling_func.py` | Iterates all Ghidra functions, writes `<addr>\|<name>\|<comment>\|<called...>` lines |
| `AddGolangProgramToH2BSimDatabaseScript.java` | Uses `GenSignatures` + `InsertRequest` to insert function signatures into the H2 BSim database |
| `make_common_calling_func.py` | Groups records by function name, computes longest common prefix/suffix across OS/arch variants, writes `common_calling_func.txt` |

Sources: [scripts/extract.sh:1-43](), [scripts/dump_calling_func.py:1-58](), [scripts/AddGolangProgramToH2BSimDatabaseScript.java:1-115](), [scripts/make_common_calling_func.py:1-155]()

---

## Component Dependency Map (Code Entities)

This diagram maps all Java classes to their direct dependencies to show compilation and runtime coupling.

**Class-Level Dependency Map**

```mermaid
graph LR
    GAEA["GolangAnalyzerExtensionAnalyzer"]
    AO["AnalyzerOption"]
    GB["GolangBinary"]
    PCH["PcHeader"]
    SM["StructureManager"]
    FM["FunctionModifier"]
    SE["StringExtractor"]
    FNG["FuncNameGuesser"]
    GBS["GolangBsim"]
    CFNR["CallingFuncNameResource"]
    CCFNF["CommonCallingFuncNameFile"]
    GFN["GuessedFuncNames"]
    GC["GuessedConfidence"]
    GN["GuessedName"]
    GF["GolangFunction"]
    GFX["GolangFunctionX86"]
    GFA["GolangFunctionArm"]
    GFP["GolangFunctionPpc"]
    GFR["GolangFunctionRiscv"]
    FI["FuncInfo"]
    FL["FileLine"]
    SVC["GolangAnalyzerExtensionService"]

    GAEA --> AO
    GAEA --> GB
    GAEA --> SM
    GAEA --> FM
    GAEA --> SE
    GAEA --> FNG
    GAEA --> SVC

    GB --> PCH

    FM --> GB
    FM --> GF
    FM --> FI
    FM --> SVC
    FM --> FL

    GF --> FI
    GF --> GB
    GF --> FL
    GF --> SVC
    GFX --> GF
    GFA --> GF
    GFP --> GF
    GFR --> GF

    FNG --> GBS
    FNG --> CFNR
    FNG --> GFN
    FNG --> SVC
    FNG --> AO

    GBS --> GFN
    GBS --> GN
    GBS --> GC

    CFNR --> CCFNF
    CFNR --> GFN
    CFNR --> GN
    CFNR --> GC

    GFN --> GN
    GN --> GC
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:1-117](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:31-45](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:59-69](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:45-87]()

---

# Page: Core Analysis Pipeline

# Core Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java)
- [GolangAnalyzerExtension/src/main/resources/golang.mv.db](GolangAnalyzerExtension/src/main/resources/golang.mv.db)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java)

</details>



This page describes the sequential execution path that runs when Ghidra invokes the Golang Analyzer Extension on a binary. It covers every major phase from the initial `added()` call through optional function-name guessing. For configuration details of individual options, see the Analyzer Entry Point and Configuration page ([3.1](#3.1)). For details on binary parsing internals, see Go Binary Parsing ([3.2](#3.2)). For the guessing subsystem specifically, see Function Name Guessing ([4](#4)).

---

## Overview

The analyzer is a standard Ghidra `AbstractAnalyzer` subclass (`GolangAnalyzerExtensionAnalyzer`) that runs at `LOW_PRIORITY`. Its `added()` method is the single entry point that sequences all analysis phases:

1. Read user configuration via `AnalyzerOption`
2. Locate the `pclntab` (pcheader) and initialize `GolangBinary`
3. Register the binary with `GolangAnalyzerExtensionService`
4. Apply Go-specific data types via `StructureManager`
5. Rename functions, correct parameters, and add comments via `FunctionModifier`
6. Optionally locate Go string structures via `StringExtractor`
7. Optionally guess stripped function names via `FuncNameGuesser`

---

## Pipeline Flowchart

**Diagram: Full analysis pipeline from Ghidra invocation to completion**

```mermaid
flowchart TD
    A(["Ghidra: analyzer.added()"]) --> B["Read AnalyzerOption\n(rename, param, comment, disasm,\ndatatype, string, guess, pcheader addr, version)"]
    B --> C{"pcheader_addr_str\nempty?"}
    C -- yes --> D["GolangBinary(program, go_version, monitor)\nauto-scan for pclntab magic"]
    C -- no --> E["GolangBinary(program, pcheader_addr_str, go_version, monitor)\nuse supplied address"]
    D --> F["service.store_binary(go_bin)"]
    E --> F
    F --> G["StructureManager.modify()\napply Go data types"]
    G --> H["FunctionModifier(go_bin, service, ...options)"]
    H --> H1["init_file_name_list()\nread pcheader file table"]
    H1 --> H2["init_functions()\niterate functab entries, create FuncInfo + GolangFunction"]
    H2 --> H3["init_hardcode_functions()\nscan for duffcopy / duffzero"]
    H3 --> H4["FunctionModifier.modify()\nrename, correct params, add comments"]
    H4 --> I{"get_string()\nenabled?"}
    I -- yes --> J["StringExtractor.modify()\nlocate Go string structs"]
    I -- no --> K
    J --> K{"get_guess_func()\nenabled?"}
    K -- yes --> L["FuncNameGuesser.guess()\nBSim + call patterns + placement"]
    L --> M["guesser.rename_func_for_guess()\napply names above confidence threshold"]
    M --> Z(["return true"])
    K -- no --> Z
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:64-116]()

---

## Phase 1 — Configuration

`AnalyzerOption` is instantiated in the `GolangAnalyzerExtensionAnalyzer` constructor and populated when Ghidra calls `registerOptions` / `optionsChanged`. The `added()` method reads all option flags before any analysis begins.

| Option field | Getter | Default | Controls |
|---|---|---|---|
| `rename_option` | `get_rename()` | `true` | Function renaming |
| `param_option` | `get_param()` | `true` | Parameter type correction |
| `comment_option` | `get_comment()` | `true` | Plate and pre-comments |
| `disasm_option` | `get_disasm()` | `false` | Disassemble before processing |
| `datatype_option` | `get_datatype()` | `true` | Add Go data types |
| `string_option` | `get_string()` | `true` | String extraction |
| `pcheader_addr_option` | `get_pcheader_addr_str()` | `""` | Manual pcheader address |
| `go_version_option` | `get_go_version()` | `""` | Manual Go version override |
| `guess_func_option` | `get_guess_func()` | `false` | Enable name guessing |
| `guess_confidence_func_option` | `get_guess_confidence_func()` | `MEDIUM` | Confidence gate for guessing |
| `debugmode_option` | `get_debugmode()` | `false` | Verbose logging |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java:1-135]()

---

## Phase 2 — GolangBinary Initialization

`GolangBinary` is the central abstraction for all memory reads throughout analysis. Its constructor branches on whether a manual pcheader address was supplied:

- **Auto-detect**: `new GolangBinary(program, custom_go_version_str, monitor)` — calls `PcHeader(go_bin)` which calls `search_by_magic_all_ver()`, scanning memory for each of the four known magic bytes in both endiannesses.
- **Manual address**: `new GolangBinary(program, pcheader_addr_str, custom_go_version_str, monitor)` — calls `PcHeader(go_bin, target_addr)`, which tries all version/endian combinations at the given address.

**Diagram: PcHeader magic byte detection sequence**

```mermaid
flowchart TD
    S["PcHeader constructor"] --> A{"target_addr\nsupplied?"}
    A -- no --> B["search_by_magic_all_ver()"]
    A -- yes --> C["try all GO_VERSION + endian at target_addr"]
    B --> D["search_by_magic(null, GO_12, little)"]
    D --> E["search_by_magic(null, GO_12, big)"]
    E --> F["search_by_magic(null, GO_116, little)"]
    F --> G["... GO_116 big, GO_118 little/big, GO_120 little/big"]
    G --> H{"any found?"}
    H -- yes --> I["init_vars(addr, go_version, little_endian)\nread quantum + pointer_size + validate functab"]
    I --> J["set addr, quantum, pointer_size,\ngo_version, little_endian"]
    H -- no --> K["throw InvalidBinaryStructureException"]
```

After `PcHeader` succeeds, `GolangBinary` resolves the active Go version using three sources in priority order:

1. User-supplied `custom_go_version_str` (from `AnalyzerOption`)
2. `GolangVersionExtractor.scan()` — scans binary for embedded version string
3. `GO_VERSION.to_go_version(pcheader.get_go_version())` — approximate version from pclntab magic

`ModuleData` is also initialized to potentially refine the version.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java:80-149](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java:83-263]()

---

## Phase 3 — StructureManager

`StructureManager.modify()` populates Ghidra's Data Type Manager with Go-specific composite types. This phase runs entirely before function analysis so that data types are available when `GolangFunction` later resolves method receivers.

---

## Phase 4 — FunctionModifier

`FunctionModifier` orchestrates all per-function analysis. Its constructor runs three initialization steps; if any fail, `ok` is set to `false` and `modify()` becomes a no-op.

**Diagram: FunctionModifier internal initialization and execution**

```mermaid
flowchart LR
    subgraph "FunctionModifier(constructor)"
        A["init_file_name_list()"] --> B["init_functions()"]
        B --> C["init_hardcode_functions()"]
        C --> D["service.store_function_list(gofunc_list)"]
    end
    subgraph "FunctionModifier.modify()"
        E["for each GolangFunction in gofunc_list"] --> F["rename_func(gofunc)"]
        F --> G["modify_func_param(gofunc)"]
        G --> H["add_func_info_comment(gofunc)\nplate comment: Name, Start, End"]
        H --> I["add_file_line_comment(gofunc)\npre-comments from file_line_comment_map"]
    end
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:41-97]()

### 4.1 — init_file_name_list

Reads the pcheader file table. For Go < 1.16, the file name table is a flat list at a fixed offset relative to `pcheader_base`. For Go >= 1.16, file names are resolved per-function through the `cutab` + file table indirection in `GolangFunction.get_pc_to_file_name_list()`, so `init_file_name_list` only records `func_num`.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:99-143]()

### 4.2 — init_functions

Iterates `func_num` functab entries. For each entry:

1. Constructs a `FuncInfo` at the computed `func_list_base + i * functab_field_size * 2` offset.
2. Passes `FuncInfo` to `GolangFunction.create_function()`, which dispatches to the architecture-specific subclass (`GolangFunctionX86`, `GolangFunctionArm`, `GolangFunctionPpc`, `GolangFunctionRiscv`).
3. Appends the result to `gofunc_list`.

The `functab_field_size` is `4` bytes for Go >= 1.18 (offsets relative to `text` base) and `pointer_size` bytes for earlier versions.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:145-195]()

### 4.3 — init_hardcode_functions

Scans all Ghidra-known functions and, for any not already in `gofunc_list`, calls `GolangFunction.create_chk_copy_or_set_function()`. This catches `runtime.duffcopy` and `runtime.duffzero` variants that appear as regular functions in the binary but do not have functab entries.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:197-212]()

---

## Phase 5 — FuncInfo Parsing

`FuncInfo` parses a single functab entry. It reads the `FuncInfoTab` (function address + info struct offset + next function address), then parses the info struct fields:

| Field | Offset from info struct | Size | Purpose |
|---|---|---|---|
| `func_entry_value` | 0 | `functab_field_size` | Entry PC (validated against tab entry) |
| `name_offset` | `functab_field_size` | 4 | Offset into func name table |
| `arg_size` | `+4` | 4 | Total stack argument size |
| `pcsp_offset` | `+3*4` | 4 | Offset into pcsp data stream |
| `pcfile_offset` | `+4*4` | 4 | Offset into pcfile data stream |
| `pcln_offset` | `+5*4` | 4 | Offset into pcln data stream |
| `cu_offset` | `+4*7` | 4 | Compilation unit offset into cutab |

`get_func_size()` is derived as `next_func_addr - func_addr` from the tab.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java:59-194]()

---

## Phase 6 — GolangFunction Construction

`GolangFunction.init_func()` performs all per-function setup after `FuncInfo` parsing:

**Diagram: GolangFunction.init_func() call sequence**

```mermaid
flowchart TD
    A["init_func()"] --> B["disassemble() if disasm_option"]
    B --> C["go_bin.get_function(func_addr)\nor go_bin.create_function(...)"]
    C --> D["init_func_name()\nresolve name from name table"]
    D --> E["init_file_line_map()\nparse pcln + pcfile streams → file_line_comment_map"]
    E --> F["init_args_size()\ncompute arg_num from arg_size / pointer_size"]
    F --> G["init_param_dt_list()\nmap argument slots to UndefinedN data types"]
    G --> H["init_ret_size()\ndefault 0 for pre-1.17 or non-64-bit"]
    H --> I["init_ret_dt_list()"]
    I --> J["match datatype_map for receiver injection\ne.g. runtime.makemap_small → hmap*"]
    J --> K["init_regs_arg()\ninit_frame_map() + arch-specific register scan"]
    K --> L["init_regs_ret()"]
    L --> M["init_params_var()\nbuild ParameterImpl list with VariableStorage"]
    M --> N["init_ret_var()\nbuild ReturnParameterImpl"]
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:510-591]()

### File/Line Map Construction

`init_file_line_map()` decodes two varint-encoded PC data streams (`pcln` and `pcfile`) using the zigzag encoding scheme in `read_pc_data()` and `zig_zag_decode()`. Each decoded (delta, byte_size) pair advances the PC offset by `byte_size * quantum`. The result is `file_line_comment_map`: a `Map<Integer, FileLine>` keyed by byte offset from the function start, used later by `add_file_line_comment()` to place `PRE_COMMENT` annotations.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:630-698](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:881-902]()

---

## Phase 7 — StringExtractor (Optional)

When `get_string()` is `true`, `StringExtractor.modify()` runs after function modification. It scans memory for the Go string struct pattern (`{ptr, len}`) and annotates matching addresses with labels and data types. This phase is independent of function analysis.

---

## Phase 8 — FuncNameGuesser (Optional)

When `get_guess_func()` is `true`, `FuncNameGuesser` runs as a separate phase outside the `try/catch` block that guards the earlier phases. This means guessing failures do not affect the result of the primary analysis.

```java
// GolangAnalyzerExtensionAnalyzer.java lines 109-113
if (analyzer_option.get_guess_func()) {
    FuncNameGuesser guesser = new FuncNameGuesser(program, service, analyzer_option);
    guesser.guess();
    guesser.rename_func_for_guess(guesser.get_funcs());
}
```

The `FuncNameGuesser` uses BSim similarity queries, call-pattern matching, and address placement to assign names to otherwise-unnamed functions. See [Function Name Guessing](#4) for full detail.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:109-113]()

---

## Phase Dependency Summary

**Diagram: Data dependencies between pipeline phases (code-entity view)**

```mermaid
flowchart LR
    OPT["AnalyzerOption"] --> GB
    OPT --> FM
    OPT --> SE
    OPT --> FNG

    GB["GolangBinary\n(pcheader, go_version,\npointer_size, quantum)"] --> SM["StructureManager"]
    GB --> FM["FunctionModifier"]
    GB --> SE["StringExtractor"]

    SM --> |"datatype_map\nvia service"| GF

    FM --> |"init_file_name_list"| FI["FuncInfo"]
    FM --> |"init_functions"| FI
    FI --> GF["GolangFunction\n(GolangFunctionX86 etc.)"]
    GF --> |"gofunc_list\nvia service"| SVC["GolangAnalyzerExtensionService"]

    SVC --> FNG["FuncNameGuesser"]
    GB --> FNG

    GF --> |"file_line_comment_map"| FMMOD["FunctionModifier.modify()\nrename / params / comments"]
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:64-116](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:41-73](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:120-146]()

---

## Error Handling

The core phases (phases 2–7) are wrapped in a `try/catch(InvalidBinaryStructureException e)` block in `added()`. If `GolangBinary` cannot find the pcheader, or if any critical read fails, the exception is caught, an error is logged, and `added()` returns `true` without crashing Ghidra. The guessing phase (phase 8) runs outside this block; its errors propagate independently.

Individual failures within `FunctionModifier` (e.g., a single bad functab entry) are logged and skipped via `continue`, allowing the remaining functions to be processed normally.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:81-116](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:173-193]()

---

# Page: Analyzer Entry Point and Configuration

# Analyzer Entry Point and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java)
- [GolangAnalyzerExtension/src/main/resources/golang.mv.db](GolangAnalyzerExtension/src/main/resources/golang.mv.db)

</details>



## Purpose and Scope

This page documents `GolangAnalyzerExtensionAnalyzer`, the Ghidra `AbstractAnalyzer` subclass that serves as the entry point for the extension, and `AnalyzerOption`, the configuration object that holds all user-facing settings. It covers how Ghidra registers and invokes the analyzer, how options are persisted and applied, and the top-level dispatch sequence in the `added()` method.

For the binary parsing that happens inside `added()`, see [Go Binary Parsing](#3.2). For function modification details, see [Function Analysis and Modification](#3.3). For name guessing, see [Function Name Guessing](#4).

---

## GolangAnalyzerExtensionAnalyzer

`GolangAnalyzerExtensionAnalyzer` is declared in [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:25-117]().

It extends Ghidra's `AbstractAnalyzer` and is configured in the constructor as follows:

| Property | Value |
|---|---|
| Display name | `"Golang Analyzer"` |
| Analyzer type | `AnalyzerType.BYTE_ANALYZER` |
| Priority | `AnalysisPriority.LOW_PRIORITY` |
| One-time analysis | `true` (via `setSupportsOneTimeAnalysis`) |
| Enabled by default | `true` (via `getDefaultEnablement`) |
| Can analyze | Always `true` (via `canAnalyze`) |

The `LOW_PRIORITY` setting ensures this analyzer runs after Ghidra's built-in disassembly and function-creation passes are complete.

The analyzer holds a single field, `analyzer_option`, of type `AnalyzerOption`, which is instantiated in the constructor with defaults.

**Sources:** [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:25-37]()

---

## Option Registration Lifecycle

Ghidra calls `registerOptions()` once when the analyzer is loaded, and `optionsChanged()` whenever the user modifies settings in the GUI. Both delegate directly to the `AnalyzerOption` object.

**Diagram: Option Lifecycle in Ghidra**

```mermaid
sequenceDiagram
    participant "Ghidra" as G
    participant "GolangAnalyzerExtensionAnalyzer" as A
    participant "AnalyzerOption" as O

    G->>A: "registerOptions(options, program)"
    A->>O: "register(options)"
    Note over O: "Declares each option with\ndefault value and description"

    G->>A: "optionsChanged(options, program)"
    A->>O: "change(options)"
    Note over O: "Reads current values from\nGhidra Options object"

    G->>A: "added(program, set, monitor, log)"
    A->>O: "get_*()"
    Note over A: "Reads option values to\nconfigure subsystems"
```

**Sources:** [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:52-61](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java:108-134]()

---

## AnalyzerOption

`AnalyzerOption` is declared in [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java:6-135]().

It stores all user-facing settings as private fields with a matching getter for each. The `register()` method declares options to Ghidra with defaults; `change()` reads updated values back. Options are grouped by a numbering scheme visible in their display names.

### Option Groups

| Group | Option Key Constant | Type | Default | Description |
|---|---|---|---|---|
| 1-1 | `RENAME_FUNC` | `boolean` | `true` | Rename functions from pcln table |
| 1-2 | `CORRECT_ARG` | `boolean` | `true` | Correct function arguments/parameters |
| 1-3 | `ADD_COMMENT` | `boolean` | `true` | Add source file/line comments |
| 1-4 | `DISASM_FUNC` | `boolean` | `false` | Force disassembly of functions |
| 2-1 | `ADD_DATATYPE` | `boolean` | `true` | Add Go data types to Data Type Manager |
| 3-1 | `SEARCH_STRING` | `boolean` | `true` | Search and label Go string structs |
| 4-1 | `PCHEADER_ADDR` | `String` | `""` | Override PcHeader address (optional) |
| 4-2 | `GOLANG_VERSION` | `String` | `""` | Override Go version for analysis (optional) |
| 5 | `GUESS_FUNC` | `boolean` | `false` | Enable function name guessing |
| 5-1 | `GUESS_CONFIDENCE_FUNC` | `GuessedConfidence` | `MEDIUM` | Minimum confidence threshold for renaming |
| 6-1 | `DEBUG_MODE` | `boolean` | `false` | Enable verbose logging |

**Diagram: AnalyzerOption Field Mapping**

```mermaid
classDiagram
    class AnalyzerOption {
        -boolean rename_option
        -boolean param_option
        -boolean comment_option
        -boolean disasm_option
        -boolean datatype_option
        -boolean string_option
        -String pcheader_addr_option
        -String go_version_option
        -boolean guess_func_option
        -GuessedConfidence guess_confidence_func_option
        -boolean debugmode_option
        +register(Options options)
        +change(Options options)
        +get_rename() boolean
        +get_param() boolean
        +get_comment() boolean
        +get_disasm() boolean
        +get_datatype() boolean
        +get_string() boolean
        +get_pcheader_addr_str() String
        +get_go_version() String
        +get_guess_func() boolean
        +get_guess_confidence_func() GuessedConfidence
        +get_debugmode() boolean
    }
    class GuessedConfidence {
        <<enumeration>>
        VERY_LOW
        LOW
        MEDIUM
        HIGH
        VERY_HIGH
    }
    AnalyzerOption --> GuessedConfidence : "guess_confidence_func_option"
```

**Sources:** [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java:7-62](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java:108-134]()

---

## The `added()` Method Sequence

`added()` is the main analysis entry point invoked by Ghidra. It is declared at [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:64-116]().

The method proceeds in the following fixed order:

1. **Logger setup** — calls `Logger.set_logger(log, analyzer_option.get_debugmode())`.
2. **Service acquisition** — iterates `program.getConsumerList()` to find a `PluginTool` that provides `GolangAnalyzerExtensionService`. Falls back to `GolangAnalyzerExtensionDummyService` if none is found.
3. **GolangBinary construction** — behavior depends on whether `PCHEADER_ADDR` option is set:
   - Empty string → `new GolangBinary(program, analyzer_option.get_go_version(), monitor)`
   - Non-empty string → `new GolangBinary(program, pcheader_addr_str, analyzer_option.get_go_version(), monitor)`
4. **Service storage** — calls `service.store_binary(go_bin)`.
5. **StructureManager** — `new StructureManager(go_bin, program, service, analyzer_option.get_datatype()).modify()`
6. **FunctionModifier** — constructed with all four function-level flags (`rename`, `param`, `comment`, `disasm`) and whether a custom pcheader address was given.
7. **StringExtractor** (conditional) — only if `analyzer_option.get_string()` is `true`.
8. **FuncNameGuesser** (conditional) — only if `analyzer_option.get_guess_func()` is `true`; calls `guesser.guess()` then `guesser.rename_func_for_guess(guesser.get_funcs())`.

Steps 3–7 are wrapped in a `try/catch` for `InvalidBinaryStructureException` and a general `Exception`. The name guessing step (step 8) runs outside that block.

**Diagram: added() Dispatch Flow**

```mermaid
flowchart TD
    A["added(program, set, monitor, log)"]
    A --> B["Logger.set_logger(log, get_debugmode())"]
    B --> C["Find GolangAnalyzerExtensionService\nfrom PluginTool consumer list"]
    C --> D{"pcheader_addr_option\nempty?"}
    D -- "yes" --> E["new GolangBinary(program,\nget_go_version(), monitor)"]
    D -- "no" --> F["new GolangBinary(program,\npcheader_addr_str,\nget_go_version(), monitor)"]
    E --> G["service.store_binary(go_bin)"]
    F --> G
    G --> H["new StructureManager(..., get_datatype())\n.modify()"]
    H --> I["new FunctionModifier(...,\nget_rename(), get_param(),\nget_comment(), get_disasm())\n.modify()"]
    I --> J{"get_string()?"}
    J -- "true" --> K["new StringExtractor(go_bin, service)\n.modify()"]
    J -- "false" --> L
    K --> L{"get_guess_func()?"}
    L -- "true" --> M["new FuncNameGuesser(program, service, analyzer_option)\n.guess()\n.rename_func_for_guess(get_funcs())"]
    L -- "false" --> N["return true"]
    M --> N
```

**Sources:** [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:64-116]()

---

## How Options Flow to Subsystems

Each subsystem receives only the option values it needs. The table below maps each option to the subsystem that consumes it.

| Option getter | Consuming subsystem / constructor argument |
|---|---|
| `get_debugmode()` | `Logger.set_logger()` |
| `get_go_version()` | `GolangBinary` constructor |
| `get_pcheader_addr_str()` | `GolangBinary` constructor (selects overload) |
| `get_datatype()` | `StructureManager` constructor |
| `get_rename()` | `FunctionModifier` constructor |
| `get_param()` | `FunctionModifier` constructor |
| `get_comment()` | `FunctionModifier` constructor |
| `get_disasm()` | `FunctionModifier` constructor |
| `get_string()` | Guards `StringExtractor` instantiation |
| `get_guess_func()` | Guards `FuncNameGuesser` instantiation |
| `get_guess_confidence_func()` | `FuncNameGuesser` (via full `analyzer_option` object) |

`FuncNameGuesser` receives the entire `AnalyzerOption` object rather than individual flags, because it needs both `get_guess_confidence_func()` and potentially other values during its multi-phase execution.

**Diagram: Option-to-Subsystem Data Flow**

```mermaid
flowchart LR
    OPT["AnalyzerOption"]

    subgraph "Logger"
        LOG["Logger.set_logger()"]
    end
    subgraph "GolangBinary"
        GB1["GolangBinary(program, go_version, monitor)"]
        GB2["GolangBinary(program, addr, go_version, monitor)"]
    end
    subgraph "StructureManager"
        SM["StructureManager.modify()"]
    end
    subgraph "FunctionModifier"
        FM["FunctionModifier.modify()"]
    end
    subgraph "StringExtractor"
        SE["StringExtractor.modify()"]
    end
    subgraph "FuncNameGuesser"
        FNG["FuncNameGuesser.guess()"]
    end

    OPT -- "get_debugmode()" --> LOG
    OPT -- "get_go_version()" --> GB1
    OPT -- "get_pcheader_addr_str() empty" --> GB1
    OPT -- "get_pcheader_addr_str() non-empty\nget_go_version()" --> GB2
    OPT -- "get_datatype()" --> SM
    OPT -- "get_rename()\nget_param()\nget_comment()\nget_disasm()" --> FM
    OPT -- "get_string() gates" --> SE
    OPT -- "get_guess_func() gates\nfull AnalyzerOption object" --> FNG
```

**Sources:** [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:64-116](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java:64-106]()

---

## Error Handling

The `added()` method distinguishes two error cases:

- `InvalidBinaryStructureException` — caught and logged via `Logger.append_message()`; returns `true` (analysis is considered done, just incomplete).
- Any other `Exception` — caught, logged, and returns `false` (signals Ghidra that analysis failed).

The name-guessing block is outside the try/catch, so `FuncNameGuesser` failures propagate as unchecked exceptions unless handled internally.

**Sources:** [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:102-113]()

---

# Page: Go Binary Parsing

# Go Binary Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/AnalyzerOption.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java)
- [GolangAnalyzerExtension/src/main/resources/golang.mv.db](GolangAnalyzerExtension/src/main/resources/golang.mv.db)

</details>



This page covers how the extension locates and parses Go runtime metadata embedded in a binary: specifically the `PcHeader` and `GolangBinary` classes. `GolangBinary` is the central abstraction used by every subsequent analysis phase. For how this object is created and passed to downstream components, see the analyzer entry point ([3.1](#3.1)). For how `GolangBinary` is consumed to iterate the function table, see [3.3](#3.3).

---

## Overview

Go binaries embed a block of runtime metadata called `pclntab` (PC-to-line table). Its first structure is the **pcheader**, which is identified by a version-specific 4-byte magic value. The extension uses this as its anchor: it scans binary memory for the magic bytes, validates the candidate address, and then reads pointer size, quantum (instruction alignment), and endianness from fixed offsets. These values become the foundation for all subsequent function table iteration and metadata parsing.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java:1-264](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java:69-149]()

---

## PcHeader

### Magic Byte Constants

Each Go pclntab format version has a distinct 4-byte magic, in both little-endian and big-endian variants.

| `GO_VERSION` enum | Little-endian bytes | Big-endian bytes | Introduced |
|---|---|---|---|
| `GO_12` | `fb ff ff ff` | `ff ff ff fb` | Go 1.2 |
| `GO_116` | `fa ff ff ff` | `ff ff ff fa` | Go 1.16 |
| `GO_118` | `f0 ff ff ff` | `ff ff ff f0` | Go 1.18 |
| `GO_120` | `f1 ff ff ff` | `ff ff ff f1` | Go 1.20 |

The constants are defined as static byte arrays in `PcHeader`: `GO_12_MAGIC_LITTLE`, `GO_116_MAGIC_LITTLE`, etc., all masked with `MAGIC_MASK` (`ff ff ff ff`).

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java:10-18]()

---

### PcHeader Fields Extracted

After the 4-byte magic, two zero bytes follow (bytes 4–5), then:

| Offset from pcheader base | Size | Field | Valid values |
|---|---|---|---|
| +6 | 1 byte | `quantum` | 1 (x86), 2, 4 (ARM) |
| +7 | 1 byte | `pointer_size` | 4 or 8 |
| varies | pointer_size | `func_list_base` offset | version-dependent |

The `func_list_base` offset calculation varies by `GO_VERSION`:

- **GO_12**: `base + 8 + pointer_size`
- **GO_116**: value read from `base + 8 + pointer_size*6`
- **GO_118 / GO_120**: value read from `base + 8 + pointer_size*7`

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java:223-263]()

---

### Detection Flow

**Detection flow for `PcHeader`**

```mermaid
flowchart TD
    A["PcHeader(GoBinary)"] --> B["search_by_magic_all_ver()"]
    B --> C["Try GO_12 little-endian"]
    C --> D{"init_vars()"}
    D -- "valid" --> E["return addr"]
    D -- "invalid" --> F["Try GO_12 big-endian"]
    F --> G{"init_vars()"}
    G -- "valid" --> E
    G -- "invalid" --> H["Try GO_116 little-endian"]
    H --> I["...continues through GO_120 big-endian"]
    I --> J{"Any match?"}
    J -- "no" --> K["throw InvalidBinaryStructureException"]
    J -- "yes" --> E

    E --> L["Set: addr, quantum, pointer_size, go_version, little_endian"]
```

When a user provides an explicit address, `PcHeader(GoBinary, Address)` skips the scan and uses the supplied address directly, trying all version/endian combinations at that location.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java:83-169]()

---

### `init_vars` Validation

`init_vars` validates a candidate address by checking structural consistency:

1. Read `quantum` and `pointer_size` from fixed offsets.
2. Compute `func_list_base` using version-appropriate arithmetic.
3. Read the first functab entry's address value and its corresponding function info offset.
4. Confirm that the address stored in the functab entry matches the entry pointed to by the offset. For Go 1.18+, the functab field size is 4 bytes; for older versions it equals `pointer_size`.
5. Confirm `quantum ∈ {1, 2, 4}` and `pointer_size ∈ {4, 8}`.

If all checks pass, `go_version`, `little_endian`, `quantum`, and `pointer_size` are committed to the object.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java:223-263]()

---

### `GO_VERSION` Enum

`PcHeader.GO_VERSION` is a separate concept from the `GolangVersion` string. It represents the pclntab format family, not the exact Go toolchain release.

| `GO_VERSION` | Integer encoding | Lowest `GolangVersion` it maps to |
|---|---|---|
| `UNKNOWN` | 0 | `null` |
| `GO_12` | 12 | `GolangVersion.GO_1_2_LOWEST` |
| `GO_116` | 116 | `GolangVersion.GO_1_16_LOWEST` |
| `GO_118` | 118 | `GolangVersion.GO_1_18_LOWEST` |
| `GO_120` | 120 | `GolangVersion.GO_1_20_LOWEST` |

The static methods `GO_VERSION.from_integer()` and `GO_VERSION.to_integer()` convert between the enum and its integer encoding for DBRecord storage. `GO_VERSION.to_go_version()` produces the corresponding `GolangVersion` floor value.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java:28-81]()

---

## GolangBinary

`GolangBinary` wraps the Ghidra `Program` object and exposes a unified interface for all downstream analysis. It holds the `PcHeader`, a resolved `GolangVersion`, and optionally `ModuleData`.

### Class Relationships

**`GolangBinary` class structure and collaborators**

```mermaid
classDiagram
    class GolangBinary {
        -Program program
        -TaskMonitor monitor
        -PcHeader pcheader
        -ModuleData module_data
        -GolangVersion go_version
        -boolean guess_go_version
        +get_pointer_size() int
        +get_quantum() int
        +is_little_endian() boolean
        +get_go_version() String
        +get_pcheader_base() Address
        +get_module_data() Optional~ModuleData~
        +get_record() DBRecord
        +find_memory(Address, byte[], byte[]) Optional~Address~
        +get_address_value(Address, int) long
        +is_valid_address(Address) boolean
    }

    class PcHeader {
        -Address addr
        -int quantum
        -int pointer_size
        -GO_VERSION go_version
        -boolean little_endian
        +get_addr() Address
        +get_quantum() int
        +get_pointer_size() int
        +get_go_version() GO_VERSION
        +is_little_endian() boolean
    }

    class ModuleData {
        +get_go_version() GolangVersion
    }

    class GolangVersion {
        +get_version_str() String
        +is_go_version(String) boolean
        +eq(String) boolean
        +gt(String) boolean
        +lt(String) boolean
    }

    class GolangVersionExtractor {
        +scan() boolean
        +get_go_version() GolangVersion
        +get_is_scanned_result() boolean
    }

    GolangBinary --> PcHeader
    GolangBinary --> ModuleData
    GolangBinary --> GolangVersion
    GolangBinary ..> GolangVersionExtractor : "uses during init"
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java:69-160]()

---

### Constructors

`GolangBinary` has three public constructors, plus a DBRecord-based deserializing constructor:

| Constructor | When used | pcheader source |
|---|---|---|
| `GolangBinary(Program, String go_version, TaskMonitor)` | Auto-detect pcheader | `PcHeader(this)` — full scan |
| `GolangBinary(Program, String pcheader_addr, String go_version, TaskMonitor)` | User-specified address | `PcHeader(this, pcheader_addr)` — targeted |
| `GolangBinary(GolangBinary)` | Copy (shares fields) | Copied from original |
| `GolangBinary(Program, TaskMonitor, DBRecord)` | Restore from persisted state | Read from `DBRecord` |

The analyzer chooses between the first two constructors based on whether `AnalyzerOption.get_pcheader_addr_str()` is non-empty.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java:80-161](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:82-88]()

---

### Go Version Resolution

Version resolution follows a fixed priority order. The result is stored in `go_version` (`GolangVersion`); `guess_go_version` is set to `true` when the version was not explicitly confirmed.

**Go version resolution priority**

```mermaid
flowchart TD
    A["GolangBinary init"] --> B{"custom_go_version_str\nvalid per GolangVersion.is_go_version?"}
    B -- "yes" --> C["go_version = new GolangVersion(custom_go_version_str)\nguess_go_version = false"]
    B -- "no" --> D{"GolangVersionExtractor\n.scan() finds version string?"}
    D -- "yes" --> E["go_version = extractor.get_go_version()\nguess_go_version = false"]
    D -- "no" --> F["go_version = GO_VERSION.to_go_version(pcheader.get_go_version())\nguess_go_version = true"]
    C --> G{"ModuleData available AND\nversion NOT user-specified AND\nextractor NOT scanned AND\ngo_version.le(module_data version)?"}
    E --> G
    F --> G
    G -- "yes" --> H["go_version = module_data.get_go_version()\nguess_go_version = true"]
    G -- "no" --> I["Final go_version set"]
    H --> I
```

The `GolangVersionExtractor` scans the binary for a plaintext version string (e.g., `go1.21.3`) embedded in the binary itself, which is more precise than the pcheader magic (which only indicates the pclntab format family). `ModuleData` is a fallback that may provide a higher-precision version if available.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java:80-149]()

---

## DBRecord Persistence

`GolangBinary` can be serialized to and deserialized from a Ghidra `DBRecord`. This lets the service layer persist the parsed binary state across analysis steps without re-scanning.

### Schema Versions

Two schema versions exist:

**SCHEMA_V0** (schema version 0):

| Column | Type | Content |
|---|---|---|
| `PcheaderAddr` | `LongField` | pcheader base address offset |
| `PcheaderVersion` | `IntField` | `GO_VERSION.to_integer()` result |
| `PcheaderLittleEndian` | `BooleanField` | endianness flag |
| `GoVersion` | `StringField` | version string e.g. `go1.21.3` |

**SCHEMA_V1** (schema version 1, current):

| Column | Type | Content |
|---|---|---|
| `GAEVersion` | `StringField` | `GolangAnalyzerExtensionAnalyzer.VERSION` |
| `PcheaderAddr` | `LongField` | pcheader base address offset |
| `PcheaderVersion` | `IntField` | `GO_VERSION.to_integer()` result |
| `PcheaderLittleEndian` | `BooleanField` | endianness flag |
| `GoVersion` | `StringField` | version string |
| `GuessGoVersion` | `BooleanField` | whether version was guessed |

The `get_record()` method always writes SCHEMA_V1. The deserialization constructor handles both SCHEMA_V0 and SCHEMA_V1 by checking `record.hasSameSchema()`.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java:162-258]()

---

## Key Utility Methods

`GolangBinary` provides a set of helper methods used throughout the codebase. These abstract over Ghidra's `Memory`, `Listing`, and `Program` APIs.

| Method | Purpose |
|---|---|
| `get_address(long)` | Convert raw offset to `Address` |
| `get_address(Address, long)` | Compute `base + offset` |
| `get_address_value(Address, int)` | Read 1/2/4/8 bytes from memory as `long` |
| `is_valid_address(Address)` | Check if address is readable |
| `is_valid_address(Address, long)` | Check address range validity |
| `find_memory(Address, byte[], byte[])` | Byte-pattern search returning `Optional<Address>` |
| `get_section(String)` | Look up a memory block by name |
| `read_string(Address, int)` | Read UTF-8-safe string from memory |
| `create_label(Address, String)` | Add a symbol to the program |
| `disassemble(Address, long)` | Disassemble a range using Ghidra's `Disassembler` |
| `is_x86()` / `is_arm()` / `is_ppc()` / `is_riscv()` | ISA detection via processor name |

The `get_address_value` family handles the 1/2/4/8-byte cases by dispatching to `memory.getByte`, `memory.getShort`, `memory.getInt`, or `memory.getLong`.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java:268-395](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java:584-660]()

---

## Error Handling

- `PcHeader` constructors throw `InvalidBinaryStructureException` if no valid pcheader can be found in the binary. This propagates up to `GolangAnalyzerExtensionAnalyzer.added()`, where it is caught and logged; analysis aborts cleanly.
- Memory access failures are wrapped in `BinaryAccessException` (a checked exception defined in `golanganalyzerextension.gobinary.exceptions`).
- The DBRecord constructor throws `IllegalArgumentException` on schema mismatch or field access failure.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/PcHeader.java:83-116](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/GolangBinary.java:206-247](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/GolangAnalyzerExtensionAnalyzer.java:101-106]()

---

# Page: Function Analysis and Modification

# Function Analysis and Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionRiscv.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionRiscv.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java)

</details>



This page documents the three-class subsystem responsible for parsing Go binary function metadata and applying it back to a Ghidra program: `FunctionModifier`, `FuncInfo`, and `GolangFunction`. It covers functab iteration, PC table parsing, and how renames, parameter types, plate comments, and source-file/line pre-comments are written to the Ghidra database.

For the architecture-specific register argument logic and `runtime.duffcopy`/`runtime.duffzero` pattern matching, see [Architecture-Specific Function Implementations](#3.3.1). For the `FileLine` class and GitHub URL generation, see [Source File and Line Mapping](#3.3.2). For how `FunctionModifier.run` is triggered within the full pipeline, see [Core Analysis Pipeline](#3).

---

## Overall Class Relationships

**Class map: Function Analysis Subsystem**

```mermaid
classDiagram
    class FunctionModifier {
        -GolangBinary go_bin
        -GolangAnalyzerExtensionService service
        -long func_num
        -List~GolangFunction~ gofunc_list
        -List~String~ file_name_list
        -boolean rename_option
        -boolean param_option
        -boolean comment_option
        -boolean disasm_option
        -boolean force
        +modify()
        -init_file_name_list()
        -init_functions()
        -init_hardcode_functions()
        -rename_func(GolangFunction)
        -modify_func_param(GolangFunction)
        -add_func_info_comment(GolangFunction)
        -add_file_line_comment(GolangFunction)
    }

    class FuncInfo {
        -GolangBinary go_bin
        -boolean force
        -FuncInfoTab info_tab
        -Address func_addr
        -int name_offset
        -int arg_size
        -int pcsp_offset
        -int pcfile_offset
        -int pcln_offset
        -int cu_offset
        +get_func_addr() Address
        +get_func_size() long
        +get_name_offset() int
        +get_arg_size() int
    }

    class FuncInfoTab {
        -Address func_addr
        -Address info_addr
        -Address next_func_addr
    }

    class GolangFunction {
        #GolangBinary go_bin
        #FuncInfo info
        #Address func_addr
        #Function func
        #String func_name
        #int arg_num
        #Map~Integer,FileLine~ file_line_comment_map
        +get_func_addr() Address
        +get_func() Function
        +get_func_name() String
        +get_params() List~Parameter~
        +get_ret_param() Optional~Parameter~
        +get_file_line_comment_map() Map
        +create_function() GolangFunction
        +create_chk_copy_or_set_function() GolangFunction
    }

    class GolangFunctionX86
    class GolangFunctionArm
    class GolangFunctionPpc
    class GolangFunctionRiscv

    FunctionModifier --> FuncInfo : "creates"
    FunctionModifier --> GolangFunction : "creates and applies"
    FuncInfo *-- FuncInfoTab
    GolangFunction <|-- GolangFunctionX86
    GolangFunction <|-- GolangFunctionArm
    GolangFunction <|-- GolangFunctionPpc
    GolangFunction <|-- GolangFunctionRiscv
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:25-73](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java:10-65](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:45-90]()

---

## FunctionModifier

`FunctionModifier` ([FunctionModifier.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java)) is the top-level orchestrator. It is constructed by the analyzer and drives all function-level work in two phases: initialization and modification.

### Constructor and Initialization

The constructor short-circuits early if all three action options (`rename_option`, `param_option`, `comment_option`) are false. Otherwise it runs three ordered initializers:

| Step | Method | What it does |
|---|---|---|
| 1 | `init_file_name_list()` | Reads the pcheader file name table for Go < 1.16 |
| 2 | `init_functions()` | Iterates functab, creates one `FuncInfo` + `GolangFunction` per entry |
| 3 | `init_hardcode_functions()` | Handles functions not listed in functab (duffcopy/duffzero) |

After initialization, the full `gofunc_list` is stored in `GolangAnalyzerExtensionService` via `service.store_function_list(gofunc_list)` so other subsystems (such as the name guesser) can access it.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:41-73]()

### File Name Table Initialization

`init_file_name_list()` reads the legacy file name table embedded in the pcheader. This table only exists in Go < 1.16 binaries; in Go ≥ 1.16 each function's file names are resolved via the cutab at analysis time.

- In Go < 1.16: the table starts at a fixed offset from `func_list_base`, and the first 4-byte word gives the number of entries. Each subsequent 4-byte word is an offset from `pcheader_base` to a null-terminated string.
- In Go ≥ 1.16: `init_file_name_list()` returns immediately after reading `func_num`.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:99-143]()

### Function Table Initialization

`init_functions()` locates `func_list_base` from the pcheader. The offset of `func_list_base` within the pcheader differs by version:

| Go Version | `func_list_base` location |
|---|---|
| < 1.16 | `pcheader_base + 8 + pointer_size` |
| 1.16 – 1.17 | `pcheader_base[8 + pointer_size*6]` (pointer-sized offset) |
| ≥ 1.18 | `pcheader_base[8 + pointer_size*7]` (pointer-sized offset) |

For each of `func_num` entries it creates a `FuncInfo` object pointing at `func_list_base + i * functab_field_size * 2`, then calls `GolangFunction.create_function()` to get an arch-appropriate subclass.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:145-195]()

### Hardcoded Function Initialization

`init_hardcode_functions()` iterates all functions already known to Ghidra and attempts to construct a `GolangFunction` for any that were not found in the functab. It calls `GolangFunction.create_chk_copy_or_set_function()`, which tries to pattern-match the function body as a `runtime.duffcopy` or `runtime.duffzero` variant. This handles generated assembly stubs that the Go compiler emits outside the normal function table.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:197-212]()

### modify()

`modify()` iterates `gofunc_list` and, depending on which options are enabled, calls:

| Option flag | Method called | Effect |
|---|---|---|
| `rename_option` | `rename_func(gofunc)` | Sets function name in Ghidra using `SourceType.USER_DEFINED` |
| `param_option` | `modify_func_param(gofunc)` | Applies corrected parameter and return types |
| `comment_option` | `add_func_info_comment(gofunc)` | Writes a plate comment |
| `comment_option` | `add_file_line_comment(gofunc)` | Writes pre-comments at PC offsets |

**Rename**: Spaces in Go function names (e.g. `main.(*T).method`) are replaced with underscores before calling `func.setName()`.

**Parameter modification**: Sets the return type to `VoidDataType` first, then calls `func.updateFunction()` with `FunctionUpdateType.CUSTOM_STORAGE` to apply the computed parameter list and optional return parameter.

**Plate comment** format:
```
Name: <func_name>
Start: <func_addr>
End: <func_addr + func_size>
```

**Pre-comments**: For each entry in `file_line_comment_map`, a `CodeUnit.PRE_COMMENT` is placed at `func_addr + offset`. The comment text is produced by `FileLine.toString()`.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:79-265]()

---

## FuncInfo

`FuncInfo` ([FuncInfo.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java)) parses a single entry from the Go runtime's `functab` and the associated `_func` struct that it points to.

### FuncInfoTab (Inner Class)

`FuncInfoTab` holds the raw pointers read from the functab array:

| Field | Meaning |
|---|---|
| `func_addr` | Entry point of the function (absolute address) |
| `info_addr` | Absolute address of the `_func` struct |
| `next_func_addr` | Entry point of the next function (used to compute size) |

### Parsed _func Fields

After resolving `info_addr`, `parse_func_info()` reads the `_func` struct fields:

| Field | Type | Description |
|---|---|---|
| `func_addr` | pointer/uint32 | Redundant entry point (validated against functab unless `force=true`) |
| `name_offset` | int32 | Offset into the name table for the function's name string |
| `arg_size` | int32 | Total size of arguments in bytes |
| `pcsp_offset` | int32 | Offset into the PC data section for the pcsp table |
| `pcfile_offset` | int32 | Offset into the PC data section for the pcfile table |
| `pcln_offset` | int32 | Offset into the PC data section for the pcln table |
| `cu_offset` | int32 | Offset into the cutab for this compilation unit (Go ≥ 1.16) |

The field size of `func_addr` in the functab entries and in `_func` is `pointer_size` for Go < 1.18 and 4 bytes for Go ≥ 1.18. In Go ≥ 1.18, address values stored in the functab are relative to the `.text` base and must have the text base added back.

The `force` flag skips the validation that `info_tab.get_func_addr() == func_entry_value`. This is useful when the binary has been partially modified.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java:59-195]()

---

## GolangFunction

`GolangFunction` ([GolangFunction.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java)) represents a single Go function and coordinates all parsing of its metadata. It is instantiated via two factory methods:

- `create_function(go_bin, service, info, disasm_option)` — normal path from functab
- `create_chk_copy_or_set_function(go_bin, service, func, disasm_option)` — hardcode path for duffcopy/duffzero

Both dispatch to the correct architecture-specific subclass.

**Factory dispatch logic (GolangFunction.java:120-146)**

```mermaid
flowchart TD
    CF["create_function(FuncInfo)"] --> isX86{"go_bin.is_x86()"}
    isX86 -->|"yes"| X86["new GolangFunctionX86"]
    isX86 -->|"no"| isARM{"go_bin.is_arm()"}
    isARM -->|"yes"| ARM["new GolangFunctionArm"]
    isARM -->|"no"| isPPC{"go_bin.is_ppc()"}
    isPPC -->|"yes"| PPC["new GolangFunctionPpc"]
    isPPC -->|"no"| isRV{"go_bin.is_riscv()"}
    isRV -->|"yes"| RV["new GolangFunctionRiscv"]
    isRV -->|"no"| BASE["new GolangFunction"]
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:120-146]()

### init_func() Sequence

When constructed from a `FuncInfo`, `init_func()` runs the following chain:

```mermaid
flowchart TD
    A["init_func()"] --> B["disassemble() if disasm_option"]
    B --> C["get or create Ghidra Function at func_addr"]
    C --> D["init_func_name()"]
    D --> E["init_file_line_map()"]
    E --> F["init_args_size()"]
    F --> G["init_param_dt_list()"]
    G --> H["init_ret_size()"]
    H --> I["init_ret_dt_list()"]
    I --> J["inspect GolangDatatypeRecord for method receiver types"]
    J --> K["init_regs_arg()"]
    K --> K1["init_frame_map()"]
    K1 --> K2["check_inst_builtin_reg_arg() loop"]
    K2 --> K3["check_inst_reg_arg() loop"]
    K3 --> L["init_regs_ret()"]
    L --> M["init_params_var()"]
    M --> N["init_ret_var()"]
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:510-591]()

### Function Name Resolution

`init_func_name()` resolves the name base address from the pcheader, then adds `name_offset` from `FuncInfo`:

| Go Version | Name base |
|---|---|
| < 1.16 | `pcheader_base + name_offset` |
| 1.16 – 1.17 | `pcheader_base[8 + pointer_size*2]` + `name_offset` |
| ≥ 1.18 | `pcheader_base[8 + pointer_size*3]` + `name_offset` |

The name is read as a null-terminated string with `go_bin.create_string_data()`.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:593-628]()

---

## PC Table Parsing

The Go runtime embeds three per-function PC tables in the binary. All three are encoded in the same variable-length zigzag format.

### Encoding Format

The tables encode delta pairs `(value_delta, pc_delta)`. Each value in the pair is read by `read_pc_data()`:

- Bytes are accumulated with 7-bit payloads and a continuation bit in the MSB (similar to ULEB128).
- After reading, `zig_zag_decode()` maps the unsigned value back to a signed delta:
  - If the low bit is 1: `value = -((value >> 1) + 1)`
  - If the low bit is 0: `value = value >> 1`

The PC delta is multiplied by `go_bin.get_quantum()` (the minimum instruction size for the ISA) to get byte offsets.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:881-902]()

### pcln — Line Number Table

`init_file_line_map()` reads the pcln table to build `file_line_comment_map`:

1. Iterates pairs of `(line_number_delta, pc_delta)`.
2. Accumulates absolute `line_num` and `pc_offset`.
3. For each PC range, looks up the source file name from the pcfile table.
4. Stores a `FileLine(func_addr, key, size, file_name, line_num, go_version)` at key `pc_offset - pc_delta` (the start of the range).
5. Stops when a zero delta pair is seen (after the first entry).

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:630-698]()

### pcfile — File Number Table

`get_pc_to_file_name_list()` reads the pcfile table to build a list of `PcFile` records, each holding `(offset, size, name)`. File number resolution differs by version:

| Go Version | Resolution |
|---|---|
| < 1.16 | Index directly into `file_name_list` (pre-loaded from pcheader) |
| ≥ 1.16 | Index into cutab at `cu_offset + file_no`, then into the file table to read the name string |

In Go ≥ 1.16, if `cu_offset == 0xffffffff` the function has no file information and the loop returns early.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:782-879]()

### pcsp — Stack Pointer Table

`init_frame_map()` reads the pcsp table into `frame_map: Map<Integer, Long>`. This maps PC offsets to frame sizes. The frame map is consumed by `init_regs_arg()` which calls it before scanning instructions for argument registers.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:700-757]()

---

## Parameter Type Determination

Parameter types are determined in two stages. First, `init_args_size()` computes `arg_num` from `arg_size` read out of `FuncInfo`:

```
arg_num = arg_size / pointer_size + (arg_size % pointer_size == 0 ? 0 : 1)
```

Then `init_param_dt_list()` builds a `List<DataType>` of sized `Undefined` types based on `arg_num` and the pointer size. If the last argument's size is not a multiple of the pointer size, the last entry uses the remainder size.

The list may be refined by `insert_params_dt_list()` when a matching `GolangDatatypeRecord` is found — specifically to inject the concrete receiver type for methods found in the `UncommonType` metadata.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:235-289]()

### Register Argument Detection

`init_regs_arg()` determines whether arguments are passed in registers or on the stack:

```mermaid
flowchart TD
    A["init_regs_arg()"] --> B["init_frame_map()"]
    B --> C["Iterate instructions from func_addr"]
    C --> D["check_inst_builtin_reg_arg(inst, builtin_reg_state, builtin_reg_arg)"]
    D --> E["check_inst_reg_arg(inst, builtin_reg_state)"]
    E --> F{"is_reg_arg?"}
    F -->|"yes"| G["Fill reg_arg from get_reg_arg_name(i) for i=0..arg_num"]
    F -->|"no"| H{"is_builtin_reg?\n(arg_num==0 and builtin_reg_arg.size>=2)"}
    H -->|"yes"| I["reg_arg = builtin_reg_arg"]
    H -->|"no"| J["reg_arg is empty: stack-based"]
```

- `check_inst_builtin_reg_arg()`: scans the function prologue to identify which registers are read before being written. These heuristically identify the function's register arguments when formal metadata is absent (pre-register-ABI builds).
- `check_inst_reg_arg()`: returns `true` to signal that the function uses the register-based calling convention introduced in Go 1.17 (x86) or 1.18 (ARM, PPC, RISC-V).

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:421-468]()

### Return Type Handling

`init_regs_ret()` applies only to Go ≥ 1.17 with 64-bit pointer size. For earlier versions, `ret_size` and `ret_num` are forced to 0. When enabled, return registers are taken from the same `get_reg_arg_name()` sequence as arguments.

If there are multiple return values, `init_ret_var()` packs them into a `StructureDataType` named `ret_datatype_<count>`. If the return lands on the stack, the return parameter is silently omitted.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:469-492](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:386-419]()

---

## Data Flow Summary

**End-to-end flow from pcheader to Ghidra annotations**

```mermaid
flowchart LR
    subgraph "Binary (pclntab)"
        FT["functab\n(func_list_base)"]
        FS["_func struct\n(info_addr)"]
        NT["name table\n(name_offset)"]
        PCLN["pcln table\n(pcln_offset)"]
        PCFILE["pcfile table\n(pcfile_offset)"]
        PCSP["pcsp table\n(pcsp_offset)"]
        CUTAB["cutab\n(cu_offset)"]
        FNT["file name table"]
    end

    subgraph "Java Objects"
        FI["FuncInfo\n(per function)"]
        GF["GolangFunction\n(per function)"]
        FL["Map Integer FileLine\nfile_line_comment_map"]
        FM["Map Integer Long\nframe_map"]
    end

    subgraph "Ghidra Program"
        GHF["Function\n(renamed)"]
        PLATE["PLATE_COMMENT\n(Name/Start/End)"]
        PRE["PRE_COMMENT\n(source file:line)"]
        PARAMS["Parameters\n(typed VariableStorage)"]
    end

    FT --> FI
    FS --> FI
    FI --> GF
    NT --> GF
    PCLN --> FL
    PCFILE --> FL
    CUTAB --> FL
    FNT --> FL
    PCSP --> FM
    FL --> GF
    FM --> GF
    GF --> GHF
    GF --> PLATE
    GF --> PRE
    GF --> PARAMS
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:79-265](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:510-591](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java:59-195]()

---

# Page: Architecture-Specific Function Implementations

# Architecture-Specific Function Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionRiscv.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionRiscv.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java)

</details>



This page documents the four concrete subclasses of `GolangFunction` that handle ISA-specific register calling conventions and memory operation pattern matching: `GolangFunctionX86`, `GolangFunctionArm`, `GolangFunctionPpc`, and `GolangFunctionRiscv`. It covers the register argument arrays for each ISA, the `check_inst_builtin_reg_arg` / `check_inst_reg_arg` dispatch logic, the `runtime.duffcopy` and `runtime.duffzero` state machine implementations, and ARM-specific Thumb mode handling.

For the parent class structure and how parameters are assembled into Ghidra `VariableStorage` objects, see the broader Function Analysis and Modification description in [3.3](#3.3). For how these objects are instantiated during function table iteration, see [3.1](#3.1) and [3.2](#3.2).

---

## Class Hierarchy and Factory Dispatch

All architecture-specific classes extend `GolangFunction`. Concrete subclasses are never instantiated directly; two static factory methods on `GolangFunction` choose the correct subclass based on the target binary's architecture as reported by `GolangBinary`.

**Factory method dispatch diagram:**

```mermaid
flowchart TD
    CF["GolangFunction.create_function(go_bin, service, info, disasm_option)"]
    CCOF["GolangFunction.create_chk_copy_or_set_function(go_bin, service, func, disasm_option)"]

    CF --> X86C["GolangFunctionX86(go_bin, service, info, disasm_option)\nif go_bin.is_x86()"]
    CF --> ARMC["GolangFunctionArm(go_bin, service, info, disasm_option)\nif go_bin.is_arm()"]
    CF --> PPCC["GolangFunctionPpc(go_bin, service, info, disasm_option)\nif go_bin.is_ppc()"]
    CF --> RISCVC["GolangFunctionRiscv(go_bin, service, info, disasm_option)\nif go_bin.is_riscv()"]
    CF --> BASE["GolangFunction(go_bin, service, info, disasm_option)\nfallback"]

    CCOF --> X86D["GolangFunctionX86(go_bin, service, func, disasm_option)"]
    CCOF --> ARMD["GolangFunctionArm(go_bin, service, func, disasm_option)"]
    CCOF --> PPCD["GolangFunctionPpc(go_bin, service, func, disasm_option)"]
    CCOF --> RISCVD["GolangFunctionRiscv(go_bin, service, func, disasm_option)"]
    CCOF --> BASED["GolangFunction(go_bin, service, func, disasm_option)"]
```

- `create_function` is called for every entry in the Go function table (functab). See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:120-146]()
- `create_chk_copy_or_set_function` is called for existing Ghidra functions not found in the table, to attempt `runtime.duffcopy` / `runtime.duffzero` identification. See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:197-212]()

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:120-146](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:197-212]()

---

## Register Argument Arrays

Each subclass declares a static `reg_arg_str` array. This array defines the ordered sequence of registers used to pass integer/pointer arguments under Go's register-based calling convention (introduced in Go 1.17 for AMD64, Go 1.18 for the other ISAs).

| ISA | Class | `reg_arg_str` | Count |
|---|---|---|---|
| AMD64 | `GolangFunctionX86` | `RAX, RBX, RCX, RDI, RSI, R8, R9, R10, R11` | 9 |
| AArch64 | `GolangFunctionArm` | `x0, x1, x2, x3, x4, x5, x6, x7, x8, x9, x10, x11, x12, x13, x14, x15` | 16 |
| PowerPC64 | `GolangFunctionPpc` | `r3, r4, r5, r6, r7, r8, r9, r10, r14, r15, r16, r17` | 12 |
| RISC-V 64 | `GolangFunctionRiscv` | `a0, a1, a2, a3, a4, a5, a6, a7, s0, s1, s2, s3, s4, s5, s6, s7` | 16 |

Notes:
- PowerPC skips `r11`, `r12`, `r13`. The `reg_arg_str` array in `GolangFunctionPpc` jumps from `r10` to `r14`, reflecting the Go runtime's PPC64 register conventions.
- The base `GolangFunction` class implements `get_reg_arg_name()` returning `""` and `get_reg_arg_count()` returning `0`. Subclasses override both to expose their arrays.

`get_reg_arg_name(int arg_count)` is an index lookup into `reg_arg_str`. `get_reg_arg_count()` returns `reg_arg_str.length`. These are consumed inside `GolangFunction.init_regs_arg()` to populate the `reg_arg` list.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java:25-25](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:27-27](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java:16-16](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionRiscv.java:16-16]()

---

## Calling Convention Detection

The base class `init_regs_arg()` drives two separate detection passes over the instructions of a function. Each pass calls an overridden hook method.

**Detection flow inside `init_regs_arg()`:**

```mermaid
flowchart TD
    START["init_regs_arg()"]
    ITER["Iterate instructions from func_addr\nwhile offset < func_addr + func_size"]
    BUILTIN["check_inst_builtin_reg_arg(inst, builtin_reg_state, builtin_reg_arg)\nISA-specific override"]
    REG["check_inst_reg_arg(inst, builtin_reg_state)\nISA-specific override"]
    DONE_ITER["End of instruction loop"]
    DECIDE["Determine which register list to use"]
    USE_BUILTIN["is_builtin_reg=true\nreg_arg = builtin_reg_arg"]
    USE_REG["is_reg_arg=true\nreg_arg = reg_arg_str[0..arg_num-1]"]
    EMPTY["reg_arg = empty list\n(stack-only or no args)"]

    START --> ITER
    ITER --> BUILTIN
    BUILTIN --> REG
    REG --> ITER
    ITER --> DONE_ITER
    DONE_ITER --> DECIDE
    DECIDE -->|"arg_num==0 && builtin_reg_arg.size>=2 && !is_reg_arg"| USE_BUILTIN
    DECIDE -->|"is_reg_arg==true"| USE_REG
    DECIDE -->|"neither"| EMPTY
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:425-467]()

### `check_inst_builtin_reg_arg` — Pre-Register-ABI Argument Detection

This method detects which registers are used as incoming arguments for functions compiled with Go's stack-based calling convention (before Go 1.17 on AMD64). It maintains a `builtin_reg_state` map tracking whether each base register has been **READ** (`REG_FLAG.READ`) or **WRITTEN** (`REG_FLAG.WRITE`). If a register is read before it has been recorded, it is treated as a function argument.

Only `GolangFunctionX86` and `GolangFunctionArm` override this method. The other ISA classes inherit the base no-op.

**X86 rules** ([GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java:36-78]()):
- Returns `true` (signals "stop scanning") on `RET` or `JMP`.
- Skips registers involved in self-XOR (`XOR reg, reg`) — these are zero-idioms, not reads.
- Skips `PUSH` and `XCHG` input objects.
- Excludes: PC register, SP register, any register whose name contains "SP", `BP`, and `XMM15` (used as a zero register by the Go runtime).
- A register not yet in `builtin_reg_state` appearing as an input is added with `REG_FLAG.READ` and appended to `reg_arg`.
- Output registers not yet in `builtin_reg_state` are recorded with `REG_FLAG.WRITE`.

**ARM rules** ([GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:52-87]()):
- Returns `true` on `ret` or `b`.
- Excludes: PC register, SP register, `sp` string match, and the `lr` (link register).
- Otherwise applies the same read-before-write logic.

### `check_inst_reg_arg` — Register-ABI Activation

This method determines whether the function uses Go's register-based calling convention (Go 1.17+ on AMD64, Go 1.18+ on others). It returns a boolean; a `true` result causes `init_regs_arg()` to populate `reg_arg` from `reg_arg_str` rather than from `builtin_reg_arg`.

| Class | Version Gate | Pointer Size Gate | Logic |
|---|---|---|---|
| `GolangFunctionX86` | `>= GO_1_17_LOWEST` | `== 8` (64-bit only) | Returns `true` for non-assembly files. For `.s` assembly files: returns `true` only if instruction is `MOV [RSP+offset], reg` where `reg` is in `reg_arg_str` and not already written |
| `GolangFunctionArm` | `>= GO_1_18_LOWEST` | `== 8` | Always returns `true` when gates pass |
| `GolangFunctionPpc` | `>= GO_1_18_LOWEST` | `== 8` | Always returns `true` when gates pass |
| `GolangFunctionRiscv` | `>= GO_1_18_LOWEST` | `== 8` | Always returns `true` when gates pass |

The X86 case has additional nuance for assembly files: it scans for patterns like `MOV [RSP+disp], RAX` to confirm register argument usage, and excludes registers that have already been written to (to avoid false positives from spill code).

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java:94-135](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:103-108](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java:44-50](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionRiscv.java:40-45]()

---

## PowerPC Stack Base Offset

`GolangFunctionPpc` also overrides `get_arg_stack_base()`:

```
@Override
int get_arg_stack_base() {
    return go_bin.get_pointer_size() * 3;
}
```

See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java:40-43]().

This returns `pointer_size * 3` (24 bytes on 64-bit PPC). This offset accounts for the PPC64 ABI linkage area (back-chain, CR save, LR save slots) that precedes the first argument on the stack. The base class returns `0`, which is appropriate for x86, ARM, and RISC-V.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java:40-43](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:227-229]()

---

## ARM Thumb Mode Handling

`GolangFunctionArm` overrides `disassemble()` to set the `TMode` context register to `0` (ARM mode) before delegating to the base class disassembler. This prevents Ghidra from disassembling Go functions as Thumb instructions.

```
@Override
void disassemble() {
    Register tmode = go_bin.get_register("TMode").orElse(null);
    if (tmode != null) {
        go_bin.set_register_value(tmode, get_func_addr(), get_func_addr(), BigInteger.ZERO);
    }
    super.disassemble();
}
```

See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:38-49]().

The comment in the source notes that calling `set_register_value` with a range of `(func_addr, func_addr.add(func_size))` causes a `NullPointerException` in some already-disassembled functions; therefore both start and end are set to `func_addr`.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:38-49]()

---

## `runtime.duffcopy` and `runtime.duffzero` Pattern Matching

Go's compiler can emit call-free inlined memory copy and memory zero loops using jump tables into `runtime.duffcopy` and `runtime.duffzero`. When `FunctionModifier.init_hardcode_functions()` encounters a Ghidra function not in the functab, it calls `create_chk_copy_or_set_function()`, which in turn calls the architecture-specific `check_memcopy()` and `check_memset()`.

Only `GolangFunctionX86` and `GolangFunctionArm` implement these; the PPC and RISC-V classes fall back to the base no-op (returning `false`).

### State Machine Overview

Both methods use a simple enum-based state machine walking forward from the function entry point until a return instruction is reached.

**Diagram: `check_memcopy` state machines**

```mermaid
stateDiagram-v2
    direction LR
    state "GolangFunctionX86.check_memcopy" as X86COPY {
        [*] --> GET_SRC
        GET_SRC --> ADD_SRC : "MOV tmp_reg, [SI+...]"
        ADD_SRC --> SET_DST : "ADD SI, imm"
        SET_DST --> ADD_DST : "MOV [DI+...], tmp_reg"
        ADD_DST --> GET_SRC : "ADD DI, imm"
        GET_SRC --> [*] : "RET"
    }

    state "GolangFunctionArm.check_memcopy" as ARMCOPY {
        [*] --> GET_SRC2
        GET_SRC2 --> SET_DST2 : "ldr/ldp"
        SET_DST2 --> GET_SRC2 : "str/stp"
        GET_SRC2 --> [*] : "ret"
    }
```

**Diagram: `check_memset` state machines**

```mermaid
stateDiagram-v2
    direction LR
    state "GolangFunctionX86.check_memset" as X86SET {
        [*] --> SCAN
        SCAN --> SCAN : "MOVUPS [DI+offset], XMM\nSTOSD\nLEA DI, [DI+imm]"
        SCAN --> [*] : "RET"
    }

    state "GolangFunctionArm.check_memset" as ARMSET {
        [*] --> SCAN2
        SCAN2 --> SCAN2 : "str reg, [base+offset]\nstp xzr, xzr, [base+offset]"
        SCAN2 --> [*] : "ret"
    }
```

### X86 `check_memcopy` Detail

- Registers used: `SI` (source), `DI` (destination).
- Stage `GET_SRC`: expects `MOV tmp_reg, [SI+...]`. Records `src_reg=SI`, saves the temp register name.
- Stage `ADD_SRC`: expects `ADD SI, imm`. Accumulates `imm` into `size`.
- Stage `SET_DST`: expects `MOV [DI+...], tmp_reg`. Records `dst_reg=DI` and `inner_datatype` based on register bit width (or 4 bytes for XMM).
- Stage `ADD_DST`: expects `ADD DI, imm`. Returns to `GET_SRC`.
- On success: sets `func_name` to `runtime.duffcopy_<hex_size>`, constructs `params` with two `PointerDataType` parameters mapped to `DI` and `SI`.

See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java:143-257]().

### X86 `check_memset` Detail

- Recognizes three instruction patterns for zeroing memory:
  - `STOSD` with `DI` as the destination.
  - `MOVUPS [DI+offset], XMM` (16-byte zero chunk).
  - `LEA DI, [DI+imm]` (advance pointer without writing).
- Tracks a `start` offset (from the first memory write) and accumulates `size`.
- On success: sets `func_name` to `runtime.duffzero_<hex_start>_<hex_size>`, constructs `params` with a destination pointer and a source value register.

See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java:259-372]().

### ARM `check_memcopy` Detail

- Two stages: `GET_SRC` (load via `ldr`/`ldp`) and `SET_DST` (store via `str`/`stp`).
- `ldr` handles single-register loads; `ldp` handles register-pair loads (two registers loaded simultaneously from a base+offset).
- `str`/`stp` mirror the load instructions for the destination.
- Size accumulated from scalar offset operands; for `stp` without an explicit scalar offset, 16 bytes is assumed.
- On success: `func_name` set to `runtime.duffcopy_<hex_size>`.

See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:114-269]().

### ARM `check_memset` Detail

- Recognizes `str reg, [base+offset]` and `stp xzr, xzr, [base+offset]`.
- For `stp`, both source registers must be `xzr` (the AArch64 zero register).
- Size accumulated from scalar offset operands; defaults to 16 for `stp` without explicit offset.
- On success: `func_name` set to `runtime.duffzero_<hex_start>_<hex_size>`.

See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:271-377]().

---

## Per-ISA Feature Matrix

The following table summarises which methods each class overrides and what conditions gate their behaviour.

| Feature | `GolangFunctionX86` | `GolangFunctionArm` | `GolangFunctionPpc` | `GolangFunctionRiscv` |
|---|---|---|---|---|
| `reg_arg_str` | 9 regs (RAX…R11) | 16 regs (x0…x15) | 12 regs (r3…r17) | 16 regs (a0…s7) |
| `check_inst_builtin_reg_arg` | ✓ (full scan) | ✓ (full scan) | ✗ (base no-op) | ✗ (base no-op) |
| `check_inst_reg_arg` | ✓ Go ≥ 1.17, 64-bit | ✓ Go ≥ 1.18, 64-bit | ✓ Go ≥ 1.18, 64-bit | ✓ Go ≥ 1.18, 64-bit |
| `get_arg_stack_base` | `0` (default) | `0` (default) | `pointer_size * 3` | `0` (default) |
| `disassemble` override | ✗ | ✓ (TMode = 0) | ✗ | ✗ |
| `check_memcopy` | ✓ | ✓ | ✗ | ✗ |
| `check_memset` | ✓ | ✓ | ✗ | ✗ |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java:1-373](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:1-378](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java:1-51](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionRiscv.java:1-46]()

---

# Page: Source File and Line Mapping

# Source File and Line Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/FileLine.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/FileLine.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/function/FileLineTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/function/FileLineTest.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java)
- [scripts/go_common_src_files.py](scripts/go_common_src_files.py)

</details>



This page documents the `FileLine` class, its role in associating machine code offsets with Go source file paths and line numbers, how those associations are rendered as Ghidra pre-comments, and the offline script (`go_common_src_files.py`) that generates the embedded standard-library path list. For details on how `FileLine` objects are consumed by the function name guessing subsystem, see [4.3](#4.3). For the broader function analysis pipeline that calls into `init_file_line_map`, see [3.3](#3.3).

---

## Overview

Go binaries compiled without `-trimpath` embed a complete source file and line table in the `pclntab` section. The extension reads this table and attaches clickable source URLs as Ghidra pre-comments on every instruction range within each function. The `FileLine` class is the data-carrier for one such mapping entry.

**Data flow summary:**

```mermaid
flowchart LR
    A["pclntab (pcfile / pcln tables)"]
    B["GolangFunction.init_file_line_map()"]
    C["Map<Integer, FileLine>\n(file_line_comment_map)"]
    D["FunctionModifier.add_file_line_comment()"]
    E["Ghidra PRE_COMMENT\n{@url https://github.com/...}"]
    A --> B --> C --> D --> E
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:630-697](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:254-265]()

---

## The `FileLine` Class

**File:** [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/FileLine.java]()

`FileLine` implements `java.io.Serializable`. Each instance represents a single entry in a function's PC-to-source-file/line mapping.

### Fields

| Field | Type | Description |
|---|---|---|
| `func_addr` | `Address` | Entry point of the containing function |
| `offset` | `int` | PC offset (bytes from `func_addr`) at which this entry begins |
| `size` | `int` | Number of bytes in the instruction range covered |
| `file_name` | `String` | Raw source file path as stored in `pclntab` |
| `line_num` | `long` | Line number within `file_name` |
| `go_version` | `String` | Go version string (e.g. `"go1.20"`) for stdlib URL construction |

Constructor signature (inferred from test usage [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/function/FileLineTest.java:47]() and construction in `GolangFunction` [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:695]()):

```
FileLine(Address func_addr, int offset, int size, String file_name, long line_num, String go_version)
```

---

### `toString()` — GitHub URL Generation

`toString()` returns a string in Ghidra's clickable annotation format: `{@url <url>}`. The URL construction logic handles four categories of source paths:

```mermaid
flowchart TD
    Input["file_name string"]
    A{"starts with /…/pkg/mod/\nor is a module path?"}
    B{"github.com/\nprefix?"}
    C{"golang.org/x/\nprefix?"}
    D["stdlib URL:\nhttps://github.com/golang/go/blob/{go_version}/src/{file_name}#L{line_num}"]
    E{"pseudo-version?\n(v0.0.0-timestamp-hash)"}
    F["github URL with semver:\nhttps://github.com/{owner}/{repo}/blob/{semver}/{path}#L{line_num}"]
    G["github URL with hash:\nhttps://github.com/{owner}/{repo}/blob/{hash}/{path}#L{line_num}"]
    H["golang.org/x URL:\nhttps://github.com/golang/{pkg}/blob/{version}/{path}#L{line_num}"]

    Input --> A
    A -- "no (stdlib)" --> D
    A -- "yes (strip prefix)" --> B
    B -- "yes" --> E
    E -- "no" --> F
    E -- "yes" --> G
    B -- "no" --> C
    C -- "yes" --> H
```

**Example URL transformations** (from [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/function/FileLineTest.java:106-116]()):

| `file_name` | Line | Result URL |
|---|---|---|
| `runtime/runtime.go` | 10 | `https://github.com/golang/go/blob/go1.20/src/runtime/runtime.go#L10` |
| `github.com/tmp/pmt/v5@v5.3.0/batch.go` | 1 | `https://github.com/tmp/pmt/blob/v5.3.0/batch.go#L1` |
| `github.com/tmp/tmp-client@v0.0.0-20200128182646-c69cb7680fd4/repo_hook.go` | 1 | `https://github.com/tmp/tmp-client/blob/c69cb7680fd4/repo_hook.go#L1` |
| `golang.org/x/tools@v0.9.3/go/ssa/create.go` | 1 | `https://github.com/golang/tools/blob/v0.9.3/go/ssa/create.go#L1` |
| `/temp/pkg/mod/golang.org/x/tools@v0.9.3/go/ssa/create.go` | 1 | `https://github.com/golang/tools/blob/v0.9.3/go/ssa/create.go#L1` |

For pseudo-versions (`v0.0.0-<timestamp>-<hash>`), only the `<hash>` portion is used as the git ref.

Sources: [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/function/FileLineTest.java:96-116]()

---

### Serialization

`FileLine` implements `java.io.Serializable` so that it can be stored and retrieved via Ghidra's program database services. The `test_serialize` test in [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/function/FileLineTest.java:119-134]() round-trips a `FileLine` through Java object serialization and asserts that `toString()` produces identical output before and after. This is required because `FileLine` objects are stored as values in `CallingFuncInfo` records used by the name-guessing subsystem (see [4.3](#4.3)).

---

## `FILE_NAME_LIST` — The Embedded Standard-Library Path Set

`FileLine` contains a large `private static final List<String>` field named `FILE_NAME_LIST` [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/FileLine.java:12]().

This list contains the source file paths (relative to the Go `src/` directory) that appear in **every** supported Go version's standard library. Its purpose is to distinguish stdlib paths from third-party module paths during URL construction: a file name present in `FILE_NAME_LIST` is treated as a stdlib path and gets the `https://github.com/golang/go/blob/{go_version}/src/` URL prefix.

---

## `go_common_src_files.py` — Generating `FILE_NAME_LIST`

**File:** [scripts/go_common_src_files.py]()

This offline script populates the `FILE_NAME_LIST` constant. It is run against a local clone of the Go source repository.

### Algorithm

```mermaid
flowchart TD
    A["Parse repo_dir argument"]
    B["For each version in versions list\n(go1.15 → go1.25.0)"]
    C["git checkout {version_tag} in repo_dir"]
    D["Walk repo_dir/src/**\ncollect .go, .s, .S file paths"]
    E["Compute set intersection\nacross all versions"]
    F["Sort result"]
    G["Print as quoted comma-separated list\nfor embedding in FileLine.java"]

    A --> B --> C --> D --> B
    D --> E --> F --> G
```

### Version List

The script checks out these version tags in sequence [scripts/go_common_src_files.py:44-56]():

```
go1.25.0, go1.24.0, go1.23.0, go1.22.0, go1.21.0,
go1.20, go1.19, go1.18, go1.17, go1.16, go1.15
```

### Key functions

| Function | Role |
|---|---|
| `go_checkout(version_tag, repo_dir)` | Runs `git checkout` and sets the global `root` to `repo_dir/src` |
| `files_list()` | Recursively collects all `.go`, `.s`, `.S` paths relative to `root` |
| `main()` | Orchestrates checkout + collection, computes intersection, prints output |

The intersection step [scripts/go_common_src_files.py:63]() ensures that only paths present in **all** listed Go versions are included. This prevents version-specific files from being incorrectly labelled as stdlib paths in binaries compiled with a different Go version.

The printed output is a Java string literal fragment that is manually pasted into the `FILE_NAME_LIST` array initializer in `FileLine.java`.

Sources: [scripts/go_common_src_files.py:1-74]()

---

## How `FileLine` Objects Are Created

`GolangFunction.init_file_line_map()` [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:630-698]() builds `file_line_comment_map: Map<Integer, FileLine>` for each function. The process is:

```mermaid
flowchart TD
    A["Locate pcln table base via FuncInfo.get_pcln_offset()"]
    B["Decode varint pairs (line_num_add, byte_size)\nusing read_pc_data() + zig_zag_decode()"]
    C["Accumulate pc_offset and line_num"]
    D["Call get_pc_to_file_name_list()\n→ List<PcFile>"]
    E{"Go >= 1.16?"}
    F["Resolve file name via cutab + file table\n(per-CU indirection)"]
    G["Index file_name_list directly\n(pre-1.16 flat table)"]
    H["new FileLine(func_addr, key, pc_offset-key, file_name, line_num, go_version)"]
    I["Put into file_line_comment_map at key (pc offset)"]

    A --> B --> C --> D --> E
    E -- "yes" --> F --> H
    E -- "no" --> G --> H
    H --> I
    I --> B
```

### Version-specific file table layout

The pcfile table layout changed significantly across Go versions:

| Version range | File name resolution |
|---|---|
| < Go 1.8 | Flat offset table at pcheader base; `file_name_list` indexed from 0 |
| Go 1.8 – 1.15 | Same flat table but index starts at 1 (`file_no - 1`) |
| Go 1.16 – 1.17 | Separate file table pointer at `pcheader + 8 + pointer_size*4`; CU table at `pcheader + 8 + pointer_size*3` |
| Go 1.18+ | File table at `pcheader + 8 + pointer_size*5`; CU table at `pcheader + 8 + pointer_size*4` |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:782-878]()

---

## How `FileLine` Comments Are Applied

`FunctionModifier.add_file_line_comment()` [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:254-265]() iterates every `FileLine` in each function's `file_line_comment_map` and calls `go_bin.set_comment()` with `CodeUnit.PRE_COMMENT` and the result of `file_line.toString()`.

```mermaid
sequenceDiagram
    participant FM as "FunctionModifier"
    participant GF as "GolangFunction"
    participant FL as "FileLine"
    participant GB as "GolangBinary"

    FM->>GF: "get_file_line_comment_map()"
    GF-->>FM: "Map<Integer, FileLine>"
    loop "for each (offset, fileLine)"
        FM->>GB: "get_address(func_addr, offset)"
        GB-->>FM: "Address"
        FM->>FL: "toString()"
        FL-->>FM: "{@url https://github.com/...}"
        FM->>GB: "set_comment(addr, PRE_COMMENT, url)"
    end
```

The comment option must be enabled in `AnalyzerOption` for this method to be called. See [3.1](#3.1) for configuration details.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:79-97](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:254-265]()

---

## Class and Data Relationships

```mermaid
classDiagram
    class FileLine {
        -Address func_addr
        -int offset
        -int size
        -String file_name
        -long line_num
        -String go_version
        -List~String~ FILE_NAME_LIST
        +get_func_addr() Address
        +get_offset() int
        +get_file_name() String
        +get_line_num() long
        +toString() String
    }

    class GolangFunction {
        -Map~Integer_FileLine~ file_line_comment_map
        +get_file_line_comment_map() Map
        -init_file_line_map() boolean
        -get_pc_to_file_name_list(int) List
    }

    class FunctionModifier {
        -List~GolangFunction~ gofunc_list
        -void add_file_line_comment(GolangFunction)
    }

    class FuncInfo {
        +get_pcln_offset() int
        +get_pcfile_offset() int
        +get_cu_offset() int
    }

    GolangFunction "1" --> "many" FileLine : "file_line_comment_map"
    GolangFunction --> FuncInfo : "reads pcln/pcfile offsets"
    FunctionModifier --> GolangFunction : "iterates gofunc_list"
    FunctionModifier --> FileLine : "calls toString() for PRE_COMMENT"
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/FileLine.java](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:64-66](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:254-265](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java:136-143]()

---

# Page: Function Name Guessing

# Function Name Guessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CommonCallingFuncNameFile.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CommonCallingFuncNameFile.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedName.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedName.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CommonCallingFuncNameFileTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CommonCallingFuncNameFileTest.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/GuessedFuncNamesTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/GuessedFuncNamesTest.java)
- [GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt](GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt)

</details>



This page describes the purpose and overall design of the function name guessing subsystem: what problem it solves, how the three-phase workflow is structured, and how the key data structures connect all phases. For detailed documentation on each component, see:

- [BSim-Based Guessing](#4.2)
- [Call Pattern Resources](#4.3)
- [Guessed Name Storage and Confidence](#4.4)
- [FuncNameGuesser – Guessing Orchestrator](#4.1)

---

## Motivation

Stripped Go binaries discard all function name symbols. The extension's primary analysis pipeline (see [Core Analysis Pipeline](#3)) can recover names for functions that appear in the binary's `pclntab` metadata, but not for functions whose names have been fully stripped or that Ghidra has not yet resolved into function objects.

The guessing subsystem provides a probabilistic complement: given a Go binary that has been partially annotated, it attempts to name the remaining anonymous functions using three independent signals:

| Signal | Source | Confidence assigned |
|---|---|---|
| Binary similarity (BSim) | `golang.mv.db` pattern database | `LOW` |
| Source file / line comment match | `calling_func_name/<os>_<arch>_<version>.txt` | `HIGH` |
| Address offset pattern (placement) | Same per-version file | `LOW` – `MEDIUM` |

All results accumulate into a shared `GuessedFuncNames` map, and only names that meet the user-configured confidence threshold are written back to the Ghidra program.

---

## Package Layout

All guessing code lives in the `golanganalyzerextension.guess` package.

**Component map:**

```mermaid
graph TD
    FNG["FuncNameGuesser\n(orchestrator)"]
    GB["GolangBsim\n(BSim queries)"]
    CFNR["CallingFuncNameResource\n(per-version call data)"]
    CCFNF["CommonCallingFuncNameFile\n(cross-version patterns)"]
    GFN["GuessedFuncNames\n(result accumulator)"]
    GN["GuessedName\n(single entry)"]
    GC["GuessedConfidence\n(priority enum)"]

    FNG --> GB
    FNG --> CFNR
    FNG --> GFN
    CFNR --> CCFNF
    GFN --> GN
    GN --> GC
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:31-44](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java:1-57](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java:1-43]()

---

## Three-Phase Workflow

The entry point is `FuncNameGuesser.guess()`. It runs three phases in sequence, all writing into the same `GuessedFuncNames` instance.

**Phases and confidence levels assigned:**

```mermaid
flowchart TD
    Start(["FuncNameGuesser.guess()"])

    subgraph "Phase 1 – BSim"
        P1A["GolangBsim.guess(guessed_names_holder)"]
        P1B["Derive go_version / os / arch\nfrom ExecutableResult scoring"]
        P1C["Populate GuessedFuncNames\nconfidence = LOW"]
        P1A --> P1B --> P1C
    end

    subgraph "Phase 2 – File/Line Match"
        P2A["CallingFuncNameResource constructor\nload os_arch_version.txt + common_calling_func.txt"]
        P2B["guess_func_name_by_file_line()\nmatch PRE_COMMENT on each function"]
        P2C["Populate GuessedFuncNames\nconfidence = HIGH"]
        P2A --> P2B --> P2C
    end

    subgraph "Phase 3 – Placement Gap-fill"
        P3A["guess_calling_func()\nanalyze call patterns from known names"]
        P3B["get_func_name_by_placement()\noffset-based inference over FunctionIterator"]
        P3C["collect_func_name_by_placement() x5\niterative single-gap fill"]
        P3D["guess_runtime_main() + guess_main()\nspecial-case entry points"]
        P3A --> P3B --> P3C --> P3D
    end

    subgraph "Application"
        R["rename_func_for_guess()\napply names >= confidence threshold\nadd _GAEguess suffix"]
    end

    Start --> P1A
    P1C --> P2A
    P2C --> P3A
    P3D --> R
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:65-83](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:214-231](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:382-403]()

---

## Key Data Structures

### `GuessedConfidence`

A five-level enum defined in [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java:3-8]():

| Ordinal | Name | `priority()` | Typical source |
|---|---|---|---|
| 0 | `VERY_LOW` | 0 | Internal / propagated |
| 1 | `LOW` | 1 | BSim match, placement offset |
| 2 | `MEDIUM` | 2 | `collect_func_name_by_placement` gap-fill |
| 3 | `HIGH` | 3 | File/line comment match |
| 4 | `VERY_HIGH` | 4 | Hardcoded entry-point (`_rt0_<arch>_<os>`) |

The `prev()` method steps one level down (e.g., `VERY_HIGH → HIGH`). This is used when propagating confidence from a known function to its callees, so confidence degrades as the inference chain lengthens.

### `GuessedName`

A simple value object ([GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedName.java:5-47]()) holding three fields:

- `addr` – Ghidra `Address` of the function entry point
- `name` – the candidate function name string
- `confidence` – a `GuessedConfidence` level

Equality is defined over all three fields.

### `GuessedFuncNames`

A map from `Address → GuessedName` ([GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java:10-57]()):

- `put(addr, name, confidence)` – inserts or overwrites. A new entry only overwrites an existing one if its confidence ordinal is **greater than or equal to** the current entry's ordinal. Lower-confidence writes are silently ignored.
- `get_name(addr)` / `get_confidence(addr)` – field accessors.
- `guessed_names()` – returns the full `Collection<GuessedName>`, used for iteration during call-pattern propagation.

This accumulator is shared across all three phases. Because earlier phases assign lower confidence, later phases (file/line, placement) can always overwrite with more authoritative names.

---

## How Phase Results Connect

The diagram below maps each method call to the class that owns it and the confidence it writes.

```mermaid
flowchart LR
    subgraph "GolangBsim"
        GB_guess["guess(GuessedFuncNames)"]
    end

    subgraph "CallingFuncNameResource"
        CFNR_fl["guess_func_name_by_file_line()"]
        CFNR_pl["get_func_name_by_placement()"]
        CFNR_cpl["collect_func_name_by_placement()"]
    end

    subgraph "FuncNameGuesser"
        FNG_rt0["put _rt0_arch_os → VERY_HIGH"]
        FNG_rt["guess_runtime_main()"]
        FNG_m["guess_main()"]
        FNG_gc["analyze_calling_func()"]
    end

    GFN["GuessedFuncNames\n(shared accumulator)"]

    GB_guess -- "LOW" --> GFN
    FNG_rt0 -- "VERY_HIGH" --> GFN
    CFNR_fl -- "HIGH" --> GFN
    FNG_gc -- "src_confidence or prev()" --> GFN
    CFNR_pl -- "LOW" --> GFN
    CFNR_cpl -- "MEDIUM" --> GFN
    FNG_rt -- "src_confidence" --> GFN
    FNG_m -- "src_confidence" --> GFN
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:65-83](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:129-143](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:145-200](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:226-270](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:124-143]()

---

## Applying Results to the Program

After all phases complete, `FuncNameGuesser.rename_func_for_guess()` ([GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:382-403]()) iterates `GuessedFuncNames` and:

1. Skips any entry whose `confidence.ordinal()` is below `AnalyzerOption.get_guess_confidence_func()`.
2. Appends `_GAEguess` to the candidate name to mark it as a guess (e.g., `runtime.schedinit_GAEguess`).
3. If no Ghidra `Function` object exists at the address, creates one via `CreateFunctionCmd`.
4. If a function exists but its current name contains `FUN_` or `entry` (Ghidra's default placeholders), renames it and records it in `GolangAnalyzerExtensionService`.
5. Functions with names that do not match those patterns are left unchanged, preventing overwrites of names already resolved by the main analysis pipeline.

---

## Interaction with the Rest of the Analyzer

The guessing subsystem is optional and runs only when the user has enabled the guess option in `AnalyzerOption`. It is invoked from the top-level `GolangAnalyzerExtensionAnalyzer.added()` method after `FunctionModifier` and `StringExtractor` have already run (see [Core Analysis Pipeline](#3)). The BSim phase also serves a secondary purpose: deriving the Go version, OS, and architecture when `pclntab` metadata is absent or the user has not overridden them manually (see [Analyzer Entry Point and Configuration](#3.1)).

The bundled resource files consumed by this subsystem (`golang.mv.db`, `calling_func_name/*.txt`, `common_calling_func.txt`) are produced offline by the build toolchain described in [Resource Generation Tools](#5).

---

# Page: FuncNameGuesser - Guessing Orchestrator

# FuncNameGuesser - Guessing Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java)
- [GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt](GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt)

</details>



## Purpose and Scope

This page documents `FuncNameGuesser`, the class that coordinates the entire function name guessing pipeline for stripped Go binaries. It covers: the constructor and its dependencies, the full `guess()` method sequence, the sub-phases for entry point labeling, call-pattern propagation, runtime bootstrapping heuristics, placement gap-filling, and the final `rename_func_for_guess()` step that commits results back to Ghidra.

For the BSim similarity query component that `FuncNameGuesser` drives, see [BSim-Based Guessing](#4.2). For the call-pattern resource files and the three lookup strategies delegated to `CallingFuncNameResource`, see [Call Pattern Resources](#4.3). For the `GuessedFuncNames` accumulator and confidence enum, see [Guessed Name Storage and Confidence](#4.4).

---

## Class Overview

`FuncNameGuesser` lives in [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java]() and is instantiated once per analysis run by `GolangAnalyzerExtensionAnalyzer`. It holds three collaborator objects that are initialized during `guess()`:

| Field | Type | Role |
|---|---|---|
| `golang_bsim` | `GolangBsim` | BSim similarity queries; also provides OS/arch/version |
| `calling_func_name_res` | `CallingFuncNameResource` | Loads and queries call-pattern resource files |
| `guessed_names_holder` | `GuessedFuncNames` | Accumulates all guessed addresses and names |

The constructor accepts `Program`, `GolangAnalyzerExtensionService`, and `AnalyzerOption`, storing all three for later use. It does **no** heavy work at construction time.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:31-44]()

---

## Version, OS, and Architecture Resolution

Three accessor methods expose the detected runtime properties. These are consumed internally during `guess()` to select the right resource file:

| Method | Logic |
|---|---|
| `get_go_version()` | If `AnalyzerOption.get_go_version()` is a valid Go version string, wrap and return it. Otherwise delegate to `golang_bsim.get_go_version()`. |
| `get_os()` | Always delegates to `golang_bsim.get_os()`. |
| `get_arch()` | Always delegates to `golang_bsim.get_arch()`. |

The user-specified version override (from `AnalyzerOption`) takes priority over BSim detection for `get_go_version()`, but OS and arch are always BSim-derived.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:46-59]()

---

## The guess() Method — Top-Level Sequence

**Diagram: `guess()` method execution order**

```mermaid
flowchart TD
    A["guess()"] --> B["new GuessedFuncNames()"]
    B --> C["new GolangBsim(program)"]
    C --> D["golang_bsim.guess(guessed_names_holder)"]
    D -->|"returns false"| Z["return — abort"]
    D -->|"returns true"| E["get_entry_point()"]
    E -->|"not null"| F["guessed_names_holder.put(entry, _rt0_{arch}_{os}, VERY_HIGH)"]
    E -->|"null"| G
    F --> G["log go_version"]
    G --> H["new CallingFuncNameResource(os, arch, version)"]
    H --> I["calling_func_name_res.guess_func_name_by_file_line(...)"]
    I --> J["guess_calling_func()"]
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:65-83]()

Key behaviors:
- If `golang_bsim.guess()` returns `false` (BSim unavailable or no matches), the entire guessing pipeline stops immediately.
- The binary entry point is located by `get_entry_point()`, which iterates all Ghidra functions and looks for one whose first instruction has a reference with the special from-address string `"Entry Point"`. If found, it is assigned the synthesized name `_rt0_{arch}_{os}` at `GuessedConfidence.VERY_HIGH`.
- `CallingFuncNameResource` is constructed with the BSim-derived (or user-overridden) OS, arch, and version string, which selects the correct `calling_func_name/{os}_{arch}_{version}.txt` file.

---

## The guess_calling_func() Sub-Phase

After the file/line phase, `guess_calling_func()` runs a multi-step call-graph propagation loop.

**Diagram: `guess_calling_func()` internal steps**

```mermaid
flowchart TD
    A["guess_calling_func()"] --> B["For each addr in guessed_names_holder.addrs()"]
    B --> C["analyze_calling_func(guessed_name, func_name_map)"]
    C --> B
    B --> D["apply_calling_func_analyzed(func_name_map)"]
    D --> E["guess_runtime_main()"]
    E --> F["calling_func_name_res.get_func_name_by_placement(itr, guessed_names_holder)"]
    F --> G["loop x5: collect_func_name_by_placement(guessed_names_holder)"]
    G --> H["guess_main()"]
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:214-231]()

### analyze_calling_func()

`analyze_calling_func()` is a recursive depth-first traversal of the call graph from any already-known function. For each source `GuessedName`, it:

1. Calls `get_calling_func_list(addr)` to collect addresses of all call/jump targets in the function body. Jump targets are only included if they are detected as Go function entry points by `is_go_func_entry_point()`.
2. Queries `calling_func_name_res.get_calling_func_info_list(guessed_name, call_count)` to find the best-matching `CallingFuncInfo` record (closest call-count match within `CALLING_NUM_THRESHOLD`).
3. If a match is found, assigns names from three lists:
   - **`calling`** list: matched to call targets by position from both ends toward the center. Confidence is reduced by one step from `VERY_HIGH`; other levels are kept as-is.
   - **`pre`** list: matched to the first N call targets in order.
   - **`post`** list: matched to the last N call targets in reverse.
4. Each candidate is recorded in a local `func_name_map` (address → list of `GuessedName`). Recursion is suppressed for a `(name, confidence)` pair that already appears at least twice at the same address, preventing loops.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:109-179]()

### apply_calling_func_analyzed()

After the traversal, `apply_calling_func_analyzed()` collapses each address's candidate list to a single winner:

1. Groups candidates by name.
2. For each name group, finds the highest confidence among its members.
3. Picks the name whose group has the highest confidence, with ties broken by the larger group (vote count).
4. Calls `guessed_names_holder.put(addr, freq_name, confidence)`.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:181-212]()

---

## Bootstrapping Heuristics: runtime.main and main.main

Two special-case methods handle functions that are structurally predictable in Go's runtime bootstrap but not easily identified by name matching alone.

### guess_runtime_main()

Locates `runtime.main` by exploiting the structure of `runtime.rt0_go`:

1. Finds guessed names `runtime.rt0_go` and `runtime.newproc` in `guessed_names_holder`. Aborts if either is missing.
2. Walks instructions in `runtime.rt0_go` forward until it finds a `CALL` to `runtime.newproc`.
3. Walks backward from that call. For each non-call instruction, checks its data references. If a reference points to a `Pointer`-typed `Data` object whose value is a Go function entry point, that address is named `runtime.main` at the confidence of `runtime.rt0_go`.
4. Recursively calls `analyze_calling_func` from `runtime.main` to propagate further names.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:233-287]()

### guess_main()

Locates `main.main` using `runtime.main`'s call sequence:

1. Requires both `runtime.main` and `runtime.unlockOSThread` to be in `guessed_names_holder`.
2. Walks call instructions in `runtime.main` forward. Sets a flag when `runtime.unlockOSThread` is called.
3. After the flag is set, the next `COMPUTED_CALL` with exactly one target is labeled `main.main` at the confidence of `runtime.main`.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:289-324]()

---

## Full Internal Call Graph

The following diagram maps all internal methods and their relationships, using actual method names from the source.

**Diagram: `FuncNameGuesser` internal method call graph**

```mermaid
flowchart LR
    guess["guess()"] --> bsim["GolangBsim.guess()"]
    guess --> get_entry_point["get_entry_point()"]
    guess --> cfnr_file_line["CallingFuncNameResource\n.guess_func_name_by_file_line()"]
    guess --> guess_calling_func["guess_calling_func()"]

    guess_calling_func --> analyze_calling_func["analyze_calling_func()"]
    guess_calling_func --> apply_calling_func_analyzed["apply_calling_func_analyzed()"]
    guess_calling_func --> guess_runtime_main["guess_runtime_main()"]
    guess_calling_func --> cfnr_placement["CallingFuncNameResource\n.get_func_name_by_placement()"]
    guess_calling_func --> cfnr_collect["CallingFuncNameResource\n.collect_func_name_by_placement() x5"]
    guess_calling_func --> guess_main["guess_main()"]

    analyze_calling_func --> get_calling_func_list["get_calling_func_list()"]
    analyze_calling_func --> cfnr_info["CallingFuncNameResource\n.get_calling_func_info_list()"]
    analyze_calling_func --> is_go_func_entry_point["is_go_func_entry_point()"]
    analyze_calling_func --> analyze_calling_func

    guess_runtime_main --> analyze_calling_func
    guess_runtime_main --> apply_calling_func_analyzed
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:65-324]()

---

## is_go_func_entry_point()

A helper used by `get_calling_func_list()` to filter jump targets. A jump target is treated as a function entry point if any of the following is true:

- Ghidra already has a `Function` at that address whose `getEntryPoint()` equals it.
- The previous instruction is `null` (start of a block).
- The gap between the previous instruction's end address and the candidate address is greater than 1 byte (indicates a gap in the instruction stream, typical of a new function).

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:326-341]()

---

## rename_func_for_guess()

After `guess()` completes, the analyzer calls `rename_func_for_guess(guessed_names_holder)` to commit results to the Ghidra program.

**Diagram: `rename_func_for_guess()` decision logic per guessed entry**

```mermaid
flowchart TD
    A["for each GuessedName in guessed_names_holder"] --> B{"confidence.ordinal() < threshold\n(AnalyzerOption.get_guess_confidence_func())"}
    B -->|"yes"| SKIP["skip"]
    B -->|"no"| C["func_name = name + '_GAEguess'"]
    C --> D{"Function exists\nat addr?"}
    D -->|"no"| E["create_function(func_name, addr)\nvia CreateFunctionCmd"]
    D -->|"yes"| F{"name contains\n'FUN_' or 'entry'?"}
    F -->|"no"| SKIP2["skip — already named"]
    F -->|"yes"| G["func.setName(func_name, USER_DEFINED)"]
    G --> H["service.add_function(GolangFunctionRecord)"]
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:382-403]()

Key behaviors:

- All guessed names receive the `_GAEguess` suffix to distinguish them visually from names recovered directly from debug metadata.
- The confidence threshold is read from `AnalyzerOption.get_guess_confidence_func()`. Any name whose `GuessedConfidence.ordinal()` is below this threshold is silently skipped.
- If no Ghidra function exists at the guessed address, one is created using `CreateFunctionCmd` before assignment.
- Existing functions are renamed only if their current name contains `FUN_` (auto-generated) or `entry` (common entrypoint placeholder). This protects previously identified names from being overwritten.
- Successfully renamed functions are registered with `GolangAnalyzerExtensionService` via `add_function(GolangFunctionRecord)` so other consumers of the service can see them.

---

## Data Flow Summary

**Diagram: Data flow through `FuncNameGuesser` phases**

```mermaid
flowchart LR
    subgraph "Phase 1: BSim"
        BSIM["GolangBsim.guess()"] -->|"LOW confidence names + OS/arch/version"| GFN["GuessedFuncNames\nguessed_names_holder"]
    end

    subgraph "Phase 2: Entry Point"
        EP["get_entry_point()"] -->|"_rt0_{arch}_{os}\nVERY_HIGH"| GFN
    end

    subgraph "Phase 3: File/Line"
        FL["CallingFuncNameResource\n.guess_func_name_by_file_line()"] -->|"HIGH confidence"| GFN
    end

    subgraph "Phase 4: Call Propagation"
        ACF["analyze_calling_func()\n+ apply_calling_func_analyzed()"] -->|"inherits source confidence"| GFN
        GRM["guess_runtime_main()"] -->|"runtime.main"| GFN
        GFP["get_func_name_by_placement()"] -->|"LOW confidence"| GFN
        CFNBP["collect_func_name_by_placement()\nx5 iterations"] -->|"MEDIUM confidence"| GFN
        GM["guess_main()"] -->|"main.main"| GFN
    end

    subgraph "Phase 5: Apply"
        GFN -->|"filter by confidence threshold"| RFWG["rename_func_for_guess()"]
        RFWG -->|"_GAEguess suffix\nSetName USER_DEFINED"| PROG["Ghidra Program"]
        RFWG -->|"GolangFunctionRecord"| SVC["GolangAnalyzerExtensionService"]
    end
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:65-403]()

---

## Confidence Levels Assigned per Phase

| Phase | Method | Confidence Assigned |
|---|---|---|
| BSim matching | `GolangBsim.guess()` | `LOW` |
| Entry point | `guess()` (inline) | `VERY_HIGH` |
| File/line match | `guess_func_name_by_file_line()` | `HIGH` |
| Call propagation (from VERY_HIGH source) | `analyze_calling_func()` | `HIGH` (one step down) |
| Call propagation (other sources) | `analyze_calling_func()` | inherits source confidence |
| `runtime.main` / `main.main` | `guess_runtime_main()`, `guess_main()` | inherits `rt0_go` / `runtime.main` confidence |
| Placement gap-fill | `get_func_name_by_placement()` | `LOW` |
| Iterative placement fill | `collect_func_name_by_placement()` | `MEDIUM` |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:75, 132-136, 196-200, 265, 277, 313]()

---

# Page: BSim-Based Guessing

# BSim-Based Guessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java)
- [GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt](GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt)

</details>



## Purpose and Scope

This page documents `GolangBsim`, the class responsible for the first phase of the function name guessing pipeline. `GolangBsim` uses Ghidra's BSim (Binary Similarity) framework to compare functions in an unknown Go binary against a pre-built database of known Go standard library functions, producing initial name assignments and deriving the binary's Go version, OS, and CPU architecture.

This page covers the internals of `GolangBsim` only. For the overall guessing pipeline orchestration, see [4.1](#4.1). For the call-pattern-based phases that follow BSim, see [4.3](#4.3). For how guessed names are stored and confidence levels are defined, see [4.4](#4.4). For how the `golang.mv.db` database is built offline, see [5.1](#5.1).

---

## Role in the Guessing Pipeline

`GolangBsim` is the first phase invoked by `FuncNameGuesser.guess()`. Its outputs—a set of tentatively named functions and the detected Go version/OS/arch—feed all subsequent phases.

**BSim Phase Outputs:**

| Output | Consumer |
|---|---|
| `GuessedFuncNames` populated with `GuessedConfidence.LOW` entries | `CallingFuncNameResource` and iterative placement phases |
| `GolangVersion` (via `get_go_version()`) | `FuncNameGuesser.get_go_version()` |
| OS string (via `get_os()`) | `CallingFuncNameResource` resource path, entry-point naming |
| Architecture string (via `get_arch()`) | `CallingFuncNameResource` resource path, entry-point naming |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:65-83]()

---

## Resource: `golang.mv.db`

The BSim pattern database is a bundled H2-format BSim database file named `golang.mv.db`. It contains function signatures for Go standard library functions compiled across multiple Go versions, operating systems, and architectures. This file is located at the root of the extension's resource directory and is accessed at runtime via `ResourceManager.getResource(PATTERN_FILE)`.

Because BSim requires the database to be on the filesystem (not inside a JAR), `GolangBsim` copies the resource to a temporary file before opening it.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:45-46](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:235-256]()

---

## Key Constants

| Constant | Value | Meaning |
|---|---|---|
| `PATTERN_FILE` | `"golang.mv.db"` | Bundled BSim H2 database resource name |
| `IS_GOLANG_FUNC_NUM_THRESHOLD` | `100` | Minimum number of unique BSim matches required to proceed; if fewer, the binary is not considered a Go binary |
| `SIMILARITY_BOUND` | `0.8` | Minimum function similarity score for a BSim match to be accepted |
| `SIGNIFICANCE_BOUND` | `0.0` | Minimum significance threshold (no lower bound applied) |
| `MAX_NUM_FUNCTIONS` | `10000` | Maximum number of results returned from a single BSim query |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:45-51]()

---

## Class Structure

The following diagram maps the class's responsibilities to specific methods.

**`GolangBsim` method responsibility map:**

```mermaid
flowchart TD
    subgraph "GolangBsim (GolangBsim.java)"
        constructor["GolangBsim(program)"]
        init_db["init_database()"]
        crtp["create_resource_temp_file(name)"]
        guess_pub["guess(guessed_names_holder)"]
        init_qs["init_query_service()"]
        get_funcs["get_functions_to_query(program)"]
        exec_q["execute_query(query_service, info)"]
        guess_ver["guess_golang_version(bsim_result_list)"]
        guess_names["guess_function_names(sim_result_list, guessed_names_holder)"]
        judge["judge_func(sim_result)"]
        remove_err["remove_match_mistakes(guessed_names_holder)"]
    end

    constructor --> init_db
    init_db --> crtp
    guess_pub --> init_qs
    init_qs --> crtp
    guess_pub --> get_funcs
    guess_pub --> exec_q
    guess_pub --> guess_ver
    guess_pub --> guess_names
    guess_names --> judge
    guess_names --> remove_err
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:60-68](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:176-201]()

---

## Initialization

The constructor `GolangBsim(Program program)` stores the program reference and immediately calls `init_database()`.

`init_database()` does the following:

1. Calls `create_resource_temp_file("golang.mv.db")` to copy the bundled resource to a temp file.
2. Converts the temp path to a URL, then calls `BSimClientFactory.deriveBSimURL()` to produce a BSim-compatible URL.
3. Calls `BSimClientFactory.buildClient(bsim_url, false)` to get a `FunctionDatabase` instance.
4. Calls `database.initialize()`. If successful, stores the `FunctionDatabase` as `this.database`.
5. Deletes the temp file in a `finally` block.

> **Note:** `init_database()` is separate from `init_query_service()`. The constructor initializes `FunctionDatabase` for direct access (exposed as the `public database` field), while `init_query_service()` creates a second temp file for the `SimilarFunctionQueryService` used during querying. The two extractions are independent.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:203-256]()

---

## `guess()` Execution Flow

The public `guess(GuessedFuncNames guessed_names_holder)` method is the main entry point called by `FuncNameGuesser`. It returns `true` only if the binary is confidently identified as a Go binary and sufficient matches were found.

**`GolangBsim.guess()` sequence:**

```mermaid
sequenceDiagram
    participant FNG as "FuncNameGuesser"
    participant GB as "GolangBsim"
    participant QS as "SimilarFunctionQueryService"
    participant DB as "golang.mv.db (temp copy)"

    FNG->>GB: "guess(guessed_names_holder)"
    GB->>GB: "init_query_service()"
    GB->>DB: "extract to temp file"
    GB->>QS: "new SimilarFunctionQueryService(program)"
    GB->>QS: "initializeDatabase(url)"
    GB->>GB: "get_functions_to_query(program)"
    note over GB: "collect all non-stub FunctionSymbols"
    GB->>QS: "querySimilarFunctions(SFQueryInfo, null, TaskMonitor.DUMMY)"
    QS-->>GB: "List<SimilarityResult>"
    GB->>GB: "BSimMatchResult.generate(sim_result_list, program)"
    GB->>GB: "guess_golang_version(bsim_result_list)"
    note over GB: "parse ExecutableResult scores for OS/arch/version"
    GB->>GB: "guess_function_names(sim_result_list, guessed_names_holder)"
    note over GB: "judge each SimilarityResult, populate GuessedFuncNames"
    GB->>GB: "check size > IS_GOLANG_FUNC_NUM_THRESHOLD (100)"
    GB-->>FNG: "true / false"
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:176-201](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:91-122]()

---

## Query Configuration

`SFQueryInfo` is constructed with the full set of non-stub functions in the program, then configured with the three bounds before execution:

```
query_info.setMaximumResults(MAX_NUM_FUNCTIONS);   // 10000
query_info.setSimilarityThreshold(SIMILARITY_BOUND);  // 0.8
query_info.setSignificanceThreshold(SIGNIFICANCE_BOUND); // 0.0
```

`get_functions_to_query()` iterates `program.getFunctionManager().getFunctionsNoStubs(true)` and casts each `Function` to `FunctionSymbol`, collecting them into a `HashSet`.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:82-96](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:176-201]()

---

## Go Version / OS / Architecture Detection

After the query returns, the raw `List<SimilarityResult>` is converted to `List<BSimMatchResult>` via `BSimMatchResult.generate()`. This list is then passed to `guess_golang_version()`.

`guess_golang_version()` works as follows:

1. Calls `ExecutableResult.generateFromMatchRows(bsim_result_list)` to group match results by the source executable in the BSim database.
2. Sorts the resulting `ExecutableResult[]` by `getSignificanceSum()` descending.
3. Picks the executable with the highest significance sum.
4. Splits the executable's name on `_` and extracts the last three tokens as `os`, `arch`, and `go_version`.

The executable names in `golang.mv.db` follow the naming convention:

```
<binary_name>_<os>_<arch>_<go_version>
```

For example: `sample_linux_amd64_go1.21.0` → OS=`linux`, arch=`amd64`, version=`go1.21.0`.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:145-173]()

---

## Function Name Assignment

### `judge_func(SimilarityResult)`

For each function in the query program, BSim returns a `SimilarityResult` containing one or more `SimilarityNote` entries (each note is a match to a function in the database). `judge_func()` applies a consensus rule:

- Iterates all `SimilarityNote` entries in the result.
- For each note, retrieves the matched `FunctionDescription.getFunctionName()`.
- Two transformations are applied: replacement of the replacement character (`\ufffd`) with `_`, and stripping of the `::` namespace prefix (keeping only the part after `::`) to handle C++-style mangling artifacts.
- If all notes agree on the same function name, that name is accepted.
- If any note disagrees, the result is discarded (returns `null`).

The accepted name is paired with the query function's address (from `orig_func_desc.getAddress()`) and returned as a `Map.Entry<Address, String>`.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:258-287]()

### `remove_match_mistakes(GuessedFuncNames)`

After all `SimilarityResult` entries are processed, `remove_match_mistakes()` scans the accumulated `GuessedFuncNames` for any name that has been assigned to more than one address. Such duplicates indicate an ambiguous or incorrect BSim match (e.g., multiple functions in the unknown binary all matching the same standard library function). All entries with a duplicated name are removed from the result set.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:289-303]()

### `IS_GOLANG_FUNC_NUM_THRESHOLD` Gate

After `remove_match_mistakes()`, if `guessed_names_holder.size()` is not greater than `IS_GOLANG_FUNC_NUM_THRESHOLD` (100), `guess_function_names()` returns `false`, and `guess()` propagates `false` to `FuncNameGuesser`. This signals that the binary does not look like a Go binary and terminates the guessing pipeline early.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:124-143]()

---

## Data Flow Through `GolangBsim`

**Data flow from BSim DB to `GuessedFuncNames`:**

```mermaid
flowchart LR
    res["golang.mv.db\n(bundled resource)"]
    tmp["temp .mv.db file\n(Files.createTempFile)"]
    qs["SimilarFunctionQueryService\n(init_query_service)"]
    sfi["SFQueryInfo\n(SIMILARITY_BOUND=0.8, MAX=10000)"]
    sr["List<SimilarityResult>\n(execute_query)"]
    bmr["List<BSimMatchResult>\n(BSimMatchResult.generate)"]
    er["ExecutableResult[]\n(generateFromMatchRows, sorted by SignificanceSum)"]
    ver["go_version / os / arch\n(split executable name on _)"]
    jf["judge_func\n(consensus name per function)"]
    rmm["remove_match_mistakes\n(remove duplicate names)"]
    gfn["GuessedFuncNames\n(confidence=LOW)"]
    thresh{"size >\nIS_GOLANG_FUNC_NUM_THRESHOLD (100)?"}
    done_t["return true\n(pipeline continues)"]
    done_f["return false\n(pipeline aborted)"]

    res --> tmp --> qs --> sr
    sfi --> qs
    sr --> bmr --> er --> ver
    sr --> jf --> rmm --> gfn --> thresh
    thresh -- "yes" --> done_t
    thresh -- "no" --> done_f
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:176-201](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:124-143](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:145-173]()

---

## Confidence Level Assigned

All names placed into `GuessedFuncNames` by `GolangBsim` are stored at `GuessedConfidence.LOW`. This is the second-lowest confidence level in the five-tier scale. Subsequent phases (file/line matching and placement gap-filling) may promote individual entries to `HIGH` or `MEDIUM`. See [4.4](#4.4) for the full confidence model.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:130]()

---

## Error Handling

| Condition | Behavior |
|---|---|
| `golang.mv.db` resource not found | `create_resource_temp_file()` returns `null`; logged via `Logger.append_message`; method returns `null`/`false` |
| `FunctionDatabase.initialize()` fails | `this.database` set to `null`; message logged |
| BSim URL derivation fails | Logged; `init_query_service()` returns `null` |
| `ErrorCategory.Nodatabase` from `getLastError()` | Logged with URL; returns `null` |
| Query throws exception | Caught; `guess()` returns `false` |
| `AddressOutOfBoundsException` in `judge_func()` | Returns `null` for that result (skipped) |
| Fewer than 100 unique accepted matches | `guess()` returns `false`; pipeline stops |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:98-122](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:203-233](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:258-287]()

---

# Page: Call Pattern Resources

# Call Pattern Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CommonCallingFuncNameFile.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CommonCallingFuncNameFile.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CommonCallingFuncNameFileTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CommonCallingFuncNameFileTest.java)
- [GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt](GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt)

</details>



This page documents `CallingFuncNameResource` and `CommonCallingFuncNameFile`: the classes that load, parse, and query bundled call-pattern resource files, and the three lookup strategies they expose to the guessing pipeline. The actual orchestration of those queries — when they are called, in what order, and how results are merged — is covered in [FuncNameGuesser - Guessing Orchestrator](#4.1). The confidence values assigned by these lookups are defined in [Guessed Name Storage and Confidence](#4.4). For the offline tools that produce the resource files, see [BSim Database and Call Data Extraction](#5.1).

---

## Resource Files

Two kinds of text files are bundled into the extension and consumed at analysis time.

### Per-Version Call Data (`calling_func_name/{os}_{arch}_{version}.txt`)

One file per OS/architecture/Go-version triple. The file name is constructed at runtime by `CallingFuncNameResource` using the format string `"calling_func_name/%s_%s_%s.txt"` (os, arch, version).

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:60-68]()

Each line encodes one function from a reference Go binary:

```
<hex_addr>|<func_name>|<file_line>|<callee1>|<callee2>|...
```

| Field | Type | Description |
|---|---|---|
| `hex_addr` | hex long | Address of the function in the reference binary |
| `func_name` | String | Fully-qualified Go function name |
| `file_line` | String | Source location, e.g. `runtime/proc.go:666` |
| `callee1..N` | String list | Ordered list of functions called by this function |

Example from the test fixture:

```
401000|runtime.schedinit|runtime/proc.go:666|runtime.moduledataverify1|runtime.stackinit|...
402000|_rt0_amd64|runtime/asm_amd64.s:20|runtime.rt0_go
403000|runtime.rt0_go|runtime/asm_amd64.s:30|runtime.settls|runtime.abort|runtime.check|...
```

[GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt:1-6]()

### Cross-Version Common Patterns (`calling_func_name/common_calling_func.txt`)

One file covering all versions. Each line records the stable prefix and suffix of a function's call list across Go versions:

```
<version_list>|<func_name>|pre|<pre_callee1>|...|post|<post_callee1>|...
```

| Field | Description |
|---|---|
| `version_list` | Comma-separated Go version strings this entry applies to |
| `func_name` | Fully-qualified Go function name |
| `pre` | Literal delimiter — callees that appear at the start of the call list |
| `post` | Literal delimiter — callees that appear at the end of the call list |

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CommonCallingFuncNameFile.java:37-79]()

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:59-68](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CommonCallingFuncNameFile.java:14-99](), [GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt:1-6]()

---

## Data Structures

### `CallingFuncInfo`

An immutable record parsed from one line of a per-version file.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:17-57]()

| Field | Type | Getter | Description |
|---|---|---|---|
| `addr` | `long` | `get_addr()` | Reference-binary address |
| `name` | `String` | `get_name()` | Function name |
| `file_line` | `String` | `get_file_line()` | Source file + line |
| `pre` | `List<String>` | `get_pre()` | Pre-call list (from common file) |
| `post` | `List<String>` | `get_post()` | Post-call list (from common file) |
| `calling` | `List<String>` | `get_calling()` | Ordered callee list (from per-version file) |

The `pre` and `post` fields are not stored in the per-version file. They are injected by looking up the function name in `CommonCallingFuncNameFile` at parse time:

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:273-284]()

### `CallingFuncNameResource`

Owns the list of all `CallingFuncInfo` objects parsed from one per-version file, plus a reference to `CommonCallingFuncNameFile`.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:59-70]()

### `CommonCallingFuncNameFile`

Owns a `Map<String, Map<String, List<String>>>` keyed by function name, containing the `"pre"` and `"post"` lists that were stable across versions.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CommonCallingFuncNameFile.java:17-34]()

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:17-70](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CommonCallingFuncNameFile.java:14-34]()

---

## Construction and Loading

**Data flow diagram: resource loading**

```mermaid
flowchart TD
    CFNR["CallingFuncNameResource(os, arch, version)"]
    CCF["CommonCallingFuncNameFile(version)"]
    CommonFile["calling_func_name/common_calling_func.txt"]
    VersionFile["calling_func_name/{os}_{arch}_{version}.txt"]
    ParseLine["parse_line(line, holder)"]
    CFIList["List&lt;CallingFuncInfo&gt; calling_func_info_list"]
    MapResult["Map&lt;String, Map&lt;String, List&lt;String&gt;&gt;&gt; calling_func_name_map"]

    CFNR --> CCF
    CCF --> CommonFile
    CommonFile --> MapResult
    CFNR --> VersionFile
    VersionFile --> ParseLine
    ParseLine --> |"get_pre/post from CommonCallingFuncNameFile"| CCF
    ParseLine --> CFIList
```

`CallingFuncNameResource` is instantiated in `FuncNameGuesser.guess()` after OS, architecture, and Go version have been resolved by the BSim phase:

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:80-81]()

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:59-70](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CommonCallingFuncNameFile.java:82-99](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:65-83]()

---

## Lookup Strategies

**Overview diagram: three strategies and their confidence levels**

```mermaid
flowchart LR
    subgraph "CallingFuncNameResource"
        FL["guess_func_name_by_file_line()"]
        PL["get_func_name_by_placement()"]
        CL["collect_func_name_by_placement()"]
    end

    subgraph "GuessedFuncNames"
        HIGH["HIGH confidence"]
        LOW["LOW confidence"]
        MEDIUM["MEDIUM confidence"]
    end

    FL -- "file/line comment match" --> HIGH
    PL -- "address offset voting" --> LOW
    CL -- "gap-filling in sorted runs" --> MEDIUM
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:129-270]()

---

### Strategy 1: `guess_func_name_by_file_line`

Iterates all Ghidra functions and reads the `PRE_COMMENT` at each entry point (set earlier by the function modifier from pclntab data). Each comment is compared against the `file_line` field of every `CallingFuncInfo`.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:129-143]()

Match rule (in `get_func_info_by_file_line`): the comment must *contain* the stored `file_line` string. If exactly one `CallingFuncInfo` matches, the function is stored in `GuessedFuncNames` with confidence `HIGH`. If multiple entries match the same comment, `null` is returned and no guess is recorded (ambiguous).

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:80-92]()

**Sequencing:** this is the first lookup called after BSim in `FuncNameGuesser.guess()`.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:81]()

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:80-143]()

---

### Strategy 2: `get_func_name_by_placement`

For each unguessed function, votes among all already-guessed functions to find the most likely reference address.

**Algorithm:**

1. Build a bidirectional map: guessed address ↔ reference `CallingFuncInfo` address (matching by name).
2. For each unguessed function at address `addr`:
   - For every guessed function at `guessed_addr` (with reference address `info_addr`):
     - Compute `diff = addr - guessed_addr`.
     - Look up `get_func_info_by_addr(info_addr + diff)`.
     - If found, increment a frequency counter for that `CallingFuncInfo` address.
   - The `CallingFuncInfo` with the highest vote count wins. Assign its name with confidence `LOW`.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:145-201]()

**Placement diagram:**

```mermaid
flowchart LR
    KA["known: guessed_addr=0x402000\nname=_rt0_amd64\nref_addr=0x402000"]
    Unknown["unknown: addr=0x403000"]
    Diff["diff = 0x403000 - 0x402000 = 0x1000"]
    Lookup["get_func_info_by_addr(0x402000 + 0x1000)\n= 0x403000 -> runtime.rt0_go"]
    Result["put(0x403000, runtime.rt0_go, LOW)"]

    KA --> Diff
    Unknown --> Diff
    Diff --> Lookup
    Lookup --> Result
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:145-201](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:223-224]()

---

### Strategy 3: `collect_func_name_by_placement`

Fills isolated gaps in a run of already-mapped functions. Called iteratively five times by `FuncNameGuesser`.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:226-228]()

**Algorithm:**

1. Build the same guessed ↔ reference address maps as Strategy 2, plus a boolean array `mapped_arr[i]` indicating which `CallingFuncInfo` entries have been matched.
2. Slide a window of 6 over `mapped_arr`. If exactly 1 interior element (index 1–4) is `false`:
   - Compute the reference offset between that entry and the preceding entry.
   - Apply that same offset to the guessed address of the preceding entry.
   - Assign the derived address the name of the missing entry with confidence `MEDIUM`.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:226-271]()

**Gap-fill example:**

```
mapped_arr index:   i-2   i-1   i    i+1   i+2   i+3
mapped:              T     T    [F]    T     T     T
                                ↑
                          one false in interior → fill it
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:226-271](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:226-228]()

---

## `CALLING_NUM_THRESHOLD` and Call Count Matching

`get_calling_func_info_list(GuessedName name, int call_count)` selects the best-matching `CallingFuncInfo` from all entries with the given name by comparing the size of the stored `calling` list against the observed call count in the binary.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:104-127]()

The tolerance is controlled by the constant `CALLING_NUM_THRESHOLD = 3`. An entry is rejected if:

```
Math.abs(calling.size() - call_count) > CALLING_NUM_THRESHOLD + (confidence == VERY_HIGH ? 1 : 0)
```

So:
- For most confidence levels: tolerance is **±3**.
- For `VERY_HIGH` confidence: tolerance is **±4**.

Among all accepted entries, the one whose calling list size is closest to `call_count` wins.

| Confidence | Max allowed size difference |
|---|---|
| `VERY_LOW` through `HIGH` | 3 |
| `VERY_HIGH` | 4 |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:61-127]()

---

## `is_reliable` — Neighbor Consistency Check

Validates a candidate guess by checking that the ±2 neighbors of the address in `GuessedFuncNames` match the expected neighbors in the `calling_func_info_list`.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:203-224]()

For a function guessed at `addr` matching `calling_func_info_list[i]`:

- Examine indices `i-2` through `i+2` (5 entries).
- For each neighbor `j`, compute `diff = calling_func_info_list[j].addr - calling_func_info_list[i].addr`.
- Look up `guessed_names_holder.get_name(addr + diff)`.
- If any neighbor is absent from the guessed map or has a different name, return `false`.

Returns `true` only if all reachable neighbors agree.

```mermaid
flowchart TD
    Start["is_reliable(addr, guessed_names_holder)"]
    FindI["Find i where calling_func_info_list[i].name == guessed_name(addr)"]
    LoopJ["For j in [i-2, i+1, i+2]"]
    CalcDiff["diff = info[j].addr - info[i].addr"]
    Lookup["name = guessed_names_holder.get_name(addr + diff)"]
    CheckNull["name == null?"]
    CheckMatch["name == info[j].name?"]
    RetFalse["return false"]
    RetTrue["return true"]

    Start --> FindI --> LoopJ --> CalcDiff --> Lookup --> CheckNull
    CheckNull -- "yes" --> RetFalse
    CheckNull -- "no" --> CheckMatch
    CheckMatch -- "no" --> RetFalse
    CheckMatch -- "yes" --> LoopJ
    LoopJ -- "all checked" --> RetTrue
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:203-224]()

---

## Integration with `FuncNameGuesser`

The calling-pattern analysis also extends to propagating guesses through call graphs. `FuncNameGuesser.analyze_calling_func` uses `get_calling_func_info_list(GuessedName, int)` to find the expected callees for a known function, then recursively assigns names to the actual callees found in the binary. The `pre` and `post` lists from `CommonCallingFuncNameFile` supply additional constraints for the first and last callees.

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:109-179]()

**Full call sequence from `FuncNameGuesser.guess_calling_func`:**

```mermaid
sequenceDiagram
    participant FNG as "FuncNameGuesser"
    participant CFNR as "CallingFuncNameResource"
    participant GFN as "GuessedFuncNames"

    FNG->>FNG: "analyze_calling_func() for all known guesses"
    FNG->>CFNR: "get_calling_func_info_list(name, call_count)"
    CFNR-->>FNG: "CallingFuncInfo (pre, post, calling)"
    FNG->>GFN: "put(callee_addr, callee_name, confidence)"

    FNG->>CFNR: "get_func_name_by_placement(itr, guessed_names_holder)"
    CFNR->>GFN: "put(addr, name, LOW)"

    loop "5 iterations"
        FNG->>CFNR: "collect_func_name_by_placement(guessed_names_holder)"
        CFNR->>GFN: "put(addr, name, MEDIUM)"
    end
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:109-231](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:94-127]()

---

# Page: Guessed Name Storage and Confidence

# Guessed Name Storage and Confidence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedName.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedName.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/GuessedFuncNamesTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/GuessedFuncNamesTest.java)
- [GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt](GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt)

</details>



This page documents the three types that form the shared accumulator used by the function name guessing subsystem: `GuessedConfidence`, `GuessedName`, and `GuessedFuncNames`. These types record every candidate name produced during guessing, track how certain each name is, and enforce a priority rule that prevents high-confidence names from being overwritten by low-confidence ones.

For the broader guessing workflow that writes into and reads from this accumulator, see [Function Name Guessing](#4). For the BSim and call-pattern phases that produce the names stored here, see [BSim-Based Guessing](#4.2) and [Call Pattern Resources](#4.3).

---

## Overview of the Three Types

| Type | File | Role |
|---|---|---|
| `GuessedConfidence` | `guess/GuessedConfidence.java` | Five-level priority enum |
| `GuessedName` | `guess/GuessedName.java` | Immutable value object: address + name + confidence |
| `GuessedFuncNames` | `guess/GuessedFuncNames.java` | Address-keyed map of `GuessedName` entries |

The following diagram shows how these three types relate to each other and to the components that read and write them.

**Diagram: Type Relationships in the Guessing Accumulator**

```mermaid
classDiagram
    class GuessedConfidence {
        <<enumeration>>
        VERY_LOW
        LOW
        MEDIUM
        HIGH
        VERY_HIGH
        +prev() GuessedConfidence
        +priority() int
    }

    class GuessedName {
        -addr Address
        -name String
        -confidence GuessedConfidence
        +get_addr() Address
        +get_name() String
        +get_confidence() GuessedConfidence
        +equals(Object) bool
        +toString() String
    }

    class GuessedFuncNames {
        -funcs Map~Address, GuessedName~
        +put(addr, name, confidence) void
        +get_name(addr) String
        +get_confidence(addr) GuessedConfidence
        +addrs() Set~Address~
        +guessed_names() Collection~GuessedName~
        +size() int
        +remove(addr) void
    }

    GuessedName --> GuessedConfidence : "holds"
    GuessedFuncNames --> GuessedName : "stores by address"
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java:1-43](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedName.java:1-48](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java:1-57]()

---

## GuessedConfidence

`GuessedConfidence` is a Java enum declared in [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java:3-8]() with five levels in ascending order:

```
VERY_LOW  →  LOW  →  MEDIUM  →  HIGH  →  VERY_HIGH
```

It provides two methods:

### `priority()`

Returns an integer from 0 to 4 corresponding to the enum constant's position. This is used for numeric comparison in several callers, including `apply_calling_func_analyzed` in `FuncNameGuesser`.

| Constant | `priority()` return value |
|---|---|
| `VERY_LOW` | 0 |
| `LOW` | 1 |
| `MEDIUM` | 2 |
| `HIGH` | 3 |
| `VERY_HIGH` | 4 |

### `prev()`

Returns the confidence level one step lower. `VERY_LOW` is clamped and returns itself. This is used in `FuncNameGuesser.analyze_calling_func` to downgrade a `VERY_HIGH` source name before propagating it to called functions, preventing unlimited high-confidence propagation.

| Input | `prev()` output |
|---|---|
| `VERY_LOW` | `VERY_LOW` |
| `LOW` | `VERY_LOW` |
| `MEDIUM` | `LOW` |
| `HIGH` | `MEDIUM` |
| `VERY_HIGH` | `HIGH` |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java:1-43]()

---

## GuessedName

`GuessedName` is a plain value object defined in [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedName.java:1-48](). Each instance holds:

- `addr` — a Ghidra `Address` identifying the function entry point
- `name` — the candidate Go function name string (e.g., `runtime.schedinit`)
- `confidence` — a `GuessedConfidence` level

The `equals()` method checks all three fields. Two `GuessedName` objects are only equal if their address, name, and confidence all match. This is relied on in `FuncNameGuesser.analyze_calling_func` for deduplication in the `func_name_map`.

`toString()` renders as `{addr=<addr>, name=<name>, confidence=<confidence>}`, used in log messages.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedName.java:1-48](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:136-147]()

---

## GuessedFuncNames

`GuessedFuncNames` is the central accumulator used throughout the guessing pipeline. It wraps a `HashMap<Address, GuessedName>` and enforces the confidence-based overwrite rule through its `put()` method.

### The Overwrite Rule

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java:46-52]() implements the rule:

```
If an entry for this address already exists AND its confidence ordinal
is strictly greater than the new confidence ordinal → reject the update.
Otherwise → overwrite.
```

In other words: **equal or higher confidence always wins**. A new write at the same confidence level will overwrite the previous name.

| Existing confidence | New confidence | Result |
|---|---|---|
| `LOW` | `VERY_LOW` | Rejected — existing kept |
| `LOW` | `LOW` | Accepted — new name stored |
| `LOW` | `MEDIUM` | Accepted — new name stored |
| `VERY_HIGH` | `LOW` | Rejected — existing kept |
| none | any | Accepted — new entry created |

The test suite in [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/GuessedFuncNamesTest.java:87-135]() directly validates this behavior.

### Available Methods

| Method | Returns | Description |
|---|---|---|
| `put(addr, name, confidence)` | `void` | Insert or conditionally overwrite |
| `get_name(addr)` | `String` or `null` | Retrieve stored name for address |
| `get_confidence(addr)` | `GuessedConfidence` or `null` | Retrieve stored confidence for address |
| `addrs()` | `Set<Address>` | All addresses currently stored |
| `guessed_names()` | `Collection<GuessedName>` | All stored `GuessedName` entries |
| `size()` | `int` | Number of entries |
| `remove(addr)` | `void` | Delete an entry |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java:1-57](), [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/GuessedFuncNamesTest.java:1-198]()

---

## Confidence Levels Assigned by Each Phase

Different phases of the guessing pipeline assign different confidence levels when they call `GuessedFuncNames.put()`.

**Diagram: Confidence Levels Written by Each Phase**

```mermaid
flowchart TD
    subgraph "FuncNameGuesser [guess()]"
        EP["entry point\n_rt0_arch_os"]
        RM["runtime.main\n(from rt0_go pointer)"]
        MM["main.main\n(after unlockOSThread)"]
    end

    subgraph "GolangBsim [guess()]"
        BSim["BSim similarity matches"]
    end

    subgraph "CallingFuncNameResource"
        FL["guess_func_name_by_file_line()\nfile+line comment match"]
        PL["get_func_name_by_placement()\naddress offset pattern"]
        CP["collect_func_name_by_placement()\ngap-fill iteration"]
    end

    subgraph "FuncNameGuesser [analyze_calling_func()]"
        CF["call-graph propagation\n(inherits from source,\nVERY_HIGH downgraded via prev())"]
    end

    BSim -->|"GuessedConfidence.LOW"| GFN["GuessedFuncNames"]
    FL -->|"GuessedConfidence.HIGH"| GFN
    PL -->|"GuessedConfidence.LOW"| GFN
    CP -->|"GuessedConfidence.MEDIUM"| GFN
    EP -->|"GuessedConfidence.VERY_HIGH"| GFN
    RM -->|"inherits from rt0_go confidence"| GFN
    MM -->|"inherits from runtime.main confidence"| GFN
    CF -->|"source confidence or prev(source)"| GFN
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:65-83](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:129-143](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:145-200](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:226-270](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:109-178]()

---

## Consuming GuessedFuncNames: The Rename Step

After all guessing phases complete, `FuncNameGuesser.rename_func_for_guess()` reads from `GuessedFuncNames` and applies names to Ghidra functions. The method filters entries by the user-configured confidence threshold from `AnalyzerOption.get_guess_confidence_func()`:

[GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:382-403]()

Only entries whose `confidence.ordinal()` is **greater than or equal to** the threshold ordinal are applied. Names are suffixed with `_GAEguess` to mark them as guessed. If no Ghidra function exists at the address, one is created. If a function already has a non-default name (i.e., does not contain `FUN_` or `entry`), it is skipped.

**Diagram: rename_func_for_guess() Decision Flow**

```mermaid
flowchart TD
    A["iterate GuessedFuncNames.guessed_names()"] --> B{"confidence.ordinal() >=\nanalyzer_option.get_guess_confidence_func().ordinal()"}
    B -- "no" --> SKIP["skip entry"]
    B -- "yes" --> C{"get_function(addr) == null?"}
    C -- "yes" --> D["create_function(name + _GAEguess, addr)"]
    C -- "no" --> E{"name contains FUN_ or entry?"}
    E -- "no" --> SKIP2["skip — already named"]
    E -- "yes" --> F["func.setName(name + _GAEguess, USER_DEFINED)"]
    F --> G["service.add_function(GolangFunctionRecord)"]
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:382-403]()

---

## Data Flow Summary

The following diagram traces the full lifecycle of a guessed name from production to application.

**Diagram: Full Lifecycle of a GuessedName Entry**

```mermaid
sequenceDiagram
    participant Guesser as "FuncNameGuesser"
    participant Store as "GuessedFuncNames"
    participant GN as "GuessedName"
    participant GC as "GuessedConfidence"

    Guesser->>Store: "put(addr, name, VERY_HIGH) [entry point]"
    Store->>Store: "no existing entry → create GuessedName"
    Store->>GN: "new GuessedName(addr, name, VERY_HIGH)"

    Guesser->>Store: "put(addr, name2, LOW) [BSim]"
    Store->>GC: "old_confidence.ordinal() > LOW.ordinal()?"
    GC-->>Store: "yes (4 > 1) → reject"

    Guesser->>Store: "put(addr2, name3, HIGH) [file/line]"
    Store->>Store: "no existing entry → create GuessedName"

    Guesser->>Store: "guessed_names() [rename step]"
    Store-->>Guesser: "Collection of GuessedName"
    Guesser->>Guesser: "filter by confidence threshold"
    Guesser->>Guesser: "apply name + _GAEguess to Ghidra function"
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java:46-52](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:65-83](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:382-403]()

---

# Page: Resource Generation Tools

# Resource Generation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/AddGolangProgramToH2BSimDatabaseScript.java](scripts/AddGolangProgramToH2BSimDatabaseScript.java)
- [scripts/build/build.sh](scripts/build/build.sh)
- [scripts/build/install.sh](scripts/build/install.sh)
- [scripts/build/sample.go](scripts/build/sample.go)
- [scripts/build/versions.txt](scripts/build/versions.txt)
- [scripts/dump_calling_func.py](scripts/dump_calling_func.py)
- [scripts/extract.sh](scripts/extract.sh)
- [scripts/golang.mv.db](scripts/golang.mv.db)
- [scripts/make_common_calling_func.py](scripts/make_common_calling_func.py)

</details>



This page explains the purpose and overall structure of the **offline toolchain** used to produce the three bundled resource files that the Ghidra extension consumes at analysis time. The toolchain is never run inside Ghidra during normal analysis — it is a separate set of scripts that must be run once (or repeated when new Go versions are released) to regenerate the resources.

For detailed documentation on each stage of the pipeline, see:
- [BSim Database and Call Data Extraction](#5.1) — covers `extract.sh`, `dump_calling_func.py`, `AddGolangProgramToH2BSimDatabaseScript.java`, and `make_common_calling_func.py`
- [Multi-Version Go Build Scripts](#5.2) — covers `build.sh`, `install.sh`, `versions.txt`, and `sample.go`

For documentation of how the Ghidra extension *consumes* these resources at analysis time, see [Function Name Guessing](#4).

---

## Produced Resources

The toolchain generates exactly three resource artifacts, which are copied into `GolangAnalyzerExtension/src/main/resources/` and bundled with the extension JAR.

| Resource File | Location in Repo | Consumer |
|---|---|---|
| `golang.mv.db` | `src/main/resources/golang.mv.db` | `GolangBsim` — BSim similarity queries |
| `calling_func_name/<os>_<arch>_<version>.txt` | `src/main/resources/calling_func_name/` | `CallingFuncNameResource` — call pattern lookup |
| `calling_func_name/common_calling_func.txt` | `src/main/resources/calling_func_name/` | `CommonCallingFuncNameFile` — cross-version patterns |

These are read-only, pre-built databases. They are never written to during Ghidra analysis.

Sources: [scripts/extract.sh:40-43]()

---

## High-Level Toolchain Structure

The toolchain is split into two independent stages that feed into each other: **binary compilation** (build scripts) and **feature extraction** (extraction scripts).

**Toolchain Component Relationships**

```mermaid
flowchart TD
    subgraph "scripts/build/"
        versions["versions.txt\n(Go version list)"]
        sample["sample.go\n(minimal program source)"]
        install["install.sh\n(provisions toolchains)"]
        build["build.sh / MakeGoEach()\n(compiles per-version binaries)"]
    end

    subgraph "scripts/"
        extract["extract.sh\n(pipeline orchestrator)"]
        dump["dump_calling_func.py\n(Jython postScript)"]
        addbsim["AddGolangProgramToH2BSimDatabaseScript.java\n(Jython postScript)"]
        makecommon["make_common_calling_func.py\n(Python3 consolidator)"]
        seeddb["golang.mv.db\n(seed H2 database)"]
    end

    subgraph "dump/ (intermediate output)"
        cfn_txt["calling_func_name/\nos_arch_version.txt files"]
        dump_db["golang.mv.db\n(populated H2 database)"]
        common_txt["calling_func_name/\ncommon_calling_func.txt"]
    end

    subgraph "GolangAnalyzerExtension/src/main/resources/"
        final_db["golang.mv.db"]
        final_cfn["calling_func_name/*.txt"]
        final_common["calling_func_name/common_calling_func.txt"]
    end

    versions --> install
    versions --> build
    sample --> build
    install --> build
    build -->|"binaries for each version"| extract
    seeddb -->|"cp to dump/"| extract
    extract -->|"analyzeHeadless + postScript"| dump
    extract -->|"analyzeHeadless + postScript"| addbsim
    dump -->|"writes per-binary .txt"| cfn_txt
    addbsim -->|"populates"| dump_db
    cfn_txt --> makecommon
    makecommon -->|"writes"| common_txt
    extract -->|"cp -a dump/. resources/"| final_db
    extract -->|"cp -a dump/. resources/"| final_cfn
    extract -->|"cp -a dump/. resources/"| final_common
```

Sources: [scripts/extract.sh:1-43](), [scripts/build/build.sh:1-17](), [scripts/build/install.sh:1-7]()

---

## Input: Compiled Go Binaries

The extraction pipeline requires a directory of pre-compiled Go binaries as input. These binaries are produced by the build scripts in `scripts/build/`.

**Binary Naming Convention**

The filenames of compiled binaries follow a strict convention that encodes OS, architecture, and Go version. Both `build.sh` and `dump_calling_func.py` depend on this naming scheme.

Example filename: `sample_windows_amd64_windows_amd64_go1.21.0`

- Built by `MakeGoEach` in [scripts/build/build.sh:1-14]()
- Parsed by `dump_calling_func.py` at [scripts/dump_calling_func.py:52]() — the script strips the first `_`-delimited component to derive the output filename

The `sample.go` source at [scripts/build/sample.go:1-10]() is a minimal program that imports `fmt` and calls `fmt.Println` three times. The three distinct string arguments ensure the standard library is linked in a consistent, recognizable call pattern.

`versions.txt` at [scripts/build/versions.txt:1-97]() lists every Go version for which a binary is compiled. At time of writing it spans from `go1.13.15` through `go1.25rc3` — over 90 versions.

Sources: [scripts/build/build.sh:1-17](), [scripts/build/sample.go:1-10](), [scripts/build/versions.txt:1-10]()

---

## Extraction Pipeline: `extract.sh`

`extract.sh` is the central orchestrator. It loops over every compiled binary in a target directory and runs two sequential Ghidra headless analysis passes on each one.

**`extract.sh` Execution Flow**

```mermaid
flowchart TD
    A["extract.sh start"] --> B["mkdir dump/calling_func_name\ncp golang.mv.db dump/"]
    B --> C["Validate env:\nPROJECT_LOCATION, PROJECT_NAME,\nTARGETS_DIR, GHIDRA_INSTALL_DIR"]
    C --> D["for each binary in TARGETS_DIR"]
    D --> E["analyzeHeadless -import target\n-postScript dump_calling_func.py"]
    E --> F["analyzeHeadless -noanalysis -process target\n-postScript AddGolangProgramToH2BSimDatabaseScript.java"]
    F --> D
    D --> G["python3 make_common_calling_func.py"]
    G --> H["cp -a dump/. GolangAnalyzerExtension/src/main/resources/"]
```

Key implementation details:

- Pass 1 (`-import`): Ghidra imports and *analyzes* the binary. `dump_calling_func.py` runs as a post-analysis script and writes a `.txt` file to `dump/calling_func_name/`.
- Pass 2 (`-noanalysis -process`): Ghidra reopens the same project entry (already analyzed) but skips re-analysis. `AddGolangProgramToH2BSimDatabaseScript.java` runs to populate `dump/golang.mv.db` with BSim signatures.
- After the loop, `make_common_calling_func.py` consolidates all per-binary `.txt` files into `common_calling_func.txt`.
- The final `cp` copies everything in `dump/` to the extension's resource directory.

Sources: [scripts/extract.sh:1-43]()

---

## Script Roles and Data Formats

### `dump_calling_func.py`

A Jython script run inside Ghidra headless (`#@runtime Jython`). For every function in the analyzed binary (excluding `main.main`), it records:
- Entry point address (hex)
- Function name
- Pre-comment (file/line comment added by the extension's analysis)
- Ordered list of called function names (from CALL and tail-JUMP references)

Output line format (pipe-delimited):

```
<entry_addr>|<func_name>|<file_line_comment>[|<callee_name>...]
```

Written to `dump/calling_func_name/<os>_<arch>_<version>.txt`.

Sources: [scripts/dump_calling_func.py:18-53]()

---

### `AddGolangProgramToH2BSimDatabaseScript.java`

A Ghidra Java script that adds BSim function signatures for the current program into the H2 database at `dump/golang.mv.db`.

The script:
1. Removes `main.main` from the listing before signature generation, so the trivial entry point does not pollute the database.
2. Opens a `FunctionDatabase` connection to the H2 file via `BSimClientFactory.buildClient`.
3. Instantiates `GenSignatures` using the database's `LSHVectorFactory` and metadata (`trackcallgraph`, `execats`, `functionTags`, `dateColumnName`).
4. Calls `gensig.openProgram(...)` and `gensig.scanFunctions(...)` to compute signatures for all functions.
5. Creates an `InsertRequest` and executes it against the database.

The `golang.mv.db` seed file (at `scripts/golang.mv.db`) is the initial empty H2 database schema. `extract.sh` copies it to `dump/golang.mv.db` before the loop begins, and each script invocation appends to it.

Sources: [scripts/AddGolangProgramToH2BSimDatabaseScript.java:1-115](), [scripts/extract.sh:5]()

---

### `make_common_calling_func.py`

A Python 3 script that post-processes all per-binary `.txt` files in `dump/calling_func_name/` into a single `common_calling_func.txt` file. It runs after the Ghidra loop completes.

The algorithm has two phases:

**Phase 1 — Build per-function, per-version common calling chains**

For every function name seen across all files, the script computes:
- `pre_calling`: the longest common *prefix* of the callee lists across all binaries that share the same Go version
- `post_calling`: the longest common *suffix* of those same callee lists

These represent the most stable call patterns: functions that are always called first / last, regardless of OS or architecture variation within a version.

Only entries derived from `windows_amd64_*` files are written to the output (controlled by `AMD64_MARKER` at [scripts/make_common_calling_func.py:8]()).

**Phase 2 — Consolidate identical patterns across versions**

Lines with identical callee chains but different Go version prefixes are collapsed into a single line with a comma-separated version list:

```
go1.20,go1.21,go1.22|<func_name>|pre|<pre_callees...>|post|<post_callees...>
```

Sources: [scripts/make_common_calling_func.py:1-145]()

---

## Data Flow: From Binary to Bundled Resource

**Data Flow Across Scripts and Resource Files**

```mermaid
flowchart LR
    subgraph "Binary Compilation"
        sample_go["sample.go"]
        build_sh["build.sh\nMakeGoEach()"]
        binaries["sample_windows_amd64/\nsample_windows_amd64_go1.X"]
    end

    subgraph "Ghidra Headless Pass 1"
        ghidra1["analyzeHeadless -import"]
        dump_py["dump_calling_func.py\nlist_called()\nmain()"]
        cfn_files["dump/calling_func_name/\nwindows_amd64_go1.X.txt"]
    end

    subgraph "Ghidra Headless Pass 2"
        ghidra2["analyzeHeadless -noanalysis"]
        bsim_java["AddGolangProgramToH2BSimDatabaseScript\nGenSignatures\nInsertRequest"]
        mvdb["dump/golang.mv.db"]
    end

    subgraph "Post-processing"
        make_common["make_common_calling_func.py\ncollect_all_data()\nbuild_common_calling_map()\nconsolidate_versions()"]
        common_txt["dump/calling_func_name/\ncommon_calling_func.txt"]
    end

    subgraph "Bundled Resources"
        res_db["resources/golang.mv.db"]
        res_cfn["resources/calling_func_name/\n*.txt"]
        res_common["resources/calling_func_name/\ncommon_calling_func.txt"]
    end

    sample_go --> build_sh --> binaries
    binaries --> ghidra1 --> dump_py --> cfn_files
    binaries --> ghidra2 --> bsim_java --> mvdb
    cfn_files --> make_common --> common_txt
    mvdb --> res_db
    cfn_files --> res_cfn
    common_txt --> res_common
```

Sources: [scripts/extract.sh:1-43](), [scripts/dump_calling_func.py:35-58](), [scripts/AddGolangProgramToH2BSimDatabaseScript.java:29-114](), [scripts/make_common_calling_func.py:136-145]()

---

## Prerequisites for Running the Pipeline

| Requirement | Where Used | Notes |
|---|---|---|
| `GHIDRA_INSTALL_DIR` env var | [scripts/extract.sh:20-23]() | Must point to a Ghidra installation with BSim support |
| Ghidra project directory | `PROJECT_LOCATION`, `PROJECT_NAME` arguments | Created/reused by headless analyzer |
| Target binaries directory | `TARGETS_DIR` argument | Output of `build.sh` |
| Go toolchains on PATH | [scripts/build/install.sh:1-7]() | Installed via `golang.org/dl/<version>@latest` |
| `golanganalyzerextension` Jython module | [scripts/dump_calling_func.py:9]() | Extension must be installed in the Ghidra project |
| `dump/golang.mv.db` seed | [scripts/extract.sh:5]() | Copied from `scripts/golang.mv.db` before the loop |

The GolangAnalyzerExtension itself must be installed in Ghidra before running `extract.sh`, because `dump_calling_func.py` imports the `golanganalyzerextension` Jython module, which populates the file/line pre-comments that the script reads back out.

Sources: [scripts/extract.sh:11-28](), [scripts/dump_calling_func.py:9](), [scripts/build/install.sh:1-7]()

---

# Page: BSim Database and Call Data Extraction

# BSim Database and Call Data Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/AddGolangProgramToH2BSimDatabaseScript.java](scripts/AddGolangProgramToH2BSimDatabaseScript.java)
- [scripts/dump_calling_func.py](scripts/dump_calling_func.py)
- [scripts/extract.sh](scripts/extract.sh)
- [scripts/golang.mv.db](scripts/golang.mv.db)
- [scripts/make_common_calling_func.py](scripts/make_common_calling_func.py)

</details>



## Purpose and Scope

This page documents the offline pipeline in the `scripts/` directory that produces the bundled resources consumed by the Ghidra extension at analysis time. It covers:

- `extract.sh` — the pipeline orchestrator
- `dump_calling_func.py` — extracts per-function call data from Ghidra-analyzed binaries
- `AddGolangProgramToH2BSimDatabaseScript.java` — inserts function signatures into `golang.mv.db`
- `make_common_calling_func.py` — consolidates per-binary call data into `common_calling_func.txt`

For how these resources are **queried** at analysis time, see [BSim-Based Guessing](#4.2) and [Call Pattern Resources](#4.3). For how the Go binaries that feed this pipeline are compiled, see [Multi-Version Go Build Scripts](#5.2).

---

## Pipeline Overview

`extract.sh` is the top-level driver. It requires three positional arguments and the `GHIDRA_INSTALL_DIR` environment variable.

| Argument | Variable | Description |
|---|---|---|
| 1st | `PROJECT_LOCATION` | Ghidra project directory path |
| 2nd | `PROJECT_NAME` | Ghidra project name |
| 3rd | `TARGETS_DIR` | Directory of compiled Go binaries to process |

For every binary found at depth 1 in `TARGETS_DIR`, the script runs two sequential `analyzeHeadless` invocations, then runs `make_common_calling_func.py`, and copies all results into the extension's resource directory.

**Diagram: extract.sh Full Pipeline**

```mermaid
flowchart TD
    ENV["GHIDRA_INSTALL_DIR\nPROJECT_LOCATION / PROJECT_NAME / TARGETS_DIR"]
    ENV --> INIT["mkdir -p dump/calling_func_name\ncp golang.mv.db dump/"]
    INIT --> LOOP["for each binary in TARGETS_DIR"]
    LOOP --> PASS1["analyzeHeadless -import <binary>\n-postScript dump_calling_func.py"]
    PASS1 --> CFN["dump/calling_func_name/<os_arch_ver>.txt"]
    LOOP --> PASS2["analyzeHeadless -noanalysis -process <name>\n-postScript AddGolangProgramToH2BSimDatabaseScript.java"]
    PASS2 --> DB["dump/golang.mv.db"]
    CFN --> MCP["python3 make_common_calling_func.py"]
    MCP --> CCFN["dump/calling_func_name/common_calling_func.txt"]
    DB --> COPY["cp -a dump/.\nGolangAnalyzerExtension/src/main/resources/"]
    CFN --> COPY
    CCFN --> COPY
```

Sources: [scripts/extract.sh:1-43]()

Note: The second pass uses `-noanalysis`, meaning the already-imported and analyzed program is reused directly without re-running Ghidra's auto-analysis.

---

## Call Data Extraction: `dump_calling_func.py`

`dump_calling_func.py` is a Jython script executed within the Ghidra headless analyzer during the first pass. It extracts a calling-context snapshot of every function in the analyzed binary.

### What It Captures

For each function (skipping `main.main`):

1. **Entry point address** — hex string from `getEntryPoint().toString()`
2. **Function name** — as renamed by the prior GolangAnalyzerExtension analysis pass
3. **PRE_COMMENT** — retrieved via `CodeUnit.PRE_COMMENT`; this contains the file+line source mapping previously placed by `FunctionModifier`
4. **Callees** — collected by `list_called()`, which scans all instructions in the function body and records:
   - Any reference where `ref.referenceType.isCall()` is true
   - Any jump where `ref.referenceType.isJump()` is true **and** the target is the entry point of another function (tail call detection)

### Output File Location and Naming

Output is written to:

```
dump/calling_func_name/<derived_name>.txt
```

The filename is derived from the program name by dropping the first `_`-separated component: [scripts/dump_calling_func.py:52-53]()

So a binary named `binary_linux_amd64_go1.21` produces the file `linux_amd64_go1.21.txt`.

### Line Format

```
<entry_addr_hex>|<func_name>|<pre_comment>|<callee_name_1>|<callee_name_2>|...
```

The callee address prefix is stripped, leaving only the function name: [scripts/dump_calling_func.py:48-49]()

**Diagram: dump_calling_func.py Data Extraction**

```mermaid
flowchart LR
    subgraph "Ghidra API"
        GF["getListing().getFunctions(True)"]
        GC["getListing().getComment(CodeUnit.PRE_COMMENT, entryPoint)"]
        GR["inst.getReferencesFrom()"]
    end
    subgraph "list_called(addr, size, n)"
        CALL["ref.referenceType.isCall()"]
        JUMP["ref.referenceType.isJump()\nAND func.getEntryPoint() == ref.toAddress"]
    end
    subgraph "Output"
        TXT["dump/calling_func_name/linux_amd64_go1.21.txt\nentryAddr|funcName|preComment|callee1|callee2|..."]
    end
    GF --> GC
    GF --> list_called
    GR --> CALL
    GR --> JUMP
    CALL --> TXT
    JUMP --> TXT
    GC --> TXT
```

Sources: [scripts/dump_calling_func.py:1-58]()

---

## BSim Database Population: `AddGolangProgramToH2BSimDatabaseScript.java`

This Java script runs in the second headless pass. It uses Ghidra's BSim API to compute LSH function-similarity signatures and insert them into `dump/golang.mv.db`.

### Execution Steps

1. **Remove `main.main`**: Strips the program-specific entry point from the function listing before signature generation, to avoid contaminating the database: [scripts/AddGolangProgramToH2BSimDatabaseScript.java:30-33]()

2. **Open the H2 database**: Constructs a `BSimServerInfo` from the path `dump/golang.mv.db`, then calls `BSimClientFactory.buildClient(serverInfo, false)` to get a `FunctionDatabase` handle: [scripts/AddGolangProgramToH2BSimDatabaseScript.java:40-49]()

3. **Configure `GenSignatures`**: Instantiates `GenSignatures` with `dbInfo.trackcallgraph`, then calls `setVectorFactory()`, `addExecutableCategories()`, `addFunctionTags()`, and `addDateColumnName()` using values from `DatabaseInformation`: [scripts/AddGolangProgramToH2BSimDatabaseScript.java:54-61]()

4. **Open the program**: Calls `gensig.openProgram(currentProgram, null, null, null, repo, path)`, resolving the repository URL and path from `DomainFile.getSharedProjectURL()` or `getLocalProjectURL()`: [scripts/AddGolangProgramToH2BSimDatabaseScript.java:63-79]()

5. **Scan all functions**: Calls `gensig.scanFunctions(iter, count, monitor)` over the full `FunctionManager` iterator: [scripts/AddGolangProgramToH2BSimDatabaseScript.java:80-82]()

6. **Sort call graphs**: Iterates the `DescriptionManager` and calls `fd.sortCallgraph()` on each function descriptor: [scripts/AddGolangProgramToH2BSimDatabaseScript.java:85]()

7. **Insert records**: Constructs an `InsertRequest`, assigns `insertreq.manage = manager`, and executes it against the open database: [scripts/AddGolangProgramToH2BSimDatabaseScript.java:87-95]()

8. **Error handling**: `ErrorCategory.Format` and `ErrorCategory.Nonfatal` BSim errors are silently ignored; all other failures throw `IOException`: [scripts/AddGolangProgramToH2BSimDatabaseScript.java:90-95]()

9. **Connection cleanup**: Disposes of the `BSimH2FileDataSource` connection if the script opened it: [scripts/AddGolangProgramToH2BSimDatabaseScript.java:105-112]()

**Diagram: AddGolangProgramToH2BSimDatabaseScript Execution Flow**

```mermaid
flowchart TD
    A["GhidraScript.run()"] --> B["Remove main.main\ngetGlobalFunctions + removeFunction"]
    B --> C["BSimServerInfo(dump/golang.mv.db)"]
    C --> D["BSimClientFactory.buildClient(serverInfo, false)\n-> FunctionDatabase h2Database"]
    D --> E["h2Database.initialize()\nh2Database.getInfo() -> DatabaseInformation"]
    E --> F["new GenSignatures(dbInfo.trackcallgraph)\n.setVectorFactory(LSHVectorFactory)\n.addExecutableCategories(dbInfo.execats)\n.addFunctionTags(dbInfo.functionTags)"]
    F --> G["gensig.openProgram(currentProgram, ..., repo, path)"]
    G --> H["gensig.scanFunctions(FunctionManager.getFunctions, count, monitor)"]
    H --> I["DescriptionManager.listAllFunctions()\n.forEach fd.sortCallgraph()"]
    I --> J["new InsertRequest\ninsertreq.manage = DescriptionManager\ninsertreq.execute(h2Database)"]
    J --> K{"BSimError category?"}
    K -- "Format or Nonfatal" --> L["return"]
    K -- "Other" --> M["throw IOException"]
    K -- "Success" --> N["bds.dispose()"]
```

Sources: [scripts/AddGolangProgramToH2BSimDatabaseScript.java:1-115]()

### `golang.mv.db` H2 Schema (Key Tables)

The database uses the standard Ghidra BSim H2 schema. The tables written by the insertion process are:

| Table | Key Columns | Role |
|---|---|---|
| `exetable` | `md5`, `name_exec`, `architecture`, `name_compiler`, `ingest_date`, `repository`, `path` | One row per ingested binary |
| `desctable` | `name_func`, `id_exe`, `id_signature`, `flags`, `addr` | One row per function signature |
| `h2_vectable` | `count`, `vec_hash`, `vec` (CLOB) | Stores LSH feature vectors |
| `callgraphtable` | `src BIGINT`, `dest BIGINT` | Call edges between function descriptors |
| `archtable` | `val` | Architecture string intern table |
| `comptable` | `val` | Compiler string intern table |
| `idflookup` | `hash`, `lookup` | IDF weight lookup |

Sources: [scripts/golang.mv.db:18-66](), [scripts/AddGolangProgramToH2BSimDatabaseScript.java:40-96]()

---

## Common Calling Function Consolidation: `make_common_calling_func.py`

After all per-binary `.txt` files are generated, `make_common_calling_func.py` derives cross-version stable calling patterns by computing the longest common prefix and suffix of each function's callee lists across all binaries of the same Go version.

### Processing Steps

**Step 1 — Parse (`parse_calling_func_name_file` + `collect_all_data`)**

Reads every file in `dump/calling_func_name/` whose name contains `_go` (skipping `common_calling_func.txt` itself). Each line is parsed into a record:

| Field | Source |
|---|---|
| `address` | `parts[0]` |
| `name` | `parts[1]` |
| `file` | `parts[2]` (the PRE_COMMENT / source file+line) |
| `calling` | `parts[3:]` (callee name list) |
| `version` | `basename.split("_")[2][:-4]` (e.g. `go1.21`) |

Records are grouped into a `Dict[str, List[...]]` keyed by function name: [scripts/make_common_calling_func.py:11-65]()

**Step 2 — Compute Common Calling Sequences (`build_common_calling_map`)**

For each function name, iterates entries grouped by version. For each version, the running prefix and suffix are updated iteratively:

- `pre_calling` ← `longest_common_prefix(pre_calling, entry["calling"])`
- `post_calling` ← `longest_common_suffix(post_calling, entry["calling"])`

After all binaries for a version are processed, `pre_calling` holds the callee names that appear at the **start** of every instance of that function, and `post_calling` holds those at the **end**: [scripts/make_common_calling_func.py:68-99]()

**Step 3 — Write Output (`write_common_calling_file`)**

Only entries where at least one source file contains `windows_amd64_` (`AMD64_MARKER`) are written. Each line has the format:

```
<version>|<func_name>|pre|<pre_call_1>|...|post|<post_call_1>|...
```

[scripts/make_common_calling_func.py:102-114]()

**Step 4 — Version Consolidation (`consolidate_versions`)**

Re-reads the output file. Groups lines by everything *except* the version field. Combines matching versions into a comma-separated prefix:

```
go1.20,go1.21,go1.22|<func_name>|pre|...|post|...
```

Functions whose calling pattern is stable across multiple Go versions are merged into a single line: [scripts/make_common_calling_func.py:117-133]()

**Diagram: make_common_calling_func.py Processing Flow**

```mermaid
flowchart TD
    subgraph "Input"
        FILES["dump/calling_func_name/*_go*.txt"]
    end
    subgraph "parse_calling_func_name_file"
        P["split('|') -> address, name, file, calling list\nversion = basename.split('_')[2][:-4]"]
    end
    subgraph "collect_all_data"
        G["Dict: func_name -> List of records"]
    end
    subgraph "build_common_calling_map"
        PFX["longest_common_prefix(pre_calling, calling)"]
        SFX["longest_common_suffix(post_calling, calling)"]
        VM["Dict: func_name -> version -> pre_calling, post_calling, base_list"]
    end
    subgraph "write_common_calling_file"
        AMD["filter: any(AMD64_MARKER in base)"]
        WR["version|func_name|pre|...|post|...\nto common_calling_func.txt"]
    end
    subgraph "consolidate_versions"
        CV["group by calling chain (without version)\ncombine versions with comma"]
        OUT["go1.20,go1.21|func_name|pre|...|post|..."]
    end
    FILES --> P --> G --> PFX
    G --> SFX
    PFX --> VM
    SFX --> VM
    VM --> AMD --> WR --> CV --> OUT
```

Sources: [scripts/make_common_calling_func.py:1-145]()

---

## Output Artifacts and Runtime Consumers

All outputs are copied to `GolangAnalyzerExtension/src/main/resources/` by `extract.sh` at the end of the pipeline: [scripts/extract.sh:40-42]()

**Diagram: Artifact Provenance and Runtime Consumers**

```mermaid
flowchart LR
    subgraph "scripts/ (offline)"
        DCP["dump_calling_func.py\nlist_called() + CodeUnit.PRE_COMMENT"]
        ABSC["AddGolangProgramToH2BSimDatabaseScript.java\nGenSignatures + InsertRequest"]
        MCP["make_common_calling_func.py\nbuild_common_calling_map()\nconsolidate_versions()"]
    end
    subgraph "src/main/resources/"
        CFN["calling_func_name/linux_amd64_go1.21.txt\n(per-binary call data)"]
        CCFN["calling_func_name/common_calling_func.txt\n(cross-version patterns)"]
        MVDB["golang.mv.db\n(H2 BSim database)"]
    end
    subgraph "GolangAnalyzerExtension (runtime)"
        GB["GolangBsim\nSimilarFunctionQueryService"]
        CFNR["CallingFuncNameResource\nget_func_info_by_file_line\nget_func_name_by_placement"]
        CCFNF["CommonCallingFuncNameFile"]
    end
    DCP --> CFN
    ABSC --> MVDB
    CFN --> MCP
    MCP --> CCFN
    MVDB --> GB
    CFN --> CFNR
    CCFN --> CCFNF
```

| Artifact | Path in Resources | Primary Consumer |
|---|---|---|
| `golang.mv.db` | `golang.mv.db` | `GolangBsim` — extracted to temp, queried via `SimilarFunctionQueryService` |
| `<os_arch_ver>.txt` | `calling_func_name/` | `CallingFuncNameResource` — per-version call pattern matching |
| `common_calling_func.txt` | `calling_func_name/` | `CommonCallingFuncNameFile` — cross-version pattern lookup |

Sources: [scripts/extract.sh:34-42](), [scripts/dump_calling_func.py:52-53](), [scripts/AddGolangProgramToH2BSimDatabaseScript.java:40-41](), [scripts/make_common_calling_func.py:136-141]()

---

# Page: Multi-Version Go Build Scripts

# Multi-Version Go Build Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/AddGolangProgramToH2BSimDatabaseScript.java](scripts/AddGolangProgramToH2BSimDatabaseScript.java)
- [scripts/build/build.sh](scripts/build/build.sh)
- [scripts/build/install.sh](scripts/build/install.sh)
- [scripts/build/sample.go](scripts/build/sample.go)
- [scripts/build/versions.txt](scripts/build/versions.txt)
- [scripts/dump_calling_func.py](scripts/dump_calling_func.py)
- [scripts/extract.sh](scripts/extract.sh)
- [scripts/golang.mv.db](scripts/golang.mv.db)
- [scripts/make_common_calling_func.py](scripts/make_common_calling_func.py)

</details>



This page covers the offline toolchain scripts that provision Go compiler installations and compile a minimal test binary across every supported Go version. The output — a directory of platform-specific Go binaries — is the binary input to the extraction pipeline described in [BSim Database and Call Data Extraction](#5.1). For background on how those binaries are consumed to populate `golang.mv.db` and the `calling_func_name/` resource files, see [BSim Database and Call Data Extraction](#5.1).

---

## Purpose

The function name guessing subsystem requires reference data derived from known Go standard library binaries. To generate that data, a controlled corpus of binaries must first be compiled — one per Go version, OS, and architecture combination. The scripts in `scripts/build/` automate the provisioning and compilation steps.

---

## Files at a Glance

| File | Role |
|---|---|
| `scripts/build/versions.txt` | Canonical list of Go versions to build against |
| `scripts/build/install.sh` | Downloads each Go toolchain via `golang.org/dl` |
| `scripts/build/build.sh` | Compiles `sample.go` for every version/target triple |
| `scripts/build/sample.go` | Minimal Go source program used as the compilation target |

Sources: [scripts/build/versions.txt:1-98](), [scripts/build/install.sh:1-7](), [scripts/build/build.sh:1-18](), [scripts/build/sample.go:1-10]()

---

## `versions.txt` — The Version Manifest

[scripts/build/versions.txt:1-98]() is a plain text file with one Go version string per line. It spans Go 1.13.15 through Go 1.25rc3, covering stable releases, patch releases, and release candidates.

```
go1.13.15
go1.14.15
...
go1.24.11
go1.25.0
go1.25rc3
```

Both `install.sh` and `build.sh` use this file as their authoritative version list. Adding a new version requires only appending a line here.

**Version range summary:**

| Major series | Patch versions included |
|---|---|
| 1.13 – 1.17 | Final patch releases only |
| 1.18 – 1.19 | Final patch releases only |
| 1.20 – 1.22 | All patch releases + rc variants |
| 1.23 – 1.25 | All patch releases + rc variants |

Sources: [scripts/build/versions.txt:1-98]()

---

## `install.sh` — Toolchain Provisioner

[scripts/build/install.sh:1-7]() reads `versions.txt` and, for each version string, runs two commands:

1. `go install golang.org/dl/${line}@latest` — installs the version-specific downloader binary (e.g. `go1.21.0`) into `$GOPATH/bin`.
2. `${line} download` — invokes that downloader to fetch and cache the actual toolchain SDK.

After `install.sh` completes, each Go version listed in `versions.txt` is available as an executable on `$PATH`, callable by its version string (e.g. `go1.21.0 build ...`).

**Execution flow:**

```mermaid
flowchart TD
    V["versions.txt"]
    L1["go install golang.org/dl/go1.21.0@latest"]
    L2["go1.21.0 download"]
    SDK["Cached SDK\n(GOPATH/pkg/mod cache)"]
    BIN["go1.21.0 executable\n(GOPATH/bin)"]

    V -->|"each line"| L1
    L1 --> BIN
    BIN --> L2
    L2 --> SDK
```

Sources: [scripts/build/install.sh:1-7]()

---

## `sample.go` — Compilation Target

[scripts/build/sample.go:1-10]() is the Go source file compiled by `build.sh`. It is intentionally minimal:

- `package main`
- Imports only `fmt`
- `main()` calls `fmt.Println` three times with string literals

The simplicity is deliberate. The goal is not to exercise application logic, but to produce a binary that contains a representative slice of the Go standard library (scheduler, runtime, `fmt`, `os`, etc.), which provides the function bodies needed by the BSim and call-pattern extraction steps.

Sources: [scripts/build/sample.go:1-10]()

---

## `build.sh` — The Compiler Loop

[scripts/build/build.sh:1-18]() defines and immediately calls `MakeGoEach`, which compiles `sample.go` for every version in `versions.txt` against a given `GOOS`/`GOARCH` pair.

### `MakeGoEach` function

```
MakeGoEach <GOOS> <GOARCH>
```

| Local variable | Value |
|---|---|
| `source` | `sample` (hardcoded) |
| `goos` | first argument (e.g. `windows`) |
| `goarch` | second argument (e.g. `amd64`) |
| `dir` | `sample_${goos}_${goarch}` |
| `file_name` | `versions.txt` |

[scripts/build/build.sh:12-13]() shows the two compilation attempts per version:

1. **Primary**: `env GOOS="$goos" GOARCH="$goarch" "$line" build -ldflags="-s -w" -trimpath -o "${dir}/${dir}_${line}" "sample.go"`
2. **Fallback**: Same command without `-trimpath`, used when the primary attempt fails (some older toolchain versions do not support `-trimpath`).

The output binary naming convention is:

```
sample_windows_amd64/sample_windows_amd64_go1.21.0
```

This naming scheme is significant: downstream scripts (`dump_calling_func.py`) parse the binary filename to extract the OS, architecture, and version components.

### Compiler flags

| Flag | Effect |
|---|---|
| `-ldflags="-s -w"` | Strips symbol table and DWARF debug info, minimising binary size |
| `-trimpath` | Removes local filesystem paths from the binary, making paths reproducible |
| `-o <path>` | Explicit output path inside the `dir` subdirectory |

The script currently invokes `MakeGoEach windows amd64` at [scripts/build/build.sh:17](), producing Windows/amd64 binaries. Building for other platforms requires adding additional `MakeGoEach` calls with the desired `GOOS`/`GOARCH` values.

Sources: [scripts/build/build.sh:1-18]()

---

## Build Pipeline — Full Flow

The diagram below maps the shell scripts and their code-level constructs to the data they produce and consume.

```mermaid
flowchart TD
    subgraph "install.sh"
        INST_LOOP["while IFS= read -r line"]
        GO_INSTALL["go install golang.org/dl/line@latest"]
        TOOLCHAIN_DL["line download"]
    end

    subgraph "build.sh (MakeGoEach)"
        MAKE_GO_EACH["MakeGoEach(goos, goarch)"]
        BUILD_LOOP["while IFS= read -r line"]
        PRIMARY_BUILD["line build -ldflags=-s -w -trimpath -o dir/binary sample.go"]
        FALLBACK_BUILD["line build -ldflags=-s -w -o dir/binary sample.go"]
    end

    VER["versions.txt"]
    SRC["sample.go"]
    BINS["sample_windows_amd64/\nsample_windows_amd64_go1.21.0\n..."]
    EXTRACT["extract.sh\n(next stage)"]

    VER --> INST_LOOP
    INST_LOOP --> GO_INSTALL
    GO_INSTALL --> TOOLCHAIN_DL

    VER --> BUILD_LOOP
    SRC --> PRIMARY_BUILD
    BUILD_LOOP --> PRIMARY_BUILD
    PRIMARY_BUILD -->|"fails"| FALLBACK_BUILD
    PRIMARY_BUILD -->|"succeeds"| BINS
    FALLBACK_BUILD --> BINS
    BINS --> EXTRACT
```

Sources: [scripts/build/install.sh:1-7](), [scripts/build/build.sh:1-18](), [scripts/build/versions.txt:1-98](), [scripts/build/sample.go:1-10](), [scripts/extract.sh:30-36]()

---

## Output Structure

After `build.sh` completes, the working directory contains:

```
scripts/build/
├── versions.txt
├── sample.go
├── install.sh
├── build.sh
└── sample_windows_amd64/
    ├── sample_windows_amd64_go1.13.15
    ├── sample_windows_amd64_go1.14.15
    ├── ...
    └── sample_windows_amd64_go1.25rc3
```

The `sample_windows_amd64/` directory is passed as the `TARGETS_DIR` argument to `extract.sh`, which iterates it with `find -mindepth 1 -maxdepth 1` [scripts/extract.sh:30-36]().

---

## Relationship to the Extraction Pipeline

The diagram below shows where the build scripts sit in relation to the full resource generation toolchain.

```mermaid
flowchart LR
    subgraph "scripts/build/"
        VT["versions.txt"]
        ISH["install.sh"]
        BSH["build.sh\nMakeGoEach()"]
        SG["sample.go"]
    end

    subgraph "scripts/"
        EX["extract.sh"]
        DUMP["dump_calling_func.py\nlist_called()"]
        ADDBSIM["AddGolangProgramToH2BSimDatabaseScript.java\nInsertRequest"]
        MCCF["make_common_calling_func.py\nbuild_common_calling_map()"]
    end

    subgraph "Bundled Resources"
        MVDB["golang.mv.db"]
        CFN["calling_func_name/*.txt"]
        CCF["common_calling_func.txt"]
    end

    VT --> ISH
    VT --> BSH
    SG --> BSH
    BSH -->|"binary corpus"| EX
    EX --> DUMP
    EX --> ADDBSIM
    DUMP --> MCCF
    ADDBSIM --> MVDB
    MCCF --> CCF
    DUMP --> CFN
```

Sources: [scripts/build/build.sh:1-18](), [scripts/extract.sh:1-43]()

---

## Adding a New Go Version or Target Platform

| Task | Action required |
|---|---|
| Add a new Go version | Append the version string to `versions.txt` |
| Add a new OS/arch target | Add a `MakeGoEach <GOOS> <GOARCH>` call to the bottom of `build.sh` |
| Re-run install for new versions | Re-run `install.sh`; existing toolchains are not re-downloaded |
| Regenerate resource files | Re-run `extract.sh` pointed at the new binary directory |

The filename convention `sample_${goos}_${goarch}_${version}` is load-bearing: `dump_calling_func.py` [scripts/dump_calling_func.py:52]() derives the output filename from `currentProgram.getName()` by splitting on `_` and joining from index 1 onward, producing filenames like `windows_amd64_go1.21.0.txt` in `dump/calling_func_name/`.

Sources: [scripts/build/build.sh:1-18](), [scripts/dump_calling_func.py:52-53]()