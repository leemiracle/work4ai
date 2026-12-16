<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · extra page Generic Analysis: Switch Cases, Thunks, and Code Discovery · fetched 2026-11-16 -->

# Generic Analysis: Switch Cases, Thunks, and Code Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/analysis/__init__.py](vivisect/analysis/__init__.py)
- [vivisect/analysis/amd64/emulation.py](vivisect/analysis/amd64/emulation.py)
- [vivisect/analysis/arm/__init__.py](vivisect/analysis/arm/__init__.py)
- [vivisect/analysis/arm/renaming.py](vivisect/analysis/arm/renaming.py)
- [vivisect/analysis/arm/thunk_reg.py](vivisect/analysis/arm/thunk_reg.py)
- [vivisect/analysis/elf/elfplt.py](vivisect/analysis/elf/elfplt.py)
- [vivisect/analysis/elf/libc_start_main.py](vivisect/analysis/elf/libc_start_main.py)
- [vivisect/analysis/generic/emucode.py](vivisect/analysis/generic/emucode.py)
- [vivisect/analysis/generic/pointers.py](vivisect/analysis/generic/pointers.py)
- [vivisect/analysis/generic/symswitchcase.py](vivisect/analysis/generic/symswitchcase.py)
- [vivisect/analysis/i386/calling.py](vivisect/analysis/i386/calling.py)
- [vivisect/analysis/i386/instrhook.py](vivisect/analysis/i386/instrhook.py)
- [vivisect/extensions/example_gui_extension.py](vivisect/extensions/example_gui_extension.py)
- [vivisect/impapi/posix/i386.py](vivisect/impapi/posix/i386.py)
- [vivisect/impemu/emulator.py](vivisect/impemu/emulator.py)
- [vivisect/impemu/lookup.py](vivisect/impemu/lookup.py)
- [vivisect/impemu/platarch/arm.py](vivisect/impemu/platarch/arm.py)
- [vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py](vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py)
- [vqt/common.py](vqt/common.py)

</details>



This section covers the generic analysis modules in Vivisect that handle complex control flow recovery, heuristic code discovery, and the identification of helper functions known as thunks. These modules are often architecture-agnostic or provide a framework that architecture-specific modules extend to handle platform-specific idioms.

## Switch Case Recovery

Vivisect employs two primary methods for recovering switch cases (jump tables). While basic code flow can identify jump tables, these modules perform deeper analysis to recover the table targets and the underlying logic.

### Symbolic Switch Case Analysis (`symswitchcase.py`)
This module uses the **Symboliks** engine to analyze the state of the emulator when a dynamic branch (like `jmp eax` or `mov pc, r0`) is encountered. By walking back the symbolic effects, it can often determine the bounds and base address of a jump table.

### Jump Table Recovery Logic
The analysis typically follows this flow:
1.  **Emulation**: A `WorkspaceEmulator` runs the function to reach the dynamic branch [vivisect/impemu/emulator.py:32-123]().
2.  **State Capture**: An `AnalysisMonitor` (or `EmulationMonitor`) hooks the execution to capture the register/memory state at the branch point [vivisect/impemu/monitor.py:1-10]().
3.  **Table Identification**: The module looks for memory reads that scale with an index (e.g., `base + (index * 4)`) to identify the jump table in memory.

**Sources:** [vivisect/analysis/generic/symswitchcase.py](), [vivisect/analysis/i386/calling.py:13-16]().

---

## Thunk Detection and Position Independent Code (PIC)

Thunks are small functions that perform a simple task, such as jumping to an import or retrieving the current Instruction Pointer (IP) for position-independent calculations.

### Register Thunks (`thunk_reg.py`)
In many ELF binaries (especially on x86 and ARM), a "thunk" function is used to load the Global Offset Table (GOT) address into a specific register.
*   **ARM Implementation**: The `vivisect.analysis.arm.thunk_reg` module identifies functions that load the `.got` address into a register [vivisect/analysis/arm/thunk_reg.py:35-46]().
*   **Logic**: It emulates the first few instructions (up to `MAX_INIT_OPCODES = 30`) of every function [vivisect/analysis/arm/thunk_reg.py:10-11](). If a register is loaded with the address of the `.got` segment, that function is marked as a `thunk_reg` [vivisect/analysis/arm/thunk_reg.py:81-89]().
*   **Propagation**: Once identified, the register is stored in function metadata as `PIE_reg`. Subsequent analysis uses an `AnalysisMonitor` to track uses of this register and create `REF_DATA` xrefs to the actual targets [vivisect/analysis/arm/thunk_reg.py:106-133]().

### Architecture Specific Thunks
*   **x86 (`thunk_reg`)**: Similar to ARM, identifies `__x86.get_pc_thunk` style functions used to find the EIP [vivisect/analysis/__init__.py:103-107]().
*   **ARM (`thunk_bx`)**: Specifically identifies thunks used for interworking between ARM and Thumb modes [vivisect/analysis/arm/__init__.py]().

**Sources:** [vivisect/analysis/arm/thunk_reg.py:35-149](), [vivisect/analysis/__init__.py:84-90]().

---

## Heuristic Code Discovery (`emucode.py`)

