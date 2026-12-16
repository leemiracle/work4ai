<!-- source: DeepWiki mcp.deepwiki.com · repo avast/retdec · page 2 File Format Parsing · fetched 2026-11-16 -->

# File Format Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/fileformat/file_format/elf/elf_format.h](include/retdec/fileformat/file_format/elf/elf_format.h)
- [include/retdec/fileformat/file_format/file_format.h](include/retdec/fileformat/file_format/file_format.h)
- [include/retdec/fileformat/file_format/pe/pe_format.h](include/retdec/fileformat/file_format/pe/pe_format.h)
- [include/retdec/fileformat/types/note_section/elf_core.h](include/retdec/fileformat/types/note_section/elf_core.h)
- [src/fileformat/file_format/elf/elf_format.cpp](src/fileformat/file_format/elf/elf_format.cpp)
- [src/fileformat/file_format/file_format.cpp](src/fileformat/file_format/file_format.cpp)
- [src/fileformat/file_format/pe/pe_format.cpp](src/fileformat/file_format/pe/pe_format.cpp)
- [src/fileformat/types/note_section/elf_core.cpp](src/fileformat/types/note_section/elf_core.cpp)
- [src/fileinfo/CMakeLists.txt](src/fileinfo/CMakeLists.txt)
- [src/fileinfo/file_detector/pe_detector.cpp](src/fileinfo/file_detector/pe_detector.cpp)
- [src/fileinfo/file_detector/pe_detector.h](src/fileinfo/file_detector/pe_detector.h)
- [src/fileinfo/file_information/file_information.cpp](src/fileinfo/file_information/file_information.cpp)
- [src/fileinfo/file_information/file_information.h](src/fileinfo/file_information/file_information.h)
- [src/fileinfo/file_information/file_information_types/elf_core.cpp](src/fileinfo/file_information/file_information_types/elf_core.cpp)
- [src/fileinfo/file_information/file_information_types/elf_core.h](src/fileinfo/file_information/file_information_types/elf_core.h)
- [src/fileinfo/file_information/file_information_types/file_information_types.h](src/fileinfo/file_information/file_information_types/file_information_types.h)
- [src/fileinfo/file_information/file_information_types/loader_info.cpp](src/fileinfo/file_information/file_information_types/loader_info.cpp)
- [src/fileinfo/file_information/file_information_types/loader_info.h](src/fileinfo/file_information/file_information_types/loader_info.h)
- [src/fileinfo/file_presentation/getters/plain_getters.h](src/fileinfo/file_presentation/getters/plain_getters.h)
- [src/fileinfo/file_presentation/getters/simple_getter/basic_plain_getter.cpp](src/fileinfo/file_presentation/getters/simple_getter/basic_plain_getter.cpp)
- [src/fileinfo/file_presentation/json_presentation.cpp](src/fileinfo/file_presentation/json_presentation.cpp)
- [src/fileinfo/file_presentation/json_presentation.h](src/fileinfo/file_presentation/json_presentation.h)
- [src/fileinfo/file_presentation/plain_presentation.cpp](src/fileinfo/file_presentation/plain_presentation.cpp)
- [src/fileinfo/file_presentation/plain_presentation.h](src/fileinfo/file_presentation/plain_presentation.h)

</details>



## Purpose and Scope

This page documents the file format parsing subsystem in RetDec. File format parsing is the first step in the decompilation pipeline. Its main responsibilities are:

- Detecting the input file's format (e.g., PE, ELF, Mach-O, COFF, Intel HEX, or raw binary)
- Extracting structural and semantic information from the file, such as architecture, endianness, sections, segments, symbols, imports, exports, resources, and metadata
- Providing a unified interface for downstream analysis and decompilation stages

The file format parsing system is implemented as a set of C++ classes, with a common abstraction (`FileFormat`) and format-specific subclasses (e.g., `PeFormat`, `ElfFormat`). These classes are responsible for reading the binary, parsing headers and tables, and exposing the extracted information through a consistent API.

