<!-- source: DeepWiki mcp.deepwiki.com · repo badamczewski/PowerUp · page 2 Architecture · fetched 2026-11-16 -->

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

