<!-- source: DeepWiki mcp.deepwiki.com · repo corkami/pics · extra page ELF Format (Linux) · fetched 2026-11-16 -->

# ELF Format (Linux)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary/ELF101.png](binary/ELF101.png)
- [binary/elf101/64.svg](binary/elf101/64.svg)
- [binary/elf101/arm.svg](binary/elf101/arm.svg)
- [binary/elf101/elf101-64.pdf](binary/elf101/elf101-64.pdf)
- [binary/elf101/elf101.pdf](binary/elf101/elf101.pdf)
- [binary/elf101/elf101arm.pdf](binary/elf101/elf101arm.pdf)
- [binary/elf101/elf101p.pdf](binary/elf101/elf101p.pdf)
- [binary/elf101/p1cover.svg](binary/elf101/p1cover.svg)
- [binary/elf101/p2layout.svg](binary/elf101/p2layout.svg)
- [binary/elf101/p3desc.svg](binary/elf101/p3desc.svg)
- [binary/elf101/p4extra.svg](binary/elf101/p4extra.svg)

</details>



The Executable and Linkable Format (ELF) is the standard binary file format for executable files, object code, shared libraries, and core dumps in Linux and other Unix-like operating systems. This document provides a technical overview of the ELF format structure, components, and how they are used in the Linux ecosystem.

## Purpose and Scope

This document covers:
- The basic structure of ELF files
- ELF headers and their components
- Sections and segments in ELF files
- The relationship between file representation and memory layout
- How ELF files are loaded and executed
- Architecture-specific variations (32-bit, 64-bit, and ARM)

