<!-- source: DeepWiki mcp.deepwiki.com · repo badamczewski/PowerUp · page 3 Language Support · fetched 2026-11-16 -->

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

