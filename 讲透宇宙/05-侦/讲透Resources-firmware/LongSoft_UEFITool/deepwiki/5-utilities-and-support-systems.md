<!-- source: DeepWiki mcp.deepwiki.com · repo LongSoft/UEFITool · page 5 Utilities and Support Systems · fetched 2026-11-16 -->

# Utilities and Support Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UEFIExtract/uefiextract.manifest](UEFIExtract/uefiextract.manifest)
- [common/basetypes.h](common/basetypes.h)
- [common/bstrlib/bstrlib.h](common/bstrlib/bstrlib.h)
- [common/bstrlib/bstrwrap.h](common/bstrlib/bstrwrap.h)
- [common/ffsops.cpp](common/ffsops.cpp)
- [common/ffsreport.cpp](common/ffsreport.cpp)
- [common/ffsreport.h](common/ffsreport.h)
- [common/filesystem.cpp](common/filesystem.cpp)
- [common/filesystem.h](common/filesystem.h)
- [common/guiddatabase.cpp](common/guiddatabase.cpp)
- [common/guiddatabase.h](common/guiddatabase.h)
- [common/parsingdata.h](common/parsingdata.h)
- [common/ustring.cpp](common/ustring.cpp)
- [common/ustring.h](common/ustring.h)
- [common/utility.cpp](common/utility.cpp)
- [common/utility.h](common/utility.h)
- [fuzzing/ffsparser_fuzzer.cpp](fuzzing/ffsparser_fuzzer.cpp)

</details>



This page documents the utility functions and support systems that provide foundational capabilities used throughout the UEFITool codebase. These components form the infrastructure layer that enables the core parsing, analysis, and modification features of the UEFITool project.

## Overview

The UEFITool project employs various utility and support systems to handle common tasks such as string manipulation, file I/O, compression, checksums, GUID management, and error handling. These utilities abstract platform-specific details and provide consistent interfaces across the entire codebase.

```mermaid
flowchart TD
    subgraph "Core Utilities"
        Utility["Utility Functions"]
        UString["String Handling"]
        UByteArray["Byte Array Utilities"]
        FileSystem["Filesystem Operations"]
    end

    subgraph "Specialized Support Systems"
        GuidDB["GUID Database"]
        Compression["Compression Utilities"]
        ErrorHandling["Error Handling"]
        Checksums["Checksum Calculation"]
        ReportGen["Report Generation"]
    end

    subgraph "Consumers"
        FfsParser["FFS Parser"]
        UEFITool["GUI Application"]
        UEFIExtract["UEFIExtract CLI"]
        UEFIFind["UEFIFind CLI"]
    end

    Utility --> UString
    Utility --> UByteArray
    Utility --> Compression
    Utility --> Checksums
    Utility --> ErrorHandling
    
    GuidDB --> FfsParser
    FileSystem --> UEFIExtract
    FileSystem --> UEFITool
    Utility --> FfsParser
    Utility --> UEFITool
    Utility --> UEFIExtract
    Utility --> UEFIFind
    ReportGen --> UEFITool
    ReportGen --> UEFIExtract
```

Sources: [common/utility.h:1-80](), [common/filesystem.h:1-27](), [common/guiddatabase.h:1-40]()

## String Handling System

UEFITool implements a flexible string handling system with cross-platform compatibility. The system provides a unified `UString` type that adapts to the available environment, using either Qt's QString (when building with Qt) or a custom BString implementation (for CLI tools).

```mermaid
flowchart TD
    subgraph "UString System"
        UString["UString Type"]
        
        subgraph "Platform Implementations"
            QtString["Qt QString\n(GUI builds)"]
            BstrLib["BString Library\n(CLI builds)"]
        end
        
        subgraph "String Utilities"
            usprintf["usprintf()\nFormat strings"]
            urepeated["urepeated()\nRepeat character"]
            uFromUcs2["uFromUcs2()\nConvert UCS2"]
            visibleAscii["visibleAsciiOrHex()\nFormat for display"]
            fixFileName["fixFileName()\nSanitize filenames"]
        end
    end
    
    UString --> QtString
    UString --> BstrLib
    
    UString --> usprintf
    UString --> urepeated
    UString --> uFromUcs2
    UString --> visibleAscii
    UString --> fixFileName
```

