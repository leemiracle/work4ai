<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenAllegroParser · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/src/Parser.cpp](lib/src/Parser.cpp)

</details>



## Purpose and Scope

This document provides a high-level introduction to the OpenAllegroParser project, explaining its purpose, architecture, and capabilities. It serves as the entry point for understanding the codebase and navigating to more detailed documentation.

For detailed build instructions, see [Getting Started](#2). For information about the binary parsing implementation, see [Binary Parsing System](#3). For the data structures that represent parsed content, see [Data Model](#4).

**Sources:** [README.md:1-19]()

## What is OpenAllegroParser?

OpenAllegroParser is a C++17 library that parses proprietary binary file formats used by Cadence Allegro PCB design tools. The library extracts padstack definitions, board layouts, symbols, and other PCB design data from these binary formats and can export them to human-readable XML or programmatically accessible data structures.

The project consists of three primary components:

| Component | Language | Purpose |
|-----------|----------|---------|
| Core Library (`lib/`) | C++ | Binary parsing engine and data model |
| Command-Line Interface (`cli/`) | C++ | Standalone executable for file conversion |
| Python Automation Tools | Python | Parameter discovery and batch processing |

**Sources:** [README.md:1-19](), [lib/src/Parser.cpp:1-22]()

## System Architecture

The following diagram shows the major components in the codebase and their relationships using actual class and file names:

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["OpenAllegroParser-cli<br/>(cli/src/main.cpp)"]
        PyScript["Python Scripts<br/>find_parameter_set.py<br/>pad_to_pxml.py"]
    end
    
    subgraph "Core Library (lib/)"
        Parser["Parser Class<br/>(lib/src/Parser.cpp)"]
        DataStream["DataStream Class<br/>(lib/include/DataStream.hpp)"]
        PadFile["PadFile Structure<br/>(lib/include/PadFile.hpp)"]
        XmlGenerator["XmlGenerator Class<br/>(lib/src/XmlGenerator.cpp)"]
    end
    
    subgraph "Domain Types"
        Pad["Pad Class<br/>(lib/include/Pad.hpp)"]
        Enums["Enumerations:<br/>PadstackUsage<br/>HoleType<br/>Drillmethod<br/>Units<br/>Figure"]
        Symbol["Symbol Structure<br/>(lib/include/Symbol.hpp)"]
    end
    
    subgraph "Input/Output"
        BinaryFiles["Binary Files<br/>*.pad, *.brd, *.mdd, etc."]
        XMLFiles["XML Files<br/>*.pxml"]
        ZIPArchives["Extracted ZIP Archives"]
    end
    
    CLI --> Parser
    PyScript -.-> CLI
    
    Parser --> DataStream
    DataStream --> BinaryFiles
    
    Parser --> PadFile
    PadFile --> Pad
    PadFile --> Enums
    PadFile --> Symbol
    
    XmlGenerator --> PadFile
    XmlGenerator --> XMLFiles
    
    Parser --> ZIPArchives
```

**Sources:** [lib/src/Parser.cpp:1-939](), [README.md:45-64]()

## Core Components

### Parser

The `Parser` class is the primary interface for reading Cadence binary files. It handles file type detection, ZIP extraction, and orchestrates the parsing workflow.

**Key Methods:**
- `Parser::Parser(const fs::path&)` - Constructor that opens a file and detects its type
- `Parser::readPadFile(unknownParam)` - Parses a `.pad` file into a `PadFile` structure
- `Parser::getFileTypeByExtension()` - Maps file extensions to `FileType` enum values
- `Parser::exportZipFiles()` - Extracts embedded ZIP archives

**Sources:** [lib/src/Parser.cpp:27-76](), [lib/src/Parser.cpp:364-939]()

### DataStream

The `DataStream` class abstracts sequential binary data reading with validation capabilities. It provides type-safe methods for reading integers, strings, and byte sequences while tracking the current file offset.

**Key Methods:**
- `readUint8()`, `readUint16()`, `readUint32()`, `readInt32()` - Typed data reading
- `readStrZeroTerm4BytePad()` - Reads null-terminated strings with 4-byte alignment
- `assumeData()`, `assumeZero()` - Validation methods for expected byte patterns

**Sources:** [lib/src/Parser.cpp:15](), [lib/src/Parser.cpp:374-932]()

### PadFile

The `PadFile` structure represents a complete padstack definition with all its properties, layers, drill specifications, and metadata. It serves as the in-memory representation of a parsed `.pad` file.

**Key Properties:**
- `swVersion`, `accuracy`, `unit` - File metadata
- `preDefLayers`, `usrDefLayers` - Collections of `Pad` objects defining layer geometry
- `drillmethod`, `holeType`, `plated` - Drill configuration
- `finished_size`, `positivetolerance`, `negativetolerance` - Dimensional specifications
- `dateTime1` through `dateTime6` - Timestamp audit trail

**Sources:** [lib/src/Parser.cpp:368-938]()

### XmlGenerator

The `XmlGenerator` class converts `PadFile` objects into XML format compatible with Cadence Padstack Editor. It handles version-specific format differences and coordinate system conversions.

**Sources:** [README.md:18](), [README.md:335-344]()

## Supported File Formats

The library recognizes the following Cadence Allegro file extensions:

| Extension | Type | Description |
|-----------|------|-------------|
| `.brd` | `FileType::brd` | Board database |
| `.mdd` | `FileType::mdd` | Module definition |
| `.dra` | `FileType::dra` | Drawing |
| `.psm` | `FileType::psm` | Package symbol |
| `.ssm` | `FileType::ssm` | Shape symbol |
| `.fsm` | `FileType::fsm` | Flash symbol |
| `.osm` | `FileType::osm` | Format symbol |
| `.bsm` | `FileType::bsm` | Mechanical symbol |
| `.pad` | `FileType::pad` | Padstack definition |

**Current Implementation Status:** The `.pad` format parser is the most mature component. Other formats have basic file type detection but require additional implementation work.

**Sources:** [lib/src/Parser.cpp:44-76](), [README.md:8-20]()

## Parsing Pipeline

The following diagram shows the data flow through the parsing system using actual function names and data structures:

```mermaid
graph LR
    subgraph "Input Stage"
        File["Binary File<br/>example.pad"]
        Constructor["Parser::Parser()<br/>line 27-35"]
    end
    
    subgraph "File Detection"
        GetType["Parser::getFileTypeByExtension()<br/>line 44-76"]
        OpenFile["Parser::openFile()<br/>line 133-148"]
        DetectZip["Parser::gotoNextZip()<br/>line 162-179"]
    end
    
    subgraph "Parsing Stage"
        ReadPadFile["Parser::readPadFile()<br/>line 364-939"]
        DataStreamOps["DataStream operations:<br/>readUint32()<br/>readStrZeroTerm4BytePad()<br/>assumeData()"]
        ReadPad["Parser::readPad()<br/>line 268-346"]
        ReadSymbol["Parser::readSymbol()<br/>line 349-361"]
    end
    
    subgraph "Output Stage"
        PadFileStruct["PadFile Structure<br/>populated object"]
        ExportZip["Parser::exportZip()<br/>line 182-265"]
        Print["Terminal Output"]
    end
    
    File --> Constructor
    Constructor --> GetType
    Constructor --> OpenFile
    OpenFile --> DetectZip
    
    DetectZip --> ReadPadFile
    ReadPadFile --> DataStreamOps
    ReadPadFile --> ReadPad
    ReadPadFile --> ReadSymbol
    
    ReadPadFile --> PadFileStruct
    ReadPadFile --> ExportZip
    ReadPadFile --> Print
```

**Sources:** [lib/src/Parser.cpp:27-939]()

## Use Cases

### 1. Command-Line File Conversion
Convert binary `.pad` files to XML format for viewing or editing in text editors:
```bash
./OpenAllegroParser-cli --input file.pad --export
```

### 2. ZIP Archive Extraction
Extract embedded ZIP files containing additional design data:
```bash
./OpenAllegroParser-cli --input file.pad --extract --output out/
```

### 3. Library Integration
Link against the shared library to programmatically parse files in custom applications. The `Parser` class provides the primary API for file access.

### 4. Automated Parameter Discovery
Use Python scripts to discover the correct parsing parameters for files with dynamic structure sizes. See [Parameter Discovery System](#6) for details.

**Sources:** [README.md:67-360]()

## Parameter Discovery Challenge

A unique aspect of this project is the parameter discovery system required for `.pad` files. These files contain dynamically-sized structures where the size cannot be calculated from file metadata alone. The `unknownParam` structure configures parsing behavior:

```mermaid
graph TB
    Problem["Dynamic Structure Sizes<br/>in *.pad Files"]
    
    unknownParam["unknownParam Configuration<br/>struct in Parser"]
    
    subgraph "Parameters"
        bool1["bool1<br/>Affects drill parsing<br/>line 602-606"]
        bool2["bool2<br/>Selects layer list<br/>line 273, 775"]
        additionalStr2["additionalStr2<br/>String table size<br/>line 556"]
    end
    
    FindScript["find_parameter_set.py<br/>Brute-force search<br/>3060 combinations"]
    
    Problem --> FindScript
    FindScript --> unknownParam
    unknownParam --> bool1
    unknownParam --> bool2
    unknownParam --> additionalStr2
    
    bool1 --> ParserLogic["Parser::readPadFile()<br/>line 602-606"]
    bool2 --> ParserLogic2["Parser::readPad()<br/>line 273"]
    additionalStr2 --> ParserLogic3["String list loop<br/>line 556"]
```

The Python script `find_parameter_set.py` systematically tests parameter combinations until finding one that allows successful parsing without errors.

**Sources:** [README.md:71-83](), [lib/src/Parser.cpp:273](), [lib/src/Parser.cpp:556](), [lib/src/Parser.cpp:602-606](), [lib/src/Parser.cpp:775]()

## Technology Stack

The project uses the following external libraries managed through vcpkg:

| Library | Purpose | Used In |
|---------|---------|---------|
| Boost | Command-line option parsing | CLI |
| fmt | String formatting | Core library |
| libzippp | ZIP archive handling | Parser |
| TinyXML2 | XML generation | XmlGenerator |
| spdlog | Structured logging | Core library |
| magic_enum | Enum-to-string conversion | Data model |
| nameof | Reflection utilities | Data model |
| Catch2 | Unit testing framework | Tests |

**Sources:** [README.md:52-63]()

## Testing and Quality Assurance

The project includes a comprehensive test suite with 54+ test cases covering various file formats and parsing scenarios. Continuous integration runs on GitHub Actions, automatically building and testing all commits.

**Validation Techniques:**
- `DataStream::assumeData()` - Validates expected byte sequences
- `DataStream::assumeZero()` - Ensures zero-padding is correct
- Exception-based error handling with detailed messages
- Structured logging via spdlog for debugging

For detailed information about the test infrastructure, see [Testing and Quality Assurance](#7).

**Sources:** [lib/src/Parser.cpp:374-932]()

## Related Projects

OpenAllegroParser has a complementary project **OpenOrCadParser** (https://github.com/Werni2A/OpenOrCadParser) that focuses on parsing OrCAD file formats. Together, these projects provide comprehensive support for Cadence PCB design file formats.

**Sources:** [README.md:6](), [README.md:364-366]()

## Quick Start

To use OpenAllegroParser:

1. **Build the project** (see [Building from Source](#2.1))
2. **Run parameter discovery** for your `.pad` file (see [Using find_parameter_set.py](#6.2))
3. **Parse the file** with the discovered parameters:
   ```bash
   ./OpenAllegroParser-cli -i file.pad --bool1 --additionalStr2 5 -p
   ```
4. **Export to XML** by adding the `-x` flag

For detailed usage instructions, see [Command Line Usage](#2.2).

**Sources:** [README.md:45-360]()

---

