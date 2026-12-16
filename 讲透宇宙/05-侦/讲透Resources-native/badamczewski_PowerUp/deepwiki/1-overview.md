<!-- source: DeepWiki mcp.deepwiki.com · repo badamczewski/PowerUp · page 1 Overview · fetched 2026-11-16 -->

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

