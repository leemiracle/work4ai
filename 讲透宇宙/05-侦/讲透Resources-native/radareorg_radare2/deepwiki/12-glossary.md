<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2 · page 12 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/plugins-cfg/plugins.def.cfg](dist/plugins-cfg/plugins.def.cfg)
- [dist/plugins-cfg/plugins.mingw.cfg](dist/plugins-cfg/plugins.mingw.cfg)
- [dist/plugins-cfg/plugins.nocs.cfg](dist/plugins-cfg/plugins.nocs.cfg)
- [dist/plugins-cfg/plugins.nogpl.cfg](dist/plugins-cfg/plugins.nogpl.cfg)
- [dist/plugins-cfg/plugins.static.cfg](dist/plugins-cfg/plugins.static.cfg)
- [dist/plugins-cfg/plugins.static.nogpl.cfg](dist/plugins-cfg/plugins.static.nogpl.cfg)
- [dist/plugins-cfg/plugins.termux.cfg](dist/plugins-cfg/plugins.termux.cfg)
- [libr/anal/esil_cfg.c](libr/anal/esil_cfg.c)
- [libr/anal/esil_dfg.c](libr/anal/esil_dfg.c)
- [libr/anal/meson.build](libr/anal/meson.build)
- [libr/arch/meson.build](libr/arch/meson.build)
- [libr/asm/meson.build](libr/asm/meson.build)
- [libr/asm/p/Makefile](libr/asm/p/Makefile)
- [libr/bin/bfile.c](libr/bin/bfile.c)
- [libr/bin/bin.c](libr/bin/bin.c)
- [libr/bin/bobj.c](libr/bin/bobj.c)
- [libr/bin/format/elf/gres.c](libr/bin/format/elf/gres.c)
- [libr/bin/p/bin_dex.c](libr/bin/p/bin_dex.c)
- [libr/cons/cons.c](libr/cons/cons.c)
- [libr/cons/dietline.c](libr/cons/dietline.c)
- [libr/cons/grep.c](libr/cons/grep.c)
- [libr/cons/help.c](libr/cons/help.c)
- [libr/cons/hud.c](libr/cons/hud.c)
- [libr/cons/input.c](libr/cons/input.c)
- [libr/cons/pal.c](libr/cons/pal.c)
- [libr/cons/rgb.c](libr/cons/rgb.c)
- [libr/core/agraph.c](libr/core/agraph.c)
- [libr/core/canal.c](libr/core/canal.c)
- [libr/core/cbin.c](libr/core/cbin.c)
- [libr/core/cconfig.c](libr/core/cconfig.c)
- [libr/core/cfile.c](libr/core/cfile.c)
- [libr/core/cmd.c](libr/core/cmd.c)
- [libr/core/cmd_anal.inc.c](libr/core/cmd_anal.inc.c)
- [libr/core/cmd_eval.inc.c](libr/core/cmd_eval.inc.c)
- [libr/core/cmd_help.inc.c](libr/core/cmd_help.inc.c)
- [libr/core/cmd_info.inc.c](libr/core/cmd_info.inc.c)
- [libr/core/cmd_open.inc.c](libr/core/cmd_open.inc.c)
- [libr/core/cmd_print.inc.c](libr/core/cmd_print.inc.c)
- [libr/core/cmd_write.inc.c](libr/core/cmd_write.inc.c)
- [libr/core/core.c](libr/core/core.c)
- [libr/core/core_esil.c](libr/core/core_esil.c)
- [libr/core/disasm.c](libr/core/disasm.c)
- [libr/core/libs.c](libr/core/libs.c)
- [libr/core/panels.c](libr/core/panels.c)
- [libr/core/visual.c](libr/core/visual.c)
- [libr/core/vmenus.c](libr/core/vmenus.c)
- [libr/esil/esil.c](libr/esil/esil.c)
- [libr/esil/esil_compiler.c](libr/esil/esil_compiler.c)
- [libr/esil/esil_handler.c](libr/esil/esil_handler.c)
- [libr/esil/esil_ops.c](libr/esil/esil_ops.c)
- [libr/esil/esil_plugin.c](libr/esil/esil_plugin.c)
- [libr/esil/esil_toc.c](libr/esil/esil_toc.c)
- [libr/esil/esil_trace.c](libr/esil/esil_trace.c)
- [libr/esil/p/esil_dummy.c](libr/esil/p/esil_dummy.c)
- [libr/esil/p/esil_forth.c](libr/esil/p/esil_forth.c)
- [libr/include/r_anal.h](libr/include/r_anal.h)
- [libr/include/r_arch.h](libr/include/r_arch.h)
- [libr/include/r_asm.h](libr/include/r_asm.h)
- [libr/include/r_bin.h](libr/include/r_bin.h)
- [libr/include/r_cons.h](libr/include/r_cons.h)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_esil.h](libr/include/r_esil.h)
- [libr/include/r_io.h](libr/include/r_io.h)
- [libr/include/r_lib.h](libr/include/r_lib.h)
- [libr/include/r_types.h](libr/include/r_types.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/io/io.c](libr/io/io.c)
- [libr/io/io_bank.c](libr/io/io_bank.c)
- [libr/io/io_cache.c](libr/io/io_cache.c)
- [libr/io/io_desc.c](libr/io/io_desc.c)
- [libr/io/io_fd.c](libr/io/io_fd.c)
- [libr/io/io_map.c](libr/io/io_map.c)
- [libr/io/io_plugin.c](libr/io/io_plugin.c)
- [libr/io/io_submap.c](libr/io/io_submap.c)
- [libr/io/ioutils.c](libr/io/ioutils.c)
- [libr/main/rabin2.c](libr/main/rabin2.c)
- [libr/main/radare2.c](libr/main/radare2.c)
- [libr/meson.build](libr/meson.build)
- [libr/util/lib.c](libr/util/lib.c)
- [libr/util/print.c](libr/util/print.c)
- [man/3/r_esil.3](man/3/r_esil.3)
- [man/rabin2.1](man/rabin2.1)
- [man/radare2.1](man/radare2.1)
- [test/db/cmd/cmd_ec](test/db/cmd/cmd_ec)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/db/cmd/cmd_i](test/db/cmd/cmd_i)
- [test/db/cmd/cmd_iz](test/db/cmd/cmd_iz)
- [test/db/cmd/cmd_open](test/db/cmd/cmd_open)
- [test/db/cmd/cmd_pf2](test/db/cmd/cmd_pf2)
- [test/db/cmd/cons_grep](test/db/cmd/cons_grep)
- [test/db/esil/cmd](test/db/esil/cmd)
- [test/db/formats/dwarf](test/db/formats/dwarf)
- [test/db/formats/mach0/leb128](test/db/formats/mach0/leb128)
- [test/db/formats/mdmp](test/db/formats/mdmp)
- [test/db/formats/ne](test/db/formats/ne)
- [test/db/formats/qnx](test/db/formats/qnx)
- [test/db/io/banks](test/db/io/banks)
- [test/db/io/maps](test/db/io/maps)
- [test/db/json/cmd_i](test/db/json/cmd_i)
- [test/db/tools/rabin2](test/db/tools/rabin2)
- [test/unit/test_bin.c](test/unit/test_bin.c)
- [test/unit/test_cons.c](test/unit/test_cons.c)
- [test/unit/test_esil.c](test/unit/test_esil.c)
- [test/unit/test_esil_dfg_filter.c](test/unit/test_esil_dfg_filter.c)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used throughout the radare2 codebase. It serves as a reference for onboarding engineers to understand the implementation details and the relationship between natural language concepts and code entities.

