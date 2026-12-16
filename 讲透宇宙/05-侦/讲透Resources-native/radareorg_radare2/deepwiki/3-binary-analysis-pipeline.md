<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2 · page 3 Binary Analysis Pipeline · fetched 2026-11-16 -->

# Binary Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/bin/Makefile](libr/bin/Makefile)
- [libr/bin/bfile.c](libr/bin/bfile.c)
- [libr/bin/bin.c](libr/bin/bin.c)
- [libr/bin/blang.c](libr/bin/blang.c)
- [libr/bin/bobj.c](libr/bin/bobj.c)
- [libr/bin/demangle.c](libr/bin/demangle.c)
- [libr/bin/i/private.h](libr/bin/i/private.h)
- [libr/bin/mangling/cxx.c](libr/bin/mangling/cxx.c)
- [libr/bin/mangling/cxx2/cxx2.c](libr/bin/mangling/cxx2/cxx2.c)
- [libr/bin/mangling/cxx2/cxx2.h](libr/bin/mangling/cxx2/cxx2.h)
- [libr/bin/mangling/cxx2/dlang.c](libr/bin/mangling/cxx2/dlang.c)
- [libr/bin/mangling/cxx2/rust.c](libr/bin/mangling/cxx2/rust.c)
- [libr/bin/meson.build](libr/bin/meson.build)
- [libr/bin/p/bin_dex.c](libr/bin/p/bin_dex.c)
- [libr/core/cbin.c](libr/core/cbin.c)
- [libr/core/cmd_info.inc.c](libr/core/cmd_info.inc.c)
- [libr/include/r_bin.h](libr/include/r_bin.h)
- [libr/main/rabin2.c](libr/main/rabin2.c)
- [man/rabin2.1](man/rabin2.1)
- [test/db/cmd/cmd_i](test/db/cmd/cmd_i)
- [test/db/cmd/cmd_iz](test/db/cmd/cmd_iz)
- [test/db/formats/dwarf](test/db/formats/dwarf)
- [test/db/formats/mach0/leb128](test/db/formats/mach0/leb128)
- [test/db/formats/mangling/dlang](test/db/formats/mangling/dlang)
- [test/db/formats/mangling/mangling](test/db/formats/mangling/mangling)
- [test/db/formats/mangling/rust](test/db/formats/mangling/rust)
- [test/db/formats/mdmp](test/db/formats/mdmp)
- [test/db/formats/ne](test/db/formats/ne)
- [test/db/formats/qnx](test/db/formats/qnx)
- [test/db/json/cmd_i](test/db/json/cmd_i)
- [test/db/tools/rabin2](test/db/tools/rabin2)

</details>



## Purpose and Scope

The Binary Analysis Pipeline encompasses the complete flow of loading, parsing, and extracting information from binary files in radare2. This document covers the stages from opening a file to populating the internal data model with symbols, sections, imports, and other metadata. The pipeline is the foundation for all binary analysis operations in radare2.

