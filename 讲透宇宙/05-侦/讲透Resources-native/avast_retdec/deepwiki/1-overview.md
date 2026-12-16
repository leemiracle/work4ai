<!-- source: DeepWiki mcp.deepwiki.com · repo avast/retdec · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [Dockerfile.dev](Dockerfile.dev)
- [README.md](README.md)
- [src/pat2yara/modifications.cpp](src/pat2yara/modifications.cpp)
- [src/pat2yara/modifications.h](src/pat2yara/modifications.h)
- [src/pat2yara/processing.cpp](src/pat2yara/processing.cpp)

</details>



This page introduces RetDec, its core purpose as a retargetable machine-code decompiler, and provides a high-level overview of its system architecture.

## What is RetDec?

RetDec (Retargetable Decompiler) is an open-source machine-code decompiler developed by Avast. It is designed to transform binary executable files into readable high-level code, supporting a wide range of architectures and file formats. RetDec is based on LLVM and is not limited to any particular target architecture, operating system, or executable file format.

### Supported File Formats and Architectures

```mermaid
%% RetDec Supported Formats and Architectures
graph TD
    "InputFormats"["Supported File Formats"] --> "FormatDetails"["ELF, PE, Mach-O, COFF, AR, Intel HEX, Raw Machine Code"]
    "Architectures"["Supported Architectures"] --> "ArchDetails"["32-bit: x86, ARM, MIPS, PIC32, PowerPC; 64-bit: x86-64, ARM64"]
    "OutputLanguages"["Output Languages"] --> "LangDetails"["C, Python-like"]
```
Sources: [README.md:15-21]()

### Key Features

RetDec provides the following capabilities:

- Static analysis of executable files
- Compiler and packer detection
- Loading and instruction decoding
- Signature-based removal of statically linked library code
- Extraction and utilization of debugging information (DWARF, PDB)
- Reconstruction of instruction idioms
- Detection and reconstruction of C++ class hierarchies (RTTI, vtables)
- Demangling of symbols from C++ binaries (GCC, MSVC, Borland)
- Reconstruction of functions, types, and high-level constructs
- Integrated disassembler
- Output in C and Python-like languages
- Generation of call graphs, control-flow graphs, and statistics

Sources: [README.md:23-35]()

## High-Level System Architecture

RetDec is organized as a modular system, with each major subsystem responsible for a specific aspect of the decompilation process. The architecture is designed for extensibility and integration.

### Overall System Architecture

```mermaid
%% RetDec Overall System Architecture
graph TB
    subgraph "User Interface Layer"
        "CLI"["retdec-decompiler"]
        "FI"["retdec-fileinfo"]
        "UP"["retdec-unpacker"]
        "SCRIPTS"["Python Script Wrappers"]
    end

    subgraph "Core Analysis Engine"
        "B2L"["bin2llvmir (Binary → LLVM IR)"]
        "L2H"["llvmir2hll (LLVM IR → HLL)"]
        "CAP2LLVM"["capstone2llvmir (Instruction Translation)"]
        "DECODER"["Decoder (Control Flow Analysis)"]
    end

    subgraph "File Format Parsers"
        "PEFORMAT"["PE Format Parser"]
        "ELFFORMAT"["ELF Format Parser"]
        "FILEFORMAT"["Generic File Format"]
        "PELIB"["PeLib ImageLoader"]
    end

    subgraph "Analysis & Detection"
        "CPDETECT"["Compiler/Packer Detection"]
        "STACOFIN"["Static Code Finder"]
        "DEMANGLER"["Multi-Compiler Demangler"]
        "PATMATCH"["Pattern Matching"]
    end

    subgraph "External Dependencies"
        "LLVM"["LLVM Infrastructure"]
        "CAPSTONE"["Capstone Disassembly"]
        "YARA"["YARA Pattern Engine"]
        "RAPIDJSON"["RapidJSON"]
    end

    "CLI" --> "B2L"
    "FI" --> "FILEFORMAT"
    "SCRIPTS" --> "CLI"
    "SCRIPTS" --> "FI"

    "B2L" --> "CAP2LLVM"
    "B2L" --> "DECODER"
    "B2L" --> "L2H"

    "CAP2LLVM" --> "CAPSTONE"
    "DECODER" --> "LLVM"
    "L2H" --> "LLVM"

    "FILEFORMAT" --> "PEFORMAT"
    "FILEFORMAT" --> "ELFFORMAT"
    "PEFORMAT" --> "PELIB"

    "CPDETECT" --> "YARA"
    "STACOFIN" --> "YARA"
    "PATMATCH" --> "YARA"

    "B2L" --> "CPDETECT"
    "B2L" --> "STACOFIN"
    "B2L" --> "DEMANGLER"
```
Sources: [README.md:16-35](), [CHANGELOG.md:9-14]()

