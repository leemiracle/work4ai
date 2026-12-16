<!-- source: DeepWiki mcp.deepwiki.com · repo pwndbg/pwndbg · page 5 Memory Analysis · fetched 2026-11-16 -->

# Memory Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/aglib/elf.py](pwndbg/aglib/elf.py)
- [pwndbg/aglib/file.py](pwndbg/aglib/file.py)
- [pwndbg/aglib/kernel/__init__.py](pwndbg/aglib/kernel/__init__.py)
- [pwndbg/aglib/kernel/vmmap.py](pwndbg/aglib/kernel/vmmap.py)
- [pwndbg/aglib/symbol.py](pwndbg/aglib/symbol.py)
- [pwndbg/aglib/vmmap.py](pwndbg/aglib/vmmap.py)
- [pwndbg/auxv.py](pwndbg/auxv.py)
- [pwndbg/commands/aslr.py](pwndbg/commands/aslr.py)
- [pwndbg/commands/vmmap.py](pwndbg/commands/vmmap.py)
- [pwndbg/gdblib/__init__.py](pwndbg/gdblib/__init__.py)
- [pwndbg/gdblib/symbol.py](pwndbg/gdblib/symbol.py)
- [pwndbg/gdblib/vmmap.py](pwndbg/gdblib/vmmap.py)
- [pwndbg/lib/memory.py](pwndbg/lib/memory.py)
- [tests/gdb-tests/tests/binaries/symbol_1600_and_752.cpp](tests/gdb-tests/tests/binaries/symbol_1600_and_752.cpp)
- [tests/gdb-tests/tests/test_command_vmmap.py](tests/gdb-tests/tests/test_command_vmmap.py)
- [tests/gdb-tests/tests/test_symbol.py](tests/gdb-tests/tests/test_symbol.py)

</details>



This page documents the memory analysis capabilities of pwndbg, which are central to understanding, exploring, and manipulating the memory space of a debugged program. Memory analysis in pwndbg allows users to examine memory maps, explore heap structures, search for patterns in memory, and visualize memory contents.