## 1. Core Orchestration and State

### RCore
The central management structure that holds the state of the entire radare2 session. It orchestrates communication between all subsystems (IO, Bin, Anal, Debug, etc.).
*   **Implementation**: Defined in `RCore` struct [libr/include/r_core.h:207-357]().
*   **Key Functions**: `r_core_new()` [libr/core/core.c](), `r_core_cmd()` [libr/core/cmd.c:3034-3112]().

### RConfig
The configuration engine used to store and manage global settings (e.g., `asm.arch`, `bin.format`). It uses a key-value store with change callbacks to propagate settings to subsystems.
*   **Implementation**: `RConfig` [libr/include/r_config.h:41-53]().
*   **Callbacks**: Configuration nodes use `r_config_set_cb` to trigger logic when a value changes, such as `cb_diff_sort` [libr/core/cconfig.c:117-142]().
*   **Key Files**: `libr/core/cconfig.c` [libr/core/cconfig.c:1-248]() initializes the standard r2 configuration tree.

### RCons
The console abstraction layer. It manages terminal output, color palettes, buffering, and user input via `RLine`. It supports context stacking for nested command execution.
*   **Implementation**: `RCons` struct [libr/include/r_cons.h:549-623]().
*   **Contexts**: Managed via `RConsContext` [libr/cons/cons.c:194-224]().
*   **Grep Logic**: Internal filtering via `~` is handled in `cons_grep_reset` [libr/cons/cons.c:136-146]().

### SDB (String Database)
A simple, fast, on-disk/in-memory key-value store based on Constant Database (CDB). It is used extensively for metadata, syscall tables, and analysis information.
*   **Usage**: Seen in `RBinFile->sdb` [libr/core/cbin.c:118-128]() for format-specific metadata and `RAnal->sdb`.

---

## 2. Binary and Format Analysis

### RBin
The subsystem responsible for parsing binary formats (ELF, PE, Mach-O, etc.) and extracting symbols, imports, sections, and entry points.
*   **Data Model**: `RBinFile` represents a loaded file, and `RBinObject` represents the parsed content of a specific architecture/view within that file [libr/include/r_bin.h]().
*   **Format Info**: Binary metadata is exported to the core session using `r_core_bin_export_info` [libr/core/cbin.c:116-253]().

