<!-- source: DeepWiki mcp.deepwiki.com · repo nygard/class-dump · page 4 File Processing Pipeline · fetched 2026-11-16 -->

# File Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDClassDumpVisitor.m](Source/CDClassDumpVisitor.m)
- [Source/CDFatFile.h](Source/CDFatFile.h)
- [Source/CDFatFile.m](Source/CDFatFile.m)
- [Source/CDFile.h](Source/CDFile.h)
- [Source/CDFile.m](Source/CDFile.m)
- [Source/CDMachOFile.h](Source/CDMachOFile.h)
- [Source/CDMachOFile.m](Source/CDMachOFile.m)

</details>



This document describes the file processing pipeline in class-dump, which is responsible for loading, parsing, and representing Mach-O files in memory. The pipeline handles both single-architecture Mach-O files and universal (fat) binaries containing multiple architectures.

For information about the actual parsing of Objective-C runtime metadata from these files, see [Objective-C Runtime Processing](#5). For details about load command and segment processing, see [Load Commands and Segments](#4.1).

## Overview and Factory Pattern

The file processing pipeline begins with a factory method that automatically detects file types and returns the appropriate representation. The system uses a hierarchical class structure to handle different file formats.

```mermaid
graph TD
    A["CDFile.fileWithContentsOfFile"] --> B{"File Type Detection"}
    B -->|"FAT_MAGIC found"| C["CDFatFile.initWithData"]
    B -->|"MH_MAGIC* found"| D["CDMachOFile.initWithData"]
    B -->|"Invalid magic"| E["Return nil"]
    
    C --> F["Parse fat_header"]
    F --> G["Create CDFatArch instances"]
    G --> H["Each arch creates CDMachOFile"]
    
    D --> I["Parse mach_header"]
    I --> J["Determine byte order"]
    J --> K["Parse load commands"]
    
    subgraph "Result Objects"
        L["CDFatFile"]
        M["CDMachOFile"]
    end
    
    C --> L
    D --> M
    H --> M
```

**File Type Detection and Factory Creation**

Sources: [Source/CDFile.m:122-131]()

The entry point for file processing uses a factory pattern implemented in `CDFile.fileWithContentsOfFile:searchPathState:`. This method attempts to create a `CDFatFile` first, and falls back to `CDMachOFile` if fat file creation fails.

| File Type | Magic Number | Class | Purpose |
|-----------|-------------|-------|---------|
| Universal Binary | `FAT_MAGIC` (0xcafebabe) | `CDFatFile` | Contains multiple architectures |
| Mach-O Binary | `MH_MAGIC*` variants | `CDMachOFile` | Single architecture executable |

## Architecture Selection and Management

The system provides sophisticated architecture selection logic to handle both explicit architecture requests and automatic best-match selection for the local system.

```mermaid
graph TD
    A["Architecture Request"] --> B{"Specific Arch Requested?"}
    B -->|"Yes"| C["CDFatFile.fatArchWithArch"]
    B -->|"No"| D["CDFatFile.bestMatchForArch"]
    
    D --> E["Try target arch + 64-bit"]
    E --> F["Try target arch + 32-bit"]
    F --> G["Try any arch + 64-bit"]
    G --> H["Try any arch + 32-bit"]
    H --> I["Try any architecture"]
    
    C --> J{"Arch Found?"}
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J -->|"Yes"| K["CDFatArch.machOFile"]
    J -->|"No"| L["Return nil"]
    
    K --> M["CDMachOFile instance"]
```

**Architecture Priority Logic**

Sources: [Source/CDFatFile.m:79-122]()

The `bestMatchForArch:` method implements a fallback hierarchy that prioritizes 64-bit architectures while respecting user-specified architecture preferences. The search order ensures optimal compatibility with the target system.

## Mach-O File Structure Parsing

When a `CDMachOFile` is initialized, it performs comprehensive parsing of the Mach-O file structure, including header validation, byte order detection, and load command processing.

```mermaid
graph TD
    A["CDMachOFile.initWithData"] --> B["Read magic number"]
    B --> C{"Validate Magic"}
    C -->|"Valid"| D["Determine byte order"]
    C -->|"Invalid"| E["Return nil"]
    
    D --> F["CDByteOrder_LittleEndian"]
    D --> G["CDByteOrder_BigEndian"]
    
    F --> H["Parse mach_header fields"]
    G --> H
    
    H --> I["Extract cputype"]
    I --> J["Extract cpusubtype"]
    J --> K["Extract filetype"]
    K --> L["Extract ncmds"]
    L --> M["Extract sizeofcmds"]
    M --> N["Extract flags"]
    
    N --> O{"64-bit ABI?"}
    O -->|"Yes"| P["Read reserved field"]
    O -->|"No"| Q["Skip reserved field"]
    
    P --> R["CDMachOFileDataCursor.init"]
    Q --> R
    R --> S["_readLoadCommands"]
```

**Header Parsing and Validation**

Sources: [Source/CDMachOFile.m:92-134]()

The initialization process reads the Mach-O header using `CDDataCursor` to handle byte order correctly. The magic number determines both file validity and byte order:

- `MH_MAGIC`, `MH_MAGIC_64`: Big-endian files
- `MH_CIGAM`, `MH_CIGAM_64`: Little-endian files (byte-swapped magic)

## Load Command Processing Pipeline

The load command processing phase categorizes and stores different types of load commands for efficient access during later processing phases.

```mermaid
graph TD
    A["_readLoadCommands"] --> B["Create storage arrays"]
    B --> C["For each load command"]
    C --> D["CDLoadCommand.loadCommandWithDataCursor"]
    
    D --> E{"Load Command Type"}
    E -->|"LC_SEGMENT*"| F["Add to segments array"]
    E -->|"LC_LOAD_DYLIB, etc"| G["Add to dylibLoadCommands"]
    E -->|"LC_SYMTAB"| H["Set symbolTable property"]
    E -->|"LC_DYSYMTAB"| I["Set dynamicSymbolTable"]
    E -->|"LC_DYLD_INFO*"| J["Set dyldInfo property"]
    E -->|"LC_ID_DYLIB"| K["Set dylibIdentifier"]
    E -->|"LC_VERSION_MIN*"| L["Set version properties"]
    E -->|"LC_SOURCE_VERSION"| M["Set sourceVersion"]
    E -->|"LC_BUILD_VERSION"| N["Set buildVersion"]
    E -->|"LC_RPATH"| O["Add to runPaths array"]
    
    F --> P["CDLCSegment"]
    G --> Q["CDLCDylib"]
    H --> R["CDLCSymbolTable"]
    I --> S["CDLCDynamicSymbolTable"]
    J --> T["CDLCDyldInfo"]
    
    P --> U["Call machOFileDidReadLoadCommands"]
    Q --> U
    R --> U
    S --> U
    T --> U
```

**Load Command Categorization**

Sources: [Source/CDMachOFile.m:136-182]()

The `_readLoadCommands:count:` method processes each load command and categorizes them into specialized arrays and properties. This organization enables efficient access patterns during later processing phases:

| Category | Property/Array | Purpose |
|----------|---------------|---------|
| Segments | `_segments` | Memory layout and section data |
| Dynamic Libraries | `_dylibLoadCommands` | Dependency tracking |
| Symbols | `_symbolTable`, `_dynamicSymbolTable` | Symbol resolution |
| Runtime Info | `_dyldInfo` | Modern binding information |
| Version Info | `_minVersionMacOSX`, `_sourceVersion` | Compatibility metadata |

## Data Access and Address Resolution

The processed file structure provides methods for translating virtual addresses to file offsets and accessing string data, which is essential for Objective-C metadata processing.

```mermaid
graph TD
    A["Address Resolution Request"] --> B["segmentContainingAddress"]
    B --> C{"Segment Found?"}
    C -->|"No"| D["Log error and exit"]
    C -->|"Yes"| E["CDLCSegment instance"]
    
    E --> F{"Segment Protected?"}
    F -->|"Yes"| G["segment.decryptedData"]
    F -->|"No"| H["Use file data directly"]
    
    G --> I["Calculate offset in decrypted data"]
    H --> J["segment.fileOffsetForAddress"]
    
    I --> K["Return data pointer"]
    J --> L["Calculate file offset"]
    L --> K
    
    A --> M["stringAtAddress"]
    M --> B
    K --> N["Create NSString from bytes"]
```

**String and Data Access Methods**

Sources: [Source/CDMachOFile.m:325-356](), [Source/CDMachOFile.m:358-384]()

The `stringAtAddress:` and `dataOffsetForAddress:` methods handle the complexity of virtual memory to file offset translation, including support for encrypted segments that require decryption before access.

## File Processing State Management

The file processing pipeline maintains comprehensive state about the loaded file, including encryption status, architecture information, and metadata for debugging and analysis.

| State Category | Properties | Usage |
|---------------|------------|-------|
| Architecture | `cputype`, `cpusubtype`, `uses64BitABI` | Processing decisions |
| File Type | `filetype`, `flags` | Behavior customization |
| Security | `isEncrypted`, `hasProtectedSegments` | Decryption handling |
| Dependencies | `dylibLoadCommands`, `runPaths` | Dependency resolution |
| Debugging | `UUID`, `sourceVersion`, `buildVersion` | Analysis and identification |

Sources: [Source/CDMachOFile.m:407-436](), [Source/CDMachOFile.m:564-586]()

The pipeline establishes the foundation for all subsequent processing by ensuring that file structure is properly parsed and accessible through a consistent interface, regardless of whether the source is a single architecture file or a slice from a universal binary.

---

