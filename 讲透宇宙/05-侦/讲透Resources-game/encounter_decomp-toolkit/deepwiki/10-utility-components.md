<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/decomp-toolkit · page 10 Utility Components · fetched 2026-11-16 -->

# Utility Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/ar.rs](src/cmd/ar.rs)
- [src/cmd/map.rs](src/cmd/map.rs)
- [src/cmd/shasum.rs](src/cmd/shasum.rs)
- [src/cmd/vfs.rs](src/cmd/vfs.rs)
- [src/obj/sections.rs](src/obj/sections.rs)
- [src/util/file.rs](src/util/file.rs)
- [src/util/mod.rs](src/util/mod.rs)

</details>



This page details the various utility components and helper functions that provide foundational support for the core functionality of the decomp-toolkit. These components encapsulate common operations such as file handling, checksums, archive processing, and data transformation that are used throughout the system.

For information about specific file system operations, see the [Virtual File System](#10.1) page which covers the VFS in greater detail.

## Overview of Utility Components

The decomp-toolkit includes a comprehensive set of utility components that handle common operations needed across the codebase. These utilities are organized into logical modules in the `src/util/` directory.

```mermaid
flowchart TD
    subgraph "Utility Components"
        CoreUtils["Core Utilities"] 
        FileUtils["File Utilities"]
        Checksums["Checksum & Verification"]
        CompressionUtils["Compression Utilities"]
        ArchiveUtils["Archive Processing"]
        MapUtils["Map Processing"]
        PathUtils["Path Utilities"]
    end

    CLI["Command Line Interface"] --> Commands["Commands"]
    Commands --> VFSCommands["VFS Commands"]
    Commands --> ShasumCommands["Shasum Commands"]
    Commands --> ArCommands["AR Commands"]
    Commands --> MapCommands["Map Commands"]
    
    VFSCommands --> FileUtils
    VFSCommands --> CompressionUtils
    ShasumCommands --> Checksums
    ShasumCommands --> FileUtils
    ArCommands --> ArchiveUtils
    ArCommands --> FileUtils
    MapCommands --> MapUtils
    
    CoreUtils --> CommonFunctions["Common Functions\narray_ref, align_up, etc."]
    FileUtils --> FileIO["File I/O Operations"]
    FileUtils --> FileProcessing["File Processing"]
    Checksums --> SHA1["SHA1 Hashing"]
    CompressionUtils --> YAZ0["YAZ0 Decompression"]
    CompressionUtils --> YAY0["YAY0 Decompression"]
    ArchiveUtils --> ArCreate["AR Create"]
    ArchiveUtils --> ArExtract["AR Extract"]
    MapUtils --> MapEntries["Map Entries"]
    MapUtils --> MapSymbols["Map Symbols"]
    PathUtils --> PathProcessing["Path Processing"]

    ObjSections["Object Sections"] --> FileUtils
    BinaryAnalysis["Binary Analysis"] --> CoreUtils
```

Sources: [src/util/mod.rs:1-115](), [src/util/file.rs:1-218](), [src/cmd/shasum.rs:1-152](), [src/cmd/ar.rs:1-160](), [src/cmd/vfs.rs:1-291](), [src/cmd/map.rs:1-198]()

## Core Utility Functions

The core utility module provides fundamental functions and macros that are used throughout the toolkit. These include alignment utilities, array reference helpers, and compile-time assertions.

```mermaid
classDiagram
    class CoreUtilities {
        +align_up(value, align) : u32
        +array_ref(slice, offset, size) : &[T; size]
        +array_ref_mut(slice, offset, size) : &mut [T; size]
        +static_assert(condition)
    }
    
    class Traits {
        +IntoCow~'a, B~
        +ToCow~'a, B~
    }
    
    class DataStructures {
        +Bytes~'a~
        +Borrowed(&'a [u8])
        +Owned(Box~[u8]~)
        +into_owned() : Box~[u8]~
    }
    
    CoreUtilities --> Traits : uses
    CoreUtilities --> DataStructures : uses
```

The core utilities include:

| Utility | Description |
|---------|-------------|
| `align_up` | Aligns a value to the specified alignment |
| `array_ref!` | Creates a fixed-size array reference from a slice |
| `array_ref_mut!` | Creates a fixed-size mutable array reference from a slice |
| `static_assert!` | Compile-time assertion |
| `IntoCow`/`ToCow` | Traits for converting to `Cow` types |
| `Bytes` | Container for borrowed or owned byte arrays |

Sources: [src/util/mod.rs:32-114]()

## File Utilities

The file utilities provide comprehensive functions for file operations, including reading, writing, checking, and transforming files.

```mermaid
flowchart TD
    FileUtilities["File Utilities"]
    
    FileUtilities --> IOFunctions["I/O Functions"]
    FileUtilities --> StringFunctions["String Reading"]
    FileUtilities --> ResponseFiles["Response File Processing"]
    FileUtilities --> Compression["Compression Utilities"]
    FileUtilities --> Hashing["Hash Functions"]
    
    IOFunctions --> bufWriter["buf_writer()"]
    IOFunctions --> bufCopy["buf_copy()"]
    IOFunctions --> bufCopyWithHash["buf_copy_with_hash()"]
    IOFunctions --> touchFile["touch()"]
    
    StringFunctions --> readString["read_string()"]
    StringFunctions --> readCString["read_c_string()"]
    
    ResponseFiles --> processRsp["process_rsp()"]
    ResponseFiles --> FileIterator["FileIterator"]
    
    Compression --> decompressIfNeeded["decompress_if_needed()"]
    
    Hashing --> verifyHash["verify_hash()"]
    Hashing --> checkHashStr["check_hash_str()"]
    
    FileIterator --> VirtualFS["Virtual File System"]
```

Key file utility functions:

| Function | Description |
|----------|-------------|
| `buf_writer` | Creates a buffered writer for a file |
| `read_string` | Reads a string with known size at a specified offset |
| `read_c_string` | Reads a zero-terminated string at a specified offset |
| `process_rsp` | Processes response files (starting with '@') and glob patterns |
| `FileReadInfo` | Stores file metadata for change detection |
| `FileIterator` | Iterates over files with response file expansion |
| `touch` | Updates file timestamp or creates empty file |
| `decompress_if_needed` | Decompresses YAZ0/YAY0 compressed data if necessary |
| `verify_hash` | Verifies SHA1 hash against expected value |
| `buf_copy` | Copies from buffered reader to writer efficiently |
| `buf_copy_with_hash` | Copies with simultaneous hash calculation |

Sources: [src/util/file.rs:1-218]()

## Checksum and Verification

The toolkit includes utilities for calculating and verifying checksums, primarily using SHA-1 hashing.

```mermaid
flowchart TD
    Checksums["Checksum Utilities"]
    
    Checksums --> ShasumCommand["shasum Command"]
    Checksums --> VerifyHash["verify_hash()"]
    Checksums --> CheckHashStr["check_hash_str()"]
    Checksums --> FileSHA1["file_sha1()"]
    
    ShasumCommand --> Check["Check Mode"]
    ShasumCommand --> Hash["Hash Mode"]
    
    Check --> VerifyFiles["Verify File Checksums"]
    Hash --> GenerateHashesForFiles["Generate Hashes for Files"]
    
    FileSHA1 --> SHA1Lib["SHA-1 Library"]
    VerifyHash --> SHA1Lib
```

The checksum utilities support:

- Calculating SHA-1 hashes for files and data
- Verifying checksums against expected values
- Generating hash files in a compatible format with standard tools
- Checking hash files against actual files

The `shasum` command provides a command-line interface for these operations, similar to standard Unix tools.

Sources: [src/cmd/shasum.rs:1-152](), [src/util/file.rs:158-177]()

## Archive Processing

The toolkit includes utilities for working with archive files, specifically the AR format used for static libraries.

```mermaid
flowchart TD
    ArCommand["ar Command"]
    
    ArCommand --> Create["create Subcommand"]
    ArCommand --> Extract["extract Subcommand"]
    
    Create --> ProcessInputFiles["Process Input Files"]
    Create --> BuildSymbolTable["Build Symbol Table"]
    Create --> WriteArchive["Write Archive"]
    
    Extract --> ProcessArchives["Process Archive Files"]
    Extract --> ExtractEntries["Extract Entries"]
    
    ProcessInputFiles --> ResponseFileProcessing["Response File Processing"]
    BuildSymbolTable --> ObjectParsing["Object File Parsing"]
    WriteArchive --> GnuArBuilder["GNU AR Builder"]
    
    ProcessArchives --> ResponseFileProcessing
    ExtractEntries --> ArArchive["AR Archive Reader"]
```

The archive processing utilities support:

- Creating static libraries (AR format) with symbol tables
- Extracting files from static libraries
- Processing multiple archives in a single operation
- Handling response files with lists of input files

The implementation uses the `ar` crate for low-level AR format operations.

Sources: [src/cmd/ar.rs:1-160]()

## Virtual File System Interface

While the full Virtual File System is detailed in [VFS](#10.1), the utility components provide helper functions for interacting with the VFS.

```mermaid
flowchart TD
    VFSCommand["vfs Command"]
    
    VFSCommand --> Ls["ls Subcommand"]
    VFSCommand --> Cp["cp Subcommand"]
    
    Ls --> LsDirectory["ls_directory()"]
    Ls --> FileInfo["file_info()"]
    
    Cp --> CpFile["cp_file()"]
    Cp --> CpRecursive["cp_recursive()"]
    
    LsDirectory --> FormatDetection["detect()"]
    FileInfo --> FormatDetection
    
    CpFile --> DecompressFile["decompress_file()"]
    CpFile --> FormatDetection
    
    CpRecursive --> CpFile
```

The VFS utility functions provide:

- Listing files in directories and containers
- Copying files from containers to the local filesystem
- Automatic decompression of compressed files
- Format detection and information display
- Recursive operations on directories

These utilities leverage the core VFS components while adding higher-level functionality for common operations.

Sources: [src/cmd/vfs.rs:1-291]()

## Map Processing

The toolkit includes utilities for processing CodeWarrior map files, which are used for extracting symbol information and generating project configuration.

```mermaid
flowchart TD
    MapCommand["map Command"]
    
    MapCommand --> Entries["entries Subcommand"]
    MapCommand --> Symbol["symbol Subcommand"]
    MapCommand --> Config["config Subcommand"]
    
    Entries --> ProcessMap["process_map()"]
    Symbol --> ProcessMap
    Config --> ProcessMap
    
    ProcessMap --> MapEntries["Map Entries"]
    
    Config --> CreateObj["create_obj()"]
    Config --> UpdateSplits["update_splits()"]
    Config --> WriteSymbolsFile["write_symbols_file()"]
    Config --> WriteSplitsFile["write_splits_file()"]
    
    CreateObj --> ObjInfo["ObjInfo"]
```

The map processing utilities support:

- Displaying entries for translation units
- Finding all references to a specific symbol
- Generating project configuration files (symbols.txt, splits.txt)
- Demangling symbol names for better readability

These utilities help bridge between compiled binaries and the source code they were derived from, aiding the decompilation process.

Sources: [src/cmd/map.rs:1-198]()

## Section Utilities

The toolkit includes utilities for working with object sections, which are fundamental to the binary analysis and decompilation process.

```mermaid
classDiagram
    class ObjSectionKind {
        +Code
        +Data
        +ReadOnlyData
        +Bss
    }
    
    class ObjSection {
        +name: String
        +kind: ObjSectionKind
        +address: u64
        +size: u64
        +data: Vec~u8~
        +align: u64
        +elf_index: SectionIndex
        +relocations: ObjRelocations
        +virtual_address: Option~u64~
        +file_offset: u64
        +section_known: bool
        +splits: ObjSplits
        +data_range(start, end) : Result~&[u8]~
        +symbol_data(symbol) : Result~&[u8]~
        +contains(addr) : bool
        +contains_range(range) : bool
        +rename(name) : Result~()~
    }
    
    class ObjSections {
        +new(obj_kind, sections) : Self
        +iter() : Iterator
        +iter_mut() : Iterator
        +len() : SectionIndex
        +is_empty() : bool
        +next_section_index() : SectionIndex
        +get(index) : Option~&ObjSection~
        +get_mut(index) : Option~&mut ObjSection~
        +get_elf_index(elf_index) : Option~(SectionIndex, &ObjSection)~
        +get_elf_index_mut(elf_index) : Option~(SectionIndex, &mut ObjSection)~
        +at_address(addr) : Result~(SectionIndex, &ObjSection)~
        +at_address_mut(addr) : Result~(SectionIndex, &mut ObjSection)~
        +with_range(range) : Result~(SectionIndex, &ObjSection)~
        +by_kind(kind) : Iterator
        +by_name(name) : Result~Option~(SectionIndex, &ObjSection)~~
        +push(section) : SectionIndex
        +all_splits() : Iterator
        +common_bss_start() : Option~SectionAddress~
    }
    
    ObjSections "1" o-- "many" ObjSection : contains
    ObjSection -- ObjSectionKind : has_kind
```

The section utilities provide:

- Data structures for representing sections in object files
- Functions for accessing section data by address or range
- Utilities for finding sections by name, kind, or address
- Support for section splitting and relocation

These utilities form a foundation for binary analysis and manipulation throughout the toolkit.

Sources: [src/obj/sections.rs:1-247]()

This page has covered the key utility components of the decomp-toolkit. These components provide essential support functions that are used by the higher-level features of the system.

---

