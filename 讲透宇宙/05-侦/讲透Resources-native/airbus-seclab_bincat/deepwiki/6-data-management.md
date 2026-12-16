<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/bincat · page 6 Data Management · fetched 2026-11-16 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/data-struct/code.mli](ocaml/src/data-struct/code.mli)
- [ocaml/src/data-struct/data.ml](ocaml/src/data-struct/data.ml)
- [ocaml/src/data-struct/data.mli](ocaml/src/data-struct/data.mli)
- [ocaml/src/data-struct/mapped_mem.ml](ocaml/src/data-struct/mapped_mem.ml)
- [ocaml/src/loaders/elf.ml](ocaml/src/loaders/elf.ml)
- [ocaml/src/loaders/elf_core.ml](ocaml/src/loaders/elf_core.ml)
- [ocaml/src/loaders/elf_coredump.ml](ocaml/src/loaders/elf_coredump.ml)
- [ocaml/src/loaders/loader.mli](ocaml/src/loaders/loader.mli)
- [ocaml/src/loaders/manual.ml](ocaml/src/loaders/manual.ml)
- [ocaml/src/loaders/raw.ml](ocaml/src/loaders/raw.ml)

</details>



## Purpose and Scope

The Data Management system in BinCAT handles the fundamental data types, memory mapping, and binary file loading that support the analysis engine. This encompasses the core data structures for representing words and addresses, the memory mapping abstraction for binary files, and the pluggable loader architecture for different binary formats.

