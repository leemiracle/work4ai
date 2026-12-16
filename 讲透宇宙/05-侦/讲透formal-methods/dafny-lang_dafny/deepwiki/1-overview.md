<!-- source: DeepWiki mcp.deepwiki.com · repo dafny-lang/dafny · page 1 Overview · fetched 2026-11-19 -->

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

