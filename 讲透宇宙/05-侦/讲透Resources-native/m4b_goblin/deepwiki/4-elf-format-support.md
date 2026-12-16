<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/goblin · page 4 ELF Format Support · fetched 2026-11-16 -->

# ELF Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/elf/mod.rs](src/elf/mod.rs)

</details>



This document covers goblin's comprehensive support for parsing ELF (Executable and Linkable Format) files, which is the most complex and feature-rich binary format supported by the library. ELF format support includes parsing of executables, shared libraries, relocatable object files, and core dumps for both 32-bit and 64-bit architectures.

For specific details about ELF headers and file structure, see [ELF Headers and Structure](#4.1). For symbol tables and program headers, see [ELF Symbols and Program Headers](#4.2). For dynamic linking information, see [ELF Dynamic Linking and Relocations](#4.3). For note sections and auxiliary data, see [ELF Notes and Auxiliary Data](#4.4).

## Unified ELF Parsing Interface

The ELF module provides a unified parsing interface through the `Elf` struct that automatically handles both 32-bit and 64-bit ELF binaries. The main entry point is the `Elf::parse()` method, which performs comprehensive parsing and populates all relevant data structures.

```mermaid
graph TB
    subgraph "ELF Parsing Interface"
        parse_header["Elf::parse_header()"]
        parse_full["Elf::parse()"]
        lazy_parse["Elf::lazy_parse()"]
        
        subgraph "Core Data Structures"
            elf_struct["Elf<'a> struct"]
            header["Header"]
            program_headers["ProgramHeaders"]
            section_headers["SectionHeaders"]
            symtab["Symtab<'a>"]
            dynamic["Dynamic"]
        end
        
        subgraph "32/64-bit Headers"
            header32["header32::Header"]
            header64["header64::Header"]
        end
        
        subgraph "String Tables"
            shdr_strtab["shdr_strtab: Strtab<'a>"]
            dynstrtab["dynstrtab: Strtab<'a>"]
            strtab["strtab: Strtab<'a>"]
        end
        
        subgraph "Relocation Data"
            dynrelas["dynrelas: RelocSection<'a>"]
            dynrels["dynrels: RelocSection<'a>"]
            pltrelocs["pltrelocs: RelocSection<'a>"]
            shdr_relocs["shdr_relocs: Vec<(ShdrIdx, RelocSection<'a>)>"]
        end
    end
    
    parse_header --> header32
    parse_header --> header64
    parse_full --> elf_struct
    lazy_parse --> elf_struct
    
    elf_struct --> header
    elf_struct --> program_headers
    elf_struct --> section_headers
    elf_struct --> symtab
    elf_struct --> dynamic
    elf_struct --> shdr_strtab
    elf_struct --> dynstrtab
    elf_struct --> strtab
    elf_struct --> dynrelas
    elf_struct --> dynrels
    elf_struct --> pltrelocs
    elf_struct --> shdr_relocs
```

**ELF Parsing Architecture**

Sources: [src/elf/mod.rs:89-152](), [src/elf/mod.rs:223-415](), [src/elf/header.rs:203-297]()

## ELF Struct Components

The main `Elf` struct contains all parsed components of an ELF binary, providing a comprehensive view of the file's structure and contents.

| Component | Type | Purpose |
|-----------|------|---------|
| `header` | `Header` | ELF file header with basic metadata |
| `program_headers` | `ProgramHeaders` | Segments for runtime loading |
| `section_headers` | `SectionHeaders` | Sections for linking and debugging |
| `shdr_strtab` | `Strtab<'a>` | Section header string table |
| `dynstrtab` | `Strtab<'a>` | Dynamic string table |
| `dynsyms` | `Symtab<'a>` | Dynamic symbol table |
| `syms` | `Symtab<'a>` | Static symbol table |
| `strtab` | `Strtab<'a>` | Static string table |
| `dynamic` | `Option<Dynamic>` | Dynamic linking information |
| `dynrelas` | `RelocSection<'a>` | Dynamic relocations with addend |
| `dynrels` | `RelocSection<'a>` | Dynamic relocations without addend |
| `pltrelocs` | `RelocSection<'a>` | PLT relocation entries |
| `shdr_relocs` | `Vec<(ShdrIdx, RelocSection<'a>)>` | Section relocations by index |
| `libraries` | `Vec<&'a str>` | Dynamic library dependencies |
| `interpreter` | `Option<&'a str>` | Dynamic linker path |
| `is_64` | `bool` | Whether binary is 64-bit |
| `is_lib` | `bool` | Whether binary is shared library |
| `entry` | `u64` | Entry point address |

Sources: [src/elf/mod.rs:89-152]()

## Parsing Flow and Data Population

The parsing process follows a structured flow that builds up the `Elf` struct with all available information from the binary.

```mermaid
flowchart TD
    raw_bytes["Raw ELF Bytes"] --> parse_header["Elf::parse_header()"]
    parse_header --> header_validation["Header Validation & Magic Check"]
    
    header_validation --> parse_misc["parse_misc() - Extract basic info"]
    parse_misc --> ctx_creation["Create parsing context (Ctx)"]
    
    ctx_creation --> parse_program_headers["ProgramHeader::parse()"]
    parse_program_headers --> parse_interpreter["Extract PT_INTERP interpreter"]
    
    parse_interpreter --> parse_section_headers["SectionHeader::parse()"]
    parse_section_headers --> build_strtabs["Build string tables (get_strtab)"]
    
    build_strtabs --> parse_symbols["Parse symbol tables (SHT_SYMTAB)"]
    parse_symbols --> parse_dynamic["Dynamic::parse() - Process PT_DYNAMIC"]
    
    parse_dynamic --> extract_dynamic_info["Extract libraries, soname, rpaths"]
    extract_dynamic_info --> parse_relocations["Parse relocation sections"]
    
    parse_relocations --> parse_section_relocs["Parse section relocations (SHT_REL/SHT_RELA)"]
    parse_section_relocs --> parse_versioning["Parse version sections (symver)"]
    
    parse_versioning --> create_elf_struct["Create fully populated Elf struct"]
    
    subgraph "Context Information"
        misc_info["Misc { is_64, is_lib, entry, little_endian, ctx }"]
    end
    
    subgraph "Dynamic Information Processing"
        hash_len_calc["Calculate symbol count from hash tables"]
        reloc_sym_calc["Calculate max relocation symbol index"]
        dynsym_parse["Parse dynamic symbols with calculated count"]
    end
    
    parse_misc --> misc_info
    parse_dynamic --> hash_len_calc
    hash_len_calc --> reloc_sym_calc
    reloc_sym_calc --> dynsym_parse
    dynsym_parse --> extract_dynamic_info
```

**ELF Parsing Flow from Raw Bytes to Populated Structure**

Sources: [src/elf/mod.rs:262-415](), [src/elf/mod.rs:477-499](), [src/elf/mod.rs:426-467]()

## 32/64-bit Architecture Support

The ELF module provides transparent support for both 32-bit and 64-bit ELF binaries through a unified interface that automatically detects the architecture and uses appropriate parsing logic.

```mermaid
graph TB
    subgraph "Architecture Detection"
        ident_check["e_ident[EI_CLASS] check"]
        elfclass32["ELFCLASS32 = 1"]
        elfclass64["ELFCLASS64 = 2"]
    end
    
    subgraph "Container and Context"
        container_little["Container::Little (32-bit)"]
        container_big["Container::Big (64-bit)"]
        ctx_creation["Ctx::new(container, endianness)"]
    end
    
    subgraph "Header Types"
        header32_struct["header32::Header (u32 fields)"]
        header64_struct["header64::Header (u64 fields)"]
        unified_header["Unified Header (u64 fields)"]
    end
    
    subgraph "Size Constants"
        sizeof_ehdr_32["header32::SIZEOF_EHDR = 52"]
        sizeof_ehdr_64["header64::SIZEOF_EHDR = 64"]
    end
    
    ident_check --> elfclass32
    ident_check --> elfclass64
    
    elfclass32 --> container_little
    elfclass64 --> container_big
    
    container_little --> header32_struct
    container_big --> header64_struct
    
    header32_struct --> unified_header
    header64_struct --> unified_header
    
    container_little --> sizeof_ehdr_32
    container_big --> sizeof_ehdr_64
    
    container_little --> ctx_creation
    container_big --> ctx_creation
```

**32/64-bit Architecture Support Architecture**

The parsing logic automatically upcasts 32-bit values to 64-bit equivalents in the unified `Header` struct, ensuring consistent interfaces regardless of the underlying architecture.

Sources: [src/elf/header.rs:102-110](), [src/elf/header.rs:610-630](), [src/elf/mod.rs:477-499]()

## Feature Flag System

ELF parsing capabilities are controlled by feature flags that enable conditional compilation of specific functionality.

| Feature Flag | Dependencies | Purpose |
|--------------|--------------|---------|
| `elf32` | `alloc`, `endian_fd` | Enable 32-bit ELF support |
| `elf64` | `alloc`, `endian_fd` | Enable 64-bit ELF support |
| `endian_fd` | `alloc` | Enable foreign endianness support |
| `alloc` | - | Enable heap allocation for collections |

The unified ELF parser requires all three flags (`elf32`, `elf64`, `endian_fd`) to be enabled, controlled by the `if_sylvan!` macro:

```rust
// Lines 59-64 in src/elf/mod.rs
macro_rules! if_sylvan {
    ($($i:item)*) => ($(
        #[cfg(all(feature = "elf32", feature = "elf64", feature = "endian_fd"))]
        $i
    )*)
}
```

Sources: [src/elf/mod.rs:59-64](), [src/elf/mod.rs:66-84]()

## Note Section Iteration

The ELF parser provides specialized iterators for processing note sections, which contain auxiliary information like build IDs and ABI data.

```mermaid
graph LR
    subgraph "Note Iteration Interface"
        iter_note_headers["iter_note_headers()"]
        iter_note_sections["iter_note_sections()"]
        note_iterator["NoteIterator<'a>"]
    end
    
    subgraph "Program Header Notes"
        pt_note_search["Search for PT_NOTE in program_headers"]
        note_data_iter_ph["NoteDataIterator from p_offset/p_filesz"]
    end
    
    subgraph "Section Header Notes" 
        sht_note_search["Search for SHT_NOTE in section_headers"]
        section_name_filter["Optional section_name filtering"]
        note_data_iter_sh["NoteDataIterator from sh_offset/sh_size"]
    end
    
    iter_note_headers --> pt_note_search
    pt_note_search --> note_data_iter_ph
    note_data_iter_ph --> note_iterator
    
    iter_note_sections --> sht_note_search
    sht_note_search --> section_name_filter
    section_name_filter --> note_data_iter_sh
    note_data_iter_sh --> note_iterator
```

**Note Section Iteration Architecture**

Sources: [src/elf/mod.rs:155-217]()

## Error Handling and Validation

The ELF parser implements comprehensive error handling with validation of file structure and bounds checking.

| Validation Check | Error Type | Purpose |
|------------------|------------|---------|
| Magic number verification | `Error::BadMagic` | Ensure valid ELF file |
| Class validation | `Error::Malformed` | Validate 32/64-bit class |
| Endianness validation | `Error::Malformed` | Validate byte order |
| Size bounds checking | `Error::Malformed` | Prevent buffer overruns |
| Hash table validation | `Error::Malformed` | Validate symbol hash tables |

The parser uses the `scroll` crate's context system (`Ctx`) to handle endianness and container size consistently throughout the parsing process.

Sources: [src/elf/header.rs:333-358](), [src/elf/mod.rs:426-467](), [src/elf/mod.rs:459-467]()

---