The string system provides several key functions:

- `usprintf()`: Formatted string creation with printf-style syntax
- `urepeated()`: Creates a string by repeating a character
- `uFromUcs2()`: Converts UCS2 strings to platform strings
- `visibleAsciiOrHex()`: Converts byte data to readable text or hex representation
- `fixFileName()`: Sanitizes strings for use as filenames

Sources: [common/ustring.h:1-39](), [common/ustring.cpp:1-123](), [common/utility.cpp:26-63](), [common/utility.cpp:117-145]()

## Compression Utilities

UEFITool supports multiple compression and decompression algorithms for handling UEFI firmware components. These utilities handle various compression formats encountered in UEFI firmware.

```mermaid
flowchart TD
    subgraph "Compression System"
        decompress["decompress()\nGeneral function"]
        
        subgraph "Compression Types"
            EFI_NOT_COMPRESSED["Not Compressed"]
            EFI_STANDARD_COMPRESSION["Standard EFI\nCompression"]
            EFI_CUSTOMIZED_COMPRESSION["LZMA\nCompression"]
            EFI_CUSTOMIZED_COMPRESSION_LZMAF86["LZMA F86\nCompression"]
        end
        
        subgraph "Algorithm Detection"
            EFI11["EFI 1.1 Algorithm"]
            Tiano["Tiano Algorithm"]
            LZMA["LZMA Algorithm"]
            LZMA_INTEL["LZMA Intel Legacy"]
            LZMAF86["LZMA F86"]
        end
        
        subgraph "Additional Utilities"
            gzipDecompress["gzipDecompress()"]
            zlibDecompress["zlibDecompress()"]
        end
    end
    
    decompress --> EFI_NOT_COMPRESSED
    decompress --> EFI_STANDARD_COMPRESSION
    decompress --> EFI_CUSTOMIZED_COMPRESSION
    decompress --> EFI_CUSTOMIZED_COMPRESSION_LZMAF86
    
    EFI_STANDARD_COMPRESSION --> EFI11
    EFI_STANDARD_COMPRESSION --> Tiano
    EFI_CUSTOMIZED_COMPRESSION --> LZMA
    EFI_CUSTOMIZED_COMPRESSION --> LZMA_INTEL
    EFI_CUSTOMIZED_COMPRESSION_LZMAF86 --> LZMAF86
```

The compression system provides these main functions:

- `decompress()`: Core function handling multiple compression algorithms
- `gzipDecompress()`: Specialized function for GZIP decompression
- `zlibDecompress()`: Specialized function for ZLIB decompression

The system detects and handles these compression types:
- Standard EFI compression (EFI 1.1 and Tiano algorithms)
- LZMA compression (standard and Intel legacy variant)
- LZMA F86 compression
- GZIP compression
- ZLIB compression

Sources: [common/utility.cpp:198-574](), [common/utility.h:42-48]()

## Checksum and Pattern Matching

UEFITool includes utilities for calculating checksums and finding patterns in binary data, which are essential for firmware analysis and validation.

### Checksum Utilities

The codebase provides several checksum calculation functions:

- `calculateSum8()`: Calculates 8-bit sum
- `calculateChecksum8()`: Calculates 8-bit checksum
- `calculateChecksum16()`: Calculates 16-bit checksum
- `calculateChecksum32()`: Calculates 32-bit checksum
- `getPaddingType()`: Determines the type of padding used

### Pattern Matching

Pattern matching utilities allow searching for byte patterns within binary data:

- `makePattern()`: Converts a hex string pattern (with wildcards) to binary form
- `findPattern()`: Searches for a binary pattern in data, with mask support

These utilities are critical for tools like UEFIFind that need to locate specific patterns in firmware images.

Sources: [common/utility.cpp:373-508](), [common/utility.h:50-70]()

## GUID Database System

The GUID Database system manages and looks up GUIDs (Globally Unique Identifiers) used throughout UEFI firmware to identify components.

