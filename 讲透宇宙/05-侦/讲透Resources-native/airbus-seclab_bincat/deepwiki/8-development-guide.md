<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/bincat · page 8 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-build-and-test.yaml](.github/workflows/linux-build-and-test.yaml)
- [.github/workflows/linux-unit-test-results.yml](.github/workflows/linux-unit-test-results.yml)
- [.github/workflows/windows-build.yaml](.github/workflows/windows-build.yaml)
- [Makefile](Makefile)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.runtests](docker/Dockerfile.runtests)
- [ocaml/src/data-struct/asm.ml](ocaml/src/data-struct/asm.ml)
- [ocaml/src/domains/domain.mli](ocaml/src/domains/domain.mli)
- [ocaml/src/domains/unrel.ml](ocaml/src/domains/unrel.ml)
- [ocaml/src/fixpoint/interpreter.ml](ocaml/src/fixpoint/interpreter.ml)

</details>



This document provides comprehensive information for developers who want to contribute to, extend, or understand the internal architecture of BinCAT. It covers the build system, core architecture patterns, extension points, and development workflows.

For information about using BinCAT as an end user, see [BinCAT Overview](#1). For details about configuring analysis parameters, see [Configuration System](#5).

## Development Environment Setup

BinCAT requires a multi-language development environment supporting both OCaml and Python components. The build system is designed around a traditional Makefile structure with platform-specific variations.

### Dependencies and Build System

The primary build orchestration occurs through the root [Makefile](). The build process is divided into three main components:

```mermaid
graph TD
    RootMake["Root Makefile"] --> OCamlBuild["OCaml Build System"]
    RootMake --> PythonBuild["Python Build System"] 
    RootMake --> LibBuild["NPK Library Build"]
    
    OCamlBuild --> BinCATBinary["bincat executable"]
    OCamlBuild --> C2NewSpeak["c2newspeak tool"]
    
    PythonBuild --> PyBinCAT["pybincat package"]
    PythonBuild --> IDABinCAT["idabincat plugin"]
    
    LibBuild --> NPKHeaders["C header translations"]
    
    BinCATBinary --> InstallBin["/usr/local/bin/"]
    PyBinCAT --> InstallPython["Python site-packages"]
    IDABinCAT --> IDAInstall["IDA Plugin Directory"]
```

The build system supports several key targets defined in [Makefile:19-26]():
- `all`: Compiles all components (OCaml, Python, headers)
- `install`: System-wide installation
- `IDAuser`: IDA Pro plugin installation to user directory
- `test`: Runs the comprehensive test suite

**Sources:** [Makefile:1-118]()

### Platform-Specific Build Support

BinCAT includes automated build configurations for multiple platforms through Docker and CI/CD pipelines:

| Platform | Build Method | Key Files |
|----------|--------------|-----------|
| Linux | Native + Docker | [docker/Dockerfile](), [.github/workflows/linux-build-and-test.yaml]() |
| Windows | MinGW + Opam | [.github/workflows/windows-build.yaml]() |
| Development | Docker | [docker/Dockerfile.runtests]() |

The Windows build process utilizes OCaml variants with MinGW64 support, as configured in [.github/workflows/windows-build.yaml:20]().

**Sources:** [docker/Dockerfile:1-32](), [docker/Dockerfile.runtests:1-33](), [.github/workflows/linux-build-and-test.yaml:1-60](), [.github/workflows/windows-build.yaml:1-40]()

## Core Architecture for Developers

Understanding BinCAT's architecture requires familiarity with its modular design centered around abstract interpretation and domain theory.

### Abstract Domain Architecture

The core analysis engine is built around the `Domain.T` signature which defines the interface for all abstract domains:

```mermaid
graph TD
    DomainT["Domain.T Interface"] --> UnrelT["Unrel.T Interface"]
    DomainT --> ConcreteImpl["Concrete Domain Implementations"]
    
    UnrelT --> UnrelMake["Unrel.Make Functor"]
    UnrelMake --> VectorDomain["Vector Domain"]
    UnrelMake --> PointerDomain["Pointer Domain"] 
    UnrelMake --> TaintDomain["Taint Domain"]
    
    ConcreteImpl --> ReducedProduct["Reduced Product Domain"]
    ReducedProduct --> TypEnv["Type Environment"]
    ReducedProduct --> HeapAbstraction["Heap Abstraction"]
    
    DomainT --> DomainOps["Domain Operations"]
    DomainOps --> Join["join/meet/widen"]
    DomainOps --> Transfer["Transfer Functions"]
    DomainOps --> Comparison["is_subset/compare"]
```

The `Domain.T` signature in [ocaml/src/domains/domain.mli:21-185]() defines the complete interface that all abstract domains must implement, including operations like `init`, `bot`, `is_subset`, `join`, `meet`, and `widen`.

**Sources:** [ocaml/src/domains/domain.mli:21-185](), [ocaml/src/domains/unrel.ml:26-132]()

### Fixpoint Interpretation Engine

The analysis engine follows the interpreter pattern with parametric modules:

```mermaid
graph TD
    InterpreterMake["Interpreter.Make"] --> DomainParam["Domain Parameter"]
    InterpreterMake --> DecoderParam["Decoder Parameter"] 
    InterpreterMake --> StubsParam["Stubs Parameter"]
    
    InterpreterMake --> CFAIteration["cfa_iteration"]
    CFAIteration --> ForwardAnalysis["Forward.Make"]
    CFAIteration --> BackwardAnalysis["Backward.Make"]
    
    ForwardAnalysis --> UpdateAbstractValue["update_abstract_value"]
    BackwardAnalysis --> UpdateAbstractValue
    
    UpdateAbstractValue --> WideningLogic["Widening Logic"]
    WideningLogic --> UnrollTable["unroll_tbl HashTable"]
    WideningLogic --> ThresholdCheck["Config.unroll threshold"]
```

The `Interpreter.Make` functor in [ocaml/src/fixpoint/interpreter.ml:23-24]() takes three module parameters and produces a complete fixpoint iterator with widening support managed through `unroll_tbl` defined at [ocaml/src/fixpoint/interpreter.ml:31]().

**Sources:** [ocaml/src/fixpoint/interpreter.ml:23-195]()

### Intermediate Language Design

BinCAT uses a custom intermediate language defined in the `Asm` module to represent program statements uniformly across architectures:

```mermaid
graph TD
    AsmStmt["Asm.stmt"] --> SetStmt["Set of lval * exp"]
    AsmStmt --> IfStmt["If of bexp * stmt list * stmt list"]
    AsmStmt --> JmpStmt["Jmp of jmp_target"]
    AsmStmt --> CallStmt["Call of jmp_target"]
    AsmStmt --> DirectiveStmt["Directive of directive_t"]
    
    DirectiveStmt --> RemoveDir["Remove Register.t"]
    DirectiveStmt --> ForgetDir["Forget lval"]
    DirectiveStmt --> TaintDir["Taint exp option * lval"]
    DirectiveStmt --> TypeDir["Type lval * Types.t"]
    DirectiveStmt --> UnrollDir["Unroll exp * int"]
    DirectiveStmt --> StubDir["Stub string * calling_convention_t"]
    
    SetStmt --> LvalTypes["lval types"]
    LvalTypes --> RegLval["V of reg"]
    LvalTypes --> MemLval["M of exp * int"]
    
    SetStmt --> ExpTypes["exp types"]
    ExpTypes --> ConstExp["Const of Word.t"]
    ExpTypes --> LvalExp["Lval of lval"]
    ExpTypes --> BinOpExp["BinOp of binop * exp * exp"]
```

The statement types in [ocaml/src/data-struct/asm.ml:130-139]() provide the foundation for all architecture-specific decoders to target a common representation.

**Sources:** [ocaml/src/data-struct/asm.ml:24-346]()

## Extending the Analysis Engine

### Adding New Abstract Domains

To implement a new abstract domain, developers must provide an implementation of the `Unrel.T` interface. The key functions to implement include:

| Function | Purpose | Requirements |
|----------|---------|--------------|
| `of_word` | Convert concrete values | [ocaml/src/domains/unrel.ml:56]() |
| `join`/`meet`/`widen` | Lattice operations | [ocaml/src/domains/unrel.ml:80-87]() |
| `binary`/`unary` | Arithmetic operations | [ocaml/src/domains/unrel.ml:95-99]() |
| `extract`/`combine` | Bit manipulation | [ocaml/src/domains/unrel.ml:117-123]() |
| `taint_sources` | Taint propagation | [ocaml/src/domains/unrel.ml:43]() |

The `Unrel.Make` functor at [ocaml/src/domains/unrel.ml:135]() automatically provides the map-based unrelational domain infrastructure when given a concrete domain implementation.

**Sources:** [ocaml/src/domains/unrel.ml:26-132](), [ocaml/src/domains/unrel.ml:135-195]()

### Architecture Decoder Extension

Adding support for new architectures requires implementing the decoder interface. The modular design allows architecture-specific components while reusing common infrastructure:

```mermaid
graph TD
    DecoderMake["Decoder.Make Functor"] --> ArchDecoder["Architecture-Specific Decoder"]
    ArchDecoder --> InstructionParser["parse function"]
    ArchDecoder --> CFABuilder["CFA construction"]
    ArchDecoder --> RegisterInit["init_registers"]
    
    InstructionParser --> AsmGeneration["Generate Asm.stmt list"]
    AsmGeneration --> TransferFunctions["Domain Transfer Functions"]
    
    CFABuilder --> StateManagement["Cfa.State.t management"]
    StateManagement --> ContextHandling["Decoding Context"]
    
    RegisterInit --> RegisterTypes["Register.t definitions"]
    RegisterTypes --> CallingConventions["calling_convention_t"]
```

Architecture decoders must implement instruction parsing that produces `Asm.stmt` lists, which are then processed by the common fixpoint engine.

**Sources:** [ocaml/src/fixpoint/interpreter.ml:26-27](), [ocaml/src/data-struct/asm.ml:104-109]()

## Testing and Validation Framework

BinCAT includes a comprehensive testing infrastructure designed around pytest with architecture-specific validation.

### Test Architecture

The testing system validates instruction semantics by comparing BinCAT's analysis against real CPU execution:

```mermaid
graph TD
    TestFramework["pytest Framework"] --> ArchTests["Architecture-Specific Tests"]
    TestFramework --> CoverageReporting["Coverage Analysis"]
    
    ArchTests --> X86Tests["x86/x64 Test Suite"]
    ArchTests --> ARMTests["ARM Test Suite"] 
    ArchTests --> PPCTests["PowerPC Test Suite"]
    ArchTests --> RISCVTests["RISC-V Test Suite"]
    
    X86Tests --> Assembler["Cross-Assemblers"]
    ARMTests --> Assembler
    PPCTests --> Assembler
    RISCVTests --> Assembler
    
    Assembler --> QEMUEmulation["QEMU CPU Emulation"]
    Assembler --> BinCATAnalysis["BinCAT Symbolic Analysis"]
    
    QEMUEmulation --> StateComparison["Register/Flag Validation"]
    BinCATAnalysis --> StateComparison
    
    StateComparison --> TestResults["Pass/Fail Results"]
```

The Docker test environment in [docker/Dockerfile.runtests:17]() installs cross-compilation toolchains for multiple architectures including `gcc-aarch64-linux-gnu`, `gcc-arm-linux-gnueabi`, `gcc-powerpc64-linux-gnu`, and `qemu` for emulation.

**Sources:** [docker/Dockerfile.runtests:9-18](), [.github/workflows/linux-build-and-test.yaml:20-24]()

### Test Execution Pipeline

The CI/CD pipeline executes tests through Docker containers with isolated environments:

```bash
python3 -m pytest --coverage smoke -k "not repne" --junitxml=/install/bincat/test-results/pytest_report.xml
```

As defined in [.github/workflows/linux-build-and-test.yaml:23](), the test suite runs with coverage reporting and JUnit XML output for integration with GitHub Actions.

**Sources:** [.github/workflows/linux-build-and-test.yaml:20-36](), [.github/workflows/linux-unit-test-results.yml:1-41]()

## Contribution Workflow

### Code Organization

The BinCAT codebase follows a clear modular structure:

| Directory | Purpose | Key Components |
|-----------|---------|----------------|
| `ocaml/src/` | Core analysis engine | Domains, fixpoint, data structures |
| `python/` | Integration layers | IDA plugin, web service, pybincat |
| `lib/` | C header translations | NPK files for type information |
| `test/` | Validation framework | Architecture-specific test suites |
| `docker/` | Containerized builds | Development and CI environments |

### Development Process

The recommended development workflow integrates with the existing CI/CD infrastructure:

```mermaid
graph TD
    LocalDev["Local Development"] --> DockerBuild["Docker Build Test"]
    DockerBuild --> UnitTests["Run Unit Tests"]
    UnitTests --> CodeReview["Code Review Process"]
    
    CodeReview --> GitHubActions["GitHub Actions CI"]
    GitHubActions --> LinuxBuild["Linux Build Test"]
    GitHubActions --> WindowsBuild["Windows Build Test"]
    
    LinuxBuild --> TestSuite["Full Test Suite"]
    WindowsBuild --> TestSuite
    TestSuite --> Artifacts["Release Artifacts"]
    
    Artifacts --> LinuxDist["bincat-linux-*.tar.xz"]
    Artifacts --> WindowsDist["bincat-win-*/"]
```

Developers can use the Docker-based development environment by building with [docker/Dockerfile.runtests]() to ensure consistency with the CI environment.

**Sources:** [.github/workflows/linux-build-and-test.yaml:37-49](), [.github/workflows/windows-build.yaml:32-40](), [Makefile:72-96]()

---

