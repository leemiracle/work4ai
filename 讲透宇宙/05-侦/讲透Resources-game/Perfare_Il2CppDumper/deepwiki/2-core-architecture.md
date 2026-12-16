<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/Il2CppDumper · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Il2CppDumper.csproj](Il2CppDumper/Il2CppDumper.csproj)
- [Il2CppDumper/Program.cs](Il2CppDumper/Program.cs)
- [Il2CppDumper/Utils/Il2CppExecutor.cs](Il2CppDumper/Utils/Il2CppExecutor.cs)

</details>



This document describes the core architectural components and structure of Il2CppDumper. It provides a high-level overview of how the system is organized and how various components interact to extract and reconstruct information from Unity games that use the IL2CPP scripting backend. For details about the program execution flow, see [Program Flow](#2.1).

## Overview

Il2CppDumper's core architecture follows a pipeline design that processes IL2CPP binaries and metadata to generate various outputs useful for reverse engineering. The system is designed to support multiple executable formats and provide different types of output for various reverse engineering tools.

```mermaid
flowchart TB
    subgraph "Core Components"
        Program["Program (Entry Point)"]
        Il2CppExecutor["Il2CppExecutor (Core Processing)"]
        Metadata["Metadata Parser"]
        Il2CppBinary["Il2Cpp Binary Parser"]
        OutputGenerators["Output Generators"]
    end

    Program --> Il2CppExecutor
    Il2CppExecutor --> Metadata
    Il2CppExecutor --> Il2CppBinary
    Il2CppExecutor --> OutputGenerators
    
    subgraph "Binary Format Parsers"
        PE["PE Format"]
        ELF["ELF/ELF64 Format"]
        Macho["Macho/Macho64 Format"]
        NSO["NSO Format"]
        WASM["WebAssembly Format"]
    end
    
    Il2CppBinary --> PE
    Il2CppBinary --> ELF
    Il2CppBinary --> Macho
    Il2CppBinary --> NSO
    Il2CppBinary --> WASM
    
    subgraph "Outputs"
        il2cpph["il2cpp.h (C Structures)"]
        script["script.json (Disassembler Scripts)"]
        dummydll["DummyDLL (Reconstructed Assemblies)"]
        dumpcs["dump.cs (Decompiled C# Code)"]
    end
    
    OutputGenerators --> il2cpph
    OutputGenerators --> script
    OutputGenerators --> dummydll
    OutputGenerators --> dumpcs
```

Sources: [Il2CppDumper/Program.cs:1-275](), [Il2CppDumper/Utils/Il2CppExecutor.cs:1-479]()

## Main Components

### Program

The `Program` class is the entry point of Il2CppDumper. It's responsible for:
- Parsing command line arguments
- Loading configuration from `config.json`
- Detecting and initializing the appropriate file format parser
- Creating the `Il2CppExecutor` instance
- Coordinating the dumping process
- Generating the selected outputs

The initialization process identifies the executable format based on the file header signature and creates the appropriate parser.

Sources: [Il2CppDumper/Program.cs:9-275]()

### Il2CppExecutor

The `Il2CppExecutor` class is the central component that connects metadata information with the IL2CPP binary data. It provides functions for:
- Resolving type names
- Handling generic parameters and containers
- Working with method specifications
- Extracting RGCTX (Runtime Generic Context) definitions
- Converting metadata constants to their appropriate types

```mermaid
classDiagram
    class Il2CppExecutor {
        +Metadata metadata
        +Il2Cpp il2Cpp
        +ulong[] customAttributeGenerators
        +string GetTypeName(Il2CppType, bool, bool)
        +string GetTypeDefName(Il2CppTypeDefinition, bool, bool)
        +string GetGenericInstParams(Il2CppGenericInst)
        +string GetGenericContainerParams(Il2CppGenericContainer)
        +Il2CppRGCTXDefinition[] GetRGCTXDefinition(string, Il2CppTypeDefinition)
        +Il2CppRGCTXDefinition[] GetRGCTXDefinition(string, Il2CppMethodDefinition)
        +SectionHelper GetSectionHelper()
    }
```

Sources: [Il2CppDumper/Utils/Il2CppExecutor.cs:9-477]()

### Executable Format Parsers

Il2CppDumper supports multiple executable formats, each with its own parser implementation:

| Format | Parser Class | Description |
|--------|--------------|-------------|
| PE | `PE` | Windows Portable Executable format |
| ELF | `Elf`/`Elf64` | Executable and Linkable Format for Unix/Linux (32/64-bit) |
| Mach-O | `Macho`/`Macho64` | macOS/iOS executable format (32/64-bit) |
| NSO | `NSO` | Nintendo Switch executable format |
| WebAssembly | `WebAssembly` | WebAssembly module format |

Each format parser is responsible for:
- Loading the binary file
- Processing headers and sections
- Mapping virtual addresses to file offsets
- Extracting code and metadata pointers

Sources: [Il2CppDumper/Program.cs:126-180]()

### Output Generators

Il2CppDumper generates several types of output:

1. **Structure Definitions** (`StructGenerator`): Generates C header files with IL2CPP structure definitions, useful for binary analysis in disassemblers.

2. **Script Generator** (`ScriptGenerator`): Creates script files for disassemblers like IDA Pro, Ghidra, and Binary Ninja to annotate the binary.

3. **Dummy DLL Generator** (`DummyAssemblyGenerator`): Reconstructs .NET assemblies with the original class structure for easier analysis.

4. **IL2CPP Decompiler** (`Il2CppDecompiler`): Decompiles IL2CPP metadata into readable C# code.

Sources: [Il2CppDumper/Program.cs:254-273]()

## Data Flow

```mermaid
flowchart LR
    subgraph "Inputs"
        IL2CPPBinary["IL2CPP Binary (.so, .dll, etc.)"]
        Metadata["global-metadata.dat"]
        Config["config.json"]
    end
    
    subgraph "Processing"
        FormatDetection["Format Detection"]
        FormatParser["Executable Format Parser"]
        MetadataParser["Metadata Parser"]
        Executor["Il2CppExecutor"]
        SectionHelper["SectionHelper"]
    end
    
    subgraph "Outputs"
        il2cpph["il2cpp.h"]
        scriptjson["script.json"]
        dummydll["DummyDLL"]
        dumpcs["dump.cs"]
        stringliteral["stringliteral.json"]
    end
    
    IL2CPPBinary --> FormatDetection
    FormatDetection --> FormatParser
    FormatParser --> Executor
    Metadata --> MetadataParser
    MetadataParser --> Executor
    Config --> Executor
    Executor --> SectionHelper
    
    Executor --> il2cpph
    Executor --> scriptjson
    Executor --> dummydll
    Executor --> dumpcs
    Executor --> stringliteral
```

The data flow begins with:
1. **Inputs**: An IL2CPP binary file (e.g., .dll, .so), a global-metadata.dat file, and configuration settings
2. **Format Detection**: The program identifies the file format based on magic numbers
3. **Parsing**: The appropriate parser processes the binary and extracts metadata
4. **Processing**: The `Il2CppExecutor` combines binary and metadata information
5. **Output Generation**: Various generators create different types of outputs

Sources: [Il2CppDumper/Program.cs:95-111](), [Il2CppDumper/Program.cs:254-273]()

## Component Initialization and Interaction

```mermaid
sequenceDiagram
    participant P as "Program"
    participant FP as "Format Parser"
    participant MP as "Metadata Parser"
    participant E as "Il2CppExecutor"
    participant OG as "Output Generators"
    
    P->>P: Parse command line args
    P->>P: Load config.json
    P->>MP: Initialize Metadata Parser
    P->>P: Detect file format
    P->>FP: Create format-specific parser
    FP->>FP: Process binary
    P->>FP: Search for code pointers
    FP-->>P: Return CodeRegistration and MetadataRegistration
    P->>E: Create Il2CppExecutor
    E->>MP: Query metadata information
    E->>FP: Query binary information
    P->>OG: Initialize Output Generators
    OG->>E: Request data for output generation
    E-->>OG: Provide processed data
    OG-->>P: Generate output files
```

The initialization sequence begins in the `Program` class with the `Init` method [Il2CppDumper/Program.cs:119-252](), which:

1. Loads and initializes the metadata parser
2. Detects the IL2CPP binary format
3. Creates the appropriate format parser
4. Searches for key IL2CPP pointers (CodeRegistration and MetadataRegistration)
5. Creates the `Il2CppExecutor` instance

After initialization, the `Dump` method [Il2CppDumper/Program.cs:254-273]() orchestrates the output generation process.

Sources: [Il2CppDumper/Program.cs:119-252](), [Il2CppDumper/Program.cs:254-273]()

## Configuration System

The configuration system uses a JSON file (`config.json`) to control the behavior of Il2CppDumper. Key configuration options include:

| Option | Description |
|--------|-------------|
| `DumpMethod` | Controls method dumping behavior |
| `DumpField` | Controls field dumping behavior |
| `DumpProperty` | Controls property dumping behavior |
| `DumpAttribute` | Controls attribute dumping behavior |
| `DumpFieldOffset` | Whether to include field offsets |
| `GenerateStruct` | Whether to generate C structure definitions |
| `GenerateDummyDll` | Whether to generate dummy .NET assemblies |
| `DummyDllAddToken` | Whether to add tokens to dummy DLLs |
| `ForceIl2CppVersion` | Whether to force a specific IL2CPP version |
| `ForceVersion` | The specific IL2CPP version to use if forced |
| `RequireAnyKey` | Whether to wait for a key press before exiting |

The configuration is loaded at startup and influences the behavior of various components.

Sources: [Il2CppDumper/Program.cs:16](), [Il2CppDumper/Program.cs:181-183](), [Il2CppDumper/Program.cs:262-273]()

## Extensibility Points

Il2CppDumper is designed to be extensible in several ways:

1. **New Executable Formats**: Adding support for a new executable format requires implementing a new parser class that inherits from `Il2Cpp`.

2. **Output Generation**: New output generators can be added to create additional output formats beyond the existing ones.

3. **Configuration Options**: The configuration system can be extended to add new options that control the behavior of existing or new components.

This extensible architecture allows Il2CppDumper to adapt to new IL2CPP versions and support additional reverse engineering tools.

Sources: [Il2CppDumper/Program.cs:130-179](), [Il2CppDumper/Program.cs:254-273]()

---

