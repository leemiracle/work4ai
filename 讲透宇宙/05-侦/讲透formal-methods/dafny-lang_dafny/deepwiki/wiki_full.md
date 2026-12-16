# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE_NOTES.md](RELEASE_NOTES.md)
- [Scripts/dafny](Scripts/dafny)
- [Scripts/quicktest.out](Scripts/quicktest.out)
- [Scripts/quicktest.sh](Scripts/quicktest.sh)
- [Source/DafnyDriver/DafnyDriver.csproj](Source/DafnyDriver/DafnyDriver.csproj)
- [Source/DafnyLanguageServer/DafnyLanguageServer.csproj](Source/DafnyLanguageServer/DafnyLanguageServer.csproj)
- [Source/DafnyRuntime/DafnyRuntime.cs](Source/DafnyRuntime/DafnyRuntime.cs)
- [Source/DafnyRuntime/DafnyRuntime.csproj](Source/DafnyRuntime/DafnyRuntime.csproj)
- [Source/DafnyRuntime/DafnyRuntimeJava/build.gradle](Source/DafnyRuntime/DafnyRuntimeJava/build.gradle)
- [Source/DafnyServer/DafnyHelper.cs](Source/DafnyServer/DafnyHelper.cs)
- [Source/DafnyServer/DafnyServer.csproj](Source/DafnyServer/DafnyServer.csproj)
- [Source/DafnyServer/Server.cs](Source/DafnyServer/Server.cs)
- [Source/DafnyServer/Utilities.cs](Source/DafnyServer/Utilities.cs)
- [Source/DafnyServer/VerificationTask.cs](Source/DafnyServer/VerificationTask.cs)
- [Source/DafnyServer/VersionCheck.cs](Source/DafnyServer/VersionCheck.cs)
- [Source/DafnyTestGeneration/DafnyTestGeneration.csproj](Source/DafnyTestGeneration/DafnyTestGeneration.csproj)
- [Source/Directory.Build.props](Source/Directory.Build.props)
- [docs/Compilation/AutoInitialization.md](docs/Compilation/AutoInitialization.md)
- [docs/Compilation/Boogie.md](docs/Compilation/Boogie.md)
- [docs/Compilation/StringsAndChars.md](docs/Compilation/StringsAndChars.md)
- [docs/Dafny-cheat-sheet.pdf](docs/Dafny-cheat-sheet.pdf)
- [docs/DafnyCheatsheet.docx](docs/DafnyCheatsheet.docx)
- [docs/DafnyCheatsheet.pdf](docs/DafnyCheatsheet.pdf)
- [docs/Installation.md](docs/Installation.md)
- [docs/QuickReference.md](docs/QuickReference.md)
- [docs/images/dafny-logo-230.png](docs/images/dafny-logo-230.png)
- [docs/index.html](docs/index.html)
- [docs/style.css](docs/style.css)
- [docs/toc.md](docs/toc.md)
- [global.json](global.json)

</details>



## Purpose and Scope

Dafny is a verification-aware programming language designed to combine program development with formal verification [README.md:5](). As users write code, Dafny's verifier constantly checks that code meets its specified contracts, significantly reducing the risk of costly late-stage bugs [README.md:5-9](). Once verified, Dafny can compile programs to multiple target languages including C#, Java, Go, Python, JavaScript, and C++/Rust [README.md:5]().

This document serves as a high-level parent overview of the Dafny codebase and system architecture. For in-depth technical details, explore the child pages:
- **Architecture**: High-level architectural overview showing how Parser, Resolver, Verifier, Code Generators, Runtime, and Language Server interact. For details, see [Architecture](#1.1).
- **Getting Started**: Installation, basic CLI and IDE usage, tutorials, and documentation resources. For details, see [Getting Started](#1.2).
- **Key Concepts**: Fundamental Dafny concepts including verification vs. compilation, specifications, ghost code, and the type system. For details, see [Key Concepts](#1.3).
- **Command-Line Interface**: Documentation on the `DafnyDriver` CLI, its commands (`verify`, `build`, `run`, `translate`, `test`), and usage patterns. For details, see [Command-Line Interface](#1.4).

Sources: [README.md:1-37]()

---

## Architecture Overview

The Dafny system integrates user interfaces, core language processing, verification, and code generation pipelines into a cohesive verification and compilation platform [README.md:5](). 

```mermaid
graph TB
    subgraph "Interfaces"
        CLI["DafnyDriver<br/>(Source/DafnyDriver/DafnyDriver.csproj)"]
        LSP["DafnyLanguageServer<br/>(Source/DafnyLanguageServer/DafnyLanguageServer.csproj)"]
    end
    
    subgraph "Core Pipeline"
        Parser["ProgramParser<br/>(Source/DafnyCore/)"]
        Resolver["ProgramResolver<br/>(Source/DafnyCore/)"]
    end
    
    subgraph "Verification"
        BoogieGen["BoogieGenerator<br/>(Source/DafnyCore/)"]
        Engine["ExecutionEngine<br/>(Boogie)"]
    end
    
    subgraph "Compilation"
        CodeGen["SinglePassCodeGenerator<br/>(Source/DafnyPipeline/)"]
        Runtime["DafnyRuntime<br/>(Source/DafnyRuntime/DafnyRuntime.cs)"]
    end
    
    CLI --> Parser
    LSP --> Parser
    Parser --> Resolver
    Resolver --> BoogieGen
    Resolver --> CodeGen
    BoogieGen --> Engine
    CodeGen -.-> Runtime
    
    style CLI fill:#f9f9f9
    style Parser fill:#f9f9f9
    style BoogieGen fill:#f9f9f9
    style CodeGen fill:#f9f9f9
```

Sources: [Source/DafnyDriver/DafnyDriver.csproj:1-50](), [Source/DafnyLanguageServer/DafnyLanguageServer.csproj:1-56]()

For a comprehensive breakdown of these components, data flows, and subsystem interactions, see [Architecture](#1.1).

Sources: [Source/DafnyDriver/DafnyDriver.csproj:1-50](), [Source/DafnyLanguageServer/DafnyLanguageServer.csproj:1-56]()

---

## Getting Started

Getting up and running with Dafny involves installing the compiler toolchain, setting up an IDE (such as Visual Studio Code with the Dafny extension), and exploring built-in tutorials or standard libraries [README.md:32-36](). Dafny binaries are available for multiple platforms [README.md:20](), and the codebase can be built locally using the .NET SDK and MSBuild [Source/Directory.Build.props:1-7]().

```mermaid
graph LR
    Install["Installation<br/>(Binary / VS Code Extension)"] --> IDE["IDE Integration<br/>(DafnyLanguageServer)"]
    IDE --> CLIUsage["CLI Usage<br/>(DafnyDriver)"]
    CLIUsage --> Tutorials["Tutorials & StdLib<br/>(DafnyStandardLibraries)"]
    
    style Install fill:#f9f9f9
    style Tutorials fill:#f9f9f9
```

Sources: [README.md:32-58](), [Source/DafnyLanguageServer/DafnyLanguageServer.csproj:1-56]()

For installation guides, basic CLI usage, editor configurations, and tutorial references, see [Getting Started](#1.2).

Sources: [README.md:32-58](), [docs/Installation.md]()

---

## Key Concepts

Dafny bridges the gap between software engineering and formal methods by integrating specification writing directly into the programming language [README.md:5-13](). Key foundational concepts include the dual nature of verification (proving correctness via SMT solvers) and compilation (producing executable code), explicit contracts (pre- and post-conditions, invariants), ghost code (computations used solely for verification), and a sophisticated type system featuring subset types and datatypes [README.md:11-13]().

```mermaid
graph TD
    Concepts["Key Concepts"] --> Verification["Verification<br/>(Boogie & Z3)"]
    Concepts --> Compilation["Compilation<br/>(Multiple Backends)"]
    Concepts --> Specs["Specifications<br/>(Pre/Post Conditions)"]
    Concepts --> Ghost["Ghost Code<br/>(Verification-only)"]
    
    style Concepts fill:#f9f9f9
    style Verification fill:#f9f9f9
```

Sources: [README.md:5-14]()

For a deep dive into formal specifications, ghost state, type inference, and semantic rules, see [Key Concepts](#1.3).

Sources: [README.md:5-14]()

---

## Command-Line Interface

The Dafny command-line interface, implemented via `DafnyDriver`, provides a rich suite of commands for building, verifying, testing, and translating Dafny programs [README.md:32-36](). Users interact with commands like `dafny verify`, `dafny build`, `dafny run`, and `dafny translate` alongside numerous configuration options for target selection and library inclusion [README.md:32-36]().

```mermaid
graph LR
    Driver["DafnyDriver<br/>(Source/DafnyDriver/)"] --> Verify["verify"]
    Driver --> Build["build"]
    Driver --> Run["run"]
    Driver --> Translate["translate"]
    Driver --> Test["test"]
    
    style Driver fill:#f9f9f9
    style Verify fill:#f9f9f9
```

Sources: [Source/DafnyDriver/DafnyDriver.csproj:1-50](), [README.md:32-36]()

For complete documentation on CLI commands, arguments, option flags (`--target`, `--library`, `--standard-libraries`), and usage patterns, see [Command-Line Interface](#1.4).

Sources: [Source/DafnyDriver/DafnyDriver.csproj:1-50](), [README.md:32-36]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/DafnyMain.cs](Source/DafnyCore/DafnyMain.cs)
- [Source/DafnyCore/Pipeline/Compilation.cs](Source/DafnyCore/Pipeline/Compilation.cs)
- [Source/DafnyCore/Pipeline/ResolutionResult.cs](Source/DafnyCore/Pipeline/ResolutionResult.cs)
- [Source/DafnyCore/Pipeline/TextDocumentLoader.cs](Source/DafnyCore/Pipeline/TextDocumentLoader.cs)
- [Source/DafnyDriver/CliCompilation.cs](Source/DafnyDriver/CliCompilation.cs)
- [Source/DafnyDriver/Commands/BuildCommand.cs](Source/DafnyDriver/Commands/BuildCommand.cs)
- [Source/DafnyDriver/Commands/ResolveCommand.cs](Source/DafnyDriver/Commands/ResolveCommand.cs)
- [Source/DafnyDriver/Commands/RunCommand.cs](Source/DafnyDriver/Commands/RunCommand.cs)
- [Source/DafnyDriver/Commands/TestCommand.cs](Source/DafnyDriver/Commands/TestCommand.cs)
- [Source/DafnyDriver/Commands/TranslateCommand.cs](Source/DafnyDriver/Commands/TranslateCommand.cs)
- [Source/DafnyDriver/Commands/VerifyCommand.cs](Source/DafnyDriver/Commands/VerifyCommand.cs)
- [Source/DafnyLanguageServer.Test/Synchronization/TestFiles/A.dfy](Source/DafnyLanguageServer.Test/Synchronization/TestFiles/A.dfy)
- [Source/DafnyLanguageServer.Test/Synchronization/TestFiles/B.dfy](Source/DafnyLanguageServer.Test/Synchronization/TestFiles/B.dfy)
- [Source/DafnyLanguageServer.Test/Various/CancelVerificationTest.cs](Source/DafnyLanguageServer.Test/Various/CancelVerificationTest.cs)
- [Source/DafnyLanguageServer/Caching/PruneIfNotUsedSinceLastPruneCache.cs](Source/DafnyLanguageServer/Caching/PruneIfNotUsedSinceLastPruneCache.cs)
- [Source/DafnyLanguageServer/Language/CacheExtensions.cs](Source/DafnyLanguageServer/Language/CacheExtensions.cs)
- [Source/DafnyLanguageServer/Language/CachingParser.cs](Source/DafnyLanguageServer/Language/CachingParser.cs)
- [Source/DafnyLanguageServer/Language/CachingResolver.cs](Source/DafnyLanguageServer/Language/CachingResolver.cs)
- [Source/DafnyLanguageServer/Language/DafnyLangParser.cs](Source/DafnyLanguageServer/Language/DafnyLangParser.cs)
- [Source/DafnyLanguageServer/Language/Symbols/DafnyLangSymbolResolver.cs](Source/DafnyLanguageServer/Language/Symbols/DafnyLangSymbolResolver.cs)
- [Source/DafnyLanguageServer/Language/Symbols/SymbolTableFactory.cs](Source/DafnyLanguageServer/Language/Symbols/SymbolTableFactory.cs)
- [Source/DafnyLanguageServer/Workspace/SymbolGuesser.cs](Source/DafnyLanguageServer/Workspace/SymbolGuesser.cs)
- [Source/DafnyPipeline.Test/RelativePaths.cs](Source/DafnyPipeline.Test/RelativePaths.cs)

</details>



This document describes the high-level architecture of the Dafny system, detailing how the core components—including the parser, resolver, verifier, code generators, runtime system, and language server—interact during parsing, type resolution, verification, and compilation. For information about getting started with using Dafny, see [Getting Started](#1.2). For details about key concepts in Dafny, see [Key Concepts](#1.3).

## System Overview

Dafny is a verification-aware programming language whose architecture is split between a robust CLI driver layer (`CliCompilation`) and a reactive, asynchronous core compilation pipeline (`Compilation`) [Source/DafnyCore/Pipeline/Compilation.cs:35-114] [Source/DafnyDriver/CliCompilation.cs:27-101]. 

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "Dafny Driver / CLI"
        VerifyCommand["VerifyCommand<br>(Source/DafnyDriver/Commands/VerifyCommand.cs)"] --> CliComp["CliCompilation<br>(Source/DafnyDriver/CliCompilation.cs)"]
        RunCommand["RunCommand<br>(Source/DafnyDriver/Commands/RunCommand.cs)"] --> CliComp
        TranslateCommand["TranslateCommand<br>(Source/DafnyDriver/Commands/TranslateCommand.cs)"] --> CliComp
    end

    subgraph "Core Compilation Pipeline"
        CliComp --> Compilation["Compilation<br>(Source/DafnyCore/Pipeline/Compilation.cs)"]
        Compilation --> TextDocLoader["TextDocumentLoader<br>(Source/DafnyCore/Pipeline/TextDocumentLoader.cs)"]
        Compilation --> Verifier["DafnyProgramVerifier"]
        Compilation --> Engine["ExecutionEngine<br>(Boogie)"]
    end

    subgraph "Language Server Protocol"
        LspServer["DafnyLangParser & DafnyLangSymbolResolver"] --> Compilation
    end

    Compilation --> Runtime["Runtime & Standard Libraries<br>(DafnyMain.cs)"]
```

Sources: [Source/DafnyDriver/Commands/VerifyCommand.cs:17-82](), [Source/DafnyCore/Pipeline/Compilation.cs:35-114](), [Source/DafnyDriver/CliCompilation.cs:27-101](), [Source/DafnyCore/DafnyMain.cs:19-101]()

## Verification Pipeline

The verification pipeline handles parsing, symbol resolution, type checking, Boogie translation, and SMT solving via Z3. 

```mermaid
flowchart TD
    DafnyFiles["Dafny Files (.dfy)"] --> TextLoader["TextDocumentLoader.ParseAsync<br>(Source/DafnyCore/Pipeline/TextDocumentLoader.cs)"]
    TextLoader --> Parser["DafnyLangParser<br>(Source/DafnyLanguageServer/Language/DafnyLangParser.cs)"]
    Parser --> AST["Program AST"]
    
    AST --> Resolver["DafnyLangSymbolResolver<br>(Source/DafnyLanguageServer/Language/Symbols/DafnyLangSymbolResolver.cs)"]
    Resolver --> ProgramResolver["ProgramResolver<br>(Source/DafnyCore/DafnyMain.cs)"]
    ProgramResolver --> ResolvedAST["Resolved Program AST"]
    
    ResolvedAST --> Verifier["DafnyProgramVerifier"]
    Verifier --> BoogieGen["Boogie Generator"]
    BoogieGen --> Engine["ExecutionEngine<br>(Boogie)"]
    Engine --> Z3["Z3 SMT Solver"]
    Z3 --> Results["CanVerifyResult / Verification Results"]
```

Sources: [Source/DafnyCore/Pipeline/Compilation.cs:35-114](), [Source/DafnyDriver/CliCompilation.cs:27-101](), [Source/DafnyCore/DafnyMain.cs:19-101](), [Source/DafnyLanguageServer/Language/DafnyLangParser.cs:19-51](), [Source/DafnyLanguageServer/Language/Symbols/DafnyLangSymbolResolver.cs:16-63](), [Source/DafnyCore/Pipeline/TextDocumentLoader.cs:20-90]()

The key stages of the verification pipeline are managed asynchronously through `Compilation`:
1. **Document Loading and Parsing**: `TextDocumentLoader` offloads parsing tasks to `DafnyLangParser` or `ProgramParser` using `DafnyMain.LargeStackFactory` to prevent stack overflows on deep syntax trees [Source/DafnyCore/Pipeline/TextDocumentLoader.cs:20-40].
2. **Symbol Resolution**: `DafnyLangSymbolResolver` or `ProgramResolver` performs name resolution, scope analysis, and type checking (`ProgramResolver.Resolve`) [Source/DafnyCore/DafnyMain.cs:84-101] [Source/DafnyLanguageServer/Language/Symbols/DafnyLangSymbolResolver.cs:35-62].
3. **Verification**: `DafnyProgramVerifier` translates the resolved AST into Boogie verification conditions, which are checked by `ExecutionEngine` and Z3 [Source/DafnyDriver/CliCompilation.cs:27-101].

Sources: [Source/DafnyCore/Pipeline/Compilation.cs:35-114](), [Source/DafnyDriver/CliCompilation.cs:27-101](), [Source/DafnyCore/DafnyMain.cs:19-101](), [Source/DafnyLanguageServer/Language/TextDocumentLoader.cs:20-90]()

## Compilation System

Dafny compiles verified programs into target languages using the `TranslateCommand` and language-specific code generators extending `SinglePassCodeGenerator` [Source/DafnyDriver/Commands/TranslateCommand.cs:8-54].

```mermaid
flowchart TD
    ResolvedAST["Resolved Program AST"] --> TranslateCmd["TranslateCommand<br>(Source/DafnyDriver/Commands/TranslateCommand.cs)"]
    TranslateCmd --> Backends["IExecutableBackend Plugins"]
    
    Backends --> CSharp["CsharpCodeGenerator"]
    Backends --> Java["JavaCodeGenerator"]
    Backends --> Go["GoCodeGenerator"]
    Backends --> Python["PythonCodeGenerator"]
    Backends --> JS["JavaScriptCodeGenerator"]
    Backends --> Rust["DafnyToRustCompiler"]
    Backends --> Cpp["CppCodeGenerator"]
```

Sources: [Source/DafnyDriver/Commands/TranslateCommand.cs:8-54]()

| Target Language | Backend Class | Features / Notes |
|-----------------|---------------|------------------|
| C# | `CsharpCodeGenerator` | Full feature support |
| Java | `JavaCodeGenerator` | Supports core structures and object translation |
| Go | `GoCodeGenerator` | Generates idiomatic Go packages |
| Python | `PythonCodeGenerator` | Translates constructs to Python scripts |
| JavaScript | `JavaScriptCodeGenerator` | Target for web runtimes |
| Rust | `DafnyToRustCompiler` | RAST pipeline support |
| C++ | `CppCodeGenerator` | Native compilation target |

Sources: [Source/DafnyDriver/Commands/TranslateCommand.cs:8-54]()

## Runtime System

The runtime libraries provide core built-in data structures (sequences, sets, maps, multisets, and big integers) across all supported compilation targets. Standard library modules are embedded as `.doo` files and loaded via `DafnyMain.StandardLibrariesDooUri` [Source/DafnyCore/DafnyMain.cs:19-29].

```mermaid
flowchart TD
    EmbeddedDoo["DafnyMain.StandardLibrariesDooUri<br>(Source/DafnyCore/DafnyMain.cs)"] --> TargetSpecific["Target-Specific Doo URIs<br>(cs, java, go, py, js, notarget)"]
    TargetSpecific --> Compilation["Compilation Pipeline"]
    Compilation --> RuntimeSupport["Target Runtime Libraries"]
```

Sources: [Source/DafnyCore/DafnyMain.cs:19-29]()

Sources: [Source/DafnyCore/DafnyMain.cs:19-29]()

## Language Server

The Dafny Language Server implements the Language Server Protocol (LSP) for interactive development. It coordinates parsing (`DafnyLangParser`), resolution (`DafnyLangSymbolResolver`), and symbol table construction (`SymbolTableFactory`) [Source/DafnyLanguageServer/Language/DafnyLangParser.cs:19-51] [Source/DafnyLanguageServer/Language/Symbols/DafnyLangSymbolResolver.cs:16-63] [Source/DafnyLanguageServer/Language/Symbols/SymbolTableFactory.cs:17-57].

```mermaid
graph TD
    LSPClient["IDE Client (LSP)"] <--> Server["DafnyLanguageServer"]
    Server --> Parser["DafnyLangParser<br>(Source/DafnyLanguageServer/Language/DafnyLangParser.cs)"]
    Server --> Resolver["DafnyLangSymbolResolver<br>(Source/DafnyLanguageServer/Language/Symbols/DafnyLangSymbolResolver.cs)"]
    Resolver --> SymTable["SymbolTableFactory<br>(Source/DafnyLanguageServer/Language/Symbols/SymbolTableFactory.cs)"]
    SymTable --> IdeFeatures["Diagnostics, Hover, Goto-Definition, Completion"]
```

Sources: [Source/DafnyLanguageServer/Language/DafnyLangParser.cs:19-51](), [Source/DafnyLanguageServer/Language/Symbols/DafnyLangSymbolResolver.cs:16-63](), [Source/DafnyLanguageServer/Language/Symbols/SymbolTableFactory.cs:17-57]()

Sources: [Source/DafnyLanguageServer/Language/DafnyLangParser.cs:19-51](), [Source/DafnyLanguageServer/Language/Symbols/DafnyLangSymbolResolver.cs:16-63](), [Source/DafnyLanguageServer/Language/Symbols/SymbolTableFactory.cs:17-57]()

## Command-Line Interface

The CLI driver parses user commands via `System.CommandLine` integration in classes like `VerifyCommand`, `RunCommand`, and `TranslateCommand`, orchestrating execution through `CliCompilation` [Source/DafnyDriver/Commands/VerifyCommand.cs:17-46] [Source/DafnyDriver/Commands/RunCommand.cs:52-70] [Source/DafnyDriver/Commands/TranslateCommand.cs:25-54] [Source/DafnyDriver/CliCompilation.cs:27-101].

```mermaid
flowchart TD
    CLI["DafnyDriver Entry Point"] --> Verify["VerifyCommand<br>(VerifyCommand.cs)"]
    CLI --> Run["RunCommand<br>(RunCommand.cs)"]
    CLI --> Translate["TranslateCommand<br>(TranslateCommand.cs)"]
    
    Verify --> CliComp["CliCompilation<br>(CliCompilation.cs)"]
    Run --> CliComp
    Translate --> CliComp
    
    CliComp --> Compilation["Compilation Pipeline"]
```

Sources: [Source/DafnyDriver/Commands/VerifyCommand.cs:17-46](), [Source/DafnyDriver/Commands/RunCommand.cs:52-70](), [Source/DafnyDriver/Commands/TranslateCommand.cs:25-54](), [Source/DafnyDriver/CliCompilation.cs:27-101]()

Sources: [Source/DafnyDriver/Commands/VerifyCommand.cs:17-46](), [Source/DafnyDriver/Commands/RunCommand.cs:52-70](), [Source/DafnyDriver/Commands/TranslateCommand.cs:25-54](), [Source/DafnyDriver/CliCompilation.cs:27-101]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [Scripts/dafny](Scripts/dafny)
- [Scripts/quicktest.out](Scripts/quicktest.out)
- [Scripts/quicktest.sh](Scripts/quicktest.sh)
- [docs/Compilation/AutoInitialization.md](docs/Compilation/AutoInitialization.md)
- [docs/Compilation/Boogie.md](docs/Compilation/Boogie.md)
- [docs/Compilation/Go.md](docs/Compilation/Go.md)
- [docs/Compilation/ReferenceTypes.md](docs/Compilation/ReferenceTypes.md)
- [docs/Compilation/StringsAndChars.md](docs/Compilation/StringsAndChars.md)
- [docs/Dafny-cheat-sheet.pdf](docs/Dafny-cheat-sheet.pdf)
- [docs/DafnyCheatsheet.docx](docs/DafnyCheatsheet.docx)
- [docs/DafnyCheatsheet.pdf](docs/DafnyCheatsheet.pdf)
- [docs/DafnyRef/README.md](docs/DafnyRef/README.md)
- [docs/Installation.md](docs/Installation.md)
- [docs/OnlineTutorial/Lemmas.md](docs/OnlineTutorial/Lemmas.md)
- [docs/OnlineTutorial/Modules.md](docs/OnlineTutorial/Modules.md)
- [docs/OnlineTutorial/Sequences.md](docs/OnlineTutorial/Sequences.md)
- [docs/OnlineTutorial/Sets.md](docs/OnlineTutorial/Sets.md)
- [docs/OnlineTutorial/Termination.md](docs/OnlineTutorial/Termination.md)
- [docs/OnlineTutorial/ValueTypes.md](docs/OnlineTutorial/ValueTypes.md)
- [docs/OnlineTutorial/guide.md](docs/OnlineTutorial/guide.md)
- [docs/QuickReference.md](docs/QuickReference.md)
- [docs/images/dafny-logo-230.png](docs/images/dafny-logo-230.png)
- [docs/index.html](docs/index.html)
- [docs/style.css](docs/style.css)
- [docs/toc.md](docs/toc.md)

</details>



This page provides practical technical instructions for installing Dafny, setting up IDE and CLI environments, executing basic workflows, and utilizing documentation resources. Dafny is a verification-aware programming language that requires a .NET runtime and a backend SMT solver (Z3) to check formal specifications against implementations [README.md:5](), [docs/Installation.md:15-20](). For architectural details regarding how Dafny components interact, see [Architecture](#1.1). For an overview of Dafny's type system and verification semantics, see [Key Concepts](#1.3).

Sources: [README.md:1-82](), [docs/Installation.md:1-156]()

## Installation Options

Dafny can be deployed via several integration channels depending on the user's development workflow:

| Installation Method | Target Environment | Core Components |
|-------------------|-------------------|-----------------|
| **VS Code Extension** | Interactive IDE (`dafny-lang.ide-vscode`) | `DafnyLanguageServer`, Verifier, Compilers |
| **Binary Release** | Command-line (`dafny` CLI) | `DafnyDriver`, Verifier, Compilers |
| **Source Build** | Local contributor workspace | Full compiler pipeline & test suite |

System requirements mandate a host capable of executing .NET 8.0 artifacts and the bundled Z3 solver binary [docs/Installation.md:15-20]().

Sources: [docs/Installation.md:1-156]()

### Installing the VS Code Extension

The primary interactive interface is the Visual Studio Code extension (`dafny-lang.ide-vscode`), which communicates with the language server [docs/Installation.md:86-93]().

**Installation Workflow:**
1. Install [Visual Studio Code](https://code.visualstudio.com/) [docs/Installation.md:86-88()].
2. On Linux or macOS, install .NET 8.0 SDK [docs/Installation.md:89()].
3. Open the Extensions view (`Ctrl+P` or `⌘P`) and execute `ext install dafny-lang.ide-vscode` [docs/Installation.md:90()].
4. Open any `.dfy` file; the extension prompts to download the appropriate language server binaries [docs/Installation.md:91-92()].

Sources: [docs/Installation.md:86-93]()

### Installing CLI Binaries

Command-line utilities are distributed via GitHub releases for Windows, Linux, and macOS [docs/Installation.md:108-112()].

1. Download the platform-specific archive from the GitHub releases page [docs/Installation.md:122]().
2. Extract the archive into an empty target directory [docs/Installation.md:135(), docs/Installation.md:150()].
3. Ensure the containing directory or the `dafny` executable path is registered in the system `PATH`.

Target language compilers (such as `dotnet`, `javac`, `go`, `python3`, or `node`) must be installed separately if compilation beyond verification is required [docs/Installation.md:31-76()].

Sources: [docs/Installation.md:108-156]()

## User Interface & Code Entity Architecture

The following diagram bridges high-level user interfaces to the specific code entities and driver classes within the Dafny codebase:

```mermaid
graph TB
    subgraph "UserSpace"
        VSCode["VS Code IDE"]
        CLI["Command Line Interface"]
    end

    subgraph "EntryPointCodeSpace"
        LSP["DafnyLanguageServer"]
        Driver["DafnyDriver"]
    end

    subgraph "CorePipelineSpace"
        Parser["Parser (Dafny.atg)"]
        Resolver["ModuleResolver"]
        Verifier["BoogieGenerator"]
        CodeGen["SinglePassCodeGenerator"]
    end

    VSCode -->|"LSP protocol"| LSP
    CLI -->|"Invokes entry point"| Driver

    LSP --> Parser
    Driver --> Parser

    Parser --> Resolver
    Resolver --> Verifier
    Resolver --> CodeGen

    style VSCode fill:#f9f9f9
    style LSP fill:#f9f9f9
    style Verifier fill:#f9f9f9
```

*Figure 1: Mapping user interaction points to underlying Dafny driver and language server classes.*

Sources: [README.md:32-36](), [docs/Installation.md:86-93]()

## Your First Dafny Program

A Dafny source file (`.dfy`) contains declarations of types, methods, and functions [QuickReference.md:9-16](). Below is a simple method implementing absolute value computation with pre- and post-conditions [docs/OnlineTutorial/guide.md:158-167]():

```dafny
method Abs(x: int) returns (y: int)
  ensures 0 <= y
  ensures y == x || y == -x
{
  if x < 0 {
    return -x;
  } else {
    return x;
  }
}

method Main() {
  var result := Abs(-5);
  print "Abs(-5) = ", result, "\n";
}
```

### Verifying and Executing via CLI

The Dafny CLI (`dafny`) exposes several subcommands (`verify`, `build`, `run`, `translate`) [Scripts/quicktest.sh:21-45]().

```mermaid
graph LR
    Source["Example.dfy"]

    Source -->|"dafny verify"| Verify["Verification Engine"]
    Source -->|"dafny build -t:cs"| Build["SinglePassCodeGenerator"]
    Source -->|"dafny run -t:py"| Run["Execution Pipeline"]

    Verify -->|"Z3 SMT Check"| VOut["Verified / Errors"]
    Build -->|"Assembly Generation"| BOut["Example.dll"]
    Run -->|"Translate and Execute"| ROut["Standard Output"]

    style Verify fill:#f9f9f9
    style Build fill:#f9f9f9
    style Run fill:#f9f9f9
```

*Figure 2: CLI command execution mapping to internal compiler and verifier subsystems.*

Common CLI operations tested in validation scripts [Scripts/quicktest.sh:21-45]():
- Verify static correctness without compilation:
  ```bash
  dafny verify a.dfy
  ```
- Compile and run targeting C#, JavaScript, Java, Go, Python, or Rust [Scripts/quicktest.sh:35-45]():
  ```bash
  dafny run -t:cs c.dfy
  dafny run -t:py c.dfy
  ```
- Build target assemblies [Scripts/quicktest.sh:53-70]():
  ```bash
  dafny build -t:go c.dfy
  ```

Sources: [Scripts/quicktest.sh:1-75](), [docs/OnlineTutorial/guide.md:158-167]()

## IDE Integration Details

The modern IDE integration relies on the `DafnyLanguageServer` executing Language Server Protocol (LSP) handlers. The server constructs an `IdeState`, manages incremental document parsing via `ModuleResolver`, and feeds proof obligations into the execution engine [docs/Installation.md:86-93]().

### Supported Editors
- **Visual Studio Code**: via `dafny-lang.ide-vscode` [docs/Installation.md:90-92()]
- **Emacs**: via `boogie-friends` package and `flycheck-dafny-executable` configuration [docs/Installation.md:94-102()]
- **Helix / Neovim**: via standard LSP client configurations pointing to the language server binary.

Sources: [docs/Installation.md:86-105]()

## Documentation and Learning Resources

- **Online Tutorial**: [Getting Started with Dafny: A Guide](docs/OnlineTutorial/guide.md) [docs/toc.md:36()]
- **Quick Reference**: [Dafny Quick Reference](docs/QuickReference.md) [docs/toc.md:23()]
- **Reference Manual**: [Dafny Reference Manual](docs/DafnyRef/README.md) [docs/toc.md:27()]
- **Standard Libraries**: Verified collections and utility modules under `Source/DafnyStandardLibraries/` [README.md:54()]

Sources: [README.md:40-58](), [docs/toc.md:1-65]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Compilation/Go.md](docs/Compilation/Go.md)
- [docs/Compilation/ReferenceTypes.md](docs/Compilation/ReferenceTypes.md)
- [docs/DafnyRef/Attributes.md](docs/DafnyRef/Attributes.md)
- [docs/DafnyRef/DafnyRef.md](docs/DafnyRef/DafnyRef.md)
- [docs/DafnyRef/Expressions.md](docs/DafnyRef/Expressions.md)
- [docs/DafnyRef/Grammar.md](docs/DafnyRef/Grammar.md)
- [docs/DafnyRef/Introduction.md](docs/DafnyRef/Introduction.md)
- [docs/DafnyRef/Modules.md](docs/DafnyRef/Modules.md)
- [docs/DafnyRef/Programs.md](docs/DafnyRef/Programs.md)
- [docs/DafnyRef/README.md](docs/DafnyRef/README.md)
- [docs/DafnyRef/Refinement.md](docs/DafnyRef/Refinement.md)
- [docs/DafnyRef/Specifications.md](docs/DafnyRef/Specifications.md)
- [docs/DafnyRef/Statements.md](docs/DafnyRef/Statements.md)
- [docs/DafnyRef/SyntaxTests.md](docs/DafnyRef/SyntaxTests.md)
- [docs/DafnyRef/Topics.md](docs/DafnyRef/Topics.md)
- [docs/DafnyRef/Types.md](docs/DafnyRef/Types.md)
- [docs/DafnyRef/UserGuide.md](docs/DafnyRef/UserGuide.md)
- [docs/OnlineTutorial/Lemmas.md](docs/OnlineTutorial/Lemmas.md)
- [docs/OnlineTutorial/Modules.md](docs/OnlineTutorial/Modules.md)
- [docs/OnlineTutorial/Sequences.md](docs/OnlineTutorial/Sequences.md)
- [docs/OnlineTutorial/Sets.md](docs/OnlineTutorial/Sets.md)
- [docs/OnlineTutorial/Termination.md](docs/OnlineTutorial/Termination.md)
- [docs/OnlineTutorial/ValueTypes.md](docs/OnlineTutorial/ValueTypes.md)
- [docs/OnlineTutorial/guide.md](docs/OnlineTutorial/guide.md)

</details>



## Purpose and Scope

This document explains the fundamental concepts of Dafny that distinguish it from traditional programming languages. Dafny combines programming with formal verification, allowing you to write code that is proven correct against its specifications. Understanding these key concepts is essential for working with the Dafny codebase and language. For installation and basic usage, see [Getting Started](#1.2). For deep details on how verification is implemented, see [Verification System](#2).

Sources: [docs/DafnyRef/UserGuide.md:13-22](), [docs/OnlineTutorial/guide.md:11-42]()

---

## Verification vs Compilation

Dafny has a dual nature: it both *verifies* code for correctness via formal mathematical proofs and *compiles* it to executable programs across multiple target languages [docs/DafnyRef/UserGuide.md:13-20](). 

### The Two Paths Through Dafny

```mermaid
flowchart LR
    Source["DafnySource<br/>(.dfy files)"]
    Parse["Parser<br/>(Coco/R)"]
    Resolve["ModuleResolver<br/>(PreTypeResolver)"]
    
    Source --> Parse
    Parse --> Resolve
    
    Resolve --> VerificationPath["Verification Path"]
    Resolve --> CompilationPath["Compilation Path"]
    
    VerificationPath --> BoogieGen["BoogieGenerator.cs"]
    BoogieGen --> Boogie["Boogie Program"]
    Boogie --> Z3["Z3 SMT Solver"]
    Z3 --> VerificationResult["Verification Result<br/>(Proof of Correctness)"]
    
    CompilationPath --> CodeGen["SinglePassCodeGenerator<br/>(Backends)"]
    CodeGen --> TargetCode["Target Language Code"]
    TargetCode --> Executable["Executable Program"]
    
    Ghost["Ghost Code<br/>(Specifications, Lemmas)"] -.->|"used only in"| VerificationPath
    Ghost -.->|"erased from"| CompilationPath
```
*Diagram 1: Dual verification and compilation pipeline mapping user concepts to internal compiler classes like `BoogieGenerator` and `SinglePassCodeGenerator`.*

Sources: [docs/DafnyRef/UserGuide.md:13-20](), [docs/DafnyRef/Topics.md:193-212]()

### What Gets Verified vs What Gets Compiled

| Element | Verification Path | Compilation Path |
|---------|-------------------|------------------|
| **Method bodies** | Checked against specifications | Translated to target language |
| **Function bodies** | Used in logical formulas | Translated (if non-ghost) |
| **Specifications** (`requires`, `ensures`) | Checked by verifier | Erased completely |
| **Assertions** (`assert`) | Must be proven by solver | Erased completely |
| **Ghost code** (`ghost var`, lemmas) | Used extensively in proofs | Erased completely |
| **Non-ghost code** | Verified for safety & functional correctness | Compiled to executable output |

Sources: [docs/DafnyRef/UserGuide.md:13-22](), [docs/DafnyRef/Topics.md:193-212](), [docs/DafnyRef/Programs.md:112-114]()

---

## Specifications

Specifications describe logical properties of code elements without prescribing implementation details [docs/DafnyRef/Specifications.md:1-6](). Dafny checks statically that implementations satisfy these logical annotations.

### Core Specification Constructs

* **Preconditions** (`requires`): Conditions that must hold when a method, function, lambda, or iterator is called [docs/DafnyRef/Specifications.md:34-48]().
* **Postconditions** (`ensures`): Conditions guaranteed to hold upon successful completion of a method, function, or iterator [docs/DafnyRef/Specifications.md:65-75]().
* **Loop Invariants** (`invariant`): Properties that must hold at the entry of a loop and be preserved across every iteration.
* **Frame Specifications** (`reads`, `modifies`): Explicit declarations of heap locations that a method or function is permitted to read or modify [docs/DafnyRef/Specifications.md:1-6]().

```dafny
method Divide(x: int, y: int) returns (q: int)
  requires y != 0
  ensures q * y <= x < (q + 1) * y
{
  q := x / y;
}
```
Sources: [docs/DafnyRef/Specifications.md:1-86](), [docs/OnlineTutorial/guide.md:130-167]()

---

## Ghost Code

Ghost code exists solely for verification and specification purposes and is entirely erased during compilation [docs/DafnyRef/Programs.md:112-114](). 

```mermaid
graph TD
    GhostElements["Ghost Code Entities"]
    
    GhostElements --> GhostVar["Ghost Variables<br/>(ghost var)"]
    GhostElements --> GhostMethod["Ghost Methods / Lemmas<br/>(lemma)"]
    GhostElements --> GhostFunc["Ghost Functions<br/>(ghost function)"]
    GhostElements --> GhostField["Ghost Fields<br/>(in classes)"]
    GhostElements --> SpecStmt["Specification Statements<br/>(assert, assume, calc)"]
    
    NonGhost["Compiled Code"] -.->|"can call"| GhostMethod
    NonGhost -.->|"can reference in specs"| GhostFunc
    NonGhost -.->|"cannot mutate at runtime"| GhostVar
```
*Diagram 2: Taxonomy of ghost constructs and their boundaries relative to executable compilation.*

Sources: [docs/DafnyRef/Programs.md:112-114](), [docs/DafnyRef/Topics.md:193-212]()

### Ghost Inference
The resolution and type-checking phases (`PreTypeResolver`) automatically infer whether constructs are ghost based on syntactic usage, allowing users to omit redundant `ghost` keywords where context makes it unambiguous [docs/DafnyRef/Topics.md:193-212]().

Sources: [docs/DafnyRef/Topics.md:193-212](), [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Statements.cs:1-69]()

---

## The Dafny Type System

Dafny classifies types into orthogonal categories to support both mathematical reasoning and efficient compilation [docs/DafnyRef/Types.md:3-8]().

### Value Types vs Reference Types

* **Value Types**: Mathematical values independent of the heap (e.g., `bool`, `int`, `real`, `ORDINAL`, bitvectors, `seq<T>`, `set<T>`, datatypes, tuples) [docs/DafnyRef/Types.md:21-31](). Passed by value and not tracked by heap framing expressions [docs/DafnyRef/Types.md:33-35]().
* **Reference Types**: References to objects allocated dynamically on the program heap (classes, traits, arrays) [docs/DafnyRef/Types.md:40-48](). Can be nullable (`C?`) or non-null (`C`) [docs/DafnyRef/Types.md:47-48]().

Sources: [docs/DafnyRef/Types.md:1-49]()

### Type Inference and PreTypes
Dafny uses a two-phase resolution architecture involving `PreTypeResolver` to infer omitted types for local variables, bound variables, and generic instantiations using constraint solving over pre-types [docs/DafnyRef/Topics.md:43-192]().

Sources: [docs/DafnyRef/Topics.md:43-192](), [Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs:1-71]()

---

## Expressions in Different Contexts

Dafny expressions are partitioned by their side-effect profile and execution phase [docs/DafnyRef/Expressions.md:3-15]():
1. **Regular Expressions**: Pure expressions usable in both verification and compiled code (arithmetic, comparisons, function calls) [docs/DafnyRef/Expressions.md:4-5]().
2. **Specification Expressions**: Allowed only in specifications and ghost code (`old(e)`, `fresh(e)`, `unchanged(e)`, quantifiers like `forall` and `exists`) [docs/DafnyRef/Expressions.md:13-15]().
3. **Right-Hand-Side Expressions**: Expressions with side effects (object/array allocation via `new`, method calls) restricted to assignment right-hand sides [docs/DafnyRef/Expressions.md:6-12]().

Sources: [docs/DafnyRef/Expressions.md:1-15]()

---

## Module System and Refinement

Large Dafny programs are structured using `module` scopes, imports, export sets, and `refines` relationships [docs/DafnyRef/Modules.md:11-23](), [docs/DafnyRef/Refinement.md:1-27](). Module refinement allows an abstract module containing underspecified types or methods to be progressively concretized in a refining module without re-verifying parent declarations [docs/DafnyRef/Refinement.md:1-48]().

Sources: [docs/DafnyRef/Modules.md:11-23](), [docs/DafnyRef/Refinement.md:1-48]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/Dafny.sln](Source/Dafny.sln)
- [Source/DafnyCore/DafnyCore.csproj](Source/DafnyCore/DafnyCore.csproj)
- [Source/DafnyCore/DafnyOptions.cs](Source/DafnyCore/DafnyOptions.cs)
- [Source/DafnyCore/Options/BoogieOptionBag.cs](Source/DafnyCore/Options/BoogieOptionBag.cs)
- [Source/DafnyCore/Options/CommonOptionBag.cs](Source/DafnyCore/Options/CommonOptionBag.cs)
- [Source/DafnyCore/Options/DafnyCommands.cs](Source/DafnyCore/Options/DafnyCommands.cs)
- [Source/DafnyCore/Options/DeveloperOptionBag.cs](Source/DafnyCore/Options/DeveloperOptionBag.cs)
- [Source/DafnyCore/Pipeline/Compilation.cs](Source/DafnyCore/Pipeline/Compilation.cs)
- [Source/DafnyCore/Pipeline/ResolutionResult.cs](Source/DafnyCore/Pipeline/ResolutionResult.cs)
- [Source/DafnyCore/Pipeline/TextDocumentLoader.cs](Source/DafnyCore/Pipeline/TextDocumentLoader.cs)
- [Source/DafnyDriver/CliCompilation.cs](Source/DafnyDriver/CliCompilation.cs)
- [Source/DafnyDriver/Commands/BuildCommand.cs](Source/DafnyDriver/Commands/BuildCommand.cs)
- [Source/DafnyDriver/Commands/MeasureComplexityCommand.cs](Source/DafnyDriver/Commands/MeasureComplexityCommand.cs)
- [Source/DafnyDriver/Commands/ResolveCommand.cs](Source/DafnyDriver/Commands/ResolveCommand.cs)
- [Source/DafnyDriver/Commands/RunCommand.cs](Source/DafnyDriver/Commands/RunCommand.cs)
- [Source/DafnyDriver/Commands/ServerCommand.cs](Source/DafnyDriver/Commands/ServerCommand.cs)
- [Source/DafnyDriver/Commands/TestCommand.cs](Source/DafnyDriver/Commands/TestCommand.cs)
- [Source/DafnyDriver/Commands/TranslateCommand.cs](Source/DafnyDriver/Commands/TranslateCommand.cs)
- [Source/DafnyDriver/Commands/VerifyCommand.cs](Source/DafnyDriver/Commands/VerifyCommand.cs)
- [Source/DafnyLanguageServer.Test/Various/CancelVerificationTest.cs](Source/DafnyLanguageServer.Test/Various/CancelVerificationTest.cs)
- [Source/DafnyLanguageServer/DafnyLanguageServer.cs](Source/DafnyLanguageServer/DafnyLanguageServer.cs)
- [Source/DafnyLanguageServer/LanguageServer.cs](Source/DafnyLanguageServer/LanguageServer.cs)
- [Source/IntegrationTests/LitTests.cs](Source/IntegrationTests/LitTests.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/measure-complexity.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/measure-complexity.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/measure-complexity.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/measure-complexity.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/VerificationLogger.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/VerificationLogger.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/outOfResourceAndIsolateAssertions.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/outOfResourceAndIsolateAssertions.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/outOfResourceAndIsolateAssertions.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/outOfResourceAndIsolateAssertions.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/progress.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/progress.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/progress.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/progress.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/proofDivision/isolateAllAssertions.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/proofDivision/isolateAllAssertions.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/proofDivision/isolateAssertionOrJump.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/proofDivision/isolateAssertionOrJump.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/proofDivision/isolatePaths.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/verification/proofDivision/isolatePaths.dfy)
- [Source/XUnitExtensions/Lit/DotnetToolCommand.cs](Source/XUnitExtensions/Lit/DotnetToolCommand.cs)
- [customBoogie.patch](customBoogie.patch)
- [docs/DafnyRef/Options.txt](docs/DafnyRef/Options.txt)
- [dotnet-tools.json](dotnet-tools.json)

</details>



## Purpose and Scope

This document describes the `dafny` command-line tool (`DafnyDriver`), which serves as the primary executable interface for parsing, verifying, translating, building, and running Dafny programs. It covers command structure, core commands (`verify`, `build`, `run`, `translate`, `test`, `resolve`), option configuration via option bags (`CommonOptionBag`, `DafnyCommands`), and execution pipeline mechanics (`CliCompilation`, `Compilation`).

For information on the underlying verification engine, see [Verification System](#2). For compilation targets, see [Compilation System](#3). For IDE integration, see [Language Server](#4).

Sources: [Source/DafnyDriver/Commands/VerifyCommand.cs:38-46](), [Source/DafnyCore/Options/DafnyCommands.cs:1-127]()

## Overview

The `dafny` command-line utility provides a git-style command interface built on top of .NET's command-line parsing infrastructure (`System.CommandLine`). Users invoke Dafny by specifying a command, optional flags, and input files or project configurations.

The general invocation pattern is:
```
dafny <command> [options] <files>
```

Behind the CLI entry point, options and arguments are coordinated by `DafnyOptions` and structured option bags, which configure the underlying compilation and verification pipelines.

Sources: [Source/DafnyCore/DafnyOptions.cs:93-108](), [Source/DafnyCore/Options/CommonOptionBag.cs:13-28]()

## Command Execution Architecture

```mermaid
graph TD
    User["User"] --> DafnyDriver["DafnyDriver<br/>(CLI Entry Point)"]
    DafnyDriver --> CliCompilation["CliCompilation<br/>(CliCompilation.cs)"]
    CliCompilation --> Compilation["Compilation<br/>(Compilation.cs)"]
    
    subgraph "Command Handlers"
        VerifyCmd["VerifyCommand<br/>(VerifyCommand.cs)"]
        BuildCmd["BuildCommand"]
        RunCmd["RunCommand"]
        TranslateCmd["TranslateCommand"]
    end
    
    DafnyDriver --> VerifyCmd
    DafnyDriver --> BuildCmd
    DafnyDriver --> RunCmd
    DafnyDriver --> TranslateCmd
    
    VerifyCmd --> CliCompilation
    BuildCmd --> CliCompilation
    
    style DafnyDriver fill:none
    style CliCompilation fill:none
    style Compilation fill:none
```

**Diagram: CLI Command and Compilation Routing**

The command handlers (such as `VerifyCommand`) initialize a `CliCompilation` wrapper which constructs the core `Compilation` instance, wiring up diagnostics, event streams, and execution engines.

Sources: [Source/DafnyDriver/Commands/VerifyCommand.cs:58-82](), [Source/DafnyDriver/CliCompilation.cs:27-53]()

## Core Commands

### dafny resolve
Parses and type-checks Dafny files without performing verification or generating target code.
- **Syntax:** `dafny resolve [options] <files>`
- **Purpose:** Fast validation of syntax and type correctness.
- **Sources:** [Source/IntegrationTests/LitTests.cs:66-73]()

### dafny verify
Verifies program correctness using Boogie and Z3.
- **Syntax:** `dafny verify [options] <files>`
- **Key Options:** `--filter-symbol`, `--filter-position`, `--cores`, `--verification-time-limit`
- **Implementation:** Handled by `VerifyCommand.HandleVerification`, which spins up `CliCompilation` and streams asynchronous verification tasks.
- **Sources:** [Source/DafnyDriver/Commands/VerifyCommand.cs:38-82](), [Source/IntegrationTests/LitTests.cs:74-84]()

### dafny build
Verifies, translates, and compiles Dafny code to an executable or a `.doo` library.
- **Syntax:** `dafny build [options] <files>`
- **Targets:** `-t:cs` (C#), `-t:java`, `-t:js`, `-t:go`, `-t:py`, `-t:cpp`, `-t:lib`
- **Sources:** [Source/IntegrationTests/LitTests.cs:99-109]()

### dafny run
Compiles and immediately executes a Dafny program containing a `Main` method.
- **Syntax:** `dafny run <file.dfy> [options] -- [program arguments]`
- **Sources:** [Source/IntegrationTests/LitTests.cs:110-120]()

### dafny translate
Translates Dafny source files into a target language source without invoking target compilers or verifiers.
- **Syntax:** `dafny translate <target> [options] <files>`
- **Sources:** [Source/IntegrationTests/LitTests.cs:85-98]()

### Other Commands
- `dafny test`: Executes test methods annotated with `{:test}`.
- `dafny format`: Formats source files.
- `dafny audit`: Audits assumptions, axioms, and extern usages.
- `dafny server`: Launches the Language Server Protocol (LSP) backend.

Sources: [Source/IntegrationTests/LitTests.cs:121-127](), [Source/DafnyDriver/Commands/VerifyCommand.cs:17-37]()

## Option Categories and Management

Options are grouped into reusable option bags and command-specific registries within `DafnyCommands` and `CommonOptionBag`.

```mermaid
graph TD
    DafnyCommands["DafnyCommands<br/>(DafnyCommands.cs)"] --> ParserOpts["ParserOptions<br/>CommonOptionBag.cs"]
    DafnyCommands --> ResolverOpts["ResolverOptions"]
    DafnyCommands --> VerificationOpts["VerificationOptions"]
    DafnyCommands --> TranslationOpts["TranslationOptions"]
    DafnyCommands --> ExecutionOpts["ExecutionOptions"]
    
    VerificationOpts --> BoogieOpts["BoogieOptionBag"]
    VerificationOpts --> ProgressOpt["CommonOptionBag.ProgressOption"]
    VerificationOpts --> TimeLimit["BoogieOptionBag.VerificationTimeLimit"]
    
    style DafnyCommands fill:none
    style VerificationOpts fill:none
```

**Diagram: Option Bag Structure and Code Entities**

### Key Option Groups
- **ParserOptions:** Includes source file inputs, prelude files, syntax versions (`--function-syntax`, `--quantifier-syntax`), and standard library switches (`--standard-libraries`) [Source/DafnyCore/Options/DafnyCommands.cs:87-112]().
- **ResolverOptions:** Includes shadowing warnings, determinism enforcement, and project discovery (`--find-project`) [Source/DafnyCore/Options/DafnyCommands.cs:114-126]().
- **VerificationOptions:** Includes timeout limits, cores count, assertion isolation, and progress output levels (`--progress`) [Source/DafnyCore/Options/DafnyCommands.cs:23-53]().
- **Translation & Execution Options:** Includes target selection (`--target`), spill translation, and runtime inclusion flags [Source/DafnyCore/Options/DafnyCommands.cs:54-72]().

Sources: [Source/DafnyCore/Options/DafnyCommands.cs:1-127](), [Source/DafnyCore/Options/CommonOptionBag.cs:1-137]()

## Compilation Pipeline & Execution Management

The `CliCompilation` class acts as the execution bridge between CLI argument bindings (`DafnyOptions`) and the compiler's core `Compilation` pipeline.

```mermaid
graph LR
    DafnyOptions["DafnyOptions"] --> CliComp["CliCompilation<br/>(CliCompilation.cs)"]
    CliComp --> ExecEngine["ExecutionEngine<br/>(Boogie.ExecutionEngine)"]
    CliComp --> CoreComp["Compilation<br/>(Compilation.cs)"]
    CoreComp --> Parser["DafnyLangParser"]
    CoreComp --> Resolver["DafnyLangSymbolResolver"]
    CoreComp --> Verifier["DafnyProgramVerifier"]
    
    style CliComp fill:none
    style CoreComp fill:none
```

**Diagram: CliCompilation and Pipeline Execution**

### Exit Value Handling
`CliCompilation` evaluates compilation results and translates errors into standardized exit codes:
- `ExitValue.SUCCESS` (0): Program successfully processed.
- `ExitValue.PREPROCESSING_ERROR`: Errors originating from parsing or project files.
- `ExitValue.VERIFICATION_ERROR`: SMT solver reported invalid assertions or timeouts.
- `ExitValue.DAFNY_ERROR`: Internal compiler or resolution exceptions.

Sources: [Source/DafnyDriver/CliCompilation.cs:27-83](), [Source/DafnyCore/Pipeline/Compilation.cs:80-115]()

## Input Files and Projects

Dafny accepts various file types on the CLI or via `dfyconfig.toml` project files:
- `.dfy`: Dafny source file.
- `.doo`: Pre-compiled / pre-verified binary library package.
- `.toml`: Project configuration file.

Files specified on the CLI are wrapped into `DafnyFile` instances during `Compilation.DetermineRootFiles()`. Included files via `include` directives are parsed but only verified if explicitly requested via `--verify-included-files`.

Sources: [Source/DafnyCore/Pipeline/Compilation.cs:142-180]()

---

# Page: Verification System

# Verification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/Verifier/BoogieGenerator.BoogieFactory.cs](Source/DafnyCore/Verifier/BoogieGenerator.BoogieFactory.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs](Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs](Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Extremes.cs](Source/DafnyCore/Verifier/BoogieGenerator.Extremes.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Fields.cs](Source/DafnyCore/Verifier/BoogieGenerator.Fields.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs](Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Iterators.cs](Source/DafnyCore/Verifier/BoogieGenerator.Iterators.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs](Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Types.cs](Source/DafnyCore/Verifier/BoogieGenerator.Types.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.cs](Source/DafnyCore/Verifier/BoogieGenerator.cs)
- [Source/DafnyCore/Verifier/ProofObligationDescription.cs](Source/DafnyCore/Verifier/ProofObligationDescription.cs)

</details>



The Dafny verification system is responsible for translating Dafny programs into Boogie, an intermediate verification language, which is then processed by the Z3 SMT solver to verify that programs adhere to their specifications. This page describes the architecture and operation of this verification system, which is a core component of Dafny.

For details on specific sub-topics, see the child pages:
- [Parsing and Grammar](#2.1) — Dafny.atg grammar, Coco/R parser/scanner generation, AST structure, printer, formatter and binary syntax serialization
- [Module Resolution](#2.2) — Name resolution and type inference: PreTypeResolver, ModuleResolver, ProgramResolver, scopes and constraints
- [Type System](#2.3) — Value vs reference types, subset types, newtypes, type inference flows and the PreType system
- [Boogie Translation](#2.4) — How BoogieGenerator translates the typed AST into Boogie, including the prelude, proof obligations, decreases and fuel
- [Verification Pipeline](#2.5) — End-to-end verification flow via Compilation, CliCompilation, ExecutionEngine, result logging and proof dependencies
- [Rewriters and Auditing](#2.6) — AST rewriters (opaque members, auto-reveal, induction, linters), the auditor, and trigger selection
- [Counterexamples and Test Generation](#2.7) — Counterexample extraction from SMT models and the DafnyTestGeneration subsystem for automated test synthesis and coverage

## Verification Pipeline

The Dafny verification pipeline converts Dafny source code into verification conditions that can be checked by the Z3 SMT solver:

```mermaid
flowchart TD
    DafnySource["Dafny Source Code (.dfy)"] --> Parser
    Parser --> AST["Dafny AST"]
    AST --> Resolver["Name & Type Resolver"]
    Resolver --> ResolvedAST["Resolved AST"]
    ResolvedAST --> BoogieGenerator["BoogieGenerator"]
    BoogieGenerator --> BoogieProgram["Boogie Program (.bpl)"]
    BoogieProgram --> BoogieVerifier["Boogie Verifier"]
    BoogieVerifier --> Z3["Z3 SMT Solver"]
    Z3 --> VerificationResults["Verification Results"]
```

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs:89-96](), [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs](), [Source/DafnyCore/DafnyOptions.cs:882-887]()

## Key Components of the Verification System

### BoogieGenerator

The `BoogieGenerator` class is the core of the verification system, responsible for translating Dafny code into Boogie:

```mermaid
classDiagram
    class BoogieGenerator {
        +PredefinedDecls Predef
        +DafnyOptions Options
        +ProofDependencyManager proofDependencies
        +BoogieGenerator(ErrorReporter reporter, ProofDependencyManager depManager)
        +void SetReporter(ErrorReporter reporter)
        +void AddMethod_Top(MethodOrConstructor m, bool isByMethod, bool includeAllMethods)
        +void AddFunction_Top(Function f, bool includeAllMethods)
    }
    
    class ExpressionTranslator {
        +Boogie.Expr HeapExpr
    }
    
    class ProofObligationDescription {
        +string SuccessDescription
        +string FailureDescription
        +string ShortDescription
        +Expression GetAssertedExpr(DafnyOptions options)
    }
    
    BoogieGenerator --> ExpressionTranslator : uses
    BoogieGenerator --> ProofObligationDescription : generates
```

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs:30-145](), [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs:14-180](), [Source/DafnyCore/Verifier/ProofObligationDescription.cs:13-67]()

### Component Organization

The `BoogieGenerator` implementation is split across multiple source files under `Source/DafnyCore/Verifier/`, each handling different aspects of translation and verification:

| File | Purpose |
|------|---------|
| `BoogieGenerator.cs` | Core functionality and initialization [Source/DafnyCore/Verifier/BoogieGenerator.cs]() |
| `BoogieGenerator.ExpressionTranslator.cs` | Translation of Dafny expressions to Boogie [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs]() |
| `BoogieGenerator.Methods.cs` | Translation of methods and constructors [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs]() |
| `BoogieGenerator.Functions.cs` | Translation of functions and function axioms [Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs]() |
| `BoogieGenerator.Fields.cs` | Translation of fields and field axioms [Source/DafnyCore/Verifier/BoogieGenerator.Fields.cs]() |
| `BoogieGenerator.Types.cs` | Translation of types and type axioms [Source/DafnyCore/Verifier/BoogieGenerator.Types.cs]() |
| `BoogieGenerator.ExpressionWellformed.cs` | Wellformedness checking for expressions [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs]() |
| `BoogieGenerator.Iterators.cs` | Translation of iterators [Source/DafnyCore/Verifier/BoogieGenerator.Iterators.cs]() |
| `BoogieGenerator.Extremes.cs` | Translation of least and greatest predicates [Source/DafnyCore/Verifier/BoogieGenerator.Extremes.cs]() |

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs](), [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs](), [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs](), [Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs](), [Source/DafnyCore/Verifier/BoogieGenerator.Fields.cs]()

## Translation Process

### Expression Translation

The `ExpressionTranslator` class converts Dafny expressions into equivalent Boogie expressions [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs:13-143](). For details on how specific expressions and operators are lowered, see [Boogie Translation](#2.4).

### Method and Function Translation

Methods and functions are translated via `AddMethod_Top` and `AddFunction_Top` [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs:84-87](), establishing verification scopes, fuel contexts, and generating appropriate Boogie procedures and axioms. For more details, see [Boogie Translation](#2.4) and [Verification Pipeline](#2.5).

### Wellformedness Checking

Before verifying a program, the system checks that expressions are well-formed via `CheckWellformedAndAssume` and `WFOptions` [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs:38-153](), generating proof obligations for operations like division by zero or null dereferences.

## Proof Obligations

The verification system generates various proof obligations, represented by subclasses of `ProofObligationDescription` [Source/DafnyCore/Verifier/ProofObligationDescription.cs:13-69](), such as `DivisorNonZero` [Source/DafnyCore/Verifier/ProofObligationDescription.cs:73-91]() and floating-point pre-conditions [Source/DafnyCore/Verifier/ProofObligationDescription.cs:93-164]().

Sources: [Source/DafnyCore/Verifier/ProofObligationDescription.cs:13-69]()

## Related Child Pages

- For grammar and parser details, see [Parsing and Grammar](#2.1).
- For module name resolution and scoping, see [Module Resolution](#2.2).
- For type rules and PreTypes, see [Type System](#2.3).
- For Boogie translation rules, prelude, and fuel, see [Boogie Translation](#2.4).
- For the end-to-end execution engine, see [Verification Pipeline](#2.5).
- For AST rewriters and trigger selection, see [Rewriters and Auditing](#2.6).
- For counterexample extraction and test generation, see [Counterexamples and Test Generation](#2.7).

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs]()

---

# Page: Parsing and Grammar

# Parsing and Grammar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/AST/Cloner.cs](Source/DafnyCore/AST/Cloner.cs)
- [Source/DafnyCore/AST/Expressions/Types/TypeTestExpr.cs](Source/DafnyCore/AST/Expressions/Types/TypeTestExpr.cs)
- [Source/DafnyCore/AST/Grammar/ParserNonGeneratedPart.cs](Source/DafnyCore/AST/Grammar/ParserNonGeneratedPart.cs)
- [Source/DafnyCore/AST/Grammar/ProgramParser.cs](Source/DafnyCore/AST/Grammar/ProgramParser.cs)
- [Source/DafnyCore/AST/Substituter.cs](Source/DafnyCore/AST/Substituter.cs)
- [Source/DafnyCore/AST/SyntaxDeserializer/Generated.cs](Source/DafnyCore/AST/SyntaxDeserializer/Generated.cs)
- [Source/DafnyCore/AST/SyntaxDeserializer/HandWritten.cs](Source/DafnyCore/AST/SyntaxDeserializer/HandWritten.cs)
- [Source/DafnyCore/AST/Tokens.cs](Source/DafnyCore/AST/Tokens.cs)
- [Source/DafnyCore/AST/Types/Types.cs](Source/DafnyCore/AST/Types/Types.cs)
- [Source/DafnyCore/Coco/Parser.frame](Source/DafnyCore/Coco/Parser.frame)
- [Source/DafnyCore/Dafny.atg](Source/DafnyCore/Dafny.atg)
- [Source/DafnyCore/DafnyFile.cs](Source/DafnyCore/DafnyFile.cs)
- [Source/DafnyCore/JsonOutputWriter.cs](Source/DafnyCore/JsonOutputWriter.cs)
- [Source/DafnyCore/Options/ProjectFileOpener.cs](Source/DafnyCore/Options/ProjectFileOpener.cs)
- [Source/DafnyCore/Resolver/ModuleResolver.cs](Source/DafnyCore/Resolver/ModuleResolver.cs)
- [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs](Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs)
- [Source/DafnyCore/Resolver/PreType/PreType.cs](Source/DafnyCore/Resolver/PreType/PreType.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeAdvice.cs](Source/DafnyCore/Resolver/PreType/PreTypeAdvice.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeConstraints.cs](Source/DafnyCore/Resolver/PreType/PreTypeConstraints.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs](Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Statements.cs](Source/DafnyCore/Resolver/PreType/PreTypeResolve.Statements.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs](Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs)
- [Source/DafnyCore/Rewriters/RefinementTransformer.cs](Source/DafnyCore/Rewriters/RefinementTransformer.cs)
- [Source/DafnyDriver/DafnyDoc.cs](Source/DafnyDriver/DafnyDoc.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/inputFormatAnything.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/inputFormatAnything.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/inputFormatControlFlow.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/inputFormatControlFlow.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6329.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6329.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6329.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6329.dfy.expect)
- [Source/Scripts/SourceToBinary.cs](Source/Scripts/SourceToBinary.cs)
- [Source/Scripts/Syntax.cs-schema](Source/Scripts/Syntax.cs-schema)
- [Source/Scripts/SyntaxAstVisitor.cs](Source/Scripts/SyntaxAstVisitor.cs)
- [Source/Scripts/SyntaxDeserializerGenerator.cs](Source/Scripts/SyntaxDeserializerGenerator.cs)
- [Source/Scripts/SyntaxSchemaGenerator.cs](Source/Scripts/SyntaxSchemaGenerator.cs)
- [docs/DafnyRef/GrammarDetails.md](docs/DafnyRef/GrammarDetails.md)

</details>



## Purpose and Scope

This page explains the first phase of Dafny's compilation pipeline: parsing Dafny source code into an Abstract Syntax Tree (AST). It covers:

- The `Dafny.atg` attributed grammar file [Source/DafnyCore/Dafny.atg:1-183]()
- How **Coco/R** generates the scanner and parser
- The structure and organization of the Dafny AST [Source/Scripts/Syntax.cs-schema:1-395]()
- Token types, lexical analysis, and scanner generation
- Syntax serialization, printing, and binary AST parsing (`ProgramParser` [Source/DafnyCore/AST/Grammar/ProgramParser.cs:27-108](), `SyntaxDeserializer` [Source/DafnyCore/AST/SyntaxDeserializer/Generated.cs:1-226]())

For information about what happens after parsing (name resolution and type inference), see [Module Resolution](#2.2). For verification (Boogie translation), see [Boogie Translation](#2.4).

Sources: `[Source/DafnyCore/Dafny.atg:1-183]`, `[Source/DafnyCore/AST/Grammar/ProgramParser.cs:27-108]`, `[Source/DafnyCore/AST/SyntaxDeserializer/Generated.cs:1-226]`, `[Source/Scripts/Syntax.cs-schema:1-395]`

---

## Overview: The Parsing Pipeline

The Dafny compiler begins by reading one or more `.dfy` source files through `ProgramParser.ParseFiles`, which coordinates file loading, error handling, include resolution, and parsing into a unified `Program` AST structure.

```mermaid
graph LR
    DafnyFile["DafnyFile_.dfy"] -->|character stream| ProgramParser["ProgramParser.ParseFiles"]
    ProgramParser -->|reads snapshot| Scanner["Scanner_Dafny.atg"]
    Scanner -->|token stream| Parser["Parser_Dafny.atg"]
    Parser -->|constructs| AST["Program_ModuleDefinition"]
    
    subgraph NaturalLanguageSpace
      DafnyFile
    end

    subgraph CodeEntitySpace
      ProgramParser
      Scanner
      Parser
      AST
    end
```

Sources: `[Source/DafnyCore/AST/Grammar/ProgramParser.cs:36-108]`, `[Source/DafnyCore/Dafny.atg:1-250]`, `[docs/DafnyRef/GrammarDetails.md:1-10]`

---

## The Dafny.atg Grammar File and Coco/R Generation

Dafny uses **Coco/R**, a compiler generator that reads an attributed grammar specification and produces a scanner (lexer) and parser. The grammar is defined in `Dafny.atg`, which serves as the single source of truth for Dafny's concrete syntax.

### Structure of Dafny.atg

The grammar file has four main sections:

| Section | Purpose | Line Range |
|---------|---------|------------|
| **CHARACTERS** | Defines character classes (e.g., `letter`, `digit`, `hexdigit`) | `[25-55]()` |
| **TOKENS** | Defines token patterns using character classes and regular expressions | `[57-217]()` |
| **COMMENTS/IGNORE** | Specifies comment syntax and whitespace handling | `[215-217]()` |
| **PRODUCTIONS** | Defines grammar productions (syntax rules) with embedded semantic actions | `[219-end]()` |

```mermaid
graph TD
    ATG["Dafny.atg"] --> CHARS["CHARACTERS_letter_digit_hexdigit"]
    ATG --> TOKENS["TOKENS_ident_digits_keywords"]
    ATG --> COMMENTS["COMMENTS_IgnoreWhitespace"]
    ATG --> PRODUCTIONS["PRODUCTIONS_Dafny_TopDecl_Expression"]
    
    CHARS -.->|used by| TOKENS
    TOKENS -.->|used by| PRODUCTIONS
```

Sources: `[Source/DafnyCore/Dafny.atg:1-217]`, `[docs/DafnyRef/GrammarDetails.md:1-20]`

### Character Classes and Tokens

Character classes define sets of characters combined via set operations (union `+`, difference `-`). Tokens such as `ident`, `digits`, `realnumber`, `charToken`, and `stringToken` match literal constructs and identifiers. The `ident` token handles complex rules to distinguish keywords (like `array` or `bv`) from user-defined identifiers.

Sources: `[Source/DafnyCore/Dafny.atg:25-142]`, `[docs/DafnyRef/GrammarDetails.md:37-150]`

---

## Scanner and Parser Implementation

The scanner reads UTF-8 input streams and produces tokens, while the parser uses recursive descent based on the `PRODUCTIONS` defined in `Dafny.atg`. Embedded semantic actions (`(. ... .)`) within `Dafny.atg` build AST instances directly during parsing.

```mermaid
graph TB
    CocoR["Coco/R Generator"] --> ATG_PROD["Dafny.atg Productions"]
    ATG_PROD --> Parser["Parser.Parse"]
    NonGen["ParserNonGeneratedPart.cs"] -.->|utilities| Parser
    
    Parser -->|constructs| AST["AST Nodes"]
    
    subgraph NaturalLanguageSpace
      CocoR
      ATG_PROD
    end

    subgraph CodeEntitySpace
      Parser
      NonGen
      AST
    end
```

Sources: `[Source/DafnyCore/Dafny.atg:219-556]`, `[Source/DafnyCore/AST/Grammar/ProgramParser.cs:36-183]`

---

## Abstract Syntax Tree (AST) Structure and Serialization

The parser builds a hierarchical AST representing the program. Key node categories include Modules (`ModuleDecl`), Top-Level Declarations (`TopLevelDecl`), Members (`MemberDecl`), Statements (`Statement`), Expressions (`Expression`), and Types (`Type`) [Source/Scripts/Syntax.cs-schema:1-395]().

### Binary Syntax Serialization and Deserialization

Dafny supports serializing and deserializing syntax trees into binary formats (such as `.dbin` files or library `.doo` packages). The `SyntaxDeserializer` class (partially generated via schema templates) reads binary tokens and reconstructs AST nodes like `LetExpr`, `IdentifierExpr`, `TypeTestExpr`, and `ConversionExpr`.

```mermaid
graph TD
    BinaryStream["Binary Stream_.dbin"] --> Deserializer["SyntaxDeserializer"]
    Deserializer --> ReadNode["ReadAbstract_Expression"]
    ReadNode --> ConcreteAST["Concrete AST Nodes<br/>LetExpr, IdentifierExpr, UnaryOpExpr"]
    
    subgraph CodeEntitySpace
      Deserializer
      ReadNode
      ConcreteAST
    end
```

Sources: `[Source/DafnyCore/AST/SyntaxDeserializer/Generated.cs:1-226]`, `[Source/Scripts/Syntax.cs-schema:1-395]`, `[Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/inputFormatAnything.dfy:1-3]`

---

## Integration with the Compilation Pipeline

After parsing, the resulting `Program` and its modules are passed to subsequent compiler phases:

1. **PreTypeResolver**: Performs initial pre-type inference and constraint collection.
2. **ModuleResolver**: Executes full name resolution, visibility checks, refinement transformations (`RefinementTransformer`), and type checking.
3. **BoogieGenerator**: Translates the resolved AST into Boogie intermediate verification language.
4. **Code Generators**: Compiles verified constructs to target languages (C#, Go, Rust, Java, Python, JavaScript, C++).

Sources: `[Source/DafnyCore/Resolver/ModuleResolver.cs:1-182]`, `[Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs:1-51]`, `[Source/DafnyCore/Rewriters/RefinementTransformer.cs:1-136]`

---

# Page: Module Resolution

# Module Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/AST/Cloner.cs](Source/DafnyCore/AST/Cloner.cs)
- [Source/DafnyCore/AST/Modules/AliasModuleDecl.cs](Source/DafnyCore/AST/Modules/AliasModuleDecl.cs)
- [Source/DafnyCore/AST/Modules/LiteralModuleDecl.cs](Source/DafnyCore/AST/Modules/LiteralModuleDecl.cs)
- [Source/DafnyCore/AST/Modules/ModuleDecl.cs](Source/DafnyCore/AST/Modules/ModuleDecl.cs)
- [Source/DafnyCore/AST/Modules/ModuleDefinition.cs](Source/DafnyCore/AST/Modules/ModuleDefinition.cs)
- [Source/DafnyCore/AST/Modules/ModuleQualifiedId.cs](Source/DafnyCore/AST/Modules/ModuleQualifiedId.cs)
- [Source/DafnyCore/AST/Substituter.cs](Source/DafnyCore/AST/Substituter.cs)
- [Source/DafnyCore/AST/SystemModuleManager.cs](Source/DafnyCore/AST/SystemModuleManager.cs)
- [Source/DafnyCore/AST/TypeDeclarations/ClassDecl.cs](Source/DafnyCore/AST/TypeDeclarations/ClassDecl.cs)
- [Source/DafnyCore/AST/TypeDeclarations/ClassLikeDecl.cs](Source/DafnyCore/AST/TypeDeclarations/ClassLikeDecl.cs)
- [Source/DafnyCore/AST/TypeDeclarations/IteratorDecl.cs](Source/DafnyCore/AST/TypeDeclarations/IteratorDecl.cs)
- [Source/DafnyCore/AST/TypeDeclarations/TopLevelDeclWithMembers.cs](Source/DafnyCore/AST/TypeDeclarations/TopLevelDeclWithMembers.cs)
- [Source/DafnyCore/AST/Types/Types.cs](Source/DafnyCore/AST/Types/Types.cs)
- [Source/DafnyCore/Dafny.atg](Source/DafnyCore/Dafny.atg)
- [Source/DafnyCore/Resolver/ModuleResolver.cs](Source/DafnyCore/Resolver/ModuleResolver.cs)
- [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs](Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs)
- [Source/DafnyCore/Resolver/PreType/PreType.cs](Source/DafnyCore/Resolver/PreType/PreType.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeAdvice.cs](Source/DafnyCore/Resolver/PreType/PreTypeAdvice.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeConstraints.cs](Source/DafnyCore/Resolver/PreType/PreTypeConstraints.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs](Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Statements.cs](Source/DafnyCore/Resolver/PreType/PreTypeResolve.Statements.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs](Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs)
- [Source/DafnyCore/Resolver/ProgramResolver.cs](Source/DafnyCore/Resolver/ProgramResolver.cs)
- [Source/DafnyCore/Rewriters/RefinementTransformer.cs](Source/DafnyCore/Rewriters/RefinementTransformer.cs)
- [Source/DafnyLanguageServer.Test/Lookup/ReferencesTest.cs](Source/DafnyLanguageServer.Test/Lookup/ReferencesTest.cs)
- [Source/DafnyLanguageServer.Test/Lookup/TestFiles/find-refs-a.dfy](Source/DafnyLanguageServer.Test/Lookup/TestFiles/find-refs-a.dfy)
- [Source/DafnyLanguageServer.Test/Lookup/TestFiles/find-refs-b.dfy](Source/DafnyLanguageServer.Test/Lookup/TestFiles/find-refs-b.dfy)
- [Source/DafnyLanguageServer.Test/ProjectFiles/StandardLibrary.cs](Source/DafnyLanguageServer.Test/ProjectFiles/StandardLibrary.cs)
- [Source/DafnyLanguageServer.Test/Synchronization/CachingTest.cs](Source/DafnyLanguageServer.Test/Synchronization/CachingTest.cs)
- [Source/DafnyLanguageServer/MarkupTestFile.cs](Source/DafnyLanguageServer/MarkupTestFile.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/inputFormatDeleteSources.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/inputFormatDeleteSources.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/replaceables/replaceableResolve1Errors.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/replaceables/replaceableResolve1Errors.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/replaceables/replaceableResolve1Errors.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/replaceables/replaceableResolve1Errors.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy.expect)
- [docs/DafnyRef/GrammarDetails.md](docs/DafnyRef/GrammarDetails.md)

</details>



## Purpose and Scope

Module Resolution is the semantic analysis phase of the Dafny compilation pipeline that performs **name resolution** and **type inference** on a parsed Dafny program. This phase resolves all identifiers to their declarations, builds symbol tables, infers types for expressions, and validates semantic constraints.

For information about the parsing phase that produces the AST consumed by this system, see [Parsing and Grammar](#2.1). For details on the type system itself, see [Type System](#2.3). For information on how the resolved program is translated to Boogie, see [Boogie Translation](#2.4).

Sources: [Source/DafnyCore/Resolver/ModuleResolver.cs:18-47](), [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs:60-81]()

## Resolution Pipeline Overview

```mermaid
graph LR
    Parser["Dafny.atg"]
    AST["Program"]
    PreType["PreTypeResolver"]
    ModRes["ModuleResolver"]
    ResolvedAST["CompilationData"]
    
    Parser --> AST
    AST --> PreType
    PreType --> ModRes
    ModRes --> ResolvedAST
    
    ModRes --> |"Two rounds"| ModRes
```
**Module Resolution Process Flow** (`ModuleResolver` mapping to `Program` and `CompilationData`)

The resolution process follows a two-phase approach managed by `ModuleResolver` and `PreTypeResolver`:
1. **Initial Round**: Type checking of constraints, witnesses, and basic declarations via `ResolveNamesAndInferTypesForOneDeclarationInitial`
2. **Full Round**: Complete name resolution, type inference, and semantic validation via `ResolveNamesAndInferTypes`

Sources: [Source/DafnyCore/Resolver/ModuleResolver.cs:182-182](), [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs:60-81]()

## Key Components

### ModuleResolver

The `ModuleResolver` class is the primary entry point for semantic analysis. It coordinates the resolution of all top-level declarations, manages scopes, and enforces semantic constraints.

```mermaid
graph TD
    ModuleResolver["ModuleResolver"]
    
    ModuleResolver --> ResolveModuleDeclaration["ResolveModuleDeclaration()"]
    ModuleResolver --> ResolveNamesAndInferTypes["ResolveNamesAndInferTypes()"]
    ModuleResolver --> Scope["Scope<IVariable> scope"]
    ModuleResolver --> TypeParams["Scope<TypeParameter> allTypeParameters"]
    
    ResolveNamesAndInferTypes --> InitialRound["ResolveNamesAndInferTypesForOneDeclarationInitial()"]
    ResolveNamesAndInferTypes --> FullRound["ResolveNamesAndInferTypesForOneDeclaration()"]
    
    Scope --> VisibilityScope["VisibilityScope"]
```
**Code Entity Space Mapping for ModuleResolver** (`ModuleResolver` and associated resolution methods)

**Key ModuleResolver Responsibilities**

| Responsibility | Description | Key Method / Field |
|---|---|---|
| Module Import Resolution | Resolves `import` statements and builds module dependency graph | `ModuleResolver.ResolveModuleDeclaration` [Source/DafnyCore/Resolver/ModuleResolver.cs:182]() |
| Declaration Resolution | Resolves classes, datatypes, functions, methods | `ModuleResolver.ResolveNamesAndInferTypes` [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs:60]() |
| Scope Management | Maintains symbol tables and visibility | `ModuleResolver.Scope`, `ModuleResolver.allTypeParameters` [Source/DafnyCore/Resolver/ModuleResolver.cs:45-94]() |
| Type Inference | Coordinates type constraint solving | `ModuleResolver.SystemModuleManager` [Source/DafnyCore/Resolver/ModuleResolver.cs:39]() |

Sources: [Source/DafnyCore/Resolver/ModuleResolver.cs:36-100](), [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs:60-125]()

### PreTypeResolver

`PreTypeResolver` performs an initial pass of type inference before the main resolution phase. It builds a constraint graph of type relationships that is solved to infer concrete types.

```mermaid
graph TD
    PreTypeResolver["PreTypeResolver"]
    
    PreTypeResolver --> Constraints["PreTypeConstraints Constraints"]
    PreTypeResolver --> Scope["Scope<IVariable> Scope"]
    PreTypeResolver --> ResolveExpr["ResolveExpression()"]
    
    ResolveExpr --> LiteralExpr["LiteralExpr handling"]
    ResolveExpr --> IdentifierExpr["IdentifierExpr handling"]
    
    Constraints --> Subtype["AddSubtypeConstraint()"]
    Constraints --> Confirmation["AddConfirmation()"]
```
**PreTypeResolver Code Entity Architecture** (`PreTypeResolver`, `PreTypeConstraints`, `ResolveExpression`)

**PreTypeResolver Key Concepts**

The `PreTypeResolver` uses a constraint-based approach:
- **PreTypeProxy**: Represents unknown types that need to be inferred
- **Constraints**: Relationships between types (equality, subtyping via `PreTypeConstraints`)
- **Confirmations**: Properties that must hold (e.g., numeric or bitvector validation via `AddConfirmation`)

Sources: [Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs:51-62](), [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs:22-68]()

### Scope Management

The resolver maintains multiple nested scopes for managing visibility and shadowing:

```mermaid
graph TD
    ModuleResolver["ModuleResolver"]
    
    ModuleResolver --> Scope["Scope<IVariable> scope"]
    ModuleResolver --> TypeParams["Scope<TypeParameter> allTypeParameters"]
    ModuleResolver --> StmtLabels["Scope<LabeledStatement> EnclosingStatementLabels"]
    ModuleResolver --> DomLabels["Scope<Label> DominatingStatementLabels"]
    
    Scope --> Push["Push() / Find()"]
    TypeParams --> PushMarker["PushMarker() / PopMarker()"]
```
**Scope Management Code Structures** (`Scope`, `ModuleResolver`)

**Scope Types and Their Roles**

- **`scope` (`Scope<IVariable>`)**: Stack of variable scopes for local variables, parameters, and bound variables [Source/DafnyCore/Resolver/ModuleResolver.cs:45]()
- **`allTypeParameters` (`Scope<TypeParameter>`)**: Stack of type parameter scopes [Source/DafnyCore/Resolver/ModuleResolver.cs:93]()
- **`EnclosingStatementLabels` (`Scope<LabeledStatement>`)**: Active statement labels for break/continue statements [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Statements.cs:19]()
- **`DominatingStatementLabels` (`Scope<Label>`)**: Labels accessible for `old@label` expressions [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Statements.cs:17]()

Sources: [Source/DafnyCore/Resolver/ModuleResolver.cs:45-96](), [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Statements.cs:17-20]()

## Name Resolution Process

Name resolution maps identifiers to their declarations, handling scoping rules, shadowing, and qualified names.

```mermaid
graph TD
    PreTypeResolver["PreTypeResolver"] --> ResolveExpression["ResolveExpression()"]
    ResolveExpression --> IdentifierExpr["IdentifierExpr"]
    IdentifierExpr --> ScopeFind["scope.Find()"]
    ScopeFind --> IVariable["IVariable lookup"]
```
**Name Resolution Control Flow** (`PreTypeResolver`, `ResolveExpression`, `scope.Find`)

**Name Resolution Phases**

1. **Collect Declarations**: Build symbol tables for all top-level declarations via `ModuleDefinition` structures [Source/DafnyCore/AST/Modules/ModuleDefinition.cs:82-90]()
2. **Resolve Type Parameters**: Push and resolve generic type parameters via `ResolveTypeParameters` [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs:67-68]()
3. **Resolve Member Signatures & Bodies**: Traverse declarations and expressions using `ResolveNamesAndInferTypes` [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs:60-81]()

Sources: [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs:60-125](), [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs:124-131]()

## Type Inference Process

Type inference determines the types of expressions and variables, using constraint-based solving when types are not explicitly declared.

### Constraint Generation

```mermaid
graph TD
    PreTypeResolver["PreTypeResolver"] --> ResolveExpression["ResolveExpression()"]
    ResolveExpression --> LiteralExpr["LiteralExpr"]
    LiteralExpr --> ConstraintsAddDefaultAdvice["Constraints.AddDefaultAdvice()"]
    LiteralExpr --> AddConfirmation["AddConfirmation()"]
```
**Constraint Generation Flow** (`PreTypeResolver`, `ResolveExpression`, `AddConfirmation`)

**Type Constraint Categories**

The constraint system tracks several kinds of relationships:
- **Subtype Constraints**: Added via `AddSubtypeConstraint()` [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs:63]()
- **Confirmations**: Added via `AddConfirmation()` to check numeric, boolean, or collection types [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs:65-101]()
- **Default Advice**: Added via `Constraints.AddDefaultAdvice()` to guide proxy resolution [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs:78-91]()

Sources: [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs:22-105]()

### Constraint Solving

The constraint solver uses unification to resolve type proxies to concrete types. Proxies are resolved through methods on `Type` such as `Normalize()` and `NormalizeExpand()` [Source/DafnyCore/AST/Types/Types.cs:149]().

Sources: [Source/DafnyCore/AST/Types/Types.cs:149](), [Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs:51-133]()

## Resolution Integration with Compilation

Module resolution integrates parsing, type checking, and refinement before verification and code generation. Refinement is handled by `RefinementTransformer` [Source/DafnyCore/Rewriters/RefinementTransformer.cs:115](), which transforms refining modules syntactically before resolution. Cloned nodes and types are handled by `Cloner` [Source/DafnyCore/AST/Cloner.cs:15]() and `Substituter` [Source/DafnyCore/AST/Substituter.cs:14]().

Sources: [Source/DafnyCore/Rewriters/RefinementTransformer.cs:1-136](), [Source/DafnyCore/AST/Cloner.cs:15-47](), [Source/DafnyCore/AST/Substituter.cs:14-31]()

## Two-Round Resolution Strategy

The resolution process uses a two-round strategy to handle forward references and mutually recursive definitions:

### Round 1: Initial Resolution
Executed via `ResolveNamesAndInferTypesForOneDeclarationInitial()`, handling constraints and witnesses for newtypes and subset types before resolving bodies [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs:86-124]().

Sources: [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs:86-124]()

### Round 2: Full Resolution
Executed via `ResolveNamesAndInferTypesForOneDeclaration()`, performing complete resolution of statements, bodies, and witness expressions [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs:126-147]().

Sources: [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs:126-147]()

## Error Reporting During Resolution

Resolution and pre-type errors are reported through `ResolverPass` and `BatchErrorReporter` via `reporter.Error(...)` or `ReportError(...)` [Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs:15-38](), capturing source locations via `IOrigin` / `Token`.

Sources: [Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs:15-38](), [Source/DafnyCore/Resolver/ModuleResolver.cs:36-100]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scripts/test-dafny.sh](Scripts/test-dafny.sh)
- [Scripts/test.sh](Scripts/test.sh)
- [Source/DafnyCore/AST/Expressions/Expression.cs](Source/DafnyCore/AST/Expressions/Expression.cs)
- [Source/DafnyCore/AST/TypeDeclarations/NewtypeDecl.cs](Source/DafnyCore/AST/TypeDeclarations/NewtypeDecl.cs)
- [Source/DafnyCore/AST/Types/UserDefinedType.cs](Source/DafnyCore/AST/Types/UserDefinedType.cs)
- [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/CheckTypeInferenceVisitor.cs](Source/DafnyCore/Resolver/NameResolutionAndTypeInference/CheckTypeInferenceVisitor.cs)
- [Source/DafnyCore/Resolver/PreType/Flows.cs](Source/DafnyCore/Resolver/PreType/Flows.cs)
- [Source/DafnyCore/Resolver/PreType/PreType2TypeUtil.cs](Source/DafnyCore/Resolver/PreType/PreType2TypeUtil.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeToType.cs](Source/DafnyCore/Resolver/PreType/PreTypeToType.cs)
- [Source/DafnyCore/Resolver/PreType/UnderspecificationDetector.cs](Source/DafnyCore/Resolver/PreType/UnderspecificationDetector.cs)
- [Source/DafnyCore/Resolver/TypeCharacteristicChecker.cs](Source/DafnyCore/Resolver/TypeCharacteristicChecker.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/AsIs-Verify.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/AsIs-Verify.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/AsIs-Verify.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/AsIs-Verify.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/EqualityTypes.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/EqualityTypes.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/EqualityTypesModuleExports.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/EqualityTypesModuleExports.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/ResolutionErrors7.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/ResolutionErrors7.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/TypeInstantiations.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/TypeInstantiations.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-4893.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-4893.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-4893.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-4893.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6154a.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6154a.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6154a.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6154a.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6154b.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6154b.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6154b.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6154b.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6317a.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6317a.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6317a.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6317a.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6317b.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6317b.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6317b.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6317b.dfy.expect)

</details>



## Purpose and Scope

This page documents Dafny's type system from an implementation perspective, focusing on how types are represented, inferred, and checked during compilation and verification. For user-facing documentation about Dafny's types and their usage, see the types reference. For information about name resolution that precedes type checking, see [Module Resolution](#2.2). For how types are translated to the verification backend, see [Boogie Translation](#2.4).

Sources: [Source/DafnyCore/Resolver/PreType/PreTypeToType.cs:15-26]()

## Type System Architecture

Dafny's type system operates in multiple coordinated phases during compilation, utilizing the PreType system and fix-point flow updates:

```mermaid
graph TD
    Source["Source Code"] --> Parser["Parser"]
    Parser --> AST["AST with Type Annotations"]
    
    AST --> PreTypePhase["PreType Resolution Phase"]
    PreTypePhase --> ConstraintGen["Constraint Generation"]
    ConstraintGen --> FlowUpdates["Flows & Fixpoint Updates<br/>Flow.Update()"]
    FlowUpdates --> PreTypesAssigned["PreTypes Assigned"]
    
    PreTypesAssigned --> TypeInference["Type Inference & PreTypeToTypeVisitor"]
    TypeInference --> ConcreteTypes["Concrete Types"]
    
    ConcreteTypes --> TypeCheck["UnderspecificationDetector"]
    TypeCheck --> BoogieTranslation["Boogie Type Translation"]
    
    BoogieTranslation --> Verification["Verification"]
```

**Phase Descriptions:**

1. **Type AST Construction** - Types are parsed and represented as AST nodes derived from the `Type` base class.
2. **PreType Resolution** - Initial type inference using constraint-based and flow-based systems where `Flow` objects (like `FlowIntoVariable` and `FlowBetweenExpressions`) compute fix points via `Flow.Update()` [Source/DafnyCore/Resolver/PreType/Flows.cs:19-42]().
3. **Type Conversion (`PreTypeToTypeVisitor`)** - Fills in types for expressions and declarations using `PreType2TypeUtil.Combine()` [Source/DafnyCore/Resolver/PreType/PreTypeToType.cs:16-60]().
4. **Type Checking & Underspecification Detection (`UnderspecificationDetector`)** - Validates that all types and variables are fully determined and conform to constraints [Source/DafnyCore/Resolver/PreType/UnderspecificationDetector.cs:21-34]().

Sources: [Source/DafnyCore/Resolver/PreType/Flows.cs:19-42](), [Source/DafnyCore/Resolver/PreType/PreTypeToType.cs:16-60](), [Source/DafnyCore/Resolver/PreType/UnderspecificationDetector.cs:21-34]()

## Type Categories

### Value Types vs Reference Types

Dafny distinguishes between value types and reference types based on heap allocation and structure:

**Value Types** (stored by value, not in heap):
- **Basic scalar types**: `bool`, `char`, `int`, `nat`, `real`, `ORDINAL`, bitvectors (`bv0`, `bv1`, `bv8`, etc.)
- **Floating-point types**: `fp64` (`Fp64Type`)
- **Collection types**: `set<T>`, `iset<T>`, `multiset<T>`, `seq<T>`, `map<K,V>`, `imap<K,V>`
- **Datatype values**: Inductive and coinductive datatypes
- **Function types**: Arrow types (`ArrowType`)
- **Derived types**: Subset types and newtypes (`NewtypeDecl`, `SubsetTypeDecl`)

**Reference Types** (heap-allocated):
- **Class types**: User-defined classes and traits (`UserDefinedType`, `TraitDecl`)
- **Array types**: `array<T>`, `array2<T>`, etc.
- **Iterator types**: Iterator declarations (`IteratorDecl`)
- **Nullable variants**: Reference types with a `?` suffix (e.g., `ClassLikeDecl { IsReferenceTypeDecl: true }`) [Source/DafnyCore/AST/Types/UserDefinedType.cs:100-104]()

Sources: [Source/DafnyCore/AST/Types/UserDefinedType.cs:100-104](), [Source/DafnyCore/Resolver/PreType/PreType2TypeUtil.cs:46-87]()

## Type AST Representation

All Dafny types are represented as AST nodes in a hierarchy rooted at the abstract `Type` class:

```mermaid
graph TD
    Type["Type<br/>(abstract base)"]
    
    Type --> BasicType["BasicType"]
    Type --> UserDefinedType["UserDefinedType"]
    Type --> CollectionType["Collection Types"]
    Type --> TypeProxy["TypeProxy / PreTypeProxy"]
    Type --> ArrowType["ArrowType"]
    
    UserDefinedType --> ClassType["ClassLikeDecl / TraitDecl"]
    UserDefinedType --> NewtypeDecl["NewtypeDecl"]
    UserDefinedType --> SubsetTypeDecl["SubsetTypeDecl"]
    
    TypeProxy --> InferredTypeProxy["InferredTypeProxy"]
    TypeProxy --> TypeRefinementWrapper["TypeRefinementWrapper"]
    TypeProxy --> BottomTypePlaceholder["BottomTypePlaceholder"]
```

**Key Type Classes & Utilities:**

| Class / Component | Purpose | Source Location |
|-------------------|---------|-----------------|
| `UserDefinedType` | Represents user-named types, classes, datatypes, newtypes, and subset types | [Source/DafnyCore/AST/Types/UserDefinedType.cs:9-10]() |
| `NewtypeDecl` | Represents a `newtype` declaration with a base type and optional constraint | [Source/DafnyCore/AST/TypeDeclarations/NewtypeDecl.cs:8-18]() |
| `PreTypeToTypeVisitor` | Assigns concrete/refinable types to AST nodes from PreTypes | [Source/DafnyCore/Resolver/PreType/PreTypeToType.cs:27-37]() |
| `TypeRefinementWrapper` | Type proxy wrapper used during the type refinement phase | [Source/DafnyCore/AST/Expressions/Expression.cs:65-70]() |
| `BottomTypePlaceholder` | Represents bottom types (unsatisfiable constraint placeholders) during refinement | [Source/DafnyCore/Resolver/PreType/PreTypeToType.cs:23-26]() |

Sources: [Source/DafnyCore/AST/Types/UserDefinedType.cs:9-10](), [Source/DafnyCore/AST/TypeDeclarations/NewtypeDecl.cs:8-18](), [Source/DafnyCore/Resolver/PreType/PreTypeToType.cs:15-37](), [Source/DafnyCore/AST/Expressions/Expression.cs:65-70]()

## The PreType System and Flow Engine

Dafny utilizes a **PreType** inference engine where types are recomputed iteratively via `Flow` objects until reaching a fixed point [Source/DafnyCore/Resolver/PreType/Flows.cs:18-28]().

```mermaid
graph LR
    FlowSource["Source Expression / LHS"] -->|Flow.Update()| FlowSink["Sink Expression / RHS"]
    FlowSink --> JoinAndUpdate["Flow.JoinAndUpdate()<br/>Combines Base & Subsets"]
    JoinAndUpdate --> Fixpoint{"Fixpoint Reached?"}
    Fixpoint -->|No| FlowSource
    Fixpoint -->|Yes| PreType2Type["PreType2TypeUtil.PreType2Type()<br/>Produces Final Type"]
```

### Flow Mechanics and Join Operations

- **`Flow` Abstract Base Class**: Defines `Update(FlowContext context)` which propagates type information between expressions or variables (e.g., assignment LHS/RHS, if-then-else branches) [Source/DafnyCore/Resolver/PreType/Flows.cs:29-42]().
- **`Flow.Join`**: Computes the least upper bound or join between two types `a` and `b`, navigating towers of subset types (`Type.GetTowerOfSubsetTypes`) and verifying type parameter variances [Source/DafnyCore/Resolver/PreType/Flows.cs:133-174]().
- **`PreType2TypeVisitor`**: Combines user-supplied declarations (`NewtypeDecl`, `SubsetTypeDecl`, `ConstantField`) with inferred pre-types [Source/DafnyCore/Resolver/PreType/PreTypeToType.cs:39-60]().

Sources: [Source/DafnyCore/Resolver/PreType/Flows.cs:18-174](), [Source/DafnyCore/Resolver/PreType/PreTypeToType.cs:39-60]()

## Type Checking and Underspecification Detection

Once PreTypes are resolved and converted, `CheckTypeInferenceVisitor` and `UnderspecificationDetector` run to ensure all variables and expressions have fully determined types [Source/DafnyCore/Resolver/PreType/UnderspecificationDetector.cs:16-34](), [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/CheckTypeInferenceVisitor.cs:17-35]().

```mermaid
graph TD
    CheckStart["CheckTypeInferenceVisitor.VisitOneDeclaration()"] --> CheckNewtype["Check Newtype Base Determination"]
    CheckStart --> CheckSubset["Check SubsetType Base Determination"]
    CheckStart --> CheckSharedDestructors["Check Datatype Shared Destructors"]
    
    CheckNewtype --> IsDetermined{"IsDetermined()?"}
    IsDetermined -->|No| ReportError["Report Underspecified Type Error<br/>(ResolutionErrors.ErrorId.r_newtype_base_undetermined)"]
    IsDetermined -->|Yes| Success["Proceed to Verification"]
```

- **Underspecification Detection**: `UnderspecificationDetector.Check` verifies that bounds, constants, variables, and subset base types are fully determined and do not contain forbidden elements like `ORDINAL` where disallowed [Source/DafnyCore/Resolver/PreType/UnderspecificationDetector.cs:21-60]().
- **Shared Destructor Consistency**: Validates that shared datatype destructors agree in type and ghost status across constructors [Source/DafnyCore/Resolver/PreType/UnderspecificationDetector.cs:79-99]().

Sources: [Source/DafnyCore/Resolver/PreType/UnderspecificationDetector.cs:21-110](), [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/CheckTypeInferenceVisitor.cs:28-60]()

Sources: [Source/DafnyCore/Resolver/PreType/Flows.cs](), [Source/DafnyCore/Resolver/PreType/PreTypeToType.cs](), [Source/DafnyCore/Resolver/PreType/UnderspecificationDetector.cs](), [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/CheckTypeInferenceVisitor.cs](), [Source/DafnyCore/AST/Types/UserDefinedType.cs](), [Source/DafnyCore/AST/Expressions/Expression.cs](), [Source/DafnyCore/AST/TypeDeclarations/NewtypeDecl.cs](), [Source/DafnyCore/Resolver/PreType/PreType2TypeUtil.cs]()

---

# Page: Boogie Translation

# Boogie Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/AST/Grammar/Printer/Printer.Statement.cs](Source/DafnyCore/AST/Grammar/Printer/Printer.Statement.cs)
- [Source/DafnyCore/AST/Modules/DefaultClassDecl.cs](Source/DafnyCore/AST/Modules/DefaultClassDecl.cs)
- [Source/DafnyCore/AST/Statements/ControlFlow/BreakOrContinueStmt.cs](Source/DafnyCore/AST/Statements/ControlFlow/BreakOrContinueStmt.cs)
- [Source/DafnyCore/AST/TypeDeclarations/ArrayClassDecl.cs](Source/DafnyCore/AST/TypeDeclarations/ArrayClassDecl.cs)
- [Source/DafnyCore/AST/TypeDeclarations/TopLevelDecl.cs](Source/DafnyCore/AST/TypeDeclarations/TopLevelDecl.cs)
- [Source/DafnyCore/DafnyPrelude.bpl](Source/DafnyCore/DafnyPrelude.bpl)
- [Source/DafnyCore/Prelude/PreludeCore.bpl](Source/DafnyCore/Prelude/PreludeCore.bpl)
- [Source/DafnyCore/Resolver/GhostInterestVisitor.cs](Source/DafnyCore/Resolver/GhostInterestVisitor.cs)
- [Source/DafnyCore/Resolver/TailRecursion.cs](Source/DafnyCore/Resolver/TailRecursion.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.BoogieFactory.cs](Source/DafnyCore/Verifier/BoogieGenerator.BoogieFactory.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Decreases.cs](Source/DafnyCore/Verifier/BoogieGenerator.Decreases.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs](Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs](Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Extremes.cs](Source/DafnyCore/Verifier/BoogieGenerator.Extremes.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Fields.cs](Source/DafnyCore/Verifier/BoogieGenerator.Fields.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Functions.Wellformedness.cs](Source/DafnyCore/Verifier/BoogieGenerator.Functions.Wellformedness.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs](Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Iterators.cs](Source/DafnyCore/Verifier/BoogieGenerator.Iterators.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.LetExpr.cs](Source/DafnyCore/Verifier/BoogieGenerator.LetExpr.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs](Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.SplitExpr.cs](Source/DafnyCore/Verifier/BoogieGenerator.SplitExpr.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Types.cs](Source/DafnyCore/Verifier/BoogieGenerator.Types.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.cs](Source/DafnyCore/Verifier/BoogieGenerator.cs)
- [Source/DafnyCore/Verifier/Datatypes/BoogieGenerator.DataTypes.cs](Source/DafnyCore/Verifier/Datatypes/BoogieGenerator.DataTypes.cs)
- [Source/DafnyCore/Verifier/ProofObligationDescription.cs](Source/DafnyCore/Verifier/ProofObligationDescription.cs)
- [Source/DafnyCore/Verifier/Statements/BoogieGenerator.TrStatement.cs](Source/DafnyCore/Verifier/Statements/BoogieGenerator.TrStatement.cs)
- [Source/DafnyPipeline.Test/expectedProverLog.smt2](Source/DafnyPipeline.Test/expectedProverLog.smt2)
- [Source/DafnyRuntime.Tests/CsRuntimeTest.cs](Source/DafnyRuntime.Tests/CsRuntimeTest.cs)
- [Source/DafnyRuntime.Tests/TupleTest.cs](Source/DafnyRuntime.Tests/TupleTest.cs)
- [Source/DafnyRuntime/AssemblyInfo.cs](Source/DafnyRuntime/AssemblyInfo.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/CoinductiveProofs.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/CoinductiveProofs.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/SubsetTypes.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/SubsetTypes.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny1/SchorrWaite.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny1/SchorrWaite.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny1/SchorrWaite.dfy.refresh.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny1/SchorrWaite.dfy.refresh.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6395.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6395.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6395.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6395.dfy.expect)
- [docs/dev/news/6396.fix](docs/dev/news/6396.fix)

</details>



## Purpose and Scope

This page describes how the Dafny verifier translates Dafny's typed abstract syntax tree (AST) into Boogie's intermediate verification language. After the Dafny source code has been parsed ([2.1]()), resolved ([2.2]()), and type-checked ([2.3]()), the `BoogieGenerator` class produces a Boogie program consisting of verification conditions (VCs) that are then passed to the verification backend ([2.5]()).

This translation is the critical step that bridges Dafny's high-level specifications and code to the low-level logical formulas that SMT solvers can verify.

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs:47-114]()

## Translation Architecture

The Boogie translation process transforms Dafny's typed AST into a Boogie program, which consists of procedures, implementations, functions, axioms, and type declarations. The `BoogieGenerator` class orchestrates this translation.

### High-Level Translation Flow

```mermaid
graph TD
    DafnyAST["Program (Typed AST)"]
    BoogieGen["BoogieGenerator"]
    BoogieProgram["Bpl.Program (sink)"]
    Prelude["DafnyPrelude.bpl"]
    
    DafnyAST -->|"AddTopLevelDecl"| BoogieGen
    Prelude -->|"ReadPrelude()"| BoogieGen
    BoogieGen -->|"produces"| BoogieProgram
    
    subgraph "BoogieProgram Contents"
        Procedures["Procedures (method specs)"]
        Implementations["Implementations (method bodies)"]
        Functions["Functions (Dafny functions)"]
        Axioms["Axioms (type/function axioms)"]
        TypeCtors["Type Constructors"]
    end
    
    BoogieProgram --> Procedures
    BoogieProgram --> Implementations
    BoogieProgram --> Functions
    BoogieProgram --> Axioms
    BoogieProgram --> TypeCtors
```
Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs:47-114]()

### BoogieGenerator Class Structure

The `BoogieGenerator` class at [Source/DafnyCore/Verifier/BoogieGenerator.cs:47]() is the central orchestrator for Boogie translation. It maintains translation state and provides methods for translating different Dafny constructs.

| Component | Type | Purpose |
|-----------|------|---------|
| `sink` | `Bpl.Program` | Target Boogie program being constructed |
| `Predef` | `PredefinedDecls` | Predefined Boogie declarations (types, functions) |
| `classes` | `Dictionary<TopLevelDecl, Bpl.Constant>` | Maps Dafny classes to Boogie constants |
| `fields` | `Dictionary<Field, Bpl.Constant>` | Maps Dafny fields to Boogie field constants |
| `fieldFunctions` | `Dictionary<Field, Bpl.Function>` | Maps Dafny fields to Boogie accessor functions |
| `functionFuel` | `List<FuelConstant>` | Tracks fuel for function unrolling |
| `functionReveals` | `Dictionary<Function, Bpl.Expr>` | Tracks reveal predicates for opaque functions |
| `ExpressionTranslator` | nested class | Translates Dafny expressions to Boogie |

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs:138-168]()

## Predefined Declarations and Prelude

### DafnyPrelude.bpl

The translation begins by loading the Boogie prelude from `DafnyPrelude.bpl` [Source/DafnyCore/DafnyCore.csproj:46](), which defines fundamental Boogie types and functions used throughout verification.

```mermaid
graph LR
    ReadPrelude["ReadPrelude()"]
    PreludeFile["DafnyPrelude.bpl"]
    Parse["BplParser.Parse()"]
    PredefDecls["PredefinedDecls"]
    
    ReadPrelude -->|"reads"| PreludeFile
    PreludeFile -->|"parsed by"| Parse
    Parse -->|"creates"| PredefDecls
    
    subgraph "Predef Contents"
        RefType["RefType"]
        BoxType["BoxType"]
        HeapType["HeapType"]
        SetType["SetType, ISetType"]
        SeqType["SeqType"]
        MapType["MapType, IMapType"]
        ArrayLength["ArrayLength"]
        Ty["Ty (type encoding)"]
        TyTag["TyTag"]
    end
    
    PredefDecls --> RefType
    PredefDecls --> BoxType
    PredefDecls --> HeapType
    PredefDecls --> SetType
    PredefDecls --> SeqType
    PredefDecls --> MapType
    PredefDecls --> ArrayLength
    PredefDecls --> Ty
    PredefDecls --> TyTag
```
Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs:106-113](), [Source/DafnyCore/DafnyPrelude.bpl:18-99]()

## Translation of Dafny Constructs

### Type Translation

Dafny types are translated to Boogie types using the type encoding scheme via `Ty` [Source/DafnyCore/DafnyPrelude.bpl:18]() and type constructors.

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.Types.cs:30-80](), [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs:104-149]()

### Expression Translation

The nested `ExpressionTranslator` class [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs:14]() translates Dafny expressions to Boogie expressions, maintaining context about heap state, reads frames, and modifies frames.

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs:14-103]()

### Method and Function Translation

Methods and functions are translated into Boogie procedures, implementations, or functions.

```mermaid
graph TD
    DafnyMethod["MethodOrConstructor"]
    DafnyFunction["Function"]
    
    AddMethodTop["AddMethod_Top()"]
    AddFunctionTop["AddFunction_Top()"]
    
    DafnyMethod --> AddMethodTop
    DafnyFunction --> AddFunctionTop
    
    AddMethodTop --> SpecWF["SpecWellformedness"]
    AddMethodTop --> CallProc["Call Procedure"]
    AddMethodTop --> ImplProc["Implementation"]
    
    AddFunctionTop --> FunctionDecl["Bpl.Function"]
    AddFunctionTop --> FunctionAxioms["AddFunctionAxiom()"]
    AddFunctionTop --> FunctionWF["FunctionWellformednessChecker"]
```
Sources: [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs:151-165](), [Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs:16-60]()

## Verification Conditions and Proof Obligations

The translation generates verification conditions (VCs) represented as `ProofObligationDescription` instances [Source/DafnyCore/Verifier/ProofObligationDescription.cs:13](), which map to Boogie assertions (`Bpl.AssertCmd`).

Sources: [Source/DafnyCore/Verifier/ProofObligationDescription.cs:13-69]()

## Fuel, Decreases, and Function Opacity

Dafny uses a fuel mechanism and termination metrics (`decreases` clauses) to control function unrolling and ensure termination during verification [Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs:16-60](). Opaque functions hide their bodies until explicitly revealed.

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs:141-142](), [Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs:16-60]()

## Wellformedness Checking

Before verifying specifications, `CheckWellformed` and `WFOptions` ensure that expressions and statements are safe to evaluate, checking array bounds, division by zero, null dereferences, and read frames [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs:38-114]().

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs:38-153]()

## Translation Workflow

```mermaid
graph TD
    Start["BoogieGenerator Constructor"] --> ReadPrelude["ReadPrelude()"]
    ReadPrelude --> TranslateDecls["Translate Top-Level Declarations"]
    TranslateDecls --> AddClassMembers["AddClassMembers()"]
    AddClassMembers --> TranslateFunctions["AddFunction_Top()"]
    AddClassMembers --> TranslateMethods["AddMethod_Top()"]
    TranslateMethods --> TrStmt["TrStmt()"]
    TrStmt --> TrExpr["ExpressionTranslator.TrExpr()"]
```
Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs:95-114](), [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs:13-93]()

## Key Translation Methods Reference

| Method | Purpose | File Location |
|--------|---------|---------------|
| `BoogieGenerator()` | Initializes generator and loads prelude | [Source/DafnyCore/Verifier/BoogieGenerator.cs:95-114]() |
| `AddClassMembers()` | Translates members of classes and traits | [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs:13-93]() |
| `AddFunction_Top()` | Translates a Dafny function | [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs:151-165]() |
| `AddFunctionAxiom()` | Generates definition and decreases axioms | [Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs:16-60]() |
| `CheckWellformedAndAssume()` | Validates expression wellformedness | [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs:136-153]() |
| `TrStmt()` | Translates Dafny statements to Boogie commands | [Source/DafnyCore/Verifier/Statements/BoogieGenerator.TrStatement.cs:17-31]() |

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs:47-114](), [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs:13-93]()

---

# Page: Verification Pipeline

# Verification Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/Dafny/Dafny.cs](Source/Dafny/Dafny.cs)
- [Source/DafnyCore/DafnyConsolePrinter.cs](Source/DafnyCore/DafnyConsolePrinter.cs)
- [Source/DafnyCore/Generic/BatchErrorReporter.cs](Source/DafnyCore/Generic/BatchErrorReporter.cs)
- [Source/DafnyCore/Generic/ConsoleErrorReporter.cs](Source/DafnyCore/Generic/ConsoleErrorReporter.cs)
- [Source/DafnyCore/Generic/DafnyDiagnostic.cs](Source/DafnyCore/Generic/DafnyDiagnostic.cs)
- [Source/DafnyCore/Generic/ErrorReporter.cs](Source/DafnyCore/Generic/ErrorReporter.cs)
- [Source/DafnyCore/Generic/ErrorReporterExtensions.cs](Source/DafnyCore/Generic/ErrorReporterExtensions.cs)
- [Source/DafnyCore/Generic/Reporting.cs](Source/DafnyCore/Generic/Reporting.cs)
- [Source/DafnyCore/Pipeline/Compilation.cs](Source/DafnyCore/Pipeline/Compilation.cs)
- [Source/DafnyCore/Pipeline/Events/DeterminedRootFiles.cs](Source/DafnyCore/Pipeline/Events/DeterminedRootFiles.cs)
- [Source/DafnyCore/Pipeline/Events/FinishedParsing.cs](Source/DafnyCore/Pipeline/Events/FinishedParsing.cs)
- [Source/DafnyCore/Pipeline/Events/FinishedResolution.cs](Source/DafnyCore/Pipeline/Events/FinishedResolution.cs)
- [Source/DafnyCore/Pipeline/Events/InternalCompilationException.cs](Source/DafnyCore/Pipeline/Events/InternalCompilationException.cs)
- [Source/DafnyCore/Pipeline/ObservableErrorReporter.cs](Source/DafnyCore/Pipeline/ObservableErrorReporter.cs)
- [Source/DafnyCore/Pipeline/ResolutionResult.cs](Source/DafnyCore/Pipeline/ResolutionResult.cs)
- [Source/DafnyCore/Pipeline/TextDocumentLoader.cs](Source/DafnyCore/Pipeline/TextDocumentLoader.cs)
- [Source/DafnyCore/ProofDependencyWarnings.cs](Source/DafnyCore/ProofDependencyWarnings.cs)
- [Source/DafnyCore/Resolver/SubsetConstraintGhostChecker.cs](Source/DafnyCore/Resolver/SubsetConstraintGhostChecker.cs)
- [Source/DafnyCore/Verifier/ProofDependency.cs](Source/DafnyCore/Verifier/ProofDependency.cs)
- [Source/DafnyCore/Verifier/ProofDependencyManager.cs](Source/DafnyCore/Verifier/ProofDependencyManager.cs)
- [Source/DafnyDriver/CSVTestLogger.cs](Source/DafnyDriver/CSVTestLogger.cs)
- [Source/DafnyDriver/CliCompilation.cs](Source/DafnyDriver/CliCompilation.cs)
- [Source/DafnyDriver/Commands/AuditCommand.cs](Source/DafnyDriver/Commands/AuditCommand.cs)
- [Source/DafnyDriver/Commands/BuildCommand.cs](Source/DafnyDriver/Commands/BuildCommand.cs)
- [Source/DafnyDriver/Commands/DeadCodeCommand.cs](Source/DafnyDriver/Commands/DeadCodeCommand.cs)
- [Source/DafnyDriver/Commands/GenerateTestsCommand.cs](Source/DafnyDriver/Commands/GenerateTestsCommand.cs)
- [Source/DafnyDriver/Commands/ResolveCommand.cs](Source/DafnyDriver/Commands/ResolveCommand.cs)
- [Source/DafnyDriver/Commands/RunCommand.cs](Source/DafnyDriver/Commands/RunCommand.cs)
- [Source/DafnyDriver/Commands/TestCommand.cs](Source/DafnyDriver/Commands/TestCommand.cs)
- [Source/DafnyDriver/Commands/TranslateCommand.cs](Source/DafnyDriver/Commands/TranslateCommand.cs)
- [Source/DafnyDriver/Commands/VerifyCommand.cs](Source/DafnyDriver/Commands/VerifyCommand.cs)
- [Source/DafnyDriver/JsonVerificationLogger.cs](Source/DafnyDriver/JsonVerificationLogger.cs)
- [Source/DafnyDriver/Legacy/LegacyJsonVerificationLogger.cs](Source/DafnyDriver/Legacy/LegacyJsonVerificationLogger.cs)
- [Source/DafnyDriver/Legacy/LegacyTextVerificationLogger.cs](Source/DafnyDriver/Legacy/LegacyTextVerificationLogger.cs)
- [Source/DafnyDriver/Legacy/LegacyVerificationResultLogger.cs](Source/DafnyDriver/Legacy/LegacyVerificationResultLogger.cs)
- [Source/DafnyDriver/TextVerificationLogger.cs](Source/DafnyDriver/TextVerificationLogger.cs)
- [Source/DafnyDriver/VerificationResultLogger.cs](Source/DafnyDriver/VerificationResultLogger.cs)
- [Source/DafnyLanguageServer.Test/Various/CancelVerificationTest.cs](Source/DafnyLanguageServer.Test/Various/CancelVerificationTest.cs)
- [Source/DafnyTestGeneration/FirstPass.cs](Source/DafnyTestGeneration/FirstPass.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/CSVLogger.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/CSVLogger.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/CoverageReport.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/CoverageReport.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/JsonLogger.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/JsonLogger.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/MultipleLoggers.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/MultipleLoggers.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/ProofDependencies.dfy_combined.html.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/ProofDependencies.dfy_combined.html.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/ProofDependencies.dfy_combined_limited.html.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/ProofDependencies.dfy_combined_limited.html.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/ProofDependencies.dfy_verification.html.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/ProofDependencies.dfy_verification.html.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/ProofDependencyLogging.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/ProofDependencyLogging.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/ProofDependencyWarnings.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/ProofDependencyWarnings.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/TextLogger.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/TextLogger.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/TextLoggerBatch.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/logger/TextLoggerBatch.dfy)

</details>



## Purpose and Scope

This document describes the end-to-end verification pipeline in Dafny, which takes parsed and resolved Dafny programs through verification using the Boogie verification engine and Z3 SMT solver. The pipeline is orchestrated by the `Compilation` (`[Source/DafnyCore/Pipeline/Compilation.cs:35-35]()`) and `CliCompilation` (`[Source/DafnyDriver/CliCompilation.cs:27-27]()`) classes and produces verification results for individual symbols (methods, functions, etc.).

For information about parsing and resolution phases that precede verification, see [Module Resolution](#2.2). For details on how Dafny translates to Boogie's intermediate verification language, see [Boogie Translation](#2.4). For information about the Language Server's handling of verification, see [Project Management](#4.2).

Sources: `[Source/DafnyCore/Pipeline/Compilation.cs:35-80]()`, `[Source/DafnyDriver/CliCompilation.cs:27-53]()`

---

## Overview of the Pipeline

The verification pipeline consists of several stages that transform Dafny source code into verification conditions and produce verification results:

```mermaid
graph TD
    Input["Compilation_Start"] --> Parse["DafnyLangParser_Parse"]
    Parse --> Resolve["DafnyLangSymbolResolver_ResolveSymbols"]
    Resolve --> Translate["BoogieGenerator"]
    Translate --> Verify["ExecutionEngine_VerifyTask"]
    Verify --> Results["CanVerifyResult"]
```
**Sources:** `[Source/DafnyCore/Pipeline/Compilation.cs:110-114]()`, `[Source/DafnyDriver/CliCompilation.cs:155-170]()`

---

## The Compilation Class

The `Compilation` class in `[Source/DafnyCore/Pipeline/Compilation.cs:35-35]()` is the central orchestrator of the verification pipeline. It manages the lifecycle of a single version of a program and coordinates the various stages.

### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| **Lifecycle Management** | `Start()` (`[Source/DafnyCore/Pipeline/Compilation.cs:132-140]()`) initiates compilation, `Dispose()` cleans up |
| **Stage Orchestration** | `ParsedProgram`, `Resolution` tasks sequence the pipeline (`[Source/DafnyCore/Pipeline/Compilation.cs:71-72]()`) |
| **Verification Coordination** | `VerifySymbol()`, `VerifyLocation()` trigger verification |
| **Result Streaming** | `Updates` observable streams `ICompilationEvent` (`[Source/DafnyCore/Pipeline/Compilation.cs:61-62]()`) |
| **Caching** | `translatedModules`, `tasksPerVerifiable` cache translation results (`[Source/DafnyCore/Pipeline/Compilation.cs:50-54]()`) |

### Core Fields

```mermaid
classDiagram
    class Compilation {
        +ExecutionEngine boogieEngine
        +CompilationInput Input
        +IObservable~ICompilationEvent~ Updates
        +Task~Program?~ ParsedProgram
        +Task~ResolutionResult?~ Resolution
        -IProgramVerifier verifier
    }
    
    class CompilationInput {
        +DafnyOptions Options
        +DafnyProject Project
    }
    
    Compilation --> CompilationInput
```

Sources: `[Source/DafnyCore/Pipeline/Compilation.cs:35-78]()`, `[Source/DafnyCore/Pipeline/Compilation.cs:80-114]()`

---

## Pipeline Stages

### Stage 1: Parsing and Resolution

After `Start()` is called, the `Compilation` class initiates parsing via `TextDocumentLoader` (`[Source/DafnyCore/Pipeline/TextDocumentLoader.cs:34-40]`) and symbol resolution via `ISymbolResolver` (`[Source/DafnyCore/Pipeline/TextDocumentLoader.cs:42-49]()`).

The parsing phase produces a `Program` AST, and the resolution phase produces a `ResolutionResult` containing the resolved program and verifiable symbols.

Sources: `[Source/DafnyCore/Pipeline/Compilation.cs:110-112]`, `[Source/DafnyCore/Pipeline/TextDocumentLoader.cs:34-89]()`

### Stage 2: Translation to Boogie

When verification is requested, the pipeline translates Dafny members to Boogie procedures and verification tasks using `BoogieGenerator`.

Sources: `[Source/DafnyCore/Pipeline/Compilation.cs:50-54]()`

### Stage 3: Verification Execution

The `ExecutionEngine` from Boogie executes verification tasks (`[Source/DafnyDriver/CliCompilation.cs:51-52]()`), interacting with Z3 to produce `VerificationTaskResult` items (`[Source/DafnyCore/ProofDependencyWarnings.cs:9-9]()`).

Sources: `[Source/DafnyCore/Pipeline/Compilation.cs:268-330]`, `[Source/DafnyDriver/CliCompilation.cs:51-53]()`

---

## Verification Task Management

### Verifying Symbols

The `VerifyAllLazily` method in `CliCompilation` coordinates bulk symbol verification:

```mermaid
graph TD
    VerifyAll["CliCompilation_VerifyAllLazily"] --> Sub["Compilation_Updates_Subscribe"]
    Sub --> Identify["CanVerifyPartsIdentified"]
    Identify --> TaskResult["VerificationTaskResult"]
    TaskResult --> Logger["VerificationResultLogger"]
```

Sources: `[Source/DafnyDriver/CliCompilation.cs:155-170]`, `[Source/DafnyDriver/VerificationResultLogger.cs:101-114]()`

### Verification Results

Results flow through the observable stream as specific event types, handled by `CliCompilation` and logged via `VerificationResultLogger` (`[Source/DafnyDriver/VerificationResultLogger.cs:36-76]()`).

Sources: `[Source/DafnyDriver/CliCompilation.cs:115-147]`, `[Source/DafnyDriver/VerificationResultLogger.cs:101-114]()`

---

## BoogieGenerator Translation

`BoogieGenerator` translates Dafny constructs (methods, functions, loops, assertions) into Boogie `Procedure`, `Implementation`, and `Axiom` nodes.

Sources: `[Source/DafnyCore/DafnyConsolePrinter.cs:82-111]()`

---

## Execution Engine and Verification

The `ExecutionEngine` (`[Source/DafnyDriver/CliCompilation.cs:51-51]()`) manages verification condition generation and invocation of the Z3 SMT solver.

### Verification Task Results

Each verification task produces a `VerificationTaskResult` containing outcome status (`SolverOutcome`), resource counts, and assertion lists (`[Source/DafnyCore/ProofDependencyWarnings.cs:9-9]()`, `[Source/DafnyCore/DafnyConsolePrinter.cs:13-21]()`).

Sources: `[Source/DafnyCore/ProofDependencyWarnings.cs:9-9]`, `[Source/DafnyCore/DafnyConsolePrinter.cs:13-21]()`

---

## CLI Verification Flow

The `VerifyCommand` provides the command-line interface for verification (`[Source/DafnyDriver/Commands/VerifyCommand.cs:38-46]()`). It initializes `CliCompilation`, starts the compilation process, subscribes to verification results, and reports statistics (`[Source/DafnyDriver/Commands/VerifyCommand.cs:58-82]()`).

Sources: `[Source/DafnyDriver/Commands/VerifyCommand.cs:38-82]()`

---

## Key Configuration Options

Verification options are registered in `VerifyCommand` and `BoogieOptionBag`:
- `FilterSymbol` (`[Source/DafnyDriver/Commands/VerifyCommand.cs:32-33]()`)
- `FilterPosition` (`[Source/DafnyDriver/Commands/VerifyCommand.cs:35-36]()`)
- `PerformanceStatisticsOption` (`[Source/DafnyDriver/Commands/VerifyCommand.cs:27-31]()`)

Sources: `[Source/DafnyDriver/Commands/VerifyCommand.cs:22-37]()`

---

## Error Reporting

Verification diagnostics are reported through `ObservableErrorReporter` and formatted via `DafnyConsolePrinter` (`[Source/DafnyCore/DafnyConsolePrinter.cs:82-111]()`) or `TextVerificationLogger` (`[Source/DafnyDriver/TextVerificationLogger.cs:11-93]()`).

Sources: `[Source/DafnyCore/DafnyConsolePrinter.cs:82-111]`, `[Source/DafnyDriver/TextVerificationLogger.cs:11-93]()`

---

## Proof Obligations

Proof dependency analysis and suspicious dependency warnings are handled by `ProofDependencyWarnings` (`[Source/DafnyCore/ProofDependencyWarnings.cs:11-44]()`) using `ProofDependencyManager`.

Sources: `[Source/DafnyCore/ProofDependencyWarnings.cs:11-53]()`

---

## Language Server Integration

The Language Server uses `Compilation` and `CliCompilation` infrastructure for background verification, handling document changes and cancellations gracefully (e.g., `CancelVerificationTest`, `[Source/DafnyLanguageServer.Test/Various/CancelVerificationTest.cs:14-33]()`).

Sources: `[Source/DafnyLanguageServer.Test/Various/CancelVerificationTest.cs:14-52]()`

---

# Page: Rewriters and Auditing

# Rewriters and Auditing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/AST/Attributes.cs](Source/DafnyCore/AST/Attributes.cs)
- [Source/DafnyCore/AST/Statements/Assignment/AssignStatement.cs](Source/DafnyCore/AST/Statements/Assignment/AssignStatement.cs)
- [Source/DafnyCore/AST/Statements/Methods/CallStmt.cs](Source/DafnyCore/AST/Statements/Methods/CallStmt.cs)
- [Source/DafnyCore/AST/Statements/Verification/HideRevealStmt.cs](Source/DafnyCore/AST/Statements/Verification/HideRevealStmt.cs)
- [Source/DafnyCore/Auditor/Assumption.cs](Source/DafnyCore/Auditor/Assumption.cs)
- [Source/DafnyCore/Rewriters/AutoRevealFunctionDependencies.cs](Source/DafnyCore/Rewriters/AutoRevealFunctionDependencies.cs)
- [Source/DafnyCore/Rewriters/ConstructorWarning.cs](Source/DafnyCore/Rewriters/ConstructorWarning.cs)
- [Source/DafnyCore/Rewriters/ExpectContracts.cs](Source/DafnyCore/Rewriters/ExpectContracts.cs)
- [Source/DafnyCore/Rewriters/IRewriter.cs](Source/DafnyCore/Rewriters/IRewriter.cs)
- [Source/DafnyCore/Rewriters/InductionRewriter.cs](Source/DafnyCore/Rewriters/InductionRewriter.cs)
- [Source/DafnyCore/Rewriters/LocalLinter.cs](Source/DafnyCore/Rewriters/LocalLinter.cs)
- [Source/DafnyCore/Rewriters/OpaqueMemberRewriter.cs](Source/DafnyCore/Rewriters/OpaqueMemberRewriter.cs)
- [Source/DafnyCore/Rewriters/PrecedenceLinter.cs](Source/DafnyCore/Rewriters/PrecedenceLinter.cs)
- [Source/DafnyCore/Rewriters/RunAllTestsMainMethod.cs](Source/DafnyCore/Rewriters/RunAllTestsMainMethod.cs)
- [Source/DafnyCore/Rewriters/TimeLimitRewriter.cs](Source/DafnyCore/Rewriters/TimeLimitRewriter.cs)
- [Source/DafnyCore/Triggers/SplitPartTriggerWriter.cs](Source/DafnyCore/Triggers/SplitPartTriggerWriter.cs)
- [Source/DafnyTestGeneration/Inlining/FunctionCallToMethodCallRewriter.cs](Source/DafnyTestGeneration/Inlining/FunctionCallToMethodCallRewriter.cs)
- [Source/DafnyTestGeneration/Inlining/RemoveShortCircuitRewriter.cs](Source/DafnyTestGeneration/Inlining/RemoveShortCircuitRewriter.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/auditor/TestAuditor.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/auditor/TestAuditor.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/auditor/TestAuditor.dfy-ietf.md.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/auditor/TestAuditor.dfy-ietf.md.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/auditor/TestAuditor.dfy.html.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/auditor/TestAuditor.dfy.html.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/auditor/TestAuditor.dfy.md.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/auditor/TestAuditor.dfy.md.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/PrecedenceLinter.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/PrecedenceLinter.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/PrecedenceLinter.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/PrecedenceLinter.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/traits/TraitMultiModule.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/traits/TraitMultiModule.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/traits/TraitMultiModule.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/traits/TraitMultiModule.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/triggers/emptyTrigger.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/triggers/emptyTrigger.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/triggers/emptyTrigger.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/triggers/emptyTrigger.dfy.expect)

</details>



## Purpose and Scope
This page details the Abstract Syntax Tree (AST) rewriter pipeline, specific transformation rewriters (such as opaque members, auto-reveal, and test runners), code linters, the Dafny verification auditor, and SMT trigger selection mechanisms within `DafnyCore`. Rewriters modify or augment the AST at various stages between parsing, resolution, and verification/compilation.

---

## 1. AST Rewriters Infrastructure
Dafny applies program transformations using classes implementing `IRewriter`. These rewriters plug into distinct phases of program analysis: `PreResolve`, `PostResolve`, and `PostResolveIntermediate`. 

For example, `RunAllTestsMainMethod` implements `IRewriter` to inject a synthetic test driver entry point when `--include-test-runner` is specified [Source/DafnyCore/Rewriters/RunAllTestsMainMethod.cs:11-19](). It creates a `SyntheticTestMainName` method during `PreResolve` [Source/DafnyCore/Rewriters/RunAllTestsMainMethod.cs:36-53]() and populates its body with test invocations during `PostResolve` [Source/DafnyCore/Rewriters/RunAllTestsMainMethod.cs:96-105]().

Similarly, `ExpectContracts` inserts dynamic checks for function and method contracts by wrapping declarations and rewriting calls [Source/DafnyCore/Rewriters/ExpectContracts.cs:8-18]().

### Diagram: Rewriter Pipeline Integration (Natural Language to Code Entity Space)
```mermaid
graph TD
    Parser["Parser Output AST"] --> PreResolvePhase["IRewriter.PreResolve()"]
    PreResolvePhase --> ModuleResolver["Module Resolution"]
    ModuleResolver --> PostResolveIntermediatePhase["IRewriter.PostResolveIntermediate()"]
    PostResolveIntermediatePhase --> PostResolvePhase["IRewriter.PostResolve()"]
    
    subgraph "Code Entity Space"
        PreResolvePhase --> RunAllTest[RunAllTestsMainMethod.cs:11]
        PreResolvePhase --> OpaqueRewriter[OpaqueMemberRewriter.cs:13]
        PostResolveIntermediatePhase --> LocalLinter[LocalLinter.cs:15]
        PostResolveIntermediatePhase --> PrecedenceLinter[PrecedenceLinter.cs:15]
        PostResolvePhase --> ExpectContracts[ExpectContracts.cs:18]
    end
```
*Sources: [Source/DafnyCore/Rewriters/RunAllTestsMainMethod.cs:11-53](), [Source/DafnyCore/Rewriters/ExpectContracts.cs:8-25](), [Source/DafnyCore/Rewriters/OpaqueMemberRewriter.cs:13-29](), [Source/DafnyCore/Rewriters/LocalLinter.cs:15-28](), [Source/DafnyCore/Rewriters/PrecedenceLinter.cs:15-33]()*

---

## 2. Opaque Members and Auto-Reveal
Functions or constant fields marked with `{:opaque}` or made implicitly opaque have their bodies hidden from the verifier outside their defining recursive clique. 

The `OpaqueMemberRewriter` manages this transformation [Source/DafnyCore/Rewriters/OpaqueMemberRewriter.cs:13-17](). During `PreResolve`, it scans classes for members requiring opacity (`ShouldBeRevealed`) [Source/DafnyCore/Rewriters/OpaqueMemberRewriter.cs:23-29](), [Source/DafnyCore/Rewriters/OpaqueMemberRewriter.cs:91-96]() and generates corresponding auto-generated reveal lemmas prefixed with `reveal_` [Source/DafnyCore/Rewriters/OpaqueMemberRewriter.cs:97-165](). During `PostResolveIntermediate`, lemmas are annotated with `revealedFunction` attributes linking back to the original function [Source/DafnyCore/Rewriters/OpaqueMemberRewriter.cs:31-41]().

Users can explicitly reveal or hide these members via `HideRevealStmt` [Source/DafnyCore/AST/Statements/Verification/HideRevealStmt.cs:9-20](). When a `reveal` statement [Source/DafnyCore/AST/Statements/Verification/HideRevealStmt.cs:74-142]() is processed during resolution, the resolver resolves the target member and injects the corresponding reveal call statement or un-opaques the offset member.

### Diagram: Opaque Member Processing Flow (Code Entity Space)
```mermaid
graph TD
    InputDecl["TopLevelDeclWithMembers"] --> CheckOpaque["OpaqueMemberRewriter.ShouldBeRevealed()"]
    CheckOpaque -->|True| GenLemma["OpaqueMemberRewriter.GenerateRevealLemma()"]
    GenLemma --> CreateLemmaObj["Create Lemma or TwoStateLemma"]
    CreateLemmaObj --> AddMember["Add reveal_ lemma to EnclosingClass.Members"]
    AddMember --> Annotate["OpaqueMemberRewriter.AnnotateRevealFunction()"]
    
    subgraph "Classes Involved"
        CheckOpaque --> OpaqueClass[OpaqueMemberRewriter.cs:91]
        GenLemma --> GenMethod[OpaqueMemberRewriter.cs:97]
        Annotate --> AnnMethod[OpaqueMemberRewriter.cs:42]
    end
```
*Sources: [Source/DafnyCore/Rewriters/OpaqueMemberRewriter.cs:13-165](), [Source/DafnyCore/AST/Statements/Verification/HideRevealStmt.cs:74-142]()*

---

## 3. Linters and Code Quality Checks
Dafny includes internal rewriters acting as static linters to catch stylistic issues, unusual precedence patterns, and redundant syntax:

- `PrecedenceLinter`: Inherits from `IRewriter` [Source/DafnyCore/Rewriters/PrecedenceLinter.cs:15-33]() and invokes `PrecedenceLinterVisitor` [Source/DafnyCore/Rewriters/PrecedenceLinter.cs:71-78]() to inspect expressions for suspicious operator precedence and indentation (e.g., lack of parentheses around `==>` or `&&`) [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/PrecedenceLinter.dfy:4-7]().
- `LocalLinter`: Runs during `PostResolveIntermediate` [Source/DafnyCore/Rewriters/LocalLinter.cs:15-28]() to check for patterns like useless `old` expressions (arguments not referencing the heap) via `UselessOldLinterVisitor` [Source/DafnyCore/Rewriters/LocalLinter.cs:30-49]() or suspicious negated assertions reminiscent of other languages [Source/DafnyCore/Rewriters/LocalLinter.cs:51-63]().

### Sources
* [Source/DafnyCore/Rewriters/PrecedenceLinter.cs:15-78]()
* [Source/DafnyCore/Rewriters/LocalLinter.cs:15-64]()
* [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/PrecedenceLinter.dfy:1-7]()

---

## 4. The Dafny Auditor
The auditor subsystem (`Microsoft.Dafny.Auditor`) inspects verified programs for trust assumptions, axioms, explicit overrides, and unproven components. 

The core data structures are `AssumptionDescription` and `Assumption` [Source/DafnyCore/Auditor/Assumption.cs:7-12](), [Source/DafnyCore/Auditor/Assumption.cs:114-124](). `AssumptionDescription` defines standard warnings and mitigations for items such as:
- Explicit `{:axiom}` attributes (`AssumptionDescription.HasAxiomAttribute`) [Source/DafnyCore/Auditor/Assumption.cs:13-17]()
- Disabled verification `{:verify false}` (`AssumptionDescription.HasVerifyFalseAttribute`) [Source/DafnyCore/Auditor/Assumption.cs:18-22]()
- Extern functions and clauses (`AssumptionDescription.ExternFunction`) [Source/DafnyCore/Auditor/Assumption.cs:23-28]()
- Statements like `assume` or `assume {:axiom}` (`AssumptionDescription.AssumeStatement`) [Source/DafnyCore/Auditor/Assumption.cs:40-56]()
- Termination relaxations (`decreases *` or `{:termination false}`) [Source/DafnyCore/Auditor/Assumption.cs:57-66]()

The `Assumption` record wraps a declaration, its source token, and an `AssumptionDescription` to format diagnostic warnings [Source/DafnyCore/Auditor/Assumption.cs:114-124]().

### Sources
* [Source/DafnyCore/Auditor/Assumption.cs:7-124]()

---

## 5. Trigger Selection
Quantifiers in Dafny rely heavily on SMT triggers for instantiation. Trigger selection determines which sub-expressions inside a quantified formula (`forall` or `exists`) are used as triggers by Z3.

The trigger selection and rewriting subsystem (including components like `SplitPartTriggerWriter`) analyzes quantified variables and partitions expressions to ensure complete matching terms without causing matching loops or instantiations on non-matching subterms.

### Sources
* [Source/DafnyCore/Triggers/SplitPartTriggerWriter.cs:1-1]()

---

# Page: Counterexamples and Test Generation

# Counterexamples and Test Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/Backends/CoverageInstrumenter.cs](Source/DafnyCore/Backends/CoverageInstrumenter.cs)
- [Source/DafnyCore/CoverageReport/CoverageLabel.cs](Source/DafnyCore/CoverageReport/CoverageLabel.cs)
- [Source/DafnyCore/CoverageReport/CoverageReport.cs](Source/DafnyCore/CoverageReport/CoverageReport.cs)
- [Source/DafnyCore/TestGenerationOptions.cs](Source/DafnyCore/TestGenerationOptions.cs)
- [Source/DafnyDriver/Commands/CoverageReportCommand.cs](Source/DafnyDriver/Commands/CoverageReportCommand.cs)
- [Source/DafnyDriver/CoverageReporter.cs](Source/DafnyDriver/CoverageReporter.cs)
- [Source/DafnyDriver/assets/.resources/coverage.css](Source/DafnyDriver/assets/.resources/coverage.css)
- [Source/DafnyLanguageServer.Test/Various/CounterExampleTest.cs](Source/DafnyLanguageServer.Test/Various/CounterExampleTest.cs)
- [Source/DafnyLanguageServer/Handlers/Custom/DafnyCounterExampleHandler.cs](Source/DafnyLanguageServer/Handlers/Custom/DafnyCounterExampleHandler.cs)
- [Source/DafnyServer/CounterExampleProvider.cs](Source/DafnyServer/CounterExampleProvider.cs)
- [Source/DafnyStandardLibraries/examples/Base64Examples.dfy](Source/DafnyStandardLibraries/examples/Base64Examples.dfy)
- [Source/DafnyTestGeneration.Test/BasicTypes.cs](Source/DafnyTestGeneration.Test/BasicTypes.cs)
- [Source/DafnyTestGeneration.Test/Collections.cs](Source/DafnyTestGeneration.Test/Collections.cs)
- [Source/DafnyTestGeneration.Test/Setup.cs](Source/DafnyTestGeneration.Test/Setup.cs)
- [Source/DafnyTestGeneration.Test/ShortCircuitRemoval.cs](Source/DafnyTestGeneration.Test/ShortCircuitRemoval.cs)
- [Source/DafnyTestGeneration.Test/Various.cs](Source/DafnyTestGeneration.Test/Various.cs)
- [Source/DafnyTestGeneration/BlockBasedModifier.cs](Source/DafnyTestGeneration/BlockBasedModifier.cs)
- [Source/DafnyTestGeneration/DafnyInfo.cs](Source/DafnyTestGeneration/DafnyInfo.cs)
- [Source/DafnyTestGeneration/PathBasedModifier.cs](Source/DafnyTestGeneration/PathBasedModifier.cs)
- [Source/DafnyTestGeneration/ProgramModification.cs](Source/DafnyTestGeneration/ProgramModification.cs)
- [Source/DafnyTestGeneration/ProgramModifier.cs](Source/DafnyTestGeneration/ProgramModifier.cs)
- [Source/DafnyTestGeneration/TestGenerator.cs](Source/DafnyTestGeneration/TestGenerator.cs)
- [Source/DafnyTestGeneration/TestMethod.cs](Source/DafnyTestGeneration/TestMethod.cs)
- [Source/DafnyTestGeneration/Utils.cs](Source/DafnyTestGeneration/Utils.cs)

</details>



The counterexample and test generation subsystems bridge formal verification outputs (from Boogie and Z3) and developer-facing features. They serve two primary roles:
1. **Counterexample Extraction**: Translating low-level SMT/Boogie model outputs into high-level, human-readable counterexamples displayed in IDEs via the Dafny Language Server [Source/DafnyLanguageServer/Handlers/Custom/DafnyCounterExampleHandler.cs:14-116]().
2. **Automated Test Synthesis (`DafnyTestGeneration`)**: Automatically generating executable test suites and calculating code coverage by mutating Boogie programs and querying counterexamples for feasible execution paths [Source/DafnyTestGeneration/ProgramModifier.cs:21-77]().

---

## 1. Counterexample Extraction and Interpretation

When a Dafny method fails verification, the SMT solver (Z3) produces a model representing an execution trace that violates a postcondition or assertion. Dafny maps these models back to source-level source spans and variable assignments.

### LSP Integration and Model Loading
The Language Server handles counterexample requests through `DafnyCounterExampleHandler`. Upon receiving a request, it triggers verification via the project manager, retrieves the latest `IdeState`, and invokes `CounterExampleLoader` to convert raw Boogie models into `CounterExampleItem` structures [Source/DafnyLanguageServer/Handlers/Custom/DafnyCounterExampleHandler.cs:30-115]().

```mermaid
graph TD
    A["DafnyCounterExampleHandler"] -->|"GetProjectManager"| B["ProjectManager"]
    B -->|"VerifyEverythingAsync"| C["IdeState"]
    C -->|"GetCounterExamples"| D["CounterExampleLoader"]
    D -->|"GetLanguageSpecificModel"| E["DafnyModel"]
    E -->|"AssignConcretePrimitiveValues"| F["CounterExampleItemCollection"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [Source/DafnyLanguageServer/Handlers/Custom/DafnyCounterExampleHandler.cs:30-115]()*

The legacy/server component `CounterExampleProvider` parses `.bvd` model files written during Boogie verification, extracting model scopes, states, and variable bindings into structured `CounterExample` objects [Source/DafnyServer/CounterExampleProvider.cs:14-150]().

Sources: [Source/DafnyLanguageServer/Handlers/Custom/DafnyCounterExampleHandler.cs:14-116](), [Source/DafnyServer/CounterExampleProvider.cs:14-150]()

---

## 2. The DafnyTestGeneration Subsystem

The `DafnyTestGeneration` namespace provides automated test case generation. By framing test generation as a sequence of reachability queries solved by the verifier, Dafny can synthesize inputs that cover basic blocks or execution paths.

### Program Modification and Exploration
The process begins in `ProgramModifier`, which transforms a Boogie program by injecting assertions or capture-state assumptions [Source/DafnyTestGeneration/ProgramModifier.cs:26-77](). 

- **Block Mode**: Injects assertions to force visits to specific basic blocks.
- **Path Mode**: Explores program paths using annotation visitors [Source/DafnyTestGeneration/ProgramModifier.cs:144-158]().
- **Inlining Control**: Handled via attributes such as `{:testInline}` and `{:testEntry}` [Source/DafnyTestGeneration/ProgramModifier.cs:41-48](), [Source/DafnyCore/TestGenerationOptions.cs:7-20]().

```mermaid
graph TD
    subgraph "DafnyTestGeneration Namespace"
        PM["ProgramModifier"] -->|"GetModifications"| PMod["ProgramModification"]
        PMod -->|"GetCounterExampleLog"| ENG["ExecutionEngine.InferAndVerify"]
        ENG -->|"Returns Log"| TM["TestMethod"]
        TM -->|"ExtractInputs"| DMod["DafnyModel"]
    end

    style PM fill:#fff,stroke:#000,stroke-width:1px
    style PMod fill:#fff,stroke:#000,stroke-width:1px
    style ENG fill:#fff,stroke:#000,stroke-width:1px
    style TM fill:#fff,stroke:#000,stroke-width:1px
    style DMod fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [Source/DafnyTestGeneration/ProgramModifier.cs:26-77](), [Source/DafnyTestGeneration/ProgramModification.cs:52-160](), [Source/DafnyTestGeneration/TestMethod.cs:18-68]()*

### Test Method Synthesis
`ProgramModification` tracks whether a particular target (such as a basic block) has been covered [Source/DafnyTestGeneration/ProgramModification.cs:52-80](). When verification fails with a counterexample, `ProgramModification.GetCounterExampleLog` runs the Boogie inference engine to capture the execution trace [Source/DafnyTestGeneration/ProgramModification.cs:100-132]().

`TestMethod` parses this log alongside `DafnyInfo` metadata to reconstruct concrete argument values, type instantiations, and value creation statements for the test method [Source/DafnyTestGeneration/TestMethod.cs:18-68](). It also emits helper methods annotated with `{:synthesize}` to instantiate fresh objects or complex datatypes during test execution [Source/DafnyTestGeneration/TestMethod.cs:100-133]().

Sources: [Source/DafnyTestGeneration/ProgramModifier.cs:21-77](), [Source/DafnyTestGeneration/ProgramModification.cs:52-160](), [Source/DafnyTestGeneration/TestMethod.cs:18-68](), [Source/DafnyInfo.cs:20-59]()

---

## 3. Coverage Reporting

Dafny tracks and reports both verification coverage (which proof dependencies were required to prove a theorem) and test coverage. 

`CoverageReporter` manages HTML-based coverage serialization and merging [Source/DafnyDriver/CoverageReporter.cs:13-119](). It works with `ProofDependencyManager` to label proof components as either fully covered or uncovered, generating visual reports that map directly back to the original source text [Source/DafnyDriver/CoverageReporter.cs:62-81]().

Sources: [Source/DafnyDriver/CoverageReporter.cs:13-119]()

---

# Page: Compilation System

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

# Page: Code Generation Architecture

# Code Generation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/Backends/CSharp/CsharpBackend.cs](Source/DafnyCore/Backends/CSharp/CsharpBackend.cs)
- [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs](Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs)
- [Source/DafnyCore/Backends/Cplusplus/CppBackend.cs](Source/DafnyCore/Backends/Cplusplus/CppBackend.cs)
- [Source/DafnyCore/Backends/Cplusplus/CppCodeGenerator.cs](Source/DafnyCore/Backends/Cplusplus/CppCodeGenerator.cs)
- [Source/DafnyCore/Backends/DafnyExecutableBackend.cs](Source/DafnyCore/Backends/DafnyExecutableBackend.cs)
- [Source/DafnyCore/Backends/DafnyWrittenCodeGenerator.cs](Source/DafnyCore/Backends/DafnyWrittenCodeGenerator.cs)
- [Source/DafnyCore/Backends/ExecutableBackend.cs](Source/DafnyCore/Backends/ExecutableBackend.cs)
- [Source/DafnyCore/Backends/GoLang/GoBackend.cs](Source/DafnyCore/Backends/GoLang/GoBackend.cs)
- [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs](Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs)
- [Source/DafnyCore/Backends/Java/JavaBackend.cs](Source/DafnyCore/Backends/Java/JavaBackend.cs)
- [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs](Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs)
- [Source/DafnyCore/Backends/JavaScript/JavaScriptBackend.cs](Source/DafnyCore/Backends/JavaScript/JavaScriptBackend.cs)
- [Source/DafnyCore/Backends/JavaScript/JavaScriptCodeGenerator.cs](Source/DafnyCore/Backends/JavaScript/JavaScriptCodeGenerator.cs)
- [Source/DafnyCore/Backends/Python/PythonBackend.cs](Source/DafnyCore/Backends/Python/PythonBackend.cs)
- [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs](Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs)
- [Source/DafnyCore/Backends/ResolvedDesugaredExecutableDafny/ResolvedDesugaredExecutableDafnyCodeGenerator.cs](Source/DafnyCore/Backends/ResolvedDesugaredExecutableDafny/ResolvedDesugaredExecutableDafnyCodeGenerator.cs)
- [Source/DafnyCore/Backends/Rust/RustBackend.cs](Source/DafnyCore/Backends/Rust/RustBackend.cs)
- [Source/DafnyCore/Backends/Rust/RustCodeGenerator.cs](Source/DafnyCore/Backends/Rust/RustCodeGenerator.cs)
- [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Expression.cs](Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Expression.cs)
- [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Statement.cs](Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Statement.cs)
- [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs](Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs)
- [Source/DafnyCore/Feature.cs](Source/DafnyCore/Feature.cs)
- [Source/DafnyCore/Pipeline/NoExecutableBackend.cs](Source/DafnyCore/Pipeline/NoExecutableBackend.cs)
- [Source/DafnyCore/Plugins/IExecutableBackend.cs](Source/DafnyCore/Plugins/IExecutableBackend.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/c++/bv-truncation.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/c++/bv-truncation.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/c++/bv-truncation.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/c++/bv-truncation.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/array2d.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/array2d.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/array2d.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/array2d.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/classes-relax.dfy.wrong.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/classes-relax.dfy.wrong.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/externalclasses-errors.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/externalclasses-errors.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6014.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6014.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6014.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6014.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/github-issue-5814.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/github-issue-5814.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/github-issue-5814.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/github-issue-5814.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/metatests/InconsistentCompilerBehavior.dfy.rs.check](Source/IntegrationTests/TestFiles/LitTests/LitTest/metatests/InconsistentCompilerBehavior.dfy.rs.check)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/metatests/TestBeyondVerifierExpect.dfy.rs.check](Source/IntegrationTests/TestFiles/LitTests/LitTest/metatests/TestBeyondVerifierExpect.dfy.rs.check)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/python/ReservedNames.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/python/ReservedNames.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/python/ReservedNames.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/python/ReservedNames.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/unicodecharsFalse/comp/Arrays.dfy.rs.check](Source/IntegrationTests/TestFiles/LitTests/LitTest/unicodecharsFalse/comp/Arrays.dfy.rs.check)
- [docs/DafnyRef/Features.md](docs/DafnyRef/Features.md)
- [docs/dev/news/bitvector-truncation-cpp.fix](docs/dev/news/bitvector-truncation-cpp.fix)

</details>



## Purpose and Scope

This page details the architecture of Dafny's compilation system (Section 3.1), focusing on how verified Dafny programs are transformed into executable code across multiple target languages. It covers the `SinglePassCodeGenerator` base class framework, the DAST intermediate representation, the `IExecutableBackend` plugin surface, and the comprehensive feature support matrix governing backend capabilities.

---

## 1. The `SinglePassCodeGenerator` Base Class

The foundation of Dafny's code generation pipeline is the `SinglePassCodeGenerator` abstract class [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:28](). It provides a unified traversal mechanism that processes the resolved and verified Abstract Syntax Tree (AST) in a single pass, emitting target language constructs via a `ConcreteSyntaxTree` abstraction.

### Key Responsibilities and Methods

- **Identifier Protection and Naming**: Manages identifier collision avoidance through `PublicIdProtect(string name)` [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:44]() and internal name prefixing (`InternalFieldPrefix`) [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:32]().
- **Entry Point Generation**: Emits runtime entry points via `EmitCallToMain(Method mainMethod, string baseName, ConcreteSyntaxTree callToMainTree)` [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:39]().
- **Feature Restriction Checking**: Enforces backend-specific limitations by verifying that emitted constructs do not intersect with the backend's `UnsupportedFeatures` set [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:49](), throwing `UnsupportedFeatureError` when violations occur [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:121-131]().
- **Statement and Expression Translation**: Dispatches AST nodes via visitor-like patterns in `TrStmt` [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Statement.cs:37]() and `EmitExpr` [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Expression.cs:26]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        SPCG["SinglePassCodeGenerator"] --> CSGen["CsharpCodeGenerator"]
        SPCG --> JavaGen["JavaCodeGenerator"]
        SPCG --> GoGen["GoCodeGenerator"]
        SPCG --> PyGen["PythonCodeGenerator"]
        SPCG --> JSGen["JavaScriptCodeGenerator"]
        SPCG --> CppGen["CppCodeGenerator"]
        SPCG --> RustGen["RustCodeGenerator"]
        
        CSGen --> CSFile["C# Output"]
        JavaGen --> JavaFile["Java Output"]
        GoGen --> GoFile["Go Output"]
        PyGen --> PyFile["Python Output"]
        JSGen --> JSFile["JavaScript Output"]
        CppGen --> CppFile["C++ Output"]
        RustGen --> RustFile["Rust Output"]
    end
```
Sources: [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:28-50](), [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:20-30](), [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:21-35](), [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:21-53](), [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:13-41](), [Source/DafnyCore/Backends/JavaScript/JavaScriptCodeGenerator.cs:21-32](), [Source/DafnyCore/Backends/Cplusplus/CppCodeGenerator.cs:18-63](), [Source/DafnyCore/Backends/Rust/RustCodeGenerator.cs:11-16]()

---

## 2. DAST Intermediate Representation

The Dafny Abstract Syntax Tree (`DAST`) serves as an intermediate representation used particularly by advanced backends like the Dafny-written Rust compiler (`COMP` class) [Source/DafnyCore/Backends/Rust/RustCodeGenerator.cs:11-38](). 

### Data Flow and Usage
1. The compiler pipeline lowers parts of or the entire program into `DAST.Module` collections [Source/DafnyCore/Backends/Rust/RustCodeGenerator.cs:36]().
2. The Rust code generator (`RustCodeGenerator`) instantiates the Dafny-compiled compiler component `DCOMP.COMP` [Source/DafnyCore/Backends/Rust/RustCodeGenerator.cs:18-34]().
3. `COMP.Compile` takes `Sequence<DAST.Module>` and additional files to produce target Rust code strings [Source/DafnyCore/Backends/Rust/RustCodeGenerator.cs:36-38]().

```mermaid
sequenceDiagram
    participant Pipeline as "Compilation Pipeline"
    participant RustGen as "RustCodeGenerator"
    participant DAST as "DAST (Intermediate Representation)"
    participant COMP as "DCOMP.COMP (Rust Compiler in Dafny)"
    
    Pipeline->>RustGen: Compile(Program)
    RustGen->>DAST: Lower AST to DAST.Module sequences
    DAST->>COMP: Pass Sequence<DAST.Module>
    COMP->>RustGen: Return compiled RAST/Rust text
    RustGen->>Pipeline: Write output file
```
Sources: [Source/DafnyCore/Backends/Rust/RustCodeGenerator.cs:11-57]()

---

## 3. `IExecutableBackend` Plugin Surface

Backends integrate into Dafny via the `IExecutableBackend` plugin surface. Each backend registers itself through configuration plugins [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:46-47]().

### Plugin Architecture Classes
- `SinglePassCodeGenerator.Plugin`: Configures internal backends using `InternalBackendsPluginConfiguration.Singleton` [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:46-47]().
- Backend wrappers such as `CsharpBackend`, `JavaBackend`, `GoBackend`, `PythonBackend`, `CppBackend`, `JavaScriptBackend`, and `RustBackend` implement backend-specific compilation flows and CLI option bindings.

```mermaid
classDiagram
    class IExecutableBackend {
        <<interface>>
    }
    class SinglePassCodeGenerator {
        +DafnyOptions Options
        +IReadOnlySet~Feature~ UnsupportedFeatures
        +EmitCallToMain()
        +PublicIdProtect()
    }
    class CsharpCodeGenerator {
        +IReadOnlySet~Feature~ UnsupportedFeatures
    }
    class GoCodeGenerator {
        +IReadOnlySet~Feature~ UnsupportedFeatures
    }
    
    SinglePassCodeGenerator <|-- CsharpCodeGenerator
    SinglePassCodeGenerator <|-- GoCodeGenerator
    IExecutableBackend ..> SinglePassCodeGenerator : produces
```
Sources: [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:28-50](), [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:20-28](), [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:21-53]()

---

## 4. Feature Support Matrix

Because target languages possess varying type systems, runtime capabilities, and feature sets, backends define explicit unsupported feature subsets. The `Feature` enum categorizes these capabilities [Source/DafnyCore/Feature.cs:40-236]().

| Feature | C# | JavaScript | Go | Java | Python | C++ | Dafny Library (.doo) |
|---|---|---|---|---|---|---|---|
| Unbounded integers | X | X | X | X | X | | X |
| Real numbers | X | X | X | X | X | | X |
| Function values | X | X | X | X | X | | X |
| Iterators | X | X | X | | X | | X |
| Co-inductive datatypes | X | X | X | X | X | | X |
| Multisets | X | X | X | X | X | | X |
| Traits | X | X | X | X | X | | X |
| Method synthesis | X | | | | | | X |
| Tuples wider than 20 | | X | X | | X | X | X |
| Arrays > 16 dimensions | | X | X | | X | X | X |

Sources: [docs/DafnyRef/Features.md:1-51](), [Source/DafnyCore/Feature.cs:40-236]()

---

# Page: Backend Implementations

# Backend Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Source/DafnyCore.Test/GeneratedFromDafny/DafnyToRustCompilerCoverage.cs](Source/DafnyCore.Test/GeneratedFromDafny/DafnyToRustCompilerCoverage.cs)
- [Source/DafnyCore.Test/GeneratedFromDafny/RASTCoverage.cs](Source/DafnyCore.Test/GeneratedFromDafny/RASTCoverage.cs)
- [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs](Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs)
- [Source/DafnyCore/Backends/Cplusplus/CppCodeGenerator.cs](Source/DafnyCore/Backends/Cplusplus/CppCodeGenerator.cs)
- [Source/DafnyCore/Backends/Dafny/AST.dfy](Source/DafnyCore/Backends/Dafny/AST.dfy)
- [Source/DafnyCore/Backends/Dafny/ASTBuilder.cs](Source/DafnyCore/Backends/Dafny/ASTBuilder.cs)
- [Source/DafnyCore/Backends/Dafny/DafnyCodeGenerator.cs](Source/DafnyCore/Backends/Dafny/DafnyCodeGenerator.cs)
- [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs](Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs)
- [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs](Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs)
- [Source/DafnyCore/Backends/JavaScript/JavaScriptCodeGenerator.cs](Source/DafnyCore/Backends/JavaScript/JavaScriptCodeGenerator.cs)
- [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs](Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs)
- [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-coverage.dfy](Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-coverage.dfy)
- [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-definitions.dfy](Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-definitions.dfy)
- [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-proofs.dfy](Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-proofs.dfy)
- [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-rast.dfy](Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-rast.dfy)
- [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy](Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy)
- [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Expression.cs](Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Expression.cs)
- [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Statement.cs](Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Statement.cs)
- [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs](Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs)
- [Source/DafnyCore/GeneratedFromDafny/DAST.cs](Source/DafnyCore/GeneratedFromDafny/DAST.cs)
- [Source/DafnyCore/GeneratedFromDafny/DCOMP.cs](Source/DafnyCore/GeneratedFromDafny/DCOMP.cs)
- [Source/DafnyCore/GeneratedFromDafny/DafnyCompilerRustUtils.cs](Source/DafnyCore/GeneratedFromDafny/DafnyCompilerRustUtils.cs)
- [Source/DafnyCore/GeneratedFromDafny/Defs.cs](Source/DafnyCore/GeneratedFromDafny/Defs.cs)
- [Source/DafnyCore/GeneratedFromDafny/FactorPathsOptimization.cs](Source/DafnyCore/GeneratedFromDafny/FactorPathsOptimization.cs)
- [Source/DafnyCore/GeneratedFromDafny/RAST.cs](Source/DafnyCore/GeneratedFromDafny/RAST.cs)
- [Source/DafnyRuntime/DafnyRuntimeRust/src/system/mod.rs](Source/DafnyRuntime/DafnyRuntimeRust/src/system/mod.rs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/c++/bv-truncation.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/c++/bv-truncation.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/c++/bv-truncation.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/c++/bv-truncation.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/docstring.check](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/docstring.check)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/docstring.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/docstring.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6014.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6014.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6014.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6014.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/github-issue-5814.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/github-issue-5814.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/github-issue-5814.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/github-issue-5814.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/python/ReservedNames.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/python/ReservedNames.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/python/ReservedNames.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/python/ReservedNames.dfy.expect)
- [docs/dev/news/bitvector-truncation-cpp.fix](docs/dev/news/bitvector-truncation-cpp.fix)

</details>



This page documents the implementation details of each code generation backend in Dafny. Each backend translates verified Dafny code into a specific target programming language, with unique characteristics, optimizations, and constraints.

## Backend Architecture Overview

The backend architecture uses a common base class `SinglePassCodeGenerator` for most backends (C#, Java, Go, Python, JavaScript, C++), while the Rust backend uses a unique two-stage pipeline with an intermediate RAST (Rust AST) representation.

**Backend Architecture Diagram**

```mermaid
graph TB
    DAST["DAST<br/>(Dafny AST)"]
    
    subgraph "SinglePass Backends"
        SPBase["SinglePassCodeGenerator<br/>(abstract base)"]
        CSharpGen["CsharpCodeGenerator"]
        JavaGen["JavaCodeGenerator"]
        GoGen["GoCodeGenerator"]
        PythonGen["PythonCodeGenerator"]
        JSGen["JavaScriptCodeGenerator"]
        CppGen["CppCodeGenerator"]
    end
    
    subgraph "Rust Two-Stage Pipeline"
        DafnyGen["DafnyCodeGenerator<br/>(DAST generator)"]
        DCOMP["DCOMP.COMP<br/>(Dafny→Rust translator)"]
        RAST["RAST<br/>(Rust AST)"]
        ExprOpt["ExpressionOptimization"]
        FactorOpt["FactorPathsOptimization"]
        RustCode["Rust Source"]
    end
    
    DAST --> SPBase
    SPBase --> CSharpGen
    SPBase --> JavaGen
    SPBase --> GoGen
    SPBase --> PythonGen
    SPBase --> JSGen
    SPBase --> CppGen
    
    DAST --> DafnyGen
    DafnyGen --> DCOMP
    DCOMP --> RAST
    RAST --> ExprOpt
    RAST --> FactorOpt
    ExprOpt --> RustCode
    FactorOpt --> RustCode
    
    CSharpGen --> CSharpOut["C# code"]
    JavaGen --> JavaOut["Java code"]
    GoGen --> GoOut["Go code"]
    PythonGen --> PyOut["Python code"]
    JSGen --> JSOut["JavaScript code"]
    CppGen --> CppOut["C++ code"]
```

Sources: [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:28](), [Source/DafnyCore/Backends/Dafny/DafnyCodeGenerator.cs:16](), [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy:18-89](), [Source/DafnyCore/GeneratedFromDafny/DCOMP.cs:18-50]()

## SinglePassCodeGenerator Base Class

The `SinglePassCodeGenerator` class at [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:28]() provides the foundation for most backends. It implements a single-pass compilation strategy that traverses the Dafny AST once and emits target code.

**Key Responsibilities**

| Method/Property | Purpose |
|----------------|---------|
| `UnsupportedFeatures` | Declares which Dafny features the backend cannot handle [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:49]() |
| `EmitHeader()` | Emits language-specific header/imports [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:140]() |
| `CreateModule()` | Creates a module/namespace in the target language [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:141]() |
| `TrStmt()` | Translates Dafny statements [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Statement.cs:37]() |
| `TrExpr()` | Translates Dafny expressions [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.Expression.cs]() |

**SinglePassCodeGenerator Compilation Flow**

```mermaid
sequenceDiagram
    participant Compiler
    participant SPCodeGen as "SinglePassCodeGenerator"
    participant Backend as "Concrete Backend"
    participant Output as "ConcreteSyntaxTree"
    
    Compiler->>SPCodeGen: Compile(Program)
    SPCodeGen->>Backend: EmitHeader(program, wr)
    SPCodeGen->>Backend: EmitBuiltInDecls(systemModule, wr)
    
    loop For each module
        SPCodeGen->>Backend: CreateModule(module, ...)
        loop For each declaration
            alt Class/Trait
                SPCodeGen->>Backend: CreateClass/CreateTrait(...)
            else Datatype
                SPCodeGen->>Backend: DeclareDatatype(dt, wr)
            else Newtype
                SPCodeGen->>Backend: DeclareNewtype(nt, wr)
            end
        end
    end
    
    SPCodeGen->>Backend: EmitFooter(program, wr)
    Backend->>Output: Generated Code
```

Sources: [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:28-109](), [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs:140-156]()

## C# Backend (CsharpCodeGenerator)

The C# backend at [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:20]() is the most mature backend, as Dafny itself is written in C#.

**Implementation Class**: `CsharpCodeGenerator` [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:20]()

**Key Characteristics**:
- Uses .NET's `System.Numerics.BigInteger` for unbounded integers
- Relies on `System.Collections.Immutable` for collection types
- Supports method synthesis for external implementations
- Full support for coverage reporting
- Emits C# 7.0+ compatible code

**Type Mappings**:
- `int` → `BigInteger`
- `seq<T>` → `Dafny.ISequence<T>` (implemented by `Dafny.Sequence<T>` [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:35-40]())
- `set<T>` → `Dafny.ISet<T>` (implemented by `Dafny.Set<T>` [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:33-38]())
- `map<K,V>` → `Dafny.IMap<K,V>` (implemented by `Dafny.Map<K,V>` [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:36-41]())
- `multiset<T>` → `Dafny.IMultiSet<T>` (implemented by `Dafny.MultiSet<T>` [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:34-39]())

**Unsupported Features**: Subset type tests, tuples wider than 20 elements, arrays with more than 16 dimensions [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:23-28]().

Sources: [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:20-31](), [Source/DafnyCore/Backends/CSharp/CsharpCodeGenerator.cs:33-44]()

## Java Backend (JavaCodeGenerator)

The Java backend at [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:21]() generates Java 8+ compatible code.

**Implementation Class**: `JavaCodeGenerator` [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:21]()

**Key Characteristics**:
- Uses `java.math.BigInteger` for unbounded integers [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:23]()
- Handles Java's generic type erasure through type descriptors
- Generates `@FunctionalInterface` annotations for arrow types
- Uses `dafny.TypeDescriptor` for runtime type information [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:45]()
- Requires explicit casting when dealing with arrays of generic types

**Type Mappings**:
- `int` → `java.math.BigInteger`
- `seq<T>` → `dafny.DafnySequence<T>` [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:39]()
- `set<T>` → `dafny.DafnySet<T>` [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:37]()
- `map<K,V>` → `dafny.DafnyMap<K,V>` [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:40]()
- `multiset<T>` → `dafny.DafnyMultiset<T>` [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:38]()
- Functions → `dafny.Function{N}<...>` or `java.util.function.Function` for arity 1 [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:56-57]()

**Unsupported Features**: Iterators, subset type tests, method synthesis, tuples wider than 20, arrays with more than 16 dimensions, runtime coverage reports [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:27-35]().

Sources: [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:21-35](), [Source/DafnyCore/Backends/Java/JavaCodeGenerator.cs:37-54]()

## Go Backend (GoCodeGenerator)

The Go backend at [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:21]() generates Go modules with support for Go's package system.

**Implementation Class**: `GoCodeGenerator` [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:21]()

**Key Characteristics**:
- Supports Go modules via `--go-module-name` option [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:35-38]()
- Uses `_dafny` package for runtime support [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:98]()
- Strict: requires all variables to be used (`RequiresAllVariablesToBeUsed = true`) [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:29]()
- Module names starting with underscore are rewritten

**Type Mappings**:
- `int` → `_dafny.Int` (arbitrary precision)
- `seq<T>` → `_dafny.Seq`
- `set<T>` → `_dafny.Set`
- `map<K,V>` → `_dafny.Map`
- `multiset<T>` → `_dafny.MultiSet`

**Unsupported Features**: Method synthesis, external constructors, subset type tests, all-underscore external module names, runtime coverage reports, standard libraries actions externs [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:46-53]().

Sources: [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:21-44](), [Source/DafnyCore/Backends/GoLang/GoCodeGenerator.cs:46-53]()

## Python Backend (PythonCodeGenerator)

The Python backend at [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:13]() generates Python 3 code.

**Implementation Class**: `PythonCodeGenerator` [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:13]()

**Key Characteristics**:
- Supports Python modules via `--python-module-name` option [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:18-23]()
- Uses `_dafny` module for runtime support [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:45]()
- Implements dynamic typing while preserving Dafny semantics
- No statement terminators (`StmtTerminator = ""`) [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:60]()
- Boolean literals: `True`, `False` [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:61-62]()

**Type Mappings**:
- `int` → Python's arbitrary-precision `int`
- `seq<T>` → `_dafny.Seq` or `_dafny.SeqWithoutIsStrInference` (depending on `--unicode-char`) [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:51-52]()
- `set<T>` → `_dafny.Set` [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:49]()
- `map<K,V>` → `_dafny.Map` [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:54]()

**Unsupported Features**: Subset type tests, method synthesis, runtime coverage reports, standard libraries actions externs [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:36-41]().

Sources: [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:13-28](), [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:36-41](), [Source/DafnyCore/Backends/Python/PythonCodeGenerator.cs:64-91]()

## JavaScript Backend (JavaScriptCodeGenerator)

The JavaScript backend generates modern JavaScript (ES6+).

**Key Characteristics**:
- Uses BigInt for unbounded integers
- Leverages JavaScript's prototype-based inheritance
- Supports wider tuples and arrays without strict limits
- Emits ES6 classes and arrow functions

Sources: [Source/DafnyCore/Backends/JavaScript/JavaScriptCodeGenerator.cs]()

## C++ Backend (CppCodeGenerator)

The C++ backend generates C++17 code.

**Status**: Experimental

**Key Characteristics**:
- Uses C++ templates for generics
- Requires manual memory management considerations
- Header and implementation file separation

Sources: [Source/DafnyCore/Backends/Cplusplus/CppCodeGenerator.cs]()

## Rust Backend: Unique Two-Stage Pipeline

The Rust backend is fundamentally different from other backends. Instead of directly emitting Rust code from DAST, it uses a two-stage compilation pipeline with an intermediate representation called RAST (Rust AST).

**Rust Backend Architecture**

```mermaid
graph LR
    subgraph "Stage 1: DAST Generation"
        Dafny["Dafny Source"]
        DafnyGen["DafnyCodeGenerator"]
        DAST["DAST<br/>(Dafny AST)"]
        
        Dafny --> DafnyGen
        DafnyGen --> DAST
    end
    
    subgraph "Stage 2: DAST to RAST"
        DCOMP["DCOMP.COMP class"]
        GenModule["GenModule()"]
        GenClass["GenClass()"]
        GenDatatype["GenDatatype()"]
        GenExpr["GenExpr()"]
        RAST["RAST<br/>(Rust AST)"]
        
        DAST --> DCOMP
        DCOMP --> GenModule
        DCOMP --> GenClass
        DCOMP --> GenDatatype
        DCOMP --> GenExpr
        GenModule --> RAST
        GenClass --> RAST
        GenDatatype --> RAST
        GenExpr --> RAST
    end
    
    subgraph "Stage 3: Optimizations"
        ExprOpt["ExpressionOptimization"]
        FactorOpt["FactorPathsOptimization"]
        OptRAST["Optimized RAST"]
        
        RAST --> ExprOpt
        RAST --> FactorOpt
        ExprOpt --> OptRAST
        FactorOpt --> OptRAST
    end
    
    subgraph "Stage 4: Code Emission"
        ToString["RAST.ToString()"]
        RustCode["Rust Source"]
        
        OptRAST --> ToString
        ToString --> RustCode
    end
```

Sources: [Source/DafnyCore/Backends/Dafny/DafnyCodeGenerator.cs:16](), [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy:18-93](), [Source/DafnyCore/GeneratedFromDafny/DCOMP.cs:18-50]()

### Stage 1: DafnyCodeGenerator

The `DafnyCodeGenerator` at [Source/DafnyCore/Backends/Dafny/DafnyCodeGenerator.cs:16]() generates DAST, which serves as an intermediate representation.

**Unsupported Features**: The DafnyCodeGenerator has an extensive list of unsupported features including: Ordinals, Iterators, Multisets, Map comprehensions, Method synthesis, External classes, Type tests, Subset type tests, Non-native newtypes, Standard libraries, and more [Source/DafnyCore/Backends/Dafny/DafnyCodeGenerator.cs:87-115]().

Sources: [Source/DafnyCore/Backends/Dafny/DafnyCodeGenerator.cs:16-56](), [Source/DafnyCore/Backends/Dafny/DafnyCodeGenerator.cs:87-115]()

### Stage 2: DCOMP - DAST to RAST Translation

The `DCOMP.COMP` class at [Source/DafnyCore/GeneratedFromDafny/DCOMP.cs:18]() (generated from [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy:18]()) translates DAST to RAST.

**Key Translation Methods**:

| Method | Purpose |
|--------|---------|
| `GenModule()` | Translates DAST modules to RAST `Mod` structures [Source/DafnyCore/GeneratedFromDafny/DCOMP.cs:58]() |
| `GenModuleBody()` | Translates module body declarations [Source/DafnyCore/GeneratedFromDafny/DCOMP.cs:98]() |
| `HasAttribute()` | Checks for attributes like `rust_cfg_test` [Source/DafnyCore/GeneratedFromDafny/DCOMP.cs:51]() |

Sources: [Source/DafnyCore/GeneratedFromDafny/DCOMP.cs:18-97](), [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy:18-93]()

### RAST: Rust Abstract Syntax Tree

RAST is a well-typed AST representing Rust code, defined at [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-rast.dfy]() and implemented in C# at [Source/DafnyCore/GeneratedFromDafny/RAST.cs:15]().

**RAST Node Types**

```mermaid
classDiagram
    class Mod {
        +string docString
        +seq~Attribute~ attributes  
        +string name
        +seq~ModDecl~ body
        +ToString() string
    }
    
    class ModDecl {
        <<union>>
        +ModDecl
        +StructDecl
        +ImplDecl
        +TraitDecl
        +TopFnDecl
        +UseDecl
    }
    
    class Expr {
        <<union>>
        +Identifier
        +Match
        +Call
        +Lambda
        +Block
        +StructBuild
        +BinaryOp
        +UnaryOp
    }
    
    class Type {
        <<union>>
        +TIdentifier
        +TypeApp
        +Borrowed
        +BorrowedMut
        +ImplType
        +DynType
    }
    
    Mod --> ModDecl
    ModDecl --> Expr
    ModDecl --> Type
    Expr --> Type
```

Sources: [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-rast.dfy:1-100](), [Source/DafnyCore/GeneratedFromDafny/RAST.cs:15-100]()

### Stage 3: RAST Optimizations

Two main optimizations are applied to RAST before code emission, registered in the `COMP` constructor:
- `ExpressionOptimization.apply` [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy:87]()
- `FactorPathsOptimization.apply(thisFile)` [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy:88]()

Sources: [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy:80-88]()

## Runtime Libraries

Each backend requires a corresponding runtime library providing implementations for built-in types and operations (Sequences, Sets, Maps, Multisets, and BigIntegers).

Sources: [Source/DafnyRuntime/DafnyRuntime.csproj](), [Source/DafnyRuntime/DafnyRuntimeJava/build.gradle](), [Source/DafnyRuntime/DafnyRuntimeRust/Cargo.toml]()

Sources: [Source/DafnyCore/Backends/SinglePassCodeGenerator/SinglePassCodeGenerator.cs]()

---

# Page: Runtime Libraries

# Runtime Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE_NOTES.md](RELEASE_NOTES.md)
- [Source/DafnyDriver/DafnyDriver.csproj](Source/DafnyDriver/DafnyDriver.csproj)
- [Source/DafnyLanguageServer/DafnyLanguageServer.csproj](Source/DafnyLanguageServer/DafnyLanguageServer.csproj)
- [Source/DafnyRuntime.Tests/DafnyRuntimeRustTest/Cargo.lock](Source/DafnyRuntime.Tests/DafnyRuntimeRustTest/Cargo.lock)
- [Source/DafnyRuntime.Tests/DafnyRuntimeRustTest/Cargo.toml](Source/DafnyRuntime.Tests/DafnyRuntimeRustTest/Cargo.toml)
- [Source/DafnyRuntime.Tests/DafnyRuntimeRustTest/src/main.rs](Source/DafnyRuntime.Tests/DafnyRuntimeRustTest/src/main.rs)
- [Source/DafnyRuntime/DafnyRuntime.cs](Source/DafnyRuntime/DafnyRuntime.cs)
- [Source/DafnyRuntime/DafnyRuntime.csproj](Source/DafnyRuntime/DafnyRuntime.csproj)
- [Source/DafnyRuntime/DafnyRuntimeDafny/Makefile](Source/DafnyRuntime/DafnyRuntimeDafny/Makefile)
- [Source/DafnyRuntime/DafnyRuntimeDafny/src/dafnyRuntime.dfy](Source/DafnyRuntime/DafnyRuntimeDafny/src/dafnyRuntime.dfy)
- [Source/DafnyRuntime/DafnyRuntimeGo-gomod/Makefile](Source/DafnyRuntime/DafnyRuntimeGo-gomod/Makefile)
- [Source/DafnyRuntime/DafnyRuntimeGo-gomod/dafny/dafny.go](Source/DafnyRuntime/DafnyRuntimeGo-gomod/dafny/dafny.go)
- [Source/DafnyRuntime/DafnyRuntimeGo-gomod/dafny/dafnyFromDafny.go](Source/DafnyRuntime/DafnyRuntimeGo-gomod/dafny/dafnyFromDafny.go)
- [Source/DafnyRuntime/DafnyRuntimeGo-gomod/dafny/dafny_test.go](Source/DafnyRuntime/DafnyRuntimeGo-gomod/dafny/dafny_test.go)
- [Source/DafnyRuntime/DafnyRuntimeGo/Makefile](Source/DafnyRuntime/DafnyRuntimeGo/Makefile)
- [Source/DafnyRuntime/DafnyRuntimeGo/dafny/dafny.go](Source/DafnyRuntime/DafnyRuntimeGo/dafny/dafny.go)
- [Source/DafnyRuntime/DafnyRuntimeGo/dafny/dafnyFromDafny.go](Source/DafnyRuntime/DafnyRuntimeGo/dafny/dafnyFromDafny.go)
- [Source/DafnyRuntime/DafnyRuntimeGo/dafny/dafny_test.go](Source/DafnyRuntime/DafnyRuntimeGo/dafny/dafny_test.go)
- [Source/DafnyRuntime/DafnyRuntimeJava/build.gradle](Source/DafnyRuntime/DafnyRuntimeJava/build.gradle)
- [Source/DafnyRuntime/DafnyRuntimeJava/src/main/java/dafny/DafnyMap.java](Source/DafnyRuntime/DafnyRuntimeJava/src/main/java/dafny/DafnyMap.java)
- [Source/DafnyRuntime/DafnyRuntimeJava/src/main/java/dafny/DafnyMultiset.java](Source/DafnyRuntime/DafnyRuntimeJava/src/main/java/dafny/DafnyMultiset.java)
- [Source/DafnyRuntime/DafnyRuntimeJava/src/main/java/dafny/DafnySequence.java](Source/DafnyRuntime/DafnyRuntimeJava/src/main/java/dafny/DafnySequence.java)
- [Source/DafnyRuntime/DafnyRuntimeJava/src/main/java/dafny/DafnySet.java](Source/DafnyRuntime/DafnyRuntimeJava/src/main/java/dafny/DafnySet.java)
- [Source/DafnyRuntime/DafnyRuntimeJava/src/main/java/dafny/Helpers.java](Source/DafnyRuntime/DafnyRuntimeJava/src/main/java/dafny/Helpers.java)
- [Source/DafnyRuntime/DafnyRuntimeJava/src/test/java/dafny/SequenceTest.java](Source/DafnyRuntime/DafnyRuntimeJava/src/test/java/dafny/SequenceTest.java)
- [Source/DafnyRuntime/DafnyRuntimePython/.gitignore](Source/DafnyRuntime/DafnyRuntimePython/.gitignore)
- [Source/DafnyRuntime/DafnyRuntimePython/BUILDING.md](Source/DafnyRuntime/DafnyRuntimePython/BUILDING.md)
- [Source/DafnyRuntime/DafnyRuntimePython/Makefile](Source/DafnyRuntime/DafnyRuntimePython/Makefile)
- [Source/DafnyRuntime/DafnyRuntimePython/System_/__init__.py](Source/DafnyRuntime/DafnyRuntimePython/System_/__init__.py)
- [Source/DafnyRuntime/DafnyRuntimePython/_dafny/__init__.py](Source/DafnyRuntime/DafnyRuntimePython/_dafny/__init__.py)
- [Source/DafnyRuntime/DafnyRuntimeRust/Cargo.lock](Source/DafnyRuntime/DafnyRuntimeRust/Cargo.lock)
- [Source/DafnyRuntime/DafnyRuntimeRust/Cargo.toml](Source/DafnyRuntime/DafnyRuntimeRust/Cargo.toml)
- [Source/DafnyRuntime/DafnyRuntimeRust/Makefile](Source/DafnyRuntime/DafnyRuntimeRust/Makefile)
- [Source/DafnyRuntime/DafnyRuntimeRust/src/big_int.rs](Source/DafnyRuntime/DafnyRuntimeRust/src/big_int.rs)
- [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs](Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs)
- [Source/DafnyRuntime/DafnyRuntimeRust/src/small_int.rs](Source/DafnyRuntime/DafnyRuntimeRust/src/small_int.rs)
- [Source/DafnyRuntime/DafnyRuntimeRust/src/tests/mod.rs](Source/DafnyRuntime/DafnyRuntimeRust/src/tests/mod.rs)
- [Source/DafnyServer/DafnyHelper.cs](Source/DafnyServer/DafnyHelper.cs)
- [Source/DafnyServer/DafnyServer.csproj](Source/DafnyServer/DafnyServer.csproj)
- [Source/DafnyServer/Server.cs](Source/DafnyServer/Server.cs)
- [Source/DafnyServer/Utilities.cs](Source/DafnyServer/Utilities.cs)
- [Source/DafnyServer/VerificationTask.cs](Source/DafnyServer/VerificationTask.cs)
- [Source/DafnyServer/VersionCheck.cs](Source/DafnyServer/VersionCheck.cs)
- [Source/DafnyTestGeneration/DafnyTestGeneration.csproj](Source/DafnyTestGeneration/DafnyTestGeneration.csproj)
- [Source/Directory.Build.props](Source/Directory.Build.props)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/SequenceConcatOptimization.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/SequenceConcatOptimization.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/compile1verbose/CompileAndThenRun.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/compile1verbose/CompileAndThenRun.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/compile3/JustRun.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/compile3/JustRun.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/manualcompile/ManualCompile.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/manualcompile/ManualCompile.dfy.expect)
- [global.json](global.json)

</details>



The Dafny Runtime Libraries provide language-specific implementations of Dafny's built-in data structures and operations. Each target language (C#, Java, JavaScript, Go, Python, Rust, C++) has its own runtime library that ensures Dafny programs behave consistently regardless of compilation target. These libraries implement core types like `Sequence<T>`, `Set<T>`, `Multiset<T>`, `Map<K,V>`, and arbitrary-precision integers. For information about the compilation process itself, see [Compilation System](#3) and [Backend Implementations](#3.2).

## Overview and Integration

The runtime libraries are fundamental components that work in conjunction with the code generators (see [Code Generation Architecture](#3.1)). When a Dafny program is compiled, the appropriate runtime library is automatically included or linked with the generated code to provide implementations of Dafny's built-in data structures and operations.

**Diagram: Runtime Library Selection and Linking**

```mermaid
flowchart TD
    subgraph Compilation["Code Generation"]
        CodeGen["SinglePassCodeGenerator"]
        CSharpGen["CsharpCodeGenerator"]
        JavaGen["JavaCodeGenerator"]
        GoGen["GoCodeGenerator"]
        JSGen["JavaScriptCodeGenerator"]
        PyGen["PythonCodeGenerator"]
        RustGen["RustBackend"]
        CppGen["CppCodeGenerator"]
    end
    
    subgraph RuntimeLibs["Runtime Libraries"]
        CSRuntime["DafnyAssembly / DafnyRuntime.cs"]
        JavaRuntime["DafnyRuntimeJava"]
        GoRuntime["DafnyRuntimeGo"]
        JSRuntime["JavaScriptRuntime"]
        PyRuntime["PythonRuntime"]
        RustRuntime["DafnyRuntimeRust"]
        CppRuntime["CppRuntime"]
    end
    
    CodeGen --> CSharpGen & JavaGen & GoGen & JSGen & PyGen & RustGen & CppGen
    
    CSharpGen --> CSRuntime
    JavaGen --> JavaRuntime
    GoGen --> GoRuntime
    JSGen --> JSRuntime
    PyGen --> PyRuntime
    RustGen --> RustRuntime
    CppGen --> CppRuntime
```

Sources: [Source/DafnyRuntime/DafnyRuntime.cs:1-20](), [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs:1-84](), [Source/DafnyRuntime/DafnyRuntime.csproj:1-15]()

## Built-in Data Structures

The runtime libraries implement Dafny's core immutable data structures. Each implementation is tailored to the target language while maintaining consistent semantics:

**Diagram: Core Runtime Data Structures and Interfaces**

```mermaid
classDiagram
    class ISequence~T~ {
        <<interface>>
        +LongCount
        +CloneAsArray()
        +Select(index)
        +Take(n)
        +Drop(n)
        +Subsequence(lo, hi)
        +Concat(other)
    }
    
    class ISet~T~ {
        <<interface>>
        +Count
        +Elements
        +Contains(t)
        +Union(other)
        +Intersect(other)
        +Difference(other)
        +IsSubsetOf(other)
    }
    
    class IMultiSet~T~ {
        <<interface>>
        +Count
        +ElementCount
        +Elements
        +Select(t)
        +Update(t, i)
        +Union(other)
        +Intersect(other)
    }
    
    class IMap~K,V~ {
        <<interface>>
        +Count
        +Keys
        +Values
        +Contains(k)
        +Select(k)
        +Update(k, v)
        +Merge(other)
    }
    
    class Sequence~T~ {
        -ArraySequence
        -ConcatSequence
        +from_array()
        +concat()
    }
    
    class Set~T~ {
        -ImmutableHashSet
        +FromElements()
        +Union()
    }
    
    class MultiSet~T~ {
        -ImmutableDictionary
        +FromElements()
    }
    
    class Map~K,V~ {
        -ImmutableDictionary
        +Select()
        +Update()
    }
    
    ISequence~T~ <|.. Sequence~T~
    ISet~T~ <|.. Set~T~
    IMultiSet~T~ <|.. MultiSet~T~
    IMap~K,V~ <|.. Map~K,V~
```

Sources: [Source/DafnyRuntime/DafnyRuntime.cs:119-210](), [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs:142-153]()

### Sequence\<T>

The `Sequence<T>` type represents immutable sequences with operations like concatenation, slicing, indexing, and update. The runtime provides efficient implementations using language-specific immutable data structures.

**C# Implementation**: The `Sequence<T>` abstract class has multiple concrete implementations:
- `ArraySequence<T>`: Wraps an underlying representation for array-backed sequences.
- `ConcatSequence<T>`: Represents lazy concatenation of two sequences.
- Implements sequence interfaces provided in the assembly.

**Rust Implementation**: Uses an enum with variants:
- `ArraySequence`: Direct storage in a reference-counted vector (`Rc<Vec<T>>`).
- `ConcatSequence`: Lazy concatenation with cached materialization for efficiency.

Key operations:
- `Select(index)`: Element access at the given index.
- `Take(n)`: Returns the first `n` elements.
- `Drop(n)`: Returns all elements after the first `n`.
- `Subsequence(lo, hi)`: Returns a slice from index `lo` to `hi`.
- `Concat(other)`: Concatenates two sequences.
- `Update(index, value)`: Returns a new sequence with one element updated.

Sources: [Source/DafnyRuntime/DafnyRuntime.cs:119-210](), [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs:142-153](), [Source/DafnyRuntime/DafnyRuntimeRust/src/tests/mod.rs:34-168]()

### Set\<T>

The `Set<T>` type represents immutable sets with standard set operations. Implements the `ISet<T>` interface in C# and corresponding structures in Rust.

**C# Implementation**: 
- Uses `ImmutableHashSet<T>` as the underlying data structure [Source/DafnyRuntime/DafnyRuntime.cs:130-135]().
- Special handling for `null` values via a separate `containsNull` boolean flag [Source/DafnyRuntime/DafnyRuntime.cs:131]().
- Static factory methods: `FromElements()`, `FromCollection()`, `FromCollectionPlusOne()` [Source/DafnyRuntime/DafnyRuntime.cs:144-184]().

**Rust Implementation**:
- Uses `HashSet<T>` wrapped in container wrappers for immutable sharing.
- Provides similar operations matching Rust's ownership model.

Key operations:
- `Contains<G>(t)`: Membership test [Source/DafnyRuntime/DafnyRuntime.cs:124]().
- `Union(other)`: Returns the union of two sets.
- `Intersect(other)`: Returns the intersection of two sets.
- `Difference(other)`: Returns the set difference.
- `IsSubsetOf(other)`: Tests subset relationship.

Sources: [Source/DafnyRuntime/DafnyRuntime.cs:119-210](), [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs:43-51]()

### Multiset\<T>

The `Multiset<T>` type represents multisets (bags) where elements can appear multiple times. Element counts are tracked using arbitrary-precision integers (`BigInteger` or `DafnyInt`).

**C# Implementation**:
- Uses `ImmutableDictionary<T, BigInteger>` to map elements to occurrence counts.
- Separate fields for tracking null occurrences.
- Implements `IMultiSet<T>` semantics.

**Rust Implementation**:
- Uses `HashMap<T, DafnyInt>` for element counts.
- Similar structure with dedicated handling for potential null values.

Key operations:
- `Select<G>(t)`: Returns the occurrence count of element `t`.
- `Update<G>(t, i)`: Returns a new multiset with the count of `t` set to `i`.
- `Union(other)`: Returns the multiset union (sum of counts).
- `Intersect(other)`: Returns the multiset intersection (minimum counts).

Sources: [Source/DafnyRuntime/DafnyRuntime.cs:119-210](), [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs:145-150]()

### Map\<K, V>

The `Map<K, V>` type represents immutable finite maps from keys to values. 

**C# Implementation**:
- Uses `ImmutableDictionary<K, V>` as the underlying data structure.
- Special fields for handling `null` keys and values.

**Rust Implementation**:
- Uses `HashMap<K, V>` wrapped in immutable containers (`dafny_runtime_conversions::DafnyMap`).

Key operations:
- `Contains<G>(k)`: Tests if a key is in the map's domain.
- `Select(k)`: Returns the value associated with key `k`.
- `Update(k, v)`: Returns a new map with key `k` mapped to value `v`.
- `Merge(other)`: Merges two maps.

Sources: [Source/DafnyRuntime/DafnyRuntime.cs:119-210](), [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs:145-148]()

### Integer Types

Dafny's `int` type represents mathematical integers with arbitrary precision. The runtime libraries provide implementations suitable for each target language.

**C# Implementation**: 
- Uses `System.Numerics.BigInteger` for arbitrary-precision integers [Source/DafnyRuntime/DafnyRuntime.cs:15]().

**Rust Implementation**: 
- Default: Uses `num::BigInt` for arbitrary precision.
- With `small-int` feature: Uses `i128` for better performance.
- Provides traits like `DafnyInt` and macros like `truncate!` for explicit truncation [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs:53-61](), [Source/DafnyRuntime/DafnyRuntimeRust/src/tests/mod.rs:11-23]().

**Other Languages**:
- Java: Uses `java.math.BigInteger`.
- JavaScript: Uses native JavaScript `BigInt`.
- Python: Uses native Python `int`.
- Go: Uses `math/big.Int`.

Sources: [Source/DafnyRuntime/DafnyRuntime.cs:15](), [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs:53-61](), [Source/DafnyRuntime/DafnyRuntimeRust/src/tests/mod.rs:11-23]()

## Language-Specific Implementations

Each target language has a tailored runtime library implementation that maintains Dafny semantics while using language-appropriate idioms and standard libraries.

**Diagram: Runtime Library File Organization and Code Entities**

```mermaid
graph TD
    subgraph SourceDir["Source/DafnyRuntime/"]
        CSFile["DafnyRuntime.cs"]
        CSProj["DafnyRuntime.csproj"]
        RustDir["DafnyRuntimeRust/"]
        CargoToml["Cargo.toml"]
        LibRs["src/lib.rs"]
        BigIntRs["src/big_int.rs"]
        SmallIntRs["src/small_int.rs"]
        TestsRs["src/tests/mod.rs"]
    end
    
    CSFile --> CSProj
    RustDir --> CargoToml
    RustDir --> LibRs
    LibRs --> BigIntRs
    LibRs --> SmallIntRs
    LibRs --> TestsRs
```

Sources: [Source/DafnyRuntime/DafnyRuntime.cs:1-20](), [Source/DafnyRuntime/DafnyRuntime.csproj:1-15](), [Source/DafnyRuntime/DafnyRuntimeRust/Cargo.toml:1-18](), [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs:1-84]()

### C# Runtime (DafnyRuntime.dll)

The C# runtime library is located at [Source/DafnyRuntime/DafnyRuntime.cs]() and compiled into `DafnyRuntime.dll`. It provides core types such as `Rune`, `Set<T>`, and interface definitions like `ISet<T>` [Source/DafnyRuntime/DafnyRuntime.cs:35-139]().

Sources: [Source/DafnyRuntime/DafnyRuntime.cs:1-210](), [Source/DafnyRuntime/DafnyRuntime.csproj:1-15]()

### Rust Runtime (DafnyRuntimeRust crate)

The Rust runtime is located at [Source/DafnyRuntime/DafnyRuntimeRust/]() and provides traits like `DafnyType`, `NontrivialDefault`, and conversion utilities in `dafny_runtime_conversions` [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs:120-153]().

Sources: [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs:1-160](), [Source/DafnyRuntime/DafnyRuntimeRust/src/tests/mod.rs:1-74]()

## Summary

The Dafny Runtime System is a crucial component that enables Dafny programs to run on multiple target platforms while maintaining consistent behavior. It provides implementations of Dafny's core data structures and operations in each target language, bridging the gap between Dafny's semantics and the features of the target languages.

Sources: [Source/DafnyRuntime/DafnyRuntime.cs:1-20](), [Source/DafnyRuntime/DafnyRuntimeRust/src/lib.rs:1-50]()

---

# Page: Standard Libraries

# Standard Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/AST/Expressions/StmtExpr.cs](Source/DafnyCore/AST/Expressions/StmtExpr.cs)
- [Source/DafnyCore/GeneratedFromDafny/Std_Collections_Seq.cs](Source/DafnyCore/GeneratedFromDafny/Std_Collections_Seq.cs)
- [Source/DafnyPipeline/DafnyPipeline.csproj](Source/DafnyPipeline/DafnyPipeline.csproj)
- [Source/DafnyStandardLibraries/Makefile](Source/DafnyStandardLibraries/Makefile)
- [Source/DafnyStandardLibraries/README.md](Source/DafnyStandardLibraries/README.md)
- [Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-cs.doo](Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-cs.doo)
- [Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-go.doo](Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-go.doo)
- [Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-java.doo](Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-java.doo)
- [Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-js.doo](Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-js.doo)
- [Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-notarget.doo](Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-notarget.doo)
- [Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-py.doo](Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-py.doo)
- [Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries.doo](Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries.doo)
- [Source/DafnyStandardLibraries/examples/StringsExamples.dfy](Source/DafnyStandardLibraries/examples/StringsExamples.dfy)
- [Source/DafnyStandardLibraries/examples/TargetSpecific/DurationExamples-cs.dfy](Source/DafnyStandardLibraries/examples/TargetSpecific/DurationExamples-cs.dfy)
- [Source/DafnyStandardLibraries/src/Std/Arithmetic/DivMod.dfy](Source/DafnyStandardLibraries/src/Std/Arithmetic/DivMod.dfy)
- [Source/DafnyStandardLibraries/src/Std/Arithmetic/LittleEndianNat.dfy](Source/DafnyStandardLibraries/src/Std/Arithmetic/LittleEndianNat.dfy)
- [Source/DafnyStandardLibraries/src/Std/Arithmetic/Mul.dfy](Source/DafnyStandardLibraries/src/Std/Arithmetic/Mul.dfy)
- [Source/DafnyStandardLibraries/src/Std/Base64.md](Source/DafnyStandardLibraries/src/Std/Base64.md)
- [Source/DafnyStandardLibraries/src/Std/BoundedInts.md](Source/DafnyStandardLibraries/src/Std/BoundedInts.md)
- [Source/DafnyStandardLibraries/src/Std/Collections/Collections.md](Source/DafnyStandardLibraries/src/Std/Collections/Collections.md)
- [Source/DafnyStandardLibraries/src/Std/Collections/Seq.dfy](Source/DafnyStandardLibraries/src/Std/Collections/Seq.dfy)
- [Source/DafnyStandardLibraries/src/Std/Functions.md](Source/DafnyStandardLibraries/src/Std/Functions.md)
- [Source/DafnyStandardLibraries/src/Std/JSON/JSON.md](Source/DafnyStandardLibraries/src/Std/JSON/JSON.md)
- [Source/DafnyStandardLibraries/src/Std/Math.md](Source/DafnyStandardLibraries/src/Std/Math.md)
- [Source/DafnyStandardLibraries/src/Std/Parsers/Core/ParsersBuilders.dfy](Source/DafnyStandardLibraries/src/Std/Parsers/Core/ParsersBuilders.dfy)
- [Source/DafnyStandardLibraries/src/Std/Relations.md](Source/DafnyStandardLibraries/src/Std/Relations.md)
- [Source/DafnyStandardLibraries/src/Std/Strings.dfy](Source/DafnyStandardLibraries/src/Std/Strings.dfy)
- [Source/DafnyStandardLibraries/src/Std/Strings.md](Source/DafnyStandardLibraries/src/Std/Strings.md)
- [Source/DafnyStandardLibraries/src/Std/Unicode/Unicode.md](Source/DafnyStandardLibraries/src/Std/Unicode/Unicode.md)
- [Source/DafnyStandardLibraries/src/Std/Wrappers.md](Source/DafnyStandardLibraries/src/Std/Wrappers.md)
- [Source/DafnyStandardLibraries/src/Std/dfyconfig.toml](Source/DafnyStandardLibraries/src/Std/dfyconfig.toml)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/GeneralNewtypes.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/GeneralNewtypes.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/GeneralNewtypes.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/GeneralNewtypes.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/ForallStmt.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/ForallStmt.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/ForallStmt.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/ForallStmt.dfy.expect)
- [docs/dev/news/4795.feat](docs/dev/news/4795.feat)

</details>



## Purpose and Scope

This page documents the Dafny Standard Libraries system (`DafnyStandardLibraries`), which provides pre-verified utility modules packaged directly with the Dafny distribution. These libraries are available automatically when using the `--standard-libraries` command-line option and cover standard programming abstractions such as collections manipulation (`Std.Collections`), mathematical functions (`Std.Math`), type wrappers (`Std.Wrappers`), parsing combinators (`Std.Parsers`), JSON serialization (`Std.JSON`), and string operations (`Std.Strings`).

For details on runtime support libraries required for compiled targets, see [Runtime Libraries](#3.3). For information on how backend compilers generate executable code from intermediate representations, see [Backend Implementations](#3.2).

**Sources:** [Source/DafnyStandardLibraries/README.md:1-77](), [Source/DafnyPipeline/DafnyPipeline.csproj:34-83]()

## System Overview

The Dafny Standard Libraries consist of verified Dafny source files housed in the `DafnyStandardLibraries` project. These files are compiled ahead of time into target-specific and generic `.doo` (Dafny Object) files, then embedded as resources inside the `DafnyPipeline` assembly (`Source/DafnyPipeline/DafnyPipeline.csproj`). 

### Standard Library Build Pipeline

```mermaid
graph TD
    subgraph "Source Space"
        DfySrc["Std/**/*.dfy<br/>Source Modules"]
        Config["dfyconfig.toml<br/>Verification Settings"]
        Externs["*Externs/**/*<br/>Target-Specific Code"]
    end
    
    subgraph "Compilation & Verification"
        DafnyBuild["dafny build -t:lib<br/>Pre-verification"]
    end
    
    subgraph "Binary Artifacts Space"
        GenericDoo["DafnyStandardLibraries.doo"]
        CSDoo["DafnyStandardLibraries-cs.doo"]
        JavaDoo["DafnyStandardLibraries-java.doo"]
        GoDoo["DafnyStandardLibraries-go.doo"]
        PyDoo["DafnyStandardLibraries-py.doo"]
        JSDoo["DafnyStandardLibraries-js.doo"]
        NoTargetDoo["DafnyStandardLibraries-notarget.doo"]
    end
    
    subgraph "Packaging Space"
        Pipeline["DafnyPipeline.csproj<br/>Embedded Resources"]
    end
    
    DfySrc --> DafnyBuild
    Config --> DafnyBuild
    DafnyBuild --> GenericDoo
    DafnyBuild --> CSDoo
    DafnyBuild --> JavaDoo
    DafnyBuild --> GoDoo
    DafnyBuild --> PyDoo
    DafnyBuild --> JSDoo
    DafnyBuild --> NoTargetDoo
    
    GenericDoo --> Pipeline
    CSDoo --> Pipeline
    JavaDoo --> Pipeline
    GoDoo --> Pipeline
    PyDoo --> Pipeline
    JSDoo --> Pipeline
    NoTargetDoo --> Pipeline
    Externs --> Pipeline
```

**Sources:** [Source/DafnyStandardLibraries/Makefile:1-76](), [Source/DafnyPipeline/DafnyPipeline.csproj:28-83]()

## Dafny Object (.doo) File Format

The `.doo` files are ZIP archives containing serialized ASTs and metadata. Each archive contains:

| Component | Description |
|-----------|-------------|
| `program` | Serialized Dafny program and verification records |
| `manifest.toml` | Build metadata and compilation options |

The `.doo` format provides several benefits:
- **Pre-verification**: Libraries are verified once during the Dafny SDK build process, eliminating verification overhead during user code compilation.
- **Fast Loading**: Binary loading skips parsing and resolving source text.
- **Target Customization**: Separate `.doo` files are produced per language target (`-cs`, `-java`, `-go`, `-py`, `-js`, `-notarget`) to accommodate target-specific extern mappings.

**Sources:** [Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries.doo:1-10](), [Source/DafnyPipeline/DafnyPipeline.csproj:34-58]()

## Build Configuration

Standard libraries are built under strict global constraints defined in `dfyconfig.toml`:

```toml
[options]
track-print-effects = true
enforce-determinism = true
reads-clauses-on-methods = true
type-system-refresh = true
general-traits = "datatype"
general-newtypes = true
resource-limit = 5000000
verification-time-limit = 300
```

These settings ensure that library code is fully compatible with diverse consumer configurations and guarantees determinism and safety.

**Sources:** [Source/DafnyStandardLibraries/src/Std/dfyconfig.toml:1-29]()

## Library Modules

The standard library distribution includes a rich hierarchy of modules under the `Std` namespace:

### Core Modules

| Module Path | Purpose | Key File Location |
|-------------|---------|-------------------|
| `Std.Wrappers` | Option and Result datatypes (`Option`, `Outcome`) | `src/Std/Wrappers.md` |
| `Std.Collections.Seq` | Sequence properties, helper functions, and lemmas | `src/Std/Collections/Seq.dfy` |
| `Std.Collections.Set` | Set utilities and lemmas | `src/Std/Collections/` |
| `Std.Collections.Map` | Map utilities and lemmas | `src/Std/Collections/` |
| `Std.Math` | Common mathematical functions (`Min`, `Max`, `Abs`) | `src/Std/Math.md` |
| `Std.Strings` | String manipulation and conversions | `src/Std/Strings.md` |
| `Std.JSON` | JSON serialization and deserialization | `src/Std/JSON/JSON.md` |
| `Std.Parsers` | Parser combinators | `src/Std/Parsers/README.md` |

**Sources:** [Source/DafnyStandardLibraries/README.md:44-68]()

## Code Entity Mapping: Collections.Seq

The `Std.Collections.Seq` module illustrates how Dafny source declarations translate into concrete target implementations (e.g., C#).

```mermaid
graph TD
    subgraph "Natural Language Space"
        SeqMod["Std.Collections.Seq module<br/>Provides sequence operations"]
    end

    subgraph "Code Entity Space: Dafny Source"
        FirstFn["First<T>(xs: seq<T>): T<br/>Source/DafnyStandardLibraries/src/Std/Collections/Seq.dfy:30"]
        ToArrayMethod["ToArray<T>(xs: seq<T>) returns (a: array<T>)<br/>Source/DafnyStandardLibraries/src/Std/Collections/Seq.dfy:154"]
        IndexOfFn["IndexOf<T>(xs: seq<T>, v: T): nat<br/>Source/DafnyStandardLibraries/src/Std/Collections/Seq.dfy"]
    end

    subgraph "Code Entity Space: Generated C#"
        CSharpDefault["Std.Collections.Seq.__default<br/>Source/DafnyCore/GeneratedFromDafny/Std_Collections_Seq.cs:17"]
        CSFirst["First<__T>(Dafny.ISequence<__T> xs)<br/>Source/DafnyCore/GeneratedFromDafny/Std_Collections_Seq.cs:18"]
        CSToArray["ToArray<__T>(Dafny.ISequence<__T> xs)<br/>Source/DafnyCore/GeneratedFromDafny/Std_Collections_Seq.cs:30"]
    end

    SeqMod --> FirstFn
    SeqMod --> ToArrayMethod
    SeqMod --> IndexOfFn
    
    FirstFn --> CSFirst
    ToArrayMethod --> CSToArray
    CSFirst --> CSharpDefault
    CSToArray --> CSharpDefault
```

**Sources:** [Source/DafnyStandardLibraries/src/Std/Collections/Seq.dfy:30-160](), [Source/DafnyCore/GeneratedFromDafny/Std_Collections_Seq.cs:17-42]()

## Embedding in DafnyPipeline

To make standard libraries self-contained within the compiled CLI tool, all compiled `.doo` binaries and target extern source files are embedded inside `DafnyPipeline.csproj` as resources.

```mermaid
graph TD
    subgraph "Embedded Resources"
        DooFiles["DafnyStandardLibraries*.doo<br/>Embedded Binary Archives"]
        CSExterns["Std/*Externs/**/*.cs<br/>C# Extern Implementations"]
        JavaExterns["Std/*Externs/**/*.java<br/>Java Extern Implementations"]
    end

    subgraph "Pipeline Execution"
        Loader["System.Reflection.Assembly<br/>GetManifestResourceStream()"]
        CompilerBackend["IExecutableBackend<br/>Compilation and Translation"]
    end

    DooFiles --> Loader
    CSExterns --> Loader
    JavaExterns --> Loader
    Loader --> CompilerBackend
```

**Sources:** [Source/DafnyPipeline/DafnyPipeline.csproj:34-83]()

## Usage Patterns and CLI Integration

To use the standard libraries in user code, supply the `--standard-libraries` flag during invocation:

```bash
dafny verify --standard-libraries MyProgram.dfy
dafny build --standard-libraries MyProgram.dfy
dafny run --standard-libraries MyProgram.dfy
```

### Example Usage

```dafny
module UsesWrappers {
  import opened Std.Wrappers

  function SafeDiv(a: int, b: int): Option<int> {
    if b == 0 then None else Some(a/b)
  }

  method Main() {
    print SafeDiv(4, 2), "\n";
  }
}
```

When `--standard-libraries` is active:
- Modules like `Std.Wrappers` and `Std.Collections.Seq` are available without explicit `include` statements.
- Translated code includes required runtime supporting files unless explicitly suppressed.
- `--translate-standard-library` controls whether library implementations are emitted into generated code outputs.

**Sources:** [Source/DafnyStandardLibraries/README.md:1-43]()

## External Implementations

Certain features (such as `Std.FileIO` or specific statistical routines) rely on platform-specific extern code. These are maintained alongside the Dafny modules in `*Externs` directories and embedded directly into the pipeline assembly.

```
Source/DafnyStandardLibraries/src/Std/
├── FileIOExterns/
│   ├── FileIOExterns.cs
│   ├── FileIOExterns.java
│   ├── FileIOExterns.go
│   ├── FileIOExterns.py
│   └── FileIOExterns.js
└── StatisticsExterns/
    └── ExternalMath.cs
```

**Sources:** [Source/DafnyStandardLibraries/README.md:33-38](), [Source/DafnyPipeline/DafnyPipeline.csproj:59-78]()

Sources: [Source/DafnyStandardLibraries/README.md:1-77](), [Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries.doo:1-10](), [Source/DafnyStandardLibraries/binaries/DafnyStandardLibraries-cs.doo:1-10](), [Source/DafnyStandardLibraries/src/Std/dfyconfig.toml:1-29](), [Source/DafnyStandardLibraries/src/Std/Collections/Seq.dfy:1-160](), [Source/DafnyCore/GeneratedFromDafny/Std_Collections_Seq.cs:1-113](), [Source/DafnyPipeline/DafnyPipeline.csproj:28-83]()

---

# Page: Libraries, .doo Files and Separate Compilation

# Libraries, .doo Files and Separate Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AutoExtern.Test/Minimal/Library.dfy.expect](Source/AutoExtern.Test/Minimal/Library.dfy.expect)
- [Source/AutoExtern.Test/Minimal/Library1.cs](Source/AutoExtern.Test/Minimal/Library1.cs)
- [Source/AutoExtern.Test/Minimal/Library2.cs](Source/AutoExtern.Test/Minimal/Library2.cs)
- [Source/AutoExtern.Test/Minimal/Library3.cs](Source/AutoExtern.Test/Minimal/Library3.cs)
- [Source/AutoExtern.Test/Tests.cs](Source/AutoExtern.Test/Tests.cs)
- [Source/AutoExtern.Test/Tutorial/ClientApp/GroceryListPrinter.dfy](Source/AutoExtern.Test/Tutorial/ClientApp/GroceryListPrinter.dfy)
- [Source/AutoExtern.Test/Tutorial/ClientApp/GroceryListPrinter.dfy.expect](Source/AutoExtern.Test/Tutorial/ClientApp/GroceryListPrinter.dfy.expect)
- [Source/AutoExtern.Test/Tutorial/ClientApp/LibraryModel.dfy.template](Source/AutoExtern.Test/Tutorial/ClientApp/LibraryModel.dfy.template)
- [Source/AutoExtern.Test/Tutorial/ClientApp/Main.cs](Source/AutoExtern.Test/Tutorial/ClientApp/Main.cs)
- [Source/AutoExtern.Test/Tutorial/ClientApp/Makefile](Source/AutoExtern.Test/Tutorial/ClientApp/Makefile)
- [Source/AutoExtern.Test/Tutorial/Library/ExactArithmetic.cs](Source/AutoExtern.Test/Tutorial/Library/ExactArithmetic.cs)
- [Source/AutoExtern.Test/Tutorial/Library/GroceryLists.cs](Source/AutoExtern.Test/Tutorial/Library/GroceryLists.cs)
- [Source/AutoExtern.Test/Tutorial/Library/LinkedLists.cs](Source/AutoExtern.Test/Tutorial/Library/LinkedLists.cs)
- [Source/AutoExtern.Test/Tutorial/README.md](Source/AutoExtern.Test/Tutorial/README.md)
- [Source/AutoExtern/AutoExtern.csproj](Source/AutoExtern/AutoExtern.csproj)
- [Source/AutoExtern/CSharpModel.dfy](Source/AutoExtern/CSharpModel.dfy)
- [Source/AutoExtern/README.md](Source/AutoExtern/README.md)
- [Source/DafnyCore/Backends/Library/LibraryBackend.cs](Source/DafnyCore/Backends/Library/LibraryBackend.cs)
- [Source/DafnyCore/DooFile.cs](Source/DafnyCore/DooFile.cs)
- [Source/DafnyDriver/DafnyNewCli.cs](Source/DafnyDriver/DafnyNewCli.cs)
- [Source/DafnyDriver/Legacy/SynchronousCliCompilation.cs](Source/DafnyDriver/Legacy/SynchronousCliCompilation.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/libs/high/projectAsLibrary.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/libs/high/projectAsLibrary.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/libs/high/projectAsLibrary.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/libs/high/projectAsLibrary.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/libs/mid/usesLibrary.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/libs/mid/usesLibrary.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/libs/safeMid/dfyconfig.toml](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/libs/safeMid/dfyconfig.toml)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/libs/safeMid/usesLibrary.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/libs/safeMid/usesLibrary.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/libs/safeMid/usesLibrary.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/libs/safeMid/usesLibrary.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/projectFile.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/projectFile.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/projectFile.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/projectFile.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/separate-compilation/Inputs/producer/timesTwo.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/separate-compilation/Inputs/producer/timesTwo.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/separate-compilation/fromDafny42/usesTimesTwo-java/ConsumerModule/__default.java](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/separate-compilation/fromDafny42/usesTimesTwo-java/ConsumerModule/__default.java)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/separate-compilation/usesTimesTwo-oldDafnyCompatability.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/separate-compilation/usesTimesTwo-oldDafnyCompatability.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/separate-compilation/usesTimesTwo.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/separate-compilation/usesTimesTwo.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/separate-compilation/usesTimesTwo.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/separate-compilation/usesTimesTwo.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/separate-verification/app.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/separate-verification/app.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/separate-verification/app.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/separate-verification/app.dfy.expect)
- [Source/TestDafny/MultiBackendTest.cs](Source/TestDafny/MultiBackendTest.cs)

</details>



This section covers the implementation details of Dafny's modular compilation and verification infrastructure, including the `.doo` library archive format, translation records for separate code generation, project file resolution, and the `AutoExtern` interop code generator.

---

## 1. The `.doo` Library Format

Dafny libraries are distributed as `.doo` files, which are ZIP archives containing serialized abstract syntax trees (ASTs) and configuration metadata. The core data structures are implemented in `DooFile` and `LibraryBackend`.

A `.doo` archive contains two mandatory entries:
1. `manifest.toml`: Metadata describing the Dafny version, solver information, and compilation options used when building the library.
2. `program`: The serialized textual representation of the Dafny program AST generated via `Printer`.

The `DooFile` class manages deserialization, validation, and options compatibility checking:

```csharp
public class DooFile {
  public const string Extension = ".doo";
  private const string ProgramFileEntry = "program";
  private const string ManifestFileEntry = "manifest.toml";
  // ...
}
```[Source/DafnyCore/DooFile.cs:21-27]()

The metadata is encapsulated inside `ManifestData`, which serializes options into TOML format using the Tomlyn library:

```csharp
public class ManifestData {
  public const string CurrentDooFileVersion = "1.0";
  public string DooFileVersion { get; set; }
  public string DafnyVersion { get; set; }
  public string? SolverIdentifier { get; set; }
  public string? SolverVersion { get; set; }
  public Dictionary<string, object> Options { get; set; }
}
```[Source/DafnyCore/DooFile.cs:28-38]()

The `LibraryBackend` class inherits from `ExecutableBackend` and coordinates the creation of `.doo` files when the user invokes the library compilation target (`--target:lib`):

```csharp
public class LibraryBackend : ExecutableBackend {
  public override string TargetExtension => "doo";
  public override string TargetId => "lib";
  
  public override void Compile(Program dafnyProgram, string dafnyProgramName, ConcreteSyntaxTree output) {
    var dooFile = new DooFile(dafnyProgram.AfterParsingClone);
    dooFile.Write(output);
  }
}
```[Source/DafnyCore/Backends/Library/LibraryBackend.cs:12-64]()

### Diagram: `.doo` Generation Pipeline

```mermaid
graph TD
  Program["Program (AST)"] -->|Cloned| AfterParsingClone["AfterParsingClone"]
  AfterParsingClone -->|Passed to| DooFileCtor["DooFile.Ctor(Program)"]
  DooFileCtor --> Printer["Printer (Serialization Mode)"]
  Printer --> ProgramText["ProgramText String"]
  DooFileCtor --> Manifest["ManifestData(DafnyOptions)"]
  Manifest --> TomlSerialize["Toml.FromModel()"]
  ProgramText --> ZipArchive["ZipArchive (program + manifest.toml)"]
  TomlSerialize --> ZipArchive
  ZipArchive --> DooFileOut["Output .doo Archive"]

  sub-CodeEntity["Code Entity Space"]
  classDef default font-family:monospace;
  class Program,DooFileCtor,Printer,Manifest,TomlSerialize,ZipArchive default;
end
```
*Sources: `[Source/DafnyCore/DooFile.cs:143-155]()`, `[Source/DafnyCore/Backends/Library/LibraryBackend.cs:57-64]()`*

---

## 2. Separate Verification and Compilation

Dafny supports separate compilation where a producer library is verified and translated independently of client applications. When translating modules across compilation boundaries, backends emit translation records (`.dtr` files) that preserve symbol mappings and code generation state.

In the CLI, library files are passed using the `--library` option:

```csharp
var libraryFiles = CommonOptionBag.SplitOptionValueIntoFiles(options.LibraryFiles).ToHashSet();
foreach (var file in options.CliRootSourceUris.Where(u => u.IsFile).Select(u => u.LocalPath).Concat(libraryFiles).Distinct()) {
  // ...
}
```[Source/DafnyCore/DooFile.cs:181-195](), `[Source/DafnyDriver/Legacy/SynchronousCliCompilation.cs:126-128]()`

For instance, translating a producer module and consuming it in a separate client app involves generating a translation record (`.dtr`) and passing it to the consumer compilation step:

```bash
dafny translate cs --output=Producer --library=producer.dfy consumer.dfy --translation-record=producer.dtr
```
*Sources: `[Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/separate-compilation/usesTimesTwo.dfy:5-8]()`*

### Diagram: Separate Compilation Workflow

```mermaid
graph TD
  ProducerSource["timesTwo.dfy"] -->|Verify & Translate| LibraryBackend["LibraryBackend"]
  LibraryBackend --> DooFile["Producer .doo / .dtr"]
  DooFile --> ConsumerSource["usesTimesTwo.dfy"]
  ConsumerSource -->|Translate with --library| ConsumerBackend["ExecutableBackend"]
  ConsumerBackend --> Executable["Executable App"]

  sub-CodeEntity["Code Entity Space"]
  classDef default font-family:monospace;
  class LibraryBackend,DooFile,ConsumerBackend default;
end
```
*Sources: `[Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/separate-compilation/usesTimesTwo.dfy:5-8]()`, `[Source/DafnyCore/Backends/Library/LibraryBackend.cs:12-107]()`*

---

## 3. Project Files and Configuration

Dafny projects are configured using TOML-based project files (`dfyconfig.toml`). Project files allow grouping source files, specifying libraries, and setting compiler/verifier flags.

Project file discovery and validation are handled within `DafnyNewCli`:

```csharp
ProcessOption(context, DafnyProject.FindProjectOption, dafnyOptions);
var firstFile = dafnyOptions.CliRootSourceUris.FirstOrDefault();
if (dafnyOptions.DafnyProject == null && dafnyOptions.Get(DafnyProject.FindProjectOption) && firstFile != null) {
  var opener = new ProjectFileOpener(OnDiskFileSystem.Instance, Token.Cli);
  var project = await opener.TryFindProject(firstFile);
  if (project != null) {
    await project.Validate(dafnyOptions.OutputWriter, AllOptions);
  }
  dafnyOptions.DafnyProject = project;
}
```[Source/DafnyDriver/DafnyNewCli.cs:108-117]()

The project loader reads input files and validates properties against the global option registry. Invalid properties or incorrect types in `dfyconfig.toml` trigger preprocessing errors.

*Sources: `[Source/DafnyDriver/DafnyNewCli.cs:108-117]()`, `[Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/projectFile/projectFile.dfy:1-62]()`*

---

## 4. `AutoExtern` Interop Generation

`AutoExtern` is a specialized command-line tool that parses C# code via Roslyn (`Microsoft.CodeAnalysis`) and automatically generates equivalent Dafny traits and class declarations. This facilitates interoperation between Dafny and existing C# codebases (such as exposing internal AST representations).

The tool requires a C# project file, a root namespace, a template `.dfy` file containing the `{{{AutoExtern}}}` placeholder, and source `.cs` files.

```csharp
// Example template structure
module {:compile false} {:extern "NS"} NSModel {
  import System

  {{{AutoExtern}}}
}
```
*Sources: `[Source/AutoExtern/README.md:1-110]`, `[Source/AutoExtern/AutoExtern.csproj:1-31]()`*

---

# Page: Language Server

# Language Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyLanguageServer.Test/Unit/TextDocumentLoaderTest.cs](Source/DafnyLanguageServer.Test/Unit/TextDocumentLoaderTest.cs)
- [Source/DafnyLanguageServer/Handlers/DafnyCompletionHandler.cs](Source/DafnyLanguageServer/Handlers/DafnyCompletionHandler.cs)
- [Source/DafnyLanguageServer/Handlers/DafnyTextDocumentHandler.cs](Source/DafnyLanguageServer/Handlers/DafnyTextDocumentHandler.cs)
- [Source/DafnyLanguageServer/Language/LanguageServerExtensions.cs](Source/DafnyLanguageServer/Language/LanguageServerExtensions.cs)
- [Source/DafnyLanguageServer/Workspace/IdeState.cs](Source/DafnyLanguageServer/Workspace/IdeState.cs)
- [Source/DafnyLanguageServer/Workspace/IdeStateObserver.cs](Source/DafnyLanguageServer/Workspace/IdeStateObserver.cs)
- [Source/DafnyLanguageServer/Workspace/LanguageServerExtensions.cs](Source/DafnyLanguageServer/Workspace/LanguageServerExtensions.cs)
- [Source/DafnyLanguageServer/Workspace/ProjectManager.cs](Source/DafnyLanguageServer/Workspace/ProjectManager.cs)

</details>



This page provides a high-level overview of the Dafny Language Server (`dafny server`), which implements the Language Server Protocol (LSP) to deliver real-time IDE integration for editors such as VS Code and Helix. For deep technical details, refer to the child pages linked below.

For information about command-line options, see [Command-Line Interface](#1.4). For details on the underlying verification engine, see [Verification System](#2).

## Overview and Architecture

The Dafny Language Server runs as a separate background process, communicating with the editor client via JSON-RPC over standard input/output (`stdio`). It coordinates document synchronization, parsing, resolution, incremental verification, and real-time feedback.

```mermaid
graph TB
    subgraph "Editor Client"
        Editor["Editor (VS Code, Helix)"]
    end
    
    subgraph "Language Server Process"
        Handler["DafnyTextDocumentHandler<br/>(Handlers/DafnyTextDocumentHandler.cs)"]
        ProjMgr["ProjectManager<br/>(Workspace/ProjectManager.cs)"]
        Observer["IdeStateObserver<br/>(Workspace/IdeStateObserver.cs)"]
    end
    
    subgraph "Compilation & State"
        Comp["Compilation<br/>(DafnyCore/Pipeline/Compilation.cs)"]
        State["IdeState<br/>(Workspace/IdeState.cs)"]
    end
    
    Editor -->|"LSP Requests/Events"| Handler
    Handler -->|"Manages"| ProjMgr
    ProjMgr -->|"Creates"| Comp
    Comp -->|"Emits Updates"| State
    State -->|"Observed by"| Observer
    Observer -->|"LSP Notifications"| Editor
```

**Diagram: Language Server Component Interaction**

**Sources:** [Source/DafnyLanguageServer/Handlers/DafnyTextDocumentHandler.cs:33-113](), [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:36-126](), [Source/DafnyLanguageServer/Workspace/IdeState.cs:32-47](), [Source/DafnyLanguageServer/Workspace/IdeStateObserver.cs:15-69]()

---

## 4.1 LSP Implementation

The language server registers handlers using OmniSharp's LSP framework (`LanguageServerExtensions.cs`) to process standard client requests such as text synchronization, document open/change/close events (`DafnyTextDocumentHandler`), code completion (`DafnyCompletionHandler`), hover information, and find-definitions.

For details on individual LSP handlers, diagnostics, code actions, formatting, and extension points, see [LSP Implementation](#4.1).

**Sources:** [Source/DafnyLanguageServer/Handlers/DafnyTextDocumentHandler.cs:33-113](), [Source/DafnyLanguageServer/Handlers/DafnyCompletionHandler.cs:18-56](), [Source/DafnyLanguageServer/Workspace/LanguageServerExtensions.cs:12-57]()

---

## 4.2 Project Management

The `ProjectManager` class tracks the active document versions and project options (such as those configured in `dfyconfig.toml`). When edits occur, the `Migrator` component updates the immutable `IdeState` structure, carrying over valid symbol tables and verification results to maintain responsiveness during active typing.

For details on project files, incremental compilation, caching, and state migration, see [Project Management](#4.2).

**Sources:** [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:36-163](), [Source/DafnyLanguageServer/Workspace/IdeState.cs:32-106]()

---

## 4.3 Verification Feedback

As background compilation and verification tasks finish, verification statuses and diagnostics flow into `IdeState`. The language server translates these results into editor-friendly feedback, including real-time squiggles, status notifications, gutter icons, and hierarchical verification trees.

For details on how verification status reaches IDEs, gutter icons, and real-time diagnostics, see [Verification Feedback](#4.3).

**Sources:** [Source/DafnyLanguageServer/Workspace/IdeState.cs:18-51](), [Source/DafnyLanguageServer/Workspace/IdeStateObserver.cs:51-61]()

---

## 4.4 Legacy Server

Earlier versions of Dafny used a custom JSON-RPC/plaintext protocol via the legacy `DafnyServer` executable. This component has been deprecated and superseded by the modern LSP-compliant language server architecture.

For details on the legacy protocol and migration considerations, see [Legacy Server](#4.4).

**Sources:** [Source/DafnyLanguageServer/LanguageServer.cs:1-100]()

---

# Page: LSP Implementation

# LSP Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore.Test/GeneratedDafnyTest.cs](Source/DafnyCore.Test/GeneratedDafnyTest.cs)
- [Source/DafnyCore.Test/GeneratedFromDafny/DefsCoverage.cs](Source/DafnyCore.Test/GeneratedFromDafny/DefsCoverage.cs)
- [Source/DafnyCore/AST/Grammar/Printer/Printer.cs](Source/DafnyCore/AST/Grammar/Printer/Printer.cs)
- [Source/DafnyCore/AST/Statements/SkeletonStatement.cs](Source/DafnyCore/AST/Statements/SkeletonStatement.cs)
- [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-definitions-coverage.dfy](Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-definitions-coverage.dfy)
- [Source/DafnyCore/Generic/NodeExtensions.cs](Source/DafnyCore/Generic/NodeExtensions.cs)
- [Source/DafnyLanguageServer.Test/CodeActions/CodeActionsTest.cs](Source/DafnyLanguageServer.Test/CodeActions/CodeActionsTest.cs)
- [Source/DafnyLanguageServer.Test/Completion/DotCompletionTest.cs](Source/DafnyLanguageServer.Test/Completion/DotCompletionTest.cs)
- [Source/DafnyLanguageServer.Test/Formatting/FormattingTest.cs](Source/DafnyLanguageServer.Test/Formatting/FormattingTest.cs)
- [Source/DafnyLanguageServer.Test/Formatting/TestFiles/empty.dfy](Source/DafnyLanguageServer.Test/Formatting/TestFiles/empty.dfy)
- [Source/DafnyLanguageServer.Test/Lookup/DocumentSymbolTest.cs](Source/DafnyLanguageServer.Test/Lookup/DocumentSymbolTest.cs)
- [Source/DafnyLanguageServer.Test/Lookup/HoverTest.cs](Source/DafnyLanguageServer.Test/Lookup/HoverTest.cs)
- [Source/DafnyLanguageServer.Test/Lookup/HoverVerificationTest.cs](Source/DafnyLanguageServer.Test/Lookup/HoverVerificationTest.cs)
- [Source/DafnyLanguageServer.Test/Synchronization/DeclarationLocationMigrationTest.cs](Source/DafnyLanguageServer.Test/Synchronization/DeclarationLocationMigrationTest.cs)
- [Source/DafnyLanguageServer.Test/Synchronization/GhostDiagnosticsTest.cs](Source/DafnyLanguageServer.Test/Synchronization/GhostDiagnosticsTest.cs)
- [Source/DafnyLanguageServer.Test/Synchronization/LookupMigrationTest.cs](Source/DafnyLanguageServer.Test/Synchronization/LookupMigrationTest.cs)
- [Source/DafnyLanguageServer.Test/Synchronization/OpenDocumentTest.cs](Source/DafnyLanguageServer.Test/Synchronization/OpenDocumentTest.cs)
- [Source/DafnyLanguageServer.Test/Synchronization/SaveDocumentTest.cs](Source/DafnyLanguageServer.Test/Synchronization/SaveDocumentTest.cs)
- [Source/DafnyLanguageServer.Test/Synchronization/SymbolMigrationTest.cs](Source/DafnyLanguageServer.Test/Synchronization/SymbolMigrationTest.cs)
- [Source/DafnyLanguageServer.Test/Unit/DafnyHoverHandlerTest.cs](Source/DafnyLanguageServer.Test/Unit/DafnyHoverHandlerTest.cs)
- [Source/DafnyLanguageServer.Test/Util/DocumentEdits.cs](Source/DafnyLanguageServer.Test/Util/DocumentEdits.cs)
- [Source/DafnyLanguageServer.Test/Various/PluginsCodeActionTest.cs](Source/DafnyLanguageServer.Test/Various/PluginsCodeActionTest.cs)
- [Source/DafnyLanguageServer.Test/Various/PluginsHandlerTest.cs](Source/DafnyLanguageServer.Test/Various/PluginsHandlerTest.cs)
- [Source/DafnyLanguageServer.Test/Various/PluginsTestBase.cs](Source/DafnyLanguageServer.Test/Various/PluginsTestBase.cs)
- [Source/DafnyLanguageServer.Test/_plugins/PluginsDafnyCodeActionTest.cs](Source/DafnyLanguageServer.Test/_plugins/PluginsDafnyCodeActionTest.cs)
- [Source/DafnyLanguageServer.Test/_plugins/PluginsHandlerTest.cs](Source/DafnyLanguageServer.Test/_plugins/PluginsHandlerTest.cs)
- [Source/DafnyLanguageServer.Test/_plugins/PluginsTest.cs](Source/DafnyLanguageServer.Test/_plugins/PluginsTest.cs)
- [Source/DafnyLanguageServer.Test/_plugins/PluginsTestVerification.cs](Source/DafnyLanguageServer.Test/_plugins/PluginsTestVerification.cs)
- [Source/DafnyLanguageServer/Handlers/DafnyCodeActionHandler.cs](Source/DafnyLanguageServer/Handlers/DafnyCodeActionHandler.cs)
- [Source/DafnyLanguageServer/Handlers/DafnyDocumentSymbolHandler.cs](Source/DafnyLanguageServer/Handlers/DafnyDocumentSymbolHandler.cs)
- [Source/DafnyLanguageServer/Handlers/DafnyHoverHandler.cs](Source/DafnyLanguageServer/Handlers/DafnyHoverHandler.cs)
- [Source/DafnyLanguageServer/Handlers/DafnyReferencesHandler.cs](Source/DafnyLanguageServer/Handlers/DafnyReferencesHandler.cs)
- [Source/DafnyLanguageServer/Handlers/DafnyRenameHandler.cs](Source/DafnyLanguageServer/Handlers/DafnyRenameHandler.cs)
- [Source/DafnyLanguageServer/Handlers/DafnySignatureHelpHandler.cs](Source/DafnyLanguageServer/Handlers/DafnySignatureHelpHandler.cs)
- [Source/DafnyLanguageServer/Handlers/LanguageServerExtensions.cs](Source/DafnyLanguageServer/Handlers/LanguageServerExtensions.cs)
- [Source/DafnyLanguageServer/Language/ErrorMessageDafnyCodeActionProvider.cs](Source/DafnyLanguageServer/Language/ErrorMessageDafnyCodeActionProvider.cs)
- [Source/DafnyLanguageServer/Language/ImplicitFailingAssertionCodeActionProvider.cs](Source/DafnyLanguageServer/Language/ImplicitFailingAssertionCodeActionProvider.cs)
- [Source/DafnyLanguageServer/Language/Symbols/ClassSymbol.cs](Source/DafnyLanguageServer/Language/Symbols/ClassSymbol.cs)
- [Source/DafnyLanguageServer/Language/Symbols/DafnyLangTypeResolver.cs](Source/DafnyLanguageServer/Language/Symbols/DafnyLangTypeResolver.cs)
- [Source/DafnyLanguageServer/Language/Symbols/DataTypeSymbol.cs](Source/DafnyLanguageServer/Language/Symbols/DataTypeSymbol.cs)
- [Source/DafnyLanguageServer/Language/Symbols/FieldSymbol.cs](Source/DafnyLanguageServer/Language/Symbols/FieldSymbol.cs)
- [Source/DafnyLanguageServer/Language/Symbols/FunctionSymbol.cs](Source/DafnyLanguageServer/Language/Symbols/FunctionSymbol.cs)
- [Source/DafnyLanguageServer/Language/Symbols/ISymbolVisitor.cs](Source/DafnyLanguageServer/Language/Symbols/ISymbolVisitor.cs)
- [Source/DafnyLanguageServer/Language/Symbols/MemberSymbol.cs](Source/DafnyLanguageServer/Language/Symbols/MemberSymbol.cs)
- [Source/DafnyLanguageServer/Language/Symbols/MethodSymbol.cs](Source/DafnyLanguageServer/Language/Symbols/MethodSymbol.cs)
- [Source/DafnyLanguageServer/Language/Symbols/TypeWithMembersSymbolBase.cs](Source/DafnyLanguageServer/Language/Symbols/TypeWithMembersSymbolBase.cs)
- [Source/DafnyLanguageServer/Plugins/DafnyCodeAction.cs](Source/DafnyLanguageServer/Plugins/DafnyCodeAction.cs)
- [Source/DafnyLanguageServer/Plugins/DafnyCodeActionProvider.cs](Source/DafnyLanguageServer/Plugins/DafnyCodeActionProvider.cs)
- [Source/DafnyLanguageServer/Plugins/IDafnyCodeActionInput.cs](Source/DafnyLanguageServer/Plugins/IDafnyCodeActionInput.cs)
- [Source/DafnyLanguageServer/Plugins/PluginConfiguration.cs](Source/DafnyLanguageServer/Plugins/PluginConfiguration.cs)
- [Source/DafnyLanguageServer/Workspace/SymbolTable.cs](Source/DafnyLanguageServer/Workspace/SymbolTable.cs)
- [Source/DafnyPipeline.Test/_plugins/rewriterAllowingVerification.cs](Source/DafnyPipeline.Test/_plugins/rewriterAllowingVerification.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/nomaybeplacebos.check](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/nomaybeplacebos.check)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/nomaybeplacebos.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/nomaybeplacebos.dfy)

</details>



The Dafny Language Server implements the Language Server Protocol (LSP), providing IDE features such as diagnostics, hover information, code navigation, symbol listings, code actions, formatting, and plugin extension points. The implementation resides in `[Source/DafnyLanguageServer]()` and relies on the OmniSharp LSP library (`[Source/DafnyLanguageServer/DafnyLanguageServer.csproj]()`).

## LSP Architecture and Handler Registration

The language server registers all protocol handlers via the `LanguageServerExtensions.WithDafnyHandlers` extension method (`[Source/DafnyLanguageServer/Handlers/LanguageServerExtensions.cs:16-36]`). Each handler maps specific LSP requests or notifications to internal services such as `ProjectManager` and `IdeState`.

```mermaid
flowchart TB
    subgraph "Natural Language & Client Requests"
        Client["LSP Client"]
    end
    
    subgraph "Code Entity Space — Handlers"
        Server["LanguageServer"]
        Hover["DafnyHoverHandler"]
        Symbols["DafnyDocumentSymbolHandler"]
        CodeActions["DafnyCodeActionHandler"]
        Def["DafnyDefinitionHandler"]
        Ref["DafnyReferencesHandler"]
    end
    
    subgraph "Core Workspace"
        ProjectDB["ProjectManagerDatabase"]
        ProjectMgr["ProjectManager"]
        IdeState["IdeState"]
    end
    
    Client <-->|"JSON-RPC LSP"| Server
    Server --> Hover
    Server --> Symbols
    Server --> CodeActions
    Server --> Def
    Server --> Ref
    
    Hover --> ProjectDB
    Symbols --> ProjectDB
    CodeActions --> ProjectDB
    ProjectDB --> ProjectMgr
    ProjectMgr --> IdeState
```

Sources: `[Source/DafnyLanguageServer/Handlers/LanguageServerExtensions.cs:16-36]`, `[Source/DafnyLanguageServer/DafnyLanguageServer.csproj]()`

## Hover Implementation (`DafnyHoverHandler`)

The `DafnyHoverHandler` class (`[Source/DafnyLanguageServer/Handlers/DafnyHoverHandler.cs:17-64]`) processes `textDocument/hover` requests (`[Source/DafnyLanguageServer.Test/Lookup/HoverTest.cs:27-35]()`). 

### Data Flow and Hover Content Resolution
When a hover request arrives:
1. `DafnyHoverHandler.Handle` queries the resolved document via `IProjectDatabase.GetResolvedDocumentAsyncInternal` (`[Source/DafnyLanguageServer/Handlers/DafnyHoverHandler.cs:37-39]()`).
2. If parsing failed, it returns a standard error message (`[Source/DafnyLanguageServer/Handlers/DafnyHoverHandler.cs:44-51]()`).
3. It retrieves diagnostic and verification hover content via `GetDiagnosticsHover` (`[Source/DafnyLanguageServer/Handlers/DafnyHoverHandler.cs:53]`, `[Source/DafnyLanguageServer/Handlers/DafnyHoverHandler.cs:84-96]()`).
4. It extracts static symbol hover content via `GetStaticHoverContent` (`[Source/DafnyLanguageServer/Handlers/DafnyHoverHandler.cs:54]`, `[Source/DafnyLanguageServer/Handlers/DafnyHoverHandler.cs:66-74]()`), using `IdeState.SymbolTable.GetDeclarationNode` (`[Source/DafnyLanguageServer/Handlers/DafnyHoverHandler.cs:67]()`).
5. Verification performance metrics and assertion batch information are formatted into Markdown (`[Source/DafnyLanguageServer/Handlers/DafnyHoverHandler.cs:98-155]()`).

```mermaid
flowchart LR
    Request["HoverParams"] --> Handle["DafnyHoverHandler.Handle"]
    Handle --> GetResolved["projects.GetResolvedDocumentAsyncInternal"]
    GetResolved --> DiagHover["GetDiagnosticsHover"]
    GetResolved --> StaticHover["GetStaticHoverContent"]
    DiagHover --> Combine["Combine Markdown Content"]
    StaticHover --> Combine
    Combine --> Response["Hover Response"]
```

Sources: `[Source/DafnyLanguageServer/Handlers/DafnyHoverHandler.cs:17-155]`, `[Source/DafnyLanguageServer.Test/Lookup/HoverTest.cs:27-35]()`

## Document Symbols (`DafnyDocumentSymbolHandler`)

The `DafnyDocumentSymbolHandler` class (`[Source/DafnyLanguageServer/Handlers/DafnyDocumentSymbolHandler.cs:19-30]`) handles `textDocument/documentSymbol` requests to construct a hierarchical outline of declarations in a Dafny file.

### Symbol Extraction Flow
1. `DafnyDocumentSymbolHandler.Handle` retrieves the parsed document state from `IProjectDatabase.GetParsedDocumentNormalizeUri` (`[Source/DafnyLanguageServer/Handlers/DafnyDocumentSymbolHandler.cs:38-39]()`).
2. It queries nodes matching the requested file URI implementing `ISymbol` (`[Source/DafnyLanguageServer/Handlers/DafnyDocumentSymbolHandler.cs:45]()`).
3. `FromSymbol` recursively visits child symbols implementing `IHasSymbolChildren` (`[Source/DafnyLanguageServer/Handlers/DafnyDocumentSymbolHandler.cs:49-57]()`), extracting docstrings (`[Source/DafnyLanguageServer/Handlers/DafnyDocumentSymbolHandler.cs:50]()`), selection ranges (`[Source/DafnyLanguageServer/Handlers/DafnyDocumentSymbolHandler.cs:74]()`), and symbol kinds (`[Source/DafnyLanguageServer/Handlers/DafnyDocumentSymbolHandler.cs:73]()`).

Sources: `[Source/DafnyLanguageServer/Handlers/DafnyDocumentSymbolHandler.cs:19-87]`, `[Source/DafnyLanguageServer.Test/Lookup/DocumentSymbolTest.cs:13-21]()`

## Code Actions and Quick Fixes (`DafnyCodeActionHandler`)

The `DafnyCodeActionHandler` class (`[Source/DafnyLanguageServer/Handlers/DafnyCodeActionHandler.cs:20-29]`) processes `textDocument/codeAction` requests and resolve requests.

```mermaid
flowchart TB
    subgraph "Code Entity Space — Code Action Pipeline"
        Req["CodeActionParams"] --> CodeActionHandler["DafnyCodeActionHandler.Handle"]
        CodeActionHandler --> GetProviders["GetDafnyCodeActionProviders"]
        GetProviders --> PostCond["PostConditionAssertDafnyCodeActionProvider"]
        GetProviders --> ErrMsg["ErrorMessageDafnyCodeActionProvider"]
        GetProviders --> ImplicitFail["ImplicitFailingAssertionCodeActionProvider"]
        GetProviders --> Plugins["Plugin Providers"]
        PostCond --> Fixes["DafnyCodeActionWithId[]"]
        ErrMsg --> Fixes
        ImplicitFail --> Fixes
        Plugins --> Fixes
        Fixes --> Response["CommandOrCodeActionContainer"]
    end
```

Sources: `[Source/DafnyLanguageServer/Handlers/DafnyCodeActionHandler.cs:20-99]`, `[Source/DafnyLanguageServer/Plugins/DafnyCodeActionProvider.cs:26-49]()`

### Providers and Statement Insertion
- `DiagnosticDafnyCodeActionProvider` (`[Source/DafnyLanguageServer/Plugins/DafnyCodeActionProvider.cs:55-118]()`) serves as a base class for diagnostics-driven code actions.
- `ImplicitFailingAssertionCodeActionProvider` (`[Source/DafnyLanguageServer/Language/ImplicitFailingAssertionCodeActionProvider.cs:15-61]()`) inspects verification trees (`VerificationTree`) for failed or inconclusive assertions and proposes explicit assertions, `calc` statements, or `forall` statements via `StatementInsertingCodeAction` (`[Source/DafnyLanguageServer/Language/ImplicitFailingAssertionCodeActionProvider.cs:79-140]()`).
- `DafnyCodeActionHandler.Handle(CodeAction request, ...)` resolves selected code actions into concrete workspace edits (`[Source/DafnyLanguageServer/Handlers/DafnyCodeActionHandler.cs:101-134]()`).

Sources: `[Source/DafnyLanguageServer/Handlers/DafnyCodeActionHandler.cs:20-146]`, `[Source/DafnyLanguageServer/Language/ImplicitFailingAssertionCodeActionProvider.cs:15-140]`, `[Source/DafnyLanguageServer/Plugins/DafnyCodeActionProvider.cs:26-118]()`

## Additional LSP Handlers

The language server implements several other protocol handlers registered in `LanguageServerExtensions.WithDafnyHandlers` (`[Source/DafnyLanguageServer/Handlers/LanguageServerExtensions.cs:16-36]()`):

- **Definition Handler (`DafnyDefinitionHandler`)**: Resolves symbol definitions (`textDocument/definition`).
- **References Handler (`DafnyReferencesHandler`)**: Finds references across files (`textDocument/references`).
- **Rename Handler (`DafnyRenameHandler`)**: Supports refactoring and symbol renaming (`textDocument/rename`).
- **Completion Handler (`DafnyCompletionHandler`)**: Provides auto-completion items (`textDocument/completion`).
- **Signature Help Handler (`DafnySignatureHelpHandler`)**: Displays method and function signatures (`textDocument/signatureHelp`).
- **Counterexample Handler (`DafnyCounterExampleHandler`)**: Extracts SMT model counterexamples for failed proofs.
- **Formatting Handler (`DafnyFormattingHandler`)**: Formats documents or selections (`textDocument/formatting`).
- **Verification Handler (`VerificationHandler`)**: Handles custom requests like `dafny/textDocument/verifySymbol` to trigger targeted verification (`[Source/DafnyLanguageServer/Handlers/LanguageServerExtensions.cs:33]()`).

Sources: `[Source/DafnyLanguageServer/Handlers/LanguageServerExtensions.cs:16-36]()`

---

# Page: Project Management

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore.Test/DafnyProjectTest.cs](Source/DafnyCore.Test/DafnyProjectTest.cs)
- [Source/DafnyCore/DafnyMain.cs](Source/DafnyCore/DafnyMain.cs)
- [Source/DafnyCore/Generic/TomlUtil.cs](Source/DafnyCore/Generic/TomlUtil.cs)
- [Source/DafnyCore/Options/DafnyProject.cs](Source/DafnyCore/Options/DafnyProject.cs)
- [Source/DafnyLanguageServer.Test/DafnyLanguageServer.Test.csproj](Source/DafnyLanguageServer.Test/DafnyLanguageServer.Test.csproj)
- [Source/DafnyLanguageServer.Test/DafnyLanguageServerTestBase.cs](Source/DafnyLanguageServer.Test/DafnyLanguageServerTestBase.cs)
- [Source/DafnyLanguageServer.Test/Diagnostics/ProjectFileDiagnosticsTest.cs](Source/DafnyLanguageServer.Test/Diagnostics/ProjectFileDiagnosticsTest.cs)
- [Source/DafnyLanguageServer.Test/Lookup/GoToDefinitionTest.cs](Source/DafnyLanguageServer.Test/Lookup/GoToDefinitionTest.cs)
- [Source/DafnyLanguageServer.Test/ProjectFiles/CompetingProjectFilesTest.cs](Source/DafnyLanguageServer.Test/ProjectFiles/CompetingProjectFilesTest.cs)
- [Source/DafnyLanguageServer.Test/ProjectFiles/MultipleFilesProjectTest.cs](Source/DafnyLanguageServer.Test/ProjectFiles/MultipleFilesProjectTest.cs)
- [Source/DafnyLanguageServer.Test/ProjectFiles/ProjectFilesTest.cs](Source/DafnyLanguageServer.Test/ProjectFiles/ProjectFilesTest.cs)
- [Source/DafnyLanguageServer.Test/Refactoring/RenameTest.cs](Source/DafnyLanguageServer.Test/Refactoring/RenameTest.cs)
- [Source/DafnyLanguageServer.Test/Synchronization/TestFiles/A.dfy](Source/DafnyLanguageServer.Test/Synchronization/TestFiles/A.dfy)
- [Source/DafnyLanguageServer.Test/Synchronization/TestFiles/B.dfy](Source/DafnyLanguageServer.Test/Synchronization/TestFiles/B.dfy)
- [Source/DafnyLanguageServer.Test/Unit/TextDocumentLoaderTest.cs](Source/DafnyLanguageServer.Test/Unit/TextDocumentLoaderTest.cs)
- [Source/DafnyLanguageServer.Test/Various/StandardLibraryTest.cs](Source/DafnyLanguageServer.Test/Various/StandardLibraryTest.cs)
- [Source/DafnyLanguageServer/Caching/PruneIfNotUsedSinceLastPruneCache.cs](Source/DafnyLanguageServer/Caching/PruneIfNotUsedSinceLastPruneCache.cs)
- [Source/DafnyLanguageServer/Handlers/DafnyCompletionHandler.cs](Source/DafnyLanguageServer/Handlers/DafnyCompletionHandler.cs)
- [Source/DafnyLanguageServer/Handlers/DafnyTextDocumentHandler.cs](Source/DafnyLanguageServer/Handlers/DafnyTextDocumentHandler.cs)
- [Source/DafnyLanguageServer/Language/CacheExtensions.cs](Source/DafnyLanguageServer/Language/CacheExtensions.cs)
- [Source/DafnyLanguageServer/Language/CachingParser.cs](Source/DafnyLanguageServer/Language/CachingParser.cs)
- [Source/DafnyLanguageServer/Language/CachingResolver.cs](Source/DafnyLanguageServer/Language/CachingResolver.cs)
- [Source/DafnyLanguageServer/Language/DafnyLangParser.cs](Source/DafnyLanguageServer/Language/DafnyLangParser.cs)
- [Source/DafnyLanguageServer/Language/LanguageServerExtensions.cs](Source/DafnyLanguageServer/Language/LanguageServerExtensions.cs)
- [Source/DafnyLanguageServer/Language/Symbols/DafnyLangSymbolResolver.cs](Source/DafnyLanguageServer/Language/Symbols/DafnyLangSymbolResolver.cs)
- [Source/DafnyLanguageServer/Language/Symbols/SymbolTableFactory.cs](Source/DafnyLanguageServer/Language/Symbols/SymbolTableFactory.cs)
- [Source/DafnyLanguageServer/Workspace/IdeState.cs](Source/DafnyLanguageServer/Workspace/IdeState.cs)
- [Source/DafnyLanguageServer/Workspace/IdeStateObserver.cs](Source/DafnyLanguageServer/Workspace/IdeStateObserver.cs)
- [Source/DafnyLanguageServer/Workspace/LanguageServerExtensions.cs](Source/DafnyLanguageServer/Workspace/LanguageServerExtensions.cs)
- [Source/DafnyLanguageServer/Workspace/ProjectManager.cs](Source/DafnyLanguageServer/Workspace/ProjectManager.cs)
- [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs](Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs)
- [Source/DafnyLanguageServer/Workspace/SymbolGuesser.cs](Source/DafnyLanguageServer/Workspace/SymbolGuesser.cs)
- [Source/DafnyPipeline.Test/RelativePaths.cs](Source/DafnyPipeline.Test/RelativePaths.cs)
- [docs/dev/news/6476.fix](docs/dev/news/6476.fix)

</details>



## Purpose and Scope

This document describes the **ProjectManager**, **ProjectManagerDatabase**, **DafnyProject**, and **IdeState** systems in the Dafny Language Server. These components handle project discovery, incremental compilation, document state management, workspace-level caching, and verification scheduling for Dafny projects and documents. The project management subsystem coordinates between user edits, project configuration files (`dfyconfig.toml`), document parsing, and IDE notifications.

For information about the Language Server Protocol implementation and client communication, see [LSP Implementation](#4.1). For details about how verification feedback is communicated to IDEs, see [Verification Feedback](#4.3).

Sources: [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:32-36](), [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs:15-18](), [Source/DafnyCore/Options/DafnyProject.cs:18-28]()

## Overview

The workspace architecture is anchored by the `ProjectManagerDatabase` [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs:18](), which maintains collections of `ProjectManager` [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:36]() instances mapped to both project files and individual source files. Each `ProjectManager` coordinates a single `DafnyProject` [Source/DafnyCore/Options/DafnyProject.cs:18]() instance, managing change lifecycles, compiling code via `Compilation` [Source/DafnyCore/Pipeline/Compilation.cs:35](), and tracking `IdeState` [Source/DafnyLanguageServer/Workspace/IdeState.cs:32]() across document versions.

**Key Design Goals:**
- **Project-Aware Isolation**: Group files belonging to the same `dfyconfig.toml` project [Source/DafnyCore/Options/DafnyProject.cs:26-28]().
- **Incremental Updates**: Minimize recomputation when documents change.
- **State Preservation**: Maintain verification results across edits via state migration.
- **Responsive UI**: Provide quick feedback to the IDE with configurable update throttling.

Sources: [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:32-53](), [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs:18-46](), [Source/DafnyCore/Options/DafnyProject.cs:18-44]()

## Core Components and Architecture

### Code-to-System Mapping Architecture

The following diagram maps the natural language concepts of project management to their exact C# classes and interfaces within the codebase.

```mermaid
graph TD
    PMD["ProjectManagerDatabase<br/><i>Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs</i>"]
    PM["ProjectManager<br/><i>Source/DafnyLanguageServer/Workspace/ProjectManager.cs</i>"]
    Proj["DafnyProject<br/><i>Source/DafnyCore/Options/DafnyProject.cs</i>"]
    Comp["Compilation<br/><i>Source/DafnyCore/Pipeline/Compilation.cs</i>"]
    Parser["DafnyLangParser<br/><i>Source/DafnyLanguageServer/Language/DafnyLangParser.cs</i>"]
    State["IdeState<br/><i>Source/DafnyLanguageServer/Workspace/IdeState.cs</i>"]
    Mig["IMigrator / Migrator<br/><i>Source/DafnyLanguageServer/Workspace/ChangeProcessors/Migrator.cs</i>"]

    PMD -->|"creates / manages"| PM
    PM -->|"manages"| Proj
    PM -->|"instantiates"| Comp
    PM -->|"parses via"| Parser
    Comp -->|"produces"| State
    PM -->|"uses for edits"| Mig
```
Sources: [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs:18-46](), [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:36-126](), [Source/DafnyCore/Options/DafnyProject.cs:18-44]()

### ProjectManagerDatabase

**ProjectManagerDatabase** [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs:18]() implements `IProjectDatabase` and serves as the entry point for workspace document operations (`OpenDocument`, `UpdateDocument`, `SaveDocument`, `CloseDocument`).

```mermaid
graph LR
    Client["LSP Client"] -->|Open/Update/Close| PMD["ProjectManagerDatabase"]
    PMD -->|Lookup by Source| BySource["managersBySourceFile"]
    PMD -->|Lookup by Project| ByProj["managersByProject"]
    PMD -->|Open dfyconfig.toml| ProjOpener["CachingProjectFileOpener"]
    BySource --> PM["ProjectManager"]
    ByProj --> PM
```

**Key Responsibilities:**
- Tracks project boundaries by locating closest `dfyconfig.toml` configuration files via `CachingProjectFileOpener` [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs:45]().
- Handles cross-project file migrations when a file is reassigned to a different project or when a new project file is introduced [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs:148-168]().
- Manages background thread scheduling with custom stack sizes (`CustomStackSizePoolTaskScheduler`) to prevent stack overflows during deep recursive verification [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs:44]().

Sources: [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs:18-125](), [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs:130-169]()

### ProjectManager

**ProjectManager** [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:36]() coordinates operations on a single project:
- Manages a single `DafnyProject` instance [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:56]().
- Creates and disposes `Compilation` instances when documents change [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:144-145]().
- Maintains the current `IdeState` [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:89]().
- Subscribes to compilation updates and applies throttling using `UpdateThrottling` options [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:151-155]().

Sources: [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:36-126]()

### DafnyProject and Project Files

**DafnyProject** [Source/DafnyCore/Options/DafnyProject.cs:18]() models the project configuration loaded from `dfyconfig.toml` (or implied by CLI arguments).

**Key Properties & Methods:**
- `Uri`: The location of the project file [Source/DafnyCore/Options/DafnyProject.cs:34]().
- `Base`: Supports project inheritance by referencing a parent project file [Source/DafnyCore/Options/DafnyProject.cs:36]().
- `Includes` / `Excludes`: Glob patterns (`**/*.dfy`) determining which source files belong to the project [Source/DafnyCore/Options/DafnyProject.cs:38-39]().
- `Open(...)`: Static asynchronous loader utilizing `Tomlyn` to parse TOML configuration models [Source/DafnyCore/Options/DafnyProject.cs:60-68]().

Sources: [Source/DafnyCore/Options/DafnyProject.cs:18-100]()

### IdeState

**IdeState** [Source/DafnyLanguageServer/Workspace/IdeState.cs:32]() is an immutable record containing all diagnostic, verification, and symbol table state for the IDE:

```csharp
public record IdeState(
  ISet<Uri> OwnedUris,
  IReadOnlyDictionary<Uri, int> VersionedFiles,
  CompilationInput Input,
  CompilationStatus Status,
  Node Program,
  ImmutableList<FileDiagnostic> PreviousFastDiagnostics,
  ImmutableList<FileDiagnostic> CurrentFastDiagnostics,
  Node? ResolvedProgram,
  SymbolTable SymbolTable,
  LegacySignatureAndCompletionTable SignatureAndCompletionTable,
  ImmutableDictionary<Uri, ImmutableDictionary<Range, IdeCanVerifyState>> CanVerifyStates,
  IReadOnlyList<Counterexample> Counterexamples,
  IReadOnlyDictionary<Uri, IReadOnlyList<Range>> GhostRanges,
  ImmutableDictionary<Uri, DocumentVerificationTree> VerificationTrees
)
```

Sources: [Source/DafnyLanguageServer/Workspace/IdeState.cs:32-47]()

## Document Update and Compilation Flow

When a user edits a document in the IDE, the change flows through the database down to the active compilation pipeline.

```mermaid
sequenceDiagram
    participant Client as LSP Client
    participant PMD as ProjectManagerDatabase
    participant PM as ProjectManager
    participant Comp as Compilation
    participant Parser as DafnyLangParser

    Client->>PMD: UpdateDocument(documentChange)
    PMD->>PM: UpdateDocument(documentChange)
    PM->>PM: StartNewCompilation()
    PM->>Comp: Create new Compilation
    PM->>Parser: Parse(compilation, token)
    Parser-->>Comp: ProgramParseResult
    Comp-->>PM: Emit Updates Observable
    PM->>Client: Throttled IdeState Notifications
```
Sources: [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs:54-66](), [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:130-163](), [Source/DafnyLanguageServer/Language/DafnyLangParser.cs:38-51]()

Sources: [Source/DafnyLanguageServer/Workspace/ProjectManagerDatabase.cs:54-66](), [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:130-163](), [Source/DafnyLanguageServer/Language/DafnyLangParser.cs:38-51]()

## Migration System

The **Migrator** (`IMigrator`) preserves verification state across document edits by mapping source locations from old document versions to new versions [Source/DafnyLanguageServer/Workspace/IdeState.cs:85-138]().

- **NoopMigrator**: Used when files open without edits [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:139]().
- **TextEditMigrator**: Processes `DidChangeTextDocumentParams` to adjust symbol ranges and diagnostic line numbers. Ranges that fall inside deleted text are dropped, while valid ranges are marked as stale until re-verified.

Sources: [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:139](), [Source/DafnyLanguageServer/Workspace/IdeState.cs:85-138]()

## Testing Infrastructure

Workspace and project file behaviors are tested extensively via integration tests in `ProjectFilesTest.cs` [Source/DafnyLanguageServer.Test/ProjectFiles/ProjectFilesTest.cs:16-177]() and unit tests in `TextDocumentLoaderTest.cs` [Source/DafnyLanguageServer.Test/Unit/TextDocumentLoaderTest.cs:18-95]() using `ClientBasedLanguageServerTest` [Source/DafnyLanguageServer.Test/DafnyLanguageServerTestBase.cs:30]().

- **ProducerLibrary**: Tests project files configured with library dependencies [Source/DafnyLanguageServer.Test/ProjectFiles/ProjectFilesTest.cs:19-47]().
- **OpenTwoFilesThenIntroduceProjectFile**: Tests dynamic project discovery when a `dfyconfig.toml` is added after files are already open [Source/DafnyLanguageServer.Test/ProjectFiles/ProjectFilesTest.cs:53-78]().

Sources: [Source/DafnyLanguageServer.Test/ProjectFiles/ProjectFilesTest.cs:16-177](), [Source/DafnyLanguageServer.Test/DafnyLanguageServerTestBase.cs:30-64]()

---

# Page: Verification Feedback

# Verification Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyLanguageServer.Test/Extensions/LanguageClientExtensions.cs](Source/DafnyLanguageServer.Test/Extensions/LanguageClientExtensions.cs)
- [Source/DafnyLanguageServer.Test/GutterStatus/CachedLinearVerificationGutterStatusTester.cs](Source/DafnyLanguageServer.Test/GutterStatus/CachedLinearVerificationGutterStatusTester.cs)
- [Source/DafnyLanguageServer.Test/GutterStatus/ConcurrentLinearVerificationGutterStatusTester.cs](Source/DafnyLanguageServer.Test/GutterStatus/ConcurrentLinearVerificationGutterStatusTester.cs)
- [Source/DafnyLanguageServer.Test/GutterStatus/LinearRenderingTest.cs](Source/DafnyLanguageServer.Test/GutterStatus/LinearRenderingTest.cs)
- [Source/DafnyLanguageServer.Test/GutterStatus/LinearVerificationGutterStatusTester.cs](Source/DafnyLanguageServer.Test/GutterStatus/LinearVerificationGutterStatusTester.cs)
- [Source/DafnyLanguageServer.Test/GutterStatus/SimpleLinearVerificationGutterStatusTester.cs](Source/DafnyLanguageServer.Test/GutterStatus/SimpleLinearVerificationGutterStatusTester.cs)
- [Source/DafnyLanguageServer.Test/Synchronization/VerificationStatusTest.cs](Source/DafnyLanguageServer.Test/Synchronization/VerificationStatusTest.cs)
- [Source/DafnyLanguageServer.Test/Unit/GhostStateDiagnosticCollectorTest.cs](Source/DafnyLanguageServer.Test/Unit/GhostStateDiagnosticCollectorTest.cs)
- [Source/DafnyLanguageServer.Test/Util/ClientBasedLanguageServerTest.cs](Source/DafnyLanguageServer.Test/Util/ClientBasedLanguageServerTest.cs)
- [Source/DafnyLanguageServer.Test/Util/TestNotificationReceiver.cs](Source/DafnyLanguageServer.Test/Util/TestNotificationReceiver.cs)
- [Source/DafnyLanguageServer.Test/Various/CompilationStatusNotificationTest.cs](Source/DafnyLanguageServer.Test/Various/CompilationStatusNotificationTest.cs)
- [Source/DafnyLanguageServer.Test/Various/ConcurrentInteractionsTest.cs](Source/DafnyLanguageServer.Test/Various/ConcurrentInteractionsTest.cs)
- [Source/DafnyLanguageServer.Test/Various/DiagnosticMigrationTest.cs](Source/DafnyLanguageServer.Test/Various/DiagnosticMigrationTest.cs)
- [Source/DafnyLanguageServer.Test/Various/ExceptionTests.cs](Source/DafnyLanguageServer.Test/Various/ExceptionTests.cs)
- [Source/DafnyLanguageServer.Test/Various/PluginsAdvancedTest.cs](Source/DafnyLanguageServer.Test/Various/PluginsAdvancedTest.cs)
- [Source/DafnyLanguageServer.Test/Various/PluginsTest.cs](Source/DafnyLanguageServer.Test/Various/PluginsTest.cs)
- [Source/DafnyLanguageServer.Test/Various/PluginsTestWithVerification.cs](Source/DafnyLanguageServer.Test/Various/PluginsTestWithVerification.cs)
- [Source/DafnyLanguageServer.Test/Various/SlowVerifier.cs](Source/DafnyLanguageServer.Test/Various/SlowVerifier.cs)
- [Source/DafnyLanguageServer/Language/AssertionBatchCompletedObserver.cs](Source/DafnyLanguageServer/Language/AssertionBatchCompletedObserver.cs)
- [Source/DafnyLanguageServer/Language/DafnyProgramVerifier.cs](Source/DafnyLanguageServer/Language/DafnyProgramVerifier.cs)
- [Source/DafnyLanguageServer/Language/GhostStateDiagnosticCollector.cs](Source/DafnyLanguageServer/Language/GhostStateDiagnosticCollector.cs)
- [Source/DafnyLanguageServer/Language/Symbols/ISymbolTableFactory.cs](Source/DafnyLanguageServer/Language/Symbols/ISymbolTableFactory.cs)
- [Source/DafnyLanguageServer/Language/Symbols/LegacySignatureAndCompletionTable.cs](Source/DafnyLanguageServer/Language/Symbols/LegacySignatureAndCompletionTable.cs)
- [Source/DafnyLanguageServer/Language/VerifierOptions.cs](Source/DafnyLanguageServer/Language/VerifierOptions.cs)
- [Source/DafnyLanguageServer/README.md](Source/DafnyLanguageServer/README.md)
- [Source/DafnyLanguageServer/Workspace/GutterIconAndHoverVerificationDetailsManager.cs](Source/DafnyLanguageServer/Workspace/GutterIconAndHoverVerificationDetailsManager.cs)
- [Source/DafnyLanguageServer/Workspace/Migrator.cs](Source/DafnyLanguageServer/Workspace/Migrator.cs)
- [Source/DafnyLanguageServer/Workspace/NotificationPublisher.cs](Source/DafnyLanguageServer/Workspace/NotificationPublisher.cs)
- [Source/DafnyLanguageServer/Workspace/Notifications/CompilationStatus.cs](Source/DafnyLanguageServer/Workspace/Notifications/CompilationStatus.cs)
- [Source/DafnyLanguageServer/Workspace/Notifications/CompilationStatusParams.cs](Source/DafnyLanguageServer/Workspace/Notifications/CompilationStatusParams.cs)
- [Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs](Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs)

</details>



This page documents how the Dafny Language Server (`DafnyLanguageServer`) communicates verification status to IDEs through Language Server Protocol (LSP) notifications. It covers the `VerificationTree` hierarchical structure used to track verification state, the notification system for real-time feedback, and the gutter icon system that provides line-by-line verification status.

For information about the underlying verification pipeline, see [Verification Pipeline](#2.5). For information about how verification state is preserved during document edits, see [Project Management](#4.2).

Sources: [Source/DafnyLanguageServer/Workspace/NotificationPublisher.cs:1-48]()

## Overview

The verification feedback system provides IDE users with real-time information about the verification status of their code through three primary channels managed by `NotificationPublisher`:

1. **Symbol-level status notifications** (`FileVerificationStatus`) - communicate the verification state of named verifiables (methods, functions, constants).
2. **Line-level gutter icons** (`VerificationStatusGutter`) - display visual indicators for each line of code.
3. **Standard LSP diagnostics** (`PublishDiagnostics`) - report errors, warnings, and verification failures.

### Architecture: Verification Feedback Flow

```mermaid
graph TD
    Verifier["DafnyProgramVerifier"] -->|"GetVerificationTasksAsync"| GutterMgr["GutterIconAndHoverVerificationDetailsManager"]
    GutterMgr -->|"UpdateTree"| VerifTree["DocumentVerificationTree"]
    VerifTree -->|"stored in"| IdeState["IdeState"]
    IdeState -->|"PublishNotifications"| NotifPub["NotificationPublisher"]
    
    NotifPub --> SymbolProg["PublishSymbolProgress"]
    NotifPub --> GutterProg["PublishGutterIcons"]
    NotifPub --> DiagProg["PublishDiagnostics"]
    
    SymbolProg -->|"VerificationSymbolStatus"| LSPClient["ILanguageClient"]
    GutterProg -->|"VerificationStatusGutter"| LSPClient
    DiagProg -->|"PublishDiagnostics"| LSPClient
```

Sources: [Source/DafnyLanguageServer/Workspace/NotificationPublisher.cs:33-48](), [Source/DafnyLanguageServer/Language/DafnyProgramVerifier.cs:21-70](), [Source/DafnyLanguageServer/Workspace/GutterIconAndHoverVerificationDetailsManager.cs:26-151]()

## VerificationTree Structure

The `VerificationTree` is a hierarchical abstract data structure that tracks the verification status of all verifiable elements in a document. It is defined in [Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:148-361]().

### VerificationTree Hierarchy

```mermaid
graph TD
    Doc["DocumentVerificationTree"]
    Method1["TopLevelDeclMemberVerificationTree"]
    SubsetType["TopLevelDeclMemberVerificationTree"]
    Impl1["ImplementationVerificationTree"]
    Batch1["AssertionBatchVerificationTree"]
    Assert1["AssertionVerificationTree"]
    
    Doc --> Method1
    Doc --> SubsetType
    Method1 --> Impl1
    Impl1 --> Batch1
    Batch1 --> Assert1
```

Each node in the tree contains fields such as `DisplayName`, `Identifier`, `Range`, `Position`, `StatusVerification` (`GutterVerificationStatus`), `StatusCurrent` (`CurrentStatus`), and `Children` [Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:167-214]().

### Node Types

The tree consists of five core node types:

1. **DocumentVerificationTree** - The root node representing an entire document (`[Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:363-384]()`).
2. **TopLevelDeclMemberVerificationTree** - Represents named verifiables like methods, functions, constants, and subset types (`[Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:386-456]()`).
3. **ImplementationVerificationTree** - Represents a single implementation of a method or function (`[Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:493-553]()`).
4. **AssertionBatchVerificationTree** - Groups assertions verified together in a single Boogie verification batch (`[Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:459-485]()`).
5. **AssertionVerificationTree** - Represents an individual assertion or ensures clause (`[Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:555-660]()`).

Sources: [Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:148-660]()

## Notification Types

The Language Server sends three types of notifications to communicate verification feedback:

### 1. FileVerificationStatus Notification

Custom LSP notification (`dafny/verification/symbolStatus`) sent by `NotificationPublisher.PublishSymbolProgress` whenever the verification state of any named verifiable changes [Source/DafnyLanguageServer/Workspace/NotificationPublisher.cs:63-75]().

It contains a `FileVerificationStatus` payload with a collection of `NamedVerifiableStatus` items holding a `NameRange` and a `PublishedVerificationStatus` (`Stale`, `Queued`, `Running`, `Correct`, `Error`) [Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:105-124]().

Sources: [Source/DafnyLanguageServer/Workspace/NotificationPublisher.cs:63-75](), [Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:105-124]()

### 2. VerificationStatusGutter Notification

Custom LSP notification (`dafny/verification/statusGutter`) providing line-by-line verification status for gutter icon display. Enabled by `--notify-line-verification-status` (`[Source/DafnyLanguageServer/Workspace/GutterIconAndHoverVerificationDetailsManager.cs:15-18]()`).

The payload `VerificationStatusGutter` includes an array of `LineVerificationStatus` per line (`[Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:24-40]()`), supporting 16 distinct states such as `Nothing`, `Scheduled`, `Verifying`, `Verified`, `Skipped`, `AssertionFailed`, and `ResolutionError` (`[Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:119-146]()`).

Sources: [Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:24-146](), [Source/DafnyLanguageServer/Workspace/GutterIconAndHoverVerificationDetailsManager.cs:13-19]()

### 3. Standard LSP Diagnostics

Standard LSP `textDocument/publishDiagnostics` notifications report errors, warnings, and verification failures aggregated by `NotificationPublisher.PublishDiagnostics` from parse errors, resolution errors, and verification tasks (`[Source/DafnyLanguageServer/Workspace/NotificationPublisher.cs:145-197]()`).

Sources: [Source/DafnyLanguageServer/Workspace/NotificationPublisher.cs:145-197]()

## Status State Machine and Combination Logic

Verifiable elements transition through states managed by `NotificationPublisher.GetNamedVerifiableStatuses` (`[Source/DafnyLanguageServer/Workspace/NotificationPublisher.cs:112-125]()`). When multiple implementations exist for a method, `NotificationPublisher.Combine` aggregates their statuses:
- If all completed (≥ Error), returns the minimum (better) status or promotes queued tasks if execution started (`[Source/DafnyLanguageServer/Workspace/NotificationPublisher.cs:127-141]()`).

Sources: [Source/DafnyLanguageServer/Workspace/NotificationPublisher.cs:112-141]()

## Gutter Icon System and Rendering

The gutter icon system is coordinated by `GutterIconAndHoverVerificationDetailsManager`. When a document is resolved, `UpdateTree` constructs a new `DocumentVerificationTree` and migrates state from previous nodes (`[Source/DafnyLanguageServer/Workspace/GutterIconAndHoverVerificationDetailsManager.cs:26-151]()`).

Line statuses are rendered via `VerificationStatusGutter.RenderPerLineDiagnostics`, which initializes the line array, renders tree nodes, fills gaps between regions, and overlays resolution errors (`[Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:42-101]()`).

Sources: [Source/DafnyLanguageServer/Workspace/GutterIconAndHoverVerificationDetailsManager.cs:26-151](), [Source/DafnyLanguageServer/Workspace/Notifications/VerificationDiagnosticsParams.cs:42-101]()

## Testing Infrastructure

The verification feedback subsystem is tested using integration tests inheriting from `ClientBasedLanguageServerTest` and `LinearVerificationGutterStatusTester` (`[Source/DafnyLanguageServer.Test/Util/ClientBasedLanguageServerTest.cs:30-456]()`, `[Source/DafnyLanguageServer.Test/GutterStatus/LinearVerificationGutterStatusTester.cs:21-40]`). Test receivers such as `TestNotificationReceiver<TNotification>` capture asynchronous notifications for assertions (`[Source/DafnyLanguageServer.Test/Util/TestNotificationReceiver.cs:17-67]()`).

Sources: [Source/DafnyLanguageServer.Test/Util/ClientBasedLanguageServerTest.cs:30-456](), [Source/DafnyLanguageServer.Test/GutterStatus/LinearVerificationGutterStatusTester.cs:21-40](), [Source/DafnyLanguageServer.Test/Util/TestNotificationReceiver.cs:17-67]()

## Configuration Options

Verification feedback behavior is governed by CLI and configuration options:
- `--notify-line-verification-status`: Enables gutter status notifications (`[Source/DafnyLanguageServer/Workspace/GutterIconAndHoverVerificationDetailsManager.cs:15-18]()`).
- `--documents:verify`: Controls when automatic verification triggers (`never`, `onsave`, `onchange`) (`[Source/DafnyLanguageServer/README.md:43-53]`).

Sources: [Source/DafnyLanguageServer/Workspace/GutterIconAndHoverVerificationDetailsManager.cs:13-19](), [Source/DafnyLanguageServer/README.md:20-74]()

---

# Page: Legacy Server

# Legacy Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE_NOTES.md](RELEASE_NOTES.md)
- [Source/DafnyCore/CounterExampleGeneration/DafnyModel.cs](Source/DafnyCore/CounterExampleGeneration/DafnyModel.cs)
- [Source/DafnyCore/CounterExampleGeneration/DafnyModelTypeUtils.cs](Source/DafnyCore/CounterExampleGeneration/DafnyModelTypeUtils.cs)
- [Source/DafnyCore/CounterExampleGeneration/ModelFuncWrapper.cs](Source/DafnyCore/CounterExampleGeneration/ModelFuncWrapper.cs)
- [Source/DafnyDriver/DafnyDriver.csproj](Source/DafnyDriver/DafnyDriver.csproj)
- [Source/DafnyLanguageServer/DafnyLanguageServer.csproj](Source/DafnyLanguageServer/DafnyLanguageServer.csproj)
- [Source/DafnyRuntime/DafnyRuntime.cs](Source/DafnyRuntime/DafnyRuntime.cs)
- [Source/DafnyRuntime/DafnyRuntime.csproj](Source/DafnyRuntime/DafnyRuntime.csproj)
- [Source/DafnyRuntime/DafnyRuntimeJava/build.gradle](Source/DafnyRuntime/DafnyRuntimeJava/build.gradle)
- [Source/DafnyServer/DafnyHelper.cs](Source/DafnyServer/DafnyHelper.cs)
- [Source/DafnyServer/DafnyServer.csproj](Source/DafnyServer/DafnyServer.csproj)
- [Source/DafnyServer/Server.cs](Source/DafnyServer/Server.cs)
- [Source/DafnyServer/Utilities.cs](Source/DafnyServer/Utilities.cs)
- [Source/DafnyServer/VerificationTask.cs](Source/DafnyServer/VerificationTask.cs)
- [Source/DafnyServer/VersionCheck.cs](Source/DafnyServer/VersionCheck.cs)
- [Source/DafnyTestGeneration/DafnyTestGeneration.csproj](Source/DafnyTestGeneration/DafnyTestGeneration.csproj)
- [Source/Directory.Build.props](Source/Directory.Build.props)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-2026.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-2026.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-2026.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-2026.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/server/counterexample_commandline.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/server/counterexample_commandline.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/server/counterexample_commandline.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/server/counterexample_commandline.dfy.expect)
- [global.json](global.json)

</details>



## Purpose and Scope

The Legacy Server is a deprecated text-based JSON-RPC interface for Dafny verification services located in `Source/DafnyServer/`. It predates the modern Language Server Protocol (LSP) implementation (`DafnyLanguageServer`) and provides command-line driven verification, symbol extraction, and counter-example generation. This document describes the architecture, protocol, and supported commands of the legacy `DafnyServer` component (`Source/DafnyServer/Server.cs:12-253]`).

For information about the modern LSP-based IDE integration, see [LSP Implementation](#4.1). For verification feedback in the modern server, see [Verification Feedback](#4.3).

**Status**: This server is maintained for backward compatibility but is superseded by the `DafnyLanguageServer` for most use cases `[Source/DafnyServer/Server.cs:1-252]()`, `[Source/DafnyServer/DafnyServer.csproj:1-17]()`.

Sources: `[Source/DafnyServer/Server.cs:1-252]()`, `[Source/DafnyServer/DafnyServer.csproj:1-17]()`

---

## Architecture Overview

The Legacy Server consists of four main components that work together to process verification requests:

Title: Legacy Server Architecture Flow

```mermaid
graph TB
    subgraph "Entry Point Space"
        Main["Microsoft.Dafny.Server.Main()"]
        ServerLoop["Microsoft.Dafny.Server.Loop()"]
    end
    
    subgraph "Request Processing Space"
        ReadTask["VerificationTask.ReadTask()"]
        VT["Microsoft.Dafny.VerificationTask"]
    end
    
    subgraph "Command Execution Space"
        Run["VerificationTask.Run()"]
        Symbols["VerificationTask.Symbols()"]
        CE["VerificationTask.CounterExample()"]
        DG["VerificationTask.DotGraph()"]
    end
    
    subgraph "Core Pipeline Space"
        Helper["Microsoft.Dafny.DafnyHelper"]
        Parse["DafnyHelper.Parse()"]
        Resolve["DafnyHelper.Resolve()"]
        Translate["DafnyHelper.Translate()"]
        Boogie["DafnyHelper.Boogie()"]
    end
    
    Main --> ServerLoop
    ServerLoop --> ReadTask
    ReadTask --> VT
    VT --> Run
    VT --> Symbols
    VT --> CE
    VT --> DG
    
    Run --> Helper
    Symbols --> Helper
    CE --> Helper
    DG --> Helper
    
    Helper --> Parse
    Parse --> Resolve
    Resolve --> Translate
    Translate --> Boogie
    
    style Main fill:#f9f9f9
    style VT fill:#f9f9f9
    style Helper fill:#f9f9f9
```

**Component Responsibilities**:

| Component | File | Purpose |
|-----------|------|---------|
| `Server` | `[Source/DafnyServer/Server.cs:12-250]()` | Main loop, command parsing, I/O handling |
| `VerificationTask` | `[Source/DafnyServer/VerificationTask.cs:14-107]()` | Task serialization, command delegation |
| `DafnyHelper` | `[Source/DafnyServer/DafnyHelper.cs:20-161]()` | Verification pipeline execution |
| `Interaction` | `[Source/DafnyServer/Utilities.cs:17-39]()` | Protocol message formatting |
| `ServerUtils` | `[Source/DafnyServer/Utilities.cs:46-67]()` | Configuration and validation |

Sources: `[Source/DafnyServer/Server.cs:12-250]`, `[Source/DafnyServer/VerificationTask.cs:14-107]`, `[Source/DafnyServer/DafnyHelper.cs:20-161]`, `[Source/DafnyServer/Utilities.cs:17-67]`

---

## Protocol Specification

The Legacy Server uses a simple text-based protocol with end-of-message delimiters for client-server communication `[Source/DafnyServer/Utilities.cs:17-39]()`.

### Message Format

Title: Legacy Server Message Sequence

```mermaid
sequenceDiagram
    participant Client
    participant Server as Microsoft.Dafny.Server
    
    Client->>Server: "command [args]"
    Client->>Server: "[payload lines]"
    Client->>Server: "[[DAFNY-CLIENT: EOM]]"
    
    Server->>Client: "[output lines]"
    Server->>Client: "[status message]"
    Server->>Client: "[SUCCESS/FAILURE] [[DAFNY-SERVER: EOM]]"
```

**Protocol Constants** `[Source/DafnyServer/Utilities.cs:18-21]`:
- `CLIENT_EOM_TAG`: `"[[DAFNY-CLIENT: EOM]]"` - Marks end of client message
- `SERVER_EOM_TAG`: `"[[DAFNY-SERVER: EOM]]"` - Marks end of server response
- `SUCCESS`: Response header for successful operations
- `FAILURE`: Response header for failed operations

### Input Modes

The server supports two input modes, controlled by command-line flags `[Source/DafnyServer/Server.cs:32-50]`:

| Mode | Flag | Payload Format |
|------|------|----------------|
| **Plaintext** | `-plaintext` | Raw Dafny source code with newlines preserved |
| **Encoded** (default) | None | Base64-encoded JSON `VerificationTask` object |

**Plaintext Mode** `[Source/DafnyServer/Server.cs:96-105]`:
```
verify
method Test() { assert true; }
[[DAFNY-CLIENT: EOM]]
```

**Encoded Mode** `[Source/DafnyServer/VerificationTask.cs:37-47]`:
```
verify
eyJhcmdzIjpbXSwiZmlsZW5hbWUiOiJ0cmFuc2NyaXB0Iicsc291cmNlIjoibWV0aG9kIFRlc3QoKSB7IGFzc2VydCB0cnVlOyB9Iiwic291cmNlSXNGaWxlIjpmYWxzZX0=
[[DAFNY-CLIENT: EOM]]
```

Sources: `[Source/DafnyServer/Utilities.cs:17-39]`, `[Source/DafnyServer/Server.cs:32-105]`, `[Source/DafnyServer/VerificationTask.cs:37-47]`

---

## Supported Commands

The server processes commands through the `Respond()` method `[Source/DafnyServer/Server.cs:178-231]`.

### Command Reference

Title: Command Routing to Code Entities

```mermaid
graph LR
    subgraph "Commands"
        verify["verify"]
        ce["counterexample"]
        dg["dotgraph"]
        sym["symbols"]
        ver["version"]
        mar["marshal"]
        unmar["unmarshal"]
        quit["quit"]
    end
    
    subgraph "Code Entities"
        VTRun["VerificationTask.Run()"]
        VTCE["VerificationTask.CounterExample()"]
        VTDG["VerificationTask.DotGraph()"]
        VTSym["VerificationTask.Symbols()"]
        VC["VersionCheck.CurrentVersion()"]
        VTMar["VerificationTask.Marshal()"]
        VTUnmar["VerificationTask.Unmarshal()"]
    end
    
    verify --> VTRun
    ce --> VTCE
    dg --> VTDG
    sym --> VTSym
    ver --> VC
    mar --> VTMar
    unmar --> VTUnmar
```

| Command | Purpose | Output Format |
|---------|---------|---------------|
| **verify** | Parse, resolve, and verify the program | Verification diagnostics to stdout |
| **counterexample** | Generate counter-example model | `COUNTEREXAMPLE_START {...} COUNTEREXAMPLE_END` |
| **dotgraph** | Generate CFG dot graphs for implementations | `.dot` files written to disk |
| **symbols** | Extract symbol table information | `SYMBOLS_START [...] SYMBOLS_END` |
| **version** | Display server version | `VERSION:x.y.z.w` |
| **marshal** | Encode task to Base64 | Plaintext source + JSON + Base64 encoding |
| **unmarshal** | Decode Base64 task | Task metadata and plaintext source |
| **quit** | Terminate server | (no response) |

Sources: `[Source/DafnyServer/Server.cs:178-231]`

### verify Command

Executes the full verification pipeline via `DafnyHelper` `[Source/DafnyServer/DafnyHelper.cs:40-43]`:

Title: DafnyHelper Verification Pipeline

```mermaid
graph LR
    Parse["DafnyHelper.Parse()"]
    Resolve["DafnyHelper.Resolve()"]
    Translate["DafnyHelper.Translate()"]
    Boogie["DafnyHelper.Boogie()"]
    
    Parse --> Resolve
    Resolve --> Translate
    Translate --> Boogie
```

**Pipeline Stages**:
1. **Parse** `[Source/DafnyServer/DafnyHelper.cs:45-58]` - Creates in-memory file system with `transcript:///` URI, parses using `ProgramParser`
2. **Resolve** `[Source/DafnyServer/DafnyHelper.cs:60-66]` - Name resolution and type checking via `ProgramResolver`
3. **Translate** `[Source/DafnyServer/DafnyHelper.cs:68-72]` - Converts to Boogie using `BoogieGenerator.Translate()`
4. **Boogie** `[Source/DafnyServer/DafnyHelper.cs:95-101]` - Verifies each Boogie program using `ExecutionEngine.InferAndVerify()`

Sources: `[Source/DafnyServer/DafnyHelper.cs:40-101]`

### counterexample Command

Generates counter-example models for verification failures `[Source/DafnyServer/DafnyHelper.cs:114-130]`:

1. Adds `/mv:[modelFile]` flag to arguments `[Source/DafnyServer/DafnyHelper.cs:116]`
2. Runs verification pipeline
3. Loads counter-example from model file `[Source/DafnyServer/DafnyHelper.cs:123]`
4. Outputs JSON: `COUNTEREXAMPLE_START {...} COUNTEREXAMPLE_END`

**Model Provider** `[Source/DafnyServer/DafnyHelper.cs:30]`:
- Uses `CounterExampleProvider` to manage model file
- Default model file: `model.bvd` (Boogie Variable Dump)

Sources: `[Source/DafnyServer/DafnyHelper.cs:114-136]`

### symbols Command

Extracts program symbol table `[Source/DafnyServer/DafnyHelper.cs:103-112]`:

1. Parses and resolves program
2. Creates `SuperLegacySymbolTable` from resolved AST `[Source/DafnyServer/DafnyHelper.cs:106]`
3. Calculates symbols
4. Outputs JSON: `SYMBOLS_START [...] SYMBOLS_END`

Empty array `[]` returned on parse/resolution failure `[Source/DafnyServer/DafnyHelper.cs:110]`.

Sources: `[Source/DafnyServer/DafnyHelper.cs:103-112]`

### dotgraph Command

Generates control-flow graph visualizations `[Source/DafnyServer/DafnyHelper.cs:138-151]`:

1. Runs verification pipeline
2. For each Boogie implementation, generates DOT graph `[Source/DafnyServer/DafnyHelper.cs:145-148]`
3. Writes to file: `{filename}{implName}.dot`

Uses `ProcessLoops()` and `ToDot()` methods from Boogie `[Source/DafnyServer/DafnyHelper.cs:147]`.

Sources: `[Source/DafnyServer/DafnyHelper.cs:138-151]`

### marshal/unmarshal Commands

Encoding and decoding utilities `[Source/DafnyServer/VerificationTask.cs:75-106]`:

**marshal** `[Source/DafnyServer/VerificationTask.cs:86-99]`:
- Serializes `VerificationTask` to JSON using `DataContractJsonSerializer`
- Encodes JSON as Base64
- Outputs: plaintext source, JSON, and Base64 encoding

**unmarshal** `[Source/DafnyServer/VerificationTask.cs:101-106]`:
- Decodes Base64 to JSON to `VerificationTask`
- Outputs: task metadata (args, filename, sourceIsFile) and source

Sources: `[Source/DafnyServer/VerificationTask.cs:75-106]`

---

## Configuration and Options

### Server Options

Default configuration `[Source/DafnyServer/Utilities.cs:53-66]`:

| Option | Default Value | Purpose |
|--------|---------------|---------|
| `TimeLimit` | 10 seconds | Per-method verification timeout |
| `VerifySnapshots` | 3 | Snapshot verification mode |
| `VcsCores` | CPU count / 2 | Parallel verification cores |
| `PrintTooltips` | `true` | Include tooltips in output |
| `ShowSnippets` | `false` | Disabled (causes crashes with null filenames) |
| `TraceProofObligations` | `true` | Show verification progress |
| `AllowAxioms` | `true` | Allow axiom declarations |

Options can be overridden by command-line arguments passed in the `VerificationTask` `[Source/DafnyServer/Utilities.cs:53-66]`.

### Execution Engine

The server creates a dedicated `ExecutionEngine` instance `[Source/DafnyServer/Server.cs:29]`:
```csharp
var engine = ExecutionEngine.CreateWithoutSharedCache(options);
```

This ensures isolation between verification requests and avoids cache pollution.

Sources: `[Source/DafnyServer/Utilities.cs:53-66]`, `[Source/DafnyServer/Server.cs:22-29]`

---

## Serialization Format

The `VerificationTask` class defines the serializable request format `[Source/DafnyServer/VerificationTask.cs:14-33]`:

Title: VerificationTask Serialization Structure

```mermaid
classDiagram
    class VerificationTask {
        +string[] args
        +string filename
        +string source
        +bool sourceIsFile
        +ReadTask(string b64Repr)$ VerificationTask
        +EncodeProgram(out string json) string
        +ProgramSource string
    }
    
    note for VerificationTask "Serialized using DataContractJsonSerializer<br/>Encoded as Base64 for transmission"
```

**Fields**:
- `args` - Command-line arguments for Dafny options
- `filename` - Logical filename for error reporting
- `source` - Either Dafny source code or file path
- `sourceIsFile` - If `true`, `source` is a file path; if `false`, it's source code

**Serialization Process** `[Source/DafnyServer/VerificationTask.cs:75-84]`:
1. Serialize to JSON using `DataContractJsonSerializer`
2. Encode JSON as UTF-8 bytes
3. Encode bytes as Base64 string

**Deserialization Process** `[Source/DafnyServer/VerificationTask.cs:37-47]`:
1. Decode Base64 string to bytes
2. Decode UTF-8 bytes to JSON string
3. Deserialize JSON to `VerificationTask` using `DataContractJsonSerializer`

Sources: `[Source/DafnyServer/VerificationTask.cs:14-84]`

---

## Special Modes

### Self-Test Mode

Invoked with `-selftest` flag `[Source/DafnyServer/Server.cs:41-55]`:

Title: SelfTest Mode Sequence

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Server as Microsoft.Dafny.Server
    participant VT as Microsoft.Dafny.VerificationTask
    participant Engine as Microsoft.Boogie.ExecutionEngine
    
    CLI->>Server: "DafnyServer -selftest"
    Server->>VT: "SelfTest(options, engine)"
    VT->>VT: "Create task: assert true"
    VT->>Engine: "Run()"
    Engine->>VT: "(verification result)"
    VT->>CLI: "[SUCCESS] [[DAFNY-SERVER: EOM]]"
```

Creates a simple verification task `[Source/DafnyServer/VerificationTask.cs:50]`:
```csharp
var task = new VerificationTask([], "<none>", "method selftest() { assert true; }", false);
```

Sources: `[Source/DafnyServer/Server.cs:41-55]`, `[Source/DafnyServer/VerificationTask.cs:49-57]`

### Decode/Encode Modes

Utilities for working with encoded payloads `[Source/DafnyServer/Server.cs:68-74]`:

**Decode Mode** (`-decode`) `[Source/DafnyServer/Server.cs:111-125]`:
- Reads each command
- Decodes the Base64 payload
- Outputs the plaintext source

**Encode Mode** (`-encode`) `[Source/DafnyServer/Server.cs:131-151]`:
- Reads each command  
- Encodes the plaintext payload as Base64
- Outputs the encoded version across 76-character lines `[Source/DafnyServer/Server.cs:143]`

Both modes preserve `marshal` and `unmarshal` payloads unchanged.

Sources: `[Source/DafnyServer/Server.cs:68-151]`

---

## Error Handling

### Exception Hierarchy

**ServerException** `[Source/DafnyServer/Utilities.cs:41-44]` - Custom exception for server-specific errors.

**Error Response Format** `[Source/DafnyServer/Utilities.cs:29-38]`:
```
[error message]
[FAILURE] [[DAFNY-SERVER: EOM]]
```

For `AggregateException`, all inner exception messages are concatenated `[Source/DafnyServer/Utilities.cs:36]`.

Sources: `[Source/DafnyServer/Utilities.cs:29-44]`, `[Source/DafnyServer/Server.cs:225-230]`

---

## Comparison with Modern Language Server

The Legacy Server differs significantly from the modern `DafnyLanguageServer`:

| Aspect | Legacy Server | Modern Language Server |
|--------|---------------|------------------------|
| **Protocol** | Custom text-based | LSP (JSON-RPC 2.0) |
| **Communication** | stdin/stdout | LSP messages |
| **Request Model** | Synchronous, one-at-a-time | Asynchronous, concurrent |
| **Document Management** | None (single-shot verification) | `ProjectManager`, `IdeState` |
| **Incremental Verification** | No | Yes, with `Migrator` |
| **IDE Features** | None | Hover, goto-definition, code actions |
| **State Preservation** | None | Per-document caching |
| **Entry Point** | `[Source/DafnyServer/Server.cs:18]()` | `[LSP Implementation](#4.1)` |

**Key Limitations**:
- No incremental compilation or verification
- No document synchronization with editors
- No real-time diagnostics
- No code intelligence features (hover, completion, etc.)
- Single-threaded request processing

Sources: `[Source/DafnyServer/Server.cs:1-253]`, `[Source/DafnyServer/DafnyServer.csproj:1-17]`

---

## Project Structure

The Legacy Server is built as a standalone executable `[Source/DafnyServer/DafnyServer.csproj:1-17]`:

```
DafnyServer/
├── Server.cs                  # Main server loop and command dispatch
├── DafnyHelper.cs            # Verification pipeline execution
├── VerificationTask.cs       # Request serialization and delegation
├── Utilities.cs              # Protocol utilities and exceptions
├── VersionCheck.cs           # Version reporting
└── DafnyServer.csproj        # Project definition
```

**Dependencies** `[Source/DafnyServer/DafnyServer.csproj:13-16]`:
- `DafnyLanguageServer.csproj` - Shares common types
- `DafnyPipeline.csproj` - Core verification and compilation pipeline

**Output**: Standalone executable `DafnyServer` in `Binaries/` directory.

Sources: `[Source/DafnyServer/DafnyServer.csproj:1-17]`

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Scripts/git-cp.sh](Scripts/git-cp.sh)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/README.md](Source/IntegrationTests/TestFiles/LitTests/LitTest/README.md)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/allow-warnings.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/allow-warnings.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/allow-warnings.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/allow-warnings.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/CoinductiveProofs.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/CoinductiveProofs.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/SubsetTypes.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/SubsetTypes.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny1/SchorrWaite.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny1/SchorrWaite.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5283.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5283.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5283.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5283.dfy.expect)

</details>



The Developer Guide provides high-level guidance for contributors working on the Dafny project. It covers building the codebase from source, executing tests, understanding the continuous integration and delivery pipelines, and contributing to documentation and release workflows.

For detailed technical instructions on specific sub-topics, consult the following child pages:
- **Building and developing locally**: See [Building from Source](#5.1) for Makefile targets, dependency setup (`.NET SDK`, `Z3`), and pre-commit hooks.
- **Testing infrastructure**: See [Testing Infrastructure](#5.2) for `XUnit` unit tests, `LitTests` integration framework, and `XUnitExtensions` commands.
- **CI/CD pipelines**: See [CI/CD Pipeline](#5.3) for GitHub Actions workflows, test sharding, coverage thresholds, and release automation.
- **Documentation workflows**: See [Documentation System](#5.4) for the Jekyll documentation site, DafnyRef reference manual, error catalog, and syntax highlighting.

---

## Repository and Build Architecture

The Dafny repository organizes its C# source files, language components, test suites, and automation scripts under a standard directory layout. Developers interact with these modules via standard `.NET` CLI tools and the top-level `Makefile`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["Command Line Interface"]
        Pipeline["Verification Pipeline"]
        Tests["Integration Tests"]
    end

    subgraph "CodeEntitySpace"
        DafnyDriver["Source/Dafny/DafnyDriver.cs"]
        ExecutionEngine["Source/DafnyPipeline/ExecutionEngine.cs"]
        IntegrationTests["Source/IntegrationTests/TestFiles/LitTests/LitTest/"]
    end

    CLI --> DafnyDriver
    Pipeline --> ExecutionEngine
    Tests --> IntegrationTests
```

**Architecture to Code Mapping**: Associates high-level system functions with their corresponding C# entry points and test directories.

Sources: [CONTRIBUTING.md:41-45](), [Source/IntegrationTests/TestFiles/LitTests/LitTest/README.md:1-10]()

---

## 5.1 Building from Source

Building Dafny locally requires the `.NET 8.0` SDK and the `Z3` SMT solver. The project utilizes a `Makefile` to simplify common development commands, manage code formatting, and handle code generation bootstraps.

- **Dependencies**: Developers must install `dotnet` SDK 8.0.x and configure `Z3` binaries (`Makefile`, [.github/workflows/msbuild.yml:14]()).
- **Bootstrap and Generation**: The build system processes parser grammars using Coco/R and compiles embedded Dafny modules into C# files like `GeneratedFromDafny.cs` (CONTRIBUTING.md:88).
- **Code Style**: Dafny enforces formatting consistency using `dotnet format` via `make format` (`Makefile:94-95`).

For complete build instructions, toolchain versions, and troubleshooting, see [Building from Source](#5.1).

Sources: [CONTRIBUTING.md:85-90](), [Makefile:10-95](), [.github/workflows/msbuild.yml:14]()

---

## 5.2 Testing Infrastructure

Dafny employs a multi-layered testing strategy combining unit tests, integration tests via the `Lit` framework, and language server verification tests.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UnitTesting["Unit Testing"]
        IntegrationTesting["Lit Integration Tests"]
        MultiBackend["Multi-Compiler Testing"]
    end

    subgraph "CodeEntitySpace"
        XUnitRunner["Source/XUnitExtensions/"]
        LitRunner["Source/IntegrationTests/"]
        TestDafny["Source/TestDafny/"]
    end

    UnitTesting --> XUnitRunner
    IntegrationTesting --> LitRunner
    MultiBackend --> TestDafny
```

**Testing Framework Mapping**: Connects testing methodologies to the corresponding C# test projects and runners.

- **Unit Tests**: Implemented with `XUnit` across various `*.Test` directories under `Source/` (CONTRIBUTING.md:43).
- **Integration Tests**: Managed via the `IntegrationTests` project using `Lit` headers and `.expect` output comparisons (`Source/IntegrationTests/TestFiles/LitTests/LitTest/README.md:1-15`).
- **Uniform Backend Testing**: Uses `%testDafnyForEachCompiler` to run integration tests across multiple target languages (`Source/IntegrationTests/TestFiles/LitTests/LitTest/README.md:51-63`).

For detailed instructions on running, debugging, and writing tests, see [Testing Infrastructure](#5.2).

Sources: [CONTRIBUTING.md:36-46](), [Source/IntegrationTests/TestFiles/LitTests/LitTest/README.md:1-69]()

---

## 5.3 CI/CD Pipeline

Continuous Integration and Continuous Deployment are managed through GitHub Actions workflows that automate testing, code coverage analysis, and release packaging.

- **Workflows**: Main validation occurs via `msbuild.yml`, while unit and integration tests are handled by reusable workflows like `xunit-tests-reusable.yml` and `integration-tests-reusable.yml`.
- **Sharding**: To optimize execution time, test suites are sharded across multiple CI runners using environment variables (`.github/workflows/xunit-tests-reusable.yml:112-113`).
- **Coverage**: The pipeline enforces code coverage thresholds using `dotnet-coverage` and `reportgenerator`.
- **Releases**: Nightly builds and formal releases are packaged using `Scripts/package.py` to bundle binaries, Z3 solvers, and runtime assets.

For comprehensive details on workflow configuration, sharding, and release publication, see [CI/CD Pipeline](#5.3).

Sources: [.github/workflows/msbuild.yml:1-193](), [.github/workflows/xunit-tests-reusable.yml:1-168](), [.github/workflows/integration-tests-reusable.yml:1-203](), [Scripts/package.py:1-40]()

---

## 5.4 Documentation System

Dafny's documentation workflow supports the main Jekyll-based documentation site, the DafnyRef reference manual, automated error catalog generation, and syntax definitions.

- **Jekyll Site**: Located in the `docs/` directory and built using Bundler for local preview and publication.
- **Reference Manual**: Built using Pandoc and Tectonic toolchains (`docs/DafnyRef/Makefile:1-27`).
- **Options and Catalogs**: Command-line options and error catalogs are dynamically generated to keep user guides synchronized with DafnyDriver implementations.

For instructions on building documentation locally and updating reference materials, see [Documentation System](#5.4).

Sources: [CONTRIBUTING.md:32-34](), [docs/Gemfile:1-32](), [docs/DafnyRef/Makefile:1-26]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [Source/Dafny.sln](Source/Dafny.sln)
- [Source/DafnyCore/Backends/Dafny/AST.dfy](Source/DafnyCore/Backends/Dafny/AST.dfy)
- [Source/DafnyCore/Backends/Dafny/ASTBuilder.cs](Source/DafnyCore/Backends/Dafny/ASTBuilder.cs)
- [Source/DafnyCore/Backends/Dafny/DafnyCodeGenerator.cs](Source/DafnyCore/Backends/Dafny/DafnyCodeGenerator.cs)
- [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-definitions.dfy](Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-definitions.dfy)
- [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-rast.dfy](Source/DafnyCore/Backends/Rust/Dafny-compiler-rust-rast.dfy)
- [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy](Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy)
- [Source/DafnyCore/Coco/Copyright.frame](Source/DafnyCore/Coco/Copyright.frame)
- [Source/DafnyCore/DafnyCore.csproj](Source/DafnyCore/DafnyCore.csproj)
- [Source/DafnyCore/DafnyGeneratedFromDafny.sh](Source/DafnyCore/DafnyGeneratedFromDafny.sh)
- [Source/DafnyCore/DafnyGeneratedFromDafnyPost.py](Source/DafnyCore/DafnyGeneratedFromDafnyPost.py)
- [Source/DafnyCore/DafnyOptions.cs](Source/DafnyCore/DafnyOptions.cs)
- [Source/DafnyCore/GeneratedFromDafny/DAST.cs](Source/DafnyCore/GeneratedFromDafny/DAST.cs)
- [Source/DafnyCore/GeneratedFromDafny/DCOMP.cs](Source/DafnyCore/GeneratedFromDafny/DCOMP.cs)
- [Source/DafnyCore/GeneratedFromDafny/DafnyCompilerRustUtils.cs](Source/DafnyCore/GeneratedFromDafny/DafnyCompilerRustUtils.cs)
- [Source/DafnyCore/GeneratedFromDafny/Defs.cs](Source/DafnyCore/GeneratedFromDafny/Defs.cs)
- [Source/DafnyCore/GeneratedFromDafny/FactorPathsOptimization.cs](Source/DafnyCore/GeneratedFromDafny/FactorPathsOptimization.cs)
- [Source/DafnyCore/GeneratedFromDafny/FuncExtensions.cs](Source/DafnyCore/GeneratedFromDafny/FuncExtensions.cs)
- [Source/DafnyCore/GeneratedFromDafny/RAST.cs](Source/DafnyCore/GeneratedFromDafny/RAST.cs)
- [Source/DafnyCore/Makefile](Source/DafnyCore/Makefile)
- [Source/DafnyCore/Options/CommonOptionBag.cs](Source/DafnyCore/Options/CommonOptionBag.cs)
- [Source/DafnyCore/Options/DafnyCommands.cs](Source/DafnyCore/Options/DafnyCommands.cs)
- [Source/DafnyCore/dfyconfig.toml](Source/DafnyCore/dfyconfig.toml)
- [Source/DafnyDriver/Commands/ServerCommand.cs](Source/DafnyDriver/Commands/ServerCommand.cs)
- [Source/DafnyLanguageServer/DafnyLanguageServer.cs](Source/DafnyLanguageServer/DafnyLanguageServer.cs)
- [Source/DafnyLanguageServer/LanguageServer.cs](Source/DafnyLanguageServer/LanguageServer.cs)
- [Source/DafnyRuntime/DafnyRuntimeRust/src/system/mod.rs](Source/DafnyRuntime/DafnyRuntimeRust/src/system/mod.rs)
- [Source/DafnyRuntime/DafnyRuntimeSystemModule.cs](Source/DafnyRuntime/DafnyRuntimeSystemModule.cs)
- [Source/IntegrationTests/LitTests.cs](Source/IntegrationTests/LitTests.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/traits.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/traits.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/traits.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/comp/rust/traits.dfy.expect)
- [Source/XUnitExtensions/Lit/CpCommand.cs](Source/XUnitExtensions/Lit/CpCommand.cs)
- [Source/XUnitExtensions/Lit/DotnetToolCommand.cs](Source/XUnitExtensions/Lit/DotnetToolCommand.cs)
- [customBoogie.patch](customBoogie.patch)
- [docs/DafnyRef/Options.txt](docs/DafnyRef/Options.txt)
- [dotnet-tools.json](dotnet-tools.json)

</details>



This document provides technical instructions for building Dafny locally from source code, covering the build orchestration via the `Makefile`, external tool and solver dependencies (`dotnet`, `Z3`), parser/scanner and language-to-language code generation bootstrapping, and source code auditing via pre-commit hooks.

## Build Prerequisites and Core Requirements

Building Dafny from source requires a .NET 8.0 SDK environment, source control management via Git, and binary solver dependencies. The workspace is structured around a central solution file `Source/Dafny.sln` which aggregates all compiler, core, runtime, and test projects.

| Component | Required Version / Role | Code Entity / File Reference |
|-----------|-------------------------|------------------------------|
| .NET SDK | 8.0.x (Core build and compilation platform) | `Source/Directory.Build.props`, `Source/Dafny.sln:1-48()` |
| Z3 SMT Solver | 4.12.1 or 4.16.0 (Verification engine backend) | `Makefile:61-92()`, `Source/IntegrationTests/LitTests.cs:33-42()` |
| Coco/R Parser Generator | Restored via `dotnet tool restore` | `Source/DafnyCore/DafnyCore.csproj:3-11()` |

Sources: [Source/Dafny.sln:1-48](), [Makefile:61-92](), [Source/DafnyCore/DafnyCore.csproj:1-11]()

---

## Build Orchestration via the Makefile

The root `Makefile` serves as the top-level orchestration script for compiling binaries, executing formatting checks, fetching solvers, and bootstrapping code generation.

```mermaid
graph TD
    subgraph "Makefile Execution Space"
        Default[Target: "default/all"]
        Exe["exe Target<br>dotnet build Source/Dafny.sln"]
        DfyToCs["dfy-to-cs Target<br>DafnyGeneratedFromDafny.sh"]
        Z3Ubuntu["z3-ubuntu Target<br>wget solver-builds"]
        Tests["tests Target<br>dotnet test Source/IntegrationTests"]
    end

    subgraph "Code Entity Space"
        DafnySolution["Source/Dafny.sln"]
        DafnyCoreProj["Source/DafnyCore/DafnyCore.csproj"]
        ParserGrammar["Source/DafnyCore/Dafny.atg"]
        Binaries["Binaries/z3/bin/z3-*"]
    end

    Default --> Exe
    Exe --> DafnySolution
    DafnySolution --> DafnyCoreProj
    DafnyCoreProj --> ParserGrammar
    DfyToCs --> DafnyCoreProj
    Z3Ubuntu --> Binaries
```
Sources: [Makefile:1-57](), [Source/Dafny.sln:1-10]()

### Key Makefile Targets

- `make exe`: Triggers `dotnet build Source/Dafny.sln`, compiling all core assemblies, drivers, and runtime libraries into the unified output directory [Makefile:10-11]().
- `make z3-ubuntu` / `make z3-mac`: Automates the download and setup of pre-compiled Z3 binary distributions from the `dafny-lang/solver-builds` release repository, unpacking them directly into `Binaries/z3/bin/` [Makefile:61-92]().
- `make pr`: Runs an end-to-end preparation workflow consisting of compilation, standard library updates, bootstrapping serialization artifacts, and formatting checks [Makefile:130-139]().

Sources: [Makefile:10-11](), [Makefile:61-92](), [Makefile:130-139]()

---

## Code Generation Bootstrap and Parser Generation

Dafny utilizes parser generation and self-hosting code translation pipelines that require explicit bootstrapping steps during a clean build.

```mermaid
graph TD
    subgraph "Bootstrap Pipeline Space"
        CocoTool["Coco/R Parser Generator<br>dotnet tool run coco"]
        DafnyAtg["Dafny.atg Grammar File"]
        ParserScanner["Parser.cs & Scanner.cs Output"]
        DfyToCsScript["DafnyGeneratedFromDafny.sh"]
        RUST_AST["Dafny-compiler-rust.dfy"]
    end

    subgraph "Code Entity Space"
        CoreProj["Source/DafnyCore/DafnyCore.csproj"]
        DafnyCoreDir["Source/DafnyCore/"]
        GeneratedFiles["Source/DafnyCore/GeneratedFromDafny/"]
    end

    CoreProj -->|"RunCoco Target"| CocoTool
    DafnyAtg -->|"Input"| CocoTool
    CocoTool -->|"Produces"| ParserScanner
    ParserScanner --> CoreProj
    DfyToCsScript -->|"Translates .dfy to C#"| GeneratedFiles
    RUST_AST -->|"Compiled Rust Backend"| GeneratedFiles
```
Sources: [Source/DafnyCore/DafnyCore.csproj:1-11](), [Makefile:19-32](), [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy:1-152]()

### Parser and Scanner Generation
The `Source/DafnyCore/DafnyCore.csproj` file contains an MSBuild target named `RunCoco` that executes prior to the build event [Source/DafnyCore/DafnyCore.csproj:3-11()]. It invokes the Coco/R parser generator tool using the grammar specification `Dafny.atg` to generate `Parser.cs` and `Scanner.cs` in the `DafnyCore` directory [Source/DafnyCore/DafnyCore.csproj:3-6()].

### Self-Hosted Code Generation (`dfy-to-cs`)
Components written in Dafny (such as the Rust backend compiler) are translated into C# source code as part of the repository maintenance and build chain. This is orchestrated via `make dfy-to-cs`, which invokes `DafnyGeneratedFromDafny.sh` inside `Source/DafnyCore/` [Makefile:23-24]().

Sources: [Source/DafnyCore/DafnyCore.csproj:1-11](), [Makefile:19-30](), [Source/DafnyCore/Backends/Rust/Dafny-compiler-rust.dfy:1-10]()

---

## Pre-Commit Hooks and Code Formatting

To maintain style consistency across the C# and Dafny codebases, Dafny employs automated formatting rules and pre-commit hooks configured via `.pre-commit-config.yaml` and standard formatting wrappers.

### Formatting Commands
- `make format`: Executes `dotnet format whitespace` across `Source/Dafny.sln`, excluding third-party libraries and generated syntax files [Makefile:94-95()].
- `make format-dfy`: Applies Dafny formatting routines to core and standard library source files [Makefile:19-22()].

Sources: [Makefile:19-22](), [Makefile:94-95](), [.pre-commit-config.yaml]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AutoExtern.Test/AutoExtern.Test.csproj](Source/AutoExtern.Test/AutoExtern.Test.csproj)
- [Source/DafnyCore/Verifier/Statements/BoogieGenerator.TrForallStmt.cs](Source/DafnyCore/Verifier/Statements/BoogieGenerator.TrForallStmt.cs)
- [Source/DafnyDriver.Test/DafnyDriver.Test.csproj](Source/DafnyDriver.Test/DafnyDriver.Test.csproj)
- [Source/DafnyPipeline.Test/DafnyPipeline.Test.csproj](Source/DafnyPipeline.Test/DafnyPipeline.Test.csproj)
- [Source/DafnyPipeline.Test/DocstringTest.cs](Source/DafnyPipeline.Test/DocstringTest.cs)
- [Source/DafnyPipeline.Test/InterMethodVerificationStability.cs](Source/DafnyPipeline.Test/InterMethodVerificationStability.cs)
- [Source/DafnyPipeline.Test/IntraMethodVerificationStability.cs](Source/DafnyPipeline.Test/IntraMethodVerificationStability.cs)
- [Source/DafnyPipeline.Test/Issue1355.cs](Source/DafnyPipeline.Test/Issue1355.cs)
- [Source/DafnyPipeline.Test/PluginsTest.cs](Source/DafnyPipeline.Test/PluginsTest.cs)
- [Source/DafnyPipeline.Test/ProverLogStability.cs](Source/DafnyPipeline.Test/ProverLogStability.cs)
- [Source/DafnyRuntime.Tests/BigRationalTest.cs](Source/DafnyRuntime.Tests/BigRationalTest.cs)
- [Source/DafnyRuntime.Tests/DafnyRuntime.Tests.csproj](Source/DafnyRuntime.Tests/DafnyRuntime.Tests.csproj)
- [Source/DafnyTestGeneration.Test/DafnyTestGeneration.Test.csproj](Source/DafnyTestGeneration.Test/DafnyTestGeneration.Test.csproj)
- [Source/IntegrationTests/IntegrationTests.csproj](Source/IntegrationTests/IntegrationTests.csproj)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/ast/statement/forallStatement.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/ast/statement/forallStatement.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/ast/statement/forallStatement.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/ast/statement/forallStatement.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny4/GHC-MergeSort.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny4/GHC-MergeSort.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny4/GHC-MergeSort.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny4/GHC-MergeSort.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6366.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6366.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6366.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-6366.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/lit.site.cfg](Source/IntegrationTests/TestFiles/LitTests/LitTest/lit.site.cfg)
- [Source/IntegrationTests/coverlet.runsettings](Source/IntegrationTests/coverlet.runsettings)
- [Source/XUnitExtensions/Lit/DiffCommand.cs](Source/XUnitExtensions/Lit/DiffCommand.cs)
- [Source/XUnitExtensions/Lit/ExitCommand.cs](Source/XUnitExtensions/Lit/ExitCommand.cs)
- [Source/XUnitExtensions/Lit/ILitCommand.cs](Source/XUnitExtensions/Lit/ILitCommand.cs)
- [Source/XUnitExtensions/Lit/LitCommandWithRedirection.cs](Source/XUnitExtensions/Lit/LitCommandWithRedirection.cs)
- [Source/XUnitExtensions/Lit/LitRunCommand.cs](Source/XUnitExtensions/Lit/LitRunCommand.cs)
- [Source/XUnitExtensions/Lit/LitTestCase.cs](Source/XUnitExtensions/Lit/LitTestCase.cs)
- [Source/XUnitExtensions/Lit/NotCommand.cs](Source/XUnitExtensions/Lit/NotCommand.cs)
- [Source/XUnitExtensions/Lit/OrCommand.cs](Source/XUnitExtensions/Lit/OrCommand.cs)
- [Source/XUnitExtensions/Lit/SedCommand.cs](Source/XUnitExtensions/Lit/SedCommand.cs)
- [Source/XUnitExtensions/Lit/StdInCommand.cs](Source/XUnitExtensions/Lit/StdInCommand.cs)
- [Source/XUnitExtensions/XUnitExtensions.csproj](Source/XUnitExtensions/XUnitExtensions.csproj)
- [docs/dev/news/6367.fix](docs/dev/news/6367.fix)

</details>



This page details the testing infrastructure and architecture used in the Dafny codebase. It covers unit testing with XUnit, pipeline tests, the `LitTests` integration testing framework, and the `XUnitExtensions` custom lit command parser and execution subsystem.

## Overview of Testing Architecture

Dafny employs a layered testing strategy spanning unit tests, compiler/verifier pipeline regression tests, integration test suites (`LitTests`), and target-language runtime suites. 

```mermaid
flowchart TD
    subgraph "Testing Architecture"
        XUnit["XUnit Test Suite<br>DafnyPipeline.Test / DafnyCore.Test"] --> PipelineTests["Pipeline & Stability Tests<br>ProverLogStabilityTest / IntraMethodVerificationStability"]
        LitFramework["Lit Testing Framework<br>lit.site.cfg / IntegrationTests"] --> LitCommands["XUnitExtensions Lit Commands<br>LitCommandWithRedirection / ILitCommand"]
        LitCommands --> DafnyCLI["Dafny CLI / DafnyDriver"]
    end
```
Sources: [.github/workflows/msbuild.yml:64-90](), [Source/DafnyPipeline.Test/ProverLogStability.cs:1-164]()

---

## XUnit Unit and Pipeline Tests

Unit and pipeline tests are written in C# using the XUnit framework under projects such as `DafnyCore.Test`, `DafnyDriver.Test`, and `DafnyPipeline.Test` [Source/IntegrationTests/IntegrationTests.csproj:10-29](). 

Because components like `Main.Resolve` maintain static shared state (such as `TypeConstraint.ErrorsToBeReported`), tests requiring resolution or pipeline translation are explicitly grouped into singleton test collections to prevent race conditions during parallel test execution [Source/DafnyPipeline.Test/IntraMethodVerificationStability.cs:16-18](), [Source/DafnyPipeline.Test/Issue1355.cs:12-14]().

### Prover Log and Verification Stability Tests

To detect subtle regressions in SMT generation and solver behavior, Dafny includes regression test suites like `ProverLogStabilityTest` and `IntraMethodVerificationStability` [Source/DafnyPipeline.Test/ProverLogStability.cs:14-18](), [Source/DafnyPipeline.Test/IntraMethodVerificationStability.cs:18-19](). These tests translate Dafny programs into Boogie, execute the SMT export through `ExecutionEngine`, and compare the generated SMT-LIB2 prover logs against pre-recorded expectations (`expectedProverLog.smt2`) [Source/DafnyPipeline.Test/ProverLogStability.cs:112-128](), [Source/DafnyPipeline.Test/ProverLogStability.cs:136-153]().

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        OriginalProgram["originalProgram string<br>ProverLogStabilityTest.cs"] --> Parse["Utils.Parse()<br>BatchErrorReporter"]
        Parse --> Resolve["DafnyMain.Resolve()<br>DafnyPipeline.Test"]
        Resolve --> Trans["BoogieGenerator.Translate()<br>BoogieGenerator.cs"]
        Trans --> Engine["ExecutionEngine.CreateWithoutSharedCache()<br>Microsoft.Boogie"]
        Engine --> SMT["Prover Log Output (.smt2)<br>ProverLogStability.cs"]
        SMT --> Assert["Assert.Equal(expectation, regularProverLog)<br>ProverLogStabilityTest"]
    end
```
Sources: [Source/DafnyPipeline.Test/ProverLogStability.cs:113-162]()

Sources: [Source/DafnyPipeline.Test/ProverLogStability.cs:1-164](), [Source/DafnyPipeline.Test/IntraMethodVerificationStability.cs:1-213]()

---

## The LitTests Integration Framework

Integration tests are driven by LLVM's `lit` testing pattern adapted into .NET via `XUnitExtensions`. The global test suite configuration is defined in `lit.site.cfg` [Source/IntegrationTests/TestFiles/LitTests/LitTest/lit.site.cfg:1-187]().

### Configuration and Environment Setup

`lit.site.cfg` initializes runner parameters, environment block variables, and command substitutions for the test suite [Source/IntegrationTests/TestFiles/LitTests/LitTest/lit.site.cfg:13-187](). It defines critical command macros used within `.dfy` test files:

| Substitution Macro | Expanded Command Structure | Purpose |
|--------------------|---------------------------|---------|
| `%resolve` | `dafnyExecutable resolve --standard-libraries:false ...` | Type resolution and checking |
| `%verify` | `dafnyExecutable verify --cores:2 --verification-time-limit:300 ...` | Formal verification via Boogie/Z3 |
| `%translate` | `dafnyExecutable translate` | Translating AST to target backends |
| `%build` | `dafnyExecutable build ...` | Compiling verified Dafny code |

Sources: [Source/IntegrationTests/TestFiles/LitTests/LitTest/lit.site.cfg:183-187]()

```mermaid
flowchart LR
    subgraph "CodeEntitySpace"
        LitSiteCfg["lit.site.cfg<br>LitTest"] --> Subs["Substitution Mappings<br>%resolve / %verify / %build"]
        Subs --> DafnyExec["dafnyExecutable<br>Dafny.csproj"]
        DafnyExec --> TestFiles["Test Files (.dfy)<br>GHC-MergeSort.dfy"]
    end
```
Sources: [Source/IntegrationTests/TestFiles/LitTests/LitTest/lit.site.cfg:103-187]()

Sources: [Source/IntegrationTests/TestFiles/LitTests/LitTest/lit.site.cfg:1-187]()

---

## XUnitExtensions and Custom Lit Commands

The custom parsing and execution of lit directives (`RUN:`, `XFAIL:`, `UNSUPPORTED:`, etc.) is handled in `XUnitExtensions/Lit/` [Source/XUnitExtensions/Lit/ILitCommand.cs:42-50]().

### Command Parsing and Redirection

`LitCommandWithRedirection` parses shell redirections such as `<`, `>`, `>>`, `2>`, `&>`, and pipeline globs [Source/XUnitExtensions/Lit/LitCommandWithRedirection.cs:16-63](). It wraps underlying commands using `DelayedLitCommand` to defer glob expansion until previous execution steps complete [Source/XUnitExtensions/Lit/LitCommandWithRedirection.cs:64-78]().

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        LitParse["ILitCommand.Parse()<br>ILitCommand.cs"] --> Tokenize["ILitCommand.Tokenize()<br>ILitCommand.cs"]
        Tokenize --> Redirection["LitCommandWithRedirection.Parse()<br>LitCommandWithRedirection.cs"]
        Redirection --> Delayed["DelayedLitCommand<br>ILitCommand.cs"]
        Delayed --> Exec["LitCommandWithRedirection.Execute()<br>LitCommandWithRedirection.cs"]
    end
```
Sources: [Source/XUnitExtensions/Lit/ILitCommand.cs:45-102](), [Source/XUnitExtensions/Lit/LitCommandWithRedirection.cs:16-121]()

The tokenization logic meticulously separates arguments while respecting single and double quotes, as well as globbing operators (`*`, `?`) [Source/XUnitExtensions/Lit/ILitCommand.cs:63-100]().

Sources: [Source/XUnitExtensions/Lit/ILitCommand.cs:1-104](), [Source/XUnitExtensions/Lit/LitCommandWithRedirection.cs:1-150]()

---

## Pipeline and Language Server Tests

In addition to Lit and Boogie verification stability checks, pipeline tests ensure formatting [Source/DafnyPipeline.Test/DocstringTest.cs:18-25]() and AST rewrite steps execute deterministically. Language server integration tests validate LSP capabilities like diagnostics, symbol resolution, and incremental compilation state.

Sources: [Source/DafnyPipeline.Test/DocstringTest.cs:1-252]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-deep-tests-reusable.yml](.github/workflows/check-deep-tests-reusable.yml)
- [.github/workflows/check-for-workflow-run.js](.github/workflows/check-for-workflow-run.js)
- [.github/workflows/daily-soak-test-build.yml](.github/workflows/daily-soak-test-build.yml)
- [.github/workflows/doc-tests.yml](.github/workflows/doc-tests.yml)
- [.github/workflows/integration-tests-reusable.yml](.github/workflows/integration-tests-reusable.yml)
- [.github/workflows/jekyll.yml](.github/workflows/jekyll.yml)
- [.github/workflows/msbuild.yml](.github/workflows/msbuild.yml)
- [.github/workflows/nightly-build-manual.yml](.github/workflows/nightly-build-manual.yml)
- [.github/workflows/nightly-build-reusable.yml](.github/workflows/nightly-build-reusable.yml)
- [.github/workflows/nightly-build.yml](.github/workflows/nightly-build.yml)
- [.github/workflows/publish-release-reusable.yml](.github/workflows/publish-release-reusable.yml)
- [.github/workflows/publish-release.yml](.github/workflows/publish-release.yml)
- [.github/workflows/refman.yml](.github/workflows/refman.yml)
- [.github/workflows/release-brew.yml](.github/workflows/release-brew.yml)
- [.github/workflows/release-downloads-nuget.yml](.github/workflows/release-downloads-nuget.yml)
- [.github/workflows/release-downloads.yml](.github/workflows/release-downloads.yml)
- [.github/workflows/runtime-tests.yml](.github/workflows/runtime-tests.yml)
- [.github/workflows/standard-libraries.yml](.github/workflows/standard-libraries.yml)
- [.github/workflows/xunit-tests-reusable.yml](.github/workflows/xunit-tests-reusable.yml)
- [Scripts/package.py](Scripts/package.py)
- [Scripts/prepare_release.py](Scripts/prepare_release.py)
- [Source/TestDafny/README.md](Source/TestDafny/README.md)
- [docs/DafnyRef/out/DafnyRef.pdf](docs/DafnyRef/out/DafnyRef.pdf)
- [docs/Snapshots.md](docs/Snapshots.md)
- [docs/dev/RELEASE.md](docs/dev/RELEASE.md)
- [docs/make-snapshot](docs/make-snapshot)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) infrastructure for the Dafny project. It covers the GitHub Actions workflows that build, test, and release Dafny, as well as packaging scripts and verification pipelines. For information about the testing infrastructure itself, see [Testing Infrastructure](#5.2). For information about building from source locally, see [Building from Source](#5.1).

## Overview

The Dafny CI/CD pipeline is implemented using GitHub Actions workflows located in [.github/workflows/]() and release automation scripts in [Scripts/package.py](). The pipeline handles:
- **Build validation**: Compiling `Source/Dafny.sln` across platforms with `.NET 8.0.x` [.github/workflows/msbuild.yml:14]()
- **Automated testing**: Running unit tests (XUnit), integration tests (Lit), runtime tests, and documentation tests
- **Code coverage**: Merging and evaluating code coverage against strict thresholds using `dotnet-reportgenerator-globaltool` [.github/workflows/msbuild.yml:107]()
- **Packaging**: Downloading multi-version Z3 binaries from `solver-builds` [Scripts/package.py:23]() and constructing target-specific ZIP packages
- **Release publication**: Pushing NuGet packages via OIDC trusted publishing [.github/workflows/publish-release-reusable.yml:39-41]() and uploading GitHub release assets

Sources: [.github/workflows/msbuild.yml:1-14](), [Scripts/package.py:20-25]()

---

## Main Build and Test Workflow

The primary entry point for pull requests and pushes to `master` or `main-*` branches is [.github/workflows/msbuild.yml](). 

### Workflow Architecture and Code Entities

```mermaid
graph TD
    Trigger["GitHub Event<br/>pull_request / push"] --> CheckDeep["CheckDeepTests<br/>.github/workflows/check-deep-tests-reusable.yml"]
    
    CheckDeep --> Singletons["singletons job<br/>.github/workflows/msbuild.yml"]
    CheckDeep --> XUnitJob["xunit-tests job<br/>.github/workflows/xunit-tests-reusable.yml"]
    CheckDeep --> IntegrationJob["integration-tests job<br/>.github/workflows/integration-tests-reusable.yml"]
    
    Singletons --> FormatCheck["dotnet format whitespace<br/>.github/workflows/msbuild.yml"]
    Singletons --> BuildBoogie["Build with customBoogie.patch<br/>.github/workflows/msbuild.yml"]
    
    XUnitJob --> Coverage["test-coverage-analysis job<br/>.github/workflows/msbuild.yml"]
    IntegrationJob --> Coverage
    
    Coverage --> ReportGen["dotnet-reportgenerator<br/>.github/workflows/msbuild.yml"]
    
    style Trigger fill:#f9f9f9
    style CheckDeep fill:#f9f9f9
    style Singletons fill:#f9f9f9
    style XUnitJob fill:#f9f9f9
    style IntegrationJob fill:#f9f9f9
    style Coverage fill:#f9f9f9
```
Sources: [.github/workflows/msbuild.yml:1-193](), [.github/workflows/check-deep-tests-reusable.yml:1-15]()

### Job Execution Model

1. **`check-deep-tests`**: Evaluates PR labels (such as `run-deep-tests`) to determine whether multi-platform deep testing should execute [.github/workflows/msbuild.yml:17-18]().
2. **`singletons`**: Runs on `ubuntu-24.04` [.github/workflows/msbuild.yml:23]() to verify whitespace and code style (`dotnet format whitespace`), test version bumping (`make bumpversion-test`), apply `customBoogie.patch`, build the solution, and test test-suite uniformity [.github/workflows/msbuild.yml:37-63]().
3. **`xunit-tests`**: Invokes [.github/workflows/xunit-tests-reusable.yml]() sharded across 2 parallel jobs [.github/workflows/msbuild.yml:65-70]().
4. **`integration-tests`**: Invokes [.github/workflows/integration-tests-reusable.yml]() across 5 shards with conditional multi-platform execution [.github/workflows/msbuild.yml:72-85]().
5. **`test-coverage-analysis`**: Gathers artifacts from unit and integration tests to generate combined Cobertura and HTML reports [.github/workflows/msbuild.yml:86-153]().

Sources: [.github/workflows/msbuild.yml:17-193]()

---

## Unit Testing Infrastructure

Unit tests are executed via [.github/workflows/xunit-tests-reusable.yml](), targeting `Source/Dafny.sln` across Linux (`ubuntu-24.04`), macOS (`macos-14`), and Windows (`windows-2022`) [.github/workflows/xunit-tests-reusable.yml:63]().

### Sharding and Z3 Setup

- **Z3 Retrieval**: Downloads Z3 binary releases dynamically from `z3BaseUri` (`https://github.com/dafny-lang/solver-builds/releases/download/snapshot-2026-04-03`) [.github/workflows/xunit-tests-reusable.yml:81]() and stages them in `Binaries/z3/bin/` [.github/workflows/xunit-tests-reusable.yml:104]().
- **Sharding Environment Variables**: Distributes test execution via:
  ```env
  XUNIT_SHARD: ${{ matrix.shard }}
  XUNIT_SHARD_COUNT: ${{ inputs.num_shards }}
  ```
  [.github/workflows/xunit-tests-reusable.yml:115-116]()

### Executed Test Assemblies

The test suite runs the following assemblies sequentially within the sharded jobs [.github/workflows/xunit-tests-reusable.yml:112-162]():
- `Source/DafnyCore.Test` [.github/workflows/xunit-tests-reusable.yml:117]()
- `Source/DafnyLanguageServer.Test` (collected via `dotnet coverage`) [.github/workflows/xunit-tests-reusable.yml:132]()
- `Source/DafnyDriver.Test` [.github/workflows/xunit-tests-reusable.yml:138]()
- `Source/DafnyPipeline.Test` [.github/workflows/xunit-tests-reusable.yml:144]()
- `Source/DafnyTestGeneration.Test` [.github/workflows/xunit-tests-reusable.yml:150]()
- `Source/AutoExtern.Test` [.github/workflows/xunit-tests-reusable.yml:156]()
- `Source/DafnyRuntime.Tests` [.github/workflows/xunit-tests-reusable.yml:162]()

Sources: [.github/workflows/xunit-tests-reusable.yml:1-170]()

---

## Integration Testing & Sharding

Integration tests are managed by [.github/workflows/integration-tests-reusable.yml]().

### Matrix and Environment Setup
The job uses `populate-matrix-dimensions` to determine the matrix configuration based on the `all_platforms` input parameter [.github/workflows/integration-tests-reusable.yml:28-57]():
- **OS List**: `["ubuntu-24.04", "macos-14", "windows-2022"]` (all platforms) or `["ubuntu-24.04"]` (single platform) [.github/workflows/integration-tests-reusable.yml:34,38]()
- **Shards**: Configurable via `num_shards` (default 5 shards) [.github/workflows/integration-tests-reusable.yml:10,53]()

### Multi-Language Prerequisites
The integration environment sets up toolchains for all compilation backends [.github/workflows/integration-tests-reusable.yml:71-147]():
- **.NET SDK**: 8.0.x and 6.0.x (for Boogie compatibility) [.github/workflows/integration-tests-reusable.yml:71-79]()
- **Java**: JDK 8 (oldest) or JDK 18 (newest) via Amazon Corretto [.github/workflows/integration-tests-reusable.yml:84-95]()
- **Go**: Go 1.21 with `goimports` [.github/workflows/integration-tests-reusable.yml:96-110]()
- **Python**: Python 3.11 with `lit`, `OutputCheck`, and `pyyaml` [.github/workflows/integration-tests-reusable.yml:111-118]()
- **Node.js**: Node setup with `bignumber.js` installed [.github/workflows/integration-tests-reusable.yml:119-120]()
- **Rust**: Rust toolchain version `1.85.1` [.github/workflows/integration-tests-reusable.yml:140,143]()

Sources: [.github/workflows/integration-tests-reusable.yml:1-208]()

---

## Release Packaging & Publication Pipeline

Releases are coordinated via [.github/workflows/publish-release-reusable.yml]() and packaged using [Scripts/package.py]().

### Packaging Architecture and Code Entities

```mermaid
graph TD
PublishWorkflow["publish-release-reusable.yml<br/>GitHub Actions Workflow"] --> DotNetPack["dotnet pack Source/Dafny.sln<br/>publish-release-reusable.yml"]
DotNetPack --> UploadArtifact["upload-artifact (nupkg)<br/>publish-release-reusable.yml"]
PublishWorkflow --> PackageScript["Scripts/package.py<br/>Python Packaging Script"]

PackageScript --> ReleaseClass["Release Class<br/>Scripts/package.py"]
ReleaseClass --> Z3Fetch["download_z3<br/>Scripts/package.py"]
ReleaseClass --> NetPublish["run_publish Dafny/DafnyServer<br/>Scripts/package.py"]
ReleaseClass --> ZipPack["pack Method<br/>Scripts/package.py"]

ZipPack --> GitHubRelease["softprops/action-gh-release<br/>publish-release-reusable.yml"]
UploadArtifact --> NuGetPush["dotnet nuget push<br/>publish-release-reusable.yml"]

style PublishWorkflow fill:#f9f9f9
style PackageScript fill:#f9f9f9
style ReleaseClass fill:#f9f9f9
```
Sources: [.github/workflows/publish-release-reusable.yml:1-187](), [Scripts/package.py:70-214]()

### Implementation Details of `Scripts/package.py`

The `Release` class in [Scripts/package.py:70]() defines the packaging logic:
- **Z3 Versions**: Bundles Z3 `4.12.1` and `4.16.0` binaries retrieved from `Z3_URL_BASE` (`https://github.com/dafny-lang/solver-builds/releases/download/snapshot-2026-04-03`) [Scripts/package.py:22-23]().
- **Publishing**: Uses `run_publish()` to execute `dotnet publish` with self-contained flags for the target RID (`linux-x64`, `osx-x64`, `osx-arm64`, `win-x64`) [Scripts/package.py:139-155]().
- **Permissions**: Corrects UNIX file execution bits (`UNIX_EXECUTABLES = ["dafny", "dafny-server"]`) when building packages on non-Windows environments [Scripts/package.py:45,177-182]().

Sources: [.github/workflows/publish-release-reusable.yml:1-187](), [Scripts/package.py:1-313]()

---

## Code Coverage & Thresholds

Code coverage analysis is executed within the `test-coverage-analysis` job of [.github/workflows/msbuild.yml:86-193]().

### Coverage Workflow
1. **Artifact Download**: Collects unit test and integration test coverage files from Ubuntu runner runs [.github/workflows/msbuild.yml:117-128]().
2. **Merging**: Merges LSP and standard coverage files using `dotnet coverage merge` and `reportgenerator` [.github/workflows/msbuild.yml:129-138]().
3. **Class Filtering**: Excludes pre-types, resolver passes, underspecification visitors, and generated Rust backends (`-DAST.*`, `-DCOMP.*`) from metrics [.github/workflows/msbuild.yml:138]().

Sources: [.github/workflows/msbuild.yml:86-193]()

---

## Release & Download Verification

Published assets are verified automatically through dedicated validation workflows:

- **`release-downloads.yml`**: Triggers upon release publication. It downloads release ZIP archives for `ubuntu-latest`, `ubuntu-22.04`, `macos-14`, and `windows-2022`, extracts them, verifies executable versions (`z3 -version`, `dafny -version`), and runs `quicktest.sh` [.github/workflows/release-downloads.yml:1-71]().
- **`release-downloads-nuget.yml`**: Installs the global .NET tool via `dotnet tool install --global Dafny`, verifies CLI functionality, and performs validation tests across Dafny libraries (`DafnyPipeline`, `DafnyServer`, `DafnyLanguageServer`, `DafnyRuntime`, `DafnyCore`, `DafnyDriver`) [.github/workflows/release-downloads-nuget.yml:1-125]().

Sources: [.github/workflows/release-downloads.yml:1-71](), [.github/workflows/release-downloads-nuget.yml:1-125]()

---

## Specialized Workflows

The CI/CD suite includes several auxiliary workflows for documentation, standard libraries, and nightly builds:

| Workflow File | Purpose | Key Actions / Commands |
|---------------|---------|-------------------------|
| [.github/workflows/refman.yml]() | Builds `DafnyRef.pdf` reference manual | Installs `pandoc`, `tectonic`, and `rouge`; runs `make -C dafny/docs/DafnyRef` [.github/workflows/refman.yml:1-79]() |
| [.github/workflows/doc-tests.yml]() | Validates documentation code examples and error catalog | Runs `./check-examples` on markdown files and generates error catalog via `make-error-catalog` [.github/workflows/doc-tests.yml:1-73]() |
| [.github/workflows/runtime-tests.yml]() | Tests multi-language runtime implementations | Executes target-specific test harnesses for C#, Go, Java, Python, JS, and Rust [.github/workflows/runtime-tests.yml:1-93]() |
| [.github/workflows/standard-libraries.yml]() | Builds and verifies standard library modules | Runs `make -C Source/DafnyStandardLibraries all` on macOS runners [.github/workflows/standard-libraries.yml:1-54]() |
| [.github/workflows/nightly-build.yml]() | Schedules nightly deep tests and prerelease publishing | Triggers reusable workflows (`nightly-build-reusable.yml`) at `30 14 * * *` on `master` [.github/workflows/nightly-build.yml:1-38]() |

Sources: [.github/workflows/refman.yml:1-79](), [.github/workflows/doc-tests.yml:1-73](), [.github/workflows/runtime-tests.yml:1-93](), [.github/workflows/standard-libraries.yml:1-54](), [.github/workflows/nightly-build.yml:1-38]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/AST/Grammar/ParseErrors.cs](Source/DafnyCore/AST/Grammar/ParseErrors.cs)
- [Source/DafnyCore/Generic/GenericErrors.cs](Source/DafnyCore/Generic/GenericErrors.cs)
- [Source/DafnyCore/Generic/Util.cs](Source/DafnyCore/Generic/Util.cs)
- [Source/DafnyCore/Rewriters/RefinementErrors.cs](Source/DafnyCore/Rewriters/RefinementErrors.cs)
- [docs/.gitignore](docs/.gitignore)
- [docs/DafnyRef/version.txt](docs/DafnyRef/version.txt)
- [docs/Gemfile](docs/Gemfile)
- [docs/Gemfile.lock](docs/Gemfile.lock)
- [docs/HowToFAQ/ERROR_ModifiesValue1.dfy](docs/HowToFAQ/ERROR_ModifiesValue1.dfy)
- [docs/HowToFAQ/Errors-CommandLine.md](docs/HowToFAQ/Errors-CommandLine.md)
- [docs/HowToFAQ/Errors-Generic.md](docs/HowToFAQ/Errors-Generic.md)
- [docs/HowToFAQ/Errors-Parser.md](docs/HowToFAQ/Errors-Parser.md)
- [docs/HowToFAQ/Errors-Parser.template](docs/HowToFAQ/Errors-Parser.template)
- [docs/HowToFAQ/Errors-Refinement.md](docs/HowToFAQ/Errors-Refinement.md)
- [docs/HowToFAQ/Errors-Resolution.md](docs/HowToFAQ/Errors-Resolution.md)
- [docs/HowToFAQ/Errors-Resolver2.md](docs/HowToFAQ/Errors-Resolver2.md)
- [docs/HowToFAQ/Errors-Resolver3.md](docs/HowToFAQ/Errors-Resolver3.md)
- [docs/HowToFAQ/Errors-Rewriter.md](docs/HowToFAQ/Errors-Rewriter.md)
- [docs/HowToFAQ/Errors.md](docs/HowToFAQ/Errors.md)
- [docs/HowToFAQ/FAQExternReturnsObject.md](docs/HowToFAQ/FAQExternReturnsObject.md)
- [docs/HowToFAQ/FAQForallTricks.md](docs/HowToFAQ/FAQForallTricks.md)
- [docs/HowToFAQ/FAQLambdaSpecifications.md](docs/HowToFAQ/FAQLambdaSpecifications.md)
- [docs/HowToFAQ/FAQLoopModifies.md](docs/HowToFAQ/FAQLoopModifies.md)
- [docs/HowToFAQ/FAQMapMembership.md](docs/HowToFAQ/FAQMapMembership.md)
- [docs/HowToFAQ/FAQNoBody.md](docs/HowToFAQ/FAQNoBody.md)
- [docs/HowToFAQ/FAQSetConstructor.md](docs/HowToFAQ/FAQSetConstructor.md)
- [docs/HowToFAQ/FAQTerminationFalse.md](docs/HowToFAQ/FAQTerminationFalse.md)
- [docs/HowToFAQ/FAQThisFrameField.md](docs/HowToFAQ/FAQThisFrameField.md)
- [docs/HowToFAQ/FAQTriggers.md](docs/HowToFAQ/FAQTriggers.md)
- [docs/HowToFAQ/FAQUpdateArrayField.md](docs/HowToFAQ/FAQUpdateArrayField.md)
- [docs/HowToFAQ/check-errors](docs/HowToFAQ/check-errors)
- [docs/HowToFAQ/check-errors-a](docs/HowToFAQ/check-errors-a)
- [docs/HowToFAQ/index.md](docs/HowToFAQ/index.md)
- [docs/HowToFAQ/make-error-catalog](docs/HowToFAQ/make-error-catalog)
- [docs/HowToFAQ/make-onepage](docs/HowToFAQ/make-onepage)
- [docs/HowToFAQ/onepage.md](docs/HowToFAQ/onepage.md)
- [docs/KDESyntaxDefinition/dafny.theme](docs/KDESyntaxDefinition/dafny.theme)
- [docs/KDESyntaxDefinition/dafny.theme-comments](docs/KDESyntaxDefinition/dafny.theme-comments)
- [docs/KDESyntaxDefinition/dafny.xml](docs/KDESyntaxDefinition/dafny.xml)
- [docs/LICENSE](docs/LICENSE)
- [docs/StyleGuide/Style-Guide.md](docs/StyleGuide/Style-Guide.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/_includes/footer.html](docs/_includes/footer.html)
- [docs/_includes/head.html](docs/_includes/head.html)
- [docs/_layouts/default.html](docs/_layouts/default.html)
- [docs/check-examples](docs/check-examples)
- [docs/dafny.sty](docs/dafny.sty)

</details>



The documentation system for Dafny manages the generation, testing, and maintenance of the project's documentation, including the Jekyll-based static documentation site (`docs/`), the Dafny Reference Manual (`docs/DafnyRef/`), automated example checking (`docs/check-examples`), syntax highlighting definitions (`docs/KDESyntaxDefinition/`), and the auto-generated error catalog (`docs/HowToFAQ/`).

---

## Jekyll Documentation Site and Configuration

The Dafny documentation site is structured as a Jekyll project located in the `docs/` directory. It uses the `minima` theme, `kramdown` as the Markdown parser, and `rouge` for syntax highlighting, configured via `docs/_config.yml` [docs/_config.yml:1-46](). 

The gem dependencies for building and serving the documentation site locally are specified in `docs/Gemfile` and locked via `docs/Gemfile.lock` [docs/Gemfile:1-32](), [docs/Gemfile.lock:1-89](). The build setup excludes build artifacts, templates, and temporary files while configuring global layout defaults [docs/_config.yml:47-77]().

#### Documentation Build Pipeline
```mermaid
flowchart TD
    Config[""docs/_config.yml""] --> JekyllEngine[""Jekyll Static Site Generator""]
    Gemfile[""docs/Gemfile""] --> BundleInstall[""bundle install / exec jekyll""]
    MarkdownFiles[""docs/HowToFAQ/*.md""] --> JekyllEngine
    HeadInclude[""docs/_includes/head.html""] --> JekyllEngine
    JekyllEngine --> StaticSite[""HTML Documentation Output""]
```

Sources: [docs/_config.yml:1-77](), [docs/Gemfile:1-32](), [docs/Gemfile.lock:1-89](), [docs/_includes/head.html:1-9]()

---

## Documentation Testing and Example Validation

To ensure that code snippets embedded in the documentation remain correct and compile successfully against the current version of the language, Dafny provides a test runner script: `docs/check-examples` [docs/check-examples:1-110]().

The `check-examples` script parses Markdown files, extracts code blocks marked with language tags (such as `dafny` or `bash`), and evaluates them according to HTML comment instructions (`<!-- ... -->`) placed preceding each block [docs/check-examples:15-58](). It supports three operational modes:
1. **Compare against output file**: Runs the code block using the Dafny CLI and compares stdout against a reference output file [docs/check-examples:63-88]().
2. **Compare against error message**: Parses error catalogs (e.g., `Errors-Parser.md`), executes the snippet, and matches the resulting error message and error ID against expected patterns [docs/check-examples:90-101]().
3. **Generate lit**: Converts documentation examples into LLVM-style `lit` test files written to `Test/docexamples` for inclusion in continuous integration coverage metrics [docs/check-examples:103-110]().

#### Documentation Validation Workflow
```mermaid
flowchart TD
    DocMarkdown[""docs/HowToFAQ/*.md""] --> CheckScript[""docs/check-examples""]
    CheckScript --> ExtractBlocks[""Extract Code Blocks & HTML Directives""]
    ExtractBlocks --> ExecMode{"Operational Mode"}
    ExecMode -->|"Comparison"| RunCLI[""Execute Dafny CLI / Check Output""]
    ExecMode -->|"Error Catalog"| MatchError[""Match Error ID & Regular Expression""]
    ExecMode -->|"Lit Generation"| EmitLit[""Write lit files to Test/docexamples""]
```

Sources: [docs/check-examples:1-110]()

---

## DafnyRef Reference Manual and Syntax Highlighting

The Dafny Reference Manual (`docs/DafnyRef/`) provides a comprehensive formal description of the language. For syntax highlighting within Pandoc-generated PDF builds and reference manuals, Dafny defines a custom KDE syntax definition file and color theme [docs/KDESyntaxDefinition/dafny.xml:1-10](), [docs/KDESyntaxDefinition/dafny.theme:1-211]().

The syntax definition (`docs/KDESyntaxDefinition/dafny.xml`) maps Dafny keywords, types, verification keywords (`requires`, `ensures`, `modifies`, `decreases`), operators, and literals to specific token classifications used by the Rouge highlighter [docs/KDESyntaxDefinition/dafny.xml:1-161](). The accompanying theme file (`docs/KDESyntaxDefinition/dafny.theme`) maps those classifications to explicit color hex codes and text formatting styles (bold, italic) for rendering code snippets [docs/KDESyntaxDefinition/dafny.theme:1-211]().

#### Syntax Highlighting Pipeline
```mermaid
flowchart TD
    SyntaxDef[""docs/KDESyntaxDefinition/dafny.xml""] --> RougeHighlighter[""Rouge Syntax Highlighter""]
    ThemeDef[""docs/KDESyntaxDefinition/dafny.theme""] --> RougeHighlighter
    DafnySource[""Dafny Source Code Snippet""] --> RougeHighlighter
    RougeHighlighter --> PandocBuild[""Pandoc PDF / Reference Manual""]
```

Sources: [docs/KDESyntaxDefinition/dafny.xml:1-161](), [docs/KDESyntaxDefinition/dafny.theme:1-211]()

---

## Error Catalog and FAQ Generation

Dafny maintains an extensive error catalog (`docs/HowToFAQ/Errors-*.md`) that documents error IDs, error messages, and explanatory guides [docs/HowToFAQ/Errors-Parser.md:1-186](). To prevent documentation drift, error explanations and metadata are embedded directly in the core compiler source code (e.g., `Source/DafnyCore/AST/Grammar/ParseErrors.cs`) using `ErrorRegistry` and enumerated `ErrorId` values [Source/DafnyCore/AST/Grammar/ParseErrors.cs:1-152]().

A generation script (`docs/HowToFAQ/make-error-catalog`) combines template files (`docs/HowToFAQ/Errors-Parser.template`) with annotations extracted from compiler source files to automatically construct the markdown-based error catalogs [docs/HowToFAQ/Errors-Parser.md:1-9](). These generated error files are subsequently verified by automated test scripts like `docs/HowToFAQ/check-errors` [docs/HowToFAQ/Errors-Parser.md:1-1]().

#### Error Catalog Architecture
```mermaid
flowchart TD
    ParserErrorsSource[""Source/DafnyCore/AST/Grammar/ParseErrors.cs""] --> MakeCatalog[""docs/HowToFAQ/make-error-catalog""]
    TemplateFile[""docs/HowToFAQ/Errors-Parser.template""] --> MakeCatalog
    MakeCatalog --> GeneratedCatalog[""docs/HowToFAQ/Errors-Parser.md""]
    GeneratedCatalog --> CheckErrorsScript[""docs/HowToFAQ/check-errors""]
    FAQIndex[""docs/HowToFAQ/index.md""] --> OnePage[""docs/HowToFAQ/onepage.md""]
```

Sources: [Source/DafnyCore/AST/Grammar/ParseErrors.cs:1-152](), [docs/HowToFAQ/Errors-Parser.md:1-9](), [docs/HowToFAQ/index.md:1-80](), [docs/HowToFAQ/onepage.md:1-75]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/AST/Cloner.cs](Source/DafnyCore/AST/Cloner.cs)
- [Source/DafnyCore/AST/Substituter.cs](Source/DafnyCore/AST/Substituter.cs)
- [Source/DafnyCore/AST/Types/Types.cs](Source/DafnyCore/AST/Types/Types.cs)
- [Source/DafnyCore/Dafny.atg](Source/DafnyCore/Dafny.atg)
- [Source/DafnyCore/Resolver/ModuleResolver.cs](Source/DafnyCore/Resolver/ModuleResolver.cs)
- [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs](Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs)
- [Source/DafnyCore/Resolver/PreType/PreType.cs](Source/DafnyCore/Resolver/PreType/PreType.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeAdvice.cs](Source/DafnyCore/Resolver/PreType/PreTypeAdvice.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeConstraints.cs](Source/DafnyCore/Resolver/PreType/PreTypeConstraints.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs](Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Statements.cs](Source/DafnyCore/Resolver/PreType/PreTypeResolve.Statements.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs](Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs)
- [Source/DafnyCore/Rewriters/RefinementTransformer.cs](Source/DafnyCore/Rewriters/RefinementTransformer.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.BoogieFactory.cs](Source/DafnyCore/Verifier/BoogieGenerator.BoogieFactory.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs](Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs](Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Extremes.cs](Source/DafnyCore/Verifier/BoogieGenerator.Extremes.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Fields.cs](Source/DafnyCore/Verifier/BoogieGenerator.Fields.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs](Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Iterators.cs](Source/DafnyCore/Verifier/BoogieGenerator.Iterators.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs](Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Types.cs](Source/DafnyCore/Verifier/BoogieGenerator.Types.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.cs](Source/DafnyCore/Verifier/BoogieGenerator.cs)
- [Source/DafnyCore/Verifier/ProofObligationDescription.cs](Source/DafnyCore/Verifier/ProofObligationDescription.cs)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy.expect)
- [docs/DafnyRef/Attributes.md](docs/DafnyRef/Attributes.md)
- [docs/DafnyRef/DafnyRef.md](docs/DafnyRef/DafnyRef.md)
- [docs/DafnyRef/Expressions.md](docs/DafnyRef/Expressions.md)
- [docs/DafnyRef/Grammar.md](docs/DafnyRef/Grammar.md)
- [docs/DafnyRef/GrammarDetails.md](docs/DafnyRef/GrammarDetails.md)
- [docs/DafnyRef/Introduction.md](docs/DafnyRef/Introduction.md)
- [docs/DafnyRef/Modules.md](docs/DafnyRef/Modules.md)
- [docs/DafnyRef/Programs.md](docs/DafnyRef/Programs.md)
- [docs/DafnyRef/Refinement.md](docs/DafnyRef/Refinement.md)
- [docs/DafnyRef/Specifications.md](docs/DafnyRef/Specifications.md)
- [docs/DafnyRef/Statements.md](docs/DafnyRef/Statements.md)
- [docs/DafnyRef/SyntaxTests.md](docs/DafnyRef/SyntaxTests.md)
- [docs/DafnyRef/Topics.md](docs/DafnyRef/Topics.md)
- [docs/DafnyRef/Types.md](docs/DafnyRef/Types.md)
- [docs/DafnyRef/UserGuide.md](docs/DafnyRef/UserGuide.md)

</details>



This page provides technical definitions for Dafny-specific terms, jargon, abbreviations, and architectural domain concepts encountered throughout the Dafny compiler, verifier, language server, and reference manual.

## Core Concepts and Jargon

### Ghost Code and Ghost Variables
Code, variables, functions, and methods annotated with the `ghost` keyword that are used exclusively for program specification, invariants, and formal verification. Ghost entities are completely erased prior to code generation and do not exist in compiled target executables.
Sources: `docs/DafnyRef/Introduction.md` [docs/DafnyRef/UserGuide.md:1-20]()

### Dynamic Frames
A formal verification methodology used in Dafny for reasoning about mutable heap allocations and state modification without relying on strict object ownership hierarchies. Frame expressions specify which memory locations a method may `reads` or `modifies` (`Repr`).
Sources: `docs/DafnyRef/Attributes.md:38-44` [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs:18-32]()

### PreType and PreType Resolution (`PreType`)
An intermediate constraint-based typing system used during the early phases of name and type resolution before strict type-checking is finalized. `PreType` variables collect type constraints which are later solved to infer omitted type arguments or local variable types.
Sources: `Source/DafnyCore/Resolver/ModuleResolver.cs:47-48` [docs/DafnyRef/Topics.md:43-55]()

### Dafny Output Object (`.doo`)
A binary-serialized, pre-verified library artifact introduced in Dafny 4.1. A `.doo` file packages verified module signatures and metadata, allowing separate compilation and reuse without requiring re-verification of the underlying source files (`.dfy`).
Sources: `docs/DafnyRef/UserGuide.md:105-122` [docs/DafnyRef/UserGuide.md:105-118]()

### DAST (Dafny Abstract Syntax Tree / Code Generation IR)
The intermediate representation used by the code generation subsystem (`SinglePassCodeGenerator`) to abstract target-independent program structures before emitting code for backends like C#, Go, Java, or JavaScript.
Sources: `docs/DafnyRef/UserGuide.md:13-19` [Source/DafnyCore/Verifier/BoogieGenerator.cs:47-65]()

### RAST (Rust AST Pipeline)
The specialized internal syntax tree and code generation pipeline used specifically by the Dafny-written Rust backend to translate Dafny constructs into idiomatic Rust code.
Sources: `docs/DafnyRef/UserGuide.md:13-20` [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs:13-42]()

### Lit Tests (`LitTests`)
The file-based integration testing framework utilized in the Dafny test suite. Lit tests pair `.dfy` source files with `.expect` output files to validate compiler, verifier, and CLI behavior against expected standard output and error messages.
Sources: `Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy` [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy.expect]()

### Fuel and Fuel Setting (`fuelContext`)
A verification control parameter that determines how many times recursive functions and universally quantified axioms are unrolled or instantiated by the SMT solver (Z3) during Boogie verification.
Sources: `Source/DafnyCore/Verifier/BoogieGenerator.cs:140-144` [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs:50-54]()

### Triggers (`{:trigger}`)
Logical sub-expressions within quantifiers or axioms that dictate when the SMT solver instantiates a quantified formula. Dafny automatically selects triggers or accepts manual overrides via the `{:trigger}` attribute.
Sources: `docs/DafnyRef/Attributes.md:25-32` [Source/DafnyCore/Verifier/BoogieGenerator.cs:58-82]()

---

## Architectural Mapping Diagrams

The following diagrams bridge natural language domain concepts to their concrete code implementations within the Dafny repository.

### Diagram 1: Verification Artifacts and Library Backend
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Dafny Source Files (.dfy)"] --> B["Library Backend (.doo)"]
        B --> C["Pre-verified Compilation"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["UserGuide.md (sec-doo-files)"] --> E["ModuleResolver.cs (ResolveModuleDeclaration)"]
        E --> F["BoogieGenerator.cs (BoogieGenerator)"]
        F --> G["BatchErrorReporter"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
Sources: `docs/DafnyRef/UserGuide.md:105-122` [Source/DafnyCore/Resolver/ModuleResolver.cs:182-185]() [Source/DafnyCore/Verifier/BoogieGenerator.cs:94-114]()

### Diagram 2: Type Inference and Resolution Pipeline
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        H["Type Inference & PreTypes"] --> I["Constraint Solving"]
        I --> J["Type-Checked AST"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        K["ModuleResolver.cs (ModuleResolver)"] --> L["NameResolutionAndTypeInference.cs"]
        L --> M["PreTypeResolve.cs"]
        M --> N["Types.cs (Type)"]
    end

    H -.-> K
    I -.-> L
    J -.-> N
```
Sources: `docs/DafnyRef/Topics.md:43-55` [Source/DafnyCore/Resolver/ModuleResolver.cs:89-100` [Source/DafnyCore/AST/Types/Types.cs]()