For details on how this information is used in later stages, see page [3] (Disassembly and IR Generation). For unpacking, see page [6.2] (Tool Detection with YARA).

Sources:
- [include/retdec/fileformat/file_format/file_format.h:40-504]()
- [src/fileformat/file_format/file_format.cpp:121-177]()

## Supported File Formats

RetDec supports parsing the following executable file formats:

| Format      | Class Name      | Description                        | Typical Use Case                |
|-------------|----------------|------------------------------------|---------------------------------|
| PE          | `PeFormat`     | Portable Executable                | Windows executables, DLLs       |
| ELF         | `ElfFormat`    | Executable and Linkable Format     | Linux/Unix executables, SOs     |
| Mach-O      | `MachOFormat`  | Mach Object                        | macOS executables, libraries    |
| COFF        | `CoffFormat`   | Common Object File Format          | Object files                    |
| Intel HEX   | `IntelHexFormat`| ASCII text format                  | Embedded systems                |
| Raw Data    | `RawDataFormat`| Raw binary data                    | Unknown or undetectable formats |

Format detection and parser selection is performed automatically based on file content.

Sources:
- [src/fileformat/CMakeLists.txt:8-81]()
- [include/retdec/fileformat/file_format/file_format.h:40-504]()

## File Format Parser Architecture

RetDec uses an object-oriented architecture for file format parsing. The core abstraction is the `FileFormat` class, which defines a common interface for all format parsers. Each supported format implements a subclass that provides format-specific parsing logic.

### Class Hierarchy Diagram

```mermaid
classDiagram
    class "retdec::utils::ByteValueStorage"
    class "retdec::fileformat::FileFormat"
    class "retdec::fileformat::PeFormat"
    class "retdec::fileformat::ElfFormat"
    class "retdec::fileformat::MachOFormat"
    class "retdec::fileformat::CoffFormat"
    class "retdec::fileformat::IntelHexFormat"
    class "retdec::fileformat::RawDataFormat"

    "retdec::utils::ByteValueStorage" <|-- "retdec::fileformat::FileFormat"
    "retdec::fileformat::FileFormat" <|-- "retdec::fileformat::PeFormat"
    "retdec::fileformat::FileFormat" <|-- "retdec::fileformat::ElfFormat"
    "retdec::fileformat::FileFormat" <|-- "retdec::fileformat::MachOFormat"
    "retdec::fileformat::FileFormat" <|-- "retdec::fileformat::CoffFormat"
    "retdec::fileformat::FileFormat" <|-- "retdec::fileformat::IntelHexFormat"
    "retdec::fileformat::FileFormat" <|-- "retdec::fileformat::RawDataFormat"
```

Sources:
- [include/retdec/fileformat/file_format/file_format.h:40-504]()
- [include/retdec/fileformat/file_format/pe/pe_format.h:28-174]()
- [include/retdec/fileformat/file_format/elf/elf_format.h:30-160]()

### Key Code Entities and Responsibilities

| Class Name                | File Path                                               | Responsibility                                      |
|---------------------------|--------------------------------------------------------|-----------------------------------------------------|
| `FileFormat`              | include/retdec/fileformat/file_format/file_format.h     | Abstract base for all format parsers                |
| `PeFormat`                | include/retdec/fileformat/file_format/pe/pe_format.h    | PE/COFF parsing, Windows-specific features          |
| `ElfFormat`               | include/retdec/fileformat/file_format/elf/elf_format.h  | ELF parsing, Unix-specific features                 |
| `MachOFormat`             | (not shown)                                            | Mach-O parsing                                      |
| `CoffFormat`              | (not shown)                                            | COFF parsing                                        |
| `IntelHexFormat`          | (not shown)                                            | Intel HEX parsing                                   |
| `RawDataFormat`           | (not shown)                                            | Fallback for unknown/undetectable formats           |

Sources:
- [include/retdec/fileformat/file_format/file_format.h:40-504]()
- [include/retdec/fileformat/file_format/pe/pe_format.h:28-174]()
- [include/retdec/fileformat/file_format/elf/elf_format.h:30-160]()

