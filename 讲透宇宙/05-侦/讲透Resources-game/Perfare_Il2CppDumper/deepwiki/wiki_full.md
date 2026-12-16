# Page: Introduction to Il2CppDumper

# Introduction to Il2CppDumper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Il2CppDumper.csproj](Il2CppDumper/Il2CppDumper.csproj)
- [Il2CppDumper/Program.cs](Il2CppDumper/Program.cs)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



## Purpose and Scope

Il2CppDumper is a specialized reverse engineering tool designed for extracting and analyzing information from Unity games that use the IL2CPP (Intermediate Language to C++) scripting backend. It aids reverse engineers, game modders, and security researchers in understanding the internal structure of IL2CPP-compiled Unity applications by generating various outputs that make the code more accessible for analysis.

This document provides a general overview of the Il2CppDumper tool, its capabilities, target audience, and basic workflow. For detailed installation instructions, see [Installation and Requirements](#1.1), and for usage information, see [Basic Usage](#1.2).

Sources: [README.md:7-17](), [README.zh-CN.md:5-15]()

## Key Features

Il2CppDumper offers the following key capabilities:

- Restoration of DLL files (excluding code execution capabilities)
- Support for multiple executable formats (ELF, ELF64, Mach-O, PE, NSO, and WebAssembly)
- Compatibility with Unity versions 5.3 through 2022.2
- Generation of scripts for popular disassemblers (IDA Pro, Ghidra, and Binary Ninja)
- Creation of C structure header files for easier binary analysis
- Processing of memory-dumped files to bypass protections
- Support for bypassing simple PE protection mechanisms

Sources: [README.md:9-17](), [README.zh-CN.md:7-15]()

## Basic Workflow

### Il2CppDumper Processing Flow

```mermaid
flowchart LR
    A["IL2CPP Binary\n(GameAssembly.dll/libil2cpp.so)"] --> |"Initialize"| C["Il2CppDumper"]
    B["global-metadata.dat"] --> |"Initialize"| C
    C --> |"Create\nExecutor"| D["Il2CppExecutor"]
    D --> |"Dump"| E["Output Files"]
    E1["DummyDll\n(Restored assemblies)"] --> E
    E2["il2cpp.h\n(Structure definitions)"] --> E
    E3["script.json\n(Disassembler scripts)"] --> E
    E4["dump.cs\n(C# code)"] --> E
    E5["stringliteral.json"] --> E
```

Il2CppDumper takes two primary inputs: the IL2CPP binary (like `GameAssembly.dll` or `libil2cpp.so`) and the `global-metadata.dat` file. The tool processes these files and generates several outputs to aid in analysis, including restored .NET assemblies, structure definitions, disassembler scripts, and decompiled C# code.

Sources: [Program.cs:13-112](), [README.md:19-22]()

## System Architecture

### Core Components

```mermaid
flowchart TD
    subgraph "Program Flow"
        A["Program.Main()"] --> |"1. Initialize"| B["Init()"]
        B --> |"2. Process"| C["Dump()"]
    end
    
    subgraph "Initialization"
        B --> B1["Initialize Metadata"]
        B --> B2["Initialize Il2Cpp"]
        B2 --> B2a["Detect File Format"]
        B2a --> B2b["PE/ELF/Macho/NSO/WASM"]
        B --> B3["Search Methods"]
        B3 --> B3a["PlusSearch()"]
        B3 --> B3b["Search()"]
        B3 --> B3c["SymbolSearch()"]
    end
    
    subgraph "Output Generation"
        C --> C1["Create Il2CppExecutor"]
        C1 --> C2["Il2CppDecompiler.Decompile()"]
        C1 --> C3["StructGenerator.WriteScript()"]
        C1 --> C4["DummyAssemblyExporter.Export()"]
    end
```

The Il2CppDumper system consists of three main components:

1. **Initialization**: Reads and parses the input files, detecting the binary format and analyzing metadata
2. **Execution**: Processes the data through the `Il2CppExecutor` which coordinates between metadata and binary information
3. **Output Generation**: Creates various output files for analysis

Sources: [Program.cs:119-251](), [Program.cs:254-274]()

## Supported File Formats

Il2CppDumper can process IL2CPP binaries in several formats, which are detected automatically during initialization:

| Format | Description | Platform | Detection Magic |
|--------|-------------|----------|----------------|
| PE | Portable Executable | Windows | 0x905A4D |
| ELF | Executable and Linkable Format | Android/Linux | 0x464c457f |
| ELF64 | 64-bit ELF | Android/Linux | 0x464c457f (with 64-bit flag) |
| Mach-O | Mach Object | iOS/macOS | 0xFEEDFACE |
| Mach-O64 | 64-bit Mach Object | iOS/macOS | 0xFEEDFACF |
| FAT Mach-O | Universal Binary | iOS/macOS | 0xCAFEBABE or 0xBEBAFECA |
| NSO | Nintendo Switch Object | Nintendo Switch | 0x304F534E |
| WebAssembly | Web Assembly | Web | 0x6D736100 |

The file format detection happens in the `Init()` method, which then creates the appropriate parser for the detected format.

Sources: [Program.cs:130-179]()

## Output Files

Il2CppDumper generates several output files to aid in analysis:

1. **DummyDll**: A folder containing restored .NET assemblies that can be viewed in tools like dnSpy or ILSpy. These can be used to extract `MonoBehaviour` and `MonoScript` information for further analysis.

2. **il2cpp.h**: A C header file containing structure definitions that can be used to understand the memory layout of the IL2CPP runtime.

3. **script.json**: Contains information about methods, strings, and other data that is used by the disassembler scripts.

4. **ida.py/ghidra.py/binary_ninja.py**: Scripts that help analyze the IL2CPP binary in various disassemblers by applying names and structure information.

5. **dump.cs**: Decompiled C# code representing the program structure.

6. **stringliteral.json**: Contains all string literals found in the IL2CPP binary.

Sources: [README.md:32-71](), [Program.cs:254-274]()

## Configuration Options

Il2CppDumper uses a `config.json` file to control its behavior. Some key configuration options include:

- `DumpMethod`, `DumpField`, `DumpProperty`, etc.: Control what information is included in the dump.cs output
- `GenerateDummyDll`, `GenerateScript`: Toggle the generation of these outputs
- `ForceIl2CppVersion`, `ForceVersion`: Force the tool to use a specific IL2CPP version parser
- `ForceDump`: Treat files as memory dumps
- `NoRedirectedPointer`: Handle pointer redirection in dumped files

The configuration is loaded at startup and affects the entire dumping process.

Sources: [Program.cs:11-16](), [README.md:73-98]()

## Integration with Other Tools

### Disassembler Integration

```mermaid
flowchart LR
    subgraph "Il2CppDumper Outputs"
        A1["script.json"]
        A2["il2cpp.h"]
        A3["stringliteral.json"]
    end
    
    subgraph "Disassembler Scripts"
        B1["ida.py/ida_with_struct.py"]
        B2["ghidra.py/ghidra_with_struct.py"]
        B3["Il2CppBinaryNinja"]
    end
    
    subgraph "Disassemblers"
        C1["IDA Pro"]
        C2["Ghidra"]
        C3["Binary Ninja"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    
    A1 --> B2
    A2 --> B2
    A3 --> B2
    
    A1 --> B3
    A2 --> B3
    A3 --> B3
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
```

Il2CppDumper integrates with various tools in the reverse engineering ecosystem:

1. **Disassemblers**: The generated scripts help IDA Pro, Ghidra, and Binary Ninja analyze IL2CPP binaries by adding symbol names, structure information, and string references.

2. **.NET Decompilers**: The DummyDll output can be loaded into tools like dnSpy and ILSpy to examine the restored .NET types and members.

3. **Unity Asset Extractors**: The restored assemblies can be used with tools like UtinyRipper and UABE to extract and modify Unity assets.

Sources: [README.md:42-71](), [Il2CppDumper.csproj:37-61]()

## Conclusion

Il2CppDumper is a powerful tool for analyzing Unity IL2CPP applications, providing a bridge between the compiled IL2CPP binary and more accessible formats for reverse engineering. By generating various outputs, it helps researchers understand the structure and behavior of IL2CPP applications across multiple platforms.

For more detailed information on installation, usage, and advanced features, refer to the related sections in this wiki.

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Libraries/Il2CppDummyDll.dll](Il2CppDumper/Libraries/Il2CppDummyDll.dll)
- [Il2CppDumper/Resource1.Designer.cs](Il2CppDumper/Resource1.Designer.cs)
- [Il2CppDumper/Resource1.resx](Il2CppDumper/Resource1.resx)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This document outlines the system requirements and installation process for Il2CppDumper, a reverse engineering tool designed for Unity games that use the IL2CPP scripting backend. For information on how to use the tool after installation, refer to [Basic Usage](#1.2).

## System Requirements

Il2CppDumper requires the following to run properly:

- Windows operating system (Windows 7 or later recommended)
- .NET Framework 4.0 or later
- Two critical Unity game files:
  - IL2CPP executable file
  - global-metadata.dat file

## Installation Process

Il2CppDumper is distributed as a standalone application and does not require a formal installation procedure.

### Obtaining Il2CppDumper

1. Download the latest release from the AppVeyor CI build (linked in the repository's README)
2. Extract the package to a directory of your choice
3. No additional setup is required - the tool is ready to use immediately

### Installation File Structure

After extraction, you should have the following essential files:

| File | Description |
|------|-------------|
| `Il2CppDumper.exe` | The main executable |
| `config.json` | Configuration file with customizable options |
| Support script files | Templates for integration with disassemblers |
| `Libraries/Il2CppDummyDll.dll` | Support library for dummy DLL generation |

Sources: [README.md:19-24](), [Il2CppDumper/Resource1.resx:121-123]()

### Program Initialization Flow

The following diagram illustrates how installation connects to the program's startup sequence:

```mermaid
flowchart TD
    A["Extract Il2CppDumper Package"] --> B["Run Il2CppDumper.exe"]
    B --> C["Program.Main()"]
    C --> D["Parse Command Line Arguments"]
    D --> E["Initialize File Access"]
    E --> F["Format Detection"]
    F --> G["Create Il2CppExecutor"]
    G --> H["Begin Dump Process"]
```

Sources: [README.md:19-24]()

## Required Input Files

Il2CppDumper requires two specific files from a Unity game to function properly:

### 1. IL2CPP Executable File

This file contains the compiled code of the Unity game and can be in various formats depending on the platform:

- Windows: Typically named `GameAssembly.dll` or similar `*Assembly.dll`
- Android: Usually named `libil2cpp.so`
- iOS: Part of the app binary
- Nintendo Switch: NSO format

Supported formats include:
- PE (Windows)
- ELF/ELF64 (Android/Linux)
- Mach-O/Mach-O64 (iOS/macOS)
- NSO (Nintendo Switch)
- WASM (WebAssembly)

### 2. global-metadata.dat

This file contains the metadata for the IL2CPP compiled code, including:
- Type definitions
- Method signatures
- Field layouts
- Other IL metadata

Both files must be from the same build of the game for Il2CppDumper to work correctly.

Sources: [README.md:9-16](), [README.md:102-111]()

### Input File Processing Architecture

This diagram shows how the input files are processed by the system:

```mermaid
flowchart LR
    subgraph "Input Files"
        A1["IL2CPP Executable"] 
        A2["global-metadata.dat"]
    end
    
    A1 --> B["Format Detection"]
    A2 --> C["Metadata Parser"]
    
    B --> D1["PE Parser"]
    B --> D2["ELF/ELF64 Parser"]
    B --> D3["Mach-O Parser"]
    B --> D4["NSO Parser"]
    B --> D5["WASM Parser"]
    
    D1 & D2 & D3 & D4 & D5 --> E["Il2CppExecutor"]
    C --> E
    
    E --> F1["StructGenerator (il2cpp.h)"]
    E --> F2["ScriptGenerator (script.json)"]
    E --> F3["DummyAssemblyGenerator (DummyDLL)"]
    E --> F4["Il2CppDecompiler (dump.cs)"]
```

Sources: [README.md:32-72]()

## Configuration Settings

Il2CppDumper uses a `config.json` file to customize its behavior. This file allows you to control which outputs are generated and how the tool processes input files.

### Primary Configuration Options

| Option | Type | Description |
|--------|------|-------------|
| `DumpMethod` | Boolean | Output method information to dump.cs |
| `DumpField` | Boolean | Output field information to dump.cs |
| `DumpProperty` | Boolean | Output property information to dump.cs |
| `DumpAttribute` | Boolean | Output attribute information to dump.cs |
| `DumpFieldOffset` | Boolean | Output field offset information to dump.cs |
| `DumpMethodOffset` | Boolean | Output method offset information to dump.cs |
| `DumpTypeDefIndex` | Boolean | Output type definition index information to dump.cs |
| `GenerateDummyDll` | Boolean | Generate dummy DLL files |
| `GenerateScript` | Boolean | Generate scripts for disassemblers |
| `DummyDllAddToken` | Boolean | Add token information in generated dummy DLLs |
| `RequireAnyKey` | Boolean | Require key press to exit the application |
| `ForceIl2CppVersion` | Boolean | Force specific IL2CPP version for binary parsing |
| `ForceVersion` | Integer | IL2CPP version to use if `ForceIl2CppVersion` is true |
| `ForceDump` | Boolean | Treat files as memory-dumped files |
| `NoRedirectedPointer` | Boolean | Treat pointers in dumped files as unredirected |

For more detailed information on configuration options, see [Configuration System](#2.2).

Sources: [README.md:73-98]()

### Configuration System Diagram

```mermaid
flowchart TD
    A["config.json"] --> B["Configuration Settings"]
    B --> C["Il2CppExecutor"]
    C --> D1["Output Generation Controls"]
    D1 --> E1["DummyDll Generation"]
    D1 --> E2["Script Generation"]
    D1 --> E3["Structure Generation"]
    D1 --> E4["Decompiled C# Generation"]
    B --> D2["Processing Controls"]
    D2 --> F1["IL2CPP Version Handling"]
    D2 --> F2["Dump File Handling"]
    D2 --> F3["Pointer Redirection"]
```

Sources: [README.md:73-98]()

## Troubleshooting Installation Issues

If you encounter problems during setup, consider these common issues and their solutions:

### Common Error: Invalid Metadata File

If you see `ERROR: Metadata file supplied is not valid metadata file.`, your global-metadata.dat file may be encrypted or protected. Possible solutions:

- For Android games, consider using memory dumping approaches
- For more detailed solutions, see [Working with Protected Binaries](#7.2)

### Common Error: Auto Mode Failure

If you encounter `ERROR: Can't use auto mode to process file, try manual mode.`, verify you're using the correct executable file:

- For Windows, use `GameAssembly.dll` or similar `*Assembly.dll`
- For more information, see [Troubleshooting](#7.1)

### Common Error: Protected File

If you receive `ERROR: This file may be protected.`, the executable may have protection mechanisms:

- For Android games, try memory dumping with tools like GameGuardian
- Alternative approach: use [Zygisk-Il2CppDumper](https://github.com/Perfare/Zygisk-Il2CppDumper) on rooted Android devices

Sources: [README.md:100-118]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Config.cs](Il2CppDumper/Config.cs)
- [Il2CppDumper/Il2CppDumper.csproj](Il2CppDumper/Il2CppDumper.csproj)
- [Il2CppDumper/Program.cs](Il2CppDumper/Program.cs)
- [Il2CppDumper/config.json](Il2CppDumper/config.json)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This document covers the fundamental usage of the Il2CppDumper tool, specifically explaining how to use the command-line interface, required input files, and the outputs generated by the tool. For advanced usage scenarios, see [Advanced Usage](#7), and for troubleshooting common issues, see [Troubleshooting](#7.1).

## Command-line Interface

Il2CppDumper can be executed via command-line with the following syntax:

```
Il2CppDumper.exe <executable-file> <global-metadata> <output-directory>
```

Where:
- `<executable-file>`: The IL2CPP binary file (such as GameAssembly.dll or libil2cpp.so)
- `<global-metadata>`: The global-metadata.dat file
- `<output-directory>`: Optional parameter specifying the output directory (defaults to current directory)

If no arguments are provided and you're on Windows, a file selection dialog will appear to guide you through selecting the required files.

Sources: [Program.cs:13-33](), [README.md:19-29]()

## Input Files

Il2CppDumper requires two primary input files to function correctly:

### 1. IL2CPP Executable File

This is the compiled IL2CPP code in binary form. The file format varies depending on the platform:

| Platform | Typical File Name | Format |
|----------|------------------|--------|
| Windows | GameAssembly.dll | PE |
| Android | libil2cpp.so | ELF/ELF64 |
| iOS | GameAssembly.dylib | Mach-O/Mach-O64 |
| Nintendo Switch | main | NSO |
| WebGL | .wasm files | WebAssembly |

### 2. Global Metadata File

This file (`global-metadata.dat`) contains all the type, method, and field definitions that were converted from .NET assemblies during the IL2CPP build process. The tool requires this file to correctly interpret the executable.

Sources: [Program.cs:39-48](), [README.md:102-116]()

## Program Execution Flow

The following diagram illustrates the basic execution flow of Il2CppDumper:

```mermaid
flowchart TD
    A["Program Start"] --> B["Parse Command-line Arguments"]
    B --> C{"Arguments\nProvided?"}
    C -->|"No"| D["Show File Dialog\n(Windows only)"]
    C -->|"Yes"| E["Load Input Files"]
    D --> E
    E --> F["Initialize Metadata"]
    F --> G["Detect Executable Format"]
    G --> H["Initialize IL2CPP Parser"]
    H --> I["Search Method/Type Pointers"]
    I --> J{"Search\nSuccessful?"}
    J -->|"No"| K["Prompt for Manual Mode"]
    J -->|"Yes"| L["Create IL2CppExecutor"]
    K --> L
    L --> M["Generate Output Files"]
    M --> N["Program End"]
```

Sources: [Program.cs:13-112](), [Program.cs:119-252](), [Program.cs:254-274]()

## Basic Usage Process

```mermaid
graph LR
    subgraph "Input Files"
        A1["IL2CPP Binary\n(GameAssembly.dll/libil2cpp.so)"]
        A2["global-metadata.dat"]
    end
    
    subgraph "Il2CppDumper Process"
        B1["Format Detection"]
        B2["Metadata Parsing"]
        B3["IL2CPP Binary Parsing"]
        B4["Type/Method Mapping"]
    end
    
    subgraph "Output Files"
        C1["DummyDll/"]
        C2["il2cpp.h"]
        C3["script.json"]
        C4["ida.py/ghidra.py"]
        C5["dump.cs"]
    end
    
    A1 --> B1
    A1 --> B3
    A2 --> B2
    B1 --> B3
    B2 --> B4
    B3 --> B4
    B4 --> C1
    B4 --> C2
    B4 --> C3
    B4 --> C4
    B4 --> C5
```

Sources: [Program.cs:254-274](), [README.md:31-72]()

## Automatic vs Manual Mode

Il2CppDumper operates in two modes:

### Automatic Mode

In automatic mode, the tool attempts to:
1. Parse the IL2CPP binary file
2. Detect metadata version
3. Locate code registration and metadata registration pointers
4. Map methods and types automatically

This is the default mode and works for most standard IL2CPP applications.

### Manual Mode

If automatic mode fails, the tool will prompt you to enter:
- CodeRegistration address
- MetadataRegistration address

These addresses are critical for the tool to correctly map methods and types in the binary.

Sources: [Program.cs:207-237](), [README.md:108-116]()

## Output Files

After successful execution, Il2CppDumper generates several output files:

| Output File | Description | Usage |
|-------------|-------------|-------|
| DummyDll/ | Folder containing restored DLL files | Use with .NET decompilers (dnSpy, ILSpy) |
| il2cpp.h | C/C++ header file with structure definitions | Reference for manual binary analysis |
| script.json | Contains metadata about methods and types | Used by IDA/Ghidra scripts |
| ida.py | Python script for IDA | Imports symbol and type information into IDA |
| ida_with_struct.py | Enhanced IDA script | Also imports structure information |
| ghidra.py | Python script for Ghidra | Imports symbol and type information into Ghidra |
| ghidra_with_struct.py | Enhanced Ghidra script | Also imports structure information |
| dump.cs | Decompiled C# code | Provides mappings between IL2CPP and original code |
| stringliteral.json | String literal information | Used by disassembler scripts |

The generation of some outputs can be controlled through configuration settings.

Sources: [Program.cs:254-274](), [README.md:31-72]()

## Configuration Options

The tool's behavior can be customized through the `config.json` file located in the same directory as the executable. Key configuration options include:

| Option | Default | Description |
|--------|---------|-------------|
| DumpMethod | true | Include method information in dump.cs |
| DumpField | true | Include field information in dump.cs |
| DumpProperty | true | Include property information in dump.cs |
| DumpAttribute | true | Include attribute information in dump.cs |
| GenerateDummyDll | true | Generate DummyDll folder with restored assemblies |
| GenerateStruct | true | Generate il2cpp.h with structure information |
| RequireAnyKey | true | Wait for key press before exiting |
| ForceIl2CppVersion | false | Override automatic IL2CPP version detection |
| ForceVersion | 16 | IL2CPP version to use when ForceIl2CppVersion is enabled |
| ForceDump | false | Force files to be treated as memory dumps |
| NoRedirectedPointer | false | Treat pointers in dumped files as unredirected |

Sources: [Config.cs:1-21](), [config.json:1-17](), [README.md:73-99]()

## Common File Format Detection

When you provide an IL2CPP binary, the tool automatically detects its format based on magic bytes:

```mermaid
flowchart TD
    A["IL2CPP Binary"] --> B{"Magic Number?"}
    B -->|"0x905A4D"| C["PE Format\n(Windows)"]
    B -->|"0x464c457f"| D{"32 or 64 bit?"}
    D -->|"32-bit"| E["ELF Format\n(Android 32-bit)"]
    D -->|"64-bit"| F["ELF64 Format\n(Android 64-bit)"]
    B -->|"0xFEEDFACE"| G["Mach-O Format\n(iOS 32-bit)"]
    B -->|"0xFEEDFACF"| H["Mach-O64 Format\n(iOS 64-bit)"]
    B -->|"0xCAFEBABE/\n0xBEBAFECA"| I["MachoFat Format\n(Universal Binary)"]
    B -->|"0x304F534E"| J["NSO Format\n(Nintendo Switch)"]
    B -->|"0x6D736100"| K["WebAssembly Format"]
```

Sources: [Program.cs:126-180]()

## Execution Example

Here's an example of running Il2CppDumper with command-line arguments:

1. Open a terminal/command prompt
2. Navigate to the Il2CppDumper directory
3. Run the command:
   ```
   Il2CppDumper.exe "C:\Games\UnityGame\GameAssembly.dll" "C:\Games\UnityGame\Data\il2cpp_data\Metadata\global-metadata.dat" "C:\OutputDir"
   ```
4. The tool will process the files and generate outputs in the specified directory

If running without arguments on Windows, you'll be prompted to select the files through dialog boxes.

Sources: [Program.cs:13-33](), [README.md:19-29]()

---

# Page: Core Architecture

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

# Page: Program Flow

# Program Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Il2CppDumper.csproj](Il2CppDumper/Il2CppDumper.csproj)
- [Il2CppDumper/Program.cs](Il2CppDumper/Program.cs)
- [Il2CppDumper/Utils/Il2CppExecutor.cs](Il2CppDumper/Utils/Il2CppExecutor.cs)

</details>



This document provides a detailed explanation of Il2CppDumper's execution flow, from initialization to output generation. It describes how the program processes files, detects formats, and generates outputs. For information about configuration options that affect the program's behavior, see [Configuration System](#2.2).

## Overview

Il2CppDumper follows a linear execution flow that processes IL2CPP binaries and metadata files to extract and reconstruct information from Unity games. The program reads these files, identifies their formats, processes their contents, and generates various outputs for reverse engineering purposes.

```mermaid
flowchart TD
    A["Program Entry"] --> B["Parse Arguments/Show Dialog"]
    B --> C["Initialize Files"]
    C --> D["Detect Binary Format"]
    D --> E["Search CodeRegistration/MetadataRegistration"]
    E --> F["Create Il2CppExecutor"]
    F --> G["Dump Process"]
    G --> H["Generate Outputs"]
    
    H --> H1["Structure Headers"]
    H --> H2["Dummy DLLs"]
    H --> H3["Disassembler Scripts"]
```

Sources: [Il2CppDumper/Program.cs:14-112]()

## Program Entry and Argument Processing

The execution begins in the `Main` method where Il2CppDumper processes command-line arguments to determine input files and output directory.

```mermaid
flowchart TD
    A["Main()"] --> B["Load config.json"]
    B --> C{"Command-line\narguments?"}
    C -->|"Help flag"| D["ShowHelp()"]
    C -->|"Files provided"| E["Process arguments"]
    C -->|"No arguments\n(Windows)"| F["Show file dialog"]
    
    E --> G["Identify il2cpp binary"]
    E --> H["Identify metadata.dat"]
    E --> I["Identify output directory"]
    
    F --> G
    
    G --> J{"Init()\nsuccessful?"}
    J -->|"Yes"| K["Dump()"]
    J -->|"No"| L["Error handling"]
```

Sources: [Il2CppDumper/Program.cs:14-106]()

The program accepts the following command-line arguments:
- IL2CPP binary file path
- global-metadata.dat file path
- Output directory (optional)

If no arguments are provided on Windows, the program shows file dialogs for selecting the required files.

## File Initialization

The `Init` method handles file loading and format detection. This is a critical part of the program flow as it determines how the binary is processed.

### Metadata Initialization

```mermaid
sequenceDiagram
    participant Program
    participant Metadata
    participant Il2Cpp
    
    Program->>Program: "Init()"
    Program->>Program: "Read metadata file"
    Program->>Metadata: "new Metadata(metadataBytes)"
    Note over Metadata: "Parse metadata headers and tables"
    Metadata-->>Program: "Return metadata object"
    Program->>Program: "Detect binary format"
    Program->>Il2Cpp: "Create appropriate format handler"
    Il2Cpp-->>Program: "Return Il2Cpp object"
    Program->>Il2Cpp: "SetProperties(version, metadataUsagesCount)"
    Program->>Il2Cpp: "Perform searches"
    Program-->>Program: "Return initialization result"
```

Sources: [Il2CppDumper/Program.cs:119-251]()

The initialization process:
1. Loads and parses the metadata file
2. Detects the IL2CPP binary format based on its magic number
3. Creates an appropriate binary format handler
4. Sets the IL2CPP properties (version, metadata usages count)
5. Performs searches to locate key data structures

## Binary Format Detection

The program identifies the binary format based on the first 4 bytes (magic number) of the file:

| Magic Number | Format | Description |
|--------------|--------|-------------|
| 0x905A4D | PE | Windows executables and DLLs |
| 0x464c457f | ELF/ELF64 | Linux, Android executables |
| 0xFEEDFACE | Macho | 32-bit macOS, iOS executables |
| 0xFEEDFACF | Macho64 | 64-bit macOS, iOS executables |
| 0xCAFEBABE/0xBEBAFECA | MachoFat | Universal macOS, iOS binaries |
| 0x304F534E | NSO | Nintendo Switch executables |
| 0x6D736100 | WebAssembly | WebAssembly modules |

Sources: [Il2CppDumper/Program.cs:126-179]()

## CodeRegistration and MetadataRegistration Search

Once the binary format is detected, Il2CppDumper searches for the `CodeRegistration` and `MetadataRegistration` structures, which contain pointers to all the necessary data:

```mermaid
flowchart TD
    A["PlusSearch()"] -->|"First attempt"| D{"Success?"}
    D -->|"No"| B["Search()"]
    B -->|"Second attempt"| E{"Success?"}
    E -->|"No"| C["SymbolSearch()"]
    C -->|"Third attempt"| F{"Success?"}
    F -->|"No"| G["Manual mode\nInput addresses"]
    
    D -->|"Yes"| Z["Initialize Il2Cpp"]
    E -->|"Yes"| Z
    F -->|"Yes"| Z
    G --> Z
```

Sources: [Il2CppDumper/Program.cs:207-236]()

The program attempts various search methods in sequence:
1. `PlusSearch`: Advanced search based on counting methods, types, and images
2. `Search`: Standard pattern-based search
3. `SymbolSearch`: Search based on debug symbols (if available)
4. Manual mode: Prompt user to input addresses if automatic methods fail

## Dumping Process

After successful initialization, the program starts the dumping process by creating an `Il2CppExecutor` and an `Il2CppDecompiler`:

```mermaid
sequenceDiagram
    participant Program
    participant Il2CppExecutor
    participant Il2CppDecompiler
    participant StructGenerator
    participant DummyAssemblyExporter
    
    Program->>Program: "Dump()"
    Program->>Il2CppExecutor: "new Il2CppExecutor(metadata, il2Cpp)"
    Program->>Il2CppDecompiler: "new Il2CppDecompiler(executor)"
    Program->>Il2CppDecompiler: "Decompile(config, outputDir)"
    Note over Il2CppDecompiler: "Generate dump.cs and script.json"
    
    alt GenerateStruct enabled
        Program->>StructGenerator: "new StructGenerator(executor)"
        Program->>StructGenerator: "WriteScript(outputDir)"
        Note over StructGenerator: "Generate il2cpp.h"
    end
    
    alt GenerateDummyDll enabled
        Program->>DummyAssemblyExporter: "Export(executor, outputDir, addToken)"
        Note over DummyAssemblyExporter: "Generate dummy DLLs"
    end
```

Sources: [Il2CppDumper/Program.cs:254-274](), [Il2CppDumper/Utils/Il2CppExecutor.cs:36-59]()

## Output Generation

Based on the configuration settings, Il2CppDumper generates various outputs:

1. **Core Outputs** (always generated):
   - `dump.cs`: Decompiled C# code reconstructed from metadata
   - `script.json`: Contains metadata for disassembler scripts

2. **Optional Outputs** (based on configuration):
   - `il2cpp.h`: C/C++ structure definitions (if `GenerateStruct` is enabled)
   - Dummy DLLs: Reconstructed .NET assemblies (if `GenerateDummyDll` is enabled)

Sources: [Il2CppDumper/Program.cs:254-274]()

## Relationship with Other Components

The Program class coordinates interactions between various components:

```mermaid
classDiagram
    Program -- Metadata : initializes
    Program -- Il2Cpp : initializes
    Program -- Il2CppExecutor : creates
    Program -- Il2CppDecompiler : creates
    Program -- StructGenerator : creates optionally
    Program -- DummyAssemblyExporter : uses optionally
    
    Il2CppExecutor -- Metadata : processes
    Il2CppExecutor -- Il2Cpp : processes
    
    Il2CppDecompiler -- Il2CppExecutor : uses
    StructGenerator -- Il2CppExecutor : uses
    DummyAssemblyExporter -- Il2CppExecutor : uses
    
    class Program {
        +Main(string[] args)
        -Init(string il2cppPath, string metadataPath, out Metadata, out Il2Cpp)
        -Dump(Metadata metadata, Il2Cpp il2Cpp, string outputDir)
    }
    
    class Il2CppExecutor {
        +Metadata metadata
        +Il2Cpp il2Cpp
        +GetTypeName()
        +GetSectionHelper()
    }
```

Sources: [Il2CppDumper/Program.cs:9-275](), [Il2CppDumper/Utils/Il2CppExecutor.cs:9-477]()

## Error Handling

Throughout the execution flow, Il2CppDumper uses a structured exception handling mechanism to catch and report errors:

1. **Initial validation**: Checks for required files and displays help if missing
2. **Try-catch blocks**: Wrap the initialization and dumping processes
3. **Format validation**: Verifies file magic numbers and throws exceptions for unsupported formats
4. **Search failure handling**: Falls back to manual mode if automatic searches fail

Sources: [Il2CppDumper/Program.cs:91-106](), [Il2CppDumper/Program.cs:207-236]()

## Complete Execution Flow

The following diagram illustrates the complete program execution flow:

```mermaid
flowchart TD
    START(["Start"]) --> A["Load configuration"]
    A --> B["Parse command-line arguments"]
    
    B --> C{"Arguments\nprovided?"}
    C -->|"Yes"| D["Process arguments"]
    C -->|"No"| E["Show file dialog"]
    
    D --> F{"Files\nvalid?"}
    E --> F
    
    F -->|"No"| G["Display error"]
    F -->|"Yes"| H["Initialize metadata"]
    
    H --> I["Detect binary format"]
    I --> J["Create format handler"]
    
    J --> K["Perform searches"]
    K --> L{"Search\nsuccessful?"}
    
    L -->|"No"| M["Manual input mode"]
    L -->|"Yes"| N["Create Il2CppExecutor"]
    M --> N
    
    N --> O["Execute dumping process"]
    O --> P["Generate dump.cs/script.json"]
    
    P --> Q{"GenerateStruct\nenabled?"}
    Q -->|"Yes"| R["Generate il2cpp.h"]
    Q -->|"No"| S{"GenerateDummyDll\nenabled?"}
    R --> S
    
    S -->|"Yes"| T["Generate dummy DLLs"]
    S -->|"No"| U["Complete"]
    T --> U
    
    G --> END(["End"])
    U --> END
```

Sources: [Il2CppDumper/Program.cs:14-274]()

## Performance Considerations

The performance of Il2CppDumper is influenced by several factors:

1. **File size**: Larger IL2CPP binaries and metadata files take longer to process
2. **Search method**: Automatic search methods may be time-consuming for complex binaries
3. **Output generation**: Generating dummy DLLs is typically more resource-intensive than other outputs
4. **Binary format**: Different formats may require different processing approaches

Sources: [Il2CppDumper/Program.cs:207-236](), [Il2CppDumper/Program.cs:254-274]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Config.cs](Il2CppDumper/Config.cs)
- [Il2CppDumper/Il2CppDumper.csproj](Il2CppDumper/Il2CppDumper.csproj)
- [Il2CppDumper/Program.cs](Il2CppDumper/Program.cs)
- [Il2CppDumper/config.json](Il2CppDumper/config.json)

</details>



## Overview

The Configuration System in Il2CppDumper provides customizable control over how the tool analyzes IL2CPP binaries and generates output files. Configuration settings determine which elements are included in the dumps, what types of output files are generated, and how the tool behaves during execution.

The configuration system uses a JSON file to store settings that affect the entire dumping process from binary analysis through output generation.

Sources: [Il2CppDumper/Config.cs:1-21](), [Il2CppDumper/config.json:1-17](), [Il2CppDumper/Program.cs:16]()

## Configuration File Location and Loading

Il2CppDumper loads its configuration from a `config.json` file located in the application's base directory. This file is included with the distribution and copied to the output directory during build (as specified in the project file).

```mermaid
flowchart LR
    A["Program Startup"] --> B["Load config.json"]
    B --> C["Deserialize to Config object"]
    C --> D["Use throughout execution"]
    
    subgraph "Files"
        E["config.json"] --> B
    end
```

The configuration is loaded early in the application's startup process in the `Main` method:

```csharp
config = JsonSerializer.Deserialize<Config>(File.ReadAllText(AppDomain.CurrentDomain.BaseDirectory + @"config.json"));
```

Sources: [Il2CppDumper/Program.cs:16](), [Il2CppDumper/Il2CppDumper.csproj:34-36]()

## Configuration Structure

The configuration is defined by the `Config` class in `Config.cs` and serialized to/from JSON. Below is a diagram showing the properties of the `Config` class grouped by their function:

```mermaid
classDiagram
    class Config {
        +bool DumpMethod
        +bool DumpField
        +bool DumpProperty
        +bool DumpAttribute
        +bool DumpFieldOffset
        +bool DumpMethodOffset
        +bool DumpTypeDefIndex
        +bool GenerateDummyDll
        +bool GenerateStruct
        +bool DummyDllAddToken
        +bool RequireAnyKey
        +bool ForceIl2CppVersion
        +double ForceVersion
        +bool ForceDump
        +bool NoRedirectedPointer
    }

    class "Dump Content Options" {
        Controls what information is
        included in the dump
    }

    class "Output Generation Options" {
        Controls what output files
        are generated
    }

    class "Behavior Options" {
        Controls program behavior
    }

    class "IL2CPP Version Options" {
        Controls version handling
    }

    Config --> "Dump Content Options" : Contains
    Config --> "Output Generation Options" : Contains
    Config --> "Behavior Options" : Contains
    Config --> "IL2CPP Version Options" : Contains
```

Sources: [Il2CppDumper/Config.cs:1-21](), [Il2CppDumper/config.json:1-17]()

## Configuration Options

### Dump Content Options

These options control what information is included in the dump output:

| Option | Default | Description |
|--------|---------|-------------|
| `DumpMethod` | `true` | Include method information in the dump |
| `DumpField` | `true` | Include field information in the dump |
| `DumpProperty` | `true` | Include property information in the dump |
| `DumpAttribute` | `true` | Include attribute information in the dump |
| `DumpFieldOffset` | `true` | Include field offset information in the dump |
| `DumpMethodOffset` | `true` | Include method offset information in the dump |
| `DumpTypeDefIndex` | `true` | Include type definition index information in the dump |

These options are primarily used by the `Il2CppDecompiler` class during the decompilation process.

### Output Generation Options

These options control what output files are generated:

| Option | Default | Description |
|--------|---------|-------------|
| `GenerateDummyDll` | `true` | Generate dummy DLLs with class/method definitions |
| `GenerateStruct` | `true` | Generate C structure header files (`il2cpp.h`) |
| `DummyDllAddToken` | `true` | Add metadata tokens to dummy DLLs for better integration with tools |

### Behavior Options

These options control program behavior:

| Option | Default | Description |
|--------|---------|-------------|
| `RequireAnyKey` | `true` | Wait for key press before exiting the program |
| `ForceDump` | `false` | Force dump mode regardless of file analysis |
| `NoRedirectedPointer` | `false` | Disable redirected pointer handling for ELF dumps |

### IL2CPP Version Options

These options control IL2CPP version handling:

| Option | Default | Description |
|--------|---------|-------------|
| `ForceIl2CppVersion` | `false` | Force a specific IL2CPP version instead of detecting it |
| `ForceVersion` | `16` | The IL2CPP version to force when `ForceIl2CppVersion` is `true` |

Sources: [Il2CppDumper/Config.cs:1-21](), [Il2CppDumper/config.json:1-17]()

## Default Configuration

The default configuration (from `config.json`) enables most dumping and output generation features:

```json
{
  "DumpMethod": true,
  "DumpField": true,
  "DumpProperty": true,
  "DumpAttribute": true,
  "DumpFieldOffset": true,
  "DumpMethodOffset": true,
  "DumpTypeDefIndex": true,
  "GenerateDummyDll": true,
  "GenerateStruct": true,
  "DummyDllAddToken": true,
  "RequireAnyKey": true,
  "ForceIl2CppVersion": false,
  "ForceVersion": 16,
  "ForceDump": false,
  "NoRedirectedPointer": false
}
```

Sources: [Il2CppDumper/config.json:1-17]()

## Configuration Usage Flow

The following diagram shows how configuration options affect the program's execution flow:

```mermaid
flowchart TD
    Start["Program Start"] --> LoadConfig["Load config.json"]
    LoadConfig --> Initialize["Initialize IL2CPP and Metadata"]
    
    Initialize --> CheckVersion{"ForceIl2CppVersion?"}
    CheckVersion -->|"Yes"| UseForced["Use ForceVersion"]
    CheckVersion -->|"No"| UseDetected["Use detected version"]
    
    UseForced --> Search["Search for code/metadata addresses"]
    UseDetected --> Search
    
    Search --> CheckDump{"ForceDump or detected dump?"}
    CheckDump -->|"Yes"| HandleDump["Handle as dump file"]
    CheckDump -->|"No"| ProcessNormally["Process as normal binary"]
    
    HandleDump --> CheckRedirect{"NoRedirectedPointer?"}
    CheckRedirect -->|"Yes"| SkipReload["Skip reload for ELF"]
    CheckRedirect -->|"No"| DoReload["Reload ELF if needed"]
    
    SkipReload --> Dumping["Dumping process"]
    DoReload --> Dumping
    ProcessNormally --> Dumping
    
    Dumping --> DecompileCS["Decompile C# code with dump options"]
    DecompileCS --> CheckStruct{"GenerateStruct?"}
    
    CheckStruct -->|"Yes"| GenStruct["Generate C structures (il2cpp.h)"]
    CheckStruct -->|"No"| CheckDummy{"GenerateDummyDll?"}
    GenStruct --> CheckDummy
    
    CheckDummy -->|"Yes"| GenDummy["Generate dummy DLLs with DummyDllAddToken setting"]
    CheckDummy -->|"No"| CheckKey{"RequireAnyKey?"}
    GenDummy --> CheckKey
    
    CheckKey -->|"Yes"| WaitKey["Wait for key press"]
    CheckKey -->|"No"| End["Program End"]
    WaitKey --> End
```

Sources: [Il2CppDumper/Program.cs:16](), [Il2CppDumper/Program.cs:107-111](), [Il2CppDumper/Program.cs:181-183](), [Il2CppDumper/Program.cs:184-204](), [Il2CppDumper/Program.cs:254-274]()

## Configuration Impact on Output Files

The configuration directly affects which output files are generated and what information they contain:

```mermaid
flowchart LR
    Config["Configuration Options"] --> DumpOptions["Dump Content Options"]
    Config --> OutputOptions["Output Generation Options"]
    
    DumpOptions --> Decompiler["Il2CppDecompiler.Decompile()"]
    OutputOptions --> StructGen["StructGenerator"]
    OutputOptions --> DllGen["DummyAssemblyExporter"]
    
    Decompiler --> DumpCS["dump.cs"]
    StructGen --> HeaderH["il2cpp.h"]
    DllGen --> DummyDLL["DummyDLL files"]
```

The decompiler uses dump content options to determine what information to include in the `dump.cs` file. The structure generator and dummy DLL generator are only called if their respective configuration options are enabled.

Sources: [Il2CppDumper/Program.cs:254-274]()

## Advanced Configuration Scenarios

### Forcing an IL2CPP Version

When working with IL2CPP binaries that have unusual or modified formats, the automatic version detection might not work correctly. In these cases, you can force a specific IL2CPP version:

1. Set `ForceIl2CppVersion` to `true`
2. Set `ForceVersion` to the appropriate version number (e.g., `16`, `24.3`)

This affects how memory structures are interpreted during the dumping process.

### Handling Dump Files

When processing memory dumps of IL2CPP applications (rather than the original binaries):

1. Set `ForceDump` to `true` if automatic dump detection fails
2. Consider setting `NoRedirectedPointer` to `true` for ELF dump files if you encounter issues with pointer redirection

### Customizing Output for Different Tools

The configuration allows you to tailor the output for integration with different reverse engineering tools:

1. Enable `GenerateStruct` to produce C headers for use with reverse engineering tools like IDA Pro or Ghidra
2. Enable `GenerateDummyDll` with `DummyDllAddToken` to create DLLs that can be loaded in .NET decompilers
3. Adjust the dump content options to focus on the specific information needed for your analysis

Sources: [Il2CppDumper/Program.cs:181-183](), [Il2CppDumper/Program.cs:184-204](), [Il2CppDumper/Program.cs:262-273]()

---

# Page: Executable Format Support

# Executable Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/ExecutableFormats/Elf.cs](Il2CppDumper/ExecutableFormats/Elf.cs)
- [Il2CppDumper/ExecutableFormats/Elf64.cs](Il2CppDumper/ExecutableFormats/Elf64.cs)
- [Il2CppDumper/ExecutableFormats/Macho.cs](Il2CppDumper/ExecutableFormats/Macho.cs)
- [Il2CppDumper/ExecutableFormats/Macho64.cs](Il2CppDumper/ExecutableFormats/Macho64.cs)
- [Il2CppDumper/ExecutableFormats/NSO.cs](Il2CppDumper/ExecutableFormats/NSO.cs)
- [Il2CppDumper/ExecutableFormats/PE.cs](Il2CppDumper/ExecutableFormats/PE.cs)

</details>



This document provides an overview of the various executable formats supported by Il2CppDumper, a tool designed to extract type and metadata information from compiled Unity IL2CPP applications. Il2CppDumper is capable of handling multiple executable formats to support extracting information from games and applications deployed across different platforms.

## Supported Executable Formats

Il2CppDumper supports extracting information from the following executable file formats:

| Format | Platforms | Class Name | Bit Architecture |
|--------|-----------|------------|------------------|
| PE | Windows | `PE` | 32-bit and 64-bit |
| ELF | Linux, Android | `Elf` | 32-bit |
| ELF64 | Linux, Android 64-bit | `Elf64` | 64-bit |
| Macho | iOS, macOS | `Macho` | 32-bit |
| Macho64 | iOS, macOS 64-bit | `Macho64` | 64-bit |
| NSO | Nintendo Switch | `NSO` | 64-bit |

Each executable format has its own specific parser in the codebase that handles the unique characteristics of the format.

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:1-139](), [Il2CppDumper/ExecutableFormats/Elf.cs:1-394](), [Il2CppDumper/ExecutableFormats/Elf64.cs:1-338](), [Il2CppDumper/ExecutableFormats/Macho.cs:1-210](), [Il2CppDumper/ExecutableFormats/Macho64.cs:1-289](), [Il2CppDumper/ExecutableFormats/NSO.cs:1-337]()

## Format Detection and Processing Flow

The following diagram illustrates how Il2CppDumper detects and processes different executable formats:

```mermaid
flowchart TD
    A["Program Initialization"] --> B["File Format Detection"]
    B --> C{"Determine Format"}
    C -->|PE Header| D["PE Format Handler"]
    C -->|ELF Header| E["ELF/ELF64 Format Handler"]
    C -->|Mach-O Header| F["Macho/Macho64 Format Handler"]
    C -->|NSO Header| G["NSO Format Handler"]
    
    D --> H["Process PE Format"]
    E --> I["Process ELF Format"]
    F --> J["Process Mach-O Format"]
    G --> K["Process NSO Format"]
    
    H --> L["Create Il2CppExecutor"]
    I --> L
    J --> L
    K --> L
    
    L --> M["Extract Metadata"]
    M --> N["Generate Output"]
```

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:12-45](), [Il2CppDumper/ExecutableFormats/Elf.cs:26-54](), [Il2CppDumper/ExecutableFormats/Elf64.cs:18-45](), [Il2CppDumper/ExecutableFormats/Macho.cs:17-67](), [Il2CppDumper/ExecutableFormats/Macho64.cs:17-66](), [Il2CppDumper/ExecutableFormats/NSO.cs:21-111]()

## Format Handlers Inheritance Structure

All executable format handlers in Il2CppDumper inherit from a common base class, which allows for polymorphic handling of different formats:

```mermaid
classDiagram
    Il2Cpp <|-- PE
    Il2Cpp <|-- Macho
    Il2Cpp <|-- Macho64
    Il2Cpp <|-- NSO
    ElfBase <|-- Elf
    ElfBase <|-- Elf64
    Il2Cpp <|-- ElfBase
    
    class Il2Cpp {
        <<abstract>>
        +ulong ImageBase
        +bool Is32Bit
        +ulong MapVATR(ulong addr)
        +ulong MapRTVA(ulong addr)
        +bool Search()
        +bool PlusSearch()
        +bool SymbolSearch()
        +ulong GetRVA(ulong pointer)
        +SectionHelper GetSectionHelper()
    }
    
    class ElfBase {
        <<abstract>>
        +ulong ImageBase
        #bool IsDumped
        #void Load()
        #bool CheckSection()
    }
    
    class PE {
        -SectionHeader[] sections
        +PE(Stream stream)
        +void LoadFromMemory(ulong addr)
    }
    
    class Elf {
        -Elf32_Ehdr elfHeader
        -Elf32_Phdr[] programSegment
        -Elf32_Dyn[] dynamicSection
        -Elf32_Sym[] symbolTable
        +Elf(Stream stream)
    }
    
    class Elf64 {
        -Elf64_Ehdr elfHeader
        -Elf64_Phdr[] programSegment
        -Elf64_Dyn[] dynamicSection
        -Elf64_Sym[] symbolTable
        +Elf64(Stream stream)
    }
    
    class Macho {
        -List~MachoSection~ sections
        -ulong vmaddr
        +Macho(Stream stream)
    }
    
    class Macho64 {
        -List~MachoSection64Bit~ sections
        -ulong vmaddr
        +Macho64(Stream stream)
    }
    
    class NSO {
        -NSOHeader header
        -bool isTextCompressed
        -bool isRoDataCompressed
        -bool isDataCompressed
        +NSO(Stream stream)
        +NSO UnCompress()
    }
```

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:8-138](), [Il2CppDumper/ExecutableFormats/Elf.cs:9-393](), [Il2CppDumper/ExecutableFormats/Elf64.cs:9-336](), [Il2CppDumper/ExecutableFormats/Macho.cs:10-209](), [Il2CppDumper/ExecutableFormats/Macho64.cs:10-287](), [Il2CppDumper/ExecutableFormats/NSO.cs:9-335]()

## Address Mapping System

One of the key functions of the executable format handlers is mapping between virtual addresses and file offsets. Each format implements these methods according to its specific memory layout:

```mermaid
flowchart LR
    subgraph "Address Mapping System"
        A["Virtual Address"] -->|"MapVATR()"| B["File Offset"]
        B -->|"MapRTVA()"| A
    end
    
    subgraph "Virtual Memory Space"
        C["Code Section"]
        D["Data Section"]
        E["BSS Section"]
    end
    
    subgraph "File Structure"
        F["File Header"]
        G["Section Table"]
        H["Raw Data"]
    end
    
    A --- C
    A --- D
    A --- E
    B --- F
    B --- G
    B --- H
```

The `MapVATR` method maps a virtual address to a raw file offset, while the `MapRTVA` method performs the reverse operation. These methods are essential for navigating between memory addresses referenced in the binary and their actual location in the file.

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:57-76](), [Il2CppDumper/ExecutableFormats/Elf.cs:80-94](), [Il2CppDumper/ExecutableFormats/Elf64.cs:71-85](), [Il2CppDumper/ExecutableFormats/Macho.cs:77-91](), [Il2CppDumper/ExecutableFormats/Macho64.cs:69-90](), [Il2CppDumper/ExecutableFormats/NSO.cs:203-217]()

## Search Strategies

Il2CppDumper implements multiple search strategies to locate the critical `CodeRegistration` and `MetadataRegistration` structures in each executable format:

| Search Method | Description | Formats |
|---------------|-------------|---------|
| `Search()` | Pattern-based search for specific byte sequences | Macho, Macho64, Elf |
| `PlusSearch()` | Section-based search using heuristics | All formats |
| `SymbolSearch()` | Symbol table lookup for known symbol names | Elf, Elf64 |

### Pattern-Based Search

For formats like Macho and Elf, Il2CppDumper can search for specific byte patterns that indicate the location of the registration structures.

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:93-175](), [Il2CppDumper/ExecutableFormats/Macho64.cs:93-237](), [Il2CppDumper/ExecutableFormats/Elf.cs:96-150]()

### Symbol-Based Search

For ELF formats, Il2CppDumper can locate the registration structures by searching for specific symbols in the symbol table:

```mermaid
flowchart TD
    A["Start Symbol Search"] --> B["Read Dynamic Symbol Table"]
    B --> C["Iterate Through Symbols"]
    C --> D{"Symbol Name?"}
    D -->|"g_CodeRegistration"| E["Store Code Registration Address"]
    D -->|"g_MetadataRegistration"| F["Store Metadata Registration Address"]
    D -->|"Other"| C
    E --> G{"Both Addresses Found?"}
    F --> G
    G -->|"Yes"| H["Initialize with Found Addresses"]
    G -->|"No"| I["Return Failure"]
```

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:160-188](), [Il2CppDumper/ExecutableFormats/Elf64.cs:100-128]()