For information about the command-level interaction with binaries, see [Core Framework](#2). For details about specific binary format implementations, see subsections [ELF Format Support](#3.3), [Mach-O and Apple Formats](#3.4), and [Other Binary Formats](#3.5). For the plugin architecture that enables format support, see [Binary Format Plugin Architecture](#3.2).

## Pipeline Architecture Overview

The binary analysis pipeline operates through several interconnected stages, coordinated by the `RBin` subsystem. The pipeline transforms raw file data into a structured `RBinObject` containing parsed metadata, symbols, sections, and other binary information.

**Pipeline Flow Diagram**

```mermaid
graph LR
    subgraph "Input Layer"
        FileInput["File Path"]
        BufferInput["RBuffer"]
        IOInput["RIO Descriptor"]
    end
    
    subgraph "Opening Stage"
        OpenFunc["r_bin_open()"]
        OpenIO["r_bin_open_io()"]
        OpenBuf["r_bin_open_buf()"]
    end
    
    subgraph "Detection Stage"
        XtrCheck["Extractor Check<br/>xtr->check()"]
        BinCheck["Binary Check<br/>plugin->check()"]
        FormatDetect["Format Detection"]
    end
    
    subgraph "Loading Stage"
        FileNew["r_bin_file_new_from_buffer()"]
        PluginLoad["plugin->load()"]
        ObjectCreate["RBinObject Creation"]
    end
    
    subgraph "Parsing Stage"
        HeaderParse["Header Parsing"]
        SectionParse["Section Parsing"]
        SymbolParse["Symbol Parsing"]
        ImportParse["Import Parsing"]
        RelocParse["Relocation Parsing"]
    end
    
    subgraph "Output Layer"
        BinObject["RBinObject<br/>(Populated)"]
        BinFile["RBinFile<br/>(Active)"]
    end
    
    FileInput --> OpenFunc
    IOInput --> OpenIO
    BufferInput --> OpenBuf
    
    OpenFunc --> OpenBuf
    OpenIO --> OpenBuf
    
    OpenBuf --> XtrCheck
    XtrCheck -->|"No Extraction"| BinCheck
    XtrCheck -->|"Extracted"| FileNew
    BinCheck --> FileNew
    
    FileNew --> PluginLoad
    PluginLoad --> ObjectCreate
    
    ObjectCreate --> HeaderParse
    HeaderParse --> SectionParse
    SectionParse --> SymbolParse
    SymbolParse --> ImportParse
    ImportParse --> RelocParse
    
    RelocParse --> BinObject
    BinObject --> BinFile
```

Sources: `r_bin_open` is defined in [libr/bin/bin.c:269-320](), while `RBinFile` management occurs in [libr/bin/bfile.c:784-842](). Context definitions are found in [libr/include/r_bin.h:537-567]().

## Core Data Structures

The pipeline operates on three primary data structures that form a hierarchy:

**Data Structure Hierarchy**

```mermaid
graph TB
    RBin["RBin<br/>Context & Configuration"]
    BinFile["RBinFile<br/>File Handle & Buffer"]
    BinObject["RBinObject<br/>Parsed Metadata"]
    Plugin["RBinPlugin<br/>Format Handler"]
    Buffer["RBuffer<br/>Data Source"]
    
    RBin -->|"binfiles list"| BinFile
    RBin -->|"cur pointer"| BinFile
    RBin -->|"plugins list"| Plugin
    
    BinFile -->|"bo pointer"| BinObject
    BinFile -->|"buf pointer"| Buffer
    BinFile -->|"uses"| Plugin
    
    BinObject -->|"plugin pointer"| Plugin
    BinObject -->|"contains"| Symbols["symbols_vec<br/>RVecRBinSymbol"]
    BinObject -->|"contains"| Imports["imports_vec<br/>RVecRBinImport"]
    BinObject -->|"contains"| Sections["sections_vec<br/>RVecRBinSection"]
    BinObject -->|"contains"| Relocs["relocs<br/>RRBTree"]
    BinObject -->|"contains"| Info["info<br/>RBinInfo"]
```

Sources: [libr/include/r_bin.h:389-429](), [libr/include/r_bin.h:473-504](), [libr/include/r_bin.h:537-567]().

### RBin Structure

`RBin` is the top-level context managing all binary analysis operations. It maintains configuration options, plugin registries, and a list of open binary files.

Key fields:
- `binfiles` (RList): Collection of `RBinFile` instances [libr/include/r_bin.h:541]().
- `cur` (RBinFile*): Currently active binary file [libr/include/r_bin.h:540]().
- `plugins` (RList): Registered binary format plugins [libr/include/r_bin.h:542]().
- `binxtrs` (RList): Extractor plugins for container formats [libr/include/r_bin.h:543]().
- `options` (RBinOptions): Configuration (minstrlen, maxstrlen, etc.) [libr/include/r_bin.h:553]().

Sources: [libr/include/r_bin.h:537-567]().

### RBinFile Structure

`RBinFile` represents an opened binary file with its associated buffer and parsed object. Each file has a unique ID and may contain multiple objects (e.g., from fat binaries).

Key fields:
- `buf` (RBuffer*): Data buffer [libr/include/r_bin.h:482]().
- `bo` (RBinObject*): Main parsed object [libr/include/r_bin.h:486]().
- `sdb` (Sdb*): Metadata storage [libr/include/r_bin.h:490]().

Sources: [libr/include/r_bin.h:473-504]().

### RBinObject Structure

`RBinObject` contains all parsed metadata extracted from the binary, including symbols, imports, sections, relocations, and other information.

Key fields:
- `symbols_vec` (RVecRBinSymbol): Vector of symbols [libr/include/r_bin.h:410]().
- `imports_vec` (RVecRBinImport): Vector of imports [libr/include/r_bin.h:411]().
- `sections_vec` (RVecRBinSection): Vector of sections [libr/include/r_bin.h:412]().
- `info` (RBinInfo*): Binary information (arch, bits, OS, etc.) [libr/include/r_bin.h:392]().
- `bin_obj` (void*): Format-specific internal object [libr/include/r_bin.h:425]().

Sources: [libr/include/r_bin.h:389-429]().

## Pipeline Stages

### Stage 1: File Opening and Buffer Creation

The pipeline begins by creating an `RBuffer` from various input sources. The opening functions establish the data source and prepare it for format detection.

**Opening Entry Points**

```mermaid
graph TD
    UserCode["User Code"]
    
    OpenPath["r_bin_open()<br/>file path"]
    OpenIO["r_bin_open_io()<br/>RIODesc fd"]
    OpenBuf["r_bin_open_buf()<br/>RBuffer"]
    
    CreateBuf["Buffer Creation"]
    SliceOps["Slice Operations<br/>baseaddr, loadaddr"]
    DetectStage["Format Detection"]
    
    UserCode --> OpenPath
    UserCode --> OpenIO
    UserCode --> OpenBuf
    
    OpenPath -->|"open fd"| OpenIO
    OpenIO -->|"r_buf_new_with_io()"| CreateBuf
    OpenBuf --> CreateBuf
    
    CreateBuf --> SliceOps
    SliceOps --> DetectStage
```

The `r_bin_open()` function [libr/bin/bin.c:269-320]() handles file paths by opening them through the I/O layer and delegating to buffer-based loading. The `r_bin_file_options_init()` [libr/bin/bin.c:134-141]() helper sets up the parameters for loading.

Sources: [libr/bin/bin.c:269-320](), [libr/bin/bin.c:134-141]().

### Stage 2: Format Detection

Format detection occurs in two phases: extractor detection for container formats (fat binaries, archives), followed by binary format detection.

The detection process iterates through registered plugins, calling each plugin's `check()` function until one returns true. Extractor plugins (`binxtrs`) are checked first if enabled, allowing formats like FAT Mach-O or DYLD caches to extract individual binaries before format-specific parsing. Static plugins are loaded during initialization [libr/bin/bin.c:29-32]().

Sources: [libr/bin/bin.c:29-32](), [libr/bin/bin.c:41-51]().

### Stage 3: Binary Loading and Parsing

Once the format is detected, the plugin's `load()` function is called to parse the binary structure. This stage creates the `RBinObject` and populates it with format-specific data.

The `load()` function performs format-specific parsing, typically creating an internal representation (e.g., `RBinDexObj` for DEX files) stored in `bo->bin_obj`.

For example:
- **DEX**: `getstr` [libr/bin/p/bin_dex.c:115-156]() retrieves strings using the `RBinDexObj` internal structure.
- **Mach-O**: Internal structures are mapped to the generic `RBinObject`.

Sources: [libr/bin/p/bin_dex.c:115-156](), [libr/include/r_bin.h:636-686]().

### Stage 4: Metadata Extraction

After loading, the pipeline extracts structured metadata through plugin-specific functions. Each extraction function populates a corresponding field in `RBinObject`.

**Metadata Extraction Functions**

```mermaid
graph TD
    BinObject["RBinObject"]
    
    InfoCall["plugin->info(bf)"]
    SymCall["plugin->symbols_vec(bf)"]
    ImpCall["plugin->imports_vec(bf)"]
    SecCall["plugin->sections_vec(bf)"]
    
    InfoData["bo->info<br/>RBinInfo"]
    SymData["bo->symbols_vec<br/>RVecRBinSymbol"]
    ImpData["bo->imports_vec<br/>RVecRBinImport"]
    SecData["bo->sections_vec<br/>RVecRBinSection"]
    
    BinObject --> InfoCall
    BinObject --> SymCall
    BinObject --> ImpCall
    BinObject --> SecCall
    
    InfoCall --> InfoData
    SymCall --> SymData
    ImpCall --> ImpData
    SecCall --> SecData
```

Modern plugins implement the `_vec()` variants (e.g., `symbols_vec()`) which populate the vector fields directly in `RBinObject` for better memory efficiency. Post-processing includes syncing class methods to the main symbol vector [libr/bin/bobj.c:129-160]().

Sources: [libr/include/r_bin.h:636-686](), [libr/bin/bobj.c:129-160]().

### Stage 5: Information Access

The final stage provides access to the parsed information through the RBin API and Core commands.

**Command Mapping**

| Command | Subsystem Call | Purpose |
|---------|----------------|---------|
| `i` | `r_core_bin_info()` | Binary metadata |
| `is` | `r_bin_get_symbols()` | Symbol list |
| `ii` | `r_bin_get_imports()` | Import list |
| `iS` | `r_bin_get_sections()` | Section list |
| `ie` | `r_bin_get_entries()` | Entry points |
| `iz` | `r_bin_get_strings()` | String extraction |

Sources: [libr/core/cmd_info.inc.c:143-160](), [libr/core/cbin.c:116-253]().

## Specialized Pipeline Flows

### Mach-O and Apple Formats
Mach-O parsing involves complex load command processing and Objective-C metadata extraction.
For details, see [Mach-O and Apple Formats](#3.4).

### ELF Format Support
ELF parsing handles section headers, program headers, and dynamic relocations.
For details, see [ELF Format Support](#3.3).

### String Extraction Pipeline
String extraction can operate in two modes:
1. **Plugin mode**: Uses format-specific string sections.
2. **Raw mode**: Scans the entire binary using `string_scan_range()` [libr/bin/bfile.c:116-406]().

The scanner implements automatic encoding detection (ASCII, UTF-8, UTF-16, UTF-32) and supports custom charsets via `RABIN2_CHARSET` [libr/bin/bfile.c:172-202]().

Sources: [libr/bin/bfile.c:116-406](), [libr/bin/bfile.c:172-202]().

## Common Pipeline Operations

### Exporting Info to RCore
The function `r_core_bin_export_info()` [libr/core/cbin.c:116-253]() iterates through the SDB "info" namespace of the current binary file to set flags, types, and print formats within the core environment.

Sources: [libr/core/cbin.c:116-253]().

### Plugin Integration Points
The pipeline relies on the `RBinPlugin` interface [libr/include/r_bin.h:636-686](). Key integration points include:
- `load`: Initial parsing [libr/include/r_bin.h:640]().
- `destroy`: Cleanup [libr/include/r_bin.h:641]().
- `baddr`: Base address calculation [libr/include/r_bin.h:642]().
- `symbols_vec`: Symbol extraction [libr/include/r_bin.h:646]().

Sources: [libr/include/r_bin.h:636-686]().

---

The binary analysis pipeline forms the foundation of radare2's ability to understand diverse binary formats. Its plugin-based architecture and staged extraction model enable support for dozens of file formats while maintaining consistent APIs for accessing binary metadata.

---

