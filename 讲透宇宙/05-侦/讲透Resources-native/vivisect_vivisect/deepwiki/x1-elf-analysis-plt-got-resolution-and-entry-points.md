<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · extra page ELF Analysis: PLT/GOT Resolution and Entry Points · fetched 2026-11-16 -->

# ELF Analysis: PLT/GOT Resolution and Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/analysis/__init__.py](vivisect/analysis/__init__.py)
- [vivisect/analysis/elf/elfplt.py](vivisect/analysis/elf/elfplt.py)
- [vivisect/analysis/elf/libc_start_main.py](vivisect/analysis/elf/libc_start_main.py)
- [vivisect/analysis/generic/pointers.py](vivisect/analysis/generic/pointers.py)
- [vivisect/analysis/i386/instrhook.py](vivisect/analysis/i386/instrhook.py)
- [vivisect/impemu/lookup.py](vivisect/impemu/lookup.py)

</details>



The ELF analysis pipeline in Vivisect is designed to handle the complexities of dynamic linking, lazy loading, and entry point discovery. This process primarily involves identifying Procedure Linkage Table (PLT) entries, resolving their corresponding Global Offset Table (GOT) slots, and discovering the `main()` function through emulation of the C runtime initialization.

## PLT and GOT Resolution

The `vivisect.analysis.elf.elfplt` module is the primary engine for analyzing PLT sections. It aims to be architecture-agnostic by identifying patterns of unconditional branches and lazy-loading trampolines [vivisect/analysis/elf/elfplt.py:5-28]().

### Analysis Workflow
1.  **Section Identification**: The module searches for sections named `.plt`, `.plt.got`, or `.rela.plt`. It also checks the `ELF_DYNAMICS` metadata for `DT_JMPREL` and `DT_PLTRELSZ` to find PLT regions not explicitly defined in section headers [vivisect/analysis/elf/elfplt.py:150-181]().
2.  **GOT Discovery**: It locates the GOT by checking `DT_PLTGOT` in the dynamic section or searching for sections named `.got.plt` or `.got` [vivisect/analysis/elf/elfplt.py:73-115]().
3.  **Heuristic Sizing**: Because PLT entry sizes vary by architecture and compiler, the analyzer identifies unconditional branches and calculates the most common distance between them to determine the `plt_distance` [vivisect/analysis/elf/elfplt.py:40-45]().
4.  **Thunk Creation**: Once entries are identified, Vivisect marks them as functions and attempts to resolve the external symbol they point to via the GOT.

### Data Flow: PLT to GOT Mapping

The following diagram illustrates how `elfplt.py` bridges the gap between raw PLT code and the external symbols defined in the GOT.

**PLT/GOT Resolution Logic**
```mermaid
graph TD
    subgraph "vivisect.analysis.elf.elfplt"
        A["analyze()"] --> B["getPLTs()"]
        A --> C["getGOTByFilename()"]
        B --> D["analyzePLT()"]
        C --> D
        D --> E["Identify Unconditional Branches"]
        E --> F["Distinguish Real PLT vs Trampoline"]
        F --> G["Calculate plt_distance"]
        G --> H["makeFunction() for each PLT entry"]
    end
    
    subgraph "Workspace Entities"
        H --> I["LOC_FUNCTION"]
        I --> J["REF_PTR to GOT"]
        J --> K["External Symbol Name"]
    end
```
Sources: [vivisect/analysis/elf/elfplt.py:60-71](), [vivisect/analysis/elf/elfplt.py:184-200](), [vivisect/analysis/elf/elfplt.py:150-156]()

## Main Discovery via libc_start_main

In many ELF executables, the actual `main()` function is not the entry point defined in the ELF header. Instead, the entry point executes initialization code that eventually calls `__libc_start_main`, passing the address of `main()` as the first argument.

The `vivisect.analysis.elf.libc_start_main` module automates the discovery of `main()` using the `WorkspaceEmulator` [vivisect/analysis/elf/libc_start_main.py:27-40]().