### Section-Based Search

All formats implement a `PlusSearch` method that uses the `SectionHelper` to scan through executable sections looking for signatures of the registration structures:

```mermaid
flowchart LR
    A["Start PlusSearch"] --> B["Create SectionHelper"]
    B --> C["Set Executable Sections"]
    C --> D["Set Data Sections"]
    D --> E["Find CodeRegistration"]
    E --> F["Find MetadataRegistration"]
    F --> G["Initialize with Found Addresses"]
```

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:83-89](), [Il2CppDumper/ExecutableFormats/Elf.cs:152-158](), [Il2CppDumper/ExecutableFormats/Elf64.cs:92-98](), [Il2CppDumper/ExecutableFormats/Macho.cs:177-183](), [Il2CppDumper/ExecutableFormats/Macho64.cs:239-245](), [Il2CppDumper/ExecutableFormats/NSO.cs:224-230]()

## Format-Specific Features

### PE Format

The PE format handler supports both 32-bit and 64-bit Windows executables. It includes functionality for:

- Parsing the DOS header, PE header, and optional header
- Working with section tables
- Mapping between virtual addresses and file offsets
- Handling memory-dumped executables

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:1-139]()

### ELF Format

The ELF format handlers (both 32-bit and 64-bit) support Linux and Android executables. They include functionality for:

- Parsing the ELF header, program headers, and section headers
- Working with dynamic sections and symbol tables
- Handling relocations
- Detecting protection mechanisms
- Handling memory-dumped executables

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:1-394](), [Il2CppDumper/ExecutableFormats/Elf64.cs:1-338]()

### Mach-O Format

The Mach-O format handlers (both 32-bit and 64-bit) support macOS and iOS executables. They include functionality for:

- Parsing the Mach-O header and load commands
- Working with segments and sections
- Handling specific ARM architecture features
- Detecting encrypted executables

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:1-210](), [Il2CppDumper/ExecutableFormats/Macho64.cs:1-289]()

### NSO Format

The NSO format handler supports Nintendo Switch executables. It includes specialized functionality for:

- Parsing the NSO header
- Handling compressed segments (text, rodata, data)
- Decompressing segments using LZ4
- Applying relocations

Sources: [Il2CppDumper/ExecutableFormats/NSO.cs:1-337]()

## Section Helpers

Each format provides a `GetSectionHelper` method that creates a `SectionHelper` object with information about the executable's sections. This helper is used during the search process to locate the registration structures.

```mermaid
flowchart TD
    A["GetSectionHelper()"] --> B["Create SectionHelper Instance"]
    B --> C["Categorize Sections"]
    C -->|"Executable"| D["Set Executive Sections"]
    C -->|"Data"| E["Set Data Sections"]
    C -->|"BSS"| F["Set BSS Sections"]
    D --> G["Return SectionHelper"]
    E --> G
    F --> G
```

The `SectionHelper` divides the executable's sections into three categories:
- Executable sections: Containing code
- Data sections: Containing initialized data
- BSS sections: Containing uninitialized data

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:101-125](), [Il2CppDumper/ExecutableFormats/Elf.cs:361-392](), [Il2CppDumper/ExecutableFormats/Elf64.cs:304-335](), [Il2CppDumper/ExecutableFormats/Macho.cs:195-205](), [Il2CppDumper/ExecutableFormats/Macho64.cs:257-267](), [Il2CppDumper/ExecutableFormats/NSO.cs:325-332]()

## Relocation Processing

Some format handlers include relocation processing to handle memory-mapped executables:

```mermaid
flowchart TD
    A["Start Relocation Processing"] --> B["Read Relocation Tables"]
    B --> C["Iterate Through Relocations"]
    C --> D{"Relocation Type?"}
    D --> E["Apply Appropriate Relocation"]
    E --> C
    C -->|"Done"| F["Finish Relocation Processing"]
```

This is particularly important for formats like ELF and NSO, where symbols might be relocated at runtime.

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:243-273](), [Il2CppDumper/ExecutableFormats/Elf64.cs:183-216](), [Il2CppDumper/ExecutableFormats/NSO.cs:167-201]()

## Conclusion

Il2CppDumper's executable format support enables it to work with Unity IL2CPP applications across multiple platforms. Each format handler implements the necessary functionality to parse the format-specific structures, map addresses, and locate the critical code and metadata registration information needed for further analysis.

For more information on how Il2CppDumper processes the extracted metadata, see [Metadata Processing](#4).

---

# Page: ELF Format Handling

# ELF Format Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Attributes/ArrayLengthAttribute.cs](Il2CppDumper/Attributes/ArrayLengthAttribute.cs)
- [Il2CppDumper/ExecutableFormats/Elf.cs](Il2CppDumper/ExecutableFormats/Elf.cs)
- [Il2CppDumper/ExecutableFormats/Elf64.cs](Il2CppDumper/ExecutableFormats/Elf64.cs)
- [Il2CppDumper/ExecutableFormats/ElfClass.cs](Il2CppDumper/ExecutableFormats/ElfClass.cs)
- [Il2CppDumper/ExecutableFormats/PEClass.cs](Il2CppDumper/ExecutableFormats/PEClass.cs)

</details>



## Purpose and Scope

This document details how Il2CppDumper parses and processes Executable and Linkable Format (ELF) files used by Unity games with IL2CPP backend on Linux, Android, and other Unix-like platforms. The ELF format handling component is responsible for reading both 32-bit and 64-bit ELF executables, locating IL2CPP metadata within them, and providing address translation services for the rest of the system.

For information about other executable formats supported by Il2CppDumper, see [Executable Format Support](#3), [Mach-O Format Handling](#3.2), [PE Format Handling](#3.3), and [NSO Format Handling](#3.4).

## ELF Format in Il2CppDumper

Il2CppDumper implements two main classes for handling ELF formats:

1. `Elf` - Processes 32-bit ELF files
2. `Elf64` - Processes 64-bit ELF files

Both classes inherit from the `ElfBase` abstract class, which in turn inherits from `Il2CppBinary`. This inheritance provides a consistent interface for all executable formats within the system.

### ELF Class Hierarchy

```mermaid
classDiagram
    Il2CppBinary <|-- ElfBase
    ElfBase <|-- Elf
    ElfBase <|-- Elf64
    
    class Il2CppBinary {
        <<abstract>>
        +bool Is32Bit
        +ulong ImageBase
        +bool IsDumped
        +ulong Search()
        +ulong PlusSearch()
        +ulong SymbolSearch()
        +ulong GetRVA()
    }
    
    class ElfBase {
        <<abstract>>
        #void Load()
        #bool CheckSection()
        +ulong MapVATR()
        +ulong MapRTVA()
    }
    
    class Elf {
        -Elf32_Ehdr elfHeader
        -Elf32_Phdr[] programSegment
        -Elf32_Dyn[] dynamicSection
        -Elf32_Sym[] symbolTable
        -Elf32_Shdr[] sectionTable
        +Elf(Stream stream)
        +SectionHelper GetSectionHelper()
    }
    
    class Elf64 {
        -Elf64_Ehdr elfHeader
        -Elf64_Phdr[] programSegment
        -Elf64_Dyn[] dynamicSection
        -Elf64_Sym[] symbolTable
        -Elf64_Shdr[] sectionTable
        +Elf64(Stream stream)
        +SectionHelper GetSectionHelper()
    }
```

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:9-10](), [Il2CppDumper/ExecutableFormats/Elf64.cs:9-10]()

## ELF Data Structures

Il2CppDumper defines comprehensive classes for representing ELF file structures in `ElfClass.cs`. The key structures include:

### 32-bit ELF Structures
- `Elf32_Ehdr` - ELF header
- `Elf32_Phdr` - Program header
- `Elf32_Shdr` - Section header
- `Elf32_Sym` - Symbol table entry
- `Elf32_Dyn` - Dynamic section entry
- `Elf32_Rel` - Relocation entry

### 64-bit ELF Structures
- `Elf64_Ehdr` - 64-bit ELF header
- `Elf64_Phdr` - 64-bit Program header
- `Elf64_Shdr` - 64-bit Section header
- `Elf64_Sym` - 64-bit Symbol table entry
- `Elf64_Dyn` - 64-bit Dynamic section entry
- `Elf64_Rela` - 64-bit Relocation entry with addend

### ELF Constants

The `ElfConstants` static class defines important constants for ELF processing, including:

- Machine types (`EM_386`, `EM_ARM`, `EM_X86_64`, `EM_AARCH64`)
- Program header types (`PT_LOAD`, `PT_DYNAMIC`)
- Program header flags (`PF_X`)
- Dynamic section tags (`DT_PLTGOT`, `DT_HASH`, etc.)
- Relocation types for various architectures

Sources: [Il2CppDumper/ExecutableFormats/ElfClass.cs:1-197]()

## ELF Parsing Process

When an ELF file is loaded, the following process occurs:

```mermaid
flowchart TD
    A["Constructor Called\n(Elf/Elf64)"] --> B["Load()"]
    B --> C["Read ELF Header"]
    C --> D["Read Program Headers"]
    D --> E{"Is Dumped?"}
    E -->|"Yes"| F["Fix Program Segments"]
    E -->|"No"| G["Continue Parsing"]
    F --> G
    G --> H["Read Dynamic Section"]
    H --> I{"Is Dumped?"}
    I -->|"Yes"| J["Fix Dynamic Section"]
    I -->|"No"| K["Continue Parsing"]
    J --> K
    K --> L["Read Symbol Table"]
    L --> M{"Is Dumped?"}
    M -->|"No"| N["Process Relocations"]
    M -->|"Yes"| O["Skip Relocations"]
    N --> P["Check Protection"]
    O --> Q["Ready for Use"]
    P --> Q
```

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:23-54](), [Il2CppDumper/ExecutableFormats/Elf64.cs:23-45]()

### Key Steps in the Loading Process:

1. **Reading ELF Header**: The ELF header contains information about the file type, machine architecture, entry point, and offsets to other headers.

2. **Reading Program Headers**: Program headers describe segments in the file that are needed for execution.

3. **Handling Dumped Files**: If the file is a memory dump, the program and dynamic sections are fixed to account for address shifting.

4. **Reading the Dynamic Section**: Contains information needed for dynamic linking.

5. **Reading the Symbol Table**: Contains symbols (functions and variables) defined or referenced in the program.

6. **Processing Relocations**: Applies relocations to fix addresses in the binary.

7. **Protection Detection**: Checks for signs that the binary might be protected.

## Address Translation

One of the key functions of the ELF format handlers is translating between different types of addresses:

### Virtual Address to Raw Offset (MapVATR)

Converts a virtual memory address to a file offset, which is essential for reading data from the file based on memory addresses found in the binary.

```mermaid
flowchart LR
    A["Virtual Address"] --> B["Find containing\nProgram Header"]
    B --> C["Calculate offset\nwithin segment"]
    C --> D["Return raw\nfile offset"]
    
    subgraph "Virtual Memory Space"
        A
    end
    
    subgraph "File Space"
        D
    end
```

Implementation in Elf class:
```
public override ulong MapVATR(ulong addr)
{
    var phdr = programSegment.First(x => addr >= x.p_vaddr && addr <= x.p_vaddr + x.p_memsz);
    return addr - phdr.p_vaddr + phdr.p_offset;
}
```

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:80-84](), [Il2CppDumper/ExecutableFormats/Elf64.cs:71-75]()

### Raw Offset to Virtual Address (MapRTVA)

Converts a file offset to its corresponding virtual memory address, which is useful when working with data found at specific file offsets.

```mermaid
flowchart LR
    A["Raw File Offset"] --> B["Find containing\nProgram Header"]
    B --> C["Calculate address\nwithin segment"]
    C --> D["Return virtual\naddress"]
    
    subgraph "File Space"
        A
    end
    
    subgraph "Virtual Memory Space"
        D
    end
```

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:86-94](), [Il2CppDumper/ExecutableFormats/Elf64.cs:77-85]()

## IL2CPP Code Registration Finding Methods

The ELF format handlers implement three different strategies for finding IL2CPP code and metadata registrations:

### 1. Symbol Search

Searches the ELF symbol table for `g_CodeRegistration` and `g_MetadataRegistration` symbols:

```mermaid
flowchart TD
    A["SymbolSearch()"] --> B["Get Dynamic String Table"]
    B --> C["Loop Through Symbol Table"]
    C --> D{"Found\ng_CodeRegistration?"}
    D -->|"Yes"| E["Store Code Registration\nAddress"]
    D -->|"No"| C
    C --> F{"Found\ng_MetadataRegistration?"}
    F -->|"Yes"| G["Store Metadata Registration\nAddress"]
    F -->|"No"| C
    E --> H{"Both Addresses\nFound?"}
    G --> H
    H -->|"Yes"| I["Initialize IL2CPP\nExecutor"]
    H -->|"No"| J["Return Failure"]
    I --> K["Return Success"]
```

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:160-188](), [Il2CppDumper/ExecutableFormats/Elf64.cs:100-128]()

### 2. Plus Search

Uses the `SectionHelper` to find code and metadata registrations based on patterns in different sections:

```mermaid
flowchart LR
    A["PlusSearch()"] --> B["Create SectionHelper"]
    B --> C["Find Code Registration"]
    C --> D["Find Metadata Registration"]
    D --> E["Initialize with\nfound addresses"]
```

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:152-158](), [Il2CppDumper/ExecutableFormats/Elf64.cs:92-98]()

### 3. Pattern Search (32-bit only)

The 32-bit `Elf` class also implements a regular `Search()` method that looks for specific ARM/x86 instruction patterns to locate the registrations:

```mermaid
flowchart TD
    A["Search()"] --> B["Get Global Offset Table"]
    B --> C["Find Executable Segments"]
    C --> D["Scan for Specific\nInstruction Pattern"]
    D --> E{"Found\nPattern?"}
    E -->|"Yes"| F["Extract Registration\nAddresses"]
    E -->|"No"| G["Return Failure"]
    F --> H["Initialize with\nfound addresses"]
    H --> I["Return Success"]
```

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:96-150]()

## Relocation Processing

For non-dumped ELF files, relocations need to be processed to fix up addresses:

```mermaid
flowchart LR
    A["RelocationProcessing()"] --> B["Find Relocation Table"]
    B --> C["Loop Through\nRelocations"]
    C --> D{"Determine\nRelocation Type"}
    D --> E["Apply Relocation\nto Binary"]
```

The 32-bit and 64-bit implementations handle different relocation types:

- 32-bit: `R_386_32` for x86 and `R_ARM_ABS32` for ARM
- 64-bit: `R_AARCH64_ABS64`, `R_AARCH64_RELATIVE` for AArch64 and `R_X86_64_64`, `R_X86_64_RELATIVE` for x86-64

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:243-272](), [Il2CppDumper/ExecutableFormats/Elf64.cs:183-215]()

## Protection Detection

Both ELF classes implement protection detection to warn the user if the binary might be protected:

