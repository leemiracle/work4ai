<!-- source: DeepWiki mcp.deepwiki.com · repo mentebinaria/readpe · page 3 libpe Library · fetched 2026-11-16 -->

# libpe Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [doc/manual/en_us/pev.docbook](doc/manual/en_us/pev.docbook)
- [include/common.h](include/common.h)
- [lib/libpe/Makefile](lib/libpe/Makefile)
- [lib/libpe/include/libpe/hdr_coff.h](lib/libpe/include/libpe/hdr_coff.h)
- [lib/libpe/include/libpe/hdr_optional.h](lib/libpe/include/libpe/hdr_optional.h)
- [lib/libpe/include/libpe/pe.h](lib/libpe/include/libpe/pe.h)
- [lib/libpe/include/libpe/sections.h](lib/libpe/include/libpe/sections.h)
- [lib/libpe/pe.c](lib/libpe/pe.c)
- [pev.spec](pev.spec)

</details>



libpe is the foundational PE (Portable Executable) parsing library that provides the core functionality for all analysis tools in the readpe toolkit. It handles file loading, memory mapping, PE structure parsing, and address translation operations. All command-line tools in the toolkit depend on libpe for PE file access and manipulation.

For information about the specific analysis tools that use libpe, see [Core PE Analysis Tools](#2). For build system details, see [Build System](#4).

## Core Library Architecture

libpe employs a context-based architecture centered around the `pe_ctx_t` structure, which maintains all state related to a loaded PE file. The library uses memory mapping for efficient file access and provides a comprehensive API for PE structure navigation.

### Context Management Flow

```mermaid
graph TD
    A["pe_load_file()"] --> B["pe_ctx_t Context"]
    B --> C["Memory Mapping (mmap)"]
    C --> D["pe_parse()"]
    D --> E["PE Structure Population"]
    E --> F["Analysis Operations"]
    F --> G["pe_unload()"]
    
    B --> H["File Metadata"]
    B --> I["Cached Data"]
    
    H --> J["map_addr"]
    H --> K["map_size"]
    H --> L["map_end"]
    
    I --> M["imports"]
    I --> N["exports"] 
    I --> O["hash_headers"]
    I --> P["resources"]
```

**Sources**: [lib/libpe/pe.c:43-128](), [lib/libpe/include/libpe/pe.h:75-80]()

### PE Structure Hierarchy

```mermaid
graph TD
    A["pe_ctx_t"] --> B["pe.dos_hdr (IMAGE_DOS_HEADER*)"]
    A --> C["pe.coff_hdr (IMAGE_COFF_HEADER*)"]
    A --> D["pe.optional_hdr (IMAGE_OPTIONAL_HEADER)"]
    A --> E["pe.directories (IMAGE_DATA_DIRECTORY**)"]
    A --> F["pe.sections (IMAGE_SECTION_HEADER**)"]
    
    D --> G["optional_hdr._32 (PE32)"]
    D --> H["optional_hdr._64 (PE32+)"]
    D --> I["optional_hdr._rom (ROM)"]
    
    E --> J["IMAGE_DIRECTORY_ENTRY_IMPORT"]
    E --> K["IMAGE_DIRECTORY_ENTRY_EXPORT"]
    E --> L["IMAGE_DIRECTORY_ENTRY_RESOURCE"]
    E --> M["IMAGE_DIRECTORY_ENTRY_DEBUG"]
    
    F --> N["Section[0]"]
    F --> O["Section[1]"]
    F --> P["Section[n]"]
```

**Sources**: [lib/libpe/include/libpe/context.h](), [lib/libpe/pe.c:171-331]()

## File Loading and Memory Management

libpe uses memory mapping (`mmap`) for efficient file access, supporting both read-only and read-write modes through the `pe_options_e` configuration. The loading process validates file types and establishes memory-safe access patterns.

### Loading Options and File Types

| Option | Purpose | Memory Protection |
|--------|---------|------------------|
| `LIBPE_OPT_NOCLOSE_FD` | Keep file descriptor open | Maintains `FILE*` stream |
| `LIBPE_OPT_OPEN_RW` | Read-write access | `PROT_READ\|PROT_WRITE` |
| Default | Read-only access | `PROT_READ` |

### File Type Detection

```mermaid
graph LR
    A["File Input"] --> B["pe_load_file_ext()"]
    B --> C{"DOS Header Check"}
    C -->|"e_magic == MAGIC_MZ"| D["PE Executable"]
    C -->|"Machine Type Valid"| E["Object/ROM File"]
    C -->|"Invalid"| F["LIBPE_E_NOT_A_PE_FILE"]
    
    D --> G["Signature Check"]
    G --> H["SIGNATURE_PE"]
    G --> I["SIGNATURE_PL"]
    G --> J["SIGNATURE_PX"]
    
    E --> K["COFF Object"]
    E --> L["ROM Image"]
```

**Sources**: [lib/libpe/pe.c:47-127](), [lib/libpe/pe.c:171-200](), [lib/libpe/include/libpe/pe.h:64-66]()

## PE Structure Parsing

The `pe_parse()` function implements the core PE parsing logic, handling multiple PE variants including PE32, PE32+, ROM images, and COFF object files. It populates the context structure with parsed headers and validates file integrity.

### Header Parsing Sequence

```mermaid
graph TD
    A["pe_parse()"] --> B["DOS Header Validation"]
    B --> C["Signature Detection"]
    C --> D["COFF Header Parsing"]
    D --> E["Optional Header Type"]
    
    E --> F["MAGIC_PE32 (0x10b)"]
    E --> G["MAGIC_PE64 (0x20b)"]
    E --> H["MAGIC_ROM (0x107)"]
    
    F --> I["IMAGE_OPTIONAL_HEADER_32"]
    G --> J["IMAGE_OPTIONAL_HEADER_64"]
    H --> K["IMAGE_ROM_OPTIONAL_HEADER"]
    
    I --> L["Directory Parsing"]
    J --> L
    K --> L
    
    L --> M["Section Headers"]
    M --> N["Symbol Table"]
    N --> O["String Table"]
```

### Address Translation Functions

| Function | Purpose | Direction |
|----------|---------|-----------|
| `pe_rva2ofs()` | Convert RVA to file offset | Virtual → Physical |
| `pe_ofs2rva()` | Convert file offset to RVA | Physical → Virtual |
| `pe_rva2section()` | Find section containing RVA | RVA → Section |

**Sources**: [lib/libpe/pe.c:171-331](), [lib/libpe/pe.c:387-456](), [lib/libpe/include/libpe/hdr_optional.h:132-136]()

## File Format Support Matrix

libpe supports multiple PE-related file formats with comprehensive validation and parsing capabilities for each variant.

### Supported File Types

```mermaid
graph TB
    A["libpe File Support"] --> B["PE Executables"]
    A --> C["COFF Objects"]
    A --> D["ROM Images"]
    
    B --> E["PE32 (32-bit)"]
    B --> F["PE32+ (64-bit)"]
    
    E --> G["Windows EXE"]
    E --> H["Windows DLL"]
    
    F --> I["x64 Executables"]
    F --> J["x64 Libraries"]
    
    C --> K["Object Files (.obj)"]
    C --> L["Static Libraries"]
    
    D --> M["Embedded Systems"]
    D --> N["ROM Firmware"]
```

### Machine Type Support

libpe recognizes over 40 machine types through the `pe_machine_type_name()` function, including modern architectures like ARM64, RISC-V, and LoongArch alongside legacy platforms.

| Architecture Category | Machine Types |
|---------------------|---------------|
| x86 Family | `IMAGE_FILE_MACHINE_I386`, `IMAGE_FILE_MACHINE_AMD64` |
| ARM Family | `IMAGE_FILE_MACHINE_ARM`, `IMAGE_FILE_MACHINE_ARMV7`, `IMAGE_FILE_MACHINE_ARM64` |
| RISC-V | `IMAGE_FILE_MACHINE_RISCV32`, `IMAGE_FILE_MACHINE_RISCV64`, `IMAGE_FILE_MACHINE_RISCV128` |
| Legacy | `IMAGE_FILE_MACHINE_ALPHA`, `IMAGE_FILE_MACHINE_POWERPC`, `IMAGE_FILE_MACHINE_MIPS16` |

**Sources**: [lib/libpe/pe.c:334-381](), [lib/libpe/pe.c:525-586](), [lib/libpe/include/libpe/hdr_coff.h:31-79]()

## Cross-Platform Build System

The libpe library supports multiple Unix-like platforms through a sophisticated Makefile that handles platform-specific linking and installation procedures.

### Platform-Specific Compilation

```mermaid
graph TD
    A["Platform Detection"] --> B["PLATFORM_OS"]
    B --> C["Linux/BSD"]
    B --> D["Darwin (macOS)"]
    B --> E["CYGWIN"]
    
    C --> F["Shared Library (.so)"]
    D --> G["Dynamic Library (.dylib)"]
    E --> H["DLL (.dll)"]
    
    F --> I["-Wl,-soname,libpe.so.1"]
    G --> J["-install_name $(libdir)/libpe.$(VERSION).dylib"]
    H --> K["Direct DLL linking"]
    
    I --> L["libpe.so → libpe.so.1 → libpe.so.$(VERSION)"]
    J --> M["libpe.dylib → libpe.$(VERSION).dylib"]
    K --> N["libpe.dll"]
```

### Dependency Requirements

| Platform | SSL Library | Additional Dependencies |
|----------|-------------|------------------------|
| Linux | `libssl-dev`, `libcrypto-dev` | Standard build tools |
| macOS | OpenSSL (Homebrew/MacPorts) | Xcode Command Line Tools |
| Windows/Cygwin | `libssl-devel` | Cygwin development packages |

**Sources**: [lib/libpe/Makefile:3-114](), [lib/libpe/Makefile:51-58](), [Makefile:1-28]()

## API Function Categories

libpe provides a comprehensive API organized into functional categories for different aspects of PE file analysis.

### Core Management Functions

```mermaid
graph LR
    A["File Operations"] --> B["pe_load_file()"]
    A --> C["pe_load_file_ext()"]
    A --> D["pe_unload()"]
    A --> E["pe_parse()"]
    
    F["Validation"] --> G["pe_is_loaded()"]
    F --> H["pe_is_pe()"]
    F --> I["pe_is_exec()"]
    F --> J["pe_is_dll()"]
    F --> K["pe_is_obj()"]
    
    L["Data Access"] --> M["pe_dos()"]
    L --> N["pe_coff()"]
    L --> O["pe_optional()"]
    L --> P["pe_sections()"]
    L --> Q["pe_directories()"]
```

### Advanced Analysis Functions

| Category | Functions | Purpose |
|----------|-----------|---------|
| Address Translation | `pe_rva2ofs()`, `pe_ofs2rva()`, `pe_rva2section()` | Virtual/physical address mapping |
| Hash Operations | `pe_get_file_hash()`, `pe_get_headers_hashes()`, `pe_imphash()` | Cryptographic fingerprinting |
| Import Analysis | `pe_imports()` | Dynamic linking information |
| Export Analysis | `pe_exports()` | Exported function enumeration |
| Resource Parsing | `pe_resources()` | Resource section analysis |

**Sources**: [lib/libpe/include/libpe/pe.h:75-141](), [lib/libpe/pe.c:334-456]()

---