For information about the abstract interpretation domains that operate on these data types, see [Value and Type Domains](#2.3). For details about the configuration system that controls data management behavior, see [Configuration System](#5).

## Core Data Types

BinCAT defines two fundamental data types that form the foundation of all binary analysis operations: `Word.t` for representing bit-level values and `Address.t` for representing memory addresses with region information.

### Word Data Type

The `Word` module provides arbitrary-precision integers with explicit bit-width tracking. Each word consists of a `Z.t` value (arbitrary precision integer) paired with a size in bits.

```mermaid
graph TD
    WordT["Word.t"]
    WordT --> ZValue["Z.t value"]
    WordT --> BitSize["int size"]
    
    WordT --> Operations["Word Operations"]
    Operations --> Arithmetic["add, sub"]
    Operations --> Bitwise["binary, unary"]
    Operations --> Conversion["of_int, to_int, of_string"]
    Operations --> Manipulation["truncate, size_extension"]
    
    WordT --> ByteOps["Byte Operations"]
    ByteOps --> ToBytes["to_bytes"]
    ByteOps --> FromBytes["i_to_bytes"]
```

**Word Operations and Semantics**

| Operation | Function | Description |
|-----------|----------|-------------|
| Creation | `Word.of_int`, `Word.zero`, `Word.one` | Create words from integers or constants |
| Arithmetic | `Word.add`, `Word.sub` | Arithmetic operations with size tracking |
| Bitwise | `Word.binary`, `Word.unary` | Generic bitwise operations with truncation |
| Conversion | `Word.to_string`, `Word.to_int` | String and integer conversion |
| Manipulation | `Word.truncate`, `Word.size_extension` | Bit-width manipulation |

Sources: [ocaml/src/data-struct/data.ml:20-112](), [ocaml/src/data-struct/data.mli:19-69]()

### Address Data Type with Region Management

The `Address` module extends the word concept with memory region information, supporting both global memory and dynamically allocated heap regions.

```mermaid
graph TD
    AddressT["Address.t"]
    AddressT --> Region["region"]
    AddressT --> Offset["Word.t offset"]
    
    Region --> Global["Global"]
    Region --> Heap["Heap(id, size)"]
    
    HeapMgmt["Heap Management"]
    HeapMgmt --> NewHeap["new_heap_region"]
    HeapMgmt --> GetHeap["get_heap_region"] 
    HeapMgmt --> SizeHeap["size_of_heap_region"]
    HeapMgmt --> HeapTbl["heap_tbl hashtable"]
    HeapMgmt --> HeapId["heap_id counter"]
    
    AddressOps["Address Operations"]
    AddressOps --> AddrArith["add_offset, inc, dec"]
    AddressOps --> AddrConv["of_int, to_int, of_word"]
    AddressOps --> AddrComp["compare, equal, sub"]
    AddressOps --> AddrBinary["binary, unary operations"]
```

**Address Region Types**

| Region Type | Description | Storage |
|-------------|-------------|---------|
| `Global` | Static memory regions (code, global variables) | Single global address space |
| `Heap(id, size)` | Dynamic allocations with unique IDs | Tracked in `heap_tbl` hashtable |

Sources: [ocaml/src/data-struct/data.ml:114-252](), [ocaml/src/data-struct/data.mli:71-176]()

## Memory Mapping Architecture

The memory mapping system provides a unified interface for accessing binary data regardless of the underlying file format. The `Mapped_mem` module defines the core abstractions for memory-mapped files and sections.

### Section and Memory Layout

```mermaid
graph TD
    MappedMem["Mapped_mem.t"]
    MappedMem --> Sections["section_t list"]
    MappedMem --> EntryPoint["Data.Address.t entrypoint"]
    
    SectionT["section_t"]
    SectionT --> MappedFile["mapped_file: array_t"]
    SectionT --> FileName["mapped_file_name: string"]
    SectionT --> Name["name: string"]
    SectionT --> VirtAddr["virt_addr: Data.Address.t"]
    SectionT --> VirtEnd["virt_addr_end: Data.Address.t"]
    SectionT --> VirtSize["virt_size: Z.t"]
    SectionT --> RawAddr["raw_addr: Z.t"]
    SectionT --> RawEnd["raw_addr_end: Z.t"]
    SectionT --> RawSize["raw_size: Z.t"]
    
    ArrayT["array_t"]
    ArrayT --> BigArray["Bigarray.Array1.t"]
    ArrayT --> IntUnsigned["int8_unsigned_elt"]
    ArrayT --> CLayout["c_layout"]
```

**Memory Access Functions**

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `map_file` | Memory-map a file | Creates `Bigarray` from file descriptor |
| `find_section` | Locate section containing address | Linear search through section list |
| `read` | Read byte at virtual address | Translates vaddr to file offset |
| `string_from_addr` | Read string from virtual address | Bulk read with bounds checking |

Sources: [ocaml/src/data-struct/mapped_mem.ml:23-118]()

## Binary Loader Architecture

BinCAT employs a modular loader architecture supporting multiple binary formats through a common interface. Each loader produces a `Mapped_mem.t` structure containing sections and an entry point.

### Loader Module Structure

```mermaid
graph TD
    LoaderInterface["Loader Module Interface"]
    LoaderInterface --> ElfLoader["Elf.make_mapped_mem"]
    LoaderInterface --> RawLoader["Raw.make_mapped_mem"] 
    LoaderInterface --> ManualLoader["Manual.make_mapped_mem"]
    LoaderInterface --> ElfCoredump["Elf_coredump.make_coredump_mapped_mem"]
    
    ElfLoader --> ElfCore["Elf_core.to_elf"]
    ElfLoader --> ElfReloc["Relocation Processing"]
    ElfLoader --> ElfSections["sections_from_ph"]
    
    ElfReloc --> RelocTypes["Relocation Types"]
    RelocTypes --> JumpSlot["reloc_jump_slot"]
    RelocTypes --> GlobDat["reloc_glob_dat"] 
    RelocTypes --> Relative["reloc_relative"]
    RelocTypes --> Copy["reloc_copy"]
    
    RawLoader --> SingleSection["Single Section Creation"]
    ManualLoader --> ConfigSections["Config.sections"]
    ElfCoredump --> CoreRegs["Register Extraction"]
```

**Loader Function Signatures**

| Loader | Function | Input | Output |
|--------|----------|-------|--------|
| ELF | `Elf.make_mapped_mem` | `filepath`, `entrypoint` | `Mapped_mem.t` |
| Raw | `Raw.make_mapped_mem` | `filepath`, `entrypoint` | `Mapped_mem.t` |
| Manual | `Manual.make_mapped_mem` | `filepath`, `entrypoint` | `Mapped_mem.t` |
| ELF Coredump | `Elf_coredump.make_coredump_mapped_mem` | `filepath` | `Mapped_mem.t` |

Sources: [ocaml/src/loaders/elf.ml:48-223](), [ocaml/src/loaders/raw.ml:26-45](), [ocaml/src/loaders/manual.ml:41-47](), [ocaml/src/loaders/elf_coredump.ml:28-99]()

### ELF Loader Implementation Detail

The ELF loader performs comprehensive processing including relocation handling and import table management:

```mermaid
graph TD
    ElfProcessing["ELF Processing Pipeline"]
    ElfProcessing --> ParseHeader["Parse ELF Header"]
    ElfProcessing --> ParseSections["Parse Program Headers"]
    ElfProcessing --> CreateSections["sections_from_ph"]
    ElfProcessing --> HandleRelocs["Process Relocations"]
    ElfProcessing --> BuildImports["Build Import Table"]
    
    HandleRelocs --> RelTypes["Relocation Type Dispatch"]
    RelTypes --> X86Relocs["X86: R_386_*, R_X86_64_*"]
    RelTypes --> ARMRelocs["ARM: R_ARM_*, R_AARCH64_*"]
    RelTypes --> PPCRelocs["PowerPC: R_PPC_*, R_PPC64_*"]
    
    BuildImports --> ImportTbl["Config.import_tbl"]
    BuildImports --> ImportTblRev["Config.import_tbl_rev"]
    BuildImports --> ChooseAddress["choose_address_for_import"]
    BuildImports --> PatchElf["patch_elf"]
```

**ELF Relocation Handling**

| Relocation Type | Handler Function | Purpose |
|-----------------|------------------|---------|
| `*_JUMP_SLOT` | `reloc_jump_slot` | PLT entry relocation |
| `*_GLOB_DAT` | `reloc_glob_dat` | Global data relocation |
| `*_RELATIVE` | `reloc_relative` | Base address relative |
| `*_COPY` | `reloc_copy` | Copy relocation (ignored) |

Sources: [ocaml/src/loaders/elf.ml:120-194](), [ocaml/src/loaders/elf_core.ml:708-824]()

## Data Flow Overview

The data management system orchestrates the flow from binary files to analysis-ready data structures through a well-defined pipeline:

```mermaid
graph TD
    BinaryFile["Binary File"]
    BinaryFile --> LoaderSelect["Loader Selection"]
    LoaderSelect --> ConfigFormat["Config.format"]
    
    ConfigFormat --> ELF["ELF/ELFOBJ"]
    ConfigFormat --> RAW["RAW"]
    ConfigFormat --> MANUAL["MANUAL"]
    
    ELF --> ElfMappedMem["Elf.make_mapped_mem"]
    RAW --> RawMappedMem["Raw.make_mapped_mem"]
    MANUAL --> ManualMappedMem["Manual.make_mapped_mem"]
    
    ElfMappedMem --> MappedMemT["Mapped_mem.t"]
    RawMappedMem --> MappedMemT
    ManualMappedMem --> MappedMemT
    
    MappedMemT --> CurrentMapping["current_mapping ref"]
    CurrentMapping --> MemoryRead["Memory Read Operations"]
    MemoryRead --> FindSection["find_section"]
    FindSection --> ReadByte["read byte"]
    ReadByte --> WordCreation["Data.Word.of_int"]
    
    WordCreation --> Analysis["Analysis Engine"]
```

**Data Transformation Pipeline**

| Stage | Input | Output | Key Functions |
|-------|-------|--------|---------------|
| File Mapping | File path | `array_t` | `map_file` |
| Format Parsing | `array_t` | Structured data | `to_elf`, format-specific |
| Section Creation | Structured data | `section_t list` | `sections_from_ph` |
| Memory Mapping | Sections + entry point | `Mapped_mem.t` | Loader-specific |
| Address Resolution | Virtual address | File offset | `find_section` |
| Data Access | File offset | `Word.t` | `read` |

Sources: [ocaml/src/data-struct/mapped_mem.ml:48-117](), [ocaml/src/loaders/elf.ml:61-101]()

The data management system provides the foundation for all BinCAT analysis operations by ensuring consistent, efficient access to binary data through well-defined abstractions that hide the complexity of different binary formats while preserving the semantic information needed for analysis.

---

