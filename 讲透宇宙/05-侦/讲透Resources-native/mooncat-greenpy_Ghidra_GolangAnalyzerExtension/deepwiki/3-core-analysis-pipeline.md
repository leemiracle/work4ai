<!-- source: DeepWiki mcp.deepwiki.com · repo mooncat-greenpy/Ghidra_GolangAnalyzerExtension · page 3 Core Analysis Pipeline · fetched 2026-11-16 -->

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