```mermaid
flowchart TD
    A["CheckProtection()"] --> B{"Has .init_proc?"}
    B -->|"Yes"| C["Warning: Found .init_proc"]
    B -->|"No"| D{"Has JNI_OnLoad?"}
    D -->|"Yes"| E["Warning: Found JNI_OnLoad"]
    D -->|"No"| F{"Has SHT_LOUSER\nSection?"}
    F -->|"Yes"| G["Warning: Found SHT_LOUSER section"]
    F -->|"No"| H["Return False (Not Protected)"]
    C --> I["Return True (Possibly Protected)"]
    E --> I
    G --> I
```

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:275-307](), [Il2CppDumper/ExecutableFormats/Elf64.cs:218-250]()

## Integration with SectionHelper

The ELF handlers categorize program segments into different section types for use by the `SectionHelper`:

```mermaid
flowchart TD
    A["GetSectionHelper()"] --> B["Categorize Program\nSegments"]
    B --> C["Create Lists for Data\nand Executable Segments"]
    C --> D["Loop Through\nProgram Segments"]
    D --> E{"Check Segment\nFlags"}
    E -->|"Executable (PF_X)"| F["Add to Exec List"]
    E -->|"Writable/Readable"| G["Add to Data List"]
    F --> H["Create SectionHelper"]
    G --> H
    H --> I["Set Section Types"]
    I --> J["Return SectionHelper"]
```

The categorization is based on the program header flags:
- Flags with execute permission (`PF_X`) go to the executable list
- Flags with write/read permissions go to the data list
- The same data list is used for both Data and BSS section types

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:361-392](), [Il2CppDumper/ExecutableFormats/Elf64.cs:304-335]()

## ELF Format Differences

Here's a comparison of the main differences between 32-bit and 64-bit ELF handling in Il2CppDumper:

| Feature | 32-bit ELF | 64-bit ELF |
|---------|------------|------------|
| Main Class | `Elf` | `Elf64` |
| Pointer Size | 4 bytes | 8 bytes |
| Header Structure | `Elf32_Ehdr` | `Elf64_Ehdr` |
| Program Header | `Elf32_Phdr` | `Elf64_Phdr` |
| Relocation Type | `Elf32_Rel` | `Elf64_Rela` (with addend) |
| Pattern Search | Implemented | Not implemented |
| Supported Architectures | x86, ARM | x86-64, AArch64 |
| Fixed Program Segment Offset | 32u + 4u | 56u + 8u |
| Fixed Dynamic Section Offset | 8 | 16 |

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs](), [Il2CppDumper/ExecutableFormats/Elf64.cs](), [Il2CppDumper/ExecutableFormats/ElfClass.cs]()

## Summary

The ELF format handling component of Il2CppDumper provides comprehensive support for processing both 32-bit and 64-bit ELF executables. It implements address translation, symbol searching, relocation processing, and protection detection, all of which are essential for extracting IL2CPP metadata from ELF files.

When working with ELF executables, the system will automatically select the appropriate handler based on the ELF header's `ei_class` field, ensuring proper handling of both 32-bit and 64-bit binaries.

---

# Page: Mach-O Format Handling

# Mach-O Format Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/ExecutableFormats/Macho.cs](Il2CppDumper/ExecutableFormats/Macho.cs)
- [Il2CppDumper/ExecutableFormats/Macho64.cs](Il2CppDumper/ExecutableFormats/Macho64.cs)
- [Il2CppDumper/ExecutableFormats/MachoFat.cs](Il2CppDumper/ExecutableFormats/MachoFat.cs)
- [Il2CppDumper/Outputs/DummyAssemblyExporter.cs](Il2CppDumper/Outputs/DummyAssemblyExporter.cs)

</details>



## Purpose and Scope

This document details how Il2CppDumper parses and processes Mach-O executable formats, which are used in macOS and iOS platforms. The document covers the implementation of 32-bit Mach-O, 64-bit Mach-O, and Fat Mach-O (universal binary) format handlers, along with their methods for address mapping and locating IL2CPP structures. For information about other executable formats supported by Il2CppDumper, see [Executable Format Support](#3).

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:1-10](), [Il2CppDumper/ExecutableFormats/Macho64.cs:1-10]()

## Mach-O Format Overview

The Mach-O (Mach Object) format is the executable file format used in Apple operating systems. Il2CppDumper provides support for three variants:

1. **32-bit Mach-O** - Standard 32-bit format for older iOS applications
2. **64-bit Mach-O** - 64-bit format for modern macOS and iOS applications
3. **Fat Mach-O** - Universal binary format containing multiple architecture versions

Mach-O files consist of a header followed by load commands and data segments. The critical sections for IL2CPP extraction include:

- **__TEXT** segment - Contains executable code
- **__mod_init_func** section - Contains pointers to initialization functions
- **__const** section - Contains constant data like IL2CPP metadata

### Mach-O Structure in Il2CppDumper

```mermaid
classDiagram
    class "BinaryStream" {
        <<base class>>
        +long Position
        +Stream Stream
        +Read() methods
    }
    
    class "Il2Cpp" {
        <<abstract base class>>
        +ulong[] methodPointers
        +Init(codeRegistration, metadataRegistration)
        +MapVATR(addr) ulong
        +MapRTVA(addr) ulong
        +Search() bool
        +PlusSearch() bool
    }
    
    class "Macho" {
        <<32-bit handler>>
        -List~MachoSection~ sections
        -byte[] FeatureBytes1
        -byte[] FeatureBytes2
        -ulong vmaddr
        +Macho(Stream)
        +Search() bool
        +GetSectionHelper() SectionHelper
    }
    
    class "Macho64" {
        <<64-bit handler>>
        -List~MachoSection64Bit~ sections
        -byte[] FeatureBytes1
        -byte[] FeatureBytes2
        -ulong vmaddr
        +Macho64(Stream)
        +Search() bool
        +GetSectionHelper() SectionHelper
    }
    
    class "MachoFat" {
        <<universal binary>>
        +Fat[] fats
        +MachoFat(Stream)
        +GetMacho(index) byte[]
    }
    
    BinaryStream <|-- Il2Cpp
    Il2Cpp <|-- Macho
    Il2Cpp <|-- Macho64
    BinaryStream <|-- MachoFat
```

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:10-16](), [Il2CppDumper/ExecutableFormats/Macho64.cs:10-16](), [Il2CppDumper/ExecutableFormats/MachoFat.cs:6-9]()

## Implementation Details

### Macho and Macho64 Classes

Both `Macho` and `Macho64` classes inherit from the abstract `Il2Cpp` class and implement file format-specific parsing and address mapping. They maintain lists of sections found in the Mach-O file:

- `Macho` uses a list of `MachoSection` objects for 32-bit files
- `Macho64` uses a list of `MachoSection64Bit` objects for 64-bit files

The key differences are in memory address widths and specific parsing patterns used for finding IL2CPP structures.

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:10-16](), [Il2CppDumper/ExecutableFormats/Macho64.cs:10-16]()

### MachoFat Class

The `MachoFat` class handles universal binaries that contain multiple architecture versions of the same executable. It allows extraction of individual Mach-O binaries from the Fat binary container:

```mermaid
flowchart TD
    A["MachoFat Parser"] -->|"Parse Fat Header"| B["Read Architecture Count"]
    B --> C["Extract Architecture Info"]
    C --> D["Store Fat Entries"]
    D --> E["Extract Individual Mach-O File"]
    E --> F["Create Macho/Macho64 Instance"]
```

Sources: [Il2CppDumper/ExecutableFormats/MachoFat.cs:6-36]()

## Parsing Process

### Constructor Operations

When a Mach-O file is loaded, the constructor performs these operations:

1. Skips the magic number and file type
2. Reads number of load commands
3. Iterates through each load command
4. For segment commands (LC_SEGMENT/LC_SEGMENT_64):
   - Extracts segment name
   - For the `__TEXT` segment, stores the base virtual memory address
   - Reads section information within each segment
5. Checks for encryption (LC_ENCRYPTION_INFO/LC_ENCRYPTION_INFO_64)

The parsing process is slightly different between 32-bit and 64-bit variants due to different field sizes.

```mermaid
flowchart TD
    A["Constructor"] --> B["Skip Header Information"]
    B --> C["Read Command Count"]
    C --> D{"Iterate Commands"}
    D --> E{"Command Type?"}
    E -->|"LC_SEGMENT/LC_SEGMENT_64"| F["Parse Segment"]
    F --> G["Store __TEXT vmaddr"]
    F --> H["Parse Sections"]
    E -->|"LC_ENCRYPTION_INFO/LC_ENCRYPTION_INFO_64"| I["Check Encryption Status"]
    I -->|"Encrypted"| J["Error: Cannot Process"]
    D -->|"Finished"| K["Initialization Complete"]
```

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:17-68](), [Il2CppDumper/ExecutableFormats/Macho64.cs:17-67]()

### Section Handling

Sections are stored in a list and categorized by their names and flags. Important sections include:

- `__mod_init_func`: Contains pointers to initialization functions
- `__const`: Contains constant data including IL2CPP metadata structures
- `__cstring`: Contains string literals
- `__data`: Contains initialized data
- `__bss`: Contains uninitialized data

The section information is used later for address mapping and structure location.

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:43-55](), [Il2CppDumper/ExecutableFormats/Macho64.cs:42-55]()

## Address Mapping

Mach-O handlers provide three important address mapping functions:

1. **MapVATR (Virtual Address to Raw)**: Converts a virtual memory address to a file offset
2. **MapRTVA (Raw to Virtual Address)**: Converts a file offset to a virtual memory address
3. **GetRVA (Get Relative Virtual Address)**: Gets the RVA from a virtual address by subtracting the base address

These functions are crucial for navigating between memory addresses (used in code) and file offsets (used when reading the file).

```mermaid
flowchart LR
    A["Virtual Address (VA)"] -->|"MapVATR"| B["File Offset (Raw)"]
    B -->|"MapRTVA"| A
    A -->|"GetRVA"| C["Relative Virtual Address (RVA)"]
    
    subgraph "Address Types"
        A
        B
        C
    end
```

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:77-91](), [Il2CppDumper/ExecutableFormats/Macho64.cs:69-91]()

### Address Mapping Implementation

The mapping functions are implemented by finding the appropriate section that contains the given address:

```
MapVATR: addr → (addr - section.addr + section.offset)
MapRTVA: addr → (addr - section.offset + section.addr)
GetRVA: pointer → (pointer - vmaddr)
```

The `Macho64` class also includes special handling for 64-bit pointers that extend beyond the 32-bit address space in the `ReadUIntPtr` method.

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:77-91](), [Il2CppDumper/ExecutableFormats/Macho64.cs:69-91](), [Il2CppDumper/ExecutableFormats/Macho64.cs:271-286]()

## IL2CPP Structure Location

### Search Method

Both `Macho` and `Macho64` classes implement a `Search` method to locate the CodeRegistration and MetadataRegistration structures, which are essential for IL2CPP metadata extraction. The search strategies vary based on the IL2CPP version:

1. For `Macho` (32-bit):
   - Searches the `__mod_init_func` section for initialization functions
   - Looks for specific byte patterns (`FeatureBytes1` and `FeatureBytes2`)
   - Uses ARM instruction decoding to find pointers to IL2CPP structures

2. For `Macho64` (64-bit):
   - Uses different search patterns for IL2CPP versions below 23, version 23, and versions 24+
   - Uses ARM64 instruction decoding (ADRP, ADD, ADR instructions)
   - Locates the CodeRegistration and MetadataRegistration addresses

```mermaid
flowchart TD
    A["Search()"] --> B["Find __mod_init_func Section"]
    B --> C["Read Function Pointers"]
    C --> D{"For Each Pointer"}
    D --> E{"Check Version-specific Patterns"}
    E -->|"Pattern Matched"| F["Decode ARM Instructions"]
    F --> G["Extract CodeRegistration Address"]
    F --> H["Extract MetadataRegistration Address"]
    G --> I["Initialize IL2CPP Structures"]
    H --> I
    I --> J["Return Success"]
    E -->|"No Match"| D
    D -->|"All Checked, No Match"| K["Return Failure"]
```

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:93-175](), [Il2CppDumper/ExecutableFormats/Macho64.cs:93-237]()

### Version-Specific Patterns

The search method uses different byte patterns and code flow analysis depending on the IL2CPP version:

- For 32-bit Mach-O:
  - Version < 21: Uses a specific pattern and offset calculation
  - Version ≥ 21: Uses a modified offset calculation

- For 64-bit Mach-O:
  - Version < 23: Uses one pattern of ARM64 instructions
  - Version = 23: Uses a different instruction sequence
  - Version ≥ 24: Uses yet another variation of the instruction sequence

This version-specific approach is necessary due to changes in how Unity's IL2CPP compiler generates the initialization code across different versions.

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:95-174](), [Il2CppDumper/ExecutableFormats/Macho64.cs:94-228]()

## Alternative Search Methods

When the primary search method fails, Il2CppDumper provides fallback options:

### PlusSearch Method

Both `Macho` and `Macho64` implement a `PlusSearch` method that uses a more general section-based approach:

1. Creates a `SectionHelper` with information about method count, type definitions, and image count
2. Uses the helper to scan sections for IL2CPP structure patterns
3. Initializes with found addresses using `AutoPlusInit`

This method is more versatile but potentially slower than the primary search.

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:177-183](), [Il2CppDumper/ExecutableFormats/Macho64.cs:239-245]()

### Section Helper Integration

The `GetSectionHelper` method prepares sections for scanning:

1. Identifies code sections (with flag `0x80000400`)
2. Identifies data sections (`__const`, `__cstring`, `__data`)
3. Identifies BSS sections (with flag `1`)
4. Creates a `SectionHelper` with these categorized sections

The section helper then scans these sections to find IL2CPP structures.

```mermaid
flowchart TD
    A["GetSectionHelper()"] --> B["Identify Section Types"]
    B --> C["Code Sections (0x80000400)"]
    B --> D["Data Sections (__const, etc.)"]
    B --> E["BSS Sections (flag 1)"]
    C --> F["Create SectionHelper"]
    D --> F
    E --> F
    F --> G["Return Helper for Structure Search"]
```

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:195-205](), [Il2CppDumper/ExecutableFormats/Macho64.cs:257-267]()

## Special Considerations

### Thumb Mode Adjustment

In 32-bit ARM Mach-O files, function pointers use "Thumb mode" addressing where the least significant bit is set to 1. The `Init` method in `Macho` class subtracts 1 from method pointers to convert them to actual addresses:

```csharp
methodPointers = methodPointers.Select(x => x - 1).ToArray();
customAttributeGenerators = customAttributeGenerators.Select(x => x - 1).ToArray();
```

This adjustment is specific to 32-bit ARM Mach-O files and not needed for 64-bit ARM64.

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:70-75]()

### Encryption Check

Both Mach-O handlers check for encrypted executables by examining the `LC_ENCRYPTION_INFO` or `LC_ENCRYPTION_INFO_64` load command. If the `cryptID` is not 0, the file is encrypted and Il2CppDumper displays an error message, as encrypted files cannot be processed.

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:57-64](), [Il2CppDumper/ExecutableFormats/Macho64.cs:56-63]()

## Integration with Il2CppDumper

The Mach-O handlers are integrated into the overall Il2CppDumper workflow:

1. The format is detected in the main program
2. The appropriate Mach-O handler is instantiated
3. The handler searches for IL2CPP structures
4. If successful, it initializes these structures
5. The structures are then used by other components like `StructGenerator`, `ScriptGenerator`, and `DummyAssemblyGenerator`

After successful processing, the IL2CPP structures extracted from the Mach-O file can be used to generate dummy DLLs, structure definitions, scripts for disassemblers, and decompiled C# code.

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:70-75](), [Il2CppDumper/ExecutableFormats/Macho64.cs:231-237](), [Il2CppDumper/Outputs/DummyAssemblyExporter.cs:6-21]()

---

# Page: PE Format Handling

# PE Format Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Il2CppDumper.sln](Il2CppDumper.sln)
- [Il2CppDumper/ExecutableFormats/PE.cs](Il2CppDumper/ExecutableFormats/PE.cs)
- [Il2CppDumper/Outputs/ScriptJson.cs](Il2CppDumper/Outputs/ScriptJson.cs)
- [Il2CppDumper/Utils/FileDialogNative.cs](Il2CppDumper/Utils/FileDialogNative.cs)
- [Il2CppDumper/Utils/OpenFileDialog.cs](Il2CppDumper/Utils/OpenFileDialog.cs)
- [Il2CppDumper/Utils/PELoader.cs](Il2CppDumper/Utils/PELoader.cs)

</details>



## Purpose and Scope

This document provides a detailed explanation of how Il2CppDumper processes and extracts information from PE (Portable Executable) format files. The PE format is the standard executable file format used on Windows platforms. This module is responsible for parsing PE headers, mapping between virtual and file addresses, and identifying important sections within the executable for IL2CPP metadata extraction.

For information about other executable formats supported by Il2CppDumper, see [Executable Format Support](#3) or the specific implementations for [ELF Format Handling](#3.1), [Mach-O Format Handling](#3.2), or [NSO Format Handling](#3.4).

## PE Format Overview

The PE format is Microsoft's implementation of the Common Object File Format (COFF) used for executables, DLLs, and other binary files on Windows systems. Il2CppDumper needs to understand this format to locate and extract IL2CPP-related data from Unity games compiled for Windows platforms.

### PE File Structure

```mermaid
graph TD
    A["PE File"] --> B["DOS Header"]
    A --> C["PE Header"]
    A --> D["Section Headers"]
    A --> E["Sections"]
    
    C --> C1["File Header"]
    C --> C2["Optional Header"]
    
    E --> E1["Code Sections (.text)"]
    E --> E2["Data Sections (.data)"]
    E --> E3["BSS Sections"]
    
    subgraph "Processed by PE Class"
        B
        C
        D
        E
    end
```

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:12-45]()

## Implementation Details

The `PE` class in Il2CppDumper is responsible for handling PE format files. It inherits from the `Il2Cpp` base class and implements format-specific methods for parsing and accessing PE file data.

### Class Hierarchy

```mermaid
classDiagram
    Il2Cpp <|-- PE
    
    class Il2Cpp {
        <<abstract>>
        #ulong ImageBase
        #bool Is32Bit
        +ulong MapVATR(ulong)
        +ulong MapRTVA(ulong)
        +bool Search()
        +bool PlusSearch(int, int, int)
        +SectionHelper GetSectionHelper(int, int, int)
    }
    
    class PE {
        -SectionHeader[] sections
        +PE(Stream)
        +void LoadFromMemory(ulong)
        +ulong MapVATR(ulong)
        +ulong MapRTVA(ulong)
        +bool Search()
        +bool PlusSearch(int, int, int)
        +SectionHelper GetSectionHelper(int, int, int)
        +bool CheckDump()
    }
```

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:8-138]()

### PE File Parsing Process

The `PE` class constructor performs the following steps to parse a PE file:

1. Read and validate the DOS header (checking for the "MZ" magic number)
2. Locate and read the PE header
3. Determine if the file is 32-bit or 64-bit based on the Optional header magic
4. Read the appropriate Optional header based on architecture
5. Read the section headers

```mermaid
flowchart TD
    A["Constructor Start"] --> B{"Check DOS Header (MZ)"}
    B -->|"Valid (0x5A4D)"| C["Read PE Signature"]
    B -->|"Invalid"| D["Throw Exception"]
    
    C -->|"Valid (0x4550)"| E["Read File Header"]
    C -->|"Invalid"| F["Throw Exception"]
    
    E --> G["Check Optional Header Magic"]
    G -->|"0x10b (32-bit)"| H["Parse 32-bit Header\nSet Is32Bit = true"]
    G -->|"0x20b (64-bit)"| I["Parse 64-bit Header"]
    G -->|"Other"| J["Throw Exception"]
    
    H --> K["Set ImageBase"]
    I --> K
    
    K --> L["Read Section Headers"]
    L --> M["Constructor End"]
```

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:12-45]()

### Address Mapping

The PE class implements two critical methods for address translation:

1. `MapVATR` - Maps a Virtual Address (VA) to a file offset (Raw address)
2. `MapRTVA` - Maps a file offset (Raw address) to a Virtual Address (VA)

These methods are essential for locating data within the PE file, as addresses in IL2CPP metadata often use virtual addresses, but the dumper needs to find the corresponding locations in the file.

```mermaid
flowchart LR
    A["Virtual Address (VA)"] -->|"- ImageBase\n= Relative VA (RVA)"| B["RVA"]
    B -->|"Find containing section"| C["Section-Relative VA"]
    C -->|"Convert using section info"| D["File Offset"]
    
    E["File Offset"] -->|"Find containing section"| F["Section-Relative Offset"]
    F -->|"Convert using section info"| G["RVA"]
    G -->|"+ ImageBase\n= VA"| H["Virtual Address (VA)"]
```

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:57-76]()

### Section Identification

The `GetSectionHelper` method categorizes PE sections based on their characteristics:

| Characteristics | Section Type | Purpose |
|-----------------|--------------|---------|
| 0x60000020      | Executable   | Contains code (.text section) |
| 0x40000040      | Data         | Contains initialized data |
| 0xC0000040      | Data         | Contains initialized data (read-only) |

These categorized sections are then passed to the `SectionHelper` which uses them to locate IL2CPP-specific structures.

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:101-125]()

## PE Loading Utilities

In addition to the main `PE` class, Il2CppDumper includes a utility class called `PELoader` that can load a PE file directly from the file system into memory using Windows APIs. This is particularly useful for handling already loaded PE files or for analyzing PE files in their natural loaded state.

The `PELoader.Load` method performs the following operations:

1. Read the PE file into memory
2. Validate the DOS and PE headers
3. Check architecture compatibility with the host process
4. Load the PE file into memory using the Windows `LoadLibrary` function
5. Copy each relevant section from memory into a buffer
6. Initialize a `PE` object with this memory representation
7. Set up the PE object for in-memory analysis

This utility is especially valuable when analyzing IL2CPP applications that have anti-tampering mechanisms or when the file on disk differs from its loaded representation.

Sources: [Il2CppDumper/Utils/PELoader.cs:14-71]()

## Integration with Il2CppDumper Architecture

The PE format handling subsystem integrates with the broader Il2CppDumper architecture as follows:

```mermaid
flowchart TD
    A["Program"] --> B["Il2CppExecutor"]
    
    B --> C["Format Detection"]
    C -->|"PE Format"| D["PE Class"]
    
    D --> E["SectionHelper"]
    E --> F["Find CodeRegistration"]
    E --> G["Find MetadataRegistration"]
    
    F --> H["Il2CppExecutor"]
    G --> H
    
    H --> I["Process Metadata"]
    I --> J["Generate Outputs"]
```

The PE format handler is one of several executable format handlers in Il2CppDumper. When a PE file is detected, the system instantiates the `PE` class to process it. The `PE` class then:

1. Parses the file structure
2. Creates a `SectionHelper` specialized for PE files
3. Uses the `SectionHelper` to locate critical IL2CPP structures
4. Passes these structures back to the `Il2CppExecutor` for further processing

The format handler effectively serves as a bridge between the raw binary file and the higher-level IL2CPP metadata processing.

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:83-89]()

## Memory Dump Detection

The `CheckDump` method in the `PE` class helps determine if the PE file being analyzed is a memory dump rather than a file as it exists on disk. This is important because memory dumps have different address layouts than files:

```csharp
// For 32-bit PE files, the default ImageBase is 0x10000000
// For 64-bit PE files, the default ImageBase is 0x180000000
// If the ImageBase differs, it's likely a memory dump
```

This detection allows Il2CppDumper to apply appropriate processing techniques based on whether the file is a standard PE file or a memory dump.

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:127-137]()

## Limitations

The PE format handler has some limitations:

1. It does not implement the `Search` method, relying entirely on the `PlusSearch` approach for locating IL2CPP structures
2. It does not support symbol-based searching (`SymbolSearch` returns false)
3. It may have difficulty with heavily obfuscated PE files where standard section characteristics are modified

These limitations are generally mitigated by the robust implementation of the `PlusSearch` method and the `SectionHelper` system that can analyze section contents to locate IL2CPP structures through pattern matching.

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:78-94]()

---

# Page: NSO Format Handling

# NSO Format Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/ExecutableFormats/NSO.cs](Il2CppDumper/ExecutableFormats/NSO.cs)

</details>



## Purpose and Scope

This document details the NSO format handling capability in Il2CppDumper, focusing on how Nintendo Switch executable files (NSO format) are parsed, processed, and analyzed. This module enables Il2CppDumper to extract IL2CPP metadata from Nintendo Switch games. For information about other executable formats supported by Il2CppDumper, see [Executable Format Support](#3).

Sources: [Il2CppDumper/ExecutableFormats/NSO.cs:9-10]()

## NSO Format Overview

The NSO format is a specialized executable format used by Nintendo Switch applications. The format features a specific header structure, segmented memory layout, and optional compression for various sections. Il2CppDumper's NSO handler processes these files by parsing the header, handling any compressed segments, and extracting the necessary information to locate IL2CPP metadata.

```mermaid
flowchart TD
    A["NSO File"] --> B["Parse Header"]
    B --> C{"Is Compressed?"}
    C -->|"Yes"| D["Uncompress Segments"]
    C -->|"No"| E["Process Raw Segments"]
    D --> E
    E --> F["Parse Symbols"]
    F --> G["Process Relocations"]
    G --> H["Search for IL2CPP Metadata"]
```

Sources: [Il2CppDumper/ExecutableFormats/NSO.cs:21-111](), [Il2CppDumper/ExecutableFormats/NSO.cs:237-323]()

## NSO File Structure

### Header and Segments

The NSO format begins with a header containing metadata about the file and its segments. The header includes information such as magic value, version, flags, and segment information. The file is typically organized into three main segments:

1. **Text Segment** - Contains executable code
2. **RoData Segment** - Contains read-only data
3. **Data Segment** - Contains writable data

Additionally, the format includes information about:
- BSS (uninitialized data) segment
- Module information
- API information
- Dynamic symbol tables
- Hash information for each segment

```mermaid
classDiagram
    class NSOHeader {
        +uint32 Magic
        +uint32 Version
        +uint32 Reserved
        +uint32 Flags
        +NSOSegmentHeader TextSegment
        +uint32 ModuleOffset
        +NSOSegmentHeader RoDataSegment
        +uint32 ModuleFileSize
        +NSOSegmentHeader DataSegment
        +uint32 BssSize
        +byte[32] DigestBuildID
        +uint32 TextCompressedSize
        +uint32 RoDataCompressedSize
        +uint32 DataCompressedSize
        +NSORelativeExtent APIInfo
        +NSORelativeExtent DynStr
        +NSORelativeExtent DynSym
        +byte[32] TextHash
        +byte[32] RoDataHash
        +byte[32] DataHash
    }
    
    class NSOSegmentHeader {
        +uint32 FileOffset
        +uint32 MemoryOffset
        +uint32 DecompressedSize
    }
    
    class NSORelativeExtent {
        +uint32 RegionRoDataOffset
        +uint32 RegionSize
    }
    
    NSOHeader -- NSOSegmentHeader
    NSOHeader -- NSORelativeExtent
```

Sources: [Il2CppDumper/ExecutableFormats/NSO.cs:11-79]()

### Compression

NSO files can have compressed segments to reduce file size. The compression status is indicated by flags in the header:
- Bit 0: Text segment compression flag
- Bit 1: RoData segment compression flag
- Bit 2: Data segment compression flag

Il2CppDumper uses LZ4 decompression to handle compressed segments. When a compressed NSO file is encountered, the tool automatically decompresses the segments before processing.

```mermaid
flowchart TD
    A["Check Compression Flags"]
    B["Text Segment"]
    C["RoData Segment"]
    D["Data Segment"]
    E["LZ4 Decompression"]
    F["Decompressed NSO"]
    
    A --> B
    A --> C
    A --> D
    
    B -->|"Compressed"| E
    C -->|"Compressed"| E
    D -->|"Compressed"| E
    
    B -->|"Not Compressed"| F
    C -->|"Not Compressed"| F
    D -->|"Not Compressed"| F
    
    E --> F
```

Sources: [Il2CppDumper/ExecutableFormats/NSO.cs:18-32](), [Il2CppDumper/ExecutableFormats/NSO.cs:237-323]()

## Address Mapping

NSO format, like other executable formats, requires address translation between different spaces:

1. **Virtual Addresses** - Addresses as they would appear in memory when the program is loaded
2. **File Offsets** - Physical positions within the NSO file

The NSO handler implements two key mapping functions:

1. `MapVATR` - Maps a Virtual Address (VA) to a Raw file offset (TR)
2. `MapRTVA` - Maps a Raw file offset (R) to a Virtual Address (VA)

These functions are critical for locating and extracting data from the correct positions in the file.

```mermaid
sequenceDiagram
    participant VA as "Virtual Address"
    participant NSO as "NSO Handler"
    participant FO as "File Offset"
    
    VA->>NSO: MapVATR(address)
    NSO->>NSO: Find segment containing address
    NSO->>NSO: Calculate offset within segment
    NSO->>FO: Return file offset
    
    FO->>NSO: MapRTVA(offset)
    NSO->>NSO: Find segment containing offset
    NSO->>NSO: Calculate address within segment
    NSO->>VA: Return virtual address
```

Table of Address Mapping Implementation:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `MapVATR` | Maps virtual address to file offset | Finds segment containing the address and calculates corresponding offset |
| `MapRTVA` | Maps file offset to virtual address | Finds segment containing the offset and calculates corresponding virtual address |

Sources: [Il2CppDumper/ExecutableFormats/NSO.cs:203-217]()

## Symbol and Relocation Processing

### Symbol Table Parsing

The NSO handler can extract symbol information from the executable. This process involves:

1. Locating the symbol table via dynamic section entries
2. Determining the number of symbols by analyzing hash tables
3. Reading the symbol table entries

The symbol table provides valuable information for identifying functions and data structures within the executable.

Sources: [Il2CppDumper/ExecutableFormats/NSO.cs:114-165]()

### Relocation Processing

Relocation entries adjust addresses within the executable to account for the actual loading address. The NSO handler processes two types of relocations:

1. `R_AARCH64_ABS64` - Absolute 64-bit relocations
2. `R_AARCH64_RELATIVE` - Position-relative relocations

Processing relocations ensures that addresses within the executable are correctly adjusted for analysis.

```mermaid
flowchart TD
    A["Find RELA Table"] --> B["Process Each Relocation Entry"]
    B --> C{"Relocation Type?"}
    C -->|"R_AARCH64_ABS64"| D["Process Absolute 64-bit Relocation"]
    C -->|"R_AARCH64_RELATIVE"| E["Process Relative Relocation"]
    D --> F["Apply Next Relocation"]
    E --> F
    F -->|"More Relocations"| B
    F -->|"Done"| G["Relocations Complete"]
```

Sources: [Il2CppDumper/ExecutableFormats/NSO.cs:167-201]()

## Integration with Il2CppDumper

### Section Helper

The NSO handler integrates with Il2CppDumper's SectionHelper, which assists in locating IL2CPP structures within the executable. The handler configures the SectionHelper with the appropriate section information:

1. Text segment as executable section
2. Data and RoData segments as data sections
3. BSS segment as uninitialized data

```mermaid
classDiagram
    class NSO {
        +GetSectionHelper()
        +PlusSearch()
    }
    
    class SectionHelper {
        +SetSection()
        +FindCodeRegistration()
        +FindMetadataRegistration()
    }
    
    NSO --> SectionHelper : Creates and configures
```

Sources: [Il2CppDumper/ExecutableFormats/NSO.cs:325-332]()

### Metadata Location

The NSO handler implements search functionality to locate IL2CPP metadata within the executable:

1. `Search()` - Basic search method (not implemented for NSO)
2. `PlusSearch()` - Advanced search method that leverages SectionHelper
3. `SymbolSearch()` - Symbol-based search method (not implemented for NSO)

The `PlusSearch()` method is the primary mechanism for locating IL2CPP metadata in NSO files. It uses SectionHelper to find CodeRegistration and MetadataRegistration structures, which serve as entry points to the IL2CPP metadata.

Sources: [Il2CppDumper/ExecutableFormats/NSO.cs:219-236]()

## Workflow Summary

The NSO format handling in Il2CppDumper follows this workflow:

1. Parse the NSO header
2. Detect and decompress segments if necessary
3. Process symbols and relocations
4. Configure SectionHelper with segment information
5. Search for IL2CPP metadata structures
6. Extract and process IL2CPP metadata

This process enables Il2CppDumper to analyze and extract information from Nintendo Switch games built with IL2CPP.

```mermaid
stateDiagram-v2
    [*] --> ParseHeader
    ParseHeader --> CheckCompression
    CheckCompression --> Decompress: If compressed
    CheckCompression --> ProcessSymbols: If not compressed
    Decompress --> ProcessSymbols
    ProcessSymbols --> ProcessRelocations
    ProcessRelocations --> ConfigureSectionHelper
    ConfigureSectionHelper --> SearchMetadata
    SearchMetadata --> [*]
```

Sources: [Il2CppDumper/ExecutableFormats/NSO.cs:21-111](), [Il2CppDumper/ExecutableFormats/NSO.cs:219-236](), [Il2CppDumper/ExecutableFormats/NSO.cs:325-332]()

---

# Page: Metadata Processing

# Metadata Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Attributes/VersionAttribute.cs](Il2CppDumper/Attributes/VersionAttribute.cs)
- [Il2CppDumper/Il2Cpp/Metadata.cs](Il2CppDumper/Il2Cpp/Metadata.cs)
- [Il2CppDumper/Il2Cpp/MetadataClass.cs](Il2CppDumper/Il2Cpp/MetadataClass.cs)
- [Il2CppDumper/Utils/Il2CppExecutor.cs](Il2CppDumper/Utils/Il2CppExecutor.cs)

</details>



This page provides a technical overview of how the Il2CppDumper tool processes IL2CPP metadata. Metadata processing is a core component of the reverse engineering workflow that extracts type definitions, method signatures, field information, and other essential data from the `global-metadata.dat` file generated by Unity's IL2CPP compiler.

For information about how the system locates code and metadata within executables, see [Section Helper System](#4.2). For details on how binary data is read and processed, see [Binary I/O System](#4.3).

## Overview of Metadata Processing

The metadata processing system is responsible for parsing and interpreting the contents of the `global-metadata.dat` file, which contains information about assemblies, types, methods, fields, and other .NET metadata elements that have been converted to C++ by the IL2CPP compiler.

```mermaid
flowchart TD
    A["global-metadata.dat"] --> B["Metadata Parser"]
    B --> C["Metadata Structures"]
    C --> D["Il2CppExecutor"]
    D --> E["Type Name Resolution"]
    D --> F["Method Information"]
    D --> G["Field Information"]
    D --> H["Attribute Information"]
    
    B --> I["Version Detection"]
    I --> B
    
    J["IL2CPP Binary"] --> K["Binary Parser"]
    K --> D
```

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:43-158](), [Il2CppDumper/Utils/Il2CppExecutor.cs:36-59]()

## Metadata Class Structure

The core of metadata processing is the `Metadata` class, which extends `BinaryStream` to provide functionality for reading and interpreting binary metadata.

```mermaid
classDiagram
    BinaryStream <|-- Metadata
    Metadata o-- "1" Il2CppGlobalMetadataHeader : contains
    Metadata o-- "*" Il2CppImageDefinition : contains
    Metadata o-- "*" Il2CppAssemblyDefinition : contains
    Metadata o-- "*" Il2CppTypeDefinition : contains
    Metadata o-- "*" Il2CppMethodDefinition : contains
    Metadata o-- "*" Il2CppFieldDefinition : contains
    Metadata o-- "*" Il2CppPropertyDefinition : contains
    Metadata o-- "*" Il2CppEventDefinition : contains
    Metadata o-- "*" Il2CppGenericContainer : contains
    Metadata o-- "*" Il2CppGenericParameter : contains
    
    class Metadata {
        +double Version
        +Il2CppGlobalMetadataHeader header
        +Il2CppImageDefinition[] imageDefs
        +Il2CppAssemblyDefinition[] assemblyDefs
        +Il2CppTypeDefinition[] typeDefs
        +Il2CppMethodDefinition[] methodDefs
        +Il2CppParameterDefinition[] parameterDefs
        +Il2CppFieldDefinition[] fieldDefs
        +Il2CppPropertyDefinition[] propertyDefs
        +GetStringFromIndex(uint index): string
        +GetCustomAttributeIndex(...): int
        +GetStringLiteralFromIndex(uint index): string
        +ProcessingMetadataUsage()
    }
```

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:10-40](), [Il2CppDumper/Il2Cpp/MetadataClass.cs:1-420]()