### VA (Virtual Address) vs. PA (Physical Address)
*   **VA**: The address where a byte is mapped in virtual memory.
*   **PA**: The raw offset within the original file.
*   **Translation**: `rva` function [libr/core/cbin.c:101-106]() handles rebasing logic based on `bin.reloc`.

### Relocations
Metadata describing how to patch addresses in the binary when loaded at a non-preferred base address.
*   **Code Entity**: `RBinReloc` [libr/core/core.c:107-118]().

---

## 3. Code Analysis (RAnal)

### Basic Block (BB)
A sequence of instructions with exactly one entry point and one exit point.
*   **Implementation**: `RAnalBlock` struct [libr/include/r_anal.h:192]().
*   **Comparison**: `bb_cmpaddr` [libr/core/cmd.c:60-64]().

### ESIL (Evaluable Strings Intermediate Language)
A stack-based, Forth-like language used by radare2 to describe instruction semantics in a platform-independent way.
*   **Usage**: Used for emulation (`ae`), search (`/e`), and control-flow analysis. `r_core_anal_address` checks if addresses are reachable or contain executable code [libr/core/canal.c:242-260]().

### XRef (Cross-Reference)
A link between two addresses, indicating code flow (CALL, JMP) or data access (READ, WRITE).
*   **Code Entity**: Tracked via `r_anal_function_count_xrefs` [libr/core/canal.c:54-59]().

---

## 4. Input/Output (RIO)

### RIODesc
A descriptor representing an opened resource (file, socket, process memory).
*   **Implementation**: `RIODesc` [libr/include/r_io.h]().

### RIOMap
Maps a specific range of a `RIODesc` into the virtual address space of the session.
*   **Implementation**: `RIOMap` [libr/include/r_io.h]().

---

## 5. Visual and UI Concepts

### Visual Mode
An interactive Ncurses-like interface for browsing code and data.
*   **Orchestrator**: `RCoreVisual` [libr/include/r_core.h:258-305]().
*   **Print Modes**: Rotating through hex, disassembly, and debugger views using `printfmtSingle` [libr/core/visual.c:105-111]().

### RDisasmState
The internal state structure used to manage the rendering of disassembly, including colors, hints, and indentation.
*   **Implementation**: `r_disasm_state_t` [libr/core/disasm.c:79-293]().

---

## System Entity Maps

### Diagram 1: Analysis Data Flow
This diagram bridges the natural language concept of "Analyzing a Function" to the specific code entities involved in `RAnal`.

```mermaid
graph TD
    subgraph "Natural Language: Function Analysis"
        A["Function Start Address"] --> B["Instruction Decoding"]
        B --> C["Basic Block Construction"]
        C --> D["Control Flow Graph"]
    end

    subgraph "Code Entity Space: RAnal"
        E["RAnalFunction"] --> F["RAnalBlock"]
        F --> G["RAnalOp"]
        G --> H["RAnalRef (XRefs)"]
        F -- "bbs list" --> E
    end

    A -.-> E
    B -.-> G
    C -.-> F
    D -.-> E
```
**Sources**: [libr/include/r_anal.h:182-215](), [libr/core/canal.c:25-98]().

### Diagram 2: Command Dispatch Pipeline
This diagram maps the process of executing a command like `px 32` from the shell to the internal dispatchers.

```mermaid
graph LR
    subgraph "Natural Language: User Input"
        UI["User types 'px 32'"] --> CP["Command Parsing"]
    end

    subgraph "Code Entity Space: RCore"
        R_CMD["r_core_cmd()"] --> R_SUB["r_core_cmd_subst()"]
        R_SUB --> R_PRINT["cmd_print.inc.c"]
        R_PRINT --> R_IO["r_io_read_at()"]
    end

    UI -.-> R_CMD
    CP -.-> R_SUB
```
**Sources**: [libr/core/cmd.c:58-105](), [libr/core/cmd.c:68-77](), [libr/core/cmd_print.inc.c:9-17]().

---

## Terminology Table

| Term | Code Entity | File Pointer | Description |
| :--- | :--- | :--- | :--- |
| **Seek** | `core->addr` | [libr/include/r_core.h:212]() | The current offset/cursor address in the r2 session. |
| **Flag** | `RFlagItem` | [libr/include/r_flag.h]() | A named alias for a specific address. |
| **Hint** | `RAnalHint` | [libr/include/r_anal.h:18]() | Overrides for analysis (e.g., forcing a specific instruction size). |
| **Grep** | `RConsGrep` | [libr/cons/cons.c:136-146]() | Internal string filtering applied to console output. |
| **Block** | `core->block` | [libr/include/r_core.h:217]() | A cached buffer of bytes from the current seek address. |
| **Plugin** | `RCorePlugin` | [libr/include/r_core.h:112-117]() | Extension module for adding new commands or format support. |

**Sources**: [libr/include/r_core.h:207-357](), [libr/core/cmd.c:1-105](), [libr/cons/cons.c:136-146]().