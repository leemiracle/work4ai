<!-- source: DeepWiki mcp.deepwiki.com · repo djkaty/Il2CppInspector · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppTests/TestRunner.cs](Il2CppTests/TestRunner.cs)
- [Il2CppTests/TestRunnerConfig.cs](Il2CppTests/TestRunnerConfig.cs)
- [README.md](README.md)

</details>



Il2CppInspector is a static analysis and reverse engineering tool for applications built with Unity's IL2CPP (Intermediate Language to C++) technology. This page provides a high-level overview of the system's purpose, architecture, and capabilities. For installation and usage information, see [Getting Started](#1.1).

## Purpose and Scope

Il2CppInspector analyzes IL2CPP applications to extract their structure, type information, and metadata, enabling researchers and developers to understand and work with applications without access to the original source code. Unlike decompilers, Il2CppInspector does not attempt to recover the entire source code but rather provides structural information and addresses that facilitate navigating the application in disassemblers.

The tool supports multiple input formats (Windows, Android, iOS, PlayStation), processor architectures (x86, x64, ARM), and generates various outputs including C# code stubs, C++ scaffolding, Python scripts for disassemblers, and .NET assembly DLLs.

Sources: [README.md:15-19](), [README.md:55-59](), [README.md:119-121]()

## Core Architecture

Il2CppInspector follows a pipeline architecture that processes IL2CPP binaries through several stages to produce various output formats. The system consists of file format readers, core analysis components, output generators, and a plugin system.

### System Components Overview

```mermaid
flowchart TD
    subgraph "Input Files"
        IL2CPP["IL2CPP Binary"]
        META["Metadata File"]
        PKG["Package Files\n(APK/AAB/XAPK/IPA)"]
    end

    subgraph "Core Pipeline"
        FFReader["File Format Readers\n(PE/ELF/Mach-O/FSELF)"]
        Inspector["Il2CppInspector"]
        TypeMod["TypeModel"]
        AppMod["AppModel"]
    end

    subgraph "Output Generators"
        CS["C# Code Stubs"]
        DLL[".NET Assembly Shims"]
        CPP["C++ Scaffolding"]
        PYTHON["Python Scripts\n(IDA/Ghidra)"]
        JSON["JSON Metadata"]
    end

    subgraph "Plugin System"
        PluginMgr["PluginManager"]
        IPlugin["IPlugin Interface"]
    end

    PKG --> IL2CPP & META
    IL2CPP --> FFReader
    FFReader --> Inspector
    META --> Inspector
    Inspector --> TypeMod
    TypeMod --> AppMod
    TypeMod --> CS & DLL
    AppMod --> CPP & PYTHON & JSON
    
    PluginMgr --> IPlugin
    IPlugin -.-> Inspector & FFReader & TypeMod & AppMod
```

Sources: [README.md:55-59](), [README.md:95-104](), [Il2CppTests/TestRunner.cs:103-135]()

## Analysis Process

Il2CppInspector processes IL2CPP applications in several stages:

1. **Binary and Metadata Loading**: Parses IL2CPP binary files and associated metadata
2. **Type Model Construction**: Builds a .NET reflection-like model of all types
3. **Application Model Building**: Creates a comprehensive model mapping IL2CPP to .NET entities
4. **Output Generation**: Generates various output formats based on the constructed models

The following diagram illustrates the data flow through the system:

```mermaid
sequenceDiagram
    participant Input as Input Files
    participant Inspector as Il2CppInspector
    participant TypeModel as TypeModel
    participant AppModel as AppModel
    participant Output as Output Generators

    Input->>Inspector: IL2CPP Binary & Metadata
    Inspector->>TypeModel: Build Type System
    TypeModel->>AppModel: Create Application Model
    AppModel->>Output: Generate C++/Python/JSON
    TypeModel->>Output: Generate C#/DLL
```

Sources: [Il2CppTests/TestRunner.cs:103-135](), [README.md:617-635]()

## Key Features

### Input Formats and Architectures

Il2CppInspector supports a wide range of input formats and architectures:

| File Formats | Package Formats | Architectures |
|--------------|----------------|---------------|
| ELF (Android .so) | APK (Android) | ARMv7 (32-bit) |
| PE (Windows .exe/.dll) | AAB (Android App Bundle) | ARMv8 (64-bit) |
| Mach-O (iOS/Mac) | XAPK | x86 (32-bit) |
| Universal Binary (Fat Mach-O) | Zip | x64 (64-bit) |
| FSELF (PlayStation 4) | IPA (iOS) | |

Sources: [README.md:95-104]()

### Output Formats

Il2CppInspector can generate multiple output formats from the same input:

```mermaid
flowchart LR
    subgraph "Core Models"
        TypeMod["TypeModel"]
        AppMod["AppModel"]
    end

    subgraph "Output Formats"
        CS["C# code stubs\n(.cs files)"]
        DLL[".NET assembly shims\n(.dll files)"]
        CPP["C++ scaffolding\n(header files, project)"]
        IDA["IDA Python scripts\n(.py files)"]
        GHIDRA["Ghidra Python scripts\n(.py files)"]
        JSON["JSON metadata\n(.json files)"]
        VS["Visual Studio solutions\n(.sln, .csproj)"]
        INJ["DLL injection projects"]
    end

    TypeMod --> CS
    TypeMod --> DLL
    TypeMod --> VS
    AppMod --> CPP
    AppMod --> IDA
    AppMod --> GHIDRA
    AppMod --> JSON
    CPP --> INJ
```

Sources: [README.md:23-41](), [Il2CppTests/TestRunner.cs:137-193](), [README.md:374-446]()

### Core APIs

Il2CppInspector provides three main APIs for programmatic analysis:

1. **Il2CppInspector API**: Low-level access to the binary image and metadata
2. **TypeModel API**: .NET Reflection-like query interface for all .NET types
3. **AppModel API**: Access to C++ types, methods, and IL2CPP exports with address data

The following diagram shows the relationship between these components:

```mermaid
classDiagram
    class Il2CppInspector {
        +Metadata: Il2CppMetadata
        +Binary: Il2CppBinary
        +LoadFromFile()
        +LoadFromPackage()
    }
    
    class TypeModel {
        +Assemblies: List~Assembly~
        +TypesByDefinitionIndex: Dictionary
        +TypesByFullName: Dictionary
    }
    
    class AppModel {
        +TypeModel: TypeModel
        +Binary: Il2CppBinary
        +Types: Dictionary
        +Methods: Dictionary
        +Build()
    }
    
    Il2CppInspector -- TypeModel : creates
    TypeModel -- AppModel : used by
```

Sources: [README.md:617-636](), [Il2CppTests/TestRunner.cs:124-134]()

## Plugin System

Il2CppInspector features an extensible plugin system that allows customizing the analysis process:

```mermaid
flowchart TD
    subgraph "Plugin System"
        PluginMgr["PluginManager"]
        Plugins["Plugin Implementations"]
        Hooks["Pipeline Hooks"]
    end
    
    subgraph "Core Pipeline"
        Start["Pipeline Start"]
        PreMeta["Pre-Process Metadata"]
        PostMeta["Post-Process Metadata"]
        PreImg["Pre-Process Image"]
        PostImg["Post-Process Image"]
        PreBin["Pre-Process Binary"]
        PostBin["Post-Process Binary"]
        PreType["Pre-Process TypeModel"]
        PostType["Post-Process TypeModel"]
        PreApp["Pre-Process AppModel"]
        PostApp["Post-Process AppModel"]
    end
    
    PluginMgr --> Plugins
    Plugins --> Hooks
    Hooks --> Start & PreMeta & PostMeta & PreImg & PostImg & PreBin & PostBin & PreType & PostType & PreApp & PostApp
```

The plugin system enables:
- Pre/post-processing of metadata and binary data
- Handling obfuscated files
- Custom output generation
- Integration with other tools

Sources: [README.md:41-52](), [README.md:653-656](), [Il2CppTests/TestRunner.cs:54-101]()

## Use Cases

Il2CppInspector serves multiple purposes in the reverse engineering process:

1. **Static Analysis**: Examining the structure of IL2CPP applications
2. **Disassembler Integration**: Enhancing IDA Pro or Ghidra with type and method information
3. **DLL Injection**: Creating C++ projects for runtime analysis and modification
4. **Type Recovery**: Reconstructing C# types and assemblies for further analysis

Il2CppInspector is particularly useful for security researchers, game modders, and developers working with compiled IL2CPP applications.

Sources: [README.md:312-372](), [README.md:374-480]()

## Further Resources

For more detailed information on specific components and workflows, refer to the following pages:

- [Getting Started](#1.1): Installation and basic usage
- [User Interfaces](#1.2): Command-line and GUI interfaces
- [Core Architecture](#2): Detailed system architecture
- [Type System](#3): .NET reflection model
- [Output Generation](#4): Specific output formats
- [Plugin Development](#5.1): Creating custom plugins

Sources: [README.md:61-79]()

---

