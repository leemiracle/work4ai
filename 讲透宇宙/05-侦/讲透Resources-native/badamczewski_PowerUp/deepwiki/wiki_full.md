# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Introduction to PowerUp

PowerUp is a comprehensive collection of productivity utilities, disassembly, and decompilation tools designed for multiple programming languages and platforms. It serves as a real-time code analysis system that enables developers to observe the compiled output of their source code, providing deep insights into code generation, optimization, and performance characteristics.

The system bridges the gap between high-level source code and low-level compiled output, allowing developers to better understand how their code gets transformed during the compilation process across different languages.

For detailed information about the architecture and components, see [Architecture](#2).

Sources: [README.md:6-14]()

## Core Capabilities

PowerUp provides the following core capabilities:

| Feature | Description |
|---------|-------------|
| Live Code Watching | Monitors source code files for changes and automatically recompiles and decompiles them in real-time |
| Multi-language Support | Works with C#, F#, GO, Rust, and C++ (clang) |
| .NET JIT Disassembly | Disassembles Just-In-Time compiled .NET code |
| IL Code Analysis | Decompiles and displays .NET Intermediate Language (IL) |
| Assembly Visualization | Enhances assembly output with jump guides, documentation, and source mappings |
| Type Layout Analysis | Shows memory layouts for classes and structs (C# only) |
| Code Benchmarking | Provides performance measurements for methods (C# only) |

Sources: [README.md:8-14](), [README.md:16-18]()

## System Architecture

PowerUp is built around a watcher system that monitors files for changes and triggers compilation and decompilation pipelines appropriate to each language.

### High-Level System Overview

```mermaid
graph TD
    subgraph "User Interface"
        CLI["Command Line Interface"]
    end

    subgraph "Watcher System"
        CSharpWatcher["CSharpWatcher"]
        FSharpWatcher["FSharpWatcher"]
        GOWatcher["GOWatcher"]
        RustWatcher["RustWatcher"]
        CppWatcher["CppWatcher"]
    end

    subgraph ".NET Processing"
        JITDecompiler["JitCodeDecompiler"]
        ILDecompiler["ILDecompiler"]
        CSharpCompiler["CSharpCodeCompiler"]
    end

    subgraph "Output Generation"
        AssemblyWriter["AssemblyWriter"]
        ILWriter["ILWriter"]
        XConsole["XConsole"]
    end

    CLI --> CSharpWatcher
    CLI --> FSharpWatcher
    CLI --> GOWatcher
    CLI --> RustWatcher
    CLI --> CppWatcher
    
    CSharpWatcher --> JITDecompiler
    CSharpWatcher --> ILDecompiler
    CSharpWatcher --> CSharpCompiler
    
    FSharpWatcher --> JITDecompiler
    FSharpWatcher --> ILDecompiler
    
    JITDecompiler --> AssemblyWriter
    ILDecompiler --> ILWriter
    
    AssemblyWriter --> XConsole
    ILWriter --> XConsole
```

Sources: [README.md:16-18]()

### Language Processing Workflows

```mermaid
graph LR
    subgraph "C# Processing"
        CSSource["C# Source"] --> CSParser["Parse & Compile"]
        CSParser --> CSAssembly[".NET Assembly"]
        CSAssembly --> JITCompile["JIT Compilation"]
        CSAssembly --> ILDecompile["IL Decompilation"]
        JITCompile --> ASMOutput["Assembly Output"]
        ILDecompile --> ILOutput["IL Output"]
    end

    subgraph "Native Language Processing"
        NativeSource["Rust/Go/C++ Source"] --> NativeCompiler["External Compiler"]
        NativeCompiler --> NativeASM["Native Assembly/IR"]
        NativeASM --> ASMParser["Parse Assembly"]
        ASMParser --> FormattedASM["Formatted Assembly"]
    end
```

Sources: [README.md:38-45](), [README.md:89-93](), [README.md:106-109]()

## Language Support

PowerUp supports multiple programming languages, each with different capabilities depending on the language's ecosystem and toolchain:

| Language | Assembly Output | IL Output | Benchmarking | Type Layouts | Runtime Features |
|----------|:--------------:|:---------:|:------------:|:------------:|:----------------:|
| C#       | ✓              | ✓         | ✓            | ✓            | ✓                |
| F#       | ✓              | ✓         | ✗            | ✗            | ✗                |
| GO       | ✓ (IR)         | N/A       | ✗            | ✗            | ✗                |
| Rust     | ✓              | N/A       | ✗            | ✗            | ✗                |
| C++      | ✓              | N/A       | ✗            | ✗            | ✗                |

C# has the most comprehensive support as it can leverage the .NET runtime for additional features like running code, benchmarking, and analyzing memory layouts.

Sources: [README.md:10](), [README.md:38-41](), [README.md:70-72]()

## Usage Examples

The PowerUp watcher is invoked from the command line by specifying the language compiler to use and the input/output files. For example:

```
.\PowerUp.Watcher.exe -rs D:\01_BA\PowerUp\_code.rs D:\01_BA\PowerUp\_outRust.asm
```

Multiple compilers can be run simultaneously:

```
.\PowerUp.Watcher.exe -rs D:\01_BA\PowerUp\_code.rs D:\01_BA\PowerUp\_outRust.asm -go D:\01_BA\PowerUp\_code.go D:\01_BA\PowerUp\_outGO.asm -cs D:\01_BA\PowerUp\_code.cs D:\01_BA\PowerUp\_out6.asm D:\01_BA\PowerUp\_out6.il
```

Each supported language has its own set of features and customization options through attributes or comment directives.

Sources: [README.md:22-32]()

## Customization

PowerUp provides extensive customization through attributes and comment directives. These allow users to control how code is compiled, displayed, and analyzed.

### C# Customization Options

```mermaid
mindmap
    root["C# Customization"]
        Attributes
            "[Bench]"["Benchmark method"]
            "[Run]"["Execute method"]
            "[ShowGuides]"["Enable jump guides"]
            "[ShowASMDocs]"["Show assembly documentation"]
            "[ShortAddr]"["Use short addresses"]
        CommentDirectives
            "//up:showCode"["Show source code maps"]
            "//up:showGuides"["Enable jump guides"]
            "//up:showASMDocs"["Show assembly documentation"]
            "//up:simpleNames"["Simplify generated names"]
            "//up:relativeAddr"["Use relative addresses"]
            "//up:diff"["Create side-by-side diff"]
```

Similar comment directives are available for other languages with variations based on language-specific features.

Sources: [README.md:47-68](), [README.md:76-86](), [README.md:97-103](), [README.md:113-120]()

## Integration with Development Workflow

PowerUp is designed to integrate with existing development workflows, enabling developers to see the effects of their code changes in real-time. The live watcher system responds to file changes by automatically recompiling and generating new output files.

The tool helps with:

1. Understanding performance characteristics of code
2. Identifying optimization opportunities
3. Learning about compiler behavior
4. Comparing different implementation approaches
5. Teaching and learning about low-level code generation

For detailed usage guidelines, see [Developer Guide](#6).

Sources: [README.md:16-18](), [README.md:128-132]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [PowerUp.sln](PowerUp.sln)
- [README.md](README.md)
- [src/PowerUp.Core/PowerUp.Core.csproj](src/PowerUp.Core/PowerUp.Core.csproj)
- [src/PowerUp.Watcher/PowerUp.Watcher.csproj](src/PowerUp.Watcher/PowerUp.Watcher.csproj)
- [src/PowerUp.Watcher/Program.cs](src/PowerUp.Watcher/Program.cs)
- [src/PowerUp.Watcher/appsettings.json](src/PowerUp.Watcher/appsettings.json)

</details>



This page describes the high-level architecture of PowerUp, outlining the major components of the system and how they interact. It provides an overview of the system structure, data flow, and core design principles. For specific details about individual components, please refer to the subsections: [Core Components](#2.1), [Watcher System](#2.2), and [Command Processing](#2.3). For language-specific implementations, see [Language Support](#3).

## System Overview

PowerUp is organized as a modular system centered around language-specific watchers that monitor source code files, compile them, and generate various forms of output including assembly code, intermediate language code, and decompiled source. The architecture follows a command-driven approach where the entry point processes commands and delegates them to appropriate handlers.

```mermaid
graph TD
    User(["User"]) --> |"Command Line Arguments"| PowerUpWatcher["Program.Main"]
    PowerUpWatcher --> |"Parses Commands"| ConsoleParser["ConsoleParser"]
    ConsoleParser --> |"Delegates to"| Watchers["Language-specific Watchers"]

    subgraph "Language Watchers"
        CSharpWatcher["CSharpWatcher"]
        FSharpWatcher["FSharpWatcher"]
        GOWatcher["GOWatcher"]
        RustWatcher["RustWatcher"]
        CppWatcher["CppWatcher"]
    end

    Watchers --- "Language Watchers"

    subgraph "Core Components"
        JITDecompiler["JitCodeDecompiler"]
        ILDecompiler["ILDecompiler"]
        CSharpCodeCompiler["CSharpCodeCompiler"]
        AssemblyWriter["AssemblyWriter"]
        WatcherUtils["WatcherUtils"]
    end

    "Language Watchers" --> |"Use"| "Core Components"
    PowerUpWatcher --> |"Loads"| Configuration["Configuration (appsettings.json)"]
    "Language Watchers" --> |"Read"| Configuration
```

**Diagram: PowerUp High-Level Architecture**

Sources: [src/PowerUp.Watcher/Program.cs:17-87](), [README.md:6-22]()

## Project Structure

PowerUp is structured into several projects, each responsible for specific functionality:

| Project | Description | Purpose |
|---------|-------------|---------|
| PowerUp.Core | Core library | Provides essential functionality such as decompilation, console output formatting, and code compilation |
| PowerUp.Watcher | Main executable | Entry point that processes commands and initializes watchers |
| DiffPlex | External library | Provides code diffing capabilities |
| PowerUp.Tests | Test project | Contains tests for PowerUp functionality |

Sources: [PowerUp.sln:5-14](), [src/PowerUp.Core/PowerUp.Core.csproj:1-25](), [src/PowerUp.Watcher/PowerUp.Watcher.csproj:1-34]()

## Command Processing

PowerUp's command processing system interprets command-line arguments and routes them to the appropriate language-specific watchers. The `ConsoleParser` class acts as a command router, registering command handlers and evaluating input arguments.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Program as "Program.Main"
    participant Parser as "ConsoleParser"
    participant Watcher as "Language Watcher"
    participant FileSystem as "File System"
    
    User->>Program: Run with command line args
    Program->>Program: TryReadingRunCommandFile()
    Program->>Program: Load Configuration
    Program->>Program: TryAugmentConfiguration()
    Program->>Parser: RegisterCommand<Watcher, Options>()
    Note over Parser: Register all language watchers
    Program->>Parser: Evaluate(args)
    Parser->>Watcher: Execute WatchFile()
    Watcher->>FileSystem: Monitor source file
    FileSystem-->>Watcher: File changed event
    Watcher->>Watcher: Compile & Decompile
    Program->>Program: ValidateConfiguration()
    Program->>Program: Block thread (Console.ReadLine())
```

**Diagram: Command Processing Flow**

Sources: [src/PowerUp.Watcher/Program.cs:17-77]()

## Language Watcher Architecture

The language watchers are the central components in PowerUp's architecture. Each watcher is responsible for monitoring source files in a specific language, compiling them, and generating output. 

```mermaid
classDiagram
    class Program {
        +Main(string[] args)
        -TryAugmentConfiguration()
        -ValidateConfiguration()
    }
    
    class ConsoleParser {
        +RegisterCommand()
        +Evaluate(string[] args)
    }
    
    class CSharpWatcher {
        +WatchFile(string, string, string, string)
        +DecompileToASM(string)
        +ToAsmString(DecompilationUnit)
    }
    
    class FSharpWatcher {
        +WatchFile(string, string, string, string)
    }
    
    class GOWatcher {
        +WatchFile(string, string)
    }
    
    class RustWatcher {
        +WatchFile(string, string)
    }
    
    class CppWatcher {
        +WatchFile(string, string)
    }
    
    class WatcherUtils {
        +SetCommandOptions()
        +StartCompilerProcess()
        +FindDiffMethods()
        +FindDirectoryWithPattern()
    }
    
    Program --> ConsoleParser
    ConsoleParser --> CSharpWatcher
    ConsoleParser --> FSharpWatcher
    ConsoleParser --> GOWatcher
    ConsoleParser --> RustWatcher
    ConsoleParser --> CppWatcher
    
    CSharpWatcher --> WatcherUtils
    FSharpWatcher --> WatcherUtils
    GOWatcher --> WatcherUtils
    RustWatcher --> WatcherUtils
    CppWatcher --> WatcherUtils
```

**Diagram: Watcher Class Hierarchy**

Sources: [src/PowerUp.Watcher/Program.cs:34-57]()

## File Watching Process

The file watching process is the core workflow of PowerUp. When a watcher is activated for a specific file, it monitors that file for changes, compiles it when changes are detected, and generates the requested output formats.

```mermaid
graph LR
    subgraph "File Watching Process"
        Start["WatchFile() called"] --> Setup["Initialize file watcher"]
        Setup --> Monitor["Monitor file for changes"]
        Monitor --> |"Change detected"| ReadFile["Read source file"]
        ReadFile --> ParseDirectives["Parse //up: directives"]
        ParseDirectives --> Compile["Compile source"]
        Compile --> |"Success"| Decompile["Decompile to requested formats"]
        Decompile --> WriteOutput["Write output files"]
        WriteOutput --> Monitor
        Compile --> |"Error"| LogError["Log compilation error"]
        LogError --> Monitor
    end
```

**Diagram: File Watching Process**

Sources: [README.md:16-19]()

## Configuration Management

PowerUp uses a configuration system based on `appsettings.json` to manage paths to external compilers and tools. The configuration is loaded at startup and can be augmented with wildcard directory patterns.

```mermaid
graph TD
    subgraph "Configuration Flow"
        Load["Load appsettings.json"] --> Augment["TryAugmentConfiguration()"]
        Augment --> |"Replace wildcards"| FindDirs["FindDirectoryWithPattern()"]
        FindDirs --> Validate["ValidateConfiguration()"]
        Validate --> |"Check paths exist"| Use["Use in watchers"]
    end
```

**Diagram: Configuration Management**

Sources: [src/PowerUp.Watcher/Program.cs:123-185](), [src/PowerUp.Watcher/appsettings.json:1-16]()

## Compilation and Decompilation Pipeline

The compilation and decompilation pipeline differs slightly for each supported language. The .NET languages (C# and F#) have the most advanced pipeline with JIT compilation and decompilation capabilities.

```mermaid
graph TD
    subgraph "C# Pipeline"
        CSharpSrc["C# Source File"] --> |"Monitored by"| CSharpWatcher
        CSharpWatcher --> |"Compiles with"| CSharpCodeCompiler
        CSharpCodeCompiler --> |"Produces"| Assembly[".NET Assembly"]
        Assembly --> |"Decompiled by"| JITDecompiler["JitCodeDecompiler"]
        Assembly --> |"Decompiled by"| ILDecompiler
        JITDecompiler --> |"Generates"| ASM["ASM Output File"]
        ILDecompiler --> |"Generates"| IL["IL Output File"]
    end
    
    subgraph "Native Language Pipeline"
        NativeSrc["Go/Rust/C++ Source File"] --> |"Monitored by"| NativeWatcher["Language-specific Watcher"]
        NativeWatcher --> |"Calls external"| Compiler["External Compiler"]
        Compiler --> |"Produces"| NativeAsm["Native Assembly"]
        NativeAsm --> |"Parsed by"| Parser["Assembly Parser"]
        Parser --> |"Formatted by"| AssemblyWriter
        AssemblyWriter --> |"Generates"| Output["ASM Output File"]
    end
```

**Diagram: Compilation and Decompilation Pipelines**

Sources: [README.md:37-47](), [README.md:89-120]()

## Language Support and Extensibility

PowerUp is designed to be extensible, with each language supported through a dedicated watcher class. The system currently supports five languages but can be extended to support more.

| Language | Watcher Class | Compilation Method | Output Formats |
|----------|---------------|-------------------|----------------|
| C# | CSharpWatcher | CSharpCodeCompiler | ASM, IL, C# |
| F# | FSharpWatcher | FSharp Compiler | ASM, IL, C# |
| Go | GOWatcher | External Go compiler | ASM |
| Rust | RustWatcher | External Rust compiler | ASM |
| C++ | CppWatcher | External Clang compiler | ASM |

Sources: [README.md:10-14](), [src/PowerUp.Watcher/Program.cs:34-57]()

## External Dependencies

PowerUp relies on several external dependencies for its functionality:

1. **Microsoft.CodeAnalysis.CSharp** - For C# code analysis and compilation
2. **ICSharpCode.Decompiler** - For .NET decompilation
3. **FSharp.Core** - For F# interoperability
4. **BenchmarkDotNet** - For benchmarking capabilities
5. **Microsoft.Diagnostics.Runtime** - For runtime debugging and diagnostics
6. **Iced** - For assembly code processing
7. **DiffPlex** - For diff functionality

Sources: [src/PowerUp.Watcher/PowerUp.Watcher.csproj:12-20](), [src/PowerUp.Core/PowerUp.Core.csproj:15-23]()

## Summary

PowerUp's architecture is centered around language-specific watchers that monitor source files, compile them, and generate various forms of output. The system uses a modular approach with a command-processing system to route user commands to the appropriate watchers. The configuration management system allows for flexible configuration of external tool paths, and the compilation and decompilation pipelines are tailored to each supported language's specific requirements.

The extensibility of the system is one of its key design principles, allowing for new languages to be added by implementing additional watchers following the established pattern.

Sources: [README.md:6-14](), [src/PowerUp.Watcher/Program.cs:1-187]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PowerUp.Core/Compilation/CompilationUnit.cs](src/PowerUp.Core/Compilation/CompilationUnit.cs)
- [src/PowerUp.Core/Decompilation/DecompiledMethod.cs](src/PowerUp.Core/Decompilation/DecompiledMethod.cs)
- [src/PowerUp.Core/PowerUp.Core.csproj](src/PowerUp.Core/PowerUp.Core.csproj)
- [src/PowerUp.Watcher/PowerUp.Watcher.csproj](src/PowerUp.Watcher/PowerUp.Watcher.csproj)

</details>



This page documents the fundamental building blocks of the PowerUp system that provide the underlying data structures and processing capabilities. These components form the foundation upon which the language-specific watchers and analysis features are built. For information about the watcher system that monitors file changes, see [Watcher System](#2.2).

## Overview of Core Components

PowerUp's core components consist of essential data structures and classes that enable code compilation, decompilation, and analysis across multiple programming languages. These components provide a unified framework for processing different language inputs and generating various representations of the compiled code.

```mermaid
classDiagram
    class CompilationUnit {
        +string SourceCode
        +MemoryStream AssemblyStream
        +MemoryStream PDBStream
        +EmitResult CompilationResult
        +string LanguageVersion
        +CompilationOptions Options
    }

    class CompilationOptions {
        +Dictionary~string,string~ CompilationMap
        +bool ShowGuides
        +bool ShortAddresses
        +bool RelativeAddresses
        +bool ShowASMDocumentation
        +bool ShowSourceMaps
    }

    class DecompilationUnit {
        +string OutputSourceCode
        +string InputSouceCode
        +Error[] Errors
        +DecompiledMethod[] DecompiledMethods
        +TypeLayout[] TypeLayouts
        +ILToken[] ILTokens
        +string[] Messages
        +CompilationOptions Options
    }

    class DecompiledMethod {
        +List~AssemblyInstruction~ Instructions
        +int ILOffsetStart
        +int ILOffsetEnd
        +bool IsVisible
        +uint CodeSize
        +ulong CodeAddress
        +List~string~ Messages
        +List~MethodSignature~ Calls
    }

    class AssemblyInstruction {
        +ulong Address
        +string Instruction
        +string OpCode
        +InstructionArg[] Arguments
        +JumpDirection jumpDirection
        +InstructionType Type
    }

    CompilationUnit --> CompilationOptions
    DecompilationUnit --> CompilationOptions
    DecompilationUnit --> DecompiledMethod
    DecompiledMethod --|> MethodSignature
    DecompiledMethod --> AssemblyInstruction
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:10-119](src/PowerUp.Core/Decompilation/DecompiledMethod.cs:10-119), [src/PowerUp.Core/Compilation/CompilationUnit.cs:10-98](src/PowerUp.Core/Compilation/CompilationUnit.cs:10-98)

## Key Data Structures

### Compilation Structures

The compilation components manage the process of turning source code into executable assemblies:

| Component | Purpose |
|-----------|---------|
| `CompilationUnit` | Container that holds the results of a compilation process, including the source code, assembly streams, and compilation options. |
| `CompilationOptions` | Configurable settings that control how compilation is performed and how output is formatted. |

#### CompilationUnit

`CompilationUnit` represents the output of a compilation process, containing both the input source code and the compiled assembly.

```mermaid
classDiagram
    class CompilationUnit {
        +string SourceCode
        +MemoryStream AssemblyStream
        +MemoryStream PDBStream
        +EmitResult CompilationResult
        +string LanguageVersion
        +CompilationOptions Options
    }
```

Sources: [src/PowerUp.Core/Compilation/CompilationUnit.cs:12-20](src/PowerUp.Core/Compilation/CompilationUnit.cs:12-20)

#### CompilationOptions

`CompilationOptions` provides extensive configuration options for the compilation process and output formatting.

```mermaid
classDiagram
    class CompilationOptions {
        +Dictionary~string,string~ CompilationMap
        +bool ShowHelp
        +string HelpText
        +bool ShowGuides
        +bool ShortAddresses
        +bool RelativeAddresses
        +int AddressesCutByLength
        +bool ShowASMDocumentation
        +int ASMDocumentationOffset
        +bool ShowSourceMaps
        +bool SimpleNames
        +int OptimizationLevel
        +bool Diff
        +string DiffSource
        +string DiffTarget
        +List~string~ ImportList
        +bool UseCustomAttributes
    }
```

Sources: [src/PowerUp.Core/Compilation/CompilationUnit.cs:25-98](src/PowerUp.Core/Compilation/CompilationUnit.cs:25-98)

### Decompilation Structures

The decompilation components handle the process of extracting and representing the compiled code in various formats:

| Component | Purpose |
|-----------|---------|
| `DecompilationUnit` | Container that holds the results of a decompilation process, including decompiled methods, type layouts, and IL tokens. |
| `DecompiledMethod` | Represents a single decompiled method with its assembly instructions and metadata. |
| `AssemblyInstruction` | Represents a single assembly instruction with its address, opcode, and arguments. |
| `MethodSignature` | Base class for DecompiledMethod that represents the signature of a method. |
| `ILToken` | Represents a token in the IL code output. |

#### DecompilationUnit

`DecompilationUnit` serves as the container for all decompilation results, including decompiled methods, type layouts, and error information.

```mermaid
classDiagram
    class DecompilationUnit {
        +string OutputSourceCode
        +string InputSouceCode
        +Error[] Errors
        +DecompiledMethod[] DecompiledMethods
        +TypeLayout[] TypeLayouts
        +ILToken[] ILTokens
        +string[] Messages
        +CompilationOptions Options
        +string OutputLanguageVersion
    }
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:10-28](src/PowerUp.Core/Decompilation/DecompiledMethod.cs:10-28)

#### DecompiledMethod and Assembly Instructions

`DecompiledMethod` extends `MethodSignature` and contains a list of assembly instructions and other metadata about the decompiled method.

```mermaid
classDiagram
    class MethodSignature {
        +string TypeName
        +string Name
        +string Return
        +string[] Arguments
        +ToMethodCallSignature()
    }
    
    class DecompiledMethod {
        +List~AssemblyInstruction~ Instructions
        +int ILOffsetStart
        +int ILOffsetEnd
        +bool IsVisible
        +uint CodeSize
        +ulong CodeAddress
        +List~string~ Messages
        +List~MethodSignature~ Calls
    }
    
    class AssemblyInstruction {
        +int OrdinalIndex
        +int[] GuideBlocks
        +ulong RefAddress
        +ulong Address
        +string Instruction
        +string OpCode
        +InstructionArg[] Arguments
        +JumpDirection jumpDirection
        +int JumpSize
        +int JumpIndex
        +InstructionType Type
        +IsNone()
        +static None()
    }
    
    class InstructionArg {
        +string Value
        +ulong CallAdress
        +ulong CallCodeSize
        +bool IsRefType
        +bool HasReferenceAddress
        +string AltValue
        +bool IsAddressing
    }
    
    DecompiledMethod --|> MethodSignature
    DecompiledMethod --> AssemblyInstruction
    AssemblyInstruction --> InstructionArg
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:56-188](src/PowerUp.Core/Decompilation/DecompiledMethod.cs:56-188)

## Core Processing Flow

The following diagram illustrates how data flows through the core components during the compilation and decompilation process:

```mermaid
graph TD
    subgraph "Compilation Process"
        SourceCode["Source Code"] --> CompilationUnit
        CompilationUnit --> Assembly["Assembly/IL"]
    end
    
    subgraph "Decompilation Process"
        Assembly --> DecompilationUnit
        DecompilationUnit --> OutputFormats["Output Formats"]
    end
    
    subgraph "Output Formats"
        OutputFormats --> ASM["Assembly Code"]
        OutputFormats --> IL["IL Code"]
        OutputFormats --> LoweredSource["Lowered Source Code"]
    end
    
    subgraph "Configuration"
        CompilationOptions --> CompilationUnit
        CompilationOptions --> DecompilationUnit
    end
```

Sources: [src/PowerUp.Core/Compilation/CompilationUnit.cs:10-98](src/PowerUp.Core/Compilation/CompilationUnit.cs:10-98), [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:10-28](src/PowerUp.Core/Decompilation/DecompiledMethod.cs:10-28)

## Enumerations and Support Structures

PowerUp uses several enumerations and support structures to manage instruction types, jump directions, and IL token types:

### Instruction-Related Enumerations

```mermaid
classDiagram
    class InstructionType {
        <<enumeration>>
        None
        ASM
        Code
        RegMap
    }
    
    class JumpDirection {
        <<enumeration>>
        None
        Up
        Down
        Out
        Label
    }
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:157-172](src/PowerUp.Core/Decompilation/DecompiledMethod.cs:157-172)

### IL Token Structures

```mermaid
classDiagram
    class ILTokenType {
        <<enumeration>>
        Unknown
        Indent
        FoldEnd
        FoldStart
        Unindent
        Char
        Text
        LocalRef
        Ref
        OpCode
        NewLine
    }
    
    class ILToken {
        +ILTokenType Type
        +string Value
        +ToString()
    }
    
    ILToken --> ILTokenType
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:30-54](src/PowerUp.Core/Decompilation/DecompiledMethod.cs:30-54)

## Core Component Dependencies

PowerUp's core components rely on several external libraries to perform code analysis, decompilation, and assembly manipulation:

```mermaid
graph TD
    subgraph "PowerUp.Core"
        CoreComponents["Core Components"]
    end
    
    subgraph "External Dependencies"
        Iced["Iced (Assembly Handling)"]
        ICSharpCode["ICSharpCode.Decompiler"]
        Roslyn["Microsoft.CodeAnalysis.CSharp"]
        MDIL["Microsoft.Diagnostics.Runtime"]
        Reflection["System.Reflection.Emit"]
    end
    
    CoreComponents --> Iced
    CoreComponents --> ICSharpCode
    CoreComponents --> Roslyn
    CoreComponents --> MDIL
    CoreComponents --> Reflection
```

Sources: [src/PowerUp.Core/PowerUp.Core.csproj:15-23](src/PowerUp.Core/PowerUp.Core.csproj:15-23)

## Integration with the Broader System

The core components act as the foundation of the PowerUp system, providing essential data structures and processing capabilities that are used by the language-specific watchers and other higher-level components:

```mermaid
graph TD
    subgraph "User Interface"
        CLI["Command Line Interface"]
    end
    
    subgraph "Language Processing"
        CSharpWatcher
        FSharpWatcher
        GOWatcher
        RustWatcher
        CppWatcher
    end
    
    subgraph "Core Components"
        CompilationUnit
        DecompilationUnit
        DecompiledMethod
        AssemblyInstruction
        CompilationOptions
    end
    
    CLI --> "Language Processing"
    "Language Processing" --> "Core Components"
```

Sources: [src/PowerUp.Core/Compilation/CompilationUnit.cs:10-98](src/PowerUp.Core/Compilation/CompilationUnit.cs:10-98), [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:10-189](src/PowerUp.Core/Decompilation/DecompiledMethod.cs:10-189)

## Summary

PowerUp's core components provide the foundational data structures and processing capabilities that enable the system to compile, decompile, and analyze code across multiple programming languages. By defining standardized representations for compilation units, decompilation results, and assembly instructions, these components create a unified framework that can be used by language-specific watchers to process different types of code and generate various output formats.

The flexibility of the core components, particularly through the extensive configuration options provided by `CompilationOptions`, allows PowerUp to adapt to different user needs and preferences, such as showing or hiding guides, customizing address display, and enabling or disabling documentation and source maps.

For information about how these core components are used by the language-specific watchers, see [Watcher System](#2.2). For details on command processing, see [Command Processing](#2.3).

---

# Page: Watcher System

# Watcher System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PowerUp.Watcher/Program.cs](src/PowerUp.Watcher/Program.cs)
- [src/PowerUp.Watcher/WatcherUtils.cs](src/PowerUp.Watcher/WatcherUtils.cs)
- [src/PowerUp.Watcher/appsettings.json](src/PowerUp.Watcher/appsettings.json)

</details>



The Watcher System is the central mechanism in PowerUp that monitors source code files for changes, triggers compilation processes, and produces various output formats (assembly, IL code, etc.). This page documents how the file watching system works, how it detects changes, and how the compilation and decompilation processes are triggered. For information about the specific language support, see [Language Support](#3), and for decompilation details, see [Decompilation System](#4).

## Overview

The Watcher System provides real-time feedback on code changes by continuously monitoring source files and automatically processing them when changes are detected. Each supported language has its own dedicated watcher implementation that knows how to interact with the appropriate compiler toolchain.

```mermaid
flowchart TD
    subgraph "Watcher System"
        ConsoleParser["ConsoleParser"] --> |"creates"| Watchers
        
        subgraph "Watchers"
            CSharpWatcher
            FSharpWatcher
            GOWatcher
            RustWatcher
            CppWatcher
        end
        
        Watchers --> |"monitors"| SourceFiles["Source Files"]
        SourceFiles --> |"changes detected"| CompilationProcess["Compilation Process"]
        CompilationProcess --> DecompilationProcess["Decompilation Process"]
        DecompilationProcess --> OutputFiles["Output Files (ASM/IL/Source)"]
    end
```

Sources: [src/PowerUp.Watcher/Program.cs:33-57](). [src/PowerUp.Watcher/WatcherUtils.cs:107-132]()

## Watcher Initialization

When PowerUp starts, it initializes all language-specific watchers in the `Program.Main` method. Each watcher is registered with the `ConsoleParser` along with its respective options class and a delegate that invokes the watcher's `WatchFile` method.

```mermaid
sequenceDiagram
    participant Program
    participant ConsoleParser
    participant Watchers as Language-specific Watchers
    participant Config as Configuration

    Program->>Program: PrintTitle()
    Program->>Program: TryReadingRunCommandFile()
    Program->>Config: Load appsettings.json
    Program->>Program: TryAugmentConfiguration()
    Program->>ConsoleParser: new ConsoleParser()
    
    loop For each language
        Program->>ConsoleParser: RegisterCommand<TWatcher, TOptions>()
    end
    
    Program->>ConsoleParser: Evaluate(args)
    Program->>Program: ValidateConfiguration()
    Program->>Program: ReadLine() (block for user input)
```

Sources: [src/PowerUp.Watcher/Program.cs:16-78]()

## File Watching Mechanism

Each language-specific watcher implements a `WatchFile` method that:

1. Sets up file system watchers to monitor source files
2. When changes are detected, compiles the code using the appropriate compiler
3. Decompiles the compiled output into various formats (assembly, IL, etc.)
4. Writes the results to specified output files

The watchers are language-specific implementations but follow a common pattern:

```mermaid
flowchart TD
    WatchFile["WatchFile(input, asmOutput, ilOutput, sourceOutput)"] --> |"creates"| FSWatcher["FileSystemWatcher"]
    FSWatcher --> |"monitors"| InputFile["Input File"]
    InputFile --> |"Changed event"| OnChanged["OnChanged Handler"]
    OnChanged --> ParseOptions["Parse Options from Comments"]
    ParseOptions --> CompileCode["Compile Code"]
    CompileCode --> |"success"| DecompileCode["Decompile Code"]
    CompileCode --> |"error"| ReportError["Report Error"]
    DecompileCode --> WriteOutput["Write Output Files"]
```

Sources: [src/PowerUp.Watcher/Program.cs:34-57]()

## Command Processing

The watcher system supports command directives embedded in source code comments using the `//up:` prefix. These directives allow fine-grained control over the compilation and decompilation process.

### Command Directives

The `WatcherUtils` class defines and processes these command directives. The supported commands include:

| Command | Purpose | Arguments |
|---------|---------|-----------|
| `up:showGuides` | Enables jump guides in ASM output | None |
| `up:showASMDocs` | Shows assembly documentation | `offset` |
| `up:optimization` | Sets compilation optimization level | `level` |
| `up:shortAddr` | Shortens instruction addresses | `by` |
| `up:showCode` | Shows source code mapping | None |
| `up:showHelp` | Shows help information | None |
| `up:diff` | Enables diff mode | `source`, `target` |
| `up:customAttributes` | Enables custom attributes | None |
| `up:simpleNames` | Uses simplified method names | None |
| `up:relativeAddr` | Shows relative addresses | None |
| `up:import` | Imports external code | `from` |

```mermaid
flowchart LR
    SourceCode["Source Code"] --> |"contains"| Directives["//up: Directives"]
    Directives --> Parse["WatcherUtils.SetCommandOptions()"]
    Parse --> Options["CompilationOptions"]
    Options --> Compiler["Compilation Process"]
    Options --> Decompiler["Decompilation Process"]
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:93-105](), [src/PowerUp.Watcher/WatcherUtils.cs:221-359]()

## Compiler Integration

The watcher system integrates with external compilers through the `StartCompilerProcess` utility function. This function executes compiler commands and captures their output and error streams.

```mermaid
sequenceDiagram
    participant Watcher
    participant Utils as WatcherUtils
    participant Process as System.Diagnostics.Process
    participant Compiler as External Compiler

    Watcher->>Utils: StartCompilerProcess(command, errorPattern)
    Utils->>Process: Create Process
    Utils->>Process: Set Up Process StartInfo
    Utils->>Process: Attach Output/Error Handlers
    Utils->>Process: Start()
    Process->>Compiler: Execute
    Compiler-->>Process: Standard Output
    Compiler-->>Process: Standard Error
    Process-->>Utils: OutputDataReceived Events
    Process-->>Utils: ErrorDataReceived Events
    Utils->>Utils: Process Output/Errors
    Utils-->>Watcher: Return (messages, errors)
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:31-89]()

## Configuration System

The watcher system uses a configuration file (`appsettings.json`) to specify paths to various compilers and .NET Core installations. The configuration includes support for wildcards in paths, which are resolved at runtime.

```mermaid
flowchart TD
    Config["appsettings.json"] --> |"loaded by"| Program
    Program --> |"calls"| TryAugmentConfiguration["TryAugmentConfiguration()"]
    TryAugmentConfiguration --> |"resolves wildcards"| FindDirectoryWithPattern["FindDirectoryWithPattern()"]
    Program --> |"calls"| ValidateConfiguration["ValidateConfiguration()"]
    ValidateConfiguration --> |"checks paths"| PathValidation["Path Validation"]
```

The configuration contains:

| Configuration Key | Purpose |
|------------------|---------|
| `DotNetCoreDirPathNet3` | Path to .NET Core 3.x installation |
| `DotNetCoreDirPathNet5` | Path to .NET Core 5.x installation |
| `DotNetCoreDirPathNet6` | Path to .NET Core 6.x installation |
| `DotNetCoreDirPathNet7` | Path to .NET Core 7.x installation |
| `DotNetCoreDirPathDefault` | Default .NET Core path |
| `FSharpCompilerPath` | Path to F# compiler |
| `GOCompilerPath` | Path to Go compiler |
| `RustCompilerPath` | Path to Rust compiler |
| `CppCompilerPath` | Path to C++ compiler |

Sources: [src/PowerUp.Watcher/Program.cs:123-146](), [src/PowerUp.Watcher/Program.cs:148-185](), [src/PowerUp.Watcher/appsettings.json:1-16]()

## Run Command File Support

In addition to command-line arguments, the watcher system supports reading commands from a file named `run.cmd`. This feature is useful for frequently used commands.

```mermaid
flowchart TD
    Program["Program.Main"] --> |"args.Length == 0"| TryReadingRunCommandFile
    TryReadingRunCommandFile --> |"file exists"| ReadLines["Read Lines from File"]
    ReadLines --> |"split into arguments"| Arguments["Command Line Arguments"]
    Arguments --> ConsoleParser["ConsoleParser.Evaluate()"]
```

Sources: [src/PowerUp.Watcher/Program.cs:97-121]()

## Integration with Core Components

The Watcher System serves as the primary interface between the user and PowerUp's core functionality. It orchestrates the compilation and decompilation processes by invoking the appropriate components based on the source language and user-specified options.

```mermaid
flowchart TD
    subgraph "Watcher System"
        Watchers --> |"uses"| CompilationOptions["CompilationOptions"]
        Watchers --> |"uses"| WatcherUtils["WatcherUtils"]
        Watchers --> |"invokes"| CoreComponents["Core Components"]
    end
    
    subgraph "Core Components"
        Compilers["Compilers"]
        Decompilers["Decompilers"]
        Writers["Output Writers"]
    end
    
    CoreComponents --> |"produces"| Output["Output Files"]
```

Sources: [src/PowerUp.Watcher/Program.cs:15-187]()

---

# Page: Command Processing

# Command Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PowerUp.Watcher/Console/CSharpWatcherOptions.cs](src/PowerUp.Watcher/Console/CSharpWatcherOptions.cs)
- [src/PowerUp.Watcher/Console/Command.cs](src/PowerUp.Watcher/Console/Command.cs)
- [src/PowerUp.Watcher/Console/ConsoleCommand.cs](src/PowerUp.Watcher/Console/ConsoleCommand.cs)
- [src/PowerUp.Watcher/Console/ConsoleInputAttribute.cs](src/PowerUp.Watcher/Console/ConsoleInputAttribute.cs)
- [src/PowerUp.Watcher/Console/ConsoleParser.cs](src/PowerUp.Watcher/Console/ConsoleParser.cs)
- [src/PowerUp.Watcher/Console/ConsoleValue.cs](src/PowerUp.Watcher/Console/ConsoleValue.cs)
- [src/PowerUp.Watcher/Console/FSharpWatcherOptions.cs](src/PowerUp.Watcher/Console/FSharpWatcherOptions.cs)
- [src/PowerUp.Watcher/Console/GoWatcherOptions.cs](src/PowerUp.Watcher/Console/GoWatcherOptions.cs)
- [src/PowerUp.Watcher/Console/RustWatcherOptions.cs](src/PowerUp.Watcher/Console/RustWatcherOptions.cs)

</details>



## Purpose and Overview

This document describes the command processing system in PowerUp, which handles the parsing and routing of command-line arguments to the appropriate language-specific watchers. The system provides a flexible, extensible way to register commands, validate their arguments, and execute the corresponding functionality. For information about the watchers themselves, see [Watcher System](#2.2).

The command processing system is responsible for:
- Parsing command-line arguments into structured commands
- Validating command arguments against required parameters
- Routing commands to the appropriate watcher implementations
- Providing helpful error messages and command usage information

Sources: [src/PowerUp.Watcher/Console/ConsoleParser.cs:13-17](). [src/PowerUp.Watcher/Console/ConsoleParser.cs:21-78]().

## Command Processing Architecture

The command processing system consists of several interconnected components that work together to handle user input from the command line.

```mermaid
classDiagram
    class ConsoleParser {
        -List~ConsoleCommand~ consoleCommands
        +Evaluate(string[] args): bool
        +RegisterCommand~TCaller,TOptions~(): void
        -PrintNoArgumentsError(): void
        -PrintHelp(): void
        -Find(string command): ConsoleCommand
        -ParseArguments(string[] args): List~Command~
    }
    
    class ConsoleCommand {
        +string Command
        +List~ConsoleInputAttribute~ InputOptions
        +List~PropertyInfo~ InputProperties
        +List~object~ InputValues
        +Delegate Call
    }
    
    class Command {
        +string Name
        +List~string~ Arguments
    }
    
    class ConsoleInputAttribute {
        +string Name
        +bool IsRequired
        +int Position
        +string Example
    }
    
    class LanguageWatcherOptions {
        +string InputFile
        +string AsmOutput
        +string ILOutput
        +string SourceOutput
    }
    
    ConsoleParser --> "0..*" ConsoleCommand : contains
    ConsoleParser ..> Command : creates
    ConsoleCommand --> "0..*" ConsoleInputAttribute : references
    LanguageWatcherOptions -- ConsoleInputAttribute : decorated with
```

Sources: [src/PowerUp.Watcher/Console/ConsoleParser.cs:17-196](). [src/PowerUp.Watcher/Console/ConsoleCommand.cs:7-14](). [src/PowerUp.Watcher/Console/Command.cs:3-10](). [src/PowerUp.Watcher/Console/ConsoleInputAttribute.cs:6-19]().

## Command Processing Flow

The following diagram illustrates the flow of command processing from user input to watcher execution:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Program as "Program.Main"
    participant Parser as "ConsoleParser"
    participant Command as "ConsoleCommand"
    participant Watcher as "Language Watcher"

    User->>Program: Command-line arguments
    Program->>Parser: Evaluate(args)
    Parser->>Parser: ParseArguments(args)
    
    Note over Parser: Splits into commands<br/>e.g., -cs file.cs out.asm
    
    loop For each parsed command
        Parser->>Parser: Find(command.Name)
        
        alt Command found
            Parser->>Command: Validate arguments
            
            alt Arguments valid
                Parser->>Command: Call.DynamicInvoke(InputValues)
                Command->>Watcher: Execute command action
            else Arguments invalid
                Parser->>User: Display error message
            end
        end
    end
    
    Parser->>Program: Return result
```

Sources: [src/PowerUp.Watcher/Console/ConsoleParser.cs:21-78](). [src/PowerUp.Watcher/Console/ConsoleParser.cs:114-155]().

## Command Registration

Before commands can be processed, they must be registered with the `ConsoleParser`. This is done using the `RegisterCommand` method, which associates a command key with a handler object, options object, and an action to execute.

```mermaid
flowchart TD
    A["Program Startup"] --> B["Create ConsoleParser"]
    B --> C["Register Commands"]
    C --> D["Create Language Watchers"]
    D --> E["Create Options Objects"]
    E --> F["Register Command Handlers"]
    
    subgraph "Command Registration"
        F --> G["RegisterCommand('cs', csharpWatcher, options, WatchFile)"]
        F --> H["RegisterCommand('fs', fsharpWatcher, options, WatchFile)"]
        F --> I["RegisterCommand('go', goWatcher, options, WatchFile)"]
        F --> J["RegisterCommand('rs', rustWatcher, options, WatchFile)"]
        F --> K["RegisterCommand('cpp', cppWatcher, options, WatchFile)"]
    end
    
    G --> L["Extract InputOptions from Attributes"]
    L --> M["Store Command in consoleCommands List"]
```

The registration process does the following:
1. Creates a new `ConsoleCommand` with the specified command key
2. Examines the properties of the options object using reflection
3. Finds properties decorated with `ConsoleInputAttribute`
4. Stores the attributes, properties, and values for later use
5. Converts the provided delegate to a non-generic form for universal storage
6. Adds the command to the internal list of registered commands

Sources: [src/PowerUp.Watcher/Console/ConsoleParser.cs:157-195]().

## Command Options Specification

Each language watcher has its own options class that defines the parameters needed for that language. These options are mapped to command-line arguments using the `ConsoleInputAttribute`.

For example, the C# watcher options include:

| Property | Attribute | Position | Required | Example |
|----------|-----------|----------|----------|---------|
| CSharpInput | C# Input File | 0 | Yes | C:\\code.cs |
| AsmOutput | X86 Assembly Output File | 1 | No | C:\\out.asm |
| ILOutput | IL Output File | 2 | No | C:\\out.il |
| CSharpOutput | Lowered C# Output File | 3 | No | C:\\out.cs |

The `Position` property in the attribute determines where in the argument list this parameter is expected to appear.

Sources: [src/PowerUp.Watcher/Console/CSharpWatcherOptions.cs:3-16](). [src/PowerUp.Watcher/Console/FSharpWatcherOptions.cs:3-16](). [src/PowerUp.Watcher/Console/GoWatcherOptions.cs:3-10](). [src/PowerUp.Watcher/Console/RustWatcherOptions.cs:3-10]().

## Command Parsing and Execution

When the `Evaluate` method is called with command-line arguments, the following process occurs:

1. If no arguments are provided, an error message and help text are displayed
2. The arguments are parsed into a list of `Command` objects using `ParseArguments`
3. For each command:
   - The corresponding registered command is found
   - Required arguments are validated
   - If valid, the command delegate is invoked with the stored values

The `ParseArguments` method is particularly important:

```mermaid
flowchart TD
    A["ParseArguments(args)"] --> B["Create empty commands list"]
    B --> C["Set command = null"]
    C --> D["Loop through args"]
    
    subgraph "Parse Loop"
        D --> E{"arg starts with '-'?"}
        E -->|Yes| F["Create new Command"]
        F --> G["Set command.Name = arg.Substring(1)"]
        G --> H["Add command to list"]
        E -->|No| I{"command != null?"}
        I -->|Yes| J["Add arg to command.Arguments"]
        I -->|No| K["Break loop"]
    end
    
    D -->|End of args| L["Return commands list"]
```

This allows PowerUp to support multiple commands in a single invocation, such as:
```
-cs C:\code.cs C:\out.asm C:\out.il -go C:\code.go C:\out.asm
```

Which would create two separate commands: one for the C# watcher and one for the Go watcher.

Sources: [src/PowerUp.Watcher/Console/ConsoleParser.cs:114-155](). [src/PowerUp.Watcher/Console/ConsoleParser.cs:21-78]().

## Error Handling and Help Display

When command processing fails (either due to missing arguments or validation failures), the system provides helpful error messages and command usage information.

The `PrintHelp` method displays information about all registered commands, including:
- The command name
- Required and optional parameters
- Example usage

This helps users understand how to correctly format their commands and what parameters are expected.

Sources: [src/PowerUp.Watcher/Console/ConsoleParser.cs:80-103]().

## Complete Command Processing Cycle

The following diagram illustrates the complete cycle of command processing from registration to execution:

```mermaid
stateDiagram-v2
    [*] --> CommandRegistration
    
    state CommandRegistration {
        [*] --> RegisterCommands
        RegisterCommands --> ExtractAttributes
        ExtractAttributes --> StoreCommands
        StoreCommands --> [*]
    }
    
    CommandRegistration --> WaitForInput
    
    state CommandExecution {
        [*] --> ParseArguments
        ParseArguments --> FindCommands
        FindCommands --> ValidateArguments
        ValidateArguments --> ExecuteDelegate
        ExecuteDelegate --> [*]
    }
    
    WaitForInput --> CommandExecution: User provides arguments
    CommandExecution --> DisplayResults
    
    state DisplayResults {
        [*] --> Success
        [*] --> Error
        Success --> [*]
        Error --> DisplayHelp
        DisplayHelp --> [*]
    }
    
    DisplayResults --> WaitForInput: Ready for next command
```

Sources: [src/PowerUp.Watcher/Console/ConsoleParser.cs:17-196]().

---

# Page: Language Support

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Watcher/Program.cs](src/PowerUp.Watcher/Program.cs)
- [src/PowerUp.Watcher/appsettings.json](src/PowerUp.Watcher/appsettings.json)

</details>



## Overview

PowerUp provides comprehensive support for multiple programming languages, allowing developers to analyze, decompile, and disassemble code across different language ecosystems. This page documents the language-specific features and capabilities available in PowerUp's watcher system.

For information about specific language implementation details, see [C# Support](#3.1), [F# Support](#3.2), [Go Support](#3.3), [Rust Support](#3.4), and [C++ Support](#3.5). For details on the underlying architecture, see [Architecture](#2).

Sources: [README.md:6-14](), [Program.cs:33-57]()

## Supported Languages

PowerUp currently supports the following programming languages:

| Language | Command Flag | Intermediate Format | Native Format | Interactive Execution |
|----------|-------------|---------------------|---------------|------------------------|
| C#       | `-cs`       | IL                  | x86 Assembly  | Yes                    |
| F#       | `-fs`       | IL                  | x86 Assembly  | No                     |
| Go       | `-go`       | IR                  | x86 Assembly  | No                     |
| Rust     | `-rs`       | LLVM IR             | x86 Assembly  | No                     |
| C++ (Clang) | `-cpp`   | LLVM IR             | x86 Assembly  | No                     |

Each language is supported through a dedicated watcher implementation that handles the language-specific compilation and decompilation processes.

Sources: [README.md:10-14](), [Program.cs:34-57]()

## Language Support Architecture

The following diagram illustrates how language support is implemented in PowerUp:

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLI["PowerUp.Watcher CLI"]
        Parser["ConsoleParser"]
        CLI -->|"pass args"| Parser
    end

    subgraph "Language Watchers"
        CSharpW["CSharpWatcher"]
        FSharpW["FSharpWatcher"]
        GOW["GOWatcher"]
        RustW["RustWatcher"]
        CppW["CppWatcher"]
        
        Parser -->|"-cs args"| CSharpW
        Parser -->|"-fs args"| FSharpW
        Parser -->|"-go args"| GOW
        Parser -->|"-rs args"| RustW
        Parser -->|"-cpp args"| CppW
    end

    subgraph "Configuration"
        Config["appsettings.json"]
        
        CSharpW -->|"reads"| Config
        FSharpW -->|"reads"| Config
        GOW -->|"reads"| Config
        RustW -->|"reads"| Config
        CppW -->|"reads"| Config
    end

    subgraph "External Compilers"
        CSharpC["Roslyn Compiler"]
        FSharpC["FSharp Compiler"]
        GOC["Go Compiler"]
        RustC["Rust Compiler"]
        CppC["Clang Compiler"]
        
        CSharpW -->|"invokes"| CSharpC
        FSharpW -->|"invokes"| FSharpC
        GOW -->|"invokes"| GOC
        RustW -->|"invokes"| RustC
        CppW -->|"invokes"| CppC
    end

    subgraph "Output Processing"
        IL["IL Output"]
        ASM["Assembly Output"]
        IR["IR Output"]
        
        CSharpC -->|"generates"| IL
        CSharpC -->|"generates"| ASM
        FSharpC -->|"generates"| IL
        FSharpC -->|"generates"| ASM
        GOC -->|"generates"| IR
        RustC -->|"generates"| ASM
        CppC -->|"generates"| ASM
    end
```

Sources: [Program.cs:34-57](), [README.md:18-22]()

## Language-Specific Compilation and Output Flow

The following diagram shows the compilation and decompilation process for each supported language:

```mermaid
graph LR
    subgraph "C# Processing Pipeline"
        CSource["C# Source File"]
        CWatcher["CSharpWatcher"]
        CCompiler["C# Compiler (Roslyn)"]
        CAssembly[".NET Assembly"]
        CDecompiler["JITDecompiler"]
        CASM["x86 Assembly Output"]
        CIL["IL Output"]
        CSource -->|"monitored by"| CWatcher
        CWatcher -->|"compiles with"| CCompiler
        CCompiler -->|"produces"| CAssembly
        CAssembly -->|"decompiled by"| CDecompiler
        CDecompiler -->|"generates"| CASM
        CAssembly -->|"decompiled to"| CIL
    end
    
    subgraph "F# Processing Pipeline"
        FSource["F# Source File"]
        FWatcher["FSharpWatcher"]
        FCompiler["F# Compiler (fsc.dll)"]
        FAssembly[".NET Assembly"]
        FDecompiler["JITDecompiler"]
        FASM["x86 Assembly Output"]
        FIL["IL Output"]
        FSource -->|"monitored by"| FWatcher
        FWatcher -->|"compiles with"| FCompiler
        FCompiler -->|"produces"| FAssembly
        FAssembly -->|"decompiled by"| FDecompiler
        FDecompiler -->|"generates"| FASM
        FAssembly -->|"decompiled to"| FIL
    end
    
    subgraph "Go Processing Pipeline"
        GSource["Go Source File"]
        GWatcher["GOWatcher"]
        GCompiler["Go Compiler"]
        GIR["Go IR"]
        GASM["Assembly Output"]
        GSource -->|"monitored by"| GWatcher
        GWatcher -->|"compiles with"| GCompiler
        GCompiler -->|"produces"| GIR
        GIR -->|"formatted as"| GASM
    end
    
    subgraph "Rust Processing Pipeline"
        RSource["Rust Source File"]
        RWatcher["RustWatcher"]
        RCompiler["Rust Compiler"]
        RLLVM["LLVM IR"]
        RASM["Assembly Output"]
        RSource -->|"monitored by"| RWatcher
        RWatcher -->|"compiles with"| RCompiler
        RCompiler -->|"produces"| RLLVM
        RLLVM -->|"lowered to"| RASM
    end
    
    subgraph "C++ Processing Pipeline"
        CppSource["C++ Source File"]
        CppWatcher["CppWatcher"]
        CppCompiler["Clang Compiler"]
        CppLLVM["LLVM IR"]
        CppASM["Assembly Output"]
        CppSource -->|"monitored by"| CppWatcher
        CppWatcher -->|"compiles with"| CppCompiler
        CppCompiler -->|"produces"| CppLLVM
        CppLLVM -->|"lowered to"| CppASM
    end
```

Sources: [README.md:37-120](), [Program.cs:34-57]()

## Language-Specific Features

### C# Support

C# is the most feature-rich language supported by PowerUp, offering:

- JIT compilation and disassembly
- IL decompilation
- Running code interactively
- Benchmarking
- Class and struct layout visualization
- Attribute-based control of compilation and output
- Method diffing

C# supports both attribute-based and comment-based directives:

```
[Bench]       - Benchmark a method (no input arguments required)
[Run]         - Run a method (no input arguments required)
[ShowGuides]  - Enable jump guides in ASM outputs
[ShowASMDocs] - Enable ASM code documentation
[ShortAddr]   - Use short address lines in output ASM code
```

Comment directives for C#:

```
//up:showCode         - Show source code mapping
//up:showGuides       - Enable jump guides
//up:showASMDocs      - Enable ASM documentation
//up:simpleNames      - Simplify compiler-generated names
//up:relativeAddr     - Start instruction addresses from zero
//up:diff source={X}, target={Y} - Create side-by-side diff
```

Sources: [README.md:37-68]()

### F# Support

F# support includes:

- JIT compilation and disassembly
- IL decompilation
- Most features of C# except for running and benchmarking code

F# supports comment-based directives that are similar to C#:

```
//up:showCode         - Show source code mapping
//up:showGuides       - Enable jump guides
//up:showASMDocs      - Enable ASM documentation
//up:simpleNames      - Simplify compiler-generated names
//up:relativeAddr     - Start instruction addresses from zero
//up:diff source={X}, target={Y} - Create side-by-side diff
```

Sources: [README.md:70-87]()

### Go Support

Go support includes:

- Compilation to Go-specific IR
- Disassembly visualization
- Jump guides and documentation

Go's IR is described as being almost a 1-to-1 mapping to assembly, making it useful for performance analysis even without full x86 disassembly.

Comment directives for Go:

```
//up:showGuides       - Enable jump guides
//up:showASMDocs      - Enable ASM documentation
//up:showCode         - Show source code mapping
//up:diff source={X}, target={Y} - Create side-by-side diff
```

Sources: [README.md:89-103]()

### Rust Support

Rust support includes:

- Compilation to LLVM IR
- Disassembly to x86 assembly
- Optimization level control

As a LLVM-based language, Rust supports compiler flags like optimization levels and source code maps.

Comment directives for Rust:

```
//up:showGuides       - Enable jump guides
//up:showASMDocs      - Enable ASM documentation
//up:optimization level = {X} - Set compilation optimization level
//up:showCode         - Show source code mapping
//up:diff source={X}, target={Y} - Create side-by-side diff
```

Sources: [README.md:105-120]()

### C++ Support

C++ (via Clang) support includes:

- Compilation to LLVM IR
- Disassembly to x86 assembly
- Similar visualization features to other languages

C++ support is implemented through the `CppWatcher` class that interfaces with the Clang compiler.

Sources: [Program.cs:54-57]()

## Configuration

PowerUp uses an `appsettings.json` configuration file to specify compiler paths for each supported language. The default configuration includes:

```json
{
  "DotNetCoreDirPathNet3":    "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\3.*",
  "DotNetCoreDirPathNet5":    "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\5.*",
  "DotNetCoreDirPathNet6":    "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\6.*",
  "DotNetCoreDirPathNet7":    "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\7.*",
  "DotNetCoreDirPathDefault": "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\6.*",
  "FSharpCompilerPath":       "C:\\Program Files\\dotnet\\sdk\\6.*\\FSharp\\fsc.dll",
  "GOCompilerPath":           "C:\\Program Files\\Go\\bin",
  "RustCompilerPath":         "C:\\Users\\badam\\.cargo\\bin",
  "CppCompilerPath":          "C:\\Program Files\\LLVM\\bin" 
}
```

The configuration supports wildcards (`*`) to automatically find the appropriate compiler version. PowerUp's `TryAugmentConfiguration` method augments these wildcards to find the correct directories at runtime.

Sources: [appsettings.json:1-16](), [Program.cs:123-146]()

## Using Language Support in PowerUp

To use PowerUp with a specific language, you need to provide the appropriate command-line flag and input/output files:

```
.\PowerUp.Watcher.exe -rs D:\01_BA\PowerUp\_code.rs D:\01_BA\PowerUp\_outRust.asm
```

You can also run multiple compilers simultaneously:

```
.\PowerUp.Watcher.exe -rs D:\01_BA\PowerUp\_code.rs D:\01_BA\PowerUp\_outRust.asm -go D:\01_BA\PowerUp\_code.go D:\01_BA\PowerUp\_outGO.asm -cs D:\01_BA\PowerUp\_code.cs D:\01_BA\PowerUp\_out6.asm D:\01_BA\PowerUp\_out6.il
```

The command-line arguments are processed by a console parser that routes the commands to the appropriate language watcher based on the flag provided.

```mermaid
graph TD
    subgraph "Command Processing Flow"
        Input["Command Line Input"]
        Args["Parsed Arguments"]
        Flags["Language Flags (-cs, -fs, -go, -rs, -cpp)"]
        Handlers["Appropriate Language Handlers"]
        Execution["Language-Specific Execution"]
        
        Input -->|"parsed by Program.Main"| Args
        Args -->|"identified as"| Flags
        Flags -->|"routed to"| Handlers
        Handlers -->|"execute"| Execution
    end
    
    subgraph "Argument Structure per Language"
        CSArgs["C# Arguments:
        -cs inputFile.cs asmOutput.asm [ilOutput.il] [csOutput.cs]"]
        FSArgs["F# Arguments:
        -fs inputFile.fs asmOutput.asm [ilOutput.il] [csOutput.cs]"]
        GOArgs["Go Arguments:
        -go inputFile.go asmOutput.asm"]
        RSArgs["Rust Arguments:
        -rs inputFile.rs asmOutput.asm"]
        CPPArgs["C++ Arguments:
        -cpp inputFile.cpp asmOutput.asm"]
    end
```

Sources: [README.md:24-32](), [Program.cs:59-61]()

## Feature Comparison

The following table summarizes the features available across different languages in PowerUp:

| Feature | C# | F# | Go | Rust | C++ |
|---------|----|----|----|----|-----|
| JIT Disassembly | ✓ | ✓ | - | - | - |
| IL/IR Output | ✓ | ✓ | ✓ | ✓ | ✓ |
| X86 Assembly | ✓ | ✓ | - | ✓ | ✓ |
| Interactive Execution | ✓ | - | - | - | - |
| Benchmarking | ✓ | - | - | - | - |
| Class/Struct Layout | ✓ | - | - | - | - |
| Jump Guides | ✓ | ✓ | ✓ | ✓ | ✓ |
| ASM Documentation | ✓ | ✓ | ✓ | ✓ | ✓ |
| Source Code Mapping | ✓ | ✓ | ✓ | ✓ | ✓ |
| Method Diffing | ✓ | ✓ | ✓ | ✓ | ✓ |
| Optimization Control | - | - | - | ✓ | - |

Sources: [README.md:37-120]()

## Integration with Watcher System

The language support in PowerUp is built on top of the Watcher system, which monitors source code files for changes and triggers the appropriate compilation and decompilation processes.

```mermaid
graph LR
    subgraph "Watcher System"
        WF["WatchFile Method"]
        FS["FileSystemWatcher"]
        CC["Compilation Context"]
        
        WF -->|"initializes"| FS
        FS -->|"detects changes"| CC
    end
    
    subgraph "Language-Specific Logic"
        CW["CSharpWatcher"]
        FW["FSharpWatcher"]
        GW["GOWatcher"]
        RW["RustWatcher"]
        CPW["CppWatcher"]
        
        CW -->|"implements"| WF
        FW -->|"implements"| WF
        GW -->|"implements"| WF
        RW -->|"implements"| WF
        CPW -->|"implements"| WF
    end
    
    subgraph "Output Generation"
        ASM["Assembly Output"]
        IL["IL Output"]
        IR["IR Output"]
        
        CC -->|"produces"| ASM
        CC -->|"produces"| IL
        CC -->|"produces"| IR
    end
```

Each language watcher implements language-specific logic for processing source code files and generating the appropriate output formats.

Sources: [Program.cs:34-57](), [README.md:16-18]()

## Summary

PowerUp provides a unified interface for working with multiple programming languages, allowing developers to analyze and understand code across different language ecosystems. Each supported language has its own dedicated watcher implementation that handles the language-specific compilation and decompilation processes.

The language support system is designed to be extensible, with a consistent interface for each language while accommodating language-specific features and capabilities. This architecture allows PowerUp to provide a consistent user experience across all supported languages while leveraging the unique features of each language ecosystem.

Sources: [README.md:6-14](), [Program.cs:33-57]()

---

# Page: C# Support

# C# Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Core/Compilation/CSharpCodeCompiler.cs](src/PowerUp.Core/Compilation/CSharpCodeCompiler.cs)
- [src/PowerUp.Tests/CSharpWatcherTests.cs](src/PowerUp.Tests/CSharpWatcherTests.cs)
- [src/PowerUp.Watcher/CSharpWatcher.cs](src/PowerUp.Watcher/CSharpWatcher.cs)

</details>



This document details the C# language support in PowerUp, explaining how the system processes, compiles, decompiles, and analyzes C# code. C# is the most feature-rich language supported by PowerUp, offering capabilities beyond what's available for other languages. For information about other language support, see [Language Support](#3).

## Overview of C# Support

The C# watcher in PowerUp provides real-time monitoring of C# source files, compiling them on change and producing assembly code, IL code, and decompiled C# code outputs. The C# support includes unique features such as:

- JIT compilation and decompilation
- Memory layout analysis for classes and structs
- Runtime code execution capabilities
- Benchmarking support
- Custom attributes for controlling compilation behavior
- PGO (Profile-Guided Optimization) support

```mermaid
flowchart TB
    subgraph "C# Processing Pipeline"
        CSharpFile["C# Source File"] --> CSharpWatcher
        CSharpWatcher --> Compiler["C# Code Compiler"]
        Compiler --> CodeRewriter["Code Rewriter"]
        CodeRewriter --> Assembly["Assembly"]
        Assembly --> |"Decompilation"| JITDecompiler["JIT Decompiler"]
        Assembly --> |"Decompilation"| ILDecompiler["IL Decompiler"]
        Assembly --> |"Decompilation"| CSharpDecompiler["C# Decompiler"]
        JITDecompiler --> ASMOutput["ASM Output"]
        ILDecompiler --> ILOutput["IL Output"]
        CSharpDecompiler --> CSOutput["C# Output"]
        
        ClassLayout["Layout Analysis"] -.-> Assembly
        ClassLayout -.-> TypeLayoutOutput["Type Layout Output"]
    end
```

Sources: [src/PowerUp.Watcher/CSharpWatcher.cs:187-293](), [src/PowerUp.Watcher/CSharpWatcher.cs:711-732]()

## CSharpWatcher Implementation

The `CSharpWatcher` class is the central component for C# support, responsible for monitoring files, compiling code, and producing various outputs.

```mermaid
classDiagram
    class CSharpWatcher {
        -IConfigurationRoot _configuration
        -CSharpCodeCompiler _compiler
        -ILCompiler _iLCompiler
        -bool _unsafeUseTieredCompilation
        -bool _isPGO
        +InitializeCsharpCompiler()
        +WatchFile(string, string, string, string)
        +DecompileToASM(string)
        +DecompileToIL(string)
        +ToAsmString(DecompilationUnit)
        +ToILString(DecompilationUnit)
    }
    
    class DecompilationUnit {
        +DecompiledMethod[] DecompiledMethods
        +TypeLayout[] TypeLayouts
        +CompilationOptions Options
        +ILToken[] ILTokens
        +string OutputSourceCode
    }
    
    class CSharpCodeCompiler {
        +string DotNetCoreDirPath
        +LanguageVersion LanguageVersion
        +Compile(string, CompilationOptions)
    }
    
    CSharpWatcher --> CSharpCodeCompiler: Uses
    CSharpWatcher --> DecompilationUnit: Produces
```

Sources: [src/PowerUp.Watcher/CSharpWatcher.cs:36-44](), [src/PowerUp.Core/Compilation/CSharpCodeCompiler.cs:20-33]()

### File Watching Process

The `WatchFile` method sets up a continuous monitoring process that:

1. Initializes the watcher with file paths
2. Sets up a monitoring loop that checks for file changes
3. Decompiles the code when changes are detected
4. Writes outputs to the specified files

This process happens in a background task, allowing for real-time feedback as users modify their C# source files.

Sources: [src/PowerUp.Watcher/CSharpWatcher.cs:187-293]()

## C# Compilation Process

### Initialization and .NET Version Detection

The C# watcher automatically detects the .NET runtime version and initializes the appropriate compiler settings. It supports multiple .NET versions including 3.x, 5.x, 6.x, 7.x, and 8.x, adapting language features accordingly.

```mermaid
flowchart TD
    Init["Initialize Compiler"] --> CheckVersion["Check Environment.Version.Major"]
    CheckVersion --> |"== 3"| Net3["Use .NET 3 Compiler Path"]
    CheckVersion --> |"== 5"| Net5["Use .NET 5 Compiler Path"]
    CheckVersion --> |"== 6"| Net6["Use .NET 6 Compiler Path\nLanguageVersion.CSharp9"]
    CheckVersion --> |"== 7"| Net7["Use .NET 7 Compiler Path\nLanguageVersion.CSharp10"]
    CheckVersion --> |"== 8"| Net8["Use .NET 8 Compiler Path\nLanguageVersion.CSharp12"]
    CheckVersion --> |"other"| NetDefault["Use Default Compiler Path"]
    
    Net3 --> CreateCompiler["Create CSharpCodeCompiler"]
    Net5 --> CreateCompiler
    Net6 --> CreateCompiler
    Net7 --> CreateCompiler
    Net8 --> CreateCompiler
    NetDefault --> CreateCompiler
```

Sources: [src/PowerUp.Watcher/CSharpWatcher.cs:159-185]()

### Code Compilation

The compilation process involves:

1. Code rewriting with `CodeRewriter` to support additional features
2. Roslyn compilation to generate assembly and PDB files
3. Output of metadata and diagnostic information

Table of Compilation Process Steps:

| Step | Description | Key Classes |
|------|-------------|------------|
| 1. Input | Parse C# source code and comment directives | `CSharpWatcher`, `WatcherUtils` |
| 2. Rewriting | Transform code to support attributes and special features | `CodeRewriter` |
| 3. Compilation | Use Roslyn to compile to assembly | `CSharpCodeCompiler` |
| 4. Decompilation | Process assembly for ASM, IL, and C# outputs | `JitCodeDecompiler`, `ILDecompiler` |
| 5. Output | Format and write results to output files | `AssemblyWriter`, `ILWriter` |

Sources: [src/PowerUp.Core/Compilation/CSharpCodeCompiler.cs:34-62](), [src/PowerUp.Watcher/CSharpWatcher.cs:734-869]()

## Decompilation Outputs

### Assembly (ASM) Output

The ASM output provides detailed assembly code with features like:

- Jump guides for visualizing control flow
- Assembly documentation inline with the code
- Source code mapping to original C# lines
- Relative addressing options
- Method signature information

```mermaid
flowchart LR
    DecompileToASM["DecompileToASM()"] --> Compile["Compile C# Code"]
    Compile --> |"Success"| LoadAssembly["Load Assembly"]
    LoadAssembly --> ExtractMethods["Extract Method Information"]
    ExtractMethods --> FormatASM["Format Assembly Code"]
    FormatASM --> |"Uses"| AssemblyWriter["AssemblyWriter"]
    AssemblyWriter --> |"Formats"| ASMOutput["ASM String Output"]
    
    subgraph "ASM Formatting Features"
        JumpGuides["Jump Guides"]
        Documentation["ASM Documentation"]
        SourceMapping["Source Code Mapping"]
        RelativeAddressing["Relative Addressing"]
    end
    
    AssemblyWriter --> JumpGuides
    AssemblyWriter --> Documentation
    AssemblyWriter --> SourceMapping
    AssemblyWriter --> RelativeAddressing
```

Sources: [src/PowerUp.Watcher/CSharpWatcher.cs:487-696](), [src/PowerUp.Watcher/CSharpWatcher.cs:734-864]()

### Intermediate Language (IL) Output

PowerUp can also produce IL code output, showing the intermediate representation generated by the C# compiler. This allows developers to understand how C# constructs are translated into IL instructions.

Sources: [src/PowerUp.Watcher/CSharpWatcher.cs:295-315](), [src/PowerUp.Watcher/CSharpWatcher.cs:352-355]()

## Memory Layout Analysis

C# support includes detailed memory layout analysis for types, showing:

- Field offsets and sizes
- Metadata information
- Memory padding statistics
- Visual representation of type layouts

```mermaid
flowchart TD
    TypeLayout["Type Layout Analysis"] --> ClassLayout["Class Layout"]
    TypeLayout --> StructLayout["Struct Layout"]
    
    ClassLayout --> |"Includes"| Metadata["Metadata Section"]
    ClassLayout --> |"Includes"| Fields["Fields Section"]
    ClassLayout --> |"Calculates"| Size["Total Size"]
    ClassLayout --> |"Calculates"| Padding["Padding Size"]
    
    StructLayout --> |"Includes"| StructFields["Fields Section"]
    StructLayout --> |"Calculates"| StructSize["Total Size"]
    StructLayout --> |"Calculates"| StructPadding["Padding Size"]
```

The layout visualization presents fields with their offsets, sizes, and types in a structured format, making it easy to understand memory organization.

Sources: [src/PowerUp.Watcher/CSharpWatcher.cs:356-485]()

## Special Features

### Custom Attributes and Directives

C# support includes several custom attributes and comment directives that control compilation and output:

| Attribute/Directive | Description | Example |
|--------------------|-------------|---------|
| `[Bench]` | Benchmarks method execution | `[Bench] void TestMethod() { ... }` |
| `[Run]` | Executes the method at runtime | `[Run] void Main() { ... }` |
| `[JIT]` | Controls JIT compilation for generic types | `[JIT(typeof(int))] class Generic<T> { ... }` |
| `[ShowGuides]` | Enables jump guides in ASM output | `[ShowGuides] void Method() { ... }` |
| `[ShowASMDocs]` | Shows assembly documentation | `[ShowASMDocs] void Method() { ... }` |
| `//up:showCode` | Shows source code maps | `//up:showCode` |
| `//up:diff` | Creates side-by-side method diff | `//up:diff source=Method1, target=Method2` |

Sources: [src/PowerUp.Core/Compilation/CSharpCodeCompiler.cs:68-193](), [README.md:47-65]()

### PGO and Tiered Compilation Support

C# support detects and adapts to .NET environment settings, including:

- Profile-guided optimization (PGO)
- Tiered compilation
- QuickJIT for loops
- Other .NET runtime optimization flags

The watcher checks environment variables and adjusts its behavior based on the detected configuration.

Sources: [src/PowerUp.Watcher/CSharpWatcher.cs:98-147]()

## C# Watcher Usage Example

To use the C# watcher, you specify input and output files on the command line:

```
.\PowerUp.Watcher.exe -cs path\to\input.cs path\to\output.asm path\to\output.il path\to\output.cs
```

The watcher will monitor `input.cs` for changes and automatically update the output files with assembly code, IL code, and lowered C# code respectively.

Sources: [README.md:21-32]()

## Integration with Other Components

The C# support integrates with other PowerUp components:

```mermaid
flowchart TB
    CSharpWatcher --> |"Uses"| ConsoleParser["ConsoleParser"]
    CSharpWatcher --> |"Uses"| CodeRewriter["CodeRewriter"]
    CSharpWatcher --> |"Uses"| JITDecompiler["JITDecompiler"]
    CSharpWatcher --> |"Uses"| ILCompiler["ILCompiler"]
    CSharpWatcher --> |"Outputs via"| AssemblyWriter["AssemblyWriter"]
    CSharpWatcher --> |"Outputs via"| ILWriter["ILWriter"]
    
    subgraph "Configuration"
        ConfigRoot["IConfigurationRoot"]
        CompOpts["CompilationOptions"]
    end
    
    CSharpWatcher --> ConfigRoot
    CSharpWatcher --> CompOpts
```

The C# support in PowerUp is the most comprehensive language implementation in the system, serving as the foundation for many of its advanced features.

Sources: [src/PowerUp.Watcher/CSharpWatcher.cs:36-44](), [src/PowerUp.Tests/CSharpWatcherTests.cs:10-173]()

---

# Page: F# Support

# F# Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Core/Decompilation/Attributes/JITAttribute.cs](src/PowerUp.Core/Decompilation/Attributes/JITAttribute.cs)
- [src/PowerUp.Watcher/CodeFlow.cs](src/PowerUp.Watcher/CodeFlow.cs)
- [src/PowerUp.Watcher/FSharpWatcher.cs](src/PowerUp.Watcher/FSharpWatcher.cs)

</details>



## Overview

This page documents the F# language support in the PowerUp tool, which enables real-time compilation, decompilation, and disassembly of F# code. The F# watcher monitors F# source files for changes, compiles them using the F# compiler, and then disassembles the compiled code to produce assembly (ASM) and intermediate language (IL) outputs.

For information about other language support in PowerUp, see [Language Support](#3) or the specific pages for [C# Support](#3.1), [Go Support](#3.3), [Rust Support](#3.4), and [C++ Support](#3.5).

Sources: [README.md:70-87]()

## Architecture

The F# support in PowerUp is implemented through the `FSharpWatcher` class, which follows the same pattern as other language watchers in the system. This class is responsible for monitoring F# source files, compiling them with the F# compiler, and then decompiling the resulting assemblies to produce different output formats.

```mermaid
graph TD
    subgraph "PowerUp System"
        CLI["Command Line Interface"]
        ConsoleParser["Console Parser"]
        
        subgraph "Watchers"
            FSharpWatcher["FSharpWatcher"]
            CSharpWatcher["CSharpWatcher"]
            OtherWatchers["Other Language Watchers"]
        end
        
        subgraph "Core Components"
            JITDecomp["JIT Decompiler"]
            ILDecomp["IL Decompiler"]
            CodeWriter["Assembly Writer"]
            CSharpDecomp["C# Decompiler"]
        end
    end
    
    CLI --> ConsoleParser
    ConsoleParser --> FSharpWatcher
    FSharpWatcher --> JITDecomp
    FSharpWatcher --> ILDecomp
    FSharpWatcher --> CodeWriter
    FSharpWatcher --> CSharpDecomp
    FSharpWatcher -->|"Executes"| FSCompiler["F# Compiler (External)"]
```

Sources: [src/PowerUp.Watcher/FSharpWatcher.cs:35-128]()

## F# Processing Pipeline

The F# watcher implements a specialized pipeline for processing F# code, which includes several distinct stages from source code monitoring to output generation.

```mermaid
flowchart LR
    SourceFile["F# Source File"] --> |"Change Detection"| FSharpWatcher
    FSharpWatcher --> |"Executes"| FSCompiler["F# Compiler"]
    FSCompiler --> |"Produces"| Assembly["Assembly (.dll)"]
    FSCompiler --> |"Produces"| PDB["Debug Info (.pdb)"]
    
    Assembly --> DecompileToASM["DecompileToASM"]
    PDB --> DecompileToASM
    
    DecompileToASM --> |"Creates"| Unit["DecompilationUnit"]
    
    subgraph "Outputs"
        Unit --> |"ToAsmString"| ASMOutput["Assembly Output"]
        Unit --> |"ToILString"| ILOutput["IL Output"]
        Unit --> FSharpOutput["F# Output*"]
    end
    
    subgraph "Note"
        note["*Currently outputs C# code\nas F# decompilation is not fully implemented"]
    end
```

Sources: [src/PowerUp.Watcher/FSharpWatcher.cs:128-240](), [src/PowerUp.Watcher/FSharpWatcher.cs:597-777]()

## FSharpWatcher Class Structure

The `FSharpWatcher` class contains several key methods for handling the F# compilation and decompilation process.

```mermaid
classDiagram
    class FSharpWatcher {
        -IConfigurationRoot _configuration
        -string _pathToCompiler
        -ILCompiler _iLCompiler
        -bool _unsafeUseTieredCompilation
        -bool _isPGO
        +FSharpWatcher(IConfigurationRoot, bool)
        -Initialize(string, string, string, string)
        +WatchFile(string, string, string, string) Task
        -WriteCompilerVersion(StringBuilder, DecompilationUnit)
        -WriteIfNotNullOrEmpty(string, string)
        +ToILString(DecompilationUnit) string
        -ToLayout(TypeLayout[]) string
        +ToAsmString(DecompilationUnit) string
        -ComputeDocumentationOffsetBasedOnTrimmedMean(double, List~string~) int
        -IsDocumentationAutoLayout(int) bool
        +DecompileToASM(string, string) DecompilationUnit
        -AddMethodsToGlobalList(DecompiledMethod[], List~DecompiledMethod~)
    }
```

Sources: [src/PowerUp.Watcher/FSharpWatcher.cs:35-789]()

## Features and Capabilities

The F# watcher supports many of the same features available in the C# watcher, with some limitations. The table below outlines the key capabilities of the F# watcher:

| Feature | Supported | Description |
|---------|-----------|-------------|
| Live File Watching | ✓ | Monitors F# source files for changes and automatically recompiles |
| Assembly Decompilation | ✓ | Disassembles compiled code into assembly instructions |
| IL Decompilation | ✓ | Extracts and formats Intermediate Language code |
| Source Maps | ✓ | Maps assembly instructions back to source code |
| Jump Guides | ✓ | Visualizes jump paths in assembly code |
| ASM Documentation | ✓ | Adds documentation to assembly instructions |
| Type Layout Analysis | ✓ | Shows memory layout of types |
| Code Diffing | ✓ | Side-by-side comparison of methods |
| Running Code | ✗ | Cannot execute F# code directly (unlike C# watcher) |
| Benchmarking | ✗ | Cannot benchmark F# code performance (unlike C# watcher) |

Sources: [README.md:70-87](), [src/PowerUp.Watcher/FSharpWatcher.cs:597-777]()

## Compilation Process

The F# watcher uses the F# compiler (`fsc.dll`) to compile F# source code to .NET assemblies. The compilation process is configured with optimization flags and debugging information enabled to produce high-quality assembly output.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Watcher as "FSharpWatcher"
    participant Compiler as "F# Compiler"
    participant Decompiler as "Decompilers"
    participant Output as "Output Files"
    
    User->>Watcher: Edit F# source file
    Watcher->>Watcher: Detect file change
    Watcher->>Compiler: Execute compiler command
    Note right of Compiler: dotnet fsc.dll -a file.fs --optimize+ --debug:portable
    Compiler-->>Watcher: Compiled assembly (.dll + .pdb)
    
    alt Compilation Successful
        Watcher->>Decompiler: DecompileToASM
        Decompiler->>Watcher: DecompilationUnit
        Watcher->>Watcher: Convert to output formats
        Watcher->>Output: Write ASM, IL, and source outputs
    else Compilation Failed
        Watcher->>Output: Write error messages
    end
```

Sources: [src/PowerUp.Watcher/FSharpWatcher.cs:128-240]()

## Command Line Usage

To use the F# watcher, you run the PowerUp.Watcher.exe executable with the `-fs` command and specify the input and output files:

```
.\PowerUp.Watcher.exe -fs D:\Path\To\Input.fs D:\Path\To\Output.asm D:\Path\To\Output.il D:\Path\To\Output.fs
```

The watcher requires four parameters:
1. Path to the F# source file to monitor
2. Path to the output assembly file
3. Path to the output IL file (optional, can be omitted)
4. Path to the output source file (optional, can be omitted)

Sources: [src/PowerUp.Watcher/FSharpWatcher.cs:128-133]()

## Comment Directives

F# support includes several comment directives that can be used to control the compilation and output formatting. These directives are added as comments in the F# source code and are recognized by the PowerUp watcher.

| Directive | Description |
|-----------|-------------|
| `//up:showCode` | Shows source code maps that link assembly instructions to source code |
| `//up:showGuides` | Enables jump guides in the ASM outputs |
| `//up:showASMDocs` | Turns on ASM code documentation |
| `//up:showASMDocs offset = {X \| auto}` | Controls the position of ASM documentation |
| `//up:simpleNames` | Simplifies compiler-generated names |
| `//up:relativeAddr` | Makes all instruction addresses start from zero |
| `//up:diff source={X}, target={Y}` | Creates a side-by-side diff of specified methods |

Example F# code with directives:

```fsharp
//up:showGuides
//up:showASMDocs
//up:showCode

let add x y = x + y
```

Sources: [README.md:76-87]()

## Internal Implementation Details

### Decompilation Process

The `DecompileToASM` method is the core of the F# watcher's functionality. It performs the following steps:

1. Loads the compiled assembly into a collectible assembly load context
2. Processes all types in the assembly (F# creates multiple types per module)
3. Decompiles the IL code back to C# (not F# yet)
4. Extracts assembly instructions, type layouts, and IL tokens
5. Analyzes method calls for inline tracing

The decompilation produces a `DecompilationUnit` containing all the extracted information, which is then formatted into various outputs.

Sources: [src/PowerUp.Watcher/FSharpWatcher.cs:597-777]()

### Output Formatting

The F# watcher generates three types of output:

1. **Assembly Output**: Disassembled machine code instructions with optional documentation, jump guides, and source maps
2. **IL Output**: Intermediate Language instructions representing the compiled code
3. **Source Output**: Currently decompiled as C# rather than F# due to limitations in the decompilation tooling

The `ToAsmString`, `ToILString`, and `ToLayout` methods handle the formatting of these outputs.

Sources: [src/PowerUp.Watcher/FSharpWatcher.cs:254-596]()

## Limitations and Future Work

While the F# watcher provides substantial functionality, it has some limitations compared to the C# watcher:

1. **No Running or Benchmarking**: Unlike the C# watcher, the F# watcher cannot execute code directly or perform benchmarking
2. **C# Decompilation**: The source code output is currently decompiled to C# instead of F#
3. **PGO Support**: Profile-Guided Optimization support is detected but not fully utilized in the same way as the C# watcher
4. **Attribute Support**: The F# watcher primarily relies on comment directives rather than custom attributes (though it does detect certain JIT attributes)

Future improvements could include:
- Adding direct code execution and benchmarking capability
- Implementing proper F# decompilation instead of C#
- Enhancing PGO and tiered compilation support
- Adding support for F#-specific language features and optimization analysis

Sources: [src/PowerUp.Watcher/FSharpWatcher.cs:71-122](), [README.md:70-75]()

---

# Page: Go Support

# Go Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Watcher/GOWatcher.cs](src/PowerUp.Watcher/GOWatcher.cs)

</details>



This document describes the Go language support in PowerUp, focusing on how the system monitors, compiles, and processes Go source code to produce readable assembly output. For information about other supported languages, see [Language Support](#3).

## 1. Overview

PowerUp supports Go through its watcher system, which monitors Go source files for changes, compiles them using the Go compiler, and processes the resulting intermediate representation (IR) code. Unlike C# or other .NET languages, Go code is not disassembled to x86 assembly but instead uses Go-specific IR, which is almost a 1-to-1 mapping to assembly instructions. This makes it useful for performance analysis.

The Go support in PowerUp provides enhanced visualization of Go IR code with features such as jump guides, assembly documentation, and source code mapping.

Sources: [README.md:89-103](), [src/PowerUp.Watcher/GOWatcher.cs:33-34]()

## 2. Architecture

The Go support in PowerUp is implemented through the `GOWatcher` class, which is responsible for monitoring Go source files, interfacing with the Go compiler, and processing the resulting IR code.

### 2.1 Go Watcher System

```mermaid
flowchart TD
    subgraph "PowerUp.Watcher"
        GOWatcher["GOWatcher"] --> Initialize["Initialize()"]
        GOWatcher --> WatchFile["WatchFile()"]
        GOWatcher --> ToAsmString["ToAsmString()"]
        GOWatcher --> ParseASM["ParseASM()"]
        WatchFile --> ProcessCommandOptions["WatcherUtils.ProcessCommandOptions()"]
        WatchFile --> StartCompilerProcess["WatcherUtils.StartCompilerProcess()"]
    end
    
    User(["User"]) --> SourceFile["Go Source File (.go)"]
    SourceFile --> |"Changes detected"| WatchFile
    WatchFile --> GoCompiler["Go Compiler (go.exe tool compile -S)"]
    GoCompiler --> TempAsmFile["Temporary ASM File"]
    TempAsmFile --> ParseASM
    ParseASM --> DecompilationUnit["DecompilationUnit"]
    DecompilationUnit --> ToAsmString
    ToAsmString --> OutputAsmFile["Formatted ASM Output"]
```

Sources: [src/PowerUp.Watcher/GOWatcher.cs:33-151]()

### 2.2 Integration with PowerUp System

```mermaid
flowchart LR
    subgraph "PowerUp System"
        ConsoleParser["ConsoleParser"] --> |"-go command"| GOWatcher
        Configuration["IConfigurationRoot"] --> GOWatcher
    end
    
    GOWatcher --> |"Uses"| AssemblyWriter["AssemblyWriter"]
    GOWatcher --> |"Uses"| AsmCodeFlowAnalyser["AsmCodeFlowAnalyser"]
    GOWatcher --> |"Uses"| JumpGuideDetector["JumpGuideDetector"]
    
    GOWatcher --> |"Outputs"| DecompiledMethod["DecompiledMethod[]"]
    DecompiledMethod --> |"Contains"| AssemblyInstruction["AssemblyInstruction[]"]
    
    ExternalGoCompiler["External Go Compiler"] --> GOWatcher
```

Sources: [src/PowerUp.Watcher/GOWatcher.cs:65-96]()

## 3. Setting Up Go Support

To use Go support in PowerUp, you need to have the Go compiler installed on your system and properly configured in PowerUp.

### 3.1 Configuration

The path to the Go compiler is specified in the PowerUp configuration file. The `GOWatcher` reads this path during initialization:

```
_pathToCompiler = _configuration["GOCompilerPath"];
```

Sources: [src/PowerUp.Watcher/GOWatcher.cs:84]()

### 3.2 Command Line Usage

To monitor a Go file with PowerUp, use the `-go` command-line argument followed by the input Go file and the output assembly file:

```
.\PowerUp.Watcher.exe -go D:\path\to\source.go D:\path\to\output.asm
```

You can also run multiple watchers simultaneously, including Go and other languages:

```
.\PowerUp.Watcher.exe -go D:\path\to\source.go D:\path\to\output.asm -cs D:\path\to\source.cs D:\path\to\output.asm
```

Sources: [README.md:25-32]()

## 4. Go Code Processing

PowerUp uses the Go compiler's built-in tools to generate intermediate representation code, which it then parses and formats.

### 4.1 Compilation Process

When a Go file is modified, PowerUp executes the Go compiler with the following command:

```
go tool compile -S <input_file> > <temporary_output_file>
```

This generates the Go IR code, which PowerUp then parses and processes to create formatted assembly output.

Sources: [src/PowerUp.Watcher/GOWatcher.cs:102-104]()

### 4.2 IR Parsing

```mermaid
flowchart TD
    subgraph "IR Parsing Process"
        ParseASM["ParseASM()"] --> |"Split into lines"| ProcessLines["Process lines"]
        ProcessLines --> |"For each line"| LineCheck["Check line type"]
        LineCheck --> |"TEXT instruction"| NewMethod["Create new DecompiledMethod"]
        LineCheck --> |"Regular instruction"| ParseInstruction["ParseInstruction()"]
        
        ParseInstruction --> |"If has source line"| AddSourceCodeInst["Add source code instruction"]
        ParseInstruction --> AddInstruction["Add assembly instruction"]
    end
    
    subgraph "Instruction Parsing"
        TokenizeLine["Tokenize line"] --> ExtractAddress["Extract address"]
        ExtractAddress --> FindInstruction["Find instruction name"]
        FindInstruction --> ProcessArguments["Process arguments"]
        ProcessArguments --> |"For jump instructions"| SetRefAddress["Set reference address"]
    end
```

The `ParseASM` method processes Go IR code by:
1. Splitting the assembly output into lines
2. Identifying method declarations (TEXT instructions)
3. Parsing each instruction line to extract:
   - Addresses
   - Instruction names
   - Arguments
   - Source code line references

Sources: [src/PowerUp.Watcher/GOWatcher.cs:416-531](), [src/PowerUp.Watcher/GOWatcher.cs:534-660]()

## 5. Output Formatting

PowerUp enhances the readability of Go IR code through various formatting features.

### 5.1 Assembly Documentation

The `AppendDocumentation` method adds human-readable comments to Go assembly instructions. For example:

| Instruction Type | Documentation Format |
|-----------------|----------------------|
| MOVQ | `# rhs = lhs` |
| LEAQ | `# rhs = lhs` |
| INCQ | `# lhs++` |
| ADDQ | `# rhs += lhs` |
| SUBQ | `# rhs -= lhs` |
| XORL | `# lhs = 0` or `# lhs ^= rhs` |
| RET | `# return` |
| CMPQ | `# if(rhs operator lhs)` |
| Jump Instructions | `# goto address` |

This documentation makes it easier to understand what each assembly instruction is doing.

Sources: [src/PowerUp.Watcher/GOWatcher.cs:243-358]()

### 5.2 Jump Guides

PowerUp can visualize jump instructions in Go assembly using jump guides. This helps to see control flow structures such as loops and conditionals in the assembly code.

Sources: [src/PowerUp.Watcher/GOWatcher.cs:389-414]()

### 5.3 Source Code Mapping

When enabled, PowerUp displays the original Go source code line alongside the corresponding assembly instructions, making it easier to correlate code with its compiled form.

Sources: [src/PowerUp.Watcher/GOWatcher.cs:498-511]()

## 6. Customization with Comment Directives

PowerUp supports several comment directives that allow you to customize the assembly output for Go files:

| Directive | Description |
|-----------|-------------|
| `//up:showGuides` | Enables jump guides in the assembly output |
| `//up:showASMDocs` | Turns on assembly code documentation |
| `//up:showASMDocs offset = {X \| auto}` | Enables documentation with custom offset |
| `//up:showCode` | Shows source code maps with assembly instructions |
| `//up:diff source={X}, target={Y}` | Creates a side-by-side diff of specified methods |

These directives should be added as comments in your Go source code file.

Sources: [README.md:97-103]()

## 7. Internal Implementation Details

### 7.1 Jump Instruction Detection

The `GOWatcher` class maintains a list of jump instruction mnemonics to identify jump instructions in the Go IR code:

```mermaid
classDiagram
    class GOWatcher {
        -string[] jumpInstructions
        +GOWatcher(IConfigurationRoot)
        +WatchFile(string, string)
        -ParseASM(string, string)
        -ParseInstruction(string, out int)
        -AppendDocumentation(StringBuilder, DecompiledMethod, AssemblyInstruction, CompilationOptions)
        -SetOperatorForASMDocs(AssemblyInstruction)
    }
```

Jump instructions are used to:
1. Detect control flow structures
2. Generate jump guides
3. Add documentation for jump targets

Sources: [src/PowerUp.Watcher/GOWatcher.cs:35-61](), [src/PowerUp.Watcher/GOWatcher.cs:629-634]()

### 7.2 Tokenization Process

PowerUp uses the `XConsoleTokenizer` class to parse Go assembly instructions, breaking them down into tokens that can be processed individually:

```
Address0 Address1 ( PathToFile ) Instruction Arg1, ArgX
```

This tokenization allows PowerUp to extract key information from each instruction line, including the instruction's address, name, arguments, and source code line references.

Sources: [src/PowerUp.Watcher/GOWatcher.cs:537-547]()

## 8. Limitations

Unlike the C# support in PowerUp, Go support:
- Does not include running or benchmarking code
- Works with Go IR rather than x86 assembly directly
- Relies on the external Go compiler being properly installed and configured

Sources: [README.md:89-91]()

---

# Page: Rust Support

# Rust Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Watcher/RustWatcher.cs](src/PowerUp.Watcher/RustWatcher.cs)

</details>



## Purpose and Scope

This document details the Rust language support in PowerUp, focusing on how PowerUp monitors Rust source files, compiles them to assembly, parses the assembly output, and formats it for improved readability. Rust support in PowerUp leverages the LLVM-based Rust compiler to generate assembly code that can be analyzed for performance and optimization insights.

Sources: [README.md:104-120](), [src/PowerUp.Watcher/RustWatcher.cs:1-22]()

## Architecture

The Rust support in PowerUp is implemented through the `RustWatcher` class, which monitors Rust source files, handles compilation through the external Rust compiler (`rustc`), and processes the assembly output.

### Rust Watcher System Overview

```mermaid
flowchart TD
    subgraph "PowerUp.Watcher"
        ConsoleParser["ConsoleParser"] --> RustWatcher["RustWatcher"]
        RustWatcher --> Initialize["Initialize()"]
        RustWatcher --> WatchFile["WatchFile()"]
        RustWatcher --> ToAsmString["ToAsmString()"]
        RustWatcher --> ParseASM["ParseASM()"]
    end
    
    subgraph "External Components"
        RustCompiler["rustc.exe"]
        SourceFile["Rust Source File"]
        AsmOutput["Assembly Output File"]
    end
    
    RustWatcher -- "Monitors" --> SourceFile
    RustWatcher -- "Invokes" --> RustCompiler
    RustCompiler -- "Produces" --> TempAsmFile["Temporary ASM File"]
    ParseASM -- "Reads" --> TempAsmFile
    ToAsmString -- "Writes" --> AsmOutput
    
    subgraph "Core Components"
        AssemblyWriter["AssemblyWriter"]
        AsmCodeFlowAnalyser["AsmCodeFlowAnalyser"]
        JumpGuideDetector["JumpGuideDetector"]
        WatcherUtils["WatcherUtils"]
    end
    
    ToAsmString -- "Uses" --> AssemblyWriter
    AssemblyWriter -- "Uses" --> AsmCodeFlowAnalyser
    ToAsmString -- "Uses" --> JumpGuideDetector
    WatchFile -- "Uses" --> WatcherUtils
```

Sources: [src/PowerUp.Watcher/RustWatcher.cs:14-124]()

### Compilation and Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant PowerUp as PowerUp CLI
    participant RustWatcher
    participant WatcherUtils
    participant rustc as Rust Compiler
    participant ASM as Assembly Parser
    participant Writer as Assembly Writer
    
    User->>PowerUp: Execute with -rs flag
    PowerUp->>RustWatcher: Create RustWatcher
    RustWatcher->>RustWatcher: Initialize()
    
    loop Every 500ms
        RustWatcher->>RustWatcher: Check file changes
        alt File Changed
            RustWatcher->>WatcherUtils: Process command options
            RustWatcher->>rustc: Compile Rust code
            rustc-->>RustWatcher: Raw assembly output
            
            alt Compilation Success
                RustWatcher->>ASM: ParseASM()
                ASM-->>RustWatcher: Structured assembly data
                RustWatcher->>Writer: Format assembly with enhancements
                Writer-->>RustWatcher: Formatted assembly
                RustWatcher->>User: Write to output file
            else Compilation Error
                RustWatcher->>User: Write error to output file
            end
        end
    end
```

Sources: [src/PowerUp.Watcher/RustWatcher.cs:49-124]()

## Key Components

### RustWatcher Class

The `RustWatcher` class is the central component for Rust support, responsible for:

1. File monitoring
2. Compiler invocation
3. Assembly parsing
4. Output formatting

The class needs a configuration object that specifies the path to the Rust compiler.

Sources: [src/PowerUp.Watcher/RustWatcher.cs:14-22]()

### Initialization Process

The `Initialize` method prepares the watcher by:

1. Validating input and output file paths
2. Retrieving the Rust compiler path from configuration
3. Ensuring all required components exist

```
RustWatcher.Initialize(string inputFile, string outAsmFile)
┌─ Logs initialization information
├─ Validates input and output files exist
├─ Retrieves Rust compiler path from configuration
└─ Validates compiler directory exists
```

Sources: [src/PowerUp.Watcher/RustWatcher.cs:23-47]()

### File Watching Loop

The `WatchFile` method monitors a Rust source file for changes and triggers the compilation process when changes are detected. It operates in an infinite loop with a 500ms delay between checks.

Key steps in the watch loop:
1. Check if the file has been modified
2. Read the source code
3. Process command options from source code comments
4. Invoke the Rust compiler with appropriate options
5. Parse the generated assembly
6. Format the assembly with enhancements
7. Write the output to the specified file

Sources: [src/PowerUp.Watcher/RustWatcher.cs:49-124]()

## Assembly Processing

### Parsing Rust Assembly

The `ParseASM` method is responsible for converting the raw assembly output from the Rust compiler into a structured representation. This is particularly complex with Rust due to:

1. Name mangling that obfuscates function names
2. Complex function metadata
3. Label-based jumps instead of address-based jumps

The parsing process involves:
- Identifying function boundaries
- Extracting function names from mangled identifiers
- Parsing instructions and arguments
- Handling source mapping information (`.cv_loc` directives)
- Building a jump table for labels

```mermaid
flowchart TD
    subgraph "Assembly Parsing Process"
        Parse["ParseASM()"] --> ReadLines["Read ASM lines"]
        ReadLines --> ProcessLines["Process each line"]
        
        subgraph "Line Processing"
            ProcessLines --> CheckFunc["Check if line starts function"]
            ProcessLines --> CheckEmpty["Check if line is empty"]
            ProcessLines --> CheckSourceMap["Check if line is source map"]
            ProcessLines --> ParseInst["Parse as instruction"]
            
            CheckFunc --> ExtractName["Extract method name"]
            ExtractName --> CreateMethod["Create DecompiledMethod"]
            
            CheckEmpty --> FinishMethod["Finish current method"]
            
            CheckSourceMap --> ExtractLineNum["Extract source line number"]
            ExtractLineNum --> CreateCodeInst["Create code instruction"]
            
            ParseInst --> CreateInst["Create assembly instruction"]
            CreateInst --> CheckLabel["Check if instruction is label"]
            CheckLabel --> AddToLabels["Add to labels dictionary"]
        end
        
        ProcessLines --> SetJumps["Set jumps based on labels"]
    end
```

Sources: [src/PowerUp.Watcher/RustWatcher.cs:221-354]()

### Function Name Extraction

Rust produces heavily mangled function names that encode namespace, type, and function information. The `ParseMethodHeader` method extracts the human-readable function name from these mangled identifiers:

```
Example Rust mangled name: _ZN5_code5test217h8b07b3430a90b6d8E

Format: ZN[X]{filename}[FUNCTION_LEN]{functionname}[ID]
```

The function extracts the original function name by:
1. Finding the filename in the mangled string
2. Calculating where the function name starts
3. Extracting characters until non-alphanumeric/punctuation is encountered

Sources: [src/PowerUp.Watcher/RustWatcher.cs:454-490]()

### Assembly Output Formatting

The `ToAsmString` method formats the parsed assembly into a user-friendly representation with enhancements like:

1. Method signatures
2. Jump guides for visualizing control flow
3. Assembly instruction documentation
4. Source code mapping
5. Adjusted address display
6. Side-by-side diff view for method comparisons

The resulting assembly is formatted for easy reading with Visual Studio Code's assembly syntax highlighting.

Sources: [src/PowerUp.Watcher/RustWatcher.cs:126-219]()

## Features and Customization

### Command Line Usage

To monitor a Rust file, use the `-rs` flag with input and output file paths:

```
.\PowerUp.Watcher.exe -rs D:\path\to\code.rs D:\path\to\output.asm
```

PowerUp can monitor multiple files and languages simultaneously:

```
.\PowerUp.Watcher.exe -rs D:\path\to\code.rs D:\path\to\rust_output.asm -cs D:\path\to\code.cs D:\path\to\cs_output.asm
```

Sources: [README.md:25-32]()

### Source Code Directives

Rust support includes special comment directives that control compilation and output formatting:

| Directive | Description |
|-----------|-------------|
| `//up:showGuides` | Enable jump guides in assembly output |
| `//up:showASMDocs` | Enable assembly instruction documentation |
| `//up:showASMDocs offset = {X\|auto}` | Set documentation offset position |
| `//up:optimization level = {X}` | Set compiler optimization level (-C opt-level) |
| `//up:showCode` | Show source code maps linking assembly to source |
| `//up:diff source={X}, target={Y}` | Create side-by-side diff of methods |

These directives are parsed by the `WatcherUtils.ProcessCommandOptions` method and control the compilation and formatting process.

Sources: [README.md:112-120](), [src/PowerUp.Watcher/RustWatcher.cs:74-78]()

### Compiler Options

The default compilation command includes several Rust-specific options:

```
rustc.exe {inputFile} -o {tmpAsmFile} -C debuginfo=1 --emit asm --crate-type rlib -Cllvm-args=--x86-asm-syntax=intel
```

These options instruct the Rust compiler to:
1. Include debug information
2. Emit assembly code
3. Use the Intel syntax for x86 assembly
4. Compile as a Rust library crate

Additional optimization flags can be added via the `//up:optimization level = {X}` directive.

Sources: [src/PowerUp.Watcher/RustWatcher.cs:54-56](), [src/PowerUp.Watcher/RustWatcher.cs:77-78]()

## Implementation Details

### Source Code Mapping

The Rust compiler can include source mapping information in the assembly output through `.cv_loc` directives. These directives map assembly instructions to source code lines with the format:

```
.cv_loc 0 1 16 0
```

Where the parameters represent:
1. Function ID
2. File ID
3. Line number in source file
4. Position in source file

PowerUp extracts the line number and inserts the corresponding source code as a special instruction in the output to help visualize the relationship between source and assembly.

Sources: [src/PowerUp.Watcher/RustWatcher.cs:285-326](), [src/PowerUp.Watcher/RustWatcher.cs:356-378]()

### Jump Analysis

To enhance assembly readability, PowerUp analyzes jumps between instructions:

1. During parsing, instructions with jump mnemonics are marked with `JumpDirection.Label`
2. When method parsing is complete, `SetJumpsBasedOnLabels` resolves each jump by looking up its target label in a dictionary
3. The `JumpGuideDetector.PopulateGuides` method analyzes jumps to create visual guides in the output

Sources: [src/PowerUp.Watcher/RustWatcher.cs:380-396](), [src/PowerUp.Watcher/RustWatcher.cs:433-444](), [src/PowerUp.Watcher/RustWatcher.cs:157]()

### Error Handling

The watcher handles errors during compilation and parsing by:

1. Capturing compiler error messages and passing them to the output file
2. Using a try-catch block around the entire watching loop to capture and report exceptions
3. Detecting compilation errors by looking for "error" in the compiler output

This ensures users receive meaningful feedback when issues occur during the Rust compilation or assembly parsing process.

Sources: [src/PowerUp.Watcher/RustWatcher.cs:84-91](), [src/PowerUp.Watcher/RustWatcher.cs:111-118]()

## Related Pages

- For an overview of all supported languages, see [Language Support](#3)
- For information about C# support, see [C# Support](#3.1)
- For Go language support details, see [Go Support](#3.3)
- For general information about assembly output formatting, see [Assembly Output](#4.3)

---

# Page: C++ Support

# C++ Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PowerUp.Core/Console/XConsole.cs](src/PowerUp.Core/Console/XConsole.cs)
- [src/PowerUp.Watcher/Console/CppWatcherOptions.cs](src/PowerUp.Watcher/Console/CppWatcherOptions.cs)
- [src/PowerUp.Watcher/CppWatcher.cs](src/PowerUp.Watcher/CppWatcher.cs)

</details>



This page documents the C++ support functionality in PowerUp, which enables real-time monitoring and decompilation of C++ code into assembly language. For information about other language support in PowerUp, see [Language Support](#3).

## Overview

PowerUp provides support for C++ code analysis through the `CppWatcher` component, which monitors C++ source files, compiles them using Clang, and displays the resulting assembly code with enhanced formatting, documentation, and visualization features. This allows developers to see in real-time how their C++ code translates to assembly instructions.

Sources: [src/PowerUp.Watcher/CppWatcher.cs:21-21]()

## Architecture and Workflow

The C++ support in PowerUp follows a file-watching pattern similar to other language watchers in the system, but uses external compilation through Clang rather than the .NET runtime compilation used for C# and F#.

### Component Diagram

```mermaid
graph TD
    subgraph "C++ Support Components"
        CppWatcher["CppWatcher"]
        CppWatcherOptions["CppWatcherOptions"]
        ClangCompiler["External Clang Compiler"]
        DecompilationUnit["DecompilationUnit"]
        AssemblyWriter["AssemblyWriter"]
        WatcherUtils["WatcherUtils"]
    end

    CppWatcher -->|"uses"| CppWatcherOptions
    CppWatcher -->|"invokes"| ClangCompiler
    CppWatcher -->|"creates"| DecompilationUnit
    CppWatcher -->|"uses"| AssemblyWriter
    CppWatcher -->|"uses"| WatcherUtils

    InputFile["C++ Source File"] -->|"monitored by"| CppWatcher
    CppWatcher -->|"produces"| OutputFile["Assembly Output File"]
```

Sources: [src/PowerUp.Watcher/CppWatcher.cs:21-50](), [src/PowerUp.Watcher/Console/CppWatcherOptions.cs:3-10]()

### Workflow Process

```mermaid
sequenceDiagram
    participant User
    participant CppWatcher
    participant Clang as "Clang Compiler"
    participant Parser as "ASM Parser"
    participant Formatter as "ASM Formatter"
    
    User->>CppWatcher: Initialize with input/output files
    activate CppWatcher
    CppWatcher->>CppWatcher: Set up file watching
    
    loop File Watching Loop
        CppWatcher->>CppWatcher: Detect file changes
        CppWatcher->>CppWatcher: Read source code
        CppWatcher->>CppWatcher: Process command options
        CppWatcher->>Clang: Compile C++ to assembly
        Clang-->>CppWatcher: Return assembly output
        
        alt Compilation Error
            CppWatcher->>User: Write error to output file
        else Compilation Success
            CppWatcher->>Parser: Parse assembly output
            Parser-->>CppWatcher: Return DecompiledMethod array
            CppWatcher->>Formatter: Format assembly with enhancements
            Formatter-->>CppWatcher: Return formatted assembly
            CppWatcher->>User: Write to output file
        end
    end
    deactivate CppWatcher
```

Sources: [src/PowerUp.Watcher/CppWatcher.cs:56-130]()

## Implementation Details

### Initialization

When the `CppWatcher` is instantiated, it requires a configuration object to specify the path to the Clang compiler. During initialization, it performs several validation checks:

1. Verifies the existence of input and output files
2. Retrieves the compiler path from configuration
3. Validates the compiler directory existence
4. Outputs warnings for any missing components

Sources: [src/PowerUp.Watcher/CppWatcher.cs:30-54]()

### File Watching and Compilation

The `WatchFile` method establishes a continuous monitoring loop that:

1. Detects changes in the specified C++ source file
2. Reads the updated code
3. Processes any embedded command options (like optimization levels)
4. Constructs and executes a Clang command to compile the C++ to assembly
5. Captures and handles any compilation errors

The Clang command used for compilation includes several important flags:

```
clang.exe -g -o [output_file] -mllvm --x86-asm-syntax=intel -S -fcolor-diagnostics -fno-crash-diagnostics [input_file] [-O{level}]
```

This command generates Intel syntax assembly output and includes debug information.

Sources: [src/PowerUp.Watcher/CppWatcher.cs:56-130](), [src/PowerUp.Watcher/CppWatcher.cs:60-62]()

### Assembly Parsing

Once compilation succeeds, the `ParseASM` method processes the raw assembly output to create structured `DecompiledMethod` objects. This involves:

1. Identifying function boundaries in the assembly
2. Parsing function names from mangled C++ symbols
3. Extracting source code line mapping information (from `.cv_loc` directives)
4. Converting assembly instructions into structured `AssemblyInstruction` objects
5. Identifying and resolving jump labels for visualization

The parser has specific handling for:
- Function declarations (starting with `.globl`)
- Debug value directives (starting with `#DEBUG_VALUE:`)
- Source mapping information (starting with `.cv_loc`)
- Jump instructions and their targets

Sources: [src/PowerUp.Watcher/CppWatcher.cs:229-528]()

### Output Formatting

The final step converts the parsed assembly into a formatted string representation using the `ToAsmString` method. This applies several enhancements:

1. Method signature and documentation
2. Jump guides for visualizing control flow
3. Address formatting (with optional shortening)
4. Argument highlighting and documentation
5. Source code mapping (showing original C++ lines)
6. Assembly instruction documentation

The formatting is handled by an `AssemblyWriter` instance, which applies consistent styling and layout.

Sources: [src/PowerUp.Watcher/CppWatcher.cs:132-227]()

## C++ Specific Features

### C++ Function Name Parsing

C++ function names in assembly appear in mangled form. The `CppWatcher` includes specialized parsing to extract readable function names:

```mermaid
graph LR
    MangledName[".globl ?name@@YAHH@Z"]
    -->|"Parse"| ExtractedName["Function: name"]
```

The parser identifies the pattern `?{function name}@@[ID]` and extracts just the function name portion.

Sources: [src/PowerUp.Watcher/CppWatcher.cs:506-528]()

### Source Mapping

The C++ watcher includes support for source mapping through the `.cv_loc` directives in the assembly output. These directives include:

1. Function ID
2. File ID
3. Line number in source file
4. Position in source file

The watcher extracts this information to include the original C++ source code lines alongside the assembly output, providing context for the assembly instructions.

Sources: [src/PowerUp.Watcher/CppWatcher.cs:328-378](), [src/PowerUp.Watcher/CppWatcher.cs:408-430]()

### Register Mapping

The watcher tracks register mappings found in `#DEBUG_VALUE:` directives, which associate variable names with registers. This enhances the readability of the assembly by showing when register values change.

Sources: [src/PowerUp.Watcher/CppWatcher.cs:296-327]()

## Configuration and Usage

### Command Line Options

The `CppWatcherOptions` class defines the required parameters for C++ support:

| Parameter | Description | Required | Example |
|-----------|-------------|----------|---------|
| CppInput | Path to C++ source file | Yes | C:\code.cpp |
| AsmOutput | Path to assembly output file | No | C:\out.asm |

Sources: [src/PowerUp.Watcher/Console/CppWatcherOptions.cs:3-10]()

### Embedded Command Options

Users can customize compilation behavior by including special comments in their C++ source code. These are processed by `WatcherUtils.ProcessCommandOptions` and can affect:

- Optimization level (e.g., `-O1`, `-O2`, `-O3`)
- Visual formatting options
- Documentation display

The watcher appends the appropriate flags to the Clang command based on these options.

Sources: [src/PowerUp.Watcher/CppWatcher.cs:80-84]()

## Integration with PowerUp Architecture

The `CppWatcher` integrates with the broader PowerUp architecture through:

1. Using the `XConsole` for formatted output
2. Leveraging `WatcherUtils` for common watcher functionality
3. Creating `DecompilationUnit` objects for consistent processing
4. Using the `AssemblyWriter` for standardized assembly formatting

This ensures a consistent user experience across different language watchers.

Sources: [src/PowerUp.Watcher/CppWatcher.cs:104-112](), [src/PowerUp.Core/Console/XConsole.cs:16-204]()

## Limitations and Considerations

- The C++ support relies on an external Clang compiler installation, which must be properly configured
- Parsing C++ assembly is more challenging than managed languages due to name mangling and compiler-specific patterns
- Source mapping may not align perfectly with optimized code
- Function detection relies on specific patterns in the Clang assembly output

Sources: [src/PowerUp.Watcher/CppWatcher.cs:14-19](), [src/PowerUp.Watcher/CppWatcher.cs:229-235]()

## Relationship to Other Language Watchers

The C++ support follows a similar pattern to other language watchers in PowerUp, but with adaptations for the specific nature of C++ compilation:

```mermaid
graph TD
    subgraph "PowerUp Language Watchers"
        CSharpWatcher["CSharpWatcher"]
        FSharpWatcher["FSharpWatcher"]
        GOWatcher["GOWatcher"]
        RustWatcher["RustWatcher"]
        CppWatcher["CppWatcher"]
    end
    
    ConsoleParser["ConsoleParser"] --> CSharpWatcher
    ConsoleParser --> FSharpWatcher
    ConsoleParser --> GOWatcher
    ConsoleParser --> RustWatcher
    ConsoleParser --> CppWatcher
    
    subgraph "Compilation Approaches"
        ManagedCompilation["Managed (.NET) Compilation"]
        ExternalCompilation["External Compiler Invocation"]
    end
    
    CSharpWatcher --> ManagedCompilation
    FSharpWatcher --> ManagedCompilation
    GOWatcher --> ExternalCompilation
    RustWatcher --> ExternalCompilation
    CppWatcher --> ExternalCompilation
```

Unlike the C# and F# watchers which can use .NET's built-in compilation capabilities, the C++ watcher (along with Go and Rust watchers) must invoke an external compiler and parse the assembly output.

Sources: [src/PowerUp.Watcher/CppWatcher.cs:21-24]()

---

# Page: Decompilation System

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Core/Decompilation/DecompiledMethod.cs](src/PowerUp.Core/Decompilation/DecompiledMethod.cs)

</details>



## Overview

The PowerUp Decompilation System is a core component that transforms compiled code into human-readable formats for analysis and performance optimization. This system handles the conversion of compiled code from various languages into assembly language, Intermediate Language (IL), and lowered source code representations.

For information about language-specific support and customization options, see [Language Support](#3) and [Customization](#5).

```mermaid
graph TB
    subgraph "Decompilation System"
        DU["DecompilationUnit"]
        DM["DecompiledMethod"]
        AI["AssemblyInstruction"]
        IA["InstructionArg"]
        
        JD["JIT Decompilation"]
        ILP["IL Processing"]
        ASM["Assembly Output"]
        
        DU --> DM
        DM --> AI
        AI --> IA
        
        JD --> DU
        ILP --> DU
        JD & ILP --> ASM
    end
    
    subgraph "Input Sources"
        CS[".NET Assembly"]
        GO["GO IR"]
        RUST["Rust Assembly"]
        CPP["C++ Assembly"]
        FS["F# Assembly"]
    end
    
    subgraph "Output Formats"
        X86["x86 Assembly"]
        IL["IL Code"]
        SRC["Source Code"]
    end
    
    CS --> JD
    CS --> ILP
    GO & RUST & CPP & FS --> ASM
    
    ASM --> X86
    ILP --> IL
    JD & ILP --> SRC
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:1-189]()

## Decompilation Process

The PowerUp decompilation system processes compiled code through several stages, depending on the source language. For .NET languages (C#, F#), the system can process both Just-In-Time compiled code and Intermediate Language (IL). For other languages (GO, Rust, C++), the system primarily processes assembly output from their respective compilers.

```mermaid
flowchart TD
    subgraph "Input"
        DOTNET[".NET Assembly"]
        OTHER["Other Language\nCompiled Output"]
    end
    
    subgraph "Processing"
        JD["JIT Decompiler"]
        ILD["IL Decompiler"]
        AS["Assembly Parser"]
        
        DOTNET --> JD
        DOTNET --> ILD
        OTHER --> AS
    end
    
    subgraph "Data Model"
        DU["DecompilationUnit"]
        DM["DecompiledMethod[]"]
        TL["TypeLayout[]"]
        ILT["ILToken[]"]
        
        DU --- DM
        DU --- TL
        DU --- ILT
    end
    
    subgraph "Output"
        AW["AssemblyWriter"]
        ILW["ILWriter"]
        SDW["Source Decompiler Writer"]
        
        AW --> ASMOUT["Assembly Output"]
        ILW --> ILOUT["IL Output"]
        SDW --> SRCOUT["Source Output"]
    end
    
    JD --> DU
    ILD --> DU
    AS --> DU
    
    DU --> AW
    DU --> ILW
    DU --> SDW
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:10-28]()

## Core Data Model

The decompilation system uses a structured data model to represent decompiled code. The main components are:

| Class | Purpose |
|-------|---------|
| `DecompilationUnit` | Container for all decompiled data from a single compilation unit |
| `DecompiledMethod` | Representation of a single decompiled method with its instructions |
| `AssemblyInstruction` | Individual assembly instruction with opcodes, arguments, and metadata |
| `InstructionArg` | Arguments to assembly instructions with type information |
| `TypeLayout` | Representation of memory layout for types |
| `ILToken` | Tokens from IL decompilation |

### DecompilationUnit Class

The `DecompilationUnit` class serves as the container for all decompiled data:

```
DecompilationUnit
├── OutputSourceCode - Decompiled source code
├── InputSouceCode - Original source code used for compilation
├── Errors[] - Compilation or decompilation errors
├── DecompiledMethods[] - Collection of decompiled methods
├── TypeLayouts[] - Memory layouts for types
├── ILTokens[] - Tokens from IL decompilation
├── Messages[] - Informational messages
├── Options - Compilation options used
└── OutputLanguageVersion - Version information
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:10-28]()

### DecompiledMethod Class

The `DecompiledMethod` class extends `MethodSignature` and represents a decompiled method:

```
DecompiledMethod : MethodSignature
├── Instructions - List of assembly instructions
├── ILOffsetStart - Starting offset in IL
├── ILOffsetEnd - Ending offset in IL
├── IsVisible - Visibility flag
├── CodeSize - Size of the compiled code
├── CodeAddress - Memory address of the code
├── Messages - Method-specific messages
└── Calls - Methods called by this method
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:85-117]()

### AssemblyInstruction Class

The `AssemblyInstruction` class represents an individual assembly instruction:

```
AssemblyInstruction
├── OrdinalIndex - Sequential index in instruction stream
├── GuideBlocks - Guide blocks for visualization
├── RefAddress - Referenced address (for jumps)
├── Address - Instruction address
├── Instruction - Assembly instruction text
├── OpCode - Operation code
├── Arguments - Instruction arguments
├── jumpDirection - Direction of jump (if applicable)
├── JumpSize - Size of jump (if applicable)
├── JumpIndex - Index for jump visualization
└── Type - Instruction type (ASM, Code, RegMap)
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:119-155]()

## Decompilation Pipeline

The following diagram illustrates how code flows through the decompilation system:

```mermaid
sequenceDiagram
    participant SRC as "Source Code"
    participant COMP as "Compiler"
    participant BIN as "Compiled Binary"
    participant JD as "JIT Decompiler"
    participant ILD as "IL Decompiler"
    participant DU as "DecompilationUnit"
    participant ASM as "Assembly Writer"
    participant OUT as "Output"
    
    SRC->>COMP: Compile
    COMP->>BIN: Generate
    
    alt .NET Languages
        BIN->>JD: Decompile via JIT
        BIN->>ILD: Decompile IL
        JD->>DU: Populate methods
        ILD->>DU: Populate IL tokens
    else Other Languages
        BIN->>ASM: Parse assembly
        ASM->>DU: Populate methods
    end
    
    DU->>ASM: Format assembly
    ASM->>OUT: Write formatted output
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:1-189]()

## Features and Capabilities

The decompilation system provides several key features:

### 1. Assembly Code Decompilation

The system can decompile compiled code to x86 assembly, with visualization features including:

- Jump guides to visualize control flow
- Assembly documentation for instruction explanation
- Source code mapping to link assembly with source
- Short addresses for more readable output

### 2. IL Code Processing

For .NET languages, the system can process and format IL (Intermediate Language) code:

- Tokenization of IL code
- Formatting for readability
- Linking with source code

### 3. Type Layout Analysis

For .NET code, the system can analyze and display memory layouts of types:

- Field offsets and sizes
- Memory padding
- Alignment details

### 4. Differential Analysis

The system supports comparing different versions of compiled methods:

- Side-by-side comparison
- Highlighting of differences
- Performance impact analysis

## Visualization and Output Formatting

The decompilation system includes sophisticated formatting capabilities to make assembly and IL code more readable:

```mermaid
graph LR
    subgraph "Input"
        DU["DecompilationUnit"]
    end
    
    subgraph "Formatting Components"
        AW["AssemblyWriter"]
        ILW["ILWriter"]
        JG["Jump Guide Generator"]
        ASMD["ASM Documentation"]
        SCM["Source Code Mapper"]
    end
    
    subgraph "Visualization Features"
        JUMP["Jump Guides"]
        DOC["Instruction Documentation"]
        MAP["Source Code Mapping"]
        ADDR["Address Formatting"]
    end
    
    DU --> AW & ILW
    AW --> JG & ASMD & SCM
    
    JG --> JUMP
    ASMD --> DOC
    SCM --> MAP
    AW --> ADDR
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:119-155]()

## Usage and Integration

In the PowerUp architecture, the Decompilation System integrates with the language-specific Watchers:

```mermaid
graph TB
    subgraph "User Interface"
        CLI["Command Line Interface"]
    end
    
    subgraph "Language Watchers"
        CSW["CSharpWatcher"]
        FSW["FSharpWatcher"]
        GOW["GOWatcher"]
        RW["RustWatcher"]
        CPPW["CppWatcher"]
    end
    
    subgraph "Decompilation System"
        JD["JitCodeDecompiler"]
        ILD["ILDecompiler"]
        AW["AssemblyWriter"]
        ILW["ILWriter"]
    end
    
    CLI --> CSW & FSW & GOW & RW & CPPW
    
    CSW --> JD & ILD
    FSW --> JD & ILD
    GOW & RW & CPPW --> AW
    
    JD & ILD --> AW & ILW
```

Sources: [README.md:9-14]()

## Relationship with Other Systems

The Decompilation System acts as a bridge between the compilation systems and user-facing output:

```mermaid
graph TD
    subgraph "Input Systems"
        CS["C# Compilation"]
        FS["F# Compilation"]
        GO["GO Compilation"]
        RS["Rust Compilation"]
        CPP["C++ Compilation"]
        IL["IL Compilation"]
    end
    
    subgraph "Decompilation System"
        JD["JIT Decompilation"]
        ILP["IL Processing"]
        AP["Assembly Processing"]
    end
    
    subgraph "Output Systems"
        AW["Assembly Writer"]
        ILW["IL Writer"]
        XC["XConsole"]
    end
    
    CS --> JD & ILP
    FS --> JD & ILP
    GO & RS & CPP --> AP
    IL --> ILP
    
    JD & ILP & AP --> AW & ILW
    AW & ILW --> XC
```

For more detailed information about the JIT Decompilation process, see [JIT Decompilation](#4.1). For IL processing details, see [IL Processing](#4.2). For assembly output formatting, see [Assembly Output](#4.3).

Sources: [README.md:11-14](), [README.md:145-149]()

---

# Page: JIT Decompilation

# JIT Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PowerUp.Core/Decompilation/JITDecompiler.cs](src/PowerUp.Core/Decompilation/JITDecompiler.cs)
- [src/PowerUp.Core/Decompilation/JITExtensions.cs](src/PowerUp.Core/Decompilation/JITExtensions.cs)

</details>



## Purpose and Scope

This document details the JIT (Just-In-Time) Decompilation system in PowerUp, which extracts and displays native assembly code generated by the .NET JIT compiler. The system enables real-time analysis of how .NET code is translated to machine code, supporting both standard and tiered compilation modes. For information about IL processing, see [IL Processing](#4.2), and for assembly output formatting, see [Assembly Output](#4.3).

## Core Components

The JIT Decompilation system consists of two primary components that work together to extract and analyze native code:

```mermaid
classDiagram
    class JitCodeDecompiler {
        -ILMethodMap[] _codeMap
        +JitCodeDecompiler(ILMethodMap[] codeMap)
        +TypeLayout GetTypeLayoutFromHeap(Type type, object instance)
        +DecompiledMethod DecompileMethod(MethodInfo method)
        +(ulong, ulong, uint, ImmutableArray~ILToNativeMap~) GetMethodAddress(ClrRuntime runtime, MethodInfo method)
        +DecompiledMethod DecompileMethod(ulong codePtr, uint codeSize)
        +DecompiledMethod DecompileMethod(ClrRuntime runtime, ulong codePtr, uint codeSize, ImmutableArray~ILToNativeMap~ ilToNativeCodeMap, ulong handle)
    }
    
    class JitExtensions {
        <<static>>
        +TypeLayout ToLayout(Type typeInfo, bool private, object[] parameters)
        +DecompiledMethod[] ToAsm(Type typeInfo, ILMethodMap[] sourceCodeMap, bool private)
        +DecompiledMethod ToAsm(MethodInfo methodInfo, ILMethodMap[] sourceCodeMap)
        +(DecompiledMethod tier0, DecompiledMethod tier1) ToAsm(MethodInfo methodInfo, Action action)
        +void Print(DecompiledMethod method)
        +string Print(DecompiledMethod[] methods)
    }
    
    class DecompiledMethod {
        +List~AssemblyInstruction~ Instructions
        +string Name
        +string TypeName
        +string Return
        +string[] Arguments
        +ulong CodeAddress
        +uint CodeSize
    }
    
    class TypeLayout {
        +string Name
        +FieldLayout[] Fields
        +bool IsBoxed
        +ulong Size
        +ulong PaddingSize
        +bool IsValid
        +string Message
    }
    
    JitCodeDecompiler --> DecompiledMethod : produces
    JitCodeDecompiler --> TypeLayout : produces
    JitExtensions ..> JitCodeDecompiler : uses
    JitExtensions --> DecompiledMethod : returns
    JitExtensions --> TypeLayout : returns
```

Sources: [src/PowerUp.Core/Decompilation/JITDecompiler.cs:23-747](). [src/PowerUp.Core/Decompilation/JITExtensions.cs:13-333]()

### JitCodeDecompiler

The `JitCodeDecompiler` class is the core engine that performs the actual decompilation of JIT-compiled code. It:

1. Extracts native assembly code from .NET methods
2. Analyzes type layouts from heap memory
3. Provides mapping between IL code and native assembly instructions
4. Supports both standard and tiered JIT compilation

Sources: [src/PowerUp.Core/Decompilation/JITDecompiler.cs:23-33]()

### JitExtensions

The `JitExtensions` static class provides a convenient API surface for working with the decompiler, offering extension methods for:

1. Types (`Type.ToLayout()`, `Type.ToAsm()`)
2. Methods (`MethodInfo.ToAsm()`)
3. Formatted output (`DecompiledMethod.Print()`)

Sources: [src/PowerUp.Core/Decompilation/JITExtensions.cs:13-15]()

## Decompilation Process

The JIT decompilation process involves several steps to extract and decode the native assembly code:

```mermaid
flowchart TD
    subgraph "JIT Decompilation Process"
        A["PrepareMethod\n(Runtime JIT Compilation)"] --> B["GetMethodAddress\n(Extract Native Code Location)"]
        B --> C["Extract Native Code\nFrom Memory"]
        C --> D["Decode Assembly\nInstructions"]
        D --> E["Map IL Offsets\nTo Assembly"]
        E --> F["Generate Source\nCode Mapping"]
        F --> G["Format Output"]
    end
    
    subgraph "Tiered Compilation Support"
        H["Execute Method\nMultiple Times"] --> I["Check For\nCode Address Change"]
        I --> J["Extract Tier1\nOptimized Code"]
    end
    
    A -.-> H
```

Sources: [src/PowerUp.Core/Decompilation/JITDecompiler.cs:278-307](). [src/PowerUp.Core/Decompilation/JITExtensions.cs:261-265]()

### Method Decompilation

The method decompilation process begins by preparing the method using `RuntimeHelpers.PrepareMethod()` to ensure it's JIT-compiled. The decompiler then:

1. Locates the native code address using the CLR debugging APIs
2. Reads the binary code from memory
3. Decodes the binary into assembly instructions using the Iced library
4. Maps assembly instructions back to IL offsets when source code information is available

Key method: `DecompileMethod(MethodInfo method)` [src/PowerUp.Core/Decompilation/JITDecompiler.cs:278-313]()

### Type Layout Analysis

PowerUp can also analyze how types are laid out in memory:

```mermaid
flowchart TD
    A["Type.ToLayout()"] --> B["Create Instance\nOf Type"]
    B --> C["Pin Object\nIn Memory"]
    C --> D["GetTypeLayoutFromHeap()"]
    D --> E["Extract Field\nInformation"]
    E --> F["Calculate Field\nOffsets & Sizes"]
    F --> G["Identify Padding\n& Alignment"]
    G --> H["Return\nTypeLayout Object"]
    
    subgraph "Special Handling"
        I["Generic Types"] --> J["MakeGenericType\nBased on Attributes"]
        K["Types Without\nDefault Constructor"] --> L["Use Constructor\nAttribute or Guess Parameters"]
    end
    
    A -.-> I
    A -.-> K
```

Sources: [src/PowerUp.Core/Decompilation/JITDecompiler.cs:46-213](). [src/PowerUp.Core/Decompilation/JITExtensions.cs:15-65]()

The type layout analysis involves:

1. Creating an instance of the type in memory
2. Using CLR debugging APIs to inspect its memory layout
3. Determining field offsets, sizes, and padding
4. Handling special cases like boxed value types

This functionality is particularly useful for understanding memory optimization, padding/alignment issues, and struct layout.

## Tiered Compilation Support

PowerUp supports analyzing both Tier-0 (initial JIT compilation) and Tier-1 (optimized) code when .NET's tiered compilation is enabled:

| Tier | Description | How to Retrieve |
|------|-------------|----------------|
| Tier-0 | Initial compilation, prioritizes fast compilation over optimization | Default output of `MethodInfo.ToAsm()` |
| Tier-1 | Optimized code, generated after method has been executed multiple times | Use `MethodInfo.ToAsm(Action action)` overload |

The tiered compilation support works by:

1. First extracting the initial JIT-compiled code (Tier-0)
2. Executing the method repeatedly using the provided Action delegate
3. Checking if the code address has changed (indicating a Tier-1 compilation)
4. Decompiling both versions for comparison

Sources: [src/PowerUp.Core/Decompilation/JITExtensions.cs:276-305]()

## Source Code Integration

PowerUp can map assembly instructions back to the original source code when provided with IL-to-source mapping information:

```mermaid
flowchart TD
    A["IL-to-Native\nMapping"] --> B["IL-to-Source\nMapping"]
    B --> C["Assembly Instruction\nto Source Code"]
    
    D["Instruction Pointer"] --> E["Find Matching\nIL Offset"]
    E --> F["Locate Source\nCode Block"]
    F --> G["Generate Source\nCode Annotation"]
    G --> H["Create Underline\nGuide When Needed"]
```

Sources: [src/PowerUp.Core/Decompilation/JITDecompiler.cs:545-643]()

The source code integration:

1. Uses IL-to-native code maps from the CLR debugging APIs
2. Correlates these with user-provided source code maps
3. Generates source code annotations for assembly instructions
4. Creates visual underline guides to highlight specific code segments

## Usage Examples

### Decompiling a Method

To decompile a method into assembly code:

```csharp
// Get the assembly code for a method
MethodInfo method = typeof(MyClass).GetMethod("MyMethod");
DecompiledMethod decompiledMethod = method.ToAsm();
decompiledMethod.Print();
```

### Comparing Tiered Compilation

To compare Tier-0 and Tier-1 compiled versions of a method:

```csharp
MethodInfo method = typeof(MyClass).GetMethod("MyMethod");
var (tier0, tier1) = method.ToAsm(() => {
    // Execute method many times to trigger Tier-1 compilation
    MyClass instance = new MyClass();
    instance.MyMethod();
});

// Print both versions for comparison
tier0.Print();
tier1.Print();
```

### Analyzing Type Layout

To analyze how a type is laid out in memory:

```csharp
Type type = typeof(MyStruct);
TypeLayout layout = type.ToLayout();
// Examine field offsets, sizes, and padding
```

## Integration with PowerUp Architecture

The JIT Decompilation system integrates with other PowerUp components as follows:

```mermaid
flowchart TD
    subgraph "Language Watchers"
        CSharpWatcher
        FSharpWatcher
    end
    
    subgraph "Core Decompilation"
        JitCodeDecompiler
        JitExtensions
    end
    
    subgraph "Output Systems"
        AssemblyWriter["AssemblyWriter"]
        XConsole["XConsole"]
    end
    
    CSharpWatcher --> JitCodeDecompiler
    FSharpWatcher --> JitCodeDecompiler
    JitCodeDecompiler --> DecompiledMethod["DecompiledMethod"]
    JitCodeDecompiler --> TypeLayout["TypeLayout"]
    DecompiledMethod --> AssemblyWriter
    DecompiledMethod --> XConsole
    JitExtensions --> JitCodeDecompiler
```

Sources: [src/PowerUp.Core/Decompilation/JITDecompiler.cs:17-24](). [src/PowerUp.Core/Decompilation/JITExtensions.cs:11-14]()

The JIT Decompilation system serves as a bridge between language-specific watchers and output formatting systems, providing the core functionality for extracting and analyzing native code.

---

# Page: IL Processing

# IL Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLA.md](CLA.md)
- [src/PowerUp.Core/Compilation/IL/ILCompilationUnit.cs](src/PowerUp.Core/Compilation/IL/ILCompilationUnit.cs)
- [src/PowerUp.Core/Compilation/IL/ILCompiler.cs](src/PowerUp.Core/Compilation/IL/ILCompiler.cs)
- [src/PowerUp.Core/Compilation/IL/ILInst.cs](src/PowerUp.Core/Compilation/IL/ILInst.cs)
- [src/PowerUp.Core/Compilation/IL/ILMethodArg.cs](src/PowerUp.Core/Compilation/IL/ILMethodArg.cs)
- [src/PowerUp.Core/Compilation/IL/ILParseResult.cs](src/PowerUp.Core/Compilation/IL/ILParseResult.cs)
- [src/PowerUp.Core/Compilation/IL/ILParser.cs](src/PowerUp.Core/Compilation/IL/ILParser.cs)
- [src/PowerUp.Core/Decompilation/CSharpDecompiler.cs](src/PowerUp.Core/Decompilation/CSharpDecompiler.cs)
- [src/PowerUp.Core/Decompilation/DebugInfoProvider.cs](src/PowerUp.Core/Decompilation/DebugInfoProvider.cs)
- [src/PowerUp.Core/Decompilation/ILCodeMap.cs](src/PowerUp.Core/Decompilation/ILCodeMap.cs)
- [src/PowerUp.Core/Decompilation/ILDecompiler.cs](src/PowerUp.Core/Decompilation/ILDecompiler.cs)
- [src/PowerUp.Core/Decompilation/ILToCodeMapProvider.cs](src/PowerUp.Core/Decompilation/ILToCodeMapProvider.cs)
- [src/PowerUp.Core/Errors/Error.cs](src/PowerUp.Core/Errors/Error.cs)
- [src/PowerUp.Watcher/ILWriter.cs](src/PowerUp.Watcher/ILWriter.cs)

</details>



## Purpose and Scope

This document describes the Intermediate Language (IL) processing system within PowerUp. The IL processing system is responsible for decompiling .NET assemblies to IL code, formatting IL output with source code mapping, and providing the necessary infrastructure for IL code analysis. For information about JIT decompilation, see [JIT Decompilation](#4.1), and for details on how assembly code is formatted and displayed, see [Assembly Output](#4.3).

## Overview

PowerUp's IL processing system provides a way to view and analyze the IL code generated from compiled .NET assemblies. This functionality helps developers understand how high-level language constructs are translated into IL instructions, which is crucial for performance analysis and debugging complex issues.

```mermaid
flowchart TD
    subgraph "PowerUp IL Processing System"
        direction LR
        assembly["Assembly Stream"] --> ILDecompiler
        pdb["PDB Stream"] --> ILDecompiler
        ILDecompiler --> ILTokens["IL Tokens"]
        ILTokens --> ILWriter
        pdb --> ILToCodeMapProvider
        sourcecode["Source Code"] --> ILToCodeMapProvider
        ILToCodeMapProvider --> SequencePoints["Sequence Points\n(Source <-> IL mapping)"]
        SequencePoints --> ILWriter
        ILWriter --> FormattedIL["Formatted IL Output"]
    end
```

Sources: [src/PowerUp.Core/Decompilation/ILDecompiler.cs:20-121](), [src/PowerUp.Watcher/ILWriter.cs:10-202](), [src/PowerUp.Core/Decompilation/ILToCodeMapProvider.cs:12-119]()

## Key Components

### ILDecompiler

The `ILDecompiler` class is responsible for decompiling .NET assemblies into IL code. It takes assembly and PDB streams as input and produces IL tokens as output.

```mermaid
classDiagram
    class ILDecompiler {
        -MemoryStream _assemblyStream
        -MemoryStream _pdbStream
        -bool _disposeStreams
        +ILDecompiler(MemoryStream, MemoryStream, bool)
        +ILToken[] Decompile(DebugInfoProvider)
        +ILToken[] Decompile(MethodInfo, DebugInfoProvider)
        +ILToken[] Decompile(Type, DebugInfoProvider)
        -EntityHandle GetHandle(MemberInfo)
    }
    
    class ILToken {
        +ILTokenType Type
        +string Value
    }
    
    class ILTokenType {
        <<enumeration>>
        Char
        LocalRef
        Ref
        Text
        NewLine
        OpCode
        Indent
        Unindent
    }
    
    ILDecompiler --> ILToken : produces
    ILToken --> ILTokenType : has
```

The `ILDecompiler` leverages the ICSharpCode.Decompiler library to decompile assemblies. It can decompile:
- Entire assemblies
- Specific method(s)
- Specific type(s)

Sources: [src/PowerUp.Core/Decompilation/ILDecompiler.cs:20-121]()

### ILWriter

The `ILWriter` class is responsible for formatting IL tokens into readable IL code. It processes IL tokens and produces a string representation of the IL code, with proper indentation and structure.

```mermaid
flowchart LR
    subgraph "ILWriter Process"
        direction TB
        ILTokens["IL Tokens Array"] --> ProcessToken["Process Each Token"]
        ProcessToken --> TokenType{"Token Type?"}
        TokenType -->|"Char/LocalRef/Ref"| AppendValue["Append Token Value"]
        TokenType -->|"Text"| ProcessText["Process Text\n(Handle brackets, comments, sequence points)"]
        TokenType -->|"OpCode"| FormatOpCode["Format OpCode with Indentation"]
        TokenType -->|"NewLine"| AppendNewLine["Append New Line and Indent"]
        
        AppendValue --> NextToken["Next Token"]
        ProcessText --> NextToken
        FormatOpCode --> NextToken
        AppendNewLine --> NextToken
        
        NextToken --> Output["Formatted IL String"]
    end
```

Key features of the `ILWriter`:

- Formats IL tokens with consistent indentation
- Handles special tokens like braces for proper code block formatting
- Processes sequence points to link IL code with the original source code
- Skips hidden methods in the output if specified

Sources: [src/PowerUp.Watcher/ILWriter.cs:10-202]()

### IL to Source Code Mapping

The `ILToCodeMapProvider` class provides a mapping between IL code and the original source code. It uses PDB information to create sequence points, which map IL instructions to source code lines.

```mermaid
classDiagram
    class ILToCodeMapProvider {
        -MetadataReaderProvider _metadataReaderProvider
        -MetadataReader _metadataReader
        -string _sourceCode
        +Stream PdbStream
        +ILToCodeMapProvider(string, Stream)
        +ILMethodMap[] GetMap(Type, bool)
        -SequencePointCollection GetSequencePoints(MethodInfo)
        +void Dispose()
    }
    
    class ILMethodMap {
        +ulong MethodHandle
        +List~ILCodeMap~ CodeMap
    }
    
    class ILCodeMap {
        +int Offset
        +int StartLine
        +int EndLine
        +int StartCol
        +int EndCol
        +string SourceCodeBlock
    }
    
    ILToCodeMapProvider --> ILMethodMap : creates
    ILMethodMap --> ILCodeMap : contains
```

The sequence point information is particularly important because it allows PowerUp to:
1. Show the original source code alongside IL instructions
2. Highlight which IL instructions correspond to specific source code lines
3. Aid in performance analysis by linking source code to its compiled representation

Sources: [src/PowerUp.Core/Decompilation/ILToCodeMapProvider.cs:12-119](), [src/PowerUp.Core/Decompilation/ILCodeMap.cs:8-25]()

## Sequence Points and Debug Information

Sequence points are a crucial concept in the IL processing system, as they bridge the gap between source code and IL code.

```mermaid
flowchart TD
    subgraph "Sequence Point Mapping"
        direction LR
        SourceCode["Source Code"] --- SP1["Sequence Point\n(line 10, col 5) to (line 10, col 25)"] --> IL1["IL Offset 0x01: ldarg.0"]
        SourceCode --- SP2["Sequence Point\n(line 11, col 9) to (line 11, col 40)"] --> IL2["IL Offset 0x02: call instance void [System]Console::WriteLine()"]
        SourceCode --- SP3["Sequence Point\n(line 12, col 5) to (line 12, col 13)"] --> IL3["IL Offset 0x07: ret"]
    end
```

A sequence point contains:
- IL offset (position in the IL code)
- Source file position (start line, start column, end line, end column)
- Document URL (source file path)

The `DebugInfoProvider` class extracts this information from PDB files and makes it available to the decompilation and IL formatting process.

Sources: [src/PowerUp.Core/Decompilation/DebugInfoProvider.cs:14-100](), [src/PowerUp.Core/Decompilation/ILToCodeMapProvider.cs:101-117]()

## IL Processing Workflow

The complete workflow for processing IL code in PowerUp:

```mermaid
sequenceDiagram
    participant User
    participant Watcher as "Language Watcher"
    participant Decompiler as "ILDecompiler"
    participant CodeMap as "ILToCodeMapProvider" 
    participant Writer as "ILWriter"
    participant Output as "Output File/Console"
    
    User->>Watcher: Request IL for source file
    Watcher->>Watcher: Compile source to assembly
    
    Watcher->>Decompiler: Create with assembly & PDB streams
    Watcher->>CodeMap: Create with source code & PDB stream
    
    Watcher->>Decompiler: Decompile()
    Decompiler-->>Watcher: Return IL tokens
    
    Watcher->>CodeMap: GetMap(compiledType)
    CodeMap-->>Watcher: Return method maps with sequence points
    
    Watcher->>Writer: Create with formatting options
    Watcher->>Writer: ToILString(decompilationUnit)
    Writer-->>Watcher: Return formatted IL string
    
    Watcher->>Output: Write formatted IL
    Output-->>User: Display IL code
```

Sources: [src/PowerUp.Core/Decompilation/ILDecompiler.cs:20-121](), [src/PowerUp.Watcher/ILWriter.cs:10-202](), [src/PowerUp.Core/Decompilation/ILToCodeMapProvider.cs:12-119]()

## IL Tokens Structure

The IL output is structured as tokens of different types:

| Token Type | Description | Example |
|------------|-------------|---------|
| OpCode | IL operation code | `ldarg.0`, `call`, `ret` |
| Text | General text, including types and comments | `System.Console`, `// Comment` |
| LocalRef | Reference to local variable | `V_0`, `V_1` |
| Ref | Reference to argument or field | `arg0`, `field1` |
| Char | Single character | `{`, `}`, `,` |
| NewLine | Line break | `\n` |
| Indent | Increase indentation | |
| Unindent | Decrease indentation | |

The `ILWriter` class processes these tokens to create a formatted IL output that is easy to read.

Sources: [src/PowerUp.Watcher/ILWriter.cs:10-202]()

## IL Compilation System

While PowerUp's main focus is on decompilation, it also includes components for IL compilation:

```mermaid
flowchart LR
    subgraph "IL Compilation System"
        direction TB
        ILCode["IL Code String"] --> ILTokenizer
        ILTokenizer --> ILTokens["IL Tokens"]
        ILTokens --> ILParser
        ILParser --> ILParseResult["Parsed IL Structure"]
        ILParseResult --> ILCompiler
        ILCompiler --> AssemblyBuilder["AssemblyBuilder"]
        AssemblyBuilder --> CompiledType["Compiled Type"]
    end
```

The IL compilation system consists of:

1. **ILTokenizer**: Converts IL code string into tokens
2. **ILParser**: Parses tokens into a structured representation
3. **ILCompiler**: Compiles the structured representation into executable .NET code

This system allows PowerUp to not only analyze IL code but also to compile and execute it for testing and validation purposes.

Sources: [src/PowerUp.Core/Compilation/IL/ILParser.cs:8-423](), [src/PowerUp.Core/Compilation/IL/ILCompiler.cs:11-351]()

## IL Instruction Structure

The IL compilation system uses a structured representation of IL instructions:

```mermaid
classDiagram
    class ILInst {
        +string Label
        +string OpCode
        +string[] Arguments
        +string GetFirstArg()
    }
    
    class ILCallInst {
        +string TypeName
        +string MethodCallName
        +string AssemblyName
    }
    
    class ILMethod {
        +string Name
        +string Returns
        +string Accessor
        +string InstanceType
        +int StackSize
        +List~ILMethodArg~ Args
        +List~ILInst~ Code
    }
    
    class ILMethodArg {
        +string Name
        +string Type
    }
    
    ILCallInst --|> ILInst : inherits
    ILMethod --> ILInst : contains
    ILMethod --> ILMethodArg : contains
```

This structured representation allows PowerUp to:
1. Parse IL code accurately
2. Modify IL instructions programmatically
3. Compile IL into executable code

Sources: [src/PowerUp.Core/Compilation/IL/ILInst.cs:1-26](), [src/PowerUp.Core/Compilation/IL/ILMethodArg.cs:1-14](), [src/PowerUp.Core/Compilation/IL/ILParser.cs:8-423]()

## Integration with PowerUp System

The IL processing system is integrated with the rest of PowerUp through the language watchers:

```mermaid
flowchart TD
    subgraph "PowerUp System"
        CLI["CLI"] --> Program["Program.Main"]
        Program --> ConsoleParser["Console Parser"]
        ConsoleParser --> CSharpWatcher
        
        CSharpWatcher -->|Compile Source| Assembly["Assembly"]
        Assembly -->|Decompile to IL| ILDecompiler
        ILDecompiler --> ILTokens["IL Tokens"]
        ILTokens --> ILWriter
        ILWriter --> FormattedIL["Formatted IL"]
        FormattedIL --> OutputFile["Output File"]
    end
```

When a user requests IL code for a source file, the language watcher:
1. Compiles the source code to an assembly
2. Uses the IL processing system to decompile the assembly to IL
3. Formats the IL output using `ILWriter`
4. Writes the formatted IL to the output file or console

Sources: [src/PowerUp.Core/Decompilation/ILDecompiler.cs:20-121](), [src/PowerUp.Watcher/ILWriter.cs:10-202]()

## Common Use Cases

The IL processing system in PowerUp supports several key use cases:

1. **Code Analysis**: Analyze how high-level language constructs are translated to IL
2. **Performance Optimization**: Identify inefficient IL code patterns
3. **Debugging**: Understand what's happening at the IL level when code behaves unexpectedly
4. **Education**: Learn about the .NET execution model and IL code structure

By providing a clear view of IL code with source mapping, PowerUp helps developers gain insights into the inner workings of their applications.

## Error Handling

The IL processing system includes error handling for various scenarios:

| Error Type | Handling Mechanism |
|------------|-------------------|
| Compilation Errors | Captured in `ILCompilationUnit.Errors` |
| Parsing Errors | Reported with file position and context |
| Out-of-bounds Sequence Points | Quietly handled to prevent crashes |
| Missing Debug Information | Gracefully degrades to show IL without source mapping |

Error information is collected and can be displayed to the user for diagnosing issues.

Sources: [src/PowerUp.Core/Errors/Error.cs:9-17](), [src/PowerUp.Core/Compilation/IL/ILParser.cs:393-421]()

## Summary

The IL Processing system in PowerUp provides a comprehensive set of tools for:
- Decompiling .NET assemblies to IL
- Mapping IL code to source code
- Formatting IL for readability
- Compiling IL code for testing and validation

This system enables developers to gain deeper insights into their code's compiled form, which is essential for performance analysis, debugging, and learning about the .NET execution model.

---

# Page: Assembly Output

# Assembly Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PowerUp.Watcher/AssemblyWriter.cs](src/PowerUp.Watcher/AssemblyWriter.cs)
- [src/PowerUp.Watcher/WatcherUtils.cs](src/PowerUp.Watcher/WatcherUtils.cs)

</details>



This document describes how PowerUp formats and displays assembly code output. Assembly output is a critical feature of PowerUp that makes low-level code more accessible by adding helpful annotations, documentation, and visual guides. For information about JIT decompilation that produces the assembly code, see [JIT Decompilation](#4.1), and for information about IL processing, see [IL Processing](#4.2).

## Overview

PowerUp transforms raw assembly instructions into a highly readable format with several enhancements:

- Assembly instruction documentation with explanations of what each instruction does
- Visual jump guides to show control flow
- Customizable address display
- Source code mapping between assembly and original code
- Syntax highlighting and formatting
- Diffing capabilities to compare assembly outputs

```mermaid
flowchart TB
    subgraph "Assembly Output System"
        DecompiledMethod["DecompiledMethod"] --> AssemblyWriter["AssemblyWriter"]
        AssemblyWriter --> Formatting["Formatting Layer"]
        AssemblyWriter --> Documentation["Documentation Layer"]
        AssemblyWriter --> Guides["Guides/Visual Layer"]
        
        Formatting --> Output["Final Assembly Output"]
        Documentation --> Output
        Guides --> Output
    end
    
    subgraph "Configuration Options"
        Options["CompilationOptions"] --> |Controls| AssemblyWriter
        directives["//up: directives"] --> |Modifies| Options
        cmdline["Command Line Options"] --> |Sets| Options
    end
```

Sources: [src/PowerUp.Watcher/AssemblyWriter.cs:20-23](), [src/PowerUp.Watcher/WatcherUtils.cs:98-105]()

## Assembly Writer Component

The `AssemblyWriter` class is the central component responsible for generating the formatted assembly output. It processes `DecompiledMethod` objects and transforms them into human-readable assembly with documentation.

```mermaid
classDiagram
    class AssemblyWriter {
        +InstructionPad: int
        +AddressPad: int
        +AddressCutBy: int
        +DocumentationOffset: int
        +AppendMethodSignature()
        +AppendInstructionAddress()
        +AppendInstructionName()
        +AppendArgument()
        +AppendX86Documentation()
        +AppendGuides()
        +AppendDiff()
    }
    
    AssemblyWriter --> AsmCodeFlowAnalyser
    AssemblyWriter --> DecompiledMethod
    AssemblyWriter --> AssemblyInstruction
    
    class DecompiledMethod {
        +Instructions: List~AssemblyInstruction~
        +Messages: List~string~
        +Name: string
        +TypeName: string
        +Return: string
        +Arguments: string[]
        +CodeSize: int
    }
    
    class AssemblyInstruction {
        +Address: ulong
        +Instruction: string
        +Arguments: InstructionArg[]
        +Type: InstructionType
        +RefAddress: ulong
        +jumpDirection: JumpDirection
        +GuideBlocks: char[]
        +OrdinalIndex: int
    }
    
    class InstructionArg {
        +Value: string
        +AltValue: string
        +IsAddressing: bool
        +IsRefType: bool
        +CallCodeSize: int
    }
```

Sources: [src/PowerUp.Watcher/AssemblyWriter.cs:20-79]()

## Output Formatting

Assembly output is formatted with several key components:

1. **Method Signature** - The top of the output includes the method name, return type, parameters, instruction count, and code size
2. **Instruction Addresses** - Each instruction displays its memory address (with customizable formatting)
3. **Instruction Names** - The assembly mnemonic (e.g., `mov`, `add`, `jmp`)
4. **Arguments** - The formatted operands for each instruction
5. **Documentation** - Human-readable descriptions of what each instruction does
6. **Jump Guides** - Visual indicators for control flow

### Address Formatting

Assembly addresses can be formatted in various ways to improve readability:

```
Full address:    000001D68A2F0080: mov rax, [rsp+8]
Short address:   0080: mov rax, [rsp+8]        # when using up:shortAddr
Relative address: +00: mov rax, [rsp+8]        # when using up:relativeAddr
```

The `FormatAsAddress` method handles this formatting based on the current options.

Sources: [src/PowerUp.Watcher/AssemblyWriter.cs:80-111]()

### Instruction Formatting

Instructions are formatted with consistent spacing to align all operands:

```
mov    rax, [rsp+8]   # Notice the padding after 'mov'
addsd  xmm0, xmm1     # Aligned with the operands above
```

Sources: [src/PowerUp.Watcher/AssemblyWriter.cs:113-118]()

## Assembly Documentation

One of the most powerful features of PowerUp's assembly output is the automatic documentation of assembly instructions. This converts hard-to-read assembly into more approachable pseudo-code.

```mermaid
flowchart TD
    instruction["Assembly Instruction"] --> analyzer["Instruction Type Analysis"]
    analyzer --> |"mov"| DocMOV["DocumentMOV()"]
    analyzer --> |"add"| DocADD["DocumentADD()"]
    analyzer --> |"jmp/je/etc."| DocJump["Jump Documentation"]
    analyzer --> |"cmp"| DocCMP["DocumentCMP()"]
    analyzer --> |"Others..."| OtherDocs["Other Documentation"]
    
    DocMOV --> formatted["Formatted Documentation"]
    DocADD --> formatted
    DocJump --> formatted
    DocCMP --> formatted
    OtherDocs --> formatted
    
    instruction --> operandAnalysis["Operand Analysis"]
    operandAnalysis --> valueExtraction["Extract register/memory values"]
    valueExtraction --> flowAnalysis["Simple flow analysis"]
    flowAnalysis --> formatted
```

Example documentation output:

```
mov rax, [rsp+8]      # rax = Memory[rsp+8]
add rax, 10           # rax += 10
cmp rax, 0            # if(rax == 0)
je  0090              # goto 0090
```

The documentation system supports a wide range of x86 instructions including:
- Move instructions (`mov`, `movsxd`, `movzx`)
- Arithmetic (`add`, `sub`, `imul`)
- Logic (`xor`, `test`)
- Control flow (`jmp`, `je`, `call`, `ret`)
- Memory operations (`lea`, `push`, `pop`)
- SIMD instructions (`vxorps`, `vaddsd`)

Sources: [src/PowerUp.Watcher/AssemblyWriter.cs:409-471](), [src/PowerUp.Watcher/AssemblyWriter.cs:472-803]()

## Jump Guides

PowerUp visualizes the control flow in assembly code using jump guides. These are visual indicators that show where jumps are directed:

- `↷` - Jump out of the current function
- `⇡` - Jump backward (up) in the code
- `⇣` - Jump forward (down) in the code

The guides help developers understand the control flow at a glance without having to manually trace jump addresses.

Sources: [src/PowerUp.Watcher/AssemblyWriter.cs:176-181](), [src/PowerUp.Watcher/AssemblyWriter.cs:233-258]()

## Assembly Diff View

PowerUp can compare the assembly output of two methods, highlighting the differences between them. This is useful for comparing different optimization levels or code changes.

The diff view shows:
- Added instructions (marked with `+`)
- Removed instructions (marked with a horizontal line)
- Modified instructions (marked with a bullet)
- Unchanged instructions

```
# Diff of Method1 and Method2
0070:    mov rax, [rsp+8]       0070:    mov rcx, [rsp+8]     # rcx = Memory[rsp+8]
0073: ─  add rax, 10                                         
                                 0073: +  add rcx, 20           # rcx += 20
0076:    ret                     0076:    ret                   # return;
```

Sources: [src/PowerUp.Watcher/AssemblyWriter.cs:282-407]()

## Customization Options

PowerUp provides several ways to customize assembly output through comment directives in the source code:

| Directive | Description | Example |
|-----------|-------------|---------|
| `//up:showGuides` | Enables jump guides in the ASM outputs | `//up:showGuides` |
| `//up:showASMDocs` | Turns on ASM code documentation | `//up:showASMDocs offset = 40` |
| `//up:shortAddr` | Shortens instruction addresses | `//up:shortAddr by = 4` |
| `//up:showCode` | Shows source code maps | `//up:showCode` |
| `//up:relativeAddr` | Shows relative addresses | `//up:relativeAddr` |

These directives can be added to the source code and will affect how the assembly is displayed.

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:98-105](), [src/PowerUp.Watcher/WatcherUtils.cs:221-359]()

## Implementation Details

### X86 Documentation Process

The assembly documentation system works by analyzing each instruction and its operands, then producing a human-readable equivalent. For example:

1. For a `mov` instruction:
   - Extract the source and destination operands
   - Format them based on register or memory access
   - Output something like `# rax = 5` or `# Memory[rsp+8] = rcx`

2. For a comparison followed by a jump:
   - Detect the comparison and following jump
   - Determine the condition being tested
   - Output something like `# if(rax == 0) goto 0090`

The documentation is tailored to each instruction type through specialized methods like `DocumentMOV`, `DocumentADD`, etc.

Sources: [src/PowerUp.Watcher/AssemblyWriter.cs:422-441](), [src/PowerUp.Watcher/AssemblyWriter.cs:472-922]()

### Jump Instructions Detection

PowerUp contains a comprehensive list of x86 jump instructions that it uses to identify control flow operations:

```
jae, jb, jecxz, je, jz, jge, jg, ja, jle, jbe, jl, js, jne, jnz, jno, jo, jnp, jpo, jns, jp, jpe, jmp
```

When these instructions are detected, the system adds appropriate jump indicators and documentation.

Sources: [src/PowerUp.Watcher/AssemblyWriter.cs:31-55]()

## Integration with Compilation Options

The assembly output formatting is controlled by the `CompilationOptions` object, which can be modified through:

1. Command-line arguments
2. `//up:` directives in the source code
3. Default settings

These options control features like:
- Whether to show documentation (`ShowASMDocumentation`)
- The offset for documentation comments (`ASMDocumentationOffset`)
- Whether to use short addresses (`ShortAddresses` and `AddressesCutByLength`)
- Whether to show jump guides (`ShowGuides`)

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:221-359]()

## Summary

PowerUp's Assembly Output system transforms raw assembly instructions into a more accessible format through documentation, formatting, and visual guides. This makes assembly code more approachable for developers who may not be experts in assembly language, while preserving all the technical details needed for in-depth analysis.

---

# Page: Customization

# Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Watcher/WatcherUtils.cs](src/PowerUp.Watcher/WatcherUtils.cs)

</details>



This document describes the various ways to customize PowerUp's behavior across all supported languages. PowerUp provides extensive customization options through comment directives, C# attributes, and command-line parameters. For language-specific implementations, see the respective language support pages ([C# Support](#3.1), [F# Support](#3.2), [Go Support](#3.3), [Rust Support](#3.4), and [C++ Support](#3.5)).

## Overview of Customization Methods

PowerUp offers three primary methods for customizing its behavior:

1. **Comment Directives**: Inline commands in source code prefixed with `//up:` that control PowerUp's behavior
2. **Custom Attributes** (C# only): Special attributes that can be applied to methods and classes
3. **Command Line Options**: Parameters passed when invoking PowerUp from the terminal

```mermaid
flowchart TD
    subgraph "Customization Methods"
        direction TB
        CD["Comment Directives\n//up:xxx"] --> CompOpt["CompilationOptions"]
        CA["Custom Attributes\n[AttributeName]"] --> CompOpt
        CMD["Command Line Options\n-parameter value"] --> CompOpt
    end
    
    CompOpt --> Watchers["Language Watchers"]
    Watchers --> Output["Output Generation"]
    
    subgraph "Output Features"
        direction TB
        ShowGuides["Jump Guides"]
        ASMDocs["Assembly Documentation"]
        SourceMaps["Source Code Maps"]
        Diff["Diff View"]
        Addr["Address Formatting"]
    end
    
    Output --> "Output Features"
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:92-106](), [README.md:47-68]()

## Comment Directives

Comment directives are the most universal customization method, supported by all languages in PowerUp. They use a simple syntax: `//up:commandName [argumentName = value]`.

### Common Comment Directives

The following comment directives are supported across most languages:

| Directive | Description | Arguments | Example |
|-----------|-------------|-----------|---------|
| `//up:showGuides` | Enables jump guides in ASM output | None | `//up:showGuides` |
| `//up:showASMDocs` | Turns on ASM code documentation | `offset` (optional) | `//up:showASMDocs offset = 40` |
| `//up:showCode` | Shows source code maps | None | `//up:showCode` |
| `//up:diff` | Creates side-by-side diff of methods | `source`, `target` | `//up:diff source=Method1, target=Method2` |
| `//up:shortAddr` | Uses short address lines in output | `by` (optional) | `//up:shortAddr by=3` |

```mermaid
classDiagram
    class "WatcherUtils" {
        +upCommands: UpCommand[]
        +SetCommandOptions(string, CompilationOptions): CompilationOptions
        +ProcessCommandOptions(string): CompilationOptions
        -ParseCommandArgument(List~Token~, ref int, string): string
    }
    
    class "UpCommand" {
        +Name: string
        +Description: string
        +Args: string[]
        +Create(string, string): UpCommand
        +Create(string, string, string[]): UpCommand
    }
    
    class "CompilationOptions" {
        +ShowGuides: bool
        +ShowASMDocumentation: bool
        +ASMDocumentationOffset: int
        +ShortAddresses: bool
        +AddressesCutByLength: int
        +OptimizationLevel: int
        +ShowSourceMaps: bool
        +SimpleNames: bool
        +RelativeAddresses: bool
        +Diff: bool
        +DiffSource: string
        +DiffTarget: string
    }
    
    "WatcherUtils" -- "UpCommand" : defines
    "WatcherUtils" --> "CompilationOptions" : configures
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:92-106](), [src/PowerUp.Watcher/WatcherUtils.cs:221-226]()

### Directive Processing Flow

Each language-specific watcher processes comment directives in source code and translates them into compilation options:

```mermaid
sequenceDiagram
    participant "Source Code" as SC
    participant "WatcherUtils" as WU
    participant "CompilationOptions" as CO
    participant "Language Watcher" as LW
    participant "Output" as Out
    
    SC->>WU: Contains //up: directives
    WU->>WU: Tokenize source code
    WU->>WU: Parse tokens for directives
    WU->>CO: Set appropriate options
    LW->>WU: Call SetCommandOptions
    WU->>LW: Return updated options
    LW->>LW: Apply options during processing
    LW->>Out: Generate customized output
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:221-359]()

## Language-Specific Directives

Different languages support various subsets of directives:

### C# and F# Directives

| Directive | Description |
|-----------|-------------|
| `//up:showGuides` | Enables jump guides in ASM outputs |
| `//up:showASMDocs` | Turns on ASM code documentation |
| `//up:showASMDocs offset = {X\|auto}` | Controls documentation position |
| `//up:simpleNames` | Simplifies compiler-generated names |
| `//up:showCode` | Shows source code maps |
| `//up:relativeAddr` | Makes instruction addresses start from zero |
| `//up:diff source={X}, target={Y}` | Creates side-by-side diff of methods |

### Rust-Specific Directives

Rust supports additional optimization controls:

| Directive | Description |
|-----------|-------------|
| `//up:optimization level = {X}` | Sets compilation optimization level |

Sources: [README.md:58-66](), [README.md:76-87](), [README.md:113-120]()

## Custom Attributes (C# Only)

C# provides additional customization through attributes. These attributes can be applied to methods and classes:

| Attribute | Target | Description |
|-----------|--------|-------------|
| `[Bench]` | Method | Benchmarks source code (method must have no arguments) |
| `[Run]` | Method | Runs source code (method must have no arguments) |
| `[ShowGuides]` | Any | Enables jump guides in ASM outputs |
| `[ShowASMDocs]` | Any | Turns on ASM code documentation |
| `[ShowASMDocs(offset=X)]` | Any | Controls position of documentation |
| `[ShortAddr]` | Any | Enables short address lines in output |
| `[ShortAddr(by=X)]` | Any | Controls address shortening level |

```mermaid
flowchart LR
    subgraph "C# Code"
        direction TB
        CA["[Bench]\npublic void MyBenchmark() {...}"]
        CA2["[ShowASMDocs]\npublic void MyMethod() {...}"]
        CA3["[Run]\npublic void Main() {...}"]
    end
    
    CA --> CW["CSharpWatcher"]
    CA2 --> CW
    CA3 --> CW
    
    subgraph "Processing"
        direction TB
        CW --> CR["Code Rewriter"]
        CR --> CC["CSharpCodeCompiler"]
        CC --> JD["JITDecompiler"]
    end
    
    subgraph "Results"
        direction TB
        JD --> BM["Benchmark Results"]
        JD --> EX["Execution Results"]
        JD --> AD["Assembly with Docs"]
    end
```

Sources: [README.md:47-57]()

## Using Helper Functions

When using the `[Run]` attribute, you can utilize the `Print(X)` function to output values:

```csharp
[Run]
public void TestMethod()
{
    int result = Calculate(42);
    Print(result); // Outputs the value to the console
}
```

Note that due to limitations with C# attributes, certain features remain exclusively available as comment-level directives.

Sources: [README.md:52]()

## Command Line Options

PowerUp's command-line interface allows for passing customization options when launching the watcher:

```mermaid
flowchart TD
    CMD["PowerUp.Watcher.exe"] --> CS["-cs inputFile outputASM outputIL"]
    CMD --> FS["-fs inputFile outputASM outputIL"]
    CMD --> GO["-go inputFile outputASM"]
    CMD --> RS["-rs inputFile outputASM"]
    CMD --> CPP["-cpp inputFile outputASM"]
    
    subgraph "Multi-compiler example"
        direction TB
        MC["PowerUp.Watcher.exe -rs file.rs out.asm -go file.go out.asm -cs file.cs out.asm out.il"]
    end
```

The command-line interface supports running multiple language watchers simultaneously, each with its own input and output files.

Sources: [README.md:24-32]()

## Customization Implementation Details

The `WatcherUtils` class is responsible for parsing and applying customization options from comment directives:

1. `ProcessCommandOptions(string code)` - Creates a new CompilationOptions instance and processes comment directives
2. `SetCommandOptions(string code, CompilationOptions options)` - Parses code for directives and updates options accordingly
3. `upCommands` - Array defining supported comment directives

The parsing process:
1. Tokenizes the source code
2. Searches for tokens matching `up:` directives
3. Processes arguments associated with directives
4. Updates the CompilationOptions instance

For diff functionality, `FindDiffMethods` locates methods specified in the diff directive to enable side-by-side comparison.

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:92-132](), [src/PowerUp.Watcher/WatcherUtils.cs:221-359]()

## Notes on Compatibility

- Comment directives work across all supported languages
- C# attributes only work in C# code
- Some customization options may be language-specific
- Command line options work universally but with language-specific flags

The customization system is designed to be flexible and extensible, allowing for future additions of new directives and attributes as PowerUp evolves.

---

# Page: Command Options

# Command Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Watcher/Console/Command.cs](src/PowerUp.Watcher/Console/Command.cs)
- [src/PowerUp.Watcher/Console/ConsoleParser.cs](src/PowerUp.Watcher/Console/ConsoleParser.cs)

</details>



## Purpose and Scope

This page documents the command-line options available in PowerUp, explaining their syntax, usage, and effects. PowerUp's command-line interface is the primary way to interact with the tool, allowing you to specify which language compiler to use, input source files to watch, and output files to generate. For information about in-code customization directives, see [Comment Directives](#5.2).

## Command Line Format

PowerUp uses a specific command-line format that enables running multiple language watchers simultaneously. Each command starts with a hyphen followed by a language code and is followed by file paths for input and output.

```
PowerUp.Watcher.exe -[language-code] [input-file] [output-file(s)] [-[another-language-code] ...]
```

Sources: [src/PowerUp.Watcher/Console/ConsoleParser.cs:113-155]()

## Command Structure

```mermaid
graph TD
    subgraph "Command Line Structure"
        CLI["Command Line Input"] --> Parser["ConsoleParser"]
        Parser --> Commands["List of Commands"]
        Commands --> |"For each"| Handler["Command Handler"]
        Handler --> WatcherInstance["Language-specific Watcher"]
    end

    subgraph "Command Components"
        Command["Command"] --> Name["Name (Language Code)"]
        Command --> Args["Arguments (File Paths)"]
        Args --> InputFile["Input Source File"]
        Args --> OutputFile1["Output Assembly File"]
        Args --> OutputFile2["Output IL File (optional)"]
    end
```

Sources: [src/PowerUp.Watcher/Console/Command.cs:1-10](), [src/PowerUp.Watcher/Console/ConsoleParser.cs:17-30]()

## Available Language Commands

PowerUp supports the following language-specific commands:

| Command | Language | Description |
|---------|----------|-------------|
| `-cs`   | C#       | Watches C# source files, provides JIT disassembly and IL output |
| `-fs`   | F#       | Watches F# source files, provides JIT disassembly and IL output |
| `-go`   | Go       | Watches Go source files, provides Go IR assembly output |
| `-rs`   | Rust     | Watches Rust source files, provides LLVM assembly output |
| `-cpp`  | C++      | Watches C++ source files (clang), provides assembly output |

Each command requires specific arguments as described in the next section.

Sources: [README.md:10-14]()

## Command Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Program
    participant ConsoleParser
    participant Command
    participant LanguageWatcher

    User->>Program: Execute with arguments
    Program->>ConsoleParser: Evaluate(args)
    ConsoleParser->>ConsoleParser: ParseArguments(args)
    loop For each command
        ConsoleParser->>Command: Create command
        Command->>Command: Add arguments
    end
    ConsoleParser->>ConsoleParser: Find registered handlers
    ConsoleParser->>LanguageWatcher: Pass command to handler
    LanguageWatcher->>LanguageWatcher: WatchFile(input, outputs...)
```

Sources: [src/PowerUp.Watcher/Console/ConsoleParser.cs:21-77]()

## Command Arguments

Each language command requires specific arguments:

### C# Command Arguments

```
-cs [input-cs-file] [output-asm-file] [output-il-file (optional)]
```

C# is the only language that currently supports running code, interactive mode, benchmarking, and class/struct layouts.

### F# Command Arguments

```
-fs [input-fs-file] [output-asm-file] [output-il-file (optional)]
```

F# supports most of the same features as C# except running and benchmarking code.

### Go Command Arguments

```
-go [input-go-file] [output-asm-file]
```

Go provides IR (Intermediate Representation) assembly which is useful for performance analysis.

### Rust Command Arguments

```
-rs [input-rs-file] [output-asm-file]
```

Rust supports compiler optimization flags and source code maps.

### C++ Command Arguments

```
-cpp [input-cpp-file] [output-asm-file]
```

C++ requires clang to be installed and available in the system path.

Sources: [README.md:20-32]()

## Command Argument Processing

PowerUp's command parser handles multiple commands in a single execution by parsing the input and creating appropriate language watchers:

```mermaid
graph TD
    subgraph "Argument Parsing"
        Input["Command Line Args"] --> ParseArgs["ParseArguments()"]
        ParseArgs --> Commands["List of Command Objects"]
        Commands --> |"For each"| Find["Find Command Handler"]
        Find --> Options["Create Command Options"]
        Options --> Execute["Execute Command Handler"]
    end

    subgraph "Command Options Detail"
        CommandOpt["Command Option"] --> Position["Position in Arguments"]
        CommandOpt --> Required["Is Required?"]
        CommandOpt --> Example["Example Value"]
        CommandOpt --> Name["Parameter Name"]
    end
```

Sources: [src/PowerUp.Watcher/Console/ConsoleParser.cs:38-67]()

## Multi-Language Example

PowerUp allows running multiple language watchers simultaneously. For example:

```
.\PowerUp.Watcher.exe -rs D:\PowerUp\_code.rs D:\PowerUp\_outRust.asm -go D:\PowerUp\_code.go D:\PowerUp\_outGO.asm -cs D:\PowerUp\_code.cs D:\PowerUp\_out6.asm D:\PowerUp\_out6.il
```

This command will:
1. Watch a Rust file and generate assembly output
2. Watch a Go file and generate assembly output
3. Watch a C# file and generate both assembly and IL output

When any of these source files change, PowerUp will recompile them and update the corresponding output files.

Sources: [README.md:28-32]()

## Command Architecture

The command system in PowerUp is built around a few key components:

```mermaid
classDiagram
    class ConsoleParser {
        -List~ConsoleCommand~ consoleCommands
        +RegisterCommand()
        +Evaluate(string[] args)
        -ParseArguments(string[] args)
        -Find(string command)
        -PrintHelp()
    }
    
    class Command {
        +string Name
        +List~string~ Arguments
    }
    
    class ConsoleCommand {
        +string Command
        +List~ConsoleInputAttribute~ InputOptions
        +List~PropertyInfo~ InputProperties
        +List~object~ InputValues
        +Delegate Call
    }
    
    class Language_Watcher {
        +WatchFile(string, string, string)
    }
    
    ConsoleParser --> "0..*" ConsoleCommand : manages
    ConsoleParser --> "0..*" Command : creates from args
    ConsoleCommand --> Language_Watcher : invokes
```

Sources: [src/PowerUp.Watcher/Console/ConsoleParser.cs:17-195](), [src/PowerUp.Watcher/Console/Command.cs:5-9]()

## Error Handling and Help

If no arguments are provided or a required argument is missing, PowerUp displays an error message and shows help information about available commands and their usage:

1. When no arguments are provided, the `PrintNoArgumentsError()` method is called.
2. When required arguments are missing for a command, an error message is displayed.
3. The `PrintHelp()` method shows information about all registered commands, including required arguments and usage examples.

Sources: [src/PowerUp.Watcher/Console/ConsoleParser.cs:80-103]()

## Summary

PowerUp's command options system provides a flexible way to work with multiple programming languages simultaneously. By specifying language codes and file paths, you can set up watchers that monitor source files and automatically generate assembly and IL output when the source changes.

The command parser in `ConsoleParser.cs` is responsible for processing command-line arguments, creating appropriate command objects, and invoking the corresponding language watchers. This architecture allows PowerUp to support multiple languages with different compilation and decompilation requirements.

For information about customizing the behavior of PowerUp through in-code directives, see [Comment Directives](#5.2) and [Custom Attributes](#5.3).

---

# Page: Comment Directives

# Comment Directives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Watcher/WatcherUtils.cs](src/PowerUp.Watcher/WatcherUtils.cs)

</details>



Comment Directives are a powerful customization feature in PowerUp that allows users to control the behavior of compilation, decompilation, and output formatting directly from source code comments. These directives use a standard prefix `//up:` followed by commands and optional arguments to influence how PowerUp processes and displays code. For information about other customization options, see [Command Options](#5.1) and [Custom Attributes](#5.3).

## Overview and Purpose

Comment Directives provide a consistent mechanism across all supported languages to control PowerUp's behavior without modifying the command-line arguments or configuration files. These directives are particularly valuable for language-specific customizations and for applying different settings to different parts of your code.

```mermaid
graph TD
    A["Source Code"]
    B["PowerUp Watcher"]
    C["CompilationOptions"]
    D["Code Processing Pipeline"]
    E["Formatted Output"]
    
    A -->|"Contains //up: directives"| B
    B -->|"Parses directives"| C
    C -->|"Configures"| D
    D -->|"Produces"| E
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:217-359]()

## Directive Syntax and Format

Comment Directives follow a specific syntax pattern:

```
//up:commandName [argumentName = value]
```

- Each directive starts with the prefix `//up:`
- The command name immediately follows the prefix with no spaces
- For commands with arguments, the argument name is specified, followed by an equals sign and the value
- Multiple arguments can be separated by commas

```mermaid
flowchart LR
    A["//up:"]
    B["commandName"]
    C["argumentName"]
    D["="]
    E["value"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:218-239]()

## Directive Processing

When PowerUp watches a source file, it scans the content for comment directives and processes them using a tokenizer and parser. The `WatcherUtils.SetCommandOptions` method handles this processing by:

1. Tokenizing the source code
2. Identifying tokens that match the `//up:` prefix
3. Extracting command names and arguments
4. Setting the appropriate flags in the `CompilationOptions` object

```mermaid
flowchart TD
    A["Source Code"] --> B["XConsoleTokenizer.Tokenize()"]
    B --> C["List of Tokens"]
    C --> D["Iterate Through Tokens"]
    D --> E{"Is token a //up: directive?"}
    E -->|"Yes"| F["Parse Command"]
    F --> G["Extract Arguments"]
    G --> H["Set CompilationOptions Flags"]
    E -->|"No"| D
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:221-358]()

## Common Directives

PowerUp supports a core set of directives that work across multiple supported languages. The following table lists the most commonly used directives:

| Directive | Purpose | Arguments | Supported Languages |
|-----------|---------|-----------|---------------------|
| `//up:showGuides` | Enables jump guides in assembly output | None | All |
| `//up:showASMDocs` | Displays documentation for assembly instructions | `offset` (optional) | All |
| `//up:showCode` | Shows source code mapping to assembly | None | All |
| `//up:diff` | Creates side-by-side comparison of methods | `source`, `target` | All |
| `//up:simpleNames` | Simplifies compiler-generated names | None | C#, F# |
| `//up:relativeAddr` | Makes instruction addresses start from zero | None | C#, F# |
| `//up:shortAddr` | Uses shorter address format in output | `by` (optional) | C#, F# |

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:98-105](), [README.md:48-120]()

## Argument Parsing

For directives that accept arguments, PowerUp employs a specific parsing mechanism. The `ParseCommandArgument` method in `WatcherUtils` extracts argument values by:

1. Matching the argument name
2. Finding the equals sign
3. Extracting the value that follows

Some arguments have special handling. For example, the `offset` argument for `showASMDocs` can take a numeric value or the special value `auto`, which is handled differently.

```mermaid
flowchart TD
    A["ParseCommandArgument"] --> B{"Does token match\nargument name?"}
    B -->|"Yes"| C{"Is next token '='?"}
    B -->|"No"| F["Return null"]
    C -->|"Yes"| D["Extract value token"]
    C -->|"No"| F
    D --> E["Return value"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:397-424]()

## Language-Specific Directives

While many directives are common across all supported languages, some are specific to certain languages due to their unique compilation features:

### C# and F# Specific Directives

| Directive | Purpose | Arguments |
|-----------|---------|-----------|
| `//up:customAttributes` | Enables use of PowerUp custom attributes | None |
| `//up:simpleNames` | Simplifies compiler-generated names | None |

### Rust Specific Directives

| Directive | Purpose | Arguments |
|-----------|---------|-----------|
| `//up:optimization` | Sets compilation optimization level | `level` |

Sources: [README.md:58-66](), [README.md:76-86](), [README.md:114-119]()

## Directive Implementation

The `upCommands` array in `WatcherUtils` defines the supported directives and their arguments. Each command is represented as an `UpCommand` structure with:

- Name: The directive name without the `//up:` prefix
- Description: Human-readable description of the directive's purpose
- Args: Array of argument names that the directive accepts

```mermaid
classDiagram
    class UpCommand {
        +string Name
        +string Description
        +string[] Args
        +static UpCommand Create(string name, string description)
        +static UpCommand Create(string name, string description, params string[] args)
    }
    
    class WatcherUtils {
        +static UpCommand[] upCommands
        +static CompilationOptions SetCommandOptions(string code, CompilationOptions optionsToSet)
        +static bool MatchNext(List~Token~ tokens, ref int i, params string[] matches)
        +static string ParseCommandArgument(List~Token~ tokens, ref int index, string name)
    }
    
    WatcherUtils -- UpCommand : Uses
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:16-29](), [src/PowerUp.Watcher/WatcherUtils.cs:98-105]()

## Example Usage

Below are examples of how comment directives can be used in different programming languages:

### C# Example

```
// Display assembly with documentation and jump guides
//up:showASMDocs
//up:showGuides

// Create a method comparison
//up:diff source=Method1, target=Method2

public void Method1() {
    // Method implementation
}

public void Method2() {
    // Different implementation
}
```

### Rust Example

```
//up:optimization level = 3
//up:showASMDocs offset = auto
//up:showGuides

fn example() {
    // Implementation
}
```

Sources: [README.md:48-66](), [README.md:114-119]()

## Integration with CompilationOptions

Comment directives modify the `CompilationOptions` object, which is used throughout PowerUp to control how code is processed and displayed. Each directive typically corresponds to a property in this object:

```mermaid
classDiagram
    class CompilationOptions {
        +bool ShowGuides
        +bool ShowASMDocumentation
        +int ASMDocumentationOffset
        +bool ShowSourceMaps
        +bool SimpleNames
        +bool RelativeAddresses
        +bool ShortAddresses
        +int AddressesCutByLength
        +bool Diff
        +string DiffSource
        +string DiffTarget
        +int OptimizationLevel
        +bool ShowHelp
        +bool UseCustomAttributes
        +List~string~ ImportList
    }
    
    class WatcherUtils {
        +static CompilationOptions SetCommandOptions(string code, CompilationOptions optionsToSet)
        +static CompilationOptions ProcessCommandOptions(string code)
    }
    
    WatcherUtils -- CompilationOptions : Configures
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:221-358]()

## Relationship with Custom Attributes

In C#, PowerUp provides both comment directives and custom attributes to control its behavior. While they often serve similar purposes, comment directives are universally supported across all languages, whereas custom attributes are specific to C# and provide deeper integration with the language's features.

For example, while `//up:showGuides` enables jump guides via a comment directive, the `[ShowGuides]` attribute provides the same functionality using C#'s attribute system. The `//up:customAttributes` directive specifically enables the use of these custom attributes in C# code.

Sources: [README.md:48-69]()

## Conclusion

Comment Directives provide a flexible and language-agnostic way to customize PowerUp's behavior directly from source code. By embedding directives as comments, users can control compilation options, output formatting, and analysis features without modifying command-line arguments or configuration files. This mechanism is particularly valuable for language-specific customizations and for applying different settings to different parts of the codebase.

---

# Page: Custom Attributes

# Custom Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Core/Compilation/CodeRewriter.cs](src/PowerUp.Core/Compilation/CodeRewriter.cs)

</details>



## Purpose and Scope

This document details the custom attributes provided by PowerUp for C# code that control compilation, decompilation, and assembly output visualization. These attributes allow developers to fine-tune how PowerUp processes and displays code. Unlike comment directives (explained in [Comment Directives](#5.2)), these attributes are integrated directly into the C# code using standard attribute syntax.

PowerUp's custom attributes fall into two main categories: those that control execution behavior (benchmarking, running, optimization) and those that control visualization aspects (assembly output formatting).

Sources: [README.md:46-69]()

## Attribute Overview

The following table summarizes all custom attributes available in PowerUp:

| Attribute | Purpose | Parameters |
|-----------|---------|------------|
| `[Bench]` | Benchmark a method | `WarmUpCount`, `RunCount`, `Arguments` |
| `[Run]` | Execute a method | `Arguments` |
| `[ShowGuides]` | Enable jump guides in ASM output | None |
| `[NoGuides]` | Disable jump guides in ASM output | None |
| `[ShowASMDocs]` | Show assembly documentation | `offset` |
| `[ShortAddr]` | Shorten memory addresses | `by` |
| `[Inline]` | Force method inlining | None |
| `[NoInline]` | Prevent method inlining | None |
| `[QuickJIT]` | Use quick JIT compilation | None |
| `[PGO]` | Enable Profile-Guided Optimization | None |

Sources: [README.md:46-69](), [src/PowerUp.Core/Compilation/CodeRewriter.cs:244-292]()

## Custom Attribute Processing

The following diagram illustrates how custom attributes are processed in the PowerUp system:

```mermaid
flowchart TD
    subgraph "Input"
        CSCode["C# Source Code with\nCustom Attributes"]
    end

    subgraph "Compilation Process"
        Parser["Roslyn Parser"]
        CodeRewriter["CodeRewriter"]
        CompOptions["CompilationOptions"]
        CSCompiler["CSharpCodeCompiler"]
    end

    subgraph "Attribute Effects"
        BenchGen["Generate Benchmark Code"]
        RunGen["Generate Run Code"]
        JITOptions["JIT Compilation Options"]
        VisOptions["Visualization Options"]
    end

    CSCode --> Parser
    Parser --> CodeRewriter
    CodeRewriter -- "Modifies" --> CompOptions
    CodeRewriter -- "Generates" --> BenchGen
    CodeRewriter -- "Generates" --> RunGen
    CodeRewriter -- "Sets" --> JITOptions
    CodeRewriter -- "Sets" --> VisOptions
    CodeRewriter --> CSCompiler
    CompOptions --> CSCompiler
    BenchGen --> CSCompiler
    RunGen --> CSCompiler
    JITOptions --> CSCompiler
```

Sources: [src/PowerUp.Core/Compilation/CodeRewriter.cs:15-27](), [src/PowerUp.Core/Compilation/CodeRewriter.cs:244-292]()

## Execution Control Attributes

These attributes control how PowerUp executes and optimizes code.

### Benchmarking and Execution

#### `[Bench]` Attribute

The `[Bench]` attribute allows you to benchmark a method, measuring its execution time. PowerUp generates a benchmarking wrapper that:
1. Performs a warm-up phase
2. Executes the method repeatedly
3. Measures and reports the execution time

Parameters:
- `WarmUpCount`: Number of warm-up iterations (default: 1000)
- `RunCount`: Number of measured iterations (default: 1000)
- `Arguments`: Array of arguments to pass to the method

Example usage:
```csharp
[Bench(WarmUpCount = 500, RunCount = 2000, Arguments = new object[] { 100, "test" })]
void MyMethod(int value, string text) { /* code */ }
```

#### `[Run]` Attribute

The `[Run]` attribute instructs PowerUp to create a wrapper method that executes the target method. This is useful for testing and demonstration purposes.

Parameters:
- `Arguments`: Array of arguments to pass to the method

Example usage:
```csharp
[Run(Arguments = new object[] { 42, "hello" })]
void MyMethod(int value, string text) { /* code */ }
```

#### `Print()` Function

The `Print()` function is not an attribute but a helper function that can be used within methods marked with `[Run]` to output values to the console. When called with a single identifier, it automatically expands to include the variable name.

Sources: [src/PowerUp.Core/Compilation/CodeRewriter.cs:59-198](), [src/PowerUp.Core/Compilation/CodeRewriter.cs:200-225]()

### Optimization Control

#### `[Inline]` and `[NoInline]` Attributes

These attributes control method inlining during JIT compilation:
- `[Inline]`: Translates to `[MethodImpl(MethodImplOptions.AggressiveInlining)]`
- `[NoInline]`: Translates to `[MethodImpl(MethodImplOptions.NoInlining)]`

#### `[QuickJIT]` Attribute

The `[QuickJIT]` attribute marks a method to use the quick JIT compiler, which prioritizes compilation speed over optimization level.

#### `[PGO]` Attribute

The `[PGO]` attribute enables Profile-Guided Optimization for the method, which uses runtime profiling information to optimize the code.

Sources: [src/PowerUp.Core/Compilation/CodeRewriter.cs:270-289]()

## Visualization Attributes

These attributes control how PowerUp displays the decompiled assembly code.

### `[ShowGuides]` and `[NoGuides]` Attributes

- `[ShowGuides]`: Enables visual guides for jump instructions in assembly output
- `[NoGuides]`: Explicitly disables jump guides

### `[ShowASMDocs]` Attribute

Enables documentation comments for assembly instructions in the output.

Parameters:
- `offset`: Controls the distance between the assembly code and the documentation (optional)

Example usage:
```csharp
[ShowASMDocs(offset = 40)]
void MyMethod() { /* code */ }
```

### `[ShortAddr]` Attribute

Abbreviates memory addresses in the assembly output for better readability.

Parameters:
- `by`: Controls how many characters of the address to display (optional)

Example usage:
```csharp
[ShortAddr(by = 4)]
void MyMethod() { /* code */ }
```

Sources: [src/PowerUp.Core/Compilation/CodeRewriter.cs:252-269]()

## Internal Implementation

The following diagram shows how custom attributes are implemented within PowerUp's code:

```mermaid
classDiagram
    class CSharpWatcher {
        +WatchFile(string, string, string, string)
        +CompileCode(string)
        +ExtractAttributeDirectives()
    }
    
    class CodeRewriter {
        -CompilationOptions _options
        -StringBuilder _benchCodeBuilder
        +VisitAttributeList(AttributeListSyntax)
        +VisitLocalFunctionStatement(LocalFunctionStatementSyntax)
        +GetBenchCodeOrEmpty()
    }
    
    class CompilationOptions {
        +bool ShowGuides
        +bool ShowASMDocumentation
        +int ASMDocumentationOffset
        +bool ShortAddresses
        +int AddressesCutByLength
        +Dictionary CompilationMap
        +bool UseCustomAttributes
    }
    
    class AttributeProcessor {
        +static ProcessAttributeList(SyntaxNode)
        +static MapAttributeToOption(AttributeSyntax, CompilationOptions)
    }
    
    CSharpWatcher --> CodeRewriter : uses
    CodeRewriter --> CompilationOptions : modifies
    CodeRewriter ..> AttributeProcessor : conceptual relationship
```

Custom attributes are processed by the `CodeRewriter` class, which is a subclass of `CSharpSyntaxRewriter` from the Roslyn compiler framework. The rewriter:

1. Visits all attribute lists in the syntax tree
2. Identifies PowerUp's custom attributes
3. Either removes them and updates compilation options, or transforms them into standard .NET attributes
4. For `[Bench]` and `[Run]` attributes, generates additional code for benchmarking and execution

The attribute processing happens in the following methods:

- `VisitAttributeList`: Handles visualization and optimization attributes
- `VisitLocalFunctionStatement`: Handles `[Bench]` and `[Run]` attributes
- `VisitInvocationExpression`: Special handling for `Print()` function

Sources: [src/PowerUp.Core/Compilation/CodeRewriter.cs:244-292](), [src/PowerUp.Core/Compilation/CodeRewriter.cs:59-198]()

## Custom Attributes vs. Comment Directives

PowerUp provides two ways to control code processing: custom attributes and comment directives. This table compares them:

| Feature | Custom Attributes | Comment Directives |
|---------|------------------|-------------------|
| Syntax | Standard C# attribute syntax | Special comment format (`//up:directive`) |
| Integration | Part of the C# code | Separate from code structure |
| Scope | Applied to specific declarations | Applied to entire file or scope |
| IDE Support | Better IDE integration (IntelliSense) | No IDE integration |
| Granularity | Fine-grained (method level) | Can be placed anywhere in code |
| Implementation | Processed by `CodeRewriter` | Processed by watcher utilities |
| Example | `[ShowGuides]` | `//up:showGuides` |

Some directives are only available as comments due to limitations in the C# attribute system.

Sources: [README.md:66-68](), [src/PowerUp.Core/Compilation/CodeRewriter.cs:244-292]()

## Benchmarking Workflow

The following diagram illustrates the benchmarking workflow when using the `[Bench]` attribute:

```mermaid
sequenceDiagram
    participant User as "User"
    participant PowerUp as "PowerUp"
    participant CodeRewriter as "CodeRewriter"
    participant Compiler as "C# Compiler"
    participant Runtime as ".NET Runtime"
    participant Output as "Output"
    
    User->>PowerUp: Write code with [Bench] attribute
    PowerUp->>CodeRewriter: Process source code
    CodeRewriter->>CodeRewriter: Find [Bench] attributes
    CodeRewriter->>CodeRewriter: Generate benchmark wrapper methods
    CodeRewriter->>Compiler: Send modified code
    Compiler->>Runtime: Compile and load
    Runtime->>Runtime: JIT compile method
    Runtime->>Runtime: Warm up (execution)
    Runtime->>Runtime: Measure execution time
    Runtime->>Output: Report benchmark results
    Output->>User: Display results
```

Sources: [src/PowerUp.Core/Compilation/CodeRewriter.cs:69-171]()

## Best Practices

When using PowerUp's custom attributes, consider these best practices:

1. **Performance Attributes**: Use `[Inline]`, `[NoInline]`, `[QuickJIT]`, and `[PGO]` attributes to experiment with different optimization strategies and observe their effect on generated assembly code.

2. **Benchmarking**: 
   - Ensure methods marked with `[Bench]` are deterministic
   - Use appropriate warm-up counts for different method sizes
   - Consider isolating effects by benchmarking specific code paths

3. **Visualization**:
   - Use `[ShowASMDocs]` to understand complex assembly instructions
   - Use `[ShortAddr]` to make assembly listings more readable
   - Use `[ShowGuides]` to trace jump instructions in complex control flow

4. **Attribute Combinations**: Combine attributes for different effects, such as:
   ```csharp
   [Bench(WarmUpCount = 1000, RunCount = 1000)]
   [ShowASMDocs]
   [ShortAddr]
   void MyMethod() { /* code */ }
   ```

Sources: [README.md:46-69](), [src/PowerUp.Core/Compilation/CodeRewriter.cs:244-292]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Tests/PowerUp.Tests.csproj](src/PowerUp.Tests/PowerUp.Tests.csproj)
- [src/PowerUp.Tests/appsettings_tests.json](src/PowerUp.Tests/appsettings_tests.json)

</details>



This guide provides comprehensive information for developers who want to use or contribute to PowerUp. It covers building and running the project, adding new features, and testing procedures. For specific details about using PowerUp's features, see [Overview](#1) and [Architecture](#2).

## Development Environment Setup

Before you can build and work with PowerUp, you need to set up your development environment.

### Prerequisites

- .NET 6.0 SDK or later
- Visual Studio 2019/2022 or Visual Studio Code
- Language-specific toolchains for supported languages:
  - C# and F#: Included with the .NET SDK
  - Go: Go compiler (1.16 or later recommended)
  - Rust: Rust compiler (cargo and rustc)
  - C++: Clang compiler

### Configuration

PowerUp requires proper configuration of compiler paths. Create or modify the `appsettings.json` file with paths to language compilers on your system.

```json
{
  "DotNetCoreDirPathNet6": "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\6.*\\",
  "DotNetCoreDirPathDefault": "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\6.*\\",
  "FSharpCompilerPath": "C:\\Program Files\\dotnet\\sdk\\6.*\\FSharp\\fsc.dll",
  "GOCompilerPath": "D:\\Go\\bin",
  "RustCompilerPath": "C:\\Users\\username\\.cargo\\bin"
}
```

Sources: [src/PowerUp.Tests/appsettings_tests.json:1-16]()

## Building and Running

PowerUp can be built using standard .NET build tools. The solution consists of multiple projects that work together to provide the full functionality.

### Project Structure

The main components of PowerUp are:

```mermaid
graph TD
    subgraph "PowerUp Solution"
        Core["PowerUp.Core"]
        Watcher["PowerUp.Watcher"]
        Tests["PowerUp.Tests"]
    end
    
    Core --> Watcher
    Watcher --> CLI["Command Line Interface"]
    Tests --> Core
    Tests --> Watcher
```

### Building the Solution

To build the solution:

1. Clone the repository
2. Navigate to the repository root
3. Run the following command:

```
dotnet build
```

### Running PowerUp

After building, you can run PowerUp.Watcher to start monitoring and processing source files:

```
dotnet run --project src/PowerUp.Watcher/PowerUp.Watcher.csproj -- [commands]
```

Or using the compiled executable:

```
PowerUp.Watcher.exe [commands]
```

Example command:

```
PowerUp.Watcher.exe -cs D:\path\to\source.cs D:\path\to\output.asm D:\path\to\output.il
```

Sources: [README.md:20-32]()

## System Architecture for Developers

Understanding PowerUp's architecture is essential for developers looking to extend or modify the system.

### Command Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Program as "Program.Main"
    participant Parser as "ConsoleParser"
    participant Watcher as "Language-Specific Watcher"
    participant Compiler as "Compiler"
    participant Decompiler as "Decompiler"
    
    User->>Program: Execute with arguments
    Program->>Parser: Parse arguments
    Parser->>Watcher: Create and configure watcher
    Watcher->>Watcher: Initialize file watching
    loop File Watch Loop
        Watcher->>Watcher: Detect file changes
        Watcher->>Compiler: Compile source
        Compiler-->>Watcher: Return compilation result
        Watcher->>Decompiler: Decompile compiled output
        Decompiler-->>Watcher: Return decompiled assembly
        Watcher->>User: Write output files
    end
```

### Core Components Structure

```mermaid
classDiagram
    class Program {
        +Main(string[] args)
    }
    
    class ConsoleParser {
        +RegisterCommand()
        +Evaluate(string[] args)
    }
    
    class ILanguageWatcher {
        <<interface>>
        +WatchFile(string, string, string)
    }
    
    class CSharpWatcher {
        +WatchFile(string, string, string)
        +DecompileToASM(string)
    }
    
    class FSharpWatcher {
        +WatchFile(string, string, string)
    }
    
    class GoWatcher {
        +WatchFile(string, string, string)
    }
    
    class RustWatcher {
        +WatchFile(string, string, string)
    }
    
    class CppWatcher {
        +WatchFile(string, string, string)
    }
    
    class JitCodeDecompiler {
        +DecompileMethod(MethodInfo)
    }
    
    class ILDecompiler {
        +Decompile(Assembly)
    }
    
    Program --> ConsoleParser
    ConsoleParser --> ILanguageWatcher
    ILanguageWatcher <|-- CSharpWatcher
    ILanguageWatcher <|-- FSharpWatcher
    ILanguageWatcher <|-- GoWatcher
    ILanguageWatcher <|-- RustWatcher
    ILanguageWatcher <|-- CppWatcher
    CSharpWatcher --> JitCodeDecompiler
    CSharpWatcher --> ILDecompiler
```

Sources: [README.md:6-14]()

## Adding New Features

PowerUp is designed to be extensible. Here are guidelines for adding new features to various parts of the system.

### Adding Support for a New Language

To add support for a new programming language:

1. Create a new watcher class that implements the language-specific logic
2. Register the watcher with the command parser
3. Implement the compilation and decompilation pipelines

```mermaid
flowchart TD
    subgraph "Adding New Language Support"
        A["Create New Language Watcher Class"]
        B["Implement WatchFile Method"]
        C["Add Compilation Logic"]
        D["Add Decompilation Logic"]
        E["Register Command in ConsoleParser"]
        F["Update Configuration Handler"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

### Language Watcher Template

When implementing a new language watcher, follow this general structure:

1. Create a class derived from a common base or implementing the watcher interface
2. Implement methods to handle file watching, compilation, and output generation
3. Add support for comment directives and other customization options

Example implementation pattern:

```
public class NewLanguageWatcher
{
    public void WatchFile(string inputFile, string outputAsmFile, string? outputILFile = null)
    {
        // 1. Set up file watcher
        // 2. Implement compilation logic specific to the language
        // 3. Process compilation output and generate assembly output
        // 4. Write formatted output to the specified files
    }
    
    private string CompileSource(string sourceCode)
    {
        // Implement language-specific compilation
    }
    
    private string FormatAssemblyOutput(string rawAssembly)
    {
        // Apply formatting, documentation, guides, etc.
    }
}
```

### Extending the Decompilation System

To add new decompilation features:

1. Identify the appropriate decompiler component to modify
2. Implement the new analysis or visualization feature
3. Update the relevant output formatters
4. Add support for controlling the feature via attributes or comment directives

Sources: [README.md:38-66]()

## Testing PowerUp

PowerUp uses NUnit for testing. When adding new features, you should also add appropriate tests.

### Test Project Structure

The test project is organized to cover various aspects of PowerUp's functionality:

```mermaid
graph TD
    subgraph "Test Categories"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        LanguageTests["Language-Specific Tests"]
    end
    
    subgraph "Test Components"
        CompilerTests["Compiler Tests"]
        ParserTests["Command Parser Tests"]
        WatcherTests["Watcher Tests"]
        FormatterTests["Output Formatter Tests"]
    end
    
    UnitTests --> CompilerTests
    UnitTests --> ParserTests
    IntegrationTests --> WatcherTests
    LanguageTests --> FormatterTests
```

### Running Tests

To run tests:

```
dotnet test src/PowerUp.Tests/PowerUp.Tests.csproj
```

### Adding New Tests

When adding tests for new features:

1. Create test classes in the appropriate test category
2. Use NUnit attributes (`[Test]`, `[TestCase]`, etc.) to define test methods
3. For language features, create tests that exercise the specific language watcher
4. Include tests for edge cases and error handling

### Testing Configuration

The testing project uses a separate configuration file (`appsettings_tests.json`) to avoid impacting your development setup.

Sources: [src/PowerUp.Tests/PowerUp.Tests.csproj:1-28](), [src/PowerUp.Tests/appsettings_tests.json:1-16]()

## Contributing Guidelines

PowerUp is open-source software licensed under the GNU Affero General Public License v3.0.

### Contribution Workflow

1. Fork the repository
2. Create a feature branch
3. Implement your changes with appropriate tests
4. Ensure all tests pass
5. Submit a pull request

### Code Style Guidelines

- Follow existing code style and formatting
- Use meaningful names for classes, methods, and variables
- Comment your code, especially complex logic
- Add appropriate documentation for public APIs

### Documentation

When adding new features:

1. Update the README.md if the feature is user-facing
2. Add inline documentation for APIs
3. Consider updating the wiki for significant features

Sources: [LICENSE:1-662]()

## Troubleshooting Development Issues

### Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Compiler not found | Incorrect path in appsettings.json | Update the compiler path to match your system |
| Decompilation errors | Unsupported language features | Check if the feature is supported or needs implementation |
| File watching not working | File permissions or path issues | Ensure paths are valid and the application has appropriate permissions |
| Output formatting issues | Missing syntax highlighter | Install the recommended x86 assembly syntax highlighter |

### Development Tools

For the best development experience:

1. Install the recommended x86 assembly syntax highlighter for your editor
2. Use a monospace font that supports the special characters used in assembly output (Cascadia Mono recommended)
3. Configure your editor to work with the output formats generated by PowerUp

Sources: [README.md:134-144]()

---

# Page: Building and Running

# Building and Running

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Core/PowerUp.Core.csproj](src/PowerUp.Core/PowerUp.Core.csproj)
- [src/PowerUp.Watcher/PowerUp.Watcher.csproj](src/PowerUp.Watcher/PowerUp.Watcher.csproj)
- [src/PowerUp.Watcher/Program.cs](src/PowerUp.Watcher/Program.cs)
- [src/PowerUp.Watcher/appsettings.json](src/PowerUp.Watcher/appsettings.json)

</details>



This document provides comprehensive instructions for building and running PowerUp, a collection of productivity utilities and decompilation tools that support multiple programming languages. For information about extending PowerUp with new features, see [Adding New Features](#6.2).

## Prerequisites

Before building and running PowerUp, ensure you have the following prerequisites installed:

- **.NET SDK**: PowerUp requires .NET SDK 6.0, 7.0, or 8.0 installed on your system
- **Language-specific compilers**: Depending on which languages you want to use with PowerUp, you'll need:
  - .NET Core runtime (for C# and F#)
  - Go compiler (for Go language support)
  - Rust compiler (for Rust language support)
  - LLVM/Clang (for C++ support)
- **Cascadia Mono font** (recommended): For optimal display of guides and other features in the output

### Environment Setup

PowerUp uses the configuration in `appsettings.json` to locate the required compilers. The file includes wildcard paths that will be automatically resolved to the specific versions installed on your system.

```json
{
  "DotNetCoreDirPathNet3":    "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\3.*",
  "DotNetCoreDirPathNet5":    "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\5.*",
  "DotNetCoreDirPathNet6":    "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\6.*",
  "DotNetCoreDirPathNet7":    "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\7.*",
  "DotNetCoreDirPathDefault": "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\6.*",
  "FSharpCompilerPath":       "C:\\Program Files\\dotnet\\sdk\\6.*\\FSharp\\fsc.dll",
  "GOCompilerPath":           "C:\\Program Files\\Go\\bin",
  "RustCompilerPath":         "C:\\Users\\badam\\.cargo\\bin",
  "CppCompilerPath":          "C:\\Program Files\\LLVM\\bin" 
}
```

Sources: [src/PowerUp.Watcher/appsettings.json:1-16]()

## Building from Source

### Required Tools

- .NET SDK 6.0 or later
- Git (for cloning the repository)

### Build Steps

1. **Clone the repository**:
   ```bash
   git clone https://github.com/badamczewski/PowerUp.git
   cd PowerUp
   ```

2. **Build the solution**:
   ```bash
   dotnet build -c Release
   ```

   This will build both the PowerUp.Core library and the PowerUp.Watcher application.

3. **Navigate to the output directory**:
   ```bash
   cd src/PowerUp.Watcher/bin/Release/net8.0
   ```
   (Replace `net8.0` with your target framework if different)

## Project Structure

The following diagram shows the key components involved in building PowerUp:

```mermaid
graph TD
    subgraph "PowerUp Solution"
        PowerUpCore["PowerUp.Core.csproj"]
        PowerUpWatcher["PowerUp.Watcher.csproj"]
        ExternalDeps["External Dependencies (DiffPlex)"]
    end
    
    PowerUpCore --> |"Referenced by"| PowerUpWatcher
    ExternalDeps --> |"Referenced by"| PowerUpWatcher
    
    PowerUpWatcher --> |"Builds"| WatcherExe["PowerUp.Watcher.exe"]
    
    subgraph "External Dependencies"
        NuGetPkgs["NuGet Packages:
        - BenchmarkDotNet
        - FSharp.Core
        - ICSharpCode.Decompiler
        - Microsoft.CodeAnalysis.CSharp
        - Microsoft.Extensions.Configuration
        - Microsoft.Extensions.Configuration.Json"]
    end
    
    NuGetPkgs --> |"Referenced by"| PowerUpWatcher
```

Sources: [src/PowerUp.Watcher/PowerUp.Watcher.csproj:1-35](), [src/PowerUp.Core/PowerUp.Core.csproj:1-26]()

## Running PowerUp.Watcher

PowerUp.Watcher is the main executable that monitors source files, compiles them, and produces decompiled outputs for analysis.

### Basic Command Syntax

The basic command syntax for running PowerUp.Watcher is:

```
PowerUp.Watcher.exe -[language] [input_file] [output_file1] [output_file2]
```

Where:
- `[language]` is the language code: `cs` (C#), `fs` (F#), `go` (Go), `rs` (Rust), or `cpp` (C++)
- `[input_file]` is the path to your source code file
- `[output_file1]`, `[output_file2]` are paths for output files (.asm, .il, or decompiled source)

### Command Flow

```mermaid
flowchart TD
    Start["Program Start"] --> LoadConfig["Load Configuration"]
    LoadConfig --> RegisterCommands["Register Language Commands"]
    RegisterCommands --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> ValidateConfig["Validate Configuration"]
    
    subgraph "Command Registration"
        CS["Register C# Watcher"]
        FS["Register F# Watcher"]
        GO["Register Go Watcher"]
        RS["Register Rust Watcher"]
        CPP["Register C++ Watcher"]
    end
    
    RegisterCommands --> CS
    RegisterCommands --> FS
    RegisterCommands --> GO
    RegisterCommands --> RS
    RegisterCommands --> CPP
    
    ValidateConfig --> RunWatchers["Run File Watchers"]
    RunWatchers --> Wait["Wait for User Input"]
```

Sources: [src/PowerUp.Watcher/Program.cs:17-77]()

### Language-Specific Commands

PowerUp supports multiple programming languages through dedicated watchers:

| Language Command | Description | Required Output Files |
|-----------------|-------------|------------------------|
| `-cs` | C# watcher | ASM output, IL output (optional), C# output (optional) |
| `-fs` | F# watcher | ASM output, IL output (optional), C# output (optional) |
| `-go` | Go watcher | ASM output |
| `-rs` | Rust watcher | ASM output |
| `-cpp` | C++ watcher | ASM output |

Sources: [src/PowerUp.Watcher/Program.cs:34-57]()

### Examples

#### Running C# Watcher

```
.\PowerUp.Watcher.exe -cs D:\Projects\PowerUp\_code.cs D:\Projects\PowerUp\_out.asm D:\Projects\PowerUp\_out.il
```

#### Running Multiple Watchers Simultaneously

```
.\PowerUp.Watcher.exe -rs D:\Projects\PowerUp\_code.rs D:\Projects\PowerUp\_outRust.asm -go D:\Projects\PowerUp\_code.go D:\Projects\PowerUp\_outGO.asm -cs D:\Projects\PowerUp\_code.cs D:\Projects\PowerUp\_out.asm D:\Projects\PowerUp\_out.il
```

Sources: [README.md:24-32]()

## Configuration

### Configuration Loading Process

PowerUp loads its configuration in the following order:

1. It first reads the `appsettings.json` file from the parent directory of the application.
2. It then attempts to augment wildcards in configuration paths by finding matching directories.
3. Finally, it validates the configuration to ensure all required paths exist.

```mermaid
sequenceDiagram
    participant Program as "Program.Main"
    participant Config as "ConfigurationBuilder"
    participant Utils as "WatcherUtils"
    
    Program->>Config: "Create configuration builder"
    Config->>Config: "SetBasePath(AppContext.BaseDirectory)"
    Config->>Config: "AddJsonFile(\"appsettings.json\")"
    Config->>Program: "Return configuration"
    
    Program->>Program: "TryAugmentConfiguration()"
    loop For each configuration key
        Program->>Utils: "FindDirectoryWithPattern() for wildcards"
        Utils->>Program: "Return resolved path"
    end
    
    Program->>Program: "ValidateConfiguration()"
    loop For each configuration key
        Program->>Program: "Check if path exists"
    end
```

Sources: [src/PowerUp.Watcher/Program.cs:123-185]()

### Customizing Configuration

Modify the `appsettings.json` file to point to the correct compiler paths on your system. The application supports wildcards (`*`) in paths, which will be automatically resolved to the correct version installed.

## Using run.cmd File

For convenience, you can create a `run.cmd` file in the same directory as the PowerUp.Watcher executable. This file should contain the command line arguments you want to use. If present, PowerUp will automatically load and use these arguments.

```
-cs D:\Projects\PowerUp\_code.cs D:\Projects\PowerUp\_out.asm D:\Projects\PowerUp\_out.il
-rs D:\Projects\PowerUp\_code.rs D:\Projects\PowerUp\_outRust.asm
```

Sources: [src/PowerUp.Watcher/Program.cs:97-121]()

## Output Formatting and Appearance

For optimal visualization of the assembly output, install the X86 assembly syntax highlighting extension for your code editor. A modified version of the 13xforever X86 ASM syntax is bundled with the project in the `external/13xforever.language-x86-64-assembly-3.0.0` directory.

Additionally, using the Cascadia Mono font is recommended for proper display of jump guides and other features.

Sources: [README.md:136-143]()

## Troubleshooting

If you encounter issues with PowerUp not finding compilers, check:

1. That the paths in `appsettings.json` are correct for your system
2. That you have installed all necessary compilers
3. The program output for any "[Invalid or Missing]" messages in the configuration validation

If the application doesn't start or crashes, ensure:

1. You have the correct .NET runtime installed
2. All required NuGet packages are restored
3. The command syntax is correct

Sources: [src/PowerUp.Watcher/Program.cs:148-185]()

---

# Page: Adding New Features

# Adding New Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PowerUp.Core/Compilation/CodeRewriter.cs](src/PowerUp.Core/Compilation/CodeRewriter.cs)
- [src/PowerUp.Watcher/WatcherUtils.cs](src/PowerUp.Watcher/WatcherUtils.cs)

</details>



This document provides guidelines for extending PowerUp with new capabilities. It focuses on the key extension points in the system and explains how to implement new features across different components. For information about building and running PowerUp, see [Building and Running](#6.1). For testing new features, see [Testing](#6.3).

## Extension Points Overview

PowerUp is designed with several extension points that allow developers to add new functionality without extensive changes to the core system.

```mermaid
flowchart TB
    subgraph "Extension Points"
        direction TB
        A["Command System"]
        B["Custom Attributes"]
        C["Language Support"]
        D["Output Formatters"]
        E["Decompilation Pipeline"]
    end

    A --> A1["Add new up: directives"]
    A --> A2["Extend command processing"]
    
    B --> B1["Add new C# attributes"]
    B --> B2["Add attribute handlers"]
    
    C --> C1["Create new language watcher"]
    C --> C2["Implement compiler interface"]
    
    D --> D1["Extend assembly output"]
    D --> D2["Add new visualization options"]
    
    E --> E1["Add new decompilation modes"]
    E --> E2["Extend analysis capabilities"]
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:92-105]()

## Adding New Commands

PowerUp uses a command system that allows users to configure compilation and output options through code comments. These commands start with the `up:` prefix and can be found in source files.

### Command Structure

Commands in PowerUp are represented by the `UpCommand` structure:

```mermaid
classDiagram
    class UpCommand {
        +string Name
        +string Description
        +string[] Args
        +static Create(string name, string description)
        +static Create(string name, string description, string[] args)
    }
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:16-29]()

### Steps to Add a New Command

1. **Define the command in the `upCommands` array**:

   Add a new entry to the `upCommands` array in `WatcherUtils.cs` using the `UpCommand.Create()` method. Specify a name (with the `up:` prefix), description, and any required arguments.

2. **Implement command processing**:

   Extend the `SetCommandOptions` method in `WatcherUtils.cs` to handle your new command. This involves adding a new condition to recognize your command and implementing the appropriate logic to modify the `CompilationOptions` object.

3. **Add support for command arguments (if needed)**:

   If your command requires arguments, use the existing `ParseCommandArgument` method to extract them from the command syntax.

### Example: Command Processing Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant WatcherUtils as "WatcherUtils"
    participant CompOpts as "CompilationOptions"
    
    User->>WatcherUtils: Contains "//up:commandName arg=value"
    WatcherUtils->>WatcherUtils: SetCommandOptions(code, options)
    WatcherUtils->>WatcherUtils: Tokenize code
    loop For each token
        WatcherUtils->>WatcherUtils: Check if token matches command
        alt Command found
            WatcherUtils->>WatcherUtils: ParseCommandArgument()
            WatcherUtils->>CompOpts: Set appropriate option
        end
    end
    WatcherUtils-->>User: Updated CompilationOptions
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:221-359]()

## Adding Custom Attributes

PowerUp supports custom C# attributes that can be applied to code elements to modify their behavior or how they are processed. The `CodeRewriter` class is responsible for handling these attributes.

### Attribute Processing System

```mermaid
flowchart LR
    subgraph "Attribute Processing"
        direction TB
        A["Source Code with Attributes"] --> B["CodeRewriter"]
        B --> C{"Attribute Type?"}
        C -->|"Visualization"| D["Set Visualization Options"]
        C -->|"Performance"| E["Set Performance Options"]
        C -->|"Compilation"| F["Transform to .NET Attributes"]
        C -->|"Benchmarking"| G["Generate Benchmark Code"]
    end
```

Sources: [src/PowerUp.Core/Compilation/CodeRewriter.cs:244-298]()

### Steps to Add a New Attribute

1. **Add a case in the `VisitAttributeList` method**:

   Extend the `switch` statement in the `VisitAttributeList` method of `CodeRewriter.cs` to handle your new attribute.

   ```
   case "YourAttributeName":
       // Implement your attribute logic here
       _options.YourOption = true;
       remove = true;  // Remove the attribute from compiled code if needed
       break;
   ```

2. **Add attribute parameters handling (if needed)**:

   If your attribute requires parameters, use the `TryExtractValueFromAttribute<T>` method to extract them.

3. **Apply changes to the compilation options**:

   Update the appropriate properties in the `CompilationOptions` object to reflect the behavior specified by your attribute.

### Custom Attributes for Special Functions

For more complex attributes like those that generate code (e.g., `[Bench]` and `[Run]`), you'll need to:

1. Extend the `VisitLocalFunctionStatement` method to recognize your attribute
2. Implement code generation logic for your attribute
3. Add any necessary helper methods to extract and process attribute parameters

Sources: [src/PowerUp.Core/Compilation/CodeRewriter.cs:60-198]()

## Adding New Language Support

PowerUp supports multiple programming languages through language-specific watchers. To add support for a new language, you'll need to create a new watcher class.

### Language Watcher Architecture

```mermaid
classDiagram
    class LanguageWatcher {
        +WatchFile(string, string, string, string)
        +DecompileToASM(string)
        +ToAsmString(DecompilationUnit)
    }
    
    class CSharpWatcher {
        +WatchFile(string, string, string, string)
        +DecompileToASM(string)
        +ToAsmString(DecompilationUnit)
    }
    
    class NewLanguageWatcher {
        +WatchFile(string, string, string, string)
        +DecompileToASM(string)
        +ToAsmString(DecompilationUnit)
    }
    
    LanguageWatcher <|-- CSharpWatcher
    LanguageWatcher <|-- NewLanguageWatcher
```

### Steps to Add a New Language Watcher

1. **Create a new watcher class**:
   
   Create a new class in the `PowerUp.Watcher` namespace that implements the essential watcher methods (e.g., `WatchFile`, `DecompileToASM`).

2. **Implement compiler integration**:
   
   Use the `StartCompilerProcess` method from `WatcherUtils` to interact with the language's compiler.

   ```csharp
   var (msg, err) = WatcherUtils.StartCompilerProcess(
       $"your-compiler {sourceFile} -o {outputFile}", 
       "error:"  // Error pattern to detect compilation failures
   );
   ```

3. **Implement the file watching loop**:
   
   Implement the file watching mechanism that monitors for changes in source files and triggers compilation and decompilation.

4. **Add command support**:
   
   Implement language-specific commands by extending the `upCommands` array and adding processing logic in `SetCommandOptions`.

5. **Register the watcher with the command system**:
   
   Update the program's command parser to route appropriate commands to your new language watcher.

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:31-89]()

## Adding New Output Formatters

PowerUp provides rich formatting for assembly and IL output. You can extend these capabilities by adding new formatting options.

### Output Formatting System

```mermaid
flowchart TD
    subgraph "Output Formatting Pipeline"
        direction LR
        A["DecompilationUnit"] --> B["AssemblyWriter"]
        B --> C["Format Instructions"]
        C --> D["Add Annotations"]
        D --> E["Generate Output"]
        
        F["Formatting Options"] --> B
        F --> C
        F --> D
    end
    
    subgraph "Extension Points"
        G["New Visualizations"]
        H["Additional Annotations"]
        I["Alternative Formats"]
    end
    
    G --> F
    H --> D
    I --> E
```

### Steps to Add New Output Formatting

1. **Add new formatting options**:
   
   Extend the `CompilationOptions` class with new properties that control your formatting feature.

2. **Add command directives**:
   
   Add a new command in the `upCommands` array and corresponding handling in `SetCommandOptions` to enable users to control your formatting feature.

3. **Implement formatting logic**:
   
   Add the code that implements your formatting in the appropriate writer class (e.g., `AssemblyWriter`).

4. **Add attribute support (optional)**:
   
   Add attribute handling in `CodeRewriter.cs` if you want to allow users to control your formatting with attributes.

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:98-104]()

## Implementing a New Feature: Example Workflow

This section demonstrates the complete workflow for adding a hypothetical feature to PowerUp.

### Example: Adding a "Colored Output" Feature

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Opt as "CompilationOptions"
    participant Cmd as "WatcherUtils"
    participant Attr as "CodeRewriter"
    participant Out as "OutputWriter"
    
    Dev->>Opt: Add ColoredOutput property
    Dev->>Cmd: Add "up:colorOutput" command
    Dev->>Cmd: Update SetCommandOptions()
    Dev->>Attr: Add "[ColorOutput]" attribute handler
    Dev->>Out: Implement colorized formatting
    
    Note over Dev,Out: Feature Implementation Complete
    
    User->>Cmd: Add "//up:colorOutput" in code
    Cmd->>Opt: Set ColoredOutput = true
    Opt->>Out: Pass option during formatting
    Out->>User: Generate colored ASM output
```

### Implementation Steps Table

| Component | File | Action |
|-----------|------|--------|
| CompilationOptions | `PowerUp.Core.Compilation/CompilationOptions.cs` | Add `public bool ColoredOutput { get; set; }` |
| Command Definition | `WatcherUtils.cs` | Add `UpCommand.Create("up:colorOutput", "Used to enable colored output in ASM")` |
| Command Processing | `WatcherUtils.cs` | Add condition in `SetCommandOptions` to set `options.ColoredOutput = true` |
| Attribute Handler | `CodeRewriter.cs` | Add case for `"ColorOutput"` in `VisitAttributeList` |
| Output Formatting | `AssemblyWriter.cs` | Check `options.ColoredOutput` and apply colors in output |

## Best Practices for Adding Features

1. **Maintain consistency** with existing commands and attributes
2. **Document your extensions** both in code and in the wiki
3. **Add tests** for new features (see [Testing](#6.3))
4. **Consider backward compatibility** with existing code and configurations
5. **Follow the established patterns** for similar features in the codebase

## Conclusion

PowerUp provides multiple extension points that allow developers to add new features. By understanding the command system, attribute processing, language watchers, and output formatters, you can extend PowerUp to support new languages, add new analysis capabilities, or enhance the output with additional visualizations.

For more information about testing your new features, refer to the [Testing](#6.3) documentation.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PowerUp.Core/Compilation/CSharpCodeCompiler.cs](src/PowerUp.Core/Compilation/CSharpCodeCompiler.cs)
- [src/PowerUp.Tests/CSharpWatcherTests.cs](src/PowerUp.Tests/CSharpWatcherTests.cs)
- [src/PowerUp.Tests/PowerUp.Tests.csproj](src/PowerUp.Tests/PowerUp.Tests.csproj)
- [src/PowerUp.Tests/appsettings_tests.json](src/PowerUp.Tests/appsettings_tests.json)

</details>



This document explains how to test PowerUp and add new tests to the codebase. It focuses on the current testing infrastructure, test organization, and practices for creating effective tests. For information about building and running PowerUp, see [Building and Running](#6.1). For guidelines on extending PowerUp with new features, see [Adding New Features](#6.2).

## Test Infrastructure Overview

PowerUp uses NUnit as its primary testing framework. Tests are organized in the `PowerUp.Tests` project and focus on verifying the functionality of various components, particularly the language watchers and core decompilation services.

```mermaid
flowchart TD
    subgraph "Test Infrastructure"
        NUnitFramework["NUnit Framework"]
        TestProject["PowerUp.Tests Project"]
        TestConfig["appsettings_tests.json"]
    end

    subgraph "Code Under Test"
        Core["PowerUp.Core"]
        Watcher["PowerUp.Watcher"]
        CompilerServices["Compilation Services"]
        DecompilerServices["Decompilation Services"]
    end

    TestProject --> NUnitFramework
    TestProject --> TestConfig
    TestProject --> Core
    TestProject --> Watcher
    Core --> CompilerServices
    Core --> DecompilerServices
    Watcher --> CompilerServices
    Watcher --> DecompilerServices
```

Sources: [src/PowerUp.Tests/PowerUp.Tests.csproj:1-28](), [src/PowerUp.Tests/CSharpWatcherTests.cs:1-7]()

## Test Project Structure

The `PowerUp.Tests` project is structured to test core components through targeted test classes. The primary focus is currently on the `CSharpWatcher` component, which handles C# code compilation and decompilation.

```mermaid
classDiagram
    class PowerUpTests {
        PowerUp.Tests Namespace
    }
    
    class CSharpWatcherTests {
        +Setup()
        +DecompileToASM_EmptyFunction_ShouldHaveNoErrors()
        +DecompileToASM_EmptyCode_ShouldHaveNoErrors()
        +DecompileToASM_FaultyCode_ShouldHaveErrors()
        +DecompileToASM_EmptyClassLayout_ShouldHaveTypeLayouts()
        +DecompileToASM_EmptyGenericClassLayout_ShouldHaveTypeLayouts()
        +DecompileToASM_EmptyStructLayout_ShouldHaveTypeLayouts()
        +DecompileToASM_EmptyRecordLayout_ShouldHaveTypeLayouts()
        +DecompileToASM_EmptyFunction_ShouldHaveIL()
        +DecompileToASM_EmptyFunction_ShouldHaveOutputSourceCode()
        +DecompileToASM_EmptyFunction_ShouldHaveASM()
    }
    
    PowerUpTests --> CSharpWatcherTests
```

Sources: [src/PowerUp.Tests/CSharpWatcherTests.cs:8-174]()

## Test Configuration

Tests rely on a dedicated configuration file (`appsettings_tests.json`) that specifies paths to language compilers and runtimes. This configuration is loaded at the start of tests to ensure proper environment setup.

```mermaid
flowchart LR
    subgraph "Test Configuration Flow"
        TestSetup["Test Setup"]
        ConfigFile["appsettings_tests.json"]
        EnvVars["Environment Variables"]
        ConfigObject["IConfigurationRoot Object"]
        TestExecution["Test Execution"]
    end
    
    TestSetup --> ConfigFile
    TestSetup --> EnvVars
    ConfigFile --> ConfigObject
    EnvVars --> ConfigObject
    ConfigObject --> TestExecution
```

Sources: [src/PowerUp.Tests/CSharpWatcherTests.cs:12-27](), [src/PowerUp.Tests/appsettings_tests.json:1-17]()

## Test Configuration Settings

The test configuration includes paths to various language compilers and .NET runtime directories. These paths can use wildcards (`*`) which are resolved at runtime to find the correct directories on the test machine.

| Configuration Key | Purpose |
|-------------------|---------|
| DotNetCoreDirPathNet5 | Path to .NET 5 runtime |
| DotNetCoreDirPathNet6 | Path to .NET 6 runtime |
| DotNetCoreDirPathDefault | Default .NET runtime path |
| FSharpCompilerPath | Path to F# compiler |
| GOCompilerPath | Path to Go compiler |
| RustCompilerPath | Path to Rust compiler |

Sources: [src/PowerUp.Tests/appsettings_tests.json:1-17]()

## Test Types and Coverage

The current test suite primarily focuses on testing the C# watcher component, verifying its ability to:

1. Compile and decompile C# code
2. Extract type layouts for different C# types (classes, structs, records)
3. Generate IL and ASM outputs 
4. Handle errors in the source code

```mermaid
flowchart TD
    subgraph "CSharpWatcher Test Types"
        EmptyCode["Empty Code Tests"]
        ErrorHandling["Error Handling Tests"]
        TypeLayout["Type Layout Tests"]
        OutputTests["Output Generation Tests"]
    end
    
    subgraph "CSharpWatcher Methods"
        DecompileToASM["DecompileToASM()"]
        InitializeCompiler["InitializeCsharpCompiler()"]
    end
    
    EmptyCode --> DecompileToASM
    ErrorHandling --> DecompileToASM
    TypeLayout --> DecompileToASM
    OutputTests --> DecompileToASM
    
    DecompileToASM --> InitializeCompiler
```

Sources: [src/PowerUp.Tests/CSharpWatcherTests.cs:63-172]()

## Test Pattern

Tests in PowerUp follow a consistent pattern:

1. Set up the test environment with the proper configuration
2. Initialize the component being tested
3. Execute the component's functionality with specific inputs
4. Assert that the outputs match expected values

```mermaid
sequenceDiagram
    participant Test as "Test Method"
    participant Config as "Configuration"
    participant Watcher as "CSharpWatcher"
    participant Compiler as "CSharpCodeCompiler"
    
    Test->>Config: CreateConfig()
    Config-->>Test: configuration
    Test->>Watcher: new CSharpWatcher(configuration)
    Test->>Watcher: InitializeCsharpCompiler()
    Test->>Watcher: DecompileToASM(sourcecode)
    Watcher->>Compiler: Compile(code, options)
    Compiler-->>Watcher: CompilationUnit
    Watcher-->>Test: DecompilationUnit
    Test->>Test: Assert results
```

Sources: [src/PowerUp.Tests/CSharpWatcherTests.cs:63-172](), [src/PowerUp.Core/Compilation/CSharpCodeCompiler.cs:34-62]()

## Adding New Tests

When adding new tests to PowerUp, follow these guidelines:

1. Create test methods in the appropriate test class or create a new test class for new components
2. Use meaningful test names following the `MethodUnderTest_Scenario_ExpectedResult` pattern
3. Ensure each test runs independently without relying on shared state
4. Focus on testing specific behaviors or edge cases

### Test Method Example

The following example shows how a typical test is structured:

```csharp
[Test]
public void DecompileToASM_EmptyFunction_ShouldHaveNoErrors()
{
    CSharpWatcher watcher = new CSharpWatcher(configuration);
    watcher.InitializeCsharpCompiler();
    var result = watcher.DecompileToASM("void M(){}");
    Assert.IsTrue(result.Errors.Any() == false);
}
```

Sources: [src/PowerUp.Tests/CSharpWatcherTests.cs:63-70]()

## Running Tests

Tests can be run using:

1. Visual Studio's Test Explorer
2. The `dotnet test` command line tool
3. Any NUnit-compatible test runner

When running tests, ensure that the paths in `appsettings_tests.json` are properly configured for your environment or that you have set the appropriate environment variables.

## Configuration Augmentation

Tests support automatic path resolution for wildcards in configuration values. The `TryAugmentConfiguration` method searches for directories or files matching patterns like `6.*` to find the most appropriate version.

```mermaid
flowchart LR
    subgraph "Configuration Resolution"
        ConfigWithWildcards["Configuration With Wildcards"]
        ProcessWildcards["Process Each Key with Wildcards"]
        FindMatching["Find Matching Directory/File"]
        UpdateConfig["Update Configuration Value"]
    end
    
    ConfigWithWildcards --> ProcessWildcards
    ProcessWildcards --> FindMatching
    FindMatching --> UpdateConfig
    UpdateConfig --> |Next Key| ProcessWildcards
```

Sources: [src/PowerUp.Tests/CSharpWatcherTests.cs:29-52]()

## Test Areas for Future Expansion

The current test suite focuses primarily on the C# watcher functionality. Future test expansion should include:

1. Tests for other language watchers (F#, Go, Rust, C++)
2. Tests for the command processing system
3. Integration tests that verify the end-to-end workflow
4. Performance benchmarks

When adding tests for new areas, follow the established patterns and create dedicated test classes for each major component.