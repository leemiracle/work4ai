<!-- source: DeepWiki mcp.deepwiki.com · repo dafny-lang/dafny · page 3 Compilation System · fetched 2026-11-19 -->

# Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs](Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs)
- [Source/DafnyCore/Backends/Cplusplus/CppCodeGenerator.cs](Source/DafnyCore/Backends/Cplusplus/CppCodeGenerator.cs)
- [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs](Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs)
- [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs](Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs)
- [Source/DafnyCore/Backends/JavaScript/JavaScriptCodeGenerator.cs](Source/DafnyCore/Backends/JavaScript/JavaScriptCodeGenerator.cs)
- [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs](Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs)
- [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Expression.cs](Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Expression.cs)
- [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Statement.cs](Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Statement.cs)
- [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs](Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/c++/bv-truncation.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/c++/bv-truncation.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/c++/bv-truncation.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/c++/bv-truncation.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6014.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6014.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6014.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6014.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/github-issue-5814.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/github-issue-5814.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/github-issue-5814.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/github-issue-5814.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/python/ReservedNames.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/python/ReservedNames.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/python/ReservedNames.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/python/ReservedNames.dfy.expect)
- [docs/dev/news/bitvector-truncation-cpp.fix](docs/dev/news/bitvector-truncation-cpp.fix)

</details>



The Dafny Compilation System is responsible for transforming verified Dafny programs into executable code in various target languages. This process occurs after parsing, type resolution, and verification, translating the verified Abstract Syntax Tree (AST) into equivalent target code while incorporating appropriate runtime and standard libraries.

This page provides a high-level overview. For deeper details, refer to the following child pages:
- [Code Generation Architecture](#3.1) — `SinglePassCodeGenerator` base class, DAST intermediate representation, and `IExecutableBackend` plugin surface.
- [Backend Implementations](#3.2) — Individual backend specifics for C#, Java, Go, Python, JavaScript, C++, and Rust (including the Dafny-written Rust RAST pipeline).
- [Runtime Libraries](#3.3) — Target-specific `DafnyRuntime` libraries and built-in data structures (Sequence, Set, Map, BigInteger).
- [Standard Libraries](#3.4) — `DafnyStandardLibraries`, the `.doo` build process, and standard library modules (Collections, Wrappers, Math, Strings, JSON, Parsers).
- [Libraries, .doo Files and Separate Compilation](#3.5) — The `.doo` file format, translation records, separate verification/compilation, and `AutoExtern` interop generation.

Sources: [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:28-112]()

## Architecture Overview

The compilation subsystem revolves around the `SinglePassCodeGenerator` base class [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:28](), which visits the typed AST nodes once to emit target-language syntax trees.

```mermaid
flowchart TD
    subgraph "Compilation System"
        SinglePassCodeGenerator["SinglePassCodeGenerator<br>Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs"]
        CodeGens["Language-Specific Code Generators"]
        RuntimeLibs["Target Runtime Libraries"]
    end
    
    VerifiedProgram["Verified Dafny Program<br>(AST + Resolution Info)"] --> SinglePassCodeGenerator
    SinglePassCodeGenerator --> CodeGens
    CodeGens --> |"links / includes"| RuntimeLibs
    CodeGens --> CompiledCode["Executable Target Code"]
    
    subgraph "Backends"
        CSharpGen["CsharpCodeGenerator<br>Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs"]
        JavaGen["JavaCodeGenerator<br>Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs"]
        GoGen["GoCodeGenerator<br>Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs"]
        PythonGen["PythonCodeGenerator<br>Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs"]
        CppGen["CppCodeGenerator<br>Source/DafnyCore/Backends/Cplusplus/CppCodeGenerator.cs"]
        JSGen["JavaScriptCodeGenerator<br>Source/DafnyCore/Backends/JavaScript/JavaScriptCodeGenerator.cs"]
    end
    
    CodeGens --- CSharpGen & JavaGen & GoGen & PythonGen & CppGen & JSGen
```

Sources: [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:28-112](), [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:20-32](), [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:21-35](), [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:21-53](), [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:13-41](), [Source/DafnyCore/Backends/Cplusplus/CppCodeGenerator.cs:18-63](), [Source/DafnyCore/Backends/JavaScript/JavaScriptCodeGenerator.cs:21-32]()

## Code Generation Architecture & Backends

Dafny supports multiple active target languages. Each backend inherits from `SinglePassCodeGenerator` and specifies its own `UnsupportedFeatures` set, module separators, and entry point handlers.

For complete architectural details, see [Code Generation Architecture](#3.1) and [Backend Implementations](#3.2).

```mermaid
classDiagram
    class SinglePassCodeGenerator {
        <<abstract>>
        +DafnyOptions Options
        +ErrorReporter Reporter
        +IReadOnlySet~Feature~ UnsupportedFeatures
        #EmitHeader(Program program, ConcreteSyntaxTree wr)
        #EmitBuiltInDecls(SystemModuleManager systemModuleManager, ConcreteSyntaxTree wr)
        +EmitCallToMain(Method mainMethod, string baseName, ConcreteSyntaxTree callToMainTree)
    }
    
    SinglePassCodeGenerator <|-- CsharpCodeGenerator
    SinglePassCodeGenerator <|-- JavaCodeGenerator
    SinglePassCodeGenerator <|-- GoCodeGenerator
    SinglePassCodeGenerator <|-- PythonCodeGenerator
    SinglePassCodeGenerator <|-- CppCodeGenerator
    SinglePassCodeGenerator <|-- JavaScriptCodeGenerator
```

Sources: [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:28-50](), [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:20-29](), [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:21-35](), [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:21-53](), [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:13-41](), [Source/DafnyCore/Backends/Cplusplus/CppCodeGenerator.cs:18-63](), [Source/DafnyCore/Backends/JavaScript/JavaScriptCodeGenerator.cs:21-32]()

## Runtime and Standard Libraries

Executable Dafny programs rely on target-specific runtime libraries providing core immutable data structures (`Sequence`, `Set`, `Map`, `Multiset`), arbitrary-precision integers (`BigInteger`), and runtime type descriptors. 

For further information, see [Runtime Libraries](#3.3) and [Standard Libraries](#3.4).

```mermaid
flowchart LR
    subgraph "Dafny Core Types"
        Seq["Sequence"]
        Set["Set / Multiset"]
        Map["Map"]
        BigInt["BigInteger"]
    end
    
    subgraph "Target Runtimes"
        CS["DafnyRuntimeCsharp"]
        Java["DafnyRuntimeJava"]
        Go["DafnyRuntimeGo"]
        Py["DafnyRuntimePython"]
        Cpp["DafnyRuntimeCpp"]
    end
    
    Seq & Set & Map & BigInt --> CS & Java & Go & Py & Cpp
```

Sources: [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:33-42](), [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:37-44](), [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:30-31](), [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:45-55]()

## Separate Compilation and .doo Files

Dafny supports separate verification and compilation through precompiled module archives (`.doo` files). This allows libraries to be verified once and later linked into client programs across different target languages.

For full details on packaging, translation records, and interop generation, see [Libraries, .doo Files and Separate Compilation](#3.5).

Sources: [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:1-12]()

---

