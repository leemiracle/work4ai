<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rizin · page 6 File Format Support · fetched 2026-11-16 -->

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/bin/bfile.c](librz/bin/bfile.c)
- [librz/bin/bin.c](librz/bin/bin.c)
- [librz/bin/bobj.c](librz/bin/bobj.c)
- [librz/bin/bobj_process.c](librz/bin/bobj_process.c)
- [librz/bin/format/elf/elf.c](librz/bin/format/elf/elf.c)
- [librz/bin/format/elf/elf.h](librz/bin/format/elf/elf.h)
- [librz/bin/format/elf/elf_dynamic.c](librz/bin/format/elf/elf_dynamic.c)
- [librz/bin/format/elf/elf_info.c](librz/bin/format/elf/elf_info.c)
- [librz/bin/format/elf/elf_misc.c](librz/bin/format/elf/elf_misc.c)
- [librz/bin/format/elf/elf_notes.c](librz/bin/format/elf/elf_notes.c)
- [librz/bin/format/elf/elf_relocs.c](librz/bin/format/elf/elf_relocs.c)
- [librz/bin/format/elf/elf_sections.c](librz/bin/format/elf/elf_sections.c)
- [librz/bin/format/elf/elf_segments.c](librz/bin/format/elf/elf_segments.c)
- [librz/bin/format/elf/elf_strtab.c](librz/bin/format/elf/elf_strtab.c)
- [librz/bin/format/elf/elf_symbols.c](librz/bin/format/elf/elf_symbols.c)
- [librz/bin/i/private.h](librz/bin/i/private.h)
- [librz/bin/meson.build](librz/bin/meson.build)
- [librz/bin/p/bin_elf.inc](librz/bin/p/bin_elf.inc)
- [librz/core/cbin.c](librz/core/cbin.c)
- [librz/core/cfile.c](librz/core/cfile.c)
- [librz/core/cmd/cmd_open.c](librz/core/cmd/cmd_open.c)
- [librz/core/cmd_descs/cmd_open.yaml](librz/core/cmd_descs/cmd_open.yaml)
- [librz/include/rz_bin.h](librz/include/rz_bin.h)
- [librz/main/rz-bin.c](librz/main/rz-bin.c)
- [test/db/cmd/cmd_i](test/db/cmd/cmd_i)
- [test/db/formats/elf/elf-relarm](test/db/formats/elf/elf-relarm)
- [test/db/formats/elf/elf-relro](test/db/formats/elf/elf-relro)
- [test/db/formats/elf/reloc](test/db/formats/elf/reloc)
- [test/db/tools/rz_bin](test/db/tools/rz_bin)

</details>



