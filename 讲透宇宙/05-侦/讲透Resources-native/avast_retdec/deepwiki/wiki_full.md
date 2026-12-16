# Page: Overview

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

# Page: Architecture

# Architecture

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



This page details the overall system architecture of RetDec, focusing on its major components and the data flow through the decompilation pipeline. RetDec is a retargetable machine-code decompiler based on LLVM, supporting multiple architectures and executable file formats.

For installation and usage, see page 1.2.

---

## High-Level System Architecture

RetDec is structured as a set of command-line tools and core libraries that together implement a multi-stage decompilation pipeline. The system is modular, with each stage responsible for a specific aspect of binary analysis or transformation.

### Diagram: "Overall RetDec System Architecture"

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["retdec-decompiler"]
        FI["retdec-fileinfo"] 
        UP["retdec-unpacker"]
        SCRIPTS["Python Script Wrappers"]
    end

    subgraph "Core Analysis Engine"
        B2L["bin2llvmir (Binary→LLVM IR)"]
        L2H["llvmir2hll (LLVM IR→HLL)"]
        CAP2LLVM["capstone2llvmir (Instruction Translation)"]
        DECODER["Decoder (Control Flow Analysis)"]
    end

    subgraph "File Format Parsers"
        PEFORMAT["PE Format Parser"]
        ELFFORMAT["ELF Format Parser"]
        FILEFORMAT["Generic File Format"]
        PELIB["PeLib ImageLoader"]
    end

    subgraph "Analysis & Detection"
        CPDETECT["Compiler/Packer Detection"]
        STACOFIN["Static Code Finder"]
        DEMANGLER["Multi-Compiler Demangler"]
        PATMATCH["Pattern Matching"]
    end

    subgraph "External Dependencies"
        LLVM["LLVM Infrastructure"]
        CAPSTONE["Capstone Disassembly"]
        YARA["YARA Pattern Engine"]
        RAPIDJSON["RapidJSON"]
    end

    CLI --> B2L
    FI --> FILEFORMAT
    SCRIPTS --> CLI
    SCRIPTS --> FI

    B2L --> CAP2LLVM
    B2L --> DECODER
    B2L --> L2H

    CAP2LLVM --> CAPSTONE
    DECODER --> LLVM
    L2H --> LLVM

    FILEFORMAT --> PEFORMAT
    FILEFORMAT --> ELFFORMAT
    PEFORMAT --> PELIB

    CPDETECT --> YARA
    STACOFIN --> YARA
    PATMATCH --> YARA

    B2L --> CPDETECT
    B2L --> STACOFIN
    B2L --> DEMANGLER
```

**Sources:** [README.md:15-36](), [CHANGELOG.md:12-14](), [CMakeLists.txt:4-7]()

## Command-Line Tools

RetDec provides several command-line tools as entry points to its analysis and decompilation capabilities:

| Tool | Description |
|------|-------------|
| `retdec-decompiler` | Main decompilation tool. Orchestrates the full pipeline from input binary to high-level code output. |
| `retdec-fileinfo` | Extracts and reports metadata and structure from binary files. |
| `retdec-unpacker` | Unpacks compressed or obfuscated executables prior to analysis. |
| `retdec-archive-decompiler` | Processes and decompiles archive files containing multiple binaries. |

The `retdec-decompiler` tool is the primary orchestrator, invoking the necessary libraries and managing data flow through the pipeline.

**Sources:** [README.md:67-70](), [README.md:82-84](), [README.md:97-99]()

## Decompilation Pipeline

The decompilation pipeline in RetDec is a multi-stage process that transforms a binary executable into high-level source code. Each stage is implemented by a set of libraries and classes, with clear data flow between them.

### Diagram: "File Analysis and Processing Pipeline"

```mermaid
graph TD
    INPUT["Binary File Input (PE/ELF/Mach-O/COFF)"] --> DETECTION["File Format Detection"]

    DETECTION --> PE_PATH["PE File Processing"]
    DETECTION --> ELF_PATH["ELF File Processing"]
    DETECTION --> OTHER_PATH["Other Format Processing"]

    PE_PATH --> PE_PARSER["PE Format Parser"]
    PE_PATH --> PE_IMAGELOADER["PeLib ImageLoader"]
    PE_PATH --> PE_DETECTOR["PE Tool Detector"]

    ELF_PATH --> ELF_PARSER["ELF Format Parser"]
    ELF_PATH --> ELF_CORE["ELF Core Analysis"]

    PE_PARSER --> FILE_INFO["FileInformation (Metadata Aggregation)"]
    ELF_PARSER --> FILE_INFO
    PE_DETECTOR --> FILE_INFO

    PE_DETECTOR --> YARA_RULES["YARA Rule Engine (Compiler/Packer Detection)"]

    FILE_INFO --> JSON_OUT["JSON Presentation"]
    FILE_INFO --> PLAIN_OUT["Plain Text Presentation"]

    YARA_RULES --> PATTERN_DB["Pattern Database (Installers/Packers/Compilers)"]

    FILE_INFO --> DECOMPILER["Decompilation Pipeline"]
    DECOMPILER --> BIN2LLVMIR["bin2llvmir (Binary to LLVM IR)"]
    BIN2LLVMIR --> LLVMIR2HLL["llvmir2hll (LLVM IR to HLL)"]
    LLVMIR2HLL --> OUTPUT["C/Python-like Output"]
```

**Pipeline Stages:**

1. **File Format Detection and Parsing**
   - Detects file type and parses headers, sections, and metadata.
   - Handles PE, ELF, Mach-O, COFF, and other formats.

2. **Unpacking and Tool Detection**
   - Unpacks packed binaries.
   - Detects compilers, packers, and installers using YARA and signature matching.

3. **Binary to LLVM IR Translation**
   - Disassembles code using Capstone.
   - Decodes instructions and translates to LLVM IR.

4. **LLVM IR Optimization**
   - Recovers stack variables, types, and control/data flow.
   - Applies IR-level optimizations.

5. **High-Level Code Generation**
   - Converts LLVM IR to high-level code (C or Python-like).
   - Formats and outputs the final code.

**Sources:** [src/bin2llvmir/optimizations/decoder/decoder.cpp:144-158](), [CHANGELOG.md:94-96](), [README.md:26-35]()

## Key Components and Code Entities

This section maps major system components to their primary code entities and describes their roles in the architecture.

### Diagram: "Decompilation Pipeline and Code Entities"

```mermaid
graph LR
    subgraph "Input Processing"
        BINARY["Binary File"]
        UNPACKER["retdec-unpacker"]
        LOADER["File Loader"]
    end

    subgraph "Static Analysis"
        FILEINFO["retdec-fileinfo"]
        CPDETECT["cpdetect"]
        STACOFIN["stacofin"]
        STRINGS["String Analysis"]
    end

    subgraph "Dynamic Discovery"
        DISASM["Capstone Disassembly"]
        CFG["Control Flow Graph"]
        DECODER["Decoder (src/bin2llvmir/optimizations/decoder/decoder.cpp)"]
        SYMBOLIC["SymbolicTree (src/bin2llvmir/analyses/symbolic_tree.cpp)"]
    end

    subgraph "Code Generation"
        LLVMIR["LLVM IR"]
        OPTIM["IR Optimizations"]
        DEMANGLER["Demangler"]
        HLWRITER["High-Level Writer"]
    end

    BINARY --> UNPACKER
    UNPACKER --> LOADER
    LOADER --> FILEINFO
    LOADER --> DISASM

    FILEINFO --> CPDETECT
    FILEINFO --> STACOFIN
    FILEINFO --> STRINGS

    DISASM --> CFG
    CFG --> DECODER
    DECODER --> SYMBOLIC

    DECODER --> LLVMIR
    LLVMIR --> OPTIM
    SYMBOLIC --> OPTIM
    STACOFIN --> OPTIM
    DEMANGLER --> OPTIM

    OPTIM --> HLWRITER
    HLWRITER --> OUTPUT["Final C Code"]
```

**Sources:** [src/bin2llvmir/optimizations/decoder/decoder.cpp:35-158](), [src/bin2llvmir/analyses/symbolic_tree.cpp:30-95](), [README.md:26-35]()

---

### Decoder

- **Class:** `Decoder`
- **Location:** `src/bin2llvmir/optimizations/decoder/decoder.cpp`
- **Role:** Decodes binary machine code into LLVM IR, handling control flow, jump targets, and architecture-specific translation.
- **Key Steps:**
  1. Initialize translation environment and jump targets.
  2. Decode instructions and build control flow graph.
  3. Translate instructions to LLVM IR using Capstone2LlvmIrTranslator.
  4. Architecture-specific handling for x86, ARM, ARM64, MIPS, PowerPC.

**Sources:** [src/bin2llvmir/optimizations/decoder/decoder.cpp:35-142](), [include/retdec/bin2llvmir/optimizations/decoder/decoder.h:41-340]()

---

### Capstone2LlvmIrTranslator

- **Component:** `Capstone2LlvmIrTranslator` and architecture-specific subclasses
- **Role:** Converts Capstone disassembly to LLVM IR for each supported architecture.
- **Location:** See `src/bin2llvmir/optimizations/decoder/decoder.cpp` and related files.

#### Diagram: "Capstone2LlvmIrTranslator and Architecture Mapping"

```mermaid
graph TD
    "AssemblyInstructions" --> "Capstone2LlvmIrTranslator"
    "Capstone2LlvmIrTranslator" --> "X86Translator"
    "Capstone2LlvmIrTranslator" --> "ARMTranslator"
    "Capstone2LlvmIrTranslator" --> "MIPSTranslator"
    "Capstone2LlvmIrTranslator" --> "PowerPCTranslator"
    "Capstone2LlvmIrTranslator" --> "PIC32Translator"

    "X86Translator" --> "CapstoneX86"
    "ARMTranslator" --> "CapstoneARM"
    "MIPSTranslator" --> "CapstoneMIPS"
    "PowerPCTranslator" --> "CapstonePPC"

    "X86Translator" --> "TranslateInstructions"
    "TranslateInstructions" --> "GenerateRegisters"
    "GenerateRegisters" --> "BuildCFG"
    "BuildCFG" --> "GenerateMetadata"
    "GenerateMetadata" --> "LLVMIR"
```

**Sources:** [README.md:27](), [src/bin2llvmir/optimizations/decoder/decoder.cpp:345-366]()

---

### SymbolicTree

- **Class:** `SymbolicTree`
- **Location:** `src/bin2llvmir/analyses/symbolic_tree.cpp`
- **Role:** Symbolic interpretation of LLVM values, used for:
  - Tracking values through memory
  - Resolving computed jump/call targets
  - Simplifying expressions for optimization

#### Diagram: "SymbolicTree Value Flow"

```mermaid
graph TD
    "LLVMValue" --> "SymbolicTreeConstruction"
    "SymbolicTreeConstruction" --> "ReachingDefinitionsAnalysis"
    "SymbolicTreeConstruction" --> "LinearControlFlow"
    "ReachingDefinitionsAnalysis" --> "TreeNode"
    "LinearControlFlow" --> "TreeNode"
    "TreeNode" --> "SimplifyNode"
    "SimplifyNode" --> "SolveMemoryLoads"
    "SolveMemoryLoads" --> "Analysis"
    "Analysis" --> "JumpTargetResolution"
    "Analysis" --> "PatternMatching"
    "Analysis" --> "Optimization"
```

**Sources:** [src/bin2llvmir/analyses/symbolic_tree.cpp:30-95](), [include/retdec/bin2llvmir/analyses/symbolic_tree.h:42-194]()

---

### File Format Handling

- **Library:** `fileformat`
- **Role:** Parses and extracts information from PE, ELF, Mach-O, Intel HEX, and raw binaries.
- **Key Classes:** `PeFormat`, `ElfFormat`, `MachoFormat`, `PeLib::ImageLoader`
- **Location:** See `src/fileformat/` and `src/peformat/`, `src/elfformat/`, `src/pelib/`

#### Diagram: "FileFormat Library and Parsers"

```mermaid
graph TD
    "InputFile" --> "FileFormat"
    "FileFormat" --> "PeFormat"
    "FileFormat" --> "ElfFormat"
    "FileFormat" --> "MachoFormat"
    "FileFormat" --> "IntelHexFormat"
    "FileFormat" --> "RawDataFormat"
    "PeFormat" --> "PeLib::ImageLoader"
    "ElfFormat" --> "ELFIO"
    "MachoFormat" --> "LLVMObjectLib"
    "PeFormat" --> "Sections"
    "PeFormat" --> "ImportTable"
    "PeFormat" --> "ExportTable"
    "PeFormat" --> "ResourceTable"
    "PeFormat" --> "DebugInfo"
    "ElfFormat" --> "Sections"
    "ElfFormat" --> "Segments"
    "ElfFormat" --> "SymbolTables"
    "ElfFormat" --> "RelocationTable"
    "ElfFormat" --> "DynamicTable"
    "ElfFormat" --> "StringTable"
```

**Sources:** [README.md:18](), [CHANGELOG.md:119-123]()

---

### Tool Identification

- **Library:** `cpdetect`
- **Role:** Identifies compilers, packers, and installers using YARA rules, binary signatures, and heuristics.
- **Key Files:** `src/pat2yara/modifications.h`, `src/pat2yara/processing.cpp`
- **Detection Methods:** YARA rule matching, binary signature matching, header/string/import analysis.

#### Diagram: "Tool Detection and YARA Integration"

```mermaid
graph TD
    "BinaryFile" --> "cpdetect"
    "cpdetect" --> "YARA_Matching"
    "cpdetect" --> "SignatureMatching"
    "cpdetect" --> "HeuristicDetection"
    "YARA_Matching" --> "YARA_Rules"
    "SignatureMatching" --> "BinarySignatures"
    "HeuristicDetection" --> "HeaderAnalysis"
    "HeuristicDetection" --> "StringAnalysis"
    "HeuristicDetection" --> "ImportTableAnalysis"
    "YARA_Matching" --> "CompilerIdentification"
    "YARA_Matching" --> "PackerIdentification"
    "YARA_Matching" --> "InstallerIdentification"
    "SignatureMatching" --> "CompilerIdentification"
    "SignatureMatching" --> "PackerIdentification"
    "HeuristicDetection" --> "CompilerIdentification"
    "HeuristicDetection" --> "LanguageIdentification"
```

**Sources:** [CHANGELOG.md:38-39](), [src/pat2yara/modifications.h:30-57](), [src/pat2yara/processing.cpp:118-206]()

## Library Architecture

RetDec is implemented as a set of modular C++ libraries, each responsible for a specific aspect of the decompilation process. These libraries can be used independently or as part of the full pipeline.

| Library             | Description                                      |
|---------------------|--------------------------------------------------|
| `fileformat`        | Executable file format parsing (PE, ELF, etc.)   |
| `cpdetect`          | Compiler and packer detection                    |
| `bin2llvmir`        | Binary code to LLVM IR translation               |
| `llvmir2hll`        | LLVM IR to high-level language (C, Python-like)  |
| `common`            | Shared data structures and utilities             |
| `capstone2llvmir`   | Capstone disassembly to LLVM IR translation      |
| `yaracpp`           | C++ interface to YARA pattern engine             |

These libraries are exposed via CMake targets and can be linked into other CMake-based projects.

**Sources:** [README.md:114-146](), [CMakeLists.txt:45-70]()

## Build System and Dependency Management

RetDec uses CMake as its build system, with support for external dependencies and cross-platform builds. Dependencies are managed using CMake's `ExternalProject_Add` and custom scripts.

### Diagram: "Build System and Dependency Management"

```mermaid
graph LR
    subgraph "Build Configuration"
        CMAKE["CMakeLists.txt (Root Build System)"]
        OPTIONS["cmake/options.cmake (Component Flags)"]
        DEPS_CMAKE["cmake/deps.cmake (Dependency Management)"]
    end

    subgraph "External Dependencies Builder"
        DEPS_DIR["deps/ (Third-party Libraries)"]
        LLVM_BUILD["deps/llvm/ (LLVM Build)"]
        YARA_BUILD["deps/yara/ (YARA Build)"]
        CAPSTONE_BUILD["deps/capstone/ (Capstone Build)"]
        OTHER_DEPS["Other Dependencies"]
    end

    subgraph "RetDec Components"
        FILEFORMAT_LIB["fileformat Library"]
        BIN2LLVMIR_LIB["bin2llvmir Library"]
        CONFIG_LIB["config Library"]
        TOOLS["Command-line Tools"]
    end

    subgraph "CI/CD Pipeline"
        GITHUB_CI["GitHub Actions CI"]
        TRAVIS["Travis CI"]
        DOCKER["Docker Builds"]
        RELEASE["Release Artifacts"]
    end

    CMAKE --> OPTIONS
    CMAKE --> DEPS_CMAKE
    DEPS_CMAKE --> DEPS_DIR

    DEPS_DIR --> LLVM_BUILD
    DEPS_DIR --> YARA_BUILD
    DEPS_DIR --> CAPSTONE_BUILD
    DEPS_DIR --> OTHER_DEPS

    LLVM_BUILD --> BIN2LLVMIR_LIB
    YARA_BUILD --> FILEFORMAT_LIB
    CAPSTONE_BUILD --> BIN2LLVMIR_LIB

    BIN2LLVMIR_LIB --> TOOLS
    FILEFORMAT_LIB --> TOOLS
    CONFIG_LIB --> TOOLS

    CMAKE --> GITHUB_CI
    GITHUB_CI --> DOCKER
    GITHUB_CI --> RELEASE
```

- All dependencies are built in a dedicated directory to avoid path length issues.
- The build process is automated for Linux, Windows, macOS, and FreeBSD.
- CI/CD is handled by GitHub Actions, Travis CI, and Docker.

**Sources:** [CMakeLists.txt:98-102](), [.travis.yml:31-38](), [Dockerfile:27-33](), [Dockerfile.dev:33-38]()

## Conclusion

RetDec's architecture is modular and flexible, allowing it to support multiple architectures and file formats. The decompilation process is divided into well-defined stages, with specialized components handling each stage. This design facilitates extension with new capabilities while maintaining the overall architecture.

Sources: [README.md:15-42](), [CHANGELOG.md:12-14]()

---

# Page: Installation & Usage

# Installation & Usage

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



This page describes how to install RetDec and use its main tools. For instructions on building from source, see page [1.3].

## Supported Platforms and Requirements

RetDec is available for the following operating systems:

- Windows 7 or later
- Linux
- macOS
- FreeBSD (experimental)

A full installation requires approximately 5–6 GB of disk space.

### Installation Methods

RetDec can be installed using either:

- **Pre-built packages**: Download and unpack a release or nightly build.
- **Build from source**: See [1.3] for detailed build instructions.

#### System Requirements Diagram

```mermaid
flowchart TD
    subgraph "InstallationMethods"
        Prebuilt["Pre-built Packages"]
        Source["Build from Source"]
    end
    subgraph "SupportedOS"
        OS["Operating Systems"]
        Win["Windows 7+"]
        Lin["Linux"]
        Mac["macOS"]
        BSD["FreeBSD (experimental)"]
        OS --> Win
        OS --> Lin
        OS --> Mac
        OS --> BSD
    end
    Prebuilt --> Install["RetDec Installation"]
    Source --> Install
    Install --> Binaries["RetDec Binaries and Support Files"]
```
Sources: [README.md:43-47](), [README.md:49]()

## Installing from Pre-built Packages

### Windows

1. Download and unpack a [stable](https://github.com/avast/retdec/releases) or nightly package.
2. Install [Microsoft Visual C++ Redistributable for Visual Studio 2017](https://support.microsoft.com/en-us/help/2977003/the-latest-supported-visual-c-downloads).
3. (Optional) Install:
   - [UPX](https://upx.github.io/) for UPX unpacking support
   - [Graphviz](https://graphviz.gitlab.io/_pages/Download/windows/graphviz-2.38.msi) for graph generation

### Linux

1. Download and unpack a [stable](https://github.com/avast/retdec/releases) or nightly package.
2. (Optional) Install:
   - [UPX](https://upx.github.io/)
   - [Graphviz](http://www.graphviz.org/)

For Debian/Ubuntu:
```
sudo apt-get install upx graphviz
```
For Fedora/RHEL:
```
sudo dnf install upx graphviz
```

### macOS

1. Download and unpack a [stable](https://github.com/avast/retdec/releases) or nightly package.
2. (Optional) Install:
   - [UPX](https://upx.github.io/)
   - [Graphviz](http://www.graphviz.org/)

Via Homebrew:
```
brew install upx graphviz
```

### FreeBSD (Experimental)

No pre-built packages are available. Build from source as described in [1.3].

Sources: [README.md:55-112]()

## Basic Usage

After installation, RetDec provides several command-line tools. The main tools are:

- `retdec-decompiler`: Decompiles binary files to C or Python-like code.
- `retdec-fileinfo`: Analyzes and reports on binary file structure and metadata.
- `retdec-unpacker`: Attempts to unpack packed executables.
- `retdec-archive-decompiler`: Decompiles static libraries and archives.

### Main Tools and Data Flow

```mermaid
flowchart TD
    subgraph "MainTools"
        Decompiler["retdec-decompiler"]
        Fileinfo["retdec-fileinfo"]
        Unpacker["retdec-unpacker"]
        ArchiveDecompiler["retdec-archive-decompiler"]
    end
    InputFile["Input Binary File"] --> Decompiler
    InputFile --> Fileinfo
    InputFile --> Unpacker
    InputArchive["Input Archive (.a/.lib)"] --> ArchiveDecompiler
    Unpacker --> Decompiler
    Decompiler --> DecompiledC["Decompiled C/Python Code"]
    Fileinfo --> AnalysisReport["File Analysis Report"]
    Unpacker --> UnpackedBinary["Unpacked Binary"]
    ArchiveDecompiler --> ArchiveC["Decompiled Archive Contents"]
```
Sources: [README.md:64-71](), [README.md:79-85](), [README.md:95-100](), [scripts/retdec-unpacker.py](), [scripts/retdec-archive-decompiler.py](), [scripts/retdec-fileinfo.py]()

### Using `retdec-decompiler`

The main decompilation tool is `retdec-decompiler`. Usage:

#### Windows
```
%RETDEC_INSTALL_DIR%\bin\retdec-decompiler.exe INPUT_FILE
```
#### Linux/macOS/FreeBSD
```
$RETDEC_INSTALL_DIR/bin/retdec-decompiler INPUT_FILE
```
Where `INPUT_FILE` is the binary to decompile.

#### Supported File Formats and Architectures

| File Format | Typical OS      |
|-------------|----------------|
| ELF         | Linux, Unix    |
| PE          | Windows        |
| Mach-O      | macOS          |
| COFF        | Various        |
| AR          | Archives       |
| Intel HEX   | Embedded       |
| Raw         | Any            |

| Architecture         | Bitness |
|----------------------|---------|
| Intel x86            | 32      |
| x86-64               | 64      |
| ARM                  | 32      |
| ARM64 (AArch64)      | 64      |
| MIPS                 | 32      |
| PIC32                | 32      |
| PowerPC              | 32      |

#### Decompilation Pipeline Overview

```mermaid
flowchart TD
    subgraph "retdec-decompiler Pipeline"
        Input["Input Binary File"] --> Detect["File Format Detection"]
        Detect --> Unpack["Unpacking (if needed)"]
        Unpack --> Disasm["Disassembly"]
        Disasm --> Bin2LLVMIR["bin2llvmir (Binary → LLVM IR)"]
        Bin2LLVMIR --> Opt["IR Optimization"]
        Opt --> LLVMIR2HLL["llvmir2hll (LLVM IR → HLL)"]
        LLVMIR2HLL --> Output["Output Files"]
    end
    Output --> CFile["C Code (.c)"]
    Output --> DSMFile["Disassembly (.dsm)"]
    Output --> JSONFile["Config (.json)"]
    Output --> LogFile["Log (.log)"]
```
Sources: [README.md:64-71](), [README.md:79-85](), [README.md:95-100](), [README.md:16-22](), [CMakeLists.txt](), [CHANGELOG.md:92-94]()

### Common Command-Line Options

| Option                        | Description                                      |
|-------------------------------|--------------------------------------------------|
| `--help`                      | Show help message                                |
| `--version`                   | Show version information                         |
| `-o`, `--output FILE`         | Output file name (default: INPUT_FILE.c)         |
| `--select-ranges RANGES`      | Decompile only specified code ranges             |
| `--select-functions FUNCS`    | Decompile only selected functions                |
| `--select-decode-only`        | Only decode, do not decompile                    |
| `--ar-index INDEX`            | Decompile object at index in archive             |
| `--ar-name NAME`              | Decompile object by name in archive              |
| `--generate-dsm`              | Generate disassembly file (.dsm)                 |
| `--generate-cg`               | Generate call graph                              |
| `--generate-cfgs`             | Generate control flow graphs for all functions   |
| `--silent`                    | Suppress standard output                         |
| `--cleanup`                   | Remove temporary files                           |
| `--max-memory LIMIT`          | Limit memory usage                               |
| `--max-memory-half-ram`       | Limit memory to half of system RAM               |

Sources: [README.md:70](), [README.md:85](), [README.md:100]()

### Output Files

| Extension | Description                                 |
|-----------|---------------------------------------------|
| `.c`      | Decompiled C source code                    |
| `.dsm`    | Disassembly (if `--generate-dsm` is used)   |
| `.json`   | Decompilation configuration and metadata    |
| `.log`    | Decompilation log                           |
| `.cg`     | Call graph (if `--generate-cg` is used)     |
| `.cfg`    | Control flow graphs (if `--generate-cfgs`)  |

Sources: [CHANGELOG.md:92-94]()

## Additional Tools

RetDec provides several specialized command-line tools:

### `retdec-fileinfo`

Analyzes executable files, detects compilers/packers, and displays metadata.

**Usage:**
```
$RETDEC_INSTALL_DIR/bin/retdec-fileinfo INPUT_FILE
```

| Option                  | Description                        |
|-------------------------|------------------------------------|
| `--json`                | Output in JSON format              |
| `--verbose`             | Verbose output                     |
| `--crypto`              | Search for cryptographic patterns  |
| `--strings`             | Print strings in the file          |
| `--use-external-patterns` | Use external YARA patterns       |

Sources: [scripts/retdec-fileinfo.py](), [CHANGELOG.md:86-92]()

### `retdec-unpacker`

Attempts to unpack packed executables.

**Usage:**
```
$RETDEC_INSTALL_DIR/bin/retdec-unpacker INPUT_FILE -o OUTPUT_FILE
```

| Option                    | Description                                 |
|---------------------------|---------------------------------------------|
| `-o, --output FILE`       | Output file (default: INPUT_FILE-unpacked)  |
| `-e, --extended-exit-codes` | Use extended exit codes                   |
| `--max-memory LIMIT`      | Limit memory usage                          |
| `--max-memory-half-ram`   | Limit memory to half of system RAM          |

Sources: [scripts/retdec-unpacker.py]()

### `retdec-archive-decompiler`

Decompiles static libraries (.a/.lib).

**Usage:**
```
$RETDEC_INSTALL_DIR/bin/retdec-archive-decompiler ARCHIVE_FILE
```

| Option      | Description                                 |
|-------------|---------------------------------------------|
| `--plain`   | List files in plain text                    |
| `--json`    | List files in JSON format                   |
| `--list`    | List files without decompiling              |
| `--`        | Pass extra arguments to the decompiler      |

Sources: [scripts/retdec-archive-decompiler.py]()

## Common Workflows

### Typical Usage Scenarios

```mermaid
flowchart TD
    subgraph "Workflows"
        Simple["Binary File"] --> Decomp["retdec-decompiler"] --> OutC["Decompiled C Code"]
        Packed["Packed Binary"] --> FI["retdec-fileinfo"] --> UPK["retdec-unpacker"] --> DEC["retdec-decompiler"] --> OutPacked["Decompiled C Code"]
        Archive["Archive (.a/.lib)"] --> List["retdec-archive-decompiler --list"] --> DecompA["retdec-archive-decompiler"] --> OutA["Multiple .c Files"]
    end
```

#### Simple Decompilation

```
retdec-decompiler input.exe
```
Produces `input.c`.

#### Analyzing and Decompiling a Packed Binary

1. Analyze:
   ```
   retdec-fileinfo input.exe
   ```
2. If packed, unpack:
   ```
   retdec-unpacker input.exe -o unpacked.exe
   ```
3. Decompile:
   ```
   retdec-decompiler unpacked.exe
   ```

#### Working with Archives

1. List contents:
   ```
   retdec-archive-decompiler library.a --list
   ```
2. Decompile all:
   ```
   retdec-archive-decompiler library.a
   ```
3. Decompile specific object:
   ```
   retdec-decompiler library.a --ar-index=0
   ```
   or
   ```
   retdec-decompiler library.a --ar-name=object.o
   ```

Sources: [README.md:64-71](), [README.md:79-85](), [README.md:95-100](), [scripts/retdec-unpacker.py](), [scripts/retdec-archive-decompiler.py]()

## Using RetDec in Docker

RetDec can be run in a containerized environment using Docker.

### Build Docker Image

To build the image from the repository:
```
docker build -t retdec - < Dockerfile
```
To build using a local copy:
```
docker build -t retdec:dev . -f Dockerfile.dev
```

### Run Container

To run the decompiler:
```
docker run --rm -v /path/to/local/directory:/destination retdec retdec-decompiler /destination/binary
```
Replace `/path/to/local/directory` with your local path. Output files will be written there.

Sources: [README.md:283-310](), [Dockerfile](), [Dockerfile.dev]()

## Installation Verification

To verify your installation, decompile a simple program:

```c
#include <stdio.h>
int main() {
  printf("hello world\n");
  return 0;
}
```
Compile and decompile:
```
gcc -o hello hello.c
retdec-decompiler hello
```
The output `hello.c` should contain a decompiled `main` function.

Sources: [.travis.yml:45-52]()

## Additional Resources

For more detailed information about RetDec, refer to the following resources:

- [RetDec Architecture](#1.1): Overview of RetDec's architecture and components
- [Building from Source](#1.3): Instructions for building RetDec from source
- [File Format Parsing](#2): Information about supported file formats
- [Disassembly and IR Generation](#3): Details about the disassembly process
- [High-Level Code Generation](#5): Information about generating high-level code

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-THIRD-PARTY](LICENSE-THIRD-PARTY)
- [cmake/GetGitRevisionDescription.cmake](cmake/GetGitRevisionDescription.cmake)
- [cmake/GetGitRevisionDescription.cmake.in](cmake/GetGitRevisionDescription.cmake.in)
- [cmake/options.cmake](cmake/options.cmake)
- [deps/CMakeLists.txt](deps/CMakeLists.txt)
- [deps/capstone/CMakeLists.txt](deps/capstone/CMakeLists.txt)
- [deps/capstone/retdec-system-capstone-config.cmake](deps/capstone/retdec-system-capstone-config.cmake)
- [deps/elfio/CMakeLists.txt](deps/elfio/CMakeLists.txt)
- [deps/googletest/CMakeLists.txt](deps/googletest/CMakeLists.txt)
- [deps/keystone/CMakeLists.txt](deps/keystone/CMakeLists.txt)
- [deps/llvm/CMakeLists.txt](deps/llvm/CMakeLists.txt)
- [deps/rapidjson/CMakeLists.txt](deps/rapidjson/CMakeLists.txt)
- [deps/tinyxml2/CMakeLists.txt](deps/tinyxml2/CMakeLists.txt)
- [deps/yara/CMakeLists.txt](deps/yara/CMakeLists.txt)
- [deps/yaramod/CMakeLists.txt](deps/yaramod/CMakeLists.txt)

</details>



This page provides a technical guide to building RetDec from source. It covers system requirements, dependency management, build configuration, and platform-specific notes. For installation from pre-built packages, see page 1.2.

## Prerequisites

Ensure your system meets the following requirements:

| Requirement      | Description                                      |
|------------------|--------------------------------------------------|
| C++ Compiler     | C++17 support (GCC, Clang, or MSVC)              |
| CMake            | Version 3.6 or newer                             |
| Git              | For cloning the repository and submodules        |
| Python           | Version 3.4 or newer (used in build process)     |
| Disk Space       | At least 4 GB free (LLVM is large)               |

### Platform-Specific Tools

- **Linux**: GCC/G++ or Clang, `make`, `cmake`, `git`, development libraries
- **macOS**: Xcode or Command Line Tools, `cmake`, `git`
- **Windows**: Visual Studio (C++ workload), `cmake`, Git for Windows

Sources: [cmake/deps.cmake:1-67](), [deps/llvm/CMakeLists.txt:1-260]()

## Getting the Source Code

Clone the repository:

```bash
git clone https://github.com/avast/retdec.git
cd retdec
```

Sources: [cmake/deps.cmake:1-67]()

## Build Process Overview

The build process for RetDec is managed by CMake and consists of several stages, including configuration, dependency build, and building RetDec itself.

**High-Level Build Process**

```mermaid
flowchart TD
    A["Clone Repository"] --> B["CMake Configuration"]
    B --> C["deps/CMakeLists.txt"]
    C --> D["Build External Dependencies"]
    D --> E["Build RetDec Components"]
    E --> F["Install RetDec (optional)"]
```

**Key Build System Files and Entities**

```mermaid
graph TD
    A["CMakeLists.txt (root)"] --> B["cmake/options.cmake"]
    A --> C["cmake/deps.cmake"]
    C --> D["deps/CMakeLists.txt"]
    D --> E["deps/llvm/CMakeLists.txt"]
    D --> F["deps/capstone/CMakeLists.txt"]
    D --> G["deps/yara/CMakeLists.txt"]
    D --> H["deps/yaramod/CMakeLists.txt"]
    D --> I["deps/googletest/CMakeLists.txt"]
```

Sources: [deps/CMakeLists.txt:1-29](), [cmake/deps.cmake:1-67]()

## Building RetDec

### Basic Build Steps

1. Create a build directory:

    ```bash
    mkdir build && cd build
    ```

2. Configure the project with CMake:

    ```bash
    cmake ..
    ```

3. Build the project:

    ```bash
    cmake --build . --parallel
    ```

4. (Optional) Install RetDec:

    ```bash
    cmake --build . --target install
    ```

Sources: [deps/llvm/CMakeLists.txt:1-260](), [deps/capstone/CMakeLists.txt:1-187]()

### Dependency Management

RetDec uses CMake's `ExternalProject_Add` to manage and build its dependencies. Dependencies are defined in `deps/CMakeLists.txt` and configured in their respective subdirectories.

**Dependency Integration and Code Entities**

```mermaid
graph TD
    "deps/CMakeLists.txt" --> "deps/llvm/CMakeLists.txt"
    "deps/CMakeLists.txt" --> "deps/capstone/CMakeLists.txt"
    "deps/CMakeLists.txt" --> "deps/yara/CMakeLists.txt"
    "deps/CMakeLists.txt" --> "deps/yaramod/CMakeLists.txt"
    "deps/CMakeLists.txt" --> "deps/googletest/CMakeLists.txt"
    "deps/CMakeLists.txt" --> "deps/keystone/CMakeLists.txt"
    "deps/CMakeLists.txt" --> "deps/elfio/CMakeLists.txt"
    "deps/CMakeLists.txt" --> "deps/tinyxml2/CMakeLists.txt"
    "deps/CMakeLists.txt" --> "deps/rapidjson/CMakeLists.txt"
```

Each dependency can be downloaded automatically or provided via a local directory. This is controlled by CMake variables such as `*_LOCAL_DIR` and `*_URL`.

Sources: [deps/CMakeLists.txt:1-29](), [deps/llvm/CMakeLists.txt:1-260](), [deps/capstone/CMakeLists.txt:1-187](), [deps/yara/CMakeLists.txt:1-225](), [deps/yaramod/CMakeLists.txt:1-144]()

## Configuration Options

RetDec exposes CMake options for customizing the build.

### General Build Options

| Option                        | Description                                 | Default   |
|-------------------------------|---------------------------------------------|-----------|
| `CMAKE_BUILD_TYPE`            | Build type (Debug, Release, etc.)           | Release   |
| `CMAKE_INSTALL_PREFIX`        | Installation directory                      | Platform  |
| `RETDEC_DOC`                  | Build documentation (Doxygen required)      | OFF       |
| `RETDEC_TESTS`                | Build tests                                 | OFF       |
| `RETDEC_DEV_TOOLS`            | Build developer tools                       | OFF       |
| `RETDEC_COMPILE_YARA`         | Compile YARA rules at install               | ON        |
| `RETDEC_MSVC_STATIC_RUNTIME`  | Use static MSVC runtime                     | OFF       |
| `RETDEC_USE_SYSTEM_CAPSTONE`  | Use system Capstone library                 | OFF       |

Sources: [cmake/options.cmake:1-529]()

### Component Selection

You can build only specific components using the `RETDEC_ENABLE` option:

```bash
cmake -DRETDEC_ENABLE="fileformat,fileinfo,bin2llvmir,llvmir2hll,capstone2llvmir,demangler" ..
```

Component flags are mapped to `RETDEC_ENABLE_*` variables in [cmake/options.cmake:13-108](). See the file for the full list of available components.

Sources: [cmake/options.cmake:13-108]()

### Dependency Configuration

Each dependency can be configured to use a local source or a custom URL:

| Option             | Description                                         |
|--------------------|-----------------------------------------------------|
| `*_LOCAL_DIR`      | Path to local dependency (e.g., `LLVM_LOCAL_DIR`)   |
| `*_URL`            | Custom URL for dependency archive                   |

Example:

```bash
cmake -DLLVM_LOCAL_DIR=/path/to/llvm -DCAPSTONE_LOCAL_DIR=/path/to/capstone ..
```

Sources: [deps/llvm/CMakeLists.txt:30-42](), [deps/capstone/CMakeLists.txt:53-61](), [deps/yaramod/CMakeLists.txt:16-24]()

## Platform-Specific Considerations

### Linux

Install required development packages:

```bash
# Debian/Ubuntu
sudo apt-get install build-essential cmake git python3 zlib1g-dev

# Fedora/RHEL
sudo dnf install gcc gcc-c++ cmake git python3 zlib-devel
```

### macOS

- Install Xcode or Command Line Tools:

    ```bash
    xcode-select --install
    ```

- The YARA build process sets the macOS SDK path automatically:

    ```cmake
    if(APPLE)
        execute_process(
            COMMAND xcrun --show-sdk-path
            OUTPUT_VARIABLE MACOS_SDK_PATH
            OUTPUT_STRIP_TRAILING_WHITESPACE
        )
        set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} --sysroot=${MACOS_SDK_PATH}")
    endif()
    ```

Sources: [deps/yara/CMakeLists.txt:54-62]()

### Windows

- Use Visual Studio with the C++ workload.
- CMake can generate Visual Studio solution files.
- To use static runtime linkage, set `RETDEC_MSVC_STATIC_RUNTIME=ON`.

    ```bash
    cmake -G "Visual Studio 16 2019" -A x64 ..
    ```

Sources: [deps/llvm/CMakeLists.txt:20-26]()

## Advanced Building Scenarios

### Pinning Dependency Versions

RetDec specifies default URLs and checksums for dependencies in its CMake files. You can override these by setting the relevant CMake variables (e.g., `CAPSTONE_URL`, `CAPSTONE_ARCHIVE_SHA256`).

Sources: [cmake/deps.cmake:1-67]()

### Using Local Dependency Sources

To use local sources for dependencies (for development or offline builds):

```bash
cmake -DLLVM_LOCAL_DIR=/path/to/llvm -DCAPSTONE_LOCAL_DIR=/path/to/capstone ..
```

Sources: [deps/llvm/CMakeLists.txt:30-42](), [deps/capstone/CMakeLists.txt:53-61]()

### Parallel Builds

To speed up the build, use parallel builds:

```bash
# Linux/macOS
cmake --build . --parallel $(nproc)

# Windows
cmake --build . --parallel %NUMBER_OF_PROCESSORS%
```

## Troubleshooting

### Common Build Issues

| Issue                                 | Solution                                                      |
|----------------------------------------|---------------------------------------------------------------|
| CMake can't find Python                | Install Python 3 and ensure it is in your PATH                |
| Out of memory during LLVM build        | Reduce parallelism: `--parallel N` with smaller N             |
| Missing dependencies on Linux          | Install required development packages                         |
| Build failures on Windows              | Ensure Visual Studio C++ components are installed             |
| Compilation errors                     | Use a supported compiler version                              |

### Architecture Support

RetDec enables the following Capstone architectures by default:

```cmake
-DCAPSTONE_ARM_SUPPORT=ON
-DCAPSTONE_MIPS_SUPPORT=ON
-DCAPSTONE_PPC_SUPPORT=ON
-DCAPSTONE_X86_SUPPORT=ON
-DCAPSTONE_ARM64_SUPPORT=ON
```

Other architectures are disabled by default but can be enabled in [deps/capstone/CMakeLists.txt:78-89]().

Sources: [deps/capstone/CMakeLists.txt:78-89]()

## Summary

Building RetDec from source involves setting up the required environment, configuring with CMake, building dependencies, and finally building RetDec itself. The process is highly customizable through CMake options, allowing you to tailor the build to your specific needs.

The most common build workflow is:

```bash
git clone https://github.com/avast/retdec.git
cd retdec
mkdir build && cd build
cmake ..
cmake --build . --parallel
```

By following these instructions, you should be able to successfully build RetDec from source on your platform of choice.

---

# Page: File Format Parsing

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

# Page: PE Format

# PE Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/fileformat/file_format/pe/pe_format.h](include/retdec/fileformat/file_format/pe/pe_format.h)
- [include/retdec/fileformat/file_format/pe/pe_format_parser.h](include/retdec/fileformat/file_format/pe/pe_format_parser.h)
- [include/retdec/fileformat/types/certificate_table/certificate_table.h](include/retdec/fileformat/types/certificate_table/certificate_table.h)
- [include/retdec/fileformat/types/import_table/elf_import_table.h](include/retdec/fileformat/types/import_table/elf_import_table.h)
- [include/retdec/fileformat/types/resource_table/resource_icon.h](include/retdec/fileformat/types/resource_table/resource_icon.h)
- [include/retdec/pelib/DelayImportDirectory.h](include/retdec/pelib/DelayImportDirectory.h)
- [include/retdec/pelib/ImageLoader.h](include/retdec/pelib/ImageLoader.h)
- [include/retdec/pelib/ImportDirectory.h](include/retdec/pelib/ImportDirectory.h)
- [include/retdec/pelib/PeFile.h](include/retdec/pelib/PeFile.h)
- [include/retdec/pelib/PeLibAux.h](include/retdec/pelib/PeLibAux.h)
- [include/retdec/pelib/RelocationsDirectory.h](include/retdec/pelib/RelocationsDirectory.h)
- [include/retdec/pelib/SecurityDirectory.h](include/retdec/pelib/SecurityDirectory.h)
- [src/fileformat/file_format/pe/pe_format.cpp](src/fileformat/file_format/pe/pe_format.cpp)
- [src/fileformat/types/dotnet_headers/blob_stream.cpp](src/fileformat/types/dotnet_headers/blob_stream.cpp)
- [src/fileformat/types/resource_table/resource.cpp](src/fileformat/types/resource_table/resource.cpp)
- [src/fileformat/types/resource_table/resource_icon.cpp](src/fileformat/types/resource_table/resource_icon.cpp)
- [src/fileformat/types/resource_table/resource_icon_group.cpp](src/fileformat/types/resource_table/resource_icon_group.cpp)
- [src/fileinfo/CMakeLists.txt](src/fileinfo/CMakeLists.txt)
- [src/fileinfo/file_detector/pe_detector.cpp](src/fileinfo/file_detector/pe_detector.cpp)
- [src/fileinfo/file_detector/pe_detector.h](src/fileinfo/file_detector/pe_detector.h)
- [src/fileinfo/file_information/file_information.cpp](src/fileinfo/file_information/file_information.cpp)
- [src/fileinfo/file_information/file_information.h](src/fileinfo/file_information/file_information.h)
- [src/fileinfo/file_information/file_information_types/file_information_types.h](src/fileinfo/file_information/file_information_types/file_information_types.h)
- [src/fileinfo/file_information/file_information_types/loader_info.cpp](src/fileinfo/file_information/file_information_types/loader_info.cpp)
- [src/fileinfo/file_information/file_information_types/loader_info.h](src/fileinfo/file_information/file_information_types/loader_info.h)
- [src/fileinfo/file_presentation/getters/plain_getters.h](src/fileinfo/file_presentation/getters/plain_getters.h)
- [src/fileinfo/file_presentation/getters/simple_getter/basic_plain_getter.cpp](src/fileinfo/file_presentation/getters/simple_getter/basic_plain_getter.cpp)
- [src/fileinfo/file_presentation/json_presentation.cpp](src/fileinfo/file_presentation/json_presentation.cpp)
- [src/fileinfo/file_presentation/json_presentation.h](src/fileinfo/file_presentation/json_presentation.h)
- [src/fileinfo/file_presentation/plain_presentation.cpp](src/fileinfo/file_presentation/plain_presentation.cpp)
- [src/fileinfo/file_presentation/plain_presentation.h](src/fileinfo/file_presentation/plain_presentation.h)
- [src/pelib/BoundImportDirectory.cpp](src/pelib/BoundImportDirectory.cpp)
- [src/pelib/CMakeLists.txt](src/pelib/CMakeLists.txt)
- [src/pelib/DebugDirectory.cpp](src/pelib/DebugDirectory.cpp)
- [src/pelib/IatDirectory.cpp](src/pelib/IatDirectory.cpp)
- [src/pelib/ImageLoader.cpp](src/pelib/ImageLoader.cpp)
- [src/pelib/PeFile.cpp](src/pelib/PeFile.cpp)
- [src/pelib/PeLibAux.cpp](src/pelib/PeLibAux.cpp)
- [src/pelib/RelocationsDirectory.cpp](src/pelib/RelocationsDirectory.cpp)
- [src/pelib/ResourceDirectory.cpp](src/pelib/ResourceDirectory.cpp)
- [src/pelib/SecurityDirectory.cpp](src/pelib/SecurityDirectory.cpp)

</details>



## Purpose

This page documents how RetDec parses and analyzes the Portable Executable (PE) file format, as implemented in its codebase. It covers the main classes, data flow, and PE-specific features handled by RetDec, including headers, sections, resources, imports/exports, .NET, Visual Basic, and digital signatures. This page is focused on the implementation and code structure, not on general PE format education.

For details on how RetDec disassembles and lifts code from PE files, see page [3] (Disassembly and IR Generation).

Sources: None (introductory section)

## PE Format Parsing Architecture

RetDec parses PE files using a layered architecture, with a clear mapping between code entities and PE concepts. The main classes are:

- `PeFormat` (RetDec): Main entry point for PE parsing, derived from `FileFormat`.
- `PeFormatParser`: Utility for accessing PE fields and metadata.
- `PeLib::PeFileT`: Core PE file handler from PeLib, manages all PE structures.
- `PeLib::ImageLoader`: Handles low-level image loading, memory mapping, and section access.

### Diagram: PE Format Class Relationships

```mermaid
classDiagram
    class "FileFormat" {
        <<Abstract>>
    }
    class "PeFormat" {
        - PeLib::PeFileT* file
        - PeFormatParser* formatParser
        + initStructures()
        + loadRichHeader()
        + loadSections()
        + loadImports()
        + loadExports()
        + loadResources()
        + loadTlsInformation()
        + loadDotnetHeaders()
        + loadVisualBasicHeader()
    }
    class "PeFormatParser" {
        - FileFormat* inputFile
        - PeLib::PeFileT* peFile
        + getPointerSize()
        + getPeHeaderOffset()
        + getFileAlignment()
        + getSectionAlignment()
        + getImageBaseAddress()
        + getMachineType()
    }
    class "PeLib::PeFileT" {
        - ImageLoader m_imageLoader
        + loadPeHeaders()
        + readImportDirectory()
        + readExportDirectory()
        + readResourceDirectory()
        + readDebugDirectory()
        + readTlsDirectory()
        + readCoffSymbolTable()
        + readDelayImportDirectory()
        + readSecurityDirectory()
    }
    class "PeLib::ImageLoader" {
        - PELIB_IMAGE_DOS_HEADER dosHeader
        - PELIB_IMAGE_FILE_HEADER fileHeader
        - PELIB_IMAGE_OPTIONAL_HEADER optionalHeader
        - vector<PELIB_SECTION_HEADER> sections
        + Load()
        + readImage()
        + writeImage()
        + relocateImage()
        + getFileOffsetFromRva()
        + getSectionHeader()
    }

    "FileFormat" <|-- "PeFormat"
    "PeFormat" *-- "PeFormatParser"
    "PeFormat" *-- "PeLib::PeFileT"
    "PeFormatParser" --> "PeLib::PeFileT"
    "PeLib::PeFileT" *-- "PeLib::ImageLoader"
```

**Key roles:**
- `PeFormat` orchestrates parsing and delegates to `PeLib::PeFileT` and `PeFormatParser`.
- `PeLib::ImageLoader` provides low-level access to PE image data and headers.

Sources: [src/fileformat/file_format/pe/pe_format.cpp:538-661](), [include/retdec/fileformat/file_format/pe/pe_format.h:28-109](), [include/retdec/fileformat/file_format/pe/pe_format_parser.h:26-38](), [src/pelib/PeFile.cpp:37-104](), [include/retdec/pelib/ImageLoader.h:144-321]()

## PE File Loading Process

The PE file loading process in RetDec is structured as follows:

### Diagram: PE File Loading Sequence

```mermaid
flowchart TD
    A["PeFormat::initStructures()"] --> B["Create PeLib::PeFileT"]
    B --> C["PeFileT::loadPeHeaders()"]
    C --> D["PeFileT reads PE structures:
        - readCoffSymbolTable()
        - readImportDirectory()
        - readIatDirectory()
        - readBoundImportDirectory()
        - readDelayImportDirectory()
        - readExportDirectory()
        - readDebugDirectory()
        - readTlsDirectory()
        - readResourceDirectory()
        - readSecurityDirectory()
        - readComHeaderDirectory()
        - readRelocationsDirectory()
        - readLoadConfigDirectory()
    "]
    D --> E["PeFormat::initLoaderErrorInfo()"]
    E --> F["Create PeFormatParser"]
    F --> G["PeFormat loads:
        - loadRichHeader()
        - loadSections()
        - loadSymbols()
        - loadImports()
        - loadExports()
        - loadPdbInfo()
        - loadResources()
        - loadCertificates()
        - loadTlsInformation()
        - loadDotnetHeaders()
        - loadVisualBasicHeader()
        - scanForAnomalies()
    "]
```

- The process is initiated by `PeFormat::initStructures()`.
- All major PE directories and headers are loaded via `PeLib::PeFileT` methods.
- `PeFormat` then extracts higher-level information and populates its internal structures.

Sources: [src/fileformat/file_format/pe/pe_format.cpp:597-661](), [src/pelib/PeFile.cpp:31-104]()

## PE Structures Handled by RetDec

RetDec parses and exposes the following PE file structures:

### Diagram: PE File Structure and Code Mapping

```mermaid
flowchart TD
    DOS["DOS Header (MZ)"]:::hdr
    RICH["Rich Header (optional)"]:::hdr
    PE["PE Signature ('PE\\0\\0')"]:::hdr
    COFF["COFF Header"]:::hdr
    OPT["Optional Header"]:::hdr
    DATA["Data Directories"]:::hdr
    SECT["Section Table"]:::hdr
    SECTIONS["Sections (.text, .data, etc.)"]:::hdr

    DOS --> RICH
    RICH --> PE
    PE --> COFF
    COFF --> OPT
    OPT --> DATA
    DATA --> SECT
    SECT --> SECTIONS

    classDef hdr font-weight:bold;
```

- **DOS Header**: Parsed by `PeLib::ImageLoader` and available via `getDosHeader()`.
- **Rich Header**: Parsed by `PeFormat::loadRichHeader()`.
- **COFF Header**: Accessed via `PeLib::ImageLoader::getFileHeader()`.
- **Optional Header**: Accessed via `PeLib::ImageLoader::getOptionalHeader()`.
- **Data Directories**: Accessed via `PeLib::ImageLoader` and `PeFormatParser`.
- **Section Table**: Accessed via `PeLib::ImageLoader::getSectionHeader()`.
- **Sections**: Parsed and exposed by `PeFormat::loadSections()`.

### PE Directory Structures and Code Access

| Directory         | Description                                 | Accessed via (Function)                |
|-------------------|---------------------------------------------|----------------------------------------|
| Import Table      | DLLs and imported functions                 | `PeFormat::loadImports()`              |
| Export Table      | Exported functions                          | `PeFormat::loadExports()`              |
| Resources         | Icons, menus, strings, manifest, version    | `PeFormat::loadResources()`            |
| Relocations       | Base address relocation info                | `PeLib::PeFileT::readRelocationsDirectory()` |
| TLS               | Thread Local Storage                        | `PeFormat::loadTlsInformation()`       |
| Debug             | Debug info, PDB references                  | `PeFormat::loadPdbInfo()`              |
| Security          | Digital signatures                          | `PeFormat::loadCertificates()`         |
| .NET/COM          | .NET metadata, CLR info                     | `PeFormat::loadDotnetHeaders()`        |

Sources: [src/fileformat/file_format/pe/pe_format.cpp:45-453](), [include/retdec/pelib/PeLibAux.h:143-245](), [include/retdec/fileformat/file_format/pe/pe_format.h:28-109]()

## Key Features of PE Parsing

### Rich Header Processing

The Rich Header is a Microsoft-specific structure containing build and toolchain information. RetDec processes it as follows:

#### Diagram: Rich Header Extraction

```mermaid
flowchart LR
    A["PeFormat::loadRichHeader()"] --> B["Locate Rich Header"]
    B --> C["Decrypt Rich Header"]
    C --> D["Extract tool IDs and build info"]
    D --> E["Compute CRC32, MD5, SHA256"]
    E --> F["Detect anomalies (tampering, multiple headers)"]
```

- Extraction and decryption of the Rich Header
- Extraction of tool IDs, product IDs, and build numbers
- Calculation of cryptographic hashes for integrity and identification

Sources: [src/fileformat/file_format/pe/pe_format.cpp:760-869]()

### Import and Export Table Handling

RetDec provides detailed import/export analysis:

#### Diagram: Import/Export Table Processing

```mermaid
flowchart TD
    A["PeFormat::loadImports()"] --> B["Read import directories"]
    B --> C["Extract library names"]
    C --> D["Extract imported function names"]
    D --> E["Calculate imphash (import hash)"]

    F["PeFormat::loadExports()"] --> G["Read export directory"]
    G --> H["Extract exported functions"]
    H --> I["Handle forwarded exports"]
```

- Extraction of all imported and exported symbols, including ordinals and addresses
- Calculation of imphash for malware analysis
- Support for delayed and bound imports, and forwarded exports

Sources: [src/fileformat/file_format/pe/pe_format.cpp:2260-2402]()

### Resource Directory Handling

RetDec parses the resource directory recursively, supporting all standard and custom resource types.

#### Diagram: Resource Tree Extraction

```mermaid
flowchart TD
    A["PeFormat::loadResources()"] --> B["Extract resource tree (PeLib::ResourceDirectory)"]
    B --> C["Recursively process resource nodes"]
    C --> D["Handle special resources: Icons, Version, Manifest, String tables"]
```

- Resources are represented as a tree: type → name → language
- Handles icons, version info, manifests, and custom resources

Sources: [src/fileformat/file_format/pe/pe_format.cpp:711-756](), [src/fileformat/file_format/pe/pe_format.cpp:2480-2744](), [src/pelib/ResourceDirectory.cpp:13-350]()

### TLS (Thread Local Storage) Information

- Extraction of TLS raw data addresses, index, callback functions, and characteristics
- Used for analysis of initialization code and anti-analysis tricks

Sources: [src/fileformat/file_format/pe/pe_format.cpp:3122-3171]()

### .NET Metadata Extraction

For .NET assemblies, RetDec extracts:

- CLR header and metadata tables
- String, Blob, GUID, and User String streams
- TypeRef and assembly information

Sources: [src/fileformat/file_format/pe/pe_format.cpp:3172-3456]()

### Visual Basic Information Extraction

For Visual Basic executables, RetDec extracts:

#### Diagram: Visual Basic Header Extraction

```mermaid
flowchart TD
    A["PeFormat::loadVisualBasicHeader()"] --> B["Detect VB signature"]
    B --> C["Extract project info"]
    C --> D["Extract object table"]
    D --> E["Extract COM registration data"]
```

- Visual Basic version, project name, description, path
- External functions and libraries
- COM/ActiveX registration data

Sources: [src/fileformat/file_format/pe/pe_format.cpp:872-1123]()

## Integration with RetDec Core Systems

The PE format parser is integrated into RetDec's analysis pipeline via the `FileFormat` abstraction. This enables support for multiple executable formats (PE, ELF, Mach-O) with a unified interface.

### Diagram: PE Format Integration Points

```mermaid
flowchart TD
    A["PeFormat (FileFormat)"] --> B["FileInformation"]
    B --> C["JsonPresentation / PlainPresentation"]
    B --> D["Decompiler Pipeline (bin2llvmir, etc.)"]
    A --> E["Loader Error Handling (LoaderError)"]
```

- **FileInformation**: Central repository for all extracted PE data (headers, sections, imports, exports, resources, etc.)
- **LoaderError**: Mechanism for robust error reporting and handling of malformed or corrupted PE files
- **Presentation Layer**: Output formatting via `JsonPresentation` and `PlainPresentation`
- **Decompiler Input**: Extracted PE data is used by the decompiler for code analysis and lifting

Sources: [src/fileinfo/file_information/file_information.cpp:94-2000](), [src/fileinfo/file_information/file_information.h:24-1100](), [src/fileinfo/file_presentation/json_presentation.cpp:1-200]()

## Handling Edge Cases and Security

RetDec's PE parser is designed to handle a wide range of edge cases and security-relevant features:

- **Anomaly Detection**: `scanForAnomalies()` detects suspicious or non-standard PE structures, such as:
  - Unusual section names or characteristics
  - Suspicious import/export entries
  - Resource directory anomalies

- **Malformed PE Files**: The loader error system (`LoaderError`) provides detailed error codes and messages for truncated, corrupted, or non-standard PE files.

- **Special PE Variants**: Supports ARM/ARM64, .NET, and Itanium PE files, with correct parsing of their specific headers and directories.

- **Digital Signatures**: Extracts and verifies Authenticode signatures from the Security directory, including certificate chains and signature validity.

Sources: [src/pelib/ImageLoader.cpp:39-111](), [src/fileformat/file_format/pe/pe_format.cpp:8720-8950]()

## Conclusion

RetDec's PE format handling provides a comprehensive solution for parsing and representing PE files. The system not only extracts the basic PE file information but also delves into specific PE features like Rich headers, .NET metadata, and Visual Basic information.

The modular design with separate parsers for different PE components allows for robust handling of a wide variety of PE files, including malformed or unusual ones. The integration with the rest of RetDec through the `FileFormat` abstraction layer enables seamless decompilation of PE files.

Sources: [src/fileformat/file_format/pe/pe_format.cpp:538-661](), [include/retdec/fileformat/file_format/pe/pe_format.h:28-109]()

---

# Page: ELF Format

# ELF Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/fileformat/file_format/elf/elf_format.h](include/retdec/fileformat/file_format/elf/elf_format.h)
- [include/retdec/fileformat/file_format/file_format.h](include/retdec/fileformat/file_format/file_format.h)
- [include/retdec/fileformat/types/note_section/elf_core.h](include/retdec/fileformat/types/note_section/elf_core.h)
- [src/fileformat/file_format/elf/elf_format.cpp](src/fileformat/file_format/elf/elf_format.cpp)
- [src/fileformat/file_format/file_format.cpp](src/fileformat/file_format/file_format.cpp)
- [src/fileformat/types/note_section/elf_core.cpp](src/fileformat/types/note_section/elf_core.cpp)
- [src/fileinfo/file_information/file_information_types/elf_core.cpp](src/fileinfo/file_information/file_information_types/elf_core.cpp)
- [src/fileinfo/file_information/file_information_types/elf_core.h](src/fileinfo/file_information/file_information_types/elf_core.h)

</details>



## Purpose

This page documents RetDec's ELF file parsing subsystem, focusing on the `ElfFormat` class and its supporting code. The ELF (Executable and Linkable Format) is a standard binary format for executables, shared libraries, object files, and core dumps on Unix-like systems. RetDec's ELF parser loads ELF files, extracts their structure and metadata, and provides this information to downstream analysis and decompilation components.

For an overview of the file format abstraction and other supported formats, see page [2] (File Format Parsing).

Sources: [include/retdec/fileformat/file_format/elf/elf_format.h:30-160](), [include/retdec/fileformat/file_format/file_format.h:41-330]()

## ELF Format in RetDec Architecture

The ELF parser is a core part of RetDec's file format parsing layer. The main implementation is in the `ElfFormat` class, which extends the abstract `FileFormat` base class. This design allows ELF parsing to integrate with the rest of the file analysis and decompilation pipeline.

### Class Hierarchy and Key Entities

```mermaid
classDiagram
    class "ByteValueStorage" as ByteValueStorage {
        +getXByte()
        +getXBytes()
        +setXByte()
        +setXBytes()
    }
    class "FileFormat" as FileFormat {
        -sections : std::vector<Section*>
        -segments : std::vector<Segment*>
        -symbolTables : std::vector<SymbolTable*>
        -relocationTables : std::vector<RelocationTable*>
        -dynamicTables : std::vector<DynamicTable*>
        +isInValidState() : bool
        +getTargetArchitecture() : Architecture
        +getEndianness() : Endianness
        +getEpAddress() : bool
        +getSegmentFromAddress() : const Segment*
        +initSectionTableHashOffsets() : virtual
    }
    class "ElfFormat" as ElfFormat {
        -reader : ELFIO::elfio
        -writer : ELFIO::elfio
        -elfClass : int
        +getElfClass() : int
        +loadSections()
        +loadSegments()
        +loadDynamicSegmentSection()
        +loadInfoFromDynamicTables()
        +loadNotes()
        +loadStrings()
        +loadCoreInfo()
    }
    ByteValueStorage <|-- FileFormat
    FileFormat <|-- ElfFormat
```

Sources: [include/retdec/fileformat/file_format/elf/elf_format.h:30-160](), [include/retdec/fileformat/file_format/file_format.h:41-330]()

## ELF File Structure and RetDec Representation

ELF files are composed of an ELF header, program headers (segments), section headers, and various data sections. RetDec parses these using the ELFIO library and maps them to its own internal objects.

### Mapping ELF Structures to RetDec Entities

```mermaid
flowchart TD
    subgraph "ELF File Structure"
        ElfHeader["ELF Header"]
        ProgramHeaders["Program Headers (Segments)"]
        SectionHeaders["Section Headers"]
        DataSections["Data Sections"]
        SymbolTable["Symbol Tables"]
        RelocationTable["Relocation Tables"]
        DynamicSection["Dynamic Section"]
        ElfHeader --> ProgramHeaders
        ElfHeader --> SectionHeaders
        SectionHeaders --> DataSections
        SectionHeaders --> SymbolTable
        SectionHeaders --> RelocationTable
        SectionHeaders --> DynamicSection
    end

    subgraph "RetDec Code Entities"
        ElfFormat["ElfFormat"]
        Segments["segments : std::vector<Segment*>"]
        Sections["sections : std::vector<Section*>"]
        SymbolTables["symbolTables : std::vector<SymbolTable*>"]
        RelocationTables["relocationTables : std::vector<RelocationTable*>"]
        DynamicTables["dynamicTables : std::vector<DynamicTable*>"]
        ElfFormat --> Segments
        ElfFormat --> Sections
        ElfFormat --> SymbolTables
        ElfFormat --> RelocationTables
        ElfFormat --> DynamicTables
    end

    ProgramHeaders -.-> Segments
    SectionHeaders -.-> Sections
    SymbolTable -.-> SymbolTables
    RelocationTable -.-> RelocationTables
    DynamicSection -.-> DynamicTables
```

Sources: [src/fileformat/file_format/elf/elf_format.cpp:1091-1140](), [include/retdec/fileformat/file_format/elf/elf_format.h:30-160]()

## The ElfFormat Class

The `ElfFormat` class is the main entry point for ELF file parsing in RetDec. It wraps ELFIO parsing and manages the conversion to RetDec's internal data structures.

### Construction and Initialization

`ElfFormat` supports three construction modes:

- From a file path
- From an input stream
- From a memory buffer

All constructors call `initStructures()`, which loads the ELF file and initializes all internal structures.

```mermaid
sequenceDiagram
    title "ElfFormat Construction and Initialization"
    participant "ElfFormat::<ctor>" as Ctor
    participant "ElfFormat::initStructures" as Init
    participant "ELFIO::elfio" as Reader
    participant "ElfFormat::loadSections" as LoadSections
    participant "ElfFormat::loadSegments" as LoadSegments
    participant "ElfFormat::loadDynamicSegmentSection" as LoadDynSeg
    participant "FileFormat::computeSectionTableHashes" as Hashes
    participant "ElfFormat::loadStrings" as Strings
    participant "ElfFormat::loadNotes" as Notes
    participant "ElfFormat::loadCoreInfo" as CoreInfo

    Ctor->>Init: call
    Init->>Reader: load(fileStream)
    alt "load successful"
        Init->>LoadSections: call
        Init->>LoadSegments: call
        Init->>LoadDynSeg: call
        Init->>Hashes: call
        Init->>Strings: call
        Init->>Notes: call
        Init->>CoreInfo: call
    end
```

Sources: [src/fileformat/file_format/elf/elf_format.cpp:1091-1140](), [include/retdec/fileformat/file_format/elf/elf_format.h:108-160]()

### ELF Structure Loading Methods

Key methods in `ElfFormat` for parsing ELF file components:

| Method                        | Purpose                                                        |
|-------------------------------|----------------------------------------------------------------|
| `loadSections()`              | Loads section headers, creates Section objects                  |
| `loadSegments()`              | Loads program headers (segments), creates Segment objects       |
| `loadDynamicSegmentSection()` | Loads the dynamic segment and section                          |
| `loadInfoFromDynamicTables()` | Extracts symbol tables, string tables, relocations from dynamic|
| `loadNotes()`                 | Loads note sections and segments                               |
| `loadCoreInfo()`              | Loads ELF core file information                                |

Sources: [src/fileformat/file_format/elf/elf_format.cpp:1120-1140](), [include/retdec/fileformat/file_format/elf/elf_format.h:83-95]()

## ELF Class and Architecture Support

RetDec supports both 32-bit and 64-bit ELF files (ELFCLASS32 and ELFCLASS64). The ELF class is determined at load time and stored in the `elfClass` member, accessible via `getElfClass()`.

### Architecture-Specific Relocation Handling

ELF relocation types are architecture-specific. RetDec maintains static maps for each supported architecture, mapping relocation type IDs to bit masks that describe which bits are affected.

| Architecture | Relocation Map Symbols in Code                |
|--------------|----------------------------------------------|
| x86          | `x86RelocationMap`                           |
| x86-64       | `x86_64RelocationMap`                        |
| MIPS         | `mipsRelocationMap`, `mips32RelocationMap`, `mips64RelocationMap` |
| PowerPC      | `powerpcRelocationMap`, `powerpc32RelocationMap`, `powerpc64RelocationMap` |
| ARM          | `arm32RelocationMap`                         |
| ARM64        | `arm64RelocationMap`                         |

These maps are defined in the anonymous namespace at the top of `elf_format.cpp`.

Sources: [src/fileformat/file_format/elf/elf_format.cpp:115-761]()

## Symbol, Section, and Segment Type Handling

RetDec maps ELF symbol and section types to its own internal enums for consistent downstream processing.

### Symbol Type Mapping

- `Symbol::Type getSymbolType(unsigned char bind, unsigned char type, ELFIO::Elf_Half link)`
  - Maps ELF symbol binding/type to RetDec's `Symbol::Type`:
    - `ABSOLUTE_SYM`, `COMMON`, `EXTERN`, `UNDEFINED_SYM`, `PRIVATE`, `PUBLIC`, `WEAK`

- `Symbol::UsageType getSymbolUsageType(unsigned char type)`
  - Maps ELF symbol type to `Symbol::UsageType`:
    - `FUNCTION`, `OBJECT`, `FILE`, `UNKNOWN`

### Section and Segment Type Mapping

- `ElfSection::Type getSectionType(const ELFIO::section &sec)`
  - Maps ELF section flags/type to RetDec's section types:
    - `CODE`, `CONST_DATA`, `DEBUG`, `BSS`, `DATA`, `INFO`, `UNDEFINED_SEC_SEG`

- `Segment::Type getSegmentType(const ELFIO::segment &seg)`
  - Maps ELF segment type/flags to RetDec's segment types:
    - `CODE_DATA`, `DATA`, `CONST_DATA`, `INFO`, `UNDEFINED_SEC_SEG`

Sources: [src/fileformat/file_format/elf/elf_format.cpp:811-956]()

## ELF Core File Support

RetDec supports parsing ELF core files (memory dumps), extracting process state, memory maps, and auxiliary vectors.

### Core File Data Structures

```mermaid
classDiagram
    class "ElfCoreInfo" as ElfCoreInfo {
        -pageSize : std::uint64_t
        -fileMap : std::vector<FileMapEntry>
        -prstatusInfos : std::vector<PrStatusInfo>
        -appName : std::string
        -cmdLine : std::string
        -auxVector : std::vector<AuxVectorEntry>
        +setPageSize()
        +addFileMapEntry()
        +addAuxVectorEntry()
        +addPrStatusInfo()
        +setAppName()
        +setCmdLine()
        +getPageSize()
        +getFileMap()
        +getAuxVector()
        +dump()
    }
    class "FileMapEntry" as FileMapEntry {
        +startAddr : std::uint64_t
        +endAddr : std::uint64_t
        +pageOffset : std::uint64_t
        +filePath : std::string
    }
    class "PrStatusInfo" as PrStatusInfo {
        +pid : std::uint64_t
        +ppid : std::uint64_t
        +registers : RegisterMap
    }
    class "AuxVectorEntry" as AuxVectorEntry {
        <<typedef>>
        std::pair<std::uint64_t, std::uint64_t>
    }
    class "RegisterMap" as RegisterMap {
        <<typedef>>
        std::map<std::string, std::uint64_t>
    }
    ElfCoreInfo "1" *-- "many" FileMapEntry
    ElfCoreInfo "1" *-- "many" PrStatusInfo
    ElfCoreInfo "1" *-- "many" AuxVectorEntry
    PrStatusInfo "1" *-- "1" RegisterMap
```

Core file note types handled:
- `NT_FILE`: mapped files (`loadCoreFileMap`)
- `NT_PRSTATUS`: process status and registers (`loadCorePrStat`)
- `NT_PRPSINFO`: process info (name, command line) (`loadCorePrPsInfo`)
- `NT_AUXV`: auxiliary vector (`loadCoreAuxvInfo`)

Sources: [include/retdec/fileformat/types/note_section/elf_core.h:20-91](), [src/fileformat/types/note_section/elf_core.cpp:1-153]()

## ELF Processing Flow

The following diagram shows the high-level flow of ELF file processing in RetDec, from input to internal representation:

```mermaid
flowchart TD
    "InputELFFile"["Input ELF File"] --> "ElfFormat::ElfFormat"
    "ElfFormat::ElfFormat" --> "ElfFormat::initStructures"
    subgraph "Structure Loading"
        "ElfFormat::initStructures" --> "ElfFormat::loadSections"
        "ElfFormat::initStructures" --> "ElfFormat::loadSegments"
        "ElfFormat::initStructures" --> "ElfFormat::loadDynamicSegmentSection"
        "ElfFormat::initStructures" --> "FileFormat::computeSectionTableHashes"
        "ElfFormat::initStructures" --> "ElfFormat::loadStrings"
        "ElfFormat::initStructures" --> "ElfFormat::loadNotes"
        "ElfFormat::initStructures" --> "ElfFormat::loadCoreInfo"
    end
    subgraph "Information Extraction"
        "ElfFormat::loadSections" --> "SectionInfo"
        "ElfFormat::loadSegments" --> "SegmentInfo"
        "ElfFormat::loadDynamicSegmentSection" --> "ElfFormat::loadInfoFromDynamicSegment"
        "ElfFormat::loadInfoFromDynamicSegment" --> "DynamicInfo"
        "ElfFormat::loadInfoFromDynamicSegment" --> "SymbolTables"
        "ElfFormat::loadInfoFromDynamicSegment" --> "StringTables"
        "ElfFormat::loadInfoFromDynamicSegment" --> "RelocationTables"
    end
    subgraph "Special Information"
        "ElfFormat::loadNotes" --> "NoteInfo"
        "ElfFormat::loadCoreInfo" --> "CoreInfo"
    end
    "SectionInfo" --> "FileFormat"
    "SegmentInfo" --> "FileFormat"
    "DynamicInfo" --> "FileFormat"
    "SymbolTables" --> "FileFormat"
    "StringTables" --> "FileFormat"
    "RelocationTables" --> "FileFormat"
    "NoteInfo" --> "FileFormat"
    "CoreInfo" --> "FileFormat"
    "FileFormat" --> "DecompilerPipeline"["Decompilation Pipeline"]
```

Sources: [src/fileformat/file_format/elf/elf_format.cpp:1091-1140]()

## Relocation Handling

Relocations in ELF files specify how code/data references must be adjusted at load/link time. RetDec processes relocations as follows:

1. Loads relocation tables from ELF sections/segments.
2. Maps ELF relocation types to RetDec's internal representation using architecture-specific maps.
3. Creates `Relocation` objects for use in later analysis and decompilation.

The `getRelocationMask` method determines which bits are affected for each relocation type, using the static maps described earlier.

```mermaid
sequenceDiagram
    title "Relocation Table Processing in ElfFormat"
    participant "ElfFormat"
    participant "DynamicTable"
    participant "RelocationTables"
    participant "ELFIO"
    "ElfFormat"->>"DynamicTable": loadDynamicTable()
    "ElfFormat"->>"ElfFormat": loadInfoFromDynamicTables()
    "ElfFormat"->>"ElfFormat": addRelRelocationTable()/addRelaRelocationTable()
    "ElfFormat"->>"ElfFormat": loadRelocations()
    "ElfFormat"->>"ELFIO": getRelatedRelocationTables()
    "ELFIO"-->>"ElfFormat": relTables, appliesSections
    loop "for each relocation table"
        "ElfFormat"->>"ElfFormat": getRelocationMask()
        "ElfFormat"->>"RelocationTables": add relocation
    end
```

Sources: [src/fileformat/file_format/elf/elf_format.cpp:1036-1082]()

## Conclusion

The ELF Format module in RetDec provides comprehensive support for parsing and extracting information from ELF files, which is crucial for the decompilation process. It handles various aspects of ELF files, including sections, segments, symbols, relocations, and core files, and supports multiple architectures and ELF classes.

---

# Page: Resource Handling

# Resource Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/fileformat/fftypes.h](include/retdec/fileformat/fftypes.h)
- [include/retdec/fileformat/types/resource_table/resource_table.h](include/retdec/fileformat/types/resource_table/resource_table.h)
- [include/retdec/fileformat/utils/other.h](include/retdec/fileformat/utils/other.h)
- [src/fileformat/CMakeLists.txt](src/fileformat/CMakeLists.txt)
- [src/fileformat/types/resource_table/resource_table.cpp](src/fileformat/types/resource_table/resource_table.cpp)
- [src/fileformat/utils/other.cpp](src/fileformat/utils/other.cpp)
- [src/fileinfo/file_presentation/getters/iterative_getter/iterative_distribution_getter/section_plain_getter.cpp](src/fileinfo/file_presentation/getters/iterative_getter/iterative_distribution_getter/section_plain_getter.cpp)
- [src/fileinfo/file_presentation/getters/iterative_getter/iterative_subtitle_getter/section_json_getter.cpp](src/fileinfo/file_presentation/getters/iterative_getter/iterative_subtitle_getter/section_json_getter.cpp)

</details>



This page documents the resource handling subsystem in RetDec, which is responsible for parsing, storing, and analyzing resources embedded in executable files. Resources are non-executable data such as icons, version information, strings, and other metadata. The system is primarily designed for PE (Portable Executable) format resources, but the architecture is extensible to other formats.

## System Overview

The resource handling system is centered around the `ResourceTable` class, which manages collections of resources and provides methods for access, analysis, and specialized processing (such as icon extraction and version info parsing).

### Diagram: Resource Handling System and Code Entities

```mermaid
graph TD
    subgraph "ResourceHandling"
        ResourceTable["ResourceTable (src/fileformat/types/resource_table/resource_table.cpp)"] --> ResourceStorage["table (std::vector<std::unique_ptr<Resource>>"]
        ResourceTable --> ResourceAccess["getResource(), getResourceWithName(), getResourceWithType()"]
        ResourceTable --> SpecializedProcessing["computeIconHashes(), parseVersionInfoResources()"]
        ResourceTable --> IconGroups["iconGroups (std::vector<ResourceIconGroup*>)"]
        ResourceTable --> Icons["icons (std::vector<ResourceIcon*>)"]
    end
    SpecializedProcessing --> IconProcessing["Icon hash computation, icon selection"]
    SpecializedProcessing --> VersionInfoProcessing["Version info parsing"]
    IconGroups --> ResourceIconGroup["ResourceIconGroup (resource_icon_group.h)"]
    Icons --> ResourceIcon["ResourceIcon (resource_icon.h)"]
```

Sources: [include/retdec/fileformat/types/resource_table/resource_table.h:39-110](), [src/fileformat/types/resource_table/resource_table.cpp:73-92](), [src/fileformat/types/resource_table/resource_table.cpp:493-518](), [src/fileformat/types/resource_table/resource_table.cpp:524-536]()

## Resource Table Structure

The `ResourceTable` class is the main entry point for resource handling. It stores resources and provides access and analysis methods.

### Diagram: ResourceTable and Related Classes

```mermaid
classDiagram
    class "ResourceTable" {
        - table : std::vector<std::unique_ptr<Resource>>
        - resourceVersions : std::vector<Resource*>
        - iconGroups : std::vector<ResourceIconGroup*>
        - icons : std::vector<ResourceIcon*>
        - languages : std::vector<std::pair<std::string, std::string>>
        - strings : std::vector<std::pair<std::string, std::string>>
        - iconHashCrc32 : std::string
        - iconHashMd5 : std::string
        - iconHashSha256 : std::string
        - iconPerceptualAvgHash : std::string
        + getNumberOfResources()
        + getResource(size_t)
        + getResourceWithName(string)
        + getResourceWithType(string)
        + computeIconHashes()
        + parseVersionInfoResources()
        + linkResourceIconGroups()
    }
    class "Resource" {
        + getName()
        + getType()
        + getLanguage()
        + getNameId()
        + getTypeId()
        + getLanguageId()
        + getOffset()
        + getSizeInFile()
        + getBytes()
    }
    class "ResourceIcon" {
        - width : int
        - height : int
        - colorCount : int
        - planes : int
        - bitCount : int
        - validColorCount : bool
        - loadedProps : bool
        + setWidth()
        + setHeight()
        + setColorCount()
        + setPlanes()
        + setBitCount()
    }
    class "ResourceIconGroup" {
        - iconGroupID : int
        - icons : std::vector<ResourceIcon*>
        + getNumberOfEntries()
        + getEntryNameID()
        + getEntryWidth()
        + getEntryHeight()
        + getEntryColorCount()
        + getEntryPlanes()
        + getEntryBitCount()
        + addIcon()
    }
    "ResourceTable" *-- "Resource" : contains
    "ResourceTable" *-- "ResourceIconGroup" : contains
    "ResourceTable" *-- "ResourceIcon" : contains
    "ResourceIconGroup" *-- "ResourceIcon" : references
    "Resource" <|-- "ResourceIcon" : extends
    "Resource" <|-- "ResourceIconGroup" : extends
```

Sources: [include/retdec/fileformat/types/resource_table/resource_table.h:39-110](), [src/fileformat/types/resource_table/resource_table.cpp:140-237]()

## PE Resource Directory Structure

PE resources are organized in a three-level hierarchy: type, name, and language. The resource directory is parsed into a tree structure, with each node representing a level.

### Diagram: PE Resource Directory Tree

```mermaid
graph TD
    "ResourceNode[Root]" --> "ResourceChild[Type: ICON]"
    "ResourceNode[Root]" --> "ResourceChild2[Type: GROUP_ICON]"
    "ResourceNode[Root]" --> "ResourceChild3[Type: VERSION]"
    "ResourceChild[Type: ICON]" --> "ResourceName1[Name/ID]"
    "ResourceChild2[Type: GROUP_ICON]" --> "ResourceName2[Name/ID]"
    "ResourceChild3[Type: VERSION]" --> "ResourceName3[Name/ID]"
    "ResourceName1[Name/ID]" --> "ResourceLang1[Language]"
    "ResourceName2[Name/ID]" --> "ResourceLang2[Language]"
    "ResourceName3[Name/ID]" --> "ResourceLang3[Language]"
    "ResourceLang1[Language]" --> "ResourceLeaf1[Icon Data]"
    "ResourceLang2[Language]" --> "ResourceLeaf2[Group Icon Data]"
    "ResourceLang3[Language]" --> "ResourceLeaf3[Version Info Data]"
```

Sources: [src/fileformat/types/resource_table/resource_table.cpp:140-237]()

## Resource Identification and Access

The `ResourceTable` class provides methods to access resources by name, type, or language, using either string or numeric identifiers.

### Diagram: Resource Access Methods

```mermaid
sequenceDiagram
    participant "Client"
    participant "ResourceTable"
    participant "Resource"
    "Client"->>"ResourceTable": getResourceWithName(string)
    "ResourceTable"->>"Resource": getName()
    "Resource" -->> "ResourceTable": name
    "ResourceTable" -->> "Client": Resource pointer

    "Client"->>"ResourceTable": getResourceWithName(size_t)
    "ResourceTable"->>"Resource": getNameId()
    "Resource" -->> "ResourceTable": nameId
    "ResourceTable" -->> "Client": Resource pointer

    "Client"->>"ResourceTable": getResourceWithType(string)
    "ResourceTable"->>"Resource": getType()
    "Resource" -->> "ResourceTable": type
    "ResourceTable" -->> "Client": Resource pointer

    "Client"->>"ResourceTable": getResourceWithLanguage(string)
    "ResourceTable"->>"Resource": getLanguage()
    "Resource" -->> "ResourceTable": language
    "ResourceTable" -->> "Client": Resource pointer
```

Sources: [src/fileformat/types/resource_table/resource_table.cpp:230-299](), [src/fileformat/types/resource_table/resource_table.cpp:924-978]()

## Icon Resource Processing

Icons are handled with specialized logic. They are extracted, linked to icon groups, and used for hash computation to support identification and similarity analysis.

### Icon Priority and Selection

When multiple icons are present, RetDec selects the "best" icon for hashing using a priority table compatible with YARA's algorithm. The priority is based on icon width and bit count.

| Width | Bit Count | Priority Order |
|-------|-----------|---------------|
| 32    | 32        | 1             |
| 24    | 32        | 2             |
| 48    | 32        | 3             |
| 32    | 8         | 4             |
| 16    | 32        | 5             |
| 64    | 32        | 6             |
| ...   | ...       | ...           |

Sources: [src/fileformat/types/resource_table/resource_table.cpp:73-92](), [src/fileformat/types/resource_table/resource_table.cpp:379-477]()

### Icon Hash Computation

For the selected icon, the following hashes are computed:

- CRC32
- MD5
- SHA256
- Perceptual AvgHash (8x8 grayscale average hash)

#### Diagram: Icon Hash Computation Flow

```mermaid
flowchart TD
    "getIconForIconHash()" --> "getBytes()"
    "getBytes()" --> "compute CRC32"
    "compute CRC32" --> "compute MD5"
    "compute MD5" --> "compute SHA256"
    "compute SHA256" --> "computePerceptualAvgHash()"
    "computePerceptualAvgHash()" --> "parseDibFormat()/parsePngFormat()"
    "parseDibFormat()/parsePngFormat()" --> "reduce8x8()"
    "reduce8x8()" --> "greyScale()"
    "greyScale()" --> "bit thresholding"
    "bit thresholding" --> "return AvgHash"
```

Sources: [src/fileformat/types/resource_table/resource_table.cpp:99-134](), [src/fileformat/types/resource_table/resource_table.cpp:493-519]()

## Version Information Resource Parsing

Version information resources provide metadata such as product name, file version, and supported languages. The `ResourceTable` parses these resources and extracts structured information.

### Diagram: Version Info Parsing Flow

```mermaid
flowchart TD
    "parseVersionInfoResources()" --> "getBytes()"
    "getBytes()" --> "parseVersionInfo()"
    "parseVersionInfo()" --> "parse VersionInfoHeader"
    "parse VersionInfoHeader" --> "check VS_VERSION_INFO"
    "check VS_VERSION_INFO" -- Yes --> "parse FixedFileInfo"
    "parse FixedFileInfo" --> "parseVersionInfoChild()"
    "parseVersionInfoChild()" --> "parseVarFileInfoChild()"
    "parseVersionInfoChild()" --> "parseStringFileInfoChild()"
    "parseVarFileInfoChild()" --> "languages"
    "parseStringFileInfoChild()" --> "parseVarString()"
    "parseVarString()" --> "strings"
```

Sources: [src/fileformat/types/resource_table/resource_table.cpp:524-805]()

### Version Information Structure

The version info resource is hierarchical:

- `VS_VERSION_INFO`
  - `FixedFileInfo`
  - `VarFileInfo`
    - `Translation` (language/code page pairs)
  - `StringFileInfo`
    - `StringTable` (key-value pairs: CompanyName, ProductName, etc.)

Sources: [src/fileformat/types/resource_table/resource_table.cpp:543-611](), [src/fileformat/types/resource_table/resource_table.cpp:676-708](), [src/fileformat/types/resource_table/resource_table.cpp:720-804]()

## Resource Linking: Icon Groups and Icons

PE resources can reference each other, especially icon groups and their icons. The `linkResourceIconGroups()` method in `ResourceTable` establishes these relationships.

### Diagram: Icon Group Linking Logic

```mermaid
sequenceDiagram
    participant "ResourceTable"
    participant "ResourceIconGroup"
    participant "ResourceIcon"
    "ResourceTable"->>"ResourceTable": linkResourceIconGroups()
    loop "for each iconGroup in iconGroups"
        "ResourceTable"->>"ResourceIconGroup": getNumberOfEntries()
        loop "for each entry"
            "ResourceTable"->>"ResourceIconGroup": getEntryNameID(eIndex)
            loop "for each icon"
                "ResourceTable"->>"ResourceIcon": getNameId()
                alt "iconNameID == entryNameID"
                    "ResourceTable"->>"ResourceIconGroup": getEntryWidth/Height/etc.
                    "ResourceTable"->>"ResourceIcon": setWidth/Height/etc.
                    "ResourceTable"->>"ResourceIcon": setIconGroup()
                    "ResourceTable"->>"ResourceIcon": setLoadedProperties()
                    "ResourceTable"->>"ResourceIconGroup": addIcon(icon)
                end
            end
        end
    end
```

Sources: [src/fileformat/types/resource_table/resource_table.cpp:847-909]()

## Usage in RetDec Decompilation Pipeline

The resource handling system is used to:

- Extract metadata (e.g., version info, company name)
- Compute icon hashes for identification and similarity
- Parse language and code page support
- Support static analysis and attribution

This enables analysts to understand binary provenance and characteristics without execution.

Sources: [src/fileformat/types/resource_table/resource_table.cpp:984-1030]()

## Language and Code Page Support

The resource system supports numerous languages and code pages, which are used in version information resources to indicate which localizations the application supports.

| LCID  | Language             |
|-------|----------------------|
| 1033  | English - United States |
| 1041  | Japanese             |
| 1031  | German - Germany     |
| 1036  | French - France      |
| 2052  | Chinese - China      |
| ...   | ...                  |

| Code Page | Encoding          |
|-----------|-------------------|
| 1200      | utf-16            |
| 1252      | windows-1252      |
| 65001     | utf-8             |
| 932       | shift_jis         |
| ...       | ...               |

Sources: [src/fileformat/utils/other.cpp:43-388](), [src/fileformat/utils/other.cpp:458-481]()

---

# Page: Disassembly and IR Generation

# Disassembly and IR Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/bin2llvmir/analyses/symbolic_tree.h](include/retdec/bin2llvmir/analyses/symbolic_tree.h)
- [include/retdec/bin2llvmir/optimizations/cond_branch_opt/cond_branch_opt.h](include/retdec/bin2llvmir/optimizations/cond_branch_opt/cond_branch_opt.h)
- [include/retdec/bin2llvmir/optimizations/decoder/decoder.h](include/retdec/bin2llvmir/optimizations/decoder/decoder.h)
- [src/bin2llvmir/analyses/symbolic_tree.cpp](src/bin2llvmir/analyses/symbolic_tree.cpp)
- [src/bin2llvmir/optimizations/cond_branch_opt/cond_branch_opt.cpp](src/bin2llvmir/optimizations/cond_branch_opt/cond_branch_opt.cpp)
- [src/bin2llvmir/optimizations/decoder/decoder.cpp](src/bin2llvmir/optimizations/decoder/decoder.cpp)
- [src/bin2llvmir/optimizations/decoder/ir_modifications.cpp](src/bin2llvmir/optimizations/decoder/ir_modifications.cpp)
- [src/bin2llvmir/optimizations/decoder/mips.cpp](src/bin2llvmir/optimizations/decoder/mips.cpp)
- [src/bin2llvmir/optimizations/dump_module/dump_module.cpp](src/bin2llvmir/optimizations/dump_module/dump_module.cpp)

</details>



This page documents the RetDec subsystems responsible for translating binary machine code into LLVM Intermediate Representation (IR). This is a central stage in the decompilation pipeline, bridging the gap between raw binary instructions and the structured IR used for further analysis and high-level code generation.

For information about subsequent optimization passes, see [LLVM IR Optimization](#4). For high-level code generation, see [High-Level Code Generation](#5).

---

## System Overview

The disassembly and IR generation system is responsible for:

- Decoding binary machine code instructions using Capstone
- Translating instructions into LLVM IR using architecture-specific translators
- Recovering control flow structures (functions, basic blocks, branches)
- Mapping machine registers to LLVM variables

### System-to-Code Mapping Diagram

**Diagram: Disassembly and IR Generation System and Code Entities**

```mermaid
flowchart TD
    subgraph "DisassemblyAndIRGeneration"
        FileFormatInfo["FileFormat, FileImage, Config"]:::code
        Decoder["Decoder (retdec::bin2llvmir::Decoder)"]:::code
        Capstone2LlvmIr["Capstone2LlvmIrTranslator"]:::code
        SymbolicTree["SymbolicTree"]:::code
        JumpTargets["JumpTargets"]:::code
        IRBuilder["llvm::IRBuilder"]:::code
        OutputIR["LLVM IR (llvm::Module)"]:::code
    end
    FileFormatInfo --> Decoder
    Decoder --> Capstone2LlvmIr
    Decoder --> JumpTargets
    Decoder --> SymbolicTree
    Capstone2LlvmIr --> IRBuilder
    Decoder --> OutputIR
    SymbolicTree --> Decoder
    JumpTargets --> Decoder
    OutputIR -->|input to| IROptimization["IR Optimization Passes"]:::code

    classDef code fontStyle:italic
```

**Sources:**  
[src/bin2llvmir/optimizations/decoder/decoder.cpp](),  
[include/retdec/bin2llvmir/optimizations/decoder/decoder.h](),  
[src/bin2llvmir/analyses/symbolic_tree.cpp](),  
[include/retdec/bin2llvmir/analyses/symbolic_tree.h]()


## Decoding Process

The decoding process is managed by the `Decoder` class (`retdec::bin2llvmir::Decoder`), which is implemented as an LLVM `ModulePass`. The process consists of the following main phases:

1. Initialization of the translation environment, Capstone translator, and architecture-specific settings
2. Identification and queuing of entry points and jump targets
3. Iterative decoding of instructions, starting from queued targets
4. Construction of functions and basic blocks based on control flow
5. Resolution of pseudo-calls and pattern recognition

**Diagram: Decoder Main Control Flow**

```mermaid
flowchart TD
    subgraph "Decoder::run()"
        Init["initTranslator(), initEnvironment(), initRanges(), initJumpTargets()"]:::code
        Decode["decode()"]:::code
        Resolve["resolvePseudoCalls()"]:::code
        Pattern["patternsRecognize()"]:::code
        Finalize["finalizePseudoCalls()"]:::code
        Init --> Decode --> Resolve --> Pattern --> Finalize
    end

    subgraph "Decoder::decode()"
        GetTarget["getJumpTarget()"]:::code
        DecodeTarget["decodeJumpTarget()"]:::code
        GetTarget --> DecodeTarget
        DecodeTarget --> GetTarget
    end
```

**Sources:**  
[src/bin2llvmir/optimizations/decoder/decoder.cpp:98-142](),  
[src/bin2llvmir/optimizations/decoder/decoder.cpp:144-159](),  
[include/retdec/bin2llvmir/optimizations/decoder/decoder.h]()


### Jump Target Analysis

Jump targets are addresses in the binary that must be decoded. These include:

- Entry points (from binary headers)
- Function addresses (from symbols, debug info)
- Branch and call targets discovered during decoding
- Import/export addresses

The `JumpTargets` class manages a prioritized queue of these targets, and the `JumpTarget` struct encapsulates the address, type, mode, and origin.

**Diagram: Jump Target Management Entities**

```mermaid
classDiagram
    class "JumpTarget" {
        +Address address
        +Type type
        +cs_mode mode
        +Address fromAddress
        +optional<uint64_t> size
        +JumpTarget(Address, Type, cs_mode, Address)
        +bool hasSize()
    }

    class "JumpTargets" {
        -std::priority_queue<JumpTarget> queue
        +void push(Address, Type, cs_mode, Address)
        +bool empty()
        +JumpTarget top()
        +void pop()
    }

    "JumpTargets" --> "JumpTarget" : contains
```

**Sources:**  
[include/retdec/bin2llvmir/optimizations/decoder/decoder.h](),  
[include/retdec/bin2llvmir/optimizations/decoder/jump_targets.h]()


## Instruction Translation

The translation from machine code to LLVM IR is performed by the `Capstone2LlvmIrTranslator` class and its architecture-specific subclasses. This translation layer interfaces with Capstone to disassemble instructions and then emits semantically equivalent LLVM IR.

### Capstone Integration and Translator Classes

RetDec uses Capstone as the disassembly backend. The `Capstone2LlvmIrTranslator` interface provides methods for instruction translation, register management, and mode switching. Each supported architecture (x86, ARM, MIPS, PowerPC, PIC32) has a dedicated implementation.

**Diagram: Capstone2LlvmIrTranslator Class Hierarchy**

```mermaid
classDiagram
    class "Capstone2LlvmIrTranslator" {
        +translateOne(const uint8_t*, size_t, Address&, llvm::IRBuilder<>&)
        +createRegister(uint32_t)
        +getRegister(uint32_t)
        +isRegister(llvm::Value*)
        +getBasicMode()
        +modifyBasicMode(cs_mode)
    }

    class "Capstone2LlvmIrTranslatorX86" {
        +isX87DataStoreFunction(llvm::Function*)
        +isX87DataStoreFunctionCall(llvm::CallInst*)
        +getX87DataStoreFunction()
        +getParentRegister(uint32_t)
    }

    class "Capstone2LlvmIrTranslatorArm" {
        +generateEnvironmentArchSpecific()
        +translateInstruction(cs_insn*, llvm::IRBuilder<>&)
    }

    "Capstone2LlvmIrTranslator" <|-- "Capstone2LlvmIrTranslatorX86"
    "Capstone2LlvmIrTranslator" <|-- "Capstone2LlvmIrTranslatorArm"
    %% ... other architectures omitted for brevity
```

**Sources:**  
[src/capstone2llvmir/x86/x86.cpp](),  
[include/retdec/capstone2llvmir/x86/x86.h](),  
[src/capstone2llvmir/x86/x86_impl.h](),  
[src/capstone2llvmir/arm/arm_init.cpp]()


### Translation Process

For each instruction, the translation process involves:

1. Disassembling the instruction using Capstone
2. Translating the instruction to LLVM IR using the appropriate architecture-specific translator
3. Handling architecture-specific details (registers, flags, mode switching)
4. Linking instructions into basic blocks and functions

The main translation method in the `Decoder` class is `translate()`, which delegates to the Capstone2LlvmIrTranslator and handles architecture-specific fallback logic (e.g., MIPS 32/64-bit mode switching).

**Key Method Reference:**

- `Decoder::translate(ByteData& bytes, common::Address& addr, llvm::IRBuilder<>& irb)`  
  [src/bin2llvmir/optimizations/decoder/decoder.cpp:344-366]()

**Sources:**  
[src/bin2llvmir/optimizations/decoder/decoder.cpp:344-366](),  
[include/retdec/bin2llvmir/optimizations/decoder/decoder.h]()


## Control Flow Recovery

Recovering the control flow structure (functions, basic blocks, branches, calls) is a core responsibility of the decoder. This involves identifying code boundaries, reconstructing function entry points, and mapping out the program's execution paths.

### Function and Basic Block Identification

The decoder identifies functions and basic blocks using:

- Symbols and debug information (if available)
- Entry points and import/export addresses
- Call and branch instructions discovered during decoding
- Relationships between discovered targets and existing code

**Diagram: Control Flow Recovery Logic**

```mermaid
flowchart TD
    subgraph "ControlFlowRecovery"
        Discover["Discover targets from instructions"]:::code --> IsFunc{"Is function?"}:::code
        IsFunc -- "Yes" --> CreateFunc["getOrCreateCallTarget()"]:::code
        IsFunc -- "No" --> IsBB{"Is basic block?"}:::code
        IsBB -- "Yes" --> CreateBB["getOrCreateBranchTarget()"]:::code
        IsBB -- "No" --> SplitFunc["splitFunctionOn()"]:::code
        CreateFunc --> ConnectFlow["Connect control flow"]
        CreateBB --> ConnectFlow
        SplitFunc --> ConnectFlow
    end
```

**Sources:**  
[src/bin2llvmir/optimizations/decoder/decoder.cpp:186-342](),  
[src/bin2llvmir/optimizations/decoder/ir_modifications.cpp](),  
[include/retdec/bin2llvmir/optimizations/decoder/decoder.h]()


### Handling Branch and Call Instructions

When the decoder encounters a branch or call instruction, it:

- Identifies the target address
- Creates a basic block or function at the target if needed
- Transforms the pseudo-instruction into a proper LLVM branch or call
- Adds the target to the jump target queue for further decoding

For conditional branches, both true and false targets are handled. For calls, the decoder ensures the callee function is created and linked.

**Relevant Methods:**
- `Decoder::getOrCreateCallTarget()` and `Decoder::getOrCreateBranchTarget()` ([src/bin2llvmir/optimizations/decoder/ir_modifications.cpp:186-312]())
- `Decoder::getJumpTargetsFromInstruction()` ([src/bin2llvmir/optimizations/decoder/decoder.cpp:477-821]())

**Sources:**  
[src/bin2llvmir/optimizations/decoder/decoder.cpp:477-821](),  
[src/bin2llvmir/optimizations/decoder/ir_modifications.cpp:14-54]()


## Symbolic Analysis

Symbolic analysis is used to interpret and simplify complex expressions, especially for resolving indirect branch targets and reconstructing higher-level control structures.

The `SymbolicTree` class builds a tree representation of LLVM IR expressions, which can be traversed, simplified, and pattern-matched to extract semantic meaning.

**Diagram: SymbolicTree and Related Entities**

```mermaid
classDiagram
    class "SymbolicTree" {
        +llvm::Value* value
        +llvm::Value* user
        +std::vector<SymbolicTree> ops
        +static SymbolicTree PrecomputedRda(ReachingDefinitionsAnalysis&, llvm::Value*, unsigned)
        +static SymbolicTree OnDemandRda(llvm::Value*, unsigned)
        +static SymbolicTree Linear(llvm::Value*, unsigned)
        +void simplifyNode()
        +void solveMemoryLoads(FileImage*)
        +std::vector<SymbolicTree*> getPostOrder()
        +std::vector<SymbolicTree*> getPreOrder()
    }

    class "ReachingDefinitionsAnalysis" {
        +runOnModule(llvm::Module&, Abi*, bool)
        +std::set<RdDefinition*> defsFromUse(llvm::Value*)
        +static std::set<llvm::StoreInst*> defsFromUse_onDemand(llvm::LoadInst*)
    }

    "SymbolicTree" --> "ReachingDefinitionsAnalysis" : uses
```

**Sources:**  
[include/retdec/bin2llvmir/analyses/symbolic_tree.h](),  
[src/bin2llvmir/analyses/symbolic_tree.cpp]()


## Architecture-Specific Handling

RetDec supports multiple architectures, each with dedicated translation logic to handle their instruction sets and register models.

### X86 Implementation

The X86 implementation manages:

- General-purpose registers (8/16/32/64-bit)
- FPU stack and operations
- SIMD registers (MMX, XMM, YMM, ZMM)
- Flag registers and condition codes
- Mode switching (16/32/64-bit)

**Diagram: X86 Register Hierarchy and Translator Implementation**

```mermaid
flowchart TD
    RAX["RAX (64-bit)"]:::reg --> EAX["EAX (32-bit)"]:::reg
    EAX --> AX["AX (16-bit)"]:::reg
    AX --> AL["AL (8-bit)"]:::reg
    AX --> AH["AH (8-bit)"]:::reg

    classDef reg fontStyle:italic

    subgraph "Capstone2LlvmIrTranslatorX86_impl"
        RegMap["_reg2parentMap"]
        X87Store["_x87DataStoreFunction"]
        X87Load["_x87DataLoadFunction"]
        RegMap --> RAX
        RegMap --> EAX
        RegMap --> AX
        RegMap --> AL
        RegMap --> AH
    end
```

**Sources:**  
[src/capstone2llvmir/x86/x86.cpp](),  
[src/capstone2llvmir/x86/x86_init.cpp](),  
[src/capstone2llvmir/x86/x86_impl.h]()


### ARM, MIPS, PowerPC, and PIC32

Each supported architecture has a dedicated implementation, handling:

- **ARM/Thumb**: Mode switching between ARM and Thumb, register mapping, and instruction translation ([src/capstone2llvmir/arm/arm_init.cpp]())
- **MIPS**: 32/64-bit mode handling, delay slots, and import stubs ([src/bin2llvmir/optimizations/decoder/mips.cpp]())
- **PowerPC**: Register conventions and branch instruction handling ([src/capstone2llvmir/powerpc/powerpc_impl.h]())
- **PIC32**: Uses MIPS translation logic with PIC32-specific adjustments

**Sources:**  
[src/capstone2llvmir/arm/arm_init.cpp](),  
[src/bin2llvmir/optimizations/decoder/mips.cpp](),  
[src/capstone2llvmir/powerpc/powerpc_impl.h]()


## Register Handling

Register modeling is a critical aspect of the translation process. RetDec creates LLVM global variables for each architecture register, including sub-registers and flag bits.

- For architectures like x86, parent-child relationships between registers (e.g., AL ⊂ AX ⊂ EAX ⊂ RAX) are maintained using mapping structures such as `_reg2parentMap`.
- Architectural flags (e.g., x86 EFLAGS) are represented as individual LLVM global variables for each flag bit, enabling precise tracking.

**Sources:**  
[src/capstone2llvmir/x86/x86.cpp:317-341](),  
[include/retdec/capstone2llvmir/x86/x86_defs.h](),  
[src/capstone2llvmir/x86/x86_init.cpp:379-427]()


## Conclusion

The Disassembly and IR Generation system is a crucial component in RetDec's decompilation pipeline. It bridges the gap between raw binary code and structured LLVM IR by:

1. Disassembling machine code instructions
2. Translating them to semantically equivalent LLVM IR
3. Recovering control flow structures
4. Establishing a foundation for subsequent optimization and analysis passes

The architecture-neutral design with architecture-specific implementations allows RetDec to support multiple instruction sets while maintaining a consistent internal representation for the rest of the decompilation process.

---

# Page: Instruction Decoder

# Instruction Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/bin2llvmir/analyses/symbolic_tree.h](include/retdec/bin2llvmir/analyses/symbolic_tree.h)
- [include/retdec/bin2llvmir/optimizations/cond_branch_opt/cond_branch_opt.h](include/retdec/bin2llvmir/optimizations/cond_branch_opt/cond_branch_opt.h)
- [include/retdec/bin2llvmir/optimizations/decoder/decoder.h](include/retdec/bin2llvmir/optimizations/decoder/decoder.h)
- [src/bin2llvmir/analyses/symbolic_tree.cpp](src/bin2llvmir/analyses/symbolic_tree.cpp)
- [src/bin2llvmir/optimizations/cond_branch_opt/cond_branch_opt.cpp](src/bin2llvmir/optimizations/cond_branch_opt/cond_branch_opt.cpp)
- [src/bin2llvmir/optimizations/decoder/decoder.cpp](src/bin2llvmir/optimizations/decoder/decoder.cpp)
- [src/bin2llvmir/optimizations/decoder/ir_modifications.cpp](src/bin2llvmir/optimizations/decoder/ir_modifications.cpp)
- [src/bin2llvmir/optimizations/decoder/mips.cpp](src/bin2llvmir/optimizations/decoder/mips.cpp)
- [src/bin2llvmir/optimizations/dump_module/dump_module.cpp](src/bin2llvmir/optimizations/dump_module/dump_module.cpp)

</details>



The Instruction Decoder is a central component in RetDec's binary analysis pipeline. It is responsible for decoding binary machine code into LLVM IR, reconstructing control flow, and identifying code structure such as functions and basic blocks. The decoder is implemented as the `Decoder` class, an LLVM `ModulePass`, and is located in the `src/bin2llvmir/optimizations/decoder/` directory.

This page documents the design, algorithms, and code structure of the instruction decoder, with a focus on the `Decoder` class, jump target discovery, control flow analysis, and symbolic tree analysis.

For details on how the generated LLVM IR is translated to high-level languages, see page 5 ("High-Level Code Generation").

## Table of Contents

- [Architecture and Position in Pipeline](#architecture-and-position-in-pipeline)
- [Decoding Process](#decoding-process)
- [Jump Target Processing](#jump-target-processing)
- [Instruction Translation](#instruction-translation)
- [Control Flow Reconstruction](#control-flow-reconstruction)
- [IR Transformations](#ir-transformations)
- [Architecture-Specific Handling](#architecture-specific-handling)
- [Symbolic Tree Analysis](#symbolic-tree-analysis)

## Decoder Architecture and Integration

The Instruction Decoder operates after disassembly (using Capstone) and before LLVM IR optimization in the RetDec pipeline. It is responsible for translating disassembled instructions into LLVM IR and reconstructing the program's control flow.

### Decoder in the RetDec Pipeline

**Diagram: Decoder Position in the Pipeline**

```mermaid
graph LR
    "Disassembly(Capstone)"["Disassembly (Capstone)"] --> "Decoder.run()"["Decoder::run()"]
    "Decoder.run()" --> "LLVMIR"["LLVM IR"]
    "LLVMIR" --> "IR_Optimization"["IR Optimization"]
    "IR_Optimization" --> "HLL_Generation"["High-Level Code Generation"]
```

Sources: [src/bin2llvmir/optimizations/decoder/decoder.cpp:49-142](), [include/retdec/bin2llvmir/optimizations/decoder/decoder.h:41-340]()

### Decoder Class and Dependencies

**Diagram: Decoder Class and Key Collaborators**

```mermaid
flowchart TD
    "Decoder"["Decoder (ModulePass)"]
    "Capstone2LlvmIrTranslator"["Capstone2LlvmIrTranslator"]
    "JumpTargets"["JumpTargets"]
    "RangesToDecode"["RangesToDecode"]
    "SymbolicTree"["SymbolicTree"]
    "IRModifier"["IRModifier"]

    "Decoder" --> "Capstone2LlvmIrTranslator"
    "Decoder" --> "JumpTargets"
    "Decoder" --> "RangesToDecode"
    "Decoder" --> "SymbolicTree"
    "Decoder" --> "IRModifier"

    subgraph "Providers"
        "ConfigProvider"["ConfigProvider"]
        "FileImageProvider"["FileImageProvider"]
        "DebugFormatProvider"["DebugFormatProvider"]
        "NamesProvider"["NamesProvider"]
        "AbiProvider"["AbiProvider"]
    end

    "Decoder" --> "ConfigProvider"
    "Decoder" --> "FileImageProvider"
    "Decoder" --> "DebugFormatProvider"
    "Decoder" --> "NamesProvider"
    "Decoder" --> "AbiProvider"
```

Sources: [include/retdec/bin2llvmir/optimizations/decoder/decoder.h:41-340](), [src/bin2llvmir/optimizations/decoder/decoder.cpp:26-42]()

## Decoding Process

The decoding process is managed by the `Decoder::run()` method. This method initializes the translation environment, sets up code ranges and jump targets, and then iteratively decodes instructions, reconstructing control flow and function structure.

### Decoder Initialization and Main Loop

**Diagram: Decoder Main Flow**

```mermaid
flowchart TD
    "Decoder::run()" --> "initTranslator()"
    "Decoder::run()" --> "initDryRunCsInstruction()"
    "Decoder::run()" --> "initEnvironment()"
    "Decoder::run()" --> "initRanges()"
    "Decoder::run()" --> "initJumpTargets()"
    "Decoder::run()" --> "decode()"
    "decode()" --> "decodeJumpTarget()"
    "decode()" --> "getJumpTarget()"
    "Decoder::run()" --> "resolvePseudoCalls()"
    "Decoder::run()" --> "patternsRecognize()"
    "Decoder::run()" --> "finalizePseudoCalls()"
    "Decoder::run()" --> "initConfigFunctions()"
    "Decoder::run()" --> "initializeGpReg_mips()"
```

- The `decode()` method processes jump targets in a loop, decoding instructions at each target and discovering new targets as it proceeds.

Sources: [src/bin2llvmir/optimizations/decoder/decoder.cpp:98-142](), [src/bin2llvmir/optimizations/decoder/decoder.cpp:144-159]()

## Jump Target Discovery and Processing

Jump targets are addresses in the binary that the decoder must process. These include function entry points, branch and call targets, exported/imported symbols, and dynamically discovered targets during decoding.

### Jump Target Queue and Processing

The decoder maintains a queue of jump targets, processing them in order of priority. Each target is decoded, and new targets may be discovered and added to the queue as control flow is analyzed.

**Diagram: Jump Target Processing Loop**

```mermaid
flowchart TD
    "decode()" --> "getJumpTarget()"
    "getJumpTarget()" -->|"Valid Target"| "decodeJumpTarget()"
    "getJumpTarget()" -->|"No More Targets"| "Done"
    "decodeJumpTarget()" --> "FindRange"
    "FindRange" --> "GetBinaryData"
    "GetBinaryData" --> "TranslateInstructions"
    "TranslateInstructions" --> "AnalyzeInstructions"
    "AnalyzeInstructions" --> "IdentifyNewTargets"
    "IdentifyNewTargets" --> "AddToJumpTargetQueue"
    "AddToJumpTargetQueue" --> "getJumpTarget()"
```

- The `decodeJumpTarget()` method decodes instructions at a given address, sets up the appropriate basic block, and analyzes control flow to discover further jump targets.

Sources: [src/bin2llvmir/optimizations/decoder/decoder.cpp:162-342](), [src/bin2llvmir/optimizations/decoder/decoder.cpp:823-992]()

## Instruction Translation

The decoder uses the `Capstone2LlvmIrTranslator` to convert disassembled instructions into LLVM IR. This translation is performed in a loop for each jump target, continuing until a basic block ending condition is met.

### Translation Loop

**Diagram: Instruction Translation Loop**

```mermaid
flowchart TD
    "StartTranslation" --> "GetBytesAtAddress"
    "GetBytesAtAddress" --> "translate()"
    "translate()" --> "CheckTranslationResult"
    "CheckTranslationResult" -->|"Success"| "ProcessInstruction"
    "CheckTranslationResult" -->|"Failure"| "EndTranslation"
    "ProcessInstruction" --> "AddToLlvm2CapstoneMap"
    "AddToLlvm2CapstoneMap" --> "CheckBasicBlockEnd"
    "CheckBasicBlockEnd" -->|"No"| "MoveToNextInstruction"
    "CheckBasicBlockEnd" -->|"Yes"| "EndTranslation"
    "MoveToNextInstruction" --> "translate()"
```

- The `translate()` method may handle architecture-specific quirks, such as switching between MIPS 32-bit and 64-bit modes if decoding fails in one mode.

Sources: [src/bin2llvmir/optimizations/decoder/decoder.cpp:344-366]()

## Control Flow Analysis and Reconstruction

A primary responsibility of the decoder is to reconstruct control flow from binary code, including function calls, returns, branches, and switch statements.

### Control Flow Analysis

The decoder analyzes each translated instruction to identify control flow changes using `getJumpTargetsFromInstruction()`. This function detects:

- Function calls
- Returns
- Unconditional branches
- Conditional branches
- Switch tables

**Diagram: Control Flow Analysis in Decoder**

```mermaid
flowchart TD
    "getJumpTargetsFromInstruction()" --> "DetermineInstructionType"
    "DetermineInstructionType" -->|"Call"| "HandleFunctionCall"
    "DetermineInstructionType" -->|"Return"| "HandleReturn"
    "DetermineInstructionType" -->|"Branch"| "HandleUnconditionalBranch"
    "DetermineInstructionType" -->|"ConditionalBranch"| "HandleConditionalBranch"
    "DetermineInstructionType" -->|"Other"| "AnalyzeForDataReferences"

    "HandleFunctionCall" --> "getJumpTarget()"
    "getJumpTarget()" --> "getOrCreateCallTarget()"
    "getOrCreateCallTarget()" --> "transformToCall()"
    "transformToCall()" --> "AddCallTargetToQueue"

    "HandleConditionalBranch" --> "ComputeCondTarget"
    "ComputeCondTarget" --> "ComputeFallthroughTarget"
    "ComputeFallthroughTarget" --> "transformToCondBranch()"
    "transformToCondBranch()" --> "AddBothTargetsToQueue"

    "HandleUnconditionalBranch" --> "TryIdentifySwitch"
    "TryIdentifySwitch" -->|"SwitchFound"| "HandleSwitchTable"
    "TryIdentifySwitch" -->|"NotSwitch"| "HandleSimpleBranch"
```

- The decoder uses pattern matching to detect complex control structures, especially switch statements, using `getJumpTargetSwitch()`.

Sources: [src/bin2llvmir/optimizations/decoder/decoder.cpp:477-821](), [src/bin2llvmir/optimizations/decoder/decoder.cpp:997-1343]()

## IR Transformations

During decoding, pseudo-calls are generated to represent control flow changes. The decoder then transforms these pseudo-calls into proper LLVM IR constructs.

### Transformation Functions

The following transformation functions are provided by the decoder:

| Function Name           | Purpose                                         | Source Code Location |
|------------------------|-------------------------------------------------|---------------------|
| `transformToCall`      | Converts a pseudo call to a real function call  | [src/bin2llvmir/optimizations/decoder/ir_modifications.cpp:14-30]() |
| `transformToCondCall`  | Creates a conditional function call             | [src/bin2llvmir/optimizations/decoder/ir_modifications.cpp:32-54]() |
| `transformToReturn`    | Converts a pseudo call to a return instruction  | [src/bin2llvmir/optimizations/decoder/ir_modifications.cpp:56-67]() |
| `transformToBranch`    | Creates an unconditional branch                 | [src/bin2llvmir/optimizations/decoder/ir_modifications.cpp:69-79]() |
| `transformToCondBranch`| Creates a conditional branch                    | [src/bin2llvmir/optimizations/decoder/ir_modifications.cpp:81-93]() |
| `transformToSwitch`    | Generates a switch instruction                  | [src/bin2llvmir/optimizations/decoder/ir_modifications.cpp:95-143]() |

These functions ensure that the final LLVM IR accurately represents the control flow of the original binary.

Sources: [src/bin2llvmir/optimizations/decoder/ir_modifications.cpp:14-143]()

## Architecture-Specific Handling

The decoder contains specialized logic for different CPU architectures, as binary code patterns and control flow idioms vary.

### Architecture-Specific Decoding

**Diagram: Architecture-Specific Dry Run Dispatch**

```mermaid
flowchart TD
    "decodeJumpTargetDryRun()" --> "CheckArchitecture"
    "CheckArchitecture" -->|"x86"| "decodeJumpTargetDryRun_x86()"
    "CheckArchitecture" -->|"ARM"| "decodeJumpTargetDryRun_arm()"
    "CheckArchitecture" -->|"ARM64"| "decodeJumpTargetDryRun_arm64()"
    "CheckArchitecture" -->|"MIPS/PIC32"| "decodeJumpTargetDryRun_mips()"
    "CheckArchitecture" -->|"PowerPC"| "decodeJumpTargetDryRun_ppc()"
    "decodeJumpTargetDryRun_x86()" --> "ReturnResult"
    "decodeJumpTargetDryRun_arm()" --> "ReturnResult"
    "decodeJumpTargetDryRun_arm64()" --> "ReturnResult"
    "decodeJumpTargetDryRun_mips()" --> "ReturnResult"
    "decodeJumpTargetDryRun_ppc()" --> "ReturnResult"
```

#### Examples of Architecture-Specific Logic

- **MIPS**: Handles 32/64-bit mode switching, delay slots, and GP register initialization.
- **ARM**: Detects ARM/Thumb mode, branch with link, and conditional execution.
- **x86**: Recognizes function termination, system calls, and switch tables.

Sources: [src/bin2llvmir/optimizations/decoder/decoder.cpp:374-403](), [src/bin2llvmir/optimizations/decoder/mips.cpp:19-186]()

## Symbolic Tree Analysis

The `SymbolicTree` class is used by the decoder to analyze instruction operands, track values through registers and memory, and recognize complex control flow patterns.

### SymbolicTree Structure and Usage

**Diagram: SymbolicTree Class Structure**

```mermaid
classDiagram
    class "SymbolicTree" {
        +llvm::Value* value
        +llvm::Value* user
        +std::vector<SymbolicTree> ops
        +simplifyNode()
        +solveMemoryLoads()
        +getPreOrder()
        +getPostOrder()
        +getLevelOrder()
    }
    "SymbolicTree" "1" -- "0..n" "SymbolicTree" : contains
```

- The `SymbolicTree` is used for:
    - Jump target analysis (resolving indirect jumps/calls)
    - Switch statement detection
    - Value tracking through loads/stores
    - Pattern matching using the `match()` function

| Construction Method      | Description                                      |
|-------------------------|--------------------------------------------------|
| `PrecomputedRda`        | Uses precomputed reaching definitions analysis    |
| `OnDemandRda`           | Computes reaching definitions on demand           |
| `Linear`                | Lightweight, linear analysis without RDA         |

Core operations include tree construction, simplification, pattern matching, and memory solving.

Sources: [include/retdec/bin2llvmir/analyses/symbolic_tree.h:42-194](), [src/bin2llvmir/analyses/symbolic_tree.cpp:30-766]()

## Limitations and Challenges

The instruction decoder faces several challenges:

1. **Indirect Jumps**: Resolving the targets of indirect jumps and calls can be difficult
2. **Data vs. Code**: Distinguishing between code and data in the binary
3. **Switch Tables**: Accurately identifying and reconstructing switch statements
4. **Function Boundaries**: Determining where functions begin and end
5. **Architecture-Specific Idioms**: Handling special patterns in each architecture

To address these challenges, the decoder employs:
- Symbolic execution for indirect jump analysis
- Dry run validation to verify code regions
- Static pattern recognition for common constructs
- Multiple architecture-specific detection strategies

Sources: [src/bin2llvmir/optimizations/decoder/decoder.cpp:161-343]()

---

# Page: Capstone to LLVM IR Translation

# Capstone to LLVM IR Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/deps.cmake](cmake/deps.cmake)
- [include/retdec/capstone2llvmir/powerpc/powerpc_defs.h](include/retdec/capstone2llvmir/powerpc/powerpc_defs.h)
- [include/retdec/capstone2llvmir/x86/x86.h](include/retdec/capstone2llvmir/x86/x86.h)
- [include/retdec/capstone2llvmir/x86/x86_defs.h](include/retdec/capstone2llvmir/x86/x86_defs.h)
- [src/capstone2llvmir/arm/arm_init.cpp](src/capstone2llvmir/arm/arm_init.cpp)
- [src/capstone2llvmir/powerpc/powerpc_impl.h](src/capstone2llvmir/powerpc/powerpc_impl.h)
- [src/capstone2llvmir/powerpc/powerpc_init.cpp](src/capstone2llvmir/powerpc/powerpc_init.cpp)
- [src/capstone2llvmir/x86/x86.cpp](src/capstone2llvmir/x86/x86.cpp)
- [src/capstone2llvmir/x86/x86_impl.h](src/capstone2llvmir/x86/x86_impl.h)
- [src/capstone2llvmir/x86/x86_init.cpp](src/capstone2llvmir/x86/x86_init.cpp)
- [tests/capstone2llvmir/arm_tests.cpp](tests/capstone2llvmir/arm_tests.cpp)
- [tests/capstone2llvmir/capstone2llvmir_tests.h](tests/capstone2llvmir/capstone2llvmir_tests.h)
- [tests/capstone2llvmir/powerpc_tests.cpp](tests/capstone2llvmir/powerpc_tests.cpp)
- [tests/capstone2llvmir/x86_tests.cpp](tests/capstone2llvmir/x86_tests.cpp)

</details>



## Purpose and Scope

This page documents the Capstone to LLVM IR Translation subsystem in RetDec. This subsystem is responsible for converting Capstone-disassembled machine instructions into LLVM Intermediate Representation (IR). This translation is a core step in the decompilation pipeline, enabling further analysis, optimization, and high-level code generation.

For details on the instruction decoding process that invokes this translation, see page [3.1].

Sources: [src/capstone2llvmir/x86/x86.cpp](), [src/capstone2llvmir/x86/x86_impl.h](), [src/capstone2llvmir/arm/arm_init.cpp](), [src/capstone2llvmir/powerpc/powerpc_impl.h]()

## System Overview

The Capstone to LLVM IR Translation subsystem provides a unified interface for translating Capstone instructions from multiple architectures (x86/x86_64, ARM, PowerPC, MIPS) into LLVM IR. Each supported architecture has a dedicated implementation that handles its specific instruction set and register model.

### System-to-Code Mapping Diagram

```mermaid
%% System-to-Code Mapping: Capstone2LlvmIrTranslator and Implementations
classDiagram
    class "Capstone2LlvmIrTranslator" {
        <<interface>>
        +translateOne()
        +translate()
        +getRegister()
        +isPseudoCall()
        +modifyBasicMode()
        +getBasicMode()
    }
    class "Capstone2LlvmIrTranslator_impl" {
        <<abstract>>
        -cs_arch _arch
        -cs_mode _basicMode
        -llvm::Module* _module
        -std::map reg2name
        -std::map reg2type
        #translateInstruction()*
        #loadRegister()*
        #storeRegister()*
    }
    class "Capstone2LlvmIrTranslatorX86_impl" {
        -std::vector _reg2parentMap
        -llvm::Function* _x87DataStoreFunction
        -llvm::Function* _x87DataLoadFunction
        #generateRegisters16()
        #generateRegisters32()
        #generateRegisters64()
        #translateAdd()
        #translateSub()
        #translateMov()
    }
    class "Capstone2LlvmIrTranslatorArm_impl" {
        #generateRegisters()
        #translateBranch()
        #translateLoad()
        #translateStore()
    }
    class "Capstone2LlvmIrTranslatorPowerpc_impl" {
        #generateRegisters()
        #translateAdd()
        #translateStore()
    }
    Capstone2LlvmIrTranslator <|.. Capstone2LlvmIrTranslator_impl
    Capstone2LlvmIrTranslator_impl <|-- Capstone2LlvmIrTranslatorX86_impl
    Capstone2LlvmIrTranslator_impl <|-- Capstone2LlvmIrTranslatorArm_impl
    Capstone2LlvmIrTranslator_impl <|-- Capstone2LlvmIrTranslatorPowerpc_impl
```
Sources: [src/capstone2llvmir/x86/x86_impl.h](), [src/capstone2llvmir/powerpc/powerpc_impl.h]()

### High-Level Data Flow

```mermaid
%% Data Flow: Capstone2LlvmIrTranslator in the Decompilation Pipeline
flowchart TD
    "Decoder" -->|"calls"| "Capstone2LlvmIrTranslator"
    "Capstone2LlvmIrTranslator" -->|"delegates to"| "Capstone2LlvmIrTranslatorX86_impl"
    "Capstone2LlvmIrTranslator" -->|"delegates to"| "Capstone2LlvmIrTranslatorArm_impl"
    "Capstone2LlvmIrTranslator" -->|"delegates to"| "Capstone2LlvmIrTranslatorPowerpc_impl"
    "Capstone2LlvmIrTranslatorX86_impl" -->|"uses"| "Capstone"
    "Capstone2LlvmIrTranslatorArm_impl" -->|"uses"| "Capstone"
    "Capstone2LlvmIrTranslatorPowerpc_impl" -->|"uses"| "Capstone"
    "Capstone2LlvmIrTranslatorX86_impl" -->|"generates"| "LLVM IR"
    "Capstone2LlvmIrTranslatorArm_impl" -->|"generates"| "LLVM IR"
    "Capstone2LlvmIrTranslatorPowerpc_impl" -->|"generates"| "LLVM IR"
```
Sources: [src/capstone2llvmir/x86/x86.cpp](), [src/capstone2llvmir/x86/x86_impl.h](), [src/bin2llvmir/optimizations/decoder/decoder.h]()

## Core Components

The translation system is structured as follows:

| Component | Description | Key Code Entities |
|-----------|-------------|------------------|
| Capstone2LlvmIrTranslator | Abstract interface for translation | `Capstone2LlvmIrTranslator` (interface) |
| Capstone2LlvmIrTranslator_impl | Abstract base implementation | `Capstone2LlvmIrTranslator_impl` (template) |
| Capstone2LlvmIrTranslatorX86_impl | x86/x86_64 implementation | `Capstone2LlvmIrTranslatorX86_impl` |
| Capstone2LlvmIrTranslatorArm_impl | ARM/Thumb implementation | `Capstone2LlvmIrTranslatorArm_impl` |
| Capstone2LlvmIrTranslatorPowerpc_impl | PowerPC implementation | `Capstone2LlvmIrTranslatorPowerpc_impl` |

Each implementation provides:
- Register mapping and initialization
- Instruction translation logic
- Architecture-specific helpers

Sources: [src/capstone2llvmir/x86/x86_impl.h](), [src/capstone2llvmir/powerpc/powerpc_impl.h](), [src/capstone2llvmir/arm/arm_init.cpp]()

## Translation Process

The translation process consists of the following steps:

1. **Initialization**: The translator is initialized for the target architecture and mode. This sets up register mappings and the LLVM environment.
2. **Disassembly**: Capstone disassembles the binary code into `cs_insn` structures.
3. **Instruction Translation**: Each Capstone instruction is translated into LLVM IR using architecture-specific logic.
4. **Register and Flag Handling**: Register reads/writes and flag updates are mapped to LLVM global variables.
5. **Result Collection**: The generated LLVM IR and translation metadata are returned to the caller.

### Translation Sequence

```mermaid
sequenceDiagram
    participant "Decoder"
    participant "Capstone2LlvmIrTranslator"
    participant "Capstone"
    participant "LLVM IR Builder"
    "Decoder"->>"Capstone2LlvmIrTranslator": "initialize(arch, mode)"
    "Decoder"->>"Capstone2LlvmIrTranslator": "translate(bytes, address)"
    "Capstone2LlvmIrTranslator"->>"Capstone": "disassemble(bytes, address)"
    "Capstone"-->>"Capstone2LlvmIrTranslator": "cs_insn"
    "Capstone2LlvmIrTranslator"->>"LLVM IR Builder": "translateInstruction(cs_insn)"
    "LLVM IR Builder"-->>"Capstone2LlvmIrTranslator": "LLVM instructions"
    "Capstone2LlvmIrTranslator"-->>"Decoder": "TranslationResult"
```
Sources: [src/bin2llvmir/optimizations/decoder/decoder.cpp:344-366](), [src/capstone2llvmir/x86/x86.cpp:220-240]()

### Initialization

Initialization prepares the translation environment:

- The Capstone engine is configured for the target architecture and mode.
- The LLVM module is set up, including architecture-specific data layout.
- Register mappings are created, mapping machine registers to LLVM global variables.

Example initialization (see code for details):

```cpp
auto translator = Capstone2LlvmIrTranslator::createX86_32(module);
```

Sources: [tests/capstone2llvmir/x86_tests.cpp:42-57](), [src/capstone2llvmir/x86/x86.cpp:14-25]()

### Register Mapping

Register mapping is architecture-specific and is handled by each implementation. The mapping includes:

| Register Type      | Mapping Strategy                                                                 |
|--------------------|---------------------------------------------------------------------------------|
| General Purpose    | LLVM global variables with bit widths matching the register size                 |
| Flag Registers     | Individual LLVM globals for each flag (e.g., ZF, CF, SF, OF, PF)                |
| FPU Registers      | x87 stack handled via pseudo-functions and special globals                       |
| SIMD Registers     | MMX/XMM/YMM/ZMM registers mapped to LLVM globals of appropriate vector size      |
| Special Registers  | Architecture-specific handling (e.g., EFLAGS, segment registers, control regs)   |

#### Example: X86 Register Hierarchy

```mermaid
%% X86 Register Hierarchy Mapping
graph TD
    "RAX[64]" --> "EAX[32]"
    "EAX[32]" --> "AX[16]"
    "AX[16]" --> "AH[8]"
    "AX[16]" --> "AL[8]"
```
Sources: [src/capstone2llvmir/x86/x86_init.cpp:574-643](), [src/capstone2llvmir/x86/x86.cpp:153-158]()

#### Register Mapping Code

Register mapping logic is implemented in:

- `Capstone2LlvmIrTranslatorX86_impl::generateRegistersCommon()` [src/capstone2llvmir/x86/x86.cpp:321-574]()
- `Capstone2LlvmIrTranslatorX86_impl::initializeRegistersParentMap*()` [src/capstone2llvmir/x86/x86_init.cpp:494-598]()

### Instruction Translation

Instruction translation is performed by architecture-specific methods, which:

- Load operands from registers or memory
- Perform the operation using LLVM IR instructions
- Store results back to registers or memory
- Update flags as needed

#### Instruction Translation Flow

```mermaid
flowchart TD
    "translateInstruction()" --> "loadOperands()"
    "loadOperands()" --> "executeOperation()"
    "executeOperation()" --> "storeResults()"
    "storeResults()" --> "updateFlags()"
```
Sources: [src/capstone2llvmir/x86/x86.cpp:220-240](), [src/capstone2llvmir/x86/x86_impl.h:71-121]()

#### Control Flow Translation

Control flow instructions (branches, calls, returns) are handled by dedicated translation methods, which create the appropriate LLVM IR control flow constructs.

Sources: [src/capstone2llvmir/x86/x86_impl.h:242-314]()

## Architecture-Specific Translation Details

### X86 Translation

The x86/x86_64 translator (`Capstone2LlvmIrTranslatorX86_impl`) handles:

- Register aliasing and sub-registers (e.g., AH, AL, AX, EAX, RAX)
- Explicit flag tracking (CF, ZF, SF, OF, PF, etc.)
- x87 FPU stack via pseudo-functions and special globals
- SIMD (MMX, XMM, YMM, ZMM) register handling

#### X86 Register Hierarchy

```mermaid
%% X86 Register Hierarchy
graph TD
    "RAX[64]" --> "EAX[32]"
    "EAX[32]" --> "AX[16]"
    "AX[16]" --> "AH[8]"
    "AX[16]" --> "AL[8]"
```
Sources: [src/capstone2llvmir/x86/x86_init.cpp:574-643](), [src/capstone2llvmir/x86/x86.cpp:153-158]()

#### Flag Register Operations

Flag registers are updated after relevant instructions using dedicated helper functions.

```mermaid
%% X86 Flag Calculation Flow
flowchart TD
    "Operation" --> "Result"
    "Result" --> "ZF[Zero Flag]"
    "Result" --> "SF[Sign Flag]"
    "Result" --> "CF[Carry Flag]"
    "Result" --> "OF[Overflow Flag]"
    "Result" --> "PF[Parity Flag]"
    "ZF" --> "Store ZF"
    "SF" --> "Store SF"
    "CF" --> "Store CF"
    "OF" --> "Store OF"
    "PF" --> "Store PF"
```
Sources: [src/capstone2llvmir/x86/x86.cpp:835-844](), [src/capstone2llvmir/x86/x86_impl.h:161-184]()

## Integration with Decoder

The Decoder component orchestrates the translation process by:

- Identifying code entry points and jump targets
- Disassembling instructions using Capstone
- Invoking the Capstone2LlvmIrTranslator for each instruction
- Building the LLVM IR control flow graph

### Decoder-Translator Integration

```mermaid
%% Decoder and Capstone2LlvmIrTranslator Integration
flowchart TD
    "Decoder.decode()" --> "Decoder.getJumpTarget()"
    "Decoder.getJumpTarget()" --> "Decoder.decodeJumpTarget()"
    "Decoder.decodeJumpTarget()" --> "Decoder.translate()"
    "Decoder.translate()" --> "Capstone2LlvmIrTranslator"
    "Capstone2LlvmIrTranslator" --> "Capstone2LlvmIrTranslatorX86_impl"
    "Capstone2LlvmIrTranslator" --> "Capstone2LlvmIrTranslatorArm_impl"
    "Capstone2LlvmIrTranslator" --> "Capstone2LlvmIrTranslatorPowerpc_impl"
```
Sources: [src/bin2llvmir/optimizations/decoder/decoder.cpp:144-366]()

## Translation Result

The translation result includes:

- The generated LLVM IR instructions
- The original Capstone instruction metadata
- Control flow information (for branches, calls, returns)
- Status of translation (success/failure)

This result is used by the Decoder to construct the program's control flow graph and to continue decompilation.

Sources: [src/bin2llvmir/optimizations/decoder/decoder.cpp:344-366]()

## Special Cases and Edge Handling

### Delay Slots

Some architectures (notably MIPS) have delay slots, where the instruction following a branch is executed before the branch takes effect. The translator and decoder handle these cases explicitly.

```mermaid
%% Delay Slot Handling
flowchart TD
    "Branch Instruction" --> "Delay Slot Instruction"
    "Delay Slot Instruction" --> "Branch Target"
    "Branch Instruction" -.-> "Branch taken after delay slot"
```
Sources: [src/bin2llvmir/optimizations/decoder/decoder.cpp:334-337]()

### Register Mapping Challenges

- **X86 Register Aliasing**: Sub-registers (e.g., AL, AH, AX, EAX, RAX) require parent-child mapping logic.
- **ARM Mode Switching**: ARM/Thumb mode affects instruction decoding and register usage.
- **PowerPC Condition Registers**: Special handling for condition register fields.

Sources: [src/capstone2llvmir/x86/x86.cpp:661-823](), [src/bin2llvmir/optimizations/decoder/decoder.cpp:355-366]()

## Testing and Verification

The translation subsystem is covered by comprehensive tests:

- **Unit Tests**: Validate translation of individual instructions for each architecture.
- **Integration Tests**: Validate translation of instruction sequences and control flow.
- **Architecture-Specific Tests**: Cover unique features and edge cases for x86, ARM, PowerPC, etc.

Sources: [tests/capstone2llvmir/x86_tests.cpp](), [tests/capstone2llvmir/arm_tests.cpp](), [tests/capstone2llvmir/powerpc_tests.cpp]()

## Summary

The Capstone to LLVM IR Translation system is a vital component of RetDec, providing the bridge between machine code and LLVM IR. It handles the complexities of different processor architectures and instruction sets, producing LLVM IR that preserves the semantics of the original code. This IR can then be analyzed, optimized, and eventually converted to high-level language code in the later stages of the decompilation process.

---

# Page: LLVM IR Optimization

# LLVM IR Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/bin2llvmir/optimizations/param_return/param_return.h](include/retdec/bin2llvmir/optimizations/param_return/param_return.h)
- [include/retdec/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.h](include/retdec/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.h)
- [include/retdec/bin2llvmir/providers/abi/abi.h](include/retdec/bin2llvmir/providers/abi/abi.h)
- [src/bin2llvmir/optimizations/param_return/param_return.cpp](src/bin2llvmir/optimizations/param_return/param_return.cpp)
- [src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp](src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp)
- [src/bin2llvmir/providers/abi/abi.cpp](src/bin2llvmir/providers/abi/abi.cpp)
- [src/bin2llvmir/providers/calling_convention/x64/x64_conv.cpp](src/bin2llvmir/providers/calling_convention/x64/x64_conv.cpp)
- [tests/bin2llvmir/optimizations/param_return/param_return_tests.cpp](tests/bin2llvmir/optimizations/param_return/param_return_tests.cpp)

</details>



This page documents the LLVM IR optimization phase in RetDec's decompilation pipeline. After a binary is parsed and translated to LLVM IR, a series of custom optimization passes are applied to transform the low-level, machine-like IR into a form suitable for high-level code generation. This phase is critical for recovering function signatures, variable types, and control flow structures.

For details on the initial IR generation, see page [3] and [3.2]. For high-level code generation, see page [5].


## Overview of LLVM IR Optimization

RetDec's LLVM IR optimization phase consists of a sequence of custom passes that incrementally raise the abstraction level of the IR. The main goals are:

- Recovering stack/local variables
- Inferring function parameters and return types
- Reconstructing control flow
- Propagating type information
- Cleaning up stack pointer and redundant operations

### Diagram: LLVM IR Optimization Pipeline

```mermaid
flowchart TB
    subgraph "LLVMIR_Optimization_Pipeline"
        "InitialLLVMIR"["Initial LLVM IR (machine-like)"]
        "StackPointerOpsRemove"["StackPointerOpsRemove (stack pointer cleanup)"]
        "ParamReturn"["ParamReturn (parameter/return analysis)"]
        "TypeRecovery"["Type Recovery"]
        "ControlFlowReconstruction"["Control Flow Reconstruction"]
        "HighLevelIR"["High-level LLVM IR"]
        
        "InitialLLVMIR" --> "StackPointerOpsRemove"
        "StackPointerOpsRemove" --> "ParamReturn"
        "ParamReturn" --> "TypeRecovery"
        "TypeRecovery" --> "ControlFlowReconstruction"
        "ControlFlowReconstruction" --> "HighLevelIR"
    end
```
Sources: [src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp:1-203](), [src/bin2llvmir/optimizations/param_return/param_return.cpp:1-1244](), [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:1-146]()


## Main Optimization Passes

RetDec applies several custom passes to the LLVM IR. The most important are:

### 1. Stack Pointer Operations Removal

The `StackPointerOpsRemove` pass removes unnecessary stack pointer operations and cleans up stack pointer stores that are artifacts of the original machine code.

**Key class:** `StackPointerOpsRemove`  
**File:** `src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp`

#### Diagram: Stack Pointer Operation Removal

```mermaid
flowchart TD
    "StackPointerOpsRemove.run()"["StackPointerOpsRemove::run()"]
    "removeStackPointerStores()"["removeStackPointerStores()"]
    "removePreservationStores()"["removePreservationStores()"]

    "StackPointerOpsRemove.run()" --> "removeStackPointerStores()"
    "StackPointerOpsRemove.run()" --> "removePreservationStores()"
```
Sources: [src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp:60-199](), [include/retdec/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.h:19-35]()

---

### 2. Parameter and Return Analysis

The `ParamReturn` pass is responsible for recovering function parameters and return values. It analyzes data flow, calling conventions, debug info, demangled names, and library type information to infer accurate function signatures.

**Key class:** `ParamReturn`  
**File:** `src/bin2llvmir/optimizations/param_return/param_return.cpp`

#### Diagram: ParamReturn Pass Data Flow

```mermaid
flowchart TD
    "ParamReturn.runOnModule()"["ParamReturn::runOnModule()"]
    "collectAllCalls()"["collectAllCalls()"]
    "filterCalls()"["filterCalls()"]
    "propagateWrapped()"["propagateWrapped()"]
    "applyToIr()"["applyToIr()"]

    "ParamReturn.runOnModule()" --> "collectAllCalls()"
    "collectAllCalls()" --> "filterCalls()"
    "filterCalls()" --> "propagateWrapped()"
    "propagateWrapped()" --> "applyToIr()"
```
Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:53-109](), [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:31-140]()

---

### 3. Type Recovery

Type recovery is performed as part of parameter/return analysis and other passes. It uses usage patterns, debug info, demangled names, and ABI information to infer types for variables and function signatures.

**Relevant code:**  
- `ParamReturn::extractType()`  
- `ParamReturn::modifyType()`

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:808-924]()

---

### 4. Control Flow and Data Flow Analysis

Control flow and data flow analyses are used to reconstruct high-level control structures and track variable usage. These analyses are integrated into the parameter/return analysis and other passes.

**Relevant code:**  
- `ReachingDefinitionsAnalysis` (used in `ParamReturn`)
- Data flow tracking in `ParamReturn::collectAllCalls()`

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:96]()


## Implementation Details

### ParamReturn: Function Parameter and Return Value Analysis

The `ParamReturn` class is the main entry point for parameter and return value analysis. It is implemented as an LLVM `ModulePass` and orchestrates the following steps:

1. **Call Collection:** Scans the module for all function calls and creates a `DataFlowEntry` for each function or call target.
2. **Data Extraction:** Gathers extra data from debug info, demangled names, configuration, and library type info.
3. **Filtering:** Applies calling convention-specific filters to distinguish real parameters from incidental memory/register usage.
4. **Wrapper Propagation:** Propagates parameter/return info from wrapper functions (e.g., PLT stubs) to the actual library functions.
5. **IR Modification:** Updates the LLVM IR to reflect the recovered function signatures and argument types.

#### Diagram: ParamReturn Class and Data Flow

```mermaid
flowchart TD
    "ParamReturn"["ParamReturn (ModulePass)"]
    "collectAllCalls()"["collectAllCalls()"]
    "createDataFlowEntry()"["createDataFlowEntry()"]
    "filterCalls()"["filterCalls()"]
    "propagateWrapped()"["propagateWrapped()"]
    "applyToIr()"["applyToIr()"]

    "ParamReturn" --> "collectAllCalls()"
    "collectAllCalls()" --> "createDataFlowEntry()"
    "ParamReturn" --> "filterCalls()"
    "ParamReturn" --> "propagateWrapped()"
    "ParamReturn" --> "applyToIr()"
```
Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:53-109](), [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:31-140]()

#### Data Sources Used in ParamReturn

| Data Source                  | Code Entity / Provider                | Usage in Analysis                        |
|------------------------------|---------------------------------------|------------------------------------------|
| Reaching Definitions         | `ReachingDefinitionsAnalysis`         | Tracks variable definitions/uses         |
| Debug Information            | `DebugFormatProvider`                 | Provides original function signatures    |
| Demangler                    | `DemanglerProvider`                   | Recovers C++/mangled function signatures |
| ABI Information              | `AbiProvider` / `Abi`                 | Determines calling conventions           |
| Config Settings              | `ConfigProvider`                      | User-supplied overrides                  |
| Library Type Information     | `LtiProvider`                         | Known library function signatures        |

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:187-352](), [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:31-140]()

---

### Calling Convention and ABI Handling

RetDec supports multiple calling conventions and architectures. The ABI and calling convention are determined using the `AbiProvider` and `CallingConvention` classes. This affects how parameters and return values are identified.

#### Diagram: ABI and Calling Convention Selection

```mermaid
flowchart TD
    "AbiProvider::addAbi()"["AbiProvider::addAbi()"]
    "Abi"["Abi"]
    "CallingConvention"["CallingConvention"]
    "Config"["Config"]

    "AbiProvider::addAbi()" --> "Abi"
    "Abi" --> "CallingConvention"
    "Abi" --> "Config"
```
Sources: [src/bin2llvmir/providers/abi/abi.cpp:262-287](), [src/bin2llvmir/providers/calling_convention/x64/x64_conv.cpp:16-32](), [include/retdec/bin2llvmir/providers/abi/abi.h:26-157]()

---

### PLT Wrapper and Library Function Integration

For dynamically-linked functions (e.g., via the Procedure Linkage Table), RetDec:

- Detects wrapper functions (PLT stubs)
- Propagates parameter/return info from the wrapper to the real function
- Connects wrappers so that calls are redirected with correct signatures

#### Diagram: PLT Wrapper Propagation

```mermaid
flowchart TD
    "getWrapper()"["ParamReturn::getWrapper()"]
    "propagateWrapped()"["ParamReturn::propagateWrapped()"]
    "connectWrappers()"["ParamReturn::connectWrappers()"]
    "applyToIr()"["ParamReturn::applyToIr()"]

    "getWrapper()" --> "propagateWrapped()"
    "propagateWrapped()" --> "connectWrappers()"
    "connectWrappers()" --> "applyToIr()"
```
Sources: [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:93-124](), [src/bin2llvmir/optimizations/param_return/param_return.cpp:926-1190]()


## Example Transformations

The following examples illustrate the effect of RetDec's LLVM IR optimization passes.

### Example: Stack Variable Recovery

**Before:**
```
%stack_offset = add i32 %esp, -8
store i32 123, i32* %stack_offset
%val = load i32, i32* %stack_offset
```
**After:**
```
%local_var = alloca i32
store i32 123, i32* %local_var
%val = load i32, i32* %local_var
```
Sources: [src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp:69-106]()

---

### Example: Function Parameter Recovery

**Before:**
```
define void @function() {
  %stack_-4 = alloca i32
  %stack_-8 = alloca i32
  store i32 123, i32* %stack_-4
  store i32 456, i32* %stack_-8
  %func_ptr = bitcast i32* @global to void()*
  call void %func_ptr()
  ret void
}
```
**After:**
```
define void @function() {
  %stack_-4 = alloca i32
  %stack_-8 = alloca i32
  store i32 123, i32* %stack_-4
  store i32 456, i32* %stack_-8
  %func_ptr = bitcast i32* @global to void()*
  %arg1 = load i32, i32* %stack_-8
  %arg2 = load i32, i32* %stack_-4
  %typed_func = bitcast void ()* %func_ptr to void (i32, i32)*
  call void %typed_func(i32 %arg1, i32 %arg2)
  ret void
}
```
Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:990-1075]()

---

### Example: Return Value Recovery

**Before:**
```
define void @function() {
  %result = call void @library_func()
  %eax = load i32, i32* @eax
  ret void
}
```
**After:**
```
define i32 @function() {
  %result = call i32 @library_func()
  store i32 %result, i32* @eax
  %return_val = load i32, i32* @eax
  ret i32 %return_val
}
```
Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:990-1075]()


## Integration with LLVM Optimization Pipeline

RetDec's custom passes are run before standard LLVM optimization passes. This ensures that the IR is in a high-level, analyzable form before further simplification and code generation.

### Diagram: Optimization Pass Integration

```mermaid
flowchart TD
    "InitialLLVMIR"["Initial LLVM IR"]
    "RetDecCustomPasses"["RetDec Custom Passes"]
    "LLVMStandardPasses"["LLVM Standard Passes"]
    "OptimizedLLVMIR"["Optimized LLVM IR"]

    "InitialLLVMIR" --> "RetDecCustomPasses"
    "RetDecCustomPasses" --> "LLVMStandardPasses"
    "LLVMStandardPasses" --> "OptimizedLLVMIR"
```
Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:1-1244](), [src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp:1-203]()


## Performance Considerations

The optimization process has been refined over time to improve both speed and quality:
- Register localization (transforming global variables to local variables) speeds up decompilation by about 20% on average
- Parameter and return analysis has been optimized to handle large binaries efficiently
- Signature matching for common libraries reduces the need for complex analysis

Sources: [CHANGELOG.md:104-106](), [CHANGELOG.md:119]()

This comprehensive set of optimization passes turns the low-level LLVM IR derived from machine code into a form that can be effectively translated into human-readable high-level language code, completing a crucial step in the decompilation process.

---

# Page: Parameter and Return Analysis

# Parameter and Return Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/bin2llvmir/optimizations/param_return/param_return.h](include/retdec/bin2llvmir/optimizations/param_return/param_return.h)
- [include/retdec/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.h](include/retdec/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.h)
- [include/retdec/bin2llvmir/providers/abi/abi.h](include/retdec/bin2llvmir/providers/abi/abi.h)
- [src/bin2llvmir/optimizations/param_return/param_return.cpp](src/bin2llvmir/optimizations/param_return/param_return.cpp)
- [src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp](src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp)
- [src/bin2llvmir/providers/abi/abi.cpp](src/bin2llvmir/providers/abi/abi.cpp)
- [src/bin2llvmir/providers/calling_convention/x64/x64_conv.cpp](src/bin2llvmir/providers/calling_convention/x64/x64_conv.cpp)
- [tests/bin2llvmir/optimizations/param_return/param_return_tests.cpp](tests/bin2llvmir/optimizations/param_return/param_return_tests.cpp)

</details>



## Purpose and Scope

The Parameter and Return Analysis system in RetDec is responsible for recovering function parameter types, parameter names, and return values from binary code. It is implemented as an LLVM `ModulePass` (`ParamReturn`) and operates on the LLVM IR generated from the binary. This pass is essential for reconstructing accurate and readable function signatures, which are not explicitly present in compiled binaries.

This page documents the architecture, main code entities, and the analysis process, with references to the relevant code.

Sources: [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:1-145](), [src/bin2llvmir/optimizations/param_return/param_return.cpp:1-45]()

## System Overview

The Parameter and Return Analysis system operates on LLVM IR after initial binary-to-IR translation. At this stage, function signatures are not yet reconstructed; functions typically have no parameters, and argument passing is done via registers or stack locations. The system analyzes these patterns and rewrites the IR to use explicit function parameters and return values.

### System Architecture

**Diagram: "Parameter and Return Analysis - Code Entities and Relationships"**

```mermaid
flowchart TD
    subgraph "ParamReturn System"
        ParamReturn["ParamReturn (ModulePass) [src/bin2llvmir/optimizations/param_return/param_return.cpp]"]
        DataFlowEntry["DataFlowEntry"]
        CallEntry["CallEntry"]
        ReturnEntry["ReturnEntry"]
        Filter["Filter"]
        Collector["Collector"]
    end

    ParamReturn -- "creates" --> DataFlowEntry
    DataFlowEntry -- "contains" --> CallEntry
    DataFlowEntry -- "contains" --> ReturnEntry
    ParamReturn -- "uses" --> Filter
    ParamReturn -- "uses" --> Collector

    subgraph "Providers"
        ConfigProvider["ConfigProvider"]
        AbiProvider["AbiProvider"]
        DemanglerProvider["DemanglerProvider"]
        LtiProvider["LtiProvider"]
        FileImageProvider["FileImageProvider"]
        DebugFormatProvider["DebugFormatProvider"]
    end

    ParamReturn -- "consults" --> ConfigProvider
    ParamReturn -- "consults" --> AbiProvider
    ParamReturn -- "consults" --> DemanglerProvider
    ParamReturn -- "consults" --> LtiProvider
    ParamReturn -- "consults" --> FileImageProvider
    ParamReturn -- "consults" --> DebugFormatProvider
```

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:29-65](), [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:31-42]()

### Key Code Entities

| Entity         | Description                                                                                 | File/Location |
|----------------|--------------------------------------------------------------------------------------------|---------------|
| `ParamReturn`  | Main LLVM `ModulePass` that coordinates the analysis and IR transformation.                | [src/bin2llvmir/optimizations/param_return/param_return.cpp](), [include/retdec/bin2llvmir/optimizations/param_return/param_return.h]() |
| `DataFlowEntry`| Represents a function's signature and all associated call/return information.              | [src/bin2llvmir/optimizations/param_return/param_return.cpp](), [include/retdec/bin2llvmir/optimizations/param_return/data_entries.h]() |
| `CallEntry`    | Stores information about a specific call site, including argument candidates.              | [src/bin2llvmir/optimizations/param_return/param_return.cpp](), [include/retdec/bin2llvmir/optimizations/param_return/data_entries.h]() |
| `ReturnEntry`  | Contains information about return value candidates for a function.                         | [src/bin2llvmir/optimizations/param_return/param_return.cpp](), [include/retdec/bin2llvmir/optimizations/param_return/data_entries.h]() |
| `Filter`       | Applies calling convention rules to filter/validate argument and return candidates.         | [src/bin2llvmir/optimizations/param_return/filter/filter.h](), [src/bin2llvmir/optimizations/param_return/param_return.cpp]() |
| `Collector`    | Gathers argument and return value candidates from the IR.                                  | [src/bin2llvmir/optimizations/param_return/collector/collector.h](), [src/bin2llvmir/optimizations/param_return/param_return.cpp]() |

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:29-65](), [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:31-42]()

## Analysis Process

The Parameter and Return Analysis pass (`ParamReturn`) operates in several main phases, each corresponding to a set of methods in the code.

**Diagram: "ParamReturn::run() High-Level Sequence"**

```mermaid
sequenceDiagram
    participant "LLVM IR" as "LLVM IR"
    participant "ParamReturn" as "ParamReturn"
    participant "RDA" as "ReachingDefinitionsAnalysis"
    participant "Collector" as "Collector"
    participant "Filter" as "Filter"
    participant "ABI" as "AbiProvider"

    "ParamReturn"->>"RDA": runOnModule()
    "ParamReturn"->>"Collector": createCollector()
    "ParamReturn"->>"ParamReturn": collectAllCalls()
    "Collector"-->>"ParamReturn": collect argument/return candidates
    "ParamReturn"->>"ParamReturn": filterCalls()
    "Filter"-->>"ParamReturn": filter/validate candidates
    "ParamReturn"->>"ParamReturn": propagateWrapped()
    "ParamReturn"->>"ParamReturn": applyToIr()
    "ParamReturn"->>"LLVM IR": update function signatures and calls
```

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:88-109]()

### 1. Collection Phase

The system collects possible function parameters and return values by analyzing the IR:

- Iterates over all functions in the module.
- For each function, creates a `DataFlowEntry`.
- For each call instruction, identifies argument candidates (registers, stack locations) and records them.
- Records store instructions before calls (potential arguments) and load instructions after calls (potential return values).

**Diagram: "collectAllCalls() and Data Gathering"**

```mermaid
flowchart TD
    "collectAllCalls()" --> "for each Function in Module"
    "for each Function in Module" --> "createDataFlowEntry(Function)"
    "createDataFlowEntry" --> "Collector::collectDefArgs"
    "createDataFlowEntry" --> "Collector::collectDefRets"
    "createDataFlowEntry" --> "collectExtraData"
    "for each CallInst" --> "addDataFromCall(DataFlowEntry, CallInst)"
    "addDataFromCall" --> "Collector::collectCallArgs"
```

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:116-159](), [src/bin2llvmir/optimizations/param_return/param_return.cpp:539-554]()

### 2. Filtering Phase

After collecting candidates, the system filters them using calling convention rules:

- For each function, determines the calling convention (via ABI and demangler).
- Instantiates a `Filter` for the calling convention.
- Applies the filter to validate and refine argument and return value candidates.
- Estimates the most likely return value type.

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:684-724]()

### 3. Wrapper Propagation Phase

Wrapper functions (such as PLT stubs) are detected and handled:

- Identifies wrapper functions (functions that only call another function).
- Propagates parameter and return information from the wrapper to the wrapped function.
- Ensures that library functions are represented with correct signatures.

**Diagram: "propagateWrapped() Logic"**

```mermaid
flowchart TD
    "propagateWrapped()" --> "for each DataFlowEntry"
    "for each DataFlowEntry" --> "if isWrapper"
    "if isWrapper" --> "getWrappedCall(Function)"
    "getWrappedCall" --> "find wrapped function"
    "find wrapped function" --> "copy arg/ret info to wrapped function"
```

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:926-975](), [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:95-118]()

### 4. Application Phase

The system applies the discovered information to the IR:

- Modifies function signatures to include identified parameters and return types.
- Updates call sites to use the new parameters.
- Modifies return instructions to use the identified return values.
- Updates wrapper function calls to directly call the wrapped function with correct parameters.

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:977-1021](), [src/bin2llvmir/optimizations/param_return/param_return.cpp:1076-1143]()

## Information Sources and Precedence

The system uses several sources to determine function parameters and return values, in a prioritized order:

**Diagram: "Parameter/Return Type Information Precedence"**

```mermaid
flowchart TD
    "Start" --> "LTI available?"
    "LTI available?" -- "Yes" --> "Use LTI"
    "LTI available?" -- "No" --> "Demangling possible?"
    "Demangling possible?" -- "Yes" --> "Use Demangled Info"
    "Demangling possible?" -- "No" --> "Debug Info available?"
    "Debug Info available?" -- "Yes" --> "Use Debug Info"
    "Debug Info available?" -- "No" --> "User-defined Signature?"
    "User-defined Signature?" -- "Yes" --> "Use User Signature"
    "User-defined Signature?" -- "No" --> "Is main?"
    "Is main?" -- "Yes" --> "Use main signature"
    "Is main?" -- "No" --> "Is wrapper?"
    "Is wrapper?" -- "Yes" --> "Use wrapper info"
    "Is wrapper?" -- "No" --> "Heuristic Analysis"
```

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:186-426]()

### Information Sources Detail

| Source                | Description                                                                                 |
|-----------------------|---------------------------------------------------------------------------------------------|
| Link-Time Information (LTI) | Provides known signatures for standard library functions. Highest priority.           |
| Demangling            | Extracts parameter and return type info from mangled names (e.g., C++).                     |
| Debug Information     | Uses debug info (if present) for parameter names and types.                                 |
| User-Defined Signature| Custom function signatures from configuration.                                              |
| Special Cases         | Handles well-known functions (e.g., `main`), wrapper detection and propagation.             |
| Heuristic Analysis    | Analyzes register/stack usage when no other info is available.                              |

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:186-427](), [src/bin2llvmir/optimizations/param_return/param_return.cpp:725-806]()

## Calling Convention Handling

The system uses architecture-specific calling conventions to determine how parameters and return values are passed:

- Identifies the calling convention for each function (via ABI and demangler).
- Applies rules for parameter passing (registers, stack).
- Handles special cases such as variadic functions.

| Architecture      | First Parameters                | Additional Parameters | Return Value         |
|-------------------|--------------------------------|----------------------|----------------------|
| x86 (32-bit)      | Stack                          | Stack                | EAX, EDX:EAX         |
| x64 System V      | RDI, RSI, RDX, RCX, R8, R9     | Stack                | RAX, RDX:RAX         |
| x64 Microsoft     | RCX, RDX, R8, R9               | Stack                | RAX                  |
| ARM               | R0-R3                          | Stack                | R0, R0:R1            |
| MIPS              | $a0-$a3                        | Stack                | $v0, $v0:$v1         |

Sources: [src/bin2llvmir/providers/abi/abi.cpp:26-170](), [src/bin2llvmir/providers/calling_convention/x64/x64_conv.cpp:1-36]()

## IR Transformation

After analysis, the system rewrites the LLVM IR to use explicit parameters and return values.

**Diagram: "IR Before and After ParamReturn Pass"**

```mermaid
flowchart TD
    "define void @function()" --> "uses raw registers/stack for args"
    "ParamReturn Pass" --> "define void @function(i32, i32)"
    "define void @function(i32, i32)" --> "calls use explicit parameters"
```

Example transformation (see test cases for details):

- Before: Function has no parameters, uses stack/registers for argument passing.
- After: Function signature includes parameters, call sites load values and pass as arguments.

Sources: [tests/bin2llvmir/optimizations/param_return/param_return_tests.cpp:35-97]()

### Key Transformations

- **Function Declarations**: Updates function type to include parameters and return value; adds parameter names if available.
- **Call Sites**: Loads values from identified argument locations and passes them as explicit parameters.
- **Return Values**: Adds explicit return instructions with the identified return value; updates function return type.
- **Wrapper Functions**: Converts wrapper function calls to direct calls to the wrapped function, passing parameters correctly.

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:1076-1240]()

## Challenges and Special Cases

### Variadic Functions

- Detected via LTI, debug info, or demangling.
- Marked as variadic in `DataFlowEntry`.
- Special filtering rules are applied for variadic calls.

### Wrapper Functions

Wrapper functions (e.g., PLT stubs) are common in dynamically linked code.

**Diagram: "Wrapper Function Propagation"**

```mermaid
flowchart LR
    "User Code" --> "PLT Wrapper (e.g., printf@plt)"
    "PLT Wrapper (e.g., printf@plt)" --> "Library Function (e.g., printf)"
```

- Identifies wrapper functions via code pattern analysis.
- Copies parameter and return info to the wrapped function.
- Updates calls to the wrapper to call the wrapped function directly.

Sources: [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:95-118](), [src/bin2llvmir/optimizations/param_return/param_return.cpp:429-537]()

### Stack Variables vs. Parameters

- Distinguishes between stack allocations for locals and those used for parameter passing.
- Analyzes store patterns before calls and matches them to calling convention rules.

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:811-923]()

## Integration with LLVM

The Parameter and Return Analysis is implemented as an LLVM `ModulePass` (`ParamReturn`), registered with the pass manager. This allows it to be run as part of the RetDec decompilation pipeline after IR generation and before high-level code generation.

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:37-45]()

## Conclusion

The Parameter and Return Analysis system is a critical component of the RetDec decompiler, responsible for recovering function signatures from binary code. It employs a multi-faceted approach, combining information from debug data, name demangling, link-time information, and heuristic analysis to produce the most accurate function signatures possible.

By transforming raw register and stack accesses into proper function parameters and return values, it significantly improves the readability and correctness of the decompiled code, making it much closer to the original source code.

---

# Page: High-Level Code Generation

# High-Level Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/llvmir2hll/hll/hll_writer.h](include/retdec/llvmir2hll/hll/hll_writer.h)
- [include/retdec/llvmir2hll/hll/hll_writer_factory.h](include/retdec/llvmir2hll/hll/hll_writer_factory.h)
- [include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h](include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h)
- [include/retdec/llvmir2hll/hll/output_manager.h](include/retdec/llvmir2hll/hll/output_manager.h)
- [include/retdec/llvmir2hll/hll/output_managers/json_manager.h](include/retdec/llvmir2hll/hll/output_managers/json_manager.h)
- [include/retdec/llvmir2hll/hll/output_managers/plain_manager.h](include/retdec/llvmir2hll/hll/output_managers/plain_manager.h)
- [include/retdec/llvmir2hll/ir/global_var_def.h](include/retdec/llvmir2hll/ir/global_var_def.h)
- [src/bin2llvmir/optimizations/asm_inst_remover/asm_inst_remover.cpp](src/bin2llvmir/optimizations/asm_inst_remover/asm_inst_remover.cpp)
- [src/llvmir2hll/hll/hll_writer.cpp](src/llvmir2hll/hll/hll_writer.cpp)
- [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp](src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp)
- [src/llvmir2hll/hll/output_manager.cpp](src/llvmir2hll/hll/output_manager.cpp)
- [src/llvmir2hll/hll/output_managers/json_manager.cpp](src/llvmir2hll/hll/output_managers/json_manager.cpp)
- [src/llvmir2hll/hll/output_managers/plain_manager.cpp](src/llvmir2hll/hll/output_managers/plain_manager.cpp)
- [src/llvmir2hll/ir/global_var_def.cpp](src/llvmir2hll/ir/global_var_def.cpp)
- [tests/llvmir2hll/hll/hll_writers/hll_writer_tests.cpp](tests/llvmir2hll/hll/hll_writers/hll_writer_tests.cpp)

</details>



This page documents the high-level code generation subsystem in RetDec. This subsystem is responsible for converting optimized LLVM IR into human-readable high-level language (HLL) code, primarily C. It is the final stage in the decompilation pipeline, following IR generation and optimization.

## System Overview

The high-level code generation system receives optimized LLVM IR and emits code in a target high-level language. The architecture is modular and supports multiple output formats (plain text, JSON) and is designed for future extensibility to other languages.

### System Data Flow

```mermaid
flowchart TB
    "OptimizedLLVMIR"["OptimizedLLVM IR"] --> "retdec::llvmir2hll::HLLWriter"
    "retdec::llvmir2hll::HLLWriter" --> "retdec::llvmir2hll::OutputManager"
    "retdec::llvmir2hll::HLLWriter" --> "retdec::llvmir2hll::CHLLWriter"
    "retdec::llvmir2hll::HLLWriter" --> "OtherHLLWriters"["Other HLL Writers"]
    "retdec::llvmir2hll::OutputManager" --> "retdec::llvmir2hll::PlainOutputManager"
    "retdec::llvmir2hll::OutputManager" --> "retdec::llvmir2hll::JsonOutputManager"
    "retdec::llvmir2hll::BracketManager" --> "retdec::llvmir2hll::HLLWriter"
    "retdec::llvmir2hll::CompoundOpManager" --> "retdec::llvmir2hll::HLLWriter"
    "retdec::llvmir2hll::OutputManager" --> "GeneratedCode"["Generated HLL Code"]
```
Sources: [src/llvmir2hll/hll/hll_writer.cpp:142-299](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:549-563](), [include/retdec/llvmir2hll/hll/hll_writer.h:41-225](), [include/retdec/llvmir2hll/hll/output_manager.h:20-120]()


## Key Components

The high-level code generation system is composed of several main classes and interfaces. The following diagram maps system concepts to code entities:

#### Diagram: Main Classes in High-Level Code Generation

```mermaid
classDiagram
    class "retdec::llvmir2hll::HLLWriter" {
        - module: ShPtr<Module>
        - out: UPtr<OutputManager>
        - bracketsManager: ShPtr<BracketManager>
        - emitConstantsInStructuredWay: bool
        + emitTargetCode(ShPtr<Module>) bool
        + setOptionEmitDebugComments(bool)
        + setOptionKeepAllBrackets(bool)
        + setOptionUseCompoundOperators(bool)
        # emitFileHeader() bool
        # emitGlobalVariables() bool
        # emitFunctions() bool
        # emitClasses() bool
        # emitMetaInfo() bool
    }
    class "retdec::llvmir2hll::CHLLWriter" {
        - compoundOpManager: ShPtr<CompoundOpManager>
        - structNames: StructTypeNameMap
        # emitFileHeader() bool
        # emitGlobalVariables() bool
        # emitFunctionPrototypes() bool
        # visit(Variable)
        # visit(Function)
        # visit(ConstArray)
        # visit(ConstStruct)
    }
    class "retdec::llvmir2hll::OutputManager" {
        - _commentPrefix: std::string
        - _outLanguage: std::string
        + newLine()
        + space()
        + punctuation(char)
        + keyword(std::string)
        + operatorX(std::string)
        + comment(std::string)
        + commentLine(std::string)
    }
    class "retdec::llvmir2hll::PlainOutputManager" {
        - _out: llvm::raw_ostream&
        + newLine()
        + space()
        + punctuation(char)
        + keyword(std::string)
    }
    class "retdec::llvmir2hll::JsonOutputManager" {
        - _out: llvm::raw_ostream&
        - sb: rapidjson::StringBuffer
        - writer: Writer
        + newLine()
        + space()
        + punctuation(char)
        + keyword(std::string)
    }
    "retdec::llvmir2hll::HLLWriter" <|-- "retdec::llvmir2hll::CHLLWriter"
    "retdec::llvmir2hll::OutputManager" <|-- "retdec::llvmir2hll::PlainOutputManager"
    "retdec::llvmir2hll::OutputManager" <|-- "retdec::llvmir2hll::JsonOutputManager"
    "retdec::llvmir2hll::HLLWriter" o-- "retdec::llvmir2hll::OutputManager"
```
Sources: [include/retdec/llvmir2hll/hll/hll_writer.h:41-225](), [include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h:32-199](), [include/retdec/llvmir2hll/hll/output_manager.h:20-120]()


### HLLWriter Base Class

`retdec::llvmir2hll::HLLWriter` is the abstract base class for all high-level language writers. It provides:

- Output formatting (indentation, comments)
- Sectioned code emission (file header, classes, globals, functions, meta-info)
- Visitor pattern for traversing IR constructs
- Emission of debug and metadata information

The main entry point is `emitTargetCode(ShPtr<Module>)`, which emits code in the following order:

1. File header
2. Classes
3. Function prototypes
4. Global variables
5. Dynamically linked functions
6. Function definitions
7. Statically linked functions
8. Syscall functions
9. Instruction idiom functions
10. Meta-information

Sources: [src/llvmir2hll/hll/hll_writer.cpp:142-299](), [src/llvmir2hll/hll/hll_writer.cpp:358-366](), [include/retdec/llvmir2hll/hll/hll_writer.h:41-225]()


### Language-Specific Writers

Language-specific writers inherit from `HLLWriter` and implement the visitor interface for language-specific code emission.

- `retdec::llvmir2hll::CHLLWriter` specializes in C code generation:
  - Handles C syntax for expressions, statements, and types
  - Manages compound operators (e.g., `+=`)
  - Generates C function declarations and definitions
  - Handles type declarations, conversions, and operator precedence

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:240-248](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:549-563](), [include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h:32-199]()


### Output Managers

The `retdec::llvmir2hll::OutputManager` class hierarchy abstracts the output format:

- `PlainOutputManager`: Emits plain text code
- `JsonOutputManager`: Emits structured JSON for programmatic use
- `JsonOutputManagerPretty`: Emits human-readable JSON

This abstraction allows the same code generation logic to be reused for different output formats.

Sources: [include/retdec/llvmir2hll/hll/output_manager.h:20-120](), [src/llvmir2hll/hll/output_managers/plain_manager.cpp:13-145](), [src/llvmir2hll/hll/output_managers/json_manager.cpp:60-348]()


### Supporting Components

Supporting components used by HLL writers include:

- `BracketManager`: Decides when brackets are needed for correct operator precedence
- `CompoundOpManager`: Detects and emits compound operators (e.g., `+=`)

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:550-560]()


## Code Generation Process

The code generation process uses the visitor pattern. The HLL writer traverses the IR, emitting code for each construct.

#### Diagram: Code Generation Sequence

```mermaid
sequenceDiagram
    participant "Main" as "RetDec"
    participant "HLLWriter" as "retdec::llvmir2hll::HLLWriter"
    participant "Visitor" as "Visitor Methods"
    participant "OutputManager" as "retdec::llvmir2hll::OutputManager"

    "Main"->>"HLLWriter": emitTargetCode(module)
    "HLLWriter"->>"HLLWriter": emitFileHeader()
    "HLLWriter"->>"HLLWriter": emitClassesHeader(), emitClasses()
    "HLLWriter"->>"HLLWriter": emitFunctionPrototypesHeader(), emitFunctionPrototypes()
    "HLLWriter"->>"HLLWriter": emitGlobalVariablesHeader(), emitGlobalVariables()

    loop "For each global variable"
        "HLLWriter"->>"Visitor": visit(GlobalVarDef)
        "Visitor"->>"OutputManager": emit tokens (type, name, initializer)
    end

    "HLLWriter"->>"HLLWriter": emitFunctionsHeader(), emitFunctions()

    loop "For each function"
        "HLLWriter"->>"HLLWriter": emitFunction(func)
        "HLLWriter"->>"Visitor": func->accept(this)
        loop "For each statement"
            "Visitor"->>"Visitor": visit(Statement)
            "Visitor"->>"OutputManager": emit tokens (keywords, operators, variables)
            loop "For each expression"
                "Visitor"->>"Visitor": visit(Expression)
                "Visitor"->>"OutputManager": emit tokens (operators, variables, constants)
            end
        end
    end

    "HLLWriter"->>"HLLWriter": emitMetaInfoHeader(), emitMetaInfo()
    "HLLWriter"->>"OutputManager": finalize()
```
Sources: [src/llvmir2hll/hll/hll_writer.cpp:223-296](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:564-1038]()


### File Header Generation

The file header includes:

- Copyright
- `#include` directives (based on used types and functions)
- Type definitions (typedefs for integers, floats)
- Structure declarations

For C output, `CHLLWriter` inspects the module to determine required headers and types.

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:272-450]()


### Global Variables Emission

Global variables are sorted by interdependencies and emitted with correct types and initializers. The emission order ensures that global variables initialized with functions are emitted after function prototypes.

Sources: [src/llvmir2hll/hll/hll_writer.cpp:441-448](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:453-459](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:504-539]()


### Function Emission

Functions are sorted by source line (if available) or address range, then emitted with correct declarations, parameters, and bodies.

Sources: [src/llvmir2hll/hll/hll_writer.cpp:516-529](), [src/llvmir2hll/hll/hll_writer.cpp:542-566]()


### Statement and Expression Emission

The visitor pattern is used to emit code for:

- Variable declarations
- Assignments
- Control flow (if, switch, loops)
- Function calls
- Arithmetic and logical expressions
- Constants

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:838-1065](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:582-836]()


### Type Handling

The system emits correct syntax for:

- Basic types (int, float, bool)
- Pointers
- Arrays
- Structures
- Function pointers

Each type is handled with appropriate C syntax.

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:272-450](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:1066-1300]()


## Output Formatting

The `OutputManager` hierarchy provides token-based output methods:

- Whitespace, newlines
- Punctuation, operators
- Keywords, identifiers
- Constants (numbers, strings)
- Comments

This enables the same code generation logic to target different output formats.

#### Diagram: OutputManager Token Flow

```mermaid
flowchart LR
    "retdec::llvmir2hll::HLLWriter"["HLLWriter"] --> "TokenAPI"["Token API (newLine, space, keyword, etc.)"]
    "TokenAPI" --> "retdec::llvmir2hll::PlainOutputManager"
    "TokenAPI" --> "retdec::llvmir2hll::JsonOutputManager"
    "retdec::llvmir2hll::PlainOutputManager" --> "TextFile[.c]"
    "retdec::llvmir2hll::JsonOutputManager" --> "JSONFile[.json]"
```
Sources: [include/retdec/llvmir2hll/hll/output_manager.h:36-109](), [src/llvmir2hll/hll/output_managers/plain_manager.cpp:19-142](), [src/llvmir2hll/hll/output_managers/json_manager.cpp:86-345]()


## Customization Options

The system provides options for:

- Emitting debug comments
- Retaining all brackets (even redundant)
- Using compound operators
- Emitting function prototypes for non-library functions

These are set via the `HLLWriter` interface.

Sources: [src/llvmir2hll/hll/hll_writer.cpp:167-198](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:240-248]()


## Factory System

A factory pattern is used to instantiate the correct HLL writer for the requested language.

#### Diagram: HLLWriterFactory Relationships

```mermaid
classDiagram
    class "retdec::llvmir2hll::HLLWriterFactory" {
        + create(id, out): HLLWriter
        + getInstance(): HLLWriterFactory
        + registerCreator(id, creator)
    }
    class "retdec::llvmir2hll::HLLWriter" {
        + emitTargetCode(module): bool
        + getId(): string
    }
    class "retdec::llvmir2hll::CHLLWriter" {
        + create(out): HLLWriter
        + getId(): string
    }
    "retdec::llvmir2hll::HLLWriter" <|-- "retdec::llvmir2hll::CHLLWriter"
    "retdec::llvmir2hll::HLLWriterFactory" ..> "retdec::llvmir2hll::HLLWriter" : creates
    "retdec::llvmir2hll::HLLWriterFactory" ..> "retdec::llvmir2hll::CHLLWriter" : creates
```

Writers are registered using the `REGISTER_AT_FACTORY` macro, enabling easy extension for new languages.

Sources: [include/retdec/llvmir2hll/hll/hll_writer_factory.h:29-38](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:111]()


## Integration with the Decompilation Pipeline

High-level code generation is the final stage in the RetDec decompilation pipeline.

#### Diagram: Decompilation Pipeline with High-Level Code Generation

```mermaid
flowchart TB
    "BinaryFile"["Binary File"] --> "FileFormatParsing"["File Format Parsing"]
    "FileFormatParsing" --> "Unpacking"
    "Unpacking" --> "SignatureRecognition"
    "SignatureRecognition" --> "Disassembly"
    "Disassembly" --> "LLVMIRGeneration"["LLVM IR Generation"]
    "LLVMIRGeneration" --> "IROptimization"
    "IROptimization" --> "retdec::llvmir2hll::HLLWriter"["High-Level Code Generation"]
    "retdec::llvmir2hll::HLLWriter" --> "FinalCode"["Generated HLL Code"]
```

Before this stage, special mapping instructions are removed from the IR, as they are not needed for high-level code emission.

Sources: [src/bin2llvmir/optimizations/asm_inst_remover/asm_inst_remover.cpp:32-99]()


## Conclusion

The high-level code generation system in RetDec is a flexible and extensible framework for converting LLVM IR into readable high-level languages. Its modular design allows for:

1. Supporting multiple target languages
2. Different output formats (plain text, JSON)
3. Customization of code generation behavior
4. Future extensions with new language writers or formatting options

The current implementation primarily focuses on C output but is designed to accommodate additional languages in the future.

---

# Page: HLL Writers

# HLL Writers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/llvmir2hll/hll/hll_writer.h](include/retdec/llvmir2hll/hll/hll_writer.h)
- [include/retdec/llvmir2hll/hll/hll_writer_factory.h](include/retdec/llvmir2hll/hll/hll_writer_factory.h)
- [include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h](include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h)
- [include/retdec/llvmir2hll/hll/output_manager.h](include/retdec/llvmir2hll/hll/output_manager.h)
- [include/retdec/llvmir2hll/hll/output_managers/json_manager.h](include/retdec/llvmir2hll/hll/output_managers/json_manager.h)
- [include/retdec/llvmir2hll/hll/output_managers/plain_manager.h](include/retdec/llvmir2hll/hll/output_managers/plain_manager.h)
- [include/retdec/llvmir2hll/ir/global_var_def.h](include/retdec/llvmir2hll/ir/global_var_def.h)
- [src/bin2llvmir/optimizations/asm_inst_remover/asm_inst_remover.cpp](src/bin2llvmir/optimizations/asm_inst_remover/asm_inst_remover.cpp)
- [src/llvmir2hll/hll/hll_writer.cpp](src/llvmir2hll/hll/hll_writer.cpp)
- [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp](src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp)
- [src/llvmir2hll/hll/output_manager.cpp](src/llvmir2hll/hll/output_manager.cpp)
- [src/llvmir2hll/hll/output_managers/json_manager.cpp](src/llvmir2hll/hll/output_managers/json_manager.cpp)
- [src/llvmir2hll/hll/output_managers/plain_manager.cpp](src/llvmir2hll/hll/output_managers/plain_manager.cpp)
- [src/llvmir2hll/ir/global_var_def.cpp](src/llvmir2hll/ir/global_var_def.cpp)
- [tests/llvmir2hll/hll/hll_writers/hll_writer_tests.cpp](tests/llvmir2hll/hll/hll_writers/hll_writer_tests.cpp)

</details>



This page documents the High-Level Language (HLL) Writers subsystem in RetDec. HLL Writers are responsible for transforming optimized LLVM IR into readable high-level language code, such as C, and are the final stage in the decompilation pipeline.

## Overview

HLL Writers receive a decompiled program in LLVM IR form and emit equivalent code in a high-level language. The current implementation primarily supports C output, but the design is modular and allows for additional languages.

### System-to-Code Mapping Diagram

```mermaid
flowchart TD
    "LLVMIR2HLL::emitTargetCode()"["emitTargetCode() (HLLWriter)"] --> "HLLWriter"["HLLWriter (base class)"]
    "HLLWriter" --> "CHLLWriter"["CHLLWriter (C output)"]
    "HLLWriter" --> "OutputManager"["OutputManager (base class)"]
    "OutputManager" --> "PlainOutputManager"["PlainOutputManager"]
    "OutputManager" --> "JsonOutputManager"["JsonOutputManager"]
    "CHLLWriter" --> "C output"["C code"]
    "CHLLWriter" --> "JSON output"["JSON (tokenized)"]
```

This diagram shows the mapping from the high-level system (HLL Writers) to the main code entities that implement it.

Sources: [include/retdec/llvmir2hll/hll/hll_writer.h:32-41](), [include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h:26-32]()

## Architecture

The HLL Writers subsystem is organized as a set of abstract base classes and concrete implementations. The main components are:

- `HLLWriter`: Abstract base class for all HLL writers. Implements the Visitor pattern to traverse the IR and provides the main emission logic.
- `CHLLWriter`: Concrete implementation of `HLLWriter` for C output.
- `OutputManager`: Abstract base class for output formatting and token emission.
- `PlainOutputManager` and `JsonOutputManager`: Implementations of `OutputManager` for plain text and JSON output, respectively.

### Class Hierarchy and Relationships

```mermaid
classDiagram
    class "HLLWriter" {
        <<abstract>>
        +emitTargetCode(module)
        +setOptionEmitDebugComments()
        +setOptionKeepAllBrackets()
        +setOptionEmitTimeVaryingInfo()
        +setOptionUseCompoundOperators()
        #emitFileHeader()
        #emitGlobalVariables()
        #emitFunctions()
        #emitClassesHeader()
        #emitClasses()
        #...
    }
    class "CHLLWriter" {
        +getId()
        +create()
        -emitFunctionPrototypes()
        -emitVarWithType()
        -emitInitializedConstArray()
        -...
    }
    class "OutputManager" {
        <<abstract>>
        +newLine()
        +space()
        +punctuation()
        +operatorX()
        +keyword()
        +dataType()
        +comment()
        +...
    }
    class "PlainOutputManager" {
        +newLine()
        +space()
        +comment()
        +...
    }
    class "JsonOutputManager" {
        +newLine()
        +space()
        +comment()
        +...
    }
    "HLLWriter" --|> "Visitor"
    "CHLLWriter" --|> "HLLWriter"
    "HLLWriter" --> "OutputManager"
    "PlainOutputManager" --|> "OutputManager"
    "JsonOutputManager" --|> "OutputManager"
```

Sources: [include/retdec/llvmir2hll/hll/hll_writer.h](), [include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h](), [include/retdec/llvmir2hll/hll/output_manager.h](), [include/retdec/llvmir2hll/hll/output_managers/plain_manager.h](), [include/retdec/llvmir2hll/hll/output_managers/json_manager.h]()

### HLLWriter Base Class

The `HLLWriter` class provides the core logic for emitting high-level code from a module. It implements the Visitor pattern to traverse the IR and defines the emission order for code blocks.

Responsibilities:
- Traversing the IR structure (functions, variables, classes)
- Emitting code in a defined order (headers, prototypes, variables, functions, etc.)
- Handling indentation, formatting, and bracket management
- Providing options for debug comments, bracket style, and operator usage

Key methods in `HLLWriter`:

| Method | Description |
|--------|-------------|
| `emitTargetCode(module)` | Main entry point for code emission from a module |
| `emitFileHeader()` | Emits file-level comments and metadata |
| `emitGlobalVariables()` | Emits global variable definitions |
| `emitFunctions()` | Emits function definitions |
| `emitClassesHeader()` | Emits class section header |
| `emitMetaInfo()` | Emits decompilation metadata |

Sources: [src/llvmir2hll/hll/hll_writer.cpp:137-299](), [include/retdec/llvmir2hll/hll/hll_writer.h:41-225]()

### CHLLWriter: C Output Implementation

`CHLLWriter` is a concrete subclass of `HLLWriter` that emits C99-compatible code. It implements C-specific syntax and semantics, including:

- C variable and function declarations
- Type definitions, structures, and typedefs
- C operator precedence and bracket rules
- C-style casts and pointer syntax
- Array and structure initialization
- Emission of standard library includes as needed

`CHLLWriter` overrides visitor methods for IR elements to emit C code, and manages C-specific formatting and naming.

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:235-260](), [include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h]()

### Output Managers

Output Managers are responsible for the actual emission of tokens and formatting. This abstraction allows the same HLLWriter logic to be reused for different output formats.

#### Main Implementations

- **PlainOutputManager**: Emits plain text suitable for human reading.
- **JsonOutputManager**: Emits structured JSON with token information, suitable for programmatic analysis or tooling.

#### OutputManager Interface

All Output Managers implement the following token emission methods:

| Method | Purpose |
|--------|---------|
| `newLine()` | Emit a new line |
| `space()` | Emit whitespace |
| `punctuation(char)` | Emit punctuation (e.g., '(', ')', '{', '}') |
| `operatorX(string)` | Emit operators (e.g., '+', '-', '*', '=') |
| `keyword(string)` | Emit language keywords |
| `dataType(string)` | Emit type names |
| `comment(string)` | Emit comments |
| `globalVariableId(string)` | Emit global variable identifiers |
| `localVariableId(string)` | Emit local variable identifiers |
| `constantInt(string)` | Emit integer constants |
| `constantFloat(string)` | Emit floating-point constants |

Sources: [src/llvmir2hll/hll/output_managers/plain_manager.cpp](), [src/llvmir2hll/hll/output_managers/json_manager.cpp:58-345](), [include/retdec/llvmir2hll/hll/output_manager.h:20-120]()

## Emission Process

The emission process takes a `Module` (containing functions, global variables, and types) and converts it to high-level code in a structured, ordered way.

### Emission Order and Method Mapping

```mermaid
flowchart TD
    "emitTargetCode()"["emitTargetCode()"] --> "emitFileHeader()"["emitFileHeader()"]
    "emitFileHeader()" --> "emitClassesHeader()"["emitClassesHeader()"]
    "emitClassesHeader()" --> "emitClasses()"["emitClasses()"]
    "emitClasses()" --> "emitFunctionPrototypesHeader()"["emitFunctionPrototypesHeader()"]
    "emitFunctionPrototypesHeader()" --> "emitFunctionPrototypes()"["emitFunctionPrototypes()"]
    "emitFunctionPrototypes()" --> "emitGlobalVariablesHeader()"["emitGlobalVariablesHeader()"]
    "emitGlobalVariablesHeader()" --> "emitGlobalVariables()"["emitGlobalVariables()"]
    "emitGlobalVariables()" --> "emitDynamicallyLinkedFunctions()"["emitDynamicallyLinkedFunctions()"]
    "emitDynamicallyLinkedFunctions()" --> "emitFunctionsHeader()"["emitFunctionsHeader()"]
    "emitFunctionsHeader()" --> "emitFunctions()"["emitFunctions()"]
    "emitFunctions()" --> "emitStaticallyLinkedFunctionsHeader()"["emitStaticallyLinkedFunctionsHeader()"]
    "emitStaticallyLinkedFunctionsHeader()" --> "emitStaticallyLinkedFunctions()"["emitStaticallyLinkedFunctions()"]
    "emitStaticallyLinkedFunctions()" --> "emitSyscallFunctionsHeader()"["emitSyscallFunctionsHeader()"]
    "emitSyscallFunctionsHeader()" --> "emitSyscallFunctions()"["emitSyscallFunctions()"]
    "emitSyscallFunctions()" --> "emitInstructionIdiomFunctionsHeader()"["emitInstructionIdiomFunctionsHeader()"]
    "emitInstructionIdiomFunctionsHeader()" --> "emitInstructionIdiomFunctions()"["emitInstructionIdiomFunctions()"]
    "emitInstructionIdiomFunctions()" --> "emitMetaInfoHeader()"["emitMetaInfoHeader()"]
    "emitMetaInfoHeader()" --> "emitMetaInfo()"["emitMetaInfo()"]
```

Each block is separated by a blank line. The order is:

1. File Header
2. Classes
3. Function Prototypes
4. Global Variables
5. Dynamically Linked Functions
6. Functions
7. Statically Linked Functions
8. Syscall Functions
9. Instruction-Idiom Functions
10. Meta-Information

Sources: [src/llvmir2hll/hll/hll_writer.cpp:222-298]()

### Visitor Pattern Implementation

HLL Writers use the Visitor pattern to traverse the IR structure. The abstract `HLLWriter` class inherits from `Visitor`, and concrete implementations like `CHLLWriter` override the `visit()` methods for each IR element.

For example, to emit a variable definition, the writer's `visit()` method for `VarDefStmt` is called, which emits the variable, its initializer, and any associated comments.

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:904-928](), [include/retdec/llvmir2hll/hll/hll_writer.h:41-225]()

## Configuration Options

`HLLWriter` provides several configuration options to control output formatting and style:

| Option | Method | Description |
|--------|--------|-------------|
| Debug Comments | `setOptionEmitDebugComments(bool)` | Include comments with debug info (e.g., variable addresses) |
| Keep All Brackets | `setOptionKeepAllBrackets(bool)` | Keep all brackets, even if redundant |
| Time-Varying Info | `setOptionEmitTimeVaryingInfo(bool)` | Include time-varying information such as dates |
| Compound Operators | `setOptionUseCompoundOperators(bool)` | Use compound operators (e.g., `+=` instead of `+`) |

Sources: [src/llvmir2hll/hll/hll_writer.cpp:162-199](), [include/retdec/llvmir2hll/hll/hll_writer.h:52-55]()

## Factory Pattern for HLL Writer Creation

The HLL Writer system uses a factory pattern to allow runtime selection and instantiation of different writer types.

### Factory and Registration Diagram

```mermaid
classDiagram
    class "HLLWriterFactory" {
        <<singleton>>
        +instance()
        +createObject(id, out, outputFormat)
        -registerCreator(id, creator)
    }
    class "HLLWriter" {
        <<abstract>>
    }
    class "CHLLWriter" {
        +create(out, outputFormat)
    }
    "HLLWriterFactory" ..> "HLLWriter" : creates
    "HLLWriter" <|-- "CHLLWriter"
```

Writers are registered with the factory using macros such as:

```cpp
REGISTER_AT_FACTORY("c", C_HLL_WRITER_ID, HLLWriterFactory, CHLLWriter::create);
```

This allows new writers to be added and selected at runtime by ID.

Sources: [include/retdec/llvmir2hll/hll/hll_writer_factory.h:29-38](), [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp:111]()

## Output Formats

HLL Writers support multiple output formats via the OutputManager abstraction:

- **Plain Text**: Human-readable code output (default)
- **JSON**: Structured, tokenized output for programmatic consumption
  - `json`: Compact JSON
  - `json-human`: Pretty-printed JSON

The JSON output includes token type, value, and address information, which is useful for downstream tools and analysis.

Sources: [src/llvmir2hll/hll/hll_writer.cpp:143-158](), [src/llvmir2hll/hll/output_managers/json_manager.cpp](), [include/retdec/llvmir2hll/hll/output_managers/json_manager.h]()

## Extending with New Writers

To add a new HLL Writer for a different language:

1. Create a new class inheriting from `HLLWriter`
2. Implement required abstract methods (e.g., `getId()`, `getCommentPrefix()`)
3. Override visitor methods for IR elements to emit language-specific syntax
4. Register the new writer with the factory using `REGISTER_AT_FACTORY`

This modular design allows for straightforward extension to new languages.

Sources: [src/llvmir2hll/hll/hll_writers/c_hll_writer.cpp](), [include/retdec/llvmir2hll/hll/hll_writers/c_hll_writer.h]()

## Integration with RetDec Pipeline

HLL Writers are the final stage of the RetDec decompilation pipeline. They receive optimized LLVM IR and produce the final high-level code output.

### Pipeline Integration Diagram

```mermaid
flowchart LR
    "Optimized LLVM IR"["Optimized LLVM IR"] --> "llvmir2hll"["llvmir2hll (LLVM IR to HLL)"]
    "llvmir2hll" --> "HLLWriter"["HLLWriter"]
    "HLLWriter" --> "OutputManager"["OutputManager"]
    "OutputManager" --> "Final Output"["Generated Code (C/JSON)"]
```

Sources: [src/llvmir2hll/hll/hll_writer.cpp:222-298]()

## Summary

HLL Writers are responsible for the final transformation in the RetDec decompilation process, converting LLVM IR into readable high-level code. The system uses a modular architecture with:

- A base `HLLWriter` class defining the common interface
- Concrete implementations like `CHLLWriter` for specific languages
- Output managers abstracting the actual output formatting
- A factory pattern for instantiating writers

This design allows for different output languages and formats while maintaining a consistent code generation process.

---

# Page: Supporting Systems

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/cpdetect/cptypes.h](include/retdec/cpdetect/cptypes.h)
- [include/retdec/cpdetect/settings.h](include/retdec/cpdetect/settings.h)
- [include/retdec/stacofin/stacofin.h](include/retdec/stacofin/stacofin.h)
- [src/ar-extractortool/ar_extractor.cpp](src/ar-extractortool/ar_extractor.cpp)
- [src/bin2llvmir/optimizations/decoder/decoder_init.cpp](src/bin2llvmir/optimizations/decoder/decoder_init.cpp)
- [src/bin2pat/bin2pat.cpp](src/bin2pat/bin2pat.cpp)
- [src/cpdetect/cptypes.cpp](src/cpdetect/cptypes.cpp)
- [src/pat2yara/pat2yara.cpp](src/pat2yara/pat2yara.cpp)
- [src/stacofin/CMakeLists.txt](src/stacofin/CMakeLists.txt)
- [src/stacofin/stacofin.cpp](src/stacofin/stacofin.cpp)
- [src/stacofintool/stacofin.cpp](src/stacofintool/stacofin.cpp)
- [src/unpackertool/unpacker.cpp](src/unpackertool/unpacker.cpp)
- [support/yara_patterns/tools/pe/x64/installers.yara](support/yara_patterns/tools/pe/x64/installers.yara)
- [support/yara_patterns/tools/pe/x86/installers.yara](support/yara_patterns/tools/pe/x86/installers.yara)
- [support/yara_patterns/tools/pe/x86/packers.yara](support/yara_patterns/tools/pe/x86/packers.yara)
- [tests/demangler/borland_context_tests.cpp](tests/demangler/borland_context_tests.cpp)
- [tests/demangler/borland_tests.cpp](tests/demangler/borland_tests.cpp)

</details>



RetDec relies on several supporting systems that enhance its core decompilation functionality. These systems handle tasks such as compiler identification, symbol demangling, and static code analysis. This page documents these critical supporting components that work alongside the main decompilation pipeline.

## Tool Detection System

The Tool Detection System identifies compilers, packers, installers, and other tools used to create or modify the executable being analyzed. This information helps RetDec optimize its decompilation process by applying specific handling for known tool peculiarities.

```mermaid
flowchart TD
    subgraph "Tool Detection System"
        InputBinary["Input Binary File"]
        CPDETECT["Compiler/Packer Detector\n(cpdetect)"]
        
        subgraph "Detection Methods"
            YARA["YARA Rule Matching"]
            Signature["Binary Signature Matching"]
            Heuristic["Heuristic Detection"]
        end
        
        subgraph "Result Categories"
            Compiler["Compiler Detection"]
            Packer["Packer Detection"]
            Installer["Installer Detection"]
            Language["Language Detection"]
        end
        
        InputBinary --> CPDETECT
        CPDETECT --> YARA
        CPDETECT --> Signature
        CPDETECT --> Heuristic
        
        YARA --> Compiler
        YARA --> Packer
        YARA --> Installer
        
        Signature --> Compiler
        Signature --> Packer
        
        Heuristic --> Compiler
        Heuristic --> Language
    end
```

Sources: [src/cpdetect/cptypes.cpp:101-118](), [include/retdec/cpdetect/cptypes.h:96-104](), [src/unpackertool/unpacker.cpp:42-85]()

### YARA Pattern Database

The system uses YARA patterns organized in a hierarchical structure to identify different tools. These patterns match specific byte sequences or strings that are characteristic of particular compilers, packers, or installers.

```mermaid
flowchart LR
    subgraph "YARA Pattern Database"
        toolsDir["tools/"]
        
        subgraph "Architecture & Format"
            pe["pe/"]
            elf["elf/"]
            macho["macho/"]
        end
        
        subgraph "Architecture Variants"
            x86["x86/"]
            x64["x64/"]
            arm["arm/"]
            mips["mips/"]
        end
        
        subgraph "Tool Categories"
            compilers["compilers.yara"]
            packers["packers.yara"]
            installers["installers.yara"]
        end
        
        toolsDir --> pe & elf & macho
        pe --> x86 & x64
        x86 --> compilers & packers & installers
        x64 --> compilers & packers & installers
    end
```

Sources: [support/yara_patterns/tools/pe/x86/installers.yara](), [support/yara_patterns/tools/pe/x86/packers.yara](), [include/retdec/cpdetect/settings.h:24-32]()

### Detection Process

The detection process analyzes file characteristics to determine what tools were used in creating the binary. It employs different detection methods with varying levels of confidence.

```mermaid
flowchart TD
    subgraph "Detection Process"
        InputFile["Input File"]
        DetectParams["Detection Parameters\n(SearchType, internal/external)"]
        FileParser["File Format Parser"]
        CompilerDetector["CompilerDetector"]
        
        subgraph "Detection Methods"
            SignatureDB["Signature Database"]
            YaraRules["YARA Rules"]
            HeaderAnalysis["Header Analysis"]
            StringSearch["String Search"]
            ImportAnalysis["Import Analysis"]
        end
        
        subgraph "Result Processing"
            ToolInfo["Tool Information"]
            DetectedTools["Detected Tools"]
            DetectedLanguages["Detected Languages"]
            PackingInfo["Packing Information"]
        end
        
        InputFile --> DetectParams
        InputFile --> FileParser
        FileParser --> CompilerDetector
        DetectParams --> CompilerDetector
        
        CompilerDetector --> SignatureDB
        CompilerDetector --> YaraRules
        CompilerDetector --> HeaderAnalysis
        CompilerDetector --> StringSearch
        CompilerDetector --> ImportAnalysis
        
        SignatureDB & YaraRules & HeaderAnalysis & StringSearch & ImportAnalysis --> ToolInfo
        
        ToolInfo --> DetectedTools
        ToolInfo --> DetectedLanguages
        ToolInfo --> PackingInfo
    end
```

Sources: [src/unpackertool/unpacker.cpp:42-85](), [src/cpdetect/cptypes.cpp:32-266](), [include/retdec/cpdetect/cptypes.h:59-79]()

## Demangler System

The Demangler System reverts compiler-specific name mangling back to the original symbol names. This is especially important for C++ programs where function names include encoding for namespaces, parameters, and more.

```mermaid
flowchart LR
    subgraph "Demangler System"
        MangledName["Mangled Symbol Name"]
        
        subgraph "Demangler Types"
            BorlandDemangler["BorlandDemangler"]
            ItaniumDemangler["ItaniumDemangler (GCC/Clang)"]
            MicrosoftDemangler["MicrosoftDemangler"]
            LlvmDemangler["LlvmDemangler"]
        end
        
        subgraph "Parsing Components"
            NameParser["Name Parser"]
            TypeParser["Type Parser"]
            ParameterParser["Parameter Parser"]
            SpecializationParser["Template Specialization Parser"]
        end
        
        subgraph "Result"
            DemangledName["Demangled Symbol Name"]
        end
        
        MangledName --> BorlandDemangler & ItaniumDemangler & MicrosoftDemangler & LlvmDemangler
        
        BorlandDemangler --> NameParser
        BorlandDemangler --> TypeParser
        BorlandDemangler --> ParameterParser
        BorlandDemangler --> SpecializationParser
        
        NameParser & TypeParser & ParameterParser & SpecializationParser --> DemangledName
    end
```

Sources: [tests/demangler/borland_tests.cpp:30-321](), [tests/demangler/borland_context_tests.cpp:30-153]()

### Borland Demangler Implementation

RetDec includes a specialized demangler for Borland-style mangled names. The Borland compiler uses its own name mangling scheme that differs from those used by GCC/Clang (Itanium ABI) or Microsoft Visual C++.

```mermaid
flowchart TD
    subgraph "Borland Demangler"
        MangledInput["Mangled Input\n(e.g., @myFunc_int_$qi)"]
        
        subgraph "Context & Parsing Infrastructure"
            Context["Context"]
            BorlandASTParser["BorlandASTParser"]
        end
        
        subgraph "AST Nodes"
            BuiltInTypeNode["BuiltInTypeNode"]
            CharTypeNode["CharTypeNode"]
            FloatTypeNode["FloatTypeNode"]
            IntegralTypeNode["IntegralTypeNode"]
            PointerTypeNode["PointerTypeNode"]
            ReferenceTypeNode["ReferenceTypeNode"]
            NameNode["NameNode"]
            NestedNameNode["NestedNameNode"]
            FunctionTypeNode["FunctionTypeNode"]
        end
        
        subgraph "Qualifiers"
            ConstQualifier["Const Qualifier"]
            VolatileQualifier["Volatile Qualifier"]
        end
        
        MangledInput --> BorlandASTParser
        BorlandASTParser --> Context
        
        Context --> BuiltInTypeNode & CharTypeNode & FloatTypeNode & IntegralTypeNode & PointerTypeNode & ReferenceTypeNode & NameNode & NestedNameNode & FunctionTypeNode
        
        ConstQualifier --> PointerTypeNode
        VolatileQualifier --> PointerTypeNode
        
        BuiltInTypeNode & CharTypeNode & FloatTypeNode & IntegralTypeNode & PointerTypeNode & ReferenceTypeNode & NameNode & NestedNameNode & FunctionTypeNode --> DemangledOutput["Demangled Output\n(e.g., myFunc_int_(int))"]
    end
```

Sources: [tests/demangler/borland_tests.cpp:30-321](), [tests/demangler/borland_context_tests.cpp:30-153]()

## Static Code Finder (stacofin)

The Static Code Finder identifies statically linked code in binaries. It's particularly useful for recognizing standard library functions or third-party components embedded in the analyzed binary.

```mermaid
flowchart TD
    subgraph "Static Code Finder"
        InputImage["Input Binary Image"]
        Config["Configuration"]
        
        subgraph "Pattern Matching"
            YaraDetector["YARA Detector"]
            SignaturePaths["Signature Paths"]
            YaraRules["YARA Rules"]
        end
        
        subgraph "Detection Process"
            ScanImage["Scan Image"]
            ExtractDetections["Extract Detections"]
            SolveReferences["Solve References"]
            ConfirmFunctions["Confirm Functions"]
        end
        
        subgraph "Results"
            DetectedFunctions["Detected Functions"]
            CoveredCode["Covered Code"]
            ConfirmedDetections["Confirmed Detections"]
        end
        
        InputImage --> ScanImage
        Config --> SignaturePaths
        SignaturePaths --> YaraRules
        YaraRules --> YaraDetector
        YaraDetector --> ScanImage
        
        ScanImage --> ExtractDetections
        ExtractDetections --> SolveReferences
        SolveReferences --> ConfirmFunctions
        
        ConfirmFunctions --> DetectedFunctions
        ConfirmFunctions --> CoveredCode
        ConfirmFunctions --> ConfirmedDetections
    end
```

Sources: [include/retdec/stacofin/stacofin.h:112-145](), [src/stacofin/stacofin.cpp:669-677]()

### Signature Selection Process

The system intelligently selects relevant signatures based on the binary's characteristics, such as architecture, format, and detected toolchain.

```mermaid
flowchart LR
    subgraph "Signature Selection Process"
        InputConfig["Input Config"]
        InputImage["Input Image"]
        
        subgraph "Binary Characteristics"
            ArchType["Architecture Type\n(x86, ARM, MIPS, etc.)"]
            BitSize["Bit Size\n(32, 64)"]
            Format["Format\n(ELF, PE, MACHO)"]
            Compiler["Compiler\n(MSVC, GCC, etc.)"]
            CompilerVer["Compiler Version"]
        end
        
        subgraph "Signature Sets"
            UserSigs["User Signatures"]
            StandardSigs["Standard Signatures"]
            ArchSpecific["Architecture-Specific Signatures"]
            CompilerSpecific["Compiler-Specific Signatures"]
            FormatSpecific["Format-Specific Signatures"]
        end
        
        InputConfig --> ArchType & BitSize & Format & Compiler & CompilerVer
        InputImage --> ArchType & BitSize & Format
        
        ArchType & BitSize --> ArchSpecific
        Compiler & CompilerVer --> CompilerSpecific
        Format --> FormatSpecific
        
        UserSigs & StandardSigs & ArchSpecific & CompilerSpecific & FormatSpecific --> SelectedSignatures["Selected Signatures"]
    end
```

Sources: [src/stacofin/stacofin.cpp:102-436]()

### Detection and Reference Resolution

The Static Code Finder not only identifies functions but also resolves references between them, creating a map of function relationships.

```mermaid
flowchart TD
    subgraph "Detection and Reference Resolution"
        DetectedFunc["Detected Function"]
        
        subgraph "Function Properties"
            FuncAddress["Function Address"]
            FuncNames["Function Names"]
            FuncSize["Function Size"]
            References["References"]
        end
        
        subgraph "Reference Properties"
            RefOffset["Reference Offset"]
            RefName["Reference Name"]
            RefAddress["Reference Address"]
            RefTarget["Reference Target Address"]
            RefTargetFunc["Reference Target Function"]
        end
        
        subgraph "Reference Verification"
            CheckRef["Check Reference"]
            GetAddressFromRef["Get Address From Reference"]
            Disassembler["Disassembler"]
        end
        
        DetectedFunc --> FuncAddress & FuncNames & FuncSize & References
        References --> RefOffset & RefName & RefAddress & RefTarget & RefTargetFunc
        
        RefOffset & RefAddress --> CheckRef
        CheckRef --> GetAddressFromRef
        GetAddressFromRef --> Disassembler
        Disassembler --> RefVerified["Reference Verified"]
        
        RefVerified -- "True" --> RefOk["Reference OK"]
        RefVerified -- "False" --> RefNotOk["Reference Not OK"]
    end
```

Sources: [src/stacofin/stacofin.cpp:511-590](), [include/retdec/stacofin/stacofin.h:37-56]()

## Binary Pattern Generator (bin2pat)

The bin2pat tool is a utility for generating YARA patterns from binaries. These patterns can then be used by the static code finder to identify similar code in other binaries.

```mermaid
flowchart LR
    subgraph "Binary Pattern Generator"
        InputBinaries["Input Binary Files"]
        PatternExtractor["Pattern Extractor"]
        YaraFileBuilder["YARA File Builder"]
        OutputRules["Output YARA Rules"]
        
        subgraph "Generation Process"
            ExtractPatterns["Extract Patterns"]
            BuildRules["Build Rules"]
            ValidateRules["Validate Rules"]
        end
        
        InputBinaries --> PatternExtractor
        PatternExtractor --> ExtractPatterns
        ExtractPatterns --> BuildRules
        BuildRules --> YaraFileBuilder
        YaraFileBuilder --> ValidateRules
        ValidateRules --> OutputRules
    end
```

Sources: [src/bin2pat/bin2pat.cpp:64-166]()

## Archive Extractor

The Archive Extractor is a utility for handling archive files (.a, .lib) that may contain multiple object files. It can list, extract, and check archive contents.

```mermaid
flowchart TD
    subgraph "Archive Extractor"
        InputArchive["Input Archive File"]
        
        subgraph "Operations"
            ListObjects["List Objects"]
            ExtractAll["Extract All Objects"]
            ExtractByName["Extract Object by Name"]
            ExtractByIndex["Extract Object by Index"]
            CheckArchiveType["Check Archive Type"]
        end
        
        subgraph "Archive Types"
            NormalArchive["Normal Archive"]
            ThinArchive["Thin Archive"]
        end
        
        InputArchive --> ArchiveWrapper["Archive Wrapper"]
        ArchiveWrapper --> ListObjects & ExtractAll & ExtractByName & ExtractByIndex & CheckArchiveType
        
        CheckArchiveType --> NormalArchive & ThinArchive
        
        ListObjects & ExtractAll & ExtractByName & ExtractByIndex --> OutputResult["Output Result"]
    end
```

Sources: [src/ar-extractortool/ar_extractor.cpp:27-36]()

## Integration with Main Decompilation Pipeline

The supporting systems integrate with the main decompilation pipeline to enhance the quality and accuracy of the decompilation process.

```mermaid
flowchart TD
    subgraph "Integration with Decompilation Pipeline"
        InputBinary["Input Binary File"]
        
        subgraph "File Analysis"
            FileFormat["File Format Analysis"]
            ToolDetection["Tool Detection\n(cpdetect)"]
            Unpacking["Unpacking\n(if packed)"]
        end
        
        subgraph "Static Analysis"
            StaticCodeFinder["Static Code Finder\n(stacofin)"]
            SignatureMatching["Signature Matching"]
            FunctionDetection["Function Detection"]
        end
        
        subgraph "Decompilation"
            Disassembly["Disassembly"]
            LLVMIR["LLVM IR Generation"]
            IROptimization["IR Optimization"]
            Demangling["Demangling\n(symbol names)"]
            HLLGeneration["High-Level Code Generation"]
        end
        
        InputBinary --> FileFormat
        FileFormat --> ToolDetection
        ToolDetection --> Unpacking
        Unpacking --> StaticCodeFinder
        
        StaticCodeFinder --> SignatureMatching
        SignatureMatching --> FunctionDetection
        FunctionDetection --> Disassembly
        
        Disassembly --> LLVMIR
        LLVMIR --> IROptimization
        IROptimization --> Demangling
        Demangling --> HLLGeneration
        
        HLLGeneration --> OutputCode["Output Code"]
    end
```

Sources: [src/bin2llvmir/optimizations/decoder/decoder_init.cpp:25-87](), [src/stacofin/stacofin.cpp:441-458]()

## Conclusion

The supporting systems in RetDec provide crucial functionality for analyzing, understanding, and accurately decompiling binary files. They work together to:

1. Identify tools used to create the binary
2. Detect statically linked code
3. Demangle compiler-specific symbol names
4. Generate patterns for code recognition
5. Process archive files

These components enhance RetDec's ability to produce high-quality decompilation results by providing context about the binary's creation and structure.

---

# Page: Demangler

# Demangler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/demangler/borland_demangler.h](include/retdec/demangler/borland_demangler.h)
- [include/retdec/demangler/demangler_base.h](include/retdec/demangler/demangler_base.h)
- [include/retdec/demangler/itanium_demangler.h](include/retdec/demangler/itanium_demangler.h)
- [include/retdec/demangler/microsoft_demangler.h](include/retdec/demangler/microsoft_demangler.h)
- [src/demangler/borland_ast_parser.cpp](src/demangler/borland_ast_parser.cpp)
- [src/demangler/borland_demangler.cpp](src/demangler/borland_demangler.cpp)
- [src/demangler/itanium_demangler_adapter.cpp](src/demangler/itanium_demangler_adapter.cpp)
- [src/demangler/microsoft_demangler_adapter.cpp](src/demangler/microsoft_demangler_adapter.cpp)
- [tests/demangler/borland_context_tests.cpp](tests/demangler/borland_context_tests.cpp)
- [tests/demangler/borland_tests.cpp](tests/demangler/borland_tests.cpp)

</details>



The Demangler subsystem in RetDec is responsible for decoding mangled symbol names produced by C++ compilers. Name mangling encodes information such as function parameters, namespaces, and class membership into symbol names, which is necessary for features like function overloading and templates. The demangler restores these names to a human-readable form, which is essential for binary analysis and decompilation.

## Supported Mangling Schemes

RetDec's demangler supports the following major C++ name mangling schemes:

- Borland C++ (Embarcadero/Delphi)
- Microsoft Visual C++ (MSVC)
- Itanium C++ ABI (used by GCC, Clang, and others)

### Example: Mangled vs. Demangled

| Compiler    | Mangled Name             | Demangled Result                     |
|-------------|--------------------------|--------------------------------------|
| Borland     | `@myFunc_int_$qi`        | `myFunc_int_(int)`                   |
| Microsoft   | `?add@@YAHHH@Z`          | `int __cdecl add(int, int)`          |
| Itanium     | `_Z3addii`               | `add(int, int)`                      |

Sources: [include/retdec/demangler/demangler_base.h:30-62](), [include/retdec/demangler/borland_demangler.h:19-35](), [include/retdec/demangler/microsoft_demangler.h:18-31](), [include/retdec/demangler/itanium_demangler.h:18-31]()

## Demangler System Architecture

The Demangler subsystem is structured around a common abstract interface, with concrete implementations for each supported mangling scheme. This design allows RetDec to select the appropriate demangler at runtime based on the detected compiler.

#### Diagram: Demangler Class Hierarchy

```mermaid
classDiagram
    class "Demangler" {
        <<abstract>>
        +enum Status
        +Demangler(string compiler)
        +virtual string demangleToString(string)
        +virtual Function demangleFunctionToCtypes(...)
        +Status status()
        #string _compiler
        #Status _status
    }
    class "BorlandDemangler" {
        +BorlandDemangler()
        +string demangleToString(string)
        +Function demangleFunctionToCtypes(...)
        -borland::Context _demangleContext
    }
    class "MicrosoftDemangler" {
        +MicrosoftDemangler()
        +string demangleToString(string)
        +Function demangleFunctionToCtypes(...)
    }
    class "ItaniumDemangler" {
        +ItaniumDemangler()
        +string demangleToString(string)
        +Function demangleFunctionToCtypes(...)
    }
    "Demangler" <|-- "BorlandDemangler"
    "Demangler" <|-- "MicrosoftDemangler"
    "Demangler" <|-- "ItaniumDemangler"
```

Sources: [include/retdec/demangler/demangler_base.h:30-62](), [include/retdec/demangler/borland_demangler.h:19-35](), [include/retdec/demangler/microsoft_demangler.h:18-31](), [include/retdec/demangler/itanium_demangler.h:18-31]()

## Demangler Interface

The abstract `Demangler` class defines the interface for all demangler implementations. It provides:

- `demangleToString(const std::string&)`: Returns a human-readable string for a mangled name.
- `demangleFunctionToCtypes(...)`: Converts a mangled function name into a `ctypes::Function` object for type analysis.
- `status()`: Returns the status of the last demangling operation.

#### Diagram: Demangler Interface and Status

```mermaid
classDiagram
    class "Demangler" {
        <<abstract>>
        +enum Status
        +Demangler(string compiler)
        +virtual ~Demangler()
        +virtual string demangleToString(string mangled)
        +virtual Function demangleFunctionToCtypes(...)
        +Status status()
        #string _compiler
        #Status _status
    }
    class "Status" {
        <<enumeration>>
        success
        init
        init_fail
        memory_alloc_failure
        invalid_mangled_name
        unknown
    }
```

Sources: [include/retdec/demangler/demangler_base.h:30-62]()

## Demangling Workflow

The demangling process in RetDec follows these steps:

1. The system selects the appropriate demangler implementation based on the detected compiler or mangling scheme.
2. The mangled name is passed to either `demangleToString()` for a simple string result, or `demangleFunctionToCtypes()` for a detailed type representation.
3. For Borland, an AST is constructed and then converted to a string or C types. For Microsoft and Itanium, LLVM's demanglers are used, with optional conversion to C types.

#### Diagram: Demangling Process

```mermaid
flowchart TD
    "MangledName"["Mangled Name"] --> "DemanglerSelector"["Select Demangler (BorlandDemangler, MicrosoftDemangler, ItaniumDemangler)"]
    "DemanglerSelector" --> "demangleToString"["demangleToString()"]
    "DemanglerSelector" --> "demangleFunctionToCtypes"["demangleFunctionToCtypes()"]

    "demangleToString" --> "DemangledString"["Demangled String"]

    "demangleFunctionToCtypes" --> "ASTPhase"["AST Parsing (BorlandASTParser, LLVM AST)"]
    "ASTPhase" --> "CtypesPhase"["C Types Conversion (BorlandToCtypesParser, MsToCtypesParser, ItaniumAstCtypesParser)"]
    "CtypesPhase" --> "ctypesFunction"["ctypes::Function"]
```

Sources: [src/demangler/borland_demangler.cpp:58-64](), [src/demangler/borland_demangler.cpp:66-90](), [src/demangler/microsoft_demangler_adapter.cpp:27-53](), [src/demangler/itanium_demangler_adapter.cpp:28-54]()

## Borland Demangler

The Borland demangler is a custom implementation that parses Borland/Embarcadero C++ mangled names into an Abstract Syntax Tree (AST). This AST is then used to generate either a demangled string or a detailed C types representation.

#### Diagram: Borland Demangling Flow

```mermaid
flowchart LR
    "Input"["Mangled Name"] --> "BorlandASTParser"["borland::BorlandASTParser"]
    "BorlandASTParser" --> "AST"["AST (borland::Node)"]
    "AST" --> "NodeStr"["Node::str()"]
    "AST" --> "BorlandToCtypesParser"["BorlandToCtypesParser"]
    "BorlandToCtypesParser" --> "ctypesFunction"["ctypes::Function"]

    "Context"["borland::Context"] <--> "BorlandASTParser"
```

The `borland::Context` object is used to cache parsed nodes and types for efficiency.

The Borland AST represents:

- Function and namespace names
- Parameter and return types
- Template arguments
- Qualifiers (const, volatile)
- Special members (constructors, operators)

Sources: [src/demangler/borland_demangler.cpp:51-64](), [src/demangler/borland_ast_parser.cpp:38-195]()

### Borland AST Structure

The Borland demangler parses mangled names into a tree of node types, each representing a syntactic element of the original C++ declaration.

#### Diagram: Borland AST Node Hierarchy

```mermaid
flowchart TD
    "FunctionNode"["FunctionNode"] --> "NameNode"["NameNode/NestedNameNode"]
    "FunctionNode" --> "FunctionTypeNode"["FunctionTypeNode"]

    "FunctionTypeNode" --> "NodeArray"["NodeArray (parameters)"]
    "FunctionTypeNode" --> "TypeNode"["TypeNode (return type)"]

    "NodeArray" --> "TypeNode1"["TypeNode"]
    "NodeArray" --> "TypeNode2"["TypeNode"]

    subgraph "TypeNode Variants"
        "BuiltInTypeNode"["BuiltInTypeNode"]
        "PointerTypeNode"["PointerTypeNode"]
        "ReferenceTypeNode"["ReferenceTypeNode"]
        "ArrayNode"["ArrayNode"]
        "NamedTypeNode"["NamedTypeNode"]
        "TemplateNode"["TemplateNode"]
    end
```

The parser supports Borland-specific features such as:

- Operator overloading
- Templates and template parameters
- Various calling conventions (cdecl, stdcall, fastcall, pascal)
- Backreferences and complex type qualifiers

Sources: [src/demangler/borland_ast_parser.cpp:179-195](), [src/demangler/borland_ast_parser.cpp:202-546]()

## Microsoft Demangler

The Microsoft demangler is implemented as an adapter over LLVM's Microsoft demangler. It provides both string demangling and conversion to C types.

#### Diagram: Microsoft Demangler Integration

```mermaid
flowchart LR
    "Input"["Mangled Name"] --> "llvm::microsoftDemangle"["llvm::microsoftDemangle()"]
    "llvm::microsoftDemangle" --> "DemangledString"["Demangled String"]
    "llvm::microsoftDemangle" --> "MSAST"["MS Symbol AST"]
    "MSAST" --> "MsToCtypesParser"["MsToCtypesParser"]
    "MsToCtypesParser" --> "ctypesFunction"["ctypes::Function"]
```

- `MicrosoftDemangler::demangleToString()` calls `llvm::microsoftDemangle`.
- `MicrosoftDemangler::demangleFunctionToCtypes()` parses the AST and converts it to a `ctypes::Function`.

Sources: [src/demangler/microsoft_demangler_adapter.cpp:19-53]()

## Itanium Demangler

The Itanium demangler is also an adapter over LLVM's Itanium demangler, supporting GCC and Clang mangled names.

#### Diagram: Itanium Demangler Integration

```mermaid
flowchart LR
    "Input"["Mangled Name"] --> "llvm::itaniumDemangle"["llvm::itaniumDemangle()"]
    "llvm::itaniumDemangle" --> "DemangledString"["Demangled String"]
    "llvm::itaniumDemangle" --> "ItaniumAST"["Itanium AST"]
    "ItaniumAST" --> "ItaniumAstCtypesParser"["ItaniumAstCtypesParser"]
    "ItaniumAstCtypesParser" --> "ctypesFunction"["ctypes::Function"]
```

- `ItaniumDemangler::demangleToString()` uses `llvm::itaniumDemangle`.
- `ItaniumDemangler::demangleFunctionToCtypes()` parses the AST and converts it to a `ctypes::Function`.

Sources: [src/demangler/itanium_demangler_adapter.cpp:21-54]()

## C Types Conversion

All demangler implementations support conversion of mangled function names into RetDec's C types representation (`ctypes::Function`). This enables:

- Extraction of function return types and parameter types
- Analysis of type qualifiers (const, volatile)
- Handling of template parameters and calling conventions

This information is used for:

- Accurate function signature recovery
- Type propagation in the decompilation pipeline
- Generation of high-quality decompiled code

Sources: [src/demangler/borland_demangler.cpp:66-90](), [src/demangler/microsoft_demangler_adapter.cpp:55-86](), [src/demangler/itanium_demangler_adapter.cpp:56-87]()

## Integration with RetDec Pipeline

The Demangler subsystem is used throughout the RetDec decompilation pipeline:

- During file format parsing, to decode symbol tables
- In disassembly, to recover function names and signatures
- In LLVM IR generation, to assign readable names and types
- In high-level code generation, to produce accurate function declarations

#### Diagram: Demangler in RetDec Pipeline

```mermaid
flowchart TD
    "FileFormatParsing"["File Format Parsing"] -->|"Symbol Tables"| "Demangler"["Demangler"]
    "Disassembly"["Disassembly"] -->|"Function Names"| "Demangler"
    "Demangler" -->|"Readable Names"| "LLVMIRGeneration"["LLVM IR Generation"]
    "Demangler" -->|"Function Types"| "HLLGeneration"["High-Level Code Generation"]
```

Sources: [src/demangler/borland_demangler.cpp:58-64](), [src/demangler/borland_demangler.cpp:66-90]()

## Usage Example

A typical usage pattern for the demangler system:

1. Instantiate the appropriate demangler (e.g., `BorlandDemangler`).
2. Call `demangleToString()` for a readable name, or `demangleFunctionToCtypes()` for detailed type information.
3. Check the status to ensure the operation succeeded.

For more details, see the API documentation in [include/retdec/demangler/demangler_base.h:30-62]().

## Summary

The Demangler subsystem provides critical functionality for RetDec by making mangled compiler symbols understandable for humans and for further analysis. By supporting multiple compiler schemes and providing both simple string demangling and detailed type analysis, it enhances the overall decompilation quality and helps analysts understand the original code structure.

---

# Page: Tool Detection with YARA

# Tool Detection with YARA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/cpdetect/cptypes.h](include/retdec/cpdetect/cptypes.h)
- [include/retdec/cpdetect/settings.h](include/retdec/cpdetect/settings.h)
- [src/cpdetect/cptypes.cpp](src/cpdetect/cptypes.cpp)
- [support/yara_patterns/tools/pe/x64/compilers.yara](support/yara_patterns/tools/pe/x64/compilers.yara)
- [support/yara_patterns/tools/pe/x64/installers.yara](support/yara_patterns/tools/pe/x64/installers.yara)
- [support/yara_patterns/tools/pe/x86/compilers.yara](support/yara_patterns/tools/pe/x86/compilers.yara)
- [support/yara_patterns/tools/pe/x86/installers.yara](support/yara_patterns/tools/pe/x86/installers.yara)
- [support/yara_patterns/tools/pe/x86/packers.yara](support/yara_patterns/tools/pe/x86/packers.yara)

</details>



This page documents how RetDec detects compilers, packers, installers, and related tools in binary files using YARA pattern matching. Tool detection is a supporting system that enables RetDec to adapt its decompilation pipeline based on the characteristics of the input binary. For static code analysis with YARA, see page 6.3.

## System Overview

RetDec's tool detection system uses YARA to match binary patterns and metadata against a curated set of rules for compilers, packers, installers, and other tool types. The detection results are used to inform downstream analysis and decompilation.

### Diagram: High-Level Tool Detection Flow

```mermaid
flowchart TD
    "InputBinaryFile"["Input Binary File"] --> "cpdetect::ToolInformation"["cpdetect::ToolInformation"]
    "cpdetect::ToolInformation" --> "YARAEngine"["YARA Engine (libyara)"]
    "YARAEngine" --> "YARA_Rules"["YARA Rules (*.yara)"]
    "YARAEngine" --> "cpdetect::DetectResult"["cpdetect::DetectResult"]
    "cpdetect::DetectResult" --> "DecompilationPipeline"["Decompilation Pipeline"]
```

Sources: [include/retdec/cpdetect/cptypes.h](), [src/cpdetect/cptypes.cpp](), [support/yara_patterns/tools/pe/x86/compilers.yara](), [support/yara_patterns/tools/pe/x86/packers.yara](), [support/yara_patterns/tools/pe/x86/installers.yara]()


## YARA Integration and Rule Organization

YARA is integrated into RetDec as a static library dependency, configured at build time. The build system ensures that YARA is compiled with support for relevant executable formats (PE, ELF, Mach-O, .NET) and disables unnecessary features to minimize dependencies.

### Diagram: YARA Build and Integration

```mermaid
flowchart TD
    "CMakeLists.txt"["CMakeLists.txt"] --> "deps/yara/CMakeLists.txt"["deps/yara/CMakeLists.txt"]
    "deps/yara/CMakeLists.txt" --> "libyara.a"["libyara.a (static)"]
    "libyara.a" --> "cpdetect"["cpdetect"]
    "cpdetect" --> "YARA Rule Loader"
    "YARA Rule Loader" --> "support/yara_patterns/tools/"["YARA Rule Files"]
```

Sources: [deps/yara/CMakeLists.txt](), [cmake/options.cmake](), [include/retdec/cpdetect/settings.h]()

YARA rules are organized by:
- File format (PE, ELF, Mach-O)
- Architecture (x86, x64)
- Tool type (compilers, packers, installers, others)

Example rule file locations:
- `support/yara_patterns/tools/pe/x86/compilers.yara`
- `support/yara_patterns/tools/pe/x86/packers.yara`
- `support/yara_patterns/tools/pe/x86/installers.yara`
- `support/yara_patterns/tools/pe/x64/compilers.yara`
- `support/yara_patterns/tools/pe/x64/installers.yara`

Sources: [support/yara_patterns/tools/pe/x86/compilers.yara](), [support/yara_patterns/tools/pe/x86/packers.yara](), [support/yara_patterns/tools/pe/x86/installers.yara](), [support/yara_patterns/tools/pe/x64/compilers.yara](), [support/yara_patterns/tools/pe/x64/installers.yara](), [include/retdec/cpdetect/settings.h]()


## YARA Rule Format and Metadata

Each YARA rule in RetDec is structured to encode tool type, name, version, and detection strength in the `meta` section. This metadata is parsed by the detection engine to classify the result.

### Example YARA Rule Structure

```
rule rule_name
{
    meta:
        tool = "C"      // C=Compiler, P=Packer, I=Installer, L=Linker, O=Other
        name = "Tool Name"
        version = "Tool Version"
        strength = "detection_strength"  // low, medium, high, sure
        [additional metadata]
    strings:
        $s1 = { hex pattern }
        $s2 = "text pattern"
    condition:
        [condition expression]
}
```

**Meta fields:**
- `tool`: Tool type code (`C`, `P`, `I`, `L`, `O`)
- `name`: Tool name
- `version`: Tool version (optional)
- `strength`: Detection reliability (`low`, `medium`, `high`, `sure`)
- Additional fields: e.g., `pattern`, `extra`, `source`

Sources: [support/yara_patterns/tools/pe/x86/installers.yara](), [support/yara_patterns/tools/pe/x86/packers.yara](), [support/yara_patterns/tools/pe/x86/compilers.yara]()


## Detection Process and Code Entities

The detection process is implemented in the `cpdetect` module. The main data structures are `ToolInformation`, `DetectResult`, and `DetectLanguage`. The process involves loading YARA rules, applying them to the binary, and storing the results.

### Diagram: Code Entities and Detection Flow

```mermaid
flowchart TD
    "cpdetect::ToolInformation"["ToolInformation (src/cpdetect/cptypes.cpp)"] --> "YARA Rule Loader"
    "YARA Rule Loader" --> "libyara"
    "libyara" --> "YARA Rule Files"
    "libyara" --> "cpdetect::DetectResult"["DetectResult"]
    "cpdetect::DetectResult" --> "ToolInformation"
    "ToolInformation" --> "DecompilationPipeline"
```

Sources: [src/cpdetect/cptypes.cpp](), [include/retdec/cpdetect/cptypes.h]()

Detection methods supported:
- YARA rule matching (`DetectionMethod::YARA_RULE`)
- Signature matching (`DetectionMethod::SIGNATURE`)
- Heuristic analysis (various `DetectionMethod` enum values)


## Detection Result Types and Classification

Detection results are classified using enums in `cpdetect`:

| Enum Name                | Purpose                        | Key Values (examples)         |
|--------------------------|-------------------------------|-------------------------------|
| `ToolType`               | Type of detected tool          | `COMPILER`, `PACKER`, `INSTALLER`, `LINKER`, `OTHER`, `UNKNOWN` |
| `DetectionMethod`        | Source of detection            | `YARA_RULE`, `SIGNATURE`, `HEURISTIC`, ... |
| `DetectionStrength`      | Reliability of detection       | `LOW`, `MEDIUM`, `HIGH`, `SURE` |
| `Packed`                 | Packing detection result       | `NOT_PACKED`, `PROBABLY_NO`, `PROBABLY_YES`, `PACKED` |

See [include/retdec/cpdetect/cptypes.h:95-114](), [src/cpdetect/cptypes.cpp:272-389]()


## Detection Results Data Structures

Detection results are stored in the following structures:

- `DetectResult`: Represents a single tool detection result (type, name, version, detection method, strength, etc.)
- `DetectLanguage`: Represents detected programming language(s)
- `ToolInformation`: Aggregates all detection results, languages, and related metadata for a binary

### Diagram: Data Structure Relationships

```mermaid
classDiagram
    class "cpdetect::DetectResult" {
        +ToolType type
        +std::string name
        +std::string versionInfo
        +std::string additionalInfo
        +unsigned long long impCount
        +unsigned long long agreeCount
        +DetectionMethod source
        +DetectionStrength strength
        +bool isReliable()
        +bool isCompiler()
        +bool isLinker()
        +bool isInstaller()
        +bool isPacker()
    }
    class "cpdetect::DetectLanguage" {
        +bool bytecode
        +std::string name
        +std::string additionalInfo
    }
    class "cpdetect::ToolInformation" {
        +std::vector<std::string> errorMessages
        +std::vector<DetectResult> detectedTools
        +std::vector<DetectLanguage> detectedLanguages
        +void addTool(...)
        +void addLanguage(...)
        +bool isReliableResult(...)
        +bool hasReliableResult()
        +Packed isPacked()
    }
    "cpdetect::ToolInformation" o-- "cpdetect::DetectResult"
    "cpdetect::ToolInformation" o-- "cpdetect::DetectLanguage"
```

Sources: [include/retdec/cpdetect/cptypes.h:138-250](), [src/cpdetect/cptypes.cpp:32-266]()


## Example YARA Rules

RetDec includes a large set of YARA rules for tool detection. Example rules:

#### Advanced Installer (Installer)

```yara
rule advanced_installer
{
    meta:
        tool = "I"
        name = "Advanced Installer"
        strength = "high"
    strings:
        $s00 = "ADVINSTSFX"
        $s01 = "Software\\Caphyon\\Advanced Installer\\"
        $s02 = "Detected working Internet connection." wide
        $s03 = "<< Advanced Installer (x86) Log >>" wide
        $s04 = "=====================End of Log=====================" wide
        $s05 = "REINSTALL=ALL REINSTALLMODE=vomus" wide
    condition:
        pe.number_of_sections == 5 and
        all of them
}
```
Sources: [support/yara_patterns/tools/pe/x86/installers.yara:8-24]()

#### PyInstaller (Installer)

```yara
rule pyinstaller_27
{
    meta:
        tool = "I"
        name = "PyInstaller"
        version = "2.7"
        strength = "high"
    strings:
        $s00 = "Cannot GetProcAddress for PySys_SetObject"
        $s01 = "Error coping %s"
        $s02 = "Error loading Python DLL: %s (error code %d)"
        $s03 = "PYTHONHOME"
    condition:
        pe.number_of_resources > 0 and
        @s00 < pe.sections[2].raw_data_offset and
        all of them
}
```
Sources: [support/yara_patterns/tools/pe/x86/installers.yara:428-444]()

#### PE-in-Overlay (Packer)

```yara
rule pe_file_in_overlay
{
    meta:
        tool = "P"
        name = "PE-in-Overlay"
        version = "-"
        extra = "Various binary tools"
    condition:
        pe.overlay.size != 0 and
        pe.overlay.offset != 0 and
        uint16(pe.overlay.offset) == 0x5A4D and
        uint32(pe.overlay.offset + 0x3C) >= 4 and
        uint32(pe.overlay.offset + uint32(pe.overlay.offset + 0x3C)) == 0x00004550
}
```
Sources: [support/yara_patterns/tools/pe/x86/packers.yara:187-200]()


## Use of Detection Results in the Pipeline

Detection results are used to:
- Select decompilation strategies based on compiler/packer/installer
- Trigger unpacking if a packer is detected
- Adjust IR generation and optimization passes

### Diagram: Detection Results in the Decompilation Pipeline

```mermaid
flowchart TD
    "cpdetect::ToolInformation"["ToolInformation"] --> "DecompilationPipeline"
    "cpdetect::ToolInformation" --> "Unpacker"
    "cpdetect::ToolInformation" --> "IRGeneration"
    "cpdetect::ToolInformation" --> "OptimizationPasses"
    "Unpacker" --> "IRGeneration"
    "IRGeneration" --> "Decompiler"
    "OptimizationPasses" --> "Decompiler"
```

Sources: [include/retdec/cpdetect/cptypes.h](), [src/cpdetect/cptypes.cpp]()


## YARA Rule Locations and Extensibility

The default location for YARA rules is defined in code:

```cpp
const std::string YARA_RULES_PATH =
        "../share/retdec/support/generic/yara_patterns/tools/";
```

External rule files are supported and recognized by their suffixes:

```cpp
const std::set<std::string> EXTERNAL_DATABASE_SUFFIXES = {
    ".yar", ".yara", ".yarac"
};
```

Sources: [include/retdec/cpdetect/settings.h:22-32]()


## Extending with Custom Rules

The tool detection system can be extended with custom YARA rules by:

1. Adding new rule files to the appropriate directory
2. Following the rule format with proper metadata
3. Ensuring the detection strength is properly set

Custom rules should be placed in the appropriate directory structure based on:
- Target file format (PE, ELF, Mach-O)
- Architecture (x86, x64)
- Tool type (compilers, packers, installers)

---

# Page: Static Code Analysis

# Static Code Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/stacofin/stacofin.h](include/retdec/stacofin/stacofin.h)
- [src/ar-extractortool/ar_extractor.cpp](src/ar-extractortool/ar_extractor.cpp)
- [src/bin2llvmir/optimizations/decoder/decoder_init.cpp](src/bin2llvmir/optimizations/decoder/decoder_init.cpp)
- [src/bin2pat/bin2pat.cpp](src/bin2pat/bin2pat.cpp)
- [src/pat2yara/pat2yara.cpp](src/pat2yara/pat2yara.cpp)
- [src/stacofin/CMakeLists.txt](src/stacofin/CMakeLists.txt)
- [src/stacofin/stacofin.cpp](src/stacofin/stacofin.cpp)
- [src/stacofintool/stacofin.cpp](src/stacofintool/stacofin.cpp)
- [src/unpackertool/unpacker.cpp](src/unpackertool/unpacker.cpp)

</details>



The Static Code Analysis system in RetDec is responsible for identifying statically linked library code within binary files. This system is essential for distinguishing between user code and code originating from standard libraries or runtime support, which improves the accuracy of decompilation and function naming.

This page documents the static code analysis performed by the `stacofin` (Static Code Finder) subsystem. It describes how the system selects YARA signatures, matches them against binary code, analyzes references, and confirms valid detections. This process is entirely static and does not involve any dynamic or runtime analysis.

---

## System Overview

The static code analysis system is implemented in the `stacofin` library. Its main responsibility is to detect statically linked library functions in binaries by matching code regions against a curated set of YARA signatures, then validating these matches by analyzing cross-references and architecture-specific patterns.

### System Data Flow

```mermaid
%% Title: "Static Code Analysis System Data Flow"
graph TD
    subgraph "stacofin"
        BinaryFile["Binary File"] --> selectSignaturePaths["selectSignaturePaths()"]
        selectSignaturePaths --> Finder_search["Finder::search()"]
        YaraSignatureDB["YARA Signature Files"] --> Finder_search
        Finder_search --> YaraDetector["YaraDetector"]
        YaraDetector --> DetectedFunction["DetectedFunction"]
        DetectedFunction --> solveReferences["Finder::solveReferences()"]
        solveReferences --> confirmFunctions["Function Confirmation"]
        confirmFunctions --> getConfirmedDetections["getConfirmedDetections()"]
    end
    getConfirmedDetections --> DecompilerPipeline["Decompilation Pipeline"]
```
Sources: [src/stacofin/stacofin.cpp:102-436](), [src/stacofin/stacofin.cpp:667-989](), [include/retdec/stacofin/stacofin.h:112-137]()

### Code Entities and System Mapping

```mermaid
%% Title: "stacofin System and Code Entities"
flowchart TD
    subgraph "stacofin"
        Finder["retdec::stacofin::Finder"]
        DetectedFunction["retdec::stacofin::DetectedFunction"]
        Reference["retdec::stacofin::Reference"]
        selectSignaturePaths["selectSignaturePaths()"]
        searchAndConfirm["Finder::searchAndConfirm()"]
        solveReferences["Finder::solveReferences()"]
    end
    Finder --> DetectedFunction
    DetectedFunction --> Reference
    Finder --> selectSignaturePaths
    Finder --> searchAndConfirm
    Finder --> solveReferences
```
Sources: [include/retdec/stacofin/stacofin.h:112-188](), [src/stacofin/stacofin.cpp:674-989]()


## Key Components

The static code analysis system is composed of the following main code entities:

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| Static Code Finder | `retdec::stacofin::Finder` | Main class for searching and confirming statically linked code |
| Detected Function | `retdec::stacofin::DetectedFunction` | Represents a function detected by YARA pattern matching |
| Reference | `retdec::stacofin::Reference` | Represents a reference (call, jump, or data) within a detected function |
| YARA Detector | `retdec::yaracpp::YaraDetector` | Interface for YARA pattern matching |
| Architecture-specific analyzers | Methods in `Finder` (e.g., `getAddressFromRef_x86`, `getAddressFromRef_arm`) | Analyze and resolve references for different CPU architectures |

Sources: [include/retdec/stacofin/stacofin.h:37-188](), [src/stacofin/stacofin.cpp:674-989]()

## Data Structures and Classes

### `DetectedFunction`

Represents a function detected by YARA pattern matching. Stores metadata, references, and methods for reference validation.

```mermaid
classDiagram
    class "DetectedFunction" {
        +size: size_t
        +offset: size_t
        +names: vector<string>
        +references: References
        +signaturePath: string
        -address: Address
        +operator<(const DetectedFunction&)
        +allRefsOk()
        +countRefsOk()
        +refsOkShare()
        +getName()
        +isTerminating()
        +isThumb()
        +setReferences(string)
        +setAddress(Address)
        +getAddress()
    }
```
Sources: [include/retdec/stacofin/stacofin.h:63-97](), [src/stacofin/stacofin.cpp:536-661]()

### `Reference`

Represents a reference (call, jump, or data) within a detected function.

```mermaid
classDiagram
    class "Reference" {
        +offset: size_t
        +name: string
        +address: Address
        +target: Address
        +targetFnc: DetectedFunction*
        +ok: bool
        +Reference(size_t, string, Address, Address, DetectedFunction*, bool)
    }
```
Sources: [include/retdec/stacofin/stacofin.h:37-56](), [src/stacofin/stacofin.cpp:512-528]()

### `Finder`

Main orchestrator for static code analysis. Handles searching, reference solving, and confirmation.

```mermaid
classDiagram
    class "Finder" {
        -coveredCode: CoveredCode
        -_allDetections: DetectedFunctionsMultimap
        -_confirmedDetections: DetectedFunctionsPtrMap
        -_rejectedDetections: DetectedFunctionsPtrMultimap
        -_worklistDetections: set<DetectedFunction*>
        +search(Image&, string)
        +search(Image&, set<string>&)
        +search(Image&, Config&)
        +searchAndConfirm(Image&, Config&)
        +getCoveredCode()
        +getAllDetections()
        +getConfirmedDetections()
        -initDisassembler()
        -solveReferences()
        -getAddressFromRef(Address)
        -getAddressFromRef_x86(Address)
        -getAddressFromRef_mips(Address)
        -getAddressFromRef_arm(Address)
        -getAddressFromRef_ppc(Address)
        -checkRef(Reference&)
        -checkRef_x86(Reference&)
        -confirmWithoutRefs()
        -confirmAllRefsOk()
        -confirmPartialRefsOk()
        -confirmFunction(DetectedFunction*)
    }
```
Sources: [include/retdec/stacofin/stacofin.h:112-188](), [src/stacofin/stacofin.cpp:674-1810]()

## Workflow Process

The static code analysis workflow consists of the following main phases:

```mermaid
%% Title: "Static Code Analysis Workflow"
flowchart TD
    "Start" --> "selectSignaturePaths()"
    "selectSignaturePaths()" --> "Finder::search()"
    "Finder::search()" --> "YaraDetector"
    "YaraDetector" --> "DetectedFunction"
    "DetectedFunction" --> "solveReferences()"
    "solveReferences()" --> "confirmWithoutRefs()"
    "solveReferences()" --> "confirmAllRefsOk()"
    "solveReferences()" --> "confirmPartialRefsOk()"
    "confirmWithoutRefs()" --> "getConfirmedDetections()"
    "confirmAllRefsOk()" --> "getConfirmedDetections()"
    "confirmPartialRefsOk()" --> "getConfirmedDetections()"
    "getConfirmedDetections()" --> "Return Confirmed Functions"
```
Sources: [src/stacofin/stacofin.cpp:102-436](), [src/stacofin/stacofin.cpp:674-1810]()


## Signature Selection

The system selects the most appropriate YARA signature files for the input binary based on:

- Architecture (e.g., x86, ARM, MIPS, PPC)
- Bitness (e.g., 32-bit, 64-bit)
- File format (e.g., ELF, PE)
- Detected compiler/toolchain (e.g., MSVC, GCC, MinGW)
- Compiler version (if available)

This selection is performed by the `selectSignaturePaths()` function, which filters available signature files to maximize detection accuracy.

```mermaid
%% Title: "Signature Selection Logic"
graph TD
    "Binary File" --> "Extract Metadata"
    "Extract Metadata" --> "Determine Architecture"
    "Extract Metadata" --> "Determine File Format"
    "Extract Metadata" --> "Determine Compiler/Toolchain"
    "Determine Architecture" --> "selectSignaturePaths()"
    "Determine File Format" --> "selectSignaturePaths()"
    "Determine Compiler/Toolchain" --> "selectSignaturePaths()"
    "selectSignaturePaths()" --> "Filtered YARA Signature Files"
```
Sources: [src/stacofin/stacofin.cpp:102-435]()

**Example:**  
If the binary is detected as MSVC with linker version 14.0, the system selects signatures containing `"x86"`, `"32"`, `"pe"`, and `"-vs-2015"`.

Sources: [src/stacofin/stacofin.cpp:147-227]()

## YARA Pattern Matching

The static code finder uses YARA rules to identify known library functions in the binary. Each YARA rule encodes a function's byte pattern and includes metadata:

| Metadata Key | Description |
|--------------|-------------|
| `name`       | Primary function name |
| `size`       | Function size in bytes |
| `refs`       | References (offset-name pairs) |
| `altNames`   | Alternative function names |

The matching process is performed by `YaraDetector`, which scans the binary and, for each match, creates a `DetectedFunction` instance.

```mermaid
%% Title: "YARA Pattern Matching and DetectedFunction Creation"
graph TD
    "YARA Rules" --> "YaraDetector"
    "Binary Image" --> "YaraDetector"
    "YaraDetector" --> "Rule Matches"
    "Rule Matches" --> "Extract Rule Metadata"
    "Extract Rule Metadata" --> "DetectedFunction"
    "DetectedFunction" --> "Add to _allDetections"
```
Sources: [src/stacofin/stacofin.cpp:694-771]()

## Reference Analysis

After initial detection, the system analyzes references within each detected function to validate the detection and resolve cross-references. This process is architecture-specific and is handled by methods such as `getAddressFromRef_x86`, `getAddressFromRef_arm`, etc.

```mermaid
%% Title: "Reference Analysis and Validation"
graph TD
    "DetectedFunction" --> "solveReferences()"
    "solveReferences()" --> "checkRef()"
    "checkRef()" --> "getAddressFromRef()"
    "getAddressFromRef()" --> ArchSwitch{"Architecture?"}
    ArchSwitch -->|"x86"| "getAddressFromRef_x86()"
    ArchSwitch -->|"ARM"| "getAddressFromRef_arm()"
    ArchSwitch -->|"MIPS"| "getAddressFromRef_mips()"
    ArchSwitch -->|"PPC"| "getAddressFromRef_ppc()"
    "getAddressFromRef_x86()" --> "Reference Target"
    "getAddressFromRef_arm()" --> "Reference Target"
    "getAddressFromRef_mips()" --> "Reference Target"
    "getAddressFromRef_ppc()" --> "Reference Target"
    "Reference Target" --> "Reference.ok"
```
Sources: [src/stacofin/stacofin.cpp:914-1429]()

### Architecture-Specific Reference Resolution

- **x86**: Reads direct memory references, handles import stubs and jump instructions.  
  Sources: [src/stacofin/stacofin.cpp:973-1018](), [src/stacofin/stacofin.cpp:1431-1470]()

- **ARM**: Handles direct references, branch instructions, Thumb mode, and PC-relative addressing.  
  Sources: [src/stacofin/stacofin.cpp:1178-1255]()

- **MIPS**: Analyzes LUI+LW/ADDIU instruction patterns, jump/branch instructions, and register-based addressing.  
  Sources: [src/stacofin/stacofin.cpp:1088-1170]()

- **PPC**: Handles branch link instructions and direct memory references.  
  Sources: [src/stacofin/stacofin.cpp:1257-1301]()

## Function Confirmation Process

After reference analysis, the system confirms valid function detections in three main phases:

1. **Functions Without References**:  
   Functions that can be confirmed based on section naming conventions (e.g., PIC32 functions in `.text.<name>` sections) are confirmed without reference checks.
   - Sources: [src/stacofin/stacofin.cpp:1482-1506]()

2. **Functions With All References Valid**:  
   Functions where all references are resolved and validated are confirmed. Preference is given to functions with more references, larger size, or higher address in case of conflicts.
   - Sources: [src/stacofin/stacofin.cpp:1532-1608]()

3. **Functions With Partial References Valid**:  
   Functions with a sufficient share of valid references (default: 50%) are confirmed if they meet the threshold.
   - Sources: [src/stacofin/stacofin.cpp:1610-1810]()

## Integration with Decompilation Pipeline

Static code analysis is integrated into the decompilation pipeline during decoder initialization. The results from `stacofin` are used to:

- Add jump targets for detected functions
- Assign function names from static analysis
- Mark terminating functions (e.g., `exit`)
- Set function attributes (e.g., Thumb mode)

```mermaid
%% Title: "Integration of Static Code Analysis in Decoder"
graph TD
    "Decoder::initStaticCode()" --> "stacofin::Finder"
    "stacofin::Finder" --> "searchAndConfirm()"
    "searchAndConfirm()" --> "getConfirmedDetections()"
    "getConfirmedDetections()" --> "Add Jump Targets"
    "getConfirmedDetections()" --> "Add Function Names"
    "getConfirmedDetections()" --> "Mark Terminating Functions"
```
Sources: [src/bin2llvmir/optimizations/decoder/decoder_init.cpp:932-989]()

## Usage and Extension

### Using the Static Code Finder Directly

The `stacofintool` command-line tool allows direct use of the static code finder:

```
stacofin -b BINARY_FILE YARA_FILE [YARA_FILE ...]
```
This will print detected functions and their coverage.

Sources: [src/stacofintool/stacofin.cpp:25-29]()

### Creating and Managing Pattern Files

- `bin2pat`: Generates binary patterns from object files.
- `pat2yara`: Converts binary patterns to YARA rules for use by the static code finder.

Sources: [src/bin2pat/bin2pat.cpp:18-194](), [src/pat2yara/pat2yara.cpp:18-225]()

## Architecture Support

The static code analysis system supports the following architectures, each with specialized reference analysis:

| Architecture | Bit Sizes | Special Handling |
|--------------|-----------|------------------|
| x86          | 16, 32, 64| Import stub detection, direct/relative addressing |
| ARM          | 32        | Thumb mode, PC-relative, branch/return |
| MIPS         | 32, 64    | LUI+LW/ADDIU patterns, PIC32 support |
| PowerPC      | 32, 64    | Branch link, direct memory references |

Sources: [src/stacofin/stacofin.cpp:872-909]()

## Summary

The Static Code Analysis system is a vital component of RetDec that enhances decompilation quality by:
1. Identifying statically linked library functions
2. Providing proper names and semantics for these functions
3. Helping the decoder understand the program's control flow
4. Detecting terminating functions and special code constructs

This system uses a combination of pattern matching and reference analysis to achieve accurate detection of statically linked code across multiple architectures and compiler toolchains.

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/config/config.h](include/retdec/config/config.h)
- [src/common/CMakeLists.txt](src/common/CMakeLists.txt)
- [src/config/CMakeLists.txt](src/config/CMakeLists.txt)
- [src/config/config.cpp](src/config/config.cpp)
- [src/fileinfo/file_presentation/config_presentation.cpp](src/fileinfo/file_presentation/config_presentation.cpp)
- [src/serdes/CMakeLists.txt](src/serdes/CMakeLists.txt)
- [tests/common/CMakeLists.txt](tests/common/CMakeLists.txt)
- [tests/config/CMakeLists.txt](tests/config/CMakeLists.txt)
- [tests/serdes/CMakeLists.txt](tests/serdes/CMakeLists.txt)
- [tests/serdes/class_tests.cpp](tests/serdes/class_tests.cpp)

</details>



This document describes the configuration management system in RetDec. It covers the design, structure, and usage of the configuration subsystem, focusing on how decompilation parameters and analysis results are represented, serialized, and deserialized, primarily using JSON. This system is central to controlling and recording the decompilation process, as well as exchanging configuration data between RetDec components.

For information about build system configuration and external dependency management, see [Dependency Management](#7). For details on the use of configuration in the context of file format parsing, see [File Format Parsing](#2).

---

## Purpose and Scope

The configuration management system in RetDec provides:

- A unified representation of decompilation parameters and analysis results.
- Facilities for reading and writing configuration data in JSON format.
- Mechanisms for passing configuration between tools and pipeline stages.
- Serialization and deserialization of complex analysis results (e.g., functions, types, architectures).

This page documents the main configuration class (`Config`), its structure, and its interaction with serialization/deserialization utilities. It also explains how configuration data is persisted and loaded, and how it integrates with other RetDec systems.

**Not covered:** Build-time configuration (see [Dependency Management](#7)), runtime command-line argument parsing, or user interface configuration.

---

## System Overview

The configuration management system is implemented primarily in the `retdec::config` namespace. The central class is `Config`, which aggregates all relevant decompilation parameters and results. The system supports:

- Construction of empty or pre-populated configurations.
- Reading configuration from JSON files or strings.
- Writing configuration to JSON files or strings.
- Exception handling for file and parse errors.

### Diagram: Configuration Management in the RetDec Pipeline

```mermaid
flowchart TD
    subgraph "User Tools"
        CLI["retdec-decompiler"]
        FILEINFO["retdec-fileinfo"]
    end
    subgraph "Configuration System"
        CONFIG_H["Config (retdec::config::Config)"]
        PARAMS_H["Parameters (retdec::config::Parameters)"]
        JSON_IO["JSON Serialization/Deserialization"]
    end
    subgraph "Serialization Layer"
        SERDES["retdec::serdes::*"]
    end

    CLI -- "uses" --> CONFIG_H
    FILEINFO -- "uses" --> CONFIG_H
    CONFIG_H -- "has" --> PARAMS_H
    CONFIG_H -- "calls" --> JSON_IO
    JSON_IO -- "calls" --> SERDES
```
Sources:  
[src/config/config.cpp](), [include/retdec/config/config.h](), [src/serdes/CMakeLists.txt]()

---

## Main Configuration Class: `retdec::config::Config`

The `Config` class is the primary container for all configuration and analysis data relevant to a decompilation session. It is defined in [include/retdec/config/config.h:29-60](). The class provides:

- Named constructors for creating empty configs or loading from file/string.
- Methods for serializing to and deserializing from JSON.
- Public members for all major configuration and analysis result categories.

### Key Members

| Member Name         | Type                                 | Purpose                                      |
|---------------------|--------------------------------------|----------------------------------------------|
| `parameters`        | `Parameters`                         | Decompilation parameters (input, options)    |
| `architecture`      | `common::Architecture`               | Target architecture info                     |
| `fileType`          | `common::FileType`                   | File type (executable, DLL, etc.)            |
| `fileFormat`        | `common::FileFormat`                 | File format (PE, ELF, etc.)                  |
| `tools`             | `common::ToolInfoContainer`          | Detected tools (compilers, packers)          |
| `languages`         | `common::LanguageContainer`          | Detected programming languages               |
| `functions`         | `common::FunctionContainer`          | Discovered functions                         |
| `globals`           | `common::GlobalVarContainer`         | Global variables                             |
| `registers`         | `common::ObjectSetContainer`         | Registers                                    |
| `structures`        | `common::TypeContainer`              | User-defined types/structures                |
| `vtables`           | `common::VtableContainer`            | Virtual tables                               |
| `classes`           | `common::ClassContainer`             | Classes                                      |
| `patterns`          | `common::PatternContainer`           | Detected patterns                            |

### Key Methods

| Method Name                    | Purpose                                                      |
|--------------------------------|--------------------------------------------------------------|
| `static empty()`               | Create an empty config                                       |
| `static fromFile(path)`        | Load config from a JSON file                                 |
| `static fromJsonString(json)`  | Load config from a JSON string                               |
| `generateJsonString()`         | Serialize config to a JSON string                            |
| `generateJsonFile([path])`     | Serialize config to a JSON file                              |
| `readJsonString(json)`         | Populate config from a JSON string                           |
| `readJsonFile(path)`           | Populate config from a JSON file                             |

Sources:  
[include/retdec/config/config.h:29-60](), [src/config/config.cpp:54-205]()

---

## JSON Serialization and Deserialization

The configuration system uses JSON as its primary interchange format. Serialization and deserialization are implemented using RapidJSON and a set of helper functions in the `retdec::serdes` namespace.

### Serialization Flow

- The `Config::generateJsonString()` method serializes the configuration to a JSON string, including all major fields and containers.
- The `Config::generateJsonFile()` method writes the JSON string to a file.
- Serialization of complex members (e.g., functions, types) is delegated to the corresponding `serdes::serialize` or `serdes::serializeContainer` functions.

### Deserialization Flow

- The `Config::readJsonString()` method parses a JSON string and populates the configuration.
- The `Config::readJsonFile()` method reads a file and then calls `readJsonString()`.
- Deserialization of complex members is delegated to `serdes::deserialize` or `serdes::deserializeContainer`.

### Diagram: Code Entities for Serialization

```mermaid
flowchart TD
    CONFIG["Config (retdec::config::Config)"]
    PARAMS["Parameters"]
    ARCH["Architecture"]
    FILETYPE["FileType"]
    FILEFORMAT["FileFormat"]
    TOOLS["ToolInfoContainer"]
    LANGS["LanguageContainer"]
    FUNCS["FunctionContainer"]
    STRUCTS["TypeContainer"]
    CLASSES["ClassContainer"]
    PATTERNS["PatternContainer"]
    SERDES["serdes::serialize/deserialize"]

    CONFIG -- "serializes" --> PARAMS
    CONFIG -- "serializes" --> ARCH
    CONFIG -- "serializes" --> FILETYPE
    CONFIG -- "serializes" --> FILEFORMAT
    CONFIG -- "serializes" --> TOOLS
    CONFIG -- "serializes" --> LANGS
    CONFIG -- "serializes" --> FUNCS
    CONFIG -- "serializes" --> STRUCTS
    CONFIG -- "serializes" --> CLASSES
    CONFIG -- "serializes" --> PATTERNS
    CONFIG -- "calls" --> SERDES
```
Sources:  
[src/config/config.cpp:134-163](), [src/config/config.cpp:170-205](), [src/serdes/CMakeLists.txt]()

---

## Error Handling

The configuration system provides robust error handling for file and parse errors:

- If a file cannot be opened, a `FileNotFoundException` is thrown.
- If JSON parsing fails, a `ParseException` is thrown, including line and column information.

This ensures that configuration loading and saving are reliable and that errors are reported with sufficient detail for debugging.

Sources:  
[src/config/config.cpp:80-99](), [src/config/config.cpp:170-205]()

---

## Integration with Other Systems

The configuration system is used by multiple RetDec tools and subsystems, including:

- The main decompiler (`retdec-decompiler`)
- The file information tool (`retdec-fileinfo`)
- The unpacker and other analysis utilities

Configuration objects are used to pass analysis results and decompilation parameters between pipeline stages and tools. For example, `retdec-fileinfo` uses the configuration system to present and persist analysis results ([src/fileinfo/file_presentation/config_presentation.cpp]()).

### Example: Use in File Information Presentation

The `ConfigPresentation` class in `retdec-fileinfo` uses a `Config` object (`outDoc`) to aggregate and output analysis results, such as detected compilers, languages, and patterns. It reads and writes configuration files using the same JSON serialization methods described above.

Sources:  
[src/fileinfo/file_presentation/config_presentation.cpp:25-251]()

---

## Build and Linking

The configuration system is implemented as a static library (`retdec-config`). It depends on:

- `retdec-common` for data structures (architecture, file type, etc.)
- `retdec-serdes` for serialization helpers
- `retdec-utils` for utility functions
- RapidJSON for JSON parsing and writing

The build configuration is defined in [src/config/CMakeLists.txt](). The library is installed and exported for use by other RetDec components.

Sources:  
[src/config/CMakeLists.txt](), [src/common/CMakeLists.txt](), [src/serdes/CMakeLists.txt]()

---

## Summary Table: Key Code Entities

| Entity Name                | File Location                        | Description                                 |
|----------------------------|--------------------------------------|---------------------------------------------|
| `Config`                   | `include/retdec/config/config.h`     | Main configuration class                    |
| `Parameters`               | `include/retdec/config/parameters.h` | Decompilation parameters                    |
| `serdes::*`                | `src/serdes/`                        | Serialization/deserialization helpers       |
| `FileNotFoundException`    | `include/retdec/config/config_exceptions.h` | File error exception                |
| `ParseException`           | `include/retdec/config/config_exceptions.h` | Parse error exception               |

---

## Summary

The configuration management system in RetDec provides a unified, extensible, and robust mechanism for representing, serializing, and exchanging decompilation parameters and analysis results. It is a core supporting system that enables interoperability between RetDec tools and ensures reproducibility and traceability of decompilation processes.

---

Sources:  
[include/retdec/config/config.h](), [src/config/config.cpp](), [src/config/CMakeLists.txt](), [src/serdes/CMakeLists.txt](), [src/fileinfo/file_presentation/config_presentation.cpp]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-THIRD-PARTY](LICENSE-THIRD-PARTY)
- [cmake/GetGitRevisionDescription.cmake](cmake/GetGitRevisionDescription.cmake)
- [cmake/GetGitRevisionDescription.cmake.in](cmake/GetGitRevisionDescription.cmake.in)
- [cmake/options.cmake](cmake/options.cmake)
- [deps/CMakeLists.txt](deps/CMakeLists.txt)
- [deps/capstone/CMakeLists.txt](deps/capstone/CMakeLists.txt)
- [deps/capstone/retdec-system-capstone-config.cmake](deps/capstone/retdec-system-capstone-config.cmake)
- [deps/elfio/CMakeLists.txt](deps/elfio/CMakeLists.txt)
- [deps/googletest/CMakeLists.txt](deps/googletest/CMakeLists.txt)
- [deps/keystone/CMakeLists.txt](deps/keystone/CMakeLists.txt)
- [deps/llvm/CMakeLists.txt](deps/llvm/CMakeLists.txt)
- [deps/rapidjson/CMakeLists.txt](deps/rapidjson/CMakeLists.txt)
- [deps/tinyxml2/CMakeLists.txt](deps/tinyxml2/CMakeLists.txt)
- [deps/yara/CMakeLists.txt](deps/yara/CMakeLists.txt)
- [deps/yaramod/CMakeLists.txt](deps/yaramod/CMakeLists.txt)

</details>



This page documents how RetDec manages its external dependencies, focusing on the technical mechanisms for configuration, build, and integration. Dependency management is a foundational part of the RetDec build system, ensuring reproducible and portable builds.

For instructions on building RetDec from source, see page [1.3].

## System Overview

RetDec uses CMake as its build system, with dependency management implemented via CMake's `ExternalProject_Add` and related mechanisms. Dependencies are defined, configured, built, and installed in a controlled and reproducible way. The system supports both remote (downloaded) and local (developer-supplied) dependency sources.

### Diagram: High-Level Dependency Management Flow

```mermaid
flowchart TD
    subgraph "DependencyManagement"
        CMake["CMakeLists.txt"]
        Options["cmake/options.cmake"]
        DepsCMake["cmake/deps.cmake"]
        DepsDir["deps/CMakeLists.txt"]
        ExternalProject["ExternalProject_Add"]
    end

    CMake --> Options
    CMake --> DepsCMake
    CMake --> DepsDir
    DepsDir --> ExternalProject

    subgraph "deps/"
        LLVM["deps/llvm/CMakeLists.txt"]
        Capstone["deps/capstone/CMakeLists.txt"]
        YARA["deps/yara/CMakeLists.txt"]
        YaraMod["deps/yaramod/CMakeLists.txt"]
        Keystone["deps/keystone/CMakeLists.txt"]
        GoogleTest["deps/googletest/CMakeLists.txt"]
        ELFIO["deps/elfio/CMakeLists.txt"]
        TinyXML2["deps/tinyxml2/CMakeLists.txt"]
        RapidJSON["deps/rapidjson/CMakeLists.txt"]
    end

    ExternalProject --> LLVM
    ExternalProject --> Capstone
    ExternalProject --> YARA
    ExternalProject --> YaraMod
    ExternalProject --> Keystone
    ExternalProject --> GoogleTest
    ExternalProject --> ELFIO
    ExternalProject --> TinyXML2
    ExternalProject --> RapidJSON
```
Sources: [deps/CMakeLists.txt:1-29](), [cmake/options.cmake:1-529](), [cmake/deps.cmake:1-67]()

## Dependency Definition and Version Pinning

All external dependencies are defined in `cmake/deps.cmake`. Each dependency is specified by a URL and a SHA256 hash, ensuring that builds are reproducible and use the intended version of each library.

### Example: Dependency Definition

```cmake
set(CAPSTONE_URL
    "https://github.com/capstone-engine/capstone/archive/refs/tags/5.0-rc2.zip"
    CACHE STRING "URL of Capstone archive to use."
)
set(CAPSTONE_ARCHIVE_SHA256
    "c47acdabb9ba4922a6d68b96eb7e14a431bfef7d7c57cea1e5881f87776228b2"
    CACHE STRING ""
)
```
This pattern is repeated for all major dependencies.

### Diagram: Dependency Definition Entities

```mermaid
classDiagram
    class "cmake/deps.cmake" {
        +CAPSTONE_URL : string
        +CAPSTONE_ARCHIVE_SHA256 : string
        +LLVM_URL : string
        +LLVM_ARCHIVE_SHA256 : string
        +YARA_URL : string
        +YARA_ARCHIVE_SHA256 : string
        +GOOGLETEST_URL : string
        +GOOGLETEST_ARCHIVE_SHA256 : string
        +YARAMOD_URL : string
        +YARAMOD_ARCHIVE_SHA256 : string
        ...
    }
    "cmake/deps.cmake" <|-- "deps/capstone/CMakeLists.txt"
    "cmake/deps.cmake" <|-- "deps/llvm/CMakeLists.txt"
    "cmake/deps.cmake" <|-- "deps/yara/CMakeLists.txt"
    "cmake/deps.cmake" <|-- "deps/googletest/CMakeLists.txt"
    "cmake/deps.cmake" <|-- "deps/yaramod/CMakeLists.txt"
```
Sources: [cmake/deps.cmake:1-67]()

## Dependency Configuration and Build Process

Each dependency is managed by a dedicated `CMakeLists.txt` file in the `deps/` directory. These files use `ExternalProject_Add` to automate the download, configuration, build, and installation steps.

### Diagram: ExternalProject_Add Workflow for a Dependency

```mermaid
flowchart TD
    "deps/<dep>/CMakeLists.txt"["deps/<dep>/CMakeLists.txt"] --> "ExternalProject_Add"
    "ExternalProject_Add" --> "DownloadSource"
    "ExternalProject_Add" --> "ConfigureBuild"
    "ExternalProject_Add" --> "BuildLibrary"
    "ExternalProject_Add" --> "InstallLibrary"
    "InstallLibrary" --> "add_library()"
    "add_library()" --> "target_include_directories()"
    "add_library()" --> "target_link_libraries()"
    "add_library()" --> "install()"
    "add_library()" --> "install(EXPORT ...)"
```
Sources: [deps/llvm/CMakeLists.txt:1-260](), [deps/capstone/CMakeLists.txt:1-187](), [deps/yara/CMakeLists.txt:1-225]()

### Common Configuration Pattern

The configuration pattern for each dependency is:

1. Check for a `*_LOCAL_DIR` variable to determine if a local source should be used.
2. If set, use the local directory; otherwise, download from the specified URL.
3. Configure the build with CMake arguments (e.g., install prefix, build type, static/shared options).
4. Build and install the dependency to a staging directory.
5. Create an interface library target for use by the rest of the build.
6. Export the target for downstream use.

Example (Capstone):

```cmake
ExternalProject_Add(capstone-project
    SOURCE_DIR ${CAPSTONE_SOURCE_DIR}
    URL ${_CAPSTONE_URL}
    URL_HASH SHA256=${CAPSTONE_ARCHIVE_SHA256}
    DOWNLOAD_NAME capstone.zip
    CMAKE_ARGS
        -DCMAKE_INSTALL_PREFIX=${CAPSTONE_INSTALL_DIR}
        -DCMAKE_BUILD_TYPE=Release
        -DCAPSTONE_BUILD_STATIC=ON
        -DCAPSTONE_BUILD_SHARED=OFF
        ...
    BUILD_BYPRODUCTS
        ${CAPSTONE_LIB}
)
```
Sources: [deps/capstone/CMakeLists.txt:63-103]()

## Local vs Remote Dependency Sources

RetDec supports both local and remote dependency sources. This is controlled by `*_LOCAL_DIR` CMake variables for each dependency. If set, the build uses the local directory; otherwise, it downloads the dependency from the specified URL.

### Diagram: Local/Remote Dependency Source Selection

```mermaid
flowchart TD
    "Configure" --> "Check *_LOCAL_DIR"
    "Check *_LOCAL_DIR" -->|Set| "Use Local Directory"
    "Check *_LOCAL_DIR" -->|Not Set| "Download from URL"
    "Use Local Directory" --> "Configure/Build"
    "Download from URL" --> "Configure/Build"

    subgraph "Example Variables"
        "LLVM_LOCAL_DIR"
        "CAPSTONE_LOCAL_DIR"
        "YARA_LOCAL_DIR"
        "GOOGLETEST_LOCAL_DIR"
    end
```
Sources: [deps/llvm/CMakeLists.txt:30-38](), [deps/capstone/CMakeLists.txt:53-61](), [deps/yara/CMakeLists.txt:90-98]()

Example (LLVM):

```cmake
if(LLVM_LOCAL_DIR)
    message(STATUS "LLVM: using local LLVM directory.")
    set(LLVM_SOURCE_DIR "${LLVM_LOCAL_DIR}")
    set(_LLVM_URL "")
else()
    message(STATUS "LLVM: using remote LLVM revision.")
    set(LLVM_SOURCE_DIR "")
    set(_LLVM_URL "${LLVM_URL}")
endif()
```
Sources: [deps/llvm/CMakeLists.txt:30-38]()

## Platform-Specific Configuration

RetDec's dependency management system includes logic for platform-specific configuration, especially for MSVC (Windows) versus Unix-like systems.

### Diagram: Platform-Specific Build Logic

```mermaid
flowchart TD
    "Configure Dependency" --> "Check Platform"
    "Check Platform" -->|MSVC| "Apply MSVC Settings"
    "Check Platform" -->|Unix| "Apply Unix Settings"
    "Apply MSVC Settings" --> "Static/Dynamic Runtime"
    "Static/Dynamic Runtime" -->|Static| "Use /MT"
    "Static/Dynamic Runtime" -->|Dynamic| "Use /MD"
    "Apply Unix Settings" --> "Set Compiler Flags"
    "Apply Unix Settings" --> "Set PIC"
```
Sources: [deps/llvm/CMakeLists.txt:20-26](), [deps/yara/CMakeLists.txt:19-52](), [deps/googletest/CMakeLists.txt:4-8]()

## Key Dependencies and Their Integration

RetDec's build system manages several core dependencies. The following diagrams map system names to code entities and configuration files.

### Diagram: LLVM Integration Entities

```mermaid
flowchart TD
    "deps/llvm/CMakeLists.txt"["deps/llvm/CMakeLists.txt"] --> "ExternalProject_Add(llvm-project)"
    "ExternalProject_Add(llvm-project)" --> "LLVM_INSTALL_DIR"
    "LLVM_INSTALL_DIR" --> "add_library(llvm INTERFACE)"
    "add_library(llvm INTERFACE)" --> "retdec::deps::llvm"
    "retdec::deps::llvm" --> "target_include_directories(llvm ...)"
    "retdec::deps::llvm" --> "target_link_libraries(llvm ...)"
    "retdec::deps::llvm" --> "install(TARGETS llvm ...)"
    "retdec::deps::llvm" --> "install(EXPORT llvm-targets ...)"
```
Sources: [deps/llvm/CMakeLists.txt:1-260]()

### Diagram: Capstone and YARA Integration Entities

```mermaid
flowchart TD
    "deps/capstone/CMakeLists.txt"["deps/capstone/CMakeLists.txt"] --> "ExternalProject_Add(capstone-project)"
    "ExternalProject_Add(capstone-project)" --> "CAPSTONE_INSTALL_DIR"
    "CAPSTONE_INSTALL_DIR" --> "add_library(capstone INTERFACE)"
    "add_library(capstone INTERFACE)" --> "retdec::deps::capstone"
    "retdec::deps::capstone" --> "target_include_directories(capstone ...)"
    "retdec::deps::capstone" --> "target_link_libraries(capstone ...)"

    "deps/yara/CMakeLists.txt"["deps/yara/CMakeLists.txt"] --> "ExternalProject_Add(yara)"
    "ExternalProject_Add(yara)" --> "YARA_INSTALL_DIR"
    "YARA_INSTALL_DIR" --> "add_library(libyara INTERFACE)"
    "add_library(libyara INTERFACE)" --> "retdec::deps::libyara"
    "retdec::deps::libyara" --> "target_include_directories(libyara ...)"
    "retdec::deps::libyara" --> "target_link_libraries(libyara ...)"
```
Sources: [deps/capstone/CMakeLists.txt:1-187](), [deps/yara/CMakeLists.txt:1-225]()

### Dependency Usage in RetDec

- **LLVM**: Used for IR generation and optimization. See [7.1] for details.
- **Capstone**: Used for disassembly and instruction translation. See [3.2].
- **YARA**: Used for pattern matching and tool detection. See [7.2], [6.2].
- **YaraMod**: Used for YARA rule parsing and manipulation.
- **Keystone**: Used for assembler support in development tools.
- **GoogleTest**: Used for unit testing.
- **ELFIO, TinyXML2, RapidJSON**: Used for file format parsing and serialization.

Sources: [deps/llvm/CMakeLists.txt:1-260](), [deps/capstone/CMakeLists.txt:1-187](), [deps/yara/CMakeLists.txt:1-225](), [deps/yaramod/CMakeLists.txt:1-144](), [deps/keystone/CMakeLists.txt:1-67](), [deps/googletest/CMakeLists.txt:1-131](), [deps/elfio/CMakeLists.txt:1-37](), [deps/tinyxml2/CMakeLists.txt:1-54](), [deps/rapidjson/CMakeLists.txt:1-43]()

## Enabling and Disabling Dependencies

Dependency enablement is controlled by CMake options in `cmake/options.cmake`. Enabling a component automatically enables its required dependencies.

### Diagram: CMake Option Dependency Resolution

```mermaid
flowchart TD
    "cmake/options.cmake" --> "RETDEC_ENABLE_ALL"
    "cmake/options.cmake" --> "RETDEC_ENABLE_<component>"
    "RETDEC_ENABLE_<component>" --> "RETDEC_ENABLE_<dependency>"
    "RETDEC_ENABLE_ALL" --> "RETDEC_ENABLE_<component>"
    "RETDEC_ENABLE_<dependency>" --> "cond_add_subdirectory(<dep>)"
    "cond_add_subdirectory(<dep>)" --> "deps/<dep>/CMakeLists.txt"
```
Sources: [cmake/options.cmake:1-529]()

Example:

```cmake
set_if_at_least_one_set(RETDEC_ENABLE_LLVM
    RETDEC_ENABLE_AR_EXTRACTOR
    RETDEC_ENABLE_BIN2LLVMIR
    RETDEC_ENABLE_CAPSTONE2LLVMIR
    RETDEC_ENABLE_DEMANGLER
    RETDEC_ENABLE_FILEFORMAT
    RETDEC_ENABLE_LLVM_SUPPORT
    RETDEC_ENABLE_LLVMIR_EMUL
    RETDEC_ENABLE_LLVMIR2HLL
    RETDEC_ENABLE_MACHO_EXTRACTOR
    RETDEC_ENABLE_CPDETECT
    RETDEC_ENABLE_DEBUGFORMAT)
```
Sources: [cmake/options.cmake:459-475]()

## Installation and Integration

After building, dependencies are installed to staging directories and integrated into the RetDec build via CMake interface libraries. This includes setting include directories, library paths, and exporting CMake targets.

### Diagram: Installation and Target Export

```mermaid
flowchart TD
    "Build Dependency" --> "add_library(<dep> INTERFACE)"
    "add_library(<dep> INTERFACE)" --> "target_include_directories(<dep> ...)"
    "add_library(<dep> INTERFACE)" --> "target_link_libraries(<dep> ...)"
    "add_library(<dep> INTERFACE)" --> "install(TARGETS <dep> ...)"
    "add_library(<dep> INTERFACE)" --> "install(EXPORT <dep>-targets ...)"
    "add_library(<dep> INTERFACE)" --> "install(FILES ...)"
```
Sources: [deps/llvm/CMakeLists.txt:172-259](), [deps/capstone/CMakeLists.txt:127-186](), [deps/yara/CMakeLists.txt:158-224]()

Example (Capstone):

```cmake
add_library(capstone INTERFACE)
add_library(retdec::deps::capstone ALIAS capstone)
add_dependencies(capstone capstone-project)

target_include_directories(capstone
    SYSTEM INTERFACE
        $<BUILD_INTERFACE:${source_dir}/arch>
        $<BUILD_INTERFACE:${CAPSTONE_INSTALL_DIR}/include>
        $<INSTALL_INTERFACE:${RETDEC_INSTALL_DEPS_INCLUDE_DIR}>
)

target_link_libraries(capstone INTERFACE
        $<BUILD_INTERFACE:${CAPSTONE_LIB}>
        $<INSTALL_INTERFACE:retdec::deps::capstone-libs>
)
```
Sources: [deps/capstone/CMakeLists.txt:127-142]()

## Dependency Licenses

All third-party dependencies are tracked in `LICENSE-THIRD-PARTY`. This file lists each dependency and its license.

| Dependency         | License                        | Description                  |
|--------------------|-------------------------------|------------------------------|
| Capstone Engine    | BSD 3-Clause                  | Disassembly framework        |
| ELFIO              | MIT                           | ELF file format library      |
| Google Test        | BSD 3-Clause                  | Testing framework            |
| Keystone Engine    | GPLv2 with FOSS exception     | Assembler framework          |
| LLVM               | Apache 2.0 with LLVM exception| Compiler infrastructure      |
| RapidJSON          | MIT                           | JSON parser/generator        |
| TinyXML-2          | zlib                          | XML processing library       |
| YARA               | BSD 3-Clause                  | Pattern matching library     |
| yaramod            | MIT                           | YARA module library          |

Sources: [LICENSE-THIRD-PARTY:1-641]()

## Conclusion

RetDec's dependency management system is designed to provide a consistent, reproducible build environment across different platforms. It uses CMake's ExternalProject functionality to handle the download, configuration, build, and installation of external dependencies. This system supports both remote and local dependencies, making it flexible for development and debugging purposes.

The dependency system also includes mechanisms for enabling or disabling specific components and their dependencies, allowing users to customize their RetDec build based on their needs. Each dependency is properly integrated into the RetDec build system, with clear separation and proper license acknowledgment.

---

# Page: LLVM Integration

# LLVM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deps/capstone/CMakeLists.txt](deps/capstone/CMakeLists.txt)
- [deps/elfio/CMakeLists.txt](deps/elfio/CMakeLists.txt)
- [deps/googletest/CMakeLists.txt](deps/googletest/CMakeLists.txt)
- [deps/keystone/CMakeLists.txt](deps/keystone/CMakeLists.txt)
- [deps/llvm/CMakeLists.txt](deps/llvm/CMakeLists.txt)
- [deps/rapidjson/CMakeLists.txt](deps/rapidjson/CMakeLists.txt)
- [deps/tinyxml2/CMakeLists.txt](deps/tinyxml2/CMakeLists.txt)
- [deps/yaramod/CMakeLists.txt](deps/yaramod/CMakeLists.txt)

</details>



This page documents how RetDec integrates the LLVM (Low Level Virtual Machine) infrastructure as a core dependency. LLVM is used for intermediate representation (IR), code analysis, optimization, and as the basis for high-level code generation in the RetDec decompilation pipeline.

For general information about dependency management, see page [7].

## Role of LLVM in RetDec

LLVM is the central IR framework in RetDec. Its main roles are:

- Providing the IR format for representing disassembled binary code.
- Enabling IR-level optimizations and analyses.
- Supporting the translation from binary to IR and from IR to high-level code.

### Diagram: RetDec Decompilation Pipeline and LLVM Integration

```mermaid
flowchart TD
    subgraph "RetDecDecompilationPipeline"
        BinaryFile["BinaryFile"] --> CapstoneDisasm["CapstoneDisassembler"]
        CapstoneDisasm --> Capstone2LlvmIrTranslator["Capstone2LlvmIrTranslator"]
        Capstone2LlvmIrTranslator --> LLVMIR["LLVMIR"]
        LLVMIR --> LLVMOptimizationPasses["LLVMOptimizationPasses"]
        LLVMOptimizationPasses --> LLVMAnalysisPasses["LLVMAnalysisPasses"]
        LLVMAnalysisPasses --> LLVMIR2HLL["llvmir2hll"]
        LLVMIR2HLL --> HLLCode["HighLevelCode"]
    end

    subgraph "LLVMCodeEntities"
        Capstone2LlvmIrTranslator --> LLVMCore["LLVMCore"]
        LLVMIR --> LLVMBitWriter["LLVMBitWriter"]
        LLVMOptimizationPasses --> LLVMPasses["LLVMPasses"]
        LLVMOptimizationPasses --> LLVMTransformUtils["LLVMTransformUtils"]
        LLVMAnalysisPasses --> LLVMAnalysis["LLVMAnalysis"]
        LLVMAnalysisPasses --> LLVMScalarOpts["LLVMScalarOpts"]
    end
```
Sources: [deps/llvm/CMakeLists.txt:144-166]()

## LLVM Build Configuration

RetDec builds and integrates a custom LLVM toolchain using CMake. The build is managed in [deps/llvm/CMakeLists.txt](). The configuration is designed to minimize build time, reduce binary size, and ensure compatibility with RetDec's requirements.

### Key Build Options

| Option | Value | Description |
|--------|-------|-------------|
| `CMAKE_BUILD_TYPE` | Release | Default build type for performance |
| `LLVM_TARGETS_TO_BUILD` | X86 | Only the X86 target is built |
| `LLVM_ENABLE_RTTI` | ON | Required for RetDec's use of LLVM |
| `LLVM_ENABLE_EH` | ON | Enables exception handling (e.g., `std::bad_alloc`) |
| `LLVM_ENABLE_ASSERTIONS` | YES/NO | Enabled in debug builds only |
| `LLVM_ENABLE_WARNINGS` | NO | Disables warnings from LLVM sources |
| `LLVM_INCLUDE_*` | OFF | Disables tools, utils, runtimes, examples, tests, docs |
| `LLVM_BUILD_*` | OFF | Disables build of unnecessary LLVM parts |
| `LLVM_ENABLE_TERMINFO` | OFF | Avoids linking with tinfo library |
| Compiler | Same as top-level | Ensures ABI compatibility |
| `CMAKE_POSITION_INDEPENDENT_CODE` | Set | Ensures PIC for all targets |

#### Diagram: "LLVM Build Configuration Options"

```mermaid
graph TD
    "BuildSettings"["BuildSettings"] --> "CMAKE_BUILD_TYPE"["CMAKE_BUILD_TYPE:Release"]
    "BuildSettings" --> "LLVM_ENABLE_RTTI"["LLVM_ENABLE_RTTI:ON"]
    "BuildSettings" --> "LLVM_ENABLE_EH"["LLVM_ENABLE_EH:ON"]
    "BuildSettings" --> "LLVM_ENABLE_ASSERTIONS"["LLVM_ENABLE_ASSERTIONS:Conditional"]
    "ComponentSelection"["ComponentSelection"] --> "LLVM_TARGETS_TO_BUILD"["LLVM_TARGETS_TO_BUILD:X86"]
    "ComponentSelection" --> "LLVM_INCLUDE_TOOLS"["LLVM_INCLUDE_TOOLS:OFF"]
    "ComponentSelection" --> "LLVM_INCLUDE_TESTS"["LLVM_INCLUDE_TESTS:OFF"]
    "ComponentSelection" --> "LLVM_INCLUDE_DOCS"["LLVM_INCLUDE_DOCS:OFF"]
    "CompilerSettings"["CompilerSettings"] --> "CMAKE_C_COMPILER_OPTION"["CMAKE_C_COMPILER_OPTION"]
    "CompilerSettings" --> "CMAKE_POSITION_INDEPENDENT_CODE"["CMAKE_POSITION_INDEPENDENT_CODE"]
```
Sources: [deps/llvm/CMakeLists.txt:7-103]()

## LLVM Library Integration

RetDec statically links against a selected set of LLVM libraries. These are specified in the `LLVM_LIB_LIST` variable in [deps/llvm/CMakeLists.txt:144-166](). The libraries are exposed to the rest of the project via a CMake interface target.

### Table: LLVM Libraries Used by RetDec

| Library Name              | Purpose/Role                                 |
|--------------------------|----------------------------------------------|
| LLVMDebugInfoDWARF       | DWARF debug info support                     |
| LLVMBitWriter            | Bitcode writing                              |
| LLVMIRReader             | IR text file reading                         |
| LLVMObject               | Object file support                          |
| LLVMBinaryFormat         | Binary format utilities                      |
| LLVMInstCombine          | Instruction combining optimizations          |
| LLVMSupport              | General support utilities                    |
| LLVMDemangle             | Symbol demangling                            |
| LLVMipo                  | Interprocedural optimizations                |
| LLVMAsmParser            | Assembly parsing                             |
| LLVMBitReader            | Bitcode reading                              |
| LLVMMCParser             | Machine code parsing                         |
| LLVMCodeGen              | Code generation infrastructure               |
| LLVMScalarOpts           | Scalar optimizations                         |
| LLVMTransformUtils       | Transformation utilities                     |
| LLVMAnalysis             | Analysis passes                              |
| LLVMTarget               | Target machine abstraction                   |
| LLVMCore                 | Core IR classes and operations               |
| LLVMMC                   | Machine code abstraction                     |
| LLVMPasses               | Pass management                              |

#### Diagram: "LLVM Libraries and CMake Target Integration"

```mermaid
graph TD
    "retdec::deps::llvm"["retdec::deps::llvm (CMake target)"] --> "LLVMDebugInfoDWARF"["LLVMDebugInfoDWARF"]
    "retdec::deps::llvm" --> "LLVMBitWriter"
    "retdec::deps::llvm" --> "LLVMIRReader"
    "retdec::deps::llvm" --> "LLVMObject"
    "retdec::deps::llvm" --> "LLVMBinaryFormat"
    "retdec::deps::llvm" --> "LLVMInstCombine"
    "retdec::deps::llvm" --> "LLVMSupport"
    "retdec::deps::llvm" --> "LLVMDemangle"
    "retdec::deps::llvm" --> "LLVMipo"
    "retdec::deps::llvm" --> "LLVMAsmParser"
    "retdec::deps::llvm" --> "LLVMBitReader"
    "retdec::deps::llvm" --> "LLVMMCParser"
    "retdec::deps::llvm" --> "LLVMCodeGen"
    "retdec::deps::llvm" --> "LLVMScalarOpts"
    "retdec::deps::llvm" --> "LLVMTransformUtils"
    "retdec::deps::llvm" --> "LLVMAnalysis"
    "retdec::deps::llvm" --> "LLVMTarget"
    "retdec::deps::llvm" --> "LLVMCore"
    "retdec::deps::llvm" --> "LLVMMC"
    "retdec::deps::llvm" --> "LLVMPasses"
```
Sources: [deps/llvm/CMakeLists.txt:144-166]()

## Build Process and Source Management

LLVM is integrated into RetDec using CMake's `ExternalProject_Add` mechanism. The build process supports both remote and local LLVM sources.

- **Remote build**: By default, a specific LLVM revision is downloaded and built.
- **Local build**: If `LLVM_LOCAL_DIR` is set, a local LLVM source directory is used.

The build process is defined in [deps/llvm/CMakeLists.txt:29-38]() and [deps/llvm/CMakeLists.txt:40-132](). The process includes configuration, build, and installation steps, and ensures that the correct libraries and headers are available for RetDec.

#### Diagram: "LLVM Build Source Selection and Integration"

```mermaid
flowchart TD
    "StartBuild"["StartLLVMBuild"] --> "CheckLLVM_LOCAL_DIR"{"LLVM_LOCAL_DIR set?"}
    "CheckLLVM_LOCAL_DIR" -- "Yes" --> "UseLocalLLVM"["UseLocalLLVMSource"]
    "CheckLLVM_LOCAL_DIR" -- "No" --> "DownloadLLVM"["DownloadLLVMFromURL"]
    "UseLocalLLVM" --> "ConfigureLLVMBuild"["ConfigureLLVMBuild"]
    "DownloadLLVM" --> "ConfigureLLVMBuild"
    "ConfigureLLVMBuild" --> "BuildLLVM"["BuildLLVM"]
    "BuildLLVM" --> "InstallLLVM"["InstallLLVM"]
    "InstallLLVM" --> "CreateCMakeTarget"["CreateCMakeTarget(llvm)"]
    "CreateCMakeTarget" --> "LinkLibraries"["LinkLibraries"]
    "LinkLibraries" --> "InstallWithRetDec"["InstallWithRetDec"]
```
Sources: [deps/llvm/CMakeLists.txt:29-38](), [deps/llvm/CMakeLists.txt:40-132]()

## CMake Target Integration

RetDec exposes LLVM as a CMake interface target named `llvm`, with an alias `retdec::deps::llvm`. This target is defined in [deps/llvm/CMakeLists.txt:172-222](). The target:

- Adds the correct include directories for LLVM headers (both build and install interfaces).
- Links all required LLVM static libraries.
- Sets up dependencies to ensure LLVM is built before dependent targets.
- Handles platform-specific linkage (e.g., zlib, dlopen, execinfo).

### Diagram: "CMake Target and RetDec Component Linkage"

```mermaid
graph TD
    "llvm"["llvm (CMake interface target)"] --> "retdec::deps::llvm"["retdec::deps::llvm (alias)"]
    "llvm" --> "target_include_directories"
    "llvm" --> "target_link_libraries"
    "llvm" --> "add_dependencies"
    "llvm" --> "platform_specific_linkage"
    "RetDecComponent"["RetDecComponent"] --> "retdec::deps::llvm"
```
Sources: [deps/llvm/CMakeLists.txt:172-222]()

## Installation and Packaging

The build system installs LLVM components in a way that avoids conflicts with system LLVM installations:

- **Static libraries**: Installed with a `retdec-` prefix in the library directory.
- **Headers**: Installed to the RetDec dependency include directory.
- **CMake targets and config files**: Exported for downstream use.

This ensures that all RetDec components use the correct LLVM version and that the installation is self-contained.

### Diagram: "LLVM Installation and Packaging Workflow"

```mermaid
flowchart TD
    "InstallLLVMHeaders"["InstallLLVMHeaders"] --> "RETDEC_INSTALL_DEPS_INCLUDE_DIR"["RETDEC_INSTALL_DEPS_INCLUDE_DIR"]
    "InstallLLVMLibs"["InstallLLVMLibs"] --> "RenameWithRetdecPrefix"["RenameWithRetdecPrefix"]
    "RenameWithRetdecPrefix" --> "RETDEC_INSTALL_LIB_DIR"["RETDEC_INSTALL_LIB_DIR"]
    "ExportCMakeTarget"["ExportCMakeTarget"] --> "RETDEC_INSTALL_CMAKE_DIR"["RETDEC_INSTALL_CMAKE_DIR"]
    "InstallCMakeConfig"["InstallCMakeConfig"] --> "RETDEC_INSTALL_CMAKE_DIR"
```
Sources: [deps/llvm/CMakeLists.txt:192-198](), [deps/llvm/CMakeLists.txt:225-259]()

## LLVM in the Decompilation Pipeline

LLVM is used at several stages in the RetDec decompilation pipeline:

- **Instruction translation**: `Capstone2LlvmIrTranslator` converts disassembled instructions to LLVM IR.
- **IR optimization**: LLVM passes are applied to the IR.
- **Analysis**: LLVM analysis passes extract information from the IR.
- **High-level code generation**: The IR is used as input for the high-level language writer.

### Diagram: "Pipeline Code Entities and LLVM Integration"

```mermaid
flowchart TD
    "retdec::bin2llvmir"["bin2llvmir"] --> "Capstone2LlvmIrTranslator"
    "Capstone2LlvmIrTranslator" --> "LLVMIR"
    "LLVMIR" --> "LLVMOptimizationPasses"
    "LLVMOptimizationPasses" --> "LLVMAnalysisPasses"
    "LLVMAnalysisPasses" --> "llvmir2hll"
    "llvmir2hll" --> "HLLWriter"
```
Sources: [deps/llvm/CMakeLists.txt:144-166]()

## Platform-Specific Considerations

RetDec's LLVM integration includes platform-specific configurations to ensure proper functionality across different operating systems:

### Unix/Linux
- Links with zlib, dlopen libraries
- On BSD systems, additionally links with execinfo

### Windows with MSVC
- Configures runtime libraries appropriately
- Handles proper installation paths

### MinGW
- Links with zlib

These platform-specific adjustments ensure that LLVM works correctly in RetDec across different operating system environments.

Sources: [deps/llvm/CMakeLists.txt:209-222]()

---

# Page: YARA Integration

# YARA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-THIRD-PARTY](LICENSE-THIRD-PARTY)
- [cmake/GetGitRevisionDescription.cmake](cmake/GetGitRevisionDescription.cmake)
- [cmake/GetGitRevisionDescription.cmake.in](cmake/GetGitRevisionDescription.cmake.in)
- [cmake/options.cmake](cmake/options.cmake)
- [deps/CMakeLists.txt](deps/CMakeLists.txt)
- [deps/capstone/retdec-system-capstone-config.cmake](deps/capstone/retdec-system-capstone-config.cmake)
- [deps/yara/CMakeLists.txt](deps/yara/CMakeLists.txt)

</details>



This page documents the integration of the YARA pattern matching engine within RetDec, focusing on build system configuration, dependency management, and the relationships between YARA and other RetDec components. For details on how YARA is used for tool detection, see page [6.2].

## 1. YARA in RetDec: Purpose and Usage

YARA is an open-source pattern matching engine used in RetDec for:

- Compiler and packer detection
- Code signature matching
- Static code analysis

RetDec integrates the YARA C library (`libyara`) and exposes its functionality to C++ code via the `yaracpp` wrapper. YARA rules are used to identify compilers, packers, and code patterns in analyzed binaries.

**Key Roles of YARA in RetDec:**

| Functionality                | Description                                                      |
|------------------------------|------------------------------------------------------------------|
| Compiler/Packer Detection    | Identifies toolchains and packers used to build binaries         |
| Signature Matching           | Recognizes known code patterns and library functions             |
| Static Code Analysis         | Detects obfuscation, vulnerabilities, and code characteristics   |

Sources: [deps/yara/CMakeLists.txt:1-225](), [deps/CMakeLists.txt:26]()

## 2. Integration Architecture and Code Entities

YARA is a core dependency in RetDec, interfacing with several subsystems for pattern-based detection and analysis.

### YARA Integration: System and Code Entities

```mermaid
%% Diagram: YARA Integration and Code Entities
graph TD
    subgraph "RetDec::Analysis"
        "src/cpdetect"["cpdetect (src/cpdetect)"]
        "src/fileinfo"["fileinfo (src/fileinfo)"]
        "src/stacofin"["stacofin (src/stacofin)"]
    end

    subgraph "YARA Layer"
        "deps/yara/libyara"["libyara (deps/yara/libyara)"]
        "yaracpp"["yaracpp (src/yaracpp)"]
        "yarac"["yarac (deps/yara/yarac)"]
        "YARA Rules"["YARA rules (*.yar)"]
    end

    "cpdetect (src/cpdetect)" --> "yaracpp (src/yaracpp)"
    "fileinfo (src/fileinfo)" --> "cpdetect (src/cpdetect)"
    "stacofin (src/stacofin)" --> "yaracpp (src/yaracpp)"
    "yaracpp (src/yaracpp)" --> "libyara (deps/yara/libyara)"
    "yarac (deps/yara/yarac)" --> "YARA rules (*.yar)"
    "libyara (deps/yara/libyara)" --> "yarac (deps/yara/yarac)"
```
Sources: [deps/yara/CMakeLists.txt:1-225](), [cmake/options.cmake:379-528]()

### YARA Rule Compilation and Usage Flow

```mermaid
%% Diagram: YARA Rule Compilation and Usage Flow
flowchart TD
    "YARA rules (*.yar)" --> "yarac (deps/yara/yarac)"
    "yarac (deps/yara/yarac)" --> "Compiled YARA rules"
    "Compiled YARA rules" --> "libyara (deps/yara/libyara)"
    "libyara (deps/yara/libyara)" --> "yaracpp (src/yaracpp)"
    "yaracpp (src/yaracpp)" --> "cpdetect (src/cpdetect)"
    "yaracpp (src/yaracpp)" --> "stacofin (src/stacofin)"
```
Sources: [deps/yara/CMakeLists.txt:220-224](), [deps/yara/CMakeLists.txt:158-172]()

YARA is essential for the tool identification and static code analysis systems, providing pattern-matching capabilities to components such as `cpdetect` and `stacofin`.

Sources: [deps/yara/CMakeLists.txt:1-225](), [cmake/options.cmake:495-496]()

## 3. Build System Integration

YARA is integrated into RetDec's build system using CMake, with support for multiple platforms and build configurations.

### 3.1 CMake Options and Configuration

The following CMake options control YARA integration:

| Option                   | Description                                                        |
|--------------------------|--------------------------------------------------------------------|
| `YARA_LOCAL_DIR`         | Path to a local YARA source directory (optional)                   |
| `YARA_MAKE_PROGRAM`      | Path to the make tool for building YARA                            |
| `RETDEC_COMPILE_YARA`    | If ON, compiles YARA rules at install time (default: ON)           |

YARA is configured with these build arguments:

```
--prefix=${YARA_INSTALL_DIR}
--with-pic
--enable-dotnet
--enable-macho
--disable-shared
--without-crypto
```

This configuration ensures a static build of YARA with .NET and Mach-O support, and disables shared libraries and crypto.

Sources: [deps/yara/CMakeLists.txt:68-79](), [cmake/options.cmake:7]()

### 3.2 Platform-Specific Build Logic

RetDec's YARA integration includes platform-specific logic:

- **MSVC (Windows):** Library names are suffixed with `32` or `64` based on architecture. Build uses Visual Studio solution files.
- **Non-MSVC (Linux/macOS):** Uses GNU Make. On macOS, the SDK path is set using `xcrun` to avoid build issues.
- **Build commands and output paths** are adjusted per platform to ensure correct library and binary placement.

Sources: [deps/yara/CMakeLists.txt:19-52](), [deps/yara/CMakeLists.txt:55-62]()

## 4. Dependency Relationships and CMake Flags

YARA is a transitive dependency for several RetDec components. The build system uses CMake flags to manage these relationships.

### 4.1 Dependency Graph (Code Entities)

```mermaid
%% Diagram: YARA Dependency Graph in CMake and Code
flowchart TD
    "RETDEC_ENABLE_YARA" --> "deps/yara"
    "RETDEC_ENABLE_YARACPP" --> "RETDEC_ENABLE_YARA"
    "RETDEC_ENABLE_CPDETECT" --> "RETDEC_ENABLE_YARACPP"
    "RETDEC_ENABLE_FILEINFO" --> "RETDEC_ENABLE_CPDETECT"
    "RETDEC_ENABLE_STACOFIN" --> "RETDEC_ENABLE_YARACPP"
    "RETDEC_ENABLE_SUPPORT_YARA_SIGNSRCH" --> "RETDEC_ENABLE_RETDEC"
    "RETDEC_ENABLE_SUPPORT_YARA_SIGNSRCH" --> "RETDEC_ENABLE_FILEINFO"
    "RETDEC_ENABLE_SUPPORT_YARA_TOOLS" --> "RETDEC_ENABLE_RETDEC"
    "RETDEC_ENABLE_SUPPORT_YARA_TOOLS" --> "RETDEC_ENABLE_CPDETECT"
    "RETDEC_ENABLE_SUPPORT_YARA_TOOLS" --> "RETDEC_ENABLE_FILEINFO"
    "RETDEC_ENABLE_SUPPORT_YARA_STATIC_CODE" --> "RETDEC_ENABLE_RETDEC"
```
Sources: [cmake/options.cmake:379-528]()

### 4.2 CMake Dependency Flags

| Flag                                 | Enabled When                                                                 |
|---------------------------------------|------------------------------------------------------------------------------|
| `RETDEC_ENABLE_YARA`                  | `RETDEC_ENABLE_YARACPP` is enabled                                           |
| `RETDEC_ENABLE_YARACPP`               | Any of: `RETDEC_ENABLE_ALL`, `RETDEC_ENABLE_CPDETECT`, `RETDEC_ENABLE_FILEINFO`, `RETDEC_ENABLE_STACOFIN` |
| `RETDEC_ENABLE_SUPPORT_YARA_SIGNSRCH` | Any of: `RETDEC_ENABLE_RETDEC`, `RETDEC_ENABLE_FILEINFO`                     |
| `RETDEC_ENABLE_SUPPORT_YARA_TOOLS`    | Any of: `RETDEC_ENABLE_RETDEC`, `RETDEC_ENABLE_CPDETECT`, `RETDEC_ENABLE_FILEINFO` |
| `RETDEC_ENABLE_SUPPORT_YARA_STATIC_CODE` | `RETDEC_ENABLE_RETDEC`                                                      |

Sources: [cmake/options.cmake:379-528]()

## 5. Installation and CMake Targets

YARA components are installed as part of the RetDec installation process.

### 5.1 Installed Artifacts

| Installed File/Target         | Description                                      |
|------------------------------|--------------------------------------------------|
| `libretdec-yara.a`           | Static library (renamed from `libyara`)          |
| YARA header files            | For development and integration                  |
| `retdec-yarac`               | YARA rule compiler tool (renamed from `yarac`)   |

Sources: [deps/yara/CMakeLists.txt:177-223]()

### 5.2 CMake Targets

RetDec defines and exports the following CMake targets for YARA:

| Target Name                      | Type         | Purpose                                      |
|----------------------------------|--------------|----------------------------------------------|
| `libyara`                        | INTERFACE    | Main interface target for YARA                |
| `retdec::deps::libyara`          | ALIAS        | Alias for `libyara`                           |
| `retdec::deps::libyara-libs`     | INTERFACE    | Target for installed libraries                |

These targets ensure correct include directories and linkage for both build and install environments.

Sources: [deps/yara/CMakeLists.txt:158-172](), [deps/yara/CMakeLists.txt:190-198]()

## 6. Usage in RetDec Components

YARA is used in the following RetDec subsystems:

| Subsystem         | Usage of YARA Rules                                              |
|-------------------|------------------------------------------------------------------|
| `cpdetect`        | Compiler and packer detection                                    |
| `stacofin`        | Static code pattern recognition                                  |
| `fileinfo`        | Aggregates detection results for reporting                       |

YARA rules are used to identify toolchains, known code patterns, and to assist in static analysis of binaries.

Sources: [cmake/options.cmake:518-528]()

## 7. YARA Rule Compilation

If `RETDEC_COMPILE_YARA` is enabled (default: ON), YARA rules are compiled at install time using the `retdec-yarac` tool. This reduces runtime overhead and allows users to pre-compile custom rules.

| Tool              | Purpose                                 |
|-------------------|-----------------------------------------|
| `retdec-yarac`    | Compiles YARA rules for use in RetDec   |

Sources: [deps/yara/CMakeLists.txt:220-224](), [cmake/options.cmake:7]()

## 8. License Information

YARA is distributed under a BSD-style license, which is compatible with RetDec's MIT license:

```
Copyright (c) 2007-2016. The YARA Authors. All Rights Reserved.

Redistribution and use in source and binary forms, with or without modification,
are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
this list of conditions and the following disclaimer in the documentation and/or
other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its contributors
may be used to endorse or promote products derived from this software without
specific prior written permission.
```

Sources: [LICENSE-THIRD-PARTY:615-643]()

---

# Page: Python Scripts

# Python Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/retdec-archive-decompiler.py](scripts/retdec-archive-decompiler.py)
- [scripts/retdec-fileinfo.py](scripts/retdec-fileinfo.py)
- [scripts/retdec-signature-from-library-creator.py](scripts/retdec-signature-from-library-creator.py)
- [scripts/retdec-tests-runner.py](scripts/retdec-tests-runner.py)
- [scripts/retdec-unpacker.py](scripts/retdec-unpacker.py)
- [scripts/retdec-utils.py](scripts/retdec-utils.py)

</details>



This page documents the Python utility scripts included in the RetDec decompiler system. These scripts act as high-level wrappers and orchestration tools for core RetDec C++ components, providing a consistent command-line interface for tasks such as unpacking binaries, analyzing archives, generating signatures, and running tests. For information about type extraction scripts, see page [8.2].

## System Overview: Python Script Integration

RetDec's Python scripts are located in the `scripts/` directory and are designed to provide cross-platform, user-friendly access to the main C++ tools. They standardize command-line argument parsing, error handling, and environment validation, and often add features such as output formatting or multi-tool orchestration.

### Diagram: Python Script System and Code Entities

```mermaid
flowchart TB
    "User" --> "scripts/retdec-fileinfo.py"
    "User" --> "scripts/retdec-unpacker.py"
    "User" --> "scripts/retdec-archive-decompiler.py"
    "User" --> "scripts/retdec-signature-from-library-creator.py"
    "User" --> "scripts/retdec-tests-runner.py"

    "scripts/retdec-fileinfo.py" --> "retdec-fileinfo (C++)"
    "scripts/retdec-fileinfo.py" --> "scripts/retdec-archive-decompiler.py"
    "scripts/retdec-archive-decompiler.py" --> "retdec-decompiler (C++)"
    "scripts/retdec-archive-decompiler.py" --> "retdec-ar-extractor (C++)"
    "scripts/retdec-unpacker.py" --> "retdec-unpacker (C++)"
    "scripts/retdec-unpacker.py" --> "upx"
    "scripts/retdec-signature-from-library-creator.py" --> "retdec-ar-extractor (C++)"
    "scripts/retdec-signature-from-library-creator.py" --> "retdec-bin2pat (C++)"
    "scripts/retdec-signature-from-library-creator.py" --> "retdec-pat2yara (C++)"
    "scripts/retdec-tests-runner.py" --> "Unit Test Binaries"
    "scripts/retdec-fileinfo.py" --> "retdec-utils.py"
    "scripts/retdec-unpacker.py" --> "retdec-utils.py"
    "scripts/retdec-archive-decompiler.py" --> "retdec-utils.py"
    "scripts/retdec-signature-from-library-creator.py" --> "retdec-utils.py"
    "scripts/retdec-tests-runner.py" --> "retdec-utils.py"
```
Sources: [scripts/retdec-utils.py](), [scripts/retdec-unpacker.py](), [scripts/retdec-tests-runner.py](), [scripts/retdec-archive-decompiler.py](), [scripts/retdec-signature-from-library-creator.py](), [scripts/retdec-fileinfo.py]()

## Core Utility Module: `retdec-utils.py`

The `retdec-utils.py` module is the foundational utility library for all Python scripts in RetDec. It provides:

- Cross-platform command execution with timeouts and memory tracking
- Platform detection and process management
- Standardized error and warning reporting
- File and archive handling helpers

### Diagram: Main Classes and Functions in `retdec-utils.py`

```mermaid
classDiagram
    class "CmdRunner" {
        +run_cmd(cmd, ...)
        +run_measured_cmd(cmd, ...)
        -_run_cmd(cmd, ...)
        -_start(cmd, ...)
        -_strip_shell_colors(text)
        -_get_memory_from_measured_output(output)
        -_get_clean_output_from_measured_output(output)
    }
    class "_LinuxProcess" {
        +kill()
    }
    class "_WindowsProcess" {
        +kill()
    }
    class "Unbuffered" {
        +write(data)
        +writelines(datas)
        +__getattr__(attr)
    }
    CmdRunner --> _LinuxProcess : "uses on Linux"
    CmdRunner --> _WindowsProcess : "uses on Windows"
```

Sources: [scripts/retdec-utils.py:32-197](), [scripts/retdec-utils.py:226-276](), [scripts/retdec-utils.py:279-346]()

### Table: Notable Utility Functions

| Function | Description |
|----------|-------------|
| `CmdRunner.run_cmd()` | Run an external command with options for input, timeout, output buffering, and error handling |
| `CmdRunner.run_measured_cmd()` | Run a command and measure its memory and time usage |
| `check_python_version()` | Ensure Python 3.4+ is used |
| `ensure_script_is_being_run_from_installed_retdec()` | Enforce running from an installed RetDec, not from source tree |
| `tool_exists(tool_name)` | Check if a tool is available in the system PATH |
| `remove_file_forced(file)` | Remove a file, ignoring if it does not exist |
| `is_windows()` | Detect if running on Windows |
| `print_error()`, `print_error_and_die()`, `print_warning()` | Standardized error and warning output |
| `has_archive_signature()`, `has_thin_archive_signature()`, `is_valid_archive()` | Archive file signature and validity checks |
| `archive_object_count()`, `archive_list_content()`, `archive_list_numbered_content()`, `archive_list_numbered_content_json()` | Archive content listing and counting |
| `archive_get_by_name()`, `archive_get_by_index()` | Extract files from archives by name or index |
| `is_macho_archive()` | Check for Mach-O universal binary archives |

Sources: [scripts/retdec-utils.py:299-441]()

## File Analysis Wrapper: `retdec-fileinfo.py`

The `retdec-fileinfo.py` script is a Python wrapper for the `retdec-fileinfo` C++ tool. It adds:

- Automatic detection and handling of archive files (`.a`, `.lib`)
- Integration of external YARA pattern databases for enhanced crypto detection
- Support for JSON output and forwarding of arguments

### Diagram: Fileinfo Script Logic and Code Entities

```mermaid
flowchart TD
    "Input File" --> "scripts/retdec-fileinfo.py"
    "scripts/retdec-fileinfo.py" -- "has_archive_signature()" --> "scripts/retdec-archive-decompiler.py"
    "scripts/retdec-fileinfo.py" -- "else" --> "retdec-fileinfo (C++)"
    "retdec-fileinfo (C++)" --> "YARA Patterns"
    "scripts/retdec-archive-decompiler.py" --> "Archive Contents"
    "retdec-fileinfo (C++)" --> "File Information"
```

Key features:
- Uses `has_archive_signature()` from `retdec-utils.py` to detect archives
- Delegates archive listing to `retdec-archive-decompiler.py` with `--list`
- Adds external YARA pattern files for crypto detection
- Supports both plain text and JSON output

Sources: [scripts/retdec-fileinfo.py:39-104](), [scripts/retdec-utils.py:348-355]()

## Archive Decompiler: `retdec-archive-decompiler.py`

The `retdec-archive-decompiler.py` script provides high-level orchestration for static library (archive) analysis and decompilation. It can:

- List the contents of an archive in plain text or JSON
- Decompile all object files within an archive, invoking `retdec-decompiler` for each

### Diagram: Archive Decompiler Script Flow

```mermaid
flowchart TD
    "Input Archive" --> "scripts/retdec-archive-decompiler.py"
    "scripts/retdec-archive-decompiler.py" --> "is_macho_archive()"
    "is_macho_archive()" -- "True" --> "retdec-macho-extractor"
    "retdec-macho-extractor" --> "Extracted Archive"
    "is_macho_archive()" -- "False" --> "has_thin_archive_signature()"
    "has_thin_archive_signature()" -- "True" --> "Error: Thin Archive"
    "has_thin_archive_signature()" -- "False" --> "is_valid_archive()"
    "is_valid_archive()" -- "False" --> "Error: Invalid Archive"
    "is_valid_archive()" -- "True" --> "List Mode?"
    "List Mode?" -- "Yes" --> "archive_list_numbered_content() / archive_list_numbered_content_json()"
    "List Mode?" -- "No" --> "Decompile All"
    "Decompile All" --> "retdec-decompiler (C++)"
```

Features:
- Handles Mach-O universal binaries via `retdec-macho-extractor`
- Rejects thin archives and invalid archives
- Lists archive contents or decompiles each object file, with per-file logging

Sources: [scripts/retdec-archive-decompiler.py:23-172](), [scripts/retdec-archive-decompiler.py:172-214](), [scripts/retdec-utils.py:433-440]()

## Binary Unpacker: `retdec-unpacker.py`

The `retdec-unpacker.py` script is a wrapper for unpacking packed executables. It attempts to unpack using:

1. UPX (if available)
2. RetDec's generic unpacker

It provides detailed exit codes to indicate the result and supports memory limit options.

### Diagram: Unpacker Script Logic

```mermaid
flowchart TD
    "Packed Binary" --> "scripts/retdec-unpacker.py"
    "scripts/retdec-unpacker.py" --> "tool_exists('upx')"
    "tool_exists('upx')" -- "True" --> "UPX Unpacker"
    "UPX Unpacker" --> "UPX Success?"
    "UPX Success?" -- "Yes" --> "Unpacked Output"
    "UPX Success?" -- "No" --> "Generic Unpacker"
    "tool_exists('upx')" -- "False" --> "Generic Unpacker"
    "Generic Unpacker" --> "Generic Success?"
    "Generic Success?" -- "Yes" --> "Unpacked Output"
    "Generic Success?" -- "No" --> "Return Exit Code"
```

Features:
- Tries UPX first, then generic unpacker
- Supports extended exit codes for detailed status
- Allows memory usage limits for unpacking

Sources: [scripts/retdec-unpacker.py:38-104](), [scripts/retdec-unpacker.py:129-207](), [scripts/retdec-utils.py:316-317]()

## Signature Generator: `retdec-signature-from-library-creator.py`

The `retdec-signature-from-library-creator.py` script automates the process of generating YARA rules from static libraries. This is used for library code recognition in binaries.

### Diagram: Signature Generation Workflow

```mermaid
flowchart TD
    "Input Libraries" --> "scripts/retdec-signature-from-library-creator.py"
    "scripts/retdec-signature-from-library-creator.py" --> "retdec-ar-extractor (C++)"
    "retdec-ar-extractor (C++)" --> "Object Files"
    "Object Files" --> "retdec-bin2pat (C++)"
    "retdec-bin2pat (C++)" --> "Pattern Files (.pat)"
    "Pattern Files (.pat)" --> "bin2pat_only?"
    "bin2pat_only?" -- "Yes" --> "Output .pat Files"
    "bin2pat_only?" -- "No" --> "retdec-pat2yara (C++)"
    "retdec-pat2yara (C++)" --> "YARA Rules File"
```

Features:
- Extracts objects from archives, generates `.pat` pattern files, and produces YARA rules
- Supports options for cleanup, minimum pattern size, ignoring NOPs, and logging

Sources: [scripts/retdec-signature-from-library-creator.py:26-170]()

## Unit Test Runner: `retdec-tests-runner.py`

The `retdec-tests-runner.py` script discovers and runs all installed RetDec unit test binaries, providing standardized output and error handling.

### Diagram: Test Runner Script Flow

```mermaid
flowchart TD
    "scripts/retdec-tests-runner.py" --> "unit_tests_in_dir()"
    "unit_tests_in_dir()" --> "List of Unit Test Binaries"
    "List of Unit Test Binaries" --> "CmdRunner.run_cmd()"
    "CmdRunner.run_cmd()" --> "Test Output"
    "Test Output" --> "print_output()"
    "print_output()" --> "Colorama?"
    "Colorama?" -- "Yes" --> "Colorized Output"
    "Colorama?" -- "No" --> "Plain Output"
    "Colorized Output" --> "Result"
    "Plain Output" --> "Result"
    "Result" --> "Exit Code"
```

Features:
- Finds all test binaries matching `retdec-tests-*`
- Runs each test, parses and colorizes output if possible
- Returns nonzero exit code if any test fails

Sources: [scripts/retdec-tests-runner.py:43-121]()

## Python Script Execution Model

All RetDec Python scripts follow a standardized execution pattern:

### Diagram: Python Script Execution Sequence

```mermaid
flowchart TD
    "User" --> "import retdec-utils"
    "import retdec-utils" --> "check_python_version()"
    "check_python_version()" --> "ensure_script_is_being_run_from_installed_retdec()"
    "ensure_script_is_being_run_from_installed_retdec()" --> "parse_args()"
    "parse_args()" --> "Initialize Main Class"
    "Initialize Main Class" --> "Validate Arguments"
    "Validate Arguments" -- "Invalid" --> "print_error_and_die()"
    "Validate Arguments" -- "Valid" --> "Main Functionality"
    "Main Functionality" --> "Return Result Code"
```

This model ensures:
- Consistent environment and version checks
- Uniform argument parsing and validation
- Centralized error handling and reporting
- Clear separation between setup and main logic

Sources: [scripts/retdec-utils.py:299-313](), [scripts/retdec-unpacker.py:38-65](), [scripts/retdec-archive-decompiler.py:23-56](), [scripts/retdec-signature-from-library-creator.py:26-65](), [scripts/retdec-fileinfo.py:38-54]()

## Integration with RetDec's C++ Components

The Python scripts serve as wrappers around RetDec's core C++ components, providing a more convenient interface for common tasks. Each script communicates with its C++ counterpart through subprocess calls, managed by the `CmdRunner` class from `retdec-utils.py`.

| Python Script | Primary C++ Component | Purpose |
|---------------|------------------------|---------|
| `retdec-fileinfo.py` | `retdec-fileinfo` | File analysis and metadata extraction |
| `retdec-unpacker.py` | `retdec-unpacker` | Binary unpacking |
| `retdec-archive-decompiler.py` | `retdec-decompiler`, `retdec-ar-extractor` | Archive handling and decompilation |
| `retdec-signature-from-library-creator.py` | `retdec-bin2pat`, `retdec-pat2yara`, `retdec-ar-extractor` | Signature generation |

These integrations enable users to access RetDec's functionality through a consistent Python interface, while the heavy computational work is performed by the optimized C++ components.

Sources: [scripts/retdec-utils.py:32-125](), [scripts/retdec-fileinfo.py:27-29](), [scripts/retdec-unpacker.py:36](), [scripts/retdec-archive-decompiler.py:20-21](), [scripts/retdec-signature-from-library-creator.py:22-24]()

---

# Page: Type Extraction

# Type Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/type_extractor/gen_cstdlib_and_linux_jsons.sh](scripts/type_extractor/gen_cstdlib_and_linux_jsons.sh)
- [scripts/type_extractor/gen_windows_and_windrivers_jsons.sh](scripts/type_extractor/gen_windows_and_windrivers_jsons.sh)

</details>



## Purpose

The Type Extraction system in RetDec is a set of utilities for extracting type information from C and C++ header files and serializing it into JSON files. These JSON files are used by the decompiler to improve the accuracy of type recovery, variable representation, and function signatures during binary analysis.

This page documents the scripts and workflow for extracting type information from:

- C standard library headers
- Linux system headers
- Windows SDK headers
- Windows Driver Kit (WDK) headers

Sources: [scripts/type_extractor/gen_cstdlib_and_linux_jsons.sh:1-246](), [scripts/type_extractor/gen_windows_and_windrivers_jsons.sh:1-238]()

## System Overview

The Type Extraction system is composed of shell scripts and Python utilities. The shell scripts (`gen_cstdlib_and_linux_jsons.sh`, `gen_windows_and_windrivers_jsons.sh`) coordinate the extraction and merging process. The Python scripts (`extract_types.py`, `merge_jsons.py`) perform the actual parsing of header files and merging of JSON outputs.

### System Data Flow

```mermaid
flowchart TD
    subgraph "InputHeaderFiles"
        CSTD["C Standard Library Headers"]
        LINUX["Linux System Headers"]
        WINSDK["Windows SDK Headers"]
        WDK["Windows Driver Kit Headers"]
    end

    subgraph "TypeExtractionScripts"
        GENLINUX["gen_cstdlib_and_linux_jsons.sh"]
        GENWIN["gen_windows_and_windrivers_jsons.sh"]
        EXTRACT["extract_types.py"]
        MERGE["merge_jsons.py"]
    end

    subgraph "OutputJSONs"
        CSTDLIB_JSON["cstdlib.json"]
        LINUX_JSON["linux.json"]
        WIN_JSON["windows.json"]
        WDK_JSON["windrivers.json"]
    end

    CSTD --> GENLINUX
    LINUX --> GENLINUX
    WINSDK --> GENWIN
    WDK --> GENWIN

    GENLINUX --> EXTRACT
    GENWIN --> EXTRACT

    EXTRACT --> MERGE

    MERGE --> CSTDLIB_JSON
    MERGE --> LINUX_JSON
    MERGE --> WIN_JSON
    MERGE --> WDK_JSON
```

Sources: [scripts/type_extractor/gen_cstdlib_and_linux_jsons.sh:1-246](), [scripts/type_extractor/gen_windows_and_windrivers_jsons.sh:1-238]()

## Extraction Scripts

There are two main shell scripts for type extraction:

| Script Name                                 | Purpose                                                      |
|----------------------------------------------|--------------------------------------------------------------|
| `gen_cstdlib_and_linux_jsons.sh`             | Extracts types from C standard library and Linux headers     |
| `gen_windows_and_windrivers_jsons.sh`        | Extracts types from Windows SDK and Windows Driver Kit       |

Both scripts invoke the following Python utilities:

- `extract_types.py`: Parses header files and generates per-header JSON files with type information.
- `merge_jsons.py`: Merges multiple JSON files into a single consolidated JSON file.

### Script Execution Flow

```mermaid
sequenceDiagram
    participant "ShellScript" as "Shell Script"
    participant "extract_types.py" as "extract_types.py"
    participant "merge_jsons.py" as "merge_jsons.py"
    participant "HeaderFiles" as "Header Files"
    participant "JSONs" as "JSON Files"

    ShellScript->>HeaderFiles: Identify header paths, set filters
    ShellScript->>ShellScript: Create output directories

    loop For each header group
        ShellScript->>extract_types.py: Extract types from headers
        extract_types.py->>HeaderFiles: Parse headers
        extract_types.py->>JSONs: Output per-header JSONs
    end

    ShellScript->>merge_jsons.py: Merge JSONs
    merge_jsons.py->>JSONs: Read and merge JSONs
    merge_jsons.py->>JSONs: Output consolidated JSON
    ShellScript->>ShellScript: Optional cleanup
```

Sources: [scripts/type_extractor/gen_cstdlib_and_linux_jsons.sh:86-246](), [scripts/type_extractor/gen_windows_and_windrivers_jsons.sh:17-238]()

## Header Sources and Processing

### C Standard Library Headers

The script processes the following standard C library headers, as defined in the `CSTDLIB_HEADERS` array:

| Header File      | Header File      | Header File      | Header File      |
|------------------|------------------|------------------|------------------|
| assert.h         | complex.h        | ctype.h          | errno.h          |
| fenv.h           | float.h          | inttypes.h       | iso646.h         |
| limits.h         | locale.h         | math.h           | setjmp.h         |
| signal.h         | stdalign.h       | stdarg.h         | stdatomic.h      |
| stdbool.h        | stddef.h         | stdint.h         | stdio.h          |
| stdlib.h         | stdnoreturn.h    | string.h         | tgmath.h         |
| threads.h        | time.h           | uchar.h          | wchar.h          |
| wctype.h         |                  |                  |                  |

Sources: [scripts/type_extractor/gen_cstdlib_and_linux_jsons.sh:21-51]()

### Linux Headers

Linux system headers are processed from `/usr/include`. The script filters out headers from certain libraries and frameworks that are not relevant for general decompilation, such as GUI toolkits, language bindings, and other specialized libraries. The filter patterns are defined in the `FILES_PATTERNS_TO_FILTER_OUT` array.

Sources: [scripts/type_extractor/gen_cstdlib_and_linux_jsons.sh:56-75]()

### Windows SDK Headers

The Windows extraction script processes headers from the following Windows SDK subdirectories:

- Universal C Runtime (UCRT)
- Shared headers
- User Mode (UM) headers
- Windows Runtime (WinRT) headers
- .NET Framework headers

Sources: [scripts/type_extractor/gen_windows_and_windrivers_jsons.sh:148-152]()

### Windows Driver Kit Headers

The script also processes headers from these Windows Driver Kit subdirectories:

- Kernel Mode (KM) headers
- Memory Manager OS (MMOS) headers
- Shared headers
- User Mode (UM) headers
- Kernel-Mode Driver Framework (KMDF) headers
- User-Mode Driver Framework (UMDF) headers

Sources: [scripts/type_extractor/gen_windows_and_windrivers_jsons.sh:154-159]()

## JSON File Generation and Merging

### Generation and Merging Workflow

```mermaid
flowchart TD
    subgraph "HeaderProcessing"
        HEADER["Header Files"] --> |"extract_types.py"| INDIVIDUAL["Per-Header JSON Files"]
        INDIVIDUAL --> |"merge_jsons.py"| MERGED["Merged JSON File"]
    end

    subgraph "PriorityHeaders"
        PRIORITY["Priority Headers"] --> |"Merged First"| MERGED
        STANDARD["Standard Headers"] --> |"Merged Second"| MERGED
    end

    subgraph "WindowsSpecialHandling"
        WIN_ALL["windows_all_types.json"] --> |"Remove Functions"| WIN_TYPES["Windows Types-Only JSON"]
        WIN_TYPES --> |"merge_jsons.py"| WDK_FINAL["Final windrivers.json"]
    end
```

Sources: [scripts/type_extractor/gen_cstdlib_and_linux_jsons.sh:193-237](), [scripts/type_extractor/gen_windows_and_windrivers_jsons.sh:178-232]()

### Priority Headers

The scripts allow specifying "priority headers" (via `--cstdlib-headers` or `--linux-headers`), which are merged before standard headers. This ensures that type definitions from these headers take precedence in the final JSON output.

Example merge command:

```bash
$MERGER "$CSTDLIB_PRIORITY_OUT_DIR" "$STD_LIB_OUT_DIR" -o "$STD_LIB_JSON" --json-indent "$JSON_INDENT"
```

Sources: [scripts/type_extractor/gen_cstdlib_and_linux_jsons.sh:228-235]()

### Windows SDK and WDK Special Handling

The Windows Driver Kit (WDK) uses types defined in the Windows SDK. The script:

1. Generates a Windows SDK JSON file with all types (`windows_all_types.json`)
2. Removes function definitions, keeping only type definitions
3. Merges this types-only JSON with the WDK JSON file

This ensures that WDK type extraction includes all necessary SDK types.

Sources: [scripts/type_extractor/gen_windows_and_windrivers_jsons.sh:217-231]()

## Command Line Options

### `gen_cstdlib_and_linux_jsons.sh` Options

| Option                  | Description                                                        |
|-------------------------|--------------------------------------------------------------------|
| `-f, --files-filter`    | Pattern to ignore specific header files                            |
| `-h, --help`            | Print help message                                                 |
| `-i, --json-indent N`   | Set indentation in JSON files (default: 1)                         |
| `-N, --no-cleanup`      | Do not remove temporary directories with per-header JSONs           |
| `--cstdlib-headers`     | Path to C standard library headers with high-priority types info   |
| `--linux-headers`       | Path to Linux headers with high-priority types info                |

Sources: [scripts/type_extractor/gen_cstdlib_and_linux_jsons.sh:102-116]()

### `gen_windows_and_windrivers_jsons.sh` Options

| Option                  | Description                                                        |
|-------------------------|--------------------------------------------------------------------|
| `-h, --help`            | Print help message                                                 |
| `-i, --json-indent N`   | Set indentation in JSON files (default: 1)                         |
| `-N, --no-cleanup`      | Do not remove temporary directories with per-header JSONs           |
| `--sdk`                 | Path to Windows SDK directory (required)                           |
| `--wdk`                 | Path to Windows Driver Kit directory (required)                    |

Sources: [scripts/type_extractor/gen_windows_and_windrivers_jsons.sh:53-63]()

## Usage Examples

### Generating C Standard Library and Linux JSON Files

```bash
./gen_cstdlib_and_linux_jsons.sh --json-indent 2 --cstdlib-headers /path/to/priority/cstdlib
```

### Generating Windows SDK and Driver Kit JSON Files

```bash
./gen_windows_and_windrivers_jsons.sh --sdk /path/to/windows/sdk --wdk /path/to/wdk --json-indent 2
```

## Integration with RetDec

The JSON files generated by the Type Extraction system are used by RetDec during the decompilation process to match types in the binary code. This improves the accuracy of variable types, function parameters, and return values in the decompiled output.

The type information is particularly valuable during the Type Recovery phase of LLVM IR Optimization, as shown in the Decompilation Process Flow diagram from the system architecture overview.

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Linux/ignore_Debug](.github/workflows/Linux/ignore_Debug)
- [.github/workflows/Linux/ignore_Release](.github/workflows/Linux/ignore_Release)
- [.github/workflows/Linux/run-tests.sh](.github/workflows/Linux/run-tests.sh)
- [.github/workflows/Windows/ignore_Debug](.github/workflows/Windows/ignore_Debug)
- [.github/workflows/Windows/ignore_Release](.github/workflows/Windows/ignore_Release)
- [.github/workflows/Windows/run-tests.sh](.github/workflows/Windows/run-tests.sh)
- [.github/workflows/macOS/ignore_Debug](.github/workflows/macOS/ignore_Debug)
- [.github/workflows/macOS/ignore_Release](.github/workflows/macOS/ignore_Release)
- [.github/workflows/macOS/run-tests.sh](.github/workflows/macOS/run-tests.sh)
- [.github/workflows/retdec-ci.yml](.github/workflows/retdec-ci.yml)
- [.github/workflows/retdec-release.yml](.github/workflows/retdec-release.yml)

</details>



This document describes the Continuous Integration (CI), Continuous Delivery (CD), and automated testing infrastructure for the RetDec project. It covers the configuration, workflows, and scripts that ensure code quality, cross-platform compatibility, and reliable releases. The focus is on the implementation details of the CI/CD pipelines, the testing framework, and the mapping between high-level processes and the code artifacts that realize them.

For information about building RetDec from source, see [Building from Source](#1.3). For details on dependency management and integration, see [Dependency Management](#7).

---

## Purpose and Scope

This page documents:

- The structure and logic of RetDec's CI/CD pipelines.
- The automated testing framework, including regression tests.
- The mapping between workflow steps and the scripts/code that implement them.
- The process for building, testing, and releasing RetDec across supported platforms.

It does **not** cover manual testing, local development setup, or the specifics of the build system (see [Building from Source](#1.3) and [Dependency Management](#7) for those topics).

---

## Overview of CI/CD Pipeline

RetDec uses GitHub Actions as its primary CI/CD platform. The main workflow files are:

- `.github/workflows/retdec-ci.yml`: Main CI workflow for building and testing on push and pull requests.
- `.github/workflows/retdec-release.yml`: Workflow for building and publishing release artifacts on tagged commits.

The CI/CD system is designed to:

- Build and test RetDec on Linux, Windows, and macOS.
- Run regression and unit tests automatically.
- Build and archive documentation.
- Package and publish release artifacts.

### Diagram: High-Level CI/CD Workflow and Code Mapping

```mermaid
flowchart TD
    "GitHubPushOrPR"["GitHub Event: push/pull_request"]
    "retdec-ci.yml"[".github/workflows/retdec-ci.yml"]
    "MatrixBuild"["Matrix: ubuntu-22.04, windows-2019, macos-11"]
    "InstallDeps"["install-deps.sh"]
    "PrepareClang"["prepare-clang.sh"]
    "BuildRetDec"["build.sh"]
    "PrepareTests"["prepare-retdec-tests.sh"]
    "RunTests"["run-tests.sh"]
    "ArchiveArtifacts"["actions/upload-artifact@v4"]
    "DocsBuild"["doxygen-build (Linux)"]
    "BuildDocs"["make doc"]
    "DisplayDocsWarnings"["Display Docs Warnings"]

    "GitHubPushOrPR" --> "retdec-ci.yml"
    "retdec-ci.yml" --> "MatrixBuild"
    "MatrixBuild" --> "InstallDeps"
    "MatrixBuild" --> "PrepareClang"
    "MatrixBuild" --> "BuildRetDec"
    "MatrixBuild" --> "PrepareTests"
    "MatrixBuild" --> "RunTests"
    "MatrixBuild" --> "ArchiveArtifacts"
    "retdec-ci.yml" --> "DocsBuild"
    "DocsBuild" --> "BuildDocs"
    "DocsBuild" --> "DisplayDocsWarnings"
```
**Sources:**  
[.github/workflows/retdec-ci.yml:1-144]()

---

## CI Workflow: Build and Test

The main CI workflow is defined in `.github/workflows/retdec-ci.yml`. It is triggered on:

- Pushes to the `master` branch or branches prefixed with `test-`.
- Pull requests targeting the `master` branch.

### Build Matrix

The workflow runs a build matrix across:

| OS            | Shell         | Build Types      |
|---------------|---------------|-----------------|
| ubuntu-22.04  | bash          | Release, Debug  |
| windows-2019  | msys2 bash    | Release, Debug  |
| macos-11      | bash          | Release, Debug  |

**Sources:**  
[.github/workflows/retdec-ci.yml:25-29]()

### Key Steps in the CI Workflow

| Step Name                        | Script/Action Used                                 | Description                                                                 |
|----------------------------------|----------------------------------------------------|-----------------------------------------------------------------------------|
| Checkout                        | `actions/checkout@v4`                              | Fetches the code for the workflow.                                          |
| Setup MSYS2 (Windows only)       | `msys2/setup-msys2@v2`                             | Prepares MSYS2 environment for Windows builds.                              |
| Install Dependencies             | `install-deps.sh`                                  | Installs required build dependencies.                                       |
| Prepare Clang                    | `prepare-clang.sh`                                 | Sets up a specific Clang version for regression tests.                      |
| Build RetDec                     | `build.sh`                                         | Compiles RetDec with the specified build type.                              |
| Prepare Regression Tests         | `prepare-retdec-tests.sh`                          | Sets up the regression test framework and test data.                        |
| Run Tests                        | `run-tests.sh`                                     | Executes regression and unit tests.                                         |
| Prepare Files for Publishing     | Inline shell commands                              | Copies license, changelog, and readme files to the install directory.       |
| Archive Artifacts                | `actions/upload-artifact@v4`                       | Uploads build artifacts for later use or release.                           |
| Build Documentation (Linux only) | `make doc`                                         | Generates Doxygen documentation.                                            |
| Display Docs Warnings            | Inline shell commands                              | Outputs any documentation build warnings.                                   |

**Sources:**  
[.github/workflows/retdec-ci.yml:42-144]()

---

### Diagram: CI Workflow Step-to-Script Mapping

```mermaid
flowchart TD
    "ci-runner"["Job: ci-runner"]
    "install-deps.sh"["install-deps.sh"]
    "prepare-clang.sh"["prepare-clang.sh"]
    "build.sh"["build.sh"]
    "prepare-retdec-tests.sh"["prepare-retdec-tests.sh"]
    "run-tests.sh"["run-tests.sh"]
    "ignore_Debug"["ignore_Debug / ignore_Release"]
    "retdec-regression-tests-framework"["retdec-regression-tests-framework/runner.py"]

    "ci-runner" --> "install-deps.sh"
    "ci-runner" --> "prepare-clang.sh"
    "ci-runner" --> "build.sh"
    "ci-runner" --> "prepare-retdec-tests.sh"
    "ci-runner" --> "run-tests.sh"
    "run-tests.sh" --> "ignore_Debug"
    "run-tests.sh" --> "retdec-regression-tests-framework"
```
**Sources:**  
[.github/workflows/retdec-ci.yml:21-144]()  
[.github/workflows/Linux/run-tests.sh:1-27]()  
[.github/workflows/Windows/run-tests.sh:1-33]()  
[.github/workflows/macOS/run-tests.sh:1-38]()  
[.github/workflows/Linux/ignore_Debug:1-1]()  
[.github/workflows/Linux/ignore_Release:1-1]()  
[.github/workflows/Windows/ignore_Debug:1-17]()  
[.github/workflows/Windows/ignore_Release:1-1]()  
[.github/workflows/macOS/ignore_Debug:1-1]()  
[.github/workflows/macOS/ignore_Release:1-1]()

---

## Automated Testing Framework

### Regression Tests

Regression tests are managed by the `retdec-regression-tests-framework`, which is set up and invoked by the CI scripts. The framework is configured via a generated `config_local.ini` file, which specifies:

- The path to the Clang toolchain.
- The root directory of regression tests.
- The installation directory of RetDec.
- Directories or tests to exclude (read from `ignore_Debug` or `ignore_Release` files).

#### Platform-Specific Test Execution

- **Linux/macOS:**  
  - Uses Python 3 virtual environments.
  - Excludes tests as specified.
  - On macOS, certain C compilation tests are skipped due to Xcode/SDK limitations.

- **Windows:**  
  - Uses MSYS2 bash and Windows path conventions.
  - Installs additional packages via `pacman`.
  - Uses Python virtual environments and runs the test runner.

#### Example: Linux Test Runner Script

```plaintext
1. Read ignore list from ignore_Debug or ignore_Release.
2. Generate config_local.ini with paths to clang, tests, and install dir.
3. Set up Python virtual environment.
4. Install test requirements.
5. Run regression test runner (runner.py).
```

**Sources:**  
[.github/workflows/Linux/run-tests.sh:1-27]()  
[.github/workflows/Windows/run-tests.sh:1-33]()  
[.github/workflows/macOS/run-tests.sh:1-38]()  
[.github/workflows/Windows/ignore_Debug:1-17]()

---

## Release Workflow

The release workflow is defined in `.github/workflows/retdec-release.yml`. It is triggered by the creation of a tag matching `v*`.

### Release Steps

1. **Build Artifacts:**  
   - Runs a build matrix for Linux, Windows, and macOS.
   - Installs dependencies and builds RetDec in Release mode.
   - Packages artifacts (`tar.xz` for Unix, `.7z` for Windows).

2. **Archive and Publish:**  
   - Uploads build artifacts.
   - Creates a GitHub release and attaches the artifacts, license, and changelog.

#### Diagram: Release Workflow Mapping

```mermaid
flowchart TD
    "TagPush"["Git Tag Push (v*)"]
    "retdec-release.yml"[".github/workflows/retdec-release.yml"]
    "builder"["Job: builder"]
    "install-deps.sh"["install-deps.sh"]
    "build.sh"["build.sh"]
    "PackArtifacts"["tar/7z"]
    "upload-artifact"["actions/upload-artifact@v4"]
    "release"["Job: release"]
    "download-artifact"["actions/download-artifact@v4"]
    "gh-release"["softprops/action-gh-release@v1"]

    "TagPush" --> "retdec-release.yml"
    "retdec-release.yml" --> "builder"
    "builder" --> "install-deps.sh"
    "builder" --> "build.sh"
    "builder" --> "PackArtifacts"
    "builder" --> "upload-artifact"
    "retdec-release.yml" --> "release"
    "release" --> "download-artifact"
    "release" --> "gh-release"
```
**Sources:**  
[.github/workflows/retdec-release.yml:1-120]()

---

## Documentation Build

Documentation is built as part of the CI workflow on Linux using Doxygen. The relevant steps are:

- Build documentation with `make doc`.
- Display any warnings from the Doxygen log.

**Sources:**  
[.github/workflows/retdec-ci.yml:111-144]()

---

## Summary Table: Key CI/CD Scripts and Their Roles

| Script/Workflow File                        | Role in CI/CD Pipeline                                      |
|---------------------------------------------|-------------------------------------------------------------|
| `.github/workflows/retdec-ci.yml`           | Main CI workflow: build, test, and artifact archiving.      |
| `.github/workflows/retdec-release.yml`      | Release workflow: build, package, and publish releases.     |
| `install-deps.sh`                          | Installs build dependencies per platform.                   |
| `prepare-clang.sh`                         | Prepares Clang for regression tests.                        |
| `build.sh`                                 | Compiles RetDec.                                            |
| `prepare-retdec-tests.sh`                   | Sets up regression test framework and data.                 |
| `run-tests.sh` (per OS)                     | Runs regression and unit tests.                             |
| `ignore_Debug`, `ignore_Release` (per OS)   | Lists tests to skip for each build type.                    |
| `retdec-regression-tests-framework/runner.py`| Executes the regression test suite.                         |

**Sources:**  
[.github/workflows/retdec-ci.yml:1-144]()  
[.github/workflows/retdec-release.yml:1-120]()  
[.github/workflows/Linux/run-tests.sh:1-27]()  
[.github/workflows/Windows/run-tests.sh:1-33]()  
[.github/workflows/macOS/run-tests.sh:1-38]()  
[.github/workflows/Windows/ignore_Debug:1-17]()

---

## Conclusion

RetDec's CI/CD and testing infrastructure is designed for robust, cross-platform automation. It leverages GitHub Actions, shell scripts, and a Python-based regression test framework to ensure code quality and reliable releases. The system is modular, with clear mapping between workflow steps and code artifacts, facilitating maintainability and extensibility.

**Sources:**  
[.github/workflows/retdec-ci.yml:1-144]()  
[.github/workflows/retdec-release.yml:1-120]()  
[.github/workflows/Linux/run-tests.sh:1-27]()  
[.github/workflows/Windows/run-tests.sh:1-33]()  
[.github/workflows/macOS/run-tests.sh:1-38]()  
[.github/workflows/Windows/ignore_Debug:1-17]()