## Format Detection and Parsing Process

When a file is provided, RetDec performs format detection and dispatches to the appropriate parser. The process is as follows:

### Format Detection and Dispatch Flow

```mermaid
flowchart TD
    "InputFile"["Input File"] --> "DetectFormat"["Format Detection (fileinfo/file_detector/*)"]
    "DetectFormat" --> "SelectParser"{"Identify Format"}
    "SelectParser" -->|"PE"| "PeFormat"["PeFormat (src/fileformat/file_format/pe/pe_format.cpp)"]
    "SelectParser" -->|"ELF"| "ElfFormat"["ElfFormat (src/fileformat/file_format/elf/elf_format.cpp)"]
    "SelectParser" -->|"MachO"| "MachOFormat"
    "SelectParser" -->|"COFF"| "CoffFormat"
    "SelectParser" -->|"IntelHEX"| "IntelHexFormat"
    "SelectParser" -->|"Unknown"| "RawDataFormat"

    "PeFormat" --> "ParsePEHeaders"["Parse Headers"]
    "PeFormat" --> "ParsePESections"["Parse Sections"]
    "PeFormat" --> "ParsePEImports"["Parse Imports/Exports"]
    "PeFormat" --> "ParsePEResources"["Parse Resources"]

    "ElfFormat" --> "ParseELFHeaders"["Parse ELF Headers"]
    "ElfFormat" --> "ParseELFSections"["Parse Sections/Segments"]
    "ElfFormat" --> "ParseELFSymbols"["Parse Symbols/Relocations"]
    "ElfFormat" --> "ParseELFDynamic"["Parse Dynamic Sections"]

    "ParsePEHeaders" --> "FileInformation"
    "ParsePESections" --> "FileInformation"
    "ParsePEImports" --> "FileInformation"
    "ParsePEResources" --> "FileInformation"
    "ParseELFHeaders" --> "FileInformation"
    "ParseELFSections" --> "FileInformation"
    "ParseELFSymbols" --> "FileInformation"
    "ParseELFDynamic" --> "FileInformation"
    "MachOFormat" --> "FileInformation"
    "CoffFormat" --> "FileInformation"
    "IntelHexFormat" --> "FileInformation"
    "RawDataFormat" --> "FileInformation"

    "FileInformation" --> "NextStage"["To Next Stage in Decompilation Pipeline"]
```

Sources:
- [src/fileinfo/fileinfo.cpp:258-281]()
- [src/fileformat/file_format/file_format.cpp:121-177]()
- [src/fileinfo/file_detector/pe_detector.cpp:31-53]()

## Common Interface: `FileFormat` Class

All file format parsers in RetDec inherit from the `FileFormat` class, which defines a unified interface for:

- File content access (bytes, nibbles, words)
- Section and segment enumeration and lookup
- Symbol, import, export, and resource access
- Address/offset translation
- File hash computation (CRC32, MD5, SHA256)
- Loader error reporting and anomaly tracking

### Key Methods and Responsibilities

| Method Group         | Example Methods                        | Description                                  |
|----------------------|----------------------------------------|----------------------------------------------|
| Format Detection     | `isPe()`, `isElf()`, `getFileFormat()` | Identify file type and characteristics       |
| Byte Access          | `getBytes()`, `getNibbleLength()`      | Access raw file content                      |
| Section/Segment      | `getSection()`, `getSegment()`         | Enumerate and query sections/segments        |
| Address Translation  | `getOffsetFromAddress()`, `getAddressFromOffset()` | Convert between file offsets and addresses   |
| Symbol/Relocation    | `getSymbol()`, `getRelocation()`       | Access symbol and relocation information     |
| Resource Access      | `getResourceTree()`                    | Access resource tree (PE)                    |
| Error Handling       | `getLoaderErrorInfo()`                 | Structured error reporting                   |