For specific details on heap analysis, see [Heap Analysis](#5.2). For memory search functionality, see [Search and Pattern Matching](#5.3). For memory display commands like hexdump and telescope, see [Memory Display: Hexdump and Telescope](#5.4).

## Overview of Memory Analysis Framework

Pwndbg's memory analysis functionality provides a robust framework for examining memory layouts, permissions, and contents. It supports various debugging scenarios including regular process debugging, core dump analysis, kernel debugging, and QEMU-based environments.

![Memory Analysis Architecture](memory-analysis-architecture)

```mermaid
graph TD
    User["User"] --> Commands["Memory Commands"]
    
    subgraph "Memory Commands"
        vmmap["vmmap command"] --> MemRegions["Memory regions display"]
        vmmap_add["vmmap-add command"] --> CustomMem["Custom memory regions"]
        vmmap_explore["vmmap-explore command"] --> MemExplore["Memory exploration"]
    end
    
    subgraph "Memory Representation"
        Page["Page class"] --> MemRegions
        Page --> CustomMem
    end
    
    subgraph "Memory Information Sources"
        ProcMaps["/proc/pid/maps"] --> MemSource["Memory Source"]
        CoreDump["Core dump files"] --> MemSource
        ELFHeaders["ELF headers"] --> MemSource
        QEMUInfo["QEMU memory info"] --> MemSource
        KernelTables["Kernel page tables"] --> MemSource
        MemSource --> Page
    end
    
    subgraph "Memory Utilities"
        AUXV["Auxiliary Vector"] --> SymbolResolution["Symbol Resolution"]
        SymbolResolution --> MemRegions
    end
```

Sources: [pwndbg/commands/vmmap.py:1-422](), [pwndbg/gdblib/vmmap.py:1-484](), [pwndbg/lib/memory.py:1-167]()

## Memory Representation

At the core of pwndbg's memory analysis is the `Page` class, which represents a single contiguous memory region with specific permissions and attributes.

### The Page Class

The `Page` class represents a memory region with the following key attributes:

| Attribute | Description |
|-----------|-------------|
| `vaddr`   | Starting virtual address |
| `memsz`   | Size of the memory region in bytes |
| `flags`   | Permission flags (read, write, execute) |
| `offset`  | Offset into the original file (if memory-mapped) |
| `objfile` | Path to the associated file or special region name (e.g., "[stack]", "[heap]") |

The `Page` class provides several convenient properties to check memory attributes:

- `start` and `end` - First and beyond-last address of the region
- `read`, `write`, `execute` - Boolean permission checks
- `rw`, `wx`, `rwx` - Combination permission checks
- `is_stack`, `is_memory_mapped_file` - Identify special regions

Sources: [pwndbg/lib/memory.py:52-166]()

## Memory Mapping System

![Memory Mapping System](memory-mapping-system)

```mermaid
graph TD
    subgraph "User Interface"
        VMMap["vmmap command"] --> VMMapResolver["VMMap Resolver"]
    end
    
    subgraph "Memory Map Resolution"
        VMMapResolver --> LinuxProcFS["Linux /proc/maps"]
        VMMapResolver --> CoreDumpMap["Core Dump Analysis"]
        VMMapResolver --> ELFParsing["ELF File Parsing"]
        VMMapResolver --> QEMUMemInfo["QEMU Memory Info"]
        VMMapResolver --> KernelPageTables["Kernel Page Tables"]
        VMMapResolver --> CustomPages["User-Defined Pages"]
        
        LinuxProcFS --> PageList["List of Page objects"]
        CoreDumpMap --> PageList
        ELFParsing --> PageList
        QEMUMemInfo --> PageList
        KernelPageTables --> PageList
        CustomPages --> PageList
    end
    
    subgraph "Memory Map Display"
        PageList --> FormatAndDisplay["Format and Display"]
        FormatAndDisplay --> HighlightPerms["Highlight by Permissions"]
        FormatAndDisplay --> ShowGaps["Show Memory Gaps"]
        FormatAndDisplay --> FilterByAddr["Filter by Address"]
        FormatAndDisplay --> FilterByModule["Filter by Module"]
    end
```

Sources: [pwndbg/commands/vmmap.py:1-422](), [pwndbg/gdblib/vmmap.py:1-484]()

### Memory Map Sources

Pwndbg gathers memory mapping information from various sources depending on the debugging context:

1. **Process Maps**: For normal process debugging, pwndbg reads `/proc/<pid>/maps` to obtain memory mappings.
   
2. **Core Dump Analysis**: When debugging a core dump, pwndbg combines information from GDB's `info proc mappings` and `maintenance info sections` commands.

3. **ELF Header Parsing**: For libraries and executables, pwndbg can parse ELF headers to determine memory layouts.

4. **QEMU and Kernel Debugging**: Special handling for QEMU user and kernel debugging scenarios, including page table parsing.

5. **Custom Memory Mappings**: User-defined memory mappings for cases where automatic detection fails.

Sources: [pwndbg/gdblib/vmmap.py:46-440](), [pwndbg/aglib/kernel/vmmap.py:1-316]()

### Memory Map Resolution Process

When resolving memory mappings, pwndbg follows this process:

1. Check for custom user-defined memory mappings
2. Attempt to get mappings from the appropriate source based on debugging context
3. Fall back to memory exploration if other methods fail
4. Format and display the mappings with appropriate highlighting

Sources: [pwndbg/commands/vmmap.py:196-287](), [pwndbg/gdblib/vmmap.py:19-37]()

## AUXV Information

The Auxiliary Vector (AUXV) is a key data structure that provides important memory-related information passed by the operating system to a process during startup.

### Key AUXV Values

| AUXV Entry     | Description                         | Memory Analysis Use                              |
|----------------|-------------------------------------|--------------------------------------------------|
| `AT_ENTRY`     | Program entry point                 | Locate the executable in memory                  |
| `AT_PHDR`      | Program headers location            | Parse ELF program headers for memory layout      |
| `AT_BASE`      | Base address of interpreter         | Locate dynamic linker in memory                  |
| `AT_SYSINFO`   | VDSO location                       | Identify special system pages                    |
| `AT_EXECFN`    | Executable filename                 | Identify the main executable                     |

### AUXV Resolution Process

Pwndbg employs several strategies to retrieve AUXV information:

1. Use GDB's `info auxv` command when available
2. Read from `/proc/<pid>/auxv` on Linux systems
3. In difficult cases, explore the stack to locate AUXV data

Sources: [pwndbg/auxv.py:60-144]()

## Symbol Resolution

Symbol resolution is an essential part of memory analysis, providing context by mapping addresses to meaningful names and vice versa.

### Symbol Lookup Process

Pwndbg's symbol resolution system:

1. Attempts to resolve symbols using GDB's built-in symbol table
2. Falls back to external tools (IDA Pro, Ghidra, Rizin) if configured
3. Provides caching to improve performance

Sources: [pwndbg/gdblib/symbol.py:1-39](), [pwndbg/aglib/symbol.py:1-116]()

## Memory Analysis Commands

Pwndbg provides several commands for memory analysis, with `vmmap` being the primary command for displaying memory regions.

### vmmap Command

The `vmmap` command displays the virtual memory map of the current process, showing regions, permissions, sizes, and mapped files.

```
vmmap [ADDRESS|MODULE] [-w/--writable] [-x/--executable] [--gaps]
```

Options:
- Address or module filter: Show only mappings containing the address or module
- `-w/--writable`: Show only writable memory regions
- `-x/--executable`: Show only executable memory regions
- `--gaps`: Display information about unmapped memory gaps
- Lines-before/after options: Control context display

Example output:
```
LEGEND: STACK | HEAP | CODE | DATA | WX | RODATA
0x400000           0x401000 r--p     1000 0      /path/to/binary
0x401000           0x402000 r-xp     1000 1000   /path/to/binary
0x402000           0x403000 rw-p     1000 2000   /path/to/binary
0x7ffff7ff9000     0x7ffff7ffd000 r--p     4000 0      [vvar]
0x7ffff7ffd000     0x7ffff7fff000 r-xp     2000 0      [vdso]
0x7ffffffde000     0x7ffffffff000 rw-p    21000 0      [stack]
```

Sources: [pwndbg/commands/vmmap.py:153-288]()

### Other Memory Mapping Commands

- **vmmap-add**: Add a custom memory region
- **vmmap-explore**: Explore memory around an address and guess its permissions
- **vmmap-clear**: Clear custom memory regions
- **vmmap-load**: Load memory regions from an ELF file

Sources: [pwndbg/commands/vmmap.py:289-421]()

## Special Debugging Scenarios

### Core Dump Analysis

When analyzing a core dump, pwndbg combines information from:
- GDB's `info proc mappings` command
- GDB's `maintenance info sections` command
- AUXV data stored in the core dump

This allows reconstruction of the memory map even when full procfs information isn't available in the core dump.

Sources: [pwndbg/gdblib/vmmap.py:63-149]()

### QEMU Debugging

For QEMU targets, pwndbg provides special handling:

- **QEMU User Mode**: Falls back to exploration techniques when VMMap information isn't available via the GDB stub
- **QEMU Kernel Mode**: Offers methods to extract memory maps via page table parsing or the `monitor info mem` command

Sources: [pwndbg/aglib/kernel/vmmap.py:31-315](), [pwndbg/commands/vmmap.py:155-169]()

### Bare Metal Debugging

For bare metal environments without an OS, pwndbg provides:
- Manual memory map creation (`vmmap-add`)
- ELF section-based mapping (`vmmap-load`)

Sources: [pwndbg/commands/vmmap.py:289-421]()

## Memory Analysis Data Flow

![Memory Analysis Data Flow](memory-analysis-data-flow)

```mermaid
flowchart TD
    Start["User issues memory command"] --> DetectContext["Detect Debugging Context"]
    
    DetectContext --> IsProcess{"Is normal\nprocess?"}
    DetectContext --> IsCoreDump{"Is core\ndump?"}
    DetectContext --> IsQEMU{"Is QEMU\ntarget?"}
    DetectContext --> IsBare{"Is bare\nmetal?"}
    
    IsProcess -->|Yes| ReadProcMaps["Read /proc/pid/maps"]
    IsCoreDump -->|Yes| ParseCoreDump["Parse core dump sections"]
    
    IsQEMU -->|Yes| IsQEMUUser{"User or\nKernel?"}
    IsQEMUUser -->|User| TryQEMUProc["Try limited procfs info"]
    IsQEMUUser -->|Kernel| UsePageTables["Parse page tables or use monitor"]
    
    IsBare -->|Yes| UseCustomMaps["Use custom maps"]
    
    ReadProcMaps --> CreatePages["Create Page objects"]
    ParseCoreDump --> CreatePages
    TryQEMUProc --> CreatePages
    UsePageTables --> CreatePages
    UseCustomMaps --> CreatePages
    
    CreatePages --> FormatOutput["Format and display memory map"]
    FormatOutput --> End["Display to user"]
```

Sources: [pwndbg/commands/vmmap.py:196-287](), [pwndbg/gdblib/vmmap.py:46-440](), [pwndbg/aglib/kernel/vmmap.py:113-316]()

## Integration with Other Pwndbg Features

The memory analysis subsystem integrates with other pwndbg features:

- **Context Display**: Memory maps provide context for the current execution state
- **Heap Analysis**: Built on top of memory mapping to understand heap structures
- **Memory Search**: Uses memory maps to define search boundaries
- **Disassembly**: Provides context about code regions and their permissions

Sources: [pwndbg/commands/vmmap.py:1-422]()

## Implementation Notes

- Memory pages are represented by the `Page` class in [pwndbg/lib/memory.py:52-166]()
- Memory map retrieval logic is primarily in [pwndbg/gdblib/vmmap.py:1-484]()
- Command implementation is in [pwndbg/commands/vmmap.py:1-422]()
- AUXV parsing is handled in [pwndbg/auxv.py:1-225]()
- Special handling for kernel debugging is in [pwndbg/aglib/kernel/vmmap.py:1-316]()
- Symbol resolution is provided by [pwndbg/gdblib/symbol.py:1-39]() and [pwndbg/aglib/symbol.py:1-116]()

Memory analysis is designed to be robust across different debugging scenarios, with fallback mechanisms when primary information sources are unavailable.

---

