<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/bincat · page 1 BinCAT Overview · fetched 2026-11-16 -->

# BinCAT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-build-and-test.yaml](.github/workflows/linux-build-and-test.yaml)
- [.github/workflows/linux-unit-test-results.yml](.github/workflows/linux-unit-test-results.yml)
- [.github/workflows/windows-build.yaml](.github/workflows/windows-build.yaml)
- [.gitignore](.gitignore)
- [CHANGELOG](CHANGELOG)
- [Makefile](Makefile)
- [README.md](README.md)
- [doc/install_manual.md](doc/install_manual.md)
- [doc/windows_build.md](doc/windows_build.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.runtests](docker/Dockerfile.runtests)
- [python/install_plugin.py](python/install_plugin.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of BinCAT, a static binary code analysis toolkit designed for reverse engineers and security researchers. BinCAT performs abstract interpretation on binary code to provide value analysis, taint analysis, type reconstruction, and memory safety detection across multiple CPU architectures.

This overview covers the system architecture, core components, and integration points. For detailed configuration parameters, see [Configuration System](#5). For architecture-specific implementation details, see [Architecture Support](#3). For information about extending the analysis domains, see [Extending Analysis Domains](#8.2).

## System Architecture

BinCAT is built as a multi-layered system with an OCaml-based analysis core and Python-based user interfaces. The architecture supports both local and remote analysis execution.

### High-Level System Components

```mermaid
graph TB
    subgraph "User Interfaces"
        IDA["IDA Pro Plugin<br/>bcplugin.py"]
        Web["Web Service<br/>Flask API"]
        CLI["Command Line<br/>bincat executable"]
    end
    
    subgraph "Core Analysis Engine"
        Config["Configuration Parser<br/>INI to OCaml"]
        Decoder["Architecture Decoders<br/>x86/ARM/PPC/RISC-V"]
        Domain["Abstract Domains<br/>Value + Type + Heap"]
        Fixpoint["Fixpoint Engine<br/>Forward/Backward"]
    end
    
    subgraph "Supporting Components"
        Loader["Binary Loaders<br/>ELF/PE/Raw"]
        Memory["Memory Mapping<br/>Sections + Addresses"]
        Stubs["Function Stubs<br/>Library Models"]
    end
    
    IDA --> Config
    Web --> Config
    CLI --> Config
    
    Config --> Decoder
    Config --> Domain
    Decoder --> Fixpoint
    Domain --> Fixpoint
    
    Loader --> Memory
    Memory --> Decoder
    Stubs --> Fixpoint
    
    Fixpoint --> IDA
    Fixpoint --> Web  
    Fixpoint --> CLI
```

The system operates through a three-tier architecture where user interfaces communicate with the OCaml core engine through configuration files and result parsing. The build system coordinates compilation across these components using Make targets defined in the root [Makefile:19-26]().

Sources: [Makefile:19-26](), [README.md:1-40](), [python/install_plugin.py:19-42]()

### Build and Distribution System

```mermaid
graph LR
    subgraph "Source Components"
        OCamlSrc["OCaml Source<br/>ocaml/"]
        PySrc["Python Source<br/>python/"]
        LibSrc["Library Headers<br/>lib/"]
    end
    
    subgraph "Build Targets"
        Make["make all"]  
        Install["make install"]
        IDAUser["make IDAuser"]
        Test["make test"]
    end
    
    subgraph "Distribution"
        LinDist["make lindist<br/>Static Linux Binary"]
        WinDist["make windist<br/>Windows Binary"]
        Docker["Docker Images<br/>Runtime + Tests"]
    end
    
    OCamlSrc --> Make
    PySrc --> Make  
    LibSrc --> Make
    
    Make --> Install
    Make --> IDAUser
    Make --> Test
    
    Install --> LinDist
    Install --> WinDist
    Install --> Docker
```

The build system supports multiple deployment scenarios including local installation, IDA plugin deployment, and containerized execution. The [Makefile:98-111]() defines distribution targets that create standalone binary packages for different platforms.

Sources: [Makefile:19-26](), [Makefile:98-111](), [docker/Dockerfile:1-31](), [.github/workflows/linux-build-and-test.yaml:16-49]()

## Core Analysis Engine

The analysis engine implements abstract interpretation using OCaml functors and modular domains. The core workflow processes binary instructions through architecture-specific decoders into a common intermediate language for abstract domain analysis.

### Abstract Interpretation Pipeline

```mermaid
graph TD
    subgraph "Input Processing"
        Binary["Binary File<br/>ELF/PE/Raw"]
        Config["Configuration<br/>.ini file"]
        InitState["Initial State<br/>Registers + Memory"]
    end
    
    subgraph "Decoding Layer"
        Loader["Binary Loader<br/>Memory Mapping"]
        ArchDecoder["Architecture Decoder<br/>x86/ARM/PPC/RISC-V"]
        IL["Intermediate Language<br/>Asm.stmt"]
    end
    
    subgraph "Abstract Domains"
        UnrelT["Unrel.T Interface<br/>Abstract Value Operations"]
        Vector["Vector Domain<br/>Bit-level Analysis"]
        Pointer["Pointer Domain<br/>Memory Addresses"]
        Taint["Taint Domain<br/>Information Flow"]
        Heap["Heap Domain<br/>Memory Safety"]
    end
    
    subgraph "Analysis Engine"
        Interpreter["Interpreter.Make<br/>Fixpoint Iteration"]
        Forward["Forward Analysis<br/>Program Execution"]
        Backward["Backward Analysis<br/>Dependency Tracking"]
        CFA["Control Flow Automaton<br/>State Graph"]
    end
    
    Binary --> Loader
    Config --> InitState
    Loader --> ArchDecoder
    ArchDecoder --> IL
    
    IL --> Interpreter
    InitState --> Interpreter
    
    Vector --> UnrelT
    Pointer --> UnrelT
    Taint --> UnrelT
    Heap --> UnrelT
    UnrelT --> Interpreter
    
    Interpreter --> Forward
    Interpreter --> Backward
    Forward --> CFA
    Backward --> CFA
```

The analysis engine uses a modular domain architecture where different abstract domains can be combined through reduced products. The `Interpreter.Make` functor creates specialized analyzers for different domain combinations.

Sources: [README.md:8-15](), [CHANGELOG:33-46]()

## Architecture Support

BinCAT supports multiple CPU architectures through a modular decoder framework. Each architecture implements instruction decoding, register models, and calling conventions.

### Multi-Architecture Decoder Framework

```mermaid
graph TB
    subgraph "Supported Architectures"
        X86["x86 Decoder<br/>32-bit + 64-bit"]
        ARM["ARM Decoders<br/>ARMv7 + ARMv8 + Thumb"]
        PPC["PowerPC Decoder<br/>32-bit + 64-bit"]  
        RISCV["RISC-V Decoder<br/>RV32I + RV64I"]
    end
    
    subgraph "Common Infrastructure"
        CoreDecoder["Core Decoder Logic<br/>Shared Utilities"]
        CallingConv["Calling Conventions<br/>ABI Support"]
        ImportMgmt["Import Management<br/>External Functions"]
        IL["Common IL<br/>Asm.stmt"]
    end
    
    subgraph "Architecture Features"
        Register["Register Models<br/>Arch-specific"]
        Memory["Memory Models<br/>Segmentation/Paging"]
        Flags["Flag Computation<br/>Condition Codes"]
    end
    
    X86 --> CoreDecoder
    ARM --> CoreDecoder
    PPC --> CoreDecoder
    RISCV --> CoreDecoder
    
    CoreDecoder --> CallingConv
    CoreDecoder --> ImportMgmt
    CoreDecoder --> IL
    
    IL --> Register
    IL --> Memory
    IL --> Flags
```

The decoder framework uses OCaml functors to create modular, reusable components. Each architecture decoder implements a common interface that produces the shared intermediate language `Asm.stmt`.

Sources: [README.md:32-37](), [CHANGELOG:17-25](), [CHANGELOG:56-68]()

## User Interfaces

BinCAT provides three primary user interfaces: an IDA Pro plugin for interactive analysis, a web service for remote analysis, and a command-line interface for batch processing.

### Interface Integration Architecture

```mermaid
graph TB
    subgraph "IDA Pro Integration"
        Plugin["bcplugin.py<br/>Main Plugin Entry"]
        GUI["Qt Forms<br/>Configuration UI"]
        State["Plugin State<br/>Analysis Management"]
        Netnode["IDA Database<br/>Result Storage"]
    end
    
    subgraph "Web Service"
        Flask["Flask Application<br/>HTTP API"]
        FileStore["Binary Storage<br/>SHA256-based"]
        Sandbox["Firejail Sandbox<br/>Secure Execution"]
        NPKGen["NPK Generator<br/>Type Information"]
    end
    
    subgraph "Command Line"
        BincatExe["bincat executable<br/>OCaml Binary"]
        ConfigParser["INI Parser<br/>Configuration Loading"]
        ResultOutput["Result Formatting<br/>Text/JSON Output"]
    end
    
    subgraph "Core Interface"
        LocalAnalyzer["Local Execution<br/>Direct Binary Call"]
        RemoteAnalyzer["Remote Execution<br/>Web API Client"]
        ConfigValidation["Parameter Validation<br/>Type Checking"]
    end
    
    Plugin --> GUI
    Plugin --> State
    State --> Netnode
    GUI --> ConfigValidation
    
    Flask --> FileStore
    Flask --> Sandbox
    Flask --> NPKGen
    
    BincatExe --> ConfigParser
    BincatExe --> ResultOutput
    
    State --> LocalAnalyzer
    State --> RemoteAnalyzer
    Flask --> LocalAnalyzer
    ConfigParser --> ConfigValidation
```

The IDA plugin integrates through `bcplugin.py` which provides the main entry point and GUI integration. The web service uses Flask for HTTP API endpoints and Firejail for sandboxed execution security.

Sources: [python/install_plugin.py:33-35](), [README.md:85-104](), [docker/Dockerfile:27-30]()

## Configuration and Deployment

BinCAT uses INI-format configuration files to specify analysis parameters, target binaries, and execution options. The system supports both local and containerized deployment.

### Configuration Flow

| Component | Configuration Source | Purpose |
|-----------|---------------------|---------|
| Analysis Parameters | `.ini` files | Defines analysis scope, entry points, memory layout |
| IDA Plugin | `$IDAUSR/idabincat/conf` | Plugin settings, remote server URLs |
| Web Service | Environment variables | Flask configuration, sandbox settings |
| Build System | Makefile variables | Compilation flags, installation paths |

### Deployment Options

```mermaid
graph LR
    subgraph "Local Installation"
        MakeInstall["make install<br/>System-wide"]
        IDAInstall["make IDAuser<br/>User-specific IDA"]
        Manual["Manual Build<br/>Development"]
    end
    
    subgraph "Binary Distribution"
        LinuxDist["Linux Binary<br/>Static Executable"]
        WindowsDist["Windows Binary<br/>MinGW Build"]
        Release["GitHub Releases<br/>Pre-built Packages"]
    end
    
    subgraph "Containerized"
        DockerRuntime["Runtime Container<br/>Analysis Server"]
        DockerTest["Test Container<br/>CI/CD Pipeline"]
        RemoteAPI["Remote Analysis<br/>HTTP API"]
    end
    
    MakeInstall --> LinuxDist
    Manual --> WindowsDist
    LinuxDist --> Release
    WindowsDist --> Release
    
    DockerRuntime --> RemoteAPI
    DockerTest --> RemoteAPI
```

The system provides multiple deployment paths to accommodate different use cases from individual reverse engineering to enterprise-scale analysis services.

Sources: [Makefile:28-46](), [README.md:45-82](), [docker/Dockerfile:1-31](), [doc/install_manual.md:70-101]()

## Testing and Validation

BinCAT includes a comprehensive testing framework that validates instruction semantics across all supported architectures by comparing analysis results against actual CPU execution.

### Test Architecture

```mermaid
graph TD
    subgraph "Test Framework"
        Pytest["pytest Framework<br/>Test Discovery"]
        Coverage["Coverage Levels<br/>smoke/small/medium/large"]
        Parameterize["Dynamic Parameterization<br/>Instruction Generation"]
    end
    
    subgraph "Architecture Validation"
        X86Test["X86/X64 Tests<br/>CISC Instructions"]
        ARMTest["ARM Tests<br/>ARMv7/ARMv8/Thumb"]
        PPCTest["PowerPC Tests<br/>PPC32/PPC64"]
        RISCVTest["RISC-V Tests<br/>RV32I/RV64I"]
    end
    
    subgraph "Execution Comparison"
        CrossAsm["Cross Assemblers<br/>GNU Toolchain"]
        QEMUEmul["QEMU Emulation<br/>Reference Execution"]
        BinCATExec["BinCAT Analysis<br/>Abstract Execution"]
        StateCompare["State Comparison<br/>Validation Logic"]
    end
    
    Pytest --> Coverage
    Coverage --> Parameterize
    
    Parameterize --> X86Test
    Parameterize --> ARMTest
    Parameterize --> PPCTest
    Parameterize --> RISCVTest
    
    X86Test --> CrossAsm
    ARMTest --> CrossAsm
    PPCTest --> CrossAsm
    RISCVTest --> CrossAsm
    
    CrossAsm --> QEMUEmul
    CrossAsm --> BinCATExec
    QEMUEmul --> StateCompare
    BinCATExec --> StateCompare
```

The testing system uses cross-compilation toolchains to generate test binaries and QEMU for reference execution. Test results validate that BinCAT's abstract interpretation correctly models real CPU behavior.

Sources: [Makefile:48-49](), [.github/workflows/linux-build-and-test.yaml:20-23](), [docker/Dockerfile.runtests:9-17](), [doc/install_manual.md:31-41]()

---