## Metadata Initialization and Version Detection

The `Metadata` class implements sophisticated version detection to handle different versions of IL2CPP. When initialized, it performs the following steps:

1. Read and validate the metadata file's sanity check value
2. Detect the IL2CPP metadata version
3. Load appropriate metadata structures based on the detected version
4. Process version-specific metadata elements

```mermaid
sequenceDiagram
    participant P as "Program"
    participant M as "Metadata"
    participant H as "Il2CppGlobalMetadataHeader"
    
    P->>M: new Metadata(stream)
    M->>M: Read sanity check (0xFAB11BAF)
    M->>M: Read version number
    M->>M: Validate version (16-31)
    
    M->>H: Read header metadata
    M->>M: Version-specific adjustments
    
    alt Version == 24
        M->>M: Check for version 24.1 or 24.2
    end
    
    M->>M: Read image definitions
    M->>M: Read assembly definitions
    M->>M: Read type definitions
    M->>M: Read method definitions
    M->>M: Read and process other metadata
    
    alt Version > 16
        M->>M: Read field references
        alt Version < 27
            M->>M: Process metadata usage
        end
    end
    
    alt Version between 20 and 29
        M->>M: Read attribute information
    end
    
    M-->>P: Return initialized Metadata object
```

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:43-158]()

## Version-Specific Behavior

Il2CppDumper uses a custom attribute system to handle version-specific differences in the IL2CPP metadata format. The `VersionAttribute` is applied to fields in metadata structures to specify which versions of IL2CPP they apply to.

```mermaid
classDiagram
    class VersionAttribute {
        +double Min
        +double Max
        +VersionAttribute()
    }
    
    class Il2CppGlobalMetadataHeader {
        +uint sanity
        +int version
        +uint stringLiteralOffset
        ...
        +[Version(Max = 24.1)] uint rgctxEntriesOffset
        +[Version(Min = 19, Max = 24.5)] uint metadataUsageListsOffset
        +[Version(Min = 29)] uint attributeDataOffset
    }
```

The `Metadata` class's `SizeOf` method takes version attributes into account when calculating the size of structures, ensuring correct parsing across different IL2CPP versions.

Sources: [Il2CppDumper/Attributes/VersionAttribute.cs:1-11](), [Il2CppDumper/Il2Cpp/MetadataClass.cs:5-108](), [Il2CppDumper/Il2Cpp/Metadata.cs:256-298]()

## Metadata Reading and Access

The `Metadata` class provides several methods for accessing metadata elements:

1. **String Access**: `GetStringFromIndex` and `GetStringLiteralFromIndex` retrieve string data from the metadata
2. **Default Value Access**: `GetFieldDefaultValueFromIndex` and `GetParameterDefaultValueFromIndex` retrieve default values
3. **Custom Attribute Access**: `GetCustomAttributeIndex` provides access to custom attributes
4. **Metadata Usage Processing**: `ProcessingMetadataUsage` builds dictionaries for metadata usage information

```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant M as "Metadata"
    participant S as "String Cache"
    
    C->>M: GetStringFromIndex(index)
    
    alt String in cache
        M->>S: TryGetValue(index, out result)
        S-->>M: Return cached string
    else String not in cache
        M->>M: ReadStringToNull(header.stringOffset + index)
        M->>S: Add string to cache
    end
    
    M-->>C: Return string
    
    C->>M: GetStringLiteralFromIndex(index)
    M->>M: Position = header.stringLiteralDataOffset + stringLiteral.dataIndex
    M->>M: Read bytes and decode with UTF8
    M-->>C: Return string literal
```

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:165-214]()

## Integration with Il2CppExecutor

The `Il2CppExecutor` class serves as the bridge between metadata processing and the rest of the Il2CppDumper system. It combines the `Metadata` class with the `Il2Cpp` class to provide high-level functionality:

1. **Type Name Resolution**: Converting IL2CPP type information to readable type names
2. **Method Information Retrieval**: Getting method signatures and metadata
3. **Generic Type Handling**: Processing generic type information

```mermaid
classDiagram
    class Il2CppExecutor {
        +Metadata metadata
        +Il2Cpp il2Cpp
        +Dictionary~int, string~ TypeString
        +ulong[] customAttributeGenerators
        +Il2CppExecutor(Metadata metadata, Il2Cpp il2Cpp)
        +GetTypeName(Il2CppType il2CppType, bool addNamespace, bool is_nested): string
        +GetTypeDefName(Il2CppTypeDefinition typeDef, bool addNamespace, bool genericParameter): string
        +GetGenericInstParams(Il2CppGenericInst genericInst): string
        +GetGenericContainerParams(Il2CppGenericContainer genericContainer): string
        +GetMethodSpecName(...): (string, string)
        +GetRGCTXDefinition(...): Il2CppRGCTXDefinition[]
        +GetTypeDefinitionFromIl2CppType(Il2CppType il2CppType): Il2CppTypeDefinition
    }
```

Sources: [Il2CppDumper/Utils/Il2CppExecutor.cs:9-477]()

## Type Name Resolution

One of the most important functions of the metadata processing system is resolving IL2CPP type representations back to their .NET type names. The `GetTypeName` method in `Il2CppExecutor` handles this complex process:

```mermaid
flowchart TD
    A["GetTypeName(Il2CppType)"] --> B{What is the type?}
    
    B -->|"IL2CPP_TYPE_ARRAY"| C["Get element type and create array type name"]
    B -->|"IL2CPP_TYPE_SZARRAY"| D["Get element type and append []"]
    B -->|"IL2CPP_TYPE_PTR"| E["Get original type and append *"]
    B -->|"IL2CPP_TYPE_VAR/MVAR"| F["Get generic parameter name"]
    
    B -->|"IL2CPP_TYPE_CLASS/VALUETYPE"| G["Get type definition"]
    B -->|"IL2CPP_TYPE_GENERICINST"| H["Get generic class type definition"]
    
    G --> I["Build namespace + type name"]
    H --> I
    
    I --> J{Is generic?}
    J -->|Yes| K["Append generic parameters"]
    J -->|No| L["Return type name"]
    K --> L
    
    B -->|"Other primitive types"| M["Return from TypeString dictionary"]
```

Sources: [Il2CppDumper/Utils/Il2CppExecutor.cs:61-147]()

## Metadata Data Structures

The metadata processing system defines numerous structures that represent IL2CPP metadata. These structures closely mirror the C++ structures used by the IL2CPP runtime:

| Structure Name | Description | Key Fields |
|----------------|-------------|------------|
| `Il2CppGlobalMetadataHeader` | Main metadata header | sanity, version, various section offsets and sizes |
| `Il2CppImageDefinition` | Represents an assembly image | nameIndex, assemblyIndex, typeStart, typeCount |
| `Il2CppAssemblyDefinition` | Represents a .NET assembly | imageIndex, aname, referencedAssemblyStart, referencedAssemblyCount |
| `Il2CppTypeDefinition` | Represents a .NET type | nameIndex, namespaceIndex, fieldStart, methodStart, interfacesStart |
| `Il2CppMethodDefinition` | Represents a .NET method | nameIndex, declaringType, returnType, parameterStart, token |
| `Il2CppFieldDefinition` | Represents a .NET field | nameIndex, typeIndex, token |
| `Il2CppPropertyDefinition` | Represents a .NET property | nameIndex, get, set, attrs, token |
| `Il2CppEventDefinition` | Represents a .NET event | nameIndex, typeIndex, add, remove, raise, token |
| `Il2CppGenericContainer` | Represents generic parameters container | ownerIndex, type_argc, is_method, genericParameterStart |
| `Il2CppGenericParameter` | Represents a generic parameter | ownerIndex, nameIndex, constraintsStart, constraintsCount |

Sources: [Il2CppDumper/Il2Cpp/MetadataClass.cs:5-420]()

## Processing Metadata Usage

For IL2CPP versions prior to 27, the `Metadata` class processes metadata usage information, which maps metadata elements to their usages in the IL2CPP binary:

```mermaid
flowchart TD
    A["ProcessingMetadataUsage()"] --> B["Create metadata usage dictionaries"]
    B --> C["Process each metadataUsageList"]
    C --> D["For each usage pair, decode index and usage type"]
    D --> E["Add to appropriate usage dictionary"]
    E --> F["Set metadataUsagesCount"]
```

This metadata usage information is crucial for identifying references to types, methods, and fields in the IL2CPP binary.

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:216-240]()

## Default Value Handling

The metadata processing system can extract default values for fields and parameters from the metadata:

```mermaid
flowchart LR
    A["Il2CppExecutor.TryGetDefaultValue(typeIndex, dataIndex)"] --> B["Get pointer from metadata"]
    B --> C["Get type from il2Cpp.types"]
    C --> D["Position metadata reader at pointer"]
    D --> E["Call GetConstantValueFromBlob"]
    E --> F{Success?}
    F -->|Yes| G["Return decoded value"]
    F -->|No| H["Return raw pointer"]
```

The `GetConstantValueFromBlob` method handles decoding of various primitive types, strings, and even arrays from the binary blob data.

Sources: [Il2CppDumper/Utils/Il2CppExecutor.cs:326-462]()

## Integration Points

The metadata processing system integrates with other components of Il2CppDumper:

1. **Binary Parsing**: Works with the IL2CPP binary parser to match metadata with binary code
2. **Section Helper**: Uses the section helper to locate code and data in the binary
3. **Output Generation**: Provides metadata for structure generation, script generation, and decompilation

```mermaid
graph TD
    subgraph "Metadata Processing"
        A["Metadata"]
        B["MetadataClass"]
        C["Il2CppExecutor"]
    end
    
    subgraph "Binary Analysis"
        D["Il2Cpp Binary Parser"]
        E["SectionHelper"]
    end
    
    subgraph "Output Generation"
        F["StructGenerator"]
        G["ScriptGenerator"]
        H["DummyAssemblyGenerator"]
        I["Il2CppDecompiler"]
    end
    
    A --- B
    A --- C
    C --- D
    C --- E
    
    C --> F
    C --> G
    C --> H
    C --> I
```

Sources: [Il2CppDumper/Utils/Il2CppExecutor.cs:321-324](), [Il2CppDumper/Il2Cpp/Metadata.cs:10-40]()

## Summary

The metadata processing system is a critical component of Il2CppDumper that extracts, parses, and makes available all the .NET type information from the IL2CPP metadata. It handles version differences in the IL2CPP format, provides type resolution and name reconstruction, and serves as the foundation for all the reverse engineering capabilities of Il2CppDumper.

---

# Page: Metadata Parsing

# Metadata Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Attributes/VersionAttribute.cs](Il2CppDumper/Attributes/VersionAttribute.cs)
- [Il2CppDumper/IO/BinaryStream.cs](Il2CppDumper/IO/BinaryStream.cs)
- [Il2CppDumper/Il2Cpp/Il2CppClass.cs](Il2CppDumper/Il2Cpp/Il2CppClass.cs)
- [Il2CppDumper/Il2Cpp/Metadata.cs](Il2CppDumper/Il2Cpp/Metadata.cs)
- [Il2CppDumper/Il2Cpp/MetadataClass.cs](Il2CppDumper/Il2Cpp/MetadataClass.cs)

</details>



## Purpose and Scope

This document details the metadata parsing component of Il2CppDumper, which is responsible for reading and interpreting the `global-metadata.dat` file generated by Unity's IL2CPP scripting backend. The metadata parser extracts essential information about assemblies, types, methods, fields, and other elements that comprise the original .NET assemblies before they were converted to native code by IL2CPP.

For information about how binary executables are parsed, see [Executable Format Support](#3). For information about how the metadata and binary information are combined, see [Section Helper System](#4.2).

## Metadata File Structure

The IL2CPP metadata file contains a specific format with a header and various sections that store different types of metadata information. The file begins with a sanity check value (`0xFAB11BAF`) and a version number that dictates how the rest of the file should be interpreted.

```mermaid
classDiagram
    class "Il2CppGlobalMetadataHeader" {
        +uint sanity
        +int version
        +uint stringOffset
        +uint stringLiteralOffset
        +uint stringLiteralDataOffset
        +uint imagesOffset
        +uint assembliesOffset
        +uint methodsOffset
        +uint typesOffset
        +uint fieldsOffset
        ...
    }
    
    "Il2CppGlobalMetadataHeader" --> "Il2CppImageDefinition[]"
    "Il2CppGlobalMetadataHeader" --> "Il2CppAssemblyDefinition[]"
    "Il2CppGlobalMetadataHeader" --> "Il2CppTypeDefinition[]"
    "Il2CppGlobalMetadataHeader" --> "Il2CppMethodDefinition[]"
    "Il2CppGlobalMetadataHeader" --> "Il2CppFieldDefinition[]"
    "Il2CppGlobalMetadataHeader" --> "Il2CppParameterDefinition[]"
    "Il2CppGlobalMetadataHeader" --> "String Data"
    "Il2CppGlobalMetadataHeader" --> "StringLiteral Data"
```

Sources: [Il2CppDumper/Il2Cpp/MetadataClass.cs:5-109](), [Il2CppDumper/Il2Cpp/Metadata.cs:43-58]()

## The Metadata Class

The `Metadata` class is the core component responsible for parsing the IL2CPP metadata file. It extends the `BinaryStream` class, which provides low-level binary reading capabilities.

```mermaid
classDiagram
    class "BinaryStream" {
        +double Version
        +bool Is32Bit
        +ulong ImageBase
        +Position(ulong)
        +ReadClass<T>()
        +ReadClassArray<T>()
        +ReadStringToNull()
        ...
    }
    
    class "Metadata" {
        +Il2CppGlobalMetadataHeader header
        +Il2CppImageDefinition[] imageDefs
        +Il2CppAssemblyDefinition[] assemblyDefs
        +Il2CppTypeDefinition[] typeDefs
        +Il2CppMethodDefinition[] methodDefs
        +Il2CppFieldDefinition[] fieldDefs
        +Il2CppPropertyDefinition[] propertyDefs
        +Dictionary<Il2CppMetadataUsage, SortedDictionary<uint, uint>> metadataUsageDic
        +GetStringFromIndex(uint)
        +GetFieldDefaultValueFromIndex(int)
        +ProcessingMetadataUsage()
        ...
    }
    
    BinaryStream <|-- Metadata
```

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:10-158](), [Il2CppDumper/IO/BinaryStream.cs:10-249]()

## Metadata Initialization and Version Detection

The `Metadata` class constructor validates the metadata file and performs sophisticated version detection logic. The metadata format has evolved across different Unity versions, so this detection is crucial for correct parsing.

```mermaid
flowchart TD
    A["Start Metadata Parsing"] --> B{"Check Sanity Value\n(0xFAB11BAF)"}
    B -->|"Valid"| C["Read Version Number"]
    B -->|"Invalid"| Z["ERROR: Invalid Metadata"]
    
    C --> D{"Version Check\n(16-31 supported)"}
    D -->|"Supported"| E["Initialize Header"]
    D -->|"Unsupported"| Z
    
    E --> F{"Version-Specific\nDetection"}
    F -->|"Version 24"| G["Check Header Structure"]
    F -->|"Other"| H["Standard Initialization"]
    
    G -->|"v24.2 detected"| I["Update Version to 24.2"]
    G -->|"v24.1 detected"| J["Update Version to 24.1"]
    G -->|"Standard v24"| H
    
    I --> K["Continue Parsing"]
    J --> K
    H --> K
    
    K --> L["Parse Metadata Sections"]
    L --> M["Process Metadata Usage"]
    M --> N["End Metadata Parsing"]
```

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:43-158]()

## Parsing Metadata Sections

After initialization, the Metadata class reads various sections of the metadata file based on offsets defined in the header:

1. **Assembly and Image Definitions**: Contains information about .NET assemblies and their corresponding IL2CPP images.
2. **Type Definitions**: Stores information about classes, structs, and enums.
3. **Method Definitions**: Contains information about methods including parameters, return types, and attributes.
4. **Field Definitions**: Describes fields including their types and attributes.
5. **Property Definitions**: Contains information about properties and their getter/setter methods.
6. **String Literals**: Stores string constants used in the application.
7. **Custom Attributes**: Contains attribute data applied to various elements.

```mermaid
sequenceDiagram
    participant MetadataFile as "global-metadata.dat"
    participant MetadataParser as "Metadata Class"
    participant Headers as "Metadata Header"
    participant Arrays as "Metadata Arrays"
    participant Dictionary as "Data Dictionaries"
    
    MetadataFile->>MetadataParser: Open File Stream
    MetadataParser->>Headers: Read Header (Il2CppGlobalMetadataHeader)
    Headers->>MetadataParser: Return Header with Section Offsets
    
    MetadataParser->>Arrays: Read Image Definitions
    MetadataParser->>Arrays: Read Assembly Definitions
    MetadataParser->>Arrays: Read Type Definitions
    MetadataParser->>Arrays: Read Method Definitions
    MetadataParser->>Arrays: Read Parameter Definitions
    MetadataParser->>Arrays: Read Field Definitions
    MetadataParser->>Arrays: Read Property Definitions
    MetadataParser->>Arrays: Read Other Metadata Sections
    
    MetadataParser->>Dictionary: Build Field Default Values Dictionary
    MetadataParser->>Dictionary: Build Parameter Default Values Dictionary
    
    alt Version > 24
        MetadataParser->>Dictionary: Build Attribute Type Ranges Dictionary
    end
    
    alt Version > 16 && Version < 27
        MetadataParser->>MetadataParser: Process Metadata Usage
    end
```

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:77-157]()

## Version-Specific Structure Parsing

The metadata format has evolved across different Unity versions, and the parser accommodates these changes using the `VersionAttribute`. This attribute, applied to fields in metadata structures, indicates which versions of the IL2CPP metadata format include that field.

```mermaid
classDiagram
    class "VersionAttribute" {
        +double Min
        +double Max
        +VersionAttribute()
    }
    
    class "Il2CppGlobalMetadataHeader" {
        +uint sanity
        +int version
        ...
        +uint rgctxEntriesOffset [Max=24.1]
        +int rgctxEntriesCount [Max=24.1]
        +uint metadataUsageListsOffset [Min=19, Max=24.5]
        +int metadataUsageListsCount [Min=19, Max=24.5]
        ...
    }
    
    VersionAttribute -- "Il2CppGlobalMetadataHeader" : applied to fields
```

The `BinaryStream` class handles reading version-specific fields by checking the `VersionAttribute` and determining whether to read the field based on the detected metadata version.

Sources: [Il2CppDumper/Attributes/VersionAttribute.cs:4-11](), [Il2CppDumper/IO/BinaryStream.cs:115-181](), [Il2CppDumper/Il2Cpp/MetadataClass.cs:5-420]()

## String and Reference Resolution

The Metadata class provides several methods to resolve strings and other references within the metadata:

1. **`GetStringFromIndex`**: Retrieves a string from the metadata's string table by its index.
2. **`GetStringLiteralFromIndex`**: Retrieves a string literal by its index.
3. **`GetFieldDefaultValueFromIndex`**: Retrieves the default value for a field.
4. **`GetParameterDefaultValueFromIndex`**: Retrieves the default value for a method parameter.
5. **`GetCustomAttributeIndex`**: Resolves custom attribute indices.

```mermaid
classDiagram
    class "Metadata" {
        -Dictionary<uint, string> stringCache
        +string GetStringFromIndex(uint index)
        +string GetStringLiteralFromIndex(uint index)
        +bool GetFieldDefaultValueFromIndex(int index, out Il2CppFieldDefaultValue value)
        +bool GetParameterDefaultValueFromIndex(int index, out Il2CppParameterDefaultValue value)
        +int GetCustomAttributeIndex(Il2CppImageDefinition imageDef, int customAttributeIndex, uint token)
    }
```

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:165-213]()

## Metadata Usage Processing

For metadata versions between 16 and 27, the `ProcessingMetadataUsage` method creates a lookup dictionary that maps different types of metadata usages (such as type references, method references, etc.) to their corresponding indices. This is essential for connecting the metadata information with the actual IL2CPP binary.

```mermaid
flowchart TD
    A["ProcessingMetadataUsage()"] --> B["Initialize metadataUsageDic"]
    B --> C["Process metadataUsageLists"]
    C --> D["For each metadataUsageList"]
    D --> E["For each entry in list"]
    E --> F["Get metadataUsagePair"]
    F --> G["Extract usage type and index"]
    G --> H["Add to metadataUsageDic"]
    H --> I{"More entries?"}
    I -->|"Yes"| E
    I -->|"No"| J{"More lists?"}
    J -->|"Yes"| D
    J -->|"No"| K["Calculate metadataUsagesCount"]
```

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:216-240]()

## Structure Size Calculation

The Metadata class includes a `SizeOf` method that computes the size of metadata structures at runtime, which is necessary for correctly interpreting the binary data. This method uses reflection to determine the size of each field, accounting for primitive types, enums, and arrays.

```mermaid
flowchart TD
    A["SizeOf(Type type)"] --> B["Initialize size = 0"]
    B --> C["For each field in type"]
    C --> D{"Has VersionAttribute?"}
    D -->|"Yes"| E{"Version in range?"}
    D -->|"No"| F{"Field type is primitive?"}
    E -->|"No"| C
    E -->|"Yes"| F
    F -->|"Yes"| G["Add primitive type size"]
    F -->|"No"| H{"Field type is enum?"}
    H -->|"Yes"| I["Add enum underlying type size"]
    H -->|"No"| J{"Field type is array?"}
    J -->|"Yes"| K["Add array length from attribute"]
    J -->|"No"| L["Recursive call to SizeOf"]
    G --> M{"More fields?"}
    I --> M
    K --> M
    L --> M
    M -->|"Yes"| C
    M -->|"No"| N["Return size"]
```

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:256-298]()

## Key Metadata Structure Relationships

The following diagram illustrates the relationships between key metadata structures:

```mermaid
classDiagram
    class "Il2CppGlobalMetadataHeader" {
        +Various offsets and sizes
    }
    
    class "Il2CppAssemblyDefinition" {
        +int imageIndex
        +uint token
        +Il2CppAssemblyNameDefinition aname
    }
    
    class "Il2CppImageDefinition" {
        +uint nameIndex
        +int assemblyIndex
        +int typeStart
        +uint typeCount
    }
    
    class "Il2CppTypeDefinition" {
        +uint nameIndex
        +uint namespaceIndex
        +int parentIndex
        +int fieldStart
        +int methodStart
        +ushort method_count
        +ushort field_count
    }
    
    class "Il2CppMethodDefinition" {
        +uint nameIndex
        +int declaringType
        +int returnType
        +int parameterStart
        +ushort parameterCount
    }
    
    class "Il2CppFieldDefinition" {
        +uint nameIndex
        +int typeIndex
        +uint token
    }
    
    class "Il2CppParameterDefinition" {
        +uint nameIndex
        +uint token
        +int typeIndex
    }
    
    "Il2CppGlobalMetadataHeader" --> "Il2CppAssemblyDefinition" : assembliesOffset
    "Il2CppGlobalMetadataHeader" --> "Il2CppImageDefinition" : imagesOffset
    "Il2CppGlobalMetadataHeader" --> "Il2CppTypeDefinition" : typeDefinitionsOffset
    "Il2CppGlobalMetadataHeader" --> "Il2CppMethodDefinition" : methodsOffset
    "Il2CppGlobalMetadataHeader" --> "Il2CppFieldDefinition" : fieldsOffset
    "Il2CppGlobalMetadataHeader" --> "Il2CppParameterDefinition" : parametersOffset
    
    "Il2CppAssemblyDefinition" --> "Il2CppImageDefinition" : imageIndex references
    "Il2CppImageDefinition" --> "Il2CppTypeDefinition" : typeStart/typeCount indexes
    "Il2CppTypeDefinition" --> "Il2CppMethodDefinition" : methodStart/method_count indexes
    "Il2CppTypeDefinition" --> "Il2CppFieldDefinition" : fieldStart/field_count indexes
    "Il2CppMethodDefinition" --> "Il2CppParameterDefinition" : parameterStart/parameterCount indexes
```

Sources: [Il2CppDumper/Il2Cpp/MetadataClass.cs:5-420]()

## Conclusion

The metadata parsing system is a critical component of Il2CppDumper that extracts comprehensive information about the original .NET assemblies from the IL2CPP metadata file. This data, combined with information from the IL2CPP binary, allows the tool to reconstruct the original .NET assembly structure and facilitate reverse engineering of IL2CPP applications.

The system is designed to handle different versions of the IL2CPP metadata format through version-specific field attributes and runtime structure size calculation. It provides essential services like string resolution, reference lookup, and metadata usage mapping that are used by other components in the Il2CppDumper tool.

---

# Page: Section Helper System

# Section Helper System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/ExecutableFormats/WebAssemblyMemory.cs](Il2CppDumper/ExecutableFormats/WebAssemblyMemory.cs)
- [Il2CppDumper/Utils/Il2CppExecutor.cs](Il2CppDumper/Utils/Il2CppExecutor.cs)
- [Il2CppDumper/Utils/SectionHelper.cs](Il2CppDumper/Utils/SectionHelper.cs)

</details>



## Purpose and Scope

The Section Helper System is a critical component of Il2CppDumper responsible for locating and navigating different sections within executable files. It provides utilities for identifying and extracting code and metadata structures from various binary formats, which is essential for the reverse engineering process of IL2CPP-compiled applications. This system serves as a bridge between raw binary data and the higher-level metadata processing components.