### Key Architectural Points

- **Command-Line Tools**: Main user interfaces (`retdec-decompiler`, `retdec-fileinfo`, `retdec-unpacker`)
- **Core Analysis Engine**: Handles binary-to-IR translation, IR-to-HLL translation, and control flow analysis
- **File Format Parsers**: Specialized modules for PE, ELF, and other formats
- **Analysis & Detection**: Systems for tool detection, static code analysis, and demangling
- **External Dependencies**: Integrates with LLVM, Capstone, YARA, and other libraries

Since version 5.0, RetDec is structured as a set of libraries, enabling integration with other tools and systems. Python scripts have been replaced by compiled binaries.

Sources: [CHANGELOG.md:9-14]()

## Decompilation Workflow

The decompilation process in RetDec is organized as a pipeline of well-defined stages, each handled by specific code entities and modules.

### Decompilation Pipeline Overview

```mermaid
%% RetDec Decompilation Pipeline with Code Entities
flowchart TD
    "InputFile"["Input Binary File"] --> "FileFormatDetection"["fileformat::detect()"]
    "FileFormatDetection" --> "Unpacking"["retdec-unpacker"]
    "Unpacking" --> "ToolDetection"["cpdetect::detect()"]
    "ToolDetection" --> "Disassembly"["capstone2llvmir::Disassembler"]
    "Disassembly" --> "Decoder"["bin2llvmir::Decoder"]
    "Decoder" --> "LLVMIR"["bin2llvmir::Module"]
    "LLVMIR" --> "IROptimization"["llvmir2hll::Optimizer"]
    "IROptimization" --> "HLLGeneration"["llvmir2hll::HLLWriter"]
    "HLLGeneration" --> "Output"["C/Python-like Output"]

    "FileFormatDetection" -- "Metadata" --> "Fileinfo"["retdec-fileinfo"]
```
Sources: [README.md:26-35](), [CHANGELOG.md:11-14]()

#### Key Steps and Code Entities

1. **Input Processing**: The binary file is analyzed for format and metadata using the `fileformat` library and `retdec-fileinfo`.
2. **Unpacking**: If the file is packed, `retdec-unpacker` is used to unpack it.
3. **Tool Detection**: The `cpdetect` module uses YARA and signature matching to identify compilers and packers.
4. **Disassembly and IR Generation**: The `capstone2llvmir` and `bin2llvmir` modules disassemble the binary and translate it to LLVM IR.
5. **IR Optimization**: The `llvmir2hll` optimizer performs analyses and transformations on the IR.
6. **High-Level Code Generation**: The `llvmir2hll::HLLWriter` generates high-level code (C or Python-like).

Sources: [README.md:26-35](), [CHANGELOG.md:11-14]()

## File Format Handling

RetDec supports multiple executable file formats through a unified abstraction layer, with specialized handlers for each format.

### File Format Parsing and Analysis

```mermaid
%% File Format Handling with Code Entities
graph TD
    "InputFile"["Input File"] --> "fileformat::FileFormat"
    "fileformat::FileFormat" --> "fileformat::PeFormat"
    "fileformat::FileFormat" --> "fileformat::ElfFormat"
    "fileformat::FileFormat" --> "fileformat::MachoFormat"
    "fileformat::FileFormat" --> "fileformat::IntelHexFormat"
    "fileformat::FileFormat" --> "fileformat::RawDataFormat"

    "fileformat::PeFormat" --> "pelib::ImageLoader"
    "fileformat::ElfFormat" --> "ELFIO"
    "fileformat::MachoFormat" --> "LLVM Object Library"

    subgraph "File Information Analysis"
        "fileformat::FileFormat" --> "SectionsAnalysis"["Sections Analysis"]
        "fileformat::FileFormat" --> "SymbolTablesAnalysis"["Symbol Tables Analysis"]
        "fileformat::FileFormat" --> "ImportTableAnalysis"["Import Table Analysis"]
        "fileformat::FileFormat" --> "ExportTableAnalysis"["Export Table Analysis"]
        "fileformat::FileFormat" --> "DebugInfoAnalysis"["Debug Information Analysis"]
    end
```
Sources: [README.md:18-19](), [CHANGELOG.md:86-91]()

