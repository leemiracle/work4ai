<!-- source: DeepWiki mcp.deepwiki.com · repo mooncat-greenpy/Ghidra_GolangAnalyzerExtension · page 2 Architecture and Components · fetched 2026-11-16 -->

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

