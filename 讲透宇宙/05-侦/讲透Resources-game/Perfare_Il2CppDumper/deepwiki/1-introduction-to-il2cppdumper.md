<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/Il2CppDumper · page 1 Introduction to Il2CppDumper · fetched 2026-11-16 -->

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