The base class also manages file loading from different sources (file path, stream, buffer), and provides a consistent API for downstream consumers.

Sources:
- [include/retdec/fileformat/file_format/file_format.h:40-504]()
- [src/fileformat/file_format/file_format.cpp:121-177]()

## Format-Specific Implementations

### PE Format Parsing (`PeFormat`)

The `PeFormat` class implements parsing for Windows PE (Portable Executable) files. It uses the PeLib library for low-level parsing and provides high-level access to:

- DOS and PE headers
- Section table
- Import and export tables
- Resource table and resource tree
- Rich header (for compiler detection)
- Digital signature/certificate table (Authenticode)
- .NET metadata and managed code features
- Visual Basic-specific structures
- TLS (Thread Local Storage) information
- PDB (debug) information

#### PE Format Parsing: Code Entity Diagram

```mermaid
flowchart TD
    "PeFormat"["PeFormat (src/fileformat/file_format/pe/pe_format.cpp)"]
    "PeLib::PeFileT"["PeLib::PeFileT"]
    "PeFormatParser"["PeFormatParser"]
    "FileFormat"["FileFormat"]

    "PeFormat" --> "PeLib::PeFileT"
    "PeFormat" --> "PeFormatParser"
    "PeFormat" --> "FileFormat"
    "PeFormat" --> "loadRichHeader"
    "PeFormat" --> "loadSections"
    "PeFormat" --> "loadImports"
    "PeFormat" --> "loadExports"
    "PeFormat" --> "loadResources"
    "PeFormat" --> "loadCertificates"
    "PeFormat" --> "loadDotnetHeaders"
    "PeFormat" --> "loadVisualBasicHeader"
```

Sources:
- [src/fileformat/file_format/pe/pe_format.cpp:534-656]()
- [include/retdec/fileformat/file_format/pe/pe_format.h:28-174]()

### ELF Format Parsing (`ElfFormat`)

The `ElfFormat` class implements parsing for ELF (Executable and Linkable Format) files, common on Unix-like systems. It uses the ELFIO library and provides access to:

- ELF headers, section headers, and segment headers
- Section and segment tables
- Symbol and relocation tables
- Dynamic sections and dynamic linking information
- ELF notes and core dump information
- Architecture-specific relocation handling
- TELFHASH computation for library identification

#### ELF Format Parsing: Code Entity Diagram

```mermaid
flowchart TD
    "ElfFormat"["ElfFormat (src/fileformat/file_format/elf/elf_format.cpp)"]
    "ELFIO::elfio"["ELFIO::elfio"]
    "FileFormat"["FileFormat"]

    "ElfFormat" --> "ELFIO::elfio"
    "ElfFormat" --> "FileFormat"
    "ElfFormat" --> "loadSections"
    "ElfFormat" --> "loadSegments"
    "ElfFormat" --> "loadSymbols"
    "ElfFormat" --> "loadRelocations"
    "ElfFormat" --> "loadDynamicSegmentSection"
    "ElfFormat" --> "loadNotes"
    "ElfFormat" --> "loadCoreInfo"
    "ElfFormat" --> "loadTelfhash"
```

Sources:
- [src/fileformat/file_format/elf/elf_format.cpp:804-1058]()
- [include/retdec/fileformat/file_format/elf/elf_format.h:30-160]()

## Extracted Information

The file format parsing stage populates a `FileInformation` object with all relevant data extracted from the binary. This object is used by all subsequent analysis and decompilation stages.

### Extracted Data Model