For information about how the extracted data is further processed, see [Metadata Processing](#4).

Sources: [Il2CppDumper/Utils/SectionHelper.cs:7-22]()

## Section Types and Organization

The Section Helper System organizes binary files into three primary section types:

| Section Type | Description | Purpose in Il2CppDumper |
|-------------|-------------|-------------------------|
| Exec (`exec`) | Executable sections containing code | Used to find method implementations |
| Data (`data`) | Initialized data sections | Contains strings, data structures, and pointers |
| BSS (`bss`) | Block Started by Symbol (uninitialized data) sections | Contains runtime-allocated data structures |

Each section is represented by the `SearchSection` structure that contains information about its location in the file and its virtual memory address range.

```mermaid
classDiagram
    class "SectionHelper" {
        -List~SearchSection~ exec
        -List~SearchSection~ data
        -List~SearchSection~ bss
        -Il2Cpp il2Cpp
        -int methodCount
        -int typeDefinitionsCount
        -long metadataUsagesCount
        -int imageCount
        -bool pointerInExec
        +FindCodeRegistration()
        +FindMetadataRegistration()
    }
    
    class "SearchSection" {
        +ulong offset
        +ulong offsetEnd
        +ulong address
        +ulong addressEnd
    }
    
    "SectionHelper" --o "SearchSection" : Contains
```

Sources: [Il2CppDumper/Utils/SectionHelper.cs:9-21]()

## Section Helper Initialization

The SectionHelper is initialized with information about the IL2CPP binary and key counts that help identify structures within the binary:

```mermaid
sequenceDiagram
    participant "Il2CppExecutor" as Executor
    participant "SectionHelper" as Helper
    participant "Il2Cpp" as Il2Cpp
    
    Executor->>Helper: Create SectionHelper(il2Cpp, methodCount, typeDefsCount, metadataUsagesCount, imageCount)
    Helper->>Helper: Store parameters
    Executor->>Helper: SetSection(type, sections)
    Helper->>Helper: Parse section data
    Executor->>Helper: FindCodeRegistration()
    Helper->>Il2Cpp: Read binary data
    Helper-->>Executor: Return code registration address
    Executor->>Helper: FindMetadataRegistration()
    Helper->>Il2Cpp: Read binary data
    Helper-->>Executor: Return metadata registration address
```

Sources: [Il2CppDumper/Utils/SectionHelper.cs:23-30](), [Il2CppDumper/Utils/Il2CppExecutor.cs:321-324]()

## Binary Format Support

The Section Helper System supports various executable formats by providing specialized methods to set section information from the corresponding file format structures:

```mermaid
graph TD
    SH["SectionHelper"]
    
    ELF32["SetSection for ELF32"]
    ELF64["SetSection for ELF64"]
    MACHO["SetSection for Mach-O"]
    MACHO64["SetSection for Mach-O 64-bit"]
    PE["SetSection for PE"]
    NSO["SetSection for NSO"]
    WEB["SetSection for WebAssembly"]
    
    SH --> ELF32
    SH --> ELF64
    SH --> MACHO
    SH --> MACHO64
    SH --> PE
    SH --> NSO
    SH --> WEB
    
    ELF32 --> SEC["SearchSection Instances"]
    ELF64 --> SEC
    MACHO --> SEC
    MACHO64 --> SEC
    PE --> SEC
    NSO --> SEC
    WEB --> SEC
    
    SEC --> EX["exec sections"]
    SEC --> DA["data sections"]
    SEC --> BS["bss sections"]
```

Sources: [Il2CppDumper/Utils/SectionHelper.cs:32-149]()

## Finding Code and Metadata Registrations

One of the primary purposes of the Section Helper System is to locate the code and metadata registration structures in the binary. These structures are vital entry points for extracting information about types, methods, and other IL2CPP metadata.

### Code Registration Finding Process

The `FindCodeRegistration` method follows a sophisticated process to locate the code registration structure:

1. For newer IL2CPP versions (≥24.2), it uses different search strategies depending on the binary format:
   - For ELF format, it first searches in executable sections (`FindCodeRegistrationExec`), then falls back to data sections
   - For other formats, it searches data sections first, then executable sections

2. For older IL2CPP versions, it uses the `FindCodeRegistrationOld` method, which searches for specific patterns in the binary.

```mermaid
flowchart TD
    Start["FindCodeRegistration()"] --> VersionCheck{"IL2CPP Version >= 24.2?"}
    
    VersionCheck -->|"Yes"| FormatCheck{"Is ELF format?"}
    VersionCheck -->|"No"| OldMethod["FindCodeRegistrationOld()"]
    
    FormatCheck -->|"Yes"| ExecSearch["FindCodeRegistrationExec()"]
    ExecSearch -->|"Not found"| DataSearch["FindCodeRegistrationData()"]
    ExecSearch -->|"Found"| SetFlag["Set pointerInExec = true"]
    
    FormatCheck -->|"No"| DataSearchFirst["FindCodeRegistrationData()"]
    DataSearchFirst -->|"Not found"| ExecSearchFallback["FindCodeRegistrationExec()"]
    DataSearchFirst -->|"Found"| ReturnData["Return address"]
    
    ExecSearchFallback -->|"Found"| SetFlag2["Set pointerInExec = true"]
    
    SetFlag --> ReturnExec["Return address"]
    DataSearch --> ReturnFallback["Return address"]
    SetFlag2 --> ReturnExecFallback["Return address"]
    
    OldMethod --> ReturnOld["Return address"]
```

Sources: [Il2CppDumper/Utils/SectionHelper.cs:167-196](), [Il2CppDumper/Utils/SectionHelper.cs:351-407]()

### Metadata Registration Finding Process

Similarly, the `FindMetadataRegistration` method locates the metadata registration structure by:

1. Checking the IL2CPP version to determine the appropriate search strategy
2. Using different methods depending on the version:
   - For versions ≥27, it uses `FindMetadataRegistrationV21`
   - For older versions but ≥19, it uses `FindMetadataRegistrationOld`
   - For versions <19, it returns 0 (not supported)

Sources: [Il2CppDumper/Utils/SectionHelper.cs:198-209](), [Il2CppDumper/Utils/SectionHelper.cs:211-327]()

## Search Strategies

The Section Helper System employs several key strategies to find critical structures:

### Pattern Matching

For newer IL2CPP versions, it searches for specific byte patterns like the "mscorlib.dll" string (defined in `featureBytes`), which is a reliable landmark in the binary:

```mermaid
graph TD
    Start["Search Process"] --> FindBytes["Search for 'mscorlib.dll' byte pattern"]
    FindBytes --> FindRef1["Find references to this string"]
    FindRef1 --> FindRef2["Find references to those references"]
    FindRef2 --> FindRef3["Find references to those references"]
    FindRef3 --> CheckOffsets["Calculate offset to code registration structure"]
    CheckOffsets --> Return["Return address"]
```

Sources: [Il2CppDumper/Utils/SectionHelper.cs:349-407]()

### Pointer Validation

The system provides several methods to validate pointers and ensure they point to valid data:

- `CheckPointerRangeDataRa`: Checks if a pointer is within data section range
- `CheckPointerRangeExecVa`: Checks if pointers are within executable section ranges
- `CheckPointerRangeDataVa`: Checks if pointers are within data section ranges
- `CheckPointerRangeBssVa`: Checks if pointers are within BSS section ranges

Sources: [Il2CppDumper/Utils/SectionHelper.cs:329-347]()

## Integration with WebAssembly Support

The Section Helper System is particularly important for WebAssembly support, where traditional section headers may not be present. The `WebAssemblyMemory` class uses a specialized approach to set up sections:

```mermaid
sequenceDiagram
    participant "WebAssembly IL2Cpp" as WASM
    participant "SectionHelper" as Helper
    
    WASM->>Helper: GetSectionHelper(methodCount, typeDefinitionsCount, imageCount)
    WASM->>Helper: SetSection(SearchSectionType.Exec, execSection)
    WASM->>Helper: SetSection(SearchSectionType.Data, dataSection)
    WASM->>Helper: SetSection(SearchSectionType.Bss, bssSection)
    WASM->>Helper: FindCodeRegistration()
    WASM->>Helper: FindMetadataRegistration()
    Helper-->>WASM: Return addresses
```

In WebAssembly, the sections are defined with special considerations:
- Exec section: starts at offset 0 with a size equal to the method count (as a hack)
- Data section: starts at offset 1024 and extends to the end of the file
- BSS section: starts at the specified BSS start address and extends to the theoretical maximum

Sources: [Il2CppDumper/ExecutableFormats/WebAssemblyMemory.cs:43-71]()

## Utility Functions

The Section Helper also provides several utility functions for working with binary data:

### Reference Finding

The `FindReference` method is used to locate all references to a specific address within data sections:

```mermaid
flowchart LR
    Start["FindReference(addr)"] --> Loop["For each data section"]
    Loop --> Check{"Is pointer == addr?"}
    Check -->|"Yes"| Yield["Yield address"]
    Check -->|"No"| Next["Move to next pointer"]
    Next --> Check
    Yield --> Next
```

This method is particularly important for finding structures that reference known data.

Sources: [Il2CppDumper/Utils/SectionHelper.cs:409-426]()

## Integration with Il2CppExecutor

The Section Helper is a critical component in the Il2CppDumper workflow, used by the `Il2CppExecutor` class to locate the necessary structures for metadata extraction:

```mermaid
graph TD
    Exec["Il2CppExecutor"]
    Helper["SectionHelper"]
    Il2Cpp["Il2Cpp"]
    Metadata["Metadata"]
    
    Exec -->|"Creates"| Helper
    Exec -->|"Passes"| Il2Cpp
    Exec -->|"Uses methodCount from"| Metadata
    Exec -->|"Uses typeDefinitionsCount from"| Metadata
    
    Helper -->|"Searches in"| Il2Cpp
    Helper -->|"Returns addresses to"| Exec
    
    Exec -->|"Uses addresses for initialization"| Il2Cpp
```

Sources: [Il2CppDumper/Utils/Il2CppExecutor.cs:321-324]()

## Summary

The Section Helper System is a fundamental component of Il2CppDumper that bridges the gap between raw binary data and higher-level metadata processing. By effectively locating critical structures within various binary formats, it enables the extraction and analysis of IL2CPP-compiled applications, which is essential for the reverse engineering process.

---

# Page: Binary I/O System

# Binary I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Attributes/VersionAttribute.cs](Il2CppDumper/Attributes/VersionAttribute.cs)
- [Il2CppDumper/IO/BinaryStream.cs](Il2CppDumper/IO/BinaryStream.cs)
- [Il2CppDumper/Il2Cpp/Il2CppClass.cs](Il2CppDumper/Il2Cpp/Il2CppClass.cs)
- [Il2CppDumper/Il2Cpp/Metadata.cs](Il2CppDumper/Il2Cpp/Metadata.cs)
- [Il2CppDumper/Il2Cpp/MetadataClass.cs](Il2CppDumper/Il2Cpp/MetadataClass.cs)

</details>



## Purpose and Scope

The Binary I/O System forms the foundation for reading and processing binary data in Il2CppDumper. It provides a structured framework for parsing IL2CPP binaries and metadata files with version-specific handling. This system abstracts the complexity of binary file access, offering type-safe reading capabilities for both primitive types and complex structures.

For information about specific metadata parsing logic, see [Metadata Parsing](#4.1). For details on how sections are located within binary files, see [Section Helper System](#4.2).

## System Overview

```mermaid
graph TD
    subgraph "Binary I/O System"
        BS["BinaryStream"]
        MD["Metadata"]
        VA["VersionAttribute"]
        
        BS -->|"extends"| MD
        VA -->|"influences"| BS
    end
    
    subgraph "External Components"
        EF["Executable Formats"]
        MP["Metadata Processing"]
        SH["Section Helper"]
    end
    
    BS -->|"used by"| EF
    MD -->|"provides data to"| MP
    BS -->|"supports"| SH
```

**Diagram: Binary I/O System Overview**

Sources: [Il2CppDumper/IO/BinaryStream.cs:10-250](), [Il2CppDumper/Il2Cpp/Metadata.cs:10-299](), [Il2CppDumper/Attributes/VersionAttribute.cs:5-10]()

## Core Components

### BinaryStream Class

The `BinaryStream` class is the cornerstone of the Binary I/O System. It encapsulates a .NET `Stream` object and provides methods for reading various data types while maintaining stream position tracking.

```mermaid
classDiagram
    class BinaryStream {
        +double Version
        +bool Is32Bit
        +ulong ImageBase
        -Stream stream
        -BinaryReader reader
        -BinaryWriter writer
        -Dictionary~Type,MethodInfo~ genericMethodCache
        -Dictionary~FieldInfo,VersionAttribute[]~ attributeCache
        +ReadBoolean() bool
        +ReadByte() byte
        +ReadInt16() short
        +ReadInt32() int
        +ReadUInt32() uint
        +ReadInt64() long
        +ReadUInt64() ulong
        +ReadClass~T~() T
        +ReadClassArray~T~(count) T[]
        +ReadStringToNull(addr) string
        +Position ulong
        +Length ulong
        +Dispose() void
    }
```

**Diagram: BinaryStream Class Structure**

Sources: [Il2CppDumper/IO/BinaryStream.cs:10-250]()

`BinaryStream` provides:
- Methods for reading primitive types (integers, floats, booleans)
- Generic methods for reading complex structures via reflection
- Position control for navigating the binary stream
- Support for version-specific field reading

### Primitive Type Reading

The `BinaryStream` class offers direct methods for reading common primitive types:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `ReadBoolean()` | `bool` | Reads a 1-byte boolean value |
| `ReadByte()` | `byte` | Reads an unsigned byte |
| `ReadSByte()` | `sbyte` | Reads a signed byte |
| `ReadInt16()` | `short` | Reads a 2-byte signed integer |
| `ReadUInt16()` | `ushort` | Reads a 2-byte unsigned integer |
| `ReadInt32()` | `int` | Reads a 4-byte signed integer |
| `ReadUInt32()` | `uint` | Reads a 4-byte unsigned integer |
| `ReadInt64()` | `long` | Reads an 8-byte signed integer |
| `ReadUInt64()` | `ulong` | Reads an 8-byte unsigned integer |
| `ReadSingle()` | `float` | Reads a 4-byte floating point value |
| `ReadDouble()` | `double` | Reads an 8-byte floating point value |
| `ReadIntPtr()` | `long` | Reads a pointer-sized signed integer (4 or 8 bytes) |
| `ReadUIntPtr()` | `ulong` | Reads a pointer-sized unsigned integer (4 or 8 bytes) |

Sources: [Il2CppDumper/IO/BinaryStream.cs:34-63](), [Il2CppDumper/IO/BinaryStream.cs:216-224]()

### Complex Structure Reading

The system's real power lies in its ability to read complex data structures using reflection:

```mermaid
sequenceDiagram
    participant Client
    participant BinaryStream as "BinaryStream"
    participant Reflection as "Reflection System"
    
    Client->>BinaryStream: "ReadClass<T>(addr)"
    BinaryStream->>BinaryStream: "Position = addr"
    BinaryStream->>Reflection: "Get fields of type T"
    loop "For each field"
        BinaryStream->>Reflection: "Check VersionAttribute"
        alt "Version in range"
            alt "Primitive type"
                BinaryStream->>BinaryStream: "ReadPrimitive()"
            else "Complex type"
                BinaryStream->>BinaryStream: "ReadClass<FieldType>()"
            else "Array"
                BinaryStream->>BinaryStream: "ReadClassArray<ElementType>()"
            end
        else "Not in version range"
            BinaryStream->>BinaryStream: "Skip field"
        end
    end
    BinaryStream->>Client: "Return populated object"
```

**Diagram: Complex Structure Reading Process**

Sources: [Il2CppDumper/IO/BinaryStream.cs:114-183]()

## Version-Aware Binary Parsing

### VersionAttribute System

The Binary I/O System uses the `VersionAttribute` to handle different IL2CPP versions. This attribute can be applied to fields to specify which IL2CPP versions they are valid for:

```mermaid
graph TD
    A["Start field reading"] --> B{"Field has\nVersionAttribute?"}
    B -->|"Yes"| C{"Current version\nin range?"}
    B -->|"No"| D["Read field value"]
    C -->|"Yes"| D
    C -->|"No"| E["Skip field"]
    D --> F["Process next field"]
    E --> F
```

**Diagram: Version-Aware Field Reading Logic**

Sources: [Il2CppDumper/IO/BinaryStream.cs:126-150](), [Il2CppDumper/Attributes/VersionAttribute.cs:5-10]()

The `VersionAttribute` has two properties:
- `Min`: The minimum IL2CPP version for which the field is valid (defaults to 0)
- `Max`: The maximum IL2CPP version for which the field is valid (defaults to 99)

Example usage in the code:

```
[Version(Min = 21, Max = 27.2)]
public uint attributesInfoOffset;
```

### Version Detection

The system automatically detects the IL2CPP version from the metadata file header and uses this information to adapt its parsing strategy:

```mermaid
graph TD
    A["Read metadata header"] --> B["Extract version number"]
    B --> C{"Version supported?"}
    C -->|"No"| D["Throw NotSupportedException"]
    C -->|"Yes"| E["Adjust parsing strategy"]
    E --> F["Process version-specific fields"]
```

**Diagram: Version Detection Process**

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:45-58]()

## Metadata Class

The `Metadata` class extends `BinaryStream` and adds specialized functionality for reading IL2CPP metadata:

```mermaid
classDiagram
    BinaryStream <|-- Metadata
    
    class BinaryStream {
        +ReadClass~T~() T
        +ReadClassArray~T~() T[]
    }
    
    class Metadata {
        +Il2CppGlobalMetadataHeader header
        +Il2CppImageDefinition[] imageDefs
        +Il2CppTypeDefinition[] typeDefs
        +Il2CppMethodDefinition[] methodDefs
        +Il2CppFieldDefinition[] fieldDefs
        +Il2CppStringLiteral[] stringLiterals
        -Dictionary~uint,string~ stringCache
        +GetStringFromIndex(index) string
        +GetStringLiteralFromIndex(index) string
        +GetFieldDefaultValueFromIndex(index) bool
        +GetCustomAttributeIndex(imageDef, index, token) int
    }
```

**Diagram: Metadata Class Structure**

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:10-299]()

Key features of the `Metadata` class:
- Validation of metadata file format and version
- Reading of all metadata structures (types, methods, fields, etc.)
- String handling with caching for efficiency
- Version-specific adjustments for metadata formats

### String Handling

The system implements efficient string handling with caching to avoid redundant reads:

```mermaid
graph TD
    A["GetStringFromIndex(index)"] --> B{"String in cache?"}
    B -->|"Yes"| C["Return cached string"]
    B -->|"No"| D["Read string from binary"]
    D --> E["Add to cache"]
    E --> C
```

**Diagram: String Caching Process**

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:180-188](), [Il2CppDumper/IO/BinaryStream.cs:206-214]()

Two main string reading methods are provided:
- `GetStringFromIndex`: Reads a string from the metadata string pool
- `GetStringLiteralFromIndex`: Reads a string literal from the string literal section

## Integration with Other Systems

The Binary I/O System serves as a foundation for several other components in Il2CppDumper:

```mermaid
graph TD
    subgraph "Binary I/O System"
        BS["BinaryStream"]
        MD["Metadata"]
    end
    
    subgraph "Executable Format System"
        PE["PE Format"]
        ELF["ELF Format"]
        MACHO["Macho Format"]
        NSO["NSO Format"]
        WASM["WebAssembly Format"]
    end
    
    subgraph "Output Generation"
        SG["StructGenerator"]
        DAG["DummyAssemblyGenerator"]
        SCG["ScriptGenerator"]
        ID["Il2CppDecompiler"]
    end
    
    BS -->|"used by"| PE
    BS -->|"used by"| ELF
    BS -->|"used by"| MACHO
    BS -->|"used by"| NSO
    BS -->|"used by"| WASM
    
    MD -->|"provides data to"| SG
    MD -->|"provides data to"| DAG
    MD -->|"provides data to"| SCG
    MD -->|"provides data to"| ID
```

**Diagram: Binary I/O System Integration**

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:10-299](), [Il2CppDumper/IO/BinaryStream.cs:10-250]()

## Performance Considerations

The Binary I/O System implements several optimizations:

1. **Method Caching**: The system caches reflection methods for reading types to avoid the overhead of repeated reflection lookups
2. **Attribute Caching**: Version attributes are cached to speed up field reading
3. **String Caching**: Repeatedly accessed strings are cached to avoid redundant binary reads
4. **Smart Type Reading**: The system adapts to different IL2CPP versions, only reading fields that are relevant

Sources: [Il2CppDumper/IO/BinaryStream.cs:18-31](), [Il2CppDumper/Il2Cpp/Metadata.cs:41-42]()

## Field Size Calculation

The `Metadata` class includes a `SizeOf` method that calculates the size of structures in memory, which is essential for proper binary parsing:

```mermaid
graph TD
    A["SizeOf(type)"] --> B["Initialize size = 0"]
    B --> C["Get all fields in type"]
    C --> D["Loop through each field"]
    D --> E{"Field has Version\nAttribute?"}
    E -->|"Yes"| F{"Current version\nin range?"}
    E -->|"No"| G{"Field type is\nprimitive?"}
    F -->|"No"| D
    F -->|"Yes"| G
    G -->|"Yes"| H["Add primitive type size"]
    G -->|"No"| I{"Field type is\nenum?"}
    I -->|"Yes"| J["Add underlying enum type size"]
    I -->|"No"| K{"Field type is\narray?"}
    K -->|"Yes"| L["Add array length from attribute"]
    K -->|"No"| M["Recursively call SizeOf(fieldType)"]
    H --> N["Next field"]
    J --> N
    L --> N
    M --> N
    N --> D
    D -->|"Done"| O["Return total size"]
```

**Diagram: Structure Size Calculation Process**

Sources: [Il2CppDumper/Il2Cpp/Metadata.cs:256-297]()

---

# Page: Output Generation

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Il2Cpp/Il2Cpp.cs](Il2CppDumper/Il2Cpp/Il2Cpp.cs)
- [Il2CppDumper/Outputs/HeaderConstants.cs](Il2CppDumper/Outputs/HeaderConstants.cs)
- [Il2CppDumper/Outputs/Il2CppDecompiler.cs](Il2CppDumper/Outputs/Il2CppDecompiler.cs)
- [Il2CppDumper/Outputs/StructGenerator.cs](Il2CppDumper/Outputs/StructGenerator.cs)
- [Il2CppDumper/Outputs/StructInfo.cs](Il2CppDumper/Outputs/StructInfo.cs)
- [Il2CppDumper/Utils/DummyAssemblyGenerator.cs](Il2CppDumper/Utils/DummyAssemblyGenerator.cs)

</details>



This page documents the output generation system of Il2CppDumper, which is responsible for converting the extracted IL2CPP metadata and binary information into various useful formats for further analysis and reverse engineering. The output generators take the processed IL2CPP data and transform it into C/C++ headers, script files for disassemblers, dummy .NET assemblies, and decompiled C# code.

For information about how IL2CPP data is extracted and processed before output generation, see [Metadata Processing](#4).

## Output Types Overview

Il2CppDumper can generate several types of output files to help with IL2CPP application analysis:

| Output Type | File | Purpose |
| ----------- | ---- | ------- |
| C/C++ Structure Definitions | il2cpp.h | Provides C/C++ structure definitions matching IL2CPP's internal data structures for use in disassemblers |
| Disassembler Scripts | script.json | Contains information about methods, metadata, and strings for integration with disassemblers like IDA Pro, Ghidra, and Binary Ninja |
| String Literals | stringliteral.json | Contains extracted string literals and their addresses |
| Dummy .NET Assemblies | DummyDLL directory | Reconstructed .NET assemblies that can be loaded in tools like dnSpy or dotPeek |
| Decompiled C# Code | dump.cs | Decompiled C# code representation of the original application |

```mermaid
graph TD
    subgraph "Input Data"
        A["Il2CppExecutor"] --> B["Metadata"]
        A --> C["Il2Cpp Binary"]
    end
    
    subgraph "Output Generators"
        D["StructGenerator"]
        E["DummyAssemblyGenerator"]
        F["Il2CppDecompiler"]
    end
    
    subgraph "Output Files"
        G["il2cpp.h"]
        H["script.json"]
        I["stringliteral.json"]
        J["DummyDLL/*.dll"]
        K["dump.cs"]
    end
    
    A --> D
    A --> E
    A --> F
    
    D --> G
    D --> H
    D --> I
    E --> J
    F --> K
    
    style A stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:35-40](), [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:27-33](), [Il2CppDumper/Outputs/Il2CppDecompiler.cs:17-22]()

## Structure Generation (il2cpp.h)

The Structure Generator creates a C/C++ header file (`il2cpp.h`) that defines the structures used by IL2CPP runtime. This is particularly useful for static analysis in disassemblers, as it allows proper type reconstruction and improves readability of the disassembled code.

### Process Overview

The StructGenerator follows these steps to create the il2cpp.h output:

1. Create unique names for IL2CPP types
2. Process generic class information
3. Build struct definitions for each type
4. Add field definitions to structs
5. Add method and vtable information
6. Add array class structures
7. Generate version-specific IL2CPP headers
8. Write the combined header file

```mermaid
flowchart TD
    A["Initialize StructGenerator"] --> B["Create Struct Names Dictionary"]
    B --> C["Process Generic Classes"]
    C --> D["Add Structs for Type Definitions"]
    D --> E["Add Generic Class Structs"]
    E --> F["Create il2cpp.h Header"]
    F --> G["Add Version-Specific Headers"]
    G --> H["Add Type Structs"]
    H --> I["Add Array Class Structs"]
    I --> J["Add Method Info Structs"]
    J --> K["Write Final il2cpp.h"]
    
    style A stroke-width:2px
    style F stroke-width:2px
    style K stroke-width:2px
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:42-432](), [Il2CppDumper/Outputs/HeaderConstants.cs:5-44]()

### Header Contents

The `il2cpp.h` file contains:
- Common header definitions (e.g., `Il2CppObject`, `Il2CppClass`, `MethodInfo`)
- IL2CPP version-specific structures (compatibility for different Unity versions)
- Generated structures for all IL2CPP types
- Array class definitions
- Method information structures

The header generation is affected by the detected IL2CPP version, with different headers being selected based on the version number. The version-appropriate header is included from the predefined constants in the HeaderConstants class.

Sources: [Il2CppDumper/Outputs/HeaderConstants.cs:5-681](), [Il2CppDumper/Outputs/StructGenerator.cs:394-431]()

## Script Generation (script.json and stringliteral.json)

The StructGenerator also produces script files for disassemblers, primarily:
- `script.json`: Contains information about methods, metadata, and strings
- `stringliteral.json`: A separate file containing string literals and their addresses

### script.json Contents

The script.json file includes:
- **ScriptMethod**: Method signatures and addresses 
- **ScriptMetadata**: Information about types, fields, and metadata
- **ScriptString**: String literals and their addresses
- **ScriptMetadataMethod**: Method information with linkage to implementations
- **Addresses**: Array of function addresses for analysis

```mermaid
graph TD
    subgraph "script.json"
        A["ScriptMethod[]"] 
        B["ScriptMetadata[]"]
        C["ScriptString[]"]
        D["ScriptMetadataMethod[]"]
        E["Addresses[]"]
    end
    
    F["Disassembler Scripts"] --> G["IDA Pro Script"]
    F --> H["Ghidra Script"]
    F --> I["Binary Ninja Script"]
    
    subgraph "Processing Steps"
        J["Process Methods"] --> A
        K["Process Metadata Usage"] --> B
        K --> C
        K --> D
        L["Process Function Addresses"] --> E
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:74-139](), [Il2CppDumper/Outputs/StructGenerator.cs:230-264](), [Il2CppDumper/Outputs/StructGenerator.cs:266-368]()

### Metadata Usage Processing

The script generator processes metadata usage information to help disassemblers identify and properly display:
- Type information
- IL2CPP type definitions
- Method definitions
- Field information
- String literals
- Method references

This information is critical for tools like IDA Pro, Ghidra, and Binary Ninja to properly annotate the disassembled code with type and method information.

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:266-341](), [Il2CppDumper/Outputs/StructGenerator.cs:434-519]()

## Dummy Assembly Generation

The DummyAssemblyGenerator creates .NET assemblies that represent the original .NET types from IL2CPP. These assemblies can be loaded in standard .NET tools like dnSpy or dotPeek, allowing for better inspection of the code structure.

### Generation Process

1. Create assemblies based on IL2CPP image definitions
2. Process type definitions to create corresponding .NET types
3. Add nested types and establish type relationships
4. Process generic parameters
5. Handle parent types and interfaces
6. Add fields, methods, properties, and events
7. Apply custom attributes when available
8. Generate dummy method bodies

```mermaid
flowchart TD
    A["Initialize DummyAssemblyGenerator"] --> B["Create Assemblies"]
    B --> C["Create Types"]
    C --> D["Add Nested Types"]
    D --> E["Process Generic Parameters"]
    E --> F["Set Base Types & Interfaces"]
    F --> G["Add Fields"]
    G --> H["Add Methods"]
    H --> I["Add Properties"]
    I --> J["Add Events"]
    J --> K["Add Custom Attributes"]
    K --> L["Generate Method Bodies"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style L stroke-width:2px
```

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:27-448]()

### Assembly Structure

The generated assemblies maintain the original structure:
- Namespace hierarchy
- Type relationships
- Generic parameters
- Method signatures
- Field definitions
- Custom attributes (when available)

The assemblies include special attributes to annotate IL2CPP-specific information:
- AddressAttribute: Contains the method's address in the binary
- FieldOffsetAttribute: Contains field offset information
- TokenAttribute: Contains the metadata token
- MetadataOffsetAttribute: Used for default values

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:32-40](), [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:123-216]()

## C# Decompilation (dump.cs)

The Il2CppDecompiler produces a `dump.cs` file containing a decompiled representation of the original C# code. Unlike the DummyAssemblyGenerator, this doesn't produce executable assemblies but rather human-readable C# code.

### Decompilation Process

1. Process all image definitions from IL2CPP metadata
2. For each type, extract:
   - Namespace and type name
   - Type attributes and modifiers
   - Parent class and interfaces
3. Decompile fields with:
   - Access modifiers
   - Field type and name
   - Default values when available
4. Decompile properties with:
   - Access modifiers
   - Property type and name
   - Getter/setter information
5. Decompile methods with:
   - Access modifiers
   - Method signatures
   - Parameter information
   - Generic instantiations

```mermaid
flowchart TD
    A["Initialize Il2CppDecompiler"] --> B["Open Output File"]
    B --> C["Process Images"]
    C --> D["Process Type Definitions"]
    D --> E["Decompile Type Structure"]
    E --> F["Decompile Fields"]
    F --> G["Decompile Properties"]
    G --> H["Decompile Methods"]
    H --> I["Add Generic Method Info"]
    I --> J["Write Output"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style J stroke-width:2px
```

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:25-397]()

### Output Features

The dump.cs file includes:
- Full namespace and type hierarchy
- Access modifiers and type attributes
- Field and property definitions with types
- Method signatures with parameters
- Generic method instantiations
- Method address information (RVA, offset, VA)
- Custom attribute information

The output is enhanced with additional technical information useful for reverse engineering:
- Method addresses (when available)
- Virtual method slot information
- Generic instantiation details
- Metadata offsets for default values

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:251-268](), [Il2CppDumper/Outputs/Il2CppDecompiler.cs:358-382]()

## Output Generation Flow

The complete output generation process integrates all generators to produce a comprehensive set of files for analysis:

```mermaid
graph TD
    subgraph "Core Components"
        A["Il2CppExecutor"] --> B["Metadata"]
        A --> C["Il2Cpp Binary"]
    end
    
    subgraph "Output Generators"
        D["StructGenerator"]
        E["DummyAssemblyGenerator"]
        F["Il2CppDecompiler"]
    end
    
    subgraph "Binary Analysis"
        G["Method Pointers"]
        H["Type Definitions"]
        I["Field Definitions"]
        J["Property Definitions"]
        K["Method Definitions"]
        L["String Literals"]
    end
    
    subgraph "Output Files"
        M["il2cpp.h"]
        N["script.json"]
        O["stringliteral.json"]
        P["DummyDLL/*.dll"]
        Q["dump.cs"]
    end
    
    A --> D
    A --> E
    A --> F
    
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    C --> L
    
    G --> D
    G --> E
    G --> F
    H --> D
    H --> E
    H --> F
    I --> D
    I --> E
    I --> F
    J --> E
    J --> F
    K --> D
    K --> E
    K --> F
    L --> D
    L --> F
    
    D --> M
    D --> N
    D --> O
    E --> P
    F --> Q
    
    style A stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:42-43](), [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:27-33](), [Il2CppDumper/Outputs/Il2CppDecompiler.cs:25-27]()

## Version Compatibility

Il2CppDumper's output generation system adapts to different IL2CPP versions, which vary significantly in their internal structure. The tool supports:

| IL2CPP Version Range | Supported Features |
| -------------------- | ------------------ |
| v16 - v21            | Basic structure generation, limited metadata support |
| v22 - v24.1          | Full struct generation, with version-specific headers |
| v24.2 - v24.5        | Enhanced code module support |
| v27 - v27.2          | Updated method and type handling |
| v29 - v31            | Latest metadata format support |

The version detection and adaptation are handled automatically, with version-specific code paths throughout the output generators.

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:394-427](), [Il2CppDumper/Il2Cpp/Il2Cpp.cs:45-68](), [Il2CppDumper/Il2Cpp/Il2Cpp.cs:120-158]()

## Integration with Disassemblers

The output files, especially `il2cpp.h` and `script.json`, are designed to integrate with popular disassemblers to enhance the reverse engineering experience:

| Disassembler | Script | Integration Method |
| ------------ | ------ | ------------------ |
| IDA Pro | ida.py | Loads functions, structures, and strings |
| Ghidra | ghidra.py | Creates function signatures and data types |
| Binary Ninja | binaryninja.py | Maps types and functions |

The integration scripts use the generated files to:
1. Define types and structures in the disassembler
2. Annotate function addresses with proper names and signatures
3. Apply type information to function parameters and return values
4. Mark string references
5. Identify and label class methods

This integration significantly improves the readability and navigability of the disassembled code.

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:376-378](), [Il2CppDumper/Outputs/StructGenerator.cs:134-138]()

## Performance Considerations

The output generation process can be memory-intensive for large applications:

1. The StructGenerator builds in-memory representations of all types before writing them out
2. The DummyAssemblyGenerator creates complete .NET assemblies in memory
3. The Il2CppDecompiler accumulates the entire decompiled code before writing

For very large applications, this can lead to high memory usage. The tool attempts to optimize memory usage by:

- Storing type names in dictionaries to avoid redundant string operations
- Using string builders for efficient string concatenation
- Employing caching mechanisms for repeated information

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:17-28](), [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:13-25]()

---

# Page: C Structure Generation

# C Structure Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Il2Cpp/Il2Cpp.cs](Il2CppDumper/Il2Cpp/Il2Cpp.cs)
- [Il2CppDumper/Outputs/HeaderConstants.cs](Il2CppDumper/Outputs/HeaderConstants.cs)
- [Il2CppDumper/Outputs/StructGenerator.cs](Il2CppDumper/Outputs/StructGenerator.cs)
- [Il2CppDumper/Outputs/StructInfo.cs](Il2CppDumper/Outputs/StructInfo.cs)

</details>



## Purpose and Scope

This page documents the C structure generation system in Il2CppDumper, which is responsible for creating C header files (`il2cpp.h`) containing structure definitions derived from IL2CPP metadata. These C structures allow reverse engineers to understand the memory layout of IL2CPP types and facilitate analysis in disassemblers and debuggers. For details about script generation for disassemblers, see [Script Generation](#5.2).

## Overview

The structure generation system takes the parsed IL2CPP metadata and binary information to produce C structure definitions that match the runtime layout of types within the Unity IL2CPP application. These structures help reverse engineers understand class hierarchies, field layouts, and method signatures when analyzing disassembled code.

```mermaid
flowchart TD
    A["Il2CppExecutor"] --> B["StructGenerator"]
    B --> C["Process Types"]
    C --> D["Generate Structure Names"]
    C --> E["Process Fields"]
    C --> F["Process Methods"]
    C --> G["Handle Generic Classes"]
    C --> H["Build Virtual Tables"]
    B --> I["Generate il2cpp.h"]
    I --> J["Generic Type Definitions"]
    I --> K["Version-Specific Headers"]
    I --> L["User-Defined Types"]
    I --> M["Array Types"]
    I --> N["Method Info Structures"]
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:12-41](), [Il2CppDumper/Outputs/StructGenerator.cs:42-432]()

## Structure Generation Process

The structure generation process involves several key steps, as outlined below:

1. Initialize the `StructGenerator` with an `Il2CppExecutor` instance
2. Generate unique structure names for each type definition
3. Build a dictionary for generic class name mapping
4. Process each type definition to create structure definitions
5. Generate array class structures
6. Generate method info structures
7. Write the complete header file

### 1. Initialization

The `StructGenerator` is initialized with an `Il2CppExecutor` which provides access to both the IL2CPP metadata and binary information.

```mermaid
classDiagram
    class StructGenerator {
        -Il2CppExecutor executor
        -Metadata metadata
        -Il2Cpp il2Cpp
        -Dictionary~Il2CppTypeDefinition, string~ structNameDic
        -List~StructInfo~ structInfoList
        +StructGenerator(Il2CppExecutor)
        +WriteScript(string outputDir)
    }
    
    class Il2CppExecutor {
        +metadata: Metadata
        +il2Cpp: Il2Cpp
    }
    
    class StructInfo {
        +string TypeName
        +bool IsValueType
        +string Parent
        +List~StructFieldInfo~ Fields
        +List~StructFieldInfo~ StaticFields
        +StructVTableMethodInfo[] VTableMethod
        +List~StructRGCTXInfo~ RGCTXs
    }
    
    Il2CppExecutor <-- StructGenerator
    StructGenerator --> StructInfo : creates
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:35-40](), [Il2CppDumper/Outputs/StructInfo.cs:6-15]()