The `emucode` module is a "late-stage" analysis pass designed to find code that was missed by recursive disassembly. It targets undefined pointers and named locations that do not yet have a `LOC_OP` (opcode) or `LOC_FUNC` (function) designation.

### The `watcher` Class
The `emucode.watcher` (an `EmulationMonitor`) evaluates whether a snippet of memory "behaves" like valid code [vivisect/analysis/generic/emucode.py:20-31]().

| Heuristic | Criteria for "Bad Code" |
| :--- | :--- |
| **Mnemonic Distribution** | If a single mnemonic (e.g., `nop` or `add`) makes up >60-67% of the instructions [vivisect/analysis/generic/emucode.py:44-50](). |
| **Invalid Instructions** | Hits an instruction defined in `archGetBadOps()` [vivisect/analysis/generic/emucode.py:88-90](). |
| **Segment Violations** | Execution or reads outside of valid memory maps [vivisect/analysis/generic/emucode.py:36-38](). |
| **Structure** | Valid code must eventually hit a `RET`, `CALL`, or `BRANCH` to be considered a functional block [vivisect/analysis/generic/emucode.py:52-66](). |

### Discovery Flow
1.  Collects all addresses in `PointersFromFile`, `REF_PTR` xrefs, and named locations without a `Location` [vivisect/analysis/generic/emucode.py:129-130]().
2.  Attempts to emulate the address using `WorkspaceEmulator.runFunction(va, maxhit=1)` [vivisect/analysis/generic/emucode.py:162-167]().
3.  If `watcher.looksgood()` returns true, it promotes the address to a function via `vw.makeFunction(va)` [vivisect/analysis/generic/emucode.py:195-202]().

**Sources:** [vivisect/analysis/generic/emucode.py:20-120](), [vivisect/analysis/generic/pointers.py:35-42]().

---

## No-Return and String Analysis

### No-Return Analysis (`noret.py`)
This module identifies functions that do not return to their caller (e.g., `exit()`, `abort()`, or functions ending in infinite loops).
*   **Impact**: When the `CodeFlowContext` encounters a call to a `NoReturn` address, it stops following the "fall-through" path, preventing the creation of false code blocks [vivisect/analysis/generic/emucode.py:108-111]().
*   **Discovery**: It checks known `impapi` definitions for the `noreturn` flag and identifies patterns like `hlt` or jumps to self [vivisect/analysis/generic/emucode.py:77-82]().

### String and Constant Recovery (`strconst.py` / `pointers.py`)
*   **Pointer Following**: `vivisect.analysis.generic.pointers` scans for potential pointers in data segments. If a pointer points to a known function or string, it names the pointer location accordingly (e.g., `ptr_FUNC_00401000`) [vivisect/analysis/generic/pointers.py:89-110]().
*   **String Discovery**: If `emucode` determines a pointer does not point to code, it falls back to `vw.isProbablyUnicode` or `vw.isProbablyString` to define data locations [vivisect/analysis/generic/emucode.py:178-181]().

**Sources:** [vivisect/analysis/generic/pointers.py:16-74](), [vivisect/analysis/generic/emucode.py:151-161]().

---

## Code Entity Association Diagrams

### Analysis Module Execution Flow
This diagram illustrates how the generic modules interact during a standard analysis pass.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Identify Jump Tables"]
        B["Find Missing Code"]
        C["Handle PIC/Thunks"]
    end

    subgraph "Code Entity Space"
        A --> SYMSW["vivisect.analysis.generic.symswitchcase"]
        B --> EMUCODE["vivisect.analysis.generic.emucode"]
        C --> THUNK["vivisect.analysis.arm.thunk_reg"]
        
        EMUCODE -->|Uses| WATCHER["vivisect.analysis.generic.emucode.watcher"]
        WATCHER -->|Checks| VW_EXEC["vw.isExecutable()"]
        
        THUNK -->|Sets| META["vw.setMeta('PIE_GOT')"]
        SYMSW -->|Uses| VW_EMU["vw.getEmulator()"]
    end
```
**Sources:** [vivisect/analysis/generic/emucode.py:120-161](), [vivisect/analysis/arm/thunk_reg.py:35-50](), [vivisect/analysis/__init__.py:113-118]().

### Thunk and GOT Interaction
This diagram bridges the concept of "Position Independent Code" to the specific classes and methods used to resolve it.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PIC["Position Independent Code"]
        EXT["External Library Call"]
    end

    subgraph "Code Entity Space"
        PIC --> THUNK_FUNC["thunk_reg.analyzeFunction()"]
        THUNK_FUNC -->|Finds| GOT[".got Segment"]
        THUNK_FUNC -->|Stores| PIE_REG["FunctionMeta: PIE_reg"]
        
        EXT --> PLT["vivisect.analysis.elf.elfplt"]
        PLT -->|Resolves| GOT_ENTRY["DT_PLTGOT"]
        
        PIE_REG -->|Used by| AMON["AnalysisMonitor.posthook()"]
        AMON -->|Creates| XREF["vw.addXref(REF_DATA)"]
    end
```
**Sources:** [vivisect/analysis/arm/thunk_reg.py:13-34](), [vivisect/analysis/elf/elfplt.py:184-196](), [vivisect/analysis/arm/thunk_reg.py:84-93]().

---