The file format parsing subsystem extracts:

- Code sections and segments
- Symbol tables, imports, and exports
- Relocation information
- Debugging data

For more details, see [File Format Parsing](2).

## Tool and Compiler Detection

RetDec provides automated detection of compilers, packers, and other tools used to produce the binary, using a combination of YARA rules, binary signatures, and heuristics.

### Detection System Overview

```mermaid
%% Tool and Compiler Detection with Code Entities
graph TD
    "BinaryFile"["Binary File"] --> "cpdetect::Detector"
    "cpdetect::Detector" --> "yaracpp::YaraMatcher"
    "cpdetect::Detector" --> "SignatureMatcher"
    "cpdetect::Detector" --> "HeuristicDetector"

    "yaracpp::YaraMatcher" --> "YARA Rules"
    "SignatureMatcher" --> "Binary Signatures"
    "HeuristicDetector" --> "HeaderAnalysis"
    "HeuristicDetector" --> "StringAnalysis"
    "HeuristicDetector" --> "ImportTableAnalysis"

    "yaracpp::YaraMatcher" --> "DetectionResults"
    "SignatureMatcher" --> "DetectionResults"
    "HeuristicDetector" --> "DetectionResults"

    "DetectionResults" --> "CompilerIdentification"
    "DetectionResults" --> "PackerIdentification"
    "DetectionResults" --> "LanguageIdentification"
```
Sources: [CHANGELOG.md:37-39](), [CHANGELOG.md:90-91]()

Detection is essential for correct decompilation, as it enables RetDec to handle compiler-specific idioms and binary structures. For more details, see [Tool Detection with YARA](6.2).

## Library Structure

RetDec is implemented as a set of libraries, each responsible for a specific subsystem. Since version 5.0, RetDec can be used as a library in other applications.

| Library         | Purpose                                 |
|-----------------|-----------------------------------------|
| `retdec`        | Main decompilation library              |
| `fileformat`    | File format parsing and analysis        |
| `cpdetect`      | Compiler/packer detection               |
| `bin2llvmir`    | Binary to LLVM IR translation           |
| `llvmir2hll`    | LLVM IR to high-level language          |
| `yaracpp`       | C++ wrapper for YARA pattern matching   |
| `pelib`         | PE file format handling                 |
| `common`        | Common types and utilities              |

Sources: [CHANGELOG.md:12-14](), [CHANGELOG.md:113-117]()

## Integration Options

RetDec can be used in several ways:

1. **Standalone Tool**: Via command-line utilities such as `retdec-decompiler`
2. **Library**: Integrated into other CMake-based projects
3. **Plugin**: Through plugins for IDA Pro and Radare2

```mermaid
%% RetDec Integration Options
graph TD
    "RetDec" --> "StandaloneTools"["Standalone Tools"]
    "RetDec" --> "LibraryIntegration"["Library Integration"]
    "RetDec" --> "Plugins"["Tool Plugins"]

    "StandaloneTools" --> "retdec-decompiler"
    "StandaloneTools" --> "retdec-fileinfo"
    "StandaloneTools" --> "retdec-unpacker"

    "LibraryIntegration" --> "CMakeAPI"["CMake API"]
    "CMakeAPI" --> "ExternalApplications"

    "Plugins" --> "retdec-idaplugin"
    "Plugins" --> "retdec-r2plugin"
```
Sources: [README.md:114-131](), [README.md:337-339]()

To use RetDec as a library in your CMake projects, refer to the [Installation & Usage](1.2) section.

## Recent Developments

Recent changes in RetDec include:

- Support for 64-bit architectures
- Enhanced tool detection
- Improved file format handling
- Better decompilation quality and performance
- Reduced external dependencies

Sources: [CHANGELOG.md:8-81]()

## Related Projects

RetDec is part of a larger ecosystem:

- **retdec-idaplugin**: Embeds RetDec into IDA (Interactive Disassembler)
- **retdec-r2plugin**: Embeds RetDec into Radare2
- **retdec-regression-tests-framework**: A framework for writing and running regression tests
- **retdec-regression-tests**: A suite of regression tests
- **retdec-build-system-tests**: Tests for RetDec's build system and usage examples

Sources: [README.md:337-342]()

For more detailed information about specific components and subsystems, refer to the relevant sections in the wiki, starting with [Architecture](#1.1).

---

