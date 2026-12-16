<!-- source: DeepWiki mcp.deepwiki.com · repo eliben/pyelftools · page 4 ELF Processing Details · fetched 2026-11-16 -->

# ELF Processing Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/elf/constants.py](elftools/elf/constants.py)
- [elftools/elf/descriptions.py](elftools/elf/descriptions.py)
- [elftools/elf/elffile.py](elftools/elf/elffile.py)
- [elftools/elf/enums.py](elftools/elf/enums.py)
- [elftools/elf/relocation.py](elftools/elf/relocation.py)
- [elftools/elf/sections.py](elftools/elf/sections.py)
- [elftools/elf/structs.py](elftools/elf/structs.py)

</details>



This document covers the core ELF file parsing and processing implementation within pyelftools. It focuses on the binary structure parsing framework, section and segment processing, and the enumeration system that enables interpretation of ELF format constants. For information about specific section types like dynamic linking and relocations, see [Dynamic Linking and Relocations](#4.2). For information about the high-level ELF API, see [ELF File Processing](#2.1).

## ELF File Parsing Architecture

The ELF processing pipeline centers around the `ELFFile` class, which orchestrates the parsing of binary ELF data into structured Python objects. The architecture follows a two-phase approach: basic structure parsing followed by advanced component creation.

```mermaid
graph TD
    ElfBinary["ELF Binary Stream"] --> ELFFile["ELFFile.__init__()"]
    ELFFile --> IdentifyFile["_identify_file()"]
    IdentifyFile --> CreateStructs["ELFStructs.create_basic_structs()"]
    CreateStructs --> ParseHeader["_parse_elf_header()"]
    ParseHeader --> AdvancedStructs["ELFStructs.create_advanced_structs()"]
    AdvancedStructs --> SectionStringTable["_get_section_header_stringtable()"]
    
    ELFFile --> NumSections["num_sections()"]
    ELFFile --> GetSection["get_section(n)"]
    ELFFile --> IterSections["iter_sections()"]
    
    GetSection --> SectionHeader["_get_section_header(n)"]
    SectionHeader --> MakeSection["_make_section(section_header)"]
    
    MakeSection --> StringTableSection["StringTableSection"]
    MakeSection --> SymbolTableSection["SymbolTableSection"] 
    MakeSection --> RelocationSection["RelocationSection"]
    MakeSection --> DynamicSection["DynamicSection"]
    MakeSection --> NoteSection["NoteSection"]
```

Sources: [elftools/elf/elffile.py:35-91]()

The `ELFFile` class implements a lazy-loading approach where sections and segments are parsed on-demand. The [elftools/elf/elffile.py:134-141]() `get_section()` method demonstrates this pattern by parsing section headers and creating appropriate section objects only when requested.

## Binary Structure Framework  

The `ELFStructs` class provides the foundation for parsing binary ELF data by defining machine-specific binary structures. It handles endianness, word size, and architecture-specific variations in ELF format.

```mermaid
graph TB
    ELFStructs["ELFStructs(little_endian, elfclass)"] --> CreateBasic["create_basic_structs()"]
    CreateBasic --> ElfTypes["Elf_byte, Elf_half, Elf_word, Elf_addr"]
    CreateBasic --> CreateEhdr["_create_ehdr()"]
    
    ELFStructs --> CreateAdvanced["create_advanced_structs(e_type, e_machine, e_osabi)"]
    CreateAdvanced --> CreatePhdr["_create_phdr()"]
    CreateAdvanced --> CreateShdr["_create_shdr()"] 
    CreateAdvanced --> CreateSym["_create_sym()"]
    CreateAdvanced --> CreateRel["_create_rel()"]
    CreateAdvanced --> CreateDyn["_create_dyn()"]
    
    CreateShdr --> ShTypeDict["sh_type_dict selection"]
    ShTypeDict --> ENUM_SH_TYPE_ARM["ENUM_SH_TYPE_ARM"]
    ShTypeDict --> ENUM_SH_TYPE_MIPS["ENUM_SH_TYPE_MIPS"]
    ShTypeDict --> ENUM_SH_TYPE_BASE["ENUM_SH_TYPE_BASE"]
```

Sources: [elftools/elf/structs.py:22-116]()

The structure creation process adapts to the target architecture through machine-specific enumerations. For example, [elftools/elf/structs.py:185-201]() shows how section header parsing selects different `sh_type` enumerations based on `e_machine` values like `EM_ARM`, `EM_MIPS`, or `EM_X86_64`.

| Structure Type | 32-bit Size | 64-bit Size | Purpose |
|---|---|---|---|
| `Elf_Ehdr` | 52 bytes | 64 bytes | ELF file header |  
| `Elf_Phdr` | 32 bytes | 56 bytes | Program header |
| `Elf_Shdr` | 40 bytes | 64 bytes | Section header |
| `Elf_Sym` | 16 bytes | 24 bytes | Symbol table entry |

## Section Processing Framework

Section processing uses a factory pattern where the `_make_section()` method creates specialized section objects based on section type. Each section class inherits from the base `Section` class and provides type-specific functionality.

```mermaid
graph TD
    SectionHeader["Section Header"] --> MakeSection["_make_section(header)"]
    MakeSection --> GetSectionName["_get_section_name(header)"]
    GetSectionName --> SectionType["section_header['sh_type']"]
    
    SectionType --> SHT_STRTAB["SHT_STRTAB"] 
    SectionType --> SHT_SYMTAB["SHT_SYMTAB"]
    SectionType --> SHT_REL["SHT_REL/SHT_RELA"]
    SectionType --> SHT_DYNAMIC["SHT_DYNAMIC"]
    SectionType --> SHT_NOTE["SHT_NOTE"]
    SectionType --> SHT_HASH["SHT_HASH"]
    
    SHT_STRTAB --> StringTableSection["StringTableSection"]
    SHT_SYMTAB --> SymbolTableSection["SymbolTableSection"]
    SHT_REL --> RelocationSection["RelocationSection"]
    SHT_DYNAMIC --> DynamicSection["DynamicSection"]  
    SHT_NOTE --> NoteSection["NoteSection"]
    SHT_HASH --> ELFHashSection["ELFHashSection"]
    
    SymbolTableSection --> StringTable["linked StringTableSection"]
    RelocationSection --> SymbolTable2["linked SymbolTableSection"]
```

Sources: [elftools/elf/elffile.py:702-743](), [elftools/elf/sections.py:18-127]()

The base `Section` class [elftools/elf/sections.py:18-127]() provides common functionality including compressed section handling via the `SHF_COMPRESSED` flag and decompression using zlib for `ELFCOMPRESS_ZLIB` sections.

### Section Type Mapping

The section creation process maps ELF section types to Python classes:

```python
# From elftools/elf/elffile.py:708-743
if sectype == 'SHT_STRTAB':
    return StringTableSection(section_header, name, self)
elif sectype in ('SHT_SYMTAB', 'SHT_DYNSYM', 'SHT_SUNW_LDYNSYM'):
    return self._make_symbol_table_section(section_header, name)
elif sectype in ('SHT_REL', 'SHT_RELA'):
    return RelocationSection(section_header, name, self)
elif sectype == 'SHT_DYNAMIC':
    return DynamicSection(section_header, name, self)
```

Sources: [elftools/elf/elffile.py:708-743]()

## Enumeration and Constant System

The enumeration system provides symbolic names for ELF format constants and enables architecture-specific value interpretation. Constants are organized into dictionaries that map symbolic names to numeric values.

```mermaid
graph LR
    ELF_Constants["ELF Format Constants"] --> ENUM_E_MACHINE["ENUM_E_MACHINE"]
    ELF_Constants --> ENUM_SH_TYPE_BASE["ENUM_SH_TYPE_BASE"]  
    ELF_Constants --> ENUM_P_TYPE_BASE["ENUM_P_TYPE_BASE"]
    ELF_Constants --> ENUM_ST_INFO_TYPE["ENUM_ST_INFO_TYPE"]
    
    ENUM_SH_TYPE_BASE --> MergeDicts["merge_dicts()"]
    ENUM_SH_TYPE_ARM["ENUM_SH_TYPE_ARM"] --> MergeDicts
    ENUM_SH_TYPE_MIPS["ENUM_SH_TYPE_MIPS"] --> MergeDicts  
    ENUM_SH_TYPE_AMD64["ENUM_SH_TYPE_AMD64"] --> MergeDicts
    
    MergeDicts --> ArchSpecific["Architecture-Specific Enums"]
    
    ENUM_E_MACHINE --> EM_ARM["EM_ARM=40"]
    ENUM_E_MACHINE --> EM_X86_64["EM_X86_64=62"]  
    ENUM_E_MACHINE --> EM_MIPS["EM_MIPS=8"]
    ENUM_E_MACHINE --> EM_AARCH64["EM_AARCH64=183"]
```

Sources: [elftools/elf/enums.py:74-273](), [elftools/elf/enums.py:275-379]()

### Machine-Specific Enumeration Handling

Different architectures require different interpretations of ELF fields. The enumeration system handles this through architecture-specific enum dictionaries:

| Architecture | Section Types | Program Types | Relocation Types |
|---|---|---|---|
| ARM | `ENUM_SH_TYPE_ARM` | `ENUM_P_TYPE_ARM` | `ENUM_RELOC_TYPE_ARM` |
| x86-64 | `ENUM_SH_TYPE_AMD64` | `ENUM_P_TYPE_BASE` | `ENUM_RELOC_TYPE_x64` |
| MIPS | `ENUM_SH_TYPE_MIPS` | `ENUM_P_TYPE_MIPS` | `ENUM_RELOC_TYPE_MIPS` |
| AArch64 | `ENUM_SH_TYPE_AARCH64` | `ENUM_P_TYPE_AARCH64` | `ENUM_RELOC_TYPE_AARCH64` |

Sources: [elftools/elf/enums.py:321-379](), [elftools/elf/enums.py:418-436]()

## Description System Integration

The description system in [elftools/elf/descriptions.py]() converts numeric ELF values to human-readable strings. It works in conjunction with the enumeration system to provide meaningful output for tools like `readelf.py`.

```mermaid
graph TD
    NumericValue["Numeric ELF Value"] --> DescribeFunction["describe_*() functions"]
    DescribeFunction --> DESCR_Dict["_DESCR_* dictionaries"]
    DESCR_Dict --> HumanReadable["Human-readable string"]
    
    ENUM_Dict["ENUM_* dictionaries"] --> ReverseDict["_reverse_dict()"]
    ReverseDict --> DESCR_Dict
    
    ELFFile["ELFFile.get_machine_arch()"] --> ArchSpecific["Architecture-specific descriptions"]
    ArchSpecific --> describe_reloc_type["describe_reloc_type()"]
    ArchSpecific --> DESCR_RELOC_TYPE_ARM["_DESCR_RELOC_TYPE_ARM"]
    ArchSpecific --> DESCR_RELOC_TYPE_x64["_DESCR_RELOC_TYPE_x64"]
```

Sources: [elftools/elf/descriptions.py:142-163](), [elftools/elf/descriptions.py:689-713]()

The description system automatically generates reverse mappings from enumerations using the `_reverse_dict()` helper function [elftools/elf/descriptions.py:689-703](), ensuring consistency between numeric values and their symbolic representations.

## Error Handling and Validation

ELF processing includes extensive validation through the `elf_assert()` function and custom exception types. The validation ensures data integrity and provides meaningful error messages for malformed ELF files.

```python
# Example validation patterns from the codebase
elf_assert(self['sh_entsize'] > 0, 'Expected entry size > 0')
elf_assert(magic == b'\x7fELF', 'Magic number does not match')  
elf_assert(header['sh_type'] in ('SHT_REL', 'SHT_RELA'), 'Unknown relocation type')
```

Sources: [elftools/elf/sections.py:174-177](), [elftools/elf/elffile.py:632](), [elftools/elf/relocation.py:104-105]()

This comprehensive validation system ensures robust parsing of ELF files while providing clear diagnostic information when parsing fails.

---