```mermaid
flowchart TD
    subgraph "GUID Database System"
        GuidDatabase["GuidDatabase\n(std::map<EFI_GUID, UString>)"]
        
        subgraph "Core Functions"
            initGuidDatabase["initGuidDatabase()\nLoad database"]
            guidDatabaseLookup["guidDatabaseLookup()\nQuery database"]
            guidDatabaseFromTree["guidDatabaseFromTreeRecursive()\nExtract GUIDs from model"]
            guidDatabaseExport["guidDatabaseExportToFile()\nSave database"]
        end
        
        subgraph "File Format"
            GUIDCSVFile["CSV File\n'GUID,Name' format"]
        end
    end
    
    GUIDCSVFile --> initGuidDatabase
    initGuidDatabase --> GuidDatabase
    GuidDatabase --> guidDatabaseLookup
    guidDatabaseFromTree --> GuidDatabase
    GuidDatabase --> guidDatabaseExport
    guidDatabaseExport --> GUIDCSVFile
```

The GUID database system provides:

- Loading GUIDs from a CSV file into memory with `initGuidDatabase()`
- Looking up human-readable names for GUIDs with `guidDatabaseLookup()`
- Extracting GUIDs from parsed firmware with `guidDatabaseFromTreeRecursive()`
- Exporting discovered GUIDs to a file with `guidDatabaseExportToFile()`

The database is stored as a `std::map<EFI_GUID, UString>` with a custom comparator to properly handle GUID comparisons.

Sources: [common/guiddatabase.h:1-40](), [common/guiddatabase.cpp:1-143]()

## Error Handling System

UEFITool employs a consistent error handling system with standardized error codes and human-readable error messages.

```mermaid
flowchart LR
    subgraph "Error Handling System"
        USTATUS["USTATUS\n(Error codes)"]
        errorCodeToUString["errorCodeToUString()\nError descriptions"]
    end
    
    subgraph "Error Categories"
        General["General Errors\n(0-10)"]
        Parser["Parser Errors\n(11-30)"]
        Compression["Compression Errors\n(22-27)"]
        Filesystem["Filesystem Errors\n(34-36)"]
        Format["Format Errors\n(37-57)"]
    end
    
    USTATUS --> General
    USTATUS --> Parser
    USTATUS --> Compression
    USTATUS --> Filesystem
    USTATUS --> Format
    
    USTATUS --> errorCodeToUString
```

The system defines error codes as `USTATUS` values in `basetypes.h`, covering various categories of errors:

- General errors (invalid parameters, out of memory, etc.)
- Parsing errors (invalid volumes, files, sections)
- Compression/decompression errors
- Filesystem errors (directory operations)
- Format-specific errors (invalid headers, truncated images)

The `errorCodeToUString()` function converts numeric error codes to human-readable messages.

Sources: [common/basetypes.h:22-87](), [common/utility.cpp:147-196](), [common/utility.h:38-39]()

## Filesystem Operations

UEFITool includes a cross-platform filesystem abstraction layer to handle file and directory operations consistently across different operating systems.

```mermaid
flowchart TD
    subgraph "Filesystem Abstraction"
        filesystem["Filesystem Functions"]
        
        subgraph "Platform Implementations"
            Windows["Windows Implementation"]
            Unix["Unix Implementation"]
        end
        
        subgraph "Core Operations"
            isExistOnFs["isExistOnFs()\nCheck existence"]
            makeDirectory["makeDirectory()\nCreate directory"]
            changeDirectory["changeDirectory()\nChange directory"]
            removeDirectory["removeDirectory()\nRemove directory"]
            readFileIntoBuffer["readFileIntoBuffer()\nRead file"]
            getAbsPath["getAbsPath()\nGet absolute path"]
        end
    end
    
    filesystem --> Windows
    filesystem --> Unix
    
    filesystem --> isExistOnFs
    filesystem --> makeDirectory
    filesystem --> changeDirectory
    filesystem --> removeDirectory
    filesystem --> readFileIntoBuffer
    filesystem --> getAbsPath
```