### Implementation Details
*   **Search**: The module finds all cross-references to `__libc_start_main` (or its PLT thunk) [vivisect/analysis/elf/libc_start_main.py:11-24]().
*   **Emulation**: It uses an `AnalysisMonitor` to hook the execution of the function calling `__libc_start_main`.
*   **Argument Extraction**: When the call instruction is reached, the monitor stops emulation [vivisect/analysis/elf/libc_start_main.py:86-100](). The analyzer then uses the architecture's calling convention to extract the first argument (the `main` function pointer) [vivisect/analysis/elf/libc_start_main.py:51-54]().
*   **Finalization**: The discovered address is marked as a function, added as an entry point, and named `main` [vivisect/analysis/elf/libc_start_main.py:56-60]().

**Main Discovery Emulation Flow**
```mermaid
graph LR
    subgraph "Code Space"
        Entry["ELF Entry Point"] -- "Calls" --> Init["_start / init"]
        Init -- "Calls" --> LCSM["__libc_start_main(main, ...)"]
    end

    subgraph "vivisect.analysis.elf.libc_start_main"
        Monitor["AnalysisMonitor.prehook"] -- "Detects CALL" --> Stop["emu.stopEmu()"]
        Stop --> GetArgs["cconv.getPreCallArgs(emu, 1)"]
        GetArgs --> MarkMain["vw.makeFunction(mainva)"]
    end

    LCSM -. "Monitored by" .-> Monitor
```
Sources: [vivisect/analysis/elf/libc_start_main.py:27-60](), [vivisect/analysis/elf/libc_start_main.py:78-100]()

## Pointer Discovery and Naming Propagation

After initial PLT and entry point analysis, the `vivisect.analysis.generic.pointers` module runs to identify undiscovered pointers and propagate names through pointer chains [vivisect/analysis/generic/pointers.py:1-6]().

### Pointer Analysis Phases
1.  **Relocation Pointers**: Iterates through `vw.reloc_by_va` and analyzes targets of base-pointer relocations [vivisect/analysis/generic/pointers.py:23-33]().
2.  **File-Specific Pointers**: Processes the `PointersFromFile` VaSet, which contains pointers identified during the initial ELF parsing phase [vivisect/analysis/generic/pointers.py:36-43]().
3.  **Naming Propagation**: This is a critical step for readability. If a pointer points to a named location (like an imported function), the analyzer creates a name for the pointer itself using the `ptr_` prefix and the target name [vivisect/analysis/generic/pointers.py:89-110]().

| Function | Role | Source |
| :--- | :--- | :--- |
| `vw.analyzePointer(va)` | Analyzes the target of a pointer, potentially triggering further disassembly. | [vivisect/analysis/generic/pointers.py:30]() |
| `vw.makePointer(va)` | Creates a `LOC_POINTER` at the given address and follows it if valid. | [vivisect/analysis/generic/pointers.py:42]() |
| `pgraph.addEdgeByNids` | Builds a graph of pointer relationships to facilitate name propagation. | [vivisect/analysis/generic/pointers.py:87]() |

Sources: [vivisect/analysis/generic/pointers.py:16-113]()

## Analysis Sequencing

The order of these modules is strictly defined in `vivisect/analysis/__init__.py`. For the ELF format, the sequence ensures that PLT entries are resolved before generic entry point analysis or pointer discovery occurs:

1.  `vivisect.analysis.elf.elfplt`: Identify PLT thunks.
2.  `vivisect.analysis.generic.entrypoints`: Identify standard entry points.
3.  `vivisect.analysis.elf.libc_start_main`: Discover `main()` via emulation.
4.  `vivisect.analysis.generic.pointers`: Propagate names and discover data pointers.

Sources: [vivisect/analysis/__init__.py:93-118](), [vivisect/analysis/__init__.py:148-153]()

---