### 2. Structure Name Generation

The system first creates unique C-friendly names for each type in the IL2CPP metadata. This involves:

1. Iterating through all type definitions in the metadata
2. Creating a unique name for each type
3. Handling naming conflicts and C keywords
4. Building a dictionary mapping type definitions to structure names

```csharp
// Example of structure name generation process
private void CreateStructNameDic(Il2CppTypeDefinition typeDef)
{
    // Generate a unique, valid C identifier for the type
    var structName = FixName(executor.GetTypeDefName(typeDef, false, false));
    
    // Handle naming conflicts
    if (structNameHashSet.Contains(structName))
    {
        // Create alternative name
    }
    
    // Store the mapping
    structNameDic.Add(typeDef, structName);
}
```

The `FixName` method ensures the generated name is a valid C identifier by:
- Prefixing with underscore if the name starts with a number
- Replacing invalid characters with underscores
- Handling C keywords by prefixing them with an underscore

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:45-57](), [Il2CppDumper/Outputs/StructGenerator.cs:521-540]()

### 3. Generic Class Processing

Generic classes require special handling to generate proper structure names that include the type arguments:

1. For each generic instance type, a structure name is created that includes the generic arguments
2. A mapping is built between the IL2CPP generic class and its corresponding structure name
3. This mapping is used later when generating fields or method parameters of generic types

```mermaid
flowchart LR
    A["Generic Class\nDictionary<int, string>"] --> B["Generate Structure Name\nSystem_Collections_Generic_Dictionary_int_string_o"]
    B --> C["Add to Generic Class Dictionary"]
    C --> D["Use in Field/Method Processing"]
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:58-73](), [Il2CppDumper/Outputs/StructGenerator.cs:618-636]()

### 4. Type Structure Generation

For each type definition, the system:

1. Creates a `StructInfo` object representing the C structure
2. Adds parent type information for inheritance
3. Processes fields including type conversion from IL2CPP types to C types
4. Builds virtual method tables
5. Adds runtime generic context information

```mermaid
flowchart TD
    A["AddStruct(typeDef)"] --> B["Create StructInfo"]
    B --> C["AddParents(typeDef, structInfo)"]
    B --> D["AddFields(typeDef, structInfo, null)"]
    B --> E["AddVTableMethod(structInfo, typeDef)"]
    B --> F["AddRGCTX(structInfo, typeDef)"]
    D --> G["Process Field Types"]
    G --> H["Handle Value Types"]
    G --> I["Handle Reference Types"]
    G --> J["Handle Generics"]
    G --> K["Handle Arrays"]
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:697-707](), [Il2CppDumper/Outputs/StructGenerator.cs:722-735](), [Il2CppDumper/Outputs/StructGenerator.cs:736-772](), [Il2CppDumper/Outputs/StructGenerator.cs:774-809]()

### 5. Type Conversion

One of the most important functions is `ParseType`, which converts IL2CPP types to corresponding C types:

1. Basic types are mapped directly (e.g., `IL2CPP_TYPE_I4` → `int32_t`)
2. Value types are mapped to their structure name with "_o" suffix
3. Reference types are mapped to their structure name with "_o*" suffix
4. Arrays are mapped to specially generated array structures
5. Generic parameters are resolved using the generic context if available

This system handles all the complex type system of C# when mapping to C, including:

| IL2CPP Type | C Type |
|-------------|--------|
| IL2CPP_TYPE_VOID | void |
| IL2CPP_TYPE_BOOLEAN | bool |
| IL2CPP_TYPE_CHAR | uint16_t |
| IL2CPP_TYPE_I4 | int32_t |
| IL2CPP_TYPE_CLASS | StructName_o* |
| IL2CPP_TYPE_VALUETYPE | StructName_o |
| IL2CPP_TYPE_ARRAY | ElementType_array* |
| IL2CPP_TYPE_GENERICINST | StructName_with_GenericArgs_o* |

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:542-676]()

### 6. Header File Generation

The final step is generating the `il2cpp.h` file, which includes:

1. A generic header with common structures and definitions
2. Version-specific headers for IL2CPP class and method structures (varies by IL2CPP version)
3. All the generated user type structures
4. Array class definitions
5. Method info structures

```mermaid
flowchart TD
    A["WriteScript(outputDir)"] --> B["Process all types"]
    B --> C["Generate Structures"]
    C --> D["Build Header File"]
    D --> E["Add Generic Header"]
    D --> F["Add Version-Specific Header"]
    D --> G["Add User Structures"]
    D --> H["Add Array Structures"]
    D --> I["Add Method Structures"]
    D --> J["Write to il2cpp.h"]
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:386-431](), [Il2CppDumper/Outputs/HeaderConstants.cs:5-43]()

## Version Handling

The C Structure Generation system supports multiple IL2CPP versions by selecting the appropriate structure definitions based on the detected IL2CPP version:

```csharp
switch (il2Cpp.Version)
{
    case 22:
        sb.Append(HeaderConstants.HeaderV22);
        break;
    case 23:
    case 24:
        sb.Append(HeaderConstants.HeaderV240);
        break;
    // Other versions...
    default:
        Console.WriteLine($"WARNING: This il2cpp version [{il2Cpp.Version}] does not support generating .h files");
        return;
}
```

Each version header defines the necessary IL2CPP runtime structures like `Il2CppClass`, `MethodInfo`, etc., which have different layouts in different IL2CPP versions.

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:396-426](), [Il2CppDumper/Outputs/HeaderConstants.cs:45-681]()

## Structure Definition Format

The generated structures follow this general pattern:

```c
struct TypeName_o {
    // Parent class fields (if any)
    ParentType_o parent;
    
    // Fields
    FieldType1 fieldName1;
    FieldType2 fieldName2;
    
    // Static fields are in a separate section
    
    // Virtual method table if applicable
};
```

For array types, special structures are generated:

```c
struct ElementType_array {
    Il2CppObject obj;
    Il2CppArrayBounds *bounds;
    il2cpp_array_size_t max_length;
    ElementType m_Items[65535];
};
```

And for generic method instantiations, custom `MethodInfo` structures are created.

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:905-935]()

## Integration with Disassemblers

The generated `il2cpp.h` file is designed to be used with disassemblers like IDA Pro, Ghidra, and Binary Ninja. When combined with the script files (see [Script Generation](#5.2)), it enables:

1. Proper structure application to binary data
2. Type identification and navigation
3. Better understanding of memory layouts
4. Enhanced reverse engineering of IL2CPP applications

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:42-44]()

## Key Challenges

The C Structure Generation system must handle several challenges:

1. **Type System Differences**: Converting C# types to C types while preserving semantics
2. **Name Conflicts**: Ensuring unique and valid C identifiers for all types
3. **Generic Types**: Properly handling generic instantiations
4. **Version Differences**: Supporting multiple IL2CPP versions with different structure layouts
5. **Circular References**: Managing circular dependencies between types

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:17-33](), [Il2CppDumper/Outputs/StructGenerator.cs:521-540]()

## Limitations

The structure generation system has some limitations:

1. Some complex C# features may not have perfect C equivalents
2. The generated structures represent a best effort at matching the runtime layout but may not be 100% accurate in all cases
3. Support is limited to specific IL2CPP versions (22-31 as of the current implementation)
4. Very complex generic nestings may not be handled perfectly

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:396-426]()

---

# Page: Script Generation

# Script Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Il2CppDumper.sln](Il2CppDumper.sln)
- [Il2CppDumper/Outputs/HeaderConstants.cs](Il2CppDumper/Outputs/HeaderConstants.cs)
- [Il2CppDumper/Outputs/ScriptJson.cs](Il2CppDumper/Outputs/ScriptJson.cs)
- [Il2CppDumper/Outputs/StructInfo.cs](Il2CppDumper/Outputs/StructInfo.cs)
- [Il2CppDumper/Utils/FileDialogNative.cs](Il2CppDumper/Utils/FileDialogNative.cs)
- [Il2CppDumper/Utils/OpenFileDialog.cs](Il2CppDumper/Utils/OpenFileDialog.cs)
- [Il2CppDumper/Utils/PELoader.cs](Il2CppDumper/Utils/PELoader.cs)

</details>



This page documents the Script Generation system in Il2CppDumper, which creates JSON files containing mappings between IL2CPP binary addresses and reconstructed type/method information. These script files enable reverse engineers to analyze IL2CPP applications by automatically annotating code in disassemblers such as IDA Pro, Ghidra, and Binary Ninja.

For information about generating C structure definitions, see [C Structure Generation](#5.1). For details about dummy DLL generation, see [Dummy DLL Generation](#5.3).

## Overview

The Script Generation subsystem creates JSON files with mappings that associate memory addresses in IL2CPP binaries with human-readable method names, strings, and metadata information. The primary output is `script.json`, which contains structured data that can be processed by disassembler scripts to enhance the reverse engineering experience.

```mermaid
flowchart TD
    subgraph "Input"
        A1["IL2CPP Binary"]
        A2["global-metadata.dat"]
    end
    
    subgraph "Processing"
        B1["Il2CppExecutor"]
        B2["Metadata Parser"]
        B3["Binary Parser"]
        B4["ScriptGenerator"]
    end
    
    subgraph "Output"
        C1["script.json"]
        C2["stringliteral.json"]
    end
    
    subgraph "Disassembler Scripts"
        D1["ida.py"]
        D2["ghidra.py"] 
        D3["binaryninja.py"]
    end
    
    A1 --> B3
    A2 --> B2
    B2 --> B1
    B3 --> B1
    B1 --> B4
    B4 --> C1
    B4 --> C2
    C1 --> D1
    C1 --> D2
    C1 --> D3
    C2 --> D1
    C2 --> D2
    C2 --> D3
```

Sources: Il2CppDumper/Outputs/ScriptJson.cs

## Script JSON Structure

The `script.json` file follows a specific structure defined by the `ScriptJson` class. It contains several collections of data that map addresses to different types of information.

```mermaid
classDiagram
    class ScriptJson {
        +List~ScriptMethod~ ScriptMethod
        +List~ScriptString~ ScriptString
        +List~ScriptMetadata~ ScriptMetadata
        +List~ScriptMetadataMethod~ ScriptMetadataMethod
        +ulong[] Addresses
    }
    
    class ScriptMethod {
        +ulong Address
        +string Name
        +string Signature
        +string TypeSignature
    }
    
    class ScriptString {
        +ulong Address
        +string Value
    }
    
    class ScriptMetadata {
        +ulong Address
        +string Name
        +string Signature
    }
    
    class ScriptMetadataMethod {
        +ulong Address
        +string Name
        +ulong MethodAddress
    }
    
    ScriptJson --> ScriptMethod : contains
    ScriptJson --> ScriptString : contains
    ScriptJson --> ScriptMetadata : contains
    ScriptJson --> ScriptMetadataMethod : contains
```

Sources: Il2CppDumper/Outputs/ScriptJson.cs

### Data Components

The script.json file contains the following key components:

1. **ScriptMethod**: Maps method addresses to their names and signatures
   - `Address`: The memory address of the method
   - `Name`: The human-readable method name
   - `Signature`: Method parameter and return type information
   - `TypeSignature`: Type information related to the method

2. **ScriptString**: Maps addresses to string literal values
   - `Address`: The memory address of the string
   - `Value`: The actual string content

3. **ScriptMetadata**: Contains metadata information at specific addresses
   - `Address`: The memory address of the metadata
   - `Name`: The name of the metadata item
   - `Signature`: Additional metadata information

4. **ScriptMetadataMethod**: Links metadata method information
   - `Address`: The address of the metadata method structure
   - `Name`: The name of the method
   - `MethodAddress`: The actual implementation address

5. **Addresses**: An array of important addresses that might be used for pattern matching.

Sources: Il2CppDumper/Outputs/ScriptJson.cs

## Integration with Disassemblers

The generated script files (script.json and stringliteral.json) are designed to be consumed by disassembler-specific Python scripts. These scripts process the JSON data to enhance the disassembly by applying meaningful names, comments, and type information.

```mermaid
flowchart LR
    subgraph "Il2CppDumper Output"
        A1["script.json"]
        A2["stringliteral.json"]
        A3["il2cpp.h"]
    end
    
    subgraph "Disassembler Scripts"
        B1["ida.py/ida_with_struct.py"]
        B2["ghidra.py/ghidra_with_struct.py"]
        B3["binaryninja.py"]
    end
    
    subgraph "Disassemblers"
        C1["IDA Pro"]
        C2["Ghidra"]
        C3["Binary Ninja"]
    end
    
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A2 --> B1
    A2 --> B2
    A2 --> B3
    A3 -.-> B1
    A3 -.-> B2
    A3 -.-> B3
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
```

Sources: Il2CppDumper/Outputs/HeaderConstants.cs, Il2CppDumper/Outputs/ScriptJson.cs

### Key Disassembler Enhancements

When the script.json file is processed by a disassembler script, it provides the following improvements to the reverse engineering experience:

1. **Method Naming**: Replaces cryptic function addresses with descriptive method names, including class name, method name, and parameters.

2. **String References**: Annotates string literal references with their actual content.

3. **Metadata Annotations**: Marks important IL2CPP metadata structures with their corresponding names and types.

4. **Type Information**: Applies type information to enhance the understanding of data structures.

## Usage Workflow

The typical workflow for using the script generation feature involves:

1. Running Il2CppDumper on an IL2CPP binary and its metadata
2. Obtaining the generated script.json and stringliteral.json files
3. Loading the target binary in a supported disassembler (IDA Pro, Ghidra, or Binary Ninja)
4. Running the appropriate disassembler script which consumes the JSON files
5. Working with the enhanced disassembly that now contains readable method names and annotations

## Implementation Structure

The script generation functionality is implemented in a way that abstracts away the differences between various IL2CPP versions and disassembler targets.

```mermaid
flowchart TD
    A["Il2CppExecutor"] --> B["ScriptGenerator"]
    B --> C1["Generate ScriptMethod entries"]
    B --> C2["Generate ScriptString entries"]
    B --> C3["Generate ScriptMetadata entries"]
    B --> C4["Generate ScriptMetadataMethod entries"]
    C1 --> D["Serialize to script.json"]
    C2 --> D
    C3 --> D
    C4 --> D
    C2 --> E["Serialize to stringliteral.json"]
```

Sources: Il2CppDumper/Outputs/ScriptJson.cs

## Header Constants

To properly interpret IL2CPP structures during the reverse engineering process, Il2CppDumper includes several versions of C structure definitions in `HeaderConstants.cs`. These definitions help the disassembler scripts correctly interpret memory layouts when working with different Unity versions.

The header constants include definitions for essential IL2CPP structures like:
- `Il2CppClass`
- `MethodInfo`
- `Il2CppType`
- `Il2CppObject`
- `VirtualInvokeData`
- `Il2CppArrayBounds`

Different versions of these structures are provided to accommodate changes in the IL2CPP runtime across Unity versions.

Sources: Il2CppDumper/Outputs/HeaderConstants.cs

## Summary

The Script Generation system is a core component of Il2CppDumper that significantly enhances reverse engineering capabilities for IL2CPP applications. By automatically mapping addresses to meaningful names and type information, it transforms raw binary analysis into a more comprehensible process, saving reverse engineers considerable time and effort.

This system works in conjunction with the [C Structure Generation](#5.1) system, which provides complementary C structure definitions, and the [Disassembler Integration](#6) systems, which leverage the script outputs to enhance specific reverse engineering tools.

---

# Page: Dummy DLL Generation

# Dummy DLL Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/ExecutableFormats/MachoFat.cs](Il2CppDumper/ExecutableFormats/MachoFat.cs)
- [Il2CppDumper/Outputs/DummyAssemblyExporter.cs](Il2CppDumper/Outputs/DummyAssemblyExporter.cs)
- [Il2CppDumper/Outputs/Il2CppDecompiler.cs](Il2CppDumper/Outputs/Il2CppDecompiler.cs)
- [Il2CppDumper/Utils/DummyAssemblyGenerator.cs](Il2CppDumper/Utils/DummyAssemblyGenerator.cs)

</details>



## Purpose and Scope

The Dummy DLL Generation system creates .NET assembly files (DLLs) that represent the original .NET code structure of an IL2CPP-compiled Unity game. These generated DLLs are not executable code but contain metadata reflecting the original classes, methods, fields, properties, and other type information. This feature primarily serves reverse engineering purposes, allowing analysts to understand and navigate the original code structure using standard .NET tools.

For information about C# decompilation, which focuses on generating human-readable C# code rather than assembly files, see [C# Decompilation](#5.4).

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:11-13](), [Il2CppDumper/Outputs/DummyAssemblyExporter.cs:5-8]()

## System Overview

The Dummy DLL Generation system transforms IL2CPP metadata and binary information into .NET assemblies that mirror the original codebase structure. It uses the Mono.Cecil library to create and manipulate assembly definitions, which are then written to disk as DLL files that can be opened with standard .NET tools.

### System Architecture

```mermaid
flowchart TD
    subgraph "Input"
        A1["IL2CPP Binary"]
        A2["global-metadata.dat"]
    end

    subgraph "Core Processing"
        B1["Il2CppExecutor"]
        B2["DummyAssemblyGenerator"]
        B3["DummyAssemblyExporter"]
    end

    subgraph "Generated Assemblies"
        C1["IL2CppDummyDll.dll (Library support)"]
        C2["Assembly1.dll"]
        C3["Assembly2.dll"]
        C4["AssemblyN.dll"]
    end

    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> C1
    B2 --> C2
    B2 --> C3
    B2 --> C4
    B2 --> B3
    B3 --"Exports to disk"--> C1
    B3 --"Exports to disk"--> C2
    B3 --"Exports to disk"--> C3
    B3 --"Exports to disk"--> C4
```

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:27-35](), [Il2CppDumper/Outputs/DummyAssemblyExporter.cs:7-20]()

## Key Components

### DummyAssemblyGenerator

The `DummyAssemblyGenerator` class is the core component responsible for creating the assembly definitions that represent the original .NET code. It:

1. Creates assembly definitions for each IL2CPP image
2. Populates these assemblies with type definitions
3. Adds fields, methods, properties, events, and attributes to types
4. Adds metadata such as memory addresses and field offsets

The generator maintains several dictionaries to track relationship mappings:
- Type definitions (`typeDefinitionDic`)
- Field definitions (`fieldDefinitionDic`)
- Property definitions (`propertyDefinitionDic`)
- Method definitions (`methodDefinitionDic`)
- Generic parameters (`genericParameterDic`)

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:11-26]()

### DummyAssemblyExporter

The `DummyAssemblyExporter` static class provides a simple export mechanism to write the generated assemblies to disk in a "DummyDll" directory.

Sources: [Il2CppDumper/Outputs/DummyAssemblyExporter.cs:5-22]()

## Generation Process

The Dummy DLL generation process involves multiple passes through the IL2CPP metadata to build a complete representation of the original .NET assemblies.

```mermaid
sequenceDiagram
    participant P as "Program"
    participant E as "Il2CppExecutor"
    participant G as "DummyAssemblyGenerator"
    participant Ex as "DummyAssemblyExporter"

    P->>E: Initialize with IL2CPP binary and metadata
    P->>G: Create with executor and addToken parameter
    G->>G: Load IL2CppDummyDll assembly
    G->>G: Create assembly definitions (Pass 1)
    Note over G: Create class definitions and nesting relationships
    G->>G: Process type references (Pass 2)
    Note over G: Add parent types, interfaces, and generic parameters
    G->>G: Add members to types (Pass 3)
    Note over G: Add fields, methods, properties, events
    G->>G: Add custom attributes (Pass 4)
    Note over G: For IL2CPP v21+ add attributes to types and members
    P->>Ex: Export assemblies to DummyDll directory
    Ex->>Ex: Write each assembly to disk
```

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:27-448]()

### Pass 1: Assembly and Type Creation

The first pass creates assembly definitions for each IL2CPP image and type definitions for all types. It establishes the basic type hierarchy:

1. Creates assembly definitions with correct names and versions
2. Creates type definitions in appropriate assemblies
3. Establishes nested type relationships

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:56-114]()

### Pass 2: Type References Processing

The second pass processes type references to establish inheritance hierarchies and generic parameters:

1. Adds token information (if requested)
2. Adds generic parameters to generic types
3. Sets parent (base) type references
4. Adds interface implementations

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:115-160]()

### Pass 3: Member Addition

The third pass adds members to the type definitions:

1. Adds fields with type, access modifiers, and attributes
2. Adds methods with parameters, return types, and generic parameters
3. Adds properties with associated getters and setters
4. Adds events with add, remove, and raise methods
5. Adds field offsets, method addresses, and default values

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:161-384]()

### Pass 4: Custom Attribute Addition

For IL2CPP versions 21 and above, a fourth pass adds custom attributes to types and members:

1. Adds custom attributes to types
2. Adds custom attributes to fields, methods, properties, and events
3. Adds custom attributes to method parameters

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:385-448]()

## Structure of Generated DLLs

The generated DLLs contain detailed metadata about the original types and members. This information is represented using standard .NET assembly structures but enhanced with custom attributes to include IL2CPP-specific information.

### Type Information

Each type in the generated DLLs includes:

- Namespace and name
- Access modifiers (public, internal, private, etc.)
- Type attributes (sealed, abstract, static, etc.)
- Base type and implemented interfaces
- Generic parameters (for generic types)
- Nested types
- Token values (if enabled)

### Member Information

Members of types include:

#### Fields
- Name and type
- Access modifiers
- Static, readonly, const modifiers
- Default values (when available)
- Memory offsets

#### Methods
- Name and return type
- Parameters with types and modifiers
- Access modifiers
- Virtual/abstract/override modifiers
- Generic parameters (for generic methods)
- Method addresses in the IL2CPP binary

#### Properties
- Name and type
- Associated getter and setter methods
- Access modifiers

#### Events
- Name and delegate type
- Associated add, remove, and raise methods

### Custom Attributes

The generated DLLs include several custom attributes that provide additional information useful for reverse engineering:

1. **AddressAttribute**: Contains the memory address (RVA, Offset, VA) of methods in the IL2CPP binary
2. **FieldOffsetAttribute**: Contains the memory offset of fields in the IL2CPP binary
3. **TokenAttribute**: Contains the metadata token of types and members
4. **MetadataOffsetAttribute**: Contains the offset into the metadata for default values
5. **AttributeAttribute**: Used to represent custom attributes that cannot be fully reconstructed

```mermaid
classDiagram
    class TypeDefinition {
        +string Name
        +string Namespace
        +TypeAttributes Attributes
        +Collection~TypeDefinition~ NestedTypes
        +Collection~FieldDefinition~ Fields
        +Collection~MethodDefinition~ Methods
        +Collection~PropertyDefinition~ Properties
        +Collection~EventDefinition~ Events
        +Collection~CustomAttribute~ CustomAttributes
    }

    class FieldDefinition {
        +string Name
        +FieldAttributes Attributes
        +TypeReference FieldType
        +object Constant
        +Collection~CustomAttribute~ CustomAttributes
    }

    class MethodDefinition {
        +string Name
        +MethodAttributes Attributes
        +TypeReference ReturnType
        +Collection~ParameterDefinition~ Parameters
        +Collection~CustomAttribute~ CustomAttributes
        +MethodBody Body
    }

    class PropertyDefinition {
        +string Name
        +PropertyAttributes Attributes
        +TypeReference PropertyType
        +MethodDefinition GetMethod
        +MethodDefinition SetMethod
        +Collection~CustomAttribute~ CustomAttributes
    }

    class EventDefinition {
        +string Name
        +EventAttributes Attributes
        +TypeReference EventType
        +MethodDefinition AddMethod
        +MethodDefinition RemoveMethod
        +MethodDefinition InvokeMethod
        +Collection~CustomAttribute~ CustomAttributes
    }

    class CustomAttribute {
        +MethodReference Constructor
        +Collection~CustomAttributeArgument~ ConstructorArguments
        +Collection~CustomAttributeNamedArgument~ Fields
        +Collection~CustomAttributeNamedArgument~ Properties
    }

    TypeDefinition "1" *-- "many" FieldDefinition
    TypeDefinition "1" *-- "many" MethodDefinition
    TypeDefinition "1" *-- "many" PropertyDefinition
    TypeDefinition "1" *-- "many" EventDefinition
    TypeDefinition "1" *-- "many" CustomAttribute
    FieldDefinition "1" *-- "many" CustomAttribute
    MethodDefinition "1" *-- "many" CustomAttribute
    PropertyDefinition "1" *-- "many" CustomAttribute
    EventDefinition "1" *-- "many" CustomAttribute
```

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:124-381](), [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:385-445]()

## IL2CppDummyDll Support Assembly

The system includes a special support assembly called `IL2CppDummyDll` that contains the custom attribute definitions used in the generated assemblies. This assembly is embedded as a resource in Il2CppDumper and is loaded as the first assembly when generating the dummy DLLs.

```
IL2CppDummyDll.dll Custom Attributes:
- AddressAttribute
- FieldOffsetAttribute
- TokenAttribute
- MetadataOffsetAttribute
- AttributeAttribute
```

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:33-41]()

## Usage Example

The Dummy DLL generation is typically invoked after executing the main Il2CppDumper process. Here's a simplified usage example:

```
1. Load IL2CPP binary and metadata
2. Create Il2CppExecutor
3. Create DummyAssemblyGenerator with executor
4. Export assemblies using DummyAssemblyExporter
5. Use the generated DLLs with .NET tools (JetBrains dotPeek, dnSpy, etc.)
```

The generated DLLs are placed in a "DummyDll" subdirectory of the output directory.

Sources: [Il2CppDumper/Outputs/DummyAssemblyExporter.cs:7-20]()

## Analysis and Limitations

### Benefits

1. **Structured Navigation**: The generated DLLs provide a structured view of the original code.
2. **Tool Integration**: Can be opened with standard .NET decompilers and reflection tools.
3. **Metadata Preservation**: Important metadata like field offsets and method addresses are preserved.
4. **Type Relationships**: Inheritance hierarchies and interfaces are accurately reconstructed.

### Limitations

1. **Method Bodies**: Method bodies contain minimal stub implementations that return default values.
2. **Custom Attributes**: Some custom attributes may not be fully reconstructed (especially for IL2CPP versions below 29).
3. **Default Values**: Some complex default values may be represented as metadata offsets rather than actual values.
4. **Generic Instantiations**: Some information about generic method instantiations may be limited.

The dummy assemblies are meant for analysis purposes and cannot be executed or compiled.

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:252-273](), [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:562-636]()

---

# Page: C# Decompilation

# C# Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Il2CppDumper.csproj](Il2CppDumper/Il2CppDumper.csproj)
- [Il2CppDumper/Outputs/Il2CppDecompiler.cs](Il2CppDumper/Outputs/Il2CppDecompiler.cs)
- [Il2CppDumper/Program.cs](Il2CppDumper/Program.cs)
- [Il2CppDumper/Utils/DummyAssemblyGenerator.cs](Il2CppDumper/Utils/DummyAssemblyGenerator.cs)

</details>



This document explains how Il2CppDumper generates C# code from IL2CPP metadata. The decompilation process creates a human-readable representation of the original C# classes, methods, properties, and fields from a Unity IL2CPP application. For information about other output formats, see [C Structure Generation](#5.1), [Script Generation](#5.2), and [Dummy DLL Generation](#5.3).

## Overview

The C# decompilation subsystem reconstructs the structure of the original C# code by analyzing metadata and binary information. It outputs a single file called `dump.cs` containing class definitions with their fields, properties, and method signatures (without method bodies, as actual implementation logic is compiled to native code in IL2CPP).

```mermaid
flowchart TD
    A["Il2CppExecutor"] --> B["Il2CppDecompiler"]
    B --> C["dump.cs"]
    
    B -->|"Iterates"| D["Images"]
    D -->|"Contains"| E["TypeDefinitions"]
    E -->|"Contains"| F["Fields"]
    E -->|"Contains"| G["Properties"]
    E -->|"Contains"| H["Methods"]
    
    I["Config"] --> B
    
    A -->|"Provides"| J["Metadata"]
    A -->|"Provides"| K["Il2Cpp Binary"]
```

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:10-23](), [Il2CppDumper/Program.cs:254-273]()

## Decompilation Process

The decompilation process begins when the `Decompile` method of the `Il2CppDecompiler` class is called in the application's workflow. The process follows these steps:

```mermaid
sequenceDiagram
    participant Program
    participant Executor as "Il2CppExecutor"
    participant Decompiler as "Il2CppDecompiler"
    participant File as "dump.cs"
    
    Program->>Executor: Create
    Program->>Decompiler: Create(executor)
    Program->>Decompiler: Decompile(config, outputDir)
    
    Decompiler->>File: Create File
    
    loop For each image
        Decompiler->>File: Write image header
        
        loop For each type in image
            Decompiler->>File: Write namespace
            Decompiler->>File: Write attributes
            Decompiler->>File: Write type declaration
            
            alt If DumpField enabled
                Decompiler->>File: Write fields
            end
            
            alt If DumpProperty enabled
                Decompiler->>File: Write properties
            end
            
            alt If DumpMethod enabled
                Decompiler->>File: Write methods
            end
            
            Decompiler->>File: Write type closing bracket
        end
    end
    
    Decompiler->>File: Close
```

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:25-397](), [Il2CppDumper/Program.cs:254-273]()

## Configuration Options

The decompilation process is customizable through several configuration options that control what elements are included in the output.

| Option | Description | Default |
|--------|-------------|---------|
| DumpField | Include field declarations in output | true |
| DumpProperty | Include property declarations in output | true |
| DumpMethod | Include method declarations in output | true |
| DumpAttribute | Include custom attributes in output | true |
| DumpFieldOffset | Show field offsets in comments | false |
| DumpMethodOffset | Show method addresses/offsets in comments | false |
| DumpTypeDefIndex | Show TypeDefIndex in comments | false |

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:25-45]()

## Components and Classes

### Il2CppDecompiler

The main class responsible for generating C# code is `Il2CppDecompiler`. It uses information from the `Il2CppExecutor` to access parsed metadata and IL2CPP binary data.

```mermaid
classDiagram
    class Il2CppDecompiler {
        -Il2CppExecutor executor
        -Metadata metadata
        -Il2Cpp il2Cpp
        -Dictionary~Il2CppMethodDefinition, string~ methodModifiers
        +Il2CppDecompiler(Il2CppExecutor)
        +Decompile(Config, string outputDir)
        +GetCustomAttribute(Il2CppImageDefinition, int, uint, string) string
        +GetModifiers(Il2CppMethodDefinition) string
    }
```

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:10-23]()

## Type Decompilation Process

The decompilation iterates through all types in the metadata and reconstructs their C# declarations:

1. **Type Declaration**: Outputs the type's visibility, modifiers, and kind (class, struct, interface, enum)
2. **Inheritance**: Adds base class and implemented interfaces
3. **Fields**: Lists fields with their types, accessibility, and initialization values
4. **Properties**: Lists properties with their getter/setter methods
5. **Methods**: Lists methods with their parameters, return types, and accessibility modifiers

### Type Visibility and Modifiers

The decompiler analyzes the type's flags to determine its visibility and modifiers:

```
public/internal/private/protected [static/abstract/sealed] [interface/enum/struct/class] TypeName : BaseType, Interface1, Interface2
```

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:69-105]()

### Field Decompilation

Fields are decompiled with their visibility, modifiers, type, name, and optional default values:

```
[attributes]
public/private/etc [static] [readonly] FieldType FieldName [= DefaultValue];
```

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:114-199]()

### Property Decompilation

Properties are decompiled with their visibility, type, name, and accessor methods:

```
[attributes]
public/private/etc PropertyType PropertyName { get; set; }
```

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:202-236]()

### Method Decompilation

Methods are decompiled with their visibility, modifiers, return type, name, and parameters:

```
[attributes]
public/private/etc [static/virtual/override] ReturnType MethodName([ref/out] ParameterType parameterName [= defaultValue]) { }
```

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:238-383]()

## Custom Attribute Handling

The decompiler can also reconstruct custom attributes applied to types, fields, properties, and methods. The implementation changes depending on the IL2CPP version:

- For versions < 21: No attribute support
- For versions < 29: Uses attribute type ranges and custom attribute generators
- For versions >= 29: Uses attribute data from metadata

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:399-449]()

## Method Modifiers Analysis

The `GetModifiers` method analyzes a method's flags to determine its modifiers:

```mermaid
flowchart TD
    A["GetModifiers(methodDef)"] --> B{"Check access flags"}
    B -->|"PRIVATE"| C["Add 'private'"]
    B -->|"PUBLIC"| D["Add 'public'"]
    B -->|"FAMILY"| E["Add 'protected'"]
    B -->|"ASSEM/FAM_AND_ASSEM"| F["Add 'internal'"]
    B -->|"FAM_OR_ASSEM"| G["Add 'protected internal'"]
    
    A --> H{"Is static?"}
    H -->|"Yes"| I["Add 'static'"]
    
    A --> J{"Is abstract?"}
    J -->|"Yes"| K["Add 'abstract'"]
    J -->|"Yes + REUSE_SLOT"| L["Add 'override'"]
    
    A --> M{"Is final?"}
    M -->|"Yes + REUSE_SLOT"| N["Add 'sealed override'"]
    
    A --> O{"Is virtual?"}
    O -->|"Yes + NEW_SLOT"| P["Add 'virtual'"]
    O -->|"Yes + REUSE_SLOT"| Q["Add 'override'"]
    
    A --> R{"Is PInvoke?"}
    R -->|"Yes"| S["Add 'extern'"]
