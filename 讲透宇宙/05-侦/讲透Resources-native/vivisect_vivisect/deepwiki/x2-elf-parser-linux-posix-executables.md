<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · extra page ELF Parser (Linux/POSIX Executables) · fetched 2026-11-16 -->

# ELF Parser (Linux/POSIX Executables)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Elf/__init__.py](Elf/__init__.py)
- [Elf/elf_lookup.py](Elf/elf_lookup.py)
- [envi/exc.py](envi/exc.py)
- [vivisect/impemu/monitor.py](vivisect/impemu/monitor.py)
- [vivisect/parsers/elf.py](vivisect/parsers/elf.py)
- [vivisect/tests/linux_amd64_chown_data.py](vivisect/tests/linux_amd64_chown_data.py)
- [vivisect/tests/linux_amd64_libc_2_27_data.py](vivisect/tests/linux_amd64_libc_2_27_data.py)
- [vivisect/tests/linux_amd64_libstdc_data.py](vivisect/tests/linux_amd64_libstdc_data.py)
- [vivisect/tests/linux_amd64_ls_data.py](vivisect/tests/linux_amd64_ls_data.py)
- [vivisect/tests/linux_arm_sh_data.py](vivisect/tests/linux_arm_sh_data.py)
- [vivisect/tests/linux_i386_libc_2_13_data.py](vivisect/tests/linux_i386_libc_2_13_data.py)
- [vivisect/tests/linux_i386_libstdc_data.py](vivisect/tests/linux_i386_libstdc_data.py)
- [vivisect/tests/openbsd_amd64_ls_data.py](vivisect/tests/openbsd_amd64_ls_data.py)
- [vivisect/tests/qnx_arm_ksh_data.py](vivisect/tests/qnx_arm_ksh_data.py)
- [vivisect/tests/stabilitydata/redxor.stability.json](vivisect/tests/stabilitydata/redxor.stability.json)
- [vivisect/tests/stabilitydata/sudo.stability.json](vivisect/tests/stabilitydata/sudo.stability.json)
- [vivisect/tests/testelf.py](vivisect/tests/testelf.py)
- [vstruct/defs/constants/elf.py](vstruct/defs/constants/elf.py)
- [vstruct/defs/elf.py](vstruct/defs/elf.py)

</details>



The ELF (Executable and Linkable Format) parser in Vivisect provides comprehensive support for parsing, mapping, and analyzing Linux and POSIX-compliant binaries. It handles both 32-bit and 64-bit variants across multiple architectures (x86, ARM, MSP430) and manages the complex lifecycle of dynamic linking, relocation application, and memory layout.

## Core Architecture

The ELF parsing subsystem is split between the low-level structure definitions and the high-level workspace integration logic.

1.  **`Elf/__init__.py`**: Contains the primary `Elf` class which inherits from `vstruct` definitions to provide an object-oriented view of the binary [Elf/__init__.py:33-34]().
2.  **`vivisect/parsers/elf.py`**: The entry point for the Vivisect workspace. it orchestrates loading the `Elf` object, mapping memory, and populating the workspace with symbols and relocations [vivisect/parsers/elf.py:30-43]().
3.  **`vstruct/defs/elf.py`**: Defines the raw C-style structures for headers, sections, program headers, and symbols using the `vstruct` framework [vstruct/defs/elf.py:5-28]().

### Data Flow: File to Workspace

The following diagram illustrates the transformation of a raw ELF file into a structured `VivWorkspace`.

**ELF Loading Data Flow**
```mermaid
graph TD
    subgraph "File Input"
        A["Raw Bytes / FD"]
    end

    subgraph "Elf Object Space (Elf/__init__.py)"
        B["Elf Class Instance"]
        C["_parsePheaders()"]
        D["_parseSections()"]
        E["_parseDynLinkInfo()"]
    end

    subgraph "Workspace Space (vivisect/parsers/elf.py)"
        F["loadElfIntoWorkspace()"]
        G["getMemoryMapInfo()"]
        H["Relocation Application"]
        I["Symbol Table Population"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    C & D & E --> F
    F --> G
    G --> H
    H --> I
```
**Sources:** [Elf/__init__.py:33-170](), [vivisect/parsers/elf.py:30-43]()

## Header and Program Mapping

The parser determines the bit-width (32/64) and endianness by inspecting the `e_ident` and `e_class` fields of the initial header [Elf/__init__.py:44-74]().

### Memory Mapping Logic
Vivisect primarily uses **Program Headers** (`PT_LOAD`) to determine how the binary is mapped into virtual memory. If program headers are absent (common in Linux Kernel modules), the parser falls back to merging and mapping **Sections** [vivisect/parsers/elf.py:88-127]().