```mermaid
flowchart TD
    "FileFormat"["FileFormat"]
    "PeFormat"["PeFormat"]
    "ElfFormat"["ElfFormat"]
    "FileInformation"["FileInformation (src/fileinfo/file_information/file_information.h)"]

    "FileFormat" --> "FileInformation"
    "PeFormat" --> "FileInformation"
    "ElfFormat" --> "FileInformation"

    "FileInformation" --> "FileHeader"
    "FileInformation" --> "SectionTable"
    "FileInformation" --> "SegmentTable"
    "FileInformation" --> "ImportTable"
    "FileInformation" --> "ExportTable"
    "FileInformation" --> "ResourceTable"
    "FileInformation" --> "SymbolTables"
    "FileInformation" --> "RelocationTables"
    "FileInformation" --> "DynamicSections"
    "FileInformation" --> "StringTable"
    "FileInformation" --> "RichHeader"
    "FileInformation" --> "DebugInfo"
    "FileInformation" --> "Certificates"
    "FileInformation" --> "DotNetInfo"
    "FileInformation" --> "TlsInfo"
    "FileInformation" --> "LoaderErrorInfo"
    "FileInformation" --> "Anomalies"
```

Key fields in `FileInformation` include:

- File format, architecture, endianness, entry point, image base
- Section and segment tables
- Import/export/resource tables
- Symbol and relocation tables
- Dynamic linking information
- Strings, rich header, debug info, certificates, .NET info, TLS info
- Loader error info and anomaly reports

Sources:
- [src/fileinfo/file_information/file_information.h:24-674]()
- [src/fileinfo/file_information/file_information.cpp:94-1128]()

## Integration with the Decompilation Pipeline

File format parsing is the entry point to the RetDec decompilation pipeline. The extracted `FileInformation` is consumed by all subsequent stages.

### Pipeline Integration Diagram

```mermaid
flowchart TD
    "InputBinaryFile"["Input Binary File"] --> "FileFormatParsing"["File Format Parsing (FileFormat, PeFormat, ElfFormat, etc.)"]
    "FileFormatParsing" -->|"FileInformation"| "Unpacking"["Unpacking"]
    "FileFormatParsing" -->|"Architecture, Sections, Entry Point"| "Disassembly"["Disassembly"]
    "FileFormatParsing" -->|"Imports, Exports, Rich Header"| "SignatureRecognition"["Signature Recognition"]
    "FileFormatParsing" -->|"Symbols, Imports, Exports"| "IRGeneration"["LLVM IR Generation"]

    "Unpacking" --> "Disassembly"
    "SignatureRecognition" --> "MetadataExtraction"["Metadata Extraction"]
    "Disassembly" --> "IRGeneration"
    "IRGeneration" --> "IROptimization"["IR Optimization"]
    "IROptimization" --> "HLLGeneration"["High-Level Code Generation"]
    "MetadataExtraction" --> "HLLGeneration"
```

Sources:
- [src/fileinfo/fileinfo.cpp:416-468]()
- System architecture diagrams (see repo documentation)

## Error Handling and Robustness

File format parsers are designed to handle corrupted, malformed, or unusual binaries robustly. Key error handling features include:

- **Structured error reporting**: Loader errors are captured in a `LoaderErrorInfo` structure and exposed to the user.
- **Partial parsing**: Parsers attempt to extract as much information as possible, even if some parts of the file are invalid.
- **PE loader errors**: Special handling for Windows PE loader errors, including user-friendly messages and loadability hints.

Example loader error output (for PE):

```json
{
  "loaderError": {
    "code": 1,
    "code_text": "IMAGE_FILE_CORRUPT",
    "description": "The file is possibly corrupted.",
    "loadable_anyway": "true"
  }
}
```

Sources:
- [src/fileinfo/file_presentation/json_presentation.cpp:177-200]()
- [src/fileformat/file_format/pe/pe_format.cpp:582-591]()

## Anomaly Detection

The file format parsers also check for anomalies that might indicate malware or corrupted binaries:

1. **Section anomalies**: Unusual section names, overlapping sections, weird permissions
2. **Import anomalies**: Suspicious imports, obfuscated import names
3. **Resource anomalies**: Unusual resource types or structures
4. **Header anomalies**: Inconsistencies in header fields

These anomalies are reported in the output to help analysts identify suspicious files.

Sources:
- [src/fileformat/file_format/pe/pe_format.cpp:107-108]()
- [src/fileformat/file_format/pe/pe_format.cpp:242-331]()

---