```

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:451-499]()

## Integration with Program Flow

The C# decompilation is initiated by the `Program` class in the main workflow. After successful initialization of metadata and IL2CPP binary, it creates an `Il2CppExecutor` and uses it to perform decompilation through the following steps:

1. Create an `Il2CppExecutor` with the parsed metadata and IL2CPP binary
2. Create an `Il2CppDecompiler` with the executor
3. Call the `Decompile` method with the configuration and output directory
4. The decompiler writes the C# code to `dump.cs` in the output directory

Sources: [Il2CppDumper/Program.cs:254-273]()

## Output Format

The output file (`dump.cs`) is organized as follows:

1. Image section listing all IL2CPP images and their type start indices
2. Type declarations grouped by their containing images
3. Each type contains:
   - Namespace declaration
   - Custom attributes (if enabled)
   - Type declaration with inheritance
   - Fields section (if enabled)
   - Properties section (if enabled)
   - Methods section (if enabled)

### Example Output Structure

```
// Image 0: Assembly-CSharp - 0

// Namespace: Game
public class Player : MonoBehaviour
{
    // Fields
    public float speed = 5f;
    private Vector3 movement; // 0x18

    // Properties
    public bool IsMoving { get; set; }

    // Methods
    public void Move(Vector3 direction) { }
    protected override void Start() { }
}
```

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:25-45]()

## Limitations

It's important to understand the limitations of the C# decompilation process:

1. **Method Bodies**: IL2CPP compiles method implementations to native code, so method bodies are not reconstructed (shown as empty braces `{ }`)
2. **Generic Instantiations**: Generic method instantiations are shown as comments
3. **Complex Attributes**: Some complex attributes may not be fully reconstructed with their parameters
4. **Local Variables**: Local variables within methods are not recovered
5. **Control Flow**: Original control flow (if/else, loops) cannot be reconstructed

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:350-356](), [Il2CppDumper/Outputs/Il2CppDecompiler.cs:359-382]()

## Related Components

The C# decompilation system interacts with several other components in Il2CppDumper:

1. **Metadata Parser**: Provides type, method, field definitions
2. **IL2CPP Binary Parser**: Provides native code information and method pointers
3. **Executor**: Coordinates between metadata and binary information
4. **Configuration**: Controls decompilation options

For more information on these components, see [Core Architecture](#2), [Metadata Processing](#4), and [Configuration System](#2.2).

---

# Page: Integration with Disassemblers

# Integration with Disassemblers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/ghidra.py](Il2CppDumper/ghidra.py)
- [Il2CppDumper/ida.py](Il2CppDumper/ida.py)
- [Il2CppDumper/ida_py3.py](Il2CppDumper/ida_py3.py)
- [Il2CppDumper/ida_with_struct.py](Il2CppDumper/ida_with_struct.py)
- [Il2CppDumper/ida_with_struct_py3.py](Il2CppDumper/ida_with_struct_py3.py)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page documents how Il2CppDumper integrates with popular reverse engineering disassemblers to enhance analysis of IL2CPP binaries. Il2CppDumper generates scripts and supporting files that, when loaded into disassemblers, provide metadata-rich context for binary analysis workflows. For information about how these files are generated, see [Output Generation](#5).

## Overview

Il2CppDumper's disassembler integration enhances reverse engineering workflows by:

1. Identifying and labeling IL2CPP methods in the binary
2. Adding meaningful names to string literals
3. Applying type information to relevant structures
4. Creating proper function boundaries

Currently, Il2CppDumper supports integration with:
- IDA Pro
- Ghidra
- Binary Ninja

```mermaid
flowchart LR
    subgraph "Il2CppDumper Process"
        A["IL2CPP Binary"] --> B["Il2CppDumper"]
        C["global-metadata.dat"] --> B
        B --> D["Output Files"]
    end
    
    subgraph "Output Files"
        D --> E1["script.json"]
        D --> E2["stringliteral.json"]
        D --> E3["il2cpp.h"]
    end
    
    subgraph "Disassembler Scripts"
        E1 --> F1["ida.py/ida_with_struct.py"]
        E2 --> F1
        E3 --> F1
        
        E1 --> F2["ghidra.py/ghidra_with_struct.py"]
        E2 --> F2
        E3 --> F2
        
        E1 --> F3["Il2CppBinaryNinja"]
        E2 --> F3
        E3 --> F3
    end
    
    subgraph "Disassemblers"
        F1 --> G1["IDA Pro"]
        F2 --> G2["Ghidra"]
        F3 --> G3["Binary Ninja"]
    end
```

Sources: [README.md:42-70](), [Il2CppDumper/ida.py](), [Il2CppDumper/ghidra.py]()

## Generated Output Files

Il2CppDumper produces several files that enable integration with disassemblers:

| File | Purpose |
|------|---------|
| script.json | Contains method addresses, names, signatures, and other metadata |
| stringliteral.json | Contains string literal information extracted from the binary |
| il2cpp.h | C/C++ structure definitions for IL2CPP types |
| ida.py | IDA Pro script for basic integration |
| ida_with_struct.py | IDA Pro script with structure type information |
| ghidra.py | Ghidra script for basic integration |
| ghidra_with_struct.py | Ghidra script with structure type information |
| Il2CppBinaryNinja | Binary Ninja integration plugin |

Sources: [README.md:42-70]()

## Script.json Structure

The `script.json` file is the primary interface between Il2CppDumper and disassembler scripts. It contains several key sections:

```mermaid
classDiagram
    class "script.json" {
        ScriptMethod[]
        ScriptString[]
        ScriptMetadata[]
        ScriptMetadataMethod[]
        Addresses[]
    }
    
    class "ScriptMethod" {
        Address: ulong
        Name: string
        Signature: string
    }
    
    class "ScriptString" {
        Address: ulong
        Value: string
    }
    
    class "ScriptMetadata" {
        Address: ulong
        Name: string
        Signature: string
    }
    
    class "ScriptMetadataMethod" {
        Address: ulong
        Name: string
        MethodAddress: ulong
    }
    
    "script.json" -- "ScriptMethod"
    "script.json" -- "ScriptString"
    "script.json" -- "ScriptMetadata"
    "script.json" -- "ScriptMetadataMethod"
```

Sources: [Il2CppDumper/ida.py:4-10](), [Il2CppDumper/ghidra.py:4-10]()

## Disassembler Integration Process

The process of using Il2CppDumper with disassemblers involves the following steps:

1. Run Il2CppDumper on the IL2CPP binary and metadata
2. Load the binary into the disassembler of choice
3. Run the appropriate script for your disassembler
4. The script processes the information and enhances the disassembler's database

```mermaid
sequenceDiagram
    participant User
    participant Il2CppDumper
    participant Files
    participant Script
    participant Disassembler
    
    User->>Il2CppDumper: Run with IL2CPP binary and metadata
    Il2CppDumper->>Files: Generate output files
    User->>Disassembler: Load IL2CPP binary
    User->>Script: Run appropriate script
    Script->>Files: Load script.json
    Script->>Files: Optionally load il2cpp.h
    Script->>Disassembler: Apply naming
    Script->>Disassembler: Create function boundaries
    Script->>Disassembler: Apply type information
    Script->>Disassembler: Add comments
    Disassembler->>User: Enhanced binary analysis
```

Sources: [Il2CppDumper/ida.py:32-74](), [Il2CppDumper/ghidra.py:28-86]()

## IDA Pro Integration

Il2CppDumper provides two scripts for IDA Pro:

1. `ida.py` - Basic integration that applies naming and comments
2. `ida_with_struct.py` - Enhanced integration that also applies structure type information from the il2cpp.h file

### Basic Script Functionality

The IDA script performs the following operations:

1. Loads the `script.json` file
2. Creates proper function boundaries based on address ranges
3. Sets function names based on method information
4. Adds comments for string literals
5. Labels and comments metadata structures

```mermaid
flowchart TD
    A["Load script.json"] --> B["Process data by category"]
    
    B --> C1["Addresses"]
    B --> C2["ScriptMethod"]
    B --> C3["ScriptString"]
    B --> C4["ScriptMetadata"]
    B --> C5["ScriptMetadataMethod"]
    
    C1 --> D1["Create function boundaries"]
    C2 --> D2["Set function names"]
    C3 --> D3["Label string literals<br>Add string content as comments"]
    C4 --> D4["Label metadata structures<br>Add comments"]
    C5 --> D5["Label metadata method entries<br>Add method information as comments"]
```

Sources: [Il2CppDumper/ida.py:32-74]()

### Using IDA Pro Scripts

To use the IDA Pro integration:

1. Open the IL2CPP binary in IDA Pro
2. Run the appropriate script:
   - For basic naming: File > Script File > Select `ida.py`
   - For naming with type information: File > Script File > Select `ida_with_struct.py`
3. When prompted, select the `script.json` file
4. If using `ida_with_struct.py`, also select the `il2cpp.h` file when prompted
5. Wait for the script to complete

The `ida_with_struct.py` script additionally parses function signatures and applies them to the corresponding functions in IDA, enhancing type information.

Sources: [Il2CppDumper/ida.py:32-74](), [Il2CppDumper/ida_with_struct.py:32-85]()

## Ghidra Integration

Similar to IDA Pro, Il2CppDumper provides scripts for Ghidra:

1. `ghidra.py` - Basic integration for Ghidra
2. `ghidra_with_struct.py` - Enhanced integration with structure type information

### Ghidra Script Functionality

The Ghidra script follows a similar approach to the IDA script:

1. Loads the `script.json` file
2. Creates proper function boundaries
3. Sets function names
4. Labels string literals and adds comments
5. Labels metadata structures

```mermaid
flowchart TD
    A["User loads IL2CPP binary in Ghidra"] --> B["User runs ghidra.py script"]
    B --> C["Script requests script.json file"]
    C --> D["Script processes data categories"]
    
    D --> E1["Methods: Rename functions"]
    D --> E2["Strings: Add labels and comments"]
    D --> E3["Metadata: Add structure names"]
    D --> E4["Methods: Create function boundaries"]
    
    E1 --> F["Enhanced Ghidra database"]
    E2 --> F
    E3 --> F
    E4 --> F
```

Sources: [Il2CppDumper/ghidra.py:28-86]()

### Using Ghidra Scripts

To use the Ghidra integration:

1. Import the IL2CPP binary into a Ghidra project
2. Go to Window > Script Manager
3. Find and run the `ghidra.py` script
4. When prompted, select the `script.json` file
5. Wait for the script to complete

For WASM (WebAssembly) files, a special `ghidra_wasm.py` script is available that works in conjunction with the Ghidra WASM plugin.

Sources: [README.md:61-63](), [Il2CppDumper/ghidra.py:28-86]()

## Binary Ninja Integration

Il2CppDumper also provides integration with Binary Ninja through the `Il2CppBinaryNinja` output. The integration works similarly to the IDA and Ghidra scripts, applying names, comments, and type information to the Binary Ninja database.

## Advanced: Script Data Fields

The disassembler scripts process five main data categories from the `script.json` file:

| Field | Description |
|-------|-------------|
| ScriptMethod | IL2CPP method information (address, name, signature) |
| ScriptString | String literal information (address, value) |
| ScriptMetadata | IL2CPP metadata structures (address, name, signature) |
| ScriptMetadataMethod | Metadata method entries (address, name, method address) |
| Addresses | Array of function addresses to establish function boundaries |

These fields can be selectively processed by modifying the `processFields` list at the top of each script.

```python
processFields = [
    "ScriptMethod",
    "ScriptString",
    "ScriptMetadata",
    "ScriptMetadataMethod",
    "Addresses",
]
```

Sources: [Il2CppDumper/ida.py:4-10](), [Il2CppDumper/ghidra.py:4-10]()

## Troubleshooting

Common issues when using the disassembler integration:

1. **Incorrect base address**: If functions are not properly named, the disassembler may have loaded the binary at a different base address than Il2CppDumper assumed. Both tools need to agree on the base address for the integration to work correctly.

2. **Missing structure information**: When using the `*_with_struct.py` scripts, ensure the `il2cpp.h` file is correctly selected when prompted.

3. **Python version compatibility**: IDA Pro scripts come in both Python 2 (`ida.py`, `ida_with_struct.py`) and Python 3 (`ida_py3.py`, `ida_with_struct_py3.py`) versions. Use the appropriate script for your IDA Pro Python environment.

Sources: [Il2CppDumper/ida.py](), [Il2CppDumper/ida_py3.py]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/ghidra.py](Il2CppDumper/ghidra.py)
- [Il2CppDumper/ida.py](Il2CppDumper/ida.py)
- [Il2CppDumper/ida_py3.py](Il2CppDumper/ida_py3.py)
- [Il2CppDumper/ida_with_struct.py](Il2CppDumper/ida_with_struct.py)
- [Il2CppDumper/ida_with_struct_py3.py](Il2CppDumper/ida_with_struct_py3.py)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This document details how to use the output files generated by Il2CppDumper with IDA Pro to enhance your reverse engineering of IL2CPP applications. This integration allows for automatic function identification, naming, and structure application in IDA Pro. For integration with other disassemblers, see [Ghidra Integration](#6.2) or [Binary Ninja Integration](#6.3).

## Overview

Il2CppDumper provides Python scripts that utilize the generated JSON data to automatically enhance your IDA Pro analysis. These scripts help identify functions, apply meaningful names, add comments for string literals, and optionally apply structure information to make navigating and understanding the IL2CPP code much easier.

```mermaid
flowchart LR
    subgraph "Il2CppDumper Output"
        A1["script.json"]
        A2["stringliteral.json"]
        A3["il2cpp.h"]
    end
    
    subgraph "IDA Pro Scripts"
        B1["ida.py/ida_py3.py"]
        B2["ida_with_struct.py/ida_with_struct_py3.py"]
    end
    
    subgraph "IDA Pro"
        C1["Function Names"]
        C2["Comments"]
        C3["Structure Information"]
    end
    
    A1 --> B1
    A1 --> B2
    A2 -.-> B1
    A2 -.-> B2
    A3 --> B2
    
    B1 --> C1
    B1 --> C2
    B2 --> C1
    B2 --> C2
    B2 --> C3
```

Sources: [Il2CppDumper/ida.py](), [Il2CppDumper/ida_with_struct.py](), [README.md:41-47]()

## Available Scripts

Il2CppDumper provides the following IDA Pro integration scripts:

| Script | Python Version | Description |
|--------|----------------|-------------|
| `ida.py` | Python 2 | Basic script that applies names and comments |
| `ida_with_struct.py` | Python 2 | Advanced script that also applies structure information |
| `ida_py3.py` | Python 3 | Python 3 compatible version of the basic script |
| `ida_with_struct_py3.py` | Python 3 | Python 3 compatible version of the advanced script |

Sources: [Il2CppDumper/ida.py](), [Il2CppDumper/ida_with_struct.py](), [Il2CppDumper/ida_py3.py](), [Il2CppDumper/ida_with_struct_py3.py]()

## Script Functionality

The IDA Pro integration scripts provide several key functionalities:

```mermaid
flowchart TD
    subgraph "Script Components"
        A1["Address Resolution"]
        A2["Function Creation"]
        A3["Name Setting"]
        A4["Type Application"]
        A5["Comment Addition"]
    end
    
    subgraph "Processed Data Types"
        B1["ScriptMethod"]
        B2["ScriptString"]
        B3["ScriptMetadata"]
        B4["ScriptMetadataMethod"]
        B5["Addresses"]
    end
    
    subgraph "IDA Database Enhancements"
        C1["Method Names and Types"]
        C2["String Literals with Comments"]
        C3["Metadata Labels"]
        C4["Function Boundaries"]
    end
    
    A1 --> |"imageBase + addr"| B1
    A1 --> |"imageBase + addr"| B2
    A1 --> |"imageBase + addr"| B3
    A1 --> |"imageBase + addr"| B4
    A1 --> |"imageBase + addr"| B5
    
    A2 --> B5
    A3 --> B1
    A3 --> B2
    A3 --> B3
    A3 --> B4
    A4 --> |"ida_with_struct only"| B1
    A4 --> |"ida_with_struct only"| B3
    A5 --> B2
    A5 --> B3
    A5 --> B4
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
    B4 --> C3
    B5 --> C4
```

Sources: [Il2CppDumper/ida.py:11-76](), [Il2CppDumper/ida_with_struct.py:11-85]()

### Processed Data Types

The scripts process the following data types from the JSON file:

1. **ScriptMethod**: IL2CPP method information
   - Sets function names based on method names
   - Applies function signatures (with `ida_with_struct.py` only)

2. **ScriptString**: String literal information
   - Adds labels like `StringLiteral_1`, `StringLiteral_2`, etc.
   - Adds the actual string value as a comment

3. **ScriptMetadata**: IL2CPP metadata
   - Sets names for metadata structures
   - Adds comments
   - Applies structure types (with `ida_with_struct.py` only)

4. **ScriptMetadataMethod**: Method references in metadata
   - Sets names
   - Adds comments including the method address

5. **Addresses**: Function boundaries
   - Creates proper function definitions in IDA

Sources: [Il2CppDumper/ida.py:4-10](), [Il2CppDumper/ida.py:34-75](), [Il2CppDumper/ida_with_struct.py:34-85]()

## Using the Scripts

### Basic Usage (ida.py/ida_py3.py)

1. Run Il2CppDumper on your target files to generate `script.json`
2. Open your target binary in IDA Pro
3. Run the appropriate script (File > Script file... or Alt+F7)
4. Select the `script.json` file when prompted
5. Wait for the script to finish processing

### Enhanced Usage (ida_with_struct.py/ida_with_struct_py3.py)

1. Run Il2CppDumper on your target files to generate `script.json` and `il2cpp.h`
2. Open your target binary in IDA Pro
3. Run the appropriate script (File > Script file... or Alt+F7)
4. Select the `script.json` file when prompted
5. Select the `il2cpp.h` file when prompted
6. Wait for the script to finish processing

Sources: [Il2CppDumper/ida.py:31-33](), [Il2CppDumper/ida_with_struct.py:31-34]()

## Script Implementation Details

### Address Resolution

Both scripts use the IDA Pro image base to calculate the correct addresses:

```
imageBase = idaapi.get_imagebase()

def get_addr(addr):
    return imageBase + addr
```

This ensures that the addresses from `script.json` are correctly mapped to the loaded binary.

Sources: [Il2CppDumper/ida.py:12-15](), [Il2CppDumper/ida_with_struct.py:12-15]()

### Name Setting

The scripts handle potential naming conflicts by appending the address when a name cannot be set directly:

```
def set_name(addr, name):
    ret = idc.set_name(addr, name, SN_NOWARN | SN_NOCHECK)
    if ret == 0:
        new_name = name + '_' + str(addr)
        ret = idc.set_name(addr, new_name, SN_NOWARN | SN_NOCHECK)
```

Sources: [Il2CppDumper/ida.py:17-21](), [Il2CppDumper/ida_with_struct.py:17-21]()

### Function Creation

The scripts create functions with appropriate boundaries, handling overlapping functions:

```
def make_function(start, end):
    next_func = idc.get_next_func(start)
    if next_func < end:
        end = next_func
    if idc.get_func_attr(start, FUNCATTR_START) == start:
        ida_funcs.del_func(start)
    ida_funcs.add_func(start, end)
```

Sources: [Il2CppDumper/ida.py:23-29](), [Il2CppDumper/ida_with_struct.py:23-29]()

## Structure Application (ida_with_struct.py only)

The `ida_with_struct.py` and `ida_with_struct_py3.py` scripts additionally parse the `il2cpp.h` file and apply structure information to addresses. This significantly enhances the analysis by providing proper type information for functions and data structures:

```
parse_decls(open(hpath, 'rb').read(), 0)
```

For functions and metadata with signatures, the scripts apply the types:

```
if apply_type(addr, parse_decl(signature, 0), 1) == False:
    print "apply_type failed:", hex(addr), signature
```

Sources: [Il2CppDumper/ida_with_struct.py:33](), [Il2CppDumper/ida_with_struct.py:50-51](), [Il2CppDumper/ida_with_struct.py:72-74]()

## Common Issues and Troubleshooting

1. **Script fails to load**: Make sure you're using the correct Python version script
   - For IDA Pro 7.0+, use the Python 3 versions (`ida_py3.py` or `ida_with_struct_py3.py`)
   - For older IDA versions, use the Python 2 versions (`ida.py` or `ida_with_struct.py`)

2. **Type application failures**: If you see "apply_type failed" messages:
   - This typically occurs due to complex C++ types that IDA cannot parse
   - The script will continue processing other items

3. **Name conflicts**: If many names are getting suffixes:
   - This is normal and expected for heavily obfuscated code
   - The script automatically resolves conflicts by appending the address

## Complete Workflow Example

1. Run Il2CppDumper on your Unity game files:
   ```
   Il2CppDumper.exe GameAssembly.dll global-metadata.dat output_directory
   ```

2. The tool generates several files, including:
   - `script.json` (containing function and metadata information)
   - `il2cpp.h` (containing structure definitions)

3. Open `GameAssembly.dll` in IDA Pro

4. Run the appropriate IDA script:
   - For basic information: `ida.py` or `ida_py3.py`
   - For full structure information: `ida_with_struct.py` or `ida_with_struct_py3.py`

5. When prompted, select the `script.json` file (and `il2cpp.h` for structure scripts)

6. After script completion, you'll have:
   - Named functions matching their IL2CPP method names
   - String literals identified with comments
   - Metadata structures properly identified
   - Function boundaries correctly defined
   - Structure types applied (when using `ida_with_struct.py`)

Sources: [README.md:19-32](), [Il2CppDumper/ida.py](), [Il2CppDumper/ida_with_struct.py]()

## Related Documentation

For more information about the output files generated by Il2CppDumper that are used by these scripts, refer to [Script Generation](#5.2) and [C Structure Generation](#5.1).

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/ghidra.py](Il2CppDumper/ghidra.py)
- [Il2CppDumper/ghidra_with_struct.py](Il2CppDumper/ghidra_with_struct.py)
- [Il2CppDumper/ida.py](Il2CppDumper/ida.py)
- [Il2CppDumper/ida_py3.py](Il2CppDumper/ida_py3.py)
- [Il2CppDumper/ida_with_struct.py](Il2CppDumper/ida_with_struct.py)
- [Il2CppDumper/ida_with_struct_py3.py](Il2CppDumper/ida_with_struct_py3.py)
- [Il2CppDumper/il2cpp_header_to_ghidra.py](Il2CppDumper/il2cpp_header_to_ghidra.py)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This document covers the integration between Il2CppDumper and the Ghidra reverse engineering tool. It explains how to use the output files generated by Il2CppDumper with Ghidra to improve the analysis of IL2CPP-compiled Unity applications. For information about IDA Pro integration, see [IDA Pro Integration](#6.1).

## Overview

Il2CppDumper generates several files that facilitate the analysis of IL2CPP binaries in Ghidra. These outputs enhance Ghidra's ability to interpret IL2CPP compiled code by providing accurate function names, metadata, structure definitions, string references, and more.

```mermaid
flowchart TD
    A["Il2CppDumper"] --> B["script.json"]
    A --> C["stringliteral.json"]
    A --> D["il2cpp.h"]
    
    B --> E["ghidra.py"]
    B --> F["ghidra_with_struct.py"]
    C --> E
    C --> F
    D --> G["il2cpp_header_to_ghidra.py"]
    G --> H["il2cpp_ghidra.h"]
    
    E --> I["Ghidra Project"]
    F --> I
    H --> I
```

Sources: [README.md:53-56](), [Il2CppDumper/ghidra.py]()

## Generated Files for Ghidra

Il2CppDumper produces several files specifically designed to enhance Ghidra analysis:

| File | Description | Usage |
|------|-------------|-------|
| `ghidra.py` | Python script for Ghidra | Imports names, strings, and creates functions |
| `ghidra_with_struct.py` | Enhanced Python script | Same as `ghidra.py` plus structure information |
| `script.json` | Contains addresses and metadata | Used by Ghidra scripts |
| `stringliteral.json` | Contains string literal information | Used by Ghidra scripts |
| `il2cpp.h` | C structure definitions | Can be transformed for Ghidra import |

Sources: [README.md:53-70]()

## Basic Ghidra Integration

The basic Ghidra integration uses the `ghidra.py` script, which processes information from `script.json` to enhance your Ghidra project.

### Using ghidra.py

1. Generate the necessary files using Il2CppDumper
2. Open your IL2CPP binary in Ghidra
3. Go to Script Manager (Window > Script Manager)
4. Import `ghidra.py` into your script directory
5. Run the script
6. When prompted, select the `script.json` file generated by Il2CppDumper

The script performs the following operations:

```mermaid
flowchart TD
    A["ghidra.py"] --> B["Load script.json"]
    B --> C1["Process Methods"]
    B --> C2["Process Strings"]
    B --> C3["Process Metadata"]
    B --> C4["Process Metadata Methods"]
    B --> C5["Process Addresses"]
    
    C1 --> D1["Set function names"]
    C2 --> D2["Create string labels\nAdd EOL comments"]
    C3 --> D3["Set metadata names\nAdd EOL comments"]
    C4 --> D4["Set metadata method names\nAdd EOL comments"]
    C5 --> D5["Create functions at addresses"]
```

Sources: [Il2CppDumper/ghidra.py:1-87]()

## Advanced Ghidra Integration with Structures

For more comprehensive analysis, you can use `ghidra_with_struct.py` which also imports structure information.

### Using ghidra_with_struct.py

1. Generate the necessary files using Il2CppDumper
2. Open your IL2CPP binary in Ghidra
3. Go to Script Manager (Window > Script Manager)
4. Import `ghidra_with_struct.py` into your script directory
5. Import the C header structures:
   - Either use `il2cpp_header_to_ghidra.py` to convert `il2cpp.h` to `il2cpp_ghidra.h`
   - Or manually import `il2cpp.h` into your Ghidra project
6. Run the `ghidra_with_struct.py` script
7. When prompted, select the `script.json` file

### Structure Conversion

The `il2cpp_header_to_ghidra.py` utility converts the generated `il2cpp.h` file to a Ghidra-compatible format by:

1. Adding necessary type definitions for Ghidra
2. Fixing class inheritance syntax to be compatible with Ghidra's parser

Sources: [Il2CppDumper/il2cpp_header_to_ghidra.py:1-38](), [Il2CppDumper/ghidra_with_struct.py:1-156]()

## Script Functionality

Both Ghidra scripts provide the following functionality:

### Function Processing

The scripts identify and correctly name IL2CPP functions in the binary:

```mermaid
flowchart LR
    A["ScriptMethod in script.json"] --> B["Function in Ghidra"]
    B --> C["Named with original C# method name"]
    
    D["Addresses list in script.json"] --> E["Function creation in Ghidra"]
```

### String Annotation

String literals from the IL2CPP binary are properly labeled and commented:

```mermaid
flowchart LR
    A["ScriptString in script.json"] --> B["String in Ghidra"]
    B --> C["Named as StringLiteral_X"]
    B --> D["EOL comment with original string value"]
```

### Metadata and Type Information

IL2CPP metadata structures are identified and labeled:

```mermaid
flowchart LR
    A["ScriptMetadata in script.json"] --> B["Metadata location in Ghidra"]
    B --> C["Named with original type name"]
    B --> D["EOL comment with type name"]
    B --> E["Proper type applied (with struct script)"]
    
    F["ScriptMetadataMethod in script.json"] --> G["Method metadata in Ghidra"]
    G --> H["Named with method metadata name"]
    G --> I["EOL comment with name"]
```

Sources: [Il2CppDumper/ghidra.py:30-86](), [Il2CppDumper/ghidra_with_struct.py:90-154]()

## Data Flow Within Script Execution

The scripts process the data from `script.json` in a specific order, building up layers of information in the Ghidra database:

```mermaid
flowchart TD
    A["Load script.json"] --> B["Create base functions"]
    B --> C["Apply method names and signatures"]
    C --> D["Process string literals"]
    D --> E["Process metadata structures"]
    E --> F["Process metadata methods"]
```

The enhanced functionality in `ghidra_with_struct.py` adds:

1. Type application to addresses based on structure definitions
2. Function signature application to identified methods
3. Error handling for parsing issues

Sources: [Il2CppDumper/ghidra.py:28-86](), [Il2CppDumper/ghidra_with_struct.py:87-155]()

## Troubleshooting

Common issues when using the Ghidra integration scripts include:

1. **Structure parsing errors**: If Ghidra cannot parse certain structures in `il2cpp.h`, use the `il2cpp_header_to_ghidra.py` conversion utility
2. **Failed type application**: The script may report "apply_type failed" for some complex types
3. **Function creation failures**: In some dense code areas, function creation might fail and report warnings

For any of these issues, check the script console output for specific error messages. The scripts include error handling that provides informative messages while continuing execution for other elements.

## Comparison with Other Disassembler Integrations

Il2CppDumper provides similar functionality for different disassemblers, but with some platform-specific differences:

| Feature | Ghidra | IDA Pro | Binary Ninja |
|---------|--------|---------|--------------|
| Basic function naming | ✓ | ✓ | ✓ |
| String annotation | ✓ | ✓ | ✓ |
| Structure application | ✓ (with ghidra_with_struct.py) | ✓ (with ida_with_struct.py) | ✓ |
| Header conversion utility | ✓ (il2cpp_header_to_ghidra.py) | Not needed | Not needed |
| WebAssembly support | ✓ (ghidra_wasm.py) | - | - |

Sources: [README.md:41-61]()

## Best Practices

For optimal results when using Il2CppDumper's Ghidra integration:

1. First run the address creation pass to establish basic function boundaries
2. Import the structure definitions and apply them before deep analysis
3. Use the resulting information to guide your reverse engineering
4. If working with WebAssembly, use the specialized `ghidra_wasm.py` script
5. For large binaries, be patient during script execution as processing can take time

---

# Page: Binary Ninja Integration

# Binary Ninja Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/ghidra.py](Il2CppDumper/ghidra.py)
- [Il2CppDumper/ida.py](Il2CppDumper/ida.py)
- [Il2CppDumper/ida_py3.py](Il2CppDumper/ida_py3.py)
- [Il2CppDumper/ida_with_struct.py](Il2CppDumper/ida_with_struct.py)
- [Il2CppDumper/ida_with_struct_py3.py](Il2CppDumper/ida_with_struct_py3.py)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This document details how to use Il2CppDumper's output with Binary Ninja to enhance analysis of IL2CPP binaries. Il2CppDumper can generate scripts for various disassemblers, with Binary Ninja being one of the supported platforms alongside IDA Pro and Ghidra (see [IDA Pro Integration](#6.1) and [Ghidra Integration](#6.2) for information about those platforms).

## Overview

Il2CppDumper generates a set of output files that can be imported into Binary Ninja to improve the reverse engineering process of IL2CPP applications. This integration provides valuable features such as:

- Automatic renaming of methods and metadata
- String literal identification and commenting
- Function boundary recognition
- Metadata structure annotation

```mermaid
flowchart LR
    subgraph "Il2CppDumper Process"
        A["Il2CppDumper"] --> B["script.json"]
        A --> C["stringliteral.json"]
        A --> D["il2cpp.h"]
    end
    
    subgraph "Binary Ninja Integration"
        E["Il2CppBinaryNinja script"] --> F["Binary Ninja"]
        B --> E
        C --> E
    end
    
    F --> G["Enhanced Binary\nAnalysis"]
```

Sources: [README.md:55-57](), [README.md:65-67]()

## Output Files

The following output files from Il2CppDumper are relevant for Binary Ninja integration:

| File | Description | Usage in Binary Ninja |
|------|-------------|----------------------|
| `script.json` | Contains method names, addresses, and metadata information | Primary source for function naming and analysis |
| `stringliteral.json` | Contains string literal information | Used for identifying and annotating strings |
| `Il2CppBinaryNinja` | Directory containing Binary Ninja integration script | Contains the script to be run in Binary Ninja |

Sources: [README.md:55-57](), [README.md:65-67](), [README.md:69-71]()

## Integration Workflow

The Binary Ninja integration follows a similar pattern to the IDA and Ghidra integrations but using Binary Ninja's API.

```mermaid
sequenceDiagram
    participant User
    participant Il2CppDumper
    participant Binary as "Binary Ninja"
    
    User->>Il2CppDumper: "Run with IL2CPP binary and metadata"
    Il2CppDumper->>Il2CppDumper: "Process files"
    Il2CppDumper-->>User: "Generate outputs"
    User->>Binary: "Load IL2CPP binary"
    User->>Binary: "Run Il2CppBinaryNinja script"
    Binary->>Binary: "Process script.json"
    Binary->>Binary: "Apply names, comments, etc."
    Binary-->>User: "Enhanced binary analysis view"