The filesystem abstraction layer provides cross-platform functions for:

- Checking if a file or directory exists
- Creating, changing, and removing directories
- Reading file contents into memory
- Resolving absolute file paths

The implementation conditionally compiles different code for Windows and Unix-like systems, providing consistent behavior across platforms.

Sources: [common/filesystem.h:1-27](), [common/filesystem.cpp:1-113]()

## Report Generation

The Report Generation system creates human-readable reports about firmware structures by traversing the tree model.

```mermaid
flowchart TD
    subgraph "Report Generation System"
        FfsReport["FfsReport Class"]
        generate["generate()\nCreate report"]
        generateRecursive["generateRecursive()\nProcess tree nodes"]
        
        subgraph "Report Format"
            TableHeader["Column Headers"]
            ItemInfo["Item Type/Subtype"]
            ItemOffset["Base Address"]
            ItemSize["Size"]
            ItemCRC["CRC32"]
            ItemName["Name and Text"]
        end
    end
    
    FfsReport --> generate
    generate --> generateRecursive
    generateRecursive --> TableHeader
    generateRecursive --> ItemInfo
    generateRecursive --> ItemOffset
    generateRecursive --> ItemSize
    generateRecursive --> ItemCRC
    generateRecursive --> ItemName
```

The report generation system:

- Creates tabular reports with columns for type, subtype, base address, size, CRC32, and name
- Recursively traverses the firmware tree model to include all components
- Formats data for readability, with hierarchical indentation to show structure

Reports can be generated from any node in the tree model, providing flexibility for partial reports.

Sources: [common/ffsreport.h:1-41](), [common/ffsreport.cpp:1-76]()

## Metadata and Header Utilities

UEFITool includes utilities for working with UEFI metadata and headers:

- `fourCC()`: Converts a 32-bit value to a readable 4-character code
- `uniqueItemName()`: Generates unique names for firmware components based on their type and content
- `readUnaligned()`: Safely reads possibly misaligned data structures

These utilities are essential for correctly parsing and displaying UEFI firmware structures, which often contain header information that needs to be interpreted correctly.

Sources: [common/utility.cpp:65-115](), [common/utility.cpp:576-583](), [common/utility.h:27-35](), [common/utility.h:72-78]()

## Integration with Core Components

The utility and support systems are used throughout the codebase, providing essential services to the main parsing and analysis components.

```mermaid
flowchart TD
    subgraph "Utility Systems"
        Utilities["Utility Functions"]
        StringHandling["String Handling"]
        Compression["Compression"]
        FileSystem["Filesystem Operations"]
        GuidDB["GUID Database"]
        ErrorHandling["Error Handling"]
        ReportGen["Report Generation"]
    end
    
    subgraph "Core Components"
        FfsParser["FFS Parser"]
        TreeModel["Tree Model"]
        UEFIToolGUI["UEFITool GUI"]
        UEFIExtract["UEFIExtract CLI"]
        UEFIFind["UEFIFind CLI"]
    end
    
    Utilities --> FfsParser
    Utilities --> TreeModel
    Utilities --> UEFIToolGUI
    Utilities --> UEFIExtract
    Utilities --> UEFIFind
    
    StringHandling --> FfsParser
    StringHandling --> ReportGen
    StringHandling --> UEFIToolGUI
    
    Compression --> FfsParser
    
    FileSystem --> UEFIExtract
    FileSystem --> UEFIFind
    FileSystem --> UEFIToolGUI
    
    GuidDB --> FfsParser
    GuidDB --> TreeModel
    
    ErrorHandling --> FfsParser
    ErrorHandling --> UEFIToolGUI
    ErrorHandling --> UEFIExtract
    ErrorHandling --> UEFIFind
    
    ReportGen --> UEFIToolGUI
    ReportGen --> UEFIExtract
```

The utility and support systems provide a foundation that allows the core components to focus on their specific tasks rather than implementing these common functions repeatedly.

Sources: [common/utility.h:1-80](), [common/ffsparser.h]() (referenced in imports), [common/treemodel.h]() (referenced in imports)

---