This page provides an overview of the file format support system in Rizin. It explains how Rizin loads, parses, and extracts information from various binary file formats through its plugin-based architecture. For information about memory mapping, see [Maps](#5).

## Overview of Binary Format Support

Rizin supports a wide range of binary file formats through its modular plugin architecture. The binary analysis subsystem (`RzBin`) manages the loading and parsing of binary files, with specialized plugins handling specific file formats.

```mermaid
graph TD
    RzBin["RzBin"] -->|"loads"| RzBinFile["RzBinFile"]
    RzBinFile -->|"parsed as"| RzBinObject["RzBinObject"]
    RzBin -->|"uses"| Plugins["Binary Format Plugins"]
    RzBin -->|"uses"| XtrPlugins["Extractor Plugins"]
    
    Plugins -->|"implements"| ELF["ELF Plugin"]
    Plugins -->|"implements"| PE["PE Plugin"]
    Plugins -->|"implements"| Mach0["Mach-O Plugin"]
    Plugins -->|"implements"| Others["Other Format Plugins"]
    
    XtrPlugins -->|"implements"| FatMach0["Fat Mach-O Extractor"]
    XtrPlugins -->|"implements"| Sep64["SEP64 Extractor"]
    
    RzBinObject -->|"contains"| Sections["Sections"]
    RzBinObject -->|"contains"| Symbols["Symbols"]
    RzBinObject -->|"contains"| Imports["Imports"]
    RzBinObject -->|"contains"| Relocs["Relocations"]
    RzBinObject -->|"contains"| Strings["Strings"]
```

Sources: [librz/bin/bin.c](), [librz/include/rz_bin.h](), [librz/bin/bobj.c]()

## Supported File Formats

Rizin supports a comprehensive list of binary file formats through dedicated plugins. Each format listed below has a specialized plugin that implements the `RzBinPlugin` interface.

### Executable and Binary Formats

| Category | Formats |
|----------|---------|
| Executable | ELF, PE, Mach-O, NE, LE, MZ, XBE, NRO, NSO |
| Object | COFF, OMF |
| Virtual Machines | Java Class, DEX, WASM, Luac |
| Gaming | NES, N64, GameBoy, GameBoy Advance, Nintendo DS, Nintendo 3DS |
| Special | BIOS, Bootimg, MDMP, QNX, Symbol files |
| Archive | FatMach0 (Universal Binary), Sep64 |

Sources: [librz/bin/meson.build:1-55]()

## Binary Format Plugin Architecture

Binary format plugins implement the `RzBinPlugin` interface, which defines methods for loading, checking, and extracting information from binary files.

```mermaid
classDiagram
    class RzBinPlugin {
        +char* name
        +char* desc
        +char* license
        +bool load_buffer(RzBinFile* bf, RzBinObject* obj, RzBuffer* buf, Sdb* sdb)
        +bool check_buffer(RzBuffer* buf)
        +ut64 baddr(RzBinFile* bf)
        +RzPVector* sections(RzBinFile* bf)
        +RzPVector* symbols(RzBinFile* bf)
        +RzPVector* imports(RzBinFile* bf)
        +RzPVector* relocs(RzBinFile* bf)
        +RzPVector* entries(RzBinFile* bf)
        +RzBinInfo* info(RzBinFile* bf)
    }

    class ELFPlugin {
        implements RzBinPlugin
    }

    class PEPlugin {
        implements RzBinPlugin
    }

    class Mach0Plugin {
        implements RzBinPlugin
    }
```

Sources: [librz/include/rz_bin.h:469-518]()

## Binary Loading Process

When a file is opened in Rizin, the binary loading process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant RzCore as "RzCore"
    participant RzBin as "RzBin"
    participant BinPlugins as "Binary Plugins"
    participant XtrPlugins as "Extractor Plugins"
    
    User->>RzCore: Open file
    RzCore->>RzBin: rz_bin_open()
    RzBin->>RzBin: Create RzBinFile
    RzBin->>XtrPlugins: Check for container format
    
    alt File is a container format
        XtrPlugins-->>RzBin: Extract contents
        RzBin->>BinPlugins: Process each extracted file
    else Direct binary format
        RzBin->>BinPlugins: Find matching plugin
        BinPlugins->>BinPlugins: check_buffer()
        BinPlugins->>BinPlugins: load_buffer()
        BinPlugins-->>RzBin: Create RzBinObject
    end
    
    RzBin->>RzBin: Parse sections, symbols, etc.
    RzBin-->>RzCore: Return loaded file info
    RzCore-->>User: Display file information
```

Sources: [librz/bin/bin.c:221-234](), [librz/bin/bin.c:258-303](), [librz/bin/bfile.c:11-61]()

## Address Spaces

Binary files often have multiple address spaces, which Rizin handles through address translation:

```mermaid
graph LR
    File["Binary File"] -->|"paddr (physical)"| FileOffset["File Offset"]
    FileOffset -->|"vaddr (virtual)"| VirtualAddress["Virtual Address"]
    VirtualAddress -->|"+ baddr (base)"| LoadedAddress["Loaded Memory Address"]
```

Key address types:
- **paddr**: Physical address (offset in the file)
- **vaddr**: Virtual address (address in the program's address space)
- **baddr**: Base address (where the program is loaded)

Sources: [librz/bin/bin.c:573-601](), [librz/core/cbin.c:54-62]()

## Binary Information Extraction

Rizin extracts various types of information from binary files:

### Sections and Segments

Sections represent distinct parts of a binary file, like code (.text), data (.data), etc. Segments define how these sections map into memory.

```c
typedef struct rz_bin_section_t {
    char *name;
    ut64 size;
    ut64 vsize;
    ut64 vaddr;
    ut64 paddr;
    ut32 perm;
    // ...
} RzBinSection;
```

Sources: [librz/include/rz_bin.h:592-614](), [librz/core/cbin.c:959-965]()

### Symbols and Imports

Symbols represent functions, variables, and other named entities in a binary. Imports are external symbols that the binary needs to resolve.

```c
typedef struct rz_bin_symbol_t {
    char *name;
    char *dname;  // Demangled name
    ut64 vaddr;
    ut64 paddr;
    ut32 size;
    bool is_imported;
    // ...
} RzBinSymbol;

typedef struct rz_bin_import_t {
    char *name;
    char *libname;
    const char *bind;
    const char *type;
    // ...
} RzBinImport;
```

Sources: [librz/include/rz_bin.h:650-681](), [librz/include/rz_bin.h:681-691]()

### Relocations

Relocations are references that need to be updated when the binary is loaded at a different address than its preferred load address.

```c
typedef struct rz_bin_reloc_t {
    RzBinRelocType type;
    RzBinSymbol *symbol;
    RzBinImport *import;
    ut64 vaddr;
    ut64 paddr;
    ut64 target_vaddr;
    // ...
} RzBinReloc;
```

Sources: [librz/include/rz_bin.h:693-715](), [librz/bin/bobj.c:53-67]()

## Case Study: ELF Format Support

The ELF (Executable and Linkable Format) support in Rizin demonstrates the comprehensive binary analysis capabilities. The ELF plugin handles:

- Header parsing (e_entry, e_phoff, e_shoff, etc.)
- Section table processing
- Symbol table analysis
- Dynamic linking information
- Relocation processing
- Architecture-specific features

The ELF plugin supports both 32-bit and 64-bit variants across multiple architectures.

```mermaid
graph TD
    ELF["ELF File"] --> Header["ELF Header"]
    ELF --> PHT["Program Header Table"]
    ELF --> SHT["Section Header Table"]
    ELF --> SymTab["Symbol Tables"]
    ELF --> RelTab["Relocation Tables"]
    ELF --> DynSec["Dynamic Section"]
    
    Header --> Info["File Information\n(Type, Arch, Entry Point)"]
    PHT --> Segments["Memory Segments\n(LOAD, DYNAMIC, etc.)"]
    SHT --> Sections["File Sections\n(.text, .data, .bss, etc.)"]
    SymTab --> Symbols["Functions and Variables"]
    RelTab --> Relocs["Address Relocations"]
    DynSec --> DynInfo["Dynamic Linking Info\n(NEEDED, SONAME, etc.)"]
```

Sources: [librz/bin/p/bin_elf.inc](), [librz/bin/format/elf/elf.c](), [librz/bin/format/elf/elf_info.c]()

## Working with Binary Files in Rizin

### Command-Line Interface

Rizin provides comprehensive commands for analyzing binary files:

- `i` - Display binary information
- `iI` - Display detailed binary information
- `iS` - List sections
- `is` - List symbols
- `ii` - List imports
- `iE` - List exports
- `ir` - List relocations

Example:

```
$ rizin /bin/ls
[0x00005850]> i
fd       3
file     /bin/ls
size     0x39558
humansz  230.3K
mode     r-x
format   elf64
iorw     false
block    0x100
type     EXEC (Executable file)
arch     x86
baddr    0x0
binsz    233816
bintype  elf
bits     64
```

Sources: [test/db/cmd/cmd_i](), [librz/main/rz-bin.c]()

### Programmatic Access

Rizin's API allows programmatic access to binary information:

```c
// Open a binary file
RzBinFile *bf = rz_bin_open(bin, file, &opt);

// Get information
RzBinInfo *info = rz_bin_get_info(bin);

// Get sections
const RzPVector *sections = rz_bin_object_get_sections(bin->cur->o);

// Get symbols
const RzPVector *symbols = rz_bin_object_get_symbols(bin->cur->o);
```

Sources: [librz/bin/bin.c:221-234](), [librz/core/cfile.c:190-226]()

## Binary Format Plugin Registration

Binary format plugins are registered with Rizin through the plugin system. The plugin registration mechanism ensures that format plugins are available to handle specific file types.

```c
RZ_API bool rz_bin_plugin_add(RzBin *bin, RZ_NONNULL RzBinPlugin *plugin) {
    // Add plugin to the hash table
    ht_sp_insert(bin->plugins, plugin->name, plugin);
    return true;
}
```

Rizin includes a comprehensive list of built-in plugins, and custom plugins can be added through the plugin API.

Sources: [librz/bin/bin.c:418-424](), [librz/bin/meson.build:1-84]()

## Conclusion

Rizin's file format support system provides a robust and extensible framework for analyzing binary files across multiple formats and architectures. The plugin-based architecture allows for easy addition of new formats, and the comprehensive API enables both interactive and programmatic analysis of binary files.

The integration of binary analysis with other Rizin components creates a powerful platform for reverse engineering, vulnerability analysis, and binary exploration.

Sources: [librz/include/rz_bin.h](), [librz/bin/bin.c](), [librz/bin/bobj.c]()

---