For information on other executable formats, see [PE Format (Windows)](#2.2.1).

Sources: binary/elf101/elf101.pdf, binary/elf101/elf101-64.pdf, binary/elf101/elf101arm.pdf

## ELF File Structure Overview

### ELF File Layout Diagram

```mermaid
graph TD
    subgraph "ELF File Structure"
        A["ELF Header"] --> B["Program Headers Table"]
        A --> C["Section Headers Table"]
        
        B --> D["Loadable Segments"]
        D --> D1[".text Segment (code)"]
        D --> D2[".data Segment (initialized data)"]
        D --> D3[".bss Segment (uninitialized data)"]
        
        C --> E["Sections"]
        E --> E1[".text (code)"]
        E --> E2[".data (initialized data)"]
        E --> E3[".bss (uninitialized data)"]
        E --> E4[".symtab (symbol table)"]
        E --> E5[".strtab (string table)"]
        E --> E6[".dynamic (dynamic linking info)"]
        E --> E7["Other sections"]
    end
```

The ELF format consists of:

1. **ELF Header**: Contains metadata about the file, including file type, target architecture, entry point, and locations of the program and section headers tables.

2. **Program Headers Table**: Describes segments used at runtime, defining how the program should be loaded into memory.

3. **Section Headers Table**: Provides detailed information about each section in the file. Primarily used for linking and debugging.

4. **Sections and Segments**: Contain the actual program code and data. Sections are the basic organizational units and segments are collections of sections with similar attributes.

Sources: binary/elf101/p2layout.svg, binary/elf101/elf101.pdf

## ELF Header

The ELF header appears at the beginning of every ELF file and provides a "road map" describing the file's organization.

### ELF Header Structure

| Offset | Size (32-bit) | Size (64-bit) | Name | Description |
|--------|---------------|---------------|------|-------------|
| 0x00 | 4 bytes | 4 bytes | e_ident | Magic number and identification info |
| 0x10 | 2 bytes | 2 bytes | e_type | Object file type |
| 0x12 | 2 bytes | 2 bytes | e_machine | Target architecture |
| 0x14 | 4 bytes | 4 bytes | e_version | Object file version |
| 0x18 | 4 bytes | 8 bytes | e_entry | Entry point address |
| 0x1C/0x20 | 4 bytes | 8 bytes | e_phoff | Program header table offset |
| 0x20/0x28 | 4 bytes | 8 bytes | e_shoff | Section header table offset |
| 0x24/0x30 | 4 bytes | 4 bytes | e_flags | Processor-specific flags |
| 0x28/0x34 | 2 bytes | 2 bytes | e_ehsize | ELF header size |
| 0x2A/0x36 | 2 bytes | 2 bytes | e_phentsize | Program header table entry size |
| 0x2C/0x38 | 2 bytes | 2 bytes | e_phnum | Program header table entry count |
| 0x2E/0x3A | 2 bytes | 2 bytes | e_shentsize | Section header table entry size |
| 0x30/0x3C | 2 bytes | 2 bytes | e_shnum | Section header table entry count |
| 0x32/0x3E | 2 bytes | 2 bytes | e_shstrndx | Section header string table index |

### Magic Number (e_ident)

The first 16 bytes of an ELF file contain the identification bytes:
- 0x7F followed by "ELF" in ASCII (0x7F, 0x45, 0x4C, 0x46)
- File class (32-bit or 64-bit)
- Data encoding (little or big endian)
- ELF version
- OS ABI identification
- ABI version
- Padding bytes

Sources: binary/elf101/elf101.pdf, binary/elf101/elf101-64.pdf

## Program Headers and Segments

Program headers define segments which are used at runtime when a program is loaded into memory by the operating system.

### Program Header Structure

```mermaid
graph LR
    subgraph "Program Header"
        A["p_type (Segment Type)"] --> |"Specifies how to interpret"| B["p_offset (File Offset)"]
        B --> C["p_vaddr (Virtual Address)"]
        C --> D["p_paddr (Physical Address)"]
        D --> E["p_filesz (Size in File)"]
        E --> F["p_memsz (Size in Memory)"]
        F --> G["p_flags (Segment Flags)"]
        G --> H["p_align (Alignment)"]
    end
```

Common segment types include:

- **PT_LOAD**: Loadable segment, mapped into memory
- **PT_DYNAMIC**: Dynamic linking information
- **PT_INTERP**: Location and size of interpreter path
- **PT_NOTE**: Location of auxiliary information
- **PT_PHDR**: Location and size of program headers table

### Memory Layout vs File Layout

```mermaid
graph LR
    subgraph "File Layout"
        F_ELF["ELF Header"]
        F_PH["Program Headers"]
        F_TEXT[".text section"]
        F_DATA[".data section"]
        F_BSS[".bss section (size only)"]
        F_SHT["Section Headers Table"]
        
        F_ELF --> F_PH --> F_TEXT --> F_DATA --> F_BSS --> F_SHT
    end

    subgraph "Memory Layout"
        M_TEXT[".text segment"]
        M_DATA[".data segment"]
        M_BSS[".bss segment (zeroed)"]
        
        M_TEXT --> M_DATA --> M_BSS
    end
```

Key points about segments:
- Segments are the view of the executable used by the OS loader
- Multiple sections may be merged into a single segment
- The `.bss` section doesn't occupy space in the file but is allocated and zeroed in memory
- Segments have memory permissions (read, write, execute)

Sources: binary/elf101/p2layout.svg, binary/elf101/elf101.pdf

## Section Headers and Sections

Sections contain the actual program data and are primarily used during linking and relocation.

### Section Header Structure

| Offset | Size (32-bit/64-bit) | Name | Description |
|--------|----------------------|------|-------------|
| 0x00 | 4 bytes | sh_name | Section name (index into string table) |
| 0x04 | 4 bytes | sh_type | Section type |
| 0x08 | 4/8 bytes | sh_flags | Section attributes |
| 0x0C/0x10 | 4/8 bytes | sh_addr | Virtual address in memory |
| 0x10/0x18 | 4/8 bytes | sh_offset | Offset in file |
| 0x14/0x20 | 4/8 bytes | sh_size | Section size |
| 0x18/0x28 | 4 bytes | sh_link | Link to another section |
| 0x1C/0x2C | 4 bytes | sh_info | Additional information |
| 0x20/0x30 | 4/8 bytes | sh_addralign | Address alignment |
| 0x24/0x38 | 4/8 bytes | sh_entsize | Entry size if section holds table |

### Common Sections in ELF Files

```mermaid
graph TD
    subgraph "Common ELF Sections"
        S1[".text"] --> |"Contains"| S1D["Executable code"]
        S2[".data"] --> |"Contains"| S2D["Initialized data"]
        S3[".bss"] --> |"Contains"| S3D["Uninitialized data (zeroed at runtime)"]
        S4[".rodata"] --> |"Contains"| S4D["Read-only data (constants)"]
        S5[".symtab"] --> |"Contains"| S5D["Symbol table"]
        S6[".strtab"] --> |"Contains"| S6D["String table"]
        S7[".dynamic"] --> |"Contains"| S7D["Dynamic linking information"]
        S8[".rel.text/.rela.text"] --> |"Contains"| S8D["Relocation entries for .text"]
        S9[".rel.data/.rela.data"] --> |"Contains"| S9D["Relocation entries for .data"]
        S10[".debug"] --> |"Contains"| S10D["Debugging information"]
    end
```

Key section types:
- **SHT_PROGBITS**: Program data with specific semantics
- **SHT_SYMTAB/SHT_DYNSYM**: Symbol tables
- **SHT_STRTAB**: String tables
- **SHT_RELA/SHT_REL**: Relocation entries
- **SHT_NOBITS**: Section that doesn't occupy file space (like .bss)
- **SHT_DYNAMIC**: Dynamic linking information

Sources: binary/elf101/p3desc.svg, binary/elf101/elf101.pdf

## Symbol Tables and Relocation

Symbol tables are crucial for linking and dynamic loading, providing a mapping between symbol names and their addresses.

### Symbol Table Entry

```mermaid
graph TD
    subgraph "Symbol Table Entry Structure"
        A["st_name (Symbol Name Index)"] --> |"Points to"| B["String in .strtab"]
        C["st_value (Symbol Value)"] --> |"Usually"| D["Memory address"]
        E["st_size (Symbol Size)"] 
        F["st_info (Type and Binding)"] --> |"Defines"| G["Symbol Type (Object, Function, etc)"]
        F --> |"Defines"| H["Symbol Binding (Local, Global, Weak)"]
        I["st_other (Symbol Visibility)"]
        J["st_shndx (Section Index)"] --> |"Identifies"| K["Section containing the symbol"]
    end
```

### Relocation Process

```mermaid
sequenceDiagram
    participant Linker
    participant ObjectFile
    participant Symbol
    participant RelocSection
    
    Linker->>ObjectFile: Read object file
    ObjectFile->>RelocSection: Find relocation entries
    loop For each relocation
        RelocSection->>Symbol: Look up symbol
        Symbol->>Linker: Return symbol value
        Linker->>ObjectFile: Apply relocation formula
        Note over Linker,ObjectFile: Patch address or offset
    end
    Linker->>ObjectFile: Write updated addresses
```

Types of relocations:
- **Static relocation**: Performed during linking
- **Dynamic relocation**: Performed at load time or runtime

Sources: binary/elf101/p3desc.svg, binary/elf101/p4extra.svg, binary/elf101/elf101.pdf

## ELF Loading and Execution

### ELF Loading Process

```mermaid
sequenceDiagram
    participant Kernel
    participant Executable
    participant Interpreter
    participant Memory
    
    Kernel->>Executable: Parse ELF header
    Kernel->>Executable: Read program headers
    
    alt Has PT_INTERP segment
        Kernel->>Interpreter: Load dynamic linker
        Interpreter->>Executable: Take control
        Interpreter->>Executable: Map PT_LOAD segments
        Interpreter->>Executable: Perform relocations
        Interpreter->>Executable: Initialize
        Interpreter->>Executable: Jump to entry point
    else Static executable
        Kernel->>Executable: Map PT_LOAD segments
        Kernel->>Memory: Zero .bss sections
        Kernel->>Executable: Jump to entry point
    end
```

Key points about loading:
1. The kernel reads the ELF header to identify the file
2. Program headers are read to determine memory layout
3. Loadable segments are mapped to memory
4. For dynamically linked executables, the dynamic linker (interpreter) is loaded
5. The dynamic linker resolves symbol references
6. Control is transferred to the entry point address

Sources: binary/elf101/p4extra.svg, binary/elf101/elf101.pdf

## Architecture-Specific Variations

### 32-bit vs 64-bit ELF Differences

The main differences between 32-bit and 64-bit ELF formats:

1. **Size of fields**: Address and offset fields are 4 bytes in 32-bit ELF and 8 bytes in 64-bit ELF
2. **Alignment requirements**: 64-bit ELF typically has stricter alignment requirements
3. **ELF header size**: Larger in 64-bit due to expanded fields
4. **Symbol table entries**: Different sizes and slightly different layouts

The 64-bit ELF header format extends the 32-bit format to accommodate larger address spaces.

### ARM Architecture Specific Features

ARM ELF files have specific characteristics:

1. **e_machine**: Set to EM_ARM (40) for 32-bit ARM or EM_AARCH64 (183) for 64-bit ARM
2. **e_flags**: Contains ARM-specific flags:
   - Instruction set flags (ARM, Thumb, etc.)
   - ABI version
   - Float point ABI information
3. **Section alignment**: May differ based on ARM architecture requirements
4. **PLT and GOT**: Structured differently from x86 architectures
5. **Special sections**: May include ARM-specific sections for exception handling, unwind information, etc.

Sources: binary/elf101/64.svg, binary/elf101/arm.svg, binary/elf101/elf101-64.pdf, binary/elf101/elf101arm.pdf

## Tools for Working with ELF Files

Several command-line tools are available for analyzing and manipulating ELF files:

### Analysis Tools

| Tool | Purpose | Common Usage |
|------|---------|-------------|
| `readelf` | Display information about ELF files | `readelf -h binary` to show ELF header |
| `objdump` | Display information from object files | `objdump -d binary` to disassemble |
| `nm` | List symbols from object files | `nm binary` to show symbol table entries |
| `eu-elfclassify` | Determine file type and attributes | `eu-elfclassify binary` |
| `ldd` | Print shared library dependencies | `ldd binary` to show required libraries |

### Manipulation Tools

| Tool | Purpose | Common Usage |
|------|---------|-------------|
| `objcopy` | Copy and translate object files | `objcopy --strip-debug binary output` |
| `strip` | Discard symbols from object files | `strip --strip-all binary` |
| `patchelf` | Modify ELF files | `patchelf --set-interpreter path binary` |
| `chrpath` | Change the rpath in ELF files | `chrpath -r new_path binary` |
| `elfedit` | Update ELF header | `elfedit --output-mach binary` |

Sources: binary/elf101/p4extra.svg, binary/elf101/elf101.pdf

## Conclusion

The ELF format provides a flexible, extensible standard for executable files in Linux systems. Understanding its structure is essential for developers working on compilers, loaders, debuggers, and other tools that interact with binaries. The format's separation between linkable view (sections) and executable view (segments) allows it to efficiently serve both the linking and loading processes with a single file format.

Sources: binary/elf101/elf101.pdf, binary/elf101/p4extra.svg

---