*   **PT_LOAD Mapping**: Each segment with `PT_LOAD` is read from the file offset and padded with null bytes if `p_memsz` exceeds `p_filesz` [vivisect/parsers/elf.py:89-97]().
*   **Base Address Calculation**: The parser calculates the base address by finding the lowest virtual address among segments, aligned to the page size (`0x1000`) [vivisect/parsers/elf.py:54-65]().

**Sources:** [vivisect/parsers/elf.py:48-74](), [vivisect/parsers/elf.py:78-127](), [Elf/__init__.py:198-213]()

## Dynamic Linking and Relocations

The ELF parser performs deep inspection of the `PT_DYNAMIC` segment to resolve external dependencies and prepare the workspace for analysis.

### Dynamic Table (`PT_DYNAMIC`)
The parser iterates through `ElfDynamic` structures to identify key metadata:
*   **DT_NEEDED**: Shared library dependencies.
*   **DT_STRTAB / DT_SYMTAB**: Location of the dynamic string and symbol tables.
*   **DT_REL / DT_RELA**: Relocation tables and their respective sizes [Elf/__init__.py:831-870]().

### Relocation Application
Vivisect applies relocations to the workspace memory to ensure that pointers and Global Offset Table (GOT) entries are correctly resolved.

| Structure | Architecture | Type Handling |
|---|---|---|
| `Elf32Reloc` | i386/ARM | Uses `r_offset` and `r_info` [vstruct/defs/elf.py:115-121]() |
| `Elf64Reloca` | amd64 | Includes an explicit `r_addend` [vstruct/defs/elf.py:255-261]() |

The parser maps relocation types (e.g., `R_386_GLOB_DAT`, `R_X86_64_JUMP_SLOT`) to architecture-specific logic to perform the final memory writes [Elf/__init__.py:191-196]().

**Sources:** [Elf/__init__.py:831-930](), [vstruct/defs/elf.py:115-149](), [vivisect/parsers/elf.py:171-182]()

## Symbol and String Tables

Symbols are extracted from both the `.dynsym` (dynamic) and `.symtab` (static) sections. 

### Symbol Resolution Logic
1.  **Symbol Objects**: Symbols are represented by `Elf32Symbol` or `Elf64Symbol` classes, which capture `st_value`, `st_size`, and `st_info` (binding/type) [vstruct/defs/elf.py:177-187]().
2.  **String Resolution**: Symbol names are resolved by indexing into the associated string table (`.strtab` or `.dynstr`) [Elf/__init__.py:604-620]().
3.  **Workspace Integration**: Symbols are added to the Vivisect workspace as names, and if they represent functions (indicated by `STT_FUNC`), they are marked as entry points for the analysis engine [Elf/__init__.py:159-163]().

**Entity Mapping: Symbols and Relocations**
```mermaid
classDiagram
    class Elf {
        +list sections
        +list symbols
        +list relocs
        +_parseDynSyms()
        +_parseDynRelocs()
    }
    class Elf32Symbol {
        +uint32 st_name
        +uint32 st_value
        +uint8 st_info
    }
    class Elf32Reloc {
        +uint32 r_offset
        +uint32 r_info
    }
    Elf "1" *-- "many" Elf32Symbol : contains
    Elf "1" *-- "many" Elf32Reloc : contains
```
**Sources:** [Elf/__init__.py:94-104](), [vstruct/defs/elf.py:150-202](), [vivisect/parsers/elf.py:147-154]()

## Architecture Support

The ELF parser detects the target architecture via the `e_machine` field and maps it to Vivisect-specific architecture strings and calling conventions.

| EM_MACHINE | Vivisect Arch | Default Calling Convention |
|---|---|---|
| `EM_386` | `i386` | `cdecl` |
| `EM_X86_64` | `amd64` | `sysvamd64call` |
| `EM_ARM` | `arm` | `armcall` |
| `EM_AARCH64` | `a64` | `a64call` |
| `EM_MSP430` | `msp430` | N/A |

**Sources:** [vivisect/parsers/elf.py:218-233](), [Elf/__init__.py:83-89]()

## Binary Security Features Detection

The parser identifies several security-related configurations during the loading process:
*   **NX (No-Execute)**: Detected by checking for the `PF_X` flag in the `PT_GNU_STACK` program header.
*   **PIE (Position Independent Executable)**: Identified when the `e_type` is `ET_DYN` but the file is an executable rather than a shared library.
*   **RelRo (Read-Only Relocations)**: Identified by the presence of the `PT_GNU_RELRO` program header, indicating memory regions that should be made read-only after relocations are applied.

**Sources:** [Elf/__init__.py:198-213](), [vivisect/parsers/elf.py:88-100]()

---