```

Sources: [README.md:19-23](), [README.md:55-57]()

## Script Processing

The Binary Ninja script processes the following sections from the script.json file:

1. **ScriptMethod**: Function names and addresses
2. **ScriptString**: String literals
3. **ScriptMetadata**: IL2CPP metadata structures
4. **ScriptMetadataMethod**: Metadata methods
5. **Addresses**: Function boundaries

Each of these sections is processed to enhance the binary analysis in Binary Ninja.

```mermaid
flowchart TD
    A["script.json"] --> B["Parse JSON"]
    B --> C["Process Sections"]
    
    C --> D["ScriptMethod"]
    C --> E["ScriptString"]
    C --> F["ScriptMetadata"]
    C --> G["ScriptMetadataMethod"]
    C --> H["Addresses"]
    
    D --> I["Set Function Names"]
    E --> J["Add String Comments"]
    F --> K["Set Metadata Names"]
    G --> L["Process Metadata Methods"]
    H --> M["Define Function Boundaries"]
    
    I --> N["Enhanced Binary\nNinja View"]
    J --> N
    K --> N
    L --> N
    M --> N
```

Sources: [ghidra.py:3-10](), [ida.py:3-10]()

## Usage Instructions

To use the Binary Ninja integration:

1. Run Il2CppDumper on your IL2CPP binary and global-metadata.dat file
2. Load the IL2CPP binary in Binary Ninja
3. Navigate to the Il2CppBinaryNinja directory in the output folder
4. Run the Binary Ninja script from within Binary Ninja

The script will process the script.json file and apply the following enhancements:

- Rename functions according to their corresponding IL2CPP method names
- Add comments for string literals
- Name and annotate metadata structures
- Define function boundaries based on the addresses provided

## Data Processing Details

The Binary Ninja script processes the data in a similar manner to the IDA and Ghidra scripts:

| Data Type | Processing Action |
|-----------|------------------|
| ScriptMethod | Sets the function name at the given address to the IL2CPP method name |
| ScriptString | Creates a label for the string address and adds a comment with the actual string value |
| ScriptMetadata | Sets the name of the metadata structure and adds a comment |
| ScriptMetadataMethod | Sets the name for metadata methods and adds appropriate comments |
| Addresses | Creates functions at the specified addresses |

Sources: [ghidra.py:31-85](), [ida.py:34-75]()

## Comparison with Other Disassembler Integrations

```mermaid
flowchart LR
    subgraph "Generated Files"
        A["script.json"]
        B["stringliteral.json"]
        C["il2cpp.h"]
    end
    
    subgraph "Disassembler Scripts"
        D["ida.py"]
        E["ghidra.py"]
        F["binaryninja.py"]
    end
    
    subgraph "Disassemblers"
        G["IDA Pro"]
        H["Ghidra"]
        I["Binary Ninja"]
    end
    
    A --> D
    A --> E
    A --> F
    B --> D
    B --> E
    B --> F
    
    D --> G
    E --> H
    F --> I
```

Sources: [README.md:41-68]()

Each disassembler integration serves the same purpose but uses the respective API of each disassembler. While the IDA Pro and Ghidra integrations also support additional structure information through the il2cpp.h file, the Binary Ninja integration primarily focuses on function naming, string annotation, and metadata identification.

## Benefits of Binary Ninja Integration

Using the Binary Ninja integration provides several advantages when analyzing IL2CPP binaries:

1. **Improved Navigation**: Renamed functions according to their IL2CPP names make it easier to navigate the codebase
2. **Better Understanding**: String literals and commented metadata help understand the purpose of code sections
3. **Time Saving**: Automatic function detection and naming saves significant reverse engineering time
4. **Structural Insight**: Metadata structures are properly identified and named

These benefits make the reverse engineering process more efficient and effective, allowing for quicker analysis of IL2CPP applications.

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Config.cs](Il2CppDumper/Config.cs)
- [Il2CppDumper/config.json](Il2CppDumper/config.json)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page covers advanced techniques and configurations for Il2CppDumper that go beyond basic usage. We'll explore complex scenarios, specialized configuration options, and methods for handling protected binaries. For basic usage instructions, see [Basic Usage](#1.2), and for information about integrating with disassemblers, see [Integration with Disassemblers](#6).

## Advanced Configuration Options

Il2CppDumper provides several configuration options that allow you to customize its behavior for specific scenarios. These options are stored in the `config.json` file.

```json
{
  "DumpMethod": true,
  "DumpField": true,
  "DumpProperty": true,
  "DumpAttribute": true,
  "DumpFieldOffset": true,
  "DumpMethodOffset": true,
  "DumpTypeDefIndex": true,
  "GenerateDummyDll": true,
  "GenerateStruct": true,
  "DummyDllAddToken": true,
  "RequireAnyKey": true,
  "ForceIl2CppVersion": false,
  "ForceVersion": 16,
  "ForceDump": false,
  "NoRedirectedPointer": false
}
```

### Output Control Options

These options control what information is included in the generated `dump.cs` file:

| Option | Description | Default |
|--------|-------------|---------|
| `DumpMethod` | Include method declarations | `true` |
| `DumpField` | Include field declarations | `true` |
| `DumpProperty` | Include property declarations | `false` |
| `DumpAttribute` | Include attribute information | `false` |
| `DumpFieldOffset` | Include field offsets | `true` |
| `DumpMethodOffset` | Include method offsets | `true` |
| `DumpTypeDefIndex` | Include TypeDef indices | `true` |

### Generation Options

These options control which output files are generated:

| Option | Description | Default |
|--------|-------------|---------|
| `GenerateDummyDll` | Generate dummy DLLs | `true` |
| `GenerateStruct` | Generate structure header files | `true` |
| `DummyDllAddToken` | Add token information to dummy DLLs | `true` |

### Advanced Handling Options

These options provide more control for special cases:

| Option | Description | Default |
|--------|-------------|---------|
| `ForceIl2CppVersion` | Override automatic Il2Cpp version detection | `false` |
| `ForceVersion` | Specific Il2Cpp version to use when forcing | `16` |
| `ForceDump` | Force files to be treated as memory-dumped files | `false` |
| `NoRedirectedPointer` | Treat pointers as non-redirected in dumped files | `false` |

Sources: [Il2CppDumper/Config.cs:1-21](), [Il2CppDumper/config.json:1-17]()

## Forcing Il2Cpp Version

In some cases, Il2CppDumper may not correctly detect the Il2Cpp version used by the target application. This is particularly common with older versions of Il2Cpp. You can force Il2CppDumper to use a specific version parser by setting the following configuration options:

```json
{
  "ForceIl2CppVersion": true,
  "ForceVersion": 16
}
```

This tells Il2CppDumper to use the v16 parser for processing the Il2Cpp binary, regardless of what version is detected. Note that this only affects the binary parser, not the metadata parser.

### Common Version Override Scenarios

- Android applications using Il2Cpp v20 may need to be processed with v16 parser
- Applications with custom or modified Il2Cpp runtimes
- Games with obfuscated Il2Cpp versions

```mermaid
flowchart TD
    A["Il2CppExecutor"] --> B{"ForceIl2CppVersion?"}
    B -->|"Yes"| C["Use ForceVersion value"]
    B -->|"No"| D["Auto-detect from binary"]
    C --> E["Select Il2Cpp Binary Parser"]
    D --> E
    E --> F["Parse Binary"]
    E --> G["Parse Metadata \n(uses header version)"]
```

Sources: [Il2CppDumper/Config.cs:16-17](), [README.md:91-92]()

## Working with Protected Binaries

Many games implement protection mechanisms to prevent reverse engineering. Il2CppDumper provides several approaches to work with protected binaries.

### Memory Dumping Approach

The most effective approach for bypassing protection is to dump the `libil2cpp.so` file from the game's memory during runtime:

```mermaid
flowchart TD
    A["Protected Game"] --> B["Memory Dump using GameGuardian"]
    B --> C["Dumped libil2cpp.so"]
    C --> D["Il2CppDumper"]
    D --> E{"ForceDump = true"}
    E -->|"Yes"| F["Process as Dumped File"]
    E -->|"No"| G["Auto-detection"]
    F --> H["Analysis Results"]
    G --> H
```

When working with memory-dumped files, you should consider these configuration options:

| Option | Setting | Purpose |
|--------|---------|---------|
| `ForceDump` | `true` | Forces Il2CppDumper to treat the file as a memory dump |
| `NoRedirectedPointer` | `true` | Required for dumps from certain devices where pointers are not redirected |

Sources: [README.md:112-118](), [Il2CppDumper/Config.cs:18-19]()

### Dealing with Pointer Redirection

When working with memory-dumped files, pointer redirection can be an issue. Pointer redirection occurs when the addresses in the dumped file do not match their actual locations in memory. The `NoRedirectedPointer` option can help in these scenarios.

```mermaid
flowchart TD
    A["Memory Dumped File"] -->|"NoRedirectedPointer = false"| B["Apply Address Redirection"]
    A -->|"NoRedirectedPointer = true"| C["Use Raw Addresses"]
    B --> D["Process Binary"]
    C --> D
```

Sources: [README.md:98-99](), [Il2CppDumper/Config.cs:19]()

## Manual Mode vs. Auto Mode

Il2CppDumper offers both automatic and manual modes for processing files:

```mermaid
flowchart TD
    A["Il2CppDumper"] --> B{"Auto Mode \n(Successful?)"}
    B -->|"Yes"| C["Automatic Processing"]
    B -->|"No"| D["Manual Mode"]
    D --> E["User inputs ImageBase"]
    D --> F["User specifies CodeRegistration/MetadataRegistration addresses"]
    E --> G["Process Binary"]
    F --> G
```

### When to Use Manual Mode

Manual mode is required when:
1. Il2CppDumper cannot automatically locate key structures in the binary
2. The binary uses custom or non-standard formats
3. The binary has been heavily modified or protected

In manual mode, you'll need to provide:
- The image base address
- The addresses of `g_CodeRegistration` and `g_MetadataRegistration` functions

These addresses can typically be found by:
1. Loading the binary in a disassembler (IDA Pro, Ghidra)
2. Searching for references to strings from Unity's IL2CPP runtime
3. Analyzing function call patterns typical of IL2CPP initialization

Sources: [README.md:108-110]()

## Advanced Output Utilization

### Working with Generated Scripts

Il2CppDumper generates several script files that can be used with disassemblers. These scripts contain information about:
- Method names and addresses
- String literals
- Type definitions and their relationships

```mermaid
graph TD
    A["Il2CppDumper"] --> B["script.json"]
    A --> C["stringliteral.json"]
    A --> D["il2cpp.h"]
    
    B --> E["ida.py"]
    B --> F["ghidra.py"]
    B --> G["Il2CppBinaryNinja"]
    
    C --> E
    C --> F
    C --> G
    
    D --> H["ida_with_struct.py"]
    D --> I["ghidra_with_struct.py"]
```

### Utilizing Dummy DLLs

The generated dummy DLLs can be used for:
1. Extracting `MonoBehaviour` and `MonoScript` data
2. Understanding class hierarchies and relationships
3. Integration with Unity asset extraction tools like UtinyRipper or UABE

```mermaid
graph TD
    A["DummyDll"] --> B["dnSpy/ILSpy"]
    A --> C["UtinyRipper"]
    A --> D["UABE"]
    
    B -->|"Class Analysis"| E["Behavior Understanding"]
    C -->|"Asset Extraction"| F["Game Resources"]
    D -->|"Bundle Unpacking"| F
```

Sources: [README.md:32-69]()

## Special Case Handling

### WebAssembly (WASM) Format Support

For WebAssembly format games, Il2CppDumper provides the `ghidra_wasm.py` script that works with the ghidra-wasm-plugin:

```mermaid
flowchart TD
    A["WASM Game Files"] --> B["Il2CppDumper"]
    B --> C["ghidra_wasm.py"]
    C --> D["Ghidra with \nWASM Plugin"]
    D --> E["Analyzed WASM Code"]
```

Sources: [README.md:61-63]()

### Nintendo Switch (NSO) Format

For Nintendo Switch games, Il2CppDumper supports the NSO format:

```mermaid
flowchart TD
    A["NSO Format File"] --> B["Il2CppDumper"]
    B --> C["Extract Metadata"]
    C --> D["Generate Outputs"]
```

Sources: [README.md:12]()

## Workflow Examples

Here are some common advanced workflow scenarios:

### Android Protected Games Workflow

```mermaid
flowchart TD
    A["Protected Android Game"] --> B["Root Device"]
    B --> C["Memory Dump using GameGuardian/Zygisk-Il2CppDumper"]
    C --> D["libil2cpp.so (dumped)"]
    C --> E["global-metadata.dat"]
    D --> F["Il2CppDumper"]
    E --> F
    F -->|"ForceDump = true\nNoRedirectedPointer = true"| G["Analysis Results"]
```

### Unity WebGL Games Workflow

```mermaid
flowchart TD
    A["WebGL Game"] --> B["Extract WASM Files"]
    B --> C["Identify il2cpp.wasm"]
    B --> D["Extract global-metadata.dat"]
    C --> E["Il2CppDumper"]
    D --> E
    E --> F["ghidra_wasm.py"]
    F --> G["Ghidra with WASM Plugin"]
```

### Older Unity Games Workflow

```mermaid
flowchart TD
    A["Older Unity Game"] --> B["Extract GameAssembly.dll/libil2cpp.so"]
    B --> C["Extract global-metadata.dat"]
    B --> D["Il2CppDumper"]
    C --> D
    D -->|"ForceIl2CppVersion = true\nForceVersion = appropriate version"| E["Analysis Results"]
```

Sources: [README.md:91-118]()

## Conclusion

This page covered advanced usage scenarios and configuration options for Il2CppDumper. For troubleshooting common issues, refer to [Troubleshooting](#7.1), and for specific techniques for handling protected binaries, see [Working with Protected Binaries](#7.2).

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Il2CppDumper.csproj](Il2CppDumper/Il2CppDumper.csproj)
- [Il2CppDumper/Program.cs](Il2CppDumper/Program.cs)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page provides solutions for common issues encountered when using Il2CppDumper. It covers error messages, file selection problems, handling protected binaries, and configuration settings to improve success rates when extracting data from IL2CPP-based applications.

For more advanced usage scenarios with protected binaries, see [Working with Protected Binaries](#7.2).

## Common Error Messages

Il2CppDumper outputs specific error messages when it encounters problems. Below is a guide to understanding and resolving these errors.

```mermaid
flowchart TD
    START["Troubleshooting Process"] --> ERROR1["Metadata file not valid"]
    START --> ERROR2["Can't use auto mode"]
    START --> ERROR3["File may be protected"]
    START --> ERROR4["An error occurred while processing"]
    START --> ERROR5["Initialization failure"]
    
    ERROR1 --> SOLUTION1["Check file integrity\nAttempt to deobfuscate\nUse memory dumping"]
    ERROR2 --> SOLUTION2["Use manual mode\nProvide correct addresses\nCheck file type"]
    ERROR3 --> SOLUTION3["Dump from memory\nUse Zygisk-Il2CppDumper"]
    ERROR4 --> SOLUTION4["Check logs\nVerify file format"]
    ERROR5 --> SOLUTION5["Check configuration\nVerify binary compatibility"]
```

Sources: [README.md:102-118](), [Program.cs:91-105](), [README.zh-CN.md:96-112]()

### "Metadata file supplied is not valid metadata file"

This error occurs when the program cannot properly read the global-metadata.dat file.

**Possible causes:**
- The file has been obfuscated or encrypted for protection
- You've selected the wrong file
- The file is corrupted

**Solutions:**
1. Ensure you've selected the correct global-metadata.dat file
2. For Android applications, consider using [Zygisk-Il2CppDumper](https://github.com/Perfare/Zygisk-Il2CppDumper) to bypass protection
3. Memory dumping may be required to obtain an unprotected version

Sources: [README.md:102-106](), [Program.cs:91-92]()

### "Can't use auto mode to process file, try manual mode"

This error indicates that Il2CppDumper couldn't automatically locate the `CodeRegistration` and `MetadataRegistration` pointers needed for analysis.

**Possible causes:**
- The binary format is non-standard or modified
- You're using the wrong executable file (particularly on PC platforms)
- Binary sections or symbols have been stripped or obfuscated

**Solutions:**
1. For PC applications, ensure you're using `GameAssembly.dll` or similar `*Assembly.dll` file
2. When prompted, input the manual addresses for `CodeRegistration` and `MetadataRegistration` if you know them
3. Consider using a disassembler to locate these addresses first

```mermaid
flowchart TD
    ERROR["ERROR: Can't use auto mode"] --> CHECK["Check file selection"]
    CHECK --> CORRECT{"Correct file?"}
    CORRECT -->|No| SELECT["Select correct executable:\n- GameAssembly.dll (Windows)\n- libil2cpp.so (Android)\n- GameAssembly.dylib (iOS)"]
    CORRECT -->|Yes| MANUAL["Use manual mode"]
    MANUAL --> INPUT["Input CodeRegistration address"]
    INPUT --> INPUT2["Input MetadataRegistration address"]
    INPUT2 --> RETRY["Retry processing"]
```

Sources: [README.md:108-112](), [Program.cs:231-236](), [README.zh-CN.md:102-106]()

### "This file may be protected"

This error occurs when Il2CppDumper detects protection mechanisms in the executable file.

**Possible causes:**
- The binary has been obfuscated or encrypted
- Anti-tampering protection is applied to the executable

**Solutions:**
1. For Android applications, use GameGuardian to dump `libil2cpp.so` from memory
2. For rooted Android devices, Zygisk-Il2CppDumper can bypass most protections
3. Use the `ForceDump` option in config.json to attempt processing regardless of protection

Sources: [README.md:114-118](), [README.zh-CN.md:108-112]()

## File Selection Issues

Selecting the correct files is critical for Il2CppDumper to work properly. Different platforms have different file names and locations.

**Required files:**
1. The IL2CPP executable file (contains the compiled code)
2. The global-metadata.dat file (contains type and method information)

**Executable file names by platform:**
- Windows: `GameAssembly.dll` or `*Assembly.dll`
- Android: `libil2cpp.so`
- iOS: `GameAssembly.dylib` or the main app binary
- Nintendo Switch: `.nso` files
- WebGL: `.wasm` files

**Common mistakes:**
- Selecting asset files instead of the executable
- Using encrypted or obfuscated copies of the files
- Using the wrong file pair that don't match in version

Sources: [Program.cs:39-48](), [README.md:19-29]()

## Using Manual Mode

When automatic detection fails, you can use manual mode to provide the necessary addresses for successful processing.

### Steps for Manual Mode

1. When prompted with the "Can't use auto mode" error, the program will switch to manual input
2. You'll need to input two hexadecimal addresses:
   - `CodeRegistration` address
   - `MetadataRegistration` address
3. Finding these addresses typically requires using a disassembler like IDA Pro or Ghidra

**Example manual mode interaction:**
```
ERROR: Can't use auto mode to process file, try manual mode.
Input CodeRegistration: 0x1234567
Input MetadataRegistration: 0x7654321
```

Sources: [Program.cs:231-236]()

### Finding Required Addresses

To find the required addresses for manual mode:

1. Look for references to the strings "CodeRegistration" or "MetadataRegistration" in the binary
2. Search for characteristic structures and patterns related to these registrations
3. Common locations are in the il2cpp initialization functions

```mermaid
graph TD
    subgraph "Il2CppDumper Internal Process"
        A1["Program.Init()"]
        A2["Il2Cpp.Search()"]
        A3["Il2Cpp.PlusSearch()"]
        A4["Il2Cpp.SymbolSearch()"]
        A5["Manual Input Mode"]
        
        A1 --> A2
        A2 -->|"Failure"| A3
        A3 -->|"Failure"| A4
        A4 -->|"Failure"| A5
    end
    
    subgraph "User Actions"
        B1["Disassemble Binary"]
        B2["Find Registration Patterns"]
        B3["Locate Address Values"]
        B4["Input to Il2CppDumper"]
        
        B1 --> B2
        B2 --> B3
        B3 --> B4
    end
    
    A5 -.-> B1
    B4 -.-> A1
```

Sources: [Program.cs:210-236]()

## Configuration Adjustments

The `config.json` file provides several options that can help resolve troubleshooting issues.

### Key Configuration Options for Troubleshooting

| Configuration Option | Default | Purpose | Troubleshooting Use |
|----------------------|---------|---------|---------------------|
| `ForceIl2CppVersion` | false | Forces specific il2cpp version | Use when auto-detection fails |
| `ForceVersion` | 24.3 | Specific version to use | Match to the Unity version |
| `ForceDump` | false | Treats input as memory dump | Use for protected binaries |
| `NoRedirectedPointer` | false | Handles non-redirected pointers | Required for some dumped files |
| `RequireAnyKey` | true | Pause at program exit | Useful to read error messages |

### Configuration Examples

For dealing with Android protected binaries:
```json
{
  "ForceIl2CppVersion": true,
  "ForceVersion": 24.5,
  "ForceDump": true,
  "NoRedirectedPointer": true
}
```

For older Unity versions:
```json
{
  "ForceIl2CppVersion": true,
  "ForceVersion": 16
}
```

Sources: [README.md:73-98](), [README.zh-CN.md:71-92](), [Program.cs:16](), [Program.cs:181-182]()

## Handling Memory Dumped Files

For protected applications, working with memory-dumped files can bypass protection measures.

### Processing Dumped ELF Files

When processing a memory-dumped ELF file, Il2CppDumper may detect it's a dump and prompt for the memory address:

```
Detected this may be a dump file.
Input il2cpp dump address or input 0 to force continue:
```

You need to enter the base address where libil2cpp.so was loaded in memory. This is typically visible in process maps or can be obtained during the dumping process.

**Options:**
1. Enter the correct base address in hexadecimal format
2. Enter 0 to try to continue without address correction

For some memory dumps, setting `NoRedirectedPointer` to `true` in the configuration is necessary.

Sources: [Program.cs:184-204](), [README.md:95-98]()

## Platform-Specific Issues

### Android Issues

**Common problems:**
- Protected/obfuscated global-metadata.dat
- Packed or protected libil2cpp.so
- Emulator compatibility issues

**Solutions:**
- Use Zygisk-Il2CppDumper for rooted devices
- Memory dump with GameGuardian or similar tools
- Use Frida or similar hooking tools to dump at runtime

### iOS Issues

**Common problems:**
- Encryption and DRM protections
- Difficulty identifying the correct binary

**Solutions:**
- Jailbroken device may be required
- Memory dumping tools specific to iOS
- Ensure binary is decrypted before processing

### PC/Windows Issues

**Common problems:**
- Custom PE loaders or protection
- Incorrect file selection

**Solutions:**
- Try the custom PE loader option
- Look for GameAssembly.dll or similar named DLLs
- Use memory dumping techniques when necessary

Sources: [Program.cs:213-219](), [README.md:110-118]()

## Compilation and Runtime Issues

If you encounter issues with Il2CppDumper itself rather than with processing files:

### Building from Source

Il2CppDumper requires:
- .NET 6.0 or 8.0 SDK
- Mono.Cecil package dependency

If you encounter build errors:
- Ensure all NuGet packages are restored
- Check that the required SDK version is installed
- Verify that all project files are present

### Runtime Errors

For runtime errors in Il2CppDumper:
- Ensure you have the correct .NET runtime installed
- Check that all dependent files like config.json are present
- Verify the tool has sufficient permissions to read/write files

Sources: [Il2CppDumper.csproj:1-62]()

## Troubleshooting Workflow

The following diagram shows a recommended workflow for troubleshooting Il2CppDumper issues:

```mermaid
flowchart TD
    START["Start Troubleshooting"] --> CHECK_FILES["Check Files:\n- Correct executable?\n- Valid metadata?"]
    
    CHECK_FILES --> FILES_OK{"Files Valid?"}
    FILES_OK -->|No| GET_FILES["Obtain correct files"]
    GET_FILES --> CHECK_FILES
    
    FILES_OK -->|Yes| RUN["Run Il2CppDumper"]
    RUN --> ERROR{"Error?"}
    
    ERROR -->|"Invalid Metadata"| PROTECTED_META["Metadata Protected:\n- Try memory dumping\n- Zygisk-Il2CppDumper"]
    ERROR -->|"Auto Mode Failed"| MANUAL["Use Manual Mode:\n- Find addresses\n- Input when prompted"]
    ERROR -->|"File Protected"| DUMP["Memory Dump:\n- GameGuardian\n- ForceDump=true"]
    ERROR -->|"Other Error"| CONFIG["Try Configuration:\n- ForceIl2CppVersion\n- NoRedirectedPointer"]
    
    PROTECTED_META --> RE_RUN["Re-run with new files"]
    MANUAL --> RE_RUN
    DUMP --> RE_RUN
    CONFIG --> RE_RUN
    
    RE_RUN --> SUCCESS{"Success?"}
    SUCCESS -->|No| ADVANCED["Advanced Troubleshooting:\n- Analyze binary\n- Check version compatibility\n- Report issue"]
    SUCCESS -->|Yes| END["Process Complete"]
```

Sources: [Program.cs:95-105](), [README.md:100-118]()

## Advanced Issue Resolution

For persistent issues that the above sections don't resolve:

1. **Version compatibility**: Ensure the tool is compatible with your Unity/IL2CPP version
2. **Binary analysis**: Use tools like IDA Pro to better understand the binary structure
3. **Community resources**: Check GitHub issues for similar problems
4. **File a detailed issue**: Include Unity version, platform, and specific error messages

When filing issues:
- Include detailed error messages
- Specify the Unity and IL2CPP versions if known
- Describe the exact steps you've already tried
- Do not ask for help with deobfuscation (outside the scope of the tool)

Sources: [README.md:100-112](), [README.zh-CN.md:94-112]()

---

# Page: Working with Protected Binaries

# Working with Protected Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/ExecutableFormats/WebAssemblyMemory.cs](Il2CppDumper/ExecutableFormats/WebAssemblyMemory.cs)
- [Il2CppDumper/Utils/SectionHelper.cs](Il2CppDumper/Utils/SectionHelper.cs)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This document provides technical guidance on handling protected or encrypted IL2CPP binaries when using Il2CppDumper. Unity games often employ various protection mechanisms to prevent reverse engineering, but Il2CppDumper offers several techniques to work around these protections.

For information about general troubleshooting, see [Troubleshooting](#7.1).

## Understanding Binary Protection

Protected binaries are executable files that have been modified or obfuscated to prevent analysis. In the context of IL2CPP, this typically involves:

1. Encrypted or obfuscated metadata files (`global-metadata.dat`)
2. Protected executable files (`libil2cpp.so`, `GameAssembly.dll`, etc.)
3. Anti-debugging measures
4. Custom file format modifications

```mermaid
flowchart TD
    A["Original Binary"] --> B["Protection Layer"]
    B --> C["Protected Binary"]
    C --> D["Il2CppDumper"]
    D -- "Direct Analysis\n(Often Fails)" --> E["ERROR: This file may be protected"]
    C --> F["Memory Dumping"]
    F --> G["Dumped Binary"]
    G --> D
    D -- "Analysis of Dumped File\n(Usually Succeeds)" --> H["Successful Extraction"]
```

Sources: [README.md:114-116]()

## Detection of Protected Binaries

Il2CppDumper can detect when a binary is protected. When this happens, you'll receive the error message:

```
ERROR: This file may be protected.
```

This detection occurs during the initialization phase when Il2CppDumper attempts to parse the executable file and extract basic information.

Sources: [README.md:114-116]()

## Memory Dumping Technique

The most effective technique for bypassing protection is memory dumping - extracting the binary from the running process's memory where it has already been decrypted and loaded.

```mermaid
sequenceDiagram
    participant "Protected Game" as Game
    participant "Memory" as Mem
    participant "Dumping Tool" as Dump
    participant "Il2CppDumper" as Tool
    
    Game->>Mem: "Load and decrypt into memory"
    Mem->>Game: "Execute decrypted code"
    Dump->>Mem: "Extract decrypted libil2cpp.so"
    Dump->>Tool: "Feed dumped binary"
    Tool->>Tool: "Process dumped binary"
    Note over Tool: "Set ForceDump=true in config.json if needed"
```

### Android Memory Dumping

For Android devices, there are two primary methods to dump protected libraries:

#### Using GameGuardian

GameGuardian is a memory editing tool that can be used to dump the decrypted `libil2cpp.so` from a running game's memory.

1. Install GameGuardian on your Android device
2. Run the target game
3. Open GameGuardian and select the game process
4. Use the memory tools to locate and dump the `libil2cpp.so` library
5. Transfer the dumped file to your computer
6. Process it with Il2CppDumper

#### Using Zygisk-Il2CppDumper

For rooted Android devices, Zygisk-Il2CppDumper (a separate project by the same author) provides a more automated approach:

1. Install Zygisk-Il2CppDumper module via Magisk or KernelSU
2. Configure the module to target your game
3. Run the game
4. The module automatically dumps the decrypted code and metadata

Sources: [README.md:106-112](), [README.md:116-118]()

## Configuration Options for Dumped Files

When working with dumped files, you may need to adjust the configuration options in `config.json`:

| Option | Description | Default | Use with Dumped Files |
|--------|-------------|---------|------------------------|
| `ForceDump` | Force files to be treated as dumped | `false` | Set to `true` |
| `NoRedirectedPointer` | Treat pointers as unredirected | `false` | Set to `true` for files dumped from some devices |

### Understanding the ForceDump Option

The `ForceDump` option bypasses the initial protection checks and forces Il2CppDumper to treat the input files as memory dumps rather than original binaries. This is useful when:

1. The dumped file retains some protection signatures
2. Il2CppDumper incorrectly identifies a dumped file as protected
3. You're working with partial dumps

### Understanding the NoRedirectedPointer Option

The `NoRedirectedPointer` option affects how pointers are interpreted in dumped files. When a binary is dumped from memory, pointers may be:

1. Absolute (pointing to actual memory addresses)
2. Redirected (adjusted to work in the original binary context)

Set this option to `true` if you're experiencing pointer-related errors with your dumped files, particularly if they were obtained from specific Android devices.

Sources: [README.md:94-98]()

## Technical Details of Handling Protected Binaries

Il2CppDumper includes several mechanisms to handle protected binaries, particularly when working with memory dumps.

```mermaid
flowchart TD
    A["Il2CppExecutor"] --> B["SectionHelper"]
    B --> C{"CheckDump()"}
    C -- "true" --> D["Process as Dump"]
    C -- "false" --> E["Process as Original Binary"]
    F["config.json\n(ForceDump=true)"] --> D
    
    D --> G["FindCodeRegistration()"]
    D --> H["FindMetadataRegistration()"]
    G --> I["AutoPlusInit()"]
    H --> I
    I --> J["Extract Metadata & Structures"]
```

### Section Helper System

The `SectionHelper` class plays a crucial role in handling dumped files. It:

1. Identifies executable, data, and BSS (uninitialized data) sections in the binary
2. Searches for code and metadata registration information
3. Maps virtual addresses to file offsets for analysis

For dumped files, `SectionHelper` employs special search algorithms that can locate code and metadata registration information even when the file structure has been altered by the dumping process.

Sources: [Il2CppDumper/Utils/SectionHelper.cs:6-427]()

### Memory Mapping for Dumped Files

When processing a dumped file, Il2CppDumper needs to understand the memory layout of the original process. The `MapVATR` (Virtual Address to Raw) and `MapRTVA` (Raw to Virtual Address) methods are used to convert between file offsets and virtual addresses.

For memory dumps, these mappings may be direct (1:1) since the dump often preserves the original memory layout:

```mermaid
flowchart TB
    subgraph "Dumped Binary"
        A["File Offset: 0x1000"] <-->|"1:1 Mapping"| B["Virtual Address: 0x1000"]
    end
    
    subgraph "Original Binary"
        C["File Offset: 0x1000"] -->|"Complex Mapping"| D["Virtual Address: 0x40001000"]
    end
```

Sources: [Il2CppDumper/ExecutableFormats/WebAssemblyMemory.cs:15-23]()

## PE Protection Bypass

Il2CppDumper includes specific capabilities to bypass simple PE file protections. This feature primarily targets Windows binaries (`GameAssembly.dll`).

The bypass works by:

1. Identifying potential PE protection signatures
2. Ignoring or reconstructing damaged PE headers
3. Directly locating and extracting IL2CPP metadata structures

The PE protection bypass is automatically attempted when Il2CppDumper detects potential protection in PE files.

Sources: [README.md:17]()

## Troubleshooting Protected Binaries

### Common Error: "Metadata file supplied is not valid metadata file"

This error indicates that the `global-metadata.dat` file is encrypted or obfuscated. Solutions:

1. Use Zygisk-Il2CppDumper to dump both the binary and metadata at runtime
2. For advanced users, manually identify and reverse the encryption algorithm
3. Search for the metadata in memory rather than using the file directly

### Binary Analysis Failure After Dumping

If Il2CppDumper fails to analyze a dumped binary:

1. Ensure you set `ForceDump=true` in `config.json`
2. Try setting `NoRedirectedPointer=true` if the dump came from specific devices
3. Verify that the dump contains the complete `libil2cpp.so` or `GameAssembly.dll`
4. Check that both the binary and metadata were dumped from the same process instance

Sources: [README.md:102-104]()

## Advanced Techniques

For highly protected binaries that resist standard dumping techniques:

1. **Dynamic Analysis**: Use tools like Frida to hook into the IL2CPP runtime and extract information at runtime
2. **Partial Reconstruction**: Extract only the needed parts of the binary rather than the entire file
3. **Custom Patching**: Develop custom patches for specific protection mechanisms
4. **Multiple Dumps Comparison**: Compare different memory dumps of the same binary to identify consistent structures

When all else fails, Zygisk-Il2CppDumper often provides the most reliable solution for Android applications, as it integrates directly with the process loading mechanism and can capture the binary before any secondary protections are applied.

Sources: [README.md:116-118]()